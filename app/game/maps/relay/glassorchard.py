"""The Glass Orchard -- an island where glassblowers grow trees.

It is dusk on a black volcanic island in a violet lagoon, and the fruit is
ripe tonight.  Every tree here was blown, not planted: trunks of twisted
cane, crowns of bubbles, square leaves of fused pane, each with a light in
it, and their colours lie about on the ground in pools.  The Great Furnace in
the middle -- a brick cone as tall as a cathedral, fed by a stream of lava
that comes down from the volcano on arches -- has never gone out; now and
then it blows a bubble the size of a house from its own chimney and lets it
go over the orchard.  Both teams muster in its two casting halls.

The orchard minds who is running through it: every tree a stolen flag passes
under blushes in that flag's colour.

Layout (red to the west; mirrored about x = 0; ruby and amber on red's side,
cobalt and aqua on blue's)::

    z +214 ~~~~~~~~~~ the basalt cliff, the volcano behind it ~~~~~~~~~~~~~~~~
    z +162   the ridge (y 16) ....................... frozen fall, winter grove
    z +136   UPPER STREET (12)  bottle house, glass house   = THE GEODE = (12)
    z +100   MIDDLE STREET (8)  the bottega      BOTTLE KILN (outpost)
    z  +72   LOWER STREET (4)   houses, the roof walk (16)      winter grove (4)
    z  +32     . . . . the pickers' gantry (16) . . . . . > the aisle roof (20)
    z    0  CONE =CASTING HALL= the alley (0) = MIRROR POND (-2) = GLASSHOUSE (4)
    z  -32     alley banks (2, 4)                              nursery
    z  -90   THE LEHR (bridge) over THE CULLET CANYON (-12, -18)   THE DUNE (14)
    z -145   the barge quay ......................... BATCH HOUSE (outpost, on it)
    z -178 ~~~~~~~~~~~~~~~~~~ the sand-barge canal ~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z -203             THE PRISM LIGHT, on the mole; the lagoon, the sun

Lanes: the alley, fast and open, over the pond of set glass with the fish
still in it; the kiln village's three streets and the roofs over them; the
canyon of broken glass and the white dune; the fruit pickers' iron gantry,
sixteen up through the crowns, on to the glasshouse roof and in at a broken
pane.  Under it all the Sand Cellars (y -20): the colour library, a street of
backlit bottles that runs through the whole spectrum; the fish vault, whose
ceiling is the pond; the root cellar, and a stair up behind the Mother Tree.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from . import kit
from .kit import (Half, Surfaces, carve, flight, halves, holed_wall, rect, room_walls, slab,
                  strip_light)

HALF = (300.0, 214.0)
SKY = {"top": "#5432ac", "horizon": "#ff9a68", "sun": [0.12, 0.42, -0.84],
       "clouds": 0.42, "tint": "#ffb884"}
AMBIENT = "#ffc8d8"
GROUND = "#6a5684"
FOG = 1000.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

Rect = Tuple[float, float, float, float]
P = "glassorchard_"       # the decal painters and the rigs are all named after the map

# ------------------------------------------------------------------ palette
SILICA = "#f6efe4"
SILICA_SHADE = "#e6dace"
PALE = "#e0d0c0"
PALE_DARK = "#c0aca2"
BLACK_SAND = "#4a3e5c"
BASALT = "#6a5a86"
BASALT_LIGHT = "#8c78ac"
BASALT_DARK = "#483a5e"
CELLAR = "#8a70a0"
CELLAR_FLOOR = "#a890ba"
BRICKS = ("#f07a52", "#e2663e", "#ff9268", "#cc5838", "#ec7048")
BRICK_FLOOR = "#d88868"
IRON = "#5e5678"
IRON_LIGHT = "#8e86a8"
VERDIGRIS = "#5cc0ac"
WHITE_IRON = "#f0f4f8"
TIMBER = "#d89a62"
TIMBER_DARK = "#a06c46"
EMBER = "#ff8436"
MOLTEN = "#ffb642"
WHITE_HOT = "#fff0b4"
LAMP = "#ffe0a0"

# the glass families: what a tree, a heap of cullet or a bottle is made of
FAM: Dict[str, Dict[str, str]] = {
    "ruby": {"deep": "#9c1238", "main": "#ff2c54", "light": "#ff94a8", "neon": "#ff5468",
             "core": "#ffc2b0", "pool": "ruby"},
    "amber": {"deep": "#b05c10", "main": "#ffa822", "light": "#ffd98c", "neon": "#ffbc3c",
              "core": "#fff0b4", "pool": "amber"},
    "lime": {"deep": "#5a8a14", "main": "#a8e82c", "light": "#dcff94", "neon": "#c0f440",
             "core": "#f2ffc0", "pool": "lime"},
    "cobalt": {"deep": "#1c3098", "main": "#3462ff", "light": "#94b4ff", "neon": "#5a8aff",
               "core": "#c4dcff", "pool": "cobalt"},
    "aqua": {"deep": "#107a8a", "main": "#22d8d8", "light": "#9cfaf2", "neon": "#4cf0ea",
             "core": "#d4fffa", "pool": "aqua"},
    "emerald": {"deep": "#0e7a4a", "main": "#1cd88c", "light": "#98f8cc", "neon": "#40f0a4",
                "core": "#d0ffe8", "pool": "emerald"},
    "ice": {"deep": "#8a9cd0", "main": "#e4f0ff", "light": "#ffffff", "neon": "#d8ecff",
            "core": "#ffffff", "pool": "ice"},
    "violet": {"deep": "#5a28a8", "main": "#a05cff", "light": "#d4b4ff", "neon": "#b478ff",
               "core": "#ecdcff", "pool": "violet"},
}
# each half's own colours: decoration only, the solids are the same
SIDE = {
    "red": {"main": "ruby", "second": "amber", "third": "lime", "bank": ("#c8507a", "#b0446c"),
            "south": ("#d0843e", "#b87034"), "street": "#e2c8b6", "street2": "#d8baa8",
            "snow": ("#f6ecf2", "#ecdcea", "#e2cede"), "houses": ("#ff8a6a", "#ffb84e", "#f0667e",
                                                                 "#ffd884", "#ec7450", "#f49ab0"),
            "trim": "#fff2dc", "dune": ("#e8d4c2", "#f2e4d4", "#faf2e6", "#fffaf0")},
    "blue": {"main": "cobalt", "second": "aqua", "third": "emerald", "bank": ("#5080d8", "#466ec0"),
             "south": ("#34a4a8", "#2c8e96"), "street": "#c8d0e2", "street2": "#b8c2da",
             "snow": ("#eef2fc", "#dee6f8", "#ced8f0"), "houses": ("#5cacff", "#4ed4cc", "#7c90ff",
                                                                  "#8ee6b8", "#4e92e8", "#a0b4ff"),
             "trim": "#eef8ff", "dune": ("#d4d8e6", "#e2e6f0", "#eef2f8", "#fafcff")},
}

# ------------------------------------------------------------------ layout
R_OUT, R_IN = 36.0, 31.0          # the furnace cone's drum
DRUM_H = 24.0
CONE_TOP = 94.0
GALLERY_Y = 16.0                  # its annealing gallery, and the halls' roof ridges
GALLERY_R = 22.0
HEARTH_R = 9.0
HALL_X = 66.0                     # a casting hall's far wall
HALL_Z = 24.0
HALL_TIERS = ((17.0, 24.0, 12.4), (11.0, 17.0, 13.6), (5.0, 11.0, 14.8), (0.0, 5.0, 16.0))
CELLAR_Y = -20.0
CEIL_Y = -6.0                     # the underside of the soil
YARD_STAIR = (40.0, 64.0, 32.0, 40.0)
LEHR = (11.0, -126.0, -44.0)      # half width, z0, z1
LEHR_TOP = 13.2
CANYON = (148.0, -120.0, -60.0)   # half length, z0, z1
CANYON_Y = -12.0
PIT = (82.0, 102.0, -78.0, -60.0)
PIT_Y = -18.0
TUNNEL = (84.0, 94.0)
POND = (138.0, 184.0, -28.0, 28.0)
POND_Y = -2.0
VAULT = (128.0, 196.0, 40.0)
VAULT_N = (150.0, 160.0, 42.0, 68.0)
VAULT_S = (152.0, 162.0, -64.0, -42.0)
PODIUM = (192.0, 288.0, 46.0)
PODIUM_Y = 4.0
HOUSE = (196.0, 280.0, 38.0)      # the glasshouse
NAVE_Z = 20.0
DECK_Y = 20.0                     # the crown deck, level with the aisle roofs
DECK = (216.0, 256.0)
TREE_X = 236.0
ROOTS = (212.0, 246.0, 16.0)
GH_STAIR = (246.0, 270.0, -5.0, 5.0)
GANTRY_Y = 16.0
L1, L2, L3, RIDGE = 4.0, 8.0, 12.0, 16.0
STREETS = (60.0, 86.0, 118.0, 154.0, 174.0)
KILN = (174.0, 103.0, 13.0)
GEODE = (172.0, 218.0, 130.0, 154.0)
DUNE = (214.0, -112.0, 62.0, 46.0)
DUNE_TOP = 14.0
CANAL = (-188.0, -168.0)
CANAL_D = 2.0
MOLE_Y = 1.0
LIGHT = (0.0, -203.0)
WALL_LOW = 3.0
WALL_GLASS = 64.0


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
    """A flat board whose face looks along ``facing``; ``x, z`` is the plane
    of its back."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def turned(h: Half, facing: str) -> str:
    """A facing given along distances from the middle ("x+" is away from the
    centre line, "x-" towards it) as this half's own."""
    if h.sx < 0 and facing[0] == "x":
        return "x-" if facing == "x+" else "x+"
    return facing


def hpanel(h: Half, x, y, z, w, hgt, facing, colour, decal="", **kw):
    """:func:`panel` on ``h``'s half: "x-" looks towards the middle."""
    return panel(h.b, h.x(x), y, z, w, hgt, turned(h, facing), colour, decal, **kw)


def rod(b, a, c, w, colour, kind="box", d=None, **kw):
    """A bar from point ``a`` to point ``c`` (turned, so decoration)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-6:
        return None
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, d or w], colour, r=[theta, phi, 0.0], **kw)


def hrod(h: Half, a, c, w, colour, **kw):
    """:func:`rod` on ``h``'s half."""
    return rod(h.b, [h.x(a[0]), a[1], a[2]], [h.x(c[0]), c[1], c[2]], w, colour, **kw)


def light_pool(b, x, y, z, r, name, rz=None):
    """A pool of coloured light lying on a floor at ``y`` (a sticker: only
    the painted light is drawn)."""
    b.box([x, y + 0.17, z], [2.0 * r, 2.0 * (rz or r), 0.02], "#ffffff", r=[-math.pi / 2.0, 0.0, 0.0],
          collide=False, material="neon", alpha=-1.0, decal=P + "pool_%s" % name)


def mix(a: str, c: str, k: float) -> str:
    """A colour ``k`` of the way from ``a`` to ``c``."""
    p = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    q = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(round(u + (v - u) * k)) for u, v in zip(p, q))


def chord(r: float, z: float, q: float = 0.5) -> float:
    """Half the width of a circle of radius ``r`` at ``z`` off its middle, on
    a half-unit grid (so everything round the same circle meets exactly)."""
    return math.floor(math.sqrt(max(0.0, r * r - z * z)) / q) * q


def bands(r: float, band: float = 4.0) -> List[Tuple[float, float, float]]:
    """The strips a disc is built from: (z0, z1, middle)."""
    n = int(math.ceil(r / band - 1e-6))
    out = []
    for k in range(-n, n):
        mid = (k + 0.5) * band
        if abs(mid) < r:
            out.append((k * band, (k + 1) * band, mid))
    return out


def pierced(b, r: Rect, y0: float, y1: float, c: str, holes: Sequence[Tuple[float, ...]] = (), **kw):
    """A block with openings through it: each hole is (x0, x1, z0, z1, y0, y1)."""
    if r[1] - r[0] < 1e-6 or r[3] - r[2] < 1e-6 or y1 - y0 < 1e-6:
        return
    for i, (hx0, hx1, hz0, hz1, ya, yb) in enumerate(holes):
        if hx0 < r[1] - 1e-6 and hx1 > r[0] + 1e-6 and hz0 < r[3] - 1e-6 and hz1 > r[2] + 1e-6 \
                and ya < y1 - 1e-6 and yb > y0 + 1e-6:
            rest = holes[i + 1:]
            for p in carve(r, [(hx0, hx1, hz0, hz1)]):
                pierced(b, p, y0, y1, c, rest, **kw)
            inner = (max(r[0], hx0), min(r[1], hx1), max(r[2], hz0), min(r[3], hz1))
            pierced(b, inner, y0, max(y0, ya), c, rest, **kw)
            pierced(b, inner, min(y1, yb), y1, c, rest, **kw)
            return
    box(b, r[0], r[1], y0, y1, r[2], r[3], c, **kw)


def ring_wall(b, cx, cz, ro, ri, y0, y1, colours, holes=(), band=4.0, rng=None, **kw) -> None:
    """One course of a round wall, built of blocks in strips."""
    rng = rng or random.Random(1)
    for z0, z1, mid in bands(ro, band):
        wo = chord(ro, mid)
        wi = chord(ri, mid) if abs(mid) < ri else 0.0
        if wo <= 0:
            continue
        pieces = [(-wo, wo)] if wi <= 0 else [(-wo, -wi), (wi, wo)]
        for a, c in pieces:
            pierced(b, (cx + a, cx + c, cz + z0, cz + z1), y0, y1, rng.choice(colours), holes, **kw)


def disc_rects(cx, cz, r, inner=0.0, band=4.0) -> List[Rect]:
    """A disc (or a ring of it) as rectangles, on the same grid as the walls."""
    out: List[Rect] = []
    for z0, z1, mid in bands(r, band):
        wo = chord(r, mid)
        wi = chord(inner, mid) if abs(mid) < inner else 0.0
        if wo <= 0:
            continue
        if wi <= 0:
            out.append((cx - wo, cx + wo, cz + z0, cz + z1))
        else:
            out += [(cx - wo, cx - wi, cz + z0, cz + z1), (cx + wi, cx + wo, cz + z0, cz + z1)]
    return out


def rim(b, cx, cz, r, t, y0, y1, colour, gaps=(), band=4.0, **kw) -> None:
    """A kerb, a hoop or a railing round the outside of a disc: down the ends
    of every strip and across the steps between them.  ``gaps`` are
    rectangles it leaves open."""
    rows = [(z0, z1, chord(r, mid)) for z0, z1, mid in bands(r, band) if chord(r, mid) > 0]
    strips: List[Rect] = []
    for i, (z0, z1, w) in enumerate(rows):
        strips += [(cx - w - t, cx - w, cz + z0, cz + z1), (cx + w, cx + w + t, cz + z0, cz + z1)]
        if i == 0:
            strips.append((cx - w - t, cx + w + t, cz + z0 - t, cz + z0))
        if i == len(rows) - 1:
            strips.append((cx - w - t, cx + w + t, cz + z1, cz + z1 + t))
        if i + 1 < len(rows):
            n = rows[i + 1][2]
            if n < w - 1e-6:
                strips += [(cx - w - t, cx - n - t, cz + z1, cz + z1 + t),
                           (cx + n + t, cx + w + t, cz + z1, cz + z1 + t)]
            elif n > w + 1e-6:
                strips += [(cx - n - t, cx - w - t, cz + z1 - t, cz + z1),
                           (cx + w + t, cx + n + t, cz + z1 - t, cz + z1)]
    for s in strips:
        for p in carve(s, list(gaps)):
            if p[1] - p[0] > 1e-6 and p[3] - p[2] > 1e-6:
                box(b, p[0], p[1], y0, y1, p[2], p[3], colour, **kw)


class Paving:
    """Thin coverings laid on floors of any height, each carved round what
    was laid at the same height before it, so no two ever share a plane."""

    def __init__(self, b):
        self.b = b
        self.laid: Dict[float, List[Rect]] = {}

    def lay(self, area: Rect, y: float, colour: str, t: float = 0.08, **kw) -> None:
        done = self.laid.setdefault(round(y, 3), [])
        pieces = carve(area, done)
        done.append(area)
        for x0, x1, z0, z1 in pieces:
            if x1 - x0 > 1e-3 and z1 - z0 > 1e-3:
                box(self.b, x0, x1, y, y + t, z0, z1, colour, collide=False, **kw)

    def keep_off(self, area: Rect, y: float) -> None:
        self.laid.setdefault(round(y, 3), []).append(area)


def steps(b, axis, near, far, lo, hi, y_near, y_far, colours, fill, rise=2.0, **kw) -> None:
    """A flight of slab steps, every tread its own colour."""
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y_near + dy * (i + 1)
        colour = colours[i % len(colours)]
        if axis == "x":
            box(b, a, c, fill, top, lo, hi, colour, **kw)
        else:
            box(b, lo, hi, fill, top, a, c, colour, **kw)


def open_steps(b, axis, near, far, lo, hi, y_near, y_far, colour, t=0.7, rise=1.6, **kw) -> None:
    """A flight of iron treads with air under them, landing on both floors."""
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y_near + dy * (i + 1)
        if axis == "x":
            box(b, a, c, top - t, top, lo, hi, colour, **kw)
        else:
            box(b, lo, hi, top - t, top, a, c, colour, **kw)


def lamp(b, x, y, z, height=9.0, colour=LAMP, pole=IRON) -> None:
    """A lamp post with a blown globe on it."""
    b.box([x, y + 0.4, z], [1.6, 0.8, 1.6], pole)
    b.cyl([x, y + height / 2.0, z], [0.6, height, 0.6], pole, material="metal")
    b.box([x, y + height + 0.15, z], [1.4, 0.3, 1.4], pole, collide=False)
    b.sphere([x, y + height + 1.2, z], [2.0, 2.0, 2.0], colour, collide=False, material="neon", alpha=0.92)
    b.sphere([x, y + height + 1.2, z], [2.7, 2.7, 2.7], "#ffffff", collide=False, material="glass", alpha=0.16)


def hanging_lamp(b, x, ceiling, z, drop=2.0, colour=LAMP, r=1.5) -> None:
    b.box([x, ceiling - drop / 2.0, z], [0.24, drop, 0.24], IRON, collide=False)
    b.sphere([x, ceiling - drop - r * 0.5, z], [r, r * 1.2, r], colour, collide=False, material="neon",
             alpha=0.95)
    b.box([x, ceiling - drop + 0.1, z], [r * 0.7, 0.3, r * 0.7], IRON, collide=False)




# ============================================================ what the glass grows
# A tree is fifty pieces of glass and there are hundreds of trees, tulips and
# crystals, none of which (but a trunk) anybody can bump into: the map sends one
# short line for each and the client grows it, once, into the static world
# (GROW in the map's script; the kinds and the families in the same order there).
SOWN = ("bubble", "pane", "icicle", "willow", "palm", "posy", "tuft", "crystal", "basket", "fish", "shards", "drops",
        "splash", "lotus", "rushes", "mother", "beads", "lamps", "wares", "isle", "volcano")
SHADE = ("main", "neon", "light", "deep")


def sow(h: Half, kind: str, x, y, z, s=1.0, fam="ruby", which=0, *own) -> None:
    """One line of the bed: ``kind`` at (x, y, z), ``s`` big, of the glass
    ``fam``; ``which`` of its kind, and whatever else the kind wants to
    know."""
    b = h.b
    b.sown.append([SOWN.index(kind), *b.at(h.x(x), y, z), round(s, 3), list(FAM).index(fam), which, *own])


# a tree's trunk, as a body finds it: how tall, how wide; how far its light falls
TRUNKS = {"bubble": (11.0, 2.4, 8.5), "pane": (18.8, 1.9, 7.6), "icicle": (17.0, 1.8, 7.6), "willow": (13.0, 2.3, 8.0),
          "palm": (13.0, 1.7, 6.6)}


def tree(h: Half, kind, x, z, y, s, fam, seed=0, *own) -> None:
    tall, w, r = TRUNKS[kind]
    f = FAM[fam]
    h.cyl(x, y + tall * s / 2.0, z, w * s, tall * s, w * s, "#ffd98c" if kind == "palm" else f["main"], material="neon",
          alpha=0.3)
    light_pool(h.b, h.x(x), y, z, r * s, f["pool"])
    sow(h, kind, x, y, z, s, fam, seed, *own)


def bubble_tree(h: Half, x, z, y, s, fam, seed=0, lite=False) -> None:
    """A tree blown rather than grown: a twisted cane for a trunk, arms of
    drawn glass, a crown of bubbles each lit by a seed of light."""
    tree(h, "bubble", x, z, y, s, fam, seed, 1 if lite else 0)


def pane_tree(h: Half, x, z, y, s, fam, fam2="", seed=0) -> None:
    """A tree of fused panes, square leaves threaded on a lit stem."""
    tree(h, "pane", x, z, y, s, fam, seed, list(FAM).index(fam2 or fam))


def icicle_tree(h: Half, x, z, y, s, fam="ice", seed=0) -> None:
    """A winter tree: frosted boughs in tiers, fringed with icicles."""
    tree(h, "icicle", x, z, y, s, fam, seed)


def willow(h: Half, x, z, y, s, fam, seed=0) -> None:
    """A weeping willow strung like a chandelier."""
    tree(h, "willow", x, z, y, s, fam, seed)


def palm(h: Half, x, z, y, s, fam, seed=0) -> None:
    """A palm with blades of green glass and a bunch of bubbles for nuts."""
    tree(h, "palm", x, z, y, s, fam, seed)


def posy(h: Half, x, z, y, s, fam, seed=0) -> None:
    """A clump of glass tulips."""
    sow(h, "posy", x, y, z, s, fam, seed)


def tuft(h: Half, x, z, y, s, fam, seed=0) -> None:
    """Glass grass: a few blades leaning out from one root."""
    sow(h, "tuft", x, y, z, s, fam, seed)


def hanging_basket(h: Half, x, ceiling, z, fam) -> None:
    sow(h, "basket", x, ceiling, z, 1.0, fam)


def crystal(h: Half, x, y, z, w, hgt, glass, lean=0.0, turn=0.0, solid=False, alpha=0.85) -> None:
    """One cut crystal, a six-sided pillar with a point on it, of ``glass``
    (a family and a shade of it) -- or a solid one, standing straight."""
    fam, shade = glass
    if solid:
        c = FAM[fam][shade]
        h.b.add("hexprism", [h.x(x), y + hgt / 2.0, z], [w, hgt, w], c, material="neon", alpha=alpha)
        h.b.add("cone", [h.x(x), y + hgt + w * 0.5, z], [w, w, w], mix(c, "#ffffff", 0.35), material="neon", alpha=alpha)
        return
    sow(h, "crystal", x, y, z, hgt, fam, SHADE.index(shade), round(w, 2), round(lean, 3),
        round(turn if h.sx > 0 else math.pi - turn, 3))


def drops(h: Half, axis, at, lo, hi, y, fam, fam2) -> None:
    """A run of blown balusters from ``lo`` to ``hi``."""
    n = max(2, int(round((hi - lo) / 3.2)))
    step = (hi - lo) / n
    if axis == "x":
        sow(h, "drops", (lo + step / 2.0) if h.sx > 0 else (hi - step / 2.0), y, at, step, fam, n, list(FAM).index(fam2), 0)
    else:
        sow(h, "drops", at, y, lo + step / 2.0, step, fam, n, list(FAM).index(fam2), 1)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Great Furnace", 68.0)
    b.intro = ["The Glass Orchard -- the trees are blown, the fruit is ripe, and the furnace has "
               "never gone out.",
               "Muster in the casting halls of the Great Furnace; each flag stands in a glasshouse "
               "at the island's end, under the roots of its Mother Tree.",
               "The Sand Cellars run under everything and come up behind the tree -- and every tree "
               "a stolen flag goes past will blush."]
    b.extra.update({"accent": "#ff7a5c", "weather": "bubbles"})
    b.margin = 16.0
    b.sown = []
    b.smokes = []
    holes = [rect(-CANYON[0], CANYON[0], CANYON[1], CANYON[2]),
             rect(-HALF[0] - b.margin, HALF[0] + b.margin, CANAL[0], CANAL[1])]
    for h in halves(b):
        holes += [h.r(*r) for r in (POND, VAULT_N, VAULT_S, YARD_STAIR, GH_STAIR)]
    kit.ground(b, GROUND, soil="#4e4064", holes=holes, material="")
    s = Surfaces(b)
    pv = Paving(b)
    _terrain(b, s)
    _furnace(b, pv)
    _aqueduct(b)
    _lehr(b, pv)
    _canyon(b)
    _canal(b, pv)
    _light(b, pv)
    for h in halves(b):
        _hall(b, h, pv)
        _yard(b, h, pv)
        _cellars(b, h, pv)
        _pond(b, h, pv)
        _alley(b, h, pv)
        _podium(b, h, pv)
        _glasshouse(b, h, pv)
        _mother_tree(b, h, pv)
        _gantry(b, h)
        _village(b, h, pv)
        _bottle_kiln(b, h)
        _geode(b, h)
        _winter(b, h, pv)
        _heaps(b, h)
        _quay(b, h, pv)
        _dune(b, h)
        _nursery(b, h, pv)
        _groves(b, h)
    _cliff(b)
    _edge(b)
    _backdrop(b)
    _rigs(b)
    _landmarks(b)


# ================================================================== terrain
def lip(h: Half, axis, at, lo, hi, top, facing, colour, gaps=()) -> None:
    """The lit glass edge along the top of a terrace's riser: it draws every
    step in the ground in the dusk.  ``axis`` is the way the edge runs."""
    spans = [(lo, hi)]
    for a, c in gaps:
        spans = [p for s0, s1 in spans for p in ((s0, min(s1, a)), (max(s0, c), s1)) if p[1] - p[0] > 0.4]
    for a, c in spans:
        m = (a + c) / 2.0
        if axis == "x":
            hpanel(h, m, top - 0.28, at, c - a, 0.4, facing, colour, material="neon", d=0.14)
        else:
            hpanel(h, at, top - 0.28, m, c - a, 0.4, facing, colour, material="neon", d=0.14)


def _terrain(b, s: Surfaces) -> None:
    """The island in terraces: the alley and its banks, the three streets of
    the village climbing to the ridge, the winter grove's snowy steps."""
    for h in halves(b):
        c = SIDE[h.team]
        for r in (POND, YARD_STAIR, GH_STAIR):
            s.reserve(h.r(*r))
        # (the vault's two stairs with the parapets round them)
        s.reserve(h.r(VAULT_N[0] - 1.0, VAULT_N[1] + 1.0, VAULT_N[2] - 1.0, VAULT_N[3]))
        s.reserve(h.r(VAULT_S[0] - 1.0, VAULT_S[1] + 1.0, VAULT_S[2], VAULT_S[3] + 1.0))
        s.reserve(h.r(PODIUM[0], PODIUM[1], -PODIUM[2], PODIUM[2]))
        s.reserve(h.r(0.0, 70.0, CANYON[2], 53.0))
        s.reserve(h.r(70.0, 134.0, -12.0, 12.0))
        s.reserve(h.r(134.0, 192.0, -34.0, 34.0))
        # north: the banks, then the streets
        s.lay(h.r(70.0, 134.0, 12.0, 34.0), 2.0, c["bank"][0], studs=True)
        s.lay(h.r(70.0, 134.0, 34.0, 56.5), 4.0, c["bank"][1], studs=True)
        s.lay(h.r(134.0, 192.0, 34.0, 46.0), 2.0, c["bank"][0], studs=True)
        s.lay(h.r(134.0, 192.0, 46.0, 56.5), 4.0, c["bank"][1], studs=True)
        s.lay(h.r(0.0, 70.0, 53.0, 56.5), 2.0, c["street2"], studs=True)
        s.lay(h.r(0.0, 192.0, 56.5, STREETS[1]), L1, c["street"], studs=True)
        s.lay(h.r(0.0, 192.0, STREETS[1], STREETS[2]), L2, c["street2"], studs=True)
        s.lay(h.r(0.0, 192.0, STREETS[2], STREETS[3]), L3, c["street"], studs=True)
        s.lay(h.r(0.0, 300.0, STREETS[3], STREETS[4]), RIDGE, BASALT, studs=True)
        # the winter grove
        snow = c["snow"]
        s.lay(h.r(192.0, 300.0, 46.0, 78.0), 4.0, snow[0], studs=True)
        s.lay(h.r(192.0, 300.0, 78.0, 94.0), 6.0, snow[1], studs=True)
        s.lay(h.r(192.0, 300.0, 94.0, 110.0), 8.0, snow[0], studs=True)
        s.lay(h.r(192.0, 300.0, 110.0, 122.0), 10.0, snow[1], studs=True)
        s.lay(h.r(192.0, 300.0, 122.0, 154.0), 12.0, snow[0], studs=True)
        # south: the banks, the crest over the canyon
        s.lay(h.r(70.0, 134.0, -34.0, -12.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(70.0, 134.0, -49.0, -34.0), 4.0, c["south"][1], studs=True)
        s.lay(h.r(70.0, 134.0, -52.5, -49.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(134.0, 192.0, -46.0, -34.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(292.0, 300.0, -152.0, -60.0), 4.0, c["south"][1], studs=True)
        s.lay(h.r(284.0, 300.0, -162.0, -50.0), 2.0, c["south"][0], studs=True)
        s.lay(h.r(288.0, 300.0, -46.0, 46.0), 2.0, BLACK_SAND, studs=True)
        s.lay(h.r(0.0, HALF[0], -HALF[1], CANAL[0]), MOLE_Y, "#b8a8c4", studs=True)
        # the lit edges
        m, n = FAM[c["main"]]["neon"], FAM[c["second"]]["neon"]
        lip(h, "x", 12.0, 70.0, 134.0, 2.0, "z-", m)
        lip(h, "x", 34.0, 70.0, 134.0, 4.0, "z-", m)
        lip(h, "x", 34.0, 134.0, 192.0, 2.0, "z-", m)
        lip(h, "x", 46.0, 134.0, 192.0, 4.0, "z-", m, gaps=((148.8, 161.2),))
        lip(h, "x", 53.0, 0.0, 70.0, 2.0, "z-", LAMP)
        lip(h, "x", 56.5, 0.0, 70.0, 4.0, "z-", LAMP)
        lip(h, "z", 70.0, 12.0, 34.0, 2.0, "x-", m, gaps=((23.5, 31.5),))
        lip(h, "z", 70.0, 34.0, 53.0, 4.0, "x-", m)
        stairs = ((10.0, 22.0), (98.0, 110.0), (164.0, 176.0))
        lip(h, "x", STREETS[1], 0.0, 192.0, L2, "z-", LAMP, gaps=stairs)
        lip(h, "x", STREETS[2], 0.0, 192.0, L3, "z-", LAMP, gaps=stairs[:2] + ((135.0, 145.0),))
        lip(h, "x", STREETS[3], 0.0, 172.0, RIDGE, "z-", EMBER, gaps=stairs[:2])
        lip(h, "x", STREETS[3], 218.0, 300.0, RIDGE, "z-", FAM["ice"]["neon"])
        for z, y in ((78.0, 6.0), (94.0, 8.0), (110.0, 10.0), (122.0, 12.0)):
            lip(h, "x", z, 192.0, 300.0, y, "z-", FAM["ice"]["neon"])
        lip(h, "x", -12.0, 70.0, 134.0, 2.0, "z+", n)
        lip(h, "x", -34.0, 70.0, 134.0, 4.0, "z+", n)
        lip(h, "x", -34.0, 134.0, 192.0, 2.0, "z+", n)
        lip(h, "x", -46.0, 134.0, 192.0, 2.0, "z-", n, gaps=((150.8, 163.2),))
        lip(h, "x", -49.0, 70.0, 134.0, 4.0, "z-", n)
        lip(h, "x", -52.5, 70.0, 134.0, 2.0, "z-", n)
        lip(h, "z", 70.0, -34.0, -12.0, 2.0, "x-", n, gaps=((-31.5, -23.5),))
        lip(h, "z", 70.0, -49.0, -34.0, 4.0, "x-", n)
        lip(h, "z", 134.0, -49.0, -46.0, 4.0, "x+", n)
        # the stairs between the streets
        for x0, x1 in stairs:
            h.flight_z(78.0, STREETS[1], x0, x1, L1, L2, PALE_DARK, fill=L1, rise=1.4)
        for x0, x1 in stairs[:2]:
            h.flight_z(110.0, STREETS[2], x0, x1, L2, L3, PALE_DARK, fill=L2, rise=1.4)
            h.flight_z(146.0, STREETS[3], x0, x1, L3, RIDGE, BASALT_LIGHT, fill=L3, rise=1.4)


# ================================================================== furnace
def _furnace(b, pv: Paving) -> None:
    """The Great Furnace: a brick glass cone, the crucible hall inside it,
    its great pot and the iron the furnace blows its bubbles through; the
    annealing gallery round the wall sixteen up."""
    rng = random.Random(0xF0)
    holes = [(-8.0, 8.0, 27.0, 37.0, 0.0, 13.0), (-8.0, 8.0, -37.0, -27.0, 0.0, 13.0),
             (-4.0, 4.0, 27.0, 37.0, GALLERY_Y, DRUM_H), (-4.0, 4.0, -37.0, -27.0, GALLERY_Y, DRUM_H)]
    for sx in (-1, 1):
        lo, hi = sorted((sx * 26.0, sx * 37.0))
        holes += [(lo, hi, 6.0, 14.0, 0.0, 10.0), (lo, hi, -14.0, -6.0, 0.0, 10.0),
                  (lo, hi, -4.0, 4.0, GALLERY_Y, DRUM_H)]
    for k in range(4):
        ring_wall(b, 0.0, 0.0, R_OUT, R_IN, 6.0 * k, 6.0 * (k + 1), BRICKS, holes, rng=rng)
    # the cone, course on course, up to the chimney's mouth
    n = 16
    course = (CONE_TOP - DRUM_H) / n
    lava = [(-4.0, 4.0, 20.0, 37.0, 27.0, 34.0)]
    for k in range(n):
        ro = 35.0 - 25.0 * (k / (n - 1.0)) ** 0.92
        y = DRUM_H + course * k
        ring_wall(b, 0.0, 0.0, ro, ro - 4.5, y, y + course, BRICKS, lava if k < 3 else (),
                  band=4.0 if ro > 20.0 else 3.0, rng=rng)
        if k in (4, 8, 12):
            rim(b, 0.0, 0.0, ro, 0.5, y + 1.0, y + 2.4, IRON, band=4.0 if ro > 20.0 else 3.0,
                material="metal")
    rim(b, 0.0, 0.0, R_OUT, 0.5, DRUM_H - 1.6, DRUM_H, IRON, collide=False, material="metal",
        gaps=[(-6.0, 6.0, 30.0, 40.0), (-6.0, 6.0, -40.0, -30.0), (30.0, 40.0, -5.0, 5.0),
              (-40.0, -30.0, -5.0, 5.0)])
    ring_wall(b, 0.0, 0.0, 11.5, 6.0, CONE_TOP, CONE_TOP + 3.0, (BRICKS[3],), band=3.0)
    b.cyl([0.0, CONE_TOP - 0.6, 0.0], [11.6, 0.4, 11.6], MOLTEN, collide=False, material="neon")
    b.sphere([0.0, CONE_TOP + 1.0, 0.0], [22.0, 14.0, 22.0], EMBER, collide=False, material="neon", alpha=0.16)
    # the crucible hall's floor: brick, iron plates round the pot, the
    # runnels that carry the melt into both casting halls
    for sx in (-1, 1):
        pv.lay(rect(sx * 10.5, sx * R_IN, -0.8, 0.8), 0.0, MOLTEN, material="neon")
        for sz in (-1, 1):
            pv.lay(rect(sx * 10.5, sx * R_IN, sz * 0.8, sz * 1.6), 0.0, BASALT_DARK)
    for r in disc_rects(0.0, 0.0, 14.0):
        pv.lay(r, 0.0, IRON)
    for r in disc_rects(0.0, 0.0, R_IN):
        pv.lay(r, 0.0, BRICK_FLOOR, studs=True)
    # the great pot
    for r in disc_rects(0.0, 0.0, 10.5, band=3.0):
        slab(b, r, 1.4, 1.4, BASALT_LIGHT, studs=True)
    for r in disc_rects(0.0, 0.0, HEARTH_R, band=3.0):
        slab(b, r, 9.4, 8.0, BRICKS[3])
    rim(b, 0.0, 0.0, HEARTH_R, 0.5, 8.0, 10.2, IRON, band=3.0, material="metal")
    rim(b, 0.0, 0.0, HEARTH_R, 0.4, 3.6, 4.6, IRON, band=3.0, material="metal")
    for r in disc_rects(0.0, 0.0, 8.4, 5.4, band=1.5):
        box(b, r[0], r[1], 9.4, 9.5, r[2], r[3], MOLTEN, collide=False, material="neon")
    for r in disc_rects(0.0, 0.0, 5.4, band=1.5):
        box(b, r[0], r[1], 9.4, 9.6, r[2], r[3], WHITE_HOT, collide=False, material="neon")
    w = chord(HEARTH_R, 1.5)
    for facing, x, z in (("x+", w, 0.0), ("x-", -w, 0.0), ("z+", 0.0, 9.0), ("z-", 0.0, -9.0)):
        panel(b, x, 6.2, z, 3.6, 2.6, facing, MOLTEN, P + "fire", material="neon", d=0.16)
    # the giant's blowing iron, up through the chimney
    b.cyl([0.0, 53.0, 0.0], [1.9, 86.0, 1.9], IRON_LIGHT, material="metal")
    # four pot arches carry the gallery at the corners, columns between them
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted((sx * 16.6, sx * 22.4))
            z0, z1 = sorted((sz * 16.6, sz * 22.4))
            box(b, x0, x1, 0.0, GALLERY_Y - 1.2, z0, z1, BRICKS[1])
            for y in (1.2, 8.6):
                box(b, x0 - 0.3, x1 + 0.3, y, y + 0.7, z0 - 0.3, z1 + 0.3, IRON, collide=False,
                    material="metal")
            panel(b, sx * 16.6, 4.6, sz * 19.5, 3.6, 4.2, "x-" if sx > 0 else "x+", MOLTEN, P + "fire",
                  material="neon", d=0.16)
            panel(b, sx * 19.5, 4.6, sz * 16.6, 3.6, 4.2, "z-" if sz > 0 else "z+", MOLTEN, P + "fire",
                  material="neon", d=0.16)
            box(b, *sorted((sx * 10.5, sx * 12.5)), 0.0, GALLERY_Y - 1.2, *sorted((sz * 20.4, sz * 22.4)),
                IRON, material="metal")
            # a gaffer's bench: the arms the iron is rolled along, a bucket
            bx, bz = sx * 14.5, sz * 9.5
            b.box([bx, 1.5, bz], [6.0, 0.5, 1.6], TIMBER, studs=True)
            for dx in (-2.6, 2.6):
                b.box([bx + dx, 0.62, bz], [0.5, 1.24, 1.6], TIMBER_DARK)
                b.box([bx + dx, 1.95, bz + sz * 1.4], [0.4, 0.4, 2.6], IRON_LIGHT, material="metal")
        # blowpipes in racks between the doors to the casting hall
        for k in range(9):
            z = -4.4 + k * 1.1
            x = sx * (chord(R_IN, 2.0 if abs(z) < 4.0 else 6.0) - 0.22)
            b.box([x, 5.0, z], [0.24, 7.0, 0.24], IRON_LIGHT if k % 2 else "#b0a8c4", collide=False,
                  material="metal")
            b.box([x, 8.8, z], [0.3, 0.8, 0.5], (FAM["ruby"], FAM["amber"], FAM["aqua"])[k % 3]["neon"],
                  collide=False, material="neon")
    # the gallery: iron and timber round the wall, a railing over the hall
    for i, r in enumerate(disc_rects(0.0, 0.0, R_IN, GALLERY_R)):
        slab(b, r, GALLERY_Y, 1.2, TIMBER if i % 2 else TIMBER_DARK, studs=True)
    rim(b, 0.0, 0.0, GALLERY_R, 0.5, GALLERY_Y, GALLERY_Y + 2.6, IRON, material="metal")
    # finished pieces cooling on shelves along the gallery's wall
    for sx in (-1, 1):
        for sz in (-1, 1):
            for k, (x, z) in enumerate(((27.0, 9.6), (22.0, 17.6), (11.6, 26.0))):
                fx, fz = sx * x, sz * z
                b.box([fx, GALLERY_Y + 1.1, fz], [3.0, 2.2, 3.0], IRON, material="metal")
                f = FAM[("ruby", "amber", "violet") [k] if sx < 0 else ("cobalt", "aqua", "emerald")[k]]
                b.add(("bell", "flute", "teardrop")[k], [fx, GALLERY_Y + 3.6, fz], [2.0, 2.8, 2.0],
                      f["main"], collide=False, material="neon", alpha=0.75)
    # lamps under the gallery
    for sx in (-1, 1):
        for sz in (-1, 1):
            hanging_lamp(b, sx * 25.5, GALLERY_Y - 1.2, sz * 10.0, 1.6)
    # the horseshoe stair from the gallery down to the north yard
    box(b, -6.0, 6.0, GALLERY_Y - 1.2, GALLERY_Y, R_OUT, 44.0, IRON, studs=True, material="metal")
    for sx in (-1, 1):
        kit.flight(b, "x", sx * 6.0, sx * 24.0, 37.0, 44.0, GALLERY_Y, 0.0, PALE_DARK, fill=0.0)
        box(b, *sorted((sx * 5.4, sx * 6.0)), GALLERY_Y, GALLERY_Y + 2.4, R_OUT, 37.0, IRON, material="metal")
    for sx in (-1, 1):
        box(b, *sorted((sx * 4.2, sx * 6.0)), GALLERY_Y, GALLERY_Y + 2.4, 43.4, 44.0, IRON, material="metal")


def outside_drum(r: Rect) -> List[Rect]:
    """The part of ``r`` that is not inside the furnace's drum."""
    return carve(r, [(-chord(R_OUT, mid), chord(R_OUT, mid), z0, z1) for z0, z1, mid in bands(R_OUT)
                     if chord(R_OUT, mid) > 0])


def _hall(b, h: Half, pv: Paving) -> None:
    """A casting hall: the team musters between the moulds.  The melt comes
    in from the crucible hall along a trough to the casting table; the roof
    is stepped glass, lit from below by the fires, with an iron walk along
    its ridge."""
    c = SIDE[h.team]
    wx = HALL_X - 2.0
    for sz in (-1, 1):
        za, zb = sorted((sz * (HALL_Z - 2.0), sz * HALL_Z))
        for r in outside_drum(h.r(20.0, wx, za, zb)):
            pierced(b, r, 0.0, HALL_TIERS[0][2] - 1.2, BRICKS[1],
                    [(*h.xs(46.0, 56.0), za, zb, 0.0, 9.0)])
        # tall lit windows either side of the side door, inside and out
        for x in (37.0, 41.4, 60.0):
            hpanel(h, x, 6.4, sz * HALL_Z, 2.8, 6.6, "z+" if sz > 0 else "z-", MOLTEN, P + "lancet",
                   material="neon", d=0.16)
            hpanel(h, x, 6.4, sz * (HALL_Z - 2.0), 2.8, 6.6, "z-" if sz > 0 else "z+", MOLTEN,
                   P + "lancet", material="neon", d=0.16)
        # the roof's tiers: glass over iron
        for i, (z0, z1, top) in enumerate(HALL_TIERS[:3]):
            for r in outside_drum(h.r(20.0, wx, sz * z0, sz * z1)):
                slab(b, r, top, 1.2, ("#ff9a50", "#ffb060", "#ffc878")[i], material="glass", alpha=0.72)
            for x in (38.0, 46.0, 54.0, 62.0):
                hbox(h, x - 0.4, x + 0.4, top - 1.7, top - 1.2, sz * z0, sz * min(z1, HALL_Z - 2.0), IRON,
                     collide=False, material="metal")
        # the stack at each corner of the roof
        for x, topy, w in ((40.0, 38.0, 1.9), (47.5, 31.0, 1.6)):
            hbox(h, x - w, x + w, HALL_TIERS[0][2], topy, sz * 20.6 - w, sz * 20.6 + w, BRICKS[3])
            hbox(h, x - w - 0.5, x + w + 0.5, topy, topy + 1.4, sz * 20.6 - w - 0.5, sz * 20.6 + w + 0.5,
                 BRICKS[1])
            hbox(h, x - w + 0.5, x + w - 0.5, topy + 1.4, topy + 1.5, sz * 20.6 - w + 0.5,
                 sz * 20.6 + w - 0.5, MOLTEN, collide=False, material="neon")
            for y in (18.0, 25.0):
                hbox(h, x - w - 0.2, x + w + 0.2, y, y + 0.7, sz * 20.6 - w - 0.2, sz * 20.6 + w + 0.2,
                     IRON, collide=False, material="metal")
        # the outside stair up to the roof, and its landing
        h.flight_x(74.0, 60.0, sz * HALL_Z, sz * 31.0, 2.0, HALL_TIERS[0][2], IRON_LIGHT, fill=0.0,
                   lights=LAMP)
        hbox(h, 54.0, 60.0, HALL_TIERS[0][2] - 1.0, HALL_TIERS[0][2], sz * HALL_Z, sz * 31.0, IRON,
             studs=True, material="metal")
        for x in (54.6, 59.4):
            hbox(h, x - 0.5, x + 0.5, 0.0, HALL_TIERS[0][2] - 1.0, sz * 30.4 - 0.5, sz * 30.4 + 0.5, IRON,
                 material="metal")
    # the ridge walk
    for r in outside_drum(h.r(20.0, wx, -5.0, 5.0)):
        slab(b, r, RIDGE, 1.2, IRON, studs=True, material="metal")
    # the face onto the alley: a stepped gable, the great door in it
    for (z0, z1, top), col in zip(HALL_TIERS, (BRICKS[1], BRICKS[0], BRICKS[2], BRICKS[1])):
        for sz in (-1, 1):
            za, zb = sorted((sz * z0, sz * z1))
            head = top + 1.6 if z0 > 0 else RIDGE - 1.2
            pierced(b, h.r(wx, HALL_X, za, zb), 0.0, head, col, [(*h.xs(wx, HALL_X), -8.0, 8.0, 0.0, 11.0)])
            if z0 > 0:
                hbox(h, wx - 0.3, HALL_X + 0.3, head, head + 0.5, za, zb, c["trim"])
    for sz in (-1, 1):
        for z, y, w, hgt in ((11.4, 5.4, 3.0, 8.0), (16.0, 5.0, 3.0, 7.4), (20.6, 4.6, 3.0, 6.6)):
            hpanel(h, HALL_X, y, sz * z, w, hgt, "x+", MOLTEN, P + "lancet", material="neon", d=0.16)
            hpanel(h, wx, y, sz * z, w, hgt, "x-", MOLTEN, P + "lancet", material="neon", d=0.16)
        hbox(h, HALL_X, HALL_X + 0.7, 0.0, 11.0, sz * 8.0, sz * 9.0, c["trim"])
    hbox(h, HALL_X, HALL_X + 0.7, 11.0, 12.0, -9.0, 9.0, c["trim"])
    kit.board_letters(b, h.x(HALL_X), 13.5, 0.0, "FORNACE", 2.0, BRICKS[1], "#fff0d0",
                      facing=h.outward, solid=False, depth=0.16)
    # inside: the trough, the casting table, moulds, sand
    for r in outside_drum(h.r(20.0, 46.0, -1.5, 1.5)):
        slab(b, r, 2.2, 2.2, BASALT_LIGHT)
    for r in outside_drum(h.r(20.0, 46.0, -0.8, 0.8)):
        pv.lay(r, 2.2, MOLTEN, material="neon")
    hbox(h, 46.0, 53.0, 0.0, 2.6, -2.8, 2.8, IRON, material="metal", studs=True)
    hbox(h, 46.4, 52.6, 2.6, 2.7, -2.4, 2.4, EMBER, collide=False, material="neon")
    for r in outside_drum(h.r(20.0, HALL_X, -HALL_Z, HALL_Z)):
        pv.lay(r, 0.0, BRICK_FLOOR if h.sx < 0 else "#6a6890", studs=True)
    for x in (41.5, 50.5, 59.5):
        for sz in (-1, 1):
            b.muster(h.team, h.x(x), 0.0, sz * 14.6, h.yaw_out, size=6.0)
    strip_light(b, h.x(50.0), 0.0, RIDGE - 1.2, 22.0, "x", LAMP)
    h.sign(wx - 0.36, 12.6, 0.0, 11.0, 2.6, "sign_%s" % h.team, "x+")
    light_pool(b, h.x(40.0), 0.0, 0.0, 9.0, "ember", rz=6.0)


def _yard(b, h: Half, pv: Paving) -> None:
    """The yards round the furnace: brick setts, carts of cullet, and the
    way down to the Sand Cellars under its glass petals."""
    c = SIDE[h.team]
    x0, x1, z0, z1 = YARD_STAIR
    h.flight_x(x0, x1, z0, z1, 0.0, CELLAR_Y, PALE_DARK, fill=CELLAR_Y - 1.0, lights="#9fe8ff")
    for za, zb in ((z0 - 1.0, z0), (z1, z1 + 1.0)):
        hbox(h, x0, x1, 0.0, 2.6, za, zb, BASALT_LIGHT)
    hbox(h, x1, x1 + 1.0, 0.0, 2.6, z0 - 1.0, z1 + 1.0, BASALT_LIGHT)
    fams = (c["main"], c["second"], c["third"], c["main"])
    for k, x in enumerate((41.0, 48.0, 55.0, 62.0)):
        f = FAM[fams[k]]
        for z in (z0 - 0.5, z1 + 0.5):
            hbox(h, x - 0.3, x + 0.3, 2.6, 9.0, z - 0.3, z + 0.3, VERDIGRIS, material="metal")
        hrod(h, (x, 9.0, z0 - 0.5), (x, 11.6, (z0 + z1) / 2.0), 0.4, VERDIGRIS, material="metal")
        hrod(h, (x, 9.0, z1 + 0.5), (x, 11.6, (z0 + z1) / 2.0), 0.4, VERDIGRIS, material="metal")
        if k < 3:
            for z in (z0 - 0.5, z1 + 0.5):
                mid = (z0 + z1) / 2.0
                hrod(h, (x + 3.5, 9.1, z), (x + 3.5, 11.7, mid), 6.4, f["main"], d=0.16, material="neon",
                     alpha=0.5)
    hbox(h, x0 + 0.9, x0 + 1.1, 8.4, 9.0, z0 - 0.2, z1 + 0.2, VERDIGRIS, collide=False)
    hpanel(h, x0 + 0.9, 7.6, (z0 + z1) / 2.0, 8.0, 1.6, "x-", "#2a2440",
           kit.sign_decal("SAND CELLARS", "#2a2440", "#ffe0a0", 5.0))
    # setts in the yards
    for za, zb in ((HALL_Z, 53.0), (CANYON[2], -HALL_Z)):
        for r in outside_drum(h.r(0.0, 70.0, za, zb)):
            for p in carve(r, [h.r(x0, x1 + 1.0, z0 - 1.0, z1 + 1.0)]):
                pv.lay(p, 0.0, mix(c["street2"], BRICK_FLOOR, 0.35), studs=True)
    # carts of cullet and crates: cover
    for x, z, fam in ((30.0, -48.0, c["main"]), (62.0, -44.0, c["second"]), (24.0, 50.0, c["third"]),
                      (54.0, 47.5, c["main"])):
        _cart(h, x, z, 0.0, fam)
    for x, z in ((40.0, -36.0), (18.0, -52.0), (66.0, 47.0)):
        _crate(h, x, z, 0.0)
    lamp(b, h.x(28.0), 0.0, 40.0 if False else 29.5, 9.0)
    lamp(b, h.x(28.0), 0.0, -38.0, 9.0)
    lamp(b, h.x(56.0), 0.0, -52.0, 9.0)


def _cart(h: Half, x, z, y, fam) -> None:
    """A two-wheeled barrow heaped with broken glass."""
    f = FAM[fam]
    h.box(x, y + 1.9, z, 6.0, 2.0, 4.0, TIMBER, studs=True)
    for dz in (-2.25, 2.25):
        h.cyl(x, y + 1.2, z + dz, 2.4, 0.4, 2.4, TIMBER_DARK, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    h.box(x, y + 0.45, z, 0.6, 0.9, 3.6, TIMBER_DARK)
    for dx in (-1.6, 0.4, 1.8):
        h.box(x + dx, y + 3.3, z + dx * 0.3, 1.6, 1.3, 2.2, (f["main"], f["light"], f["neon"])[int(dx) % 3],
              collide=False, material="neon", alpha=0.85, r=[0.3, dx * 2.0, 0.4])


def _crate(h: Half, x, z, y, s=4.0) -> None:
    """A straw-packed crate of finished glass."""
    h.box(x, y + s / 2.0, z, s, s, s, TIMBER, studs=True)
    for facing, dx, dz in (("z+", 0.0, 1.0), ("z-", 0.0, -1.0), ("x+", 1.0, 0.0), ("x-", -1.0, 0.0)):
        hpanel(h, x + dx * s / 2.0, y + s / 2.0, z + dz * s / 2.0, s * 0.9, s * 0.9, facing, TIMBER,
               P + "fragile", d=0.1)


# ================================================================== cellars
RAMP = {"red": ("#9a5aff", "#d84ae8", "#ff4696", "#ff3c48", "#ff6e2c", "#ffa228", "#ffd83c"),
        "blue": ("#9a5aff", "#6a5cff", "#3e78ff", "#2ab0ff", "#24dce4", "#24e0a4", "#8cec52")}


def hue(team: str, x: float) -> str:
    """The spectrum along the cellars: violet under the furnace, out to
    amber at red's end and green at blue's."""
    ramp = RAMP[team]
    u = max(0.0, min(0.9999, x / 262.0)) * (len(ramp) - 1)
    i = int(u)
    return mix(ramp[i], ramp[i + 1], u - i)


def bottles(h: Half, x, z, w, facing, y0=CELLAR_Y + 1.2, y1=CEIL_Y - 1.6, col="") -> None:
    """A wall of bottles with the light behind it."""
    hpanel(h, x, (y0 + y1) / 2.0, z, w, y1 - y0, facing, col or hue(h.team, x), P + "bottles",
           material="neon", d=0.14)


def _cellars(b, h: Half, pv: Paving) -> None:
    """The Sand Cellars, twenty under the ground and well lit: the old
    casting pit under the furnace, the colour library, the fish vault
    under the pond, the root cellar under the Mother Tree."""
    wall, floor = CELLAR, CELLAR_FLOOR
    y0, y1 = CELLAR_Y, CEIL_Y

    def floor_at(x0, x1, z0, z1, col=floor):
        slab(b, h.r(x0, x1, z0, z1), y0, 1.0, col, studs=True)

    def w_x(z0, x0, x1, holes=()):          # a wall along x, one thick, from z0 up
        lo, hi = h.xs(x0, x1)
        holed_wall(b, "x", z0 + 0.5, 1.0, lo, hi, y0, y1, wall,
                   holes=[(*h.xs(a, c), y0 - 1.0, y1) for a, c in holes])

    def w_z(x0, z0, z1, holes=()):
        lo, hi = h.xs(x0, x0 + 1.0)
        holed_wall(b, "z", (lo + hi) / 2.0, 1.0, z0, z1, y0, y1, wall,
                   holes=[(a, c, y0 - 1.0, y1) for a, c in holes])
    # floors
    for r in ((0.0, 31.0, -24.0, 24.0), (31.0, 128.0, -12.0, 12.0), (64.0, 74.0, 12.0, 40.0),
              (TUNNEL[0], TUNNEL[1], CANYON[2], -12.0), (128.0, VAULT[1], -VAULT[2], VAULT[2]),
              (196.0, 212.0, -8.0, 8.0), (212.0, 246.0, -16.0, 16.0)):
        floor_at(*r)
    # walls
    w_x(24.0, 0.0, 31.0)
    w_x(-25.0, 0.0, 31.0)
    w_z(30.0, 12.0, 24.0)
    w_z(30.0, -24.0, -12.0)
    w_x(12.0, 31.0, 127.0, holes=((64.0, 74.0),))
    w_x(-13.0, 31.0, 127.0, holes=(TUNNEL,))
    w_z(63.0, 13.0, YARD_STAIR[2] - 1.0)
    w_x(YARD_STAIR[2] - 1.0, YARD_STAIR[0], 64.0)
    w_x(40.0, YARD_STAIR[0], 75.0)
    w_z(74.0, 13.0, 40.0)
    w_z(TUNNEL[0] - 1.0, CANYON[2] + 1.0, -13.0)
    w_z(TUNNEL[1], CANYON[2] + 1.0, -13.0)
    w_z(127.0, 12.0, 41.0)
    w_z(127.0, -41.0, -12.0)
    w_x(40.0, 128.0, 197.0, holes=(VAULT_N[:2],))
    w_x(-41.0, 128.0, 197.0, holes=(VAULT_S[:2],))
    w_z(196.0, 8.0, 40.0)
    w_z(196.0, -40.0, -8.0)
    for x in (VAULT_N[0] - 1.0, VAULT_N[1]):
        w_z(x, 41.0, VAULT_N[3])
    for x in (VAULT_S[0] - 1.0, VAULT_S[1]):
        w_z(x, VAULT_S[2], -41.0)
    w_x(8.0, 197.0, 211.0)
    w_x(-9.0, 197.0, 211.0)
    w_z(211.0, 8.0, 17.0)
    w_z(211.0, -17.0, -8.0)
    w_x(16.0, 212.0, 247.0)
    w_x(-17.0, 212.0, 247.0)
    w_z(246.0, 5.0, 16.0)
    w_z(246.0, -16.0, -5.0)
    w_x(5.0, 247.0, GH_STAIR[1])
    w_x(-6.0, 247.0, GH_STAIR[1])
    # stairs
    h.flight_z(40.0, VAULT_N[3], VAULT_N[0], VAULT_N[1], y0, L1, PALE_DARK, fill=y0 - 1.0, lights="#9fe8ff")
    h.flight_z(-40.0, VAULT_S[2], VAULT_S[0], VAULT_S[1], y0, 0.0, PALE_DARK, fill=y0 - 1.0, lights="#9fe8ff")
    h.flight_x(GH_STAIR[0], GH_STAIR[1], GH_STAIR[2], GH_STAIR[3], y0, PODIUM_Y, PALE_DARK, fill=y0 - 1.0,
               lights=FAM[SIDE[h.team]["main"]]["neon"])
    h.flight_z(-56.0, CANYON[2], TUNNEL[0], TUNNEL[1], y0, PIT_Y, PALE_DARK, fill=y0)
    # --- the colour library: bays of backlit bottles through the spectrum
    piers = (40.0, 57.0, 80.0, 100.0, 117.0)
    for x in piers:
        for sz in (-1, 1):
            hbox(h, x - 1.2, x + 1.2, y0, y1 - 1.6, sz * 7.0, sz * 9.4, BASALT_LIGHT)
            hbox(h, x - 1.5, x + 1.5, y0, y0 + 1.0, sz * 6.7, sz * 9.7, BASALT, collide=False)
        hbox(h, x - 1.2, x + 1.2, y1 - 1.6, y1, -12.0, 12.0, BASALT_LIGHT)
        hanging_lamp(b, h.x(x), y1 - 1.6, 0.0, 0.8, hue(h.team, x), 1.4)
    north = ((32.6, 38.4), (41.8, 55.2), (58.8, 63.4), (74.6, 78.4), (81.6, 98.4), (101.8, 115.2), (118.8, 126.4))
    south = ((32.6, 38.4), (41.8, 55.2), (58.8, 78.4), (95.2, 98.4), (101.8, 115.2), (118.8, 126.4))
    for spans, sz in ((north, 1), (south, -1)):
        for a, c in spans:
            bottles(h, (a + c) / 2.0, sz * 12.0, c - a, "z-" if sz > 0 else "z+")
    for x in (48.0, 90.0, 108.0):
        light_pool(b, h.x(x), y0, 0.0, 7.0, SIDE[h.team]["main"] if x > 60 else "violet")
    # the sand cart's rails along the north aisle, sleepers and all
    for z in (9.9, 11.3):
        hbox(h, 33.0, 63.0, y0 + 0.12, y0 + 0.36, z - 0.12, z + 0.12, IRON_LIGHT, collide=False,
             material="metal")
        hbox(h, 75.0, 126.0, y0 + 0.12, y0 + 0.36, z - 0.12, z + 0.12, IRON_LIGHT, collide=False,
             material="metal")
    for k in range(24):
        x = 34.0 + k * 4.0
        if 62.0 < x < 76.0:
            continue
        hbox(h, x - 0.4, x + 0.4, y0, y0 + 0.12, 9.6, 11.6, TIMBER_DARK, collide=False)
    # barrels of sand and pigment between the piers: cover
    for x, z, k in ((48.0, -9.4, 0), (51.4, -9.8, 1), (107.0, -9.6, 2), (111.0, -9.4, 0), (90.0, 5.6, 1)):
        h.cyl(x, y0 + 1.9, z, 3.4, 3.8, 3.4, TIMBER)
        h.cyl(x, y0 + 3.86, z, 2.8, 0.14, 2.8, (SILICA, hue(h.team, x), hue(h.team, x + 60.0))[k],
              collide=False)
        for y in (0.8, 3.0):
            h.cyl(x, y0 + y, z, 3.55, 0.3, 3.55, IRON, collide=False)
    # --- the old casting pit under the furnace
    for x in (15.0,):
        for sz in (-1, 1):
            hbox(h, x - 1.6, x + 1.6, y0, y1, sz * 14.0 - 1.6, sz * 14.0 + 1.6, BASALT_LIGHT)
            hanging_lamp(b, h.x(22.0), y1, sz * 17.0, 1.6, "#d8a8ff", 1.8)
    for sz in (-1, 1):
        bottles(h, 15.4, sz * 24.0, 28.8, "z-" if sz > 0 else "z+", col=RAMP["red"][0])
        bottles(h, 30.0, sz * 18.0, 11.4, "x-", col=mix(RAMP["red"][0], hue(h.team, 40.0), 0.6))
    # --- the fish vault: columns under the pond's frame, bubbling flasks
    for x in (139.0, 161.0, 183.0):
        for sz in (-1, 1):
            hbox(h, x - 1.2, x + 1.2, y0, y1, sz * 28.4 - 1.2, sz * 28.4 + 1.2, BASALT_LIGHT)
    for sz in (-1, 1):
        for x0, x1 in ((129.0, 149.0 if sz > 0 else 151.0), (161.0 if sz > 0 else 163.0, 195.4)):
            bottles(h, (x0 + x1) / 2.0, sz * 40.0, x1 - x0, "z-" if sz > 0 else "z+")
        bottles(h, 128.0, sz * 26.4, 26.6, "x+")
        bottles(h, 196.0, sz * 24.4, 30.4, "x-")
        for x in (134.0, 172.0, 190.0):
            hanging_lamp(b, h.x(x), y1, sz * 34.0, 1.4, hue(h.team, x), 1.6)
    for x, z in ((146.0, -14.0), (176.0, 13.0), (164.0, -33.0), (138.0, 20.0)):
        # demijohns as tall as a man in their baskets
        h.cyl(x, y0 + 1.5, z, 5.0, 3.0, 5.0, TIMBER, studs=True)
        h.sphere(x, y0 + 4.4, z, 5.2, 5.2, 5.2, FAM[SIDE[h.team]["second"]]["main"], material="neon", alpha=0.5)
        h.cyl(x, y0 + 7.4, z, 1.3, 1.8, 1.3, FAM[SIDE[h.team]["second"]]["light"], collide=False,
              material="neon", alpha=0.6)
    for z in (-7.0, 7.0):
        hbox(h, 129.0, 195.0, y0, y0 + 0.08, z - 0.4, z + 0.4, FAM["ice"]["neon"], collide=False,
             material="neon")
    # --- the root cellar: the Mother Tree's roots come through its ceiling
    f = FAM[SIDE[h.team]["main"]]
    rng = random.Random(77)
    for k in range(14):
        a = k * math.tau / 14.0 + 0.2
        r1, r2 = rng.uniform(5.0, 8.0), rng.uniform(9.0, 15.0)
        px, pz = 229.0 + math.cos(a) * r1, math.sin(a) * r1
        qx = max(213.0, min(245.0, 229.0 + math.cos(a) * r2))
        qz = max(-15.2, min(15.2, math.sin(a) * r2))
        hrod(h, (229.0, y1 - 0.3, 0.0), (px, y1 - 1.6, pz), 1.5, f["neon"], material="neon", alpha=0.8)
        hrod(h, (px, y1 - 1.6, pz), (qx, y1 - rng.uniform(3.4, 5.4), qz), 0.9, f["main"], material="neon",
             alpha=0.8)
    h.sphere(229.0, y1 - 0.6, 0.0, 9.0, 5.0, 9.0, f["neon"], collide=False, material="neon", alpha=0.85)
    light_pool(b, h.x(229.0), y0, 0.0, 14.0, f["pool"])
    for sz in (-1, 1):
        bottles(h, 229.0, sz * 16.0, 33.0, "z-" if sz > 0 else "z+")
        bottles(h, 204.0, sz * 8.0, 13.4, "z-" if sz > 0 else "z+")
        hbox(h, 219.0, 225.0, y0, y0 + 2.6, sz * 10.0 - 1.4, sz * 10.0 + 1.4, TIMBER, studs=True)
        h.cyl(238.0, y0 + 1.9, sz * 11.0, 3.4, 3.8, 3.4, TIMBER)
    # --- the lights along the runs that have no bottles
    for x, z, ax in ((69.0, 26.0, "x"), (89.0, -28.0, "x"), (89.0, -44.0, "x"), (155.0, 41.5, "x"),
                     (157.0, -41.5, "x")):
        strip_light(b, h.x(x), z, y1, 6.0, ax, "#bfe8ff")
    for z in (20.0, 34.0):
        bottles(h, 74.0, z, 9.0, "x-", col=hue(h.team, 74.0))
    for z in (-24.0, -40.0):
        for x, facing in ((TUNNEL[0], "x+"), (TUNNEL[1], "x-")):
            bottles(h, x, z, 10.0, facing, col=hue(h.team, 90.0))


# ============================================================ the middle lane
def cloche(h: Half, x, z, y, fam, seed=0) -> None:
    """A seedling under a glass bell on a stone plinth: cover, and a nursery."""
    f = FAM[fam]
    hbox(h, x - 2.6, x + 2.6, y, y + 1.6, z - 2.6, z + 2.6, SILICA_SHADE, studs=True)
    hbox(h, x - 2.9, x + 2.9, y, y + 0.5, z - 2.9, z + 2.9, BASALT_LIGHT, collide=False)
    h.cyl(x, y + 3.5, z, 4.6, 3.8, 4.6, "#e8f8ff", material="glass", alpha=0.26)
    h.b.add("hemi", [h.x(x), y + 6.1, z], [4.0, 1.5, 4.0], "#e8f8ff", collide=False, material="glass", alpha=0.3)
    h.sphere(x, y + 7.1, z, 0.8, 0.8, 0.8, f["neon"], collide=False, material="neon")
    h.box(x, y + 2.7, z, 0.3, 2.2, 0.3, f["core"], collide=False, material="neon")
    for k in range(5):
        a = k * math.tau / 5.0 + seed
        hrod(h, (x, y + 2.8, z), (x + math.cos(a) * 1.5, y + 4.0 - 0.4 * (k % 2), z + math.sin(a) * 1.5), 0.8,
             (f["main"], f["neon"])[k % 2], kind="leaf", d=0.14, material="neon", alpha=0.9)
    h.sphere(x, y + 4.4, z, 1.1, 1.1, 1.1, f["neon"], collide=False, material="neon", alpha=0.8)


def hedge(h: Half, x0, x1, z0, z1, y, fam, hgt=2.6) -> None:
    """A clipped hedge of glass bricks: chest-high cover that glows a little."""
    f = FAM[fam]
    along = x1 - x0 >= z1 - z0
    n = max(1, int(round(((x1 - x0) if along else (z1 - z0)) / 3.0)))
    hbox(h, x0 + 0.3, x1 - 0.3, y, y + hgt - 0.3, z0 + 0.3, z1 - 0.3, f["deep"], material="neon")
    for i in range(n):
        if along:
            a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            r = (a + 0.05, c - 0.05, z0, z1)
        else:
            a, c = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            r = (x0, x1, a + 0.05, c - 0.05)
        top = y + hgt + (0.0, 0.35, 0.15)[i % 3]
        hbox(h, r[0], r[1], y, top, r[2], r[3], (f["main"], f["light"], f["neon"])[i % 3], collide=False,
             material="glass", alpha=0.62)


def _alley(b, h: Half, pv: Paving) -> None:
    """The alley of trees from the casting hall to the pond: a pale path in
    black sand, seedlings under bells for cover, and halfway along it the
    First Tree, which cracked in the great frost and still has a light in
    it."""
    c = SIDE[h.team]
    # the path splits round the old stump
    for r in ((66.0, 95.0, -5.0, 5.0), (111.0, 134.0, -5.0, 5.0), (95.0, 111.0, -10.6, -5.0),
              (95.0, 111.0, 5.0, 10.6)):
        pv.lay(h.r(*r), 0.0, PALE, studs=True)
    for r in ((66.0, 94.0, -6.0, 6.0), (112.0, 134.0, -6.0, 6.0), (94.0, 112.0, -11.6, 11.6)):
        pv.lay(h.r(*r), 0.0, PALE_DARK)
    pv.lay(h.r(70.0, 134.0, -12.0, 12.0), 0.0, BLACK_SAND, studs=True)
    pv.lay(h.r(66.0, 70.0, -24.0, 24.0), 0.0, BLACK_SAND, studs=True)
    # -- the First Tree
    x, f = 103.0, FAM["violet"]
    for k, (w, y0, y1) in enumerate(((10.0, 0.0, 1.2), (8.4, 1.2, 3.4), (7.0, 3.4, 6.4))):
        hbox(h, x - w / 2.0, x + w / 2.0, y0, y1, -w / 2.0, w / 2.0, ("#5a4a86", "#6e5aa0", "#8470b8")[k],
             studs=True)
    hbox(h, x - 2.6, x + 0.4, 6.4, 9.6, -2.6, 1.0, "#8470b8", studs=True)
    hbox(h, x + 0.8, x + 2.8, 6.4, 7.8, -0.6, 2.6, "#6e5aa0", studs=True)
    for sz, y0, y1, w in ((-1, 1.3, 3.3, 1.2), (1, 1.3, 3.3, 0.8)):
        hpanel(h, x + sz * 1.2, (y0 + y1) / 2.0, sz * 4.2, w, y1 - y0, "z+" if sz > 0 else "z-", f["neon"],
               material="neon", d=0.1)
    for facing, sgn in (("x+", 1.0), ("x-", -1.0)):
        for k, (y, z, w, hh) in enumerate(((2.2, 0.8, 0.7, 2.0), (4.6, -0.2, 0.9, 2.2), (5.4, 1.0, 0.5, 1.2))):
            hpanel(h, x + sgn * (4.2 if y < 3.4 else 3.5), y, z * sgn, w, hh, facing, f["neon"], material="neon",
                   d=0.1)
    # new shoots out of the old wood
    for k, (dx, dz, y, fam) in enumerate(((2.0, 1.6, 7.8, c["main"]), (-1.4, -1.0, 9.6, c["second"]),
                                         (-3.6, 3.0, 3.4, c["third"]))):
        g = FAM[fam]
        h.box(x + dx, y + 1.1, dz, 0.3, 2.2, 0.3, g["core"], collide=False, material="neon")
        for j in range(3):
            a = j * 2.1 + k
            hrod(h, (x + dx, y + 1.6, dz), (x + dx + math.cos(a) * 1.5, y + 2.6, dz + math.sin(a) * 1.5), 1.0,
                 g["main"], kind="leaf", d=0.14, material="neon", alpha=0.9)
        h.sphere(x + dx, y + 2.6, dz, 1.0, 1.0, 1.0, g["neon"], collide=False, material="neon", alpha=0.85)
    light_pool(b, h.x(x), 0.0, 0.0, 11.0, "violet")
    hpanel(h, x - 4.2, 2.5, -2.4, 2.6, 1.2, "x-", "#e8d8a0",
           kit.sign_decal("THE FIRST TREE", "#e8d8a0", "#3a2a4a", 2.2))
    # bells, staggered down both sides
    for k, (cx, cz) in enumerate(((78.0, 9.0), (86.0, -9.0), (119.0, 9.0), (127.0, -9.0))):
        cloche(h, cx, cz, 0.0, (c["main"], c["second"], c["third"], c["main"])[k], k)
    # hedges along the first step of each bank, open at the paths
    for x0, x1 in ((76.0, 88.0), (96.0, 110.0), (118.0, 130.0)):
        hedge(h, x0, x1, 12.4, 14.0, 2.0, c["main"])
        hedge(h, x0, x1, -14.0, -12.4, 2.0, c["second"])
    for x in (74.0, 92.0, 114.0, 132.0):
        for sz in (-1, 1):
            lamp(b, h.x(x), 2.0, sz * 15.6, 7.0)


def _pond(b, h: Half, pv: Paving) -> None:
    """The mirror pond: four units of set glass with the fish still in it --
    and it is the ceiling of the fish vault, so the light comes up through
    it from below."""
    x0, x1, z0, z1 = POND
    f = FAM["aqua"]
    b.box([h.x((x0 + x1) / 2.0), (CEIL_Y + POND_Y) / 2.0, 0.0], [x1 - x0, POND_Y - CEIL_Y, z1 - z0], "#58d8e8",
          material="glass", alpha=0.34)
    # the lip of the hole, stone below the turf, with a lit edge
    for (ax, at, lo, hi, facing) in (("x", z0, x0, x1, "z+"), ("x", z1, x0, x1, "z-"), ("z", x0, z0, z1, "x+"),
                                     ("z", x1, z0, z1, "x-")):
        lip(h, ax, at, lo, hi, 0.0, facing, f["neon"])
        m = (lo + hi) / 2.0
        if ax == "x":
            hpanel(h, m, -1.24, at, hi - lo, 1.5, facing, SILICA_SHADE)
        else:
            hpanel(h, at, -1.24, m, hi - lo, 1.5, facing, SILICA_SHADE)
    # the bank round it (the grand stair comes down on one side of it)
    pv.keep_off(h.r(184.0, 192.0, -15.0, 15.0), 0.0)
    for r in ((134.0, 138.0, -34.0, 34.0), (184.0, 192.0, -34.0, 34.0), (138.0, 184.0, 28.0, 34.0),
              (138.0, 184.0, -34.0, -28.0)):
        pv.lay(h.r(*r), 0.0, PALE if r[1] - r[0] < 9.0 else mix(PALE, BLACK_SAND, 0.35), studs=True)
    # the shoal, mid-turn, and the old one in the middle
    rng = random.Random(0xF15)
    for k in range(17):
        a = k * math.tau / 17.0 + rng.uniform(-0.1, 0.1)
        rx, rz = rng.uniform(13.0, 20.0), rng.uniform(15.0, 25.0)
        px, pz = 161.0 + math.cos(a) * rx, math.sin(a) * rz
        sow(h, "fish", px, rng.uniform(-4.6, -3.4), pz, rng.uniform(1.5, 2.1), "amber", k % 5,
            round(-a - math.pi / 2.0 + rng.uniform(-0.3, 0.3), 2), 0)
    sow(h, "fish", 158.0, -4.0, 6.0, 3.4, "cobalt", 5, 0.5 if h.sx > 0 else math.pi - 0.5, 1)
    # the duck nobody noticed in time
    h.box(176.0, -3.6, -20.0, 1.6, 1.0, 1.2, "#ffd23a", collide=False)
    h.box(176.7, -2.75, -20.0, 0.8, 0.8, 0.8, "#ffd23a", collide=False)
    h.box(177.2, -2.8, -20.0, 0.4, 0.24, 0.5, "#ff8a2a", collide=False)
    # -- the splash that never fell: a crown of glass round a lit core
    sx_, y = 161.0, POND_Y
    h.cyl(sx_, y + 3.0, 0.0, 4.6, 6.0, 4.6, "#c8fbff", material="neon", alpha=0.55)
    sow(h, "splash", sx_, y, 0.0)
    # lotus blossoms with a lamp in each, on their pads: cover on the ice
    for k, (px, pz) in enumerate(((147.0, -15.0), (149.0, 14.0), (174.0, -13.0), (173.0, 16.0))):
        g = FAM[(SIDE[h.team]["main"], SIDE[h.team]["second"])[k % 2]]
        h.cyl(px, y + 0.3, pz, 8.4, 0.6, 8.4, FAM["emerald"]["deep"], studs=True)
        h.cyl(px, y + 2.4, pz, 4.4, 3.6, 4.4, g["neon"], material="neon", alpha=0.6)
        sow(h, "lotus", px, y, pz, 1.0, (SIDE[h.team]["main"], SIDE[h.team]["second"])[k % 2])
    for px, pz, r in ((143.0, 4.0, 4.0), (156.0, -22.0, 5.0), (166.0, 23.0, 4.6), (180.0, 2.0, 3.8),
                      (142.0, -24.0, 3.6), (180.0, -25.0, 3.2)):
        h.cyl(px, y + 0.1, pz, 2 * r, 0.2, 2 * r, FAM["emerald"]["main"], collide=False, material="neon", alpha=0.5)
    # bulrushes in the corners
    for px, pz in ((140.0, 26.0), (182.0, 26.0), (140.0, -26.0), (182.0, -26.0), (161.0, 27.0), (161.0, -27.0)):
        sow(h, "rushes", px, y, pz)


def _podium(b, h: Half, pv: Paving) -> None:
    """The glasshouse's terrace: a plinth of silica stone four up, the grand
    stair to it from the pond, balustrades of blown balusters."""
    c = SIDE[h.team]
    x0, x1, zz = PODIUM
    f = FAM[c["main"]]
    for r in carve(h.r(x0, x1, -zz, zz), [h.r(*GH_STAIR)]):
        slab(b, r, PODIUM_Y, PODIUM_Y, SILICA_SHADE, studs=True)
    # the grand stair, a lit nosing on every step
    for i in range(4):
        a = 184.0 + 2.0 * i
        hbox(h, a, a + 2.0, 0.0, 1.0 * (i + 1), -13.0, 13.0, (SILICA, SILICA_SHADE)[i % 2])
        hpanel(h, a, 1.0 * (i + 1) - 0.25, 0.0, 25.0, 0.3, "x-", f["neon"], material="neon", d=0.1)
    for sz in (-1, 1):
        hbox(h, 184.0, 192.0, 0.0, 5.4, *sorted((sz * 13.0, sz * 15.0)), BASALT_LIGHT)
        hbox(h, 183.6, 192.0, 5.4, 6.0, *sorted((sz * 12.7, sz * 15.3)), SILICA)
        # an urn of flowers on each newel
        h.cyl(185.6, 7.0, sz * 14.0, 1.8, 2.0, 1.8, f["main"], material="neon", alpha=0.8)
        for k in range(3):
            posy(h, 185.6, sz * 14.0, 7.8, 0.8, (c["main"], c["second"], c["third"])[k], k * 2)
        # side steps where the terrace's flanks meet the banks
        lip(h, "z", x0, *sorted((sz * 15.0, sz * 34.0)), PODIUM_Y, "x-", f["neon"])
        lip(h, "z", x0, *sorted((sz * 34.0, sz * 46.0)), PODIUM_Y, "x-", f["neon"])
    for za, zb in ((15.6, 44.0), (-44.0, -15.6)):
        balustrade(h, "z", x0 + 1.0, za, zb, PODIUM_Y, c)
    lip(h, "x", -zz, x0, x1, PODIUM_Y, "z-", f["neon"], gaps=((224.0, 238.0),))
    lip(h, "z", x1, -zz, zz, PODIUM_Y, "x+", f["neon"])
    # steps down off the south side and out of the back
    for i in range(2):
        hbox(h, 224.0, 238.0, 0.0, 2.7 - 1.35 * i, -zz - 2.0 * (i + 1), -zz - 2.0 * i, (SILICA_SHADE, SILICA)[i])
        hbox(h, x1 + 2.0 * i, x1 + 2.0 * (i + 1), 0.0, 3.34 - 0.67 * i, -9.0, 9.0, (SILICA_SHADE, SILICA)[i])
    balustrade(h, "x", -zz + 1.0, 194.0, 222.0, PODIUM_Y, c)
    balustrade(h, "x", -zz + 1.0, 240.0, 286.0, PODIUM_Y, c)
    for za, zb in ((11.0, 44.0), (-44.0, -11.0)):
        balustrade(h, "z", x1 - 1.0, za, zb, PODIUM_Y, c)
    # the walk round the house: slabs with a border, beds against the glass
    for r in ((192.0, 196.0, -10.0, 10.0),):
        pv.lay(h.r(*r), PODIUM_Y, f["light"], studs=True)
    for k in range(9):
        x = 200.0 + 9.0 * k
        for sz in (-1, 1):
            if 222.0 < x < 240.0:
                continue
            (posy if k % 2 else tuft)(h, x, sz * 40.6, PODIUM_Y, 1.0, (c["main"], c["second"], c["third"])[k % 3], k)
    for x, z in ((194.4, 30.0), (194.4, -30.0), (284.0, 24.0), (284.0, -24.0)):
        lamp(b, h.x(x), PODIUM_Y, z, 8.0)


def balustrade(h: Half, axis, at, lo, hi, y, c, hgt=2.8) -> None:
    """A balustrade: a rail on blown balusters, solid as a wall to a body."""
    if axis == "x":
        hbox(h, lo, hi, y + hgt - 0.5, y + hgt, at - 0.6, at + 0.6, SILICA)
        hbox(h, lo, hi, y, y + 0.5, at - 0.6, at + 0.6, SILICA)
        hbox(h, lo, hi, y + 0.5, y + hgt - 0.5, at - 0.12, at + 0.12, "#e8f8ff", material="glass", alpha=0.25)
    else:
        hbox(h, at - 0.6, at + 0.6, y + hgt - 0.5, y + hgt, lo, hi, SILICA)
        hbox(h, at - 0.6, at + 0.6, y, y + 0.5, lo, hi, SILICA)
        hbox(h, at - 0.12, at + 0.12, y + 0.5, y + hgt - 0.5, lo, hi, "#e8f8ff", material="glass", alpha=0.25)
    drops(h, axis, at, lo, hi, y + 1.35, c["main"], c["second"])


# ============================================================ the glasshouse
BAYS = (196.0, 210.0, 224.0, 238.0, 252.0, 266.0, 280.0)
CLERE = (20.0, 28.0, 35.0, 42.0)          # the rows of the clerestory
VAULT_RISE = 18.0
NEST_Y = 32.0


def stained(rng, c) -> Tuple[str, float]:
    """A pane's tint and how clear it is: mostly clear glass, some of it in
    the house's own colours."""
    k = rng.random()
    if k < 0.34:
        return "#e8f8ff", 0.16
    if k < 0.56:
        return FAM[c["main"]]["light"], 0.3
    if k < 0.74:
        return FAM[c["main"]]["main"], 0.42
    if k < 0.88:
        return FAM[c["second"]]["main"], 0.4
    return FAM[c["third"]]["light"], 0.34


def _glasshouse(b, h: Half, pv: Paving) -> None:
    """The glasshouse: a conservatory the size of a cathedral, nave and
    aisles, that the Mother Tree has long outgrown -- she has gone up through
    the roof.  Ways in: the great door from the pond, a door in each aisle,
    the garden door behind, the stair out of the root cellar, and from above,
    where the clerestory has lost its panes, across the crown deck and down
    through the hole she left for herself."""
    c = SIDE[h.team]
    tint = random.Random(0x61A + h.sx)       # (colours may differ; what is there may not)
    y0 = PODIUM_Y
    x0, x1, zo = HOUSE
    zn = NAVE_Z

    def pane(px0, px1, py0, py1, pz0, pz1, gone=False, solid=True):
        if gone:
            return
        col, a = stained(tint, c)
        hbox(h, px0, px1, py0, py1, pz0, pz1, col, material="glass", alpha=a, collide=solid)
    # --- the aisle walls: a stone dado, then glass between white iron posts
    broken = {(1, 1, 0, 1), (-1, 1, 1, 0), (1, 4, 1, 1), (-1, 5, 0, 1), (1, 5, 0, 0), (-1, 0, 1, 1)}
    for sz in (-1, 1):
        za, zb = sorted((sz * (zo - 1.0), sz * zo))
        for i in range(len(BAYS)):
            hbox(h, BAYS[i] - 0.7, BAYS[i] + 0.7, y0, DECK_Y - 1.2, *sorted((sz * (zo - 1.3), sz * (zo + 0.3))),
                 WHITE_IRON)
        for i in range(6):
            a, d = BAYS[i] + 0.7, BAYS[i + 1] - 0.7
            m = (a + d) / 2.0
            door = i == 2
            if not door:
                hbox(h, a, d, y0, y0 + 3.2, za, zb, SILICA)
                hbox(h, a, d, y0 + 3.2, y0 + 3.7, *sorted((sz * (zo - 1.2), sz * (zo + 0.2))), BASALT_LIGHT)
            hbox(h, a, d, y0 + 10.6, y0 + 11.1, za, zb, WHITE_IRON)
            if not door:
                hbox(h, m - 0.25, m + 0.25, y0 + 3.7, y0 + 10.6, za, zb, WHITE_IRON)
            hbox(h, m - 0.25, m + 0.25, y0 + 11.1, DECK_Y - 1.2, za, zb, WHITE_IRON)
            for u, (p, q) in enumerate(((a, m - 0.25), (m + 0.25, d))):
                zz = sorted((sz * (zo - 0.62), sz * (zo - 0.38)))
                if not door:
                    pane(p, q, y0 + 3.7, y0 + 10.6, zz[0], zz[1], gone=(sz, i, u, 0) in broken)
                pane(p, q, y0 + 11.1, DECK_Y - 1.2, zz[0], zz[1], gone=(sz, i, u, 1) in broken)
        # the door in the aisle: a frame, lamps, a mat
        hbox(h, 224.7, 226.0, y0, y0 + 10.6, za, zb, VERDIGRIS)
        hbox(h, 236.0, 237.3, y0, y0 + 10.6, za, zb, VERDIGRIS)
    # --- the aisle roofs, glass you can walk on, over iron
    for sz in (-1, 1):
        for i in range(6):
            a, d = BAYS[i], BAYS[i + 1]
            hbox(h, a, d, DECK_Y - 1.2, DECK_Y, *sorted((sz * zn, sz * zo)),
                 (FAM[c["main"]]["light"], FAM[c["second"]]["light"])[i % 2], material="glass", alpha=0.5)
            hbox(h, a - 0.3, a + 0.3, DECK_Y - 1.9, DECK_Y - 1.2, *sorted((sz * (zn + 0.7), sz * (zo - 1.3))),
                 WHITE_IRON, collide=False)
        # the gutter: a kerb to stand behind, open where the walks come in
        for a, d in ((x0, 200.0), (211.0, 219.0), (227.0, 243.0), (253.0, x1)):
            hbox(h, a, d, DECK_Y, DECK_Y + 2.4, *sorted((sz * (zo - 0.8), sz * zo)), VERDIGRIS, material="metal")
        for a in (x0, x1 - 0.8):
            hbox(h, a, a + 0.8, DECK_Y, DECK_Y + 2.4, *sorted((sz * zn, sz * (zo - 0.8))), VERDIGRIS,
                 material="metal")
        # ventilators: cover up here
        for x in (206.0, 248.0, 268.0):
            hbox(h, x - 2.6, x + 2.6, DECK_Y, DECK_Y + 3.4, *sorted((sz * 27.0, sz * 31.0)), SILICA_SHADE)
            hbox(h, x - 3.1, x + 3.1, DECK_Y + 3.4, DECK_Y + 4.0, *sorted((sz * 26.5, sz * 31.5)), VERDIGRIS)
            for k in range(3):
                hpanel(h, x, DECK_Y + 0.8 + 0.9 * k, sz * 27.0, 4.4, 0.36, "z-" if sz > 0 else "z+", LAMP,
                       material="neon", d=0.08)
    # --- the nave: iron columns below, the clerestory above them
    gone_up = {(1, 2, 0), (-1, 2, 0), (1, 3, 0), (-1, 3, 0), (1, 3, 2), (-1, 2, 2), (1, 0, 1), (-1, 5, 1), (1, 5, 2)}
    for sz in (-1, 1):
        za, zb = sorted((sz * (zn - 0.8), sz * zn))
        for i in range(len(BAYS)):
            h.cyl(BAYS[i], (y0 + DECK_Y - 1.2) / 2.0, sz * (zn - 0.6), 1.6, DECK_Y - 1.2 - y0, 1.6, WHITE_IRON)
            for y, w in ((y0 + 0.5, 2.6), (DECK_Y - 1.8, 2.8)):
                h.cyl(BAYS[i], y, sz * (zn - 0.6), w, 1.0, w, VERDIGRIS)
            hbox(h, BAYS[i] - 0.6, BAYS[i] + 0.6, DECK_Y - 1.2, CLERE[3], *sorted((sz * (zn - 1.1), sz * zn)),
                 WHITE_IRON)
        for i in range(6):
            a, d = BAYS[i] + 0.6, BAYS[i + 1] - 0.6
            m = (a + d) / 2.0
            hbox(h, a, d, DECK_Y - 1.2, DECK_Y, za, zb, WHITE_IRON)
            # the glass is one solid from its sill to the next opening, so there
            # is no ladder of ledges up the outside: the bars are laid on it
            there = [row for row in range(3) if (sz, i, row) not in gone_up]
            while there:
                run = [there.pop(0)]
                while there and there[0] == run[-1] + 1:
                    run.append(there.pop(0))
                hbox(h, a, d, CLERE[run[0]] + 0.05, CLERE[run[-1] + 1] - 0.05, *sorted((sz * (zn - 0.5), sz * (zn - 0.3))), "#e8f8ff",
                     material="glass", alpha=0.1)
                for row in run:
                    ya, yb = CLERE[row], CLERE[row + 1]
                    hbox(h, a, d, yb - 0.5, yb, za, zb, WHITE_IRON, collide=False)
                    hbox(h, m - 0.2, m + 0.2, ya, yb - 0.5, za, zb, WHITE_IRON, collide=False)
                    zz = sorted((sz * (zn - 0.56), sz * (zn - 0.24)))
                    pane(a, m - 0.2, ya, yb - 0.5, zz[0], zz[1], solid=False)
                    pane(m + 0.2, d, ya, yb - 0.5, zz[0], zz[1], solid=False)
    # --- the vault: ribs and panes round a half ellipse; the two bays over
    # the tree are gone, their ribs bent back
    n = 10

    def arc(k):
        a = math.pi * k / n
        return CLERE[3] + VAULT_RISE * math.sin(a), -math.cos(a) * (zn - 0.4)
    for i in range(6):
        open_bay = i in (2, 3)
        for k in range(n):
            (ya, za), (yb, zb) = arc(k), arc(k + 1)
            if open_bay and 1 <= k <= 8 and not (i == 2 and k in (1, 8)):
                continue
            ln, th = math.hypot(yb - ya, zb - za), math.atan2(-(yb - ya), zb - za)
            col, al = stained(tint, c)
            h.box((BAYS[i] + BAYS[i + 1]) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0, 13.4, 0.2, ln - 0.3, col,
                  r=[th, 0.0, 0.0], collide=False, material="glass", alpha=al)
    for i in range(7):
        for k in range(n):
            if i == 3 and 2 <= k <= 7:
                continue
            (ya, za), (yb, zb) = arc(k), arc(k + 1)
            hrod(h, (BAYS[i], ya, za), (BAYS[i], yb, zb), 0.8, WHITE_IRON)
    for k in (2, 8):                          # the broken rib, splayed by a bough
        ya, za = arc(k)
        hrod(h, (238.0, ya, za), (241.0, ya + 5.5, za + (3.4 if k > 5 else -3.4)), 0.7, WHITE_IRON)
    # purlins and the ridge's lantern, either side of her
    for a, d in ((x0 - 0.4, 224.0), (252.0, x1 + 0.4)):
        for k in (2, 8):
            ya, za = arc(k)
            hbox(h, a, d, ya + 0.1, ya + 0.7, za - 0.35, za + 0.35, VERDIGRIS, collide=False)
        top = CLERE[3] + VAULT_RISE
        hbox(h, a, d, top - 0.6, top + 0.6, -3.4, 3.4, WHITE_IRON)
        hbox(h, a + 0.8, d - 0.8, top + 0.6, top + 3.4, -2.4, 2.4, FAM[c["main"]]["light"], collide=False,
             material="neon", alpha=0.5)
        hbox(h, a, d, top + 3.4, top + 4.6, -3.0, 3.0, VERDIGRIS)
        m = a if a < 210.0 else d
        b.add("teardrop", [h.x(m + (1.6 if a < 210.0 else -1.6)), top + 7.0, 0.0], [2.4, 6.0, 2.4],
              FAM[c["main"]]["neon"], collide=False, material="neon")
    # --- the two gable ends: strips of glass up to the curve, a great fan
    for at, door_z, door_y in ((x0, 8.0, y0 + 15.0), (x1 - 1.0, 6.0, y0 + 10.0)):
        for sz in (-1, 1):
            for z in (29.0, zo - 0.35):
                hbox(h, at - 0.2, at + 1.2, y0, DECK_Y - 1.2, *sorted((sz * z - 0.5, sz * z + 0.5)), WHITE_IRON)
            for za, zb in ((zn, 28.5), (29.5, zo - 0.85)):
                z_lo, z_hi = sorted((sz * za, sz * zb))
                hbox(h, at, at + 1.0, y0, y0 + 3.2, z_lo, z_hi, SILICA)
                hbox(h, at, at + 1.0, y0 + 10.6, y0 + 11.1, z_lo, z_hi, WHITE_IRON)
                pane(at + 0.38, at + 0.62, y0 + 3.2, y0 + 10.6, z_lo, z_hi)
                pane(at + 0.38, at + 0.62, y0 + 11.1, DECK_Y - 1.2, z_lo, z_hi)
            # the nave's end wall beside the door, and the fan over it
            strips = [v for v in (0.0, 4.0, 8.0, 12.0, 16.0, 19.0)]
            for k in range(len(strips) - 1):
                za, zb = strips[k], strips[k + 1]
                z_lo, z_hi = sorted((sz * (za + 0.25), sz * (zb - 0.25)))
                mid = (za + zb) / 2.0
                foot = door_y + 0.8 if za < door_z else y0 + 3.2
                head = CLERE[3] + VAULT_RISE * math.sqrt(max(0.0, 1.0 - (zb / zn) ** 2)) - 0.4
                if za >= door_z:
                    hbox(h, at, at + 1.0, y0, foot, z_lo, z_hi, SILICA)
                cuts = [foot] + [v for v in (12.0, 20.0, 28.0, 35.0, 42.0, 49.0) if foot + 2.5 < v < head - 2.5] + [head]
                for ya, yb in zip(cuts, cuts[1:]):
                    pane(at + 0.38, at + 0.62, ya + 0.12, yb - 0.12, z_lo, z_hi)
                    hbox(h, at + 0.1, at + 0.9, yb - 0.12, yb + 0.12, z_lo, z_hi, WHITE_IRON, collide=False)
                hbox(h, at, at + 1.0, y0 if zb > door_z else door_y, head + 0.6,
                     *sorted((sz * (zb - 0.25), sz * (zb + 0.25))), WHITE_IRON)
            hbox(h, at - 0.4, at + 1.4, y0, door_y, *sorted((sz * door_z, sz * (door_z + 1.2))), VERDIGRIS)
        hbox(h, at, at + 1.0, door_y + 0.8, CLERE[3] + VAULT_RISE - 1.0, -0.25, 0.25, WHITE_IRON)
        hbox(h, at - 0.4, at + 1.4, door_y, door_y + 0.8, -door_z - 1.2, door_z + 1.2, VERDIGRIS)
    # the great door's leaves, folded back against the wall outside
    for sz in (-1, 1):
        hbox(h, x0 - 0.7, x0 - 0.1, y0, y0 + 14.0, *sorted((sz * 9.4, sz * 16.6)), FAM[c["main"]]["deep"])
        for k in range(3):
            hpanel(h, x0 - 0.7, y0 + 2.6 + 4.4 * k, sz * 13.0, 5.6, 3.6, "x-", FAM[c["main"]]["neon"], P + "leafpane",
                   material="neon", d=0.1)
    hpanel(h, x0, y0 + 17.4, 0.0, 9.0, 2.0, "x-", "#2a2440",
           kit.sign_decal("MATER VITREA", "#2a2440", "#ffe0a0", 4.5), d=0.3, collide=True)
    # --- the floor: a carpet of tile up the nave, a mosaic round the flag
    f, g = FAM[c["main"]], FAM[c["second"]]
    pv.keep_off(h.r(*GH_STAIR), y0)
    for k, (w, col) in enumerate(((2.0, f["light"]), (3.4, f["main"]), (4.4, SILICA), (5.0, f["deep"]))):
        for a, d in ((197.0, 222.0), (271.0, 279.0)):
            pv.lay(h.r(a, d, -w, w), y0, col, studs=True)
    for k, (w, col) in enumerate(((10.6, f["deep"]), (12.2, g["light"]), (13.4, f["main"]), (14.0, SILICA))):
        pv.lay(h.r(TREE_X - w, TREE_X + w, -w, w), y0, col, studs=True)
    for sz in (-1, 1):
        pv.lay(h.r(224.7, 237.3, *sorted((sz * 14.0, sz * 37.0))), y0, SILICA, studs=True)
        for a, d in ((197.0, 224.7), (237.3, 279.0)):
            pv.lay(h.r(a, d, *sorted((sz * 20.6, sz * 24.4))), y0, PALE, studs=True)
    pv.lay(h.r(197.0, 279.0, -37.0, 37.0), y0, mix(SILICA_SHADE, f["deep"], 0.18), studs=True)
    # --- the crown deck round the trunk, glass on iron, its rail
    d0, d1 = DECK
    hole = (TREE_X - 9.0, TREE_X + 9.0, -9.0, 9.0)
    for r in carve((d0, d1, -zn + 0.8, zn - 0.8), [hole]):
        slab(b, h.r(*r), DECK_Y, 1.0, f["light"], material="glass", alpha=0.46)
    for z in (-9.0, 9.0, -18.6, 18.6):
        hbox(h, d0, d1, DECK_Y - 1.7, DECK_Y - 1.0, z - 0.35, z + 0.35, WHITE_IRON, collide=False)
    for x in (d0 + 0.4, TREE_X - 9.0, TREE_X + 9.0, d1 - 0.4):
        hbox(h, x - 0.35, x + 0.35, DECK_Y - 1.7, DECK_Y - 1.0, -18.2, 18.2, WHITE_IRON, collide=False)
        for sz in (-1, 1):
            if x in (d0 + 0.4, d1 - 0.4):
                h.cyl(x, (y0 + DECK_Y - 1.7) / 2.0, sz * 9.0, 1.2, DECK_Y - 1.7 - y0, 1.2, WHITE_IRON)
    handrail(h, "z", d0 + 0.3, -zn + 0.8, zn - 0.8, DECK_Y, VERDIGRIS)
    handrail(h, "z", d1 - 0.3, -11.8, 11.8, DECK_Y, VERDIGRIS)
    for sz in (-1, 1):
        # open to the drop on the two long sides, a rail on the short ones
        handrail(h, "z", TREE_X + sz * 9.0, -6.0, 6.0, DECK_Y, VERDIGRIS)
        # the iron stairs up to it from the garden end of the nave
        open_steps(b, "x", h.x(276.0), h.x(d1), *sorted((sz * 12.0, sz * 18.4)), y0, DECK_Y, VERDIGRIS,
                   material="metal", studs=True)
        for e in (12.0, 18.4):
            hrod(h, (276.0, y0 + 2.4, sz * e), (d1, DECK_Y + 2.6, sz * e), 0.3, WHITE_IRON)
            hrod(h, (276.0, y0 - 0.2, sz * e), (d1, DECK_Y - 0.6, sz * e), 0.5, WHITE_IRON)
            for k in range(4):
                u = (k + 0.5) / 4.0
                x = 276.0 + (d1 - 276.0) * u
                y = y0 + (DECK_Y - y0) * u
                h.box(x, y + 1.3, sz * e, 0.24, 2.6, 0.24, WHITE_IRON, collide=False)
    # --- the stair round the hole up to the pickers' nest in her fork
    for k in range(5):
        a = TREE_X - 9.0 + 3.6 * k
        y = DECK_Y + 1.2 * (k + 1)
        hbox(h, a, a + 3.6, y - 0.6, y, -13.0, -9.0, (f["light"], g["light"])[k % 2], material="glass", alpha=0.75)
        z = -9.0 + 3.6 * k
        y = DECK_Y + 6.0 + 1.2 * (k + 1)
        hbox(h, TREE_X + 9.0, TREE_X + 13.0, y - 0.6, y, z, z + 3.6, (f["light"], g["light"])[k % 2],
             material="glass", alpha=0.75)
    hbox(h, TREE_X + 9.0, TREE_X + 13.0, DECK_Y + 5.4, DECK_Y + 6.0, -13.0, -9.0, VERDIGRIS)
    for r in carve((TREE_X - 8.0, TREE_X + 13.0, 9.0, 13.0), []):
        slab(b, h.r(*r), NEST_Y, 0.6, VERDIGRIS, studs=True)
    for r in carve((TREE_X - 9.0, TREE_X + 9.0, -9.0, 9.0), [(TREE_X - 3.4, TREE_X + 3.4, -3.4, 3.4)]):
        slab(b, h.r(*r), NEST_Y, 0.6, f["light"], material="glass", alpha=0.6)
    for x, z in ((TREE_X + 12.7, -12.7), (TREE_X + 12.7, 12.7), (TREE_X - 8.7, -12.7)):
        h.box(x, (DECK_Y + NEST_Y) / 2.0 + 1.0, z, 0.5, NEST_Y - DECK_Y + 2.0, 0.5, WHITE_IRON)
    handrail(h, "z", TREE_X - 8.7, -9.0, 9.0, NEST_Y, VERDIGRIS)
    handrail(h, "x", -8.7, TREE_X - 8.4, TREE_X + 9.0, NEST_Y, VERDIGRIS)
    handrail(h, "x", 12.7, TREE_X - 8.0, TREE_X + 13.0, NEST_Y, VERDIGRIS)
    # --- planting: beds down the aisles, tubs at the columns, baskets
    for sz in (-1, 1):
        for a, d in ((198.0, 222.0), (240.0, 262.0)):
            z_lo, z_hi = sorted((sz * 31.6, sz * 36.6))
            hbox(h, a, d, y0, y0 + 1.6, z_lo, z_hi, BASALT_LIGHT)
            hbox(h, a + 0.5, d - 0.5, y0 + 1.6, y0 + 1.7, z_lo + 0.5, z_hi - 0.5, BLACK_SAND, collide=False)
            n = int((d - a) // 3.4)
            for k in range(n):
                x = a + 2.0 + (d - a - 4.0) * k / (n - 1.0)
                kind = (posy, tuft, posy)[k % 3]
                kind(h, x, sz * (34.1 + (0.9 if k % 2 else -0.9)), y0 + 1.7, 1.25, (c["main"], c["third"], c["second"])[k % 3], k)
        for x in (203.0, 217.0, 245.0, 259.0):
            hanging_basket(h, x, DECK_Y - 1.9, sz * 28.6, (c["main"], c["second"])[int(x) % 2])
        hbox(h, 266.0, 278.6, y0, y0 + 2.6, *sorted((sz * 33.0, sz * 36.6)), TIMBER, studs=True)
        for k in range(4):
            fam = FAM[(c["main"], c["second"], c["third"], "violet")[k]]
            h.b.add(("bell", "flute", "teardrop", "bell")[k], [h.x(268.2 + 3.0 * k), y0 + 3.8, sz * 34.8], [1.6, 2.4, 1.6],
                    fam["main"], collide=False, material="neon", alpha=0.85)
        strip_light(b, h.x(231.0), sz * 29.0, DECK_Y - 1.2, 10.0, "z", LAMP, width=1.0)
        strip_light(b, h.x(273.0), sz * 29.0, DECK_Y - 1.2, 10.0, "z", LAMP, width=1.0)


def _mother_tree(b, h: Half, pv: Paving) -> None:
    """The Mother Tree: her roots arch over the flag like the ribs of a tent
    and go down into the cellar, her trunk goes up through the crown deck,
    and her crown stands out over the roof of the house she broke."""
    c = SIDE[h.team]
    f = FAM[c["main"]]
    x, y0 = TREE_X, PODIUM_Y
    top = kit.pedestal(b, h.x(x), 0.0, y0, f["main"], h.neon, base=SILICA, wide=17.0, top_w=11.0)
    b.flag(h.team, h.x(x), top, 0.0)
    # what a body can meet of her: the knuckles her roots stand on, and the
    # trunk above the deck (roots, boughs and crown are grown: "mother")
    for deg in (30, 75, 120, 165, 195, 240, 285, 330):
        ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        h.box(x + ca * 13.6, y0 + 1.5, sa * 13.6, 2.4, 3.0, 2.4, f["deep"], material="neon")
        h.box(x + ca * 13.6, y0 + 3.3, sa * 13.6, 1.7, 0.6, 1.7, f["neon"], material="neon")
    h.cyl(x, 39.0, 0.0, 6.4, 26.0, 6.4, f["main"], material="neon", alpha=0.3)
    sow(h, "mother", x, y0, 0.0, 1.0, c["main"], 7, list(FAM).index(c["second"]), list(FAM).index(c["third"]))
    light_pool(b, h.x(x), y0, 0.0, 21.0, f["pool"])


# ======================================================= the pickers' gantry
GANTRY_Z = (31.0, 39.0)
LOFT = (134.0, 150.0, 27.0, 45.0)
BRIDGE = (138.0, 146.0)
ROOF1 = 17.2                      # the lower street's roofs: a second street


def wall_x(h: Half, z, t, x0, x1, y0, y1, c, holes=(), **kw) -> None:
    """A wall along x on ``h``'s half with holes (x0, x1, bottom, top)."""
    lo, hi = h.xs(x0, x1)
    holed_wall(h.b, "x", z, t, lo, hi, y0, y1, c, holes=[(*h.xs(a, d), p, q) for a, d, p, q in holes], **kw)


def wall_z(h: Half, x, t, z0, z1, y0, y1, c, holes=(), **kw) -> None:
    holed_wall(h.b, "z", h.x(x), t, z0, z1, y0, y1, c, holes=holes, **kw)


def handrail(h: Half, axis, at, lo, hi, y, colour=IRON, hgt=2.6, t=0.5) -> None:
    """An iron railing, solid: top bar, kick board and mesh between posts."""
    def bar(ya, yb, tt, **kw):
        if axis == "x":
            hbox(h, lo, hi, ya, yb, at - tt / 2.0, at + tt / 2.0, kw.pop("c", colour), **kw)
        else:
            hbox(h, at - tt / 2.0, at + tt / 2.0, ya, yb, lo, hi, kw.pop("c", colour), **kw)
    bar(y + hgt - 0.35, y + hgt, t, material="metal")
    bar(y, y + 0.4, t, material="metal")
    bar(y + 0.4, y + hgt - 0.35, 0.12, c="#cfe0ff", material="glass", alpha=0.2)
    n = max(1, int(round((hi - lo) / 6.0)))
    for i in range(n + 1):
        u = lo + 0.3 + (hi - lo - 0.6) * i / n
        px, pz = (u, at) if axis == "x" else (at, u)
        h.box(px, y + hgt / 2.0 + 0.1, pz, t + 0.12, hgt + 0.2, t + 0.12, colour, collide=False, material="metal")


def _gantry(b, h: Half) -> None:
    """The pickers' gantry: an iron walk on timber trestles sixteen up
    through the crowns, from the furnace's roofs to the sorting loft and on
    to the glasshouse's; jibs for the picking baskets, lamps along the
    rail."""
    c = SIDE[h.team]
    y, (z0, z1) = GANTRY_Y, GANTRY_Z
    # up off the hall stair's landing
    hbox(h, 54.0, 60.0, 13.2, 14.2, z0, z0 + 2.4, IRON_LIGHT, studs=True, material="metal")
    hbox(h, 54.0, 60.0, y - 1.0, y, z0 + 2.4, z1, IRON_LIGHT, studs=True, material="metal")
    x = 60.0
    while x < 134.0 - 1e-6:
        e = min(134.0, x + 7.4)
        hbox(h, x, e, y - 1.0, y, z0, z1, (IRON_LIGHT, IRON)[int(round((x - 60.0) / 7.4)) % 2], studs=True,
             material="metal")
        x = e
    for a, d in ((150.0, 161.0), (161.0, 173.0), (173.0, 184.0)):
        hbox(h, a, d, y - 1.0, y, z0, z1, (IRON_LIGHT, IRON)[int(a) % 2], studs=True, material="metal")
    # up to the aisle roof
    for i in range(3):
        a = 184.0 + 4.0 * i
        top = y + (DECK_Y - y) * (i + 1) / 3.0
        hbox(h, a, a + 4.0, top - 1.2, top, z0, z1 if i < 2 else HOUSE[2], IRON_LIGHT, studs=True, material="metal")
        hpanel(h, a, top - 0.2, (z0 + z1) / 2.0 - 0.6, 6.0, 0.24, "x-", LAMP, material="neon", d=0.08)
    handrail(h, "z", 54.25, z0 + 2.4, z1, y)
    handrail(h, "x", z1 - 0.25, 54.5, 118.0, y)
    handrail(h, "x", z0 + 0.25, 60.0, 134.0, y)
    handrail(h, "x", z0 + 0.25, 150.0, 184.0, y)
    handrail(h, "x", z1 - 0.25, 150.0, 184.0, y)
    for i in range(2):
        for zz in (z0 + 0.25, z1 - 0.25):
            handrail(h, "x", zz, 184.0 + 4.0 * i, 188.0 + 4.0 * i, y + (DECK_Y - y) * (i + 1) / 3.0)
    # the trestles
    for x, y_s, y_n in ((68.0, 0.0, 0.0), (84.0, 2.0, 4.0), (100.0, 2.0, 4.0), (116.0, 2.0, 4.0), (166.0, 0.0, 2.0),
                        (181.0, 0.0, 2.0)):
        for z, g in ((z0 + 0.8, y_s), (z1 - 0.8, y_n)):
            hbox(h, x - 0.6, x + 0.6, g, y - 1.7, z - 0.6, z + 0.6, TIMBER)
            hbox(h, x - 1.0, x + 1.0, g, g + 0.8, z - 1.0, z + 1.0, BASALT_LIGHT, collide=False)
        hbox(h, x - 0.7, x + 0.7, y - 1.7, y - 1.0, z0 - 0.4, z1 + 0.4, TIMBER_DARK, collide=False)
        for a, d in ((z0 + 0.8, z1 - 0.8), (z1 - 0.8, z0 + 0.8)):
            hrod(h, (x, 9.8, a), (x, y - 1.8, d), 0.4, TIMBER_DARK)
    # jibs for the baskets (the baskets themselves go up and down: a rig)
    for x in (92.0, 124.0):
        h.box(x, y + 3.0, z0 - 0.3, 0.6, 7.0, 0.6, IRON, material="metal")
        hrod(h, (x, y + 6.2, z0 - 0.3), (x, y + 6.2, z0 - 5.0), 0.5, IRON)
        hrod(h, (x, y + 3.0, z0 - 0.3), (x, y + 6.0, z0 - 4.0), 0.3, IRON)
        b.rig(P + "lift", h.x(x), 2.0, z0 - 4.6, top=y + 5.9, seed=x + h.sx, fam=c["main"])
    for x in (76.0, 108.0, 158.0, 178.0):
        h.cyl(x, y + 3.9, z1 - 0.25, 0.3, 2.6, 0.3, IRON, collide=False, material="metal")
        h.sphere(x, y + 5.8, z1 - 0.25, 1.4, 1.4, 1.4, LAMP, collide=False, material="neon")
    # --- the sorting loft on its stilts
    lx0, lx1, lz0, lz1 = LOFT
    hbox(h, lx0, lx1, y - 1.2, y, lz0, lz1, TIMBER, studs=True)
    for x, g_s, g_n in ((lx0 + 1.0, 0.0, 2.0), (lx1 - 1.0, 0.0, 2.0)):
        for z, g in ((lz0 + 1.0, g_s), (lz1 - 1.0, g_n)):
            hbox(h, x - 0.9, x + 0.9, g, y - 1.2, z - 0.9, z + 0.9, TIMBER_DARK)
            hbox(h, x - 0.6, x + 0.6, y, y + 10.0, z - 0.6, z + 0.6, TIMBER_DARK)
        hrod(h, (x, y - 6.0, lz0 + 1.8), (x, y - 1.4, lz0 + 6.0), 0.6, TIMBER)
        hrod(h, (x, y - 6.0, lz1 - 1.8), (x, y - 1.4, lz1 - 6.0), 0.6, TIMBER)
    # boarded sides to chest height, open where the walks come in
    for a, d in ((lx0 + 1.6, lx1 - 1.6),):
        hbox(h, a, d, y, y + 3.0, lz0 + 0.2, lz0 + 0.8, c["houses"][1], studs=False)
    hbox(h, lx0 + 0.2, lx0 + 0.8, y, y + 3.0, lz0 + 1.6, z0, c["houses"][1])
    hbox(h, lx1 - 0.8, lx1 - 0.2, y, y + 3.0, lz0 + 1.6, z0, c["houses"][1])
    hbox(h, lx1 - 0.8, lx1 - 0.2, y, y + 3.0, z1, lz1 - 1.6, c["houses"][1])
    hbox(h, BRIDGE[1], lx1 - 1.6, y, y + 3.0, lz1 - 0.8, lz1 - 0.2, c["houses"][1])
    hbox(h, lx0 + 1.6, BRIDGE[0], y, y + 3.0, lz1 - 0.8, lz1 - 0.2, c["houses"][1])
    # the roof: tiles in steps, a lantern on it
    for k, (o, yy) in enumerate(((1.6, y + 10.0), (-1.4, y + 11.2), (-4.4, y + 12.4))):
        hbox(h, lx0 - o, lx1 + o, yy, yy + 1.2, lz0 - o, lz1 + o, (c["houses"][0], c["houses"][5], c["houses"][0])[k],
             studs=True)
    h.sphere(142.0, y + 15.0, 36.0, 3.0, 3.0, 3.0, LAMP, collide=False, material="neon", alpha=0.9)
    h.b.add("bell", [h.x(142.0), y + 17.4, 36.0], [2.4, 2.0, 2.4], VERDIGRIS, collide=False, material="metal")
    strip_light(b, h.x(142.0), 36.0, y + 10.0, 10.0, "x", LAMP)
    hpanel(h, 142.0, y + 11.2, lz0 - 1.6, 11.0, 1.8, "z-", "#2a2440",
           kit.sign_decal("SORTING LOFT", "#2a2440", "#ffe0a0", 6.0), d=0.3)
    # the sorting table: fruit by colour, crates of it
    hbox(h, 138.6, 145.4, y, y + 2.8, lz0 + 1.8, lz0 + 3.8, TIMBER_DARK, studs=True)
    for k in range(5):
        fam = FAM[("ruby", "amber", "lime", "aqua", "cobalt")[k]]
        for j in range(2):
            h.sphere(139.4 + 1.3 * k, y + 3.3, lz0 + 2.4 + 0.9 * j, 1.0, 1.0, 1.0, fam["neon"], collide=False,
                     material="neon")
    for x, z, fam in ((147.0, 41.4, c["main"]), (136.8, 43.0, c["second"])):
        hbox(h, x - 1.5, x + 1.5, y, y + 2.2, z - 1.5, z + 1.5, TIMBER, studs=True)
        for k in range(5):
            h.sphere(x + (k % 3 - 1) * 0.9, y + 2.5, z + (k // 3 - 0.5) * 1.1, 1.0, 1.0, 1.0, FAM[fam]["neon"],
                     collide=False, material="neon")
    # the stair up to it from the bank
    h.flight_x(118.0, lx0, z1, lz1, L1, y, TIMBER, fill=L1, rise=1.5)
    handrail(h, "x", lz1 - 0.25, 131.0, lx0, y)
    # the plank bridge over the lower street to the roofs
    for k in range(7):
        a = lz1 + 3.0 * k
        hbox(h, BRIDGE[0], BRIDGE[1], y - 0.7 - 0.0, y, a, a + 3.0, (TIMBER, TIMBER_DARK)[k % 2], studs=True)
    for x in (BRIDGE[0] + 0.25, BRIDGE[1] - 0.25):
        handrail(h, "z", x, lz1, 66.0, y, TIMBER_DARK)


# =========================================================== the kiln village
def chimney(h: Half, x, z, y, hgt, colour, fam="amber", w=1.5) -> None:
    """A chimney with the flared pot the island's masons are proud of; what
    comes out of it is the colour of what is in the kiln (a rig)."""
    hbox(h, x - w, x + w, y, y + hgt, z - w, z + w, colour)
    hbox(h, x - w - 0.4, x + w + 0.4, y + hgt * 0.62, y + hgt * 0.62 + 0.6, z - w - 0.4, z + w + 0.4, SILICA,
         collide=False)
    h.b.add("cone", [h.x(x), y + hgt + 1.4, z], [w * 3.6, 2.8, w * 3.6], colour, r=[math.pi, 0.0, 0.0], collide=False)
    h.cyl(x, y + hgt + 2.95, z, w * 3.5, 0.5, w * 3.5, SILICA)
    h.cyl(x, y + hgt + 3.24, z, w * 2.7, 0.1, w * 2.7, FAM[fam]["neon"], collide=False, material="neon")
    h.b.smokes.append(h.b.at(h.x(x), y + hgt + 3.4, z) + [list(FAM).index(fam)])


def window(h: Half, x, y, z, facing, w=3.4, hgt=4.4, fam="", lit=True, box_=True) -> None:
    """A lit window with its shutters thrown back and a trough of glass
    tulips on the sill (all of it flat to the wall)."""
    c = SIDE[h.team]
    ox, oz = OUT[facing]
    hpanel(h, x, y, z, w, hgt, facing, LAMP, P + "window", material="neon", d=0.1)
    hpanel(h, x, y + hgt / 2.0 + 0.25, z, w + 0.8, 0.5, facing, SILICA, d=0.1)
    for s in (-1, 1):
        px, pz = (x + s * (w * 0.75 + 0.1), z) if oz else (x, z + s * (w * 0.75 + 0.1))
        hpanel(h, px, y, pz, w * 0.48, hgt, facing, FAM[fam or c["third"]]["deep"], P + "shutter", d=0.16)
    if box_:
        hpanel(h, x, y - hgt / 2.0 - 0.3, z, w + 0.6, 0.6, facing, TIMBER_DARK, d=0.9, collide=True)
        for k in range(3):
            u = (k - 1.0) * w * 0.34
            px, pz = (x + u, z + oz * 0.5) if oz else (x + ox * 0.5, z + u)
            posy(h, px, pz, y - hgt / 2.0, 0.5, (c["main"], c["second"])[k % 2], k)


def shell(h: Half, x0, x1, z0, z1, y, top, colour, floor, front=(), back=(), inner=(), outer=(), t=1.4,
          roof="", over=(0.8, 0.8)) -> None:
    """A house you can go into: floor, four walls (openings (from, to,
    bottom, top) in the street front z-, the back z+, the side towards the
    middle and the side away), a flat roof with a kerb round it."""
    b = h.b
    wall_x(h, z0 + t / 2.0, t, x0, x1, y, top - 1.0, colour, front)
    wall_x(h, z1 - t / 2.0, t, x0, x1, y, top - 1.0, colour, back)
    wall_z(h, x0 + t / 2.0, t, z0 + t, z1 - t, y, top - 1.0, colour, inner)
    wall_z(h, x1 - t / 2.0, t, z0 + t, z1 - t, y, top - 1.0, colour, outer)
    hbox(h, x0 + t, x1 - t, y, y + 0.1, z0 + t, z1 - t, floor, collide=False, studs=True)
    hbox(h, x0 - over[0], x1 + over[1], top - 1.0, top, z0 - 0.8, z1, roof or mix(colour, "#ffffff", 0.12), studs=True)
    hbox(h, x0 - over[0], x1 + over[1], top - 1.35, top - 1.0, z0 - 1.0, z0, SIDE[h.team]["trim"], collide=False)
    # a plinth course and corner stones
    for a, d in _gaps(x0, x1, front, y):
        hpanel(h, (a + d) / 2.0, y + 0.6, z0, d - a, 1.2, "z-", BASALT_LIGHT, d=0.1)
    for x in (x0 + 0.7, x1 - 0.7):
        for k in range(int((top - y - 2.4) // 2.4)):
            hpanel(h, x, y + 2.4 + 2.4 * k, z0, 1.4, 1.2, "z-", SIDE[h.team]["trim"], d=0.14)


def _gaps(lo, hi, holes, y) -> List[Tuple[float, float]]:
    """What is left of lo..hi at the foot of a wall between its doors."""
    out = [(lo, hi)]
    for a, d, p, _ in holes:
        if p > y + 0.5:
            continue
        out = [v for s0, s1 in out for v in ((s0, min(s1, a)), (max(s0, d), s1)) if v[1] - v[0] > 0.2]
    return out


def doorway(h: Half, x0, x1, z, y, hgt, facing, colour) -> None:
    """A door's stone frame and its lit fanlight, on the outside of a wall
    that runs along x."""
    for x in (x0 - 0.5, x1 + 0.5):
        hpanel(h, x, y + hgt / 2.0, z, 1.0, hgt, facing, SILICA, d=0.35)
    hpanel(h, (x0 + x1) / 2.0, y + hgt + 0.5, z, x1 - x0 + 2.0, 1.0, facing, SILICA, d=0.45)
    hpanel(h, (x0 + x1) / 2.0, y + hgt + 0.5, z + (-0.45 if facing == "z-" else 0.45), 1.4, 1.4, facing, colour,
           material="neon", d=0.1)


def shelf(h: Half, x0, x1, z0, z1, y, seed=0) -> None:
    """A dresser of finished glass: a solid carcass, the shelves full."""
    along = z1 - z0 > x1 - x0
    hbox(h, x0, x1, y, y + 2.8, z0, z1, TIMBER, studs=True)
    n = max(2, int(((z1 - z0) if along else (x1 - x0)) / 1.7))
    step = ((z1 - z0) if along else (x1 - x0)) / n
    if along:
        sow(h, "wares", (x0 + x1) / 2.0, y + 2.8, z0 + step / 2.0, step, "ruby", seed, n, seed, 1)
    else:
        sow(h, "wares", (x0 + step / 2.0) if h.sx > 0 else (x1 - step / 2.0), y + 2.8, (z0 + z1) / 2.0, step, "ruby", seed, n, seed, 0)


def _village(b, h: Half, pv: Paving) -> None:
    """The kiln village: three streets one above the other, houses with
    their backs in the hill and their fronts to the sunset, a second street
    along the roofs of the first."""
    c = SIDE[h.team]
    hs = c["houses"]
    fams = (c["main"], c["second"], c["third"], "violet")
    # paving: a pale way down the middle of each street, setts either side
    pv.keep_off(h.r(*VAULT_N), L1)
    for y, z0, z1 in ((L1, 58.5, 64.5), (L2, 88.0, 96.0), (L3, 120.0, 128.0)):
        pv.lay(h.r(0.0, 192.0 if y < L3 else 170.0, z0 + 1.2, z1 - 1.2), y, PALE, studs=True)
        pv.lay(h.r(0.0, 192.0 if y < L3 else 170.0, z0, z1), y, PALE_DARK, studs=True)
    # ---------------------------------------------------- the lower street
    # the Bottega: in off the street, up two steps, out on the next one
    y, top = L1, ROOF1
    shell(h, 28.0, 58.0, 66.0, 86.0, y, top, hs[0], "#e8c8a8",
          front=((38.0, 48.0, y - 1.0, y + 9.0), (30.4, 36.4, y + 2.2, y + 8.6), (49.6, 55.6, y + 2.2, y + 8.6)),
          back=((39.0, 47.0, L2, top - 1.0),), over=(0.8, 0.0))
    doorway(h, 38.0, 48.0, 66.0, y, 9.0, "z-", FAM[c["main"]]["neon"])
    hbox(h, 29.4, 56.6, y, L2, 78.0, 84.6, TIMBER, studs=True)
    hbox(h, 39.0, 47.0, y, y + 1.34, 74.0, 76.0, SILICA_SHADE)
    hbox(h, 39.0, 47.0, y, y + 2.67, 76.0, 78.0, SILICA)
    for a, d in ((29.4, 39.0), (47.0, 56.6)):
        hpanel(h, (a + d) / 2.0, y + 2.1, 78.0, d - a - 0.4, 3.4, "z-", FAM[c["second"]]["neon"], P + "bottles",
               material="neon", d=0.1)
        handrail(h, "x", 78.25, a, d, L2)
    for x0, x1, xm in ((30.4, 36.4, 33.4), (49.6, 55.6, 52.6)):          # the shop windows
        hbox(h, x0, x1, y + 2.2, y + 8.6, 66.55, 66.8, "#e8f8ff", material="glass", alpha=0.22)
        hbox(h, x0 - 0.4, x1 + 0.4, y + 1.75, y + 2.25, 65.4, 68.4, SILICA)
        for k in range(3):
            f = FAM[fams[k]]
            b.add(("teardrop", "bell", "flute")[k], [h.x(xm - 1.9 + 1.9 * k), y + 3.62, 67.7], [1.3, 2.8, 1.3], f["main"],
                  collide=False, material="neon", alpha=0.9)
        hbox(h, x0 - 0.5, x1 + 0.5, y + 9.2, y + 9.5, 62.4, 66.0, hs[2], collide=False)
        for k in range(6):
            hbox(h, x0 - 0.5 + 1.17 * k, x0 - 0.5 + 1.17 * k + 0.6, y + 8.5, y + 9.2, 62.4, 62.6,
                 (hs[2], SILICA)[k % 2], collide=False)
    shelf(h, 29.6, 31.8, 69.0, 77.4, y, 1)
    hbox(h, 50.0, 55.6, y, y + 3.4, 70.0, 72.4, TIMBER_DARK, studs=True)
    shelf(h, 54.2, 56.4, 73.4, 77.8, y, 3)
    for x in (36.0, 43.0, 50.0):
        hanging_lamp(b, h.x(x), top - 1.0, 73.0, 1.6, FAM[fams[int(x) % 3]]["core"], 1.6)
    strip_light(b, h.x(43.0), 81.0, top - 1.0, 20.0, "x", LAMP)
    hpanel(h, 43.0, y + 11.4, 66.0, 12.0, 1.7, "z-", "#2a2440", kit.sign_decal("BOTTEGA", "#2a2440", "#ffe0a0", 7.0),
           d=0.4)
    # the stair between the houses from the middle street to the roofs
    h.flight_z(88.0, 70.0, 58.0, 66.0, L2, top, PALE_DARK, fill=y, rise=1.4)
    hbox(h, 58.0, 66.0, y, top, 66.0, 70.0, hs[3], studs=True)
    hpanel(h, 62.0, y + 4.2, 66.0, 4.4, 8.4, "z-", TIMBER_DARK, P + "door", d=0.1)
    window(h, 62.0, y + 10.6, 66.0, "z-", 2.8, 2.6, box_=False)
    # the Bead House: every string on the island, hung up to dry
    shell(h, 66.0, 94.0, 66.0, 86.0, y, top, hs[1], "#d8b8c8",
          front=((75.0, 85.0, y - 1.0, y + 9.0),), outer=((71.0, 79.0, y - 1.0, y + 9.0),), over=(0.0, 0.8))
    doorway(h, 75.0, 85.0, 66.0, y, 9.0, "z-", FAM[c["third"]]["neon"])
    for x in (70.2, 89.8):
        window(h, x, y + 6.0, 66.0, "z-")
    rainbow = ("ruby", "amber", "lime", "emerald", "aqua", "cobalt", "violet")
    sow(h, "beads", 69.0 if h.sx > 0 else 92.0, top - 1.0, 83.6, 1.15, "ruby", 0, 21, 7.0)
    for x, z in ((71.0, 70.6), (71.0, 77.0), (88.0, 70.0)):
        hbox(h, x - 2.4, x + 2.4, y, y + 2.6, z - 1.4, z + 1.4, TIMBER, studs=True)
        for k in range(6):
            f = FAM[rainbow[(k + int(z)) % 7]]
            h.sphere(x - 1.9 + 0.75 * k, y + 2.9, z + 0.5 * ((k % 2) - 0.5), 0.7, 0.7, 0.7, f["neon"], collide=False,
                     material="neon")
    for x in (74.0, 86.0):
        hanging_lamp(b, h.x(x), top - 1.0, 75.0, 1.6, LAMP, 1.5)
    hpanel(h, 80.0, y + 11.4, 66.0, 12.0, 1.7, "z-", "#2a2440", kit.sign_decal("PERLE", "#2a2440", "#ffe0a0", 7.0),
           d=0.4)
    # the Eyemaker's: every eye in the window turns to look at you (a rig)
    shell(h, 114.0, 146.0, 68.0, 86.0, y, top, hs[4], "#c8b8d8",
          front=((130.0, 139.0, y - 1.0, y + 9.0), (116.6, 127.0, y + 2.0, y + 9.0)),
          outer=((73.0, 81.0, y - 1.0, y + 9.0),))
    doorway(h, 130.0, 139.0, 68.0, y, 9.0, "z-", FAM["aqua"]["neon"])
    hbox(h, 116.6, 127.0, y + 2.0, y + 9.0, 68.55, 68.8, "#e8f8ff", material="glass", alpha=0.14)
    hbox(h, 116.0, 127.6, y + 1.55, y + 2.05, 67.4, 71.6, SILICA)
    hbox(h, 116.0, 127.6, y, y + 1.5, 69.4, 71.6, TIMBER_DARK)
    b.rig(P + "eyes", h.x(121.8), y + 2.0, 69.9, yaw=math.pi, w=10.0, h=6.6)
    hpanel(h, 121.8, y + 10.8, 68.0, 11.0, 2.2, "z-", "#2a2440", kit.sign_decal("OCCHI DI VETRO", "#2a2440", "#9cfaf2", 5.0),
           d=0.4)
    window(h, 142.8, y + 6.0, 68.0, "z-", 2.6)
    shelf(h, 116.0, 126.0, 82.2, 84.4, y, 2)
    shelf(h, 132.0, 142.0, 82.2, 84.4, y, 4)
    hbox(h, 128.0, 134.0, y, y + 3.2, 75.0, 77.4, TIMBER, studs=True)
    for x in (121.0, 131.0, 141.0):
        hanging_lamp(b, h.x(x), top - 1.0, 76.0, 1.6, FAM["aqua"]["core"], 1.5)
    # --- the roofs: kerbs, chimneys, washing, water butts; the way across
    for x0, x1 in ((27.2, 58.0), (66.0, 94.8), (113.2, 137.5)):
        hbox(h, x0, x1, top, top + 1.8, 65.2, 65.9, c["trim"])
    hbox(h, 146.5, 146.8, top, top + 1.8, 67.2, 86.0, c["trim"])
    hbox(h, 27.2, 27.9, top, top + 1.8, 65.9, 86.0, c["trim"])
    chimney(h, 34.0, 82.0, top, 6.0, hs[0], c["main"])
    chimney(h, 53.0, 70.0, top, 4.6, hs[2], c["second"], 1.2)
    chimney(h, 71.0, 82.6, top, 5.4, hs[1], c["third"], 1.3)
    chimney(h, 120.0, 81.0, top, 6.4, hs[4], "violet")
    chimney(h, 127.0, 72.6, top, 4.2, hs[1], c["second"], 1.1)
    for x0, x1, z in ((38.0, 48.0, 72.0), (74.0, 84.0, 74.0)):
        b.rig(P + "washing", h.x(x0), top + 5.0, z, q=[h.x(x1), top + 5.0, z], seed=x0 + h.sx)
        for x in (x0, x1):
            h.box(x, top + 2.6, z, 0.4, 5.2, 0.4, TIMBER_DARK)
    for k in range(6):                              # planks over the stair street
        a = 94.8 + 3.0667 * k
        hbox(h, a, a + 3.0667, top - 0.6, top, 72.0, 79.0, (TIMBER, TIMBER_DARK)[k % 2], studs=True)
    for z in (72.25, 78.75):
        handrail(h, "x", z, 94.8, 113.2, top, TIMBER_DARK)
    # and over the middle of the island, under the aqueduct
    hbox(h, 0.0, 27.2, top - 1.0, top, 71.0, 79.0, TIMBER, studs=True)
    handrail(h, "x", 71.25, 5.0, 27.2, top, TIMBER_DARK)
    handrail(h, "x", 78.75, 0.0, 27.2, top, TIMBER_DARK)
    for x in (8.0, 24.6):
        for z in (72.0, 78.0):
            hbox(h, x - 0.5, x + 0.5, y, top - 1.0, z - 0.5, z + 0.5, TIMBER_DARK)
    # --------------------------------------------------- the middle street
    y, top = L2, 20.4
    # the Bottle House: its walls are what the glasshouse would not take
    shell(h, 26.0, 56.0, 98.0, 118.0, y, top, hs[5], "#c8d0e8",
          front=((36.0, 46.0, y - 1.0, y + 9.0),), outer=((104.0, 112.0, y - 1.0, y + 9.0),))
    doorway(h, 36.0, 46.0, 98.0, y, 9.0, "z-", FAM["emerald"]["neon"])
    for a, d in ((27.6, 34.4), (47.6, 54.4)):
        hpanel(h, (a + d) / 2.0, y + 5.6, 98.0, d - a, 8.0, "z-", FAM["emerald"]["neon"], P + "bottles",
               material="neon", d=0.12)
        hpanel(h, (a + d) / 2.0, y + 5.6, 99.4, d - a, 8.0, "z+", FAM["emerald"]["neon"], P + "bottles",
               material="neon", d=0.12)
    hpanel(h, 41.0, y + 6.0, 116.6, 26.0, 9.0, "z-", FAM["aqua"]["neon"], P + "bottles", material="neon", d=0.12)
    hpanel(h, 27.4, y + 6.0, 108.0, 14.0, 9.0, "x+", FAM["lime"]["neon"], P + "bottles", material="neon", d=0.12)
    b.rig(P + "bottled", h.x(33.0), y, 109.0, yaw=0.3 * h.sx, fam=c["second"])
    h.cyl(33.0, y + 0.5, 109.0, 7.0, 1.0, 7.0, TIMBER, studs=True)
    h.cyl(33.0, y + 4.6, 109.0, 5.6, 7.2, 5.6, "#c8fff0", material="glass", alpha=0.2)
    for x, z in ((49.6, 113.6), (52.6, 101.6)):
        h.cyl(x, y + 1.9, z, 3.4, 3.8, 3.4, TIMBER)
        h.cyl(x, y + 3.9, z, 2.8, 0.2, 2.8, FAM["emerald"]["neon"], collide=False, material="neon")
    hanging_lamp(b, h.x(45.0), top - 1.0, 107.0, 2.0, LAMP, 1.8)
    hpanel(h, 41.0, y + 11.0, 98.0, 12.0, 1.7, "z-", "#2a2440",
           kit.sign_decal("CASA BOTTIGLIA", "#2a2440", "#98f8cc", 7.0), d=0.4)
    # the Lampmaker's, a hundred of them lit at once
    shell(h, 68.0, 94.0, 98.0, 118.0, y, top, hs[2], "#e8d0b8",
          front=((76.0, 86.0, y - 1.0, y + 9.0),), outer=((102.0, 110.0, y - 1.0, y + 9.0),))
    doorway(h, 76.0, 86.0, 98.0, y, 9.0, "z-", FAM["amber"]["neon"])
    for x in (71.6, 90.4):
        window(h, x, y + 6.0, 98.0, "z-", 3.0)
    sow(h, "lamps", 81.0, top - 1.0, 107.0, 1.0, "amber", 3, 24, 23.0, 14.0)
    shelf(h, 70.0, 82.0, 114.2, 116.4, y, 1)
    hbox(h, 70.0, 73.0, y, y + 3.0, 103.0, 110.0, TIMBER, studs=True)
    hpanel(h, 81.0, y + 11.0, 98.0, 12.0, 1.7, "z-", "#2a2440",
           kit.sign_decal("LAMPADAIO", "#2a2440", "#ffd98c", 7.0), d=0.4)
    for x0, x1 in ((25.2, 56.8), (67.2, 94.8)):
        hbox(h, x0, x1, top, top + 1.6, 97.2, 97.9, c["trim"])
    chimney(h, 31.0, 113.0, top, 6.0, hs[5], "emerald")
    chimney(h, 50.0, 103.0, top, 4.4, hs[3], c["main"], 1.2)
    chimney(h, 89.0, 112.6, top, 6.6, hs[2], "amber")
    # a way onto these roofs from the street above
    h.flight_x(80.0, 66.0, 118.0, 123.0, L3, top, PALE_DARK, fill=L3, rise=1.4)
    hbox(h, 58.0, 66.0, L3, top, 118.0, 123.0, hs[3], studs=True)
    hpanel(h, 62.0, L3 + 3.6, 123.0, 4.0, 7.2, "z+", TIMBER_DARK, P + "door", d=0.1)
    hbox(h, 56.8, 67.2, top - 1.0, top, 112.0, 118.0, TIMBER, studs=True)
    handrail(h, "x", 112.25, 56.8, 67.2, top, TIMBER_DARK)
    # the gallery of things nobody may touch, in the open square
    for k, x in enumerate((118.0, 126.0, 134.0)):
        hbox(h, x - 1.7, x + 1.7, y, y + 3.0, 111.0, 114.4, SILICA, studs=True)
        hbox(h, x - 2.1, x + 2.1, y + 3.0, y + 3.5, 110.6, 114.8, BASALT_LIGHT)
        if k == 0:
            b.add("teardrop", [h.x(x), y + 5.6, 112.7], [2.6, 4.2, 2.6], FAM["violet"]["main"], collide=False,
                  material="neon", alpha=0.85)
        elif k == 1:
            b.add("flute", [h.x(x), y + 5.7, 112.7], [2.6, 4.4, 2.6], FAM[c["main"]]["main"], collide=False,
                  material="neon", alpha=0.85)
        else:                                       # somebody touched
            for j in range(9):
                a, r = j * 2.4, 0.5 + 0.34 * j
                h.box(x + math.cos(a) * r, y + (3.64 if r < 1.7 else 0.2), 112.7 - abs(math.sin(a) * r), 0.9, 0.14, 0.6,
                      FAM["amber"]["neon"], collide=False, material="neon", alpha=0.9, r=[0.1, a, 0.15])
    hbox(h, 114.0, 138.0, y, y + 9.0, 116.4, 118.0, hs[5])
    hbox(h, 113.4, 138.6, y + 9.0, y + 9.8, 109.6, 118.0, hs[2], studs=True)
    for x in (114.6, 137.4):
        hbox(h, x - 0.5, x + 0.5, y, y + 9.0, 109.9, 110.9, SILICA)
    hpanel(h, 126.0, y + 6.8, 116.4, 13.0, 2.0, "z-", "#fff2dc",
           kit.sign_decal("DO NOT TOUCH", "#fff2dc", "#b01030", 6.5), d=0.2)
    # stalls on the square: glass by weight
    for k, (x, z) in enumerate(((122.0, 100.6), (136.0, 100.6), (150.0, 104.0))):
        f = FAM[fams[k]]
        hbox(h, x - 3.6, x + 3.6, y, y + 2.8, z - 1.6, z + 1.6, TIMBER, studs=True)
        for sx in (-1, 1):
            hbox(h, x + sx * 3.3 - 0.25, x + sx * 3.3 + 0.25, y + 2.8, y + 7.8, z + 1.0, z + 1.5, TIMBER_DARK, collide=False)
            hbox(h, x + sx * 3.3 - 0.25, x + sx * 3.3 + 0.25, y + 2.8, y + 7.2, z - 1.5, z - 1.0, TIMBER_DARK, collide=False)
        for j in range(5):
            hbox(h, x - 4.2 + 1.68 * j, x - 4.2 + 1.68 * (j + 1), y + 7.8, y + 8.3, z - 2.6, z + 2.2,
                 (f["main"], SILICA)[j % 2], studs=True)
        for j in range(6):
            g = FAM[rainbow[(j + k * 2) % 7]]
            b.add(("gem", "sph", "teardrop")[j % 3], [h.x(x - 2.8 + 1.1 * j), y + 3.4, z - 0.4 + 0.7 * (j % 2)], [1.0, 1.2, 1.0],
                  g["neon"], collide=False, material="neon")
        h.box(x, y + 7.0, z, 0.5, 0.5, 0.5, LAMP, collide=False, material="neon")
        h.box(x, y + 7.5, z, 0.1, 0.6, 0.1, IRON, collide=False)
    # ---------------------------------------------------- the upper street
    y, top = L3, 24.4
    # the glass house, and what it says on the gate
    x0, x1, z0, z1 = 28.0, 60.0, 132.0, 154.0
    ice = "#d4f0ff"
    for a, d, za, zb in ((x0, 40.0, z0, z0 + 0.4), (48.0, x1, z0, z0 + 0.4)):
        hbox(h, a, d, y + 0.6, top - 1.0, za, zb, ice, material="glass", alpha=0.2)
        hbox(h, a, d, y, y + 0.6, za - 0.1, zb + 0.1, WHITE_IRON)
    hbox(h, 40.0, 48.0, y + 9.0, top - 1.0, z0, z0 + 0.4, ice, material="glass", alpha=0.2)
    for x in (x0, x1 - 0.4):
        for za, zb in (((z0 + 0.4, 139.0), (147.0, z1)) if x > 40.0 else ((z0 + 0.4, z1),)):
            hbox(h, x, x + 0.4, y, top - 1.0, za, zb, ice, material="glass", alpha=0.2)
        if x > 40.0:
            hbox(h, x, x + 0.4, y + 9.0, top - 1.0, 139.0, 147.0, ice, material="glass", alpha=0.2)
    hbox(h, x0 - 0.6, x1 + 0.6, top - 1.0, top, z0 - 0.6, z1, ice, material="glass", alpha=0.42, studs=True)
    for x in (x0 + 0.2, 40.0, 48.0, x1 - 0.2):
        hbox(h, x - 0.35, x + 0.35, y, top - 1.0, z0 - 0.15, z0 + 0.55, WHITE_IRON)
    # the furniture: bed, table, a bath nobody has ever used
    hbox(h, 30.0, 37.0, y, y + 2.0, 145.0, 153.0, FAM["violet"]["light"], material="glass", alpha=0.75)
    hbox(h, 30.4, 36.6, y + 2.0, y + 2.6, 145.4, 152.6, FAM["violet"]["main"], collide=False, material="neon", alpha=0.7)
    hbox(h, 30.8, 36.2, y + 2.6, y + 3.3, 150.6, 152.4, "#ffffff")
    h.cyl(44.0, y + 1.4, 144.0, 5.6, 2.8, 5.6, FAM["aqua"]["light"], material="glass", alpha=0.7)
    b.add("flute", [h.x(44.0), y + 3.9, 144.0], [1.4, 2.4, 1.4], FAM["ruby"]["main"], collide=False, material="neon")
    hbox(h, 51.0, 57.6, y, y + 2.4, 149.0, 153.0, "#ffffff", material="glass", alpha=0.6)
    hbox(h, 51.6, 57.0, y + 1.6, y + 2.3, 149.6, 152.4, FAM["aqua"]["neon"], collide=False, material="neon", alpha=0.6)
    b.rig(P + "bather", h.x(54.4), y + 1.2, 151.0, yaw=math.pi / 2.0 * h.sx)
    light_pool(b, h.x(44.0), y, 144.0, 10.0, "aqua")
    hbox(h, 34.0, 38.0, y, y + 4.6, 129.4, 130.0, TIMBER)
    hpanel(h, 36.0, y + 3.2, 129.4, 3.8, 2.4, "z-", "#fff2dc", kit.sign_decal("NO STONES", "#fff2dc", "#b01030", 1.6), d=0.1)
    # the duck kiln: a beehive oven left on overnight
    kx, kz = 80.0, 142.0
    for k, (r, yy) in enumerate(((8.0, 0.0), (7.6, 3.0), (6.8, 6.0), (5.4, 9.0), (3.4, 11.4))):
        hh = (3.0, 3.0, 3.0, 2.4, 1.8)[k]
        ring_wall(b, h.x(kx), kz, r, max(0.0, r - 2.4) if k < 4 else 0.0, y + yy, y + yy + hh, BRICKS,
                  [(h.x(kx) - 3.4, h.x(kx) + 3.4, kz - 9.0, kz - 3.0, y - 1.0, y + 7.0)], band=2.0,
                  rng=random.Random(k + 5))
    hbox(h, kx - 3.4, kx + 3.4, y, y + 1.4, kz - 5.4, kz + 5.4, BRICKS[3])
    b.rig(P + "ducks", h.x(kx), y + 1.4, kz - 1.6, yaw=math.pi, seed=h.sx)
    chimney(h, kx, kz + 2.0, y + 13.2, 3.4, BRICKS[1], "amber", 1.2)
    hpanel(h, kx + 6.6, y + 4.4, kz - 7.0, 4.0, 2.6, "z-", "#ffd23a", kit.sign_decal("DUCKS 1400 C", "#ffd23a", "#3a2a1a", 1.6), d=0.12)
    hbox(h, kx + 6.3, kx + 6.9, y, y + 5.4, kz - 7.0, kz - 6.6, TIMBER_DARK)
    # the garden: tulips in stripes, a bench to look from
    for k in range(5):
        z = 132.6 + 4.0 * k
        f = fams[k % 4]
        hbox(h, 114.0, 162.0, y, y + 0.8, z, z + 2.4, BLACK_SAND, studs=True)
        for j in range(12):
            posy(h, 116.4 + 4.0 * j, z + 1.2, y + 0.8, 1.0, f, j + k)
    for x in (124.0, 144.0):
        hbox(h, x - 4.0, x + 4.0, y, y + 1.4, 128.6, 130.4, SILICA, studs=True)
    # lamps down all three streets, crates and barrels at the corners
    for x in (8.0, 26.0, 64.0, 96.0, 112.0, 148.0, 180.0):
        lamp(b, h.x(x), L1, 57.8, 9.0)
    for x in (26.0, 62.0, 112.0, 142.0):
        lamp(b, h.x(x), L2, 87.0, 9.0)
    for x in (24.0, 64.0, 96.0, 112.0, 164.0):
        lamp(b, h.x(x), L3, 119.0, 9.0)
    for x, z, yy, s in ((24.6, 62.8, L1, 3.6), (111.6, 63.4, L1, 4.0), (60.0, 103.0, L2, 4.0), (63.4, 99.6, L2, 3.4),
                        (159.0, 93.0, L2, 3.6), (68.0, 124.0, L3, 3.6), (96.4, 134.0, L3, 4.0), (22.8, 138.0, L3, 3.6)):
        _crate(h, x, z, yy, s)
    for x, z, yy, fam in ((88.0, 60.4, L1, c["main"]), (152.0, 74.0, L1, c["second"]), (104.0, 124.6, L3, c["third"])):
        _cart(h, x, z, yy, fam)


def _bottle_kiln(b, h: Half) -> None:
    """The bottle kiln, which is where a team comes back while its flag is
    out: a brick oven you stand up in, three ways out of it, a neck like a
    bottle's going up into the dusk."""
    cx, cz, r = KILN
    x, y = h.x(cx), L2
    rng = random.Random(0xB0)
    doors = [(*h.xs(cx - r - 1.0, cx - r + 5.0), cz - 4.0, cz + 4.0, y - 1.0, y + 9.0),
             (*h.xs(cx + r - 5.0, cx + r + 1.0), cz - 4.0, cz + 4.0, y - 1.0, y + 9.0),
             (*h.xs(cx - 4.0, cx + 4.0), cz - r - 1.0, cz - r + 5.0, y - 1.0, y + 9.0)]
    for k in range(4):
        ring_wall(b, x, cz, r, r - 3.0, y + 3.5 * k, y + 3.5 * (k + 1), BRICKS, doors, rng=rng)
    neck = ((13.0, 14.0), (12.0, 17.0), (10.6, 20.0), (9.0, 23.0), (7.6, 26.0), (6.4, 29.0), (5.6, 32.0), (5.2, 35.0))
    for k, (ro, yy) in enumerate(neck):
        ring_wall(b, x, cz, ro, max(3.0, ro - 3.0), y + yy, y + yy + 3.0, BRICKS, band=3.0 if ro < 9.5 else 4.0,
                  rng=rng)
    ring_wall(b, x, cz, 6.4, 3.0, y + 38.0, y + 39.6, (BRICKS[3],), band=3.0)
    b.cyl([x, y + 37.6, cz], [6.0, 0.3, 6.0], MOLTEN, collide=False, material="neon")
    b.smokes.append(b.at(x, y + 40.0, cz) + [list(FAM).index(SIDE[h.team]["main"])])
    for yy in (6.6, 13.2):
        rim(b, x, cz, r, 0.45, y + yy, y + yy + 0.9, IRON, gaps=[(d[0] - 0.6, d[1] + 0.6, d[2] - 0.6, d[3] + 0.6)
                                                                 for d in doors] if yy < 9.0 else (),
            material="metal")
    rim(b, x, cz, 10.6, 0.4, y + 21.0, y + 21.9, IRON, material="metal")
    # over each door, the team's own colour in the brick
    face = chord(r, 2.0)
    for facing, px, pz in (("x-", cx - face, cz), ("x+", cx + face, cz), ("z-", cx, cz - r + 1.0)):
        hpanel(h, px, y + 11.0, pz, 6.0, 2.6, facing, h.neon, P + "lancet", material="neon", d=0.2)
    # inside: shelves of saggars, the lit floor, lamps
    for rr in disc_rects(x, cz, 10.0):
        slab_paint(b, rr, y, BRICK_FLOOR)
    for dx, dz in ((-6.4, 7.0), (6.4, 7.0), (6.4, -7.0), (-6.4, -7.0)):
        for k in range(2):
            h.cyl(cx + dx, y + 1.3 + 2.6 * k, cz + dz, 3.4 - 0.5 * k, 2.5, 3.4 - 0.5 * k, (BRICKS[2], BRICKS[0])[k])
        h.cyl(cx + dx, y + 5.6, cz + dz, 2.0, 0.8, 2.0, h.neon, material="neon")
    b.cyl([x, y + 13.4, cz], [0.3, 7.0, 0.3], IRON, collide=False, material="metal")
    b.sphere([x, y + 9.8, cz], [3.0, 3.4, 3.0], h.neon, collide=False, material="neon", alpha=0.9)
    for dx, dz in ((-3.4, -3.0), (-3.4, 3.0), (3.4, 0.0)):
        b.outpost(h.team, h.x(cx + dx), y, cz + dz, h.yaw_in, size=5.0)
    light_pool(b, x, y, cz, 9.0, "ember")


def slab_paint(b, r: Rect, y, colour, t=0.09) -> None:
    box(b, r[0], r[1], y, y + t, r[2], r[3], colour, collide=False, studs=True)


def _geode(b, h: Half) -> None:
    """The geode: a boulder the size of a church, split open by the frost,
    amethyst all the way through; the way from the upper street into the
    winter grove goes in at one side and out at the other."""
    c = SIDE[h.team]
    x0, x1, z0, z1 = GEODE
    y = L3
    holes = [(*h.xs(180.0, 210.0), 133.0, 151.0, y - 1.0, y + 16.0),
             (*h.xs(x0 - 2.0, 181.0), 137.0, 147.0, y - 1.0, y + 10.0),
             (*h.xs(209.0, x1 + 2.0), 137.0, 147.0, y - 1.0, y + 10.0)]
    for k, (o, ya, yb, col) in enumerate(((0.0, 0.0, 6.0, BASALT), (0.0, 6.0, 12.0, BASALT_LIGHT),
                                          (0.0, 12.0, 16.0, BASALT), (1.0, 16.0, 20.0, BASALT_LIGHT))):
        pierced(b, h.r(x0 + o, x1 - o, z0 + o, z1), y + ya, y + yb, col, holes)
    for o, ya, yb, col in ((5.0, 20.0, 24.0, BASALT), (10.0, 24.0, 27.0, BASALT_LIGHT), (15.0, 27.0, 30.0, BASALT)):
        hbox(h, x0 + o, x1 - o, y + ya, y + yb, z0 + o * 0.5, z1, col)
    # rubble at its foot, so it does not stand like a box
    for px, pz, w, hh in ((176.0, 129.0, 5.0, 4.0), (186.0, 128.6, 7.0, 6.4), (199.0, 128.4, 8.0, 5.0), (209.0, 128.8, 6.0, 7.6),
                          (215.0, 129.2, 4.4, 3.4)):
        hbox(h, px - w / 2.0, px + w / 2.0, y - (2.0 if px > 192.0 else 0.0), y + hh, pz - 2.4, z0, (BASALT_LIGHT, BASALT)[int(px) % 2])
    cols = (("violet", "main"), ("violet", "neon"), (c["main"], "main"), ("violet", "light"), (c["second"], "main"), ("violet", "main"))
    rng = random.Random(0x6E0)
    # the lining: crystals out of both walls and the roof, pointing in
    for k in range(34):
        side = k % 3
        px = 181.5 + (27.0 * ((k * 7) % 34)) / 33.0
        w, ln = rng.uniform(1.2, 2.6), rng.uniform(2.4, 5.4)
        col = cols[k % 6]
        if side < 2:
            sz = -1 if side else 1
            yy = y + rng.uniform(7.0, 14.6)
            crystal(h, px, yy, 142.0 + sz * 9.4, w, ln, col, lean=rng.uniform(1.0, 1.5),
                    turn=(-sz) * math.pi / 2.0 + rng.uniform(-0.5, 0.5))
        else:
            crystal(h, px, y + 16.3, rng.uniform(135.0, 149.0), w, ln * 0.9, col, lean=math.pi - rng.uniform(0.0, 0.5),
                    turn=rng.uniform(0.0, 6.0))
    # the big ones off the floor are solid: cover on the way through
    for k, (px, pz, w, hh) in enumerate(((183.0, 135.0, 3.0, 7.0), (187.4, 149.4, 2.6, 5.4), (192.6, 134.6, 2.6, 5.0),
                                         (198.0, 149.0, 3.4, 8.0), (204.6, 134.8, 3.2, 7.4), (207.6, 149.2, 2.4, 4.6),
                                         (195.0, 142.0, 3.6, 9.0))):
        crystal(h, px, y, pz, w, hh, cols[k % 6], solid=True, alpha=0.9)
        for j in range(3):
            a = j * 2.1 + k
            crystal(h, px + math.cos(a) * w * 0.5, y, pz + math.sin(a) * w * 0.5, w * 0.42, hh * 0.45, cols[(k + j) % 6],
                    lean=0.55, turn=a)
    for px in (186.0, 195.0, 204.0):
        light_pool(b, h.x(px), y, 142.0, 8.0, "violet")
    # where it has burst through its own skin
    for k, (px, yy, pz, w, ln, tilt, turn) in enumerate((
            (187.0, 32.0, 136.0, 3.4, 9.0, 0.5, -2.0), (195.0, 40.0, 142.0, 4.4, 12.0, 0.15, -1.2),
            (201.0, 37.0, 139.0, 3.0, 8.0, 0.6, -0.8), (206.0, 32.0, 137.0, 2.6, 7.0, 0.8, -0.6),
            (178.0, 27.0, 131.0, 2.6, 6.0, 0.9, -2.2), (191.0, 24.0, 130.4, 2.2, 5.4, 1.2, -1.6),
            (212.0, 26.0, 131.0, 2.8, 6.0, 0.9, -1.0))):
        crystal(h, px, yy, pz, w, ln, cols[k % 6], lean=tilt, turn=turn)
    for px, facing in ((x0, "x-"), (x1, "x+")):
        for k, (dz, yy, w, ln) in enumerate(((-6.6, 2.0, 1.6, 4.0), (6.8, 3.0, 1.4, 3.4), (-5.8, 9.6, 1.2, 3.0), (5.6, 10.4, 1.4, 3.6))):
            crystal(h, px, y + yy, 142.0 + dz, w, ln, cols[(k + 1) % 6], lean=1.0, turn=math.pi if facing == "x-" else 0.0)


def deer_post(h: Half, x, y, z, yaw, seed) -> None:
    h.b.rig(P + "deer", h.x(x), y, z, yaw=yaw, seed=seed + h.sx, fam=SIDE[h.team]["main"])


def _winter(b, h: Half, pv: Paving) -> None:
    """The winter grove: five steps of snow under trees of frosted glass that
    never stop tinkling; a brook that froze as it fell, a harp of ice, glass
    deer who lift their heads."""
    c = SIDE[h.team]
    ice = FAM["ice"]
    # the path up from the aisle door, the street's end coming in to meet it
    steps_y = ((46.0, 78.0, 4.0), (78.0, 94.0, 6.0), (94.0, 110.0, 8.0), (110.0, 122.0, 10.0), (122.0, 137.0, 12.0))
    for za, zb, y in steps_y:
        pv.lay(h.r(226.0, 236.0, za, zb), y, "#c8d4f0", studs=True)
        pv.lay(h.r(225.0, 237.0, za, zb), y, "#a8b4d8")
        pv.lay(h.r(262.0, 274.0, za, 154.0 if y == 12.0 else zb), y, "#9adcff", material="neon", alpha=1.0)
    pv.lay(h.r(192.0, 226.0, 58.5, 64.5), 4.0, "#c8d4f0", studs=True)
    pv.lay(h.r(218.0, 262.0, 138.0, 146.0), 12.0, "#c8d4f0", studs=True)
    # the brook, frozen on its way down every step
    for z, y in ((78.0, 6.0), (94.0, 8.0), (110.0, 10.0), (122.0, 12.0)):
        for k in range(6):
            x = 263.0 + 2.0 * k
            ln = 1.5 + 0.5 * ((k * 3) % 4) / 3.0
            hpanel(h, x, y - ln / 2.0 + 0.06, z, 1.7, ln, "z-", ("#e8faff", "#b8ecff")[k % 2], material="neon",
                   d=0.5 + 0.3 * (k % 2), alpha=0.9)
    h.cyl(268.0, 4.12, 58.0, 24.0, 0.16, 20.0, "#9adcff", collide=False, material="neon", alpha=0.85)
    b.add("ring", [h.x(268.0), 4.24, 58.0], [18.0, 0.06, 15.0], "#ffffff", collide=False, material="neon", alpha=0.4)
    # the trees
    for k, (x, z, y, s) in enumerate(((199.0, 71.0, 4.0, 0.95), (213.0, 53.0, 4.0, 0.9), (214.0, 87.0, 6.0, 1.15), (199.0, 103.0, 8.0, 1.2),
                                      (246.0, 54.0, 4.0, 0.9), (249.0, 86.0, 6.0, 1.05), (244.0, 116.0, 10.0, 1.2),
                                      (286.0, 72.0, 4.0, 1.1), (291.0, 102.0, 8.0, 1.0), (284.0, 128.0, 12.0, 1.3), (212.0, 117.0, 10.0, 0.9),
                                      (252.0, 132.0, 12.0, 1.0))):
        icicle_tree(h, x, z, y, s, "ice", k)
    # an arch of ice over the path, lamps in its feet
    y = 6.0
    for sx in (-1, 1):
        x = 231.0 + sx * 7.0
        hbox(h, x - 1.4, x + 1.4, y, y + 10.0, 91.6, 93.6, "#cfeaff", material="glass", alpha=0.8)
        hbox(h, x - 0.5, x + 0.5, y + 0.6, y + 9.4, 92.2, 93.0, ice["neon"], collide=False, material="neon")
    hbox(h, 222.0, 240.0, y + 10.0, y + 12.0, 91.4, 93.8, "#e8f8ff", material="glass", alpha=0.8)
    for k in range(11):
        ln = 1.2 + 0.8 * ((k * 5) % 7) / 6.0
        b.add("icicle", [h.x(224.6 + 1.28 * k), y + 10.0 - ln / 2.0, 92.6], [0.7, ln, 0.7], "#ffffff", collide=False,
              material="neon", alpha=0.9)
    hpanel(h, 231.0, y + 11.0, 91.4, 9.0, 1.5, "z-", "#5a78c8", kit.sign_decal("INVERNO", "#5a78c8", "#ffffff", 6.0), d=0.14)
    # drifts: cover, in two soft steps
    for x, z, y, w in ((206.0, 80.6, 6.0, 7.0), (243.0, 98.0, 8.0, 8.0), (218.0, 104.0, 8.0, 6.0), (281.0, 88.0, 6.0, 8.0),
                       (256.0, 70.0, 4.0, 7.0), (240.0, 128.0, 12.0, 7.0), (206.0, 66.6, 4.0, 5.0)):
        hbox(h, x - w / 2.0, x + w / 2.0, y, y + 1.6, z - w * 0.32, z + w * 0.32, "#f2f6ff", studs=True)
        hbox(h, x - w * 0.32, x + w * 0.32, y + 1.6, y + 3.0, z - w * 0.2, z + w * 0.2, "#ffffff", studs=True)
    # the harp: two posts and a bow of ice, its strings a rig
    hbox(h, 283.0, 285.0, 8.0, 21.0, 96.0, 98.0, "#bcdcff", material="glass", alpha=0.85)
    hbox(h, 283.0, 285.0, 8.0, 17.0, 106.0, 108.0, "#bcdcff", material="glass", alpha=0.85)
    hrod(h, (284.0, 20.6, 96.4), (284.0, 16.6, 107.6), 1.3, "#e8f8ff", material="neon", alpha=0.9)
    b.rig(P + "harp", h.x(284.0), 8.4, 102.0, h=11.0, w=8.0)
    # the glass man, who was a snowman until the furnace got to him
    x, z, y = 278.0, 114.0, 10.0
    h.cyl(x, y + 2.0, z, 4.4, 4.0, 4.4, "#dcecff", material="neon", alpha=0.5)
    for yy, r in ((1.7, 2.4), (4.7, 1.8), (7.0, 1.3)):
        h.sphere(x, y + yy, z, 2 * r, 2 * r, 2 * r, "#e8f4ff", collide=False, material="glass", alpha=0.6)
        h.sphere(x, y + yy, z, r * 0.7, r * 0.7, r * 0.7, "#ffffff", collide=False, material="neon")
    h.cyl(x, y + 8.4, z, 2.4, 0.3, 2.4, "#2a2440")
    h.cyl(x, y + 9.35, z, 1.6, 1.6, 1.6, "#2a2440")
    hrod(h, (x, y + 7.0, z - 1.0), (x, y + 6.9, z - 2.8), 0.6, "#ff8a2a", kind="cone", material="neon")
    for s in (-1, 1):
        h.box(x + s * 0.5, y + 7.5, z - 1.1, 0.34, 0.34, 0.2, "#2a2440", collide=False)
    # ice lanterns along the path
    for x, z, y in ((223.4, 56.0, 4.0), (238.6, 66.0, 4.0), (223.4, 84.0, 6.0), (238.6, 102.0, 8.0), (223.4, 114.0, 10.0),
                    (238.6, 134.0, 12.0), (260.0, 136.4, 12.0), (260.0, 147.6, 12.0)):
        h.box(x, y + 1.0, z, 2.0, 2.0, 2.0, "#cfeaff", material="glass", alpha=0.6)
        h.box(x, y + 1.0, z, 0.9, 1.1, 0.9, LAMP, collide=False, material="neon")
        h.box(x, y + 2.2, z, 1.5, 0.4, 1.5, "#ffffff", collide=False)
    for x, z, y, yaw, seed in ((254.0, 78.8, 6.0, 0.6, 1.0), (206.0, 94.8, 8.0, 2.4, 2.0), (247.0, 104.6, 8.0, -1.2, 3.0), (290.0, 56.0, 4.0, 1.4, 4.0)):
        deer_post(h, x, y, z, yaw * h.sx, seed)
    b.rig(P + "frost", h.x(246.0), 4.0, 100.0, hx=52.0, hz=50.0)


def _aqueduct(b) -> None:
    """The lava's own road: down from a crack in the cliff on arches, over
    all three streets and in at the furnace's shoulder; under it a walk from
    the annealing gallery to the village's roofs, warm all winter."""
    y0, y1 = 26.0, 31.0
    # the channel: stone sides, the stream between them (its crust moves: a rig)
    box(b, -6.8, 6.8, y0, y0 + 1.6, 35.0, 175.4, BASALT)
    for sx in (-1, 1):
        box(b, *sorted((sx * 4.0, sx * 6.8)), y0 + 1.6, y1, 35.0, 175.4, BASALT_LIGHT)
        box(b, *sorted((sx * 3.7, sx * 7.1)), y1, y1 + 0.5, 37.0, 175.4, SILICA_SHADE)
        for k in range(9):
            z = 44.0 + 15.0 * k
            panel(b, sx * 6.8, 29.2, z, 3.0, 2.4, "x+" if sx > 0 else "x-", EMBER, P + "fire", material="neon", d=0.14)
    box(b, -4.0, 4.0, y0 + 1.6, y0 + 3.2, 20.0, 175.4, MOLTEN, material="neon")
    b.rig(P + "lava", 0.0, y0 + 3.3, 36.0, z1=176.0 + b.oz, w=7.6)
    # the piers: two legs and an arch between them, astride the walk
    for z, g in ((47.5, 0.0), (64.5, L1), (84.0, L1), (106.0, L2), (128.0, L3), (150.0, L3)):
        for sx in (-1, 1):
            lo, hi = sorted((sx * 4.4, sx * 6.8))
            box(b, lo, hi, g, y0, z - 1.6, z + 1.6, BASALT)
            box(b, lo - 0.3, hi + 0.3, g, g + 1.4, z - 1.9, z + 1.9, BASALT_LIGHT, collide=False)
            box(b, lo - 0.2, hi + 0.2, y0 - 3.4, y0 - 2.8, z - 1.8, z + 1.8, SILICA_SHADE, collide=False)
            lo, hi = sorted((sx * 2.6, sx * 4.4))
            box(b, lo, hi, y0 - 1.6, y0, z - 1.6, z + 1.6, BASALT_LIGHT, collide=False)
        box(b, -0.8, 0.8, y0 - 1.0, y0, z - 1.2, z + 1.2, LAMP, collide=False, material="neon")
    # arches between the piers, hung under the channel at its two sides
    piers = (37.0, 47.5, 64.5, 84.0, 106.0, 128.0, 150.0, 172.0)
    for za, zb in zip(piers[1:], piers[2:]):
        for sx in (-1, 1):
            lo, hi = sorted((sx * 5.0, sx * 6.6))
            for u, v, dy in ((0.09, 0.16, 4.4), (0.16, 0.24, 2.8), (0.24, 0.33, 1.6)):
                w = zb - za
                for p, q in ((za + w * u, za + w * v), (zb - w * v, zb - w * u)):
                    box(b, lo, hi, y0 - dy, y0, p, q, BASALT)
    # the walk slung under it
    for k in range(7):
        a, d = 44.0 + 27.0 * k / 7.0, 44.0 + 27.0 * (k + 1) / 7.0
        top = GALLERY_Y + min(1.2, 0.4 * max(0, k - 3))
        box(b, -4.2, 4.2, top - 1.0, top, a, d, (TIMBER, TIMBER_DARK)[k % 2], studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * 3.7, sx * 4.1))
        box(b, lo, hi, GALLERY_Y, GALLERY_Y + 2.6, 44.6, 66.0, IRON, material="metal")
    # where it comes out of the hill
    box(b, -9.0, 9.0, RIDGE, 33.0, 172.0, 176.0, BASALT_DARK)
    for sx in (-1, 1):
        box(b, *sorted((sx * 7.0, sx * 10.0)), RIDGE - 0.5, 40.0, 171.0, 178.0, BASALT)
    b.smokes.append(b.at(0.0, 34.0, 172.0) + [1])


# ================================================================== the south
def _lehr(b, pv: Paving) -> None:
    """The Long Lehr: a brick tunnel on a bridge over the canyon, where the
    day's glass goes down two slow belts and cools from orange to its own
    colour on the way; both teams' short cut to the quay, and a walk along
    its roof."""
    w, z0, z1 = LEHR
    y1 = LEHR_TOP
    # the deck, carved on nothing: it bridges the canyon
    box(b, -w, w, -1.6, 0.0, CANYON[1], CANYON[2], BRICK_FLOOR, studs=True)
    for r in ((-4.4, 4.4, z0, z1),):
        pv.lay(r, 0.0, BRICK_FLOOR, studs=True)
    n = 8
    for i in range(n):
        za, zb = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        # a window in every other bay, on both sides, onto the canyon
        gap = i in (2, 4, 6)
        for sx in (-1, 1):
            xa, xb = sorted((sx * (w - 2.0), sx * w))
            if gap:
                m = (za + zb) / 2.0
                box(b, xa, xb, 0.0, 5.0, za, zb, BRICKS[i % 5])
                box(b, xa, xb, 10.0, y1 - 1.2, za, zb, BRICKS[(i + 1) % 5])
                for a, d in ((za, m - 3.4), (m + 3.4, zb)):
                    box(b, xa, xb, 5.0, 10.0, a, d, BRICKS[i % 5])
                box(b, *sorted((sx * (w - 1.2), sx * (w - 0.9))), 5.0, 10.0, m - 3.4, m + 3.4, "#ffd8b0", material="glass",
                    alpha=0.24)
            else:
                box(b, xa, xb, 0.0, y1 - 1.2, za, zb, BRICKS[i % 5])
                panel(b, sx * w, 6.4, (za + zb) / 2.0, 4.0, 6.0, "x+" if sx > 0 else "x-", MOLTEN, P + "lancet",
                      material="neon", d=0.16)
            box(b, *sorted((sx * w, sx * (w + 0.6))), 0.0, y1 - 1.2, max(z0, za - 0.6), za + 0.6, BRICKS[3])
        # the cooling light: orange at the furnace's end, blue by the quay
        u = (i + 0.5) / n
        col = mix("#5ab8ff", "#ff8a3a", u) if u > 0.5 else mix("#5ab8ff", "#ff8a3a", u)
        box(b, -1.2, 1.2, y1 - 1.55, y1 - 1.1, za + 0.8, zb - 0.8, col, collide=False, material="neon")
        for sx in (-1, 1):
            panel(b, sx * (w - 2.0), 1.3, (za + zb) / 2.0, zb - za - 0.4, 0.5, "x-" if sx > 0 else "x+", col, material="neon",
                  d=0.1)
            panel(b, sx * (w - 2.0), 10.9, (za + zb) / 2.0, zb - za - 0.4, 0.4, "x-" if sx > 0 else "x+", col, material="neon",
                  d=0.1)
    box(b, -w - 0.6, w + 0.6, y1 - 1.2, y1, z0, z1, BRICKS[3], studs=True)
    for sx in (-1, 1):
        # the belts: solid beds along both walls (the glass on them: a rig)
        box(b, *sorted((sx * 4.6, sx * (w - 2.0))), 0.0, 2.6, z0 + 5.0, z1 - 5.0, IRON, material="metal")
        box(b, *sorted((sx * 4.9, sx * (w - 2.2))), 2.6, 2.75, z0 + 5.0, z1 - 5.0, IRON_LIGHT, collide=False, material="metal")
        b.rig(P + "lehr", sx * 6.8, 2.75, z1 - 5.0, len=(z1 - z0) - 10.0, seed=sx, side="red" if sx < 0 else "blue")
        # the roof's kerbs, and vents for cover
        for a, d in ((z0 + 5.0, z0 + 22.0), (z0 + 30.0, z0 + 52.0), (z0 + 60.0, z1 - 4.0)):
            box(b, *sorted((sx * (w - 0.2), sx * (w + 0.6))), y1, y1 + 2.2, a, d, BRICKS[1])
        for z in (-108.0, -84.0, -62.0):
            box(b, *sorted((sx * 3.2, sx * 7.0)), y1, y1 + 3.6, z - 2.0, z + 2.0, IRON, material="metal")
            box(b, *sorted((sx * 2.7, sx * 7.5)), y1 + 3.6, y1 + 4.2, z - 2.5, z + 2.5, BRICKS[2])
            b.smokes.append(b.at(sx * 5.1, y1 + 4.6, z) + [1 if sx < 0 else 4])
        # the end walls, a wide low arch in each
        for za, zb in ((z0, z0 + 2.0), (z1 - 2.0, z1)):
            box(b, *sorted((sx * 5.0, sx * (w - 2.0))), 0.0, y1 - 1.2, za, zb, BRICKS[1])
    for za, zb, facing, z in ((z0, z0 + 2.0, "z-", z0), (z1 - 2.0, z1, "z+", z1)):
        box(b, -5.0, 5.0, 10.0, y1 - 1.2, za, zb, BRICKS[1])
        for x in (-5.4, 5.4):
            panel(b, x, 5.0, z, 0.8, 10.0, facing, SILICA, d=0.3)
        panel(b, 0.0, 10.4, z, 11.6, 0.8, facing, SILICA, d=0.4)
        panel(b, 0.0, 11.9, z, 9.0, 1.6, facing, "#2a2440", kit.sign_decal("LEHR", "#2a2440", "#ffe0a0", 5.6), d=0.2)
    # the bridge's legs in the canyon, two arches between
    for za, zb in ((CANYON[1], CANYON[1] + 3.0), (-100.0, -94.0), (-81.0, -75.0), (CANYON[2] - 3.0, CANYON[2])):
        for sx in (-1, 1):
            box(b, *sorted((sx * 5.4, sx * w)), CANYON_Y, -1.6, za, zb, BRICKS[1])
        box(b, -5.4, 5.4, -4.0, -1.6, za, zb, BRICKS[0], collide=False)
    # from the gallery's south door down on to the roof
    for i, top in enumerate((GALLERY_Y, 14.6)):
        box(b, -4.0, 4.0, top - 1.2, top, -40.0 - 4.0 * i, -36.0 - 4.0 * i, IRON, studs=True, material="metal")
        for sx in (-1, 1):
            box(b, *sorted((sx * 3.6, sx * 4.0)), top, top + 2.4, -40.0 - 4.0 * i, -36.0 - 4.0 * i, IRON, material="metal")
    # and off its other end to the quay
    for sx in (-1, 1):
        kit.flight(b, "x", sx * (w + 0.6), sx * 30.0, z0, z0 + 6.0, y1, 0.0, PALE_DARK, fill=0.0)


def shard_heap(h: Half, x, z, y, rx, rz, levels, fam, seed=0) -> None:
    """A heap of cullet: broken glass of one colour, raked into a mound you
    can climb, bristling and glittering."""
    f = FAM[fam]
    b = h.b
    cols = [f["deep"], mix(f["deep"], f["main"], 0.5), f["main"], mix(f["main"], f["light"], 0.4), f["light"]]
    prints = []
    for k in range(levels):
        q = 1.0 - 0.74 * k / max(1, levels - 1)
        prints.append(kit.ellipse_rects(h.x(x), z, rx * q, rz * q, 4.0))
    kit.tier_stack(b, prints, y, [1.7], cols[:levels] if levels <= 5 else cols, studs=True)
    sow(h, "shards", x, y, z, 1.0, fam, seed, rx, rz, levels)


def _canyon(b) -> None:
    """The cullet canyon: the old quarry, twelve down, where a hundred years
    of broken glass has been tipped by colour; slab steps down into it, and
    by the foot of its north wall a pit with the way into the cellars."""
    hx, z0, z1 = CANYON
    y = CANYON_Y
    tun = [(-TUNNEL[1], -TUNNEL[0]), (TUNNEL[0], TUNNEL[1])]
    pits = [(-PIT[1], -PIT[0], PIT[2], PIT[3]), PIT]
    for r in carve((-hx, hx, z0, z1), pits):
        slab(b, r, y, 1.0, BASALT, studs=True)
    for r in pits:
        slab(b, r, PIT_Y, 1.0, BASALT_DARK, studs=True)
    t = 1.0
    # the lining under the turf, strata of old melt in it
    for (axis, at, lo, hi, holes, face) in (("x", z0 - t / 2.0, -hx - t, hx + t, (), "z+"),
                                            ("x", z1 + t / 2.0, -hx - t, hx + t, [(a, d, PIT_Y - 1.0, -7.4) for a, d in tun], "z-"),
                                            ("z", -hx - t / 2.0, z0, z1, (), "x+"), ("z", hx + t / 2.0, z0, z1, (), "x-")):
        holed_wall(b, axis, at, t, lo, hi, y, CEIL_Y, BASALT_LIGHT, holes=holes)
    for sx in (-1, 1):
        lo, hi = sorted((sx * PIT[0], sx * PIT[1]))
        holed_wall(b, "x", z1 + 0.5, 1.0, lo - 1.0, hi + 1.0, PIT_Y, y, BASALT, holes=[(*sorted((sx * TUNNEL[0], sx * TUNNEL[1])), PIT_Y - 1.0, y)])
        for xx in (lo - 0.5, hi + 0.5):
            box(b, xx - 0.5, xx + 0.5, PIT_Y, y - 1.0, PIT[2], PIT[3], BASALT_DARK)
        box(b, lo, hi, PIT_Y, y - 1.0, PIT[2] - 1.0, PIT[2], BASALT_DARK)
    # veins of colour along both walls
    rng = random.Random(0xCA)
    for face, z in (("z+", z0), ("z-", z1)):
        for k in range(22):
            x = -hx + 6.0 + (2 * hx - 12.0) * k / 21.0 + rng.uniform(-3.0, 3.0)
            if any(a - 5.0 < x < d + 5.0 for a, d in tun) and z == z1 or abs(x) < 14.0:
                continue
            fam = FAM[("violet", "cobalt", "aqua", "emerald", "lime", "amber", "ruby")[int(abs(x) / 150.0 * 7) % 7]]
            panel(b, x, rng.uniform(-10.4, -1.6), z, rng.uniform(5.0, 11.0), rng.uniform(0.5, 1.3), face, fam["main"],
                  material="neon", d=0.08 + 0.02 * (k % 3))


CULLET = (("violet", 24.0, -92.0), ("cobalt", 44.0, -80.0), ("aqua", 59.0, -101.0), ("emerald", 74.5, -88.0), ("lime", 98.0, -102.0),
          ("amber", 114.0, -88.0), ("ruby", 126.0, -108.0))


def _heaps(b, h: Half) -> None:
    """One half of the canyon: seven heaps in the order of the rainbow, the
    ways down, a tip where the carts are emptied."""
    c = SIDE[h.team]
    y = CANYON_Y
    sizes = ((9.0, 12.0, 4), (9.0, 11.0, 3), (10.0, 12.0, 4), (7.0, 9.0, 3), (12.0, 11.0, 5), (8.0, 12.0, 4), (11.0, 9.0, 4))
    for k, ((fam, x, z), (rx, rz, lev)) in enumerate(zip(CULLET, sizes)):
        shard_heap(h, x, z, y, rx, rz, lev, fam, k)
        light_pool(b, h.x(x), y, z, rx + 5.0, FAM[fam]["pool"], rz=rz + 5.0)
    # slab-glass steps: from the yard, from the quay, and in at the far end
    slabs = lambda fams: [FAM[f][k] for f in fams for k in ("main", "light")]     # noqa: E731
    steps(b, "z", CANYON[2], -76.0, *h.xs(22.0, 34.0), 0.0, y, slabs((c["main"], c["second"], c["third"])), y, rise=1.5)
    steps(b, "z", CANYON[1], -104.0, *h.xs(80.0, 90.0), 0.0, y, slabs((c["second"], c["main"], c["third"])), y, rise=1.5)
    steps(b, "x", h.x(CANYON[0]), h.x(130.0), -98.0, -86.0, 0.0, y, slabs((c["third"], c["second"], c["main"])), y, rise=1.5)
    # out of the pit
    for i in range(4):
        hbox(h, 94.0 + 2.0 * i, 96.0 + 2.0 * i, PIT_Y, PIT_Y + 1.5 * (i + 1), PIT[2], PIT[3], (BASALT, BASALT_LIGHT)[i % 2])
        hpanel(h, 94.0 + 2.0 * i, PIT_Y + 1.5 * (i + 1) - 0.2, (PIT[2] + PIT[3]) / 2.0, 14.0, 0.26, "x-", FAM["aqua"]["neon"],
               material="neon", d=0.08)
    # the cellar's mouth: an arch of bottles, a lamp each side
    for x in (TUNNEL[0] - 0.8, TUNNEL[1] + 0.8):
        hpanel(h, x, PIT_Y + 5.6, CANYON[2], 1.6, 11.2, "z-", FAM["aqua"]["neon"], P + "bottles", material="neon", d=0.5, collide=True)
    hpanel(h, (TUNNEL[0] + TUNNEL[1]) / 2.0, -6.5, CANYON[2], 13.2, 1.8, "z-", "#2a2440",
           kit.sign_decal("SAND CELLARS", "#2a2440", "#9cfaf2", 7.0), d=0.5)
    # a rail along both rims, open at the steps
    f = FAM[c["second"]]
    for a, d in ((11.6, 21.4), (34.6, 62.0), (68.0, 112.0), (118.0, 148.0)):
        kerb_wall(h, a, d, CANYON[2] + 0.9, 0.0, f)
    for a, d in ((31.0, 56.0), (62.0, 79.4), (90.6, 112.0), (120.0, 148.0)):
        kerb_wall(h, a, d, CANYON[1] - 0.9, 0.0, f)
    for za, zb in ((CANYON[1], -98.6), (-85.4, CANYON[2])):
        hbox(h, CANYON[0] + 0.3, CANYON[0] + 1.5, 0.0, 2.2, za, zb, SILICA_SHADE)
        hbox(h, CANYON[0] + 0.7, CANYON[0] + 1.1, 2.2, 3.0, za, zb, f["main"], material="neon", alpha=0.7)
    # tubs on the canyon floor between the heaps
    for x, z in ((38.0, -112.0), (84.0, -113.0), (106.0, -113.0), (138.0, -72.0), (54.0, -68.0), (140.0, -112.0)):
        h.box(x, y + 1.6, z, 4.6, 3.2, 3.6, IRON, material="metal", studs=True)
        h.box(x, y + 3.3, z, 4.0, 0.3, 3.0, FAM[(c["main"], c["second"], c["third"])[int(x) % 3]]["neon"], collide=False, material="neon")


def kerb_wall(h: Half, x0, x1, z, y, f) -> None:
    """A low wall with a rail of glass along the top of it."""
    hbox(h, x0, x1, y, y + 2.2, z - 0.6, z + 0.6, SILICA_SHADE)
    hbox(h, x0, x1, y + 2.2, y + 3.0, z - 0.2, z + 0.2, f["main"], material="neon", alpha=0.7)


def _canal(b, pv: Paving) -> None:
    """The sand-barge canal, two deep: a pale bed, clear green water, stone
    quays; the hump bridge in the middle."""
    hx, m = HALF[0], b.margin
    z0, z1 = CANAL
    slab(b, (-hx - 0.4, hx + 0.4, z0, z1), -CANAL_D, 4.0, "#c8bcd8", studs=True)
    kit.water_sheet(b, (-hx, hx, z0, z1), -0.35, "#3ad0c8", alpha=0.5)
    for z, facing in ((z0, "z+"), (z1, "z-")):
        panel(b, 0.0, -0.14, z, 2 * hx, 0.24, facing, FAM["aqua"]["neon"], material="neon", d=0.1)
    # the bridge: two broad steps up from each bank, a hump you can wade under
    for za, zb, top, k in ((-170.6, -168.0, 1.5, 0), (-173.2, -170.6, 3.0, 1), (-185.4, -182.8, 3.3, 1), (-188.0, -185.4, 2.15, 0)):
        box(b, -7.0, 7.0, -CANAL_D, top, za, zb, (SILICA_SHADE, SILICA)[k], studs=True)
        panel(b, 0.0, top - 0.2, zb if za > -178.0 else za, 12.4, 0.26, "z+" if za > -178.0 else "z-", LAMP, material="neon", d=0.08)
    box(b, -7.0, 7.0, 3.5, 4.5, -182.8, -173.2, SILICA, studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * 6.4, sx * 7.0))
        box(b, lo, hi, 4.5, 6.9, -182.8, -173.2, VERDIGRIS, material="metal")
        for za, zb, top in ((-173.2, -170.6, 3.0), (-185.4, -182.8, 3.3)):
            box(b, lo, hi, top, top + 2.4, za, zb, VERDIGRIS, material="metal")
        for z in (-166.8, -189.4):
            b.cyl([sx * 7.8, 3.0, z], [0.6, 6.0, 0.6], IRON, material="metal")
            b.sphere([sx * 7.8, 6.8, z], [2.0, 2.0, 2.0], LAMP, collide=False, material="neon")


def _light(b, pv: Paving) -> None:
    """The Prism Light at the end of the mole: a tower of stacked glass,
    clear to violet, with steps round it to a gallery; the prism at the top
    turns, and throws the whole spectrum over the island as it goes."""
    x, z = LIGHT
    y = MOLE_Y
    for k, (r, yy, hh, col) in enumerate(((13.0, 0.0, 1.2, SILICA_SHADE), (11.0, 1.2, 1.2, SILICA))):
        for rr in disc_rects(x, z, r):
            if rr[3] > z + 12.0 and k == 0:
                rr = (rr[0], rr[1], rr[2], min(rr[3], CANAL[0]))
            slab(b, rr, y + yy + hh, hh, col, studs=True)
    y += 2.4
    ramp = ("#dff6ff", "#b8ecff", "#94d8ff", "#7cb8ff", "#7a96ff", "#8a78ff", "#a866ff", "#c85cff")
    for k in range(8):
        w = 10.0 - 0.72 * k
        ya, yb = y + 6.0 * k, y + 6.0 * (k + 1)
        box(b, x - w / 2.0, x + w / 2.0, ya, yb, z - w / 2.0, z + w / 2.0, ramp[k], material="neon", alpha=0.66)
        b.box([x, ya + 3.0, z], [w * 0.94, 5.8, w * 0.94], ramp[k], r=[0.0, math.pi / 4.0, 0.0], collide=False, material="neon",
              alpha=0.4)
        box(b, x - w / 2.0 - 0.4, x + w / 2.0 + 0.4, yb - 0.45, yb + 0.06, z - w / 2.0 - 0.4, z + w / 2.0 + 0.4, WHITE_IRON, collide=False)
    b.cyl([x, y + 24.0, z], [1.4, 48.0, 1.4], "#ffffff", collide=False, material="neon")
    top = y + 48.0
    box(b, x - 5.0, x + 5.0, top, top + 1.0, z - 5.0, z + 5.0, WHITE_IRON)
    for dx in (-3.6, 3.6):
        for dz in (-3.6, 3.6):
            box(b, x + dx - 0.3, x + dx + 0.3, top + 1.0, top + 9.0, z + dz - 0.3, z + dz + 0.3, WHITE_IRON)
    box(b, x - 5.0, x + 5.0, top + 9.0, top + 10.0, z - 5.0, z + 5.0, VERDIGRIS)
    b.add("cone", [x, top + 13.0, z], [9.0, 6.0, 9.0], VERDIGRIS, collide=False)
    b.sphere([x, top + 16.6, z], [2.0, 2.0, 2.0], LAMP, collide=False, material="neon")
    b.rig(P + "prism", x, top + 5.0, z, r=250.0)
    # the steps round it, and the gallery they come to
    for sx in (-1, 1):
        for k in range(8):
            a = z + 8.0 - 2.0 * k
            box(b, *sorted((sx * 5.4, sx * 9.8)), y + 1.5 * (k + 1) - 0.8, y + 1.5 * (k + 1), a - 2.0, a, (SILICA, SILICA_SHADE)[k % 2])
            if k % 2:
                panel(b, sx * 9.8, y + 1.5 * (k + 1) - 0.4, a - 1.0, 2.0, 0.3, "x+" if sx > 0 else "x-", LAMP, material="neon", d=0.08)
        for zz in (z - 7.6, z + 1.0):
            box(b, *sorted((sx * 9.0, sx * 9.8)), y, y + (11.2 if zz < z else 5.2), zz - 0.4, zz + 0.4, WHITE_IRON)
    gy = y + 12.0
    box(b, -9.8, 9.8, gy - 0.8, gy, z - 13.6, z - 8.0, SILICA, studs=True)
    box(b, -9.8, 9.8, gy, gy + 2.4, z - 13.6, z - 13.0, VERDIGRIS, material="metal")
    for sx in (-1, 1):
        box(b, *sorted((sx * 9.2, sx * 9.8)), gy, gy + 2.4, z - 13.0, z - 8.0, VERDIGRIS, material="metal")
        b.box([sx * 8.6, (MOLE_Y + gy - 0.8) / 2.0, z - 12.6], [1.0, gy - 0.8 - MOLE_Y, 1.0], WHITE_IRON)


def _quay(b, h: Half, pv: Paving) -> None:
    """The barge quay: boards and bollards, hoppers of raw sand, a crane, two
    barges tied up in the canal with their loads, palms the sailors brought
    home."""
    c = SIDE[h.team]
    f = FAM[c["second"]]
    pv.lay(h.r(0.0, 150.0, -140.0, -132.0), 0.0, PALE, studs=True)
    pv.lay(h.r(0.0, 300.0, -168.0, -160.0), 0.0, TIMBER, studs=True)
    pv.lay(h.r(0.0, 150.0, -160.0, -121.6), 0.0, mix(PALE_DARK, GROUND, 0.4), studs=True)
    for k in range(14):
        x = 16.0 + 21.0 * k
        h.cyl(x, 0.9, -166.4, 1.8, 1.8, 1.8, IRON, material="metal")
        h.cyl(x, 1.95, -166.4, 2.3, 0.4, 2.3, f["neon"], collide=False, material="neon")
    # the sand hoppers, on legs you can walk under; a trickle runs from each
    for x in (50.0, 104.0):
        for dx in (-4.4, 4.4):
            for dz in (-4.4, 4.4):
                hbox(h, x + dx - 0.7, x + dx + 0.7, 0.0, 14.0, -150.0 + dz - 0.7, -150.0 + dz + 0.7, IRON, material="metal")
        for k, (w, ya, yb) in enumerate(((6.4, 14.0, 24.0), (4.8, 11.6, 14.0), (3.0, 10.0, 11.6))):
            hbox(h, x - w, x + w, ya, yb, -150.0 - w, -150.0 + w, (c["houses"][1 if x < 80 else 2], IRON_LIGHT, IRON)[k],
                 studs=k == 0)
        hbox(h, x - 5.6, x + 5.6, 24.0, 25.4, -155.6, -144.4, SILICA, studs=True)
        hpanel(h, x, 19.0, -156.4, 8.0, 4.0, "z-", "#fff2dc", kit.sign_decal("SILICA", "#fff2dc", "#3a2a4a", 2.0), d=0.14)
        hpanel(h, x, 19.0, -143.6, 8.0, 4.0, "z+", "#fff2dc", kit.sign_decal("SILICA", "#fff2dc", "#3a2a4a", 2.0), d=0.14)
        b.rig(P + "trickle", h.x(x), 10.0, -150.0, h=6.6)
        for k, (r, yy) in enumerate(((5.6, 1.2), (3.8, 2.4), (2.0, 3.4))):
            for rr in disc_rects(h.x(x), -150.0, r, band=2.0):
                slab(b, rr, yy, (1.2, 1.2, 1.0)[k], ("#f2e8da", "#fbf4ea", "#ffffff")[k], studs=True)
    # the crane: mast and cab solid, the jib a rig
    x, z = 78.0, -156.0
    hbox(h, x - 3.4, x + 3.4, 0.0, 3.0, z - 3.4, z + 3.4, BASALT_LIGHT, studs=True)
    hbox(h, x - 1.4, x + 1.4, 3.0, 21.0, z - 1.4, z + 1.4, c["houses"][1])
    for k in range(4):
        hbox(h, x - 1.7, x + 1.7, 5.4 + 4.2 * k, 6.2 + 4.2 * k, z - 1.7, z + 1.7, IRON, collide=False, material="metal")
    b.rig(P + "crane", h.x(x), 21.0, z, yaw=0.0, sx=h.sx, fam=c["main"])
    # barges
    for x, fam, sand in ((58.0, c["main"], True), (196.0, c["third"], False)):
        _barge(h, x, -181.4, fam, sand)
    # crates, drums, nets of floats
    for x, z, s in ((20.0, -146.0, 4.4), (24.6, -147.0, 3.4), (66.0, -128.6, 4.0), (92.0, -127.4, 4.4), (118.0, -154.0, 4.0),
                    (122.4, -152.0, 3.2), (140.0, -130.0, 4.4), (36.0, -158.0, 3.6)):
        _crate(h, x, z, 0.0, s)
    for x, z in ((130.0, -146.0), (133.6, -148.0), (38.0, -126.4), (112.0, -128.0)):
        h.cyl(x, 1.9, z, 3.2, 3.8, 3.2, c["houses"][int(x) % 4], studs=True)
        h.cyl(x, 2.6, z, 3.35, 0.4, 3.35, IRON, collide=False)
    for k, (x, z) in enumerate(((13.0, -158.0), (128.0, -160.6), (146.0, -138.0))):
        for j in range(5):
            g = FAM[(c["main"], c["second"], c["third"])[(j + k) % 3]]
            h.sphere(x + (j % 3 - 1) * 1.7, 1.0 if j < 3 else 2.2, z + (j // 3) * 1.2 - 0.4, 2.0, 2.0, 2.0, g["main"], material="neon",
                     alpha=0.85)
    for x, z in ((30.0, -134.0), (72.0, -141.0), (124.0, -136.0)):
        lamp(b, h.x(x), 0.0, z, 9.0)
    palm(h, 28.0, -154.0, 0.0, 1.0, "lime", 1)
    palm(h, 142.0, -156.0, 0.0, 1.15, "emerald", 2)
    palm(h, 98.0, -136.0, 0.0, 0.95, "lime", 3)
    # the mole's walk, beacons on its end stones
    pv.lay(h.r(13.6, 300.0, -210.0, -192.0), MOLE_Y, mix(PALE, GROUND, 0.2), studs=True)
    for x in (24.0, 60.0, 100.0, 140.0, 180.0, 220.0, 260.0, 294.0):
        hbox(h, x - 1.4, x + 1.4, MOLE_Y, MOLE_Y + 2.6, -212.6, -209.8, SILICA_SHADE, studs=True)
        h.sphere(x, MOLE_Y + 3.45, -211.2, 1.8, 1.8, 1.8, FAM[(c["main"], c["second"], c["third"])[int(x) % 3]]["neon"], collide=False,
                 material="neon")
    for x, z in ((40.0, -200.0), (82.0, -196.0), (120.0, -203.0), (164.0, -197.0), (208.0, -202.0), (250.0, -196.0)):
        hbox(h, x - 3.0, x + 3.0, MOLE_Y, MOLE_Y + 2.8, z - 1.6, z + 1.6, BASALT_LIGHT, studs=True)
        hbox(h, x - 1.6, x + 1.6, MOLE_Y + 2.8, MOLE_Y + 4.6, z - 1.0, z + 1.0, BASALT, studs=True)


def _barge(h: Half, x, z, fam, sand) -> None:
    """A sand barge, tied up: a hull you can climb about on, its load."""
    f = FAM[fam]
    hbox(h, x - 16.0, x + 16.0, -CANAL_D, 1.6, z - 4.2, z + 4.2, TIMBER_DARK, studs=True)
    hbox(h, x - 16.4, x + 16.4, 0.7, 1.3, z - 4.5, z + 4.5, f["main"], collide=False)
    for zz in (z - 3.9, z + 3.9):
        hbox(h, x - 16.0, x + 16.0, 1.6, 2.8, zz - 0.3, zz + 0.3, TIMBER)
    for e in (-1, 1):
        hbox(h, x + e * 16.0 - (0.0 if e > 0 else 3.4), x + e * 16.0 + (3.4 if e > 0 else 0.0), -CANAL_D, 2.4, z - 2.8, z + 2.8, TIMBER,
             studs=True)
    if sand:
        for k, (a, d, w) in enumerate(((11.0, 3.4, 1.4), (8.0, 2.4, 1.4), (4.4, 1.4, 1.2))):
            hbox(h, x - a, x + a - 4.0, 1.6 + 1.4 * k, 1.6 + 1.4 * k + w, z - d, z + d, ("#f2e8da", "#fbf4ea", "#ffffff")[k], studs=True)
    else:
        for k in range(4):
            g = FAM[("ruby", "amber", "aqua", "violet")[k]]
            hbox(h, x - 12.0 + 5.0 * k, x - 7.6 + 5.0 * k, 1.6, 4.6, z - 2.6, z + 2.6, TIMBER, studs=True)
            hbox(h, x - 11.6 + 5.0 * k, x - 8.0 + 5.0 * k, 4.6, 4.8, z - 2.2, z + 2.2, g["neon"], collide=False, material="neon")
    hbox(h, x + 9.4, x + 14.4, 1.6, 7.6, z - 2.6, z + 2.6, f["light"])
    hbox(h, x + 8.8, x + 15.0, 7.6, 8.4, z - 3.2, z + 3.2, f["deep"], studs=True)
    for facing, dx, dz in (("z+", 0.0, 2.6), ("z-", 0.0, -2.6), ("x-", -2.5, 0.0)):
        hpanel(h, x + 11.9 + dx, 5.4, z + dz, 2.6, 2.2, facing, LAMP, P + "window", material="neon", d=0.1)


def _dune(b, h: Half) -> None:
    """The dune of raw silica, white as sugar, seven steps to the top, and
    the batch house on it: the second place a team comes back at while its
    flag is away.  The sand goes up from here to the glasshouse's gutter in
    buckets, on a long timber ramp."""
    c = SIDE[h.team]
    cx, cz, rx, rz = DUNE
    kit.tier_stack(b, [kit.ellipse_rects(h.x(cx), cz, rx * (1.0 - 0.088 * k), rz * (1.0 - 0.088 * k), 4.0) for k in range(7)], 0.0,
                   [2.0], [mix(c["dune"][min(3, k // 2)], c["dune"][min(3, (k + 1) // 2)], 0.5) for k in range(7)], studs=True)
    y = DUNE_TOP
    # ripples of light on the slopes, the odd buried bottle
    rng = random.Random(0xD0E)
    for k in range(18):
        a = rng.uniform(0.0, math.tau)
        lev = rng.randrange(0, 6)
        q = 1.0 - 0.088 * (lev + 0.4)
        px, pz = cx + math.cos(a) * (rx * q - 2.0), cz + math.sin(a) * (rz * q - 2.0)
        fam = FAM[("ruby", "amber", "aqua", "violet", "lime")[k % 5]]
        h.b.add(("teardrop", "bell", "flute")[k % 3], [h.x(px), 2.0 * (lev + 1) + 0.5, pz], [1.1, 2.0, 1.1], fam["main"], collide=False,
                material="neon", alpha=0.85, r=[0.9 - 0.2 * (k % 4), a, 0.5])
    # --- the batch house: timber posts, panes between, a broad roof
    x0, x1, z0, z1 = 199.0, 229.0, -126.0, -102.0
    t = 1.4
    wall = c["houses"][1]
    wall_z(h, x0 + t / 2.0, t, z0, z1, y, y + 12.0, wall, holes=((-119.0, -109.0, y - 1.0, y + 9.0),))
    wall_z(h, x1 - t / 2.0, t, z0, z1, y, y + 12.0, wall, holes=((-119.0, -109.0, y - 1.0, y + 9.0),))
    wall_x(h, z0 + t / 2.0, t, x0 + t, x1 - t, y, y + 12.0, wall, holes=((203.0, 211.0, y + 3.0, y + 9.0), (217.0, 225.0, y + 3.0, y + 9.0)))
    wall_x(h, z1 - t / 2.0, t, x0 + t, x1 - t, y, y + 12.0, wall,
           holes=((209.0, 219.0, y - 1.0, y + 9.0), (201.4, 206.4, y + 3.0, y + 9.0), (221.6, 226.6, y + 3.0, y + 9.0)))
    for a, d, z in ((203.0, 211.0, z0 + 0.7), (217.0, 225.0, z0 + 0.7), (201.4, 206.4, z1 - 0.7), (221.6, 226.6, z1 - 0.7)):
        hbox(h, a, d, y + 3.0, y + 9.0, z - 0.12, z + 0.12, "#e8f8ff", material="glass", alpha=0.24)
        hbox(h, (a + d) / 2.0 - 0.2, (a + d) / 2.0 + 0.2, y + 3.0, y + 9.0, z - 0.3, z + 0.3, SILICA)
        hbox(h, a - 0.5, d + 0.5, y + 2.65, y + 3.05, z - 1.0, z + 1.0, SILICA)
    hbox(h, x0 + t, x1 - t, y, y + 0.1, z0 + t, z1 - t, TIMBER, collide=False, studs=True)
    for k, (o, ya) in enumerate(((2.0, 12.0), (-2.0, 13.2), (-6.0, 14.4))):
        hbox(h, x0 - o, x1 + o, y + ya, y + ya + 1.2, z0 - o, z1 + o, (c["houses"][0], c["houses"][3], c["houses"][0])[k], studs=True)
    hbox(h, 211.0, 217.0, y + 15.6, y + 19.0, -117.0, -111.0, SILICA)
    for facing, dx, dz in (("x-", -3.0, 0.0), ("x+", 3.0, 0.0), ("z-", 0.0, -3.0), ("z+", 0.0, 3.0)):
        hpanel(h, 214.0 + dx, y + 17.4, -114.0 + dz, 4.0, 2.0, facing, h.neon, material="neon", d=0.1)
    hbox(h, 210.4, 217.6, y + 19.0, y + 20.0, -117.6, -110.4, c["houses"][0])
    for z in (-118.2, -112.4, -106.6):
        b.outpost(h.team, h.x(214.0), y, z, h.yaw_in, size=5.0)
    strip_light(b, h.x(214.0), -114.0, y + 12.0, 16.0, "x", LAMP)
    # the batch bins along the back wall: sand, soda, lime, and a pinch of colour
    for k, col in enumerate(("#ffffff", "#ffe8b0", "#d8f0ff", FAM[c["main"]]["neon"])):
        a = 202.0 + 6.4 * k
        hbox(h, a, a + 5.4, y, y + 2.4, z0 + 1.4, z0 + 4.4, TIMBER_DARK)
        hbox(h, a + 0.4, a + 5.0, y + 2.4, y + 2.6, z0 + 1.8, z0 + 4.0, col, collide=False, studs=True)
    hpanel(h, 214.0, y + 10.6, z1, 12.0, 1.8, "z+", "#2a2440", kit.sign_decal("BATCH HOUSE", "#2a2440", "#ffe0a0", 6.6), d=0.3)
    hpanel(h, x0, y + 10.6, -114.0, 9.0, 1.8, "x-", h.colour, kit.sign_decal("BATCH HOUSE", h.colour, "#ffffff", 5.0), d=0.3)
    # --- the ramp up to the glasshouse's gutter
    n = 5
    for i in range(n):
        za, zb = z1 + 0.0 + (-HOUSE[2] - z1) * i / n, z1 + (-HOUSE[2] - z1) * (i + 1) / n
        top = y + (DECK_Y - y) * (i + 1) / n
        hbox(h, 210.0, 218.0, top - 1.2, top, za, zb, (TIMBER, TIMBER_DARK)[i % 2], studs=True)
        for x in (210.25, 217.75):
            if i:
                handrail(h, "z", x, za, zb, top, TIMBER_DARK)
        if 0 < i:
            for x in (210.8, 217.2):
                g = max(0.0, 2.0 * math.floor((1.0 - abs((za - cz) / rz)) / 0.088 + 1.0)) if za < cz + rz else 0.0
                hbox(h, x - 0.6, x + 0.6, 0.0, top - 1.2, za - 0.6, za + 0.6, TIMBER)
            hrod(h, (210.8, max(6.0, g + 1.0), za), (217.2, top - 1.6, za), 0.4, TIMBER_DARK)
    b.rig(P + "buckets", h.x(219.6), y + 2.4, z1, q=[h.x(219.6), DECK_Y + 2.4, -HOUSE[2]], fam=c["main"])
    # a sandcastle: somebody has built the furnace, chimney and all
    x, z, y2 = 246.0, -112.0, 10.0
    for k in range(6):
        w = 4.6 - 0.62 * k
        hbox(h, x - w / 2.0, x + w / 2.0, y2 + 1.1 * k, y2 + 1.1 * (k + 1), z - w / 2.0, z + w / 2.0, ("#f2e4c8", "#fbf0d8")[k % 2], studs=True)
    for s in (-1, 1):
        hbox(h, x + s * 3.2 - 0.9, x + s * 3.2 + 0.9, y2, y2 + 1.6, z - 1.4, z + 1.4, "#f2e4c8", studs=True)
    h.box(x, y2 + 7.4, z, 0.12, 1.8, 0.12, TIMBER_DARK, collide=False)
    h.box(x + 0.6, y2 + 7.9, z, 1.1, 0.7, 0.08, h.colour, collide=False)
    h.cyl(x + 4.4, y2 + 0.8, z + 3.2, 1.6, 1.6, 1.6, FAM["aqua"]["main"], material="neon", alpha=0.9)
    palm(h, 262.0, -92.0, 2.0, 1.0, "emerald", 5)
    palm(h, 170.0, -132.0, 0.0, 1.1, "lime", 6)
    palm(h, 268.0, -140.0, 0.0, 1.15, "lime", 7)


def _nursery(b, h: Half, pv: Paving) -> None:
    """The nursery between the glasshouse and the dune: rows of saplings
    under heat lamps, a potting table, a cold frame; and by the pond, the
    stair up from the vault."""
    c = SIDE[h.team]
    fams = (c["main"], c["second"], c["third"], "violet")
    pv.lay(h.r(166.0, 292.0, -56.0, -50.4), 0.0, PALE, studs=True)
    pv.lay(h.r(192.0, 284.0, -66.0, -46.0), 0.0, "#5a4668", studs=True)
    for k in range(8):
        x = 196.0 + 11.0 * k
        if 208.0 < x < 220.0:
            continue
        hbox(h, x - 3.6, x + 3.6, 0.0, 1.4, -63.4, -59.4, BASALT_LIGHT, studs=True)
        f = FAM[fams[k % 4]]
        for dx in (-1.8, 1.8):
            h.box(x + dx, 2.6, -61.4, 0.24, 2.4, 0.24, f["core"], collide=False, material="neon")
            for j in range(3):
                a = j * 2.1 + dx
                hrod(h, (x + dx, 2.6 + 0.4 * j, -61.4), (x + dx + math.cos(a) * 1.4, 3.6 + 0.4 * j, -61.4 + math.sin(a) * 1.4), 0.9,
                     (f["main"], f["neon"])[j % 2], kind="leaf", d=0.12, material="neon", alpha=0.9)
            h.sphere(x + dx, 4.2, -61.4, 0.9, 0.9, 0.9, f["neon"], collide=False, material="neon")
        # its heat lamp
        h.box(x + 3.2, 4.4, -61.4, 0.3, 6.0, 0.3, IRON, collide=False, material="metal")
        h.box(x + 1.4, 7.3, -61.4, 3.8, 0.3, 0.3, IRON, collide=False, material="metal")
        b.add("bell", [h.x(x), 6.7, -61.4], [1.8, 1.2, 1.8], IRON, collide=False, material="metal")
        h.sphere(x, 6.2, -61.4, 1.0, 0.8, 1.0, EMBER, collide=False, material="neon")
    # the stair up from the vault: a parapet, a glass roof on four posts
    x0, x1, z0, z1 = VAULT_S
    for x in (x0 - 0.5, x1 + 0.5):
        hbox(h, x - 0.5, x + 0.5, 0.0, 2.6 + 2.0, z1 - 4.0, z1 + 1.0, BASALT_LIGHT)
        hbox(h, x - 0.5, x + 0.5, 0.0, 2.6, z0 + 2.0, z1 - 4.0, BASALT_LIGHT)
    hbox(h, x0, x1, 0.0, 4.6, z1, z1 + 1.0, BASALT_LIGHT)
    for x in (x0 - 0.5, x1 + 0.5):
        for z in (z1 + 0.5, (z0 + z1) / 2.0, z0 + 2.6):
            hbox(h, x - 0.3, x + 0.3, 2.6, 10.0, z - 0.3, z + 0.3, VERDIGRIS, material="metal")
    f = FAM[c["second"]]
    hbox(h, x0 - 1.4, x1 + 1.4, 10.0, 10.5, z0 + 1.0, z1 + 1.6, f["main"], material="glass", alpha=0.6)
    hpanel(h, (x0 + x1) / 2.0, 11.38, z0 + 1.0, 10.0, 1.8, "z-", "#2a2440", kit.sign_decal("FISH VAULT", "#2a2440", "#9cfaf2", 5.6), d=0.3)
    # and the north one, in the lower street
    x0, x1, z0, z1 = VAULT_N
    for x in (x0 - 0.5, x1 + 0.5):
        hbox(h, x - 0.5, x + 0.5, 0.0, L1 + 2.6, 42.0, 66.0, BASALT_LIGHT)
        hbox(h, x - 0.5, x + 0.5, 0.0, L1, 66.0, 68.0, BASALT_LIGHT)
        for z in (43.0, 54.0, 65.0):
            hbox(h, x - 0.3, x + 0.3, L1 + 2.6, 14.0, z - 0.3, z + 0.3, VERDIGRIS, material="metal")
    hbox(h, x0 - 1.0, x1 + 1.0, 0.0, L1 + 2.6, 41.0, 42.0, BASALT_LIGHT)
    f = FAM[c["main"]]
    hbox(h, x0 - 1.4, x1 + 1.4, 14.0, 14.5, 41.4, 67.0, f["main"], material="glass", alpha=0.6)
    hpanel(h, (x0 + x1) / 2.0, 15.38, 67.0, 10.0, 1.8, "z+", "#2a2440", kit.sign_decal("FISH VAULT", "#2a2440", "#9cfaf2", 5.6), d=0.3)
    # benches and a cart by the bank
    for x, z, fam in ((178.0, -58.0, c["main"]), (276.0, -54.0, c["second"])):
        _cart(h, x, z, 0.0, fam)
    for x, z in ((200.0, -48.4), (262.0, -48.4)):
        _crate(h, x, z, 0.0, 3.4)


def _groves(b, h: Half) -> None:
    """The orchards proper: rows on the banks either side of the alley and
    the pond, a few strays at the island's end."""
    c = SIDE[h.team]
    m, n, t = c["main"], c["second"], c["third"]
    # the north bank, ruby or cobalt
    for k, (x, z, y, s) in enumerate(((82.0, 23.0, 2.0, 1.0), (98.0, 21.0, 2.0, 1.1), (114.0, 24.0, 2.0, 0.95), (129.0, 21.5, 2.0, 1.05),
                                      (78.0, 46.0, 4.0, 1.15), (110.0, 47.0, 4.0, 1.05))):
        bubble_tree(h, x, z, y, s, m, k + 1, lite=k > 3)
    pane_tree(h, 94.0, 46.5, 4.0, 1.0, m, "violet", 3)
    bubble_tree(h, 175.0, 47.4, 4.0, 1.0, m, 9, lite=True)
    # the south bank, amber or aqua
    for k, (x, z, y, s, kind) in enumerate(((80.0, -22.0, 2.0, 1.0, "b"), (97.0, -23.0, 2.0, 1.0, "p"), (113.0, -21.0, 2.0, 1.1, "b"),
                                            (128.0, -24.0, 2.0, 1.0, "p"), (76.0, -41.5, 4.0, 1.1, "p"), (92.0, -41.0, 4.0, 1.05, "b"),
                                            (108.0, -42.0, 4.0, 1.1, "p"), (126.0, -41.0, 4.0, 1.0, "b"), (178.0, -40.6, 2.0, 0.95, "p"))):
        if kind == "b":
            bubble_tree(h, x, z, y, s, n if k % 4 else t, k + 20, lite=k > 5)
        else:
            pane_tree(h, x, z, y, s, n, t, k)
    # willows on the pond's bank
    for k, (x, z) in enumerate(((144.0, -39.8), (170.0, 41.0), (188.0, -26.0))):
        willow(h, x, z, 2.0 if abs(z) > 34.0 else 0.0, 1.0, (n, m, t)[k], k + 1)
    # behind the glasshouse, and out along the shore
    bubble_tree(h, 294.0, 24.0, 2.0, 1.0, t, 31, lite=True)
    pane_tree(h, 294.0, -24.0, 2.0, 1.0, m, n, 4)
    willow(h, 293.0, -78.0, 4.0, 1.1, n, 5)
    pane_tree(h, 294.0, -120.0, 4.0, 1.15, t, n, 6)
    bubble_tree(h, 158.0, -146.0, 0.0, 1.05, t, 33, lite=True)
    # on the ridge
    for k, (x, z) in enumerate(((36.0, 163.0), (72.0, 165.0), (128.0, 164.0), (160.0, 165.0))):
        pane_tree(h, x, z, RIDGE, 0.95, (m, "violet", n, t)[k], (n, m, t, m)[k], k + 8)
    bubble_tree(h, 188.0, 162.6, RIDGE, 0.9, "violet", 40, lite=True)
    # flowers and glass grass where the banks would be bare
    rng = random.Random(0xF10)
    for k in range(46):
        north = k % 2 == 0
        x = rng.uniform(73.0, 131.0)
        z = rng.uniform(15.5, 29.5) if k % 4 < 2 else rng.uniform(41.0, 55.0)
        y = 2.0 if z < 34.0 else 4.0
        if not north:
            z = -min(z, 48.0)
        if z > 39.0 and x > 116.0:
            continue
        fam = ((m, "violet", "ruby" if m != "ruby" else "amber") if north else (n, t, "amber" if n != "amber" else "lime"))[k % 3]
        (posy if k % 3 else tuft)(h, x, z, y, 1.1, fam, k)
    for k in range(12):
        x, z = 146.0 + 4.0 * k, 38.0 if k % 2 else 50.6
        if 148.0 < x < 162.0 and z > 40.0:
            continue
        posy(h, min(x, 189.0), z, 2.0 if z < 46.0 else 4.0, 1.0, (m, n, t)[k % 3], k)


# ===================================================================== edges
CLIFF_Z = 170.0


def _cliff(b) -> None:
    """The basalt cliff behind the village: columns in their hundreds, lit
    cracks between them, windows where people have dug themselves in, the
    lava's spring in the middle and a frozen fall over the winter grove."""
    hx, m = HALF[0], b.margin
    zb = HALF[1] + m
    for h in halves(b):
        c = SIDE[h.team]
        rng = random.Random(0xC11F)
        x = 10.0
        k = 0
        while x < hx + m - 1e-6:
            w = min(hx + m - x, rng.uniform(7.0, 12.0))
            if hx + m - x - w < 5.0:
                w = hx + m - x
            top = 47.0 + 8.0 * math.sin(x * 0.045) + rng.uniform(-3.0, 6.0)
            z0 = CLIFF_Z + rng.choice((0.0, 0.0, 1.2, 2.4))
            if 260.0 < x + w / 2.0 < 278.0:
                z0 = CLIFF_Z + 3.4
            col = (BASALT, BASALT_LIGHT, "#7a6898", BASALT_DARK)[k % 4]
            hbox(h, x, x + w, 0.0, top, z0, zb, col)
            hbox(h, x + 0.3, x + w - 0.3, top, top + 0.8, z0 + 0.3, zb - 0.1, "#a894c8", studs=True)
            # a second rank behind, higher
            t2 = top + rng.uniform(12.0, 26.0)
            hbox(h, x + 0.2, x + w - 0.2, top + 0.8, t2, z0 + rng.uniform(12.0, 20.0), zb - 0.1, (BASALT_DARK, BASALT)[k % 2])
            if k % 3 == 1:
                fam = FAM[("violet", c["main"], "amber", c["second"])[(k // 3) % 4]]
                hpanel(h, x + 0.2, RIDGE + 2.0 + (top - RIDGE) * 0.42, z0, 0.6, (top - RIDGE) * 0.7, "z-", fam["neon"], material="neon", d=0.16)
            if k % 4 == 2 and not 255.0 < x < 282.0:
                yy = RIDGE + rng.uniform(11.0, 17.0)
                hpanel(h, x + w / 2.0, yy, z0, 3.2, 3.8, "z-", LAMP, P + "window", material="neon", d=0.12)
                hpanel(h, x + w / 2.0, yy - 2.3, z0, 4.6, 0.5, "z-", TIMBER, d=1.6)
                hpanel(h, x + w / 2.0, yy + 2.3, z0, 4.4, 0.5, "z-", c["houses"][k % 6], d=1.8)
            x += w
            k += 1
        # ledges with something growing on them
        for x, y, fam in ((44.0, 33.0, c["main"]), (118.0, 34.0, "violet"), (206.0, 32.0, c["second"]), (236.0, 34.0, "ice")):
            hbox(h, x - 6.0, x + 6.0, y - 2.0, y, CLIFF_Z - 4.4, CLIFF_Z + 3.0, "#8c78ac", collide=False)
            for j in range(4):
                crystal(h, x - 4.0 + 2.6 * j, y, CLIFF_Z - 2.2, 1.2 + 0.4 * (j % 2), 3.0 + 1.4 * ((j * 3) % 4), (fam, ("main", "neon")[j % 2]),
                        lean=0.25 * (j - 1.5), turn=0.0)
        # the frozen fall
        hbox(h, 259.0, 279.0, RIDGE, 47.0, CLIFF_Z + 3.3, CLIFF_Z + 5.0, BASALT_DARK)
        hbox(h, 258.6, 279.4, 47.0, 52.0, CLIFF_Z - 0.6, CLIFF_Z + 5.0, BASALT_LIGHT)
        for k in range(8):
            x = 262.0 + 2.0 * k
            y1 = 47.0
            hpanel(h, x, (RIDGE + y1) / 2.0, CLIFF_Z + 3.3, 2.0, y1 - RIDGE, "z-", ("#e8faff", "#b8ecff", "#d4f4ff")[k % 3], material="neon",
                   d=1.2 + 0.8 * (k * 5 % 3), alpha=0.92)
        for k in range(9):
            ln = 4.0 + 2.0 * (k * 7 % 4)
            h.b.add("icicle", [h.x(260.6 + 2.1 * k), 47.0 - ln / 2.0, CLIFF_Z + 1.0], [2.0, ln, 1.6], "#f4fcff", collide=False, material="neon",
                    alpha=0.9)
        hbox(h, 260.0, 278.0, RIDGE, RIDGE + 0.1, 154.6, 173.4, "#9adcff", collide=False, material="neon", alpha=0.95)
        for k in range(7):
            hpanel(h, 262.0 + 2.0 * k, RIDGE - 1.9, 154.0, 1.8, 3.8, "z-", ("#e8faff", "#b8ecff")[k % 2], material="neon", d=0.5 + 0.3 * (k % 2),
                   alpha=0.92)
        # a way down off the ridge into the grove, and a kerb along its edge
        h.flight_z(146.0, 154.0, 238.0, 248.0, L3, RIDGE, "#c8d4f0", fill=L3, rise=1.4)
        for x0, x1 in ((22.6, 97.4), (110.6, 170.0), (220.0, 237.4), (248.6, 259.4), (278.6, 299.0)):
            hbox(h, x0, x1, RIDGE, RIDGE + 1.8, 154.0, 154.8, BASALT_LIGHT)
            n = max(1, int((x1 - x0) // 12.0))
            for j in range(n):
                x = x0 + (x1 - x0) * (j + 0.5) / n
                hbox(h, x - 0.8, x + 0.8, RIDGE + 1.8, RIDGE + 2.6, 154.0, 155.2, SILICA)
                h.sphere(x, RIDGE + 3.35, 154.6, 1.6, 1.6, 1.6, FAM[(c["main"], c["second"], c["third"])[j % 3]]["neon"], collide=False,
                         material="neon")
    # the middle column, over the lava's spring
    box(b, -10.0, 10.0, 40.0, 58.0, CLIFF_Z + 4.0, zb, BASALT_DARK)
    box(b, -10.0, 10.0, 0.0, 40.0, CLIFF_Z + 8.0, zb, BASALT_DARK)
    box(b, -3.6, 3.6, 28.6, 52.0, CLIFF_Z + 3.0, CLIFF_Z + 4.0, MOLTEN, collide=False, material="neon")
    box(b, -1.6, 1.6, 28.8, 52.4, CLIFF_Z + 2.6, CLIFF_Z + 3.0, WHITE_HOT, collide=False, material="neon")


def _edge(b) -> None:
    """The end of the island: a sea wall at the two ends and along the mole,
    clear above so the lagoon is always there."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m - 0.2)))
        box(b, lo, hi, -3.0, WALL_LOW + 2.0, -hz - m + 0.2, CLIFF_Z, BASALT)
        box(b, lo, hi, WALL_LOW + 2.0, WALL_GLASS, -hz - m, CLIFF_Z, "#cfe8ff", alpha=0.05, material="glass")
        c = SIDE["red" if sx < 0 else "blue"]
        for k in range(16):
            z = -196.0 + 24.0 * k
            box(b, *sorted((sx * (hx - 0.5), sx * hx)), 0.0 if not CANAL[0] - 2.0 < z < CANAL[1] + 2.0 else -CANAL_D, WALL_LOW + 2.0, z - 1.2, z + 1.2, BASALT_LIGHT)
            b.sphere([sx * (hx + 1.6), WALL_LOW + 3.4, z], [2.2, 2.2, 2.2], FAM[(c["main"], c["second"], c["third"])[k % 3]]["neon"], collide=False,
                     material="neon", alpha=0.9)
    box(b, -hx, hx, 0.0, WALL_LOW, -hz - m, -hz, BASALT)
    box(b, -hx, hx, WALL_LOW, WALL_GLASS, -hz - m, -hz, "#cfe8ff", alpha=0.05, material="glass")


def _backdrop(b) -> None:
    """The lagoon out to the sunset with its other islands, and the volcano
    the whole trade is built on standing over the village."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    far = 1250.0
    sea = "#7a5ac0"
    for lo, hi, z0, z1 in ((-far, far, -BAND, -hz - m), (-far, -hx - m, -hz - m, BAND), (hx + m, far, -hz - m, BAND)):
        box(b, lo, hi, -1.4, -0.6, z0, z1, sea, collide=False)
    rng = random.Random(0x5EA)
    # the shallows: paler water and rocks along the shore
    for sx in (-1, 1):
        box(b, *sorted((sx * (hx + m), sx * (hx + m + 26.0))), -0.6, -0.42, -hz - m - 26.0, 260.0, "#9a7ad8", collide=False)
        for k in range(12):
            z = -220.0 + 38.0 * k + rng.uniform(-8.0, 8.0)
            w = rng.uniform(4.0, 11.0)
            x = sx * (hx + m + rng.uniform(4.0, 22.0))
            box(b, x - w / 2.0, x + w / 2.0, -0.6, rng.uniform(1.0, 5.0), z - w * 0.4, z + w * 0.4, (BASALT, BASALT_DARK)[k % 2], collide=False)
    box(b, -hx - m, hx + m, -0.6, -0.42, -hz - m - 26.0, -hz - m, "#9a7ad8", collide=False)
    # the other islands
    whole = Half(b, 1)
    for k, (x, z, r, fam, kiln) in enumerate((
            (-470.0, -330.0, 60.0, "amber", 1), (-640.0, -60.0, 74.0, "ruby", 0), (-250.0, -560.0, 50.0, "lime", 0), (-520.0, 240.0, 66.0, "violet", 1),
            (470.0, -330.0, 60.0, "aqua", 1), (640.0, -60.0, 74.0, "cobalt", 0), (250.0, -560.0, 50.0, "emerald", 0), (520.0, 240.0, 66.0, "violet", 1),
            (-110.0, -700.0, 40.0, "ruby", 1), (150.0, -720.0, 36.0, "cobalt", 0), (-900.0, -300.0, 90.0, "lime", 0), (900.0, -300.0, 90.0, "emerald", 0))):
        sow(whole, "isle", x, -0.5, z, r, fam, k, kiln)
    cz = 520.0
    sow(whole, "volcano", 0.0, 0.0, cz, 1.0, "amber", 9)
    b.rig(P + "volcano", 0.0, 190.0, cz, r=44.0)


def _rigs(b) -> None:
    """Everything else that moves: the furnace's work and its breath, the
    light, the birds, the fox on the parapet, the islanders."""
    b.rig(P + "orchard", 0.0, 20.0, 0.0, sown=b.sown)
    b.rig(P + "crucible", 0.0, 9.5, 0.0)
    b.rig(P + "giant", 0.0, CONE_TOP + 2.0, 0.0)
    b.rig(P + "drip", 0.0, -13.0, 0.0, h=6.6)
    b.rig(P + "smoke", 0.0, 30.0, 60.0, pots=b.smokes)
    b.rig(P + "sunroad", 0.0, -0.6, -HALF[1] - b.margin)
    b.rig(P + "barge", 0.0, -0.6, -262.0, r=430.0, v=7.0, dir=1, fam="amber", seed=1)
    b.rig(P + "barge", 0.0, -0.6, -304.0, r=430.0, v=5.0, dir=-1, fam="aqua", seed=3)
    # birds, from crown to crown
    for h, fams, seed in ((Half(b, -1), ("ruby", "amber", "violet"), 1), (Half(b, 1), ("cobalt", "aqua", "violet"), 2)):
        b.rig(P + "birds", h.x(150.0), 20.0, 0.0, n=9, seed=seed, fams=fams, stops=[b.at(h.x(x), y, z) for x, y, z in (
            (98.0, 21.0, 21.0), (113.0, 21.0, -21.0), (142.0, 30.2, 36.0), (188.0, 14.5, -26.0), (92.0, 24.0, -41.0), (160.0, 7.6, 0.0))])
        b.rig(P + "birds", h.x(150.0), 30.0, 100.0, n=6, seed=seed + 2, fams=fams[::-1], stops=[b.at(h.x(x), y, z) for x, y, z in (
            (41.0, 20.6, 98.0), (130.0, 19.2, 66.0), (72.0, 36.0, 165.0), (199.0, 26.0, 103.0), (214.0, 29.0, 87.0), (80.0, 19.2, 66.0))])
    for h in halves(b):
        c = SIDE[h.team]
        m, n, t = c["main"], c["second"], c["third"]
        out, back = h.yaw_out, h.yaw_in
        b.rig(P + "mother", h.x(TREE_X), PODIUM_Y, 0.0, team=h.team, fam=m, fam2=n)
        b.rig(P + "worm", h.x(TREE_X - 6.4), NEST_Y, 5.6)
        b.rig(P + "pour", h.x(49.5), 2.72, 0.0, fam=m, sx=h.sx)
        # the blowers: two on the irons, two at the benches, one at the pot
        b.rig(P + "blower", h.x(24.5), 0.0, 3.0, yaw=back + 0.5 * h.sx, act="blow", fam=m, seed=1 + h.sx)
        b.rig(P + "blower", h.x(14.5), 0.0, 9.4, yaw=0.0, act="turn", fam=n, seed=2 + h.sx)
        b.rig(P + "blower", h.x(14.5), 0.0, -9.4, yaw=math.pi, act="turn", fam=t, seed=4 + h.sx)
        b.rig(P + "blower", h.x(15.6), 0.0, -2.6, yaw=back, act="gather", fam=n, seed=3 + h.sx)
        b.rig(P + "blower", h.x(33.4), L1, 71.6, yaw=math.pi * 0.86 * h.sx, act="blow", fam=n, seed=5 + h.sx)
        # the kitchen gardeners, the sellers, the careful walkers
        for x, y, z, yaw, act, fam, seed in (
                (122.0, L2, 103.6, math.pi, "sell", m, 1), (136.0, L2, 103.6, math.pi, "sell", n, 2), (150.0, L2, 107.0, math.pi, "sell", t, 3),
                (133.0, L2, 108.4, math.pi * 0.9, "sweep", "amber", 4), (207.0, 0.0, -57.8, math.pi, "water", m, 5), (240.0, 0.0, -57.8, math.pi, "water", n, 0),
                (52.8, L1, 73.6, math.pi, "sell", t, 6), (88.0, L1, 72.4, math.pi, "sell", "violet", 3), (131.0, L1, 78.8, math.pi, "sell", "aqua", 5),
                (45.0, L3, 135.0, 0.4, "wave", "ice", 6), (120.0, ROOF1, 70.0, math.pi, "wave", m, 2), (48.0, 20.4, 101.0, math.pi, "wave", n, 1),
                (200.0, PODIUM_Y, 29.4, 0.2, "water", t, 3), (256.0, PODIUM_Y, -29.4, math.pi, "water", m, 6)):
            b.rig(P + "folk", h.x(x), y, z, yaw=yaw * h.sx, act=act, fam=fam, seed=seed)
        for x, z in ((34.0, -212.2), (37.6, -212.2), (148.0, -212.2), (152.4, -212.2)):
            b.rig(P + "folk", h.x(x), WALL_LOW, z, yaw=math.pi, act="watch", fam=(m, n, t, "violet")[int(x) % 4], seed=int(x) % 7)
        for x in (70.0, 116.0, 236.0):
            b.rig(P + "folk", h.x(x), WALL_LOW, -213.6, yaw=math.pi, act="fish", fam=(m, n, t)[int(x) % 3], seed=int(x) % 5)
        for a, d, seed in (((30.0, L1, 60.0), (92.0, L1, 60.0), 1), ((66.0, L2, 91.0), (156.0, L2, 91.0), 2), ((112.0, L3, 124.6), (160.0, L3, 124.6), 3),
                           ((40.0, 0.0, -136.0), (138.0, 0.0, -136.0), 4)):
            b.rig(P + "folk", h.x(a[0]), a[1], a[2], q=[h.x(d[0]), d[1], d[2]], act="carry", fam=(m, n, t)[seed % 3], seed=seed)
        # the fox, along the parapet over the lower street
        b.rig(P + "fox", h.x(80.0), ROOF1 + 1.8, 65.55, a_p=[h.x(67.4), ROOF1 + 1.8, 65.55], b_p=[h.x(93.6), ROOF1 + 1.8, 65.55], fam=n, fam2=t, seed=2 + h.sx)
        b.rig(P + "caustics", h.x(161.0), CELLAR_Y, 0.0, w=44.0, d=50.0, eye_p=[h.x(164.1), -2.9, 4.2], eyaw=0.5 * h.sx)
        b.rig(P + "cart", h.x(33.6), CELLAR_Y + 0.3, 10.6, q=[h.x(62.4), CELLAR_Y + 0.3, 10.6], seed=1)
        b.rig(P + "cart", h.x(76.6), CELLAR_Y + 0.3, 10.6, q=[h.x(124.4), CELLAR_Y + 0.3, 10.6], seed=2)
        for x, y, z in ((49.6, L1 + 11.0, 65.4), (89.0, L1 + 11.0, 65.4), (142.0, GANTRY_Y + 9.4, 26.6), (231.0, PODIUM_Y + 10.2, -37.0)):
            b.rig(P + "chimes", h.x(x), y, z, fam=t, n=6, w=4.6)
        for x, y, z, hx, hz, seed in ((102.0, 2.0, 23.0, 30.0, 8.0, 1), (102.0, 2.0, -23.0, 30.0, 8.0, 2), (138.0, L3 + 0.8, 142.0, 22.0, 9.0, 3), (161.0, -2.0, 0.0, 18.0, 20.0, 4),
                                      (236.0, PODIUM_Y, 34.0, 30.0, 2.0, 5)):
            b.rig(P + "flies", h.x(x), y, z, hx=hx, hz=hz, n=6, seed=seed + h.sx)


def _landmarks(b) -> None:
    for x, z, name in ((0, 0, "the crucible hall"), (0, -85, "the Long Lehr"), (0, -178, "the hump bridge"), (0, -203, "the Prism Light"),
                       (0, 75, "the lava aqueduct"), (0, 160, "the lava's spring")):
        b.landmark(float(x), float(z), name)
    for h in halves(b):
        for x, z, name in ((236, 0, "the Mother Tree"), (160, 0, "the mirror pond"), (103, 0, "the First Tree"), (50, 0, "the casting hall"),
                           (142, 36, "the sorting loft"), (43, 76, "the Bottega"), (130, 77, "the Eyemaker's"), (41, 108, "the Bottle House"),
                           (174, 103, "the bottle kiln"), (195, 142, "the geode"), (44, 143, "the glass house"), (250, 100, "the winter grove"),
                           (70, -90, "the cullet canyon"), (214, -114, "the batch house"), (80, -145, "the barge quay"), (240, -56, "the nursery")):
            b.landmark(h.x(float(x)), float(z), "%s (%s side)" % (name, h.team))
    b.camera(-150.0, 62.0, -150.0, -120.0, 14.0, 10.0)
    b.camera(150.0, 44.0, 40.0, 236.0, 26.0, 0.0)
    b.camera(-30.0, 40.0, -150.0, 40.0, 10.0, 60.0)
    b.camera(-206.0, 9.0, 12.0, -240.0, 14.0, -4.0)
    b.camera(0.0, 120.0, -250.0, 0.0, 10.0, 40.0)
