"""Clockwork Tower: inside the works of a great clock at dawn -- brass and
oak, gears the size of houses turning in the walls, steam, the clock face
looking out over a sky going gold.

The course hops across three turning gears from the bell-ringers' gallery,
runs the pendulum hall between the swinging bobs, crosses the escapement
on cogs that tick in and out, circles the dial under its two great hands,
gets through the chime room under the hammers that come down on the bells,
and rides the mainspring's pads up to the great bell at the top.

The twist: **MIDNIGHT** -- the clock strikes twelve and all the clockwork
races: the gears turn, the pendulums swing and the hammers fall nearly
twice as fast.

    start (-140,20,-100) -> gears (-116,20) (-92,22) (-68,24) -> CP1 (-42,26,-100)
    pendulum hall (x -30..10) -> escapement cogs -> CP2 (30,34,-100)
    the dial (30,34,-66) -> chime room (z -48..-16) -> CP3 (30,36,-6)
    mainspring pads -> FINISH the great bell (30,86,30)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea
from .common import JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#3a4a8a", "horizon": "#ffc88a", "sun": [0.6, 0.25, 0.5], "clouds": 0.55,
       "tint": "#ffe0b0"}
AMBIENT = "#d0b89c"
GROUND = "#2a1e16"
FOG = 760.0

THEME = {
    "deck": "#7a5a3a", "trim": "#d8b048", "trim_m": "metal", "under": "#4a3424", "post": "#5a4a3a",
    "stone_a": "#c8a040", "stone_b": "#b88a3a", "rail": "#d8b048", "arch": "#4a3424",
    "finish": "#d8b048", "glow": "#ffd88a", "pad": "#d8b048", "boost": "#ffd88a",
    "belt": "#3a2a1a", "roller": "#a8a8a8", "hub": "#c8a040", "start": "#5a3e26",
    "gate": "#ffd88a", "look": "gear", "ring": "#d8b048",
}
BRASS = "#c8a040"
OAK = "#7a5a3a"
IRON = "#3a3a42"
COPPER = "#b8643a"


def _works(b: ArenaArea, rng: random.Random) -> None:
    """The works far below and round about: the floor of the clock room
    with gears laid in it, the tower's walls of brick, the great clock face
    with its numerals, brass pipes and gears turning in the walls."""
    b.box([0.0, -0.5, 0.0], [900.0, 1.0, 900.0], "#2a1e16")
    for k in range(40):
        x, z = rng.uniform(-380.0, 380.0), rng.uniform(-380.0, 380.0)
        d = rng.uniform(20.0, 70.0)
        b.cyl([x, 0.4 + (k % 5) * 0.2, z], [d, 0.8, d], (BRASS, COPPER, "#8a6a3a")[k % 3], material="metal")
        b.cyl([x, 1.0 + (k % 5) * 0.2, z], [d * 0.3, 0.6, d * 0.3], IRON, material="metal")
    # the tower's walls, a ring of brick with tall windows lit by the dawn
    for k in range(20):
        a = k / 20.0 * math.tau
        d = 300.0
        x, z = math.cos(a) * d, math.sin(a) * d
        yaw = math.atan2(-x, -z)
        b.box([x, 70.0, z], [100.0, 140.0, 12.0], "#8a4a32", r=[0.0, yaw, 0.0], decal="bricks")
        if k % 2 == 0:
            fx, fz = math.sin(yaw) * 6.2, math.cos(yaw) * 6.2
            b.box([x + fx, 80.0, z + fz], [22.0, 60.0, 0.4], "#ffd8a0", collide=False, r=[0.0, yaw, 0.0],
                  material="neon", alpha=0.8)
            b.box([x + fx * 1.02, 80.0, z + fz * 1.02], [1.4, 60.0, 0.4], "#3a2a1a", collide=False,
                  r=[0.0, yaw, 0.0])
    # the great clock face to the north, numerals round it, its hands turning
    cz = -270.0
    b.cyl([0.0, 120.0, cz], [180.0, 4.0, 180.0], "#f4ecd8", r=[math.pi / 2.0, 0.0, 0.0])
    b.add("torus", [0.0, 120.0, cz + 2.4], [184.0, 6.0, 184.0], BRASS, collide=False, material="metal",
          r=[math.pi / 2.0, 0.0, 0.0])
    for h in range(12):
        a = h / 12.0 * math.tau
        b.box([math.sin(a) * 76.0, 120.0 + math.cos(a) * 76.0, cz + 2.2], [4.0, 12.0 if h % 3 == 0 else 8.0, 0.6],
              "#2a2a2e", collide=False, r=[0.0, 0.0, -a - 0.002])
    b.rig("rr_clock", 0.0, 120.0, cz + 3.0, r=60.0, yaw=0.0)
    # gears turning in the walls, brass pipes, steam
    for k, (x, y, z, r, w) in enumerate(((-150.0, 70.0, -200.0, 30.0, 0.12), (-110.0, 110.0, -205.0, 18.0, -0.2),
                                         (150.0, 80.0, -200.0, 26.0, -0.14), (120.0, 130.0, -205.0, 14.0, 0.25),
                                         (-230.0, 60.0, 40.0, 34.0, 0.1), (230.0, 90.0, 60.0, 30.0, -0.11))):
        yaw = math.atan2(-x, -z)
        b.rig("ss_gear", x, y, z, yaw=yaw, r=r, w=w, ph=k * 0.3)
    for k in range(8):
        x = -200.0 + k * 57.0
        b.cyl([x, 60.0, -215.0], [3.0, 120.0, 3.0], COPPER, material="metal")
        b.rig("rr_smoke", x, 120.0, -215.0, wind=[0.3, 0.6], rate=0.2, h=20.0, size=3.0, colour="#e8e0d8")


def _gallery_and_gears(c: Course) -> None:
    b = c.b
    c.start(-140.0, 20.0, -100.0, math.pi / 2.0)
    c.node(-133.0, 20.0, -100.0)
    # three gears in a row, turning opposite ways, each a step up
    gears = ((-116.0, 20.0, 9.0, 0.5), (-92.0, 22.0, 8.0, -0.6), (-68.0, 24.0, 9.0, 0.5))
    for k, (x, y, r, w) in enumerate(gears):
        c.turntable(x, y, -100.0, r, w=w, look="gear")
        c.pillar(x, -100.0, y - 2.4, 0.0, r=3.4, colour=IRON)
        # its teeth round the deck's edge, below it
        for t in range(16):
            a = t / 16.0 * math.tau
            b.box([x + math.cos(a) * (r + 1.6), y - 1.8, -100.0 + math.sin(a) * (r + 1.6)], [1.6, 1.2, 1.6],
                  BRASS, collide=False, material="metal", r=[0.0, -a + 0.001, 0.0])
        if k == 0:
            c.node(x - r + 1.5, y, -100.0)
        c.node(x, y, -100.0)
        c.node(x + r - 1.5, y, -100.0, JUMP)
    # checkpoint 1: the escapement's landing
    c.deck(-54.0, -30.0, -112.0, -88.0, 26.0, skip=("x1",))
    for x, z in ((-50.0, -108.0), (-34.0, -92.0)):
        c.pillar(x, z, 26.0 - 2.4, 0.0, r=2.4, colour=IRON)
    c.node(-51.0, 26.0, -100.0)
    c.checkpoint(-42.0, 26.0, -100.0, "the gears", yaw=math.pi / 2.0)
    c.power(-48.0, 26.0, -108.0)
    c.node(-33.0, 26.0, -100.0)


def _pendulums(c: Course) -> None:
    b = c.b
    y = 26.0
    c.deck(-30.0, 10.0, -106.0, -94.0, y, skip=("x0",))
    c.rail(-29.4, -105.6, 9.4, -105.6, y, colour=BRASS, h=1.6)
    c.rail(-29.4, -94.4, 9.4, -94.4, y, colour=BRASS, h=1.6)
    for x in (-20.0, 0.0):
        c.pillar(x, -100.0, y - 2.4, 0.0, r=2.4, colour=IRON)
    bobs = []
    length = 14.0
    py = y + 0.4 + 2.2 + length
    for k, x in enumerate((-20.0, -8.0, 4.0)):
        # the brass gantry each hangs from: two legs and a beam across
        for z in (-110.0, -90.0):
            b.box([x, (py + 1.0) / 2.0, z], [1.6, py + 1.0, 1.6], OAK)
        b.box([x, py + 0.8, -100.0], [2.0, 1.6, 21.0], BRASS, collide=False, material="metal")
        bobs.append(c.hammer(x, py, -100.0, length, "z", amp=0.9, period=2.6, phase=k * 0.9,
                             head=(1.6, 4.4, 4.4), look="pendulum"))
    c.node(-28.0, y, -100.0, WALK, haz=bobs[0])
    c.node(-14.0, y, -100.0, WALK, haz=bobs[1])
    c.node(-2.0, y, -100.0, WALK, haz=bobs[2])
    c.node(8.0, y, -100.0)


def _escapement(c: Course) -> None:
    b = c.b
    # cogs that tick in and out on the escapement's beat, A and B in turn
    c.blinking("ca", 2.4, 0.6, 0.0)
    c.blinking("cb", 2.4, 0.6, 1.2)
    cogs = ((15.0, 28.0, "ca"), (22.0, 30.0, "cb"))
    c.node(8.5, 26.0, -100.0, JUMP, blink="ca")
    for k, (x, y, group) in enumerate(cogs):
        c.tile("cog%d" % k, x - 2.5, x + 2.5, -103.0, -97.0, y, BRASS if group == "ca" else COPPER, group=group,
               material="metal")
        b.cyl([x, (y - 3.0) / 2.0, -100.0], [1.6, y - 3.0, 1.6], IRON)
        c.node(x - 0.8, y, -100.0)
        if k + 1 < len(cogs):
            c.node(x + 1.2, y, -100.0, JUMP, blink=cogs[k + 1][2])
        else:
            c.node(x + 1.2, y, -100.0, JUMP)
    # checkpoint 2: the escapement's far deck
    c.deck(27.0, 47.0, -112.0, -88.0, 32.0)
    for x, z in ((31.0, -108.0), (43.0, -92.0)):
        c.pillar(x, z, 32.0 - 2.4, 0.0, r=2.4, colour=IRON)
    c.node(30.0, 32.0, -100.0)
    c.checkpoint(37.0, 32.0, -100.0, "the escapement", yaw=math.pi / 4.0)
    c.power(43.0, 32.0, -108.0)
    c.node(37.0, 32.0, -91.0, JUMP)


def _dial(c: Course) -> None:
    b = c.b
    y = 34.0
    # the dial: a face laid flat, its numerals round it, the hands sweeping
    c.deck(20.0, 54.0, -83.0, -49.0, y, colour="#f4ecd8", skip=("z1",))
    c.pillar(37.0, -66.0, y - 2.4, 0.0, r=3.6, colour=IRON)
    for h in range(12):
        a = h / 12.0 * math.tau
        b.box([37.0 + math.sin(a) * 15.2, y + 0.04, -66.0 - math.cos(a) * 15.2], [1.0, 0.08, 2.4 if h % 3 else 3.6],
              "#2a2a2e", collide=False, r=[0.0, a + 0.001, 0.0])
    hands = c.sweeper(37.0, y, -66.0, 13.5, w=1.4, h=2.2, arms=2, speed=0.9, look="hand")
    c.node(37.0, y, -81.0, WALK, haz=hands)
    c.node(28.0, y, -72.0, WALK, haz=hands)
    c.node(28.0, y, -60.0, WALK, haz=hands)
    c.node(37.0, y, -51.0)


def _chimes(c: Course) -> None:
    b = c.b
    y = 34.0
    # the chime room: the bells hung along it, the hammers that ring them
    # coming down on the walk between
    c.deck(31.0, 43.0, -49.0, -16.0, y, colour=OAK, skip=("z0",))
    for z in (-40.0, -24.0):
        c.pillar(37.0, z, y - 2.4, 0.0, r=2.4, colour=IRON)
    hammers = []
    for k, (z, ph) in enumerate(((-40.0, 0.0), (-28.0, 1.4))):
        hammers.append(c.crusher(32.5, 41.5, z - 4.0, z + 4.0, y, up=8.5, period=2.8, phase=ph, thick=3.4,
                                 look="iron", frame=BRASS))
        for e in (-1.0, 1.0):
            b.cone([37.0 + e * 9.6, y + 8.0, z], [5.0, 5.4, 5.0], BRASS, material="metal")
            b.box([37.0 + e * 9.6, y + 11.2, z], [0.4, 1.0, 0.4], IRON)
            b.box([37.0 + e * 7.6, y + 11.9, z], [4.4, 0.4, 0.4], IRON)
    # a stride of floor between the two hammers: stand there and wait
    c.node(37.0, y, -47.0, WALK, haz=hammers[0])
    c.node(37.0, y, -34.0, WALK, haz=hammers[1])
    c.node(37.0, y, -19.0)
    # checkpoint 3: the bell-frame's foot
    c.deck(25.0, 49.0, -16.0, 6.0, 36.0)
    for x, z in ((29.0, -12.0), (45.0, 2.0)):
        c.pillar(x, z, 36.0 - 2.4, 0.0, r=2.4, colour=IRON)
    c.node(37.0, 36.0, -13.0)
    c.checkpoint(37.0, 36.0, -5.0, "the chime room")
    c.power(45.0, 36.0, -12.0)
    c.node(37.0, 36.0, 2.0, PAD)
    c.pad(37.0, 36.0, 2.0, up=60.0)


def _mainspring(c: Course) -> None:
    b = c.b
    # the mainspring: coiled brass, a pad on each landing up the frame
    c.deck(29.0, 45.0, 12.0, 28.0, 60.0)
    c.pillar(37.0, 20.0, 60.0 - 2.4, 0.0, r=3.0, colour=IRON)
    for k in range(10):
        b.add("torus", [37.0, 40.0 + k * 1.9, 20.0], [9.0 - k * 0.3, 1.0, 9.0 - k * 0.3], BRASS, collide=False,
              material="metal")
    c.node(37.0, 60.0, 15.0)
    c.node(37.0, 60.0, 24.0, PAD)
    c.pad(37.0, 60.0, 24.0, up=60.0)
    # the top: the great bell in its frame, the finish under it
    y = 86.0
    c.deck(25.0, 49.0, 34.0, 58.0, y)
    c.pillar(37.0, 46.0, y - 2.4, 0.0, r=3.0, colour=IRON)
    for x in (27.0, 47.0):
        b.box([x, y + 8.0, 55.0], [1.8, 16.0, 1.8], OAK)
    b.box([37.0, y + 16.8, 55.0], [22.0, 1.6, 2.0], OAK, collide=False)
    b.add("bell", [37.0, y + 10.4, 55.0], [10.0, 9.0, 10.0], BRASS, collide=False, material="metal")
    b.sphere([37.0, y + 5.4, 55.0], [1.6, 1.6, 1.6], IRON, collide=False)
    c.node(37.0, y, 37.0)
    c.checkpoint(37.0, y, 45.0, "the great bell", r=9.0, finish=True)
    c.node(37.0, y, 46.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(1212)
    b.void = True
    b.kill_y = -60.0
    _works(b, rng)
    c = Course(b, THEME)
    _gallery_and_gears(c)
    _pendulums(c)
    _escapement(c)
    _dial(c)
    _chimes(c)
    _mainspring(c)
    b.camera(-170.0, 56.0, -150.0, -90.0, 22.0, -100.0)
    b.camera(-10.0, 70.0, -150.0, -8.0, 30.0, -100.0)
    b.camera(90.0, 80.0, -90.0, 37.0, 36.0, -60.0)
    b.camera(-10.0, 110.0, 80.0, 37.0, 76.0, 30.0)
    b.landmark(-92.0, -100.0, "the gears")
    b.landmark(-8.0, -100.0, "the pendulum hall")
    b.landmark(18.0, -100.0, "the escapement")
    b.landmark(37.0, -66.0, "the dial")
    b.landmark(37.0, -32.0, "the chime room")
    b.landmark(37.0, 20.0, "the mainspring")
    b.landmark(37.0, 43.0, "the great bell")
    c.done(fall_y=10.0, twist="midnight", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#d8b048")
