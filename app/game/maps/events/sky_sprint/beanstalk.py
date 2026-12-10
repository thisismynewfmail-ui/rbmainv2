"""The Giant's Beanstalk: Jack's garden, the beanstalk that grew out of it
overnight, and the giant's castle on the clouds at the top.

The course leaves the cottage porch over the bean sprouts, climbs the
beanstalk round and round on its leaves, **swings** on a vine across to the
second stalk, climbs into a **pea pod** that flicks you up into the clouds
(a cannon), runs the giant's **boot rack** -- the boots kick out across the
path (punchers) -- and climbs his footstool and his chair onto his table, past his
rolling peas and his fork, to the golden goose.

The twist: **FEE-FI-FO-FUM** -- the giant wakes and stamps about the
clouds (his boots come down out of the sky: twist-only crushers), and the
boots in the rack kick faster.

    start (-150,20,0) -> the bean sprouts -> the beanstalk (leaves) -> CP1 the crown (-92,50.5,0)
    the vine swing -> the second stalk -> CP2 the pea pod branch (-30,58,1)
    the pea pod (cannon) -> the cloud land -> the boot rack (punchers) -> CP3 the hall (54,74,1)
    his footstool, his chair -> the giant's table (a pea, his fork) -> FINISH the golden goose (95.5,84.5,1)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea
from .common import DECK_T, JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#3a8ae8", "horizon": "#e8f4ff", "sun": [0.4, 0.8, 0.4], "clouds": 0.8, "tint": "#fffaf0"}
AMBIENT = "#c8d8e8"
GROUND = "#5aa83a"
FOG = 840.0

STALK = "#4aa83a"
STALK_D = "#2e7a26"
LEAF = "#5ac84a"
LEAF_D = "#3a9a2e"
EARTH = "#7a5a3a"
GRASS = "#6ab84a"
WOOD = "#9a6a3a"
WOOD_D = "#6a4422"
THATCH = "#d8b060"
CLOUD = "#f8fbff"
CLOUD_D = "#dfe8f4"
STONE = "#a8a8b4"
STONE_D = "#7a7a88"
GOLD = "#e8b830"

THEME = {
    "deck": LEAF, "trim": STALK_D, "trim_m": "", "under": LEAF_D, "post": WOOD_D,
    "stone_a": STONE, "stone_b": STONE_D, "rail": WOOD_D, "arch": "#c8302a",
    "finish": GOLD, "glow": "#fff4c8", "pad": LEAF, "boost": GOLD,
    "belt": WOOD, "roller": LEAF, "hub": WOOD_D, "start": WOOD,
    "gate": "#c8302a", "look": "vine", "ring": GOLD, "grate": WOOD_D,
}


# ================================================================ helpers
def _leaf(b: ArenaArea, x: float, top: float, z: float, sx: float, sz: float, yaw: float,
          colour: str = LEAF) -> None:
    """A beanstalk leaf to stand on: its flat (a solid slab), the leaf's
    shape laid over it and drooping past its edges, a rib down its middle."""
    b.box([x, top - 0.5, z], [sx, 1.0, sz], colour, studs=True)
    b.add("leaf", [x, top - 0.55, z], [sx * 1.35, 0.5, sz * 1.5], LEAF_D, collide=False, r=[0.0, yaw, 0.0])
    b.box([x, top + 0.04, z], [0.3, 0.08, sz * 0.8], LEAF_D, collide=False)


def _vines(b: ArenaArea, x: float, z: float, r: float, y0: float, y1: float, turns: float, phase: float,
           colour: str = STALK_D) -> None:
    """A creeper winding up a stalk (scenery): leaning segments."""
    n = int((y1 - y0) / 2.4)
    for k in range(n):
        a = phase + k / n * turns * math.tau
        y = y0 + (k + 0.5) * (y1 - y0) / n
        b.cyl([x + math.cos(a) * r, y, z + math.sin(a) * r], [0.9, (y1 - y0) / n * 1.6, 0.9], colour, collide=False,
              r=[0.0, -a, 0.9])


def _sprout(b: ArenaArea, x: float, top: float, z: float, sx: float, sz: float, rng: random.Random) -> None:
    """A magic bean come up overnight: a green stem, a leaf on top to stand
    on, a curl of tendril and a couple of leaves down its stem."""
    b.cyl([x, (14.0 + top - 1.0) / 2.0, z], [1.6, top - 1.0 - 14.0, 1.6], STALK)
    _leaf(b, x, top, z, sx, sz, rng.uniform(0.0, math.pi))
    for k in range(2):
        y = 15.5 + k * (top - 18.0) / 2.0
        b.add("leaf", [x + (1.6 if k % 2 else -1.6), y, z], [2.6, 0.3, 3.4], LEAF, collide=False,
              r=[0.5, k * 2.0 + 1.0, 0.0])


def _boot(b: ArenaArea, x: float, y: float, z: float, yaw: float, s: float = 1.0) -> None:
    """A giant's boot standing in the rack (scenery)."""
    fx, fz = math.sin(yaw), math.cos(yaw)
    b.box([x, y + 0.3 * s, z], [3.8 * s, 0.6 * s, 3.8 * s], "#2a1a10", collide=False)
    b.box([x - fx * 0.8 * s, y + 3.0 * s, z - fz * 0.8 * s], [3.0 * s, 4.8 * s, 3.0 * s], "#6a3a1e", collide=False)


# ============================================================== the garden
def _garden(c: Course, rng: random.Random) -> None:
    """Jack's garden under the start: the cottage behind the porch, the
    vegetable rows, the fence, the well, the cow and the hens -- all of it
    below the line (fall in and it is back to your checkpoint: the course
    catches you at 19, above the tallest thing in the garden you could land on)."""
    b = c.b
    y = 14.0
    b.box([-131.0, y - 1.0, 0.0], [102.0, 2.0, 84.0], GRASS, studs=True)
    for k in range(3):
        f = 1.0 - k * 0.25
        b.box([-131.0, y - 2.0 - (k + 0.5) * 4.0, 0.0], [100.0 * f, 4.0, 82.0 * f], EARTH if k else "#6a4a2a",
              collide=False)
    # the cottage: whitewashed walls, a door onto the porch, windows, a
    # thatched roof and a chimney
    b.box([-168.0, y + 6.0, 0.0], [17.4, 12.0, 20.0], "#f4eee0")
    b.box([-159.25, y + 3.4, 0.0], [0.1, 5.2, 3.0], WOOD_D, collide=False)
    for zz in (-6.0, 6.0):
        b.box([-159.25, y + 7.4, zz], [0.1, 2.6, 3.0], "#8ac8f0", collide=False)
        b.box([-159.22, y + 7.4, zz], [0.1, 2.8, 0.25], WOOD_D, collide=False)
    for zz in (-10.05, 10.05):
        b.box([-168.0, y + 7.4, zz], [3.0, 2.6, 0.1], "#8ac8f0", collide=False)
    for k in range(4):
        w = 20.0 - k * 4.6
        b.box([-168.0, y + 12.6 + k * 1.6, 0.0], [19.4, 1.6, w + 1.6], THATCH if k % 2 else "#c8a050")
    b.box([-172.0, y + 21.0, 6.0], [2.4, 6.0, 2.4], "#a85a3a")
    b.rig("beanstalk_chimney", -172.0, y + 24.0, 6.0)
    # vegetable rows, a fence round them, the well
    for zs in (-1.0, 1.0):
        for k in range(5):
            zz = zs * (22.0 + k * 3.4)
            b.box([-150.0, y + 0.3, zz], [26.0, 0.6, 1.6], "#5a3a22", collide=False)
            for j in range(7):
                col = ("#ff8a2a", "#5ac83a", "#c83a5a", "#e8e0a0")[(k + j) % 4]
                b.sphere([-161.0 + j * 3.6, y + 1.0, zz], [1.4, 1.2, 1.4], col, collide=False)
        for k in range(14):
            px = -178.0 + k * 4.0
            b.box([px, y + 1.5, zs * 40.0], [0.5, 3.0, 0.5], WOOD)
        b.box([-152.0, y + 2.4, zs * 40.0], [52.0, 0.4, 0.3], WOOD, collide=False)
        b.box([-152.0, y + 1.2, zs * 40.0], [52.0, 0.4, 0.3], WOOD, collide=False)
    b.cyl([-132.0, y + 1.2, -30.0], [5.0, 2.4, 5.0], STONE)
    b.cyl([-132.0, y + 2.45, -30.0], [3.8, 0.1, 3.8], "#3a6aa8", collide=False)
    for side in (-1.0, 1.0):
        b.box([-132.0 + side * 2.2, y + 4.4, -30.0], [0.4, 4.0, 0.4], WOOD_D)
    b.box([-132.0, y + 6.6, -30.0], [5.4, 0.5, 3.6], "#a85a3a")
    # the washing line, Jack's patched clothes pegged on it
    for px in (-176.0, -150.0):
        b.box([px, y + 4.0, 32.0], [0.5, 8.0, 0.5], WOOD_D)
    b.cyl([-163.0, y + 7.6, 32.0], [0.14, 26.0, 0.14], "#e8e0d0", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    for k, (cx, col, w, h) in enumerate(((-172.0, "#3a6ac8", 3.0, 4.0), (-167.5, "#e8302a", 2.6, 3.0),
                                         (-163.0, "#f4eee0", 3.4, 3.6), (-158.5, "#5aa83a", 2.4, 3.2),
                                         (-154.5, "#ffd23a", 2.0, 2.4))):
        b.box([cx, y + 7.55 - h / 2.0, 32.0], [w, h, 0.12], col, collide=False)
        b.box([cx, y + 7.7, 32.0], [0.2, 0.4, 0.3], WOOD, collide=False)
    # the apple tree by the well
    b.cyl([-120.0, y + 4.0, -30.0], [1.6, 8.0, 1.6], WOOD_D)
    for k in range(5):
        a = k * math.tau / 5.0
        b.sphere([-120.0 + math.cos(a) * 3.0, y + 9.0 + (k % 2), -30.0 + math.sin(a) * 3.0], [5.0, 4.4, 5.0],
                 "#4a9a3a" if k % 2 else "#5aaa42", collide=False)
    for k in range(9):
        a = k * 2.3
        b.sphere([-120.0 + math.cos(a) * 3.6, y + 8.0 + (k % 3) * 1.2, -30.0 + math.sin(a) * 3.6], [0.8, 0.8, 0.8],
                 "#e8302a", collide=False)
    b.sphere([-117.6, y + 0.4, -27.4], [0.8, 0.8, 0.8], "#e8302a", collide=False)
    # the wheelbarrow, full of beans
    b.box([-138.0, y + 1.6, 30.0], [4.0, 1.6, 2.6], "#8a5a32")
    b.cyl([-140.4, y + 0.8, 30.0], [1.6, 0.4, 1.6], "#3a3a42", r=[math.pi / 2.0, 0.0, 0.0])
    for side in (-1.0, 1.0):
        b.box([-135.0, y + 1.4, 30.0 + side * 1.0], [3.0, 0.3, 0.3], WOOD_D, collide=False, r=[0.0, 0.0, 0.2])
    for k in range(6):
        b.sphere([-139.0 + k * 0.6, y + 2.6, 29.4 + (k % 3) * 0.6], [0.6, 0.45, 0.45], "#8a5a3a" if k % 2 else "#c8a070",
                 collide=False)
    # little sprouts coming up all over the garden
    for k in range(12):
        sx, sz = rng.uniform(-176.0, -84.0), rng.choice((rng.uniform(-38.0, -16.0), rng.uniform(16.0, 38.0)))
        h = rng.uniform(1.6, 4.0)
        b.cyl([sx, y + h / 2.0, sz], [0.4, h, 0.4], STALK, collide=False)
        b.add("leaf", [sx + 0.5, y + h, sz], [1.4, 0.2, 2.0], LEAF, collide=False, r=[0.4, k * 1.1, 0.0])
    b.rig("beanstalk_cow", -168.0, y, -28.0, yaw=0.8)
    b.rig("beanstalk_hens", -165.0, y, 26.0, n=3, seed=1.0)
    b.rig("beanstalk_hens", -126.0, y, 22.0, n=4, seed=2.0)
    b.rig("beanstalk_hens", -142.0, y, -22.0, n=2, seed=3.0)


# =============================================================== the beans
def _beans(c: Course, rng: random.Random) -> None:
    b = c.b
    c.node(-144.5, 20.0, 0.0, JUMP)
    for x, top, z, sx, sz in ((-134.0, 22.0, 0.0, 8.0, 10.0), (-123.5, 24.5, -3.0, 7.0, 7.0),
                              (-113.0, 27.0, 2.0, 7.0, 7.0)):
        _sprout(b, x, top, z, sx, sz, rng)
        b.rig("beanstalk_tendril", x + sx / 2.0 - 0.8, top, z - sz / 2.0 + 0.8, h=3.0, seed=x)
        c.node(x, top, z, JUMP)


# =========================================================== the beanstalk
S1 = (-92.0, 0.0)
S2 = (-50.0, 0.0)


def _stalk1(c: Course, rng: random.Random) -> None:
    """The beanstalk: round and round it on its leaves, up to its crown."""
    b = c.b
    x0, z0 = S1
    b.cyl([x0, (14.0 + 49.3) / 2.0, z0], [9.0, 49.3 - 14.0, 9.0], STALK)
    b.cyl([x0, 14.6, z0], [12.0, 1.2, 12.0], STALK_D)
    _vines(b, x0, z0, 4.4, 15.0, 49.0, 2.5, 0.0)
    _vines(b, x0, z0, 4.4, 15.0, 49.0, 2.5, math.pi)
    for k in range(7):
        a = math.pi - k * math.pi / 4.0
        rad = 13.0 if k == 6 else 12.0
        x, z = x0 + math.cos(a) * rad, z0 + math.sin(a) * rad
        top = 29.5 + 3.0 * k
        _leaf(b, x, top, z, 6.0, 6.0, -a)
        # the leaf's stem back to the stalk
        mx, mz = x0 + math.cos(a) * 6.8, z0 + math.sin(a) * 6.8
        b.cyl([mx, top - 1.4, mz], [0.8, 5.0, 0.8], STALK_D, collide=False, r=[0.0, -a, math.pi / 2.0])
        c.node(x, top, z, JUMP)
        if k in (1, 4):
            b.rig("beanstalk_dew", x, top - 1.0, z, seed=float(k))
    # the crown: a rosette of great leaves on top
    c.deck(x0 - 6.0, x0 + 6.0, z0 - 6.0, z0 + 6.0, 50.5, colour=LEAF, trim=STALK_D)
    for k in range(6):
        a = k * math.tau / 6.0 + 0.3
        b.add("leaf", [x0 + math.cos(a) * 6.5, 49.5, z0 + math.sin(a) * 6.5], [6.0, 0.5, 9.0], LEAF_D, collide=False,
              r=[0.25, -a + math.pi / 2.0, 0.0])
    b.rig("beanstalk_snail", x0 - 4.5, 24.0, z0, yaw=-math.pi / 2.0, climb=16.0, seed=1.0)
    b.rig("beanstalk_pods", x0 + 4.6, 34.0, z0 - 2.0, seed=1.0)
    b.rig("beanstalk_pods", x0 - 3.0, 44.0, z0 + 4.0, seed=2.0)
    b.rig("beanstalk_birds", x0, 44.0, z0, r=22.0, n=3, seed=1.0)


def _stalk2(c: Course, rng: random.Random) -> dict:
    """The vine swing across, the second stalk and the pea pod branch."""
    b = c.b
    x0, z0 = S2
    # the branch the vine hangs from, reaching across from stalk to stalk
    b.cyl([-71.0, 66.6, 0.0], [2.2, 44.0, 2.2], STALK_D, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    for k in range(5):
        b.add("leaf", [-86.0 + k * 7.5, 67.4, (-1.0) ** k * 1.6], [3.0, 0.3, 4.4], LEAF, collide=False,
              r=[0.3, k * 1.3, 0.0])
    swing = c.swing((-83.5, 55.5, 0.0), (-61.0, 54.0, 0.0), length=16.0, period=5.4, hang=5.0, look="vine",
                    reach=3.4)
    # the second stalk, the ledge the swing sets you on, two leaves up to
    # the pea pod branch
    b.cyl([x0, (14.0 + 62.0) / 2.0, z0], [9.0, 62.0 - 14.0, 9.0], STALK)
    _vines(b, x0, z0, 4.4, 16.0, 61.0, 3.0, 1.0)
    c.deck(-60.0, -52.0, -4.0, 4.0, 49.0, colour=LEAF, trim=STALK_D, skip=("x1",))
    b.add("leaf", [-58.0, 48.4, 0.0], [10.0, 0.5, 11.0], LEAF_D, collide=False, r=[0.0, 0.2, 0.0])
    _leaf(b, -50.0, 52.0, -11.0, 6.0, 6.0, 1.2)
    _leaf(b, -39.0, 55.0, -8.0, 6.0, 6.0, 0.4)
    b.cyl([-50.0, 50.6, -6.8], [0.8, 4.0, 0.8], STALK_D, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    b.cyl([-43.0, 53.4, -5.0], [0.8, 5.0, 0.8], STALK_D, collide=False, r=[0.0, -0.6, math.pi / 2.0])
    b.rig("beanstalk_tendril", x0, 62.0, z0, h=6.0, seed=3.0)
    b.rig("beanstalk_snail", x0 + 4.5, 30.0, z0, yaw=math.pi / 2.0, climb=14.0, seed=2.0)
    b.rig("beanstalk_dew", -50.0, 51.0, -11.0, seed=7.0)
    b.rig("beanstalk_pods", x0 - 4.0, 40.0, z0 + 3.0, seed=3.0)
    # the pea pod branch: a long leafy bough off the stalk, the pod at its end
    c.deck(-36.0, -14.0, -6.0, 8.0, 58.0, colour=LEAF, trim=STALK_D)
    b.cyl([-25.0, 55.6, 1.0], [3.0, 22.0, 3.0], STALK_D, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([-41.0, 56.0, 0.0], [2.4, 12.0, 2.4], STALK_D, collide=False, r=[0.0, 0.0, math.pi / 2.0 - 0.25])
    for k in range(4):
        b.add("leaf", [-34.0 + k * 6.0, 57.4, (-1.0) ** k * 8.6], [5.0, 0.4, 6.0], LEAF_D, collide=False,
              r=[0.2 * (-1.0) ** k, k * 0.7, 0.0])
    pod = c.cannon(-18.5, 58.0, 1.0, (14.0, 74.0, 1.0), pitch=0.95, barrel=3.5, height=2.6, look="pod")
    b.rig("beanstalk_pods", -24.0, 54.0, 7.0, seed=4.0)
    b.rig("beanstalk_birds", x0, 60.0, z0, r=18.0, n=2, seed=2.0)
    return {"swing": swing, "pod": pod}


# =========================================================== the cloud land
def _clouds(c: Course, rng: random.Random) -> dict:
    """The cloud land at the top: the giant's boot rack across the path
    up to his castle gate, his boots stamping about in the twist."""
    b = c.b
    y = 74.0
    c.deck(6.0, 48.0, -14.0, 16.0, y, colour=CLOUD, trim=CLOUD_D)
    for k in range(18):
        a = k / 18.0 * math.tau
        px, pz = 27.0 + math.cos(a) * 24.0, 1.0 + math.sin(a) * 17.0
        if px > 44.0:
            continue
        b.sphere([px, y - 4.6 + rng.uniform(-1.0, 0.3), pz], [rng.uniform(8.0, 12.0), 6.0, rng.uniform(8.0, 12.0)],
                 CLOUD if k % 2 else CLOUD_D, collide=False)
    for k in range(10):
        b.sphere([rng.uniform(4.0, 46.0), y - 8.0 - rng.uniform(0.0, 4.0), rng.uniform(-12.0, 14.0)],
                 [14.0, 7.0, 12.0], CLOUD_D, collide=False)
    # the boot rack: wooden walls along the path, an alcove for each boot
    boots = []
    spots = ((24.0, 1.0), (33.0, -1.0), (42.0, 1.0))
    for side in (-1.0, 1.0):
        wz = 1.0 + side * 4.5
        xs = [20.0] + sum(([bx - 2.3, bx + 2.3] for bx, s in spots if s == side), []) + [44.5]
        for xa, xb in zip(xs[0::2], xs[1::2]):
            b.box([(xa + xb) / 2.0, y + 3.0, wz], [xb - xa, 6.0, 1.0], WOOD)
            b.box([(xa + xb) / 2.0, y + 6.25, wz], [xb - xa + 0.2, 0.5, 1.4], WOOD_D, collide=False)
    for k, (bx, side) in enumerate(spots):
        wz = 1.0 + side * 4.0
        for sx in (-1.0, 1.0):
            b.box([bx + sx * 2.55, y + 3.0, 1.0 + side * 8.0], [0.5, 6.0, 6.0], WOOD_D)
        b.box([bx, y + 3.0, 1.0 + side * 11.25], [5.6, 6.0, 0.5], WOOD_D)
        b.box([bx, y + 6.25, 1.0 + side * 8.25], [5.6, 0.5, 6.5], WOOD, collide=False)
        boots.append(c.puncher(bx, y, wz, 0.0, -side, reach=7.0, w=3.8, h=5.0, lift=0.05, depth=6.0, period=3.0,
                               phase=k * 1.0, look="boot"))
    # spare boots standing about the rack
    for k, (bx, bz) in enumerate(((22.0, -8.5), (36.0, 10.5), (12.0, 12.0))):
        _boot(b, bx, y, bz, k * 1.3, 0.8)
    stomp = c.crusher(15.0, 18.6, -2.0, 4.0, y, up=10.0, period=3.2, thick=4.0, look="boot", twist=True, posts=False)
    b.rig("beanstalk_clouds", 0.0, y + 10.0, 30.0, r=16.0, n=4, seed=1.0)
    b.rig("beanstalk_clouds", 30.0, y + 14.0, -30.0, r=18.0, n=4, seed=2.0)
    b.rig("beanstalk_clouds", -20.0, y - 6.0, 20.0, r=14.0, n=3, seed=3.0)
    b.rig("beanstalk_clouds", 60.0, y + 30.0, 40.0, r=20.0, n=4, seed=4.0)
    b.rig("beanstalk_clouds", -60.0, y + 4.0, -30.0, r=16.0, n=3, seed=5.0)
    b.rig("beanstalk_birds", 30.0, y + 18.0, 0.0, r=26.0, n=3, seed=3.0)
    return {"boots": boots, "stomp": stomp}


# ============================================================= the castle
def _castle(c: Course, rng: random.Random) -> dict:
    """The giant's castle: its gate, the hall, the books up onto his table,
    the table set for his dinner, the golden goose in her nest -- and the
    giant himself in his chair at the end, asleep (until the twist)."""
    b = c.b
    y = 74.0
    c.deck(48.0, 130.0, -18.0, 20.0, y, colour="#b8a890", trim=STONE_D, skip=("x0",))
    # the walls: the west one with the gate, the long sides, the east end
    wall_h = 28.0
    for zz in (-19.0, 21.0):
        b.box([89.0, y + wall_h / 2.0, zz], [82.0, wall_h, 2.0], STONE)
        for k in range(20):
            b.box([49.0 + k * 4.2, y + wall_h + 1.0, zz], [2.2, 2.0, 2.4], STONE_D)
    b.box([131.0, y + wall_h / 2.0, 1.0], [2.0, wall_h, 42.0], STONE)
    for zz, w in ((-11.25, 13.5), (13.25, 13.5)):
        b.box([47.0, y + wall_h / 2.0, zz], [2.0, wall_h, w], STONE)
    b.box([47.0, y + 9.0 + (wall_h - 9.0) / 2.0 + 4.5, 1.0], [2.0, wall_h - 18.0, 10.0], STONE)
    b.box([47.0, y + 9.0 + 2.25, 1.0], [2.0, 4.5, 10.0], STONE_D)
    b.box([45.9, y + 13.0, 1.0], [0.2, 1.2, 11.0], GOLD, collide=False, material="metal")
    for k in range(5):
        b.box([47.0, y + wall_h + 1.0, -17.0 + k * 4.0 + (2.0 if k > 1 else 0.0) * 0.0], [2.4, 2.0, 2.2], STONE_D)
    for k in range(4):
        b.box([47.0, y + wall_h + 1.0, 7.0 + k * 4.0], [2.4, 2.0, 2.2], STONE_D)
    # windows along the long walls, outside and in, and banners between them
    for zz, face in ((-20.05, -1.0), (22.05, 1.0)):
        for k in range(7):
            wx = 56.0 + k * 11.0
            b.box([wx, y + 18.0, zz], [3.0, 6.0, 0.1], "#1a1a2a", collide=False)
            b.box([wx, y + 21.2, zz + face * 0.02], [3.6, 0.6, 0.1], STONE_D, collide=False)
            if k % 2:
                b.box([wx + 5.5, y + 20.0, zz], [3.0, 8.0, 0.1], "#c8302a" if k % 4 == 1 else "#3a5a9a",
                      collide=False)
    for k in range(4):
        b.box([45.95, y + 18.0, -12.0 + k * 8.0 + (2.0 if k > 1 else 0.0)], [0.1, 5.0, 2.4], "#1a1a2a", collide=False)
    for side in (-1.0, 1.0):
        b.box([47.0, y + 4.5, 1.0 + side * 4.6], [2.4, 9.0, 0.8], STONE_D, collide=False)
    for tx, tz in ((47.0, -19.0), (47.0, 21.0), (131.0, -19.0), (131.0, 21.0)):
        b.cyl([tx, y + 20.0, tz], [9.0, 40.0, 9.0], STONE_D)
        b.cone([tx, y + 44.0, tz], [10.0, 8.0, 10.0], "#3a5a9a")
        b.rig("beanstalk_flag", tx, y + 48.0, tz, seed=tx + tz)
    # the hall floor's flagstones, a rug down the middle
    for k in range(6):
        b.box([62.0 + k * 10.0, y + 0.03, 1.0], [8.0, 0.06, 0.25], "#8a7a6a", collide=False)
    b.box([94.0, y + 0.04, 1.0], [34.0, 0.08, 8.0], "#a83a3a", collide=False)
    # the fireplace on the north wall, sacks of gold along the south
    b.box([92.0, y + 5.0, 17.0], [14.0, 10.0, 2.0], STONE_D)
    b.box([92.0, y + 4.0, 15.95], [10.0, 7.0, 0.1], "#1a1410", collide=False)
    b.box([92.0, y + 10.4, 16.5], [16.0, 0.8, 3.0], WOOD_D)
    b.rig("beanstalk_fire", 92.0, y, 15.2)
    for k, sx in enumerate((56.0, 72.0, 110.0)):
        b.sphere([sx, y + 2.2, -15.0], [5.0, 4.4, 5.0], "#a8885a")
        b.cyl([sx, y + 4.6, -15.0], [1.4, 1.2, 1.4], "#8a6a3a", collide=False)
        if k != 1:
            b.rig("beanstalk_coins", sx + 3.0, y, -12.5, seed=sx)
    b.rig("beanstalk_mouse", 106.0, y, 17.4, seed=1.0)
    # the dresser against the south wall: shelves of plates and jars
    b.box([86.0, y + 5.0, -16.0], [16.0, 10.0, 4.0], WOOD)
    b.box([86.0, y + 16.0, -17.2], [16.0, 12.0, 1.6], WOOD_D)
    for row in range(2):
        b.box([86.0, y + 13.0 + row * 5.0, -16.2], [15.6, 0.5, 2.4], WOOD, collide=False)
        for k in range(5):
            b.cyl([80.0 + k * 3.0, y + 15.0 + row * 5.0, -16.6], [3.0, 3.6, 0.3], "#f4f4f8" if (k + row) % 2 else "#8ac8f0",
                  collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    for k in range(4):
        b.cyl([80.5 + k * 3.6, y + 11.2, -15.6], [2.2, 2.4, 2.2], ("#c8843a", "#e8e0c8", "#5a8ac8", "#a83a3a")[k],
              collide=False)
    # the bookshelf by the fireplace, a giant's books
    b.box([110.0, y + 9.0, 17.6], [14.0, 18.0, 2.8], WOOD_D)
    for row in range(3):
        b.box([110.0, y + 4.5 + row * 5.0, 16.12], [13.0, 0.4, 0.15], WOOD, collide=False)
        for k in range(8):
            b.box([104.4 + k * 1.6, y + 6.6 + row * 5.0, 16.12], [1.4, 3.6 + (k % 3) * 0.4, 0.15],
                  ("#a83a3a", "#3a5a9a", "#3a8a3a", "#c8a040")[(k + row) % 4], collide=False)
    # torches on the walls
    for tx, tz in ((60.0, 19.9), (100.0, 19.9), (60.0, -17.9), (120.0, -17.9)):
        b.box([tx, y + 12.0, tz], [0.6, 2.4, 0.6], WOOD_D, collide=False)
        b.sphere([tx, y + 13.6, tz], [1.0, 1.4, 1.0], "#ffb84a", collide=False, material="neon")
    # the giant's portrait over the fireplace
    b.box([92.0, y + 20.0, 19.9], [10.0, 9.0, 0.2], GOLD, collide=False, material="metal")
    b.box([92.0, y + 20.0, 19.75], [8.6, 7.6, 0.1], "#5a8ac8", collide=False)
    b.box([92.0, y + 19.6, 19.69], [4.0, 4.4, 0.06], "#f0c8a0", collide=False)
    b.box([92.0, y + 22.1, 19.65], [4.4, 1.0, 0.06], "#6a3a1a", collide=False)
    twist_stomp = c.crusher(48.8, 52.2, -2.0, 4.0, y, up=10.0, period=3.2, phase=1.6, thick=4.0, look="boot",
                            twist=True, posts=False)
    # the giant's footstool and his chair, the way up onto his table
    b.box([61.0, y + 1.5, 1.0], [6.0, 3.0, 9.0], "#8a5a32", studs=True)
    b.box([61.0, y + 2.3, 1.0], [6.4, 0.8, 9.4], "#c8302a", collide=False)
    for lx in (58.6, 63.4):
        for lz in (-2.8, 4.8):
            b.box([lx, y - 0.3, lz], [0.8, 0.6, 0.8], WOOD_D, collide=False)
    b.box([68.0, y + 6.0, 1.0], [8.0, 1.0, 10.0], WOOD, studs=True)
    b.box([68.0, y + 6.3, 1.0], [7.0, 0.6, 9.0], "#2a5a9a", collide=False)
    for lx in (64.6, 71.4):
        for lz in (-3.2, 5.2):
            b.box([lx, y + 2.75, lz], [1.2, 5.5, 1.2], WOOD_D)
    b.box([68.0, y + 15.0, 6.6], [8.0, 17.0, 1.2], WOOD)
    b.box([68.0, y + 24.0, 6.6], [9.0, 1.4, 1.6], WOOD_D, collide=False)
    # the table, its legs, the dinner on it
    ty = 84.5
    b.box([89.0, ty - 0.75, 2.0], [30.0, 1.5, 20.0], WOOD, studs=True)
    for lx in (75.5, 102.5):
        for lz in (-6.5, 10.5):
            b.box([lx, (y + ty - 1.5) / 2.0, lz], [2.4, ty - 1.5 - y, 2.4], WOOD_D)
    b.cyl([88.0, ty + 0.15, 7.5], [9.0, 0.3, 9.0], "#f4f4f8", collide=False)
    b.cyl([88.0, ty + 0.35, 7.5], [6.0, 0.1, 6.0], "#e8d8b0", collide=False)
    b.sphere([86.5, ty + 1.3, 8.5], [3.0, 2.2, 2.6], "#c88a4a", collide=False)
    b.box([100.0, ty + 1.5, -5.0], [3.2, 3.0, 3.2], "#8a8a98", material="metal")
    b.box([100.0, ty + 3.05, -5.0], [3.0, 0.1, 3.0], "#e8d8a0", collide=False)
    b.box([79.0, ty + 0.9, -5.5], [5.0, 1.8, 3.0], "#ffd23a")
    b.cyl([92.5, ty + 1.0, 10.0], [2.0, 2.0, 2.0], STONE_D)
    b.cyl([92.5, ty + 2.6, 10.0], [0.8, 1.2, 0.8], "#f4f0e0", collide=False)
    b.rig("beanstalk_candle", 92.5, ty + 3.2, 10.0)
    # more of his dinner: a ham, grapes, an apple, his spoon and knife
    b.sphere([96.0, ty + 1.6, 8.0], [4.4, 3.2, 3.4], "#c86a5a", collide=False)
    b.cyl([98.6, ty + 1.6, 8.0], [0.8, 2.4, 0.8], "#f4eee0", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    for k in range(7):
        b.sphere([80.0 + (k % 3) * 0.9, ty + 0.6 + (k // 3) * 0.7, 10.0 + (k % 2) * 0.8], [1.2, 1.2, 1.2], "#8a3ac8",
                 collide=False)
    b.sphere([103.0, ty + 1.2, 10.0], [2.4, 2.4, 2.4], "#e8302a", collide=False)
    b.box([84.0, ty + 0.08, -6.6], [9.0, 0.16, 1.0], "#d8dce4", collide=False, material="metal")
    b.sphere([89.2, ty + 0.3, -6.6], [2.4, 0.6, 1.8], "#d8dce4", collide=False, material="metal")
    b.box([94.0, ty + 0.08, 11.2], [8.0, 0.16, 0.8], "#d8dce4", collide=False, material="metal")
    pea = c.roller(82.0, ty, 11.4, 82.0, ty, -7.4, r=1.6, period=4.0, travel=2.0, look="pea")
    fork = c.crusher(88.0, 91.0, -2.0, 4.0, ty, up=8.0, period=3.6, thick=3.0, look="fork", posts=False)
    # the golden goose's nest at the end of the table
    b.cyl([101.2, ty + 0.4, 1.0], [5.6, 0.8, 5.6], "#a8804a")
    b.add("torus", [101.2, ty + 0.9, 1.0], [5.8, 1.2, 5.8], "#8a6a3a", collide=False)
    b.rig("beanstalk_goose", 101.2, ty + 0.8, 1.0, yaw=-math.pi / 2.0)
    b.rig("beanstalk_giant", 116.0, y, 1.0, yaw=-math.pi / 2.0)
    return {"pea": pea, "fork": fork, "twist_stomp": twist_stomp}


def _sky(b: ArenaArea, rng: random.Random) -> None:
    """The clouds below, and other beanstalks growing up through them."""
    for k in range(24):
        a = k / 24.0 * math.tau + rng.uniform(-0.1, 0.1)
        rr = rng.uniform(70.0, 170.0)
        b.sphere([math.cos(a) * rr, rng.uniform(-22.0, -10.0), math.sin(a) * rr * 0.8],
                 [rng.uniform(30.0, 60.0), rng.uniform(6.0, 12.0), rng.uniform(24.0, 44.0)],
                 rng.choice((CLOUD, CLOUD_D, "#eef4fc")))
    for k, (x, z, h) in enumerate(((-40.0, 70.0, 90.0), (60.0, -80.0, 110.0), (-150.0, -90.0, 70.0),
                                   (140.0, 60.0, 120.0), (-100.0, 90.0, 80.0))):
        b.cyl([x, h / 2.0 - 15.0, z], [7.0, h, 7.0], STALK)
        _vines(b, x, z, 3.4, -10.0, h - 18.0, h / 30.0, k * 1.3)
        for j in range(5):
            a = j * 2.4 + k
            b.add("leaf", [x + math.cos(a) * 6.0, 4.0 + j * (h - 20.0) / 5.0, z + math.sin(a) * 6.0], [6.0, 0.4, 9.0],
                  LEAF, collide=False, r=[0.3, -a, 0.0])
        b.rig("beanstalk_tendril", x, h - 15.0, z, h=8.0, seed=float(k))


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(1234)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    c = Course(b, THEME)
    c.start(-150.0, 20.0, 0.0, math.pi / 2.0, width=26.0, depth=18.0)
    _garden(c, rng)
    _beans(c, rng)
    _stalk1(c, rng)
    s2 = _stalk2(c, rng)
    cl = _clouds(c, rng)
    ca = _castle(c, rng)
    c.node(-96.5, 50.5, -1.0)
    c.checkpoint(-92.0, 50.5, 0.0, "the beanstalk", yaw=math.pi / 2.0, r=4.5)
    c.node(-86.9, 50.5, 0.0, WALK, carry=s2["swing"])
    c.node(-57.6, 49.0, 0.0, JUMP)
    c.node(-50.0, 52.0, -11.0, JUMP)
    c.node(-39.0, 55.0, -8.0, JUMP)
    c.node(-34.0, 58.0, -1.0)
    c.checkpoint(-30.0, 58.0, 1.0, "the pea pod", yaw=math.pi / 2.0, r=4.5)
    c.power(-22.0, 58.0, 6.5)
    c.node(-26.5, 58.0, 1.0, WALK, cannon=s2["pod"])
    c.node(14.0, 74.0, 1.0, WALK, haz=cl["stomp"])
    c.node(19.5, 74.0, 1.0, WALK, haz=cl["boots"][0])
    c.node(28.5, 74.0, 1.0, WALK, haz=cl["boots"][1])
    c.node(37.5, 74.0, 1.0, WALK, haz=cl["boots"][2])
    c.node(46.0, 74.0, 1.0, WALK, haz=ca["twist_stomp"])
    c.checkpoint(54.0, 74.0, 1.0, "the giant's castle", yaw=math.pi / 2.0, r=5.0)
    c.power(55.0, 74.0, 12.0)
    c.node(55.0, 74.0, 1.0, JUMP)
    c.node(61.0, 77.0, 1.0, JUMP)
    c.node(68.0, 80.5, 1.0, JUMP)
    c.node(77.5, 84.5, 1.0, WALK, haz=ca["pea"])
    c.node(86.0, 84.5, 1.0, WALK, haz=ca["fork"])
    c.node(93.0, 84.5, 1.0)
    c.checkpoint(95.5, 84.5, 1.0, "the golden goose", r=5.0, finish=True, yaw=math.pi / 2.0)
    c.node(95.8, 84.5, 1.5)
    b.camera(-174.0, 34.0, 24.0, -120.0, 24.0, 0.0)
    b.camera(-120.0, 56.0, 34.0, -92.0, 40.0, 0.0)
    b.camera(-74.0, 70.0, -30.0, -50.0, 54.0, 0.0)
    b.camera(-6.0, 92.0, -34.0, 28.0, 76.0, 1.0)
    b.camera(64.0, 98.0, -14.0, 96.0, 84.0, 1.0)
    for name, x, z in (("the cottage", -160.0, 0.0), ("the bean sprouts", -123.0, 0.0), ("the beanstalk", -92.0, 0.0),
                       ("the vine swing", -72.0, 0.0), ("the pea pod", -25.0, 1.0), ("the boot rack", 32.0, 1.0),
                       ("the giant's castle", 84.0, 1.0), ("the golden goose", 101.0, 1.0)):
        b.landmark(x, z, name)
    c.done(fall_y=19.0, twist="fee_fi_fo_fum", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=220.0, accent="#8ad84a")
