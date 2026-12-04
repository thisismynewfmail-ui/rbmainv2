"""Luna-7: a moonbase under a black sky, the Earth hanging huge over the
grey hills, domes lit, solar arrays turned to the sun -- and the course run
out of its hangar and up its rocket.

Out of the hangar the course runs the security corridor between the
sweeping lasers to the airlock, then out over the crater field in the
moon's own gravity -- every jump a float, every gap one you could never
make on Earth -- to the radar platform, under the radar boom, down the
rover track against the belt with the oxygen tanks rolling across it, and
up the rocket's gantry in great slow bounds to the capsule hatch.

The twist: **GRAVITY FAILURE** -- the base's gravity generator gives out
and everybody floats, inside and out: every jump goes twice as far.

    start (-140,20,-100) -> laser corridor -> CP1 the airlock (-68,20,-100)
    crater field (low gravity): rims (-30,26) (-4,34) (22,30) -> CP2 the radar rim (50,38,-100)
    radar boom (50,38,-68) -> rover track (z -52..-22) -> CP3 the launch pad (50,40,-12)
    gantry (low gravity) 50 -> 60 -> 70 -> FINISH the capsule hatch (50,82,51)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea
from .common import JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#02020a", "horizon": "#14142a", "sun": [0.5, 0.35, -0.6], "clouds": 0.0, "tint": "#f4f4ff"}
AMBIENT = "#9aa0b0"
GROUND = "#6a6e74"
FOG = 2400.0

THEME = {
    "deck": "#a8acb4", "trim": "#ff7a2a", "trim_m": "neon", "under": "#5a5e66", "post": "#8a8e96",
    "stone_a": "#8a8e96", "stone_b": "#7a7e86", "rail": "#d8dce4", "arch": "#3a3e48",
    "finish": "#ff7a2a", "glow": "#8ad8ff", "pad": "#ff7a2a", "boost": "#8ad8ff",
    "belt": "#2a2e36", "roller": "#a8acb4", "hub": "#d8dce4", "start": "#5a5e66",
    "gate": "#8ad8ff", "look": "radar", "ring": "#ff7a2a",
}
REGOLITH = "#8a8e94"
ROCK = "#6a6e74"
PANEL = "#1a2a6a"
WHITE = "#eef0f4"
ORANGE = "#ff7a2a"


def _moonscape(b: ArenaArea, rng: random.Random) -> None:
    """The moon below: grey dust and craters, hills on the horizon, the
    base's domes and solar arrays and a parked rover; the stars."""
    b.box([0.0, -0.5, 0.0], [1400.0, 1.0, 1400.0], REGOLITH)
    for k in range(40):
        x, z = rng.uniform(-500.0, 500.0), rng.uniform(-500.0, 500.0)
        d = rng.uniform(16.0, 70.0)
        b.cyl([x, 0.05 + (k % 9) * 0.004, z], [d, 0.1, d], "#7a7e84", collide=False)
        b.add("torus", [x, 0.6, z], [d + 2.0, 2.4, d + 2.0], "#9a9ea4", collide=False)
    for k in range(22):
        a = k / 22.0 * math.tau + rng.uniform(-0.1, 0.1)
        d = rng.uniform(420.0, 560.0)
        h = rng.uniform(30.0, 90.0)
        b.cone([math.cos(a) * d, h / 2.0, math.sin(a) * d], [h * 2.6, h, h * 2.2], ROCK)
    # the base: glass domes lit from inside, solar arrays, a rover
    for k, (x, z, d) in enumerate(((-170.0, -10.0, 40.0), (-120.0, 60.0, 30.0), (120.0, -170.0, 36.0),
                                   (170.0, 90.0, 44.0))):
        b.cyl([x, 1.0, z], [d + 4.0, 2.0, d + 4.0], "#5a5e66")
        b.sphere([x, 2.0, z], [d, d * 0.9, d], "#8ad8ff", material="glass", alpha=0.35)
        b.cyl([x, 3.0, z], [d * 0.5, 2.0, d * 0.5], "#ffd88a", material="neon")
    for k in range(5):
        x = -60.0 + k * 22.0
        for j in range(3):
            z = 120.0 + j * 14.0
            b.cyl([x, 2.0, z], [0.6, 4.0, 0.6], "#8a8e96")
            b.box([x, 4.4, z], [16.0, 0.3, 8.0], PANEL, material="glass", alpha=0.95)
    b.box([90.0, 2.4, 150.0], [10.0, 2.4, 6.0], WHITE)
    for ex in (-4.0, 4.0):
        for ez in (-3.2, 3.2):
            b.cyl([90.0 + ex, 1.2, 150.0 + ez], [2.4, 0.8, 2.4], "#2a2a32", r=[math.pi / 2.0, 0.0, 0.0])
    b.cyl([88.0, 5.6, 150.0], [0.2, 4.0, 0.2], "#8a8e96", collide=False)
    # habitat modules in the base's colours, antenna masts with their beacons,
    # the lit ring of the launch pad under the rocket
    for k, (x, z, yaw) in enumerate(((-150.0, 40.0, 0.4), (-90.0, 110.0, 1.2), (140.0, -110.0, 0.2),
                                     (110.0, 40.0, 1.0), (-40.0, -180.0, 0.0), (60.0, -190.0, 0.6))):
        col = (ORANGE, "#2a8ae8", WHITE, "#ffd23a", "#3ac85a", "#e83a5a")[k]
        b.cyl([x, 4.0, z], [8.0, 20.0, 8.0], col, r=[0.0, yaw, math.pi / 2.0])
        b.box([x, 0.6, z], [6.0, 1.2, 6.0], "#5a5e66")
    for k, (x, z) in enumerate(((-130.0, -40.0), (90.0, -140.0), (150.0, 20.0), (-60.0, 160.0))):
        b.box([x, 20.0, z], [1.2, 40.0, 1.2], "#d8dce4")
        b.sphere([x, 40.8, z], [2.0, 2.0, 2.0], ("#ff3a3a", "#3aff7a")[k % 2], material="neon")
        b.box([x, 34.0, z], [6.0, 0.4, 0.4], "#d8dce4")
    b.cyl([50.0, 0.1, 62.0], [40.0, 0.2, 40.0], "#3a3e48")
    b.add("torus", [50.0, 0.3, 62.0], [38.0, 0.6, 38.0], "#8ad8ff", collide=False, material="neon")
    # the stars, far out round the sky
    for k in range(260):
        a = rng.uniform(0.0, math.tau)
        e = rng.uniform(0.08, 1.3)
        d = 900.0
        x, y, z = math.cos(a) * math.cos(e) * d, math.sin(e) * d, math.sin(a) * math.cos(e) * d
        s = rng.uniform(1.2, 3.4)
        b.sphere([x, y, z], [s, s, s], ("#ffffff", "#d8e8ff", "#fff0d8")[k % 3], material="neon")
    b.rig("ss_earth", -260.0, 260.0, -620.0, r=110.0)
    b.rig("ss_orbiter", 0.0, 220.0, 0.0, r=340.0, speed=0.04, tilt=0.25)
    b.rig("ss_orbiter", 0.0, 300.0, 0.0, r=420.0, speed=-0.03, tilt=0.4, seed=2.0)


def _spire(c: Course, x: float, z: float, top: float, w: float = 9.0) -> None:
    """A crater rim's rock, standing up out of the dust to the rim's top."""
    c.b.cone([x, (top - 1.2) / 2.0, z], [w * 1.6, top - 1.2, w * 1.4], ROCK)


def _hangar_and_corridor(c: Course) -> None:
    b = c.b
    c.start(-140.0, 20.0, -100.0, math.pi / 2.0)
    c.node(-133.0, 20.0, -100.0)
    # the security corridor: a white tube cut open along the top, glass walls,
    # and the lasers sweeping it
    c.deck(-129.0, -80.0, -106.0, -94.0, 20.0, colour=WHITE, skip=("x0", "x1"))
    for z in (-106.4, -93.6):
        b.box([-104.5, 23.0, z], [49.0, 6.0, 0.6], "#8ad8ff", material="glass", alpha=0.4)
        b.box([-104.5, 26.2, z], [49.0, 0.4, 0.9], ORANGE, material="neon")
    for x in (-118.0, -96.0):
        c.pillar(x, -100.0, 20.0 - 2.4, 0.0, r=2.4, colour="#5a5e66")
    beams = [c.laser(-114.0, 21.2, -105.6, -114.0, -94.4, [6.0, 0.0, 0.0], period=3.2, phase=0.0),
             c.laser(-94.0, 21.2, -105.6, -94.0, -94.4, [6.0, 0.0, 0.0], period=2.6, phase=1.2)]
    for x in (-114.0, -94.0):
        for z in (-106.0, -94.0):
            b.box([x, 21.2, z], [14.0, 0.4, 0.4], "#3a3e48")
    c.node(-124.0, 20.0, -100.0, WALK, haz=beams[0])
    c.node(-104.0, 20.0, -100.0, WALK, haz=beams[1])
    c.node(-84.0, 20.0, -100.0)
    # checkpoint 1: the airlock's outer deck
    c.deck(-80.0, -56.0, -112.0, -88.0, 20.0, colour="#8a8e96", skip=("x0",))
    for x, z in ((-76.0, -108.0), (-60.0, -92.0)):
        c.pillar(x, z, 20.0 - 2.4, 0.0, r=2.4, colour="#5a5e66")
    for e in (-1.0, 1.0):
        b.box([-79.0, 24.0, -100.0 + e * 9.0], [2.0, 8.0, 6.0], "#5a5e66")
    c.node(-74.0, 20.0, -100.0)
    c.checkpoint(-68.0, 20.0, -100.0, "the airlock", yaw=math.pi / 2.0)
    c.power(-62.0, 20.0, -108.0)
    c.node(-58.5, 20.0, -100.0, JUMP)


def _craters(c: Course) -> None:
    b = c.b
    # the crater field: out here it is the moon's own pull -- every jump a
    # float, each gap more than a jump could ever cross on Earth
    c.lowg(-62.0, 64.0, -116.0, -84.0, 18.0, 90.0, g=0.45)
    rims = ((-30.0, 26.0, -100.0), (-4.0, 34.0, -96.0), (22.0, 30.0, -104.0))
    for k, (x, y, z) in enumerate(rims):
        c.deck(x - 5.0, x + 5.0, z - 5.0, z + 5.0, y, colour=REGOLITH)
        _spire(c, x, z, y - 1.2)
        for j in range(4):
            a = j * math.pi / 2.0 + 0.4
            b.sphere([x + math.cos(a) * 3.2, y + 0.5, z + math.sin(a) * 3.2], [1.4, 1.0, 1.4], ROCK, collide=False)
        c.node(x - 2.0, y, z)
        c.node(x + 2.5, y, z, JUMP)
    # checkpoint 2: the radar platform's rim
    c.deck(40.0, 60.0, -112.0, -88.0, 38.0, colour="#8a8e96")
    _spire(c, 50.0, -100.0, 36.8, w=14.0)
    c.node(43.0, 38.0, -100.0)
    c.checkpoint(50.0, 38.0, -100.0, "the crater field", yaw=math.pi / 4.0)
    c.power(56.0, 38.0, -108.0)
    c.node(50.0, 38.0, -90.0, JUMP)


def _radar_and_track(c: Course) -> None:
    b = c.b
    y = 38.0
    # the radar platform: its boom sweeping round, a dish on the end
    c.deck(34.0, 66.0, -84.0, -52.0, y, colour="#8a8e96", skip=("z1",))
    c.pillar(50.0, -68.0, y - 2.4, 0.0, r=3.6, colour="#5a5e66")
    boom = c.sweeper(50.0, y, -68.0, 13.5, w=1.4, h=2.4, arms=1, speed=0.85, look="radar")
    c.node(50.0, y, -82.0, WALK, haz=boom)
    c.node(41.0, y, -73.0, WALK, haz=boom)
    c.node(41.0, y, -61.0, WALK, haz=boom)
    # the rover track: a belt running at you, the oxygen tanks rolling across
    c.belt(44.0, 56.0, -52.0, -22.0, y, 0.0, -7.0, skip=("z0", "z1", "x0", "x1"))
    for z in (-44.0, -30.0):
        c.pillar(50.0, z, y - 2.4, 0.0, r=2.4, colour="#5a5e66")
    for x0, x1 in ((32.0, 44.0), (56.0, 68.0)):
        c.deck(x0, x1, -40.0, -32.0, y, colour="#8a8e96", skip=("x1",) if x0 < 44.0 else ("x0",))
    tanks = c.roller(32.0, y, -36.0, 68.0, y, -36.0, r=1.6, period=3.0, travel=1.8, look="tank")
    b.box([31.0, y + 2.6, -36.0], [2.4, 5.2, 8.6], "#5a5e66")
    b.box([32.25, y + 3.6, -36.0], [0.1, 2.6, 5.0], ORANGE, collide=False, material="neon")
    c.node(50.0, y, -54.0, WALK, haz=tanks)
    c.node(50.0, y, -26.0)
    # checkpoint 3: the launch pad's apron
    c.deck(38.0, 62.0, -22.0, 4.0, 40.0)
    for x, z in ((42.0, -18.0), (58.0, 0.0)):
        c.pillar(x, z, 40.0 - 2.4, 0.0, r=2.4, colour="#5a5e66")
    c.node(50.0, 40.0, -19.0)
    c.checkpoint(50.0, 40.0, -11.0, "the rover track")
    c.power(58.0, 40.0, -18.0)
    c.node(50.0, 40.0, 0.0, JUMP)


def _rocket(c: Course) -> None:
    b = c.b
    # the gantry: in the moon's pull again, each level more than a jump up
    c.lowg(34.0, 70.0, 0.0, 60.0, 38.0, 110.0, g=0.45)
    levels = ((46.0, 50.0, 13.0), (58.0, 60.0, 23.0), (46.0, 70.0, 34.0))
    for k, (x, y, z) in enumerate(levels):
        c.deck(x - 6.0, x + 6.0, z - 5.0, z + 5.0, y, colour="#8a8e96")
        for ex in (-1.0, 1.0):
            b.box([x + ex * 5.6, y / 2.0, z + 4.6], [0.6, y, 0.6], ORANGE)
        c.node(x, y, z - 2.0)
        c.node(x, y, z + 2.5, JUMP)
    # the rocket itself, its hatch platform the finish
    rx, rz = 50.0, 62.0
    b.cyl([rx, 50.0, rz], [12.0, 100.0, 12.0], WHITE)
    for k in range(4):
        b.cyl([rx, 14.0 + k * 22.0, rz], [12.3, 2.0, 12.3], ORANGE if k % 2 else "#2a2a32", collide=False)
    b.cone([rx, 108.0, rz], [12.0, 16.0, 12.0], ORANGE)
    for a in range(4):
        ang = a * math.pi / 2.0 + math.pi / 4.0
        b.box([rx + math.cos(ang) * 7.4, 8.0, rz + math.sin(ang) * 7.4], [3.4, 16.0, 0.8], ORANGE,
              r=[0.0, -ang + 0.001, 0.0])
    y = 82.0
    c.deck(40.0, 60.0, 44.0, 56.0, y, colour="#8a8e96")
    b.box([rx, y + 3.0, 56.5], [4.0, 6.0, 0.4], "#2a2e36")
    b.sphere([rx, y + 4.0, 56.3], [2.0, 2.0, 0.6], "#8ad8ff", collide=False, material="glass", alpha=0.7)
    c.node(50.0, y, 46.0)
    c.checkpoint(50.0, y, 50.0, "the capsule hatch", r=7.0, finish=True)
    c.node(50.0, y, 51.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(1969)
    b.void = True
    b.kill_y = -60.0
    _moonscape(b, rng)
    c = Course(b, THEME)
    _hangar_and_corridor(c)
    _craters(c)
    _radar_and_track(c)
    _rocket(c)
    b.camera(-170.0, 50.0, -150.0, -100.0, 22.0, -100.0)
    b.camera(-40.0, 80.0, -160.0, -10.0, 30.0, -100.0)
    b.camera(100.0, 80.0, -60.0, 50.0, 40.0, -50.0)
    b.camera(-20.0, 110.0, 30.0, 50.0, 70.0, 40.0)
    b.landmark(-104.0, -100.0, "the security corridor")
    b.landmark(-68.0, -100.0, "the airlock")
    b.landmark(-4.0, -100.0, "the crater field")
    b.landmark(50.0, -68.0, "the radar boom")
    b.landmark(50.0, -36.0, "the rover track")
    b.landmark(50.0, 30.0, "the gantry")
    b.landmark(50.0, 62.0, "the rocket")
    c.done(fall_y=10.0, twist="gravity_off", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#8ad8ff")
