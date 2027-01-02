"""The Pop-Up Kingdom -- a flag war on the open pages of a giant pop-up book.

Somebody is reading it in bed, by lamplight, following the words with a
finger.  The left-hand page is Red's chapter, the Ember Kingdom, where a
paper dragon keeps the fire; the right-hand page is Blue's, the Frost Kingdom,
where a card owl keeps the snow.  "Too hot to hoot," said the owl, and they
have been fighting over the last line of the story ever since: that is where
each side's flag stands.  Everything is cut out of card, so every edge shows
its white core, the hills are contours of stacked sheets, and whatever is
hollow has pencil marks inside.

Both teams muster in the Castle in the Fold, white and gold and roofed in the
violet that red and blue ink make when they meet.  It stands on the book's
spine, and the page falls away from it in terraces.

Layout, as the reader sees it (they sit at +z, the lamp over their shoulder;
red to the west; mirrored about x = 0)::

    z -215 ....... the head of the page: card mountains, and THE WHEEL turning ......
    z -180   THE PICTURE STAGE   CARD MOUNTAINS   THE TEAR   pressed garden   DOG-EAR
    z -110   THE CAROUSEL BOOK   cut-out forest   (strata, down to the worm)
    z  -78   ====== the ribbon: castle tower - tall tale tree - PINWHEEL MILL (outpost) ==
    z    0   THE CASTLE (relay) - illuminated O - THE SHOUT (letters) - crease - LAIR (flag)
    z  +85   MUCH FOLDING        ERASER HILL      THE PRINT SHOP (outpost)
    z +150   THE VIOLET POOL ~~~~~~~~ the ink river ~~~~~~~~~~~~~~ THE INKWELL
    z +195   the library card    THE MARGIN (the quill writes the match)      DOG-EAR
    z +215 ....... the foot of the page: a finger follows whoever has a flag .......

Lanes: the shout (through the letters and the crease, in at the lair's front),
the ribbon (up in the wind, from the castle's roof to the lair's gallery), the
ink (wading, the islands, the ruler, the pencils, the inkwell and out through
the hole in the bottom of it), and the bookworm's burrow: from the vault under
the castle, through his reading room, out up the tear or the print shop's
cellar, or on to the hatch beside the flag.

The shapes that are not boxes -- flames, waves, firs, clouds, a row of roofs --
are stamped out of card by the map's own script
(static/js/worlds/blackout_relay/popup.js, ``cut``): the server knows them by
their size only and never lets one be solid, so whatever of them a body could
walk into has a plain box standing inside it (:func:`solid`).
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from . import kit
from .kit import Half, carve, halves, room_walls, slab

HALF = (300.0, 215.0)
SKY = {"top": "#dc9cc2", "horizon": "#38205f", "sun": [0.10, 0.78, 0.56],
       "clouds": 0.0, "tint": "#ffd49a"}
AMBIENT = "#fff0d2"
GROUND = "#f3e3c3"
FOG = 1000.0

Rect = Tuple[float, float, float, float]

# ------------------------------------------------------------------ palette
EDGE = "#fffaf0"            # the white core of every sheet of card
CREAM = "#f8ecd0"           # the book's own paper
CREAM_DARK = "#e6d3ac"
KRAFT = "#c49a6a"           # brown card
INK = "#33262a"             # the print
GOLD = "#f2bc3a"
GOLD_DARK = "#c98f22"
VIOLET = "#6a3fb0"          # where the red ink meets the blue
VIOLET_DARK = "#4a2a86"
CASTLE = "#fff4dc"
CASTLE_SHADE = "#f8e6c2"
PINK = "#ff8fa8"            # the eraser
TAPE = "#f4e08a"
WOOD = "#b98249"
WOOD_DARK = "#7d5230"
WOOD_PALE = "#e0b67a"
STEEL = "#c9d2de"
GLOW = "#ffe6a8"

# what each kingdom is printed in: the page, the contours from the lowest
# sheet up, and its own names for things
KINGDOM = {
    "red": {
        "page": "#fbdca6", "page2": "#f6cb88",
        "hill": ["#fbdca6", "#fbcb80", "#f9b356", "#f39338", "#e8702c", "#d65126",
                 "#bd3924", "#9d2a2a", "#7c2136", "#5c1c3c"],
        "castle": ["#fbdca6", "#f7ab52", "#fbbb62", "#fdc976", "#fed68c", "#ffe2a4",
                   "#ffecc0", "#fff3d6", "#fffaea"],
        "ink": "#c0202a", "ink2": "#ff5a4a", "ink_dark": "#7a1020",
        "main": "#d8402a", "dark": "#8c1f22", "light": "#ff9a4a", "pale": "#ffd9a0",
        "neon": "#ff8a3a", "leaf": ("#e8682a", "#f2a02e", "#c83a26", "#f6c23e"),
        "layers": ("#ffcf5a", "#ffa63c", "#f47a2c", "#d9482a", "#a52a34", "#6e1c3e"),
        "stem": "#7a4630", "cloth": "#b5362c",
    },
    "blue": {
        "page": "#bfe0fb", "page2": "#9fcdf4",
        "hill": ["#bfe0fb", "#a4d3f8", "#82bff3", "#5fa9ea", "#4491e0", "#357cd0",
                 "#2a60bc", "#264a9f", "#283a80", "#242a62"],
        "castle": ["#bfe0fb", "#6cb4ea", "#84c1ee", "#9ccef2", "#b4dbf5", "#cae6f8",
                   "#e1f1fa", "#eff7fb", "#fafdfd"],
        "ink": "#1c3fb4", "ink2": "#4aa0ff", "ink_dark": "#101f66",
        "main": "#2468d0", "dark": "#173a86", "light": "#7cc4f8", "pale": "#d6ecfa",
        "neon": "#6ad0ff", "leaf": ("#6ab8ec", "#bfe4f8", "#3f8cd8", "#eef8fe"),
        "layers": ("#f4fbff", "#c4e6f8", "#86c4f0", "#4c94e0", "#2c5cbe", "#22307c"),
        "stem": "#66789a", "cloth": "#2a55b0",
    },
}
COVERS = ("#b5362c", "#2f6fb8", "#3c8a5a", "#e0a02e", "#7a4aa8", "#1f7f86", "#c85a86", "#5a4a3e")

# ------------------------------------------------------------------ layout
# (magnitudes from the fold; every rectangle is (u0, u1, z0, z1))
R = 1.6                      # one sheet of the contours
CELL = 5.0                   # the contours are cut on a grid this fine
NU, NZ = 60, 86
Z0 = -215.0

PLINTH = (60.0, 45.0)        # the book's spine under the castle
CF = 8 * R                   # its top: the castle's floor, 12.8
VAULT_X = 16.0               # the vault through it, along the fold
VAULT_H = 11.2
HALL_X, HALL_Z = 24.0, 34.0  # the great hall
MUSTER_Z = 24.0
WALLS = 29.0                 # the walls' tops
ROOF = 30.4
TOWER = (46.0, 58.0, 33.0, 45.0)
WELL = (18.0, 44.0, -8.0, 8.0)          # the worm's stair, down from the vault

BURROW = -17.6               # the worm's floor
CEIL = -6.0                  # the underside of the page
TUN_Z = 8.0
READING = (106.0, 162.0, -30.0, 30.0)   # the bookworm's reading room
SPUR = (140.0, 152.0)        # his way out to the tear
SLOT_Z = (-114.0, -94.0)     # the open stair from the tear's bed down to it
CELLAR = (148.0, 160.0, 30.0, 95.0)     # and his way to the print shop
CELLAR_HOLE = (165.0, 190.0, 85.0, 95.0)
PANTRY = (214.0, 230.0, -8.0, 20.0)

GATE_U = 107.0               # the illuminated O
ROW_A, ROW_B = 122.0, 164.0  # the two lines of the Shout
CREASE = (180.0, 195.0)
LAIR = (226.0, 292.0, -34.0, 34.0)
LAIR_Y = 2 * R
LAIR_H = 24.0
FLAG = (262.0, 0.0)
HATCH = (230.0, 260.0, 10.0, 20.0)      # the worm's stair up into the lair
GALLERY_Y = 11 * R
LANDING = (252.0, 264.0, -46.0, -34.0)

RIBBON_Y = ROOF
TREE = (104.0, -78.0)
TREE_Y = 25.6
MILL = (166.0, 194.0, -104.0, -76.0)
MILL_Y = 2 * R
MILL_DECK = 24.0
POST = (258.0, -92.0)        # the pencil the ribbon turns the corner on
POST_Y = 20.8
SHOP = (160.0, 200.0, 66.0, 104.0)
SHOP_Y = R
ERASER = (122.0, 92.0)
WELL_INK = (206.0, 248.0, 130.0, 162.0)  # the tipped inkwell
RULER_U = 102.0
PENCIL_U = 152.0
POOL = (34.0, 146.0, 192.0)
CAROUSEL = (0.0, -112.0, 26.0)
STAGE = (46.0, -205.0, -178.0)
STAGE_Y = 2 * R
PEAKS = (90.0, -188.0)
WHEEL = (0.0, 6.0, -262.0, 138.0)        # the sky wheel: x, y, z, radius
TEAR = ((131.0, 160.0, -215.0, -192.0), (139.0, 168.0, -192.0, -166.0),
        (131.0, 160.0, -166.0, -140.0), (137.0, 166.0, -140.0, -114.0))
TEAR_D = 5 * R
WALL_TOP = 70.0


# ================================================================== helpers
def box(k, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box from its six faces; on a half, x is measured from the fold."""
    if isinstance(k, Half):
        x0, x1 = k.xs(x0, x1)
        k = k.b
    dw = kw.pop("dw", False)
    part = k.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)
    if dw:
        part["dw"] = 1
    return part


def solid(k, x0, x1, y0, y1, z0, z1) -> None:
    """The plain box inside something cut out: it is never seen, only met."""
    box(k, x0, x1, y0, y1, z0, z1, EDGE, alpha=0.0)


def sheet(k, x0, x1, z0, z1, top, thick, c, edge=0.35, **kw):
    """A sheet of card lying flat: its print on top, its white core all round."""
    kw.setdefault("studs", True)
    box(k, x0, x1, top - thick, top, z0, z1, c, **kw)
    if thick > 0.5:
        box(k, x0 - edge, x1 + edge, top - thick, top - 0.3, z0 - edge, z1 + edge, EDGE,
            collide=False)


def stand_x(k, u, d, shape, c, base=0.0, edge=0.32, core=0.45, **kw):
    """A card stood up across the lane, its face looking along x: ``shape`` is
    boxes ``(z0, z1, y0, y1[, colour])`` that abut.  The white core is a
    thinner card, a finger wider, inside it."""
    for n, s in enumerate(shape):
        z0, z1, y0, y1 = s[:4]
        col = s[4] if len(s) > 4 else c
        box(k, u - d / 2.0, u + d / 2.0, y0, y1, z0, z1, col, **kw)
        e = edge - 0.02 * (n % 5)       # (so that two cores never end on one plane)
        low = y0 + 0.01 * (n % 5 + 1) if y0 <= base + 0.05 else y0 - e
        half = d * core / 2.0 - 0.01 * (n % 5)
        box(k, u - half, u + half, low, y1 + e, z0 - e, z1 + e, EDGE, collide=False)


def stand_z(k, z, d, shape, c, base=0.0, edge=0.32, core=0.45, **kw):
    """As :func:`stand_x`, facing along z: ``shape`` is ``(x0, x1, y0, y1)``."""
    for n, s in enumerate(shape):
        x0, x1, y0, y1 = s[:4]
        col = s[4] if len(s) > 4 else c
        box(k, x0, x1, y0, y1, z - d / 2.0, z + d / 2.0, col, **kw)
        e = edge - 0.02 * (n % 5)
        low = y0 + 0.01 * (n % 5 + 1) if y0 <= base + 0.05 else y0 - e
        half = d * core / 2.0 - 0.01 * (n % 5)
        box(k, x0 - e, x1 + e, low, y1 + e, z - half, z + half, EDGE, collide=False)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}
RUN = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}


def placed(k, x, facing):
    """A place and a facing given on a half, as the map has them.  On a half
    x is measured from the fold, and so is a facing: "x+" looks away from the
    fold, "x-" towards it."""
    if not isinstance(k, Half):
        return k, x, facing
    if facing[0] == "x":
        facing = "x+" if (facing == "x+") == (k.sx > 0) else "x-"
    return k.b, k.x(x), facing


def panel(k, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat board whose face looks along ``facing``; ``x, z`` is the plane
    of its back."""
    k, x, facing = placed(k, x, facing)
    ox, oz = OUT[facing]
    if kw.get("alpha") == -1.0:
        # only the print: a doily, a shadow, a word
        return k.add("pk_stamp", [x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour, r=[0.0, TURN[facing], 0.0],
                     collide=False, alpha=-1.0, decal=decal)
    kw.setdefault("collide", False)
    return k.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def cut(k, shape, x, y, z, w, hgt, facing, colour, dec="card", d=0.8, lean=0.0, spin=0.0):
    """A card with an outline of its own (the script's ``pk_`` shapes), stood
    on its foot at ``y``: drawn, never solid."""
    b, x, facing = placed(k, x, facing)
    if isinstance(k, Half):
        spin = -spin * k.sx
    part = b.add("pk_" + shape, [x, y + hgt / 2.0, z], [w, hgt, d], colour,
                 r=[lean, TURN[facing], spin], collide=False, decal="popup_" + dec)
    part["dw"] = 1
    return part


def rod(b, a, c, w, colour, **kw):
    """A bar from ``a`` to ``c`` (turned, so decoration)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, phi, 0.0], **kw)


def ours(h: Half) -> Dict[str, object]:
    return KINGDOM[h.team]


# -------------------------------------------------------------- the lettering
# how wide each letter of the book's type is, in ems
EMS = dict(zip("abcdefghijklmnopqrstuvwxyz",
               (0.60, 0.65, 0.55, 0.66, 0.57, 0.40, 0.58, 0.68, 0.36, 0.36, 0.65, 0.35, 1.02, 0.69,
                0.64, 0.66, 0.65, 0.53, 0.50, 0.41, 0.68, 0.57, 0.86, 0.57, 0.56, 0.52)))
EMS.update({" ": 0.30, ".": 0.33, ",": 0.33, "!": 0.40, "'": 0.27, "?": 0.52, "-": 0.40})
MARKS = {".": "stop", ",": "comma", "!": "bang", "'": "tick", "?": "ask", "-": "dash"}


def text_width(text: str, size: float) -> float:
    return sum(EMS[ch] for ch in text) * size / 1.28


def story(b, x: float, z: float, text: str, size: float, y: float = 0.0) -> float:
    """A line of the story printed on the page, a letter to a stamp, from
    ``x`` on (the reader is at +z, so it runs along +x on both pages).  A
    stamp is only its ink: the page shows through it."""
    em = size / 1.28
    for ch in text:
        w = EMS[ch] * em
        if ch != " ":
            b.add("pk_stamp", [x + w / 2.0, y + 0.05, z], [w * 0.97, size, 0.04], INK, r=[-math.pi / 2.0, 0.0, 0.0],
                  collide=False, decal="popup_" + MARKS.get(ch, ch), alpha=-1.0)
        x += w
    return x


def words(k, x: float, y: float, z: float, text: str, size: float, facing: str,
          at: float = 0.5) -> None:
    """The same type on something upright: ``x, z`` is a point of the wall it
    is printed on, ``y`` the middle of the line, ``at`` how much of the line
    comes before the point."""
    b, x, facing = placed(k, x, facing)
    em = size / 1.28
    (rx, rz), (ox, oz) = RUN[facing], OUT[facing]
    s = -text_width(text, size) * at
    for ch in text:
        w = EMS[ch] * em
        if ch != " ":
            c = s + w / 2.0
            b.add("pk_stamp", [x + rx * c + ox * 0.03, y, z + rz * c + oz * 0.03], [w * 0.97, size, 0.06], INK,
                  r=[0.0, TURN[facing], 0.0], collide=False, alpha=-1.0, decal="popup_" + MARKS.get(ch, ch))
        s += w


def notice(k, x, y, z, text, size, facing, back=EDGE, pad=0.9, d=0.3, rim="") -> float:
    """A board with a line of the book's type on it; returns its width."""
    w = text_width(text, size) + pad * 2.0
    ox, oz = OUT[placed(k, x, facing)[2]]
    if rim:
        back_x = x + (0.03 if facing == "x+" else -0.03 if facing == "x-" else 0.0)
        panel(k, back_x, y, z + oz * 0.03, w + 0.7, size * 1.16 + 0.7, facing, rim, d=d * 0.7)
    panel(k, x, y, z, w, size * 1.16, facing, back, d=d)
    b, x, facing = placed(k, x, facing)
    words(b, x + ox * d, y, z + oz * d, text, size, facing)
    return w


def shade(k, x0, x1, z0, z1, y=0.0, over=2.4) -> None:
    """The soft shadow of something standing on level paper."""
    lift = 0.03 + 0.004 * (int(abs(x0) * 7.0 + abs(z0) * 13.0) % 11)
    b = k.b if isinstance(k, Half) else k
    x = (x0 + x1) / 2.0 * (k.sx if isinstance(k, Half) else 1)
    b.add("pk_stamp", [x, y + lift, (z0 + z1) / 2.0], [x1 - x0 + 2.0 * over, z1 - z0 + 2.0 * over, 0.02], INK,
          r=[-math.pi / 2.0, 0.0, 0.0], collide=False, alpha=-1.0, decal="popup_shade")


# ================================================================ the page
class Page:
    """The contours of one half of the book, in whole sheets of card."""

    def __init__(self) -> None:
        self.level = [[0.0] * NZ for _ in range(NU)]
        self.fixed = [[False] * NZ for _ in range(NU)]
        self.theme = [["hill"] * NZ for _ in range(NU)]
        self.built = set()            # cells something else stands on, to its own height

    @staticmethod
    def centre(i: int, j: int) -> Tuple[float, float]:
        return (i + 0.5) * CELL, Z0 + (j + 0.5) * CELL

    def cells(self, area: Rect):
        for i in range(max(0, int(area[0] // CELL)), min(NU, int(math.ceil(area[1] / CELL)))):
            for j in range(max(0, int((area[2] - Z0) // CELL)),
                           min(NZ, int(math.ceil((area[3] - Z0) / CELL)))):
                yield i, j

    def raise_to(self, fn, theme: str = "") -> None:
        for i in range(NU):
            for j in range(NZ):
                u, z = self.centre(i, j)
                v = fn(u, z)
                if v > self.level[i][j]:
                    self.level[i][j] = v
                    if theme:
                        self.theme[i][j] = theme

    def hill(self, cu, cz, ru, rz, top, sharp=1.0, theme="") -> None:
        """A mound of contours, a little uneven round its edge."""
        def height(u, z):
            a = math.atan2(z - cz, u - cu)
            wob = 1.0 + 0.10 * math.sin(3.0 * a + cu) + 0.06 * math.sin(5.0 * a + cz)
            d = math.hypot((u - cu) / (ru * wob), (z - cz) / (rz * wob))
            return top * (1.0 - d ** sharp) + 0.35 if d < 1.0 else 0.0
        self.raise_to(height, theme)

    def pad(self, area: Rect, level: float) -> None:
        """Flat ground for something to stand on."""
        for i, j in self.cells(area):
            self.level[i][j] = float(level)
            self.fixed[i][j] = True

    def settle(self) -> None:
        """Whole sheets, and never more than one of them up at a step."""
        lv = [[int(math.floor(v)) if v >= 0 else -int(math.floor(-v)) for v in col]
              for col in self.level]
        changed = True
        while changed:
            changed = False
            for i in range(NU):
                for j in range(NZ):
                    if self.fixed[i][j] or lv[i][j] <= 0:
                        continue
                    lowest = lv[i][j]
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        a, c = i + di, j + dj
                        if 0 <= a < NU and 0 <= c < NZ:
                            lowest = min(lowest, max(0, lv[a][c]) + 1)
                    if lowest < lv[i][j]:
                        lv[i][j] = lowest
                        changed = True
            if not changed:
                changed = self._trim(lv)
        self.lv = lv

    def _trim(self, lv) -> bool:
        """Scraps of a sheet too small to be worth cutting out, taken off."""
        found = False
        for level in range(max(max(col) for col in lv), 0, -1):
            seen = set()
            for i in range(NU):
                for j in range(NZ):
                    if lv[i][j] < level or (i, j) in seen:
                        continue
                    heap, scrap = [(i, j)], [(i, j)]
                    seen.add((i, j))
                    while heap:
                        a, c = heap.pop()
                        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            n = (a + di, c + dj)
                            if 0 <= n[0] < NU and 0 <= n[1] < NZ and n not in seen and lv[n[0]][n[1]] >= level:
                                seen.add(n)
                                heap.append(n)
                                scrap.append(n)
                    if len(scrap) < 4 and not any(self.fixed[a][c] for a, c in scrap):
                        for a, c in scrap:
                            lv[a][c] = level - 1
                        found = True
        return found

    def at(self, u: float, z: float) -> float:
        """The height of the page at a point."""
        i = min(NU - 1, max(0, int(u // CELL)))
        j = min(NZ - 1, max(0, int((z - Z0) // CELL)))
        return self.lv[i][j] * R


def rects_of(cells) -> List[Rect]:
    """A set of grid cells as few rectangles, none overlapping."""
    left = set(cells)
    out = []
    for i, j in sorted(left, key=lambda c: (c[1], c[0])):
        if (i, j) not in left:
            continue
        i1 = i
        while (i1 + 1, j) in left:
            i1 += 1
        j1 = j
        while all((a, j1 + 1) in left for a in range(i, i1 + 1)):
            j1 += 1
        # the other way round, if that covers more
        jj = j
        while (i, jj + 1) in left:
            jj += 1
        ii = i
        while all((ii + 1, c) in left for c in range(j, jj + 1)):
            ii += 1
        if (ii - i + 1) * (jj - j + 1) > (i1 - i + 1) * (j1 - j + 1):
            i1, j1 = ii, jj
        for a in range(i, i1 + 1):
            for c in range(j, j1 + 1):
                left.discard((a, c))
        out.append((i * CELL, (i1 + 1) * CELL, Z0 + j * CELL, Z0 + (j1 + 1) * CELL))
    return out


def river_z(u: float) -> float:
    return 153.0 + 9.0 * math.sin(u / 24.0 + 0.8)


def _page() -> Page:
    p = Page()
    # the castle's hill: the page swelling up to the spine, cut by the fold
    def castle(u, z):
        d = math.hypot(max(0.0, u - 66.0), max(0.0, abs(z) - 50.0))
        wob = 0.45 * math.sin(z / 11.0 + u / 17.0) + 0.3 * math.sin(z / 5.3)
        lev = 9.0 - (d + wob * 5.0) / 5.4 if d > 0 else 9.0
        return min(lev, 8.99, (u - 12.0) / 5.0) if (u > 60.0 or abs(z) > 45.0) else 0.0
    p.raise_to(castle, "castle")

    # the banks of the fold, where Much Folding stands and the carousel is
    # watched from
    def banks(u, z):
        if 88.0 < z < 142.0:
            return min((u - 12.0) / 5.0, 3.4, (92.0 - u) / 7.0) + 0.3 * math.sin(z / 7.0)
        if -166.0 < z < -88.0:
            return min((u - 27.0) / 5.0, 4.4, (72.0 - u) / 6.0) + 0.3 * math.sin(z / 7.0)
        return 0.0
    p.raise_to(banks)
    # the rolling of the page between places
    p.raise_to(lambda u, z: 0.72 + 0.9 * math.sin(u * 0.061 + 0.4) * math.cos(z * 0.043 + 0.5)
               + 0.5 * math.sin(u * 0.12 + z * 0.08))
    for spec in ((PEAKS[0], PEAKS[1], 37.0, 38.0, 9.6), (118.0, -206.0, 24.0, 30.0, 10.6),
                 (66.0, -210.0, 22.0, 30.0, 9.4),
                 (92.0, -120.0, 22.0, 18.0, 3.4), (120.0, -138.0, 14.0, 16.0, 2.6),
                 (186.0, -92.0, 34.0, 34.0, 3.0), (208.0, -136.0, 26.0, 22.0, 4.2),
                 (188.0, -186.0, 24.0, 26.0, 4.2), (236.0, -196.0, 24.0, 20.0, 3.0),
                 (250.0, -76.0, 46.0, 22.0, 5.2), (262.0, 82.0, 42.0, 24.0, 5.2),
                 (ERASER[0], ERASER[1], 35.0, 31.0, 8.8), (212.0, 96.0, 20.0, 24.0, 2.6),
                 (84.0, 200.0, 30.0, 18.0, 4.2), (190.0, 206.0, 36.0, 16.0, 3.2),
                 (178.0, 85.0, 34.0, 34.0, 2.2)):
        p.hill(*spec)

    # the dog-ears: the page's outer corners, turned up
    def ear(u, z):
        d = (300.0 - u) + (215.0 - abs(z))
        return 9.9 - d / 8.4 if u > 238.0 and abs(z) > 150.0 else 0.0
    p.raise_to(ear)

    # the places that want level paper (the plinth is the castle's to draw)
    p.pad((0.0, 60.0, -45.0, 45.0), 8)
    p.built = set(p.cells((0.0, 60.0, -45.0, 45.0)))
    for area, lev in (((25.0, 50.0, 90.0, 135.0), 3), ((50.0, 70.0, 95.0, 120.0), 3),
                      ((0.0, 15.0, 45.0, 215.0), 0), ((0.0, 15.0, -215.0, -45.0), 0),
                      ((0.0, 30.0, -145.0, -80.0), 0),
                      ((108.0, 180.0, -50.0, 50.0), 0), ((195.0, 215.0, -65.0, 65.0), 0),
                      ((100.0, 240.0, 50.0, 65.0), 0), ((100.0, 240.0, -65.0, -50.0), 0),
                      ((215.0, 225.0, -40.0, 40.0), 1), ((225.0, 300.0, -40.0, 40.0), 2),
                      ((235.0, 250.0, -50.0, -40.0), 1), ((235.0, 250.0, 40.0, 50.0), 1),
                      ((165.0, 195.0, -105.0, -75.0), 2), ((160.0, 200.0, 65.0, 105.0), 1),
                      ((190.0, 255.0, 125.0, 170.0), 0), ((90.0, 120.0, -95.0, -65.0), 0),
                      ((250.0, 265.0, -100.0, -85.0), 1),
                      ((0.0, 50.0, -215.0, -165.0), 0), ((125.0, 175.0, -215.0, -90.0), 0),
                      ((95.0, 110.0, 120.0, 135.0), 0), ((95.0, 110.0, 170.0, 185.0), 0),
                      ((110.0, 135.0, 85.0, 100.0), 6), ((145.0, 160.0, 120.0, 130.0), 0), ((145.0, 160.0, 170.0, 185.0), 0),
                      ((110.0, 150.0, 185.0, 210.0), 0), ((255.0, 295.0, 115.0, 150.0), 0), ((178.0, 222.0, -172.0, -146.0), 0)):
        p.pad(area, lev)
    # the worm's two stairs come up through whatever is stacked there
    p.built |= set(p.cells(HATCH)) | set(p.cells(CELLAR_HOLE))
    # the crease across the page, and the ink
    for i, j in p.cells((CREASE[0], CREASE[1], -50.0, 50.0)):
        p.level[i][j] = -1.0
        p.fixed[i][j] = True
    for i, j in p.cells((CREASE[0] + 5.0, CREASE[1] - 5.0, -45.0, 45.0)):
        p.level[i][j] = -2.0
    for i in range(NU):
        for j in range(NZ):
            u, z = p.centre(i, j)
            wide = 13.0 + 3.0 * math.sin(u / 15.0) + (9.0 if u > 172.0 else 0.0)
            wet = 26.0 < u < 196.0 and abs(z - river_z(u)) < wide
            wet = wet or (math.hypot(u / POOL[0], (z - (POOL[1] + POOL[2]) / 2.0) /
                                     ((POOL[2] - POOL[1]) / 2.0)) < 1.0)
            if wet:
                p.level[i][j] = -1.0
                p.fixed[i][j] = True
    p.settle()
    return p


PAGE: Optional[Page] = None


def page() -> Page:
    global PAGE
    if PAGE is None:
        PAGE = _page()
    return PAGE


def ground_y(u: float, z: float) -> float:
    return page().at(abs(u), z)


def _contours(b: kit.RelayArea) -> None:
    """The page itself: the plate, its cuts, and the sheets stacked on it."""
    p = page()
    cuts = {(i, j) for i in range(NU) for j in range(NZ) if p.lv[i][j] < 0}
    m = b.margin
    hx, hz = HALF
    for h in halves(b):
        king = ours(h)
        holes = rects_of(cuts) + list(TEAR) + [WELL, HATCH, CELLAR_HOLE,
                                               (SPUR[0], SPUR[1], SLOT_Z[0], SLOT_Z[1])]
        for r in carve((0.0, hx + m, -hz - m, hz + m), holes):
            box(h, r[0], r[1], -0.6, 0.0, r[2], r[3], king["page"], studs=True)
            box(h, r[0], r[1], CEIL, -0.6, r[2], r[3], EDGE, decal="popup_edges", dw=True)
        # what is cut into it: the crease, and the bed of the ink
        for lev in (-1, -2):
            for r in rects_of({c for c in cuts if p.lv[c[0]][c[1]] == lev}):
                wet = r[3] > 120.0
                box(h, r[0], r[1], CEIL, lev * R, r[2], r[3],
                    king["ink_dark"] if wet else (king["page2"] if lev == -1 else CREAM_DARK),
                    studs=True)
        # what is stacked on it
        top = max(max(col) for col in p.lv)
        for lev in range(1, top + 1):
            for theme in ("hill", "castle"):
                cells = {(i, j) for i in range(NU) for j in range(NZ)
                         if p.lv[i][j] >= lev and p.theme[i][j] == theme and (i, j) not in p.built}
                colour = king[theme][min(lev, len(king[theme]) - 1)]
                for r in rects_of(cells):
                    sheet(h, r[0], r[1], r[2], r[3], lev * R, R, colour)


# ============================================================== paper craft
def lay(k, area: Rect, colour: str, lift: float = 0.05, **kw) -> None:
    """Something printed on the page: a thin layer over ``area`` that goes up
    and down the contours with it."""
    p = page()
    groups: Dict[int, set] = {}
    for c in p.cells(area):
        if c not in p.built:
            groups.setdefault(p.lv[c[0]][c[1]], set()).add(c)
    for lev, cells in sorted(groups.items()):
        for r in rects_of(cells):
            x0, x1 = max(r[0], area[0]), min(r[1], area[1])
            z0, z1 = max(r[2], area[2]), min(r[3], area[3])
            if x1 - x0 > 0.05 and z1 - z0 > 0.05:
                box(k, x0, x1, lev * R, lev * R + lift, z0, z1, colour, collide=False, **kw)


def sticker(k, shape, x, y, z, w, hgt, facing, colour, d=0.5, edge=0.4, decal="", core=EDGE,
            spin=0.0, **kw):
    """A die-cut shape from the engine's own set (a star, a disc, a leaf...)
    flat against whatever is behind it, its white border showing round it."""
    b, x, facing = placed(k, x, facing)
    if isinstance(k, Half):
        spin = -spin * k.sx
    ox, oz = OUT[facing]
    turn = [0.0, TURN[facing], spin]
    if edge:
        b.add(shape, [x + ox * d * 0.3, y, z + oz * d * 0.3], [w + 2 * edge, hgt + 2 * edge, d * 0.6],
              core, r=turn, collide=False)
    return b.add(shape, [x + ox * d * 0.55, y, z + oz * d * 0.55], [w, hgt, d * 0.8], colour, r=turn,
                 collide=False, decal=decal, **kw)


def block(h: Half, u, z, s, ch, colour, y=None, solid_=True) -> None:
    """A printer's sort: a block of type with its letter on every side."""
    y = ground_y(u, z) if y is None else y
    box(h, u - s / 2, u + s / 2, y, y + s, z - s / 2, z + s / 2, colour, decal="popup_" + ch, dw=True,
        collide=solid_)
    box(h, u - s / 2 - 0.18, u + s / 2 + 0.18, y - 0.03, y + s * 0.12, z - s / 2 - 0.18, z + s / 2 + 0.18,
        EDGE, collide=False)


def book_stair(h: Half, axis: str, near: float, far: float, lo: float, hi: float, y0: float,
               y1: float, seed: int = 0, base: Optional[float] = None) -> None:
    """A stair of other people's stories: each step a book, stacked on the
    ones below it, from ``near`` (low) to ``far`` (high)."""
    steps = max(1, int(math.ceil((y1 - y0) / R - 1e-6)))
    rise, run = (y1 - y0) / steps, (far - near) / steps
    foot = y0 if base is None else base
    for i in range(steps):
        a, c = sorted((near + run * i, far))
        ya, yb = (foot if i == 0 else y0 + rise * i), y0 + rise * (i + 1)
        cover = COVERS[(i * 3 + seed) % len(COVERS)]
        if axis == "x":
            box(h, a, c, ya, yb, lo, hi, cover, studs=True)
            for z0, z1 in ((lo - 0.06, lo), (hi, hi + 0.06)):
                box(h, a + 0.5, c - 0.5, ya + 0.35, yb - 0.35, z0, z1, CREAM, collide=False)
        else:
            box(h, lo, hi, ya, yb, a, c, cover, studs=True)
            for u0, u1 in ((lo - 0.06, lo), (hi, hi + 0.06)):
                box(h, u0, u1, ya + 0.35, yb - 0.35, a + 0.5, c - 0.5, CREAM, collide=False)


def tabs(h: Half, u, z, w, along="z") -> None:
    """A glue tab: how a card is stuck to the page."""
    y = ground_y(u, z)
    du, dz = (1.2, w / 2.0) if along == "z" else (w / 2.0, 1.2)
    box(h, u - du, u + du, y, y + 0.08, z - dz, z + dz, EDGE, collide=False, decal="popup_tab", dw=True)


def cone_roof(b, x, z, y, w, hgt, colour, star=GOLD) -> None:
    """A tower's roof: a cone of card, a gold ball on its point."""
    b.cone([x, y + hgt / 2.0, z], [w, hgt, w], colour, collide=False)
    b.cyl([x, y + 0.2, z], [w + 0.8, 0.4, w + 0.8], EDGE, collide=False)
    b.sphere([x, y + hgt + 0.3, z], [1.6, 1.6, 1.6], star, collide=False, material="metal")


def fir(h: Half, u, z, s=1.0, tone=0, y=None, base=0.0) -> None:
    """A paper fir: two cards slotted together, on a rolled trunk."""
    y = ground_y(u, z) if y is None else y
    king = ours(h)
    leaf = king["leaf"]
    t = 1.0 * s
    box(h, u - t, u + t, y + base, y + 7.0 * s, z - t, z + t, king["stem"])
    for k, facing in enumerate(("x+", "z+")):
        cut(h, "fir", u, y + 5.6 * s, z, 13.0 * s, 21.0 * s, facing, leaf[(tone + k) % 4], dec="fir",
            d=0.7)


def bush(h: Half, u, z, s=1.0, tone=0, y=None, stem=8.0) -> None:
    """A paper tree with a round head, the same way."""
    y = ground_y(u, z) if y is None else y
    king = ours(h)
    leaf = king["leaf"]
    t = 0.9 * s
    box(h, u - t, u + t, y, y + stem * s + 3.0 * s, z - t, z + t, king["stem"])
    for k, facing in enumerate(("x+", "z+")):
        cut(h, "bush", u, y + stem * s, z, 14.0 * s, 12.0 * s, facing, leaf[(tone + k) % 4], dec="leaves",
            d=0.7)


def mark(h: Half, u, z, ch, s, colour, y=None) -> None:
    """A mark of punctuation stood up in the round: something to get behind."""
    y = ground_y(u, z) if y is None else y
    if ch in ".:":
        for k in range(1 if ch == "." else 2):
            box(h, u - s / 2, u + s / 2, y + k * s * 1.7, y + k * s * 1.7 + s, z - s / 2, z + s / 2,
                colour, studs=True)
        return
    if ch == "!":
        box(h, u - s / 2, u + s / 2, y, y + s, z - s / 2, z + s / 2, colour, studs=True)
        box(h, u - s * 0.42, u + s * 0.42, y + s * 1.3, y + s * 2.4, z - s * 0.42, z + s * 0.42, colour)
        box(h, u - s / 2, u + s / 2, y + s * 2.4, y + s * 4.0, z - s / 2, z + s / 2, colour, studs=True)
        box(h, u - s * 0.12, u + s * 0.12, y + s, y + s * 1.3, z - s * 0.12, z + s * 0.12, STEEL)
        return
    # a comma, and with two of them a quotation
    box(h, u - s / 2, u + s / 2, y + s * 0.5, y + s * 1.5, z - s / 2, z + s / 2, colour, studs=True)
    box(h, u - s / 2, u + s * 0.1, y, y + s * 0.5, z - s * 0.4, z + s * 0.4, colour)


# ================================================================== castle
STAIRS_IN = (8.0, 26.0)       # the hall's stairs down to the vault, along z
ROOF_HOLE = (14.0, 22.0, -23.0, -5.0)


def _castle(b: kit.RelayArea) -> None:
    """The Castle in the Fold: on the book's spine, the vault through it
    underneath, the great hall, a muster hall each side, the roof."""
    px, pz = PLINTH
    edges = {"decal": "popup_edges", "dw": True}
    for h in halves(b):
        for z0, z1 in ((-pz, WELL[2]), (WELL[3], pz)):
            box(h, VAULT_X, px, 0.0, CF - 0.4, z0, z1, EDGE, **edges)
            box(h, VAULT_X, px, CF - 0.4, CF, z0, z1, CASTLE_SHADE, studs=True)
        box(h, WELL[1], px, 0.0, CF - 0.4, WELL[2], WELL[3], EDGE, **edges)
        box(h, VAULT_X, WELL[1], VAULT_H, CF - 0.4, WELL[2], WELL[3], EDGE, **edges)
        box(h, VAULT_X, px, CF - 0.4, CF, WELL[2], WELL[3], CASTLE_SHADE, studs=True)
    a, c = STAIRS_IN
    for r in carve((-VAULT_X, VAULT_X, -pz, pz), [(-5.0, 5.0, a, c), (-5.0, 5.0, -c, -a)]):
        box(b, r[0], r[1], VAULT_H, CF - 0.4, r[2], r[3], EDGE)
        box(b, r[0], r[1], CF - 0.4, CF, r[2], r[3], CASTLE_SHADE, studs=True)
    for sz in (-1, 1):
        # (its last tread is the page itself)
        kit.flight(b, "z", sz * c, sz * (a + (c - a) / 8.0), -5.0, 5.0, CF, R, GOLD, fill=0.0, rise=R)
        # the rails round the stairs: paper lace
        for sx in (-1, 1):
            box(b, *sorted((sx * 5.0, sx * 5.8)), CF, CF + 2.8, *sorted((sz * a, sz * c)), CASTLE)
            box(b, *sorted((sx * 4.9, sx * 5.9)), CF + 2.8, CF + 3.2, *sorted((sz * a, sz * c)), GOLD,
                collide=False)
            for k in range(5):
                panel(b, sx * 5.8, CF + 1.4, sz * (a + 1.8 + 3.6 * k), 3.5, 2.6, "x+" if sx > 0 else "x-",
                      VIOLET, decal="popup_lace", d=0.06)
        box(b, -5.8, 5.8, CF, CF + 2.8, *sorted((sz * a, sz * (a - 0.8))), CASTLE)
        box(b, -4.9, 4.9, CF + 2.8, CF + 3.2, *sorted((sz * (a + 0.1), sz * (a - 0.9))), GOLD,
            collide=False)
    # the great hall
    room_walls(b, (-HALL_X, HALL_X, -HALL_Z, HALL_Z), 2.0, CF, WALLS, CASTLE,
               doors={"z-": [(-7.0, 7.0, CF + 10.0)], "z+": [(-7.0, 7.0, CF + 10.0)],
                      "x-": [(3.0, 15.0, CF + 9.6)], "x+": [(3.0, 15.0, CF + 9.6)]})
    for h in halves(b):
        king = ours(h)
        # the muster hall: its front wall has windows of coloured cellophane
        room_walls(b, h.r(HALL_X - 2.0, px, -MUSTER_Z, MUSTER_Z), 2.0, CF, WALLS, CASTLE,
                   doors={"z-": [(*h.xs(30.0, 41.0), CF + 9.6)], "z+": [(*h.xs(30.0, 41.0), CF + 9.6)]},
                   sides=("z-", "z+"))
        panes = [(s * 16.0 - 2.4, s * 16.0 + 2.4, CF + 4.0, CF + 11.0) for s in (-1, 1)]
        kit.holed_wall(b, "z", h.x(px - 1.0), 2.0, -MUSTER_Z, MUSTER_Z, CF, WALLS, CASTLE,
                       holes=[(-8.0, 8.0, CF - 1.0, CF + 11.0)] + panes)
        for z0, z1, y0, y1 in panes:
            box(h, px - 1.2, px - 0.8, y0, y1, z0, z1, king["light"], material="glass", alpha=0.45)
            box(h, px - 1.25, px - 0.75, y0, y1, (z0 + z1) / 2.0 - 0.2, (z0 + z1) / 2.0 + 0.2, CASTLE)
            box(h, px - 1.25, px - 0.75, y0 + 3.6, y0 + 4.0, z0, z1, CASTLE, collide=False)
        for r in (carve((0.0, HALL_X, -HALL_Z, HALL_Z), [ROOF_HOLE]) +
                  [(HALL_X, px, -MUSTER_Z, MUSTER_Z)]):
            box(h, r[0], r[1], WALLS, ROOF, r[2], r[3], CASTLE_SHADE, studs=True)
        h.flight_z(-31.0, ROOF_HOLE[3], ROOF_HOLE[0], ROOF_HOLE[1], CF, ROOF, CASTLE, fill=CF, rise=R)
        n = int(math.ceil((ROOF - CF) / R - 1e-6))
        for k in range(n - 1):
            z = -31.0 + (ROOF_HOLE[3] + 31.0) * k / n
            top = CF + (ROOF - CF) * (k + 1) / n
            box(h, ROOF_HOLE[0] + 0.7, ROOF_HOLE[1] - 0.7, top, top + 0.06, z + 0.1, z + (ROOF_HOLE[3] + 31.0) / n, king["main"], collide=False)
        for u, facing in ((ROOF_HOLE[0], "x-"), (ROOF_HOLE[1], "x+")):
            for k in range(4):
                z = -26.0 + 5.4 * k
                hh = CF + (ROOF - CF) * (z + 31.0 - 3.0) / (ROOF_HOLE[3] + 31.0) - CF - 1.4
                if hh > 2.0:
                    panel(h, u, CF + 0.7 + hh / 2.0, z, 4.6, hh, facing, VIOLET, decal="popup_stitch", d=0.08)
        for k in range(3):
            for zz in (-15.0, 15.0):
                b.muster(h.team, h.x(33.0 + 8.5 * k), CF, zz, h.yaw_out)
        _gatehouse(b, h)
        _towers(b, h)
        _hall_dressing(b, h)
        _vault(b, h)
        _battlements(b, h)
    _castle_fronts(b)
    _keep(b)


def _castle_fronts(b: kit.RelayArea) -> None:
    """The long sides, that look up and down the fold: printed windows, lace
    under the battlements, a banner each side of the door and a gable card."""
    for sz in (-1, 1):
        facing = "z+" if sz > 0 else "z-"
        zf = sz * HALL_Z
        for x in (-18.0, -12.0, 12.0, 18.0):
            panel(b, x, CF + 8.6, zf, 3.4, 6.0, facing, EDGE, decal="popup_window", d=0.14)
            box(b, x - 2.2, x + 2.2, CF + 5.4, CF + 5.8, *sorted((zf, zf + sz * 0.7)), GOLD, collide=False)
        for k in range(12):
            panel(b, -22.0 + 4.0 * k, WALLS + 0.2, zf, 3.96, 3.0, facing, EDGE, decal="popup_lace", d=0.05,
                  alpha=-1.0)
        stand_z(b, sz * (HALL_Z + 0.8), 1.6, [(-13.0, -7.0, CF, WALLS + 6.0), (7.0, 13.0, CF, WALLS + 6.0),
                                              (-7.0, 7.0, CF + 10.0, WALLS + 6.0), (-10.0, 10.0, WALLS + 6.0, WALLS + 8.6),
                                              (-6.4, 6.4, WALLS + 8.6, WALLS + 11.0), (-2.6, 2.6, WALLS + 11.0, WALLS + 13.2)],
                CASTLE, base=CF)
        face = zf + sz * 1.6
        for x0, x1, y0, y1 in ((-8.2, -7.0, CF, CF + 10.0), (7.0, 8.2, CF, CF + 10.0),
                               (-8.2, 8.2, CF + 10.0, CF + 11.2)):
            box(b, x0, x1, y0, y1, *sorted((face, face + sz * 0.18)), GOLD, collide=False)
        sticker(b, "disc", 0.0, WALLS + 3.0, face, 8.0, 8.0, facing, VIOLET, core=GOLD, edge=0.6)
        sticker(b, "star", 0.0, WALLS + 3.0, face + sz * 0.4, 5.0, 5.0, facing, GOLD, edge=0.3)
        for sx in (-1, 1):
            h = Half(b, sx)
            king = ours(h)
            panel(h, 10.4, CF + 9.0, face, 3.2, 14.0, facing, king["main"], decal="popup_stitch", d=0.14)
            # the muster hall's side: windows, bricks, a stripe in its colour
            zm = sz * MUSTER_Z
            for u in (27.0, 44.0):
                panel(h, u, CF + 10.2, zm, 3.0, 5.2, facing, EDGE, decal="popup_window", d=0.14)
            for u in (27.0, 43.6):
                panel(h, u, CF + 3.6, zm, 5.0, 6.0, facing, CASTLE, decal="popup_brick", d=0.06)
            box(h, 24.0, 46.0, CF + 14.0, CF + 14.8, *sorted((zm, zm + sz * 0.14)), king["main"], collide=False)
            for p, q, ya, yb in ((28.8, 30.0, CF, CF + 9.6), (41.0, 42.2, CF, CF + 9.6), (28.8, 42.2, CF + 9.6, CF + 10.6)):
                box(h, p, q, ya, yb, *sorted((zm, zm + sz * 0.17)), GOLD, collide=False)


def _gatehouse(b, h: Half) -> None:
    """The castle's front to its own kingdom: a taller card stood against the
    wall, a pointed gable over the door, the kingdom's beast on it."""
    king = ours(h)
    u = PLINTH[0]
    front = u + 1.4
    stand_x(h, u + 0.7, 1.4, [(-15.0, -8.0, CF, 38.0), (8.0, 15.0, CF, 38.0), (-8.0, 8.0, CF + 11.0, 38.0),
                              (-12.0, 12.0, 38.0, 41.2), (-8.6, 8.6, 41.2, 44.0), (-5.2, 5.2, 44.0, 46.6),
                              (-2.0, 2.0, 46.6, 49.0)], CASTLE, base=CF)
    for z0, z1, y0, y1 in ((-9.2, -8.0, CF, CF + 11.0), (8.0, 9.2, CF, CF + 11.0),
                           (-9.2, 9.2, CF + 11.0, CF + 12.2)):
        box(h, front, front + 0.18, y0, y1, z0, z1, GOLD, collide=False)
    for y in (37.0, 40.4):
        half = 15.0 if y < 38 else 12.0
        box(h, front, front + 0.14, y, y + 0.7, -half, half, GOLD, collide=False)
    # the beast's roundel, banners either side of the door
    sticker(h, "disc", front, 32.4, 0.0, 9.6, 9.6, "x+", king["main"], core=GOLD, edge=0.7,
            decal="popup_%s" % ("ember" if h.team == "red" else "frost"))
    for sz in (-1, 1):
        zc = sz * 11.8
        panel(h, front, 24.0, zc, 3.8, 18.0, "x+", king["main"], decal="popup_stitch", d=0.16)
        sticker(h, "star", front + 0.16, 29.0, zc, 2.6, 2.6, "x+", GOLD, d=0.3, edge=0.2)
        # lamps on brackets
        box(h, front, front + 1.6, CF + 9.4, CF + 9.8, sz * 9.9 - 0.2, sz * 9.9 + 0.2, GOLD_DARK, collide=False)
        box(h, front + 0.9, front + 2.1, CF + 7.6, CF + 9.4, sz * 9.9 - 0.6, sz * 9.9 + 0.6, GLOW,
            material="neon", collide=False)
    for k in range(8):
        sticker(h, "disc", front, 39.2, -10.5 + 3.0 * k, 1.1, 1.1, "x+", king["light"], d=0.24, edge=0.0)
    # the carpet down the terraces, with a gold hem
    lay(h, (62.0, 104.0, -7.0, 7.0), king["main"], lift=0.06)
    lay(h, (62.0, 104.0, -8.4, -7.0), GOLD, lift=0.05)
    lay(h, (62.0, 104.0, 7.0, 8.4), GOLD, lift=0.05)
    for a, c in ((-23.0, -16.0), (16.0, 23.0)):
        for y in (17.0, 24.0):
            panel(h, u, y, (a + c) / 2.0, 6.8, 6.8, "x+", CASTLE, decal="popup_brick", d=0.06)
    # the pull tab that works the drawbridge there isn't any more
    box(h, u + 1.6, u + 9.0, CF, CF + 0.07, 17.0, 22.0, EDGE, collide=False, decal="popup_tab", dw=True)


def _towers(b, h: Half) -> None:
    """The corner towers: folded card, the crease down the middle of every
    face; the room at the top is where the ribbon is tied."""
    u0, u1, z0, z1 = TOWER
    king = ours(h)
    for sz in (-1, 1):
        za, zb = sorted((sz * z0, sz * z1))
        zc = (za + zb) / 2.0
        box(h, u0, u1, CF, ROOF, za, zb, CASTLE)
        box(h, u0 - 0.5, u1 + 0.5, ROOF - 2.4, ROOF - 1.6, za - 0.5, zb + 0.5, GOLD, collide=False)
        # the way across from the roof
        lo, hi = sorted((sz * MUSTER_Z, sz * z0))
        box(h, u0 + 1.0, u1 - 1.0, ROOF - 1.4, ROOF, lo, hi, CASTLE_SHADE, studs=True)
        # the room on top: four corner posts, a lintel, the roof
        for x0, x1 in ((u0, u0 + 1.6), (u1 - 1.6, u1)):
            for a, c in ((za, za + 1.6), (zb - 1.6, zb)):
                box(h, x0, x1, ROOF, ROOF + 10.6, a, c, CASTLE)
        box(h, u0, u1, ROOF + 10.6, ROOF + 12.4, za, zb, CASTLE)
        box(h, u0 - 0.6, u1 + 0.6, ROOF + 12.4, ROOF + 13.2, za - 0.6, zb + 0.6, GOLD)
        cone_roof(b, h.x((u0 + u1) / 2.0), zc, ROOF + 13.2, 15.6, 20.0, VIOLET)
        # rails where it is a long way down
        for x0, x1 in ((u0, u0 + 0.6), (u1 - 0.6, u1)):
            box(h, x0, x1, ROOF, ROOF + 3.0, za + 1.6, zb - 1.6, CASTLE)
        if sz > 0:
            box(h, u0 + 1.6, u1 - 1.6, ROOF, ROOF + 3.0, zb - 0.6, zb, CASTLE)
        # its windows, and lace over the drop
        side = "z+" if sz > 0 else "z-"
        for facing, x, z in (("x+", u1, zc), ("x-", u0, zc), (side, (u0 + u1) / 2.0, zb if sz > 0 else za)):
            panel(h, x, 21.6, z, 4.0, 6.6, facing, king["dark"], decal="popup_window", d=0.14)
            for da in (-4.0, 0.0, 4.0):
                dx, dz = (0.0, da) if facing[0] == "x" else (da, 0.0)
                panel(h, x + dx, ROOF - 3.6, z + dz, 3.9, 2.6, facing, EDGE, decal="popup_lace", d=0.05,
                      alpha=-1.0)


def _battlements(b, h: Half) -> None:
    px = PLINTH[0]
    for at, lo, hi in ((px - 1.0, -MUSTER_Z, -15.6), (px - 1.0, 15.6, MUSTER_Z)):
        kit.crenels(b, "z", h.x(at), lo, hi, ROOF, CASTLE, every=4.2, size=2.4, height=3.0, thickness=1.6)
    for sz in (-1, 1):
        kit.crenels(b, "x", sz * (MUSTER_Z - 1.0), *h.xs(HALL_X + 1.0, 45.0), ROOF, CASTLE, every=4.8,
                    size=2.6, height=3.0, thickness=1.6)
        kit.crenels(b, "x", sz * (HALL_Z - 1.0), *h.xs(13.6, HALL_X), ROOF, CASTLE, every=4.7, size=2.6,
                    height=3.0, thickness=1.6)
        kit.crenels(b, "z", h.x(HALL_X - 1.0), *sorted((sz * MUSTER_Z, sz * (HALL_Z - 2.0))), ROOF, CASTLE,
                    every=4.2, size=2.4, height=3.0, thickness=1.6)
    # round the hole the stair comes up through
    x0, x1, z0, z1 = ROOF_HOLE
    for a, c, d, e in ((x0 - 0.8, x0, z0 - 0.8, z1), (x1, x1 + 0.8, z0 - 0.8, z1), (x0, x1, z0 - 0.8, z0)):
        box(h, a, c, ROOF, ROOF + 2.8, d, e, CASTLE)
    # where to walk for the ribbon
    runner = ours(h)["main"]
    box(h, 13.0, 57.0, ROOF, ROOF + 0.05, -4.6, -0.6, runner, collide=False)
    box(h, 49.4, 54.6, ROOF, ROOF + 0.05, -32.8, -4.6, runner, collide=False)
    for z in (-10.0, -16.0, -22.0, -28.0):
        box(h, 51.6, 52.4, ROOF + 0.05, ROOF + 0.1, z - 1.4, z + 1.4, GOLD, collide=False)


def _keep(b: kit.RelayArea) -> None:
    """The keep on the roof: a clock on every side (it is always story time),
    the belfry, the tallest roof in the book."""
    r, y0, y1 = 9.0, ROOF, 55.0
    box(b, -r, r, y0, y1, -r, r, CASTLE)
    for y, over in ((38.4, 0.5), (y1 - 0.8, 1.0)):
        box(b, -r - over, r + over, y, y + 0.9, -r - over, r + over, GOLD)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(b, *sorted((sx * r, sx * (r + 1.4))), y0, y1 + 3.0, *sorted((sz * r, sz * (r + 1.4))),
                CASTLE_SHADE)
            b.cone([sx * (r + 0.7), y1 + 6.0, sz * (r + 0.7)], [4.0, 6.0, 4.0], VIOLET, collide=False)
            box(b, *sorted((sx * (r - 2.0), sx * r)), y1 + 0.1, y1 + 9.6, *sorted((sz * (r - 2.0), sz * r)),
                CASTLE)
    for facing in ("x+", "x-", "z+", "z-"):
        ox, oz = OUT[facing]
        sticker(b, "disc", ox * r, 47.0, oz * r, 11.0, 11.0, facing, "#fff6e0", decal="popup_clock",
                edge=0.6, core=GOLD)
        for da in (-5.6, 5.6):
            panel(b, ox * r + (da if oz else 0.0), 34.4, oz * r + (da if ox else 0.0), 3.4, 5.6, facing,
                  VIOLET_DARK, decal="popup_window", d=0.14)
        for k in range(4):
            da = -6.0 + 4.0 * k
            panel(b, ox * r + (da if oz else 0.0), y1 - 2.4, oz * r + (da if ox else 0.0), 3.9, 2.6, facing,
                  EDGE, decal="popup_lace", d=0.05, alpha=-1.0)
    top = y1 + 9.6
    box(b, -r - 0.8, r + 0.8, top, top + 1.4, -r - 0.8, r + 0.8, GOLD)
    cone_roof(b, 0.0, 0.0, top + 1.4, 23.0, 27.0, VIOLET)


def _hall_dressing(b, h: Half) -> None:
    """What is in the great hall and the muster hall."""
    king = ours(h)
    px = PLINTH[0]
    # a runner from the hall to the gate, the way out in the team's colour
    box(h, 24.0, px, CF, CF + 0.05, -5.0, 5.0, king["main"], collide=False)
    for zz in (-5.7, 5.0):
        box(h, 24.0, px, CF, CF + 0.05, zz, zz + 0.7, GOLD, collide=False)
    kit.strip_light(b, h.x(42.0), -14.0, WALLS, 28.0, "x", GLOW)
    kit.strip_light(b, h.x(42.0), 14.0, WALLS, 28.0, "x", GLOW)
    kit.strip_light(b, h.x(11.0), 0.0, WALLS, 56.0, "z", GLOW)
    notice(h, px - 2.0, CF + 13.2, 0.0, "the %s chapter" % h.team, 2.3, "x-", d=0.3, rim=king["main"])
    # stitched banners down the walls between the lamps
    for zz, facing in ((-MUSTER_Z + 2.0, "z+"), (MUSTER_Z - 2.0, "z-")):
        for u in (26.6, 45.0, 53.0):
            panel(h, u, CF + 9.4, zz, 4.2, 9.0, facing, king["main"], decal="popup_stitch", d=0.12)
            sticker(h, "disc", u, CF + 10.6, zz + (0.12 if facing == "z+" else -0.12), 2.8, 2.8, facing,
                    GOLD, d=0.2, edge=0.0)
    # a dado of printed card, a frieze over it, and stars on the ceiling
    for zz, facing in ((-MUSTER_Z + 2.0, "z+"), (MUSTER_Z - 2.0, "z-")):
        s = 1.0 if facing == "z+" else -1.0
        for a, c in ((24.0, 30.0), (41.0, 58.0)):
            box(h, a, c, CF, CF + 4.2, *sorted((zz, zz + s * 0.1)), king["light"], collide=False)
            box(h, a, c, CF + 4.2, CF + 4.6, *sorted((zz, zz + s * 0.16)), GOLD, collide=False)
        box(h, 24.0, 58.0, WALLS - 2.0, WALLS - 0.8, *sorted((zz, zz + s * 0.12)), king["main"], collide=False)
        for k in range(8):
            sticker(h, "star", 26.4 + 4.2 * k, WALLS - 1.4, zz + s * 0.12, 0.9, 0.9, facing, GOLD, d=0.1, edge=0.0)
    for a, c in ((-21.8, -8.4), (8.4, 21.8)):
        box(h, px - 2.1, px - 2.0, CF, CF + 3.6, a, c, king["light"], collide=False)
        box(h, px - 2.16, px - 2.0, CF + 3.6, CF + 4.0, a, c, GOLD, collide=False)
    for a, c in ((24.0, 35.4), (35.4, 46.8), (46.8, 58.0)):
        for d, e in ((-22.0, -7.4), (-7.4, 7.4), (7.4, 22.0)):
            box(h, a + 0.2, c - 0.2, WALLS - 0.1, WALLS, d + 0.2, e - 0.2, king["dark"], collide=False, decal="popup_quilt_stars", dw=True)
    for k in range(5):
        for a, c in ((0.2, 12.8), (13.2, 21.8)):
            if a > 1.0 and k < 3:
                continue                # (the stair goes up there)
            z = -31.6 + 12.7 * k
            box(h, a, c, WALLS - 0.1, WALLS, z + 0.2, z + 12.5, VIOLET_DARK, collide=False, decal="popup_quilt_stars", dw=True)
    # the back wall says whose hall it is
    sticker(h, "disc", HALL_X, CF + 11.6, -10.0, 8.0, 8.0, "x+", king["main"], core=GOLD, edge=0.5, d=0.4,
            decal="popup_%s" % ("ember" if h.team == "red" else "frost"))
    words(h, HALL_X, CF + 13.0, 9.0, "to the great hall", 1.7, "x+")
    # racks of the team's arms: pencils, brushes and safety scissors
    for sz in (-1, 1):
        z0, z1 = sorted((sz * 21.9, sz * 19.6))
        box(h, 43.0, 56.0, CF, CF + 2.2, z0, z1, KRAFT, studs=True)
        for k in range(5):
            uu = 44.6 + k * 2.4
            zc = (z0 + z1) / 2.0
            h.cyl(uu, CF + 2.2 + 3.0, zc, 0.7, 6.0, 0.7, (king["main"], GOLD, king["light"])[k % 3],
                  collide=False)
            h.cone(uu, CF + 8.2 + 0.7, zc, 0.7, 1.4, 0.7, "#e8c890", collide=False)
    # the great hall: carpet, and the paper engineer's notes on the bare card
    box(h, 0.0, 13.0, CF, CF + 0.05, -6.0, 6.0, VIOLET, collide=False)
    for zz in (-6.7, 6.0):
        box(h, 0.0, 13.0, CF, CF + 0.05, zz, zz + 0.7, GOLD, collide=False)
    words(h, 22.0, CF + 13.6, 9.0, "fold up. crease well", 1.5, "x-")
    words(h, 22.0, CF + 7.0, 24.0, "tab a", 1.8, "x-")
    words(h, 22.0, CF + 5.0, 24.0, "in slot b", 1.8, "x-")
    for zz in (-25.0,):
        panel(h, 22.0, CF + 9.4, zz, 7.0, 11.0, "x-", king["main"], decal="popup_stitch", d=0.14)
        sticker(h, "disc", 21.86, CF + 11.0, zz, 4.6, 4.6, "x-", king["dark"], core=GOLD, edge=0.4, d=0.3,
                decal="popup_%s" % ("ember" if h.team == "red" else "frost"))
    for sz in (-1, 1):
        # benches of stacked gold card, potted honeycomb trees by the doors
        z0, z1 = sorted((sz * 31.4, sz * 28.6))
        box(h, 9.4, 12.6, CF, CF + 2.6, z0, z1, KRAFT, studs=True)
        part = h.sphere(11.0, CF + 5.4, sz * 30.0, 4.6, 5.6, 4.6, king["light"], collide=False,
                        decal="popup_comb")
        part["dw"] = 1


def _vault(b, h: Half) -> None:
    """The vault under the castle: the book's signatures, sewn together with
    thread as thick as your arm; the worm's front door."""
    king = ours(h)
    x = VAULT_X
    for z in (-42.0, -24.0, 24.0, 42.0):
        box(h, x - 1.6, x, 0.0, VAULT_H, z - 1.6, z + 1.6, CASTLE)
        box(h, 5.8 if abs(z) < 30 else 0.0, x - 1.6, VAULT_H - 1.2, VAULT_H, z - 1.6, z + 1.6, CASTLE)
        box(h, x - 1.76, x - 1.6, 0.0, VAULT_H - 1.2, z - 0.5, z + 0.5, GOLD, collide=False)
    for z in (-33.0, -16.0, 16.0, 33.0):
        # the thread, in and out of the fold
        for y in (3.0, 7.0):
            box(h, x - 0.5, x, y, y + 1.0, z - 3.6, z + 3.6, king["ink2"])
        kit.strip_light(b, h.x(9.0), z, VAULT_H, 6.0, "z", GLOW)
    # the worm's door: a frame, a mat, and he is in
    for z0, z1 in ((-9.8, -8.0), (8.0, 9.8)):
        box(h, x - 0.5, x, 0.0, VAULT_H, z0, z1, KRAFT)
        box(h, x - 0.66, x - 0.5, 1.0, VAULT_H - 2.4, z0 + 0.5, z1 - 0.5, GOLD, collide=False)
    notice(h, x, VAULT_H - 1.1, 0.0, "the bookworm is in", 1.7, "x-", back=GLOW, d=0.4, rim=KRAFT)
    box(h, 10.0, 15.0, 0.0, 0.08, -4.0, 4.0, "#8a5a34", collide=False)
    box(h, 11.0, 14.0, 0.08, 0.14, -3.2, 3.2, king["light"], collide=False)


# =================================================================== the O
def _gate(b, h: Half) -> None:
    """The illuminated initial: a capital as big as a house, gold leaf and
    vines, and the way into the story is through the middle of it."""
    king = ours(h)
    u, d = GATE_U, 5.0
    half, high = 14.0, 28.0
    hole, sill, top = 5.6, 1.0, 14.0
    shape = [(-half, -hole, 0.0, high), (hole, half, 0.0, high), (-hole, hole, top, high),
             (-hole, hole, 0.0, sill), (-hole, -hole + 2.0, top - 1.8, top), (hole - 2.0, hole, top - 1.8, top)]
    stand_x(h, u, d, shape, king["dark"])
    shade(h, u - d / 2.0, u + d / 2.0, -half, half)
    for facing, at in (("x-", u - d / 2.0), ("x+", u + d / 2.0)):
        s = -1.0 if facing == "x-" else 1.0

        def leaf(y0, y1, z0, z1, c, t, **kw):
            a = sorted((at, at + s * t))
            box(h, a[0], a[1], y0, y1, z0, z1, c, collide=False, **kw)
        # the gold frame, the letter itself round the hole, vines in the corners
        for y0, y1, z0, z1 in ((0.0, high, -half, -half + 1.5), (0.0, high, half - 1.5, half),
                               (high - 1.5, high, -half + 1.5, half - 1.5)):
            leaf(y0, y1, z0, z1, GOLD, 0.16, material="metal")
        o = 3.4
        for y0, y1, z0, z1 in ((3.0, top + o - 2.0, -hole - o, -hole), (3.0, top + o - 2.0, hole, hole + o),
                               (top, top + o, -hole - 0.6, hole + 0.6), (0.0, 3.0, -hole - 1.8, -hole),
                               (0.0, 3.0, hole, hole + 1.8)):
            leaf(y0, y1, z0, z1, EDGE, 0.17)
        for zz, flip in ((-7.6, 0.0), (7.6, math.pi)):
            panel(h, at, 22.0, zz, 9.4, 9.0, facing, king["dark"], decal="popup_vine", d=0.1)
        for zz, yy, sh, c in ((0.0, 23.0, "flower", GOLD), (-11.2, 7.0, "leaf", king["light"]),
                              (11.2, 7.0, "leaf", king["light"]), (-11.2, 13.4, "flower", king["ink2"]),
                              (11.2, 13.4, "flower", king["ink2"])):
            sticker(h, sh, at, yy, zz, 2.8 if sh == "leaf" else 4.0, 5.4 if sh == "leaf" else 4.0, facing, c,
                    d=0.4, edge=0.3)
    # a finial on top, and how it is stuck down
    cut(h, "sun" if h.team == "red" else "moon", u, high, 0.0, 11.0 if h.team == "red" else 7.7, 11.0, "x+",
        GOLD if h.team == "red" else "#dfe8ff", dec="sun" if h.team == "red" else "moon", d=1.0)
    for facing_u in (u - 4.2, u + 4.2):
        tabs(h, facing_u, -9.5, 7.0)
        tabs(h, facing_u, 9.5, 7.0)


# ================================================================ the shout
def glyph(ch: str, w: float, hgt: float, s: float, low: float = 1.2, mid: float = 8.6
          ) -> List[Rect]:
    """A letter as boxes ``(a0, a1, y0, y1)``.  All of them are the same seen
    from behind; the O's foot is sunk in the page so that it can be run
    through, and the H and the A have their bars over head height."""
    n = 1.4
    ring = [(0.0, s, 0.0, hgt - n), (w - s, w, 0.0, hgt - n), (s, w - s, hgt - s, hgt),
            (n, s, hgt - n, hgt), (w - s, w - n, hgt - n, hgt)]
    if ch == "O":
        return ring + [(s, w - s, 0.0, low)]
    if ch == "A":
        return ring + [(s, w - s, mid, mid + s * 0.8)]
    if ch == "T":
        return [(0.0, w, hgt - s, hgt), ((w - s) / 2.0, (w + s) / 2.0, 0.0, hgt - s)]
    if ch == "H":
        return [(0.0, s, 0.0, hgt), (w - s, w, 0.0, hgt), (s, w - s, mid, mid + s)]
    # W
    return [(0.0, s, 0.0, hgt), (w - s, w, 0.0, hgt), (s, w - s, 0.0, s),
            ((w - s) / 2.0, (w + s) / 2.0, s, hgt * 0.7)]


def _shout(b, h: Half) -> None:
    """THE SHOUT: the loudest line in the book, in letters you can run through.
    TOO HOT / TO HOOT -- it reads the same from the castle and from the lair,
    on both pages.  Between the two lines lesser noises make a maze of it."""
    king = ours(h)
    layers = king["layers"]
    w, hgt, s, pitch = 13.0, 17.0, 3.0, 15.4
    for u, word, warm in ((ROW_A, "TOOHOT", 0), (ROW_B, "TOHOOT", 1)):
        # each line is stuck down along a strip of its own
        sheet(h, u - 5.6, u + 5.6, -47.6, 47.6, 0.8, 0.8, king["page2"])
        for k in range(8):
            z = -42.0 + 12.0 * k
            box(h, u - 5.4, u - 3.0, 0.8, 0.84, z - 4.0, z + 4.0, EDGE, collide=False, decal="popup_tab", dw=True)
        for k, ch in enumerate(word):
            zc = (2.5 - k) * pitch
            stand_x(h, u, 4.4, [(zc - w / 2.0 + a0, zc - w / 2.0 + a1, y0 + 0.8, y1 + 0.8)
                                for a0, a1, y0, y1 in glyph(ch, w, hgt, s)], layers[(k + warm) % 5],
                    base=0.8)
    # the asides, along the lane: WOW and AHA
    w2, h2, s2, p2 = 9.4, 12.4, 2.2, 10.8
    for zc, word, warm in ((-23.4, "WOW", 2), (23.4, "AHA", 1)):
        for k, ch in enumerate(word):
            uc = (ROW_A + ROW_B) / 2.0 + (k - 1) * p2
            stand_z(h, zc, 3.0, [(uc - w2 / 2.0 + a0, uc - w2 / 2.0 + a1, y0, y1)
                                 for a0, a1, y0, y1 in glyph(ch, w2, h2, s2, low=1.0, mid=8.6)],
                    layers[(k + warm) % 5])
        shade(h, (ROW_A + ROW_B) / 2.0 - 15.6, (ROW_A + ROW_B) / 2.0 + 15.6, zc - 1.4, zc + 1.4)
    # a fallen O, lying where it dropped, and the sorts it spilled
    o, t = 6.4, 2.4
    cu, cz = 143.0, 0.0
    shade(h, cu - o, cu + o, cz - o, cz + o)
    for r, e in (((cu - o, cu + o, cz - o, cz - o + t), 0.35), ((cu - o, cu + o, cz + o - t, cz + o), 0.35),
                 ((cu - o, cu - o + t, cz - o + t, cz + o - t), 0.31), ((cu + o - t, cu + o, cz - o + t, cz + o - t), 0.31)):
        sheet(h, r[0], r[1], r[2], r[3], 3.4, 3.4, layers[1], edge=e)
    for u, z, size, ch in ((132.0, -12.0, 5.0, "t"), (152.6, 11.0, 5.4, "o"), (152.0, -13.6, 4.4, "h"),
                           (132.6, 13.0, 4.6, "w"), (132.4, 35.0, 5.2, "a"), (150.0, 38.4, 5.6, "u"),
                           (153.6, -36.0, 5.2, "e"), (133.4, -39.0, 5.6, "g"), (174.4, 20.4, 4.8, "x"),
                           (174.4, -20.4, 4.8, "m"), (112.6, 27.0, 4.6, "k"), (112.6, -27.0, 4.6, "z")):
        shade(h, u - size / 2, u + size / 2, z - size / 2, z + size / 2)
        block(h, u, z, size, ch, (layers[0], king["pale"], layers[1])[int(u + z) % 3])
    block(h, 150.0, 38.4, 3.6, "p", king["pale"], y=5.6)
    block(h, 133.4, -39.0, 3.4, "b", layers[1], y=5.6)
    # what the shouting looks like
    for u, z, facing, c, s_ in ((ROW_A + 3.2, 24.0, "x+", GOLD, 1.0), (ROW_B - 3.2, -24.6, "x-", king["ink2"], 0.9)):
        cut(h, "burst", u, 18.4, z, 13.0 * s_, 9.0 * s_, facing, c, d=0.6)
        words(h, u + (0.3 if facing == "x+" else -0.3), 18.4 + 4.5 * s_, z, "hoo!" if h.team == "blue" else "hot!",
              4.0 * s_, facing)


# ================================================================= the flats
def _crease(b, h: Half) -> None:
    """The crease: somebody folded the page here once, and it never lay flat
    again.  What people leave in books is lying in it."""
    king = ours(h)
    um = (CREASE[0] + CREASE[1]) / 2.0
    for z in range(-42, 43, 7):
        box(h, um - 0.25, um + 0.25, -2 * R, -2 * R + 0.05, z - 2.0, z + 2.0, king["ink"], collide=False)
    # a paper clip across it each side, and the middle has a bus ticket
    for z in (-24.0, 24.0):
        for x0, x1, z0, z1 in ((180.6, 194.4, z - 3.0, z - 2.2), (180.6, 194.4, z + 2.2, z + 3.0),
                               (180.6, 181.4, z - 2.2, z + 2.2), (193.6, 194.4, z - 2.2, z + 0.4),
                               (184.4, 193.6, z - 0.4, z + 0.4)):
            box(h, x0, x1, -0.7, 0.1, z0, z1, STEEL, material="metal")
    box(h, 178.0, 197.0, 0.0, 0.5, -5.0, 5.0, king["pale"], studs=True)
    for z0, z1 in ((-4.2, -3.4), (3.4, 4.2)):
        box(h, 178.6, 196.4, 0.5, 0.55, z0, z1, king["main"], collide=False)
    for s in (-1, 1):
        box(h, um + s * 6.6 - 0.2, um + s * 6.6 + 0.2, 0.5, 0.55, -3.2, 3.2, king["main"], collide=False)
    story(b, h.x(um) - text_width("admit one", 3.2) / 2.0, 0.0, "admit one", 3.2, y=0.5)


def _flats(b, h: Half) -> None:
    """Rows of scenery in front of the lair, as in a toy theatre: flames on
    the ember page, breaking ice on the frost page.  Dodge between them."""
    king = ours(h)
    kind = "flame" if h.team == "red" else "ice"
    rows = ((200.0, 0.0, ((-60.0, -36.0), (-24.0, 6.0), (18.0, 42.0), (52.0, 64.0)), 1, 7.4),
            (209.0, 0.0, ((-52.0, -40.0), (-32.0, -14.0), (-4.0, 24.0), (34.0, 58.0)), 2, 8.0),
            (219.0, R, ((-37.0, -26.0), (-16.0, -4.0), (8.0, 26.0)), 3, 7.0))
    for u, y, segs, tone, tall in rows:
        for a, c in segs:
            shade(h, u - 0.8, u + 0.8, a, c, y)
            # the batten it stands on, the card, and the row of cut-outs over it
            for side in (-1.6, 1.0):
                box(h, u + side, u + side + 0.6, y, y + 0.5, a - 0.6, c + 0.6, WOOD, collide=False)
            stand_x(h, u, 1.6, [(a, c, y, y + 3.4)], king["layers"][tone], base=y)
            n = max(1, int(round((c - a) / 13.0)))
            w = (c - a) / n
            for k in range(n):
                cut(h, kind, u, y + 3.2, a + w * (k + 0.5), w + 0.3, tall + (k % 2) * 0.9, "x-",
                    king["layers"][tone], dec=kind, d=1.0)
            solid(h, u - 0.5, u + 0.5, y + 3.4, y + 5.9, a + 0.4, c - 0.4)


# =================================================================== lair
def _lair(b, h: Half) -> None:
    """The last line of the story: a cave cut through sheet after sheet of
    card, like a peepshow, the flag near the back of it."""
    king = ours(h)
    red = h.team == "red"
    u0, u1, z0, z1 = LAIR
    y = LAIR_Y
    top = y + LAIR_H
    layers = king["layers"]
    frames = ((227.0, 27.0, 20.0), (237.0, 25.0, 18.0), (249.0, 22.6, 16.0), (275.0, 18.0, 13.4),
              (282.0, 13.0, 10.8))
    for k, (u, half, high) in enumerate(frames):
        out = z1 if k == 0 else z1 - 2.0        # (the others stand between the side walls)
        stand_x(h, u, 1.8, [(-out, -half, y, top), (half, out, y, top), (-half, half, y + high, top),
                            (-half, -half + 6.0, y + high - 2.0, y + high),
                            (half - 6.0, half, y + high - 2.0, y + high),
                            (-half, -half + 2.6, y + high - 4.4, y + high - 2.0),
                            (half - 2.6, half, y + high - 4.4, y + high - 2.0)], layers[k], base=y)
    # the sides are folded like a concertina; doors through them, and the
    # gallery's up on the north
    for sz in (-1, 1):
        zc = sz * (z1 - 1.0)
        holes = [(*h.xs(239.0, 247.2), y - 1.0, y + 10.0)]
        if sz < 0:
            holes.append((*h.xs(LANDING[0] + 1.0, LANDING[1] - 1.0), GALLERY_Y - 0.01, top + 1.0))
        kit.holed_wall(b, "x", zc, 2.0, *h.xs(u0 + 1.9, u1), y, top, layers[1], holes=holes)
        for k in range(6):
            uu = 251.0 + 6.6 * k if k else 232.0
            if sz < 0 and LANDING[0] - 2.0 < uu < LANDING[1] + 2.0:
                continue
            zz = sorted((sz * z1, sz * (z1 + 0.9)))
            box(h, uu, uu + 3.2, y, top, zz[0], zz[1], layers[2])
        # a frame round the side door, a lamp over it
        face = sorted((sz * z1, sz * (z1 + 0.5)))
        for a, c, ya, yb in ((237.8, 239.0, y, y + 10.0), (247.2, 248.4, y, y + 10.0), (237.8, 248.4, y + 10.0, y + 11.2)):
            box(h, a, c, ya, yb, face[0], face[1], GOLD, collide=False)
        cut(h, "flame" if red else "ice", 243.1, y + 11.2, sz * (z1 + 0.3), 11.0, 6.0, "z+" if sz > 0 else "z-",
            layers[0], dec="flame" if red else "ice", d=0.5)
    box(h, u1 - 2.0, u1, y, top, z0 + 2.0, z1 - 2.0, layers[5])
    # the lid: the hill the beast sits on
    box(h, u0, u1, top, top + R, z0, z1, layers[1], studs=True)
    for k, inset in enumerate((5.0, 11.0, 17.0)):
        sheet(h, u0 + inset * 0.8, u1 - inset * 0.5, z0 + inset, z1 - inset, top + R * (k + 2), R,
              layers[2 + k])
    # its front edge: the same flames, or ice, cut taller
    kind = "flame" if red else "ice"
    for zc, w, hgt, tone, du in ((-23.0, 22.0, 13.0, 0, 0.0), (0.0, 24.0, 9.0, 0, 0.0), (23.0, 22.0, 13.0, 0, 0.0),
                                 (-12.0, 22.0, 15.0, 2, 2.0), (12.0, 22.0, 15.0, 2, 2.0)):
        cut(h, kind, u0 + 1.0 + du, top + R - 0.2, zc, w, hgt, "x-", layers[tone], dec=kind, d=0.8)
    for sz in (-1, 1):
        for uc, w, hgt, tone in ((246.0, 24.0, 10.0, 1), (270.0, 24.0, 12.0, 2)):
            cut(h, kind, uc, top + R - 0.2, sz * (z1 - 1.2), w, hgt, "z+" if sz > 0 else "z-", layers[tone],
                dec=kind, d=0.8)
    # the gallery, over the flag
    box(h, 250.4, 273.4, GALLERY_Y - 1.0, GALLERY_Y, z0 + 2.0, -23.0, layers[0], studs=True)
    box(h, 250.4, 273.4, GALLERY_Y, GALLERY_Y + 2.6, -23.6, -23.0, GOLD)
    for k in range(5):
        panel(h, 252.7 + 4.6 * k, GALLERY_Y - 1.4, -23.0, 4.5, 2.6, "z+", EDGE, decal="popup_lace", d=0.05,
              alpha=-1.0)
    # the hatch's stair, its curb
    a, c, hz0, hz1 = HATCH
    h.flight_x(a, c, hz0, hz1, BURROW, y, king["pale"], fill=BURROW - 1.0, rise=R)
    box(h, a - 0.8, a, y, y + 2.4, hz0 - 0.8, hz1 + 0.8, KRAFT)
    for za, zb in ((hz0 - 0.8, hz0), (hz1, hz1 + 0.8)):
        box(h, a, c - 3.0, y, y + 2.4, za, zb, KRAFT)
    # the flag's plinth: the full stop at the end of the story
    fu, fz = FLAG
    sheet(h, fu - 9.0, fu + 9.0, fz - 9.0, fz + 9.0, y + R, R, GOLD)
    sheet(h, fu - 6.0, fu + 6.0, fz - 6.0, fz + 6.0, y + 2 * R, R, king["main"])
    h.cyl(fu, y + 2 * R + 0.12, fz, 8.6, 0.24, 8.6, king["neon"], material="neon", collide=False)
    b.flag(h.team, h.x(fu), y + 2 * R, fz)
    # the last line itself, on a page of its own, and the way up to it
    panel(h, u1 - 2.0, y + 6.0, 0.0, 25.0, 9.4, "x-", GOLD, d=0.1)
    panel(h, u1 - 2.04, y + 6.0, 0.0, 24.0, 8.4, "x-", CREAM, d=0.1)
    words(h, u1 - 2.14, y + 6.4, 0.0, "the end", 6.6, "x-")
    for a, c, d, e, colour in ((LAIR[0] - 0.8, fu - 9.4, -5.0, 5.0, king["main"]), (LAIR[0] - 0.8, fu - 9.4, -5.8, -5.0, GOLD),
                               (LAIR[0] - 0.8, fu - 9.4, 5.0, 5.8, GOLD)):
        box(h, a, c, y, y + 0.06, d, e, colour, collide=False)
    # cracks in the floor, and what shows through them
    for a, c, d, e in ((234.0, 246.0, -14.4, -14.0), (245.6, 246.0, -22.0, -14.4), (246.0, 252.0, -22.0, -21.6), (240.0, 240.4, -14.0, -9.0),
                       (264.0, 278.0, 14.0, 14.4), (270.0, 270.4, 14.4, 24.0), (264.0, 264.4, 12.0, 14.0), (278.0, 278.4, 8.0, 14.4),
                       (266.0, 280.0, -16.4, -16.0), (272.0, 272.4, -28.0, -16.4), (236.0, 236.4, -30.0, -14.4)):
        box(h, a, c, y, y + 0.05, d, e, king["neon"], collide=False, material="neon")
    # and along the walls, more of what the front is made of
    for sz in (-1, 1):
        for uu, w, hgt, tone in ((232.0, 9.0, 8.0, 2), (256.0, 14.0, 10.0, 3), (266.6, 14.0, 8.0, 2)):
            if sz < 0 and uu > 250.0:
                hgt *= 0.8
            cut(h, kind, uu, y, sz * (z1 - 2.5), w, hgt, "z-" if sz > 0 else "z+", layers[tone], dec=kind, d=0.5)
    # the hoard: what a dragon sleeps on, or what an owl has frozen
    for hu, hz, s in ((284.6, -24.0, 1.0), (284.6, 24.0, 1.0), (269.0, 27.6, 0.8)):
        for k, (w, d, t) in enumerate(((10.0, 9.0, 2.0), (6.6, 6.0, 1.8), (3.4, 3.2, 1.6))):
            foot = y + sum((2.0, 1.8, 1.6)[:k]) * s
            box(h, hu - w * s / 2, hu + w * s / 2, foot, foot + t * s, hz - d * s / 2, hz + d * s / 2,
                (GOLD, GOLD_DARK, GOLD)[k] if red else ("#dff2ff", "#a8d8f8", "#f6fcff")[k], studs=True,
                **({"material": "metal"} if red else {}))
        for k in range(4):
            sticker(h, "disc" if red else "gem", hu - 3.0 * s + 2.0 * k * s, y + (1.1 + 1.5 * (k % 2)) * s,
                    hz + (4.5 if k % 2 == 0 else 3.0) * s, 1.8, 1.8, "z+", GOLD if red else "#8ad0ff", d=0.34, edge=0.0)
    for uu, zz, w in ((262.0, 0.0, 24.0), (262.0, 24.0, 20.0)):
        kit.strip_light(b, h.x(uu), zz, top, w, "x", GLOW)
    kit.strip_light(b, h.x(243.0), 0.0, top, 40.0, "z", king["neon"])
    # what is pasted to the walls: the kingdom's own weather, cut out large
    for sz in (-1, 1):
        for uu, yy, s in ((232.0, 15.4, 4.4), (243.4, 17.4, 3.4), (256.4, 16.6, 5.0), (266.0, 19.4, 3.6), (271.0, 13.6, 4.0)):
            if sz < 0 and uu > 248.0:
                yy += 3.6
            sticker(h, "flame" if red else "snowflake", uu, y + yy - 3.0, sz * (z1 - 2.0), s * (0.72 if red else 1.1), s * (1.2 if red else 1.1),
                    "z-" if sz > 0 else "z+", (GOLD if yy < 17 else king["light"]) if red else ("#ffffff" if yy < 17 else "#8ad0ff"), d=0.4, edge=0.3)
    for zz, yy, s in ((-25.0, 9.0, 5.6), (-20.6, 17.0, 4.0), (25.0, 9.0, 5.6), (20.6, 17.0, 4.0)):
        sticker(h, "flame" if red else "snowflake", 274.1, y + yy, zz, s * (0.72 if red else 1.1), s * (1.2 if red else 1.1), "x-",
                king["light"] if red else "#8ad0ff", d=0.4, edge=0.3)
    # embers, or icicles, along the inner edges of the frames
    for u, half, high in frames[1:4]:
        for k in range(5):
            zz = -half + 7.4 + (2.0 * half - 14.8) * k / 4.0
            if red:
                box(h, u - 0.4, u + 0.4, y + high - 0.7, y + high, zz - 0.8, zz + 0.8, king["neon"], material="neon",
                    collide=False)
            else:
                b.add("icicle", [h.x(u), y + high - 1.5 - 0.3 * (k % 2), zz], [1.3, 3.0 + 0.6 * (k % 2), 1.3], "#dff4ff",
                      collide=False)


# ================================================================= the worm
def page_wall(h: Half, along: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float,
              holes: Sequence[Tuple[float, float, float]] = ()) -> None:
    """A wall of page edges, with openings ``(from, to, top)`` in it."""
    cursor, pieces = lo, []
    for a, e, top in sorted(holes):
        pieces += [(cursor, a, y0, y1), (a, e, min(top, y1), y1)]
        cursor = e
    pieces.append((cursor, hi, y0, y1))
    for a, e, ya, yb in pieces:
        if e - a < 1e-6 or yb - ya < 1e-6:
            continue
        if along == "x":
            box(h, a, e, ya, yb, at - t / 2.0, at + t / 2.0, EDGE, decal="popup_edges", dw=True)
        else:
            box(h, at - t / 2.0, at + t / 2.0, ya, yb, a, e, EDGE, decal="popup_edges", dw=True)


def _burrow(b, h: Half) -> None:
    """The bookworm's burrow, right through the thickness of the book: its
    walls are the edges of the pages he has eaten his way through."""
    king = ours(h)
    y, c = BURROW, CEIL

    def floor(x0, x1, z0, z1, colour=KRAFT):
        box(h, x0, x1, y - 1.0, y, z0, z1, colour, studs=True)

    def wall_x(z, x0, x1, holes=(), side=1):
        """A wall along u at ``z``, its thickness away from the room."""
        page_wall(h, "x", z + side * 0.8, 1.6, x0, x1, y, c, holes)

    def wall_z(u, z0, z1, holes=(), side=1):
        page_wall(h, "z", u + side * 0.8, 1.6, z0, z1, y, c, holes)

    # down from the vault
    h.flight_x(WELL[0], WELL[1], -TUN_Z, TUN_Z, 0.0, y, KRAFT, fill=y - 1.0, rise=R)
    for sz in (-1, 1):
        wall_x(sz * TUN_Z, WELL[0] - 2.0, READING[0] - 1.6,
               holes=[(62.0, 76.0, y + 9.4)] if sz < 0 else [(80.0, 94.0, y + 9.4)], side=sz)
    floor(WELL[1], READING[0], -TUN_Z, TUN_Z)
    # two little rooms cut out of paragraphs: his bedroom, his kitchen
    for u0, u1, sz in ((62.0, 76.0, -1), (80.0, 94.0, 1)):
        z0, z1 = sorted((sz * (TUN_Z + 1.6), sz * (TUN_Z + 13.0)))
        lo, hi = sorted((sz * TUN_Z, sz * (TUN_Z + 13.0)))
        floor(u0, u1, lo, hi, king["page2"])
        wall_x(sz * (TUN_Z + 13.0), u0 - 1.6, u1 + 1.6, side=sz)
        wall_z(u0, z0, z1, side=-1)
        wall_z(u1, z0, z1, side=1)
        back = sz * (TUN_Z + 13.0)
        facing = "z+" if sz < 0 else "z-"
        panel(h, (u0 + u1) / 2.0, y + 5.4, back, 13.0, 8.6, facing, CREAM, decal="popup_lines", d=0.08)
        for uu in (u0, u1):
            box(h, uu - 0.5, uu + 0.5, y, y + 9.4, *sorted((sz * (TUN_Z - 0.16), sz * TUN_Z)), GOLD, collide=False)
        box(h, u0 + 0.5, u1 - 0.5, y + 8.6, y + 9.4, *sorted((sz * (TUN_Z - 0.25), sz * TUN_Z)), GOLD, collide=False)
        kit.strip_light(b, h.x((u0 + u1) / 2.0), sz * (TUN_Z + 7.0), c, 9.0, "x", GLOW)
        if sz < 0:
            # a matchbox bed, a stamp for a picture
            box(h, u0 + 1.0, u0 + 9.0, y, y + 2.0, back + 0.4, back + 5.4, king["cloth"], studs=True)
            box(h, u0 + 1.4, u0 + 3.6, y + 2.0, y + 2.7, back + 1.0, back + 4.8, EDGE)
            box(h, u0 + 3.6, u0 + 8.8, y + 2.0, y + 2.4, back + 0.6, back + 5.2, king["light"], collide=False)
            panel(h, u1 - 3.4, y + 5.6, back + 0.08, 4.4, 4.4, facing, EDGE, decal="popup_stamp", d=0.12, alpha=-1.0)
        else:
            # a cotton reel table, a thimble of tea
            h.cyl(u0 + 7.0, y + 1.4, back - 4.6, 6.4, 0.7, 6.4, WOOD, studs=True)
            h.cyl(u0 + 7.0, y + 0.55, back - 4.6, 3.6, 1.1, 3.6, king["ink2"])
            h.cyl(u0 + 7.0, y + 2.4, back - 4.6, 1.6, 1.3, 1.6, STEEL, material="metal")
            box(h, u1 - 3.4, u1 - 0.4, y, y + 5.6, back - 3.4, back - 0.4, WOOD_DARK)
            panel(h, u1 - 1.9, y + 3.0, back - 3.4, 2.8, 4.6, "z-", EDGE, decal="popup_shelf", d=0.1)

    # the reading room
    rx0, rx1, rz0, rz1 = READING
    floor(rx0, rx1, rz0, rz1, WOOD_PALE)
    wall_z(rx0, rz0 - 1.6, rz1 + 1.6, holes=[(-TUN_Z, TUN_Z, c + 1.0)], side=-1)
    wall_z(rx1, rz0 - 1.6, rz1 + 1.6, holes=[(-TUN_Z, TUN_Z, c + 1.0)], side=1)
    wall_x(rz0, rx0, rx1, holes=[(SPUR[0], SPUR[1], c + 1.0)], side=-1)
    wall_x(rz1, rx0, rx1, holes=[(CELLAR[0], CELLAR[1], c + 1.0)], side=1)
    _reading_room(b, h)

    # on to the lair
    floor(rx1, PANTRY[0], -TUN_Z, TUN_Z)
    for sz in (-1, 1):
        wall_x(sz * TUN_Z, rx1 + 1.6, PANTRY[0], side=sz)
    p0, p1, q0, q1 = PANTRY
    floor(p0, p1, q0, q1, king["page2"])
    wall_x(q0, p0, p1 + 1.6, side=-1)
    wall_x(q1, p0 - 1.6, HATCH[1], side=1)
    wall_z(p0, TUN_Z + 1.6, q1, side=-1)
    wall_z(p1, q0, HATCH[2] - 1.6, side=1)
    wall_x(HATCH[2], p1, HATCH[1], side=-1)
    # what he is putting by for the winter: jars of full stops
    for k in range(4):
        zz = -6.2 + 3.1 * k
        h.cyl(p1 - 2.0, y + 1.5, zz, 2.4, 3.0, 2.4, "#dff2ff", material="glass", alpha=0.45)
        h.cyl(p1 - 2.0, y + 1.0, zz, 1.9, 1.8, 1.9, (INK, king["ink"], GOLD, VIOLET)[k], collide=False)
        h.cyl(p1 - 2.0, y + 3.2, zz, 2.1, 0.5, 2.1, KRAFT, collide=False)
    words(h, p1, y + 7.4, 0.0, "full stops", 1.6, "x-")
    words(h, p0 + 8.0, y + 8.6, q1, "to the last line", 1.5, "z-")
    for uu, zz, w, ax in ((55.0, 0.0, 12.0, "x"), (78.0, 0.0, 12.0, "x"), (99.0, 0.0, 8.0, "x"), (175.0, 0.0, 14.0, "x"),
                          (200.0, 0.0, 14.0, "x"), (222.0, 8.0, 16.0, "z"), (36.0, 0.0, 0.0, "")):
        if w:
            kit.strip_light(b, h.x(uu), zz, c, w, ax, GLOW)
    # glow-ink along the skirting: this way
    for sz in (-1, 1):
        for a, e in ((44.0, 61.4), (94.8, 104.0), (164.0, 213.0)) if sz > 0 else ((44.0, 61.4), (76.8, 104.0), (164.0, 213.0)):
            zz = sorted((sz * TUN_Z, sz * (TUN_Z - 0.17)))
            box(h, a, e, y + 0.6, y + 1.0, zz[0], zz[1], king["neon"], collide=False, material="neon")
    # paragraphs he has not got to yet
    for u, sz in ((54.0, 1), (54.0, -1), (86.0, -1), (68.0, 1), (100.0, 1), (100.0, -1), (171.0, 1), (171.0, -1), (187.0, 1),
                  (187.0, -1), (203.0, 1), (203.0, -1)):
        panel(h, u, y + 6.2, sz * TUN_Z, 9.0, 7.4, "z-" if sz > 0 else "z+", CREAM, decal="popup_lines", d=0.07)
    # and overhead, the other side of the page you were just walking on
    for u in (49.0, 63.0, 85.0, 107.5 - 4.0, 168.0, 186.0, 208.5):
        box(h, u - 5.5, u + 5.5, c - 0.12, c, -6.4, 6.4, CREAM, collide=False, decal="popup_lines", dw=True)

    # the first thing he ate, and what he made of it
    for u, sz, dy, text in ((99.0, -1, 8.6, "chapter one"), (181.0, 1, 8.8, "chapter nine"), (181.0, 1, 2.6, "in which there is digging"),
                            (196.0, -1, 2.4, "this way to the end"), (52.0, 1, 2.2, "please do not read the walls")):
        words(h, u, y + dy, sz * (TUN_Z - 0.08), text, 1.5 if dy > 4.0 else 1.3, "z-" if sz > 0 else "z+")
    # bookmarks somebody lost, hanging down through the page
    for k, (u, zz, l) in enumerate(((58.0, 4.0, 3.6), (72.0, -4.4, 4.4), (91.0, 5.0, 3.2), (102.0, -3.0, 4.0), (168.0, 4.4, 3.8),
                                    (179.0, -4.8, 4.4), (193.0, 3.6, 3.4), (207.0, -3.8, 4.2), (120.0, 1.0, 3.6), (147.0, 3.0, 3.2))):
        c0 = (king["main"], GOLD, VIOLET)[k % 3]
        box(h, u - 0.8, u + 0.8, c - l, c, zz - 0.05, zz + 0.05, c0, collide=False)
        box(h, u - 0.8, u + 0.8, c - l + 0.5, c - l + 0.9, zz - 0.09, zz + 0.09, EDGE, collide=False)
    # glow-ink: dashes along both walls, for anyone who came without a lamp
    for sz in (-1, 1):
        for a, e in ((45.0, 61.0), (77.0, 104.0)) if sz < 0 else ((45.0, 79.0), (95.0, 104.0)):
            n = int((e - a) / 4.0)
            for k in range(n):
                zz = sorted((sz * TUN_Z, sz * (TUN_Z - 0.14)))
                box(h, a + 4.0 * k, a + 4.0 * k + 2.2, y + 9.8 + 0.5 * math.sin(k * 1.1), y + 10.1 + 0.5 * math.sin(k * 1.1), zz[0], zz[1],
                    (king["neon"], GLOW)[k % 2], collide=False, material="neon")

    # the way out north, up into the tear
    s0, s1 = SPUR
    floor(s0, s1, SLOT_Z[1], rz0, king["page2"])
    wall_z(s0, SLOT_Z[0] - 1.0, rz0 - 1.6, side=-1)
    wall_z(s1, SLOT_Z[0] - 1.0, rz0 - 1.6, side=1)
    h.flight_z(SLOT_Z[1], SLOT_Z[0], s0, s1, y, -TEAR_D, KRAFT, fill=y - 1.0, rise=R)
    for zz in (-42.0, -58.0, -74.0, -88.0):
        kit.strip_light(b, h.x((s0 + s1) / 2.0), zz, c, 8.0, "z", GLOW)
        panel(h, s0, y + 6.0, zz + 6.0, 9.0, 7.0, "x+", CREAM, decal="popup_lines", d=0.07)
        panel(h, s1, y + 6.0, zz - 2.0, 9.0, 7.0, "x-", CREAM, decal="popup_lines", d=0.07)
    # and south, to the print shop's cellar
    k0, k1, kz0, kz1 = CELLAR
    floor(k0, k1, kz0, kz1, king["page2"])
    wall_z(k0, kz0 + 1.6, kz1 + 1.6, side=-1)
    wall_z(k1, kz0 + 1.6, CELLAR_HOLE[2] - 1.6, side=1)
    wall_x(kz1, k0, CELLAR_HOLE[1], side=1)
    wall_x(CELLAR_HOLE[2], k1, CELLAR_HOLE[1], side=-1)
    h.flight_x(k1, CELLAR_HOLE[1], CELLAR_HOLE[2], CELLAR_HOLE[3], y, SHOP_Y, WOOD, fill=y - 1.0, rise=R)
    for zz in (42.0, 58.0, 74.0, 88.0):
        kit.strip_light(b, h.x((k0 + k1) / 2.0), zz, c, 8.0, "z", GLOW)
        panel(h, k0, y + 6.0, zz + 1.0, 9.0, 7.0, "x+", CREAM, decal="popup_lines", d=0.07)
    # crates of worn-out letters along the wall
    for zz, ch in ((50.0, "s"), (55.4, "r"), (68.0, "n")):
        block(h, k1 - 2.4, zz, 4.2, ch, KRAFT, y=y)


def _reading_room(b, h: Half) -> None:
    """Where the bookworm reads: four pillars of books, his chair by the lamp
    in the middle, shelves all round, a rug."""
    king = ours(h)
    y, c = BURROW, CEIL
    x0, x1, z0, z1 = READING
    um = (x0 + x1) / 2.0
    # pillars: books, laid this way and that
    for uu in (um - 15.0, um + 15.0):
        for zz in (-15.0, 15.0):
            foot = y
            k = int(uu + zz) % 8
            while foot < c - 0.05:
                t = min(1.9, c - foot)
                s = 5.8 if k % 2 else 6.4
                w, d = (s, s * 0.82) if k % 2 else (s * 0.82, s)
                cover = COVERS[k % len(COVERS)]
                box(h, uu - w / 2, uu + w / 2, foot, foot + t, zz - d / 2, zz + d / 2, cover)
                foot += t
                k += 3
    # shelves along the walls, twice as high as he can reach
    for a, e, zz, facing in ((108.0, 124.0, z0, "z+"), (124.4, 138.6, z0, "z+"), (108.0, 124.0, z1, "z-"),
                             (124.4, 143.6, z1, "z-")):
        s = 1 if facing == "z+" else -1
        zs = sorted((zz, zz + s * 2.4))
        box(h, a, e, y, y + 9.6, zs[0], zs[1], WOOD_DARK)
        n = int(round((e - a) / 4.8))
        for k in range(n):
            for row in range(2):
                panel(h, a + (e - a) * (k + 0.5) / n, y + 2.5 + 4.7 * row, zz + s * 2.4, (e - a) / n - 0.3, 4.4, facing,
                      EDGE, decal="popup_shelf", d=0.1)
    for a, e in ((-29.6, -20.0), (-19.6, -9.6), (9.6, 19.6), (20.0, 29.6)):
        box(h, x0, x0 + 2.4, y, y + 9.6, a, e, WOOD_DARK)
        for k in range(2):
            for row in range(2):
                panel(h, x0 + 2.4, y + 2.5 + 4.7 * row, a + (e - a) * (k + 0.5) / 2.0, (e - a) / 2.0 - 0.3, 4.4, "x+",
                      EDGE, decal="popup_shelf", d=0.1)
    # his rug, his chair (a pincushion), his lamp (a birthday candle)
    h.cyl(um, y + 0.05, 0.0, 26.0, 0.1, 26.0, king["cloth"], collide=False)
    h.cyl(um, y + 0.12, 0.0, 22.0, 0.06, 22.0, king["pale"], collide=False)
    h.cyl(um, y + 0.17, 0.0, 14.0, 0.06, 14.0, king["main"], collide=False)
    box(h, um - 4.0, um + 4.0, y, y + 2.4, -4.0, 4.0, VIOLET, studs=True)
    box(h, um - 4.6, um + 4.6, y, y + 0.8, -4.6, 4.6, GOLD)
    for uu, zz in ((um + 8.4, 6.4), (um - 8.4, -6.4)):
        h.cyl(uu, y + 0.3, zz, 4.4, 0.6, 4.4, GOLD, material="metal")
        h.cyl(uu, y + 3.4, zz, 1.5, 5.6, 1.5, (EDGE, king["light"])[uu < um])
        b.add("flame", [h.x(uu), y + 7.2, zz], [1.2, 2.2, 1.2], "#ffd06a", material="neon", collide=False)
    # a step up to the shelves by the way south, and the notice nobody heeds
    for k, (w, t) in enumerate(((8.4, 1.4), (5.0, 1.4))):
        box(h, x1 - 1.0 - w, x1 - 1.0, y + 1.4 * k, y + 1.4 * k + t, 14.0, 24.0, COVERS[(k * 3 + 1) % 8], studs=True)
        box(h, x1 - 1.0 - w, x1 - 1.0, y + 1.4 * k, y + 1.4 * k + t, -24.0, -14.0, COVERS[(k * 3 + 2) % 8], studs=True)
    notice(h, x1, y + 8.4, 19.0, "no eating", 1.9, "x-", rim=GOLD)
    notice(h, x1, y + 8.4, -19.0, "the classics", 1.7, "x-", rim=GOLD)
    for uu, zz in ((um, -15.0), (um, 15.0), (um - 18.0, 0.0), (um + 18.0, 0.0)):
        kit.strip_light(b, h.x(uu), zz, c, 12.0, "x" if zz else "z", GLOW)
    for uu in (um - 15.0, um, um + 15.0):
        for zz in (-23.0, 23.0):
            box(h, uu - 6.0, uu + 6.0, c - 0.12, c, zz - 4.6, zz + 4.6, CREAM, collide=False, decal="popup_lines",
                dw=True)


# =============================================================== the ribbon
def drape(h: Half, along: str, near: float, far: float, lo: float, hi: float, y_near: float,
          y_far: float, sag: float) -> None:
    """A length of the bookmark's satin hung between two things: flat pieces
    that follow the curve, never as much as a step apart."""
    king = ours(h)
    n = max(3, int(round(abs(far - near) / 4.0)))
    for i in range(n):
        t = (i + 0.5) / n
        y = y_near + (y_far - y_near) * t - sag * 4.0 * t * (1.0 - t)
        a, c = sorted((near + (far - near) * i / n, near + (far - near) * (i + 1) / n))

        def strip(p, q, y0, y1, colour, **kw):
            if along == "x":
                box(h, a, c, y0, y1, p, q, colour, **kw)
            else:
                box(h, p, q, y0, y1, a, c, colour, **kw)
        strip(lo, hi, y - 1.0, y, king["main"])
        strip(lo + 0.5, lo + 1.1, y, y + 0.07, GOLD, collide=False)
        strip(hi - 1.1, hi - 0.5, y, y + 0.07, GOLD, collide=False)
        strip((lo + hi) / 2.0 - 0.8, (lo + hi) / 2.0 + 0.8, y, y + 0.05, king["light"], collide=False)


def reel(b, x, z, y, w, hgt, thread) -> None:
    """A cotton reel stood on end."""
    b.cyl([x, y + 0.6, z], [w, 1.2, w], WOOD)
    b.cyl([x, y + hgt / 2.0, z], [w * 0.82, hgt - 2.4, w * 0.82], thread)
    b.cyl([x, y + hgt - 0.6, z], [w, 1.2, w], WOOD_PALE, studs=True)
    for k in range(3):
        b.cyl([x, y + 2.0 + (hgt - 4.0) * (k + 0.5) / 3.0, z], [w * 0.84, 0.3, w * 0.84], EDGE, collide=False)


def _ribbon(b, h: Half) -> None:
    """The ribbon: the book's own bookmark, tied to the castle's tower and
    draped over the treetop, the mill and a pencil to the lair's back door."""
    king = ours(h)
    # from the tower to the reels at the corner
    ku, kz = 52.0, -78.0
    drape(h, "z", -45.0, -74.0, 48.0, 56.0, RIBBON_Y, 28.0, 1.2)
    box(h, 48.0, 56.0, 27.0, 28.0, -82.0, -74.0, king["main"], studs=True)
    foot = ground_y(ku, kz)
    each = (27.0 - foot) / 3.0
    for k in range(3):
        reel(b, h.x(ku), kz, foot + each * k, 11.0 - k * 0.9, each, (king["ink2"], VIOLET, king["ink"])[k])
    drape(h, "x", 56.0, TREE[0] - 10.2, -82.0, -74.0, 28.0, TREE_Y, 1.8)
    drape(h, "x", TREE[0] + 10.2, MILL[0], TREE[1] - 10.2, TREE[1] - 3.0, TREE_Y, MILL_DECK, 2.6)
    drape(h, "x", MILL[1], POST[0] - 5.0, -96.0, -88.0, MILL_DECK, POST_Y, 2.8)
    # the pencil the ribbon turns the corner on, stuck in the page by its point
    pu, pz = POST
    foot = ground_y(pu, pz)
    box(h, pu - 5.0, pu + 5.0, POST_Y - 1.0, POST_Y, pz - 5.0, pz + 5.0, king["main"], studs=True)
    for r in ((pu - 5.0, pu + 5.0, pz - 5.2, pz - 5.0), (pu + 5.0, pu + 5.2, pz - 5.2, pz + 5.0)):
        box(h, r[0], r[1], POST_Y - 0.8, POST_Y + 0.5, r[2], r[3], GOLD)
    b.add("hexprism", [h.x(pu), foot + 4.0 + (POST_Y - 5.0 - foot) / 2.0, pz], [6.4, POST_Y - 5.0 - foot, 5.54],
          GOLD if h.team == "red" else "#ffd84a", collide=False)
    solid(h, pu - 2.9, pu + 2.9, foot, POST_Y - 1.0, pz - 1.4, pz + 1.4)
    solid(h, pu - 1.7, pu + 1.7, foot, POST_Y - 1.02, pz - 2.7, pz + 2.7)
    b.cone([h.x(pu), foot + 2.0, pz], [6.2, 4.4, 5.4], "#f0cf96", r=[math.pi, 0.0, 0.0], collide=False)
    for y0, y1, c in ((foot + 5.0, foot + 5.6, EDGE), (POST_Y - 3.2, POST_Y - 2.6, king["main"])):
        b.add("hexprism", [h.x(pu), (y0 + y1) / 2.0, pz], [6.7, y1 - y0, 5.8], c, collide=False)
    words(h, pu - 2.78, foot + 10.0, pz, "hb", 3.0, "x-")
    drape(h, "z", pz + 5.0, LANDING[2], 254.0, 262.0, POST_Y, GALLERY_Y, 1.4)
    _landing(b, h)


def _landing(b, h: Half) -> None:
    """The landing at the lair's back door: a pile of the reader's other
    books, and a stair of smaller ones up it from the page's edge."""
    u0, u1, z0, z1 = LANDING
    y, k = LAIR_Y, 0
    while y < GALLERY_Y - 0.05:
        t = min((2.8, 2.0, 3.4, 2.4)[k % 4], GALLERY_Y - y)
        if GALLERY_Y - y - t < 1.0:
            t = GALLERY_Y - y
        cover = COVERS[(k * 5 + 1) % 8]
        box(h, u0, u1, y, y + t, z0, z1, cover, studs=True)
        box(h, u0 + 0.4, u1 - 0.4, y + 0.4, y + t - 0.4, z0 - 0.08, z0, CREAM, collide=False)
        box(h, u0 - 0.08, u0, y + 0.5, y + t - 0.5, z0 + 1.0, z1 - 1.0, GOLD, collide=False)
        y += t
        k += 1
    book_stair(h, "x", 290.0, u1, -45.4, -37.6, LAIR_Y, GALLERY_Y, seed=2)


# ================================================================ the tree
def _tree(b, h: Half) -> None:
    """The Tall Tale Tree: it is made of the paper books are, and the books
    grow out of it -- a stair of them, once round, to the ribbon."""
    king = ours(h)
    tu, tz = TREE
    a, o = 3.0, 10.2
    # the trunk: a chapter to a length, its bark the print
    y = 0.0
    for k in range(4):
        hh = TREE_Y / 4.0
        box(h, tu - a, tu + a, y, y + hh, tz - a, tz + a, CREAM, decal="popup_lines", dw=True)
        y += hh
    box(h, tu - 2.2, tu + 2.2, TREE_Y, 42.0, tz - 2.2, tz + 2.2, CREAM, decal="popup_lines", dw=True)
    # the books: a corner, three steps, a corner...
    steps = []
    ring = (("NE", (a, o, -o, -a)), ("N", None), ("NW", (-o, -a, -o, -a)), ("W", None),
            ("SW", (-o, -a, a, o)), ("S", None), ("SE", (a, o, a, o)), ("E", None))
    for name, r in ring:
        if r:
            steps.append(r)
            continue
        for k in range(3):
            p, q = a - 2.0 * k, a - 2.0 * (k + 1)
            steps.append({"N": (q, p, -o, -a), "W": (-o, -a, -p, -q), "S": (-p, -q, a, o), "E": (a, o, q, p)}[name])
    for k, (p, q, r, s) in enumerate(steps):
        top = R * (k + 1)
        cover = COVERS[(k * 3) % 8]
        if top > TREE_Y - 0.01:
            cover = king["main"]
        box(h, tu + p, tu + q, max(0.0, top - 1.9), top, tz + r, tz + s, cover, studs=True)
        # the edges of its pages, along the outer side
        if q - p > 5.0 and s - r > 5.0:
            continue
        if q - p > s - r:
            side = tu + p if p < 0 else tu + q
            sgn = -1 if p < 0 else 1
            box(h, *sorted((side, side + sgn * 0.06)), top - 1.5, top - 0.4, tz + r + 0.2, tz + s - 0.2, CREAM, collide=False)
        else:
            side = tz + r if r < 0 else tz + s
            sgn = -1 if r < 0 else 1
            box(h, tu + p + 0.2, tu + q - 0.2, top - 1.5, top - 0.4, *sorted((side, side + sgn * 0.06)), CREAM, collide=False)
    # where the ribbon goes over a bough
    box(h, tu - o, tu + o, TREE_Y - 1.2, TREE_Y, tz - o, tz - a, WOOD_PALE, studs=True)
    box(h, tu - o, tu - a, TREE_Y - 1.2, TREE_Y, tz - a, tz + 4.0, WOOD_PALE, studs=True)
    for p, q, r, s in ((-o, o, -o, -o + 0.6),):
        box(h, tu + p, tu + q, TREE_Y, TREE_Y + 2.6, tz + r, tz + s, king["stem"])
    # the crown: sheet behind sheet of leaves, well over everybody's heads
    leaf = king["leaf"]
    for du, dz, y0, w, hgt, tone in ((0.0, 0.0, 33.0, 46.0, 36.0, 0), (9.0, 7.0, 36.0, 30.0, 24.0, 1),
                                     (-10.0, -7.0, 34.0, 32.0, 25.0, 2), (3.0, -11.0, 41.0, 24.0, 20.0, 3),
                                     (-4.0, 11.0, 43.0, 24.0, 20.0, 1)):
        for k, facing in enumerate(("x+", "z+")):
            cut(h, "bush", tu + du, y0 + k * 0.4, tz + dz, w, hgt, facing, leaf[(tone + k) % 4], dec="leaves", d=0.9)
    # what grows on it: once, upon, a, time
    for du, dz, y0, ch in ((8.0, 13.0, 34.0, "o"), (-12.0, 11.0, 35.0, "n"), (13.0, 5.0, 36.0, "c"), (-6.0, -15.0, 37.0, "e")):
        block(h, tu + du, tz + dz, 2.8, ch, (GOLD, king["pale"])[int(abs(du)) % 2], y=y0 - 2.8, solid_=False)
        box(h, tu + du - 0.08, tu + du + 0.08, y0, y0 + 7.0, tz + dz - 0.08, tz + dz + 0.08, EDGE, collide=False)
    notice(h, tu - a, 7.0, tz, "tall tales", 1.0, "x-", back=GOLD, d=0.3)


# ================================================================ the mill
def _mill(b, h: Half) -> None:
    """The Pinwheel Mill (an outpost): it grinds letters nobody wants into
    confetti.  Up its stair to the deck, where the ribbon comes over."""
    king = ours(h)
    u0, u1, z0, z1 = MILL
    y, top = MILL_Y, MILL_DECK - 1.2
    wall = "#ffe9c4" if h.team == "red" else "#e2f1fb"
    doors = {"x-": [(-94.0, -83.0, y + 10.0)], "x+": [(-92.0, -82.0, y + 10.0)]}
    if h.sx < 0:
        doors = {"x+": doors["x-"], "x-": doors["x+"]}
    doors["z+"] = [(*h.xs(174.0, 186.0), y + 10.0)]
    room_walls(b, h.r(u0, u1, z0, z1), 2.0, y, top, wall, doors=doors)
    # corner posts of folded card, and the storey's lines
    for uu in (u0, u1):
        for zz in (z0, z1):
            box(h, uu - 0.8, uu + 0.8, y, top + 0.6, zz - 0.8, zz + 0.8, EDGE)
    for facing, x, z in (("x-", u0, (z0 + z1) / 2.0), ("x+", u1, (z0 + z1) / 2.0), ("z+", (u0 + u1) / 2.0, z1),
                         ("z-", (u0 + u1) / 2.0, z0)):
        for k in range(7):
            d = -12.0 + 4.0 * k
            dx, dz = (0.0, d) if facing[0] == "x" else (d, 0.0)
            panel(h, x + dx, top - 0.7, z + dz, 3.96, 2.6, facing, EDGE, decal="popup_lace", d=0.05, alpha=-1.0)
        for d in ((-9.0, 9.0) if facing != "z-" else (-8.0, 0.0, 8.0)):
            dx, dz = (0.0, d) if facing[0] == "x" else (d, 0.0)
            panel(h, x + dx, y + 14.6, z + dz, 3.4, 5.2, facing, EDGE, decal="popup_window", d=0.14)
        for d in (-10.4, 10.4):
            if facing == "z-":
                continue
            dx, dz = (0.0, d) if facing[0] == "x" else (d, 0.0)
            panel(h, x + dx, y + 5.0, z + dz, 5.6, 8.6, facing, wall, decal="popup_brick", d=0.06)
    # the deck, the stair up through it along the north wall
    s0, s1 = 168.0, 192.0
    hole = h.r(177.0, s1, z0 + 2.0, z0 + 9.0)
    for r in carve(h.r(u0, u1, z0, z1), [hole]):
        slab(b, r, MILL_DECK, 1.2, king["light"], studs=True)
    h.flight_x(s0, s1, z0 + 2.0, z0 + 9.0, y, MILL_DECK, WOOD_PALE, fill=y, rise=R)
    box(h, 176.4, 177.0, MILL_DECK, MILL_DECK + 2.8, z0 + 2.0, z0 + 9.6, CASTLE)
    box(h, 177.0, 185.0, MILL_DECK, MILL_DECK + 2.8, z0 + 9.0, z0 + 9.6, CASTLE)
    rails = {"x-": [(TREE[1] - 10.4, TREE[1] - 2.8)], "x+": [(-96.2, -87.8)]}
    for side, uu in (("x-", u0 + 0.4), ("x+", u1 - 0.4)):
        cursor = z0
        for a, c in rails[side] + [(z1, z1)]:
            if a - cursor > 0.05:
                box(h, uu - 0.4, uu + 0.4, MILL_DECK, MILL_DECK + 3.0, cursor, a, CASTLE)
                box(h, uu - 0.55, uu + 0.55, MILL_DECK + 3.0, MILL_DECK + 3.4, cursor, a, king["main"], collide=False)
            cursor = c
    for zz in (z0 + 0.4, z1 - 0.4):
        box(h, u0 + 0.8, u1 - 0.8, MILL_DECK, MILL_DECK + 3.0, zz - 0.4, zz + 0.4, CASTLE)
        box(h, u0 + 0.8, u1 - 0.8, MILL_DECK + 3.0, MILL_DECK + 3.4, zz - 0.55, zz + 0.55, king["main"], collide=False)
    # the mast the pinwheel is pinned to
    box(h, 177.5, 182.5, MILL_DECK, 47.0, -81.5, -76.5, WOOD)
    box(h, 177.0, 183.0, 47.0, 48.2, -82.0, -76.0, GOLD)
    b.cone([h.x(180.0), 51.4, -79.0], [6.6, 6.4, 6.6], king["main"], collide=False)
    # inside: the hopper, its chute, the heap of confetti under it
    box(h, 186.4, 191.4, 15.0, top, -83.6, -78.6, WOOD)
    box(h, 187.4, 190.4, 11.4, 15.0, -82.6, -79.6, WOOD_DARK)
    for k, (w, c) in enumerate(((8.0, king["light"]), (5.4, "#ff8fc0"), (2.8, GOLD))):
        hu, hz = 188.6, -81.2
        box(h, hu - w / 2, min(191.9, hu + w / 2), y + 0.9 * k, y + 0.9 * k + 0.9, hz - w / 2, min(-78.1, hz + w / 2), c, studs=True)
    kit.strip_light(b, h.x(180.0), -88.0, top, 20.0, "x", GLOW)
    kit.strip_light(b, h.x(180.0), -80.0, top, 12.0, "x", GLOW)
    notice(h, 188.9, 19.4, -78.6, "letters in", 1.1, "z+", back=GOLD, d=0.2)
    # the stair's side is boarded, a letter to a board
    for k, ch in enumerate("grindsmall" if h.sx > 0 else "llamsdnirg"):
        uu = 172.6 + 2.2 * k
        tall = (uu - 168.0) / 24.0 * (MILL_DECK - MILL_Y) - 1.0
        if tall < 3.0:
            continue
        box(h, uu - 1.0, uu + 1.0, y, y + tall - 0.4, z0 + 9.0, z0 + 9.1, (king["light"], "#fff6e0")[k % 2], collide=False)
        words(h, uu, y + min(5.0, tall - 1.6), z0 + 9.1, ch, 2.0, "z+")
    for uu, zz in ((172.5, -80.6), (180.0, -80.6), (180.0, -89.4)):
        b.outpost(h.team, h.x(uu), y, zz, h.yaw_in)
    notice(h, u0, y + 12.0, -88.5, "pinwheel mill", 1.7, "x-", back=GOLD, d=0.4, rim=EDGE)


# =============================================================== the shop
def _shop(b, h: Half) -> None:
    """The Print Shop (an outpost), roofed with a book laid face down: cases
    of type, the press, the posters hung up to dry, and the cellar stair to
    the worm's burrow."""
    king = ours(h)
    u0, u1, z0, z1 = SHOP
    y, top = SHOP_Y, SHOP_Y + 13.0
    wall = "#fbe3c0" if h.team == "red" else "#dcebf6"
    doors = {"x-": [(70.0, 81.0, y + 9.6)], "x+": [(70.0, 81.0, y + 9.6)]}
    doors["z-"] = [(*h.xs(174.0, 186.0), y + 9.6)]
    doors["z+"] = [(*h.xs(191.0, 197.0), y + 9.6)]
    room_walls(b, h.r(u0, u1, z0, z1), 2.0, y, top, wall, doors=doors)
    slab(b, h.r(u0, u1, z0, z1), top + 1.2, 1.2, WOOD_PALE, studs=True)
    # timber framing printed on the card
    for facing, x, z, spans in (("x-", u0, 0.0, ((66.8, 69.6), (81.4, 103.2))), ("x+", u1, 0.0, ((66.8, 69.6), (81.4, 103.2))),
                                ("z-", 0.0, z0, ((160.8, 173.6), (186.4, 199.2))), ("z+", 0.0, z1, ((160.8, 190.6), (197.4, 199.2)))):
        s = -1.0 if facing[1] == "-" else 1.0
        for a, c in spans:
            for ya, yb in ((y, y + 0.8), (y + 6.0, y + 6.8), (top - 0.8, top)):
                if facing[0] == "x":
                    box(h, *sorted((x, x + s * 0.16)), ya, yb, a, c, WOOD_DARK, collide=False)
                else:
                    box(h, a, c, ya, yb, *sorted((z, z + s * 0.16)), WOOD_DARK, collide=False)
            for e in (a, c - 0.8):
                if facing[0] == "x":
                    box(h, *sorted((x, x + s * 0.2)), y, top, e, e + 0.8, WOOD_DARK, collide=False)
                else:
                    box(h, e, e + 0.8, y, top, *sorted((z, z + s * 0.2)), WOOD_DARK, collide=False)
    for facing, x, z in (("x-", u0, 88.0), ("x-", u0, 97.0), ("x+", u1, 90.0), ("z-", 167.2, z0), ("z-", 192.8, z0),
                         ("z+", 168.0, z1), ("z+", 180.0, z1)):
        panel(h, x, y + 9.4, z, 4.4, 4.6, facing, EDGE, decal="popup_window", d=0.22)
    # the roof: an open book, face down, its pages under the boards
    um, w = (u0 + u1) / 2.0, (u1 - u0) / 2.0 + 3.0
    for k in range(5):
        f = 1.0 - k / 5.0
        box(h, um - w * f, um + w * f, top + 1.2 + 2.0 * k, top + 3.2 + 2.0 * k, z0 - 1.0, z1 + 1.0, CREAM,
            decal="popup_edges", dw=True)
    for s in (-1, 1):
        lo, hi = (um - w - 1.0, top + 1.8), (um, top + 12.6)
        length = math.hypot(hi[0] - lo[0], hi[1] - lo[1])
        ang = math.atan2(hi[1] - lo[1], hi[0] - lo[0])
        cu = um + s * (hi[0] - lo[0]) / 2.0
        _slope(h, cu, (lo[1] + hi[1]) / 2.0 + 0.6, (z0 + z1) / 2.0, length + 1.0, 0.9, z1 - z0 + 5.0, king["cloth"], -s * ang)
        for zz in (z0 - 1.6, z1 + 1.6):
            _slope(h, cu, (lo[1] + hi[1]) / 2.0 + 0.72, zz, length - 1.0, 0.9, 0.6, GOLD, -s * ang)
    h.cyl(um, top + 13.0, (z0 + z1) / 2.0, 3.2, z1 - z0 + 5.0, 3.2, king["cloth"], r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the floor, with the stair to the cellar in it, and its rail
    c0, c1, cz0, cz1 = CELLAR_HOLE
    for ua, uc, za, zc in ((c0 - 0.8, c1 - 5.0, cz0 - 0.8, cz0), (c0 - 0.8, c1 - 5.0, cz1, cz1 + 0.8), (c0 - 0.8, c0, cz0, cz1)):
        box(h, ua, uc, y, y + 2.8, za, zc, WOOD_DARK)
    notice(h, c0 - 0.8, y + 1.5, (cz0 + cz1) / 2.0, "worm below", 1.1, "x-", back=GOLD, d=0.2)
    # cases of type against the walls, more under the window
    for a, c, zz, facing in ((162.2, 172.0, z0 + 2.0, "z+"), (188.0, 197.8, z0 + 2.0, "z+"), (162.2, 176.0, z1 - 2.0, "z-"),
                             (176.4, 188.4, z1 - 2.0, "z-")):
        s = 1.0 if facing == "z+" else -1.0
        lo, hi = sorted((zz, zz + s * 2.0))
        box(h, a, c, y, y + 7.6, lo, hi, WOOD_DARK)
        n = max(2, int(round((c - a) / 4.0)))
        for k in range(n):
            for row in range(2):
                panel(h, a + (c - a) * (k + 0.5) / n, y + 2.0 + 3.7 * row, zz + s * 2.0, (c - a) / n - 0.24, 3.5, facing,
                      EDGE, decal="popup_case", d=0.14)
    # the press's bed and frame: the platen is the rig's
    pu, pz = 191.0, 84.0
    box(h, pu - 4.0, pu + 4.0, y, y + 2.6, pz - 3.0, pz + 3.0, "#3a3a44", studs=True)
    for s in (-1, 1):
        box(h, pu + s * 4.4 - 0.7, pu + s * 4.4 + 0.7, y, y + 11.0, pz - 1.0, pz + 1.0, "#3a3a44")
        box(h, pu + s * 4.4 - 0.9, pu + s * 4.4 + 0.9, y + 11.0, y + 11.6, pz - 1.2, pz + 1.2, GOLD, collide=False)
    box(h, pu - 5.0, pu + 5.0, y + 9.4, y + 10.8, pz - 0.8, pz + 0.8, "#4a4a56")
    # stacks of paper ready for it, and the sorts left lying about
    block(h, 195.6, 85.4, 3.6, "r", KRAFT, y=y)
    for uu in (172.0, 188.0):
        kit.strip_light(b, h.x(uu), 78.0, top, 14.0, "z", GLOW)
    kit.strip_light(b, h.x(180.0), 98.5, top, 26.0, "x", GLOW)
    for uu, zz in ((168.4, 74.6), (177.0, 74.6), (177.0, 81.4)):
        b.outpost(h.team, h.x(uu), y, zz, h.yaw_in)
    notice(h, u0, y + 11.6, 75.5, "print shop", 1.9, "x-", back=GOLD, d=0.4, rim=EDGE)
    # one poster pasted up outside, and one crooked
    panel(h, u0 - 0.22, y + 4.4, 85.0, 4.6, 6.0, "x-", EDGE, decal="popup_poster", d=0.08)
    panel(h, 163.6, y + 3.6, z0 - 0.22, 3.6, 4.7, "z-", EDGE, decal="popup_poster", d=0.08)


def _slope(h: Half, u, y, z, w, t, d, colour, ang) -> None:
    """A board leaning one way along u (drawn, not solid), the other way on
    the other half."""
    h.b.box([h.x(u), y, z], [w, t, d], colour, r=[0.0, 0.0, ang * h.sx], collide=False)


# ============================================================ much folding
def _cottage(h: Half, area: Rect, y: float, high: float, wall: str, roof: str, doors, name: str = "",
             along: str = "x") -> None:
    """A card cottage: walls slotted together at the corners, a stepped roof,
    windows printed on, and the fold it goes flat along."""
    b = h.b
    u0, u1, z0, z1 = area
    real = {}
    for side, spans in doors.items():
        if side[0] == "x":
            real["x+" if (side == "x+") == (h.sx > 0) else "x-"] = [(a, c, y + 9.2) for a, c in spans]
        else:
            real[side] = [(*h.xs(a, c), y + 9.2) for a, c in spans]
    room_walls(b, h.r(*area), 1.6, y, y + high, wall, doors=real)
    slab(b, h.r(*area), y + high + 1.0, 1.0, roof, studs=True)
    kit.gable(b, h.r(*area), y + high + 1.0, roof, along=along, tiers=4, rise=1.7, overhang=1.2)
    for uu in (u0, u1):
        for zz in (z0, z1):
            box(h, uu - 0.3, uu + 0.3, y, y + high, zz - 0.3, zz + 0.3, EDGE)
    # frames round the doors, the crease up each blank wall
    for side, spans in doors.items():
        s = -1.0 if side[1] == "-" else 1.0
        at = {"x-": u0, "x+": u1, "z-": z0, "z+": z1}[side]
        for a, c in spans:
            for p, q, ya, yb in ((a - 0.8, a, y, y + 9.2), (c, c + 0.8, y, y + 9.2), (a - 0.8, c + 0.8, y + 9.2, y + 10.0)):
                lo, hi = sorted((at, at + s * 0.3))
                if side[0] == "x":
                    box(h, lo, hi, ya, yb, p, q, GOLD, collide=False)
                else:
                    box(h, p, q, ya, yb, lo, hi, GOLD, collide=False)
    um, zm = (u0 + u1) / 2.0, (z0 + z1) / 2.0
    kit.strip_light(b, h.x(um), zm, y + high, min(8.0, u1 - u0 - 5.0), "x", GLOW)
    # a scalloped edge to the eaves (icicles too, where it is that cold), and
    # the dashes that say which way the whole house folds
    for side, at, lo, hi in (("x-", u0, z0, z1), ("x+", u1, z0, z1), ("z-", z0, u0, u1), ("z+", z1, u0, u1)):
        s = -1.0 if side[1] == "-" else 1.0
        n = max(1, int(round((hi - lo) / 9.0)))
        for k in range(n):
            c = lo + (hi - lo) * (k + 0.5) / n
            uu, zz = (at + s * 0.35, c) if side[0] == "x" else (c, at + s * 0.35)
            cut(h, "scallop", uu, y + high - 1.5, zz, (hi - lo) / n + 0.3, 1.7, side, EDGE, d=0.3)
        for k in range(int((hi - lo) / 2.6)):
            c = lo + 1.3 + 2.6 * k
            if h.team == "blue":
                uu, zz = (at + s * 0.7, c) if side[0] == "x" else (c, at + s * 0.7)
                tall = 1.5 + 0.9 * ((k * 7) % 3)
                b.add("icicle", [h.x(uu), y + high - tall / 2.0 + 0.1, zz], [0.7, tall, 0.7], "#e8f6ff", collide=False)
        if side not in doors:
            mid = (lo + hi) / 2.0
            for k in range(int(high / 1.8) - 1):
                ya = y + 0.5 + 1.8 * k
                a0, a1 = sorted((at, at + s * 0.1))
                if side[0] == "x":
                    box(h, a0, a1, ya, ya + 1.0, mid - 0.12, mid + 0.12, INK, collide=False)
                else:
                    box(h, mid - 0.12, mid + 0.12, ya, ya + 1.0, a0, a1, INK, collide=False)
    if name:
        side = next(iter(doors))
        a, c = doors[side][0]
        at = {"x-": u0, "x+": u1, "z-": z0, "z+": z1}[side]
        if side[0] == "x":
            notice(h, at, y + 10.9, (a + c) / 2.0, name, 1.25, side, back=EDGE, d=0.36)
        else:
            notice(h, (a + c) / 2.0, y + 10.9, at, name, 1.25, side, back=EDGE, d=0.36)


def match_lamp(h: Half, u, z, y=None) -> None:
    """A street lamp in Much Folding: a match stood in a button, always just
    struck.  (It is a paper village.  They are careful.)"""
    y = ground_y(u, z) if y is None else y
    h.cyl(u, y + 0.3, z, 3.0, 0.6, 3.0, ours(h)["main"])
    box(h, u - 0.4, u + 0.4, y, y + 10.0, z - 0.4, z + 0.4, WOOD_PALE)
    box(h, u - 0.55, u + 0.55, y + 10.0, y + 11.2, z - 0.55, z + 0.55, "#8c1f22")
    h.b.add("flame", [h.x(u), y + 12.7, z], [1.8, 3.2, 1.8], "#ffd06a", material="neon", collide=False)


def _village(b, h: Half) -> None:
    """Much Folding: three cottages a side on the banks of the fold, a well
    made of a cotton reel, washing out, and paper dolls dancing in the lane."""
    king = ours(h)
    y = 3 * R
    tones = (("#ffe0a8", "#c8452c"), ("#ffc98a", "#8c1f22"), ("#fff0cc", "#e8702c")) if h.team == "red" else \
            (("#dcecf8", "#2a60bc"), ("#c4e0f4", "#283a80"), ("#f2fafe", "#4a98de"))
    _cottage(h, (26.0, 46.0, 94.0, 112.0), y, 11.0, *tones[0], doors={"x-": [(99.0, 106.0)], "x+": [(100.0, 107.0)]},
             name="dun foldin", along="z")
    _cottage(h, (28.0, 46.0, 118.0, 134.0), y, 11.0, *tones[1], doors={"z-": [(33.0, 41.0)], "x-": [(122.0, 129.0)]},
             name="tab cottage", along="x")
    _cottage(h, (52.0, 68.0, 100.0, 116.0), y, 12.6, *tones[2], doors={"x-": [(104.0, 111.0)], "z-": [(56.0, 64.0)]},
             name="the old crease", along="x")
    for x, z, facing in ((26.0, 96.4, "x-"), (26.0, 109.4, "x-"), (46.0, 97.0, "x+"), (46.0, 110.2, "x+"), (30.6, 118.0, "z-"),
                         (43.4, 118.0, "z-"), (28.0, 131.6, "x-"), (37.0, 134.0, "z+"), (54.0, 100.0, "z-"), (66.0, 100.0, "z-"),
                         (68.0, 108.0, "x+"), (60.0, 116.0, "z+"), (52.0, 113.6, "x-")):
        panel(h, x, y + 5.6, z, 2.8, 4.4, facing, EDGE, decal="popup_window", d=0.16)
    # chimneys, and what is indoors: a table, a bed, a dresser
    for uu, zz, hh in ((41.6, 97.0, 8.6), (43.0, 131.0, 8.2), (55.0, 113.0, 8.6)):
        yy = y + 12.0
        box(h, uu - 1.1, uu + 1.1, yy, yy + hh, zz - 1.1, zz + 1.1, king["cloth"])
        box(h, uu - 1.5, uu + 1.5, yy + hh, yy + hh + 0.4, zz - 1.5, zz + 1.5, EDGE, collide=False)
    box(h, 33.0, 38.4, y, y + 2.6, 107.6, 110.2, KRAFT, studs=True)
    box(h, 28.0, 32.4, y, y + 1.8, 95.8, 98.6, king["light"], studs=True)
    box(h, 40.4, 44.2, y, y + 2.0, 126.0, 132.2, king["cloth"], studs=True)
    box(h, 40.8, 43.8, y + 2.0, y + 2.6, 130.2, 131.8, EDGE)
    box(h, 62.6, 66.2, y, y + 5.8, 111.6, 114.2, WOOD_DARK)
    panel(h, 64.4, y + 3.2, 111.6, 3.4, 5.0, "z-", EDGE, decal="popup_shelf", d=0.1)
    words(h, 27.6, y + 8.0, 103.0 - 5.8, "tea", 1.3, "x+")
    # the lamps along the lane, the well, a cart of buttons
    for uu, zz in ((20.4, 92.0), (20.4, 114.8), (20.4, 137.0), (49.4, 122.0)):
        match_lamp(h, uu, zz)
    reel(b, h.x(56.0), 128.0, ground_y(56.0, 128.0), 8.0, 5.0, king["ink2"])
    for s in (-1, 1):
        box(h, 56.0 + s * 3.4 - 0.4, 56.0 + s * 3.4 + 0.4, ground_y(56.0, 128.0) + 5.0, ground_y(56.0, 128.0) + 11.0, 127.6, 128.4, WOOD_PALE)
    wy = ground_y(56.0, 128.0) + 11.0
    box(h, 51.8, 60.2, wy, wy + 0.8, 125.4, 130.6, king["main"], studs=True)
    box(h, 53.4, 58.6, wy + 0.8, wy + 1.6, 126.4, 129.6, king["main"], studs=True)
    for uu, zz, s, tone in ((72.0, 92.0, 0.9, 0), (74.0, 121.0, 1.0, 1), (50.0, 138.0, 0.8, 2), (23.0, 141.0, 0.7, 3)):
        bush(h, uu, zz, s, tone)
    notice(h, 16.6, 11.2, 88.6, "much folding", 1.7, "z-", back=GOLD, d=0.4, rim=EDGE)
    for uu in (12.4, 20.8):
        box(h, uu - 0.35, uu + 0.35, 0.0 if uu < 15 else ground_y(uu, 88.8), 12.6, 88.8, 89.5, WOOD_DARK)


# ============================================================ eraser hill
def _eraser(b, h: Half) -> None:
    """Eraser Hill: everything the reader has rubbed out, and what they
    rubbed it out with."""
    king = ours(h)
    eu, ez = ERASER
    y = 6 * R
    box(h, eu - 11.0, eu + 3.0, y, y + 7.6, ez - 5.0, ez + 5.0, PINK, studs=True)
    box(h, eu + 3.0, eu + 12.0, y, y + 7.6, ez - 5.0, ez + 5.0, "#8fb0f0", studs=True)
    box(h, eu - 6.0, eu + 4.6, y, y + 7.9, ez - 5.3, ez + 5.3, king["cloth"], studs=True)
    for facing, z in (("z+", ez + 5.3), ("z-", ez - 5.3)):
        words(h, eu - 0.7, y + 4.2, z, "sorry", 4.0, facing)
        for yy in (y + 1.2, y + 6.8):
            box(h, eu - 5.8, eu + 4.4, yy - 0.2, yy + 0.2, *sorted((z, z + (0.06 if facing == "z+" else -0.06))), GOLD,
                collide=False)
    rng = random.Random(0xE7A)
    for k in range(26):
        a, r = rng.uniform(0.0, 2.0 * math.pi), rng.uniform(13.0, 27.0)
        uu, zz = eu + math.cos(a) * r, ez + math.sin(a) * r * 0.85
        s = rng.uniform(1.2, 3.0)
        w = s * rng.uniform(1.0, 1.7)
        if not 95.0 < uu < 152.0 or zz < 67.0:
            continue
        i, j = int(uu // CELL), int((zz - Z0) // CELL)
        uu = max(i * CELL + w / 2 + 0.1, min((i + 1) * CELL - w / 2 - 0.1, uu)) if w < CELL - 0.3 else uu
        zz = max(Z0 + j * CELL + s / 2 + 0.1, min(Z0 + (j + 1) * CELL - s / 2 - 0.1, zz))
        gy = ground_y(uu, zz)
        box(h, uu - w / 2, uu + w / 2, gy, gy + s * 0.7, zz - s / 2, zz + s / 2, (PINK, "#f27a98", "#ffb3c4")[k % 3], studs=s > 2)


# ================================================================ the river
def _river(b, h: Half) -> None:
    """The ink: spilled out of the inkwell by the lair, down to the violet
    pool in the fold.  Wade it, or cross on the ruler, the coloured pencils
    or the blotting paper somebody has thrown at it."""
    king = ours(h)
    p = page()
    wet = {(i, j) for i in range(NU) for j in range(NZ) if p.lv[i][j] == -1 and Z0 + j * CELL >= 120.0}
    near = {c for c in wet if c[0] * CELL < 35.0}
    for cells, colour in ((near, VIOLET), (wet - near, king["ink"])):
        for r in rects_of(cells):
            box(h, r[0], r[1], -0.72, -0.5, r[2], r[3], colour, collide=False, material="glass", alpha=0.78)
    # blotting paper, each sheet with what it has blotted
    for u0, u1, z0, z1, c in ((56.0, 68.0, 146.0, 156.0, "#f6a8c0"), (78.0, 88.0, 138.0, 149.0, "#a8d8a0"),
                              (120.0, 132.0, 146.0, 157.0, "#f6a8c0"), (134.0, 143.0, 158.0, 168.0, "#f2e08a"),
                              (170.0, 181.0, 150.0, 161.0, "#a8d8a0"), (22.0, 31.0, 160.0, 171.0, "#f2e08a")):
        box(h, u0 + 0.12, u1 - 0.12, -R, 0.1, z0 + 0.12, z1 - 0.12, c, studs=True)
        b.cyl([h.x((u0 + u1) / 2.0), 0.13, (z0 + z1) / 2.0 + 1.0], [5.6, 0.06, 5.6], king["ink"], collide=False)
        b.cyl([h.x(u0 + 3.0), 0.13, z0 + 2.4], [2.4, 0.06, 2.4], king["ink"], collide=False)
    # the ruler
    z0, z1 = 122.0, 184.0
    box(h, RULER_U - 4.0, RULER_U + 4.0, 0.0, 1.2, z0, z1, "#f0c878", studs=True)
    for k in range(6):
        zc = z0 + 6.0 + 10.0 * k
        for t in range(5):
            zz = zc - 4.8 + 2.0 * t
            ln = 3.2 if t == 0 else (2.2 if t % 2 == 0 else 1.4)
            box(h, RULER_U - 3.8, RULER_U - 3.8 + ln, 1.2, 1.26, zz - 0.14, zz + 0.14, INK, collide=False)
    box(h, RULER_U - 4.0, RULER_U + 4.0, 1.2, 1.24, z0, z0 + 0.8, GOLD, collide=False)
    box(h, RULER_U - 4.0, RULER_U + 4.0, 1.2, 1.24, z1 - 0.8, z1, GOLD, collide=False)
    # five coloured pencils, tied together
    z0, z1 = 124.0, 180.0
    box(h, PENCIL_U - 4.6, PENCIL_U + 4.6, 0.0, 1.5, z0, z1, KRAFT)
    for k, c in enumerate(("#d8402a", GOLD, "#3c9a5a", "#2468d0", VIOLET)):
        uu = PENCIL_U - 3.68 + 1.84 * k
        point = 1 if k % 2 else -1
        b.box([h.x(uu), 1.52, (z0 + z1) / 2.0], [1.78, 0.2, z1 - z0 + 0.4], c, collide=False)
        for s in (-1, 1):
            b.box([h.x(uu), 0.8, (z0 + z1) / 2.0 + s * (z1 - z0 + 0.4) / 2.0], [1.7, 1.3, 0.3], c if s != point else EDGE,
                  collide=False)
        zt = z1 if point > 0 else z0
        b.cone([h.x(uu), 0.8, zt + point * 1.9], [1.7, 3.6, 1.5], "#f0cf96", r=[point * math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cone([h.x(uu), 0.8, zt + point * 3.1], [0.66, 1.3, 0.6], c, r=[point * math.pi / 2.0, 0.0, 0.0], collide=False)
    for zz in (z0 + 7.0, z1 - 7.0, (z0 + z1) / 2.0):
        box(h, PENCIL_U - 4.8, PENCIL_U + 4.8, 0.05, 1.76, zz - 0.5, zz + 0.5, king["main"], collide=False)
    # reeds of torn paper, lilies folded out of the margins
    for uu, zz, s in ((40.0, 134.0, 1.0), (72.0, 168.0, 1.1), (112.0, 131.0, 1.0), (92.0, 132.0, 0.9), (166.0, 137.0, 1.1),
                      (60.0, 176.0, 1.0), (118.0, 172.0, 0.9), (190.0, 172.0, 1.2)):
        gy = ground_y(uu, zz)
        for k, facing in enumerate(("x+", "z+")):
            cut(h, "grass", uu, gy, zz, 8.0 * s, 7.0 * s, facing, king["leaf"][k], d=0.4)
    for uu, zz in ((46.0, 158.0), (64.0, 142.0), (110.0, 148.0), (128.0, 140.0), (162.0, 160.0), (186.0, 146.0)):
        if ground_y(uu, zz) > -1.0:
            continue
        b.add("disc", [h.x(uu), -0.44, zz], [4.6, 4.6, 0.12], "#7ac07a" if h.team == "red" else "#6ab0c0", r=[-math.pi / 2.0, 0.0, 0.0],
              collide=False)
        b.add("flower", [h.x(uu), 0.0, zz], [3.0, 3.0, 0.9], EDGE, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
        b.add("disc", [h.x(uu), 0.46, zz], [1.0, 1.0, 0.16], GOLD, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)


def _inkwell(b, h: Half) -> None:
    """The Inkwell, tipped over at the head of the river: in at its neck,
    along inside it, and out through the hole somebody has knocked in the
    bottom -- which is the lair's side."""
    king = ours(h)
    u0, u1, z0, z1 = WELL_INK
    glass = {"material": "glass", "alpha": 0.34}
    tint = "#ff9a8a" if h.team == "red" else "#8ab8ff"
    zm = (z0 + z1) / 2.0
    high = 24.0
    # its side on the page: a floor of old ink, ankle deep
    box(h, u0, u1, 0.0, 0.8, z0, z1, king["ink_dark"], studs=True)
    box(h, 196.0, u0, 0.0, 0.8, zm - 8.0, zm + 8.0, king["ink_dark"], studs=True)
    box(h, u0 + 2.0, u1 - 2.0, 0.8, 0.98, z0 + 4.0, z1 - 4.0, king["ink"], collide=False, material="glass", alpha=0.7)
    # the glass: eight flat sides, near enough
    for s in (-1, 1):
        for inset, y0, y1 in ((0.0, 5.0, 17.0), (3.0, 17.0, 21.0), (3.0, 0.8, 5.0)):
            lo, hi = sorted((zm + s * (16.0 - inset), zm + s * (14.0 - inset)))
            box(h, u0, u1, y0, y1, lo, hi, tint, **glass)
        # a bright line down each shoulder, where the lamp catches it
        lo, hi = sorted((zm + s * 13.2, zm + s * 11.6))
        box(h, u0 + 3.0, u1 - 3.0, high + 0.02, high + 0.12, lo, hi, EDGE, collide=False)
    box(h, u0, u1, 21.0, high, zm - 13.0, zm + 13.0, tint, **glass)
    # the shoulder, the neck, the lip
    kit.holed_wall(b, "z", h.x(u0 + 1.0), 2.0, zm - 11.0, zm + 11.0, 0.8, 21.0, tint,
                   holes=[(zm - 6.0, zm + 6.0, 0.0, 11.0)], **glass)
    for s in (-1, 1):
        lo, hi = sorted((zm + s * 6.0, zm + s * 7.6))
        box(h, 199.0, u0, 0.8, 11.0, lo, hi, tint, **glass)
        lo, hi = sorted((zm + s * 6.0, zm + s * 8.6))
        box(h, 196.0, 199.0, 0.8, 11.0, lo, hi, EDGE if h.team == "blue" else "#ffe0d0", material="glass", alpha=0.62)
    box(h, 199.0, u0, 11.0, 12.6, zm - 7.6, zm + 7.6, tint, **glass)
    box(h, 196.0, 199.0, 11.0, 13.6, zm - 8.6, zm + 8.6, EDGE if h.team == "blue" else "#ffe0d0", material="glass", alpha=0.62)
    # the bottom, with the hole in it
    kit.holed_wall(b, "z", h.x(u1 - 1.0), 2.0, zm - 11.0, zm + 11.0, 0.8, 21.0, tint,
                   holes=[(zm - 5.0, zm + 6.0, 0.0, 11.4)], **glass)
    for zz, yy, w, spin in ((zm - 5.0, 9.6, 3.0, 0.5), (zm + 6.0, 8.4, 3.4, -0.6), (zm + 1.0, 11.4, 3.6, 3.0), (zm - 2.6, 11.4, 2.6, 2.8)):
        b.add("tri", [h.x(u1 - 1.0), yy, zz], [w, w * 1.4, 1.2], tint, r=[0.0, TURN["x+"], spin], collide=False, material="glass", alpha=0.5)
    for uu, zz, s in ((252.0, zm - 7.0, 1.6), (254.0, zm + 9.0, 2.0), (250.6, zm + 7.4, 1.2)):
        b.add("tri", [h.x(uu), 0.4 + ground_y(uu, zz), zz], [s * 1.6, s * 2.0, 0.5], tint, r=[-math.pi / 2.0 + 0.2, 0.6, 0.0], collide=False,
              material="glass", alpha=0.6)
    # the label, on top now
    box(h, 214.0, 240.0, high + 0.12, high + 0.2, zm - 10.0, zm + 10.0, CREAM, collide=False)
    for a, c, d, e in ((214.6, 239.4, zm - 9.4, zm - 8.8), (214.6, 239.4, zm + 8.8, zm + 9.4), (214.6, 215.2, zm - 8.8, zm + 8.8),
                       (238.8, 239.4, zm - 8.8, zm + 8.8)):
        box(h, a, c, high + 0.2, high + 0.26, d, e, king["main"], collide=False)
    name = "ember red" if h.team == "red" else "frost blue"
    story(b, h.x(227.0) - text_width(name, 6.0) / 2.0, zm - 2.6, name, 6.0, y=high + 0.2)
    story(b, h.x(227.0) - text_width("shake well", 3.4) / 2.0, zm + 4.6, "shake well", 3.4, y=high + 0.2)
    # inside: nibs dropped point down, a shelf of dried ink, the light
    for uu, zz, lean in ((216.0, zm - 8.4, 0.2), (228.0, zm + 8.2, -0.25), (238.0, zm - 8.0, 0.16)):
        box(h, uu - 1.6, uu + 1.6, 0.8, 6.6, zz - 0.9, zz + 0.9, STEEL, material="metal")
        b.cone([h.x(uu), 9.4, zz], [3.0, 5.6, 1.7], STEEL, collide=False, material="metal")
        box(h, uu - 0.16, uu + 0.16, 3.0, 6.7, zz - 0.96, zz + 0.96, INK, collide=False)
    for k, (uu, w) in enumerate(((221.6, 5.4), (233.4, 6.0))):
        box(h, uu - w / 2, uu + w / 2, 0.8, 2.6, zm - 2.2 + 3.0 * k, zm + 1.8 + 3.0 * k, king["ink"], studs=True)
    for uu in (214.0, 227.0, 240.0):
        box(h, uu - 0.5, uu + 0.5, 20.6, 21.0, zm - 9.0, zm + 9.0, king["neon"], collide=False, material="neon")
    # the cork, thrown aside
    h.cyl(200.0, 3.2, 122.0, 7.0, 6.4, 7.0, "#c89a62", studs=True)
    h.cyl(200.0, 6.6, 122.0, 5.2, 0.4, 5.2, king["ink_dark"], collide=False)


# ================================================================ the north
def _carousel(b: kit.RelayArea) -> None:
    """The carousel book: another book altogether, stood on end and opened
    right round until its covers meet -- four rooms back to back, a tale in
    each, with an arch cut through from every one to the next."""
    cx, cz, arm = CAROUSEL
    for half, top, c in ((29.0, 0.8, VIOLET), (26.6, 1.6, CREAM)):
        sheet(b, -half, half, cz - half, cz + half, top, 0.8, c)
    y, high = 1.6, 15.0
    walls = {("x", -1): KINGDOM["red"]["main"], ("x", 1): KINGDOM["blue"]["main"], ("z", -1): VIOLET, ("z", 1): VIOLET}
    for h in halves(b):
        king = ours(h)
        for p, q, ya, yb in ((2.5, 9.0, y, high), (17.0, arm, y, high), (9.0, 17.0, y + 9.4, high)):
            box(h, p, q, ya, yb, cz - 0.8, cz + 0.8, walls[("x", h.sx)])
            box(h, p + 0.1, q + (0.3 if q < 10.0 else -0.1), ya + (0.05 if ya == y else -0.3), yb + 0.4 - 0.02 * (p > 10.0), cz - 0.3,
                cz + 0.3, EDGE, collide=False)
        # ribbon ties, where the covers are tied back
        box(h, arm - 1.4, arm + 0.2, y, high + 2.4, cz - 1.5, cz + 1.5, king["cloth"])
        b.sphere([h.x(arm - 0.6), high + 3.6, cz], [2.4, 2.4, 2.4], GOLD, collide=False, material="metal")
        # what each room is of: a wood and a town, a sea and a sky
        for sz in (-1, 1):
            face = "z+" if sz > 0 else "z-"
            zf = cz + sz * 0.9
            for uu in (5.8, 21.4):
                kind, w, hh, c, dec = ((("fir", 5.6, 9.0, "#3c9a5a", "fir"), ("town", 6.4, 6.0, "#c85a86", "town"))[sz > 0] if h.sx < 0
                                       else (("wave", 6.6, 4.0, "#2f8fb8", "wave"), ("cloud", 6.6, 4.4, EDGE, "cloud"))[sz > 0])
                cut(h, kind, uu, y + (0.0 if kind != "cloud" else 6.4), zf + sz * 0.5, w, hh, face, c, dec=dec, d=0.6)
            cut(h, "sun" if h.sx < 0 else "moon", 21.0, y + 8.6, zf + sz * 0.05, 4.4 if h.sx < 0 else 3.2, 4.4, face,
                GOLD if h.sx < 0 else "#dfe8ff", dec="sun" if h.sx < 0 else "moon", d=0.4)
    for sz in (-1, 1):
        for p, q, ya, yb in ((2.5, 9.0, y, high), (17.0, arm, y, high), (9.0, 17.0, y + 9.4, high)):
            lo, hi = sorted((cz + sz * p, cz + sz * q))
            box(b, -0.8, 0.8, ya, yb, lo, hi, walls[("z", sz)])
            box(b, -0.3, 0.3, ya + (0.05 if ya == y else -0.3), yb + 0.4 - 0.02 * (p > 10.0), lo + 0.1, hi - 0.1, EDGE, collide=False)
        lo, hi = sorted((cz + sz * (arm - 1.4), cz + sz * (arm + 0.2)))
        box(b, -1.5, 1.5, y, high + 2.4, lo, hi, VIOLET_DARK)
        b.sphere([0.0, high + 3.6, cz + sz * (arm - 0.6)], [2.4, 2.4, 2.4], GOLD, collide=False, material="metal")
        words(b, sz * 0.8, y + 11.4, cz + sz * 13.0, "then", 1.6, "x+" if sz > 0 else "x-")
    # the spine they all open from, and the big top the horses go round under
    box(b, -2.5, 2.5, y, 30.0, cz - 2.5, cz + 2.5, GOLD)
    for k in range(5):
        yy = y + 3.0 + 5.4 * k
        box(b, -2.8, 2.8, yy, yy + 1.0, cz - 2.8, cz + 2.8, (EDGE, VIOLET)[k % 2], collide=False)
    b.cyl([0.0, 30.6, cz], [48.0, 1.2, 48.0], EDGE, collide=False)
    for k in range(16):
        # the big top from underneath: gores, and a lamp at the end of each
        a = k * math.pi / 8.0
        b.box([math.sin(a) * 11.6, 29.96 - 0.01 * (k % 4), cz + math.cos(a) * 11.6], [4.2, 0.08, 21.0], (KINGDOM["red"]["main"], EDGE, KINGDOM["blue"]["main"], GOLD)[k % 4],
              r=[0.0, a, 0.0], collide=False)
        b.sphere([math.sin(a) * 23.4, 29.7, cz + math.cos(a) * 23.4], [1.3, 1.3, 1.3], GLOW, collide=False, material="neon")
    b.cone([0.0, 36.6, cz], [47.0, 11.0, 47.0], VIOLET, collide=False)
    b.cone([0.0, 44.4, cz], [18.0, 9.0, 18.0], GOLD, collide=False)


def _stage(b: kit.RelayArea) -> None:
    """The picture stage at the head of the fold: a toy theatre, three sets
    in its slots, and the strings and pencil marks behind it."""
    half, z0, z1 = STAGE
    y = STAGE_Y
    sheet(b, -half, half, z0, z1, y, y, WOOD_PALE)
    for k in range(9):
        zz = z0 + 1.5 + 3.0 * k
        box(b, -half + 0.2, half - 0.2, y, y + 0.03, zz - 0.06, zz + 0.06, WOOD_DARK, collide=False)
    kit.flight(b, "z", z1 + 5.2, z1, -30.0, 30.0, 0.0, y, GOLD, fill=0.0, rise=R)
    front = z1 - 1.0
    for h in halves(b):
        king = ours(h)
        # the arch: a pillar, half the beam, the curtain drawn back, the wings
        box(h, half - 7.0, half, y, 31.0, front - 1.2, front + 1.0, king["main"])
        box(h, half - 7.4, half + 0.4, y, y + 2.0, front - 1.6, front + 1.4, GOLD)
        box(h, half - 7.4, half + 0.4, 27.6, 28.6, front - 1.5, front + 1.3, GOLD, collide=False)
        panel(h, half - 3.5, 15.6, front + 1.0, 4.6, 20.0, "z+", king["main"], decal="popup_stitch", d=0.14)
        box(h, 0.0, half, 31.0, 37.0, front - 1.2, front + 1.0, king["dark"])
        box(h, 0.0, half + 0.4, 37.0, 38.0, front - 1.6, front + 1.4, GOLD, collide=False)
        for k in range(5):
            cut(h, "scallop", 4.0 + 8.0 * k, 28.4, front - 0.4, 8.0, 3.0, "z+", GOLD, d=0.4)
        cut(h, "curtain", 32.8, y, front - 2.4, 13.0, 27.6, "z+" if h.sx > 0 else "z-", king["cloth"], dec="card", d=0.8)
        solid(h, 34.6, 39.0, y, y + 9.0, front - 2.8, front - 2.0)
        for k, (a, c, zz) in enumerate(((27.0, 41.0, -187.0), (22.0, 36.0, -193.0), (28.0, 42.0, -199.0))):
            stand_z(h, zz, 1.4, [(a, c, y, y + 5.4)], king["layers"][k + 1], base=y)
            n = 2
            for j in range(n):
                w = (c - a) / n
                cut(h, "fir" if h.sx < 0 else "peaks", a + w * (j + 0.5), y + 4.8, zz, w * (1.0 if h.sx < 0 else 1.05), 12.0 - k,
                    "z+", king["layers"][k + 1], dec="fir" if h.sx < 0 else "peaks", d=0.9)
            solid(h, a + 1.0, c - 1.0, y + 5.4, y + 7.6, zz - 0.4, zz + 0.4)
        # the backcloth, the way round behind it, and what it says there
        box(h, 0.0, half - 4.0, y, 26.0, z0, z0 + 1.0, "#ffd9a8" if h.sx < 0 else "#a8d0f4")
        box(h, 0.0, half - 4.0, y, y + 7.0, z0 + 1.0, z0 + 1.1, "#ffb870" if h.sx < 0 else "#7ab4ec", collide=False)
        for k in range(3):
            box(h, 6.0 + 13.0 * k, 7.2 + 13.0 * k, 0.0, 25.0, z0 - 1.0, z0, WOOD_DARK)
        for u, ln in ((12.0, 9.0), (24.0, 13.0), (34.0, 7.0)):
            rod(b, [h.x(u), 26.0, z0 - 0.4], [h.x(u + 1.5), 26.0 - ln, z0 - 0.6], 0.16, EDGE)
            box(h, u + 0.7, u + 2.3, 25.0 - ln, 26.2 - ln, z0 - 1.0, z0, EDGE, collide=False, decal="popup_tab", dw=True)
    cut(b, "burst", 0.0, 36.0, front + 1.3, 25.0, 13.0, "z+", GOLD, d=0.6)
    b.add("spikecrown", [0.0, 50.6, front], [9.0, 5.0, 9.0], GOLD, collide=False, material="metal")
    words(b, 0.0, 43.2, front + 1.62, "the play", 3.6, "z+")
    words(b, -14.0, 13.0, z0, "do not wave from here", 1.7, "z-")
    words(b, 20.0, 8.4, z0, "pull gently", 1.9, "z-")
    words(b, 20.0, 19.0, z0, "this way up", 1.9, "z-")


def _mountains(b, h: Half) -> None:
    """The card mountains: contours to climb, peaks slotted into them, and
    the lookout on the top sheet."""
    king = ours(h)
    # the far range, right at the head of the page
    for u, w, hh, z, tone in ((62.0, 46.0, 34.0, -213.6, 7), (100.0, 52.0, 42.0, -213.0, 8), (122.0, 34.0, 26.0, -212.4, 6)):
        gy = min(ground_y(uu, -212.0) for uu in (u - w * 0.4, u, u + w * 0.4))
        cut(h, "peaks", u, gy, z, w, hh, "z+", king["hill"][tone], dec="peaks", d=0.8)
    # nearer ones to get behind
    for u, z, w, hh, facing, tone in ((72.5, -177.5, 14.0, 10.0, "z+", 4), (107.5, -182.5, 14.0, 11.0, "z+", 5),
                                      (92.5, -167.5, 12.0, 8.0, "z+", 3), (77.5, -197.5, 13.0, 10.0, "x+", 6)):
        gy = ground_y(u, z)
        cut(h, "peaks", u, gy, z, w, hh, facing, king["hill"][tone], dec="peaks", d=1.0)
        for f, a, c in ((0.42, 0.0, 0.42), (0.24, 0.42, 0.68)):
            if facing[0] == "z":
                solid(h, u - w * f, u + w * f, gy + hh * a, gy + hh * c, z - 0.5, z + 0.5)
            else:
                solid(h, u - 0.5, u + 0.5, gy + hh * a, gy + hh * c, z - w * f, z + w * f)
    # the lookout: a pin with a flag on it stuck in the summit, a seat
    lv = page().lv
    best = max(((lv[i][j], -abs((i + 0.5) * CELL - PEAKS[0]) - abs(Z0 + (j + 0.5) * CELL - PEAKS[1]), i, j)
                for i in range(14, 24) for j in range(2, 12)))
    pu, pz, py = (best[2] + 0.5) * CELL, Z0 + (best[3] + 0.5) * CELL, best[0] * R
    h.cyl(pu, py + 7.0, pz, 0.7, 14.0, 0.7, STEEL, material="metal")
    b.sphere([h.x(pu), py + 14.8, pz], [2.2, 2.2, 2.2], king["main"], collide=False)
    cut(h, "flag", pu + 4.4, py + 8.4, pz, 8.4, 5.0, "z+", king["main"], d=0.3)


def _tear(b, h: Half) -> None:
    """The tear: somebody turned this page too fast.  Its layers show down
    both sides, it has been mended with tape, and from its bed an open stair
    goes down into the worm's burrow."""
    king = ours(h)
    strata = (CREAM, KRAFT, king["page2"], CREAM_DARK)
    lo = -TEAR_D
    # what the layers under the page are cut from, all round it
    ring = carve((125.0, 174.0, -HALF[1] - 6.0, -108.0),
                 list(TEAR) + [(SPUR[0] - 1.6, SPUR[1] + 1.6, SLOT_Z[0], -100.0)])
    for r in ring:
        box(h, r[0], r[1], lo - 2.0, CEIL, r[2], r[3], KRAFT, decal="popup_edges", dw=True)
    for k, (u0, u1, z0, z1) in enumerate(TEAR):
        box(h, u0, u1, lo - 2.0, lo, z0, z1, CREAM_DARK, studs=True)
        west = k % 2 == 0
        for j in range(4):
            a, c = (u0 + 3.0 * j, u0 + 3.0 * (j + 1)) if west else (u1 - 3.0 * (j + 1), u1 - 3.0 * j)
            box(h, a, c, lo, -R * (j + 1), z0, z1, strata[(j + k) % 4], studs=True)
        a, c = (u1 - 4.0, u1) if west else (u0, u0 + 4.0)
        if k == 3:
            c = u0 + 2.6            # (the slot's stair needs the room)
        box(h, a, c, lo, lo / 2.0, z0 + 3.0, z1 - 3.0, strata[(k + 1) % 4], studs=True)
        # the torn fibres along both rims
        for u, yaw in ((u0, -math.pi / 2.0), (u1, math.pi / 2.0)):
            n = max(1, int(round((z1 - z0) / 13.0)))
            ln = (z1 - z0) / n
            for i in range(n):
                s = 1.0 if yaw < 0 else -1.0
                real = yaw if h.sx > 0 else -yaw
                part = b.add("pk_torn", [h.x(u + s * 0.35), 0.17, z0 + ln * (i + 0.5)], [ln + 0.2, 2.8, 0.26], EDGE,
                             r=[-math.pi / 2.0, real, 0.0], collide=False, decal="popup_card")
                part["dw"] = 1
    # mended: two strips of tape, cut with the teeth
    for z0, z1, u0, u1 in ((-183.0, -175.0, 135.4, 171.6), (-131.0, -123.0, 133.4, 169.6)):
        box(h, u0, u1, 0.0, 0.5, z0, z1, TAPE, material="glass", alpha=0.86)
        for s, u in ((-1, u0), (1, u1)):
            for i in range(5):
                zz = z0 + (z1 - z0) * (i + 0.5) / 5.0
                box(h, *sorted((u, u + s * 0.7)), 0.0, 0.44, zz - 0.45, zz + 0.45, TAPE, collide=False)
    # what turns up in the layers
    words(h, 160.0, lo + 6.0, -114.0, "worm", 2.0, "z-")
    for u, z, s, ch in ((146.0, -203.0, 4.0, "f"), (152.0, -177.6, 4.4, "j"), (150.0, -152.0, 3.8, "q")):
        block(h, u, z, s, ch, KRAFT, y=lo)
    for u, z in ((157.4, -158.0), (142.6, -186.0)):
        b.add("ring", [h.x(u), lo + 5.6, z], [3.6, 0.9, 3.6], STEEL, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")


def level_here(u, z, r) -> Optional[float]:
    """The height of the page round a point, if it is level for ``r`` about."""
    p = page()
    found = {p.lv[i][j] for i, j in p.cells((u - r, u + r, z - r, z + r))}
    return found.pop() * R if len(found) == 1 else None


def middle(u: float, z: float) -> Tuple[float, float]:
    """The middle of the contour cell a point is in."""
    return (math.floor(u / CELL) + 0.5) * CELL, Z0 + (math.floor((z - Z0) / CELL) + 0.5) * CELL


def _forest(b, h: Half) -> None:
    """The cut-out forest: firs in two halves slotted together, all one way
    round because that is how they come out of the sheet."""
    for k, (u, z, s) in enumerate(((42, -152, 1.1), (54, -158, 1.3), (67, -152, 1.0), (82, -151, 1.25), (99, -157, 1.0),
                                   (113, -152, 1.2), (72, -137, 1.35), (88, -133, 1.0), (101, -141, 1.3), (113, -127, 1.0),
                                   (66, -121, 1.0), (81, -117, 1.2), (93, -104, 1.0), (117, -104, 1.25), (62, -102, 1.1),
                                   (77, -97, 1.0), (47, -122, 1.25), (52, -97, 1.0), (122, -98, 0.9), (36, -88, 0.9))):
        uu, zz = middle(u, z)
        fir(h, uu, zz, s, tone=k % 4)
    king = ours(h)
    for u, z, s in ((60, -146, 1.1), (92, -146, 1.0), (75, -126, 1.0), (106, -116, 1.2), (88, -92, 1.0), (56, -112, 1.0)):
        uu, zz = middle(u, z)
        gy = ground_y(uu, zz)
        for k, facing in enumerate(("x+", "z+")):
            cut(h, "grass", uu, gy, zz, 6.0 * s, 4.6 * s, facing, king["leaf"][(k + 1) % 4], d=0.4)
    # toadstools to get behind: a stalk, a cap to stand on
    for u, z, s in ((57, -134, 1.0), (96, -122, 1.2), (120, -142, 0.9)):
        uu, zz = middle(u, z)
        gy = ground_y(uu, zz)
        box(h, uu - 1.3 * s, uu + 1.3 * s, gy, gy + 4.6 * s, zz - 1.3 * s, zz + 1.3 * s, EDGE)
        h.cyl(uu, gy + 5.4 * s, zz, 8.4 * s, 1.8 * s, 8.4 * s, king["main"], studs=True)
        for i in range(4):
            a = i * math.pi / 2.0 + 0.6
            h.cyl(uu + math.cos(a) * 2.6 * s, gy + 6.34 * s, zz + math.sin(a) * 2.6 * s, 1.5 * s, 0.12, 1.5 * s, EDGE, collide=False)
        h.cyl(uu, gy + 4.4 * s, zz, 7.0 * s, 0.3, 7.0 * s, CREAM_DARK, collide=False)


def _garden(b, h: Half) -> None:
    """The pressed garden: somebody has been keeping flowers in the book.
    The flat ones are taped down with their names beside them, the dried ones
    stand, and the press they were done in has been left lying on the page."""
    king = ours(h)
    # the press: two boards and four big screws, open enough to run through
    x0, x1, z0, z1 = 184.0, 216.0, -170.0, -148.0
    box(h, x0, x1, 0.0, 1.4, z0, z1, WOOD, studs=True)
    box(h, x0, x1, 11.8, 13.2, z0, z1, WOOD, studs=True)
    for uu in (x0 + 2.4, x1 - 2.4):
        for zz in (z0 + 2.4, z1 - 2.4):
            h.cyl(uu, 6.6, zz, 1.7, 10.4, 1.7, STEEL, material="metal")
            h.cyl(uu, 14.1, zz, 3.2, 1.8, 3.2, STEEL, material="metal")
            box(h, uu - 2.6, uu + 2.6, 14.2, 15.4, zz - 0.4, zz + 0.4, STEEL, material="metal")
    for k in range(3):
        box(h, x0 + 5.0 + 0.3 * k, x1 - 5.0 - 0.3 * k, 11.0 - 0.8 * k, 11.8 - 0.8 * k, z0 + 1.2, z1 - 1.2,
            (KRAFT, CREAM, king["pale"])[k], studs=False)
    for uu, zz, w, d in ((194.0, -164.0, 8.0, 1.2), (206.0, -154.0, 8.0, 1.2)):
        box(h, uu - w / 2, uu + w / 2, 1.4, 6.8, zz - d / 2, zz + d / 2, CREAM)
        for facing, zf in (("z+", zz + d / 2), ("z-", zz - d / 2)):
            sticker(h, "leaf", uu, 4.1, zf, 2.6, 4.6, facing, king["leaf"][0], d=0.2, edge=0.0)
    words(h, 200.0, 12.5, z1, "do not open", 1.1, "z+")
    # the pressed ones
    n = 0
    for u, z, r, kind, tone in ((230, -128, 6.5, "flower", 0), (190, -120, 6.0, "flower", 1), (246, -150, 6.5, "leaf", 2),
                                (228, -158, 6.5, "flower", 3), (246, -176, 6.0, "flower", 1), (182, -205, 6.0, "leaf", 0),
                                (216, -210, 5.0, "flower", 2), (206, -186, 6.0, "leaf", 3), (180, -134, 5.0, "flower", 0),
                                (222, -180, 6.0, "flower", 1), (276, -140, 7.0, "flower", 0), (270, -118, 6.0, "leaf", 1),
                                (244, -112, 6.0, "flower", 3), (284, -106, 6.0, "flower", 2), (250, -196, 5.0, "leaf", 0)):
        uu, zz = u, z
        gy = level_here(uu, zz, r * 0.8)
        if gy is None:
            continue
        n += 1
        c = king["leaf"][tone]
        box(h, uu - 0.4, uu + 0.4, gy, gy + 0.12, zz, zz + r * 1.0, king["stem"], collide=False)
        b.add(kind, [h.x(uu), gy + 0.2, zz - r * 0.2], [r * 1.5, r * 1.5, 0.3] if kind == "flower" else [r * 1.0, r * 1.7, 0.3], c,
              r=[-math.pi / 2.0, 0.3 * n * h.sx, 0.0], collide=False)
        if kind == "flower":
            b.add("disc", [h.x(uu), gy + 0.42, zz - r * 0.2], [r * 0.5, r * 0.5, 0.2], GOLD, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
        # the tape it is held by
        box(h, uu - 2.4, uu + 2.4, gy + 0.14, gy + 0.2, zz + r * 0.62, zz + r * 0.62 + 1.4, TAPE, collide=False)
    # the dried ones: seed heads on stalks as tall as a street lamp
    for k, (u, z, hh, kind) in enumerate(((178, -148, 15.0, "sun"), (222, -140, 13.0, "flower"), (238, -166, 17.0, "sun"),
                                          (196, -200, 14.0, "flower"), (228, -196, 16.0, "sun"), (212, -120, 14.0, "sun"),
                                          (252, -132, 13.0, "flower"), (200, -132, 16.0, "flower"), (240, -206, 13.0, "flower"))):
        uu, zz = middle(u, z)
        gy = ground_y(uu, zz)
        box(h, uu - 0.6, uu + 0.6, gy, gy + hh, zz - 0.6, zz + 0.6, king["stem"])
        for s in (-1, 1):
            sticker(h, "leaf", uu + s * 1.8, gy + hh * (0.42 + 0.12 * s), zz, 2.4, 4.6, "z+", king["leaf"][(k + 1) % 4], d=0.3, edge=0.2,
                    spin=-s * 1.0)
        if kind == "sun":
            cut(h, "sun", uu, gy + hh - 3.0, zz + 0.8, 8.0, 8.0, "z+", king["leaf"][k % 4], dec="comb", d=0.8)
        else:
            sticker(h, "flower", uu, gy + hh + 1.0, zz + 0.6, 7.4, 7.4, "z+", king["leaf"][k % 4], d=0.8, edge=0.4)
            sticker(h, "disc", uu, gy + hh + 1.0, zz + 1.1, 2.6, 2.6, "z+", GOLD, d=0.6, edge=0.0)
    # low hedges of folded paper
    for u, z, w, d in ((190, -140, 9.0, 3.0), (232, -148, 3.0, 9.0), (216, -132, 9.0, 3.0), (190, -178, 9.0, 3.0), (226, -172, 9.0, 3.0),
                       (244, -140, 3.0, 9.0), (206, -206, 9.0, 3.0), (184, -108, 9.0, 3.0), (232, -116, 9.0, 3.0), (258, -156, 3.0, 9.0)):
        uu, zz = middle(u, z)
        gy = max(ground_y(uu + a, zz + c) for a in (-w / 2 + 0.1, 0.0, w / 2 - 0.1) for c in (-d / 2 + 0.1, 0.0, d / 2 - 0.1))
        low = min(ground_y(uu + a, zz + c) for a in (-w / 2 + 0.1, 0.0, w / 2 - 0.1) for c in (-d / 2 + 0.1, 0.0, d / 2 - 0.1))
        box(h, uu - w / 2, uu + w / 2, low, gy + 5.0, zz - d / 2, zz + d / 2, king["leaf"][int(u) % 4], decal="popup_leaves", dw=True)
        facing = "z+" if w > d else "x+"
        cut(h, "grass", uu, gy + 4.7, zz, max(w, d) + 0.6, 3.0, facing, king["leaf"][(int(u) + 1) % 4], d=0.6)
    # and in among the clover, one with four leaves
    for k, (u, z) in enumerate(((262, -196), (267, -192), (258, -189), (266, -200), (271, -186), (262, -183), (275, -194), (254, -201))):
        u, z = middle(u, z)
        gy = ground_y(u, z)
        lucky = k == 3
        b.add("clover4" if lucky else "shamrock", [h.x(u), gy + 0.16, z], [3.4, 3.4, 0.24], "#3c9a5a" if not lucky else "#5ac86a",
              r=[-math.pi / 2.0, k * 0.9, 0.0], collide=False)
        box(h, u - 0.12, u + 0.12, gy, gy + 0.12, z + 1.0, z + 2.4, "#2f7a48", collide=False)


# ================================================================ the words
STORY = (("red", -57.5, "once upon a page, a dragon lit"), ("red", 57.5, "a fire. too hot to hoot, said"),
         ("blue", -57.5, "the owl next door, and blew it"), ("blue", 57.5, "out. and that is how it begna."))


def set_in(text: str) -> float:
    """The size a line of the story is set in, to fill its page's measure."""
    return min(12.0, 135.0 / text_width(text, 1.0))


def _roads(b: kit.RelayArea) -> None:
    """The story itself, two lines to a page (left page first, as you would
    read it), and its own punctuation stood up in the road for cover."""
    for team, z, text in STORY:
        story(b, -237.0 if team == "red" else 102.0, z, text, set_in(text))
    for h in halves(b):
        king = ours(h)
        for sz in (-1, 1):
            # ruled lines the letters stand between
            for dz in (-6.6, 6.6):
                lay(h, (102.0, 236.0, sz * 57.5 + dz - 0.12, sz * 57.5 + dz + 0.12), king["ink2"], lift=0.022)
        for u, z, ch, s in ((120.0, -53.4, ",", 4.0), (126.0, -53.4, ",", 4.0), (152.0, -62.0, "!", 3.4), (186.0, -53.6, ".", 4.6),
                            (222.0, -61.6, ":", 3.6), (112.0, 61.6, "!", 3.4), (140.0, 53.4, ".", 4.6), (166.0, 61.4, ":", 3.4),
                            (222.0, 53.4, ",", 4.0), (228.0, 53.4, ",", 4.0), (236.0, 61.0, ".", 4.4)):
            shade(h, u - s / 2, u + s / 2, z - s / 2, z + s / 2)
            mark(h, u, z, ch, s, (king["ink"], VIOLET, king["ink2"])[int(u) % 3], y=0.0)


def _margin(b: kit.RelayArea) -> None:
    """The margin at the foot of the page: where the quill writes the match
    down, and what readers have left there before."""
    for h in halves(b):
        king = ours(h)
        # a card stood up: the library's, and a doodle
        shade(h, 114.0, 146.0, 203.0, 204.0)
        stand_z(h, 203.5, 1.2, [(114.0, 146.0, 0.0, 17.0)], CREAM)
        for a, c in ((116.0, 118.4), (141.6, 144.0)):
            box(h, a, c, 0.0, 3.0, 200.6, 202.9, king["stem"])
            box(h, a, c, 0.0, 5.0, 204.1, 206.0, king["stem"])
        face = 202.9
        box(h, 115.0, 145.0, 13.4, 13.7, face - 0.05, face, king["ink2"], collide=False)
        if h.team == "red":
            for y, text, size in ((15.2, "the library", 2.6), (11.6, "last out to a gnome,", 2.1), (9.0, "two cats, a lighthouse", 2.0),
                                  (6.4, "keeper and a robot.", 2.1), (3.4, "due back. overdue.", 2.4)):
                words(h, 130.0, y, face, text, size, "z-")
        else:
            words(h, 130.0, 15.2, face, "i was bored in this bit", 2.0, "z-")
            panel(h, 123.4, 7.0, face, 12.4, 12.4, "z-", CREAM, decal="popup_doodle", d=0.06)
            words(h, 138.0, 9.6, face, "x marks", 1.9, "z-")
            words(h, 138.0, 7.0, face, "the flag", 1.9, "z-")
        # rubber stamps, their handles up; a pencil sharpener and what it made
        for u, z, s in ((66.0, 205.0, 1.0), (176.0, 196.0, 1.1), (232.0, 186.0, 1.0)):
            uu, zz = middle(u, z)
            gy = ground_y(uu, zz)
            box(h, uu - 2.3 * s, uu + 2.3 * s, gy, gy + 1.0, zz - 2.3 * s, zz + 2.3 * s, king["ink"])
            box(h, uu - 2.1 * s, uu + 2.1 * s, gy + 1.0, gy + 3.4, zz - 2.1 * s, zz + 2.1 * s, WOOD, studs=True)
            h.cyl(uu, gy + 5.4, zz, 1.8 * s, 4.0, 1.8 * s, WOOD_DARK)
            h.sphere(uu, gy + 8.4, zz, 4.0 * s, 3.8 * s, 4.0 * s, king["main"], collide=False)
        box(h, 205.0, 217.0, 0.0, 7.0, 180.0, 188.0, STEEL, studs=True, material="metal")
        box(h, 206.4, 215.6, 7.0, 7.5, 181.0, 187.0, "#8f9aa8", material="metal")
        h.cyl(205.0, 3.6, 184.0, 5.4, 0.3, 5.4, INK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        words(h, 211.0, 3.8, 180.0, "sharp", 2.4, "z-")
        for k, (u, z, w) in enumerate(((198.0, 184.0, 7.0), (193.0, 191.0, 5.4), (200.0, 178.0, 5.0), (222.0, 178.0, 6.0))):
            gy = ground_y(u, z)
            b.add("fan", [h.x(u), gy + 0.5, z], [w, w * 0.7, 0.7], "#f0cf96", r=[-1.2, k * 1.3 * h.sx, 0.0], collide=False)
            b.add("fan", [h.x(u + 0.6), gy + 0.9, z + 0.8], [w * 0.8, w * 0.6, 0.6], (king["main"], GOLD)[k % 2],
                  r=[-1.0, (k * 1.3 + 0.5) * h.sx, 0.0], collide=False)


def _ears(b, h: Half) -> None:
    """The dog-ears: the page's corners, turned up. Good places to lie."""
    king = ours(h)
    for sz in (-1, 1):
        # a parapet of folded paper round the top sheet, looking down the page
        gy = ground_y(292.0, sz * 207.0)
        box(h, 280.0, 288.0, ground_y(284.0, sz * 207.0), gy + 2.6, *sorted((sz * 206.0, sz * 208.0)), EDGE)
        for k, (u, z, ch) in enumerate(((277.5, 187.5, "n"), (267.5, 202.5, "b"))):
            block(h, u, sz * z, 3.8, ch, (GOLD, king["pale"])[k])
    fir(h, 282.5, -172.5, 1.0, 1)
    fir(h, 272.5, 167.5, 1.1, 2)
    fir(h, 252.5, 187.5, 0.9, 0)
    bush(h, 272.5, 107.5, 1.0, 3)
    bush(h, 292.5, -112.5, 1.1, 0)
    bush(h, 212.5, 112.5, 1.0, 2)


def _stickers(b, h: Half) -> None:
    """The sticker sheet: rewards, for a book read right to the end.  Some
    have been peeled already; the rest have got up on their tabs."""
    king = ours(h)
    sheet(h, 256.0, 294.0, 116.0, 149.0, 0.8, 0.8, EDGE)
    for a, c, d, e in ((256.6, 293.4, 116.6, 117.0), (256.6, 293.4, 148.0, 148.4), (256.6, 257.0, 117.0, 148.0), (293.0, 293.4, 117.0, 148.0)):
        box(h, a, c, 0.8, 0.84, d, e, king["light"], collide=False)
    # where the ones that have gone used to be
    for shape, u, z, w in (("star", 264.0, 142.0, 6.4), ("heart", 276.0, 121.6, 6.0), ("disc", 288.6, 131.0, 5.6), ("disc", 262.0, 130.0, 5.0),
                           ("star", 287.0, 144.0, 5.4)):
        b.add(shape, [h.x(u), 0.84, z], [w, w, 0.06], CREAM_DARK, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
    # the ones still here: what it is, its size, and the two boxes inside it
    for shape, u, z, w, hh, facing, c, boxes in (
            ("star", 265.0, 122.0, 12.0, 12.0, "z+", GOLD, ((0.20, 0.0, 0.40), (0.42, 0.40, 0.70), (0.14, 0.70, 0.94))),
            ("heart", 280.0, 131.0, 11.0, 10.4, "x+", "#ff5a7a", ((0.22, 0.0, 0.34), (0.44, 0.34, 0.90))),
            ("rocket", 270.0, 134.0, 7.0, 15.0, "z+", "#3fb8d8", ((0.34, 0.0, 0.34), (0.26, 0.34, 0.78))),
            ("balloon", 288.0, 121.0, 8.4, 11.0, "x+", VIOLET, ((0.14, 0.0, 0.24), (0.42, 0.24, 0.92))),
            ("shamrock", 279.0, 143.0, 10.0, 10.4, "z+", "#4ab86a", ((0.10, 0.0, 0.30), (0.40, 0.30, 0.90)))):
        y = 0.8
        sticker(h, shape, u, y + hh / 2.0 + 0.5, z, w, hh, facing, c, d=1.0, edge=0.5)
        along_x = facing[0] == "z"
        du, dz = (0.0, 0.4) if along_x else (0.4, 0.0)
        box(h, u + du - 1.6, u + du + 1.6, y, y + 0.06, z + dz - 1.6, z + dz + 1.6, CREAM, collide=False, decal="popup_tab", dw=True)
        for f, lo, hi in boxes:
            a, e = (w * f, 0.5) if along_x else (0.5, w * f)
            solid(h, u + du - a, u + du + a, y + hh * lo, y + 0.5 + hh * hi, z + dz - e, z + dz + e)
    cut(h, "burst", 264.6, 0.8 + 1.6, 147.2, 15.0, 10.5, "z-", king["main"], d=0.9)
    solid(h, 259.6, 269.6, 0.8, 11.0, 146.8, 147.6)
    words(h, 264.6, 9.2, 146.7, "well", 2.8, "z-")
    words(h, 264.6, 6.6, 146.7, "done!", 2.8, "z-")


# ================================================================== the edge
def _edge(b: kit.RelayArea) -> None:
    """The edge of the page: its printed border, glass nobody sees, and the
    rest of the book fanned out underneath, down to its cloth boards."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    p = page()
    for h in halves(b):
        king = ours(h)
        lo, hi = h.xs(hx, hx + m)
        box(b, lo, hi, 0.0, WALL_TOP, -hz - m, hz + m, EDGE, alpha=0.0)
        # the border: a run of vine in gold, going up and down with the page
        for sz in (-1, 1):
            for i in range(2, 57, 2):
                u = i * CELL
                lv = {p.lv[a][c] for a in (i, i + 1) for c in ((0, 1) if sz < 0 else (NZ - 1, NZ - 2))}
                if len(lv) == 1 and min(lv) >= 0 and not (sz < 0 and 125.0 <= u <= 170.0) and not (sz < 0 and u < 50.0):
                    b.box([h.x(u + CELL), lv.pop() * R + 0.04, sz * 209.0], [2 * CELL, 0.07, 4.6], king["main"],
                          collide=False, decal="popup_border")["dw"] = 1
        for j in range(4, 82, 2):
            z = Z0 + j * CELL
            lv = {p.lv[i][c] for i in (58, 59) for c in (j, j + 1)}
            if len(lv) == 1:
                part = b.box([h.x(295.0), lv.pop() * R + 0.04, z + CELL], [2 * CELL, 0.07, 4.6], king["main"],
                             r=[0.0, math.pi / 2.0, 0.0], collide=False, decal="popup_border")
                part["dw"] = 1
        # the pages underneath, and the boards
        for k in range(9):
            out = 1.4 + 2.3 * k
            top = -0.9 - 1.5 * k
            c = (CREAM, CREAM_DARK, king["page2"])[k % 3]
            box(h, hx + 4.0, hx + m + out, top - 1.2, top, -hz - m - out, hz + m + out, c, collide=False,
                decal="popup_edges", dw=True)
            for sz in (-1, 1):
                box(h, 0.0, hx + 4.0, top - 1.2, top, *sorted((sz * (hz + 4.0), sz * (hz + m + out))), c, collide=False,
                    decal="popup_edges", dw=True)
        for inset, c, y in ((0.0, king["cloth"], -15.6), (4.0, GOLD, -15.4), (5.0, king["cloth"], -15.3)):
            n = 0.3 * inset             # (the gold and the cloth on it stop short of the board's own edges)
            box(h, hx + 4.0 + n, hx + m + 44.0 - inset, y - 2.6, y, -hz - m - 40.0 + inset, hz + m + 40.0 - inset, c, collide=False)
            for sz in (-1, 1):
                box(h, 6.0 + n, hx + 4.0 + n, y - 2.6, y, *sorted((sz * (hz + 4.0 + n), sz * (hz + m + 40.0 - inset))), c, collide=False)
        # the headband, where the pages are bound
        for sz in (-1, 1):
            for k in range(3):
                b.cyl([h.x(1.4 + 2.8 * k), -5.0, sz * (hz + m + 6.0)], [2.6, 12.0, 2.6], (VIOLET, GOLD)[k % 2], collide=False)
    for sz in (-1, 1):
        lo, hi = sorted((sz * hz, sz * (hz + m)))
        box(b, -hx, hx, 0.0, WALL_TOP, lo, hi, EDGE, alpha=0.0)
    # the gutter's soft shade, down the middle of the spread
    for z0, z1, y in ((-230.9, -206.0, 0.0), (-172.0, -142.0, 0.0), (-82.0, -46.0, 0.0), (-45.0, 45.0, 0.0), (46.0, 145.0, 0.0),
                      (193.0, 230.9, 0.0)):
        b.add("pk_stamp", [0.0, y + 0.05, (z0 + z1) / 2.0], [22.0, z1 - z0, 0.02], INK, r=[-math.pi / 2.0, 0.0, 0.0], collide=False,
              alpha=-1.0, decal="popup_gutter")


def quilt_y(x: float, z: float) -> float:
    """How high the quilt lies: down by the book, up over whoever is in the
    bed -- two legs running away under the foot of it, and their toes."""
    out = max(0.0, abs(x) - 330.0) + max(0.0, abs(z) - 262.0)
    y = -34.0 + 9.0 * math.sin(x * 0.011 + 1.0) * math.cos(z * 0.009) + 6.0 * math.sin(x * 0.023 + z * 0.017)
    y += 10.0 * min(1.0, out / 160.0)
    if z < -230.0:
        for side in (-1, 1):
            d = abs(x - side * 150.0) / 78.0
            leg = max(0.0, 1.0 - d * d) * 40.0
            toe = max(0.0, 1.0 - (((z + 560.0) / 74.0) ** 2 + (d * 1.1) ** 2)) * 84.0
            y += max(leg * min(1.0, (-z - 230.0) / 120.0), toe)
    if z > 330.0:
        y += min(1.0, (z - 330.0) / 150.0) * 46.0 * max(0.0, 1.0 - (x / 430.0) ** 2)
    if abs(x) > 560.0:
        y -= (abs(x) - 560.0) * 0.9
    return y


QUILT = ("#d8485a", "#f2a03c", "#f6d05a", "#58a86a", "#3f86d8", "#7a52c0", "#e87aa8", "#f4ead2")


def _bed(b: kit.RelayArea) -> None:
    """Beyond the book: the bed it is being read in.  The patchwork quilt,
    the pillows against the headboard, the window with the moon in it and the
    shelf the book came off."""
    s = 68.0
    n = 0
    for i in range(-10, 11):
        for j in range(-11, 11):
            x, z = i * s, (j + 0.5) * s
            if abs(x) < 345.0 and abs(z) < 262.0:
                continue
            y = quilt_y(x, z)
            sx = (quilt_y(x + 20.0, z) - quilt_y(x - 20.0, z)) / 40.0
            sz = (quilt_y(x, z + 20.0) - quilt_y(x, z - 20.0)) / 40.0
            n = (i * 5 + j * 3 + (i * i + j) % 3) % 8
            b.add("pk_quilt", [x, y - 3.0, z], [s * 1.05 * math.hypot(1.0, sx), 22.0, s * 1.05 * math.hypot(1.0, sz)], QUILT[n],
                  r=[-math.atan(sz) * -1.0, 0.0, math.atan(sx)], collide=False,
                  decal="popup_quilt_" + ("spots", "stars", "check")[(i + 2 * j) % 3])["dw"] = 1
    # the headboard, its knobs, two pillows
    box(b, -440.0, 440.0, -60.0, 250.0, 716.0, 736.0, "#6e4526", collide=False)
    box(b, -400.0, 400.0, -20.0, 214.0, 712.0, 716.0, "#8a5a34", collide=False)
    for k in range(5):
        x = -320.0 + 160.0 * k
        box(b, x - 62.0, x + 62.0, 10.0, 190.0, 709.0, 712.0, "#a8713c", collide=False)
    for sx in (-1, 1):
        box(b, *sorted((sx * 440.0, sx * 470.0)), -80.0, 290.0, 712.0, 742.0, "#7d5230", collide=False)
        b.sphere([sx * 455.0, 312.0, 727.0], [48.0, 48.0, 48.0], GOLD, collide=False, material="metal")
        b.add("pk_quilt", [sx * 190.0, 66.0, 664.0], [300.0, 74.0, 190.0], "#fbf3e4", r=[-0.95, sx * 0.06, 0.0], collide=False,
              decal="popup_card")["dw"] = 1
    # the window, the night in it, its curtains
    wx, wz = -430.0, -770.0
    box(b, wx - 130.0, wx + 130.0, 60.0, 330.0, wz, wz + 4.0, "#3148d8", collide=False)
    b.add("disc", [wx + 40.0, 236.0, wz + 5.6], [66.0, 66.0, 4.0], "#fff6d8", collide=False, material="neon")
    for k in range(16):
        b.add("star", [wx - 112.0 + (k * 53) % 226, 84.0 + (k * 37) % 226, wz + 4.8], [7.0, 7.0, 2.0], "#fff2c0", collide=False,
              material="neon")
    for k, (x0, x1, y0, y1) in enumerate(((-140.0, -130.0, 50.0, 330.0), (130.0, 140.0, 50.0, 330.0), (-142.0, 142.0, 330.0, 342.0),
                                          (-146.0, 146.0, 44.0, 60.0), (-4.0, 4.0, 60.0, 330.0), (-130.0, 130.0, 190.0, 198.0))):
        box(b, wx + x0, wx + x1, y0, y1, wz + 2.0 + 0.1 * k, wz + 12.0 + 0.4 * k, "#fbf3e4", collide=False)
    for sx in (-1, 1):
        b.add("pk_curtain", [wx + sx * 112.0, 196.0, wz + 18.0], [104.0, 330.0, 10.0], VIOLET, r=[0.0, 0.0 if sx < 0 else math.pi, 0.0],
              collide=False, decal="popup_card")["dw"] = 1
    # the shelf it came off, with a gap where it goes back
    sx0, sz0 = 440.0, -760.0
    for y in (20.0, 130.0, 240.0):
        box(b, sx0 - 170.0, sx0 + 170.0, y, y + 8.0, sz0 - 20.0, sz0 + 26.0, "#8a5a34", collide=False)
        x = sx0 - 164.0
        k = int(y)
        while x < sx0 + 150.0:
            w = 14.0 + (k * 7) % 17
            hgt = 62.0 + (k * 13) % 34
            if not (y == 130.0 and 20.0 < x - sx0 < 62.0):
                box(b, x, x + w - 1.0, y + 8.0, y + 8.0 + hgt, sz0 - 12.0, sz0 + 20.0, COVERS[k % 8], collide=False)
                box(b, x + 1.4, x + w - 2.4, y + 20.0, y + 23.0, sz0 + 20.0, sz0 + 20.6, GOLD, collide=False)
            x += w
            k += 1


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    """Everything that moves (static/js/worlds/blackout_relay/popup.js)."""
    b.rig("popup_reader", 0.0, 0.0, 500.0)
    b.rig("popup_lamp", 330.0, -30.0, 560.0, head_p=[70.0, 330.0, 300.0])
    b.rig("popup_wheel", WHEEL[0], WHEEL[1], WHEEL[2], r=WHEEL[3])
    b.rig("popup_backbed", 0.0, 0.0, -560.0)
    b.rig("popup_carousel", CAROUSEL[0], 17.6, CAROUSEL[1], r=20.0)
    b.rig("popup_theatre", 0.0, STAGE_Y, STAGE[1] + 2.4, w=62.0)
    b.rig("popup_quill", 0.0, 0.0, 204.0, w=104.0)
    b.rig("popup_waves", 0.0, -0.7, 169.0, w=54.0)
    b.rig("popup_clock", 0.0, 47.0, 0.0, r=9.6, bell_y=59.6)
    b.rig("popup_plane", 0.0, 62.0, 20.0, r=150.0)
    for x, z, r, seed in ((-150.0, 40.0, 90.0, 1.0), (150.0, -40.0, 90.0, 2.0), (0.0, -150.0, 70.0, 3.0), (20.0, 150.0, 80.0, 4.0)):
        b.rig("popup_cranes", x, 52.0 + 5.0 * seed, z, n=7, r=r, seed=seed)
    b.rig("popup_strings", 0.0, 0.0, 0.0)
    b.rig("popup_turn", 0.0, 0.0, 0.0)
    # (what is indoors, so that it does not snow there)
    b.rig("popup_flurry", 0.0, 0.0, 0.0, roofs=[[0.0, 60.0, -34.0, 34.0, WALLS], [*MILL, MILL_DECK], [*SHOP, 24.0], [*WELL_INK, 24.0],
                                                [*LAIR, 27.0], [26.0, 46.0, 94.0, 112.0, 18.0], [28.0, 46.0, 118.0, 134.0, 18.0],
                                                [52.0, 68.0, 100.0, 116.0, 20.0], [184.0, 216.0, -170.0, -148.0, 12.0]])
    # the last word of the last line has been set wrong, and somebody has
    # been sent to scratch it out
    _, z, text = STORY[-1]
    b.rig("popup_editor", 0.0, 0.0, 0.0, at_p=[102.0 + text_width(text[:-3], set_in(text)), 0.0, z])
    for h in halves(b):
        x = h.x
        b.rig("popup_dragon" if h.team == "red" else "popup_owl", x(252.0), LAIR_Y + LAIR_H + 4 * R, 0.0, yaw=h.yaw_in, team=h.team)
        b.rig("popup_pinwheel", x(180.0), 44.4, -75.6, r=17.0, team=h.team)
        b.rig("popup_gears", x(180.0), MILL_Y, -78.2, team=h.team, chute_p=[x(188.9), 11.4, -81.1])
        b.rig("popup_press", x(191.0), SHOP_Y + 2.6, 84.0, line_p=[x(171.0), SHOP_Y + 11.4, 83.6], q=[x(186.0), SHOP_Y + 11.4, 83.6],
              team=h.team)
        b.rig("popup_boats", x(110.0), -0.5, 153.0, sx=h.sx, team=h.team,
              run_path=[[x(u), -0.5, river_z(u)] for u in range(188, 24, -12)] + [[x(12.0), -0.5, 168.0]])
        b.rig("popup_worm", x((READING[0] + READING[1]) / 2.0), BURROW + 2.4, 0.0, yaw=h.yaw_in, team=h.team)
        for u, z, w, d, seed in ((75.0, 0.0, 54.0, 10.0, 1.0), (134.0, 0.0, 44.0, 44.0, 2.0), (190.0, 0.0, 46.0, 10.0, 3.0),
                                 (146.0, -62.0, 8.0, 50.0, 4.0), (154.0, 60.0, 8.0, 50.0, 5.0)):
            b.rig("popup_marks", x(u), BURROW + 6.6, z, w=w, d=d, seed=seed, team=h.team)
        for u, y, z, s, seed in ((11.0, WALLS, -10.0, 1.0, 1.0), (11.0, WALLS, 28.0, 0.9, 2.0), (33.0, WALLS, 0.0, 0.9, 3.0),
                                 (50.0, WALLS, 0.0, 0.9, 4.0), (9.0, VAULT_H, -28.0, 0.5, 5.0), (9.0, VAULT_H, 37.0, 0.5, 6.0)):
            b.rig("popup_comb", x(u), y, z, s=s, seed=seed, team=h.team)
        for u, z, n, r, seed in ((84.0, -140.0, 9, 20.0, 1.0), (214.0, -130.0, 10, 22.0, 2.0), (258.0, 92.0, 9, 22.0, 3.0),
                                 (232.0, 108.0, 8, 16.0, 4.0), (262.0, 166.0, 9, 16.0, 5.0), (80.0, 78.0, 7, 12.0, 6.0),
                                 (168.0, 118.0, 8, 14.0, 7.0), (246.0, -84.0, 8, 20.0, 8.0)):
            spots = []
            rng = random.Random(int(seed * 977))
            while len(spots) < n:
                a, d = rng.uniform(0.0, 2.0 * math.pi), r * math.sqrt(rng.random())
                uu, zz = middle(u + math.cos(a) * d, z + math.sin(a) * d)
                uu, zz = uu + rng.uniform(-1.4, 1.4), zz + rng.uniform(-1.4, 1.4)
                gy = ground_y(uu, zz)
                spots.append([x(uu), max(0.0, gy), zz] if gy >= 0.0 else [x(u), ground_y(u, z), z])
            b.rig("popup_sprouts", x(u), ground_y(u, z), z, spots_path=spots, seed=seed, team=h.team)
        b.rig("popup_dolls", x(9.0), 0.0, 117.0, team=h.team, yaw=math.pi / 2.0 if h.sx < 0 else -math.pi / 2.0)
        for k, (u, z, yaw, s, small) in enumerate(((60.0, -128.0, 0.6, 1.2, 0), (68.0, -131.0, 2.2, 0.8, 1), (95.0, -147.0, -0.9, 1.1, 0))):
            uu, zz = middle(u, z)
            b.rig("popup_deer", x(uu), ground_y(uu, zz), zz, yaw=yaw * h.sx, seed=k + 1.0, s=s, small=small, team=h.team)
        b.rig("popup_flutter", x(212.0), ground_y(212.0, -126.0), -126.0, n=7, seed=1.0)
        b.rig("popup_flutter", x(238.0), ground_y(238.0, -186.0), -186.0, n=6, seed=2.0)
        b.rig("popup_silverfish", x(190.0), BURROW, 6.8, seed=1.0, n=4, run_path=[[x(168.0), BURROW, 6.9], [x(212.0), BURROW, 6.9]])
        b.rig("popup_silverfish", x(150.0), -TEAR_D, -170.0, seed=2.0, n=5,
              run_path=[[x(152.0), -TEAR_D, -120.0], [x(146.0), -TEAR_D, -142.0], [x(148.0), -TEAR_D, -168.0], [x(150.0), -TEAR_D, -194.0], [x(146.0), -TEAR_D, -212.0]])
        b.rig("popup_fish", x(110.0), -0.5, 153.0, team=h.team, run_path=[[x(u), -0.5, river_z(u)] for u in (40, 62, 76, 92, 114, 134, 164, 186)])
        b.rig("popup_bunting", x(26.0), 15.6, 103.0, q=[0.0, 13.0, 103.0], seed=2.0, team=h.team, sag=2.2)
        b.rig("popup_bunting", x(28.0), 15.4, 125.0, q=[0.0, 12.6, 125.0], seed=3.0, team=h.team, sag=2.2)
        b.rig("popup_bunting", x(22.0), WALLS - 1.0, -20.0, q=[0.0, WALLS - 1.6, -20.0], seed=4.0, team=h.team, sag=2.0, chain=1)
        b.rig("popup_bunting", x(22.0), WALLS - 1.0, 20.0, q=[0.0, WALLS - 1.6, 20.0], seed=5.0, team=h.team, sag=2.0, chain=1)
        for u, z, yaw, seed in ((66.0, 19.5, h.yaw_out, 1.0), (170.0, -44.0, h.yaw_out, 2.0), (198.0, 44.0, h.yaw_in, 3.0)):
            b.rig("popup_tabs", x(u), ground_y(u, z), z, yaw=yaw, seed=seed, team=h.team)
        b.rig("popup_glint", x(100.0), -0.46, 153.0, team=h.team, sx=h.sx,
              run_path=[[x(u), -0.46, river_z(u)] for u in range(30, 196, 9)], neck_p=[x(197.0), 6.0, (WELL_INK[2] + WELL_INK[3]) / 2.0])


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the Castle in the Fold"), (0, 38, "the vault"), (0, 110, "Much Folding"), (0, 169, "the violet pool"),
                       (0, -112, "the carousel book"), (0, -190, "the picture stage"), (0, 203, "the margin")):
        b.landmark(x, z, name)
    for h in halves(b):
        red = h.team == "red"
        for u, z, name in ((107, 0, "the ember O" if red else "the frost O"), (143, 0, "the ember shout" if red else "the frost shout"),
                           (188, 0, "the ember crease" if red else "the frost crease"),
                           (262, 0, "the Dragon's Lair" if red else "the Owl's Hollow"),
                           (104, -78, "the ember tale tree" if red else "the frost tale tree"),
                           (180, -90, "the ember mill" if red else "the frost mill"),
                           (180, 85, "the ember print shop" if red else "the frost print shop"),
                           (122, 92, "Eraser Hill"), (227, 146, "the red inkwell" if red else "the blue inkwell"),
                           (102, 153, "the ruler"), (152, 152, "the pencils"),
                           (150, -165, "the ember tear" if red else "the frost tear"), (275, 132, "the sticker sheet"),
                           (90, -188, "the card mountains"), (90, -125, "the cut-out forest"),
                           (200, -159, "the flower press"), (285, -200, "the head dog-ear"), (285, 200, "the foot dog-ear"),
                           (134, 6, "the bookworm's reading room")):
            b.landmark(h.x(float(u)), float(z), name)


def build(b: kit.RelayArea) -> None:
    b.relay("the Castle in the Fold", 62.0)
    b.intro = ["The Pop-Up Kingdom -- a war on the open pages of a book, and somebody is reading it.",
               "Muster in the castle on the fold; the flags stand on the last line of each page, in the "
               "Dragon's Lair and the Owl's Hollow.",
               "The bookworm's stair is in the vault under the castle, and the ribbon runs from its tower "
               "to the lairs' back doors. The finger points at whoever has a flag."]
    b.extra.update({"accent": GOLD, "weather": "confetti"})
    _contours(b)
    _castle(b)
    for h in halves(b):
        _gate(b, h)
        _shout(b, h)
        _crease(b, h)
        _flats(b, h)
        _lair(b, h)
        _burrow(b, h)
        _ribbon(b, h)
        _tree(b, h)
        _mill(b, h)
        _shop(b, h)
        _village(b, h)
        _eraser(b, h)
        _river(b, h)
        _inkwell(b, h)
        _mountains(b, h)
        _tear(b, h)
        _forest(b, h)
        _garden(b, h)
        _ears(b, h)
        _stickers(b, h)
    _carousel(b)
    _stage(b)
    _roads(b)
    _margin(b)
    _edge(b)
    _bed(b)
    _rigs(b)
    _landmarks(b)
    b.camera(-46.0, 44.0, 150.0, 10.0, 16.0, -30.0)
    b.camera(-150.0, 26.0, 66.0, -262.0, 14.0, -10.0)
    b.camera(120.0, 40.0, -150.0, 196.0, 10.0, -20.0)
    b.camera(92.0, 34.0, 196.0, 220.0, 2.0, 110.0)
    b.camera(-20.0, 24.0, -60.0, 40.0, 10.0, -200.0)
