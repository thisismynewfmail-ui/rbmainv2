"""Dragon's Roost: a spire of purple rock standing up out of a sea of cloud
at dusk -- a dragon asleep, coiled round its summit on a bed of gold, and
another one awake, circling it.

The course crosses the bone bridge -- an old dragon's spine over the
chasm, fire still breathing up between its vertebrae -- runs in through
the jaws of its skull and out of the back of it, jumps its last vertebrae
to the hoard, where gold orbs come rolling out of the treasure and across
the way to drop off the edge, crosses the crumbling stacks of coin to the
vault, rides the thermals of two lava vents up the mountain's flank past
the ember ledge, gets past the sleeping dragon's tail as it sweeps the
ledge it hangs down to, runs the breath ledge as the vents along it burst
in turn -- orange fire and blue -- and is thrown up off the last of it onto
the roost itself, where the dragon's head lies by the finish.

The twist: **DRAGON WAKES** -- the sleeper stirs, and the whole mountain
answers: every fire vent on it bursts twice as often.

    start (-140,20,-60) -> bone bridge (fire vents) -> CP1 the skull (-77,20,-60)
    vertebrae -> the hoard (rolling orbs) -> crumbling gold -> CP2 the vault (30,27,-60)
    thermal (49,-43) to the ember ledge -> thermal to the tail -> CP3 (46,62,34)
    the breath ledge (fire) -> the pad -> FINISH the roost (0,76,0)
"""
from __future__ import annotations

import math
import random
from typing import Sequence, Tuple

from ..kit import ArenaArea
from .common import JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#24124a", "horizon": "#ff8a5a", "sun": [-0.75, 0.18, 0.62], "clouds": 0.55, "tint": "#ffd0e0"}
AMBIENT = "#8a6a9a"
GROUND = "#3a2448"
FOG = 760.0

THEME = {
    "deck": "#5a4a6a", "trim": "#ffc83a", "trim_m": "metal", "under": "#3a2a4a", "post": "#4a3a5a",
    "stone_a": "#e8dcc0", "stone_b": "#d8ccb0", "rail": "#ffc83a", "arch": "#5a2a4a",
    "finish": "#ffc83a", "glow": "#ffb86a", "pad": "#ff7a3a", "boost": "#ff5a8a",
    "belt": "#3a2a3a", "roller": "#a8a8a8", "hub": "#5a1a3a", "start": "#6a4a7a",
    "gate": "#ff7a3a", "look": "dragon", "ring": "#ffc83a", "grate": "#6a5a7a",
}
ROCK = "#4a3a5a"
ROCK_DARK = "#2e2238"
ROCK_LIGHT = "#6a5a7a"
GOLD = "#ffc83a"
GOLD_DEEP = "#e8a028"
BONE = "#e8dcc0"
BONE_DARK = "#b8a888"
SCALE = "#8a2a5a"
SCALE_DARK = "#5a1a3a"
BELLY = "#e8b830"
CRYSTAL = "#b05aff"
CRYSTAL_PALE = "#e0b0ff"
LAVA = "#ff5a1a"
OAK = "#6a3a1a"
GEMS = ("#ff3a5a", "#3ad8ff", "#5aff8a", "#b05aff", "#ffd84a")
BLUE_FIRE = {"colour": "#5ab8ff", "core": "#e8f4ff", "spark": "#bfe8ff"}


# ----------------------------------------------------------------- helpers
def _obox(b: ArenaArea, o: Sequence[float], facing: Tuple[float, float], f: float, l: float, u: float,
          sf: float, sl: float, su: float, colour: str, **kw) -> None:
    """A box ``f`` ahead of, ``l`` beside and ``u`` above ``o`` for something
    facing ``facing`` (one of the four flat axis directions): ``sf`` long the
    way it faces, ``sl`` across, ``su`` tall."""
    fx, fz = facing
    lx, lz = -fz, fx
    b.box([o[0] + fx * f + lx * l, o[1] + u, o[2] + fz * f + lz * l],
          [abs(fx) * sf + abs(lx) * sl, su, abs(fz) * sf + abs(lz) * sl], colour, **kw)


def _root(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, depth: float = 0.0) -> None:
    """The rock tapering away under a ledge into the cloud, an upside-down
    crag; ``top`` is where it meets the ledge."""
    h = depth or max(w, d) * 0.9 + 8.0
    b.cone([x, top - h / 2.0, z], [w, h, d], ROCK_DARK, r=[math.pi, 0.0, 0.0])
    b.cone([x + w * 0.12, top - h * 0.32, z - d * 0.1], [w * 0.62, h * 0.64, d * 0.62], ROCK, r=[math.pi, 0.0, 0.0])


def _ledge(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, depth: float = 8.0) -> None:
    """A shelf of the mountain: rock solid ``depth`` down from its top at
    ``y``, scree on top, and the crag tapering away under it."""
    b = c.b
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    b.box([cx, y - 0.3, cz], [x1 - x0, 0.6, z1 - z0], ROCK_LIGHT, studs=True)
    b.box([cx, y - 0.6 - (depth - 0.6) / 2.0, cz], [x1 - x0, depth - 0.6, z1 - z0], ROCK)
    _root(b, cx, cz, (x1 - x0) * 0.92, (z1 - z0) * 0.92, y - depth)


def _crystals(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, n: int = 5, s: float = 1.0) -> None:
    """A cluster of amethyst growing out of the rock at (x, y, z), glowing."""
    for k in range(n):
        h = rng.uniform(1.6, 4.2) * s
        rx = rng.choice((-1.0, 1.0)) * rng.uniform(0.12, 0.45)
        rz = rng.choice((-1.0, 1.0)) * rng.uniform(0.12, 0.45)
        dx, dy, dz = -math.sin(rz), math.cos(rz) * math.cos(rx), math.cos(rz) * math.sin(rx)
        bx, bz = x + rng.uniform(-1.0, 1.0) * s, z + rng.uniform(-1.0, 1.0) * s
        w = rng.uniform(0.5, 0.9) * s
        b.box([bx + dx * h / 2.0, y + dy * h / 2.0 - 0.3, bz + dz * h / 2.0], [w, h, w],
              CRYSTAL if k % 2 else CRYSTAL_PALE, collide=False, material="neon", alpha=0.85, r=[rx, 0.0, rz])


def _crack(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, facing: Tuple[float, float],
           n: int = 5) -> None:
    """A crack of lava zig-zagging down a rock face from (x, y, z)."""
    fx, fz = facing
    px, py, pz = x, y, z
    for _ in range(n):
        th = rng.choice((-1.0, 1.0)) * rng.uniform(0.15, 0.7)
        length = rng.uniform(1.6, 3.2)
        if fx:
            dy, dz = math.cos(th), math.sin(th)
            b.box([px + fx * 0.06, py - dy * length / 2.0, pz - dz * length / 2.0], [0.12, length, 0.4], LAVA,
                  collide=False, material="neon", r=[th, 0.0, 0.0])
            py -= dy * length
            pz -= dz * length
        else:
            dy, dx = math.cos(th), -math.sin(th)
            b.box([px - dx * length / 2.0, py - dy * length / 2.0, pz + fz * 0.06], [0.4, length, 0.12], LAVA,
                  collide=False, material="neon", r=[0.0, 0.0, th])
            py -= dy * length
            px -= dx * length


def _heap(b: ArenaArea, rng: random.Random, x0: float, x1: float, z0: float, z1: float, y: float) -> None:
    """A heap of the dragon's gold: coin stacked on coin, gems strewn over
    it, a crown and a goblet on top, swords stuck in it."""
    w, d = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    layers = 3 if min(w, d) > 3.0 else 2
    for k in range(layers):
        b.box([cx, y + k * 1.1 + 0.55, cz + k * 0.1 * d], [w * (1.0 - 0.25 * k), 1.1, d * (1.0 - 0.25 * k)],
              GOLD if k % 2 == 0 else GOLD_DEEP, studs=True, material="metal")
    top = y + layers * 1.1
    tz = cz + (layers - 1) * 0.1 * d
    tw, td = w * (1.0 - 0.25 * (layers - 1)), d * (1.0 - 0.25 * (layers - 1))
    for _ in range(4):
        b.box([cx + rng.uniform(-tw * 0.35, tw * 0.35), top + 0.15, tz + rng.uniform(-td * 0.3, td * 0.3)],
              [0.5, 0.5, 0.5], rng.choice(GEMS), collide=False, material="neon",
              r=[0.6, rng.uniform(0.2, 2.8), 0.6])
    b.cyl([cx, top + 0.3, tz - td * 0.2], [1.2, 0.6, 1.2], GOLD, material="metal")
    for k in range(5):
        a = k / 5.0 * math.tau
        b.cone([cx + math.cos(a) * 0.45, top + 0.85, tz - td * 0.2 + math.sin(a) * 0.45], [0.25, 0.5, 0.25], GOLD,
               material="metal", collide=False)
    b.cyl([cx + tw * 0.25, top + 0.5, tz + td * 0.2], [0.5, 1.0, 0.5], GOLD_DEEP, material="metal")
    for k in range(2):
        lean = (k - 0.5) * 0.7
        b.box([cx - tw * 0.2 + k * tw * 0.4 + math.sin(lean) * 1.2, top + 1.0, tz + 0.4],
              [0.18, 2.6, 0.5], "#d8dce4", collide=False, material="metal", r=[0.0, 0.3, lean])


def _chest(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A treasure chest, its lid thrown back and the gold in it shining."""
    b.box([x, y + 0.7, z], [2.4, 1.4, 1.6], OAK)
    for e in (-0.8, 0.8):
        b.box([x + e, y + 0.7, z], [0.2, 1.44, 1.64], GOLD, material="metal", collide=False)
    b.box([x, y + 1.45, z], [2.2, 0.1, 1.4], GOLD, material="neon", collide=False)
    b.box([x, y + 2.01, z + 1.02], [2.4, 1.3, 0.18], OAK, collide=False, r=[0.35, 0.0, 0.0])
    for k in range(5):
        b.cyl([x - 1.6 + k * 0.7, y + 0.04, z - 1.4 - (k % 2) * 0.6], [0.7, 0.08, 0.7], GOLD, collide=False,
              material="metal")


def _torch(b: ArenaArea, x: float, y: float, z: float, blue: bool = False) -> None:
    """A stone post with a bowl of fire on it."""
    b.box([x, y + 1.2, z], [0.9, 2.4, 0.9], ROCK_DARK)
    b.cyl([x, y + 2.7, z], [1.6, 0.6, 1.6], GOLD, material="metal")
    extra = BLUE_FIRE if blue else {}
    b.rig("ss_torch", x, y + 3.0, z, s=0.45, wind=[0.2, 0.1], **extra)


def _dragon_head(b: ArenaArea, o: Sequence[float], facing: Tuple[float, float], s: float = 1.0) -> None:
    """The sleeping dragon's head, its chin towards ``facing``: a skull
    stepping down to a long low snout, a frill of spines fanned at its
    cheeks, horns sweeping back, eyes shut to glowing slits, fangs showing
    over its lips, and smoke curling from its nostrils."""
    _obox(b, o, facing, 1.3 * s, 0.0, 2.2 * s, 2.6 * s, 3.2 * s, 2.6 * s, SCALE)
    _obox(b, o, facing, 3.4 * s, 0.0, 2.0 * s, 1.6 * s, 2.6 * s, 2.2 * s, SCALE)
    _obox(b, o, facing, 5.6 * s, 0.0, 1.6 * s, 2.8 * s, 2.0 * s, 1.4 * s, SCALE)
    _obox(b, o, facing, 4.4 * s, 0.0, 0.5 * s, 5.0 * s, 1.9 * s, 0.8 * s, SCALE_DARK)
    for side in (-1.0, 1.0):
        _obox(b, o, facing, 3.2 * s, side * 1.33 * s, 2.5 * s, 0.9 * s, 0.06 * s, 0.2 * s, "#ffb84a",
              collide=False, material="neon")
        _obox(b, o, facing, 3.4 * s, side * 1.0 * s, 3.25 * s, 1.6 * s, 0.6 * s, 0.3 * s, SCALE_DARK, collide=False)
        _obox(b, o, facing, 6.6 * s, side * 0.5 * s, 2.35 * s, 0.5 * s, 0.35 * s, 0.1 * s, "#1a0a14", collide=False)
        for t in range(4):
            _obox(b, o, facing, (4.6 + t * 0.6) * s, side * 1.03 * s, 0.95 * s, 0.25 * s, 0.06 * s, 0.4 * s, BONE,
                  collide=False)
    fx, fz = facing
    # the frills: spines fanned out from its cheeks, across the way it faces
    for side in (-1.0, 1.0):
        for k, th in enumerate((0.9, 1.3, 1.7)):
            length = (2.4 - k * 0.3) * s
            a = th * side
            reach = 1.2 * s + length * 0.5
            if fx:
                b.box([o[0] + fx * 1.0 * s, o[1] + 2.0 * s + math.cos(a) * reach, o[2] + math.sin(a) * reach],
                      [0.2 * s, length, 0.7 * s], BELLY if k % 2 else SCALE_DARK, collide=False, r=[a, 0.0, 0.0])
            else:
                b.box([o[0] - math.sin(a) * reach, o[1] + 2.0 * s + math.cos(a) * reach, o[2] + fz * 1.0 * s],
                      [0.7 * s, length, 0.2 * s], BELLY if k % 2 else SCALE_DARK, collide=False, r=[0.0, 0.0, a])
    # the horns, sweeping back off the top of its skull
    for side in (-1.0, 1.0):
        lx, lz = -fz * side * 1.0 * s, fx * side * 1.0 * s
        pf, pu = 0.6 * s, 3.5 * s
        for k in range(5):
            th = 0.9 + k * 0.3
            length = (2.2 - k * 0.3) * s
            back, up = -math.sin(th), math.cos(th)
            w = (0.9 - k * 0.12) * s
            cf, cu = pf + back * length / 2.0, pu + up * length / 2.0
            if fx:
                b.box([o[0] + fx * cf + lx, o[1] + cu, o[2] + lz], [w, length + 0.2, w], BELLY if k % 2 else BONE,
                      collide=False, r=[0.0, 0.0, fx * th])
            else:
                b.box([o[0] + lx, o[1] + cu, o[2] + fz * cf], [w, length + 0.2, w], BELLY if k % 2 else BONE,
                      collide=False, r=[-fz * th, 0.0, 0.0])
            pf += back * length
            pu += up * length
    # a row of spines along the top of its skull
    for k in range(3):
        h = (1.2 - k * 0.25) * s
        _obox(b, o, facing, (0.4 + k * 0.8) * s, 0.0, 3.5 * s + h / 2.0, 0.4 * s, 0.25 * s, h, BELLY, collide=False)
    tip = (o[0] + fx * 7.0 * s, o[1] + 2.2 * s, o[2] + fz * 7.0 * s)
    b.rig("rr_smoke", tip[0], tip[1], tip[2], wind=[fx * 0.6 + 0.2, fz * 0.6 + 0.2], h=10.0, colour="#b8a8c8",
          size=1.0, rate=0.35, n=6)


# ------------------------------------------------------------ the world
def _below(b: ArenaArea, rng: random.Random) -> None:
    """Under the cloud: dark land, and the other peaks of the range standing
    up out of the cloud all round, the tallest smoking and glowing at the
    top; the moon coming up opposite the sunset."""
    b.box([0.0, -90.5, 0.0], [900.0, 1.0, 900.0], GROUND)
    for k in range(14):
        a = k / 14.0 * math.tau + rng.uniform(-0.15, 0.15)
        dist = rng.uniform(240.0, 420.0)
        x, z = math.cos(a) * dist, math.sin(a) * dist
        h = rng.uniform(100.0, 210.0)
        w = h * rng.uniform(0.45, 0.7)
        b.cone([x, -90.0 + h / 2.0, z], [w, h, w * rng.uniform(0.8, 1.2)], (ROCK, ROCK_DARK, "#3a2a4a")[k % 3])
        if k % 3 == 0:
            b.sphere([x, -90.0 + h - 5.0, z], [w * 0.14, 6.0, w * 0.14], LAVA, material="neon")
            b.rig("ss_torch", x, -90.0 + h - 3.0, z, s=3.0, wind=[0.6, 0.2])
            b.rig("rr_smoke", x, -90.0 + h, z, wind=[0.8, 0.3], h=60.0, colour="#5a4a5a", size=8.0, rate=0.15)
    b.sphere([300.0, 150.0, -300.0], [70.0, 70.0, 70.0], "#f4ecff", material="neon", collide=False,
             r=[0.2, 0.0, 0.0])
    for k, (dy, dz, d) in enumerate(((12.0, 8.0, 14.0), (-10.0, -6.0, 10.0), (4.0, -16.0, 8.0), (-18.0, 12.0, 9.0))):
        b.sphere([300.0 - 28.0 + abs(dz) * 0.1, 150.0 + dy, -300.0 + 26.0 + dz], [d, d, d * 0.4], "#d8cce8",
                 collide=False, r=[0.2, 0.8, 0.0])
    b.rig("ss_cloudsea", 0.0, -24.0, 0.0, w=900.0, d=840.0, n=110, wind=[2.0, 1.2], colour="#ffd0e0",
          shade="#b890b8", size=1.35)
    b.rig("ss_cloudsea", 0.0, -46.0, 0.0, w=900.0, d=840.0, n=60, wind=[1.2, 0.6], colour="#d8a8c8",
          shade="#8a6a9a", size=1.6)


def _spire(b: ArenaArea, rng: random.Random) -> None:
    """The spire the dragon sleeps on: three great tiers of rock, crags
    jutting off them, lava in the cracks, amethyst on the shelves."""
    tiers = ((-14.0, 14.0, 56.0, 74.8, -14.0, 14.0, ROCK), (-20.0, 18.0, 30.0, 56.0, -18.0, 20.0, ROCK),
             (-26.0, 24.0, -8.0, 30.0, -24.0, 26.0, ROCK_DARK))
    for x0, x1, y0, y1, z0, z1, col in tiers:
        b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], col)
    _root(b, -1.0, 1.0, 46.0, 46.0, -8.0, depth=64.0)
    for k in range(42):
        x0, x1, y0, y1, z0, z1, _ = tiers[k % 3]
        side = rng.randrange(4)
        h = rng.uniform(4.0, 10.0)
        w = rng.uniform(3.0, 7.0)
        y = rng.uniform(y0 + h * 0.3, y1 - h * 0.3)
        out = rng.uniform(0.4, 1.4)
        if side < 2:
            x = x0 - out if side == 0 else x1 + out
            z = rng.uniform(z0 + 3.0, z1 - 3.0)
        else:
            z = z0 - out if side == 2 else z1 + out
            x = rng.uniform(x0 + 3.0, x1 - 3.0)
        b.box([x, y, z], [w, h, rng.uniform(2.0, 4.0)], (ROCK, ROCK_DARK, ROCK_LIGHT)[k % 3], collide=False,
              r=[rng.uniform(-0.25, 0.25), rng.uniform(0.0, math.pi), rng.uniform(-0.25, 0.25) + 0.05])
    for k in range(12):
        x0, x1, y0, y1, z0, z1, _ = tiers[k % 3]
        side = k % 4
        y = rng.uniform(y0 + (y1 - y0) * 0.5, y1 - 1.0)
        if side == 0:
            _crack(b, rng, x1, y, rng.uniform(z0 + 4.0, z1 - 4.0), (1.0, 0.0))
        elif side == 1:
            _crack(b, rng, x0, y, rng.uniform(z0 + 4.0, z1 - 4.0), (-1.0, 0.0))
        elif side == 2:
            _crack(b, rng, rng.uniform(x0 + 4.0, x1 - 4.0), y, z1, (0.0, 1.0))
        else:
            _crack(b, rng, rng.uniform(x0 + 4.0, x1 - 4.0), y, z0, (0.0, -1.0))
    for x, y, z in ((-24.0, 30.0, -21.0), (21.0, 30.0, 23.0), (-23.0, 30.0, 18.0), (21.5, 30.0, -21.5),
                    (-17.5, 56.0, -15.5), (15.5, 56.0, 17.5), (-17.5, 56.0, 16.0), (15.5, 56.0, -15.5)):
        _crystals(b, rng, x, y, z, n=5, s=1.2)


# ------------------------------------------------------------- the course
def _bone_bridge(c: Course, rng: random.Random) -> None:
    b = c.b
    c.start(-140.0, 20.0, -60.0, math.pi / 2.0)
    c.node(-133.0, 20.0, -60.0)
    # the spine: an old dragon's backbone across the chasm, its vertebrae
    # under the way, its ribs curving down into the cloud
    c.deck(-129.0, -100.0, -64.0, -56.0, 20.0, colour=BONE, trim=BONE_DARK, skip=("x0", "x1"), under=False)
    for x in (-127.0, -123.0, -119.0, -115.0, -111.0, -107.0, -103.0):
        b.cyl([x, 16.2, -60.0], [5.2, 3.4, 5.2], BONE_DARK, collide=False, r=[0.0, 0.0, math.pi / 2.0])
        for side in (-1.0, 1.0):
            pts = ((4.0, 19.0), (7.5, 16.5), (9.0, 12.0), (8.5, 7.0), (6.0, 3.0))
            for (z0, y0), (z1, y1) in zip(pts, pts[1:]):
                dz, dy = (z1 - z0) * side, y1 - y0
                length = math.hypot(dz, dy)
                b.box([x, (y0 + y1) / 2.0, -60.0 + side * (z0 + z1) / 2.0], [0.8, length + 0.4, 0.8], BONE,
                      collide=False, r=[math.atan2(dz, dy), 0.0, 0.0])
    for x in (-127.0, -119.0, -111.0, -103.0):
        for zc in (-63.6, -56.4):
            b.box([x, 21.6, zc], [0.8, 3.2, 0.8], BONE_DARK)
            b.cone([x, 23.8, zc], [0.8, 1.2, 0.8], BONE)
    vents = [c.flames(x - 1.5, x + 1.5, -63.0, -57.0, 20.0, period=2.6, on=0.4, phase=k * 0.87, h=7.0)
             for k, x in enumerate((-123.0, -115.0, -107.0))]
    c.node(-127.0, 20.0, -60.0, WALK, haz=vents[0])
    c.node(-119.0, 20.0, -60.0, WALK, haz=vents[1])
    c.node(-111.0, 20.0, -60.0, WALK, haz=vents[2])
    c.node(-103.0, 20.0, -60.0)


def _skull(c: Course, rng: random.Random) -> None:
    """Checkpoint 1: the skull of the dragon whose spine is the bridge,
    lying with its jaws open across the way -- in through its mouth and out
    of the back of its cranium."""
    b = c.b
    y = 20.0
    c.deck(-100.0, -72.0, -72.0, -48.0, y, colour=ROCK_LIGHT, skip=("x0",))
    _root(b, -86.0, -60.0, 26.0, 22.0, y - 2.4)
    # the lower jaw lying either side of the way, its teeth up
    for zc in (-65.0, -55.0):
        b.box([-93.0, y + 0.8, zc], [10.0, 1.6, 1.6], BONE)
        for x in (-97.0, -94.5, -92.0, -89.5):
            b.cone([x, y + 2.7, zc], [0.9, 2.2, 0.9], BONE_DARK)
    # the snout overhead, narrowing to its nose, a ridge along it, its teeth hanging
    b.box([-94.0, y + 9.2, -60.0], [8.0, 2.4, 10.0], BONE)
    b.box([-99.5, y + 8.9, -60.0], [3.0, 2.2, 7.4], BONE)
    b.box([-95.0, y + 10.8, -60.0], [6.0, 0.8, 3.0], BONE_DARK)
    for x, half in ((-100.3, 3.3), (-98.8, 3.3), (-96.8, 4.3), (-94.3, 4.3), (-91.8, 4.3)):
        top = y + (7.8 if x < -98.0 else 8.0)
        for e in (-1.0, 1.0):
            b.cone([x, top - 0.7, -60.0 + e * half], [0.8, 1.4, 0.8], BONE_DARK, collide=False, r=[math.pi, 0.0, 0.0])
    for zc in (-61.6, -58.4):
        b.box([-100.0, y + 10.05, zc], [1.0, 0.1, 1.2], "#1a0a14", collide=False)
    # the cranium: its sides, cheekbones along them, and its vault
    for z0, z1 in ((-67.0, -64.6), (-55.4, -53.0)):
        b.box([-87.0, y + 5.0, (z0 + z1) / 2.0], [10.0, 10.0, z1 - z0], BONE)
    for zc in (-67.4, -52.6):
        b.box([-88.0, y + 7.5, zc], [8.0, 1.0, 0.8], BONE_DARK)
    b.box([-88.0, y + 11.5, -60.0], [12.0, 3.0, 14.0], BONE)
    # its eye sockets glaring down the bridge, embers still glowing in them,
    # heavy brows over them
    for zc in (-64.0, -56.0):
        b.box([-94.1, y + 11.7, zc], [0.2, 1.8, 3.0], "#1a0a14", collide=False)
        b.sphere([-94.25, y + 11.7, zc], [0.8, 1.2, 1.8], LAVA, collide=False, material="neon")
        b.box([-94.6, y + 13.2, zc], [1.6, 0.8, 3.8], BONE_DARK)
    # the horns, curving up off its brow and back over the vault
    for zc in (-65.4, -54.6):
        px, py = -92.0, y + 13.0
        for k in range(6):
            th = 0.25 + k * 0.3
            length = 3.0 - k * 0.3
            dx, dy = math.sin(th), math.cos(th)
            w = 1.7 - k * 0.22
            b.box([px + dx * length / 2.0, py + dy * length / 2.0, zc], [w, length + 0.3, w],
                  BONE_DARK if k % 2 else BONE, collide=False, r=[0.0, 0.0, -th])
            px += dx * length
            py += dy * length
    _crystals(b, rng, -87.0, y + 13.0, -59.0, n=4, s=0.8)
    # old bones about the rock, and two fires either side of the way out
    for k in range(6):
        bx, bz = rng.uniform(-80.0, -74.0), rng.choice((-1.0, 1.0)) * rng.uniform(6.0, 10.0) - 60.0
        b.box([bx, y + 0.3, bz], [0.5, 0.5, rng.uniform(2.0, 3.6)], BONE, collide=False,
              r=[0.0, rng.uniform(0.2, 2.9), 0.0])
    for zc in (-69.5, -50.5):
        _torch(b, -73.5, y, zc)
    c.node(-95.0, y, -60.0)
    c.node(-86.0, y, -60.0)
    c.checkpoint(-77.0, y, -60.0, "the skull", yaw=math.pi / 2.0)
    c.power(-80.0, y, -68.0)
    c.node(-74.0, y, -60.0, JUMP)


def _hoard(c: Course, rng: random.Random) -> None:
    """The last two vertebrae, then the hoard: gold heaped along the
    mountain's side, and gold orbs rolling out from under three arches in
    it, across the way and off the edge."""
    b = c.b
    c.stones([(-67.0, 21.0, -60.0), (-59.0, 22.0, -60.0)], size=6.0, colour=BONE, shape="cyl")
    for x, y in ((-67.0, 21.0), (-59.0, 22.0)):
        b.cone([x, y - 4.0, -60.0], [4.2, 5.0, 4.2], BONE_DARK, collide=False, r=[math.pi, 0.0, 0.0])
    c.node(-67.0, 21.0, -60.0, JUMP)
    c.node(-59.0, 22.0, -60.0, JUMP)
    for x0, x1, y in ((-53.0, -39.0, 23.0), (-39.0, -27.0, 25.0), (-27.0, -14.0, 27.0)):
        _ledge(c, x0, x1, -66.0, -40.0, y)
    lanes = []
    for k, (xl, y, period, ph) in enumerate(((-44.0, 23.0, 2.6, 0.0), (-32.0, 25.0, 2.8, 0.9),
                                             (-20.0, 27.0, 3.0, 1.8))):
        lanes.append(c.roller(xl, y, -46.0, xl, y, -66.5, r=1.8, period=period, travel=1.0, phase=ph, look="orb"))
        for e in (-1.0, 1.0):
            b.box([xl + e * 2.5, y + 3.0, -46.5], [1.0, 6.0, 1.0], GOLD, material="metal")
        b.box([xl, y + 6.5, -46.5], [6.0, 1.0, 1.4], GOLD_DEEP, material="metal")
        b.sphere([xl, y + 7.6, -46.5], [1.6, 1.6, 1.6], GEMS[k], material="neon", collide=False)
    for x0, x1, y in ((-52.6, -47.0, 23.0), (-38.8, -35.0, 25.0), (-26.8, -23.0, 27.0), (-17.0, -14.4, 27.0)):
        _heap(b, rng, x0, x1, -52.0, -40.4, y)
    _chest(b, -50.5, 23.0, -53.2)
    _chest(b, -24.0, 27.0, -53.2)
    for x, y in ((-52.0, 23.0), (-15.0, 27.0)):
        _torch(b, x, y, -65.2)
    c.node(-50.5, 23.0, -60.0, WALK, haz=lanes[0])
    c.node(-38.0, 25.0, -60.0, WALK, haz=lanes[1])
    c.node(-26.0, 27.0, -60.0, WALK, haz=lanes[2])
    c.node(-15.5, 27.0, -60.0, crumble=["gold%d" % k for k in range(4)])
    # the crumbling stacks of coin over the chasm
    for k in range(4):
        x0 = -14.0 + k * 8.0
        c.crumble("gold%d" % k, x0, x0 + 8.0, -64.0, -56.0, 27.0, GOLD if k % 2 else GOLD_DEEP)
        c.node(x0 + 4.0, 27.0, -60.0)


def _vault(c: Course, rng: random.Random) -> None:
    """Checkpoint 2: the vault, a shelf heaped with the best of it -- and a
    lava vent in its corner whose thermal climbs the mountain's flank."""
    b = c.b
    y = 27.0
    _ledge(c, 18.0, 56.0, -72.0, -40.0, y)
    _heap(b, rng, 19.0, 26.0, -71.5, -66.0, y)
    _heap(b, rng, 44.0, 55.0, -71.5, -63.0, y)
    _chest(b, 34.0, y, -68.5)
    _chest(b, 52.0, y, -58.5)
    # a fallen knight's kit: helmet, shield and sword
    b.sphere([39.0, y + 0.7, -69.5], [1.4, 1.4, 1.4], "#b8bcc8", material="metal")
    b.cyl([40.6, y + 0.15, -68.6], [2.2, 0.3, 2.2], "#3a5ab8", collide=False)
    b.box([37.2, y + 0.12, -68.2], [0.5, 0.18, 3.4], "#d8dce4", collide=False, material="metal", r=[0.0, 0.6, 0.0])
    for x, z, s in ((54.0, -46.0, 1.4), (20.0, -44.0, 1.2), (36.0, -71.0, 0.9)):
        _crystals(b, rng, x, y, z, n=4, s=s)
    c.updraft(45.0, 53.0, -46.0, -40.0, y, 48.0, lift=24.0, look="dragon")
    for e in (-1.0, 1.0):
        b.box([49.0 + e * 4.6, y + 0.6, -43.0], [1.2, 1.2, 6.4], ROCK_DARK)
        b.box([49.0 + e * 4.6, y + 1.25, -43.0], [0.8, 0.1, 5.6], LAVA, material="neon", collide=False)
    _torch(b, 19.5, y, -54.0)
    _torch(b, 19.5, y, -66.0)
    c.node(21.0, y, -60.0)
    c.checkpoint(30.0, y, -60.0, "the vault", yaw=math.pi / 4.0)
    c.power(26.0, y, -52.0)
    c.node(38.0, y, -52.0)
    c.node(49.0, y, -50.0)
    c.node(49.0, y, -43.0, WALK, lift=1)


def _ember_ledge(c: Course, rng: random.Random) -> None:
    """Up the flank: the ember ledge, two vents across it, and a second
    thermal off its far end up to where the tail hangs."""
    b = c.b
    y = 44.0
    _ledge(c, 42.0, 56.0, -34.0, -4.0, y)
    # the vents well up the ledge from where the thermal sets you down, so
    # nobody drifting in lands in one
    jets = [c.flames(42.6, 55.4, -25.5, -22.5, y, period=2.4, on=0.4, phase=0.0, h=7.0),
            c.flames(42.6, 55.4, -16.5, -13.5, y, period=2.4, on=0.4, phase=1.2, h=7.0)]
    c.updraft(45.0, 53.0, -10.0, -4.0, y, 66.0, lift=24.0, look="dragon")
    for e in (-1.0, 1.0):
        b.box([49.0 + e * 4.6, y + 0.6, -7.0], [1.2, 1.2, 6.0], ROCK_DARK)
        b.box([49.0 + e * 4.6, y + 1.25, -7.0], [0.8, 0.1, 5.4], LAVA, material="neon", collide=False)
    for x, z in ((42.8, -33.2), (55.2, -33.2), (42.8, -19.5), (55.2, -19.5)):
        _crystals(b, rng, x, y, z, n=3, s=0.7)
    _crack(b, rng, 56.0, y - 1.0, -24.0, (1.0, 0.0), n=4)
    _crack(b, rng, 42.0, y - 1.0, -15.0, (-1.0, 0.0), n=4)
    c.node(49.0, y, -30.0, WALK, haz=jets[0])
    c.node(49.0, y, -19.5, WALK, haz=jets[1])
    c.node(49.0, y, -11.0)
    c.node(49.0, y, -7.0, WALK, lift=1)


def _tail_hall(c: Course, rng: random.Random) -> None:
    """The ledge the sleeping dragon's tail hangs down to, sweeping it."""
    b = c.b
    y = 62.0
    _ledge(c, 36.0, 62.0, -2.0, 42.0, y)
    tail = c.sweeper(49.0, y, 14.0, 11.0, w=1.6, h=2.2, arms=1, speed=1.0, look="tail")
    b.cyl([49.0, y + 5.7, 14.0], [1.8, 1.8, 1.8], SCALE_DARK)
    for k in range(9):
        a = k * 0.7 + 0.3
        rr = rng.uniform(4.0, 10.0)
        b.box([49.0 + math.cos(a) * rr, y + 0.03, 14.0 + math.sin(a) * rr], [0.3, 0.06, rng.uniform(2.0, 3.6)],
              "#2a1a2a", collide=False, r=[0.0, a + 0.4, 0.0])
    for x, z in ((36.8, -1.2), (61.2, -1.2), (61.2, 41.2), (36.8, 22.0)):
        _crystals(b, rng, x, y, z, n=4, s=0.8)
    _torch(b, 61.0, y, 8.0)
    _torch(b, 61.0, y, 22.0)
    c.node(49.0, y, 0.0, WALK, haz=tail)
    c.node(40.0, y, 14.0)
    c.node(48.0, y, 28.0)
    c.checkpoint(46.0, y, 34.0, "the tail", yaw=math.pi / 4.0)
    c.power(56.0, y, 36.0)


def _breath_ledge(c: Course, rng: random.Random) -> None:
    """The breath ledge along the north face, the vents in it bursting one
    after another, orange and blue, and the pad at its end that throws you
    up onto the roost."""
    b = c.b
    for x0, x1, y in ((14.0, 36.0, 62.0), (-8.0, 14.0, 64.0), (-26.0, -8.0, 66.0)):
        _ledge(c, x0, x1, 26.0, 40.0, y)
    vents = [c.flames(28.5, 31.5, 26.6, 39.4, 62.0, period=2.8, on=0.36, phase=0.0, h=7.0),
             c.flames(20.5, 23.5, 26.6, 39.4, 62.0, period=2.8, on=0.36, phase=0.7, h=7.0, look="blue"),
             c.flames(4.5, 7.5, 26.6, 39.4, 64.0, period=2.8, on=0.36, phase=1.4, h=7.0),
             c.flames(-3.5, -0.5, 26.6, 39.4, 64.0, period=2.8, on=0.36, phase=2.1, h=7.0, look="blue")]
    for x, y in ((33.5, 62.0), (25.5, 62.0), (17.0, 62.0), (10.5, 64.0), (1.5, 64.0), (-6.0, 64.0),
                 (-15.0, 66.0), (-23.0, 66.0)):
        _torch(b, x, y, 39.5, blue=x < 20.0)
    for x, y in ((-24.8, 66.0), (12.5, 64.0)):
        _crystals(b, rng, x, y, 27.0, n=4, s=0.8)
    c.node(36.5, 62.0, 33.0, WALK, haz=vents[0])
    c.node(26.0, 62.0, 33.0, WALK, haz=vents[1])
    c.node(11.0, 64.0, 33.0, WALK, haz=vents[2])
    c.node(2.0, 64.0, 33.0, WALK, haz=vents[3])
    c.node(-6.0, 64.0, 33.0)
    c.node(-12.0, 66.0, 32.0, PAD)
    c.pad(-12.0, 66.0, 32.0, up=46.0, forward=20.0, yaw=math.pi)


def _roost(c: Course, rng: random.Random) -> None:
    """The summit: the sleeping dragon coiled round its rim on its gold,
    its head resting by the finish, its eggs in their nest, its tail hanging
    down the flank to the ledge below."""
    b = c.b
    y = 76.0
    c.deck(-14.0, 14.0, -14.0, 14.0, y, colour=ROCK_LIGHT, under=False)
    # the coil, from the head round by the south to the tail on the east
    n = 17
    for k in range(n):
        f = k / (n - 1)
        phi = -2.95 + (0.33 + 2.95) * f
        d = 6.0 - 2.0 * f
        x, z = math.cos(phi) * 11.0, math.sin(phi) * 11.0
        b.sphere([x, y + d * 0.42, z], [d, d * 0.9, d], SCALE if k % 2 else SCALE_DARK)
        b.sphere([x * 0.92, y + d * 0.25, z * 0.92], [d * 0.8, d * 0.5, d * 0.8], BELLY, collide=False)
        b.cone([x, y + d * 0.84 + 0.5, z], [d * 0.3, 1.4, d * 0.3], BELLY)
    # the tail: off the summit's edge and down to the ledge it sweeps
    x0, z0 = math.cos(0.33) * 11.0, math.sin(0.33) * 11.0
    hx, hy, hz = 49.0, 69.0, 14.0
    m = 24
    for k in range(1, m + 1):
        s = k / m
        x = x0 + (hx - x0) * s
        z = z0 + (hz - z0) * s + math.sin(s * math.tau) * 2.0
        ty = y + 2.4 + (hy - y - 2.4) * s
        d = 3.8 - 1.8 * s
        on_deck = abs(x) < 14.5 and abs(z) < 14.5
        b.sphere([x, ty, z], [d, d * 0.9, d], SCALE if k % 2 else SCALE_DARK, collide=on_deck)
        if k % 3 == 0:
            b.cone([x, ty + d * 0.45 + 0.4, z], [d * 0.3, 1.0, d * 0.3], BELLY, collide=False)
    # the neck rising off the coil, and the head laid down facing the pad
    for k in range(4):
        f = (k + 1) / 5.0
        b.sphere([-10.8 + 0.2 * f, y + 3.0 + 3.0 * f, -2.1 - 2.4 * f], [5.0 - f, 4.6 - f, 5.0 - f],
                 SCALE if k % 2 else SCALE_DARK)
    _dragon_head(b, (-10.6, y + 5.0, -5.0), (0.0, 1.0), s=1.5)
    # the eggs in their nest of bones and gold
    for x, z, d, col in ((3.0, -4.6, 3.2, "#5a2a8a"), (5.6, -3.4, 2.8, "#2a8a8a"), (3.6, -6.6, 3.0, "#8a2a4a")):
        b.sphere([x, y + d * 0.6, z], [d, d * 1.25, d], col, material="metal")
        for sp in range(3):
            a = sp * 2.1 + x
            b.sphere([x + math.cos(a) * d * 0.48, y + d * (0.5 + sp * 0.2), z + math.sin(a) * d * 0.48],
                     [0.5, 0.5, 0.5], GEMS[(sp + int(x)) % len(GEMS)], collide=False, material="neon")
    for k in range(9):
        a = k / 9.0 * math.tau
        b.box([4.0 + math.cos(a) * 3.6, y + 0.35, -5.0 + math.sin(a) * 3.6], [0.5, 0.5, 2.6],
              BONE if k % 2 else "#4a2a1a", collide=False, r=[0.25, a, 0.0])
    for k in range(40):
        a, rr = rng.uniform(0.0, math.tau), rng.uniform(1.0, 7.5)
        b.cyl([math.cos(a) * rr, y + 0.04, math.sin(a) * rr], [0.8, 0.08, 0.8], GOLD, collide=False,
              material="metal")
    _heap(b, rng, -6.0, -2.0, -9.5, -6.5, y)
    _heap(b, rng, 6.5, 9.5, 2.0, 6.0, y)


def build(b: ArenaArea) -> None:
    rng = random.Random(2271)
    b.void = True
    b.kill_y = -60.0
    _below(b, rng)
    _spire(b, rng)
    c = Course(b, THEME)
    _bone_bridge(c, rng)
    _skull(c, rng)
    _hoard(c, rng)
    _vault(c, rng)
    _ember_ledge(c, rng)
    _tail_hall(c, rng)
    _breath_ledge(c, rng)
    _roost(c, rng)
    c.node(-11.0, 76.0, 7.0)
    c.checkpoint(0.0, 76.0, 0.0, "the roost", r=6.0, finish=True)
    c.node(0.5, 76.0, -0.5)
    b.rig("ss_dragon", 0.0, 30.0, 0.0, r=130.0, h=74.0, speed=0.07)
    b.camera(-172.0, 44.0, -104.0, -110.0, 22.0, -60.0)
    b.camera(-104.0, 48.0, -108.0, -50.0, 26.0, -56.0)
    b.camera(92.0, 70.0, -84.0, 46.0, 44.0, -30.0)
    b.camera(-52.0, 104.0, 74.0, 0.0, 70.0, 6.0)
    b.landmark(-114.0, -60.0, "the bone bridge")
    b.landmark(-88.0, -60.0, "the skull")
    b.landmark(-32.0, -50.0, "the hoard")
    b.landmark(2.0, -60.0, "the crumbling gold")
    b.landmark(34.0, -58.0, "the vault")
    b.landmark(49.0, -24.0, "the thermals")
    b.landmark(49.0, 14.0, "the tail")
    b.landmark(10.0, 33.0, "the breath ledge")
    b.landmark(0.0, 0.0, "the roost")
    c.done(fall_y=10.0, twist="dragon_wakes", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#ff7a3a")
