"""Starfall Key: an island that a star fell on, long ago, at night.  The
crater it made is a ring of terraced rock round a black lake, broken open
east and west where the sea once came in, and in the middle of the lake on
its own islet lies the star itself -- a great dark stone still glowing in
its cracks, crystals grown up all round it, the idol's altar at its foot.
Up on the rim, north, the astronomers' observatory with its dome open and
its telescope turning; south, the starwatchers' henge.  Down on the plains
outside the rim, either side, the star-miners' camp: their tents, their
carts on the rails into the rim, the little craters other stars have made.
Overhead the sky is full of stars, the aurora is out and a comet hangs low
over the sea.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -100 ~~~~~~~~~~~~~~~~~~~~ the sea ~~~~~~~~~~~~~~~~~~~~
    z  -74             ( the observatory, on the rim )
   SCARLET  camp  ==rim==  ~~lake~~ ( THE STAR ) ~~lake~~  ==rim==  camp  BLUE
    QUEEN   mine  (gate)   causeway   islet    causeway   (gate)   mine  MARLIN
    z   74                ( the henge, on the rim )
    z  100 ~~~~~~~~~~~~~~~~~~~~ the sea ~~~~~~~~~~~~~~~~~~~~

The halves are mirror images.

The twist is the meteor shower (``extra["twist"] = "meteors"``,
app/game/worlds/plunder_twists.py): shooting stars out of the radiant
(``extra["radiant"]``) come down in rings on whoever is in the open and on
the old craters (``crater`` marks), and each leaves a lump of star-gold in
its hole -- treasure, but only while it is hot.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, flight, holed_wall, rect, slab
from .common import (IRON, PLANK, ROPE, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, TRIM, Isle, galleon)
from .sirenreef import columns
from .wilds import Keep, mirror, stairs, tiers

HALF = (170.0, 120.0)
SKY = {"top": "#070b22", "horizon": "#4a2a6a", "sun": [0.45, 0.5, -0.5], "clouds": 0.15, "tint": "#c0ccff"}
AMBIENT = "#8890c0"
GROUND = "#3e4e5a"
FOG = 650.0

ROCK = ("#5a6078", "#646a84", "#50566e", "#6a7090")
ROCK_DARK = ("#2e3040", "#363848")
SCORCH = "#2a2228"
GRASS = ("#3e5a52", "#4a6658", "#36524a")
SAND = "#8a8aa0"
SAND_WET = "#6a6a84"
LAKE = "#1e2a5a"
SEA = "#1a3058"
CRYSTAL = ("#b48aff", "#7ae0ff", "#ff8ae8", "#a8ffd8")
STARGOLD = "#ffe27a"
GLOW = "#7ad8ff"
STONE = ("#9a9aac", "#8a8a9c", "#aaaabc")
CANVAS = ("#c8b890", "#a8b0c8", "#c8a0a0")
BRASS = "#c8a040"
LAMP = "#ffd890"

LAKE_R = 44.0                 # the crater lake
SHORE_R = 50.0                # its beach
RIM_IN = 50.0                 # the inner wall climbs from here ...
RIM_CREST = 70.0              # ... to the crest
RIM_OUT = 80.0                # the crest's outer edge
PLAIN_R = 102.0               # the outer slope comes down to the plain here
CRATER_SQ = 54.0              # the square hole in the ground plate the lake sits in
ISLET = 15.0
STAR = (0.0, -5.0)            # the fallen star on the islet
OBS = (0.0, -75.0)            # the observatory on the north rim
HENGE = (0.0, 75.0)           # the henge on the south rim
NORTH = -100.0                # the sea's edge north and south
SOUTH = 100.0
CAMP = (88.0, 104.0, -40.0, -22.0)   # the star-miners' camp (east; the west is its mirror)
MINE = (80.0, 86.0, -24.0, -18.0)    # their mine's mouth in the rim's outer slope


def _r(x: float, z: float) -> float:
    return math.hypot(x, z)


# ============================================================== the land
def _seas():
    hx, hz = HALF
    m = 16.0
    return [(-hx - m, -SHORE_X, -hz - m, hz + m), (SHORE_X, hx + m, -hz - m, hz + m),
            (-SHORE_X, SHORE_X, -hz - m, NORTH), (-SHORE_X, SHORE_X, SOUTH, hz + m)]


def _land(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    seas = _seas()
    lake = (-CRATER_SQ, CRATER_SQ, -CRATER_SQ, CRATER_SQ)
    isle.land(GRASS[0], holes=seas + [lake], soil="#2e3440")
    for r in seas:
        slab(b, r, SEABED, 3.0, SAND_WET, studs=True)
        isle.water(r, SEABED, colour=SEA, alpha=0.6)
    slab(b, lake, SEABED, 3.0, "#2a2e44", studs=True)
    isle.water(lake, SEABED, colour=LAKE, alpha=0.66)
    for x0, x1, z0, z1 in ((-hx - m - 300.0, -hx - m, -hz - m - 300.0, hz + m + 300.0),
                           (hx + m, hx + m + 300.0, -hz - m - 300.0, hz + m + 300.0),
                           (-hx - m, hx + m, -hz - m - 300.0, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + 300.0)):
        b.box([(x0 + x1) / 2.0, (SEABED - 6.0 + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - SEABED + 6.0, z1 - z0], SEA, material="glass", alpha=0.62, collide=False)
    # beaches stepping down into the sea all round
    for k, top in enumerate((-1.0, -2.0)):
        for sgn in (-1.0, 1.0):
            xa, xb = sorted((sgn * (SHORE_X + 3.0 * k), sgn * (SHORE_X + 3.0 * (k + 1))))
            b.box([(xa + xb) / 2.0, (SEABED + top) / 2.0, 0.0], [xb - xa, top - SEABED, SOUTH - NORTH],
                  SAND if k == 0 else SAND_WET, studs=True)
            za, zb = sorted((sgn * (SOUTH + 3.0 * k), sgn * (SOUTH + 3.0 * (k + 1))))
            b.box([0.0, (SEABED + top) / 2.0, (za + zb) / 2.0], [2 * SHORE_X, top - SEABED, zb - za],
                  SAND if k == 0 else SAND_WET, studs=True)
    s = isle.s
    for r in ((-SHORE_X, SHORE_X, NORTH, NORTH + 8.0), (-SHORE_X, SHORE_X, SOUTH - 8.0, SOUTH),
              (-SHORE_X, -104.0, NORTH + 8.0, SOUTH - 8.0), (104.0, SHORE_X, NORTH + 8.0, SOUTH - 8.0)):
        s.lay(rect(*r), 0.08, SAND)


def _edges(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    for k in range(22):
        z = -hz - m + (k + 0.5) * (2 * hz + 2 * m) / 22.0
        h = rng.choice((-0.6, 0.8, 2.2, 4.0, 6.4))
        d = (2 * hz + 2 * m) / 22.0 - rng.uniform(1.0, 4.0)
        w = rng.uniform(5.0, m - 3.0)
        jit = rng.uniform(-1.5, 1.5)
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0 + jit), (SEABED + h) / 2.0, z], [w, h - SEABED, d], ROCK[k % 4], studs=True)
    for k in range(26):
        x = -hx + (k + 0.5) * 2 * hx / 26.0
        for sgn in (-1.0, 1.0):
            h = rng.choice((-0.6, 0.6, 1.8, 3.4, 5.0))
            b.box([x, (SEABED + h) / 2.0, sgn * (hz + m / 2.0) + rng.uniform(-1.5, 1.5)],
                  [2 * hx / 26.0 - rng.uniform(1.0, 4.0), h - SEABED, rng.uniform(5.0, m - 3.0)], ROCK[(k + 1) % 4],
                  studs=True)
    skirt(b, hx, hz, "#101c38", top=SEABED - 3.05)


# =============================================================== the crater
def _crater(isle: Isle, keep) -> None:
    """The crater: a bowl of terraced rock -- the lake's shore, the inner
    wall climbing in steps to the crest, the crest itself, the outer slope
    stepping down to the plain -- broken open by the gates east and west
    and the narrower notches north and south."""

    def gate(x, z):
        return abs(z) < 8.0 and abs(x) > RIM_IN - 6.0

    def bowl(x, z):
        r = _r(x, z)
        if r < LAKE_R - 2.0:
            return None
        if r < SHORE_R:
            return 0.6
        if gate(x, z):
            return 0.6 + (0.4 if r > 90.0 else 0.0)
        if r < RIM_CREST:
            return 2.0 + 1.6 * int((r - RIM_IN) / 4.0)
        if r < RIM_OUT:
            return 9.8 + (0.4 if math.sin(math.atan2(x, z) * 9.0) > 0.6 else 0.0)
        if r < PLAIN_R + 2.0:
            return max(1.0, 8.4 - 1.4 * int((r - RIM_OUT) / 4.0))
        return None

    def inner(x, z):
        """Inside the lake's square hole: from the bed up."""
        r = _r(x, z)
        if r < LAKE_R - 2.0:
            return None
        h = bowl(x, z)
        return h

    # inside the hole the columns stand on the lake bed; outside on the plate
    columns(isle, (0.0, CRATER_SQ, -CRATER_SQ, CRATER_SQ), inner, keep=keep, cell=(3.6, 4.6), colours=ROCK,
            caps=0.02, base=SEABED, lowest=0.4, jitter=0.05, quant=0.2)
    ring = [(CRATER_SQ, SHORE_X, NORTH, SOUTH), (0.0, CRATER_SQ, CRATER_SQ, SOUTH), (0.0, CRATER_SQ, NORTH, -CRATER_SQ)]
    for area in ring:
        columns(isle, area, bowl, keep=keep, cell=(3.6, 4.6), colours=ROCK, caps=0.03, jitter=0.05, quant=0.2)


def _veins(isle: Isle) -> None:
    """Crystals grown out of the crater's terraces, and star-gold veins in
    the rock -- what the star left behind when it struck."""
    b = isle.b
    for k, (a, r) in enumerate(((0.35, 52.0), (0.75, 57.0), (1.2, 53.5), (1.9, 60.0), (2.35, 55.0), (2.75, 64.0),
                                (0.55, 66.0), (1.5, 68.0), (2.2, 67.0))):
        x, z = math.sin(a) * r, -math.cos(a) * r
        top = isle.top(x, z, 20.0)
        for sx in (1.0, -1.0):
            X = sx * x
            h = 2.4 + (k % 3) * 1.0
            b.box([X, top + h / 2.0, z], [1.2, h, 1.2], CRYSTAL[k % 4], material="neon", alpha=0.85)
            b.box([X + sx * 0.9, top + h * 0.35, z + 0.5], [0.7, h * 0.7, 0.7], CRYSTAL[(k + 1) % 4], material="neon",
                  alpha=0.85)
            b.box([X - sx * 0.6, top + h * 0.25, z - 0.8], [0.6, h * 0.5, 0.6], CRYSTAL[(k + 2) % 4], material="neon",
                  alpha=0.85)
    for k, (a, r) in enumerate(((0.95, 50.6), (1.65, 50.6), (2.5, 50.6), (0.15, 50.6))):
        x, z = math.sin(a) * r, -math.cos(a) * r
        top = isle.top(x, z, 20.0)
        for sx in (1.0, -1.0):
            b.box([sx * x, top + 0.1, z], [2.4, 0.2, 0.6], STARGOLD, material="metal", collide=False)


def _wayside(isle: Isle) -> None:
    """Lanterns on posts through the gates in the rim, cairns along the
    crest."""
    b = isle.b
    for sgn in (-1.0, 1.0):
        for x in (52.0, 60.0, 68.0, 76.0, 84.0, 92.0):
            for z in (-6.6, 6.6):
                X = sgn * x
                top = isle.top(X, z, 12.0)
                b.cyl([X, top + 2.4, z], [0.4, 4.8, 0.4], TIMBER)
                b.box([X, top + 4.95, z], [0.8, 0.3, 0.8], IRON, material="metal")
                b.box([X, top + 5.55, z], [0.6, 0.9, 0.6], LAMP, material="neon")
                b.box([X, top + 6.15, z], [0.8, 0.3, 0.8], IRON, material="metal")
    for k, a in enumerate((0.55, 1.05, 2.1, 2.6)):
        x, z = math.sin(a) * 75.0, -math.cos(a) * 75.0
        top = isle.top(x, z, 20.0)
        for sx in (1.0, -1.0):
            X = sx * x
            for j, (w, h) in enumerate(((2.4, 1.0), (1.8, 0.9), (1.2, 0.8), (0.7, 0.7))):
                b.box([X, top + sum(hh for _, hh in ((2.4, 1.0), (1.8, 0.9), (1.2, 0.8), (0.7, 0.7))[:j]) + h / 2.0, z],
                      [w, h, w], STONE[(k + j) % 3])


# ================================================================= the star
def _star(isle: Isle) -> None:
    """The fallen star on its islet in the lake: a dark, pitted stone the
    size of a house, glowing in its cracks, crystals grown up round it; the
    idol's altar at its foot; causeways out to it east and west."""
    b = isle.b
    rng = isle.rng
    # the islet: tiers of rock up out of the lake
    tops = ((ISLET, 0.6), (ISLET - 2.5, 1.8), (ISLET - 4.5, 3.0))
    for k, (r, top) in enumerate(tops):
        b.box([0.0, (SEABED + top) / 2.0, 0.0], [2 * r, top - SEABED, 2 * r], ROCK[k % 4], studs=True)

    def tier(x, z):
        m = max(abs(x), abs(z))
        return 3.0 if m < ISLET - 4.5 else (1.8 if m < ISLET - 2.5 else 0.6)

    y = 3.0
    # the star: a lumpy dark mass, glowing seams, a crust of scorch
    sx, sz = STAR
    parts = [(0.0, 0.0, 0.0, 11.0, 8.0, 9.6), (3.8, 0.0, 1.2, 5.4, 6.0, 5.6), (-4.0, 0.0, -1.4, 5.0, 5.8, 5.4),
             (0.4, 8.0, -0.8, 7.0, 4.0, 6.4), (-1.6, 12.0, 0.6, 3.8, 2.6, 3.6)]
    for k, (dx, dy, dz, w, h, d) in enumerate(parts):
        b.box([sx + dx, y + dy + h / 2.0, sz + dz], [w, h, d], ("#1e1c26", "#2a2632", "#24202c")[k % 3])
    for k, (dx, dy, dz, w, h, d) in enumerate(((0.0, 1.2, 4.82, 0.4, 5.2, 0.08), (-2.2, 3.2, 4.82, 3.4, 0.4, 0.08),
                                               (1.4, 2.0, 4.82, 0.4, 3.4, 0.08), (5.52, 1.6, -1.0, 0.08, 4.0, 0.4),
                                               (-5.52, 2.0, -2.0, 0.08, 3.4, 0.4), (0.4, 12.02, -0.8, 4.0, 0.08, 0.4),
                                               (-2.6, 5.0, 4.82, 2.4, 0.4, 0.08), (2.0, 9.0, 2.42, 0.4, 2.4, 0.08))):
        b.box([sx + dx, y + dy + h / 2.0, sz + dz], [w, h, d], "#ff9a3a" if k % 2 else "#7ad8ff", material="neon",
              collide=False)
    # crystals round it
    for k in range(14):
        a = k * math.tau / 14.0 + 0.3
        r = 8.4 + (k % 3) * 1.0
        x, z = sx + math.sin(a) * r, sz + math.cos(a) * r
        if abs(x) < 4.0 and z > sz + 3.0:
            continue
        if max(abs(x), abs(z)) > ISLET - 0.8:
            continue
        base = tier(x, z)
        h = 2.0 + (k * 7 % 5) * 0.8
        b.box([x, base + h / 2.0, z], [1.0, h, 1.0], CRYSTAL[k % 4], material="neon", alpha=0.85)
        b.box([x + 0.8, base + h * 0.3, z + 0.3], [0.6, h * 0.6, 0.6], CRYSTAL[(k + 1) % 4], material="neon",
              alpha=0.85)
    isle.idol(0.0, y, 5.6, colour=STONE[0])
    # the causeways: stones out from the shore to the islet
    for sgn in (-1.0, 1.0):
        for k in range(6):
            x0 = ISLET + 1.0 + k * 4.0
            x0, x1 = sorted((sgn * x0, sgn * (x0 + 3.4)))
            top = 0.4 if k % 2 == 0 else 0.2
            b.box([(x0 + x1) / 2.0, (SEABED + top) / 2.0, 0.0], [x1 - x0, top - SEABED, 4.6], STONE[k % 3], studs=True)
            if k % 2 == 0:
                b.box([(x0 + x1) / 2.0, (SEABED + top) / 2.0, 3.4], [1.2, top - 0.2 - SEABED, 1.2], STONE[1])


# ========================================================== the observatory
def _observatory(isle: Isle) -> None:
    """The astronomers' observatory on the north rim: a square stone tower
    on a platform of the rim's own rock, its door to the south, the dome
    open in a slit over it; inside, the telescope's pier, the desk with the
    star charts (the telescope and the orrery are rigs)."""
    b = isle.b
    cx, cz = OBS
    base = 9.6
    b.box([cx, base / 2.0, cz], [26.0, base, 22.0], STONE[1], studs=True)
    y = base
    R = 7.0
    hgt = 9.0
    # the walls: north, east and west whole, south with the door
    b.box([cx, y + hgt / 2.0, cz - R + 0.5], [2 * R, hgt, 1.0], STONE[0])
    for sx in (-1.0, 1.0):
        b.box([cx + sx * (R - 0.5), y + hgt / 2.0, cz], [1.0, hgt, 2 * R - 2.0], STONE[2])
    holed_wall(b, "x", cz + R - 0.5, 1.0, cx - R, cx + R, y, y + hgt, STONE[0], holes=[(cx - 3.0, cx + 3.0, y, y + 6.4)])
    # windows: slits in the east and west walls
    for sx in (-1.0, 1.0):
        b.box([cx + sx * (R + 0.04), y + 5.0, cz], [0.08, 3.0, 0.8], "#0a0e1c", collide=False)
    # a cornice round the top, the dome's drum, the dome in two halves with a slit between
    for r in ((cx - R - 0.4, cx + R + 0.4, cz - R - 0.4, cz - R + 0.6), (cx - R - 0.4, cx + R + 0.4, cz + R - 0.6, cz + R + 0.4),
              (cx - R - 0.4, cx - R + 0.6, cz - R + 0.6, cz + R - 0.6), (cx + R - 0.6, cx + R + 0.4, cz - R + 0.6, cz + R - 0.6)):
        b.box([(r[0] + r[1]) / 2.0, y + hgt + 0.3, (r[2] + r[3]) / 2.0], [r[1] - r[0], 0.6, r[3] - r[2]], STONE[2])
    for sx in (-1.0, 1.0):
        b.sphere([cx + sx * 2.1, y + hgt + 0.6, cz], [6.4, 8.4, 13.0], "#c8ccd8", material="metal", collide=False)
    # inside: the floor, the telescope's pier, a desk with star charts on it
    b.box([cx, y + 0.2, cz], [2 * R - 2.0, 0.4, 2 * R - 2.0], PLANK, studs=True)
    b.cyl([cx, y + 1.8, cz - 2.0], [2.0, 2.8, 2.0], STONE[2])
    b.box([cx + 3.4, y + 1.6, cz + 2.6], [3.0, 0.2, 2.0], "#6a4a2a")
    b.box([cx + 3.4, y + 1.73, cz + 2.6], [2.6, 0.06, 1.6], "#e8dcb8", collide=False, decal="pb_map")
    for dx in (-1.2, 1.2):
        for dz in (-0.8, 0.8):
            b.box([cx + 3.4 + dx, y + 0.95, cz + 2.6 + dz], [0.2, 1.1, 0.2], "#5a3a1a")
    b.box([cx - 4.4, y + 1.3, cz + 3.4], [1.6, 1.8, 1.6], "#7a5a38", decal="planks")


# =============================================================== the henge
def _henge(isle: Isle) -> None:
    """The starwatchers' henge on the south rim: standing stones in a
    ring, lintels across some, the altar stone in the middle."""
    b = isle.b
    cx, cz = HENGE
    base = 9.6
    b.box([cx, base / 2.0, cz], [30.0, base, 24.0], STONE[1], studs=True)
    y = base
    R = 9.0
    for k in range(10):
        a = k * math.tau / 10.0 + math.pi / 10.0
        x, z = cx + math.sin(a) * R, cz + math.cos(a) * R
        h = 7.0 if k in (0, 9, 4, 5) else (5.6 if k % 2 else 6.2)
        b.box([x, y + h / 2.0, z], [1.6, h, 1.6], STONE[k % 3])
    # the two trilithons, north and south across the ring: a lintel on each pair
    xe = math.sin(math.pi / 10.0) * R + 0.8
    for zz in (cz + math.cos(math.pi / 10.0) * R, cz - math.cos(math.pi / 10.0) * R):
        b.box([cx, y + 7.4, zz], [2 * xe, 0.8, 1.6], STONE[2], studs=True)
    b.box([cx, y + 0.6, cz], [4.0, 1.2, 2.4], STONE[0])
    b.box([cx, y + 1.25, cz], [3.6, 0.1, 2.0], "#b8b0c8", collide=False)


# ================================================================ the camps
def _camps(isle: Isle) -> None:
    """The star-miners' camp on each plain: tents, a fire, crates of
    star-gold ore, the mine's mouth in the rim's slope with rails running
    in and a cart on them, small craters other stars have made."""
    b = isle.b
    for sgn in (-1.0, 1.0):
        def X(x, sgn=sgn):
            return sgn * x

        # tents: a stepped A of canvas on the ground, a pole poking out of the top
        for k, (x, z) in enumerate(((94.0, -34.0), (100.0, -26.0), (94.0, 30.0))):
            top = isle.top(X(x), z, 4.0)
            for j, (w, h) in enumerate(((4.4, 1.2), (3.0, 1.2), (1.6, 1.2))):
                b.box([X(x), top + 0.6 + j * 1.2, z], [w, h, 5.0], CANVAS[(k + j) % 3])
            b.cyl([X(x), top + 4.0, z], [0.3, 1.6, 0.3], TIMBER)
        # the fire, ringed with stones, a kettle over it
        b.cyl([X(100.0), 0.2, 4.0], [2.4, 0.4, 2.4], STONE[1])
        b.box([X(100.0), 0.5, 4.0], [1.0, 0.4, 1.0], "#ff8a3a", material="neon")
        # crates of ore and star-gold
        for k, (x, z) in enumerate(((88.0, -20.0), (90.4, -19.0), (89.2, -16.6))):
            b.box([X(x), 1.1, z], [2.2, 2.2, 2.2], "#7a5a38", decal="planks")
        b.box([X(90.4), 2.5, -19.0], [1.8, 0.6, 1.8], STARGOLD, material="metal")
        # the mine's mouth in the rim's slope: a timber frame, the dark beyond,
        # rails running out of it
        x0, x1 = sorted((X(MINE[0]), X(MINE[1])))
        z0, z1 = MINE[2], MINE[3]
        face = x1 if sgn > 0 else x0
        b.box([(x0 + x1) / 2.0, 3.5, (z0 + z1) / 2.0], [x1 - x0, 7.0, z1 - z0], ROCK[0], studs=True)
        b.box([face + sgn * 0.04, 2.6, (z0 + z1) / 2.0], [0.08, 5.0, 4.0], "#06080e", collide=False)
        for dz in (-2.4, 2.4):
            b.box([face + sgn * 0.3, 2.8, (z0 + z1) / 2.0 + dz], [0.6, 5.6, 0.6], TIMBER)
        b.box([face + sgn * 0.3, 5.9, (z0 + z1) / 2.0], [0.6, 0.6, 5.6], TIMBER)
        for dz in (-0.7, 0.7):
            xa, xb = sorted((face, face + sgn * 9.0))
            b.box([(xa + xb) / 2.0, isle.top(face + sgn * 4.0, (z0 + z1) / 2.0, 3.0) + 0.06, (z0 + z1) / 2.0 + dz],
                  [xb - xa, 0.12, 0.2], IRON, material="metal", collide=False)
        # small craters: a ring of scorched rock, a glowing crystal in the pit
        for k, (x, z, r) in enumerate(((96.0, -62.0, 4.0), (90.0, 58.0, 3.6), (104.0, -4.0, 3.0))):
            for j in range(6):
                a = j * math.tau / 6.0
                b.box([X(x) + math.sin(a) * r, 0.45, z + math.cos(a) * r], [2.4, 0.9, 2.4], SCORCH)
            b.box([X(x), 0.6, z], [0.9, 1.2, 0.9], CRYSTAL[k % 4], material="neon", alpha=0.85)


# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    b = isle.b
    for sgn in (-1.0, 1.0):
        X = sgn
        isle.dig(X * 96.0, None, -82.0, "the north plain")
        isle.dig(X * 96.0, None, 82.0, "the south plain")
        isle.dig(X * 92.0, None, 44.0, "below the rim")
        isle.dig(X * 46.0, None, -14.0, "the crater shore")
        isle.dig(X * 46.0, None, 14.0, "the crater shore")
        isle.dig(X * 60.0, None, -60.0, "on the rim")
        isle.dig(X * 60.0, None, 60.0, "on the rim")
        isle.loot(X * 89.2, 2.2, -16.6, "bar", "the miners' ore")
        isle.loot(X * 100.0, None, 10.0, "any", "the miners' fire")
        isle.loot(X * 96.0, None, -59.6, "gem", "a little crater")
        isle.loot(X * 90.0, None, 60.4, "gem", "a little crater")
        isle.loot(X * 74.0, None, -30.0, "any", "the crest")
        isle.loot(X * 74.0, None, 30.0, "any", "the crest")
        b.mark("crater", X * 96.0, 0.0, -62.0)
        b.mark("crater", X * 90.0, 0.0, 58.0)
        b.mark("crater", X * 104.0, 0.0, -4.0)
        b.mark("crater", X * 60.0, 0.0, -40.0)
        b.mark("crater", X * 60.0, 0.0, 40.0)
        b.mark("crater", X * 30.0, 0.0, 0.0)
    isle.dig(0.0, None, -90.0, "behind the observatory")
    isle.dig(0.0, None, 90.0, "behind the henge")
    isle.loot(0.0, 9.6 + 0.4, -72.0, "gem", "the observatory")
    isle.loot(0.0, 9.6 + 1.2, 75.0, "gem", "the altar stone")
    b.mark("crater", 0.0, 0.0, -60.0)
    b.mark("crater", 0.0, 0.0, 60.0)


# ================================================================== life
def _life(isle: Isle) -> None:
    b = isle.b
    # the sky: the stars (and the pirates' constellation), the aurora, the
    # moon, a comet, shooting stars now and then
    b.rig("starfall_stars", 0.0, 0.0, 0.0, n=280, r=430.0)
    b.rig("starfall_aurora", -40.0, 60.0, -380.0, w=560.0, n=28, seed=1.0)
    b.rig("starfall_aurora", 260.0, 50.0, -300.0, w=300.0, n=16, seed=4.0, yaw=-0.7)
    b.rig("starfall_moon", 220.0, 170.0, -360.0)
    b.rig("starfall_comet", -260.0, 120.0, 300.0, yaw=0.5)
    b.rig("starfall_shooters", 0.0, 60.0, 0.0, seed=3.0)
    # the star: its heat, motes off it and the crystals, its light on the lake
    sx, sz = STAR
    b.rig("starfall_glow", sx, 3.0, sz)
    b.rig("starfall_motes", sx, 3.0, sz, n=16, r=7.0, seed=2.0)
    b.rig("starfall_lake", 0.0, SEA_TOP, 0.0, r=30.0)
    # the observatory: the telescope out of the dome, the orrery inside
    b.rig("starfall_telescope", OBS[0], 9.6 + 9.0, OBS[1] - 1.0)
    b.rig("starfall_orrery", OBS[0] - 3.4, 9.6 + 0.4, OBS[1] + 1.6)
    # the henge: owls on the trilithons, the astronomer at her telescope
    xe = math.sin(math.pi / 10.0) * 9.0
    for z, yaw in ((HENGE[1] + math.cos(math.pi / 10.0) * 9.0, 0.0), (HENGE[1] - math.cos(math.pi / 10.0) * 9.0, math.pi)):
        b.rig("starfall_owls", xe, 9.6 + 7.8, z, yaw=yaw, seed=z)
    b.rig("starfall_astronomer", 3.6, 9.6, HENGE[1] - 2.6, yaw=math.pi)
    for sgn in (-1.0, 1.0):
        X = sgn
        # the camps: fires, lanterns on the tent poles, fireflies, the cart at the mine
        b.rig("starfall_fire", X * 100.0, 0.7, 4.0, seed=sgn)
        for x, z in ((94.0, -34.0), (100.0, -26.0), (94.0, 30.0)):
            top = isle.top(X * x, z, 8.0)
            b.rig("starfall_lamps", X * x, top + 4.8, z + 2.6, seed=x + z)
        face = (MINE[1] if sgn > 0 else -MINE[1])
        b.rig("starfall_cart", face + X * 1.6, isle.top(face + X * 4.0, (MINE[2] + MINE[3]) / 2.0, 3.0),
              (MINE[2] + MINE[3]) / 2.0, yaw=sgn * math.pi / 2.0, len=6.0, seed=sgn * 3.0)
        for x, z in ((96.0, -76.0), (90.0, 72.0), (104.0, 40.0)):
            b.rig("starfall_fireflies", X * x, isle.top(X * x, z, 8.0), z, n=14, r=10.0, seed=sgn * x + z)
        # motes off the little craters' crystals and the crater's shore crystals
        for x, z in ((96.0, -62.0), (90.0, 58.0), (104.0, -4.0)):
            b.rig("starfall_motes", X * x, 0.6, z, n=6, r=2.0, seed=sgn * z)
        # fireflies about the lanterns through the gate in the rim
        b.rig("starfall_fireflies", X * 72.0, isle.top(X * 72.0, 0.0, 12.0), 0.0, n=10, r=8.0, seed=sgn * 7.0)
        b.rig("rr_surf", X * (SHORE_X + 6.5), SEA_TOP + 0.3, 0.0, w=SOUTH - NORTH - 10.0, yaw=sgn * math.pi / 2.0)
    for z in (NORTH - 6.5, SOUTH + 6.5):
        b.rig("rr_surf", 0.0, SEA_TOP + 0.3, z, w=2 * SHORE_X - 10.0, yaw=0.0 if z > 0 else math.pi)


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, 0.0, "the fallen star"), (0.0, -75.0, "the observatory")):
        b.landmark(x, z, name)
    b.camera(0.0, 50.0, 118.0, 0.0, 6.0, -10.0)
    b.camera(-100.0, 30.0, 60.0, -20.0, 6.0, -10.0)
    b.camera(44.0, 24.0, -44.0, 0.0, 6.0, 0.0)
    b.camera(0.0, 14.0, 40.0, 0.0, 6.0, 0.0)
    b.extra.update({"twist": "meteors", "water": SEA_TOP, "meteors_every": [38.0, 52.0], "meteors_for": 28.0,
                    "radiant": [-60.0, 170.0, -320.0], "warn": 6.0, "accent": "#9ad8ff",
                    "twist_line": "the stars are falling"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5FA)
    isle = Isle(b, rng)
    _land(isle)
    _edges(isle)
    keep = [(-ISLET - 2.0, ISLET + 2.0, -ISLET - 2.0, ISLET + 2.0), (-41.4, 41.4, -2.6, 2.6), MINE,
            (MINE[1], MINE[1] + 10.0, -22.6, -19.4),
            (91.0, 97.0, -37.0, -31.0), (97.0, 103.0, -29.0, -23.0), (91.0, 97.0, 27.0, 33.0),
            (97.0, 103.0, 1.0, 7.0), (86.0, 92.4, -22.0, -14.0),
            (90.0, 102.0, -68.0, -56.0), (84.0, 96.0, 52.0, 64.0), (99.0, 109.0, -9.0, 1.0),
            (OBS[0] - 13.0, OBS[0] + 13.0, OBS[1] - 11.0, OBS[1] + 11.0),
            (HENGE[0] - 15.0, HENGE[0] + 15.0, HENGE[1] - 12.0, HENGE[1] + 12.0)]
    _crater(isle, keep + [mirror(r) for r in keep])
    _star(isle)
    _veins(isle)
    _wayside(isle)
    _observatory(isle)
    _henge(isle)
    _camps(isle)
    _treasure(isle)
    _life(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
