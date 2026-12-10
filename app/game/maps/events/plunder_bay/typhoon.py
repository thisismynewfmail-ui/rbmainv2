"""Typhoon Stilts: a fishing village standing on stilts in a lagoon, with a
typhoon coming in.  The sky is green-black and low, the rain is going
sideways, the palms are bent over and the sea is breaking white right over
the bars.  In the middle of the lagoon the Wind Shrine stands on its rock:
red pillars, lattice walls, a great bronze gong, the idol on its altar.
All round it the village -- houses of planks and rusty tin up on their
stilts, verandas and boardwalks between them, the market deck under its
roof, washing lines, fish drying on racks, sampans tied up and pulling at
their ropes -- and out on the bars, the typhoon signal mast, the boat shed,
palms and crab pots.  The boardwalks have no rails.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -104 ~~~~~~~~~~~~~~~ the sea, breaking ~~~~~~~~~~~~~~~~
    z  -94 ====bar====  ===bar (signal mast)===  ====bar====
    z  -64   house  house  house     |     house  house  house
   SCARLET   spine ---- market ---( SHRINE )--- market ---- spine   BLUE
    QUEEN    spit (watchtower)    rock            (watchtower) spit  MARLIN
    z   64   house  house  house     |     house  house  house
    z   94 ====bar====  ===bar (boat shed)=====  ====bar====

The halves are mirror images.

The twist is the typhoon (``extra["twist"] = "typhoon"``,
app/game/worlds/plunder_twists.py): gusts from a quarter called just
before each shove everybody in the open -- nothing solid close upwind --
off the boardwalks, tear chests out of carriers' hands and skitter loose
treasure downwind.  The houses, the shrine's lattice, the market stalls,
the boat shed and the rock's tiers are the lee.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, flight, gable, holed_wall, rect, slab
from .common import (IRON, PLANK, ROPE, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, TRIM, Isle, galleon)
from .wilds import Keep, lumps, mirror, stairs, tiers

HALF = (170.0, 120.0)
SKY = {"top": "#34443f", "horizon": "#93a596", "sun": [0.3, 0.35, 0.5], "clouds": 1.0, "tint": "#d6e2d4"}
AMBIENT = "#aab4aa"
GROUND = "#cdbd92"
FOG = 330.0

SAND = "#cdbd92"
SAND_WET = "#b0a078"
LAGOON = "#3a7a6a"
SEA = "#2e6a74"
ROCK = ("#6a6e62", "#5e6258", "#7a7c70", "#54584e")
BOARDS = ("#8a6a46", "#7a5c3c", "#9a7a52")
POST = "#5a4630"
TINS = ("#a8503a", "#3a6a9a", "#4a8a5a", "#c89a3a", "#8a3a2e")
WALLS = ("#c8a878", "#a8c0b0", "#d8c098", "#b89a70", "#9ab0c0")
LACQUER = "#b8302a"
GOLD = "#e0b040"
TILE = "#9a3a2a"
BAMBOO = "#c8b060"
PALM_TRUNK = "#7a5a38"
LAMP = "#ffcf7a"

FLOOR = 3.2                                   # the village's decks and boardwalks
BED = SEABED
ROCK_TIERS = (1.0, 3.2, 5.4, 7.6)             # the shrine rock's tiers
ROCK_RECTS = [(-26.0, 26.0, -26.0, 26.0), (-22.0, 22.0, -22.0, 22.0), (-17.0, 17.0, -17.0, 17.0),
              (-12.0, 12.0, -12.0, 12.0)]
SHRINE = (-10.0, 10.0, -8.0, 8.0)
SPIT = (94.0, SHORE_X, -34.0, 34.0)
BAR_N = [(52.0, SHORE_X, -104.0, -84.0), (-40.0, 40.0, -104.0, -84.0)]
BAR_S = [(52.0, SHORE_X, 84.0, 104.0), (-40.0, 40.0, 84.0, 104.0)]
BAR_Y = 0.8
SPIT_Y = 0.8
MARKET = (44.0, 78.0, -14.0, 14.0)
HALL = (50.0, 72.0, -9.0, 9.0)
SPINE = (58.2, 61.8)                          # the spines' x (north and south from the market)
# the houses of the east half: (rect, doors, roof colour index, kind)
HOUSES = [((40.0, 54.0, -64.0, -52.0), ("z+",), 0, "gable"),
          ((62.0, 78.0, -72.0, -58.0), ("z+",), 1, "terrace"),
          ((84.0, 96.0, -64.0, -52.0), ("x-", "x+"), 2, "gable"),
          ((40.0, 54.0, 52.0, 64.0), ("z-",), 3, "gable"),
          ((62.0, 78.0, 58.0, 72.0), ("z-",), 4, "tank"),
          ((84.0, 96.0, 52.0, 64.0), ("x-", "x+"), 0, "gable"),
          ((24.0, 38.0, -54.0, -42.0), ("z+",), 3, "gable"),
          ((24.0, 38.0, 42.0, 54.0), ("z-",), 1, "gable"),
          ((64.0, 70.0, -42.0, -36.0), ("x-",), 4, "gable"),
          ((64.0, 70.0, 36.0, 42.0), ("x-",), 2, "gable"),
          ((80.0, 90.0, 8.0, 18.0), ("z-",), 1, "gable"),
          ((80.0, 90.0, -18.0, -8.0), ("z+",), 3, "gable")]
TOWER = (96.0, 102.0, -30.0, -24.0)           # the watchtower on the spit
TOWER_TOP = 12.0
SHED = (-14.0, 14.0, 86.0, 98.0)              # the boat shed on the south bar
MAST = (0.0, -94.0)                           # the typhoon signal mast on the north bar
PALMS: list = []                              # (x, top, z) of every palm, for the crowns (rigs)


def _both(r):
    return [r, mirror(r)]


def _zm(r):
    """A rectangle's twin across z = 0."""
    return (r[0], r[1], -r[3], -r[2])


# ============================================================== the water
def _seas():
    hx, hz = HALF
    m = 16.0
    out = [(-hx - m, hx + m, -hz - m, -104.0), (-hx - m, hx + m, 104.0, hz + m),
           (-hx - m, -SHORE_X, -104.0, 104.0), (SHORE_X, hx + m, -104.0, 104.0),
           (-94.0, 94.0, -84.0, 84.0)]
    for sgn in (-1.0, 1.0):
        for r in ((94.0, SHORE_X, -84.0, -34.0), (94.0, SHORE_X, 34.0, 84.0), (40.0, 52.0, -104.0, -84.0),
                  (40.0, 52.0, 84.0, 104.0)):
            out.append(r if sgn > 0 else mirror(r))
    return out


def _land(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    seas = _seas()
    isle.land(SAND, holes=seas, soil="#8a7a58")
    for r in seas:
        slab(b, r, BED, 3.0, SAND_WET, studs=True)
        inner = r[0] >= -94.0 and r[1] <= 94.0 and r[2] >= -84.0 and r[3] <= 84.0
        isle.water(r, BED, colour=LAGOON if inner else SEA, alpha=0.62)
    for x0, x1, z0, z1 in ((-hx - m - 300.0, -hx - m, -hz - m - 300.0, hz + m + 300.0),
                           (hx + m, hx + m + 300.0, -hz - m - 300.0, hz + m + 300.0),
                           (-hx - m, hx + m, -hz - m - 300.0, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + 300.0)):
        b.box([(x0 + x1) / 2.0, (BED - 6.0 + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - BED + 6.0, z1 - z0], SEA, material="glass", alpha=0.62, collide=False)
    # the bars and the spits: sand raised a little, beaches stepping down
    # into the lagoon and the sea
    lands = BAR_N + BAR_S + [SPIT]
    for r in list(lands):
        for rr in ([r, mirror(r)] if r[0] > 0 else [r]):
            top = SPIT_Y if rr in (SPIT, mirror(SPIT)) else BAR_Y
            b.box([(rr[0] + rr[1]) / 2.0, top / 2.0, (rr[2] + rr[3]) / 2.0], [rr[1] - rr[0], top, rr[3] - rr[2]],
                  SAND, studs=True)
    for sgn in (-1.0, 1.0):
        def S(r, sgn=sgn):
            return r if sgn > 0 else mirror(r)
        # the spit's lagoon side and the bars' lagoon and sea sides
        for r, side in (((94.0, SHORE_X, -34.0, 34.0), "x-"), ((52.0, SHORE_X, -104.0, -84.0), "z+"),
                        ((52.0, SHORE_X, 84.0, 104.0), "z-"), ((52.0, SHORE_X, -104.0, -84.0), "z-"),
                        ((52.0, SHORE_X, 84.0, 104.0), "z+")):
            _shelf(isle, S(r), side)
        # the shore where the walkways come in
        for k, top in enumerate((-1.0, -2.0)):
            xa, xb = sorted((sgn * (SHORE_X + 3.0 * k), sgn * (SHORE_X + 3.0 * (k + 1))))
            b.box([(xa + xb) / 2.0, (BED + top) / 2.0, 0.0], [xb - xa, top - BED, 68.0], SAND_WET, studs=True)
    for r, side in (((-40.0, 40.0, -104.0, -84.0), "z+"), ((-40.0, 40.0, -104.0, -84.0), "z-"),
                    ((-40.0, 40.0, 84.0, 104.0), "z-"), ((-40.0, 40.0, 84.0, 104.0), "z+")):
        _shelf(isle, r, side)


def _shelf(isle: Isle, area, side: str) -> None:
    """A beach going down into the water on ``side`` of ``area``: two strips
    a step lower each, standing on the bed."""
    b = isle.b
    x0, x1, z0, z1 = area
    for k, top in enumerate((-1.0, -2.0)):
        a, c = k * 3.0, (k + 1) * 3.0
        if side == "x-":
            r = (x0 - c, x0 - a, z0, z1)
        elif side == "x+":
            r = (x1 + a, x1 + c, z0, z1)
        elif side == "z-":
            r = (x0, x1, z0 - c, z0 - a)
        else:
            r = (x0, x1, z1 + a, z1 + c)
        # cut where the water over it changes (each piece wholly under one sheet)
        xs = [r[0]] + [c for c in (-94.0, 94.0) if r[0] < c < r[1]] + [r[1]]
        for xa, xb in zip(xs, xs[1:]):
            b.box([(xa + xb) / 2.0, (BED + top) / 2.0, (r[2] + r[3]) / 2.0], [xb - xa, top - BED, r[3] - r[2]],
                  SAND if k == 0 else SAND_WET, studs=True)


def _edges(isle: Isle) -> None:
    """The outer reef where the sea breaks, and far off, islands in the
    murk."""
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    for k in range(22):
        z = -hz - m + (k + 0.5) * (2 * hz + 2 * m) / 22.0
        h = rng.choice((-0.6, 0.4, 1.4, 2.6, 4.0))
        d = (2 * hz + 2 * m) / 22.0 - rng.uniform(1.0, 4.0)
        w = rng.uniform(5.0, m - 3.0)
        jit = rng.uniform(-1.5, 1.5)
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0 + jit), (BED + h) / 2.0, z], [w, h - BED, d], ROCK[k % 4], studs=True)
    for k in range(26):
        x = -hx + (k + 0.5) * 2 * hx / 26.0
        for sgn in (-1.0, 1.0):
            h = rng.choice((-0.6, 0.6, 1.6, 3.0))
            b.box([x, (BED + h) / 2.0, sgn * (hz + m / 2.0) + rng.uniform(-1.5, 1.5)],
                  [2 * hx / 26.0 - rng.uniform(1.0, 4.0), h - BED, rng.uniform(5.0, m - 3.0)], ROCK[(k + 1) % 4],
                  studs=True)
    skirt(b, hx, hz, "#1e4a52", top=BED - 3.05)


# ============================================================= the shrine
def _shrine(isle: Isle) -> None:
    """The Wind Shrine on its rock in the middle of the lagoon: four tiers
    of rock with stairs up every side, the shrine on top -- red pillars,
    lattice walls north and south, a two-tier roof of red tiles, the gong,
    the idol's altar."""
    b = isle.b
    insets = [(0.0, 0.0, 0.0, 0.0), (4.0, 4.0, 4.0, 4.0), (9.0, 9.0, 9.0, 9.0), (14.0, 14.0, 14.0, 14.0)]
    tiers(isle, ROCK_RECTS[0], ROCK_TIERS, ROCK, insets=insets, base=BED)
    # stairs: tier 1 to 2 and 2 to 3 on every side; tier 0 to 1 north and south
    for k, (outer, inner) in enumerate(((26.0, 22.0), (22.0, 17.0), (17.0, 12.0))):
        y0, y1 = ROCK_TIERS[k], ROCK_TIERS[k + 1]
        sides = ("z-", "z+") if k == 0 else ("x-", "x+", "z-", "z+")
        for side in sides:
            if side in ("x-", "x+"):
                s = -1.0 if side == "x-" else 1.0
                stairs(isle, "x", s * outer, s * inner, -2.4, 2.4, y0, y1, ROCK[2], rise=0.8)
            else:
                s = -1.0 if side == "z-" else 1.0
                stairs(isle, "z", s * outer, s * inner, -2.4, 2.4, y0, y1, ROCK[2], rise=0.8)
    # boulders on the lower tier
    for k, (x, z) in enumerate(((-23.5, -14.0), (23.5, -14.0), (-23.5, 14.0), (23.5, 14.0), (-14.0, -23.5),
                                (14.0, -23.5), (-14.0, 23.5), (14.0, 23.5))):
        b.box([x, ROCK_TIERS[0] + 0.9, z], [2.6, 1.8, 2.4], ROCK[k % 4], studs=True)
    # the shrine
    x0, x1, z0, z1 = SHRINE
    y = ROCK_TIERS[3]
    slab(b, (x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), y + 0.4, 0.4, "#8a8a7e", studs=True)
    y += 0.4
    for x in (x0 + 0.6, -3.4, 3.4, x1 - 0.6):
        for z in (z0 + 0.6, z1 - 0.6):
            b.cyl([x, y + 3.3, z], [1.0, 6.6, 1.0], LACQUER)
            b.box([x, y + 0.2, z], [1.4, 0.4, 1.4], GOLD, material="metal")
    # lattice walls north and south between the pillars: a dado, a top
    # rail, upright slats and two thinner cross slats
    for sz in (z0 + 0.6, z1 - 0.6):
        for xa, xb in ((x0 + 1.1, -3.9), (-2.9, -1.8), (1.8, 2.9), (3.9, x1 - 1.1)):
            b.box([(xa + xb) / 2.0, y + 0.6, sz], [xb - xa, 1.2, 0.4], "#a8885a")
            b.box([(xa + xb) / 2.0, y + 5.0, sz], [xb - xa, 0.8, 0.4], LACQUER)
            if xb - xa < 2.0:
                b.box([(xa + xb) / 2.0, y + 2.9, sz], [xb - xa, 3.4, 0.4], "#c8a878")
                continue
            n = int(round((xb - xa) / 1.0))
            for j in range(n + 1):
                x = xa + 0.12 + j * (xb - xa - 0.24) / n
                b.box([x, y + 2.9, sz], [0.24, 3.4, 0.4], "#c8a878")
            for yy in (y + 2.42, y + 3.62):
                b.box([(xa + xb) / 2.0, yy, sz], [xb - xa, 0.24, 0.3], "#c8a878")
    # the roof: a lintel round the top, two tiers of tiles, a gold ridge
    b.box([0.0, y + 7.0, 0.0], [x1 - x0 + 0.4, 0.8, z1 - z0 + 0.4], LACQUER)
    b.box([0.0, y + 7.7, 0.0], [x1 - x0 + 4.0, 0.6, z1 - z0 + 4.0], TILE, studs=True)
    b.box([0.0, y + 8.4, 0.0], [x1 - x0 + 1.0, 0.8, z1 - z0 + 1.0], TILE)
    b.box([0.0, y + 9.2, 0.0], [x1 - x0 - 4.0, 0.8, z1 - z0 - 3.0], TILE, studs=True)
    b.box([0.0, y + 10.0, 0.0], [x1 - x0 - 7.0, 0.8, 2.0], TILE)
    b.box([0.0, y + 10.6, 0.0], [x1 - x0 - 6.0, 0.4, 0.6], GOLD, material="metal")
    for x in (-(x1 - x0 - 6.0) / 2.0, (x1 - x0 - 6.0) / 2.0):
        b.box([x, y + 11.3, 0.0], [0.6, 1.0, 0.6], GOLD, material="metal")
        b.box([x * 1.08, y + 12.0, 0.0], [0.6, 0.6, 0.6], GOLD, material="metal")
    for e in (-1.0, 1.0):
        for f in (-1.0, 1.0):
            b.box([e * (x1 - x0 + 2.0) / 2.0, y + 8.2, f * (z1 - z0 + 2.0) / 2.0], [1.0, 0.4, 1.0], GOLD,
                  material="metal", collide=False)
    # the idol's altar, the gong's frame (the gong is a rig), incense
    isle.idol(0.0, y, 2.0, colour="#c8a878")
    for x in (-3.0, 3.0):
        b.cyl([x, y + 3.0, -5.0], [0.6, 6.0, 0.6], LACQUER)
    b.box([0.0, y + 6.1, -5.0], [6.8, 0.6, 0.8], LACQUER)
    b.box([0.0, y + 6.5, -5.0], [7.4, 0.2, 1.0], GOLD, material="metal")
    # lanterns hung under the eaves on short chains
    for x in (x0 + 0.6, x1 - 0.6):
        for z in (z0 - 1.2, z1 + 1.2):
            b.box([x, y + 7.1, z], [0.12, 0.6, 0.12], IRON, material="metal", collide=False)
    # a pine on the rock, bent by every typhoon that ever came
    for x in (-19.5, 19.5):
        b.cyl([x, ROCK_TIERS[1] + 3.0, -19.5], [1.0, 6.0, 1.0], "#5a4430")
        b.box([x * 1.06, ROCK_TIERS[1] + 6.4, -19.0], [4.6, 1.2, 3.4], "#2e5a34")
        b.box([x * 1.12, ROCK_TIERS[1] + 7.2, -18.6], [3.0, 0.9, 2.4], "#3a6a3e")


# ========================================================== the village
def _posts(isle: Isle, r, top: float, step: float = 6.0) -> None:
    b = isle.b
    x0, x1, z0, z1 = r
    xs = [x0 + 0.6, x1 - 0.6]
    n = int((x1 - x0) // step)
    for k in range(1, n):
        xs.append(x0 + k * (x1 - x0) / n)
    zs = [z0 + 0.6, z1 - 0.6]
    n = int((z1 - z0) // step)
    for k in range(1, n):
        zs.append(z0 + k * (z1 - z0) / n)
    for x in xs:
        for z in (zs if (x1 - x0) < 6.0 or (z1 - z0) < 6.0 else (z0 + 0.6, z1 - 0.6)):
            b.cyl([x, (BED + top) / 2.0, z], [0.8, top - BED, 0.8], POST)


def deck(isle: Isle, r, top: float = FLOOR, colour: str = "", posts: bool = True) -> None:
    """A plank deck (a veranda, a boardwalk) on posts down to the bed."""
    b = isle.b
    rng = isle.rng
    slab(b, r, top, 0.4, colour or BOARDS[rng.randrange(3)], studs=True)
    if posts:
        _posts(isle, r, top - 0.4)


def house(isle: Isle, r, doors, roof: str, kind: str, wall: str) -> None:
    """A stilt house: posts, a plank floor, board walls with a door on each
    of ``doors`` and windows with shutters, a rusty tin roof -- a gable, or
    a flat roof with a parapet to stand on and a stair up the outside
    (``terrace``), or the same with the village's water tank on it
    (``tank``)."""
    b = isle.b
    x0, x1, z0, z1 = r
    y = FLOOR
    h = 6.2
    slab(b, r, y, 0.5, BOARDS[1], studs=True)
    _posts(isle, r, y - 0.5)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for side in ("z-", "z+", "x-", "x+"):
        door = side in doors
        if side in ("z-", "z+"):
            at = z0 + 0.25 if side == "z-" else z1 - 0.25
            q = (x1 - x0) / 4.0
            holes = [(cx - 1.6, cx + 1.6, y, y + 5.6)] if door else [(cx - 1.0, cx + 1.0, y + 2.2, y + 4.2)]
            holes += [(cx - q - 1.0, cx - q + 1.0, y + 2.2, y + 4.2), (cx + q - 1.0, cx + q + 1.0, y + 2.2, y + 4.2)] \
                if door else []
            holed_wall(b, "x", at, 0.5, x0, x1, y, y + h, wall, holes=holes)
        else:
            at = x0 + 0.25 if side == "x-" else x1 - 0.25
            holes = [(cz - 1.6, cz + 1.6, y, y + 5.6)] if door else [(cz - 1.0, cz + 1.0, y + 2.2, y + 4.2)]
            holed_wall(b, "z", at, 0.5, z0 + 0.5, z1 - 0.5, y, y + h, wall, holes=holes)
    # an awning of tin over each door, a water jar beside it
    for side in doors:
        if side in ("z-", "z+"):
            out = 1.0 if side == "z+" else -1.0
            face = z1 if side == "z+" else z0
            za, zb = sorted((face, face + out * 1.8))
            b.box([cx, y + 6.0, (za + zb) / 2.0], [5.4 if kind == "gable" else 4.2, 0.2, zb - za], roof, collide=False)
            b.cyl([cx + 3.2, y + 0.8, face + out * 0.9], [1.2, 1.6, 1.2], "#8a5a3a")
        else:
            out = 1.0 if side == "x+" else -1.0
            face = x1 if side == "x+" else x0
            xa, xb = sorted((face, face + out * 1.8))
            b.box([(xa + xb) / 2.0, y + 6.0, cz], [xb - xa, 0.2, 5.4], roof, collide=False)
            b.cyl([face + out * 0.9, y + 0.8, cz + 3.2], [1.2, 1.6, 1.2], "#8a5a3a")
    # inside: a sleeping platform, a chest, a lamp on the wall
    b.box([x0 + 2.4, y + 0.5, cz], [3.6, 1.0, z1 - z0 - 3.0], BOARDS[2])
    b.box([x1 - 1.8, y + 0.8, z0 + 1.8], [2.0, 1.6, 1.6], "#7a4a28")
    b.box([x1 - 0.75, y + 3.6, z0 + 1.6], [0.5, 1.0, 0.8], LAMP, material="neon")
    if kind == "gable":
        slab(b, (x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), y + h + 0.4, 0.4, roof)
        gable(b, (x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), y + h + 0.4, roof,
              "x" if x1 - x0 >= z1 - z0 else "z", tiers=3, rise=1.0, overhang=0.6)
    else:
        top = y + h + 0.4
        slab(b, (x0, x1, z0, z1), top, 0.4, "#8a8a80", studs=True)
        front = "z+" if "z+" in doors else "z-"
        east = x1 > 0
        # the stair up along the front wall, on the veranda, to the corner
        # away from the middle of the island; the parapet open over it
        far = x1 - 0.5 if east else x0 + 0.5
        near = far - (5.0 if east else -5.0)
        za, zb = (z1 + 0.5, z1 + 3.5) if front == "z+" else (z0 - 3.5, z0 - 0.5)
        stairs(isle, "x", near, far, za, zb, y, top, BOARDS[0], rise=0.9)
        gap = (x1 - 4.4, x1) if east else (x0, x0 + 4.4)
        edge = (z1 - 0.5, z1) if front == "z+" else (z0, z0 + 0.5)
        back = (z0, z0 + 0.5) if front == "z+" else (z1 - 0.5, z1)
        pieces = [(x0, x1, back[0], back[1]), (x0, x0 + 0.5, z0 + 0.5, z1 - 0.5), (x1 - 0.5, x1, z0 + 0.5, z1 - 0.5)]
        pieces.append((x0 + 0.5, gap[0], edge[0], edge[1]) if east else (gap[1], x1 - 0.5, edge[0], edge[1]))
        for rr in pieces:
            if rr[1] - rr[0] > 0.1:
                b.box([(rr[0] + rr[1]) / 2.0, top + 0.6, (rr[2] + rr[3]) / 2.0], [rr[1] - rr[0], 1.2, rr[3] - rr[2]],
                      wall)
        if kind == "tank":
            b.cyl([cx - 1.0, top + 2.6, cz - 1.0], [5.2, 5.2, 5.2], "#7a8a8a", material="metal")
            b.cyl([cx - 1.0, top + 5.4, cz - 1.0], [5.6, 0.4, 5.6], "#5a6a6a", material="metal")


def _walkways(isle: Isle) -> None:
    """The boardwalks, verandas and the market deck: all at the village's
    level, no rails, posts down to the bed; water stairs down off the
    dead ends."""
    b = isle.b
    for sgn in (-1.0, 1.0):
        def R(x0, x1, z0, z1, sgn=sgn):
            xa, xb = sorted((sgn * x0, sgn * x1))
            return (xa, xb, z0, z1)
        # the shrine rock to the market, the market to the spit
        rr = R(22.0, 26.0, -1.8, 1.8)
        b.box([(rr[0] + rr[1]) / 2.0, (ROCK_TIERS[0] + FLOOR) / 2.0, 0.0], [rr[1] - rr[0], FLOOR - ROCK_TIERS[0], 3.6],
              ROCK[1], studs=True)
        deck(isle, R(26.0, 44.0, -1.8, 1.8))
        deck(isle, R(78.0, 90.0, -1.8, 1.8))
        xa, xb = sorted((sgn * 90.0, sgn * 94.0))
        flight(b, "x", sgn * 90.0, sgn * 94.0, -1.8, 1.8, FLOOR, SPIT_Y, BOARDS[0], fill=-1.0, rise=0.8)
        # the market deck
        deck(isle, R(*MARKET), colour=BOARDS[2])
        for zs in (1.0, -1.0):
            # a spine north (and south) to the houses
            z0, z1 = sorted((zs * 14.0, zs * 80.0))
            deck(isle, R(SPINE[0], SPINE[1], z0, z1))
            # verandas in front of the houses
            for r in ((40.0, 58.2, -52.0, -48.0), (61.8, 78.0, -58.0, -54.0), (78.0, 84.0, -64.0, -50.0),
                      (96.0, 102.0, -64.0, -52.0), (98.2, 101.8, -52.0, -38.0)):
                rr = r if zs < 0 else _zm(r)
                deck(isle, R(*rr))
            # a branch from the shrine walk to the house by the rock, the net
            # hut off the spine, the tea house off the spit walk
            for r in ((32.2, 35.8, -38.2, -1.8), (24.0, 38.0, -42.0, -38.2), (61.8, 64.0, -42.0, -36.0),
                      (80.0, 90.0, -8.0, -1.8)):
                rr = r if zs < 0 else _zm(r)
                deck(isle, R(*rr))
            # the spine's water stairs at its far end, and the walk's stairs down to the spit
            zz = zs * 80.0
            flight(b, "z", zz, zz + zs * 4.0, sgn * SPINE[0] if sgn > 0 else -SPINE[1],
                   sgn * SPINE[1] if sgn > 0 else -SPINE[0], FLOOR, BAR_Y, BOARDS[1], fill=-1.0, rise=0.8)
            zw = zs * 38.0
            xa, xb = sorted((sgn * 98.2, sgn * 101.8))
            flight(b, "z", zw, zw + zs * -4.0, xa, xb, FLOOR, SPIT_Y, BOARDS[0], fill=-1.0, rise=0.8)
    # posts for the washing lines on the verandas
    for sgn in (-1.0, 1.0):
        for x, z in ((42.0, -49.0), (52.0, -49.0), (42.0, 49.0), (52.0, 49.0), (63.0, -55.5), (67.5, -55.5),
                     (63.0, 55.5), (67.5, 55.5)):
            b.cyl([sgn * x, FLOOR + 2.8, z], [0.3, 5.6, 0.3], POST)
    # the market hall: a tin roof on posts over the middle of the deck, stalls under it
    for sgn in (-1.0, 1.0):
        x0, x1, z0, z1 = HALL
        X0, X1 = sorted((sgn * x0, sgn * x1))
        for x in (X0 + 0.6, (X0 + X1) / 2.0, X1 - 0.6):
            for z in (z0 + 0.6, z1 - 0.6):
                b.cyl([x, FLOOR + 3.4, z], [0.9, 6.8, 0.9], LACQUER)
        slab(b, (X0 - 1.0, X1 + 1.0, z0 - 1.0, z1 + 1.0), FLOOR + 7.2, 0.4, TINS[3])
        gable(b, (X0 - 1.0, X1 + 1.0, z0 - 1.0, z1 + 1.0), FLOOR + 7.2, TINS[3], "x", tiers=3, rise=1.0,
              overhang=0.4)
        # stalls: counters with baskets, crates of fish, a lucky cat on one
        for k, (x, z) in enumerate(((54.0, -5.0), (54.0, 5.0), (68.0, -5.0), (68.0, 5.0))):
            X = sgn * x
            b.box([X, FLOOR + 1.0, z], [5.0, 2.0, 2.4], BOARDS[k % 3])
            b.box([X, FLOOR + 2.06, z], [5.0, 0.12, 2.4], ["#c8b070", "#9ab0a0", "#d0a070", "#b0b0a0"][k], collide=False)
            for j in (-1.4, 0.0, 1.4):
                b.cyl([X + j, FLOOR + 2.4, z], [1.0, 0.6, 1.0], BAMBOO)
        for z in (-12.0, 12.0):
            for x in (47.0, 75.0):
                X = sgn * x
                b.box([X, FLOOR + 1.1, z], [2.2, 2.2, 2.2], "#8a6a3a", decal="planks")
                b.box([X, FLOOR + 2.8, z], [1.8, 1.2, 1.8], "#9a7a4a", decal="planks")


def _village(isle: Isle) -> None:
    for sgn in (-1.0, 1.0):
        for k, (r, doors, roof, kind) in enumerate(HOUSES):
            rr = r if sgn > 0 else mirror(r)
            dd = tuple({"x-": "x+", "x+": "x-"}.get(d, d) if sgn < 0 else d for d in doors)
            house(isle, rr, dd, TINS[(roof + (0 if sgn > 0 else 2)) % len(TINS)], kind,
                  WALLS[(k + (0 if sgn > 0 else 1)) % len(WALLS)])
    _tower(isle)


def _tower(isle: Isle) -> None:
    """The watchtower on each spit: a squat stone tower with a flight up
    its south face and one up its east (west) face to the lookout on top,
    under a tin roof on four posts."""
    b = isle.b
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * TOWER[0], sgn * TOWER[1]))
        z0, z1 = TOWER[2], TOWER[3]
        mid = (SPIT_Y + TOWER_TOP) / 2.0 + 0.4
        b.box([(x0 + x1) / 2.0, (SPIT_Y + TOWER_TOP) / 2.0, (z0 + z1) / 2.0], [x1 - x0, TOWER_TOP - SPIT_Y, z1 - z0],
              ROCK[2], studs=True)
        inner, outer = (x0, x1) if sgn > 0 else (x1, x0)
        out = 1.0 if sgn > 0 else -1.0
        flight(b, "x", inner, outer, z1, z1 + 3.0, SPIT_Y, mid, ROCK[0], fill=SPIT_Y, rise=0.8)
        ca, cb = sorted((outer, outer + out * 3.0))
        b.box([(ca + cb) / 2.0, (SPIT_Y + mid) / 2.0, z1 + 1.5], [3.0, mid - SPIT_Y, 3.0], ROCK[3], studs=True)
        flight(b, "z", z1, z0, ca, cb, mid, TOWER_TOP, ROCK[0], fill=SPIT_Y, rise=0.8)
        # the lookout's parapet (open where the stair comes up), its roof on posts
        for rr in ((x0, x1, z0, z0 + 0.4), (inner if sgn > 0 else inner - 0.4, inner + 0.4 if sgn > 0 else inner,
                                             z0 + 0.4, z1)):
            b.box([(rr[0] + rr[1]) / 2.0, TOWER_TOP + 0.6, (rr[2] + rr[3]) / 2.0], [rr[1] - rr[0], 1.2, rr[3] - rr[2]],
                  ROCK[1])
        for x, z in ((inner + out * 0.6, z1 - 0.6), (inner + out * 0.6, z0 + 0.9), (outer - out * 0.6, z1 - 0.6)):
            b.cyl([x, TOWER_TOP + 3.0, z], [0.7, 6.0, 0.7], POST)
        slab(b, (x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), TOWER_TOP + 6.4, 0.4, TINS[1])
        b.box([(x0 + x1) / 2.0, TOWER_TOP + 6.6, (z0 + z1) / 2.0], [x1 - x0 - 1.0, 0.4, z1 - z0 - 1.0], TINS[1])


# ================================================================ the bars
def _bars(isle: Isle) -> None:
    """Out on the bars: palms, crab pots, rocks the sea breaks on; the
    typhoon signal mast on the north bar, the boat shed on the south one."""
    b = isle.b
    rng = isle.rng
    # the signal mast: a tall mast in a stone footing, a yard across it
    mx, mz = MAST
    b.box([mx, BAR_Y + 0.8, mz], [4.0, 1.6, 4.0], ROCK[2], studs=True)
    b.cyl([mx, BAR_Y + 1.6 + 11.0, mz], [1.0, 22.0, 1.0], POST)
    b.cyl([mx, BAR_Y + 1.6 + 18.0, mz], [0.5, 12.0, 0.5], POST, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.box([mx, BAR_Y + 1.6 + 22.3, mz], [0.6, 0.6, 0.6], GOLD, material="metal", collide=False)
    # the boat shed: a long tin roof on posts, a back wall, a sampan on its slip
    x0, x1, z0, z1 = SHED
    y = BAR_Y
    for x in (x0 + 0.6, 0.0, x1 - 0.6):
        for z in (z0 + 0.6, z1 - 1.2):
            b.cyl([x, y + 3.6, z], [0.9, 7.2, 0.9], POST)
    holed_wall(b, "x", z1 - 0.3, 0.6, x0, x1, y, y + 7.2, WALLS[3], holes=[(-2.0, 2.0, y + 2.4, y + 4.4)])
    for sx in (x0, x1 - 0.6):
        b.box([sx + 0.3, y + 3.6, (z0 + 4.0 + z1 - 1.8) / 2.0], [0.6, 7.2, z1 - 1.8 - z0 - 4.0], WALLS[3])
    slab(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), y + 7.6, 0.4, TINS[0])
    gable(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), y + 7.6, TINS[0], "x", tiers=3, rise=0.9, overhang=0.4)
    for x in (-1.8, 1.8):
        b.box([x, y + 0.3, (z0 + z1) / 2.0], [0.6, 0.6, z1 - z0 - 2.0], TIMBER)
    # the sampan on the slip
    b.box([0.0, y + 1.3, 92.0], [5.0, 1.4, 9.0], "#6a4a2e")
    b.box([0.0, y + 2.1, 92.0], [4.0, 0.2, 8.0], BOARDS[2])
    b.box([0.0, y + 1.3, 97.2], [3.0, 1.0, 1.4], "#6a4a2e")
    b.box([0.0, y + 3.2, 91.0], [3.6, 2.0, 3.0], BAMBOO)
    # palms, rocks, crab pots
    for sgn in (-1.0, 1.0):
        for x, z, y in ((60.0, -92.0, BAR_Y), (76.0, -98.0, BAR_Y), (98.0, -90.0, BAR_Y), (106.0, -100.0, BAR_Y),
                        (64.0, 94.0, BAR_Y), (80.0, 100.0, BAR_Y), (100.0, 92.0, BAR_Y), (106.0, 86.0, BAR_Y),
                        (26.0, -98.0, BAR_Y), (34.0, 90.0, BAR_Y), (109.0, 31.0, SPIT_Y), (109.0, 8.0, SPIT_Y)):
            px, pz = sgn * (x + rng.uniform(-0.8, 0.8)), z + rng.uniform(-0.8, 0.8)
            h = rng.uniform(10.0, 13.0)
            b.cyl([px, y + h / 2.0, pz], [1.1, h, 1.1], PALM_TRUNK)
            PALMS.append((px, y + h, pz))
        # poles for the nets hung to dry
        for x in (77.0, 83.0):
            b.cyl([sgn * x, BAR_Y + 2.3, -92.0], [0.4, 4.6, 0.4], POST)
        for x, z, s in ((88.0, -101.0, 3.4), (70.0, -88.0, 2.4), (92.0, 98.0, 3.0), (16.0, -100.0, 2.6),
                        (20.0, 100.0, 2.8)):
            b.box([sgn * x, BAR_Y + s * 0.4, z], [s * 1.2, s * 0.8, s], ROCK[int(s * 10) % 4], studs=True)
        for x, z in ((84.0, -88.0), (86.5, -88.5), (85.0, 89.0)):
            b.box([sgn * x, BAR_Y + 0.6, z], [1.6, 1.2, 1.6], BAMBOO)
            b.box([sgn * x, BAR_Y + 1.25, z], [1.2, 0.1, 1.2], "#5a4a2a", collide=False)


# ============================================================ the lagoon
def _lagoon(isle: Isle) -> None:
    """Net pens floating on log frames, fish traps of bamboo stakes, crags
    round the foot of the shrine rock."""
    b = isle.b
    for sgn in (-1.0, 1.0):
        for zs in (-1.0, 1.0):
            # a pen: a frame of logs on the water, nets under it, a post at each corner
            x0, x1 = sorted((sgn * 40.0, sgn * 52.0))
            z0, z1 = sorted((zs * 26.0, zs * 36.0))
            mid = (x0 + x1) / 2.0
            for r in ((x0, x1, z0, z0 + 0.8), (x0, x1, z1 - 0.8, z1), (x0, x0 + 0.8, z0 + 0.8, z1 - 0.8),
                      (x1 - 0.8, x1, z0 + 0.8, z1 - 0.8), (mid - 0.4, mid + 0.4, z0 + 0.8, z1 - 0.8)):
                b.box([(r[0] + r[1]) / 2.0, -0.85, (r[2] + r[3]) / 2.0], [r[1] - r[0], 0.7, r[3] - r[2]], "#7a5a3a")
            for x in (x0 + 0.4, x1 - 0.4):
                for z in (z0 + 0.4, z1 - 0.4):
                    b.cyl([x, (-0.5 + 1.6) / 2.0, z], [0.5, 2.1, 0.5], POST)
            for xa, xb in ((x0 + 0.8, mid - 0.4), (mid + 0.4, x1 - 0.8)):
                b.box([(xa + xb) / 2.0, -2.0, (z0 + z1) / 2.0], [xb - xa, 1.4, z1 - z0 - 1.6], "#5a6a5a",
                      material="glass", alpha=0.35, collide=False)
            # a fish trap: two fences of stakes in a V, its mouth to the open lagoon
            apex = (sgn * 90.0, zs * 28.0)
            for end in ((sgn * 78.0, zs * 24.0), (sgn * 78.0, zs * 32.0)):
                n = 10
                for k in range(n):
                    u = (k + 0.5) / n
                    x = end[0] + (apex[0] - end[0]) * u
                    z = end[1] + (apex[1] - end[1]) * u
                    b.cyl([x, (BED + 1.2) / 2.0, z], [0.35, 1.2 - BED, 0.35], BAMBOO)
    # crags round the foot of the rock, in the water
    for k, (x, z, w, h) in enumerate(((28.5, -16.0, 3.4, 2.4), (28.0, 13.0, 3.0, 1.6), (17.0, -28.5, 3.6, 3.0),
                                      (9.0, 28.4, 3.0, 2.0))):
        for sx in (1.0, -1.0):
            xx = sx * x
            b.box([xx, (BED + h) / 2.0, z], [w, h - BED, w * 0.8], ROCK[k % 4], studs=True)
            b.box([xx + sx * w * 0.6, (BED + h * 0.6) / 2.0, z + w * 0.3], [w * 0.4, h * 0.6 - BED, w * 0.4],
                  ROCK[(k + 1) % 4], studs=True)


def _shores(isle: Isle) -> None:
    """Dunes on the bars and the spits, driftwood, a beached sampan, the
    spit's spirit house, baskets, a capstan."""
    b = isle.b
    rng = isle.rng
    keep = Keep([], margin=1.0)
    for x, top, z in PALMS:
        keep.add((x - 2.0, x + 2.0, z - 2.0, z + 2.0))
    for r in (SHED, (-3.0, 3.0, -97.0, -85.0), (-3.0, 3.0, 85.0, 91.0)):
        keep.add(r)
    for sgn in (-1.0, 1.0):
        for r in ((26.0, 34.0, -98.0, -90.0), (84.0, 92.0, -99.0, -91.0), (26.0, 34.0, 90.0, 98.0),
                  (84.0, 92.0, 90.0, 98.0), (100.0, 108.0, -18.0, -10.0), (100.0, 108.0, 18.0, 26.0),
                  (82.0, 92.0, -102.0, -86.0), (68.0, 74.0, -91.0, -85.0), (88.0, 96.0, 94.0, 102.0),
                  (13.0, 19.0, -103.0, -97.0), (17.0, 23.0, 97.0, 103.0), (74.0, 86.0, -95.0, -89.0),
                  (66.0, 74.0, -104.0, -94.0), (94.0, SHORE_X, 10.0, 20.0), (94.0, SHORE_X, -20.0, -10.0),
                  (TOWER[0] - 1.0, TOWER[1] + 4.0, TOWER[2] - 1.0, TOWER[3] + 4.0), (96.0, 104.0, -40.0, -30.0),
                  (96.0, 104.0, 30.0, 40.0), (88.0, 96.0, -4.0, 4.0), (104.0, 110.0, -29.0, -23.0),
                  (104.0, 110.0, 0.0, 6.0), (95.0, 101.0, 25.0, 31.0), (76.0, 84.0, -92.0, -88.0),
                  (32.0, 40.0, 88.0, 96.0), (96.0, 104.0, 94.0, 102.0)):
            keep.add(r if sgn > 0 else mirror(r))
    regions = [((54.0, 110.0, -102.0, -86.0), BAR_Y), ((54.0, 110.0, 86.0, 102.0), BAR_Y),
               ((2.0, 38.0, -102.0, -86.0), BAR_Y), ((2.0, 38.0, 86.0, 102.0), BAR_Y),
               ((96.0, 110.0, -32.0, 32.0), SPIT_Y)]
    for region, base in regions:
        for _ in range(7):
            for _try in range(30):
                w, d = rng.uniform(4.0, 7.5), rng.uniform(3.5, 6.5)
                x = rng.uniform(region[0] + w / 2.0, region[1] - w / 2.0)
                z = rng.uniform(region[2] + d / 2.0, region[3] - d / 2.0)
                r = (x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
                if not keep.free(r) or not keep.free(mirror(r)):
                    continue
                h = rng.uniform(0.4, 0.7)
                colour = SAND if rng.random() < 0.6 else "#d8c8a0"
                for sx in (1.0, -1.0):
                    b.box([sx * x, base + h / 2.0, z], [w, h, d], colour, studs=True)
                    b.box([sx * x, base + h * 1.4, z], [w * 0.6, h * 0.8, d * 0.6], "#d8c8a0", studs=True)
                    b.box([sx * x + sx * w * 0.08, base + h * 1.8 + 0.06, z], [w * 0.3, 0.12, d * 0.3], "#7a9a4a",
                          collide=False)
                    keep.add((sx * x - w / 2.0, sx * x + w / 2.0, z - d / 2.0, z + d / 2.0))
                break
    for sgn in (-1.0, 1.0):
        X = sgn
        # driftwood
        for x, z, L in ((80.0, -90.0, 7.0), (36.0, 92.0, 6.0), (100.0, 98.0, 5.0)):
            xa, xb = sorted((X * (x - L / 2.0), X * (x + L / 2.0)))
            b.cyl([(xa + xb) / 2.0, BAR_Y + 0.45, z], [0.9, xb - xa, 0.9], "#9a8a72", r=[0.0, 0.0, math.pi / 2.0])
        # a sampan hauled up on the north bar
        b.box([X * 70.0, BAR_Y + 0.7, -100.0], [3.0, 1.4, 8.0], "#6a4a2e")
        b.box([X * 70.0, BAR_Y + 1.5, -100.0], [2.4, 0.2, 7.2], BOARDS[2])
        b.box([X * 70.0, BAR_Y + 0.6, -95.4], [2.0, 1.2, 1.2], "#6a4a2e")
        # the spit's spirit house on its post, baskets, a capstan
        b.cyl([X * 107.0, SPIT_Y + 2.0, -26.0], [0.5, 4.0, 0.5], LACQUER)
        b.box([X * 107.0, SPIT_Y + 4.5, -26.0], [1.8, 1.0, 1.6], GOLD, material="metal")
        b.box([X * 107.0, SPIT_Y + 5.3, -26.0], [2.2, 0.6, 2.0], TILE)
        for x, z in ((106.0, 2.0), (107.4, 3.2), (106.6, 4.4)):
            b.cyl([X * x, SPIT_Y + 0.6, z], [1.1, 1.2, 1.1], BAMBOO)
        b.cyl([X * 98.0, SPIT_Y + 0.9, 28.0], [2.0, 1.8, 2.0], TIMBER)
        b.cyl([X * 98.0, SPIT_Y + 2.0, 28.0], [2.6, 0.4, 2.6], POST)


# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    for sgn in (-1.0, 1.0):
        X = sgn
        isle.dig(X * 30.0, BAR_Y, -94.0, "the north bar")
        isle.dig(X * 88.0, BAR_Y, -95.0, "the north bar")
        isle.dig(X * 30.0, BAR_Y, 94.0, "the south bar")
        isle.dig(X * 88.0, BAR_Y, 94.0, "the south bar")
        isle.dig(X * 104.0, SPIT_Y, -14.0, "the spit")
        isle.dig(X * 104.0, SPIT_Y, 22.0, "the spit")
        isle.dig(X * 18.0, ROCK_TIERS[1], -18.0, "the shrine rock")
        isle.loot(X * 47.0, FLOOR, -58.0, "any", "the net-maker's house")
        isle.loot(X * 70.0, FLOOR, -65.0, "bar", "the headman's house")
        isle.loot(X * 70.0, FLOOR + 6.6, -65.0, "gem", "the headman's roof")
        isle.loot(X * 90.0, FLOOR, -58.0, "any", "the smokehouse")
        isle.loot(X * 47.0, FLOOR, 58.0, "any", "the fisherman's house")
        isle.loot(X * 70.0, FLOOR, 65.0, "bar", "the water-tank house")
        isle.loot(X * 90.0, FLOOR, 58.0, "any", "the net loft")
        isle.loot(X * 61.0, FLOOR, 0.0, "any", "the market")
        isle.loot(X * 99.0, TOWER_TOP, -27.0, "gem", "the watchtower")
    isle.dig(0.0, BAR_Y, -88.0, "under the signal mast")
    isle.dig(0.0, BAR_Y, 88.0, "the boat shed")
    isle.loot(0.0, ROCK_TIERS[3] + 0.4, -2.5, "gem", "the Wind Shrine")
    isle.loot(0.0, BAR_Y + 2.2, 93.0, "bar", "the sampan in the shed")


# ================================================================== life
def _life(isle: Isle) -> None:
    b = isle.b
    y = ROCK_TIERS[3] + 0.4
    for k, (x, top, z) in enumerate(PALMS):
        b.rig("typhoon_palms", x, top, z, seed=k * 1.3)
    for sgn in (-1.0, 1.0):
        X = sgn
        for z in (-1.0, 1.0):
            b.rig("typhoon_laundry", X * 42.0, FLOOR + 5.2, z * 49.0, q=(X * 52.0, FLOOR + 5.2, z * 49.0), n=5,
                  seed=sgn * 3.0 + z)
            b.rig("typhoon_laundry", X * 63.0, FLOOR + 5.2, z * 55.5, q=(X * 67.5, FLOOR + 5.2, z * 55.5), n=3,
                  seed=sgn * 11.0 + z)
            b.rig("typhoon_fish", X * 81.0, FLOOR, z * 60.0, w=4.4, yaw=0.0, seed=sgn * 5.0 + z)
            b.rig("typhoon_sampans", X * 55.6, SEA_TOP, z * 34.0, n=2, gap=9.0, yaw=0.0 if z < 0 else math.pi,
                  seed=sgn * 7.0 + z)
        b.rig("typhoon_sampans", X * 74.0, SEA_TOP, 20.0, n=1, yaw=math.pi / 2.0, seed=sgn * 13.0)
        b.rig("typhoon_nets", X * 80.0, BAR_Y, -92.0, w=6.0, h=4.0, yaw=0.0, seed=sgn * 17.0)
        b.rig("typhoon_socks", X * (TOWER[0] + TOWER[1]) / 2.0, TOWER_TOP + 6.8, (TOWER[2] + TOWER[3]) / 2.0)
        b.rig("typhoon_socks", X * 61.0, FLOOR + 10.2, 0.0)
        # shutters on the front windows of the north houses and the back of the south ones
        for x, z, yaw in ((43.5, -51.9, 0.0), (50.5, -51.9, 0.0), (90.0, -64.1, math.pi), (43.5, 51.9, math.pi),
                          (50.5, 51.9, math.pi), (90.0, 64.1, 0.0)):
            b.rig("typhoon_shutters", X * x, FLOOR + 3.2, z, yaw=yaw, seed=sgn * x + z,
                  colour=("#3a6a5a", "#8a3a2e", "#2a5a8a")[int(abs(x)) % 3])
        for z in (-108.0, 108.0):
            b.rig("typhoon_breakers", X * 82.0, SEA_TOP, z, w=56.0, yaw=0.0 if z < 0 else math.pi, seed=sgn * 2.0 + z * 0.01)
        b.rig("rr_surf", X * (SHORE_X + 6.5), SEA_TOP + 0.3, 0.0, w=68.0, yaw=sgn * math.pi / 2.0)
    for z in (-108.0, 108.0):
        b.rig("typhoon_breakers", 0.0, SEA_TOP, z, w=80.0, yaw=0.0 if z < 0 else math.pi, seed=z * 0.03, every=5.2)
    # the shrine: its gong, lanterns under the eaves, chimes
    b.rig("typhoon_gong", 0.0, y + 5.8, -5.0)
    for x in (SHRINE[0] + 0.6, SHRINE[1] - 0.6):
        for z in (SHRINE[2] - 1.2, SHRINE[3] + 1.2):
            b.rig("typhoon_lanterns", x, y + 6.8, z, seed=x + z)
    for x in (-11.4, 11.4):
        b.rig("typhoon_chimes", x, y + 7.4, 0.0, seed=x)
    # the signals on the mast, the cat in the boat shed, the lucky cat in the market
    b.rig("typhoon_signals", MAST[0], BAR_Y + 1.6 + 18.0, MAST[1])
    b.rig("typhoon_cat", 6.0, BAR_Y, 96.0, yaw=math.pi)
    b.rig("typhoon_luckycat", 51.8, FLOOR + 2.12, -5.0, yaw=-math.pi / 2.0)
    b.rig("typhoon_debris", 0.0, FLOOR, 0.0, r=100.0, seed=3.0)
    b.rig("typhoon_rain", 0.0, 0.0, 0.0, r=120.0, n=5, seed=5.0)
    b.rig("typhoon_gulls", 0.0, 30.0, -60.0, r=50.0, n=3, seed=7.0)
    b.rig("typhoon_gulls", 0.0, 34.0, 60.0, r=50.0, n=3, seed=9.0)
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="storm", wind=[1.0, 0.6])


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, 0.0, "the Wind Shrine"), (0.0, -94.0, "the signal mast")):
        b.landmark(x, z, name)
    b.camera(0.0, 46.0, 116.0, 0.0, 6.0, -10.0)
    b.camera(-100.0, 26.0, 60.0, -20.0, 6.0, -10.0)
    b.camera(40.0, 22.0, -40.0, 0.0, 8.0, 0.0)
    b.camera(64.0, 12.0, 30.0, 40.0, 5.0, -10.0)
    b.extra.update({"twist": "typhoon", "water": SEA_TOP, "typhoon_every": [40.0, 54.0], "typhoon_for": 34.0,
                    "typhoon_from": 0.6, "warn": 6.0, "accent": "#7ad8c0", "twist_line": "the typhoon is here"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x7F0)
    isle = Isle(b, rng)
    PALMS.clear()
    _land(isle)
    _edges(isle)
    _shrine(isle)
    _walkways(isle)
    _village(isle)
    _bars(isle)
    _lagoon(isle)
    _shores(isle)
    _treasure(isle)
    _life(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
