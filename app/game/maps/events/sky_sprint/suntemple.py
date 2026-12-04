"""Sun Temple: a golden step-temple hung in the noon sky over the jungle --
carved sandstone and gold leaf, a feathered serpent at the foot of every
stair, and every trap its builders could think of still working.

The course runs the causeway of the crushers -- great stone heads that
wait overhead, eyes lighting, and slam down -- to the plaza and its sun
stone, climbs the serpent stair against the boulders let go from the top
of it, runs the crumbling bridge over the chasm, gets through the hall
where the serpents breathe fire, crosses the sun disc as it turns, slips
under the sanctum's last two crushers, and climbs the pyramid's great
stair -- a boulder taller than a racer bounding down it -- to the sun
altar on the summit, the sun itself blazing behind it.

The twist: **ECLIPSE** -- the moon crosses the sun, the sky goes dark, and
the temple wakes: the crushers come down nearly twice as fast and the
boulders are let go half as often again.

    start (-140,20,-100) -> causeway of crushers -> CP1 the plaza (-68,20,-100)
    serpent stair (boulders) -> crumbling bridge -> flame hall -> CP2 (46,32,-100)
    sun disc (46,34,-66) -> sanctum crushers -> CP3 the pyramid's foot (46,34,-9)
    the great stair (the boulder) -> FINISH the sun altar (46,58,35)
"""
from __future__ import annotations

import math
import random
from typing import Sequence, Tuple

from ..kit import ArenaArea, flight
from .common import JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#2a7ae8", "horizon": "#d8f0ff", "sun": [0.14, 0.57, 0.81], "clouds": 0.5, "tint": "#fff8e0"}
AMBIENT = "#c8b898"
GROUND = "#2e6a32"
FOG = 900.0

THEME = {
    "deck": "#c8a868", "trim": "#e8b830", "trim_m": "metal", "under": "#8a6a3a", "post": "#a8885a",
    "stone_a": "#b89858", "stone_b": "#a88848", "rail": "#e8b830", "arch": "#8a4a2a",
    "finish": "#e8b830", "glow": "#ffe08a", "pad": "#e8b830", "boost": "#3ac8a8",
    "belt": "#5a3a2a", "roller": "#a8a8a8", "hub": "#a8885a", "start": "#b89858",
    "gate": "#3ac8a8", "look": "sun", "ring": "#e8b830",
}
STONE = "#c8a868"
STONE_DARK = "#8a6a3a"
STONE_LIGHT = "#e0c890"
GOLD = "#e8b830"
JADE = "#3ac8a8"
JADE_DARK = "#1e8a74"
RED = "#c8321e"
TURQ = "#2ab8c8"
BONE = "#f8f0dc"
VINES = ("#3a7a2a", "#4a8a2e", "#2e6a26")
FEATHERS = ("#2ab84a", "#2ab8c8", "#e8b830", "#d83a2a", "#1e8a4a")
GLYPHS = (TURQ, RED, GOLD, JADE)


# ----------------------------------------------------------------- carving
def _obox(b: ArenaArea, o: Sequence[float], facing: Tuple[float, float], f: float, l: float, u: float,
          sf: float, sl: float, su: float, colour: str, **kw) -> None:
    """A box ``f`` ahead of, ``l`` beside and ``u`` above ``o`` for something
    facing ``facing`` (one of the four flat axis directions): ``sf`` long the
    way it faces, ``sl`` across, ``su`` tall."""
    fx, fz = facing
    lx, lz = -fz, fx
    b.box([o[0] + fx * f + lx * l, o[1] + u, o[2] + fz * f + lz * l],
          [abs(fx) * sf + abs(lx) * sl, su, abs(fz) * sf + abs(lz) * sl], colour, **kw)


def _serpent_head(b: ArenaArea, o: Sequence[float], facing: Tuple[float, float], s: float = 1.0,
                  ruff: Tuple[float, float] = (-1.75, 1.75)) -> None:
    """The feathered serpent's head, jaws open towards ``facing``: a jade
    skull, gold brows and lip, fangs, a forked red tongue, eyes that glow,
    and a ruff of quetzal feathers fanned round the back of it.  ``o`` is
    the bottom of the back of its neck; ``ruff`` the angles the feathers fan
    through (0 straight up), so a head beside a path keeps them out of it."""
    _obox(b, o, facing, 1.6 * s, 0.0, 1.4 * s, 3.2 * s, 2.4 * s, 2.8 * s, JADE)
    _obox(b, o, facing, 3.8 * s, 0.0, 2.0 * s, 1.2 * s, 2.0 * s, 1.0 * s, JADE)
    _obox(b, o, facing, 3.3 * s, 0.0, 0.32 * s, 1.8 * s, 2.0 * s, 0.56 * s, JADE_DARK)
    _obox(b, o, facing, 3.7 * s, 0.0, 1.38 * s, 1.4 * s, 2.1 * s, 0.24 * s, GOLD, collide=False, material="metal")
    _obox(b, o, facing, 2.7 * s, 0.0, 2.95 * s, 1.2 * s, 2.6 * s, 0.3 * s, GOLD, collide=False, material="metal")
    _obox(b, o, facing, 4.4 * s, 0.0, 0.66 * s, 1.8 * s, 0.45 * s, 0.12 * s, RED, collide=False)
    for side in (-1.0, 1.0):
        _obox(b, o, facing, 5.35 * s, side * 0.22 * s, 0.66 * s, 0.3 * s, 0.2 * s, 0.12 * s, RED, collide=False)
        _obox(b, o, facing, 4.1 * s, side * 0.7 * s, 1.0 * s, 0.3 * s, 0.3 * s, 0.55 * s, BONE, collide=False)
        _obox(b, o, facing, 4.0 * s, side * 0.4 * s, 0.75 * s, 0.25 * s, 0.25 * s, 0.3 * s, BONE, collide=False)
        _obox(b, o, facing, 2.6 * s, side * 1.22 * s, 2.2 * s, 0.7 * s, 0.06 * s, 0.45 * s, "#ff3a2a",
              collide=False, material="neon")
        _obox(b, o, facing, 4.42 * s, side * 0.5 * s, 2.2 * s, 0.06 * s, 0.3 * s, 0.25 * s, "#0a1a14", collide=False)
    fx, fz = facing
    lo, hi = ruff
    length, n = 3.4 * s, 9
    reach = length * 0.5 + 0.9 * s
    for k in range(n):
        th = lo + (hi - lo) * k / (n - 1)
        col = FEATHERS[k % len(FEATHERS)]
        if fx:      # facing along x: the ruff stands across it, in the z-y plane
            b.box([o[0] + fx * 0.25 * s, o[1] + 1.5 * s + math.cos(th) * reach, o[2] + math.sin(th) * reach],
                  [0.2 * s, length, 0.8 * s], col, collide=False, r=[th, 0.0, 0.0])
        else:
            b.box([o[0] - math.sin(th) * reach, o[1] + 1.5 * s + math.cos(th) * reach, o[2] + fz * 0.25 * s],
                  [0.8 * s, length, 0.2 * s], col, collide=False, r=[0.0, 0.0, th])


def _stela(b: ArenaArea, x: float, y: float, z: float, facing: Tuple[float, float], h: float = 7.0) -> None:
    """A carved stela: a standing stone, rows of glyphs cut in its face, a
    gold cap."""
    o = (x, y, z)
    _obox(b, o, facing, 0.0, 0.0, h / 2.0, 1.0, 2.0, h, STONE_DARK)
    _obox(b, o, facing, 0.0, 0.0, h + 0.3, 1.2, 2.4, 0.6, GOLD, material="metal")
    for row in range(4):
        for col in (-0.5, 0.5):
            _obox(b, o, facing, 0.52, col, 1.4 + row * 1.35, 0.06, 0.7, 0.9, GLYPHS[(row + int(col + 1)) % 4])


def _brazier(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    b.box([x, y + 0.8 * s, z], [1.4 * s, 1.6 * s, 1.4 * s], STONE_DARK)
    b.cyl([x, y + 1.9 * s, z], [2.4 * s, 0.6 * s, 2.4 * s], GOLD, material="metal")
    b.rig("ss_torch", x, y + 2.2 * s, z, s=0.55 * s, wind=[0.3, 0.1])


def _drape(b: ArenaArea, rng: random.Random, x0: float, x1: float, z: float, top: float, out: float,
           n: int, longest: float = 3.4) -> None:
    """Vines hanging down a face that runs along x at ``z`` (``out`` the way
    it faces, +1 or -1), from ``top``, with leaves on them."""
    for _ in range(n):
        x = rng.uniform(x0 + 0.4, x1 - 0.4)
        h = rng.uniform(1.2, longest)
        zc = z + out * 0.15
        b.box([x, top - h / 2.0, zc], [0.24, h, 0.3], rng.choice(VINES), collide=False)
        for k in range(int(h / 0.9)):
            b.sphere([x + (0.18 if k % 2 else -0.18), top - 0.5 - k * 0.9, zc + out * 0.1], [0.6, 0.4, 0.5],
                     rng.choice(VINES), collide=False)


def _drape_x(b: ArenaArea, rng: random.Random, z0: float, z1: float, x: float, top: float, out: float,
             n: int, longest: float = 3.4) -> None:
    """The same down a face that runs along z at ``x``."""
    for _ in range(n):
        z = rng.uniform(z0 + 0.4, z1 - 0.4)
        h = rng.uniform(1.2, longest)
        xc = x + out * 0.15
        b.box([xc, top - h / 2.0, z], [0.3, h, 0.24], rng.choice(VINES), collide=False)
        for k in range(int(h / 0.9)):
            b.sphere([xc + out * 0.1, top - 0.5 - k * 0.9, z + (0.18 if k % 2 else -0.18)], [0.5, 0.4, 0.6],
                     rng.choice(VINES), collide=False)


def _sun_face(b: ArenaArea, x: float, y: float, z: float, facing: Tuple[float, float], r: float) -> None:
    """The sun's face in gold on a wall: a disc, a turquoise ring, rays, eyes
    and the god's flint-knife tongue.  (x, y, z) is the middle of the wall
    face it is set on; ``facing`` the way that face looks."""
    fx, fz = facing
    rot = [0.0, 0.0, math.pi / 2.0] if fx else [math.pi / 2.0, 0.0, 0.0]
    b.cyl([x + fx * 0.3, y, z + fz * 0.3], [r * 2.0, 0.6, r * 2.0], GOLD, collide=False, material="metal", r=rot)
    b.cyl([x + fx * 0.65, y, z + fz * 0.65], [r * 1.5, 0.1, r * 1.5], TURQ, collide=False, r=rot)
    b.cyl([x + fx * 0.75, y, z + fz * 0.75], [r * 1.2, 0.1, r * 1.2], STONE_LIGHT, collide=False, r=rot)
    o = (x, y, z)
    # eyes, mouth and tongue run back through the disc to the wall itself
    for side in (-1.0, 1.0):
        _obox(b, o, facing, 0.45, side * r * 0.28, r * 0.18, 0.9, r * 0.22, r * 0.14, "#2a1a10", collide=False)
    _obox(b, o, facing, 0.45, 0.0, -r * 0.25, 0.9, r * 0.3, r * 0.08, "#2a1a10", collide=False)
    _obox(b, o, facing, 0.5, 0.0, -r * 0.42, 1.0, r * 0.14, r * 0.36, "#4a4a5a", collide=False)
    # the rays, round the disc in its plane
    for k in range(12):
        a = (k + 0.5) / 12.0 * math.tau
        dist = r * 1.22
        if fx:
            b.box([x + fx * 0.3, y + math.cos(a) * dist, z + math.sin(a) * dist], [0.3, r * 0.5, r * 0.22],
                  GOLD, collide=False, material="metal", r=[a, 0.0, 0.0])
        else:
            b.box([x - math.sin(a) * dist, y + math.cos(a) * dist, z + fz * 0.3], [r * 0.22, r * 0.5, 0.3],
                  GOLD, collide=False, material="metal", r=[0.0, 0.0, a])


# ----------------------------------------------------------------- the sky
JUNGLE = -70.0              # the canopy floor, far under the clouds


def _jungle(b: ArenaArea, rng: random.Random) -> None:
    """The jungle far below, through the gaps in the cloud: a canopy of
    crowns to the horizon, a river winding through it, and the old cities'
    pyramids standing up out of the trees into the cloud."""
    g = JUNGLE
    b.box([0.0, g - 0.5, 0.0], [900.0, 1.0, 900.0], "#2a5226")
    greens = ("#2e7a32", "#3a8a3a", "#2a6a2e", "#4a9a3a", "#5aa83a", "#24602a")
    for k in range(260):
        x, z = rng.uniform(-440.0, 440.0), rng.uniform(-440.0, 440.0)
        d = rng.uniform(22.0, 52.0)
        b.sphere([x, g + d * 0.22, z], [d, d * 0.55, d], greens[k % len(greens)], collide=False)
    for k in range(7):
        x = -420.0 + k * 140.0
        b.box([x, g + 0.08, 30.0 + math.sin(k) * 50.0], [150.0, 0.16, 22.0], "#4ab8c8", collide=False,
              r=[0.0, 0.25 * math.cos(k), 0.0], material="glass", alpha=0.8)
    for x, z, w in ((-300.0, -260.0, 90.0), (320.0, -220.0, 70.0), (-280.0, 280.0, 80.0), (300.0, 300.0, 100.0),
                    (-60.0, 330.0, 70.0)):
        for t in range(5):
            tw = w * (1.0 - t * 0.17)
            b.box([x, g + 11.0 + t * 22.0, z], [tw, 22.0, tw], (STONE, STONE_DARK)[t % 2])
        b.box([x, g + 116.0, z], [w * 0.2, 12.0, w * 0.2], GOLD, material="metal")


def _root(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, depth: float = 0.0) -> None:
    """The rock a platform was cut from, tapering away under it into the
    sky like an upside-down crag; ``top`` is where it meets the platform."""
    h = depth or max(w, d) * 0.9 + 8.0
    b.cone([x, top - h / 2.0, z], [w, h, d], STONE_DARK, r=[math.pi, 0.0, 0.0])
    b.cone([x + w * 0.12, top - h * 0.32, z - d * 0.1], [w * 0.62, h * 0.64, d * 0.62], "#7a5a32",
           r=[math.pi, 0.0, 0.0])


def _isle(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, r: float) -> None:
    """A crag of the temple's mountain floating free in the sky: rock
    tapering under it, grass on top, a broken colonnade, and a waterfall
    pouring off its lip into the clouds."""
    b.cone([x, y - r * 0.8, z], [r * 2.0, r * 1.6, r * 2.0], STONE_DARK, r=[math.pi, 0.0, 0.0])
    b.cyl([x, y - 0.6, z], [r * 2.0, 1.2, r * 2.0], "#3a8a3a")
    for k in range(4):
        a = k / 4.0 * math.tau + rng.uniform(-0.3, 0.3)
        h = rng.choice((2.0, 4.5, 6.0, 6.0))
        cx, cz = x + math.cos(a) * r * 0.45, z + math.sin(a) * r * 0.45
        b.cyl([cx, y + h / 2.0, cz], [1.4, h, 1.4], STONE)
        b.cyl([cx, y + h + 0.2, cz], [1.8, 0.4, 1.8], STONE_LIGHT)
    b.box([x, y + 0.4, z], [r * 0.5, 0.8, r * 0.5], STONE_LIGHT)
    b.rig("pb_falls", x + r * 0.95, y - 0.2, z, yaw=math.pi / 2.0, w=r * 0.35, drop=r * 2.2)


# ------------------------------------------------------------- the course
def _causeway(c: Course, rng: random.Random) -> None:
    b = c.b
    c.start(-140.0, 20.0, -100.0, math.pi / 2.0)
    c.node(-133.0, 20.0, -100.0)
    # the causeway: a stone road between parapets, and three crusher heads
    # hung over it on the hammer clock, one after another
    c.deck(-129.0, -80.0, -107.0, -93.0, 20.0, skip=("x0", "x1", "z0", "z1"))
    for z0, z1 in ((-107.1, -105.7), (-94.3, -92.9)):
        b.box([-104.5, 19.7, (z0 + z1) / 2.0], [49.0, 6.6, z1 - z0], STONE_DARK)
        b.box([-104.5, 23.2, (z0 + z1) / 2.0], [49.0, 0.4, z1 - z0 + 0.3], STONE_LIGHT)
    _drape(b, rng, -129.0, -80.0, -107.1, 23.0, -1.0, 9)
    _drape(b, rng, -129.0, -80.0, -92.9, 23.0, 1.0, 9)
    _root(b, -104.5, -100.0, 46.0, 13.0, 16.4, depth=30.0)
    _root(b, -140.0, -100.0, 20.0, 30.0, 17.6)
    crush = []
    for k, x in enumerate((-116.0, -103.0, -90.0)):
        crush.append(c.crusher(x - 4.0, x + 4.0, -105.4, -94.6, 20.0, up=9.0, period=3.0, phase=k * 1.0,
                               thick=4.0, look="stone", frame=STONE_DARK))
        for zc in (-106.1, -93.9):
            b.box([x, 35.6, zc], [1.4, 1.2, 1.4], GOLD, material="metal", collide=False)
            b.rig("ss_torch", x, 36.2, zc, s=0.35, wind=[0.2, 0.0])
    c.node(-124.0, 20.0, -100.0, WALK, haz=crush[0])
    c.node(-109.5, 20.0, -100.0, WALK, haz=crush[1])
    c.node(-96.5, 20.0, -100.0, WALK, haz=crush[2])
    c.node(-83.0, 20.0, -100.0)


def _plaza(c: Course, rng: random.Random) -> None:
    """Checkpoint 1: the plaza, the sun stone inlaid in it, stelae at its
    corners, the serpent stair rising off its far side."""
    b = c.b
    c.deck(-80.0, -56.0, -112.0, -88.0, 20.0, skip=("x0", "x1"))
    _root(b, -68.0, -100.0, 22.0, 22.0, 17.6)
    # the sun stone: twenty day-signs round the checkpoint's ring
    for k in range(20):
        a = k / 20.0 * math.tau
        b.box([-68.0 + math.cos(a) * 9.6, 20.04, -100.0 + math.sin(a) * 9.6], [1.5, 0.08, 1.5],
              GLYPHS[k % 4], collide=False, r=[0.0, -a, 0.0], alpha=0.92)
    for x, z, face in ((-77.0, -109.5, (1.0, 0.0)), (-77.0, -90.5, (1.0, 0.0))):
        _stela(b, x, 20.0, z, face)
    for x, z in ((-58.0, -110.0), (-58.0, -90.0)):
        _brazier(b, x, 20.0, z)
    _drape(b, rng, -80.0, -56.0, -112.0, 19.4, -1.0, 6)
    _drape(b, rng, -80.0, -56.0, -88.0, 19.4, 1.0, 6)
    c.node(-74.0, 20.0, -100.0)
    c.checkpoint(-68.0, 20.0, -100.0, "the plaza", yaw=math.pi / 2.0)
    c.power(-64.0, 20.0, -108.0)


def _serpent_stair(c: Course) -> None:
    """Up the serpent stair, its balustrades the serpents' bodies and their
    heads at its foot, a boulder let go from the top every few seconds."""
    b = c.b
    flight(b, "x", -56.0, -32.0, -104.0, -96.0, 20.0, 32.0, STONE, fill=14.0)
    for i in range(6):
        x0 = -56.0 + i * 4.0
        top = 22.0 + i * 2.0 + 1.4
        for z0, z1 in ((-105.2, -104.0), (-96.0, -94.8)):
            b.box([x0 + 2.0, (14.0 + top) / 2.0, (z0 + z1) / 2.0], [4.0, top - 14.0, z1 - z0], STONE_LIGHT)
            b.box([x0 + 2.0, top + 0.3, (z0 + z1) / 2.0], [4.0, 0.6, z1 - z0], JADE)
            b.box([x0 + 2.0, top - 1.0, z0 if z0 < -100.0 else z1], [1.0, 0.8, 0.08], GOLD, collide=False,
                  material="metal")
    _root(b, -42.0, -100.0, 30.0, 14.0, 14.0, depth=28.0)
    _serpent_head(b, (-56.0, 20.0, -104.6), (-1.0, 0.0), ruff=(-1.75, 0.35))
    _serpent_head(b, (-56.0, 20.0, -95.4), (-1.0, 0.0), ruff=(-0.35, 1.75))
    # the boulder gate over the top of the stair, the sun on its lintel
    for zc in (-105.8, -94.2):
        b.box([-34.2, 31.0, zc], [2.4, 34.0, 1.2], STONE_DARK)
    b.box([-34.2, 49.2, -100.0], [2.4, 2.4, 14.4], STONE)
    b.box([-34.2, 50.6, -100.0], [2.8, 0.4, 15.0], GOLD, material="metal")
    _sun_face(b, -35.4, 49.2, -100.0, (-1.0, 0.0), 2.6)
    # the boulder rides the stair's nosings down to the plaza
    boulder = c.roller(-36.57, 32.0, -100.0, -60.57, 20.0, -100.0, r=2.4, period=5.0, travel=1.5, look="boulder")
    c.node(-65.5, 20.0, -100.0, WALK, haz=boulder)
    # the landing at the top, and the crumbling bridge over the chasm
    c.deck(-32.0, -26.0, -106.0, -94.0, 32.0, skip=("x0", "x1"))
    for zc in (-105.2, -94.8):
        b.box([-27.0, 33.5, zc], [1.2, 3.0, 1.2], JADE)
        b.cyl([-27.0, 35.3, zc], [1.8, 0.6, 1.8], GOLD, material="metal")
        b.rig("ss_torch", -27.0, 35.6, zc, s=0.4, wind=[0.3, 0.0])
    c.node(-29.0, 32.0, -100.0, crumble=["slab%d" % k for k in range(4)])
    for k in range(4):
        x0 = -26.0 + k * 8.0
        c.crumble("slab%d" % k, x0, x0 + 8.0, -104.0, -96.0, 32.0, STONE if k % 2 else "#b89858")
        c.node(x0 + 4.0, 32.0, -100.0)


def _flame_hall(c: Course, rng: random.Random) -> None:
    """The hall of the serpents: high carved walls, a serpent's head over
    each grate in the floor, and the fire coming up through them in turn."""
    b = c.b
    y = 32.0
    c.deck(6.0, 34.0, -106.0, -94.0, y, skip=("x0", "x1", "z0", "z1"))
    _root(b, 20.0, -100.0, 28.0, 15.0, 28.0, depth=30.0)
    for side, (z0, z1) in ((-1.0, (-107.6, -106.0)), (1.0, (-94.0, -92.4))):
        inner = z1 if side < 0 else z0
        b.box([20.0, 37.0, (z0 + z1) / 2.0], [28.0, 18.0, z1 - z0], STONE)
        b.box([20.0, 46.3, (z0 + z1) / 2.0], [28.0, 0.6, z1 - z0 + 0.4], GOLD, material="metal")
        # pilasters between the heads, the frieze along the top, glyph panels
        for x in (7.0, 15.5, 23.5, 33.0):
            b.box([x, 37.0, inner - side * 0.25], [1.4, 10.0, 0.5], STONE_LIGHT)
            b.rig("ss_torch", x, 42.6, inner - side * 0.7, s=0.35, wind=[0.0, -side * 0.2])
            b.box([x, 42.2, inner - side * 0.7], [0.8, 0.4, 0.4], GOLD, material="metal", collide=False)
        b.box([20.0, 44.0, inner - side * 0.1], [28.0, 1.2, 0.2], RED, collide=False)
        for k in range(14):
            b.box([7.5 + k * 1.95, 44.0, inner - side * 0.25], [0.9, 0.7, 0.1], GLYPHS[k % 4], collide=False)
        _drape(b, rng, 6.0, 34.0, z0 if side < 0 else z1, 46.0, side, 8, longest=5.0)
    jets = []
    for k, x in enumerate((11.5, 19.5, 27.5)):
        jets.append(c.flames(x - 1.5, x + 1.5, -105.4, -94.6, y, period=3.0, on=0.4, phase=k * 1.0, h=7.0))
        _serpent_head(b, (x, 38.4, -106.0), (0.0, 1.0), s=0.8)
        _serpent_head(b, (x, 38.4, -94.0), (0.0, -1.0), s=0.8)
    # the portals at either end, the sun on each lintel
    for xc, face in ((6.0, (-1.0, 0.0)), (34.0, (1.0, 0.0))):
        b.box([xc, 47.6, -100.0], [2.4, 2.4, 16.4], STONE_DARK)
        _sun_face(b, xc + face[0] * 1.2, 47.6, -100.0, face, 1.0)
    c.node(8.0, y, -100.0, WALK, haz=jets[0])
    c.node(15.5, y, -100.0, WALK, haz=jets[1])
    c.node(23.5, y, -100.0, WALK, haz=jets[2])
    c.node(31.0, y, -100.0)
    # checkpoint 2: the court of the sun
    c.deck(34.0, 58.0, -112.0, -88.0, y, skip=("x0",))
    _root(b, 46.0, -100.0, 22.0, 22.0, y - 2.4)
    _stela(b, 37.0, y, -110.5, (0.0, 1.0))
    _stela(b, 37.0, y, -89.5, (0.0, -1.0))
    _brazier(b, 56.0, y, -110.0)
    _brazier(b, 56.0, y, -90.0)
    _drape(b, rng, 34.0, 58.0, -112.0, y - 0.6, -1.0, 6)
    _drape_x(b, rng, -112.0, -88.0, 58.0, y - 0.6, 1.0, 6)
    c.node(39.0, y, -100.0)
    c.checkpoint(46.0, y, -100.0, "the flame hall", yaw=math.pi / 4.0)
    c.power(54.0, y, -106.0)
    c.node(46.0, y, -90.0, JUMP)


def _sun_disc_and_sanctum(c: Course, rng: random.Random) -> None:
    b = c.b
    y = 34.0
    # the sun disc: a turntable of gold set in a stone square, braziers at
    # its corners
    c.turntable(46.0, y, -66.0, 11.0, w=0.5, look="sun", skip=("z1",))
    _root(b, 46.0, -66.0, 24.0, 24.0, y - 2.4)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            _brazier(b, 46.0 + sx * 11.6, y, -66.0 + sz * 11.6, s=0.8)
    _drape(b, rng, 33.4, 58.6, -78.6, y - 0.6, -1.0, 7)
    c.node(46.0, y, -76.0)
    c.node(46.0, y, -56.0)
    # the sanctum: a way between carved walls, two crushers across it
    c.deck(40.0, 52.0, -53.4, -20.0, y, skip=("x0", "x1", "z0", "z1"))
    for side, (x0, x1) in ((-1.0, (38.4, 40.0)), (1.0, (52.0, 53.6))):
        inner = x1 if side < 0 else x0
        b.box([(x0 + x1) / 2.0, 38.0, -36.7], [x1 - x0, 20.0, 33.4], STONE)
        b.box([(x0 + x1) / 2.0, 48.2, -36.7], [x1 - x0 + 0.4, 0.4, 33.4], GOLD, material="metal")
        for z in (-50.0, -37.0, -23.0):
            b.box([inner - side * 0.25, 38.0, z], [0.5, 8.0, 2.0], STONE_LIGHT)
            b.box([inner - side * 0.6, 41.8, z], [0.4, 0.4, 0.8], GOLD, material="metal", collide=False)
            b.rig("ss_torch", inner - side * 0.6, 42.2, z, s=0.35, wind=[-side * 0.2, 0.0])
        for k in range(12):
            b.box([inner - side * 0.05, 45.0, -51.6 + k * 2.6], [0.1, 1.2, 1.2], GLYPHS[k % 4], collide=False)
        _drape_x(b, rng, -53.4, -20.0, x0 if side < 0 else x1, 48.0, side, 8, longest=5.0)
    _root(b, 46.0, -36.7, 15.0, 32.0, 28.0)
    crush = [c.crusher(40.6, 51.4, -46.0, -40.0, y, up=9.0, period=3.0, phase=0.0, thick=4.0, look="stone",
                       frame=STONE_DARK),
             c.crusher(40.6, 51.4, -34.0, -28.0, y, up=9.0, period=3.0, phase=1.5, thick=4.0, look="stone",
                       frame=STONE_DARK)]
    c.node(46.0, y, -50.0, WALK, haz=crush[0])
    c.node(46.0, y, -37.0, WALK, haz=crush[1])
    c.node(46.0, y, -23.0)
    # checkpoint 3: the pyramid's foot
    c.deck(34.0, 58.0, -20.0, 4.0, y, skip=("z0", "z1"))
    _root(b, 46.0, -8.0, 22.0, 22.0, y - 2.4)
    _brazier(b, 36.0, y, -18.0)
    _brazier(b, 56.0, y, -18.0)
    c.node(46.0, y, -16.0)
    c.checkpoint(46.0, y, -9.0, "the sanctum")
    c.power(54.0, y, -12.0)


def _pyramid(c: Course, rng: random.Random) -> None:
    """The great pyramid: five tiers, the stair up the middle of its face
    between its balustrades, a serpent's head either side of its foot, the
    shrine on the summit and the boulder let go down the stair."""
    b = c.b
    flight(b, "z", 4.0, 28.0, 41.0, 51.0, 34.0, 58.0, STONE_LIGHT, fill=30.0)
    for i in range(12):
        z0 = 4.0 + i * 2.0
        top = 36.0 + i * 2.0 + 1.6
        for x0, x1 in ((39.4, 41.0), (51.0, 52.6)):
            b.box([(x0 + x1) / 2.0, (30.3 + top) / 2.0, z0 + 1.0], [x1 - x0, top - 30.3, 2.0], STONE)
    for k in range(5):
        half = 22.0 - 3.0 * k
        z0, z1 = 3.9 + 4.0 * k, 68.0 - 4.0 * k
        top = 38.0 + 4.0 * k
        bot = 30.0 if k == 0 else 33.0 + 4.0 * k
        il, ir = 40.0 - 0.1 * k, 52.0 + 0.1 * k
        for xa, xb in ((46.0 - half, il), (ir, 46.0 + half)):
            b.box([(xa + xb) / 2.0, (bot + top - 0.6) / 2.0, (z0 + z1) / 2.0], [xb - xa, top - 0.6 - bot, z1 - z0],
                  STONE)
            b.box([(xa + xb) / 2.0, top - 0.3, (z0 + z1) / 2.0], [xb - xa, 0.6, z1 - z0], STONE_LIGHT)
            # the panel along each tier's face, red as the old builders painted it
            b.box([(xa + xb) / 2.0, top - 2.2, z0 - 0.06], [xb - xa - 1.2, 1.6, 0.12], RED, collide=False)
            _drape(b, rng, xa, xb, z0, top - 0.6, -1.0, 2 + int((xb - xa) / 6.0), longest=3.2)
        zm = 28.0 + 0.1 * k
        b.box([46.0, (bot + top - 0.6) / 2.0, (zm + z1) / 2.0], [ir - il, top - 0.6 - bot, z1 - zm], STONE)
        b.box([46.0, top - 0.3, (zm + z1) / 2.0], [ir - il, 0.6, z1 - zm], STONE_LIGHT)
    # the rock the pyramid stands on, tapering into the sky under it
    _root(b, 46.0, 36.0, 50.0, 70.0, 30.0, depth=56.0)
    _serpent_head(b, (40.2, 34.0, 4.0), (0.0, -1.0), ruff=(-0.35, 1.75))
    _serpent_head(b, (51.8, 34.0, 4.0), (0.0, -1.0), ruff=(-1.75, 0.35))
    # the boulder: taller than a racer, let go from the top of the stair
    boulder = c.roller(46.0, 58.0, 24.76, 46.0, 34.0, 0.76, r=3.0, period=5.0, travel=1.6, look="boulder")
    c.node(46.0, 34.0, -4.0, WALK, haz=boulder)
    # the summit
    y = 58.0
    b.box([46.0, 55.15, 38.0], [15.6, 3.3, 19.6], STONE)
    c.deck(38.0, 54.0, 28.0, 48.0, y, colour=STONE_LIGHT, skip=("z0",), under=False)
    c.node(46.0, y, 31.0)
    _shrine(c, y)
    c.checkpoint(46.0, y, 35.0, "the sun altar", r=6.0, finish=True)
    c.node(46.0, y, 36.0)


def _shrine(c: Course, y: float) -> None:
    """The shrine on the summit: a plinth, walls, two columns, a roof with
    an openwork comb, and the sun's face blazing gold on its back wall over
    the altar."""
    b = c.b
    b.box([46.0, y + 0.4, 43.75], [14.0, 0.8, 7.5], STONE)
    b.box([46.0, y + 6.4, 47.0], [14.0, 11.2, 1.0], STONE)
    for xc in (39.6, 52.4):
        b.box([xc, y + 6.4, 43.25], [1.2, 11.2, 6.5], STONE)
    for xc in (42.6, 49.4):
        b.box([xc, y + 6.4, 40.8], [1.6, 11.2, 1.6], STONE_LIGHT)
        b.box([xc, y + 11.6, 40.8], [2.2, 0.8, 2.2], GOLD, material="metal")
    b.box([46.0, y + 12.8, 43.8], [15.0, 1.6, 8.6], STONE_DARK)
    b.box([46.0, y + 13.8, 43.8], [15.4, 0.4, 9.0], RED)
    # the roof comb: open frames stacked one on another, red and gold
    base = y + 14.0
    for k, (w, h) in enumerate(((10.0, 2.0), (8.0, 2.2), (5.0, 2.4))):
        for xs in (-1.0, 1.0):
            b.box([46.0 + xs * (w / 2.0 - 0.6), base + h / 2.0, 45.5], [1.2, h, 1.2], RED)
        b.box([46.0, base + h + 0.3, 45.5], [w, 0.6, 1.2], RED if k % 2 else GOLD,
              material="" if k % 2 else "metal")
        base += h + 0.6
    b.box([46.0, y + 1.6, 43.6], [4.0, 1.6, 2.0], STONE_DARK)
    b.cyl([46.0, y + 2.7, 43.6], [2.6, 0.6, 2.6], GOLD, material="metal")
    b.rig("ss_torch", 46.0, y + 3.0, 43.6, s=0.7, wind=[0.0, 0.2])
    _sun_face(b, 46.0, y + 7.2, 46.5, (0.0, -1.0), 3.0)
    for xc in (40.0, 52.0):
        _brazier(b, xc, y, 38.4, s=0.9)


def build(b: ArenaArea) -> None:
    rng = random.Random(1325)
    b.void = True
    b.kill_y = -60.0
    _jungle(b, rng)
    for x, y, z, r in ((-120.0, 46.0, 10.0, 12.0), (-40.0, 66.0, 40.0, 9.0), (110.0, 52.0, -126.0, 10.0),
                       (130.0, 84.0, 40.0, 14.0), (-80.0, 92.0, -30.0, 8.0), (-10.0, 40.0, -30.0, 7.0)):
        _isle(b, rng, x, y, z, r)
    c = Course(b, THEME)
    _causeway(c, rng)
    _plaza(c, rng)
    _serpent_stair(c)
    _flame_hall(c, rng)
    _sun_disc_and_sanctum(c, rng)
    _pyramid(c, rng)
    b.rig("ss_sunrays", 46.0, 230.0, 230.0, yaw=math.pi, r=34.0)
    b.rig("ss_cloudsea", 0.0, -16.0, 0.0, w=820.0, d=760.0, n=52, wind=[2.4, 1.1])
    b.rig("pb_parrots", -40.0, 50.0, -60.0, r=24.0, n=5, seed=2.0)
    b.rig("pb_parrots", 80.0, 72.0, 10.0, r=18.0, n=4, seed=6.0)
    b.rig("rr_smoke", 46.0, 75.0, 43.6, wind=[0.3, 0.6], h=26.0, colour="#d8d0c0", size=1.6, rate=0.2)
    b.camera(-170.0, 50.0, -150.0, -100.0, 22.0, -100.0)
    b.camera(-90.0, 56.0, -146.0, -40.0, 30.0, -100.0)
    b.camera(70.0, 64.0, -140.0, 24.0, 36.0, -96.0)
    b.camera(4.0, 74.0, -36.0, 46.0, 50.0, 24.0)
    b.landmark(-103.0, -100.0, "the causeway of crushers")
    b.landmark(-68.0, -100.0, "the plaza")
    b.landmark(-44.0, -100.0, "the serpent stair")
    b.landmark(-10.0, -100.0, "the crumbling bridge")
    b.landmark(20.0, -100.0, "the hall of the serpents")
    b.landmark(46.0, -66.0, "the sun disc")
    b.landmark(46.0, -36.0, "the sanctum")
    b.landmark(46.0, 16.0, "the great stair")
    c.done(fall_y=10.0, twist="eclipse", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#e8b830")
