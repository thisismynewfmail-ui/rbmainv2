"""Aurora Ice Palace: an ice queen's palace of crystal hung in the night
under the northern lights -- a gatehouse of ice spires, a frozen
waterfall, a ballroom floored with polished ice, a great hall of
chandeliers over a chasm, a luge that winds down round a crystal tower,
a terrace of black ice under the aurora and the queen's throne on top.

The course crosses the bridge to the gatehouse, climbs the frozen
waterfall's crystals, skates the **ice** ballroom (you slide: aim early,
mind the holes beside the sculptures), swings the great hall on its
**chandeliers**, climbs the tower and rides the **ice slide** down round
it to the terrace, slides along the terrace's **black ice** and climbs
the crystals to the throne.

The twist: **DEEP FREEZE** -- the queen's breath freezes every floor on
the course: it is all ice while it lasts.

    start (-150,30,30) -> the bridge -> the frozen waterfall -> the ballroom (ice) -> CP1 (-18,42,30)
    the chandeliers (two swings) -> CP2 (43,42,30) -> the tower -> the ice slide
    the aurora terrace (ice) -> CP3 (105,38,-40) -> the crystals -> FINISH the throne (99,56,-4)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, flight
from .common import DECK_T, JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#04102a", "horizon": "#1a4a6a", "sun": [0.3, 0.45, -0.7], "clouds": 0.3, "tint": "#d8f4ff"}
AMBIENT = "#8ab0d8"
GROUND = "#1a2a3a"
FOG = 720.0

ICE = "#cfeeff"
ICE_D = "#8ac8f0"
ICE_L = "#eaf8ff"
CRYSTAL = "#a8e0ff"
FROST = "#f4fbff"
SNOW = "#f8fcff"
DEEP = "#3a7ab8"
SILVER = "#c8d8e8"
AURORA = ("#5aff9a", "#3ad8ff", "#c85aff")
BLACK_ICE = "#2a4a6a"

THEME = {
    "deck": SNOW, "trim": ICE_D, "trim_m": "glass", "under": ICE_D, "post": ICE_D,
    "stone_a": ICE, "stone_b": CRYSTAL, "rail": SILVER, "arch": DEEP,
    "finish": SILVER, "glow": "#bfefff", "pad": CRYSTAL, "boost": "#5aff9a",
    "belt": ICE_D, "roller": SNOW, "hub": SILVER, "start": "#e8f4fc",
    "gate": "#5ad8ff", "look": "ice", "ring": SILVER, "grate": SILVER,
}


# ================================================================ helpers
def _spire(b: ArenaArea, x: float, y: float, z: float, h: float, w: float = 3.0, glow: bool = True) -> None:
    """A crystal spire: a hexagonal shaft of ice and its point, a light in
    its tip."""
    b.cyl([x, y + h / 2.0, z], [w, h, w], CRYSTAL, material="glass", alpha=0.85)
    b.cone([x, y + h + w * 1.2, z], [w * 1.1, w * 2.4, w * 1.1], ICE_L, collide=False, material="glass", alpha=0.9)
    if glow:
        b.sphere([x, y + h + w * 0.4, z], [w * 0.5, w * 0.5, w * 0.5], "#bfefff", collide=False, material="neon")


def _icicles(b: ArenaArea, rng: random.Random, x0: float, x1: float, z: float, y: float, n: int,
             along_x: bool = True) -> None:
    """A fringe of icicles hanging under an edge."""
    for k in range(n):
        u = x0 + (k + 0.5) * (x1 - x0) / n
        ln = rng.uniform(1.2, 3.4)
        p = [u, y - ln / 2.0, z] if along_x else [z, y - ln / 2.0, u]
        b.cone(p, [0.6, ln, 0.6], ICE_L, collide=False, r=[math.pi, 0.0, 0.0], material="glass", alpha=0.9)


def _crystal(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A step of crystal: a hexagonal block of ice to jump to, its top
    frosted, shards growing off its foot."""
    b.cyl([x, y - 1.5 * s, z], [5.6 * s, 3.0 * s, 5.6 * s], CRYSTAL, studs=True, material="glass", alpha=0.95)
    b.cyl([x, y - 3.4 * s, z], [4.0 * s, 0.8 * s, 4.0 * s], ICE_D, collide=False, material="glass")
    b.cone([x, y - 5.6 * s, z], [3.6 * s, 3.6 * s, 3.6 * s], ICE_D, collide=False, r=[math.pi, 0.0, 0.0],
           material="glass", alpha=0.9)


def _tree(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A tree of ice: a glass trunk and tiers of crystal boughs, frost on
    their tips."""
    b.cyl([x, y + 2.0 * s, z], [0.9 * s, 4.0 * s, 0.9 * s], ICE_D, material="glass")
    for k in range(3):
        w = (4.4 - k * 1.2) * s
        b.cone([x, y + (4.0 + k * 2.2) * s, z], [w, 3.0 * s, w], CRYSTAL if k % 2 else ICE_L, material="glass",
               alpha=0.9)
    b.sphere([x, y + 10.1 * s, z], [0.7 * s, 0.7 * s, 0.7 * s], "#bfefff", collide=False, material="neon")


def _balustrade(b: ArenaArea, x0: float, x1: float, z: float, y: float, gap: float = 2.4) -> None:
    """A low rail of ice posts along a deck edge running along x."""
    n = int((x1 - x0) / gap)
    for k in range(n + 1):
        b.cyl([x0 + k * (x1 - x0) / max(1, n), y + 0.9, z], [0.5, 1.8, 0.5], ICE_L, material="glass")
    b.box([(x0 + x1) / 2.0, y + 1.95, z], [x1 - x0 + 0.5, 0.3, 0.6], SILVER, material="metal")


def _keep(b: ArenaArea, rng: random.Random) -> None:
    """The palace keep behind the ballroom: a great hall of ice under a
    crown of spires, its windows lit blue -- scenery the course runs past."""
    x, z, base, top = -54.0, 74.0, 10.0, 70.0
    b.box([x, (base + top) / 2.0, z], [44.0, top - base, 20.0], ICE, material="glass", alpha=0.95)
    b.box([x, top + 2.0, z], [46.0, 4.0, 22.0], ICE_D, material="glass")
    for k in range(5):
        _spire(b, x - 20.0 + k * 10.0, top + 4.0, z, 16.0 + (k % 2) * 10.0 + (8.0 if k == 2 else 0.0), w=3.4)
    for row in range(3):
        for col in range(6):
            wx = x - 17.5 + col * 7.0
            wy = base + 12.0 + row * 16.0
            b.box([wx, wy, z - 10.05], [2.4, 7.0, 0.1], "#5ad8ff", collide=False, material="neon")
            b.cone([wx, wy + 4.6, z - 10.05], [2.4, 2.4, 0.1], "#5ad8ff", collide=False, material="neon")
    for sx in (x - 24.0, x + 24.0):
        _spire(b, sx, base, z, top - base + 6.0, w=6.0)
    b.cone([x, base - 12.0, z], [44.0, 24.0, 20.0], ICE_D, r=[math.pi, 0.0, 0.0], collide=False, material="glass")


# ============================================================ the gatehouse
def _gate(c: Course, rng: random.Random) -> None:
    """The start, the bridge and the gatehouse: two spires of ice either
    side of the bridge, the arch between them, penguin footmen bowing."""
    b = c.b
    y = 30.0
    c.deck(-141.0, -118.0, 26.0, 34.0, y, colour=ICE_L, trim=ICE_D, skip=("x0",))
    for x in (-136.0, -128.0, -120.0):
        b.box([x, y - DECK_T - 5.0, 30.0], [1.6, 10.0, 1.6], ICE_D)
    for z in (26.4, 33.6):
        for k in range(8):
            b.cyl([-139.5 + k * 3.0, y + 1.0, z], [0.6, 2.0, 0.6], ICE_L, material="glass")
        b.box([-129.0, y + 2.2, z], [22.0, 0.4, 0.6], SILVER, material="metal")
    for z in (22.0, 38.0):
        b.box([-131.0, y - 2.0, z], [6.0, 4.0, 6.0], ICE_D)
        _spire(b, -131.0, y, z, 22.0, w=4.0)
    for k in range(11):
        a = k / 10.0 * math.pi
        b.box([-131.0, y + 22.0 + math.sin(a) * 6.0, 30.0 + math.cos(a) * 8.0], [1.2 + k * 0.011, 1.8, 2.8], ICE_L,
              material="glass")
    b.rig("icepalace_penguin", -128.5, y, 23.6, yaw=0.0, style="bow")
    b.rig("icepalace_penguin", -128.5, y, 36.4, yaw=math.pi, style="bow", seed=1)
    b.rig("icepalace_lights", -141.0, y + 2.6, 26.4, b=[-118.0, y + 2.6, 26.4], n=14)
    b.rig("icepalace_lights", -141.0, y + 2.6, 33.6, b=[-118.0, y + 2.6, 33.6], n=14, seed=2)
    # the start deck's own frosted foot, icicles under the bridge
    _icicles(b, rng, -141.0, -118.0, 26.0, y - DECK_T, 10)
    _icicles(b, rng, -141.0, -118.0, 34.0, y - DECK_T, 10)


def _waterfall(c: Course, rng: random.Random) -> None:
    """The frozen waterfall: a cascade of ice down the cliff behind the
    crystals that step up it, icicles, frost."""
    b = c.b
    steps = ((-114.0, 32.0, 30.0), (-107.5, 34.5, 26.5), (-101.0, 37.0, 31.0), (-94.5, 39.5, 27.0))
    for k, (x, y, z) in enumerate(steps):
        _crystal(b, x, y, z)
        c.node(x, y, z, JUMP)
    # the cascade: tiers of ice spilling down from the ballroom's edge
    for k in range(6):
        y = 42.0 - k * 6.0
        b.box([-104.0 + k * 0.4, y - 3.0, 40.0 + k * 0.3], [30.0 - k * 2.0, 6.0, 4.0 + k * 0.6], ICE_D if k % 2 else ICE,
              material="glass", alpha=0.8, collide=False)
    for k in range(9):
        b.box([-116.0 + k * 3.2, 14.0, 44.0], [2.0, 28.0, 0.6], ICE_L, collide=False, material="glass", alpha=0.7)
    b.rig("icepalace_crystal", -104.0, 30.0, 40.0, w=28.0, h=24.0, n=14)
    b.box([-104.0, 6.0, 42.0], [34.0, 4.0, 10.0], ICE_D, collide=False)
    b.box([-104.0, 3.5, 42.0], [30.0, 1.0, 8.0], SNOW, collide=False)


# ============================================================== the ballroom
def _ballroom(c: Course, rng: random.Random) -> None:
    """The ballroom: a floor of polished ice under an open roof of crystal
    arches, two holes cut in it beside the ice sculptures (a swan and a
    bear) that you have to slide round, pillars along its sides."""
    b = c.b
    y = 42.0
    c.deck(-90.0, -84.0, 24.0, 36.0, y, colour=SNOW, trim=ICE_D, skip=("x1",))
    pieces = ((-84.0, -66.0, 14.0, 46.0, ("x0", "x1")), (-66.0, -58.0, 14.0, 34.0, ("x0", "x1")),
              (-66.0, -58.0, 42.0, 46.0, ("x0", "x1")), (-58.0, -46.0, 14.0, 46.0, ("x0", "x1")),
              (-46.0, -38.0, 24.0, 46.0, ("x0", "x1")), (-38.0, -24.0, 14.0, 46.0, ("x0", "x1")))
    for x0, x1, z0, z1, skip in pieces:
        c.deck(x0, x1, z0, z1, y, colour=ICE, trim=ICE_D, studs=False, material="glass", skip=skip)
    c.ice(-84.0, -24.0, 14.0, 46.0, y)
    b.box([-54.0, y - DECK_T - 2.0, 30.0], [60.0, 4.0, 4.0], ICE_D)
    # the inlaid star in the ice, the sculptures, the pillars, the roof
    for k in range(8):
        a = k / 8.0 * math.tau
        b.box([-54.0 + math.cos(a) * 3.0, y + 0.02, 30.0 + math.sin(a) * 3.0], [2.4, 0.04, 0.5], DEEP,
              collide=False, r=[0.0, -a, 0.0])
    # the swan: base, body, neck and head, wings up
    b.box([-60.0, y + 1.0, 30.0], [4.4, 2.0, 4.4], ICE_D, material="glass")
    b.sphere([-60.0, y + 3.4, 30.0], [3.6, 2.8, 5.0], ICE_L, material="glass", alpha=0.9)
    for k in range(5):
        b.box([-60.0, y + 4.6 + k * 0.9, 31.8 - k * 0.15], [0.8, 0.9, 0.8], ICE_L, material="glass")
    b.sphere([-60.0, y + 9.2, 31.6], [1.2, 1.0, 1.6], ICE_L, material="glass")
    for side in (-1.0, 1.0):
        b.box([-60.0 + side * 2.2, y + 5.0, 29.4], [0.4, 3.4, 3.6], ICE_L, collide=False, material="glass",
              r=[0.0, 0.0, side * 0.5])
    # the bear, up on its hind legs
    b.box([-42.0, y + 1.0, 30.0], [4.4, 2.0, 4.4], ICE_D, material="glass")
    b.box([-42.0, y + 4.6, 30.0], [3.0, 5.2, 2.4], ICE_L, material="glass", alpha=0.9)
    b.box([-42.0, y + 8.0, 30.3], [2.2, 2.0, 2.0], ICE_L, material="glass")
    b.box([-42.0, y + 7.8, 31.6], [1.0, 0.8, 0.8], ICE_L, material="glass")
    for side in (-1.0, 1.0):
        b.box([-42.0 + side * 1.9, y + 6.6, 30.6], [0.9, 3.0, 0.9], ICE_L, collide=False, material="glass",
              r=[-0.6, 0.0, side * 0.3])
        b.sphere([-42.0 + side * 0.8, y + 9.2, 30.2], [0.7, 0.7, 0.5], ICE_L, collide=False, material="glass")
    for x in (-76.0, -52.0, -30.0):
        for z in (16.0, 44.0):
            b.cyl([x, y + 10.0, z], [2.4, 20.0, 2.4], CRYSTAL, material="glass", alpha=0.85)
            b.cyl([x, y + 0.4, z], [3.2, 0.8, 3.2], ICE_D)
            b.cyl([x, y + 20.4, z], [3.4, 0.8, 3.4], ICE_D)
        b.box([x, y + 21.2, 30.0], [1.4, 0.8, 29.4], ICE_L, material="glass")
        for k in range(15):
            a = k / 14.0 * math.pi
            b.box([x, y + 22.0 + math.sin(a) * 6.0, 30.0 + math.cos(a) * 12.0], [1.0 + k * 0.011, 1.6, 3.0], ICE_L,
                  material="glass")
    for z in (16.0, 44.0):
        b.box([-53.0, y + 22.0, z], [47.4, 0.8, 1.4], ICE_L, material="glass")
    b.rig("icepalace_chandelier", -54.0, y + 18.0, 30.0, r=4.0)
    b.rig("icepalace_chandelier", -71.0, y + 18.0, 30.0, r=2.8, seed=1.0)
    b.rig("icepalace_chandelier", -37.0, y + 18.0, 30.0, r=2.8, seed=2.0)
    b.rig("icepalace_skaters", -54.0, 4.8, 30.0, r=16.0, n=4)
    _icicles(b, rng, -84.0, -24.0, 14.0, y - DECK_T, 16)
    _icicles(b, rng, -84.0, -24.0, 46.0, y - DECK_T, 16)
    # the frozen pond the skaters circle, far below the ballroom
    b.cyl([-54.0, 4.4, 30.0], [44.0, 0.8, 44.0], ICE, collide=False, material="glass")
    b.cyl([-54.0, 3.6, 30.0], [46.0, 0.8, 46.0], SNOW, collide=False)
    c.node(-87.0, y, 30.0)
    c.node(-81.0, y, 30.0)
    c.node(-60.0, y, 22.5)
    c.node(-50.0, y, 30.0)
    c.node(-42.0, y, 37.5)
    c.node(-28.0, y, 30.0)


# ======================================================= the chandeliers
def _great_hall(c: Course, rng: random.Random) -> tuple:
    """CP1's landing, the great hall's chasm and the two chandeliers that
    swing over it (the crystal island between them), and CP2's deck."""
    b = c.b
    y = 42.0
    c.deck(-24.0, -12.0, 22.0, 38.0, y, colour=SNOW, trim=ICE_D, skip=("x0",))
    c.deck(8.0, 16.0, 24.0, 36.0, y, colour=SNOW, trim=ICE_D)
    c.deck(36.0, 50.0, 20.0, 40.0, y, colour=SNOW, trim=ICE_D)
    for x0, x1, z0, z1 in ((-24.0, -12.0, 22.0, 38.0), (8.0, 16.0, 24.0, 36.0), (36.0, 50.0, 20.0, 40.0)):
        _icicles(b, rng, x0, x1, z0, y - DECK_T, int(x1 - x0) // 2)
        _icicles(b, rng, x0, x1, z1, y - DECK_T, int(x1 - x0) // 2)
    for z in (22.6, 37.4):
        _balustrade(b, -23.0, -18.5, z, y)
    for z in (20.6, 39.4):
        _balustrade(b, 37.0, 49.0, z, y)
    _tree(b, 9.5, y, 25.5, s=0.6)
    _tree(b, 14.5, y, 34.5, s=0.6)
    for x, z0, z1 in ((-18.0, 24.0, 36.0), (12.0, 26.0, 34.0), (43.0, 22.0, 38.0)):
        b.box([x, y - DECK_T - 3.0, (z0 + z1) / 2.0], [4.0, 6.0, z1 - z0 - 2.0], ICE_D)
        b.cone([x, y - DECK_T - 10.0, (z0 + z1) / 2.0], [5.0, 8.0, 5.0], ICE_D, r=[math.pi, 0.0, 0.0],
               collide=False, material="glass")
    swing1 = c.swing((-9.5, y, 30.0), (5.5, y, 30.0), length=18.0, period=5.0, look="chandelier", deck=(5.0, 5.0),
                     reach=3.6)
    swing2 = c.swing((18.5, y, 30.0), (33.5, y, 30.0), length=18.0, period=5.4, phase=1.3, look="chandelier",
                     deck=(5.0, 5.0), reach=4.0)
    # the arches the chandeliers hang from, spanning the hall on spires
    for x in (-2.0, 26.0):
        for z in (16.0, 44.0):
            _spire(b, x, y - 14.0, z, 34.0, w=3.2)
        b.box([x, 61.0, 30.0], [2.0, 2.0, 29.0], ICE_L, material="glass")
        for k in range(15):
            a = k / 14.0 * math.pi
            b.box([x, 61.0 + math.sin(a) * 4.0, 30.0 + math.cos(a) * 12.0], [1.4 + k * 0.011, 1.6, 3.0], ICE_L,
                  material="glass")
    c.checkpoint(-18.0, y, 30.0, "the ballroom", yaw=math.pi / 2.0, r=5.0)
    c.power(-22.0, y, 34.5)
    c.node(-13.1, y, 30.0, WALK, carry=swing1)
    c.node(14.5, y, 30.0, WALK, carry=swing2)
    c.node(42.0, y, 30.0)
    c.checkpoint(43.0, y, 30.0, "the great hall", yaw=math.pi / 2.0, r=5.0)
    c.power(47.0, y, 36.9)
    return swing1, swing2


# ============================================================ the slide
def _slide_path() -> list:
    """The luge's line: from the tower top, round and down to the terrace."""
    pts = [(64.0, 62.1, 6.0), (64.0, 62.1, 1.6), (64.0, 61.2, -2.0), (63.4, 60.4, -5.0), (61.0, 59.2, -9.0),
           (56.6, 57.6, -13.2),
           (51.0, 56.0, -15.6), (45.0, 54.4, -16.4), (39.2, 52.8, -17.4), (34.4, 51.2, -20.0), (31.0, 49.6, -24.0),
           (30.0, 48.0, -29.0), (31.4, 46.6, -34.0), (35.0, 45.0, -38.0), (40.0, 43.6, -40.6), (46.0, 42.2, -41.6),
           (52.0, 41.0, -41.6), (56.0, 40.4, -41.0)]
    return pts


def _tower(c: Course, rng: random.Random) -> int:
    """The crystal tower: the stairs up its sides, the top the slide starts
    from, and the luge winding down round it -- an ice chute on crystal
    legs."""
    b = c.b
    flight(b, "x", 50.0, 60.0, 26.0, 34.0, 42.0, 52.0, ICE_L, fill=36.0)
    c.deck(60.0, 68.0, 22.0, 34.0, 52.0, colour=SNOW, trim=ICE_D, skip=("z0", "x0"))
    b.box([64.0, 43.4, 28.0], [8.0, 14.8, 12.0], ICE_D, material="glass", alpha=0.9)
    flight(b, "z", 22.0, 16.0, 60.0, 68.0, 52.0, 62.0, ICE_L, fill=40.0)
    c.deck(58.0, 70.0, 2.0, 16.0, 62.0, colour=SNOW, trim=ICE_D, skip=("z1",))
    b.box([64.0, 45.4, 9.0], [12.0, 30.8, 14.0], ICE_D, material="glass", alpha=0.9)
    for sx in (58.6, 69.4):
        for sz in (2.6, 15.4):
            _spire(b, sx, 62.0, sz, 6.0, w=1.6)
    pts = _slide_path()
    slide = c.zipline(pts[0], pts[-1], speed=30.0, look="ice", path=pts, hang=0.0, zone=3.0)
    # the chute: a trough under the rider's line, on crystal legs
    for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
        dx, dy, dz = xb - xa, yb - ya, zb - za
        flat = math.hypot(dx, dz)
        ln = math.sqrt(flat * flat + dy * dy)
        yaw, pitch = math.atan2(dx, dz), -math.atan2(dy, flat)
        mx, my, mz = (xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0
        cx, cz = math.cos(yaw), -math.sin(yaw)
        b.box([mx, my - 0.35, mz], [3.6, 0.3, ln + 0.4], ICE_L, collide=False, r=[pitch, yaw, 0.0], material="glass",
              alpha=0.9)
        for side in (-1.0, 1.0):
            b.box([mx + cx * side * 2.0, my + 0.4, mz + cz * side * 2.0], [0.3, 1.6, ln + 0.4], CRYSTAL,
                  collide=False, r=[pitch, yaw, 0.0], material="glass", alpha=0.75)
    for k, (x, y, z) in enumerate(pts[2:-1]):
        if k % 3 == 0:
            b.box([x, (y - 0.6 + 20.0) / 2.0, z], [0.8, y - 0.6 - 20.0, 0.8], CRYSTAL, material="glass", alpha=0.85)
    c.node(46.8, 42.0, 30.0)
    c.node(63.0, 52.0, 29.0)
    c.node(64.0, 52.0, 24.8)
    c.node(64.0, 62.0, 12.0)
    c.node(64.0, 62.0, 6.4, WALK, zip=slide)
    return slide


# ========================================================== the terrace
def _terrace(c: Course, rng: random.Random) -> None:
    """The aurora terrace: a walk of black ice along the palace's edge, no
    rail on it, stepping down once; CP3 at its end."""
    b = c.b
    c.deck(54.0, 76.0, -46.0, -36.0, 40.0, colour=BLACK_ICE, trim=ICE_D, studs=False, material="glass",
           skip=("x1",))
    c.ice(54.0, 76.0, -46.0, -36.0, 40.0)
    flight(b, "x", 76.0, 80.0, -46.0, -36.0, 40.0, 38.0, ICE_L, fill=30.0)
    c.deck(80.0, 100.0, -46.0, -36.0, 38.0, colour=BLACK_ICE, trim=ICE_D, studs=False, material="glass",
           skip=("x0", "x1"))
    c.ice(80.0, 100.0, -46.0, -36.0, 38.0)
    c.deck(100.0, 110.0, -47.0, -33.0, 38.0, colour=SNOW, trim=ICE_D, skip=("x0",))
    for x0, x1, y in ((54.0, 76.0, 40.0), (80.0, 110.0, 38.0)):
        b.box([(x0 + x1) / 2.0, y - DECK_T - 2.0, -41.0], [x1 - x0, 4.0, 6.0], ICE_D)
        _icicles(b, rng, x0, x1, -46.0, y - DECK_T, int((x1 - x0) / 2.0))
    for x in (60.0, 72.0, 86.0, 96.0):
        b.box([x, 36.0, -48.0], [1.6, 8.0, 1.6], ICE_D)
        _spire(b, x, 40.0 if x < 76.0 else 38.0, -48.6, 4.0, w=1.4)
    c.node(58.0, 40.0, -41.0)
    c.node(74.0, 40.0, -41.0)
    c.node(90.0, 38.0, -41.0)
    c.node(102.0, 38.0, -40.0)
    c.checkpoint(105.0, 38.0, -40.0, "the aurora terrace", yaw=math.pi / 2.0, r=5.0)
    c.power(95.0, 38.0, -38.0)


# ============================================================= the throne
def _throne(c: Course, rng: random.Random) -> None:
    """The crystals up to the throne, and the throne room: the ice queen's
    great chair of crystal, her crown of spires, the aurora over it."""
    b = c.b
    steps = ((112.0, 41.0, -34.0), (116.0, 44.0, -27.0), (117.0, 47.0, -19.0), (114.0, 50.0, -12.0),
             (108.0, 53.0, -7.0))
    c.node(106.5, 38.0, -39.0, JUMP)
    for x, y, z in steps:
        _crystal(b, x, y, z, s=0.9)
        c.node(x, y, z, JUMP)
    y = 56.0
    c.deck(88.0, 104.0, -14.0, 6.0, y, colour=FROST, trim=SILVER)
    b.box([96.0, y - DECK_T - 4.0, -4.0], [10.0, 8.0, 14.0], ICE_D, material="glass", alpha=0.9)
    b.cone([96.0, y - DECK_T - 16.0, -4.0], [12.0, 16.0, 12.0], ICE_D, r=[math.pi, 0.0, 0.0], collide=False,
           material="glass", alpha=0.85)
    # the throne: its seat, its back of spires, its arms
    b.box([92.0, y + 1.0, -4.0], [5.0, 2.0, 6.0], DEEP)
    b.box([92.0, y + 2.3, -4.0], [4.6, 0.6, 5.6], ICE_L, collide=False)
    b.box([89.8, y + 6.0, -4.0], [1.2, 10.0, 7.0], CRYSTAL, material="glass")
    for k, h in enumerate((14.0, 18.0, 22.0, 18.0, 14.0)):
        _spire(b, 89.6, y, -8.0 + k * 2.0, h, w=1.0, glow=(k == 2))
    for side in (-1.0, 1.0):
        b.box([92.0, y + 3.0, -4.0 + side * 3.2], [4.0, 1.0, 0.8], CRYSTAL, material="glass")
    b.rig("icepalace_queen", 92.4, y + 2.6, -4.0, yaw=math.pi / 2.0)
    for x, z in ((90.0, -13.0), (102.0, -13.0), (90.0, 5.0), (102.0, 5.0)):
        _spire(b, x, y, z, 8.0, w=1.6)
    b.rig("icepalace_snowglobe", 101.0, y, 2.0, r=1.6)
    c.node(100.0, y, -6.0)
    c.checkpoint(98.0, y, -4.0, "the throne", r=6.0, finish=True, yaw=math.pi / 2.0)
    c.node(97.5, y, -3.5)


# ================================================================ the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """Night over the ice: the aurora's curtains, the stars, snow falling,
    shooting stars, frost fairies, wolves on the far ice howling, a
    fountain frozen in mid-spray."""
    b.rig("ss_cloudsea", 0.0, -20.0, 0.0, w=940.0, d=880.0, n=110, wind=[0.8, 0.3], colour="#c8e0f4",
          shade="#5a7a9a", size=1.4)
    b.rig("ss_cloudsea", 0.0, -46.0, 0.0, w=940.0, d=880.0, n=50, wind=[0.5, 0.2], colour="#8ab0d0",
          shade="#2a4a6a", size=1.7)
    b.rig("icepalace_stars", 0.0, 260.0, 0.0, n=120, r=520.0)
    b.rig("icepalace_aurora", -60.0, 150.0, -200.0, w=520.0, n=5)
    b.rig("icepalace_aurora", 120.0, 170.0, 160.0, w=420.0, n=4, seed=3.0)
    b.rig("icepalace_snow", -40.0, 40.0, 0.0, w=300.0, d=220.0, n=140)
    b.rig("icepalace_comet", 0.0, 220.0, 0.0, r=400.0)
    b.rig("icepalace_fairies", -54.0, 52.0, 30.0, r=22.0, n=10)
    b.rig("icepalace_fairies", 98.0, 64.0, -4.0, r=14.0, n=8, seed=2.0)
    b.rig("icepalace_fairies", -104.0, 40.0, 34.0, r=14.0, n=6, seed=4.0)
    b.rig("icepalace_wolf", -170.0, 12.0, -60.0, yaw=0.6)
    b.rig("icepalace_wolf", 150.0, 10.0, 80.0, yaw=-2.4, seed=1.0)
    for x, y, z in ((-170.0, 0.0, -60.0), (150.0, -2.0, 80.0)):
        b.cyl([x, y + 6.0, z], [28.0, 12.0, 22.0], SNOW)
        b.cone([x, y - 6.0, z], [26.0, 12.0, 20.0], ICE_D, r=[math.pi, 0.0, 0.0], collide=False)
    b.rig("icepalace_fountain", 20.0, 10.0, 70.0, r=6.0)
    b.cyl([20.0, 6.0, 70.0], [20.0, 8.0, 20.0], ICE_D, material="glass")
    b.cone([20.0, -6.0, 70.0], [18.0, 16.0, 18.0], ICE_D, r=[math.pi, 0.0, 0.0], collide=False, material="glass")
    # distant spires of the palace's outer wall on their floes of ice
    for k in range(10):
        a = k / 10.0 * math.tau + 0.2
        d = rng.uniform(300.0, 420.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        h = rng.uniform(40.0, 90.0)
        b.cyl([x, h / 2.0 - 10.0, z], [10.0, h, 10.0], CRYSTAL, collide=False, material="glass", alpha=0.8)
        b.cone([x, h + 4.0 - 10.0, z], [11.0, 28.0, 11.0], ICE_L, collide=False, material="glass")
        b.cyl([x, -12.0, z], [26.0, 4.0, 26.0], SNOW, collide=False)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(4242)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    _keep(b, rng)
    c = Course(b, THEME)
    y0 = 30.0
    c.start(-150.0, y0, 30.0, math.pi / 2.0, width=26.0, depth=18.0)
    c.node(-137.0, y0, 30.0)
    _gate(c, rng)
    c.node(-121.0, y0, 30.0, JUMP)
    _waterfall(c, rng)
    _ballroom(c, rng)
    _great_hall(c, rng)
    _tower(c, rng)
    _terrace(c, rng)
    _throne(c, rng)
    b.camera(-170.0, 48.0, 4.0, -110.0, 34.0, 30.0)
    b.camera(-96.0, 66.0, 2.0, -54.0, 42.0, 30.0)
    b.camera(-20.0, 64.0, 2.0, 14.0, 46.0, 30.0)
    b.camera(30.0, 76.0, -60.0, 56.0, 52.0, -10.0)
    b.camera(126.0, 70.0, -60.0, 98.0, 54.0, -10.0)
    for name, x, z in (("the bridge", -130.0, 30.0), ("the frozen waterfall", -104.0, 32.0),
                       ("the ballroom", -54.0, 30.0), ("the great hall", 12.0, 30.0), ("the tower", 64.0, 16.0),
                       ("the ice slide", 40.0, -20.0), ("the aurora terrace", 80.0, -41.0),
                       ("the throne", 96.0, -4.0)):
        b.landmark(x, z, name)
    c.done(fall_y=8.0, twist="deep_freeze", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=200.0, accent="#5ad8ff")
