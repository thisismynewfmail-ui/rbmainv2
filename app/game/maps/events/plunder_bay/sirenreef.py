"""Siren's Reef: a reef of black basalt at the end of a storm, the sea still
running green and white round it and the sun breaking low under the
clouds.  The rock is all columns -- the Giant's-causeway kind, stepped
every which way -- and on the reef lies the Lorelei, a merchantman broken
clean in two: her bow one side of the gap, her stern the other, and in the
gap between them, on a dais of coral, the Pearl Throne -- a scallop shell as
tall as a house, a pearl the size of a man, the idol's altar in front of
it.

North, the headland and its lighthouse, a stair winding round the tower to
the lantern gallery.  South, the drowned sailors' chapel, and a sea arch
out to the Pulpit, where a sailor stands lashed to a mast.  Either side of
the middle the Reef Walk: the pearl beds in their lagoon with the divers'
raft, the bothies, the tide pools, the shingle where the walkways come
ashore.  And at each corner a cove going deep into the island -- and in
each cove, on a low rock in the surf, a siren.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -110 ~~~~~~~~~~~~~~~~~ the sea ~~~~~~~~~~~~~~~~~~~~
           cove (siren) ( headland, lighthouse )  cove (siren)
    z  -60   =teeth/keyhole=                   =teeth/keyhole=
   SCARLET  bothy                 bow                 bothy    BLUE
    QUEEN   ~pearl beds~   ( THE PEARL THRONE )  ~pearl beds~  MARLIN
            tide pools           stern            tide pools
    z   60   =organ pipes=                     =organ pipes=
           cove (siren)  ( chapel, sea arch )  cove (siren)
    z  114                   the Pulpit

The halves are mirror images.

The twist is the sirens' song (``extra["twist"] = "sirens"``,
app/game/worlds/plunder_twists.py): the four sirens (``siren`` marks: their
seats) sing, and whoever hears one is charmed and dragged towards her
rock.  The song goes in straight lines: the Teeth along the northern coves
(with the Keyhole through them), the Organ Pipes along the southern ones
(slits between the pipes), the wreck, the bothies, the chapel and the
columns all throw shadows of silence.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, flight, holed_wall, rect, slab
from .common import (IRON, PLANK, ROPE, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, TRIM, Isle, galleon)
from .wilds import Keep, channel, lumps, mirror, plank_bridge, stairs, tiers

HALF = (170.0, 120.0)
SKY = {"top": "#4e5c80", "horizon": "#f0c6a2", "sun": [-0.62, 0.15, -0.42], "clouds": 0.85, "tint": "#ffe2cc"}
AMBIENT = "#c6c8d0"
GROUND = "#6a8a4e"
FOG = 400.0

BASALT = ("#454a54", "#4f555f", "#5b616b", "#3c4048")
WEATHER = ("#5a606a", "#636a74", "#4e545e")
LICHEN = ("#d0843a", "#d8b040", "#c8c8b0")
THRIFT = "#e88aa8"
MACHAIR = ("#6a8a4e", "#78964e", "#5e7e46")
SHINGLE = ("#9a968c", "#8a867c", "#aaa69a")
SAND_GREY = "#cfc6b0"
SEA_GREEN = "#2a8a7a"
SEA_DEEP = "#226a74"
CORAL = ("#e8707a", "#f09060", "#d860a0")
SHELL = ("#f6e0d6", "#efcfc4", "#f9eae2", "#e8bfb2")
PEARL = "#f6f2ee"
WRACK = "#4a4a2e"
WOOD = ("#5a4430", "#4a3826", "#665038")
WOOD_DARK = "#33261a"
WHITEWASH = "#e8e4da"
LIGHT_RED = "#b83a2a"
STONE = ("#8a8a82", "#7a7a72", "#9a9a90")
TURF_ROOF = "#5e7e46"
LAMP = "#ffd08a"

CORE = 64.0                                  # the middle band runs z -64..64
HEAD = (-44.0, 44.0, -110.0, -CORE)          # the north headland
PROM = (-44.0, 44.0, CORE, 88.0)             # the south promontory
COVE = (44.0, 84.0)                          # the east coves' x (the west's are their mirror)
FLANK_N = (84.0, SHORE_X, -100.0, -CORE)
FLANK_S = (84.0, SHORE_X, CORE, 100.0)
SEATS = ((64.0, -80.0), (64.0, 80.0))        # the east sirens (the west are their mirror)
SEAT_Y = 1.2
LAGOON = (56.0, 86.0, -22.0, 22.0)
LAGOON_BED = -2.6
TEETH = (50.0, 84.0, -CORE, -57.0)           # the ridge along the north coves' heads
KEYHOLE = (60.0, 68.0)
LANE = (59.0, 69.0, -57.0, -28.5)              # the Sirens' Lane: the Keyhole down to the lagoon
PIPES = (50.0, 84.0, 59.6, 62.0)             # the organ pipes along the south coves' heads
BOTHY = (92.0, 104.0, -38.0, -28.0)
POOLS = [(96.0, 108.0, -56.0, -46.0), (94.0, 106.0, 40.0, 50.0), (24.0, 34.0, 50.0, 58.0),
         (34.0, 44.0, -24.0, -16.0)]
# the wreck: her hull's half width along her length (bow -z, stern +z)
BOW_SEGS = [(-59.0, -56.0, 4.5), (-56.0, -52.0, 7.5), (-52.0, -46.0, 10.0), (-46.0, -18.0, 12.0)]
STERN_SEGS = [(18.0, 50.0, 12.0), (50.0, 58.0, 11.0)]
WALL = 1.2
HOLD_Y = 0.6
GUN_Y = 6.8
MAIN_Y = 13.0
FORE_Y = 16.0
POOP_Y = 19.2
GAP = 18.0                                   # the break: z -18..18
LIGHT = (0.0, -90.0)
LIGHT_Y = 10.0
GALLERY_Y = 28.2
LIGHT_PLINTH = (-10.0, 10.0, -100.0, -80.0)
CHAPEL = (-10.0, 10.0, 68.0, 84.0)
CHAPEL_Y = 4.0
CHAPEL_BASE = (-12.0, 12.0, 66.0, 84.0)


def _m(r):
    return mirror(r)


def _both(r):
    return [r, mirror(r)]


def _hit(r, rects, pad=0.0):
    return any(r[0] < o[1] + pad and r[1] > o[0] - pad and r[2] < o[3] + pad and r[3] > o[2] - pad
               for o in rects)


# ============================================================ basalt
def columns(isle: Isle, area, height, cell=(4.0, 5.6), keep=(), colours=BASALT, caps=0.2,
            mirror_x: bool = True, quant: float = 0.4, base: float = 0.0, lowest: float = 0.4,
            jitter: float = 0.35):
    """A field of basalt columns over ``area`` (and its mirror across
    x = 0): files and rows of uneven width (``cell``), each column's top
    ``height(x, z)`` (None leaves a gap) stepped to ``quant`` with a little
    jitter, standing on ``base``; a few weathered paler or capped with
    lichen, sea pinks or grass.  Returns the (rect, top) of each (east)."""
    b = isle.b
    rng = isle.rng
    x0, x1, z0, z1 = area

    def cuts(a0, a1):
        out = [a0]
        while a1 - out[-1] > cell[1] * 1.4:
            out.append(out[-1] + rng.uniform(*cell))
        out.append(a1)
        return out

    xs, zs = cuts(x0, x1), cuts(z0, z1)
    made = []
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            r = (xs[i], xs[i + 1], zs[j], zs[j + 1])
            if _hit(r, keep):
                continue
            cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
            h = height(cx, cz)
            if h is None:
                continue
            h = round((h + rng.uniform(-jitter, jitter)) / quant) * quant
            if h < base + lowest:
                continue
            colour = colours[rng.randrange(len(colours))] if rng.random() > 0.18 else WEATHER[rng.randrange(3)]
            cap = ""
            roll = rng.random()
            if roll < caps * 0.35:
                cap = LICHEN[rng.randrange(3)]
            elif roll < caps * 0.8:
                cap = MACHAIR[rng.randrange(3)]
            elif roll < caps:
                cap = THRIFT
            for sx in ((1.0, -1.0) if mirror_x else (1.0,)):
                rr = r if sx > 0 else mirror(r)
                b.box([(rr[0] + rr[1]) / 2.0, (base + h) / 2.0, (rr[2] + rr[3]) / 2.0],
                      [rr[1] - rr[0], h - base, rr[3] - rr[2]], colour, studs=True)
                if cap:
                    w, d = (rr[1] - rr[0]) * rng.uniform(0.45, 0.7), (rr[3] - rr[2]) * rng.uniform(0.45, 0.7)
                    b.box([(rr[0] + rr[1]) / 2.0, h + 0.06, (rr[2] + rr[3]) / 2.0], [w, 0.12, d], cap,
                          collide=False)
            made.append((r, h))
    return made


def stack(isle: Isle, x: float, z: float, w: float, d: float, h: float, base: float = SEABED,
          colours=BASALT, steps: int = 3, cap: str = "") -> float:
    """A sea stack: a tall column from ``base`` with shorter shoulders
    against its sides, stepped like organ pipes.  Returns its top."""
    b = isle.b
    rng = isle.rng
    b.box([x, (base + h) / 2.0, z], [w, h - base, d], colours[0], studs=True)
    sides = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    rng.shuffle(sides)
    for k in range(min(steps, 4)):
        sx, sz = sides[k]
        sh = base + (h - base) * rng.uniform(0.35, 0.75)
        if sx:
            sw, sd = w * 0.45, d * rng.uniform(0.4, 0.7)
            ox, oz = sx * (w + sw) / 2.0, rng.uniform(-(d - sd) / 2.0, (d - sd) / 2.0)
        else:
            sw, sd = w * rng.uniform(0.4, 0.7), d * 0.45
            ox, oz = rng.uniform(-(w - sw) / 2.0, (w - sw) / 2.0), sz * (d + sd) / 2.0
        b.box([x + ox, (base + sh) / 2.0, z + oz], [sw, sh - base, sd], colours[(k + 1) % len(colours)],
              studs=True)
    if cap:
        b.box([x, h + 0.06, z], [w * 0.6, 0.12, d * 0.6], cap, collide=False)
    return h


# ============================================================== the land
def _seas():
    """The sea, as rectangles that do not overlap: off each end, the coves,
    and round the headland, the promontory and the flanks."""
    hx, hz = HALF
    m = 16.0
    out = [(-hx - m, -SHORE_X, -hz - m, hz + m), (SHORE_X, hx + m, -hz - m, hz + m),
           (-COVE[0], COVE[0], -hz - m, HEAD[2]), (-COVE[0], COVE[0], PROM[3], hz + m)]
    for sgn in (-1.0, 1.0):
        for r in ((COVE[0], COVE[1], -hz - m, -CORE), (COVE[0], COVE[1], CORE, hz + m),
                  (COVE[1], SHORE_X, -hz - m, FLANK_N[2]), (COVE[1], SHORE_X, FLANK_S[3], hz + m)):
            out.append(r if sgn > 0 else mirror(r))
    return out


def _land(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    seas = _seas()
    lagoons = _both(LAGOON)
    isle.land(GROUND, holes=seas + lagoons, soil="#4a4640")
    for r in seas:
        slab(b, r, SEABED, 3.0, SAND_GREY, studs=True)
        isle.water(r, SEABED, colour=SEA_GREEN, alpha=0.58)
    for x0, x1, z0, z1 in ((-hx - m - 300.0, -hx - m, -hz - m - 300.0, hz + m + 300.0),
                           (hx + m, hx + m + 300.0, -hz - m - 300.0, hz + m + 300.0),
                           (-hx - m, hx + m, -hz - m - 300.0, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + 300.0)):
        b.box([(x0 + x1) / 2.0, (SEABED - 6.0 + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - SEABED + 6.0, z1 - z0], SEA_DEEP, material="glass", alpha=0.62, collide=False)
    # the pearl beds: a lagoon in the reef, its bed a little deeper than the sea's
    channel(isle, lagoons, LAGOON_BED, "#b8b098", "#3aa894", alpha=0.55)
    # the beaches where the coves come in: shingle stepping down into the water
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * COVE[0], sgn * COVE[1]))
        for k, top in enumerate((-1.0, -2.0)):
            for z0, z1 in ((-CORE - 4.0 * (k + 1), -CORE - 4.0 * k), (CORE + 4.0 * k, CORE + 4.0 * (k + 1))):
                b.box([(x0 + x1) / 2.0, (SEABED + top) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - SEABED, z1 - z0],
                      SHINGLE[k], studs=True)
        # and the shore where the walkways come in
        for k, top in enumerate((-1.0, -2.0)):
            xa, xb = sorted((sgn * (SHORE_X + 3.0 * k), sgn * (SHORE_X + 3.0 * (k + 1))))
            b.box([(xa + xb) / 2.0, (SEABED + top) / 2.0, 0.0], [xb - xa, top - SEABED, 2 * CORE],
                  SHINGLE[k], studs=True)
    # ground covers: the shingle and sand
    s = isle.s
    reserve = [(-14.0, 14.0, -62.0, 62.0), HEAD, PROM] + lagoons
    for r in (TEETH, PIPES, BOTHY, FLANK_N, FLANK_S, (48.0, 54.0, -64.0, -46.0)):
        reserve += _both(r)
    rims = [(r[0] - 2.0, r[1] + 2.0, r[2] - 2.0, r[3] + 2.0) for r in POOLS]
    reserve += rims + [mirror(r) for r in rims]
    for r in reserve:
        s.reserve(r)
    for sgn in (-1.0, 1.0):
        def R(x0, x1, z0, z1, sgn=sgn):
            xa, xb = sorted((sgn * x0, sgn * x1))
            return rect(xa, xb, z0, z1)
        s.lay(R(102.0, SHORE_X, -CORE, CORE), 0.1, SHINGLE[2])
        s.lay(R(86.0, 102.0, -24.0, 24.0), 0.08, SAND_GREY)
    for sgn in (-1.0, 1.0):
        def X(x, sgn=sgn):
            return sgn * x
        isle.trail([(X(16.0), -32.0), (X(52.0), -32.0), (X(52.0), -26.0), (X(90.0), -26.0)],
                   colour=SHINGLE[0], width=5.0)
        isle.trail([(X(16.0), 32.0), (X(52.0), 32.0), (X(52.0), 26.0), (X(90.0), 26.0)],
                   colour=SHINGLE[0], width=5.0)
        isle.trail([(X(16.0), 0.0), (X(52.0), 0.0)], colour=SHINGLE[1], width=5.0)
        xa, xb = sorted((X(LANE[0]), X(LANE[1])))
        s.lay(rect(xa, xb, LANE[2], LANE[3]), 0.08, SHINGLE[2])


# ============================================================ the edges
def _edges(isle: Isle) -> None:
    """The outer reef: rocks and stacks all round the margin, the sea
    beyond, far stacks on the horizon."""
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    for k in range(22):
        z = -hz - m + (k + 0.5) * (2 * hz + 2 * m) / 22.0
        h = rng.choice((-0.4, 1.0, 2.6, 4.4, 7.0, 11.0))
        w = rng.uniform(5.0, m - 3.0)
        d = (2 * hz + 2 * m) / 22.0 - rng.uniform(1.0, 4.0)
        jit = rng.uniform(-1.5, 1.5)
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0 + jit), (SEABED + h) / 2.0, z], [w, h - SEABED, d], BASALT[k % 4], studs=True)
    for k in range(26):
        x = -hx + (k + 0.5) * 2 * hx / 26.0
        for sgn in (-1.0, 1.0):
            h = rng.choice((-0.6, 0.8, 2.0, 3.8, 6.4, 9.0))
            b.box([x, (SEABED + h) / 2.0, sgn * (hz + m / 2.0) + rng.uniform(-1.5, 1.5)],
                  [2 * hx / 26.0 - rng.uniform(1.0, 4.0), h - SEABED, rng.uniform(5.0, m - 3.0)],
                  BASALT[(k + 1) % 4], studs=True)
    skirt(b, hx, hz, "#1e5a62", top=SEABED - 3.05)
    # far out: sea stacks and the low black islands of the rest of the reef
    for k in range(26):
        a = k * math.tau / 26.0 + rng.uniform(-0.08, 0.08)
        d = rng.uniform(250.0, 360.0)
        x, z = math.cos(a) * d * 1.25, math.sin(a) * d
        if k % 3 == 0:
            w, h = rng.uniform(40.0, 90.0), rng.uniform(8.0, 18.0)
            b.box([x, SEABED - 0.6 + h / 2.0, z], [w, h, w * 0.5], BASALT[k % 4], collide=False)
            b.box([x, SEABED - 0.6 + h + 0.6, z], [w * 0.8, 1.2, w * 0.4], MACHAIR[k % 3], collide=False)
        else:
            w, h = rng.uniform(14.0, 26.0), rng.uniform(16.0, 38.0)
            b.box([x, SEABED + h / 2.0, z], [w, h, w * 0.9], BASALT[k % 4], collide=False)
            b.box([x + w * 0.75, SEABED - 0.3 + h * 0.3, z], [w * 0.5, h * 0.6, w * 0.6], BASALT[(k + 1) % 4],
                  collide=False)
            b.box([x - w * 0.7, SEABED - 0.9 + h * 0.2, z + w * 0.1], [w * 0.4, h * 0.4, w * 0.5], BASALT[(k + 2) % 4],
                  collide=False)
            b.box([x, SEABED + h + 0.4, z], [w * 0.7, 0.8, w * 0.6], "#e8e8e0" if k % 2 else MACHAIR[0], collide=False)


# ========================================================= the basalt
def _noise(x: float, z: float) -> float:
    return (math.sin(x * 0.31 + z * 0.17) * math.cos(z * 0.23 - x * 0.11)
            + 0.5 * math.sin(x * 0.07 + z * 0.29 + 1.3))


# outcrops on the flats round the wreck: (x, z, peak, reach) -- each a knot
# of columns stepping up to its middle, the salt meadow between them
OUTCROPS = [(26.0, -50.0, 5.2, 10.0), (43.0, -13.0, 4.0, 8.5), (24.0, 15.0, 4.6, 9.0), (43.0, 47.0, 6.0, 10.0),
            (20.0, -17.0, 2.8, 6.5), (35.0, 56.0, 3.2, 6.0), (46.0, -44.0, 3.4, 6.0), (18.0, 42.0, 2.6, 5.5)]


def _fields(isle: Isle, keep) -> list:
    """The reef's columns: knots of them standing out of the salt meadow
    on the flats round the wreck, climbing in a broken stair to the Teeth
    and the Organ Pipes, terraced up the headland to the lighthouse and up
    the promontory to the chapel.  Returns every column's rect."""

    def flats(x, z):
        best = None
        for cx, cz, peak, reach in OUTCROPS:
            h = peak * (1.0 - math.hypot(x - cx, z - cz) / reach)
            if h > 0.55 and (best is None or h > best):
                best = h
        if best is None and _noise(x, z) > 0.75:
            best = 0.6
        return best

    def north(x, z):
        h = 0.8 + max(0.0, (-24.0 - z)) / 33.0 * 6.2 + 0.7 * math.sin(x * 0.3)
        if z > -42.0 and _noise(x, z) < -0.2:
            return None
        return h

    def south(x, z):
        h = 0.8 + max(0.0, (z - 24.0)) / 35.6 * 5.0 + 0.7 * math.cos(x * 0.27)
        if z < 44.0 and _noise(x, z) < -0.25:
            return None
        return h

    def east(x, z):
        if _noise(x, z) < 0.1:
            return None
        return 0.6 + 0.6 * math.sin(z * 0.2 + x * 0.1)

    def flank(x, z):
        if _noise(x, z) < -0.55:
            return None
        return 1.6 + 1.4 * math.sin(x * 0.21) * math.cos(z * 0.17)

    def head(x, z):
        ax = abs(x)
        if z < -100.0:
            return 10.0 - (-100.0 - z) * 0.7
        top = 10.0 - max(0.0, ax - 16.0) / 28.0 * 7.6
        if z > -84.0:
            top -= (z + 84.0) / 20.0 * (top - 2.0)
        return top

    def prom(x, z):
        return 2.0 + (z - CORE) / 24.0 * 4.0 - max(0.0, abs(x) - 26.0) * 0.12

    made = []
    made += columns(isle, (14.0, 52.0, -60.0, 60.0), flats, keep=keep, cell=(3.6, 4.8), caps=0.08)
    made += columns(isle, (52.0, 102.0, -57.0, -24.0), north, keep=keep, cell=(3.6, 4.8), caps=0.08)
    made += columns(isle, (52.0, 102.0, 24.0, 57.2), south, keep=keep, cell=(3.6, 4.8), caps=0.08)
    made += columns(isle, (86.0, 102.0, -24.0, 24.0), east, keep=keep, cell=(4.0, 5.2), caps=0.12)
    made += columns(isle, (FLANK_N[0], FLANK_N[1] - 4.0, FLANK_N[2], FLANK_N[3]), flank, keep=keep,
                    cell=(3.8, 5.0), caps=0.1)
    made += columns(isle, (FLANK_S[0], FLANK_S[1] - 4.0, FLANK_S[2], FLANK_S[3]), flank, keep=keep,
                    cell=(3.8, 5.0), caps=0.1)
    # the headland and the promontory are on the middle line: one field each,
    # built from its east half and mirrored
    made += columns(isle, (0.0, HEAD[1], HEAD[2], HEAD[3]), head, keep=keep, cell=(4.0, 4.8), caps=0.16)
    made += columns(isle, (0.0, PROM[1], PROM[2], PROM[3]), prom, keep=keep, cell=(4.0, 4.8), caps=0.16)
    return [r for r, h in made]


# ============================================================ the coves
def _coves(isle: Isle) -> None:
    """Each cove: the siren's rock out in the water, skerries along its
    sides, the Teeth (north) or the Organ Pipes (south) across its head."""
    b = isle.b
    rng = isle.rng
    for sgn in (-1.0, 1.0):
        for k, (x, z) in enumerate(SEATS):
            X = sgn * x
            out = -1.0 if z < 0 else 1.0                 # out to sea from her seat (z)
            # her rock: a low knot of columns, her seat in the middle, a
            # taller one behind her to lean on, a step in front just out of
            # the water, shoulders either side
            b.box([X, (SEABED + SEAT_Y) / 2.0, z], [3.6, SEAT_Y - SEABED, 3.2], BASALT[0], studs=True)
            b.box([X, (SEABED + SEAT_Y + 2.6) / 2.0, z + out * 2.6], [3.0, SEAT_Y + 2.6 - SEABED, 2.0],
                  BASALT[3], studs=True)
            b.box([X, (SEABED - 1.2) / 2.0, z - out * 2.6], [2.6, -1.2 - SEABED, 2.0], BASALT[1], studs=True)
            for dx, dz, top in ((-2.9, 0.4, -0.2), (2.9, -0.4, 0.4)):
                b.box([X + sgn * dx, (SEABED + top) / 2.0, z + dz], [2.2, top - SEABED, 2.0], BASALT[2], studs=True)
            # wrack on the rock, and a scatter of pearls and gold from the drowned
            b.box([X, SEAT_Y + 0.06, z + out * 0.9], [2.0, 0.12, 0.8], WRACK, collide=False)
            for j in range(5):
                b.sphere([X + sgn * rng.uniform(-1.3, 1.3), SEAT_Y + 0.25, z + rng.uniform(-1.1, 1.1)],
                         [0.5, 0.5, 0.5], PEARL if j % 2 else TRIM, material="metal", collide=False)
            b.mark("siren", X, SEAT_Y, z, name="the %s%s cove" % ("north" if z < 0 else "south",
                                                                  "west" if sgn < 0 else "east"))
            # a longboat she took, sunk beside her rock: her keel and ribs
            # standing out of the water
            bx, bz = X + sgn * 9.0, z - out * 4.0
            b.box([bx, SEABED + 0.3, bz], [1.0, 0.6, 9.0], WOOD_DARK)
            for j in range(5):
                rz = bz - 3.6 + j * 1.8
                hh = 0.8 + 0.5 * ((j * 7) % 3)
                for e in (-1.0, 1.0):
                    b.box([bx + e * 1.6, SEABED + 0.6 + hh / 2.0 + 0.6, rz], [0.4, hh + 1.2, 0.4], WOOD[j % 3])
            b.box([bx, SEABED + 0.6 + 0.25, bz + 4.4], [1.0, 0.5, 0.8], WOOD[1])
            # skerries out to sea behind her along the cove's sides
            for dx, dz, w, h in ((-16.0, 14.0, 4.0, 1.6), (15.0, 22.0, 5.0, 2.8), (-15.0, 30.0, 4.4, 4.0),
                                 (16.0, 8.0, 3.6, 0.8)):
                stack(isle, X + sgn * dx, z + out * dz, w, w * 0.9, h, steps=2)
    # the Teeth: a ridge of tall columns across the head of each north cove,
    # with the Keyhole through it in line with the siren
    for sgn in (-1.0, 1.0):
        x0, x1, z0, z1 = TEETH
        x = x0
        k = 0
        while x < x1 - 0.1:
            if KEYHOLE[0] - 0.05 <= x < KEYHOLE[1]:
                x = KEYHOLE[1]
                continue
            w = min(x1 - x, rng.uniform(3.0, 4.2))
            if x < KEYHOLE[0] < x + w:
                w = KEYHOLE[0] - x
            if x1 - (x + w) < 1.5:
                w = x1 - x
            h = 7.0 + 6.0 * abs(math.sin(x * 0.37 + 1.0)) + rng.uniform(-0.6, 0.6)
            for zz0, zz1, hh in ((z0, z0 + 3.6, h), (z0 + 3.6, z1, h * rng.uniform(0.7, 0.88))):
                xa, xb = sorted((sgn * x, sgn * (x + w)))
                b.box([(xa + xb) / 2.0, hh / 2.0, (zz0 + zz1) / 2.0], [xb - xa, hh, zz1 - zz0],
                      BASALT[k % 4], studs=True)
            k += 1
            x += w
        # the Keyhole's lintel and its stepped corners
        xa, xb = sorted((sgn * KEYHOLE[0], sgn * KEYHOLE[1]))
        b.box([(xa + xb) / 2.0, (9.2 + 12.8) / 2.0, (z0 + z1) / 2.0], [xb - xa, 3.6, z1 - z0], BASALT[2],
              studs=True)
        for e in (KEYHOLE[0], KEYHOLE[1] - 1.4):
            ca, cb = sorted((sgn * e, sgn * (e + 1.4)))
            b.box([(ca + cb) / 2.0, 8.4, (z0 + z1) / 2.0], [cb - ca, 1.6, z1 - z0], BASALT[1])
    # the Organ Pipes: a curtain of tall thin columns across the head of each
    # south cove, slits between them (the song comes through; nobody else)
    for sgn in (-1.0, 1.0):
        x0, x1, z0, z1 = PIPES
        n = int((x1 - x0) // 3.2)
        for k in range(n):
            xa = x0 + k * (x1 - x0) / n
            xb = xa + (x1 - x0) / n - 1.2
            h = 8.0 + 8.0 * math.sin(math.pi * (k + 0.5) / n) + (1.4 if k % 2 else 0.0)
            ca, cb = sorted((sgn * xa, sgn * xb))
            b.box([(ca + cb) / 2.0, h / 2.0, (z0 + z1) / 2.0], [cb - ca, h, z1 - z0], BASALT[k % 4], studs=True)
            b.box([(ca + cb) / 2.0, h + 0.06, (z0 + z1) / 2.0], [(cb - ca) * 0.6, 0.12, (z1 - z0) * 0.6],
                  (LICHEN[0], MACHAIR[0], THRIFT)[k % 3], collide=False)
        # a plinth along their foot on the land side
        xa, xb = sorted((sgn * x0, sgn * x1))
        b.box([(xa + xb) / 2.0, 0.6, z0 - 1.2], [xb - xa, 1.2, 2.4], BASALT[3], studs=True)


# =============================================================== the wreck
def _wreck(isle: Isle) -> None:
    """The Lorelei, broken in two across the reef: three decks in each half
    (the hold, the gun deck, the main deck), breaches in her sides at the
    hold, stairs up the middle, the forecastle and the foremast in the bow,
    the great cabin and the poop deck in the stern."""
    b = isle.b
    rng = isle.rng

    def box(x0, x1, y0, y1, z0, z1, colour, **kw):
        b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)

    def both(x0, x1, y0, y1, z0, z1, colour, **kw):
        box(x0, x1, y0, y1, z0, z1, colour, **kw)
        box(-x1, -x0, y0, y1, z0, z1, colour, **kw)

    # her side in bands: tar and weed below the waterline she had, the
    # planking, the black wale, a band of ochre at the gunwale, a gilt rail
    def side(x0, x1, y0, y1, z0, z1, wood):
        cuts = [y0] + [c for c in (3.0, 9.0, 9.6, y1 - 2.6, y1 - 2.0, y1 - 0.4) if y0 + 0.05 < c < y1 - 0.05] + [y1]
        cuts = sorted(set(cuts))
        for ya, yb in zip(cuts, cuts[1:]):
            if yb <= 3.0:
                colour = "#2e3428"
            elif ya >= y1 - 0.45:
                colour = "#b89040"
            elif ya >= 9.0 - 0.01 and yb <= 9.6 + 0.01:
                colour = "#1e1610"
            elif ya >= y1 - 2.65 and yb <= y1 - 1.95:
                colour = "#b8902a"
            else:
                colour = wood
            both(x0, x1, ya, yb, z0, z1, colour)

    def top_at(half, za, zb):
        if half == "bow":
            return FORE_Y + 1.0 if zb <= -46.0 + 1e-6 else MAIN_Y + 1.0
        return POOP_Y + 1.0 if za >= 44.0 - 1e-6 else MAIN_Y + 1.0

    for half, segs, breach in (("bow", BOW_SEGS, (-38.0, -31.0)), ("stern", STERN_SEGS, (31.0, 38.0))):
        for k, (z0, z1, w) in enumerate(segs):
            # the side, cut where the breach is and where the poop starts
            cuts = sorted({z0, z1} | {c for c in (breach[0], breach[1], 44.0) if z0 < c < z1})
            for za, zb in zip(cuts, cuts[1:]):
                top = top_at(half, za, zb)
                if za >= breach[0] - 1e-6 and zb <= breach[1] + 1e-6:
                    side(w - WALL, w, GUN_Y - 0.6, top, za, zb, WOOD[(k + 1) % 3])
                    for zz in (za + 0.5, zb - 0.5):
                        both(w - WALL + 0.2, w - 0.2, GUN_Y - 1.8, GUN_Y - 0.6, zz - 0.5, zz + 0.5, WOOD_DARK)
                else:
                    side(w - WALL, w, 0.0, top, za, zb, WOOD[k % 3])
            # gunports in a row along her side, their lids shut
            port = z0 + 2.0
            while port < z1 - 1.5:
                if not (breach[0] - 1.2 < port < breach[1] + 1.2) and abs(port) > GAP + 1.5:
                    both(w, w + 0.12, GUN_Y + 1.2, GUN_Y + 2.6, port - 0.7, port + 0.7, "#1e1610", collide=False)
                port += 4.0
            # her hold's floor
            inner = w - WALL
            box(-inner, inner, 0.0, HOLD_Y, z0, z1, PLANK, studs=True)
        # where her width changes, the step in her side is closed (on the
        # narrower part's side of the line, as high as the wider part's side)
        for (za, zb, wa), (zc, zd, wb) in zip(segs, segs[1:]):
            lo, hi = sorted((wa, wb))
            if wa < wb:
                zz0, zz1, wide = zb - WALL, zb, zb + 0.01
            else:
                zz0, zz1, wide = zb, zb + WALL, zb - 0.01
            side(lo, hi, 0.0, top_at(half, wide, wide), zz0, zz1, WOOD[1])
    # the stem and the transom
    box(-4.5, 4.5, 0.0, FORE_Y + 1.0, -60.2, -59.0, WOOD[2])
    box(-11.0, 11.0, 0.0, POOP_Y + 1.0, 58.0, 59.2, WOOD[2])

    # ---- the bow: gun deck, main deck, forecastle
    # gun deck: open over the stair up from the hold (x -2.2..2.2, z -30..-18)
    for x0, x1, z0, z1 in ((-10.8, -2.2, -46.0, -18.0), (2.2, 10.8, -46.0, -18.0), (-2.2, 2.2, -46.0, -30.0),
                           (-8.8, 8.8, -52.0, -46.0), (-6.3, 6.3, -56.0, -52.0)):
        box(x0, x1, GUN_Y - 0.6, GUN_Y, z0, z1, PLANK, studs=True)
    # main deck: open over the stair up from the gun deck (z -42..-32)
    for x0, x1, z0, z1 in ((-10.8, -2.2, -46.0, -18.0), (2.2, 10.8, -46.0, -18.0), (-2.2, 2.2, -46.0, -42.0),
                           (-2.2, 2.2, -32.0, -18.0)):
        box(x0, x1, MAIN_Y - 0.6, MAIN_Y, z0, z1, PLANK, studs=True)
    # the forecastle: solid over the bow, stairs up to it either side
    for x0, x1, z0, z1 in ((-8.8, 8.8, -52.0, -46.0), (-6.3, 6.3, -56.0, -52.0), (-3.3, 3.3, -59.0, -56.0)):
        box(x0, x1, MAIN_Y - 0.6, FORE_Y, z0, z1, WOOD[0], studs=True)
    for lo, hi in ((-8.6, -5.2), (5.2, 8.6)):
        stairs(isle, "z", -40.0, -46.0, lo, hi, MAIN_Y, FORE_Y, WOOD_DARK, rise=0.8)
    stairs(isle, "z", -21.0, -30.0, -2.0, 2.0, HOLD_Y, GUN_Y, WOOD_DARK, rise=0.8)
    stairs(isle, "z", -33.0, -42.0, -2.0, 2.0, GUN_Y, MAIN_Y, WOOD_DARK, rise=0.8)

    # ---- the stern: gun deck, main deck, the great cabin, the poop
    for x0, x1, z0, z1 in ((-10.8, -2.2, 18.0, 50.0), (2.2, 10.8, 18.0, 50.0), (-2.2, 2.2, 30.0, 50.0),
                           (-9.8, 9.8, 50.0, 58.0)):
        box(x0, x1, GUN_Y - 0.6, GUN_Y, z0, z1, PLANK, studs=True)
    for x0, x1, z0, z1 in ((-10.8, -2.2, 18.0, 44.0), (2.2, 10.8, 18.0, 44.0), (-2.2, 2.2, 18.0, 32.0),
                           (-10.8, 10.8, 44.0, 50.0), (-9.8, 9.8, 50.0, 58.0)):
        box(x0, x1, MAIN_Y - 0.6, MAIN_Y, z0, z1, PLANK, studs=True)
    stairs(isle, "z", 21.0, 30.0, -2.0, 2.0, HOLD_Y, GUN_Y, WOOD_DARK, rise=0.8)
    stairs(isle, "z", 33.0, 42.0, -2.0, 2.0, GUN_Y, MAIN_Y, WOOD_DARK, rise=0.8)
    # the great cabin's front: a door in the middle, windows either side
    for x0, x1, y0, y1 in ((-10.8, -4.0, MAIN_Y, POOP_Y - 0.6), (-4.0, -1.8, MAIN_Y + 5.0, POOP_Y - 0.6),
                           (-1.8, 1.8, MAIN_Y + 5.6, POOP_Y - 0.6), (1.8, 4.0, MAIN_Y + 5.0, POOP_Y - 0.6),
                           (4.0, 10.8, MAIN_Y, POOP_Y - 0.6), (-4.0, -1.8, MAIN_Y, MAIN_Y + 1.6),
                           (1.8, 4.0, MAIN_Y, MAIN_Y + 1.6)):
        box(x0, x1, y0, y1, 44.0, 45.0, WOOD[1])
    for x0 in (-4.0, 1.8):
        box(x0, x0 + 2.2, MAIN_Y + 1.6, MAIN_Y + 5.0, 44.3, 44.7, "#ffd890", material="glass", alpha=0.5)
    # the poop deck over it, stairs up either side of the cabin door
    box(-10.8, 10.8, POOP_Y - 0.6, POOP_Y, 44.0, 50.0, PLANK, studs=True)
    box(-9.8, 9.8, POOP_Y - 0.6, POOP_Y, 50.0, 58.0, PLANK, studs=True)
    for lo, hi in ((-9.6, -6.0), (6.0, 9.6)):
        stairs(isle, "z", 36.0, 44.0, lo, hi, MAIN_Y, POOP_Y, WOOD_DARK, rise=0.8)
    box(-6.0, 6.0, POOP_Y, POOP_Y + 1.0, 44.0, 44.6, WOOD_DARK)

    # ---- the break: her planking and ribs ragged at both broken ends, the
    # deck ends splintered out over the gap
    for zb, sgn in ((-GAP, -1.0), (GAP, 1.0)):
        out = -sgn                                       # from her broken end out into the gap
        for k, (x0, x1) in enumerate(((10.8, 12.0), (-12.0, -10.8))):
            for j, (y0, y1) in enumerate(((0.0, 4.0), (4.0, 9.0), (9.0, MAIN_Y + 1.0))):
                stick = (0.6, 1.4, 0.8)[(j + k) % 3]
                za, zc = sorted((zb, zb + out * stick))
                box(x0, x1, y0, y1, za, zc, WOOD[(j + 1) % 3])
        for k, x in enumerate((-9.0, -4.6, 0.0, 4.6, 9.0)):
            jag = 0.6 + 0.9 * ((k * 3) % 4) / 3.0
            for y in (GUN_Y, MAIN_Y):
                if y == GUN_Y and x == 0.0:
                    continue
                za, zc = sorted((zb, zb + out * jag))
                box(x - 1.0, x + 1.0, y - 0.6, y, za, zc, WOOD[k % 3])

    # ---- masts, yards, bowsprit
    for x, z, y0, h in ((0.0, -50.0, FORE_Y, 13.0), (0.0, 26.0, MAIN_Y, 24.0), (0.0, 52.0, POOP_Y, 11.0)):
        b.cyl([x, y0 + h / 2.0, z], [1.6, h, 1.6], WOOD[2])
        b.cyl([x, y0 + h * 0.62, z + 1.1], [0.6, 14.0 if h > 20 else 10.0, 0.6], WOOD_DARK, collide=False,
              r=[0.0, 0.0, math.pi / 2.0 + 0.12])
        box(-0.5, 0.5, y0 + h * 0.62 - 0.4, y0 + h * 0.62 + 0.4, z + 0.8, z + 1.4, IRON, material="metal",
            collide=False)
    b.cyl([0.0, FORE_Y + 4.0, -66.0], [0.9, 15.0, 0.9], WOOD[1], collide=False, r=[-1.15, 0.0, 0.0])
    # the figurehead: a siren, gilded, her eyes catching the light
    box(-0.9, 0.9, 9.0, 14.0, -61.0, -60.2, "#d8b048", material="metal")
    box(-0.7, 0.7, 14.0, 15.4, -61.2, -60.2, "#e8c868", material="metal")
    b.box([0.0, 13.0, -61.8], [3.6, 0.5, 1.2], "#d8b048", material="metal", collide=False, r=[0.4, 0.0, 0.0])
    for e in (-0.3, 0.3):
        box(e - 0.12, e + 0.12, 14.8, 15.0, -61.3, -61.2, "#9af0ff", material="neon", collide=False)
    # the name on her transom, the stern gallery's windows lit
    b.box([0.0, MAIN_Y - 3.6, 59.25], [12.0, 1.6, 0.1], WOOD_DARK, collide=False,
          decal="t~LORELEI~%s~#e8c868~7.5" % WOOD_DARK)
    for k in range(5):
        x = -8.0 + k * 4.0
        box(x - 1.2, x + 1.2, MAIN_Y + 1.4, MAIN_Y + 4.6, 59.2, 59.35, "#ffd890", material="neon", collide=False)
        box(x - 1.2, x + 1.2, GUN_Y + 1.4, GUN_Y + 3.8, 59.2, 59.35, "#3a2a1e", collide=False)

    # quarter galleries on her stern corners, windows lit
    both(11.0, 12.6, MAIN_Y, POOP_Y - 0.6, 51.2, 57.0, WOOD[1])
    both(11.0, 13.0, POOP_Y - 0.6, POOP_Y, 51.2, 57.2, "#b89040")
    both(11.0, 12.2, MAIN_Y - 1.6, MAIN_Y, 52.0, 56.2, WOOD_DARK)
    for z in (52.4, 54.1, 55.8):
        both(12.6, 12.7, MAIN_Y + 1.6, MAIN_Y + 4.0, z - 0.6, z + 0.6, "#ffd890", material="neon", collide=False)
    # shrouds from the masts down to her rails
    for z, y0, h in ((-50.0, FORE_Y, 13.0), (26.0, MAIN_Y, 24.0), (52.0, POOP_Y, 11.0)):
        top_y, foot_y = y0 + h * 0.78, y0 + 1.0
        for sgn in (-1.0, 1.0):
            foot_x = sgn * (6.0 if z < -40.0 else (10.6 if z < 40.0 else 9.4))
            dx, dy = -foot_x, top_y - foot_y
            length = math.hypot(dx, dy)
            for dz in (-1.6, 1.6):
                b.box([foot_x / 2.0, (top_y + foot_y) / 2.0, z + dz], [0.16, length, 0.16], ROPE, collide=False,
                      r=[0.0, 0.0, -math.atan2(dx, dy)])

    # ---- inside: cargo in the holds, cannons on the gun decks, lamps
    for zz in (-26.4, -22.2, 27.6, 40.4, 45.2):
        x = 7.4 if zz in (-26.4, 40.4) else 7.0
        for xx in (x, -x):
            box(xx - 1.3, xx + 1.3, HOLD_Y, HOLD_Y + 2.6, zz - 1.3, zz + 1.3, "#7a5a38", decal="planks")
    for z in (-40.0, -30.0, 22.0, 48.0):
        for xx in (8.6, -8.6):
            b.cyl([xx, HOLD_Y + 1.3, z], [2.0, 2.6, 2.0], "#6a4a2a")
    for z in (-33.0, -21.0, 29.0, 47.0):
        for xx in (8.6, -8.6):
            b.cyl([xx, GUN_Y + 0.7, z], [1.4, 1.4, 1.4], WOOD_DARK)
    for z in (-38.0, -26.0, 24.0, 40.0):
        for xs in (1.0, -1.0):
            x = xs * 8.4
            box(x - 1.3, x + 1.3, GUN_Y, GUN_Y + 1.2, z - 1.0, z + 1.0, "#4a3220")
            b.cyl([x + xs * 1.0, GUN_Y + 1.8, z], [1.1, 3.6, 1.1], IRON, material="metal",
                  r=[0.0, 0.0, math.pi / 2.0])
    # lamps on her sides between decks
    for z in (-42.0, -24.0, 24.0, 42.0):
        for y in (GUN_Y + 3.4, HOLD_Y + 3.4):
            both(10.4, 10.8, y, y + 1.0, z - 0.4, z + 0.4, LAMP, material="neon")
            both(10.2, 10.8, y + 1.0, y + 1.3, z - 0.5, z + 0.5, IRON, material="metal")
    # the great cabin: the captain's table, his log open on it, the stern
    # bench, his sea chest -- and a pot of candle wax on the shelf
    box(-3.0, 3.0, MAIN_Y, MAIN_Y + 2.6, 50.0, 53.0, WOOD[0])
    b.box([0.0, MAIN_Y + 2.63, 51.5], [4.4, 0.06, 2.2], "#e8dcb8", collide=False, decal="pb_map")
    b.box([-1.2, MAIN_Y + 2.71, 52.0], [1.6, 0.1, 1.1], "#f4ecd8", collide=False,
          decal="t~she sings~#f4ecd8~#3a2a1e~1.45")
    box(-9.6, 9.6, MAIN_Y, MAIN_Y + 1.6, 56.2, 58.0, "#7a3a2a")
    box(6.4, 9.0, MAIN_Y, MAIN_Y + 2.0, 46.0, 48.4, "#7a4a28")
    box(6.3, 9.1, MAIN_Y + 2.0, MAIN_Y + 2.4, 45.9, 48.5, TRIM, material="metal")
    box(-10.8, -9.4, MAIN_Y + 3.2, MAIN_Y + 3.4, 46.0, 50.0, WOOD_DARK)
    b.cyl([-10.1, MAIN_Y + 3.9, 48.0], [0.9, 1.0, 0.9], "#f0e6c0")
    b.box([-10.1, MAIN_Y + 4.42, 48.0], [0.9, 0.04, 0.9], "#f0e6c0", collide=False,
          decal="t~WAX~#f0e6c0~#3a2a1e~1")
    box(-0.4, 0.4, POOP_Y - 1.6, POOP_Y - 0.6, 51.1, 51.9, IRON, material="metal")
    box(-0.3, 0.3, POOP_Y - 2.6, POOP_Y - 1.6, 51.2, 51.8, LAMP, material="neon")
    # the wheel on the poop, and her great stern lantern
    box(-0.6, 0.6, POOP_Y, POOP_Y + 2.4, 47.4, 48.6, WOOD[0])
    b.cyl([0.0, POOP_Y + 3.2, 48.0], [2.8, 0.3, 2.8], "#7a4a28", collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    box(-0.6, 0.6, POOP_Y, POOP_Y + 3.2, 57.0, 58.0, IRON, material="metal")
    box(-1.0, 1.0, POOP_Y + 3.2, POOP_Y + 5.4, 56.5, 58.5, "#ffcf7a", material="neon")
    b.cone([0.0, POOP_Y + 6.2, 57.5], [2.4, 1.6, 2.4], IRON, material="metal", collide=False)


# ======================================================= the pearl throne
def _throne(isle: Isle) -> None:
    """In the gap between the halves: a dais of coral stone, the idol's
    altar on it, and behind it the Pearl Throne -- a scallop shell standing
    open like a fan, a pearl as big as a man in its hinge."""
    b = isle.b
    tiers(isle, (-13.0, 13.0, -13.0, 13.0), (1.2, 2.4, 3.6), (BASALT[1], "#c88a8a", SHELL[3]), inset=2.0)
    isle.idol(0.0, 3.6, 2.6, colour="#d8b8ae")
    # the shell: a hinge block on the dais, ribs fanning up from it
    b.box([0.0, 3.6 + 1.2, -7.4], [7.0, 2.4, 2.0], SHELL[3])
    for k in range(11):
        a = -1.25 + k * 2.5 / 10.0
        length = 15.0 - abs(a) * 2.4
        cx = math.sin(a) * length / 2.0
        cy = 3.6 + 2.0 + math.cos(a) * length / 2.0
        b.box([cx, cy, -7.4], [1.9, length, 0.7], SHELL[k % 4], collide=abs(a) < 1e-6, r=[0.0, 0.0, -a])
        b.box([math.sin(a) * length, 3.6 + 2.0 + math.cos(a) * length, -7.4], [1.2, 1.2, 0.9], SHELL[(k + 2) % 4],
              collide=False, r=[0.0, 0.0, -a])
    for k in range(10):
        a = -1.25 + (k + 0.5) * 2.5 / 10.0
        length = (15.0 - abs(a) * 2.4) * 0.92
        b.box([math.sin(a) * length / 2.0, 3.6 + 2.0 + math.cos(a) * length / 2.0, -7.75], [2.4, length, 0.3],
              SHELL[(k + 1) % 4], collide=False, r=[0.0, 0.0, -a])
    b.sphere([0.0, 3.6 + 2.4 + 2.2, -7.2], [4.4, 4.4, 4.4], PEARL, material="neon", alpha=0.95, collide=False)
    # pearl lamps on coral posts at the dais's corners, coral growing up its sides
    for x in (-11.8, 11.8):
        for z in (-11.8, 11.8):
            b.cyl([x, 1.2 + 1.2, z], [0.9, 2.4, 0.9], CORAL[0])
            b.sphere([x, 1.2 + 2.4 + 0.55, z], [1.3, 1.3, 1.3], PEARL, material="neon")
    for k, (x, z) in enumerate(((-13.6, -6.0), (13.6, -6.0), (-13.6, 7.0), (13.6, 7.0))):
        for j, (h, w) in enumerate(((2.2, 1.0), (3.2, 0.7), (1.6, 0.8))):
            dz = (j - 1) * 0.9
            b.box([x + (0.3 if x > 0 else -0.3) * j, h / 2.0, z + dz], [w, h, w], CORAL[(k + j) % 3])


# ======================================================== the lighthouse
def _lighthouse(isle: Isle) -> None:
    """The lighthouse on the headland: a whitewashed tower with red bands
    on a plinth of the headland's own rock, a stair winding round the
    outside of it up to the gallery, the lantern room on top."""
    b = isle.b
    cx, cz = LIGHT
    x0, x1, z0, z1 = cx - 6.0, cx + 6.0, cz - 6.0, cz + 6.0
    # the plinth, solid from the ground
    px0, px1, pz0, pz1 = LIGHT_PLINTH
    b.box([(px0 + px1) / 2.0, LIGHT_Y / 2.0, (pz0 + pz1) / 2.0], [px1 - px0, LIGHT_Y, pz1 - pz0], STONE[1], studs=True)
    y = LIGHT_Y
    bands = [(4.2, WHITEWASH), (1.0, LIGHT_RED), (4.2, WHITEWASH), (1.0, LIGHT_RED), (4.2, WHITEWASH),
             (1.0, LIGHT_RED), (GALLERY_Y - LIGHT_Y - 15.6, WHITEWASH)]
    for h, colour in bands:
        b.box([cx, y + h / 2.0, cz], [12.0, h, 12.0], colour)
        y += h
    # windows up the tower, where the stair does not cover them
    for (wx, wz, face), heights in (((cx, z1 + 0.06, "z"), (17.6, 23.2)), ((cx, z0 - 0.06, "z"), (24.6,)),
                                    ((x1 + 0.06, cz, "x"), (20.6, 25.0)), ((x0 - 0.06, cz, "x"), (14.6, 19.0))):
        for yy in heights:
            size = [1.4, 2.2, 0.12] if face == "z" else [0.12, 2.2, 1.4]
            b.box([wx, yy, wz], size, "#2a3444", collide=False)
    # the stair: up the south face going east, the east face going north,
    # the north face going west and the west face going south to the gallery
    lv = [LIGHT_Y, LIGHT_Y + 4.0, LIGHT_Y + 8.0, LIGHT_Y + 12.0, GALLERY_Y]
    flight(b, "x", x0, x1, z1, z1 + 3.0, lv[0], lv[1], STONE[0], fill=LIGHT_Y, rise=0.8)
    flight(b, "z", z1, z0, x1, x1 + 3.0, lv[1], lv[2], STONE[0], fill=lv[1], rise=0.8)
    flight(b, "x", x1, x0, z0 - 3.0, z0, lv[2], lv[3], STONE[0], fill=lv[2], rise=0.8)
    flight(b, "z", z0, z1, x0 - 3.0, x0, lv[3], lv[4], STONE[0], fill=lv[3], rise=0.8)
    # the landings at the corners: buttresses from the plinth
    for (a0, a1, c0, c1), top in (((x1, x1 + 3.0, z1, z1 + 3.0), lv[1]), ((x1, x1 + 3.0, z0 - 3.0, z0), lv[2]),
                                  ((x0 - 3.0, x0, z0 - 3.0, z0), lv[3])):
        b.box([(a0 + a1) / 2.0, (LIGHT_Y + top) / 2.0, (c0 + c1) / 2.0], [a1 - a0, top - LIGHT_Y, c1 - c0],
              STONE[2], studs=True)
    # the gallery round the top (round the tower's own top, open over the
    # last flight), its railing, the lantern room
    gy = GALLERY_Y
    for r in ((x0, x1 + 3.0, z1, z1 + 3.0), (x1, x1 + 3.0, z0, z1), (x0, x1 + 3.0, z0 - 3.0, z0),
              (x0 - 3.0, x0, z1, z1 + 3.0), (x0 - 3.0, x0, z0 - 3.0, z0)):
        slab(b, r, gy, 0.6, STONE[2], studs=True)
    for r in ((x0 - 3.0, x1 + 3.0, z1 + 2.6, z1 + 3.0), (x1 + 2.6, x1 + 3.0, z0 - 3.0, z1 + 2.6),
              (x0 - 3.0, x1 + 2.6, z0 - 3.0, z0 - 2.6)):
        b.box([(r[0] + r[1]) / 2.0, gy + 0.6, (r[2] + r[3]) / 2.0], [r[1] - r[0], 1.2, r[3] - r[2]], IRON,
              material="metal")
    b.box([cx, gy + 2.6, cz], [6.0, 5.2, 6.0], "#cfe6ee", material="glass", alpha=0.35)
    b.box([cx, gy + 1.4, cz], [2.4, 2.8, 2.4], "#fff2c0", material="neon")
    b.box([cx, gy + 5.5, cz], [7.0, 0.6, 7.0], LIGHT_RED)
    b.cone([cx, gy + 7.4, cz], [6.0, 3.2, 6.0], LIGHT_RED, collide=False)
    b.cyl([cx, gy + 10.0, cz], [0.3, 2.4, 0.3], IRON, material="metal", collide=False)
    b.box([cx + 0.6, gy + 10.6, cz], [1.6, 0.5, 0.1], IRON, material="metal", collide=False)


# ============================================================= the chapel
def _chapel(isle: Isle) -> None:
    """The drowned sailors' chapel on the promontory: roofless, its
    windows empty, a bell in the cote over the far gable; graves round
    it; and out past it the sea arch to the Pulpit, where a sailor stands
    lashed to a mast."""
    b = isle.b
    x0, x1, z0, z1 = CHAPEL
    bx0, bx1, bz0, bz1 = CHAPEL_BASE
    b.box([(bx0 + bx1) / 2.0, CHAPEL_Y / 2.0, (bz0 + bz1) / 2.0], [bx1 - bx0, CHAPEL_Y, bz1 - bz0], STONE[1],
          studs=True)
    y = CHAPEL_Y
    # the gable with the door (north, towards the wreck), the far gable with a
    # window, the long walls with two windows each
    holed_wall(b, "x", z0 + 0.45, 0.9, x0, x1, y, y + 8.0, STONE[0], holes=[(-1.8, 1.8, y, y + 5.8)])
    holed_wall(b, "x", z1 - 0.45, 0.9, x0, x1, y, y + 9.0, STONE[0], holes=[(-1.0, 1.0, y + 3.0, y + 6.6)])
    for sx in (x0 + 0.45, x1 - 0.45):
        holed_wall(b, "z", sx, 0.9, z0 + 0.9, z1 - 0.9, y, y + 6.0, STONE[2],
                   holes=[(70.5, 72.5, y + 2.4, y + 4.8), (79.5, 81.5, y + 2.4, y + 4.8)])
    # the bell cote over the far gable, and the bell
    b.box([0.0, y + 10.5, z1 - 0.45], [4.0, 3.0, 0.9], STONE[0])
    b.box([0.0, y + 12.6, z1 - 0.45], [2.4, 1.2, 0.9], STONE[1])
    b.box([0.0, y + 10.9, z1 - 0.45 - 0.75], [0.3, 0.6, 0.6], IRON, material="metal", collide=False)
    # inside: broken pews, the altar with its candles, the plaque
    for k, z in enumerate((71.0, 74.0, 77.0)):
        for sx in (-1.0, 1.0):
            xa, xb = sorted((sx * 2.6, sx * (7.6 - (k % 2) * 1.4)))
            b.box([(xa + xb) / 2.0, y + 0.6, z], [xb - xa, 1.2, 1.2], WOOD[k % 3])
    b.box([0.0, y + 1.0, 81.6], [5.0, 2.0, 1.8], STONE[2])
    for x in (-1.8, 1.8):
        b.cyl([x, y + 2.4, 81.6], [0.4, 0.8, 0.4], "#f0e6c0")
        b.box([x, y + 3.0, 81.6], [0.2, 0.4, 0.2], "#ffcf7a", material="neon")
    b.box([x1 - 0.96, y + 3.4, 76.0], [4.4, 1.8, 0.12], "#b8b0a0", collide=False, r=[0.0, -math.pi / 2.0, 0.0],
          decal="t~LOST TO THE SINGING ROCKS~#b8b0a0~#3a3028~2.4")
    # graves either side
    for k, (x, z) in enumerate(((-15.0, 70.0), (-18.0, 75.0), (-15.0, 80.0), (15.0, 70.0), (18.0, 75.0),
                                (15.0, 80.0))):
        top = isle.top(x, z, 12.0)
        b.box([x, top + 1.2, z], [1.2, 2.4, 0.4], STONE[k % 3])
        b.box([x, top + 1.8, z], [2.6, 0.5, 0.4], STONE[k % 3])
    # steps up from behind the chapel onto the sea arch, the arch, the Pulpit
    for k, (za, zb, top) in enumerate(((bz1, bz1 + 1.4, 5.4), (bz1 + 1.4, bz1 + 2.8, 6.4), (bz1 + 2.8, 88.0, 7.4))):
        b.box([0.0, top / 2.0, (za + zb) / 2.0], [10.0, top, zb - za], BASALT[k % 4], studs=True)
    for k, (za, zb, ya) in enumerate(((88.0, 92.0, SEABED), (92.0, 93.4, 3.6), (93.4, 98.6, 4.8),
                                      (98.6, 100.0, 3.6))):
        b.box([0.0, (ya + 8.0) / 2.0, (za + zb) / 2.0], [10.0, 8.0 - ya, zb - za], BASALT[k % 4], studs=True)
    for k, (za, zb, top) in enumerate(((100.0, 104.0, 8.0), (104.0, 108.0, 8.8), (108.0, 114.0, 9.6))):
        b.box([0.0, (SEABED + top) / 2.0, (za + zb) / 2.0], [14.0, top - SEABED, zb - za], BASALT[(k + 1) % 4],
              studs=True)
    for x in (-8.6, 8.6):
        b.box([x, (SEABED + 5.0) / 2.0, 109.0], [3.2, 5.0 - SEABED, 8.0], BASALT[3], studs=True)
    # the mast on the Pulpit, a sailor lashed to it (the rig struggles)
    b.cyl([3.6, 9.6 + 6.0, 110.0], [1.2, 12.0, 1.2], WOOD[2])
    b.cyl([3.6, 9.6 + 9.4, 110.0], [0.5, 8.0, 0.5], WOOD_DARK, collide=False, r=[0.0, 0.0, math.pi / 2.0])


# ========================================================== the reef walk
def _walk(isle: Isle, sgn: float) -> None:
    """One side of the middle: the pearl beds (the diving rock, the
    stepping stones, the raft, the jetty), the bothy, the tide pools."""
    b = isle.b

    def X(x):
        return sgn * x

    def box(x0, x1, y0, y1, z0, z1, colour, **kw):
        xa, xb = sorted((X(x0), X(x1)))
        b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [xb - xa, y1 - y0, z1 - z0], colour, **kw)

    # the diving rock in the middle of the pearl beds, stones across to it
    for k, (x0, x1, z0, z1, top) in enumerate(((66.0, 71.0, -5.0, 0.0, 1.6), (71.0, 76.0, -5.0, 0.0, 2.4),
                                               (66.0, 71.0, 0.0, 5.0, 2.0), (71.0, 76.0, 0.0, 5.0, 1.2))):
        box(x0, x1, LAGOON_BED, top, z0, z1, BASALT[k], studs=True)
    for k, (x, z, top) in enumerate(((58.5, 0.4, -0.4), (61.5, -0.6, -0.2), (64.5, 0.6, 0.4), (77.5, -0.4, 0.4),
                                     (80.5, 0.6, -0.2), (83.5, -0.2, -0.4))):
        box(x - 1.5, x + 1.5, LAGOON_BED, top, z - 1.6, z + 1.6, BASALT[k % 4], studs=True)
    # the causeway: columns stepping down into the pearl beds off the north
    # and the south shores
    for k, (x0, x1) in enumerate(((56.0, 59.4), (59.4, 62.6), (62.6, 66.2), (66.2, 69.4), (69.4, 72.8))):
        for j, (z0, z1) in enumerate(((-22.0, -19.4), (-19.4, -16.8), (-16.8, -14.6))):
            top = -0.2 - j * 0.8 - (k % 2) * 0.4
            box(x0, x1, LAGOON_BED, top, z0, z1, BASALT[(k + j) % 4], studs=True)
    for k, (x0, x1) in enumerate(((75.4, 78.8), (78.8, 82.4), (82.4, 86.0))):
        for j, (z0, z1) in enumerate(((19.4, 22.0), (16.8, 19.4), (14.6, 16.8))):
            top = -0.2 - j * 0.8 - (k % 2) * 0.4
            box(x0, x1, LAGOON_BED, top, z0, z1, BASALT[(k + j + 1) % 4], studs=True)
    # the divers' raft, moored, and their jetty
    box(76.0, 82.0, LAGOON_BED, -0.9, -16.0, -11.0, WOOD_DARK)
    box(76.0, 82.0, -0.9, -0.3, -16.0, -11.0, PLANK, studs=True)
    for x, z in ((77.2, -15.0), (80.8, -12.0)):
        b.cyl([X(x), -0.3 + 0.7, z], [1.4, 1.4, 1.4], "#a88a5a")
        b.sphere([X(x), -0.3 + 1.5, z], [1.2, 0.5, 1.2], "#8a8a82", collide=False)
    b.sphere([X(78.6), -0.3 + 0.8, -14.0], [1.6, 1.6, 1.6], "#c89a4a", material="metal")
    b.box([X(78.6), -0.3 + 0.8, -14.0 + 0.78], [0.9, 0.9, 0.1], "#2a3a44", collide=False)
    plank_bridge(isle, "z", 22.0, 12.0, X(71.5), 0.6, 3.4, LAGOON_BED, rails=False)
    for x in (70.1, 72.9):
        for z in (12.6, 17.0, 21.4):
            b.cyl([X(x), (LAGOON_BED + 0.6 - 0.95) / 2.0, z], [0.6, 0.6 - 0.95 - LAGOON_BED, 0.6], TIMBER)
    # the bothy: dry-stone walls, a turf roof, its door towards the lagoon
    x0, x1, z0, z1 = BOTHY
    box(x0, x1, 0.0, 0.4, z0, z1, STONE[1], studs=True)
    box(x0, x1, 0.4, 6.6, z0, z0 + 1.0, STONE[0])
    box(x0, x0 + 1.0, 0.4, 6.6, z0 + 1.0, z1 - 1.0, STONE[2])
    box(x1 - 1.0, x1, 0.4, 6.6, z0 + 1.0, z1 - 1.0, STONE[0])
    for a, c in ((x0, 96.4), (99.6, x1)):
        box(a, c, 0.4, 6.6, z1 - 1.0, z1, STONE[1])
    box(96.4, 99.6, 6.0, 6.6, z1 - 1.0, z1, WOOD_DARK)
    box(x0 - 0.8, x1 + 0.8, 6.6, 7.4, z0 - 0.8, z1 + 0.8, TURF_ROOF, studs=True)
    box(x0 + 1.0, x1 - 1.0, 7.4, 8.2, z0 + 1.0, z1 - 1.0, MACHAIR[1], studs=True)
    box(x0 + 1.2, x0 + 4.0, 0.4, 1.4, z0 + 1.2, z0 + 3.0, WOOD[0])
    box(x1 - 3.4, x1 - 1.2, 0.4, 2.6, z0 + 1.2, z0 + 3.2, "#8a6a3a")
    b.cyl([X(x0 + 2.4), 0.4 + 0.8, z1 - 3.0], [1.6, 1.6, 1.6], "#a88a5a")
    box(x1 - 1.0 - 0.3, x1 - 1.0, 3.6, 4.6, z0 + 4.6, z0 + 5.4, LAMP, material="neon")
    # the tide pools: a sandy floor a hand under the rim, water over it, a
    # rim of low columns round it
    for r in POOLS:
        xa, xb = r[0], r[1]
        box(xa, xb, 0.0, 0.1, r[2], r[3], "#b8a888", studs=True)
        box(xa, xb, 0.1, 0.55, r[2], r[3], "#4ab0a0", material="glass", alpha=0.5, collide=False)
        for k, (a0, a1, c0, c1) in enumerate(((xa - 2.0, xb + 2.0, r[2] - 2.0, r[2]), (xa - 2.0, xb + 2.0, r[3], r[3] + 2.0),
                                              (xa - 2.0, xa, r[2], r[3]), (xb, xb + 2.0, r[2], r[3]))):
            box(a0, a1, 0.0, 1.0 + 0.4 * (k % 2), c0, c1, BASALT[k % 4], studs=True)
    # flotsam from the wreck on the flats: a fallen yard
    xa, xb = sorted((X(18.0), X(36.0)))
    b.cyl([(xa + xb) / 2.0, 0.7, -44.0], [1.4, xb - xa, 1.4], WOOD[2], r=[0.0, 0.0, math.pi / 2.0])


# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    for sgn in (-1.0, 1.0):
        X = sgn
        isle.dig(X * 30.0, None, -32.0, "the wreck's shadow")
        isle.dig(X * 30.0, None, 32.0, "under the stern")
        isle.dig(X * 98.0, None, -88.0, "the north shingle")
        isle.dig(X * 98.0, None, 88.0, "the south shingle")
        isle.dig(X * 70.0, None, -40.0, "under the Teeth")
        isle.dig(X * 70.0, None, 40.0, "under the Organ Pipes")
        isle.dig(X * 94.0, None, 0.0, "the pearl divers' beach")
        isle.loot(X * 73.5, 2.4, -2.5, "gem", "the diving rock")
        isle.loot(X * 79.0, -0.3, -12.4, "any", "the divers' raft")
        isle.loot(X * 64.0, -1.0, -66.0, "any", "the north cove")
        isle.loot(X * 64.0, -1.0, 66.0, "any", "the south cove")
        isle.loot(X * 98.0, 0.4, -33.0, "any", "the bothy")
        isle.loot(X * 4.4, HOLD_Y, -24.0, "bar", "the bow's hold")
        isle.loot(X * 4.4, HOLD_Y, 24.0, "bar", "the stern's hold")
        isle.loot(X * 64.0, 12.8, -60.5, "gem", "on top of the Keyhole")
        isle.loot(X * 102.0, 0.1, 45.0, "any", "the tide pools")
    isle.dig(0.0, None, -68.0, "the headland")
    isle.dig(0.0, CHAPEL_Y, 75.5, "the chapel")
    isle.loot(0.0, GALLERY_Y, -98.0, "gem", "the lantern gallery")
    isle.loot(-3.0, 9.6, 111.0, "gem", "the Pulpit")
    isle.loot(0.0, MAIN_Y, 54.0, "bar", "the captain's cabin")
    isle.loot(0.0, FORE_Y, -54.0, "any", "the forecastle")


# ============================================================== hummocks
def _hummocks(isle: Isle, keep, cols) -> None:
    """Hummocks of salt meadow between the columns, so the grass is never
    flat for long either."""
    b = isle.b
    k = Keep(keep, margin=1.0)
    for r in cols:
        k.add(r, 0.6)
        k.add(mirror(r), 0.6)
    for r in isle.trails:
        k.add(r, 0.6)
    for kind in ("dig", "loot", "idol", "siren"):
        for m in b.points.get(kind) or []:
            x, z = m["p"][0] - b.ox, m["p"][2] - b.oz
            k.add((x - 3.0, x + 3.0, z - 3.0, z + 3.0), 0.5)
    for region, n in (((14.0, 52.0, -60.0, 60.0), 26), ((52.0, 102.0, -57.0, -24.0), 8),
                      ((52.0, 102.0, 24.0, 57.0), 8), ((84.0, 108.0, -100.0, -64.0), 6), ((84.0, 108.0, 64.0, 100.0), 6)):
        lumps(isle, region, n, k, (MACHAIR[1], MACHAIR[2], "#86a45a"), size=(3.6, 7.0), rise=(0.4, 0.7), steps=2)


# ================================================================== life
def _life(isle: Isle) -> None:
    b = isle.b
    for sgn in (-1.0, 1.0):
        for k, (x, z) in enumerate(SEATS):
            b.rig("sirenreef_siren", sgn * x, SEAT_Y, z, seed=k * 2 + (0 if sgn < 0 else 1),
                  yaw=round(math.atan2(-sgn * x, -z), 3))
        # the sea on the rocks, seals and kelp in the coves
        for x, z, w, e in ((49.0, -110.0, 6.0, 5.0), (79.0, -102.0, 7.0, 6.5), (48.0, 94.0, 6.0, 6.0),
                           (80.0, 88.0, 5.0, 4.6), (70.0, -118.0, 10.0, 7.0), (100.0, 104.0, 12.0, 5.2)):
            b.rig("sirenreef_spray", sgn * x, SEA_TOP, z, w=w, h=7.0, every=e, seed=x + z * 0.1,
                  yaw=0.0 if z > 0 else math.pi)
        b.rig("sirenreef_seals", sgn * 80.0, 0.8, -88.0, n=2, r=1.2, seed=sgn * 3.0)
        b.rig("sirenreef_seals", sgn * 48.0, 1.6, 94.0, n=2, r=1.2, seed=sgn * 5.0)
        for z in (-100.0, 100.0):
            b.rig("sirenreef_kelp", sgn * 64.0, SEABED, z, w=26.0, d=18.0, n=8, bed=SEABED, seed=sgn * 7.0 + z)
        b.rig("sirenreef_kelp", sgn * 61.0, LAGOON_BED, 14.0, w=6.0, d=10.0, n=4, bed=LAGOON_BED, seed=sgn * 11.0)
        b.rig("sirenreef_oysters", sgn * 62.0, LAGOON_BED, -12.0, w=8.0, d=10.0, n=6, seed=sgn * 13.0)
        b.rig("sirenreef_oysters", sgn * 82.0, LAGOON_BED, 9.0, w=5.0, d=10.0, n=5, seed=sgn * 17.0)
        b.rig("sirenreef_diver", sgn * 72.0, SEA_TOP, -12.0, raft_p=(sgn * 78.2, -0.3, -12.6), yaw=0.0,
              seed=sgn * 0.4 + 1.0, bed=LAGOON_BED)
        # puffins on the Teeth, the headland's edge
        for x, z, n, r in ((76.0, -62.0, 4, 1.2), (40.0, -104.0, 5, 3.0), (30.0, -88.0, 3, 2.0)):
            b.rig("sirenreef_puffins", sgn * x, isle.top(sgn * x, z, 40.0), z, n=n, r=r, seed=sgn * x + z)
        # the tide pools' life
        for k, r in enumerate(POOLS):
            b.rig("sirenreef_anemones", sgn * (r[0] + r[1]) / 2.0, 0.1, (r[2] + r[3]) / 2.0, w=r[1] - r[0] - 2.0,
                  d=r[3] - r[2] - 2.0, n=5, seed=sgn * 19.0 + k)
        b.rig("sirenreef_bottle", sgn * 116.0, SEA_TOP, 40.0, seed=sgn * 2.0)
        b.rig("rr_surf", sgn * (SHORE_X + 6.5), SEA_TOP + 0.3, 0.0, w=2 * CORE, yaw=sgn * math.pi / 2.0)
        for z in (-CORE - 8.5, CORE + 8.5):
            b.rig("rr_surf", sgn * (COVE[0] + COVE[1]) / 2.0, SEA_TOP + 0.3, z, w=COVE[1] - COVE[0] - 4.0,
                  yaw=0.0 if z > 0 else math.pi)
        b.rig("sirenreef_gannets", sgn * 100.0, 30.0, 80.0, n=3, r=30.0, seed=sgn * 23.0)
    b.rig("sirenreef_gannets", 0.0, 36.0, -104.0, n=4, r=40.0, seed=29.0)
    b.rig("sirenreef_gannets", 0.0, 32.0, 112.0, n=3, r=26.0, seed=31.0)
    b.rig("sirenreef_spray", 0.0, SEA_TOP, -111.0, w=12.0, h=9.0, every=6.0, seed=37.0, yaw=math.pi)
    b.rig("sirenreef_spray", 0.0, SEA_TOP, 114.5, w=12.0, h=9.0, every=5.0, seed=41.0, yaw=0.0)
    b.rig("sirenreef_puffins", -4.0, 9.6, 106.0, n=3, r=2.0, seed=43.0)
    # the lighthouse: its beam, the keeper's cat on the gallery
    b.rig("sirenreef_beam", LIGHT[0], GALLERY_Y + 1.6, LIGHT[1], len=180.0)
    b.rig("sirenreef_cat", 7.6, GALLERY_Y, -82.6, yaw=0.0)
    # the wreck: torn sails on her masts, her figurehead's eyes
    b.rig("sirenreef_sails", 0.0, FORE_Y + 13.0 * 0.62 - 0.3, -48.3, w=9.0, h=6.0, n=6, seed=1.0)
    b.rig("sirenreef_sails", 0.0, MAIN_Y + 24.0 * 0.62 - 0.3, 27.7, w=13.0, h=8.0, n=8, seed=2.0)
    b.rig("sirenreef_sails", 0.0, POOP_Y + 11.0 * 0.62 - 0.3, 53.7, w=8.0, h=5.0, n=5, seed=3.0)
    b.rig("sirenreef_eyes", 0.0, 14.9, -61.3)
    # the chapel's bell, the sailor on the Pulpit
    b.rig("sirenreef_bell", 0.0, CHAPEL_Y + 10.6, CHAPEL[3] - 1.2)
    b.rig("sirenreef_sailor", 3.6, 9.6, 109.0, yaw=math.pi, mast_p=(3.6, 9.6, 110.0))
    # the storm going away, the rainbow behind it, the gulls, the last of the rain
    b.rig("sirenreef_storm", -320.0, 4.0, -380.0, w=420.0, yaw=0.7, seed=5.0)
    b.rig("sirenreef_storm", 360.0, 0.0, 360.0, w=320.0, yaw=-2.3, seed=9.0)
    b.rig("sirenreef_rainbow", 300.0, -8.0, 120.0, r=150.0, yaw=math.pi / 2.0 + 0.3)
    b.rig("rr_gulls", 0.0, 40.0, 0.0, r=60.0, n=4, seed=6)
    b.rig("rr_surf", 0.0, SEA_TOP + 0.3, HEAD[2] - 1.0, w=80.0, yaw=math.pi)
    b.rig("rr_weather", 0.0, 0.0, 0.0, weather="rain", wind=[0.5, 0.2])


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, 0.0, "the Pearl Throne"), (0.0, -90.0, "the lighthouse")):
        b.landmark(x, z, name)
    b.camera(0.0, 46.0, 118.0, 0.0, 6.0, -10.0)
    b.camera(-100.0, 30.0, 64.0, -10.0, 6.0, -10.0)
    b.camera(40.0, 24.0, -40.0, 0.0, 8.0, 0.0)
    b.camera(64.0, 12.0, -48.0, 64.0, 4.0, -80.0)
    b.extra.update({"twist": "sirens", "water": SEA_TOP, "sirens_every": [40.0, 56.0], "sirens_for": 30.0,
                    "warn": 6.0, "accent": "#ff8ad8", "twist_line": "the sirens are singing"})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x51E)
    isle = Isle(b, rng)
    _land(isle)
    _edges(isle)
    keep = [(-14.0, 14.0, -62.0, 62.0), LAGOON, BOTHY, TEETH, (PIPES[0], PIPES[1], PIPES[2] - 2.4, PIPES[3]),
            (44.0, 50.0, -64.0, -57.0), (44.0, 50.0, 57.0, 64.0), (KEYHOLE[0] - 3.0, KEYHOLE[1] + 3.0, -57.0, -50.0),
            (100.0, SHORE_X, -26.0, 26.0), CHAPEL_BASE, (-5.0, 5.0, 84.0, 88.0), LIGHT_PLINTH]
    keep += [(r[0] - 2.0, r[1] + 2.0, r[2] - 2.0, r[3] + 2.0) for r in POOLS]
    keep += [(x - 4.0, x + 4.0, z - 4.0, z + 4.0) for x, z in ((30.0, -32.0), (30.0, 32.0), (98.0, -88.0),
                                                               (98.0, 88.0), (70.0, -40.0), (70.0, 40.0),
                                                               (94.0, 0.0), (0.0, -68.0))]
    keep += [(14.0, 52.0, -34.5, -29.5), (14.0, 52.0, 29.5, 34.5), (49.5, 54.5, -34.5, -23.5),
             (49.5, 54.5, 23.5, 34.5), (52.0, 92.5, -28.5, -23.5), (52.0, 92.5, 23.5, 28.5),
             (14.0, 52.0, -2.5, 2.5), (16.0, 40.0, -46.0, -42.0), LANE]
    full = keep + [mirror(r) for r in keep]
    cols = _fields(isle, full)
    _coves(isle)
    _wreck(isle)
    _throne(isle)
    _lighthouse(isle)
    _chapel(isle)
    _walk(isle, -1.0)
    _walk(isle, 1.0)
    _treasure(isle)
    _hummocks(isle, full, cols)
    _life(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
