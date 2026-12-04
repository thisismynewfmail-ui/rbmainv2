"""Snowball Summit: a ski mountain on a bright winter's day -- the lodge
at the bottom, the chairlift swinging up beside the course, snowmen on
the decks, skiers carving down the piste across the valley -- and giant
snowballs, everywhere, rolling.

The course climbs the snowball slope as snowballs come bounding down it
in three lanes, crosses the ice floes over the frozen tarn -- they crack
and sink under you -- runs the wind ridge in the gusts, its prayer flags
streaming, crosses the rink's two turning discs of ice, gets through the
crevasse as blocks of ice come slamming down in it, and is shot up the
summit's face by two snow cannons, a snowball rolling across the ledge
between them, to the summit cross.

The twist: **AVALANCHE** -- the mountain rumbles, and the snowballs come
down twice as often.

    start (-140,20,-80) -> the snowball slope (three lanes) -> CP1 mid station (-86,32,-80)
    the ice floes (crumbling) -> the wind ridge (gusts) -> CP2 the col (28,38,-80)
    the rink (two turntables) -> the crevasse (ice crushers) -> CP3 (30,44,30)
    snow cannon -> the snowball ledge -> snow cannon -> FINISH the summit (30,74,90)
"""
from __future__ import annotations

import math
import random
from typing import Tuple

from ..kit import ArenaArea, flight
from .common import JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#3a7ae8", "horizon": "#e8f4ff", "sun": [0.3, 0.5, 0.75], "clouds": 0.35, "tint": "#f0f8ff"}
AMBIENT = "#c8d8e8"
GROUND = "#e8f0f8"
FOG = 720.0

SNOW = "#f4f8fc"
SNOW_SHADE = "#d8e4f0"
ICE = "#bfe8f8"
ICE_DEEP = "#7ab8e8"
ROCK = "#6a7280"
ROCK_DARK = "#4a525e"
PINE = "#2a5a3a"
PINE_DARK = "#1e4a2e"
WOOD = "#8a5a32"
WOOD_DARK = "#5a3a1e"
RED = "#d8302a"
STEEL = "#8a929e"
FLAGS = ["#2a6ae8", "#ffffff", "#e8302a", "#3ac85a", "#ffd84a"]
LIFT_P = (-160.0, 34.0, -58.0)          # the chairlift's bottom bullwheel
LIFT_Q = (21.0, 84.0, 96.0)             # and its top one, on the summit

THEME = {
    "deck": SNOW, "trim": ICE_DEEP, "under": SNOW_SHADE, "post": ROCK,
    "stone_a": SNOW, "stone_b": SNOW_SHADE, "rail": WOOD, "arch": "#2a6ab8",
    "finish": RED, "glow": "#bfe8ff", "pad": "#3ac8ff", "boost": "#3ac8ff",
    "belt": ICE, "roller": "#a8a8a8", "hub": ROCK, "start": "#c8d8e8",
    "gate": "#3ac8ff", "look": "snow", "ring": ICE_DEEP,
}


# ----------------------------------------------------------------- helpers
def _root(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, depth: float = 0.0) -> None:
    """The rock tapering away under a ledge, an upside-down crag, snow on
    its shoulders."""
    h = depth or max(w, d) * 0.9 + 8.0
    b.cone([x, top - h / 2.0, z], [w, h, d], ROCK_DARK, r=[math.pi, 0.0, 0.0])
    b.cone([x + w * 0.12, top - h * 0.32, z - d * 0.1], [w * 0.62, h * 0.64, d * 0.62], ROCK, r=[math.pi, 0.0, 0.0])
    b.cone([x, top - h * 0.12, z], [w * 1.02, h * 0.24, d * 1.02], SNOW_SHADE, r=[math.pi, 0.0, 0.0])


def _snowy(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, depth: float = 6.0) -> None:
    """A snowy ledge: snow on top, rock under it, icicles hanging off its
    edges, and the crag tapering away beneath."""
    b = c.b
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    b.box([cx, y - 0.3, cz], [x1 - x0, 0.6, z1 - z0], SNOW, studs=True)
    b.box([cx, y - 0.6 - (depth - 0.6) / 2.0, cz], [x1 - x0, depth - 0.6, z1 - z0], ROCK)
    for k in range(int((x1 - x0) / 3.0)):
        for zz, out in ((z0, -1.0), (z1, 1.0)):
            length = 0.8 + ((k * 7 + int(zz)) % 5) * 0.35
            b.cone([x0 + 1.5 + k * 3.0, y - 0.6 - length / 2.0, zz + out * 0.15], [0.45, length, 0.45], ICE,
                   collide=False, r=[math.pi, 0.0, 0.0], material="glass", alpha=0.9)
    _root(b, cx, cz, (x1 - x0) * 0.92, (z1 - z0) * 0.92, y - depth)


def _pine(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A pine with snow on its boughs."""
    b.cyl([x, y + 1.0 * s, z], [0.7 * s, 2.0 * s, 0.7 * s], WOOD_DARK)
    for k, (w, h, base) in enumerate(((4.4, 3.4, 1.6), (3.4, 3.0, 3.4), (2.3, 2.6, 5.0))):
        b.cone([x, y + (base + h / 2.0) * s, z], [w * s, h * s, w * s], PINE if k % 2 else PINE_DARK, collide=False)
        b.cone([x, y + (base + h * 0.72) * s, z], [w * 0.62 * s, h * 0.5 * s, w * 0.62 * s], SNOW, collide=False)


def _snowman(b: ArenaArea, x: float, y: float, z: float, face: Tuple[float, float]) -> None:
    """A snowman: three balls of snow, a carrot nose, coal eyes and
    buttons, a red scarf, a top hat and twig arms."""
    fx, fz = face
    lx, lz = -fz, fx
    b.sphere([x, y + 1.1, z], [2.4, 2.2, 2.4], SNOW)
    b.sphere([x, y + 2.7, z], [1.8, 1.7, 1.8], SNOW, collide=False)
    b.sphere([x, y + 3.9, z], [1.3, 1.25, 1.3], SNOW, collide=False)
    nose = [0.0, 0.0, -fx * math.pi / 2.0] if fx else [fz * math.pi / 2.0, 0.0, 0.0]
    b.cone([x + fx * 0.9, y + 3.85, z + fz * 0.9], [0.22, 0.7, 0.22], "#ff7a1a", collide=False, r=nose)
    for e in (-1.0, 1.0):
        b.sphere([x + fx * 0.55 + lx * e * 0.25, y + 4.1, z + fz * 0.55 + lz * e * 0.25], [0.18, 0.18, 0.18],
                 "#1a1a1e", collide=False)
    for k, u in enumerate((2.35, 2.75, 3.12)):
        b.sphere([x + fx * (0.84 - k * 0.04), y + u, z + fz * (0.84 - k * 0.04)], [0.2, 0.2, 0.2], "#1a1a1e",
                 collide=False)
    b.cyl([x, y + 3.35, z], [1.45, 0.3, 1.45], RED, collide=False)
    b.cyl([x, y + 4.55, z], [1.3, 0.1, 1.3], "#1a1a1e", collide=False)
    b.cyl([x, y + 5.0, z], [0.85, 0.85, 0.85], "#1a1a1e", collide=False)
    for e in (-1.0, 1.0):
        b.box([x + lx * e * 1.3, y + 3.0, z + lz * e * 1.3], [0.12, 1.4, 0.12], WOOD_DARK, collide=False,
              r=[lz * e * 0.9, 0.0, -lx * e * 0.9])


def _chalet(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, lit: bool = True) -> None:
    """A chalet: timber walls, a steep roof thick with snow, warm windows,
    smoke from the chimney.  Its ridge runs along x."""
    h = 4.2
    b.box([x, y + h / 2.0, z], [w, h, d], WOOD)
    for side in (-1.0, 1.0):
        b.box([x, y + h + d * 0.22, z + side * d * 0.26], [w + 1.0, 0.5, d * 0.62], SNOW, collide=False,
              r=[side * 0.7, 0.0, 0.0])
    b.box([x, y + h + d * 0.43, z], [w + 1.0, 0.5, 0.5], SNOW)
    b.box([x + w * 0.3, y + h + d * 0.4, z + d * 0.18], [0.9, d * 0.8, 0.9], "#8a8a92")
    b.rig("rr_smoke", x + w * 0.3, y + h + d * 0.8 + 0.2, z + d * 0.18, wind=[0.6, 0.3], h=16.0, colour="#d8dce4",
          size=1.4, rate=0.3, n=6)
    if lit:
        for e in (-1.0, 1.0):
            for zz in (z - d / 2.0 - 0.05, z + d / 2.0 + 0.05):
                b.box([x + e * w * 0.27, y + 2.4, zz], [1.2, 1.1, 0.1], "#ffd27a", collide=False, material="neon")
    b.box([x - w / 2.0 - 0.05, y + 1.2, z], [0.1, 2.4, 1.3], WOOD_DARK, collide=False)


def _floe(c: Course, rng: random.Random, key: str, x: float, z: float, y: float, size: float = 6.0) -> None:
    """A floe of ice over the frozen tarn, snow drifted on it, icicles
    under it: it cracks and goes down under you."""
    b = c.b
    h = size / 2.0
    with b.detached() as parts:
        b.box([x, y - 0.6, z], [size, 1.2, size], ICE, material="glass", alpha=0.92)
        b.cyl([x + rng.uniform(-0.8, 0.8), y + 0.06, z + rng.uniform(-0.8, 0.8)], [size * 0.7, 0.12, size * 0.6],
              SNOW, collide=False)
        for _ in range(6):
            length = rng.uniform(1.2, 3.0)
            b.cone([x + rng.uniform(-h + 0.6, h - 0.6), y - 1.2 - length / 2.0, z + rng.uniform(-h + 0.6, h - 0.6)],
                   [0.6, length, 0.6], ICE, collide=False, r=[math.pi, 0.0, 0.0], material="glass", alpha=0.85)
    b.dynamic(key, parts, on=True, group="crumble")
    lo, hi = b.at(x - h, y, z - h), b.at(x + h, y, z + h)
    c.extra["crumble"].append({"key": key, "rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2)})


def _cannon(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A snow cannon by a pad: its barrel raised the way it throws you,
    snow pluming off it."""
    b.box([x, y + 0.6, z], [1.6, 1.2, 1.6], STEEL, material="metal")
    b.cyl([x, y + 2.4, z + 0.6], [1.4, 3.2, 1.4], "#e8302a", collide=False, r=[0.7, 0.0, 0.0], material="metal")
    b.rig("rr_smoke", x, y + 4.0, z + 1.8, wind=[0.2, 1.0], h=10.0, colour="#ffffff", size=1.6, rate=0.6, n=7)


# -------------------------------------------------------------- the world
def _scenery(b: ArenaArea, rng: random.Random) -> None:
    """The mountains all round standing up out of a sea of cloud, the
    frozen tarn under the floes, the village, the piste across the valley
    with its skiers, and the mountain the summit stands on."""
    b.rig("ss_cloudsea", 0.0, -22.0, 0.0, w=900.0, d=860.0, n=110, wind=[1.6, 0.8], size=1.3)
    for k in range(15):
        a = k / 15.0 * math.tau + rng.uniform(-0.15, 0.15)
        dist = rng.uniform(230.0, 420.0)
        x, z = math.cos(a) * dist, math.sin(a) * dist
        h = rng.uniform(120.0, 230.0)
        w = h * rng.uniform(0.6, 0.85)
        b.cone([x, -60.0 + h / 2.0, z], [w, h, w], (ROCK, ROCK_DARK, "#5a6474")[k % 3])
        b.cone([x, -60.0 + h * 0.78, z], [w * 0.46, h * 0.44, w * 0.46], SNOW, collide=False)
    # the mountain the summit stands on, rising out of the cloud under it
    b.cone([30.0, 17.0, 89.0], [140.0, 114.0, 140.0], ROCK, collide=False, r=[0.01, 0.0, 0.0])
    b.cone([30.0, 52.5, 89.0], [56.0, 43.0, 56.0], SNOW, collide=False, r=[0.01, 0.0, 0.0])
    # the frozen tarn on its shelf under the floes
    b.box([-50.0, 4.4, -80.0], [52.0, 3.2, 44.0], ROCK)
    b.box([-50.0, 6.2, -80.0], [44.0, 0.4, 36.0], ICE, material="glass", alpha=0.85)
    for x0, x1, z0, z1 in ((-76.0, -24.0, -102.0, -98.0), (-76.0, -24.0, -62.0, -58.0), (-76.0, -72.0, -98.0, -62.0),
                           (-28.0, -24.0, -98.0, -62.0)):
        b.box([(x0 + x1) / 2.0, 6.4, (z0 + z1) / 2.0], [x1 - x0, 0.8, z1 - z0], SNOW)
    for k in range(10):
        b.box([rng.uniform(-68.0, -32.0), 6.42, rng.uniform(-94.0, -66.0)], [rng.uniform(2.0, 6.0), 0.04, 0.12],
              "#5a7a9a", collide=False, r=[0.0, rng.uniform(0.2, 2.9), 0.0])
    _root(b, -50.0, -80.0, 48.0, 40.0, 2.8, depth=40.0)
    for x, z in ((-73.0, -100.0), (-27.0, -100.5), (-74.0, -60.0), (-26.0, -59.5), (-60.0, -100.4)):
        _pine(b, x, 6.8, z, 1.1)
    # the village on its shelf below the lodge
    b.box([-40.0, 0.0, -150.0], [60.0, 4.0, 36.0], ROCK)
    b.box([-40.0, 2.3, -150.0], [60.0, 0.6, 36.0], SNOW, studs=True)
    _root(b, -40.0, -150.0, 56.0, 34.0, -2.0, depth=40.0)
    for x, z, w in ((-62.0, -158.0, 9.0), (-50.0, -142.0, 8.0), (-34.0, -160.0, 10.0), (-20.0, -144.0, 8.0)):
        _chalet(b, x, 2.6, z, w, 7.0)
    b.box([-42.0, 6.6, -150.0], [5.0, 8.0, 5.0], "#e8e0d0")
    b.cone([-42.0, 14.6, -150.0], [5.0, 8.0, 5.0], RED, collide=False)
    for k in range(9):
        _pine(b, -66.0 + k * 6.5, 2.6, -134.0 - (k % 2) * 2.0, 0.9)
    # the piste across the valley, its skiers carving down it
    b.box([130.0, 50.0, 60.0], [40.0, 4.0, 170.0], SNOW, collide=False, r=[0.45, 0.0, 0.0])
    b.box([130.0, 47.0, 60.0], [48.0, 4.0, 170.0], ROCK, collide=False, r=[0.45, 0.0, 0.0])
    b.rig("ss_skiers", 130.0, 82.3, -2.1, q=[130.0, 21.4, 123.9], n=5, w=22.0)
    for k in range(10):
        f = (k + 0.5) / 10.0
        y = 82.3 + (21.4 - 82.3) * f
        zz = -2.1 + (123.9 + 2.1) * f
        for e in (-1.0, 1.0):
            _pine(b, 130.0 + e * 23.0, y - 1.0, zz, 1.2)


def _chairlift(b: ArenaArea) -> None:
    """The chairlift from the lodge to the summit: its towers on crags of
    their own, and the chairs going round."""
    px, py, pz = LIFT_P
    qx, qy, qz = LIFT_Q
    yaw = math.atan2(qx - px, qz - pz)
    for t in (0.2, 0.4, 0.6, 0.8):
        x, y, z = px + (qx - px) * t, py + (qy - py) * t, pz + (qz - pz) * t
        base = y - 26.0
        b.box([x, base - 0.6, z], [9.0, 1.2, 9.0], SNOW, studs=True)
        b.box([x, base - 3.2, z], [8.0, 4.0, 8.0], ROCK)
        _root(b, x, z, 8.0, 8.0, base - 5.2, depth=18.0)
        b.box([x, base + 13.2, z], [1.2, 26.4, 1.2], STEEL, material="metal")
        b.box([x, y + 0.7, z], [6.4, 0.6, 0.6], STEEL, collide=False, material="metal", r=[0.0, yaw, 0.0])
        _pine(b, x + 2.6, base, z - 2.4, 0.8)
    b.rig("ss_chairlift", px, py, pz, q=[qx, qy, qz], n=18, gap=2.2)


# ------------------------------------------------------------- the course
def _lodge_and_slope(c: Course, rng: random.Random) -> None:
    """The start by the lodge, and the snowball slope: snowballs let go off
    the top of it come bounding down three lanes."""
    b = c.b
    c.start(-140.0, 20.0, -80.0, math.pi / 2.0)
    _root(b, -140.0, -80.0, 20.0, 30.0, 17.6)
    _snowy(c, -176.0, -153.0, -102.0, -56.0, 20.0)
    _chalet(b, -167.0, 20.0, -86.0, 12.0, 10.0)
    b.box([-160.0, 23.0, -59.5], [8.0, 6.0, 5.0], "#c83a2a")
    b.box([-160.0, 30.0, -58.0], [0.8, 8.0, 0.8], STEEL, material="metal")
    b.cyl([-160.0, 34.0, -58.0], [5.2, 0.5, 5.2], "#3a3a42", material="metal")
    for x, z in ((-172.0, -64.0), (-158.0, -98.0), (-174.0, -98.5)):
        _pine(b, x, 20.0, z)
    c.node(-133.0, 20.0, -80.0)
    _snowy(c, -129.0, -121.0, -90.0, -70.0, 20.0)
    flight(b, "x", -121.0, -97.0, -88.0, -72.0, 20.0, 32.0, SNOW, fill=12.0)
    for i in range(6):
        x0 = -121.0 + i * 4.0
        top = 22.0 + i * 2.0 + 1.4
        for z0, z1 in ((-90.0, -88.0), (-72.0, -70.0)):
            b.box([x0 + 2.0, (12.0 + top) / 2.0, (z0 + z1) / 2.0], [4.0, top - 12.0, z1 - z0], SNOW_SHADE)
            b.box([x0 + 2.0, top + 0.2, (z0 + z1) / 2.0], [4.0, 0.4, z1 - z0], SNOW)
    _root(b, -109.0, -80.0, 26.0, 20.0, 12.0, depth=26.0)
    lanes = [c.roller(-101.57, 32.0, zl, -125.57, 20.0, zl, r=2.4, period=per, travel=1.4, phase=ph, look="snowball")
             for zl, per, ph in ((-85.5, 4.6, 0.0), (-80.0, 5.0, 1.6), (-74.5, 5.4, 3.1))]
    c.node(-130.0, 20.0, -80.0, WALK, haz=lanes[1])


def _mid_station(c: Course, rng: random.Random) -> None:
    """Checkpoint 1: the mid station, a snowman to meet you, skis stood in
    the snow."""
    b = c.b
    y = 32.0
    c.deck(-97.0, -73.0, -92.0, -68.0, y, skip=("x0",))
    _root(b, -85.0, -80.0, 22.0, 22.0, y - 2.4)
    _snowman(b, -94.5, y, -89.5, (1.0, 0.0))
    _pine(b, -75.0, y, -90.0)
    _pine(b, -75.5, y, -70.0, 0.8)
    b.box([-91.0, y + 1.0, -70.6], [5.0, 0.2, 0.2], WOOD)
    for e in (-2.2, 2.2):
        b.box([-91.0 + e, y + 0.6, -70.6], [0.2, 1.2, 0.2], WOOD)
    for k in range(4):
        b.box([-92.6 + k * 1.1, y + 1.1, -70.9], [0.16, 2.2, 0.08], ("#e8302a", "#2a8ae8", "#ffd84a", "#3ac85a")[k],
              collide=False, r=[-0.25, 0.0, 0.0])
    c.node(-95.0, y, -80.0)
    c.checkpoint(-86.0, y, -80.0, "the snowball slope", yaw=math.pi / 2.0)
    c.power(-80.0, y, -87.0)
    c.node(-76.0, y, -80.0, JUMP, crumble=["floe%d" % k for k in range(5)])


def _floes(c: Course, rng: random.Random) -> None:
    for k, (x, y, z) in enumerate(((-66.0, 32.5, -84.0), (-58.0, 33.0, -76.0), (-50.0, 33.5, -84.0),
                                   (-42.0, 34.0, -76.0), (-34.0, 34.5, -82.0))):
        _floe(c, rng, "floe%d" % k, x, z, y)
        c.node(x, y, z, JUMP)


def _ridge(c: Course, rng: random.Random) -> None:
    """The wind ridge: a knife-edge of snow, gusts blowing across it one
    way and then the other, prayer flags streaming along it."""
    b = c.b
    for x0, x1, y, skip in ((-28.0, -6.0, 36.0, ("x1",)), (-6.0, 16.0, 38.0, ("x0", "x1"))):
        c.deck(x0, x1, -82.0, -78.0, y, colour=SNOW, trim=SNOW_SHADE, skip=skip, under=False)
        b.box([(x0 + x1) / 2.0, y - 4.2, -80.0], [x1 - x0, 6.0, 3.0], ROCK)
        _root(b, (x0 + x1) / 2.0, -80.0, x1 - x0, 6.0, y - 7.2, depth=20.0)
        for k in range(4):
            b.box([x0 + 2.8 + k * 5.4, y - 0.35, -77.55], [4.6, 0.9, 1.3], SNOW, collide=False,
                  r=[0.25, 0.08 * (k - 1.5), 0.0])
    c.zone("wind", -28.0, -6.0, -83.0, -77.0, 36.0, dir=[0.0, 1.0], strength=12.0, period=3.6, ph=0.0)
    c.zone("wind", -6.0, 16.0, -83.0, -77.0, 38.0, dir=[0.0, -1.0], strength=12.0, period=3.6, ph=1.8)
    poles = ((-27.0, 36.0), (-7.0, 36.0), (15.0, 38.0))
    for x, y in poles:
        b.box([x, y + 4.0, -81.6], [0.3, 8.0, 0.3], WOOD)
    for (xa, ya), (xb, yb) in zip(poles, poles[1:]):
        b.rig("pb_bunting", xa, ya + 7.6, -81.6, q=[xb, yb + 7.6, -81.6], sag=1.4, colours=FLAGS, size=1.2)
    c.node(-26.0, 36.0, -80.0)
    c.node(-8.0, 36.0, -80.0)
    c.node(14.0, 38.0, -80.0)


def _col(c: Course, rng: random.Random) -> None:
    """Checkpoint 2: the col, the mountain refuge in its corner, a rescue
    dog with its barrel waiting by the door."""
    b = c.b
    y = 38.0
    _snowy(c, 16.0, 44.0, -94.0, -66.0, y)
    _chalet(b, 40.0, y, -90.0, 6.0, 6.0)
    # the dog: body, head, ears, tail, the barrel at its collar
    b.box([33.0, y + 1.0, -90.6], [2.0, 0.9, 0.9], "#a8642a")
    b.box([31.7, y + 1.6, -90.6], [0.9, 0.8, 0.8], "#a8642a")
    b.box([31.2, y + 1.45, -90.6], [0.4, 0.35, 0.5], "#f4e8d8", collide=False)
    for e in (-1.0, 1.0):
        b.box([33.0 + e * 0.7, y + 0.28, -90.6 + 0.3], [0.25, 0.56, 0.25], "#a8642a", collide=False)
        b.box([33.0 + e * 0.7, y + 0.28, -90.6 - 0.3], [0.25, 0.56, 0.25], "#a8642a", collide=False)
        b.box([31.7, y + 2.0, -90.6 + e * 0.3], [0.3, 0.3, 0.12], "#6a3a1a", collide=False)
    b.cyl([32.1, y + 0.95, -90.6], [0.5, 0.7, 0.5], WOOD, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    b.box([34.2, y + 1.5, -90.6], [0.8, 0.2, 0.2], "#a8642a", collide=False, r=[0.0, 0.0, -0.6])
    # a signpost, its arms pointing on up
    b.box([18.5, y + 2.0, -68.0], [0.3, 4.0, 0.3], WOOD)
    for k, (yaw, col) in enumerate(((0.3, "#ffd84a"), (-0.6, "#e8302a"))):
        b.box([18.5 + 0.9 * math.cos(yaw), y + 3.4 - k * 0.6, -68.0 - 0.9 * math.sin(yaw)], [1.8, 0.4, 0.1], col,
              collide=False, r=[0.0, yaw, 0.0])
    _pine(b, 18.5, y, -92.0)
    _pine(b, 42.0, y, -68.5, 0.8)
    c.checkpoint(28.0, y, -80.0, "the wind ridge", yaw=math.pi / 4.0)
    c.power(22.0, y, -73.0)
    c.node(30.0, y, -68.0, JUMP)


def _rinks(c: Course, rng: random.Random) -> None:
    """The rink: two discs of ice turning opposite ways, snowmen watching
    from the corners."""
    b = c.b
    c.turntable(30.0, 40.0, -52.0, 10.0, w=0.55, look="snow")
    _root(b, 30.0, -52.0, 22.0, 22.0, 37.6)
    c.turntable(30.0, 42.0, -26.0, 10.0, w=-0.55, phase=0.6, look="snow")
    _root(b, 30.0, -26.0, 22.0, 22.0, 39.6)
    for x, z, y, face in ((19.7, -62.5, 40.0, (1.0, 0.0)), (40.3, -41.5, 40.0, (-1.0, 0.0)),
                          (40.3, -36.5, 42.0, (-1.0, 0.0)), (19.7, -15.5, 42.0, (1.0, 0.0))):
        _snowman(b, x, y, z, face)
    c.node(30.0, 40.0, -60.0)
    c.node(30.0, 40.0, -43.0, JUMP)
    c.node(30.0, 42.0, -34.0)
    c.node(30.0, 42.0, -17.0, JUMP)


def _crevasse(c: Course, rng: random.Random) -> None:
    """The crevasse: walls of blue ice, icicles along their tops, and two
    great blocks of ice slamming down across the way."""
    b = c.b
    y = 44.0
    c.deck(24.0, 36.0, -12.0, 22.0, y, colour=SNOW_SHADE, skip=("x0", "x1", "z1"))
    _root(b, 30.0, 5.0, 16.0, 34.0, 38.0)
    for x0, x1, out in ((22.4, 24.0, -1.0), (36.0, 37.6, 1.0)):
        b.box([(x0 + x1) / 2.0, 48.0, 5.0], [x1 - x0, 20.0, 34.0], "#9ad0ee", material="glass", alpha=0.93)
        # seams of deeper blue down the ice, and a wedge of old ice leaning out
        for k in range(5):
            b.box([(x0 + x1) / 2.0 - out * 0.85, 48.0, -9.0 + k * 7.0], [0.1, 18.0, 0.5 + (k % 2) * 0.6], ICE_DEEP,
                  collide=False, r=[0.0, 0.0, 0.06 * (k - 2) + 0.01])
        b.box([(x0 + x1) / 2.0 + out * 1.4, 49.0, 5.0], [2.4, 16.0, 30.0], ICE, collide=False,
              r=[0.0, 0.0, -out * 0.12], material="glass", alpha=0.9)
        for k in range(10):
            length = 1.0 + (k % 3) * 0.8
            b.cone([(x0 + x1) / 2.0 - out * 0.95, 58.0 - length / 2.0 + 0.1, -10.0 + k * 3.4], [0.5, length, 0.5],
                   ICE, collide=False, r=[math.pi, 0.0, 0.0], material="glass", alpha=0.9)
        b.box([(x0 + x1) / 2.0, 58.3, 5.0], [x1 - x0 + 0.4, 0.6, 34.0], SNOW)
    crush = [c.crusher(24.6, 35.4, -6.0, 0.0, y, up=9.0, period=3.0, phase=0.0, thick=4.0, look="ice", frame=ICE_DEEP),
             c.crusher(24.6, 35.4, 4.0, 10.0, y, up=9.0, period=3.0, phase=1.5, thick=4.0, look="ice",
                       frame=ICE_DEEP)]
    # only a few steps of floor between the two blocks: wait there, and keep still
    c.node(30.0, y, -9.0, WALK, haz=crush[0])
    c.node(30.0, y, 2.0, WALK, haz=crush[1])
    c.node(30.0, y, 14.0)
    c.node(30.0, y, 19.0)


def _cannons(c: Course, rng: random.Random) -> None:
    """Checkpoint 3 at the crevasse's mouth, and the summit's face: a snow
    cannon throws you up to a ledge a snowball keeps rolling across, and a
    second throws you on up to the top."""
    b = c.b
    y = 44.0
    _snowy(c, 18.0, 42.0, 22.0, 46.0, y)
    _pine(b, 19.6, y, 44.4, 0.9)
    _pine(b, 40.4, y, 44.6, 0.8)
    _snowman(b, 40.0, y, 24.4, (-1.0, 0.0))
    _cannon(b, 25.0, y, 39.0)
    c.checkpoint(30.0, y, 30.0, "the crevasse")
    c.power(37.0, y, 38.0)
    c.node(30.0, y, 40.0, PAD)
    c.pad(30.0, y, 40.0, up=48.0, forward=17.0, yaw=0.0)
    y = 58.0
    _snowy(c, 22.0, 38.0, 54.0, 72.0, y)
    ball = c.roller(38.5, y, 64.0, 19.5, y, 64.0, r=2.4, period=3.6, travel=0.9, look="snowball")
    b.box([45.0, 62.0, 64.0], [16.0, 1.6, 8.0], SNOW, collide=False, r=[0.0, 0.0, 0.62])
    _cannon(b, 25.0, y, 68.0)
    c.node(30.0, y, 59.5, WALK, haz=ball)
    c.node(30.0, y, 69.0, PAD)
    c.pad(30.0, y, 69.0, up=50.0, forward=18.0, yaw=0.0)


def _summit(c: Course, rng: random.Random) -> None:
    """The summit: the lift's top station, the summit cross with its flags,
    the observatory's dome, and the finish."""
    b = c.b
    y = 74.0
    _snowy(c, 18.0, 42.0, 78.0, 100.0, y)
    b.box([21.0, y + 2.5, 96.0], [6.0, 5.0, 8.0], "#c83a2a")
    b.box([21.0, y + 5.3, 96.0], [6.6, 0.6, 8.6], SNOW)
    b.box([21.0, y + 7.8, 96.0], [0.8, 4.4, 0.8], STEEL, material="metal")
    b.cyl([21.0, y + 10.0, 96.0], [5.2, 0.5, 5.2], "#3a3a42", material="metal")
    # the cross on its cairn
    b.box([39.0, y + 0.8, 81.0], [2.4, 1.6, 2.4], ROCK)
    b.box([39.0, y + 6.6, 81.0], [0.7, 10.0, 0.7], WOOD_DARK)
    b.box([39.0, y + 9.0, 81.0], [4.4, 0.7, 0.7], WOOD_DARK)
    b.sphere([39.0, y + 11.9, 81.0], [0.9, 0.9, 0.9], "#ffd84a", material="metal")
    b.rig("pb_bunting", 39.0, y + 11.0, 81.0, q=[21.0, y + 9.6, 96.0], sag=2.0, colours=FLAGS, size=1.2)
    # the observatory: drum, dome, the slot open, the telescope looking out
    b.cyl([38.5, y + 2.0, 96.5], [7.0, 4.0, 7.0], "#e8ecf4")
    b.sphere([38.5, y + 4.0, 96.5], [7.0, 6.0, 7.0], "#f4f8fc", material="metal")
    b.box([38.5, y + 6.2, 94.0], [1.4, 2.6, 0.2], "#2a2a3a", collide=False)
    b.cyl([38.5, y + 6.6, 93.4], [0.9, 3.2, 0.9], "#8a92a0", collide=False, r=[0.9, 0.0, 0.0], material="metal")
    _pine(b, 19.5, y, 80.0, 0.9)
    _snowman(b, 24.0, y, 81.0, (0.0, -1.0))
    c.node(30.0, y, 86.0)
    c.checkpoint(30.0, y, 90.0, "the summit", r=7.0, finish=True)
    c.node(30.0, y, 91.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(4127)
    b.void = True
    b.kill_y = -60.0
    _scenery(b, rng)
    _chairlift(b)
    c = Course(b, THEME)
    _lodge_and_slope(c, rng)
    _mid_station(c, rng)
    _floes(c, rng)
    _ridge(c, rng)
    _col(c, rng)
    _rinks(c, rng)
    _crevasse(c, rng)
    _cannons(c, rng)
    _summit(c, rng)
    for x, y, z in ((-110.0, 40.0, -80.0), (-50.0, 44.0, -80.0), (8.0, 48.0, -80.0), (30.0, 52.0, -40.0),
                    (30.0, 56.0, 8.0), (30.0, 72.0, 64.0)):
        b.rig("ss_snowfall", x, y, z, w=56.0, h=36.0, n=70, wind=[1.4, 0.6])
    b.camera(-170.0, 46.0, -120.0, -110.0, 26.0, -80.0)
    b.camera(-86.0, 54.0, -120.0, -40.0, 34.0, -80.0)
    b.camera(-6.0, 60.0, -112.0, 30.0, 40.0, -50.0)
    b.camera(-24.0, 84.0, 40.0, 30.0, 60.0, 64.0)
    b.landmark(-109.0, -80.0, "the snowball slope")
    b.landmark(-86.0, -80.0, "the mid station")
    b.landmark(-50.0, -80.0, "the ice floes")
    b.landmark(-6.0, -80.0, "the wind ridge")
    b.landmark(30.0, -80.0, "the col")
    b.landmark(30.0, -39.0, "the rink")
    b.landmark(30.0, 5.0, "the crevasse")
    b.landmark(30.0, 63.0, "the snow cannons")
    b.landmark(30.0, 90.0, "the summit")
    c.done(fall_y=10.0, twist="avalanche", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#3a8ae8")
