"""Parliament of Owls: an ancient wood at midnight, its trees as big as towers
and their feet lost in the mist, where owls the size of houses sit in wigs and
judge whoever comes by.  When their eyes are shut, run; when they open, do not
move a feather.

The course sets off through the Root Gate, down into the Cells under the hill
(acorns rolling down the passage, the prisoners looking on) and up under the
**First Bench**: three owls over a fallen birch, all three waking together --
freeze, or get under a leaf, where they cannot see you.  Inside the Hollow Tree
**clockwork moths** go round and round a great lantern and carry you up it; off
the bough at the top you go down again on **feathers**, falling and rocking
from an owl in moult.  In the Library of Pellets the librarian's two lamps
wander over the floor; the Weaver's **webs** throw you up to the Moon Pool,
where the moon's reflection is solid enough to ride across; the Windfall's
**boughs** swing you on.  Then the Grand Chamber: seven owls in a ring, each
watching the wedge of floor in its own colour, their eyes opening one after
another round you -- and the Scales of Justice, which a blow of the gavel sends
up to the Judge's shoulder, the wig's own curls for a stair, round the back of
the head, and the crown, with the whole moon behind it.

The twist: **FULL MOON** -- the shadow slides off the moon, every eye in the
wood opens twice as often, and glowing leaves come down to hide under.

                                  the Moon Pool        the Windfall
      the Library   the webs   CP4  ( )~~~( )~~> bough > bough   N
      [________]~~~> o  o  o ^       50,-97       96,-116  132,-71 |
       CP3 | 9,-40                                          CP5   v
      feathers                                        ( the Grand Chamber )     the moon
           | 9,16                                      100,4  seven owls    [the Judge] O
       CP2 | the Great Bough                               v the Scales >>>^  FINISH
      [the Hollow Tree] -3,72                              138,41        152,104,4
           ^ CP1
      the First Bench (-86..-39,99)
    Root Gate -157,72 > the Cells (y 10) > the lane (y 18) ^
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple, Union

from ..kit import ArenaArea, letters, sign_decal
from .common import JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#10305a", "horizon": "#2f93a0", "sun": [-0.36, 0.62, -0.70], "clouds": 0.3, "tint": "#2c4c5e"}
AMBIENT = "#b8e0ee"
GROUND = "#0c3440"
FOG = 900.0

# ------------------------------------------------------------------ colours
BARK, BARK_D, BARK_L = "#5c4a50", "#3e3038", "#7a646a"
BIRCH, BIRCH_L, BIRCH_D = "#b8c8c4", "#dfe9e4", "#6e8486"
ROOT, ROOT_D = "#76533c", "#523828"
SOIL, SOIL_D, CLAY = "#5a3c2c", "#3c281e", "#8a5638"
MOSS, MOSS_L, MOSS_D = "#3aa06c", "#6ecb8a", "#26705a"
TEALS = ("#1c6a70", "#278478", "#35a08c")               # the leaves in the dark
DEEP = ("#103c4c", "#14485a", "#195668")                # the wood further off
LITTER = ("#d86a2a", "#f0963a", "#b0482a", "#e8b440", "#96502c", "#3f8f7c")
HONEY, HONEY_D, HONEY_L = "#e0a058", "#b87a3c", "#f6c884"
CAP, CAP_L, CREAM, STEM = "#ff7a30", "#ffb45a", "#fff0d2", "#f2e6cc"
AMBER, LAMP, GLOW = "#ffb52a", "#ffd27a", "#7affe0"
SILVER, SILVER_D, SILVER_L = "#c4d6e2", "#7f98ac", "#eef6fb"
SCARLET, SCARLET_D, ERMINE = "#d02234", "#8e1526", "#fbf7ef"
GOLD, GOLD_D, IRON = "#eec152", "#b4862a", "#2c3040"
NAVY, NAVY_L, PLUM = "#20345e", "#35528a", "#5a3a78"
WIG, WIG_D = "#f2f4f0", "#c9d2d6"
WATER = "#1b5a74"
INK_ = "#1c1a22"

THEME = {
    "deck": BIRCH, "trim": BARK, "trim_m": "", "under": BARK_D, "post": BARK_D,
    "stone_a": SILVER, "stone_b": SILVER_L, "rail": ROOT, "arch": "#3c2a6e",
    "finish": SCARLET, "glow": "#ffc85a", "pad": SILVER_L, "boost": GLOW,
    "belt": BARK_D, "roller": GOLD, "hub": GOLD_D, "start": "#a0552e",
    "gate": "#7affe0", "look": "", "ring": GOLD, "grate": IRON,
}

# the seven owls of the Grand Chamber, round from the Judge (who is one of
# them): each has a colour, and the floor in front of it is that colour
COURT = (("the Judge", "#d23a48", "#a82838"), ("amber", "#e8a83c", "#c4842a"), ("leaf", "#62b04c", "#468a3a"),
         ("teal", "#34b0a4", "#22877e"), ("blue", "#4c86d8", "#3465ae"), ("violet", "#8a62cc", "#6a46a4"),
         ("rose", "#d85a9a", "#ac3e78"))
CX, CY, CZ = 100.0, 62.0, 4.0            # the middle of its floor
RING_IN, RING_OUT = 14.0, 32.0

Colour = Union[str, Callable[[float, float], str]]


# =============================================================== the pieces
def _span(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, c: str,
          **kw: Any) -> Dict[str, Any]:
    """A box from corner to corner."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def _over(part: Dict[str, Any]) -> Dict[str, Any]:
    """Its decal printed on every side of it, not just its front."""
    part["dw"] = 1
    return part


class Spot:
    """A little frame standing at (x, y, z), turned by ``yaw`` and ``s`` times
    the size: what is built in it is given facing +z, about its foot."""

    def __init__(self, b: ArenaArea, x: float, y: float, z: float, yaw: float = 0.0, s: float = 1.0):
        self.b, self.x, self.y, self.z, self.yaw, self.s = b, x, y, z, yaw, s
        self.c, self.n = math.cos(yaw), math.sin(yaw)
        turns = yaw / (math.pi / 2.0)
        self.square = abs(turns - round(turns)) < 1e-6

    def at(self, x: float, y: float, z: float) -> List[float]:
        return [self.x + self.s * (x * self.c + z * self.n), self.y + self.s * y,
                self.z + self.s * (-x * self.n + z * self.c)]

    def add(self, t: str, p: Sequence[float], size: Sequence[float], c: str, rx: float = 0.0, ry: float = 0.0,
            rz: float = 0.0, solid: bool = False, **kw: Any) -> Dict[str, Any]:
        solid = solid and self.square and not (rx or ry or rz)
        return self.b.add(t, self.at(*p), [v * self.s for v in size], c, r=[rx, self.yaw + ry, rz], collide=solid,
                          **kw)

    def box(self, p: Sequence[float], size: Sequence[float], c: str, **kw: Any) -> Dict[str, Any]:
        return self.add("box", p, size, c, **kw)


def _steps(b: ArenaArea, axis: str, a: float, z: float, lo: float, hi: float, ya: float, yb: float, base: float,
           colours: Sequence[str], rise: float = 1.5, **kw: Any) -> None:
    """A flight from ``a`` (at height ``ya``) to ``z`` (at ``yb``) along
    ``axis``, ``lo`` to ``hi`` across, every tread solid down to ``base``."""
    n = max(1, int(math.ceil(abs(yb - ya) / rise - 1e-6)))
    run, up = (z - a) / n, (yb - ya) / n
    for i in range(n):
        u0, u1 = sorted((a + run * i, a + run * (i + 1)))
        top = ya + up * (i + 1)
        c = colours[i % len(colours)]
        if axis == "x":
            _span(b, u0, u1, base, top, lo, hi, c, studs=True, **kw)
        else:
            _span(b, lo, hi, base, top, u0, u1, c, studs=True, **kw)


def _disc(b: ArenaArea, cx: float, cz: float, r0: float, r1: float, y0: float, y1: float, colour: Colour,
          step: float = 4.0, **kw: Any) -> None:
    """A round floor (or a ring) laid in square tiles ``step`` across, tiles of
    one colour in a row run together.  ``colour`` may be a function of where
    the tile is."""
    n = int(math.ceil(r1 / step))
    for j in range(-n, n):
        z = cz + (j + 0.5) * step
        run: Optional[Tuple[float, str]] = None
        for i in range(-n, n + 1):
            x = cx + (i + 0.5) * step
            d = math.hypot((i + 0.5) * step, (j + 0.5) * step)
            c = None
            if i < n and r0 <= d < r1:
                c = colour(x, z) if callable(colour) else colour
            if run is not None and c != run[1]:
                _span(b, run[0], x - step / 2.0, y0, y1, z - step / 2.0, z + step / 2.0, run[1], **kw)
                run = None
            if c is not None and run is None:
                run = (x - step / 2.0, c)


def _limb(b: ArenaArea, pts: Sequence[Sequence[float]], w0: float, w1: float, colours: Sequence[str],
          flat: float = 1.0, **kw: Any) -> None:
    """A root or a branch through ``pts``, ``w0`` thick at its foot and ``w1``
    at its tip: a block from each point to the next, each turned along it."""
    n = len(pts) - 1
    for i in range(n):
        p, q = pts[i], pts[i + 1]
        d = [q[k] - p[k] for k in range(3)]
        size = math.sqrt(sum(v * v for v in d))
        w = w0 + (w1 - w0) * (i + 0.5) / n
        part = b.box([(p[k] + q[k]) / 2.0 for k in range(3)], [w, w * flat, size + w * 0.55],
                     colours[i % len(colours)], r=[-math.asin(d[1] / size), math.atan2(d[0], d[2]), 0.0],
                     collide=False, **kw)
        if kw.get("decal"):
            part["dec"] = "owls_limb"            # (one that looks the same whichever way it is stretched)
            _over(part)


def _bark(b: ArenaArea, rng: random.Random, x: float, z: float, r: float, y0: float, y1: float, n: int = 12,
          colours: Sequence[str] = (BARK, BARK_D, BARK_L), tall: float = 34.0, solid: bool = True,
          skip: Sequence[Tuple[float, float]] = ()) -> None:
    """A trunk: a core, and slabs of bark standing all round it, each in a few
    lengths that never quite line up.  ``skip`` are the ways (from, to, in
    radians, 0 along +z) that are left bare."""
    b.cyl([x, (y0 + y1) / 2.0, z], [r * 1.9, y1 - y0, r * 1.9], BARK_D, collide=solid)
    for k in range(n):
        a = (k + rng.uniform(-0.12, 0.12)) / n * math.tau
        if any((a - lo) % math.tau < (hi - lo) for lo, hi in skip):
            continue
        y = y0
        while y < y1 - 1.0:
            top = min(y1, y + tall * rng.uniform(0.6, 1.3))
            if y1 - top < tall * 0.3:
                top = y1
            t = r * rng.uniform(0.10, 0.2)
            w = math.tau * r / n * rng.uniform(1.02, 1.2)
            b.box([x + math.sin(a) * (r - t * 0.2), (y + top) / 2.0, z + math.cos(a) * (r - t * 0.2)],
                  [w, top - y + 0.4, t], rng.choice(colours), r=[0.0, a, 0.0], collide=False, decal="owls_bark")
            y = top


def _roots(b: ArenaArea, rng: random.Random, x: float, z: float, r: float, y: float, n: int, reach: float, up: float,
           down: float, ways: Tuple[float, float] = (0.0, math.tau), colours: Sequence[str] = (BARK, BARK_D)) -> None:
    """Buttress roots spreading from a trunk's foot down into the mist."""
    for k in range(n):
        a = ways[0] + (k + 0.5) / n * (ways[1] - ways[0]) + rng.uniform(-0.12, 0.12)
        s, c = math.sin(a), math.cos(a)
        ln = reach * rng.uniform(0.75, 1.15)
        w = r * rng.uniform(0.34, 0.46)
        _limb(b, [(x + s * r * 0.8, y + up, z + c * r * 0.8), (x + s * (r + ln * 0.3), y + up * 0.35, z + c * (r + ln * 0.3)),
                  (x + s * (r + ln * 0.7), y - down * 0.25, z + c * (r + ln * 0.7)),
                  (x + s * (r + ln), y - down, z + c * (r + ln))], w, w * 0.45, colours, decal="owls_bark")


def _leaves(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, r: float, n: int,
            colours: Sequence[str] = TEALS, flat: float = 0.5, printed: bool = True) -> None:
    """A mass of leaves: ``n`` blocks about (x, y, z), ``r`` round."""
    for k in range(n):
        a, d = rng.uniform(0.0, math.tau), r * math.sqrt(rng.random()) * 0.72
        w = r * rng.uniform(0.55, 0.95)
        part = b.box([x + math.sin(a) * d, y + rng.uniform(-0.3, 0.34) * r * flat, z + math.cos(a) * d],
                     [w, w * flat * rng.uniform(0.7, 1.15), w * rng.uniform(0.8, 1.2)], colours[k % len(colours)],
                     r=[0.0, rng.uniform(0.04, 0.5) * rng.choice((-1.0, 1.0)), 0.0], collide=False,
                     decal="owls_leaves" if printed else "")
        if printed:
            _over(part)


def _mushroom(b: ArenaArea, x: float, y: float, z: float, h: float, r: float, cap: str = CAP, solid: bool = True,
              pool: bool = True) -> None:
    """A lantern mushroom: a pale stem, a cap that glows, its gills lit, and
    the light it throws on the ground."""
    b.cyl([x, y + h * 0.5, z], [r * 0.42, h, r * 0.42], STEM, collide=solid)
    b.cyl([x, y + h * 0.62, z], [r * 0.7, r * 0.1, r * 0.7], CREAM, collide=solid)
    b.cyl([x, y + h + r * 0.02, z], [r * 1.86, r * 0.12, r * 1.86], CREAM, collide=False)
    b.add("hemi", [x, y + h + r * 0.36, z], [r * 2.0, r * 0.62, r * 2.0], cap, collide=solid, material="neon")
    for k in range(5):
        a = k / 5.0 * math.tau + h
        b.sphere([x + math.sin(a) * r * 0.55, y + h + r * 0.52, z + math.cos(a) * r * 0.55], [r * 0.3, r * 0.16, r * 0.3],
                 CREAM, collide=False)
    if pool:
        b.cyl([x, y + 0.05, z], [r * 3.0, 0.1, r * 3.0], CAP_L, collide=False, material="neon", alpha=0.18)


def _litter(b: ArenaArea, rng: random.Random, x0: float, x1: float, z0: float, z1: float, y: float, n: int,
            colours: Sequence[str] = LITTER) -> None:
    """Fallen leaves lying about, no two at quite one height."""
    for k in range(n):
        w = rng.uniform(0.7, 1.5)
        b.box([rng.uniform(x0, x1), y + 0.036 + (k % 7) * 0.008, rng.uniform(z0, z1)], [w, 0.07, w * 0.7],
              colours[k % len(colours)], r=[0.0, rng.uniform(0.0, math.pi), 0.0], collide=False)


def _tuft(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, h: float, colour: str = MOSS_L,
          n: int = 4) -> None:
    """A tuft of grass or a fern: blades leaning out of one foot."""
    for k in range(n):
        a = k / n * math.tau + rng.uniform(-0.4, 0.4)
        lean = rng.uniform(0.25, 0.6)
        b.box([x + math.sin(a) * h * 0.25, y + h * 0.45, z + math.cos(a) * h * 0.25], [h * 0.16, h, h * 0.07], colour,
              r=[lean, a, 0.0], collide=False)


def _sign(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, facing: str = "x-",
          back: str = "#6b4a2a", fore: str = CREAM, post: float = 0.0, frame: str = "#3e2818",
          solid: bool = True) -> None:
    """A board with words on it, on a post ``post`` high if it has nothing to
    hang on; ``facing`` is the way it looks."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    if post:
        b.box([x - ox * 0.45, y - h / 2.0 - post / 2.0 + h * 0.4, z - oz * 0.45], [0.6, post + h * 0.8, 0.6], frame)
    b.box([x - ox * 0.12, y, z - oz * 0.12], [w + 0.6, h + 0.6, 0.24], frame, r=[0.0, turn, 0.0], collide=solid)
    b.box([x + ox * 0.1, y, z + oz * 0.1], [w, h, 0.2], back, r=[0.0, turn, 0.0], collide=solid,
          decal=sign_decal(text, back, fore, w / h))


def _picture(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str = "x-",
             colour: str = CREAM, post: float = 0.0, frame: str = "#3e2818", solid: bool = True) -> None:
    """A painted board: one of the pictures of static/js/worlds/sky_sprint/owls.js."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    if post:
        b.box([x - ox * 0.45, y - h / 2.0 - post / 2.0 + h * 0.4, z - oz * 0.45], [0.6, post + h * 0.8, 0.6], frame)
    b.box([x - ox * 0.12, y, z - oz * 0.12], [w + 0.6, h + 0.6, 0.24], frame, r=[0.0, turn, 0.0], collide=solid)
    b.box([x + ox * 0.1, y, z + oz * 0.1], [w, h, 0.2], colour, r=[0.0, turn, 0.0], collide=solid, decal=decal)


# ================================================================= the owls
# body, wing, wing tip, breast, its bars, the face's disc, its rim, beak
KINDS = {
    "tawny": ("#a06a3c", "#7e4e2a", "#4a2c1a", "#ecc994", "#b57a42", "#f0d8ac", "#6a4022", "#e8a832"),
    "snowy": ("#eef3f7", "#d2dee8", "#93a8ba", "#ffffff", "#c3d2de", "#fbfdff", "#a9bccb", "#3a3e48"),
    "barn": ("#e0a452", "#c0833a", "#8a5a28", "#fff1d8", "#eec98a", "#fffaf0", "#b06a34", "#e8d0a8"),
    "grey": ("#8e9cac", "#6c7a8c", "#465262", "#d2dbe4", "#94a4b4", "#dfe6ec", "#56616f", "#f0c040"),
    "horned": ("#7c5446", "#5c3a30", "#36201c", "#d49a5a", "#8e5636", "#d8945a", "#3a2420", "#2e2a2e"),
    "russet": ("#c0623a", "#984628", "#5a2818", "#f0c090", "#c67844", "#f4d2a4", "#7a3420", "#f0c040"),
}


def _owl(b: ArenaArea, x: float, y: float, z: float, yaw: float, s: float, kind: str, mantle: str = "",
         solid: bool = True, breast: int = 5, **head: Any) -> None:
    """An owl as tall as a tower, perched at (x, y, z) and looking along
    ``yaw``: about 11 ``s`` high.  Everything on it is a block -- a breast
    shingled with feathers, wings folded in rows of coverts over their long
    quills, feathered legs and talons -- and it wears a mantle in its own
    colour and a white jabot if it sits on a bench.  The head is a rig
    (``owls_head``) and takes the rest: how it is hatted, whose eyes it has."""
    body, wing, tip, front, bar, _, rim, _ = KINDS[kind]
    f = Spot(b, x, y, z, yaw, s)
    for side in (-1.0, 1.0):
        f.box([side * 1.2, 1.0, 0.7], [1.7, 1.9, 1.9], front, solid=solid)
        for k in range(3):
            f.box([side * 1.2 + (k - 1) * 0.55, 0.25, 1.9], [0.44, 0.5, 1.5], bar, solid=solid)
            f.box([side * 1.2 + (k - 1) * 0.6, 0.16, 2.8], [0.26, 0.34, 0.6], "#2a262c", rx=0.35)
    f.box([0.0, -0.5, -2.5], [2.9, 4.4, 0.6], tip, rx=0.12, decal="owls_vane")
    for side in (-1.0, 1.0):
        f.box([side * 1.1, -0.2, -2.25], [1.5, 4.0, 0.5], wing, rx=0.16, rz=side * 0.08, decal="owls_vane")
    f.box([0.0, 2.55, 0.0], [4.7, 2.7, 4.0], body, solid=solid)
    f.box([0.0, 4.65, 0.0], [5.5, 2.5, 4.7], body, solid=solid)
    f.box([0.0, 6.6, -0.05], [5.1, 1.9, 4.3], body, solid=solid)
    # the breast: rows of feathers, each lapping the one under it
    faces = (2.1, 2.32, 2.36, 2.34, 2.06)
    for r in range(5 - breast, 5):
        n = 5 if r % 2 else 4
        for k in range(n):
            f.box([(k - (n - 1) / 2.0) * 0.98, 6.55 - r * 1.12, faces[r] + 0.16], [1.04, 1.36, 0.3],
                  front if (r + k) % 2 else bar, rx=-0.2, decal="owls_vane")
    # the wings, folded: a slab, three rows of coverts, the long quills
    for side in (-1.0, 1.0):
        f.box([side * 3.0, 4.6, -0.2], [0.9, 5.2, 3.9], wing, rz=side * 0.05)
        turn = side * math.pi / 2.0
        for r in range(3):
            for k in range(4):
                f.box([side * (3.52 - r * 0.05), 6.35 - r * 1.35, 1.3 - k * 1.02 - r * 0.2], [1.12, 1.62, 0.26],
                      tip if (r + k) % 3 == 0 else (body if (r + k) % 3 == 1 else wing), ry=turn, rx=-0.14,
                      decal="owls_vane")
        for k in range(4):
            f.box([side * (3.36 - k * 0.1), 1.85 - k * 0.18, 0.4 - k * 0.92], [0.95, 3.9 - k * 0.1, 0.24], tip, ry=turn,
                  rx=-0.05, decal="owls_vane")
    if mantle:
        # the mantle of its bench, trimmed in gold, and the jabot
        f.box([0.0, 7.05, -0.05], [6.5, 1.1, 5.0], mantle, solid=solid)
        f.box([0.0, 6.42, -0.05], [6.75, 0.34, 5.25], GOLD, material="metal", solid=solid)
        for side in (-1.0, 1.0):
            f.box([side * 1.75, 5.2, 2.72], [1.5, 3.2, 0.36], mantle, solid=solid)
            f.box([side * 1.75, 3.62, 2.72], [1.62, 0.3, 0.44], GOLD, material="metal", solid=solid)
        for k in range(3):
            f.box([0.0, 6.35 - k * 0.72, 2.86 + k * 0.07], [1.5 - k * 0.24, 0.8, 0.34], ERMINE)
    else:
        f.box([0.0, 7.0, 0.05], [5.3, 0.8, 4.6], rim, solid=solid)
    nx, ny, nz = f.at(0.0, 7.5, 0.15)
    b.rig("owls_head", nx, ny, nz, yaw=yaw, s=s, c=list(KINDS[kind]), **head)


# ================================================================ the ground
def _patch(b: ArenaArea, rng: random.Random, x0: float, x1: float, z0: float, z1: float, top: float, base: float,
           colours: Sequence[str], soil: str = SOIL, cut: float = 8.0) -> None:
    """A terrace of the forest floor: soil down to ``base`` with a turf of
    moss or leaves on it, laid in lengths of a few tints."""
    _span(b, x0, x1, base, top - 0.9, z0, z1, soil)
    along_x = (x1 - x0) >= (z1 - z0)
    a, e = (x0, x1) if along_x else (z0, z1)
    n = max(1, int(round((e - a) / cut)))
    for k in range(n):
        u0, u1 = a + (e - a) * k / n, a + (e - a) * (k + 1) / n
        c = colours[(k + int(abs(top * 7))) % len(colours)]
        if along_x:
            _span(b, u0, u1, top - 0.9, top, z0, z1, c, studs=True)
        else:
            _span(b, x0, x1, top - 0.9, top, u0, u1, c, studs=True)


RUST = ("#b85a2c", "#a04c28", "#c86e34")               # turf under deep leaves
GREEN = (MOSS, "#35946a", "#46ad76")


# ============================================================ the Root Gate
def _gate(c: Course, rng: random.Random) -> None:
    """The start: a hill of leaves at the foot of the oldest tree in the wood,
    two of its roots grown into a gate over the way in with the House's name
    hung from it; the hedgehog clerk at their stump, a machine that gives out
    leaves with numbers on, and the mice going home over the gate by
    lantern-light."""
    b = c.b
    y = 20.0
    c.start(-157.0, y, 72.0, math.pi / 2.0, width=34.0, depth=22.0)
    _span(b, -168.0, -146.0, 2.0, 18.7, 55.4, 88.6, SOIL)
    # the hill, stepping up either side and behind
    for side in (-1.0, 1.0):
        def zz(a: float, e: float) -> Tuple[float, float]:
            return tuple(sorted((72.0 + side * a, 72.0 + side * e)))
        for a, e, top, cols in ((17.2, 23.0, 21.3, RUST), (23.0, 29.0, 22.8, GREEN), (29.0, 35.0, 24.4, RUST)):
            _patch(b, rng, -172.0 + a * 0.12, -147.0 - (a - 17.0) * 0.35, *zz(a, e), top, 0.0 + (a - 17.0) * 0.4, cols)
        _patch(b, rng, -180.0, -172.0 + 17.2 * 0.12, *zz(12.0, 30.0), 23.6, 0.0, GREEN)
        # knuckles of root breaking the ground
        _limb(b, [(-181.0, 27.0, 72.0 + side * 13.0), (-172.0, 25.0, 72.0 + side * 21.0),
                  (-162.0, 23.4, 72.0 + side * 25.5), (-152.0, 21.6, 72.0 + side * 24.0)], 3.4, 1.2, (BARK, BARK_L))
    _patch(b, rng, -180.0, -168.2, 60.0, 84.0, 21.4, 0.0, RUST)
    _bark(b, rng, -202.0, 72.0, 27.0, -60.0, 190.0, n=16, tall=44.0)
    _roots(b, rng, -202.0, 72.0, 27.0, 16.0, 5, 26.0, 26.0, 60.0, ways=(math.pi, math.tau))
    # the gate: a root from either side, and the one that has grown across
    for side in (-1.0, 1.0):
        _limb(b, [(-182.0, 62.0, 72.0 + side * 20.0), (-168.0, 63.0, 72.0 + side * 28.0),
                  (-155.0, 55.0, 72.0 + side * 31.0), (-147.0, 41.0, 72.0 + side * 29.0),
                  (-143.5, 26.0, 72.0 + side * 25.5), (-141.0, 6.0, 72.0 + side * 24.0)], 9.0, 5.0, (BARK, BARK_L, BARK),
              decal="owls_bark")
        _span(b, -146.0, -141.0, 2.0, 30.0, *sorted((72.0 + side * 23.0, 72.0 + side * 28.0)), BARK_D, alpha=0.0)
    _limb(b, [(-151.0, 51.0, 102.0), (-146.6, 47.6, 88.0), (-145.4, 46.0, 72.0), (-146.6, 47.6, 56.0),
              (-151.0, 51.0, 42.0)], 5.6, 5.6, (BARK_L, BARK), decal="owls_bark")
    for k in range(7):
        z = 72.0 + (k - 3) * 5.4 + rng.uniform(-1.0, 1.0)
        b.box([-146.6, 43.2 - rng.uniform(0.0, 2.0), z + 1.4], [0.5, rng.uniform(4.0, 8.0), 1.0], rng.choice(GREEN),
              collide=False, r=[0.0, 0.3, 0.0])
    # the House's name, on a board hung from it by chains
    _span(b, -146.9, -146.1, 34.6, 43.0, 58.0, 86.0, "#3a2418")
    _span(b, -147.0, -146.9, 35.0, 42.6, 58.4, 85.6, "#6a4022", collide=False, decal="")
    letters(b, -147.0, 40.6, 72.0, "PARLIAMENT", 3.0, "#6a4022", GOLD, facing="x-")
    letters(b, -147.0, 36.9, 72.0, "OF OWLS", 3.0, "#6a4022", GOLD, facing="x-")
    for z in (61.0, 83.0):
        b.box([-146.5, 44.6, z], [0.3, 3.4, 0.3], IRON, collide=False)
    # two ushers on the ends of the bar, the clerk's stump, the ticket post
    for z in (58.6, 85.4):
        _owl(b, -147.4, 31.0, z, -math.pi / 2.0, 0.62, "barn", breast=4, hat="cap", watch=1)
    b.cyl([-157.0, 24.0, 46.6], [6.4, 2.4, 6.4], BARK_L)
    _over(b.cyl([-157.0, 25.3, 46.6], [6.0, 0.24, 6.0], "#e8c896", collide=False, decal="owls_rings"))
    b.rig("owls_clerk", -157.0, 22.8, 42.4, yaw=0.0, desk=1)
    _sign(b, -157.0, 27.7, 49.0, 7.4, 1.7, "PETITIONS AND EXCUSES", facing="z+", post=3.4)
    b.box([-150.6, 24.6, 47.4], [1.8, 3.6, 1.8], SCARLET)
    b.box([-150.6, 26.55, 47.4], [2.2, 0.3, 2.2], GOLD, material="metal")
    _picture(b, -150.6, 25.0, 48.36, 1.4, 1.5, "owls_ticket", facing="z+", frame=GOLD_D)
    _sign(b, -165.4, 27.4, 49.0, 6.2, 2.2, "NOW SERVING 0000002", facing="z+", back="#101a2c", fore="#7affe0", post=3.2)
    _sign(b, -151.6, 27.6, 95.4, 7.8, 2.6, "SILENCE PLEASE. OWLS THINKING.", facing="z-", post=3.6)
    # lantern mushrooms, great and small, ferns and fallen leaves
    for x, yy, z, h, r in ((-164.5, 21.3, 92.4, 5.0, 2.4), (-161.6, 21.3, 91.0, 2.6, 1.3), (-171.0, 24.4, 98.6, 9.0, 3.8),
                           (-165.0, 21.3, 51.8, 4.2, 2.0), (-168.6, 21.3, 50.8, 2.4, 1.2), (-172.6, 23.6, 47.4, 10.0, 4.2),
                           (-153.4, 24.4, 104.0, 6.4, 2.8), (-155.6, 24.4, 40.0, 5.6, 2.4), (-175.6, 21.4, 63.0, 6.0, 2.4)):
        _mushroom(b, x, yy, z, h, r, cap=rng.choice((CAP, "#ff6a4a", "#ff9a3a")), pool=r < 3.6)
    for k in range(22):
        side = 1.0 if k % 2 else -1.0
        a = rng.uniform(18.0, 34.0)
        top = 21.3 if a < 23.0 else (22.8 if a < 29.0 else 24.4)
        _tuft(b, rng, rng.uniform(-168.0, -154.0), top, 72.0 + side * a, rng.uniform(1.4, 2.6),
              rng.choice((MOSS_L, "#3f8f7c", "#e8a03a")))
    for a, e, top in ((-33.0, -30.0, 24.4), (-28.0, -24.0, 22.8), (-22.6, -18.0, 21.3), (18.0, 22.6, 21.3),
                      (24.0, 28.0, 22.8), (30.0, 33.0, 24.4)):
        _litter(b, rng, -169.0, -153.6, 72.0 + a, 72.0 + e, top, 9)
    b.rig("owls_mice", -146.0, 49.0, 72.0, n=9, gap=2.6, speed=2.2,
          path=[b.at(-151.0, 54.0, 101.0), b.at(-146.6, 50.6, 88.0), b.at(-145.4, 49.0, 72.0), b.at(-146.6, 50.6, 56.0),
                b.at(-151.0, 54.0, 43.0)])
    b.rig("owls_moths", -171.0, 34.4, 98.6, n=5, r=4.6)
    b.rig("owls_moths", -172.6, 34.6, 47.4, n=5, r=4.8, seed=3)
    b.rig("owls_motes", -158.0, 27.0, 72.0, w=40.0, h=16.0, n=26)


# ================================================================= the Cells
def _cells(c: Course, rng: random.Random) -> None:
    """Under the hill: a passage of flagstones with roots for its ribs and
    glow-worms for its lights, a barred cell let into the earth on either
    hand -- a mouse who squeaked, a snail caught speeding, a pigeon who said
    it was an owl, and one cell that is empty but for a poster and the tunnel
    behind it -- and the squirrels' acorns rolling down the middle."""
    b = c.b
    y, roof = 10.0, 22.5
    flags = ("#8f8278", "#a3958a", "#7d7168")
    _steps(b, "x", -146.0, -131.0, 64.0, 80.0, 20.0, y, 0.0, ("#a3958a", "#8f8278"))
    for i in range(8):
        for j in range(4):
            _span(b, -131.0 + i * 3.625, -131.0 + (i + 1) * 3.625, 4.0, y, 64.0 + j * 4.0, 68.0 + j * 4.0,
                  flags[(i * 2 + j * 3 + i * j) % 3], studs=True)
    _steps(b, "x", -102.0, -90.0, 64.0, 80.0, y, 18.0, 0.0, ("#a3958a", "#8f8278"))
    cells = ((-127.0, -120.0), (-114.0, -107.0))
    for side in (-1.0, 1.0):
        def zz(a: float, e: float) -> Tuple[float, float]:
            return tuple(sorted((72.0 + side * a, 72.0 + side * e)))
        # earth between the cells and over them, and the hill behind
        for a, e in ((-131.0, -127.0), (-120.0, -114.0), (-107.0, -102.0)):
            _span(b, a, e, 0.0, roof, *zz(8.0, 15.0), CLAY)
        for a, e in cells:
            _span(b, a, e, 18.6, roof, *zz(8.0, 15.0), CLAY)
            _span(b, a, e, 0.0, y, *zz(8.0, 15.0), "#6e6258", studs=True)
        _span(b, -131.0, -102.0, 0.0, roof, *zz(15.0, 26.0), SOIL)
        for x in (-127.0, -120.0, -114.0, -107.0):
            _span(b, x - 0.8, x + 0.8, y, roof, *zz(6.9, 8.0), ROOT, decal="owls_bark")
            _span(b, x - 1.3, x + 1.3, y, y + 1.2, *zz(6.6, 8.0), ROOT_D)
        for a, e in cells:
            # bars, a hand's breadth apart, and the lock
            for k in range(6):
                bx = a + 0.8 + (k + 0.5) * (e - a - 1.6) / 6.0
                b.cyl([bx, y + 4.3, 72.0 + side * 8.5], [0.36, 8.6, 0.36], IRON, material="metal")
            _span(b, a + 0.8, e - 0.8, y + 4.2, y + 4.6, *zz(8.3, 8.7), IRON, material="metal")
            b.box([(a + e) / 2.0, y + 4.4, 72.0 + side * 8.2], [1.0, 1.3, 0.3], GOLD_D, collide=False, material="metal")
            _span(b, a + 0.3, e - 0.3, y, y + 0.5, *zz(12.4, 14.7), "#d8b45a", studs=True)
        # the hill over the stairs, either end
        _patch(b, rng, -146.0, -131.0, *zz(8.0, 17.0), 21.6, 0.0, GREEN)
        _patch(b, rng, -144.0, -131.0, *zz(17.0, 25.0), 23.6, 0.0, RUST)
        _patch(b, rng, -102.0, -91.0, *zz(8.0, 16.0), 20.4, 0.0, RUST)
        if side < 0:
            _patch(b, rng, -102.0, -93.0, *zz(16.0, 24.0), 22.6, 0.0, GREEN)
    # what each is in for
    for (a, e), side, text in ((cells[0], 1.0, "SQUEAKING OUT OF TURN"), (cells[1], 1.0, "SPEEDING"),
                               (cells[0], -1.0, "PRETENDING TO BE AN OWL"), (cells[1], -1.0, "GONE. BACK SOON. NOT.")):
        _sign(b, (a + e) / 2.0, 20.4, 72.0 + side * 7.7, 6.0, 2.0, text, facing="z-" if side > 0 else "z+")
    b.rig("owls_prisoner", -123.5, y + 0.5, 84.8, yaw=math.pi, who="mouse")
    b.rig("owls_prisoner", -110.5, y + 0.5, 84.6, yaw=math.pi, who="snail")
    b.rig("owls_prisoner", -123.5, y + 0.5, 59.4, yaw=0.0, who="pigeon")
    # the empty cell: a poster on the back wall come away, a hole behind it
    _span(b, -112.6, -109.4, y + 0.5, y + 4.6, 57.0, 57.12, "#14100e", collide=False)
    b.box([-109.0, y + 4.2, 57.5], [2.6, 3.6, 0.1], CREAM, collide=False, r=[0.0, 0.35, 0.5], decal="owls_poster")
    for k in range(4):
        b.box([-113.2 + k * 1.3, y + 0.75, 58.6 + (k % 2) * 0.8], [1.0, 0.5, 0.9], SOIL_D)
    b.box([-107.9, y + 1.1, 60.6], [0.3, 1.2, 0.3], SILVER, collide=False, r=[0.4, 0.0, 0.3], material="metal")
    # the roof of the passage and the hill on it
    _span(b, -131.0, -102.0, roof, 24.9, 46.0, 98.0, SOIL)
    for a, e, cols in ((-131.0, -121.0, GREEN), (-121.0, -112.0, RUST), (-112.0, -102.0, GREEN)):
        _span(b, a, e, 24.9, 25.8, 46.0, 98.0, cols[1], studs=True)
    for a, e, z0, z1, top, cols in ((-129.0, -108.0, 50.0, 62.0, 27.6, RUST), (-126.0, -104.0, 80.0, 94.0, 28.0, GREEN),
                                    (-122.0, -112.0, 84.0, 92.0, 30.4, RUST)):
        _patch(b, rng, a, e, z0, z1, top, 25.8, cols)
    for x in (-129.6, -116.9, -104.4):
        _span(b, x - 0.9, x + 0.9, roof - 1.5, roof, 64.0, 80.0, ROOT, decal="")
        for k in range(5):
            z = 65.4 + k * 3.3 + rng.uniform(-0.6, 0.6)
            h = rng.uniform(1.0, 2.2)
            b.box([x + rng.uniform(-0.3, 0.3), roof - 1.5 - h / 2.0 + 0.05, z], [0.3, h, 0.3], ROOT_D, collide=False)
    b.rig("owls_glowworms", -116.5, roof, 72.0, w=27.0, d=15.0, n=90)
    for x, z, h, r in ((-129.4, 65.4, 3.0, 1.2), (-117.0, 65.2, 2.6, 1.1), (-117.0, 78.9, 3.4, 1.3), (-104.6, 78.8, 2.8, 1.1)):
        _mushroom(b, x, y, z, h, r)
    # the hill's top: a wood of its own, a mole's periscope, a chimney
    for x, z, top, h, r in ((-127.0, 88.0, 28.0, 7.0, 3.0), (-106.0, 90.0, 28.0, 5.0, 2.2), (-124.0, 54.0, 27.6, 8.0, 3.4),
                            (-111.0, 58.0, 27.6, 4.4, 2.0), (-137.0, 90.0, 23.6, 6.0, 2.6), (-138.0, 54.0, 23.6, 6.0, 2.4),
                            (-97.0, 52.0, 22.6, 6.4, 2.8), (-97.6, 84.0, 20.4, 5.0, 2.2)):
        _mushroom(b, x, top, z, h, r, cap=rng.choice((CAP, "#ff6a4a", "#ff9a3a")), pool=r < 2.4)
    for k in range(20):
        _tuft(b, rng, rng.uniform(-130.0, -103.0), 25.8, rng.choice((rng.uniform(63.0, 79.0), rng.uniform(46.6, 49.4))),
              rng.uniform(1.6, 3.0), rng.choice((MOSS_L, "#3f8f7c", "#e8a03a")))
    _litter(b, rng, -130.0, -103.0, 63.0, 79.4, 25.8, 26)
    _litter(b, rng, -144.0, -132.0, 81.0, 88.0, 21.6, 10)
    _litter(b, rng, -144.0, -132.0, 56.0, 63.0, 21.6, 10)
    b.rig("owls_periscope", -116.0, 25.8, 70.0)
    b.cyl([-109.0, 27.4, 75.0], [2.2, 3.2, 2.2], CLAY)
    b.rig("rr_smoke", -109.0, 29.2, 75.0, s=0.5)
    # the squirrels' chutes, and the acorns that come down them
    acorns = []
    for k, z in enumerate((67.4, 72.0, 76.6)):
        b.box([-103.4, 21.0, z], [2.6, 2.6, 3.4], HONEY_D, collide=False)
        b.box([-104.75, 20.7, z], [0.12, 1.9, 2.6], "#1c1410", collide=False)
        acorns.append(c.roller(-104.0, y, z, -129.4, y, z, r=1.4, period=4.8, travel=2.6, phase=k * 1.6, look="acorn"))
    b.rig("owls_acorns", -117.0, y, 72.0, ids=acorns)
    c.node(-149.0, 20.0, 72.0)
    c.node(-129.6, y, 72.0, WALK, haz=acorns[1])
    c.node(-116.5, y, 72.0, WALK, haz=acorns[1])
    c.node(-103.4, y, 72.0)
    c.power(-117.0, y, 76.4)


# ========================================================= the First Bench
def _leaf_roof(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, back: float) -> None:
    """Somewhere to hide: a great leaf that has grown up behind the path and
    over it, its veins on it, and its shape glowing on the ground under it --
    nobody up there can see what is under a leaf."""
    cx, w = (x0 + x1) / 2.0, x1 - x0
    for x in (x0 + 0.7, x1 - 0.7):
        _span(b, x - 0.45, x + 0.45, y, y + 9.6, back - 0.9, back, "#2f7a4e")
    _span(b, x0 + 0.2, x1 - 0.2, y + 0.6, y + 9.4, back - 0.5, back - 0.1, "#3f9a5e")
    _over(b.box([cx, y + 10.0, (z0 + back) / 2.0 + 0.6], [w + 1.6, 0.5, back - z0 + 1.4], "#4db86c", r=[-0.12, 0.0, 0.0],
                collide=False, decal="owls_leaf"))
    _over(b.box([cx, y + 8.6, z0 - 0.5], [w * 0.62, 0.4, 3.4], "#3f9a5e", r=[-0.75, 0.0, 0.0], collide=False,
                decal="owls_leaf"))
    _over(_span(b, x0, x1, y, y + 0.08, z0, back - 1.0, "#1d5a52", collide=False, decal="owls_leafmark"))


def _bench(c: Course, rng: random.Random) -> int:
    """The First Bench: a birch as wide as a road, fallen across the mist and
    broken in the middle, and on the great log behind it three owls the height
    of houses in wigs and mantles.  Their eyes open together."""
    b = c.b
    y = 18.0
    birch = (BIRCH, BIRCH_L, "#cbd8d2")
    for x0, x1 in ((-90.0, -64.6), (-59.4, -36.0)):
        n = int(round((x1 - x0) / 5.0))
        for k in range(n):
            a, e = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            _span(b, a, e, 16.4, y, 65.0, 79.0, birch[k % 3], studs=True)
            for j in range(3):
                z = 65.8 + rng.uniform(0.0, 12.0)
                _span(b, a + 0.6 + j * 1.3, a + 1.0 + j * 1.3, y, y + 0.03, z, z + rng.uniform(1.0, 2.6), BIRCH_D,
                      collide=False)
        _span(b, x0 + 0.02, x1 - 0.02, 12.4, 16.4, 63.4, 80.6, BIRCH)
        _span(b, x0 + 0.05, x1 - 0.05, 8.6, 12.4, 64.8, 79.2, "#a4b6b2")
        _span(b, x0 + 0.08, x1 - 0.08, 6.0, 8.6, 67.6, 76.4, BIRCH_D)
        for k in range(int((x1 - x0) / 2.6)):
            # the marks on a birch's bark, and where it has peeled
            x = x0 + 1.2 + k * 2.6 + rng.uniform(-0.6, 0.6)
            for z, face in ((63.4, -1.0), (80.6, 1.0)):
                w, h = rng.uniform(1.4, 4.0), rng.uniform(0.3, 0.8)
                b.box([x, rng.uniform(13.0, 15.8), z + face * 0.04], [min(w, 2.0), h, 0.1], "#3a4448", collide=False)
        for x, turn in ((x0 - 0.02, -math.pi / 2.0), (x1 + 0.02, math.pi / 2.0)):
            if x0 < -80.0 and turn < 0.0:
                continue
            b.box([x, 13.0, 72.0], [12.6, 8.4, 0.16], "#e8d2a4", r=[0.0, turn, 0.0], collide=False, decal="owls_rings")
    for x in (-81.0, -46.0):
        _bark(b, rng, x, 72.0, 5.0, -60.0, 6.0, n=8, tall=26.0)
    _span(b, -91.0, -36.0, 18.0, 18.9, 64.0, 64.8, BIRCH_D)
    # the great log they sit on, its front carved with the bench's name
    _span(b, -101.0, -26.0, 9.0, 15.0, 90.6, 109.0, "#6a5446", studs=True)
    _span(b, -100.6, -26.4, 4.6, 9.0, 89.4, 110.0, BARK)
    _span(b, -100.0, -27.0, -0.4, 4.6, 91.0, 108.0, BARK_D)
    _span(b, -90.0, -36.0, 6.0, 13.4, 89.0, 89.4, "#4a3a34", collide=False)
    _span(b, -90.6, -35.4, 13.4, 14.0, 88.9, 89.4, GOLD_D, collide=False, material="metal")
    letters(b, -63.0, 9.8, 89.0, "THE FIRST BENCH", 3.6, "#4a3a34", GOLD, facing="z-")
    for x in (-94.0, -63.0, -32.0):
        _bark(b, rng, x, 99.0, 7.0, -60.0, 0.4, n=9, tall=30.0)
    for k in range(16):
        x = -98.0 + k * 4.4 + rng.uniform(-1.0, 1.0)
        b.box([x, 15.2, 92.0 + rng.uniform(0.0, 14.0)], [rng.uniform(2.0, 4.4), 0.5, rng.uniform(1.6, 3.4)], rng.choice(GREEN),
              collide=False)
        if k % 2 and -90.0 < x < -36.0:
            b.box([x, 5.4 - rng.uniform(0.0, 1.4), 89.2], [0.6, rng.uniform(3.0, 8.0), 0.3], rng.choice(GREEN), collide=False)
    gaze = c.machine("owls_gaze", rect=[b.at(-87.0, 0.0, 0.0)[0], b.at(-37.4, 0.0, 0.0)[0], b.at(0.0, 0.0, 64.0)[2],
                                        b.at(0.0, 0.0, 80.0)[2]],
                     y0=14.0, y1=40.0, period=5.6, shut=0.5179, wake=0.1607, ph=0.0, grace_for=0.45,
                     back=b.at(-89.4, y, 72.0), look="owls_eyes",
                     gap=[b.at(-64.6, 0.0, 0.0)[0], b.at(-59.4, 0.0, 0.0)[0]],
                     eyes=[b.at(x, 45.0, 91.0) + [math.pi] for x in (-86.0, -62.0, -38.0)],
                     covers=[_placed(b, -78.0, -70.0, 70.6, 80.0), _placed(b, -53.0, -45.0, 70.6, 80.0)],
                     leaves=[_placed(b, -86.0, -80.6, 64.0, 80.0), _placed(b, -44.0, -38.6, 64.0, 80.0)])
    for x, kind, mantle, s, name, hat in ((-86.0, "tawny", NAVY_L, 3.3, "LORD TUFT", "wig"),
                                          (-62.0, "snowy", SCARLET, 3.6, "LADY SNOWE", "wig"),
                                          (-38.0, "horned", "#3f8a4e", 3.3, "MR JUSTICE HOOK", "wig")):
        _owl(b, x, 15.0, 99.0, math.pi, s, kind, mantle=mantle, breast=4, hat=hat, g=_eyes(c, gaze))
        _sign(b, x, 16.7, 90.2, 11.0, 2.2, name, facing="z-", back="#1c1420", fore=GOLD, frame=GOLD_D, solid=False)
    for x, z in ((-74.0, 95.0), (-50.0, 95.0)):
        # an inkwell between them, and a quill as long as a ladder
        b.box([x, 16.6, z], [4.0, 3.2, 4.0], "#1c2438")
        b.box([x, 18.5, z], [2.6, 0.6, 2.6], GOLD, material="metal")
        _limb(b, [(x, 18.0, z), (x + 1.0, 26.0, z + 0.6), (x + 3.6, 35.0, z + 2.0)], 0.8, 0.4, (CREAM,))
        for k in range(5):
            _over(b.box([x + 1.2 + k * 0.55, 25.0 + k * 2.4, z + 0.8 + k * 0.32], [3.6 - k * 0.3, 2.9, 0.24],
                        SILVER_L if k % 2 else "#d6e6f0", r=[0.12, 0.0, -0.24], collide=False, decal="owls_vane"))
    for x0, x1 in ((-78.0, -70.0), (-53.0, -45.0)):
        _leaf_roof(b, x0, x1, 71.0, 79.0, y, 79.8)
    # how it is done, for whoever cannot read: run, and freeze
    _picture(b, -88.2, 23.6, 62.6, 5.6, 5.0, "owls_run", post=5.2)
    _picture(b, -88.2, 23.6, 81.6, 5.6, 5.0, "owls_freeze", post=5.2)
    _sign(b, -88.2, 27.6, 62.6, 6.4, 1.9, "EYES SHUT: RUN", back="#20603e")
    _sign(b, -88.2, 27.6, 81.6, 6.4, 1.9, "EYES OPEN: FREEZE", back="#8e1526")
    for x, h, r in ((-85.0, 3.0, 1.3), (-66.4, 2.4, 1.1), (-57.4, 3.2, 1.3), (-41.0, 2.8, 1.2)):
        _mushroom(b, x, y, 66.6, h, r, pool=False)
    b.rig("owls_leaffall", -62.0, 34.0, 72.0, w=60.0, h=34.0, d=34.0, n=34)
    c.node(-89.0, y, 72.0, WALK, m=gaze)
    c.node(-74.0, y, 74.6, WALK, m=gaze)
    c.node(-66.4, y, 73.0, JUMP, m=gaze)
    c.node(-57.0, y, 73.0, WALK, m=gaze)
    c.node(-49.0, y, 74.6, WALK, m=gaze)
    return gaze


def _placed(b: ArenaArea, x0: float, x1: float, z0: float, z1: float) -> List[float]:
    """A rect of the course's as the map has it."""
    lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
    return [round(lo[0], 2), round(hi[0], 2), round(lo[2], 2), round(hi[2], 2)]


def _eyes(c: Course, gaze: int) -> List[float]:
    """What an owl's head has to know to open its eyes with its gaze."""
    m = c.extra["machines"][gaze]
    return [m["period"], m.get("shut", 0.0), m.get("wake", 0.0), m.get("ph", 0.0), gaze]


def _doorstep(c: Course, rng: random.Random) -> None:
    """The first checkpoint, on the roots at the Hollow Tree's door."""
    b = c.b
    for k in range(4):
        _span(b, -36.0 + k * 2.75, -33.25 + k * 2.75, 16.2, 18.0, 62.0, 82.0, (HONEY, HONEY_L, "#d69a56", HONEY_D)[k], studs=True)
    _span(b, -35.4, -25.0, 11.0, 16.2, 63.0, 81.0, BARK_D)
    _roots(b, rng, -27.0, 72.0, 9.0, 11.0, 5, 12.0, 4.0, 30.0, ways=(math.pi, math.tau))
    c.checkpoint(-30.6, 18.0, 72.0, "the First Bench", yaw=-math.pi / 2.0, r=5.0)
    for z in (63.6, 80.4):
        _mushroom(b, -34.4, 18.0, z, 3.6, 1.5, pool=False)
    c.power(-30.6, 18.0, 65.0)


# ========================================================= the Hollow Tree
def _shelf(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str, rim: str = CREAM) -> None:
    """A shelf fungus to stand on: a tread of its own colour with a pale lip,
    thinning to the wall it grows from."""
    _span(b, x0, x1, y - 1.1, y, z0, z1, colour, studs=True)
    _span(b, x0 - 0.16, x1 + 0.16, y - 0.62, y - 0.2, z0 - 0.16, z1 + 0.16, rim, collide=False)
    for k in range(1, 3):
        i = k * 0.9
        _span(b, x0 + i, x1 - i, y - 1.1 - k * 0.8, y - 0.3 - k * 0.8, z0 + i, z1 - i, HONEY_D if k % 2 else ROOT_D, collide=False)


def _faced(b: ArenaArea, rng: random.Random, face: str, at: float, lo: float, hi: float, y0: float, y1: float,
           colours: Sequence[str], holes: Sequence[Tuple[float, float, float, float]] = (), wide: float = 5.0,
           deep: float = 1.4, tall: float = 26.0) -> None:
    """Bark on the flat of a hollow trunk: slabs of all widths standing off
    the wall ``face`` ("x-": the one that looks that way, at x = ``at``), none
    of them over the ``holes`` (from, to, bottom, top)."""
    out = 1.0 if face[1] == "+" else -1.0
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
    u = lo
    while u < hi - 0.8:
        w = min(hi - u, wide * rng.uniform(0.6, 1.4))
        y = y0
        while y < y1 - 1.0:
            top = min(y1, y + tall * rng.uniform(0.5, 1.3))
            if y1 - top < 4.0:
                top = y1 + rng.uniform(-1.5, 0.0)
            t = deep * rng.uniform(0.35, 1.0)
            for h0, h1, hb, ht in holes:
                if u < h1 + 0.4 and u + w > h0 - 0.4 and y < ht + 0.4 and top > hb - 0.4:
                    if y < hb - 1.0:
                        top = hb - 0.4
                    else:
                        t = 0.0
                        top = max(top, min(y1, ht + 0.5))
            if t > 0.0:
                mid = [u + w / 2.0, (y + top) / 2.0, at + out * t / 2.0]
                if face[0] == "x":
                    mid = [at + out * t / 2.0, (y + top) / 2.0, u + w / 2.0]
                b.box(mid, [w - 0.08, top - y - 0.06, t], rng.choice(colours), r=[0.0, turn, 0.0], decal="owls_bark")
            y = top
        u += w


TX, TZ = -3.0, 72.0                       # the middle of the Hollow Tree


def _tree(c: Course, rng: random.Random) -> None:
    """The Hollow Tree: a trunk forty units across with nothing in it but a
    lantern as tall as a house, hung from the top on a chain -- and the
    clockwork moths that cannot leave it alone.  Shelf fungus goes up the wall
    to where they pass; they carry you round and up; more of it goes on to a
    knothole at the top.  Squirrels let the rest of the wall by the week, and
    in a nest halfway up somebody is trying to sleep."""
    b = c.b
    y0, top = 18.0, 78.0
    door = (66.4, 77.6, y0, 29.0)
    out = (5.0, 13.0, 54.0, 64.0)
    for at, t, colour in ((-23.5, 3.0, BARK_D), (-21.0, 2.0, HONEY)):
        holed_wall_(b, "z", at, t, 50.0 if t > 2.0 else 55.0, 94.0 if t > 2.0 else 89.0, y0, top, colour, [door])
    for at, t, colour in ((17.5, 3.0, BARK_D), (15.0, 2.0, HONEY)):
        holed_wall_(b, "z", at, t, 50.0 if t > 2.0 else 55.0, 94.0 if t > 2.0 else 89.0, y0, top, colour, [])
    holed_wall_(b, "x", 51.5, 3.0, -22.0, 16.0, y0, top, BARK_D, [out])
    holed_wall_(b, "x", 54.0, 2.0, -20.0, 14.0, y0, top, HONEY_D, [out])
    holed_wall_(b, "x", 92.5, 3.0, -22.0, 16.0, y0, top, BARK_D, [])
    holed_wall_(b, "x", 90.0, 2.0, -20.0, 14.0, y0, top, HONEY_D, [])
    # its foot, going down into the mist, its floor, its corners grown in
    _bark(b, rng, TX, TZ, 25.0, -60.0, 15.9, n=18, tall=34.0)
    _span(b, -25.0, 19.0, 9.0, 16.4, 50.0, 94.0, BARK_D)
    _over(_span(b, -25.0, 14.0, 16.4, y0, 55.0, 89.0, "#e0a862", studs=True, decal="owls_rings"))
    for sx, sz, h in ((-1.0, -1.0, top), (-1.0, 1.0, top), (1.0, 1.0, top), (1.0, -1.0, 52.6)):
        # a corner grown round: a post, and a thinner step either side of it
        px, pz = TX + sx * 17.0, TZ + sz * 17.0
        cut = [y0 + (h - y0) * k / 4.0 for k in range(5)]
        for k, (ya, yb) in enumerate(zip(cut, cut[1:])):
            last = 1.0 if k == 3 else 0.0
            _over(_span(b, *sorted((px, px - sx * 4.6)), ya, yb, *sorted((pz, pz - sz * 4.6)), HONEY_D, decal="owls_grain"))
            _over(_span(b, *sorted((px - sx * 4.6, px - sx * 7.2)), ya, yb - 0.4 * last, *sorted((pz, pz - sz * 2.2)), HONEY,
                        decal="owls_grain"))
            _over(_span(b, *sorted((px, px - sx * 2.2)), ya, yb - 0.8 * last, *sorted((pz - sz * 4.6, pz - sz * 7.2)), HONEY,
                        decal="owls_grain"))
    # bark over the outside, roots at its corners, the broken crown
    dark = (BARK, BARK_D, BARK_L)
    _faced(b, rng, "x-", -25.0, 50.0, 94.0, 9.0, top, dark, [(door[0] - 1.6, door[1] + 1.6, 9.0, 31.6)])
    _faced(b, rng, "x+", 19.0, 50.0, 94.0, 9.0, top, dark)
    _faced(b, rng, "z-", 50.0, -25.0, 19.0, 9.0, top, dark, [(out[0] - 4.0, out[1] + 4.0, 50.0, 66.4)])
    _faced(b, rng, "z+", 94.0, -25.0, 19.0, 9.0, top, dark)
    for sx, sz, a in ((-1.0, -1.0, -2.36), (1.0, -1.0, 2.36), (-1.0, 1.0, -0.78), (1.0, 1.0, 0.78)):
        px, pz = TX + sx * 22.0, TZ + sz * 22.0
        s, k = math.sin(a), math.cos(a)
        _limb(b, [(px - s * 3.0, 74.0, pz - k * 3.0), (px, 44.0, pz), (px + s * 2.0, 22.0, pz + k * 2.0),
                  (px + s * 8.0, 6.0, pz + k * 8.0), (px + s * 15.0, -14.0, pz + k * 15.0)], 9.0, 6.0, (BARK, BARK_L),
              decal="owls_bark")
    for k in range(30):
        a = k / 30.0 * math.tau
        r = 21.0 / max(abs(math.sin(a)), abs(math.cos(a)))
        h = rng.uniform(4.0, 15.0)
        b.box([TX + math.sin(a) * r, top + h / 2.0 - 0.6, TZ + math.cos(a) * r], [4.6, h, 2.6], rng.choice(dark),
              r=[0.0, a, 0.0], collide=False, decal="owls_bark")
    for pts, w in (([(12.0, 66.0, 90.0), (26.0, 76.0, 104.0), (40.0, 90.0, 112.0)], 7.0),
                   ([(-20.0, 70.0, 92.0), (-34.0, 82.0, 104.0), (-46.0, 98.0, 110.0)], 6.4),
                   ([(16.0, 72.0, 62.0), (30.0, 84.0, 58.0), (42.0, 100.0, 58.0)], 6.0)):
        _limb(b, pts, w, 3.0, (BARK, BARK_L), decal="owls_bark")
        _leaves(b, rng, pts[-1][0], pts[-1][1] + 4.0, pts[-1][2], 21.0, 11)
    # the doorway: a carved frame, the tree's number, a lantern either side
    for z in (door[0] - 0.9, door[1] + 0.9):
        _span(b, -26.6, -25.0, y0, 30.6, z - 0.9, z + 0.9, HONEY_D)
        b.box([-26.8, 25.0, z], [0.3, 2.4, 1.2], IRON, collide=False)
        b.box([-27.4, 25.0, z], [1.0, 1.9, 1.0], LAMP, collide=False, material="neon")
        b.box([-27.4, 26.2, z], [1.4, 0.4, 1.4], IRON, collide=False)
    _span(b, -26.8, -25.0, 30.6, 33.0, door[0] - 2.4, door[1] + 2.4, HONEY)
    letters(b, -26.8, 31.8, 72.0, "MIND THE MOTHS", 1.5, HONEY, "#3a1c0c", facing="x-")
    # the inside: bands where the rings have worn, windows let to squirrels
    for y in (29.0, 51.0, 70.4):
        _span(b, -20.0, -19.7, y, y + 0.7, 59.6, 84.4, HONEY_L)
        _span(b, 13.7, 14.0, y, y + 0.7, 59.6, 84.4, HONEY_L)
        _span(b, -15.4, 9.4, y, y + 0.7, 88.7, 89.0, HONEY_L)
        _span(b, -15.4, 9.4, y, y + 0.7, 55.0, 55.3, HONEY_L)
    lets = (("x-", 81.0, 36.0, "#c83a4a"), ("x-", 63.6, 56.0, "#3a7ac8"), ("x-", 79.0, 58.0, "#3f9a5e"), ("x-", 72.0, 64.0, "#e8a83c"),
            ("x+", 82.0, 42.0, "#3f9a5e"), ("x+", 68.0, 47.0, "#c83a4a"), ("x+", 76.0, 56.0, "#3a7ac8"), ("x+", 64.0, 60.0, "#8a62cc"),
            ("z+", 3.0, 44.0, "#e8a83c"), ("z+", 5.0, 58.0, "#c83a4a"), ("z+", -9.0, 60.0, "#3f9a5e"),
            ("z-", -10.0, 36.0, "#8a62cc"), ("z-", 1.0, 40.0, "#3a7ac8"), ("z-", -10.0, 66.0, "#e8a83c"))
    for side, u, y, colour in lets:
        # a front door, a lit window, a step with a pot on it
        at = {"x-": -20.0, "x+": 14.0, "z+": 89.0, "z-": 55.0}[side]
        turn = {"x-": math.pi / 2.0, "x+": -math.pi / 2.0, "z+": math.pi, "z-": 0.0}[side]
        f = Spot(b, u if side[0] == "z" else at, y, at if side[0] == "z" else u, turn)
        f.box([-1.5, 1.7, 0.12], [2.2, 3.4, 0.24], colour)
        f.box([-0.8, 1.7, 0.3], [0.24, 0.24, 0.16], GOLD, material="metal")
        f.box([1.4, 2.0, 0.1], [2.1, 2.1, 0.2], CREAM)
        f.box([1.4, 2.0, 0.24], [1.7, 1.7, 0.12], LAMP, material="neon")
        f.box([1.4, 2.0, 0.32], [0.16, 1.7, 0.08], CREAM)
        f.box([0.0, -0.14, 0.7], [5.4, 0.28, 1.4], HONEY_L)
        f.box([1.9, 0.3, 1.0], [0.6, 0.6, 0.6], "#c8603a")
        f.box([1.9, 0.85, 1.0], [0.9, 0.6, 0.9], MOSS_L)
    # the lantern, on its chain from a beam across the top
    _span(b, -20.0, 14.0, 72.0, 74.6, 70.6, 73.4, HONEY_D)
    for k in range(8):
        b.box([TX, 71.0 - k * 2.6, TZ], [0.5, 2.9, 1.2] if k % 2 else [1.2, 2.9, 0.5], GOLD_D, material="metal")
    _span(b, TX - 3.0, TX + 3.0, 50.0, 51.4, TZ - 3.0, TZ + 3.0, GOLD, material="metal")
    _span(b, TX - 2.0, TX + 2.0, 51.4, 52.6, TZ - 2.0, TZ + 2.0, GOLD_D, material="metal")
    _span(b, TX - 3.0, TX + 3.0, 26.0, 27.2, TZ - 3.0, TZ + 3.0, GOLD, material="metal")
    _span(b, TX - 1.6, TX + 1.6, 24.4, 26.0, TZ - 1.6, TZ + 1.6, GOLD_D, collide=False, material="metal")
    _span(b, TX - 2.2, TX + 2.2, 27.2, 50.0, TZ - 2.2, TZ + 2.2, "#ffd888", material="neon")
    for dx in (-2.5, 2.5):
        for dz in (-2.5, 2.5):
            _span(b, TX + dx - 0.3, TX + dx + 0.3, 27.2, 50.0, TZ + dz - 0.3, TZ + dz + 0.3, GOLD, material="metal")
    for y in (34.8, 42.4):
        _span(b, TX - 2.75, TX + 2.75, y, y + 0.5, TZ - 2.75, TZ + 2.75, GOLD, collide=False, material="metal")
    b.rig("owls_lantern", TX, 38.6, TZ, h=24.0)
    b.rig("owls_moths", TX, 40.0, TZ, n=14, r=8.5, h=20.0, big=1)
    b.rig("owls_shaft", TX, y0, TZ, h=70.0, r=9.0, lean=[0.18, -0.12])
    # the way up: two shelves, the ledge the moths come by, the moths,
    # their upper ledge, and on
    b.cyl([-3.0, y0 + 0.05, 72.0], [15.0, 0.1, 15.0], "#ffd888", collide=False, material="neon", alpha=0.2)
    _shelf(b, -12.4, -5.0, 82.0, 89.0, 22.6, "#f07a3a")
    _shelf(b, -0.6, 6.8, 82.0, 89.0, 27.0, "#f0963a")
    _shelf(b, 7.2, 14.0, 63.0, 80.6, 31.5, "#e8b440")
    c.node(-31.0, y0, 72.0)
    c.node(-15.0, y0, 72.0)
    c.node(-8.8, y0, 78.4, JUMP)
    c.node(-8.8, 22.6, 85.4, JUMP)
    c.node(3.2, 27.0, 85.4, JUMP)
    c.node(10.8, 31.5, 77.0)
    ring = []
    for k in range(8):
        a = k / 8.0 * math.tau
        ring.append((TX + 7.0 * math.cos(a), 38.25 - 6.75 * math.cos(a), TZ + 7.0 * math.sin(a)))
    c.mover(ring, size=(6.0, 6.0), speed=9.0, dwell=1.3, loop=True, stops=(0, 4), n=3, look="owls_moth",
            c=["#e8c25a", "#8a5ac8", "#ffb45a", "#5a3a78"], start=(9.2, 31.5, 72.0), clock="hammer")
    _shelf(b, -20.0, -13.2, 61.0, 80.6, 45.0, "#e8b440")
    c.node(-15.4, 45.0, 72.0)
    c.node(-15.4, 45.0, 64.4, JUMP)
    _shelf(b, -12.6, -5.4, 55.0, 62.0, 49.6, "#f0963a")
    c.node(-9.0, 49.6, 58.5, JUMP)
    _shelf(b, -1.6, 9.4, 55.0, 62.6, 54.0, "#f07a3a")
    _span(b, 9.4, 14.0, 52.6, 54.0, 55.0, 62.6, "#f07a3a", studs=True)
    c.node(2.6, 54.0, 58.6)
    c.node(9.0, 54.0, 58.0)
    c.power(-15.0, y0, 62.0)
    # somebody asleep, and their sign
    _shelf(b, -14.6, -7.4, 83.4, 89.0, 38.0, HONEY_L)
    for k in range(9):
        a = k / 9.0 * math.tau
        b.box([-11.0 + math.sin(a) * 2.6, 38.4, 86.4 + math.cos(a) * 1.9], [2.2, 0.9, 0.7], "#8a6a3a", r=[0.2, a, 0.1],
              collide=False)
    _owl(b, -11.0, 38.2, 86.6, math.pi, 0.72, "russet", breast=4, hat="nightcap", sleep=1)
    _sign(b, -11.0, 34.2, 83.7, 6.4, 1.8, "DO NOT DISTURB", facing="z-", back=CREAM, fore="#8e1526", solid=False)
    b.box([-13.4, 35.9, 83.8], [0.2, 2.6, 0.2], IRON, collide=False)
    b.box([-8.6, 35.9, 83.8], [0.2, 2.6, 0.2], IRON, collide=False)
    # down on the floor: a moth-mender's bench, a door that asks who it is
    _span(b, 6.0, 13.0, y0, y0 + 3.0, 62.6, 66.0, HONEY_D)
    _span(b, 5.6, 13.4, y0 + 3.0, y0 + 3.5, 62.2, 66.4, HONEY_L, studs=True)
    b.rig("owls_mender", 9.4, y0, 61.0, yaw=0.0)
    _sign(b, 13.4, 26.6, 64.4, 5.0, 1.8, "MOTHS WOUND WHILE YOU WAIT", facing="x-")
    b.rig("owls_knock", 3.0, y0, 88.9, yaw=math.pi)
    b.rig("owls_motes", TX, 50.0, TZ, w=30.0, h=50.0, n=26, warm=1)


def holed_wall_(b: ArenaArea, axis: str, at: float, thick: float, lo: float, hi: float, y0: float, y1: float, colour: str,
                holes: Sequence[Tuple[float, float, float, float]]) -> None:
    """A wall (along ``axis``) with holes in it, in courses of a few tints so
    that no wall of the tree is one flat colour."""
    from ..kit import holed_wall
    tall = 12.0
    y, k = y0, 0
    while y < y1 - 0.01:
        top = min(y1, y + tall)
        cut = [(a, e, max(y, hb), min(top, ht)) for a, e, hb, ht in holes if hb < top and ht > y]
        first = len(b.parts)
        holed_wall(b, axis, at, thick, lo, hi, y, top, _tint(colour, (k % 3 - 1) * 0.05), holes=cut,
                   decal="owls_grain" if thick < 2.5 and colour != BARK_D else "")
        for part in b.parts[first:]:
            if part.get("dec"):
                _over(part)
        y, k = top, k + 1


def _tint(colour: str, f: float) -> str:
    """``colour`` a little lighter (``f`` over 0) or darker."""
    n = int(colour[1:], 16)
    out = []
    for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255):
        out.append(int(round(v + ((255 - v) if f > 0 else v) * f)))
    return "#%02x%02x%02x" % tuple(max(0, min(255, v)) for v in out)


# ====================================================== the bough, the feathers
def _bough(c: Course, rng: random.Random) -> None:
    """The Great Bough, out of the knothole: a branch as wide as a lane, moss
    down its back, and the perch at the end of it that the feathers fall
    past -- off the owl on the next branch, who is in moult and cannot leave
    it alone."""
    b = c.b
    y = 54.0
    cols = ("#8a6e62", "#9a7e70", "#7c6258")
    for k in range(5):
        z1 = 50.0 - k * 3.4
        w = 7.0 + (3.0 if k == 4 else 0.35 * (k % 2))
        _span(b, 9.0 - w, 9.0 + w, 52.4, y, z1 - 3.4, z1, cols[k % 3], studs=True)
        _over(_span(b, 9.0 - w + 0.5, 9.0 + w - 0.5, 48.6, 52.4, z1 - 3.39, z1 - 0.01, BARK, collide=False, decal="owls_bark"))
    for x0, x1, z0, z1 in ((2.6, 5.0, 40.0, 49.0), (13.4, 15.4, 36.0, 44.0), (3.0, 6.0, 33.4, 37.0)):
        _span(b, x0, x1, y, y + 0.12, z0, z1, MOSS, collide=False)
    _limb(b, [(9.0, 47.0, 62.0), (9.0, 47.0, 46.0), (9.0, 45.6, 34.0), (6.0, 47.0, 22.0), (-6.0, 53.0, 12.0),
              (-18.0, 64.0, 8.0)], 9.0, 3.0, (BARK, BARK_L), decal="owls_bark")
    _leaves(b, rng, -22.0, 70.0, 6.0, 15.0, 8)
    c.checkpoint(9.0, y, 43.6, "the Hollow Tree", yaw=0.0, r=5.0)
    for x, z, h in ((2.8, 48.2, 4.0), (15.2, 47.6, 3.0)):
        _mushroom(b, x, y, z, h, 1.7, pool=False)
    _picture(b, 15.4, 58.8, 40.4, 4.2, 3.8, "owls_moult", facing="z+", post=3.6)
    b.rig("owls_leaffall", 9.0, 62.0, 40.0, w=40.0, h=30.0, d=30.0, n=16, seed=5)
    # the branch next door and the owl in moult on it
    _limb(b, [(16.0, 56.0, 60.0), (28.0, 58.6, 44.0), (33.0, 59.0, 26.0), (33.0, 59.0, 8.0), (30.0, 62.0, -8.0),
              (24.0, 72.0, -18.0)], 6.4, 3.4, (BARK_L, BARK), decal="owls_bark")
    _leaves(b, rng, 23.0, 77.0, -20.0, 14.0, 8)
    _owl(b, 33.0, 61.2, 16.0, -math.pi / 2.0, 2.5, "barn", solid=False, hat="none", moult=1)
    # the feathers: four columns of them, falling and rocking, each half a
    # swing behind the one before
    drops = []
    for k, z in enumerate((26.4, 17.6, 8.8, 0.0)):
        side = 1.0 if k % 2 else -1.0
        path = [(9.0 + side * (3.4 if i % 2 else -3.4), 78.0 - 4.7 * i, z) for i in range(12)]
        drops.append(c.mover(path, size=(10.4, 5.6), speed=5.4, oneway=True, n=5, phase=k * 0.9, look="owls_feather",
                             line=False, low=33.0, thick=0.8, clock="hazard",
                             c=[("#f6efe0", "#d8a058"), ("#e8f2f6", "#8aa4b8"), ("#f6efe0", "#c87848"),
                                ("#ecf6f0", "#5fae9c")][k]))
    c.node(9.0, y, 52.0)
    c.node(9.0, y, 35.0, JUMP)
    for m in drops:
        c.ride(m, how=JUMP)


# ================================================= the Library of Pellets
LX0, LX1, LZ0, LZ1, LY = -5.0, 23.0, -64.0, -20.0, 40.0          # the reading room, inside its walls


def _case(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, faces: Sequence[str],
          rng: random.Random, bay: float = 7.0) -> None:
    """A bookcase: a carcass with a cornice and a plinth, and on each of its
    ``faces`` bays of shelves -- books, and every so often a row of pellets with
    something shining in them."""
    wood, lip = "#6e3426", "#a4543a"
    _span(b, x0, x1, y, y + h, z0, z1, wood)
    _span(b, x0 - 0.3, x1 + 0.3, y + h, y + h + 0.7, z0 - 0.3, z1 + 0.3, lip)
    _span(b, x0 - 0.2, x1 + 0.2, y, y + 0.7, z0 - 0.2, z1 + 0.2, lip)
    for face in faces:
        out = 1.0 if face[1] == "+" else -1.0
        turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
        lo, hi = (z0, z1) if face[0] == "x" else (x0, x1)
        at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[face]
        n = max(1, int(round((hi - lo) / bay)))
        rows = max(1, int((h - 0.8) / 4.6))
        for i in range(n):
            u = lo + (i + 0.5) * (hi - lo) / n
            for r in range(rows):
                tall = (h - 0.9) / rows
                v = y + 0.8 + (r + 0.5) * tall
                pic = ("owls_books", "owls_books2", "owls_pellets", "owls_books3")[(i * 3 + r * 2 + int(abs(lo) * 3)) % 4]
                mid = [at + out * 0.1, v, u] if face[0] == "x" else [u, v, at + out * 0.1]
                b.box(mid, [(hi - lo) / n - 0.4, tall - 0.35, 0.2], "#3a1a14", r=[0.0, turn, 0.0], decal=pic)
            if i:
                edge = lo + i * (hi - lo) / n
                mid = [at + out * 0.16, y + h / 2.0 + 0.3, edge] if face[0] == "x" else [edge, y + h / 2.0 + 0.3, at + out * 0.16]
                b.box(mid, [0.4, h - 0.8, 0.34], lip, r=[0.0, turn, 0.0])


def _library(c: Course, rng: random.Random) -> None:
    """The Library of Pellets: a long room of bark roofed with a book, open and
    face down -- *Who's Who* -- its pages for a ceiling.  Everything the
    Parliament has ever eaten is kept here, wrapped as it came up: keys,
    crowns, spoons, a trumpet.  The librarian sits on the great brass ring in
    the middle in their spectacles, and the two pools of light that those throw
    wander over the floor.  Hush."""
    b = c.b
    y = LY
    door, side = (4.0, 14.0, y, 52.0), (-60.0, -49.6, y, 52.0)
    # the porch, out of the feathers
    for k in range(4):
        _span(b, -1.0 + k * 5.0, 4.0 + k * 5.0, 38.4, y, -17.0, -5.6, ("#b06a4a", "#c47a56")[k % 2], studs=True)
    _span(b, 0.0, 18.0, 34.0, 38.4, -17.0, -6.6, BARK_D)
    _limb(b, [(9.0, 34.0, -12.0), (9.0, 16.0, -20.0), (9.0, -20.0, -34.0)], 10.0, 13.0, (BARK, BARK_D), decal="owls_bark")
    c.node(9.0, y, -9.6)
    c.checkpoint(9.0, y, -12.0, "the falling feathers", yaw=0.0, r=5.0)
    # walls of bark outside, green panelling within, a floor of parquet
    for at, t, lo, hi, colour, holes in ((-7.0, 2.0, -67.0, -17.0, BARK_D, []), (-5.5, 1.0, LZ0, LZ1, "#3f8a6c", []),
                                         (25.0, 2.0, -67.0, -17.0, BARK_D, [side]), (23.5, 1.0, LZ0, LZ1, "#3f8a6c", [side])):
        holed_wall_(b, "z", at, t, lo, hi, y, 60.0, colour, holes)
    for at, t, colour, holes in ((-18.0, 2.0, BARK_D, [door]), (-19.5, 1.0, "#3f8a6c", [door]), (-66.0, 2.0, BARK_D, []),
                                 (-64.5, 1.0, "#3f8a6c", [])):
        holed_wall_(b, "x", at, t, -6.0, 24.0, y, 60.0, colour, holes)
    _span(b, -8.0, 26.0, 36.0, 38.4, -67.0, -17.0, BARK_D)
    for i in range(7):
        for j in range(12):
            _span(b, -6.0 + i * 30.0 / 7.0, -6.0 + (i + 1) * 30.0 / 7.0, 38.4, y, -65.0 + j * 4.0, -61.0 + j * 4.0,
                  ("#d8a868", "#c08c50")[(i + j) % 2], studs=True)
    _faced(b, rng, "x-", -8.0, -67.0, -17.0, 34.0, 60.0, (BARK, BARK_D, BARK_L))
    _faced(b, rng, "x+", 26.0, -67.0, -17.0, 34.0, 60.0, (BARK, BARK_D, BARK_L), [(side[0] - 1.4, side[1] + 1.4, 34.0, 54.0)])
    _faced(b, rng, "z+", -17.0, -8.0, 26.0, 38.4, 60.0, (BARK, BARK_D, BARK_L), [(door[0] - 1.6, door[1] + 1.6, 38.0, 55.4)])
    _faced(b, rng, "z-", -67.0, -8.0, 26.0, 34.0, 60.0, (BARK, BARK_D, BARK_L))
    _bark(b, rng, 9.0, -42.0, 19.0, -60.0, 36.0, n=16, tall=36.0)
    _roots(b, rng, 9.0, -42.0, 19.0, 24.0, 7, 14.0, 10.0, 40.0)
    # windows, round, with the light on behind them
    for at, out, zs in ((-8.0, -1.0, (-56.0, -42.0, -28.0)), (26.0, 1.0, (-42.0, -28.0))):
        for z in zs:
            b.cyl([at + out * 1.55, 53.4, z], [6.4, 0.5, 6.4], HONEY_D, collide=False, r=[0.0, 0.0, math.pi / 2.0])
            b.cyl([at + out * 1.7, 53.4, z], [5.2, 0.5, 5.2], LAMP, collide=False, r=[0.0, 0.0, math.pi / 2.0], material="neon")
            b.box([at + out * 2.0, 53.4, z], [0.2, 5.2, 0.5], HONEY_D, collide=False)
            b.box([at + out * 2.0, 53.4, z], [0.24, 0.5, 5.2], HONEY_D, collide=False)
    # the roof: covers of red cloth, the pages under them, the spine
    lean = math.atan2(12.0, 22.0)
    for s in (-1.0, 1.0):
        mx, my = 9.0 + s * 11.0, 65.6
        b.box([mx, my + 1.7, -42.0], [27.0, 1.2, 60.0], SCARLET, r=[0.0, 0.0, -s * lean], collide=False)
        for zz in (-70.4, -13.6):
            b.box([mx, my + 1.76, zz], [25.6, 1.24, 1.6], GOLD, r=[0.0, 0.0, -s * lean], collide=False, material="metal")
        for k in range(4):
            b.box([mx + s * 0.3 * k, my + 0.7 - k * 0.6, -42.0], [25.4 - k * 0.7, 0.62, 57.6 - k * 0.5],
                  CREAM if k % 2 else "#e8dcc0", r=[0.0, 0.0, -s * lean], collide=False)
        for k in range(6):
            _over(b.box([mx + s * 0.95 - s * 0.3, my - 1.45 + 0.02, -65.6 + k * 9.4], [21.0, 0.1, 8.8], "#fff6e2",
                        r=[0.0, 0.0, -s * lean], collide=False, decal="owls_text"))
    _span(b, 7.4, 10.6, 72.4, 74.6, -72.0, -12.0, SCARLET_D)
    for z in (-66.0, -54.0, -30.0, -18.0):
        _span(b, 7.0, 11.0, 72.2, 75.0, z - 0.8, z + 0.8, GOLD, material="metal")
    for k, ch in enumerate("WHO'S WHO"):
        if ch != " ":
            b.box([9.0 - 10.6, 68.35, -42.0 + (k - 4) * 5.0], [4.4, 6.2, 0.3], SCARLET, collide=False,
                  r=[-(math.pi / 2.0 - lean), -math.pi / 2.0, 0.0], decal=sign_decal(ch, SCARLET, GOLD, 0.71))
    for z, t in ((-17.6, -1.0), (-66.4, 1.0)):
        for k in range(6):
            half = 17.0 - (k + 0.5) * 2.75
            _span(b, 9.0 - half, 9.0 + half, 60.0 + k * 1.62, 61.62 + k * 1.62, z - 1.4 + k * 0.02, z + 1.4 - k * 0.02,
                  CREAM if k % 2 else "#e2d4b4", collide=False)
    # over the door
    _span(b, 2.0, 16.0, 53.0, 56.4, -17.0, -15.4, "#5a2018")
    letters(b, 9.0, 54.7, -15.4, "LIBRARY", 2.3, "#5a2018", GOLD, facing="z+")
    for x in (3.0, 15.0):
        _span(b, x - 0.9, x + 0.9, y, 53.0, -17.0, -15.6, "#8e3a2a")
        b.box([x, 50.6, -15.2], [1.1, 1.9, 1.0], LAMP, collide=False, material="neon")
        b.box([x, 51.8, -15.2], [1.5, 0.5, 1.4], GOLD_D, collide=False, material="metal")
    _sign(b, 18.6, 45.6, -14.8, 4.4, 3.4, "HUSH", facing="z+", back=NAVY, fore=CREAM, post=4.0)
    # the shelves: along the walls, and two across the room
    _case(b, -5.0, -2.6, -63.0, -21.4, y, 14.4, ("x+",), rng)
    _case(b, 20.6, 23.0, -47.6, -21.4, y, 14.4, ("x-",), rng)
    _case(b, -2.6, 8.4, -30.8, -28.2, y, 9.6, ("z+", "z-", "x+"), rng, bay=5.4)
    _case(b, 9.6, 20.6, -43.0, -40.4, y, 9.6, ("z+", "z-", "x-"), rng, bay=5.4)
    _span(b, -5.0, 23.0, 57.6, 58.4, LZ0, LZ0 + 1.0, "#a4543a")
    # the runner, the way round
    for x0, x1, z0, z1 in ((6.6, 11.4, -27.4, -17.0), (11.4, 17.4, -27.4, -22.6), (12.6, 17.4, -38.2, -27.4),
                           (0.6, 12.6, -38.2, -33.4), (0.6, 5.4, -51.6, -38.2), (5.4, 20.0, -51.6, -46.8),
                           (15.2, 20.0, -57.0, -51.6), (20.0, 26.0, -57.0, -52.2)):
        _span(b, x0, x1, y, y + 0.07, z0, z1, "#c23a4a", collide=False)
    # what is kept here, on its own stands along the end wall
    for k, x in enumerate((-0.4, 4.4, 9.2)):
        _span(b, x - 1.7, x + 1.7, y, y + 3.2, -63.6, -60.4, "#8e3a2a")
        _span(b, x - 1.9, x + 1.9, y + 3.2, y + 3.6, -63.8, -60.2, GOLD_D, material="metal")
        b.rig("owls_treasure", x, y + 3.6, -62.0, k=k)
        _sign(b, x, y + 1.7, -60.2, 3.0, 1.2, ("KEYS (NOT OURS)", "CROWN, ONE", "A TRUMPET")[k], facing="z+", back=CREAM,
              fore="#3a1c0c", frame=GOLD_D)
    b.rig("owls_ladder", -1.9, y, -46.0, reach=13.0, h=14.0)
    # a reading desk with a green lamp, a globe of the moon, books in heaps
    _span(b, 0.4, 5.6, y, y + 2.9, -25.6, -23.0, "#6e3426")
    _span(b, 0.0, 6.0, y + 2.9, y + 3.4, -26.0, -22.6, "#a4543a", studs=True)
    b.box([1.6, y + 4.2, -24.4], [0.3, 1.6, 0.3], GOLD, collide=False, material="metal")
    b.box([1.6, y + 5.2, -24.4], [2.2, 0.8, 1.2], "#4fe08a", material="neon")
    b.rig("owls_reader", 3.6, y, -21.9, yaw=math.pi)
    for x, z, n in ((18.4, -24.2, 5), (-1.0, -37.0, 6), (11.4, -61.8, 5), (18.6, -45.4, 4)):
        for k in range(n):
            b.box([x + 0.12 * ((k * 5) % 3 - 1), y + 0.35 + k * 0.7, z], [2.6, 0.7, 2.0],
                  ("#2f6fb0", "#c23a4a", "#3f8a6c", "#e8a83c", "#6a46a4", "#c8693a")[(k + n) % 6], r=[0.0, 0.0, 0.0])
    # the brass ring the librarian has their perch on
    b.rig("owls_ring", 9.0, 52.4, -36.0, r=5.4, top=71.0)
    b.rig("owls_motes", 9.0, 50.0, -42.0, w=26.0, h=18.0, n=26, warm=1)
    lamps = []
    for k, (loop, ph) in enumerate((([(3.0, -24.6), (15.0, -23.6), (16.4, -34.0), (4.0, -35.6)], 0.0),
                                    ([(2.4, -40.0), (4.6, -50.0), (16.4, -55.6), (15.6, -47.4)], 3.0))):
        pts, cum, _ = c._curve([(x, y, z) for x, z in loop], True, True)
        lamps.append(c.machine("owls_lamp", pts=pts, cum=cum, r=4.7, period=8.8, ph=ph, y0=y - 2.0, y1=y + 9.0,
                               rect=_placed(b, LX0, LX1, LZ0, LZ1), grace_for=0.42, look="owls_lamp",
                               eyes=[b.at(9.0 + (k * 2 - 1) * 1.2, 61.6, -35.0) + [0.0]],
                               leaves=[_placed(b, 8.0, 14.0, -39.0, -33.0)]))
    _owl(b, 9.0, 52.9, -36.4, 0.0, 1.05, "horned", solid=False, breast=5, hat="specs", lamps=lamps)
    c.node(9.0, y, -15.0, WALK)
    c.node(9.0, y, -22.0, WALK, m=lamps)
    c.node(14.8, y, -25.6, WALK, m=lamps)
    c.node(14.8, y, -35.6, WALK, m=lamps)
    c.node(3.0, y, -36.0, WALK, m=lamps)
    c.node(3.0, y, -48.6, WALK, m=lamps)
    c.node(17.6, y, -50.4, WALK, m=lamps)
    c.node(17.6, y, -54.6, WALK, m=lamps)
    c.node(28.6, y, -54.6)
    c.power(-0.4, y, -56.0)


# ======================================================== the Weaver's webs
def _webs(c: Course, rng: random.Random) -> None:
    """Out of the Library's side door: the Weaver who takes the minutes, in
    silk, and two of their webs slung flat between dead saplings -- come down
    on one and it throws you up to the next."""
    b = c.b
    y = LY
    _span(b, 24.0, 26.0, 38.4, y, -60.0, -49.6, "#b06a4a", studs=True)
    for k in range(3):
        _span(b, 26.0 + k * 3.4, 29.4 + k * 3.4, 38.4, y, -61.0, -48.6, ("#c47a56", "#b06a4a")[k % 2], studs=True)
    _span(b, 26.0, 35.4, 35.0, 38.4, -60.0, -49.6, BARK_D)
    _limb(b, [(20.0, 26.0, -52.0), (27.0, 33.0, -54.6), (35.0, 35.6, -54.8)], 7.0, 4.0, (BARK, BARK_L), decal="owls_bark")
    _sign(b, 27.0, 46.6, -61.6, 5.4, 2.2, "MIND THE MINUTES. THEY ARE STICKY.", facing="z+", post=4.6)
    for x, z in ((34.6, -60.2), (34.8, -49.4)):
        _mushroom(b, x, y, z, 3.2, 1.4, pool=False)
    # the saplings the webs are slung between, and the strands
    posts = ((38.8, -61.6, 50.0), (50.6, -47.4, 54.0), (39.0, -47.6, 49.0), (49.4, -61.0, 53.0), (64.6, -63.8, 64.0),
             (64.2, -50.0, 62.0))
    for x, z, top in posts:
        lean = rng.uniform(-3.0, 3.0)
        _limb(b, [(x + lean, -40.0, z), (x + lean * 0.3, 10.0, z), (x, top - 14.0, z), (x + rng.uniform(-1, 1), top, z + rng.uniform(-1, 1))],
              2.3, 0.9, (BIRCH_D, BIRCH), decal="owls_bark")
        for k in range(3):
            a = rng.uniform(0.0, math.tau)
            _limb(b, [(x, top - 5.0 - k * 3.0, z), (x + math.sin(a) * 4.0, top - 2.0 - k * 2.0, z + math.cos(a) * 4.0)], 0.7, 0.3,
                  (BIRCH_D,))
    webs = []
    for (x, wy, z), corners in (((44.6, 41.0, -55.0), (0, 1, 2, 3)), ((57.6, 49.4, -57.2), (3, 5, 4, 1))):
        webs.append(c.mover([(x - 0.8, wy, z), (x + 0.8, wy + 0.5, z)], size=(9.0, 9.0), speed=0.8, dwell=0.6, bounce=51.0,
                            look="owls_web", line=False, thick=0.7, clock="hazard",
                            posts=[b.at(posts[k][0], wy + 1.6, posts[k][1]) for k in corners]))
    c.node(34.0, y, -54.8, JUMP)
    c.ride(webs[0], how=JUMP)
    c.ride(webs[1], how=JUMP)
    # the Weaver, on the great web behind, writing up the last session
    b.box([68.6, 57.0, -52.0], [30.0, 30.0, 0.1], SILVER_L, r=[0.0, -math.pi / 2.0, 0.0], collide=False, alpha=-1.0,
          decal="owls_minutes")
    for dy, dz in ((14.0, -14.0), (14.0, 14.0), (-14.0, -14.0), (-14.0, 14.0)):
        b.box([68.7, 57.0 + dy, -52.0 + dz], [0.5, 1.2, 1.2], SILVER_L, collide=False)
    b.rig("owls_weaver", 67.6, 58.0, -52.0, yaw=-math.pi / 2.0, r=12.0)
    for z, x in ((-68.6, 70.0), (-35.6, 69.0)):
        _limb(b, [(x + 3.0, -40.0, z), (x + 1.0, 30.0, z), (x, 74.0, z)], 4.6, 2.2, (BIRCH_D, BIRCH), decal="owls_bark")
        _leaves(b, rng, x, 78.0, z, 9.0, 5, colours=("#3f8f7c", "#58b094", "#2c7468"))


# ========================================================== the Moon Pool
PX, PY, PZ = 50.0, 58.0, -97.0


def _pool(c: Course, rng: random.Random) -> None:
    """The Moon Pool: a stump sixty units across, brim-full of rain and as
    still as a looking-glass, with everything over it hanging under it.  The
    stars in it are solid only while they shine; the moon in it is solid all
    the time, goes round, and carries you."""
    b = c.b
    y = PY
    _bark(b, rng, PX, PZ, 32.0, -60.0, 31.9, n=22, tall=40.0)
    _disc(b, PX, PZ, 26.0, 32.0, 31.9, 57.4, lambda x, z: BARK if (int(x) + int(z)) % 2 else BARK_D, step=3.0)
    for k in range(26):
        a = k / 26.0 * math.tau
        h = rng.uniform(20.0, 26.0)
        b.box([PX + math.sin(a) * 32.2, 31.0 + h / 2.0, PZ + math.cos(a) * 32.2], [8.0, h, rng.uniform(1.6, 3.0)],
              rng.choice((BARK, BARK_D, BARK_L)), r=[0.0, a, 0.0], collide=False, decal="owls_bark")
    _roots(b, rng, PX, PZ, 32.0, 10.0, 9, 20.0, 18.0, 46.0)
    # the landings, and the broken rim between them
    south, east = (42.0, 58.0, -72.0, -62.6), (75.0, 84.4, -104.0, -90.0)
    for (x0, x1, z0, z1), cols in ((south, (HONEY, HONEY_L)), (east, (HONEY_L, HONEY))):
        for k in range(4):
            if x1 - x0 > z1 - z0:
                _span(b, x0 + k * (x1 - x0) / 4.0, x0 + (k + 1) * (x1 - x0) / 4.0, 55.0, y, z0, z1, cols[k % 2], studs=True)
            else:
                _span(b, x0, x1, 55.0, y, z0 + k * (z1 - z0) / 4.0, z0 + (k + 1) * (z1 - z0) / 4.0, cols[k % 2], studs=True)
    n = 11
    for i in range(-n, n):
        for j in range(-n, n):
            x, z = PX + (i + 0.5) * 3.0, PZ + (j + 0.5) * 3.0
            d = math.hypot(x - PX, z - PZ)
            if not 26.0 <= d < 32.0:
                continue
            if any(r[0] - 1.6 < x < r[1] + 1.6 and r[2] - 1.6 < z < r[3] + 1.6 for r in (south, east)):
                continue
            near = min(math.hypot(x - 50.0, z + 67.0), math.hypot(x - 80.0, z + 97.0))
            h = rng.uniform(1.5, 5.0) + max(0.0, min(9.0, (near - 12.0) * 0.4)) * rng.uniform(0.4, 1.2)
            if d < 29.0:
                h *= 0.55
            c_ = rng.choice((HONEY_D, BARK_L, BARK, HONEY))
            _span(b, x - 1.5, x + 1.5, 57.4, y + h, z - 1.5, z + 1.5, c_, studs=True)
            if d < 27.6 and rng.random() < 0.7:
                # and the same again in the water
                f = 25.0 / d
                mx, mz = PX + (x - PX) * f, PZ + (z - PZ) * f
                _span(b, mx - 1.2, mx + 1.2, 56.9 - h * 1.1, 56.9, mz - 1.2, mz + 1.2, _tint(c_, -0.22), collide=False)
            elif rng.random() < 0.14:
                _mushroom(b, x, y + h, z, rng.uniform(1.8, 3.4), rng.uniform(1.0, 1.7), pool=False)
    # the water, and what is in it: the night, upside down
    b.cyl([PX, 57.2, PZ], [53.0, 0.24, 53.0], WATER, collide=False, material="glass", alpha=0.26)
    b.cyl([PX, 33.4, PZ], [52.0, 1.0, 52.0], "#1a4a7c", collide=False)
    b.cyl([PX - 9.0, 34.1, PZ + 6.0], [21.0, 0.6, 21.0], "#bfe0ee", collide=False)
    b.cyl([PX - 9.0, 34.5, PZ + 6.0], [17.0, 0.5, 17.0], "#f4faff", collide=False, material="neon")
    for x, z, s in ((-13.0, 8.4, 4.4), (-6.0, 3.0, 3.0), (-10.0, 1.6, 2.2)):
        b.cyl([PX + x, 34.8, PZ + z], [s, 0.3, s], "#cfe0e8", collide=False)
    for k in range(26):
        a, d = rng.uniform(0.0, math.tau), 24.0 * math.sqrt(rng.random())
        if math.hypot(math.sin(a) * d + 9.0, math.cos(a) * d - 6.0) < 12.0:
            continue
        s = rng.uniform(0.4, 1.0)
        b.box([PX + math.sin(a) * d, 34.2, PZ + math.cos(a) * d], [s, 0.8, s], "#ffffff", collide=False, material="neon")
    b.rig("owls_ripples", PX, 57.4, PZ, r=25.0)
    c.machine("owls_pool", p=b.at(PX, 57.3, PZ), r=26.6, look="owls_pool")
    # the islet: moss, a stone lantern, a frog who has seen it all
    _span(b, 45.5, 54.5, 52.0, y, -101.5, -92.5, "#4a6a62")
    _span(b, 45.6, 54.4, y - 1.0, y + 0.02, -101.4, -92.6, MOSS, studs=True)
    for size, y0, y1, colour in ((2.4, 0.0, 0.6, SILVER_D), (1.0, 0.6, 2.4, SILVER_D), (2.4, 2.4, 2.9, SILVER), (2.8, 4.7, 5.3, SILVER),
                                 (1.6, 5.3, 5.9, SILVER_D)):
        _span(b, 50.0 - size / 2.0, 50.0 + size / 2.0, y + y0, y + y1, -100.4 - size / 2.0, -100.4 + size / 2.0, colour)
    _span(b, 49.2, 50.8, y + 2.9, y + 4.7, -101.2, -99.6, LAMP, material="neon")
    b.rig("owls_frog", 53.2, y, -93.6, yaw=0.7)
    for x, z in ((46.2, -93.2), (54.0, -101.0), (46.4, -100.8)):
        _tuft(b, rng, x, y, z, 2.4, "#58b094", n=5)
    # the moon's reflections, going round
    silver = ["#b4d0e0", "#8fb0c6", "#dcecf4", "#6f8ca4"]
    c.node(50.0, y, -65.6)
    c.checkpoint(50.0, y, -67.4, "the Weaver's webs", yaw=0.0, r=5.0)
    c.power(43.8, y, -70.0)
    c.mover([(50.0, y, -76.0), (43.4, y, -80.0), (40.6, y, -88.0), (41.5, y, -97.0), (35.2, y, -98.4), (30.6, y, -92.0),
             (32.6, y, -83.0), (40.4, y, -76.4)], size=(7.6, 7.6), speed=8.0, dwell=1.4, loop=True, stops=(0, 3), n=3,
            look="owls_disc", c=silver, start=(50.0, y, -70.2))
    c.node(48.0, y, -96.4)
    c.mover([(58.5, y, -97.0), (60.6, y, -105.4), (67.6, y, -106.4), (71.0, y, -98.0), (69.4, y, -89.4), (62.0, y, -87.6)],
            size=(7.6, 7.6), speed=8.0, dwell=1.3, loop=True, stops=(0, 3), n=3, look="owls_disc", c=silver,
            start=(52.8, y, -97.0))
    c.node(77.4, y, -98.0)
    c.blinking("owls_stars", 3.4, 0.62, 0.0)
    for k, (x, z) in enumerate(((57.6, -79.4), (55.4, -87.2), (64.6, -97.0))):
        c.tile("owls_star%d" % k, x - 2.2, x + 2.2, z - 2.2, z + 2.2, y, "#a8dcff", group="owls_stars", material="neon")
    b.rig("owls_motes", PX, 63.0, PZ, w=54.0, h=14.0, n=34)


# =========================================================== the Windfall
def _windfall(c: Course, rng: random.Random) -> None:
    """The Windfall: where the wind comes through the wood.  Two great boughs
    creak from side to side in it like gates, and there is always somebody at
    the end of one with their leaves streaming."""
    b = c.b
    red = ("#e0603a", "#f0963a", "#c23a34", "#f4b84a")
    p1, p2 = (96.0, -116.0), (129.8, -69.8)
    for (x, z), h in ((p1, 118.0), (p2, 122.0)):
        _bark(b, rng, x, z, 6.4, -60.0, h, n=9, tall=30.0)
        _roots(b, rng, x, z, 6.4, 10.0, 5, 10.0, 12.0, 36.0)
        for k in range(4):
            a = rng.uniform(0.0, math.tau)
            _limb(b, [(x, h - 26.0 + k * 6.0, z), (x + math.sin(a) * 9.0, h - 16.0 + k * 6.0, z + math.cos(a) * 9.0),
                      (x + math.sin(a) * 19.0, h - 12.0 + k * 6.0, z + math.cos(a) * 19.0)], 3.6, 1.8, (BARK, BARK_L), decal="owls_bark")
            _leaves(b, rng, x + math.sin(a) * 17.0, h - 8.0 + k * 6.0, z + math.cos(a) * 17.0, 13.0, 6, colours=red)
        for k in range(3):
            b.cyl([x, 57.0 + k * 1.5, z], [15.0 - k * 1.4, 1.1, 15.0 - k * 1.4], GOLD_D if k == 1 else BARK_D, collide=False)
    arc = lambda p, r, a0, a1, y0, y1: [(p[0] + r * math.cos(a0 + (a1 - a0) * k / 5.0), y0 + (y1 - y0) * k / 5.0,
                                         p[1] + r * math.sin(a0 + (a1 - a0) * k / 5.0)) for k in range(6)]
    d1 = 59.4
    a0, a1 = math.atan2(19.0, -8.3), math.atan2(13.9, 15.3)
    boughs = dict(size=(7.0, 7.0), speed=12.0, dwell=1.3, look="owls_bough", clock="hammer", c=["#8a6e62", *red[:3]])
    c.mover(arc(p1, 20.73, a0, a1, 58.0, d1), pivot=b.at(p1[0], 58.0, p1[1]), start=(82.2, 58.0, -97.0), **boughs)
    # the platform between, round a third tree
    for k in range(4):
        _span(b, 115.0 + k * 3.2, 118.2 + k * 3.2, 57.6, d1, -109.0, -92.0, ("#9a7e70", "#8a6e62")[k % 2], studs=True)
    _span(b, 116.0, 127.0, 53.6, 57.6, -108.0, -93.0, BARK_D)
    _bark(b, rng, 126.0, -110.0, 5.6, -60.0, 104.0, n=8, tall=28.0)
    _leaves(b, rng, 126.0, 104.0, -110.0, 19.0, 9, colours=red)
    _limb(b, [(126.0, 40.0, -108.0), (122.0, 52.0, -101.0)], 5.0, 4.0, (BARK,), decal="owls_bark")
    c.zone("wind", 114.0, 128.0, -109.0, -92.0, d1, dir=[-1.0, 0.0], strength=9.0, period=4.4, ph=0.4)
    c.node(117.4, d1, -101.6)
    c.node(120.0, d1, -98.0)
    b.rig("owls_sock", 126.6, 74.0, -103.0)
    for k, (x, z) in enumerate(((115.8, -93.0), (115.8, -108.2), (126.0, -92.8))):
        b.rig("owls_pinwheel", x, d1, z, k=k)
    _litter(b, rng, 116.0, 126.0, -107.0, -93.0, d1, 20)
    _sign(b, 126.4, 64.6, -97.0, 4.8, 2.2, "HOLD ON TO YOUR WIG", facing="x-", post=3.6)
    c.power(124.0, d1, -94.6)
    e0, e1 = math.atan2(-88.3 - p2[1], 120.0 - p2[0]), math.atan2(-60.7 - p2[1], 111.0 - p2[0])
    e1 -= math.tau if e1 - e0 > math.pi else 0.0
    c.mover(arc(p2, 20.92, e0, e1, d1, 61.0), pivot=b.at(p2[0], 60.0, p2[1]), start=(120.0, d1, -94.2), **boughs)
    # the lobby of the Grand Chamber
    for k in range(5):
        _span(b, 97.0 + k * 4.4, 101.4 + k * 4.4, 59.2, 61.0, -57.0, -44.0, (SILVER, SILVER_L, "#b2c8d8")[k % 3], studs=True)
    _span(b, 98.0, 118.0, 55.0, 59.2, -56.0, -45.0, "#4a5a76")
    _bark(b, rng, 110.0, -50.0, 6.0, -60.0, 55.0, n=9, tall=30.0)
    c.node(110.8, 61.0, -54.6)
    c.node(104.4, 61.0, -49.6)
    c.checkpoint(104.0, 61.0, -49.4, "the Windfall", yaw=0.0 + math.pi, r=5.0)
    b.rig("owls_page", 112.6, 61.0, -46.6, yaw=-math.pi / 2.0, reach=3.6)
    for k, (x, z) in enumerate(((118.2, -56.2), (118.2, -45.0))):
        b.rig("owls_pinwheel", x, 61.0, z, k=k + 3)
    b.rig("owls_gale", 112.0, 70.0, -86.0, w=70.0, h=40.0, d=70.0, n=46)


# ===================================================== the Grand Chamber
SEVENTH = math.tau / 7.0


def _round(k: float, r: float) -> Tuple[float, float]:
    """A point ``r`` from the middle of the Chamber's floor, on the ``k``-th of
    its seven ways (0 the Judge's, on round by the south)."""
    return CX + r * math.cos(k * SEVENTH), CZ + r * math.sin(k * SEVENTH)


def _chamber(c: Course, rng: random.Random) -> List[int]:
    """The Grand Chamber: a floor laid round the Well of the Court in seven
    colours, one for each owl that sits over it, and the accused -- a very
    small mouse -- in a very small dock in the middle.  An owl's eyes are on
    the wedge of its own colour and on nothing else, and they open one after
    another, round and round: keep to the colours that are dark."""
    b = c.b
    y = CY

    def tile(x: float, z: float) -> str:
        k = int(round(math.atan2(z - CZ, x - CX) / SEVENTH)) % 7
        return COURT[k][1 + (int(x // 4) + int(z // 4)) % 2]

    def gate(x: float) -> bool:
        return abs(x - CX) < 8.0

    _disc(b, CX, CZ, RING_IN, 27.0, 60.2, y, tile, step=4.0, studs=True)
    _disc(b, CX, CZ, 27.0, RING_OUT, 60.2, y, lambda x, z: tile(x, z) if gate(x) else None, step=4.0, studs=True)
    _disc(b, CX, CZ, 27.0, RING_OUT, 60.2, y + 1.3, lambda x, z: None if gate(x) else _tint(tile(x, z), 0.16), step=4.0,
          studs=True)
    _disc(b, CX, CZ, 15.0, 30.6, 54.0, 60.2, lambda x, z: "#5a6e8c" if (int(x // 5) + int(z // 5)) % 2 else "#4a5a76", step=5.0)
    _disc(b, CX, CZ, 16.0, 30.0, 10.0, 54.0, BARK_D, step=7.0)
    _disc(b, CX, CZ, 12.2, 14.4, 60.0, 63.2, lambda x, z: SILVER_L if (int(x) + int(z)) % 2 else SILVER, step=1.93)
    for k in range(24):
        a = k / 24.0 * math.tau
        h = rng.uniform(44.0, 60.0)
        b.box([CX + math.sin(a) * 30.6, 58.0 - h / 2.0, CZ + math.cos(a) * 30.6], [8.6, h, rng.uniform(2.0, 4.0)],
              rng.choice((BARK, BARK_D, BARK_L)), r=[0.0, a, 0.0], collide=False, decal="owls_bark")
        b.box([CX + math.sin(a) * 31.4, 57.6, CZ + math.cos(a) * 31.4], [8.4, 2.6, 1.6], SILVER_D if k % 2 else SILVER,
              r=[0.0, a, 0.0], collide=False)
    _roots(b, rng, CX, CZ, 30.0, -4.0, 9, 20.0, 18.0, 46.0)
    for k in range(7):
        a = (k + 0.5) * SEVENTH
        b.box([CX + math.cos(a) * 20.9, y + 0.05, CZ + math.sin(a) * 20.9], [12.4, 0.1, 0.55], GOLD, r=[0.0, -a, 0.0],
              collide=False, material="metal")
    # the well, the light in it, and the dock
    b.cyl([CX, 30.0, CZ], [4.4, 62.0, 4.4], SILVER_D)
    b.cyl([CX, 61.3, CZ], [5.6, 0.6, 5.6], GOLD_D, material="metal")
    b.rig("owls_accused", CX, 61.6, CZ)
    b.rig("owls_well", CX, 30.0, CZ, r=12.0, h=60.0)
    # the way in, by the north, and the way out, by the south
    for k in range(4):
        _span(b, 94.0, 106.0, 60.2, y, -44.0 + k * 4.0, -40.0 + k * 4.0, (SILVER_L, SILVER)[k % 2], studs=True)
        _span(b, 97.4, 102.6, y, y + 0.07, -44.0 + k * 4.0, -40.0 + k * 4.0, SCARLET, collide=False)
    _span(b, 95.0, 105.0, 56.0, 60.2, -43.6, -28.6, "#4a5a76")
    for x0, x1 in ((91.6, 94.0), (106.0, 108.4)):
        _span(b, x0, x1, 56.0, 78.0, -38.2, -35.8, SILVER)
        _span(b, x0 - 0.5, x1 + 0.5, 78.0, 79.4, -38.7, -35.3, GOLD, material="metal")
        _span(b, x0 - 0.4, x1 + 0.4, 62.0, 63.4, -38.6, -35.4, SILVER_D)
        b.rig("owls_banner", (x0 + x1) / 2.0, 77.0, -38.5, yaw=math.pi, w=2.6, h=11.0, k=0)
    _span(b, 94.0, 106.0, 74.4, 78.0, -38.0, -36.0, NAVY)
    letters(b, 100.0, 76.2, -38.0, "COURT SITTING", 1.7, NAVY, GOLD, facing="z-", pitch=0.9)
    # seven owls: the Judge is one, the others stand on pulpits of their own
    gazes = []
    fold = 11.9
    for k in range(7):
        a = k * SEVENTH
        mid = [round(b.at(CX, 0.0, 0.0)[0], 2), round(b.at(0.0, 0.0, CZ)[2], 2)]
        hide = []
        for d in (-0.5, 0.5):                          # (one over each edge of its wedge, shared with its neighbour)
            hx, hz = _round((k + d) % 7.0, 20.6)
            hide.append(_placed(b, hx - 3.7, hx + 3.7, hz - 3.7, hz + 3.7))
        gazes.append(c.machine("owls_wedge", mid=mid, r0=13.4, r1=33.4, way=round(math.atan2(math.sin(a), math.cos(a)), 4),
                               half=round(SEVENTH / 2.0, 4), y0=y - 3.0, y1=y + 16.0, period=fold, shut=0.6555, wake=0.0756,
                               ph=round((-k) % 7 * fold / 7.0, 3), grace_for=0.45, colour=COURT[k][1], look="owls_wedge",
                               eyes=[b.at(*_perch(k)[:2], _perch(k)[2]) + [0.0]], leaves=hide))
    kinds = ("", "barn", "tawny", "snowy", "grey", "horned", "russet")
    for k in range(1, 7):
        x, ey, z, foot, s = _perch(k)
        yaw = math.atan2(CX - x, CZ - z)
        colour = COURT[k][1]
        f = Spot(b, x, foot, z, yaw)
        f.box([0.0, -12.0, 0.0], [9.4, 24.0, 9.4], _tint(colour, -0.35))
        f.box([0.0, -0.6, 0.0], [11.0, 1.2, 11.0], GOLD_D, material="metal")
        f.box([0.0, -24.6, 0.0], [10.6, 1.4, 10.6], GOLD_D, material="metal")
        f.box([0.0, -7.6, 4.86], [6.6, 11.4, 0.4], colour, decal="owls_crest")
        f.box([0.0, -30.0, 0.0], [5.0, 10.0, 5.0], BARK_D)
        _span(b, x - 3.6, x + 3.6, foot, foot + s * 11.0, z - 3.6, z + 3.6, "#ffffff", alpha=0.0)
        _owl(b, x, foot, z, yaw, s, kinds[k], mantle=colour, solid=False, breast=4, hat="wig" if k % 2 else "wigs",
             g=_eyes(c, gazes[k]))
    # one more, on the end, who is not an owl at all
    px, pz = _round(3.5, 38.0)
    b.cyl([px, 58.0, pz], [5.0, 12.0, 5.0], BIRCH_D)
    b.rig("owls_pigeon", px, 64.0, pz, yaw=math.atan2(CX - px, CZ - pz))
    _span(b, px + 2.2, px + 2.4, 61.0, 62.6, pz - 1.6, pz + 1.6, CREAM)
    # the public, in their two galleries; the great ring of fireflies
    for k, side in ((-2.52, -1.0), (2.52, 1.0)):
        gx, gz = _round(k, 53.0)
        yaw = math.atan2(CX - gx, CZ - gz)
        f = Spot(b, gx, 66.0, gz, yaw)
        for r in range(3):
            f.box([0.0, r * 2.4 - 1.0, 4.0 - r * 4.0], [24.0, 2.0 + r * 0.02, 4.4], (HONEY, HONEY_L, "#d69a56")[r], studs=True)
        f.box([0.0, 1.4, 6.6], [24.6, 3.4, 0.7], NAVY_L)
        f.box([0.0, 3.3, 6.6], [25.2, 0.5, 1.2], GOLD, material="metal")
        for j in range(5):
            f.box([(j - 2) * 5.0, 1.3, 7.0], [2.6, 2.4, 0.2], GOLD_D, decal="owls_crest")
        f.box([0.0, -5.0, 0.0], [22.0, 6.4, 11.0], BARK_D)
        f.box([0.0, -14.0, -1.0], [14.0, 12.0, 8.0], BARK)
        f.box([0.0, -44.0, -2.0], [9.0, 50.0, 7.0], BARK_D, decal="owls_bark")
        b.rig("owls_public", gx, 66.0, gz, yaw=yaw, n=15, seed=1.0 if side < 0 else 7.0)
    b.rig("owls_fireflies", CX, 98.0, CZ, r=13.0, top=34.0)
    # the trees that hold the roof up, their boughs meeting over it
    crown = []
    for x, z, r, h in ((84.0, -61.0, 6.4, 128.0), (40.0, -27.0, 5.6, 112.0), (46.0, 47.0, 6.6, 112.0), (74.0, 66.0, 7.0, 126.0),
                       (108.0, 74.0, 6.4, 132.0)):
        _bark(b, rng, x, z, r, -60.0, h, n=9, tall=34.0)
        _roots(b, rng, x, z, r, 14.0, 5, 11.0, 14.0, 40.0)
        dx, dz = CX - x, CZ - z
        d = math.hypot(dx, dz)
        _limb(b, [(x, h - 26.0, z), (x + dx * 0.24, h - 8.0, z + dz * 0.24), (x + dx * 0.5, h + 1.0, z + dz * 0.5)], 5.0, 2.0,
              (BARK, BARK_L), decal="owls_bark")
        _limb(b, [(x, h - 18.0, z), (x - dx * 0.2, h + 2.0, z - dz * 0.2)], 4.4, 2.4, (BARK, BARK_L), decal="owls_bark")
        _leaves(b, rng, x + dx * 0.34, h + 4.0, z + dz * 0.34, 17.0, 8)
        _leaves(b, rng, x - dx * 0.2, h + 8.0, z - dz * 0.2, 21.0, 9)
        crown.append((x, h, z))
        b.rig("owls_banner", x + dx / d * (r + 0.8), h - 34.0, z + dz / d * (r + 0.8), yaw=math.atan2(dx, dz), w=7.0, h=26.0,
              k=len(crown))
    # the line: in by the north, round by the west, out by the south
    c.node(100.0, y, -42.0)
    for k in range(7):
        a = -math.pi / 2.0 - k * math.pi / 6.0
        legs = [gazes[int(round((a - math.pi / 12.0 * j) / SEVENTH)) % 7] for j in (0, 1, 2)]
        r = 23.0 if 0 < k < 6 else (29.0 if k == 0 else 28.6)
        c.node(CX + r * math.cos(a) + (3.0 if k == 6 else 0.0), y, CZ + r * math.sin(a), WALK, m=sorted(set(legs)))
    return gazes


def _perch(k: int) -> Tuple[float, float, float, float, float]:
    """Where the Chamber's ``k``-th owl has its eyes (x, y, z), its feet and
    its size.  The two at the back stand low, so that the Judge can be seen
    over their heads from anywhere in the wood."""
    if k == 0:
        return 138.0, 91.0, CZ, 18.0, 8.0
    way, r, foot, s = {1: (1.0, 38.0, 63.0, 1.6), 2: (2.12, 39.4, 60.0, 1.6), 3: (3.0, 39.0, 47.0, 1.5),
                       4: (4.0, 39.0, 49.0, 1.5), 5: (4.88, 39.4, 60.0, 1.6), 6: (6.0, 39.0, 63.0, 1.7)}[k]
    x, z = _round(way, r)
    return x, foot + 8.9 * s, z, foot, s


# ======================================== the Scales of Justice, the Judge
def _scales(c: Course, rng: random.Random) -> None:
    """The south terrace, and the Scales of Justice at the end of it: the
    gavel comes down on its block, and the pan you are standing in goes up to
    the Judge's shoulder, twelve mice having got into the other one."""
    b = c.b
    y = CY
    for k in range(3):
        _span(b, 97.0 + k * 4.0, 101.0 + k * 4.0, 60.2, y, 36.0, 40.0, (SILVER_L, SILVER)[k % 2], studs=True)
    for i in range(14):
        for j in range(2):
            _span(b, 92.0 + i * 4.0, 96.0 + i * 4.0, 60.2, y, 40.0 + j * 7.0, 47.0 + j * 7.0,
                  ("#b8cad8", SILVER_L, "#9fb4c6")[(i + j * 2) % 3], studs=True)
    _span(b, 93.0, 147.0, 56.0, 60.2, 41.0, 53.0, "#4a5a76")
    for x in (102.0, 136.0):
        _bark(b, rng, x, 47.0, 6.0, -60.0, 56.0, n=9, tall=30.0)
    for i in range(15):
        x = 92.8 + i * 3.88
        _span(b, x - 0.45, x + 0.45, y, y + 2.2, 53.0, 53.9, SILVER_D)
    _span(b, 92.2, 147.8, y + 2.2, y + 2.7, 52.8, 54.0, SILVER_L)
    for x in (94.0, 110.0, 126.0, 142.0):
        b.box([x, y + 4.4, 53.4], [0.5, 3.4, 0.5], GOLD_D, collide=False, material="metal")
        b.box([x, y + 6.8, 53.4], [1.5, 1.7, 1.5], "#fff0c0", collide=False, material="neon")
        b.box([x, y + 7.9, 53.4], [2.0, 0.5, 2.0], GOLD_D, collide=False, material="metal")
    # the exhibits, under glass: what the accused is accused of
    for x, text, k in ((99.0, "EXHIBIT A: A CRUMB", 0), (115.0, "EXHIBIT B: A BOOT", 1), (131.0, "EXHIBIT C: THE CHEESE", 2)):
        _span(b, x - 1.5, x + 1.5, y, y + 3.2, 49.8, 52.8, NAVY_L)
        _span(b, x - 1.8, x + 1.8, y + 3.2, y + 3.6, 49.5, 53.1, GOLD, material="metal")
        _span(b, x - 1.4, x + 1.4, y + 3.6, y + 6.4, 49.9, 52.7, "#dff6ff", material="glass", alpha=0.22)
        b.box([x, y + 1.7, 49.72], [2.7, 1.5, 0.12], CREAM, r=[0.0, math.pi, 0.0], collide=False,
              decal=sign_decal(text, CREAM, "#3a1c0c", 1.8))
        if k == 0:
            b.box([x, y + 3.9, 51.3], [0.5, 0.4, 0.5], "#ffd24a", collide=False)
        elif k == 1:
            for p, size, colour in (((0.0, 4.5, 0.0), (0.7, 1.7, 0.8), "#8e4a2c"), ((0.0, 3.9, -0.5), (0.7, 0.6, 1.6), "#8e4a2c"),
                                    ((0.0, 3.68, -0.5), (0.8, 0.16, 1.8), INK_)):
                b.box([x + p[0], y + p[1], 51.3 + p[2]], list(size), colour, collide=False)
        else:
            b.box([x, y + 4.3, 51.3], [1.9, 1.3, 1.5], "#ffc23a", collide=False)
            for dx, dy in ((-0.5, 4.5), (0.3, 4.1), (0.6, 4.7)):
                b.box([x + dx, y + dy, 50.53], [0.36, 0.36, 0.1], "#d8902a", collide=False)
    # the sounding block the gavel knocks on
    _span(b, 128.6, 135.0, y, y + 1.3, 40.6, 45.0, HONEY_D)
    _span(b, 129.4, 134.2, y + 1.3, y + 2.2, 41.2, 44.4, HONEY_L)
    # the scales: a column off the terrace's end, the beam over it (a rig, with
    # the pan the mice are in), and the pan that carries you
    _bark(b, rng, 152.0, 66.25, 6.0, -60.0, 30.0, n=9, tall=26.0)
    b.cyl([152.0, 32.0, 66.25], [10.0, 4.0, 10.0], SILVER_D)
    b.cyl([152.0, 65.0, 66.25], [4.4, 66.0, 4.4], SILVER_L)
    for yy in (35.0, 62.0, 96.0):
        b.cyl([152.0, yy, 66.25], [6.0, 1.6, 6.0], GOLD, collide=False, material="metal")
    pan = c.mover([(152.0, y, 44.0), (152.0, 71.0, 42.25), (152.0, 80.0, 44.0)], size=(7.6, 7.6), speed=8.0, dwell=1.7,
                  look="owls_pan", clock="hammer", c=[GOLD, GOLD_D, "#fff0c0", SCARLET], start=(145.4, y, 44.6), line=False)
    m = c.extra["machines"][pan]
    b.rig("owls_scales", 152.0, 101.0, 66.25, m=pan, arm=24.0, cyc=[m["period"], m["plan"][0][1], m["ph"]])
    b.rig("owls_gavel", 141.0, 85.0, 33.0, q=[131.8, y + 2.2, 42.8], cyc=[m["period"], m["plan"][0][1], m["ph"]])
    c.node(106.0, y, 45.0)
    c.node(124.0, y, 49.4)
    c.power(120.0, y, 43.0)
    c.node(144.8, y, 45.6)
    c.ride(pan)


def _judge(c: Course, rng: random.Random) -> None:
    """The Judge: an eagle owl ninety units high in scarlet and ermine and a
    full-bottomed wig, who has the moon behind them and has not been known to
    smile.  The wig's curls make a stair, up from the shoulder, round the back
    of the head and on to the crown, which is the finish."""
    b = c.b
    feather, feather_d = "#96664a", "#6e4632"
    # the bough they sit on
    _limb(b, [(158.0, 2.0, -92.0), (160.0, 9.0, -50.0), (160.0, 10.0, 0.0), (160.0, 9.0, 52.0), (168.0, 0.0, 92.0)], 19.0, 15.0,
          (BARK, BARK_L), decal="owls_bark")
    _leaves(b, rng, 158.0, 8.0, -98.0, 26.0, 12)
    _leaves(b, rng, 172.0, 4.0, 100.0, 24.0, 10)
    for side in (-1.0, 1.0):
        for k in range(3):
            z = CZ + side * 11.0 + (k - 1) * 4.6
            _span(b, 133.4, 146.0, 18.0, 21.4, z - 1.7, z + 1.7, "#d9a24e")
            b.box([131.8, 18.0, z], [4.6, 2.6, 2.2], "#2a262c", r=[0.0, 0.0, 0.5], collide=False)
    # the robe
    _span(b, 141.0, 174.0, 18.4, 46.0, -20.0, 28.0, SCARLET_D)
    _span(b, 139.4, 175.0, 46.0, 66.0, -19.0, 27.0, SCARLET)
    _span(b, 140.6, 173.0, 66.0, 77.0, -23.0, 27.9, SCARLET)
    for k in range(10):
        z = -18.0 + k * 4.9
        if abs(z - CZ) < 6.0:
            continue
        _span(b, 140.3 - 0.4 * (k % 2), 141.0, 18.8, 45.6, z - 1.1, z + 1.1, SCARLET, collide=False)
        _span(b, 138.7 - 0.3 * (k % 2), 139.4, 46.4, 65.6, z - 1.0, z + 1.0, "#e23a4a", collide=False)
    for y0, y1, x in ((18.4, 21.0, 140.0), (44.8, 47.2, 138.2)):
        _span(b, x, x + 1.0, y0, y1, -20.6, 28.6, GOLD, collide=False, material="metal")
    # ermine down the front, with its tails; the chain, its moon; the jabot
    _span(b, 137.6, 141.0, 18.6, 76.6, CZ - 4.6, CZ + 4.6, ERMINE, collide=False)
    for k in range(12):
        z = CZ + (2.2 if k % 2 else -2.2)
        _span(b, 137.4, 137.6, 23.0 + k * 3.5, 25.0 + k * 3.5, z - 0.4, z + 0.4, "#1c1a22", collide=False)
    for side in (-1.0, 1.0):
        for k in range(8):
            f = k / 7.0
            b.box([137.0, 77.0 - 11.0 * f ** 1.5, CZ + side * (18.0 - 14.6 * f)], [1.2, 2.5, 2.4], GOLD if k % 2 else GOLD_D,
                  r=[side * 0.5, 0.0, 0.0], collide=False, material="metal")
    b.cyl([136.2, 66.4, CZ], [8.8, 1.4, 8.8], GOLD, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    b.cyl([135.4, 66.4, CZ], [6.8, 0.6, 6.8], "#cfe6f2", r=[0.0, 0.0, math.pi / 2.0], collide=False, material="neon")
    b.cyl([135.2, 67.2, CZ + 1.5], [5.6, 0.6, 5.6], NAVY, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for k in range(4):
        _span(b, 136.6 - k * 0.35, 139.4 if k == 0 else 137.6, 77.2 - k * 2.3, 79.4 - k * 2.3, CZ - 5.0 + k * 0.8, CZ + 5.0 - k * 0.8,
              ERMINE if k % 2 else "#dfe5e8", collide=False)
    # the wings in their sleeves, and the shoulder the scales come up to
    for z0, z1 in ((-31.0, -23.0), (28.0, 36.0)):
        _span(b, 144.0, 170.0, 24.0, 78.6, z0, z1, SCARLET)
        for k in range(5):
            x = 146.4 + k * 5.2
            _span(b, x - 1.2, x + 1.2, 25.0, 77.0, z0 - 0.7 if z0 < 0 else z1, z0 if z0 < 0 else z1 + 0.7,
                  "#e23a4a" if k % 2 else SCARLET_D, collide=False)
        for yy in (30.0, 52.0):
            _span(b, 143.4, 170.6, yy, yy + 2.4, z0 - 0.9, z1 + 0.9, GOLD, collide=False, material="metal")
        for k in range(4):
            b.box([146.0 + k * 6.4, 19.0, (z0 + z1) / 2.0], [5.4, 14.0, 5.0], feather if k % 2 else feather_d, collide=False,
                  r=[0.0, 0.0, 0.08 * (k - 1.5)], decal="owls_vane")
    for k in range(4):
        _span(b, 142.0 + k * 7.0, 149.0 + k * 7.0, 78.6, 80.0, 28.0, 39.6, (ERMINE, "#e9edef")[k % 2], studs=True)
    _span(b, 143.0, 169.0, 77.4, 78.6, 36.0, 39.0, GOLD_D, collide=False, material="metal")
    _span(b, 143.0, 170.0, 78.6, 80.4, -31.6, -23.0, ERMINE)
    # the head, its face, its tufts
    _span(b, 139.0, 170.0, 77.0, 102.6, -16.0, 24.0, feather)
    f = Spot(b, 139.0, 77.0, CZ, -math.pi / 2.0)
    for side in (-1.0, 1.0):
        for w, h, d, z, colour in ((18.0, 21.0, 2.0, 0.9, feather_d), (15.4, 17.6, 1.8, 2.2, "#f0d8ac"),
                                   (12.4, 14.0, 1.4, 3.2, "#d8b07a"), (10.2, 10.4, 1.0, 3.9, "#3a221a")):
            f.box([side * (9.0 + (18.0 - w) * -0.12), 13.6 + (21.0 - h) * 0.05, z], [w, h, d], colour, rz=side * 0.09)
        for k in range(6):
            a = -0.9 + k * 0.42
            f.box([side * (9.0 + math.cos(a) * 9.6), 13.6 + math.sin(a) * 10.6, 1.7], [3.4, 1.2, 1.6], "#f8ecd0", rz=side * a)
    for w, h, d, yy, z in ((5.4, 8.4, 4.4, 10.2, 3.4), (4.2, 5.4, 4.0, 6.0, 4.6), (2.6, 3.6, 2.6, 3.0, 5.0)):
        f.box([0.0, yy, z], [w, h, d], "#2e2a2e")
    b.rig("owls_judge", 139.0, 77.0, CZ, yaw=-math.pi / 2.0, g=_eyes(c, c.court[0]))
    for side in (-1.0, 1.0):
        z = CZ + side * 16.4
        _span(b, 140.0, 147.6, 104.0, 109.0, z - 3.2, z + 3.2, feather)
        for k in range(3):
            b.box([143.4 - k * 1.2, 111.4 + k * 4.2, z + side * (0.9 + k * 1.1)], [6.2 - k * 1.5, 6.0, 5.2 - k * 1.3],
                  (feather_d, feather, "#f0d8ac")[k], r=[side * 0.22, 0.0, 0.16], collide=False, decal="owls_vane")
    # the wig: its top is the finish, its rolls hang either side
    _span(b, 137.4, 171.0, 102.6, 104.0, -18.6, 26.6, WIG, studs=True)
    for k in range(9):
        z = -16.4 + k * 5.0
        _curl(b, 134.4, 138.6, 99.4 - (0.5 if k % 2 else 0.0), 105.4 - (0.4 if k % 2 else 0.0), z - 2.3, z + 2.3, "x-")
    for r in range(6):
        for k in range(5):
            x = 141.6 + k * 6.4 + (r % 2) * 0.8
            yy = 98.0 - r * 5.4
            if r < 5 or k > 0:
                _curl(b, x - 3.0, x + 3.0, yy - 2.6, yy + 2.6, -22.6 + r * 0.12, -16.0, "z-")
            if r == 0:
                _curl(b, x - 3.0, x + 3.0, yy - 1.2, yy + 3.6, 24.0, 27.4, "z+")
    for r in range(5):
        for z0 in (-20.8, 25.0):
            yy = 97.0 - r * 5.4
            _curl(b, 135.4 + r * 0.1, 139.0, yy - 2.6, yy + 2.6, z0 - 1.4, z0 + 4.6, "x-")
    _span(b, 170.0, 171.4, 78.0, 102.6, -15.0, 23.0, WIG_D)
    for r in range(4):
        for k in range(6):
            z = -12.4 + k * 6.0
            if z > 0.0 and r < 3:
                continue
            _curl(b, 171.4, 175.4 - r * 0.2, 94.6 - r * 5.4, 99.6 - r * 5.4, z - 2.8, z + 2.8, "x+")
    # the way up: five of them big enough to stand on
    for x0, x1, z0, z1, top, faces in ((142.0, 150.0, 24.0, 32.8, 84.6, ("z+", "x-")), (152.0, 160.4, 24.0, 32.8, 89.2, ("z+", "x-")),
                                       (162.4, 170.8, 24.0, 32.8, 93.8, ("z+", "x+")), (171.4, 179.0, 14.6, 23.8, 98.2, ("x+", "z+")),
                                       (171.4, 179.0, 2.0, 11.4, 102.4, ("x+", "z-"))):
        low = 80.0 if x0 < 150.0 else top - 4.9
        _span(b, x0, x1, low, top, z0, z1, WIG, studs=True)
        _span(b, x0 - 0.12, x1 + 0.12, top - 1.4, top - 0.9, z0 - (0.12 if z0 < 20.0 else 0.0), z1 + 0.12, WIG_D, collide=False)
        for face in faces:
            out = {"x-": (-1.0, 0.0), "x+": (1.0, 0.0), "z-": (0.0, -1.0), "z+": (0.0, 1.0)}[face]
            turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
            wide = (z1 - z0) if out[0] else (x1 - x0)
            b.box([(x0 + x1) / 2.0 + out[0] * ((x1 - x0) / 2.0 + 0.08), (low + top - 1.4) / 2.0,
                   (z0 + z1) / 2.0 + out[1] * ((z1 - z0) / 2.0 + 0.08)], [wide - 0.6, top - 1.4 - low - 0.1, 0.2], WIG,
                  r=[0.0, turn, 0.0], collide=False, decal="owls_curl")
    c.node(153.0, 80.0, 36.6)
    c.node(154.0, 80.0, 35.0, JUMP)
    c.node(146.2, 84.6, 29.0, JUMP)
    c.node(156.2, 89.2, 28.8, JUMP)
    c.node(166.6, 93.8, 28.0, JUMP)
    c.node(175.0, 98.2, 19.4, JUMP)
    c.node(175.0, 102.4, 7.4)
    c.node(166.0, 104.0, 6.0)
    c.checkpoint(153.0, 104.0, CZ, "the crown", yaw=math.pi / 2.0, r=7.0, finish=True)
    c.node(153.5, 104.0, CZ)
    _crown(b)
    # and the crown itself, round the front of the wig
    for k in range(9):
        z = -16.4 + k * 5.0
        tall = 7.0 if k == 4 else (5.2 if k % 2 == 0 else 3.4)
        _span(b, 137.6, 138.9, 104.0, 104.0 + tall, z - 0.8, z + 0.8, GOLD, material="metal")
        b.box([138.2, 104.6 + tall, z], [1.7, 1.7, 1.7], ("#eaf6ff", "#ff5a6a", "#7affe0")[k % 3] if tall > 4.0 else GOLD_D,
              r=[0.0, 0.0, math.pi / 4.0], collide=False, material="neon" if tall > 4.0 else "metal")
    _span(b, 137.5, 139.0, 104.0, 105.8, -18.4, 26.4, GOLD, material="metal")


def _crown(b: ArenaArea) -> None:
    """The top of the Judge's head, where the race is over: a carpet between
    rolls of wig to sit on, a podium, a board to say how it went, and two mice
    with trumpets."""
    y = 104.0
    for z0, z1, h, inner in ((-18.5, -14.7, 2.7, 0), (-14.7, -11.0, 1.3, 1), (19.0, 22.7, 1.3, 1), (22.7, 26.5, 2.7, 0)):
        for k in range(4):
            x0 = 149.6 + k * 5.1
            _span(b, x0, x0 + 5.1, y, y + h - (0.12 if k % 2 else 0.0), z0, z1, WIG if (k + inner) % 2 else WIG_D, studs=True)
        b.box([149.52, y + h / 2.0, (z0 + z1) / 2.0], [z1 - z0 - 0.3, h - 0.3, 0.12], WIG, r=[0.0, -math.pi / 2.0, 0.0],
              collide=False, decal="owls_curl")
    _span(b, 142.0, 171.0, y, y + 0.08, 0.6, 7.4, SCARLET, collide=False)
    for z in (0.3, 7.7):
        _span(b, 142.0, 171.0, y, y + 0.1, z - 0.3, z + 0.3, GOLD, collide=False, material="metal")
    for k, (x, h, n) in enumerate(((159.0, 2.2, "1"), (155.2, 1.5, "2"), (162.8, 1.0, "3"))):
        _span(b, x - 1.9, x + 1.9, y, y + h, 12.4, 16.2, (GOLD, SILVER, "#c8793a")[k], studs=True, material="metal")
        b.box([x, y + h / 2.0, 12.32], [2.4, h - 0.1, 0.12], NAVY, r=[0.0, math.pi, 0.0], collide=False,
              decal=sign_decal(n, NAVY, CREAM, 2.4 / max(0.5, h - 0.1)))
    _span(b, 144.0, 144.9, 112.8, 117.2, -9.4, 17.4, SCARLET_D)
    _span(b, 143.8, 145.1, 117.2, 117.9, -10.0, 18.0, GOLD, material="metal")
    letters(b, 144.9, 115.0, CZ, "CASE DISMISSED", 2.3, SCARLET_D, GOLD, facing="x+", pitch=1.84)
    for z in (-9.0, 17.0):
        b.box([144.4, 113.4, z + (-1.2 if z < 0 else 1.2)], [0.5, 0.5, 5.0], GOLD_D, collide=False, material="metal")
    for z in (-3.6, 11.6):
        b.rig("owls_herald", 138.3, 105.8, z, yaw=math.pi / 2.0, side=1.0 if z > 0 else -1.0)
    b.rig("owls_motes", 156.0, 110.0, CZ, w=34.0, h=10.0, n=22, warm=1)


def _curl(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, face: str) -> None:
    """One roll of the wig, its end coiled on the ``face`` it shows."""
    _span(b, x0, x1, y0, y1, z0, z1, WIG)
    out = {"x-": (-1.0, 0.0), "x+": (1.0, 0.0), "z-": (0.0, -1.0), "z+": (0.0, 1.0)}[face]
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
    wide = (z1 - z0) if out[0] else (x1 - x0)
    b.box([(x0 + x1) / 2.0 + out[0] * ((x1 - x0) / 2.0 + 0.08), (y0 + y1) / 2.0, (z0 + z1) / 2.0 + out[1] * ((z1 - z0) / 2.0 + 0.08)],
          [wide - 0.3, y1 - y0 - 0.3, 0.2], WIG, r=[0.0, turn, 0.0], collide=False, decal="owls_curl")


# ================================================ the wood, the sky, the clock
def _clock_tree(b: ArenaArea, rng: random.Random) -> None:
    """The Clock Tree, across the mist from the First Bench: the hours, a dial
    for the moon, a pendulum in the hollow of the trunk and somebody who comes
    out of the little door and says what time it is, which is always *who*."""
    x, z, r, yaw = -62.0, -14.0, 9.6, -0.42
    _bark(b, rng, x, z, r, -60.0, 96.0, n=13, tall=30.0)
    _roots(b, rng, x, z, r, 4.0, 7, 16.0, 20.0, 40.0)
    f = Spot(b, x, 0.0, z, yaw)
    f.box([0.0, 47.0, r * 0.92], [8.4, 26.0, 1.6], "#14100e")
    for side in (-1.0, 1.0):
        f.box([side * 4.8, 47.0, r * 0.98], [1.4, 28.0, 2.2], GOLD_D, material="metal")
        f.box([side * 6.0, 71.0, r * 0.92], [2.0, 22.0, 2.0], HONEY_D)
    f.box([0.0, 60.8, r * 1.0], [13.4, 1.6, 3.4], GOLD, material="metal")
    f.box([0.0, 83.4, r * 0.95], [15.0, 2.0, 4.4], HONEY_D)
    f.box([0.0, 85.2, r * 0.9], [17.0, 1.6, 5.4], HONEY)
    for side in (-1.0, 1.0):
        f.box([side * 4.4, 89.4, r * 0.9], [10.6, 1.4, 6.0], SCARLET, rz=side * -0.55)
    f.box([0.0, 87.4, r * 0.86], [5.4, 3.6, 2.0], HONEY_L)
    fx, fy, fz = f.at(0.0, 71.0, r * 1.02)
    b.rig("owls_clock", fx, fy, fz, yaw=yaw, r=5.4)
    for k in range(5):
        a = yaw + math.pi + (k - 2) * 0.8
        _limb(b, [(x, 76.0 + k * 3.0, z), (x + math.sin(a) * 12.0, 88.0 + k * 3.0, z + math.cos(a) * 12.0),
                  (x + math.sin(a) * 24.0, 96.0 + k * 3.0, z + math.cos(a) * 24.0)], 5.0, 2.0, (BARK, BARK_L), decal="owls_bark")
        _leaves(b, rng, x + math.sin(a) * 22.0, 101.0 + k * 3.0, z + math.cos(a) * 22.0, 14.0, 6)
    _leaves(b, rng, x, 104.0, z, 16.0, 7)


def _wood(b: ArenaArea, rng: random.Random) -> None:
    """The wood going on for ever: trunks and trunks behind them, darker and
    bluer the further off, mist round their feet and eyes among them -- and
    over it the stars, an owl of stars, and the moon, right behind the Judge."""
    b.rig("ss_cloudsea", 0.0, -30.0, 0.0, w=1000.0, d=940.0, n=84, wind=[1.0, 0.5], colour="#5fb4bc", shade="#2c7c8c", size=1.5)
    b.rig("ss_cloudsea", 0.0, -56.0, 0.0, w=1000.0, d=940.0, n=50, wind=[0.6, 0.3], colour="#3a929e", shade="#1e6274", size=1.9)
    eyes = []
    placed = 0
    for k in range(400):
        if placed >= 58:
            break
        a = rng.uniform(0.0, math.tau)
        d = 215.0 + 300.0 * rng.random() ** 0.8
        x, z = math.cos(a) * d * 1.12, math.sin(a) * d
        if abs(x) < 214.0 and abs(z) < 172.0:
            continue
        if x > 150.0 and abs(z + 0.22 * (x - 150.0)) < 74.0 + (x - 150.0) * 0.26:
            continue                                   # (nothing in front of the moon)
        placed += 1
        far = min(1.0, (d - 215.0) / 300.0)
        w = rng.uniform(13.0, 26.0) * (1.0 + far * 0.3)
        top = rng.uniform(110.0, 210.0)
        tint = [DEEP[2], DEEP[1], DEEP[0]][k % 3] if far < 0.5 else ("#1f6474", "#23707e")[k % 2]
        b.box([x, (top - 70.0) / 2.0, z], [w, top + 70.0, w * 0.7], tint, r=[0.0, rng.uniform(0.05, 1.4), 0.0], collide=False,
              decal="owls_bark")
        b.box([x, (top - 74.0) / 2.0, z], [w * 0.72, top + 62.0, w * 1.02], _tint(tint, -0.12), r=[0.0, rng.uniform(0.05, 1.4), 0.0],
              collide=False)
        for j in range(3):
            e = rng.uniform(0.0, math.tau)
            _limb(b, [(x, top * rng.uniform(0.5, 0.8), z), (x + math.sin(e) * 26.0, top * rng.uniform(0.85, 1.0), z + math.cos(e) * 26.0)],
                  w * 0.34, w * 0.16, (tint,))
        for j in range(5):
            e, q = rng.uniform(0.0, math.tau), rng.uniform(0.0, 30.0)
            s = rng.uniform(24.0, 44.0)
            _over(b.box([x + math.sin(e) * q, top * rng.uniform(0.86, 1.06), z + math.cos(e) * q], [s, s * 0.4, s * rng.uniform(0.8, 1.2)],
                        ("#1f7078", "#23808a", "#1a5f6c")[(j + k) % 3], r=[0.0, rng.uniform(0.05, 1.4), 0.0], collide=False,
                        decal="owls_leaves"))
        if placed % 3 == 0:
            n = math.hypot(x, z)
            eyes.append(b.at(x - x / n * w * 0.75, rng.uniform(14.0, 96.0), z - z / n * w * 0.75) + [rng.uniform(0.8, 1.8)])
    for x, y, z, s in ((-150.0, 64.0, 10.0, 0.8), (-104.0, 40.0, -60.0, 0.9), (-40.0, 30.0, -96.0, 0.7), (60.0, 34.0, 112.0, 0.9)):
        eyes.append(b.at(x, y, z) + [s])
    b.rig("owls_dark", 0.0, 50.0, 0.0, at=eyes)
    # what those last four are in: thickets, off to the side of everything
    for x, y, z in ((-150.0, 60.0, 4.0), (-104.0, 36.0, -68.0), (-40.0, 26.0, -104.0), (60.0, 30.0, 120.0)):
        _bark(b, rng, x, z, 5.4, -60.0, y + 34.0, n=8, tall=26.0)
        _leaves(b, rng, x, y - 8.0, z, 11.0, 5)
        _leaves(b, rng, x, y + 36.0, z, 17.0, 8)
    b.rig("owls_moon", 520.0, 196.0, -84.0, yaw=-math.pi / 2.0 + 0.08, r=92.0)
    b.rig("owls_stars", 0.0, 60.0, 0.0, n=120, r=600.0, owl_p=[330.0, 330.0, -430.0])
    b.rig("owls_bats", 40.0, 118.0, -30.0, r=70.0, n=8)
    b.rig("owls_bats", -90.0, 86.0, 30.0, r=46.0, n=5)
    b.rig("owls_puffs", 0.0, 0.0, 0.0)


def _full_moon(c: Course) -> None:
    """The leaves that come down while the moon is full, one over every patch
    of ground the owls' gazes leave alone then."""
    rows = []
    for m in c.extra["machines"]:
        for x0, x1, z0, z1 in m.get("leaves") or ():
            y = m["y0"] + {"owls_gaze": 4.0, "owls_wedge": 3.0, "owls_lamp": 2.0}[m["k"]]
            row = [round((x0 + x1) / 2.0, 2), y, round((z0 + z1) / 2.0, 2), round(x1 - x0, 2), round(z1 - z0, 2)]
            if all(math.dist(row[:3], other[:3]) > 1.0 for other in rows):
                rows.append(row)
    c.b.rig("owls_leaves", 0.0, 50.0, 0.0, at=rows)
    c.machine("owls_record", look="owls_record")


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(1212)
    b.void = True
    b.kill_y = -60.0
    c = Course(b, THEME)
    _gate(c, rng)
    _cells(c, rng)
    _bench(c, rng)
    _doorstep(c, rng)
    _tree(c, rng)
    _bough(c, rng)
    _library(c, rng)
    _webs(c, rng)
    _pool(c, rng)
    _windfall(c, rng)
    c.court = _chamber(c, rng)
    _scales(c, rng)
    _judge(c, rng)
    _clock_tree(b, rng)
    _wood(b, rng)
    _full_moon(c)
    # from the gate, from under the bench, up the bough, over the pool, and
    # the Judge from the floor and from the side
    b.camera(-178.0, 46.0, 34.0, -60.0, 34.0, 70.0)
    b.camera(-96.0, 34.0, 50.0, -56.0, 30.0, 96.0)
    b.camera(-34.0, 74.0, 6.0, 20.0, 52.0, 10.0)
    b.camera(6.0, 84.0, -130.0, 60.0, 56.0, -90.0)
    b.camera(56.0, 84.0, -44.0, 128.0, 74.0, 10.0)
    b.camera(98.0, 116.0, 66.0, 158.0, 92.0, 4.0)
    for name, x, z in (("the Root Gate", -157.0, 72.0), ("the Cells", -116.0, 72.0), ("the First Bench", -62.0, 72.0),
                       ("the Hollow Tree", TX, TZ), ("the Great Bough", 9.0, 42.0), ("the falling feathers", 9.0, 13.0),
                       ("the Library of Pellets", 9.0, -42.0), ("the Weaver's webs", 50.0, -56.0), ("the Moon Pool", PX, PZ),
                       ("the Windfall", 112.0, -86.0), ("the Grand Chamber", CX, CZ), ("the Scales of Justice", 140.0, 47.0),
                       ("the Judge", 156.0, CZ), ("the Clock Tree", -62.0, -14.0)):
        b.landmark(x, z, name)
    c.done(fall_y=2.0, twist="full_moon", twist_every=[36.0, 50.0], twist_for=18.0, warn=3.0, round_seconds=240.0,
           accent="#ffb52a", twist_rates={"beat": 1.65},
           twist_text={"warn": "THE CLOUDS ARE PARTING", "warnSub": "Something round and bright is coming out...",
                       "on": "FULL MOON!", "onSub": "Every eye opens twice as often -- get under a glowing leaf",
                       "off": "The moon goes back behind its shadow", "colour": "#dff4ff", "chip": "FULL MOON"})
