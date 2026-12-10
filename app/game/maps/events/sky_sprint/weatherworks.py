"""The Weatherworks: the factory in the clouds where the weather is made --
rain brewed in tanks, frost blown in the cold room, rainbows painted down a
chute from the top of the weather tower, the sun polished every morning.

The course leaves the dispatch deck over cloud puffs, rides a **cloud lift**
up to the rain hall (a carrier), wades the **rain tank** between its
fillings (a tide), skates the **frost room** -- an ice floor round the
drains -- climbs the weather tower, slides down the **rainbow** (a slide)
and climbs the sun's rays to the finish on the sun machine.

The twist: **THE STORM** -- hail comes bouncing across the decks (jump it),
the tank fills faster and the lightning flies.

    start (-150,22,0) -> the cloud puffs -> the cloud lift -> the rain tank (tide) -> CP1 (-22,46,0)
    the frost room (ice) -> the weather tower (a hailstone across its foot) -> CP2 the tower top (21,70,0)
    the rainbow (slide) -> the sun's rays -> FINISH the sun machine (113,62,8)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, flight
from .common import DECK_T, JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#3a9ae8", "horizon": "#f0f8ff", "sun": [0.3, 0.9, 0.2], "clouds": 0.9, "tint": "#fffcf4"}
AMBIENT = "#d0dcec"
GROUND = "#8ab8e8"
FOG = 840.0

CLOUD = "#f4f8ff"
CLOUD_D = "#d8e4f4"
BRASS = "#c8a040"
BRASS_D = "#9a7a2a"
COPPER = "#c87a3a"
STEEL = "#8a9aa8"
STEEL_D = "#5a6a78"
PAINT = "#e8f0fa"
ICE = "#bfe8f8"
SUN = "#ffc830"
RAINBOW = ("#e8302a", "#ff8a1a", "#ffd23a", "#4ab04a", "#2a8ae8", "#4a3ab8", "#a83ad8")

THEME = {
    "deck": PAINT, "trim": BRASS, "trim_m": "metal", "under": CLOUD_D, "post": STEEL_D,
    "stone_a": CLOUD, "stone_b": CLOUD_D, "rail": BRASS, "arch": "#2a8ae8",
    "finish": SUN, "glow": "#fff4c8", "pad": "#2a8ae8", "boost": SUN,
    "belt": STEEL, "roller": ICE, "hub": BRASS, "start": "#dfe8f4",
    "gate": "#2a8ae8", "look": "cloud", "ring": BRASS, "grate": STEEL_D,
}


# ================================================================ helpers
def _puff(b: ArenaArea, x: float, top: float, z: float, sx: float, sz: float, rng: random.Random) -> None:
    """A cloud puff to stand on: a solid slab, cloud billowing round it."""
    b.box([x, top - 0.6, z], [sx, 1.2, sz], CLOUD, studs=True)
    for k in range(6):
        a = k / 6.0 * math.tau + rng.uniform(-0.2, 0.2)
        r = max(sx, sz) * 0.42
        b.sphere([x + math.cos(a) * r * sx / max(sx, sz), top - 2.2, z + math.sin(a) * r * sz / max(sx, sz)],
                 [sx * 0.55, 3.0, sz * 0.55], CLOUD if k % 2 else CLOUD_D, collide=False)


def _pipe(b: ArenaArea, a, c, d: float = 1.0, col: str = COPPER) -> None:
    """A straight pipe between two points along an axis (scenery)."""
    (xa, ya, za), (xc, yc, zc) = a, c
    if abs(xa - xc) > 1e-6:
        b.cyl([(xa + xc) / 2.0, ya, za], [d, abs(xc - xa), d], col, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    elif abs(za - zc) > 1e-6:
        b.cyl([xa, ya, (za + zc) / 2.0], [d, abs(zc - za), d], col, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    else:
        b.cyl([xa, (ya + yc) / 2.0, za], [d, abs(yc - ya), d], col, collide=False)


# ======================================================== the dispatch deck
def _dispatch(c: Course, rng: random.Random) -> None:
    """The start: the dispatch deck where the day's weather is sent out, its
    office behind it, weather balloons going up, the forecast board."""
    b = c.b
    y = 22.0
    b.box([-150.0, y - DECK_T - 4.0, 0.0], [16.0, 8.0, 24.0], STEEL_D, collide=False)
    b.cone([-150.0, y - DECK_T - 13.0, 0.0], [14.0, 10.0, 20.0], STEEL_D, r=[math.pi, 0.0, 0.0], collide=False)
    # the forecast office behind the start
    b.box([-167.0, y + 6.0, 0.0], [15.4, 12.0, 22.0], PAINT)
    b.box([-167.0, y + 12.5, 0.0], [16.4, 1.0, 23.0], BRASS, material="metal")
    b.box([-167.0, y + 15.0, 0.0], [10.0, 4.0, 14.0], "#2a8ae8")
    for zz in (-6.0, 0.0, 6.0):
        b.box([-159.25, y + 7.0, zz], [0.1, 3.6, 3.4], "#8ad0f8", collide=False)
    b.rig("weatherworks_vane", -167.0, y + 17.0, 0.0, seed=1.0)
    # the forecast board: sun, cloud, rain, snow, lightning
    b.box([-159.3, y + 11.0, -9.0], [0.2, 4.0, 3.6], "#1a2a3a", collide=False)
    b.rig("weatherworks_gauge", -159.1, y + 11.0, -9.0, yaw=math.pi / 2.0, style="board", seed=1.0)
    b.rig("weatherworks_gauge", -159.1, y + 11.0, 9.0, yaw=math.pi / 2.0, style="barometer", seed=2.0)
    b.box([-159.3, y + 11.0, 9.0], [0.2, 4.0, 3.6], BRASS_D, collide=False)
    b.rig("weatherworks_balloon", -172.0, y + 20.0, -16.0, seed=1.0)
    b.rig("weatherworks_balloon", -150.0, y + 30.0, 22.0, seed=2.0)
    b.rig("weatherworks_windsock", -143.0, y, -12.0, seed=1.0)
    b.box([-143.0, y + 3.0, -12.0], [0.4, 6.0, 0.4], STEEL)
    b.rig("weatherworks_clerk", -156.0, y, -10.0, yaw=math.pi / 2.0)


# ============================================================ the cloud lift
def _puffs_and_lift(c: Course, rng: random.Random) -> int:
    b = c.b
    c.node(-144.5, 22.0, 0.0, JUMP)
    for x, top, z, sx, sz in ((-134.0, 23.5, 0.0, 9.0, 11.0), (-123.0, 26.0, 3.0, 7.0, 7.0),
                              (-112.5, 28.5, -2.0, 7.0, 7.0)):
        _puff(b, x, top, z, sx, sz, rng)
        c.node(x, top, z, JUMP)
    # the lift deck, its winding gear, the cloud lift up to the rain hall
    y = 30.0
    c.deck(-104.0, -87.5, -8.0, 8.0, y, colour=PAINT, trim=BRASS)
    b.box([-96.0, y - DECK_T - 3.0, 0.0], [12.0, 6.0, 12.0], STEEL_D, collide=False)
    for sz in (-7.0, 7.0):
        b.box([-102.5, y + 3.0, sz], [1.2, 6.0, 1.2], BRASS, material="metal")
        b.cyl([-102.5, y + 6.4, sz], [2.4, 0.8, 2.4], COPPER, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    b.rig("weatherworks_fan", -103.0, y + 6.0, 0.0, yaw=math.pi / 2.0, r=3.0, seed=1.0)
    lift = c.shuttle((-84.0, y, 0.0), (-70.0, 46.0, 0.0), period=8.0, dwell=0.22, via=(-80.0, 52.0, 0.0),
                     look="cloud", deck=(6.0, 6.0), reach=5.6, board_dir=(1.0, 0.0), land_dir=(1.0, 0.0))
    c.node(-100.0, y, 0.0)
    c.node(-89.6, y, 0.0, WALK, carry=lift)
    return lift


# ============================================================= the rain hall
def _rain_hall(c: Course, rng: random.Random) -> dict:
    """The rain hall: the tank where the rain is brewed, its stairs down and
    up, rain clouds over it raining into it, gauges and pipes all round."""
    b = c.b
    y, low = 46.0, 36.0
    c.deck(-66.0, -56.0, -8.0, 8.0, y, colour=PAINT, trim=BRASS, skip=("x1",))
    b.box([-61.0, y - DECK_T - 3.0, 0.0], [8.0, 6.0, 14.0], STEEL_D, collide=False)
    flight(b, "x", -56.0, -50.0, -8.0, 8.0, y, low, STEEL, fill=32.0)
    c.deck(-50.0, -36.0, -8.0, 8.0, low, colour="#5a8ac8", trim=STEEL_D, under=False,
           skip=("x0", "x1", "z0", "z1"))
    b.box([-43.0, low - DECK_T - 2.0, 0.0], [14.0, 4.0, 16.0], STEEL_D)
    flight(b, "x", -36.0, -30.0, -8.0, 8.0, low, y, STEEL, fill=32.0)
    # the tank's glass sides, brass bands round them
    for side in (-1.0, 1.0):
        b.box([-43.0, 40.0, side * 9.0], [26.0, 12.0, 2.0], "#bfe0f4", material="glass", alpha=0.55)
        b.box([-43.0, 46.3, side * 9.0], [26.4, 0.6, 2.4], BRASS, material="metal")
        b.box([-43.0, 34.9, side * 9.0], [26.4, 0.6, 2.4], BRASS, material="metal")
    tide = c.tide(-56.0, -30.0, -8.0, 8.0, 35.5, 44.0, period=10.0, look="rain")
    for k in range(5):
        b.rig("weatherworks_raincloud", -52.0 + k * 5.5, 58.0 + (k % 2) * 2.0, -2.0 + (k % 3) * 2.0, seed=float(k))
    # the exit deck and CP1, gauges on posts, steam from the pipes
    c.deck(-30.0, -16.0, -8.0, 8.0, y, colour=PAINT, trim=BRASS, skip=("x0", "x1"))
    b.box([-23.0, y - DECK_T - 3.0, 0.0], [12.0, 6.0, 14.0], STEEL_D, collide=False)
    for k, (gx, gz) in enumerate(((-63.0, -7.4), (-63.0, 7.4), (-19.0, -7.4))):
        b.box([gx, y + 2.0, gz], [0.6, 4.0, 0.6], STEEL)
        b.rig("weatherworks_gauge", gx, y + 4.6, gz, yaw=0.0 if gz < 0 else math.pi, style="dial", seed=float(k + 3))
    for k in range(4):
        px = -54.0 + k * 7.0
        _pipe(b, (px, 50.0, -10.6), (px, 34.0, -10.6), 1.2, COPPER)
        b.rig("weatherworks_steam", px, 50.4, -10.6, seed=float(k))
    _pipe(b, (-56.0, 50.6, -10.6), (-30.0, 50.6, -10.6), 1.0, COPPER)
    hail = c.roller(-26.0, y, -8.6, -26.0, y, 8.6, r=1.4, period=3.4, travel=1.3, look="hail", twist=True)
    return {"tide": tide, "hail": hail}


# ============================================================ the frost room
def _frost(c: Course, rng: random.Random) -> None:
    """The frost room: an ice floor round two drains, frost blown in from
    the snow makers, snowmen about the floor."""
    b = c.b
    y = 46.0
    holes = ((-6.0, 0.0, -10.0, -2.0), (6.0, 12.0, 2.0, 10.0))
    xs = (-16.0, -6.0, 0.0, 6.0, 12.0, 20.0)
    zs = (-10.0, -2.0, 2.0, 10.0)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            x0, x1, z0, z1 = xs[i], xs[i + 1], zs[j], zs[j + 1]
            if any(x0 >= h[0] and x1 <= h[1] and z0 >= h[2] and z1 <= h[3] for h in holes):
                continue
            b.box([(x0 + x1) / 2.0, y - DECK_T / 2.0, (z0 + z1) / 2.0], [x1 - x0, DECK_T, z1 - z0], ICE, studs=True,
                  material="glass")
    c.ice(-16.0, 20.0, -10.0, 10.0, y)
    # its walls: frosted glass, the snow makers in the corners
    for side in (-1.0, 1.0):
        b.box([2.0, y + 5.0, side * 11.0], [36.0, 10.0, 2.0], "#dff2fc", material="glass", alpha=0.6)
        b.box([2.0, y + 10.3, side * 11.0], [36.4, 0.6, 2.4], BRASS, material="metal")
        b.rig("weatherworks_snowmaker", -12.0 if side < 0 else 16.0, y + 7.0, side * 9.6,
              yaw=0.0 if side < 0 else math.pi, seed=side)
    b.rig("weatherworks_snowflakes", 2.0, y + 9.0, 0.0, r=14.0, n=30)
    b.rig("weatherworks_snowman", -10.0, y, -7.0, yaw=0.6, seed=1.0)
    b.rig("weatherworks_snowman", 15.0, y, -7.5, yaw=-0.4, seed=2.0)
    b.rig("weatherworks_snowman", -4.0, y, 7.5, yaw=2.6, seed=3.0)
    c.node(-14.0, y, 0.0)
    c.node(-3.0, y, 0.0)
    c.node(3.0, y, -1.5)
    c.node(9.0, y, -4.0)


# =========================================================== the weather tower
def _tower(c: Course, rng: random.Random) -> int:
    """The weather tower: stairs up its side, the instruments on its top,
    a hailstone bowled across it now and then, the rainbow chute off it."""
    b = c.b
    y = 46.0
    c.deck(20.0, 28.0, -8.0, 8.0, y, colour=PAINT, trim=BRASS, skip=("x0", "x1"))
    flight(b, "x", 28.0, 36.0, -8.0, 0.0, y, 58.0, STEEL, fill=40.0)
    c.deck(36.0, 44.0, -8.0, 8.0, 58.0, colour=PAINT, trim=BRASS, skip=("x0",))
    b.box([40.0, 49.8, 0.0], [8.0, 11.6, 16.0], STEEL_D)
    flight(b, "x", 36.0, 28.0, 0.0, 8.0, 58.0, 70.0, STEEL, fill=52.0)
    top = 70.0
    c.deck(14.0, 28.0, -8.0, 8.0, top, colour=PAINT, trim=BRASS, skip=("x1",))
    b.box([21.0, 61.8, 0.0], [14.0, 11.6, 16.0], STEEL_D)
    # the instruments on the top: an anemometer, a rain gauge, the vane
    b.box([16.0, top + 3.0, -6.5], [0.6, 6.0, 0.6], BRASS, material="metal")
    b.rig("weatherworks_vane", 16.0, top + 6.0, -6.5, seed=2.0, cups=1)
    b.cyl([16.0, top + 1.5, 6.5], [1.6, 3.0, 1.6], "#bfe0f4", material="glass", alpha=0.7)
    b.rig("weatherworks_bottles", 18.5, top, 7.0, seed=1.0)
    hail = c.roller(21.5, y, -8.6, 21.5, y, 8.6, r=1.4, period=5.0, travel=1.3, look="hail")
    # the rainbow chute: from the tower's top round and down to the sun deck
    pts = [(28.4, top, 0.0), (33.0, top, 0.0), (40.0, 68.6, -4.0), (48.0, 66.4, -9.0), (57.0, 64.0, -11.0),
           (66.0, 61.6, -9.0), (74.0, 59.2, -4.0), (80.0, 57.0, 2.0), (84.0, 55.2, 6.0), (87.5, 53.0, 8.0)]
    slide = c.zipline(pts[0], pts[-1], speed=30.0, look="rainbow", path=pts, hang=0.0, zone=3.0)
    for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
        dx, dy, dz = xb - xa, yb - ya, zb - za
        flat = math.hypot(dx, dz)
        ln = math.sqrt(flat * flat + dy * dy)
        yaw, pitch = math.atan2(dx, dz), -math.atan2(dy, flat)
        mx, my, mz = (xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0
        cx, cz = math.cos(yaw), -math.sin(yaw)
        for k, col in enumerate(RAINBOW):
            off = (k - 3) * 0.55
            b.box([mx + cx * off, my - 0.4 - abs(k - 3) * 0.06, mz + cz * off], [0.56, 0.3, ln + 0.3], col,
                  collide=False, r=[pitch, yaw, 0.0])
        for side in (-1.0, 1.0):
            b.box([mx + cx * side * 2.05, my - 0.1, mz + cz * side * 2.05], [0.3, 1.2, ln + 0.3], "#ffffff",
                  collide=False, r=[pitch, yaw, 0.0], alpha=0.7)
    for k, (x, py, z) in enumerate(pts[3:-1]):
        if k % 2 == 0:
            b.box([x, (py - 0.8 + 36.0) / 2.0, z], [0.8, py - 0.8 - 36.0, 0.8], BRASS, material="metal")
            b.sphere([x, 36.0, z], [5.0, 3.0, 5.0], CLOUD, collide=False)
    b.rig("weatherworks_rainbow", 58.0, 62.0, -10.0)
    c.node(17.0, y, 0.0, WALK, haz=hail)
    c.node(25.0, y, -4.0)
    c.node(40.0, 58.0, -4.0)
    c.node(40.0, 58.0, 4.0)
    c.node(25.5, top, 4.0)
    return {"slide": slide, "hail": hail}


# ============================================================ the sun machine
def _sun(c: Course, rng: random.Random) -> None:
    """The sun deck at the foot of the rainbow, the sun's rays for steps and
    the sun machine itself, polished and turning, the finish on its crown."""
    b = c.b
    y = 52.0
    c.deck(84.0, 98.0, 0.0, 16.0, y, colour="#fff4d8", trim=BRASS)
    b.box([91.0, y - DECK_T - 4.0, 8.0], [12.0, 8.0, 14.0], STEEL_D, collide=False)
    # three rays for steps
    for k, (x0, x1, top) in enumerate(((91.0, 96.8, 54.5), (96.8, 102.6, 57.0), (102.6, 108.4, 59.5))):
        base = y if x1 <= 98.0 else 46.0
        b.box([(x0 + x1) / 2.0, (base + top) / 2.0, 8.0], [x1 - x0, top - base, 7.0], "#ffb020" if k % 2 else SUN,
              studs=True)
    c.deck(108.4, 122.0, 1.0, 15.0, 62.0, colour="#fff0b0", trim=BRASS, skip=("x0",))
    b.box([115.2, 55.8, 8.0], [12.0, 7.6, 12.0], BRASS_D, collide=False)
    b.rig("weatherworks_sun", 128.0, 64.0, 8.0, yaw=-math.pi / 2.0)
    for side in (-1.0, 1.0):
        b.box([115.6, 65.0, 8.0 + side * 6.7], [12.0, 6.0, 0.6], BRASS, material="metal")
    b.box([121.7, 65.0, 8.0], [0.6, 6.0, 12.8], BRASS, material="metal")
    b.box([121.35, 65.0, 8.0], [0.1, 4.8, 11.0], "#fff0b0", collide=False)


def _gear(b: ArenaArea, x: float, y: float, z: float, r: float, teeth: int, axis: str, col: str = BRASS) -> None:
    """A gear wheel on a wall (scenery): its disc, its hub, its teeth."""
    rot = [math.pi / 2.0, 0.0, 0.0] if axis == "z" else [0.0, 0.0, math.pi / 2.0]
    b.cyl([x, y, z], [r * 2.0, 0.6, r * 2.0], col, collide=False, r=rot, material="metal")
    b.cyl([x, y, z], [r * 0.6, 0.9, r * 0.6], BRASS_D, collide=False, r=rot, material="metal")
    for k in range(teeth):
        a = k * math.tau / teeth
        if axis == "z":
            b.box([x + math.cos(a) * r, y + math.sin(a) * r, z], [0.9, 0.9, 0.5], col, collide=False,
                  r=[0.0, 0.0, a], material="metal")
        else:
            b.box([x, y + math.sin(a) * r, z + math.cos(a) * r], [0.5, 0.9, 0.9], col, collide=False,
                  r=[a, 0.0, 0.0], material="metal")


def _factory(b: ArenaArea, rng: random.Random) -> None:
    """The works around the course: the cloud works behind the lift, the
    rain hall's iron frame, the paint vats under the rainbow, the
    thermometer tower, fans and gears."""
    # the cloud works: a long hall, its saw-tooth roof, chimneys making cloud
    x0, x1, z0, z1, y0 = -128.0, -60.0, 22.0, 44.0, 14.0
    b.box([(x0 + x1) / 2.0, y0 + 9.0, (z0 + z1) / 2.0], [x1 - x0, 18.0, z1 - z0], PAINT)
    for k in range(8):
        xs = x0 + 4.25 + k * 8.5
        b.box([xs, y0 + 20.5, (z0 + z1) / 2.0], [8.5, 5.0, z1 - z0], "#2a8ae8" if k % 2 else "#3a9af0",
              collide=False)
        b.box([xs - 4.0, y0 + 20.5, z0 - 0.06], [0.5, 5.0, 0.1], BRASS, collide=False)
    for k in range(10):
        wx = x0 + 4.0 + k * 6.6
        b.box([wx, y0 + 10.0, z0 - 0.05], [3.6, 5.0, 0.1], "#8ad0f8", collide=False)
        b.box([wx, y0 + 12.8, z0 - 0.08], [4.2, 0.6, 0.1], BRASS, collide=False)
        b.box([wx, y0 + 7.2, z0 - 0.08], [4.2, 0.6, 0.1], BRASS, collide=False)
    for k, cx in enumerate((-120.0, -100.0, -80.0)):
        b.cyl([cx, y0 + 30.0, 38.0], [4.0, 24.0, 4.0], STEEL_D)
        b.cyl([cx, y0 + 42.4, 38.0], [5.0, 0.8, 5.0], BRASS, material="metal")
        b.rig("weatherworks_steam", cx, y0 + 43.0, 38.0, seed=float(k + 10), big=1)
    for k, cx in enumerate((-114.0, -92.0, -70.0)):
        b.cyl([cx, y0 + 4.0, 50.0], [8.0, 8.0, 8.0], COPPER)
        for j in range(3):
            b.cyl([cx, y0 + 1.5 + j * 2.5, 50.0], [8.3, 0.5, 8.3], BRASS, collide=False, material="metal")
        b.sphere([cx, y0 + 8.0, 50.0], [8.0, 3.0, 8.0], COPPER, collide=False)
        _pipe(b, (cx, y0 + 6.0, 46.0), (cx, y0 + 6.0, 44.0), 1.2, COPPER)
    _gear(b, -112.0, y0 + 9.0, z0 - 0.4, 3.4, 10, "z")
    _gear(b, -106.4, y0 + 12.6, z0 - 0.4, 2.2, 8, "z", COPPER)
    _gear(b, -76.0, y0 + 9.0, z0 - 0.4, 3.0, 9, "z")
    # the rain hall's iron frame and its roof of glass
    for xx in (-57.0, -43.0, -29.0):
        for zz in (-12.0, 12.0):
            b.box([xx, 50.0, zz], [1.0, 28.0, 1.0], STEEL_D)
        b.box([xx, 64.5, 0.0], [1.0, 1.0, 25.0], STEEL_D, collide=False)
    for zz in (-12.0, 12.0):
        b.box([-43.0, 64.62, zz], [29.0, 0.76, 0.8], STEEL_D, collide=False)
    b.box([-43.0, 65.2, 0.0], [28.0, 0.3, 24.0], "#d8f0fc", collide=False, material="glass", alpha=0.35)
    # the paint vats under the rainbow: seven colours, a paddle in each
    for k, col in enumerate(RAINBOW):
        vx, vz = 44.0 + k * 6.0, -30.0 - (k % 2) * 3.0
        b.cyl([vx, 30.0, vz], [5.0, 6.0, 5.0], STEEL)
        b.cyl([vx, 33.05, vz], [4.4, 0.1, 4.4], col, collide=False)
        b.add("torus", [vx, 33.2, vz], [5.3, 0.5, 5.3], BRASS, collide=False, material="metal")
        b.rig("weatherworks_paddle", vx, 33.0, vz, col=col, seed=float(k))
    b.box([62.0, 26.5, -31.5], [48.0, 1.0, 12.0], STEEL_D)
    b.cone([62.0, 21.0, -31.5], [30.0, 10.0, 8.0], STEEL_D, r=[math.pi, 0.0, 0.0], collide=False)
    # the thermometer tower by the sun deck
    b.cyl([76.0, 46.0, 24.0], [3.0, 40.0, 3.0], "#f4f8ff", material="glass", alpha=0.8)
    b.cyl([76.0, 40.0, 24.0], [1.2, 28.0, 1.2], "#e8302a", collide=False, material="neon")
    b.sphere([76.0, 25.5, 24.0], [4.4, 4.4, 4.4], "#e8302a", material="glass")
    for k in range(9):
        b.box([77.6, 30.0 + k * 4.0, 24.0], [0.2, 0.2, 1.6], INK if False else "#1a1a1e", collide=False)
    b.cyl([76.0, 66.4, 24.0], [3.6, 0.8, 3.6], BRASS, material="metal")
    b.rig("weatherworks_vane", 76.0, 67.0, 24.0, seed=3.0)
    # pylons with the wind department's fans
    for k, (fx, fz) in enumerate(((-30.0, 30.0), (8.0, -30.0), (100.0, -26.0))):
        b.box([fx, 30.0, fz], [1.6, 40.0, 1.6], STEEL_D)
        b.rig("weatherworks_fan", fx, 52.0, fz, yaw=0.0 if fz < 0 else math.pi, r=5.0, seed=float(k + 5))
    b.rig("weatherworks_bottles", -24.0, 46.0, 7.2, seed=2.0)
    # the cloud store: bales of cloud stacked in brass cages on a floating dock
    b.box([-60.0, 12.0, -40.0], [36.0, 2.0, 16.0], STEEL_D)
    b.cone([-60.0, 5.0, -40.0], [24.0, 12.0, 10.0], STEEL_D, r=[math.pi, 0.0, 0.0], collide=False)
    for k in range(4):
        cx = -73.5 + k * 9.0
        for sx in (-3.6, 3.6):
            for sz in (-5.6, 5.6):
                b.box([cx + sx, 18.0, -40.0 + sz], [0.4, 10.0, 0.4], BRASS, material="metal")
        b.box([cx, 23.2, -40.0], [7.6, 0.4, 11.6], BRASS, collide=False, material="metal")
        for j in range(3):
            b.sphere([cx + (j - 1) * 2.2, 15.6 + (j % 2) * 3.0, -40.0 + (j - 1) * 1.6], [4.4, 3.6, 4.4],
                     CLOUD if (k + j) % 2 else CLOUD_D)
    # crates of weather on the dispatch deck's dock below the start
    b.box([-150.0, 10.0, -26.0], [24.0, 2.0, 12.0], STEEL_D)
    labels = ("#ffc830", "#2a8ae8", "#bfe8f8", "#8a8a98", "#a83ad8")
    for k in range(10):
        cx, cz = -158.0 + (k % 5) * 4.0, -29.0 + (k // 5) * 6.0
        h = 2.6 + (k % 3) * 0.4
        b.box([cx, 11.0 + h / 2.0, cz], [3.2, h, 3.2], "#c8a070")
        b.box([cx, 11.0 + h / 2.0, cz - 1.62], [2.0, 1.2, 0.06], labels[k % 5], collide=False)
    # the frost room's glass roof, icicles under its beams, jars of snow
    for xx in (-14.0, -2.0, 10.0):
        b.box([xx, 57.0, 0.0], [0.8, 0.8, 23.0], BRASS, collide=False, material="metal")
        for k in range(6):
            b.cone([xx + (k % 2) * 0.3, 55.6 - (k % 3) * 0.4, -9.0 + k * 3.6], [0.6, 2.0 + (k % 3) * 0.6, 0.6], "#dff4fc",
                   collide=False, r=[math.pi, 0.0, 0.0], material="glass")
    for zz in (-11.0, 11.0):
        b.box([2.0, 57.0, zz], [36.4, 0.8, 0.8], BRASS, collide=False, material="metal")
        for k in range(5):
            b.box([-12.0 + k * 7.0, 51.5, zz * 1.09], [0.4, 10.2, 0.4], BRASS, collide=False, material="metal")
    b.box([2.0, 57.5, 0.0], [36.0, 0.2, 22.0], "#e8f8ff", collide=False, material="glass", alpha=0.3)
    # the rain hall's controls: a panel of levers and dials, barrels of rain
    b.box([-63.5, 47.6, -5.5], [3.0, 3.2, 2.0], STEEL_D)
    for k in range(3):
        b.box([-62.95, 48.4, -6.2 + k * 0.7], [0.1, 0.5, 0.4], ("#e8302a", "#4ab04a", "#ffd23a")[k], collide=False)
        b.cyl([-63.5 + (k - 1) * 0.8, 49.6, -5.5], [0.2, 1.2, 0.2], STEEL, collide=False)
        b.sphere([-63.5 + (k - 1) * 0.8, 50.3, -5.5], [0.5, 0.5, 0.5], ("#e8302a", "#4ab04a", "#ffd23a")[k],
                 collide=False)
    for k in range(5):
        b.cyl([-26.8 + k * 2.3, 47.5, 9.0 + (k % 2) * 0.4], [2.0, 3.0, 2.0], "#3a6aa8")
        b.cyl([-26.8 + k * 2.3, 49.05, 9.0 + (k % 2) * 0.4], [2.1, 0.1, 2.1], "#bfe0f4", collide=False)
    b.box([-22.2, 46.4, 9.2], [11.6, 0.8, 3.2], STEEL_D)
    # the sun's polishing gantry over the sun deck, its brushes, lightning rods
    for sz in (-1.0, 17.0):
        b.box([96.0, 60.0, sz], [0.8, 16.0, 0.8], STEEL_D)
    b.box([96.0, 68.6, 8.0], [1.0, 1.2, 18.8], STEEL_D, collide=False)
    for k in range(3):
        b.cyl([96.0, 66.6, 2.0 + k * 6.0], [1.6, 2.8, 1.6], "#e8302a" if k % 2 else "#ffd23a", collide=False)
    for k, (lx, lz) in enumerate(((14.6, -7.4), (27.4, 7.4))):
        b.cyl([lx, 73.0, lz], [0.3, 6.0, 0.3], BRASS, material="metal")
        b.sphere([lx, 76.2, lz], [0.8, 0.8, 0.8], "#bfe8ff", collide=False, material="neon")
    # railings round the lift deck and the tower's landing
    for x0r, x1r, zr in ((-104.0, -87.5, -8.0), (-104.0, -87.5, 8.0), (36.0, 44.0, -8.0), (36.0, 44.0, 8.0)):
        yr = 30.0 if x0r < 0 else 58.0
        zz = zr + (0.3 if zr < 0 else -0.3)
        n = int((x1r - x0r) / 2.0)
        for k in range(n + 1):
            b.box([x0r + 0.3 + k * (x1r - x0r - 0.6) / n, yr + 0.8, zz], [0.3, 1.6, 0.3], BRASS, material="metal")
        b.cyl([(x0r + x1r) / 2.0, yr + 1.6, zz], [0.3, x1r - x0r - 0.4, 0.3], BRASS, collide=False, material="metal",
              r=[0.0, 0.0, math.pi / 2.0])
    # weather balloons tethered over the works
    for k, (bx, bz, by) in enumerate(((-100.0, 60.0, 60.0), (20.0, 40.0, 84.0), (120.0, -30.0, 70.0))):
        b.sphere([bx, by, bz], [6.0, 7.0, 6.0], "#f4f4f8" if k % 2 else "#ffd23a")
        b.box([bx, by - 4.6, bz], [1.4, 1.2, 1.4], STEEL_D, collide=False)
        b.cyl([bx, by - 20.0, bz], [0.12, 30.0, 0.12], "#8a8a98", collide=False)


def _sky(b: ArenaArea, rng: random.Random) -> None:
    for k in range(24):
        a = k / 24.0 * math.tau + rng.uniform(-0.1, 0.1)
        rr = rng.uniform(70.0, 170.0)
        b.sphere([math.cos(a) * rr, rng.uniform(-22.0, -10.0), math.sin(a) * rr * 0.8],
                 [rng.uniform(30.0, 60.0), rng.uniform(6.0, 12.0), rng.uniform(24.0, 44.0)],
                 rng.choice((CLOUD, CLOUD_D, "#eef4fc")))
    b.rig("weatherworks_storm", 0.0, 90.0, 0.0, r=150.0)
    b.rig("weatherworks_kite", -120.0, 50.0, 40.0, seed=1.0)
    b.rig("weatherworks_kite", 60.0, 80.0, 40.0, seed=2.0)
    b.rig("weatherworks_fan", -40.0, 70.0, -40.0, yaw=0.0, r=8.0, seed=2.0)
    b.rig("weatherworks_fan", 50.0, 48.0, -40.0, yaw=0.0, r=6.0, seed=3.0)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(2468)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    _factory(b, rng)
    c = Course(b, THEME)
    c.start(-150.0, 22.0, 0.0, math.pi / 2.0, width=26.0, depth=18.0)
    _dispatch(c, rng)
    lift = _puffs_and_lift(c, rng)
    rh = _rain_hall(c, rng)
    c.node(-64.4, 46.0, 0.0)
    c.node(-57.5, 46.0, 0.0, WALK, haz=rh["tide"], wade=3.0)
    c.node(-43.0, 36.0, 0.0)
    c.node(-28.8, 46.0, 0.0, WALK, haz=rh["hail"])
    c.checkpoint(-22.0, 46.0, 0.0, "the rain tank", yaw=math.pi / 2.0, r=5.0)
    c.power(-18.0, 46.0, 4.0)
    _frost(c, rng)
    tw = _tower(c, rng)
    c.node(19.5, 70.0, 0.0)
    c.checkpoint(21.0, 70.0, 0.0, "the weather tower", yaw=math.pi / 2.0, r=4.5)
    c.node(27.8, 70.0, 0.0, WALK, zip=tw["slide"])
    c.node(87.5, 52.0, 8.0)
    _sun(c, rng)
    c.node(88.0, 52.0, 8.0, JUMP)
    c.node(93.9, 54.5, 8.0, JUMP)
    c.node(99.7, 57.0, 8.0, JUMP)
    c.node(105.5, 59.5, 8.0, JUMP)
    c.node(110.5, 62.0, 8.0)
    c.checkpoint(113.0, 62.0, 8.0, "the sun machine", r=4.5, finish=True, yaw=math.pi / 2.0)
    c.node(113.5, 62.0, 8.5)
    b.camera(-172.0, 40.0, 24.0, -120.0, 28.0, 0.0)
    b.camera(-110.0, 58.0, 30.0, -80.0, 40.0, 0.0)
    b.camera(-60.0, 66.0, -30.0, -40.0, 42.0, 0.0)
    b.camera(-10.0, 72.0, 28.0, 10.0, 48.0, 0.0)
    b.camera(40.0, 90.0, 30.0, 70.0, 62.0, -4.0)
    for name, x, z in (("the dispatch deck", -152.0, 0.0), ("the cloud puffs", -123.0, 0.0),
                       ("the cloud lift", -84.0, 0.0), ("the rain tank", -43.0, 0.0), ("the frost room", 2.0, 0.0),
                       ("the weather tower", 24.0, 0.0), ("the rainbow", 58.0, -9.0), ("the sun machine", 115.0, 8.0)):
        b.landmark(x, z, name)
    c.done(fall_y=14.0, twist="storm", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=210.0, accent="#2a8ae8")
