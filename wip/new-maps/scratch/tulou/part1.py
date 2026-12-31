"""Roundhouse Harvest -- harvest day among the great round earth houses.

It is the week the whole valley turns red and gold.  Two giant TULOU stand on
the hillsides either side of a river gorge: each one a village inside one
ring-shaped fortress of rammed earth, three timber galleries round an open
court, an ancestral hall in the middle of it with the flag, and on every
roof, rail and ladder a tray of something drying in the sun.  Red's house is
the Chili House; blue's dyes cloth, and is hung with indigo from the eaves to
the ground.  Between them the rice terraces step down to the river a hand's
breadth at a time, flooded or golden or cut, and over the gorge goes the old
covered wind-and-rain bridge where both teams muster.

Layout (red to the west; mirrored about x = 0; heights in brackets)::

    z +204 ........ the Hundred-Jar Fall, over the head of the gorge ...........
    z +120  orchard (56) | threshing floor | the SQUARE HOUSE (38, outpost)
    z  +64  the ring path | the village street and its flat roofs, up from  |
    z  +36  ...... the brook, and the smugglers' passage under it .........|falls
    z    0  RING (44, flag) = yard + pond = the Thousand Steps = tower (22)=BRIDGE=
    z  -62  ............ the flume on its trestles ........................|stairs
    z -104  the DYE YARD (56) | the TEA HOUSE (36, outpost), tea rows      | weir
    z -160  the buffalo's terraces | the bamboo grove                      | river
    z -204 ............. the stone arch bridge the wedding crosses .............

The hill is one long slope (:func:`lay`) cut into terraces two high, so it can
be walked anywhere; the ring is let into it, so its gate is on the ground
floor at the front, its side doors are on the first gallery and its back door
on the second.  Underneath, the salt smugglers' passage goes in behind the
little fall in the gorge wall, through the salt cave and the wine cave (whose
stair comes up in the wine shop) to the well-room behind the ancestral hall.

The rings are drawn as a true circle of thirty-two turned segments, and turned
boxes do not collide: every wall, floor, rail and roof of them has its solid
in clear axis-aligned blocks laid along the same arc (:func:`arc`).
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from . import kit
from .kit import Half, carve, halves, holed_wall, rect, room_walls, slab, strip_light

HALF = (312.0, 204.0)
SKY = {"top": "#4c9ae6", "horizon": "#ffecc4", "sun": [0.2, 0.68, 0.54],
       "clouds": 0.42, "tint": "#fff1d2"}
AMBIENT = "#ffecc8"
GROUND = "#8a7a58"
FOG = 1000.0
BAND = 780.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
EARTH = "#eab666"            # rammed earth
EARTH_MID = "#dca658"
EARTH_DARK = "#c48c48"
LIME = "#f8eeda"             # limewash
COBBLE = "#b0a492"
STONE = "#cabfa8"
STONE_DARK = "#a89c86"
STONE_LIGHT = "#ded4c0"
WOOD = "#86492a"             # oiled fir
WOOD_DARK = "#5c341e"
WOOD_LIGHT = "#b0703e"
PLANK = "#c08850"
TILE = "#5e6572"             # grey roof tiles
TILE_DARK = "#484e5a"
TILE_LIGHT = "#747b8a"
GRASS = "#74b83e"
GRASS_DARK = "#5ea036"
GRASS_LIGHT = "#8ccc4c"
BUND = ("#6ba038", "#79ae40")
GOLD = ("#f6bf2c", "#fbcf44", "#efae20")
GREEN = ("#84d83e", "#98e64e")
MIRROR = "#a8dcf2"
STUBBLE = "#e4ca80"
MUD = "#946a44"
PATH = "#dccfb0"
ROCK = ("#c09a70", "#b08c64", "#ceac82", "#a27e5a")
ROCK_IN = ("#a88a6c", "#96785c", "#b4977a")
RIVER = "#28b8a6"
WATER = "#52c8dc"
GRAVEL = "#dcd2bc"
CHILI = "#e8281a"
CORN = "#ffc81e"
PERSIMMON = "#ff7a1c"
MUM = "#ffe24a"
RICEFLOUR = "#f8f2e2"
PLUM = "#8a4ab4"
BEAN = "#5cb03a"
INDIGO = "#2a5ac0"
INDIGO_DARK = "#1c3c8a"
CRIMSON = "#d8281e"
LAMP = "#ffd890"
LANTERN = "#ff4a2a"
SALT = "#eef2f4"
JAR = "#8a4a26"
JAR_DARK = "#6a3418"
BAMBOO = "#8ab83a"
STRAW = "#e8c85a"

# what dries where: red's side is chilies and persimmons, blue's cloth and
# plums and flour, both of them corn and chrysanthemums
TRAYS = {
    "chili": (CHILI, "tulou_chili"), "corn": (CORN, "tulou_corn"),
    "persimmon": (PERSIMMON, "tulou_persimmon"), "mum": (MUM, "tulou_mum"),
    "plum": (PLUM, "tulou_beans"), "bean": (BEAN, "tulou_beans"),
    "noodle": (RICEFLOUR, "tulou_noodle"), "indigo": ("#3a72e0", "tulou_beans"),
    "smiley": (CORN, "tulou_smiley"),
}
SIDE = {
    "red": {"trays": ("chili", "corn", "chili", "persimmon", "mum", "chili", "corn", "persimmon"),
            "cloth": CRIMSON, "cloth2": "#ff8a2a", "name": "CHILI HOUSE"},
    "blue": {"trays": ("indigo", "corn", "plum", "noodle", "indigo", "mum", "plum", "noodle"),
             "cloth": INDIGO, "cloth2": "#e8f0ff", "name": "INDIGO HOUSE"},
}

# ------------------------------------------------------------------ layout
RIM = 22.0                   # the bridge's market deck, the towers, the plaza
SLOPE = 0.2
RX = 240.0                   # the ring's centre (z = 0)
COURT = 44.0                 # its court, the yard in front of it
R_OUT, R_WALL, R_ROOM, R_RAIL = 50.0, 46.5, 38.5, 31.0
STOREY = 10.0
FLOOR1, FLOOR2 = COURT + STOREY, COURT + 2 * STOREY
R_EAVE, R_WALK1, R_WALK0, R_DRIP = 55.0, 45.0, 38.0, 28.0
ROOF_EAVE, ROOF_WALK = 32.0, 35.0       # over the court
SEGS = 32
TWIST = 0.0021               # keeps every segment off the quarter turn
SHELF = 48.0                 # where the gorge's rock stops and the hill starts
HOLD = (288.0, 189.4)        # the ring's outer reach along x at its doors
GATE = (189.4, 202.0, 14.4)  # the gatehouse: x from, x to, half its width
BAY = (226.5, 253.5, 38.4, 46.4)        # the stair bays, north and south
EBAY = (278.4, 286.5, 13.4)             # the well-room and the lofts over it
SHAFT = (280.0, 286.5, -9.0, 9.0)       # the stair down from the well-room
PATH_Z = 7.0
STEPS = ((100.0, 122.0, RIM, 36.0), (138.0, 162.0, 36.0, COURT))
YARD = (162.0, 192.0, -38.0, 38.0)
POND = (177.0, -14.0, 20.0)             # the half-moon pond: its straight edge's middle
# bridge
DECK, MILL, LOFT = RIM, 10.0, 33.0
SPAN = 46.0
TOWER = (46.0, 78.0, 16.0)
# the passage: (x0, x1, z0, z1, floor, ceiling)
TUN_Z = (30.0, 42.0)
SALT_CAVE = (70.0, 98.0, 24.0, 48.0, 3.0, 17.0)
WINE_CAVE = (124.0, 156.0, 22.0, 50.0, 13.0, 25.0)
VAULT = (226.0, 254.0, 24.0, 48.0, 28.0, 40.0)
WELL_RUN = (276.0, 288.0, 9.0, 42.0, 28.0, 40.0)
WINE_STAIR = (126.0, 144.0, 43.0, 49.5)
WINE_SHOP = (120.0, 142.0, 42.0, 56.0, 30.0)
# village
STREET = (58.0, 70.0)
SQUARE = (128.0, 170.0, 94.0, 132.0, 38.0)
TEA = (118.0, 160.0, -122.0, -86.0, 36.0)
THRESH = (212.0, 244.0, 102.0, 136.0, 52.0)
DYE = ((204.0, 234.0, -142.0, -92.0, 48.0), (240.0, 268.0, -142.0, -96.0, 56.0))
FLUME_Z = (-65.5, -58.5)
GROVE = (62.0, 118.0, -196.0, -138.0)


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, x given as distances from the middle."""
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, min(z0, z1), max(z0, z1), c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat panel on a wall face at (x, z), standing ``d`` proud of it."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def sticker(b, x, y, z, w, hgt, facing, decal, d=0.1):
    """A cut-out: only its painted picture shows, the rest of it clear."""
    return panel(b, x, y, z, w, hgt, facing, "#ffffff", decal=decal, d=d, alpha=-1.0)


def wrap(part):
    """Print the part's decal over all of it, not only its front."""
    part["dw"] = 1
    return part


def smooth(k: float) -> float:
    k = max(0.0, min(1.0, k))
    return k * k * (3.0 - 2.0 * k)


def _placed(b, r):
    """A rectangle of the area's own given to a rig in the world's
    coordinates (the relay's rig() only moves points under q and *_p)."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


def tray(h: Half, x, y, z, size, kind, tilt=None):
    """A round winnowing tray of something drying, flat on whatever is at
    ``y`` -- or leaning, ``tilt`` = (pitch, turn)."""
    colour, decal = TRAYS[kind]
    kw = {} if tilt is None else {"r": [tilt[0], tilt[1], 0.0]}
    return wrap(h.cyl(x, y + 0.2, z, size, 0.4, size, colour, collide=False, decal=decal, **kw))


def lantern(h: Half, x, y, z, s=1.0, colour=LANTERN):
    """A round paper lantern hung from ``y`` down."""
    h.box(x, y - 0.4 * s, z, 0.14, 0.9 * s, 0.14, WOOD_DARK, collide=False)
    h.sphere(x, y - 1.9 * s, z, 2.2 * s, 2.0 * s, 2.2 * s, colour, material="neon", collide=False)
    h.box(x, y - 0.9 * s, z, 0.9 * s, 0.24 * s, 0.9 * s, "#e8b84a", collide=False)
    h.box(x, y - 2.9 * s, z, 0.9 * s, 0.24 * s, 0.9 * s, "#e8b84a", collide=False)
    h.box(x, y - 3.6 * s, z, 0.2 * s, 1.2 * s, 0.2 * s, "#e8b84a", collide=False)


# ---------------------------------------------------------------- roofs
def slope(b, x, y, z, w, long, facing, pitch, colour=TILE, t=0.8, decal="tulou_tiles"):
    """One plane of tiles ``w`` wide and ``long`` down its slope, falling
    away toward ``facing``; (x, y, z) is the middle of its underside."""
    ox, oz = OUT[facing]
    lift = t / 2.0
    return b.box([x + ox * math.sin(pitch) * lift, y + math.cos(pitch) * lift,
                  z + oz * math.sin(pitch) * lift],
                 [w, long, t], colour, r=[-(math.pi / 2.0 - pitch), TURN[facing], 0.0],
                 decal=decal, collide=False)


def gabled(b, area, y, rise, along="x", over=2.0, solid=4, tails=True, colour=TILE, ends=None):
    """A pitched roof of grey tiles over ``area`` with its eaves at ``y``:
    two planes, a ridge (its ends swept up: the swallow's tail of the south),
    painted eaves, limewashed gables.  ``solid`` clear steps inside it are
    what a body lands on."""
    x0, x1, z0, z1 = area
    if along == "x":
        half, a0, a1, mid = (z1 - z0) / 2.0 + over, x0 - over * 0.6, x1 + over * 0.6, (z0 + z1) / 2.0
        faces = ("z-", "z+")
    else:
        half, a0, a1, mid = (x1 - x0) / 2.0 + over, z0 - over * 0.6, z1 + over * 0.6, (x0 + x1) / 2.0
        faces = ("x-", "x+")
    length, centre = a1 - a0, (a0 + a1) / 2.0
    pitch = math.atan2(rise, half)
    long = math.hypot(rise, half)
    for f in faces:
        s = -1.0 if f.endswith("-") else 1.0
        if along == "x":
            slope(b, centre, y + rise / 2.0, mid + s * half / 2.0, length, long + 0.3, f, pitch, colour)
            panel(b, centre, y + 0.1, mid + s * half, length, 0.9, f, TILE_DARK, decal="tulou_eave", d=0.3)
        else:
            slope(b, mid + s * half / 2.0, y + rise / 2.0, centre, length, long + 0.3, f, pitch, colour)
            panel(b, mid + s * half, y + 0.1, centre, length, 0.9, f, TILE_DARK, decal="tulou_eave", d=0.3)
    top = y + rise + 0.9
    if along == "x":
        b.box([centre, top, mid], [length + 0.4, 1.2, 1.4], TILE_DARK, collide=False)
        b.box([centre, top + 0.75, mid], [length + 0.8, 0.4, 1.7], EARTH_DARK, collide=False)
    else:
        b.box([mid, top, centre], [1.4, 1.2, length + 0.4], TILE_DARK, collide=False)
        b.box([mid, top + 0.75, centre], [1.7, 0.4, length + 0.8], EARTH_DARK, collide=False)
    if tails:
        for s in (-1.0, 1.0):
            for k, (d, up, turn) in enumerate(((1.2, 0.5, 0.35), (3.0, 1.6, 0.65))):
                at = centre + s * (length / 2.0 + d - 0.6)
                if along == "x":
                    b.box([at, top + up, mid], [2.6, 0.8 - k * 0.15, 1.2 - k * 0.3], TILE_DARK,
                          r=[0.0, 0.0, s * turn], collide=False)
                else:
                    b.box([mid, top + up, at], [1.2 - k * 0.3, 0.8 - k * 0.15, 2.6], TILE_DARK,
                          r=[-s * turn, 0.0, 0.0], collide=False)
    # the gables under the ends
    inner = half - over
    if ends:
        up = rise * inner / half
        for s in (-1.0, 1.0):
            if along == "x":
                at = (x0 + 0.5) if s < 0 else (x1 - 0.5)
                for side in (-1.0, 1.0):
                    b.add("wedge", [at, y + up / 2.0, mid + side * inner / 2.0], [1.0, up, inner], ends,
                          r=[0.0, 0.0 if side > 0 else math.pi, 0.0], collide=False)
            else:
                at = (z0 + 0.5) if s < 0 else (z1 - 0.5)
                for side in (-1.0, 1.0):
                    b.add("wedge", [mid + side * inner / 2.0, y + up / 2.0, at], [1.0, up, inner], ends,
                          r=[0.0, side * math.pi / 2.0, 0.0], collide=False)
    for i in range(solid):
        w = half * (1.0 - (i + 0.5) / solid)
        ya, yb = y + rise * i / solid + (0.0 if i else -0.4), y + rise * (i + 1) / solid + 0.4
        ya = ya + (0.4 if i else 0.0)
        if along == "x":
            box(b, a0, a1, ya, yb, mid - w, mid + w, TILE, alpha=0.0)
        else:
            box(b, mid - w, mid + w, ya, yb, a0, a1, TILE, alpha=0.0)


def hipped(b, cx, cz, hx, hz, y, rise, inset, colour=TILE, flick=1.0):
    """One tier of a pagoda's roof: four planes of tiles up from eaves
    ``hx`` by ``hz`` to ``inset`` in from them, a stepped core inside that is
    what you would stand on, its corners flicked up."""
    pitch = math.atan2(rise, inset)
    long = math.hypot(rise, inset)
    for k in range(2):
        f = (k + 0.62) / 2.0
        box(b, cx - hx + inset * f, cx + hx - inset * f, y + rise * k / 2.0, y + rise * (k + 1) / 2.0,
            cz - hz + inset * f, cz + hz - inset * f, TILE_DARK)
    for f, w, ex, ez in (("x-", 2 * hz, -hx, 0.0), ("x+", 2 * hz, hx, 0.0),
                         ("z-", 2 * hx, 0.0, -hz), ("z+", 2 * hx, 0.0, hz)):
        ox, oz = OUT[f]
        for k in range(2):          # two courses, each cut to its own length
            u = (k + 0.5) / 2.0
            slope(b, cx + ex - ox * inset * u, y + rise * u, cz + ez - oz * inset * u,
                  w - 2.0 * inset * (k * 0.5 + 0.2), long / 2.0 + 0.05, f, pitch, colour, t=0.6)
        panel(b, cx + ex, y + 0.05, cz + ez, w, 0.8, f, TILE_DARK, decal="tulou_eave", d=0.24)
    for sx in (-1, 1):
        for sz in (-1, 1):
            turn = math.atan2(sx, sz)
            run = inset * math.sqrt(2.0)
            p2 = math.atan2(rise, run)
            b.box([cx + sx * (hx - inset / 2.0), y + rise / 2.0 + 0.55, cz + sz * (hz - inset / 2.0)],
                  [0.9, 0.8, math.hypot(run, rise)], TILE_DARK, r=[p2, turn, 0.0], collide=False)
            b.box([cx + sx * (hx + 0.7 * flick), y + 0.9 * flick, cz + sz * (hz + 0.7 * flick)],
                  [0.8, 0.6, 3.2 * flick], EARTH_DARK, r=[-0.62, turn, 0.0], collide=False)
