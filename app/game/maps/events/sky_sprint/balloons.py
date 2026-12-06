"""Balloon Fiesta: sunrise over a canyon of red mesas, the sky filling with
hot-air balloons -- and the course strung between them.

From the launch mesa the course hops the baskets of three tethered
balloons to the first checkpoint, rides a burner's updraft up to a basket
high over the canyon, crosses a rope bridge in the gusts, dodges the
burners firing across the flame basket, rides a second updraft to the
next rope bridge, and the last burner's column up to the crown of the
grand balloon, where the finish is.

The twist: **FULL BURN** -- the burners roar: the updrafts lift harder and
the flames fire twice as often.

    start (-140,20,-100) -> baskets (-117,22) (-99,24) (-81,26) -> CP1 the mesa (-58,26,-100)
    updraft (-50,-100) up to 50 -> rope bridge (x -28..8) -> flame basket -> CP2 (30,50,-100)
    basket (30,52,-74) -> updraft up to 78 -> rope bridge (z -52..-16) -> CP3 (30,78,-6)
    updraft (30,3) up to 102 -> FINISH the grand balloon's crown (30,102,26)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea
from .common import JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#4a7ad8", "horizon": "#ffb87a", "sun": [0.7, 0.18, 0.4], "clouds": 0.4, "tint": "#ffe0b8"}
AMBIENT = "#d8b8a0"
GROUND = "#c8844a"
FOG = 820.0

THEME = {
    "deck": "#c89a5a", "trim": "#e8302a", "under": "#7a5a3a", "post": "#8a5a3a",
    "stone_a": "#c8643a", "stone_b": "#b8542a", "rail": "#d8b878", "arch": "#7a3a2a",
    "finish": "#ffd23a", "glow": "#ffd88a", "pad": "#ffb84a", "boost": "#ffd88a",
    "belt": "#5a3a2a", "roller": "#a8a8a8", "hub": "#8a8a92", "start": "#b8643a",
    "gate": "#ffd23a", "look": "burner", "grate": "#3a3a42",
}
ROCK = "#b8542a"
ROCK_DARK = "#8a3a1e"
WICKER = "#c89a5a"
SAND = "#e0a868"
STRIPES = (("#e8302a", "#ffd23a"), ("#2a8ae8", "#f4f0e8"), ("#3ac85a", "#ffd23a"), ("#ff5ab8", "#ffffff"),
           ("#ff8a2a", "#2a3a8a"), ("#8a3ac8", "#ffd23a"))


def _canyon(b: ArenaArea, rng: random.Random) -> None:
    """The canyon far below: sand and scrub, a river winding through, red
    mesas standing up out of it in strata, the far walls."""
    b.box([0.0, -0.5, 0.0], [900.0, 1.0, 900.0], SAND)
    for k in range(9):
        x = -420.0 + k * 105.0
        b.box([x, 0.08 + (k % 2) * 0.01, math.sin(k * 0.9) * 60.0], [112.0, 0.12, 26.0], "#3a8ac8", collide=False,
              r=[0.0, 0.3 * math.sin(k), 0.0], material="glass", alpha=0.85)
    for k in range(34):
        x, z = rng.uniform(-400.0, 400.0), rng.uniform(-400.0, 400.0)
        if abs(x) < 170.0 and abs(z) < 150.0 and rng.random() < 0.7:
            continue
        w, h = rng.uniform(24.0, 70.0), rng.uniform(20.0, 70.0)
        d = w * rng.uniform(0.6, 1.2)
        b.box([x, h / 2.0, z], [w, h, d], ROCK if k % 2 else "#c8643a")
        b.box([x, h * 0.35, z], [w + 1.0, h * 0.06, d + 1.0], ROCK_DARK)
        b.box([x, h * 0.7, z], [w + 0.6, h * 0.05, d + 0.6], "#d8784a")
        b.box([x, h + 1.0, z], [w * 0.8, 2.0, d * 0.8], "#c8743a")
    for k in range(60):
        x, z = rng.uniform(-380.0, 380.0), rng.uniform(-380.0, 380.0)
        h = rng.uniform(4.0, 9.0)
        b.cyl([x, h / 2.0, z], [1.2, h, 1.2], "#3a7a3a")
        b.cyl([x + 1.2, h * 0.6, z], [0.9, h * 0.35, 0.9], "#3a7a3a")
    for k in range(18):
        a = k / 18.0 * math.tau
        d = rng.uniform(360.0, 420.0)
        b.box([math.cos(a) * d, 60.0, math.sin(a) * d], [110.0, 120.0, 40.0], ROCK if k % 2 else ROCK_DARK,
              r=[0.0, -a + 0.001, 0.0])


def _mesa(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, skip=()) -> None:
    """A mesa's flat top, the deck, with its column of strata down to the
    canyon floor."""
    c.deck(x0, x1, z0, z1, y, colour="#d8784a", skip=skip)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    w, d = x1 - x0, z1 - z0
    top = y - 2.4
    c.b.box([cx, top / 2.0, cz], [w - 4.0, top, d - 4.0], ROCK)
    for k, f in enumerate((0.25, 0.5, 0.75)):
        c.b.box([cx, top * f, cz], [w - 3.4, 1.2, d - 3.4], (ROCK_DARK, "#d8784a", ROCK_DARK)[k])


def _balloon(c: Course, x: float, y: float, z: float, k: int, w: float = 10.0, rise: float = 20.0,
             skip=(), rails: str = "z") -> None:
    """A basket on a tethered balloon: the wicker floor (the deck), its rim
    along the sides the line does not cross (``rails``: the z sides, or the
    x sides), the ropes up to the envelope striped in two colours."""
    b = c.b
    half = w / 2.0
    c.deck(x - half, x + half, z - half, z + half, y, colour=WICKER, skip=skip)
    # the wicker rim: a low solid wall you can step over
    for e in (-1.0, 1.0):
        if rails == "z":
            b.box([x, y + 0.45, z + e * (half - 0.3)], [w - 1.0, 0.9, 0.5], "#a87a3a")
        else:
            b.box([x + e * (half - 0.3), y + 0.45, z], [0.5, 0.9, w - 1.0], "#a87a3a")
    col = STRIPES[k % len(STRIPES)]
    ey = y + rise
    D = w * 1.7
    for ex in (-1.0, 1.0):
        for ez in (-1.0, 1.0):
            b.cyl([x + ex * (half - 0.6), (y + ey - D * 0.3) / 2.0, z + ez * (half - 0.6)],
                  [0.2, ey - D * 0.3 - y, 0.2], "#4a3a2a", collide=False)
    b.sphere([x, ey, z], [D, D * 1.1, D], col[0])
    for f in (-0.25, 0.0, 0.25):
        b.cyl([x, ey + f * D, z], [D * (1.01 if f == 0.0 else 0.92), D * 0.07, D * (1.01 if f == 0.0 else 0.92)], col[1],
              collide=False)
    b.cone([x, ey - D * 0.52, z], [D * 0.5, D * 0.3, D * 0.5], col[1], r=[math.pi, 0.0, 0.0], collide=False)
    b.cyl([x, ey + D * 0.58, z], [0.3, 2.4, 0.3], "#4a3a2a", collide=False)
    b.rig("rr_flag", x + 0.1, ey + D * 0.58 + 0.9, z, yaw=0.0, w=2.4, h=1.4, colours=list(col))


def _launch_and_baskets(c: Course) -> None:
    b = c.b
    c.start(-140.0, 20.0, -100.0, math.pi / 2.0)
    c.node(-133.0, 20.0, -100.0)
    c.node(-130.5, 20.0, -100.0, JUMP)
    for k, (x, y) in enumerate(((-117.0, 22.0), (-99.0, 24.0), (-81.0, 26.0))):
        _balloon(c, x, y, -100.0, k)
        c.node(x - 1.0, y, -100.0)
        c.node(x + 2.5, y, -100.0, JUMP)
    _mesa(c, -70.0, -42.0, -112.0, -88.0, 26.0)
    c.node(-66.0, 26.0, -100.0)
    c.checkpoint(-60.0, 26.0, -100.0, "the launch mesa", yaw=math.pi / 2.0)
    c.power(-64.0, 26.0, -108.0)
    # the first burner: a great brass burner set into the mesa, its column
    # of hot air lifting whoever walks into it up beside the high basket
    c.updraft(-52.0, -45.0, -103.5, -96.5, 26.0, 54.0, lift=24.0, look="burner")
    for ez in (-1.0, 1.0):
        b.box([-48.5, 27.0, -100.0 + ez * 4.2], [7.6, 2.0, 0.8], "#8a8a92", material="metal")
    c.node(-55.0, 26.0, -100.0)
    c.node(-48.5, 26.0, -100.0, WALK, lift=1)


def _high_basket_and_bridge(c: Course) -> None:
    b = c.b
    y = 50.0
    _balloon(c, -32.0, y, -100.0, 3, w=12.0, rise=22.0, skip=("x1",))
    c.node(-34.0, y, -100.0)
    # the rope bridge: planks four wide between the balloons, rope rails,
    # and the gusts across it
    c.deck(-26.0, 8.0, -102.0, -98.0, y, colour="#a87a4a", skip=("x0", "x1"), under=False)
    for k in range(9):
        b.box([-24.0 + k * 4.0, y - 1.25, -100.0], [0.3, 0.1, 4.4], "#6a4a2a", collide=False)
    c.rail(-25.6, -101.8, 7.6, -101.8, y, colour="#d8b878", h=1.8)
    c.rail(-25.6, -98.2, 7.6, -98.2, y, colour="#d8b878", h=1.8)
    c.zone("wind", -26.0, 8.0, -103.0, -97.0, y, dir=[0.0, 1.0], strength=11.0, period=4.2, ph=0.0)
    c.node(-24.0, y, -100.0)
    c.node(6.0, y, -100.0)
    # the flame basket: the burners fire across it on a beat
    _balloon(c, 14.0, y, -100.0, 4, w=12.0, rise=22.0, skip=("x0", "x1"))
    jets = [c.flames(9.0, 12.0, -105.6, -94.4, y, period=2.6, on=0.38, phase=0.0, h=8.0),
            c.flames(16.0, 19.0, -105.6, -94.4, y, period=2.6, on=0.38, phase=1.3, h=8.0)]
    c.node(8.5, y, -100.0, WALK, haz=jets[0])
    c.node(14.0, y, -100.0, WALK, haz=jets[1])
    c.node(21.5, y, -100.0)
    # checkpoint 2: a mesa's top, high over the canyon
    _mesa(c, 20.0, 42.0, -112.0, -88.0, y, skip=("x0",))
    c.checkpoint(30.0, y, -100.0, "the flame basket", yaw=math.pi / 4.0)
    c.power(38.0, y, -108.0)
    c.node(30.0, y, -91.0, JUMP)


def _second_climb(c: Course) -> None:
    b = c.b
    # a mesa with a burner at its heart: up its column to the next bridge
    _mesa(c, 22.0, 38.0, -82.0, -66.0, 52.0)
    c.updraft(26.5, 33.5, -77.5, -70.5, 52.0, 82.0, lift=24.0, look="burner")
    for ex in (-1.0, 1.0):
        b.box([30.0 + ex * 4.2, 53.0, -74.0], [0.8, 2.0, 7.6], "#8a8a92", material="metal")
    c.node(30.0, 52.0, -80.0)
    c.node(30.0, 52.0, -74.0, WALK, lift=1)
    y = 78.0
    _balloon(c, 30.0, y, -58.0, 5, w=12.0, rise=22.0, skip=("z1",), rails="x")
    c.node(30.0, y, -60.0)
    # the second rope bridge, the gusts along the canyon this time
    c.deck(28.0, 32.0, -52.0, -16.0, y, colour="#a87a4a", skip=("z0", "z1"), under=False)
    for k in range(9):
        b.box([30.0, y - 1.25, -50.0 + k * 4.0], [4.4, 0.1, 0.3], "#6a4a2a", collide=False)
    c.rail(28.2, -51.6, 28.2, -16.4, y, colour="#d8b878", h=1.8)
    c.rail(31.8, -51.6, 31.8, -16.4, y, colour="#d8b878", h=1.8)
    c.zone("wind", 27.0, 33.0, -52.0, -16.0, y, dir=[1.0, 0.0], strength=11.0, period=3.8, ph=1.0)
    c.node(30.0, y, -50.0)
    c.node(30.0, y, -18.0)
    # checkpoint 3: the top of the tallest mesa
    _mesa(c, 18.0, 42.0, -16.0, 10.0, y, skip=("z0",))
    c.node(30.0, y, -13.0)
    c.checkpoint(30.0, y, -6.0, "the rope bridges")
    c.power(38.0, y, -12.0)


def _grand_balloon(c: Course) -> None:
    b = c.b
    # the last burner, up beside the grand balloon
    c.updraft(26.5, 33.5, -0.5, 6.5, 78.0, 106.0, lift=26.0, look="burner")
    c.node(30.0, 78.0, -2.0)
    c.node(30.0, 78.0, 3.0, WALK, lift=1)
    y = 102.0
    c.deck(22.0, 38.0, 18.0, 34.0, y, colour="#e8302a")
    D = 40.0
    b.sphere([30.0, y - 1.2 - D * 0.4, 26.0], [D, D * 0.8, D], "#e8302a")
    for k, f in enumerate((-0.25, -0.05, 0.15)):
        b.cyl([30.0, y - 1.2 - D * 0.4 + f * D, 26.0], [D * (0.97 - abs(f) * 0.5), D * 0.06, D * (0.97 - abs(f) * 0.5)],
              ("#ffd23a", "#f4f0e8", "#ffd23a")[k], collide=False)
    b.cone([30.0, y - 1.2 - D * 0.8 - 4.0, 26.0], [D * 0.4, 8.0, D * 0.4], "#ffd23a", r=[math.pi, 0.0, 0.0],
           collide=False)
    b.box([30.0, y - 1.2 - D * 0.8 - 14.0, 26.0], [7.0, 4.0, 7.0], WICKER)
    for x in (23.0, 37.0):
        b.cyl([x, y + 4.0, 32.0], [0.4, 8.0, 0.4], "#4a3a2a")
    b.rig("pb_bunting", 23.0, y + 7.6, 32.0, q=(37.0, y + 7.6, 32.0), sag=1.2)
    c.node(30.0, y, 21.0)
    c.checkpoint(30.0, y, 26.0, "the grand balloon", r=8.0, finish=True)
    c.node(30.0, y, 27.0)


def build(b: ArenaArea) -> None:
    rng = random.Random(2024)
    b.void = True
    b.kill_y = -60.0
    _canyon(b, rng)
    c = Course(b, THEME)
    _launch_and_baskets(c)
    _high_basket_and_bridge(c)
    _second_climb(c)
    _grand_balloon(c)
    b.rig("ss_balloons", 0.0, 0.0, 0.0, n=10, r=230.0, h0=30.0, h1=150.0, seed=1.0)
    b.rig("ss_balloons", 60.0, 0.0, -40.0, n=6, r=120.0, h0=110.0, h1=190.0, seed=5.0)
    b.rig("rr_gulls", -40.0, 70.0, -60.0, r=50.0, n=4, seed=3)
    b.camera(-170.0, 50.0, -150.0, -90.0, 24.0, -100.0)
    b.camera(-60.0, 80.0, -150.0, -20.0, 48.0, -100.0)
    b.camera(90.0, 100.0, -80.0, 30.0, 70.0, -50.0)
    b.camera(-30.0, 130.0, 70.0, 30.0, 100.0, 20.0)
    b.landmark(-99.0, -100.0, "the tethered balloons")
    b.landmark(-48.0, -100.0, "the first burner")
    b.landmark(-10.0, -100.0, "the rope bridge")
    b.landmark(14.0, -100.0, "the flame basket")
    b.landmark(30.0, -74.0, "the second burner")
    b.landmark(30.0, -34.0, "the canyon bridge")
    b.landmark(30.0, 26.0, "the grand balloon")
    c.done(fall_y=10.0, twist="full_burn", twist_every=[38.0, 52.0], twist_for=12.0, warn=3.0,
           round_seconds=180.0, accent="#ffb84a")
