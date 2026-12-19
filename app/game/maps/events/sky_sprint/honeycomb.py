"""Honeycomb Meadow: a summer meadow in the sky and the great beehive
hanging over it -- giant flowers, clover and dandelions, a wall of
honeycomb humming with bees, a vat of honey, a bee taxi and the queen's
chamber on top.

The course leaves the meadow over the flowers -- a bloom that throws you
up onto the hive's terrace -- crosses the **comb floor** (the queen's lamp
calls a colour and every other cell drops out: stand on the colour), wades
the **honey vat** between the rises of the honey, rides the **bee taxi** up
to the comb tower, hops the honeycomb pillars and reaches the queen.

The twist: **THE SWARM** -- the hive boils over: bees swarm across the
decks (jump them, or be bowled over), the honey rises and the comb calls
faster.

    start (-150,24,-20) -> the flowers -> the bloom (pad) -> the comb floor (colours) -> CP1 (-55,40,-10)
    the honey vat (tide) -> CP2 (-17,42,-10) -> the bee taxi -> CP3 the comb tower (18,62,-32)
    the honeycomb pillars -> FINISH the queen's chamber (48,72,0)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, flight
from .common import DECK_T, JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#2a8ae8", "horizon": "#d8f4ff", "sun": [0.5, 0.8, 0.3], "clouds": 0.7, "tint": "#fffae8"}
AMBIENT = "#c8d8e8"
GROUND = "#6ab84a"
FOG = 820.0

HONEY = "#ffb020"
AMBER = "#e8841a"
WAX = "#ffe08a"
WAX_D = "#e8b84a"
COMB = "#f4c040"
BROWN = "#7a4a1a"
LEAF = "#5aa83a"
LEAF_D = "#3a7a2a"
GRASS = "#7ac84a"
STEM = "#4a9a3a"
CELLS = ("#ffb020", "#ff6a2a", "#ffe85a", "#a85ad8")      # honey, orange, pollen, royal jelly

THEME = {
    "deck": WAX, "trim": AMBER, "trim_m": "", "under": WAX_D, "post": BROWN,
    "stone_a": COMB, "stone_b": WAX, "rail": BROWN, "arch": AMBER,
    "finish": HONEY, "glow": "#fff4a0", "pad": "#ff8ab8", "boost": HONEY,
    "belt": AMBER, "roller": HONEY, "hub": BROWN, "start": "#f4f0c8",
    "gate": "#ffb020", "look": "bee", "ring": AMBER, "grate": BROWN,
}


# ================================================================ helpers
def _hexcell(b: ArenaArea, x: float, y: float, z: float, r: float, h: float, colour: str, collide: bool = True,
             studs: bool = False) -> None:
    """One cell of honeycomb standing up: a hexagonal prism ``r`` to its
    points (along x), ``h`` tall, its top at ``y``."""
    b.add("hexprism", [x, y - h / 2.0, z], [2.0 * r, h, r * math.sqrt(3.0)], colour, collide=collide, studs=studs)


def _flower(b: ArenaArea, x: float, y: float, z: float, r: float, petals: str, centre: str, stem_to: float,
            n: int = 10) -> None:
    """A giant flower to stand on: its head a disc (the step) ringed with
    petals, a seeded middle, its stem down to ``stem_to`` with a leaf."""
    b.cyl([x, y - 0.6, z], [r * 2.0, 1.2, r * 2.0], petals, studs=True)
    for k in range(n):
        a = k / n * math.tau
        b.sphere([x + math.cos(a) * r * 1.05, y - 0.7, z + math.sin(a) * r * 1.05], [r * 0.9, 0.8, r * 0.55], petals,
                 collide=False, r=[0.0, -a, 0.0])
    b.cyl([x, y + 0.08, z], [r * 0.9, 0.16, r * 0.9], centre, collide=False)
    b.cyl([x, (y - 1.2 + stem_to) / 2.0, z], [0.9, y - 1.2 - stem_to, 0.9], STEM)
    b.box([x + 1.6, (y + stem_to) / 2.0, z], [3.0, 0.3, 1.6], LEAF, collide=False, r=[0.0, 0.0, -0.5])


def _sunflower(b: ArenaArea, x: float, y: float, z: float, h: float, yaw: float, s: float = 1.0) -> None:
    """A sunflower standing tall, its face turned ``yaw`` (scenery)."""
    b.cyl([x, y + h / 2.0, z], [0.8 * s, h, 0.8 * s], STEM)
    fx, fz = math.sin(yaw), math.cos(yaw)
    b.cyl([x + fx * 0.6, y + h, z + fz * 0.6], [5.0 * s, 0.8 * s, 5.0 * s], "#7a4a1a", collide=False,
          r=[math.pi / 2.0, yaw, 0.0])
    for k in range(12):
        a = k / 12.0 * math.tau
        px, py = math.cos(a) * 3.4 * s, math.sin(a) * 3.4 * s
        b.box([x + fx * 0.5 + math.cos(yaw) * px, y + h + py, z + fz * 0.5 - math.sin(yaw) * px],
              [1.2 * s, 2.2 * s, 0.3 * s], "#ffd23a", collide=False, r=[0.0, yaw, a + math.pi / 2.0])
    for side in (-1.0, 1.0):
        b.box([x + side * 1.4 * s, y + h * 0.45, z], [2.6 * s, 0.3, 1.4 * s], LEAF, collide=False,
              r=[0.0, 0.0, side * 0.4])


# =============================================================== the meadow
def _meadow(c: Course, rng: random.Random) -> None:
    """The start: a meadow island, its grass full of clover and daisies,
    sunflowers standing round it, a beekeeper at his hives."""
    b = c.b
    y = 17.5
    c.deck(-176.0, -141.0, -50.0, 10.0, y, colour=GRASS, trim=LEAF_D, under=False)
    b.box([-150.0, 20.05, -20.0], [18.0, 5.1, 26.0], "#8a6a3a")
    for k in range(3):
        f = 1.0 - k * 0.3
        b.box([-158.0, y - DECK_T - (k + 0.5) * 4.0, -20.0], [35.0 * f, 4.0, 60.0 * f], "#8a5a2a" if k else "#6a4a22",
              collide=False)
    for x, z, h, yaw in ((-172.0, -44.0, 16.0, 0.6), (-170.0, 4.0, 20.0, 2.2), (-162.0, -46.0, 13.0, 0.3),
                         (-144.0, 6.0, 15.0, 2.8)):
        _sunflower(b, x, y, z, h, yaw)
    for k in range(18):
        x, z = rng.uniform(-174.0, -143.0), rng.choice((rng.uniform(-48.0, -36.0), rng.uniform(-4.0, 8.0)))
        col = rng.choice(("#ffffff", "#ff8ab8", "#ffe83a", "#a87ad8"))
        b.cyl([x, y + 0.15, z], [0.3, 0.3, 0.3], STEM, collide=False)
        b.cyl([x, y + 0.35, z], [1.4, 0.1, 1.4], col, collide=False)
        b.cyl([x, y + 0.42, z], [0.5, 0.06, 0.5], "#ffd23a", collide=False)
    # the beekeeper's hives: wooden boxes, stacked, a smoker on top
    for k, (x, z) in enumerate(((-170.0, -30.0), (-170.0, -22.0), (-170.0, -14.0))):
        for j in range(2 + k % 2):
            b.box([x, y + 1.0 + j * 2.0, z], [4.0, 2.0, 4.0], "#f4f0e0" if j % 2 else "#e8dcb8")
        b.box([x, y + 2.2 + (2 + k % 2) * 2.0 - 1.0, z], [4.6, 0.4, 4.6], "#c8a070")
        b.box([x + 2.05, y + 0.5, z], [0.1, 0.5, 1.6], "#3a2a1a", collide=False)
    # the beekeeper beside the first hive, working his smoker at its door
    b.rig("honeycomb_beekeeper", -166.0, y, -34.0, yaw=-0.46, hive_p=[-168.0, y + 0.5, -30.0])
    # a straw skep, its rings of plaited straw, bees at its door
    for k in range(6):
        w = 7.0 - k * 0.9
        b.cyl([-160.0, y + 0.6 + k * 1.1, -44.0], [w, 1.1, w], "#e8c070" if k % 2 else "#d8a850")
    b.sphere([-160.0, y + 7.2, -44.0], [2.6, 1.6, 2.6], "#d8a850", collide=False)
    b.box([-160.0, y + 0.6, -40.6], [1.4, 1.0, 0.2], "#3a2a1a", collide=False)
    b.rig("honeycomb_bees", -160.0, y + 4.0, -44.0, r=6.0, n=4, seed=11.0)
    # clover leaves in the grass
    for k in range(14):
        cx, cz = rng.uniform(-174.0, -162.0), rng.uniform(-30.0, -10.0)
        for j in range(3):
            a = j / 3.0 * math.tau + k
            b.cyl([cx + math.cos(a) * 0.7, y + 0.05, cz + math.sin(a) * 0.7], [1.2, 0.1, 1.2], LEAF, collide=False)
    b.rig("honeycomb_ladybug", -160.0, y + 0.02, 4.0, r=3.0)
    b.rig("honeycomb_butterflies", -156.0, 30.0, -20.0, r=22.0, n=6)


# ============================================================== the flowers
def _flowers(c: Course) -> None:
    """The flowers out to the hive: a daisy to land on, and a great pink
    bloom whose middle throws you up onto the hive's terrace."""
    b = c.b
    _flower(b, -134.5, 26.0, -20.0, 5.0, "#ffffff", "#ffd23a", 8.0, n=12)
    # two smaller daisies either side catch a racer bumped off in the
    # scramble from the start; from either it is a hop back to the big one
    _flower(b, -136.0, 25.2, -30.2, 3.6, "#c8a8f0", "#ffd23a", 9.0)
    _flower(b, -135.5, 25.6, -9.4, 3.6, "#ffe83a", "#ff9a2a", 9.5)
    _flower(b, -119.0, 25.0, -17.0, 4.4, "#ff8ab8", "#ffe85a", 6.0, n=12)
    c.pad(-119.0, 25.0, -17.0, up=54.0, forward=6.0, yaw=math.atan2(18.0, 5.0), r=2.4)
    b.rig("honeycomb_bloom", -119.0, 25.0, -17.0, r=4.4)
    c.node(-144.5, 24.0, -20.0, JUMP)
    c.node(-132.0, 26.0, -20.0, JUMP)
    c.node(-119.0, 25.0, -17.0, PAD)


# ================================================================= the hive
def _hive_wall(b: ArenaArea, rng: random.Random) -> None:
    """The hive: a great wall of honeycomb hanging behind the course, its
    cells capped with wax or brimming with honey, bees crawling over it."""
    r = 4.0
    for i in range(22):
        for j in range(9):
            x = -112.0 + i * r * 1.5
            y = 22.0 + j * r * math.sqrt(3.0) + (i % 2) * r * math.sqrt(3.0) / 2.0
            if y > 22.0 + 40.0 + 10.0 * math.sin(i * 0.4):
                continue
            col = HONEY if (i * 7 + j * 3) % 5 == 0 else (WAX if (i + j) % 3 == 0 else COMB)
            b.add("hexprism", [x, y, -58.0], [2.0 * r - 0.3, 3.0, r * math.sqrt(3.0) - 0.3], col, collide=False,
                  r=[math.pi / 2.0, 0.0, 0.0])
            if col == HONEY:
                b.add("hexprism", [x, y, -56.4], [2.0 * r - 1.4, 0.2, r * math.sqrt(3.0) - 1.4], "#ffc84a",
                      collide=False, r=[math.pi / 2.0, 0.0, 0.0], material="glass")
    b.rig("honeycomb_crawlers", -30.0, 40.0, -55.8, w=140.0, h=36.0, n=16)
    # a cluster of comb hanging under the far end of the wall, cells
    # dangling from it like a chandelier
    for k in range(14):
        a = k / 14.0 * math.tau
        rr = 6.0 + (k % 3) * 2.4
        hx, hz = 52.0 + math.cos(a) * rr, -46.0 + math.sin(a) * rr * 0.6
        h = 6.0 + (k % 4) * 3.0
        _hexcell(b, hx, 70.0 - (k % 3) * 4.0, hz, 2.6, h, HONEY if k % 3 == 0 else (COMB if k % 2 else WAX_D),
                 collide=False)
    _hexcell(b, 52.0, 74.0, -46.0, 7.0, 6.0, WAX_D, collide=False)
    b.box([52.0, 80.0, -52.0], [2.0, 12.0, 2.0], BROWN, collide=False)
    b.rig("honeycomb_drips", -30.0, 22.0, -55.0, w=140.0, n=10)


def _comb_floor(c: Course, rng: random.Random) -> int:
    """The comb floor: a field of hexagonal cells in four colours; the
    queen's lamp calls one and every cell of another colour drops out."""
    b = c.b
    y = 40.0
    c.deck(-104.0, -96.0, -24.0, 0.0, y, colour=WAX, trim=AMBER, skip=("x1",))
    b.box([-100.0, y - DECK_T - 3.0, -12.0], [6.0, 6.0, 20.0], WAX_D)
    r = 3.6
    tiles = []
    for i in range(6):
        for j in range(5):
            cx = -92.0 + i * r * 1.5
            cz = -22.0 + j * r * math.sqrt(3.0) + (i % 2) * r * math.sqrt(3.0) / 2.0
            ci = (i * 3 + j * 2 + (i * j) % 2) % 4
            tiles.append((cx - r, cx + r, cz - r * math.sqrt(3.0) / 2.0, cz + r * math.sqrt(3.0) / 2.0, ci))
    c.colour_floor("comb", tiles, y, CELLS, period=7.0, warn=2.4, drop=2.0, phase=0.5, seed=5,
                   lamp=(-78.0, y + 16.0, -27.0), under=WAX_D, shape="hexprism")
    # the lamp hangs on a comb-stalk from the hive
    b.box([-78.0, y + 22.0, -42.0], [1.2, 1.2, 30.0], BROWN)
    b.box([-78.0, y + 19.6, -27.0], [0.4, 4.0, 0.4], BROWN)
    # the deck off the far side
    c.deck(-61.0, -48.0, -18.0, -2.0, y, colour=WAX, trim=AMBER)
    b.box([-54.5, y - DECK_T - 3.0, -10.0], [8.0, 6.0, 12.0], WAX_D)
    swarm = c.roller(-52.0, y, -30.0, -52.0, y, 10.0, r=1.6, period=3.0, travel=1.4, look="bee", twist=True)
    c.node(-99.0, y, -10.0, WALK, colour="comb")
    c.node(-86.0, y, -10.0, WALK, colour="comb")
    c.node(-75.0, y, -10.0, WALK, colour="comb")
    c.node(-58.0, y, -10.0, WALK, haz=swarm)
    c.checkpoint(-55.0, y, -10.0, "the comb floor", yaw=math.pi / 2.0, r=5.0)
    c.power(-59.0, y, -15.0)
    return swarm


def _vat(c: Course, rng: random.Random) -> int:
    """The honey vat: a trough of wax walls, stairs down into it and up out
    of it, the honey rising over its floor and falling again; honey pots
    and a dipper along its sides."""
    b = c.b
    y0, y1, low = 40.0, 42.0, 30.0
    flight(b, "x", -48.0, -42.0, -16.0, -4.0, y0, low, WAX, fill=26.0)
    b.box([-36.0, 27.4, -10.0], [12.0, 2.8, 12.0], WAX_D)
    c.deck(-42.0, -30.0, -16.0, -4.0, low, colour=AMBER, trim=WAX_D, under=False, skip=("x0", "x1", "z0", "z1"))
    flight(b, "x", -30.0, -24.0, -16.0, -4.0, low, y1, WAX, fill=26.0)
    for side in (-1.0, 1.0):
        z = -10.0 + side * 7.0
        b.box([-36.0, 35.0, z], [24.0, 18.0, 2.0], COMB)
        b.box([-36.0, 44.3, z], [24.4, 0.6, 2.4], AMBER)
        for k in range(4):
            x = -45.0 + k * 6.0
            b.cyl([x, 45.6, z], [2.4, 2.0, 2.4], "#c8783a")
            b.cyl([x, 46.9, z], [1.6, 0.6, 1.6], "#c8783a")
            b.box([x, 46.1, z], [2.6, 0.4, 2.6], "#f4f0e0", collide=False)
    tide = c.tide(-48.0, -24.0, -16.0, -4.0, 27.5, 35.5, period=9.0, look="honey")
    b.box([-36.0, 47.0, -14.0], [0.6, 0.6, 9.0], BROWN, collide=False, r=[0.6, 0.0, 0.0])
    b.rig("honeycomb_dipper", -36.0, 44.0, -10.0)
    c.node(-50.0, y0, -10.0, WALK, haz=tide, wade=2.8)
    c.node(-36.0, low, -10.0)
    return tide


def _taxi(c: Course, rng: random.Random) -> dict:
    """CP2's deck, the bee taxi that flies you up from it to the comb tower,
    the tower (a column of honeycomb), CP3 on its top."""
    b = c.b
    y = 42.0
    c.deck(-24.0, -10.0, -18.0, -2.0, y, colour=WAX, trim=AMBER, skip=("x0",))
    b.box([-17.0, y - DECK_T - 4.0, -10.0], [10.0, 8.0, 12.0], WAX_D)
    swarm = c.roller(-14.0, y, -26.0, -14.0, y, 6.0, r=1.6, period=3.2, travel=1.4, phase=1.0, look="bee", twist=True)
    taxi = c.shuttle((-6.0, y, -10.0), (6.0, 62.0, -32.0), period=9.0, dwell=0.2, via=(-2.0, 70.0, -20.0), look="bee",
                     deck=(5.0, 5.0), reach=5.2, board_dir=(1.0, 0.0), land_dir=(1.0, 0.0))
    # the comb tower: a column of hexagonal cells, its top a landing
    top = 62.0
    for k, (dx, dz) in enumerate(((0.0, 0.0), (6.0, 3.5), (6.0, -3.5), (-6.0, 3.5), (-6.0, -3.5), (0.0, 7.0),
                                  (0.0, -7.0))):
        h = 34.0 - (k % 3) * 4.0
        _hexcell(b, 18.0 + dx, top - DECK_T, -32.0 + dz, 4.0, h, COMB if k % 2 else WAX_D)
    c.deck(10.0, 26.0, -40.0, -24.0, top, colour=WAX, trim=AMBER)
    c.node(-22.0, y, -10.0, WALK, haz=swarm)
    c.checkpoint(-17.0, y, -10.0, "the honey vat", yaw=math.pi / 2.0, r=5.0)
    c.power(-21.5, y, -13.5)
    c.node(-11.2, y, -10.0, WALK, carry=taxi)
    c.node(13.0, top, -32.0)
    c.checkpoint(18.0, top, -32.0, "the bee taxi", yaw=math.pi / 2.0, r=5.0)
    return {"taxi": taxi}


def _crown(c: Course, rng: random.Random) -> None:
    """The honeycomb pillars up from the tower, and the queen's chamber:
    a round of honeycomb walls round her throne of royal jelly."""
    b = c.b
    pillars = ((31.0, 64.5, -30.0), (37.0, 67.0, -23.0), (41.0, 69.5, -15.0))
    c.node(24.0, 62.0, -31.0, JUMP)
    for k, (x, y, z) in enumerate(pillars):
        _hexcell(b, x, y, z, 2.8, 14.0 + k * 3.0, COMB if k % 2 else HONEY, studs=True)
        b.add("hexprism", [x, y + 0.04, z], [4.6, 0.08, 4.6 * math.sqrt(3.0) / 2.0], WAX, collide=False)
        c.node(x, y, z, JUMP)
    y = 72.0
    c.deck(38.0, 58.0, -10.0, 10.0, y, colour=WAX, trim=AMBER)
    b.box([48.0, y - DECK_T - 5.0, 0.0], [14.0, 10.0, 14.0], WAX_D)
    # the chamber's wall: a half-round of honeycomb behind the queen
    for k in range(9):
        a = (k - 4) * 0.3
        h = 8.0 - abs(k - 4) * 0.9
        _hexcell(b, 48.0 + math.cos(a) * 9.5, y + h, math.sin(a) * 9.5, 1.8, h, COMB if k % 2 else HONEY)
    b.rig("honeycomb_queen", 54.0, y, 0.0, yaw=-math.pi / 2.0)
    c.node(44.0, y, -4.0)
    c.checkpoint(48.0, y, 0.0, "the queen's chamber", r=6.0, finish=True, yaw=math.pi / 2.0)
    c.node(48.5, y, 0.5)


# ================================================================ the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """A bright summer sky: white cloud below, the sun, bees about their
    business, butterflies and dragonflies, dandelion seeds drifting."""
    b.rig("ss_cloudsea", 0.0, -20.0, 0.0, w=940.0, d=880.0, n=110, wind=[1.6, 0.6], colour="#ffffff",
          shade="#c8d8e8", size=1.4)
    b.rig("ss_cloudsea", 0.0, -44.0, 0.0, w=940.0, d=880.0, n=50, wind=[1.0, 0.4], colour="#f0f6ff",
          shade="#a8b8d0", size=1.7)
    b.rig("honeycomb_bees", -80.0, 50.0, -30.0, r=50.0, n=14)
    b.rig("honeycomb_bees", 20.0, 66.0, -20.0, r=36.0, n=10, seed=3.0)
    b.rig("honeycomb_bees", -150.0, 30.0, -20.0, r=26.0, n=6, seed=7.0)
    b.rig("honeycomb_bumble", -110.0, 34.0, 10.0, r=14.0)
    b.rig("honeycomb_butterflies", -40.0, 56.0, 20.0, r=40.0, n=8, seed=2.0)
    b.rig("honeycomb_dragonfly", 0.0, 50.0, 10.0, r=30.0)
    b.rig("honeycomb_seeds", -60.0, 40.0, 0.0, w=240.0, d=160.0, n=40)
    b.rig("honeycomb_pollen", -78.0, 44.0, -10.0, r=16.0, n=20)
    # flower islets near the course
    for x, y, z in ((-120.0, 16.0, 30.0), (-60.0, 22.0, 34.0), (0.0, 30.0, 28.0), (60.0, 40.0, 30.0),
                    (-30.0, 20.0, -90.0), (40.0, 36.0, -90.0)):
        b.cyl([x, y, z], [16.0, 2.0, 12.0], GRASS)
        b.cone([x, y - 7.0, z], [14.0, 12.0, 10.0], "#8a5a2a", r=[math.pi, 0.0, 0.0], collide=False)
        for j in range(4):
            fx, fz = x + rng.uniform(-5.0, 5.0), z + rng.uniform(-3.5, 3.5)
            h = rng.uniform(3.0, 7.0)
            b.cyl([fx, y + 1.0 + h / 2.0, fz], [0.5, h, 0.5], STEM)
            b.cyl([fx, y + 1.0 + h, fz], [3.2, 0.5, 3.2], rng.choice(("#ffffff", "#ff8ab8", "#ffe83a", "#a87ad8")))
            b.cyl([fx, y + 1.3 + h, fz], [1.2, 0.2, 1.2], "#ffd23a", collide=False)
    for k in range(10):
        a = k / 10.0 * math.tau + 0.3
        d = rng.uniform(360.0, 480.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        b.cyl([x, -6.0, z], [60.0, 6.0, 50.0], GRASS, collide=False)
        b.cone([x, -18.0, z], [56.0, 18.0, 46.0], "#8a5a2a", r=[math.pi, 0.0, 0.0], collide=False)
        for j in range(3):
            fx, fz = x + rng.uniform(-18.0, 18.0), z + rng.uniform(-14.0, 14.0)
            b.cyl([fx, 4.0, fz], [1.0, 14.0, 1.0], STEM, collide=False)
            b.cyl([fx, 11.4, fz], [8.0, 1.0, 8.0], rng.choice(("#ffffff", "#ff8ab8", "#ffe83a", "#a87ad8")))


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(777)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    _hive_wall(b, rng)
    c = Course(b, THEME)
    c.start(-150.0, 24.0, -20.0, math.pi / 2.0, width=26.0, depth=18.0)
    _meadow(c, rng)
    _flowers(c)
    _comb_floor(c, rng)
    _vat(c, rng)
    _taxi(c, rng)
    _crown(c, rng)
    b.camera(-176.0, 44.0, 10.0, -120.0, 30.0, -20.0)
    b.camera(-110.0, 64.0, 12.0, -76.0, 40.0, -12.0)
    b.camera(-60.0, 60.0, 14.0, -30.0, 36.0, -10.0)
    b.camera(-10.0, 80.0, 10.0, 18.0, 62.0, -30.0)
    b.camera(64.0, 88.0, 20.0, 44.0, 70.0, -4.0)
    for name, x, z in (("the meadow", -158.0, -20.0), ("the flowers", -125.0, -18.0), ("the comb floor", -78.0, -10.0),
                       ("the hive", -30.0, -58.0), ("the honey vat", -36.0, -10.0), ("the bee taxi", -6.0, -10.0),
                       ("the comb tower", 18.0, -32.0), ("the queen's chamber", 48.0, 0.0)):
        b.landmark(x, z, name)
    c.done(fall_y=8.0, twist="swarm", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=200.0, accent="#ffb020")
