"""Penguin Station Zero -- a research hut on the ice.

Plan (north is -z)::

    z -80  ice cliffs
    z -36  +-- the bunk room --+-- the galley --+
    z -12  +------- door -----------  door -----+      the garage (pen)
    z   0        the yard, drums, flags                x 34..62, z -20..6
    z  40  the terraces down to the shore

The twist is the huddle (app/game/worlds/area_rules/prop_panic/penguins.py).
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, backdrop, flight, ground, perimeter, rect, sign_decal, slab, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, S, place, stamp
from .grounds import Spots, rig, room, skirt_ring, stepped_roof, wall_with
from .rooms import covering, pen_door, tiled

HALF = (80.0, 80.0)                          # half the playable size; the margin (16) is outside it
SKY = {"top": "#7ab8e8", "horizon": "#eaf6ff", "sun": [0.5, 0.35, 0.6], "clouds": 0.4, "tint": "#f4fbff"}
AMBIENT = "#b8c8d8"
GROUND = "#eef6fb"
FOG = 800.0

ICE, RED, WOOD, STEEL = "#dceef8", "#d8402a", "#a07a52", "#8a96a2"
T = 1.0                                      # outer walls
F, TOP = 1.2, 12.0                           # the hut's floor and its ceiling
HUT = rect(-44.0, 12.0, -36.0, -12.0)
MID = -14.0                                  # the wall between its two rooms
PEN = rect(34.0, 62.0, -20.0, 6.0)

# ------------------------------------------------ the things that belong to it
cat.extend("penguins", {
    "fish_crate": cat.thing("Crate of fish", (2.2, 1.6, 1.6), 40, [
        B(0.0, 0.0, 0.0, 2.2, 1.0, 1.6, WOOD, dec="planks"),
        B(0.0, 1.0, 0.0, 1.9, 0.1, 1.3, "#e8f4fa"),
        S(-0.4, 1.0, 0.1, 1.0, 0.4, 0.5, "#8aa0b0"), S(0.5, 1.05, -0.2, 0.9, 0.4, 0.45, "#a8bcc8"),
    ], tags=["small"]),
    "fuel_drum": cat.thing("Fuel drum", (1.8, 2.8, 1.8), 70, [
        C(0.0, 0.0, 0.0, 1.7, 2.7, 1.7, RED, m="metal"),
        C(0.0, 0.8, 0.0, 1.8, 0.16, 1.8, "#a82a1a", m="metal"), C(0.0, 1.8, 0.0, 1.8, 0.16, 1.8, "#a82a1a", m="metal"),
        C(0.5, 2.7, 0.0, 0.3, 0.1, 0.3, "#3a3a3a", m="metal"),
    ], speed=0.95, tags=["metal"]),
    "snow_globe": cat.thing("Snow globe", (1.2, 1.5, 1.2), 20, [
        C(0.0, 0.0, 0.0, 1.1, 0.4, 1.1, "#7a3a24"), S(0.0, 0.3, 0.0, 1.2, 1.2, 1.2, "#cfeaff"),
        B(0.0, 0.45, 0.0, 0.4, 0.5, 0.4, "#2a2a30"),
    ], speed=1.15, tags=["small", "table"]),
})


def _ground(b: ArenaArea, rng: random.Random) -> None:
    ground(b, GROUND, soil="#a8c0d0", material="")
    perimeter(b, 14.0, ICE, cap="#ffffff", rng=rng, ragged=16.0)
    backdrop(b, "peaks", 0.0, rng, ["#c8dcea", "#dceaf4", "#b0c8da"])
    skirt_ring(b, "#dceaf4")
    # terraces down to the shore: every tier sits on the ground, none overlap
    for i in range(3):
        slab(b, rect(-70.0, 70.0, 44.0 + i * 10.0, 54.0 + i * 10.0), 1.2 + i * 1.2, 1.2 + i * 1.2,
             ("#e4f0f8", "#d4e6f2", "#c4dcec")[i])
    covering(b, rect(-44.0, 30.0, -9.0, 8.0), 0.0, "#c8dcea")          # a trodden yard: paint, 0.04 proud


def _hut(b: ArenaArea) -> None:
    x0, x1, z0, z1 = HUT
    inner = rect(x0 + T, x1 - T, z0 + T, z1 - T)
    slab(b, HUT, F, F, STEEL)
    tiled(b, inner, F, "#b8906a", "planks", 8.0)
    doors = [(-32.0, -26.0, F, F + 8.5), (-4.0, 2.0, F, F + 8.5)]
    wall_with(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, F, TOP, RED, doors,
              [(-40.0, -35.0, F + 3.0, F + 7.0), (-22.0, -16.0, F + 3.0, F + 7.0)], out=1)
    wall_with(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, F, TOP, RED, (),
              [(-36.0, -26.0, F + 3.0, F + 7.0), (-8.0, 4.0, F + 3.0, F + 7.0)], out=-1)
    for x, out in ((x0 + T / 2.0, -1), (x1 - T / 2.0, 1)):
        wall_with(b, "z", x, T, z0, z1, F, TOP, RED, (), [(-28.0, -20.0, F + 3.0, F + 7.0)], out=out)
    wall_with(b, "z", MID, 0.6, z0 + T, z1 - T, F, TOP, "#e8dcc8", [(-26.0, -20.0, F, F + 8.5)], ())
    slab(b, inner, TOP + 0.6, 0.6, "#5a6470")
    stepped_roof(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), TOP + 0.6, "#ffffff", tiers_n=3, rise=1.4)
    for a, c in ((-33.0, -25.0), (-5.0, 3.0)):
        flight(b, "z", z1 + 2.4, z1, a, c, 0.0, F, STEEL, fill=0.0)
    wall_sign(b, -10.0, 10.0, z1 + 0.35, 10.0, 1.6, sign_decal("STATION ZERO", RED, "#ffffff", 6.2), "z+", RED)
    # the bunk room, the galley: fixed furniture (stamp) and things to be (place)
    for x in (-39.0, -29.0, -20.0):
        stamp(b, fx.bed("#3a6ab0", 6.0, 9.0), x, z0 + T + 4.8, F)
    stamp(b, fx.counter(12.0), 0.0, z0 + T + 1.8, F)
    stamp(b, fx.table(8.0, 4.0), -4.0, -22.0, F)
    for x, z, key, y, q in ((-41.0, -15.0, "armchair", F, 1), (-34.0, -23.0, "fuel_drum", F, 0),
                            (-24.0, -15.0, "footstool", F, 0), (-17.0, -23.5, "space_helmet", F, 0),
                            (-4.0, -22.0, "snow_globe", F + fx.TABLE_TOP, 0), (-2.0, -22.4, "teapot", F + fx.TABLE_TOP, 0),
                            (3.0, -34.0, "fish_crate", F + fx.COUNTER_TOP, 0), (-3.0, -34.0, "stock_pot", F + fx.COUNTER_TOP, 0),
                            (-4.0, -18.4, "dining_chair", F, 2), (8.0, -16.0, "bin", F, 0), (-11.0, -33.0, "log_basket", F, 0)):
        place(b, key, x, z, y, q)


def _yard(b: ArenaArea, rng: random.Random) -> None:
    for x, z, key, q in ((-50.0, -20.0, "fuel_drum", 0), (-52.5, -18.0, "fuel_drum", 0), (-60.0, 20.0, "fish_crate", 1),
                         (20.0, 16.0, "fish_crate", 0), (24.0, -30.0, "box_pallet", 0), (-20.0, 24.0, "beacon", 0),
                         (50.0, 24.0, "spare_tyre", 0), (10.0, 30.0, "traffic_cone", 0), (-36.0, 30.0, "oars", 0),
                         (64.0, -50.0, "satellite_model", 0), (-64.0, -56.0, "lifebuoy", 0)):
        place(b, key, x, z, 0.0, q)
    for i, (x, z) in enumerate(((-40.0, 49.0), (0.0, 59.0), (40.0, 69.0))):
        place(b, ("lawn_flamingo", "treasure_chest", "fish_crate")[i], x, z, 1.2 + i * 1.2)
    # live props (what the twist may pick up): drawn by the client, one box to walk into
    for x, z in ((-8.0, 14.0), (0.0, 18.0), (-30.0, 6.0)):
        place(b, "snow_globe", x, z, 0.0, live=True)


def _pen(b: ArenaArea) -> None:
    x0, x1, z0, z1 = PEN
    slab(b, rect(x0 + T, x1 - T, z0 + T, z1 - T), 0.4, 0.4, STEEL)
    wall_with(b, "x", z1 - T / 2.0, T, x0 + T, x1 - T, 0.0, TOP, "#4a6a8a", [(45.0, 51.0, 0.4, 9.4)], ())
    wall_with(b, "x", z0 + T / 2.0, T, x0 + T, x1 - T, 0.0, TOP, "#4a6a8a", (), ())
    for x in (x0 + T / 2.0, x1 - T / 2.0):
        wall_with(b, "z", x, T, z0, z1, 0.0, TOP, "#4a6a8a", (), ())
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), TOP + 0.8, 0.8, "#ffffff")
    pen_door(b, "x", z1 - T / 2.0, 45.0, 51.0, 0.4, 9.4, T, "#c8a030")      # the only way out


def _rigs(b: ArenaArea) -> None:
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="snow", wind=[0.7, 0.2])
    rig(b, "pp_birds", 0.0, 40.0, 30.0, bird="gull", n=5, r=34.0)
    rig(b, "pp_smoke", -30.0, TOP + 6.0, -24.0, n=6)
    rig(b, "penguins_flag", 24.0, 0.0, 0.0, h=16.0)


def _meta(b: ArenaArea) -> None:
    # the rooms the rules know by name: their inner walls, the heights feet are at in them, a place to stand
    room(b, "the bunk room", rect(-43.0, MID - 0.3, -35.0, -13.0), F, F + 8.0, (-30.0, F, -18.0))
    room(b, "the galley", rect(MID + 0.3, 11.0, -35.0, -13.0), F, F + 8.0, (2.0, F, -28.0))
    for x, y, z in ((-30.0, F, -18.0), (4.0, F, -18.0), (-20.0, 0.0, 0.0), (10.0, 0.0, 10.0), (-50.0, 0.0, 10.0),
                    (-10.0, 0.0, 34.0), (30.0, 0.0, 34.0), (-60.0, 0.0, -40.0), (20.0, 0.0, -50.0)):
        b.team_spawn("props", x, y + 0.6, z, yaw=math.pi)                    # the hiders (8 or more)
    for x in (40.0, 45.0, 51.0, 56.0):
        for z in (-14.0, -7.0):
            b.team_spawn("hunters", x, 1.0, z, yaw=0.0)                      # the seekers, in the pen
    b.mark("pen", 48.0, 1.0, -8.0, r=12.0)
    spots = Spots(b)
    for level, x, z in ((F, -24.5, -20.0), (F, -36.0, -16.0), (F, 8.0, -22.0), (F, -10.0, -28.0), (F, 2.0, -16.0),
                        (0.0, -56.0, -24.0), (0.0, -48.0, 0.0), (0.0, -20.0, 18.0), (0.0, 16.0, 22.0), (0.0, 26.0, -36.0),
                        (0.0, 70.0, -40.0), (0.0, 70.0, 20.0), (0.0, -70.0, 30.0), (0.0, -20.0, -50.0), (0.0, 40.0, -50.0),
                        (1.2, -60.0, 49.0), (1.2, 10.0, 49.0), (2.4, -20.0, 59.0), (2.4, 50.0, 59.0), (3.6, 0.0, 69.0),
                        (3.6, -50.0, 69.0), (0.0, -30.0, 38.0), (0.0, 60.0, 34.0), (0.0, -72.0, -10.0)):
        spots.mark("hide", level, x, z)                                      # where the bots hide
    for level, x, z, name in ((F, -28.0, -18.0, "the bunk room"), (F, 0.0, -18.0, "the galley"), (0.0, -14.0, 6.0, "the yard"),
                              (0.0, -58.0, -6.0, "the drums"), (0.0, 0.0, -52.0, "the back of the hut"), (0.0, 48.0, 20.0, "the garage"),
                              (1.2, -30.0, 49.0, "the first terrace"), (3.6, 30.0, 69.0, "the shore")):
        spots.mark("search", level, x, z, name=name)                         # where they look
        b.landmark(x, z, name)
    b.camera(30.0, 26.0, 40.0, -14.0, 4.0, -14.0)
    b.camera(-60.0, 18.0, 36.0, 0.0, 4.0, 0.0)
    b.camera(-40.0, 9.0, -14.6, -26.0, 4.0, -30.0)
    b.extra.update({"accent": RED, "twist": "huddle", "pen_key": "pen", "round_seconds": 200.0,
                    "rookery": b.at(-10.0, 0.0, 26.0)})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1911)
    _ground(b, rng)
    _hut(b)
    _yard(b, rng)
    _pen(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "footstool")               # last: the starter is something plain, small and common
