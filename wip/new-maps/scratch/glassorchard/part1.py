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
SKY = {"top": "#3a1f7c", "horizon": "#ff9560", "sun": [0.12, 0.26, -0.84],
       "clouds": 0.42, "tint": "#ffb884"}
AMBIENT = "#a886a6"
GROUND = "#5c4a70"
FOG = 1000.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

Rect = Tuple[float, float, float, float]
P = "glassorchard_"       # the decal painters and the rigs are all named after the map

# ------------------------------------------------------------------ palette
SILICA = "#f6efe4"
SILICA_SHADE = "#e6dace"
PALE = "#e0d0c0"
PALE_DARK = "#c0aca2"
BLACK_SAND = "#3c3248"
BASALT = "#54466a"
BASALT_LIGHT = "#705e8a"
BASALT_DARK = "#3a2f4a"
CELLAR = "#6a5478"
CELLAR_FLOOR = "#8a7698"
BRICKS = ("#c8604a", "#b4503a", "#d47456", "#a64636", "#c05a42")
BRICK_FLOOR = "#a8604e"
IRON = "#4a4460"
IRON_LIGHT = "#746c8c"
VERDIGRIS = "#5cc0ac"
WHITE_IRON = "#f0f4f8"
TIMBER = "#a8744a"
TIMBER_DARK = "#7a5236"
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
LOFT = (134.0, 150.0, 26.0, 42.0)
L1, L2, L3, RIDGE = 4.0, 8.0, 12.0, 16.0
STREETS = (60.0, 86.0, 118.0, 154.0, 170.0)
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


def hpanel(h: Half, x, y, z, w, hgt, facing, colour, decal="", **kw):
    return panel(h.b, h.x(x), y, z, w, hgt, h.face(facing), colour, decal, **kw)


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
