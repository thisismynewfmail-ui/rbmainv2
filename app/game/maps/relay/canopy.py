"""Kapok Canopy -- a rainforest at dawn, on its floor and up in its trees.

A river runs north to south down the middle from a waterfall at the north
edge, splitting round an island where the kapok stands: the research
station is built round its trunk -- the deck at eighteen with the team's
muster halls on its wings, red's west and blue's east, the crown deck at
thirty-six above, stairs round the trunk between them.  Each half has two
storeys: the forest floor, all buttress roots, ferns, fallen logs and
hummocks, and the canopy, where plank walkways eight wide run on rope
rails between platforms built round the giant trees.  The flag is in a
treehouse lodge at the end of each half, up at twenty-four in a giant
whose trunk is hollow: in by the walkways, up the stair round the tree,
or up through the trunk from the cave -- the cave that runs from behind
the waterfall, under the cliff, and down to both flag trees' roots.

Layout (red to the west; mirrored about x = 0)::

    z +206 .... the cliff, the waterfall at its middle, the cave behind it ...
    z  +70    B ======== D (the hide: outpost) ===========+
    z    0  station == A ============== G ================ LODGE (flag, at 24)
    z  -32               M (an emergent: a perch at 38)    |
    z  -70    C ======== E ===============================+
    z  -92  the stilt hut (outpost) by the river
    z -220 .... the river runs on out under the south wall ................

Lanes: the walkways (the middle one straight to the lodge's door), the
forest floor under them, the river (wade it, or cross by the island, the
bridge or the stepping stones) and the cave.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import Half, carve, halves, rect, room_walls, slab

HALF = (300.0, 220.0)
SKY = {"top": "#56709e", "horizon": "#f4c48a", "sun": [0.62, 0.32, -0.35],
       "clouds": 0.4, "tint": "#fff0d8"}
AMBIENT = "#a8b48c"
GROUND = "#3a5a2a"
FOG = 640.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
LEAF = "#2f8a4a"
LEAF_DARK = "#1f6a3a"
LEAF_LIGHT = "#4aa85a"
MOSS = "#5f7f3a"
FLOOR = "#3e5a2a"
BARK = "#6a5a3a"
BARK_DARK = "#4a3e2a"
BARK_MOSSY = "#5a6a3a"
PLANK = "#a07a4a"
PLANK_DARK = "#7a5a36"
ROPE = "#c8b48a"
THATCH = "#b8984a"
ROCK = "#7a786c"
ROCK_DARK = "#56564c"
BED = "#4a4630"
WATER = "#4a7a5a"
ORCHID = "#d86ac8"
CAMO = "#4a6a30"

# ------------------------------------------------------------------ layout
RIVER = 20.0                  # the river's half-width
ARM = (12.0, 30.0)            # the arms round the island
ISLE_Z = 44.0
RIVER_D = 5.0
WATER_Y = -1.2
POOL = (28.0, 168.0, 206.0)   # the plunge pool: half-width, z0, z1
CLIFF_Z = 206.0
T_FLOOR = -15.0
CAVE_Z = (208.0, 216.0)       # the cave, under the cliff
CAVE_X = (250.0, 258.0)       # its leg south to the flag tree
PIT_Z = (12.0, 40.0)          # where it climbs to the tree's door
MID_Y = 18.0
CROWN_Y = 36.0
DECK = (48.0, 24.0)
ROOM_X = (20.0, 48.0)
ROOM_Z = 20.0
ROOM_H = 10.0
CROWN = 22.0
TRUNK = 10.0
WALK_Y = 18.0
LODGE_Y = 24.0
LODGE = (236.0, 284.0, -20.0, 20.0)
LROOM = (244.0, 276.0, -12.0, 12.0)
FTRUNK = (244.0, 268.0, -12.0, 12.0)
WELL = (250.0, 262.0, 4.0, 10.0)      # the hole in the lodge floor the trunk's stair comes up
FLAG = (266.0, -4.0)
HIDE = (164.0, 188.0, 58.0, 82.0)
HUT = (24.0, 44.0, -100.0, -84.0)
HUT_Y = 6.0
WALL_LOW = 4.0
WALL_GLASS = 40.0


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, z0, z1, c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat board whose face looks along ``facing``; ``x, z`` is the plane
    of its back."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def rod(b, a, c, w, colour, **kw):
    """A bar from point ``a`` to point ``c`` (turned, so decoration)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, phi, 0.0], **kw)


def _placed(b, r):
    """A rectangle of the area's own given to a rig in the world's
    coordinates (the relay's rig() only moves points under q and *_p)."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


def rope_run(b, along, lo, hi, a0, a1, y):
    """One straight run of rope rail: two ropes and the posts that carry
    them, solid (the gaps are too small for anyone to slip through)."""
    if hi - lo < 0.6:
        return
    for y0, y1 in ((y + 0.45, y + 0.65), (y + 1.1, y + 1.3)):
        if along == "x":
            box(b, lo, hi, y0, y1, a0, a1, ROPE)
        else:
            box(b, a0, a1, y0, y1, lo, hi, ROPE)
    n = max(1, int(round((hi - lo) / 10.0)))
    for k in range(n + 1):
        p = min(max(lo + (hi - lo) * k / n, lo + 0.5), hi - 0.5)
        if along == "x":
            box(b, p - 0.2, p + 0.2, y, y + 1.5, a0 - 0.06, a1 + 0.06, BARK_DARK)
        else:
            box(b, a0 - 0.06, a1 + 0.06, y, y + 1.5, p - 0.2, p + 0.2, BARK_DARK)


def _spans(lo, hi, gaps):
    out, cur = [], lo
    for a, c in sorted(gaps):
        a, c = max(lo, min(hi, a)), max(lo, min(hi, c))
        if a - cur > 1e-6:
            out.append((cur, a))
        cur = max(cur, c)
    if hi - cur > 1e-6:
        out.append((cur, hi))
    return out


def rails(b, area, y, gaps=None, sides=("x-", "x+", "z-", "z+"), t=0.3):
    """Rope rails round a deck, laid out the way room_walls lays a room's
    walls (the x sides full depth, the z sides between them); ``gaps``
    leaves openings ((start, end) along a side, in the world's numbers)."""
    x0, x1, z0, z1 = area
    gaps = gaps or {}
    if "x-" in sides:
        for lo, hi in _spans(z0, z1, gaps.get("x-", ())):
            rope_run(b, "z", lo, hi, x0, x0 + t, y)
    if "x+" in sides:
        for lo, hi in _spans(z0, z1, gaps.get("x+", ())):
            rope_run(b, "z", lo, hi, x1 - t, x1, y)
    if "z-" in sides:
        for lo, hi in _spans(x0 + t, x1 - t, gaps.get("z-", ())):
            rope_run(b, "x", lo, hi, z0, z0 + t, y)
    if "z+" in sides:
        for lo, hi in _spans(x0 + t, x1 - t, gaps.get("z+", ())):
            rope_run(b, "x", lo, hi, z1 - t, z1, y)


def deck(b, area, y, holes=(), thick=0.8, colour=PLANK):
    for piece in carve(area, list(holes)):
        slab(b, piece, y, thick, colour, studs=True)


def open_stair(b, axis, near, far, lo, hi, y_near, y_far, colour=PLANK_DARK):
    """Stairs of loose treads (nothing under them), two stringers along
    their sides: the stairs up into the trees."""
    drop = abs(y_far - y_near)
    steps = max(1, int(math.ceil(drop / 2.0 - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(steps):
        a, c = near + run * i, near + run * (i + 1)
        top = y_near + dy * (i + 1)
        a, c = min(a, c), max(a, c)
        if axis == "x":
            box(b, a, c, top - 0.8, top, lo, hi, colour, studs=True)
        else:
            box(b, lo, hi, top - 0.8, top, a, c, colour, studs=True)
    low, high = (near, far) if y_far > y_near else (far, near)
    ylo, yhi = min(y_near, y_far), max(y_near, y_far)
    for side in (lo - 0.3, hi + 0.3):
        if axis == "x":
            rod(b, [low, ylo - 0.4, side], [high, yhi - 0.4, side], 0.5, BARK_DARK)
        else:
            rod(b, [side, ylo - 0.4, low], [side, yhi - 0.4, high], 0.5, BARK_DARK)


def giant(b, x, z, top, d, crown_y, crown_r, seed, fins=True, colour=BARK):
    """A rainforest giant: a trunk, buttress roots, a crown of leaf
    clusters on branches."""
    b.cyl([x, top / 2.0, z], [d, top, d], colour)
    b.cyl([x, 1.6, z], [d * 1.08, 3.2, d * 1.08], BARK_MOSSY)
    if fins:
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for k, (r0, r1, hgt) in enumerate(((0.45, 0.85, d * 0.9), (0.85, 1.25, d * 0.45))):
                if sx:
                    lo, hi = sorted((x + sx * d * r0, x + sx * d * r1))
                    box(b, lo, hi, 0.0, hgt, z - 0.5, z + 0.5, BARK_DARK)
                else:
                    lo, hi = sorted((z + sz * d * r0, z + sz * d * r1))
                    box(b, x - 0.5, x + 0.5, 0.0, hgt, lo, hi, BARK_DARK)
    rng = random.Random(seed)
    leaves = (LEAF, LEAF_DARK, LEAF_LIGHT)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0 + rng.uniform(-0.3, 0.3)
        r = crown_r * rng.uniform(0.45, 0.8)
        cx, cz = x + math.cos(a) * r, z + math.sin(a) * r
        cy = crown_y + rng.uniform(-3.0, 4.0)
        rod(b, [x, crown_y - 10.0, z], [cx, cy - 2.0, cz], d * 0.3, colour)
        s = crown_r * rng.uniform(0.8, 1.1)
        b.sphere([cx, cy, cz], [s, s * 0.55, s], leaves[k % 3], collide=False)
    b.sphere([x, crown_y + 5.0, z], [crown_r * 1.3, crown_r * 0.6, crown_r * 1.3], LEAF, collide=False)


def crown(b, x, z, base, top, r, seed):
    """The top of a tree standing out of a roof: a stub of trunk from the
    roof's ridge up into a crown of leaf clusters (all out of reach)."""
    b.cyl([x, (base + top) / 2.0, z], [4.0, top - base, 4.0], BARK)
    rng = random.Random(seed)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0 + rng.uniform(-0.3, 0.3)
        d = r * rng.uniform(0.4, 0.7)
        cx, cz = x + math.cos(a) * d, z + math.sin(a) * d
        rod(b, [x, top - 6.0, z], [cx, top + 1.0, cz], 1.2, BARK)
        s = r * rng.uniform(0.75, 1.0)
        b.sphere([cx, top + 3.0, cz], [s, s * 0.5, s], (LEAF, LEAF_DARK, LEAF_LIGHT)[k % 3], collide=False)
    b.sphere([x, top + 6.0, z], [r * 1.2, r * 0.55, r * 1.2], LEAF, collide=False)


def fern(b, x, z, y, s, seed):
    """A fern: fronds fanned round a crown, flat on the floor."""
    rng = random.Random(seed)
    for k in range(4):
        a = k * math.pi / 2.0 + rng.uniform(-0.3, 0.3)
        tip = [x + math.sin(a) * 2.6 * s, y + 1.2 * s, z + math.cos(a) * 2.6 * s]
        b.add("leaf", [(x + tip[0]) / 2.0, y + 0.9 * s, (z + tip[2]) / 2.0], [1.2 * s, 3.0 * s, 0.2],
              (LEAF, LEAF_LIGHT, "#3a9a3a")[k % 3], collide=False, r=[1.1, a, 0.0])


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the kapok research station", 60.0)
    b.intro = ["Kapok Canopy -- a rainforest at dawn, on its floor and up in its trees.",
               "Muster in the research station round the kapok; the flags are in the treehouse "
               "lodges at the ends, up at twenty-four in giants with hollow trunks.",
               "Behind the waterfall a cave runs under the cliff to both flag trees, and up "
               "inside their trunks."]
    b.extra.update({"accent": "#7ae05a", "weather": "mist"})
    holes = [rect(-RIVER, RIVER, ISLE_Z, POOL[1]), rect(-POOL[0], POOL[0], POOL[1], POOL[2]),
             rect(-RIVER, RIVER, -HALF[1], -ISLE_Z)]
    for h in halves(b):
        holes += [h.r(ARM[0], ARM[1], -ISLE_Z, ISLE_Z), h.r(CAVE_X[0], CAVE_X[1], PIT_Z[0], PIT_Z[1] - 2.0)]
    kit.ground(b, FLOOR, soil="#3a3020", holes=holes, material="grass")
    _river(b)
    _falls(b)
    _cave(b)
    _kapok(b)
    for h in halves(b):
        _muster(b, h)
        _cave_leg(b, h)
        _canopy(b, h)
        _lodge(b, h)
        _hide(b, h)
        _hut(b, h)
        _floor(b, h)
        _understory(b, h)
        _subcanopy(b, h)
        _head(b, h)
    _banks(b)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# =================================================================== river
def _river(b: kit.RelayArea) -> None:
    """The river down the middle: its bed, its water, the arms round the
    island, steps out of it, the bridge and the stepping stones."""
    d = RIVER_D
    for r in (rect(-RIVER, RIVER, ISLE_Z, POOL[1]), rect(-RIVER, RIVER, -HALF[1], -ISLE_Z)):
        kit.channel(b, r, d, BED)
        kit.water_sheet(b, r, WATER_Y, WATER, alpha=0.62)
    for h in halves(b):
        r = h.r(ARM[0], ARM[1], -ISLE_Z, ISLE_Z)
        kit.channel(b, r, d, BED)
        kit.water_sheet(b, r, WATER_Y, WATER, alpha=0.62)
        # rock steps up out of the water, on both banks
        for z0, z1 in ((84.0, 92.0), (146.0, 154.0), (-92.0, -84.0), (-154.0, -146.0)):
            h.flight_x(RIVER, RIVER - 6.0, z0, z1, 0.0, -3.0, ROCK, fill=-d)
        for z0, z1 in ((36.0, 42.0), (-42.0, -36.0)):
            h.flight_x(ARM[1], ARM[1] - 6.0, z0, z1, 0.0, -3.0, ROCK, fill=-d)
            h.flight_x(ARM[0], ARM[0] + 6.0, z0, z1, 0.0, -3.0, ROCK, fill=-d)
        # the bridges over the arms to the island
        h.slab(ARM[0], ARM[1], -30.0, -24.0, 0.8, 0.8, PLANK, studs=True)
        h.slab(ARM[0], ARM[1], 24.0, 30.0, 0.8, 0.8, PLANK, studs=True)
    # the plank bridge over the river to the north, stepping stones to the south
    box(b, -RIVER - 2.0, RIVER + 2.0, 0.0, 0.8, 120.0, 128.0, PLANK, studs=True)
    for sx in (-1, 1):
        for zz in (119.6, 128.0):
            box(b, *sorted((sx * (RIVER + 2.0), sx * (RIVER + 1.6))), 0.8, 2.2, zz, zz + 0.4, ROPE)
        lo, hi = sorted((sx * 0.0, sx * (RIVER + 1.6)))
        for zz in (119.6, 128.0):
            box(b, lo, hi, 2.0, 2.2, zz, zz + 0.4, ROPE)
    for x in (2.5, 7.5, 12.5, 17.5):
        for sx in (-1, 1):
            b.cyl([sx * x, -2.75, -120.0], [4.0, 4.5, 4.0], ROCK, studs=True)


# =================================================================== falls
def _falls(b: kit.RelayArea) -> None:
    """The cliff along the north edge -- tiers of rock, moss and ferns on
    its ledges, vines down its face -- the waterfall pouring off its lip
    into the plunge pool, boulders round the pool."""
    hx, m = HALF[0], b.margin
    z0, z1 = CLIFF_Z, HALF[1] + m
    rng = random.Random(0xCA1)
    segs = []
    x = 12.0
    while x < hx + m - 1e-6:
        w = min(rng.uniform(16.0, 28.0), hx + m - x)
        top = 52.0 if x < 13.0 else rng.uniform(36.0, 50.0)
        segs.append((x, x + w, top, rng.uniform(4.0, 10.0), rng.random()))
        x += w
    rocks = (ROCK, ROCK_DARK, "#6a6a5e", "#5f6a52")
    for h in halves(b):
        for k, (xa, xb, top, step, r) in enumerate(segs):
            hbox(h, xa, xb, 0.0, top, z0, z1, rocks[k % 4], studs=True)
            hbox(h, xa + 1.5, xb - 1.5, top, top + step, z0 + 5.0, z1, rocks[(k + 1) % 4], studs=True)
            if r > 0.5:
                hbox(h, xa + 4.0, xb - 3.0, top + step, top + step + 5.0, z0 + 11.0, z1, rocks[(k + 2) % 4],
                     studs=True)
            for j in range(2):
                h.sphere(xa + (j + 0.5) * (xb - xa) / 2.0, top + 1.6, z0 + 2.6, (xb - xa) * 0.45, 4.0, 5.2,
                         (LEAF_DARK, LEAF, "#3a7a3a")[(k + j) % 3], collide=False)
            h.sphere(xa + (xb - xa) * 0.5, top + step + 1.4, z0 + 7.4, (xb - xa) * 0.6, 3.4, 5.0, LEAF_DARK,
                     collide=False)
            for j in range(2):
                vx = xa + (xb - xa) * (0.25 + 0.5 * j) + r * 2.0
                rod(b, [h.x(vx), top, z0 + 0.2], [h.x(vx + 0.8), top - 14.0 - r * 12.0, z0 - 0.3], 0.35,
                    (LEAF_DARK, "#3a6a2a")[j])
            if k % 2 == 0:
                h.sphere(xa + (xb - xa) * 0.4, top * 0.45, z0, 6.0, 5.0, 1.2, "#4f6f32", collide=False)
        # boulders round the pool's sides, and its step out
        for x, z, s in ((27.0, 174.0, 1.0), (28.5, 196.0, 1.2), (26.0, 202.0, 0.8), (22.0, 166.0, 0.9)):
            h.sphere(x, 0.2, z, 8.0 * s, 6.0 * s, 7.0 * s, (ROCK, "#5f6a52")[int(s * 10) % 2], studs=True)
        h.flight_x(POOL[0], POOL[0] - 6.0, 180.0, 188.0, 0.0, -3.0, ROCK, fill=-RIVER_D)
    # the lip the water comes over, and the rock behind the falls
    box(b, -12.0, 12.0, 0.0, 34.0, z0 + 4.0, z1, ROCK_DARK, studs=True)
    box(b, -12.0, 12.0, 34.0, 35.2, z0, z0 + 4.0, ROCK, studs=True)
    box(b, -12.0, 12.0, 8.0, 34.0, z0, z0 + 4.0, ROCK_DARK)
    # the pool: its bed (the cave's stair comes down through it) and water
    px, pz0, pz1 = POOL
    stair = rect(-6.0, 6.0, 192.0, pz1)
    for piece in carve(rect(-px, px, pz0, pz1), [stair]):
        slab(b, piece, -RIVER_D, 3.0, BED, studs=True)
    kit.water_sheet(b, rect(-px, px, pz0, pz1), WATER_Y, "#5a9a7a", alpha=0.6)


# ==================================================================== cave
def _cave(b: kit.RelayArea) -> None:
    """Behind the falls: the stair down from the pool's bed into the cave,
    and the cave's mouth under the cliff where it parts west and east."""
    kit.flight(b, "z", 192.0, CAVE_Z[0], -6.0, 6.0, -RIVER_D, T_FLOOR, ROCK_DARK, fill=T_FLOOR - 1.0)
    box(b, -6.0, 6.0, T_FLOOR - 1.0, T_FLOOR, CAVE_Z[0], CAVE_Z[1], "#3a3a30", studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * 6.0, sx * 7.0))
        box(b, lo, hi, T_FLOOR - 1.0, -RIVER_D - 3.0, 192.0, CLIFF_Z, ROCK_DARK)
        box(b, lo, hi, T_FLOOR - 1.0, -6.0, CLIFF_Z, CAVE_Z[0] - 1.0, ROCK_DARK)


def _cave_leg(b, h: Half) -> None:
    """The cave's run under the cliff to above the flag tree, its leg south
    under the forest, the stair up out of a pit at the tree's foot; glowing
    fungus, roots through the roof."""
    z0, z1 = CAVE_Z
    x0, x1 = CAVE_X
    f = T_FLOOR
    h.slab(6.0, x1, z0, z1, f, 1.0, "#3a3a30", studs=True)
    hbox(h, 0.0, x1, f - 1.0, -6.0, z1, z1 + 1.0, ROCK_DARK)
    hbox(h, 6.0, x0, f - 1.0, -6.0, z0 - 1.0, z0, ROCK_DARK)
    h.slab(x0, x1, PIT_Z[1], z0, f, 1.0, "#3a3a30", studs=True)
    hbox(h, x0 - 1.0, x0, f - 1.0, -6.0, PIT_Z[0], z0 - 1.0, ROCK_DARK)
    hbox(h, x1, x1 + 1.0, f - 1.0, -6.0, PIT_Z[0], z1 + 1.0, ROCK_DARK)
    h.flight_z(PIT_Z[1], PIT_Z[0], x0, x1, f, 0.0, ROCK_DARK, fill=f - 1.0)
    # the pit's rails (left open by the tree, where the stair comes out)
    for xa, xb in ((x0 - 1.0, x0), (x1, x1 + 1.0)):
        hbox(h, xa, xb, 0.0, 1.6, 20.0, PIT_Z[1] - 2.0, BARK_DARK)
    hbox(h, x0 - 1.0, x1 + 1.0, 0.0, 1.6, PIT_Z[1] - 2.0, PIT_Z[1] - 1.0, BARK_DARK)
    # fungus glowing on the walls, roots hanging, a strip of light
    for k, x in enumerate(range(20, int(x0), 26)):
        zz = z1 if k % 2 else z0
        box_z = (zz - 0.12, zz) if k % 2 else (zz, zz + 0.12)
        hbox(h, float(x), x + 1.4, f + 2.0, f + 2.6, *box_z, "#7af0c8", collide=False, material="neon")
        hbox(h, float(x) + 2.0, x + 2.8, f + 3.4, f + 3.9, *box_z, "#c87af0", collide=False, material="neon")
    for k, z in enumerate(range(int(PIT_Z[1]) + 10, int(z0), 24)):
        xx = (x0, x0 + 0.12) if k % 2 else (x1 - 0.12, x1)
        hbox(h, *xx, f + 2.0, f + 2.6, float(z), z + 1.4, "#7af0c8", collide=False, material="neon")
    for x in range(30, int(x0), 30):
        hbox(h, float(x), x + 0.3, -9.0, -6.0, (z0 + z1) / 2.0 - 0.15, (z0 + z1) / 2.0 + 0.15, BARK_DARK,
             collide=False)
    kit.strip_light(b, h.x((6.0 + x0) / 2.0), (z0 + z1) / 2.0, -6.0, x0 - 20.0, "x", "#2f6a52")
    kit.strip_light(b, h.x((x0 + x1) / 2.0), (PIT_Z[1] + z0) / 2.0, -6.0, z0 - PIT_Z[1] - 20.0, "z", "#2f6a52")
    for k, x in enumerate(range(40, int(x0) - 10, 34)):
        for j in range(3):
            d = 0.9 - j * 0.15
            zz = (z1 - d / 2.0) if k % 2 else (z0 + d / 2.0)
            h.sphere(x + j * 0.9, f + 0.25, zz, d, 0.5, d, ("#7af0c8", "#c87af0", "#f0e07a")[j], collide=False,
                     material="neon")


# =================================================================== kapok
def _kapok(b: kit.RelayArea) -> None:
    """The kapok and the research station built round it: the deck at
    eighteen, the crown deck at thirty-six, stairs up from the island's
    ends and the banks and round the trunk; the tree's crown far above."""
    t = TRUNK
    b.cyl([0.0, 46.0, 0.0], [2 * t, 92.0, 2 * t], BARK)
    b.cyl([0.0, 3.0, 0.0], [2 * t + 1.2, 6.0, 2 * t + 1.2], BARK_MOSSY)
    for sz in (-1, 1):
        for r0, r1, hgt in ((t, 18.0, 9.0), (18.0, 24.0, 5.0), (24.0, 30.0, 2.0)):
            box(b, -0.8, 0.8, 0.0, hgt, *sorted((sz * r0, sz * r1)), BARK_DARK)
    for sx in (-1, 1):
        for sz in (-1, 1):
            rod(b, [sx * 6.0, 7.0, sz * 6.0], [sx * 12.0, 0.0, sz * 12.0], 1.6, BARK_DARK)
    # the deck at eighteen
    dx, dz = DECK
    trunk_hole = rect(-t, t, -t, t)
    deck(b, rect(-dx, dx, -dz, dz), MID_Y, [trunk_hole], thick=1.0)
    gaps_z = [(-10.0, -2.0), (2.0, 10.0), (-42.0, -34.0), (34.0, 42.0)]
    rails(b, rect(-dx, dx, -dz, dz), MID_Y, gaps={"z-": gaps_z, "z+": gaps_z,
                                                  "x-": [(-ROOM_Z, ROOM_Z)], "x+": [(-ROOM_Z, ROOM_Z)]})
    for x in (14.0, 30.0, 46.0):
        for sx in (-1, 1):
            for sz in (-1, 1):
                y0 = -RIVER_D if x < ARM[1] else 0.0
                box(b, *sorted((sx * (x - 0.6), sx * (x + 0.6))), y0, MID_Y - 1.0,
                    *sorted((sz * (dz - 2.6), sz * (dz - 1.4))), BARK_DARK)
    # the crown deck, the stairwells through it, its rails
    c = CROWN
    wells = [rect(13.0, 19.0, -20.0, 2.0), rect(-19.0, -13.0, -20.0, 2.0)]
    deck(b, rect(-c, c, -c, c), CROWN_Y, [trunk_hole] + wells, thick=1.0)
    rails(b, rect(-c, c, -c, c), CROWN_Y)
    for sx in (-1, 1):
        rope_run(b, "z", -20.0, 2.0, *sorted((sx * 12.7, sx * 13.0)), CROWN_Y)
        rope_run(b, "z", -20.0, 2.0, *sorted((sx * 19.0, sx * 19.3)), CROWN_Y)
        rope_run(b, "x", *sorted((sx * 13.0, sx * 19.0)), -20.3, -20.0, CROWN_Y)
        for sz in (-1, 1):
            box(b, *sorted((sx * 20.4, sx * 21.6)), MID_Y, CROWN_Y - 1.0, *sorted((sz * 20.4, sz * 21.6)),
                BARK_DARK)
    # stairs: from the island's ends and from the banks up to the deck, and
    # round the trunk up to the crown deck
    for sx in (-1, 1):
        lo, hi = sorted((sx * 2.0, sx * 10.0))
        for sz in (-1, 1):
            kit.flight(b, "z", sz * ISLE_Z, sz * dz, lo, hi, 0.0, MID_Y, PLANK_DARK, fill=0.0)
        lo, hi = sorted((sx * 34.0, sx * 42.0))
        for sz in (-1, 1):
            open_stair(b, "z", sz * (dz + 22.0), sz * dz, lo, hi, 0.0, MID_Y)
        lo, hi = sorted((sx * 13.0, sx * 19.0))
        open_stair(b, "z", -20.0, 2.0, lo, hi, MID_Y, CROWN_Y)
    # the crown: boughs out from the trunk, clouds of leaves
    rng = random.Random(0x4A0)
    for k in range(10):
        a = k * 2.0 * math.pi / 10.0 + 0.2
        r = rng.uniform(34.0, 52.0)
        tip = [math.cos(a) * r, rng.uniform(60.0, 72.0), math.sin(a) * r]
        rod(b, [math.cos(a) * 6.0, 52.0 + (k % 3) * 6.0, math.sin(a) * 6.0], tip, 3.0, BARK)
        s = rng.uniform(30.0, 40.0)
        b.sphere([tip[0], tip[1] + 6.0, tip[2]], [s, s * 0.4, s], (LEAF, LEAF_DARK, LEAF_LIGHT)[k % 3],
                 collide=False)
    b.sphere([0.0, 86.0, 0.0], [80.0, 22.0, 80.0], LEAF_DARK, collide=False)
    rod(b, [-6.0, 54.0, -6.0], [-34.0, 59.0, -30.0], 3.4, BARK)
    rod(b, [6.0, 54.0, 6.0], [34.0, 59.0, 30.0], 3.4, BARK)


def clad(b, h: Half, x0, x1, z0, z1, y, hgt, doors):
    """Plank cladding over a room's four outer faces (``doors``: facing ->
    (a, c, head) of the one door in that face), windows on the long sides."""
    for z, facing in ((z0, "z-"), (z1, "z+")):
        panel(b, h.x((x0 + x1) / 2.0), y + hgt / 2.0, z, x1 - x0, hgt, facing, PLANK, decal="canopy_window", d=0.06)
    for x, facing in ((x0, h.inward), (x1, h.outward)):
        a, c, head = doors.get(facing, (0.0, 0.0, 0.0))
        for za, zb in ((z0, a), (c, z1)) if c > a else ((z0, z1),):
            if zb - za > 0.1:
                panel(b, h.x(x), y + hgt / 2.0, (za + zb) / 2.0, zb - za, hgt, facing, PLANK, decal="canopy_planks",
                      d=0.06)
        if c > a:
            panel(b, h.x(x), y + (head + hgt) / 2.0, (a + c) / 2.0, c - a, hgt - head, facing, PLANK,
                  decal="canopy_planks", d=0.06)


def _muster(b, h: Half) -> None:
    """A team's muster hall on its wing of the station's deck: a lodge of
    planks under a thatch, the bench and the specimen jars, the door out
    onto its walkway."""
    x0, x1 = ROOM_X
    y = MID_Y
    room_walls(b, h.r(x0, x1, -ROOM_Z, ROOM_Z), 2.0, y, y + ROOM_H, PLANK,
               doors={h.outward: [(-4.0, 4.0, y + 8.0)], h.inward: [(6.0, 14.0, y + 8.0)]})
    hbox(h, x0 - 1.0, x1 + 1.0, y + ROOM_H, y + ROOM_H + 1.0, -ROOM_Z - 1.0, ROOM_Z + 1.0, PLANK_DARK)
    kit.gable(b, h.r(x0, x1, -ROOM_Z, ROOM_Z), y + ROOM_H + 1.0, THATCH, along="x", tiers=4, rise=1.0,
              overhang=1.0)
    for i, x in enumerate((26.0, 34.0, 42.0)):
        for zz in (-12.0, 12.0):
            b.muster(h.team, h.x(x), y, zz, h.yaw_out)
    h.sign(x1 - 2.36, y + 7.4, 12.0, 8.0, 2.6, "sign_%s" % h.team, "x+")
    clad(b, h, x0, x1, -ROOM_Z, ROOM_Z, y, ROOM_H, {h.outward: (-4.0, 4.0, 8.0), h.inward: (6.0, 14.0, 8.0)})
    hbox(h, x1 + 0.06, x1 + 4.0, y + 8.4, y + 9.0, -5.0, 5.0, THATCH, studs=True)
    hbox(h, 24.0, 44.0, y, y + 0.06, -3.0, 3.0, h.colour, collide=False)
    # the bench along the back of the room, jars and a lamp on it
    hbox(h, 24.0, 40.0, y, y + 2.6, -18.0, -16.0, PLANK_DARK, studs=True)
    for k in range(5):
        h.cyl(26.0 + k * 3.2, y + 3.4, -17.0, 1.2, 1.6, 1.2, ("#a8e8c8", "#e8d8a8", "#c8e8a8")[k % 3],
              collide=False, alpha=0.6, material="glass")
    for x in (28.0, 40.0):
        h.box(x, y + ROOM_H - 0.6, 0.0, 0.2, 1.2, 0.2, BARK_DARK, collide=False)
        h.sphere(x, y + ROOM_H - 1.8, 0.0, 1.4, 1.4, 1.4, "#ffd890", collide=False, material="neon")


# ================================================================== canopy
PLATFORMS = (
    # name, x0, x1, z0, z1, trunk (x, z, d) or None
    ("A", 76.0, 100.0, -12.0, 12.0, (88.0, 0.0, 10.0)),
    ("B", 76.0, 100.0, 58.0, 82.0, (88.0, 70.0, 10.0)),
    ("C", 76.0, 100.0, -82.0, -58.0, (88.0, -70.0, 10.0)),
    ("E", 164.0, 188.0, -82.0, -58.0, (176.0, -70.0, 10.0)),
    ("G", 184.0, 208.0, -12.0, 12.0, (196.0, 0.0, 10.0)),
)
WALKS = (
    (48.0, 76.0, -4.0, 4.0),
    (84.0, 92.0, 12.0, 58.0), (84.0, 92.0, -58.0, -12.0),
    (100.0, 164.0, 66.0, 74.0), (100.0, 164.0, -74.0, -66.0),
    (100.0, 184.0, -4.0, 4.0),
    (208.0, 220.0, -4.0, 4.0),
    (188.0, 252.0, 66.0, 74.0), (188.0, 252.0, -74.0, -66.0),
    (252.0, 260.0, 40.0, 74.0), (252.0, 260.0, -74.0, -40.0),
)
PERCH = (130.0, 142.0, -38.0, -26.0)
PERCH_Y = 38.0


def _walk(b, h: Half, x0, x1, z0, z1, y, gaps=(), ends=()):
    """A plank walkway with rope rails down its long sides (``gaps`` in
    them, as (side, a, c) in magnitudes along it); ``ends`` puts rails
    across the named ends ("lo", "hi") too."""
    slab(b, h.r(x0, x1, z0, z1), y, 0.6, PLANK, studs=True)
    along_x = (x1 - x0) >= (z1 - z0)
    t = 0.3
    if along_x:
        for side, za, zb in (("lo", z0, z0 + t), ("hi", z1 - t, z1)):
            for lo, hi in _spans(x0, x1, [(a, c) for s_, a, c in gaps if s_ == side]):
                rope_run(b, "x", *h.xs(lo, hi), za, zb, y)
        for end in ends:
            xa, xb = (x0, x0 + t) if end == "lo" else (x1 - t, x1)
            rope_run(b, "z", z0 + t, z1 - t, *h.xs(xa, xb), y)
    else:
        for side, xa, xb in (("lo", x0, x0 + t), ("hi", x1 - t, x1)):
            for lo, hi in _spans(z0, z1, [(a, c) for s_, a, c in gaps if s_ == side]):
                rope_run(b, "z", lo, hi, *h.xs(xa, xb), y)
        for end in ends:
            za, zb = (z0, z0 + t) if end == "lo" else (z1 - t, z1)
            rope_run(b, "x", *h.xs(x0 + t, x1 - t), za, zb, y)


def _canopy(b, h: Half) -> None:
    """The canopy: platforms round the giant trees and the walkways between
    them, stairs down to the floor; the emergent with its perch."""
    y = WALK_Y
    for name, x0, x1, z0, z1, trunk in PLATFORMS:
        tx, tz, d = trunk
        deck(b, h.r(x0, x1, z0, z1), y, [h.r(tx - d / 2.0, tx + d / 2.0, tz - d / 2.0, tz + d / 2.0)])
        giant(b, h.x(tx), tz, y + 24.0, d, y + 26.0, 26.0, int(tx * 7 + tz * 3))
    # each platform's rails, gapped where a walkway or a stair comes in
    hx = h.xs
    gaps = {
        "A": {h.inward: [(-4.0, 4.0)], h.outward: [(-4.0, 4.0)], "z+": [hx(84.0, 92.0), hx(94.0, 100.0)],
              "z-": [hx(84.0, 92.0)]},
        "B": {h.outward: [(66.0, 74.0)], "z-": [hx(84.0, 92.0)], "z+": [hx(76.0, 82.0)]},
        "C": {h.outward: [(-74.0, -66.0)], "z+": [hx(84.0, 92.0)], "z-": [hx(76.0, 82.0)]},
        "E": {h.inward: [(-74.0, -66.0)], h.outward: [(-74.0, -66.0)], "z-": [hx(182.0, 188.0)]},
        "G": {h.inward: [(-4.0, 4.0)], h.outward: [(-4.0, 4.0)], "z+": [hx(202.0, 208.0)]},
    }
    for name, x0, x1, z0, z1, trunk in PLATFORMS:
        rails(b, h.r(x0, x1, z0, z1), y, gaps=gaps[name])
    # the walkways
    _walk(b, h, 48.0, 76.0, -4.0, 4.0, y)
    _walk(b, h, 84.0, 92.0, 12.0, 58.0, y)
    _walk(b, h, 84.0, 92.0, -58.0, -12.0, y)
    _walk(b, h, 100.0, 164.0, 66.0, 74.0, y)
    _walk(b, h, 100.0, 164.0, -74.0, -66.0, y)
    _walk(b, h, 100.0, 184.0, -4.0, 4.0, y, gaps=[("lo", 132.0, 140.0)])
    _walk(b, h, 208.0, 220.0, -4.0, 4.0, y)
    for zs in (1, -1):
        _walk(b, h, 188.0, 252.0, *sorted((zs * 66.0, zs * 74.0)), y)
        za, zb = sorted((zs * 40.0, zs * 74.0))
        if zs > 0:
            _walk(b, h, 252.0, 260.0, za, zb, y, gaps=[("lo", 66.0, 74.0)], ends=("hi",))
        else:
            _walk(b, h, 252.0, 260.0, za, zb, y, gaps=[("lo", -74.0, -66.0)], ends=("lo",))
        open_stair(b, "z", zs * 40.0, zs * 20.0, *h.xs(252.0, 260.0), y, LODGE_Y)
    open_stair(b, "x", h.x(220.0), h.x(236.0), -4.0, 4.0, y, LODGE_Y)
    # stairs down from the platforms to the floor
    open_stair(b, "z", 34.0, 12.0, *h.xs(94.0, 100.0), 0.0, y)
    open_stair(b, "z", 104.0, 82.0, *h.xs(76.0, 82.0), 0.0, y)
    open_stair(b, "z", -104.0, -82.0, *h.xs(76.0, 82.0), 0.0, y)
    open_stair(b, "z", -104.0, -82.0, *h.xs(182.0, 188.0), 0.0, y)
    open_stair(b, "z", 34.0, 12.0, *h.xs(202.0, 208.0), 0.0, y)
    # the emergent beside the middle walkway: a stair up its side to a perch
    px0, px1, pz0, pz1 = PERCH
    deck(b, h.r(px0, px1, pz0, pz1), PERCH_Y, [h.r(133.0, 139.0, -35.0, -29.0)])
    rails(b, h.r(px0, px1, pz0, pz1), PERCH_Y, gaps={"z+": [hx(132.0, 140.0)]})
    open_stair(b, "z", -4.0, pz1, *h.xs(132.0, 140.0), y, PERCH_Y)
    giant(b, h.x(136.0), -32.0, PERCH_Y + 22.0, 6.0, PERCH_Y + 24.0, 18.0, 0x3E, fins=True, colour=BARK_MOSSY)
    # lanterns and hangers along the walkways
    # the hammock's posts on the south platform; the jaguar's bough is the kapok's
    for x in (80.0, 96.0):
        h.box(x, y + 2.5, -79.0, 0.6, 5.0, 0.6, BARK_DARK)


# ==================================================================== lodge
def _lodge(b, h: Half) -> None:
    """The flag's treehouse: the hollow giant, its stair up inside from the
    cave's door to the lodge's floor, the platform round the lodge, the
    stair round the outside, the lodge with the flag in it."""
    tx0, tx1, tz0, tz1 = FTRUNK
    ly = LODGE_Y
    # the hollow trunk: four walls of bark, a door at its foot on the cave's side
    room_walls(b, h.r(tx0, tx1, tz0, tz1), 2.0, 0.0, ly - 1.0, BARK,
               doors={"z+": [(*h.xs(CAVE_X[0], CAVE_X[1]), 8.0)]})
    for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if sz:
            for xa in (tx0 + 3.0, tx1 - 4.0):
                hbox(h, xa, xa + 1.0, 0.0, 8.0, *sorted((sz * tz1, sz * (tz1 + 6.0))), BARK_DARK)
        else:
            xa, xb = ((tx1, tx1 + 6.0) if sx > 0 else (tx0 - 6.0, tx0))
            for zz in (-6.0, 5.0):
                hbox(h, xa, xb, 0.0, 8.0, zz, zz + 1.0, BARK_DARK)
    # inside: up from the door to a landing, and on up through the floor
    h.flight_x(262.0, 250.0, -10.0, -4.0, 0.0, 12.0, BARK_DARK, fill=0.0)
    hbox(h, 246.0, 250.0, 0.0, 12.0, -10.0, 10.0, BARK_DARK, studs=True)
    h.flight_x(250.0, 262.0, 4.0, 10.0, 12.0, ly, BARK_DARK, fill=11.0)
    kit.strip_light(b, h.x(256.0), 0.0, ly - 1.0, 14.0, "x", "#ffd890")
    # the platform round the lodge, its rails
    x0, x1, z0, z1 = LODGE
    deck(b, h.r(x0, x1, z0, z1), ly, [h.r(*WELL)], thick=1.0)
    rails(b, h.r(x0, x1, z0, z1), ly,
          gaps={h.inward: [(-4.0, 4.0)], "z+": [h.xs(252.0, 260.0)],
                "z-": [h.xs(252.0, 260.0), h.xs(262.0, 268.0)]})
    for x in (x0 + 1.0, x1 - 1.0):
        for z in (z0 + 1.0, z1 - 1.0):
            h.box(x, (ly - 1.0) / 2.0, z, 1.4, ly - 1.0, 1.4, BARK_DARK)
    # the stair round the outside: up the far side, along the south
    open_stair(b, "z", 12.0, -20.0, *h.xs(286.0, 292.0), 0.0, 14.0)
    hbox(h, 286.0, 292.0, 13.2, 14.0, -26.0, -20.0, PLANK_DARK, studs=True)
    for x in (286.6, 291.4):
        h.box(x, 6.6, -23.0, 0.8, 13.2, 0.8, BARK_DARK)
    open_stair(b, "x", h.x(286.0), h.x(262.0), -26.0, -20.0, 14.0, ly)
    # the lodge: plank walls, a thatch, doors on all four sides; the flag
    rx0, rx1, rz0, rz1 = LROOM
    room_walls(b, h.r(rx0, rx1, rz0, rz1), 1.6, ly, ly + 11.0, PLANK,
               doors={h.inward: [(-5.0, 5.0, ly + 8.0)], h.outward: [(-5.0, 5.0, ly + 8.0)],
                      "z+": [(*h.xs(252.0, 260.0), ly + 8.0)], "z-": [(*h.xs(252.0, 260.0), ly + 8.0)]})
    hbox(h, rx0 - 1.0, rx1 + 1.0, ly + 11.0, ly + 12.0, rz0 - 1.0, rz1 + 1.0, PLANK_DARK)
    clad(b, h, rx0, rx1, rz0, rz1, ly, 11.0, {h.inward: (-5.0, 5.0, 8.0), h.outward: (-5.0, 5.0, 8.0)})
    kit.gable(b, h.r(rx0, rx1, rz0, rz1), ly + 12.0, THATCH, along="x", tiers=4, rise=1.2, overhang=1.5)
    for za, zb in ((WELL[2] - 0.4, WELL[2]),):
        hbox(h, WELL[0], WELL[1], ly, ly + 1.3, za, zb, ROPE)
    hbox(h, WELL[0] - 0.4, WELL[0], ly, ly + 1.3, WELL[2] - 0.4, WELL[3], ROPE)
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], ly, h.colour, h.neon, base=PLANK_DARK, wide=10.0, top_w=7.0)
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    for x, z in ((247.0, -9.0), (273.0, 9.0)):
        h.sphere(x, ly + 9.6, z, 1.4, 1.8, 1.4, "#ffd890", collide=False, material="neon")
        h.box(x, ly + 10.75, z, 0.2, 0.5, 0.2, BARK_DARK, collide=False)
    kit.banner_mast(b, h.x(x0 + 2.0), z0 + 2.0, ly, 22.0, h.team, h.inward)
    crown(b, h.x(256.0), 0.0, ly + 16.8, ly + 32.0, 30.0, 0xF1A6)


# ================================================================ outposts
def _hide(b, h: Half) -> None:
    """The hunting hide up in a giant on the north side: a room of thatch
    and netting on its platform -- an outpost; a stair down from it."""
    x0, x1, z0, z1 = HIDE
    y = WALK_Y
    deck(b, h.r(x0, x1, z0, z1), y)
    h.cyl((x0 + x1) / 2.0, (y - 0.8) / 2.0, (z0 + z1) / 2.0, 10.0, y - 0.8, 10.0, BARK)
    room_walls(b, h.r(x0, x1, z0, z1), 1.2, y, y + 7.0, CAMO,
               doors={h.inward: [(66.0, 74.0, y + 6.0)], h.outward: [(66.0, 74.0, y + 6.0)],
                      "z+": [(*h.xs(172.0, 180.0), y + 6.0)]})
    hbox(h, x0 - 1.0, x1 + 1.0, y + 7.0, y + 8.0, z0 - 1.0, z1 + 1.0, THATCH)
    kit.gable(b, h.r(x0, x1, z0, z1), y + 8.0, THATCH, along="z", tiers=3, rise=1.0, overhang=1.0)
    for x, z in ((171.0, 64.0), (181.0, 76.0)):
        b.outpost(h.team, h.x(x), y, z, h.yaw_in)
    open_stair(b, "z", 104.0, z1, *h.xs(172.0, 180.0), 0.0, y)
    crown(b, h.x(176.0), 70.0, y + 11.0, y + 24.0, 24.0, 0x41DE)
    hbox(h, x0 + 2.0, x0 + 6.0, y, y + 2.4, z1 - 4.0, z1 - 2.0, PLANK_DARK, studs=True)


def _hut(b, h: Half) -> None:
    """The stilt hut on the river bank: a floor up on poles, a thatch, a
    canoe drawn up beside it -- the other outpost."""
    x0, x1, z0, z1 = HUT
    y = HUT_Y
    deck(b, h.r(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0), y)
    for x in (x0 - 1.0, x1 + 1.0):
        for z in (z0 - 1.0, z1 + 1.0):
            h.box(x, (y - 0.8) / 2.0, z, 1.0, y - 0.8, 1.0, BARK_DARK)
    room_walls(b, h.r(x0, x1, z0, z1), 1.2, y, y + 7.0, PLANK,
               doors={h.outward: [(-96.0, -88.0, y + 6.0)], "z+": [(*h.xs(30.0, 36.0), y + 6.0)]})
    hbox(h, x0 - 1.0, x1 + 1.0, y + 7.0, y + 8.0, z0 - 1.0, z1 + 1.0, PLANK_DARK)
    kit.gable(b, h.r(x0, x1, z0, z1), y + 8.0, THATCH, along="x", tiers=3, rise=1.0, overhang=1.2)
    for x in (29.0, 39.0):
        b.outpost(h.team, h.x(x), y, -92.0, h.yaw_in)
    open_stair(b, "x", h.x(56.0), h.x(x1 + 2.0), -95.0, -89.0, 0.0, y)
    open_stair(b, "z", -74.0, z1 + 2.0, *h.xs(30.0, 36.0), 0.0, y)
    # the canoe drawn up on the bank, a net drying
    hbox(h, 48.0, 50.4, 0.0, 1.0, -112.0, -100.0, "#8a4a2a", studs=True)
    hbox(h, 48.4, 50.0, 1.0, 1.06, -111.0, -101.0, "#5a3a20", collide=False)


# ============================================================== understory
def bush(b, x, z, y, s, seed):
    rng = random.Random(seed)
    for k in range(3):
        dx, dz = rng.uniform(-1.6, 1.6) * s, rng.uniform(-1.6, 1.6) * s
        r = rng.uniform(2.2, 3.4) * s
        b.sphere([x + dx, y + r * 0.42, z + dz], [r, r * 0.85, r], (LEAF, LEAF_DARK, "#3a7a3a")[(seed + k) % 3],
                 collide=False)


def tree_fern(b, x, z, y, s, seed):
    hgt = 5.0 * s
    b.cyl([x, y + hgt / 2.0, z], [0.7 * s, hgt, 0.7 * s], BARK_DARK)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0 + seed
        b.add("leaf", [x + math.sin(a) * 1.6 * s, y + hgt + 0.2 * s, z + math.cos(a) * 1.6 * s],
              [1.4 * s, 3.6 * s, 0.2], (LEAF_LIGHT, LEAF, "#3a9a3a")[k % 3], collide=False, r=[1.25, a, 0.0])


def heliconia(b, x, z, y, s, seed):
    for k in range(4):
        a = k * math.pi / 2.0 + seed
        b.add("leaf", [x + math.sin(a) * 1.0 * s, y + 1.8 * s, z + math.cos(a) * 1.0 * s], [1.2 * s, 3.6 * s, 0.2],
              LEAF, collide=False, r=[0.5, a, 0.0])
    rod(b, [x, y, z], [x, y + 4.4 * s, z], 0.3 * s, "#4a7a2a")
    for k in range(3):
        b.add("flame", [x + (k - 1) * 0.35 * s, y + (2.4 + k * 0.7) * s, z], [0.7 * s, 1.1 * s, 0.3],
              ("#e83a2a", "#ffc83a", "#ff7a2a")[k], collide=False, r=[0.0, seed, 0.4 * (k - 1)])


def _understory(b, h: Half) -> None:
    """The understory: bushes, tree ferns, heliconias with their red and
    gold bracts, leaf litter lying in drifts."""
    keep = [(cx - rx - 3.0, cx + rx + 3.0, cz - rz - 3.0, cz + rz + 3.0) for cx, cz, rx, rz in MOUNDS]
    keep += [(x - d * 1.4, x + d * 1.4, z - d * 1.4, z + d * 1.4) for x, z, d, top in GIANTS]
    keep += [(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0) for x0, x1, z0, z1 in LOGS]
    keep += [(x - 7.0, x + 7.0, z - 7.0, z + 7.0) for name, x0, x1, z0, z1, (x, z, d) in PLATFORMS]
    keep += [(90.0, 104.0, 8.0, 38.0), (72.0, 86.0, 78.0, 108.0), (72.0, 86.0, -108.0, -78.0),
             (178.0, 192.0, -108.0, -78.0), (198.0, 212.0, 8.0, 38.0), (168.0, 184.0, 78.0, 108.0),
             (30.0, 46.0, -50.0, 50.0), (16.0, 60.0, -106.0, -70.0), (240.0, 300.0, -32.0, 44.0),
             (128.0, 144.0, -40.0, -24.0), (140.0, 160.0, 150.0, 170.0), (160.0, 192.0, 54.0, 86.0),
             (16.0, 34.0, 160.0, 210.0), (0.0, 26.0, -220.0, 220.0), (44.0, 56.0, -116.0, -98.0)]
    rng = random.Random(0x5B5)
    spots = []
    for k in range(420):
        if len(spots) >= 84:
            break
        x, z = rng.uniform(30.0, 294.0), rng.uniform(-214.0, 200.0)
        if any(r[0] < x < r[1] and r[2] < z < r[3] for r in keep):
            continue
        if any(math.hypot(x - a, z - c) < 9.0 for a, c in spots):
            continue
        spots.append((x, z))
        kind, s = rng.random(), rng.uniform(0.8, 1.3)
        if kind < 0.45:
            bush(b, h.x(x), z, 0.0, s, k)
        elif kind < 0.75:
            tree_fern(b, h.x(x), z, 0.0, s, k * 0.37)
        else:
            heliconia(b, h.x(x), z, 0.0, s, k * 0.53)
    for k in range(30):
        x, z = rng.uniform(40.0, 290.0), rng.uniform(-210.0, 200.0)
        b.sphere([h.x(x), 0.04, z], [rng.uniform(8.0, 14.0), 0.12, rng.uniform(6.0, 10.0)],
                 ("#5a4a2a", "#4a5a2a", "#6a5a32")[k % 3], collide=False)


def _subcanopy(b, h: Half) -> None:
    """Smaller trees filling the gaps under the giants: a trunk and two or
    three clouds of leaves, their heads well above the walkways' heads."""
    keep = [(cx - rx - 2.0, cx + rx + 2.0, cz - rz - 2.0, cz + rz + 2.0) for cx, cz, rx, rz in MOUNDS]
    keep += [(x - d * 2.0, x + d * 2.0, z - d * 2.0, z + d * 2.0) for x, z, d, top in GIANTS]
    keep += [(x0 - 9.0, x1 + 9.0, z0 - 9.0, z1 + 9.0) for x0, x1, z0, z1 in WALKS]
    keep += [(x0 - 9.0, x1 + 9.0, z0 - 9.0, z1 + 9.0) for name, x0, x1, z0, z1, t in PLATFORMS]
    keep += [(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0) for x0, x1, z0, z1 in LOGS]
    keep += [(0.0, 60.0, -60.0, 60.0), (16.0, 62.0, -108.0, -68.0), (156.0, 196.0, 50.0, 112.0),
             (226.0, 300.0, -34.0, 46.0), (126.0, 150.0, -44.0, 0.0), (140.0, 162.0, 148.0, 172.0),
             (68.0, 90.0, -112.0, 112.0), (0.0, 34.0, -220.0, 220.0), (240.0, 268.0, 0.0, 220.0)]
    rng = random.Random(0x5CA)
    spots = []
    for k in range(300):
        if len(spots) >= 30:
            break
        x, z = rng.uniform(34.0, 292.0), rng.uniform(-212.0, 198.0)
        if any(r[0] < x < r[1] and r[2] < z < r[3] for r in keep):
            continue
        if any(math.hypot(x - a, z - c) < 15.0 for a, c in spots):
            continue
        spots.append((x, z))
        top = rng.uniform(16.0, 24.0)
        d = rng.uniform(2.2, 3.4)
        b.cyl([h.x(x), top / 2.0, z], [d, top, d], (BARK, BARK_MOSSY)[k % 2])
        for j in range(3):
            a = j * 2.1 + rng.uniform(0.0, 1.0)
            r = rng.uniform(9.0, 13.0)
            cx, cz = x + math.cos(a) * 3.0, z + math.sin(a) * 3.0
            b.sphere([h.x(cx), top + 1.0 + j * 1.4, cz], [r, r * 0.55, r], (LEAF, LEAF_DARK, LEAF_LIGHT)[(k + j) % 3],
                     collide=False)


def _banks(b: kit.RelayArea) -> None:
    """The river's banks: boulders in the shallows, reeds, roots, lily pads."""
    for h in halves(b):
        rng = random.Random(0xBA4)
        for z in list(range(52, 166, 16)) + list(range(-212, -50, 16)):
            z = float(z) + rng.uniform(-3.0, 3.0)
            if 116.0 < z < 132.0 or -126.0 < z < -114.0 or any(a - 4.0 < z < c + 4.0 for a, c in (
                    (84.0, 92.0), (146.0, 154.0), (-92.0, -84.0), (-154.0, -146.0))):
                continue
            k = int(rng.random() * 3)
            if k == 0:
                h.sphere(RIVER - 0.5, -1.0, z, 5.0, 5.0, 4.4, ("#5f6a52", ROCK)[int(z) % 2], studs=True)
            elif k == 1:
                for j in range(4):
                    rod(b, [h.x(RIVER - 1.0 - j * 0.6), -RIVER_D, z + j * 0.7],
                        [h.x(RIVER - 1.6 - j * 0.9), 1.4 + j * 0.4, z + j * 0.9], 0.25, ("#4a7a2a", "#6a7a3a")[j % 2])
            else:
                rod(b, [h.x(RIVER + 1.5), 0.4, z], [h.x(RIVER - 2.5), -RIVER_D, z + 2.0], 0.9, BARK_DARK)
            if rng.random() < 0.5:
                b.sphere([h.x(RIVER - 5.0 - rng.uniform(0.0, 6.0)), WATER_Y + 0.06, z + 3.0], [3.0, 0.1, 3.0],
                         "#3a8a3a", collide=False)
    # mangrove roots round the island
    for sx in (-1, 1):
        for sz in (-1, 1):
            for j in range(3):
                rod(b, [sx * (8.0 + j), 4.0, sz * (40.0 - j * 3.0)], [sx * (13.0 + j), -RIVER_D, sz * (41.0 - j * 4.0)],
                    0.8, BARK_DARK)


# =================================================================== floor
MOUNDS = ((58.0, 132.0, 20.0, 16.0), (140.0, 120.0, 22.0, 14.0), (226.0, 132.0, 22.0, 16.0),
          (58.0, -136.0, 20.0, 16.0), (140.0, -126.0, 22.0, 14.0), (226.0, -136.0, 22.0, 16.0),
          (128.0, 40.0, 12.0, 9.0), (156.0, -44.0, 11.0, 8.0))
GIANTS = ((40.0, 172.0, 7.0, 40.0), (112.0, 176.0, 8.0, 44.0), (190.0, 178.0, 7.0, 42.0),
          (272.0, 168.0, 8.0, 46.0), (226.0, 60.0, 6.0, 36.0), (226.0, -58.0, 6.0, 36.0),
          (40.0, -172.0, 7.0, 40.0), (112.0, -178.0, 8.0, 44.0), (190.0, -180.0, 7.0, 42.0),
          (272.0, -170.0, 8.0, 46.0), (46.0, 64.0, 5.0, 34.0), (60.0, -48.0, 5.0, 32.0))
LOGS = ((112.0, 134.0, 60.0, 63.0), (196.0, 199.0, 96.0, 118.0), (54.0, 57.0, -34.0, -14.0),
        (198.0, 222.0, -104.0, -101.0), (240.0, 262.0, 96.0, 99.0))


def _floor(b, h: Half) -> None:
    """The forest floor: hummocks, giants with their buttresses, fallen
    logs, boulders, ferns and orchids."""
    for cx, cz, rx, rz in MOUNDS:
        kit.mound(b, h.x(cx), cz, rx, rz, 3, 1.6, [MOSS, "#4f6f32", "#456a2e"], band=3.0)
    for x, z, d, top in GIANTS:
        giant(b, h.x(x), z, top, d, top + 2.0, 30.0, int(x * 13 + z))
    # fallen logs: square to stand on, round to look at
    for x0, x1, z0, z1 in LOGS:
        hbox(h, x0, x1, 0.0, 2.6, z0, z1, BARK_DARK, studs=True)
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        if (x1 - x0) > (z1 - z0):
            h.cyl(cx, 1.3, cz, 3.7, x1 - x0, 3.7, BARK_MOSSY, collide=False, r=[0.0, 0.0, math.pi / 2.0])
        else:
            h.cyl(cx, 1.3, cz, 3.7, z1 - z0, 3.7, BARK_MOSSY, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    rng = random.Random(0xF10)
    keep = [(cx - rx - 3.0, cx + rx + 3.0, cz - rz - 3.0, cz + rz + 3.0) for cx, cz, rx, rz in MOUNDS]
    keep += [(x - d * 1.4, x + d * 1.4, z - d * 1.4, z + d * 1.4) for x, z, d, top in GIANTS]
    keep += [(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0) for x0, x1, z0, z1 in LOGS]
    keep += [(x - 7.0, x + 7.0, z - 7.0, z + 7.0) for name, x0, x1, z0, z1, (x, z, d) in PLATFORMS]
    keep += [(90.0, 104.0, 8.0, 38.0), (72.0, 86.0, 78.0, 108.0), (72.0, 86.0, -108.0, -78.0),
             (178.0, 192.0, -108.0, -78.0), (198.0, 212.0, 8.0, 38.0), (168.0, 184.0, 78.0, 108.0),
             (30.0, 46.0, -50.0, 50.0), (16.0, 60.0, -106.0, -70.0), (240.0, 300.0, -32.0, 44.0),
             (128.0, 144.0, -40.0, -24.0), (140.0, 160.0, 150.0, 170.0), (160.0, 192.0, 54.0, 86.0),
             (76.0, 84.0, -84.0, -74.0)]
    placed = 0
    for k in range(120):
        if placed >= 40:
            break
        x, z = rng.uniform(36.0, 292.0), rng.uniform(-200.0, 200.0)
        s = rng.uniform(0.8, 1.6)
        if any(r[0] < x < r[1] and r[2] < z < r[3] for r in keep):
            continue
        placed += 1
        if rng.random() < 0.3:
            h.sphere(x, 1.0 * s, z, 3.4 * s, 2.4 * s, 3.0 * s, ROCK, studs=True)
        else:
            fern(b, h.x(x), z, 0.0, s, k * 7 + 1)
    for x, z in ((118.0, 150.0), (204.0, -152.0), (70.0, 96.0), (250.0, -112.0)):
        for k in range(3):
            h.sphere(x + k * 1.6, 0.8, z + (k % 2) * 1.2, 1.2, 1.6, 1.2, ORCHID, collide=False)


def _head(b, h: Half) -> None:
    """A stone head as tall as a house, half swallowed by a strangler fig's
    roots, gazing at the river."""
    x, z = 150.0, 160.0
    hbox(h, x - 5.0, x + 5.0, 0.0, 11.0, z - 4.5, z + 4.5, "#8a8a7a", studs=True)
    hbox(h, x - 5.6, x + 5.6, 7.0, 11.6, z - 5.0, z + 5.0, "#7a7a6a")
    for dz in (-2.2, 2.2):
        hbox(h, x - 5.3, x - 5.0, 7.0, 8.2, z + dz - 1.0, z + dz + 1.0, "#5a5a4c", collide=False)
    hbox(h, x - 5.9, x - 5.0, 4.0, 6.6, z - 0.8, z + 0.8, "#7a7a6a")
    hbox(h, x - 5.3, x - 5.0, 2.0, 3.0, z - 2.0, z + 2.0, "#5a5a4c")
    for k in range(6):
        a = k * math.pi / 3.0
        rod(b, [h.x(x + math.cos(a) * 4.0), 11.4, z + math.sin(a) * 4.0],
            [h.x(x + math.cos(a) * 8.0), 0.0, z + math.sin(a) * 8.0], 1.0, BARK_DARK)
    h.sphere(x + 2.0, 12.0, z, 7.0, 3.0, 7.0, MOSS, collide=False)


# ==================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """Low walls on the south, west and east, glass above them; the jungle
    standing thick beyond, hills of it under the dawn."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, CLIFF_Z), m, 0.0, WALL_LOW, ROCK_DARK, sides=("x-", "x+", "z-"))
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m)))
        box(b, lo, hi, WALL_LOW, WALL_GLASS, -hz - m, CLIFF_Z, "#cfe8ff", alpha=0.06, material="glass")
    box(b, -hx, hx, WALL_LOW, WALL_GLASS, -hz - m, -hz, "#cfe8ff", alpha=0.06, material="glass")
    far = 1200.0
    for lo, hi, z0, z1 in ((-far, far, hz + m, BAND), (-far, far, -BAND, -hz - m),
                           (-far, -hx - m, -hz - m, hz + m), (hx + m, far, -hz - m, hz + m)):
        box(b, lo, hi, -0.5, 0.0, z0, z1, "#2a4a26", collide=False)
    rng = random.Random(0xC0A)
    for side in ("z-", "x-", "x+", "z+"):
        for k in range(16):
            u = (k - 7.5) * 46.0 + rng.uniform(-10.0, 10.0)
            d = rng.uniform(30.0, 90.0)
            s = rng.uniform(40.0, 70.0)
            hgt = rng.uniform(30.0, 55.0)
            if side in ("z+", "z-"):
                zc = (hz + m + d) if side == "z+" else -(hz + m + d)
                p = [u * 1.4, hgt, zc]
            else:
                xc = (hx + m + d) if side == "x+" else -(hx + m + d)
                p = [xc, hgt, u]
            b.cyl([p[0], hgt / 2.0, p[2]], [4.0, hgt, 4.0], BARK_DARK, collide=False)
            b.sphere(p, [s, s * 0.5, s], (LEAF_DARK, LEAF, "#2a5a32")[k % 3], collide=False)
    for side in ("z-", "x-", "x+"):
        for k in range(6):
            u = (k - 2.5) * 220.0 + rng.uniform(-40.0, 40.0)
            d = rng.uniform(380.0, 560.0)
            w = rng.uniform(240.0, 380.0)
            if side == "z-":
                p, s = [u, 0.0, -(hz + d)], [w, rng.uniform(60.0, 120.0), w * 0.5]
            else:
                p, s = [(hx + d) * (1 if side == "x+" else -1), 0.0, u * 0.7], [w * 0.5, rng.uniform(60.0, 120.0), w]
            b.sphere(p, s, ("#2a5a3a", "#356a42", "#24503a")[k % 3], collide=False)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    b.rig("canopy_waterfall", 0.0, 35.2, CLIFF_Z - 0.4, w=22.0, drop=35.2 - WATER_Y)
    b.rig("canopy_river", 0.0, WATER_Y, 0.0, area=_placed(b, rect(-RIVER, RIVER, -HALF[1], POOL[1])),
          isle_z=ISLE_Z, arm=ARM[1])
    b.rig("canopy_canoe", 0.0, WATER_Y, 0.0, z0=b.oz + POOL[1] - 20.0, z1=b.oz - HALF[1] + 10.0)
    b.rig("canopy_station", 0.0, CROWN_Y, 0.0)
    b.rig("canopy_jaguar", -18.0, 58.0, -16.0, a_p=[-9.0, 55.8, -8.6], b_p=[-31.0, 60.3, -27.4])
    b.rig("canopy_leaves", 0.0, 60.0, 0.0, r=120.0, n=26)
    b.rig("canopy_bats", 0.0, -10.0, CAVE_Z[0] + 4.0, x0=-200.0, x1=200.0)
    b.rig("canopy_sunbeams", 0.0, 90.0, 0.0, n=9, hx=260.0, hz=180.0)
    for h in halves(b):
        b.rig("canopy_macaws", h.x(150.0), 44.0, 0.0, r=110.0, n=4, seed=h.sx)
        b.rig("canopy_monkeys", h.x(132.0), 34.0, 70.0, x0=h.x(96.0), x1=h.x(170.0), n=3)
        b.rig("canopy_toucan", h.x(88.0), 30.0, -70.0, yaw=h.yaw_in)
        b.rig("canopy_toucan", h.x(196.0), 30.0, 0.0, yaw=h.yaw_out)
        b.rig("canopy_sloth", h.x(176.0), 34.0, -70.0)
        b.rig("canopy_morphos", h.x(140.0), 4.0, 30.0, r=30.0, n=5)
        b.rig("canopy_morphos", h.x(200.0), 4.0, -120.0, r=26.0, n=4)
        b.rig("canopy_mist", h.x(150.0), 1.0, 0.0, r=140.0, n=9)
        b.rig("canopy_frogs", h.x(123.0), 2.6, 61.5, n=3)
        b.rig("canopy_frogs", h.x(210.0), 2.6, -102.5, n=2)
        b.rig("fireflies", h.x(60.0), 3.0, -150.0, r=24.0, n=14)
        b.rig("canopy_fish", h.x(8.0), WATER_Y, 100.0 * h.sx)
        b.rig("canopy_lianas", h.x(150.0), 40.0, 0.0, xs=[h.x(x) for x in (110.0, 124.0, 160.0, 172.0)],
              zs=[-8.0, 8.0, -9.0, 9.0], seed=h.sx)
        b.rig("canopy_head", h.x(144.6), 8.0, 160.0, yaw=h.yaw_in)
        # slung between its two posts (at z -79), clear of the giant's trunk
        b.rig("canopy_hammock", h.x(88.0), WALK_Y, -79.0, yaw=0.0)
        b.rig("canopy_lodge", h.x(256.0), LODGE_Y, 0.0, team=h.team)
        b.rig("canopy_glow", h.x(130.0), T_FLOOR, CAVE_Z[0] + 4.0, x0=h.x(20.0), x1=h.x(240.0))
        b.rig("canopy_drips", h.x(CAVE_X[0] + 4.0), -6.0, 120.0, z0=b.oz + PIT_Z[1], z1=b.oz + CAVE_Z[0])
        b.rig("canopy_zipline", h.x(21.0), CROWN_Y + 6.0, -21.0, b_p=[h.x(80.0), WALK_Y + 7.0, -11.0])


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the kapok"), (0, 186, "the waterfall"), (0, 124, "the bridge"),
                       (0, -120, "the stepping stones"), (0, 212, "the cave")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * 260.0, 0.0, "the %s lodge" % team)
        for x, z, name in ((88, 0, "the strangler fig"), (88, 70, "the north platform"),
                           (88, -70, "the south platform"), (176, 70, "the hide"), (176, -70, "the ironwood"),
                           (196, 0, "the mahogany"), (136, -32, "the emergent"), (34, -92, "the stilt hut"),
                           (150, 160, "the stone head")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-60.0, 30.0, -60.0, -180.0, 18.0, 10.0)
    b.camera(-30.0, 44.0, 40.0, 0.0, 26.0, 0.0)
    b.camera(0.0, 20.0, 110.0, 0.0, 16.0, 200.0)
