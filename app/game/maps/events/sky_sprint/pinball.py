"""Pinball Palace: the playfield of a giant pinball machine floating over an
arcade at night -- chrome rails, neon, the bumpers popping.

The course goes up the plunger lane and is fired up onto the table, weaves
through the bumper field to the first checkpoint, crosses the flipper bay
under a spinning flipper and the lane the balls roll down, hops the drop
targets as they rise and fall, rides the spinner -- a turntable with a
bumper at each corner -- climbs the ramp, runs the jackpot lane against
the balls coming down it, and takes the kicker up to the backglass.

The twist: **MULTIBALL** -- the balls come down twice as often, and the
bumpers kick harder.

    start (-140,20,-100) -> plunger lane -> pad -> bumper field -> CP1 (-46,32,-100)
    flipper bay (-24,-100) -> ball lane (x -4) -> drop targets -> CP2 (54,38,-100)
    spinner (54,38,-66) -> ramp -> CP3 (54,50,-27) -> jackpot lane (z -14..30) -> kicker
    -> FINISH the backglass (54,76,50)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, flight
from .common import JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#120a28", "horizon": "#5a1a6a", "sun": [-0.3, 0.6, 0.4], "clouds": 0.15,
       "tint": "#e8c8ff"}
AMBIENT = "#9a8ab8"
GROUND = "#1a1030"
FOG = 760.0

THEME = {
    "deck": "#1a2a6a", "trim": "#ff4ad8", "trim_m": "neon", "under": "#10183a", "post": "#d8dce4",
    "stone_a": "#2a3a8a", "stone_b": "#3a2a7a", "rail": "#d8dce4", "arch": "#2a1a4a",
    "finish": "#ffd23a", "glow": "#3ad8ff", "pad": "#ffd23a", "boost": "#3ad8ff",
    "belt": "#2a2a3a", "roller": "#a8acb4", "hub": "#d8dce4", "start": "#2a1a4a",
    "gate": "#ff4ad8", "look": "flipper", "bumper": "#e8304a", "ring": "#d8dce4",
}
CHROME = "#d8dce4"
PINK = "#ff4ad8"
CYAN = "#3ad8ff"
GOLD = "#ffd23a"
FIELD = "#1a2a6a"


def _arcade(b: ArenaArea, rng: random.Random) -> None:
    """The arcade far below and round about: a carpet of confetti colours,
    towering cabinets with their screens lit, a neon TILT, a giant token."""
    b.box([0.0, -0.5, 0.0], [900.0, 1.0, 900.0], "#1a1030")
    for k in range(220):
        x, z = rng.uniform(-420.0, 420.0), rng.uniform(-420.0, 420.0)
        s = rng.uniform(4.0, 14.0)
        b.box([x, 0.02 + (k % 7) * 0.003, z], [s, 0.04, s * rng.uniform(0.2, 1.0)],
              (PINK, CYAN, GOLD, "#7aff5a", "#ff8a3a")[k % 5], collide=False, r=[0.0, rng.uniform(0.0, 3.0), 0.0],
              material="neon")
    for k in range(16):
        a = k / 16.0 * math.tau + rng.uniform(-0.08, 0.08)
        d = rng.uniform(250.0, 330.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        w, h = rng.uniform(30.0, 46.0), rng.uniform(90.0, 150.0)
        yaw = math.atan2(-x, -z)
        b.box([x, h / 2.0, z], [w, h, w * 0.8], ("#2a1a4a", "#1a2a5a", "#3a1a3a")[k % 3], r=[0.0, yaw, 0.0])
        # the screen, glowing, and the marquee over it, facing the table
        fx, fz = math.sin(yaw) * (w * 0.4 + 0.19), math.cos(yaw) * (w * 0.4 + 0.19)
        b.box([x + fx, h * 0.62, z + fz], [w * 0.8, h * 0.32, 0.4], (CYAN, PINK, "#7aff5a", GOLD)[k % 4],
              collide=False, r=[0.0, yaw, 0.0], material="neon", alpha=0.85)
        b.box([x + fx, h * 0.92, z + fz], [w * 0.9, h * 0.08, 0.4], (GOLD, CYAN, PINK)[k % 3],
              collide=False, r=[0.0, yaw, 0.0], material="neon")
        px, pz = math.sin(yaw) * w * 0.55, math.cos(yaw) * w * 0.55
        b.box([x + px, h * 0.36, z + pz], [w, 3.0, w * 0.3], "#2a2a3a", r=[0.0, yaw, 0.0])
    # the TILT sign and a token the size of a house, standing on edge
    b.box([0.0, 160.0, 330.0], [120.0, 40.0, 4.0], "#1a0a2a", collide=False)
    for k, x in enumerate((-36.0, -12.0, 12.0, 36.0)):
        b.box([x, 160.0, 327.6], [16.0, 28.0, 0.8], (PINK, CYAN, GOLD, PINK)[k], collide=False,
              material="neon")
    b.cyl([-300.0, 60.0, -120.0], [120.0, 12.0, 120.0], GOLD, collide=False, material="metal",
          r=[math.pi / 2.0, 0.6, 0.0])


def _rails(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, gaps=()) -> None:
    """Chrome rails round a stretch of table, broken where the line goes on."""
    for (ax, az, bx, bz) in ((x0 + 0.6, z0 + 0.6, x1 - 0.6, z0 + 0.6), (x0 + 0.6, z1 - 0.6, x1 - 0.6, z1 - 0.6)):
        c.rail(ax, az, bx, bz, y, colour=CHROME, h=1.4)


def _start_and_plunger(c: Course) -> None:
    b = c.b
    c.start(-140.0, 20.0, -100.0, math.pi / 2.0)
    c.node(-133.0, 20.0, -100.0)
    # the plunger lane: a chrome-railed chute, the kick strip, and the
    # plunger itself, which fires you up onto the table
    c.deck(-129.0, -94.0, -104.0, -96.0, 20.0, colour="#2a1a4a", skip=("x0",))
    c.rail(-128.0, -103.6, -94.6, -103.6, 20.0, colour=CHROME, h=1.6)
    c.rail(-128.0, -96.4, -94.6, -96.4, 20.0, colour=CHROME, h=1.6)
    c.pillar(-112.0, -100.0, 20.0 - 2.4, 0.0, r=2.0, colour="#2a2a3a")
    c.node(-124.0, 20.0, -100.0)
    c.boost(-114.0, 20.0, -100.0, math.pi / 2.0, length=8.0, width=5.0, speed=44.0)
    c.node(-99.0, 20.0, -100.0, PAD)
    c.pad(-99.0, 20.0, -100.0, up=50.0)


def _bumper_field(c: Course) -> None:
    b = c.b
    y = 32.0
    c.deck(-90.0, -40.0, -122.0, -78.0, y, colour=FIELD, skip=("x1",))
    for x, z in ((-84.0, -116.0), (-46.0, -116.0), (-84.0, -84.0), (-46.0, -84.0), (-65.0, -100.0)):
        c.pillar(x, z, y - 2.4, 0.0, r=2.4, colour="#2a2a3a")
    _rails(c, -90.0, -40.0, -122.0, -78.0, y)
    # rollover lane lights painted on the playfield, and the bumpers
    for k, (x, z) in enumerate(((-80.0, -112.0), (-64.0, -112.0), (-70.0, -96.0), (-56.0, -102.0),
                                (-80.0, -86.0), (-46.0, -86.0), (-62.0, -82.0))):
        c.bumper(x, y, z, r=2.2, h=3.2, force=40.0, colour=("#e8304a", "#2a8ae8", "#ffd23a")[k % 3])
    for k in range(6):
        b.cyl([-86.0 + k * 8.0, y + 0.03, -120.0], [2.0, 0.06, 2.0], (PINK, CYAN, GOLD)[k % 3],
              collide=False, material="neon", alpha=0.8)
    # the kicker: a softer bumper the line runs right past, so whoever takes
    # it close is popped back into the middle of the field
    c.bumper(-54.0, y, -86.8, r=2.2, h=3.2, force=16.0, colour="#ff4ad8")
    c.node(-82.0, y, -100.0)
    c.node(-70.0, y, -112.0)
    c.node(-58.0, y, -90.0)
    c.node(-50.0, y, -90.0)
    c.node(-48.0, y, -100.0)
    c.checkpoint(-46.0, y, -100.0, "the bumper field", yaw=math.pi / 2.0)
    c.power(-52.0, y, -118.0)


def _flippers_and_lane(c: Course) -> None:
    b = c.b
    y = 32.0
    # the flipper bay: a square of table with the flipper spinning on its hub
    c.deck(-40.0, -8.0, -116.0, -84.0, y, colour=FIELD, skip=("x0", "x1"))
    c.pillar(-24.0, -100.0, y - 2.4, 0.0, r=3.0, colour="#2a2a3a")
    sweep = c.sweeper(-24.0, y, -100.0, 13.0, w=1.6, h=2.0, arms=1, speed=1.15, look="flipper")
    c.node(-38.0, y, -100.0, WALK, haz=sweep)
    c.node(-30.0, y, -90.0, WALK, haz=sweep)
    c.node(-18.0, y, -90.0, WALK, haz=sweep)
    c.node(-10.0, y, -100.0)
    # the ball lane: balls let go at its far end roll the length of it
    c.deck(-8.0, 0.0, -128.0, -72.0, y, colour="#2a1a4a", skip=("x0", "x1"))
    c.pillar(-4.0, -124.0, y - 2.4, 0.0, r=2.0, colour="#2a2a3a")
    c.pillar(-4.0, -76.0, y - 2.4, 0.0, r=2.0, colour="#2a2a3a")
    ball = c.roller(-4.0, y, -128.0, -4.0, y, -72.0, r=1.8, period=2.8, travel=1.9, look="pinball")
    b.box([-4.0, y + 3.0, -129.4], [8.6, 6.0, 2.8], "#2a1a4a")                     # the chute it comes out of
    b.box([-4.0, y + 4.6, -127.9], [5.0, 2.6, 0.2], CYAN, collide=False, material="neon")
    b.box([-4.0, y - 0.9, -70.4], [8.6, 1.8, 3.2], "#2a1a4a")                      # the drain
    b.box([-4.0, y + 0.02, -70.4], [5.0, 0.04, 1.6], "#0a0a14", collide=False)
    c.node(-10.0, y, -100.0, WALK, haz=ball)
    c.node(3.0, y, -100.0)


def _drop_targets(c: Course) -> None:
    b = c.b
    y = 32.0
    c.deck(0.0, 10.0, -106.0, -94.0, y, colour=FIELD, skip=("x0",))
    c.pillar(5.0, -100.0, y - 2.4, 0.0, r=2.0, colour="#2a2a3a")
    c.blinking("ta", 3.0, 0.62, 0.0)
    c.blinking("tb", 3.0, 0.62, 1.5)
    tiles = ((17.0, 34.0, "ta"), (27.0, 36.0, "tb"), (37.0, 38.0, "ta"))
    c.node(8.0, y, -100.0, JUMP, blink="ta")
    for k, (x, ty, group) in enumerate(tiles):
        c.tile("target%d" % k, x - 3.0, x + 3.0, -104.0, -96.0, ty, (PINK, CYAN, GOLD)[k], group=group,
               material="neon")
        b.cyl([x, (ty - 3.0) / 2.0, -100.0], [2.0, ty - 3.0, 2.0], "#2a2a3a")
        c.node(x - 1.0, ty, -100.0)
        if k + 1 < len(tiles):
            c.node(x + 1.5, ty, -100.0, JUMP, blink=tiles[k + 1][2])
        else:
            c.node(x + 1.5, ty, -100.0, JUMP)
    # checkpoint 2: the scoring deck
    c.deck(44.0, 64.0, -112.0, -88.0, 38.0, colour=FIELD)
    for x, z in ((48.0, -108.0), (60.0, -92.0)):
        c.pillar(x, z, 38.0 - 2.4, 0.0, r=2.2, colour="#2a2a3a")
    c.node(47.0, 38.0, -100.0)
    c.checkpoint(54.0, 38.0, -100.0, "the drop targets", yaw=math.pi / 4.0)
    c.power(60.0, 38.0, -108.0)
    c.node(54.0, 38.0, -91.0, JUMP)


def _spinner_and_ramp(c: Course) -> None:
    b = c.b
    y = 38.0
    # the spinner: a turntable, a bumper on each corner of its deck
    c.turntable(54.0, y, -66.0, 10.0, w=0.55, look="pinball", skip=("z1",))
    c.pillar(54.0, -66.0, y - 2.4, 0.0, r=3.0, colour="#2a2a3a")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            c.bumper(54.0 + sx * 9.2, y, -66.0 + sz * 9.2, r=2.0, h=3.0, force=36.0,
                     colour="#2a8ae8" if sx * sz > 0 else "#e8304a")
    c.node(54.0, y, -74.0)
    c.node(54.0, y, -57.0)
    # the ramp up, chrome-railed, to the third checkpoint
    flight(b, "z", -54.4, -40.0, 48.0, 60.0, y, 50.0, "#2a1a4a", fill=y - 4.0)
    c.rail(47.6, -54.0, 47.6, -40.4, 50.0, colour=CHROME, h=1.4)
    c.rail(60.4, -54.0, 60.4, -40.4, 50.0, colour=CHROME, h=1.4)
    c.deck(44.0, 64.0, -40.0, -14.0, 50.0, colour=FIELD, skip=("z0", "z1"))
    b.box([54.0, 50.02, -15.0], [12.0, 0.04, 2.0], "#0a0a14", collide=False)          # the drain
    for x, z in ((48.0, -36.0), (60.0, -18.0)):
        c.pillar(x, z, 50.0 - 2.4, 0.0, r=2.2, colour="#2a2a3a")
    c.node(54.0, 50.0, -36.0)
    c.checkpoint(54.0, 50.0, -27.0, "the spinner")
    c.power(60.0, 50.0, -36.0)
    c.node(54.0, 50.0, -18.0)


def _jackpot(c: Course) -> None:
    b = c.b
    y = 50.0
    # the jackpot lane: the balls come down it at you -- jump them
    c.deck(48.0, 60.0, -14.0, 36.0, y, colour="#2a1a4a", skip=("z0",))
    for z in (0.0, 24.0):
        c.pillar(54.0, z, y - 2.4, 0.0, r=2.2, colour="#2a2a3a")
    c.rail(48.4, -13.4, 48.4, 35.4, y, colour=CHROME, h=1.4)
    c.rail(59.6, -13.4, 59.6, 35.4, y, colour=CHROME, h=1.4)
    balls = [c.roller(54.0 + dx, y, 36.0, 54.0 + dx, y, -14.0, r=1.6, period=3.4, travel=2.2, phase=ph,
                      look="pinball") for dx, ph in ((-2.6, 0.0), (2.6, 1.7))]
    b.box([54.0, y + 3.0, 37.4], [12.6, 6.0, 2.8], "#2a1a4a")
    b.box([54.0, y + 4.6, 35.95], [8.0, 2.6, 0.1], PINK, collide=False, material="neon")
    c.node(54.0, y, -10.0, WALK, haz=balls[0])
    c.node(54.0, y, 12.0, WALK, haz=balls[1])
    c.node(54.0, y, 26.0)
    # the kicker: a pad at the lane's head, up past the backglass's ledge
    c.node(54.0, y, 31.0, PAD)
    c.pad(54.0, y, 31.0, up=60.0)


def _backglass(c: Course) -> None:
    b = c.b
    y = 76.0
    c.deck(42.0, 66.0, 40.0, 66.0, y, colour="#2a1a4a")
    c.pillar(54.0, 52.0, y - 2.4, 0.0, r=3.0, colour="#2a2a3a")
    # the backglass itself: a great lit panel, the score in big digits
    b.box([54.0, y + 18.0, 64.0], [40.0, 36.0, 3.0], "#1a0a2a")
    b.box([54.0, y + 18.0, 62.3], [36.0, 30.0, 0.4], "#2a1a5a", collide=False)
    for k in range(6):
        b.box([40.0 + k * 5.6, y + 26.0, 62.0], [4.0, 6.0, 0.2], GOLD, collide=False, material="neon")
    b.box([54.0, y + 14.0, 62.0], [30.0, 6.0, 0.2], PINK, collide=False, material="neon",
          decal="t~JACKPOT~#ff4ad8~#ffffff~5.00")
    b.box([54.0, y + 4.6, 62.0], [34.0, 2.0, 0.2], CYAN, collide=False, material="neon")
    c.node(54.0, y, 44.0)
    c.checkpoint(54.0, y, 51.0, "the backglass", r=9.0, finish=True)
    c.node(54.0, y, 52.0)
    b.rig("ss_chase", 54.0, y + 36.6, 62.0, path=[[-19.0, 0.0, 0.0], [19.0, 0.0, 0.0], [19.0, -34.0, 0.0],
                                                     [-19.0, -34.0, 0.0]], loop=True, size=0.7, every=1.8)


def _lights(c: Course) -> None:
    """Chasing bulbs round the table's edges, fireworks over the backglass."""
    b = c.b
    b.rig("ss_chase", -65.0, 32.6, -100.0, path=[[-25.0, 0.0, -22.0], [25.0, 0.0, -22.0], [25.0, 0.0, 22.0],
                                                    [-25.0, 0.0, 22.0]], loop=True, size=0.6, every=1.7)
    b.rig("ss_chase", -24.0, 32.6, -100.0, path=[[-16.0, 0.0, -16.0], [16.0, 0.0, -16.0], [16.0, 0.0, 16.0],
                                                    [-16.0, 0.0, 16.0]], loop=True, size=0.5, every=1.6,
          colours=[CYAN, "#ffffff"])
    b.rig("ss_chase", 54.0, 50.6, 11.0, path=[[-6.0, 0.0, -25.0], [-6.0, 0.0, 25.0]], size=0.5, every=1.4,
          colours=[GOLD, PINK])
    b.rig("ss_chase", 54.0, 50.6, 11.0, path=[[6.0, 0.0, -25.0], [6.0, 0.0, 25.0]], size=0.5, every=1.4,
          colours=[GOLD, PINK])
    b.rig("pb_firework", 54.0, 80.0, 90.0, every=4.2, h=60.0, seed=1.0)
    b.rig("pb_firework", -20.0, 40.0, 60.0, every=5.6, h=70.0, seed=3.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(5150)
    b.void = True
    b.kill_y = -60.0
    _arcade(b, rng)
    c = Course(b, THEME)
    _start_and_plunger(c)
    _bumper_field(c)
    _flippers_and_lane(c)
    _drop_targets(c)
    _spinner_and_ramp(c)
    _jackpot(c)
    _backglass(c)
    _lights(c)
    b.camera(-170.0, 64.0, -150.0, -70.0, 26.0, -100.0)
    b.camera(20.0, 80.0, -150.0, 0.0, 30.0, -100.0)
    b.camera(100.0, 80.0, -40.0, 54.0, 44.0, -40.0)
    b.camera(10.0, 110.0, 100.0, 54.0, 70.0, 40.0)
    b.landmark(-110.0, -100.0, "the plunger lane")
    b.landmark(-65.0, -100.0, "the bumper field")
    b.landmark(-24.0, -100.0, "the flipper bay")
    b.landmark(-4.0, -100.0, "the ball lane")
    b.landmark(27.0, -100.0, "the drop targets")
    b.landmark(54.0, -66.0, "the spinner")
    b.landmark(54.0, 10.0, "the jackpot lane")
    b.landmark(54.0, 51.0, "the backglass")
    c.done(fall_y=10.0, twist="multiball", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#ff4ad8")
