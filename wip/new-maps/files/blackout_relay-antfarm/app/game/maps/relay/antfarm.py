"""The Ant Farm -- a child's glowing gel ant farm, and you are down in it.

It stands on a desk in a bedroom, long past bedtime, lit from inside,
between two sheets of clear plastic: luminous gel dug by ants the size of
horses, who are getting on with things all round your war.  A lolly stick
is a bridge, a ruler is a better one, and the child who owns it all is a
face the size of a house at the glass, up with a torch when they should be
asleep, following whoever has a flag.  On top sits the lid with the toy's
own farm on it -- plastic barn, plastic trees, windmill -- under the desk
lamp; the cat has the other side.

Three blocks of gel stand in it, three storeys each: the Queen's in the
middle (both teams muster in the nurseries either side of her hall) and a
nest at each end, dug out round something the child once buried: a toy fire
engine in red's, a toy submarine in blue's, the flag on its deck.

Layout, looking down (red to the west; mirrored about x = 0)::

    z +215 =========================== THE GLASS, and the child ===================
    z +200   the sill (16 up) ... pencil ... dip ... gel arch ... the BISCUIT ROOF
    z +150   THE DIG       |        MATCHBOX (outpost)     |   THE CRUMB EXCHANGE
    z  +66   museum        | sand table |  seed granary       loggia over the glass
    z    0   NEST (flag)  ===  THE RIFT, the leaf  ===  nursery  =  THE QUEEN'S HALL
    z  -66   barracks      | the penny  |  fungus garden      grotto, the south gate
    z -150   THE MONUMENT  |        DOMINOES (outpost)   SUGAR PYRAMID    DROPPER POOL
    z -204   ~~~~~~~~~~~~~~~~~~~~~~~~ the overflow ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z -215 ============================ THE GLASS, and the cat ====================

...and from the side, at z = 0::

    y  34   lid: pasture -- lolly stick, ruler ----- the plastic farm ---- skylight
    y  16   nest gallery ======= the leaf bridge ======= hatchery == royal box
    y   0   nest floor ========= the rift ============== nursery === the Queen
    y -20   undercroft ===== the drain hall ============ the honeypot cellar

Five storeys and as many roads.  Every chamber's gel glows its own colour,
so you can tell where a tunnel goes from its mouth.  Ways up: the royal
stairs, the granary's, the bracket fungus, the biscuits, the pyramid, the
monument's scaffold, the steps round each nest.  Ways down: the drain, from
the grotto, the rift floor and the back of each museum, a dozen steps from
the flag.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from . import kit
from .kit import Half, carve, halves, rect, room_walls, slab

HALF = (300.0, 215.0)
SKY = {"top": "#b8c0ff", "horizon": "#34376f", "sun": [0.31, 0.82, -0.48],
       "clouds": 0.0, "tint": "#ffe8c0"}
AMBIENT = "#d4e0f0"
GROUND = "#ffd78c"
FOG = 1000.0

# ------------------------------------------------------------------ layout
CS = 4.0                                 # the gel is dug in cells this wide
BANDS = (0.0, 4.0, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 32.0)
DRAIN = (-20.0, -14.0, -10.0, -6.0)      # the drain's own bands, under the ground
D_FLOOR = -20.0
MID = 16.0                               # the upper galleries
LID = 34.0                               # the plastic farm on top
PLATE = 0.3                              # what a chamber's floor is laid with
UP = MID + PLATE                         # the upper floors, as walked on

MESA = (0.0, 0.0, 120.0, 104.0)          # the Queen's block: centre and half sizes
NEST = (304.0, 0.0, 120.0, 100.0)        # the flag's block, against the end frame
FLAG_X = 264.0
DECK_Y = 8.3                             # the buried toy's deck, the flag's floor

FUNGUS_DOWN = (34.0, 46.0, -92.0, -60.0)      # where the drain's stairs go through the ground
RIFT_DOWN = (140.0, 166.0, -44.0, -32.0)
MUSEUM_DOWN = (284.0, 296.0, 52.0, 76.0)
PLUGHOLE = (144.0, 160.0, 24.0, 40.0)         # ...and a hole to jump down
DIG_PIT = (256.0, 292.0, 128.0, 172.0)        # the ants' new works, six deep
GRAIN_UP = (96.0, 104.0, 60.0, 84.0)          # the granary's top stair, out through the lid
NEST_UP = (262.0, 292.0, 48.0, 60.0)          # the nest's (and its twin in z)
OCULUS = (20.0, 24.0)                         # the hole over the Queen (half sizes)

MATCHBOX = (152.0, 150.0)
DOMINOES = (152.0, -150.0)
PYRAMID = (88.0, -152.0)
POOL = (0.0, -156.0)
MONUMENT = (236.0, -152.0)
EXCHANGE = (52.0, 120.0, 188.0)          # half width, z of its front and back
LAMP_HEAD = (118.0, 306.0, -178.0)       # where the light comes from (SKY's sun)
GLASS_Z = 217.0                          # the clear plastic, north and south
FRAME_H = 64.0

# ------------------------------------------------------------------ palette
GEL = {                                  # each chamber's gel, from the floor up
    "aqua": ("#0a86a0", "#0e96ac", "#12a6b8", "#18b6c0"),
    "green": ("#0a8c7c", "#0e9c88", "#14ac94", "#1cbc9e"),
    "blue": ("#0c78b0", "#1088be", "#1698cc", "#1ea8d8"),
    "queen": ("#5a34b8", "#6a40c8", "#7a4ed6", "#8c60e2"),
    "grain": ("#c86c10", "#d87e14", "#e6901a", "#f2a624"),
    "fungus": ("#a01c7c", "#b2268a", "#c4329e", "#d644b0"),
    "nurse": ("#d08060", "#da906e", "#e4a07c", "#eeb08c"),
    "museum": ("#0c8450", "#12965c", "#18a86a", "#20ba78"),
    "barracks": ("#6a8a16", "#78981c", "#86a824", "#96b82e"),
    "drain": ("#1470a8", "#1a80b8", "#2090c6", "#28a0d2"),
    "honey": ("#c46a0a", "#d47c0e", "#e48e14", "#f0a01c"),
}
NESTS = {"red": ("#b4241c", "#c63024", "#d83e2e", "#e84e3c"),
         "blue": ("#1050a8", "#1460bc", "#1a70d0", "#2284e0")}
FLOORS = {
    "": "#a6e8d6", "queen": "#f0cc6a", "grain": "#b07a3a", "fungus": "#7a3284",
    "nurse": "#fbe8cc", "museum": "#eef6ee", "barracks": "#8a9a48", "drain": "#ffdc9a",
    "honey": "#c8862e",
}
NEST_FLOOR = {"red": "#f0b49c", "blue": "#a4ccf0"}
RAMP = ("#8ce4d2", "#74dccc", "#5cd2c6", "#48c6c2", "#38bac0", "#2caebc", "#24a2b8", "#1c96b2")
SAND = "#ffdc9a"
GRASS = "#3cb043"
GRASS_LIGHT = "#62d05c"
GRASS_DARK = "#2f9438"
WHITE = "#f8f6ee"
CREAM = "#f8ecd0"
SUGAR = "#fbf9f4"
SUGAR_SHADE = "#e6ecf4"
STICK = "#f0d6a4"
STICK_DARK = "#dcbc84"
BARN = "#d8322a"
SEED = "#2c2620"
CORN = "#ffc42e"
BISCUIT = "#e2ac58"
BISCUIT_DARK = "#c08638"
CHOC = "#6a3a24"
WAFER = "#ffa2b8"
CUSTARD = "#fae496"
EGG = "#fff4d8"
CHITIN = "#1c1a28"
QUEEN = "#3d2c68"
QUEEN_DARK = "#2e2150"
GOLD = "#ffd24a"
CRIMSON = "#c0203a"
LEAF = "#58c84c"
LEAF_DARK = "#44ae40"
LEAF_VEIN = "#b4ec8c"
FRAME = "#36b244"
FRAME_DARK = "#288a34"
FRAME_LIGHT = "#5ad060"
WOOD = "#b87a44"
WOOD_DARK = "#9a6236"
SPRINKLES = ("#ff5a8a", "#ffd23a", "#3ac8ff", "#7ae04a", "#ff8a2a", "#b46aff")
SIGN = "#fff6dc"
INK = "#3a2a4a"
WARM = "#fff0b8"


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    x0, x1 = min(x0, x1), max(x0, x1)
    z0, z1 = min(z0, z1), max(z0, z1)
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, x given as distances from the middle."""
    return box(h.b, h.sx * x0, h.sx * x1, y0, y1, z0, z1, c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat board whose face looks along ``facing``; ``x, z`` is the plane
    of its back."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def sticker(b, x, y, z, w, hgt, facing, decal):
    """Only the drawing, nothing round it: ink on the glass."""
    part = panel(b, x, y, z, w, hgt, facing, "#ffffff", decal=decal, d=0.1)
    part["a"] = -1.0
    return part


def lying(b, x, y, z, w, d, turn, colour, decal, ink=False, **kw):
    """A drawing on a floor, its foot towards the south (``turn`` 0): the
    face of a thin board laid flat on ``y``."""
    part = b.box([x, y + 0.04, z], [w, d, 0.08], colour, r=[-math.pi / 2.0, turn, 0.0], decal=decal,
                 collide=False, **kw)
    if ink:
        part["a"] = -1.0
    return part


def text(words: str, w: float, hgt: float, background: str = SIGN, colour: str = INK) -> str:
    return kit.sign_decal(words, background, colour, w / hgt)


def board(b, x, y, z, w, hgt, facing, words, background=SIGN, colour=INK, d=0.3, **kw):
    return panel(b, x, y, z, w, hgt, facing, background, decal=text(words, w, hgt, background, colour),
                 d=d, **kw)


def rod(b, a, c, w, colour, kind="box", **kw):
    """A bar from point ``a`` to point ``c`` (turned, so decoration)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, phi, 0.0], **kw)


def wrapped(part):
    """The part's decal printed on every face of it."""
    part["dw"] = 1
    return part


def ghost(b, x0, x1, y0, y1, z0, z1):
    """Something solid that is not seen, inside something seen that is not
    solid (anything round or turned)."""
    return box(b, x0, x1, y0, y1, z0, z1, "#ffffff", alpha=0.0)


def shade(colour: str, k: float) -> str:
    n = int(colour[1:], 16)
    ch = [min(255, max(0, int(round(v * k)))) for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255)]
    return "#%02x%02x%02x" % tuple(ch)


def both(x0, x1):
    """The spans a magnitude span makes on the map: one across the middle,
    or one each side."""
    if x0 <= 1e-6:
        return ((0, -x1, x1),)
    return ((-1, -x1, -x0), (1, x0, x1))


def log(h: Half, x, y, z, length, dia, axis, colour, decal="", **kw):
    """Something round lying down along ``axis`` (a crayon, a stack on its
    side): the round is drawn, a square inside it stops you."""
    turned = [0.0, 0.0, math.pi / 2.0] if axis == "x" else [math.pi / 2.0, 0.0, 0.0]
    part = h.cyl(x, y + dia / 2.0, z, dia, length, dia, colour, r=turned, collide=False, decal=decal, **kw)
    k = dia * 0.44
    if axis == "x":
        ghost(h.b, h.x(x - length / 2.0), h.x(x + length / 2.0), y, y + dia * 0.94, z - k, z + k)
    else:
        ghost(h.b, h.x(x - k), h.x(x + k), y, y + dia * 0.94, z - length / 2.0, z + length / 2.0)
    return part


def round_slab(b, x, z, r, y0, y1, colour, kind="cyl", collide=True, **kw):
    """A broad round thing you can stand on: the disc is drawn, three plain
    boxes make as much of a circle of it as anybody will notice."""
    part = b.add(kind, [x, (y0 + y1) / 2.0, z], [r * 2.0, y1 - y0, r * 2.0], colour, r=[0.0, 0.4, 0.0],
                 collide=False, **kw)
    if collide:
        for k, (fx, fz) in enumerate(((0.96, 0.38), (0.74, 0.74), (0.38, 0.96))):
            ghost(b, x - r * fx, x + r * fx, y0 + 0.01 + 0.02 * k, y1 - 0.02 * k, z - r * fz, z + r * fz)
    return part


def tube(b, x, z, ceiling, length, axis="x", colour=WARM, width=1.6):
    """A strip of light set into a ceiling."""
    size = [length, 0.5, width] if axis == "x" else [width, 0.5, length]
    return b.box([x, ceiling - 0.15, z], size, colour, material="neon")


def arch_light(h: Half, x, y, colour, half=8.0, tall=12.0):
    """A hoop of light round a tunnel along x: both walls and the roof."""
    for s in (-1, 1):
        hbox(h, x - 0.5, x + 0.5, y, y + tall - 4.3, s * half, s * (half - 0.2), colour, material="neon")
    hbox(h, x - 0.5, x + 0.5, y + tall - 0.5, y + tall - 0.3, 4.0 - half, half - 4.0, colour, material="neon")


def stairs(h: Half, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
           colour: str, fill: float, edge: str = "", rise: float = 1.6, wall: str = "",
           sides: Sequence[int] = ()) -> None:
    """A flight on ``h``'s half (x as distances), solid down to ``fill``,
    with a bright nosing along every tread; ``wall`` puts a stepped
    balustrade of that colour along the ``sides`` (-1 the lo side, 1 the
    hi)."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    if axis == "x":
        h.flight_x(near, far, lo, hi, y0, y1, colour, fill=fill, rise=rise, studs=True)
    else:
        h.flight_z(near, far, lo, hi, y0, y1, colour, fill=fill, rise=rise, studs=True)
    run, up = (far - near) / steps, (y1 - y0) / steps
    ahead = 1.0 if run > 0 else -1.0

    def lay(a, c, yb, yt, p, q, col, **kw):
        a, c = sorted((a, c))
        if axis == "x":
            hbox(h, a, c, yb, yt, p, q, col, **kw)
        else:
            hbox(h, p, q, yb, yt, a, c, col, **kw)
    for i in range(steps):
        a, c, top = near + run * i, near + run * (i + 1), y0 + up * (i + 1)
        for s in sides if wall else ():
            p, q = (lo, lo + 0.8) if s < 0 else (hi - 0.8, hi)
            lay(a, c, top, top + 2.2, p, q, wall)
        if not edge or (up < 0 and i == steps - 1):
            continue
        # the riser between this tread and the one below it
        at, out = (a, -ahead) if up > 0 else (c, ahead)
        lay(at, at + out * 0.08, top - 0.5, top - 0.1, lo + 0.9, hi - 0.9, edge, collide=False, material="neon")


# ====================================================================== gel
Shape = Callable[[float, float], bool]


def area(x0, x1, z0, z1) -> Shape:
    z0, z1 = min(z0, z1), max(z0, z1)
    return lambda x, z: x0 < x < x1 and z0 < z < z1


def room(x0, x1, z0, z1, cut=8.0) -> Shape:
    """A chamber with its corners cut off in steps, ``cut`` along each side."""
    z0, z1 = min(z0, z1), max(z0, z1)

    def f(x, z):
        return x0 < x < x1 and z0 < z < z1 and min(x - x0, x1 - x) + min(z - z0, z1 - z) >= cut
    return f


def rough(cx, cz, rx, rz, seed, p=5.0, amount=0.045) -> Shape:
    """A square-shouldered block with a wandering edge, the way gel splits."""
    def f(x, z):
        x = cx + (math.floor((x - cx) / 8.0) + 0.5) * 8.0
        z = cz + (math.floor((z - cz) / 8.0) + 0.5) * 8.0
        dx, dz = (x - cx) / rx, (z - cz) / rz
        r = (abs(dx) ** p + abs(dz) ** p) ** (1.0 / p)
        a = math.atan2(dz, abs(dx))
        return r <= 1.0 + (math.sin(a * 4.0 + seed) * 0.6 + math.sin(a * 9.0 + seed * 2.3) * 0.4) * amount
    return f


class Gel:
    """The gel as cells: filled in lumps, then dug.

    Everything is given for the half with x positive (the middle of the map
    is x = 0) and comes out mirrored.  A digger's tint soaks into the gel
    round what it dug, so every chamber glows its own colour; the cells are
    then merged into blocks, none so big that the bubbles printed on it
    stretch."""

    def __init__(self, bands: Sequence[float], nx: int, nz: int):
        self.bands = tuple(bands)
        self.nx, self.nz = nx, nz
        self.cells: Dict[Tuple[int, int, int], str] = {}
        self.dug: Dict[Tuple[int, int, int], str] = {}
        self.was: set = set()

    def _where(self, inside: Shape, y0: float, y1: float) -> Iterable[Tuple[int, int, int]]:
        flat = [(i, j) for i in range(self.nx) for j in range(-self.nz, self.nz)
                if inside((i + 0.5) * CS, (j + 0.5) * CS)]
        for k in range(len(self.bands) - 1):
            if self.bands[k] >= y0 - 1e-6 and self.bands[k + 1] <= y1 + 1e-6:
                for i, j in flat:
                    yield (i, j, k)

    def fill(self, inside: Shape, y0: float, y1: float, tint: str = "aqua") -> None:
        for cell in self._where(inside, y0, y1):
            self.cells[cell] = tint
            self.was.add(cell)
            self.dug.pop(cell, None)

    def dig(self, inside: Shape, y0: float, y1: float, tint: str = "") -> None:
        for cell in self._where(inside, y0, y1):
            self.cells.pop(cell, None)
            self.dug[cell] = tint or self.dug.get(cell, "")

    def tunnel(self, along: str, lo: float, hi: float, at: float, y: float, tint: str = "",
               half: float = 8.0, tall: float = 12.0) -> None:
        """A tunnel ``2 * half`` wide and ``tall`` high, its roof arched a step."""
        lo, hi = min(lo, hi), max(lo, hi)
        for y0, y1, w in ((y, y + tall - 4.0, half), (y + tall - 4.0, y + tall, half - 4.0)):
            if along == "x":
                self.dig(area(lo, hi, at - w, at + w), y0, y1, tint)
            else:
                self.dig(area(at - w, at + w, lo, hi), y0, y1, tint)

    def soak(self, reach: int = 2) -> None:
        """Let each dug place's tint into the gel within ``reach`` cells."""
        near: Dict[Tuple[int, int, int], int] = {}
        tints: Dict[Tuple[int, int, int], str] = {}
        steps = [(abs(di) + abs(dj) + abs(dk) * 2, di, dj, dk) for di in range(-reach, reach + 1)
                 for dj in range(-reach, reach + 1) for dk in (-1, 0, 1)]
        for (i, j, k), tint in self.dug.items():
            if not tint or tint == "aqua":
                continue
            for d, di, dj, dk in steps:
                cell = (i + di, j + dj, k + dk)
                if cell in self.cells and d < near.get(cell, 99):
                    near[cell], tints[cell] = d, tint
        self.cells.update(tints)

    def open(self, i: int, j: int, k: int) -> bool:
        """Is there nothing solid at a cell (its mirror twin across x = 0)?"""
        return (-1 - i if i < 0 else i, j, k) not in self.cells

    def blocks(self, seed: int):
        """(x0, x1, y0, y1, z0, z1, tint, whether any of it shows)."""
        rng = random.Random(seed)
        top = len(self.bands) - 2
        shows = {(i, j, k): (self.open(i - 1, j, k) or self.open(i + 1, j, k) or
                             self.open(i, j - 1, k) or self.open(i, j + 1, k) or
                             (k > 0 and self.open(i, j, k - 1)) or
                             (k < top and self.open(i, j, k + 1))) for i, j, k in self.cells}
        done: set = set()
        out = []

        def grow(cell, caps, want):
            i, j, k = cell
            tint = self.cells[cell]

            def ok(a, c, e):
                q = (a, c, e)
                return q not in done and q in self.cells and (
                    not shows[q] or (want and self.cells[q] == tint))
            best = (0, 1, 1, 1)
            for order in ("kij", "kji", "ijk", "jik"):
                n = {"i": 1, "j": 1, "k": 1}
                for axis in order:
                    while n[axis] < caps[axis]:
                        span = {a: range(n[a]) for a in "ijk"}
                        span[axis] = (n[axis],)
                        if not all(ok(i + p, j + q, k + r) for p in span["i"] for q in span["j"]
                                   for r in span["k"]):
                            break
                        n[axis] += 1
                size = n["i"] * n["j"] * n["k"]
                if size > best[0]:
                    best = (size, n["i"], n["j"], n["k"])
            _size, ni, nj, nk = best
            done.update((i + p, j + q, k + r) for p in range(ni) for q in range(nj) for r in range(nk))
            out.append((i * CS, (i + ni) * CS, self.bands[k], self.bands[k + nk],
                        j * CS, (j + nj) * CS, tint, want))
        order = sorted(self.cells, key=lambda c: (c[2], c[1], c[0]))
        for cell in order:
            if cell not in done and shows[cell]:
                wide = 3 if cell[0] == 0 else rng.choice((4, 5, 6))
                grow(cell, {"i": wide, "k": rng.choice((3, 4, 5)), "j": rng.choice((4, 5, 6))}, True)
        for cell in order:
            if cell not in done:
                grow(cell, {"i": 12, "k": 8, "j": 12}, False)
        return out

    def rim(self, z: float, k: int, side: int = 1) -> float:
        """How far out from the middle the gel reaches at ``z`` on band ``k``:
        the Queen's block's east face (``side`` 1), or the nest's west (-1)."""
        j = int(math.floor(z / CS))
        row = [i for i in range(self.nx) if (i, j, k) in self.was]
        if side > 0:
            return (max([i for i in row if i < 38] or [0]) + 1) * CS
        return min([i for i in row if i >= 38] or [self.nx]) * CS


def rects(cells: Iterable[Tuple[int, int]], cap: int = 24) -> List[Tuple[int, int, int, int]]:
    """A set of (i, j) cells as rectangles (i0, i1, j0, j1)."""
    left, out = set(cells), []
    for i, j in sorted(left, key=lambda c: (c[1], c[0])):
        if (i, j) not in left:
            continue
        ni = nj = 1
        while ni < cap and (i + ni, j) in left:
            ni += 1
        while nj < cap and all((i + p, j + nj) in left for p in range(ni)):
            nj += 1
        left.difference_update((i + p, j + q) for p in range(ni) for q in range(nj))
        out.append((i, i + ni, j, j + nj))
    return out


def _dig() -> Gel:
    """The three blocks, the sill along the north glass and the arch that
    joins it to the Queen's block, dug out."""
    g = Gel(BANDS, 75, 54)
    for k in range(8):
        y0, y1 = BANDS[k], BANDS[k + 1]
        out = 4.0 if k == 0 else (-4.0 if k in (1, 2) else 0.0)
        for (cx, cz, rx, rz), seed in ((MESA, 1.0), (NEST, 2.6)):
            g.fill(rough(cx, cz, rx + out, rz + out, seed), y0, y1)
    # the sill: a shelf of gel along the glass (the ground climbs to it)
    g.fill(area(0.0, 116.0, 188.0, 216.0), 0.0, MID)
    g.fill(area(208.0, 264.0, 188.0, 216.0), 0.0, MID)
    # the arch from the granary's ledge over the canyon to the sill
    g.fill(area(88.0, 100.0, 92.0, 188.0), 12.0, MID)
    for z0, z1, y0 in ((88.0, 104.0, 0.0), (104.0, 112.0, 4.0), (112.0, 120.0, 8.0),
                       (176.0, 188.0, 0.0), (168.0, 176.0, 4.0), (160.0, 168.0, 8.0)):
        g.fill(area(88.0, 100.0, z0, z1), y0, 12.0)
    # ---- the Queen's block, the ground floor
    g.tunnel("z", 48.0, 116.0, 0.0, 0.0)
    for y0, y1, w in ((0.0, 12.0, 16.0), (12.0, 16.0, 12.0), (16.0, 20.0, 8.0)):
        g.dig(area(0.0, w, -120.0, -48.0), y0, y1)
    g.tunnel("x", 40.0, 64.0, 0.0, 0.0)
    g.tunnel("x", 96.0, 136.0, 0.0, 0.0)
    for s in (-1, 1):
        g.tunnel("z", s * 16.0, s * 52.0, 72.0, 0.0)
        g.tunnel("z", s * 84.0, s * 120.0, 76.0, 0.0)
        g.tunnel("z", s * 20.0, s * 40.0, 84.0, MID)
    # ...and upstairs: the royal boxes, the leaf's end, the loggia
    g.tunnel("x", 36.0, 68.0, 0.0, MID)
    g.tunnel("x", 100.0, 136.0, 0.0, MID)
    g.tunnel("z", 40.0, 92.0, 0.0, MID)
    g.dig(area(0.0, 56.0, 84.0, 120.0), MID, 28.0)
    g.dig(area(48.0, 64.0, 76.0, 92.0), MID, 24.0)
    g.tunnel("z", -84.0, -120.0, 88.0, MID)
    for y0, y1, x, z, cut in ((0.0, 16.0, 48.0, 56.0, 20.0), (16.0, 20.0, 44.0, 52.0, 20.0),
                              (20.0, 24.0, 40.0, 48.0, 20.0), (24.0, 28.0, 32.0, 40.0, 16.0),
                              (28.0, 32.0, 20.0, 24.0, 8.0)):
        g.dig(room(-x, x, -z, z, cut), y0, y1, "queen")
    g.dig(area(32.0, 48.0, -40.0, 40.0), 16.0, 24.0, "queen")
    g.dig(area(28.0, 48.0, -12.0, 12.0), 24.0, 28.0, "queen")
    for s in (-1, 1):                    # four pillars left standing under the dome
        g.fill(area(24.0, 32.0, s * 32.0, s * 40.0), 0.0, 28.0, "queen")
    g.dig(area(60.0, 100.0, -20.0, 20.0), 0.0, 8.0, "nurse")
    g.dig(area(64.0, 96.0, -16.0, 16.0), 8.0, 12.0, "nurse")
    g.dig(area(64.0, 104.0, -24.0, 24.0), MID, 24.0, "nurse")
    g.dig(area(68.0, 100.0, -20.0, 20.0), 24.0, 28.0, "nurse")
    for s, tint in ((1, "grain"), (-1, "fungus")):
        g.dig(room(56.0, 92.0, s * 48.0, s * 88.0, 4.0), 0.0, 12.0, tint)
        g.dig(area(60.0, 88.0, s * 52.0, s * 84.0), 12.0, 16.0, tint)
        g.dig(room(52.0, 104.0, s * 36.0, s * 92.0, 8.0), 16.0, 28.0, tint)
    g.dig(area(92.0, 104.0, 60.0, 84.0), 28.0, 32.0, "grain")
    g.dig(room(60.0, 84.0, -80.0, -56.0, 8.0), 28.0, 32.0, "fungus")
    g.dig(area(88.0, 100.0, 84.0, 112.0), MID, 24.0)
    # the mushroom grotto, off the south gate
    g.dig(room(24.0, 56.0, -100.0, -60.0, 8.0), 0.0, 12.0, "fungus")
    g.dig(area(28.0, 52.0, -96.0, -64.0), 12.0, 16.0, "fungus")
    g.dig(area(48.0, 64.0, -84.0, -64.0), 0.0, 12.0, "fungus")
    g.dig(area(12.0, 28.0, -84.0, -68.0), 0.0, 12.0)
    # columns left standing along the loggia
    for x in (12.0, 28.0, 44.0):
        g.fill(area(x, x + 4.0, 96.0, 104.0), MID, 28.0)
    # ---- the nest
    g.tunnel("x", 168.0, 212.0, 0.0, 0.0)
    g.tunnel("x", 168.0, 200.0, 0.0, MID)
    for s, tint in ((1, "museum"), (-1, "barracks")):
        g.tunnel("z", s * 32.0, s * 56.0, 244.0, 0.0)
        g.tunnel("z", s * 80.0, s * 120.0, 244.0, 0.0)
        g.tunnel("z", s * 44.0, s * 120.0, 244.0, MID)
        g.dig(area(208.0, 296.0, s * 52.0, s * 84.0), 0.0, 8.0, tint)
        g.dig(area(212.0, 292.0, s * 56.0, s * 80.0), 8.0, 12.0, tint)
        g.dig(area(252.0, 292.0, s * 48.0, s * 60.0), MID, 32.0, "nest")
        g.dig(area(208.0, 216.0, s * 8.0, s * 36.0), 0.0, 16.0, "nest")
    g.dig(room(208.0, 280.0, -36.0, 36.0, 16.0), 0.0, 16.0, "nest")
    g.dig(room(196.0, 292.0, -48.0, 48.0, 20.0), 16.0, 32.0, "nest")
    g.soak()
    return g


def _dig_drain() -> Gel:
    """The drain under it all: only the skin of gel round what is dug."""
    dug = Gel(DRAIN, 75, 54)

    def lane(along, lo, hi, at, tint="drain", half=8.0):
        dug.tunnel(along, lo, hi, at, D_FLOOR, tint, half=half, tall=14.0)
    lane("x", 32.0, 296.0, 0.0)
    dug.dig(room(-36.0, 36.0, -36.0, 36.0, 12.0), -20.0, -6.0, "honey")
    lane("z", -64.0, -4.0, 40.0)
    dug.dig(area(32.0, 48.0, -96.0, -60.0), -20.0, -6.0, "fungus")
    dug.dig(room(120.0, 184.0, -44.0, 44.0, 16.0), -20.0, -6.0, "drain")
    dug.dig(area(136.0, 168.0, -44.0, -28.0), -20.0, -6.0, "drain")
    dug.dig(room(220.0, 268.0, -20.0, 20.0, 8.0), -20.0, -6.0, "nest")
    dug.dig(area(284.0, 296.0, -8.0, 80.0), -20.0, -6.0, "museum")
    g = Gel(DRAIN, 76, 54)
    g.dug = dict(dug.dug)
    for i, j, k in dug.dug:
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                cell = (i + di, j + dj, k)
                if cell[0] >= 0 and cell not in dug.dug:
                    g.cells[cell] = "drain"
    g.soak(1)
    return g


def _lay_gel(b, g: Gel, seed: int) -> None:
    """Every block of it, lit from inside, bubbles printed on all its faces;
    the gel greens towards red's end and blues towards blue's."""
    rng = random.Random(seed)
    lo, hi = g.bands[0], g.bands[-1]
    for x0, x1, y0, y1, z0, z1, tint, shows in g.blocks(seed):
        z0, z1 = max(z0, -HALF[1]), min(z1, HALF[1])
        level = min(3, int(4.0 * ((y0 + y1) / 2.0 - lo) / (hi - lo)))
        k = rng.uniform(0.94, 1.06)
        wide, tall, deep = x1 - x0, y1 - y0, z1 - z0
        flat = max(wide, deep) / tall > 2.6
        roomy = tall >= 8.0 and max(wide, deep) >= 16.0
        deco = "antfarm_gel%s%d" % ("w" if flat else ("t" if roomy and rng.random() < 0.3 else ""),
                                    rng.randrange(3 if flat or not roomy else 2))
        for sx, a, c in both(x0, x1):
            if tint == "nest":
                ramp = NESTS["red" if sx < 0 else "blue"]
            elif tint == "aqua" and x0 >= 40.0:
                ramp = GEL["green" if sx < 0 else "blue"]
            else:
                ramp = GEL[tint]
            part = box(b, a, c, y0, y1, z0, z1, shade(ramp[level], k), material="neon",
                       decal=deco if shows else "")
            if shows:
                part["dw"] = 1


def _floors(b, g: Gel, k: int, holes: Sequence = (), thick: float = PLATE, sink: float = 0.0) -> None:
    """What every chamber dug on band ``k`` is floored with, wherever there
    is gel (or the ground) under it."""
    y = g.bands[k] - sink
    by: Dict[str, set] = {}
    for (i, j, kk), tint in g.dug.items():
        if kk != k or (k > 0 and (i, j, k - 1) not in g.cells) or (g.was and (i, j, kk) not in g.was):
            continue
        x, z = (i + 0.5) * CS, (j + 0.5) * CS
        if any(q[0] < x < q[1] and q[2] < z < q[3] for q in holes):
            continue
        by.setdefault(tint, set()).add((i, j))
    for tint, cells in sorted(by.items()):
        for i0, i1, j0, j1 in rects(cells):
            for sx, a, c in both(i0 * CS, i1 * CS):
                colour = NEST_FLOOR["red" if sx < 0 else "blue"] if tint == "nest" else FLOORS[tint]
                box(b, a, c, y, y + thick, j0 * CS, j1 * CS, colour, studs=True)


def _lid(b, g: Gel) -> None:
    """The toy's green lid over the gel, a lip of it proud of the cliffs,
    open wherever the gel is dug right up through the top."""
    cells = {(i * 2 + p, j * 2 + q) for i, j, k in g.cells if k == 7 for p in (0, 1) for q in (0, 1)}
    grown = {(i + di, j + dj) for i, j in cells for di in (-1, 0, 1) for dj in (-1, 0, 1) if i + di >= 0}
    ups = [GRAIN_UP, NEST_UP, (NEST_UP[0], NEST_UP[1], -NEST_UP[3], -NEST_UP[2])]
    grown = {(i, j) for i, j in grown if i < 150 and not any(
        q[0] < i * 2.0 + 1.0 < q[1] and q[2] < j * 2.0 + 1.0 < q[3] for q in ups)}
    for i0, i1, j0, j1 in rects(grown, 24):
        for _sx, a, c in both(i0 * 2.0, i1 * 2.0):
            box(b, a, c, 32.0, LID, j0 * 2.0, j1 * 2.0,
                GRASS if (i0 // 24 + j0 // 24) % 2 else "#44b84a", studs=True)


# ================================================================== terrain
FLAT = (                                 # where something stands, and how high its ground is
    (0.0, 68.0, 104.0, 180.0, 0.0),      # the Crumb Exchange and its stairs
    (0.0, 28.0, -120.0, -96.0, 0.0),     # the south gate
    (64.0, 92.0, 92.0, 122.0, 0.0),      # the granary's back door
    (60.0, 96.0, -116.0, -88.0, 0.0),    # the garden's
    (120.0, 188.0, -14.0, 14.0, 0.0),    # the rift's road
    (124.0, 176.0, -56.0, -20.0, 0.0),
    (136.0, 168.0, 16.0, 48.0, 0.0),
    (134.0, 170.0, 52.0, 84.0, 0.0),
    (132.0, 172.0, -104.0, -58.0, 0.0),
    (228.0, 260.0, 84.0, 124.0, 0.0),
    (228.0, 260.0, -124.0, -84.0, 0.0),
    (124.0, 188.0, 128.0, 172.0, 0.0),
    (124.0, 184.0, -176.0, -124.0, 0.0),
    (48.0, 124.0, -192.0, -112.0, 0.0),
    (204.0, 268.0, -188.0, -112.0, 0.0),
    (248.0, 300.0, 120.0, 180.0, 0.0),
)
HILLS = (                                # low domes of crumbled gel: x, z, radius, height
    (110.0, 150.0, 22.0, 8.0),
    (214.0, 160.0, 26.0, 8.0),
    (152.0, 112.0, 20.0, 6.0),
    (152.0, -112.0, 18.0, 4.0),
    (196.0, -126.0, 16.0, 6.0),
    (284.0, -146.0, 24.0, 10.0),
    (276.0, 112.0, 18.0, 6.0),
    (30.0, -196.0, 12.0, 4.0),
)
STREAM_Z = (-208.0, -200.0)
STREAM_X = 276.0


def ground_height(x: float, z: float) -> float:
    """The canyon floors: banks, domes and terraces, two units a step; the
    pool and the stream it runs over into; the way up to the sill."""
    x = abs(x)
    d = math.hypot(x - POOL[0], z - POOL[1])
    if d < 34.0:
        return 0.0
    if x < 8.0 and -204.0 < z < -186.0:
        return 0.0                       # where the pool runs over
    if d < 44.0:
        return 2.0                       # its beach
    if STREAM_Z[0] < z < STREAM_Z[1]:
        return 0.0 if x < STREAM_X else 2.0
    if z < STREAM_Z[0]:                  # the bank under the glass
        return 4.0 + 2.0 * math.floor(1.5 + 1.5 * math.sin(x * 0.035 + 0.8))
    if z > 188.0:                        # up to the sill at either end of the dip
        if x < 162.0:
            return max(4.0, 16.0 - 2.0 * math.ceil((x - 116.0) / 4.0))
        if x < 236.0:
            return max(4.0, 16.0 - 2.0 * math.ceil((208.0 - x) / 4.0))
        return max(4.0, 16.0 - 2.0 * math.ceil((x - 264.0) / 4.0))
    for x0, x1, z0, z1, v in FLAT:
        if x0 <= x <= x1 and z0 <= z <= z1:
            return v
    n = (math.sin(x * 0.045 + 1.1) * math.cos(z * 0.055 - 0.6) +
         math.sin(x * 0.023 - z * 0.041 + 2.2) * 0.8)
    h = 1.6 + n * 2.0
    for hx, hz, r, top in HILLS:
        q = math.hypot(x - hx, z - hz) / r
        if q < 1.0:
            h = max(h, top * min(1.0, (1.0 - q) * 1.7) + 0.4)
    if z > 176.0:                        # banks up to the sill and along the stream
        h = max(h, (z - 176.0) / 3.0)
    elif z < -192.0:
        h = max(h, 2.0)
    return min(10.0, max(0.0, 2.0 * math.floor(h / 2.0)))


def _terrain(b, g: Gel) -> None:
    levels: Dict[float, set] = {}
    for i in range(75):
        for j in range(-54, 54):
            if (i, j, 0) in g.was:
                continue
            x, z = (i + 0.5) * CS, (j + 0.5) * CS
            h = ground_height(x, z)
            if h > 0:
                levels.setdefault(h, set()).add((i, j))
    for h, cells in sorted(levels.items()):
        for i0, i1, j0, j1 in rects(cells, 14):
            for _sx, a, c in both(i0 * CS, i1 * CS):
                box(b, a, c, 0.0, h, max(j0 * CS, -HALF[1]), min(j1 * CS, HALF[1]),
                    RAMP[min(7, int(h / 2) - 1)], studs=True)
    # the water: the pool under the dropper and the stream along the glass
    wet: set = set()
    for i in range(75):
        for j in range(-54, -28):
            x, z = (i + 0.5) * CS, (j + 0.5) * CS
            if (math.hypot(x - POOL[0], z - POOL[1]) < 34.0 or (x < 8.0 and -200.0 < z < -186.0)
                    or (STREAM_Z[0] < z < STREAM_Z[1] and x < STREAM_X)) and (i, j, 0) not in g.was:
                wet.add((i, j))
    for i0, i1, j0, j1 in rects(wet, 40):
        for _sx, a, c in both(i0 * CS, i1 * CS):
            box(b, a, c, 0.0, 0.12, j0 * CS, j1 * CS, "#58c8e0", collide=False)
            box(b, a, c, 1.1, 1.4, j0 * CS, j1 * CS, "#7ce8f8", collide=False, material="glass", alpha=0.5)


class Tops:
    """What stands under a point, quickly: every solid top the map has."""

    CELL = 8.0

    def __init__(self, b: kit.RelayArea):
        self.b = b
        self.grid: Dict[Tuple[int, int], List[Tuple[float, ...]]] = {}
        self.seen = b.start
        self.catch_up()

    def catch_up(self) -> None:
        """Take in whatever has been built since."""
        b = self.b
        held, b.start = b.start, self.seen
        for lo, hi in b._solids():
            for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                    self.grid.setdefault((cx, cz), []).append((lo[0], hi[0], lo[2], hi[2], hi[1]))
        b.start, self.seen = held, len(b.parts)

    def at(self, x: float, z: float, below: float = 40.0) -> float:
        best = -30.0
        for x0, x1, z0, z1, top in self.grid.get((int(x // self.CELL), int(z // self.CELL)), ()):
            if x0 <= x <= x1 and z0 <= z <= z1 and best < top <= below:
                best = top
        return best

    def walk(self, points: Sequence[Tuple[float, float]], y: float, step: float = 2.0) -> List[List[float]]:
        """A walk along ``points`` (x, z) from height ``y``, up and down
        whatever steps are on the way, as corners an ant can follow (in the
        map's own coordinates)."""
        out: List[List[float]] = []
        y = self.at(points[0][0], points[0][1], y + 1.0)
        for (xa, za), (xb, zb) in zip(points, points[1:]):
            n = max(1, int(math.hypot(xb - xa, zb - za) / step))
            for i in range(n + (1 if (xb, zb) == tuple(points[-1]) else 0)):
                x, z = xa + (xb - xa) * i / n, za + (zb - za) * i / n
                y = self.at(x, z, y + 2.6)
                out.append([x, y, z])
        kept = [out[0]]
        for prev, here, nxt in zip(out, out[1:], out[2:]):
            straight = all(abs((here[a] - prev[a]) - (nxt[a] - here[a])) < 0.02 for a in range(3))
            if not straight:
                kept.append(here)
        kept.append(out[-1])
        return [[round(v, 2) for v in p] for p in kept]


# ================================================================ small things
def sugar_cube(h: Half, x, z, y, s=4.0, tilt=0) -> None:
    h.box(x, y + s / 2.0, z, s, s, s, SUGAR if tilt == 0 else SUGAR_SHADE, studs=True,
          decal="antfarm_sugar")["dw"] = 1


def jelly_bean(h: Half, x, z, y, colour, along="x", s=1.0) -> None:
    """A jelly bean the size of a sofa: cover, and lunch."""
    w, d = (7.0 * s, 3.4 * s) if along == "x" else (3.4 * s, 7.0 * s)
    if along == "x":
        h.box(x, y + 1.5 * s, z, w * 0.72, 3.0 * s, d, colour)
        h.box(x, y + 1.42 * s, z, w, 2.2 * s, d * 0.78, colour)
        h.box(x + w * 0.12, y + 3.05 * s, z - d * 0.2, w * 0.3, 0.1, d * 0.16, "#ffffff", collide=False)
    else:
        h.box(x, y + 1.5 * s, z, w, 3.0 * s, d * 0.72, colour)
        h.box(x, y + 1.42 * s, z, w * 0.78, 2.2 * s, d, colour)
        h.box(x - w * 0.2, y + 3.05 * s, z + d * 0.12, w * 0.16, 0.1, d * 0.3, "#ffffff", collide=False)


def sprinkle(h: Half, x, z, y, colour, along="x") -> None:
    if along == "x":
        h.box(x, y + 0.7, z, 6.0, 1.4, 1.4, colour)
    else:
        h.box(x, y + 0.7, z, 1.4, 1.4, 6.0, colour)


def seed_boat(h: Half, x, z, y, along="z", s=1.0) -> None:
    """A sunflower seed in its shell, striped, big enough to sail."""
    for k, (l, w, y0, y1) in enumerate(((8.0, 5.6, 0.0, 1.3), (12.0, 5.0, 1.3, 2.6), (15.0, 3.4, 0.5, 2.0),
                                        (10.0, 3.6, 2.6, 3.4))):
        w3, d3 = (l * s, w * s) if along == "x" else (w * s, l * s)
        part = h.box(x, y + (y0 + y1) / 2.0 * s, z, w3, (y1 - y0) * s, d3, SEED if k != 3 else "#3a342e",
                     decal="antfarm_seed" if k != 2 else "")
        part["dw"] = 1


def kernel(h: Half, x, z, y, s=1.0) -> None:
    """A corn kernel, sat on its white root."""
    h.box(x, y + 0.5 * s, z, 2.0 * s, 1.0 * s, 1.8 * s, WHITE)
    h.box(x, y + 2.4 * s, z, 3.6 * s, 2.8 * s, 3.0 * s, CORN, studs=True)
    h.box(x, y + 2.2 * s, z, 4.2 * s, 1.9 * s, 2.5 * s, "#ffb81e")


def popcorn(h: Half, x, z, y, s=1.0, k=0) -> None:
    c = (WHITE, "#fff0c8", "#fffaf0")
    h.box(x, y + 1.6 * s, z, 4.2 * s, 3.2 * s, 3.8 * s, c[k % 3])
    h.box(x + 1.7 * s, y + 2.6 * s, z + 0.8 * s, 2.6 * s, 2.4 * s, 2.8 * s, c[(k + 1) % 3])
    h.box(x - 1.4 * s, y + 3.1 * s, z - 0.9 * s, 2.8 * s, 2.2 * s, 2.6 * s, c[(k + 2) % 3])
    h.box(x + 0.2 * s, y + 0.7 * s, z - 2.0 * s, 1.4 * s, 1.2 * s, 1.2 * s, "#d8902a")


def mushroom(b, x, z, y, height, cap, colour, spots="#ffe8ff", trunk="#f6dcf0", solid_cap=True,
             w=3.0) -> None:
    """A glowing toadstool: a stem you can hide behind, a cap you can (from
    somewhere higher) stand on, gills lit underneath."""
    b.box([x, y + height / 2.0, z], [w, height, w], trunk)
    b.box([x, y + 0.5, z], [w + 1.0, 1.0, w + 1.0], trunk)
    top = y + height
    b.box([x, top - 0.55, z], [cap * 0.84, 0.5, cap * 0.84], "#ffb8f4", material="neon", collide=False)
    kw = {"collide": solid_cap}
    b.box([x, top + 0.6, z], [cap, 1.8, cap], colour, **kw)
    b.box([x, top + 2.1, z], [cap * 0.74, 1.4, cap * 0.74], colour, studs=True, **kw)
    b.box([x, top + 3.1, z], [cap * 0.4, 0.8, cap * 0.4], colour, studs=True, **kw)
    r = cap / 2.0
    for k, (dx, dz) in enumerate(((0.62, 0.1), (-0.5, 0.44), (0.05, -0.62), (-0.55, -0.4), (0.4, 0.6))):
        b.box([x + dx * r * 0.62, top + 2.84, z + dz * r * 0.62], [1.2, 0.1, 1.2], spots, collide=False,
              material="neon")
    for facing, (ox, oz) in OUT.items():
        for t in (-0.55, 0.15, 0.62):
            px = x + ox * r + (oz * r * t)
            pz = z + oz * r + (ox * r * t)
            panel(b, px, top + 0.75, pz, 1.1, 0.9, facing, spots, d=0.08, material="neon")


def egg_rack(h: Half, x0, x1, z0, z1, y, rows, cols, colour=CREAM) -> None:
    """A cot of eggs: a padded box of them, warm and glowing."""
    hbox(h, x0, x1, y, y + 2.0, z0, z1, colour, studs=True)
    hbox(h, x0 + 0.4, x1 - 0.4, y + 2.0, y + 2.4, z0 + 0.4, z1 - 0.4, "#ffd8c0")
    for i in range(cols):
        for j in range(rows):
            ex = x0 + (x1 - x0) * (i + 0.5) / cols
            ez = z0 + (z1 - z0) * (j + 0.5) / rows
            h.b.add("egg", [h.x(ex), y + 3.6, ez], [1.9, 2.7, 1.9], EGG, material="neon")


def spool(h: Half, x, z, y, r, hgt, thread) -> float:
    """A reel of thread stood on end.  Returns its top."""
    round_slab(h.b, h.x(x), z, r, y, y + 1.4, WOOD)
    ghost(h.b, h.x(x) - r * 0.7, h.x(x) + r * 0.7, y + 1.4, y + hgt - 1.4, z - r * 0.7, z + r * 0.7)
    h.b.cyl([h.x(x), y + hgt / 2.0, z], [r * 1.64, hgt - 2.8, r * 1.64], thread, collide=False,
            decal="antfarm_thread", r=[0.0, 0.4, 0.0])["dw"] = 1
    round_slab(h.b, h.x(x), z, r, y + hgt - 1.4, y + hgt, WOOD)
    return y + hgt


# ============================================================ the Queen's Hall
def _hall(b) -> None:
    """A cathedral of violet gel with a hole in its roof where the lamp comes
    in, and the Queen lying in state in the middle of it.  A double stair
    each side climbs to the royal boxes over the nursery doors."""
    y = PLATE
    box(b, -23.0, 23.0, y, 1.9, -46.0, 33.0, CREAM, studs=True)
    box(b, -20.0, 20.0, 1.9, 3.5, -43.0, 30.0, "#9a6ae8", studs=True)
    for hx, y1, z0, z1 in ((23.0, 1.9, -46.0, 33.0), (20.0, 3.5, -43.0, 30.0)):
        for z, s in ((z0, -1), (z1, 1)):
            box(b, -hx, hx, y1 - 0.5, y1 - 0.12, z, z + s * 0.1, GOLD, collide=False, material="neon")
        for sx in (-1, 1):
            box(b, sx * hx, sx * (hx + 0.1), y1 - 0.5, y1 - 0.12, z0, z1, GOLD, collide=False, material="neon")
    # carpets in from the two doors, over the steps, to her chin and her tail
    for z0, z1, top in ((33.0, 108.0, y), (30.0, 33.0, 1.9), (20.0, 30.0, 3.5),
                        (-112.0, -46.0, y), (-46.0, -43.0, 1.9)):
        box(b, -5.0, 5.0, top, top + 0.08, z0, z1, CRIMSON, collide=False)
        for sx in (-1, 1):
            box(b, sx * 4.0, sx * 4.6, top + 0.08, top + 0.14, z0, z1, GOLD, collide=False)
    # an inlaid ring on the floor round the dais, and suns in the corners
    for sx in (-1, 1):
        for z in (-26.0, 0.0, 24.0):
            b.cyl([sx * 30.0, y + 0.04, z], [7.0, 0.1, 7.0], "#c890ff", collide=False)
            b.cyl([sx * 30.0, y + 0.1, z], [4.0, 0.08, 4.0], GOLD, collide=False)
    for h in halves(b):
        # the pillars: gold rings, a banner on each side that is looked at
        for s in (-1, 1):
            for py, out in ((3.0, 0.14), (14.0, 0.6), (23.0, 0.6)):
                hbox(h, 24.0 - out, 32.0 + out, py, py + 0.9, s * (32.0 - out), s * (40.0 + out), GOLD, collide=False)
            panel(b, h.x(28.0), 8.8, s * 40.0, 5.4, 9.4, "z+" if s > 0 else "z-", CRIMSON,
                  decal="antfarm_royal", d=0.16)
            panel(b, h.x(24.0), 8.8, s * 36.0, 5.4, 9.4, h.inward, CRIMSON, decal="antfarm_royal", d=0.16)
            # the royal stairs, and the box over the door between them
            stairs(h, "z", s * 38.0, s * 9.0, 38.0, 48.0, y, UP, CREAM, y, edge="#ffb0f0", wall=GOLD,
                   sides=(-1,))
        hbox(h, 34.0, 48.0, UP - 1.8, UP, -9.0, 9.0, CREAM, studs=True)
        hbox(h, 34.0, 35.0, UP, UP + 2.4, -9.0, 9.0, GOLD)
        hbox(h, 33.6, 34.0, UP - 2.6, UP + 0.6, -9.0, 9.0, CRIMSON, collide=False,
             decal="antfarm_swag")["dw"] = 1
        for z in (-8.6, 0.0, 8.6):
            h.box(34.5, UP + 2.9, z, 1.4, 1.0, 1.4, GOLD)
            h.sphere(34.5, UP + 4.0, z, 1.5, 1.5, 1.5, "#ffd8ff", material="neon", collide=False)
        # over the nursery door: whose it is
        panel(b, h.x(48.0), 13.2, 0.0, 14.0, 2.4, h.inward, h.colour,
              decal=text("%s NURSERY - SHH" % h.team.upper(), 14.0, 2.4, h.colour, "#ffffff"), d=0.16)
        # egg baskets at the foot of the dais
        for z in (-44.0, 26.0):
            hbox(h, 24.4, 29.4, y, y + 2.2, z - 2.0, z + 2.0, "#c8883a", decal="wicker")["dw"] = 1
            for k in range(3):
                b.add("egg", [h.x(25.4 + k * 1.5), y + 3.0, z + (k % 2 - 0.5)], [1.5, 2.2, 1.5], EGG,
                      material="neon", collide=False)
    # round the hole in the dome, on the lid's underside: a gold lip
    for s in (-1, 1):
        box(b, -16.0, 16.0, 30.6, 31.4, s * 24.0, s * 23.7, GOLD, material="neon")
        box(b, s * 20.0, s * 19.7, 30.6, 31.4, -20.0, 20.0, GOLD, material="neon")
    _queen(b)


def _queen(b) -> None:
    """The parts of the Queen that do not move, or that somebody could run
    into.  She breathes, looks about and lays (static rig antfarm_queen is
    drawn over these); her waist is high enough to run under."""
    base = 3.5
    box(b, -14.0, 14.0, base, base + 2.4, -40.0, -6.0, CRIMSON, studs=True)
    for sx in (-1, 1):
        for z in (-39.0, -7.0):
            b.box([sx * 13.4, base + 1.2, z], [2.2, 2.0, 2.2], GOLD)
    # her tail end, in tiers of block, striped
    box(b, -9.0, 9.0, 5.9, 18.6, -37.0, -8.0, QUEEN)
    box(b, -11.0, 11.0, 7.4, 16.8, -34.0, -11.0, QUEEN)
    # waist, chest, neck
    box(b, -2.0, 2.0, 12.0, 15.4, -8.0, 2.0, QUEEN)
    box(b, -4.8, 4.8, 11.6, 19.6, 2.0, 15.0, QUEEN)
    box(b, -3.9, 3.9, 14.0, 20.6, 15.0, 24.0, QUEEN)
    # her six legs: the shins are where a body meets them
    for sx in (-1, 1):
        for zc, zf in ((3.6, -1.0), (8.4, 9.0), (13.0, 18.5)):
            knee = [sx * 11.6, 20.6, (zc + zf) / 2.0]
            rod(b, [sx * 4.4, 15.4, zc], knee, 2.2, QUEEN)
            rod(b, knee, [sx * 16.6, base, zf], 1.7, QUEEN_DARK)
            ghost(b, sx * 14.6, sx * 17.4, base, 13.0, zf - 1.0, zf + 1.0)
            b.box([sx * 16.6, base + 0.3, zf + 0.6], [2.4, 0.6, 3.0], GOLD)
            b.box(knee, [2.9, 2.9, 2.9], GOLD, r=[0.5, 0.0, 0.5], material="metal", collide=False)


# ==================================================== nurseries and hatcheries
def _nursery(h: Half) -> None:
    """Where a team comes in: cots of eggs along the walls, a mobile over the
    pads, a door onto the rift, one into the Queen's Hall and one to each
    side."""
    b, y = h.b, PLATE
    for i in range(3):
        for j in (-1, 1):
            b.muster(h.team, h.x(70.0 + 10.0 * i), y, j * 7.0, h.yaw_out, size=6.0)
    for s in (-1, 1):
        egg_rack(h, 82.0, 98.0, *sorted((s * 14.6, s * 19.8)), y, 2, 6)
        # the wall over the cots: a frieze, and a lamp like a moon
        panel(b, h.x(90.0), 6.4, s * 20.0, 14.0, 2.6, "z-" if s > 0 else "z+", "#fff0dc",
              decal="antfarm_frieze", d=0.14)
        panel(b, h.x(60.0), 5.0, s * 14.0, 6.0, 5.0, h.outward, "#fff0dc", decal="antfarm_abc", d=0.14)
    hbox(h, 74.0, 90.0, y, y + 0.06, -2.6, 2.6, h.light, collide=False)
    tube(b, h.x(80.0), 0.0, 12.0, 24.0, "x", "#ffe0f0")
    # the way out: an arch of the team's light, the rule of the house
    for x in (104.0, 114.0, 124.0):
        arch_light(h, x, y, h.neon)
    hbox(h, 100.0, 126.0, y, y + 0.05, -1.0, 1.0, h.neon, collide=False)


def _hatchery(h: Half) -> None:
    """Upstairs: grubs tucked up in rows, being read to."""
    b, y = h.b, UP
    for s in (-1, 1):
        for x0 in (66.0, 92.0):
            hbox(h, x0, x0 + 10.0, y, y + 1.6, s * 16.0, s * 23.0, "#ffb8a0", studs=True)
            hbox(h, x0 + 0.6, x0 + 9.4, y + 1.6, y + 2.0, s * 16.4, s * 20.6, h.light)
            hbox(h, x0, x0 + 10.0, y + 1.6, y + 3.6, s * 23.0, s * 23.8, CREAM)
        panel(b, h.x(70.0), 21.6, s * 24.0, 9.0, 3.0, "z-" if s > 0 else "z+", "#fff0dc",
              decal="antfarm_frieze", d=0.14)
    hbox(h, 72.0, 96.0, y, y + 0.06, -3.0, 3.0, "#ff9ab8", collide=False)
    tube(b, h.x(84.0), 0.0, 28.0, 20.0, "x", "#ffe0f0")
    board(b, h.x(104.0), 25.2, 0.0, 9.0, 1.6, h.inward, "TO THE LEAF", "#3fae42", "#ffffff")
    for x in (108.0, 118.0):
        arch_light(h, x, y, h.neon)


# ================================================================ the granary
def _granary(h: Half) -> None:
    """Two floors of seed store: a pit of sunflower seeds like boats, corn
    and popcorn, a ledge all round it, a stair from one to the other and
    another out through the lid."""
    b, y = h.b, PLATE
    stairs(h, "z", 84.0, 52.0, 80.0, 88.0, y, UP, "#e8b060", y, edge="#ffe07a", wall=STICK_DARK, sides=(-1,))
    stairs(h, "z", 60.0, 84.0, 96.0, 104.0, UP, LID, "#e8b060", UP, edge="#ffe07a", rise=1.5)
    # the seed heap in the pit: a way to nowhere, and good cover
    seed_boat(h, 64.0, 66.0, y, "z")
    seed_boat(h, 62.0, 78.0, y, "z", 0.8)
    seed_boat(h, 63.6, 70.0, y + 3.4, "x", 0.8)
    kernel(h, 74.6, 62.0, y, 1.1)
    kernel(h, 60.6, 56.0, y, 1.0)
    popcorn(h, 74.0, 78.0, y, 1.1, 0)
    popcorn(h, 60.4, 85.0, y, 0.9, 1)
    for x, z, s in ((65.0, 57.6, 0.7), (77.4, 70.0, 0.6)):
        kernel(h, x, z, y, s)
    # sacks and jars on the ledge, along the walls; a kerb round the pit
    for x, z, k in ((54.6, 42.0, 0), (54.6, 74.0, 1), (62.0, 38.6, 2), (98.0, 38.8, 1), (101.6, 54.0, 0)):
        h.box(x, UP + 1.6, z, 4.0, 3.2, 3.6, ("#d8b070", "#c89a58", "#e4c488")[k], decal="felt")
        h.box(x, UP + 3.5, z, 2.2, 0.8, 2.0, "#b8843a")
    for x0, x1, z0, z1 in ((60.0, 78.0, 51.0, 52.0), (59.0, 60.0, 52.0, 76.0), (60.0, 86.0, 84.0, 85.0),
                           (88.0, 89.0, 60.0, 84.0)):
        hbox(h, x0, x1, UP, UP + 1.2, z0, z1, STICK, studs=True)
    for z in (60.0, 72.0):
        hbox(h, 91.6, 92.0, 6.4, 7.6, z - 1.0, z + 1.0, WARM, material="neon")
        hbox(h, 56.0, 56.4, 6.4, 7.6, z, z + 2.0, WARM, material="neon")
    panel(b, h.x(104.0), 22.0, 48.0, 8.0, 4.0, h.inward, SIGN,
          decal=text("SEEDS. EAT NOTHING UNTIL WINTER", 8.0, 4.0), d=0.16)
    board(b, h.x(74.0), 9.6, 88.0, 9.0, 2.0, "z-", "GRANARY", "#8a4a10", "#ffe8a0")
    tube(b, h.x(72.0), 44.0, 28.0, 24.0, "x", "#ffe8a0")
    tube(b, h.x(66.0), 88.0, 28.0, 10.0, "x", "#ffe8a0")


# ========================================================== the fungus garden
def _garden(h: Half) -> None:
    """The leaf-cutters' farm: they do not eat the leaves, they grow this on
    them.  Bracket fungus up one wall for a stair, a grotto of toadstools
    through the back where the way down to the drain is."""
    b, y = h.b, PLATE
    # the bracket stair: shelves of fungus, frilled with light
    n = 10
    for i in range(n):
        z0, z1 = -84.0 + 3.2 * i, -84.0 + 3.2 * (i + 1)
        top = y + 1.6 * (i + 1)
        hbox(h, 80.0, 88.0, y, top, z0, z1, ("#e868c0", "#f080cc", "#d858b4")[i % 3], studs=True)
        hbox(h, 78.8, 80.0, max(y, top - 1.0), top - 0.3, z0 + 0.2, z1 - 0.2, "#ffc0f0")
        hbox(h, 78.6, 80.0, top - 0.3, top - 0.05, z0 + 0.1, z1 - 0.1, "#ffe0fa", material="neon")
    mushroom(b, h.x(62.0), -54.6, y, 8.4, 9.0, "#ff5ac8")
    mushroom(b, h.x(74.0), -72.0, y, 9.4, 11.0, "#c04aff", spots="#fff0a0")
    mushroom(b, h.x(60.0), -86.0, y, 5.0, 5.0, "#ff8ad8", w=2.0)
    mushroom(b, h.x(98.0), -50.0, UP, 6.6, 8.0, "#ff5ac8")
    mushroom(b, h.x(100.0), -66.0, UP, 4.6, 5.6, "#ff9a4a", w=2.0)
    mushroom(b, h.x(56.0), -44.0, UP, 5.4, 6.0, "#c04aff", spots="#fff0a0", w=2.0)
    # beds of chewed leaf on the ledge, threads of white growing on them
    for x0, x1, z0, z1 in ((92.0, 103.0, -84.0, -72.0), (62.0, 76.0, -42.0, -37.6)):
        hbox(h, x0, x1, UP, UP + 1.2, z0, z1, "#5a8a3a", studs=True)
        hbox(h, x0 + 0.8, x1 - 0.8, UP + 1.2, UP + 1.7, z0 + 0.8, z1 - 0.8, "#ffe6fa")
    for x0, x1, z0, z1 in ((60.0, 78.0, -52.0, -51.0), (59.0, 60.0, -76.0, -52.0), (60.0, 80.0, -85.0, -84.0),
                           (88.0, 89.0, -80.0, -60.0)):
        hbox(h, x0, x1, UP, UP + 1.0, z0, z1, "#ff9ae0", material="neon")
    board(b, h.x(74.0), 9.4, -88.0, 9.0, 2.0, "z+", "FUNGUS GARDEN", "#5a1a5e", "#ffc0f0")
    tube(b, h.x(72.0), -44.0, 28.0, 24.0, "x", "#ffb0f0")
    # the grotto: toadstools round the stairwell, a rail of twigs
    for x, z, hg, cap, c in ((28.6, -66.0, 8.6, 8.0, "#ff5ac8"), (51.0, -94.6, 8.2, 9.0, "#c04aff"),
                             (28.0, -96.0, 5.0, 5.0, "#ff9a4a"), (52.6, -63.4, 5.2, 5.0, "#ff8ad8")):
        mushroom(b, h.x(x), z, y, hg, cap, c, w=2.4)
    x0, x1, z0, z1 = FUNGUS_DOWN
    hbox(h, x0 - 1.0, x0, y, y + 2.6, z0 + 2.0, z1, "#ffb0ec")
    hbox(h, x1, x1 + 1.0, y, y + 2.6, z0 + 2.0, z1, "#ffb0ec")
    stairs(h, "z", z0, z1, x0, x1, 0.0, D_FLOOR + PLATE, "#c878d8", D_FLOOR, edge="#ffc0f4", rise=1.6)
    # a window of pink gel in the cliff, and which way is down
    board(b, h.x(40.0), 9.0, -100.0, 10.0, 2.0, "z+", "DRAIN - MIND THE GRAIN", "#1a6a98", "#ffffff")


# ================================================================ the loggia
def _loggia(b) -> None:
    """The gallery over the north canyon, where the ants come to look at the
    child."""
    for x0, x1 in ((11.0, 12.0), (16.0, 28.0), (32.0, 44.0), (48.0, 56.0)):
        for sx in (-1, 1):
            box(b, sx * x0, sx * x1, UP, UP + 2.4, 100.0, 101.2, CREAM)
            box(b, sx * x0, sx * x1, UP + 2.4, UP + 2.8, 99.8, 101.4, GOLD, collide=False)
    for sx in (-1, 1):
        for z, x0, x1 in ((90.0, 16.0, 30.0), (90.0, 36.0, 46.0)):
            box(b, sx * x0, sx * x1, UP, UP + 1.4, z - 1.4, z + 1.4, CRIMSON, studs=True)
        panel(b, sx * 28.0, 23.4, 84.0, 20.0, 5.0, "z+", SIGN,
              decal=text("THE BIG ONE. SHOWING NIGHTLY. DO NOT TAP THE GLASS, IT UPSETS THEM", 20.0, 5.0),
              d=0.16)
        tube(b, sx * 28.0, 94.0, 28.0, 30.0, "x", "#c8f8ff")
    # a wafer over the gap to the biscuit roof
    box(b, -8.0, 8.0, UP, UP + 0.9, 98.0, 124.0, WAFER, studs=True, decal="antfarm_wafer")
    for sx in (-1, 1):
        box(b, sx * 7.2, sx * 8.0, UP + 0.9, UP + 2.6, 104.0, 120.0, "#ff7a9a")


# ====================================================== the Crumb Exchange
def _exchange(b) -> None:
    """A trading hall built of biscuits against the sill: custard-cream
    walls, a chocolate digestive for a roof (it joins the loggia to the
    sill), and the price of crumbs up on the board."""
    hx, z0, z1 = EXCHANGE
    room_walls(b, rect(-hx, hx, z0, z1), 4.0, 0.0, 14.0, CUSTARD, sides=("x-", "x+", "z-"),
               doors={"z-": [(-8.0, 8.0, 10.0)], "x-": [(126.0, 142.0, 10.0)], "x+": [(126.0, 142.0, 10.0)]})
    # custard creams for cladding, inside and out
    for sx in (-1, 1):
        for k, x in enumerate((15.0, 29.0, 43.0)):
            for z, f in ((z0, "z-"), (z0 + 4.0, "z+")):
                panel(b, sx * x, 5.4, z, 12.6, 9.6, f, BISCUIT if k % 2 else "#eebc6a", decal="antfarm_custard", d=0.16)
        for z in (149.4, 163.0, 176.6):
            panel(b, sx * (hx - 4.0), 5.4, z, 12.6, 9.6, "x-" if sx > 0 else "x+", "#eebc6a",
                  decal="antfarm_custard", d=0.16)
    for sx in (-1, 1):
        h = Half(b, sx)
        # stacks of biscuits hold the roof up
        for x, z in ((28.0, 138.0), (28.0, 170.0)):
            for k in range(7):
                b.cyl([h.x(x), 1.0 + 2.0 * k, z], [7.4 if k % 2 else 8.2, 2.0, 7.4 if k % 2 else 8.2],
                      CHOC if k % 2 else BISCUIT)
        # the dealing desks: sugar-cube counters, a crumb on each to argue over
        for x, z, along in ((17.0, 146.0, "x"), (17.0, 162.0, "x"), (40.0, 156.0, "z")):
            w, d = (12.0, 3.0) if along == "x" else (3.0, 14.0)
            h.box(x, 1.5, z, w, 3.0, d, SUGAR, studs=True, decal="antfarm_cubes")["dw"] = 1
            h.box(x + 1.4, 3.6, z, 1.7, 1.2, 1.7, BISCUIT_DARK)
            h.box(x - 2.4, 3.4, z + 0.3, 1.3, 0.8, 1.3, BISCUIT)
        # stairs up the outside: a slipped stack of ginger biscuits
        stairs(h, "z", 184.0, 152.0, hx, hx + 10.0, 0.0, UP, "#d89a4a", 0.0, edge=CUSTARD, wall=CHOC, sides=(1,))
        # along the roof's edges: iced gems, a wall of wafers, gaps to drop through
        for x in (14.0, 27.0, 40.0):
            h.box(x, UP + 1.1, z0 + 2.0, 6.0, 2.2, 3.6, BISCUIT, studs=True)
            b.add("teardrop", [h.x(x), UP + 3.7, z0 + 2.0], [3.6, 3.0, 3.6],
                  SPRINKLES[int(x) % 6], collide=False)
        hbox(h, hx - 1.2, hx, UP, UP + 2.2, 124.0, 150.0, WAFER, decal="antfarm_wafer")["dw"] = 1
        hbox(h, 20.0, 32.0, UP, UP + 3.0, 150.0, 153.0, WAFER, decal="antfarm_wafer")["dw"] = 1
        hbox(h, 34.0, 37.0, UP, UP + 3.0, 160.0, 172.0, "#ffc0cc", decal="antfarm_wafer")["dw"] = 1
        tube(b, h.x(20.0), 154.0, 14.0, 44.0, "z", WARM)
        # sprinkles spilt on the icing
        rng = random.Random(0x5C)
        for k in range(16):
            sx_, sz_ = rng.uniform(4.0, 48.0), rng.uniform(126.0, 184.0)
            h.box(sx_, UP + 0.16, sz_, 2.0, 0.32, 0.5, rng.choice(SPRINKLES), collide=False,
                  r=[0.0, rng.uniform(0.0, 3.1), 0.0])
        panel(b, h.x(17.0), 9.8, z1, 20.0, 6.0, "z-", "#1c2a4a", decal="antfarm_market" + ("1" if sx < 0 else "2"),
              d=0.16)
    # the roof: chocolate on the biscuit, its edge bitten into scallops
    box(b, -hx - 1.0, hx + 1.0, 14.0, UP - 0.7, z0 - 1.0, z1, BISCUIT)
    box(b, -hx, hx, UP - 0.7, UP, z0, z1, CHOC, studs=True)
    # the scales in the middle: a crumb against a sugar cube, dead level
    b.box([0.0, 0.9, 154.0], [9.0, 1.8, 9.0], GOLD, studs=True)
    b.box([0.0, 5.0, 154.0], [1.6, 6.6, 1.6], GOLD, material="metal")
    # the name over the door, iced (the door faces south, so it reads from
    # east to west)
    board(b, 10.6, 12.2, z0, 13.0, 2.9, "z-", "CRUMB", CREAM, "#b0522a")
    board(b, -7.0, 12.2, z0, 20.6, 2.9, "z-", "EXCHANGE", CREAM, "#b0522a")
    # a cherry on top
    b.box([0.0, UP + 0.8, 168.0], [12.0, 1.6, 12.0], CREAM, studs=True)
    b.box([0.0, UP + 2.2, 168.0], [8.0, 1.2, 8.0], WHITE)
    b.sphere([0.0, UP + 6.0, 168.0], [7.4, 7.0, 7.4], "#e0142a")
    rod(b, [0.0, UP + 9.0, 168.0], [2.6, UP + 14.0, 168.0], 0.5, "#4a8a2a")


def _sill(b, g: Gel) -> None:
    """A path along the top of the sill, and what has been left there."""
    for z0, z1 in ((188.0, 212.0),):
        box(b, 0.0 - 116.0, 116.0, MID, UP, z0, z1, FLOORS[""], studs=True)
        for h in halves(b):
            hbox(h, 208.0, 264.0, MID, UP, z0, z1, FLOORS[""], studs=True)
    for h in halves(b):
        for x, z, s in ((70.0, 206.0, 4.0), (74.4, 207.6, 3.0), (70.6, 206.4, 3.0)):
            top = UP if z != 206.4 else UP + 4.0
            sugar_cube(h, x, z, top, s)
        jelly_bean(h, 40.0, 206.0, UP, "#ff5a8a", "x")
        jelly_bean(h, 108.0, 192.0, UP, "#7ae04a", "z")
        jelly_bean(h, 222.0, 206.0, UP, "#ffd23a", "x")
        for x in (12.0, 24.0):
            hbox(h, x - 2.0, x + 2.0, UP, UP + 1.6, 209.0, 211.6, STICK, studs=True)
        # opera glasses on a stand, for looking at the child
        h.box(18.0, UP + 2.2, 211.0, 0.7, 4.4, 0.7, STICK_DARK)
        for dx in (-0.8, 0.8):
            h.cyl(18.0 + dx, UP + 5.0, 211.2, 1.3, 2.4, 1.3, GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)


def _arch(h: Half) -> None:
    """The gel arch from the granary's ledge over to the sill."""
    hbox(h, 88.0, 100.0, MID, UP, 96.0, 188.0, FLOORS[""], studs=True)
    for z in (112.0, 128.0, 144.0, 160.0, 176.0):
        for x in (88.6, 99.4):
            h.box(x, UP + 1.3, z, 0.8, 2.6, 0.8, STICK)
            h.box(x, UP + 2.9, z, 1.1, 0.6, 1.1, h.neon, material="neon")
    for x in (88.6, 99.4):
        hbox(h, x - 0.16, x + 0.16, UP + 1.7, UP + 2.1, 112.0, 176.0, "#ff5a5a" if x < 90 else "#ffffff")


# ================================================================ outposts
def _matchbox(h: Half) -> None:
    """A matchbox with both ends open: a team's fall-back in the north
    canyon, matches stacked up for cover, a stair to its roof."""
    b, (cx, cz) = h.b, MATCHBOX
    x0, x1, z0, z1 = cx - 20.0, cx + 20.0, cz - 13.0, cz + 13.0
    for z in (z0, z1 - 1.6):
        hbox(h, x0, x1, 0.0, 12.6, z, z + 1.6, "#2a62c0")
    hbox(h, x0, x1, 12.6, 14.2, z0, z1, "#2a62c0", studs=True)
    hbox(h, x0 + 0.1, x1 - 0.1, 0.0, PLATE, z0 + 1.6, z1 - 1.6, "#e8d8b8", studs=True)
    # the striking strips and the picture on top
    for z, f in ((z0, "z-"), (z1, "z+")):
        panel(b, h.x(cx), 6.2, z, 36.0, 7.0, f, "#7a4a3a", decal="antfarm_strike", d=0.16)
    lying(b, h.x(cx), 14.2, cz + 3.0, 26.0, 18.0, 0.0, "#ffe08a", "antfarm_matchbox")
    hbox(h, x0 + 2.0, x1 - 6.0, 14.2, 16.2, z0, z0 + 1.0, "#e8d8b8")
    # matches inside, stacked like logs
    for k, (x, z, y) in enumerate(((144.0, 142.4, 0.3), (144.0, 145.2, 0.3), (144.0, 143.8, 2.7),
                                   (160.0, 157.6, 0.3), (160.0, 154.8, 0.3), (160.0, 156.2, 2.7))):
        h.box(x, y + 1.2, z, 13.0, 2.4, 2.4, STICK)
        h.box(x + (6.8 if k < 3 else -6.8), y + 1.2, z, 2.6, 2.9, 2.9, "#d8342a" if k % 2 else "#ff6a3a")
    for x, z in ((138.0, 154.0), (149.0, 154.0), (155.0, 146.0), (166.0, 146.0)):
        b.outpost(h.team, h.x(x), PLATE, z, h.yaw_in, size=5.6)
    tube(b, h.x(cx), cz, 12.6, 28.0, "x", h.neon)
    # the stair: a book of matches opened flat against the side
    stairs(h, "x", 134.0, 160.0, z1 + 0.2, z1 + 7.0, 0.0, 14.2, "#d84a3a", 0.0, edge=WHITE)
    hbox(h, 160.0, 166.0, 0.0, 14.2, z1 + 0.2, z1 + 7.0, "#d84a3a", studs=True)
    # two leaning on the front, one rolled away
    rod(b, [h.x(131.0), 0.4, z0 - 6.0], [h.x(141.0), 17.4, z0 - 1.2], 2.0, STICK)
    h.box(141.4, 18.2, z0 - 1.0, 2.8, 2.8, 2.8, "#d8342a", collide=False, r=[0.24, 0.0, -0.5])
    h.box(170.0, 1.0, z0 - 7.0, 20.0, 2.0, 2.0, STICK)
    h.box(181.0, 1.15, z0 - 7.0, 2.6, 2.3, 2.6, "#ff6a3a")
    board(b, h.x(x1), 13.4, cz, 14.0, 1.5, h.outward, "%s OUTPOST" % h.team.upper(), h.colour, "#ffffff")
    board(b, h.x(x0), 13.4, cz, 14.0, 1.5, h.inward, "NO SMOKING", "#ffffff", "#c4281c")


def _domino(h: Half, x, z, y, facing, dots, w=6.0, hgt=12.0, t=1.8) -> None:
    """A domino stood on end: ``facing`` the way its spots look."""
    along_z = facing[0] == "x"
    sx, sz = (t, w) if along_z else (w, t)
    h.box(x, y + hgt / 2.0, z, sx, hgt, sz, "#20202c")
    for f in ((facing, h.inward if facing == "x-" else h.outward) if along_z else ("z-", "z+")):
        pass
    for s in (-1, 1):
        if along_z:
            panel(h.b, h.x(x + s * t / 2.0), y + hgt / 2.0, z, w - 0.5, hgt - 0.6,
                  h.outward if s > 0 else h.inward, "#20202c", decal=dots, d=0.1)
        else:
            panel(h.b, h.x(x), y + hgt / 2.0, z + s * t / 2.0, w - 0.5, hgt - 0.6, "z+" if s > 0 else "z-",
                  "#20202c", decal=dots, d=0.1)


def _dominoes(h: Half) -> None:
    """A fort of dominoes, and the run of them somebody never finished."""
    b, (cx, cz) = h.b, DOMINOES
    x0, x1, z0, z1 = cx - 18.0, cx + 18.0, cz - 16.0, cz + 16.0
    black = "#262634"
    spots = ("antfarm_pips1", "antfarm_pips2", "antfarm_pips3")
    room_walls(b, h.r(x0, x1, z0, z1), 2.6, 0.0, 12.4, black,
               doors={"x-": [(cz - 7.0, cz + 7.0, 10.0)], "x+": [(cz - 7.0, cz + 7.0, 10.0)],
                      "z+": [(h.x(cx) - 6.0, h.x(cx) + 6.0, 10.0)]})
    hbox(h, x0 + 2.6, x1 - 2.6, 0.0, PLATE, z0 + 2.6, z1 - 2.6, "#e8e4f4", studs=True)
    for k, x in enumerate((x0 + 9.0, x1 - 9.0)):
        hbox(h, x - 9.0, x + 9.0, 12.4, 15.0, z0, z1, black)
        lying(b, h.x(x), 15.0, cz, 17.0, 31.0, 0.0, black, spots[k])
        panel(b, h.x(x), 6.2, z0, 8.0, 11.6, "z-", black, decal=spots[2 - k], d=0.14)
    for x in (x0 + 6.0, x1 - 6.0):
        panel(b, h.x(x), 6.2, z1, 8.0, 11.6, "z+", black, decal=spots[2], d=0.14)
    for z in (cz - 11.5, cz + 11.5):
        for x, f in ((x0, h.inward), (x1, h.outward)):
            panel(b, h.x(x), 6.2, z, 7.4, 11.6, f, black, decal=spots[0 if z < cz else 1], d=0.14)
    for x, z in ((142.0, -157.0), (152.0, -157.0), (162.0, -157.0), (142.0, -143.0)):
        b.outpost(h.team, h.x(x), PLATE, z, h.yaw_in, size=5.6)
    h.box(157.0, 1.9, -150.0, 4.0, 3.2, 9.0, STICK, studs=True)
    tube(b, h.x(cx), cz, 12.4, 26.0, "x", h.neon)
    # steps up on to it, and a die on top
    stairs(h, "x", 122.0 + 60.0 + 14.0, x1, cz - 16.0, cz - 9.0, 0.0, 15.0, "#f4f0ff", 0.0, edge=h.neon)
    die(h, 146.0, -160.0, 15.0, 5.0)
    # the run
    for k in range(6):
        _domino(h, 188.0 + 5.6 * k, -141.0 + 3.0 * math.sin(k * 1.1), 0.0, "x-", spots[k % 3],
                hgt=10.0, w=5.4)


def die(h: Half, x, z, y, s=6.0, colour=WHITE) -> None:
    part = h.box(x, y + s / 2.0, z, s, s, s, colour, decal="antfarm_die")
    part["dw"] = 1


# ============================================================ sugar pyramid
def _pyramid(h: Half) -> None:
    """Sugar cubes, dressed and laid by the ants, two high a course: up any
    side of it to the garden's back door, and through the middle of it to
    whoever is buried there."""
    b, (cx, cz) = h.b, PYRAMID
    tunnel, tomb = h.r(cx - 40.0, cx + 40.0, cz - 5.0, cz + 5.0), h.r(cx - 11.0, cx + 11.0, cz - 11.0, cz + 11.0)
    for k in range(8):
        half = 36.0 - 4.0 * k
        holes = [tunnel] if k < 5 else []
        if k < 6:
            holes = holes + [tomb]
        for x0, x1, z0, z1 in carve(h.r(cx - half, cx + half, cz - half, cz + half), holes):
            part = box(b, x0, x1, 2.0 * k, 2.0 * k + 2.0, z0, z1, SUGAR if k % 2 else SUGAR_SHADE, studs=True,
                       decal="antfarm_cubes")
            part["dw"] = 1
    # inside: a floor, painted walls, a sweet long sleep
    hbox(h, cx - 36.0, cx + 36.0, 0.0, 0.2, cz - 5.0, cz + 5.0, "#e8c888", studs=True)
    for s in (-1, 1):
        hbox(h, cx - 11.0, cx + 11.0, 0.0, 0.2, cz + s * 5.0, cz + s * 11.0, "#e8c888", studs=True)
        panel(b, h.x(cx), 5.6, cz + s * 11.0, 20.0, 8.0, "z-" if s > 0 else "z+", "#f4d890",
              decal="antfarm_glyphs", d=0.16)
        for x in (cx - 21.0, cx - 14.0, cx + 14.0, cx + 21.0):
            hbox(h, x - 0.6, x + 0.6, 6.4, 7.6, cz + s * 5.0, cz + s * 4.7, WARM, material="neon")
        for x in (cx - 9.6, cx + 9.6):
            h.box(x, 5.0, cz + s * 9.6, 2.4, 9.6, 2.4, "#e8b84a", decal="antfarm_gold")["dw"] = 1
            h.box(x, 10.4, cz + s * 9.6, 1.4, 1.2, 1.4, WARM, material="neon", collide=False)
        # the sarcophagi: one a side, so nobody trips over them
        h.box(cx, 1.3, cz + s * 8.4, 10.0, 2.2, 4.0, GOLD, studs=True)
        h.box(cx - 0.3, 2.9, cz + s * 8.4, 8.6, 1.0, 3.2, "#3a7ac8")
        h.box(cx - 4.4, 3.6, cz + s * 8.4, 2.6, 1.6, 2.8, GOLD)
        h.box(cx + 1.6, 3.5, cz + s * 8.4, 4.0, 0.4, 2.2, GOLD, collide=False)
    tube(b, h.x(cx), cz, 12.0, 12.0, "x", WARM)
    board(b, h.x(cx - 16.0), 11.0, cz, 9.0, 1.8, h.inward, "TOMB OF NIB-ET II", "#e8b84a", "#4a2a10")
    # the causeway from the garden's back door to the top
    hbox(h, 82.0, 94.0, MID - 1.2, UP, -145.0, -108.0, SUGAR, studs=True, decal="antfarm_cubes")
    for z in (-116.0, -128.0):
        lo = b.surface(h.x(88.0), z, MID - 2.0)
        for x in (84.0, 92.0):
            hbox(h, x - 1.5, x + 1.5, lo, MID - 1.2, z - 1.5, z + 1.5, SUGAR_SHADE)
    # on the top: the last cube, not down yet
    hbox(h, cx - 3.0, cx + 3.0, 16.0, 19.0, -159.0, -154.0, SUGAR, studs=True)
    # stone boats of sugar about its foot
    for x, z, s in ((128.0, -124.0, 4.0), (131.0, -128.0, 3.0), (49.0, -122.0, 4.0), (50.0, -183.0, 3.4),
                    (127.0, -182.0, 4.0)):
        sugar_cube(h, x, z, max(0.0, ground_height(x, z)), s)


# =================================================================== the pool
def _pool(b) -> None:
    """The watering place: a drop the size of a wardrobe hangs from the
    dropper's lip, lets go, and everybody on the beach gets wet."""
    px, pz = POOL
    # the dropper: a glass tube and its rubber bulb, clipped to the frame
    b.cyl([px, 62.0, pz], [7.0, 40.0, 7.0], "#e8fbff", material="glass", alpha=0.35, collide=False)
    b.cyl([px, 58.0, pz], [5.0, 26.0, 5.0], "#6ae4ff", material="glass", alpha=0.6, collide=False)
    b.cone([px, 39.0, pz], [7.0, 7.0, 7.0], "#d8f6ff", r=[math.pi, 0.0, 0.0], material="glass", alpha=0.5,
           collide=False)
    b.cyl([px, 83.0, pz], [9.6, 4.0, 9.6], "#f0f4f8", collide=False)
    b.add("egg", [px, 92.4, pz], [13.0, 18.0, 13.0], "#ff5a5a", collide=False)
    box(b, px - 2.4, px + 2.4, 65.0, 67.4, -222.0, pz - 3.0, FRAME_LIGHT, collide=False)
    box(b, px - 5.0, px + 5.0, 58.0, 65.0, -216.9, -215.6, FRAME_LIGHT, collide=False)
    b.box([px, 66.2, pz], [9.4, 3.0, 9.4], FRAME_LIGHT, collide=False)
    # bottle tops afloat in it, to cross by
    for h in halves(b):
        for x, z, c in ((13.0, -140.0, "#ff5a5a"), (22.0, -158.0, "#ffd23a"), (12.0, -174.0, "#3ac8ff")):
            round_slab(b, h.x(x), z, 5.0, 0.6, 2.0, c)
            lying(b, h.x(x), 2.0, z, 7.4, 7.4, 0.0, c, "antfarm_cap", ink=True)
            b.add("cog", [h.x(x), 1.2, z], [10.6, 10.6, 1.0], shade(c, 0.85), r=[-math.pi / 2.0, 0.0, 0.0],
                  collide=False)
        # the beach: cocktail umbrellas, towels, a lounger
        for x, z, c, c2 in ((34.0, -134.0, "#ff5a8a", "#ffe08a"), (39.0, -166.0, "#3ac8ff", "#ff9a5a")):
            y = max(0.0, ground_height(x, z))
            h.box(x, y + 5.0, z, 0.6, 10.0, 0.6, STICK)
            b.cone([h.x(x), y + 10.6, z], [13.0, 3.2, 13.0], c, collide=False, decal="antfarm_paper")["dw"] = 1
            hbox(h, x - 1.6, x + 1.6, y, y + 0.1, z + 2.0, z + 8.0, c2, collide=False, decal="antfarm_towel")["dw"] = 1
        h.box(38.0, max(0.0, ground_height(38.0, -146.0)) + 0.9, -146.0, 3.0, 1.0, 6.0, "#ffffff")
    # the lifeguard's chair, on the north shore
    y = 2.0
    for sx in (-1, 1):
        for z in (-120.4, -116.6):
            b.box([sx * 2.0, y + 3.6, z], [0.7, 7.2, 0.7], "#ffffff")
    b.box([0.0, y + 7.4, -118.5], [5.4, 0.6, 5.0], "#ff5a4a")
    b.box([0.0, y + 9.4, -116.4], [5.4, 3.4, 0.6], "#ff5a4a")
    board(b, 0.0, 8.7, -121.0, 5.0, 1.8, "z-", "NO BOMBING", "#ff5a4a", "#ffffff", d=0.2)


# ==================================================================== the dig
def _dig_site(h: Half) -> None:
    """The ants' new works in the outer corner: a pit in terraces, a wind-up
    digger at the bottom of it, a hoist, and a tunnel that nobody is to
    mention to the child."""
    b = h.b
    x0, x1, z0, z1 = DIG_PIT
    tones = ("#7ae0d0", "#54ccc4", "#30b4b8")
    for k in range(3):
        d = 4.0 * k
        outer, inner = h.r(x0 + d, x1 - d, z0 + d, z1 - d), h.r(x0 + d + 4.0, x1 - d - 4.0, z0 + d + 4.0, z1 - d - 4.0)
        for piece in carve(outer, [inner] if k < 2 else []):
            slab(b, piece, -2.0 - 2.0 * k, 8.0 - 2.0 * k, tones[k], studs=True)
    # the digger: tracks, a turntable, the cab (its arm is a rig)
    dx, dz = 272.0, 152.0
    for z in (dz - 4.0, dz + 4.0):
        h.box(dx, -4.7, z, 13.0, 2.6, 2.8, "#3a3a44", decal="antfarm_track")["dw"] = 1
    h.box(dx, -3.0, dz, 9.0, 1.0, 9.0, "#4a4a54")
    h.box(dx + 1.4, -0.6, dz, 10.0, 3.8, 7.4, "#ffc21e", studs=True)
    h.box(dx - 1.0, 3.2, dz + 1.6, 4.6, 4.0, 4.0, "#ffd85a")
    h.box(dx - 3.34, 3.4, dz + 1.6, 0.1, 2.6, 3.2, "#8ae8ff", collide=False)
    panel(b, h.x(dx + 1.4), -0.6, dz - 3.7, 8.0, 3.0, "z-", "#ffc21e", decal=text("DIGGY", 8.0, 3.0, "#ffc21e", "#3a2a1a"), d=0.1)
    # spoil: heaps of what has come out
    for x, z, w, hg in ((254.0, 178.0, 10.0, 3.0), (262.0, 180.0, 8.0, 2.3), (252.0, 120.0, 8.0, 2.4)):
        y = max(0.0, ground_height(x, z))
        h.box(x, y + hg / 2.0, z, w, hg, w * 0.8, "#6adccc", studs=True)
        h.box(x + 0.6, y + hg + 0.9, z - 0.4, w * 0.56, 1.8, w * 0.46, "#8ae8d8", studs=True)
    # the way out nobody is to know about: a hole in the plastic, a poster
    # to hang over it
    hbox(h, 299.86, 300.0, 0.0, 9.4, 146.0, 156.0, "#0c1a20", collide=False)
    hbox(h, 298.6, 300.0, 9.4, 10.4, 145.0, 157.0, FRAME_LIGHT, collide=False)
    panel(b, h.x(300.0), 6.4, 161.4, 7.0, 9.0, h.inward, SIGN, decal="antfarm_poster", d=0.14)
    board(b, h.x(300.0), 14.4, 151.0, 16.0, 3.0, h.inward, "DEFINITELY NOT A TUNNEL", SIGN, "#c4281c")
    # props: matchstick pit-props and a gantry
    for z in (134.0, 166.0):
        h.box(257.6, 5.0, z, 1.4, 10.0, 1.4, STICK)
        h.box(290.4, 5.0, z, 1.4, 10.0, 1.4, STICK)
        hbox(h, 256.0, 292.0, 10.0, 11.4, z - 0.7, z + 0.7, STICK_DARK)
    board(b, h.x(274.0), 11.0, 133.3, 14.0, 2.6, "z-", "ANTS AT WORK", "#ffc21e", "#2a2020")
    for x, z in ((250.0, 134.0), (250.0, 162.0), (268.0, 176.0)):
        h.cone(x, max(0.0, ground_height(x, z)) + 1.5, z, 2.2, 3.0, 2.2, "#ff7a2a")


# =============================================================== the monument
def _monument(h: Half) -> None:
    """The ants are putting up a statue of the child, torch held high, in
    sugar.  They have not got the hat right yet.  Scaffolding round it, up
    to the nest's back gallery."""
    b, (cx, cz) = h.b, MONUMENT
    hbox(h, cx - 12.0, cx + 12.0, 0.0, 2.0, cz - 12.0, cz + 12.0, "#f0e8d8", studs=True)
    hbox(h, cx - 10.0, cx + 10.0, 2.0, 4.0, cz - 10.0, cz + 10.0, WHITE, studs=True)
    # the child: pyjama trousers, top, arms, a head with a corner still to do
    def block(dx0, dx1, y0, y1, dz0, dz1, c=SUGAR):
        hbox(h, cx + dx0, cx + dx1, y0, y1, cz + dz0, cz + dz1, c, decal="antfarm_cubes")["dw"] = 1
    for s in (-1, 1):
        block(s * 0.4, s * 4.6, 4.0, 14.0, -2.4, 2.4, SUGAR_SHADE)
        block(s * 0.3, s * 5.0, 4.0, 5.6, -2.0, 4.4, SUGAR)
    block(-5.4, 5.4, 14.0, 26.0, -3.0, 3.0)
    block(-4.4, 4.4, 26.0, 27.2, -2.2, 2.2, SUGAR_SHADE)
    block(-5.0, 5.0, 27.2, 33.0, -4.6, 4.6)
    block(-5.0, 1.0, 33.0, 36.4, -4.6, 4.6)
    block(-6.2, 0.6, 36.4, 38.0, -5.6, 5.6, "#ff8ab0")
    block(-4.0, 0.0, 38.0, 40.0, -3.6, 3.6, "#ff8ab0")
    block(5.4, 9.2, 21.6, 25.6, -1.9, 1.9)                 # one arm up...
    block(6.0, 9.4, 25.6, 40.0, -1.7, 1.7)
    block(-8.6, -5.4, 15.0, 25.6, -1.7, 1.7)               # ...one down, a lens in it
    round_ = h.cyl(cx + 7.7, 42.6, cz, 4.4, 5.2, 4.4, "#ffd23a", collide=False)
    del round_
    h.cone(cx + 7.7, 47.4, cz, 5.0, 4.8, 5.0, WARM, material="neon", collide=False)
    b.add("ring", [h.x(cx - 7.0), 13.0, cz + 2.4], [6.0, 1.0, 6.0], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    panel(b, h.x(cx), 3.0, cz + 10.0, 16.0, 1.7, "z+", GOLD,
          decal=text("TO THE BIG ONE, WHO BRINGS THE CRUMBS", 16.0, 1.7, GOLD, "#4a2a10"), d=0.12)
    # scaffold: matchstick posts, two decks round it with the way up
    # between them on the inner side
    ox0, ox1, oz0, oz1 = cx - 18.0, cx + 18.0, cz - 18.0, cz + 18.0
    ix0, ix1, iz0, iz1 = cx - 11.0, cx + 11.0, cz - 11.0, cz + 11.0
    ring = h.r(ox0, ox1, oz0, oz1)
    hole = h.r(ix0, ix1, iz0, iz1)
    up2 = h.r(ox0, ix0, cz - 11.0, cz + 11.0)
    for piece in carve(ring, [hole]):
        slab(b, piece, 8.3, 0.9, STICK, studs=True, decal="planks")
    for piece in carve(ring, [hole, up2]):
        slab(b, piece, UP, 0.9, STICK, studs=True, decal="planks")
    for x in (ox0 + 0.6, ix0 - 0.6, ix1 + 0.6, ox1 - 0.6):
        for z in (oz0 + 0.6, oz1 - 0.6):
            lo = max(0.0, ground_height(x, z))
            h.box(x, (lo + 7.4) / 2.0, z, 1.2, 7.4 - lo, 1.2, STICK_DARK)
            h.box(x, (8.3 + UP - 0.9) / 2.0, z, 1.2, UP - 0.9 - 8.3, 1.2, STICK_DARK)
            h.box(x, UP + 1.6, z, 1.2, 3.2, 1.2, STICK_DARK)
            h.box(x, UP + 3.8, z, 1.7, 1.4, 1.7, "#d8342a")
    stairs(h, "x", cx - 12.0, cx + 6.0, oz0 - 7.0, oz0, 0.0, 8.3, STICK, 0.0, edge="#ffffff")
    hbox(h, cx + 6.0, cx + 13.0, 7.4, 8.3, oz0 - 7.0, oz0, STICK, studs=True)
    for x in (cx + 7.0, cx + 12.0):
        h.box(x, 3.7, oz0 - 6.4, 1.2, 7.4, 1.2, STICK_DARK)
    stairs(h, "z", cz - 11.0, cz + 11.0, ox0, ix0, 8.3, UP, STICK, 8.3, edge="#ffffff")
    for z0, z1, x0, x1 in ((oz0, oz0 + 0.5, ox0 + 1.4, ix0 - 1.4), (oz0, oz0 + 0.5, ix1 + 1.4, ox1 - 1.4)):
        hbox(h, x0, x1, UP + 1.8, UP + 2.3, z0, z1, STICK_DARK)
    # the gangway from the nest's back gallery
    hbox(h, 238.0, 250.0, UP, UP + 0.8, -138.0, -98.0, STICK, studs=True, decal="planks")
    for x in (238.4, 249.6):
        for z in (-108.0, -118.0, -128.0):
            h.box(x, UP + 2.0, z, 0.7, 2.6, 0.7, STICK_DARK)
        hbox(h, x - 0.12, x + 0.12, UP + 2.7, UP + 3.0, -128.0, -108.0, "#ff5a5a")
    # cubes waiting to go up
    for x, z, s, y in ((214.0, -140.0, 4.0, 0.0), (213.6, -144.4, 4.0, 0.0), (214.0, -142.0, 3.6, 4.0),
                       (262.0, -176.0, 4.0, 0.0), (258.0, -178.0, 3.4, 0.0)):
        sugar_cube(h, x, z, y + max(0.0, ground_height(x, z)), s)


# ==================================================================== the rift
def _rift(h: Half, g: Gel) -> None:
    """The cleft between the Queen's block and the nest: the road, the leaf
    over it, the lolly stick and the ruler over that."""
    b = h.b
    # the road: grains laid flat, kerbs of toothpick
    hbox(h, 124.0, 180.0, 0.0, 0.12, -7.0, 7.0, "#ffe9c4", collide=False)
    for s in (-1, 1):
        hbox(h, 126.0, 178.0, 0.0, 0.7, s * 7.6, s * 8.6, STICK)
        for x in (132.0, 144.0, 160.0, 172.0):
            h.box(x, 1.9, s * 10.6, 1.0, 3.8, 1.0, STICK_DARK)
            h.box(x, 4.4, s * 10.6, 2.0, 1.8, 2.0, h.neon, material="neon")
    _leaf(h)
    # a lolly stick from lid to lid, and the joke on it
    hbox(h, 112.0, 192.0, LID, LID + 1.2, 50.0, 62.0, STICK)
    for x in (112.0, 192.0):
        round_slab(b, h.x(x), 56.0, 6.0, LID, LID + 1.18, STICK)
    lying(b, h.x(152.0), LID + 1.2, 56.0, 60.0, 9.0, 0.0, STICK,
          text("WHY DID THE ANT CROSS THE STICK?", 60.0, 9.0, STICK, "#b0522a"))
    # the ruler
    hbox(h, 102.0, 200.0, LID, LID + 1.1, -63.0, -49.0, "#ffd23a")
    for k in range(7):
        lying(b, h.x(109.0 + 14.0 * k), LID + 1.1, -56.0, 14.0, 14.0, 0.0, "#ffd23a", "antfarm_ruler")
    # the stairwell to the drain hall and the plughole
    x0, x1, z0, z1 = RIFT_DOWN
    stairs(h, "x", x0, x1, z0, z1, 0.0, D_FLOOR + PLATE, "#58b8dc", D_FLOOR, edge="#b8f0ff")
    for z in (z0 - 1.0, z1):
        hbox(h, x0 + 2.0, x1 + 1.0, 0.0, 2.6, z, z + 1.0, "#8adcf4")
    hbox(h, x1, x1 + 1.0, 0.0, 2.6, z0, z1, "#8adcf4")
    board(b, h.x(x1 + 1.0), 1.5, (z0 + z1) / 2.0, 11.0, 2.2, h.outward, "DRAIN - MIND THE GRAIN", "#1a6a98", "#ffffff", d=0.15)
    px0, px1, pz0, pz1 = PLUGHOLE
    for a, c, e, f in ((px0 - 2.0, px1 + 2.0, pz0 - 2.0, pz0), (px0 - 2.0, px1 + 2.0, pz1, pz1 + 2.0),
                       (px0 - 2.0, px0, pz0, pz1), (px1, px1 + 2.0, pz0, pz1)):
        hbox(h, a, c, 0.0, 0.8, e, f, "#d8e0e8", material="metal", studs=True)
    for s in (-1, 1):
        hbox(h, px0, px1, 0.0, 0.8, 32.0 + s * 3.0 - 0.6, 32.0 + s * 3.0 + 0.6, "#b8c4d0", material="metal")
    board(b, h.x(px0 - 2.0), 0.4, 32.0, 8.0, 0.7, h.inward, "MIND THE GAP", "#d8e0e8", "#1a3a5a", d=0.1)
    _sand_table(h)
    # the penny: the speakers' corner of the ant world
    round_slab(b, h.x(152.0), -80.0, 15.0, 0.0, 2.0, "#d8843a", material="metal")
    round_slab(b, h.x(152.0), -80.0, 13.0, 2.0, 2.3, "#e89a4a", material="metal", collide=False)
    lying(b, h.x(152.0), 2.3, -80.0, 24.0, 24.0, 0.0, "#e89a4a", "antfarm_penny", ink=True)
    jelly_bean(h, 134.0, -66.0, 0.0, "#b46aff", "z")
    # a crayon rolled across the rift's south mouth, a button at the north
    log(h, 156.0, 0.0, -100.0, 36.0, 5.4, "x", "#3a62e8", decal="antfarm_crayon")
    h.cone(136.0, 2.7, -100.0, 5.0, 5.0, 5.0, "#3a62e8", r=[0.0, 0.0, math.pi / 2.0 * -h.sx], collide=False)
    for x, z in ((138.0, 98.0), (166.0, 92.0)):
        round_slab(b, h.x(x), z, 7.0, 0.0, 1.8, "#ff6a9a" if x < 150 else "#5ac8ff")
        for dx in (-1.6, 1.6):
            for dz in (-1.6, 1.6):
                b.cyl([h.x(x) + dx, 1.84, z + dz], [1.4, 0.1, 1.4], "#5a2a4a", collide=False)


def _leaf(h: Half) -> None:
    """The leaf-cutters' bridge: a whole leaf laid over the rift, arched, its
    edges nibbled, a midrib down it like a kerb."""
    b = h.b
    n = 12
    x0, x1 = 118.0, 194.0
    rng = random.Random(0x1EAF)
    run = (x1 - x0) / n
    for i in range(n):
        u = (i + 0.5) / n
        w = 15.0 * math.sin(math.pi * min(0.94, max(0.09, u))) ** 0.55
        y = UP + 0.05 + 0.8 * round(3.2 * math.sin(math.pi * u))
        lo, hi = -w + rng.choice((0.0, 0.0, 2.2, 3.4)), w - rng.choice((0.0, 0.0, 2.2, 3.4))
        a = x0 + run * i
        hbox(h, a, a + run, y, y + 1.0, lo, hi, LEAF if i % 2 else LEAF_DARK, studs=True)
        hbox(h, a, a + run, y + 1.0, y + 1.14, -0.7, 0.7, LEAF_VEIN, collide=False)
        # the edge curls up here and there: something to crouch behind
        if i in (2, 4, 7, 9):
            for e, s in ((lo, 1), (hi, -1)):
                hbox(h, a + 0.6, a + run - 0.6, y + 1.0, y + 3.2, e, e + s * 0.8, LEAF)
        for s, e in ((-1, lo), (1, hi)):
            rod(b, [h.x(a + 0.6), y + 1.06, s * 0.8], [h.x(a + run - 0.4), y + 1.06, e * 0.86], 0.34, LEAF_VEIN)
    # two matches hold the middle of it up
    for s in (-1, 1):
        h.box(156.0, 8.2, s * 11.4, 1.6, 16.4, 1.6, STICK)
        h.box(156.0, 17.4, s * 11.4, 2.4, 2.2, 2.4, "#d8342a")


def _sand_table(h: Half) -> None:
    """The ants' own map of the farm on a tray of sand: their generals follow
    the war on it, and the counters on it are you."""
    b, y = h.b, 2.2
    x0, x1, z0, z1 = 137.0, 167.0, 57.0, 80.0
    hbox(h, x0, x1, 0.0, y, z0, z1, SAND, studs=False)
    for a, c, e, f in ((x0 - 1.0, x1 + 1.0, z0 - 1.0, z0), (x0 - 1.0, x1 + 1.0, z1, z1 + 1.0),
                       (x0 - 1.0, x0, z0, z1), (x1, x1 + 1.0, z0, z1)):
        hbox(h, a, c, 0.0, y + 0.8, e, f, WOOD)
    # the farm at a twentieth: three little blocks with their holes
    k, cx, cz = 1.0 / 21.0, (x0 + x1) / 2.0, (z0 + z1) / 2.0
    for mx, rx, rz, c in ((0.0, 120.0, 104.0, "#22b8c4"), (-244.0, 58.0, 98.0, "#e0483a"), (244.0, 58.0, 98.0, "#2a80e0")):
        b.box([h.x(cx) + mx * k, y + 0.35, cz], [2 * rx * k, 0.7, 2 * rz * k], c, material="neon")
        b.box([h.x(cx) + mx * k, y + 0.76, cz], [2 * rx * k - 0.4, 0.12, 2 * rz * k - 0.4], GRASS, collide=False)
    b.box([h.x(cx), y + 0.86, cz], [1.9, 0.1, 2.3], "#8c60e2", collide=False)
    board(b, h.x(cx), 1.2, z0 - 1.0, 12.0, 1.6, "z-", "WAR ROOM", "#fff6dc", "#3a2a4a", d=0.12)
    board(b, h.x(cx), 1.2, z1 + 1.0, 12.0, 1.6, "z+", "WAR ROOM", "#fff6dc", "#3a2a4a", d=0.12)


# ===================================================================== the nest
def _nest(h: Half) -> None:
    """The flag's crater, two storeys deep and open to the lamp, round a toy
    the child buried on purpose and forgot: a hub of tunnels at the bottom,
    a gallery round the top with a way out each side."""
    b, y = h.b, PLATE
    # the stairs up to the gallery, either side of the gate
    for s in (-1, 1):
        stairs(h, "z", s * 9.0, s * 36.0, 208.0, 216.0, y, UP, h.light, y, edge="#ffffff")
        # out through the lid, from the back of the gallery
        stairs(h, "x", 290.0, 262.0, *sorted((s * 48.0, s * 60.0)), UP, LID, h.light, UP, edge="#ffffff", rise=1.5)
    # a lit kerb round the crater, broken where it is good to jump
    for x0, x1, z0, z1 in ((224.0, 240.0, 35.4, 36.0), (248.0, 264.0, 35.4, 36.0)):
        for s in (-1, 1):
            hbox(h, x0, x1, UP, UP + 1.4, s * z0, s * (z1 + 0.6), h.neon, material="neon")
    for s in (-1, 1):
        hbox(h, 206.6, 208.0, UP, UP + 1.4, s * 9.0, s * 19.0, h.neon, material="neon")
    # banners down the crater's walls, the team's name over the gate
    for s in (-1, 1):
        for x in (232.0,):
            panel(b, h.x(x), 25.6, s * 48.0, 8.0, 10.0, "z-" if s > 0 else "z+", h.colour,
                  decal="banner_%s" % h.team, d=0.16)
        for z in (24.0,):
            panel(b, h.x(196.0), 25.0, s * z, 8.0, 10.0, h.outward, h.colour, decal="banner_%s" % h.team, d=0.16)
    board(b, h.x(196.0), 29.4, 0.0, 14.0, 2.4, h.outward, "NEST %s" % ("ONE" if h.sx < 0 else "TWO"), h.colour,
          "#ffffff")
    for z in (-24.0, 24.0):
        panel(b, h.x(292.0), 25.0, z, 8.0, 10.0, h.inward, h.colour, decal="banner_%s" % h.team, d=0.16)
    # the gates' light arches
    for x in (186.0, 194.0, 202.0):
        arch_light(h, x, y, h.neon)
    _toy(h)
    # gel heaped where it was dug out, to duck behind
    for s in (-1, 1):
        for x, z, w, d, hg in ((262.0, 25.0, 9.0, 6.0, 2.2), (224.0, 24.0, 5.0, 5.0, 2.8)):
            hbox(h, x - w / 2.0, x + w / 2.0, y, y + hg, s * (z - d / 2.0), s * (z + d / 2.0), h.light, studs=True)
            hbox(h, x - w / 4.0, x + w / 4.0, y + hg, y + hg + 1.6, s * (z - d / 4.0), s * (z + d / 4.0), h.light,
                 studs=True)


def _toy(h: Half) -> None:
    """The buried toy, the flag on its deck: red's is a fire engine, blue's a
    submarine -- under the paint they are the same shape to the inch."""
    b, y = h.b, PLATE
    x0, x1 = 232.0, 280.0
    hbox(h, x0, x1, y, DECK_Y, -9.0, 9.0, h.colour, studs=True)
    hbox(h, x0 - 3.0, x0, y, 5.2, -6.0, 6.0, h.colour, studs=True)
    hbox(h, 270.0, x1, DECK_Y, UP, -8.0, 8.0, h.colour, studs=True)
    hbox(h, x0, x0 + 2.4, DECK_Y, DECK_Y + 4.4, -6.0, 6.0, h.dark, studs=True)
    hbox(h, x0 + 2.4, x0 + 5.4, DECK_Y, DECK_Y + 3.2, -3.6, 3.6, h.dark)
    for s in (-1, 1):
        # up from the side doors to the deck: packed gel, trodden into steps
        stairs(h, "z", s * 21.4, s * 9.0, 238.0, 250.0, y, DECK_Y, h.light, y, edge="#ffffff")
        # rails along the deck: cover for whoever stands by the flag
        hbox(h, 252.0, 269.0, DECK_Y, DECK_Y + 2.2, s * 9.0, s * 8.2, WHITE)
    # the pedestal
    hbox(h, 258.0, 268.0, DECK_Y, DECK_Y + 1.2, -5.0, 5.0, WHITE, studs=True)
    hbox(h, 260.0, 266.0, DECK_Y + 1.2, DECK_Y + 2.4, -3.0, 3.0, h.colour, studs=True)
    b.cyl([h.x(263.0), DECK_Y + 2.5, 0.0], [5.4, 0.2, 5.4], h.neon, material="neon", collide=False)
    b.flag(h.team, h.x(263.0), DECK_Y + 2.4, 0.0, radius=14.0)
    if h.sx < 0:
        _fire_engine(h, x0, x1)
    else:
        _submarine(h, x0, x1)


def _fire_engine(h: Half, x0, x1) -> None:
    b = h.b
    # the hose on its reel, behind the bulwark
    h.cyl(x0 + 4.2, DECK_Y + 2.2, 0.0, 4.6, 6.0, 4.6, "#e8d8b0", r=[math.pi / 2.0, 0.0, 0.0], collide=False, decal="antfarm_thread")["dw"] = 1
    for s in (-1, 1):
        h.cyl(x0 + 4.2, DECK_Y + 2.2, s * 3.3, 5.6, 0.7, 5.6, GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for s in (-1, 1):
        f = "z+" if s > 0 else "z-"
        hbox(h, x0 + 0.1, x1, 2.8, 3.8, s * 9.0, s * 9.1, WHITE, collide=False)
        for x in (242.0, 272.0):
            h.cyl(x, 2.6, s * 9.1, 7.6, 1.4, 7.6, "#22222c", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            h.cyl(x, 2.6, s * 9.5, 3.6, 1.0, 3.6, "#e8e8ee", r=[math.pi / 2.0, 0.0, 0.0], collide=False,
                  material="metal")
        panel(b, h.x(259.0), 6.0, s * 9.0, 16.0, 2.8, f, "#d8322a", decal=text("ANTFIRE No 5", 16.0, 2.8, "#d8322a", "#ffe08a"),
              d=0.16)
        panel(b, h.x(275.0), 12.8, s * 8.0, 7.6, 4.6, f, "#bfeaff", decal="antfarm_cab", d=0.16)
        # one rail of the ladder, run out over the flag
        rod(b, [h.x(277.0), UP + 0.4, s * 1.7], [h.x(240.0), UP + 13.0, s * 1.7], 0.7, "#f4f4f8", material="metal")
    panel(b, h.x(270.0), 12.6, 0.0, 10.0, 3.6, h.inward, "#d8322a", decal=text("BRIGADE", 10.0, 3.6, "#d8322a", "#ffe08a"),
          d=0.16)
    panel(b, h.x(x0), 10.5, 0.0, 9.0, 3.4, h.inward, "#ffe08a", decal="hazard", d=0.16)
    for k in range(12):
        x, yy = 275.0 - 3.0 * k, UP + 1.08 + 3.0 * k * 12.6 / 37.0
        h.box(x, yy, 0.0, 0.5, 0.5, 3.4, "#f4f4f8", material="metal", collide=False, r=[0.0, 0.0, 0.3])
    b.rig("antfarm_beacon", h.x(275.0), UP, 0.0, colour="#4aa8ff", team=h.team)


def _submarine(h: Half, x0, x1) -> None:
    b = h.b
    # two torpedoes racked behind the bulwark, noses out
    for s in (-1, 1):
        h.cyl(x0 + 5.0, DECK_Y + 2.0, s * 1.9, 3.0, 5.6, 3.0, "#ffd23a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        h.sphere(x0 + 7.8, DECK_Y + 2.0, s * 1.9, 3.0, 3.0, 3.0, "#ff5a4a", r=[0.2, 0.0, 0.0], collide=False)
    for s in (-1, 1):
        f = "z+" if s > 0 else "z-"
        hbox(h, x0 + 0.1, x1, 5.4, 6.4, s * 9.0, s * 9.1, "#ffd23a", collide=False)
        for x in (238.0, 254.0, 262.0, 270.0):
            h.cyl(x, 3.4, s * 9.1, 4.2, 0.8, 4.2, "#ffd23a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            h.cyl(x, 3.4, s * 9.3, 3.0, 0.8, 3.0, "#a8f0ff", r=[math.pi / 2.0, 0.0, 0.0], collide=False,
                  material="neon")
        panel(b, h.x(275.0), 12.8, s * 8.0, 7.6, 4.6, f, "#0d69ac", decal=text("S-ANT 1", 7.6, 4.6, "#0d69ac", "#ffd23a"),
              d=0.16)
        for k in range(3):
            hbox(h, 236.0 + k * 6.0, 240.0 + k * 6.0, DECK_Y + 0.02, DECK_Y + 0.3, s * 8.6, s * 6.8, "#ffd23a",
                 collide=False)
    panel(b, h.x(270.0), 12.6, 0.0, 10.0, 3.6, h.inward, "#0d69ac",
          decal=text("DIVE DIVE", 10.0, 3.6, "#0d69ac", "#ffd23a"), d=0.16)
    panel(b, h.x(x0), 10.5, 0.0, 9.0, 3.4, h.inward, "#ffd23a", decal="hazard", d=0.16)
    b.rig("antfarm_periscope", h.x(275.0), UP, 0.0, team=h.team)
    b.rig("antfarm_screw", h.x(x0 - 3.0), 3.4, 0.0, yaw=math.pi / 2.0 * -h.sx)


def plinth(h: Half, x, z, y, w, d, hgt, label, facing, colour=WHITE) -> float:
    """A museum plinth with its label on the front.  Returns its top."""
    hbox(h, x - w / 2.0, x + w / 2.0, y, y + hgt, z - d / 2.0, z + d / 2.0, colour, studs=True)
    ox, oz = OUT[facing]
    panel(h.b, h.x(x) + ox * w / 2.0, y + hgt * 0.55, z + oz * d / 2.0, (w if oz else d) - 0.6, 1.1, facing,
          GOLD, decal=text(label, (w if oz else d) - 0.6, 1.1, GOLD, "#3a2a10"), d=0.1)
    return y + hgt


def _museum(h: Half) -> None:
    """The Museum of Crumbs, green and hushed: what the ants think is worth
    keeping, and what they think it was."""
    b, y = h.b, PLATE
    s = 1.0
    # the long hall's floor, laid in squares; a rope along the good things
    for i in range(10):
        for j in range(3):
            if (i + j) % 2 == 0 and not (i == 9 and j < 2):
                hbox(h, 209.0 + 8.0 * i, 217.0 + 8.0 * i, y, y + 0.05, 56.0 + 8.0 * j, 64.0 + 8.0 * j, "#a8e4c4",
                     collide=False)
    # the first crumb, under glass, in the middle of everything
    top = plinth(h, 222.0, 68.0, y, 8.0, 8.0, 2.4, "THE FIRST CRUMB", h.outward)
    h.box(222.0, top + 1.5, 68.0, 3.4, 3.0, 3.0, BISCUIT_DARK)
    h.box(222.3, top + 3.2, 67.8, 2.2, 1.4, 2.0, BISCUIT, collide=False)
    b.box([h.x(222.0), top + 2.6, 68.0], [6.4, 5.2, 6.4], "#d8fff0", material="glass", alpha=0.25)
    # a gummy bear: "the colossus", in the team's colour
    top = plinth(h, 268.0, 68.0, y, 10.0, 8.0, 2.0, "COLOSSUS, SQUIDGY PERIOD", h.inward)
    gummy = "#ff4a5a" if h.sx < 0 else "#3a9aff"
    for dx, w, y0, y1, d, a in ((0.0, 5.4, 0.0, 4.0, 4.4, 0.86), (0.0, 4.2, 4.0, 7.0, 3.8, 0.86)):
        h.box(268.0 + dx, top + (y0 + y1) / 2.0, 68.0, w, y1 - y0, d, gummy, material="glass", alpha=a)
    for k in (-1, 1):
        h.box(268.0 + k * 1.8, top + 7.4, 68.0, 1.4, 1.4, 1.4, gummy, material="glass", alpha=0.9, collide=False)
        h.box(268.0 + k * 2.6, top + 2.8, 66.2, 1.4, 1.6, 2.4, gummy, material="glass", alpha=0.9, collide=False)
        h.box(268.0 + k * 1.6, top + 0.8, 65.6, 2.0, 1.6, 2.6, gummy, material="glass", alpha=0.9, collide=False)
    # along the north wall and the south: smaller treasures
    items = ((212.6, 81.0, "z-", "CORNFLAKE, GILDED"), (229.0, 81.4, "z-", "RAISIN, OR A FLY"),
             (257.0, 81.4, "z-", "BUTTON OF THE ANCIENTS"), (277.0, 81.4, "z-", "A LENTIL"),
             (229.0, 54.8, "z+", "MAMMOTH PEA"), (261.0, 54.8, "z+", "LINT, LARGE"))
    for k, (x, z, f, label) in enumerate(items):
        top = plinth(h, x, z, y, 6.0, 4.6, 2.2, label, f)
        if k == 0:
            h.box(x, top + 1.4, z, 3.8, 2.8, 0.8, GOLD, material="metal")
            h.box(x + 0.9, top + 1.9, z, 2.4, 2.6, 1.3, "#ffb03a", collide=False)
        elif k == 1:
            h.box(x, top + 0.8, z, 3.0, 1.6, 2.2, "#4a2438")
            h.box(x - 0.6, top + 1.7, z + 0.2, 1.4, 0.4, 1.0, "#6a3450", collide=False)
        elif k == 2:
            h.cyl(x, top + 1.7, z, 3.4, 0.7, 3.4, "#5ac8ff", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            ghost(b, h.x(x - 1.5), h.x(x + 1.5), top, top + 3.2, z - 0.4, z + 0.4)
        elif k == 3:
            h.cyl(x, top + 0.5, z, 3.0, 1.0, 3.0, "#e87a3a")
        elif k == 4:
            h.box(x, top + 1.5, z, 3.0, 3.0, 3.0, "#6ad84a")
            h.box(x, top + 1.5, z, 3.4, 2.0, 2.0, "#7ae85a")
        else:
            h.box(x, top + 1.0, z, 3.4, 1.6, 2.4, "#c8c8d8", decal="fur")["dw"] = 1
    # pictures at an exhibition
    for x, z, f, deco, w, hg in ((220.8, 84.0, "z-", "antfarm_art1", 6.0, 5.0), (266.0, 84.0, "z-", "antfarm_art2", 6.0, 5.0),
                                 (216.0, 52.0, "z+", "antfarm_art3", 6.0, 5.0), (276.0, 52.0, "z+", "antfarm_art1", 6.0, 5.0)):
        panel(b, h.x(x), 5.4, z, w + 0.9, hg + 0.9, f, GOLD, decal=deco, d=0.16)
    for x in (222.0, 268.0):
        tube(b, h.x(x), 68.0, 12.0, 10.0, "x", "#e8ffe8")
    board(b, h.x(231.0), 10.0, 56.0, 14.0, 2.2, "z+", "MUSEUM OF CRUMBS", "#0c6a42", "#e8ffd8", d=0.16)
    # the way down to the drain, at the back
    x0, x1, z0, z1 = MUSEUM_DOWN
    stairs(h, "z", z1, z0, x0, x1, 0.0, D_FLOOR + PLATE, "#58c89a", D_FLOOR, edge="#c8ffd8")
    hbox(h, x0 - 1.0, x0, y, y + 2.6, z0 + 4.4, z1 - 2.0, "#e8f6e8")
    panel(b, h.x(296.0), 5.6, 80.0, 6.0, 2.0, h.inward, "#1a6a98", decal=text("STAFF AND BURGLARS", 6.0, 2.0, "#1a6a98", "#ffffff"),
          d=0.15)
    del s


def _barracks(h: Half) -> None:
    """The soldiers' barracks, lime green: bunks in matchbox drawers, a rack
    of pins, and the one enemy everybody agrees about up on the wall."""
    b, y = h.b, PLATE
    for x in (214.0, 224.0, 264.0, 274.0):
        # bunks, two high, against the south wall
        hbox(h, x - 4.4, x + 4.4, y, y + 1.4, -84.0, -78.6, "#4a7ac8", studs=True)
        hbox(h, x - 4.0, x + 4.0, y + 1.4, y + 1.9, -83.6, -79.0, "#f4f0e0")
        hbox(h, x - 4.4, x + 4.4, y + 6.0, y + 7.0, -84.0, -78.6, "#4a7ac8")
        for dx in (-4.0, 4.0):
            h.box(x + dx, y + 3.7, -79.0, 0.8, 4.6, 0.8, STICK)
        hbox(h, x - 3.9, x - 1.4, y + 1.9, y + 2.5, -83.4, -79.2, "#ffffff")
    # the mess table, and bottle-top helmets in a row on it
    hbox(h, 212.0, 230.0, y + 2.0, y + 2.6, -66.0, -61.0, STICK, studs=True)
    for x in (213.6, 228.4):
        hbox(h, x - 0.6, x + 0.6, y, y + 2.0, -65.0, -62.0, STICK_DARK)
    for k in range(4):
        b.add("cog", [h.x(214.6 + 4.2 * k), y + 3.2, -63.5], [3.0, 3.0, 1.2],
              ("#ff5a5a", "#ffd23a", "#3ac8ff", "#7ae04a")[k], r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
    # targets, a rack of pins and needles, the posters
    panel(b, h.x(284.0), 4.4, -52.0, 5.6, 5.6, "z-", WHITE, decal="antfarm_target", d=0.16)
    panel(b, h.x(218.0), 5.6, -52.0, 7.0, 8.0, "z-", SIGN, decal="antfarm_wanted", d=0.16)
    panel(b, h.x(270.0), 5.6, -52.0, 7.0, 8.0, "z-", SIGN, decal="antfarm_enlist", d=0.16)
    hbox(h, 292.0, 296.0, y, y + 1.4, -76.0, -58.0, STICK_DARK)
    for k in range(6):
        h.box(294.4, 4.8, -75.0 + 3.2 * k, 0.4, 7.0, 0.4, "#e0e8f0", material="metal", collide=False)
        h.box(294.4, 8.6, -75.0 + 3.2 * k, 1.1, 1.1, 1.1, SPRINKLES[k % 6], collide=False)
    hbox(h, 255.0, 262.0, y, y + 3.0, -66.0, -60.0, "#c8a060", studs=True, decal="planks")
    hbox(h, 256.4, 260.6, y + 3.0, y + 5.4, -65.0, -61.4, "#b88a4a", studs=True, decal="planks")
    for x in (221.0, 268.0):
        tube(b, h.x(x), -68.0, 12.0, 14.0, "x", "#f0ffb8")
    board(b, h.x(231.0), 10.0, -56.0, 12.0, 2.2, "z-", "BARRACKS", "#5a7a14", "#f4ffc8", d=0.16)


# ==================================================================== the drain
def _drain(b, g: Gel) -> None:
    """Under it all, sand and blue light: where everything the child ever
    lost turns up.  The honeypot ants hang in the cellar in the middle."""
    y = D_FLOOR + PLATE
    for h in halves(b):
        # rings of light down the lanes, planks of lolly stick over the wet
        for x in (52.0, 68.0, 84.0, 100.0, 194.0, 208.0, 274.0):
            arch_light(h, x, y, "#7ae8ff", tall=14.0)
        hbox(h, 50.0, 118.0, y, y + 0.06, -1.6, 1.6, "#6ae0f4", collide=False)
        for x in range(56, 118, 10):
            hbox(h, x, x + 3.0, y + 0.06, y + 0.3, -4.4, 4.4, STICK, collide=False)
        for z in (-16.0, -30.0, -44.0):
            for x in (32.0, 48.0):
                hbox(h, x, x + (0.2 if x < 40.0 else -0.2), y, -10.3, z - 0.5, z + 0.5, "#ff9ae8", material="neon")
        for z in (4.0, 20.0, 36.0):
            for x in (284.0, 296.0):
                hbox(h, x, x + (0.2 if x < 290.0 else -0.2), y, -10.3, z - 0.5, z + 0.5, "#8affc8", material="neon")
        _lost_property(h, y)
        # under the crater: the toy's belly comes through the roof
        hbox(h, 226.0, 262.0, -8.0, -6.0, -6.0, 6.0, h.colour, collide=False)
        for x in (232.0, 256.0):
            h.cyl(x, -7.6, 0.0, 5.0, 14.0, 5.0, "#22222c", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for s in (-1, 1):
            h.box(238.0, y + 6.85, s * 13.0, 3.0, 13.7, 3.0, STICK, decal="planks")
            h.box(252.0, y + 1.6, s * 14.0, 6.0, 3.2, 5.0, ("#ffd23a", "#ff8a5a")[s > 0], studs=True, decal="planks")
            tube(b, h.x(244.0), s * 15.0, -6.0, 20.0, "x", h.neon)
        board(b, h.x(220.0), -10.4, 14.0, 9.0, 2.0, h.outward, "NEST CENTRAL", "#ffffff", "#c4281c")
        # signs over the platforms, the way undergrounds do it
        for x, f, words in ((116.4, h.outward, "RIFT JUNCTION"), (187.6, h.inward, "RIFT JUNCTION")):
            board(b, h.x(x), -9.0, 13.0 if x < 150.0 else -13.0, 9.0, 1.8, f, words, "#ffffff", "#c4281c", d=0.2)
    _honeypots(b, y)


def _lost_property(h: Half, y) -> None:
    """The drain hall: a marble, dice, a key, a tooth with a note, a sock's
    end, a coin on its edge -- each the size of furniture."""
    b = h.b
    b.sphere([h.x(136.0), y + 4.0, 22.0], [8.0, 8.0, 8.0], "#5ad0ff", material="glass", alpha=0.75, collide=False)
    b.sphere([h.x(136.0), y + 4.0, 22.0], [4.4, 6.0, 2.4], "#ff8a3a", collide=False, r=[0.3, 0.6, 0.2])
    ghost(b, h.x(133.2), h.x(138.8), y, y + 6.6, 19.2, 24.8)
    die(h, 170.0, 26.0, y, 6.4)
    die(h, 162.0, -18.0, y, 5.0, "#ff6a6a")
    h.box(153.0, y + 0.9, 30.0, 15.3, 1.2, 1.8, "#e8c24a", material="metal")               # a key
    for dz in (-2.6, 2.6):
        h.box(142.6, y + 0.9, 30.0 + dz, 5.0, 1.2, 1.4, "#e8c24a", material="metal")
    for dx in (-2.0, 2.0):
        h.box(142.6 + dx, y + 0.9, 30.0, 1.4, 1.2, 3.8, "#e8c24a", material="metal")
    for dx in (5.0, 7.6):
        h.box(152.0 + dx, y + 0.9, 28.2, 1.4, 1.2, 2.2, "#e8c24a", material="metal")
    h.box(132.0, y + 2.4, -14.0, 5.0, 3.4, 4.4, WHITE)                                      # a tooth
    for dx in (-1.5, 1.5):
        h.box(132.0 + dx, y + 0.5, -14.0, 1.6, 1.0, 3.2, "#f0e8d0")
    board(b, h.x(132.0), y + 2.2, -11.8, 4.4, 2.0, "z+", "DEAR FAIRY, STILL WAITING", "#ffe8f4", "#8a3a6a", d=0.08)
    h.box(174.0, y + 1.5, -6.0 - 14.0, 9.0, 3.0, 4.6, "#ff8ab8", decal="knit")["dw"] = 1    # a sock
    h.box(177.0, y + 3.6, -20.0, 4.0, 4.0, 5.0, "#ffffff", decal="knit")["dw"] = 1
    for x in (128.0, 176.0):
        for z in (-26.0, 26.0) if x < 150 else (10.6,):
            h.box(x, y + 6.85, z, 4.0, 13.7, 4.0, "#3ab0dc")
            for yy in (2.0, 9.0):
                h.box(x, y + yy, z, 4.6, 0.8, 4.6, "#a8f0ff")
    for z in (-14.0, 14.0):
        tube(b, h.x(152.0), z, -6.0, 36.0, "x", "#b8f4ff")
    # under the plughole: a drift of what has come down it, to land on
    hbox(h, 145.0, 159.0, y, y + 1.4, 26.0 + 9.0, 41.0, SAND, studs=True)
    board(b, h.x(152.0), -9.0, 44.0, 18.0, 2.6, "z-", "LOST PROPERTY. FINDERS KEEPERS", "#ffd23a", "#3a2a1a", d=0.2)


def _honeypots(b, y) -> None:
    """The honeypot cellar: the ants who are the larder, hung from the roof
    in rows, their bellies lit gold (the rig draws them); a pool of honey
    round the pillar in the middle, sticky but harmless."""
    b.box([0.0, y + 6.85, 0.0], [7.0, 13.7, 7.0], "#e08a1a", material="neon", decal="antfarm_comb")["dw"] = 1
    for yy in (1.0, 11.6):
        b.box([0.0, y + yy, 0.0], [8.2, 1.2, 8.2], GOLD)
    for x0, x1, z0, z1 in ((-13.0, 13.0, 3.5, 13.0), (-13.0, 13.0, -13.0, -3.5), (3.5, 13.0, -3.5, 3.5), (-13.0, -3.5, -3.5, 3.5)):
        box(b, x0, x1, y, y + 0.1, z0, z1, "#ffb42a", collide=False, material="neon")
    for h in halves(b):
        for z in (-24.0, 24.0):
            # jars, dipped into
            h.box(27.0, y + 1.8, z, 6.0, 3.6, 6.0, "#ffd07a", studs=True)
            h.box(27.0, y + 3.8, z, 4.0, 0.5, 4.0, "#ff9a1a", material="neon")
            rod(b, [h.x(27.0), y + 3.8, z], [h.x(30.0), y + 9.0, z + 1.6], 0.6, STICK)
            h.box(16.0, y + 1.0, z + (4.0 if z > 0 else -4.0), 8.0, 2.0, 3.0, "#d8963a", studs=True)
        for z in (13.0, 20.4):
            panel(b, h.x(36.0), -13.0, z, 7.0, 7.0, h.inward, "#ffb42a", decal="antfarm_comb", d=0.16)
    for z, f in ((36.0, "z-"), (-36.0, "z+")):
        panel(b, 0.0, -12.0, z, 16.0, 5.0, f, SIGN, decal=text("HONEYPOT LANE. DO NOT TICKLE THE LARDER", 16.0, 5.0),
              d=0.16)


# ============================================================ the plastic farm
def plastic_tree(b, x, z, y, s=1.0, leaf=GRASS_DARK, round_=False) -> None:
    """A moulded tree on its own little base, the way they come."""
    b.box([x, y + 0.3, z], [5.0 * s, 0.6, 5.0 * s], shade(leaf, 0.9))
    b.box([x, y + 3.0 * s, z], [1.4 * s, 6.0 * s, 1.4 * s], "#8a5a32")
    if round_:
        for dy, w, hg in ((7.4, 8.0, 3.0), (10.0, 9.0, 2.6), (12.4, 6.6, 2.4)):
            b.box([x, y + dy * s, z], [w * s, hg * s, w * s], leaf if dy != 10.0 else shade(leaf, 1.12), studs=True)
    else:
        for k in range(4):
            w = (9.0 - 2.0 * k) * s
            b.box([x, y + (5.6 + 2.4 * k) * s, z], [w, 2.4 * s, w], leaf if k % 2 else shade(leaf, 1.14), studs=True)


def fence_run(b, x0, z0, x1, z1, y, c=WHITE, gap=6.0) -> None:
    """White plastic fence, two rails and posts, along an axis."""
    along_x = abs(x1 - x0) > abs(z1 - z0)
    n = max(1, int(round((abs(x1 - x0) + abs(z1 - z0)) / gap)))
    for i in range(n + 1):
        f = i / float(n)
        b.box([x0 + (x1 - x0) * f, y + 1.5, z0 + (z1 - z0) * f], [0.9, 3.0, 0.9], c)
    for yy in (1.1, 2.3):
        if along_x:
            box(b, x0, x1, y + yy - 0.25, y + yy + 0.25, z0 - 0.25, z0 + 0.25, c)
        else:
            box(b, x0 - 0.25, x0 + 0.25, y + yy - 0.25, y + yy + 0.25, z0, z1, c)


def hay(h: Half, x, z, y, along="x") -> None:
    w, d = (6.0, 3.4) if along == "x" else (3.4, 6.0)
    h.box(x, y + 1.7, z, w, 3.4, d, "#ffd860", studs=True, decal="antfarm_hay")["dw"] = 1


def toy_cow(b, x, z, y, face, spots="#2a2a34") -> None:
    """A plastic cow off the lid's own farm: all one moulding, on a base."""
    s = face
    b.box([x, y + 0.3, z], [10.0, 0.6, 5.0], GRASS_LIGHT, studs=True)
    b.box([x, y + 4.4, z], [7.0, 3.6, 3.4], WHITE)
    for dx in (-2.6, 2.6):
        for dz in (-1.1, 1.1):
            b.box([x + dx, y + 1.6, z + dz], [1.0, 2.2, 1.0], WHITE)
    b.box([x + s * 4.4, y + 5.6, z], [2.6, 2.6, 2.4], WHITE)
    b.box([x + s * 5.9, y + 5.2, z], [0.8, 1.4, 2.0], "#ffb0b8")
    for dz in (-1.5, 1.5):
        b.box([x + s * 4.2, y + 7.0, z + dz], [0.6, 0.8, 0.6], "#e8d8b0", collide=False)
    for dx, dy, w in ((-1.6, 4.9, 2.4), (1.4, 4.0, 2.0)):
        for dz in (-1.75, 1.75):
            b.box([x + dx, y + dy, z + dz], [w, 1.6, 0.1], spots, collide=False)
    b.box([x + 0.4, y + 6.24, z], [2.6, 0.1, 2.2], spots, collide=False)


def _lid_rim(b, g: Gel, gaps) -> None:
    """The lid's moulded lip: a low kerb along every edge you could walk off,
    left out where something is laid across it."""
    cells = {(i * 2 + p, j * 2 + q) for i, j, k in g.cells if k == 7 for p in (0, 1) for q in (0, 1)}
    top = {(i + di, j + dj) for i, j in cells for di in (-1, 0, 1) for dj in (-1, 0, 1) if i + di >= 0}
    ups = [GRAIN_UP, NEST_UP, (NEST_UP[0], NEST_UP[1], -NEST_UP[3], -NEST_UP[2])]
    top = {(i, j) for i, j in top if i < 150 and not any(
        q[0] < i * 2.0 + 1.0 < q[1] and q[2] < j * 2.0 + 1.0 < q[3] for q in ups)}

    def clear(x, z):
        return not any(q[0] < x < q[1] and q[2] < z < q[3] for q in gaps)
    lines: Dict[Tuple[str, int, int], List[int]] = {}
    for i, j in top:
        x, z = i * 2.0 + 1.0, j * 2.0 + 1.0
        if not clear(x, z):
            continue
        if (i + 1, j) not in top and i < 149:
            lines.setdefault(("z", i, 1), []).append(j)
        if (i - 1, j) not in top and i > 0:
            lines.setdefault(("z", i, -1), []).append(j)
        if (i, j + 1) not in top:
            lines.setdefault(("x", j, 1), []).append(i)
        if (i, j - 1) not in top:
            lines.setdefault(("x", j, -1), []).append(i)
    for (axis, at, s), run in sorted(lines.items()):
        run.sort()
        spans, start = [], run[0]
        for a, c in zip(run, run[1:] + [None]):
            if c != a + 1:
                spans.append((start * 2.0, (a + 1) * 2.0))
                start = c
        edge = (at + (1 if s > 0 else 0)) * 2.0
        lo, hi = sorted((edge, edge - s * 0.9))
        for a, c in spans:
            if axis == "z":                       # corners belong to the runs along x
                a, c = a + (0.9 if (at, int(a // 2) - 1) not in top else 0.0), c - (0.9 if (at, int(c // 2)) not in top else 0.0)
            if c - a < 1.0:
                continue
            for _sx, p, q in (both(lo, hi) if axis == "z" else both(a, c)):
                if axis == "z":
                    box(b, p, q, LID, LID + 1.0, a, c, FRAME_LIGHT)
                else:
                    box(b, p, q, LID, LID + 1.0, lo, hi, FRAME_LIGHT)


def _farm(b) -> None:
    """The toy's own farm on the lid of the nest: a red plastic barn to run
    through, a windmill, silos, fields, a herd of aphids -- all of it at the
    height of the child's chin."""
    y = LID
    # ---- the barn, astride the middle
    x1, z0, z1 = 23.0, 50.0, 84.0
    room_walls(b, rect(-x1, x1, z0, z1), 1.6, y, y + 12.0, BARN,
               doors={"z-": [(-7.0, 7.0, y + 10.0)], "z+": [(-7.0, 7.0, y + 10.0)],
                      "x-": [(61.0, 71.0, y + 9.0)], "x+": [(61.0, 71.0, y + 9.0)]})
    box(b, -x1 + 1.6, x1 - 1.6, y, y + 0.2, z0 + 1.6, z1 - 1.6, "#e8b868", studs=True)
    for k, (w, hg) in enumerate(((24.6, 1.6), (21.0, 2.4), (17.0, 2.4), (12.0, 2.0), (6.6, 1.4))):
        yy = y + 12.0 + sum((1.6, 2.4, 2.4, 2.0, 1.4)[:k])
        box(b, -w, w, yy, yy + hg, z0 - 1.4, z1 + 1.4, "#f4f4f8" if k == 0 else ("#7a4a3a" if k % 2 else "#8a5644"),
            studs=True)
    for z, f in ((z0, "z-"), (z1, "z+")):
        s = -1 if f == "z-" else 1
        for sx in (-1, 1):
            panel(b, sx * 15.0, y + 6.0, z, 14.4, 11.0, f, BARN, decal="antfarm_barn", d=0.16)
            box(b, sx * 7.0, sx * 8.0, y, y + 10.8, z, z + s * 0.3, WHITE, collide=False)
        box(b, -8.0, 8.0, y + 10.0, y + 10.8, z, z + s * 0.35, WHITE, collide=False)
        panel(b, 0.0, y + 16.4, z + s * 1.4, 8.0, 4.6, f, WHITE, decal="antfarm_hayloft", d=0.2)
    for sx in (-1, 1):
        h = Half(b, sx)
        for z in (56.0, 78.0):
            panel(b, h.x(x1), y + 6.4, z, 6.0, 6.0, h.outward, WHITE, decal="antfarm_window", d=0.16)
        hay(h, 16.0, 54.0, y + 0.2, "x")
        hay(h, 16.4, 57.6, y + 0.2, "x")
        hay(h, 16.2, 55.8, y + 3.6, "x")
        hay(h, 18.6, 78.0, y + 0.2, "z")
        for k in range(3):                       # churns of honeydew
            h.cyl(12.0 + 3.4 * k, y + 1.8, 80.4, 2.6, 3.2, 2.6, "#d8e0e8", material="metal")
            h.box(12.0 + 3.4 * k, y + 3.8, 80.4, 1.4, 0.8, 1.4, "#ffc23a", material="neon")
        # the silo
        h.box(36.0, y + 0.5, 88.0, 13.0, 1.0, 13.0, "#c8ccd4", studs=True)
        h.cyl(36.0, y + 12.0, 88.0, 11.0, 22.0, 11.0, "#dfe6ee", material="metal", decal="antfarm_silo")["dw"] = 1
        b.add("hemi", [h.x(36.0), y + 25.4, 88.0], [11.4, 5.0, 11.4], BARN, collide=False)
        # the tractor
        tx, tz = 58.0, 26.0
        h.box(tx, y + 3.4, tz, 9.0, 2.6, 3.4, "#2f8ae0", studs=True)
        h.box(tx + 2.2, y + 6.4, tz, 4.0, 3.4, 4.0, "#5ab0ff")
        h.box(tx + 2.2, y + 8.4, tz, 4.8, 0.6, 4.8, WHITE, studs=True)
        for dx, r in ((-2.8, 3.4), (2.6, 5.0)):
            for s in (-1, 1):
                h.cyl(tx + dx, y + r / 2.0, tz + s * 2.6, r, 1.4, r, "#26262e", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
                h.cyl(tx + dx, y + r / 2.0, tz + s * 3.1, r * 0.45, 0.8, r * 0.45, "#ffd23a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        ghost(b, h.x(tx - 4.6), h.x(tx + 5.0), y, y + 3.0, tz - 3.2, tz + 3.2)
        h.box(tx - 3.0, y + 6.0, tz, 0.7, 3.2, 0.7, "#3a3a44", collide=False)
        # ploughed rows with a carrot each, a strip of corn
        for k in range(5):
            z = 14.0 + 4.0 * k
            hbox(h, 72.0, 100.0, y, y + 0.9, z - 1.1, z + 1.1, "#9a6236", studs=True)
            for m in range(6):
                h.box(74.6 + 4.6 * m, y + 1.5, z, 1.4, 1.2, 1.4, "#ff8a2a" if k % 2 else "#d84a8a")
                h.box(74.6 + 4.6 * m, y + 2.5, z, 0.8, 0.8, 1.6, "#58d04c")
        # a hill with the good tree on it, and lower ones to break the field up
        for k, w in enumerate((26.0, 18.0, 10.0)):
            h.box(84.0 - 1.0 * k, y + 1.0 + 2.0 * k, -9.0, w * 0.86, 2.0, w * 0.96, (GRASS_LIGHT, "#54c652", "#7ade6c")[k],
                  studs=True)
        plastic_tree(b, h.x(82.0), -9.0, y + 6.0, 1.15, "#3aa048", True)
        for x0, x1, z0, z1, hg in ((56.0, 76.0, 44.0, 58.0, 2.0), (60.0, 72.0, 47.0, 55.0, 4.0), (26.0, 50.0, -84.0, -64.0, 2.0),
                                   (30.0, 44.0, -80.0, -68.0, 4.0), (106.0, 118.0, 14.0, 34.0, 2.0)):
            hbox(h, x0, x1, y + hg - 2.0, y + hg, z0, z1, GRASS_LIGHT if hg < 3.0 else "#7ade6c", studs=True)
        # the lanes, moulded in: barn to hatch, skylight, lolly stick and ruler
        for x0, x1, z0, z1 in ((23.2, 95.0, 63.0, 69.0), (40.0, 46.0, 7.0, 63.0), (22.0, 103.0, 1.0, 7.0), (103.0, 109.0, -49.0, 49.8)):
            hbox(h, x0, x1, y, y + 0.08, z0, z1, "#ffe2a4", collide=False)
        # a stand of corn, to lie in wait in
        for k in range(3):
            for m in range(5):
                cx, cz = 27.0 + 4.4 * k, 12.0 + 4.6 * m + (k % 2) * 2.0
                h.box(cx, y + 2.6, cz, 0.9, 5.2, 0.9, "#58c04a")
                h.box(cx, y + 6.0, cz, 1.7, 2.6, 1.7, CORN)
                h.box(cx, y + 2.0, cz, 2.6, 0.7, 0.9, "#6ad45a")
        for x, z, s, r in ((50.0, 91.0, 0.9, False), (66.0, 92.0, 1.0, False), (82.0, 92.0, 0.85, False),
                           (112.0, 25.0, 0.9, True), (112.0, -72.0, 0.9, False), (34.0, -94.0, 1.0, True),
                           (54.0, -92.0, 0.9, True), (22.0, -96.0, 0.8, False), (98.0, -84.0, 1.0, False)):
            plastic_tree(b, h.x(x), z, y + (2.0 if (x, z) == (112.0, 25.0) else 0.0), s, "#3aa048" if r else GRASS_DARK, r)
        # the aphids' paddock
        px0, px1, pz0, pz1 = 34.0, 64.0, -48.0, -16.0
        fence_run(b, h.x(px0), pz0, h.x(px1), pz0, y)
        fence_run(b, h.x(px0), pz1, h.x(px0 + 10.0), pz1, y, gap=5.0)
        fence_run(b, h.x(px1 - 10.0), pz1, h.x(px1), pz1, y, gap=5.0)
        fence_run(b, h.x(px0), pz0, h.x(px0), pz1, y)
        fence_run(b, h.x(px1), pz0, h.x(px1), pz1, y)
        hbox(h, 46.0, 52.0, y, y + 1.4, -46.0, -43.0, STICK, studs=True)
        hbox(h, 46.5, 51.5, y + 1.4, y + 1.6, -45.6, -43.4, "#ffc23a", collide=False, material="neon")
        # cows, a pond that is a mirror, a sign
        toy_cow(b, h.x(74.0), -28.0, y, h.sx)
        toy_cow(b, h.x(84.0), 50.0, y, -h.sx, "#8a4a2a")
        round_slab(b, h.x(88.0), -34.0, 8.0, y, y + 0.5, FRAME_LIGHT)
        round_slab(b, h.x(88.0), -34.0, 7.0, y + 0.5, y + 0.7, "#6ad0ff", collide=False)
        for x, z in ((84.0, -34.0), (91.0, -36.6)):       # plastic ducks
            h.box(x, y + 1.5, z, 2.6, 1.6, 1.6, "#ffe03a")
            h.box(x - 1.2, y + 2.8, z, 1.3, 1.3, 1.2, "#ffe03a")
            h.box(x - 2.1, y + 2.6, z, 0.7, 0.4, 0.8, "#ff8a2a", collide=False)
        hay(h, 30.0, 40.0, y, "z")
        hay(h, 60.0, -4.0, y, "x")
        hay(h, 52.0, 72.4, y, "x")
        hay(h, 20.0, -52.0, y, "x")
        hay(h, 112.0, 8.0, y, "z")
        # rails round the hole over the Queen
        for z0_, z1_ in ((-15.0, -4.0), (4.0, 15.0)):
            fence_run(b, h.x(20.4), z0_, h.x(20.4), z1_, y, gap=5.0)
    board(b, 0.0, y + 11.5, z0 - 0.35, 13.0, 1.4, "z-", "OLD MACANTLE'S FARM", WHITE, "#c4281c", d=0.1)
    for sx in (-1, 1):
        box(b, sx * 4.0, sx * 12.0, y, y + 1.4, 24.6, 25.6, FRAME_LIGHT)
        box(b, sx * 4.0, sx * 12.0, y, y + 1.4, -25.6, -24.6, FRAME_LIGHT)
    # ---- the windmill, on the south side of the skylight
    wz = -72.0
    for w, y0, y1, c in ((17.0, 0.0, 2.0, "#c8ccd4"), (14.0, 2.0, 11.0, WHITE), (11.6, 11.0, 19.0, WHITE),
                         (9.4, 19.0, 26.0, WHITE), (11.0, 26.0, 28.0, "#d8322a"), (8.0, 28.0, 30.4, "#d8322a"),
                         (4.4, 30.4, 32.0, "#d8322a")):
        b.box([0.0, y + (y0 + y1) / 2.0, wz], [w, y1 - y0, w], c, studs=w > 16.0 or c != WHITE)
    panel(b, 0.0, y + 6.0, wz + 7.0, 5.0, 8.0, "z+", "#5a8ae0", decal="antfarm_door", d=0.16)
    for z, f in ((wz + 5.8, "z+"), (wz - 5.8, "z-")):
        panel(b, 0.0, y + 15.4, z, 3.6, 3.6, f, WHITE, decal="antfarm_window", d=0.16)
    b.rig("windmill_sails", 0.0, y + 23.4, wz + 8.4, yaw=0.0, r=19.0, c="#ffe08a", stripe="#d8322a", rate=0.5, axle=4.4)


def _nest_lids(h: Half) -> None:
    """The lid over the nests: an orchard to the north, a picnic to the
    south, and the hole with the flag at the bottom of it."""
    b, y = h.b, LID
    for x0, x1, z0, z1, top, c in ((208.0, 284.0, 77.0, 98.0, 2.0, GRASS_LIGHT), (226.0, 264.0, 86.0, 98.0, 4.0, "#7ade6c"),
                                   (196.0, 230.0, -98.0, -78.0, 2.0, GRASS_LIGHT), (276.0, 298.0, -98.0, -84.0, 2.0, GRASS_LIGHT)):
        hbox(h, x0, x1, y + top - 2.0, y + top, z0, z1, c, studs=True)
    for x, z, s, r, up in ((198.0, 88.0, 1.0, False, 0.0), (218.0, 84.0, 0.9, True, 2.0), (236.0, 92.0, 1.0, True, 4.0),
                           (254.0, 92.0, 0.95, True, 4.0), (272.0, 88.0, 1.0, True, 2.0), (291.0, 84.0, 0.9, False, 0.0),
                           (204.0, -90.0, 1.0, False, 2.0), (222.0, -92.0, 0.8, False, 2.0), (288.0, -92.0, 1.0, False, 2.0)):
        plastic_tree(b, h.x(x), z, y + up, s, "#3aa048" if r else GRASS_DARK, r)
        if r:
            for dx, dz in ((2.4, 4.7), (-2.2, -4.7), (1.6, -4.7), (4.7, 1.4), (-4.7, -0.8)):
                h.box(x + dx * s, y + up + 9.8 * s, z + dz * s, 1.3, 1.3, 1.3, "#ff4a4a")
    # crates of the crop, a scarecrow in the shape of what ants fear most
    for x, z in ((228.0, 71.0), (264.0, 70.0)):
        h.box(x, y + 1.4, z, 5.0, 2.8, 4.0, WOOD, studs=False, decal="planks")
        for dx in (-1.2, 0.0, 1.2):
            h.box(x + dx, y + 3.2, z + dx * 0.4, 1.1, 0.8, 1.3, "#ff4a4a")
    sx_, sz_ = 246.0, 71.0
    h.box(sx_, y + 3.6, sz_, 1.0, 7.2, 1.0, STICK_DARK)
    h.box(sx_, y + 7.8, sz_, 7.4, 2.6, 2.8, "#8a7a6a")
    h.box(sx_ - 5.6, y + 7.2, sz_, 4.4, 1.2, 1.4, "#7a6a5a")
    h.box(sx_ - 8.6, y + 6.8, sz_, 2.4, 0.6, 0.8, "#6a5a4a")
    h.box(sx_ + 5.4, y + 8.4, sz_, 4.0, 1.4, 1.2, "#6a5a4a")
    h.box(sx_ - 0.6, y + 9.3, sz_, 3.4, 0.4, 3.4, "#e8c860")
    h.box(sx_ - 0.6, y + 10.1, sz_, 2.0, 1.2, 2.0, "#e8c860")
    board(b, h.x(sx_), y + 4.4, sz_ - 0.5, 5.6, 1.6, "z-", "BEWARE OF THE NOSE", SIGN, "#c4281c", d=0.2, collide=True)
    # the picnic: a paper napkin, plates, a jam sandwich, a strawberry
    hbox(h, 236.0, 268.0, y, y + 0.2, -92.0, -66.0, WHITE, collide=False, decal="antfarm_gingham")
    b.parts[-1]["dw"] = 1
    round_slab(b, h.x(244.0), -78.0, 6.4, y + 0.2, y + 1.2, "#e8f4ff")
    h.box(244.0, y + 1.9, -78.0, 7.0, 1.4, 7.0, "#f4d8a0", studs=True)
    h.box(244.0, y + 2.9, -78.0, 7.2, 0.6, 7.2, "#e0203a")
    h.box(244.0, y + 3.9, -78.0, 7.0, 1.4, 7.0, "#f4d8a0", studs=True)
    for k, (w, y0, y1) in enumerate(((4.0, 0.0, 1.6), (6.4, 1.6, 4.4), (5.0, 4.4, 6.0))):
        h.box(260.0, y + 0.2 + (y0 + y1) / 2.0, -82.0, w, y1 - y0, w, "#f0243c")
    h.box(260.0, y + 6.6, -82.0, 5.6, 0.7, 2.0, "#4ac03a")
    h.box(260.0, y + 6.5, -82.0, 2.0, 0.7, 5.6, "#4ac03a")
    log(h, 252.0, y + 0.2, -69.0, 12.0, 2.4, "x", "#ffffff", decal="antfarm_straw")
    for x, z, along in ((214.0, 66.0, "x"), (214.0, -66.0, "x"), (278.0, 72.0, "z"), (278.0, -76.0, "z"), (190.0, 20.0, "z"),
                        (190.0, -22.0, "z")):
        hay(h, x, z, y, along)
    for z in (52.0, -52.0):
        board(b, h.x(258.0), y + 1.9, z, 6.0, 1.6, h.inward, "MIND THE HOLE", "#ffd23a", "#2a2020", d=0.4, collide=True)
        h.box(258.2, y + 0.55, z, 0.6, 1.1, 5.0, STICK_DARK)


# =============================================================== the frame
def _frame(b) -> None:
    """The toy itself: two sheets of clear plastic, green ends to walk into,
    a rail along the top, and what is printed on the glass -- for whoever is
    reading it from the other side."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    for sx in (-1, 1):
        box(b, sx * hx, sx * (hx + m), 0.0, FRAME_H + 4.0, -hz - m, hz + m, FRAME)
        # moulded panels and the plugs where a tube to another farm would go
        for z in (-190.0, -150.0, 150.0, 190.0):
            box(b, sx * hx, sx * (hx - 0.5), 20.0, 60.0, z - 14.0, z + 14.0, FRAME_LIGHT, collide=False)
            box(b, sx * (hx - 0.5), sx * (hx - 0.8), 24.0, 56.0, z - 10.0, z + 10.0, FRAME_DARK, collide=False)
        for z in (-108.0, 108.0):
            b.cyl([sx * (hx - 0.4), 46.0, z], [24.0, 1.6, 24.0], FRAME_LIGHT, r=[0.0, 0.0, math.pi / 2.0], collide=False)
            b.cyl([sx * (hx - 1.0), 46.0, z], [17.0, 1.6, 17.0], "#1a5a2a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        box(b, sx * hx, sx * (hx - 1.2), 62.0, 64.0, -hz, hz, FRAME_LIGHT, collide=False)
        for z, w, words in ((-54.0, 36.0, "GEL"), (-8.0, 36.0, "ANT"), (46.0, 48.0, "FARM")):
            board(b, sx * hx, 51.0, sx * z, w, 15.0, "x-" if sx > 0 else "x+", words, FRAME, "#ffe03a", d=0.6)
    for s in (-1, 1):
        z = s * GLASS_Z
        box(b, -hx, hx, 0.0, FRAME_H, z, z + s * 2.0, "#d8fbff", material="glass", alpha=0.07)
        # its top edge, where the light catches
        box(b, -hx, hx, FRAME_H, FRAME_H + 1.1, s * (GLASS_Z - 0.4), s * (GLASS_Z + 2.4), "#c8fff4", collide=False)
        box(b, -hx, hx, 0.0, 3.0, s * (GLASS_Z + 2.0), s * (hz + m), FRAME)
        for x in (-200.0, 40.0, 210.0) if s > 0 else (-230.0, -60.0, 150.0):
            sticker(b, x, 34.0, z, 70.0, 56.0, "z-" if s > 0 else "z+", "antfarm_sheen")
    # printed on the outside, so back to front from in here (and one of
    # them somebody has stuck on upside down)
    sticker(b, -118.0, 42.0, GLASS_Z, 44.0, 22.0, "z-", "antfarm_logo")
    sticker(b, 128.0, 44.0, GLASS_Z, 30.0, 20.0, "z-", "antfarm_shake")
    sticker(b, -150.0, 42.0, -GLASS_Z, 34.0, 26.0, "z+", "antfarm_steps")
    sticker(b, 210.0, 46.0, -GLASS_Z, 20.0, 14.0, "z+", "antfarm_price")


# =============================================================== the bedroom
def _papered(b, x, y, z, w, hgt, facing, colour) -> None:
    """A length of wallpapered wall, its face on (``x``, ``z``)."""
    ox, oz = OUT[facing]
    panel(b, x - ox * 4.0, y, z - oz * 4.0, w, hgt, facing, colour, decal="antfarm_wallpaper", d=4.0)


def _bedroom(b) -> None:
    """Outside: the desk and what is on it, and the rest of the room going
    away into the dark, wall to wall, so there is no edge of the world
    anywhere -- only bedtime."""
    far = {"collide": False}
    wall, wall2 = "#4650a6", "#3f489a"
    zn, zs, xw, yf, yc = 520.0, -345.0, 610.0, -190.0, 330.0
    box(b, -xw, xw, yf - 4.0, yf, zs, zn, "#5e4490", **far)
    box(b, -xw, xw, yc, yc + 4.0, zs, zn, "#23265a", **far)
    for i in range(10):
        for j in range(4):
            x, y = -xw + 122.0 * (i + 0.5), yf + 130.0 * (j + 0.5)
            c = wall if (i + j) % 2 else wall2
            _papered(b, x, y, zn, 122.0, 130.0, "z-", c)
            _papered(b, x, y, zs, 122.0, 130.0, "z+", c)
    for i in range(7):
        for j in range(4):
            z, y = zs + (zn - zs) / 7.0 * (i + 0.5), yf + 130.0 * (j + 0.5)
            for sx in (-1, 1):
                _papered(b, sx * xw, y, z, (zn - zs) / 7.0, 130.0, "x-" if sx > 0 else "x+",
                         wall if (i + j) % 2 else wall2)
    # stars stuck on the ceiling, the sort that glow
    rng = random.Random(0x57A2)
    for _ in range(46):
        s = rng.uniform(9.0, 20.0)
        b.add("star", [rng.uniform(-540.0, 540.0), yc - 0.6, rng.uniform(-320.0, 490.0)], [s, s, 1.0],
              "#c8ffb0", r=[math.pi / 2.0, rng.uniform(0.0, 6.0), 0.0], material="neon", collide=False)
    # ---- the desk, in planks, cut round the farm
    top, thick = -6.0, 14.0
    planks = ("#b07040", "#a86838", "#b87848")
    k = 0
    for z0, z1 in ((zs, -306.0), (-306.0, -268.0), (-268.0, -231.0), (231.0, 252.0)):
        box(b, -480.0, 480.0, top - thick, top, z0, z1, planks[k % 3], decal="antfarm_wood", **far)["dw"] = 1
        k += 1
    for i in range(12):
        z0, z1 = -231.0 + 38.5 * i, -231.0 + 38.5 * (i + 1)
        for sx in (-1, 1):
            box(b, sx * 316.0, sx * 480.0, top - thick, top, z0, z1, planks[(i + (sx > 0)) % 3], decal="antfarm_wood",
                **far)["dw"] = 1
    _desk_things(b, top)
    _room_things(b, yf, zn, zs, xw)


def _desk_things(b, y) -> None:
    far = {"collide": False}
    # the lamp the light comes from: base, two arms, the shade
    lx, ly, lz = LAMP_HEAD
    b.cyl([262.0, y + 5.0, -296.0], [74.0, 10.0, 74.0], "#e03a3a", **far)
    rod(b, [262.0, y + 6.0, -296.0], [372.0, 188.0, -322.0], 9.0, "#e8ecf2")
    b.sphere([372.0, 188.0, -322.0], [18.0, 18.0, 18.0], "#e03a3a", r=[0.3, 0.0, 0.0], **far)
    rod(b, [372.0, 188.0, -322.0], [lx + 16.0, ly + 14.0, lz - 8.0], 9.0, "#e8ecf2")
    tilt = [0.30, 0.0, 0.18]
    b.cone([lx + 6.0, ly + 14.0, lz - 4.0], [104.0, 62.0, 104.0], "#e03a3a", r=tilt, **far)
    b.cyl([lx, ly + 2.0, lz + 2.0], [58.0, 6.0, 58.0], "#f4f4f8", **far)
    b.sphere([lx, ly - 14.0, lz + 2.0], [54.0, 34.0, 54.0], "#fff6c8", material="neon", **far)
    # the goldfish
    gx, gz = -196.0, -288.0
    b.sphere([gx, y + 46.0, gz], [104.0, 92.0, 104.0], "#c8f4ff", material="glass", alpha=0.18, **far)
    b.sphere([gx, y + 42.0, gz], [96.0, 78.0, 96.0], "#4ac8ff", material="glass", alpha=0.28, **far)
    b.add("ring", [gx, y + 89.0, gz], [66.0, 7.0, 66.0], "#e8fbff", material="glass", alpha=0.6, **far)
    b.cyl([gx, y + 5.0, gz], [58.0, 8.0, 58.0], "#ffb84a", **far)
    b.box([gx + 14.0, y + 18.0, gz - 6.0], [16.0, 20.0, 14.0], "#e87a9a", **far)
    b.box([gx + 14.0, y + 31.0, gz - 6.0], [9.0, 8.0, 9.0], "#e87a9a", **far)
    for dx, hg in ((-16.0, 34.0), (-20.0, 24.0), (-12.0, 28.0)):
        b.box([gx + dx, y + 8.0 + hg / 2.0, gz + 6.0], [2.4, hg, 5.0], "#3ad06a", **far)
    b.rig("antfarm_goldfish", gx, y + 40.0, gz, r=30.0)
    # the alarm clock: the time it says is the time that is left
    cx, cz = -330.0, -272.0
    b.box([cx, y + 26.0, cz], [96.0, 46.0, 34.0], "#2a2a3a", **far)
    b.box([cx, y + 51.0, cz], [70.0, 5.0, 24.0], "#ff5a5a", **far)
    box(b, cx - 42.0, cx + 42.0, y + 10.0, y + 42.0, cz + 17.0, cz + 17.4, "#160c14", **far)
    b.rig("antfarm_clock", cx, y + 26.0, cz + 17.9)
    # pencils in a pot, a jar of sweets, the snow globe from another map
    px, pz = 176.0, -300.0
    b.cyl([px, y + 26.0, pz], [44.0, 52.0, 44.0], "#3a8ae0", decal="antfarm_thread", **far)["dw"] = 1
    for k, c in enumerate(("#ffd23a", "#ff5a8a", "#4ad06a", "#ff8a2a", "#b46aff")):
        a = k * 1.26
        rod(b, [px + math.cos(a) * 8.0, y + 20.0, pz + math.sin(a) * 8.0],
            [px + math.cos(a) * 26.0, y + 104.0 + 8.0 * (k % 3), pz + math.sin(a) * 18.0], 7.0, c)
    gx, gz = 420.0, -236.0
    b.cyl([gx, y + 8.0, gz], [70.0, 16.0, 70.0], "#7a2e22", **far)
    b.sphere([gx, y + 50.0, gz], [80.0, 80.0, 80.0], "#d8f4ff", material="glass", alpha=0.25, **far)
    b.add("hemi", [gx, y + 24.0, gz], [66.0, 18.0, 66.0], WHITE, **far)
    b.box([gx, y + 40.0, gz], [12.0, 20.0, 12.0], "#f2ead8", **far)
    b.cone([gx, y + 56.0, gz], [15.0, 14.0, 15.0], "#b83a3a", **far)
    for dx in (-18.0, 18.0):
        b.cone([gx + dx, y + 38.0, gz + 6.0], [12.0, 22.0, 12.0], "#2a6a3a", **far)
    b.rig("antfarm_globe", gx, y + 50.0, gz, r=34.0)
    # west: cereal, a mug of cocoa, comics.  East: lava lamp, juice, the box
    # they all came in
    b.box([-404.0, y + 100.0, 96.0], [44.0, 200.0, 132.0], "#ff8a2a", **far)
    panel(b, -382.0, y + 100.0, 96.0, 128.0, 194.0, "x+", "#ff8a2a", decal="antfarm_cereal", d=0.6)
    b.cyl([-392.0, y + 34.0, -74.0], [64.0, 68.0, 64.0], "#4ac8c0", **far)
    b.add("torus", [-392.0, y + 34.0, -112.0], [40.0, 10.0, 40.0], "#4ac8c0", r=[0.0, 0.0, math.pi / 2.0], **far)
    b.cyl([-392.0, y + 68.6, -74.0], [56.0, 1.2, 56.0], "#6a3a24", **far)
    b.rig("antfarm_steam", -392.0, y + 70.0, -74.0)
    for k, c in enumerate(("#e8483a", "#3a8ae0", "#ffd23a", "#8a5ae0", "#4ad06a", "#ff8ab8")):
        b.box([-404.0 + (k % 3) * 5.0, y + 5.0 + 10.0 * k, 206.0 - (k % 2) * 6.0], [96.0, 10.0, 70.0], c, **far)
    b.box([-402.0, y + 78.0, 204.0], [54.0, 36.0, 40.0], "#f8f6ee", decal="antfarm_die", **far)["dw"] = 1
    b.cone([404.0, y + 16.0, 110.0], [62.0, 40.0, 62.0], "#d8dce4", r=[math.pi, 0.0, 0.0], material="metal", **far)
    b.cyl([404.0, y + 2.0, 110.0], [54.0, 4.0, 54.0], "#d8dce4", material="metal", **far)
    b.cyl([404.0, y + 92.0, 110.0], [50.0, 116.0, 50.0], "#ff7ae0", material="glass", alpha=0.34, **far)
    b.cone([404.0, y + 162.0, 110.0], [40.0, 28.0, 40.0], "#d8dce4", material="metal", **far)
    b.rig("antfarm_lava", 404.0, y + 36.0, 110.0, h=108.0, r=21.0)
    b.box([396.0, y + 78.0, -40.0], [48.0, 156.0, 62.0], "#7ad84a", **far)
    panel(b, 372.0, y + 78.0, -40.0, 60.0, 150.0, "x-", "#7ad84a", decal="antfarm_juice", d=0.6)
    rod(b, [400.0, y + 150.0, -40.0], [392.0, y + 212.0, -28.0], 5.0, "#ffffff")
    b.box([392.0, y + 48.0, -146.0], [96.0, 96.0, 110.0], "#d8a468", **far)
    panel(b, 344.0, y + 48.0, -146.0, 106.0, 92.0, "x-", "#d8a468", decal="antfarm_parcel", d=0.6)
    rod(b, [344.0, y + 96.0, -146.0], [322.0, y + 132.0, -146.0], 3.0, "#c8945a")


def _room_things(b, yf, zn, zs, xw) -> None:
    far = {"collide": False}
    # ---- north, behind the child: the window and the moon in it
    wx, wy = -120.0, 150.0
    panel(b, wx, wy, zn, 150.0, 158.0, "z-", WHITE, d=5.0)
    panel(b, wx, wy, zn - 5.0, 134.0, 142.0, "z-", "#1c2a6a", decal="antfarm_night", d=0.6, material="neon")
    box(b, wx - 1.6, wx + 1.6, wy - 71.0, wy + 71.0, zn - 8.0, zn - 5.6, WHITE, **far)
    box(b, wx - 67.0, wx + 67.0, wy - 1.6, wy + 1.6, zn - 8.2, zn - 5.6, WHITE, **far)
    box(b, wx - 120.0, wx + 120.0, wy + 88.0, wy + 94.0, zn - 13.0, zn - 9.0, "#e8c86a", **far)
    for s in (-1, 1):
        for k in range(4):
            x = wx + s * (74.0 + 11.0 * k)
            box(b, x - 6.0, x + 6.0, wy - 110.0 + (k % 2), wy + 90.0 - (k % 2), zn - 15.0 + (k % 2) * 4.0, zn - 8.0 + (k % 2) * 3.0,
                "#e85a7a" if k % 2 else "#d84a6e", **far)
    # the loft bed, the covers thrown back: whoever sleeps here is not in it
    x0, x1, z0, z1 = -590.0, -266.0, 356.0, zn - 1.0
    for x in (x0 + 6.0, x1 - 6.0):
        for z in (z0 + 6.0, z1 - 6.0):
            box(b, x - 6.0, x + 6.0, yf, 92.0, z - 6.0, z + 6.0, "#f4f4f8", **far)
    box(b, x0 + 1.0, x1 - 1.0, 14.0, 26.0, z0 + 1.0, z1 - 1.0, "#e8ecf4", **far)
    box(b, x0 + 6.0, x1 - 6.0, 26.0, 46.0, z0 + 4.0, z1 - 4.0, "#f8f8ff", **far)
    box(b, x0 + 90.0, x1 - 8.0, 44.0, 56.0, z0 + 1.0, z1 - 6.0, "#3a5ae0", decal="antfarm_duvet", **far)["dw"] = 1
    box(b, x0 + 60.0, x0 + 116.0, 50.0, 64.0, z0 + 10.0, z1 - 20.0, "#5a7af0", **far)
    box(b, x0 + 14.0, x0 + 64.0, 46.0, 62.0, z0 + 26.0, z1 - 26.0, WHITE, **far)
    box(b, x0 + 1.0, x1 - 1.0, 66.0, 72.0, z0 + 1.0, z0 + 6.0, "#f4f4f8", **far)
    for k in range(9):
        bx = x0 + 22.0 + 34.0 * k
        box(b, bx - 3.0, bx + 3.0, 72.0, 78.0, z0 + 0.6, z0 + 6.0, SPRINKLES[k % 6], material="neon", **far)
    # the bear who is supposed to be asleep as well
    tx, tz = x1 - 60.0, z0 + 52.0
    for w, y0, y1, d in ((44.0, 56.0, 92.0, 34.0), (38.0, 92.0, 122.0, 32.0)):
        b.box([tx, (y0 + y1) / 2.0, tz], [w, y1 - y0, d], "#c08040", **far)
    for s in (-1, 1):
        b.box([tx + s * 15.0, 124.0, tz], [12.0, 12.0, 8.0], "#c08040", **far)
        b.box([tx + s * 26.0, 78.0, tz - 11.0], [12.0, 26.0, 14.0], "#b07434", **far)
        b.box([tx + s * 14.0, 62.0, tz - 26.0], [15.0, 14.0, 30.0], "#b07434", **far)
        b.box([tx + s * 8.0, 112.0, tz - 16.4], [5.0, 6.0, 2.0], "#1a1a22", **far)
    b.box([tx, 102.0, tz - 19.0], [16.0, 12.0, 8.0], "#e8c090", **far)
    b.box([tx, 105.0, tz - 23.4], [7.0, 5.0, 2.0], "#2a1a1a", **far)
    # the door, the crack of light and who comes to it (a rig), posters
    b.rig("antfarm_door", 356.0, yf, zn, w=124.0, h=330.0)
    panel(b, 356.0, yf + 172.0, zn, 148.0, 344.0, "z-", WHITE, d=3.0)
    panel(b, 82.0, 176.0, zn, 92.0, 124.0, "z-", WHITE, decal="antfarm_rocket", d=2.0)
    panel(b, 196.0, 150.0, zn, 96.0, 72.0, "z-", WHITE, decal="antfarm_dino", d=2.0)
    panel(b, 194.0, 232.0, zn, 74.0, 54.0, "z-", WHITE, decal="antfarm_drawing1", d=2.0)
    box(b, 462.0, 600.0, 118.0, 126.0, zn - 40.0, zn, WOOD, **far)
    for k, (w, hg, c) in enumerate(((16.0, 60.0, "#e8483a"), (14.0, 70.0, "#3a8ae0"), (18.0, 54.0, "#ffd23a"), (12.0, 66.0, "#4ad06a"),
                                    (16.0, 58.0, "#b46aff"))):
        box(b, 470.0 + 19.0 * k, 470.0 + 19.0 * k + w, 126.0, 126.0 + hg, zn - 34.0, zn - 6.0, c, **far)
    b.cyl([574.0, 146.0, zn - 20.0], [26.0, 40.0, 26.0], GOLD, material="metal", **far)
    # ---- south, over the desk: drawings, a shelf, the notice
    for x, y, w, hg, deco in ((-20.0, 150.0, 84.0, 62.0, "antfarm_drawing2"), (84.0, 176.0, 74.0, 90.0, "antfarm_drawing1"),
                              (-116.0, 170.0, 72.0, 88.0, "antfarm_drawing3")):
        panel(b, x, y, zs, w, hg, "z+", WHITE, decal=deco, d=1.4)
        b.sphere([x, y + hg / 2.0 - 5.0, zs + 2.4], [6.0, 6.0, 4.0], "#ff5a5a", **far)
    box(b, -470.0, -200.0, 160.0, 168.0, zs, zs + 44.0, WOOD, **far)
    for k in range(9):
        w = 13.0 + (k * 7) % 6
        hg = 56.0 + (k * 13) % 26
        box(b, -462.0 + 20.0 * k, -462.0 + 20.0 * k + w, 168.0, 168.0 + hg, zs + 4.0, zs + 38.0,
            ("#e8483a", "#3a8ae0", "#ffd23a", "#4ad06a", "#b46aff", "#ff8ab8")[k % 6], **far)
    b.sphere([-244.0, 204.0, zs + 24.0], [60.0, 60.0, 60.0], "#3a9ae8", decal="antfarm_earth", **far)["dw"] = 1
    b.cyl([-244.0, 171.0, zs + 24.0], [34.0, 6.0, 34.0], GOLD, material="metal", **far)
    # the night light by the skirting: a moon that snores
    b.rig("antfarm_nightlight", 480.0, 150.0, zs + 30.0)
    box(b, 440.0, 520.0, 112.0, 120.0, zs, zs + 44.0, WOOD, **far)
    # ---- the ends: a wardrobe, a height chart; a bookcase
    box(b, xw - 70.0, xw, yf, 250.0, -60.0, 170.0, "#6e4684", **far)
    for z0_, z1_ in ((-56.0, 53.0), (57.0, 166.0)):
        box(b, xw - 73.0, xw - 70.0, yf + 12.0, 240.0, z0_, z1_, "#84589c", **far)
    for z in (46.0, 64.0):
        b.sphere([xw - 76.0, 40.0, z], [8.0, 8.0, 8.0], GOLD, **far)
    panel(b, xw, 60.0, 250.0, 60.0, 340.0, "x-", WHITE, decal="antfarm_height", d=1.6)
    box(b, -xw, -xw + 54.0, yf, 240.0, -190.0, 60.0, "#c88a50", **far)
    rng = random.Random(0xB00C)
    for j in range(5):
        y0 = yf + 14.0 + 84.0 * j
        box(b, -xw + 54.0, -xw + 56.0, y0, y0 + 72.0, -182.0, 52.0, "#6a4426", **far)
        z = -178.0
        while z < 40.0:
            w, hg = rng.uniform(9.0, 18.0), rng.uniform(44.0, 68.0)
            box(b, -xw + 56.0, -xw + 62.0, y0, y0 + hg, z, z + w, rng.choice(SPRINKLES + ("#f4f0e0", "#3a6ab8", "#c83a3a")), **far)
            z += w + rng.choice((0.6, 0.6, 0.6, 12.0))


# ===================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Queen's Hall", 64.0)
    b.captures_to_win = kit.NEW_CAPTURES
    b.intro = ["The Ant Farm -- somebody is up past bedtime with a torch, and it is pointed at whoever has a flag.",
               "Muster beside the Queen. The flags are on the toys buried in the two nests; carry one and you leave "
               "a scent behind you that glows, and the soldiers follow it.",
               "The drain under it all comes up at the back of the museum, a dozen steps from the flag."]
    b.extra.update({"accent": "#4ff0e0", "weather": "motes"})
    g, d = _dig(), _dig_drain()
    holes = [h.r(*q) for h in halves(b) for q in (FUNGUS_DOWN, RIFT_DOWN, MUSEUM_DOWN, PLUGHOLE, DIG_PIT)]
    kit.ground(b, GROUND, soil="#2a7a8a", holes=holes, material="")
    # the drain: its floor of sand, its skin of gel
    for i0, i1, j0, j1 in rects({(i, j) for i, j, k in d.dug if k == 0}):
        for _sx, a, c in both(i0 * CS, i1 * CS):
            box(b, a, c, D_FLOOR - 1.0, D_FLOOR, j0 * CS, j1 * CS, SAND)
    _lay_gel(b, d, 11)
    _floors(b, d, 0)
    _drain_roof(b, d)
    # the farm above it
    _terrain(b, g)
    _lay_gel(b, g, 7)
    _floors(b, g, 0, holes=(FUNGUS_DOWN, MUSEUM_DOWN))
    _floors(b, g, 4)
    _lid(b, g)
    _lid_rim(b, g, gaps=((98.0, 122.0, 49.0, 63.0), (182.0, 194.0, 49.0, 63.0), (98.0, 122.0, -64.0, -48.0),
                         (180.0, 202.0, -64.0, -48.0), (-1.0, 22.0, -26.0, 26.0), (90.0, 106.0, 58.0, 90.0),
                         (256.0, 296.0, 46.0, 62.0), (256.0, 296.0, -62.0, -46.0)))
    _hall(b)
    _loggia(b)
    _exchange(b)
    _pool(b)
    _drain(b, d)
    _sill(b, g)
    for h in halves(b):
        _nursery(h)
        _hatchery(h)
        _granary(h)
        _garden(h)
        _arch(h)
        _matchbox(h)
        _dominoes(h)
        _pyramid(h)
        _dig_site(h)
        _monument(h)
        _rift(h, g)
        _nest(h)
        _museum(h)
        _barracks(h)
        _nest_lids(h)
        _pencil(h)
        _scatter(h)
    _farm(b)
    _frame(b)
    _bedroom(b)
    _life(b, g)
    _landmarks(b)


def _drain_roof(b, d: Gel) -> None:
    """A skin of gel over the drain's roof as well, in the colour of what is
    under it, so that there is light whichever way you look."""
    by: Dict[str, set] = {}
    for (i, j, k), tint in d.dug.items():
        if k == len(d.bands) - 2:
            by.setdefault(tint, set()).add((i, j))
    for tint, cells in sorted(by.items()):
        for n, (i0, i1, j0, j1) in enumerate(rects(cells, 6)):
            for sx, a, c in both(i0 * CS, i1 * CS):
                ramp = NESTS["red" if sx < 0 else "blue"] if tint == "nest" else GEL[tint]
                wrapped(box(b, a, c, -6.12, -6.0, j0 * CS, j1 * CS, shade(ramp[2 + n % 2], 0.9), collide=False,
                            material="neon", decal="antfarm_gel%d" % (n % 3)))


def _pencil(h: Half) -> None:
    """A pencil from the nest's north gallery to the sill, on a reel of
    thread: the high way round the outside."""
    b = h.b
    y0, y1 = UP - 6.0, UP
    hbox(h, 239.0, 249.0, y0, y1, 104.0, 182.0, "#ffd02a", studs=True)
    hbox(h, 236.8, 251.2, y0 + 1.6, y1 - 1.6, 104.0, 182.0, "#f2b81e")
    hbox(h, 239.0, 249.0, y0, y1, 182.0, 187.0, "#c8ccd4", material="metal")
    hbox(h, 239.0, 249.0, y0, y1, 187.0, 188.0, "#ff7a9a")
    lo = max(0.0, ground_height(244.0, 146.0))
    spool(h, 244.0, 146.0, lo, 8.0, y0 - lo, "#e83a6a" if h.sx < 0 else "#3a7ae8")
    panel(b, h.x(251.2 if h.sx > 0 else 236.8), y0 + 3.0, 140.0, 40.0, 2.4, "x+" if h.sx > 0 else "x+", "#f2b81e",
          decal=text("PROPERTY OF THE BIG ONE  HB", 40.0, 2.4, "#f2b81e", "#1a4a2a"), d=0.1)


def _scatter(h: Half) -> None:
    """What the child has dropped in, or the ants have dragged home: cover
    down the canyons, every one of it lunch or lost."""
    b = h.b

    def low(x, z):
        return max(0.0, ground_height(x, z))
    # north
    log(h, 74.0, low(74.0, 146.0), 146.0, 30.0, 5.0, "z", "#ff4a6a", decal="antfarm_crayon")
    jelly_bean(h, 122.0, 122.0, low(122.0, 122.0), "#3ac8ff", "x")
    jelly_bean(h, 116.0, 176.0, low(116.0, 176.0), "#ff8a2a", "z")
    die(h, 196.0, 134.0, low(196.0, 134.0), 7.0)
    log(h, 206.0, low(206.0, 116.0), 116.0, 26.0, 5.0, "x", "#4ad06a", decal="antfarm_crayon")
    popcorn(h, 190.0, 176.0, low(190.0, 176.0), 1.4, 0)
    popcorn(h, 232.0, 178.0, low(232.0, 178.0), 1.1, 1)
    # south
    jelly_bean(h, 60.0, -112.0, 0.0, "#ffd23a", "x")
    jelly_bean(h, 114.0, -112.0, low(114.0, -112.0), "#ff5a8a", "x")
    popcorn(h, 128.0, -188.0, low(128.0, -188.0), 1.3, 2)
    log(h, 282.0, low(282.0, -118.0), -118.0, 28.0, 5.0, "x", "#b46aff", decal="antfarm_crayon")
    kernel(h, 192.0, -178.0, low(192.0, -178.0), 1.5)
    kernel(h, 199.0, -182.0, low(199.0, -182.0), 1.2)
    seed_boat(h, 274.0, -186.0, low(274.0, -186.0), "x", 1.0)
    for x, z in ((52.0, -200.0 + 2.0), (110.0, -198.0), (160.0, -198.0), (208.0, -198.0), (250.0, -198.0)):
        h.box(x, low(x, z) + 1.1, z, 3.6, 2.2, 2.6, "#8ae0d0", studs=True)
    # stepping stones over the overflow
    for x in (70.0, 136.0, 204.0, 262.0):
        hbox(h, x - 2.6, x + 2.6, 0.0, 1.8, STREAM_Z[0] + 1.0, STREAM_Z[1] - 1.0, WHITE, studs=True)
    rng = random.Random(0xA17)
    for k in range(26):
        x, z = rng.uniform(62.0, 292.0), rng.choice((rng.uniform(108.0, 180.0), rng.uniform(-190.0, -108.0)))
        if any(x0 - 4 <= x <= x1 + 4 and z0 - 4 <= z <= z1 + 4 for x0, x1, z0, z1, _v in FLAT):
            continue
        sprinkle(h, x, z, low(x, z), rng.choice(SPRINKLES), rng.choice("xz"))


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the Queen's Hall"), (0, 154, "the Crumb Exchange"), (0, -156, "the dropper pool"),
                       (0, 100, "the loggia"), (0, 66, "the plastic barn"), (0, -72, "the windmill")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        for x, z, name in ((80, 0, "the %s nursery" % team), (262, 0, "the %s nest" % team)):
            b.landmark(sx * float(x), float(z), name)
        for x, z, name in ((74, 68, "the granary"), (74, -68, "the fungus garden"), (152, 0, "the leaf bridge"),
                           (152, 68, "the war room"), (152, -80, "the penny"), (152, 150, "the matchbox"),
                           (152, -150, "the dominoes"), (88, -152, "the sugar pyramid"), (274, 150, "the dig"),
                           (236, -152, "the monument"), (252, 68, "the museum"), (252, -68, "the barracks"),
                           (244, 140, "the pencil"), (236, 200, "the sill")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-176.0, 58.0, -196.0, -40.0, 14.0, 20.0)
    b.camera(-150.0, 9.0, 60.0, -150.0, 17.0, -60.0)
    b.camera(0.0, 24.0, 46.0, 0.0, 12.0, -20.0)
    b.camera(150.0, 62.0, -60.0, 60.0, 34.0, 120.0)
    b.camera(206.0, 40.0, -40.0, 270.0, 10.0, 10.0)


# ===================================================================== life
def _faces(g: Gel):
    """Flat stretches of cliff at least twenty wide and sheer from twelve up
    to the lid: (which way they face, the plane, from, to), for the half with
    x positive."""
    bands = range(3, 8)
    out = []

    def stands(i, j):
        return i >= 0 and all((i, j, k) in g.cells for k in bands)

    def clear(i, j):
        return all((i, j, k) not in g.cells for k in bands)
    for face, di, dj in (("x+", 1, 0), ("x-", -1, 0), ("z+", 0, 1), ("z-", 0, -1)):
        found: Dict[int, List[int]] = {}
        for i in range(g.nx):
            for j in range(-g.nz + 1, g.nz - 1):
                if stands(i, j) and (i + di, j + dj, 3) not in g.was and clear(i + di, j + dj):
                    found.setdefault(i if di else j, []).append(j if di else i)
        for at, run in sorted(found.items()):
            run.sort()
            start = run[0]
            for a, c in zip(run, run[1:] + [None]):
                if c != a + 1:
                    if a + 1 - start >= 5:
                        plane = (at + (1 if di + dj > 0 else 0)) * CS
                        out.append((face, plane, start * CS, (a + 1) * CS))
                    start = c
    return out


def _life(b: kit.RelayArea, g: Gel) -> None:
    """Everything on the farm that moves: the columns, the Queen and her
    household, the works, the herd, the child and the cat, and what the war
    leaves behind it."""
    tops = Tops(b)

    def way(h: Half, points, y):
        return [b.at(*p) for p in tops.walk([(h.x(x), z) for x, z in points], y)]

    def march(h: Half, points, y, **kw):
        kw.setdefault("tone", h.team)
        w = way(h, points + [points[0]], y)[:-1]
        b.rig("antfarm_march", 0.0, 0.0, 0.0, way=w, **kw)
    b.rig("antfarm_tapping", 0.0, 20.0, 0.0)
    b.rig("antfarm_sprinkles", 0.0, 20.0, 0.0)
    b.rig("antfarm_scent", 0.0, 0.0, 0.0)
    # ---- the hall
    b.rig("antfarm_queen", 0.0, 3.5, 0.0)
    b.rig("light_shaft", 0.0, 34.0, 0.0, w=26.0, d=34.0, h=33.0)
    # ---- the middle of the map
    dealers = []
    for h in halves(b):
        dealers += [{"p": b.at(h.x(x), 0.0, z), "yaw": yaw} for x, z, yaw in (
            (14.0, 151.0, math.pi), (21.0, 157.0, 0.0), (34.6, 156.0, -h.yaw_in), (40.0, 131.0, h.yaw_in))]
    b.rig("antfarm_dealers", 0.0, 0.0, 154.0, dealers=dealers)
    b.rig("antfarm_audience", 0.0, UP + 2.0, 91.0, seats=[b.at(sx * x, UP + 1.4, 89.4) for x in (19.4, 26.0, 39.0, 44.6)
                                                         for sx in (-1, 1)])
    b.rig("antfarm_scales", 0.0, 8.9, 154.0)
    b.rig("antfarm_drop", POOL[0], 35.4, POOL[1], water=1.4)
    b.rig("antfarm_glints", POOL[0], 1.44, POOL[1], rect=[POOL[0] - 34.0 + b.ox, POOL[0] + 34.0 + b.ox,
                                                         POOL[1] - 34.0 + b.oz, POOL[1] + 34.0 + b.oz], round=33.0, n=60)
    b.rig("antfarm_lifeguard", 0.0, 9.7, -118.4, yaw=math.pi)
    b.rig("antfarm_vane", 0.0, LID + 21.8, 67.0)
    b.rig("antfarm_honeypots", 0.0, -6.0, 0.0, spots=[b.at(s * x, -6.0, z) for s in (-1, 1) for x, z in (
        (11.0, 21.0), (20.0, 14.0), (20.0, 29.0), (30.0, 21.0), (11.0, -21.0), (20.0, -14.0), (20.0, -29.0), (29.0, -18.0))])
    # ---- outside
    b.rig("antfarm_child", 0.0, -171.0, 344.0, oz=b.oz)
    b.rig("antfarm_cat", 56.0, -6.0, -292.0, oz=b.oz)
    b.rig("antfarm_moth", LAMP_HEAD[0], LAMP_HEAD[1] - 16.0, LAMP_HEAD[2] + 2.0)
    faces = _faces(g)
    for h in halves(b):
        _life_half(b, g, h, march, faces)


def _life_half(b, g: Gel, h: Half, march, faces) -> None:
    s = h.sx
    inn, outw = h.yaw_in, h.yaw_out
    # nurses: from under the Queen's tail to the cots, and back past her side
    march(h, [(3.0, -45.0), (16.0, -49.0), (35.0, -44.0), (35.0, -12.0), (40.0, -3.4), (62.0, -3.4), (78.0, -11.6),
              (93.0, -11.6), (93.0, -6.0), (64.0, 3.4), (38.0, 3.4), (26.0, -4.0), (18.4, -10.0), (18.4, -38.0),
              (10.0, -44.6)], 3.0, n=4, v=6.0, load="egg", full=[0.0, 0.47], tone="black", s=0.86, seed=1.0 + s)
    # leaf-cutters: off the leaf, through the hatchery, to the garden's beds
    march(h, [(160.0, 3.8), (106.0, 3.6), (92.0, 0.0), (86.4, -10.0), (86.4, -38.0), (95.6, -50.0), (95.6, -70.0),
              (91.6, -70.0), (91.6, -50.0), (81.4, -38.0), (81.4, -8.0), (90.0, -5.0), (106.0, -3.6), (160.0, -3.8)],
          22.0, n=16, v=6.4, load="leaf", full=[0.0, 0.5], s=0.84, seed=2.0)
    # crumbs: from the exchange's side door to the granary
    march(h, [(60.0, 135.0), (69.0, 127.0), (73.6, 118.0), (73.6, 90.0), (71.4, 84.0), (71.4, 64.0), (68.2, 64.0),
              (68.2, 84.0), (69.6, 90.0), (69.6, 120.0), (62.0, 129.0)], 3.0, n=10, v=6.6, load="crumb",
          full=[0.0, 0.46], s=0.84, seed=3.0)
    # sugar, up the pyramid's outer face
    march(h, [(129.0, -139.0), (96.0, -142.0), (95.6, -158.0), (129.0, -165.0), (133.0, -152.0)], 8.0, n=9, v=5.6,
          load="sugar", full=[0.0, 0.4], s=0.86, seed=4.0)
    # the drain's commuters, keeping to the right
    march(h, [(54.0, 4.8), (262.0, 4.8), (262.0, -4.8), (54.0, -4.8)], -18.0, n=17, v=8.0, load="mixed",
          full=[0.0, 1.0], s=0.84, seed=5.0)
    # carrots in to the barn
    march(h, [(70.0, 9.6), (47.0, 9.6), (41.4, 14.0), (41.4, 62.0), (34.0, 64.4), (8.0, 64.4), (8.0, 67.6), (36.0, 67.8),
              (45.0, 62.0), (45.0, 15.0), (50.0, 13.6), (70.0, 13.6)], LID + 2.0, n=8, v=6.0, load="carrot", full=[0.0, 0.46],
          s=0.86, seed=6.0)
    # to the beach, with everything
    march(h, [(9.4, -98.0), (12.0, -116.0), (32.0, -121.0), (43.6, -137.0), (47.4, -150.0), (49.0, -138.0),
              (37.0, -117.0), (13.8, -111.0), (13.0, -98.0)], 3.0, n=6, v=5.0, load="brolly", full=[0.0, 0.46],
          s=0.84, seed=7.0, tone="gold")
    # a school party round the museum, the guide in front with the flag
    march(h, [(215.0, 60.6), (240.0, 60.0), (277.0, 60.6), (278.0, 75.0), (252.0, 75.4), (216.0, 75.4)], 3.0, n=8, v=3.2,
          gap=4.6, load="none", lead="flag", s=0.42, seed=8.0, tone="gold")
    # and on the cliffs, where there is nothing in the way
    for k, (face, plane, lo, hi) in enumerate(faces):
        lo, hi = lo + 3.0, hi - 3.0
        y0, y1 = 14.6, 29.4
        ring = [(lo, y0), (hi, y0), (hi, y1), (lo, y1)]
        if face[0] == "x":
            way = [b.at(h.x(plane), y, z) for z, y in ring]
            up = [s if face == "x+" else -s, 0.0, 0.0]
        else:
            way = [b.at(h.x(x), y, plane) for x, y in ring]
            up = [0.0, 0.0, 1.0 if face == "z+" else -1.0]
        length = 2.0 * (hi - lo + y1 - y0)
        b.rig("antfarm_march", 0.0, 0.0, 0.0, way=way, ups=[up] * 4, n=max(4, int(length / 13.0)), v=5.0 + k % 3,
              load="mixed" if k % 2 else "crumb", full=[0.0, 0.62], s=0.8, tone=h.team, seed=20.0 + k)
    # soldiers
    for x, y, z, yaw, seed in ((165.0, 0.0, 15.4, inn, 1.0), (165.0, 0.0, -15.4, inn, 2.0), (201.0, UP, 14.4, outw, 3.0),
                               (201.0, UP, -14.4, outw, 4.0), (11.4, PLATE, 40.0, 0.0, 5.0), (285.0, UP, 14.0, inn, 6.0),
                               (130.0, 0.0, -13.6, outw, 7.0)):
        b.rig("antfarm_guard", h.x(x), y, z, yaw=yaw, team=h.team, seed=seed + s, s=0.86, spear=True, drum=seed == 3.0)
    b.rig("antfarm_guard", h.x(279.0), PLATE, 57.6, yaw=inn, team=h.team, seed=9.0, s=0.8, nap=True, hat="peaked", tone="gold")
    b.rig("antfarm_guard", h.x(14.6), 0.0, 114.0, yaw=0.0, team=h.team, seed=11.0 + s, s=0.8, hat="bowler", tone="black")
    b.rig("antfarm_crossing", h.x(139.0), 0.0, -11.4, yaw=outw)
    # nursery, hatchery
    b.rig("antfarm_mobile", h.x(86.0), 12.0, 0.0, seed=1.0 + s)
    beds, yaws = [], []
    for side in (-1, 1):
        for x in (68.6, 73.4, 94.6, 99.4):
            beds.append(b.at(h.x(x), UP + 2.0, side * 19.0))
            yaws.append(round(math.pi, 4) if side > 0 else 0.0)
    b.rig("antfarm_grubs", h.x(84.0), UP, 0.0, beds=beds, yaws=yaws)
    b.rig("antfarm_reader", h.x(68.6), UP, 9.6, yaw=math.atan2(0.7 * s, 0.7), tone="gold")
    for x, z in ((22.0, 30.0), (22.0, -30.0)):
        b.rig("antfarm_dew", h.x(x), 28.0, z, seed=x + z, len=8.0)
    b.rig("antfarm_dew", h.x(38.0), 28.0, 93.0, seed=5.0, len=6.0, c="#c8fbff")
    # granary, garden, grotto
    b.rig("antfarm_hoist", h.x(74.0), 27.8, 71.0, h=26.4)
    b.rig("antfarm_pop", h.x(66.0), UP, 88.4, seed=s * 2.0 + 3.0)
    b.rig("antfarm_spores", h.x(76.0), PLATE, -66.0, half=[24.0, 28.0], h=27.0, n=54)
    b.rig("antfarm_spores", h.x(40.0), PLATE, -80.0, half=[14.0, 18.0], h=13.0, n=26)
    for x, z, y, w, hg, c in ((62.0, -54.6, 8.4, 8.0, 7.6, "#ffb8f4"), (74.0, -72.0, 9.4, 10.0, 8.6, "#d8a8ff"),
                              (28.6, -66.0, 8.6, 7.0, 7.8, "#ffb8f4"), (51.0, -94.6, 8.2, 8.0, 7.6, "#d8a8ff")):
        b.rig("antfarm_gills", h.x(x), y, z, w=w, h=hg, c=c, seed=x)
    # the works, the monument
    b.rig("antfarm_digger", h.x(268.0), -0.2, 150.2, yaw=inn, side=s, key=b.at(h.x(279.4), 0.4, 152.0))
    b.rig("antfarm_escapee", h.x(296.0), 0.0, 151.0, yaw=outw)
    cx, cz = MONUMENT
    b.rig("antfarm_crane", h.x(cx + 14.4), UP, cz + 6.6, yaw=math.atan2(-11.4 * s, -1.7), ground=4.0)
    # the pool's far shore, the stream
    b.rig("antfarm_bather", h.x(34.0), 2.1, -129.4, yaw=0.0, seed=1.0 + s, tone=h.team)
    b.rig("antfarm_bather", h.x(39.0), 2.1, -161.4, yaw=0.0, seed=4.0 + s, tone="gold")
    x0, x1 = h.xs(8.0, STREAM_X)
    b.rig("antfarm_glints", h.x(140.0), 1.44, -204.0, rect=[x0 + b.ox, x1 + b.ox, STREAM_Z[0] + 1.0 + b.oz, STREAM_Z[1] - 1.0 + b.oz],
          n=70, flow=5.0 * s)
    # the rift's war room, the barracks, the herd
    b.rig("antfarm_warroom", h.x(152.0), 2.9, 68.5, k=1.0 / 21.0, c=b.at(0.0, 0.0, 0.0),
          generals=[{"p": b.at(h.x(148.0), 0.0, 51.6), "yaw": 0.0}, {"p": b.at(h.x(156.0), 0.0, 85.6), "yaw": round(math.pi, 4)}])
    b.rig("antfarm_drill", h.x(236.0), PLATE, -72.0, yaw=inn, tone=h.team)
    ax0, ax1 = h.xs(37.0, 61.0)
    b.rig("antfarm_aphids", h.x(49.0), LID, -32.0, rect=[ax0 + b.ox, ax1 + b.ox, -41.0 + b.oz, -19.0 + b.oz], n=8)
    # bubbles, up the faces of the cliffs
    cols = []
    for z in list(range(-94, 98, 11)):
        for side, sign in ((1, 1.0), (-1, -1.0)):
            col = []
            for k in range(1, 8):
                x = g.rim(float(z), k, side)
                i = int(x / CS) - (1 if side > 0 else 0)
                if (i, int(math.floor(z / CS)), k) not in g.cells:
                    col = []
                    continue
                col += [b.at(h.x(x + sign * 0.3), BANDS[k] + 0.4, float(z)), b.at(h.x(x + sign * 0.3), BANDS[k + 1] - 0.4, float(z))]
            if len(col) >= 6:
                cols.append(col)
    b.rig("antfarm_bubbles", h.x(150.0), 16.0, 0.0, cols=cols, r=130.0)
