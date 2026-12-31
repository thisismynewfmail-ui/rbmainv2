"""A throwaway course: every machine in turn."""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea
from .common import JUMP, WALK, Course

HALF = (220.0, 130.0)
SKY = {"top": "#4a6ab8", "horizon": "#f4dcc0", "sun": [0.4, 0.7, 0.3], "clouds": 0.4, "tint": "#fff4e8"}
AMBIENT = "#d8d0c8"
GROUND = "#8a7a6a"
FOG = 900.0
THEME = {"deck": "#c89a62", "trim": "#7a3a2a", "trim_m": "", "under": "#a87a48", "post": "#6a4a30",
         "stone_a": "#e8c890", "stone_b": "#d8a868", "rail": "#7a3a2a", "arch": "#a83a2a", "finish": "#e8b830",
         "glow": "#ffe8a0", "pad": "#ff8a5a", "boost": "#ffb020", "belt": "#8a5a3a", "roller": "#5a5e66",
         "hub": "#5a5e66", "start": "#f4ecd8", "gate": "#ffb020", "look": "", "ring": "#e8b830", "grate": "#6a6e76"}


def build(b: ArenaArea) -> None:
    b.void = True
    b.kill_y = -60.0
    c = Course(b, THEME)
    b.rig("ss_cloudsea", 0.0, -20.0, 0.0, w=940.0, d=880.0, n=90, wind=[1.6, 0.6], colour="#ffffff",
          shade="#c8d8e8", size=1.4)
    b.rig("ss_balloons", 0.0, 60.0, -60.0, n=6, r=200.0)
    c.start(-190.0, 40.0, 0.0, math.pi / 2.0, width=26.0, depth=18.0)
    c.deck(-181.0, -172.0, -6.0, 6.0, 40.0, skip=("x0",))
    c.node(-184.0, 40.0, 0.0)
    # 1 a mover
    c.mover([(-167.8, 40.0, 0.0), (-139.8, 40.0, 0.0)], size=(8.0, 8.0), speed=9.0, dwell=1.6)
    c.deck(-135.6, -122.0, -6.0, 6.0, 40.0)
    c.node(-133.0, 40.0, 0.0)
    # 2 the slats, a shuttle across them
    sl = c.slats(-122.0, -94.0, -6.0, 6.0, 40.0, n=7)
    c.deck(-94.0, -80.0, -6.0, 6.0, 40.0)
    c.node(-90.0, 40.0, 0.0)
    c.checkpoint(-87.0, 40.0, 0.0, "the slats", yaw=math.pi / 2.0, r=5.0)
    # 3 the drawers
    b.box([-70.5, 47.0, 5.0], [19.0, 18.0, 6.0], "#8a6a4a")
    c.node(-82.0, 40.0, -1.0, JUMP)
    c.drawers([(-76.0, 43.5, -0.6), (-69.0, 47.0, -0.6), (-62.0, 50.5, -0.6)], out=(0.0, -1.0))
    c.deck(-57.0, -44.0, -7.0, 7.0, 53.0)
    c.node(-54.0, 53.0, 0.0)
    # 4 a spout
    c.spout(-49.0, 53.0, 0.0, rise=16.0)
    c.deck(-44.0, -10.0, -7.0, 7.0, 67.0, skip=("x1",))
    # 5 the gaze
    g = c.gaze(-38.0, -14.0, -8.0, 8.0, 67.0, eyes=[(-26.0, 84.0, -20.0, 0.0)])
    c.node(-41.0, 67.0, 0.0, m=g)
    c.node(-12.0, 67.0, 0.0)
    c.checkpoint(-12.0, 67.0, 0.0, "the owl", yaw=math.pi / 2.0, r=5.0)
    # 6 the walls
    c.walls(-5.0, 30.0, -9.0, 9.0, 67.0,
            cuts=[[(-8.0, -2.0)], [(2.0, 8.0)], [(-3.0, 3.0)], [(-8.0, -3.5), (3.5, 8.0)], [(-9.0, 9.0, 3.0, 13.0)]],
            height=13.0)
    c.deck(-10.0, 34.0, -9.0, 9.0, 67.0, skip=("x0", "x1"))
    c.deck(34.0, 46.0, -9.0, 9.0, 67.0, skip=("x0",))
    c.node(33.6, 67.0, 0.0)
    c.checkpoint(39.0, 67.0, 0.0, "the walls", yaw=math.pi / 2.0, r=5.0)
    c.node(39.0, 67.0, 0.0)
    # 7 the orbs
    c.orbs((44.5, 67.0, 0.0), [(54.0, 75.0, 0.0), (74.0, 78.0, 8.0), (94.0, 76.0, 0.0)], (110.0, 66.0, 0.0))
    c.deck(102.0, 122.0, -8.0, 8.0, 66.0)
    c.node(110.0, 66.0, 0.0)
    # 8 the current
    c.current((120.5, 66.0, 0.0), [(130.0, 72.0, 0.0), (146.0, 76.0, 20.0), (146.0, 70.0, 48.0), (126.0, 64.0, 66.0)],
              (108.0, 56.0, 70.0))
    c.deck(94.0, 116.0, 60.0, 80.0, 56.0, skip=("x0",))
    c.node(107.0, 56.0, 70.0)
    c.checkpoint(104.0, 56.0, 70.0, "the stream", yaw=-math.pi / 2.0, r=5.0)
    # 9 a magnet over a narrow way
    mg = c.magnet(78.0, 56.0, 82.0, r=18.0, force=15.0)
    c.deck(62.0, 94.0, 66.5, 73.5, 56.0, skip=("x0", "x1"))
    b.box([78.0, 58.0, 82.0], [4.0, 6.0, 2.0], "#c83a2a")
    b.box([78.0, 54.4, 82.0], [6.0, 1.2, 4.0], "#8a8a92")
    c.node(97.0, 56.0, 70.0, m=mg)
    c.deck(46.0, 62.0, 62.0, 78.0, 56.0, skip=("x1",))
    c.node(58.0, 56.0, 70.0)
    # 10 the climb
    c.climb(46.0, 70.0, 56.0, 72.0, "x+", width=6.0, wall=4.0)
    c.deck(20.0, 42.0, 62.0, 78.0, 72.0, skip=("x1",))
    c.node(38.0, 72.0, 70.0)
    c.checkpoint(34.0, 72.0, 70.0, "the strip", yaw=-math.pi / 2.0, r=5.0)
    # 11 the glider
    c.glider(22.5, 72.0, 70.0, (-44.0, 48.0, 70.0))
    c.deck(-56.0, -32.0, 58.0, 84.0, 48.0, skip=("x0",))
    c.node(-46.0, 48.0, 70.0)
    c.checkpoint(-48.0, 48.0, 70.0, "the landing", yaw=-math.pi / 2.0, r=5.0)
    # 12 the memory path
    c.memory(-90.8, 59.8, 48.0, along=6, across=4, axis="x", run=-1)
    c.deck(-106.0, -91.0, 58.0, 84.0, 48.0, skip=("x0",))
    c.node(-95.0, 48.0, 71.0)
    c.checkpoint(-98.0, 48.0, 71.0, "the pattern", yaw=-math.pi / 2.0, r=5.0)
    # 13 the stamps, and the course's own shuttle
    st = c.stamps([(-112.0, 71.0), (-122.0, 71.0), (-132.0, 71.0)], 48.0, size=(6.0, 9.0), every=1.6)
    c.deck(-138.0, -106.0, 66.0, 76.0, 48.0, skip=("x0", "x1"))
    c.node(-104.0, 48.0, 71.0, m=st)
    c.node(-117.0, 48.0, 71.0, m=st)
    c.node(-127.0, 48.0, 71.0, m=st)
    c.node(-137.0, 48.0, 71.0)
    sh = c.machine("loom_shuttle", a=b.at(-142.0, 50.0, 60.0), b=b.at(-142.0, 50.0, 82.0), r=2.2, period=2.0, shot=0.7)
    c.deck(-162.0, -138.0, 60.0, 82.0, 48.0, skip=("x1",))
    c.node(-138.0, 48.0, 71.0, m=sh)
    c.node(-150.0, 48.0, 71.0)
    c.checkpoint(-152.0, 48.0, 71.0, "the finish", yaw=-math.pi / 2.0, r=7.0, finish=True)
    c.node(-152.5, 48.0, 71.0)
    for x, y, z in ((-128.0, 40.0, -4.0), (-84.0, 40.0, 4.0), (40.0, 67.0, -6.0), (100.0, 56.0, 64.0)):
        c.power(x, y, z)
    b.camera(-196.0, 62.0, 34.0, -140.0, 40.0, 0.0)
    b.camera(-110.0, 66.0, 34.0, -70.0, 44.0, 0.0)
    b.camera(-50.0, 92.0, 36.0, -10.0, 66.0, 0.0)
    b.camera(60.0, 96.0, -40.0, 90.0, 70.0, 10.0)
    b.camera(60.0, 86.0, 120.0, 70.0, 58.0, 70.0)
    b.camera(-60.0, 80.0, 120.0, -100.0, 48.0, 70.0)
    for name, x, z in (("the gate", -184.0, 0.0), ("the slats", -108.0, 0.0), ("the walls", 14.0, 0.0),
                       ("the stream", 140.0, 30.0), ("the strip", 40.0, 70.0), ("the pattern", -74.0, 70.0)):
        b.landmark(x, z, name)
    c.done(fall_y=10.0, twist="overtime", twist_every=[30.0, 40.0], twist_for=12.0, warn=3.0, round_seconds=240.0,
           accent="#a83a2a", twist_rates={"hammer": 1.35, "beat": 1.3, "laser": 1.3}, twist_fx={"speed": 1.1},
           twist_text={"warn": "THE BELL IS RINGING", "warnSub": "The weaver looks at the clock...", "on": "OVERTIME!",
                       "onSub": "The whole loom runs faster, and so do you", "off": "The shift is over",
                       "colour": "#ffb35a", "chip": "OVERTIME"})
