"""Monkey King's Temple: a lost temple city at dawn, the mist lying in the
jungle and the light coming through it in shafts.  In the middle the
temple-mountain of the Monkey King: a moat of jade water round it, a
causeway across from each side between serpent balustrades, three
terraces of grey-gold sandstone with towers at the corners, roots of the
banyans pouring over the walls -- and on the crown the King himself in
gold, seated, his staff across his knees, the idol on the altar at his
feet.

North, his head: a statue's head as big as a house, fallen and half sunk
in the jungle, its back made into a stair; behind it the Gallery of a
Thousand Monkeys, a colonnade of statues and prayer wheels under the
cliffs.  On either wing the same: a tower with faces carved on it, a
library with its roof fallen in, a banyan with a platform up among its
roots, a bathing tank with lotuses.  South, the sea gate, and the beach.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -104   ====== jungle cliffs ======
    z  -90   ===== the Gallery of a Thousand Monkeys =====
    z  -70         ( the fallen head )
   SCARLET  tower         ~~~ moat ~~~             tower    BLUE
    QUEEN   library   ==[ THE TEMPLE-MOUNTAIN ]==  library  MARLIN
            banyan        ~~~ moat ~~~             banyan
            tank          ( the sea gate )         tank
    z   92   beach ~~~~~~~~~~~~~ the bay ~~~~~~~~~~~~~ beach

The halves are mirror images.

The twist is the monkeys (``extra["twist"] = "monkeys"``,
app/game/worlds/plunder_twists.py): the King's troop pours out of the
temple (``monkey_den`` marks) and snatches the treasure -- out of a
carrier's hands, or off the ground -- and runs it up to its hiding places
(``monkey_hoard``: the towers' tops, the banyan platforms, the fallen
head, the temple's terraces).  Hit one and it drops what it has.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, backdrop, holed_wall, rect, slab
from .common import (IRON, PLANK, SAND, SAND_WET, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, Isle, galleon)
from .wilds import (Keep, boulder, bush, canopy_tree, channel, clumps, fern, lamp, lumps, mound, stairs, tiers)

HALF = (170.0, 120.0)
SKY = {"top": "#7a90c0", "horizon": "#f8d4b8", "sun": [0.8, 0.16, -0.35], "clouds": 0.7, "tint": "#ffe8d8"}
AMBIENT = "#d0ccc4"
GROUND = "#4e8a3a"
FOG = 430.0

TURF = "#4e8a3a"
TURF2 = "#5a9644"
TURF3 = "#66a04e"
STONE = ("#c8aa76", "#b89a66", "#d8bc86", "#a88a5a")
STONE_DARK = "#7a6a52"
MOSS = "#4a7a32"
GOLD = "#e8b830"
GOLD_DARK = "#b88a20"
JADE = "#3a9a8a"
LOTUS = "#f4a8c8"
ROOT = "#8a6a4a"
JUNGLE = ("#2e6a2a", "#3a7a32", "#467e3a")
PATH = "#a89878"
LANTERN = "#ffd08a"

NORTH = -104.0
SOUTH = 92.0
MOAT_OUT = 44.0
MOAT_IN = 32.0
MOAT = [(-MOAT_OUT, MOAT_OUT, -MOAT_OUT, -MOAT_IN), (-MOAT_OUT, MOAT_OUT, MOAT_IN, MOAT_OUT),
        (-MOAT_OUT, -MOAT_IN, -MOAT_IN, MOAT_IN), (MOAT_IN, MOAT_OUT, -MOAT_IN, MOAT_IN)]
BED = -2.0
T_TOPS = (2.0, 4.5, 7.0)
T_RECTS = [(-30.0, 30.0, -30.0, 30.0), (-22.0, 22.0, -22.0, 22.0), (-13.0, 13.0, -13.0, 13.0)]
CAUSE_W = 4.0                   # half the causeways' width
GALLERY = (-96.0, 96.0, -96.0, -84.0)
HEAD = (-10.0, 10.0, -76.0, -62.0)
GATE_Z = (60.0, 68.0)
# the east wing (the west is its mirror)
TOWER_BASE = (60.0, 88.0, -66.0, -36.0)
TOWER = (68.0, 80.0, -60.0, -48.0)
TOWER_Y = 14.0
LIBRARY = (56.0, 82.0, -20.0, 2.0)
BANYAN = (98.0, 14.0)
BANYAN_Y = 10.0
TANK = (52.0, 70.0, 34.0, 50.0)


def _m(r):
    x0, x1, z0, z1 = r
    return (-x1, -x0, z0, z1)


def _both(r):
    return [r, _m(r)]


# ================================================================ the land
def _land(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    west = (-hx - m, -SHORE_X, -hz - m, hz + m)
    east = (SHORE_X, hx + m, -hz - m, hz + m)
    south = (-SHORE_X, SHORE_X, SOUTH, hz + m)
    isle.land(TURF, holes=[west, east, south] + MOAT + _both(TANK), soil="#5a4a34")
    for area in (west, east, south):
        slab(b, area, SEABED, 3.0, SAND_WET, studs=True)
    for k, top in enumerate((-1.0, -2.0)):
        colour = SAND if k == 0 else SAND_WET
        for sgn in (-1.0, 1.0):
            xa, xb = sorted((sgn * (SHORE_X + 3.0 * k), sgn * (SHORE_X + 3.0 * (k + 1))))
            b.box([(xa + xb) / 2.0, (SEABED + top) / 2.0, (NORTH + SOUTH + 6.0) / 2.0],
                  [xb - xa, top - SEABED, SOUTH + 6.0 - NORTH], colour, studs=True)
        za, zb = SOUTH + 3.0 * k, SOUTH + 3.0 * (k + 1)
        b.box([0.0, (SEABED + top) / 2.0, (za + zb) / 2.0], [2 * SHORE_X, top - SEABED, zb - za], colour, studs=True)
    for area in ((-hx, -SHORE_X, -hz, hz), (SHORE_X, hx, -hz, hz), (-SHORE_X, SHORE_X, SOUTH, hz)):
        isle.water(area, SEABED, colour="#2a7a8a", alpha=0.6)
    for x0, x1, z0, z1 in ((-hx - m - 300.0, -hx - m, -hz - m - 300.0, hz + m + 300.0),
                           (hx + m, hx + m + 300.0, -hz - m - 300.0, hz + m + 300.0),
                           (-hx - m, hx + m, hz + m, hz + m + 300.0)):
        b.box([(x0 + x1) / 2.0, (SEABED - 6.0 + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - SEABED + 6.0, z1 - z0], "#2a6a7a", material="glass", alpha=0.6, collide=False)
    # the moat, its jade water
    channel(isle, MOAT, BED, "#6a7a5a", JADE, alpha=0.66)
    # the bathing tanks: steps down into them on every side, water in the middle
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * TANK[0], sgn * TANK[1]))
        z0, z1 = TANK[2], TANK[3]
        rings = [(-0.7, 0.0), (-1.4, 2.0), (-2.4, 4.0)]
        for k, (top, inset) in enumerate(rings):
            outer = (x0 + inset, x1 - inset, z0 + inset, z1 - inset)
            if k + 1 < len(rings):
                ni = rings[k + 1][1]
                inner = (x0 + ni, x1 - ni, z0 + ni, z1 - ni)
                pieces = [(outer[0], outer[1], outer[2], inner[2]), (outer[0], outer[1], inner[3], outer[3]),
                          (outer[0], inner[0], inner[2], inner[3]), (inner[1], outer[1], inner[2], inner[3])]
            else:
                pieces = [outer]
            for r in pieces:
                slab(b, r, top, top + 5.0, STONE[k % 2], studs=True)
        inner = (x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0)
        b.box([(inner[0] + inner[1]) / 2.0, (-2.4 - 1.0) / 2.0 - 0.0, (inner[2] + inner[3]) / 2.0],
              [inner[1] - inner[0], 1.4, inner[3] - inner[2]], JADE, material="glass", alpha=0.6, collide=False)
    # ground covers: flagstone paths, the beach, moss under the cliffs
    s = isle.s
    keep = [T_RECTS[0], (-MOAT_IN, MOAT_IN, -MOAT_IN, MOAT_IN), GALLERY, HEAD] + MOAT
    for r in (TOWER_BASE, LIBRARY, TANK, (BANYAN[0] - 6.0, BANYAN[0] + 6.0, BANYAN[1] - 6.0, BANYAN[1] + 6.0)):
        keep += _both(r)
    keep += [(-CAUSE_W, CAUSE_W, z0, z1) for z0, z1 in ((-50.0, -44.0), (44.0, 50.0))]
    keep += _both((MOAT_OUT, MOAT_OUT + 6.0, -CAUSE_W, CAUSE_W))
    keep += _both((5.0, 12.0, GATE_Z[0], GATE_Z[1]))
    for r in keep:
        s.reserve(r)
    for x0, x1, z0, z1 in ((-SHORE_X, -102.0, -84.0, SOUTH), (102.0, SHORE_X, -84.0, SOUTH),
                           (-102.0, 102.0, 76.0, SOUTH)):
        s.lay(rect(x0, x1, z0, z1), 0.1, SAND)
    s.lay(rect(-SHORE_X, SHORE_X, NORTH, -96.0), 0.06, MOSS)
    for sgn in (-1.0, 1.0):
        def X(x: float, sgn: float = sgn) -> float:
            return sgn * x
        isle.trail([(X(99.5), -15.0), (X(92.0), -15.0), (X(92.0), 0.0), (X(52.0), 0.0)], colour=PATH, width=5.0)
        isle.trail([(X(50.0), -4.0), (X(50.0), 30.0)], colour=PATH, width=4.0)
        isle.trail([(X(52.0), -26.0), (X(52.0), -30.0), (X(74.0), -30.0)], colour=PATH, width=4.0)
    isle.trail([(0.0, 50.0), (0.0, 58.0)], colour=PATH, width=7.0)
    isle.trail([(0.0, 70.0), (0.0, 76.0)], colour=PATH, width=7.0)
    isle.trail([(0.0, -50.0), (0.0, -58.0)], colour=PATH, width=7.0)


# =============================================================== the edges
def _edges(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    rocks = ("#6a6a5a", "#5a5a4e", "#7a7866", "#4e5046")
    isle.cliffs("x", -SHORE_X, SHORE_X, -hz - m, NORTH, 24.0, rocks, green="#3a6a2e", recess=0.0, step=13.0)
    for sgn in (-1.0, 1.0):
        a0, a1 = sorted((sgn * SHORE_X, sgn * (hx + m)))
        isle.cliffs("x", a0, a1, -hz - m, NORTH, 30.0, rocks, base=SEABED, green="#3a6a2e", step=14.5, recess=0.0)
        b.box([sgn * (hx + m / 2.0), (SEABED + 6.0) / 2.0, (NORTH + hz + m) / 2.0],
              [m, 6.0 - SEABED, hz + m - NORTH], rocks[1])
    b.box([0.0, (SEABED + 6.0) / 2.0, hz + m / 2.0], [2 * hx, 6.0 - SEABED, m], rocks[1])
    for k in range(18):
        z = NORTH + (k + 0.5) * (hz + m - NORTH) / 18.0
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0) + rng.uniform(-1.0, 1.0), 6.0 + 1.0 + (k % 3) * 0.4, z],
                  [m - 2.0 - (k % 2) * 0.6, 2.0 + (k % 3) * 0.8, (hz + m - NORTH) / 18.0 - 2.0],
                  (MOSS, STONE[0], rocks[2])[k % 3])
    for k in range(18):
        x = -hx + (k + 0.5) * 2 * hx / 18.0
        b.box([x, 6.0 + 1.0 + (k % 3) * 0.4, hz + m / 2.0 + rng.uniform(-1.0, 1.0)],
              [2 * hx / 18.0 - 2.0, 2.0 + (k % 3) * 0.8, m - 2.0 - (k % 2) * 0.6], (rocks[1], MOSS, STONE[1])[k % 3])
    skirt(b, hx, hz, "#2a5a5a", top=SEABED - 3.05)
    backdrop(b, "hills", 14.0, rng, sides=("z-",), colours=["#4a6a5a", "#3e5e50", "#56766a"], depth=150.0)


# ========================================================== the temple-mountain
def _temple(isle: Isle) -> None:
    """The temple-mountain: three terraces of sandstone, stairs up the
    middle of every side, towers at the corners of the second, roots over
    the walls, causeways over the moat between serpent balustrades; the
    Monkey King in gold on the crown, the idol at his feet."""
    b = isle.b
    rs = tiers(isle, T_RECTS[0], T_TOPS, (STONE[0], STONE[2], STONE[0]),
               insets=[(0, 0, 0, 0), (8, 8, 8, 8), (17, 17, 17, 17)])
    # stairs up the middle of each side (rise 1: grand flights)
    lows = (0.0,) + T_TOPS[:-1]
    for k, (outer, inner) in enumerate(((32.0, 30.0), (30.0, 22.0), (22.0, 13.0))):
        y0, y1 = lows[k], T_TOPS[k]
        if k == 0:
            continue                            # the causeways come in at the first terrace
        for sgn in (-1.0, 1.0):
            stairs(isle, "z", sgn * outer, sgn * inner, -CAUSE_W, CAUSE_W, y0, y1, STONE[1], rise=0.84)
            stairs(isle, "x", sgn * outer, sgn * inner, -CAUSE_W, CAUSE_W, y0, y1, STONE[1], rise=0.84)
    # the causeways: solid from the moat's bed, serpent balustrades, steps
    # down onto the ground at their outer ends
    for sgn in (-1.0, 1.0):
        for axis in ("z", "x"):
            def box(a0, a1, w0, w1, y0, y1, colour, axis=axis, **kw):
                a0, a1 = sorted((a0, a1))
                if axis == "z":
                    b.box([(w0 + w1) / 2.0, (y0 + y1) / 2.0, (a0 + a1) / 2.0], [w1 - w0, y1 - y0, a1 - a0], colour, **kw)
                else:
                    b.box([(a0 + a1) / 2.0, (y0 + y1) / 2.0, (w0 + w1) / 2.0], [a1 - a0, y1 - y0, w1 - w0], colour, **kw)
            box(sgn * MOAT_OUT, sgn * MOAT_IN, -CAUSE_W, CAUSE_W, BED, T_TOPS[0], STONE[2], studs=True)
            box(sgn * MOAT_IN, sgn * 30.0, -CAUSE_W, CAUSE_W, 0.0, T_TOPS[0], STONE[2], studs=True)
            for w0, w1 in ((-CAUSE_W - 0.8, -CAUSE_W), (CAUSE_W, CAUSE_W + 0.8)):
                box(sgn * MOAT_OUT, sgn * MOAT_IN, w0, w1, BED, T_TOPS[0] + 1.2, STONE[3])
                # the serpent's fan of heads rearing at the outer end
                end = sgn * (MOAT_OUT - 0.6)
                box(end - 0.6, end + 0.6, w0, w1, T_TOPS[0] + 1.2, T_TOPS[0] + 4.0, STONE[3])
                for j, h in enumerate((4.6, 5.2, 4.6)):
                    off = (j - 1) * 0.55
                    box(end - 0.3, end + 0.3, w0 + 0.4 + off - 0.25, w0 + 0.4 + off + 0.25,
                        T_TOPS[0] + 4.0, T_TOPS[0] + h, STONE[2])
            if axis == "z":
                stairs(isle, "z", sgn * (MOAT_OUT + 4.0), sgn * MOAT_OUT, -CAUSE_W, CAUSE_W, 0.0, T_TOPS[0],
                       STONE[1], rise=1.0)
            else:
                stairs(isle, "x", sgn * (MOAT_OUT + 4.0), sgn * MOAT_OUT, -CAUSE_W, CAUSE_W, 0.0, T_TOPS[0],
                       STONE[1], rise=1.0)
    # carved friezes running round the terraces' faces
    for k, r in enumerate(rs):
        lo = (0.0,) + T_TOPS
        yy = lo[k] + (T_TOPS[k] - lo[k]) * 0.55
        for sgn in (-1.0, 1.0):
            for a0, a1 in ((r[0] + 1.0, -CAUSE_W - 1.0), (CAUSE_W + 1.0, r[1] - 1.0)):
                b.box([(a0 + a1) / 2.0, yy, sgn * (r[3] + 0.06)], [a1 - a0, 0.5, 0.12], STONE_DARK, collide=False)
                b.box([sgn * (r[1] + 0.06), yy, (a0 + a1) / 2.0], [0.12, 0.5, a1 - a0], STONE_DARK, collide=False)
    # the corner towers on the second terrace: tall stepped spires
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            cx, cz = sx * 17.5, sz * 17.5
            y = T_TOPS[1]
            for k, (w, h) in enumerate(((5.0, 9.6), (4.0, 2.4), (3.0, 2.4), (2.0, 2.4))):
                b.box([cx, y + h / 2.0, cz], [w, h, w], STONE[(k + 1) % 4] if k else STONE[3])
                y += h
            b.cone([cx, y + 1.6, cz], [1.6, 3.2, 1.6], GOLD, material="metal", collide=False)
            # a face carved on the tower, looking out
            fz = cz + sz * 2.56
            b.box([cx, T_TOPS[1] + 6.4, fz], [3.0, 0.5, 0.12], STONE_DARK, collide=False)
            b.box([cx, T_TOPS[1] + 4.8, fz], [1.0, 1.4, 0.12], STONE_DARK, collide=False)
            b.box([cx, T_TOPS[1] + 3.4, fz], [2.0, 0.4, 0.12], STONE_DARK, collide=False)
    # roots pouring over the first terrace's walls (a banyan has it)
    for k, (x, z, face) in enumerate(((-24.0, -30.0, "z-"), (24.0, -30.0, "z-"), (-30.0, 20.0, "x-"),
                                      (30.0, 20.0, "x+"), (-16.0, 30.0, "z+"), (16.0, 30.0, "z+"))):
        for j in range(3):
            dx = (j - 1) * 1.3
            if face in ("z-", "z+"):
                zz = z + (-0.2 if face == "z-" else 0.2)
                b.box([x + dx, 1.0, zz], [0.5, 2.0, 0.4], ROOT, collide=False)
            else:
                xx = x + (-0.2 if face == "x-" else 0.2)
                b.box([xx, 1.0, z + dx], [0.4, 2.0, 0.5], ROOT, collide=False)
        b.box([x, T_TOPS[0] + 0.4, z - (1.0 if face == "z-" else -1.0 if face == "z+" else 0.0)] if face[0] == "z"
              else [x - (1.0 if face == "x-" else -1.0), T_TOPS[0] + 0.4, z], [2.4, 0.8, 2.4], ROOT)
    # the Monkey King on the crown, in gold, his staff across his knees
    _king(isle, 0.0, T_TOPS[2], -7.0)
    isle.idol(0.0, T_TOPS[2], 3.5, colour=STONE[2])
    for sx in (-1.0, 1.0):
        for zz in (-11.0, 11.0):
            b.cyl([sx * 11.0, T_TOPS[2] + 0.9, zz], [1.0, 1.8, 1.0], IRON, material="metal")
            b.cyl([sx * 11.0, T_TOPS[2] + 2.0, zz], [2.0, 0.4, 2.0], IRON, material="metal")
            b.cone([sx * 11.0, T_TOPS[2] + 2.9, zz], [1.4, 1.6, 1.4], "#ff9a3a", material="neon")
        b.rig("monkeytemple_incense", sx * 6.0, T_TOPS[2] + 0.1, 9.0, seed=sx * 2.0)
        b.cyl([sx * 6.0, T_TOPS[2] + 0.5, 9.0], [1.6, 1.0, 1.6], GOLD_DARK, material="metal")
    for k, (x, z, kind) in enumerate(((26.0, -26.0, "bar"), (-26.0, -26.0, "bar"), (26.0, 26.0, "gem"),
                                      (-26.0, 26.0, "gem"), (10.0, 18.0, "any"), (-10.0, 18.0, "any"))):
        isle.loot(x, None, z, kind, "the temple's terraces")
    for sx in (-1.0, 1.0):
        b.mark("monkey_den", sx * 24.0, T_TOPS[0], -24.0)
        b.mark("monkey_hoard", sx * 18.0, T_TOPS[1], -12.5, name="the temple's second terrace")
    b.rig("monkeytemple_lotus", 0.0, SEA_TOP, 0.0, ring=[MOAT_IN, MOAT_OUT], n=14, seed=1.0)
    b.rig("monkeytemple_eyes", 0.0, T_TOPS[2] + 8.6, -6.2, seed=3.0)
    b.landmark(0.0, 0.0, "the temple-mountain")
    b.landmark(0.0, -6.0, "the Monkey King")


def _king(isle: Isle, x: float, y: float, z: float) -> None:
    """The Monkey King seated in gold: crossed legs, a pot belly, his arms
    on his staff across his knees, his crown, his tail curled round."""
    b = isle.b
    b.box([x, y + 0.6, z], [10.0, 1.2, 7.0], STONE[3])
    b.box([x, y + 2.1, z + 0.4], [8.4, 1.8, 5.6], GOLD, material="metal")              # crossed legs
    b.box([x, y + 5.0, z - 0.4], [5.6, 4.6, 3.8], GOLD, material="metal")              # body
    b.box([x, y + 4.0, z + 1.4], [4.0, 2.6, 0.6], "#f0c850", material="metal")         # the belly
    b.box([x, y + 8.4, z - 0.2], [3.6, 3.0, 3.2], GOLD, material="metal")              # head
    b.box([x, y + 8.0, z + 1.5], [2.2, 1.4, 0.4], "#f0c850", material="metal")         # muzzle
    for e in (-1.0, 1.0):
        b.box([x + e * 2.2, y + 8.8, z - 0.2], [0.8, 1.4, 0.6], GOLD_DARK, material="metal")   # ears
        b.box([x + e * 3.6, y + 4.6, z + 0.6], [1.4, 3.6, 1.4], GOLD, material="metal")        # arms
    b.box([x, y + 10.3, z - 0.2], [3.8, 0.8, 3.4], GOLD_DARK, material="metal")        # the crown's band
    for e in (-1.2, 0.0, 1.2):
        b.cone([x + e, y + 11.4, z - 0.2], [0.8, 1.6, 0.8], GOLD, material="metal", collide=False)
    b.cyl([x, y + 3.2, z + 2.6], [0.5, 9.0, 0.5], "#c83a2a", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    for e in (-4.5, 4.5):
        b.cyl([x + e, y + 3.2, z + 2.6], [0.8, 1.2, 0.8], GOLD, material="metal", collide=False,
              r=[0.0, 0.0, math.pi / 2.0])
    b.box([x - 3.6, y + 1.9, z - 3.4], [1.0, 0.8, 3.0], GOLD_DARK, material="metal")    # the tail
    b.box([x - 5.0, y + 2.6, z - 4.4], [1.8, 0.8, 1.0], GOLD_DARK, material="metal")


# ============================================================== the north
def _gallery(isle: Isle) -> None:
    """The Gallery of a Thousand Monkeys: a colonnade under the cliffs, a
    stone floor a step up, pillars and a roof with holes fallen in it,
    monkey statues between the pillars, prayer wheels, incense."""
    b = isle.b
    x0, x1, z0, z1 = GALLERY
    slab(b, GALLERY, 1.0, 1.0, STONE[2], studs=True)
    for k in range(25):
        x = x0 + 2.0 + k * (x1 - x0 - 4.0) / 24.0
        for zz in (z0 + 1.2, z1 - 1.2):
            b.cyl([x, 1.0 + 4.0, zz], [1.6, 8.0, 1.6], STONE[k % 2])
            b.box([x, 9.25, zz], [2.2, 0.5, 2.2], STONE[3])
        if k % 2 == 0 and abs(x) > 6.0:
            # a monkey statue on its pedestal, between the rows
            b.box([x, 1.0 + 0.7, (z0 + z1) / 2.0], [1.8, 1.4, 1.8], STONE[3])
            b.box([x, 1.0 + 2.4, (z0 + z1) / 2.0], [1.4, 2.0, 1.2], STONE[0])
            b.box([x, 1.0 + 3.9, (z0 + z1) / 2.0 + 0.1], [1.2, 1.0, 1.0], STONE[0])
            b.box([x, 1.0 + 4.0, (z0 + z1) / 2.0 + 0.66], [0.7, 0.5, 0.12], STONE_DARK, collide=False)
    # the roof, with the gaps where it fell in
    for k in range(8):
        xa, xb = x0 + k * (x1 - x0) / 8.0, x0 + (k + 1) * (x1 - x0) / 8.0
        if k in (2, 5):
            continue
        b.box([(xa + xb) / 2.0, 9.9, (z0 + z1) / 2.0], [xb - xa, 0.8, z1 - z0], STONE[1])
        b.box([(xa + xb) / 2.0, 10.6, (z0 + z1) / 2.0], [xb - xa - 1.0, 0.6, z1 - z0 - 3.0], MOSS)
    # fallen roof blocks where it came down
    for k, x in enumerate((x0 + 30.0, x0 + 33.0, x1 - 30.0, x1 - 33.0)):
        b.box([x, 1.0 + 0.7, (z0 + z1) / 2.0 + (k % 2) * 2.0 - 1.0], [2.6, 1.4, 2.0], STONE[1])
    stairs(isle, "z", z1 + 3.0, z1, -6.0, 6.0, 0.0, 1.0, STONE[1], rise=0.5)
    for sgn in (-1.0, 1.0):
        b.rig("monkeytemple_wheels", sgn * 40.0, 1.0, z1 - 1.2, n=6, gap=4.0, seed=sgn)
        b.rig("monkeytemple_incense", sgn * 20.0, 1.0, (z0 + z1) / 2.0, seed=sgn * 5.0)
        isle.loot(sgn * 60.0, 1.0, (z0 + z1) / 2.0, "any", "the Gallery of a Thousand Monkeys")
        isle.dig(sgn * 76.0, None, -80.0, "under the gallery")
    b.landmark(0.0, (z0 + z1) / 2.0, "the Gallery of a Thousand Monkeys")


def _head(isle: Isle) -> None:
    """The King's head, fallen and half sunk in the jungle: his face to
    the temple, his crown cracked, a stair up the back of it; the monkeys
    keep a stash of bananas on top."""
    b = isle.b
    x0, x1, z0, z1 = HEAD
    rs = tiers(isle, HEAD, (6.0, 10.0, 12.0), (STONE[0], STONE[2], STONE[0]),
               insets=[(0, 0, 0, 0), (1.5, 1.5, 1.0, 2.0), (3.0, 3.0, 2.0, 4.0)], studs=False)
    top = rs[-1]
    stairs(isle, "z", z0 - 8.0, z0 + 2.0, -3.0, 3.0, 0.0, 12.0, STONE[1], rise=1.5)
    face = z1 + 0.08
    for e in (-1.0, 1.0):
        b.box([e * 4.0, 7.6, face], [3.6, 1.6, 0.16], STONE_DARK, collide=False)           # the eyes
        b.box([e * 4.0, 7.6, face + 0.08], [1.6, 1.0, 0.16], "#2a2420", collide=False)
        b.box([e * 9.0, 8.2, (z0 + z1) / 2.0], [2.0, 4.0, 3.0], STONE[1])                  # the ears
    b.box([0.0, 5.0, face], [2.4, 2.6, 0.16], STONE_DARK, collide=False)                   # the nose
    b.box([0.0, 2.2, face], [8.0, 1.4, 0.16], "#3a2a20", collide=False)                    # the mouth
    for k in range(5):
        b.box([-6.0 + k * 3.0, 12.0 + 0.8, (top[2] + top[3]) / 2.0], [1.2, 1.6, 1.2], GOLD_DARK, material="metal")
    b.box([2.0, 12.3, top[2] + 1.6], [1.4, 0.6, 0.6], "#f4d040")                            # bananas
    b.box([2.6, 12.3, top[2] + 2.2], [1.4, 0.6, 0.6], "#e8c030")
    b.mark("monkey_hoard", 0.0, 12.0, (top[2] + top[3]) / 2.0 + 1.0, name="the King's fallen head")
    isle.loot(-3.0, 12.0, (top[2] + top[3]) / 2.0 - 1.0, "gem", "the King's fallen head")
    for e in (-1.0, 1.0):
        b.box([e * 5.0, 12.06, top[2] + 1.0], [3.0, 0.12, 1.6], MOSS, collide=False)
    b.landmark(0.0, (z0 + z1) / 2.0, "the King's fallen head")


# ================================================================ the wings
def _tower(isle: Isle, sgn: float) -> None:
    """A prang: a stepped tower on a broad base, faces carved on all four
    sides of it, a stair up its south face to the top (a monkey hideout)."""
    b = isle.b
    base = TOWER_BASE if sgn > 0 else _m(TOWER_BASE)
    tiers(isle, base, (2.0,), (STONE[1],))
    t = TOWER if sgn > 0 else _m(TOWER)
    tiers(isle, t, (7.0, 11.0, TOWER_Y), (STONE[0], STONE[2], STONE[0]), base=2.0, studs=True,
          insets=[(0, 0, 0, 0), (1.0, 1.0, 1.0, 0.0), (2.0, 2.0, 2.0, 0.0)])
    x0, x1, z0, z1 = t
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    stairs(isle, "z", z1 + 10.0, z1, cx - 3.0, cx + 3.0, 2.0, TOWER_Y, STONE[2], rise=2.0)
    # the crown of the prang above the platform: steps and a lotus bud
    for k, w in enumerate((8.0, 5.6, 3.6)):
        b.box([cx, TOWER_Y + 1.0 + k * 2.0, z0 + 2.0], [w, 2.0, 2.4], STONE[(k + 2) % 4])
    b.cone([cx, TOWER_Y + 7.6, z0 + 2.0], [2.0, 3.2, 2.0], GOLD, material="metal", collide=False)
    # great serene faces carved on the tower's lowest tier, on every side
    for fz in (z0 - 0.08,):
        for e in (-1.0, 1.0):
            b.box([cx + e * 2.2, 5.6, fz], [2.0, 0.5, 0.16], STONE_DARK, collide=False)
            b.box([cx + e * 2.2, 4.9, fz], [1.4, 0.5, 0.16], "#4a3a28", collide=False)
        b.box([cx, 4.0, fz], [1.0, 1.8, 0.16], STONE_DARK, collide=False)
        b.box([cx, 2.8, fz], [3.4, 0.5, 0.16], "#8a4a3a", collide=False)
    for fx, sx in ((x0 - 0.08, -1.0), (x1 + 0.08, 1.0)):
        for e in (-1.0, 1.0):
            b.box([fx, 5.6, cz + e * 2.2], [0.16, 0.5, 2.0], STONE_DARK, collide=False)
            b.box([fx, 4.9, cz + e * 2.2], [0.16, 0.5, 1.4], "#4a3a28", collide=False)
        b.box([fx, 4.0, cz], [0.16, 1.8, 1.0], STONE_DARK, collide=False)
        b.box([fx, 2.8, cz], [0.16, 0.5, 3.4], "#8a4a3a", collide=False)
    # roots strangling one corner, moss down the faces
    b.box([x0 - 0.5, 6.0, z1 + 0.5], [1.2, 8.0, 1.2], ROOT)
    b.box([x0 + 1.6, 2.6, z1 + 1.0], [2.2, 1.2, 2.0], ROOT)
    b.box([x1 + 0.06, 9.0, z0 + 3.0], [0.12, 6.0, 1.6], MOSS, collide=False)
    b.mark("monkey_hoard", cx + 3.0, TOWER_Y, z1 - 2.0, name="the top of the %s tower" % ("west" if sgn < 0 else "east"))
    isle.loot(cx - 3.0, TOWER_Y, z1 - 2.0, "gem", "the tower's top")
    isle.dig(sgn * 84.0, 2.0, -40.0, "the tower's base")
    b.landmark(cx, cz, "the west tower" if sgn < 0 else "the east tower")


def _library(isle: Isle, sgn: float) -> None:
    """A library with its roof fallen in: walls with gaps where the stones
    have gone, pillars inside, blocks of the roof lying about, a shrine at
    the end with a lamp."""
    b = isle.b
    x0, x1, z0, z1 = LIBRARY if sgn > 0 else _m(LIBRARY)
    slab(b, (x0, x1, z0, z1), 0.6, 0.6, STONE[2], studs=True)
    h = 7.0
    t = 1.2
    mid = (x0 + x1) / 2.0
    holed_wall(b, "x", z0 + t / 2.0, t, x0, x1, 0.6, 0.6 + h, STONE[1],
               holes=[(mid - 3.0, mid + 3.0, 0.0, 5.4), (x0 + 3.0, x0 + 6.0, 3.0, 5.0)])
    holed_wall(b, "x", z1 - t / 2.0, t, x0, x1, 0.6, 0.6 + h - 2.0, STONE[1],
               holes=[(mid - 3.0, mid + 3.0, 0.0, 5.4), (x1 - 7.0, x1 - 3.0, 0.0, 9.0)])
    for xx in (x0 + t / 2.0, x1 - t / 2.0):
        holed_wall(b, "z", xx, t, z0 + t, z1 - t, 0.6, 0.6 + h - 1.0, STONE[0],
                   holes=[((z0 + z1) / 2.0 - 3.0, (z0 + z1) / 2.0 + 3.0, 0.0, 5.4)])
    for k in range(3):
        px = x0 + 6.0 + k * (x1 - x0 - 12.0) / 2.0
        for pz in ((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0):
            hh = 6.0 - (k % 2) * 2.4
            b.cyl([px, 0.6 + hh / 2.0, pz], [1.4, hh, 1.4], STONE[3])
    b.box([mid + sgn * 2.0, 1.3, (z0 + z1) / 2.0], [3.0, 1.4, 2.0], STONE[1])
    b.box([mid - sgn * 5.0, 1.1, (z0 + z1) / 2.0 - 2.0], [2.4, 1.0, 2.4], STONE[3])
    sh = x1 - 2.6 if sgn > 0 else x0 + 2.6
    b.box([sh, 1.6, (z0 + z1) / 2.0], [2.0, 2.0, 4.0], STONE[3])
    b.box([sh, 3.2, (z0 + z1) / 2.0], [1.2, 1.2, 1.2], GOLD, material="metal")
    lamp(isle, sh, (z0 + z1) / 2.0 + 3.0, 0.6, h=2.4, glow=LANTERN, pole=STONE[3])
    isle.loot(mid, 0.6, (z0 + z1) / 2.0 + 2.0, "any", "the fallen library")
    isle.loot(sh - sgn * 2.0, 0.6, (z0 + z1) / 2.0 - 3.0, "bar", "the fallen library")
    b.landmark(mid, (z0 + z1) / 2.0, "the west library" if sgn < 0 else "the east library")


def _banyan(isle: Isle, sgn: float) -> None:
    """A banyan: a trunk like a tower, aerial roots coming down all round
    it, a platform built among them with a stair up; the monkeys' perch."""
    b = isle.b
    x, z = sgn * BANYAN[0], BANYAN[1]
    b.cyl([x, 14.0, z], [6.0, 28.0, 6.0], "#8a7a5a")
    for k in range(8):
        a = k * math.tau / 8.0 + 0.2
        r = 6.2 + (k % 2) * 1.2
        b.cyl([x + math.sin(a) * r, BANYAN_Y / 2.0 - 0.3, z + math.cos(a) * r], [0.7, BANYAN_Y - 0.6, 0.7], ROOT)
    for k in range(5):
        a = k * math.tau / 5.0
        b.sphere([x + math.sin(a) * 10.0, 26.0 + (k % 2) * 3.0, z + math.cos(a) * 10.0], [18.0, 7.0, 18.0],
                 JUNGLE[k % 3], collide=False)
    b.sphere([x, 32.0, z], [22.0, 8.0, 22.0], JUNGLE[1], collide=False)
    deck = (x - 8.0, x + 8.0, z - 8.0, z + 8.0)
    slab(b, deck, BANYAN_Y, 0.6, PLANK, studs=True)
    sx0, sx1 = sorted((x - sgn * 2.0, x - sgn * 8.0))
    stairs(isle, "z", z + 8.0 + BANYAN_Y * 1.1, z + 8.0, sx0, sx1, 0.0, BANYAN_Y, TIMBER, rise=1.0)
    for e in (-1.0, 1.0):
        b.box([x + sgn * 4.0, BANYAN_Y + 0.6, z + e * 7.8], [8.0, 1.2, 0.4], TIMBER)
    b.box([x + sgn * 7.8, BANYAN_Y + 0.6, z], [0.4, 1.2, 16.0], TIMBER)
    b.mark("monkey_hoard", x + sgn * 5.0, BANYAN_Y, z - 4.0, name="up in the %s banyan" % ("west" if sgn < 0 else "east"))
    isle.loot(x + sgn * 5.0, BANYAN_Y, z + 4.0, "any", "up in the banyan")
    b.rig("monkeytemple_roots", x, 26.0, z, r=11.0, n=9, seed=sgn * 3.0)
    b.landmark(x, z, "the west banyan" if sgn < 0 else "the east banyan")


def _tank(isle: Isle, sgn: float) -> None:
    """The bathing tank: stone steps down into jade water on every side,
    lotuses on it, a stone lantern at each corner."""
    b = isle.b
    x0, x1 = sorted((sgn * TANK[0], sgn * TANK[1]))
    z0, z1 = TANK[2], TANK[3]
    for cx in (x0 - 1.4, x1 + 1.4):
        for cz in (z0 - 1.4, z1 + 1.4):
            b.box([cx, 0.6, cz], [1.4, 1.2, 1.4], STONE[3])
            b.box([cx, 1.6, cz], [1.0, 0.8, 1.0], LANTERN, material="neon")
            b.box([cx, 2.2, cz], [1.6, 0.4, 1.6], STONE[3])
    b.rig("monkeytemple_lotus", (x0 + x1) / 2.0, -1.0, (z0 + z1) / 2.0, w=x1 - x0 - 4.0, d=z1 - z0 - 4.0, n=6, seed=sgn)
    isle.loot((x0 + x1) / 2.0, -2.4, (z0 + z1) / 2.0, "gem", "the bathing tank")
    isle.dig(x0 - 6.0 if sgn > 0 else x1 + 6.0, None, (z0 + z1) / 2.0, "by the bathing tank")
    b.landmark((x0 + x1) / 2.0, (z0 + z1) / 2.0, "the west tank" if sgn < 0 else "the east tank")


def _gate(isle: Isle) -> None:
    """The sea gate: two pylons with the way through between them, a
    stepped tower over the lintel, the bells hanging in it, guardian
    monkeys at the pylons' feet."""
    b = isle.b
    z0, z1 = GATE_Z
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * 5.0, sgn * 12.0))
        tiers(isle, (x0, x1, z0, z1), (10.0,), (STONE[0],), studs=False)
        b.box([(x0 + x1) / 2.0, 10.6, (z0 + z1) / 2.0], [x1 - x0 + 0.6, 1.2, z1 - z0 + 0.6], STONE[2])
        # a guardian monkey at the pylon's foot, facing the beach
        gx = sgn * 9.0
        b.box([gx, 0.8, z1 + 2.0], [2.6, 1.6, 2.6], STONE[3])
        b.box([gx, 2.8, z1 + 2.0], [1.8, 2.4, 1.6], STONE[1])
        b.box([gx, 4.6, z1 + 2.1], [1.6, 1.2, 1.4], STONE[1])
        b.box([gx, 4.5, z1 + 2.86], [1.0, 0.5, 0.12], STONE_DARK, collide=False)
    b.box([0.0, 9.0, (z0 + z1) / 2.0], [10.0, 2.0, z1 - z0], STONE[1])
    for k, w in enumerate((18.0, 13.0, 8.0)):
        b.box([0.0, 11.2 + k * 2.4 + 1.2, (z0 + z1) / 2.0], [w, 2.4, z1 - z0 - k * 1.4], STONE[(k + 2) % 4])
    b.cone([0.0, 11.2 + 7.2 + 1.8, (z0 + z1) / 2.0], [2.6, 3.6, 2.6], GOLD, material="metal", collide=False)
    b.rig("monkeytemple_bells", 0.0, 8.0, (z0 + z1) / 2.0, n=3, w=6.0)
    b.landmark(0.0, (z0 + z1) / 2.0, "the sea gate")


def _half(isle: Isle, sgn: float) -> None:
    b = isle.b
    rng = isle.rng
    _tower(isle, sgn)
    _library(isle, sgn)
    _banyan(isle, sgn)
    _tank(isle, sgn)
    # stone lanterns and monkey statues along the ways
    for k, (x, z) in enumerate(((56.0, 6.0), (56.0, 26.0), (88.0, -6.0), (46.0, -44.0), (30.0, 54.0))):
        X = sgn * x
        b.box([X, 0.9, z], [1.4, 1.8, 1.4], STONE[3])
        b.box([X, 2.2, z], [1.1, 0.8, 1.1], LANTERN, material="neon")
        b.box([X, 2.9, z], [1.8, 0.6, 1.8], STONE[1])
    # fallen pillars and blocks in the jungle
    for k, (x, z, w, d) in enumerate(((40.0, -14.0, 6.0, 1.6), (84.0, 30.0, 1.8, 6.0), (36.0, 70.0, 5.0, 1.8),
                                      (96.0, -48.0, 2.0, 5.4), (64.0, 62.0, 2.4, 2.4))):
        y = isle.top(sgn * x, z)
        b.box([sgn * x, y + 0.8, z], [w, 1.6, d], STONE[k % 4])
    for x, z in ((106.0, -30.0), (106.0, 30.0), (106.0, 60.0), (30.0, 86.0), (56.0, 82.0), (82.0, 86.0), (100.0, 80.0)):
        px, pz = sgn * (x + rng.uniform(-1.0, 1.0)), z + rng.uniform(-1.0, 1.0)
        if isle.clear(px, pz, 2.0):
            isle.palm(px, pz, h=rng.uniform(11.0, 15.0))
    isle.dig(sgn * 70.0, None, 84.0, "the beach")
    isle.dig(sgn * 30.0, None, 84.0, "the beach")
    isle.dig(sgn * 92.0, None, 40.0, "the jungle")
    isle.loot(sgn * 106.0, None, 8.0, "any", "the shore")
    isle.loot(sgn * 44.0, None, 84.0, "any", "the beach")
    isle.loot(sgn * 74.0, None, 18.0, "any", "the jungle")
    isle.flag(sgn * 108.0, -40.0, None, "#c8302a" if sgn < 0 else "#2a6ab8", h=11.0)


def _wilds(isle: Isle) -> None:
    b = isle.b
    feats = [(0.0, 50.0, -50.0, 50.0), GALLERY, (0.0, 14.0, -86.0, -60.0), (0.0, 14.0, 56.0, 72.0),
             TOWER_BASE, (68.0, 80.0, -48.0, -34.0), LIBRARY, TANK, (88.0, 108.0, 4.0, 24.0),
             (94.0, 112.0, -22.0, 22.0), (100.0, 112.0, -84.0, 92.0)]
    keep = Keep(feats, margin=1.5)
    for r in isle.trails:
        keep.add(r, 1.0)
    for kind in ("dig", "loot", "idol", "monkey_den", "monkey_hoard"):
        for m in b.points.get(kind) or []:
            x, z = m["p"][0] - b.ox, m["p"][2] - b.oz
            keep.add((x - 3.0, x + 3.0, z - 3.0, z + 3.0), 0.5)
    rng = isle.rng
    for k in range(14):
        for _try in range(30):
            x, z = rng.uniform(22.0, 104.0), rng.uniform(-82.0, 72.0)
            r = (x - 3.0, x + 3.0, z - 3.0, z + 3.0)
            if keep.free(r) and keep.free((-r[1], -r[0], r[2], r[3])):
                h = rng.uniform(13.0, 19.0)
                for sx in (-1.0, 1.0):
                    canopy_tree(isle, sx * x, z, 0.0, h, k, leaves=JUNGLE)
                    keep.add((sx * x - 3.0, sx * x + 3.0, z - 3.0, z + 3.0), 1.0)
                break
    lumps(isle, (20.0, 104.0, -82.0, 74.0), 10, keep, (TURF2, TURF3, "#72aa58"), size=(12.0, 20.0),
          rise=(0.8, 1.2), steps=3)
    lumps(isle, (20.0, 104.0, -82.0, 74.0), 30, keep, (TURF2, TURF3), size=(5.0, 10.0), rise=(0.7, 1.1))
    lumps(isle, (10.0, 100.0, 77.0, 91.0), 10, keep, ("#ecd8a8", SAND), size=(5.0, 9.0), rise=(0.5, 0.8), steps=2)
    clumps(isle, (20.0, 106.0, -82.0, 74.0), 44, keep, JUNGLE, size=(2.4, 4.6))


def _life(isle: Isle) -> None:
    b = isle.b
    for sgn in (-1.0, 1.0):
        for k, (x, y, z, r) in enumerate(((60.0, 2.0, -40.0, 10.0), (90.0, BANYAN_Y, 14.0, 6.0), (40.0, 2.0, 10.0, 6.0),
                                          (24.0, 1.0, -90.0, 12.0))):
            b.rig("monkeytemple_monkeys", sgn * x, y, z, r=r, n=4, seed=sgn * 3.0 + k, hat=1 if (k == 1 and sgn > 0) else 0)
        b.rig("monkeytemple_hornbills", sgn * 60.0, 34.0, -10.0, r=30.0, n=2, seed=sgn * 2.0)
        b.rig("monkeytemple_peacock", sgn * 30.0, 0.1, 64.0, w=14.0, seed=sgn)
        b.rig("monkeytemple_shafts", sgn * 50.0, 0.0, -20.0, n=4, w=60.0, seed=sgn * 7.0)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, -40.0, w=80.0, yaw=sgn * math.pi / 2.0)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, 60.0, w=50.0, yaw=sgn * math.pi / 2.0)
        b.rig("pb_bunting", sgn * 30.0, 8.6, -84.0, q=(sgn * 30.0, 8.6, -60.0), sag=1.2, size=0.9)
    for sgn in (-1.0, 1.0):
        b.rig("monkeytemple_monkeys", sgn * 74.0, TOWER_Y, -56.0, r=3.0, n=2, seed=sgn * 11.0)
        b.rig("monkeytemple_incense", sgn * 66.0, 1.2, -9.0, seed=sgn * 13.0)
    b.rig("monkeytemple_monkeys", 0.0, 12.0, -69.0, r=4.0, n=3, seed=17.0)
    b.rig("monkeytemple_monkeys", 0.0, 1.0, -90.0, r=14.0, n=3, seed=19.0)
    b.rig("monkeytemple_shafts", 0.0, 0.0, -40.0, n=3, w=40.0, seed=23.0)
    b.rig("monkeytemple_hornbills", 0.0, 44.0, -60.0, r=24.0, n=1, seed=29.0)
    b.rig("monkeytemple_elephant", 0.0, 0.1, 80.0, w=70.0, seed=2.0)
    b.rig("monkeytemple_mist", 0.0, 0.4, 0.0, n=10, r=80.0, seed=4.0)
    b.rig("rr_surf", 0.0, SEA_TOP + 0.3, SOUTH + 6.5, w=2 * SHORE_X - 10.0, yaw=0.0)
    b.rig("rr_gulls", 0.0, 40.0, 100.0, r=40.0, n=3, seed=6)
    b.rig("pb_parrots", 0.0, 30.0, -40.0, r=20.0, n=4, seed=3.0)
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="mist", wind=[0.3, 0.1])


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, 84.0, "the beach"),
                       (0.0, -38.0, "the moat")):
        b.landmark(x, z, name)
    b.camera(0.0, 44.0, 112.0, 0.0, 6.0, -10.0)
    b.camera(-104.0, 28.0, 60.0, -10.0, 6.0, -20.0)
    b.camera(46.0, 22.0, -46.0, 0.0, 10.0, 0.0)
    b.camera(0.0, 14.0, 34.0, 0.0, 12.0, -6.0)
    b.extra.update({"twist": "monkeys", "water": SEA_TOP, "monkeys_every": [42.0, 58.0], "monkeys_for": 32.0,
                    "warn": 6.0, "accent": "#e8b830", "twist_line": "the Monkey King's troop is out"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x3AC)
    isle = Isle(b, rng)
    _land(isle)
    _edges(isle)
    _temple(isle)
    _gallery(isle)
    _head(isle)
    _gate(isle)
    _half(isle, -1.0)
    _half(isle, 1.0)
    _life(isle)
    _wilds(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
