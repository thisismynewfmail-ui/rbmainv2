"""The Great Loom: every morning the sunrise is woven on a loom the size of a
cathedral, high over a sea of raw wool, and this morning the race runs across
it while it is still being made.

Threads of last night's sky come in from the west horizon on a wall of
bobbins and go over the back beam into the loom.  Ten harps lift and drop
them, a shuttle as big as a ferry flies through between the two hands of the
Weaver (nobody has ever seen the rest), the beater packs the line down, and
what comes off the front beam in the east is the morning: it rolls out over
the clouds, band after band, to where the sun is coming up.

One red thread runs the whole way, from the bobbin the race sets off beside
to the bow on the last stitch.  It is labelled YOU.  Follow it; it is quick
underfoot wherever it lies on the floor.

The race goes round the works the way the wool does.  Spools stand on their
ends in the yard; the Spinning Wheel picks racers up on its treads and sets
them down at the Mother-of-All; the dye house has a lake of indigo to cross
on bobbing balls of yarn and a kettle that blows its lid; a bolt of wet silk
is the way down to the creel.  Then the loom itself, end to end: the warp,
the heddles (they rise in a wave: run with it), the shuttle, the beater
(which will throw you up the cloth if you let it), and the cloth, where a
kitten is playing.  Over the edge is the needle forest and a sewing machine
that has not been switched off; buttons slide home along their threads to the
pattern room in the top of the loom, where the punched cards run under your
feet; and the last of it is straight up the Tapestry to the Weaver's own
balcony, in time to see what you ran across come up.

The twist: **DOUBLE TIME** -- the Weaver throws the lever, everything runs
half as fast again, and golden shuttles shoot across the floors.

         z-
   sewing machine ---- needle's eye ----+            (all of it over the wool)
     | the hem                          tomato
     buttons \\                             \\
              \\       north hand            \\
   creel ==== warp == heddles == SHUTTLE == beater == cloth ===> sunrise
     ||   \\   (pattern room above,         |   |    kitten
   silk    \\   treadle room below)     south hand
     ||     tapestry and balcony on top
   dye house -- Mother-of-All -- WHEEL -- spool yard -- start -- the fleece
         z+

    start (130,14,98) -> spools -> the wheel -> CP1 (-38,56.5,98) the Mother-of-All
    the indigo -> the kettle -> CP2 (-114,70.5,101) the drying loft -> the silk
    CP3 (-114,50,0) the creel -> warp -> heddles -> CP4 (22.6,50,0) the shed
    shuttle -> beater -> cloth -> CP5 (94.5,50,-36) the front beam
    tomato -> needle's eye -> pins -> sewing machine -> CP6 (96,60,-94) the hem
    buttons -> CP7 (-4,90,-50) the pattern room -> cards -> tapestry -> FINISH (-8,126,0)
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, letters, sign_decal
from .common import DECK_T, JUMP, PAD, WALK, Course

HALF = (176.0, 128.0)
SKY = {"top": "#8a94f0", "horizon": "#ffc49a", "sun": [0.80, 0.56, 0.16], "clouds": 0.40, "tint": "#ffe8cc"}
AMBIENT = "#f0d6cc"
GROUND = "#e8b8a0"
FOG = 1200.0

# ------------------------------------------------------------------- palette
LINEN = "#f6ead0"
LINEN_D = "#e2cda2"
WALNUT = "#8a5230"
WALNUT_D = "#5e3520"
WALNUT_L = "#a9693c"
BEECH = "#dda55f"
BEECH_L = "#eebf7c"
BRASS = "#eabc42"
BRASS_D = "#b98a28"
IRON = "#4a4a58"
STEEL = "#ccd4e0"
COPPER = "#d8773e"
MADDER = "#e0322c"
MADDER_D = "#a81f22"
INDIGO = "#2f49c4"
INDIGO_D = "#1f2f8a"
WELD = "#ffd22e"
SAFFRON = "#ffa826"
ROSE = "#ff5f86"
VIOLET = "#8a48c0"
TEAL = "#1fb5a6"
LEAF = "#4fc24a"
LEAF_D = "#2f8f3c"
RED_THREAD = "#ff2a2a"
WOOL = "#fff3e4"
WOOL_D = "#f3cfc0"
# the morning's bands, from the middle of the cloth out to its edges
DAWN = ("#fff2b4", "#ffd84a", "#ffb62e", "#ff9238", "#ff6e50", "#f54c6c", "#cc3c8c", "#9440ae", "#5c4ac8", "#3450c0")

LY = 50.0            # the warp, the banks of the shuttle's alley and the cloth
FY = 56.5            # the Mother-of-All and the dye house floor
LOFT = 70.5          # its drying loft
PR = 90.0            # the pattern room's floor
TOP = 126.0          # the balcony
PIT = 16.0           # the treadle room, under the loom
SPLIT = 34.0         # how far out the loom's posts stand
HUB = (-8.0, 34.0, 98.0)          # the spinning wheel's axle
WHEEL_R = 26.0
SPOKES = 12
HARPS = (-32.0, 20.0, 10)         # the heddles: from x, to x, how many

THEME = {
    "deck": BEECH, "trim": MADDER, "under": WALNUT_D, "post": WALNUT, "stone_a": LINEN, "stone_b": SAFFRON,
    "rail": BRASS, "arch": MADDER, "finish": SAFFRON, "glow": "#fff0b8", "pad": ROSE, "boost": RED_THREAD,
    "belt": "#c86a4a", "roller": BRASS, "hub": BRASS_D, "start": LINEN, "gate": SAFFRON, "look": "loom",
    "ring": BRASS, "grate": BRASS, "bumper": ROSE,
}


def dawn(u: float) -> str:
    """The colour of the morning ``u`` of the way out from its middle."""
    return DAWN[max(0, min(len(DAWN) - 1, int(abs(u) * len(DAWN))))]


# ================================================================== helpers
def _bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw) -> Dict:
    """A box by its sides."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def _paint(part: Dict[str, Any], decal: str, whole: bool = True) -> Dict[str, Any]:
    """Prints one of this course's patterns on a part, all round it."""
    part["dec"] = decal
    if whole:
        part["dw"] = 1
    return part


def _planks(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, along: str = "x", w: float = 3.4,
            tones: Sequence[str] = (BEECH, BEECH_L, "#d2974f"), t: float = DECK_T, seed: int = 0) -> None:
    """A floor of planks, their tops at ``y``: laid along ``along``, each its
    own tone, a dark joint between them."""
    across = (z1 - z0) if along == "x" else (x1 - x0)
    n = max(1, int(round(across / w)))
    each = across / n
    for k in range(n):
        tone = tones[(k * 7 + seed * 3 + k // 2) % len(tones)]
        if along == "x":
            a = z0 + k * each
            _bx(b, x0, x1, y - t, y, a + 0.05, a + each - 0.05, tone, studs=True)
        else:
            a = x0 + k * each
            _bx(b, a + 0.05, a + each - 0.05, y - t, y, z0, z1, tone, studs=True)
    _bx(b, x0 + 0.02, x1 - 0.02, y - t - 0.5, y - 0.24, z0 + 0.02, z1 - 0.02, WALNUT_D, collide=False)


def _stitch(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, colour: str = MADDER,
            step: float = 2.6, long: float = 1.5, w: float = 0.34) -> None:
    """A running stitch along a floor (or, with ``y`` a ledge's, its edge)."""
    length = math.hypot(x1 - x0, z1 - z0)
    n = max(1, int(length / step))
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    for k in range(n):
        f = (k + 0.5) / n
        size = [long, 0.1, w] if along_x else [w, 0.1, long]
        b.box([x0 + (x1 - x0) * f, y + 0.05, z0 + (z1 - z0) * f], size, colour, collide=False)


def _hem(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str = MADDER, inset: float = 1.0,
         skip: Sequence[str] = ()) -> None:
    """A running stitch all round a floor, ``inset`` in from its edges."""
    i = inset
    if "z0" not in skip:
        _stitch(b, x0 + i, z0 + i, x1 - i, z0 + i, y, colour)
    if "z1" not in skip:
        _stitch(b, x0 + i, z1 - i, x1 - i, z1 - i, y, colour)
    if "x0" not in skip:
        _stitch(b, x0 + i, z0 + i + 1.4, x0 + i, z1 - i - 1.4, y, colour)
    if "x1" not in skip:
        _stitch(b, x1 - i, z0 + i + 1.4, x1 - i, z1 - i - 1.4, y, colour)


def _fringe(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, colours: Sequence[str] = DAWN[1:6],
            drop: float = 2.6, step: float = 1.1) -> None:
    """A fringe hanging off an edge, a tassel at a time."""
    length = math.hypot(x1 - x0, z1 - z0)
    n = max(1, int(length / step))
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    for k in range(n):
        f = (k + 0.5) / n
        d = drop * (0.8 + 0.2 * ((k * 5) % 3))
        b.box([x0 + (x1 - x0) * f, y - d / 2.0, z0 + (z1 - z0) * f],
              [step * 0.62, d, 0.3] if along_x else [0.3, d, step * 0.62], colours[k % len(colours)], collide=False)


def _post(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float = 8.0, straps: Sequence[float] = (),
          colour: str = WALNUT, cap: bool = False) -> None:
    """One of the loom's great timbers: a grooved post with iron straps round
    it where something is bolted on, and a carved finial if it ends in the
    open."""
    _bx(b, x - w / 2, x + w / 2, y0, y1, z - w / 2, z + w / 2, colour)
    g = w * 0.2
    for s in (-1.0, 1.0):
        # two grooves let into every face, a shade darker
        for u in (-g, g):
            b.box([x + u, (y0 + y1) / 2.0, z + s * (w / 2 + 0.03)], [0.5, y1 - y0 - 1.0, 0.06], WALNUT_D, collide=False)
            b.box([x + s * (w / 2 + 0.03), (y0 + y1) / 2.0, z + u], [0.06, y1 - y0 - 1.0, 0.5], WALNUT_D, collide=False)
    for y in straps:
        b.box([x, y, z], [w + 0.7, 1.5, w + 0.7], IRON, collide=False, material="metal")
        for s in (-1.0, 1.0):
            for u in (-w * 0.32, w * 0.32):
                b.box([x + u, y, z + s * (w / 2 + 0.45)], [0.7, 0.7, 0.3], BRASS, collide=False, material="metal")
                b.box([x + s * (w / 2 + 0.45), y, z + u], [0.3, 0.7, 0.7], BRASS, collide=False, material="metal")
    if cap:
        b.box([x, y1 + 0.6, z], [w + 1.6, 1.2, w + 1.6], WALNUT_L)
        b.box([x, y1 + 1.9, z], [w * 0.7, 1.4, w * 0.7], BRASS, material="metal")
        b.cyl([x, y1 + 4.0, z], [w * 0.62, 2.8, w * 0.62], MADDER)
        b.cyl([x, y1 + 5.7, z], [w * 0.3, 0.8, w * 0.3], BRASS, collide=False, material="metal")


def _brace(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float = 2.2, colour: str = WALNUT_L) -> None:
    """A knee brace from ``p`` to ``q``, both in one upright plane.  (Look
    only: they are all well over anybody's head.)"""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    n = math.sqrt(dx * dx + dy * dy + dz * dz)
    mid = [(p[i] + q[i]) / 2.0 for i in range(3)]
    if abs(dx) >= abs(dz):
        b.box(mid, [w, n, w], colour, r=[0.0, 0.0, math.atan2(-dx, dy)], collide=False)
    else:
        b.box(mid, [w, n, w], colour, r=[math.atan2(dz, dy), 0.0, 0.0], collide=False)


def _cord(b: ArenaArea, p: Sequence[float], q: Sequence[float], w: float, colour: str, **kw) -> None:
    """A taut thread from ``p`` to ``q``, any way it likes."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    flat = math.hypot(dx, dz)
    n = math.hypot(flat, dy)
    if n < 0.05:
        return
    b.box([(p[i] + q[i]) / 2.0 for i in range(3)], [w, w, n], colour, r=[-math.atan2(dy, flat), math.atan2(dx, dz), 0.0],
          collide=False, **kw)


def _spool(b: ArenaArea, x: float, y: float, z: float, r: float, h: float, colour: str, dark: Optional[str] = None,
           wood: str = BEECH_L, studs: bool = True, seed: int = 0) -> None:
    """A spool standing on its end, the top of it at ``y`` and ``h`` tall: two
    turned flanges, the thread wound between them in ridges, the bore."""
    t = 1.2
    b.cyl([x, y - t / 2.0, z], [r * 2.0, t, r * 2.0], wood, studs=studs)
    b.cyl([x, y - t - 0.35, z], [r * 1.86, 0.7, r * 1.86], WALNUT_L)
    b.cyl([x, y - h + t / 2.0, z], [r * 2.0, t, r * 2.0], wood)
    core = h - 2.0 * t
    b.cyl([x, y - h / 2.0, z], [r * 1.56, core, r * 1.56], colour)
    dark = dark or colour
    n = max(2, int(core / 1.7))
    for k in range(n):
        yy = y - h + t + (k + 0.5) * core / n
        rr = r * (1.64 + 0.07 * math.sin(math.pi * (k + 0.5) / n) + 0.02 * ((k + seed) % 2))
        b.cyl([x, yy, z], [rr, core / n * 0.62, rr], dark if (k + seed) % 2 else colour)
    # the bore, and the maker's ring round it
    b.cyl([x, y + 0.03, z], [r * 0.72, 0.06, r * 0.72], WALNUT_L, collide=False)
    b.cyl([x, y + 0.05, z], [r * 0.46, 0.08, r * 0.46], "#3a2418", collide=False)


def _lying(b: ArenaArea, x: float, y: float, z: float, r: float, length: float, colour: str, axis: str = "z",
           wood: str = BEECH_L, solid: bool = True) -> None:
    """A spool lying on its side: ``y`` its middle, ``axis`` the way it lies."""
    rot = [math.pi / 2.0, 0.0, 0.0] if axis == "z" else [0.0, 0.0, math.pi / 2.0]
    ax, az = (0.0, 1.0) if axis == "z" else (1.0, 0.0)
    b.cyl([x, y, z], [r * 1.5, length - 1.0, r * 1.5], colour, r=rot, collide=False)
    for s in (-1.0, 1.0):
        off = s * (length / 2.0 - 0.5)
        b.cyl([x + ax * off, y, z + az * off], [r * 2.0, 1.0, r * 2.0], wood, r=rot, collide=False)
        off = s * (length / 2.0 + 0.04)
        b.cyl([x + ax * off, y, z + az * off], [r * 0.6, 0.1, r * 0.6], "#3a2418", r=rot, collide=False)
    if solid:
        side = r * 1.5
        b.box([x, y, z], [side if axis == "z" else length, side, length if axis == "z" else side], colour)


def _ball(b: ArenaArea, x: float, y: float, z: float, r: float, colour: str, dark: str, seed: int = 0,
          solid: bool = True) -> None:
    """A ball of yarn: the ball, and turns of yarn laid round it every way."""
    b.sphere([x, y, z], [r * 2.0, r * 2.0, r * 2.0], colour, collide=solid)
    turns = ((0.3, 0.0, 0.2), (1.2, 0.5, 0.0), (0.9, 1.7, 0.6), (-0.7, 0.9, 1.1), (1.5, 2.4, 0.3))
    for k, (rx, ry, rz) in enumerate(turns):
        d = r * (2.06 + 0.012 * k)
        b.add("torus", [x, y, z], [d, r * 0.5, d], dark if k % 2 else colour,
              r=[rx + seed * 0.7, ry + seed, rz], collide=False)


def _rail(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, colour: str = MADDER, h: float = 2.6) -> None:
    """A balustrade along an edge: turned spindles under a rail that stops
    you (jump it, if you must)."""
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    (xa, xe), (za, ze) = sorted((x0, x1)), sorted((z0, z1))
    if along_x:
        _bx(b, xa, xe, y + h - 0.5, y + h, za - 0.28, za + 0.28, colour)
    else:
        _bx(b, xa - 0.28, xa + 0.28, y + h - 0.5, y + h, za, ze, colour)
    length = (xe - xa) if along_x else (ze - za)
    n = max(2, int(length / 2.0) + 1)
    for k in range(n):
        f = k / (n - 1.0)
        x, z = xa + (xe - xa) * f, za + (ze - za) * f
        if k % 4 == 0 or k == n - 1:
            _bx(b, x - 0.42, x + 0.42, y, y + h + 0.5, z - 0.42, z + 0.42, colour)
            b.box([x, y + h + 0.8, z], [0.6, 0.6, 0.6], BRASS, collide=False)
        else:
            b.box([x, y + (h - 0.5) / 2.0, z], [0.26, h - 0.5, 0.26], LINEN, collide=False)
            b.box([x, y + (h - 0.5) * 0.5, z], [0.5, 0.5, 0.5], colour, collide=False)


def _sign(b: ArenaArea, x: float, y: float, z: float, text: str, w: float, h: float, facing: str,
          back: str = LINEN, ink: str = MADDER_D, frame: str = WALNUT, post: float = 0.0) -> None:
    """A painted board, framed; on a post of ``post`` if it stands."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    b.box([x, y, z], [w + 0.8, h + 0.8, 0.4], frame, r=[0.0, turn, 0.0], collide=post > 0.0)
    b.box([x + ox * 0.26, y, z + oz * 0.26], [w, h, 0.16], back, r=[0.0, turn, 0.0], collide=post > 0.0,
          decal=sign_decal(text, back, ink, w / h))
    if post:
        b.box([x - ox * 0.5, y - h / 2.0 - 0.4 - post / 2.0 + (h + 0.8) / 2.0, z - oz * 0.5],
              [0.7, post + h + 0.8, 0.7], frame)


def _lamp(b: ArenaArea, x: float, y: float, z: float, drop: float, colour: str = "#ffe08a", s: float = 1.0) -> None:
    """A lantern hanging ``drop`` under ``y`` on its cord: a glass bobbin with
    a light in it."""
    b.box([x, y - drop / 2.0, z], [0.18, drop, 0.18], WALNUT_D, collide=False)
    top = y - drop
    b.cyl([x, top - 0.2 * s, z], [2.2 * s, 0.4 * s, 2.2 * s], BRASS, collide=False, material="metal")
    b.cyl([x, top - 1.4 * s, z], [1.7 * s, 2.0 * s, 1.7 * s], colour, collide=False, material="neon")
    b.cyl([x, top - 2.6 * s, z], [2.2 * s, 0.4 * s, 2.2 * s], BRASS, collide=False, material="metal")


def _wall(b: ArenaArea, axis: str, at: float, u0: float, u1: float, y0: float, y1: float, t: float, colour: str,
          holes: Sequence[Sequence[float]] = (), **kw) -> None:
    """A wall across ``axis`` ("x": its faces look along x and ``u`` is z), its
    middle at ``at`` and ``t`` thick, with ``holes`` ``(u0, u1, y0, y1)`` left
    out of it: as few bricks as that takes."""
    edges = sorted({u0, u1} | {max(u0, min(u1, u)) for h in holes for u in h[:2]})
    rows: List[List[float]] = []
    for a, e in zip(edges, edges[1:]):
        if e - a < 1e-6:
            continue
        mid, v = (a + e) / 2.0, y0
        for h in sorted((h for h in holes if h[0] < mid < h[1]), key=lambda h: h[2]) + [(0, 0, y1, y1)]:
            if h[2] - v > 0.05:
                same = next((q for q in rows if q[1] == a and q[2] == v and q[3] == min(h[2], y1)), None)
                if same is not None:
                    same[1] = e
                else:
                    rows.append([a, e, v, min(h[2], y1)])
            v = max(v, h[3])
    for a, e, v0, v1 in rows:
        if axis == "x":
            _bx(b, at - t / 2, at + t / 2, v0, v1, a, e, colour, **kw)
        else:
            _bx(b, a, e, v0, v1, at - t / 2, at + t / 2, colour, **kw)


def _window(b: ArenaArea, axis: str, at: float, u0: float, u1: float, y0: float, y1: float, t: float,
            glass: Sequence[str], frame: str = WALNUT) -> None:
    """Coloured panes in a hole of a wall, in a frame that stands proud of it
    both ways, a sill outside."""
    w = 0.6

    def put(a: float, e: float, v0: float, v1: float, d: float, colour: str, **kw) -> None:
        if axis == "x":
            _bx(b, at - d / 2, at + d / 2, v0, v1, a, e, colour, **kw)
        else:
            _bx(b, a, e, v0, v1, at - d / 2, at + d / 2, colour, **kw)

    n = len(glass)
    each = (u1 - u0 - 2 * w) / n
    for k, c in enumerate(glass):
        put(u0 + w + k * each + 0.12, u0 + w + (k + 1) * each - 0.12, y0 + w, y1 - w, 0.3, c, material="glass", alpha=0.62)
        if k:
            put(u0 + w + k * each - 0.2, u0 + w + k * each + 0.2, y0 + w, y1 - w, 0.7, frame, collide=False)
    put(u0, u0 + w, y0, y1, t + 0.7, frame)
    put(u1 - w, u1, y0, y1, t + 0.7, frame)
    put(u0 + w, u1 - w, y1 - w, y1, t + 0.7, frame)
    put(u0 + w, u1 - w, y0, y0 + w, t + 1.6, frame)
    mid = (y0 + y1) / 2.0
    put(u0 + w, u1 - w, mid - 0.2, mid + 0.2, 0.62, frame, collide=False)


# ============================================================ the wool, the start
def _start(c: Course, rng: random.Random) -> None:
    """The start: a bale of raw wool roped in madder, the gate on top of it,
    and behind it the fleece -- a felt meadow with the flock in it.  The red
    thread comes off its own bobbin beside the gate, with a tag on it."""
    b = c.b
    y = 14.0
    c.start(130.0, y, 98.0, -math.pi / 2.0, width=30.0, depth=20.0)
    # the bale
    _bx(b, 120.6, 139.4, 1.6, 11.5, 83.8, 112.2, WOOL)
    for k in range(6):
        z = 85.6 + k * 4.95
        _bx(b, 120.2, 139.8, 2.4 + (k % 2) * 0.5, 10.8 - (k % 3) * 0.4, z, z + 3.6, WOOL_D if k % 2 else "#fff8ee",
            collide=False)
    for z in (90.0, 106.0):
        _bx(b, 119.9, 140.1, 1.3, 11.55, z - 0.5, z + 0.5, MADDER, collide=False)
    for x in (126.0, 134.0):
        _bx(b, x - 0.5, x + 0.5, 1.2, 11.56, 83.5, 112.5, MADDER, collide=False)
    _sign(b, 119.7, 6.4, 98.0, "WOOL - THIS WAY UP", 11.0, 2.4, "x-", LINEN, MADDER_D)
    for x in (122.5, 137.5):
        for z in (86.0, 110.0):
            _post(b, x, z, -34.0, 1.6, 3.4)
    # the red thread's own bobbin on its peg, and the tag
    _bx(b, 121.0, 127.0, 11.5, 14.0, 113.4, 119.4, WALNUT)
    _bx(b, 121.6, 126.4, 1.6, 11.5, 114.0, 118.8, WALNUT_D)
    _spool(b, 124.0, 21.2, 116.4, 2.7, 7.0, RED_THREAD, MADDER_D, BRASS, studs=False)
    b.rig("loom_tag", 121.6, 19.6, 113.0, yaw=-math.pi / 2.0)


def _meadow(c: Course, rng: random.Random) -> None:
    """The fleece: a felt meadow in steps behind the start, hemmed in
    blanket stitch, where the sheep are counted over a hurdle and shorn, and
    the fleeces go off up the line to be spun."""
    b = c.b
    # three felt terraces, the lowest a step under the start
    _bx(b, 140.4, 171.0, 11.6, 13.2, 78.0, 118.0, LEAF, studs=True)
    _bx(b, 150.0, 171.0, 13.2, 15.0, 78.0, 92.0, "#64cf58", studs=True)
    _bx(b, 158.0, 171.0, 15.0, 16.8, 78.0, 86.0, "#7ada66", studs=True)
    _bx(b, 160.0, 171.0, 13.2, 14.8, 106.0, 118.0, "#64cf58", studs=True)
    _bx(b, 142.0, 169.4, 10.4, 11.6, 79.6, 116.4, LEAF_D, collide=False)
    b.sphere([156.0, 3.0, 98.0], [40.0, 18.0, 46.0], WOOL, collide=False)
    b.sphere([166.0, 1.0, 84.0], [26.0, 16.0, 26.0], "#fff8ee", collide=False)
    b.sphere([146.0, 0.0, 110.0], [26.0, 16.0, 24.0], WOOL_D, collide=False)
    # blanket stitch round the edge
    for k in range(20):
        z = 79.2 + k * 1.98
        b.box([171.05, 12.4, z], [0.3, 1.9, 0.5], LINEN, collide=False)
    for k in range(15):
        x = 142.0 + k * 2.0
        b.box([x, 12.4, 118.05], [0.5, 1.9, 0.3], LINEN, collide=False)
        b.box([x, 12.4, 77.95], [0.5, 1.9, 0.3], LINEN, collide=False)
    # felt flowers sewn on, a button in the middle of each
    for k in range(16):
        x, z = rng.uniform(143.0, 169.0), rng.uniform(80.0, 116.0)
        x += 2.4 if 148.4 < x < 151.4 else (2.8 if 156.4 < x < 161.4 else 0.0)
        z += 3.0 if 84.6 < z < 87.6 or 90.6 < z < 93.6 else (-3.4 if 104.4 < z < 107.6 else 0.0)
        y = 13.2
        if x > 149.4 and z < 92.6:
            y = 15.0 if not (x > 157.4 and z < 86.6) else 16.8
        elif x > 159.4 and z > 105.4:
            y = 14.8
        col = (ROSE, WELD, "#ffffff", VIOLET, SAFFRON)[k % 5]
        b.box([x + 1.0, y + 0.06, z + 0.3], [1.7, 0.1, 0.5], LEAF_D, collide=False)
        b.box([x, y + 0.13, z], [2.0, 0.14, 0.8], col, collide=False)
        b.box([x, y + 0.14, z], [0.8, 0.14, 2.0], col, collide=False)
        b.box([x, y + 0.24, z], [0.6, 0.16, 0.6], BRASS, collide=False)
    # a fence of dressmaker's pins with the thread run along them
    pins = [(142.0, 117.0), (148.0, 117.0), (154.0, 117.0), (142.0, 79.0), (148.2, 79.0)]
    for x, z in pins:
        b.box([x, 13.2 + 2.0, z], [0.4, 4.0, 0.4], STEEL, material="metal")
        b.sphere([x, 13.2 + 4.3, z], [1.3, 1.3, 1.3], (MADDER, WELD, TEAL)[int(x) % 3], collide=False)
    for (xa, za), (xb, zb) in zip(pins, pins[1:]):
        if za == zb:
            _bx(b, xa, xb, 16.2, 16.6, za - 0.14, za + 0.14, LINEN)
    b.rig("loom_flock", 150.0, 13.2, 101.0, n=6)
    b.rig("loom_shearer", 164.6, 14.8, 111.0, yaw=-1.9)
    _sign(b, 150.0, 18.4, 117.6, "THE FLEECE", 9.0, 2.0, "z-", LEAF_D, LINEN, WALNUT, post=2.0)
    b.rig("loom_counter", 145.0, 13.2, 92.0, yaw=-math.pi / 2.0)


# ============================================================== the spool yard
YARD = 9.0            # the boards under the drums; the rest of the yard steps up from it


def _yard(c: Course, rng: random.Random) -> None:
    """The spool yard: spools standing on their ends, each a jump higher than
    the last, two great drums turning against each other, the boards beneath
    crowded with everything a loom gets through in a week -- and the yard's
    crane.  Miss a spool and you are on the boards, one jump under the line."""
    b = c.b
    y = YARD
    # four levels of boards, each a jump at the most under what stands on it
    east, mid, west = y + 0.8, y + 3.0, y + 3.8
    _planks(b, 92.0, 118.0, 84.0, 112.0, east, "x", 4.0, seed=1)
    _planks(b, 80.6, 92.0, 84.0, 112.0, mid, "z", 3.8, seed=4)
    _planks(b, 57.8, 80.6, 84.0, 112.0, y, "x", 4.0, tones=("#c88a48", "#b87a3c", "#d2974f"), seed=2)
    _planks(b, 41.0, 57.8, 84.0, 112.0, west, "z", 4.2, seed=6)
    _bx(b, 79.9, 80.5, y - 1.3, mid - DECK_T, 84.0, 112.0, WALNUT)
    _bx(b, 57.9, 58.5, y - 1.3, west - DECK_T, 84.0, 112.0, WALNUT)
    _bx(b, 91.4, 92.0, east - DECK_T, mid - DECK_T, 84.0, 112.0, WALNUT)
    _bx(b, 92.0, 94.0, east, east + 1.1, 102.0, 110.0, BEECH_L, studs=True)
    # the dock along the south side, and the low landing north
    _planks(b, 52.0, 118.0, 112.0, 124.0, y + 3.0, "x", 4.0, tones=("#d2974f", BEECH, "#c88a48"), seed=2)
    _bx(b, 58.4, 80.0, y - 1.2, y + 1.3, 112.0, 113.0, WALNUT)
    _bx(b, 92.0, 118.0, y - 1.2, y + 1.3, 112.0, 113.0, WALNUT)
    # a board across the drums' trough, to get back up by
    _bx(b, 66.9, 70.3, y + 2.6, y + 3.8, 87.6, 110.4, BEECH_L, studs=True)
    for z in (87.0, 111.0):
        _bx(b, 66.4, 70.8, y, y + 3.4, z - 0.6, z + 0.6, WALNUT)
    _planks(b, 60.0, 110.0, 74.0, 84.0, y - 2.0, "x", 3.4, tones=("#c88a48", "#d2974f"), seed=3)
    # what it all stands on
    for x in (46.0, 80.0, 114.0):
        for z in (86.0, 110.0):
            _post(b, x, z, -34.0, y - 1.75, 3.6)
        _bx(b, x - 1.6, x + 1.6, y - 5.4, y - 1.8, 87.9, 108.1, WALNUT, collide=False)
    for z in (86.0, 110.0):
        _bx(b, 41.5, 117.5, y - 5.2, y - 1.8, z - 1.3, z + 1.3, WALNUT_D, collide=False)
        _bx(b, 41.5, 57.0, y - 1.8, west - 1.75, z - 1.3, z + 1.3, WALNUT, collide=False)
        _bx(b, 81.0, 91.4, y - 1.8, mid - 1.75, z - 1.3, z + 1.3, WALNUT, collide=False)
    # ---- the line: spool, spool, spool, the two drums, spool
    _spool(b, 109.0, 15.2, 98.0, 5.7, 15.2 - east, MADDER, MADDER_D, seed=0)
    _spool(b, 98.6, 17.0, 92.6, 5.7, 17.0 - east, SAFFRON, "#e08a14", seed=1)
    _spool(b, 86.2, 18.8, 98.0, 5.7, 18.8 - mid, TEAL, "#138a7e", seed=0)
    _spool(b, 49.4, 20.4, 94.6, 5.7, 20.4 - west, VIOLET, "#6a34a0", seed=1)
    c.node(124.0, 14.0, 98.0, JUMP)
    c.node(109.0, 15.2, 98.0, JUMP)
    c.node(98.6, 17.0, 92.6, JUMP)
    c.node(86.2, 18.8, 98.0, JUMP)
    for k, (x, col, v) in enumerate(((74.6, INDIGO, 5.0), (62.6, ROSE, -5.0))):
        drum = _drum(c, x, 19.6, 88.0, 110.0, 5.0, v, col)
        c.node(x, 19.6, 99.0 - k * 2.0, JUMP, m=drum)
    c.node(49.4, 20.4, 94.6, JUMP)
    c.power(98.6, 17.0, 92.6)
    # ---- stock: pyramids of spools, bales, crates of buttons, a barrow
    tones = [MADDER, SAFFRON, WELD, LEAF, TEAL, INDIGO, VIOLET, ROSE]
    k = 0
    for x, n in ((60.0, 3), (75.0, 3), (100.0, 4)):
        for row in range(n - 1):
            for j in range(n - row):
                px = x + (j + row * 0.5) * 3.7
                _lying(b, px, y + 3.0 + 1.85 + row * 3.2, 119.0, 1.85, 7.0, tones[k % 8], "z", solid=True)
                k += 1
    for x, z, s, fl in ((113.0, 87.4, 5.0, east), (113.4, 108.6, 4.4, east), (43.8, 87.2, 4.2, west)):
        _bx(b, x - s / 2, x + s / 2, fl, fl + s * 0.8, z - s / 2, z + s / 2, WOOL)
        _bx(b, x - s / 2 - 0.1, x + s / 2 + 0.1, fl + 0.02, fl + s * 0.8 + 0.08, z - 0.3, z + 0.3, MADDER, collide=False)
    for i, (x, z) in enumerate(((104.0, 77.4), (98.0, 77.0), (66.0, 77.6))):
        _button_crate(b, x, y - 2.0, z, 5.4, tones[(i * 3 + 1) % 8], rng)
    _spool(b, 84.0, y + 2.2, 78.4, 3.2, 4.2, ROSE, "#d83a66", seed=1)
    _spool(b, 76.0, y + 3.0, 77.6, 2.6, 5.0, WELD, SAFFRON, seed=0)
    _ball(b, 90.6, y - 2.0 + 2.6, 79.0, 2.6, LEAF, LEAF_D, 1)
    _ball(b, 53.0, west + 2.2, 107.0, 2.2, ROSE, "#d83a66", 2)
    _ball(b, 49.4, west + 1.5, 109.4, 1.5, WELD, SAFFRON, 3)
    # the crane: a post, a boom, and what is on the hook
    _post(b, 44.0, 108.0, west, 40.0, 3.0, straps=(20.0, 36.0), cap=True)
    _bx(b, 42.8, 45.2, 35.0, 37.4, 109.5, 122.0, WALNUT_L, collide=False)
    _brace(b, (44.0, 24.0, 109.5), (44.0, 35.6, 118.0), 1.4)
    b.rig("loom_crane", 44.0, 35.0, 120.4, drop=12.0)
    # boards and jokes
    _sign(b, 80.0, 14.2, 74.0, "SPOOL YARD", 13.0, 3.0, "z-", MADDER, LINEN)
    _sign(b, 80.0, 14.2, 74.5, "SPOOL YARD", 13.0, 3.0, "z+", MADDER, LINEN, post=5.0)
    _sign(b, 111.0, 17.4, 123.4, "YESTERDAY'S SUNSETS - ALL SOLD", 10.0, 3.0, "z-", INDIGO, WELD, post=3.2)
    _sign(b, 57.0, 17.0, 123.4, "MIND THE TENSION", 8.0, 2.6, "z-", LINEN, MADDER_D, post=3.0)
    b.rig("loom_hands", 105.0, east, 105.6, yaw=0.4, job="cart", seed=1)
    b.rig("loom_hands", 92.0, y + 3.0, 121.0, yaw=math.pi, job="wave", seed=2)
    b.rig("loom_hands", 104.0, y - 2.0, 81.4, yaw=2.2, job="carry", seed=3)


def _button_crate(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, rng: random.Random) -> None:
    """An open crate of buttons."""
    h = s * 0.62
    _bx(b, x - s / 2, x + s / 2, y, y + h, z - s / 2, z + s / 2, WALNUT_L)
    for sx in (-1.0, 1.0):
        b.box([x + sx * (s / 2 + 0.06), y + h / 2, z], [0.12, h * 0.3, s * 0.9], WALNUT_D, collide=False)
        b.box([x, y + h / 2, z + sx * (s / 2 + 0.06)], [s * 0.9, h * 0.3, 0.12], WALNUT_D, collide=False)
    b.box([x, y + h + 0.05, z], [s * 0.86, 0.1, s * 0.86], WALNUT_D, collide=False)
    pick = (colour, WELD, LINEN, TEAL, ROSE, INDIGO, SAFFRON)
    for k in range(9):
        a = k * 2.4
        r = 0.3 * s * math.sqrt((k + 0.5) / 9.0)
        d = s * (0.24 + 0.06 * (k % 3))
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r
        b.cyl([px, y + h + 0.2 + k * 0.05, pz], [d, 0.3, d], pick[k % 7])
        b.cyl([px, y + h + 0.36 + k * 0.05, pz], [d * 0.5, 0.06, d * 0.5], "#3a2418", collide=False)


def _drum(c: Course, x: float, y: float, z0: float, z1: float, r: float, v: float, colour: str) -> int:
    """A drum of thread lying across the way in its cradle, turning under
    whoever is on it (``v`` along x): the solid is as wide as its radius, the
    top of it at ``y``.  What turns on it is the browser's."""
    b = c.b
    cy = y - r
    _bx(b, x - r * 0.5, x + r * 0.5, cy - r * 0.4, y, z0, z1, colour)
    b.cyl([x, cy, (z0 + z1) / 2.0], [r * 2.0, z1 - z0, r * 2.0], colour, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    lo = b.at(x - r * 0.62, y, z0)
    hi = b.at(x + r * 0.62, y, z1)
    ident = c.machine("loom_belt", rect=[lo[0], hi[0], lo[2], hi[2]], y=round(y, 2), v=[v, 0.0], drum=r, c=[colour],
                      twist={"v": [v * 1.5, 0.0]})
    for z in (z0 - 1.6, z1 + 1.6):
        _bx(b, x - 2.0, x + 2.0, YARD, cy + 1.6, z - 0.9, z + 0.9, WALNUT)
        b.cyl([x, cy, z], [2.4, 2.3, 2.4], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        _bx(b, x - 3.4, x + 3.4, YARD, YARD + 1.0, z - 1.2, z + 1.2, WALNUT_L)
    return ident


# ======================================================== the spinning wheel
def _wheel(c: Course) -> int:
    """The Spinning Wheel: twelve treads on two rims, a tooth of it going by
    at a time.  Step on at the bottom of the way up, off at the
    Mother-of-All.  It is spinning yarn out of the clouds."""
    b = c.b
    hx, hy, hz = HUB
    pts = []
    for k in range(SPOKES):
        a = math.radians(-30.0 + 360.0 / SPOKES * k)
        pts.append((hx + WHEEL_R * math.cos(a), hy + WHEEL_R * math.sin(a), hz))
    deck_y = pts[0][1]
    # the boarding deck, two steps up from the last spool
    c.deck(19.5, 40.4, 89.4, 106.6, deck_y, colour=BEECH_L, trim=MADDER)
    _hem(b, 19.5, 40.4, 89.4, 106.6, deck_y, MADDER, 1.1)
    for x in (22.6, 37.4):
        for z in (91.6, 104.4):
            _post(b, x, z, -34.0, deck_y - 2.4, 3.0)
    _bx(b, 21.4, 38.6, deck_y - 5.4, deck_y - 2.4, 90.4, 92.8, WALNUT, collide=False)
    _bx(b, 21.4, 38.6, deck_y - 5.4, deck_y - 2.4, 103.2, 105.6, WALNUT, collide=False)
    _rail(b, 39.8, 90.0, 24.0, 90.0, deck_y, MADDER)
    _rail(b, 39.8, 106.0, 24.0, 106.0, deck_y, MADDER)
    c.node(37.0, deck_y, 98.0)
    ident = c.mover(pts, size=(8.0, 9.0), speed=13.0, dwell=0.9, loop=True, stops=list(range(SPOKES)), n=SPOKES,
                    start=(hx + WHEEL_R + 5.0, deck_y, hz), look="loom_tread", c=[BEECH_L, MADDER, BRASS, WALNUT])
    b.rig("loom_wheel", hx, hy, hz, r=WHEEL_R, mid=ident, n=SPOKES)
    # the uprights it hangs between, and their feet
    for z in (hz - 9.0, hz + 9.0):
        _post(b, hx, z, -34.0, hy + 3.0, 4.0, straps=(hy - 6.0, 8.0))
        b.cyl([hx, hy, z], [6.4, 4.6, 6.4], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        for s in (-1.0, 1.0):
            _brace(b, (hx + s * 15.0, -34.0, z), (hx + s * 1.6, hy - 9.0, z), 2.6)
    return ident


def _mother(c: Course) -> None:
    """The Mother-of-All (that is what the bar is called): the landing at the
    top of the wheel, the maidens standing on it and the flyer spinning
    between them.  CP1."""
    b = c.b
    y = FY
    c.deck(-50.0, -26.0, 84.0, 112.0, y, colour=LINEN, trim=MADDER, skip=("x0",))
    _hem(b, -50.0, -26.0, 84.0, 112.0, y, MADDER, 1.2, skip=("x0",))
    for x in (-45.0, -31.0):
        for z in (87.0, 109.0):
            _post(b, x, z, -34.0, y - 2.4, 3.6)
        _bx(b, x - 1.3, x + 1.3, y - 6.0, y - 2.4, 88.9, 107.1, WALNUT, collide=False)
    c.node(-30.0, y, 98.0)
    c.checkpoint(-36.0, y, 98.0, "the Mother-of-All", yaw=-math.pi / 2.0, r=5.6)
    # the maidens and the flyer between them, north of the arch
    for x in (-46.0, -30.0):
        b.cyl([x, y + 1.0, 86.6], [3.0, 2.0, 3.0], WALNUT)
        b.cyl([x, y + 5.0, 86.6], [1.7, 6.0, 1.7], WALNUT_L)
        b.cyl([x, y + 4.4, 86.6], [2.4, 0.8, 2.4], BRASS, collide=False, material="metal")
        b.cyl([x, y + 8.8, 86.6], [2.2, 1.6, 2.2], MADDER)
        b.cyl([x, y + 10.0, 86.6], [1.1, 0.8, 1.1], BRASS, collide=False, material="metal")
    b.rig("loom_flyer", -38.0, y + 6.6, 86.6, len=14.4)
    _sign(b, -38.0, y + 3.4, 110.6, "THE MOTHER-OF-ALL", 11.0, 2.2, "z-", LINEN, MADDER_D, post=1.2)
    c.power(-31.0, y, 105.0)
    b.rig("loom_hands", -44.6, y, 107.4, yaw=2.6, job="wave", seed=4)


# ============================================================== the dye house
DX0, DX1, DZ0, DZ1 = -128.0, -50.0, 62.0, 118.0      # its walls' outsides
EAVES = 90.0
TANK = (-92.0, -62.0, 64.0, 116.0)                   # the lake of indigo
DYE = FY - 2.6                                       # how high the dye stands


def _dye_shell(c: Course) -> None:
    """The dye house's walls, windows and roof: timber and lime-washed panels
    on a brick foot, panes in the three dyes, a stepped copper roof gone
    green with lights let into its risers, three chimneys."""
    b = c.b
    foot, base = 44.0, FY
    # the brick foot, all round, and what the floors stand on
    for x0, x1, z0, z1 in ((DX0, DX1, DZ0, DZ0 + 2.0), (DX0, DX1, DZ1 - 2.0, DZ1),
                           (DX0, DX0 + 2.0, DZ0 + 2.0, DZ1 - 2.0), (DX1 - 2.0, DX1, DZ0 + 2.0, DZ1 - 2.0)):
        _bx(b, x0, x1, foot, base, z0, z1, "#b4543e")
    for k in range(4):
        yy = foot + 2.0 + k * 3.0
        for s in (-1.0, 1.0):
            zz, xx = 90.0 + s * 28.05, (DX0 + DX1) / 2.0 + s * 39.05
            _bx(b, DX0 - 0.1, DX1 + 0.1, yy, yy + 0.35, zz - 0.06, zz + 0.06, "#8a3a2c", collide=False)
            _bx(b, xx - 0.06, xx + 0.06, yy, yy + 0.35, DZ0, DZ1, "#8a3a2c", collide=False)
    for x in (-124.0, -102.0, -78.0, -54.0):
        for z in (66.0, 114.0):
            _post(b, x, z, -34.0, foot - 2.0, 4.0)
    _bx(b, DX0 - 1.0, DX1 + 1.0, foot - 2.0, foot, DZ0 - 1.0, DZ1 + 1.0, WALNUT_D)
    # the walls: doors east and (in the loft) north, windows
    panes = ("#3f62ff", "#ff4a3c", "#ffd22e")
    south = [(-122.0, -110.0), (-98.0, -86.0), (-78.0, -66.0)]
    north = [(-98.0, -86.0), (-78.0, -66.0)]
    lowwin = (60.6, 72.6)
    door_e = (92.0, 104.0, FY, FY + 12.0)
    door_n = (-119.4, -108.6, LOFT, LOFT + 11.6)
    _wall(b, "z", DZ1 - 1.0, DX0, DX1, base, EAVES, 2.0, LINEN,
          [(u0, u1, 62.0, 80.0) for u0, u1 in south])
    for u0, u1 in south:
        _window(b, "z", DZ1 - 1.0, u0, u1, 62.0, 80.0, 2.0, panes)
    _wall(b, "z", DZ0 + 1.0, DX0, DX1, base, EAVES, 2.0, LINEN,
          [(u0, u1, 62.0, 80.0) for u0, u1 in north] + [door_n])
    for u0, u1 in north:
        _window(b, "z", DZ0 + 1.0, u0, u1, 62.0, 80.0, 2.0, panes)
    west = [(70.0, 82.0), (98.0, 110.0)]
    _wall(b, "x", DX0 + 1.0, DZ0 + 2.0, DZ1 - 2.0, base, EAVES, 2.0, LINEN,
          [(u0, u1, lowwin[0], lowwin[1] - 4.0) for u0, u1 in west] + [(u0, u1, 74.0, 86.0) for u0, u1 in west])
    for u0, u1 in west:
        _window(b, "x", DX0 + 1.0, u0, u1, lowwin[0], lowwin[1] - 4.0, 2.0, panes[1:])
        _window(b, "x", DX0 + 1.0, u0, u1, 74.0, 86.0, 2.0, panes)
    _wall(b, "x", DX1 - 1.0, DZ0 + 2.0, DZ1 - 2.0, base, EAVES, 2.0, LINEN,
          [door_e, (68.0, 82.0, 64.0, 82.0), (106.4, 114.0, 64.0, 82.0), (92.0, 104.0, 72.0, 84.0)])
    _window(b, "x", DX1 - 1.0, 68.0, 82.0, 64.0, 82.0, 2.0, panes)
    _window(b, "x", DX1 - 1.0, 106.4, 114.0, 64.0, 82.0, 2.0, panes[:2])
    _window(b, "x", DX1 - 1.0, 92.0, 104.0, 72.0, 84.0, 2.0, panes)
    # its frame: posts at the corners and between the windows, a rail at the eaves
    for x in (DX0, -104.0, -82.0, DX1):
        for z, s in ((DZ0, -1.0), (DZ1, 1.0)):
            _bx(b, x - 1.0, x + 1.0, base, EAVES, z - 0.3 if s < 0 else z, z if s < 0 else z + 0.3, WALNUT, collide=False)
    for z in (DZ0, 90.0, DZ1):
        for x, s in ((DX0, -1.0), (DX1, 1.0)):
            if s > 0 and z == 90.0:
                continue
            _bx(b, x - 0.3 if s < 0 else x, x if s < 0 else x + 0.3, base, EAVES, z - 1.0, z + 1.0, WALNUT, collide=False)
    for y in (base + 0.6, EAVES - 0.8):
        _bx(b, DX0 - 0.5, DX1 + 0.5, y - 0.6, y + 0.6, DZ0 - 0.5, DZ0, WALNUT, collide=False)
        _bx(b, DX0 - 0.5, DX1 + 0.5, y - 0.6, y + 0.6, DZ1, DZ1 + 0.5, WALNUT, collide=False)
        _bx(b, DX0 - 0.5, DX0, y - 0.6, y + 0.6, DZ0, DZ1, WALNUT, collide=False)
        if y > 60.0:
            _bx(b, DX1, DX1 + 0.5, y - 0.6, y + 0.6, DZ0, DZ1, WALNUT, collide=False)
    # the east door's surround and the sign over it
    for z in (91.4, 104.6):
        _bx(b, DX1, DX1 + 0.9, FY, FY + 12.6, z - 0.7, z + 0.7, MADDER)
    _bx(b, DX1, DX1 + 0.9, FY + 12.0, FY + 13.4, 90.7, 105.3, MADDER)
    letters(b, DX1 + 0.62, FY + 29.6, 98.0, "DYE HOUSE", 3.4, LINEN, MADDER_D, facing="x+", depth=0.2)
    # the roof: steps of green copper, each riser a strip of light
    n, each, rise = 5, 5.6, 3.2
    for k in range(n):
        y = EAVES + k * rise
        for s in (-1.0, 1.0):
            z_out = 90.0 + s * (28.0 - k * each + (1.4 if k == 0 else 0.0))
            z_in = 90.0 + s * (28.0 - (k + 1) * each)
            tone = ("#2fb39c", "#27a08c")[k % 2]
            z0, z1 = min(z_out, z_in), max(z_out, z_in)
            _bx(b, DX0 - 1.4, DX1 + 1.4, y, y + 1.0, z0, z1, tone, studs=True)
            if k < n - 1:
                zr = z_in
                _bx(b, DX0 + 1.0, DX1 - 1.0, y + 1.0, y + rise, zr - 0.3, zr + 0.3, "#ffe6a8", material="glass", alpha=0.7)
                for j in range(9):
                    x = DX0 + 2.0 + j * (DX1 - DX0 - 4.0) / 8.0
                    _bx(b, x - 0.5, x + 0.5, y + 1.0, y + rise, zr - 0.45, zr + 0.45, WALNUT, collide=False)
            # the gable ends, stepped with it
            if k:
                for x0, x1 in ((DX0, DX0 + 1.0), (DX1 - 1.0, DX1)):
                    half = 28.0 - k * each
                    if s > 0:
                        _bx(b, x0, x1, y - rise + 1.0, y, 90.0 - half, 90.0 + half, LINEN_D)
    _bx(b, DX0 - 1.8, DX1 + 1.8, EAVES + 4 * rise + 1.0, EAVES + 4 * rise + 2.0, 88.6, 91.4, COPPER, material="metal")
    # the chimneys, one a dye
    for x, z, col, h in ((-120.0, 78.0, "#ffd22e", 26.0), (-96.0, 104.0, "#ff4a3c", 30.0), (-72.0, 76.0, "#3f62ff", 24.0)):
        _bx(b, x - 2.6, x + 2.6, EAVES + 3.0, EAVES + h, z - 2.6, z + 2.6, "#b4543e")
        for j in range(4):
            yy = EAVES + 10.0 + j * 4.4
            if yy < EAVES + h - 2.0:
                _bx(b, x - 2.7, x + 2.7, yy, yy + 0.4, z - 2.7, z + 2.7, "#8a3a2c", collide=False)
        _bx(b, x - 3.2, x + 3.2, EAVES + h, EAVES + h + 1.6, z - 3.2, z + 3.2, col)
        b.cyl([x, EAVES + h + 2.6, z], [3.6, 2.0, 3.6], COPPER, collide=False, material="metal")
        b.rig("loom_smoke", x, EAVES + h + 3.6, z, c=col, seed=x)


def _dye_house(c: Course, rng: random.Random) -> None:
    """Inside it.  A gallery, and a lake of indigo from wall to wall with
    balls of yarn bobbing in it; an island with the madder kettle on it,
    whose lid blows; and up where the lid throws you, the drying loft: wet
    skeins swinging, lengths of new colour hanging to be run through, the
    weld and the madder vats steaming underneath.  Out by the north door."""
    b = c.b
    y = FY
    x0, x1, z0, z1 = TANK
    # the floors: the gallery, the island, the vats' floor under the loft
    _planks(b, x1, DX1 - 2.0, z0, z1, y, "z", 3.0, seed=4)
    _planks(b, -104.0, x0, z0, z1, y, "z", 3.0, seed=5)
    _planks(b, DX0 + 2.0, -104.0, z0, z1, y, "z", 3.2, tones=("#c88a48", "#d2974f"), seed=6)
    for xa, xe in ((x1, DX1 - 2.0), (DX0 + 2.0, x0)):
        _bx(b, xa + 0.02, xe - 0.02, 46.0, y - 1.75, z0 + 0.02, z1 - 0.02, "#8a3a2c")
    # the tank: staves, hoops, a bed, the dye
    _bx(b, x0, x1, 45.0, 47.0, z0, z1, WALNUT_D)
    n = 13
    for k in range(n):
        za = z0 + k * (z1 - z0) / n
        tone = WALNUT_L if k % 2 else WALNUT
        for xs, s in ((x0, 1.0), (x1, -1.0)):
            xa, xe = (xs, xs + 0.5) if s > 0 else (xs - 0.5, xs)
            _bx(b, xa, xe, 47.0, y - 0.1, za + 0.04, za + (z1 - z0) / n - 0.04, tone)
    for xs, s in ((x0, 1.0), (x1, -1.0)):
        for yy in (50.0, y - 1.2):
            _bx(b, xs + (0.5 if s > 0 else -0.62), xs + (0.62 if s > 0 else -0.5), yy - 0.3, yy + 0.3, z0, z1, COPPER,
                collide=False, material="metal")
        # a rope along the brim, on brass pins
        _bx(b, xs - s * 0.9 - 0.2, xs - s * 0.9 + 0.2, y, y + 0.4, z0, z1, LINEN, collide=False)
    _bx(b, x0 + 0.5, x1 - 0.5, 47.0, DYE, z0, z1, "#2440d0", collide=False)
    b.rig("loom_dye", (x0 + x1) / 2.0, DYE, 90.0, w=x1 - x0 - 1.0, d=z1 - z0, c="#2f55ff", hi="#7fa4ff", n=26)
    lo, hi = b.at(x0 + 0.5, 0.0, z0), b.at(x1 - 0.5, 0.0, z1)
    out = b.at(-55.6, y + 0.2, 98.0)
    pools = [{"rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(DYE + 0.3, 2), "y0": 44.0, "to": out, "n": 0}]
    # the balls of yarn, there and back across the lake, out of step
    c.node(-46.0, y, 98.0)
    first = None
    for k, (x, dye, dark) in enumerate(((-69.2, WELD, SAFFRON), (-77.0, "#ff7a9a", MADDER), (-84.8, "#ffffff", "#cfe0ff"))):
        ends = [(x, y - 0.9, 91.0), (x, y - 0.9, 105.0)]
        ident = c.mover(ends, size=(6.6, 6.6), speed=8.0, dwell=0.9, phase=0.0 if k % 2 == 0 else 2.65, bob=0.28,
                        bob_every=2.65, start=(-60.4, y, 98.0), board=JUMP, leave=JUMP, line=k == 0,
                        look="loom_ball", c=[dye, dark, BRASS, WALNUT])
        if first is None:
            first = ident
        else:
            c.ride(ident, None, JUMP)
    c.node(-95.0, y, 98.0)
    _rail(b, -61.4, 64.6, -61.4, 90.0, y, MADDER)
    _rail(b, -61.4, 106.0, -61.4, 115.4, y, MADDER)
    # the madder kettle: its copper lid set in the island, the valve on top
    kx, kz = -98.0, 105.0
    b.cyl([kx, y + 0.5, kz], [11.4, 1.0, 11.4], COPPER, material="metal")
    b.cyl([kx, y + 0.16, kz], [12.4, 0.32, 12.4], BRASS_D, collide=False, material="metal")
    for k in range(10):
        a = k / 10.0 * math.tau
        b.cyl([kx + math.cos(a) * 5.0, y + 1.08, kz + math.sin(a) * 5.0], [0.7, 0.24, 0.7], BRASS, collide=False,
              material="metal")
    spout = c.spout(kx, y + 1.0, kz, rise=17.0, r=2.9, every=3.8, blows=1.7, look="loom_steam",
                    c=["#ff8a7a", "#ffffff", MADDER, BRASS])
    # ---- the loft
    ly = LOFT
    _planks(b, DX0 + 2.0, -104.0, z0, z1, ly, "z", 3.2, seed=7)
    _bx(b, -105.0, -103.6, ly - 3.4, ly - 0.02, z0, z1, WALNUT)
    for z in (76.0, 90.0, 104.0):
        _bx(b, DX0 + 2.0, -105.0, ly - 3.2, ly - 1.75, z - 0.8, z + 0.8, WALNUT, collide=False)
    for z in (68.0, 88.0, 113.0):
        _bx(b, -105.0, -103.6, y, ly - 3.4, z - 0.7, z + 0.7, WALNUT)
        _brace(b, (-104.3, ly - 8.0, z + 0.7), (-104.3, ly - 3.0, z + 5.6), 0.9)
    _rail(b, -104.6, 64.8, -104.6, 98.6, ly, MADDER)
    _rail(b, -104.6, 111.4, -104.6, 115.6, ly, MADDER)
    c.node(-109.0, ly, 105.0)
    c.checkpoint(-114.0, ly, 101.0, "the drying loft", yaw=math.pi, r=5.0)
    c.power(-122.0, ly, 112.0)
    skeins = []
    for k, (z, dye) in enumerate(((90.0, INDIGO), (77.0, MADDER))):
        # the beam the skein hangs from
        _bx(b, DX0 + 2.0, -104.0, 87.4, 89.2, z - 0.9, z + 0.9, WALNUT)
        p = b.at(-114.0, 87.0, z)
        skeins.append(c.machine("loom_skein", p=p, len=12.6, amp=0.92, period=3.0, ph=k * 1.1, head=[4.0, 6.0, 3.6],
                                c=[dye]))
    c.node(-114.0, ly, 96.4, WALK, m=skeins[0])
    c.node(-114.0, ly, 83.6, WALK, m=skeins[1])
    c.node(-114.0, ly, 70.0)
    # lengths of new colour on their lines, to be run through
    for z, dye, seed in ((94.6, "#5a78ff", 1.0), (83.6, "#ffe04a", 2.0), (71.0, "#ff6a7e", 3.0)):
        _bx(b, DX0 + 1.9, -103.6, ly + 12.4, ly + 12.7, z - 0.15, z + 0.15, LINEN, collide=False)
        _bx(b, -104.8, -104.2, ly, ly + 13.2, z - 0.3, z + 0.3, WALNUT_L)
        b.rig("loom_curtain", -114.0, ly + 12.4, z, w=15.0, h=11.6, c=dye, seed=seed)
    # the line of odd ones along the west wall: somebody's jumper has three arms
    _bx(b, -125.6, -125.3, ly + 9.0, ly + 9.3, z0, z1, LINEN, collide=False)
    b.rig("loom_washing", -124.9, ly + 9.0, 92.0, yaw=math.pi / 2.0, len=40.0)
    _sign(b, -114.0, ly + 14.8, DZ0 + 2.3, "WET SILK - THIS WAY DOWN", 12.0, 2.2, "z+", LINEN, INDIGO)
    # ---- the two round vats under the loft, their racks of skeins
    for x, z, dye, hi_, who in ((-116.0, 76.0, "#ffc81e", "#fff0a0", 1), (-116.0, 104.0, "#d8283a", "#ff9a8a", 2)):
        b.cyl([x, y + 1.6, z], [18.0, 3.2, 18.0], WALNUT_L)
        for yy in (y + 0.7, y + 2.6):
            b.cyl([x, yy, z], [18.3, 0.5, 18.3], COPPER, collide=False, material="metal")
        b.cyl([x, y + 3.24, z], [16.0, 0.1, 16.0], dye, collide=False)
        b.rig("loom_dye", x, y + 3.32, z, w=11.0, d=11.0, c=dye, hi=hi_, n=9, round=1)
        b.rig("loom_dip", x, y + 3.3, z, c=dye, seed=who * 1.7, top=ly - 3.3)
        q = b.at(x, 0.0, z)
        pools.append({"rect": [q[0] - 7.0, q[0] + 7.0, q[2] - 7.0, q[2] + 7.0], "y": round(y + 3.9, 2), "y0": y + 2.6,
                      "to": b.at(-98.0, y + 0.2, 86.0), "n": who})
    c.machine("loom_dip", pools=pools)
    b.rig("loom_hands", -106.6, y, 90.0, yaw=-math.pi / 2.0, job="stir", seed=5)
    b.rig("loom_hands", -56.0, y, 72.0, yaw=0.4, job="stir2", seed=6)
    # the furnace between the vats, and bottles of colour on a shelf
    _bx(b, DX0 + 2.0, -121.6, y, y + 7.0, 86.0, 94.0, "#b4543e")
    _bx(b, -121.7, -121.5, y + 1.0, y + 5.0, 88.0, 92.0, "#ff9a2a", collide=False, material="neon")
    for k in range(4):
        _bx(b, -121.6, -121.3, y + 1.0, y + 5.0, 88.4 + k, 88.7 + k, IRON, collide=False, material="metal")
    _bx(b, -53.8, -52.0, y + 6.0, y + 6.5, 66.0, 82.0, WALNUT)
    for k in range(10):
        b.cyl([-52.9, y + 7.4, 67.2 + k * 1.5], [1.0, 1.8, 1.0], ("#ff4a3c", "#ffd22e", "#3f62ff", LEAF, ROSE, TEAL)[k % 6],
              collide=False, material="glass", alpha=0.9)
        b.cyl([-52.9, y + 8.5, 67.2 + k * 1.5], [0.5, 0.4, 0.5], BRASS, collide=False)
    # lamps down the middle, from the ridge
    for x in (-57.0, -77.0, -98.0):
        _lamp(b, x, EAVES + 13.8, 90.0, 15.0, "#fff0b0", 1.5)
    for z in (72.0, 108.0):
        _lamp(b, -108.0, ly - 1.75, z, 3.4, "#ffd890", 0.8)
    # the ridge beam they hang from, and the ties across
    _bx(b, DX0 + 1.0, DX1 - 1.0, EAVES + 12.4, EAVES + 13.8, 89.0, 91.0, WALNUT)
    for x in (-62.0, -92.0):
        _bx(b, x - 0.9, x + 0.9, EAVES - 2.0, EAVES - 0.2, z0, z1, WALNUT)
    _sign(b, -51.9 - 0.4, y + 10.0, 86.0, "DO NOT DRINK THE SUNSET", 9.6, 2.4, "x-", LINEN, MADDER_D)
    b.rig("loom_motes", -88.0, y + 16.0, 90.0, w=70.0, h=26.0, d=46.0, n=30, c="#fff2d0")


# ================================================================== the silk
def _silk(c: Course) -> None:
    """Down from the loft on a bolt of wet silk, round a bend and out onto
    the creel."""
    b = c.b
    # the landing outside the loft's door, the bolt lying on it
    c.deck(-122.0, -106.0, 50.0, DZ0, LOFT, colour=LINEN, trim=ROSE, skip=("z1",))
    _hem(b, -122.0, -106.0, 50.0, DZ0, LOFT, ROSE, 1.0, skip=("z1",))
    for x in (-120.0, -108.0):
        _brace(b, (x, LOFT - 14.0, DZ0 - 0.6), (x, LOFT - 2.2, 52.0), 1.6)
    _rail(b, -121.6, 50.4, -121.6, 61.6, LOFT, ROSE)
    _rail(b, -106.4, 50.4, -106.4, 61.6, LOFT, ROSE)
    pts = [(-114.0, LOFT + 0.15, 53.4), (-114.0, LOFT + 0.1, 48.8), (-114.4, 68.6, 45.0), (-116.0, 65.4, 40.6),
           (-118.6, 62.0, 36.2), (-120.4, 59.2, 32.2), (-120.6, 56.6, 28.4), (-119.2, 54.2, 24.6), (-116.8, 52.2, 20.8),
           (-114.8, 50.9, 17.0), (-114.0, 50.4, 13.0)]
    slide = c.zipline(pts[0], pts[-1], speed=32.0, look="rope", path=pts, hang=0.0, zone=3.4)
    bands = ("#ff5f86", "#ff8aa6", "#ffd0dc", "#ff8aa6", "#ff5f86")
    for k, ((xa, ya, za), (xb, yb, zb)) in enumerate(zip(pts, pts[1:])):
        dx, dy, dz = xb - xa, yb - ya, zb - za
        flat = math.hypot(dx, dz)
        ln = math.hypot(flat, dy)
        yaw, pitch = math.atan2(dx, dz), -math.atan2(dy, flat)
        mx, my, mz = (xa + xb) / 2.0, (ya + yb) / 2.0, (za + zb) / 2.0
        cx, cz = math.cos(yaw), -math.sin(yaw)
        for j, col in enumerate(bands):
            off = (j - 2) * 1.24
            b.box([mx + cx * off, my - 0.36 + 0.004 * j, mz + cz * off], [1.26, 0.24, ln + 0.5], col, collide=False,
                  r=[pitch, yaw, 0.0])
        for side in (-1.0, 1.0):
            # its rolled selvedges
            b.box([mx + cx * side * 3.3, my + 0.05, mz + cz * side * 3.3], [0.9, 1.0, ln + 0.6], ROSE, collide=False,
                  r=[pitch, yaw, 0.0])
    b.rig("loom_silk", -114.0, 60.0, 34.0, path=[b.at(*p) for p in pts])
    # what is left on the bolt
    b.cyl([-114.0, LOFT + 1.7, 58.6], [3.4, 9.4, 3.4], "#ff8aa6", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for x in (-119.0, -109.0):
        _bx(b, x - 0.5, x + 0.5, LOFT, LOFT + 3.6, 57.2, 60.0, WALNUT)
    # (you step round it)
    c.node(-114.0, LOFT, 65.0)
    c.node(-114.0, LOFT, 53.4, WALK, zip=slide)


# ================================================================= the creel
def _creel(c: Course, rng: random.Random) -> None:
    """The creel: a wall of bobbins a hundred up and a hundred across, every
    thread of it going up through the guide and down to the back beam -- and
    the way into the loom, between them.  CP3."""
    b = c.b
    y = LY
    c.deck(-128.0, -100.0, -18.0, 17.6, y, colour=BEECH_L, trim=INDIGO, skip=("x1",))
    _hem(b, -128.0, -100.0, -18.0, 17.6, y, INDIGO, 1.2)
    for x in (-125.0, -103.0):
        for z in (-15.0, 14.6):
            _post(b, x, z, -34.0, y - 2.4, 4.0)
    _bx(b, -126.6, -101.4, y - 6.0, y - 2.4, -16.4, -13.8, WALNUT, collide=False)
    _bx(b, -126.6, -101.4, y - 6.0, y - 2.4, 13.2, 15.8, WALNUT, collide=False)
    c.node(-114.0, y, 8.0)
    c.node(-115.4, y, 1.0)
    c.checkpoint(-110.6, y, 0.0, "the creel", yaw=math.pi / 2.0, r=6.0)
    c.power(-122.0, y, -11.0)
    # the footbridge in under the guide, over the back beam
    _planks(b, -100.0, -84.6, -5.4, 5.4, y, "x", 2.7, tones=(LINEN, "#fff6e2"), seed=2)
    _stitch(b, -99.0, -4.6, -86.0, -4.6, y, MADDER)
    _stitch(b, -99.0, 4.6, -86.0, 4.6, y, MADDER)
    # the rack
    xr = -163.0
    rows, cols, pitch = 7, 14, 8.0
    for j in range(cols // 2 + 1):
        z = -56.0 + j * 16.0
        _post(b, xr, z, -34.0, y + 60.0, 3.0, cap=(j % 2 == 0))
    for i in range(rows + 1):
        yy = y + 0.5 + i * pitch
        _bx(b, xr - 1.0, xr + 1.0, yy - 0.5, yy + 0.5, -57.0, 57.0, WALNUT_L, collide=False)
    guide_x, beam_x = -104.0, -87.0
    for j in range(cols):
        z = -52.0 + j * pitch
        u = z / 52.0
        for i in range(rows):
            yy = y + 4.6 + i * pitch
            col = dawn(abs(u) * 0.86 + ((i * 3 + j) % 3) * 0.05)
            dark = WALNUT
            for dx, d, cc in ((0.0, 5.2, col), (2.0, 6.4, BEECH_L), (-2.0, 6.4, BEECH_L)):
                b.cyl([xr + 3.2 + dx, yy, z], [d, 3.4 if dx == 0.0 else 0.6, d], cc, r=[0.0, 0.0, math.pi / 2.0],
                      collide=False)
            b.cyl([xr + 5.6, yy, z], [1.4, 0.7, 1.4], dark, r=[0.0, 0.0, math.pi / 2.0], collide=False)
            # its thread: up (or down) through the guide, and in to the beam
            gz = u * 27.0 + (0.9 if u > 0 else -0.9)
            gy = y + 17.0 + i * 2.6
            bz = math.copysign(7.4 + abs(u) * 14.6, u)
            _cord(b, (xr + 3.2, yy + 2.6, z), (guide_x, gy, gz), 0.34, col)
            _cord(b, (guide_x, gy, gz), (beam_x, y + 0.7, bz + (i - 3) * 0.32), 0.34, col)
    # the guide the threads run through: a great comb on two legs
    for z in (-32.0, 32.0):
        _post(b, guide_x, z, -34.0, y + 38.0, 4.0, straps=(y + 15.0,), cap=True)
    for i in range(rows + 1):
        yy = y + 15.7 + i * 2.6
        _bx(b, guide_x - 0.4, guide_x + 0.4, yy - 0.25, yy + 0.25, -30.0, 30.0, BRASS, collide=False, material="metal")
    _bx(b, guide_x - 1.2, guide_x + 1.2, y + 36.0, y + 38.0, -30.0, 30.0, WALNUT_L)
    _bx(b, guide_x - 1.0, guide_x + 1.0, y + 13.4, y + 15.0, -30.0, 30.0, WALNUT_L)
    letters(b, guide_x - 1.24, y + 33.4, 0.0, "LAST NIGHT IN", 3.0, INDIGO_D, LINEN, facing="x-", depth=0.2)
    b.rig("loom_creel", xr + 3.2, y + 4.6, -52.0, rows=rows, cols=cols, pitch=pitch)
    # a ladder up the rack with somebody on it
    for z in (-37.4, -34.6):
        _bx(b, xr + 7.4, xr + 7.9, y - 6.0, y + 56.0, z - 0.25, z + 0.25, BEECH, collide=False)
    for k in range(20):
        _bx(b, xr + 7.5, xr + 7.8, y - 4.0 + k * 3.0, y - 3.6 + k * 3.0, -37.2, -34.8, BEECH, collide=False)
    b.rig("loom_hands", xr + 9.0, y + 21.0, -36.0, yaw=-math.pi / 2.0, job="wind", seed=7)
    _bx(b, xr + 7.2, xr + 10.6, y + 20.0, y + 20.8, -39.0, -33.0, WALNUT_L, collide=False)


# =============================================================== the loom itself
AX, BX, CX, DX, EX = -80.0, -30.0, 14.0, 60.0, 108.0       # its five pairs of posts
BANK_W = (20.0, 28.0)                                      # the near bank of the shuttle's alley
BANK_E = (48.0, 56.0)                                      # and the far one
CLOTH = (70.0, 104.0, -27.0, 27.0)


def _frame(b: ArenaArea) -> None:
    """The loom's timbers: five pairs of posts going down into the wool, the
    rails that tie them, the castle (the tall middle, which everything hangs
    from) and its braces."""
    for x, top, w, straps, cap in ((AX, 60.0, 8.0, (20.0, 45.0), True), (BX, TOP - 1.2, 8.0, (20.0, 46.0, 84.0, 118.0), False),
                                   (CX, TOP - 1.2, 8.0, (20.0, 46.0, 84.0, 118.0), False),
                                   (DX, 90.0, 6.0, (20.0, 45.0, 80.0), True), (EX, 58.0, 8.0, (20.0, 44.0), True)):
        for s in (-1.0, 1.0):
            _post(b, x, s * SPLIT, -34.0, top, w, straps=straps, cap=cap)
    for s in (-1.0, 1.0):
        z = s * SPLIT
        # the long rails, post to post: under the floor, and at the castle's foot
        for xa, xe, y0, y1, w in ((AX + 4, BX - 4, 34.0, 40.0, 5.0), (BX + 4, CX - 4, 34.0, 40.0, 5.0),
                                  (CX + 4, DX - 3, 34.0, 40.0, 5.0), (DX + 3, EX - 4, 34.0, 40.0, 5.0),
                                  (BX + 4, CX - 4, 82.0, 88.0, 6.0), (CX + 4, DX - 3, 80.0, 85.0, 4.0)):
            _bx(b, xa, xe, y0, y1, z - w / 2, z + w / 2, WALNUT_L)
            _bx(b, xa, xe, (y0 + y1) / 2 - 0.35, (y0 + y1) / 2 + 0.35, z - w / 2 - 0.05, z + w / 2 + 0.05, MADDER,
                collide=False)
        _brace(b, (BX + 4.0, 70.0, z), (BX + 16.0, 82.6, z))
        _brace(b, (CX - 4.0, 70.0, z), (CX - 16.0, 82.6, z))
        _brace(b, (CX + 4.0, 68.0, z), (CX + 16.0, 80.6, z))
        _brace(b, (DX - 3.0, 68.0, z), (DX - 15.0, 80.6, z))
        _brace(b, (AX + 4.0, 24.0, z), (AX + 14.0, 34.6, z))
        _brace(b, (EX - 4.0, 24.0, z), (EX - 14.0, 34.6, z))
    # the cross beams: the castle's two, the beater's
    for x, y0, y1, w in ((BX, 80.0, 88.0, 7.0), (CX, 80.0, 88.0, 7.0), (DX, 82.0, 88.0, 5.0)):
        zz = SPLIT - (4.0 if w > 6.0 else 3.0)
        _bx(b, x - w / 2, x + w / 2, y0, y1, -zz, zz, WALNUT_L)
        for k in range(9):
            z = -zz + 3.0 + k * (2.0 * zz - 6.0) / 8.0
            for s in (-1.0, 1.0):
                b.box([x + s * (w / 2 + 0.06), (y0 + y1) / 2.0, z], [0.12, 1.8, 1.8], (BRASS, MADDER)[k % 2],
                      r=[math.pi / 4.0, 0.0, 0.0], collide=False)
        for s in (-1.0, 1.0):
            _brace(b, (x, 68.0, s * (zz - 0.2)), (x, 80.4, s * (zz - 12.0)))


def _warp(c: Course) -> None:
    """The back beam turning, and the warp off the top of it: forty-four
    threads as thick as a plank, the morning's colours from the middle out,
    two brass lease rods across them.  A floor, if you keep to it."""
    b = c.b
    y = LY
    # the back beam (its thread laid on in bands), a drum turning under the bridge's end
    b.cyl([-84.0, y - 7.05, 0.0], [14.0, 52.0, 14.0], "#ff8a4a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(20):
        z = -24.7 + k * 2.6
        b.cyl([-84.0, y - 7.05, z], [14.06 + 0.04 * (k % 2), 1.3, 14.06 + 0.04 * (k % 2)], dawn(abs(z) / 26.0),
              r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for s in (-1.0, 1.0):
        b.cyl([-84.0, y - 7.05, s * 27.0], [19.0, 2.0, 19.0], BEECH, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([-84.0, y - 7.05, s * 29.4], [3.6, 3.4, 3.6], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        _bx(b, -86.4, -81.6, 38.0, y - 4.6, s * 30.6 - 0.9, s * 30.6 + 0.9, WALNUT)
    b.rig("loom_beam", -84.0, y - 7.05, 0.0, r=7.2, len=50.0, side=9.8)
    _bx(b, -88.0, -80.0, y - 9.0, y - 0.65, -23.0, 23.0, "#ff8a4a")
    # the threads
    n = 44
    for k in range(n):
        z = -21.5 + k
        col = dawn(abs(z) / 22.0)
        _bx(b, -84.4, HARPS[0] - 0.15, y - 0.7, y, z - 0.46, z + 0.46, col)
    # the lease rods, low enough to step over
    for x in (-68.0, -58.0):
        _bx(b, x - 0.5, x + 0.5, y, y + 0.8, -22.4, 22.4, BRASS, material="metal")
        for s in (-1.0, 1.0):
            b.sphere([x, y + 0.4, s * 23.0], [2.0, 2.0, 2.0], MADDER, collide=False)
    # the raddle: a rail of pegs either side, and what the warp is tied off to
    for s in (-1.0, 1.0):
        _bx(b, -78.0, -34.2, y - 1.6, y + 0.6, s * 24.0 - 0.8, s * 24.0 + 0.8, WALNUT)
        for k in range(14):
            b.cyl([-76.6 + k * 3.2, y + 1.6, s * 24.0], [0.7, 2.0, 0.7], (BRASS, MADDER)[k % 2], collide=False)
    c.node(-90.0, y, 0.0)
    c.node(-64.0, y, 0.0)
    b.rig("loom_hum", -58.0, y, 0.0, x0=-25.0, x1=HARPS[0] + 58.0, n=n)


def _heddles(c: Course) -> None:
    """The heddles: ten harps hung from the castle, each with a bar under it
    you can stand on, rising and falling one after another in a wave that
    runs up the loom about as fast as a racer does.  Go as the first one
    comes level and keep up; or drop through, and see who works the treadles."""
    b = c.b
    x0, x1, n = HARPS
    pitch = (x1 - x0) / n
    rows = [[b.at(x0 + (k + 0.5) * pitch, 0.0, 0.0)[0], b.at(0.0, 0.0, 0.0)[2], round(pitch - 0.3, 2), 40.0, k]
            for k in range(n)]
    # level, down, along the bottom, up: a third of the way round each, near enough
    keys = [[0.0, 0.0], [0.44, 0.0], [0.58, -8.0], [0.82, -8.0], [1.0, 0.0]]
    lag = pitch / 21.0 / 3.9
    ident = c.machine("loom_heddles", slats=rows, y=LY, h=1.0, keys=keys, period=3.9, groups=1, lag=round(lag, 5),
                      ph=0.0, axis="x", top=78.0, c=[WALNUT_L, BRASS, LINEN, MADDER])
    c.node(HARPS[0] - 2.2, LY, 0.0, WALK, m=ident)
    c.node(BANK_W[0] + 1.4, LY, 0.0)


def _alley(c: Course) -> None:
    """The shuttle's alley: twenty across and nothing in it but the shuttle,
    which lies for a moment in one of the Weaver's hands and then in the
    other.  Walk aboard while it lies there; stay on and be thrown.  CP4."""
    b = c.b
    y = LY
    for (x0, x1), trim, skip in ((BANK_W, SAFFRON, ("x1",)), (BANK_E, SAFFRON, ("x0",))):
        _planks(b, x0, x1, -46.0, 46.0, y, "z", 2.67, tones=(LINEN, "#fff6e2", LINEN_D), seed=int(x0))
        _bx(b, x0 + 0.6, x1 - 0.6, y - 5.0, y - 1.75, -46.0, 46.0, WALNUT)
        for s in (-1.0, 1.0):
            _fringe(b, x0 + 0.4, s * 46.15, x1 - 0.4, s * 46.15, y - 0.1, DAWN[1:8], 3.0)
        xe = x1 if x0 < 30.0 else x0
        side = 1.0 if x0 < 30.0 else -1.0
        # the lip of the alley, saffron and madder, and lamps under it
        for k in range(23):
            _bx(b, xe - 0.16, xe + 0.16, y - 1.0, y + 0.02, -46.0 + k * 4.0, -46.0 + k * 4.0 + 4.0,
                (SAFFRON, MADDER)[k % 2], collide=False)
        for k in range(12):
            z = -44.0 + k * 8.0
            b.box([xe - side * 0.5, y - 3.0, z], [0.3, 0.8, 1.6], "#ffe08a", collide=False, material="neon")
        for s in (-1.0, 1.0):
            _post(b, (x0 + x1) / 2.0, s * 42.0, -34.0, y - 5.0, 4.0)
    c.checkpoint(22.2, y, 0.0, "the shed", yaw=math.pi / 2.0, r=5.0)
    # (it counts all along the bank: the kicking treadle under the loom sets
    # people down at the south end of it)
    b.points["cp"][-1]["r"] = 26.0
    c.power(24.2, y, 21.0)
    ends = [(38.0, y, -27.0), (38.0, y, 27.0)]
    c.node(26.0, y, -3.0)
    ident = c.mover(ends, size=(17.0, 30.0), speed=40.0, dwell=1.75, start=(26.0, y, -27.0), look="loom_shuttle",
                    c=[BEECH_L, MADDER, BRASS, WALNUT], thick=2.0, tag="shuttle")
    body = c.extra["machines"][ident]["body"]
    for s in (-1.0, 1.0):
        body.append([0.0, s * 18.0, 12.0, 6.0, -2.0, 0.0])
        body.append([0.0, s * 22.6, 6.0, 3.2, -2.0, 0.0])
    c.node(50.6, y, 27.0)
    b.rig("loom_grip", 38.0, y, -52.0, side=-1, mid=ident)
    b.rig("loom_grip", 38.0, y, 52.0, side=1, mid=ident)
    b.rig("loom_weft", 38.0, y, 0.0, mid=ident, fell=28.0)
    _sign(b, 21.0, y + 8.6, -31.0, "THE SHUTTLE DOES NOT STOP - IT ONLY WAITS", 9.0, 3.6, "x+", LINEN, MADDER_D, post=5.0)


def _beater(c: Course) -> None:
    """The beater: a comb the width of the loom on rails, that comes forward
    with a thump and packs the last line of the morning down.  It has three
    doors in it.  Stand in front of it and it will send you up the cloth."""
    b = c.b
    y = LY
    # the fell: the last few lines, still being beaten
    for k in range(14):
        x = BANK_E[1] + k
        u = k / 14.0
        for j in range(18):
            z0 = -27.0 + j * 3.0
            _bx(b, x + 0.04, x + 0.96, y - 1.0, y - 0.05 * ((k + j) % 2), z0 + 0.03, z0 + 2.97, dawn(abs(z0 + 1.5) / 27.0),
                collide=False)
        if k > 8:
            _bx(b, x + 0.3, x + 0.7, y - 0.9, y + 0.03, -27.0, 27.0, (WELD, LINEN)[k % 2], collide=False)
    _bx(b, BANK_E[1], CLOTH[0], y - 1.2, y, -27.0, 27.0, LINEN_D)
    for s in (-1.0, 1.0):
        _bx(b, BANK_E[1], 74.0, y - 1.6, y + 0.9, s * 29.0 - 1.2, s * 29.0 + 1.2, WALNUT)
        _bx(b, BANK_E[1], 74.0, y + 0.9, y + 1.3, s * 29.0 - 0.4, s * 29.0 + 0.4, STEEL, collide=False, material="metal")
    lo, hi = b.at(0.0, 0.0, -27.0), b.at(0.0, 0.0, 27.0)
    ox, oz = b.at(61.0, 0.0, 0.0)[0], b.at(0.0, 0.0, 0.0)[2]
    ident = c.machine("loom_beater", p=[ox, y, oz], reach=8.0, period=3.3, ph=0.0, half=27.0, h=16.0, th=1.6,
                      doors=[[-18.5, -11.5], [-3.5, 3.5], [11.5, 18.5]], dh=10.0, fling=[36.0, 21.0, 1.5],
                      c=[WALNUT_L, STEEL, BRASS, MADDER])
    c.node(53.0, y, 17.0)
    c.node(54.6, y, 15.0, WALK, m=ident)
    c.node(69.0, y, 15.0)


def _cloth(c: Course, rng: random.Random) -> None:
    """The cloth: the morning itself, coming off the loom a line at a time
    and running away over the front beam.  A kitten the size of a church has
    found it, and is batting balls of yarn across.  CP5 is off its north
    edge; over the front there is only the sky."""
    b = c.b
    y = LY
    x0, x1, z0, z1 = CLOTH
    for j in range(18):
        za = z0 + j * 3.0
        _bx(b, x0, x1, y - 1.2, y, za, za + 3.0, dawn(abs(za + 1.5) / 27.0))
    lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
    belt = c.machine("loom_belt", rect=[lo[0], hi[0], lo[2], hi[2]], y=y, v=[5.0, 0.0], cloth=1, c=[LINEN, WELD],
                     twist={"v": [7.5, 0.0]})
    for s in (-1.0, 1.0):
        # the selvedge, and the temples that keep the cloth its width
        _bx(b, x0, x1, y - 1.4, y + 0.02, s * 27.3 - 0.3, s * 27.3 + 0.3, LINEN, collide=False)
        for x in (76.0, 98.0):
            _bx(b, x - 1.0, x + 1.0, y - 2.2, y - 1.25, s * 28.6 - 3.0, s * 28.6 + 3.0, BRASS_D, material="metal", collide=False)
    # the front beam, the morning going over it
    b.cyl([x1 + 1.0, y - 5.02, 0.0], [10.0, 55.0, 10.0], "#ffc04a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _bx(b, x1 - 1.6, x1 + 2.6, y - 7.0, y - 1.25, -27.0, 27.0, WALNUT)
    for s in (-1.0, 1.0):
        b.cyl([x1 + 1.0, y - 5.02, s * 28.6], [13.0, 2.0, 13.0], BEECH, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        _bx(b, x1 - 1.4, x1 + 3.4, 36.0, y - 5.0, s * 31.0 - 0.9, s * 31.0 + 0.9, WALNUT, collide=False)
    b.rig("loom_dawn", x1 + 1.0, y, 0.0, w=54.0)
    # the balls: one lane, then another
    lanes = []
    for k, (x, col, dark, ph) in enumerate(((80.0, LEAF, LEAF_D, 0.0), (91.0, "#ff7a9a", MADDER, 1.7))):
        a, e = b.at(x, y, 33.0), b.at(x, y, -33.0)
        lanes.append(c.machine("loom_yarn", a=a, b=e, r=2.1, period=3.4, travel=2.0, ph=ph, c=[col, dark], cat=1))
    c.node(74.6, y, 12.6, WALK, m=[lanes[0], belt])
    c.node(85.4, y, 2.6, WALK, m=[lanes[1], belt])
    c.node(96.0, y, -14.0, WALK, m=belt)
    c.node(94.5, y, -29.6)
    b.rig("loom_kitten", 86.0, y - 5.4, 47.0, yaw=math.pi, lanes=lanes)
    # its cushion, on a bracket off the frame
    _bx(b, 64.6, 106.0, y - 9.4, y - 5.4, 33.6 + 4.6, 62.0, MADDER)
    _bx(b, 63.8, 106.8, y - 8.0, y - 6.8, 37.6, 62.6, WELD, collide=False)
    for x in (70.0, 100.0):
        _post(b, x, 50.0, -34.0, y - 9.4, 4.0)
        for z in (38.4, 61.8):
            b.sphere([64.8 if x < 80 else 105.8, y - 7.4, z], [3.4, 3.4, 3.4], WELD, collide=False)
    _bx(b, 74.0, 98.0, y - 5.42, y - 5.36, 41.0, 59.0, "#ff6a6a", collide=False)
    # the exit deck off the north edge, and the checkpoint on it
    c.deck(86.0, 102.0, -48.0, z0 - 0.6, y, colour=LINEN, trim=SAFFRON, skip=("z1",))
    _hem(b, 86.0, 102.0, -48.0, z0 - 0.6, y, SAFFRON, 1.0, skip=("z1",))
    for x in (88.0, 100.0):
        _post(b, x, -45.0, -34.0, y - 2.4, 3.6)
    c.checkpoint(94.5, y, -36.0, "the front beam", yaw=math.pi, r=5.6)
    c.power(88.6, y, -31.6)


def _treadle_room(c: Course, rng: random.Random) -> None:
    """Under the loom: the treadle room.  A plank floor between the great
    posts, boarded sides with windows, lamps; overhead the treadles going up
    and down on their cords, and on them two feet in knitted socks.  Drop
    through the heddles and you are down here: there is a rocket somebody
    left, the mice's own little loom, a dropped stitch to climb back up by,
    and a treadle that kicks like a mule at the east end."""
    b = c.b
    y = PIT
    x0, x1, z0, z1 = -84.0, 26.0, -31.0, 31.0
    _planks(b, x0, x1, z0, z1, y, "x", 4.0, tones=("#c88a48", "#b87a3c", "#d2974f"), seed=8)
    for x in (-70.0, -46.0, -8.0, 20.0):
        _bx(b, x - 1.6, x + 1.6, y - 5.0, y - 1.75, z0, z1, WALNUT)
    # a rag rug down the middle of it, two steps of a dais at the west end
    for k in range(30):
        _bx(b, -58.0 + k * 2.0, -56.0 + k * 2.0 - 0.1, y, y + 0.12, -6.0, 6.0, DAWN[(k * 3) % 10], collide=False)
    for s in (-1.0, 1.0):
        _fringe_flat(b, -58.0 if s < 0 else 2.0, s, y)
    _bx(b, x0, -74.0, y, y + 1.4, z0, z1, BEECH, studs=True)
    _bx(b, x0, -79.0, y + 1.4, y + 2.8, z0, z1, BEECH_L, studs=True)
    # the sides: boards to shoulder height, arches over them, open above
    for s in (-1.0, 1.0):
        z = s * 32.0
        for xa, xe in ((x0, AX - 4.0), (AX + 4.0, BX - 4.0), (BX + 4.0, CX - 4.0), (CX + 4.0, x1)):
            if xe - xa < 1.0:
                continue
            n = max(1, int((xe - xa) / 4.0))
            for k in range(n):
                xa_, xe_ = xa + k * (xe - xa) / n, xa + (k + 1) * (xe - xa) / n
                _bx(b, xa_ + 0.04, xe_ - 0.04, y, y + 7.0, z - 0.6, z + 0.6, ("#ff8a5a", "#ffa86a", "#ff9a62")[k % 3])
            _bx(b, xa, xe, y + 7.0, y + 7.8, z - 1.0, z + 1.0, WALNUT)
        _bx(b, x0 - 1.0, x0, y - 1.2, y + 12.0, s * 16.0 - 15.0, s * 16.0 + 15.0, "#ff9a62")
    _bx(b, x0 - 1.0, x0, y + 12.0, y + 13.0, -31.0, 31.0, WALNUT)
    # lamps down both sides, and along the rug
    for x in (-66.0, -54.0, -14.0, 2.0, 22.0):
        for s in (-1.0, 1.0):
            # each on a bracket off the long rail
            _bx(b, x - 0.4, x + 0.4, 35.2, 36.2, min(s * 25.4, s * 31.5), max(s * 25.4, s * 31.5), WALNUT, collide=False)
            _lamp(b, x, 35.2, s * 26.4, 3.0, "#ffdf90", 1.3)
    # the treadles overhead: hinged on a bar at the west end
    _bx(b, -40.0, -38.0, 30.0, 32.0, -28.0, 28.0, IRON, material="metal")
    for s in (-1.0, 1.0):
        _bx(b, -40.6, -37.4, y, 32.6, s * 27.0 - 1.4, s * 27.0 + 1.4, WALNUT)
    b.rig("loom_treadles", -39.0, 31.0, 0.0, len=52.0, n=10)
    # the loom's weights, stones on cords, hung in a row either side
    for k in range(9):
        for s in (-1.0, 1.0):
            _bx(b, -73.4 + k * 3.6, -72.4 + k * 3.6, y + 7.8, y + 8.0, s * 30.8 - 0.3, s * 30.8 + 0.3, IRON, collide=False)
    # the dropped stitch: a ladder of loops up to the warp's edge
    sx, sz = -46.0, -27.4
    _bx(b, sx - 4.0, sx + 4.0, y, LY - 1.4, sz - 2.6, sz - 0.6, "#ff9a62")
    _planks(b, sx - 4.0, sx + 4.0, sz - 2.6, -24.9, LY, "x", 2.6, seed=3)
    c.climb(sx, sz - 0.6, y, LY, "z+", width=5.0, speed=16.0, wall=0.0, line=False, look="loom_strip",
            c=[RED_THREAD, LINEN])
    _sign(b, sx + 8.6, y + 9.6, -31.2, "OOPS. ONE DROPPED STITCH", 8.0, 2.4, "z+", LINEN, MADDER_D)
    # the kicking treadle: a pad on a sprung board
    px, pz = 8.4, 24.6
    _bx(b, px - 5.0, px + 4.4, y, y + 0.8, pz - 3.6, pz + 3.6, WALNUT_L)
    c.pad(px, y + 0.8, pz, up=70.0, forward=9.4, yaw=math.pi / 2.0, r=2.8)
    _sign(b, 22.0, y + 6.0, 19.0, "THIS TREADLE KICKS", 6.4, 2.6, "x-", MADDER, LINEN, post=3.4)
    # the mice, in a cotton reel house by the north wall, weaving the sunset
    mx, mz = -20.0, 24.0
    _bx(b, mx - 7.0, mx + 7.0, y, y + 1.2, mz - 5.0, mz + 5.0, LEAF, studs=True)
    b.rig("loom_mice", mx, y + 1.2, mz, yaw=math.pi)
    _spool(b, mx + 9.0, y + 6.0, mz + 1.6, 3.0, 6.0, WELD, SAFFRON, seed=1)
    _sign(b, mx - 0.4, y + 9.4, 31.2, "THE NIGHT SHIFT - SUNSETS WOVEN HERE", 10.0, 2.4, "z-", INDIGO_D, WELD)
    b.rig("loom_hammock", -66.0, y + 1.4, 20.0, seed=1)
    c.power(-52.0, y, 0.0)


def _fringe_flat(b: ArenaArea, x: float, s: float, y: float) -> None:
    for k in range(11):
        b.box([x + s * 0.7, y + 0.06, -5.6 + k * 1.12], [1.4, 0.1, 0.5], LINEN, collide=False)


# ========================================================== the needle forest
TOMATO = (113.0, 48.0, -58.0)                        # the middle of its felt top
CUSHION = (150.0, 57.0, -58.0)
EYE_X = 131.6                                        # where the needle hangs, eye down the line


def _pincushion(b: ArenaArea, x: float, y: float, z: float, r: float, colour: str, dark: str, felt: str,
                deep: float) -> None:
    """A pincushion: a squashed ball of stuffing gathered in with cord, a felt
    top to stand on (as wide as it is solid)."""
    b.cyl([x, y - 0.6, z], [r * 2.0, 1.2, r * 2.0], felt, studs=True)
    b.cyl([x, y - 1.4, z], [r * 2.16, 0.8, r * 2.16], dark, collide=False)
    b.sphere([x, y - 1.4 - deep * 0.5, z], [r * 2.9, deep * 1.25, r * 2.9], colour, collide=False)
    for k in range(8):
        a = k / 8.0 * math.tau
        for j, (rr, yy) in enumerate(((1.24, -0.12), (1.43, -0.36), (1.44, -0.62), (1.22, -0.88))):
            b.box([x + math.cos(a) * r * rr, y - 1.4 + deep * yy, z + math.sin(a) * r * rr], [1.1, deep * 0.3, 1.1], dark,
                  r=[0.0, -a, (0.5, 0.12, -0.12, -0.5)[j]], collide=False)


def _pin(b: ArenaArea, x: float, y: float, z: float, foot: float, colour: str, r: float = 1.6, lean: float = 0.0,
         flat: bool = False) -> None:
    """A dressmaker's pin standing in something at ``foot``, its head at
    ``y``: a bead, or flat enough to stand on."""
    if flat:
        b.cyl([x, y - 0.5, z], [r * 2.0, 1.0, r * 2.0], colour, studs=True)
        b.cyl([x, y - 1.2, z], [r * 1.5, 0.5, r * 1.5], STEEL, collide=False, material="metal")
        b.box([x, (y - 1.4 + foot) / 2.0, z], [0.9, y - 1.4 - foot, 0.9], STEEL, material="metal")
        return
    b.box([x, (y + foot) / 2.0, z], [0.44, y - foot, 0.44], STEEL, r=[lean, 0.0, lean * 0.6], collide=False, material="metal")
    n = y - foot
    b.sphere([x - math.sin(lean * 0.6) * n / 2.0, y, z + math.sin(lean) * n / 2.0], [r * 2.0, r * 2.0, r * 2.0], colour,
             collide=False)


def _needles(c: Course, rng: random.Random) -> None:
    """The needle forest: a tomato of a pincushion that throws you, the great
    needle hanging on the red thread with its eye in your way (through it),
    a patchwork cushion to come down on, and flat-headed pins on to the
    table.  Its strawberry is full of emery; that is what it is for."""
    b = c.b
    x, y, z = TOMATO
    _pincushion(b, x, y, z, 10.6, "#f0402e", "#b8201c", LEAF, 13.0)
    # its leaves, lying out over the edge, and the stalk's loop
    for k in range(6):
        a = k / 6.0 * math.tau + 0.4
        b.box([x + math.cos(a) * 10.8, y - 0.9, z + math.sin(a) * 10.8], [5.0, 0.5, 2.6], LEAF_D, r=[0.0, -a, -0.3],
              collide=False)
    for px, pz in ((x - 4.0, z - 5.0), (x + 4.0, z + 5.0)):
        _post(b, px, pz, -34.0, y - 17.0, 2.6)
    _bx(b, x - 6.0, x + 6.0, y - 17.0, y - 15.0, z - 6.0, z + 6.0, WALNUT)
    # the strawberry on its cord
    _cord(b, (x + 12.0, y - 6.0, z - 6.0), (x + 17.0, y - 15.0, z - 10.0), 0.4, LEAF)
    b.sphere([x + 17.4, y - 19.0, z - 10.4], [7.0, 8.4, 7.0], "#ff4a58", collide=False)
    b.cyl([x + 17.4, y - 15.2, z - 10.4], [5.6, 0.8, 5.6], LEAF, collide=False)
    for k in range(9):
        a = k * 2.4
        b.box([x + 17.4 + math.cos(a) * 3.3, y - 17.4 - (k % 3) * 1.5, z - 10.4 + math.sin(a) * 3.3], [0.4, 0.5, 0.4], WELD,
              collide=False)
    # pins round the rim of it
    for k, (a, h) in enumerate(((0.9, 9.0), (1.5, 6.5), (2.2, 10.0), (3.9, 7.5), (4.7, 11.0), (5.4, 7.0))):
        px, pz = x + math.cos(a) * 9.0, z + math.sin(a) * 9.0
        if abs(pz - z) < 4.0 and px > x:
            continue
        _pin(b, px, y + h, pz, y - 3.0, (WELD, TEAL, "#ffffff", VIOLET, ROSE, SAFFRON)[k], 1.1, lean=0.0)
    c.node(94.5, LY, -43.6)
    c.node(98.0, LY, -46.0, JUMP)
    c.node(107.0, y, -55.6)
    # the throw: along x, through the eye
    c.pad(x, y + 0.02, z, up=50.0, forward=9.0, yaw=math.pi / 2.0, r=3.2)
    c.node(x, y, z, PAD)
    # ---- the needle: hung by its eye from the red thread, straight down
    ex, nz = EYE_X, z
    ey0, ey1, half = 59.6, 79.0, 6.4                 # the hole: from, to, half as wide
    for s in (-1.0, 1.0):
        _bx(b, ex - 1.1, ex + 1.1, ey0, ey1, nz + s * (half + 1.3) - 1.3, nz + s * (half + 1.3) + 1.3, STEEL,
            material="metal")
        _bx(b, ex - 1.1, ex + 1.1, ey1, ey1 + 1.6, nz + s * (half - 0.6) - 1.4, nz + s * (half - 0.6) + 1.4, STEEL,
            material="metal", collide=False)
    _bx(b, ex - 1.1, ex + 1.1, ey1 + 1.6, ey1 + 4.0, nz - 5.6, nz + 5.6, STEEL, material="metal")
    _bx(b, ex - 1.1, ex + 1.1, ey1 + 4.0, ey1 + 5.4, nz - 2.8, nz + 2.8, STEEL, material="metal")
    _bx(b, ex - 1.1, ex + 1.1, ey0 - 2.4, ey0, nz - half - 1.4, nz + half + 1.4, STEEL, material="metal")
    wide = 5.6
    top = ey0 - 2.4
    for k in range(7):                                # the shaft, drawn down to its point
        h = 9.0
        _bx(b, ex - 1.0 + k * 0.08, ex + 1.0 - k * 0.08, top - h, top, nz - wide, nz + wide, STEEL if k % 2 == 0 else "#e2e8f0",
            material="metal")
        top -= h
        wide *= 0.74
    # the thread it hangs by, from the beater's post to the sewing machine's arm
    knot = (ex, ey1 + 1.2, nz)
    _cord(b, (DX + 2.0, 90.0, -SPLIT), knot, 0.8, RED_THREAD)
    _cord(b, knot, (131.0, 96.6, -112.0), 0.8, RED_THREAD)
    b.box([ex, ey1 + 1.0, nz], [3.0, 1.4, 1.8], RED_THREAD, collide=False)
    b.rig("loom_glint", ex, (ey0 + ey1) / 2.0, nz, h=ey1 - ey0, w=half * 2.0)
    # ---- the patchwork cushion
    x, y, z = CUSHION
    _pincushion(b, x, y, z, 12.0, "#5a78ff", INDIGO_D, LINEN, 12.0)
    tones = (ROSE, WELD, TEAL, SAFFRON, "#ffffff", VIOLET, LEAF, MADDER, "#8ab4ff")
    for i in range(5):
        for j in range(5):
            px, pz = x - 7.6 + i * 3.8, z - 7.6 + j * 3.8
            if math.hypot(px - x, pz - z) > 9.6:
                continue
            _bx(b, px - 1.8, px + 1.8, y, y + 0.06, pz - 1.8, pz + 1.8, tones[(i * 4 + j * 7) % 9], collide=False)
    for px, pz in ((x - 5.0, z + 5.0), (x + 5.0, z - 5.0)):
        _post(b, px, pz, -34.0, y - 16.4, 2.8)
    _bx(b, x - 7.0, x + 7.0, y - 16.4, y - 14.4, z - 7.0, z + 7.0, WALNUT)
    c.node(x - 1.0, y, z)
    c.power(x + 5.0, y, z + 4.0)
    # ---- the flat pins, stuck in a long bolster
    pins = ((153.0, 58.2, -72.4, ROSE), (150.4, 59.2, -83.2, WELD))
    c.node(x + 1.6, y, z - 8.4, JUMP)
    for px, py, pz, col in pins:
        _pin(b, px, py, pz, 41.4, col, 4.4, flat=True)
        c.node(px, py, pz, JUMP)
    _bx(b, 146.6, 157.4, 36.0, 41.4, -88.0, -68.0, TEAL)
    for zz in (-88.0, -68.0):
        b.cyl([152.0, 38.7, zz], [10.0, 1.6, 10.0], "#8ae0d6", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for zz in (-83.0, -78.0, -73.0):
        _bx(b, 146.4, 157.6, 35.9, 41.5, zz - 0.3, zz + 0.3, LINEN, collide=False)
    _post(b, 152.0, -78.0, -34.0, 36.0, 3.0)
    # the rest of the forest: needles and pins hung and stuck at every height
    for k in range(16):
        a = rng.uniform(0.0, math.tau)
        px = 134.0 + math.cos(a) * rng.uniform(26.0, 40.0)
        pz = -52.0 + math.sin(a) * rng.uniform(14.0, 24.0)
        if px > 170.0 or px < 104.0 or abs(pz + 58.0) < 13.0 or (pz < -64.0 and 138.0 < px < 164.0) or pz > -32.0 or pz < -72.0:
            continue
        h = rng.uniform(26.0, 52.0)
        ytop = rng.uniform(52.0, 92.0)
        b.box([px, ytop - h / 2.0, pz], [0.9, h, 1.5], STEEL, collide=False, material="metal")
        b.box([px, ytop - 3.0, pz], [0.94, 3.6, 0.6], "#5a5a6a", collide=False)
        b.cone([px, ytop - h - 1.6, pz], [0.9, 3.4, 0.9], STEEL, collide=False, r=[math.pi, 0.0, 0.0], material="metal")
        _cord(b, (px, ytop - 2.0, pz), (px + rng.uniform(-14.0, 14.0), 128.0, pz + rng.uniform(-10.0, 10.0)), 0.22,
              DAWN[k % 10])


# ========================================================= the sewing machine
SEAM = (104.0, 158.0, -101.0, -87.0)                 # the strip of cloth being stitched
SY = 60.0


def _sewing(c: Course) -> None:
    """The sewing machine: black and gold, as big as an engine shed, its arm
    across the way and nobody at the wheel.  The cloth runs under it and
    you with it; the needle comes down left, right, left (it is set to
    zig-zag), so go by on the side it has just left.  CP6, the hem."""
    b = c.b
    y = SY
    x0, x1, z0, z1 = SEAM
    zc = (z0 + z1) / 2.0
    black, sheen = "#26222e", "#3a3444"
    # the bed, its gold edge, the table it stands on
    _bx(b, 100.0, 160.0, y - 2.4, y - 1.2, -127.0, -84.0, black)
    _bx(b, 99.7, 160.3, y - 2.0, y - 1.6, -127.3, -83.7, BRASS, collide=False, material="metal")
    _bx(b, 102.0, 158.0, y - 5.4, y - 2.4, -125.0, -86.0, WALNUT)
    for x in (106.0, 154.0):
        for z in (-121.0, -90.0):
            _post(b, x, z, -34.0, y - 5.4, 4.4)
    # the wrought iron between the legs, and the works' name in it
    letters(b, 130.0, y - 10.4, -89.4, "THE NIPPER", 4.0, WALNUT_D, BRASS, facing="z+", depth=0.3)
    _bx(b, 108.0, 152.0, y - 8.0, y - 7.4, -90.4, -89.4, IRON, collide=False, material="metal")
    _bx(b, 108.0, 152.0, y - 13.4, y - 12.8, -90.4, -89.4, IRON, collide=False, material="metal")
    # the cloth: indigo, a madder seam up the middle where it has been sewn
    _bx(b, x0, x1, y - 1.2, y, z0, z1, "#4a68f0")
    lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
    feed = c.machine("loom_belt", rect=[lo[0], hi[0], lo[2], hi[2]], y=y, v=[-6.0, 0.0], seam=b.at(130.0, 0.0, 0.0)[0],
                     c=["#6a86ff", MADDER, LINEN], twist={"v": [-9.0, 0.0]})
    for s, zz in ((-1.0, z0), (1.0, z1)):
        _bx(b, x0, x1, y - 1.25, y + 0.03, zz - 0.35, zz + 0.35, LINEN, collide=False)
    # the pillar, the arm, the head over the cloth
    _bx(b, 121.0, 139.0, y - 1.2, y + 38.0, -126.0, -112.0, black)
    _bx(b, 119.6, 140.4, y - 1.2, y + 3.0, -127.0, -110.6, black)
    _bx(b, 122.6, 137.4, y + 21.0, y + 36.0, -112.0, z1 + 1.4, black)
    _bx(b, 124.0, 136.0, y + 36.0, y + 37.4, -111.4, z1 - 2.0, sheen)
    _bx(b, 121.4, 138.6, y + 15.4, y + 38.4, zc - 6.4, zc + 6.4, black)
    _bx(b, 121.0, 139.0, y + 34.4, y + 35.4, zc - 6.8, zc + 6.8, BRASS, collide=False, material="metal")
    _bx(b, 121.0, 139.0, y + 17.0, y + 18.0, zc - 6.8, zc + 6.8, BRASS, collide=False, material="metal")
    # the gold work on it
    for sx, face in ((121.3, "x-"), (138.7, "x+")):
        part = b.box([sx, y + 26.2, zc], [12.0, 14.6, 0.3], black, r=[0.0, math.pi / 2.0 if face == "x+" else -math.pi / 2.0, 0.0],
                     collide=False)
        part["dec"] = "loom_filigree"
    for sx, turn in ((122.5, -math.pi / 2.0), (137.5, math.pi / 2.0)):
        for k in range(2):
            part = b.box([sx, y + 28.6, -108.4 + k * 0.0 + k * 7.0], [6.8, 12.0, 0.24], black, r=[0.0, turn, 0.0], collide=False)
            part["dec"] = "loom_filigree"
    for sx, turn in ((120.9, -math.pi / 2.0), (139.1, math.pi / 2.0)):
        part = b.box([sx, y + 20.0, -119.0], [12.0, 26.0, 0.3], black, r=[0.0, turn, 0.0], collide=False)
        part["dec"] = "loom_filigree"
    part = b.box([130.0, y + 26.0, zc + 6.5], [16.0, 14.0, 0.3], black, collide=False)
    part["dec"] = "loom_nipper"
    # spool on top, tension disc, the wheel at the back: the browser turns them
    b.rig("loom_sewing", 130.0, y, zc, top=37.4, back=-126.0 - zc)
    # the needle: left, right
    stab = c.machine("loom_needle", spots=[[b.at(130.0, 0.0, zc - 3.6)[0], b.at(0.0, 0.0, zc - 3.6)[2]],
                                           [b.at(130.0, 0.0, zc + 3.6)[0], b.at(0.0, 0.0, zc + 3.6)[2]]],
                     y=y, w=5.6, d=6.0, up=11.5, th=9.0, period=1.15, n=1, hit="knock", c=[STEEL, BRASS, MADDER])
    # the edge guides, so that nobody goes round it
    for z in (z0 + 0.2, z1 - 0.2):
        _bx(b, 124.0, 136.0, y, y + 6.5, z - 0.6, z + 0.6, BRASS, material="metal")
        _bx(b, 123.9, 136.1, y + 6.5, y + 7.1, z - 0.7, z + 0.7, BRASS_D, collide=False, material="metal")
    c.node(149.6, y, zc + 1.0, WALK, m=feed)
    c.node(141.0, y, zc - 3.6, WALK, m=[stab, feed])
    c.node(118.0, y, zc - 3.6, WALK, m=feed)
    # the hem: the end of the table, where the cloth folds under
    c.deck(88.0, x0, -103.0, -85.0, y, colour=LINEN, trim=MADDER, skip=("x1",), under=False)
    _bx(b, 88.8, 100.0, y - 2.4, y - DECK_T, -102.2, -85.8, WALNUT_D, collide=False)
    _hem(b, 88.0, x0, -103.0, -85.0, y, MADDER, 1.0, skip=("x1",))
    for z in (-100.0, -88.0):
        _post(b, 92.0, z, -34.0, y - 2.4, 3.4)
    c.checkpoint(96.0, y, zc, "the hem", yaw=-math.pi / 2.0, r=5.4)
    c.power(91.6, y, -100.0)


# ============================================================ the button bridge
def _buttons(c: Course) -> None:
    """The button bridge: four buttons sliding on two threads from the hem to
    the castle, there and back; each brings you to where the next one sets
    off from.  The threads go up, and so do they."""
    b = c.b
    a = (79.6, 61.6, -90.4)
    e = (6.4, 87.6, -61.4)
    dx, dy, dz = e[0] - a[0], e[1] - a[1], e[2] - a[2]
    span = math.hypot(dx, dz)
    ux, uz = dx / span, dz / span
    n, hop = 4, 9.4
    ride = (span - (n - 1) * hop) / n
    climb = 3.4                                      # what each ride goes up; the hops share the rest
    step = (dy - n * climb) / (n - 1)
    looks = ((ROSE, "#ffb0c4", 4), ("#eef6ff", "#c4e6ee", 2), (WELD, SAFFRON, 4), (TEAL, "#8ae8dc", 2))
    trip = math.hypot(ride, climb) / 11.0
    dwell = 1.35
    c.node(90.6, SY, -93.0)
    ids = []
    for k in range(n):
        s0 = k * (ride + hop)
        y0 = a[1] + k * (climb + step)
        p = (a[0] + ux * s0, y0, a[2] + uz * s0)
        q = (a[0] + ux * (s0 + ride), y0 + climb, a[2] + uz * (s0 + ride))
        ident = c.mover([p, q], size=(8.4, 8.4), speed=11.0, dwell=dwell, phase=0.0 if k % 2 == 0 else dwell + trip,
                        line=k == 0, start=(88.8, SY, -92.6), board=JUMP, leave=JUMP, look="loom_button",
                        c=[looks[k][0], looks[k][1], BRASS, WALNUT], holes=looks[k][2], along=[round(ux, 4), round(uz, 4)])
        m = c.extra["machines"][ident]
        m["body"] = [[0.0, 0.0, 8.8, 5.6, -1.2, 0.0], [0.0, 0.0, 5.6, 8.8, -1.2, 0.0]]
        if k:
            c.ride(ident, None, JUMP)
        ids.append(ident)
    # the two threads they run on, hem post to castle post
    for s in (-1.0, 1.0):
        ox, oz = -uz * s * 1.5, ux * s * 1.5
        back, on = 9.5, 8.0
        slope = dy / span
        _cord(b, (a[0] - ux * back + ox, a[1] - slope * back - 0.9, a[2] - uz * back + oz),
              (e[0] + ux * on + ox, e[1] + slope * on - 0.9, e[2] + uz * on + oz), 0.5, RED_THREAD if s < 0 else LINEN)
    # the landing at the castle's north door
    c.deck(-16.0, 8.0, -58.0, -38.0, PR, colour=LINEN, trim=MADDER, skip=("z1",))
    _hem(b, -16.0, 8.0, -58.0, -38.4, PR, MADDER, 1.1, skip=("z1",))
    _bx(b, -9.4, 1.4, PR - DECK_T, PR, -38.0, -36.0, LINEN_D)
    for x in (-13.0, 5.0):
        _brace(b, (x, 72.0, -38.4), (x, 87.4, -55.0), 2.4)
        _bx(b, x - 1.3, x + 1.3, 85.6, 87.6, -56.6, -38.2, WALNUT, collide=False)
    c.node(0.6, PR, -53.4)
    c.checkpoint(-4.0, PR, -49.0, "the pattern room", yaw=0.0, r=5.4)
    c.power(-12.6, PR, -54.0)
    _sign(b, 12.0, PR + 4.2, -40.2, "LOST: ONE BUTTON. REWARD.", 7.0, 3.2, "z-", LINEN, MADDER_D)
    # the gap where the lost one was: a loose loop of thread on the hem's rail
    b.rig("loom_hands", -13.4, PR, -44.0, yaw=math.pi, job="wave", seed=8)


# ============================================================ the pattern room
CARDS = (-24.0, 10.0, -24.0, 16.0)                   # the floor the punched cards run over
CEIL = 112.8
# what is punched in each card: which of its five columns are holes
PUNCHED = ((0, 1, 3), (1, 2, 4), (0, 2, 3), (1, 3, 4), (0, 1, 4), (0, 2, 4), (2, 3), (1, 2, 3))


def _pattern_room(c: Course, rng: random.Random) -> None:
    """The pattern room, in the top of the castle: the chain of punched
    cards that tells the harps what the morning looks like comes up over one
    roller and goes down over the other, and the floor between them is it --
    it runs at you, and what is a hole is a hole, with the loom at work
    forty feet under it.  Hooks and needles read the cards up both sides."""
    b = c.b
    y = PR
    x0, x1, z0, z1 = CARDS
    wx0, wx1, wz = -34.0, 18.0, 38.0
    # the floor round the cards
    under = y - DECK_T
    for xa, xe, za, ze, s in ((wx0 + 8.0, x1, -wz + 2.0, z0, 1), (wx0 + 8.0, x1, z1, wz - 2.0, 2)):
        _planks(b, xa, xe, za, ze, y, "x", 2.4, tones=(BEECH, BEECH_L), seed=s)
    for za, ze in ((-30.0, z0), (z1, 30.0)):
        _bx(b, wx0 + 2.0, wx0 + 8.0, under, y, za, ze, BEECH, studs=True)
        _bx(b, x1, wx1 - 2.0, under, y, za, ze, BEECH, studs=True)
    _bx(b, wx0 + 2.0, x0, under, y, z0, z1, WALNUT_L)
    _bx(b, x1, wx1 - 2.0, under, y, z0, z1, WALNUT_L)
    # beams under it, along the sides of the opening
    for x in (x0 - 1.0, x1 + 1.0):
        _bx(b, x - 1.0, x + 1.0, under - 3.0, under, z0, z1, WALNUT, collide=False)
    # ---- the walls, between the posts
    door = (-9.4, 1.4, y, y + 12.0)
    _wall(b, "z", -wz + 1.0, wx0 + 8.0, x1, y, CEIL, 2.0, LINEN, [door, (-23.0, -13.0, y + 3.0, y + 17.0)])
    _window(b, "z", -wz + 1.0, -23.0, -13.0, y + 3.0, y + 17.0, 2.0, (WELD, "#ff8a4a", ROSE))
    sw = [(-23.0, -13.0), (-10.0, 0.0), (2.0, 9.4)]
    _wall(b, "z", wz - 1.0, wx0 + 8.0, x1, y, CEIL, 2.0, LINEN, [(u0, u1, y + 4.0, y + 18.0) for u0, u1 in sw])
    for (u0, u1), panes in zip(sw, ((INDIGO, VIOLET, ROSE), (ROSE, SAFFRON, WELD), (WELD, "#fff0c0"))):
        _window(b, "z", wz - 1.0, u0, u1, y + 4.0, y + 18.0, 2.0, panes)
    ww = [(-27.0, -17.0), (-14.0, -4.0), (-1.0, 9.0), (18.0, 28.0)]
    _wall(b, "x", wx0 + 1.0, -30.0, 30.0, y, CEIL, 2.0, LINEN, [(u0, u1, y + 15.4, y + 21.4) for u0, u1 in ww[:3]]
          + [(ww[3][0], ww[3][1], y + 5.0, y + 19.0)])
    for u0, u1 in ww[:3]:
        _window(b, "x", wx0 + 1.0, u0, u1, y + 15.4, y + 21.4, 2.0, ("#ffd84a", "#ff9238"))
    _window(b, "x", wx0 + 1.0, ww[3][0], ww[3][1], y + 5.0, y + 19.0, 2.0, (TEAL, "#8ad8ff", INDIGO))
    exit_ = (18.4, 27.6, y, y + 10.0)
    _wall(b, "x", wx1 - 1.0, -30.0, 30.0, y, CEIL, 2.0, LINEN, [exit_])
    # its frame outside
    for yy in (y - 0.6, y + 12.8, CEIL - 0.6):
        _bx(b, wx0 - 0.4, wx0, yy - 0.6, yy + 0.6, -30.0, 30.0, WALNUT, collide=False)
        for s in (-1.0, 1.0):
            if s < 0 and yy < y:
                continue
            _bx(b, wx0 + 8.0, x1, yy - 0.6, yy + 0.6, s * (wz + 0.2) - 0.2, s * (wz + 0.2) + 0.2, WALNUT, collide=False)
    for u in (-9.9, 1.9):
        _bx(b, u - 0.5, u + 0.5, y, y + 12.4, -wz - 0.7, -wz, MADDER)
    _bx(b, -10.4, 2.4, y + 12.4, y + 13.6, -wz - 0.7, -wz, MADDER)
    letters(b, -4.0, y + 17.4, -wz, "PATTERN ROOM", 2.7, LINEN, MADDER_D, facing="z-", depth=0.2)
    # the ceiling (its top is a ledge, and the foot of the attic), ribs under it
    _bx(b, wx0 + 8.0, x1, CEIL, CEIL + DECK_T, -wz, wz, WALNUT_L)
    _bx(b, wx0, wx0 + 8.0, CEIL, CEIL + DECK_T, -30.0, 30.0, WALNUT_L)
    for k in range(7):
        z = -30.0 + k * 10.0
        _bx(b, wx0 + 8.2, x1 - 0.2, CEIL - 1.4, CEIL, z - 0.7, z + 0.7, WALNUT, collide=False)
    # ---- the chain of cards
    lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
    ident = c.machine("loom_cards", rect=[lo[0], hi[0], lo[2], hi[2]], y=y, v=5.5, pitch=10.0, hole=[5.8, 5.4],
                      cols=5, punched=[list(p) for p in PUNCHED], h=0.5, c=["#ffe9c0", MADDER, BRASS, WALNUT])
    for z in (z0, z1):
        _bx(b, x0 - 0.1, x1 + 0.1, y, y + 0.12, z - 0.5, z + 0.5, BRASS, collide=False, material="metal")
    b.rig("loom_beams", (x0 + x1) / 2.0, y, (z0 + z1) / 2.0, mid=ident, foot=LY + 0.4)
    # the cabinets the hooks work in, either side, so there is only the one way over
    for s, xa, xe in ((-1.0, wx0 + 2.0, x0 - 0.4), (1.0, x1 + 0.4, wx1 - 2.0)):
        _bx(b, xa, xe, y, y + 1.4, z0 + 0.4, z1 - 0.4, WALNUT)
        _bx(b, xa + (0.0 if s < 0 else 1.4), xe - (1.4 if s < 0 else 0.0), y + 1.4, y + 12.0, z0 + 0.4, z1 - 0.4, "#c23a3a")
        _bx(b, xa, xe, y + 12.0, y + 13.4, z0 + 0.4, z1 - 0.4, WALNUT)
        face = xe if s < 0 else xa
        for k in range(6):
            z = z0 + 1.0 + k * (z1 - z0 - 2.0) / 5.0
            _bx(b, face - 1.0 if s < 0 else face, face if s < 0 else face + 1.0, y + 1.4, y + 12.0, z - 0.4, z + 0.4, BRASS,
                material="metal")
        b.rig("loom_hooks", face - 0.7 if s < 0 else face + 0.7, y + 6.7, (z0 + z1) / 2.0, len=z1 - z0 - 4.0, side=-s,
              n=19, seed=s)
    # spare cards on the south wall and in stacks, the desk they are punched at
    for k in range(3):
        _card(b, -31.6, y + 2.0 + k * 0.5, 22.0 + (k % 2) * 0.6, 0.0, flat=True)
    _bx(b, -31.9, -27.6, y, y + 2.0, 17.6, 26.6, WALNUT)
    _bx(b, -24.6, -15.4, y + 3.4, y + 4.2, 31.0, 35.0, BEECH_L)
    for xx in (-23.8, -16.2):
        _bx(b, xx - 0.6, xx + 0.6, y, y + 3.4, 31.6, 34.4, WALNUT)
    _bx(b, -23.0, -17.0, y + 4.2, y + 4.4, 31.6, 34.4, "#ffe9c0", collide=False)
    b.rig("loom_punch", -20.0, y + 4.4, 33.0)
    b.rig("loom_hands", -20.0, y, 28.8, yaw=0.0, job="punch", seed=9)
    # the one who was here first: on strike, in the corner
    b.rig("loom_spider", -28.6, y + 11.0, 26.6)
    _sign(b, -31.7, y + 5.0, 13.4 + 16.2, "HAND MADE SINCE ALWAYS", 5.0, 3.4, "x+", LINEN, INDIGO_D)
    for x in (-19.0, 5.0):
        for z in (-31.0, 27.0):
            _lamp(b, x, CEIL - 0.0, z, 5.0, "#ffe6a0", 1.4)
    b.rig("loom_motes", -7.0, y + 10.0, -4.0, w=40.0, h=18.0, d=60.0, n=26, c="#fff2d0")
    c.node(-4.0, y, -34.0)
    c.node(-4.0, y, z0 - 1.6, WALK, m=ident)
    c.node(-1.0, y, z1 + 2.4)
    c.node(8.0, y, 23.0)


def _card(b: ArenaArea, x: float, y: float, z: float, yaw: float, flat: bool = False) -> None:
    """A spare punched card, lying on a stack."""
    b.box([x + 1.8, y + 0.15, z], [3.8, 0.24, 7.6], "#ffe9c0", collide=False)
    for i in range(3):
        for j in range(5):
            if (i * 5 + j * 3) % 4 == 0:
                continue
            b.box([x + 0.8 + i * 1.0, y + 0.29, z - 2.8 + j * 1.4], [0.5, 0.05, 0.7], WALNUT_D, collide=False)


# ================================================================ the tapestry
LEDGES = ((18.0, 24.0, 102.0), (12.0, 18.0, 114.0))   # x from, x to, height


def _picture(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, name: str) -> None:
    """One of the tapestry's pictures on a face that looks east: the course it
    is of, in cross stitch, in a woven border."""
    b.box([x + 0.1, y, z], [w + 1.0, h + 1.0, 0.2], WELD, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.box([x + 0.16, y, z], [w + 0.5, h + 0.5, 0.22], MADDER_D, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    part = b.box([x + 0.24, y, z], [w, h, 0.24], LINEN, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    part["dec"] = "loom_x_" + name


def _tapestry(c: Course) -> None:
    """The front of the castle: three storeys of it, each set back from the
    one under, hung with a tapestry of everywhere else the race has been --
    and three strips of it loose enough to run up.  Somebody is still
    sewing: mind the needle.  Forty units under your heels is the cloth."""
    b = c.b
    y = PR
    # the gallery it is hung over
    c.deck(24.0, 35.0, -38.0, 34.0, y, colour=LINEN, trim=MADDER, skip=("x0",))
    _hem(b, 24.0, 35.0, -38.0, 34.0, y, MADDER, 1.0, skip=("x0",))
    _fringe(b, 35.24, -37.6, 35.24, 33.6, y - 0.6, DAWN[1:9], 4.0, 1.4)
    for z in (-34.0, -12.0, 12.0, 30.0):
        _brace(b, (19.0, 78.0, z), (33.4, 87.4, z), 2.0)
        _bx(b, 18.0, 34.4, 86.6, 88.0, z - 1.0, z + 1.0, WALNUT, collide=False)
    _rail(b, 34.4, -37.4, 34.4, 33.4, y, BRASS)
    _rail(b, 24.8, 33.4, 33.2, 33.4, y, BRASS)
    _rail(b, 24.8, -37.4, 33.2, -37.4, y, BRASS)
    # tier one, a passage through it for the door
    (a0, a1, ya), (b0, b1, yb) = LEDGES
    base = "#b4283c"
    _wall(b, "x", (a0 + a1) / 2.0, -38.0, 38.0, y - DECK_T, ya - DECK_T, a1 - a0, base, [(18.4, 27.6, y, y + 10.0)])
    _bx(b, a0, a1, y - DECK_T, y, 18.4, 27.6, LINEN_D)
    _planks(b, a0, a1, -38.0, 38.0, ya, "z", 3.0, tones=(BEECH_L, BEECH), seed=9)
    for z in (17.7, 28.3):
        _bx(b, a1, a1 + 0.7, y, y + 10.6, z - 0.7, z + 0.7, WELD)
    _bx(b, a1, a1 + 0.7, y + 10.0, y + 11.0, 17.0, 29.0, WELD)
    # tier two and tier three
    _bx(b, 12.0, 17.96, CEIL, yb, -30.0, 30.0, base)
    _planks(b, b0 - 0.0, b1, -30.0, 30.0, yb + 0.02, "z", 3.0, tones=(BEECH_L, BEECH), t=0.6, seed=10)
    _bx(b, 8.0, b0, yb, TOP - DECK_T, -30.0, 30.0, base)
    part = _bx(b, 18.0, 18.12, ya, CEIL + 0.4, -29.9, 29.9, base, collide=False)
    for s in (-1.0, 1.0):
        _bx(b, -26.0, 10.0, CEIL + DECK_T, TOP - DECK_T, s * 36.0 - 2.0, s * 36.0 + 2.0, LINEN)
        for k in range(3):
            xx = -20.0 + k * 11.0
            b.cyl([xx, 120.0, s * 38.05], [7.0, 0.5, 7.0], (ROSE, WELD, TEAL)[k], r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            for hx, hy in ((-1.2, 1.2), (1.2, 1.2), (-1.2, -1.2), (1.2, -1.2)):
                b.cyl([xx + hx, 120.0 + hy, s * 38.1], [1.2, 0.54, 1.2], "#fff0b0", r=[math.pi / 2.0, 0.0, 0.0], collide=False,
                      material="neon")
    _bx(b, -34.0, -30.0, CEIL + DECK_T, TOP - DECK_T, -30.0, 30.0, LINEN)
    # its rods, its fringes
    for x, yy, zz in ((a1 + 0.5, ya - 1.0, 37.6), (b1 + 0.5, yb - 1.0, 29.6), (b0 + 0.5, TOP - 1.8, 29.6)):
        b.cyl([x, yy, 0.0], [0.9, zz * 2.0, 0.9], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        for s in (-1.0, 1.0):
            b.sphere([x, yy, s * (zz + 0.4)], [2.0, 2.0, 2.0], BRASS, collide=False, material="metal")
    # the pictures
    first = [(-30.0, "dragonroost"), (-7.4, "musicbox"), (3.2, "honeycomb"), (13.0, "pinball")]
    for z, name in first:
        _picture(b, a1, y + 5.6, z, 8.6, 8.6, name)
    second = [(-24.6, "airships"), (-14.0, "moonbase"), (-3.4, "icepalace"), (5.8, "spookspire"), (23.4, "candy")]
    for z, name in second:
        _picture(b, b1 + 0.12, ya + 5.6, z, 8.2, 8.2, name)
    third = [(-25.0, "beanstalk"), (-15.4, "gamenight"), (0.4, "suntemple"), (9.8, "weatherworks"), (19.2, "snowball"),
             (26.6, "loom")]
    for z, name in third:
        _picture(b, b0, yb + 5.6, z, 8.0 if name != "loom" else 5.6, 8.0, name)
    # ---- up it
    strips = dict(width=6.0, speed=16.0, wall=0.0, look="loom_strip")
    c.node(20.0, y, 23.0)
    c.node(29.6, y, 21.0)
    c.node(29.6, y, -12.0)
    c.climb(a1, -18.6, y, ya, "x+", c=[ROSE, "#ffd0dc"], **strips)
    c.node(21.2, ya, -18.6)
    stabs = []
    for k, z in enumerate((-9.0, 2.4)):
        p = b.at(b1 + 0.2, ya + 1.0, z)
        stabs.append(c.machine("loom_stab", p=p, n=[1.0, 0.0], reach=6.4, w=1.8, h=2.6, period=2.7, ph=k * 1.25,
                               c=[STEEL, (WELD, TEAL)[k]]))
    c.node(21.2, ya, -14.6, WALK, m=stabs[0])
    c.node(21.2, ya, -3.4, WALK, m=stabs[1])
    c.node(21.2, ya, 9.0)
    c.climb(b1 + 0.12, 14.4, ya, yb + 0.02, "x+", every=4.4, holds=2.9, c=[TEAL, "#c8fff4"], **strips)
    c.node(15.0, yb + 0.02, 14.4)
    c.node(15.4, yb + 0.02, -3.0)
    c.climb(b0, -7.4, yb + 0.02, TOP, "x+", c=[WELD, "#fff6c8"], **strips)
    c.node(9.0, TOP, -7.4)
    b.rig("loom_bosun", b1 + 3.0, ya + 6.2, -19.4, top=yb - 1.0)


# ================================================================ the balcony
def _balcony(c: Course, rng: random.Random) -> None:
    """The Weaver's balcony, on top of all of it: the last stitch (the red
    thread ends in a bow on the arch), the lever, the Weaver's own chair and
    cold tea, a spyglass, and the whole morning going out from under you to
    the sun.  FINISH."""
    b = c.b
    y = TOP
    _planks(b, -20.0, 12.0, -40.0, 40.0, y, "z", 3.2, tones=(LINEN, "#fff8ea", LINEN_D), seed=11)
    for s in (-1.0, 1.0):
        _bx(b, 12.0, 20.0, y - DECK_T, y, s * 34.0 - 6.0, s * 34.0 + 6.0, LINEN, studs=True)
        _bx(b, 11.0, 19.0, y - DECK_T - 1.0, y - DECK_T, s * 34.0 - 5.0, s * 34.0 + 5.0, WALNUT, collide=False)
    # the dais along the back
    _bx(b, -36.0, -20.0, y - DECK_T, y, -40.0, 40.0, BEECH)
    _bx(b, -36.0, -22.0, y, y + 1.2, -38.0, 38.0, MADDER, studs=True)
    _bx(b, -36.0, -24.4, y + 1.2, y + 2.4, -36.0, 36.0, "#ff5a4a", studs=True)
    _hem(b, -36.0, -24.4, -36.0, 36.0, y + 2.4, WELD, 0.9)
    _hem(b, -20.0, 12.0, -40.0, 40.0, y, MADDER, 1.0, skip=("x0",))
    # the rail: spindles
    for (xa, za), (xb, zb) in (((11.4, -28.4), (11.4, -12.4)), ((11.4, -2.6), (11.4, 28.4)), ((19.4, -39.4), (19.4, -28.6)),
                               ((19.4, 28.6), (19.4, 39.4)), ((-35.4, 39.4), (18.6, 39.4)), ((-35.4, -39.4), (18.6, -39.4)),
                               ((-35.4, -38.6), (-35.4, 38.6))):
        _rail(b, xa, za, xb, zb, y if xa != -35.4 or za != -38.6 else y + 2.4, MADDER, h=2.6)
    # the awning over the dais, on four spindles
    for z in (-24.0, 24.0):
        for x in (-34.0, -26.0):
            fy = y + 2.4
            _bx(b, x - 0.9, x + 0.9, fy, fy + 1.4, z - 0.9, z + 0.9, WALNUT)
            b.cyl([x, fy + 7.0, z], [1.3, 11.2, 1.3], BEECH_L)
            for j, d in enumerate((2.2, 1.8, 2.4, 1.8, 2.2)):
                b.cyl([x, fy + 2.4 + j * 2.3, z], [d, 0.9, d], (MADDER, WELD)[j % 2], collide=False)
    for k in range(13):
        za = -27.0 + k * 54.0 / 13.0
        tone = (MADDER, LINEN)[k % 2]
        _bx(b, -36.6, -23.4, y + 15.0, y + 15.9, za, za + 54.0 / 13.0, tone)
        _bx(b, -23.4, -23.0, y + 13.0, y + 15.6, za + 0.1, za + 54.0 / 13.0 - 0.1, tone, collide=False)
    _bx(b, -35.2, -24.8, y + 15.9, y + 17.1, -25.6, 25.6, MADDER, collide=False)
    # the vane on top of it: a needle that points where the thread goes
    b.cyl([-30.0, y + 19.6, 0.0], [0.6, 5.0, 0.6], BRASS, collide=False, material="metal")
    b.rig("loom_vane", -30.0, y + 22.4, 0.0)
    # the Weaver's chair
    fx, fz, fy = -31.0, 0.0, y + 2.4
    _bx(b, fx - 3.4, fx + 3.4, fy + 3.4, fy + 5.0, fz - 5.0, fz + 5.0, MADDER_D)
    _bx(b, fx - 3.2, fx + 3.2, fy + 5.0, fy + 5.7, fz - 4.4, fz + 4.4, ROSE)
    _bx(b, fx - 4.4, fx - 3.4, fy, fy + 12.4, fz - 5.0, fz + 5.0, WALNUT)
    _bx(b, fx - 3.4, fx - 3.0, fy + 5.7, fy + 11.4, fz - 4.0, fz + 4.0, ROSE, collide=False)
    for s in (-1.0, 1.0):
        _bx(b, fx - 3.4, fx + 3.4, fy + 7.0, fy + 7.9, fz + s * 5.0 - 0.6, fz + s * 5.0 + 0.6, WALNUT_L)
        for dx in (-2.8, 2.8):
            _bx(b, fx + dx - 0.6, fx + dx + 0.6, fy, fy + 7.0, fz + s * 5.0 - 0.6, fz + s * 5.0 + 0.6, WALNUT)
        b.sphere([fx - 3.9, fy + 13.2, fz + s * 4.2], [2.0, 2.0, 2.0], BRASS, collide=False, material="metal")
    # the tea table, the tea gone cold
    tx, tz = -29.0, 11.0
    b.cyl([tx, fy + 2.8, tz], [5.4, 0.5, 5.4], BEECH_L)
    b.cyl([tx, fy + 1.3, tz], [1.2, 2.6, 1.2], WALNUT)
    b.cyl([tx - 0.6, fy + 3.7, tz + 0.4], [1.7, 1.3, 1.7], "#ffffff", collide=False)
    b.cyl([tx - 0.6, fy + 4.36, tz + 0.4], [1.4, 0.04, 1.4], "#7a4a24", collide=False)
    b.cyl([tx + 1.2, fy + 3.2, tz - 0.8], [1.8, 0.2, 1.8], "#ffffff", collide=False)
    b.cyl([tx + 1.2, fy + 3.5, tz - 0.8], [1.2, 0.4, 1.2], "#d8a060", collide=False)
    # the kitten's basket: nobody in it
    bx, bz = -29.0, -12.0
    b.cyl([bx, fy + 0.9, bz], [7.4, 1.8, 7.4], "#c88a48")
    b.cyl([bx, fy + 1.84, bz], [6.2, 0.1, 6.2], ROSE, collide=False)
    _sign(b, bx - 3.2, fy + 5.4, bz - 5.2, "BACK SOON", 5.0, 1.8, "x+", LINEN, INDIGO_D, post=3.4)
    # the spyglass
    b.cyl([9.0, y + 2.0, 22.0], [0.9, 4.0, 0.9], BRASS_D, material="metal")
    b.rig("loom_spyglass", 9.0, y + 4.4, 22.0)
    # the lever, and its dial
    lx, lz = 4.0, -31.0
    _bx(b, lx - 2.4, lx + 2.4, y, y + 1.6, lz - 3.4, lz + 3.4, WALNUT)
    _bx(b, lx - 1.8, lx + 1.8, y + 1.6, y + 2.6, lz - 2.8, lz + 2.8, BRASS, material="metal")
    b.rig("loom_lever", lx, y + 2.6, lz)
    b.rig("loom_hands", lx + 4.6, y, lz + 2.4, yaw=-math.pi / 2.0, job="lever", seed=10)
    _sign(b, lx, y + 4.0, lz - 6.6, "TEMPO", 6.0, 2.2, "z+", MADDER, LINEN, post=2.4)
    # the finish, and the bow the red thread ends in
    c.checkpoint(-8.0, y, 0.0, "the last stitch", yaw=-math.pi / 2.0, r=6.6, finish=True)
    c.node(-9.0, y, 0.0)
    b.rig("loom_bow", -8.0, y + 13.0, 0.0)
    c.power(4.0, y, 30.0)


# ==================================================================== the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """The wool below, twisted up here and there into yarn; last night coming
    in from the west a thread at a time; the morning going out east; and
    what lives up here -- birds that were only stitched on, moths as big as
    gliders, a pair of shears under way."""
    b.rig("ss_cloudsea", 0.0, -30.0, 0.0, w=980.0, d=900.0, n=120, wind=[1.6, 0.5], colour="#fff4e8", shade="#f2b8a4",
          size=1.5)
    b.rig("ss_cloudsea", 0.0, -54.0, 0.0, w=980.0, d=900.0, n=54, wind=[0.8, 0.3], colour="#ffd6c4", shade="#a888c8",
          size=1.8)
    # last night's threads, from the edge of the world to the creel
    n = 44
    for k in range(n):
        u = -1.0 + 2.0 * (k + 0.5) / n
        lift = 40.0 * (1.0 - u * u) + 14.0 * math.sin(k * 1.9)
        q = (-169.0, 60.0 + (k * 37 % 44), u * 54.0)
        p = (-1000.0, 150.0 + lift * 3.0, u * 560.0)
        _cord(b, p, q, 1.5, dawn(abs(u)) if k % 4 else "#5a7aff")
    b.rig("loom_sun", 960.0, -60.0, 60.0, r=120.0)
    for x, z, h, seed in ((-300.0, -330.0, 190.0, 1.0), (330.0, -390.0, 220.0, 2.0), (-120.0, 420.0, 170.0, 3.0),
                          (-460.0, 210.0, 240.0, 4.0), (240.0, 330.0, 160.0, 5.0)):
        b.rig("loom_spout", x, -34.0, z, h=h, seed=seed)
    b.rig("loom_shears", 0.0, 104.0, 0.0, r=250.0)
    b.rig("loom_moths", -20.0, 88.0, 70.0, n=5, r=120.0)
    b.rig("loom_moths", 90.0, 72.0, -60.0, n=4, r=70.0, seed=9.0)
    b.rig("loom_birds", 120.0, 60.0, 0.0, n=15)
    b.rig("loom_strands", 0.0, 96.0, 0.0, n=22, r=260.0)
    # wool in heaps on the skyline, a long way off
    for k in range(14):
        a = k / 14.0 * math.tau + 0.22
        if abs(math.sin(a)) < 0.34:
            continue                                 # (the threads' way in, the cloth's way out)
        d = rng.uniform(470.0, 620.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        for j in range(3):
            b.sphere([x + rng.uniform(-18, 18), -12.0 + j * 27.0, z + rng.uniform(-18, 18)],
                     [130.0 - j * 34.0, 50.0, 100.0 - j * 24.0], ("#fff4e8", "#ffd9c6", "#f6bfae")[(j + k) % 3], collide=False)


def _red_thread(c: Course) -> None:
    """Every racer's own: the red thread, along the floor from mark to mark
    and taut across the gaps -- wherever the line goes on foot.  Where it
    goes by wheel, shuttle or needle, it is there too, but something moving
    has hold of it."""
    b = c.b
    marks = sorted(b.points.get("route") or [], key=lambda m: m["i"])
    skip = ("on", "zip", "carry", "cannon")
    for p, q in zip(marks, marks[1:]):
        if any(k in p for k in skip) or "on" in q or p.get("how") == PAD or p.get("nothread"):
            continue
        a = (p["p"][0] - b.ox, p["p"][1], p["p"][2] - b.oz)
        e = (q["p"][0] - b.ox, q["p"][1], q["p"][2] - b.oz)
        if abs(a[1] - e[1]) > 6.0:
            continue
        if abs(a[1] - e[1]) < 0.05 or int(p.get("how", 0)) == JUMP:
            _cord(b, (a[0], a[1] + 0.13, a[2]), (e[0], e[1] + 0.13, e[2]), 0.36, RED_THREAD)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(4096)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    c = Course(b, THEME)
    _start(c, rng)
    _meadow(c, rng)
    _yard(c, rng)
    _wheel(c)
    _mother(c)
    _dye_shell(c)
    _dye_house(c, rng)
    _silk(c)
    _creel(c, rng)
    _frame(b)
    _warp(c)
    _heddles(c)
    _alley(c)
    _beater(c)
    _cloth(c, rng)
    _treadle_room(c, rng)
    _needles(c, rng)
    _sewing(c)
    _buttons(c)
    _pattern_room(c, rng)
    _tapestry(c)
    _balcony(c, rng)
    _red_thread(c)
    # golden shuttles across the floors, in double time
    for (ax, ay, az), (ex, ey, ez), ph in (((-72.0, LY, -30.0), (-72.0, LY, 30.0), 0.0),
                                           ((-46.0, LY, 30.0), (-46.0, LY, -30.0), 0.9),
                                           ((64.6, LY, -34.0), (64.6, LY, 34.0), 0.5),
                                           ((29.8, PR, 40.0), (29.8, PR, -44.0), 1.2)):
        c.machine("loom_yarn", a=b.at(ax, ay, az), b=b.at(ex, ey, ez), r=1.5, period=3.2, travel=1.5, ph=ph, tw=1,
                  gold=1, c=[BRASS, "#fff0a0"])
    # where each stretch is lost: under this, and you are back at its start
    low = [2.0, 45.0, 42.0, 8.0, 32.0, 36.0, 50.0, 80.0, 80.0]
    c.machine("loom_catch", low=low)
    b.camera(168.0, 58.0, 128.0, 60.0, 44.0, 40.0)
    b.camera(-20.0, 74.0, 142.0, -8.0, 40.0, 60.0)
    b.camera(-150.0, 92.0, 40.0, -60.0, 50.0, -4.0)
    b.camera(-52.0, 64.0, 13.0, 40.0, 52.0, -6.0)
    b.camera(120.0, 78.0, 44.0, 40.0, 60.0, 0.0)
    b.camera(176.0, 92.0, -30.0, 120.0, 62.0, -84.0)
    b.camera(64.0, 132.0, -58.0, 0.0, 100.0, 0.0)
    for name, x, z in (("the fleece", 156.0, 98.0), ("the start", 130.0, 98.0), ("the spool yard", 86.0, 98.0),
                       ("the Spinning Wheel", -8.0, 98.0), ("the Mother-of-All", -38.0, 98.0),
                       ("the dye house", -78.0, 92.0), ("the drying loft", -114.0, 92.0), ("the silk", -118.0, 36.0),
                       ("the creel", -114.0, 0.0), ("the warp", -58.0, 0.0), ("the heddles", -6.0, 0.0),
                       ("the treadle room", -30.0, 20.0), ("the shuttle's alley", 38.0, 0.0), ("the beater", 62.0, 0.0),
                       ("the cloth", 87.0, 0.0), ("the kitten", 86.0, 48.0), ("the front beam", 94.0, -38.0),
                       ("the tomato", 113.0, -58.0), ("the needle's eye", 131.6, -58.0), ("the patchwork cushion", 150.0, -58.0),
                       ("the sewing machine", 130.0, -94.0), ("the hem", 94.0, -94.0), ("the button bridge", 44.0, -76.0),
                       ("the pattern room", -7.0, -4.0), ("the tapestry", 24.0, 0.0), ("the Weaver's balcony", -8.0, 4.0)):
        b.landmark(x, z, name)
    c.done(fall_y=2.0, twist="double_time", twist_every=[34.0, 46.0], twist_for=20.0, warn=3.0, round_seconds=270.0,
           accent="#ff5f4a", twist_rates={"hammer": 1.5, "laser": 1.45, "beat": 1.5},
           twist_text={"warn": "THE WEAVER REACHES FOR THE LEVER", "warnSub": "Everything is about to run in double time",
                       "on": "DOUBLE TIME!", "onSub": "The whole loom at twice the pace -- jump the golden shuttles",
                       "off": "Back to a steady beat", "colour": "#ffc93a", "chip": "DOUBLE TIME"})
