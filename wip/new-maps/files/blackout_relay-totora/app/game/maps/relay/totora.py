"""Lago Totora -- villages that float, on a lake four thousand metres up.

The people here weave the ground they stand on.  Two villages of golden
totora reed, mat laid across mat, ride on a sapphire lake with the snow
peaks standing all round it, and each is built about one great bird: a
condor of reeds with its wings spread and its long feathers up, the kitchens
and the looms in under them and the flag on the altar between its
shoulders.  In the middle is the Isla del Mercado, the only rock for miles,
its terraces of fitted stone hung with awnings; in its yard the boat-builders
have two giant puma boats rearing nose to nose, and the teams muster in the
boat halls either side.  And under all of it lies the temple the lake came up
over: its causeway still breaks the surface to the north, its pyramid stands
out of the water with the sun on top of it, and its processional way runs dry
beneath the lake bed from end to end, by the light of its own paintings --
with the frogs looking in.

They are modern people: there is a radio station, a school, a football match
that always ends in the lake, and a bus, which comes by ferry.

Layout (red to the west; mirrored about x = 0; heights in brackets)::

    z +318 ........ the far shore: fields in steps, a town, its church .........
    z +284 ~~~~~~~~~~~~~~~~~~~~~ the ferry, with a bus on it ~~~~~~~~~~~~~~~~~~~
    z +212 ~~~~~~~~~~~~~~~~~~~~~~~~~ beds of totora ~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z +156 flamingos    MOON POOL    FROG COURT (3.6) = causeway = THE TEMPLE (14)
    z  +98 north shore ==== WATER GATE (outpost) ====+   ruins    | the spur
    z  +73 SCHOOL
    z  +56 FISH TOWER ~~ rope bridge ~~ WIND TOWER ~~ rope bridge ~~ [T3 14.2]
    z  +30 looms under the wing    ruins                       [T1 8] canyon street
    z    0 CONDOR (deck 19, flag 23)  the square   LLAMA ISLET (7.6)   BOAT HALLS,
    z  -30 kitchen under the wing  ruins                              plaza (5.2)
    z  -47 LLAMA TOWER               CRYSTAL POOL   HERON'S NEST ~~ PUMA BOATS,
    z  -73 RADIO                                                     yard (3.6)
    z -110 south dock = boat = FISH HOUSE (outpost) = pens = boat = potato gardens
    z -146 lagoon: flamingos, THE WOVEN SAUCER          the band, the dancers
    z -178 ~~~~~~~~~~~~~~~~~~~~~~~~ the stand (10) ~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z -276 ~~~~~~~~~~~~~~~~~~~~~ the floating football pitch ~~~~~~~~~~~~~~~~~~
    under   WELL ROOM === the way === CRYSTAL HALL === the way === NAVE (-18)
            (up into the condor)    (up to the islet)      | the gallery, CRYPT

Ways across: the causeway (stone, walls to the waist, two gates to force);
the boat road (decks, pens and gardens, a plank apart); the rope bridges
fourteen up, through the fish's mouth, straight onto the condor's wing; the
temple's way underneath, up through the well in the bird's belly; or straight
through the shallows by the llamas, from ruin to ruin, the quickest and the
wettest.
"""
from __future__ import annotations

import math
import random
from contextlib import contextmanager

from . import kit
from .kit import Half, carve, halves, holed_wall, rect, slab

HALF = (300.0, 212.0)
SKY = {"top": "#3472e2", "horizon": "#d2ecff", "sun": [-0.28, 0.76, -0.52],
       "clouds": 0.3, "tint": "#fff4dc"}
AMBIENT = "#ffe6c4"
GROUND = "#1238a6"
FOG = 1100.0
BAND = 780.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
GOLD = "#ffbd2e"             # dry totora
GOLD_LIGHT = "#ffd25c"
GOLD_PALE = "#ffe59a"
GOLD_DEEP = "#e8981e"
STRAW = "#c47f1e"
SOAKED = "#8a6a24"           # what has been under water a season
GREEN = "#96c832"            # this week's cutting
GREEN_LIGHT = "#b8dc48"
GREEN_DARK = "#4f8f30"
ROCK = "#d9bc8e"             # the isle's stone, warm in the sun
ROCK_LIGHT = "#ecd6ac"
ROCK_PALE = "#fbeccb"
ROCK_DARK = "#a8794e"
EARTH = "#e08a55"            # its terracotta ground
TEMPLE = "#58ab9b"           # the drowned temple's, green with the lake
TEMPLE_LIGHT = "#84ccb8"
TEMPLE_PALE = "#c4ecd8"
TEMPLE_DARK = "#2f7c76"
TEMPLE_DEEP = "#1b5452"
JADE = "#1fc28a"
TURF = "#7fae46"
ICHU = "#d9c25a"             # the puna's straw-coloured grass
SAPPHIRE = "#1a84dc"
LAKE = "#1559c8"             # out where it is deep
TURQ_WATER = "#2aa6dc"
WOOD = "#8f5c34"
WOOD_DARK = "#5d3a20"
WOOD_LIGHT = "#b98350"
ADOBE = "#d98a55"
WHITE = "#f8f4e8"
PINK = "#ff2f8f"
ORANGE = "#ff7d1c"
TURQ = "#12c2bd"
PURPLE = "#8332d8"
YELLOW = "#ffd21f"
LIME = "#9ade2c"
CRIMSON = "#d8203a"
AQUA = "#6ff2e4"             # the temple's lights
LAMP = "#ffe2a0"
SIGN_RED = "#b3203a"         # every name over a door, in the same paint
CLOTH = (PINK, ORANGE, TURQ, YELLOW, PURPLE, LIME, CRIMSON)

# ------------------------------------------------------------------ levels
WATER = 1.5                  # the lake, over a bed at 0
SHORE = 2.0                  # what stands just clear of it: one step up
YARD = 3.6
VIL = 4.8                    # the villages' own ground
PLAZA = 5.2
T1, T2, T3 = 8.2, 11.2, 14.2
DECK = 19.0                  # the altar deck, between the condor's wings
TF = -18.0                   # the temple's floor
CEIL = -6.0                  # and its ceiling: the underside of the lake bed

# ------------------------------------------------------------------ layout
HALL = (28.0, 62.0, 16.0)            # a boat hall: x0, x1, half its width
SLOT = (5.0, 28.0, 5.0)              # the stair down out of the plaza
SLOT_CUT = 34.5                      # ...and how far the rock is cut back over it
STAIR_X = 40.0                       # where it lands
WAY = 7.0                            # the processional way's half width
SKY_PANES = ((76.0, 84.0), (88.0, 96.0), (146.0, 154.0), (160.0, 168.0))
CRYSTAL = (98.0, 138.0, -28.0, 20.0)       # the hall of frogs
POOL = (98.0, 138.0, -60.0, -30.0)         # the pool behind its glass
ISLET_STAIR = (102.0, 134.0, 13.0, 20.0)   # up from it to the islet
WELL_ROOM = (172.0, 198.0, 16.0)
WELL_X = (198.0, 232.0)
WELL_CUT = 204.0
BODY = (212.0, 262.0, 18.0)          # the condor's body
FLAG_X = 244.0
ROW = 5.6                            # a row of its feathers
RISE = 1.42
TEMPLE_Z = 144.0
OUT_N = (134.0, 162.0, 84.0, 112.0)  # the water gate
OUT_S = (134.0, 164.0, -124.0, -96.0)  # the fish house
WIND = (118.0, 56.0)                 # the towers
FISH = (185.0, 56.0)
LLAMA = (185.0, -56.0)
HERON = (84.0, -47.0)
HERON_Y = 12.4
LINE_Z = (51.0, 59.0)                # the rope bridges between them

TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


# ================================================================= helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, x given as distances from the middle."""
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, z0, z1, c, **kw)


def coat(part, decal):
    """Print ``decal`` over every face of a part (weave goes all round)."""
    part["dec"] = decal
    part["dw"] = 1
    return part


@contextmanager
def coated(b, decal):
    """Every plain box built inside is printed all over with ``decal``."""
    start = len(b.parts)
    yield
    for part in b.parts[start:]:
        if part["t"] == "box" and "dec" not in part:
            coat(part, decal)


def reed(h, x0, x1, y0, y1, z0, z1, c=GOLD, decal="totora_reed", **kw):
    """A slab of laid reeds."""
    kw.setdefault("studs", True)
    return coat(hbox(h, x0, x1, y0, y1, z0, z1, c, **kw), decal)


def facing_of(h: Half, side: str) -> str:
    """"in" and "out" as the world's x: towards the middle, towards the end."""
    return {"in": h.inward, "out": h.outward}.get(side, side)


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat panel standing proud of a wall face at (x, z) facing out."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def hpanel(h: Half, x, y, z, w, hgt, side, colour, decal="", **kw):
    return panel(h.b, h.x(x), y, z, w, hgt, facing_of(h, side), colour, decal, **kw)


def stair(b, axis, a, c, lo, hi, ya, yc, colour, rise=1.6, fill=None, lights="", **kw):
    """Steps between two floors that are both already there: from ``a`` (at
    height ``ya``) to ``c`` (at ``yc``), ``lo``..``hi`` across, in the map's
    own coordinates.  Only the treads between are built, so nothing doubles
    up with a landing."""
    n = max(2, int(math.ceil(abs(yc - ya) / rise - 1e-6)))
    dy = (yc - ya) / n
    run = (c - a) / (n - 1)
    base = min(ya, yc) if fill is None else fill
    for i in range(n - 1):
        u0, u1 = sorted((a + run * i, a + run * (i + 1)))
        top = ya + dy * (i + 1)
        if axis == "x":
            box(b, u0, u1, base, top, lo, hi, colour, **kw)
        else:
            box(b, lo, hi, base, top, u0, u1, colour, **kw)
        if lights and i % 2 == 0:
            # a strip along the nosing, a hair proud of the tread's edge
            edge = (u0 if run < 0 else u1) if dy < 0 else (u1 if run < 0 else u0)
            sgn = (1.0 if edge == u1 else -1.0)
            e0, e1 = sorted((edge - sgn * 0.35, edge + sgn * 0.06))
            if axis == "x":
                box(b, e0, e1, top - 0.3, top + 0.05, lo + 1.0, hi - 1.0, lights, material="neon",
                    collide=False)
            else:
                box(b, lo + 1.0, hi - 1.0, top - 0.3, top + 0.05, e0, e1, lights, material="neon",
                    collide=False)


def hstair_x(h: Half, a, c, z0, z1, ya, yc, colour, **kw):
    stair(h.b, "x", h.x(a), h.x(c), z0, z1, ya, yc, colour, **kw)


def hstair_z(h: Half, a, c, x0, x1, ya, yc, colour, **kw):
    lo, hi = h.xs(x0, x1)
    stair(h.b, "z", a, c, lo, hi, ya, yc, colour, **kw)


GREYS = (ROCK, ROCK_LIGHT, "#cdb792", "#bea57e")
JADES = (TEMPLE, TEMPLE_LIGHT, "#6fc0ae", "#94d6c2")


def ashlar(h, x0, x1, y0, y1, z0, z1, sides, tones=GREYS, tile=8.0, course=3.4, skip=()):
    """Fitted masonry on the faces of a solid box: panels of many-cornered
    stones, no two courses the same, a hair proud of the wall.  ``skip``:
    (side, lo, hi) stretches left bare (a stair stands there)."""
    b = h.b
    for side in sides:
        along_z = side in ("in", "out")
        lo, hi = (z0, z1) if along_z else (x0, x1)
        spans = [(lo, hi)]
        for s, a, c in skip:
            if s != side:
                continue
            spans = [p for sp in spans for p in ((sp[0], min(sp[1], a)), (max(sp[0], c), sp[1]))
                     if p[1] - p[0] > 0.6]
        rows = max(1, int(round((y1 - y0) / course)))
        for a, c in spans:
            n = max(1, int(round((c - a) / tile)))
            for j in range(rows):
                ya = y0 + (y1 - y0) * j / rows
                yb = y0 + (y1 - y0) * (j + 1) / rows
                for i in range(n):
                    u0 = a + (c - a) * i / n
                    u1 = a + (c - a) * (i + 1) / n
                    k = (i * 5 + j * 3 + int(abs(lo)) + len(side)) % 4
                    decal = "totora_stone%d" % (1 + (i + 2 * j + int(abs(hi))) % 3)
                    at = (u0 + u1) / 2.0
                    if along_z:
                        x = x0 if side == "in" else x1
                        hpanel(h, x, (ya + yb) / 2.0, at, u1 - u0, yb - ya, side, tones[k], decal)
                    else:
                        z = z0 if side == "z-" else z1
                        hpanel(h, at, (ya + yb) / 2.0, z, u1 - u0, yb - ya, side, tones[k], decal)


def masonry(h, x0, x1, y0, y1, z0, z1, c=ROCK, sides=("in", "out", "z-", "z+"), tones=GREYS,
            studs=True, **kw):
    """A solid block of the isle's rock, faced with fitted stone."""
    hbox(h, x0, x1, y0, y1, z0, z1, c, studs=studs)
    ashlar(h, x0, x1, y0, y1, z0, z1, sides, tones=tones, **kw)


def rail(h, x0, x1, z0, z1, y, hgt, c, **kw):
    """A low solid wall: cover to the waist."""
    return hbox(h, x0, x1, y, y + hgt, z0, z1, c, **kw)


def pole(h, x, y0, y1, z, w=0.6, c=WOOD_DARK, **kw):
    return h.box(x, (y0 + y1) / 2.0, z, w, y1 - y0, w, c, **kw)


def blade(h, x, y, z, length, c, lean=(0.0, 0.0), w=0.34, seed=False):
    """One tall reed (never solid; the bed it grows from is)."""
    rx, rz = lean
    h.box(x, y + length / 2.0, z, w, length, w, c, r=[rx or 0.013, 0.31, rz or 0.011],
          collide=False)
    if seed:
        h.box(x - math.sin(rz) * length * 0.5, y + length + 0.2, z + math.sin(rx) * length * 0.5,
              w * 1.9, 1.5, w * 1.9, "#8a4f22", r=[rx or 0.013, 0.31, rz or 0.011], collide=False)


def cells(r, size):
    """A rectangle cut into near-square cells about ``size`` across, each with
    its place in the grid."""
    x0, x1, z0, z1 = r
    nx = max(1, int(round((x1 - x0) / size)))
    nz = max(1, int(round((z1 - z0) / size)))
    return [((x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx,
              z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz), i, j)
            for i in range(nx) for j in range(nz)]


MATS = (GOLD, GOLD_LIGHT, "#f7b02a", "#ffc840")


def mats(h, x0, x1, z0, z1, y0, y1, holes=(), size=15.0, tones=MATS, seed=0):
    """A floor of laid mats, each across its neighbour, the way an island is
    woven: the stalks of one run up to the side of the next."""
    for (a, c, e, f), i, j in cells((x0, x1, z0, z1), size):
        along = (i + j + seed) % 2
        tone = tones[(i * 3 + j * 5 + seed) % len(tones)]
        for piece in carve(h.r(a, c, e, f), list(holes)):
            coat(slab(h.b, piece, y1, y1 - y0, tone, studs=True),
                 "totora_reed" if along else "totora_reedz")


def mound(h, x0, x1, z0, z1, y, n=2, rise=1.4, inset=3.2, size=11.0, open_side="", tones=MATS):
    """Newer islands on the old one: mats laid in a heap, a step to each, to
    stand a house on out of the damp.  ``open_side`` is carried straight up."""
    for k in range(n):
        d = inset * k
        a, c, e, f = x0 + d, x1 - d, z0 + d, z1 - d
        if open_side == "out":
            c = x1
        elif open_side == "in":
            a = x0
        elif open_side == "z+":
            f = z1
        elif open_side == "z-":
            e = z0
        if k + 1 < n:
            # only the ring that shows is laid in mats
            mats(h, a, c, e, f, y + rise * k, y + rise * (k + 1), size=size, seed=k, tones=tones)
        else:
            mats(h, a, c, e, f, y + rise * k, y + rise * (k + 1), size=size, seed=k, tones=tones)
    return y + rise * n


def ringed(h, outer, inner, ya, yb, tones, cut, size=15.0):
    """One season's layer of an island: laid stalk by stalk where it shows,
    a plain slab where the next season's lies on it."""
    under = [h.r(x0, x1, z0, z1) for z0, z1, x0, x1 in inner]
    for z0, z1, x0, x1 in outer:
        for piece in carve(h.r(x0, x1, z0, z1), under + list(cut)):
            for cell, i, j in cells(piece, size):
                wide = cell[1] - cell[0] > cell[3] - cell[2]
                coat(slab(h.b, cell, yb, yb - ya, tones[(i * 2 + j * 3) % len(tones)], studs=True),
                     "totora_reed" if wide else "totora_reedz")
    for r in under:
        for piece in carve(r, list(cut)):
            slab(h.b, piece, yb, yb - ya, tones[0])


PAVES = ("#f6e2ba", "#eccd9c", "#fbeccb", "#e6bf8c")


def paved(b, r, y, holes=(), size=8.0, tones=PAVES, seed=0, decal="totora_paving"):
    """Flagstones over a floor: laid tight, no two neighbours the same."""
    for cell, i, j in cells(r, size):
        for piece in carve(cell, list(holes)):
            if piece[1] - piece[0] < 0.6 or piece[3] - piece[2] < 0.6:
                continue
            coat(box(b, piece[0], piece[1], y, y + 0.07, piece[2], piece[3], tones[(i * 3 + j * 2 + seed) % len(tones)],
                     collide=False), decal)


def _placed(b, r):
    """A rectangle given to a rig in the world's coordinates."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


# =================================================================== props
def oriented(h: Half, x, z, side):
    """A little frame facing ``side``: put(forward, right, y, deep, wide,
    tall, colour) builds a box in it, y being the box's foot."""
    fx, fz = {"in": (-1.0, 0.0), "out": (1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[side]
    rx, rz = fz, -fx

    def put(f, r, y, deep, wide, tall, c, **kw):
        cx, cz = x + fx * f + rx * r, z + fz * f + rz * r
        sx, sz = (deep, wide) if fx else (wide, deep)
        return hbox(h, cx - sx / 2.0, cx + sx / 2.0, y, y + tall, cz - sz / 2.0, cz + sz / 2.0, c, **kw)
    return put


AGUAYO = ("totora_aguayo1", "totora_aguayo2", "totora_aguayo3")


def cloth(h, x, y, z, w, hgt, side, k=0):
    """A woven cloth hung flat on a wall."""
    base = (PINK, ORANGE, TURQ, PURPLE, YELLOW, CRIMSON)[k % 6]
    return hpanel(h, x, y, z, w, hgt, side, base, AGUAYO[k % 3])


def awning(h, x0, x1, z0, z1, y, c, fall="z-", drop=0.45):
    """A striped awning, falling a little towards ``fall`` in three leaves."""
    for i in range(3):
        if fall in ("z-", "z+"):
            a = z0 + (z1 - z0) * i / 3.0
            d = z0 + (z1 - z0) * (i + 1) / 3.0
            up = i if fall == "z-" else 2 - i
            coat(hbox(h, x0, x1, y + drop * up, y + drop * up + 0.35, a, d, c), "totora_awning")
        else:
            a = x0 + (x1 - x0) * i / 3.0
            d = x0 + (x1 - x0) * (i + 1) / 3.0
            up = i if fall == "in" else 2 - i
            coat(hbox(h, a, d, y + drop * up, y + drop * up + 0.35, z0, z1, c), "totora_awning")


def stall(h, x, z, y, c, goods, w=8.0, side="z-", name=""):
    """A market stall facing ``side``: counter, poles, awning, and on it
    what is for sale."""
    put = oriented(h, x, z, side)
    put(1.2, 0.0, y, 2.4, w, 2.6, WOOD, studs=True)
    for r in (-w / 2.0 + 0.3, w / 2.0 - 0.3):
        put(2.2, r, y, 0.5, 0.5, 8.4, WOOD_DARK)
        put(-2.2, r, y, 0.5, 0.5, 9.3, WOOD_DARK)
    for i in range(3):
        f = -2.0 + 2.0 * i
        coat(put(f, 0.0, y + 9.3 - 0.45 * i, 2.0, w + 1.4, 0.35, c), "totora_awning")
    n = max(3, int(w // 2))
    for i in range(n):
        r = -w / 2.0 + w * (i + 0.5) / n
        if goods == "cloth":
            for j in range(3):
                put(1.2, r, y + 2.6 + 0.45 * j, 1.8, w / n - 0.4, 0.45, CLOTH[(i * 2 + j) % 7])
        elif goods == "potato":
            put(1.2, r, y + 2.6, 1.9, w / n - 0.3, 0.9, "#b98a54")
            put(1.2, r, y + 3.5, 1.5, w / n - 0.7, 0.4,
                ("#6a2a8a", "#ffcf4a", "#c8362e", "#3a2a5a", "#e8a86a")[i % 5])
        elif goods == "hats":
            put(1.2, r, y + 2.6, 1.7, 1.5, 0.3, CLOTH[(i + 2) % 7])
            put(1.2, r, y + 2.9, 1.0, 1.0, 0.8, CLOTH[(i + 2) % 7])
        elif goods == "fish":
            put(1.2, r, y + 2.6, 2.0, w / n - 0.3, 0.3, "#d8f2ff")
            put(1.2, r, y + 2.9, 1.5, 0.6, 0.4, ("#ff9a6a", "#a8c8d8")[i % 2])
        elif goods == "pipes":
            for j in range(4):
                put(1.2, r - 0.6 + 0.4 * j, y + 2.6, 0.4, 0.32, 2.4 - 0.4 * j, GOLD_LIGHT)
        else:                                                       # little reed boats
            put(1.2, r, y + 2.6, 1.8, 0.7, 0.5, GOLD)
            put(0.5, r, y + 3.1, 0.4, 0.6, 0.6, GOLD_LIGHT)
            put(1.9, r, y + 3.1, 0.4, 0.6, 0.9, GOLD_LIGHT)
    if name:
        s = {"z-": (x, z - 2.55), "z+": (x, z + 2.55), "in": (x - 2.55, z), "out": (x + 2.55, z)}[side]
        hpanel(h, s[0], y + 7.7, s[1], w - 1.2, 1.5, side, "#fff4d8",
               kit.sign_decal(name, "#fff4d8", SIGN_RED, (w - 1.2) / 1.5), d=0.16)


def vendor(h, x, z, y, side, seed, job="sell", **kw):
    """Somebody at a stall (or a loom, or a boat): drawn by the client."""
    yaw = TURN[facing_of(h, side)]
    h.b.rig("totora_vendor", h.x(x), y, z, yaw=yaw, seed=round(seed + (0.5 if h.sx > 0 else 0.0), 2), job=job, **kw)


def solar_lamp(h, x, z, y, side="z-"):
    """A street lamp with a panel on its head: there is no shortage of sun."""
    hbox(h, x - 0.35, x + 0.35, y, y + 10.6, z - 0.35, z + 0.35, "#3f5a78", material="metal")
    put = oriented(h, x, z, side)
    put(1.3, 0.0, y + 9.4, 2.4, 0.4, 0.4, "#3f5a78", collide=False)
    put(2.4, 0.0, y + 8.95, 1.6, 1.1, 0.45, LAMP, material="neon", collide=False)
    h.box(x, y + 11.1, z, 3.0, 0.2, 2.2, "#17357a", collide=False, r=[-0.42, 0.0, 0.0], decal="totora_solar")
    h.box(x, y + 10.8, z, 0.5, 0.6, 0.5, "#3f5a78", collide=False)


def ichu(h, x, z, y, s=1.0, k=0):
    """A tussock of puna grass."""
    for i in range(5):
        a = i * 1.256 + k * 0.7
        h.box(x + math.cos(a) * 0.5 * s, y + 1.1 * s, z + math.sin(a) * 0.5 * s, 0.34 * s, 2.5 * s, 0.34 * s,
              (ICHU, "#f2dc78", "#c4a844")[(i + k) % 3], collide=False,
              r=[math.sin(a) * 0.5, 0.2, -math.cos(a) * 0.5])


def puya(h, x, z, y, s=1.0):
    """The queen of the puna: a ball of blades, and once in a hundred years
    a flower spike taller than a house."""
    h.box(x, y + 1.6 * s, z, 2.4 * s, 3.2 * s, 2.4 * s, "#8a9a52")
    for i in range(10):
        a = i * 0.628
        for up, tilt, ln in ((1.8, 1.15, 5.4), (2.8, 0.7, 5.0)):
            h.box(x + math.cos(a + up) * 1.7 * s, y + up * s, z + math.sin(a + up) * 1.7 * s, 0.5 * s, ln * s,
                  0.2 * s, ("#9fc24a", "#86ae3e", "#b8d464")[i % 3], collide=False,
                  r=[math.sin(a + up) * tilt, 0.1, -math.cos(a + up) * tilt])
    h.box(x, y + 9.4 * s, z, 1.5 * s, 12.4 * s, 1.5 * s, "#c9cf72")
    for j in range(5):
        for i in range(4):
            a = i * math.pi / 2.0 + j * 0.8
            h.box(x + math.cos(a) * 1.0 * s, y + (5.0 + 2.2 * j) * s, z + math.sin(a) * 1.0 * s, 0.8 * s, 0.9 * s,
                  0.8 * s, ("#fff3a8", "#ffe15a", WHITE)[(i + j) % 3], collide=False, r=[0.2, a, 0.3])


def quenua(h, x, z, y, s=1.0, k=0):
    """A queñua: the tree that grows higher than any other, red bark
    peeling off it like paper."""
    h.box(x, y + 2.6 * s, z, 1.5 * s, 5.2 * s, 1.5 * s, "#b5532e")
    h.box(x + 1.0 * s, y + 5.4 * s, z, 1.0 * s, 3.4 * s, 1.0 * s, "#c8663a", collide=False, r=[0.0, 0.0, -0.6])
    h.box(x - 1.1 * s, y + 5.6 * s, z + 0.4 * s, 0.9 * s, 3.4 * s, 0.9 * s, "#a84a28", collide=False,
          r=[0.3, 0.0, 0.6])
    for i, (dx, dy, dz, w) in enumerate(((0.0, 8.2, 0.0, 6.4), (2.4, 6.8, 0.6, 4.6), (-2.6, 7.0, 0.8, 4.4),
                                         (0.4, 9.8, -0.6, 4.0))):
        h.box(x + dx * s, y + dy * s, z + dz * s, w * s, 1.7 * s, w * 0.86 * s,
              ("#5f9a3e", "#74b048", "#4f8a3a", "#8cc458")[(i + k) % 4], collide=False, studs=True,
              r=[0.0, 0.3 * i + 0.2, 0.0])


def stook(h, x, z, y, s=1.0):
    """Cut reeds stood up to dry."""
    h.cyl(x, y + 2.2 * s, z, 3.4 * s, 4.4 * s, 3.4 * s, GOLD)
    h.cyl(x, y + 2.4 * s, z, 3.62 * s, 0.5 * s, 3.62 * s, PINK, collide=False)
    for i in range(6):
        a = i * 1.047
        h.box(x + math.cos(a) * 0.9 * s, y + 5.0 * s, z + math.sin(a) * 0.9 * s, 0.7 * s, 2.6 * s, 0.7 * s,
              (GOLD_LIGHT, GREEN_LIGHT, GOLD_PALE)[i % 3], collide=False,
              r=[math.sin(a) * 0.32, 0.1, -math.cos(a) * 0.32])


def bundles(h, x, z, y, along="x", rows=(3, 2, 1), length=9.0):
    """Bundles of cut reeds, stacked."""
    for j, n in enumerate(rows):
        for i in range(n):
            u = (i - (n - 1) / 2.0) * 2.5
            c = (GOLD, GREEN_LIGHT, GOLD_LIGHT, GREEN)[(i + j * 2) % 4]
            if along == "x":
                reed(h, x - length / 2.0, x + length / 2.0, y + 2.1 * j, y + 2.1 * j + 2.1, z + u - 1.2,
                     z + u + 1.2, c, studs=False)
            else:
                reed(h, x + u - 1.2, x + u + 1.2, y + 2.1 * j, y + 2.1 * j + 2.1, z - length / 2.0,
                     z + length / 2.0, c, studs=False)


def frog(h, x, z, y, s, side, c=JADE, eyes="#ffd21f"):
    """A stone frog, sat up, looking ``side``."""
    put = oriented(h, x, z, side)
    dark = {JADE: "#129a70"}.get(c, TEMPLE_DARK)
    put(-0.6 * s, 0.0, y, 4.6 * s, 4.4 * s, 2.2 * s, c, studs=True)
    put(0.4 * s, 0.0, y + 2.2 * s, 3.8 * s, 3.8 * s, 1.5 * s, c)
    put(0.9 * s, 0.0, y + 3.7 * s, 3.6 * s, 4.4 * s, 1.0 * s, c, studs=True)
    put(2.74 * s, 0.0, y + 3.6 * s, 0.16, 3.4 * s, 0.35 * s, dark, collide=False)
    for r in (-1.35 * s, 1.35 * s):
        put(0.9 * s, r, y + 4.7 * s, 1.5 * s, 1.3 * s, 1.2 * s, c)
        put(1.7 * s, r, y + 4.95 * s, 0.18, 0.8 * s, 0.7 * s, eyes, material="neon", collide=False)
        put(2.1 * s, r * 1.1, y, 1.8 * s, 1.1 * s, 0.7 * s, dark)
        put(-0.9 * s, r * 1.85, y, 3.4 * s, 1.0 * s, 1.5 * s, dark)


def stump(h, x, z, hgt, y=0.0, w=3.6, c=TEMPLE, cap=True):
    """What is left of a pillar of the drowned city: cover, and a step."""
    hbox(h, x - w / 2.0 - 0.6, x + w / 2.0 + 0.6, y, y + 1.0, z - w / 2.0 - 0.6, z + w / 2.0 + 0.6, TEMPLE_DARK,
         studs=True)
    coat(hbox(h, x - w / 2.0, x + w / 2.0, y + 1.0, y + hgt, z - w / 2.0, z + w / 2.0, c, studs=not cap),
         "totora_stone%d" % (1 + int(abs(x + z)) % 3))
    if cap:
        hbox(h, x - w / 2.0 - 0.4, x + w / 2.0 + 0.4, y + hgt, y + hgt + 0.8, z - w / 2.0 - 0.4,
             z + w / 2.0 + 0.4, TEMPLE_PALE, studs=True)


def crate(h, x, z, y, s=3.0, c=WOOD_LIGHT):
    hbox(h, x - s / 2.0, x + s / 2.0, y, y + s, z - s / 2.0, z + s / 2.0, c, studs=True)


def basket(h, x, z, y, c, s=2.6):
    """A basket heaped with something bright."""
    h.cyl(x, y + 0.9, z, s, 1.8, s, "#d99a4a")
    h.box(x, y + 2.0, z, s * 0.62, 0.5, s * 0.62, c, collide=False, r=[0.0, 0.5, 0.0])


def jar(h, x, z, y, s=2.0):
    """A jar of something, sealed for a very long time: three hoops and a lid."""
    hbox(h, x - s * 0.36, x + s * 0.36, y, y + s * 0.4, z - s * 0.36, z + s * 0.36, "#a8502a")
    hbox(h, x - s * 0.5, x + s * 0.5, y + s * 0.4, y + s * 1.2, z - s * 0.5, z + s * 0.5, "#c8683a", decal="totora_frieze")
    hbox(h, x - s * 0.34, x + s * 0.34, y + s * 1.2, y + s * 1.6, z - s * 0.34, z + s * 0.34, "#a8502a")
    hbox(h, x - s * 0.42, x + s * 0.42, y + s * 1.6, y + s * 1.76, z - s * 0.42, z + s * 0.42, "#e8b23a")


def brazier(h, x, z, y, c="#ffb52e", tall=2.6):
    """A stone bowl with a fire in it (gold up here, green-blue below)."""
    hbox(h, x - 0.9, x + 0.9, y, y + tall, z - 0.9, z + 0.9, TEMPLE_DARK, studs=True)
    hbox(h, x - 1.4, x + 1.4, y + tall, y + tall + 0.9, z - 1.4, z + 1.4, "#e8b23a")
    hbox(h, x - 1.0, x + 1.0, y + tall + 0.9, y + tall + 1.0, z - 1.0, z + 1.0, c, material="neon", collide=False)
    h.b.rig("totora_fire", h.x(x), y + tall + 1.0, z, c=c, seed=round(x * 0.7 + z * 0.3 + h.sx, 2))


def glow(h, x, y, z, w, hgt, side, k=0, d=0.16):
    """One of the temple's paintings, still shining, in its frame of stone."""
    hpanel(h, x, y, z, w + 1.0, hgt + 1.0, side, TEMPLE_PALE, d=d)
    ox, oz = OUT[side if side.startswith("z") else {"in": "x-", "out": "x+"}[side]]
    hpanel(h, x + ox * d, y, z + oz * d, w, hgt, side, "#1c7a80", "totora_glyph%d" % (1 + k % 3), d=0.08, material="neon")


def pier(h, x, z, y=0.0, lamp=AQUA):
    """A lamp of the causeway's, on a post older than the lake."""
    hbox(h, x - 0.9, x + 0.9, y, y + 5.2, z - 0.9, z + 0.9, TEMPLE_LIGHT, studs=True)
    hbox(h, x - 0.75, x + 0.75, y + 5.2, y + 6.5, z - 0.75, z + 0.75, lamp, material="neon", collide=False)
    hbox(h, x - 1.2, x + 1.2, y + 6.5, y + 7.2, z - 1.2, z + 1.2, TEMPLE_PALE)


def house(h, x0, x1, z0, z1, y, side, k=0, high=8.4, solar=True):
    """A reed house you cannot go in: matting walls, a bright door cloth, a
    thatch roof in steps -- and a panel on it, for the television."""
    coat(hbox(h, x0, x1, y, y + high, z0, z1, (GOLD_LIGHT, GOLD_PALE)[k % 2]), "totora_mat")
    along_x = side in ("z-", "z+")
    xc, zc = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    fx, fz = {"in": (x0, zc), "out": (x1, zc), "z-": (xc, z0), "z+": (xc, z1)}[side]
    hpanel(h, fx, y + 3.3, fz, 3.8, 6.6, side, CLOTH[k % 7], AGUAYO[k % 3])
    hpanel(h, fx, y + 6.9, fz, 5.0, 0.7, side, WOOD_DARK, d=0.18)
    span = (x1 - x0) if along_x else (z1 - z0)
    if span > 11.0:
        for s in (-1, 1):
            u = s * (span / 2.0 - 2.6)
            wx, wz = (fx + u, fz) if along_x else (fx, fz + u)
            hpanel(h, wx, y + 4.8, wz, 2.4, 2.4, side, "#203a5c", "totora_window")
    tiers = 4
    for i in range(tiers):
        f = 1.0 - (i + 0.0) / (tiers + 0.35)
        if along_x:
            hw = ((z1 - z0) / 2.0 + 1.2) * f
            a = (x0 - 1.0, x1 + 1.0, zc - hw, zc + hw)
        else:
            hw = ((x1 - x0) / 2.0 + 1.2) * f
            a = (xc - hw, xc + hw, z0 - 1.0, z1 + 1.0)
        reed(h, a[0], a[1], y + high + 1.3 * i, y + high + 1.3 * (i + 1), a[2], a[3],
             (STRAW, GOLD_DEEP, GOLD, GOLD_LIGHT)[i], decal="totora_thatch")
    if solar:
        top = y + high + 1.3 * tiers
        h.box(xc, top + 0.9, zc, 4.4, 0.24, 3.0, "#17357a", collide=False, r=[-0.5, 0.0, 0.0],
              decal="totora_solar")
        h.box(xc, top + 0.45, zc, 0.5, 0.9, 0.5, "#c8d2dc", collide=False)


def shed(h, x0, x1, z0, z1, y, high, doors, k=0, t=1.6, c=GOLD_LIGHT):
    """A reed house you can go in: matting walls with the doors cut in them
    (side: (lo, hi)), a wall plate, a thatch in steps over it.  Returns the
    height of the eaves."""
    b = h.b
    top = y + high
    names = {"in": x0, "out": x1, "z-": z0, "z+": z1}
    with coated(b, "totora_mat"):
        for side in ("in", "out"):
            at = names[side] + (t / 2.0 if side == "in" else -t / 2.0)
            holes = [(lo, hi, bottom if bottom > y else y - 1.0, head) for lo, hi, bottom, head in doors.get(side, ())]
            holed_wall(b, "z", h.x(at), t, z0, z1, y, top, c, holes=holes)
        lo, hi = h.xs(x0 + t, x1 - t)
        for side in ("z-", "z+"):
            at = names[side] + (t / 2.0 if side == "z-" else -t / 2.0)
            holes = [(*h.xs(p, q), bottom if bottom > y else y - 1.0, head) for p, q, bottom, head in doors.get(side, ())]
            holed_wall(b, "x", at, t, lo, hi, y, top, c, holes=holes)
    zc = (z0 + z1) / 2.0
    half = (z1 - z0) / 2.0 + 1.4
    xm = (x0 + x1) / 2.0
    for i in range(4):
        w = half * (1.0 - i / 4.4)
        for a, d in ((x0 - 1.6, xm), (xm, x1 + 1.6)):
            reed(h, a, d, top + 1.4 * i, top + 1.4 * (i + 1), zc - w, zc + w, (STRAW, GOLD_DEEP, GOLD, GOLD_LIGHT)[(i + k) % 4],
                 decal="totora_thatch")
    return top


def a_llama(h, x, z, y, side, lie=False, s=1.0, **kw):
    """A llama: the client draws it; this is the part you can hide behind."""
    fx = side in ("in", "out")
    ln, w = (5.6 if not lie else 5.2) * s, 2.5 * s
    hgt = (2.9 if lie else 5.2) * s
    dx, dz = (ln, w) if fx else (w, ln)
    hbox(h, x - dx / 2.0, x + dx / 2.0, y, y + hgt, z - dz / 2.0, z + dz / 2.0, "#ffffff", alpha=0.0)
    h.b.rig("totora_llama", h.x(x), y, z, yaw=TURN[facing_of(h, side)], lie=1 if lie else 0, s=s, **kw)


def a_boat(h, x, z, side, k=0):
    """A little reed boat at its mooring, going up and down (the client draws
    it; this is the part you bump into)."""
    fx = side in ("in", "out")
    dx, dz = (11.0, 3.8) if fx else (3.8, 11.0)
    hbox(h, x - dx / 2.0, x + dx / 2.0, 0.0, 2.7, z - dz / 2.0, z + dz / 2.0, "#ffffff", alpha=0.0)
    h.b.rig("totora_moored", h.x(x), WATER, z, yaw=TURN[facing_of(h, side)], seed=k + h.sx * 0.5, k=k)


def boat_dry(h, xc, zc, y):
    """A little reed boat drawn up on the shore, bottom up on two logs."""
    for x in (xc - 3.4, xc + 3.4):
        hbox(h, x - 0.5, x + 0.5, y, y + 1.2, zc - 2.4, zc + 2.4, WOOD, studs=True)
    reed(h, xc - 6.0, xc + 6.0, y + 1.2, y + 2.9, zc - 2.0, zc + 2.0, GOLD)
    reed(h, xc - 4.6, xc + 4.6, y + 2.9, y + 3.9, zc - 1.2, zc + 1.2, GOLD_LIGHT)
    for s in (-1, 1):
        reed(h, *sorted((xc + s * 6.0, xc + s * 8.2)), y + 0.9, y + 2.5, zc - 1.4, zc + 1.4, GOLD_PALE)


def totora(h, x0, x1, z0, z1, hgt, rng, y=0.0, blades=5, face=""):
    """A stand of growing totora: a thicket too dense to push through, its
    top all blades and seed heads.  One at the edge of the lake is only ever
    seen from ``face``, so only that side is painted."""
    c = rng.choice((GREEN, "#78a834", "#6b9c36", "#86b43c"))
    part = hbox(h, x0, x1, y, y + hgt, z0, z1, c)
    if not face:
        coat(part, "totora_bed")
    else:
        along_x = face in ("z-", "z+")
        lo, hi = (x0, x1) if along_x else (z0, z1)
        for i in range(2):
            u = lo + (hi - lo) * (i + 0.5) / 2.0
            at = {"in": (x0, u), "out": (x1, u), "z-": (u, z0), "z+": (u, z1)}[face]
            hpanel(h, at[0], y + hgt / 2.0, at[1], (hi - lo) / 2.0, hgt, face, c, "totora_bed", d=0.1)
            # the top is not mown: it stands up in clumps
            t = 0.5 + 1.3 * rng.random()
            a, b_ = lo + (hi - lo) * (i * 0.5 + 0.03), lo + (hi - lo) * (i * 0.5 + 0.47)
            r = (a, b_, z0 + 0.6, z1 - 0.6) if along_x else (x0 + 0.6, x1 - 0.6, a, b_)
            hbox(h, r[0], r[1], y + hgt - 0.1, y + hgt + t, r[2], r[3], rng.choice((GREEN, "#86b43c", "#a4cc3a", "#78a834")), collide=False)
    for k in range(blades):
        x = x0 + (x1 - x0) * (rng.random() * 0.9 + 0.05)
        z = z0 + (z1 - z0) * (rng.random() * 0.9 + 0.05)
        blade(h, x, y + hgt - 1.4, z, rng.uniform(3.0, 5.6),
              rng.choice((GREEN, GREEN_LIGHT, GREEN_DARK, "#9cc848", ICHU)),
              (rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22)), w=0.46, seed=rng.random() < 0.36)


def pad(h, x, z, r, k=0):
    """A lily pad, and now and then a flower on it."""
    h.cyl(x, WATER + 0.05, z, r * 2.0, 0.12, r * 2.0, ("#3f9a4a", "#58b04e", "#2f8a50")[k % 3], collide=False)
    if k % 3 == 0:
        for i in range(2):
            h.box(x - r * 0.3, WATER + 0.6, z, 1.1, 1.1, 1.1, (WHITE, PINK)[i], collide=False, r=[0.6 * i, 0.5 + i, 0.6])


def raft(h, x0, x1, z0, z1, top=2.4, c=GOLD, skirt=1.6, rim=True, decal="totora_reed"):
    """A raft of laid reeds: the soaked layers under the water, the dry ones
    on top, this week's green bundles lashed round the edge."""
    reed(h, x0 - skirt, x1 + skirt, 0.0, 1.0, z0 - skirt, z1 + skirt, SOAKED)
    reed(h, x0, x1, 1.0, top, z0, z1, c, decal=decal)
    if rim:
        w, y = 1.1, top + 0.4
        for a, d, e, f in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w),
                           (x1 - w, x1, z0 + w, z1 - w)):
            reed(h, a, d, top, y, e, f, GREEN_LIGHT)


def lash(h, x0, x1, z0, z1, y, c=PINK, n=3):
    """A raft's edge: rope lashings over the rim, a float of bright gourds."""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for z in (z0, z1):
            s = -1.0 if z == z0 else 1.0
            hbox(h, x - 0.4, x + 0.4, 0.9, y + 0.44, *sorted((z - s * 1.14, z + s * 0.1)), c, collide=False)


def boat_x(h, xc, zc, length, y=1.0, w=4.4, colour=GOLD, head=1, trim=PINK):
    """A reed boat moored along x, low enough to climb onto: two great
    bundles and a deck, both ends turned up, the prow (``head`` = 1 outward,
    -1 inward) a puma's head."""
    L = length / 2.0

    def seg(a, c, y0, y1, hw, col, **kw):
        lo, hi = sorted((xc + head * a, xc + head * c))
        return reed(h, lo, hi, y0, y1, zc - hw, zc + hw, col, **kw)
    seg(-L + 7.0, L - 7.0, 0.0, y, w - 0.8, SOAKED)
    seg(-L + 5.0, L - 5.0, y, y + 1.7, w, colour)
    for sz in (-1, 1):
        lo, hi = sorted((xc - L + 5.0, xc + L - 5.0))
        reed(h, lo, hi, y + 1.7, y + 2.9, *sorted((zc + sz * w, zc + sz * (w - 1.2))), GOLD_LIGHT)
    for s in (-1, 1):
        seg(s * (L - 5.0), s * (L - 2.6), y + 0.7, y + 3.4, w - 1.0, colour)
        seg(s * (L - 2.6), s * (L - 0.4), y + 1.8, y + 5.2, w - 1.8, GOLD_LIGHT)
        seg(s * (L - 0.4), s * (L + 1.2), y + 3.4, y + 7.0, w - 2.5, GOLD_PALE)
    for a in (-L + 9.0, 0.0, L - 9.0):
        lo, hi = sorted((xc + head * (a - 0.35), xc + head * (a + 0.35)))
        for sz in (-1, 1):
            hbox(h, lo, hi, y + 0.1, y + 2.95, *sorted((zc + sz * w, zc + sz * (w + 0.14))), trim,
                 collide=False)
    return y + 1.7


# =================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Isla del Mercado", 74.0)
    b.intro = ["Lago Totora -- two villages woven out of reeds, afloat four thousand metres up.",
               "Muster in the boat halls; the flags are on the altar decks between the wings of "
               "the two great reed condors. Walk up a wing, the tail, or out of the bird's belly.",
               "The drowned temple's way runs dry under the lake from the market to the well "
               "inside each condor. Mind the frogs -- they are only looking."]
    b.extra.update({"accent": "#ffc93c", "weather": "pollen"})
    _lake(b)
    _isle(b)
    _temple(b)
    _pontoon(b)
    for h in halves(b):
        _hall(b, h)
        _terraces(b, h)
        _street(b, h)
        _yard(b, h)
        _causeway(b, h)
        _moon(b, h)
        _ruins(b, h)
        _water_gate(b, h)
        _boat_road(b, h)
        _fish_house(b, h)
        _islet(b, h)
        _highline(b, h)
        _under(b, h)
        _village(b, h)
        _condor(b, h)
        _belly(b, h)
        _altar(b, h)
        _village_life(b, h)
        _lagoon(b, h)
        _fiesta(b, h)
    _nave(b)
    _edge(b)
    _pitch(b)
    _far(b)
    _rigs(b)
    _landmarks(b)


# ==================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    """Everything that moves, and belongs to nobody's house in particular."""
    hx, hz = HALF
    b.rig("totora_peaks", 0.0, 0.0, 0.0)
    b.rig("totora_storm", 0.0, 0.0, 0.0)
    b.rig("totora_glints", 0.0, WATER, 0.0, hx=hx, hz=hz)
    b.rig("totora_race", 0.0, WATER, 0.0, hx=346.0, hz=242.0, corner=70.0)
    b.rig("totora_ferry", 0.0, WATER, 284.0, span=430.0)
    b.rig("totora_condors", 0.0, 84.0, 20.0, r=150.0, n=3)
    b.rig("totora_fireworks", 0.0, 0.0, 0.0, red_p=[-FLAG_X, 34.0, 0.0], blue_p=[FLAG_X, 34.0, 0.0])
    b.rig("totora_ripples", 0.0, WATER, 0.0)
    b.rig("totora_sway", 0.0, 0.0, 0.0, hx=hx, hz=hz)
    # the cloths over the canyon street
    b.rig("totora_sails", 0.0, 19.2, 0.0, w=18.4, strips=[[round(z + b.oz, 2), k] for k, z in enumerate((31.0, 41.0, 51.0, 57.6))])
    b.rig("totora_bunting", -28.6, 17.4, 16.6, q=[-7.6, 17.2, 24.2], seed=8.0)
    b.rig("totora_bunting", 28.6, 17.4, 16.6, q=[7.6, 17.2, 24.2], seed=9.0)
    b.rig("totora_bunting", -28.4, 17.8, -14.0, q=[28.4, 17.8, -14.0], seed=10.0)
    b.rig("totora_bunting", -28.4, 17.8, 13.0, q=[28.4, 17.8, 13.0], seed=11.0)
    for h in halves(b):
        # flamingos in both corners, and a few by the moon pool
        b.rig("totora_flock", h.x(250.0), 0.45, -170.0, area=_placed(b, h.r(206.0, 290.0, -204.0, -142.0)), n=9, seed=h.sx * 3.0)
        b.rig("totora_flock", h.x(238.0), 0.45, 160.0, area=_placed(b, h.r(206.0, 286.0, 124.0, 198.0)), n=6, seed=h.sx * 5.0 + 1.0)
        b.rig("totora_ducks", h.x(152.0), WATER, 58.0, rx=20.0, rz=9.0, seed=h.sx + 2.0)
        b.rig("totora_ducks", h.x(150.0), WATER, -152.0, rx=26.0, rz=14.0, seed=h.sx + 5.0)
        b.rig("totora_padfrogs", h.x(222.0), WATER, -168.0, seed=h.sx + 1.0,
              spots=[b.at(h.x(222.0 + math.cos(i * 2.4 + 222.0) * (2.0 + 2.6 * i)), WATER + 0.1, -168.0 + math.sin(i * 2.4 + 222.0) * (2.0 + 2.6 * i)) for i in range(5)])
        b.rig("totora_padfrogs", h.x(180.0), WATER, -148.0, seed=h.sx + 2.0,
              spots=[b.at(h.x(180.0 + math.cos(i * 2.4 + 180.0) * (2.0 + 2.6 * i)), WATER + 0.1, -148.0 + math.sin(i * 2.4 + 180.0) * (2.0 + 2.6 * i)) for i in range(5)])
        # boats at their moorings, going up and down
        for x, z, side, k in ((75.0, 15.4, "out", 0), (75.6, -15.0, "out", 1), (168.0, -32.0, "z+", 2), (167.6, 17.0, "z-", 3),
                              (92.0, -87.6, "in", 4), (58.0, 112.0, "z+", 6)):
            a_boat(h, x, z, side, k)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the plaza"), (0, 40, "the canyon street"), (0, 144, "the drowned temple"),
                       (0, -44, "the boat yard"), (0, -178, "the football stand")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG_X, 0.0, "the %s condor" % team)
        for x, z, name in ((148, 98, "the water gate"), (149, -110, "the fish house"),
                           (118, 4, "the llama islet"), (118, 56, "the wind tower"),
                           (185, 56, "the fish tower"), (185, -56, "the llama tower"), (118, -45, "the crystal pool"),
                           (109, 144, "the frog court"), (160, 156, "the moon pool"), (84, -47, "the heron's nest"),
                           (28, -114, "the potato gardens"), (45, 0, "the boat hall"), (190, 0, "the square"),
                           (260, 73, "the school"), (260, -73, "the radio"), (258, -168, "the woven saucer"),
                           (27, -146, "the dance floors")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-160.0, 44.0, -96.0, -226.0, 22.0, 10.0)
    b.camera(0.0, 34.0, 62.0, 0.0, 16.0, 150.0)
    b.camera(64.0, 30.0, -96.0, -6.0, 12.0, -10.0)
    b.camera(-118.0, -11.0, 6.0, -118.0, -12.0, -44.0)
    b.camera(150.0, 40.0, 110.0, 240.0, 22.0, 0.0)


# ==================================================================== lake
def _deep(b):
    """Every shaft that goes down through the lake bed: the stairs, and the
    panes the temple is lit by."""
    out = []
    for h in halves(b):
        out += [h.r(SLOT[0], SLOT_CUT, -SLOT[2], SLOT[2]), h.r(WELL_CUT, WELL_X[1], -5.0, 5.0),
                h.r(107.0, ISLET_STAIR[1], ISLET_STAIR[2], ISLET_STAIR[3]), h.r(*POOL)]
        out += [h.r(a, c, -4.0, 4.0) for a, c in SKY_PANES]
    out.append(rect(-5.0, 5.0, 134.0, 158.0))
    return out


def _lake(b: kit.RelayArea) -> None:
    """The bed, the water over it, the glass let into it."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    kit.ground(b, GROUND, soil=TEMPLE_DARK, holes=_deep(b), material="")
    dry = []
    for h in halves(b):
        dry += [h.r(SLOT[0], SLOT_CUT, -SLOT[2], SLOT[2]), h.r(WELL_CUT, WELL_X[1], -5.0, 5.0),
                h.r(110.0, ISLET_STAIR[1], ISLET_STAIR[2], ISLET_STAIR[3]), h.r(*POOL)]
    dry.append(rect(-5.0, 5.0, 128.0, 160.0))
    for piece in carve(rect(-hx - m, hx + m, -hz - m, hz + m), dry):
        _sheet(b, piece, SAPPHIRE, 0.5)
    _shallows(b)
    for h in halves(b):
        _sheet(b, h.r(*POOL), TURQ_WATER, 0.34)
        for a, c in SKY_PANES:
            _pane(h, a, c, -4.0, 4.0)
        # the crystal pool: old glass in bronze, ten to a pane
        x0, x1, z0, z1 = POOL
        for i in range(4):
            for j in range(3):
                _pane(h, x0 + 10.0 * i + 0.5, x0 + 10.0 * i + 9.5, z0 + 10.0 * j + 0.5,
                      z0 + 10.0 * j + 9.5, ring=False)
        for i in range(5):
            xx = x0 + 10.0 * i
            a, c = max(x0, xx - 0.5), min(x1, xx + 0.5)
            hbox(h, a, c, -1.2, 0.12, z0, z1, "#8a6a2c", material="metal")
        for j in range(4):
            zz = z0 + 10.0 * j
            for i in range(4):
                hbox(h, x0 + 10.0 * i + 0.5, x0 + 10.0 * i + 9.5, -1.2, 0.12, max(z0, zz - 0.5),
                     min(z1, zz + 0.5), "#8a6a2c", material="metal")


def _sheet(b, area, colour, alpha):
    """The lake's surface: as thin as it can be, so that where two sheets
    meet there is no seam to see."""
    x0, x1, z0, z1 = area
    b.box([(x0 + x1) / 2.0, WATER - 0.01, (z0 + z1) / 2.0], [x1 - x0, 0.02, z1 - z0], colour,
          collide=False, material="glass", alpha=alpha)


def _shores():
    """Everything that stands in the lake, as distances from the middle:
    the nearer to one of these, the shallower it looks."""
    out = [(0.0, hx, z0, z1) for z0, z1, hx in SHORE_BANDS]
    hx, hz, _top = _tier(0)
    out += [(0.0, hx, TEMPLE_Z - hz, TEMPLE_Z + hz), (0.0, 6.0, -196.0, -80.0), (0.0, 42.0, -194.0, -157.0), (0.0, 8.0, 76.0, 96.0)]
    out += [(x0, 316.0, z0, z1) for z0, z1, x0, x1 in RIM_BANDS]
    out += [(104.0, 130.0, 92.0, 104.0), (166.0, 200.0, 92.0, 104.0), (53.0, 93.0, 137.0, 151.0), (93.0, 126.0, 126.0, 162.0),
            (104.0, 118.0, 104.0, 126.0), (130.0, 166.0, 80.0, 116.0), (100.0, 142.0, -18.0, 26.0), (112.0, 124.0, 50.0, 62.0),
            (12.0, 42.0, -128.0, -100.0), (80.0, 131.0, -129.0, -93.0), (129.0, 169.0, -129.0, -91.0), (78.0, 90.0, -80.0, -41.0),
            (46.0, 78.0, -116.0, -108.0), (168.0, 222.0, -116.0, -94.0), (14.0, 40.0, -158.0, -134.0),
            (249.0, 267.0, -177.0, -159.0), (149.0, 171.0, 145.0, 167.0), (74.0, 92.0, 66.0, 84.0), (146.0, 164.0, 24.0, 40.0),
            (146.0, 164.0, -56.0, -40.0), (60.0, 76.0, -98.0, -84.0)]
    return out


# the shades of its bed: colour, how thick it lies, how far out it goes
BED = (("#c4ffd6", 0.4, 5.0), ("#5cdadc", 0.27, 14.0), ("#2f9fe2", 0.13, 28.0))


def _shallows(b) -> None:
    """How deep the lake looks is how pale its bed is: sand close round
    everything that stands in it, then green, then turquoise, then the blue.
    Worked out square by square from how far off the nearest shore is; each
    shade runs on under the paler ones that lie on top of it, so a few big
    plates do for the lot."""
    shores = _shores()
    nx, nz = 40, 56
    w, d = HALF[0] / nx, 2.0 * HALF[1] / nz
    off = {}
    for i in range(nx):
        for j in range(nz):
            x, z = (i + 0.5) * w, -HALF[1] + (j + 0.5) * d
            off[i, j] = min(math.hypot(max(r[0] - x, 0.0, x - r[1]), max(r[2] - z, 0.0, z - r[3])) for r in shores) + \
                2.0 * math.sin(x * 0.085 + 1.0) * math.cos(z * 0.07 + 0.4)
    holes = _deep(b)
    for colour, top, far in BED:
        left = {q for q, v in off.items() if v < far}
        while left:
            # the biggest rectangle that starts at the first square left
            i, j = min(left, key=lambda q: (q[1], q[0]))
            best = (0, i, j)
            i1, widest = i, nx
            for j1 in range(j, nz):
                i1 = i
                while i1 + 1 < nx and i1 + 1 - i < widest and (i1 + 1, j1) in left:
                    i1 += 1
                if (i, j1) not in left:
                    break
                widest = i1 - i + 1
                if widest * (j1 - j + 1) > best[0]:
                    best = (widest * (j1 - j + 1), i1, j1)
            _n, i1, j1 = best
            left -= {(p, q) for p in range(i, i1 + 1) for q in range(j, j1 + 1)}
            for h in halves(b):
                for piece in carve(h.r(i * w, (i1 + 1) * w, -HALF[1] + j * d, -HALF[1] + (j1 + 1) * d), holes):
                    slab(b, piece, top, top, colour, studs=True, collide=False)


def _pane(h, x0, x1, z0, z1, ring=True):
    """A pane of old glass let into the lake bed: solid underfoot, clear as
    air, the temple lit up below it."""
    hbox(h, x0, x1, -0.6, 0.0, z0, z1, "#c8fff4", material="glass", alpha=0.22)
    if ring:
        for a, c, e, f in ((x0 - 0.8, x1 + 0.8, z0 - 0.8, z0), (x0 - 0.8, x1 + 0.8, z1, z1 + 0.8),
                           (x0 - 0.8, x0, z0, z1), (x1, x1 + 0.8, z0, z1)):
            hbox(h, a, c, 0.0, 0.14, e, f, AQUA, material="neon", collide=False)


# ==================================================================== isle
SHORE_BANDS = ((-80.0, -72.0, 34.0), (-72.0, -60.0, 50.0), (-60.0, -26.0, 64.0), (-26.0, 24.0, 72.0),
               (24.0, 50.0, 66.0), (50.0, 66.0, 56.0), (66.0, 76.0, 30.0))
YARD_BANDS = ((-74.0, -66.0, 26.0), (-66.0, -24.0, 58.0), (-24.0, 22.0, 67.0), (22.0, 48.0, 61.0),
              (48.0, 63.0, 51.0), (63.0, 71.0, 22.0))
PLAZA_BANDS = ((-20.0, 22.0, 62.0), (22.0, 46.0, 57.0), (46.0, 62.0, 47.0))


def _isle(b: kit.RelayArea) -> None:
    """The Isla del Mercado: the rock itself, stepping up out of the lake,
    and the plaza on it with the two stairs down to the temple."""
    cut = [h.r(SLOT[0], SLOT_CUT, -SLOT[2], SLOT[2]) for h in halves(b)]
    top = [h.r(SLOT[0], SLOT[1], -SLOT[2], SLOT[2]) for h in halves(b)]
    for bands, y0, y1, c, holes in ((SHORE_BANDS, 0.0, SHORE, ROCK_DARK, cut),
                                    (YARD_BANDS, SHORE, YARD, EARTH, cut),
                                    (PLAZA_BANDS, YARD, PLAZA, ROCK_PALE, top)):
        for z0, z1, hx in bands:
            for piece in carve(rect(-hx, hx, z0, z1), holes):
                slab(b, piece, y1, y1 - y0, c, studs=True)
    # the plaza's paving, and a border of red stone round the stairs
    rails = [h.r(SLOT[0] - 1.0, SLOT[1], -SLOT[2] - 1.2, SLOT[2] + 1.2) for h in halves(b)]
    paved(b, rect(-28.0, 28.0, -20.0, 24.0), PLAZA, rails, size=8.0)
    paved(b, rect(-7.0, 7.0, 24.0, 62.0), PLAZA, (), size=7.0, seed=1)
    for h in halves(b):
        paved(b, h.r(30.0, 60.0, 16.0, 24.0), PLAZA, (), size=8.0, seed=2)
        # the stair down: from either side of the sun stone, out and under
        # the hall to the temple's floor
        hstair_x(h, SLOT[0], STAIR_X, -SLOT[2], SLOT[2], PLAZA, TF, TEMPLE, fill=TF, lights=AQUA,
                 rise=1.56)
        for sz in (-1, 1):
            zlo, zhi = sorted((sz * SLOT[2], sz * (SLOT[2] + 1.2)))
            rail(h, SLOT[0], SLOT[1], zlo, zhi, PLAZA, 2.4, ROCK_PALE)
            rail(h, SLOT[0] - 0.4, SLOT[1], zlo - 0.2, zhi + 0.2, PLAZA + 2.4, 0.5, ROCK_LIGHT)
            hpanel(h, 16.5, PLAZA + 1.3, sz * (SLOT[2] + 1.2), 22.0, 1.8, "z+" if sz > 0 else "z-", TEMPLE_PALE,
                   "totora_frieze")
            # the walls of the shaft, below the rock
            hbox(h, SLOT[0], STAIR_X, TF, CEIL, *sorted((sz * SLOT[2], sz * (SLOT[2] + 1.0))),
                 TEMPLE_DARK)
            # a lamp at the head of the stair, for the way down
            x = SLOT[0] + 0.6
            hbox(h, x - 0.6, x + 0.6, PLAZA + 2.9, PLAZA + 5.0, zlo, zhi, ROCK_LIGHT)
            hbox(h, x - 0.45, x + 0.45, PLAZA + 5.0, PLAZA + 6.2, zlo + 0.15, zhi - 0.15, AQUA, material="neon",
                 collide=False)
    # the sun stone between the two stairs
    b.cyl([0.0, PLAZA + 0.09, 0.0], [9.4, 0.1, 9.4], "#d8472a", collide=False)
    b.cyl([0.0, PLAZA + 0.15, 0.0], [8.6, 0.1, 8.6], "#e8b23a", collide=False)
    coat(b.box([0.0, PLAZA + 0.23, 0.0], [6.0, 0.08, 6.0], "#f6d36a", collide=False), "totora_sun")
    _market_gate(b)


def _market_gate(b: kit.RelayArea) -> None:
    """The gate over the canyon street, the market's name on it."""
    for h in halves(b):
        for k in range(2):
            coat(hbox(h, 7.0, 9.6, T1 + 4.2 * k, T1 + 4.2 * (k + 1), 24.4, 27.0, (ROCK, ROCK_LIGHT)[k]), "totora_stone%d" % (1 + k))
        hbox(h, 6.6, 10.0, 16.6, 17.4, 24.0, 27.4, ROCK_PALE)
        # a condor on each post, woven, wings half out
        for x0, x1, y0, y1, z0, z1, c in ((7.6, 9.0, 21.0, 23.2, 24.9, 26.5, BLACK), (7.8, 8.8, 23.2, 24.2, 24.5, 25.9, "#e07a5c"),
                                          (7.4, 9.2, 22.6, 23.4, 24.6, 26.8, WHITE)):
            hbox(h, x0, x1, y0, y1, z0, z1, c, collide=False)
        for s in (-1, 1):
            coat(h.box(8.3 + s * 1.7, 22.6, 25.8, 2.6, 0.4, 1.8, BLACK, r=[0.0, 0.0, s * 0.5], collide=False),
                 "totora_feather")
    box(b, -10.4, 10.4, 17.4, 20.6, 24.2, 27.2, SIGN_RED, studs=True)
    box(b, -11.2, 11.2, 20.6, 21.4, 23.8, 27.6, ROCK_PALE, studs=True)
    kit.board_letters(b, 0.0, 19.0, 24.2, "MERCADO", 2.6, SIGN_RED, YELLOW, facing="z-", solid=False, depth=0.14)
    kit.board_letters(b, 0.0, 19.0, 27.2, "TEMPLO", 2.6, SIGN_RED, YELLOW, facing="z+", solid=False, depth=0.14)


def _terraces(b, h: Half) -> None:
    """The market's terraces, one on another behind the plaza, split by the
    canyon street that runs through to the temple's causeway."""
    x = 7.0
    masonry(h, x, 56.0, PLAZA, T1, 24.0, 46.0, ROCK, sides=("z-", "out", "in", "z+"),
            skip=(("z-", 12.0, 22.0), ("out", 27.0, 35.0), ("z+", x, 46.0)))
    masonry(h, x, 46.0, PLAZA, T1, 46.0, 61.0, ROCK, sides=("out", "in", "z+"))
    masonry(h, x, 50.0, T1, T2, 38.0, 46.0, ROCK_LIGHT, sides=("z-", "out", "in", "z+"),
            skip=(("z-", 30.0, 40.0), ("z+", x, 42.0)))
    masonry(h, x, 42.0, T1, T2, 46.0, 60.0, ROCK_LIGHT, sides=("out", "in", "z+"))
    masonry(h, x, 40.0, T2, T3, 48.0, 59.0, ROCK, sides=("z-", "out", "in", "z+"),
            skip=(("z-", 12.0, 22.0),))
    paved(b, h.r(x, 56.0, 24.0, 38.0), T1, [h.r(30.0, 40.0, 33.2, 38.0), h.r(x, 9.6, 24.0, 27.0)], seed=0)
    paved(b, h.r(x, 50.0, 38.0, 48.0), T2, [h.r(12.0, 22.0, 43.2, 48.0)], seed=1)
    paved(b, h.r(x, 40.0, 48.0, 59.0), T3, (), size=7.0, seed=2)
    hstair_z(h, 19.2, 24.0, 12.0, 22.0, PLAZA, T1, ROCK_PALE, rise=1.05, studs=True)
    hstair_z(h, 33.2, 38.0, 30.0, 40.0, T1, T2, ROCK_PALE, rise=1.05, studs=True)
    hstair_z(h, 43.2, 48.0, 12.0, 22.0, T2, T3, ROCK_PALE, rise=1.05, studs=True)
    hstair_x(h, 56.0, 66.0, 27.0, 35.0, T1, SHORE, ROCK_PALE, studs=True)
    _market(b, h)


def _market(b, h: Half) -> None:
    """What the terraces are for."""
    # ---- on the plaza: pipes by the hall, boats and hats with their backs to the yard
    stall(h, 25.0, 21.4, PLAZA, TURQ, "pipes", w=4.6, side="z-", name="ZAMPONAS")
    vendor(h, 25.0, 23.0, PLAZA, "z-", 1.1, job="pipes")
    stall(h, 21.0, -16.4, PLAZA, PINK, "hats", w=8.0, side="z+", name="SOMBREROS")
    vendor(h, 21.0, -18.2, PLAZA, "z+", 2.3)
    stall(h, 10.6, -16.4, PLAZA, YELLOW, "boats", w=6.0, side="z+", name="BARQUITOS")
    vendor(h, 10.6, -18.2, PLAZA, "z+", 3.7, job="weave")
    # the frog fountain in the terrace's foot
    hbox(h, 7.4, 11.7, PLAZA, PLAZA + 1.5, 21.4, 22.0, TEMPLE_LIGHT, studs=True)
    for a, c in ((7.4, 8.0), (11.1, 11.7)):
        hbox(h, a, c, PLAZA, PLAZA + 1.5, 22.0, 24.0, TEMPLE_LIGHT, studs=True)
    hbox(h, 8.0, 11.1, PLAZA, PLAZA + 1.05, 22.0, 24.0, TURQ_WATER, material="glass", alpha=0.8)
    for x0, x1, y0, y1, d, c in ((8.4, 10.7, 6.9, 8.0, 0.9, JADE), (8.2, 9.2, 8.0, 8.7, 0.7, JADE), (9.9, 10.9, 8.0, 8.7, 0.7, JADE)):
        hbox(h, x0, x1, y0, y1, 24.0 - d, 24.0, c, collide=y1 <= T1)
    for x in (8.7, 10.4):
        hpanel(h, x, 8.4, 23.3, 0.5, 0.45, "z-", YELLOW, material="neon", d=0.08)
    b.rig("totora_spout", h.x(9.55), 7.3, 23.0, yaw=math.pi, reach=1.0, fall=1.1, w=0.7)
    # ---- T1: cloth, potatoes, the noticeboard
    stall(h, 25.0, 35.6, T1, ORANGE, "cloth", w=8.0, side="z-", name="AGUAYOS")
    vendor(h, 25.0, 37.2, T1, "z-", 4.9, job="weave")
    stall(h, 46.4, 35.6, T1, LIME, "potato", w=9.0, side="z-", name="PAPAS 4000")
    vendor(h, 46.4, 37.2, T1, "z-", 5.3)
    for a, c in ((23.6, 34.0), (41.0, 54.6)):
        rail(h, a, c, 24.2, 25.3, T1, 2.2, ROCK_PALE, studs=True)
    for sx_, dec in ((0.0, "totora_frogposter"), (4.2, "totora_raceposter")):
        hpanel(h, 11.0 + sx_, T1 + 1.75, 38.0, 3.6, 2.5, "z-", "#fff4d0", dec, d=0.18)
    # bundles and baskets, for somebody to crouch behind
    for x, z, c in ((52.6, 29.0, ORANGE), (54.2, 31.6, "#6a2a8a"), (18.0, 33.8, YELLOW), (20.0, 35.4, PINK)):
        if not (x > 55.0 and 26.0 < z < 36.0):
            basket(h, x, z, T1, c)
    quenua(h, 53.2, 40.8, T1, 1.0, k=1)
    for k, (dx, dz) in enumerate(((-2.0, 1.4), (1.6, 2.2), (0.4, -2.6))):
        ichu(h, 53.2 + dx, 40.8 + dz, T1, 0.8, k)
    # ---- T2: the comedor, the players, the pipes' cousin
    for x, z in ((46.6, 41.0), (45.2, 44.6)):
        hbox(h, x - 1.5, x + 1.5, T2, T2 + 1.9, z - 1.1, z + 1.1, WOOD, studs=True)
        coat(hbox(h, x - 1.6, x + 1.6, T2 + 1.9, T2 + 2.05, z - 1.2, z + 1.2, WHITE, collide=False), AGUAYO[1])
    hpanel(h, 40.0, T2 + 1.5, 52.4, 3.0, 2.2, "out", "#5d3a20", "totora_menu", d=0.2)
    b.rig("totora_diner", h.x(46.6), T2, 41.0, yaw=0.0, seed=1.0 + h.sx)
    solar_lamp(h, 41.0, 39.4, T2, "z-")
    solar_lamp(h, 10.0, 28.6, T1, "z-")
    # cantuta in a trough, along the drop to the street
    for lvl, z0, z1 in ((T1, 28.4, 37.0), (T2, 39.0, 43.0), (T3, 49.0, 58.0)):
        hbox(h, 7.0, 8.6, lvl, lvl + 1.5, z0, z1, ROCK_DARK, studs=True)
        n = int((z1 - z0) / 1.5)
        for k in range(n):
            zc = z0 + 0.8 + (z1 - z0 - 1.2) * k / max(1, n - 1)
            h.box(7.8 + 0.3 * (k % 2), lvl + 2.1, zc, 1.0, 1.4, 1.0, (GREEN_DARK, "#5aa03a")[k % 2], collide=False,
                  r=[0.1, 0.4 * k, 0.1])
            h.box(7.6 + 0.3 * (k % 3), lvl + 2.95, zc + 0.2, 0.4, 0.8, 0.4, (CRIMSON, YELLOW, PINK)[k % 3], collide=False,
                  r=[0.3, 0.2 * k, 0.2])
    # ---- T3: the gate to the bridge, the panels, the lookout
    for za, zb, y0 in ((47.8, 50.4, T2), (59.0, 61.0, T1)):
        foot = y0 if za < 48.0 else T1
        for k in range(3):
            a, c = foot + (24.6 - foot) * k / 3.0, foot + (24.6 - foot) * (k + 1) / 3.0
            coat(hbox(h, 36.0, 39.4, a, c, za, zb, (ROCK_LIGHT, ROCK, "#cdb792")[k]), "totora_stone%d" % (1 + k))
    hbox(h, 35.2, 40.2, 24.6, 27.4, 47.0, 61.8, ROCK_PALE, studs=True)
    hbox(h, 36.2, 39.2, 27.4, 29.0, 51.4, 57.4, "#e8b23a", studs=True)
    for side, xx in (("in", 35.2), ("out", 40.2)):
        hpanel(h, xx, 26.0, 54.4, 14.0, 2.2, side, TEMPLE_PALE, "totora_frieze")
    for k in range(2):
        x = 13.4 + 8.0 * k
        hbox(h, x - 0.4, x + 0.4, T3, T3 + 1.7, 55.6, 56.4, "#8a98a8", material="metal")
        h.box(x, T3 + 2.4, 56.0, 6.6, 0.3, 4.4, "#17357a", r=[-0.45, 0.0, 0.0], collide=False, decal="")
        coat(h.box(x, T3 + 2.58, 55.93, 6.3, 0.1, 4.1, "#17357a", r=[-0.45, 0.0, 0.0], collide=False), "totora_solar")
        hbox(h, x - 3.2, x + 3.2, T3, T3 + 1.2, 57.2, 58.4, ROCK_DARK, studs=True)
    rail(h, 24.0, 35.0, 48.2, 49.2, T3, 2.0, ROCK_PALE, studs=True)


def _street(b, h: Half) -> None:
    """The canyon street: cloths over it from terrace to terrace, more hung
    down its walls, and what will not fit on the stalls."""
    for k, (z, lvl) in enumerate(((31.0, T1), (41.0, T2), (51.0, T3), (57.6, T3))):
        pole(h, 9.2, lvl, 19.6, z, 0.6, WOOD_DARK)
        del k
    for k, (z, y, w, hgt) in enumerate(((29.6, 6.7, 3.4, 2.4), (34.4, 6.7, 3.4, 2.4), (42.0, 8.4, 4.4, 5.0),
                                        (48.4, 8.6, 4.0, 5.6), (55.0, 9.4, 4.8, 7.0))):
        cloth(h, 7.0, y, z, w, hgt, "in", k + (0 if h.sx < 0 else 3))
    for x, z, s in ((5.3, 31.6, 2.6), (5.4, 45.6, 2.8), (5.2, 58.2, 2.4)):
        crate(h, x, z, PLAZA, s)
        h.box(x, PLAZA + s + 0.4, z, s * 0.8, 0.8, s * 0.8, (ORANGE, LIME, PINK)[int(z) % 3], collide=False, r=[0.0, 0.3, 0.0])
    basket(h, 5.6, 35.0, PLAZA, YELLOW)
    basket(h, 5.4, 52.4, PLAZA, PURPLE)


def _hall(b, h: Half) -> None:
    """A boat hall: timber and matting under a great vault of thatch, a new
    boat hung in the rafters, the slipway down into the team's own water."""
    x0, x1, hz = HALL
    y0, top = PLAZA, 17.2
    with coated(b, "totora_mat"):
        holed_wall(b, "z", h.x(x1 - 1.0), 2.0, -hz, hz, y0, top, GOLD_LIGHT,
                   holes=[(-8.0, 8.0, y0 - 1.0, 16.0)])
        holed_wall(b, "z", h.x(x0 + 1.0), 2.0, -hz, hz, y0, top, GOLD_LIGHT,
                   holes=[(7.5, 13.5, y0 - 1.0, 14.4), (-13.5, -7.5, y0 - 1.0, 14.4)])
        lo, hi = h.xs(x0 + 2.0, x1 - 2.0)
        d0, d1 = h.xs(46.0, 54.0)
        e0, e1 = h.xs(34.0, 42.0)
        holed_wall(b, "x", hz - 1.0, 2.0, lo, hi, y0, top, GOLD_LIGHT, holes=[(d0, d1, y0 - 1.0, 14.4)])
        holed_wall(b, "x", -hz + 1.0, 2.0, lo, hi, y0, top, GOLD_LIGHT, holes=[(e0, e1, y0 - 1.0, 14.4)])
    # the vault: five courses of thatch stepping in to a flat ridge
    arc = ((18.4, 17.2), (17.0, 19.0), (14.4, 20.8), (10.8, 22.5), (6.6, 24.0))
    tones = (STRAW, GOLD_DEEP, GOLD, GOLD_LIGHT, GOLD)
    ridge = 25.4
    for k, (w, y) in enumerate(arc):
        yb = arc[k + 1][1] if k + 1 < len(arc) else ridge
        xa, xb = x0 - 1.4, x1 + 3.0
        xm = (xa + xb) / 2.0
        if k + 1 < len(arc):
            inner = arc[k + 1][0] - 0.8
            for sz in (-1, 1):
                for a, c in ((xa, xm), (xm, xb)):
                    reed(h, a, c, y, yb, *sorted((sz * inner, sz * w)), tones[k], decal="totora_thatch")
            for a, c in ((x0, x0 + 2.0), (x1 - 2.0, x1)):
                coat(hbox(h, a, c, y, yb, -inner, inner, GOLD_LIGHT), "totora_mat")
        else:
            for a, c in ((xa, xm), (xm, xb)):
                reed(h, a, c, y, yb, -w, w, tones[k], decal="totora_thatch")
    # the ridge pole, crossed ends carved into pumas' ears, and the team's banner on the gable
    hbox(h, x0 - 2.4, x1 + 4.2, ridge, ridge + 0.9, -0.8, 0.8, WOOD_DARK)
    for sz in (-1, 1):
        h.box(x1 + 3.6, ridge + 1.2, sz * 1.5, 0.7, 4.0, 1.0, WOOD, r=[sz * 0.6, 0.0, 0.0], collide=False)
    hpanel(h, x1, 20.6, 0.0, 12.0, 5.6, "out", h.colour, "banner_%s" % h.team, d=0.2)
    hpanel(h, x0, 20.4, 0.0, 9.0, 5.0, "in", GOLD_PALE, "totora_sun", d=0.2)
    # posts and tie beams, and the boat they carry
    for x in (x0 + 2.6, 45.0, x1 - 2.6):
        for sz in (-1, 1):
            pole(h, x, y0, top, sz * (hz - 2.7), 1.2, WOOD)
            hpanel(h, x - 0.6, y0 + 7.4, sz * (hz - 2.7), 0.9, 4.0, "in", CLOTH[int(x) % 7], AGUAYO[int(x) % 3], d=0.1)
        hbox(h, x - 0.5, x + 0.5, top - 0.2, top + 0.9, -hz + 2.0, hz - 2.0, WOOD)
        for sz in (-1, 1):
            hbox(h, x - 0.08, x + 0.08, top - 2.2, top - 0.2, sz * 5.0 - 0.08, sz * 5.0 + 0.08, WOOD_DARK, collide=False)
            hbox(h, x - 0.6, x + 0.6, top - 3.5, top - 2.2, sz * 5.0 - 0.6, sz * 5.0 + 0.6, LAMP, material="neon", collide=False)
            hbox(h, x - 0.75, x + 0.75, top - 2.25, top - 2.0, sz * 5.0 - 0.75, sz * 5.0 + 0.75, WOOD_DARK, collide=False)
    for a, c, y1, w, tone in ((33.4, 36.4, 21.0, 1.5, GOLD_PALE), (36.4, 39.6, 19.9, 2.2, GOLD_LIGHT), (39.6, 51.4, 19.5, 2.7, GOLD),
                              (51.4, 54.4, 19.9, 2.2, GOLD_LIGHT), (54.4, 57.2, 21.2, 1.5, GOLD_PALE)):
        reed(h, a, c, top + 0.9, y1, -w, w, tone, studs=False, collide=False)
    for x in (41.0, 45.6, 50.0):
        hbox(h, x - 0.3, x + 0.3, top + 0.95, 19.6, -2.84, 2.84, h.colour, collide=False)
    for i in range(4):
        for j in (-1, 1):
            b.muster(h.team, h.x(33.5 + 7.6 * i), y0, j * 8.4, h.yaw_out, size=6.4)
    h.sign(x1 - 2.36, 15.0 + 1.4, 0.0, 12.0, 3.0, "sign_%s" % h.team, "x+" if h.sx < 0 else "x+")
    # the slipway
    for sz in (-1, 1):
        rail(h, 62.0, 71.0, *sorted((sz * 9.6, sz * 10.8)), SHORE, 3.4, WOOD)
        reed(h, 61.8, 71.2, SHORE + 3.4, SHORE + 4.0, *sorted((sz * 9.4, sz * 11.0)), GOLD_LIGHT)
    for k, x in enumerate((62.0, 64.5)):
        hbox(h, x, x + 2.5, YARD, YARD + 0.12, -9.4, 9.4, (WOOD_LIGHT, "#a5713f")[k], collide=False, decal="")
    _hall_life(b, h)


def _hall_life(b, h: Half) -> None:
    """The boat hall inside: mats down, the tools up on the walls, benches,
    what is left of last week's reeds."""
    y = PLAZA
    for (a, c, e, f), i, j in cells((30.0, 60.0, -14.0, 14.0), 7.5):
        coat(hbox(h, a, c, y, y + 0.07, e, f, MATS[(i * 3 + j) % 4], collide=False),
             "totora_reed" if (i + j) % 2 else "totora_reedz")
    for sz, spans in ((1, ((33.6, 44.0),)), (-1, ((43.6, 56.4),))):
        z0, z1 = sorted((sz * 12.7, sz * 14.0))
        for a, c in spans:
            hbox(h, a, c, y, y + 1.5, z0, z1, WOOD, studs=True)
            for k in range(3):
                u = a + (c - a) * (k + 0.5) / 3.0
                coat(hbox(h, u - 1.4, u + 1.4, y + 1.5, y + 1.8, z0 + 0.1, z1 - 0.1, CLOTH[(k * 2 + (sz > 0)) % 7]),
                     AGUAYO[k % 3])
    # tools on the wall: mallets, a saw, a coil of rope, a paddle
    for sz, x0 in ((1, 34.0), (-1, 44.0)):
        zf = sz * 14.0
        side = "z-" if sz > 0 else "z+"
        hpanel(h, x0 + 5.0, y + 7.4, zf, 10.0, 0.5, side, WOOD_DARK, d=0.2)
        for k, (dx, w, hgt, c) in enumerate(((0.8, 0.4, 2.6, WOOD_LIGHT), (2.4, 0.4, 3.0, WOOD), (4.4, 1.6, 1.6, GOLD_PALE),
                                             (6.6, 0.5, 3.6, "#ffb52e"), (8.4, 2.0, 0.7, "#c8d2dc"))):
            hpanel(h, x0 + dx, y + 7.1 - hgt / 2.0, zf, w, hgt, side, c, d=0.3)
            if k < 2:
                hpanel(h, x0 + dx, y + 7.1 - hgt, zf, 1.5, 0.8, side, WOOD_DARK, d=0.5)
            if k == 3:
                hpanel(h, x0 + dx, y + 6.9 - hgt, zf, 1.2, 1.4, side, "#ffb52e", d=0.3)
    for z, k in ((0.0, 1), (4.6, 3), (-4.6, 5)):
        hpanel(h, 30.0, y + 6.4, z, 3.0, 7.0, "out", CLOTH[k], AGUAYO[k % 3], d=0.14)


def _yard(b, h: Half) -> None:
    """The boat-builders' yard, and the two giant puma boats on the stocks,
    rearing up nose to nose over the way through."""
    zc = -44.0
    # the hull: bundle on bundle, the prow and the stern turned up
    segs = ((52.0, 56.0, 12.4, 4.4), (46.0, 52.0, 11.0, 6.0), (36.0, 46.0, 9.6, 7.0), (26.0, 36.0, 9.6, 7.0),
            (21.0, 26.0, 11.0, 6.4), (16.0, 21.0, 12.4, 5.4))
    for x0, x1, top, w in segs:
        reed(h, x0, x1, 7.4, top, zc - w, zc + w, GOLD)
        reed(h, x0, x1, 5.2, 7.4, zc - w + 1.6, zc + w - 1.6, GOLD_DEEP)
        for sz in (-1, 1):
            a, c = sorted((zc + sz * w, zc + sz * (w - 1.3)))
            gap = (38.0, 45.0) if sz > 0 else (29.0, 36.0)
            spans = [(x0, x1)]
            if x0 < gap[1] and x1 > gap[0]:
                spans = [(x0, min(x1, gap[0])), (max(x0, gap[1]), x1)]
            for u, v in spans:
                if v - u > 0.1:
                    reed(h, u, v, top, top + 1.9, a, c, GOLD_LIGHT)
            # the ropes she is bound with
            for k in range(int((x1 - x0) // 4.5) + 1):
                x = x0 + 1.4 + 4.6 * k
                if x < x1 - 0.5:
                    hbox(h, x - 0.35, x + 0.35, 7.3, top - 0.1, *sorted((zc + sz * w, zc + sz * (w + 0.16))),
                         (PINK, TURQ)[k % 2], collide=False)
    # the neck, rearing
    for x0, x1, y0, y1, w in ((9.0, 16.0, 5.2, 14.0, 4.6), (7.6, 14.0, 14.0, 19.0, 4.2),
                              (6.4, 12.0, 19.0, 23.0, 3.8)):
        reed(h, x0, x1, y0, y1, zc - w, zc + w, GOLD, studs=False)
        coat(hbox(h, x0 - 0.12, x1 + 0.12, y1 - 1.7, y1 - 0.5, zc - w - 0.12, zc + w + 0.12, h.colour, collide=False), "totora_weave")
    b.rig("totora_pumahead", h.x(7.6), 26.0, zc, yaw=h.yaw_in, team=h.team, s=1.25)
    hbox(h, 1.6, 13.0, 23.0, 34.0, zc - 5.0, zc + 5.0, "#ffffff", alpha=0.0)
    # the stocks under it
    for x in (24.0, 34.0, 44.0):
        hbox(h, x - 1.0, x + 1.0, YARD, 5.2, zc - 6.5, zc + 6.5, WOOD)
    hbox(h, 10.0, 15.0, YARD, 5.2, zc - 3.6, zc + 3.6, WOOD)
    # gangways up to her deck, one from either aisle
    hstair_z(h, -28.4, -37.0, 38.0, 45.0, YARD, 9.6, WOOD_LIGHT, fill=YARD, rise=1.25, studs=True)
    hstair_z(h, -59.6, -51.0, 29.0, 36.0, YARD, 9.6, WOOD_LIGHT, fill=YARD, rise=1.25, studs=True)
    # her mast, and a sail woven for somebody much bigger
    pole(h, 33.0, 9.6, 36.0, zc, 1.2, WOOD)
    hbox(h, 32.6, 33.4, 33.6, 34.4, zc - 8.6, zc + 8.6, WOOD_DARK)
    b.rig("totora_sail", h.x(33.0 + 0.9), 33.6, zc, yaw=h.yaw_out, w=15.6, hgt=14.0, team=h.team, seed=h.sx * 1.3)
    _yard_life(b, h)


def _yard_life(b, h: Half) -> None:
    """The yard round the boats: reeds in stacks, a hull half made, the
    crane, the people who do the work."""
    y = YARD
    # cut reeds, stacked: the best cover in the yard
    bundles(h, 17.0, -64.6, y, "x", rows=(3, 2, 1), length=9.0)
    bundles(h, 44.0, -58.4, y, "z", rows=(3, 2), length=7.6)
    bundles(h, 49.6, -28.0, y, "x", rows=(2, 1), length=8.0)
    bundles(h, 24.0, -27.4, y, "x", rows=(2, 1), length=8.0)
    for x, z, s in ((52.6, -52.0, 1.0), (55.6, -48.6, 0.8), (10.6, -27.2, 0.9), (8.6, -71.0, 0.8)):
        if x < 57.0:
            stook(h, x, z, y, s)
    # a little one on trestles, a week off being a boat
    for x in (27.0, 34.0):
        hbox(h, x - 0.5, x + 0.5, y, y + 2.0, -69.6, -64.4, WOOD, studs=True)
    reed(h, 24.0, 37.0, y + 2.0, y + 3.8, -68.8, -65.2, GOLD)
    for a, c, y1 in ((21.6, 24.0, 5.6), (37.0, 39.6, 5.6)):
        reed(h, a, c, y + 3.0, y + y1, -68.2, -65.8, GOLD_LIGHT)
    for sz in (-1, 1):
        reed(h, 24.0, 37.0, y + 3.8, y + 4.8, *sorted((-67.0 + sz * 1.8, -67.0 + sz * 1.0)), GREEN_LIGHT)
    vendor(h, 30.4, -63.0, y, "z-", 6.1, job="bind")
    vendor(h, 41.4, -65.6, y, "in", 7.7, job="mallet")
    vendor(h, 21.0, -34.4, y, "z-", 8.3, job="mallet")
    # the crane: a mast, a boom, and a bundle on the end of it
    pole(h, 51.0, y, 23.0, -61.0, 1.3, WOOD)
    hbox(h, 49.4, 52.6, y, y + 1.6, -62.6, -59.4, ROCK_DARK, studs=True)
    b.rig("totora_crane", h.x(51.0), 21.0, -61.0, yaw=(-0.6 if h.sx < 0 else 0.6) + math.pi, seed=1.0 + h.sx * 0.4)
    # crates of rope and paint
    for x, z, s, c in ((13.0, -30.4, 3.0, WOOD_LIGHT), (54.0, -33.0, 2.8, WOOD), (54.4, -36.2, 2.4, WOOD_LIGHT)):
        crate(h, x, z, y, s, c)
    for x, z, c in ((14.6, -33.6, PINK), (51.6, -34.8, TURQ), (38.4, -61.4, YELLOW)):
        h.cyl(x, y + 0.7, z, 1.8, 1.4, 1.8, "#e8e2d2")
        h.cyl(x, y + 1.44, z, 1.5, 0.1, 1.5, c, collide=False)
    kit.board_letters(b, h.x(52.0), 12.6, -16.0, "ASTILLERO", 1.9, SIGN_RED, YELLOW, facing="z-", solid=False, depth=0.14)
    # deck cargo, so there is somewhere to fight from up there
    crate(h, 27.6, -47.4, 9.6, 2.6)
    crate(h, 44.4, -40.6 - 6.0, 9.6, 2.6, WOOD)
    basket(h, 40.0, -48.8, 9.6, ORANGE)
    solar_lamp(h, 12.0, -23.0, y, "z-")


# ================================================================== temple
def _tier(k):
    """Tier ``k`` of the pyramid: half its width, half its depth, its top."""
    return 53.0 - 5.5 * k, 48.0 - 5.0 * k, 2.0 * (k + 1)


def _temple(b: kit.RelayArea) -> None:
    """The drowned temple: seven tiers out of the lake, cleft down the front
    to a chamber in its heart, and the stair in there going down."""
    cw, cz0, cz1 = 15.0, 128.0, 160.0
    room = rect(-cw, cw, cz0, cz1)
    ups = [h.r(9.5, 14.5, 142.0, 155.0) for h in halves(b)]
    for k in range(7):
        hx, hz, top = _tier(k)
        area = rect(-hx, hx, TEMPLE_Z - hz, TEMPLE_Z + hz)
        if k == 0:
            holes = [rect(-5.0, 5.0, 134.0, 150.0)]
        elif k < 6:
            holes = [room, rect(-5.0, 5.0, TEMPLE_Z - hz, cz0)]
        else:
            holes = ups
        c = (TEMPLE_DARK, TEMPLE, TEMPLE_LIGHT, TEMPLE, TEMPLE_LIGHT, TEMPLE, TEMPLE_PALE)[k]
        for piece in carve(area, holes):
            slab(b, piece, top, 2.0, c, studs=True)
        for h in halves(b):
            z0, z1 = TEMPLE_Z - hz, TEMPLE_Z + hz
            skip = (("z-", 0.0, 14.0),) if k else ()
            ashlar(h, 0.0, hx, top - 2.0, top, z0, z1, ("z-", "z+"), tones=JADES, course=2.0,
                   skip=skip, tile=9.0)
            ashlar(h, 0.0, hx, top - 2.0, top, z0, z1, ("out",), tones=JADES, course=2.0,
                   skip=(("out", 136.0, 152.0),) if k else (), tile=9.0)
    for h in halves(b):
        for k in range(1, 7):
            hx, hz, top = _tier(k)
            z = TEMPLE_Z - hz
            hbox(h, 6.4, 13.6, top - 2.0, top - 1.0, z - 2.4, z, TEMPLE_PALE, studs=True)
            hbox(h, hx, hx + 2.6, top - 2.0, top - 1.0, 137.0, 151.0, TEMPLE_PALE, studs=True)
        # up out of the chamber to the top
        hstair_z(h, 139.0, 155.0, 9.5, 14.5, 2.0, 14.0, TEMPLE_PALE, rise=1.5)
    # and down out of it to the crypt
    stair(b, "z", 134.0, 164.0, -5.0, 5.0, 2.0, TF, TEMPLE, fill=TF, lights=AQUA)
    # the shrine on top: four pillars, a roof, and the sun over it
    y = 14.0
    for h in halves(b):
        for z in (136.0, 152.0):
            h.box(6.6, y + 5.0, z, 2.4, 10.0, 2.4, TEMPLE_PALE)
            hbox(h, 5.2, 8.0, y, y + 1.2, z - 1.4, z + 1.4, "#e8b23a", studs=True)
            hbox(h, 5.2, 8.0, y + 8.8, y + 10.0, z - 1.4, z + 1.4, "#e8b23a")
    box(b, -9.0, 9.0, y + 10.0, y + 11.6, 133.6, 154.4, TEMPLE_LIGHT, studs=True)
    box(b, -7.0, 7.0, y + 11.6, y + 13.0, 136.0, 152.0, "#e8b23a", studs=True)
    box(b, -2.0, 2.0, y + 13.0, y + 15.4, 142.0, 146.0, TEMPLE_PALE)
    for h in halves(b):
        for z, side in ((133.6, "z-"), (154.4, "z+")):
            hpanel(h, 4.5, y + 10.8, z, 8.6, 1.4, side, TEMPLE_PALE, "totora_frieze")
    b.rig("totora_sundisc", 0.0, 36.6, 144.0)
    # the spur of the causeway from the market
    box(b, -8.0, 8.0, 0.0, SHORE, 76.0, 96.0, TEMPLE, studs=True)
    for h in halves(b):
        _temple_dress(b, h)


def _temple_dress(b, h: Half) -> None:
    """The temple's stone: the great frogs at its foot, the faces either side
    of the cleft, the paintings, the water still running down it."""
    # two frogs as big as houses, water coming out of them
    frog(h, 17.0, 88.0, 0.0, 2.3, "z-", TEMPLE_LIGHT)
    b.rig("totora_spout", h.x(17.0), 8.7, 81.7, yaw=math.pi, reach=4.6, fall=7.2, w=1.9)
    # a face each side, brows and nose and a mouth that disapproves
    x0, x1, z, y = 17.0, 27.0, 111.0, 8.0
    hbox(h, x0, x1, y, y + 9.0, z - 1.6, z + 5.4, TEMPLE_LIGHT, studs=True)
    hbox(h, x0 - 1.0, x1 + 1.0, y + 9.0, y + 11.0, z - 2.4, z + 5.8, TEMPLE_PALE, studs=True)
    hbox(h, x0 + 0.6, x1 - 0.6, y + 6.6, y + 7.8, z - 2.6, z - 1.6, TEMPLE_DARK, collide=False)
    hbox(h, x0 + 4.2, x1 - 4.2, y + 2.8, y + 6.6, z - 3.0, z - 1.6, TEMPLE, collide=False)
    hbox(h, x0 + 2.4, x1 - 2.4, y + 1.0, y + 2.1, z - 2.2, z - 1.6, TEMPLE_DARK, collide=False)
    for dx in (2.4, 7.6):
        hpanel(h, x0 + dx, y + 5.3, z - 1.6, 2.6, 1.8, "z-", TEMPLE_DEEP, d=0.14)
        hpanel(h, x0 + dx, y + 5.2, z - 1.74, 1.5, 1.2, "z-", YELLOW, material="neon", d=0.1)
    for dx in (-1.6, 10.0):
        hbox(h, x0 + dx, x0 + dx + 1.6, y + 1.6, y + 6.4, z - 0.4, z + 2.4, "#e8b23a")
    # the paintings in the cleft, and in the chamber
    for k, (z, w, hgt, y) in enumerate(((124.4, 5.0, 6.4, 6.8), (118.6, 3.4, 4.6, 5.4))):
        glow(h, 5.0, y, z, w, hgt, "in", k)
    for k, z in enumerate((132.0, 157.0)):
        glow(h, 15.0, 6.6, z, 4.6, 6.0, "in", k + 1)
    glow(h, 9.8, 6.8, 160.0, 6.0, 6.4, "z-", 0 if h.sx < 0 else 2)
    # the stair down has a kerb round it, and lamps
    rail(h, 5.0, 5.9, 134.0, 150.8, SHORE, 2.3, TEMPLE_PALE, studs=True)
    rail(h, 0.0, 5.0, 150.0, 150.8, SHORE, 2.3, TEMPLE_PALE, studs=True)
    for z in (133.0, 151.8):
        hbox(h, 5.0, 6.4, SHORE, 8.0, z - 0.7, z + 0.7, TEMPLE_LIGHT)
        hbox(h, 4.8, 6.6, 8.0, 9.4, z - 0.9, z + 0.9, AQUA, material="neon", collide=False)
        hbox(h, 4.6, 6.8, 9.4, 10.0, z - 1.1, z + 1.1, "#e8b23a")
    brazier(h, 9.0, 130.4, SHORE)
    # cover on the top: a parapet either side of the head of the front stair, and fallen stones
    for a, c, e, f, t in ((2.4, 5.6, 126.4, 127.8, 2.4), (14.6, 19.4, 126.4, 127.8, 2.4), (15.6, 17.4, 134.0, 141.0, 2.2),
                          (15.6, 19.0, 156.0, 160.0, 3.2)):
        hbox(h, a, c, 14.0, 14.0 + t, e, f, TEMPLE_LIGHT, studs=True)
    brazier(h, 11.2, 158.0, 14.0)
    # what the lake has shaken loose of it
    for x, z, y, s in ((45.0, 104.0, 2.0, 2.6), (39.0, 187.0, 2.0, 3.0), (30.4, 105.4, 4.0, 2.2), (47.6, 171.0, 2.0, 2.4),
                       (36.0, 176.0, 6.0, 2.2), (24.0, 179.0, 6.0, 2.6)):
        hbox(h, x - s / 2.0, x + s / 2.0, y, y + s * 0.8, z - s / 2.0, z + s / 2.0, TEMPLE_LIGHT, studs=True)
        ichu(h, x + s * 0.8, z + 0.4, y, 0.8, int(x))
    # water, still finding its way down from the shrine
    steps = [[round(TEMPLE_Z - _tier(k)[1] + b.oz, 2), _tier(k)[2]] for k in (3, 2, 1, 0)]
    b.rig("totora_cascade", h.x(33.0), 0.0, 0.0, steps=steps, src=round(116.4 + b.oz, 2), w=3.4, water=WATER)
    hbox(h, 30.6, 35.4, 8.0, 9.6, 116.6, 117.6, "#e8b23a")
    hbox(h, 31.6, 34.4, 8.3, 9.3, 116.2, 116.6, TEMPLE_DEEP, collide=False)


def _causeway(b, h: Half) -> None:
    """The temple's causeway: worn slabs just clear of the water, waist
    walls, a gate, the court of the frogs, and round to the village."""
    T, L = TEMPLE, TEMPLE_LIGHT

    def road(x0, x1, z0, z1, y=SHORE, seed=0):
        hbox(h, x0, x1, 0.0, y, z0, z1, T, studs=True)
        paved(b, h.r(x0 + 0.5, x1 - 0.5, z0 + 0.5, z1 - 0.5), y, (), size=6.5, tones=JADES, seed=seed)
    # out of the temple's side, broken half way along
    road(53.0, 69.0, 137.0, 151.0)
    hbox(h, 70.4, 75.0, 0.0, 1.1, 139.0, 144.0, TEMPLE_DARK, studs=True)
    hbox(h, 71.0, 75.4, 0.0, 1.3, 146.0, 150.0, TEMPLE_DARK, studs=True)
    road(76.4, 92.0, 137.0, 151.0, seed=1)
    for x0, x1 in ((54.0, 60.0), (63.0, 68.6), (77.0, 84.0)):
        for za, zb in ((137.0, 138.4), (149.6, 151.0)):
            hbox(h, x0, x1, SHORE, SHORE + 2.6, za, zb, L)
            hbox(h, x0 - 0.3, x1 + 0.3, SHORE + 2.6, SHORE + 3.2, za - 0.3, zb + 0.3, TEMPLE_PALE)
    # the gate into the court
    for za, zb in ((133.0, 138.6), (149.4, 155.0)):
        for k in range(3):
            coat(hbox(h, 88.0, 93.0, 4.0 * k, 4.0 * (k + 1), za, zb, JADES[(k * 2 + 1) % 4]), "totora_stone%d" % (1 + k))
        for side, xx in (("in", 88.0), ("out", 93.0)):
            glow(h, xx, 6.6, (za + zb) / 2.0, 3.2, 4.2, side, int(za) % 3, d=0.2)
    hbox(h, 87.4, 93.6, 12.0, 15.0, 131.6, 156.4, L, studs=True)
    hbox(h, 88.4, 92.6, 15.0, 16.8, 136.0, 152.0, TEMPLE_PALE, studs=True)
    hpanel(h, 87.4, 13.5, 144.0, 20.0, 2.6, "in", TEMPLE_PALE, "totora_frieze")
    hpanel(h, 93.6, 13.5, 144.0, 20.0, 2.6, "out", TEMPLE_PALE, "totora_frieze")
    frog(h, 90.5, 144.0, 16.8, 0.9, "in", "#e8b23a", eyes=AQUA)
    # the frog court: four of them round a fifth, all listening
    hbox(h, 93.0, 126.0, 0.0, SHORE, 126.0, 162.0, TEMPLE_DARK, studs=True)
    hbox(h, 95.0, 124.0, SHORE, YARD, 128.0, 160.0, L, studs=True)
    paved(b, h.r(95.5, 123.5, 128.5, 159.5), YARD, (), size=7.0, tones=(L, TEMPLE_PALE, "#a4dcc8", "#74c4b0"))
    cx, cz = COURT
    for dx, dz, side in ((-9.0, -11.0, "out"), (9.6, -11.0, "in"), (-9.0, 11.0, "out"), (9.6, 11.0, "in")):
        hbox(h, cx + dx - 3.0, cx + dx + 3.0, YARD, YARD + 0.9, cz + dz - 3.0, cz + dz + 3.0, TEMPLE_DARK, studs=True)
        frog(h, cx + dx, cz + dz, YARD + 0.9, 1.05, side, (JADE, TEMPLE_LIGHT)[(dx > 0) == (dz > 0)])
    hbox(h, cx - 4.2, cx + 4.2, YARD, YARD + 1.3, cz - 4.2, cz + 4.2, TEMPLE_DARK, studs=True)
    hbox(h, cx - 3.5, cx + 3.5, YARD + 1.3, YARD + 1.42, cz - 3.5, cz + 3.5, TURQ_WATER, material="glass", alpha=0.8,
         collide=False)
    hbox(h, cx - 1.6, cx + 1.6, YARD + 1.3, YARD + 3.0, cz - 1.6, cz + 1.6, TEMPLE_PALE, studs=True)
    frog(h, cx, cz, YARD + 3.0, 0.62, "in", "#e8b23a", eyes=AQUA)
    for k, (yaw, ex, ez) in enumerate(((0.0, 0.0, 1.6), (math.pi, 0.0, -1.6))):
        b.rig("totora_spout", h.x(cx + ex), YARD + 3.0, cz + ez, yaw=yaw, reach=1.7, fall=1.5, w=0.7)
        del k
    # south, and round to the water gate
    road(104.0, 118.0, 104.0, 126.0, seed=2)
    road(104.0, 130.0, 92.0, 104.0, seed=3)
    road(166.0, 200.0, 92.0, 104.0, seed=0)
    for x0, x1, z0, z1 in ((104.0, 105.4, 106.0, 118.0), (116.6, 118.0, 108.0, 124.0),
                           (104.0, 105.4, 92.0, 101.0), (108.0, 122.0, 92.0, 93.4),
                           (120.0, 128.0, 102.6, 104.0), (168.0, 178.0, 92.0, 93.4),
                           (174.0, 188.0, 102.6, 104.0), (186.0, 196.0, 92.0, 93.4)):
        hbox(h, x0, x1, SHORE, SHORE + 2.8, z0, z1, L)
        hbox(h, x0 - 0.25, x1 + 0.25, SHORE + 2.8, SHORE + 3.3, z0 - 0.25, z1 + 0.25, TEMPLE_PALE)
    for x, z in ((74.0, 135.4), (85.0, 153.4), (119.6, 105.8), (102.6, 104.8), (171.0, 105.6), (192.0, 105.6), (12.0, 80.0)):
        pier(h, x, z)
    # what else was on it, once
    stump(h, 78.0, 158.0, 5.0)
    stump(h, 64.0, 128.0, 3.4)
    stump(h, 100.0, 118.0, 6.4)
    stump(h, 126.6, 120.0, 4.2)
    hbox(h, 82.0, 92.0, 0.0, 2.2, 117.0, 119.6, TEMPLE, studs=True)


COURT = (109.5, 144.0)
MOON = (160.0, 156.0)                # the moon pool, out past the frog court


def _moon(b, h: Half) -> None:
    """The moon pool: a ring of stones in the shallows, and under the water
    in the middle of it the moon, laid in shell and sky-blue stone."""
    cx, cz = MOON
    b.rig("totora_moonglow", h.x(cx), WATER, cz)
    for r, y, c in ((15.0, 0.9, "#d8ecf4"), (11.0, 0.96, "#5a8ec8")):
        hbox(h, cx - r, cx + r, 0.0, y, cz - r, cz + r, c, studs=True)
    coat(hbox(h, cx - 8.0, cx + 8.0, 0.96, 1.02, cz - 8.0, cz + 8.0, "#dfeaf6", collide=False), "totora_moon")
    for k in range(8):
        a = k * math.pi / 4.0 + 0.39
        x, z = cx + math.cos(a) * 20.0, cz + math.sin(a) * 20.0
        hgt = (9.0, 6.4, 11.0, 5.0, 8.2, 10.2, 4.4, 7.4)[k]
        hbox(h, x - 1.9, x + 1.9, 0.0, hgt, z - 1.4, z + 1.4, (TEMPLE_LIGHT, TEMPLE)[k % 2], studs=True)
        hbox(h, x - 2.3, x + 2.3, 0.0, 1.8, z - 1.8, z + 1.8, TEMPLE_DARK, studs=True)
        side = "in" if math.cos(a) > 0 else "out"
        if hgt > 6.0:
            glow(h, x + (-1.9 if side == "in" else 1.9), hgt - 2.6, z, 1.7, 2.6, side, k, d=0.1)


def ruin(h, x0, x1, z0, z1, hgt, k=0, y=0.0):
    """A house of the drowned city with its roof gone: four walls broken off
    at all heights, a doorway in two of them."""
    t = 1.8
    heights = (1.0, 0.55, 0.8, 0.35, 0.9, 0.62, 0.45, 0.76)
    n = 0
    for side in range(4):
        along_x = side < 2
        lo, hi = (x0, x1) if along_x else (z0 + t, z1 - t)
        at = (z0, z1 - t, x0, x1 - t)[side]
        m = max(3, int(round((hi - lo) / 4.4)))
        for i in range(m):
            if side in (0 + k % 2, 2 + k % 2) and i == m // 2:
                n += 1
                continue                                        # the doorway
            u0, u1 = lo + (hi - lo) * i / m, lo + (hi - lo) * (i + 1) / m
            top = y + max(1.7, hgt * heights[(n + k * 3) % 8])
            n += 1
            c = (TEMPLE, TEMPLE_LIGHT, "#6fc0ae")[(n + k) % 3]
            if along_x:
                hbox(h, u0, u1, y, top, at, at + t, c, studs=True)
            else:
                hbox(h, at, at + t, y, top, u0, u1, c, studs=True)


def _ruins(b, h: Half) -> None:
    """The rest of the drowned city, up to its waist in the lake between the
    islands: walls to fight along on the way across."""
    ruin(h, 74.0, 92.0, 66.0, 84.0, 6.4, 0)
    ruin(h, 146.0, 164.0, 24.0, 40.0, 6.0, 1)
    ruin(h, 146.0, 164.0, -56.0, -40.0, 6.6, 2)
    ruin(h, 60.0, 76.0, -98.0, -84.0, 5.0, 3)
    for x, z, hgt in ((84.0, 13.0, 4.6), (90.0, -14.0, 6.0), (78.0, -18.0, 3.0), (152.0, -12.0, 5.4), (156.0, 13.6, 3.6),
                      (168.0, -22.0, 3.0), (84.0, 34.0, 5.6), (100.0, 40.0, 3.2), (134.0, 38.0, 4.4), (72.0, 46.0, 3.0),
                      (146.0, 66.0, 5.0), (132.0, 74.0, 3.4), (100.0, 74.0, 4.8), (166.0, 74.0, 3.0), (120.0, -76.0, 4.0),
                      (150.0, -72.0, 5.2), (172.0, -74.0, 3.4), (98.0, -82.0, 3.0), (30.0, 84.0, 3.2), (48.0, 88.0, 5.0),
                      (40.0, -92.0, 3.6), (22.0, -88.0, 2.8), (144.0, 126.0, 4.4), (180.0, 118.0, 3.4), (196.0, 132.0, 5.0)):
        stump(h, x, z, hgt, cap=hgt > 3.5)
    # paving of a street that went from the market to the village
    for x in (74.0, 92.0, 168.0):
        hbox(h, x - 3.0, x + 3.0, 0.0, 0.8, 26.0, 33.0, TEMPLE_DARK, studs=True)


def _water_gate(b, h: Half) -> None:
    """The water gate: the temple's old gatehouse astride the causeway --
    where a team falls back to on its north side."""
    x0, x1, z0, z1 = OUT_N
    y, top = YARD, 14.4
    hbox(h, x0 - 4.0, x1 + 4.0, 0.0, SHORE, z0 - 4.0, z1 + 4.0, TEMPLE_DARK, studs=True)
    hbox(h, x0, x1, SHORE, y, z0, z1, TEMPLE_LIGHT, studs=True)
    zc = (z0 + z1) / 2.0
    door = [(zc - 6.0, zc + 6.0, y - 1.0, y + 9.2)]
    holed_wall(b, "z", h.x(x0 + 1.5), 3.0, z0, z1, y, top, TEMPLE, holes=door)
    holed_wall(b, "z", h.x(x1 - 1.5), 3.0, z0, z1, y, top, TEMPLE, holes=door)
    lo, hi = h.xs(x0 + 3.0, x1 - 3.0)
    wa, wc = h.xs(143.0, 153.0)
    for zz in (z0 + 1.5, z1 - 1.5):
        holed_wall(b, "x", zz, 3.0, lo, hi, y, top, TEMPLE, holes=[(wa, wc, y + 2.6, y + 8.4)])
    hbox(h, x0 - 0.8, x1 + 0.8, top, top + 1.4, z0 - 0.8, z1 + 0.8, TEMPLE_PALE, studs=True)
    hbox(h, x0 + 4.0, x1 - 4.0, top + 1.4, top + 3.2, z0 + 4.0, z1 - 4.0, TEMPLE_LIGHT, studs=True)
    hbox(h, x0 + 8.0, x1 - 8.0, top + 3.2, top + 5.0, z0 + 8.0, z1 - 8.0, "#e8b23a", studs=True)
    for x in (141.0, 155.0):
        for zz in (z0 + 5.8, z1 - 5.8):
            b.outpost(h.team, h.x(x), y, zz, h.yaw_in, size=5.4)
    # its walls outside: a painting either side of each door, stone the rest
    for side, xx in (("in", x0), ("out", x1)):
        ashlar(h, x0, x1, y, top, z0, zc - 6.0, (side,), tones=JADES, course=3.6)
        ashlar(h, x0, x1, y, top, zc + 6.0, z1, (side,), tones=JADES, course=3.6)
        for k, zz in enumerate((z0 + 4.4, z1 - 4.4)):
            glow(h, xx + (-0.12 if side == "in" else 0.12), y + 5.2, zz, 5.0, 6.4, side, k + (side == "out"), d=0.2)
        hpanel(h, xx, top - 0.9, zc, 13.0, 1.6, side, TEMPLE_PALE, "totora_frieze", d=0.2)
        for zz in (zc - 8.2, zc + 8.2):
            f = 1.0 if side == "out" else -1.0
            hbox(h, *sorted((xx + f * 0.4, xx + f * 3.6)), SHORE, SHORE + 0.9, zz - 1.7, zz + 1.7, TEMPLE_DARK, studs=True)
            frog(h, xx + f * 2.0, zz, SHORE + 0.9, 0.66, side, (JADE, "#e8b23a")[side == "out"], eyes=(YELLOW, AQUA)[side == "out"])
    for zz, side in ((z0, "z-"), (z1, "z+")):
        ashlar(h, x0, 143.0, y, top, z0, z1, (side,), tones=JADES, course=3.6)
        ashlar(h, 153.0, x1, y, top, z0, z1, (side,), tones=JADES, course=3.6)
    # inside: light along the walls, the team's cloth, a bench under each window
    for zz, side in ((z0 + 3.0, "z+"), (z1 - 3.0, "z-")):
        cove(b, lo, hi, top - 0.3, zz, side)
        s = 1.0 if side == "z+" else -1.0
        hbox(h, 144.0, 152.0, y, y + 1.6, *sorted((zz, zz + s * 1.5)), TEMPLE_PALE, studs=True)
        for x in (138.6, 157.4):
            hpanel(h, x, y + 6.2, zz, 2.6, 5.4, side, h.colour, "banner_%s" % h.team, d=0.14)
    for x, side in ((x0 + 3.0, "out"), (x1 - 3.0, "in")):
        for zz in (z0 + 5.4, z1 - 5.4):
            glow(h, x, y + 5.4, zz, 3.4, 4.8, side, int(x + zz) % 3, d=0.1)
    kit.strip_light(b, h.x(148.0), zc, top, 12.0, "z", "#ffe9a8")
    coat(hbox(h, 141.0, 155.0, y, y + 0.08, zc - 4.0, zc + 4.0, h.colour, collide=False), "totora_weave")


# ========================================================== under the lake
def rib(h, x, zi, y0=TF, y1=CEIL, deep=1.3, wide=2.2, along="x"):
    """A pair of pillars and the beam over the way between them: ``zi`` is
    the way's half width (``along`` z: x and z the other way round)."""
    for s in (-1, 1):
        a, c = sorted((s * zi, s * (zi - deep)))
        if along == "x":
            hbox(h, x - wide / 2.0, x + wide / 2.0, y0, y1, a, c, TEMPLE_LIGHT)
            hbox(h, x - wide / 2.0 - 0.3, x + wide / 2.0 + 0.3, y1 - 2.2, y1 - 1.2, *sorted((s * zi, s * (zi - deep - 0.3))),
                 "#e8b23a")
            hbox(h, x - wide / 2.0 - 0.3, x + wide / 2.0 + 0.3, y0, y0 + 1.2, *sorted((s * zi, s * (zi - deep - 0.3))),
                 TEMPLE_PALE)
    if along == "x":
        hbox(h, x - wide / 2.0, x + wide / 2.0, y1 - 1.0, y1, -zi + deep, zi - deep, TEMPLE_LIGHT)


def cove(b, x0, x1, y, z, side, c=AQUA):
    """A line of light along the top of a wall (z the wall's face, in the
    map's own coordinates)."""
    s = -1.0 if side == "z-" else 1.0
    box(b, x0, x1, y - 0.5, y, *sorted((z, z + s * 0.34)), c, material="neon", collide=False)
    box(b, x0, x1, y - 0.72, y - 0.5, *sorted((z, z + s * 0.6)), TEMPLE_PALE, collide=False)


def lining(b, x0, x1, y0, y1, z, side, k=0, tile=7.0):
    """Fitted stone on a wall that runs along x (``z`` its face; ``side``
    the way it looks), in the map's own coordinates."""
    n = max(1, int(round((x1 - x0) / tile)))
    m = max(1, int(round((y1 - y0) / 5.0)))
    for i in range(n):
        for j in range(m):
            a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            e, f = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
            panel(b, (a + c) / 2.0, (e + f) / 2.0, z, c - a, f - e, side, JADES[(i + j * 2 + k) % 4],
                  "totora_stone%d" % (1 + (i + j + k) % 3), d=0.1)


def _nave(b: kit.RelayArea) -> None:
    """Under the isle: the nave the two stairs come down beside, with the
    sun's own boat in the middle of it; the gallery north under the
    causeway; and the crypt below the pyramid."""
    # the nave
    box(b, -56.0, 56.0, TF - 1.0, TF, 8.5, 34.0, TEMPLE_LIGHT, studs=True)
    for h in halves(b):
        hbox(h, 0.0, 42.0, TF, CEIL, 7.5, 8.5, TEMPLE_DARK)
        hbox(h, 54.0, 56.0, TF, CEIL, 7.5, 8.5, TEMPLE_DARK)
        hbox(h, 56.0, 57.0, TF, CEIL, 7.5, 35.0, TEMPLE_DARK)
        hbox(h, 6.0, 56.0, TF, CEIL, 34.0, 35.0, TEMPLE_DARK)
        # the gallery north
        hbox(h, 6.0, 7.0, TF, CEIL, 35.0, 120.0, TEMPLE_DARK)
        hbox(h, 7.0, 13.0, TF, CEIL, 119.0, 120.0, TEMPLE_DARK)
        hbox(h, 13.0, 14.0, TF, CEIL, 119.0, 173.0, TEMPLE_DARK)
    box(b, -6.0, 6.0, TF - 1.0, TF, 34.0, 120.0, TEMPLE, studs=True)
    box(b, -13.0, 13.0, TF - 1.0, TF, 120.0, 172.0, TEMPLE_LIGHT, studs=True)
    box(b, -13.0, 13.0, TF, CEIL, 172.0, 173.0, TEMPLE_DARK)
    for h in halves(b):
        _nave_dress(b, h)
    # the sun's boat: gold reeds that never went dark, riding on its stone
    for x0, x1, y0, y1, w, c in ((-8.0, 8.0, TF + 1.4, TF + 3.6, 2.8, "#ffc62e"), (-11.0, -8.0, TF + 2.4, TF + 5.4, 2.2, "#ffd24a"),
                                 (8.0, 11.0, TF + 2.4, TF + 5.4, 2.2, "#ffd24a"), (-13.0, -11.0, TF + 4.2, TF + 8.2, 1.6, "#ffdf6a"),
                                 (11.0, 13.0, TF + 4.2, TF + 8.2, 1.6, "#ffdf6a")):
        coat(box(b, x0, x1, y0, y1, 21.0 - w, 21.0 + w, c, material="metal"), "totora_reed")
    box(b, -9.0, 9.0, TF, TF + 1.4, 17.4, 24.6, TEMPLE_DARK, studs=True)
    for sx in (-1, 1):
        box(b, *sorted((sx * 12.9, sx * 15.4)), TF + 6.0, TF + 9.0, 19.4, 22.6, "#ffc62e", material="metal")
        for z in (20.2, 21.8):
            box(b, *sorted((sx * 15.4, sx * 15.5)), TF + 7.5, TF + 8.3, z - 0.4, z + 0.4, AQUA, material="neon", collide=False)
    box(b, -0.5, 0.5, TF + 3.6, TF + 9.4, 20.5, 21.5, "#e8b23a", material="metal")
    coat(b.box([0.0, TF + 8.2, 21.0], [5.4, 5.4, 0.7], "#ffd24a", collide=False), "totora_sun")
    b.rig("totora_sunboat", 0.0, TF + 3.6, 21.0)
    # behind it, what it is all about
    for k, x in enumerate((-9.0, 0.0, 9.0)):
        side = "z+"
        panel(b, x, TF + 6.4, 8.5, 7.6, 8.6, side, "#e8b23a", d=0.2)
        panel(b, x, TF + 6.4, 8.7, 6.8, 7.8, side, "#1c7a80", "totora_glyph%d" % (1 + (k + 1) % 3), d=0.08, material="neon")
    # the end of the crypt: the frog who holds up the lake, in gold
    box(b, -4.0, 4.0, TF, TF + 1.4, 169.4, 172.0, TEMPLE_DARK, studs=True)
    for x0, x1, y0, y1, z0, c in ((-2.6, 2.6, 1.4, 4.0, 170.0, "#ffc62e"), (-2.2, 2.2, 4.0, 5.6, 169.8, "#ffd24a"),
                                  (-2.6, 2.6, 5.6, 6.8, 169.6, "#ffc62e")):
        box(b, x0, x1, TF + y0, TF + y1, z0, 171.8, c, material="metal")
    for sx in (-1, 1):
        box(b, *sorted((sx * 1.0, sx * 2.4)), TF + 6.8, TF + 8.0, 169.9, 171.2, "#ffd24a", material="metal")
        box(b, *sorted((sx * 1.3, sx * 2.1)), TF + 7.0, TF + 7.8, 169.8, 169.9, AQUA, material="neon", collide=False)
        box(b, *sorted((sx * 2.6, sx * 3.8)), TF + 1.4, TF + 3.0, 169.8, 171.8, "#e8a81e", material="metal")
    panel(b, 0.0, TF + 9.6, 172.0, 12.0, 2.4, "z-", TEMPLE_PALE, "totora_frieze", d=0.2)


def _nave_dress(b, h: Half) -> None:
    """The nave's half: pillars, paintings, fires, and the light along the
    tops of the walls."""
    # pillars, clear of the doors and of the boat
    for x in (24.0, 36.0, 48.0):
        for z in (15.0, 28.0):
            if x > 40.0 and z < 20.0:
                continue                                        # the way in from the stair
            hbox(h, x - 1.8, x + 1.8, TF, CEIL, z - 1.8, z + 1.8, TEMPLE_LIGHT)
            hbox(h, x - 2.3, x + 2.3, TF, TF + 1.3, z - 2.3, z + 2.3, TEMPLE_PALE, studs=True)
            hbox(h, x - 2.3, x + 2.3, CEIL - 2.4, CEIL - 1.2, z - 2.3, z + 2.3, "#e8b23a")
            for side in ("in", "out"):
                glow(h, x + (-1.8 if side == "in" else 1.8), TF + 5.6, z, 2.2, 3.6, side, int(x + z) % 3, d=0.1)
    for a, c in ((7.0, 24.0), (24.0, 40.0), (40.0, 56.0)):
        lo, hi = h.xs(a, c)
        cove(b, lo, hi, CEIL - 0.3, 34.0, "z-")
        if c <= 40.0:
            cove(b, lo, hi, CEIL - 0.3, 8.5, "z+")
    for k, x in enumerate((14.0, 30.0, 42.0, 52.0)):
        glow(h, x, TF + 6.0, 34.0, 6.0, 7.0, "z-", k)
    for k, x in enumerate((20.0, 30.0)):
        glow(h, x, TF + 6.0, 8.5, 6.0, 7.0, "z+", k + 1)
    glow(h, 56.0, TF + 6.0, 26.0, 6.0, 7.0, "in", 2)
    brazier(h, 17.6, 12.0, TF)
    brazier(h, 53.4, 31.4, TF)
    for x, z, s in ((50.0, 11.0, 2.0), (29.4, 31.8, 2.4), (9.6, 32.0, 2.0)):
        jar(h, x, z, TF, s)
    # a ceiling that is the bottom of the lake, tiled
    for (a, c, e, f), i, j in cells((0.0, 56.0, 8.5, 34.0), 13.0):
        coat(hbox(h, a + 0.6, c - 0.6, CEIL - 0.16, CEIL, e + 0.6, f - 0.6, ("#2c8f92", "#37a3a0")[(i + j) % 2], collide=False),
             "totora_stone%d" % (1 + (i + j) % 3))
    # ---- the gallery north
    for z in (44.0, 58.0, 72.0, 86.0, 100.0, 114.0):
        hbox(h, 4.8, 6.0, TF, CEIL, z - 1.1, z + 1.1, TEMPLE_LIGHT)
        hbox(h, 4.5, 6.0, CEIL - 2.4, CEIL - 1.4, z - 1.4, z + 1.4, "#e8b23a")
        hbox(h, 4.5, 6.0, TF, TF + 1.2, z - 1.4, z + 1.4, TEMPLE_PALE)
        hbox(h, 0.0, 4.8, CEIL - 1.0, CEIL, z - 1.1, z + 1.1, TEMPLE_LIGHT)
    for k, z in enumerate((51.0, 65.0, 79.0, 93.0, 107.0)):
        glow(h, 6.0, TF + 5.8, z, 5.6, 6.4, "in", k + (h.sx > 0))
    for z0, z1 in ((35.0, 63.0), (63.0, 91.0), (91.0, 119.0)):
        a, c = sorted((h.x(6.0), h.x(5.66)))
        box(b, a, c, CEIL - 0.8, CEIL - 0.3, z0, z1, AQUA, material="neon", collide=False)
    if h.sx < 0:
        box(b, -0.7, 0.7, TF, TF + 0.05, 34.5, 119.5, "#2fd8e8", material="neon", collide=False)
        for s in (-1, 1):
            box(b, *sorted((s * 0.7, s * 1.0)), TF, TF + 0.09, 34.5, 119.5, "#e8b23a", collide=False)
    # ---- the crypt: two aisles round the foot of the stair
    for k, z in enumerate((126.0, 138.0, 148.0, 158.0)):
        glow(h, 13.0, TF + 6.0, z, 5.0, 6.6, "in", k + (h.sx < 0))
    for k, z in enumerate((140.0, 152.0)):
        glow(h, 5.0, TF + 5.4, z, 4.4, 5.4, "out", k + 1)
    for z0, z1 in ((120.0, 146.0), (146.0, 172.0)):
        a, c = sorted((h.x(13.0), h.x(12.66)))
        box(b, a, c, CEIL - 0.8, CEIL - 0.3, z0, z1, AQUA, material="neon", collide=False)
    for z in (132.0, 144.0, 153.0):
        jar(h, 11.6, z, TF, 1.8)
    brazier(h, 9.8, 169.0, TF, c=AQUA)
    hbox(h, 9.0, 12.4, TF, TF + 1.6, 121.0, 124.0, "#e8b23a", material="metal", studs=True)


def _under(b, h: Half) -> None:
    """The processional way under the lake: from the foot of the plaza's
    stair by the crystal hall to the temple well beneath the village."""
    c0, c1, cz0, cz1 = CRYSTAL
    # floors
    h.slab(STAIR_X, c0, -WAY, WAY, TF, 1.0, TEMPLE, studs=True)
    h.slab(42.0, 54.0, WAY, 8.5, TF, 1.0, TEMPLE_LIGHT, studs=True)
    h.slab(c0, c1, cz0, cz1, TF, 1.0, TEMPLE_LIGHT, studs=True)
    h.slab(c1, WELL_ROOM[0], -WAY, WAY, TF, 1.0, TEMPLE, studs=True)
    h.slab(WELL_ROOM[0], WELL_ROOM[1], -WELL_ROOM[2], WELL_ROOM[2], TF, 1.0, TEMPLE_LIGHT, studs=True)
    # walls of the way
    for sz in (-1, 1):
        zlo, zhi = sorted((sz * WAY, sz * (WAY + 1.0)))
        if sz > 0:
            hbox(h, STAIR_X, 42.0, TF, CEIL, zlo, zhi - 0.5, TEMPLE_DARK)
            hbox(h, 54.0, c0, TF, CEIL, zlo, zhi - (0.5 if sz > 0 else 0.0), TEMPLE_DARK)
        else:
            hbox(h, STAIR_X, c0, TF, CEIL, zlo, zhi, TEMPLE_DARK)
        hbox(h, c1, WELL_ROOM[0], TF, CEIL, zlo, zhi, TEMPLE_DARK)
        # the ends of the hall and of the well room, either side of the way
        for x0, x1, za, zb in ((c0 - 1.0, c0, WAY + (0.5 if sz > 0 else 1.0), cz1 if sz > 0 else -cz0),
                               (c1, c1 + 1.0, WAY + 1.0, cz1 if sz > 0 else -cz0),
                               (WELL_ROOM[0] - 1.0, WELL_ROOM[0], WAY + 1.0, WELL_ROOM[2]),
                               (WELL_ROOM[1], WELL_ROOM[1] + 1.0, 6.0, WELL_ROOM[2])):
            hbox(h, x0, x1, TF, CEIL, *sorted((sz * za, sz * zb)), TEMPLE_DARK)
        hbox(h, WELL_ROOM[0] - 1.0, WELL_ROOM[1] + 1.0, TF, CEIL,
             *sorted((sz * WELL_ROOM[2], sz * (WELL_ROOM[2] + 1.0))), TEMPLE_DARK)
        hbox(h, WELL_X[0], WELL_X[1], TF, CEIL, *sorted((sz * 5.0, sz * 6.0)), TEMPLE_DARK)
    hbox(h, c0 - 1.0, c1 + 1.0, TF, CEIL, cz1, cz1 + 1.0, TEMPLE_DARK)
    # the crystal hall's great window on the pool
    hbox(h, c0 - 1.0, c1 + 1.0, TF, TF + 1.0, cz0 - 1.0, cz0, TEMPLE_PALE)
    head = CEIL - 2.2
    hbox(h, c0 - 1.0, c1 + 1.0, head, CEIL, cz0 - 1.0, cz0, TEMPLE_PALE)
    for i in range(5):
        xx = c0 + i * (c1 - c0) / 4.0
        hbox(h, xx - 0.5, xx + 0.5, TF + 1.0, head, cz0 - 1.0, cz0, TEMPLE_PALE)
    for i in range(4):
        xa = c0 + i * (c1 - c0) / 4.0 + 0.5
        xb = c0 + (i + 1) * (c1 - c0) / 4.0 - 0.5
        hbox(h, xa, xb, TF + 1.0, head, cz0 - 0.7, cz0 - 0.3, "#a8fff0", material="glass", alpha=0.12)
    # the pool beyond it, and what grows on its floor
    px0, px1, pz0, pz1 = 93.0, 143.0, -65.0, cz0 - 1.0
    hbox(h, px0, px1, TF - 2.0, TF - 1.0, pz0, pz1, "#ffe9a8", studs=True)
    for k, (ya, yb, c) in enumerate(((TF - 1.0, -15.4, "#0f6f9c"), (-15.4, -11.4, "#1689b4"), (-11.4, CEIL, "#24a6cc"))):
        hbox(h, px0, px1, ya, yb, pz0 - 1.0, pz0, c, material="neon")
        for a, d in ((px0 - 1.0, px0), (px1, px1 + 1.0)):
            hbox(h, a, d, ya, yb, pz0 - 1.0, pz1, c, material="neon")
        for a, d in ((px0, c0 - 1.0), (c1 + 1.0, px1)):
            hbox(h, a, d, ya, yb, pz1 - 1.0, pz1, c, material="neon")
        del k
    for x, z, w, hgt, c in ((100.0, -58.0, 7.0, 4.0, "#5fc4a8"), (134.0, -56.0, 8.0, 5.4, "#4aa894"), (117.0, -61.0, 10.0, 3.0, "#6fd0b4"),
                            (127.0, -36.0, 4.0, 1.8, "#58ab9b"), (104.0, -38.0, 3.6, 2.2, "#4aa894")):
        hbox(h, x - w / 2.0, x + w / 2.0, TF - 1.0, TF - 1.0 + hgt, z - w * 0.36, z + w * 0.36, c, studs=True)
    frog(h, 117.0, -61.0, TF + 2.0, 1.0, "z+", "#e8b23a")
    b.rig("totora_frogpool", h.x(118.0), -12.0, -47.0, area=_placed(b, h.r(95.0, 141.0, -63.0, -30.4)), y0=TF - 1.0, y1=CEIL - 1.0,
          glass=round(-29.0 + b.oz, 2), seed=1.0 + h.sx * 0.3, team=h.team)
    # the stair up to the islet, and the well stair up into the condor
    x0, x1, z0, z1 = ISLET_STAIR
    hstair_x(h, x0, x1, z0, z1, TF, PLAZA, TEMPLE, fill=TF, lights=AQUA)
    hstair_x(h, WELL_X[0], WELL_X[1], -5.0, 5.0, TF, VIL, TEMPLE, fill=TF, lights=AQUA)
    _under_dress(b, h)


def _under_dress(b, h: Half) -> None:
    """The way's own walls: pillars, the glowing paintings, light along the
    top, a thread of water down the middle of the floor."""
    c0, c1, cz0, cz1 = CRYSTAL
    for x in (60.0, 72.4, 86.0, 142.0, 157.0, 170.0):
        rib(h, x, WAY)
    # paintings between the pillars (none where the nave's door is)
    for k, (x, both) in enumerate(((47.0, False), (66.2, True), (79.2, True), (92.0, True), (149.6, True), (163.5, True))):
        for sz, side in ((-1, "z+"), (1, "z-")):
            if sz < 0 or both:
                glow(h, x, TF + 6.0, sz * WAY, 7.0 if both else 9.0, 7.4, side, k + (sz > 0))
    for a, c, north in ((40.0, 60.0, False), (60.0, 98.0, True), (138.0, 172.0, True)):
        lo, hi = h.xs(a, c)
        cove(b, lo, hi, CEIL - 0.3, -WAY, "z+")
        if north:
            cove(b, lo, hi, CEIL - 0.3, WAY, "z-")
    for a, c in ((41.0, 172.0),):
        hbox(h, a, c, TF, TF + 0.05, -0.8, 0.8, "#2fd8e8", material="neon", collide=False)
        for s in (-1, 1):
            hbox(h, a, c, TF, TF + 0.09, *sorted((s * 0.8, s * 1.2)), "#e8b23a", collide=False)
    # the ceiling: the underside of the lake, tiled in its own blue
    for a, c in ((40.0, 58.9), (61.1, 71.3), (96.6, 98.0), (138.0, 140.9), (143.1, 145.0), (155.0, 155.9), (158.1, 159.0), (171.1, 172.0)):
        for (p, q, e, f), i, j in cells((a, c, -WAY + 1.3, WAY - 1.3), 11.4):
            if q - p > 1.6:
                coat(hbox(h, p + 0.3, q - 0.3, CEIL - 0.16, CEIL, e + 0.3, f - 0.3, ("#2c8f92", "#37a3a0")[(i + j) % 2],
                          collide=False), "totora_stone%d" % (1 + (i + j) % 3))
    # the light that falls through the panes in the lake bed
    for a, c in SKY_PANES:
        b.rig("totora_shaft", h.x((a + c) / 2.0), TF, 0.0, w=c - a - 0.8, d=7.2, top=-0.7, seed=a)
    # ---- the crystal hall: benches to watch from, a frieze over the window,
    # pillars, the frogs either side of the glass
    for a, c in ((101.0, 113.0), (123.0, 135.0)):
        hbox(h, a, c, TF, TF + 1.5, -19.4, -17.0, TEMPLE_PALE, studs=True)
        hbox(h, a, c, TF, TF + 1.5, -13.6, -11.2, TEMPLE_PALE, studs=True)
    for x in (99.6, 136.4):
        hbox(h, x - 1.6, x + 1.6, TF, TF + 1.2, -27.4, -24.0, TEMPLE_DARK, studs=True)
        frog(h, x, -25.6, TF + 1.2, 0.72, "z+", "#e8b23a", eyes=AQUA)
    for x in (108.0, 128.0):
        hbox(h, x - 1.5, x + 1.5, TF, CEIL, 9.2, 12.2, TEMPLE_LIGHT)
        hbox(h, x - 1.9, x + 1.9, CEIL - 2.4, CEIL - 1.2, 8.8, 12.6, "#e8b23a")
        hbox(h, x - 1.9, x + 1.9, TF, TF + 1.2, 8.8, 12.6, TEMPLE_PALE)
    for (p, q, e, f), i, j in cells((c0, c1, cz0, 12.0), 13.4):
        coat(hbox(h, p + 0.7, q - 0.7, CEIL - 0.16, CEIL, e + 0.7, f - 0.7, ("#2c8f92", "#37a3a0")[(i + j) % 2], collide=False),
             "totora_stone%d" % (1 + (i + j) % 3))
    for k, z in enumerate((-20.0, -11.6)):
        glow(h, c0, TF + 6.0, z, 6.0, 7.0, "out", k)
        glow(h, c1, TF + 6.0, z, 6.0, 7.0, "in", k + 1)
    glow(h, c1, TF + 6.0, 13.4, 5.0, 7.0, "in", 0)
    kit.board_letters(b, h.x(118.0), CEIL - 1.15, cz0, "SILENCIO: ELLA MIRA", 1.5, SIGN_RED, YELLOW, facing="z+",
                      solid=False, depth=0.12)
    # ---- the well room
    w0, w1, wz = WELL_ROOM
    for x in (178.0, 192.0):
        for z in (-11.0, 11.0):
            hbox(h, x - 1.6, x + 1.6, TF, CEIL, z - 1.6, z + 1.6, TEMPLE_LIGHT)
            hbox(h, x - 2.1, x + 2.1, CEIL - 2.4, CEIL - 1.2, z - 2.1, z + 2.1, "#e8b23a")
            hbox(h, x - 2.1, x + 2.1, TF, TF + 1.2, z - 2.1, z + 2.1, TEMPLE_PALE, studs=True)
    lo, hi = h.xs(w0, w1)
    for sz, side in ((-1, "z+"), (1, "z-")):
        cove(b, lo, hi, CEIL - 0.3, sz * wz, side)
        glow(h, 185.0, TF + 6.0, sz * wz, 7.0, 7.4, side, 1 if sz > 0 else 2)
        glow(h, w1, TF + 6.0, sz * 11.4, 6.0, 7.0, "in", 0)
        glow(h, w0, TF + 6.0, sz * 12.0, 5.0, 7.0, "out", 2)
        brazier(h, 195.6, sz * 8.2, TF, c=AQUA)
        jar(h, 174.6, sz * 13.6, TF, 2.2)
        jar(h, 177.4, sz * 14.4, TF, 1.6)
    # the roots of the island, come through the roof of the well room
    rng = random.Random(77)
    for k in range(26):
        x, z = rng.uniform(w0 + 1.0, w1 - 1.0), rng.uniform(-wz + 1.0, wz - 1.0)
        ln = rng.uniform(1.0, 3.4)
        h.box(x, CEIL - ln / 2.0 + 0.1, z, 0.3, ln, 0.3, ("#a87a2c", GOLD_DEEP, "#7a9a34")[k % 3], collide=False,
              r=[rng.uniform(-0.1, 0.1) + 0.012, 0.3, rng.uniform(-0.1, 0.1) + 0.012])
    _linings(b, h)


def _linings(b, h: Half) -> None:
    """The shafts of the stairs, faced with stone all the way up through the
    lake bed, so the cut through reeds and rock never shows."""
    for sz, side in ((-1, "z+"), (1, "z-")):
        # the plaza's stair, the well's
        lo, hi = h.xs(SLOT[0], SLOT[1])
        lining(b, lo, hi, CEIL, PLAZA - 0.1, sz * SLOT[2], side)
        lo, hi = h.xs(SLOT[1], SLOT_CUT)
        lining(b, lo, hi, CEIL, YARD - 0.05, sz * SLOT[2], side, k=1)
        lo, hi = h.xs(216.0, WELL_X[1])
        lining(b, lo, hi, CEIL, VIL - 0.1, sz * 5.0, side, k=2)
        lo, hi = h.xs(WELL_CUT, 216.0)
        lining(b, lo, hi, CEIL, 3.35, sz * 5.0, side)
    for z in (-2.5, 2.5):
        hpanel(h, SLOT_CUT, (CEIL + YARD) / 2.0, z, 5.0, YARD - CEIL - 0.1, "in", TEMPLE, "totora_stone1", d=0.1)
        hpanel(h, WELL_CUT, (CEIL + 3.4) / 2.0, z, 5.0, 3.3 - CEIL, "out", TEMPLE, "totora_stone2", d=0.1)
    x0, x1, z0, z1 = ISLET_STAIR
    for z, side in ((z0, "z+"), (z1, "z-")):
        lo, hi = h.xs(110.0, x1)
        lining(b, lo, hi, CEIL, PLAZA - 0.1, z, side, k=1)
        lo, hi = h.xs(107.0, 110.0)
        lining(b, lo, hi, CEIL, -0.05, z, side)
    hpanel(h, 107.0, CEIL / 2.0, (z0 + z1) / 2.0, z1 - z0, -CEIL - 0.1, "out", TEMPLE, "totora_stone1", d=0.1)
    hpanel(h, 110.0, PLAZA / 2.0, (z0 + z1) / 2.0, z1 - z0, PLAZA - 0.1, "out", TEMPLE_LIGHT, "totora_stone2", d=0.1)
    # the temple's own: x is the wall here
    for k, (za, zb, top) in enumerate(((134.0, 142.0, 1.95), (142.0, 150.0, 1.95), (150.0, 158.0, -0.05))):
        hpanel(h, 5.0, (CEIL + top) / 2.0, (za + zb) / 2.0, zb - za, top - CEIL, "in", JADES[k], "totora_stone%d" % (1 + k), d=0.1)
    hpanel(h, 2.5, CEIL / 2.0, 158.0, 5.0, -CEIL - 0.1, "z-", TEMPLE, "totora_stone1", d=0.1)
    hpanel(h, 2.5, 0.95, 150.0, 5.0, 1.9, "z-", TEMPLE_LIGHT, "totora_stone3", d=0.1)


# =================================================================== islet
def _islet(b, h: Half) -> None:
    """The llama islet: a scrap of puna in the lake, dry walls to keep the
    llamas in (they step over), and a stair in it down to the crystal hall."""
    x0, x1, z0, z1 = ISLET_STAIR
    cut = h.r(110.0, x1, z0, z1)
    tiers = (((100.0, 142.0, -14.0, 26.0), (112.0, 134.0, 26.0, 30.0), (96.0, 100.0, -6.0, 12.0)), 0.0, SHORE, ROCK_DARK), \
            (((102.0, 140.0, -11.0, 24.0), (108.0, 129.0, -14.0, -11.0)), SHORE, YARD, ROCK), \
            (((104.0, 138.5, -8.0, 22.6),), YARD, PLAZA, TURF), \
            (((106.0, 130.0, -5.6, 9.0),), PLAZA, 6.4, "#8fc044"), \
            (((108.0, 121.0, -4.0, 4.0),), 6.4, 7.6, "#a6cc4e")
    for rects, ya, yb, c in tiers:
        for r in rects:
            for piece in carve(h.r(*r), [cut]):
                slab(b, piece, yb, yb - ya, c, studs=True, material="grass" if yb > YARD else "")
    hbox(h, 108.0, 129.0, 0.0, YARD, -18.0, -14.0, ROCK, studs=True)
    # the head of the stair: a kerb of stone, a lamp, and the sign everybody photographs
    rail(h, 110.0, x1, z0 - 1.0, z0, PLAZA, 2.2, TEMPLE_LIGHT, studs=True)
    rail(h, 108.8, 110.0, z0 - 1.0, z1 + 1.0, PLAZA, 2.2, TEMPLE_LIGHT, studs=True)
    rail(h, 110.0, 127.0, z1, z1 + 1.0, PLAZA, 2.2, TEMPLE_LIGHT, studs=True)
    for z in (z0 - 0.5, z1 + 0.5):
        pole(h, 128.4, PLAZA, 13.4, z, 0.7, TEMPLE_LIGHT)
    hbox(h, 127.6, 129.2, 13.4, 15.8, z0 - 1.6, z1 + 1.6, SIGN_RED)
    kit.board_letters(b, h.x(129.2), 14.6, (z0 + z1) / 2.0, "RANAS", 1.7, SIGN_RED, YELLOW, facing=h.outward, solid=False, depth=0.12)
    kit.board_letters(b, h.x(127.6), 14.6, (z0 + z1) / 2.0, "LLAMAS", 1.6, SIGN_RED, YELLOW, facing=h.inward, solid=False, depth=0.12)
    # dry walls, waist high, a gap wherever a llama wanted one
    for a, c, e, f, t in ((104.4, 106.4, -7.6, -1.0, 2.6), (104.4, 106.4, 5.4, 11.6, 2.4), (111.0, 119.0, -8.0, -6.4, 2.4),
                          (125.0, 133.0, -8.0, -6.4, 2.6), (136.4, 138.2, -7.4, 0.0, 2.4), (136.4, 138.2, 7.6, 13.0, 2.6)):
        n = max(1, int(round(max(c - a, f - e) / 2.8)))
        for i in range(n):
            u0, u1 = i / float(n), (i + 1) / float(n)
            r = (a + (c - a) * u0, a + (c - a) * u1, e, f) if c - a > f - e else (a, c, e + (f - e) * u0, e + (f - e) * u1)
            hbox(h, r[0], r[1], PLAZA, PLAZA + t - 0.4 * (i % 2), r[2], r[3], GREYS[(i + int(a)) % 4], studs=True)
    # the queen of the puna, on the top, and grass
    puya(h, 114.0, 0.0, 7.6, 0.92)
    for k, (x, z, y) in enumerate(((109.4, 2.6, 7.6), (118.8, -2.6, 7.6), (124.0, 6.4, 6.4), (108.0, -4.4, 6.4), (133.0, 3.0, PLAZA),
                                   (134.4, -3.6, PLAZA), (107.6, 9.6, PLAZA), (103.0, 16.0, YARD), (139.0, 20.0, YARD),
                                   (131.0, -9.6, YARD), (110.6, -16.4, YARD), (130.0, 28.0, SHORE), (98.0, 3.0, SHORE))):
        ichu(h, x, z, y, 0.9 + 0.2 * (k % 3), k)
    # the cairn, with a cloth on it for luck
    for k, (w, y0, y1) in enumerate(((3.4, 0.0, 1.2), (2.6, 1.2, 2.2), (1.8, 2.2, 3.2), (1.0, 3.2, 4.0))):
        hbox(h, 103.0 - w / 2.0 + 14.0, 103.0 + w / 2.0 + 14.0, YARD + y0, YARD + y1, -13.6 - w / 2.0, -13.6 + w / 2.0, GREYS[k], studs=True)
    # the llamas: solid, warm, and in the way
    for x, z, y, side, kw in ((126.6, 0.4, 6.4, "out", {"coat": 0, "k": 0}), (132.4, 9.0, PLAZA, "z-", {"coat": 1, "k": 3}),
                              (104.8, 15.4, PLAZA, "in", {"coat": 5, "k": 2}), (134.0, -10.0, YARD, "z-", {"coat": 3, "k": 5})):
        a_llama(h, x, z, y, side, **kw)
    a_llama(h, 121.0, 6.6, 6.4, "in", lie=True, coat=4, k=6)
    # ...and the famous one, on her own bit of beach
    a_llama(h, 122.8, -14.2, YARD, "z-", coat=0, k=4, shades=True)
    b.rig("totora_selfie", h.x(122.8), 0.0, -22.4, yaw=0.0, spot_p=[h.x(122.8), YARD, -14.2])
    hbox(h, 126.6, 127.0, YARD, YARD + 5.6, -16.8, -16.4, WOOD_DARK)
    hpanel(h, 126.8, YARD + 5.0, -16.8, 4.8, 2.6, "z-", "#fff4d8", kit.sign_decal("SELFIE 2 Bs", "#fff4d8", SIGN_RED, 1.8), d=0.16)
    hpanel(h, 126.8, YARD + 2.9, -16.8, 4.8, 1.3, "z-", "#ffd21f", kit.sign_decal("sin llama: 3 Bs", "#ffd21f", "#1b1d20", 3.6), d=0.16)


# =============================================================== boat road
def _boat_road(b, h: Half) -> None:
    """The boat road: gardens, boats and pens moored end to end across the
    south, from the pontoon to the village's dock."""
    # ---- potato gardens afloat, a scarecrow in a good hat
    raft(h, 12.0, 42.0, -128.0, -100.0, top=2.2)
    lash(h, 12.0, 42.0, -128.0, -100.0, 2.2)
    for k, (z0, z1, x0, x1) in enumerate(((-125.6, -122.2, 15.0, 39.0), (-115.6, -112.4, 19.0, 35.0), (-105.8, -102.4, 15.0, 39.0))):
        hbox(h, x0, x1, 2.2, 3.7, z0, z1, "#6b4426", studs=True)
        hbox(h, x0 - 0.2, x1 + 0.2, 2.2, 3.1, z0 - 0.2, z1 + 0.2, STRAW)
        n = int((x1 - x0) / 2.6)
        for i in range(n):
            x = x0 + 1.3 + (x1 - x0 - 2.6) * i / (n - 1)
            z = (z0 + z1) / 2.0 + (0.5, -0.5)[i % 2]
            h.box(x, 4.3, z, 1.5, 1.3, 1.5, (GREEN_DARK, "#5aa03a", "#78b848")[(i + k) % 3], collide=False, r=[0.12, 0.7 * i, 0.1])
            if (i + k) % 2 == 0:
                h.box(x, 5.15, z, 0.6, 0.5, 0.6, (WHITE, "#b488ff", PINK)[(i + k) % 3], collide=False, r=[0.2, 0.3 * i, 0.3])
    pole(h, 27.0, 3.7, 9.4, -114.0, 0.5, WOOD)
    hbox(h, 23.8, 30.2, 7.6, 8.1, -114.25, -113.75, WOOD, collide=False)
    coat(hbox(h, 25.6, 28.4, 5.6, 8.4, -114.7, -113.3, h.colour, collide=False), "totora_weave")
    hbox(h, 26.2, 27.8, 8.6, 10.2, -114.8, -113.2, GOLD_PALE, collide=False)
    hbox(h, 25.6, 28.4, 10.2, 10.5, -115.4, -112.6, "#2a2226", collide=False)
    hbox(h, 26.3, 27.7, 10.5, 11.5, -114.7, -113.3, "#2a2226", collide=False)
    vendor(h, 20.6, -119.4, 2.2, "z-", 9.1, job="stir")
    basket(h, 37.6, -110.0, 2.2, "#b98a54")
    # ---- the first boat
    boat_x(h, 62.0, -112.0, 34.0, trim=PINK)
    crate(h, 58.0, -114.0, 2.7, 1.9)
    basket(h, 66.6, -110.6, 2.7, YELLOW, s=2.2)
    # ---- the fish pens: a walk all round, the net down the middle
    for k, (x0, x1, z0, z1) in enumerate(((82.0, 104.0, -128.0, -100.0), (107.0, 129.0, -122.0, -94.0))):
        w = 5.4
        for a, c, e, f in ((x0, x1, z0, z0 + w), (x0, x1, z1 - w, z1), (x0, x0 + w, z0 + w, z1 - w),
                           (x1 - w, x1, z0 + w, z1 - w)):
            mats(h, a, c, e, f, 1.0, 2.2, size=7.4, seed=k)
            reed(h, a - (1.2 if a == x0 else 0.0), c + (1.2 if c == x1 else 0.0), 0.0, 1.0,
                 e - (1.2 if e == z0 else 0.0), f + (1.2 if f == z1 else 0.0), SOAKED)
        # the net, on its poles, along the two long sides: you can shoot over it, not walk through
        a, c, e, f = x0 + w, x1 - w, z0 + w, z1 - w
        for x in (a + 0.3, c - 0.3):
            for z in (e + 0.3, (e + f) / 2.0, f - 0.3):
                pole(h, x, 0.0, 5.0, z, 0.5, WOOD_DARK)
            part = hbox(h, x - 0.12, x + 0.12, 0.2, 4.4, e + 0.5, f - 0.5, "#f4ecce", alpha=-1.0)
            coat(part, "totora_net")
            for i in range(5):
                h.box(x, 4.5, e + 1.6 + (f - e - 3.2) * i / 4.0, 0.6, 0.6, 0.9, (ORANGE, YELLOW)[i % 2], collide=False)
        b.rig("totora_fishpen", h.x((x0 + x1) / 2.0), WATER, (z0 + z1) / 2.0, hx=(c - a) / 2.0 - 1.0, hz=(f - e) / 2.0 - 1.0,
              seed=k * 2.0 + h.sx)
    crate(h, 84.6, -103.0, 2.2, 2.6)
    crate(h, 126.2, -119.2, 2.2, 2.8, WOOD)
    crate(h, 126.4, -116.6, 2.2, 2.0)
    b.rig("totora_fisher", h.x(94.0), 2.2, -101.8, yaw=math.pi, seed=2.0 + h.sx)
    # planks from one to the next, for whoever is not a goat
    for x0, x1, z0, z1, y in ((42.0, 46.4, -115.0, -109.0, 2.1), (78.0, 82.0, -115.0, -109.0, 2.1), (104.0, 107.0, -114.0, -107.0, 2.0),
                              (129.0, 134.2, -113.4, -107.0, 2.0), (165.0, 168.2, -109.4, -103.4, 2.0), (200.0, 206.0, -109.0, -103.0, 2.0)):
        hbox(h, x0, x1, y - 0.5, y, z0, z1, WOOD_LIGHT, studs=True, decal="")
    # ---- the second boat, and the village's dock
    boat_x(h, 184.0, -106.0, 34.0, trim=TURQ)
    crate(h, 181.0, -108.0, 2.7, 1.9, WOOD)
    for k in range(4):
        x = 206.0 + 4.0 * k
        hbox(h, x, x + 4.0, 0.0, SHORE, -116.0, -94.0, (WOOD_LIGHT, "#a5713f")[k % 2], studs=True)
    for x, z in ((206.6, -115.4), (221.4, -115.4), (206.6, -96.0), (221.4, -96.0)):
        hbox(h, x - 0.6, x + 0.6, SHORE, SHORE + 2.4, z - 0.6, z + 0.6, WOOD_DARK)
        hbox(h, x - 0.75, x + 0.75, SHORE + 1.4, SHORE + 1.8, z - 0.75, z + 0.75, "#e9d6a0", collide=False)
    crate(h, 218.6, -112.6, SHORE, 3.2)
    crate(h, 219.2, -109.2, SHORE, 2.4, WOOD)
    crate(h, 218.7, -112.4, SHORE + 3.2, 2.2, WOOD)
    solar_lamp(h, 209.0, -99.0, SHORE, "z-")


def _fish_house(b, h: Half) -> None:
    """The fish house: a floating house on the boat road -- where a team
    falls back to on its south side."""
    x0, x1, z0, z1 = OUT_S
    raft(h, x0 - 5.0, x1 + 5.0, z0 - 5.0, z1 + 5.0, top=2.2)
    lash(h, x0 - 5.0, x1 + 5.0, z0 - 5.0, z1 + 5.0, 2.2, TURQ, n=4)
    y, top = 3.4, 14.0
    mats(h, x0, x1, z0, z1, 2.2, y, size=10.0)
    zc = (z0 + z1) / 2.0
    door = [(zc - 5.0, zc + 5.0, y - 1.0, y + 9.0)]
    with coated(b, "totora_mat"):
        for x in (x0 + 1.0, x1 - 1.0):
            holed_wall(b, "z", h.x(x), 2.0, z0, z1, y, top, GOLD_LIGHT, holes=door)
        lo, hi = h.xs(x0 + 2.0, x1 - 2.0)
        da, dc = h.xs(145.0, 153.0)
        holed_wall(b, "x", z1 - 1.0, 2.0, lo, hi, y, top, GOLD_LIGHT, holes=[(da, dc, y - 1.0, y + 9.0)])
        holed_wall(b, "x", z0 + 1.0, 2.0, lo, hi, y, top, GOLD_LIGHT, holes=[(da, dc, y + 2.8, y + 7.6)])
    for k, (w, yb) in enumerate(((16.0, top), (13.0, top + 1.8), (9.4, top + 3.6), (5.0, top + 5.4))):
        for a, c in ((x0 - 2.0, (x0 + x1) / 2.0), ((x0 + x1) / 2.0, x1 + 2.0)):
            reed(h, a, c, yb, yb + 1.8, zc - w, zc + w, (STRAW, GOLD_DEEP, GOLD, GOLD_LIGHT)[k], decal="totora_thatch")
    # a reed fish along the ridge
    for a, c, y1, w, tone in ((141.0, 157.0, 4.4, 1.2, ORANGE), (157.0, 160.0, 3.4, 0.9, ORANGE), (136.6, 141.0, 5.6, 0.8, YELLOW)):
        coat(hbox(h, a, c, top + 7.2, top + 7.2 + y1 - 1.4, zc - w, zc + w, tone), "totora_scale" if tone == ORANGE else "totora_feather")
    for s in (-1, 1):
        hpanel(h, 157.4, top + 9.2, zc + s * 1.2, 1.3, 1.3, "z+" if s > 0 else "z-", WHITE, d=0.1)
        hpanel(h, 157.6, top + 9.2, zc + s * 1.3, 0.7, 0.7, "z+" if s > 0 else "z-", "#14202c", d=0.1)
    for x in (141.0, 157.0):
        for zz in (zc - 8.4, zc + 8.4):
            b.outpost(h.team, h.x(x), y, zz, h.yaw_in, size=5.4)
    # the team's banner over the way in, cloths on the walls outside
    hpanel(h, x0, top - 2.0, zc, 9.6, 3.0, "in", h.colour, "banner_%s" % h.team, d=0.2)
    for k, zz in enumerate((z0 + 4.4, z1 - 4.4)):
        cloth(h, x0, y + 5.0, zz, 4.4, 6.0, "in", k)
        cloth(h, x1, y + 5.0, zz, 4.4, 6.0, "out", k + 3)
    # inside: a rail of drying fish, nets, floats, a lamp over the table
    for zz, side in ((z0 + 2.0, "z+"), (z1 - 2.0, "z-")):
        for xx in (137.6, 160.4):
            hpanel(h, xx, y + 6.0, zz, 3.4, 4.8, side, "#f4ecce", "totora_net", d=0.12, alpha=-1.0)
            hpanel(h, xx, y + 8.6, zz, 4.0, 0.4, side, WOOD_DARK, d=0.3)
    hbox(h, 148.7, 149.3, top - 0.6, top, z0 + 2.0, z1 - 2.0, WOOD, collide=False)
    for k in range(6):
        zz = z0 + 5.0 + 3.6 * k
        hbox(h, 148.95, 149.05, top - 1.4, top - 0.6, zz - 0.05, zz + 0.05, "#e9d6a0", collide=False)
        coat(hbox(h, 148.75, 149.25, top - 3.0, top - 1.4, zz - 0.5, zz + 0.5, ("#ff9a6a", "#a8d8e8", YELLOW)[k % 3], collide=False),
             "totora_scale")
    for zz in (zc - 3.0, zc + 3.0):
        hbox(h, 144.92, 145.08, top - 2.6, top, zz - 0.08, zz + 0.08, WOOD_DARK, collide=False)
        hbox(h, 144.4, 145.6, top - 3.8, top - 2.6, zz - 0.6, zz + 0.6, LAMP, material="neon", collide=False)
    hbox(h, 147.4, 151.2, y, y + 2.2, z0 + 2.4, z0 + 5.0, WOOD, studs=True)
    for k in range(3):
        coat(hbox(h, 147.8 + 1.2 * k, 148.7 + 1.2 * k, y + 2.2, y + 2.6, z0 + 2.8, z0 + 4.6, ("#ff9a6a", "#a8d8e8", ORANGE)[k],
                  collide=False), "totora_scale")
    coat(hbox(h, 137.4, 160.6, y, y + 0.07, zc - 3.6, zc + 3.6, h.colour, collide=False), "totora_weave")
    # round the outside: barrels, a stack of pots, the cat's box
    crate(h, 131.4, -97.6, 2.2, 2.6, WOOD)
    crate(h, 166.6, -121.4, 2.2, 3.0)
    basket(h, 166.4, -98.6, 2.2, ORANGE)
    b.rig("totora_smoke", h.x(160.0), top + 5.6, z0 + 6.0, seed=3.0 + h.sx)
    hbox(h, 159.2, 160.8, top + 1.6, top + 5.4, z0 + 5.2, z0 + 6.8, "#a8502a")


def _pontoon(b: kit.RelayArea) -> None:
    """The long pontoon south from the yard, and the football stand at its
    end: from the top of it you see over the reeds to the pitch."""
    for k in range(12):
        z0 = -170.0 + 7.5 * k
        box(b, -6.0, 6.0, 0.0, SHORE, z0, z0 + 7.5, (WOOD_LIGHT, "#a5713f")[k % 2], studs=True)
    for h in halves(b):
        hbox(h, 6.0, 12.0, 0.0, SHORE, -118.0, -110.0, WOOD, studs=True)
        for z in (-86.0, -100.0, -128.0, -146.0, -164.0):
            hbox(h, 5.2, 6.4, 0.0, SHORE + 2.2, z - 0.6, z + 0.6, WOOD_DARK)
            hbox(h, 5.05, 6.55, SHORE + 1.2, SHORE + 1.7, z - 0.75, z + 0.75, CLOTH[int(-z) % 7], collide=False)
        # cover along the way
        hbox(h, 2.4, 6.0, SHORE, SHORE + 2.6, -137.0, -134.4, WOOD, studs=True)
        bundles(h, 4.6, -155.0, SHORE, "z", rows=(1, 1), length=6.0)
        # ---- the stand: steps to sit on, a roof, the score
        for k in range(5):
            y1 = SHORE + 1.6 * (k + 1)
            z = -186.0 + 3.4 * k
            hbox(h, 0.0, 34.0, 0.0 if k == 0 else SHORE, y1, z, z + 3.4, (WOOD_LIGHT, GOLD, WOOD_LIGHT, GOLD_LIGHT, WOOD_LIGHT)[k], studs=True)
        hbox(h, 0.0, 34.0, 0.0, SHORE + 1.6 * 5, -169.0, -166.6, STRAW, studs=True)
        hstair_x(h, 34.0, 42.4, -169.0, -163.0, SHORE + 8.0, SHORE, WOOD_LIGHT, fill=0.0, rise=1.34, studs=True)
        hbox(h, 6.0, 42.4, 0.0, SHORE, -166.6, -157.0, "#a5713f", studs=True)
        hbox(h, 0.0, 42.4, 0.0, SHORE, -194.0, -186.0, WOOD, studs=True)
        for x in (10.0, 32.6):
            pole(h, x, SHORE + 8.0, 21.0, -168.0, 0.9, WOOD_DARK)
            pole(h, x, 0.0, 18.4, -190.6, 0.9, WOOD_DARK)
        for i in range(4):
            u = i / 4.0
            coat(hbox(h, 0.0, 36.0, 21.0 - 2.4 * u - 0.4, 21.0 - 2.4 * u, -167.0 - 6.0 * (i + 1), -167.0 - 6.0 * i, (CRIMSON, "#f2b01e")[i % 2]),
                 "totora_awning")
        for k, x in enumerate((8.0, 17.0, 27.0)):
            b.rig("totora_fans", h.x(x), SHORE + 1.6 * (1 + (k * 2) % 5), -184.4 + 3.4 * ((k * 2) % 5), yaw=math.pi, n=3, seed=k * 1.7 + h.sx,
                  team=h.team)
    # the scoreboard on the stand's back, for anybody running up the pontoon
    box(b, -12.0, 12.0, SHORE + 3.0, SHORE + 7.6, -166.6, -166.2, SIGN_RED, collide=False)
    kit.board_letters(b, 0.0, SHORE + 6.4, -166.2, "HOY: RANAS vs TRUCHAS", 1.2, SIGN_RED, YELLOW, facing="z+", solid=False, depth=0.1)
    kit.board_letters(b, 0.0, SHORE + 4.4, -166.2, "0 - 0 (ayer: 0 - 0)", 1.1, SIGN_RED, YELLOW, facing="z+", solid=False, depth=0.1)


def _fiesta(b, h: Half) -> None:
    """Two dance floors moored to the pontoon: the band on one, the skirts
    on the other, and a bench along each for the shy."""
    raft(h, 14.0, 40.0, -158.0, -134.0, top=2.2)
    lash(h, 14.0, 40.0, -158.0, -134.0, 2.2, YELLOW)
    hbox(h, 6.0, 12.4, SHORE - 0.5, SHORE + 0.05, -150.0, -142.0, WOOD_LIGHT, studs=True)
    paved(b, h.r(18.0, 36.0, -153.0, -139.0), 2.2, (), size=4.6, tones=CLOTH, decal="")
    hbox(h, 37.0, 38.6, 2.2, 3.7, -156.0, -136.0, WOOD, studs=True)
    for x, z in ((16.0, -156.0), (38.4, -156.6), (16.0, -136.0), (38.4, -135.4)):
        pole(h, x, 2.2, 13.0, z, 0.6, WOOD_DARK)
    for za, zb in ((-156.0, -136.0),):
        b.rig("totora_bunting", h.x(16.0), 12.8, za, q=[h.x(16.0), 12.8, zb], seed=4.0 + h.sx)
        b.rig("totora_bunting", h.x(38.4), 12.8, za - 0.6, q=[h.x(38.4), 12.8, zb + 0.6], seed=5.0 + h.sx)
        b.rig("totora_bunting", h.x(16.0), 12.8, za, q=[h.x(38.4), 12.8, zb + 0.6], seed=6.0 + h.sx)
    if h.sx < 0:
        b.rig("totora_band", h.x(27.0), 2.27, -146.0, yaw=math.pi / 2.0)
    else:
        b.rig("totora_dancers", h.x(27.0), 2.27, -146.0, n=5)
    crate(h, 34.6, -136.6, 2.2, 2.4, WOOD)


# =============================================================== high line
def rope_bridge(h, xa, xb, z0, z1, ya, yb, sag, n=0, plank=(WOOD_LIGHT, WOOD)):
    """A rope bridge along x: planks hung in a curve, a rope either side to
    keep you on, posts where the rope is tied."""
    n = n or max(3, int(round(abs(xb - xa) / 6.0)))
    w = 0.5
    for i in range(n):
        u0, u1 = i / float(n), (i + 1) / float(n)
        um = (u0 + u1) / 2.0
        y = ya + (yb - ya) * um - sag * 4.0 * um * (1.0 - um)
        a, c = sorted((xa + (xb - xa) * u0, xa + (xb - xa) * u1))
        hbox(h, a, c, y - 0.6, y, z0, z1, plank[i % 2], studs=True)
        for za, zb in ((z0, z0 + w), (z1 - w, z1)):
            hbox(h, a, c, y + 2.1, y + 2.5, za, zb, "#e9d6a0")
            if i % 2 == 0:
                hbox(h, a, a + w, y, y + 2.1, za, zb, WOOD_DARK)
    return n


def _deckmat(h, xc, zc, y, half=7.0):
    """A tower's platform: four mats on a frame."""
    hbox(h, xc - half, xc + half, y - 1.2, y - 0.5, zc - half, zc + half, WOOD_DARK)
    mats(h, xc - half, xc + half, zc - half, zc + half, y - 0.5, y, size=half)


def _highline(b, h: Half) -> None:
    """The high line: rope bridges fourteen up from the market's top terrace
    by the wind tower and the fish's mouth onto the condor's wing; from the
    llama's back onto the other wing; and a short one from the puma boat's
    stern to the heron's nest."""
    y = T3
    z0, z1 = LINE_Z
    rope_bridge(h, 40.0, WIND[0] - 7.0, z0, z1, y, y, 3.4)
    _wind_tower(b, h)
    rope_bridge(h, WIND[0] + 7.0, FISH[0] - 7.0, z0, z1, y, y, 2.6)
    _fish_tower(b, h)
    rope_bridge(h, FISH[0] + 7.0, FACE[1], z0, z1, y, 9.4, 0.4)
    _llama_tower(b, h)
    rope_bridge(h, LLAMA[0] + 7.0, FACE[1], -z1, -z0, y, 9.4, 0.4)
    # the heron's nest
    xc, zc = HERON
    rope_bridge(h, 56.0, xc - 7.0, -48.0, -41.0, HERON_Y, HERON_Y, 1.4)
    _heron_tower(b, h)
    hstair_z(h, zc - 25.0, zc - 7.0, xc - 3.5, xc + 3.5, SHORE, HERON_Y, WOOD_LIGHT, fill=0.0, rise=1.3, studs=True)
    raft(h, xc - 6.0, xc + 6.0, zc - 33.0, zc - 25.0, top=SHORE, rim=False)


def _wind_tower(b, h: Half) -> None:
    """The wind tower: four legs in the lake, a deck on them, and a rotor of
    woven sails that turns whether anybody needs the power or not."""
    xc, zc = WIND
    y = T3
    for sx in (-1, 1):
        for sz in (-1, 1):
            reed(h, xc + sx * 5.4 - 1.2, xc + sx * 5.4 + 1.2, 0.0, 11.0, zc + sz * 5.4 - 1.2, zc + sz * 5.4 + 1.2,
                 GOLD_DEEP, studs=False)
            coat(hbox(h, xc + sx * 5.4 - 1.3, xc + sx * 5.4 + 1.3, 5.4, 6.6, zc + sz * 5.4 - 1.3, zc + sz * 5.4 + 1.3,
                      CLOTH[(sx + sz + 2) % 7], collide=False), AGUAYO[0])
    reed(h, xc - 6.8, xc + 6.8, 11.0, 13.0, zc - 6.8, zc + 6.8, STRAW, studs=False)
    for side, x, z in (("in", xc - 6.8, zc), ("out", xc + 6.8, zc), ("z-", xc, zc - 6.8), ("z+", xc, zc + 6.8)):
        hpanel(h, x, 12.0, z, 11.0, 1.4, side, PINK if side in ("in", "out") else TURQ, AGUAYO[1])
    _deckmat(h, xc, zc, y)
    for za, zb in ((-7.0, -6.2), (6.2, 7.0)):
        reed(h, xc - 7.0, xc + 7.0, y, y + 2.0, zc + za, zc + zb, GOLD_DEEP)
    # the mast behind the path, and the machine on it
    pole(h, xc, y, 31.0, zc + 5.4, 1.2, "#c8d2dc", material="metal")
    b.rig("totora_windmill", h.x(xc), 32.0, zc + 4.2, yaw=math.pi, r=10.5, seed=1.0 + h.sx * 0.2)
    hbox(h, xc + 2.6, xc + 5.4, y, y + 2.4, zc + 3.6, zc + 6.0, "#6f8aa8", material="metal", studs=True)
    hpanel(h, xc + 4.0, y + 1.4, zc + 3.6, 2.4, 1.0, "z-", "#fff4d8", kit.sign_decal("230 V", "#ffd21f", "#1b1d20", 2.4))


def _fish_tower(b, h: Half) -> None:
    """The fish tower: a trout stood on its tail, silver and orange, its
    mouth wide open at the sky -- and the lookout is in the mouth."""
    xc, zc = FISH
    y = T3
    S1, S2, S3 = "#23b9c9", "#4fd6d8", "#1493b4"

    def scales(x0, x1, y0, y1, z0, z1, c, **kw):
        coat(hbox(h, xc + x0, xc + x1, y0, y1, zc + z0, zc + z1, c, **kw), "totora_scale")
    # the tail it stands on
    for za, zb, c in ((-8.4, -3.6, ORANGE), (3.6, 8.4, ORANGE)):
        coat(hbox(h, xc - 1.8, xc + 1.8, SHORE, 7.2, zc + za, zc + zb, c), "totora_feather")
        coat(hbox(h, xc - 1.6, xc + 1.6, 7.2, 8.8, zc + (za if za < 0 else za + 2.2), zc + (za + 2.6 if za < 0 else zb), YELLOW),
             "totora_feather")
    scales(-3.0, 3.0, SHORE, 8.4, -3.6, 3.6, S3)
    scales(-4.2, 4.2, 8.4, 10.8, -5.0, 5.0, S1)
    scales(-5.6, 5.6, 10.8, 13.0, -6.2, 6.2, S2)
    _deckmat(h, xc, zc, y)
    # fins: one down its back, one below, one held out at the side
    coat(hbox(h, xc - 0.8, xc + 0.8, 9.0, 12.8, zc + 6.2, zc + 10.4, ORANGE), "totora_feather")
    coat(hbox(h, xc - 0.8, xc + 0.8, 9.6, 12.4, zc - 9.6, zc - 6.2, ORANGE), "totora_feather")
    for sx in (-1, 1):
        coat(h.box(xc + sx * 6.6, 11.0, zc - 0.6, 0.6, 5.0, 4.2, ORANGE, r=[0.5, 0.0, sx * 0.5], collide=False),
             "totora_feather")
    # the lips, the bones of its jaw, and the upper half of its head for a roof
    hbox(h, xc - 7.6, xc + 7.6, y - 1.0, y + 1.9, zc + 7.0, zc + 7.6, "#ff9a4a")
    for xa, xb in ((xc - 7.6, xc - 3.6), (xc + 3.6, xc + 7.6)):
        hbox(h, xa, xb, y - 1.0, y + 1.9, zc - 7.6, zc - 7.0, "#ff9a4a")
    for sx in (-1, 1):
        for sz in (-1, 1):
            pole(h, xc + sx * 6.3, y, 23.0, zc + sz * 6.3, 1.0, "#d8f4f0")
    scales(-7.8, 7.8, 23.0, 26.4, -7.8, 7.8, S1, studs=True)
    scales(-6.2, 6.2, 26.4, 28.8, -6.0, 6.0, S2, studs=True)
    scales(-3.8, 3.8, 28.8, 30.6, -3.6, 3.6, S3, studs=True)
    for sx in (-1, 1):
        for k in range(5):
            h.box(xc + sx * 7.3, 22.5, zc - 5.6 + 2.8 * k, 0.6, 1.0, 1.1, WHITE, collide=False)
    for side, x in (("in", xc - 7.8), ("out", xc + 7.8)):
        hpanel(h, x, 24.8, zc + 3.2, 3.6, 3.0, side, WHITE)
        sgn = -1.0 if side == "in" else 1.0
        hpanel(h, x + sgn * 0.12, 24.8, zc + 3.2, 2.2, 2.2, side, YELLOW)
        hpanel(h, x + sgn * 0.24, 24.8, zc + 3.4, 1.2, 1.6, side, "#14202c")
        hpanel(h, x, 24.6, zc - 3.6, 4.4, 1.0, side, PINK)
    # down to the village
    hstair_z(h, zc - 7.0, zc - 19.0, xc - 3.5, xc + 3.5, y, VIL, WOOD_LIGHT, fill=VIL, rise=1.36, studs=True)
    for sx in (-1, 1):
        x = xc + sx * 3.9
        hbox(h, *sorted((x - 0.3, x + 0.3)), VIL, y + 2.2, zc - 8.0, zc - 7.6, WOOD_DARK)


def _llama_tower(b, h: Half) -> None:
    """The llama tower: a llama of reeds as big as a bus, and you ride in the
    hollow of its back."""
    xc, zc = LLAMA
    y = T3
    W1, W2 = "#fff6e2", "#f1dcb4"
    for sx in (-1, 1):
        for sz in (-1, 1):
            coat(hbox(h, xc + sx * 5.2 - 1.6, xc + sx * 5.2 + 1.6, SHORE, 13.0, zc + sz * 5.4 - 1.5, zc + sz * 5.4 + 1.5,
                      W2), "totora_wool")
            hbox(h, xc + sx * 5.2 - 1.8, xc + sx * 5.2 + 1.8, SHORE, 5.6, zc + sz * 5.4 - 1.7, zc + sz * 5.4 + 1.7, BLACK)
    _deckmat(h, xc, zc, y)
    # its flanks: high enough to hide behind
    for sz in (-1, 1):
        a, c = sorted((zc + sz * 7.0, zc + sz * 8.6))
        if sz > 0:
            for xa, xb in ((xc - 7.4, xc - 3.8), (xc + 3.8, xc + 7.4)):
                coat(hbox(h, xa, xb, 11.4, y + 2.6, a, c, W1, studs=True), "totora_wool")
        else:
            coat(hbox(h, xc - 7.4, xc + 7.4, 11.4, y + 2.6, a, c, W1, studs=True), "totora_wool")
            coat(hbox(h, xc - 3.4, xc + 3.4, 11.0, y + 2.9, a - 0.2, c + 0.2, PINK, collide=False), AGUAYO[2])
    # the chest, the neck, and the head the client draws, chewing
    coat(hbox(h, xc - 10.4, xc - 7.0, 11.0, y + 4.0, zc - 5.0, zc + 5.0, W1, studs=True), "totora_wool")
    coat(hbox(h, xc - 11.4, xc - 7.4, y + 4.0, 26.0, zc - 2.8, zc + 2.8, W1), "totora_wool")
    coat(hbox(h, xc - 11.7, xc - 7.1, 20.0, 21.6, zc - 3.1, zc + 3.1, h.colour, collide=False), "totora_weave")
    hbox(h, xc - 15.0, xc - 6.4, 26.0, 35.0, zc - 3.4, zc + 3.4, "#ffffff", alpha=0.0)
    b.rig("totora_llamahead", h.x(xc - 9.4), 26.0, zc, yaw=h.yaw_in, s=3.1)
    coat(hbox(h, xc + 7.4, xc + 9.4, 12.0, 16.4, zc + 5.4, zc + 7.6, W2), "totora_wool")
    # an awning over your head
    for sx in (-1, 1):
        for sz in (-1, 1):
            pole(h, xc + sx * 6.4, y, 23.4, zc + sz * 6.3, 0.7, WOOD_DARK)
    for i in range(4):
        u0, u1 = -7.6 + 3.8 * i, -7.6 + 3.8 * (i + 1)
        coat(hbox(h, xc - 7.4, xc + 7.4, 23.4 + 0.5 * min(i, 3 - i), 23.9 + 0.5 * min(i, 3 - i), zc + u0, zc + u1,
                  (ORANGE, PINK)[i % 2]), "totora_awning")
    hstair_z(h, zc + 7.0, zc + 19.0, xc - 3.5, xc + 3.5, y, VIL, WOOD_LIGHT, fill=VIL, rise=1.36, studs=True)


def _heron_tower(b, h: Half) -> None:
    """The heron's nest: a heron of reeds stood over the crystal pool,
    dipping for frogs that are bigger than it is."""
    xc, zc = HERON
    y = HERON_Y
    reed(h, xc - 5.4, xc + 5.4, 0.0, 4.0, zc - 5.4, zc + 5.4, SOAKED, studs=False)
    reed(h, xc - 4.4, xc + 4.4, 4.0, y - 3.0, zc - 4.4, zc + 4.4, GOLD_DEEP, studs=False)
    for k in range(3):
        coat(hbox(h, xc - 4.5, xc + 4.5, 4.6 + 1.9 * k, 5.4 + 1.9 * k, zc - 4.5, zc + 4.5, (GREEN_LIGHT, PINK, TURQ)[k],
                  collide=False), AGUAYO[k])
    reed(h, xc - 6.2, xc + 6.2, y - 3.0, y - 1.2, zc - 6.2, zc + 6.2, STRAW, studs=False)
    _deckmat(h, xc, zc, y)
    # twigs round the rim: cover
    for xa, xb, za, zb in ((xc - 7.0, xc - 3.6, zc + 6.0, zc + 7.0), (xc + 1.6, xc + 7.0, zc + 6.0, zc + 7.0),
                           (xc + 6.0, xc + 7.0, zc - 5.0, zc + 6.0), (xc - 7.0, xc - 4.4, zc - 7.0, zc - 6.0),
                           (xc + 4.4, xc + 7.0, zc - 7.0, zc - 6.0)):
        reed(h, xa, xb, y, y + 2.2, za, zb, STRAW)
    # four legs (it stands on two; the other two are holding up the roof)
    for sx in (-1, 1):
        for sz in (-1, 1):
            pole(h, xc + sx * 5.2, y, 23.0, zc + sz * 4.6, 0.9, "#4a5a78")
    B1, B2, B3 = "#8fa8d8", "#b8c8ec", "#6a83bc"
    for x0, x1, y0, y1, w, c in ((-7.6, 7.2, 23.0, 25.4, 5.6, B1), (-6.0, 6.8, 25.4, 27.6, 4.8, B2),
                                 (-3.6, 5.0, 27.6, 29.0, 3.4, B1)):
        coat(hbox(h, xc + x0, xc + x1, y0, y1, zc - w, zc + w, c, studs=True), "totora_feather")
    for sz in (-1, 1):
        coat(h.box(xc - 1.4, 25.6, zc + sz * 5.5, 13.0, 4.0, 0.7, B3, r=[0.0, 0.0, 0.14], collide=False), "totora_feather")
    for k in range(3):
        coat(h.box(xc - 9.4, 24.4 - 0.5 * k, zc - 2.2 + 2.2 * k, 6.0, 0.6, 1.8, (B3, "#2c3858", B3)[k], r=[0.0, 0.0, 0.3],
                   collide=False), "totora_feather")
    b.rig("totora_heron", h.x(xc + 6.2), 26.6, zc, yaw=h.yaw_out, seed=h.sx * 1.0)


# ================================================================= village
RIM_BANDS = ((-94.0, -82.0, 200.0, 280.0), (-82.0, -64.0, 184.0, 292.0), (-64.0, 64.0, 174.0, 296.0),
             (64.0, 82.0, 184.0, 292.0), (82.0, 94.0, 200.0, 280.0))
MID_BANDS = ((-88.0, -78.0, 204.0, 276.0), (-78.0, -60.0, 188.0, 288.0), (-60.0, 60.0, 178.0, 292.0),
             (60.0, 78.0, 188.0, 288.0), (78.0, 88.0, 204.0, 276.0))
TOP_BANDS = ((-82.0, -74.0, 208.0, 272.0), (-74.0, -56.0, 192.0, 284.0), (-56.0, 56.0, 182.0, 288.0),
             (56.0, 74.0, 192.0, 284.0), (74.0, 82.0, 208.0, 272.0))


def _village(b, h: Half) -> None:
    """The island itself: soaked reeds under the lake, the green rim, two
    more seasons laid on top, and the newest of all in heaps for the houses."""
    shaft = h.r(WELL_CUT, WELL_X[1], -5.0, 5.0)
    mouth = h.r(216.0, WELL_X[1], -5.0, 5.0)
    ringed(h, RIM_BANDS, MID_BANDS, 0.0, SHORE, (GREEN, "#8abc30", GREEN_LIGHT, "#a4cc3a"), [shaft])
    ringed(h, MID_BANDS, TOP_BANDS, SHORE, 3.4, (GOLD_DEEP, "#dc8f1c", "#f0a62a"), [shaft])
    for z0, z1, x0, x1 in TOP_BANDS:
        mats(h, x0, x1, z0, z1, 3.4, VIL, holes=[mouth], seed=int(z0) % 2)


def _village_life(b, h: Half) -> None:
    """The village about its bird: the houses up on their heaps, the school,
    the radio, the square by the shore, the yards behind."""
    _square(b, h)
    _under_wings(b, h)
    _backyards(b, h)
    _school(b, h)
    _radio(b, h)
    for x, z, side in ((206.0, 26.0, "in"), (206.0, -26.0, "in"), (259.0, 24.0, "z-"), (259.0, -24.0, "z+"), (196.0, 6.4 + 60.0, "in")):
        solar_lamp(h, x, z, VIL, side)


def _square(b, h: Half) -> None:
    """The square by the shore: boats drawn up, fish on the racks, a ring of
    people round the fire, and the two pumas who were the first village's
    boats and will not be broken up."""
    y = VIL
    # the fire in the middle, stones round it, logs to sit on
    hbox(h, 187.6, 191.6, y, y + 1.0, -2.0, 2.0, ROCK_DARK, studs=True)
    hbox(h, 188.4, 190.8, y + 1.0, y + 1.06, -1.2, 1.2, "#ff7d1c", material="neon", collide=False)
    b.rig("totora_fire", h.x(189.6), y + 1.0, 0.0, seed=h.sx * 1.7, s=1.3)
    for x0, x1, z0, z1 in ((184.6, 186.0, -3.4, 3.4), (187.0, 192.4, 4.6, 6.0), (187.0, 192.4, -6.0, -4.6)):
        reed(h, x0, x1, y, y + 1.4, z0, z1, GOLD_DEEP)
    vendor(h, 189.0, 5.3, y + 0.0, "z-", 11.3, job="sit", seat=1.4)
    vendor(h, 191.0, -5.3, y + 0.0, "z+", 12.9, job="sit", seat=1.4)
    # two old puma prows, stood up on the shore either side
    for sz in (-1, 1):
        z = sz * 15.0
        for x0, x1, y0, y1, w, c in ((181.4, 188.0, y, y + 2.6, 2.6, GOLD_DEEP), (181.0, 185.4, y + 2.6, y + 6.6, 2.3, GOLD),
                                     (179.6, 185.0, y + 6.6, y + 10.0, 2.7, GOLD_LIGHT), (178.4, 179.6, y + 6.8, y + 8.4, 1.7, GOLD_PALE)):
            reed(h, x0, x1, y0, y1, z - w, z + w, c, studs=False)
        for s in (-1, 1):
            hbox(h, 182.6, 184.0, y + 10.0, y + 11.4, z + s * 1.9 - 0.7, z + s * 1.9 + 0.7, GOLD_DEEP)
            hpanel(h, 179.6, y + 8.9, z + s * 1.4, 1.2, 0.9, "in", "#7dff5a", material="neon", d=0.14)
        coat(hbox(h, 180.9, 185.6, y + 4.8, y + 5.8, z - 2.45, z + 2.45, h.colour, collide=False), "totora_weave")
    # fish drying on the racks: cover you can see through
    for x, z in ((198.6, 30.0), (198.6, 41.0), (197.0, -31.0)):
        for dz in (-4.0, 0.0, 4.0):
            pole(h, x, y, y + 5.6, z + dz, 0.5, WOOD)
        for yy in (2.6, 5.2):
            hbox(h, x - 0.2, x + 0.2, y + yy, y + yy + 0.35, z - 4.4, z + 4.4, WOOD_LIGHT)
            for i in range(6):
                zz = z - 3.5 + 1.4 * i
                coat(hbox(h, x - 0.14, x + 0.14, y + yy - 1.5, y + yy, zz - 0.42, zz + 0.42, ("#ff9a6a", "#a8d8e8", "#ffd86a")[i % 3]),
                     "totora_scale")
        hbox(h, x - 1.0, x + 1.0, y, y + 1.3, z - 4.2, z + 4.2, STRAW, studs=True)
    # the weavers, making some more village
    hbox(h, 193.0, 200.0, y, y + 0.5, 15.0, 22.0, GREEN_LIGHT, studs=True)
    coat(hbox(h, 193.5, 199.5, y + 0.5, y + 0.9, 15.5, 21.5, GOLD_PALE), "totora_mat")
    vendor(h, 196.5, 23.4, y, "z-", 13.1, job="bind")
    vendor(h, 201.6, 18.4, y, "in", 14.7, job="weave")
    bundles(h, 206.4, 40.0, y, "z", rows=(2, 1), length=8.0)
    # south: what the tourists come for
    stall(h, 205.4, -37.6, y, PINK, "cloth", w=8.0, side="in", name="RECUERDOS")
    vendor(h, 207.2, -37.6, y, "in", 15.9)
    stall(h, 205.4, -47.6, y, TURQ, "hats", w=8.0, side="in", name="GORROS")
    vendor(h, 207.2, -47.6, y, "in", 16.3)
    boat_dry(h, 189.0, -23.6, y)
    crate(h, 194.4, -41.0, y, 2.6)
    basket(h, 194.6, -37.6, y, ORANGE)
    for x, z, s in ((180.8, 28.0, 1.0), (182.8, 31.4, 0.8), (208.8, 14.8, 0.8), (181.0, -29.0, 0.9)):
        stook(h, x, z, y if x > 182.5 else 3.4, s)
    b.rig("totora_bunting", h.x(192.0), 14.0, 49.0, q=[h.x(200.8), 21.0, 7.6], seed=1.0 + h.sx)
    b.rig("totora_bunting", h.x(189.0), 14.4, -49.4, q=[h.x(200.8), 21.0, -7.6], seed=2.0 + h.sx)


def _under_wings(b, h: Half) -> None:
    """Under the condor's wings: the weaving sheds on the north side, the
    kitchen on the south, the street running through behind the feathers."""
    y = VIL
    # north: looms along the back, cloth hung to dry from the wing
    for k, x in enumerate((222.0, 231.0)):
        z = 31.6
        for dx in (-2.6, 2.6):
            pole(h, x + dx, y, y + 6.4, z, 0.5, WOOD)
        hbox(h, x - 3.0, x + 3.0, y + 6.0, y + 6.5, z - 0.35, z + 0.35, WOOD_DARK)
        hbox(h, x - 3.0, x + 3.0, y + 1.0, y + 1.5, z - 0.35, z + 0.35, WOOD_DARK)
        coat(hbox(h, x - 2.3, x + 2.3, y + 1.5, y + 6.0, z - 0.1, z + 0.1, CLOTH[k * 2]), AGUAYO[k])
        vendor(h, x, z - 2.2, y, "z+", 17.0 + k * 1.9, job="weave")
    for k, (x, z) in enumerate(((219.6, 23.0), (226.0, 26.0), (235.4, 22.6), (248.6, 27.0))):
        hbox(h, x - 2.0, x + 2.0, 14.0, 14.4, z - 0.2, z + 0.2, WOOD_DARK, collide=False)
        coat(hbox(h, x - 1.8, x + 1.8, 10.4, 14.0, z - 0.08, z + 0.08, CLOTH[(k + 3) % 7], collide=False), AGUAYO[k % 3])
    for x, z, c in ((240.0, 32.2, PURPLE), (242.8, 32.6, YELLOW), (216.0 + 2.6, 32.0, TURQ)):
        basket(h, x, z, y, c)
    vendor(h, 246.0, 31.0, y, "in", 21.7, job="spin")
    # south: the kitchen: a clay stove down the wall, long tables, corn in the rafters
    hbox(h, 219.0, 233.0, y, y + 2.4, -33.8, -31.2, "#c8683a", studs=True)
    for k, x in enumerate((221.6, 226.0, 230.4)):
        h.cyl(x, y + 3.2, -32.5, 2.4, 1.6, 2.4, ("#3a2c28", "#8a4a2a", "#3a2c28")[k])
        h.cyl(x, y + 4.02, -32.5, 1.9, 0.1, 1.9, (ORANGE, "#e8d8a0", LIME)[k], collide=False)
        hpanel(h, x, y + 0.9, -31.2, 1.4, 1.0, "z+", "#ff7d1c", material="neon", d=0.08)
    vendor(h, 225.0, -29.4, y, "z-", 18.3, job="stir")
    b.rig("totora_smoke", h.x(226.0), y + 4.2, -32.5, seed=5.0 + h.sx, small=1)
    for x in (221.6, 231.4):
        hbox(h, x - 3.0, x + 3.0, y, y + 2.1, -25.4, -23.0, WOOD, studs=True)
        coat(hbox(h, x - 3.1, x + 3.1, y + 2.1, y + 2.25, -25.5, -22.9, WHITE, collide=False), AGUAYO[1])
        for z in (-27.0, -21.4):
            hbox(h, x - 2.8, x + 2.8, y, y + 1.2, z - 0.6, z + 0.6, WOOD_LIGHT, studs=True)
    vendor(h, 220.0, -27.0, y, "z+", 19.9, job="sit", seat=1.2)
    vendor(h, 232.6, -21.4, y, "z-", 20.3, job="sit", seat=1.2)
    hpanel(h, 236.0, y + 5.2, -18.0, 4.4, 4.6, "z-", "#5d3a20", "totora_menu", d=0.2)
    for i in range(9):
        x = 218.6 + 2.2 * i
        h.box(x, 13.9 - 0.3 * (i % 2), -28.6, 0.7, 1.9, 0.7, (YELLOW, "#ff9a2a", "#8332d8")[i % 3], collide=False, r=[0.0, 0.3 * i, 0.12])
    hbox(h, 217.4, 238.0, 14.7, 15.0, -28.75, -28.45, WOOD_DARK, collide=False)
    crate(h, 246.4, -31.4, y, 2.8)
    crate(h, 249.0, -31.0, y, 2.2, WOOD)
    basket(h, 236.8, -32.0, y, "#b98a54")


def _backyards(b, h: Half) -> None:
    """Behind the bird: houses on their heaps, a palace for the guinea pigs,
    potatoes in steps, washing."""
    y = VIL
    # ---- north
    top = mound(h, 264.0, 287.0, 18.0, 41.0, y, n=2, rise=1.3, inset=3.4)
    house(h, 271.0, 283.6, 24.0, 35.0, top, "in", k=0, high=8.0)
    house(h, 268.0, 283.0, 47.0, 57.0, y, "z-", k=3, high=8.0)
    _cuy_palace(b, h, 259.4, 49.4, y)
    b.rig("totora_laundry", h.x(261.0), y + 6.2, 62.0, yaw=0.0, w=12.0, seed=h.sx + 2.0)
    for x in (255.0, 267.0):
        pole(h, x, y, y + 6.6, 62.0, 0.5, WOOD)
    for x, z, s in ((286.0, 45.4, 0.9), (265.6, 45.0, 0.9)):
        stook(h, x, z, y, s)
    # ---- south: potato steps, a house, the bicycle that is mostly reeds
    for k in range(3):
        a, c = 264.0 + 5.4 * k, 287.0
        hbox(h, a, c, y + 1.3 * k, y + 1.3 * (k + 1), -41.0 + 1.6 * k, -18.0, ("#8a5a34", "#7a4e2c", "#6b4426")[k], studs=True)
        reed(h, a - 0.6, a, y + 1.3 * k, y + 1.3 * (k + 1) + 0.3, -41.0 + 1.6 * k, -18.0, STRAW)
        for i in range(7):
            z = -38.0 + 1.6 * k + 2.8 * i
            if z < -19.0:
                h.box(a + 2.4, y + 1.3 * (k + 1) + 0.6, z, 1.4, 1.2, 1.4, (GREEN_DARK, "#5aa03a", "#78b848")[(i + k) % 3], collide=False,
                      r=[0.1, 0.5 * i, 0.14])
                if (i + k) % 2:
                    h.box(a + 2.4, y + 1.3 * (k + 1) + 1.4, z, 0.55, 0.5, 0.55, (WHITE, "#b488ff")[i % 2], collide=False, r=[0.2, 0.4, 0.3])
    house(h, 268.0, 283.0, -57.0, -47.0, y, "z+", k=5, high=8.0)
    vendor(h, 262.0, -34.0, y, "out", 22.1, job="stir")
    for x, z, c in ((262.2, -44.4, "#b98a54"), (264.6, -44.8, "#6a2a8a")):
        basket(h, x, z, y, c)
    _motorbike(h, 257.6, -46.0, y)
    # clay ovens, bread in
    for x, z in ((254.6, -60.0), (259.4, -60.4)):
        h.box(x, y + 0.7, z, 4.2, 1.4, 4.2, ROCK_DARK, studs=True)
        hbox(h, x - 1.8, x + 1.8, y + 1.4, y + 3.0, z - 1.8, z + 1.8, "#c8683a")
        hbox(h, x - 1.2, x + 1.2, y + 3.0, y + 3.9, z - 1.2, z + 1.2, "#b85a30")
        hpanel(h, x, y + 2.1, z + 1.8, 1.4, 1.1, "z+", "#ff9a2a", material="neon", d=0.08)
    b.rig("totora_smoke", h.x(254.6), y + 3.9, -60.0, seed=7.0 + h.sx)
    # the far shore of the village, where nobody goes: her
    a_llama(h, 290.0, 8.0, 3.4, "out", coat=2, k=5)
    a_llama(h, 276.0, 62.4, y, "in", coat=3, k=1, lie=True)
    a_llama(h, 209.0, 66.0, y, "z+", coat=0, k=6)
    a_llama(h, 262.0, -20.0, y, "in", coat=1, k=2)


def _cuy_palace(b, h: Half, x, z, y) -> None:
    """A palace for guinea pigs: towers, a gate, washing of its own, a
    little flag.  They are very well thought of."""
    for x0, x1, z0, z1, t, c in ((-3.4, 3.4, -3.4, 3.4, 1.6, WHITE), (-2.2, 2.2, -2.2, 2.2, 3.2, "#ffd9e8")):
        hbox(h, x + x0, x + x1, y, y + t, z + z0, z + z1, c, studs=True)
    for dx in (-3.0, 3.0):
        for dz in (-3.0, 3.0):
            hbox(h, x + dx - 0.7, x + dx + 0.7, y, y + 3.0, z + dz - 0.7, z + dz + 0.7, PINK)
            h.cone(x + dx, y + 3.7, z + dz, 1.9, 1.4, 1.9, TURQ, collide=False)
    h.cone(x, y + 4.4, z, 3.6, 2.4, 3.6, CRIMSON, collide=False)
    pole(h, x, y + 5.0, y + 7.0, z, 0.12, WOOD_DARK, collide=False)
    hbox(h, x, x + 1.0, y + 6.3, y + 6.9, z - 0.05, z + 0.05, h.colour, collide=False)
    for side, dx, dz in (("in", -3.4, 0.0), ("out", 3.4, 0.0), ("z-", 0.0, -3.4), ("z+", 0.0, 3.4)):
        hpanel(h, x + dx, y + 0.55, z + dz, 1.3, 1.1, side, "#3a2620", d=0.08)
        hpanel(h, x + dx * 0.647, y + 2.4, z + dz * 0.647, 0.7, 0.7, side, YELLOW, d=0.08)
    hpanel(h, x, y + 1.32, z - 3.4, 4.6, 0.5, "z-", "#fff4d8", kit.sign_decal("PALACIO DE LOS CUYES", "#fff4d8", SIGN_RED, 9.0), d=0.14)
    b.rig("totora_cuyes", h.x(x), y, z, seed=h.sx + 3.0)


def _motorbike(h, x, z, y):
    """A motorbike woven out of reeds.  It does not go.  It is beautiful."""
    for dx in (-2.3, 2.3):
        h.cyl(x + dx, y + 1.3, z, 2.6, 0.6, 2.6, STRAW, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        h.cyl(x + dx, y + 1.3, z, 1.0, 0.7, 1.0, GREEN_LIGHT, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    reed(h, x - 3.2, x + 3.2, y, y + 1.1, z - 0.5, z + 0.5, GOLD_DEEP, studs=False)
    reed(h, x - 1.4, x + 1.0, y + 1.1, y + 2.4, z - 0.6, z + 0.6, GOLD)
    reed(h, x - 2.2, x + 0.2, y + 2.4, y + 3.0, z - 0.6, z + 0.6, PINK)
    reed(h, x + 0.8, x + 2.0, y + 2.2, y + 3.5, z - 0.4, z + 0.4, GOLD_LIGHT)
    hbox(h, x + 1.3, x + 1.7, y + 3.5, y + 3.8, z - 1.5, z + 1.5, WOOD_DARK)
    hbox(h, x + 2.0, x + 2.4, y + 2.6, y + 3.3, z - 0.35, z + 0.35, YELLOW, material="neon", collide=False)


def _school(b, h: Half) -> None:
    """The school: benches, a blackboard, a globe, and the door always open
    in case of condors."""
    x0, x1, z0, z1, y = 248.0, 272.0, 65.0, 81.0, VIL
    top = shed(h, x0, x1, z0, z1, y, 10.4, {"in": [(69.6, 76.4, y, y + 8.6)], "z-": [(260.0, 267.0, y, y + 8.6), (251.4, 256.0, y + 3.0, y + 7.0)],
                                            "out": [(69.6, 76.4, y, y + 8.6)]}, k=1)
    hpanel(h, 253.4, y + 5.4, z1 - 1.6, 7.4, 4.8, "z-", "#8f5c34", "totora_blackboard", d=0.24)
    for i in range(3):
        for j in range(2):
            x, z = 253.6 + 5.8 * i, 70.6 + 3.8 * j
            if i == 2 and j == 0:
                continue
            hbox(h, x - 1.6, x + 1.6, y, y + 1.7, z - 0.7, z + 0.7, WOOD_LIGHT, studs=True)
            hbox(h, x - 0.7, x + 0.3, y + 1.7, y + 1.78, z - 0.4, z + 0.4, (WHITE, YELLOW, PINK)[i], collide=False)
    hbox(h, 266.4, 268.4, y, y + 2.2, z1 - 4.0, z1 - 2.0, WOOD, studs=True)
    h.sphere(267.4, y + 3.3, z1 - 3.0, 2.0, 2.0, 2.0, "#2a8ae0")
    hpanel(h, 266.0, y + 7.2, z1 - 1.6, 6.0, 2.0, "z-", "#fff4d8", kit.sign_decal("NO SOPLAR (no blowing)", "#fff4d8", SIGN_RED, 3.0), d=0.14)
    for k, x in enumerate((258.4, 262.4)):
        hpanel(h, x, y + 5.0, z1 - 1.6, 2.6, 3.4, "z-", (PINK, TURQ)[k], ("totora_frogposter", "totora_raceposter")[k], d=0.14)
    kit.board_letters(b, h.x(254.4), y + 9.2, z0, "ESCUELA", 1.7, SIGN_RED, YELLOW, facing="z-", solid=False, depth=0.14)
    kit.strip_light(b, h.x(260.0), 73.0, top, 12.0, "x", LAMP)
    vendor(h, 250.8, 72.8, y, "out", 23.7, job="sell")
    hbox(h, 274.6, 276.0, y, y + 14.0, 72.3, 73.7, "#8a98a8", material="metal")
    b.rig("totora_flagpole", h.x(275.3), y + 14.0, 73.0, team=h.team, seed=h.sx + 1.0)


def _radio(b, h: Half) -> None:
    """Radio Totora, 94.2: a desk, a lot of records, a mast; all frogs, all
    the time."""
    x0, x1, z0, z1, y = 248.0, 272.0, -81.0, -65.0, VIL
    top = shed(h, x0, x1, z0, z1, y, 10.4, {"in": [(-76.4, -69.6, y, y + 8.6)], "z+": [(260.0, 267.0, y, y + 8.6), (251.4, 256.0, y + 3.0, y + 7.0)],
                                            "out": [(-76.4, -69.6, y, y + 8.6)]}, k=2)
    hbox(h, 252.0, 262.0, y, y + 2.4, z0 + 2.0, z0 + 4.4, WOOD, studs=True)
    hbox(h, 252.8, 256.4, y + 2.4, y + 3.6, z0 + 2.2, z0 + 3.8, "#3a4454")
    for k in range(5):
        hpanel(h, 253.2 + 0.7 * k, y + 3.0, z0 + 3.8, 0.4, 0.4, "z+", (YELLOW, LIME, PINK, AQUA, ORANGE)[k], material="neon", d=0.08)
    for x in (258.6, 261.0):
        h.cyl(x, y + 2.5, z0 + 3.2, 1.9, 0.2, 1.9, "#1b1d20", collide=False)
        h.cyl(x, y + 2.62, z0 + 3.2, 0.6, 0.06, 0.6, PINK, collide=False)
    vendor(h, 257.4, z0 + 5.8, y, "z-", 24.1, job="sell")
    hpanel(h, 257.0, y + 6.6, z0 + 1.6, 7.0, 2.6, "z+", "#d8203a", kit.sign_decal("AL AIRE", "#d8203a", "#ffffff", 2.7), d=0.2, material="neon")
    for i in range(6):
        for j in range(3):
            hpanel(h, 264.0 + 1.0 * i, y + 2.0 + 2.0 * j, z0 + 1.6, 0.8, 1.8, "z+", CLOTH[(i * 3 + j * 2) % 7], d=0.5 + 0.1 * (i % 2))
    hbox(h, 263.2, 270.0, y, y + 1.0, z0 + 1.6, z0 + 2.6, WOOD_DARK)
    kit.board_letters(b, h.x(254.4), y + 9.2, z1, "RADIO 94.2", 1.45, SIGN_RED, YELLOW, facing="z+", solid=False, depth=0.14)
    kit.strip_light(b, h.x(260.0), -73.0, top, 12.0, "x", LAMP)
    # the mast: three lengths, guy ropes, a box of frogs at the foot
    for k, (w, y0, y1) in enumerate(((1.8, y, 20.0), (1.3, 20.0, 33.0), (0.8, 33.0, 45.0))):
        hbox(h, 277.0 - w / 2.0, 277.0 + w / 2.0, y0, y1, -72.0 - w / 2.0, -72.0 + w / 2.0, ("#d8203a", WHITE, "#d8203a")[k], material="metal")
    hbox(h, 275.2, 278.8, y, y + 2.6, -73.8, -70.2, "#8a98a8", material="metal", studs=True)
    b.rig("totora_radio", h.x(277.0), 45.0, -72.0, speaker_p=[h.x(248.0), y + 9.6, -66.4], seed=h.sx + 5.0)
    # the dish, pointed at the other village
    hbox(h, 246.9, 248.1, y + 9.0, y + 10.4, -67.0, -65.6, "#3a4454", collide=False)


# ================================================================== condor
ARM = ((12.0, 23.0), (20.0, 25.4), (30.0, 28.0), (42.0, 29.2), (52.0, 28.0), (61.0, 24.4),
       (69.0, 18.6), (75.0, 13.0), (81.0, 8.4))
FACE = (213.4, 216.4)                 # the wings' leading edge
# the long feathers over the arm: how far out each is rooted, how far it
# leans, how long it is
FAN = ((20.5, 1.0, 20.0), (26.5, 6.0, 24.0), (32.5, 12.0, 27.5), (38.5, 19.0, 30.0), (44.5, 27.0, 31.5),
       (50.5, 35.0, 31.0), (56.5, 43.0, 29.5), (62.0, 50.0, 27.5), (67.5, 57.0, 25.0), (72.5, 63.0, 22.0))
BLACK = "#3d2a1c"
BLACKS = ("#7a4a1c", "#5c3512", "#6a3f16")


def _arm(z):
    """How high the wing's arm is carried, ``z`` out from the bird's spine."""
    for (za, ya), (zb, yb) in zip(ARM, ARM[1:]):
        if z <= zb:
            return ya + (yb - ya) * (z - za) / (zb - za)
    return ARM[-1][1]


def _wing_row(k):
    """Row ``k`` (1 is at the shoulder) of a wing: x0, x1, z0, z1, top."""
    return FACE[1], 255.0 - 1.2 * k, 18.0 + ROW * (k - 1), 18.0 + ROW * k, DECK - RISE * k


def _condor(b, h: Half) -> None:
    """The great condor: a hall for a body, wings you walk up a row of
    feathers at a time, the long feathers standing over them, a fan of a tail
    down the back, the neck rearing at the front with the ruff round it --
    and the flag between the wings."""
    x0, x1, hz = BODY
    roof = DECK - 1.4
    # ---- the body: matting walls, bundles lashed round the outside
    doors_in = [(6.5, 13.5, VIL - 1.0, VIL + 9.2), (-13.5, -6.5, VIL - 1.0, VIL + 9.2)]
    door_out = [(-5.0, 5.0, VIL - 1.0, VIL + 9.2)]
    lo, hi = h.xs(x0 + 2.0, x1 - 2.0)
    d0, d1 = h.xs(238.0, 248.0)
    with coated(b, "totora_mat"):
        holed_wall(b, "z", h.x(x0 + 1.0), 2.0, -hz, hz, VIL, roof, GOLD_LIGHT, holes=doors_in)
        holed_wall(b, "z", h.x(x1 - 1.0), 2.0, -hz, hz, VIL, roof, GOLD_LIGHT, holes=door_out)
        for sz in (-1, 1):
            holed_wall(b, "x", sz * (hz - 1.0), 2.0, lo, hi, VIL, roof, GOLD_LIGHT,
                       holes=[(d0, d1, VIL - 1.0, VIL + 9.2)])
    # ---- the altar deck, and the hatch in it
    hatch = h.r(238.0, 252.0, -16.0, -10.0)
    for (a, c, e, f), i, j in cells((x0, x1, -hz, hz), 12.4):
        for piece in carve(h.r(a, c, e, f), [hatch]):
            coat(slab(b, piece, DECK, 1.4, (GOLD_PALE, GOLD_LIGHT)[(i + j) % 2], studs=True),
                 "totora_reed" if (i + j) % 2 else "totora_reedz")
    hstair_x(h, 258.0, 238.0, -16.0, -10.0, VIL, DECK, WOOD_LIGHT, fill=VIL)
    rail(h, 238.0, 252.0, -10.0, -9.4, DECK, 2.4, STRAW)
    rail(h, 252.0, 252.6, -16.0, -9.4, DECK, 2.4, STRAW)
    top = kit.pedestal(b, h.x(FLAG_X), 0.0, DECK, h.colour, h.neon, base=GOLD_DEEP, wide=18.0, top_w=12.0)
    b.flag(h.team, h.x(FLAG_X), top, 0.0)
    # a bundle along the front edge, either side of the neck: cover
    for sz in (-1, 1):
        for a, c, tone in ((8.2, 12.6, GOLD_DEEP), (12.6, 17.0, STRAW)):
            reed(h, x0 + 0.2, x0 + 2.0, DECK, DECK + 2.6, *sorted((sz * a, sz * c)), tone)
        _wing(h, sz)
        _fan(h, sz)
    # ---- the tail, fanned down the back
    for i in range(9):
        a = x1 + 2.6 * i
        ytop = DECK - 14.2 * (i + 1) / 10.0
        w = 7.0 + 0.7 * i
        for j in range(5):
            z0 = -w + 2 * w * j / 5.0
            z1 = -w + 2 * w * (j + 1) / 5.0
            col = ((GOLD, GOLD_LIGHT)[(i + j) % 2] if i < 4 else (WHITE, "#f4e6c2")[(i + j) % 2] if i < 6
                   else BLACKS[(i + j) % 3])
            reed(h, a, a + 2.6, VIL, ytop, z0, z1, col, decal="totora_feather")
    _neck(b, h)


def _neck(b, h: Half) -> None:
    """The chest, the neck rearing out of it, the scarf in the team's colour
    and the white ruff; the head on top is drawn by the client, and turns."""
    for k, (xa, xb, ya, yb, w) in enumerate(((203.4, 212.0, VIL, 14.2, 6.0), (201.8, 211.6, 14.2, 21.0, 7.2),
                                             (199.6, 209.8, 21.0, 28.0, 6.4))):
        n = 3
        for j in range(n):
            z0, z1 = -w + 2 * w * j / n, -w + 2 * w * (j + 1) / n
            reed(h, xa + (0.0, 0.7)[j % 2], xb, ya, yb, z0, z1, (BLACK, "#4e3522")[(j + k) % 2],
                 decal="totora_feather", studs=False)
    # the scarf
    coat(hbox(h, 200.9, 212.1, 18.6, 20.4, -7.7, 7.7, h.colour), "totora_weave")
    for z, drop in ((4.6, 7.0), (6.6, 5.2)):
        coat(hbox(h, 200.5, 200.9, 19.2 - drop, 19.6, z - 0.9, z + 0.9, h.colour, collide=False), "totora_weave")
    # the ruff, as white as they come: a solid ring, and the down on it
    hbox(h, 197.6, 210.2, 28.0, 31.0, -7.6, 7.6, WHITE)
    for k in range(3):
        for j in range(5):
            if k == 1 and 0 < j < 4:
                continue
            x, z = 198.2 + 5.7 * k, -7.0 + 3.5 * j
            h.box(x, 30.2 + 0.7 * ((k + j) % 2), z, 5.4, 3.6, 4.0, (WHITE, "#eef2f8")[(k + j) % 2], collide=False,
                  r=[0.16 * (j - 2), 0.3 * (j - 2) * (1 if k else -1) + 0.02, -0.2 * (k - 1)])
    # nobody climbs on the head
    hbox(h, 195.0, 209.0, 31.0, 52.0, -6.6, 6.6, "#ffffff", alpha=0.0)
    b.rig("totora_condorhead", h.x(203.4), 31.0, 0.0, yaw=h.yaw_in, team=h.team, s=1.75)


def _wing(h: Half, sz) -> None:
    """One wing: rows of feathers to walk up at the back, and at the front
    the short feathers hanging from the arm to the ground, open near the body
    (there is a street in under it) and where the rope bridge comes in."""
    for k in range(1, 10):
        a, c, za, zb, ytop = _wing_row(k)
        n = 6
        for i in range(n):
            u0 = a + (c - a) * i / n
            u1 = a + (c - a) * (i + 1) / n
            tip = 0.0 if k == 9 else (0.5, 1.3)[i % 2]
            col = ((WHITE, "#f4e6c2")[i % 2] if k <= 3 else BLACKS[(i + k) % 3] if k >= 7
                   else (GOLD, GOLD_LIGHT, GOLD_DEEP)[(i + k) % 3])
            y0 = max(VIL, ytop - 1.4)
            reed(h, u0, u1, y0, ytop, *sorted((sz * za, sz * (zb + tip))), col, decal="totora_feather")
        if k >= 4 and ytop - 1.4 > VIL + 0.1:
            reed(h, a, c - 0.5, VIL, ytop - 1.4, *sorted((sz * za, sz * zb)), STRAW, studs=False)
    n, z0, w = 14, 18.0, 63.0 / 14
    for i in range(n):
        za, zb = z0 + w * i, z0 + w * (i + 1)
        zc = (za + zb) / 2.0
        top = _arm(zc)
        lo, hi = sorted((sz * za, sz * zb))
        # the arm: a bundle as thick as a boat, bound in cloth
        reed(h, FACE[0] - 1.2, FACE[1] + 0.8, top - 3.6, top, lo, hi, (GOLD_DEEP, GOLD)[i % 2])
        if i % 2:
            coat(hbox(h, FACE[0] - 1.32, FACE[1] + 0.92, top - 3.72, top + 0.1, zc * sz - 0.55, zc * sz + 0.55,
                      CLOTH[(i // 2) % 7], collide=False), AGUAYO[(i // 2) % 3])
        x0 = FACE[0] + (0.0, 0.5)[i % 2]
        foot = VIL
        if zc < 34.8:
            foot = 14.4 + (0.0, 0.9)[i % 2]
        elif 50.6 < zc < 61.4:
            foot = 18.4 + (0.0, 0.9)[i % 2]
        y3 = top - 3.6
        y2 = max(foot, y3 - 5.0)
        y1 = max(foot, y2 - 5.6)
        if y3 - y2 > 0.1:
            reed(h, x0, FACE[1], y2, y3, lo, hi, (GOLD_LIGHT, GOLD)[i % 2], decal="totora_feather", studs=False)
        if y2 - y1 > 0.1:
            reed(h, x0, FACE[1], y1, y2, lo, hi, (WHITE, "#f4e6c2")[i % 2], decal="totora_feather", studs=False)
        if y1 - foot > 0.1:
            reed(h, x0, FACE[1], foot, y1, lo, hi, BLACKS[i % 3], decal="totora_feather", studs=False)


def _fan(h: Half, sz) -> None:
    """The long feathers over a wing, fanned from upright by the neck to out
    over the water at the tip, the last of each dipped in the team's colour."""
    b = h.b
    for i, (z, lean, length) in enumerate(FAN):
        a = math.radians(lean) * sz
        y = _arm(z) - 0.8
        dy, dz = math.cos(a), math.sin(a)
        x = 211.66 - 0.5 * (i % 2)
        for u0, u1, w, c in ((0.0, 0.46, 5.4, (GOLD, GOLD_LIGHT)[i % 2]), (0.46, 0.68, 5.6, WHITE),
                             (0.68, 0.9, 5.0, BLACK), (0.9, 1.0, 3.2, h.colour)):
            mid = (u0 + u1) / 2.0 * length
            coat(h.box(x, y + dy * mid, sz * z + dz * mid, 0.46, (u1 - u0) * length, w, c, r=[a, 0.0, 0.0],
                       collide=False), "totora_feather")
        # the short ones that cover their roots
        if i < 9:
            short = length * 0.42
            for u0, u1, w, c in ((-0.3, 0.7, 4.6, (GOLD_DEEP, "#f7b02a")[i % 2]), (0.7, 1.0, 3.4, GOLD_PALE)):
                mid = (u0 + u1) / 2.0 * short
                zc = sz * (z + 3.0)
                coat(h.box(x - 0.9, _arm(z + 3.0) - 1.6 + dy * mid, zc + dz * mid, 0.4, (u1 - u0) * short, w, c,
                           r=[a, 0.0, 0.0], collide=False), "totora_feather")
    # what you see is a wall of feathers, and it stops you like one
    for z0, z1 in ((18.0, 30.0), (30.0, 54.0), (54.0, 63.0), (63.0, 70.0)):
        hbox(h, 211.9, 212.2, min(_arm(z0), _arm(z1)) - 2.0, max(_arm(z0), _arm(z1)) + 14.0,
             *sorted((sz * z0, sz * z1)), "#ffffff", alpha=0.0)


def _belly(b, h: Half) -> None:
    """Inside the condor: the assembly hall round the mouth of the well.
    Everything the village owns together is kept here."""
    x0, x1, hz = BODY
    y, roof = VIL, DECK - 1.4
    # a kerb round the well, lamps at its corners
    for sz in (-1, 1):
        a, c = sorted((sz * 5.0, sz * 6.0))
        rail(h, 216.0, 232.0, a, c, y, 2.2, TEMPLE_LIGHT, studs=True)
        hbox(h, 215.0, 216.4, y, y + 4.6, *sorted((sz * 4.7, sz * 6.3)), TEMPLE_LIGHT)
        hbox(h, 215.1, 216.3, y + 4.6, y + 5.7, *sorted((sz * 4.8, sz * 6.2)), AQUA, material="neon", collide=False)
        hbox(h, 214.9, 216.5, y + 5.7, y + 6.2, *sorted((sz * 4.6, sz * 6.4)), "#e8b23a")
    rail(h, 215.0, 216.0, -4.7, 4.7, y, 2.2, TEMPLE_LIGHT, studs=True)
    # cloths down the walls between the doors, drums and pipes under them
    for sz in (-1, 1):
        side = "z-" if sz > 0 else "z+"
        for k, x in enumerate((219.0, 226.0, 233.0, 253.0)):
            cloth(h, x, y + 7.0, sz * (hz - 2.0), 4.6, 7.0, side, k + (sz > 0) * 2)
        hbox(h, 216.8, 222.8, y, y + 1.5, *sorted((sz * (hz - 2.0), sz * (hz - 3.6))), WOOD, studs=True)
    for k, x in enumerate((224.6, 227.8, 231.0)):
        z = 14.0
        h.cyl(x, y + 1.3, z, 2.6, 2.6, 2.6, (CRIMSON, "#e8d8b0", TURQ)[k])
        h.cyl(x, y + 2.66, z, 2.3, 0.12, 2.3, "#fff6e2", collide=False)
    # reed lanterns from the beams under the deck
    for x in (220.0, 231.0, 256.0):
        hbox(h, x - 0.4, x + 0.4, roof - 0.8, roof, -hz + 2.0, hz - 2.0, WOOD, collide=False)
        for z in (-8.0, 8.0):
            if x > 250.0 and z < 0.0:
                continue
            hbox(h, x - 0.08, x + 0.08, roof - 2.2, roof - 0.8, z - 0.08, z + 0.08, WOOD_DARK, collide=False)
            coat(hbox(h, x - 0.9, x + 0.9, roof - 3.9, roof - 2.2, z - 0.9, z + 0.9, LAMP, material="neon", collide=False), "totora_mat")
    # the altar at the back: a small gold condor, corn, a football cup, flowers
    hbox(h, 255.0, 259.6, y, y + 2.4, 8.6, 15.4, TEMPLE_PALE, studs=True)
    coat(hbox(h, 254.8, 259.7, y + 2.4, y + 2.6, 8.4, 15.6, h.colour, collide=False), "totora_weave")
    hbox(h, 256.6, 258.0, y + 2.6, y + 4.6, 11.3, 12.7, "#ffc62e", material="metal")
    hbox(h, 256.8, 257.8, y + 4.6, y + 5.6, 11.5, 12.5, "#ffd24a", material="metal")
    for s in (-1, 1):
        for k in range(3):
            hbox(h, 257.0, 257.6, y + 3.2 + 0.7 * k, y + 5.0 + 0.7 * k, *sorted((12.0 + s * (0.8 + 0.7 * k), 12.0 + s * (1.4 + 0.7 * k))), "#ffd24a",
                 material="metal", collide=False)
    hpanel(h, 260.0, y + 8.6, 12.0, 5.0, 5.0, "in", GOLD_PALE, "totora_sun", d=0.16)
    hpanel(h, 214.0, y + 11.2, 0.0, 10.0, 2.0, "out", "#fff4d8", kit.sign_decal("TEMPLO ABAJO, BANDERA ARRIBA", "#fff4d8", SIGN_RED, 5.0), d=0.16)
    crate(h, 250.6, 14.4, y, 2.6)
    for x, z, c in ((235.6, -14.6, PINK), (233.0, -14.8, YELLOW)):
        basket(h, x, z, y, c)


def _altar(b, h: Half) -> None:
    """The altar deck between the wings: streamers, fires, a rug under the
    flag, and the condor's own nest at the front of it, two eggs in it."""
    y = DECK
    coat(hbox(h, 215.4, 233.4, y, y + 0.08, -5.2, 5.2, h.colour, collide=False), "totora_weave")
    for x, z in ((258.6, 14.6), (217.0, -14.8), (217.0, 14.8)):
        brazier(h, x, z, y, tall=1.6)
    for x, z in ((236.4, 16.2), (254.6, 16.2), (233.0, -16.4)):
        pole(h, x, y, y + 11.0, z, 0.5, WOOD)
        b.rig("totora_streamer", h.x(x), y + 10.8, z, team=h.team, seed=round(x + z + h.sx, 1))
    reed(h, 256.6, 258.2, y, y + 2.4, -5.0, 1.0, GOLD_DEEP)
    reed(h, 257.0, 257.8, y + 2.4, y + 3.2, -4.7, 0.7, GREEN_LIGHT)
    for sz in (-1, 1):
        zc = sz * 11.4
        # the straw, round three sides; the egg, a block on a block on a block
        for xa, xb, za, zb, t in ((221.2, 229.8, zc + sz * 3.0, zc + sz * 4.6, 1.7), (221.2, 222.8, zc - 3.0, zc + 3.0, 1.4),
                                  (228.2, 229.8, zc - 3.0, zc + 3.0, 1.5)):
            reed(h, xa, xb, y, y + t, *sorted((za, zb)), (STRAW, GOLD_DEEP)[xa > 222.0])
        for w, y0, y1, c in ((1.5, 0.0, 0.9, "#f4ead2"), (2.3, 0.9, 3.5, "#fdf6e4"), (1.9, 3.5, 4.5, "#f4ead2")):
            hbox(h, 225.5 - w, 225.5 + w, y + y0, y + y1, zc - w, zc + w, c)
        for k, (dx, dy, dz) in enumerate(((-2.3, 2.6, 0.7), (2.3, 1.7, -0.9), (-2.3, 1.5, -1.2), (2.3, 2.9, 0.4))):
            hpanel(h, 225.5 + dx, y + dy, zc + dz, 0.6 + 0.2 * (k % 2), 0.5, "in" if dx < 0 else "out", "#b08a5a", d=0.06)
        b.rig("totora_egg", h.x(225.5), y + 4.5, zc, yaw=h.yaw_in, team=h.team, seed=sz * 3.0 + h.sx)


# ========================================================= lagoon and edge
LAGOON = (258.0, -168.0)


def _lagoon(b, h: Half) -> None:
    """The south corner, where the flamingos are, and what the village wove
    last winter when there was nothing on the radio."""
    cx, cz = LAGOON
    raft(h, cx - 9.0, cx + 9.0, cz - 9.0, cz + 9.0, top=1.9, rim=False)
    # the saucer: a disc in three crossed layers, a cabin, a dome, four legs
    for sx in (-1, 1):
        for sz in (-1, 1):
            hbox(h, cx + sx * 6.4 - 0.7, cx + sx * 6.4 + 0.7, 1.9, 10.4, cz + sz * 6.4 - 0.7, cz + sz * 6.4 + 0.7, GOLD_DEEP)
            hbox(h, cx + sx * 6.4 - 1.5, cx + sx * 6.4 + 1.5, 1.9, 2.5, cz + sz * 6.4 - 1.5, cz + sz * 6.4 + 1.5, STRAW, studs=True)
    for w, d, y0, y1, c in ((14.0, 7.0, 10.4, 12.0, GOLD), (11.0, 11.0, 10.3, 12.1, GOLD_LIGHT), (7.0, 14.0, 10.2, 12.2, GOLD)):
        coat(hbox(h, cx - w, cx + w, y0, y1, cz - d, cz + d, c, studs=True), "totora_mat")
    for w, d, y0, y1, c in ((7.0, 4.0, 12.0, 14.2, GOLD_DEEP), (5.6, 5.6, 12.1, 14.4, GOLD), (4.0, 7.0, 12.2, 14.1, GOLD_DEEP)):
        coat(hbox(h, cx - w, cx + w, y0, y1, cz - d, cz + d, c, studs=True), "totora_mat")
    b.add("hemi", [h.x(cx), 16.0, cz], [7.4, 4.4, 7.4], "#a8ffe8", material="glass", alpha=0.45, collide=False)
    hbox(h, cx - 2.6, cx + 2.6, 14.4, 17.6, cz - 2.6, cz + 2.6, "#ffffff", alpha=0.0)
    b.rig("totora_ovni", h.x(cx), 10.2, cz, seed=h.sx * 1.0)
    hbox(h, cx - 16.4, cx - 15.8, 0.0, 6.6, cz + 9.0, cz + 9.6, WOOD_DARK)
    hpanel(h, cx - 16.1, 5.4, cz + 9.0, 7.0, 2.4, "z-", "#fff4d8", kit.sign_decal("OVNI DE TOTORA", "#fff4d8", SIGN_RED, 2.9), d=0.16)
    hpanel(h, cx - 16.1, 3.5, cz + 9.0, 7.0, 1.2, "z-", "#ffd21f", kit.sign_decal("el grande es para turistas", "#ffd21f", "#1b1d20", 5.8), d=0.16)
    hpanel(h, cx - 16.1, 5.4, cz + 9.6, 7.0, 2.4, "z+", "#fff4d8", kit.sign_decal("OVNI DE TOTORA", "#fff4d8", SIGN_RED, 2.9), d=0.16)
    hpanel(h, cx - 16.1, 3.5, cz + 9.6, 7.0, 1.2, "z+", "#ffd21f", kit.sign_decal("el grande es para turistas", "#ffd21f", "#1b1d20", 5.8), d=0.16)
    # rocks and stands of reed for the birds, and pads for the frogs
    rng = random.Random(0x1A60)
    for x, z, w, d, hgt in ((214.0, -150.0, 7.0, 5.0, 4.6), (236.0, -200.0, 9.0, 5.0, 5.4), (284.0, -140.0, 5.0, 8.0, 5.0),
                            (196.0, -178.0, 6.0, 5.0, 4.4), (174.0, -156.0, 5.0, 4.0, 4.0), (286.0, -196.0, 7.0, 6.0, 5.8),
                            (150.0, -188.0, 8.0, 5.0, 4.8), (112.0, -160.0, 6.0, 4.0, 4.2), (84.0, -182.0, 7.0, 5.0, 4.6),
                            (60.0, -150.0, 5.0, 4.0, 3.8), (230.0, 150.0, 7.0, 5.0, 5.0), (262.0, 178.0, 9.0, 6.0, 5.4),
                            (284.0, 130.0, 5.0, 7.0, 4.8), (208.0, 190.0, 8.0, 5.0, 5.2), (246.0, 118.0, 6.0, 4.0, 4.2),
                            (110.0, 192.0, 8.0, 5.0, 5.0), (74.0, 176.0, 5.0, 5.0, 4.4)):
        totora(h, x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0, hgt, rng, blades=4)
        hbox(h, x - w / 2.0 - 1.4, x + w / 2.0 + 0.8, 0.0, 1.9, z - d / 2.0 - 1.0, z + d / 2.0 + 1.6, ROCK_DARK, studs=True)
    k = 0
    for x0, z0, n in ((222.0, -168.0, 5), (240.0, -146.0, 4), (276.0, -166.0, 4), (180.0, -148.0, 5), (134.0, -160.0, 4),
                      (212.0, 140.0, 5), (240.0, 168.0, 5), (196.0, 160.0, 4), (138.0, 58.0, 3), (74.0, -74.0, 3), (52.0, -140.0, 4)):
        for i in range(n):
            a, r = i * 2.4 + x0, 2.0 + 2.6 * i
            pad(h, x0 + math.cos(a) * r, z0 + math.sin(a) * r, 1.5 + 0.5 * ((i * 7 + k) % 4), i + k)
        k += 1
    stump(h, 206.0, 150.0, 4.6)
    stump(h, 222.0, 128.0, 6.0)
    stump(h, 250.0, 142.0, 3.4)
    stump(h, 186.0, 146.0, 4.0)


def _edge(b: kit.RelayArea) -> None:
    """The edge of the shallows: beds of totora, deep here and thin there,
    too thick to push through, and past them the lake, going down.  To the
    south they are cut low, for the view from the stand."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    head = 60.0
    for h in halves(b):
        rng = random.Random(0x7070)
        hbox(h, hx, hx + m, 2.0, head, -hz - m, hz + m, "#ffffff", alpha=0.0)
        n = 22
        for i in range(n):
            z0 = -hz - m + (2 * (hz + m)) * i / n
            z1 = -hz - m + (2 * (hz + m)) * (i + 1) / n
            deep = 1.0 + 9.0 * rng.random() * (1.0 if abs(z0 + z1) > 150.0 else 0.25)
            totora(h, hx - deep, hx + m, z0, z1, rng.uniform(4.6, 7.2), rng, face="in", blades=2)
        for sz in (-1, 1):
            n = 13
            for i in range(n):
                x0, x1 = (hx - 0.5) * i / n, (hx - 0.5) * (i + 1) / n
                low = sz < 0 and x0 < 160.0
                deep = 0.6 + (2.0 if low else 13.0) * rng.random() ** 1.6
                totora(h, x0, x1, *sorted((sz * (hz - deep), sz * (hz + m))),
                       rng.uniform(1.9, 2.5) if low else rng.uniform(4.6, 7.0), rng, blades=1 if low else 2,
                       face="z-" if sz > 0 else "z+")
    for sz in (-1, 1):
        box(b, -hx, hx, 2.0, head, *sorted((sz * hz, sz * (hz + m))), "#ffffff", alpha=0.0)
    far = 1400.0
    for x0, x1, z0, z1 in ((-far, far, hz + m, BAND), (-far, far, -BAND, -hz - m),
                           (-far, -hx - m, -hz - m, hz + m), (hx + m, far, -hz - m, hz + m)):
        box(b, x0, x1, WATER - 0.4, WATER, z0, z1, LAKE, collide=False, material="glass")


# ========================================================= out on the lake
PITCH = (0.0, -276.0, 44.0, 24.0)    # the floating pitch: its middle, half its length, half its width


def _pitch(b: kit.RelayArea) -> None:
    """The football pitch, moored off the end of the pontoon: this week's
    reeds for turf, a goal at each end, water behind both."""
    cx, cz, hx, hz = PITCH
    box(b, cx - hx - 3.0, cx + hx + 3.0, 0.4, 1.8, cz - hz - 3.0, cz + hz + 3.0, SOAKED, collide=False)
    for i in range(10):
        x0 = cx - hx + 2 * hx * i / 10.0
        coat(box(b, x0, x0 + 2 * hx / 10.0, 1.8, 2.8, cz - hz, cz + hz, (GREEN, "#7cc83a")[i % 2], collide=False, studs=True), "totora_reedz")
    y = 2.8
    for x0, x1, z0, z1 in ((-hx + 1.0, hx - 1.0, -hz + 1.0, -hz + 1.5), (-hx + 1.0, hx - 1.0, hz - 1.5, hz - 1.0),
                           (-hx + 1.0, -hx + 1.5, -hz + 1.5, hz - 1.5), (hx - 1.5, hx - 1.0, -hz + 1.5, hz - 1.5), (-0.25, 0.25, -hz + 1.5, hz - 1.5),
                           (-hx + 1.5, -hx + 11.0, -10.0, -9.5), (-hx + 1.5, -hx + 11.0, 9.5, 10.0), (-hx + 10.5, -hx + 11.0, -9.5, 9.5),
                           (hx - 11.0, hx - 1.5, -10.0, -9.5), (hx - 11.0, hx - 1.5, 9.5, 10.0), (hx - 11.0, hx - 10.5, -9.5, 9.5)):
        box(b, cx + x0, cx + x1, y, y + 0.06, cz + z0, cz + z1, "#ffffff", collide=False)
    for h in halves(b):
        gx = hx - 0.8
        for z in (-6.0, 6.0):
            hbox(h, gx - 0.25, gx + 0.25, y, y + 6.6, cz + z - 0.25, cz + z + 0.25, WHITE, collide=False)
        hbox(h, gx - 0.25, gx + 0.25, y + 6.6, y + 7.1, cz - 6.25, cz + 6.25, WHITE, collide=False)
        coat(hbox(h, gx + 2.6, gx + 2.75, y, y + 6.4, cz - 6.0, cz + 6.0, "#f4ecce", alpha=-1.0, collide=False), "totora_net")
        hbox(h, gx, gx + 2.7, y + 6.4, y + 6.6, cz - 6.2, cz - 6.0, WHITE, collide=False)
        hbox(h, gx, gx + 2.7, y + 6.4, y + 6.6, cz + 6.0, cz + 6.2, WHITE, collide=False)
        for z in (-hz + 1.2, hz - 1.2):
            hbox(h, hx - 1.4, hx - 1.1, y, y + 4.6, cz + z - 0.15, cz + z + 0.15, WOOD_DARK, collide=False)
            hbox(h, hx - 2.9, hx - 1.4, y + 3.4, y + 4.5, cz + z - 0.06, cz + z + 0.06, CLOTH[int(z) % 7], collide=False)
        # hoardings along the far side
        for k, text in enumerate(("TOTORA: LA MAS SECA", "SOPA DEL LAGO", "SE BUSCA PORTERO")):
            x = 7.4 + 13.4 * k
            hbox(h, x - 6.4, x + 6.4, y, y + 2.6, cz - hz - 2.4, cz - hz - 1.8, WOOD, collide=False)
            hpanel(h, x, y + 1.4, cz - hz - 1.8, 12.4, 2.2, "z+", CLOTH[(k * 2 + (h.sx > 0)) % 7],
                   kit.sign_decal(text, CLOTH[(k * 2 + (h.sx > 0)) % 7], "#ffffff", 5.6), d=0.12)
    b.rig("totora_match", cx, y, cz, hx=hx, hz=hz)


NORTH_SHORE = 318.0


def _far(b: kit.RelayArea) -> None:
    """What stands on the far shores: the terraces and the town to the
    north, other people's islands to the west and the east."""
    rng = random.Random(0xA11)
    # ---- the north shore: a beach, then fields in steps, a town, a church
    z, y = NORTH_SHORE, 0.0
    tones = (("#e2c078", "#d8b468"), ("#8fc044", "#a8cc50"), ("#d8b84a", "#c8a43c"), ("#7ab03c", "#93c04a"), ("#c89a5a", "#d8ae66"),
             ("#98a84a", "#aab858"))
    for k in range(6):
        depth = (16.0, 18.0, 18.0, 20.0, 22.0, 40.0)[k]
        rise = (2.6, 6.0, 7.0, 8.0, 9.0, 10.0)[k]
        x = -470.0 + 24.0 * k
        n = 0
        while x < 470.0 - 24.0 * k:
            w = rng.uniform(46.0, 92.0)
            dz = rng.uniform(-6.0, 6.0) if k else rng.uniform(-3.0, 9.0)
            box(b, x, min(x + w, 470.0 - 24.0 * k), y - 6.0, y + rise - rng.uniform(0.0, 0.9), z + dz, z + 140.0 - 8.0 * k,
                tones[k][n % 2], collide=False, studs=True)
            x += w
            n += 1
        y += rise
        z += depth
    houses = ((-150.0, 1, 0), (-126.0, 1, 2), (-104.0, 2, 1), (-80.0, 1, 3), (-60.0, 2, 4), (-34.0, 2, 0), (-12.0, 1, 5), (34.0, 2, 2), (58.0, 1, 1),
              (82.0, 2, 3), (104.0, 1, 0), (128.0, 2, 5), (150.0, 1, 4), (-92.0, 3, 5), (-48.0, 3, 2), (62.0, 3, 0), (108.0, 3, 3), (-190.0, 2, 1),
              (188.0, 2, 2), (-20.0, 3, 4), (24.0, 3, 1))
    tops = (2.2, 8.2, 15.0, 23.0)
    fronts = (NORTH_SHORE + 8.0, NORTH_SHORE + 26.0, NORTH_SHORE + 44.0, NORTH_SHORE + 63.0)
    for x, k, c in houses:
        w, d, hgt = 15.0 + (c % 3) * 2.0, 11.0, 9.0 + (c % 2) * 4.0
        yy, zz = tops[k], fronts[k] + 4.0
        box(b, x - w / 2.0, x + w / 2.0, yy, yy + hgt, zz - d / 2.0, zz + d / 2.0, (WHITE, ADOBE, "#ffd9a0", "#a8e0e8", "#ffb3c8", "#e8d8b8")[c], collide=False)
        box(b, x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, yy + hgt, yy + hgt + 1.8, zz - d / 2.0 - 1.0, zz + d / 2.0 + 1.0, "#c2502e", collide=False, studs=True)
        box(b, x - w / 2.0 + 1.0, x + w / 2.0 - 1.0, yy + hgt + 1.8, yy + hgt + 3.4, zz - d / 2.0 + 2.0, zz + d / 2.0 - 2.0, "#d8643a", collide=False)
        for i in range(2):
            panel(b, x - 3.4 + 6.8 * i, yy + 4.6, zz - d / 2.0, 2.6, 3.0, "z-", "#203a5c", "totora_window")
    # the church, two towers and a bell in each
    cz = NORTH_SHORE + 28.0
    box(b, -8.0, 16.0, 8.0, 26.0, cz, cz + 18.0, WHITE, collide=False)
    box(b, -9.0, 17.0, 26.0, 28.6, cz - 1.0, cz + 19.0, "#c2502e", collide=False)
    for x in (-10.0, 18.0):
        box(b, x - 4.6, x + 4.6, 7.0, 36.0, cz - 2.0, cz + 7.0, WHITE, collide=False)
        box(b, x - 3.0, x + 3.0, 36.0, 42.0, cz - 0.4, cz + 5.4, "#f2ead4", collide=False)
        b.cone([x, 45.4, cz + 2.5], [8.4, 7.0, 8.4], "#c2502e", collide=False)
        panel(b, x, 31.0, cz - 2.0, 3.4, 5.0, "z-", "#3a2620", d=0.2)
    panel(b, 4.0, 13.4, cz, 5.0, 8.0, "z-", "#8f5c34", d=0.2)
    panel(b, 4.0, 21.6, cz, 4.4, 4.4, "z-", "#ffd21f", "totora_sun", d=0.2)
    # eucalyptus, straight up; a road along the beach
    for i in range(22):
        x = -290.0 + 28.0 * i + rng.uniform(-7.0, 7.0)
        k = i % 4
        yy, zz, hgt = tops[k] - 0.6, fronts[k] + rng.uniform(9.0, 13.0), rng.uniform(16.0, 28.0)
        box(b, x - 0.6, x + 0.6, yy, yy + hgt * 0.5, zz - 0.6, zz + 0.6, "#d8c8b0", collide=False)
        b.cone([x, yy + hgt * 0.62, zz], [6.0, hgt * 0.9, 6.0], ("#5a8f5a", "#6fa468", "#4c8050")[i % 3], collide=False)
    # ---- other people's islands, west and east
    for sx in (-1, 1):
        for k, (x, zz, w, d) in enumerate(((392.0, -120.0, 52.0, 40.0), (430.0, 20.0, 60.0, 46.0), (386.0, 150.0, 46.0, 36.0),
                                           (480.0, -210.0, 70.0, 50.0), (500.0, 130.0, 64.0, 60.0))):
            x += 9.0 * (sx > 0)
            zz += 23.0 * (sx > 0)
            for t, (g, y0, y1, c) in enumerate(((0.0, 0.0, 2.2, GREEN), (5.0, 2.2, 3.8, GOLD_DEEP), (9.0, 3.8, 5.2, GOLD))):
                a, e = sorted((sx * (x - w / 2.0 + g), sx * (x + w / 2.0 - g)))
                coat(box(b, a, e, y0, y1, zz - d / 2.0 + g, zz + d / 2.0 - g, c, collide=False, studs=True), "totora_reed")
                del t
            for i in range(3):
                hx_, hz_ = sx * (x - w * 0.24 + w * 0.24 * i), zz + (6.0, -7.0, 5.0)[i]
                coat(box(b, hx_ - 4.6, hx_ + 4.6, 5.2, 12.0, hz_ - 3.8, hz_ + 3.8, GOLD_PALE, collide=False), "totora_mat")
                for j in range(3):
                    f = 1.0 - j * 0.28
                    coat(box(b, hx_ - 5.6, hx_ + 5.6, 12.0 + 1.6 * j, 13.6 + 1.6 * j, hz_ - 5.0 * f, hz_ + 5.0 * f, (STRAW, GOLD_DEEP, GOLD)[j],
                             collide=False), "totora_thatch")
            if k in (0, 2):
                b.rig("totora_smoke", sx * x, 17.0, zz + 6.0, seed=k + sx * 0.5, big=1)
    # ---- reeds beyond the edge, to break the line of it
    for i in range(38):
        a = i * 0.683
        side = i % 4
        x = (-1, 1)[i % 2] * rng.uniform(20.0, 330.0) if side < 2 else (-1, 1)[side % 2] * rng.uniform(330.0, 372.0)
        zz = (rng.uniform(236.0, 300.0) if side == 0 else -rng.uniform(306.0, 360.0) if side == 1 else rng.uniform(-220.0, 220.0))
        if side == 1 and abs(x) < 70.0:
            x += 120.0
        w, d, hgt = rng.uniform(9.0, 24.0), rng.uniform(5.0, 12.0), rng.uniform(4.0, 7.0)
        coat(box(b, x - w / 2.0, x + w / 2.0, 0.0, hgt, zz - d / 2.0, zz + d / 2.0, (GREEN, "#78a834", "#86b43c")[i % 3], collide=False), "totora_bed")
        for j in range(2):
            q = rng.uniform(3.0, 5.0)
            b.box([x + (rng.random() - 0.5) * w * 0.8, hgt + q / 2.0 - 1.0, zz + (rng.random() - 0.5) * d * 0.7], [0.6, q, 0.6],
                  (GREEN_LIGHT, GREEN, ICHU)[j], r=[rng.uniform(-0.2, 0.2), 0.4 + a, rng.uniform(-0.2, 0.2)], collide=False)
