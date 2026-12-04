"""Timber Falls: a river gorge in autumn, its walls ablaze with red and
gold trees, a loggers' sawmill strung through it on timber trestles -- and
at its head the great falls, the whole river going over the edge.

The course runs upstream.  It crosses the log run -- three logs spinning
on their axles on a trestle high over the river, each turning the other
way, all of them trying to roll you off -- to the log deck, fights up the
flume against the current as logs come racing down it at you, gets past
the saws swinging across the sawmill floor, runs the log chute as logs
come tumbling off the loggers' landing high on the gorge wall and across
the way, jumps the old stumps -- which crumble under you -- to the plunge
pool ledge, and climbs the spray stairs beside the falls, past a last saw
and the gusts blowing off the falling water, to the top of the falls.

The twist: **FLASH FLOOD** -- a roar upstream and the river rises: the
flume runs nearly twice as fast against you and the spinning logs turn
twice as hard.

    start (-140,20,0) -> log run (spinning logs) -> CP1 the log deck (-72,22,0)
    the flume (against the current, logs) -> the sawmill (saws) -> CP2 (21,24,0)
    the log chute (rolling logs) -> the stumps (crumbling) -> CP3 the plunge pool (102,32,0)
    the spray stairs (saw, gusts) -> FINISH the top of the falls (144,76,4)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, flight
from .common import JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#3a7ad8", "horizon": "#ffe2b8", "sun": [0.45, 0.6, -0.55], "clouds": 0.4, "tint": "#fff0d8"}
AMBIENT = "#b8a080"
GROUND = "#4a3a2a"
FOG = 820.0

PLANK = "#b8864a"
PLANK_DARK = "#8a5a2a"
TIMBER = "#6a4426"
BARK = "#5a3a1e"
HEART = "#d8b080"
ROCK = "#9a6a52"
ROCK_DARK = "#6a4a3e"
ROCK_LIGHT = "#b8927a"
MOSS = "#5a7a3a"
WATER = "#3a9ad8"
STEEL = "#9aa0aa"
ROOF = "#8a3a22"
LEAVES = ("#e8502a", "#ff8a2a", "#ffc83a", "#c8321e", "#d86a1a", "#b8401a")
FALLING = ["#ff8a2a", "#e8502a", "#ffc83a", "#c83a1a"]
BED = -42.0                 # the river bed; the water's surface is two above it

THEME = {
    "deck": PLANK, "trim": PLANK_DARK, "under": TIMBER, "post": TIMBER,
    "stone_a": ROCK_LIGHT, "stone_b": ROCK, "rail": PLANK_DARK, "arch": "#7a3a1a",
    "finish": "#e8a030", "glow": "#ffd88a", "pad": "#e8a030", "boost": "#3ac8e8",
    "belt": WATER, "roller": "#8a8a8a", "hub": "#5a5e66", "start": "#a87a4a",
    "gate": "#3ac8e8", "look": "saw", "ring": "#e8a030",
}


# ----------------------------------------------------------------- helpers
def _tree(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, s: float = 1.0,
          petals: bool = True) -> None:
    """A tree in its autumn colours: a trunk, a crown of three lobes high
    enough to run under, and its leaves coming down."""
    b.cyl([x, y + 3.2 * s, z], [1.2 * s, 6.4 * s, 1.2 * s], BARK)
    cols = rng.sample(LEAVES, 3)
    b.sphere([x, y + 8.2 * s, z], [6.0 * s, 4.6 * s, 6.0 * s], cols[0], collide=False)
    b.sphere([x + 1.2 * s, y + 9.4 * s, z + 0.8 * s], [4.4 * s, 3.6 * s, 4.4 * s], cols[1], collide=False)
    b.sphere([x - 1.0 * s, y + 9.0 * s, z - 1.0 * s], [4.0 * s, 3.2 * s, 4.0 * s], cols[2], collide=False)
    if petals:
        b.rig("pb_petals", x, y + 8.0 * s, z, r=3.0 * s, h=8.0 * s, n=14, colours=FALLING,
              seed=round(rng.uniform(0.0, 9.0), 2))


def _root(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, depth: float = 0.0) -> None:
    """The rock tapering away under a ledge, an upside-down crag."""
    h = depth or max(w, d) * 0.9 + 8.0
    b.cone([x, top - h / 2.0, z], [w, h, d], ROCK_DARK, r=[math.pi, 0.0, 0.0])
    b.cone([x + w * 0.12, top - h * 0.32, z - d * 0.1], [w * 0.62, h * 0.64, d * 0.62], ROCK, r=[math.pi, 0.0, 0.0])


def _ledge(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, depth: float = 8.0) -> None:
    """A shelf of the gorge's rock: moss on top, rock solid under it, and
    the crag tapering away beneath."""
    b = c.b
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    b.box([cx, y - 0.3, cz], [x1 - x0, 0.6, z1 - z0], ROCK_LIGHT, studs=True)
    b.box([cx, y - 0.6 - (depth - 0.6) / 2.0, cz], [x1 - x0, depth - 0.6, z1 - z0], ROCK)
    _root(b, cx, cz, (x1 - x0) * 0.92, (z1 - z0) * 0.92, y - depth)


def _bent(b: ArenaArea, x: float, z0: float, z1: float, top: float, bottom: float = BED) -> None:
    """A timber trestle bent standing up out of the river to carry what is
    over it: two posts, a cap beam across their tops, girts and cross
    braces a storey apart."""
    za, zb = z0 + 0.5, z1 - 0.5
    for zp in (za, zb):
        b.box([x, (bottom + top - 0.6) / 2.0, zp], [0.9, top - 0.6 - bottom, 0.9], TIMBER)
    b.box([x, top - 0.3, (z0 + z1) / 2.0], [1.1, 0.6, z1 - z0], PLANK_DARK)
    span = zb - za
    if span < 2.5:
        return
    y = top - 0.6
    while y - 10.0 > bottom + 2.0:
        for sgn in (-1.0, 1.0):
            b.box([x, y - 5.0, (za + zb) / 2.0], [0.4, math.hypot(span, 10.0), 0.4], TIMBER, collide=False,
                  r=[math.atan2(span, 10.0) * sgn, 0.0, 0.0])
        b.box([x, y - 10.0, (za + zb) / 2.0], [0.5, 0.5, span], TIMBER)
        y -= 10.0


def _log_pile(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float) -> None:
    """Logs stacked three, two, one, cut ends out."""
    length, d = x1 - x0, z1 - z0
    cx = (x0 + x1) / 2.0
    b.box([cx, y + 1.0, (z0 + z1) / 2.0], [length - 0.4, 2.0, d - 0.6], BARK)
    r = d / 6.0
    for count, off in ((3, 0.0), (2, 1.0), (1, 2.0)):
        for k in range(count):
            zc = z0 + r + off * r + k * 2.0 * r
            yc = y + r + off * r * 1.7
            b.cyl([cx, yc, zc], [r * 2.0, length, r * 2.0], BARK, collide=False, r=[0.0, 0.0, math.pi / 2.0])
            for e in (-1.0, 1.0):
                b.cyl([cx + e * (length / 2.0 + 0.03), yc, zc], [r * 1.8, 0.08, r * 1.8], HEART, collide=False,
                      r=[0.0, 0.0, math.pi / 2.0])


def _chute(b: ArenaArea, x: float, z0: float, y0: float, z1: float, y1: float) -> None:
    """A log chute: a wooden trough sloping down from the loggers' landing,
    on two tall legs."""
    dz, dy = z1 - z0, y1 - y0
    length = math.hypot(dz, dy)
    ang = -math.atan2(dy, dz)
    zm, ym = (z0 + z1) / 2.0, (y0 + y1) / 2.0
    b.box([x, ym - 0.3, zm], [4.0, 0.6, length], PLANK, collide=False, r=[ang, 0.0, 0.0])
    for e in (-1.0, 1.0):
        b.box([x + e * 2.1, ym + 0.3, zm], [0.3, 1.4, length], PLANK_DARK, collide=False, r=[ang, 0.0, 0.0])
    for f in (0.35, 0.7):
        zl, yl = z0 + dz * f, y0 + dy * f
        b.box([x, (BED + yl - 0.8) / 2.0, zl], [0.8, yl - 0.8 - BED, 0.8], TIMBER)


def _stump(c: Course, rng: random.Random, key: str, x: float, z: float, y: float, r: float) -> None:
    """An old stump left standing in the gorge, its roots trailing under
    it: a stepping stone that will not take your weight for long."""
    b = c.b
    with b.detached() as parts:
        b.cyl([x, y - 1.6, z], [r * 2.0, 3.2, r * 2.0], BARK)
        b.cyl([x, y + 0.02, z], [r * 1.84, 0.04, r * 1.84], HEART, collide=False)
        b.cyl([x, y + 0.05, z], [r * 1.1, 0.04, r * 1.1], "#c89a64", collide=False)
        b.cyl([x + r * 0.9, y - 1.0, z + r * 0.3], [1.0, 1.4, 1.0], MOSS, collide=False)
        for k in range(5):
            a = k / 5.0 * math.tau + 0.3
            length = rng.uniform(3.0, 5.0)
            b.box([x + math.cos(a) * r * 0.75, y - 3.2 - length * 0.4, z + math.sin(a) * r * 0.75], [0.6, length, 0.6],
                  BARK, collide=False, r=[math.sin(a) * 0.5, 0.0, -math.cos(a) * 0.5])
    b.dynamic(key, parts, on=True, group="crumble")
    lo, hi = b.at(x - r * 0.86, y, z - r * 0.86), b.at(x + r * 0.86, y, z + r * 0.86)
    c.extra["crumble"].append({"key": key, "rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2)})


# ---------------------------------------------------------------- the gorge
def _gorge(b: ArenaArea, rng: random.Random) -> None:
    """The gorge: its river at the bottom, its walls, the trees on its rims
    and growing out of its walls, the falls coming off them -- and at its
    head the cliff the whole river pours over."""
    top = BED + 2.0
    # the river: its bed, its water, whitewater and rocks in it
    b.box([-15.0, BED - 9.0, 0.0], [330.0, 18.0, 88.0], ROCK_DARK)
    b.box([120.0, BED - 9.0, 52.0], [60.0, 18.0, 16.0], ROCK_DARK)
    b.box([-15.0, BED + 1.0, 0.0], [330.0, 2.0, 88.0], WATER, collide=False, material="glass", alpha=0.85)
    b.box([120.0, BED + 1.0, 52.0], [60.0, 2.0, 16.0], WATER, collide=False, material="glass", alpha=0.85)
    for k in range(46):
        b.box([rng.uniform(-175.0, 145.0), top + 0.05, rng.uniform(-40.0, 40.0)], [rng.uniform(6.0, 16.0), 0.1, 0.6],
              "#f4fcff", collide=False, r=[0.0, rng.uniform(-0.3, 0.3) + 0.01, 0.0], alpha=0.8)
    for k in range(16):
        d = rng.uniform(3.0, 7.0)
        b.sphere([rng.uniform(-170.0, 140.0), top, rng.uniform(-38.0, 38.0)], [d, d * 0.7, d],
                 (ROCK_DARK, ROCK, MOSS)[k % 3])
    # the walls, the bay in the north one by the falls, strata along them
    b.box([-15.0, 22.0, -64.0], [330.0, 164.0, 40.0], ROCK)
    b.box([-45.0, 22.0, 64.0], [270.0, 164.0, 40.0], ROCK)
    b.box([120.0, 22.0, 80.0], [60.0, 164.0, 40.0], ROCK)
    for k in range(14):
        y = -30.0 + k * 9.5 + rng.uniform(-1.5, 1.5)
        col = (ROCK_LIGHT, ROCK_DARK, "#a87a5a")[k % 3]
        b.box([-15.0, y, -43.7], [330.0, rng.uniform(1.0, 2.4), 0.6], col, collide=False)
        b.box([-45.0, y, 43.7], [270.0, rng.uniform(1.0, 2.4), 0.6], col, collide=False)
        b.box([120.0, y, 59.7], [60.0, rng.uniform(1.0, 2.4), 0.6], col, collide=False)
    # buttresses and crags breaking up the walls, moss on them, the rims
    # jagged against the sky, bushes along the water's edge
    for k in range(30):
        side = 1.0 if k % 2 else -1.0
        x = rng.uniform(-176.0, 146.0)
        if side > 0 and (x > 86.0 or 18.0 < x < 66.0):
            x = rng.uniform(-176.0, 10.0)
        w, h, d = rng.uniform(8.0, 20.0), rng.uniform(50.0, 140.0), rng.uniform(4.0, 9.0)
        b.box([x, BED - 2.0 + h / 2.0, side * 44.0 - side * (d / 2.0 - 1.5)], [w, h, d],
              (ROCK, ROCK_DARK, "#a87a5a")[k % 3], collide=False,
              r=[side * rng.uniform(0.01, 0.05), rng.uniform(-0.15, 0.15), rng.uniform(-0.04, 0.04) + 0.005])
    for k in range(30):
        side = 1.0 if k % 2 else -1.0
        x = rng.uniform(-176.0, 146.0)
        if side > 0 and (x > 86.0 or 18.0 < x < 66.0):
            x = rng.uniform(-176.0, 10.0)
        w, h, d = rng.uniform(3.0, 8.0), rng.uniform(3.0, 9.0), rng.uniform(2.0, 4.0)
        b.box([x, rng.uniform(0.0, 100.0), side * 44.0 - side * (d / 2.0 - 0.8)], [w, h, d],
              (ROCK_LIGHT, ROCK_DARK, MOSS)[k % 3], collide=False,
              r=[rng.uniform(-0.3, 0.3) + 0.02, rng.uniform(0.0, 1.5), rng.uniform(-0.3, 0.3)])
    for k in range(36):
        side = 1.0 if k % 2 else -1.0
        x = rng.uniform(-176.0, 146.0)
        z = side * rng.uniform(46.0, 52.0)
        if side > 0 and x > 90.0:
            z = rng.uniform(62.0, 68.0)
        h = rng.uniform(3.0, 9.0)
        b.box([x, 104.0 + h / 2.0 - 0.5, z], [rng.uniform(5.0, 14.0), h, rng.uniform(4.0, 8.0)],
              (ROCK, ROCK_DARK, ROCK_LIGHT)[k % 3], collide=False, r=[0.0, rng.uniform(0.1, 1.4), 0.0])
    for k in range(40):
        side = 1.0 if k % 2 else -1.0
        d = rng.uniform(2.4, 5.0)
        b.sphere([rng.uniform(-176.0, 146.0), top + d * 0.2, side * rng.uniform(40.5, 43.0)], [d, d * 0.7, d],
                 (MOSS, "#c86a2a", "#8a8a3a", "#b8401a")[k % 4])
    # trees clinging to the walls on little ledges, and forest along the rims
    for k in range(18):
        x = rng.uniform(-170.0, 140.0)
        y = rng.uniform(-20.0, 90.0)
        side = 1.0 if k % 2 else -1.0
        if side > 0 and 20.0 < x < 64.0:
            x -= 60.0              # clear of the loggers' landing
        face = 44.0 if side > 0 and x < 90.0 else (60.0 if side > 0 else -44.0)
        zl = face - side * 1.6
        b.box([x, y - 0.6, zl], [4.0, 1.2, 3.2], ROCK_LIGHT)
        _tree(b, rng, x, y, zl, s=0.7, petals=False)
    for k in range(64):
        side = 1.0 if k % 2 else -1.0
        x = rng.uniform(-175.0, 145.0)
        z = side * rng.uniform(50.0, 82.0)
        if side > 0 and x > 90.0:
            z = rng.uniform(64.0, 96.0)
        _tree(b, rng, x, 104.0, z, s=rng.uniform(1.2, 1.9), petals=False)
    for x, z, yaw in ((-100.0, -44.0, 0.0), (10.0, -44.0, 0.0), (-50.0, 44.0, math.pi), (72.0, 44.0, math.pi),
                      (118.0, 60.0, math.pi)):
        b.rig("pb_falls", x, 104.0, z, yaw=yaw, w=7.0, drop=144.0)
        b.rig("rr_smoke", x, top, z + (6.0 if yaw == 0.0 else -6.0), wind=[0.3, 0.2], h=24.0, colour="#f4f8fc",
              size=5.0, rate=0.3)
    # the cliff at the head of the gorge, the upper river cutting through
    # its top to the lip, and the great falls
    b.box([170.0, 7.4, 48.0], [40.0, 134.8, 104.0], ROCK)
    b.box([170.0, 7.4, -67.0], [40.0, 134.8, 66.0], ROCK)
    b.box([170.0, 5.0, -19.0], [40.0, 130.0, 30.0], ROCK_DARK)
    b.box([170.0, 71.6, -19.0], [40.0, 3.2, 30.0], WATER, collide=False, material="glass", alpha=0.85)
    for k in range(8):
        b.box([rng.uniform(154.0, 186.0), 73.25, rng.uniform(-31.0, -7.0)], [rng.uniform(3.0, 7.0), 0.1, 0.5],
              "#f4fcff", collide=False, r=[0.0, rng.uniform(-0.2, 0.2) + 0.01, 0.0], alpha=0.8)
    for k in range(10):
        _tree(b, rng, rng.uniform(160.0, 186.0), 74.8, rng.uniform(4.0, 40.0), s=rng.uniform(1.0, 1.5),
              petals=False)
    b.rig("pb_falls", 150.0, 73.2, -19.0, yaw=-math.pi / 2.0, w=30.0, drop=113.0)
    for x, z in ((140.0, -19.0), (128.0, -8.0), (132.0, -30.0)):
        b.rig("rr_smoke", x, top, z, wind=[-0.6, 0.2], h=50.0, colour="#ffffff", size=9.0, rate=0.22)
    b.rig("pb_rainbow", 124.0, -10.0, -18.0, yaw=math.pi / 2.0, r=56.0, a=0.32)


# ------------------------------------------------------------- the course
def _log_run(c: Course, rng: random.Random) -> None:
    """The start, and the log run: three logs spinning on a trestle over
    the river, each the other way, trying to roll you off."""
    b = c.b
    c.start(-140.0, 20.0, 0.0, math.pi / 2.0)
    for x in (-147.0, -133.0):
        _bent(b, x, -17.0, 17.0, 17.6)
    for x, z in ((-150.5, -16.5), (-150.5, 16.5)):
        _tree(b, rng, x, 20.0, z, s=0.8)
    c.node(-133.0, 20.0, 0.0)
    c.node(-130.5, 20.0, 0.0, JUMP)
    for x0, v in ((-127.0, 2.4), (-113.0, -2.4), (-99.0, 2.4)):
        c.log(x0, x0 + 12.0, -2.0, 2.0, 20.0, v, colour=BARK, end=HEART)
        for xe in (x0 + 1.4, x0 + 10.6):
            _bent(b, xe, -2.0, 2.0, 16.0)
    c.node(-124.0, 20.0, 0.0)
    c.node(-116.5, 20.0, 0.0, JUMP)
    c.node(-110.0, 20.0, 0.0)
    c.node(-102.5, 20.0, 0.0, JUMP)
    c.node(-96.0, 20.0, 0.0)
    c.node(-88.5, 20.0, 0.0, JUMP)


def _log_deck(c: Course, rng: random.Random) -> None:
    """Checkpoint 1: the log deck, logs stacked along it and the axe left
    in the chopping block."""
    b = c.b
    y = 22.0
    c.deck(-84.0, -60.0, -12.0, 12.0, y, skip=("x1",))
    for x in (-80.0, -64.0):
        _bent(b, x, -12.0, 12.0, y - 2.4)
    _log_pile(b, -82.0, -70.0, 7.0, 11.5, y)
    b.cyl([-66.0, y + 0.6, 9.0], [2.4, 1.2, 2.4], BARK)
    b.cyl([-66.0, y + 1.22, 9.0], [2.2, 0.04, 2.2], HEART, collide=False)
    b.box([-65.6, y + 2.0, 9.0], [0.18, 1.8, 0.18], "#8a6a3a", collide=False, r=[0.0, 0.0, 0.5])
    b.box([-66.0, y + 1.35, 9.0], [0.9, 0.5, 0.12], STEEL, collide=False, material="metal")
    for x, z in ((-82.5, -10.5), (-61.5, -10.5)):
        _tree(b, rng, x, y, z)
    c.node(-80.5, y, 0.0)
    c.checkpoint(-72.0, y, 0.0, "the log deck", yaw=math.pi / 2.0)
    c.power(-66.0, y, -6.0)
    c.node(-62.0, y, 0.0)


def _flume(c: Course) -> None:
    """The flume: water racing down it against you, and logs riding the
    water at you -- jump them."""
    b = c.b
    y = 22.0
    c.belt(-60.0, -14.0, -3.0, 3.0, y, -6.0, 0.0, skip=("x0", "x1"), look="flume")
    for zc in (-3.15, 3.15):
        b.box([-37.0, y - 0.2, zc], [46.0, 2.0, 0.3], PLANK_DARK)
    for x in (-52.0, -37.0, -22.0):
        _bent(b, x, -3.6, 3.6, y - 2.7)
    c.roller(-18.0, y, 0.0, -58.0, y, 0.0, r=1.4, period=3.0, travel=1.35, look="log")
    # the sluice the water comes out under, at the mill's sill
    for zc in (-3.6, 3.6):
        b.box([-14.6, y + 3.7, zc], [0.8, 9.4, 0.6], TIMBER)
    b.box([-14.6, y + 8.7, 0.0], [0.8, 0.8, 7.8], PLANK_DARK)
    b.box([-14.6, y + 7.0, 0.0], [0.3, 2.6, 6.6], PLANK, collide=False)
    c.node(-15.0, y, 0.0)


def _sawmill(c: Course, rng: random.Random) -> None:
    """The sawmill, open-sided under its roof, two saws swinging across its
    floor the opposite ways, and its wheel turning in the race outside."""
    b = c.b
    y = 24.0
    c.deck(-14.0, 26.0, -14.0, 14.0, y, skip=("x0", "x1"))
    b.box([-13.0, y - 1.6, 0.0], [2.0, 0.8, 28.0], TIMBER)
    for x in (-8.0, 6.0, 20.0):
        _bent(b, x, -14.0, 14.0, y - 2.4)
    saws = [c.sweeper(-5.0, y, -5.5, 7.5, w=1.4, h=2.2, arms=2, speed=1.3, look="saw"),
            c.sweeper(10.0, y, 5.5, 7.5, w=1.4, h=2.2, arms=2, speed=-1.3, phase=0.8, look="saw")]
    # the frame and the roof
    for x in (-13.4, 6.0, 25.4):
        for zc in (-13.4, 13.4):
            b.box([x, y + 6.0, zc], [1.0, 12.0, 1.0], TIMBER)
    for zc in (-13.4, 13.4):
        b.box([6.0, y + 12.4, zc], [40.0, 0.8, 1.0], PLANK_DARK)
    for side in (-1.0, 1.0):
        b.box([6.0, y + 15.6, side * 7.1], [41.0, 0.5, 15.5], ROOF, collide=False, r=[side * 0.375, 0.0, 0.0])
    b.box([6.0, y + 18.4, 0.0], [41.0, 0.7, 0.7], PLANK_DARK)
    # planks stacked out of the saws' way, sawdust heaped
    for x, z in ((-9.0, 11.2), (14.0, -11.2)):
        for k in range(4):
            b.box([x, y + 0.35 + k * 0.7, z], [6.0 - k * 0.4, 0.7, 2.6], PLANK if k % 2 else HEART)
    for x, z in ((-11.5, -11.5), (22.0, 11.0)):
        b.cone([x, y + 0.8, z], [3.0, 1.6, 3.0], "#e8c890")
    # the wheel turning in the race on the mill's south side
    b.rig("rr_waterwheel", 6.0, y - 2.0, -15.6, yaw=0.0, r=5.0)
    b.rig("pb_falls", 1.0, y + 5.0, -15.6, yaw=math.pi / 2.0, w=2.4, drop=12.0)
    for x, z in ((24.0, -12.0),):
        _tree(b, rng, x, y, z, s=0.8)
    c.node(-12.5, y, 0.0, WALK, haz=saws[0])
    c.node(2.5, y, 0.0, WALK, haz=saws[1])
    c.node(16.5, y, 0.0)
    c.checkpoint(21.0, y, 0.0, "the sawmill", yaw=math.pi / 2.0)
    c.power(23.5, y, 5.0)


def _log_chute(c: Course, rng: random.Random) -> None:
    """The log chute: logs come tumbling off the loggers' landing up on the
    gorge wall, down three chutes and across the way -- time your runs."""
    b = c.b
    y = 26.0
    c.deck(26.0, 60.0, -12.0, 12.0, y, skip=("x0",))
    b.box([27.0, y - 1.6, 0.0], [2.0, 0.8, 24.0], TIMBER)
    for x in (32.0, 46.0, 58.0):
        _bent(b, x, -12.0, 12.0, y - 2.4)
    lanes = []
    for k, (xl, period, ph) in enumerate(((34.0, 2.8, 0.0), (43.0, 3.0, 0.9), (52.0, 3.2, 1.8))):
        lanes.append(c.roller(xl, y, 12.5, xl, y, -13.5, r=1.4, period=period, travel=1.0, phase=ph, look="log"))
        _chute(b, xl, 12.0, y, 38.0, 52.0)
    # the loggers' landing, bolted to the wall, piled with logs
    b.box([43.0, 51.4, 41.0], [32.0, 1.2, 6.0], PLANK)
    for x in (30.0, 56.0):
        b.box([x, 47.0, 43.0], [0.8, 8.0, 0.8], TIMBER, collide=False, r=[0.6, 0.0, 0.0])
    _log_pile(b, 29.0, 37.0, 38.6, 43.4, 52.0)
    _log_pile(b, 48.0, 57.0, 38.6, 43.4, 52.0)
    b.box([40.5, 56.0, 42.4], [0.6, 8.0, 0.6], TIMBER)
    b.box([40.5, 59.5, 38.4], [0.4, 0.4, 8.6], TIMBER, collide=False, r=[0.3, 0.0, 0.0])
    _tree(b, rng, 58.5, y, 10.5, s=0.8)
    c.node(29.0, y, 0.0, WALK, haz=lanes[0])
    c.node(38.5, y, 0.0, WALK, haz=lanes[1])
    c.node(47.5, y, 0.0, WALK, haz=lanes[2])
    c.node(57.0, y, 0.0, JUMP, crumble=["stump%d" % k for k in range(4)])


def _stumps(c: Course, rng: random.Random) -> None:
    for k, (x, y) in enumerate(((64.0, 28.0), (71.5, 29.0), (79.0, 30.0), (86.5, 31.0))):
        _stump(c, rng, "stump%d" % k, x, 0.0, y, 3.0)
        c.node(x, y, 0.0, JUMP)


def _plunge_pool(c: Course, rng: random.Random) -> None:
    """Checkpoint 3: a ledge over the plunge pool, the falls roaring ahead
    and the rainbow in their spray."""
    b = c.b
    y = 32.0
    _ledge(c, 92.0, 120.0, -14.0, 14.0, y)
    for x, z in ((93.5, -12.5), (118.5, -12.0)):
        _tree(b, rng, x, y, z)
    for x, z in ((117.0, 8.0), (96.0, 11.0)):
        b.sphere([x, y + 0.6, z], [2.6, 1.8, 2.2], MOSS)
    c.node(95.0, y, 0.0)
    c.checkpoint(102.0, y, 0.0, "the stumps", yaw=math.pi / 4.0)
    c.power(112.0, y, -8.0)
    c.node(108.0, y, 10.0)


def _spray_stairs(c: Course, rng: random.Random) -> None:
    """Up beside the falls: stairs cut in the rock, a last saw on the first
    landing, the spray gusting across the second, and the last flight up
    to the top."""
    b = c.b
    flight(b, "z", 14.0, 30.0, 104.0, 112.0, 32.0, 48.0, ROCK_LIGHT, fill=24.0)
    _ledge(c, 98.0, 124.0, 30.0, 52.0, 48.0)
    saw = c.sweeper(111.0, 48.0, 41.0, 8.0, w=1.4, h=2.2, arms=3, speed=1.1, look="saw")
    _tree(b, rng, 99.5, 48.0, 50.5)
    c.node(108.0, 48.0, 31.0, WALK, haz=saw)
    c.node(122.0, 48.0, 44.0)
    flight(b, "x", 124.0, 138.0, 40.0, 48.0, 48.0, 62.0, ROCK_LIGHT, fill=40.0)
    _ledge(c, 138.0, 150.0, 30.0, 52.0, 62.0)
    c.zone("wind", 138.0, 150.0, 30.0, 52.0, 62.0, dir=[0.0, 1.0], strength=11.0, period=4.0, ph=0.5)
    c.node(140.0, 62.0, 44.0)
    c.node(144.0, 62.0, 33.0)
    flight(b, "z", 30.0, 16.0, 140.0, 148.0, 62.0, 76.0, ROCK_LIGHT, fill=54.0)


def _falls_top(c: Course, rng: random.Random) -> None:
    """The top of the falls: the dam-keeper's platform on the lip, its
    great wheel turning in the falling water."""
    b = c.b
    y = 76.0
    c.deck(132.0, 156.0, -2.0, 16.0, y, skip=("z1",))
    for x in (136.0, 146.0):
        _bent(b, x, -2.0, 16.0, y - 2.4)
    b.rig("rr_waterwheel", 142.0, y - 7.0, -4.6, yaw=0.0, r=6.0)
    # the dam-keeper's house in the corner, a bell on a post
    b.box([153.0, y + 3.0, 12.0], [6.0, 6.0, 7.0], PLANK)
    b.box([153.0, y + 6.4, 12.0], [7.0, 0.8, 8.0], ROOF)
    b.box([149.95, y + 1.6, 12.0], [0.1, 3.2, 1.6], "#3a2a1a", collide=False)
    b.box([134.0, y + 3.6, 0.0], [0.6, 7.2, 0.6], TIMBER)
    b.box([134.0, y + 7.4, 0.0], [2.0, 0.4, 0.4], TIMBER)
    b.cone([134.8, y + 6.4, 0.0], [1.4, 1.6, 1.4], "#c8a040", material="metal", collide=False)
    _tree(b, rng, 133.5, y, 14.5)
    c.node(144.0, y, 14.0)
    c.checkpoint(144.0, y, 4.0, "the top of the falls", r=7.0, finish=True)
    c.node(144.0, y, 3.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(3417)
    b.void = True
    b.kill_y = -60.0
    _gorge(b, rng)
    c = Course(b, THEME)
    _log_run(c, rng)
    _log_deck(c, rng)
    _flume(c)
    _sawmill(c, rng)
    _log_chute(c, rng)
    _stumps(c, rng)
    _plunge_pool(c, rng)
    _spray_stairs(c, rng)
    _falls_top(c, rng)
    b.rig("rr_gulls", 0.0, 70.0, 0.0, r=50.0, n=5)
    b.rig("rr_gulls", 100.0, 90.0, 20.0, r=36.0, n=4)
    b.camera(-172.0, 40.0, -36.0, -110.0, 20.0, 0.0)
    b.camera(-96.0, 46.0, -40.0, -40.0, 24.0, 0.0)
    b.camera(-6.0, 52.0, -40.0, 34.0, 28.0, 0.0)
    b.camera(78.0, 62.0, -34.0, 132.0, 58.0, 20.0)
    b.landmark(-107.0, 0.0, "the log run")
    b.landmark(-72.0, 0.0, "the log deck")
    b.landmark(-37.0, 0.0, "the flume")
    b.landmark(6.0, 0.0, "the sawmill")
    b.landmark(43.0, 0.0, "the log chute")
    b.landmark(75.0, 0.0, "the stumps")
    b.landmark(102.0, 0.0, "the plunge pool")
    b.landmark(118.0, 41.0, "the spray stairs")
    b.landmark(144.0, 4.0, "the top of the falls")
    c.done(fall_y=10.0, twist="flash_flood", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#e8702a")
