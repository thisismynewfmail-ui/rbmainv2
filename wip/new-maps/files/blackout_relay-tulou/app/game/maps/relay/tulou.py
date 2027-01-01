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

    z +204 ....... the Hundred-Jar Fall, and the ledge behind it (8) ...........
    z +150  the orchard (50) | the threshing floor (54)  | the fall-side knoll |
    z +113  ............... the SQUARE HOUSE (38, outpost) | bamboo footbridge =
    z  +64  the ring path | the village street, its flat roofs, up from  (22) =|
    z  +36  ...... the brook, and the smugglers' passage under it .........|falls
    z    0  RING (44, flag) = yard + pond = the Thousand Steps = tower (22)=BRIDGE=
    z  -62  ........ the flume's plank walk (36) on its trestles ..... the NORIA
    z -104  the DYE YARD (50) | the TEA HOUSE (36, outpost), tea rows  | the weir
    z -170  the buffalo's paddy (36) | the bamboo grove (24)           | river
    z -190  ............. the moon bridge the wedding crosses (36) .............

The hill is one long slope (:func:`lay`) cut into terraces two high, so it can
be walked anywhere; the ring is let into it, so its gate is on the ground
floor at the front, its side doors are on the first gallery and its back door
on the second, and a stair stands behind it up to the drying walk along the
roof.  Underneath, the salt smugglers' passage goes in behind the little fall
in the gorge wall, through the salt cave and the wine cave (whose stair comes
up in the wine shop) and the vault under the ring, to the well-room behind the
ancestral hall.  The bridge is three decks: the market, the tea house over it
(which the flume's plank walk joins, past the great wheel) and the mill below.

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
SKY = {"top": "#86c4f4", "horizon": "#ffe2a6", "sun": [0.24, 0.66, 0.5],
       "clouds": 0.55, "tint": "#fff0d0"}
AMBIENT = "#fff0d4"
GROUND = "#8a7a58"
FOG = 1100.0
BAND = 780.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
EARTH = "#f0bc68"            # rammed earth
EARTH_MID = "#e2aa58"
EARTH_DARK = "#c89048"
LIME = "#fff4da"             # limewash
COBBLE = "#bcae98"
STONE = "#e2cfa8"
STONE_DARK = "#c0aa84"
STONE_LIGHT = "#f4e4c2"
WOOD = "#96502c"             # oiled fir
WOOD_DARK = "#66391f"
WOOD_LIGHT = "#bc7a44"
PLANK = "#cc9458"
TILE = "#667080"             # grey roof tiles
TILE_DARK = "#4c5462"
TILE_LIGHT = "#7e8798"
GRASS = "#7cc242"
GRASS_DARK = "#62a838"
GRASS_LIGHT = "#98d850"
BUND = ("#6cac3a", "#7cbe42")
GOLD = ("#ffc428", "#ffd440", "#f8b41c")
GREEN = ("#8ae03c", "#a0ee50")
MIRROR = "#a8dcf2"
STUBBLE = "#ecd488"
MUD = "#a0744a"
PATH = "#eed8a6"
ROCK = ("#c8a074", "#b89068", "#d8b488", "#a8845e")
ROCK_IN = ("#b09070", "#9c7e5e", "#bc9e7c")
RIVER = "#28c4b0"
WATER = "#58d0e4"
FOAM = "#f2fbff"
GRAVEL = "#ecdcb6"
CHILI = "#f02c1a"
CORN = "#ffcc20"
PERSIMMON = "#ff7e1c"
MUM = "#ffe650"
RICEFLOUR = "#fbf6e8"
PLUM = "#9450c4"
BEAN = "#62bc3a"
INDIGO = "#2c60d0"
INDIGO_DARK = "#1e4094"
CRIMSON = "#e02c20"
GILT = "#f0be48"
LAMP = "#ffd890"
LANTERN = "#ff4a2a"
SALT = "#f4f8fa"
JAR = "#96522a"
JAR_DARK = "#74401e"
BAMBOO = "#98c440"
BAMBOO_DARK = "#6c9c30"
STRAW = "#f0d060"
TEA = "#4c9a34"
LEAF = "#3f9a3a"

# what dries where: red's side is chilies and persimmons, blue's cloth and
# plums and flour, both of them corn and chrysanthemums
TRAYS = {
    "chili": (CHILI, "tulou_chili"), "corn": (CORN, "tulou_corn"),
    "persimmon": (PERSIMMON, "tulou_persimmon"), "mum": (MUM, "tulou_mum"),
    "plum": (PLUM, "tulou_beans"), "bean": (BEAN, "tulou_beans"),
    "noodle": (RICEFLOUR, "tulou_noodle"), "indigo": ("#3a78f0", "tulou_beans"),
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
R_OUT, R_WALL, R_ROOM, R_RAIL = 50.0, 46.5, 39.5, 30.0
STOREY = 10.0
FLOOR1, FLOOR2 = COURT + STOREY, COURT + 2 * STOREY
R_EAVE, R_WALK1, R_WALK0, R_DRIP = 55.0, 45.0, 38.0, 28.0
ROOF_EAVE, ROOF_WALK = COURT + 32.0, COURT + 35.0
SEGS = 32
STEP = 2.0 * math.pi / SEGS
TWIST = 0.0021               # keeps every segment off the quarter turn
SHELF = 48.0                 # where the gorge's rock stops and the hill starts
GATE = (189.4, 202.0, 14.4)  # the gatehouse: x from, x to, half its width
BAY = (226.5, 253.5, 38.4, 46.4)        # the stair bays, north (and south, -z)
EBAY = (278.4, 286.5, 13.4)             # the well-room, the lofts over it
SHAFT = (280.0, 286.5, -6.0, 26.0)      # the stair down from the well-room
STEPS = ((95.0, 122.0, RIM, 36.0), (138.0, 162.0, 36.0, COURT))
STEPS_Z = 13.0
YARD = (162.0, 196.0, -38.0, 38.0)
POND = (180.0, 0.0, 15.0)               # the half-moon pond: its straight edge's middle
# the bridge
DECK, MILL, LOFT, LOFT_TOP = RIM, 11.0, 33.0, 43.0
SPAN = 46.0                  # half the length of the decks over the gorge
TOWER = (46.0, 78.0, 16.0)
WHEEL = (0.0, 20.5, -62.0, 20.0)        # the noria: its axle, its radius
WALKWAY = 36.0
FLUME = (-66.0, -55.0)       # the flume: trough and plank walk
GANTRY = (6.0, 13.0, -40.0, -34.0)
# the passage: (x0, x1, z0, z1, floor, ceiling)
PASS_Z = (31.0, 41.0)
MOUTH = (34.0, 69.0, 31.0, 41.0, 3.0, 14.0)
SALT_CAVE = (70.0, 98.0, 24.0, 48.0, 3.0, 17.0)
WINE_CAVE = (124.0, 156.0, 22.0, 50.0, 13.0, 25.0)
VAULT = (226.0, 254.0, 24.0, 48.0, 28.0, 40.0)
BACK_RUN = (255.0, 275.0, 31.0, 41.0, 28.0, 40.0)
WELL_RUN = (276.0, 288.0, 26.0, 42.0, 28.0, 40.0)
WINE_HOLE = (126.4, 139.0, 43.0, 49.5)
# the village
STREET = (58.0, 70.0)
SHOP = (117.0, 145.0, 42.0, 57.0, 28.0)
SQUARE = (128.0, 170.0, 96.0, 132.0, 38.0)
TEA_HOUSE = (120.0, 160.0, -120.0, -88.0, 36.0)
THRESH = (212.0, 256.0, 106.0, 146.0, 54.0)
DYE = ((200.0, 230.0, -142.0, -92.0, 50.0), (246.0, 270.0, -142.0, -94.0, 58.0))
PADDY = (134.0, 180.0, -186.0, -160.0, 36.0)
GROVE = (60.0, 118.0, -178.0, -132.0)
FOOTBRIDGE = (109.0, 117.0)
MOON = (-196.0, -184.0)
WEIR = -110.0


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


def hpanel(h: Half, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """The same on ``h``'s half: ``facing`` is "in" (to the river), "out",
    "z+" or "z-"."""
    side = {"in": h.inward, "out": h.outward}.get(facing, facing)
    return panel(h.b, h.x(x), y, z, w, hgt, side, colour, decal=decal, d=d, **kw)


def sticker(h: Half, x, y, z, w, hgt, facing, decal, d=0.1):
    """A cut-out: only its painted picture shows, the rest of it clear."""
    return hpanel(h, x, y, z, w, hgt, facing, "#ffffff", decal=decal, d=d, alpha=-1.0)


def wrap(part):
    """Print the part's decal over all of it, not only its front."""
    part["dw"] = 1
    return part


def smooth(k: float) -> float:
    k = max(0.0, min(1.0, k))
    return k * k * (3.0 - 2.0 * k)


def say(text: str, bg: str, fg: str, aspect: float) -> str:
    return kit.sign_decal(text, bg, fg, aspect)


# ----------------------------------------------------------------- the harvest
def tray(h: Half, x, y, z, size, kind, tilt=None):
    """A round winnowing tray of something drying, flat on whatever is at
    ``y`` -- or leaning, ``tilt`` = (pitch, turn)."""
    colour, decal = TRAYS[kind]
    kw = {} if tilt is None else {"r": [tilt[0], tilt[1], 0.0]}
    return wrap(h.cyl(x, y + 0.2, z, size, 0.4, size, colour, collide=False, decal=decal, **kw))


def rack(h: Half, x, y, z, facing, kinds, reach=7.0, gap=5.4):
    """Poles pushed out of an upper window, trays laid along them: how a
    village with no flat ground dries a harvest."""
    b = h.b
    side = {"in": h.inward, "out": h.outward}.get(facing, facing)
    ox, oz = OUT[side]
    n = len(kinds)
    wide = gap * n
    cx = h.x(x)
    for k in range(n + 1):
        off = -wide / 2.0 + k * gap
        px, pz = cx + (off if oz else 0.0), z + (off if ox else 0.0)
        b.box([px + ox * reach / 2.0, y, pz + oz * reach / 2.0],
              [abs(ox) * reach + abs(oz) * 0.3, 0.3, abs(oz) * reach + abs(ox) * 0.3], BAMBOO_DARK,
              collide=False)
    for k, kind in enumerate(kinds):
        off = -wide / 2.0 + (k + 0.5) * gap
        px, pz = cx + (off if oz else 0.0), z + (off if ox else 0.0)
        colour, decal = TRAYS[kind]
        for j in range(max(1, int(reach // 5.4))):
            out = 3.2 + j * 5.2
            wrap(b.cyl([px + ox * out, y + 0.35, pz + oz * out], [5.0, 0.4, 5.0], colour,
                       collide=False, decal=decal))


def bunch(h: Half, x, y, z, kind, s=1.0):
    """A bunch of corn cobs, chilies or persimmons hung under an eave."""
    c = {"corn": CORN, "chili": CHILI, "persimmon": PERSIMMON, "indigo": INDIGO, "garlic": LIME}[kind]
    wrap(h.box(x, y - 1.6 * s, z, 1.1 * s, 3.2 * s, 1.1 * s, c, collide=False, decal="tulou_bunch"))
    h.box(x, y - 3.5 * s, z, 0.6 * s, 0.8 * s, 0.6 * s, c, collide=False)


def basket(h: Half, x, y, z, w=3.0, kind="corn", solid=True):
    """A bamboo basket heaped with ``kind``."""
    colour, decal = TRAYS[kind]
    wrap(h.cyl(x, y + w * 0.3, z, w, w * 0.6, w, PLANK, decal="tulou_weave", collide=solid))
    wrap(h.sphere(x, y + w * 0.6, z, w * 0.9, w * 0.5, w * 0.9, colour, collide=False, decal=decal))


def jar(h: Half, x, y, z, s=1.0, solid=True):
    """A brown jar of rice wine with a red paper seal."""
    return wrap(h.cyl(x, y + 1.7 * s, z, 2.8 * s, 3.4 * s, 2.8 * s, JAR, decal="tulou_jar", collide=solid))


def sack(h: Half, x, y, z, w=2.6, d=1.8, hgt=1.4, c="#e0cda0"):
    h.box(x, y + hgt / 2.0, z, w, hgt, d, c)


def stool(h: Half, x, y, z):
    h.cyl(x, y + 0.75, z, 1.7, 1.5, 1.7, WOOD_LIGHT)


def table(h: Half, x, y, z, w=4.0, d=4.0, c=WOOD):
    h.box(x, y + 2.5, z, w, 0.4, d, c)
    h.box(x, y + 1.15, z, w * 0.5, 2.3, d * 0.5, WOOD_DARK)


def stook(h: Half, x, y, z, s=1.0):
    """A stook of cut rice, tied at the neck."""
    wrap(h.cone(x, y + 2.6 * s, z, 4.6 * s, 5.2 * s, 4.6 * s, STRAW, decal="tulou_straw"))
    h.cyl(x, y + 3.7 * s, z, 1.7 * s, 0.5 * s, 1.7 * s, "#b8883a", collide=False)


def lantern(h: Half, x, y, z, s=1.0, colour=LANTERN):
    """A round paper lantern hung from ``y`` down, its tassel under it."""
    h.box(x, y - 1.9 * s, z, 0.26 * s, 3.9 * s, 0.26 * s, GILT, collide=False)
    wrap(h.sphere(x, y - 1.95 * s, z, 2.4 * s, 2.1 * s, 2.4 * s, colour, material="neon", collide=False,
                  decal="tulou_paper"))


def fence(h: Half, x0, x1, z0, z1, y, hgt=2.6, decal="tulou_fence"):
    """A rail of split bamboo: solid to lean on and to hide nobody, its
    canes cut out of the paint so you see the drop through it."""
    hbox(h, x0, x1, y, y + hgt, z0, z1, BAMBOO, alpha=0.0)
    along_x = x1 - x0 > z1 - z0
    a, c = (x0, x1) if along_x else (z0, z1)
    m = (z0 + z1) / 2.0 if along_x else (x0 + x1) / 2.0
    n = max(1, int(round((c - a) / 7.0)))
    for i in range(n):
        p, q = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
        if along_x:
            part = hbox(h, p, q, y, y + hgt, m - 0.07, m + 0.07, "#ffffff", collide=False, decal=decal, alpha=-1.0)
        else:
            part = hbox(h, m - 0.07, m + 0.07, y, y + hgt, p, q, "#ffffff", collide=False, decal=decal, alpha=-1.0)
        wrap(part)
    if along_x:
        hbox(h, a, c, y + hgt - 0.3, y + hgt + 0.06, m - 0.24, m + 0.24, BAMBOO, collide=False)
    else:
        hbox(h, m - 0.24, m + 0.24, y + hgt - 0.3, y + hgt + 0.06, a, c, BAMBOO, collide=False)


def wall_lamp(h: Half, x, y, z, facing, s=1.0):
    """A square lantern on a bracket, on a wall."""
    side = {"in": h.inward, "out": h.outward}.get(facing, facing)
    ox, oz = OUT[side]
    b, cx = h.b, h.x(x)
    b.box([cx + ox * 0.7, y + 1.4 * s, z + oz * 0.7], [0.3 + abs(ox) * 1.1, 0.3, 0.3 + abs(oz) * 1.1],
          WOOD_DARK, collide=False)
    b.box([cx + ox * 1.1, y + 0.2 * s, z + oz * 1.1], [1.3 * s, 2.0 * s, 1.3 * s], LAMP,
          material="neon", collide=False)
    b.box([cx + ox * 1.1, y - 0.9 * s, z + oz * 1.1], [1.6 * s, 0.24, 1.6 * s], CRIMSON, collide=False)


# ------------------------------------------------------------------ the trees
def fruit_tree(h: Half, x, y, z, s=1.0, bare=False):
    """A persimmon in October: dark crooked boughs, more fruit than leaf."""
    h.cyl(x, y + 3.6 * s, z, 1.7 * s, 7.2 * s, 1.7 * s, "#5c4030")
    for k in range(2):
        a = k * 2.6 + x * 0.37 + z * 0.11
        h.box(x + math.cos(a) * 1.8 * s, y + 7.6 * s, z + math.sin(a) * 1.8 * s, 0.7 * s, 4.4 * s, 0.7 * s,
              "#5c4030", collide=False, r=[0.7 * math.sin(a), 0.0, -0.7 * math.cos(a)])
    for k in range(3 if not bare else 2):
        a = k * 1.7 + x * 0.21
        r = 0.0 if k == 0 else 3.0 * s
        w = (7.6 if k == 0 else 5.4) * s
        wrap(h.sphere(x + math.cos(a) * r, y + (10.4 if k == 0 else 8.8 + (k % 2) * 1.0) * s,
                      z + math.sin(a) * r, w, w * 0.74, w, ("#d8702a", "#7a9a34", "#c85a28", "#94a83a")[k],
                      collide=False, decal="tulou_fruit"))


def broad_tree(h: Half, x, y, z, s=1.0, c=LEAF):
    """A longan or a banyan: the shade a village sits in."""
    h.cyl(x, y + 5.0 * s, z, 3.2 * s, 10.0 * s, 3.2 * s, "#7a5a40")
    for k in range(2):
        a = k * 2.4 + 0.5
        h.box(x + math.cos(a) * 3.0 * s, y + 9.6 * s, z + math.sin(a) * 3.0 * s, 1.2 * s, 7.0 * s, 1.2 * s,
              "#7a5a40", collide=False, r=[0.85 * math.sin(a), 0.0, -0.85 * math.cos(a)])
    for dx, dy, dz, w in ((0.0, 15.4, 0.0, 14.0), (5.4, 13.0, 2.0, 10.0), (-5.0, 13.4, 3.2, 10.8),
                          (0.6, 13.0, -5.6, 10.6)):
        wrap(h.sphere(x + dx * s, y + dy * s, z + dz * s, w * s, w * 0.6 * s, w * s, c, collide=False,
                      decal="tulou_leaves"))


def bamboo(h: Half, x, y, z, s=1.0, solid=True, lean=0.0):
    """One culm of giant bamboo and its plume of leaves."""
    hgt = 22.0 * s
    wrap(h.cyl(x, y + hgt / 2.0, z, 1.05, hgt, 1.05, BAMBOO, decal="tulou_bamboo", collide=solid))
    a = x * 1.3 + z * 0.7
    for k in range(3):
        aa = a + k * 2.1
        h.box(x + math.cos(aa) * 1.9, y + hgt * (0.74 + k * 0.11), z + math.sin(aa) * 1.9, 4.6, 3.4, 0.24,
              (BAMBOO, BAMBOO_DARK, GRASS_LIGHT)[k], collide=False, r=[0.35, -aa, 0.5], decal="")


# ================================================================== roofs
def slope(b, x, y, z, w, long, facing, pitch, colour=TILE, t=0.8, decal="tulou_tiles"):
    """One plane of tiles ``w`` wide and ``long`` down its slope, falling
    away toward ``facing``; (x, y, z) is the middle of its underside."""
    ox, oz = OUT[facing]
    lift = t / 2.0
    return b.box([x + ox * math.sin(pitch) * lift, y + math.cos(pitch) * lift,
                  z + oz * math.sin(pitch) * lift],
                 [w, long, t], colour, r=[-(math.pi / 2.0 - pitch), TURN[facing], 0.0],
                 decal=decal, collide=False)


def gabled(b, area, y, rise, along="x", over=2.0, solid=4, tails=True, colour=TILE, ends=None,
           ridge=LIME):
    """A pitched roof of grey tiles over ``area`` with its eaves at ``y``:
    two planes, a white ridge (its ends swept up: the swallow's tail of the
    south), painted eaves, limewashed gables.  ``solid`` clear steps inside
    it are what a body lands on."""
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
            panel(b, centre, y + 0.1, mid + s * half, length, 0.9, f, TILE_DARK, decal="tulou_eave", d=0.3,
                  collide=True)
        else:
            slope(b, mid + s * half / 2.0, y + rise / 2.0, centre, length, long + 0.3, f, pitch, colour)
            panel(b, mid + s * half, y + 0.1, centre, length, 0.9, f, TILE_DARK, decal="tulou_eave", d=0.3,
                  collide=True)
    top = y + rise + 0.9
    if along == "x":
        b.box([centre, top, mid], [length + 0.4, 1.2, 1.4], TILE_DARK)
        b.box([centre, top + 0.75, mid], [length + 0.8, 0.4, 1.7], ridge)
    else:
        b.box([mid, top, centre], [1.4, 1.2, length + 0.4], TILE_DARK)
        b.box([mid, top + 0.75, centre], [1.7, 0.4, length + 0.8], ridge)
    if tails:
        for s in (-1.0, 1.0):
            for k, (d, up, turn) in enumerate(((1.2, 0.5, 0.35), (3.0, 1.6, 0.65))):
                at = centre + s * (length / 2.0 + d - 0.6)
                if along == "x":
                    b.box([at, top + up, mid], [2.6, 0.8 - k * 0.15, 1.2 - k * 0.3], ridge,
                          r=[0.0, 0.0, s * turn], collide=False)
                else:
                    b.box([mid, top + up, at], [1.2 - k * 0.3, 0.8 - k * 0.15, 2.6], ridge,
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
        w = half * (1.0 - (i + 0.5) / solid) if i else half - 0.03
        ya, yb = y + rise * i / solid + (0.4 if i else -0.37), y + rise * (i + (1.0 if i else 0.6)) / solid + 0.4
        if i == 1:
            ya = y + rise * 0.6 / solid + 0.4
        if along == "x":
            box(b, a0 + 0.04, a1 - 0.04, ya, yb, mid - w, mid + w, TILE, alpha=0.0)
        else:
            box(b, mid - w, mid + w, ya, yb, a0 + 0.04, a1 - 0.04, TILE, alpha=0.0)


def hipped(b, cx, cz, hx, hz, y, rise, inset, colour=TILE, flick=1.0, ridge=LIME, lamps=True, bare=""):
    """One tier of a pagoda's roof: four planes of tiles up from eaves
    ``hx`` by ``hz`` to ``inset`` in from them, a stepped core inside that is
    what you would stand on, white hips with their ends flicked up."""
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
        if f != bare:           # (a roof may run into another there)
            panel(b, cx + ex, y + 0.05, cz + ez, w, 0.8, f, TILE_DARK, decal="tulou_eave", d=0.24, collide=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            turn = math.atan2(sx, sz)
            run = inset * math.sqrt(2.0)
            p2 = math.atan2(rise, run)
            b.box([cx + sx * (hx - inset / 2.0), y + rise / 2.0 + 0.55, cz + sz * (hz - inset / 2.0)],
                  [0.9, 0.8, math.hypot(run, rise)], ridge, r=[p2, turn, 0.0], collide=False)
            b.box([cx + sx * (hx + 0.7 * flick), y + 0.9 * flick, cz + sz * (hz + 0.7 * flick)],
                  [0.8, 0.6, 3.2 * flick], ridge, r=[-0.62, turn, 0.0], collide=False)
            if lamps:
                b.box([cx + sx * (hx - 0.3), y - 1.1, cz + sz * (hz - 0.3)], [1.1, 1.5, 1.1], LANTERN,
                      material="neon")
                b.box([cx + sx * (hx - 0.3), y - 0.3, cz + sz * (hz - 0.3)], [0.3, 0.7, 0.3], WOOD_DARK,
                      collide=False)


def finial(b, x, y, z, s=1.0):
    """The gourd on top of a pagoda."""
    b.cyl([x, y + 0.6 * s, z], [3.2 * s, 1.2 * s, 3.2 * s], TILE_DARK)
    b.sphere([x, y + 2.4 * s, z], [3.0 * s, 2.8 * s, 3.0 * s], GILT, collide=False, material="metal")
    b.sphere([x, y + 4.6 * s, z], [2.0 * s, 2.0 * s, 2.0 * s], GILT, collide=False, material="metal")
    b.cone([x, y + 7.0 * s, z], [0.7 * s, 3.6 * s, 0.7 * s], GILT, collide=False, material="metal")


# ================================================================== the hill
def swell(z: float) -> float:
    """The hillside's spurs and hollows: what bends the terraces."""
    return 4.6 * math.cos(z * math.pi / 64.0) + 1.6 * math.sin(z * math.pi / 37.0 + 0.6)


def _outside(x, z, x0, x1, z0, z1) -> float:
    dx = max(x0 - x, 0.0, x - x1)
    dz = max(z0 - z, 0.0, z - z1)
    return math.hypot(dx, dz)


# flat ground cut into the slope: (x0, x1, z0, z1, level, how far it eases out)
PADS = (
    (48.0, 100.0, -34.0, 34.0, RIM, 14.0),             # the bridge's plaza
    (160.0, 200.0, -38.0, 38.0, COURT, 20.0),          # the yard before the gate
    (122.0, 138.0, -14.0, 14.0, 36.0, 8.0),            # the landing half way up the steps
    (125.0, 137.0, -84.0, -13.0, 36.0, 12.0),          # the contour path to the tea house
    (125.0, 137.0, 13.0, 30.0, 34.0, 10.0),            # and down to the village
    (80.0, 105.0, 40.0, 90.0, 22.0, 7.0),              # the lower village
    (116.0, 146.0, 40.0, 72.0, 28.0, 8.0),             # the wine shop
    (106.0, 124.0, 71.0, 90.0, 26.0, 6.0),
    (155.0, 176.0, 42.0, 72.0, 34.0, 8.0),             # the upper village
    (156.0, 178.0, 71.0, 89.0, 36.0, 6.0),
    (126.0, 172.0, 94.0, 134.0, 38.0, 10.0),           # the square house
    (116.0, 166.0, -124.0, -84.0, 36.0, 12.0),         # the tea house
    (208.0, 260.0, 102.0, 150.0, 54.0, 14.0),          # the threshing floor
    (197.0, 233.0, -146.0, -90.0, 50.0, 12.0),         # the dye yard, lower
    (246.0, 274.0, -146.0, -92.0, 58.0, 12.0),         # and upper
    (243.0, 257.0, 44.0, 61.0, FLOOR1, 6.0),           # the ring's side doors
    (243.0, 257.0, -61.0, -44.0, FLOOR1, 6.0),
    (284.0, 304.0, -8.0, 8.0, FLOOR2, 6.0),            # and its back one
    (132.0, 182.0, -187.0, -159.0, 36.0, 10.0),        # the buffalo's paddy
    (48.0, 64.0, -199.0, -181.0, 28.0, 10.0),          # the moon bridge's foot
    (48.0, 64.0, 104.0, 122.0, RIM, 8.0),              # the footbridge's
    (48.0, 69.0, -112.0, -97.0, RIM, 6.0),             # the stair down to the weir
    (48.0, 56.0, 140.0, 176.0, RIM, 8.0),              # and the one to the fall's ledge
)
# swells on the flat by the river: (x, z, reach, how high)
KNOLLS = ((76.0, 160.0, 22.0, 9.0), (84.0, -46.0, 13.0, 3.0), (74.0, -126.0, 14.0, 5.0),
          (72.0, 132.0, 11.0, 3.4))


def lay(x: float, z: float) -> float:
    """The lie of the land at |x|, z: a slope of one in five, swelling and
    hollowing, eased flat where something is built, and following the ring
    round so that each of its doors is on the level."""
    natural = RIM + SLOPE * (x - 80.0)
    d = math.hypot(x - RX, z)
    calm = 1.0 - smooth((d - 58.0) / 46.0)
    h = natural + swell(z) * smooth((x - 84.0) / 44.0) * (1.0 - calm)
    # the valley closes up at its head and its foot
    ends = smooth((abs(z) - 150.0) / 60.0)
    h += ends * 9.0 * (1.0 - smooth((x - 150.0) / 110.0))
    h = max(RIM, h)
    for kx, kz, reach, up in KNOLLS:
        h += up * smooth(1.0 - math.hypot(x - kx, z - kz) / reach)
    for x0, x1, z0, z1, level, ease in PADS:
        away = _outside(x, z, x0, x1, z0, z1)
        if away < ease:
            k = 1.0 - smooth(away / ease)
            h = h * (1.0 - k) + level * k
    return h


def level_at(x: float, z: float) -> float:
    return 2.0 * math.floor(lay(x, z) / 2.0 + 0.5)


# what a terrace is laid with: its two tones, turn about by level
LAID = {
    "plaza": (STONE_LIGHT, STONE), "yard": (STONE, STONE_LIGHT), "ring": (PATH, STONE_LIGHT),
    "street": (STONE, PATH), "path": (PATH, "#dccba4"), "court": (STONE, STONE),
    "grass": (GRASS, GRASS_LIGHT), "orchard": (GRASS_LIGHT, GRASS), "bank": (GRASS_DARK, GRASS),
    "earth": ("#e2b878", "#d6aa6a"), "litter": ("#c4a850", "#b49a48"), "tea": ("#b8874e", "#a87a46"),
}
# what grows on one: how deep it stands, its colour(s), its painted top
CROPS = {
    "gold": (0.4, GOLD, "tulou_rice"),
    "green": (0.34, GREEN, "tulou_shoots"),
    "mirror": (0.2, MIRROR, "tulou_mirror"),
    "stubble": (0.16, STUBBLE, "tulou_stubble"),
    "mud": (0.12, MUD, "tulou_furrow"),
    "greens": (0.3, ("#6cbc3c", "#7ccc48"), "tulou_greens"),
    "marigold": (0.44, ("#ffb020", "#ff9420"), "tulou_flowers"),
}
BROOK = (33.0, 39.0, 160.0)      # z from, z to, how far up the hill it rises


class Hill:
    """One half's hillside, cut into terraces.

    The slope is read off :func:`lay` a strip of z at a time and turned into
    runs of one level, so the edges of the terraces bend with the hill; then
    runs that match across strips are joined.  ``cuts`` are left empty for
    whatever is built there; over ``caves`` the ground only starts at the
    given height, so there is air under it."""

    STRIPS = (0.0, 6.5, 13.0, 19.0, 25.0, 33.0, 39.0, 43.5, 46.6, 49.0, 52.0, 58.0, 64.0, 70.0)

    def __init__(self):
        self.cuts: List[Tuple[float, float, float, float]] = []
        self.caves: List[Tuple[float, float, float, float, float]] = []

    def strips(self) -> List[float]:
        out = list(self.STRIPS)
        z = out[-1]
        while z + 8.4 < HALF[1]:
            z += 8.4 if z < 120.0 else 10.5
            out.append(z)
        out[-1] = HALF[1]
        out.append(HALF[1] + 16.0)
        return sorted({-v for v in out} | set(out))

    def runs(self, zm: float) -> List[Tuple[float, float, float, str]]:
        out: List[List] = []
        edge = HALF[0]
        ring = 48.2
        inside = abs(zm) < ring
        xl = RX - math.sqrt(ring * ring - zm * zm) if inside else 0.0
        xr = RX + math.sqrt(ring * ring - zm * zm) if inside else 0.0
        bank = abs(zm) > HALF[1]
        for xi in range(int(SHELF), int(edge) + 16):
            x = xi + 0.5
            if inside and xl < x < xr:
                continue
            level = level_at(min(x, edge), max(-HALF[1], min(HALF[1], zm)))
            what = "bank" if bank or x > edge else crop(x, zm, level)
            if what == "bank":
                level += 14.0
            if out and out[-1][2] == level and out[-1][3] == what and abs(out[-1][1] - xi) < 0.01:
                out[-1][1] = xi + 1.0
            else:
                out.append([float(xi), xi + 1.0, level, what])
        # nothing narrower than a stride: a sliver joins the terrace below it
        k = 0
        while k < len(out):
            if out[k][1] - out[k][0] < 3.0 and len(out) > 1:
                near = k - 1 if k > 0 and abs(out[k - 1][1] - out[k][0]) < 0.01 else k + 1
                if near < len(out):
                    out[near][0] = min(out[near][0], out[k][0])
                    out[near][1] = max(out[near][1], out[k][1])
                    del out[k]
                    continue
            k += 1
        if inside:
            for run in out:
                if run[0] < xl < run[1] + 1.0 and run[1] <= xl + 1.0:
                    run[1] = xl
                if run[1] > xr > run[0] - 1.0 and run[0] >= xr - 1.0:
                    run[0] = xr
            out.append([xl, xr, COURT, "court"])
            out.sort()
        return [tuple(run) for run in out]

    def cells(self) -> List[Tuple[float, float, float, float, float, str, float]]:
        """(x0, x1, z0, z1, level, what, base) for the whole half."""
        strips = self.strips()
        edges = set(strips)
        for zone in list(self.cuts) + [c[:4] for c in self.caves]:
            edges |= {v for v in zone[2:4] if strips[0] < v < strips[-1]}
        edges_z = sorted(edges)
        done: List[List] = []
        open_: Dict[Tuple, List] = {}
        si = 0
        cached = None
        for z0, z1 in zip(edges_z, edges_z[1:]):
            while strips[si + 1] < z0 + 1e-6:
                si += 1
                cached = None
            zm = (strips[si] + strips[si + 1]) / 2.0
            if cached is None:
                cached = self.runs(zm)
            now: Dict[Tuple, List] = {}
            mid = (z0 + z1) / 2.0
            for x0, x1, level, what in cached:
                xs = {x0, x1}
                here = [c for c in self.cuts if c[2] < mid < c[3]]
                under = [c for c in self.caves if c[2] < mid < c[3]]
                for c in here + under:
                    xs |= {v for v in c[0:2] if x0 < v < x1}
                cuts = sorted(xs)
                joined: List[List] = []
                for a, c in zip(cuts, cuts[1:]):
                    xm = (a + c) / 2.0
                    if any(q[0] < xm < q[1] for q in here):
                        continue
                    base = 0.0
                    for q in under:
                        if q[0] < xm < q[1]:
                            base = max(base, q[4])
                    if joined and joined[-1][1] == a and joined[-1][2] == base:
                        joined[-1][1] = c
                    else:
                        joined.append([a, c, base])
                for a, c, base in joined:
                    key = (round(a, 3), round(c, 3), level, what, base)
                    prev = open_.get(key)
                    if prev is not None and abs(prev[3] - z0) < 1e-6:
                        prev[3] = z1
                        now[key] = prev
                    else:
                        cell = [a, c, z0, z1, level, what, base]
                        done.append(cell)
                        now[key] = cell
            open_ = now
        return [tuple(cell) for cell in done]

    def build(self, h: Half) -> None:
        for x0, x1, z0, z1, level, what, base in self.cells():
            i = int(round((level - RIM) / 2.0))
            if base >= level - 0.5:
                continue
            if what == "brook":
                # a bed a step down, the water over it, a little fall at its foot
                hbox(h, x0, x1, base, level - 1.2, z0, z1, STONE_DARK, studs=True)
                hbox(h, x0, x1, level - 0.7, level - 0.4, z0, z1, WATER, collide=False,
                     material="glass", alpha=0.72)
                if x0 > SHELF + 0.5 and level_at(x0 - 1.0, 36.0) < level:
                    hbox(h, x0 - 0.34, x0 - 0.03, level - 2.5, level - 0.34, z0 + 0.3, z1 - 0.3, FOAM,
                         collide=False, material="glass", alpha=0.8)
                continue
            if what in LAID:
                hbox(h, x0, x1, base, level, z0, z1, LAID[what][i % 2], studs=True)
                continue
            hbox(h, x0, x1, base, level, z0, z1, BUND[i % 2], studs=True)
            a = x0 + 0.9
            if x1 - a < 1.0:
                continue
            top, colour, decal = CROPS[what]
            c = colour[i % len(colour)] if isinstance(colour, tuple) else colour
            wrap(hbox(h, a, x1, level, level + top, z0, z1, c, collide=False, decal=decal))


# ribbons of crops, one to a level, changing over at the steps
NORTH = ("green", "green", "mirror", "gold", "gold", "gold", "mirror", "mirror", "gold", "gold", "stubble",
         "stubble", "green", "gold", "gold", "mirror", "gold", "gold", "green", "green", "mirror", "gold", "gold",
         "gold")
SOUTH = ("gold", "gold", "mirror", "mirror", "gold", "gold", "green", "mirror", "gold", "gold", "gold", "mirror",
         "stubble", "stubble", "gold", "gold", "mirror", "mirror", "green", "green", "gold", "gold", "mirror",
         "gold")


def crop(x: float, z: float, level: float) -> str:
    """What lies on the terrace at ``level`` here."""
    d = math.hypot(x - RX, z)
    if x <= 100.0 and abs(z) <= 34.0:
        return "plaza"
    if BROOK[0] < z < BROOK[1] and x < BROOK[2]:
        return "brook"
    if YARD[0] <= x <= YARD[1] and abs(z) < 39.0:
        return "yard"
    if d < 60.0:
        return "ring"
    if STREET[0] <= z <= STREET[1] and 78.0 <= x <= 192.0:
        return "street"
    if 125.0 <= x <= 137.0 and -84.0 < z < STREET[0]:
        return "path"
    if abs(z) < 13.0 and x < 164.0:
        return "grass"
    for x0, x1, z0, z1, level_, ease in PADS[5:]:
        if x0 - 1.0 <= x <= x1 + 1.0 and z0 - 1.0 <= z <= z1 + 1.0:
            if (z0, level_) == (-187.0, 36.0):
                return "mud"
            return "earth" if level_ in (50.0, 54.0, 58.0) else "path"
    if x < 98.0:
        # the flat by the river: kitchen gardens, a duck pond, flowers, grass
        if GROVE[2] < z < GROVE[3] or -200.0 < z < -172.0 and x < 112.0:
            return "litter"
        if 66.0 <= x and 90.0 < z < 102.0 or 66.0 <= x and -78.0 < z < -66.0:
            return "greens"
        if 66.0 <= x and -92.0 < z < -80.0:
            return "marigold"
        return "grass"
    if GROVE[2] < z < GROVE[3] and x < GROVE[1]:
        return "litter"
    if z > 152.0 and x > 176.0:
        return "orchard"
    if -134.0 < z < -72.0 and (100.0 < x < 116.0 or 166.0 < x < 194.0):
        return "tea"
    i = int(round((level - RIM) / 2.0))
    if (level, z > 0) in ((62.0, True), (60.0, False)):
        return "marigold"
    return (NORTH if z > 0 else SOUTH)[i % 24]


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the wind-and-rain bridge", 78.0)
    b.intro = ["Roundhouse Harvest -- a whole village lives in each ring, and today every one of "
               "them is out drying the harvest.",
               "Muster in the towers of the covered bridge; the flags are in the ancestral halls "
               "in the courts of the two great round houses.",
               "There is an old smugglers' passage behind the little falls in the gorge wall. It "
               "comes up in the well-room, right behind the hall."]
    b.extra.update({"accent": "#ff8a2a", "weather": "leaves"})
    kit.ground(b, GROUND, soil="#6a5a40", material="")
    for h in halves(b):
        hill = Hill()
        _plan(hill)
        hill.build(h)
        _gorge(b, h)
        for place in PLACES:
            place(b, h)
    for place in MIDDLE:
        place(b)


def _plan(hill: Hill) -> None:
    """What is left out of the hill and what is hollow under it."""
    hill.cuts += [
        (48.0, 61.0, 17.0, 23.0),                      # the stair from the plaza to the mill
        (48.0, 67.0, -108.0, -101.0),                  # and the one down to the weir
        (WINE_HOLE[0], WINE_HOLE[1], WINE_HOLE[2] - 1.0, WINE_HOLE[3] + 1.0),
        (SHAFT[0] - 1.0, SHAFT[1] + 1.0, SHAFT[2], 14.0),
        (112.0, 125.0, -70.0, -55.0),                  # the flume's abutment
    ] + [(x0, x1, -STEPS_Z - 1.2, STEPS_Z + 1.2) for x0, x1, _ya, _yb in STEPS]
    for x0, x1, z0, z1, floor, ceil in rooms_below():
        hill.caves.append((x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0, ceil + 1.5))


def rooms_below() -> List[Tuple[float, float, float, float, float, float]]:
    """Every length of the passage: the caves and the stepped cuts between."""
    out = [MOUTH, SALT_CAVE]
    for i in range(8):
        f = SALT_CAVE[4] + 1.25 * (i + 1)
        out.append((99.0 + 3.0 * i, 102.0 + 3.0 * i, PASS_Z[0], PASS_Z[1], f, f + 12.0))
    out.append(WINE_CAVE)
    for i in range(12):
        f = WINE_CAVE[4] + 1.25 * (i + 1)
        a = 157.0 + 68.0 * i / 12.0
        out.append((a, a + 68.0 / 12.0, PASS_Z[0], PASS_Z[1], f, f + 12.0))
    out += [VAULT, BACK_RUN, WELL_RUN]
    # the shaft's foot, under the ring's wall
    out.append((SHAFT[0], SHAFT[1], 14.0, SHAFT[3], WELL_RUN[4], 42.4))
    return out


# ==================================================================== gorge
def _gorge(b, h: Half) -> None:
    """The gorge: gravel banks, ledges of rock you can climb, the river."""
    rng = random.Random(0x60E6)
    z = -HALF[1]
    # where something else is built: the bridge's abutment and the mill's
    # stairs, the passage's mouth, the stairs to the weir and to the fall
    cut_low = [(25.0, 48.0, -16.0, 24.0), (25.0, 48.0, 30.0, 42.0), (25.0, 48.0, -108.0, -101.0),
               (18.0, 48.0, 172.0, 204.0)]
    cut_mid = cut_low + [(34.0, 41.0, 146.0, 172.0)]
    while z < HALF[1] - 1.0:
        z1 = min(HALF[1], z + 12.0)
        e = [28.0 + rng.uniform(-1.6, 1.6), 34.0 + rng.uniform(-1.4, 1.2),
             40.0 + rng.uniform(-1.4, 1.2)]
        c = [rng.choice(ROCK) for _ in range(3)]
        for part, top, colour in (((18.0, 32.5, z, z1), 2.0, GRAVEL), ((e[0], e[1], z, z1), 8.5, c[0]),
                                  ((e[1], e[2], z, z1), 15.0, c[1]), ((e[2], SHELF, z, z1), RIM, c[2])):
            for q in carve(part, cut_mid if top > 2.0 else [(18.0, 48.0, 172.0, 204.0)]):
                if q[1] - q[0] > 0.05 and q[3] - q[2] > 0.05:
                    inset = 0.03 if top == 2.0 else 0.0
                    hbox(h, q[0], q[1], 0.0, top, q[2] + (inset if q[2] < -203.9 else 0.0), q[3], colour,
                         studs=True)
        z = z1
    # the gravel runs on in under the rock where the ledges are cut away
    for x0, x1, z0, z1 in ((32.5, 34.0, 30.0, 42.0), (32.5, 34.0, -16.0, -12.0), (32.5, 34.0, 12.0, 17.0),
                           (32.5, 40.0, 23.0, 24.0)):
        hbox(h, x0, x1, 0.0, 2.0, z0, z1, GRAVEL, studs=True)
    kit.water_sheet(b, h.r(0.0, 18.0, -HALF[1], 186.0), 1.5, RIVER, alpha=0.78)
    # boulders the river goes round, and tufts of reed along the gravel
    for x, z, s in ((6.0, 60.0, 1.5), (13.0, 84.0, 1.1), (4.0, 132.0, 1.7), (12.0, 150.0, 1.3),
                    (14.0, -34.0, 1.2), (9.0, -128.0, 1.5), (14.0, -146.0, 1.0), (5.0, -168.0, 1.6)):
        kit.boulder(b, h.x(x), z, -0.2, s, ROCK[int(x) % 4])
    for x, z in ((20.0, 52.0), (22.0, 74.0), (19.6, 98.0), (21.0, 122.0), (20.4, 142.0), (22.0, -30.0),
                 (19.8, -48.0), (23.0, -84.0), (20.0, -124.0), (22.4, -150.0), (20.2, -172.0)):
        for k in range(4):
            a = k * 1.7 + x
            h.box(x + math.cos(a) * 1.1, 4.0, z + math.sin(a) * 1.1, 0.3, 4.4 + (k % 2) * 1.2, 0.3,
                  (GREEN[0], GRASS_DARK)[k % 2], collide=False,
                  r=[0.16 * math.sin(a), 0.0, -0.16 * math.cos(a)])
    _falls(b, h)
    _weir(b, h)
    _moon_bridge(b, h)
    _footbridge(b, h)


def _falls(b, h: Half) -> None:
    """The head of the gorge: the Hundred-Jar Fall comes over a cliff, and
    there is a ledge to run along behind it from one bank to the other."""
    # the pool's shore and the wide ledge at the foot of the stair
    hbox(h, 18.0, 22.0, 0.0, 4.4, 172.0, 190.0, ROCK[1], studs=True)
    hbox(h, 22.0, 41.0, 0.0, 8.5, 172.0, 190.0, ROCK[0], studs=True)
    hbox(h, 41.0, 48.0, 0.0, RIM, 172.0, 190.0, ROCK[2], studs=True)
    h.flight_z(146.0, 172.0, 34.0, 41.0, RIM, 8.5, STONE, fill=0.0, rise=1.3, studs=True)
    # the slot behind the water, and the cliff that leans out over it
    hbox(h, 0.0, 41.0, 0.0, 8.5, 190.0, 204.0, ROCK_IN[1], studs=True)
    hbox(h, 41.0, 48.0, 0.0, 34.0, 190.0, 204.0, ROCK[3], studs=True)
    hbox(h, 0.0, 48.0, 0.0, 20.0, 204.0, 220.0, ROCK_IN[0])
    for x0, x1, z0, top, c in ((0.0, 16.0, 190.0, 50.0, ROCK[1]), (16.0, 27.0, 189.0, 54.0, ROCK[0]),
                               (27.0, 41.0, 190.6, 45.0, ROCK[2])):
        hbox(h, x0, x1, 20.0, top, z0, 220.0, c, studs=True)
    hbox(h, 41.0, 48.0, 34.0, 38.0, 191.6, 220.0, ROCK[0], studs=True)
    hbox(h, 41.0, 48.0, 20.0, 34.0, 204.0, 220.0, ROCK[0])
    # ribs of rock and moss down the cliff, crystal lamps in the slot
    for x, y0, y1, d, c in ((18.6, 26.0, 47.0, 1.6, ROCK[3]), (24.0, 22.0, 41.0, 2.2, ROCK[1]),
                            (30.4, 24.0, 38.0, 1.8, ROCK[3]), (37.0, 21.0, 34.0, 1.4, ROCK[1])):
        z0 = 189.0 if x < 27.0 else 190.6
        hbox(h, x - 1.6, x + 1.6, y0, y1, z0 - d, z0, c)
        hbox(h, x - 1.9, x + 1.9, y1, y1 + 0.7, z0 - d - 0.2, z0, GRASS, studs=True)
    for x in (6.0, 20.0, 34.0):
        hbox(h, x - 0.9, x + 0.9, 12.0, 15.0, 203.4, 204.0, "#9ff4ff", material="neon")
        hbox(h, x - 1.4, x + 1.4, 11.4, 12.0, 202.8, 204.0, ROCK[3])
        hbox(h, x - 1.4, x + 1.4, 15.0, 15.6, 202.8, 204.0, ROCK[3])
    # the water: over the lip and down, in three sheets
    hbox(h, 0.0, 14.6, 49.7, 50.6, 189.0, 220.0, WATER, collide=False, material="glass", alpha=0.85)
    for x0, x1, zz, c, a in ((0.0, 15.0, 188.0, "#c8f2ff", 0.62), (1.6, 10.0, 187.2, FOAM, 0.5)):
        hbox(h, x0, x1, 0.6, 50.4, zz, zz + 0.7, c, collide=False, material="glass", alpha=a)
    hbox(h, 0.0, 18.0, 0.0, 0.3, 172.0, 190.0, "#1c8a80", collide=False)
    kit.water_sheet(b, h.r(0.0, 18.0, 186.0, 190.0), 1.5, FOAM, alpha=0.85)


def _weir(b, h: Half) -> None:
    """The fish weir: a V of stakes and stones across the river to wade
    along, a stair cut down to it from the rim."""
    h.flight_x(67.0, 31.0, -108.0, -101.0, RIM, 3.2, STONE, fill=0.0, rise=1.3, studs=True)
    for k in range(5):
        x = 2.2 + k * 3.6
        zz = WEIR - 10.0 + k * 2.2
        h.box(x, 1.3, zz, 3.0, 2.6, 2.4, (STONE, STONE_DARK)[k % 2], studs=True)
        for j in range(3):
            h.box(x - 1.1 + j * 1.1, 3.4, zz + 1.4, 0.34, 3.6, 0.34, BAMBOO_DARK, collide=False)
        h.box(x, 4.2, zz + 1.4, 3.7, 0.26, 0.2, BAMBOO)
    # stepping stones above it
    for k in range(5):
        h.cyl(2.0 + k * 3.9, 1.1, WEIR + 8.0, 3.2, 2.2, 3.2, STONE_LIGHT, studs=True)
    # the catch, and nets hung up to dry
    basket(h, 23.0, 2.0, WEIR + 2.0, 3.0, "bean")
    for zz in (WEIR - 9.0, WEIR - 17.0):
        h.box(25.0, 5.6, zz, 0.6, 7.2, 0.6, WOOD_DARK)
    hbox(h, 24.9, 25.1, 3.6, 8.6, WEIR - 16.7, WEIR - 9.3, "#d8e8e0", collide=False, decal="tulou_net",
         alpha=-1.0)


def _moon_bridge(b, h: Half) -> None:
    """The stone bridge at the foot of the gorge, one high arch: what the
    wedding crosses."""
    z0, z1 = MOON
    n = 12
    for i in range(n):
        x0, x1 = 48.0 * i / n, 48.0 * (i + 1) / n
        xm = (x0 + x1) / 2.0
        top = 36.0 - 8.0 * smooth(xm / 48.0)
        under = 3.0 + math.sqrt(max(0.0, 31.0 ** 2 - xm * xm)) * 0.88 if xm < 31.0 else 0.0
        hbox(h, x0, x1, under, top, z0, z1, (STONE_LIGHT, STONE)[i % 2], studs=True)
        for zz in (z0, z1 - 1.0):
            hbox(h, x0, x1, top, top + 2.6, zz, zz + 1.0, STONE)
            hbox(h, x0 + 0.5, x1 - 0.5, top + 2.6, top + 3.0, zz + 0.1, zz + 0.9, LIME, collide=False)
        if i % 3 == 0:
            for zz in (z0 + 0.5, z1 - 0.5):
                h.box(x0 + 0.8, top + 3.6, zz, 1.5, 2.0, 1.5, STONE_DARK)
                h.box(x0 + 0.8, top + 5.1, zz, 1.1, 1.0, 1.1, CRIMSON)
    # the rock its feet stand on, and vines down its face
    for zz, facing in ((z0, "z-"), (z1, "z+")):
        for x, w, hgt in ((36.0, 5.0, 10.0), (43.0, 4.0, 13.0), (14.0, 3.0, 4.0)):
            hpanel(h, x, (28.5 if x > 20.0 else 33.4) - hgt / 2.0, zz, w, hgt, facing, GRASS_DARK,
                   decal="tulou_leaves", d=0.16)


def _footbridge(b, h: Half) -> None:
    """The bamboo footbridge between the two villages: planks on poles,
    dipping a little in the middle, a drop on either hand."""
    z0, z1 = FOOTBRIDGE
    for x0, x1, top in ((0.0, 15.0, 20.4), (15.0, 31.0, 21.2), (31.0, 48.0, RIM + 0.08)):
        wrap(hbox(h, x0, x1, top - 0.6, top, z0, z1, PLANK, decal="tulou_matting"))
        for zz in (z0, z1 - 0.4):
            fence(h, x0, x1, zz, zz + 0.4, top)
    # the poles it is slung from: a great bow of bamboo each side
    for zz in (z0 - 0.5, z1 + 0.5):
        for x0, y0, x1, y1 in ((46.0, 21.0, 30.0, 32.0), (30.0, 32.0, 13.0, 38.0), (13.0, 38.0, 0.0, 39.4)):
            length = math.hypot(x1 - x0, y1 - y0) + 0.8
            ang = math.atan2(y1 - y0, x0 - x1)
            h.box((x0 + x1) / 2.0, (y0 + y1) / 2.0, zz, length, 0.8, 0.8, BAMBOO, collide=False,
                  r=[0.0, 0.0, ang])
        for x in (38.0, 30.0, 22.0, 13.0, 5.0):
            top = 39.4 - 0.0118 * x * x
            deck = 20.4 if x < 15.0 else (21.2 if x < 31.0 else RIM)
            h.box(x, (top + deck) / 2.0, zz + (0.36 if zz < z0 else -0.36), 0.24, top - deck + 0.3, 0.24,
                  BAMBOO_DARK, collide=False)
        h.box(46.0, 24.0, zz, 1.4, 12.0, 1.4, WOOD_DARK)
    for x in (4.0, 20.0, 36.0):
        up = (20.4 if x < 15.0 else 21.2 if x < 31.0 else RIM) + 14.0
        lantern(h, x, up + 0.4, (z0 + z1) / 2.0, 1.0)
        hbox(h, x - 0.12, x + 0.12, up - 0.1, up + 0.2, z0 - 0.5, z1 + 0.5, BAMBOO_DARK, collide=False)


# ==================================================================== rings
def yaw_out(a: float) -> float:
    """The turn that faces a box outward from the ring's middle at angle
    ``a`` (0 is uphill, pi the river side), as red's half sees it."""
    return math.atan2(-math.cos(a), math.sin(a))


def turned(h: Half, r, a, y, w, hgt, d, c, inward=False, pitch=0.0, **kw):
    """A box ``r`` out from the ring's middle at angle ``a``, ``w`` along the
    ring and ``d`` through it, its front facing out (or ``inward``).  Drawn
    only: a turned box does not collide."""
    kw.setdefault("collide", False)
    yaw = yaw_out(a) + (math.pi if inward else 0.0)
    return h.box(RX + r * math.cos(a), y, r * math.sin(a), w, hgt, d, c, r=[pitch, yaw, 0.0], **kw)


def arc(r0: float, r1: float, n: int) -> List[Tuple[float, float, float, float]]:
    """The band between two circles as axis-aligned rectangles about the
    middle that never overlap: strips along z where the ring runs steeply,
    strips along x round its ends, ``n`` of them to each eighth."""
    out = []
    c = r1 * math.sqrt(0.5)
    cut = [r1 * math.sin(math.pi / 4.0 * k / n) for k in range(n + 1)]
    for a, e in zip(cut, cut[1:]):
        m = (a + e) / 2.0
        far = math.sqrt(r1 * r1 - m * m)
        near = math.sqrt(max(0.0, r0 * r0 - m * m))
        for sx in (-1, 1):
            lo, hi = sorted((sx * near, sx * far))
            for sz in (-1, 1):
                za, zb = sorted((sz * a, sz * e))
                out.append((lo, hi, za, zb))          # the steep sides
                zlo, zhi = sorted((sz * max(near, c), sz * far))
                xa, xb = sorted((sx * a, sx * e))
                if zhi - zlo > 0.05:
                    out.append((xa, xb, zlo, zhi))    # round the ends
    # the pairs either side of an axis are one strip
    joined: Dict[Tuple, List[float]] = {}
    for x0, x1, z0, z1 in out:
        if abs(z0) < 1e-6 or abs(z1) < 1e-6:
            key = ("z", round(x0, 4), round(x1, 4))
        elif abs(x0) < 1e-6 or abs(x1) < 1e-6:
            key = ("x", round(z0, 4), round(z1, 4))
        else:
            key = (x0, x1, z0, z1)
        if key in joined:
            q = joined[key]
            q[0], q[1], q[2], q[3] = min(q[0], x0), max(q[1], x1), min(q[2], z0), max(q[3], z1)
        else:
            joined[key] = [x0, x1, z0, z1]
    return [tuple(v) for v in joined.values()]


def bearing(r) -> float:
    """The angle of a rectangle's middle round the ring, in degrees."""
    return math.degrees(math.atan2((r[2] + r[3]) / 2.0, (r[0] + r[1]) / 2.0))


def within(r, spans) -> bool:
    a = bearing(r)
    return any(lo < a < hi or lo < a + 360.0 < hi or lo < a - 360.0 < hi for lo, hi in spans)


def clear(h: Half, rects, y0, y1, holes: Sequence = ()) -> None:
    """Clear solids: what a body and a bullet meet where the ring is drawn.
    ``holes`` are rectangles of the half's own, left open."""
    for r in rects:
        area = (RX + r[0], RX + r[1], r[2], r[3])
        for x0, x1, z0, z1 in (carve(area, list(holes)) if holes else [area]):
            if x1 - x0 > 0.05 and z1 - z0 > 0.05:
                hbox(h, x0, x1, y0, y1, z0, z1, EARTH, alpha=0.0)


# the bays that open the ring's solid wall, in degrees round it from uphill
GATE_SPAN = (163.0, 197.0)
BAYS = ((73.0, 107.0), (-107.0, -73.0), (-17.0, 17.0))
KITCHENS = ((39.3, 62.0), (118.0, 140.7), (-62.0, -39.3), (-140.7, -118.0))
LEAPS = ((28.1, 39.4), (140.6, 151.9), (-39.4, -28.1), (-151.9, -140.6))   # gaps in the rails
SIDE_DOORS = ((73.1, 84.4), (-84.4, -73.1))
BACK_DOOR = (-5.7, 5.7)
HATCH = (237.0, 251.2, 38.4, 46.4)
HATCH_SEGS = (7, 8, 24, 25)


def seg(k: int) -> float:
    """The angle of the ``k``-th of the ring's segments."""
    return k * STEP + TWIST


def chord(r: float) -> float:
    return 2.0 * r * math.tan(STEP / 2.0) + 0.04


def _ring(b, h: Half) -> None:
    """One of the great round houses: its wall, its galleries, its roof."""
    y = COURT
    gate = (15, 16, 17)
    bays = (31, 0, 1, 7, 8, 9, 23, 24, 25)
    kitchens = (4, 5, 11, 12, 20, 21, 27, 28)
    mid = (R_OUT + R_WALL) / 2.0
    for k in range(SEGS):
        a = seg(k)
        if k not in gate:
            # the wall: a footing of river cobbles, then the earth
            turned(h, mid, a, y + 2.0, chord(R_OUT) + 0.3, 8.0, R_OUT - R_WALL + 0.5, COBBLE,
                   decal="tulou_cobble")
            door = FLOOR1 if k in (7, 25) else FLOOR2 if k == 0 else 0.0
            if door:
                for y0, y1 in ((y + 6.0, door), (door + 9.0, ROOF_EAVE)):
                    if y1 - y0 > 0.1:
                        turned(h, mid, a, (y0 + y1) / 2.0, chord(R_OUT), y1 - y0, R_OUT - R_WALL, EARTH,
                               decal="tulou_earth")
                # its frame: a stone lintel, a sill, timber jambs, a red paper over it
                turned(h, R_OUT + 0.1, a, door + 9.4, 9.6, 1.4, 0.8, STONE_LIGHT)
                turned(h, R_OUT + 0.55, a, door + 11.4, 4.4, 2.4, 0.2, CRIMSON, decal="tulou_fu")
                for side in (-1.0, 1.0):
                    turned(h, R_OUT + 0.05, a + side * 4.7 / R_OUT, door + 4.4, 0.8, 8.8, 0.9, WOOD_DARK)
            else:
                turned(h, mid, a, y + 19.0, chord(R_OUT), 26.0, R_OUT - R_WALL, EARTH, decal="tulou_earth")
                for s in (1, 2):
                    if (k + s) % 2 == 0:
                        turned(h, R_OUT + 0.06, a, y + s * STOREY + 5.0, 2.6, 3.2, 0.24, LIME,
                               decal="tulou_window")
        # the rooms' fronts, a storey at a time
        if k not in gate and k not in bays:
            for s in range(3):
                if s == 0 and k in kitchens:
                    continue
                turned(h, R_ROOM + 0.3, a, y + s * STOREY + 4.7, chord(R_ROOM + 0.3), 9.4, 0.5, LIME,
                       inward=True, decal="tulou_cell")
        # gallery floors, their painted edges, their rails
        for s in (1, 2):
            fy = y + s * STOREY
            wrap(turned(h, (R_RAIL + R_ROOM) / 2.0, a, fy - 0.4, chord(R_ROOM), 0.8, R_ROOM - R_RAIL,
                        PLANK, decal="planks"))
            turned(h, R_RAIL - 0.1, a, fy - 0.6, chord(R_RAIL), 1.3, 0.4, WOOD, inward=True,
                   decal="tulou_beam")
            if k not in (3, 13, 19, 29):
                wrap(turned(h, R_RAIL + 0.1, a, fy + 1.4, chord(R_RAIL), 2.6, 0.24, WOOD,
                            decal="tulou_rail", alpha=-1.0))
                turned(h, R_RAIL + 0.1, a, fy + 2.85, chord(R_RAIL) + 0.1, 0.35, 0.6, WOOD_DARK)
    drop = ROOF_WALK - ROOF_EAVE
    for k in range(SEGS):
        a = seg(k)
        # the roof: two slopes of tiles and the drying walk along the top
        for r0, r1, out in ((R_WALK1 if k not in HATCH_SEGS else 47.3, R_EAVE, 1.0),
                            (R_DRIP, R_WALK0, -1.0)):
            run = r1 - r0
            fall = drop * run / 10.0
            pitch = math.atan2(fall, run)
            long = math.hypot(fall, run)
            wide = chord(R_EAVE if out > 0 else R_WALK0) + 0.1
            low = ROOF_EAVE
            # laid with its front up, so the tiles are printed on the top
            ym = low + fall / 2.0 - 0.45 * math.cos(pitch)
            turned(h, (r0 + r1) / 2.0, a, ym, wide, long, 0.9, TILE, inward=out < 0,
                   pitch=-(math.pi / 2.0 - pitch), decal="tulou_tiles")
        if k not in HATCH_SEGS:
            wrap(turned(h, (R_WALK0 + R_WALK1) / 2.0, a, ROOF_WALK - 0.3, chord(R_WALK1), 0.8,
                        R_WALK1 - R_WALK0, PLANK, decal="planks"))
        turned(h, R_EAVE - 0.1, a, ROOF_EAVE - 0.5, chord(R_EAVE), 1.0, 0.5, TILE_DARK, decal="tulou_eave")
        turned(h, R_DRIP + 0.1, a, ROOF_EAVE - 0.5, chord(R_DRIP), 1.0, 0.5, TILE_DARK, inward=True,
               decal="tulou_eave")
        # rafters under the eaves, in and out
        turned(h, 33.2, a, ROOF_EAVE - 0.7, 0.6, 0.7, 10.4, WOOD_DARK)
        turned(h, 52.4, a, ROOF_EAVE - 0.9, 0.7, 0.8, 4.8, WOOD_DARK)
    # the posts along the galleries
    for k in range(SEGS):
        a = (k + 0.5) * STEP
        r = R_RAIL - 0.1
        low = 0.0 if k % 2 == 0 else STOREY
        h.box(RX + r * math.cos(a), y + (low + 31.8) / 2.0, r * math.sin(a), 1.1, 31.8 - low, 1.1, WOOD_DARK)
    _ring_solids(h)
    for s in (1, -1):
        _stair_bay(b, h, s)
        _hatch(b, h, s)
    _well_room(b, h)
    _gatehouse(b, h)
    _ring_life(b, h)


def _ring_solids(h: Half) -> None:
    """What of the ring you can stand on and walk into, laid along its arc."""
    holes = [(HATCH[0] - 0.02, HATCH[1] + 0.02, za - 0.02, zb + 0.02)
             for za, zb in ((HATCH[2], HATCH[3]), (-HATCH[3], -HATCH[2]))]
    top = ROOF_EAVE
    wall = [r for r in arc(R_WALL, R_OUT, 8) if not within(r, [GATE_SPAN])]
    plain = [r for r in wall if not within(r, SIDE_DOORS + (BACK_DOOR,))]
    clear(h, plain, COURT, top)
    side = [r for r in wall if within(r, SIDE_DOORS)]
    clear(h, side, COURT, FLOOR1 - 0.1)
    clear(h, side, FLOOR1 + 9.0, top)
    back = [r for r in wall if within(r, [BACK_DOOR])]
    clear(h, back, COURT, FLOOR2 - 0.1)
    clear(h, back, FLOOR2 + 9.0, top)
    front = [r for r in arc(R_ROOM, R_ROOM + 1.2, 8) if not within(r, (GATE_SPAN,) + BAYS)]
    clear(h, [r for r in front if not within(r, KITCHENS)], COURT, FLOOR1 - 0.8)
    clear(h, front, FLOOR1, top - 1.0)
    for s in (1, 2):
        fy = COURT + s * STOREY
        clear(h, arc(R_RAIL - 0.2, R_ROOM + 0.8, 6), fy - 0.8, fy,
              [(BAY[0], BAY[1], *sorted((s2 * (BAY[2] + 0.5), s2 * 47.0))) for s2 in (1, -1)])
        clear(h, [r for r in arc(R_RAIL - 0.35, R_RAIL + 0.55, 8) if not within(r, LEAPS)], fy, fy + 3.0)
    for i, (r0, r1, yt) in enumerate(((R_DRIP, 33.0, top + 1.0), (33.0, R_WALK0, top + 2.2),
                                      (R_WALK0, R_WALK1, ROOF_WALK), (R_WALK1, 50.0, top + 2.2),
                                      (50.0, R_EAVE, top + 1.0))):
        for j, r in enumerate(arc(r0, r1, 5)):
            clear(h, [r], top - 0.9 + 0.043 * i + 0.011 * (j % 3), yt, holes)


def treads(h: Half, x0, x1, y0, y1, z0, z1, c, steps, t=1.0, **kw) -> None:
    """An open stair along x: treads and nothing under them, so another can
    climb below it."""
    for i in range(steps):
        a, e = x0 + (x1 - x0) * i / steps, x0 + (x1 - x0) * (i + 1) / steps
        top = y0 + (y1 - y0) * (i + 1) / steps
        hbox(h, min(a, e), max(a, e), top - t, top, z0, z1, c, **kw)


def _stair_bay(b, h: Half, s: int) -> None:
    """A stair bay in the thickness of the ring: ground floor to first
    gallery to second to the roof, one flight over another.  ``s`` is the
    side it is on, north 1 or south -1."""
    x0, x1, z0, z1 = BAY
    zz = lambda a, c: sorted((s * a, s * c))       # noqa: E731
    inner = "z-" if s > 0 else "z+"
    for lo, hi in ((x0 - 0.6, x0), (x1, x1 + 0.6)):
        hbox(h, lo, hi, COURT, ROOF_EAVE - 0.9, *zz(36.6, z1), WOOD)
    # the landings, and strips that fill in to the gallery's curve
    for fy, foot in ((FLOOR1, 232.0), (FLOOR2, 230.0)):
        for lo, hi in ((x0, foot), (246.0, x1)):
            hbox(h, lo, hi, fy - 0.86, fy - 0.06, *zz(36.2, z1), PLANK, studs=True)
        hbox(h, foot, 246.0, fy - 0.86, fy - 0.06, *zz(37.0, z0), PLANK)
    # the flights
    hbox(h, 246.0, x1, COURT, FLOOR1 - 0.86, *zz(z0, z0 + 0.6), LIME)
    h.flight_x(232.0, 246.0, *zz(z0 + 0.6, z1), COURT, FLOOR1, WOOD_LIGHT, fill=COURT, rise=1.25)
    treads(h, 232.0, 246.0, FLOOR1, FLOOR2, *zz(z0 + 0.6, z1), WOOD_LIGHT, 8)
    treads(h, 230.0, 251.2, FLOOR2, ROOF_WALK, *zz(z0 + 0.6, z1), WOOD_LIGHT, 12)
    # the partition between the stairs and the gallery: a lattice window in it
    for y0, y1 in ((COURT, FLOOR1 - 0.86), (FLOOR1, FLOOR2 - 0.86), (FLOOR2, ROOF_EAVE - 0.9)):
        hbox(h, 232.0, 246.0, y0, y1, *zz(z0, z0 + 0.6), LIME)
        for xx in (235.5, 242.5):
            hpanel(h, xx, y0 + 4.7, s * z0, 7.0, 9.0, inner, LIME, decal="tulou_cell")
    for fy in (FLOOR1, FLOOR2, ROOF_EAVE - 0.9):
        lantern(h, 249.8, fy - 0.9, s * 42.4, 0.9)


def _hatch(b, h: Half, s: int) -> None:
    """Where a bay's stair comes out on the roof: a little tiled lantern
    house over it, open toward the walk."""
    x0, x1, z0, z1 = HATCH
    zz = lambda a, c: sorted((s * a, s * c))       # noqa: E731
    y = ROOF_WALK
    # the walk made up round the hole
    for lo, hi, a, c in ((234.6, x0 - 0.84, 37.5, 46.0), (x1, 254.8, 37.0, 46.03), (x0 - 0.84, x1, 37.24, z0 - 0.83)):
        hbox(h, lo, hi, y - 0.72, y + 0.05, *zz(a, c), PLANK, studs=True)
    for a, c in ((z0 - 0.8, z0), (z1, z1 + 0.8)):
        hbox(h, x0 - 0.8, x1, y - 2.6, y + 8.6, *zz(a, c), WOOD)
    hbox(h, x0 - 0.8, x0, y - 2.6, y + 8.6, *zz(z0, z1), WOOD)
    for a, facing in ((z0 - 0.8, "z-" if s > 0 else "z+"), (z1 + 0.8, "z+" if s > 0 else "z-")):
        for xx in (240.4, 247.4):
            hpanel(h, xx, y + 4.6, s * a, 6.4, 7.4, facing, LIME, decal="tulou_cell")
    gabled(b, h.r(x0 - 0.8, x1, *zz(z0 - 0.8, z1 + 0.8)), y + 8.6, 4.0, along="x", over=2.2, solid=2,
           ends=LIME)
    lantern(h, x1 + 0.8, y + 8.2, s * 42.4, 1.0)
    hbox(h, x1 - 0.6, x1 + 1.3, y + 8.1, y + 8.5, *zz(42.2, 42.6), WOOD_DARK, collide=False)


def _well_room(b, h: Half) -> None:
    """Behind the hall: the well-room (the smugglers' stair comes up in it),
    the granary over it, and over that the back door onto the hill."""
    x0, x1, hw = EBAY
    top = ROOF_EAVE - 0.9
    sx0, sx1, sz0, sz1 = SHAFT
    # fronts: a door at the south end below, one in the middle above
    holed_wall(b, "z", h.x(x0 + 0.3), 0.6, -hw, hw, COURT, FLOOR1 - 0.86, LIME,
               holes=[(-13.0, -6.2, COURT - 1.0, COURT + 8.4)])
    for fy in (FLOOR1, FLOOR2):
        holed_wall(b, "z", h.x(x0 + 0.3), 0.6, -hw, hw, fy, min(top, fy + STOREY - 0.86), LIME,
                   holes=[(-4.4, 4.4, fy - 1.0, fy + 8.4)])
        for z in (-8.9, 8.9):
            hpanel(h, x0, fy + 4.7, z, 8.6, 9.0, "in", LIME, decal="tulou_cell")
        hbox(h, 275.6, x1, fy - 0.86, fy - 0.06, -hw, hw, PLANK, studs=True)
    for z in (-1.6, 6.4):
        hpanel(h, x0, COURT + 4.6, z, 7.6, 8.8, "in", LIME, decal="tulou_cell")
    for z0, z1 in ((-hw - 0.6, -hw), (hw, hw + 0.6)):
        hbox(h, 275.0, x1, COURT, top, z0, z1, WOOD)
    # the smugglers' stair
    h.flight_z(sz1, sz0, sx0, sx1, WELL_RUN[4], COURT, STONE_DARK, fill=WELL_RUN[4] - 1.0, rise=1.25)
    for lo, hi in ((sx0 - 1.0, sx0), (sx1, sx1 + 1.0)):
        hbox(h, lo, hi, WELL_RUN[4] - 1.0, COURT, sz0, 13.98, ROCK_IN[0])
    # a parapet round it, a windlass over it that has never drawn a drop
    hbox(h, sx0 - 1.0, sx0 - 0.4, COURT, COURT + 2.8, sz0, hw, STONE)
    for z in (-3.0, 9.0):
        h.box(sx0 - 0.7, COURT + 4.4, z, 0.5, 8.8, 0.5, WOOD_DARK)
    h.box((sx0 + sx1) / 2.0, COURT + 8.5, 3.0, 0.7, 0.7, 13.0, WOOD, collide=False)
    for z in (-3.0, 9.0):
        hbox(h, sx0 - 0.9, sx1, COURT + 8.2, COURT + 8.8, z - 0.3, z + 0.3, WOOD_DARK, collide=False)
    h.cyl((sx0 + sx1) / 2.0, COURT + 8.5, 3.0, 1.8, 3.6, 1.8, "#d8c090", collide=False,
          r=[math.pi / 2.0, 0.0, 0.0])
    lantern(h, 283.2, FLOOR1 - 0.86, -9.6, 1.0)
    hpanel(h, sx0 - 1.0, COURT + 1.5, 6.0, 5.0, 2.0, "in", STONE_LIGHT,
           decal=say("NO WATER THIS WAY", STONE_LIGHT, "#5a3a20", 2.5))
    # the granary: heaps of this year's corn, a measure, a cat's favourite place
    for z, kind in ((-10.4, "corn"), (10.4, "bean"), (7.2, "corn")):
        basket(h, 284.0, FLOOR1 - 0.06, z, 3.6, kind)
    lantern(h, 283.0, FLOOR2 - 0.86, 0.0, 1.0)
    # the back door's hall
    for z in (-8.0, 8.0):
        basket(h, 284.2, FLOOR2 - 0.06, z, 3.4, "persimmon" if z < 0 else "mum")
    lantern(h, 283.0, top, 0.0, 1.2)


def _gatehouse(b, h: Half) -> None:
    """The one great gate: a passage through six feet of earth, two rooms
    over it that look down the Thousand Steps."""
    x0, x1, hw = GATE
    top = ROOF_EAVE - 0.9
    inside = FLOOR1 - 0.86
    for s in (-1, 1):
        lo, hi = sorted((s * 6.0, s * hw))
        hbox(h, x0 + 0.4, x1, COURT, inside, lo, hi, EARTH_MID)
        hbox(h, x0 - 0.2, x0 + 0.4, COURT, COURT + 6.0, *sorted((s * 7.4, s * (hw + 0.2))), COBBLE)
        hpanel(h, x0 - 0.2, COURT + 3.0, s * (hw + 7.6) / 2.0, hw - 7.4, 6.0, "in", COBBLE,
               decal="tulou_cobble")
        # the stone door-frame, and red couplets down its sides
        hbox(h, x0 - 0.6, x0 + 0.4, COURT, inside + 0.6, *sorted((s * 6.0, s * 7.4)), STONE_LIGHT)
        hpanel(h, x0 - 0.6, COURT + 5.0, s * 6.7, 1.2, 8.0, "in", CRIMSON, decal="tulou_couplet")
        # walls over it
        hbox(h, x0 + 3.0, x1, FLOOR1 - 0.06, top, *sorted((s * (hw - 2.0), s * hw)), EARTH_MID)
        # benches in the passage, worn hollow by four hundred years of sitting
        hbox(h, 193.0, 200.4, COURT, COURT + 1.5, *sorted((s * 4.7, s * 6.0)), WOOD, studs=True)
        hpanel(h, 196.4, COURT + 5.6, s * 6.0, 6.0, 4.4, "z-" if s > 0 else "z+", LIME,
               decal="tulou_score" if s > 0 else "tulou_door_god")
    hbox(h, x0 - 0.6, x0 + 0.4, inside - 0.8, inside + 0.6, -6.0, 6.0, STONE_LIGHT)
    windows = [(z - 1.9, z + 1.9) for z in (-8.4, 0.0, 8.4)]
    holed_wall(b, "z", h.x(x0 + 1.7), 2.6, -hw, hw, inside, ROOF_EAVE - 0.9, EARTH,
               holes=[(lo, hi, FLOOR1 + 2.4, FLOOR1 + 6.6) for lo, hi in windows])
    for z in (-10.8, -3.6, 3.6, 10.8):
        hpanel(h, x0 + 0.4, 69.9, z, 7.2, 10.4, "in", EARTH, decal="tulou_earth")
    for lo, hi in windows:
        z = (lo + hi) / 2.0
        hbox(h, x0 + 0.24, x0 + 0.4, FLOOR1 + 6.6, FLOOR1 + 7.2, lo - 0.6, hi + 0.6, WOOD_DARK, collide=False)
        hbox(h, x0 + 0.24, x0 + 0.4, FLOOR1 + 1.8, FLOOR1 + 2.4, lo - 0.6, hi + 0.6, WOOD_DARK, collide=False)
        for zz in (lo - 0.3, hi + 0.3):
            hbox(h, x0 + 0.24, x0 + 0.4, FLOOR1 + 2.4, FLOOR1 + 6.6, zz - 0.3, zz + 0.3, WOOD_DARK,
                 collide=False)
        hpanel(h, x0 + 0.4, FLOOR2 + 5.6, z, 3.0, 3.6, "in", LIME, decal="tulou_window", d=0.3)
    # floors: out to where the gallery's curve begins
    for fy in (FLOOR1, FLOOR2):
        hbox(h, x0 + 3.0, 204.2, fy - 0.86, fy - 0.06, -hw + 0.02, hw - 0.02, PLANK, studs=True)
    # the drum in the lower room, the watchman's bed in the upper
    h.box(195.4, FLOOR1 + 1.2, 9.6, 3.4, 2.4, 0.7, WOOD_DARK)
    h.cyl(195.4, FLOOR1 + 4.2, 9.6, 4.6, 3.2, 4.6, CRIMSON, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    h.cyl(195.4, FLOOR1 + 4.2, 7.9, 4.2, 0.2, 4.2, "#f2e2c0", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    hbox(h, 193.2, 199.6, FLOOR2 - 0.06, FLOOR2 + 1.4, -12.2, -8.6, WOOD, studs=True)
    hbox(h, 193.6, 199.2, FLOOR2 + 1.4, FLOOR2 + 1.8, -11.9, -8.9, h.dark, collide=False)
    lantern(h, 198.0, FLOOR2 - 0.86, 0.0, 1.1)
    lantern(h, 198.0, top, 0.0, 1.1)
    # the name over the gate
    kit.board_letters(b, h.x(x0 - 0.6), inside + 2.2, 0.0, SIDE[h.team]["name"], 1.7, CRIMSON, "#ffe08a",
                      facing=h.inward, solid=False, depth=0.16)
    hbox(h, x0 - 0.56, x0 + 0.4, inside + 1.0, inside + 3.4, -9.8, 9.8, WOOD_DARK)
    for z in (-11.6, 11.6):
        lantern(h, x0 - 1.4, inside + 3.0, z, 1.5)
        hbox(h, x0 - 1.7, x0 + 0.4, inside + 2.8, inside + 3.2, z - 0.2, z + 0.2, WOOD_DARK, collide=False)


def _ring_life(b, h: Half) -> None:
    """What a village hangs, spreads and stacks about its ring: the harvest
    on the roof, bunches under the eaves, kitchens, wells, lamps."""
    side = SIDE[h.team]
    kinds = side["trays"]
    rng = random.Random(0x7E4)
    out_pitch = math.atan2(3.0, 10.0)
    # trays along the outer slope, two rows of them, and on the inner one
    for row, (r, n, size) in enumerate(((52.2, 34, 6.6), (47.6, 26, 5.6), (33.0, 22, 5.4))):
        for i in range(n):
            a = (i + 0.5 * (row % 2)) * 2.0 * math.pi / n + 0.05
            deg = math.degrees(a) % 360.0
            if row == 1 and any(abs((deg - m + 180.0) % 360.0 - 180.0) < 16.0 for m in (82.0, 278.0)):
                continue        # the stair-heads stand here
            if row != 2 and any(abs((deg - m + 180.0) % 360.0 - 180.0) < 9.0 for m in (47.0, 313.0)):
                continue        # and here the gangways land
            kind = kinds[(i + row * 3 + rng.randrange(2)) % 8]
            if h.team == "red" and row == 0 and i == 17:
                kind = "smiley"
            fall = (r - 45.0) * 0.3 if r > 45.0 else (38.0 - r) * 0.3
            pitch = out_pitch if r > 45.0 else -out_pitch
            tray(h, RX + r * math.cos(a), ROOF_WALK - fall + 0.16, r * math.sin(a),
                 size + rng.uniform(-0.6, 0.5), kind, tilt=(pitch, yaw_out(a)))
    # bunches hung along the edge of each gallery
    hung = ("chili", "corn", "chili", "persimmon") if h.team == "red" else ("corn", "indigo", "garlic", "indigo")
    for s, off in ((1, 0.0), (2, 0.5)):
        for k in range(SEGS):
            if (k + s) % 2:
                continue
            a = (k + off) * STEP + 0.09
            r = R_RAIL - 0.9
            bunch(h, RX + r * math.cos(a), COURT + s * STOREY + 9.0 if s == 2 else FLOOR1 + 9.0,
                  r * math.sin(a), hung[(k // 2 + s) % 4], 0.9)
    # long cloths from the eaves down to the first gallery's rail
    for k in (2, 6, 10, 14, 18, 22, 26, 30):
        a = seg(k) + STEP / 2.0
        wrap(turned(h, R_DRIP + 0.8, a, 66.0, 4.4, 19.0, 0.16, side["cloth"] if k % 4 else side["cloth2"],
                    decal="tulou_batik"))
    # lanterns all round, under the eaves and in the arcade
    for k in range(0, SEGS, 2):
        a = seg(k)
        for r, y, s in ((29.4, ROOF_EAVE - 0.9, 1.1), (34.6, FLOOR1 - 0.8, 0.8)):
            if y < 60.0 and k in (0, 8, 16, 24):
                continue
            lantern(h, RX + r * math.cos(a), y, r * math.sin(a), s)
    # the kitchens: open to the arcade, a stove, a shelf, somebody's supper
    for n, (lo, hi) in enumerate(KITCHENS):
        for deg in (lo, hi):
            a = math.radians(deg)
            turned(h, 43.0, a, COURT + 4.6, 0.6, 9.2, 7.0, LIME)
            for r in (40.4, 42.2, 44.0, 45.8):
                h.box(RX + r * math.cos(a), COURT + 4.6, r * math.sin(a), 1.4, 9.2, 1.4, LIME, alpha=0.0)
        a = math.radians((lo + hi) / 2.0)
        turned(h, 43.0, a, FLOOR1 - 0.5, 17.4, 0.6, 7.8, WOOD_DARK)
        turned(h, 45.4, a - 0.06, COURT + 1.6, 8.0, 3.2, 2.4, "#c8b8a0", decal="bricks")
        turned(h, 45.4, a - 0.06, COURT + 3.3, 8.4, 0.3, 2.8, STONE_DARK)
        for off in (-0.13, 0.01):
            aa = a + off
            h.cyl(RX + 45.2 * math.cos(aa), COURT + 3.62, 45.2 * math.sin(aa), 3.0, 0.4, 3.0, "#2e2e34",
                  r=[0.0, a, 0.0], collide=False)
        turned(h, 45.9, a + 0.02, COURT + 6.6, 12.0, 0.3, 1.4, WOOD_LIGHT)
        for j in range(5):
            aa = a - 0.1 + j * 0.055
            turned(h, 45.9, aa, COURT + 7.2, 0.8, 0.9, 0.8, (JAR, "#4a7ac8", LIME, CRIMSON, JAR)[j])
        clear(h, [(44.6 * math.cos(a) - 2.4, 44.6 * math.cos(a) + 2.4, 44.6 * math.sin(a) - 2.4,
                   44.6 * math.sin(a) + 2.4)], COURT, COURT + 3.4)
        lantern(h, RX + 40.6 * math.cos(a), FLOOR1 - 0.8, 40.6 * math.sin(a), 0.8, LAMP)
        b.rig("tulou_steam", h.x(RX + 45.0 * math.cos(a)), COURT + 4.4, 45.0 * math.sin(a), n=4, s=1.0,
              seed=n + h.sx)


# ============================================================ hall and court
def _hall(b, h: Half) -> None:
    """The ancestral hall in the middle of the court, open on three sides,
    the flag standing in front of the ancestors."""
    y = COURT + 1.0
    x0, x1, hw = RX - 12.0, RX + 12.0, 13.4
    hbox(h, x0, x1, COURT, y, -hw, hw, STONE_LIGHT, studs=True)
    top = kit.pedestal(b, h.x(RX), 0.0, y, h.colour, h.neon, base=STONE, wide=15.0, top_w=9.6)
    b.flag(h.team, h.x(RX), top, 0.0)
    eave = y + 12.4
    for x in (x0 + 1.4, x1 - 1.4):
        for z in (-12.0, -4.9, 4.9, 12.0):
            h.box(x, y + 0.5, z, 2.2, 1.0, 2.2, STONE_DARK)
            h.box(x, (y + 1.0 + eave) / 2.0, z, 1.4, eave - y - 1.0, 1.4, CRIMSON)
            h.box(x, eave - 1.2, z, 2.6, 0.8, 2.6, GILT, collide=False)
    # the beams, painted, and a boarded ceiling
    for x in (x0 + 1.4, x1 - 1.4):
        hbox(h, x - 0.5, x + 0.5, eave - 1.0, eave, -hw + 0.4, hw - 0.4, WOOD)
        for facing, dx in (("in", -0.5), ("out", 0.5)):
            for z in (-8.6, 0.0, 8.6):
                hpanel(h, x + dx, eave - 0.5, z, 7.4, 1.0, facing, WOOD, decal="tulou_beam")
    hbox(h, x0 + 0.6, x1 - 0.6, eave, eave + 0.6, -hw + 0.4, hw - 0.4, WOOD_LIGHT, studs=True)
    gabled(b, h.r(x0, x1, -hw, hw), eave + 0.6, 7.6, along="z", over=3.6, solid=4, ends=LIME)
    # the altar wall behind the flag: the ancestors, two ways round it
    hbox(h, x1 - 1.9, x1 - 0.9, y, eave - 1.0, -4.2, 4.2, WOOD_DARK)
    hpanel(h, x1 - 1.9, y + 5.8, 0.0, 8.0, 10.0, "in", CRIMSON, decal="tulou_altar", d=0.16)
    hpanel(h, x1 - 0.9, y + 5.8, 0.0, 8.0, 10.0, "out", LIME, decal="tulou_xi", d=0.16)
    # low lattice rails down the two sides, a way in between
    for s in (-1, 1):
        for lo, hi in ((x0 + 2.6, RX - 3.4), (RX + 3.4, x1 - 2.6)):
            hbox(h, lo, hi, y, y + 2.8, *sorted((s * 11.7, s * 12.3)), WOOD)
            for facing, zz in (("z+", 12.3), ("z-", 11.7)) if s > 0 else (("z-", -12.3), ("z+", -11.7)):
                hpanel(h, (lo + hi) / 2.0, y + 1.4, zz, hi - lo, 2.8, facing, WOOD, decal="tulou_beam")
        # candles either hand of the altar, and the team's colours hung over
        h.box(x1 - 3.0, y + 1.3, s * 6.6, 1.6, 2.6, 1.6, WOOD_DARK)
        h.cyl(x1 - 3.0, y + 3.7, s * 6.6, 0.8, 2.2, 0.8, CRIMSON)
        h.sphere(x1 - 3.0, y + 5.2, s * 6.6, 0.5, 0.9, 0.5, "#ffe890", material="neon", collide=False)
        hpanel(h, x0 + 0.8, eave - 3.6, s * 8.45, 4.4, 5.2, "in", h.colour, decal="banner_%s" % h.team)
        lantern(h, RX - 6.0, eave, s * 8.4, 1.4)
        lantern(h, RX + 5.0, eave, s * 8.4, 1.1)


def _court(b, h: Half) -> None:
    """The court round the hall: rings of paving, two wells, the harvest
    spread on mats, tables pushed together for tonight's supper."""
    for r, top, c in ((29.0, 0.05, STONE_DARK), (27.6, 0.1, STONE_LIGHT), (22.0, 0.15, STONE_DARK),
                      (21.0, 0.2, STONE)):
        h.cyl(RX, COURT + top - 0.1, 0.0, r * 2.0, 0.2, r * 2.0, c, collide=False)
    for s in (-1, 1):
        # a well each side: the two eyes of the house
        z = s * 21.0
        h.cyl(RX + 1.0, COURT + 1.3, z, 5.4, 2.6, 5.4, STONE_LIGHT, studs=True)
        h.cyl(RX + 1.0, COURT + 2.62, z, 3.8, 0.1, 3.8, "#1c5a6a", collide=False)
        for dx in (-2.8, 2.8):
            h.box(RX + 1.0 + dx, COURT + 4.0, z, 0.5, 8.0, 0.5, WOOD_DARK)
        h.box(RX + 1.0, COURT + 8.0, z, 7.0, 0.5, 0.5, WOOD_DARK, collide=False)
        gabled(b, h.r(RX - 2.4, RX + 4.4, z - 1.6, z + 1.6), COURT + 8.2, 1.8, along="x", over=1.4, solid=1,
               tails=False)
        # mats of grain before the hall, raked in rings, a heap at the end
        colour = CORN if s > 0 else (STRAW if h.team == "red" else RICEFLOUR)
        wrap(hbox(h, 214.6, 223.4, COURT + 0.2, COURT + 0.44, s * 6.2, s * 14.4, colour, collide=False,
                  decal="tulou_grain"))
        h.box(219.0, COURT + 0.24, s * 6.0, 9.2, 0.4, 0.4, BAMBOO_DARK, collide=False)
        h.box(219.0, COURT + 0.24, s * 14.6, 9.2, 0.4, 0.4, BAMBOO_DARK, collide=False)
        # supper tables, benches, bowls
        for k, (x, zz) in enumerate(((226.0, 18.6), (254.6, 13.6), (257.4, 19.4))):
            table(h, x, COURT, s * zz, 4.4, 4.4, WOOD_LIGHT)
            h.cyl(x, COURT + 2.9, s * zz, 1.8, 0.4, 1.8, (CHILI, CORN, BEAN)[k], collide=False)
            for dx, dz in ((3.2, 0.0), (-3.2, 0.0), (0.0, 3.2)):
                stool(h, x + dx, COURT, s * (zz + dz))
        # jars along the arcade
        for k in range(3):
            jar(h, 262.0 + k * 0.6, COURT, s * (6.0 + k * 3.2), 0.9)
        basket(h, 230.0, COURT, s * 25.6, 3.4, "chili")
        basket(h, 233.6, COURT, s * 26.4, 3.0, "corn")
    # sieves and trays leaning against the hall's plinth
    for z, kind in ((-9.6, "corn"), (9.6, "chili")):
        tray(h, 227.4, COURT + 1.9, z, 4.0, SIDE[h.team]["trays"][0 if kind == "corn" else 2],
             tilt=(-1.15, math.pi / 2.0))


def _yard(b, h: Half) -> None:
    """Before the gate: the half-moon pond every round house keeps, the
    scholars' flagpoles, the big tree the grandparents sit under."""
    px, pz, pr = POND
    y = COURT
    n = 10
    for i in range(n):
        za, zb = -pr + 2.0 * pr * i / n, -pr + 2.0 * pr * (i + 1) / n
        zm = (za + zb) / 2.0
        reach = math.sqrt(pr * pr - zm * zm)
        hbox(h, px - reach, px, y, y + 0.06, za, zb, "#2a7a72", collide=False)
        hbox(h, px - reach, px, y + 0.16, y + 0.36, za, zb, "#5ccfd6", collide=False, material="glass",
             alpha=0.72)
        hbox(h, px - reach - 1.6, px - reach, y, y + 1.0, za, zb, STONE_LIGHT, studs=True)
    for z in (-pr, pr):
        hbox(h, px - math.sqrt(pr * pr - (pr * 0.9) ** 2) - 1.6, px + 1.4, y, y + 1.0, *sorted((z, z * 1.09)),
             STONE_LIGHT, studs=True)
    hbox(h, px, px + 1.4, y, y + 1.0, -pr, pr, STONE_LIGHT, studs=True)
    for k in range(4):
        hbox(h, px - 13.4 + k * 3.4, px - 11.0 + k * 3.4, y, y + 0.9, -2.0, 2.0, STONE, studs=True)
    for x, z in ((171.0, 7.6), (174.8, 10.0), (176.6, 6.2), (173.0, -7.4), (177.0, -9.8), (170.4, -4.8),
                 (177.6, -5.4)):
        h.cyl(x, y + 0.39, z, 2.4, 0.1, 2.4, "#4cae4a", collide=False)
    for x, z in ((174.8, 10.2), (173.2, -7.2), (177.6, 6.4)):
        h.cone(x, y + 1.0, z, 1.5, 1.2, 1.5, "#ff9ac0", collide=False, r=[math.pi, 0.0, 0.0])
        h.box(x, y + 1.0, z, 0.5, 1.3, 0.5, MUM, collide=False)
    b.rig("tulou_koi", h.x(px - 6.0), y + 0.2, 0.0, seed=h.sx, r=10.0)
    for s in (-1, 1):
        # stone flagpoles: one for every child of the house who passed the exam
        for x, z, hgt in ((186.6, 20.5, 25.0), (186.6, 31.5, 21.0)):
            zz = s * z
            h.box(x, y + 1.2, zz, 4.0, 2.4, 2.4, STONE, studs=True)
            h.box(x, y + hgt / 2.0, zz, 1.2, hgt, 1.2, STONE_DARK)
            for f, w in ((0.55, 3.4), (0.78, 2.8)):
                h.box(x, y + hgt * f, zz, w, 0.8, w, STONE_LIGHT, collide=False)
                h.box(x, y + hgt * f + 0.7, zz, w * 0.8, 0.6, w * 0.8, STONE_DARK, collide=False)
            finial(b, h.x(x), y + hgt - 0.3, zz, 0.5)
            hpanel(h, x - 0.6, y + hgt * 0.68 - 4.2, zz, 2.6, 7.0, "in", h.colour, decal="banner_%s" % h.team)
        # the yard's edge, over the terraces
        hbox(h, 160.57, 162.03, y - 2.0, y + 2.4, *sorted((s * 14.6, s * 37.0)), STONE)
        hbox(h, 160.3, 162.3, y + 2.4, y + 2.9, *sorted((s * 14.4, s * 37.2)), STONE_LIGHT, collide=False)
        for z in (15.4, 22.6, 29.8, 36.4):
            h.box(161.3, y + 3.7, s * z, 1.6, 2.6, 1.6, STONE_DARK)
            h.sphere(161.3, y + 5.4, s * z, 1.4, 1.4, 1.4, LAMP, material="neon", collide=False)
    # the north side: the old longan, a ring of seats, the card table
    broad_tree(h, 172.0, y, 28.0, 0.95)
    for k in range(7):
        a = 0.4 + k * 0.86
        h.box(172.0 + math.cos(a) * 4.4, y + 0.8, 28.0 + math.sin(a) * 4.4, 2.4, 1.6, 2.4, STONE_LIGHT)
    table(h, 180.6, y, 27.4, 4.0, 4.0, STONE_LIGHT)
    for dx, dz in ((3.4, 0.0), (-3.4, 0.0), (0.0, -3.4), (0.0, 3.4)):
        stool(h, 180.6 + dx, y, 27.4 + dz)
    b.rig("tulou_cards", h.x(180.6), y, 27.4, seed=h.sx)
    hbox(h, 183.4, 185.0, y, y + 1.6, 6.6, 17.4, WOOD, studs=True)
    b.rig("tulou_elders", h.x(184.2), y + 1.6, 12.0, yaw=h.yaw_in, n=5, team=h.team, seed=h.sx,
          along=2.1)
    # the south side: carts, a stack of trays, jars waiting for lids
    _handcart(h, 172.0, y, -25.0, "corn" if h.team == "red" else "plum")
    _handcart(h, 179.0, y, -31.4, "persimmon" if h.team == "red" else "mum")
    for k in range(3):
        jar(h, 166.0 + k * 3.0, y, -34.0, 1.0)
    jar(h, 167.6, y, -31.0, 1.0)
    for k in range(6):
        wrap(h.cyl(183.0, y + 0.25 + k * 0.42, -14.0 + (k % 2) * 0.2, 5.0, 0.4, 5.0, PLANK, collide=k == 5,
                   decal="tulou_weave"))
    h.cyl(183.0, y + 1.2, -14.0, 5.2, 2.4, 5.2, PLANK, alpha=0.0)


def _handcart(h: Half, x, y, z, kind) -> None:
    """A two-wheeled cart, heaped, its shafts down."""
    colour, _decal = TRAYS[kind]
    h.box(x, y + 2.3, z, 7.0, 1.6, 4.0, WOOD, studs=True)
    wrap(h.box(x, y + 3.6, z, 6.4, 1.2, 3.4, colour, decal="tulou_heap"))
    wrap(h.box(x + 0.4, y + 4.6, z, 4.0, 0.9, 2.2, colour, decal="tulou_heap"))
    h.box(x - 1.0, y + 0.8, z, 1.0, 1.6, 3.4, WOOD_DARK)
    for dz in (-2.3, 2.3):
        h.cyl(x + 0.6, y + 1.8, z + dz, 3.6, 0.4, 3.6, WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        h.cyl(x + 0.6, y + 1.8, z + dz * 1.1, 1.0, 0.4, 1.0, GILT, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        h.box(x - 5.0, y + 1.4, z + dz * 0.6, 4.4, 0.3, 0.3, WOOD_DARK, collide=False, r=[0.0, 0.0, 0.28])


# ================================================================== the steps
def _steps(b, h: Half) -> None:
    """The Thousand Steps (there are seventeen; nobody has the heart): two
    flights either side of a bank of chrysanthemums, a memorial arch between."""
    for x0, x1, ya, yb in STEPS:
        n = int(math.ceil((yb - ya) / 1.3))
        for s in (-1, 1):
            h.flight_x(x0, x1, s * 1.8, s * STEPS_Z, ya, yb, STONE_LIGHT, fill=14.0, rise=1.3, studs=True)
        for i in range(n):
            a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            top = ya + (yb - ya) * (i + 1) / n
            hbox(h, a, c, 14.0, top + 1.3, -1.8, 1.8, STONE)
            wrap(hbox(h, a + 0.05, c - 0.05, top + 1.3, top + 1.72, -1.6, 1.6, MUM if i % 2 else "#ff9a2a",
                      collide=False, decal="tulou_flowers"))
            for s in (-1, 1):
                hbox(h, a, c, 14.0, top + 1.6, *sorted((s * STEPS_Z, s * (STEPS_Z + 1.2))), STONE)
                if i % 3 == 1:
                    basket(h, (a + c) / 2.0, top + 1.6, s * (STEPS_Z + 0.6), 1.5,
                           SIDE[h.team]["trays"][i % 8])
    # the memorial arch on the landing
    x, y = 130.0, 36.0
    for z, hgt in ((-12.6, 11.0), (-5.2, 14.0), (5.2, 14.0), (12.6, 11.0)):
        h.box(x, y + 1.0, z, 3.4, 2.0, 2.6, STONE)
        h.box(x, y + 2.0 + (hgt - 2.0) / 2.0, z, 1.6, hgt - 2.0, 1.6, STONE_LIGHT)
    for z0, z1, y0 in ((-12.6, -5.2, 8.8), (5.2, 12.6, 8.8), (-5.2, 5.2, 11.6)):
        hbox(h, x - 0.6, x + 0.6, y + y0, y + y0 + 1.2, z0 + 0.8, z1 - 0.8, STONE)
        hbox(h, x - 0.4, x + 0.4, y + y0 + 1.2, y + y0 + 2.4, z0 + 0.8, z1 - 0.8, CRIMSON)
    for facing in ("in", "out"):
        dx = -0.4 if facing == "in" else 0.4
        for z in (-8.9, 8.9):
            hpanel(h, x + dx, y + 10.6, z, 5.6, 1.1, facing, CRIMSON, decal="tulou_beam")
        hpanel(h, x + dx * 1.5, y + 13.6, 0.0, 8.0, 2.4, facing, CRIMSON,
               decal=say("HARVEST DAY", CRIMSON, "#ffe08a", 3.4), d=0.3)
    for z, hz, yy in ((-9.0, 4.8, 11.4), (9.0, 4.8, 11.4), (0.0, 6.4, 15.0)):
        hipped(b, h.x(x), z, 2.8, hz, y + yy, 1.8, 2.2, flick=0.7, lamps=False)
        h.box(x, y + yy + 2.2, z, 1.4, 0.8, (hz - 2.2) * 2.0 + 0.6, LIME)
    for z in (-9.0, 9.0):
        lantern(h, x, y + 8.8, z, 1.2)
    lantern(h, x, y + 11.6, 0.0, 1.8)
    # the landing's edges
    for s in (-1, 1):
        for lo, hi in ((122.0, 125.4), (136.6, 138.0)):
            hbox(h, lo, hi, 34.0, 36.0 + 2.0, *sorted((s * STEPS_Z, s * (STEPS_Z + 1.2))), STONE)


# ==================================================== the wind-and-rain bridge
POSTS = (3.8, 11.5, 19.2, 26.9, 34.6, 42.3)        # along the deck
STAIR_UP = (24.6, 45.4, 7.4, 12.8)                 # deck to tea house


def _bridge(b, h: Half) -> None:
    """The covered bridge, three decks of it: the market between the two
    towers, the tea house over that, the mill down among the piers."""
    _piers(b, h)
    _mill(b, h)
    _market(b, h)
    _teahouse_loft(b, h)
    _tower(b, h)


def _piers(b, h: Half) -> None:
    """What it stands on: cut stone, and timber laid out over timber."""
    # the abutment in the gorge wall, and the landing half way down it
    hbox(h, 40.0, 46.0, 0.0, DECK - 1.6, -16.0, 16.0, STONE_DARK, studs=True)
    hbox(h, 46.0, 48.0, 0.0, DECK, -16.0, 16.0, STONE_DARK, studs=True)
    hbox(h, 40.0, 48.0, 0.0, RIM, 16.0, 17.0, ROCK[1], studs=True)
    hbox(h, 40.0, 48.0, 0.0, RIM, 23.0, 24.0, ROCK[0], studs=True)
    hbox(h, 34.0, 40.0, 0.0, MILL, -16.0, 23.0, STONE, studs=True)
    h.flight_x(40.0, 61.0, 17.0, 23.0, MILL, RIM, STONE, fill=0.0, rise=1.3, studs=True)
    h.flight_x(34.0, 18.6, 17.0, 23.0, MILL, 3.1, STONE, fill=0.0, rise=1.2, studs=True)
    # piers under the mill: the middle one goes on up to the deck
    hbox(h, 29.0, 34.0, 0.0, MILL - 1.0, -12.0, 12.0, STONE_DARK, studs=True)
    hbox(h, 16.4, 19.4, 0.0, MILL - 1.0, -10.0, 10.0, STONE_DARK, studs=True)
    hbox(h, 0.0, 3.4, 0.0, MILL - 1.0, -9.0, 9.0, STONE_DARK, studs=True)
    hbox(h, 0.0, 2.6, MILL, DECK - 1.6, -5.0, 5.0, STONE)
    for s in (-1, 1):
        h.box(0.0, 5.0, s * 9.0, 4.8, 10.0, 4.8, STONE_DARK, r=[0.0, math.pi / 4.0, 0.0], collide=False)
        h.box(17.9, 5.0, s * 10.0, 2.1, 10.0, 2.1, STONE_DARK, r=[0.0, math.pi / 4.0, 0.0], collide=False)
        # the timbers reaching out from pier and bank, each past the last
        for k, (reach, reach2) in enumerate(((16.0, 13.0), (12.0, 9.5), (8.0, 6.0))):
            y1 = DECK - 1.66 - k * 1.1
            zz = sorted((s * 13.9, s * 15.2))
            hbox(h, 46.0 - reach, 46.0, y1 - 1.0, y1, *zz, (WOOD, WOOD_DARK)[k % 2], collide=False)
            hbox(h, 0.0, reach2, y1 - 1.0, y1, *zz, (WOOD, WOOD_DARK)[k % 2], collide=False)


def _mill(b, h: Half) -> None:
    """Down among the piers: the mill floor, its hammers thumping, the two
    small wheels that lift them."""
    y = MILL
    for i in range(4):
        hbox(h, 8.5 * i, 8.5 * (i + 1), y - 1.0, y, -12.0, 12.0, (PLANK, WOOD_LIGHT)[i % 2], studs=True)
    for x in (12.0, 25.4):
        for s in (-1, 1):
            h.box(x, (y + DECK - 1.6) / 2.0, s * 11.2, 1.3, DECK - 1.6 - y, 1.3, WOOD_DARK)
    for x0, x1, s in ((3.0, 11.0, 1), (13.0, 24.4, 1), (3.0, 34.0, -1)):
        hbox(h, x0, x1, y, y + 2.4, *sorted((s * 11.4, s * 12.0)), WOOD)
    # the camshaft and the mortars the hammers fall in
    for k in range(4):
        x = 7.0 + k * 5.4
        h.cyl(x, y + 0.9, -5.4, 3.0, 1.8, 3.0, STONE_LIGHT, studs=True)
        h.cyl(x, y + 1.84, -5.4, 2.0, 0.08, 2.0, (RICEFLOUR, CHILI, STRAW, BEAN)[k], collide=False)
        h.box(x, y + 1.3, -8.4, 0.7, 2.6, 0.7, WOOD_DARK)
    for x in (4.2, 26.0):
        h.box(x, y + 1.6, -10.4, 1.0, 3.2, 1.0, WOOD_DARK)
    b.rig("tulou_hammers", h.x(15.1), y, -5.4, n=4, gap=5.4 * -h.sx, seed=h.sx)
    b.rig("tulou_millwheel", h.x(11.0), 7.4, -19.0, r=6.4, seed=h.sx)
    for x in (7.6, 14.4):
        h.box(x, 4.4, -19.0, 1.0, 8.8, 1.0, WOOD_DARK)
    hbox(h, 9.4, 12.6, 0.0, 13.0, -24.4, -13.6, TILE, alpha=0.0)
    # sacks, bins, a mountain of flour
    for x, z, n in ((29.4, 5.6, 3), (30.0, 9.0, 2), (30.4, -9.4, 3)):
        for k in range(n):
            sack(h, x + (k % 2) * 0.5, y + k * 1.5, z, 5.2, 2.6, 1.5, ("#e8d8b0", "#dcc898")[k % 2])
    h.cyl(20.4, y + 1.5, 7.4, 5.0, 3.0, 5.0, WOOD, studs=True)
    h.cone(20.4, y + 3.9, 7.4, 4.4, 1.8, 4.4, RICEFLOUR, collide=False)
    basket(h, 9.6, y, 8.6, 3.4, "bean")
    basket(h, 6.2, y, 9.6, 2.8, "corn")
    for x in (9.0, 22.0):
        lantern(h, x, DECK - 1.6, 1.0, 1.2, LAMP)
    # the way up, signed at both ends of the landing
    hpanel(h, 40.0, y + 4.6, 9.0, 5.0, 2.6, "in", LIME, decal=say("MILL", LIME, "#7a2a18", 1.9))
    wall_lamp(h, 40.0, y + 6.7, 2.0, "in")
    wall_lamp(h, 40.0, y + 6.7, -9.0, "in")


def _market(b, h: Half) -> None:
    """The market deck: posts, benches along the rails, stalls down the
    middle, both teams' towers at the ends of it."""
    y = DECK
    for i in range(6):
        x0, x1 = SPAN * i / 6.0, SPAN * (i + 1) / 6.0
        hbox(h, x0, x1, y - 1.6, y, -14.0, 14.0, (PLANK, "#d8a266")[i % 2], studs=True)
    for x in POSTS:
        for s in (-1, 1):
            h.box(x, (y + LOFT - 1.0) / 2.0, s * 13.3, 1.2, LOFT - 1.0 - y, 1.2, CRIMSON)
            h.box(x, LOFT - 2.4, s * 11.9, 0.7, 0.7, 2.6, WOOD_DARK, collide=False, r=[0.7 * s, 0.0, 0.0])
        hbox(h, x - 0.4, x + 0.4, LOFT - 1.8, LOFT - 1.0, -12.6, 7.0 if 25.0 < x < 43.0 else 12.6, WOOD_DARK,
             collide=False)
    for a, c in zip((0.0,) + POSTS, POSTS + (SPAN,)):
        for s in (-1, 1):
            if a == 19.2:
                continue                 # a way to jump, on either side
            hbox(h, a + (0.6 if a else 0.0), c - 0.6 if c < SPAN else SPAN, y, y + 2.6,
                 *sorted((s * 13.0, s * 13.8)), WOOD)
            hbox(h, a + 0.8, c - 0.8, y, y + 1.4, *sorted((s * 11.9, s * 13.0)), WOOD_LIGHT, studs=True)
            hpanel(h, (a + c) / 2.0, y + 1.3, s * 13.8, c - a - 1.2, 2.6, "z+" if s > 0 else "z-", WOOD,
                   decal="tulou_beam")
    # the skirt of tiles over the rail, and what you land on if you drop to it
    pitch = math.atan2(2.6, 4.6)
    for s in (-1, 1):
        f = "z+" if s > 0 else "z-"
        slope(b, h.x(SPAN / 2.0), LOFT - 2.4, s * 16.2, SPAN, math.hypot(2.6, 4.8), f, pitch)
        panel(b, h.x(SPAN / 2.0), LOFT - 3.7, s * 18.5, SPAN, 0.8, f, TILE_DARK, decal="tulou_eave", d=0.24)
        hbox(h, 0.0, SPAN, LOFT - 3.2, LOFT - 2.4, *sorted((s * 16.0, s * 18.4)), TILE, alpha=0.0)
        hbox(h, 0.0, SPAN, LOFT - 2.4, LOFT - 1.2, *sorted((s * 14.0, s * 16.0)), TILE, alpha=0.0)
        for x in POSTS:
            h.box(x, LOFT - 4.0, s * 16.0, 0.5, 0.5, 5.2, WOOD_DARK, collide=False, r=[0.5 * s, 0.0, 0.0])
            lantern(h, x + 3.8, LOFT - 3.9, s * 17.8, 0.9)
    # stalls: a counter to duck behind, an awning, something steaming
    _stall(b, h, 15.4, y, -6.6, "BUNS", CRIMSON, ("noodle", "noodle", "bean"), steam=True)
    _stall(b, h, 30.4, y, -6.6, "TEA", "#3a8a4a", ("bean", "mum", "bean"))
    _stall(b, h, 14.0, y, 7.0, "PERSIMMONS", PERSIMMON, ("persimmon", "persimmon", "chili"), turn=True)
    # the stair up to the tea house
    x0, x1, z0, z1 = STAIR_UP
    h.flight_x(x1, x0, z0, z1, y, LOFT, WOOD_LIGHT, fill=y, rise=1.25)
    hpanel(h, x1 - 9.0, y + 1.2, z0, 6.6, 1.9, "z-", LIME, decal=say("TEA HOUSE", LIME, "#7a2a18", 3.4))
    for x in (7.6, 23.0, 38.4):
        lantern(h, x, LOFT - 1.0, 0.0, 1.4)
    # crates and baskets where the porters left them
    basket(h, 42.0, y, -9.0, 3.4, "corn")
    basket(h, 38.6, y, -10.4, 2.8, "chili")
    h.box(43.0, y + 1.3, -4.6, 3.4, 2.6, 3.4, WOOD_LIGHT, studs=True)


def _stall(b, h: Half, x, y, z, name, colour, goods, steam=False, turn=False) -> None:
    """A market stall: a counter, trays on it, a striped cloth over it, its
    name along the front."""
    s = -1.0 if turn else 1.0
    face = "z-" if turn else "z+"
    hbox(h, x - 4.4, x + 4.4, y, y + 2.7, z - 1.4, z + 1.4, WOOD, studs=True)
    hpanel(h, x, y + 1.5, z + s * 1.4, 8.4, 2.0, face, colour, decal=say(name, colour, "#fff2d0", 4.2))
    for k, kind in enumerate(goods):
        tray(h, x - 2.8 + k * 2.8, y + 2.7, z + s * 0.2, 2.5, kind)
    for dx in (-4.12, 4.12):
        h.box(x + dx, y + 4.3, z - s * 1.12, 0.4, 8.6, 0.4, WOOD_DARK)
        h.box(x + dx, y + 5.2, z + s * 1.12, 0.3, 5.0, 0.3, WOOD_DARK, collide=False)
    wrap(h.box(x, y + 8.1, z + s * 0.6, 9.4, 0.2, 5.0, colour, collide=False, r=[0.24 * s, 0.0, 0.0],
               decal="tulou_awning"))
    if steam:
        for dx in (-2.2, 0.4):
            for k in range(3):
                h.cyl(x + dx, y + 2.98 + k * 0.56, z - s * 0.4, 2.2, 0.56, 2.2, (BAMBOO_DARK, PLANK)[k % 2])
        b.rig("tulou_steam", h.x(x - 0.9), y + 5.0, z - s * 0.4, n=4, s=0.9, seed=x)
    else:
        for dx in (-3.0, 0.0, 3.0):
            bunch(h, x + dx, y + 8.0, z + s * 1.4, "corn" if name != "TEA" else "garlic", 0.6)


def _teahouse_loft(b, h: Half) -> None:
    """The tea house over the market: a floor the length of the bridge with
    its windows open on the gorge, the great lantern hung through the
    middle of it."""
    y = LOFT
    x0, x1, z0, z1 = STAIR_UP
    holes = [(0.0, 7.0, -7.0, 7.0), (x0, x1 - 4.0, z0, z1 + 0.2)]
    for i, q in enumerate(carve((0.0, SPAN, -14.0, 14.0), holes)):
        hbox(h, q[0], q[1], y - 1.0, y, q[2], q[3], (PLANK, "#d8a266")[i % 2], studs=True)
    # rails round the two holes
    hbox(h, 7.0, 7.6, y, y + 2.8, -7.6, 7.6, WOOD)
    for s in (-1, 1):
        hbox(h, 0.0, 7.0, y, y + 2.8, *sorted((s * 7.0, s * 7.6)), WOOD)
    hbox(h, x0, x1 - 4.0, y, y + 2.8, z0 - 0.6, z0, WOOD)
    hbox(h, x1 - 4.0, x1 - 3.4, y, y + 2.8, z0 - 0.6, z1 + 0.2, WOOD)
    # the walls: a sill to lean on, posts, a frieze; the gantry's door south
    for s in (-1, 1):
        zz = sorted((s * 13.2, s * 14.0))
        gaps = [(6.0, 12.0)] if s < 0 else []
        spans = [(0.0, 6.0), (12.0, SPAN)] if gaps else [(0.0, SPAN)]
        for a, c in spans:
            hbox(h, a, c, y, y + 2.8, *zz, WOOD)
            hbox(h, a, c, y + 2.8, y + 3.1, *sorted((s * 12.96, s * 14.24)), WOOD_LIGHT, collide=False)
            n = max(1, int((c - a) // 7.0))
            for i in range(n):
                w = (c - a) / n
                hpanel(h, a + (i + 0.5) * w, y + 1.4, s * 14.0, w - 0.3, 2.6, "z+" if s > 0 else "z-", WOOD,
                       decal="tulou_beam")
        hbox(h, 0.0, SPAN, y + 8.6, LOFT_TOP, *zz, WOOD)
        for x in POSTS:
            if not (gaps and 6.0 < x < 12.0):
                h.box(x, y + 5.7, s * 13.6, 1.0, 5.8, 1.0, CRIMSON)
        if gaps:
            for x in (5.6, 12.4):
                h.box(x, y + 5.7, s * 13.6, 0.8, 5.8, 1.0, CRIMSON)
    hbox(h, 0.0, SPAN, LOFT_TOP, LOFT_TOP + 0.6, -14.0, 14.0, WOOD_LIGHT)
    for x in (11.5, 19.2, 26.9, 34.6, 42.3):
        hbox(h, x - 0.4, x + 0.4, LOFT_TOP - 0.8, LOFT_TOP, -13.2, 13.2, WOOD_DARK, collide=False)
    # tables, a counter, folding screens to break the length of it
    for x, z in ((13.0, -9.0), (21.0, -4.0), (30.0, -9.6), (13.4, 9.6), (39.0, -4.6)):
        table(h, x, y, z, 3.8, 3.8, WOOD)
        h.cyl(x, y + 3.1, z, 1.3, 0.8, 1.3, "#4a7ac8")
        for dx, dz in ((3.0, 0.0), (-3.0, 0.0)):
            stool(h, x + dx, y, z + dz)
    for x, z in ((17.0, 3.0), (33.4, 2.0)):
        hbox(h, x - 0.3, x + 0.3, y, y + 6.6, z - 3.4, z + 3.4, WOOD_DARK)
        for facing, dx in (("in", -0.3), ("out", 0.3)):
            for k in range(2):
                hpanel(h, x + dx, y + 3.4, z - 1.7 + k * 3.4, 3.2, 6.0, facing, LIME,
                       decal=("tulou_screen_a", "tulou_screen_b")[(k + (facing == "in")) % 2])
    hbox(h, 41.0, 45.4, y, y + 2.9, 3.4, 5.4, WOOD, studs=True)
    for k in range(4):
        h.cyl(41.8 + k * 1.1, y + 3.4, 4.4, 0.8, 1.0, 0.8, (JAR, "#4a7ac8", LIME, "#3a8a4a")[k])
    b.rig("tulou_steam", h.x(43.6), y + 4.0, 4.4, n=3, s=0.6, seed=9.0)
    for x in (15.6, 27.0, 37.0):
        for z in (-8.0, 8.0):
            if z > 0 and x > 20.0:
                continue
            lantern(h, x, LOFT_TOP - 0.1, z, 1.1)
    # roofs: the long ones either side of the middle pagoda
    gabled(b, h.r(17.0, SPAN + 1.0, -14.0, 14.0), LOFT_TOP + 0.6, 7.4, along="x", over=3.4, solid=4,
           tails=False)


def _pagoda(b: kit.RelayArea) -> None:
    """The middle of the bridge: five roofs, one over another, and hung
    through both decks the lantern with the runners in it."""
    y = LOFT_TOP + 0.6
    tiers = ((20.0, 18.6, 3.8, 5.6, 3.2), (17.0, 15.6, 3.6, 5.2, 3.0), (14.0, 12.6, 3.4, 4.8, 2.8),
             (11.0, 9.6, 3.2, 4.4, 2.6), (8.0, 6.6, 6.6, 6.2, 0.0))
    for k, (hx, hz, rise, inset, drum) in enumerate(tiers):
        hipped(b, 0.0, 0.0, hx, hz, y, rise, inset, flick=1.1)
        y += rise
        if drum:
            wx, wz = hx - inset - 0.5, hz - inset - 0.5
            box(b, -wx, wx, y, y + drum, -wz, wz, LIME)
            for f, w, at in (("z-", wx, -wz), ("z+", wx, wz)):
                for i in range(4):
                    panel(b, -wx + (i + 0.5) * wx / 2.0, y + drum / 2.0, at, wx / 2.0 - 0.2, drum - 0.3, f,
                          LIME, decal="tulou_frieze")
            for f, at in (("x-", -wx), ("x+", wx)):
                for i in range(4):
                    panel(b, at, y + drum / 2.0, -wz + (i + 0.5) * wz / 2.0, wz / 2.0 - 0.2, drum - 0.3, f,
                          LIME, decal="tulou_frieze")
            y += drum
    finial(b, 0.0, y, 0.0, 1.3)
    b.rig("tulou_lantern", 0.0, 36.0, 0.0, r=4.2, h=10.4)
    # what it hangs from
    box(b, -7.0, 7.0, LOFT_TOP - 0.9, LOFT_TOP, -0.6, 0.6, WOOD_DARK, collide=False)
    # the bridge's name, north and south
    for f, z in (("z+", 14.0), ("z-", -14.0)):
        panel(b, 0.0, LOFT_TOP - 1.2, z, 13.0, 2.6, f, CRIMSON,
              decal=say("WIND AND RAIN", CRIMSON, "#ffe08a", 5.0), d=0.3)


def _tower(b, h: Half) -> None:
    """A bridgehead: the muster hall below, a drum room with a balcony over
    the Thousand Steps above, three roofs."""
    x0, x1, hw = TOWER
    y, t = DECK, 2.0
    side = h.xs(60.0, 69.0)
    room_walls(b, h.r(x0, x1, -hw, hw), t, y, LOFT - 1.0, LIME,
               doors={h.outward: [(-7.0, 7.0, y + 9.0)], h.inward: [(-6.0, 6.0, y + 9.0)],
                      "z-": [(side[0], side[1], y + 9.0)], "z+": [(side[0], side[1], y + 9.0)]})
    # a rubble footing, corner posts, timber framing on the limewash
    for s in (-1, 1):
        zz = sorted((s * hw, s * (hw + 0.3)))
        for a, c in ((x0 + 2.0, 59.6), (69.4, x1)):
            hbox(h, a, c, y, y + 3.0, *zz, COBBLE)
            hpanel(h, (a + c) / 2.0, y + 1.5, s * (hw + 0.3), c - a, 3.0, "z+" if s > 0 else "z-", COBBLE,
                   decal="tulou_cobble")
        hbox(h, x1, x1 + 0.3, y, y + 3.0, *sorted((s * 7.6, s * (hw + 0.3))), COBBLE)
        hpanel(h, x1 + 0.3, y + 1.5, s * 11.9, 8.2, 3.0, "out", COBBLE, decal="tulou_cobble")
        for x in (x0 + 0.6, 59.2, 69.8, x1 - 0.2):
            h.box(x, y + 5.0, s * (hw + 0.34), 0.9, 10.0, 0.68, WOOD)
        for x in (54.0, 74.0):
            hpanel(h, x, y + 6.4, s * hw, 4.4, 4.4, "z+" if s > 0 else "z-", LIME, decal="tulou_lattice")
        # couplets and lamps beside the great door
        hpanel(h, x1 + 0.3, y + 6.0, s * 8.8, 1.9, 6.0, "out", CRIMSON, decal="tulou_couplet", d=0.16)
        hpanel(h, x1, y + 6.4, s * 12.6, 4.2, 4.4, "out", LIME, decal="tulou_lattice")
        hbox(h, x1 - 0.1, x1 + 0.5, y, y + 9.0, *sorted((s * 7.0, s * 7.7)), WOOD_DARK)
        lantern(h, x1 + 2.6, LOFT - 1.0, s * 8.6, 1.5)
        # inside: benches along the walls, the team's cloth over them
        hbox(h, 49.0, 58.4, y, y + 1.5, *sorted((s * 12.4, s * 14.0)), h.dark, studs=True)
        hpanel(h, 54.0, y + 6.0, s * 14.0, 6.0, 7.0, "z-" if s > 0 else "z+", h.colour,
               decal="banner_%s" % h.team)
        hpanel(h, 73.0, y + 6.4, s * 14.0, 4.0, 5.0, "z-" if s > 0 else "z+", LIME, decal="tulou_xi")
    hbox(h, x1 - 0.1, x1 + 0.5, y + 8.96, y + 10.0, -7.7, 7.7, WOOD_DARK)
    for i in range(4):
        for j in range(2):
            b.muster(h.team, h.x(51.6 + 7.0 * i), y, -7.0 + j * 7.0, h.yaw_out, size=5.6)
    for x, z in ((54.0, -10.6), (54.0, 10.6), (70.0, -10.6), (70.0, 10.6)):
        lantern(h, x, LOFT - 1.0, z, 1.1)
    # the upper floor, out over the door as a balcony
    hbox(h, x0, x1, LOFT - 1.0, LOFT, -hw, hw, PLANK, studs=True)
    hbox(h, x1, x1 + 6.0, LOFT - 1.0, LOFT, -10.0, 10.0, PLANK, studs=True)
    for s in (-1, 1):
        hbox(h, x1, x1 + 6.0, LOFT, LOFT + 2.8, *sorted((s * 9.2, s * 10.0)), WOOD)
        h.box(x1 + 5.4, (y + LOFT - 1.0) / 2.0, s * 9.4, 1.2, LOFT - 1.0 - y, 1.2, CRIMSON)
        hpanel(h, x1 + 6.0, LOFT + 1.4, s * 6.4, 6.6, 2.6, "out", WOOD, decal="tulou_beam")
        hbox(h, x1 + 5.2, x1 + 6.0, LOFT, LOFT + 2.8, *sorted((s * 2.8, s * 9.2)), WOOD)
    # a cloth banner down the front of it
    hpanel(h, x1 + 5.8, LOFT - 3.18, 0.0, 9.0, 4.4, "out", h.colour, decal="banner_%s" % h.team, d=0.2)
    room_walls(b, h.r(x0, x1, -hw, hw), t, LOFT, LOFT_TOP, WOOD,
               doors={h.inward: [(-6.0, 6.0, LOFT + 8.6)], h.outward: [(-5.0, 5.0, LOFT + 8.6)]},
               sides=(h.inward, h.outward))
    for s in (-1, 1):
        zz = s * (hw - t / 2.0)
        lo, hi = h.xs(x0 + t, x1 - t)
        w0, w1 = h.xs(52.0, 58.0), h.xs(66.0, 72.0)
        holed_wall(b, "x", zz, t, lo, hi, LOFT, LOFT_TOP, WOOD,
                   holes=[(w0[0], w0[1], LOFT + 2.8, LOFT + 7.6), (w1[0], w1[1], LOFT + 2.8, LOFT + 7.6)])
        for x in (49.0, 62.0, 75.0):
            hpanel(h, x, LOFT + 5.0, s * hw, 5.4, 9.4, "z+" if s > 0 else "z-", LIME, decal="tulou_cell")
        for z in (s * 10.6,):
            hpanel(h, x1, LOFT + 5.0, z, 9.6, 9.4, "out", LIME, decal="tulou_cell")
        # the drums, and something to stand behind
        h.box(57.0, LOFT + 1.0, s * 9.4, 3.4, 2.0, 3.4, WOOD_DARK)
        h.cyl(57.0, LOFT + 3.6, s * 9.4, 4.4, 3.2, 4.4, CRIMSON)
        h.cyl(57.0, LOFT + 5.24, s * 9.4, 4.0, 0.1, 4.0, "#f2e2c0", collide=False)
        lantern(h, 70.0, LOFT_TOP, s * 9.0, 1.2)
    hbox(h, x0, x1, LOFT_TOP, LOFT_TOP + 0.6, -hw, hw, WOOD_LIGHT)
    cx = h.x((x0 + x1) / 2.0)
    yy = LOFT_TOP + 0.6
    for hx, rise, inset, drum in ((19.4, 4.2, 6.4, 3.6), (15.4, 3.8, 5.8, 3.2), (11.6, 7.6, 9.8, 0.0)):
        hipped(b, cx, 0.0, hx, hx, yy, rise, inset, flick=1.2, bare=h.inward if hx > 12.0 else "")
        yy += rise
        if drum:
            w = hx - inset - 0.5
            box(b, cx - w, cx + w, yy, yy + drum, -w, w, LIME)
            for f in ("x-", "x+", "z-", "z+"):
                ox, oz = OUT[f]
                for i in range(3):
                    off = (i - 1) * w * 2.0 / 3.0
                    panel(b, cx + ox * w + (off if oz else 0.0), yy + drum / 2.0, oz * w + (off if ox else 0.0),
                          w * 0.62, drum - 0.4, f, LIME, decal="tulou_frieze")
            yy += drum
    finial(b, cx, yy, 0.0, 1.1)


# ============================================================ noria and flume
def _noria(b, h: Half) -> None:
    """The great water wheel, forty feet across, standing in the river: the
    flume it fills, and the plank walk along the flume, past its spokes and
    over to the bridge's tea house.  The wheel itself is a rig; what stops
    you walking through it is clear."""
    wx, wy, wz, r = WHEEL
    if h.sx < 0:
        box(b, -2.8, 2.8, 0.0, wy * 2.0 - 0.6, wz - r + 1.6, wz + r - 1.6, WOOD, alpha=0.0)
    # its trestle: a post under the axle, legs either way, braces across
    h.box(5.2, wy / 2.0, wz, 1.8, wy, 1.8, WOOD_DARK)
    h.box(5.2, wy, wz, 2.6, 2.4, 2.8, WOOD, collide=False)
    for s in (-1, 1):
        lean = math.atan2(11.0, wy)
        h.box(5.2, wy / 2.0, wz + s * 5.5, 1.3, math.hypot(11.0, wy), 1.3, WOOD, collide=False,
              r=[-s * lean, 0.0, 0.0])
        h.box(5.2, 1.2, wz + s * 11.0, 3.4, 2.4, 3.4, STONE_DARK, studs=True)
    h.box(5.2, 9.0, wz, 0.9, 0.9, 12.0, WOOD_DARK, collide=False)
    y = WALKWAY
    f0, f1 = FLUME
    g0, g1, gz0, gz1 = GANTRY
    # the plank walk: along the flume, along the wheel's flank, across past it
    xs = [13.0 + 9.9 * i for i in range(11)]
    for i, (a, c) in enumerate(zip(xs, xs[1:])):
        wrap(hbox(h, a, c, y - 0.8, y, -62.4, f1, (PLANK, "#d8a266")[i % 2], decal="planks"))
    for i, (a, c) in enumerate(((-62.4, -55.2), (-55.2, -47.6), (-47.6, gz0))):
        wrap(hbox(h, g0, g1, y - 0.8, y, a, c, (PLANK, "#d8a266")[i % 2], decal="planks"))
    wrap(hbox(h, 0.0, g1, y - 0.8, y, gz0, gz1, PLANK, decal="planks"))
    wrap(hbox(h, g0, g1 - 1.0, y - 0.8, y, gz1, -20.6, "#d8a266", decal="planks"))
    for k in range(3):
        hbox(h, g0, g1 - 1.0, y - 2.0 - k, y - 1.0 - k, -20.6 + 2.2 * k, -18.4 + 2.2 * k, WOOD_LIGHT,
             studs=True)
    # rails, open where it is worth jumping
    rail = lambda a, c, z0, z1: fence(h, a, c, z0, z1, y)      # noqa: E731
    for a, c in ((13.0, 58.0), (68.0, 96.0), (104.0, 112.0)):
        rail(a, c, f1 - 0.5, f1)
    rail(g1 - 0.5, g1, f1 - 0.5, gz0)
    rail(g0, g0 + 0.5, -62.4, gz0)
    rail(0.0, g0, gz0, gz0 + 0.5)
    rail(0.0, g0, gz1 - 0.5, gz1)
    rail(g1 - 0.5, g1, gz0, gz1)
    rail(g0, g0 + 0.5, gz1, -20.6)
    rail(g1 - 1.5, g1 - 1.0, gz1, -20.6)
    # the trestles
    for x in (16.0, 30.0, 44.0, 58.0, 72.0, 86.0, 100.0):
        foot = 0.0 if x < 48.0 else RIM - 1.0
        for z in (f0 + 0.8, f1 - 1.0):
            h.box(x, (foot + y - 0.8) / 2.0, z, 1.2, y - 0.8 - foot, 1.2, WOOD_DARK)
        hbox(h, x - 0.5, x + 0.5, y - 1.9, y - 0.8, f0, f1, WOOD, collide=False)
        length = math.hypot(9.2, 11.0)
        for s in (-1, 1):
            h.box(x, y - 8.0, (f0 + f1) / 2.0, 0.5, length, 0.5, WOOD, collide=False,
                  r=[s * math.atan2(9.2, 11.0), 0.0, 0.0])
        lantern(h, x + 0.9, y - 0.8, f1 - 1.0, 0.8, LAMP)
    for x, z in ((g0 + 0.8, -50.0), (g1 - 0.8, -50.0), (g1 - 0.8, gz0 + 1.0), (g0 + 0.8, gz1 - 1.0),
                 (g0 + 0.8, -26.0), (g1 - 1.8, -26.0)):
        h.box(x, (y - 0.8) / 2.0, z, 1.2, y - 0.8, 1.2, WOOD_DARK)
    # the trough, and the water going away down it
    hbox(h, 4.4, 113.0, y - 0.8, y + 0.6, f0, -62.4, WOOD)
    for z0, z1 in ((f0, f0 + 0.6), (-63.0, -62.4)):
        hbox(h, 4.4, 113.0, y + 0.6, y + 2.6, z0, z1, WOOD_LIGHT)
    hbox(h, 4.4, 113.0, y + 1.7, y + 2.0, f0 + 0.6, -63.0, WATER, collide=False, material="glass", alpha=0.8)
    # where the wheel pours into it: a hopper on posts
    hbox(h, 3.6, 4.4, y - 0.8, y + 3.6, f0 - 1.0, -61.4, WOOD)
    b.rig("tulou_run", h.x(4.4), y + 2.1, (f0 - 63.0 + 0.6) / 2.0, q=[h.x(113.0), y + 2.1, (f0 - 62.4) / 2.0],
          w=2.4, seed=h.sx)
    # the abutment and the cistern it runs into, spilling down the terraces
    hbox(h, 112.0, 125.0, 18.0, y, -62.4, f1, STONE, studs=True)
    hbox(h, 112.0, 125.0, 18.0, y - 0.6, -70.0, -62.4, STONE_DARK, studs=True)
    for x0, x1, z0, z1 in ((112.0, 113.0, -70.0, f0), (124.0, 125.0, -70.0, -62.4), (113.0, 124.0, -70.0, -69.0),
                           (113.0, 124.0, -63.4, -62.4)):
        hbox(h, x0, x1, y - 0.6, y + 2.4, z0, z1, STONE_LIGHT, studs=True)
    hbox(h, 113.0, 124.0, y + 1.0, y + 1.3, -69.0, -63.4, WATER, collide=False, material="glass", alpha=0.8)
    hbox(h, 111.4, 112.0, y - 9.0, y + 1.0, -69.4, -67.0, FOAM, collide=False, material="glass", alpha=0.75)
    hbox(h, 111.2, 113.0, y + 0.9, y + 1.2, -69.4, -67.0, STONE_DARK, collide=False)
    hpanel(h, 112.0, 30.0, -58.7, 6.0, 9.0, "in", STONE, decal="tulou_cobble")


# ================================================================ underground
def _under(b, h: Half) -> None:
    """The salt smugglers' passage, from behind the little fall to the
    well-room: rock cut twelve high, lined, lit, and full of what they left."""
    rooms = rooms_below()
    z0, z1 = PASS_Z
    doors = {
        1: {"x-": (z0, z1, 14.0), "x+": (z0, z1, 15.0)},
        10: {"x-": (z0, z1, 25.0), "x+": (z0, z1, 25.0)},
        23: {"x-": (z0, z1, 40.0), "x+": (z0, z1, 40.0)},
        25: {"x-": (z0, z1, 40.0), "z-": (SHAFT[0], SHAFT[1], 40.0)},
    }
    for i, (x0, x1, za, zb, floor, ceil) in enumerate(rooms):
        shaft = i == len(rooms) - 1
        if not shaft:
            hbox(h, x0, x1, 0.0, floor, za, zb, (ROCK_IN[0], ROCK_IN[2])[i % 2], studs=True)
        # the roof: rock, but for the hole up into the wine shop
        roof = [(x0, x1, za, zb)]
        if i == 10:
            roof = carve(roof[0], [WINE_HOLE])
        for q in roof:
            hbox(h, q[0], q[1], ceil, ceil + 1.5, q[2], q[3], (ROCK_IN[1], ROCK_IN[0])[i % 2])
        low = floor if not shaft else WELL_RUN[4] - 1.0
        # the walls, a unit thick, with the ways through left out of them
        for side, at, lo, hi in (("z-", za - 1.0, x0 if i else 48.0, x1), ("z+", zb, x0 if i else 48.0, x1)):
            gaps = [g for k, g in doors.get(i, {}).items() if k == side]
            if not shaft:           # (the stair comes down through both its ends)
                _rock_wall(h, "x", at, lo, hi, low, ceil, gaps, i)
        if i in doors or shaft:
            for side, at in (("x-", x0 - 1.0), ("x+", x1)):
                gaps = [g for k, g in doors.get(i, {}).items() if k == side]
                if shaft:
                    hbox(h, at, at + 1.0, low, ceil, za, zb - 1.0, ROCK_IN[0])
                    continue
                _rock_wall(h, "z", at, za - 1.0, zb + 1.0, low, ceil, gaps, i)
    _mouth(b, h)
    _salt_cave(b, h)
    _wine_cave(b, h)
    _vault(b, h)
    # timbering along the cuts, a lamp on every frame
    for x, floor in [(40.0, 3.0), (50.0, 3.0), (60.0, 3.0), (103.6, 5.5), (112.6, 9.25), (121.6, 13.0),
                     (260.0, 28.0), (270.0, 28.0)] + \
                    [(159.8 + 68.0 / 12.0 * k, WINE_CAVE[4] + 1.25 * (k + 1)) for k in (0, 2, 4, 6, 8, 10)]:
        top = floor + 11.0
        for z in (z0 + 0.6, z1 - 0.6):
            h.box(x, (floor + top) / 2.0, z, 1.2, top - floor, 1.2, WOOD_DARK)
        hbox(h, x - 0.7, x + 0.7, top - 1.0, top, z0 + 1.2, z1 - 1.2, WOOD)
        lantern(h, x, top - 1.0, (z0 + z1) / 2.0, 1.0, LAMP if int(x) % 2 else LANTERN)
    # the rock is not smooth: knuckles of it along the walls
    rng = random.Random(0x5A17)
    for x0, x1, floor, ceil, za, zb in ((42.0, 68.0, 3.0, 14.0, z0, z1), (256.0, 274.0, 28.0, 40.0, z0, z1),
                                        (72.0, 97.0, 3.0, 17.0, 24.0, 48.0), (228.0, 252.0, 28.0, 40.0, 24.0, 48.0)):
        x = x0
        while x < x1 - 3.0:
            w = rng.uniform(2.4, 4.6)
            for at, s in ((za, 1.0), (zb, -1.0)):
                d = rng.uniform(0.4, 1.1)
                y0 = floor + rng.uniform(2.0, 6.0)
                hbox(h, x, x + w, y0, min(ceil, y0 + rng.uniform(2.0, 5.0)), *sorted((at, at + s * d)),
                     rng.choice(ROCK_IN))
            x += w + rng.uniform(1.0, 5.0)


def _rock_wall(h: Half, axis, at, lo, hi, y0, y1, gaps, i) -> None:
    """A lining of rock a unit thick from ``at``, with ``gaps`` through it."""
    c = ROCK_IN[i % 3]
    spans = [(lo, hi, y0)]
    for a, e, head in gaps:
        cut = []
        for s0, s1, base in spans:
            if a > s0:
                cut.append((s0, min(a, s1), base))
            if e < s1:
                cut.append((max(e, s0), s1, base))
            if head < y1:
                cut.append((max(a, s0), min(e, s1), head))
        spans = cut
    for s0, s1, base in spans:
        if s1 - s0 < 0.02 or y1 - base < 0.02:
            continue
        if axis == "x":
            hbox(h, s0, s1, base, y1, at, at + 1.0, c)
        else:
            hbox(h, at, at + 1.0, base, y1, s0, s1, c)


def _mouth(b, h: Half) -> None:
    """The way in: a crack in the gorge wall with the brook falling past it."""
    # the lip over it, and the shoulders either side
    hbox(h, 34.0, 48.0, 15.5, RIM - 1.2, 30.0, 42.0, ROCK[1])
    hbox(h, 34.0, 48.0, RIM - 1.2, RIM, 30.0, BROOK[0], ROCK[2], studs=True)
    hbox(h, 34.0, 48.0, RIM - 1.2, RIM, BROOK[1], 42.0, ROCK[2], studs=True)
    for z0, z1 in ((30.0, 31.0), (41.0, 42.0)):
        hbox(h, 34.0, 48.0, 0.0, 15.5, z0, z1, ROCK[0])
    hbox(h, 32.6, 34.0, 13.6, 18.6, 30.0, 33.4, ROCK[3], studs=True)
    hbox(h, 32.6, 34.0, 13.0, 17.0, 38.6, 42.0, ROCK[3], studs=True)
    # the brook over it, and down
    hbox(h, 33.0, 48.0, RIM - 0.7, RIM - 0.4, BROOK[0], BROOK[1], WATER, collide=False, material="glass",
         alpha=0.72)
    for x, za, zb, a, c in ((32.5, 33.0, 39.0, 0.55, "#c8f2ff"), (32.0, 34.2, 37.4, 0.5, FOAM)):
        hbox(h, x, x + 0.4, 1.8, RIM - 0.5, za, zb, c, collide=False, material="glass", alpha=a)
    b.rig("tulou_fall", h.x(32.0), RIM - 0.5, 36.0, h=20.0, w=6.0, n=9, yaw=h.yaw_in, seed=h.sx)
    for z, w, hgt in ((31.6, 2.0, 7.0), (40.6, 2.2, 5.0)):
        hpanel(h, 32.6, 16.0, z, w, hgt * 0.7, "in", GRASS_DARK, decal="tulou_leaves", d=0.16)


def _salt_cave(b, h: Half) -> None:
    """The salt cave: white pillars, a boat they never got out again, the
    scales, blocks of it stacked for the mules."""
    x0, x1, z0, z1, y, top = SALT_CAVE
    for x, z, w in ((78.0, 29.0, 3.4), (90.6, 43.6, 3.8), (92.0, 28.0, 2.8), (76.6, 44.6, 2.6)):
        h.box(x, (y + top) / 2.0, z, w, top - y, w, SALT, studs=False)
        h.box(x, y + 0.7, z, w + 1.6, 1.4, w + 1.6, "#dfe8ee")
        h.box(x, top - 0.6, z, w + 1.4, 1.2, w + 1.4, "#dfe8ee")
    # crystals that light the place
    for x, z, s, c in ((71.6, 26.0, 1.3, "#a8f0ff"), (84.0, 25.2, 1.0, "#ffb8e0"), (96.6, 34.0 - 7.6, 1.2, "#a8f0ff"),
                       (96.6, 46.6, 1.4, "#ffb8e0"), (83.6, 46.8, 1.1, "#a8f0ff"), (71.4, 46.4, 0.9, "#c8b8ff")):
        for k in range(3):
            a = k * 2.2 + x
            h.box(x + math.cos(a) * 0.7 * s, y + 1.4 * s, z + math.sin(a) * 0.7 * s, 0.7 * s, (3.6 - k * 0.7) * s,
                  0.7 * s, c, material="neon", collide=False,
                  r=[0.3 * math.sin(a), a, -0.3 * math.cos(a)])
        h.box(x, y + 0.5, z, 2.4 * s, 1.0, 2.4 * s, "#dfe8ee")
    # stacked blocks: cover, and steps up onto the shelf
    for x, z, n in ((84.0, 40.0, 2), (87.6, 34.0, 1), (80.4, 33.0, 2)):
        for k in range(n):
            h.box(x, y + 1.0 + k * 2.0, z, 4.4 - k * 0.8, 2.0, 3.4 - k * 0.6, (SALT, "#e4ecf2")[k % 2],
                  studs=True)
    hbox(h, 70.0, 76.0, y, y + 4.0, 24.0, 30.0, "#d8c8b4", studs=True)
    hbox(h, 76.0, 77.6, y, y + 2.0, 24.0, 30.0, "#e4d8c6", studs=True)
    lantern(h, 84.0, top, 36.0, 1.4)
    lantern(h, 74.0, top, 40.0, 1.1)
    # the ledger on the wall: what was owed, and by whom
    hpanel(h, 84.0, y + 6.6, z0, 9.0, 6.0, "z+", "#3a3a3e", decal="tulou_ledger", d=0.16)


def _wine_cave(b, h: Half) -> None:
    """The wine cave: racks of jars to the roof, one of them talking in its
    sleep, and the stair up to the shop."""
    x0, x1, z0, z1, y, top = WINE_CAVE
    # racks down the south side, jars on three shelves
    for x in (127.6, 134.6, 141.6, 148.6):
        hbox(h, x - 3.0, x + 3.0, y, y + 0.5, 22.4, 26.4, WOOD_DARK)
        for k in range(1, 3):
            hbox(h, x - 3.0, x + 3.0, y + k * 3.9, y + k * 3.9 + 0.4, 22.4, 26.4, WOOD)
        for dx in (-3.2, 3.2):
            h.box(x + dx, y + 5.2, 24.4, 0.4, 10.4, 4.2, WOOD_DARK)
        for k in range(3):
            for j in range(3):
                jar(h, x - 2.0 + j * 2.0, y + 0.5 + k * 3.86, 24.6, 0.62, solid=False)
        hbox(h, x - 3.0, x + 3.0, y, y + 10.4, 22.4, 26.4, WOOD, alpha=0.0)
    # the big ones, in ranks across the floor: cover with a cork in it
    for x, z in ((130.0, 31.6), (133.4, 30.4), (143.0, 32.4), (146.6, 31.0), (137.0, 38.8), (151.0, 38.0),
                 (152.6, 44.6), (149.4, 46.4), (153.0, 47.4)):
        jar(h, x, y, z, 1.25)
    b.rig("tulou_burp", h.x(137.0), y + 4.3, 38.8, seed=h.sx)
    # the stair up through the roof into the shop
    h.flight_x(145.4, 126.4, WINE_HOLE[2], WINE_HOLE[3], y, SHOP[4], STONE, fill=y, rise=1.3, studs=True)
    for za, zb in ((WINE_HOLE[2] - 1.0, WINE_HOLE[2]), (WINE_HOLE[3], WINE_HOLE[3] + 1.0)):
        hbox(h, WINE_HOLE[0], WINE_HOLE[1], top + 1.5, SHOP[4] - 0.02, za, zb, ROCK_IN[2])
    lantern(h, 142.0, top, 36.0, 1.5)
    lantern(h, 130.0, top, 36.0, 1.1)
    hpanel(h, 151.0, y + 6.0, z1, 6.0, 4.0, "z-", LIME, decal="tulou_wine", d=0.16)


def _vault(b, h: Half) -> None:
    """The vault under the ring: the smugglers' counting house, straight
    under the north stair, sacks and scales and one good chair."""
    x0, x1, z0, z1, y, top = VAULT
    for x in (233.0, 247.0):
        for z in (28.6, 43.4):
            h.box(x, (y + top) / 2.0, z, 2.4, top - y, 2.4, STONE_DARK)
            hbox(h, x - 2.0, x + 2.0, top - 1.2, top, z - 2.0, z + 2.0, STONE)
    for x, z, n in ((229.0, 45.6, 3), (229.6, 26.0, 2), (250.6, 45.8, 3), (240.0, 46.0, 2)):
        for k in range(n):
            sack(h, x, y + k * 1.5, z, 4.6, 2.8, 1.5, (LIME, "#e8dcc0")[k % 2])
    table(h, 240.0, y, 27.0, 6.0, 3.4, WOOD)
    h.box(240.0, y + 1.6, 24.9, 2.6, 3.2, 1.0, CRIMSON)
    for dx in (-1.6, 1.4):
        h.cyl(240.0 + dx, y + 2.9, 26.8, 1.0, 0.4, 1.0, GILT, collide=False, material="metal")
    # the scales
    h.box(247.0, y + 2.6, 36.0, 0.7, 5.2, 0.7, WOOD_DARK)
    h.box(247.0, y + 5.4, 36.0, 0.5, 0.5, 6.6, WOOD_DARK, collide=False, r=[0.12, 0.0, 0.0])
    for dz, dy in ((-3.0, 0.36), (3.0, -0.36)):
        h.box(247.0, y + 3.9 + dy, 36.0 + dz, 0.1, 2.6, 0.1, WOOD_DARK, collide=False)
        h.cyl(247.0, y + 2.6 + dy, 36.0 + dz, 2.4, 0.3, 2.4, GILT, material="metal")
    h.box(247.0, y + 0.4, 36.0, 3.0, 0.8, 3.0, STONE_DARK)
    hpanel(h, 240.0, y + 6.6, z0, 7.0, 5.0, "z+", "#3a3a3e", decal="tulou_ledger", d=0.16)
    for x in (233.0, 247.0):
        lantern(h, x, top, 36.0, 1.4)
    lantern(h, 240.0, top, 36.0, 1.0, LAMP)
    # down the last run: jars, a broom, daylight round the corner
    for x, z in ((286.4, 40.4), (283.6, 40.8), (277.4, 27.4)):
        jar(h, x, WELL_RUN[4], z, 0.95)
    lantern(h, 282.0, WELL_RUN[5], 34.0, 1.3)
    wall_lamp(h, SHAFT[0], 39.6, 21.0, "out")


# ================================================================ the village
def _house(b, h: Half, x0, x1, z0, z1, y, hgt, wall_c, front="z-", kinds=("corn", "chili", "mum"),
           solid=True, seed=0, racks=True) -> None:
    """A village house: a cobbled foot, earth or limewash above, a timbered
    upper floor with its trays pushed out on poles, a flat roof you can run
    along with more of them on it."""
    top = y + hgt
    rng = random.Random(0xF00D + seed)
    back = "z+" if front == "z-" else "z-"
    zf, zb = (z0, z1) if front == "z-" else (z1, z0)
    w = x1 - x0
    xm = (x0 + x1) / 2.0
    if solid:
        hbox(h, x0, x1, y, top, z0, z1, wall_c, studs=True)
        hpanel(h, xm + w * 0.24, y + 3.8, zf, 4.6, 7.6, front, WOOD, decal="tulou_door", d=0.16)
        hpanel(h, xm - w * 0.22, y + 4.2, zf, 4.4, 3.8, front, LIME, decal="tulou_lattice")
    # the foot of the wall, and the beam between its floors, all the way round
    for f, zz in ((front, zf), (back, zb)):
        s = 1.0 if f == "z+" else -1.0
        n = max(2, int(w // 6.0))
        for i in range(n):
            xc = x0 + (i + 0.5) * w / n
            if solid and f == front and abs(xc - (xm + w * 0.24)) < 3.4:
                continue
            if solid:
                hpanel(h, xc, y + 1.3, zz, w / n, 2.6, f, COBBLE, decal="tulou_cobble", d=0.14)
        hbox(h, x0 - 0.2, x1 + 0.2, y + hgt * 0.62, y + hgt * 0.62 + 0.7, *sorted((zz, zz + s * 0.18)), WOOD_DARK,
             collide=False)
        for i in range(n + 1):
            xc = x0 + 0.4 + i * (w - 0.8) / n
            hbox(h, xc - 0.4, xc + 0.4, y + hgt * 0.62 + 0.7, top, *sorted((zz, zz + s * 0.14)), WOOD,
                 collide=False)
    # the flat roof's edge: a step to stand behind, gaps where people cross
    for zz0, zz1 in ((z0, z0 + 0.7), (z1 - 0.7, z1)):
        hbox(h, x0, x1, top, top + 1.0, zz0, zz1, STONE_LIGHT)
    # trays over the roof and out of the upper windows
    nx, nz = int((w - 1.6) // 5.5), int((z1 - z0 - 1.8) // 5.5)
    for i in range(nx):
        for j in range(nz):
            if (i * 3 + j * 5 + seed) % 7 == 6:
                continue            # a gap to walk through
            tray(h, x0 + 0.8 + (i + 0.5) * (w - 1.6) / nx, top, z0 + 0.9 + (j + 0.5) * (z1 - z0 - 1.8) / nz,
                 4.7 + rng.uniform(-0.5, 0.5), kinds[(i + j + seed) % len(kinds)])
    if racks:
        rack(h, xm - w * 0.18, y + 8.8 if hgt > 10.5 else y + 8.4, zf, front, kinds[:2], reach=6.6)
    for k in range(3):
        bunch(h, xm + w * 0.24 - 4.4 + k * 4.4 if k != 1 else x1 - 1.4, y + hgt * 0.62, zf + (-0.8 if front == "z-" else 0.8),
              ("chili", "corn", "garlic")[k], 0.62)
    wall_lamp(h, xm + w * 0.24 - 3.4, y + 6.7, zf, front)


def _village(b, h: Half) -> None:
    """The village street and the houses down it: their roofs are a second
    street, from the yard's corner down to the bridge."""
    side = SIDE[h.team]["trays"]
    # the upper village: a solid house south, the noodle maker's north
    _house(b, h, 156.0, 174.0, 44.0, 57.0, 34.0, 11.0, LIME, front="z+", kinds=side[0:3], seed=1)
    _noodles(b, h)
    # the lower village
    _house(b, h, 84.0, 102.0, 72.0, 88.0, 22.0, 11.0, EARTH, front="z-", kinds=side[2:5], seed=2)
    _house(b, h, 107.0, 123.0, 73.0, 88.0, 26.0, 11.0, LIME, front="z-", kinds=side[4:7], seed=3)
    _dumplings(b, h)
    _wine_shop(b, h)
    # roof to roof: planks and ladders over the alleys
    hbox(h, 163.0, 171.0, 43.9, 44.7, 37.4, 44.0, PLANK, studs=True)
    treads(h, 156.0, 145.0, 45.0, 39.5, 47.0, 54.0, WOOD_LIGHT, 5)
    treads(h, 117.0, 103.0, 39.5, 33.0, 47.0, 54.0, WOOD_LIGHT, 6)
    h.box(110.0, 28.0, 47.4, 0.9, 12.0, 0.9, WOOD_DARK)
    h.box(110.0, 28.0, 53.6, 0.9, 12.0, 0.9, WOOD_DARK)
    h.flight_x(62.0, 83.0, 48.0, 55.0, 22.0, 33.0, STONE, fill=21.0, rise=1.3, studs=True)
    # over the street: from the wine shop's roof to the house opposite
    for x0, x1, a, c, top in ((118.0, 123.0, 57.0, 64.0, 38.6), (118.0, 123.0, 64.0, 73.0, 37.8)):
        hbox(h, x0, x1, top - 0.7, top, a, c, PLANK, studs=True)
        for x in (x0, x1 - 0.4):
            fence(h, x, x + 0.4, a, c, top, 2.4)
    # lanterns strung over it, and washing
    for x, y in ((92.0, 33.4), (105.0, 35.0), (131.0, 39.0), (150.0, 43.0), (166.0, 45.6)):
        b.rig("tulou_string", h.x(x), y, 57.4, q=[h.x(x + 2.0), y + 0.8, 72.4], n=5, sag=2.2, seed=x)
    # what stands in the street
    _stall(b, h, 97.0, level_at(97.0, 68.0), 68.4, "TOFU", "#e8e0c8", ("noodle", "noodle", "bean"), turn=True)
    _stall(b, h, 131.0, level_at(131.0, 68.0), 68.4, "HATS", "#3a78d8", ("mum", "corn", "mum"), turn=True)
    _handcart(h, 113.0, level_at(113.0, 62.0), 63.0, side[1])
    basket(h, 150.0, level_at(150.0, 60.0), 60.4, 3.2, side[0])
    basket(h, 153.6, level_at(153.6, 60.4), 61.6, 2.6, side[1])
    broad_tree(h, 148.0, level_at(148.0, 77.0), 77.0, 0.8, "#5aa83a")
    h.cyl(148.0, level_at(148.0, 77.0) + 0.9, 77.0, 7.0, 1.8, 7.0, STONE_LIGHT, studs=True)
    for x, z, k in ((178.0, 63.0, 0), (184.6, 60.0, 1), (128.0, 77.0, 2), (76.0, 60.0, 0), (76.4, 66.4, 1)):
        jar(h, x, level_at(x, z), z, 1.0)
        jar(h, x + 2.8, level_at(x + 2.8, z), z + 0.8, 0.8)


def _dumplings(b, h: Half) -> None:
    """The dumpling house: open on the street and at the back, a hundred
    baskets of steam."""
    x0, x1, z0, z1, y = 83.0, 103.0, 43.0, 57.0, 22.0
    top = y + 11.0
    lo, hi = h.xs(86.0, 97.0)
    room_walls(b, h.r(x0, x1, z0, z1), 1.0, y, top - 1.0, EARTH,
               doors={"z+": [(lo, hi, y + 8.6)], h.inward: [(46.4, 53.6, y + 8.4)]})
    hbox(h, x0, x1, top - 1.0, top, z0, z1, PLANK, studs=True)
    _house(b, h, x0, x1, z0, z1, y, 11.0, EARTH, front="z+", kinds=("corn", "mum", "bean"), solid=False, seed=4)
    for x in (88.0, 99.4):
        hpanel(h, x, y + 1.3, z0, 7.0, 2.6, "z-", COBBLE, decal="tulou_cobble", d=0.14)
    # the stove, the towers of steamers
    wrap(hbox(h, 98.6, 102.0, y, y + 3.0, 44.4, 53.4, "#c86a44", decal="bricks"))
    for z in (46.4, 51.0):
        for k in range(5):
            h.cyl(100.3, y + 3.33 + k * 0.66, z, 3.2, 0.66, 3.2, (BAMBOO_DARK, "#e8cc90")[k % 2])
        b.rig("tulou_steam", h.x(100.3), y + 7.2, z, n=5, s=1.1, seed=z)
    b.rig("tulou_cook", h.x(96.4), y, 48.6, yaw=h.yaw_out, seed=h.sx)
    for x, z in ((87.6, 46.4), (92.6, 46.4)):
        table(h, x, y, z, 3.4, 3.4)
        h.cyl(x, y + 3.0, z, 2.0, 0.6, 2.0, "#e8cc90")
        for dx in (-2.8, 2.8):
            if x + dx < 97.0:
                stool(h, x + dx, y, z)
    for x in (88.0, 95.0):
        lantern(h, x, top - 1.0, 50.0, 1.1)
    hpanel(h, 91.5, y + 9.6, z1, 10.0, 1.8, "z+", CRIMSON, decal=say("DUMPLINGS", CRIMSON, "#ffe08a", 5.4), d=0.3)


def _wine_shop(b, h: Half) -> None:
    """The wine shop: jars to the ceiling, and a hole in the floor nobody in
    the village has ever heard of."""
    x0, x1, z0, z1, y = SHOP
    top = y + 11.5
    d0, d1 = h.xs(133.0, 141.0)
    room_walls(b, h.r(x0, x1, z0, z1), 1.0, y, top - 1.0, LIME,
               doors={"z+": [(d0, d1, y + 9.0)], h.inward: [(50.0, 55.8, y + 8.6)]})
    hbox(h, x0, x1, top - 1.0, top, z0, z1, PLANK, studs=True)
    _house(b, h, x0, x1, z0, z1, y, 11.5, LIME, front="z+", kinds=("chili", "persimmon", "corn"), solid=False,
           seed=5)
    # the rail round the hole
    hbox(h, WINE_HOLE[1], WINE_HOLE[1] + 0.6, y, y + 2.8, z0 + 1.0, WINE_HOLE[3], WOOD)
    hbox(h, WINE_HOLE[0] + 1.0, WINE_HOLE[1] + 0.6, y, y + 2.8, WINE_HOLE[3], WINE_HOLE[3] + 0.6, WOOD)
    # shelves of jars down the back, the counter, the tasting table
    for k in range(2):
        hbox(h, 140.4, 143.8, y + 3.6 + k * 3.2, y + 4.0 + k * 3.2, z0 + 1.0, z0 + 3.4, WOOD_LIGHT)
        for j in range(2):
            jar(h, 141.2 + j * 1.8, y + 4.0 + k * 3.2, z0 + 2.2, 0.56, solid=False)
    hbox(h, 140.4, 143.8, y, y + 2.8, z0 + 1.0, z0 + 7.4, WOOD, studs=True)
    for x, z in ((119.6, 44.6), (119.6, 47.8), (122.8, 44.6)):
        jar(h, x, y, z, 1.0)
    jar(h, 119.6, y + 3.4, 44.6, 0.8)
    hpanel(h, 128.0, y + 5.4, z0 + 1.0, 7.0, 5.0, "z+", LIME, decal="tulou_wine", d=0.16)
    lantern(h, 124.0, top - 1.0, 52.6, 1.1)
    lantern(h, 137.0, top - 1.0, 52.6, 1.1)
    hpanel(h, 125.0, y + 9.4, z1, 8.0, 2.0, "z+", CRIMSON, decal=say("WINE", CRIMSON, "#ffe08a", 4.0), d=0.3)


def _noodles(b, h: Half) -> None:
    """The noodle maker's: an open workshop under a flat roof, curtains of
    long rice noodles drying in front of it."""
    x0, x1, z0, z1, y = 158.0, 176.0, 73.0, 88.0, 36.0
    top = y + 11.0
    room_walls(b, h.r(x0, x1, z0, z1), 1.0, y, top - 1.0, EARTH, sides=("x-", "x+", "z+"),
               doors={h.inward: [(77.0, 84.0, y + 8.6)]})
    for x in (159.0, 167.0, 175.0):
        h.box(x, y + 5.0, z0 + 0.66, 1.2, 10.0, 1.2, WOOD)
    hbox(h, x0, x1, top - 1.0, top, z0, z1, PLANK, studs=True)
    _house(b, h, x0, x1, z0, z1, y, 11.0, EARTH, front="z-", kinds=("noodle", "noodle", "mum"), solid=False, seed=6,
           racks=False)
    table(h, 168.0, y, 83.0, 7.0, 3.6, WOOD_LIGHT)
    h.cyl(166.0, y + 3.1, 83.0, 2.4, 0.8, 2.4, RICEFLOUR)
    h.cyl(172.4, y + 1.2, 78.4, 3.2, 2.4, 3.2, WOOD)
    h.sphere(172.4, y + 2.6, 78.4, 2.8, 1.2, 2.8, RICEFLOUR, collide=False)
    b.rig("tulou_noodler", h.x(163.4), y, 78.6, yaw=math.pi, seed=h.sx)
    lantern(h, 167.0, top - 1.0, 80.0, 1.2)
    # curtains of noodles on frames in the lane west of it
    for z in (76.0, 83.0):
        yy = level_at(152.6, z)
        for dz in (-2.8, 2.8):
            h.box(152.6, yy + 3.6, z + dz, 0.5, 7.2, 0.5, BAMBOO_DARK)
        h.box(152.6, yy + 7.0, z, 0.4, 0.4, 6.4, BAMBOO_DARK, collide=False)
        for facing, d in (("in", -0.12), ("out", 0.12)):
            hpanel(h, 152.6 + d, yy + 4.4, z, 5.2, 5.0, facing, "#ffffff", decal="tulou_threads", alpha=-1.0)


# ============================================================ the square house
def _square(b, h: Half) -> None:
    """The Square House: the ring's little cousin, four walls round a court,
    a gallery over the arcade.  Where a team falls back to."""
    x0, x1, z0, z1, y = SQUARE
    t, up, top = 2.4, y + 10.0, y + 19.4
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    s0, s1 = h.xs(145.0, 153.0)
    n0, n1 = h.xs(154.6, 162.6)
    door = lambda a, c: [(a, c, y + 9.0)]                      # noqa: E731
    room_walls(b, h.r(x0, x1, z0, z1), t, y, up - 0.8, EARTH,
               doors={"z-": door(s0, s1), "z+": door(n0, n1), "x-": door(110.0, 118.0),
                      "x+": door(110.0, 118.0)})
    # the upper wall, windows to shoot from all round it
    lo, hi = h.xs(x0 + t, x1 - t)
    sill, head = up + 2.8, up + 6.6
    xs = [h.xs(a, a + 4.0) for a in (134.0, 147.0, 160.0)]
    for zz in (z0 + t / 2.0, z1 - t / 2.0):
        holed_wall(b, "x", zz, t, lo, hi, up - 0.8, top, EARTH, holes=[(a, c, sill, head) for a, c in xs])
    for xx in (x0 + t / 2.0, x1 - t / 2.0):
        holed_wall(b, "z", h.x(xx), t, z0, z1, up - 0.8, top, EARTH,
                   holes=[(a, a + 4.0, sill, head) for a in (101.0, 112.0, 123.0)])
    for a in (136.0, 149.0, 162.0):
        for zz, f in ((z0, "z-"), (z1, "z+")):
            for dy, w, hh in ((sill - 0.3, 5.2, 0.6), (head + 0.3, 5.2, 0.6)):
                hpanel(h, a, dy, zz, w, hh, f, WOOD_DARK, d=0.4)
    for a in (103.0, 114.0, 125.0):
        for xx, f in ((x0, "in"), (x1, "out")):
            for dy in (sill - 0.3, head + 0.3):
                hpanel(h, xx, dy, a, 5.2, 0.6, f, WOOD_DARK, d=0.4)
    # the skin of it: earth in lifts over a cobbled foot
    for a, c in ((x0, 145.0), (153.0, x1)):
        n = 2
        for i in range(n):
            xc = a + (i + 0.5) * (c - a) / n
            hpanel(h, xc, y + 2.0, z0, (c - a) / n, 4.0, "z-", COBBLE, decal="tulou_cobble", d=0.16)
            hpanel(h, xc, y + 6.8, z0, (c - a) / n, 5.4, "z-", EARTH, decal="tulou_earth")
    for zz in (103.0, 125.0):
        for xx, f in ((x0, "in"), (x1, "out")):
            hpanel(h, xx, y + 2.0, zz, 14.0, 4.0, f, COBBLE, decal="tulou_cobble", d=0.16)
            hpanel(h, xx, y + 6.8, zz, 14.0, 5.4, f, EARTH, decal="tulou_earth")
    # the arcade's posts, the gallery on them, its rail
    court = (139.4, 158.6, 105.0, 123.0)
    stair = (133.4, 153.4, 124.0, z1 - t)
    for q in carve((x0 + t, x1 - t, z0 + t, z1 - t), [court, stair]):
        hbox(h, q[0], q[1], up - 0.8, up, q[2], q[3], PLANK, studs=True)
    for x in (court[0], cx, court[1]):
        for z in (court[2], court[3]):
            h.box(x, (y + top) / 2.0, z, 1.2, top - y, 1.2, WOOD_DARK)
    for x in (court[0], court[1]):
        h.box(x, (y + top) / 2.0, cz, 1.2, top - y, 1.2, WOOD_DARK)
    for a, c in ((court[0] + 0.6, cx - 0.6), (cx + 0.6, court[1] - 0.6)):
        for zz, f, g in ((court[2], "z+", "z-"), (court[3], "z-", "z+")):
            hbox(h, a, c, up, up + 2.8, zz - 0.3, zz + 0.3, WOOD)
            hpanel(h, (a + c) / 2.0, up + 1.4, zz + (0.3 if f == "z+" else -0.3), c - a, 2.7, f, WOOD,
                   decal="tulou_beam")
            hpanel(h, (a + c) / 2.0, up - 0.9, zz + (0.6 if f == "z+" else -0.6), c - a + 1.2, 1.3, f, WOOD,
                   decal="tulou_beam")
    for a, c in ((court[2] + 0.6, cz - 0.6), (cz + 0.6, court[3] - 0.6)):
        for xx, f in ((court[0], 0.3), (court[1], -0.3)):
            hbox(h, xx - 0.3, xx + 0.3, up, up + 2.8, a, c, WOOD)
            hpanel(h, xx + f, up + 1.4, (a + c) / 2.0, c - a, 2.7, "out" if f > 0 else "in", WOOD,
                   decal="tulou_beam")
    h.flight_x(stair[0], stair[1], stair[2], stair[3], y, up, WOOD_LIGHT, fill=y, rise=1.25)
    hbox(h, stair[0], stair[1], up, up + 2.8, stair[2] - 0.6, stair[2], WOOD)
    # ceiling and roofs
    for q in carve((x0, x1, z0, z1), [court]):
        hbox(h, q[0], q[1], top, top + 0.6, q[2], q[3], WOOD_LIGHT)
    for za, zb in ((z0, court[2]), (court[3], z1)):
        gabled(b, h.r(x0, x1, za, zb), top + 0.6, 4.6, along="x", over=2.0, solid=3)
    for xa, xb in ((x0, court[0]), (court[1], x1)):
        gabled(b, h.r(xa, xb, z0 + 7.0, z1 - 7.0), top + 0.66, 4.34, along="z", over=2.0, solid=3, tails=False)
    # the pads, in the court
    for x in (cx - 5.4, cx + 5.4):
        for z in (cz - 4.4, cz + 4.4):
            b.outpost(h.team, h.x(x), y, z, h.yaw_in, size=5.6)
    # doors' papers and lamps, trays round the gallery, a loom upstairs
    hpanel(h, 149.0, y + 11.0, z0, 9.0, 2.2, "z-", CRIMSON, decal=say("SQUARE HOUSE", CRIMSON, "#ffe08a", 4.2), d=0.4)
    for x in (143.4, 154.6):
        lantern(h, x, y + 10.6, z0 - 1.4, 1.2)
        hbox(h, x - 0.2, x + 0.2, y + 10.4, y + 10.8, z0 - 1.6, z0, WOOD_DARK, collide=False)
    kinds = SIDE[h.team]["trays"]
    rack(h, 136.0, up + 8.0, z0, "z-", kinds[0:2], reach=6.4)
    rack(h, 162.0, up + 8.0, z0, "z-", kinds[2:4], reach=6.4)
    rack(h, x0, up + 8.0, 104.0, "in", kinds[4:6], reach=6.4)
    rack(h, x0, up + 8.0, 124.0, "in", kinds[1:3], reach=6.4)
    for x, z in ((132.6, 100.6), (165.4, 100.6), (165.4, 127.0)):
        basket(h, x, y, z, 3.0, kinds[int(x) % 8])
        basket(h, x, up, z, 3.0, kinds[int(z) % 8])
    for x, z in ((cx, 101.6), (134.8, cz), (163.4, cz), (cx, 126.0)):
        lantern(h, x, up - 0.8, z, 1.0)
        lantern(h, x, top, z, 1.0)
    # the television everybody comes to watch, and its aerial on a roof four
    # hundred years old
    h.box(166.0, up + 1.4, 114.0, 2.4, 2.8, 4.4, WOOD)
    h.box(166.0, up + 4.2, 114.0, 2.0, 2.8, 3.6, "#4a3a30")
    b.rig("tulou_tv", h.x(164.94), up + 4.3, 114.0, yaw=h.yaw_in, seed=h.sx)
    h.box(166.4, top + 9.6, 114.0, 0.3, 10.0, 0.3, "#9aa0a8", collide=False, material="metal")
    for k, w in enumerate((5.4, 4.4, 3.4, 2.4)):
        h.box(166.4, top + 14.0 - k * 1.1, 114.0, 0.16, 0.16, w, "#c8ccd2", collide=False, material="metal")


# ================================================================ tea house
def _tea(b, h: Half) -> None:
    """The tea house over its terraces: open on every side, a belvedere on
    its roof, rows of clipped tea all round.  The other place a team falls
    back to."""
    x0, x1, z0, z1, g = TEA_HOUSE
    y = g + 1.0
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    hbox(h, x0, x1, g, y, z0, z1, STONE_LIGHT, studs=True)
    hbox(h, x0 + 4.0, x1 - 4.0, y, y + 0.08, z0 + 3.0, z1 - 3.0, PLANK, collide=False)
    eave = y + 10.0
    posts = [(x, z) for x in (x0 + 5.0, cx - 5.0, cx + 5.0, x1 - 5.0) for z in (z0 + 4.0, z1 - 4.0)] + \
            [(x0 + 5.0, cz), (x1 - 5.0, cz)]
    for x, z in posts:
        h.box(x, y + 0.5, z, 2.0, 1.0, 2.0, STONE_DARK)
        h.box(x, (y + 1.0 + eave) / 2.0, z, 1.2, eave - y - 1.0, 1.2, CRIMSON)
    # lattice screens between some of them: cover, and somewhere to lean
    for a, c, z in ((x0 + 5.6, cx - 5.6, z0 + 4.0), (cx + 5.6, x1 - 5.6, z1 - 4.0), (x0 + 5.6, cx - 5.6, z1 - 4.0),
                    (cx + 5.6, x1 - 5.6, z0 + 4.0)):
        hbox(h, a, c, y, y + 2.8, z - 0.3, z + 0.3, WOOD)
        for f, d in (("z+", 0.3), ("z-", -0.3)):
            hpanel(h, (a + c) / 2.0, y + 1.4, z + d, c - a, 2.7, f, WOOD, decal="tulou_beam")
    hbox(h, x0 + 4.4, x1 - 4.4, eave - 0.6, eave, z0 + 3.4, z1 - 3.4, WOOD_LIGHT)
    hipped(b, h.x(cx), cz, 19.4, 15.6, eave, 3.2, 5.4, flick=1.0)
    up = eave + 3.2
    # the belvedere: a floor on the roof, rails, eight thin posts, a hat
    hbox(h, cx - 13.6, cx + 13.6, up - 0.06, up + 0.4, cz - 9.8, cz + 9.8, PLANK, studs=True)
    up += 0.4
    for x in (cx - 13.0, cx - 4.4, cx + 4.4, cx + 13.0):
        for z in (cz - 9.2, cz + 9.2):
            h.box(x, up + 4.4, z, 0.8, 8.8, 0.8, CRIMSON)
    gate = (cx - 9.4, cx - 3.4)
    for a, c, z in ((cx - 13.0, cx + 13.0, cz + 9.2), (cx - 13.0, gate[0], cz - 9.2), (gate[1], cx + 13.0, cz - 9.2)):
        hbox(h, a, c, up, up + 2.7, z - 0.25, z + 0.25, WOOD)
    for x in (cx - 13.0, cx + 13.0):
        hbox(h, x - 0.25, x + 0.25, up, up + 2.7, cz - 8.8, cz + 8.8, WOOD)
    hipped(b, h.x(cx), cz, 15.6, 11.8, up + 8.8, 4.8, 8.4, flick=1.1)
    h.box(cx, up + 14.2, cz, 14.0, 1.2, 1.4, LIME)
    # the stair to it, up the outside
    zs = z0 - 5.8
    h.flight_x(x1 + 6.0, cx - 3.4, zs, z0 - 0.2, g, up, STONE, fill=g - 1.0, rise=1.3, studs=True)
    hbox(h, gate[0], gate[1], up - 0.8, up, zs, z0 - 0.2, PLANK, studs=True)
    hbox(h, gate[0], gate[1], up - 0.8, up, z0 - 0.2, cz - 9.8, PLANK, studs=True)
    for x, z in ((gate[0] + 0.6, zs + 0.6), (gate[0] + 0.6, z0 - 0.8)):
        h.box(x, (g + up - 0.8) / 2.0, z, 1.0, up - 0.8 - g, 1.0, WOOD_DARK)
    for x in (cx - 6.6, cx + 6.6):
        for z in (cz - 4.6, cz + 4.6):
            b.outpost(h.team, h.x(x), y, z, h.yaw_in, size=5.6)
    # tea things
    table(h, cx, y, cz, 4.0, 4.0, WOOD)
    h.cyl(cx, y + 3.2, cz, 1.6, 1.0, 1.6, "#4a7ac8")
    b.rig("tulou_steam", h.x(cx), y + 4.2, cz, n=3, s=0.5, seed=2.0)
    for x, z in ((x0 + 3.0, z0 + 2.0), (x1 - 2.4, z1 - 2.4), (x1 - 2.6, z0 + 6.0)):
        basket(h, x, y, z, 3.2, "bean")
    for k in range(4):
        tray(h, x0 + 2.6, y, z0 + 9.0 + k * 5.2, 4.6, "bean")
    for x in (cx - 9.6, cx, cx + 9.6):
        lantern(h, x, eave - 0.6, cz + 8.0, 1.2)
        lantern(h, x, up + 8.8, cz, 1.0, LAMP)
    hpanel(h, x0 + 4.4, eave - 0.9, cz, 11.0, 2.2, "in", CRIMSON, decal=say("CLOUD TEA", CRIMSON, "#ffe08a", 5.0), d=0.3)
    # the rows of tea: hedges clipped round, gaps to run through
    rng = random.Random(0x7EA)
    for x in list(range(101, 116, 5)) + list(range(168, 194, 5)):
        for z in range(-132, -76, 8):
            if rng.random() < 0.2 or (x < 116 and -109.0 < z < -98.0) or (x > 164 and -108 < z < -98):
                continue
            yy = level_at(x + 0.5, z)
            if abs(level_at(x + 0.5, z - 3.0) - yy) > 0.1 or abs(level_at(x + 0.5, z + 3.0) - yy) > 0.1:
                continue
            wrap(hbox(h, x - 1.2, x + 1.4, yy, yy + 2.3, z - 3.2, z + 3.2, TEA, decal="tulou_leaves"))
            wrap(hbox(h, x - 0.8, x + 1.0, yy + 2.3, yy + 2.72, z - 2.9, z + 2.9, "#6cb844", decal="tulou_leaves",
                      collide=False))
    b.rig("tulou_pickers", h.x(106.0), level_at(107.5, -88.0), -88.0, n=2, seed=h.sx, yaw=h.yaw_out)


# =================================================================== the plaza
def _plaza(b, h: Half) -> None:
    """The bridgehead: paving, two persimmons in their beds, the village's
    only truck, baskets waiting to be carried up."""
    y = RIM
    for i, (x0, x1) in enumerate(((78.6, 86.6), (86.8, 94.8))):
        for z0, z1 in ((-6.0, -0.1), (0.1, 6.0)):
            wrap(hbox(h, x0, x1, y, y + 0.08, z0, z1, STONE_LIGHT, collide=False, decal="tulou_paving"))
    for s in (-1, 1):
        x, z = 88.0, s * 22.0
        h.box(x, y + 0.8, z, 9.0, 1.6, 9.0, STONE, studs=True)
        h.box(x, y + 1.66, z, 7.4, 0.16, 7.4, "#7a5a34", collide=False)
        fruit_tree(h, x, y + 1.6, z, 1.15)
        hbox(h, 82.0, 83.4, y, y + 1.6, *sorted((s * 18.0, s * 26.0)), WOOD, studs=True)
        jar(h, 95.4, y, s * 18.4, 1.1)
        jar(h, 95.8, y, s * 21.8, 0.9)
    _truck(b, h, 66.0, y, -26.0, SIDE[h.team]["trays"][0])
    basket(h, 56.0, y, -20.6, 3.4, "corn")
    basket(h, 59.6, y, -20.0, 3.0, "bean")
    basket(h, 57.4, y + 0.0, -24.4, 3.0, "persimmon")
    for k in range(3):
        h.box(76.0, y + 1.4 + 0.0, -20.4 - k * 4.2, 3.0, 2.8, 3.0, (WOOD_LIGHT, PLANK)[k % 2], studs=True)
    # the notice board: what there is to be done today
    for z in (25.6, 32.4):
        h.box(82.0, y + 3.8, z, 0.6, 7.6, 0.6, WOOD_DARK)
    h.box(82.0, y + 5.2, 29.0, 0.4, 4.4, 7.0, WOOD)
    for f, dx in (("in", -0.2), ("out", 0.2)):
        hpanel(h, 82.0 + dx, y + 5.2, 29.0, 6.4, 4.0, f, LIME, decal="tulou_notices")
    gabled(b, h.r(80.8, 83.2, 25.2, 32.8), y + 7.6, 1.2, along="z", over=0.8, solid=1, tails=False)
    # fish drying by the stair to the mill
    for x in (60.0, 66.0, 72.0):
        h.box(x, y + 3.2, 31.0, 0.4, 6.4, 0.4, BAMBOO_DARK)
    hbox(h, 60.0, 72.0, y + 5.7, y + 6.0, 30.85, 31.15, BAMBOO, collide=False)
    for k in range(8):
        h.box(61.0 + k * 1.4, y + 4.96, 31.0, 0.6, 1.5, 0.24, ("#c8d4dc", "#aab8c4")[k % 2], collide=False)
    hbox(h, 58.6, 61.4, y, y + 2.6, 25.6, 28.4, WOOD_LIGHT, studs=True)
    # the rail round the stair down to the mill
    hbox(h, 48.0, 61.0, y, y + 2.6, 23.0, 23.6, STONE)
    for s in (-1, 1):
        b.rig("tulou_crackers", h.x(84.4), LOFT - 0.6, s * 9.6, h=9.0, team=h.team, seed=4.0 + s)


def _truck(b, h: Half, x, y, z, kind) -> None:
    """A three-wheeled farm truck, blue on one side and red on the other,
    with half a hillside in the back."""
    c = "#2a6ad0" if h.team == "red" else "#d83a28"
    colour, _d = TRAYS[kind]
    h.box(x + 1.6, y + 2.2, z, 8.4, 0.8, 5.0, "#3a3e46", studs=True)
    h.box(x + 1.6, y + 3.5, z, 8.4, 1.8, 5.0, c)
    wrap(h.box(x + 1.6, y + 4.9, z, 7.6, 1.2, 4.2, colour, decal="tulou_heap", collide=False))
    h.box(x + 1.6, y + 4.7, z, 7.6, 0.8, 4.2, colour)
    h.box(x - 4.8, y + 3.5, z, 3.6, 4.6, 4.4, c)
    h.box(x - 6.0, y + 5.0, z, 1.3, 1.5, 3.6, "#bfe4f2", collide=False)
    h.box(x - 4.8, y + 6.0, z, 4.2, 0.5, 4.8, c)
    h.box(x - 6.9, y + 2.0, z, 0.8, 1.2, 1.4, "#d8dce0", collide=False, material="metal")
    for dz in (-1.3, 1.3):
        h.box(x - 6.7, y + 3.2, z + dz, 0.3, 0.9, 0.9, "#fff2c0", collide=False, material="neon")
    for dx, dz in ((-5.0, 0.0), (3.6, 2.5), (3.6, -2.5)):
        h.cyl(x + dx, y + 1.3, z + dz, 2.6, 0.9, 2.6, "#26282c", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    h.box(x + 1.0, y + 0.9, z, 9.0, 1.8, 3.0, "#26282c", alpha=0.0)


# ======================================================== behind the great ring
def _behind(b, h: Half) -> None:
    """Up behind the ring: the stairs to its roof, and the little shrine to
    the god of this particular hill, who gets first pick of everything."""
    y = ROOF_EAVE + 0.5
    for s in (-1, 1):
        zz = lambda a, c: sorted((s * a, s * c))       # noqa: E731
        hbox(h, 277.4, 298.0, y - 0.8, y, *zz(36.0, 43.0), PLANK, studs=True)
        for a, c, x0, x1 in ((36.0, 36.5, 279.0, 298.0), (42.5, 43.0, 279.0, 291.0), (36.5, 43.0, 297.5, 298.0)):
            fence(h, x0, x1, *zz(a, c), y, 2.7)
        low = level_at(294.5, s * 62.0)
        n = int(math.ceil((y - low) / 1.25))
        run = 2.1
        for i in range(n):
            top = y - (y - low) * (i + 1) / n
            if top <= low + 0.02:
                break
            hbox(h, 291.0, 298.0, top - 1.0, top, *zz(43.0 + run * i, 43.0 + run * (i + 1)), WOOD_LIGHT,
                 studs=True)
        for x in (291.8, 297.2):
            for z in (37.0, 42.4):
                base = level_at(x, s * z)
                h.box(x, (base + y - 0.8) / 2.0, s * z, 1.2, y - 0.8 - base, 1.2, WOOD_DARK)
            z = 43.0 + run * n * 0.5
            base = level_at(x, s * z)
            top = y - (y - low) * 0.5 - 1.6
            if top - base > 1.0:
                h.box(x, (base + top) / 2.0, s * z, 1.2, top - base, 1.2, WOOD_DARK)
        lantern(h, 297.6, y + 6.4, s * 42.6, 1.0)
        h.box(297.6, y + 3.2, s * 42.6, 0.5, 6.4, 0.5, WOOD_DARK)
        # firewood along the ring's back, and a persimmon each side of the path
        for x, z in ((294.0, 14.0), (299.0, 21.0)):
            yy = level_at(x, s * z)
            h.box(x, yy + 1.4, s * z, 3.0, 2.8, 6.0, "#a8744a", studs=True)
        fruit_tree(h, 305.0, level_at(305.0, s * 13.0), s * 13.0, 1.0)
    # the shrine
    x, yy = 306.0, level_at(306.0, 0.0)
    h.box(x, yy + 0.5, 0.0, 7.0, 1.0, 7.0, STONE, studs=True)
    h.box(x + 1.0, yy + 3.2, 0.0, 3.4, 4.4, 4.0, CRIMSON)
    hpanel(h, x - 0.7, yy + 3.2, 0.0, 3.4, 3.8, "in", CRIMSON, decal="tulou_altar", d=0.2)
    gabled(b, h.r(x - 1.0, x + 3.0, -2.6, 2.6), yy + 5.4, 2.0, along="z", over=1.2, solid=1)
    h.box(x - 2.0, yy + 1.6, 0.0, 1.6, 1.2, 1.6, GILT)
    for k in range(3):
        h.box(x - 2.0 + (k - 1) * 0.4, yy + 2.8, (k - 1) * 0.3, 0.1, 1.4, 0.1, CRIMSON, collide=False)
    b.rig("tulou_steam", h.x(x - 2.0), yy + 3.4, 0.0, n=3, s=0.45, seed=6.0)
    basket(h, x - 2.0, yy + 1.0, -2.6, 1.8, "persimmon")


# ===================================================================== fields
def curtain(h: Half, x, y, z, w=10.0, along="x", hgt=9.0) -> None:
    """A frame of peeled persimmons hung on strings to dry: an orange
    curtain you can see your enemy's feet through."""
    for d in (-w / 2.0, w / 2.0):
        h.box(x + (d if along == "x" else 0.0), y + hgt / 2.0, z + (d if along == "z" else 0.0), 0.6, hgt, 0.6,
              BAMBOO_DARK)
    w2 = w + 1.4
    h.box(x, y + hgt - 0.3, z, w2 if along == "x" else 0.5, 0.5, 0.5 if along == "x" else w2, BAMBOO, collide=False)
    for d in (-0.34, 0.34):
        if along == "x":
            part = h.box(x, y + hgt * 0.56, z + d, w - 0.7, hgt * 0.74, 0.06, "#ffffff", decal="tulou_curtain",
                         alpha=-1.0, collide=False)
        else:
            part = h.box(x + d, y + hgt * 0.56, z, 0.06, hgt * 0.74, w - 0.7, "#ffffff", decal="tulou_curtain",
                         alpha=-1.0, collide=False)
        wrap(part)


def _threshing(b, h: Half) -> None:
    """The threshing floor: a great stone round with this week's rice on it,
    racks of sheaves, the winnowing machine, children with a kite."""
    x0, x1, z0, z1, y = THRESH
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for r, top, c in ((20.0, 0.06, STONE_DARK), (18.8, 0.12, STONE_LIGHT), (12.0, 0.17, STRAW), (3.0, 0.22, STONE)):
        h.cyl(cx, y + top - 0.1, cz, r * 2.0, 0.2, r * 2.0, c, collide=False)
    # heaps of grain, the roller, the machine
    for x, z, w in ((cx - 9.0, cz + 6.0, 9.0), (cx + 8.0, cz - 8.0, 7.6), (cx + 10.0, cz + 9.0, 8.0)):
        wrap(h.cone(x, y + w * 0.24, z, w, w * 0.48, w, "#ffcf3a", decal="tulou_heap"))
    h.cyl(cx - 7.0, y + 1.3, cz - 8.0, 2.6, 5.0, 2.6, STONE_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    h.box(cx - 7.0, y + 1.1, cz - 8.0, 2.2, 2.2, 5.0, STONE_DARK, alpha=0.0)
    mx, mz = cx - 16.0, cz + 15.0
    h.box(mx, y + 3.4, mz, 9.0, 3.6, 3.6, WOOD, studs=True)
    h.cyl(mx + 3.0, y + 3.6, mz, 5.4, 3.7, 5.4, WOOD_LIGHT, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    h.box(mx - 1.6, y + 6.4, mz, 4.4, 2.4, 3.4, WOOD_LIGHT)
    for dx in (-3.8, 3.8):
        for dz in (-1.3, 1.3):
            h.box(mx + dx, y + 0.8, mz + dz, 0.6, 1.6, 0.6, WOOD_DARK)
    b.rig("tulou_winnow", h.x(mx), y, mz, seed=h.sx, yaw=0.0 if h.sx < 0 else math.pi)
    # racks of sheaves round the rim: walls of straw to dodge between
    for x, z, along in ((x0 + 3.0, cz - 8.0, "z"), (x0 + 3.0, cz + 8.0, "z"), (cx - 8.0, z0 + 2.4, "x"),
                        (cx + 9.0, z0 + 2.4, "x"), (x1 - 2.4, cz + 2.0, "z")):
        w, d = (1.2, 10.0) if along == "z" else (10.0, 1.2)
        wrap(h.box(x, y + 4.0, z, w, 5.0, d, STRAW, decal="tulou_straw"))
        for k in (-1, 0, 1):
            h.box(x + (k * 4.8 if along == "x" else 0.0), y + 3.8, z + (k * 4.8 if along == "z" else 0.0), 0.6, 7.6,
                  0.6, BAMBOO_DARK, collide=k != 0)
    for x, z in ((x1 + 1.0, z0 + 6.0), (x1 - 4.0, z1 - 3.0), (x1 - 9.0, z1 + 0.6), (x0 + 6.0, z0 + 3.0)):
        stook(h, x, y, z, 1.1)
    for x, z, along in ((x1 + 3.0, cz - 12.0, "z"), (cx + 2.0, z1 + 2.4, "x"), (cx - 12.0, z1 + 2.4, "x")):
        curtain(h, x, y, z, 10.0, along)
    b.rig("tulou_rakers", h.x(cx), y + 0.2, cz, n=3, r=9.0, seed=h.sx)
    b.rig("tulou_kite", h.x(cx + 16.0), y, cz + 14.0, seed=h.sx, colour=h.colour)


def _dye_yard(b, h: Half) -> None:
    """The dye yard -- on red's side the chili yard: vats, and a forest of
    long cloths hung up to dry that you can lose anybody in."""
    side = SIDE[h.team]
    (x0, x1, z0, z1, y), (ux0, ux1, uz0, uz1, uy) = DYE
    vat = ("#1c3c9a", "#3a78f0", "#5ac8e8", INDIGO_DARK) if h.team == "blue" else (CHILI, "#ff9a2a", "#c81e14", "#ffc420")
    for k, (x, z) in enumerate(((204.6, -96.6), (212.0, -96.6), (204.6, -104.0), (212.0, -104.0), (225.0, -97.0),
                                (225.0, -104.6))):
        h.cyl(x, y + 1.5, z, 6.0, 3.0, 6.0, WOOD, studs=True)
        h.cyl(x, y + 2.96, z, 5.2, 0.16, 5.2, vat[k % 4], collide=False)
        h.cyl(x, y + 0.6, z, 6.1, 0.4, 6.1, WOOD_DARK, collide=False)
        h.cyl(x, y + 2.3, z, 6.1, 0.4, 6.1, WOOD_DARK, collide=False)
    b.rig("tulou_stirrer", h.x(208.4), y, -100.4, seed=h.sx, r=3.0)
    # the frames, in rows with a stride between: the cloth is all theirs
    frames = [(x, z, y) for z in (-112.0, -119.6, -127.2, -134.8) for x in (206.0, 217.0, 228.0)] + \
             [(x, z, uy) for x in (252.0, 262.4) for z in (-103.4, -113.8, -124.2, -134.6)]
    for k, (x, z, yy) in enumerate(frames):
        lower = yy == y
        w = 8.6
        for d in (-w / 2.0, w / 2.0):
            h.box(x + (d if lower else 0.0), yy + 5.6, z + (0.0 if lower else d), 0.6, 11.2, 0.6, BAMBOO_DARK)
        h.box(x, yy + 10.9, z, w + 1.4 if lower else 0.4, 0.4, 0.4 if lower else w + 1.4, BAMBOO, collide=False)
        c = (side["cloth"], side["cloth2"], side["cloth"], GILT if h.team == "red" else "#7ab8ff")[k % 4]
        b.rig("tulou_cloth", h.x(x), yy + 10.7, z, yaw=0.0 if lower else math.pi / 2.0, w=w - 1.0, h=9.6, c=c,
              pattern=1 if k % 3 == 0 else 0, seed=k * 1.7 + h.sx)
    # long strips laid out on the grass between
    for k, x in enumerate((210.0, 221.0)):
        wrap(hbox(h, x - 1.4, x + 1.4, y, y + 0.14, -141.0, -137.6, (side["cloth2"], side["cloth"])[k % 2],
                  collide=False, decal="tulou_batik"))
    # the shed: wood for the fires, paddles, finished bolts
    for x in (247.6, 256.4):
        h.box(x, uy + 4.0, -95.0, 0.9, 8.0, 0.9, WOOD_DARK)
    hbox(h, 247.0, 257.0, uy, uy + 7.0, -92.6, -92.0, WOOD)
    gabled(b, h.r(246.6, 257.4, -96.0, -91.8), uy + 8.0, 2.4, along="x", over=1.4, solid=2, tails=False)
    for k in range(4):
        h.cyl(249.0 + k * 1.9, uy + 1.2, -93.6, 1.7, 2.4, 1.7, (side["cloth"], side["cloth2"])[k % 2])


def _paddy(b, h: Half) -> None:
    """The buffalo's paddy: one long terrace under the plough, bundles of
    seedlings on the bank, and the buffalo who has decided to stop here."""
    x0, x1, z0, z1, y = PADDY
    b.rig("tulou_plough", h.x((x0 + x1) / 2.0), y + 0.1, (z0 + z1) / 2.0, a=16.0, d=8.0, seed=h.sx)
    hbox(h, x0 - 1.0, x1 + 1.0, y, y + 1.0, z1 + 0.0, z1 + 1.0, BUND[0], studs=True)
    for k in range(5):
        x = x0 + 5.0 + k * 9.0
        h.cyl(x, y + 1.7, z1 + 0.5, 1.3, 1.4, 1.3, GREEN[k % 2])
        h.cone(x, y + 2.8, z1 + 0.5, 2.2, 1.6, 2.2, GREEN[0], collide=False, r=[math.pi, 0.0, 0.0])
    # a hut on the corner to keep the rain off
    hx, hz = 176.0, -154.0
    hy = level_at(hx, hz)
    for dx in (-3.4, 3.4):
        for dz in (-2.8, 2.8):
            h.box(hx + dx, hy + 3.8, hz + dz, 0.8, 7.6, 0.8, WOOD_DARK)
    gabled(b, h.r(hx - 4.0, hx + 4.0, hz - 3.4, hz + 3.4), hy + 7.6, 2.8, along="x", over=1.8, solid=2, tails=False,
           colour="#c8a050", ridge="#a88040")
    hbox(h, hx - 3.0, hx + 3.0, hy, hy + 1.6, hz + 1.6, hz + 3.2, WOOD, studs=True)
    b.rig("tulou_buffalo", h.x(147.0), level_at(147.0, -146.0), -146.0, seed=h.sx)
    # the scarecrow, dressed as last year's headman
    sx, sz = 192.0, -170.0
    sy = level_at(sx, sz)
    h.box(sx, sy + 3.0, sz, 0.4, 6.0, 0.4, WOOD_DARK)
    h.box(sx, sy + 4.2, sz, 0.4, 0.4, 5.0, WOOD_DARK)
    h.box(sx, sy + 3.9, sz, 0.9, 2.4, 2.2, CRIMSON)
    h.sphere(sx, sy + 6.2, sz, 1.5, 1.5, 1.5, STRAW, collide=False)
    h.cone(sx, sy + 7.3, sz, 3.4, 1.2, 3.4, "#c89a3a", collide=False)


def _grove(b, h: Half) -> None:
    """The bamboo grove, a path winding through, and in the middle of it the
    clearing where the trays are made."""
    x0, x1, z0, z1 = GROVE
    rng = random.Random(0xBA3B)
    hx, hz = 88.0, -154.0
    n = 0
    spots: List[Tuple[float, float]] = []
    while n < 330 and len(spots) < 56:
        x, z = rng.uniform(x0 + 1.0, x1 - 1.0), rng.uniform(z0 + 1.0, z1 - 1.0)
        n += 1
        path = -154.0 + 9.0 * math.sin((x - 60.0) * 0.085)
        if abs(z - path) < 4.6 or math.hypot(x - hx, z - hz) < 11.0:
            continue
        if any(math.hypot(x - a, z - c) < 4.2 for a, c in spots):
            continue
        spots.append((x, z))
        bamboo(h, x, level_at(x, z), z, rng.uniform(0.85, 1.25))
    y = level_at(hx, hz)
    # the tray-maker: a lean-to, a bench of splits, stacks of trays with
    # nothing in them yet
    for dx in (-4.6, 4.6):
        for dz, hh in ((-3.6, 7.6), (3.6, 9.4)):
            yy = level_at(hx + dx, hz + dz)
            h.box(hx + dx, yy + (y - yy + hh) / 2.0, hz + dz, 0.8, y - yy + hh, 0.8, BAMBOO_DARK)
    wrap(h.box(hx, y + 8.7, hz, 12.0, 0.4, 9.4, "#c8a050", collide=False, r=[-0.24, 0.0, 0.0], decal="tulou_straw"))
    hbox(h, hx - 3.6, hx + 3.6, y, y + 2.2, hz + 1.8, hz + 3.6, WOOD, studs=True)
    for k in range(7):
        wrap(h.cyl(hx - 7.4 + (k % 2) * 0.3, level_at(hx - 7.4, hz) + 0.3 + k * 0.44, hz - 1.0, 5.4, 0.42, 5.4, PLANK,
                   decal="tulou_weave", collide=False))
    h.box(hx - 7.3, level_at(hx - 7.4, hz) + 1.7, hz - 1.0, 5.0, 3.4, 5.0, PLANK, alpha=0.0)
    b.rig("tulou_weaver", h.x(hx), y, hz - 0.8, yaw=h.yaw_in, seed=h.sx)
    # the wishing tree by the moon bridge, tied all over with red
    tx, tz = 57.0, -174.0
    broad_tree(h, tx, level_at(tx, tz), tz, 0.9, "#4a9a3a")
    b.rig("tulou_ribbons", h.x(tx), level_at(tx, tz) + 10.0, tz, r=6.2, n=16, seed=h.sx)


def _orchard(b, h: Half) -> None:
    """The persimmon orchard above the threshing floor: ladders up the
    trees, baskets under them, somebody always one branch too far out."""
    rng = random.Random(0x0AC4)
    k = 0
    for x in range(184, 306, 15):
        for z in (162, 176, 191):
            xx, zz = x + rng.uniform(-3.0, 3.0), z + rng.uniform(-3.0, 3.0)
            y = level_at(xx, zz)
            fruit_tree(h, xx, y, zz, rng.uniform(0.85, 1.15), bare=k % 4 == 3)
            if k % 3 == 0:
                basket(h, xx + 3.6, level_at(xx + 3.6, zz + 2.0), zz + 2.0, 2.8, "persimmon")
            if k % 5 == 2:
                b.rig("tulou_ladder", h.x(xx - 2.4), level_at(xx - 2.4, zz), zz, yaw=h.yaw_out, seed=k + h.sx)
            k += 1
    # frames of them drying, wherever a terrace runs straight for long enough
    hung = 0
    for z in (169.0, 183.5, 198.0):
        for x in range(190, 304, 6):
            y = level_at(x, z)
            if hung < 7 and (x * 7 + int(z)) % 5 < 2 and all(level_at(x + dx, z + dz) == y for dx in (-1.5, 1.5)
                                                              for dz in (-4.8, 0.0, 4.8)):
                curtain(h, float(x), y, z, 9.0, "z", 8.4)
                hung += 1


def _riverside(b, h: Half) -> None:
    """The flat by the river: the duck pond, kitchen gardens, a stone mill,
    haystacks, the pavilion on the knoll that looks at the fall."""
    # the duck pond
    px, pz, pr, y = 62.0, 80.0, 9.0, level_at(62.0, 80.0)
    for i in range(6):
        za, zb = pz - pr + 3.0 * i, pz - pr + 3.0 * (i + 1)
        reach = math.sqrt(pr * pr - ((za + zb) / 2.0 - pz) ** 2)
        hbox(h, px - reach, px + reach, y, y + 0.06, za, zb, "#2a7a62", collide=False)
        hbox(h, px - reach, px + reach, y + 0.16, y + 0.38, za, zb, "#5cc8b8", collide=False, material="glass",
             alpha=0.75)
        for x0, x1 in ((px - reach - 1.4, px - reach), (px + reach, px + reach + 1.4)):
            hbox(h, x0, x1, y, y + 0.9, za, zb, STONE, studs=True)
    for za, zb in ((pz - pr - 1.0, pz - pr), (pz + pr, pz + pr + 1.0)):
        hbox(h, px - 5.4, px + 5.4, y, y + 0.9, za, zb, STONE, studs=True)
    b.rig("tulou_ducks", h.x(px), y + 0.36, pz, r=6.4, n=7, seed=h.sx)
    # gardens: canes, a fence, a wheelbarrow of cabbages
    for x in range(70, 96, 6):
        yy = level_at(x, 104.0)
        h.box(float(x), yy + 1.4, 103.0, 0.4, 2.8, 0.4, BAMBOO_DARK)
    for x, z in ((68.0, 96.0), (80.0, 96.0), (92.0, 96.0), (72.0, -72.0), (90.0, -72.0)):
        yy = level_at(x, z)
        for d in (-1.6, 1.6):
            h.box(x + d * 0.6, yy + 2.8, z, 0.24, 6.0, 0.24, BAMBOO, collide=False, r=[0.0, 0.0, d * 0.13])
        h.box(x, yy + 4.6, z, 0.2, 0.2, 8.0, BAMBOO_DARK, collide=False)
        for dz in (-3.0, 0.0, 3.0):
            wrap(h.box(x, yy + 2.6, z + dz, 1.0, 3.8, 1.8, "#5cb038", decal="tulou_leaves"))
    # haystacks and a hand mill
    for x, z, s in ((84.0, 126.0, 1.5), (92.0, 134.0, 1.2), (60.0, 132.0, 1.3), (84.0, -88.0, 1.4), (62.0, -92.0, 1.2),
                    (92.0, -112.0, 1.3), (110.0, 150.0, 1.3), (106.0, 128.0, 1.1)):
        yy = level_at(x, z)
        wrap(h.cyl(x, yy + 1.9 * s, z, 6.0 * s, 3.8 * s, 6.0 * s, STRAW, decal="tulou_straw"))
        wrap(h.cone(x, yy + 5.0 * s, z, 6.8 * s, 2.6 * s, 6.8 * s, "#e0bc4c", decal="tulou_straw", collide=False))
    h.cyl(70.0, level_at(70.0, -40.0) + 1.2, -40.0, 5.4, 2.4, 5.4, STONE, studs=True)
    h.cyl(70.0, level_at(70.0, -40.0) + 2.9, -40.0, 3.8, 1.0, 3.8, STONE_DARK)
    # the drying yards: trestles the length of a cart, a tray to every stride
    kinds = SIDE[h.team]["trays"]
    for k, (x, z) in enumerate(((58.6, -70.0), (58.6, -77.0), (58.6, -84.0), (72.6, -98.6), (84.0, -98.6),
                                (62.0, 98.0), (62.0, 104.6), (92.0, 118.0), (92.0, 109.0))):
        yy = level_at(x, z)
        hbox(h, x - 5.4, x + 5.4, yy + 2.1, yy + 2.5, z - 1.7, z + 1.7, WOOD_LIGHT, studs=True)
        for dx in (-4.4, 0.0, 4.4):
            h.box(x + dx, yy + 1.05, z, 0.6, 2.1, 2.8, WOOD_DARK)
        for j in range(3):
            tray(h, x - 3.6 + j * 3.6, yy + 2.5, z, 3.4, kinds[(k * 3 + j) % 8])
    # paths: from the footbridge to the village, from the weir up to the tea
    for x0, x1, z0, z1 in ((66.0, 104.0, 111.0, 115.0), (69.0, 98.0, -106.6, -102.6), (64.0, 68.0, 46.0, 47.9),
                           (70.0, 74.0, 38.9 + 1.2, 48.0 - 0.1)):
        n = max(1, int(round(max(x1 - x0, z1 - z0) / 6.0)))
        for i in range(n):
            a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            e, f = (z0, z1) if x1 - x0 > z1 - z0 else (z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n)
            if x1 - x0 <= z1 - z0:
                a, c = x0, x1
            lv = {level_at(px, pz) for px in (a + 0.3, (a + c) / 2.0, c - 0.3) for pz in (e + 0.3, f - 0.3)}
            if len(lv) == 1:
                yy = lv.pop()
                wrap(hbox(h, a + 0.05, c - 0.05, yy, yy + 0.07, e, f, STONE_LIGHT, collide=False,
                          decal="tulou_paving"))
    # the duck-keeper's hut
    _hut(b, h, 84.0, 112.0, 13.0, 11.0, EARTH)
    _hut(b, h, 80.0, -118.0, 12.0, 11.0, LIME)
    # a fence along the rim, with holes in it, and the lamp posts of the walk
    for z in list(range(-96, -40, 14)) + list(range(46, 104, 14)) + [126, 138]:
        if abs(z) < 34:
            continue
        fence(h, 48.6, 49.2, float(z), float(z) + 8.0, RIM)
    for z in (-86.0, -44.0, 50.0, 92.0, 136.0):
        yy = level_at(54.0, z)
        h.box(54.0, yy + 5.0, z, 0.7, 10.0, 0.7, WOOD_DARK)
        h.box(52.8, yy + 9.6, z, 3.0, 0.4, 0.4, WOOD_DARK, collide=False)
        lantern(h, 51.8, yy + 9.4, z, 1.1)
    # the pavilion on the knoll
    kx, kz = 76.0, 160.0
    ky = level_at(kx, kz)
    hbox(h, kx - 6.0, kx + 6.0, ky - 2.0, ky + 1.0, kz - 6.0, kz + 6.0, STONE_LIGHT, studs=True)
    for dx in (-5.0, 5.0):
        for dz in (-5.0, 5.0):
            h.box(kx + dx, ky + 5.6, kz + dz, 1.0, 9.2, 1.0, CRIMSON)
    for a, c, e, f in ((-4.4, 4.4, 4.6, 5.4), (-4.4, 4.4, -5.4, -4.6)):
        hbox(h, kx + a, kx + c, ky + 1.0, ky + 2.4, kz + e, kz + f, WOOD, studs=True)
    hipped(b, h.x(kx), kz, 7.6, 7.6, ky + 10.2, 4.6, 6.6, flick=0.9)
    finial(b, h.x(kx), ky + 14.6, kz, 0.6)
    lantern(h, kx, ky + 10.2, kz, 1.2)
    # trees where there would only be grass
    for x, z, s in ((58.0, 128.0, 0.9), (94.0, 148.0, 0.8), (90.0, 180.0, 0.9), (62.0, 186.0, 0.8), (64.0, -43.0, 0.8),
                    (90.0, -43.0, 0.7), (60.0, -126.0, 0.8), (118.0, 142.0, 0.8), (112.0, 176.0, 0.9)):
        broad_tree(h, x, level_at(x, z), z, s, ("#4aa83a", "#6ab43a", "#e08a2a", "#3f9a3a")[int(x + z) % 4])


def _hut(b, h: Half, x, z, w, d, c) -> None:
    """A farm shed, open toward the river: straw, tools, a hen or two."""
    y = level_at(x, z)
    x0, x1, z0, z1 = x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0
    a, e = z - 3.4, z + 3.4
    room_walls(b, h.r(x0, x1, z0, z1), 0.9, y, y + 9.0, c, doors={h.inward: [(a, e, y + 8.0)],
                                                                 h.outward: [(a, e, y + 8.0)]})
    hbox(h, x0, x1, y + 9.0, y + 9.5, z0, z1, WOOD_LIGHT)
    gabled(b, h.r(x0, x1, z0, z1), y + 9.5, 3.6, along="z", over=2.0, solid=2, ends=c)
    for zz, f in ((z0, "z-"), (z1, "z+")):
        hpanel(h, x, y + 1.5, zz, w, 3.0, f, COBBLE, decal="tulou_cobble", d=0.14)
        hpanel(h, x, y + 6.0, zz, 4.4, 3.6, f, LIME, decal="tulou_lattice")
    wrap(h.box(x1 - 2.6, y + 1.5, z1 - 2.2, 3.4, 3.0, 2.6, STRAW, decal="tulou_straw"))
    basket(h, x0 + 2.6, y, z0 + 2.4, 2.6, "bean")
    lantern(h, x, y + 9.0, z, 1.0)
    b.rig("tulou_hens", h.x(x0 - 5.0), y, z + 2.0, n=4, r=4.0, seed=x + z)


def _terraces(b, h: Half) -> None:
    """Things standing about on the terraces: stooks on the stubble, straw,
    trees on the corners -- something to get behind every few strides."""
    rng = random.Random(0x57EE)
    keep = [(100.0, 164.0, -16.0, 16.0), (125.0, 137.0, -84.0, 58.0), (78.0, 192.0, 56.0, 72.0),
            (100.0, 176.0, 40.0, 92.0), (110.0, 126.0, -72.0, -54.0)]
    count = 0
    for _ in range(900):
        x, z = rng.uniform(100.0, 306.0), rng.uniform(-200.0, 200.0)
        if math.hypot(x - RX, z) < 66.0 or any(a < x < c and e < z < f for a, c, e, f in keep):
            continue
        if any(a - 4.0 < x < c + 4.0 and e - 4.0 < z < f + 4.0 for a, c, e, f, _l, _e in PADS[5:]):
            continue
        y = level_at(x, z)
        if any(abs(level_at(x + dx, z + dz) - y) > 0.1 for dx, dz in ((3.0, 0.0), (-3.0, 0.0), (0.0, 3.0), (0.0, -3.0))):
            continue
        what = crop(x, z, y)
        if what in ("stubble", "gold") and count < 46:
            if any(math.hypot(x - a, z - c) < 13.0 for a, c in _SPOTS):
                continue
            _SPOTS.append((x, z))
            count += 1
            stook(h, x, y, z, rng.uniform(0.95, 1.25))
            if what == "stubble":
                stook(h, x + 0.4, y, z + 4.6, rng.uniform(0.8, 1.0))
    _SPOTS.clear()
    for x, z, s, c in ((120.0, -30.0, 0.8, "#5cb038"), (150.0, -38.0, 0.7, "#e8942a"), (112.0, 34.0 - 8.0, 0.7, "#6ab43a"),
                       (186.0, 98.0, 0.9, "#5cb038"), (196.0, 82.0, 0.8, "#e8942a"), (282.0, 84.0, 1.0, "#4aa83a"),
                       (300.0, 120.0, 0.9, "#e8942a"), (184.0, -78.0, 0.8, "#5cb038"), (290.0, -88.0, 1.0, "#4aa83a"),
                       (300.0, -122.0, 0.9, "#6ab43a"), (284.0, -160.0, 1.0, "#e8942a"), (240.0, -172.0, 1.0, "#5cb038"),
                       (206.0, -186.0, 0.9, "#4aa83a"), (304.0, -190.0, 0.9, "#6ab43a"), (180.0, 140.0, 0.8, "#5cb038"),
                       (142.0, 156.0, 0.9, "#4aa83a"), (150.0, 186.0, 0.9, "#e8942a")):
        broad_tree(h, x, level_at(x, z), z, s, c)


_SPOTS: List[Tuple[float, float]] = []


# ================================================================= the country
def _far_ring(b, x, y, z, r, rng) -> None:
    """Another of the valley's round houses, a hill or two away."""
    n = 12
    for k in range(n):
        a = 2.0 * math.pi * (k + 0.5) / n
        yaw = math.atan2(math.cos(a), math.sin(a))
        w = 2.0 * r * math.tan(math.pi / n) + 0.3
        px, pz = x + r * math.cos(a), z + r * math.sin(a)
        b.box([px, y + r * 0.3, pz], [w, r * 0.62, r * 0.14], EARTH, r=[0.0, yaw, 0.0], collide=False)
        b.box([x + r * 0.96 * math.cos(a), y + r * 0.66, z + r * 0.96 * math.sin(a)], [w * 1.1, r * 0.5, r * 0.08],
              TILE, r=[-(math.pi / 2.0 - 0.34), yaw, 0.0], collide=False)
        if k % 2 == 0:
            c = rng.choice((CHILI, CORN, PERSIMMON, MUM, "#3a78f0"))
            b.cyl([x + r * math.cos(a), y + r * 0.72, z + r * math.sin(a)], [r * 0.3, 0.8, r * 0.3], c,
                  r=[0.3, yaw, 0.0], collide=False)


def _far_house(b, x, y, z, s, rng) -> None:
    b.box([x, y + 5.0 * s, z], [16.0 * s, 10.0 * s, 11.0 * s], rng.choice((LIME, EARTH, LIME)), collide=False)
    b.box([x, y + 11.0 * s, z], [18.0 * s, 2.4 * s, 13.0 * s], TILE, collide=False)
    b.box([x, y + 13.0 * s, z], [17.4 * s, 1.8 * s, 6.0 * s], TILE_DARK, collide=False)


def _country(b: kit.RelayArea) -> None:
    """What lies outside: clear walls at the edge of play, then the rest of
    the valley -- terraces going up into the woods, other rings on their own
    hills, blue peaks -- the river coming down into it and going away."""
    hx, hz = HALF
    top = 170.0
    for sx in (-1, 1):
        box(b, *sorted((sx * (hx + 0.4), sx * (hx + 3.0))), 20.0, top, -hz - 3.0, hz + 3.0, GRASS, alpha=0.0)
    for sz in (-1, 1):
        for x0, x1 in ((-hx - 0.4, -48.3), (48.3, hx + 0.4)):
            box(b, x0, x1, 20.0, top, *sorted((sz * (hz + 0.4), sz * (hz + 3.0))), GRASS, alpha=0.0)
    box(b, -48.3, 48.3, 50.03, top, hz + 0.4, hz + 3.0, GRASS, alpha=0.0)
    box(b, -48.3, 48.3, 0.0, top, -hz - 3.0, -hz - 0.4, GRASS, alpha=0.0)
    rng = random.Random(0xFA2)
    # the rapids that shut the gorge's foot, and the river going on below
    for sx in (-1, 1):
        for x, z, s in ((5.0, -206.0, 2.6), (13.0, -209.0, 3.2), (22.0, -207.0, 3.6), (31.0, -210.0, 4.4),
                        (41.0, -208.0, 5.2)):
            b.box([sx * x, s, z], [s * 2.6, s * 2.2, s * 2.0], ROCK[int(x) % 4], r=[0.0, sx * 0.3, 0.0],
                  collide=False)
            b.box([sx * (x + 0.6), s * 2.0, z + 0.4], [s * 1.8, s * 0.9, s * 1.4], ROCK[(int(x) + 1) % 4],
                  r=[0.0, -sx * 0.4, 0.0], collide=False)
    box(b, -18.0, 18.0, -0.2, 1.4, -780.0, -hz - 0.6, RIVER, collide=False)
    box(b, -15.0, 15.0, 1.4, 1.7, -212.0, -204.8, FOAM, collide=False, material="glass", alpha=0.7)
    # and coming in above the fall
    box(b, -14.0, 14.0, 40.0, 50.2, 220.0, 470.0, WATER, collide=False)
    tones = (GRASS, GOLD[0], GREEN[0], GRASS_DARK, GOLD[1], MIRROR, GRASS_LIGHT, GRASS_DARK, STUBBLE)
    woods = ("#4c9a3a", "#3f8a3c", "#5aa640", "#468f42")

    def ledge(x0, x1, z0, z1, y, low, wild) -> None:
        c = rng.choice(woods) if rng.random() < wild else rng.choice(tones)
        box(b, x0, x1, low, y, z0, z1, c, collide=False, studs=True)

    # up the valley and down it
    cols = (-328.0, -250.0, -180.0, -120.0, -66.0, -30.0, -14.0)
    for sz in (-1, 1):
        for k in range(6):
            z0, z1 = 220.0 + 60.0 * k, 220.0 + 60.0 * (k + 1)
            for side in (-1, 1):
                for a, c in zip(cols, cols[1:]):
                    x0, x1 = sorted((side * a, side * c))
                    m = abs((a + c) / 2.0)
                    if sz > 0:
                        y = 46.0 + 0.13 * m + 11.0 * k + rng.uniform(-3.0, 3.0) if m > 24.0 else 52.0 + 4.0 * k
                    else:
                        if m < 24.0:
                            y = 3.0 + rng.uniform(0.0, 2.0)
                        else:
                            y = 10.0 + 0.2 * m + 4.2 * k * (m / 160.0) + rng.uniform(-3.0, 4.0)
                    for part in range(2 if m > 60.0 else 1):
                        n = 2 if m > 60.0 else 1
                        xa, xb = x0 + (x1 - x0) * part / n, x0 + (x1 - x0) * (part + 1) / n
                        ledge(xa, xb, *sorted((sz * z0, sz * z1)), y + part * rng.uniform(-3.0, 3.0), -6.0, 0.13 * k)
    # the hillsides behind either ring
    for side in (-1, 1):
        for k in range(5):
            x0, x1 = 328.0 + 64.0 * k, 328.0 + 64.0 * (k + 1)
            z = -700.0
            while z < 700.0:
                w = rng.uniform(66.0, 120.0)
                y = 74.0 + 18.0 * k + 1.8 * k * k + rng.uniform(-5.0, 5.0) - 0.03 * abs(z)
                ledge(*sorted((side * x0, side * x1)), z, min(700.0, z + w), y, 0.0, 0.22 * k)
                z += w
    # other rings, other villages
    for x, z, y, r in ((-150.0, 330.0, 90.0, 34.0), (176.0, 420.0, 106.0, 38.0), (-262.0, 470.0, 126.0, 30.0),
                       (-122.0, -350.0, 40.0, 36.0), (150.0, -300.0, 44.0, 34.0), (252.0, -430.0, 78.0, 38.0),
                       (-256.0, -480.0, 80.0, 34.0), (402.0, -150.0, 92.0, 34.0), (-402.0, 150.0, 92.0, 34.0),
                       (450.0, 130.0, 104.0, 38.0), (-450.0, -120.0, 104.0, 38.0)):
        box(b, x - r * 1.3, x + r * 1.3, y - 24.0, y, z - r * 1.3, z + r * 1.3, STUBBLE, collide=False)
        _far_ring(b, x, y, z, r, rng)
        for k in range(3):
            a = rng.uniform(0.0, 6.28)
            _far_house(b, x + math.cos(a) * r * 1.9, y - 4.0, z + math.sin(a) * r * 1.6, rng.uniform(1.0, 1.4), rng)
    # the woods along the first ridge, and the edge of the bank dressed with it
    for side in (-1, 1):
        for k in range(26):
            z = -196.0 + k * 15.8 + rng.uniform(-4.0, 4.0)
            x = 319.0 + rng.uniform(-2.0, 4.0)
            y = level_at(311.0, z) + 14.0
            s = rng.uniform(0.8, 1.3)
            c = rng.choice(("#4aa83a", "#3f9a3a", "#e8942a", "#6ab43a", "#d86a2a"))
            b.cyl([side * x, y + 4.0 * s, z], [2.2 * s, 8.0 * s, 2.2 * s], "#7a5a40", r=[0.0, 0.3, 0.0],
                  collide=False)
            wrap(b.sphere([side * x, y + 11.0 * s, z], [12.0 * s, 9.0 * s, 12.0 * s], c, collide=False,
                          decal="tulou_leaves", r=[0.0, 0.3, 0.0]))
        for sz in (-1, 1):
            for k in range(13):
                x = 60.0 + k * 20.0 + rng.uniform(-5.0, 5.0)
                z = sz * (212.0 + rng.uniform(-3.0, 3.0))
                y = level_at(x, sz * 203.0) + 14.0
                s = rng.uniform(0.8, 1.3)
                c = rng.choice(("#4aa83a", "#3f9a3a", "#e8942a", "#6ab43a"))
                b.cyl([side * x, y + 4.0 * s, z], [2.2 * s, 8.0 * s, 2.2 * s], "#7a5a40", r=[0.0, 0.3, 0.0],
                  collide=False)
                wrap(b.sphere([side * x, y + 11.0 * s, z], [12.0 * s, 9.0 * s, 12.0 * s], c, collide=False,
                              decal="tulou_leaves", r=[0.0, 0.3, 0.0]))
    # the peaks: steep, round-shouldered, blue-green, as they are there
    for k in range(26):
        a = 2.0 * math.pi * k / 26.0 + rng.uniform(-0.08, 0.08)
        x, z = math.cos(a) * rng.uniform(700.0, 860.0), math.sin(a) * rng.uniform(600.0, 690.0)
        tall, wide = rng.uniform(240.0, 420.0), rng.uniform(90.0, 150.0)
        c = rng.choice(("#6aa088", "#5c947e", "#78ac92", "#6a9c94"))
        b.sphere([x, tall * 0.18, z], [wide, tall, min(150.0, wide)], c, collide=False)
        for side in (-1, 1):
            f = rng.uniform(0.5, 0.74)
            b.sphere([x + side * wide * 0.46, tall * 0.12, z + rng.uniform(-14.0, 14.0)],
                     [wide * 0.72, tall * f, wide * 0.7], c, collide=False)
    # mist lying in the folds of it
    for x, y, z, w in ((-470.0, 110.0, 60.0, 260.0), (480.0, 118.0, -60.0, 260.0), (-120.0, 84.0, 480.0, 300.0),
                       (170.0, 92.0, 520.0, 300.0), (-60.0, 30.0, -430.0, 340.0), (120.0, 40.0, -560.0, 380.0),
                       (-560.0, 150.0, -300.0, 300.0), (560.0, 150.0, 320.0, 300.0)):
        b.sphere([x, y, z], [w, 16.0, 90.0], "#fff6e4", collide=False, material="glass", alpha=0.34)


# ======================================================================= life
def _life(b: kit.RelayArea) -> None:
    """What moves and belongs to neither side: the river's traffic, the
    fall, the birds, the wedding, the clouds."""
    b.rig("tulou_noria", WHEEL[0], WHEEL[1], WHEEL[2], r=WHEEL[3], w=4.4)
    b.rig("tulou_bigfall", 0.0, 50.2, 187.4, h=49.0, w=29.0)
    b.rig("tulou_raft", -9.0, 1.5, 0.0, z0=-172.0 + b.oz, z1=-92.0 + b.oz, seed=1.0)
    b.rig("tulou_raft", 9.0, 1.5, 0.0, z0=52.0 + b.oz, z1=168.0 + b.oz, seed=2.0)
    b.rig("tulou_wedding", 0.0, 0.0, (MOON[0] + MOON[1]) / 2.0, half=48.0, crown=36.0, foot=28.0)
    b.rig("tulou_swallows", 0.0, 46.0, -10.0, n=12, r=46.0, seed=1.0)
    for sx in (-1, 1):
        b.rig("tulou_swallows", sx * RX, 84.0, 0.0, n=9, r=52.0, seed=2.0 + sx)
        b.rig("tulou_mist", sx * 150.0, 40.0, -30.0, w=120.0, seed=sx + 3.0)
        b.rig("tulou_mist", sx * 200.0, 52.0, 90.0, w=140.0, seed=sx + 7.0)
    b.rig("tulou_clouds", 0.0, 230.0, 0.0, n=12, seed=5.0)
    for h in halves(b):
        side = SIDE[h.team]
        # the court: the lion the young ones are rehearsing, washing overhead
        b.rig("tulou_lion", h.x(218.0), COURT, 0.0, r=7.0, seed=h.sx, colour=side["cloth"], team=h.team)
        for s in (-1, 1):
            b.rig("tulou_crackers", h.x(GATE[0] - 1.6), 74.6, s * 9.8, h=15.0, team=h.team, seed=s)
        # the house's colours, let down its front from the eaves for the day
        for k, deg in enumerate((147.0, 157.0, 203.0, 213.0, 137.0, 223.0)):
            rad = math.radians(deg)
            r = R_OUT + 1.3
            b.rig("tulou_cloth", h.x(RX + r * math.cos(rad)), ROOF_EAVE - 1.2, r * math.sin(rad),
                  yaw=math.atan2(h.sx * math.cos(rad), math.sin(rad)), w=6.4, h=23.0 - (k // 2) * 2.0,
                  c=(side["cloth"], side["cloth2"])[(k // 2) % 2], pattern=1 if k % 4 < 2 else 0, seed=k * 1.3)
        b.rig("tulou_band", h.x(206.6), COURT, 9.0, yaw=h.yaw_out, seed=h.sx)
        b.rig("tulou_rooster", h.x(187.0), ROOF_EAVE + 0.7, 0.0, yaw=h.yaw_in, team=h.team)
        for a, r, seed in ((60.0, 50.0, 1.0), (150.0, 50.5, 2.0), (215.0, 41.5, 3.0), (300.0, 41.5, 4.0)):
            rad = math.radians(a)
            y = ROOF_WALK if r < 45.0 else ROOF_WALK - (r - 45.0) * 0.3
            b.rig("tulou_turner", h.x(RX + r * math.cos(rad)), y, r * math.sin(rad),
                  yaw=math.atan2(h.sx * math.cos(rad), math.sin(rad)) + (0.0 if r > 45.0 else math.pi),
                  seed=seed)
        b.rig("tulou_cat", h.x(RX + 41.5 * math.cos(1.9)), ROOF_WALK + 0.1, 41.5 * math.sin(1.9), seed=h.sx)
        b.rig("tulou_hens", h.x(268.0), COURT, 24.0 * -1.0, n=4, r=3.4, seed=h.sx + 9.0)


def _way(b: kit.RelayArea, points: Sequence[Tuple[float, float]], y: float, every: float = 2.0
         ) -> List[List[float]]:
    """A round for people to walk: ``points`` [(x, z)...] joined up and closed,
    every couple of units of it set down on whatever is underfoot there."""
    x0, x1 = min(p[0] for p in points) - 2.0 + b.ox, max(p[0] for p in points) + 2.0 + b.ox
    z0, z1 = min(p[1] for p in points) - 2.0 + b.oz, max(p[1] for p in points) + 2.0 + b.oz
    tops = []
    for part in b.parts[b.start:]:
        if not part.get("col") or "r" in part or part.get("t", "box") != "box":
            continue
        (px, py, pz), (sx, sy, sz) = part["p"], part["s"]
        if px + sx / 2.0 > x0 and px - sx / 2.0 < x1 and pz + sz / 2.0 > z0 and pz - sz / 2.0 < z1:
            tops.append((px - sx / 2.0, px + sx / 2.0, pz - sz / 2.0, pz + sz / 2.0, py + sy / 2.0))
    out = []
    for (ax, az), (cx, cz) in zip(points, list(points[1:]) + [points[0]]):
        n = max(1, int(math.hypot(cx - ax, cz - az) / every))
        for i in range(n):
            x, z = ax + (cx - ax) * i / n + b.ox, az + (cz - az) * i / n + b.oz
            under = [t for a, c, e, f, t in tops if a <= x <= c and e <= z <= f and t <= y + 2.6]
            y = max(under) if under else y
            out.append([round(x, 2), round(y, 2), round(z, 2)])
    return out


def _traffic(b: kit.RelayArea) -> None:
    """The people of the two villages, going about it: up the Thousand Steps
    and through the gate with full baskets, down the street, along the path to
    the tea house; the neighbours on the galleries."""
    for h in halves(b):
        x = h.x
        rounds = (
            (((84.0, -7.4), (163.0, -7.4), (166.0, -18.4), (182.6, -18.4), (187.0, -3.4), (211.0, -3.4),
              (211.0, 3.4), (187.0, 3.4), (182.6, 18.4), (166.0, 18.4), (163.0, 7.4), (84.0, 7.4)), RIM, 14, "ptbupktc"),
            (((80.0, 60.0), (190.0, 60.0), (190.0, 65.9), (80.0, 65.9)), RIM, 9, "ckubktp"),
            (((128.6, -17.0), (128.6, -83.0), (133.4, -83.0), (133.4, -17.0)), 36.0, 5, "bpt"),
        )
        for points, y, n, kinds in rounds:
            way = _way(b, [(x(a), c) for a, c in points], y)
            b.rig("tulou_walkers", x(points[0][0]), y, points[0][1], way=way, n=n, kinds=kinds, seed=h.sx)
        for fy, n, seed in ((FLOOR1, 8, 1), (FLOOR2, 7, 3)):
            b.rig("tulou_neighbours", x(RX), fy, 0.0, r=31.7, n=n, seed=seed + (h.sx > 0), team=h.team,
                  cloth=SIDE[h.team]["cloth"])


# =============================================================== names, views
def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the wind-and-rain bridge"), (0, -62, "the great wheel"),
                       (0, 196, "the Hundred-Jar Fall"), (0, -190, "the moon bridge"),
                       (0, 113, "the bamboo footbridge"), (0, -110, "the fish weir")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * RX, 0.0, "the Chili House" if team == "red" else "the Indigo House")
        for x, z, name in ((130, 0, "the Thousand Steps"), (178, 0, "the half-moon pond"), (131, 50, "the wine shop"),
                           (94, 50, "the dumpling house"), (149, 114, "the Square House"),
                           (140, -104, "the tea house"), (76, -60, "the flume walk"), (84, 36, "the salt cave"),
                           (240, 36, "the counting house"), (234, 126, "the threshing floor"),
                           (222, -116, "the dye yard" if team == "blue" else "the chili yard"),
                           (88, -154, "the bamboo grove"), (157, -173, "the buffalo's paddy"),
                           (244, 176, "the orchard"), (76, 160, "the fall pavilion")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-150.0, 78.0, -96.0, -30.0, 26.0, 6.0)
    b.camera(-118.0, 58.0, 40.0, -240.0, 62.0, -6.0)
    b.camera(96.0, 60.0, -150.0, 0.0, 26.0, -30.0)
    b.camera(180.0, 92.0, 70.0, 244.0, 50.0, -4.0)
    b.camera(-34.0, 12.0, 96.0, 6.0, 26.0, 0.0)


PLACES = (_ring, _hall, _court, _yard, _steps, _bridge, _noria, _under, _plaza, _village, _square, _tea,
          _threshing, _dye_yard, _paddy, _grove, _orchard, _riverside, _behind, _terraces)
MIDDLE = (_pagoda, _country, _life, _traffic, _landmarks)
