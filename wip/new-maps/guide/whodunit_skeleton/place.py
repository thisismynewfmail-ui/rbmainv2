"""The Clay House -- a potter's house on a walled yard.

Layout (north is -z; the house stands on a plinth, its floor at 1)::

    z -16 ..  16  THE HOUSE, x -24 .. 24: the parlour (W, the front door in
                  its south wall), the workshop (NE, the back door) and the
                  kitchen (SE), a door from each to each -- so no room is cut
                  off by one door shut.  Under the parlour the cellar (-6): a
                  stair down along its west wall, a trapdoor over it.
    all round     the yard (S), the back lane (N), the well (W), the gate (E)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, backdrop, carve, flight, ground, perimeter, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import stamp
from .common import Walls, candelabra, paint_room, rail, rig, room, stair

HALF = (60.0, 48.0)                        # the playable half-sizes (x, z)
SKY = {"top": "#141a30", "horizon": "#4a4a6a", "sun": [0.4, 0.5, -0.3], "clouds": 0.5, "tint": "#c8c8ff"}
AMBIENT = "#7a7488"
GROUND = "#6a6458"
FOG = 600.0

STONE, PLASTER, OAK, CLAY = "#8a8478", "#d8ccb0", "#5a3a24", "#a8744a"
T, P = 1.0, 0.6                            # an outer wall, a partition
H = P / 2.0
GF, UG, TOP = 1.0, -6.0, 12.0              # the floor, the cellar's, the ceiling's underside
HX, HZ = 24.0, 16.0
CELLAR = (-23.0, -3.0, -11.0, 11.0)
STEPS = (-23.0, -17.0, -7.0, 0.0)          # the cellar stair: lane x0, x1; top z, foot z
WELL = (STEPS[0], STEPS[1], STEPS[2], STEPS[3] + 4.0)       # its opening, with headroom
TRAP = (-11.0, -5.0, 2.0, 8.0)             # the trapdoor in the parlour floor
MID = (7.0, 12.6)                          # the door from the parlour to the kitchen


def _door(a: float, c: float):
    """A doorway from a to c along its wall: never under 5.4 wide, 7.6 high."""
    return (a, c, GF, GF + 7.6, "door")


def _walls() -> Walls:
    w = Walls(OAK, OAK)
    w.proud = 0.08
    w.add("x", HZ - T / 2.0, -HX, HX, GF, TOP, STONE, [_door(-12.0, -6.4)], t=T, out=1)
    w.add("x", -HZ + T / 2.0, -HX, HX, GF, TOP, STONE, [_door(8.0, 13.6)], t=T, out=-1)
    w.add("z", HX - T / 2.0, -HZ + T, HZ - T, GF, TOP, STONE, [(6.0, 9.0, 4.0, 8.0, "win")], t=T, out=1)
    w.add("z", -HX + T / 2.0, -HZ + T, HZ - T, GF, TOP, STONE, [], t=T, out=-1)
    w.add("z", 0.0, -HZ + T, HZ - T, GF, TOP, PLASTER, [_door(-12.0, -6.4), _door(*MID)])
    w.add("x", 0.0, H, HX - T, GF, TOP, PLASTER, [_door(14.0, 19.6)])
    return w


def _house(b: ArenaArea) -> None:
    walls = _walls()
    walls.build(b)
    # the plinth, open over the stair and the trapdoor; the cellar's floor; the roof
    for piece in carve((-HX, HX, -HZ, HZ), [WELL, TRAP]):
        slab(b, piece, GF, GF, STONE)
    slab(b, CELLAR, UG, 1.0, "#5a5246")
    slab(b, (-HX - 0.5, HX + 0.5, -HZ - 0.5, HZ + 0.5), TOP + 0.6, 0.6, "#7a3a2a")
    flight(b, "z", STEPS[3], STEPS[2], STEPS[0], STEPS[1], UG, GF, STONE, fill=UG)
    rail(b, "z", STEPS[1] + 0.3, WELL[2], WELL[3] + 0.6, GF, OAK, screen=2.6)
    rail(b, "x", WELL[3] + 0.3, -HX + T, STEPS[1], GF, OAK, screen=2.6)
    paint_room(b, walls, (-HX + T, -H, -HZ + T, HZ - T), GF, TOP, "#c8a888", floor="#8a6a4a", decal="planks",
               ceil="#e8dcc8", floor_skip=[WELL, TRAP])
    paint_room(b, walls, (H, HX - T, -HZ + T, -H), GF, TOP, "#b8b0a0", floor="#7a7468", decal="tiles", ceil="#e8dcc8")
    paint_room(b, walls, (H, HX - T, H, HZ - T), GF, TOP, "#d8c890", floor="#a85a3a", decal="tiles", ceil="#e8dcc8")


def _furnish(b: ArenaArea):
    """A table with a candelabra on it, a bookcase, the potter's bench, the
    range -- and the wicks, for the flames."""
    wicks = []
    for x, z, y in ((-5.0, -4.0, GF), (18.0, 11.0, GF)):
        stamp(b, fx.table(5.0, 2.6, OAK, OAK), x, z, y, 0)
        stamp(b, candelabra(), x, z, y + 3.0)
        wicks += [(x + dx, y + 3.0 + h, z) for dx, h in ((-0.5, 2.1), (0.0, 2.3), (0.5, 2.1))]
    stamp(b, fx.bookcase(6.0, 8.0, 1.6, OAK), -9.0, -HZ + T + 0.9, GF, 0)
    b.box([20.0, GF + 1.5, -12.0], [4.0, 3.0, 4.0], OAK)
    b.box([4.0, GF + 1.6, HZ - T - 1.4], [6.0, 3.2, 2.6], "#4a4440")
    b.cyl([-40.0, 1.5, 8.0], [6.0, 3.0, 6.0], STONE)            # the well
    return wicks


def _solids(b: ArenaArea) -> None:
    """What comes and goes.  A floor starts on (the bots' graph has to know
    it is there); something that comes down across a door starts off."""
    with b.detached() as parts:
        part = b.box([(TRAP[0] + TRAP[1]) / 2.0, GF - 0.3, (TRAP[2] + TRAP[3]) / 2.0], [6.0, 0.6, 6.0], OAK, decal="planks")
        part["dw"] = 1
    b.dynamic("trap", parts, on=True, group="traps")
    with b.detached() as parts:
        b.box([0.0, GF + 3.8, (MID[0] + MID[1]) / 2.0], [1.6, 7.6, MID[1] - MID[0]], CLAY)
    b.dynamic("clay_mid", parts, on=False, group="doors")


def _rigs(b: ArenaArea, wicks) -> None:
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=wicks)
    rig(b, "wd_npc", 12.0, GF, -11.4, math.pi, act="work", style="sew", look="worker", seat=1.4, bench=1, top=3.0, seed=1)
    rig(b, "wd_npc", 4.0, GF, 10.6, 0.0, act="stir", look="cook", top=3.2, pot=1, seed=2)
    rig(b, "wd_walker", 0.0, 0.0, 34.0, look="porter", carry="lamp", speed=3.4, pause=3.0,
        path=[(-30.0, 0.0, 36.0), (30.0, 0.0, 36.0)])
    rig(b, "wd_smoke", 4.0, TOP + 1.0, 13.0, n=6, rise=12.0, spread=1.4, size=1.6)
    rig(b, "wd_birds", 0.0, 30.0, 0.0, n=8, r=30.0, colour="#1a1a22")
    rig(b, "MYPLACE_lamp", -40.0, 6.0, 8.0)


def _marks(b: ArenaArea) -> None:
    # the guests come in together in the yard: sixteen of them
    for i in range(8):
        b.team_spawn("start", -14.0 + i * 4.0, 0.0, 22.0, yaw=math.pi)
        b.team_spawn("start", -14.0 + i * 4.0, 0.0, 30.0, yaw=math.pi)
    # every room: its name, a roam mark in the middle, its clue spots
    room(b, "the parlour", -8.0, GF, -8.0, [(-4.0, -12.0), (-14.0, 12.0)], snap=True)
    room(b, "the workshop", 12.0, GF, -6.0, [(4.0, -12.0), (21.0, -4.0)], snap=True)
    room(b, "the kitchen", 12.0, GF, 6.0, [(4.0, 4.0), (21.0, 5.0)], snap=True)
    room(b, "the cellar", -8.0, UG, -6.0, [(-6.0, 8.0), (-14.0, -8.0)], snap=True)
    room(b, "the yard", 0.0, 0.0, 36.0, [(40.0, 36.0), (-34.0, 36.0), (20.0, 42.0)], snap=True)
    room(b, "the back lane", 0.0, 0.0, -30.0, [(-40.0, -34.0), (40.0, -34.0)], snap=True)
    room(b, "the gate", 44.0, 0.0, 0.0, [(52.0, 12.0)], snap=True)
    room(b, "the well", -46.0, 0.0, 0.0, [(-52.0, -12.0)], snap=True)
    # both ends of every staircase
    x = (STEPS[0] + STEPS[1]) / 2.0
    stair(b, (x, UG, STEPS[3] + 1.8), (x, GF, STEPS[2] - 2.0))
    # marks of the twist's own: the golem's round of the house
    ring = [(-34.0, -26.0), (34.0, -26.0), (34.0, 26.0), (-34.0, 26.0)]
    for i, (gx, gz) in enumerate(ring):
        b.mark("walk", gx, 0.0, gz, i=i, to=[(i + 1) % 4])
    # the shots a spectator sees with nobody to follow
    b.camera(-50.0, 40.0, 60.0, 0.0, 4.0, 0.0)
    b.camera(-3.0, GF + 9.0, 13.0, -14.0, GF + 2.0, -8.0)
    b.extra.update({"accent": "#a8744a", "twist": "MYTWIST", "round_seconds": 185.0})


def build(b: ArenaArea) -> None:
    rng = random.Random(1590)
    ground(b, GROUND, soil="#4a4238", material="", studs=False, holes=[CELLAR])
    perimeter(b, 22.0, STONE, rng=rng, ragged=5.0)
    _house(b)
    wicks = _furnish(b)
    _solids(b)
    _rigs(b, wicks)
    _marks(b)
    backdrop(b, "hills", -4.0, rng, colours=["#2a3a3a", "#3a4a44", "#2e3040"], depth=60.0)
