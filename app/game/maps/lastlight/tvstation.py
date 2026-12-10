"""WHRW Channel 6 -- the TV station on Signal Hill, the night the six
o'clock news never ended.  A thunderstorm.

Layout (north is +z)::

   z +280 .......................... the north woods ...............................
          the north steps   |   the transmitter mast and its deck, the dish farm,
                            |   the crashed news chopper on the helipad
   z  +60 ======== SIGNAL HILL: the summit (y 30) and its terraces ==================
          the old studio    |   THE STATION: newsroom, Studio A, the lobby,
          (west terraces)   |   MASTER CONTROL (the safe room)   | the car park
                            |   the hillside letters W H R W     | the water tower
   z  -50 ======= the foot of the hill, the station's sign ==========================
          the creek and its bridge, the news van in the water
          THE SIX O'CLOCK DINER            the highway            the motel
   z -280

Everybody deploys in master control, at the back of the station, under the
wall of monitors.

What makes it this place:

* **A hill in a storm.**  Five terraces up to the summit, four ways up (the
  stair-road from the south, service stairs east and west, the steps from
  the north woods); lightning finds the mast.
* **The mast.**  A lattice tower a hundred and fifty feet over the summit,
  red lights blinking all the way up; its deck is the best gun position on
  the hill, and from it you sound the Emergency Alert -- the tower's horns
  call the whole valley up the hill.
* **Behind the camera.**  The news set, the weather wall, Captain Cosmo's
  moon base, the newsroom with every set still on.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Sequence, Tuple

from .kit import (
    CONCRETE, CONCRETE_DARK, FLOOR, LAMP, STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK,
    Area, Surfaces, barrel_spot, boundary, building, car, carve, crate, deploy_pad, flight, plate,
    rect, sign_decal, slab, supply_ammo, supply_med, threshold, wall, wall_sign)
from ..relay.kit import ellipse_rects, pine, tier_stack

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#0c1020", "horizon": "#2a3246", "sun": [0.35, 0.5, -0.6],
       "clouds": 0.95, "tint": "#8a98b8"}
AMBIENT = "#4a5268"

# ----------------------------------------------------------------- palette
TURF = "#3e5a34"
TURF_HI = "#4a6a3c"
ROCK = "#5a5850"
PAVE = "#6a6c70"
TARMAC = "#34373c"
CREAM = "#d8d2c0"
NAVY = "#1e2a4a"
RED = "#d82a2a"
SIX_BLUE = "#2a5ac8"
WHITE = "#eeeee8"
BLACK = "#1a1a1e"
WATER = "#3a5a6a"
GOLD = "#e8b83a"

# ------------------------------------------------------------------- hill
TIERS = [rect(-220.0, 220.0, -50.0, 262.0), rect(-190.0, 190.0, -20.0, 250.0),
         rect(-160.0, 160.0, 10.0, 236.0), rect(-130.0, 130.0, 35.0, 222.0),
         rect(-100.0, 100.0, 60.0, 206.0)]
TOP = 30.0
STAIR_S = rect(-10.0, 10.0, -50.0, 60.0)
STAIR_E = rect(100.0, 220.0, 112.0, 126.0)
STAIR_W = rect(-220.0, -100.0, 160.0, 174.0)
STAIR_N = rect(-46.0, -34.0, 206.0, 262.0)
STATION = rect(-96.0, 24.0, 66.0, 136.0)
STATION_H = 14.0
ROOF_Y = TOP + STATION_H + 1.2
MC = rect(-36.0, 24.0, 96.0, 136.0)
DECK = rect(40.0, 82.0, 150.0, 190.0)
DECK_Y = TOP + 12.0
MAST = (61.0, 170.0)
MAST_H = 150.0
CREEK = rect(-280.0, 280.0, -112.0, -100.0)
HIGHWAY = rect(-280.0, 280.0, -236.0, -212.0)

FONT: Dict[str, List[str]] = {
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
}


def build(b: Area) -> None:
    rng = random.Random(0x6C6)
    b.extra.update({"weather": "storm", "accent": "#e83a3a"})
    s = Surfaces(b)
    _ground(b, s)
    boundary(b, 30.0, "#1e2a22", "#16201a", rng, horizon="forest")
    _hill(b, s)
    _letters(b)
    _station(b, s)
    _master_control(b)
    _studios(b)
    _roof(b)
    _mast(b, s)
    _summit(b, s, rng)
    _terraces(b, s, rng)
    _valley(b, s, rng)
    _extras(b, s, rng)
    _rigs(b)
    _zombie_spawns(b)
    for x, z, name in ((-6, 116, "master control"), (-6, 80, "the lobby"), (-64, 80, "the newsroom"),
                       (-66, 116, "Studio A"), (-40, 234, "the north steps"), (61, 170, "the mast"),
                       (61, 156, "the mast deck"), (-58, 176, "the dish farm"), (10, 172, "the helipad"),
                       (62, 96, "the car park"), (0, 0, "the stair-road"), (-146, 84, "the old studio"),
                       (175, 70, "the water tower"), (150, 180, "the east terrace"), (-150, 220, "the west terrace"),
                       (0, -14, "the hillside letters"), (0, -106, "the creek bridge"), (64, -106, "the news van"),
                       (-130, -160, "the Six O'Clock Diner"), (0, -224, "the highway"), (-190, -40, "the substation"),
                       (170, -160, "the Starlight Motel"), (-74, 196, "the generator shed"), (92, 200, "the weather mast"),
                       (-150, 120, "the relay hut"), (150, 0, "the lookout"), (-36, 110, "the roof")):
        b.landmark(float(x), float(z), name)
    b.camera(-40.0, 52.0, -60.0, 0.0, 30.0, 90.0)
    b.camera(120.0, 60.0, 236.0, 50.0, 40.0, 160.0)
    b.camera(-160.0, 18.0, -190.0, -120.0, 6.0, -150.0)
    b.camera(84.0, 50.0, 132.0, -20.0, 34.0, 110.0)


# ================================================================ ground
def _ground(b: Area, s: Surfaces) -> None:
    h = b.half + b.margin
    pieces = carve(rect(-h, h, -h, h), [CREEK, POOL])
    plate(b, pieces, 0.0, 0.6, TURF, studs=True, material="grass")
    plate(b, pieces, -0.6, 5.4, "#3a3228")
    slab(b, CREEK, -3.0, 2.4, "#3a3a30", studs=True)
    b.water(0.0, (CREEK[2] + CREEK[3]) / 2.0, CREEK[1] - CREEK[0], CREEK[3] - CREEK[2], -1.0, WATER)
    s.reserve(CREEK)


def _hill(b: Area, s: Surfaces) -> None:
    """Signal Hill: five terraces of turf over rock faces, cut through by the
    four ways up."""
    cuts = [STAIR_S, STAIR_E, STAIR_W, STAIR_N]
    for k, tier in enumerate(TIERS):
        top = 6.0 * (k + 1)
        s.reserve(tier)
        plate(b, carve(tier, cuts), top, 6.0, TURF if k % 2 else TURF_HI, studs=True, material="grass")
        # a band of rock showing in every face, a hand's depth proud
        x0, x1, z0, z1 = tier
        bands = [rect(x0 + 1.0, x1 - 1.0, z0 - 0.2, z0), rect(x0 + 1.0, x1 - 1.0, z1, z1 + 0.2),
                 rect(x0 - 0.2, x0, z0 + 1.0, z1 - 1.0), rect(x1, x1 + 0.2, z0 + 1.0, z1 - 1.0)]
        holes = [rect(c[0] - 1.0, c[1] + 1.0, c[2] - 1.0, c[3] + 1.0) for c in cuts]
        for band in bands:
            for piece in carve(band, holes):
                if piece[1] - piece[0] < 0.1 or piece[3] - piece[2] < 0.1:
                    continue
                b.box([(piece[0] + piece[1]) / 2.0, top - 3.5, (piece[2] + piece[3]) / 2.0],
                      [piece[1] - piece[0], 3.0, piece[3] - piece[2]], ROCK)
    for c in cuts:
        s.reserve(c)
    flight(b, "z", STAIR_S[2], STAIR_S[3], STAIR_S[0], STAIR_S[1], 0.0, TOP, PAVE, fill=0.0, rise=1.0)
    flight(b, "x", STAIR_E[1], STAIR_E[0], STAIR_E[2], STAIR_E[3], 0.0, TOP, CONCRETE, fill=0.0, rise=1.5)
    flight(b, "x", STAIR_W[0], STAIR_W[1], STAIR_W[2], STAIR_W[3], 0.0, TOP, CONCRETE, fill=0.0, rise=1.5)
    flight(b, "z", STAIR_N[3], STAIR_N[2], STAIR_N[0], STAIR_N[1], 0.0, TOP, "#6a665c", fill=0.0)
    # lamp posts up the stair-road, on the terraces either side of the cut
    for (z, top) in ((-35.0, 6.0), (-5.0, 12.0), (22.0, 18.0), (47.0, 24.0)):
        for x in (-12.6, 12.6):
            b.cyl([x, top + 5.0, z], [0.8, 10.0, 0.8], STEEL_DARK, material="metal")
            b.box([x - math.copysign(1.0, x), top + 10.3, z], [2.6, 0.6, 1.2], STEEL_DARK, material="metal")
            b.box([x - math.copysign(1.6, x), top + 9.95, z], [1.4, 0.1, 0.9], LAMP, material="neon", collide=False)


def _letters(b: Area) -> None:
    """W H R W on the hillside in white block letters on struts, facing the
    valley -- lit from below."""
    p, depth, base, z = 2.7, 1.2, 12.0, -12.0
    for k, ch in enumerate("WHRW"):
        x0 = (-84.0, -48.0, 16.0, 52.0)[k]
        rows = FONT[ch]
        for r, row in enumerate(rows):
            y = base + 2.0 + (len(rows) - 1 - r) * p + p / 2.0
            c = 0
            while c < len(row):
                if row[c] != "#":
                    c += 1
                    continue
                e = c
                while e < len(row) and row[e] == "#":
                    e += 1
                b.box([-(x0 + (c + e) / 2.0 * p), y, z], [(e - c) * p, p, depth], WHITE)
                c = e
        # struts behind, from the terrace up to the letter
        for sx in (0.5, 4.5):
            b.box([-(x0 + sx * p), (base + base + 2.0 + 7.0 * p) / 2.0, z + 1.2], [0.6, 2.0 + 7.0 * p, 0.6], "#8a8a86")
        # the floodlights at its foot, aimed up at it
        b.box([-(x0 + 2.5 * p), base + 0.4, z - 4.0], [2.0, 0.8, 1.4], STEEL_DARK, material="metal")
        b.box([-(x0 + 2.5 * p), base + 0.85, z - 4.0 + 0.73], [1.6, 0.6, 0.06], LAMP, material="neon", collide=False)


# =============================================================== station
def _station(b: Area, s: Surfaces) -> None:
    """The station: a long brick-and-cream block on the summit.  The lobby
    and the newsroom along the front, Studio A and master control behind."""
    x0, x1, z0, z1 = STATION
    y = TOP
    s.reserve(STATION)
    building(b, STATION, y, STATION_H, CREAM, roof_colour="#5a5c60", floor_colour="#5a5e66",
             doors={"z-": [(-8.0, 8.0, y + 10.0)], "x+": [(112.0, 124.0, y + 9.0)],
                    "x-": [(74.0, 86.0, y + 9.0), (104.0, 116.0, y + 9.0)]},
             windows={"z-": [(-90.0, -80.0, y + 3.5, y + 9.0), (-70.0, -60.0, y + 3.5, y + 9.0),
                             (-50.0, -40.0, y + 3.5, y + 9.0), (-26.0, -14.0, y + 3.0, y + 9.5),
                             (12.0, 20.0, y + 3.0, y + 9.5)]},
             glass=True, lights="#e8f0ff", parapet=1.2, parapet_gaps={"x+": [(104.0, 112.0)]})
    for side, span in (("z-", (-8.0, 8.0)), ("x+", (112.0, 124.0)), ("x-", (74.0, 86.0)), ("x-", (104.0, 116.0))):
        threshold(b, STATION, side, span, y0=y)
    # the brick plinth course all round, the canopy over the front door
    for (cx, cz, sx, sz) in (((x0 + x1) / 2.0, z0 - 0.15, x1 - x0, 0.3), ((x0 + x1) / 2.0, z1 + 0.15, x1 - x0, 0.3)):
        for (a, c, _za, _zb) in carve((cx - sx / 2.0, cx + sx / 2.0, 0.0, 1.0), [(-8.0, 8.0, 0.0, 1.0)]):
            b.box([(a + c) / 2.0, y + 1.5, cz], [c - a, 3.0, sz], "#7a4a3a")
    slab(b, rect(-12.0, 12.0, z0 - 8.0, z0), y + 11.2, 0.6, SIX_BLUE)
    for x in (-11.4, 11.4):
        b.box([x, y + 5.45, z0 - 7.4], [0.8, 10.9, 0.8], STEEL, material="metal")
    wall_sign(b, 0.0, y + 12.1, z0 - 8.0 - 0.35, 16.0, 1.8, sign_decal("WHRW  CHANNEL 6", SIX_BLUE, WHITE, 8.9),
              "z-", SIX_BLUE)
    # the station's name on the roof's front edge, lit
    for k, ch in enumerate("WHRW 6"):
        if ch == " ":
            continue
        x = -30.0 - k * 6.0
        bg = RED if ch == "6" else WHITE
        wall_sign(b, x, ROOF_Y + 1.9, z0 - 0.35, 4.8, 5.0, sign_decal(ch, bg, NAVY if ch != "6" else WHITE, 0.96),
                  "z-", bg)
    # interior walls: newsroom | lobby across the front; Studio A | master control behind
    wy0, wy1 = y, y + STATION_H
    wall(b, "x", 96.0, 1.0, x0 + 2.0, x1 - 2.0, wy0, wy1, "#c8c2b2",
         gaps=[(-72.0, -62.0, y + 9.0), (-6.0, 6.0, y + 9.5)])
    wall(b, "z", -30.0, 1.0, z0 + 2.0, 95.5, wy0, wy1, "#c8c2b2", gaps=[(76.0, 86.0, y + 9.0)])
    wall(b, "z", -36.0, 1.0, 96.5, z1 - 2.0, wy0, wy1, "#c8c2b2", gaps=[(110.0, 120.0, y + 9.0)])
    floor = y + FLOOR
    # the lobby: the reception desk, the big 6, the trophy case, the couches
    b.box([-4.0, floor + 1.8, 88.0], [16.0, 3.6, 2.4], NAVY)
    b.box([-4.0, floor + 3.8, 88.0], [16.6, 0.4, 3.0], WHITE)
    wall_sign(b, 22.0 - 0.35, y + 8.0, 80.0, 8.0, 8.0, sign_decal("6", SIX_BLUE, WHITE, 1.0), "x-", SIX_BLUE)
    b.box([16.0, floor + 3.0, 94.7], [8.0, 6.0, 1.6], "#3a3a40")
    for k in range(3):
        b.box([13.6 + k * 2.4, floor + 4.3, 94.7], [0.8, 1.6, 0.8], GOLD, material="metal")
    for (cx, cz) in ((-22.0, 72.0), (16.0, 72.0)):
        b.box([cx, floor + 0.8, cz], [8.0, 1.6, 3.0], "#8a2a2a")
        b.box([cx, floor + 1.6, cz - 1.8], [8.0, 3.2, 0.6], "#8a2a2a")
    supply_ammo(b, -22.0, floor, 90.0, "x+")
    # the newsroom: rows of desks, each with its terminal and chair
    for row in range(3):
        for col in range(4):
            dx, dz = -86.0 + col * 14.0, 74.0 + row * 7.0
            b.box([dx, floor + 1.4, dz], [8.0, 0.4, 3.0], "#9a8a6a")
            for lx in (-3.6, 3.6):
                b.box([dx + lx, floor + 0.6, dz], [0.4, 1.2, 2.6], "#5a5a5e")
            b.box([dx, floor + 2.4, dz + 0.6], [2.4, 1.8, 1.6], "#d8d4c8")
            b.box([dx + 2.2, floor + 1.9, dz - 0.6], [1.6, 0.6, 1.0], "#3a3a40")
    b.box([-82.0, y + 8.0, 95.2], [16.0, 7.0, 0.6], "#1a1c22")
    supply_med(b, -40.0, floor, 92.0 - 1.3, "z-")


def _master_control(b: Area) -> None:
    """Master control: the safe room.  The wall of monitors, the console
    under it, the racks; the pads in two rows."""
    x0, x1, z0, z1 = MC
    floor = TOP + FLOOR
    for z in (104.0, 113.0):
        for k in range(8):
            x = -29.0 + k * 6.5
            deploy_pad(b, x, z, floor, "#e83a3a", 5.0)
            b.safe_spawn(x, floor + 0.6, z, math.pi)
    b.box([-6.0, floor + 1.6, 129.5], [50.0, 3.2, 3.0], "#2a2e36")
    b.box([-6.0, floor + 3.4, 129.0], [50.6, 0.4, 3.6], "#4a4e56")
    b.box([-6.0, TOP + 8.0, 133.6], [52.0, 10.0, 0.8], "#1a1c22")
    for k in range(4):
        b.box([-34.0, floor + 4.5, 101.0 + k * 3.2], [3.0, 9.0, 2.6], "#2a2e36")
    supply_ammo(b, -29.0, floor, 123.0, "x+")
    supply_med(b, 15.0, floor, 123.0, "x-")


def _studios(b: Area) -> None:
    """Studio A: the news set and the weather wall at its east end, Captain
    Cosmo's moon base at its west end, the lighting grid over both."""
    floor = TOP + FLOOR
    # the lighting grid: pipes across the studio under the roof
    for k in range(4):
        b.box([-65.25, TOP + 12.4, 102.0 + k * 9.0], [57.5, 0.5, 0.5], STEEL_DARK, material="metal")
    # the news set: the riser, the anchor desk, the skyline backdrop
    slab(b, rect(-62.0, -40.0, 120.0, 134.0), floor + 1.0, 1.0, "#2a3a6a", studs=True)
    b.box([-51.0, floor + 1.0 + 1.6, 124.0], [14.0, 3.2, 3.0], NAVY)
    b.box([-51.0, floor + 1.0 + 3.4, 124.0], [14.6, 0.4, 3.6], "#c8ccd4")
    wall_sign(b, -51.0, floor + 1.0 + 1.6, 122.5 - 0.35, 6.0, 1.6, sign_decal("6", SIX_BLUE, WHITE, 3.75), "z-",
              SIX_BLUE)
    b.box([-51.0, TOP + 7.0, 133.6], [22.0, 12.0, 0.8], "#1e2a4a")
    for k in range(9):
        h = [4, 6, 3, 8, 5, 7, 3, 6, 4][k]
        b.box([-61.0 + k * 2.5, TOP + 1.4 + h / 2.0, 133.1], [2.0, h, 0.2], "#2a3a5a")
    # the weather wall: a green screen in a frame (the map is a rig)
    b.box([-36.7, TOP + 6.0, 104.5], [0.4, 9.0, 10.0], "#2a8a3a")
    # the studio cameras on their pedestals (the heads are rigs)
    for (cx, cz) in ((-58.0, 106.0), (-49.0, 104.0), (-40.0, 106.0)):
        b.box([cx, floor + 0.3, cz], [3.0, 0.6, 3.0], "#3a3a40")
        b.cyl([cx, floor + 2.6, cz], [0.8, 4.0, 0.8], "#5a5a62", material="metal")
    # Captain Cosmo's moon base: grey rocks, a crater, the cardboard rocket
    slab(b, rect(-94.0, -72.0, 98.0, 134.0), floor + 0.8, 0.8, "#8a8a8e", studs=True)
    for (rx, rz, sz) in ((-90.0, 102.0, 3.0), (-78.0, 104.0, 2.0), (-92.0, 128.0, 4.0), (-75.0, 130.0, 2.6)):
        b.box([rx, floor + 0.8 + sz / 2.0, rz], [sz * 1.3, sz, sz], "#6a6a70")
    b.cyl([-84.0, floor + 0.8 + 4.0, 122.0], [4.0, 8.0, 4.0], WHITE)
    b.cone([-84.0, floor + 0.8 + 8.0 + 2.0, 122.0], [4.0, 4.0, 4.0], RED)
    for dx in (-2.6, 2.6):
        b.box([-84.0 + dx, floor + 0.8 + 1.5, 122.0], [1.4, 3.0, 3.0], RED)
    b.box([-83.0, TOP + 8.0, 133.9], [22.0, 12.0, 0.2], "#0a0a18")
    wall_sign(b, -83.0, TOP + 12.4, 133.8 - 0.35, 14.0, 1.8, sign_decal("CAPTAIN COSMO", "#0a0a18", "#e8d83a", 7.8),
              "z-", "#0a0a18")
    supply_ammo(b, -78.0, floor + 0.8, 100.0, "z+")


def _roof(b: Area) -> None:
    """The roof: the weather radar on its stalk, the air handlers, the
    stair down the east end."""
    flight(b, "z", 68.0, 104.0, 26.0, 34.0, TOP, ROOF_Y, CONCRETE_DARK, fill=TOP)
    slab(b, rect(24.0, 34.0, 104.0, 112.0), ROOF_Y, 1.2, CONCRETE_DARK)
    for (px, pz) in ((33.4, 104.6), (33.4, 111.4)):
        b.box([px, (TOP + ROOF_Y - 1.2) / 2.0, pz], [1.2, ROOF_Y - 1.2 - TOP, 1.2], STEEL_DARK, material="metal")
    b.box([34.0 - 0.3, ROOF_Y + 1.3, 108.0], [0.6, 2.6, 8.0], STEEL_DARK, material="metal")
    # the radar on its stalk (the dish is a rig)
    b.box([-70.0, ROOF_Y + 0.5, 100.0], [8.0, 1.0, 8.0], CONCRETE)
    b.cyl([-70.0, ROOF_Y + 1.0 + 4.0, 100.0], [2.0, 8.0, 2.0], STEEL, material="metal")
    # air handlers with their fans (rigs), a vent stack
    for (ax, az) in ((-30.0, 80.0), (-10.0, 80.0), (10.0, 80.0)):
        b.box([ax, ROOF_Y + 2.0, az], [8.0, 4.0, 6.0], "#8a8e94")
        b.box([ax, ROOF_Y + 4.1, az], [6.0, 0.2, 4.0], "#4a4e54")
    b.cyl([-50.0, ROOF_Y + 3.0, 126.0], [1.6, 6.0, 1.6], STEEL, material="metal")
    supply_ammo(b, -10.0, ROOF_Y, 118.0, "z-")


def _mast(b: Area, s: Surfaces) -> None:
    """The transmitter mast: a lattice of ten sections tapering up from the
    deck, the deck round its foot, the transmitter hut under the deck, the
    guy wires out to their anchors on the terraces."""
    mx, mz = MAST
    s.reserve(rect(DECK[0] - 2.0, DECK[1] + 2.0, DECK[2] - 32.0, DECK[3] + 2.0))
    sect = MAST_H / 10.0
    for i in range(10):
        w = 5.0 - 0.4 * i
        y0 = TOP + i * sect
        leg = 1.2 - 0.06 * i
        for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            b.box([mx + sx * w, y0 + sect / 2.0, mz + sz * w], [leg, sect, leg], RED if i % 2 else WHITE)
        yt = y0 + sect - 0.25
        b.box([mx, yt, mz - w], [2.0 * w - leg, 0.4, 0.4], STEEL)
        b.box([mx, yt, mz + w], [2.0 * w - leg, 0.4, 0.4], STEEL)
        b.box([mx - w, yt, mz], [0.4, 0.4, 2.0 * w - leg], STEEL)
        b.box([mx + w, yt, mz], [0.4, 0.4, 2.0 * w - leg], STEEL)
        diag = math.hypot(2.0 * w, sect) - 1.0
        ang = math.atan2(sect, 2.0 * w)
        for (fx, fz, along) in ((0.0, -w, "x"), (0.0, w, "x"), (-w, 0.0, "z"), (w, 0.0, "z")):
            for sgn in (-1.0, 1.0):
                if along == "x":
                    b.box([mx + fx, y0 + sect / 2.0, mz + fz], [diag, 0.25, 0.25], STEEL, collide=False,
                          r=[0.0, 0.0, sgn * ang])
                else:
                    b.box([mx + fx, y0 + sect / 2.0, mz + fz], [0.25, 0.25, diag], STEEL, collide=False,
                          r=[sgn * ang, 0.0, 0.0])
    b.cyl([mx, TOP + MAST_H + 10.0, mz], [0.8, 20.0, 0.8], WHITE, material="metal")
    # the deck round the mast's foot, on its posts, its rail, the stair up
    slab(b, DECK, DECK_Y, 0.8, "#6a6e74", studs=True)
    for (px, pz) in ((DECK[0] + 0.6, DECK[2] + 0.6), (DECK[1] - 0.6, DECK[2] + 0.6), (DECK[0] + 0.6, DECK[3] - 0.6),
                     (DECK[1] - 0.6, DECK[3] - 0.6), (DECK[0] + 0.6, 170.0), (DECK[1] - 0.6, 170.0)):
        b.box([px, (TOP + DECK_Y - 0.8) / 2.0, pz], [1.2, DECK_Y - 0.8 - TOP, 1.2], STEEL_DARK, material="metal")
    rail = dict(gaps=[(70.0, 78.0, DECK_Y + 4.0)])
    wall(b, "x", DECK[2] + 0.3, 0.6, DECK[0], DECK[1], DECK_Y, DECK_Y + 1.4, "#c8a83a", **rail)
    wall(b, "x", DECK[3] - 0.3, 0.6, DECK[0], DECK[1], DECK_Y, DECK_Y + 1.4, "#c8a83a")
    wall(b, "z", DECK[0] + 0.3, 0.6, DECK[2] + 0.6, DECK[3] - 0.6, DECK_Y, DECK_Y + 1.4, "#c8a83a")
    wall(b, "z", DECK[1] - 0.3, 0.6, DECK[2] + 0.6, DECK[3] - 0.6, DECK_Y, DECK_Y + 1.4, "#c8a83a")
    flight(b, "z", 120.0, DECK[2], 70.0, 78.0, TOP, DECK_Y, STEEL_DARK, fill=TOP)
    # the console where the alert is sounded, and the horns on the mast
    b.box([78.0, DECK_Y + 1.6, 186.0], [5.0, 3.2, 2.4], "#3a3e46")
    b.box([78.0, DECK_Y + 3.3, 185.4], [4.4, 0.4, 1.6], "#e8c83a")
    b.set_lure(78.0, DECK_Y, 182.0, "the emergency alert", "Sound the alert", "ll_tvstation_alert", (60.0, TOP, 100.0))
    supply_ammo(b, 46.0, DECK_Y, 157.0, "z+")
    # the transmitter hut under the deck
    hut = rect(43.0, 53.0, 151.0, 163.0)
    building(b, hut, TOP, 8.0, "#8a8e94", roof_colour="#5a5e64", floor_colour="#4a4e54",
             doors={"z-": [(44.0, 52.0, TOP + 7.0)]}, lights="#9fe8ff")
    threshold(b, hut, "z-", (44.0, 52.0), y0=TOP)
    for x in (46.5, 49.5):
        b.box([x, TOP + FLOOR + 2.6, 160.3], [2.6, 5.2, 1.4], "#2a2e36")
    # the guy wires out to their anchors (strung decoration, not solid)
    anchors = [(118.0, 24.0, 172.0), (62.0, 24.0, 214.0), (-118.0, 24.0, 140.0)]
    for (ax, ay, az) in anchors:
        b.box([ax, ay + 1.0, az], [4.0, 2.0, 4.0], CONCRETE)
        b.box([ax, ay + 2.4, az], [1.0, 0.8, 1.0], STEEL_DARK, material="metal")
        for hy in (TOP + 60.0, TOP + 120.0):
            dx, dy, dz = ax - mx, ay + 2.8 - hy, az - mz
            length = math.sqrt(dx * dx + dy * dy + dz * dz)
            yaw = math.atan2(dx, dz)
            pitch = math.atan2(math.hypot(dx, dz), dy)
            b.cyl([(ax + mx) / 2.0, (ay + 2.8 + hy) / 2.0, (az + mz) / 2.0], [0.2, length, 0.2], "#8a8e94",
                  collide=False, r=[pitch, yaw, 0.0])


def _summit(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The summit round the station: the car park, the dish farm, the
    helipad with the news chopper, the generator shed, the weather mast."""
    y = TOP
    # the car park and its lamps
    slab(b, rect(36.0, 98.0, 64.0, 142.0), y + 0.3, 0.3, "#3a3d42", studs=True)
    for k in range(5):
        b.box([46.0 + k * 11.0, y + 0.32, 120.0], [0.4, 0.04, 10.0], "#d8d8d0", collide=False)
    for k, (cx, cz) in enumerate(((52.0, 126.0), (63.0, 126.0), (85.0, 126.0), (52.0, 82.0), (74.0, 82.0))):
        car(b, cx, cz, "z", ["#8a2a2a", "#2a3a5a", "#c8c8c0", "#3a3a3a", "#6a7a3a"][k], y=y + 0.3)
    for (vx, vz) in ((44.0, 100.0), (60.0, 100.0)):
        b.box([vx, y + 0.3 + 3.4, vz], [5.6, 6.0, 12.0], WHITE)
        b.box([vx, y + 0.3 + 1.1, vz], [5.8, 1.0, 12.2], "#2a2a2e")
        for (wx, wz) in ((-2.6, -4.0), (2.6, -4.0), (-2.6, 4.0), (2.6, 4.0)):
            b.cyl([vx + wx, y + 0.3 + 0.8, vz + wz], [1.6, 0.8, 1.6], BLACK, r=[0.0, 0.0, math.pi / 2.0])
        wall_sign(b, vx + 2.8 + 0.35, y + 0.3 + 4.0, vz, 6.0, 2.4, sign_decal("WHRW 6", SIX_BLUE, WHITE, 2.5), "x+",
                  SIX_BLUE)
        b.cyl([vx, y + 0.3 + 6.4 + 3.0, vz - 3.0], [0.6, 6.0, 0.6], STEEL, material="metal")
    for (lx, lz) in ((36.0, 70.0), (96.0, 70.0), (96.0, 138.0)):
        b.cyl([lx, y + 7.0, lz], [0.8, 14.0, 0.8], STEEL_DARK, material="metal")
        b.box([lx, y + 14.3, lz], [3.0, 0.6, 1.6], STEEL_DARK, material="metal")
        b.box([lx, y + 13.95, lz], [2.4, 0.1, 1.2], LAMP, material="neon", collide=False)
    barrel_spot(b, 80.0, y + 0.3, 110.0)
    # the dish farm: pads and pedestals (the dishes are rigs)
    for (dx, dz) in ((-84.0, 158.0), (-60.0, 160.0), (-84.0, 176.0), (-58.0, 190.0), (-32.0, 176.0)):
        b.box([dx, y + 0.6, dz], [10.0, 1.2, 10.0], CONCRETE, studs=True)
        b.cyl([dx, y + 1.2 + 3.0, dz], [2.0, 6.0, 2.0], STEEL, material="metal")
    b.box([-60.0, y + 2.0, 174.0], [4.0, 4.0, 3.0], "#8a8e94")
    barrel_spot(b, -44.0, y, 160.0)
    # the helipad and the news chopper on it, come down hard
    slab(b, rect(-14.0, 30.0, 152.0, 194.0), y + 0.4, 0.4, "#5a5e64", studs=True)
    for (hxx, hzz, sx, sz) in ((-2.0, 170.0, 1.6, 12.0), (6.0, 170.0, 1.6, 12.0), (2.0, 170.0, 6.4, 1.6)):
        b.box([hxx, y + 0.42, hzz], [sx, 0.04, sz], "#e8e8e0", collide=False)
    hx, hz = 18.0, 176.0
    b.box([hx, y + 0.4 + 2.6, hz], [5.0, 4.4, 9.0], SIX_BLUE)
    b.box([hx, y + 0.4 + 3.4, hz + 4.8], [4.4, 3.0, 1.0], "#8ab8d8", material="glass")
    b.box([hx, y + 0.4 + 3.4, hz - 9.5], [1.4, 1.4, 10.0], SIX_BLUE)
    b.box([hx, y + 0.4 + 5.0, hz - 14.0], [0.3, 3.0, 2.0], SIX_BLUE)
    for sx in (-2.8, 2.8):
        b.box([hx + sx, y + 0.4 + 0.3, hz], [0.4, 0.6, 9.0], STEEL_DARK, material="metal")
    b.cyl([hx, y + 0.4 + 5.2, hz], [1.2, 0.8, 1.2], STEEL_DARK, material="metal")
    wall_sign(b, hx + 2.5 + 0.35, y + 0.4 + 3.2, hz, 4.0, 1.6, sign_decal("NEWS 6", WHITE, SIX_BLUE, 2.5), "x+", WHITE)
    # the generator shed and its diesel tank; the weather mast
    gen = rect(-90.0, -64.0, 188.0, 204.0)
    building(b, gen, y, 8.0, "#7a7e84", roof_colour="#5a5e64", floor_colour="#4a4e54",
             doors={"z-": [(-86.0, -76.0, y + 7.0)]}, lights=LAMP)
    threshold(b, gen, "z-", (-86.0, -76.0), y0=y)
    b.box([-72.0, y + FLOOR + 2.4, 200.0], [8.0, 4.8, 3.0], "#c8b02a", material="metal")
    b.cyl([-52.0, y + 3.0, 198.0], [5.0, 6.0, 5.0], "#8a2a2a", r=[0.0, 0.0, math.pi / 2.0])
    for sx in (-3.0, 3.0):
        b.box([-52.0 + sx, y + 0.5, 198.0], [0.8, 1.0, 4.0], STEEL_DARK)
    supply_med(b, -84.0, y + FLOOR, 200.0, "z-")
    b.box([92.0, y + 0.5, 200.0], [3.0, 1.0, 3.0], CONCRETE)
    b.cyl([92.0, y + 1.0 + 9.0, 200.0], [0.6, 18.0, 0.6], STEEL, material="metal")
    # the station's sign at the head of the stair-road
    b.box([-18.0, y + 2.0, 62.0], [10.0, 4.0, 1.2], NAVY)
    wall_sign(b, -18.0, y + 2.4, 62.0 - 0.6 - 0.35, 9.0, 2.4, sign_decal("WHRW 6", NAVY, WHITE, 3.75), "z-", NAVY)
    # benches, bins
    for (bx, bz) in ((30.0, 64.0), (-40.0, 140.0), (30.0, 146.0)):
        b.box([bx, y + 0.6, bz], [5.0, 1.2, 1.6], WOOD)
    b.cyl([20.0, y + 9.0, 62.0], [0.6, 18.0, 0.6], STEEL, material="metal")
    barrel_spot(b, 34.0, y, 148.0)
    barrel_spot(b, -96.0, y, 150.0)


def _old_studio(b: Area, s: Surfaces) -> None:
    """The station's first studio, 1956, down on the west terrace: a Quonset
    hut, now the tape archive."""
    q = rect(-158.0, -134.0, 60.0, 110.0)
    s.reserve(q)
    y = 18.0
    building(b, q, y, 7.0, "#8a8e86", roof=False, floor_colour="#5a5a52",
             doors={"x+": [(80.0, 90.0, y + 6.6)]}, lights="")
    threshold(b, q, "x+", (80.0, 90.0), y0=y)
    for k in range(5):
        w = 24.0 - k * 4.4
        b.box([(q[0] + q[1]) / 2.0, y + 7.0 + 0.6 + k * 1.2, (q[2] + q[3]) / 2.0], [w, 1.2, q[3] - q[2]],
              "#9a9e96" if k % 2 else "#8a8e86")
    wall_sign(b, q[1] + 0.35, y + 4.0, 104.0, 10.0, 2.0, sign_decal("WHRW 1956", "#8a8e86", NAVY, 5.0), "x+", "#8a8e86")
    for k in range(4):
        b.box([-155.0, y + FLOOR + 3.0, 66.0 + k * 11.0], [2.0, 6.0, 8.0], "#4a3a2a")
    supply_ammo(b, -140.0, y + FLOOR, 100.0, "x-")
    supply_med(b, -140.0, y + FLOOR, 66.0, "x-")


def _terraces(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The terraces down the hill: the old studio, the relay hut, the water
    tower, the lookout, pines and boulders, the guy-wire anchors."""
    _old_studio(b, s)
    # the relay hut and its microwave horn
    rh = rect(-158.0, -140.0, 120.0, 134.0)
    s.reserve(rh)
    building(b, rh, 18.0, 7.0, CREAM, roof_colour="#5a5e64", floor_colour="#4a4e54",
             doors={"x+": [(122.0, 132.0, 18.0 + 6.0)]}, lights="")
    threshold(b, rh, "x+", (122.0, 132.0), y0=18.0)
    b.cyl([-152.0, 18.0 + 8.2 + 5.0, 128.0], [0.8, 10.0, 0.8], STEEL, material="metal")
    b.box([-152.0, 18.0 + 8.2 + 10.6, 128.0], [3.0, 3.0, 2.0], "#c8c8c0")
    barrel_spot(b, -136.0, 18.0, 140.0)
    # the water tower on the east terrace
    tx, tz, ty = 175.0, 70.0, 12.0
    for (sx, sz) in ((-4.0, -4.0), (4.0, -4.0), (-4.0, 4.0), (4.0, 4.0)):
        b.box([tx + sx, ty + 9.0, tz + sz], [1.0, 18.0, 1.0], STEEL_DARK, material="metal")
    b.cyl([tx, ty + 18.0 + 5.0, tz], [12.0, 10.0, 12.0], "#8a9aa8", material="metal")
    b.cone([tx, ty + 28.0 + 2.0, tz], [12.6, 4.0, 12.6], "#6a7a88")
    wall_sign(b, tx, ty + 23.0, tz - 6.0 - 0.35, 5.0, 2.4, sign_decal("WHRW", SIX_BLUE, WHITE, 2.1), "z-", SIX_BLUE)
    # the lookout on the lowest east terrace: a rail, the coin telescope, a bench
    lx, lz, ly = 205.0, 0.0, 6.0
    b.box([219.6, ly + 1.4, lz], [0.4, 0.4, 16.0], STEEL)
    for k in range(3):
        b.box([219.6, ly + 0.7, lz - 7.0 + k * 7.0], [0.4, 1.4, 0.4], STEEL)
    b.cyl([lx + 8.0, ly + 1.6, lz], [0.6, 3.2, 0.6], "#3a5a3a", material="metal")
    b.box([lx + 8.0, ly + 3.6, lz], [1.2, 1.2, 2.4], "#3a5a3a", material="metal")
    b.box([lx, ly + 0.6, lz + 4.0], [5.0, 1.2, 1.6], WOOD)
    supply_ammo(b, lx - 4.0, ly, lz - 6.0, "x+")
    # pines on the terraces and boulders on the faces
    for k in range(70):
        x, z = rng.uniform(-215.0, 215.0), rng.uniform(-45.0, 258.0)
        top = 0.0
        for i, t in enumerate(TIERS):
            if t[0] + 3.0 < x < t[1] - 3.0 and t[2] + 3.0 < z < t[3] - 3.0:
                top = 6.0 * (i + 1)
        if top >= TOP or top == 0.0:
            continue
        inner = TIERS[int(top // 6.0)] if top < TOP else None
        if inner and inner[0] - 5.0 < x < inner[1] + 5.0 and inner[2] - 5.0 < z < inner[3] + 5.0:
            continue
        if any(c[0] - 6.0 < x < c[1] + 6.0 and c[2] - 6.0 < z < c[3] + 6.0 for c in (STAIR_S, STAIR_E, STAIR_W, STAIR_N)):
            continue
        if any(r[0] - 4.0 < x < r[1] + 4.0 and r[2] - 4.0 < z < r[3] + 4.0 for r in s.laid if r not in TIERS):
            continue
        if -100.0 < x < 100.0 and -20.0 < z < -4.0:
            continue
        if any(a - 7.0 < x < c + 7.0 and d - 7.0 < z < e + 7.0 for (a, c, d, e) in
               ((165.0, 185.0, 60.0, 80.0), (195.0, 220.0, -10.0, 10.0), (114.0, 122.0, 168.0, 176.0),
                (58.0, 66.0, 210.0, 218.0), (-122.0, -114.0, 136.0, 144.0))):
            continue
        pine(b, x, z, top, rng.uniform(1.4, 2.2))


def _valley(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The valley at the hill's foot: the road up from the highway over the
    creek, the Six O'Clock Diner, the Starlight Motel, the substation, the
    news van in the creek."""
    s.lay(HIGHWAY, 0.3, "#2e3136", studs=True)
    for k in range(-14, 15):
        b.box([k * 20.0, 0.32, -224.0], [10.0, 0.04, 0.5], "#d8c83a", collide=False)
    s.lay(rect(-10.0, 10.0, -212.0, -116.0), 0.3, "#3a3d42", studs=True)
    s.lay(rect(-10.0, 10.0, -96.0, -50.0), 0.3, "#3a3d42", studs=True)
    # the bridge over the creek
    s.reserve(rect(-12.0, 12.0, -116.0, -96.0))
    slab(b, rect(-12.0, 12.0, -116.0, -96.0), 0.6, 0.9, CONCRETE, studs=True)
    for x in (-11.4, 11.4):
        b.box([x, 0.6 + 1.0, -106.0], [0.8, 2.0, 20.0], CONCRETE)
    # the news van nose-first in the creek, its mast still up
    vx, vz = 64.0, -106.0
    b.box([vx, -3.0 + 3.0, vz], [5.6, 6.0, 11.0], WHITE)
    wall_sign(b, vx + 2.8 + 0.35, 0.4, vz, 6.0, 2.4, sign_decal("WHRW 6", SIX_BLUE, WHITE, 2.5), "x+", SIX_BLUE)
    b.cyl([vx, 3.0 + 3.0, vz + 2.0], [0.6, 6.0, 0.6], STEEL, material="metal")
    # the station's sign at the foot of the hill
    b.box([24.0, 2.5, -58.0], [16.0, 5.0, 1.6], "#7a4a3a")
    wall_sign(b, 24.0, 3.0, -58.0 - 0.8 - 0.35, 14.0, 2.4, sign_decal("WHRW CHANNEL 6", "#7a4a3a", WHITE, 5.8),
              "z-", "#7a4a3a")
    # the Six O'Clock Diner: chrome and blue, the counter, the booths
    d = rect(-160.0, -100.0, -176.0, -148.0)
    s.reserve(rect(-164.0, -96.0, -200.0, -144.0))
    building(b, d, 0.0, 10.0, "#c8d4dc", roof_colour="#3a4a6a", floor_colour="#d8d8d0",
             doors={"z-": [(-136.0, -124.0, 8.6)]},
             windows={"z-": [(-158.0, -140.0, 3.0, 7.6), (-120.0, -102.0, 3.0, 7.6)]}, glass=True, lights=WARM)
    threshold(b, d, "z-", (-136.0, -124.0))
    for (a, c) in ((-160.0, -137.0), (-123.0, -100.0)):
        b.box([(a + c) / 2.0, 6.0, -176.6], [c - a, 1.2, 1.2], "#c42b2a")
        b.box([(a + c) / 2.0, 1.0, -176.6], [c - a, 2.0, 1.2], "#c8ccd0")
    b.box([-130.0, 0.4 + 1.8, -158.0], [40.0, 3.6, 2.4], "#c8ccd0")
    b.box([-130.0, 0.4 + 3.8, -158.0], [40.6, 0.4, 3.0], "#c42b2a")
    for k in range(8):
        b.cyl([-148.0 + k * 5.0, 0.4 + 1.2, -162.0], [1.4, 2.4, 1.4], "#c42b2a")
    for k in range(4):
        bx = -154.0 + k * 9.0 if k < 2 else -112.0 + (k - 2) * 7.0
        b.box([bx, 0.4 + 1.0, -171.0], [5.0, 2.0, 3.0], "#d8d8d0")
    b.box([-130.0, 10.0 + 1.2 + 4.0, -170.0], [24.0, 8.0, 1.0], "#1e2a4a")
    supply_ammo(b, -105.0, 0.4, -152.0, "x-")
    supply_med(b, -155.0, 0.4, -152.0, "x+")
    car(b, -150.0, -190.0, "x", "#5ab8c8", y=0.0)
    car(b, -112.0, -192.0, "x", "#e8d8a8", y=0.0)
    barrel_spot(b, -170.0, 0.0, -170.0)
    # the Starlight Motel: a row of rooms, the office, the sign
    m = rect(140.0, 236.0, -180.0, -160.0)
    s.reserve(rect(136.0, 240.0, -186.0, -150.0))
    building(b, m, 0.0, 9.0, "#d8b878", roof_colour="#7a4a2a", floor_colour="#8a7a5a",
             doors={"z+": [(150.0, 160.0, 8.0), (196.0, 206.0, 8.0), (222.0, 232.0, 8.0)]}, lights=WARM)
    for span in ((150.0, 160.0), (196.0, 206.0), (222.0, 232.0)):
        threshold(b, m, "z+", span)
    for k in range(8):
        if k in (1, 5, 7):
            continue
        b.box([146.0 + k * 12.0, 4.0, -160.0 + 0.15], [3.0, 7.0, 0.3], ["#8a2a2a", "#2a5a8a"][k % 2])
    b.box([152.0, 0.4 + 1.5, -176.0], [8.0, 3.0, 2.0], "#6a4a2a")
    supply_ammo(b, 226.0, 0.4, -176.0, "z+")
    supply_med(b, 200.0, 0.4, -176.5, "z+")
    b.box([240.0, 8.0, -150.0], [1.2, 16.0, 1.2], STEEL_DARK, material="metal")
    b.box([240.0, 17.5, -150.0], [12.0, 5.0, 1.0], "#1e2a4a")
    car(b, 210.0, -140.0, "x", "#8a3a8a", y=0.0)
    barrel_spot(b, 132.0, 0.0, -140.0)
    # the substation behind its fence: transformers, insulators
    sx0, sx1, sz0, sz1 = -214.0, -166.0, -60.0, -24.0
    s.reserve(rect(sx0, sx1, sz0, sz1))
    for (a, c, zz) in ((sx0, sx1, sz0), (sx0, sx1, sz1)):
        b.box([(a + c) / 2.0, 2.5, zz], [c - a, 5.0, 0.3], "#8a8e94")
    for xx in (sx0, sx1):
        b.box([xx, 2.5, (sz0 + sz1) / 2.0], [0.3, 5.0, sz1 - sz0 - 0.3], "#8a8e94")
    for k in range(3):
        cx = -202.0 + k * 16.0
        b.box([cx, 3.0, -42.0], [6.0, 6.0, 8.0], "#6a7a6a")
        for j in range(3):
            b.cyl([cx - 2.0 + j * 2.0, 6.0 + 1.5, -42.0], [0.6, 3.0, 0.6], "#c8a87a")
    barrel_spot(b, -160.0, 0.0, -66.0)
    # the billboard by the highway
    for dx in (-10.0, 10.0):
        b.box([90.0 + dx, 6.0, -200.0], [1.2, 12.0, 1.2], WOOD_DARK)
    b.box([90.0, 15.0, -200.0], [26.0, 7.0, 1.0], SIX_BLUE)
    wall_sign(b, 90.0, 15.0, -200.0 - 0.5 - 0.35, 24.0, 6.0,
              sign_decal("STAY TUNED  WHRW 6  HARROW'S NEWS LEADER", SIX_BLUE, WHITE, 4.0), "z-", SIX_BLUE)
    # trees along the valley
    for k in range(40):
        x, z = rng.uniform(-270.0, 270.0), rng.uniform(-272.0, -56.0)
        if -200.0 < z < -90.0 and -20.0 < x < 20.0:
            continue
        if any(r[0] - 6.0 < x < r[1] + 6.0 and r[2] - 6.0 < z < r[3] + 6.0 for r in s.laid):
            continue
        if -244.0 < z < -204.0 or -120.0 < z < -92.0:
            continue
        pine(b, x, z, 0.0, rng.uniform(1.4, 2.4))


# ================================================================== rigs
def _rigs(b: Area) -> None:
    mx, mz = MAST
    b.rig("tvstation_beacons", mx, TOP, mz, 0.0, heights=[45.0, 75.0, 105.0, 135.0, 165.0, 190.0], w=5.0)
    b.rig("tvstation_lightning", mx, TOP + MAST_H + 20.0, mz, 0.0)
    b.rig("tvstation_screens", 0.0, 0.0, 0.0, 0.0,
          points=[[-6.0 + (k - 3.5) * 6.0, TOP + 8.0 + (r - 0.5) * 4.4, 133.15] for k in range(8) for r in range(2)]
          + [[-82.0, TOP + 8.0, 94.85], [-51.0, TOP + 9.0, 133.15]],
          sizes=[[5.2, 3.6]] * 16 + [[15.0, 6.0], [10.0, 6.0]])
    b.rig("tvstation_onair", -6.0, TOP + 11.4, 95.4, 0.0)
    b.rig("tvstation_weather", -36.95, TOP + 6.0, 104.5, 0.0, w=10.0, h=9.0)
    b.rig("tvstation_cosmo", -78.0, TOP + FLOOR + 0.8, 112.0, math.pi / 2.0)
    b.rig("tvstation_cameras", 0.0, 0.0, 0.0, 0.0,
          points=[[-58.0, TOP + FLOOR + 4.6, 106.0], [-49.0, TOP + FLOOR + 4.6, 104.0], [-40.0, TOP + FLOOR + 4.6, 106.0]],
          aim_p=[-51.0, TOP + 6.0, 126.0])
    b.rig("tvstation_grid_lights", -66.0, TOP + 12.15, 115.0, 0.0,
          points=[[-90.0 + k * 9.0, TOP + 12.15, 102.0 + r * 9.0] for k in range(6) for r in range(4)])
    b.rig("tvstation_radar", -70.0, ROOF_Y + 9.0, 100.0, 0.0)
    b.rig("tvstation_fans", 0.0, 0.0, 0.0, 0.0,
          points=[[-30.0, ROOF_Y + 4.2, 80.0], [-10.0, ROOF_Y + 4.2, 80.0], [10.0, ROOF_Y + 4.2, 80.0]])
    b.rig("tvstation_dishes", 0.0, 0.0, 0.0, 0.0,
          points=[[-84.0, TOP + 7.2, 158.0], [-60.0, TOP + 7.2, 160.0], [-84.0, TOP + 7.2, 176.0],
                  [-58.0, TOP + 7.2, 190.0], [-32.0, TOP + 7.2, 176.0], [86.0, TOP + 8.8, 80.0]])
    b.rig("tvstation_chopper", 18.0, TOP + 0.4 + 5.6, 176.0, 0.0)
    b.rig("tvstation_weathermast", 92.0, TOP + 19.0, 200.0, 0.0)
    b.rig("tvstation_horns", mx, TOP + 60.0, mz, 0.0)
    b.rig("tvstation_van", 64.0, 3.0, -106.0, 0.0)
    b.rig("tvstation_neon", 0.0, 0.0, 0.0, 0.0,
          points=[[-130.0, 15.2, -170.6], [240.0, 17.5, -150.6]], words=["SIX O'CLOCK", "STARLIGHT"])
    b.rig("tvstation_sparks", 0.0, 0.0, 0.0, 0.0,
          points=[[-204.0, 9.0, -42.0], [-188.0, 9.0, -42.0], [-172.0, 9.0, -42.0]])
    b.rig("tvstation_ticker", -6.0, TOP + 13.0, 95.4, 0.0, w=40.0)
    b.rig("tvstation_flag", 0.0, 0.0, 0.0, 0.0, points=[[20.0, TOP + 18.0, 62.0]])
    b.rig("tvstation_letters", 0.0, 12.0, -12.0, 0.0, xs=[70.5, 34.5, -29.5, -65.5])
    b.rig("tvstation_police", 0.0, 0.0, 0.0, 0.0, points=[[-4.6, 5.3, -128.0], [6.4, 5.3, -133.0]])
    b.rig("tvstation_pool", 178.0, -4.0, -139.0, 0.0)
    b.rig("tvstation_clocks", 0.0, 0.0, 0.0, 0.0, points=[[-92.0 + k * 6.0, TOP + 12.6, 95.45] for k in range(4)])
    b.rig("tvstation_reels", 0.0, 0.0, 0.0, 0.0,
          points=[[-32.45, TOP + FLOOR + 6.0, 101.0 + k * 3.2] for k in range(4)])


# ================================================================ spawns
def _zombie_spawns(b: Area) -> None:
    for (x, z) in ((-270.0, -224.0), (-130.0, -226.0), (130.0, -226.0), (270.0, -224.0), (-60.0, -262.0),
                   (60.0, -262.0), (-210.0, -262.0), (210.0, -262.0)):
        b.zombie_spawn(x, z, "")
    for (x, z) in ((-230.0, -106.0), (180.0, -106.0)):
        b.zombie_spawn(x, z, "water", y=-3.0)
    for (x, z) in ((-200.0, 272.0), (-100.0, 274.0), (20.0, 274.0), (120.0, 274.0), (230.0, 272.0)):
        b.zombie_spawn(x, z, "")
    for (x, z) in ((-272.0, 0.0), (-272.0, 110.0), (-272.0, 220.0), (-272.0, -120.0), (272.0, 0.0),
                   (272.0, 110.0), (272.0, 220.0), (272.0, -120.0)):
        b.zombie_spawn(x, z, "")
    for (x, z) in ((-130.0, -196.0), (190.0, -196.0), (-236.0, -40.0)):
        b.zombie_spawn(x, z, "")


# ================================================================ extras
POOL = rect(146.0, 186.0, -146.0, -132.0)


def _extras(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The rest of the night: the semi jackknifed across the highway, the
    roadblock at the bridge, the motel's drained pool, the picnic shelter by
    the creek, the bus stop, the phone box, the power line; up the hill the
    satellite truck, the smokers' shelter, the old tower's footings."""
    # the semi: the cab across the lanes, the trailer along them
    b.box([-60.0, 0.3 + 4.6, -224.0], [44.0, 8.0, 8.0], "#c8c8c0")
    b.box([-60.0, 0.3 + 0.9, -224.0], [44.4, 1.8, 8.4], "#2a2a2e")
    b.box([-60.0, 0.3 + 5.6, -219.9], [30.0, 3.0, 0.2], "#c42b2a")
    b.box([-34.0, 0.3 + 4.0, -230.0], [8.0, 7.0, 8.0], "#2a4a8a")
    b.box([-34.0, 0.3 + 4.6, -234.1], [6.0, 2.6, 0.2], "#8ab8d8", material="glass")
    for (wx, wz) in ((-78.0, -228.4), (-78.0, -219.6), (-48.0, -228.4), (-48.0, -219.6)):
        b.cyl([wx, 0.3 + 1.5, wz], [3.0, 0.9, 3.0], BLACK, r=[math.pi / 2.0, 0.0, 0.0])
    for (wx, wz) in ((-38.45, -228.0), (-29.55, -228.0), (-38.45, -233.0), (-29.55, -233.0)):
        b.cyl([wx, 0.3 + 1.5, wz], [3.0, 0.9, 3.0], BLACK, r=[0.0, 0.0, math.pi / 2.0])
    # the roadblock at the south end of the bridge: two cruisers, the sawhorses
    car(b, -4.0, -128.0, "x", "#e8e8e8", y=0.0)
    car(b, 7.0, -133.0, "x", "#e8e8e8", y=0.0)
    for (x, z) in ((-4.6, -128.0), (6.4, -133.0)):
        b.box([x, 5.1, z], [3.0, 0.4, 1.0], "#2a2a2e")
    for x in (-6.0, 0.0, 6.0):
        b.box([x, 2.2, -122.0], [5.0, 0.6, 0.4], "#e8762a")
        for dx in (-2.0, 2.0):
            b.box([x + dx, 1.0, -122.0], [0.3, 2.0, 1.2], WHITE)
    # the motel pool, drained: tiles, the steps at the shallow end, the board
    px0, px1, pz0, pz1 = POOL
    slab(b, POOL, -4.0, 1.0, "#5a8aa8", studs=True)
    flight(b, "x", px0, px0 + 8.0, pz0 + 1.0, pz1 - 1.0, 0.0, -4.0, "#e8e8e0", fill=-4.0)
    b.box([px1 + 1.0, 0.6, (pz0 + pz1) / 2.0], [2.0, 1.2, 2.0], "#c8c8c0")
    b.box([px1 - 4.0, 1.4, (pz0 + pz1) / 2.0], [6.0, 0.3, 1.4], "#e8e8e0")
    for k in range(4):
        b.box([px0 + 6.0 + k * 8.0, 0.5, pz1 + 3.0], [2.0, 1.0, 5.0], ["#e87a2a", WHITE][k % 2])
    for (fx, fz, sx, sz) in ((px0 - 2.0, (pz0 + pz1) / 2.0, 0.3, pz1 - pz0 + 4.0),
                             (px1 + 3.0, (pz0 + pz1) / 2.0, 0.3, pz1 - pz0 + 4.0)):
        b.box([fx, 1.6, fz], [sx, 3.2, sz], "#8a8e94")
    # the picnic shelter by the creek
    sx0, sx1, sz0, sz1 = -96.0, -72.0, -136.0, -120.0
    for (x, z) in ((sx0, sz0), (sx1, sz0), (sx0, sz1), (sx1, sz1)):
        b.box([x, 4.0, z], [0.8, 8.0, 0.8], WOOD_DARK)
    slab(b, rect(sx0 - 1.0, sx1 + 1.0, sz0 - 1.0, sz1 + 1.0), 8.6, 0.6, "#6a3a2a")
    for tx in (-90.0, -78.0):
        b.box([tx, 2.6, -128.0], [8.0, 0.4, 3.0], WOOD)
        b.box([tx, 1.2, -128.0], [7.0, 2.4, 1.0], WOOD_DARK)
        for dz in (-2.4, 2.4):
            b.box([tx, 1.0, -128.0 + dz], [7.0, 0.4, 1.0], WOOD)
            b.box([tx, 0.4, -128.0 + dz], [6.0, 0.8, 0.6], WOOD_DARK)
    barrel_spot(b, -100.0, 0.0, -140.0)
    # the bus stop on the highway, the phone box by the diner
    b.box([60.0, 4.0, -206.0], [10.0, 0.4, 3.0], "#3a5a8a")
    for x in (55.4, 64.6):
        b.box([x, 1.9, -206.0], [0.4, 3.8, 3.0], "#8ab8d8", material="glass")
    b.box([60.0, 1.0, -205.0], [7.0, 0.4, 1.0], WOOD)
    b.box([60.0, 0.5, -205.0], [6.0, 1.0, 0.6], STEEL_DARK)
    b.box([-94.0, 4.0, -190.0], [3.0, 8.0, 3.0], "#c42b2a")
    b.box([-94.0, 8.3, -190.0], [3.2, 0.6, 3.2], "#2a2a2e")
    # the power line along the highway: poles, crossarms, the three wires
    xs = [-260.0 + k * 40.0 for k in range(14)]
    for x in xs:
        b.cyl([x, 9.0, -246.0], [1.0, 18.0, 1.0], WOOD_DARK)
        b.box([x, 16.6, -246.0], [0.6, 0.6, 6.0], WOOD_DARK)
    for a, c in zip(xs, xs[1:]):
        for dz in (-2.4, 0.0, 2.4):
            b.box([(a + c) / 2.0, 16.95, -246.0 + dz], [c - a - 0.6, 0.15, 0.15], "#1a1a1a", collide=False)
    # up the hill: the satellite truck, the smokers' shelter, the old footings
    y = TOP
    b.box([86.0, y + 0.3 + 4.0, 76.0], [7.0, 7.0, 16.0], WHITE)
    b.box([86.0, y + 0.3 + 1.0, 76.0], [7.2, 1.4, 16.2], "#2a2a2e")
    b.cyl([86.0, y + 0.3 + 7.5 + 0.5, 80.0], [1.2, 1.0, 1.2], STEEL)
    wall_sign(b, 86.0 - 3.5 - 0.35, y + 0.3 + 4.6, 76.0, 10.0, 2.4, sign_decal("WHRW SAT 6", WHITE, SIX_BLUE, 4.2),
              "x-", WHITE)
    for k in range(3):
        b.box([94.0, y + 0.3 + 0.6, 100.0 + k * 4.0], [3.0, 1.2, 3.0], "#e8762a")
    for fx in (-26.0, -16.0, -6.0):
        b.box([fx, 24.0 + 0.8, 214.0], [4.0, 1.6, 4.0], CONCRETE)
    wall_sign(b, -16.0, 24.0 + 1.6 + 0.7, 214.0 - 2.0 - 0.35, 8.0, 1.4,
              sign_decal("TOWER NO. 1  1956-1979", CONCRETE, NAVY, 5.7), "z-", CONCRETE)
    sh = rect(-24.0, -8.0, 140.0, 146.0)
    for (x, z) in ((sh[0], sh[2]), (sh[1], sh[2]), (sh[0], sh[3]), (sh[1], sh[3])):
        b.box([x, y + 3.5, z], [0.6, 7.0, 0.6], STEEL_DARK, material="metal")
    slab(b, rect(sh[0] - 0.6, sh[1] + 0.6, sh[2] - 0.6, sh[3] + 0.6), y + 7.4, 0.4, "#3a5a8a")
    b.box([-16.0, y + 1.0, 144.6], [12.0, 0.4, 1.4], WOOD)
    b.box([-16.0, y + 0.5, 144.6], [10.0, 1.0, 0.8], STEEL_DARK)
    b.cyl([-6.0, y + 1.6, 142.0], [1.4, 3.2, 1.4], "#5a5e64")
    # boulders on the terraces
    for k in range(40):
        x, z = rng.uniform(-210.0, 210.0), rng.uniform(-44.0, 255.0)
        top = 0.0
        for i, t in enumerate(TIERS):
            if t[0] + 2.0 < x < t[1] - 2.0 and t[2] + 2.0 < z < t[3] - 2.0:
                top = 6.0 * (i + 1)
        if top >= TOP or top == 0.0:
            continue
        inner = TIERS[int(top // 6.0)]
        if inner[0] - 4.0 < x < inner[1] + 4.0 and inner[2] - 4.0 < z < inner[3] + 4.0:
            continue
        if any(r[0] - 3.0 < x < r[1] + 3.0 and r[2] - 3.0 < z < r[3] + 3.0 for r in s.laid if r not in TIERS):
            continue
        if any(c[0] - 4.0 < x < c[1] + 4.0 and c[2] - 4.0 < z < c[3] + 4.0 for c in (STAIR_S, STAIR_E, STAIR_W, STAIR_N)):
            continue
        if -100.0 < x < 100.0 and -20.0 < z < -2.0:
            continue
        sz = rng.uniform(2.0, 4.2)
        b.box([x, top + sz * 0.4, z], [sz * 1.3, sz * 0.8, sz], ROCK)
    # the valley never quite flat: low turf banks off the roads and lots
    keep = list(s.laid) + [rect(-14.0, 14.0, -240.0, -46.0), rect(-110.0, -60.0, -145.0, -110.0),
                           rect(50.0, 70.0, -212.0, -200.0), rect(-100.0, -88.0, -196.0, -184.0),
                           rect(-280.0, 280.0, -212.0, -200.0)]
    solids = [box for box in b._solids() if box[1][1] > 0.05]
    spots = [(e["local"][0], e["local"][1]) for e in b.zspawns]
    for entries in b.points.values():
        spots += [(e["p"][0] - b.ox, e["p"][2] - b.oz) for e in entries]
    placed: List[Rect] = []
    tries = 0
    while len(placed) < 26 and tries < 700:
        tries += 1
        cx, cz = rng.uniform(-262.0, 262.0), rng.uniform(-200.0, -58.0)
        rx, rz = rng.uniform(8.0, 18.0), rng.uniform(5.0, 10.0)
        box = rect(cx - rx - 2.0, cx + rx + 2.0, cz - rz - 2.0, cz + rz + 2.0)
        if any(box[0] < r[1] and box[1] > r[0] and box[2] < r[3] and box[3] > r[2] for r in keep + placed):
            continue
        if any(box[0] < hi[0] and box[1] > lo[0] and box[2] < hi[2] and box[3] > lo[2] for lo, hi in solids):
            continue
        if any(box[0] - 4.0 < x < box[1] + 4.0 and box[2] - 4.0 < z < box[3] + 4.0 for x, z in spots):
            continue
        tiers = [ellipse_rects(cx, cz, rx, rz, 3.0)]
        if rz > 7.0:
            tiers.append(ellipse_rects(cx, cz, rx * 0.55, rz * 0.55, 3.0))
        tiers = [t for t in tiers if t]
        if not tiers:
            continue
        tier_stack(b, tiers, 0.0, [0.8], [TURF_HI, TURF] if len(placed) % 2 else [TURF, TURF_HI])
        placed.append(box)
