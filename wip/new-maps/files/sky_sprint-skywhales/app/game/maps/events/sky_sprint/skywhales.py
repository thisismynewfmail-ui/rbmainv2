"""The Sky Whales: a pod of whales the size of islands, swimming home through the
clouds as the sun goes down, and the race goes from one to the next of them.

Everything stands on somebody.  There is a fishing village on Oona's back and a
lighthouse on the Lamplighter's; Mumble is asleep under a patchwork quilt; Old Bones
has been dead for years and has not let it stop him; Thunder is made of weather;
nobody has ever seen more of the Diver than his tail; and the Old One, over all the
rest, has a wood and two waterfalls growing on him and somebody living inside.
They all swim toward +x, and the clouds go by the other way.

                                           N (-z)
                      the Diver's tail o <------ (112,82,-90) CP4
      the waterfall     _______________|___________________________________
          |    ________/  THUNDER, the storm whale: the jet stream inside  \\___
          |   /  ->->->->->->->->->->->->->->->->->->->->->->->->->->->->  > mouth
     jet  |  |  ____________________________________________________________
    stream|  | /   THE OLD ONE, over them all (y 104 to 156)                \\ __
          \\  |/  wood, lake    blowhole CP5   the crease (his spine)  brow   > mouth
           \\ /\\____________________o______==============_____FINISH_______/ --
            |                                       |falls
     tail o-o-o-o- OLD BONES: ribs, heart ----- skull (133,64,8) CP3
                                                     ^ spout
       zip from the gallery ->  MUMBLE, asleep: the quilt, the dream sheep, the snore
                                 /
     OONA: start -> square -> fish hall -> mill -> pier CP1 -> calves -> Tilda the ray
      -> calves -> THE LAMPLIGHTER: stage CP2 -> garden -> up the lighthouse
                                           S (+z), the sun

Heights: the start 27, the pier 33, the landing stage 36, the gallery 68, the quilt
46, Old Bones 64 to 77, the storm 82, the Old One's mouth 118 and his back 156.  The
higher you are the later it is: gold at the bottom, rose, then stars (the sky's own
rig sees to that).

The machines are the calves (movers), Mumble's snore and the Old One's great blow
(spouts), the jet stream (a current), and four of its own in app/game/worlds/
area_rules/sky_sprint/skywhales.py: the mill's sails, the sheep Mumble is counting,
the Diver's tail and the Old One's rolling spine.  The twist: **THE SONG** -- they all
dive and rise together on one long note."""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, flight, gable
from .common import DECK_T, JUMP, WALK, Course

HALF = (210.0, 150.0)
SKY = {"top": "#6286e0", "horizon": "#ffcfa0", "sun": [-0.3, 0.36, 0.88], "clouds": 0.5, "tint": "#ffe2b8"}
AMBIENT = "#ffc8a8"
GROUND = "#f4b8a8"
FOG = 960.0

EAST = math.pi / 2.0

# ---- the whales
OONA, OONA_D, OONA_L = "#4f88bf", "#3f74ab", "#7db0dc"
LAMP, LAMP_D, LAMP_L = "#2f9298", "#25787f", "#62bcba"
MUMBLE, MUMBLE_D, MUMBLE_L = "#9b87cf", "#8570ba", "#bbaae6"
STORM, STORM_D, STORM_L, STORM_R = "#565084", "#443f6c", "#6e68a2", "#9690c8"
DIVER, DIVER_D, DIVER_W = "#3a4668", "#2e3854", "#f2eadc"
OLD, OLD_D, OLD_L = "#35538f", "#294377", "#5b7cb6"
BELLY, BELLY_D = "#ffe4c2", "#f6c79a"
BARNACLE, BARNACLE_D = "#f6ead4", "#c8b094"
BONE, BONE_D, BONE_S = "#fff4dc", "#ecd8b4", "#d2b88c"
FLESH, FLESH_D, FLESH_L = "#f28c98", "#da6c80", "#ffb4b4"
BALEEN, BALEEN_D = "#f0d49a", "#c89a58"
MOSS, MOSS_D = "#8cc85a", "#64a046"
# ---- what people have built on them
PLANK, PLANK_D, PLANK_L = "#b97c45", "#8a5830", "#d9a566"
COBBLE, COBBLE_D = "#d8c6ae", "#b09a82"
WHITE, RED, YELLOW = "#fff6e8", "#dc4634", "#f8c03a"
TEAL, BLUE, PINK = "#2ea69c", "#3274c8", "#f088a0"
STONE, STONE_D = "#c4bab0", "#9c9088"
IRON, BRASS, WARM = "#4a4e5a", "#e6b044", "#ffe08a"
GRASS, GRASS_D, LEAF, LEAF_D = "#84cc5c", "#62a848", "#5cb050", "#3f8c44"
ROCK, ROCK_D = "#8a92a6", "#6c7488"
WATER, WATER_L = "#4ab8ea", "#bdecff"
GLOW = "#8ae8ff"
PAPER = "#fbf2dc"
QUILT = ("#e85a5a", "#f8c03a", "#4aa8d8", "#f6f0e0", "#6cc06c", "#f08cb4", "#7a68c8", "#ff9a4a")

THEME = {
    "deck": PLANK_L, "trim": PLANK_D, "trim_m": "", "under": PLANK_D, "post": PLANK_D,
    "stone_a": BONE, "stone_b": BONE_D, "rail": PLANK_D, "arch": "#c8443a",
    "finish": BRASS, "glow": "#ffe9b0", "pad": BRASS, "boost": "#8ad8ff",
    "belt": PLANK, "roller": IRON, "hub": BRASS, "start": PLANK_L,
    "gate": "#ff9a6a", "look": "", "ring": BRASS, "grate": IRON,
}

Rect3 = Tuple[float, float, float, float, float, float]          # x0, x1, y0, y1, z0, z1


# ================================================================ helpers
def _b(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
       **kw: Any) -> Dict[str, Any]:
    """A box by its bounds."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def _d(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
       **kw: Any) -> Dict[str, Any]:
    """A box by its bounds that is only looked at."""
    return _b(b, x0, x1, y0, y1, z0, z1, colour, collide=False, **kw)


def _face(b: ArenaArea, face: str, at: float, u: float, v: float, su: float, sv: float, out: float,
          colour: str, lift: float = 0.0, **kw: Any) -> Dict[str, Any]:
    """Something fixed flat to a wall: ``face`` is the way the wall looks
    ("z+", "z-", "x+", "x-"), ``at`` its plane, (u, v) the middle along it
    and up, ``out`` how far it stands off it and ``lift`` how far off the
    wall it starts."""
    sign = 1.0 if face[1] == "+" else -1.0
    w = at + sign * (lift + out / 2.0)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
    kw.setdefault("collide", False)
    if face[0] == "z":
        if kw.get("decal"):
            return b.box([u, v, w], [su, sv, out], colour, r=[0.0, turn, 0.0], **kw)
        return b.box([u, v, w], [su, sv, out], colour, **kw)
    if kw.get("decal"):
        return b.box([w, v, u], [su, sv, out], colour, r=[0.0, turn, 0.0], **kw)
    return b.box([w, v, u], [out, sv, su], colour, **kw)


def _sign(b: ArenaArea, face: str, at: float, u: float, v: float, su: float, sv: float, text: str,
          paper: str, ink: str, frame: str = PLANK_D) -> None:
    """A painted board on a wall, in a frame."""
    _face(b, face, at, u, v, su + 0.5, sv + 0.5, 0.2, frame, collide=True)
    _face(b, face, at, u, v, su, sv, 0.12, paper, lift=0.2, collide=True,
          decal="t~%s~%s~%s~%.2f" % (text, paper, ink, max(0.25, su / sv)))


def _picture(b: ArenaArea, face: str, at: float, u: float, v: float, su: float, sv: float, decal: str,
             paper: str = PAPER, frame: str = "") -> None:
    """A painted picture on a wall (one of the script's own painters)."""
    if frame:
        _face(b, face, at, u, v, su + 0.4, sv + 0.4, 0.16, frame)
    _face(b, face, at, u, v, su, sv, 0.1, paper, lift=0.16 if frame else 0.0, decal=decal)


def _window(b: ArenaArea, face: str, at: float, u: float, v: float, w: float = 2.4, h: float = 3.0,
            frame: str = WHITE, shutter: str = "", lit: bool = True, box: str = "") -> None:
    """A window: the pane, a frame round it, its glazing bars, a sill, its
    shutters thrown back and (if ``box`` names a colour) a box of flowers."""
    _face(b, face, at, u, v, w, h, 0.1, WARM if lit else "#7ab0d8", material="neon" if lit else "glass")
    t = 0.35
    for du in (-1.0, 1.0):
        _face(b, face, at, u + du * (w + t) / 2.0, v, t, h + 2.0 * t, 0.28, frame, collide=True)
    _face(b, face, at, u, v + (h + t) / 2.0, w, t, 0.28, frame, collide=True)
    _face(b, face, at, u, v - (h + t) / 2.0, w + 1.0, t, 0.7, frame, collide=True)
    _face(b, face, at, u, v, 0.22, h, 0.18, frame)
    _face(b, face, at, u, v + 0.3, w, 0.22, 0.17, frame)
    if shutter:
        for du in (-1.0, 1.0):
            _face(b, face, at, u + du * (w / 2.0 + t + 0.6), v, 1.1, h + 0.4, 0.22, shutter, collide=True)
            for dv in (-0.8, 0.0, 0.8):
                _face(b, face, at, u + du * (w / 2.0 + t + 0.6), v + dv, 0.8, 0.18, 0.12, frame, lift=0.22)
    if box:
        _face(b, face, at, u, v - h / 2.0 - 0.75, w + 0.6, 0.7, 0.9, PLANK, collide=True)
        for k in range(4):
            _face(b, face, at, u - w / 2.0 + 0.3 + k * w / 3.6, v - h / 2.0 - 0.2, 0.6, 0.6, 0.7,
                  (box, WHITE)[k % 2], lift=0.1)


def _rail(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, colour: str = WHITE, h: float = 2.2,
          every: float = 2.4) -> None:
    """A railing along x or z: posts, a middle rail and a cap, and it stops you."""
    along = x1 - x0 > z1 - z0
    span = (x1 - x0) if along else (z1 - z0)
    n = max(1, int(round(span / every)))
    for k in range(n + 1):
        u = (x0 if along else z0) + 0.2 + (span - 0.4) * k / n
        px, pz = (u, (z0 + z1) / 2.0) if along else ((x0 + x1) / 2.0, u)
        _b(b, px - 0.2, px + 0.2, y, y + h - 0.3, pz - 0.2, pz + 0.2, colour)
    for lo, hi, w in ((h - 0.3, h, 0.25), (h * 0.42, h * 0.42 + 0.25, 0.14)):
        if along:
            _b(b, x0, x1, y + lo, y + hi, (z0 + z1) / 2.0 - w, (z0 + z1) / 2.0 + w, colour)
        else:
            _b(b, (x0 + x1) / 2.0 - w, (x0 + x1) / 2.0 + w, y + lo, y + hi, z0, z1, colour)


def _door(b: ArenaArea, face: str, at: float, u: float, y: float, colour: str, w: float = 3.4, h: float = 6.4,
          hood: str = "") -> None:
    """A front door on its step: planks, a frame, a brass knob."""
    _face(b, face, at, u, y + h / 2.0, w, h, 0.18, colour)
    for du in (-0.5, 0.5):
        _face(b, face, at, u + du * w * 0.66, y + h / 2.0, 0.12, h - 0.6, 0.1, PLANK_D, lift=0.18)
    for du in (-1.0, 1.0):
        _face(b, face, at, u + du * (w / 2.0 + 0.25), y + (h + 0.4) / 2.0, 0.5, h + 0.4, 0.34, WHITE)
    _face(b, face, at, u, y + h + 0.25, w, 0.5, 0.34, WHITE)
    _face(b, face, at, u + w * 0.34, y + h * 0.46, 0.4, 0.4, 0.4, BRASS, material="metal")
    _face(b, face, at, u, y + 0.3, w + 1.4, 0.6, 1.4, STONE_D, collide=True)
    if hood:
        _face(b, face, at, u, y + h + 1.0, w + 2.0, 0.5, 2.0, hood)


# ------------------------------------------------------------- the whales
def _cut(box: Rect3, holes: Sequence[Rect3]) -> List[Rect3]:
    """What is left of a box with ``holes`` cut out of it."""
    left = [box]
    for hx0, hx1, hy0, hy1, hz0, hz1 in holes:
        out: List[Rect3] = []
        for x0, x1, y0, y1, z0, z1 in left:
            a0, a1 = max(x0, hx0), min(x1, hx1)
            b0, b1 = max(y0, hy0), min(y1, hy1)
            c0, c1 = max(z0, hz0), min(z1, hz1)
            if a1 - a0 < 1e-6 or b1 - b0 < 1e-6 or c1 - c0 < 1e-6:
                out.append((x0, x1, y0, y1, z0, z1))
                continue
            if a0 - x0 > 1e-6:
                out.append((x0, a0, y0, y1, z0, z1))
            if x1 - a1 > 1e-6:
                out.append((a1, x1, y0, y1, z0, z1))
            if b0 - y0 > 1e-6:
                out.append((a0, a1, y0, b0, z0, z1))
            if y1 - b1 > 1e-6:
                out.append((a0, a1, b1, y1, z0, z1))
            if c0 - z0 > 1e-6:
                out.append((a0, a1, b0, b1, z0, c0))
            if z1 - c1 > 1e-6:
                out.append((a0, a1, b0, b1, c1, z1))
        left = out
    return left


class Hull:
    """A whale's body, built the way a hill is drawn on a map: a stack of level
    slabs, each cut to the whale's outline at that height.  It swims toward
    +x.  ``stations`` are (x, half width, top, bottom) along it, ``levels`` the
    heights the slabs meet at, from the top down."""

    def __init__(self, stations: Sequence[Tuple[float, float, float, float]], cz: float, levels: Sequence[float],
                 dx: float = 4.0, upper: float = 3.2, lower: float = 2.3, middle: float = 0.52):
        self.st = list(stations)
        self.cz = cz
        self.x0, self.x1 = self.st[0][0], self.st[-1][0]
        self.n = max(1, int(round((self.x1 - self.x0) / dx)))
        self.dx = (self.x1 - self.x0) / self.n
        self.levels = list(levels)
        self.upper, self.lower, self.middle = upper, lower, middle

    def shape(self, x: float) -> Tuple[float, float, float]:
        """(half width, top, bottom) at ``x``, eased between the stations."""
        x = max(self.x0, min(self.x1, x))
        for (xa, wa, ta, ba), (xb, wb, tb, bb) in zip(self.st, self.st[1:]):
            if x <= xb:
                f = (x - xa) / (xb - xa)
                f = f * f * (3.0 - 2.0 * f) * 0.6 + f * 0.4
                return wa + (wb - wa) * f, ta + (tb - ta) * f, ba + (bb - ba) * f
        return self.st[-1][1:]

    def width(self, i: int, ya: float, yb: float) -> float:
        """How far out from the spine slice ``i`` is, between two levels."""
        w, top, bottom = self.shape(self.x0 + (i + 0.5) * self.dx)
        mid = (ya + yb) / 2.0
        if not bottom < mid < top:
            return 0.0
        c = bottom + (top - bottom) * self.middle
        v, p = ((mid - c) / (top - c), self.upper) if mid >= c else ((c - mid) / (c - bottom), self.lower)
        out = float(round(w * (1.0 - v ** p) ** (1.0 / p)))
        return out if out >= 2.0 else 0.0

    def slab(self, x: float, y: float) -> Tuple[int, float, float, float]:
        """The slab that is at (x, y): (its slice, its top, its bottom, its half
        width)."""
        i = max(0, min(self.n - 1, int((x - self.x0) / self.dx)))
        for ya, yb in zip(self.levels, self.levels[1:]):
            if yb <= y < ya:
                return i, ya, yb, self.width(i, ya, yb)
        return i, y, y, 0.0

    def side(self, x: float, y: float) -> float:
        return self.slab(x, y)[3]

    def back(self, x: float, off: float = 0.0) -> float:
        """How high the back is at ``x``, ``off`` out from the spine."""
        i = max(0, min(self.n - 1, int((x - self.x0) / self.dx)))
        for ya, yb in zip(self.levels, self.levels[1:]):
            if self.width(i, ya, yb) > abs(off):
                return ya
        return self.levels[-1]

    def build(self, b: ArenaArea, paint: Callable[[float, float, float], str], holes: Sequence[Rect3] = (),
              solid: float = -1e9, studs: float = 1e9) -> None:
        """The slabs.  ``paint(u, y, x)`` is the colour at ``u`` along it (0 the
        tail, 1 the nose); ``holes`` are rooms cut out of it; nothing under
        ``solid`` collides and only what is above ``studs`` is studded."""
        for ya, yb in zip(self.levels, self.levels[1:]):
            run = None
            for i in range(self.n + 1):
                key = None
                if i < self.n:
                    w = self.width(i, ya, yb)
                    if w:
                        key = (w, paint((i + 0.5) / self.n, (ya + yb) / 2.0, self.x0 + (i + 0.5) * self.dx))
                if run is not None and key != run[0]:
                    (w, colour), a = run
                    whole = (self.x0 + a * self.dx, self.x0 + i * self.dx, yb, ya, self.cz - w, self.cz + w)
                    for piece in (_cut(whole, holes) if holes else (whole,)):
                        _b(b, *piece, colour, studs=ya > studs, collide=ya > solid)
                    run = None
                if run is None and key is not None:
                    run = (key, i)

    def strap(self, b: ArenaArea, x: float, wide: float, colour: str, buckle: str = "", out: float = 0.35,
              down: float = -1e9) -> None:
        """A strap round the whale at ``x`` (what the villages are lashed down
        with), as far down as ``down``."""
        i = max(0, min(self.n - 1, int((x - self.x0) / self.dx)))
        first = True
        for ya, yb in zip(self.levels, self.levels[1:]):
            w = self.width(i, ya, yb)
            if not w or yb < down:
                continue
            _d(b, x - wide / 2.0, x + wide / 2.0, yb + out * 0.5, ya + out * 0.5, self.cz - w - out, self.cz + w + out,
               colour)
            first = False
        if buckle and not first:
            y = self.levels[0] - (self.levels[0] - self.levels[-1]) * 0.42
            w = self.side(x, y)
            for s in (-1.0, 1.0):
                at = self.cz + s * (w + out + 0.15)
                _d(b, x - wide / 2.0 - 0.6, x + wide / 2.0 + 0.6, y - 1.6, y + 1.6, at - 0.3, at + 0.3, buckle,
                   material="metal")
                _d(b, x - wide / 2.0 + 0.3, x + wide / 2.0 - 0.3, y - 0.7, y + 0.7, at + s * 0.34 - 0.06,
                   at + s * 0.34 + 0.06, colour)


def _skin(base: str, dark: str, light: str, line: Callable[[float], float], back: float,
          belly: Tuple[str, str] = (BELLY, BELLY_D), pleat: float = 3.5, seed: int = 1
          ) -> Callable[[float, float, float], str]:
    """A whale's colouring: dark along the back above ``back``, cream in two tones (the
    pleats of its throat) under ``line(u)``, a paler band where they meet, and the hide
    between them mottled."""
    def paint(u: float, y: float, x: float) -> str:
        edge = line(u)
        if y < edge:
            return belly[int(math.floor(y / pleat)) % 2]
        if y > back:
            return dark
        if y < edge + pleat:
            return light
        k = math.sin(math.floor(x / 12.0) * 12.9898 + math.floor(y / 6.0) * 78.233 + seed) * 43758.5453
        return dark if k - math.floor(k) < 0.22 else base
    return paint


def _barnacle(b: ArenaArea, x: float, y: float, z: float, s: float, face: str = "y+", collide: bool = False) -> None:
    """A barnacle: a stubby shell in three steps, its mouth dark -- sitting
    on ``face`` of whatever is there."""
    sign = 1.0 if face[1] == "+" else -1.0
    for w, a, e, c in ((1.0, 0.0, 0.34, BARNACLE_D), (0.74, 0.34, 0.62, BARNACLE), (0.4, 0.62, 0.66, "#6a5668")):
        lo, hi = sorted((sign * a * s, sign * e * s))
        if face[0] == "y":
            _b(b, x - w * s / 2.0, x + w * s / 2.0, y + lo, y + hi, z - w * s / 2.0, z + w * s / 2.0, c, collide=collide)
        elif face[0] == "z":
            _b(b, x - w * s / 2.0, x + w * s / 2.0, y - w * s / 2.0, y + w * s / 2.0, z + lo, z + hi, c, collide=False)
        else:
            _b(b, x + lo, x + hi, y - w * s / 2.0, y + w * s / 2.0, z - w * s / 2.0, z + w * s / 2.0, c, collide=False)


def _on_flank(hull: Hull, x: float, y: float, w: float, h: float) -> Optional[float]:
    """How far out the flank is behind a ``w`` by ``h`` patch at (x, y), if it is all
    on one flat piece of it."""
    i, ya, yb, out = hull.slab(x, y)
    xa, xb = hull.x0 + i * hull.dx, hull.x0 + (i + 1) * hull.dx
    if not out or y + h / 2.0 > ya or y - h / 2.0 < yb:
        return None
    for q in (x - w / 2.0, x + w / 2.0):
        if hull.side(q, y) != out:
            return None
    return out if xb > xa else None


def _barnacles(b: ArenaArea, hull: Hull, x0: float, x1: float, y0: float, y1: float, n: int,
               rng: random.Random, size: Tuple[float, float] = (1.4, 3.2), sides: Sequence[float] = (-1.0, 1.0)) -> None:
    """Barnacles over a patch of the flanks."""
    done: List[Tuple[float, float, float, float]] = []
    for _ in range(n * 12):
        if len(done) >= n:
            break
        s, side = rng.uniform(*size), rng.choice(list(sides))
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if any(q[3] == side and abs(q[0] - x) < (q[2] + s) * 0.55 and abs(q[1] - y) < (q[2] + s) * 0.55 for q in done):
            continue
        out = _on_flank(hull, x, y, s, s)
        if out is None:
            continue
        done.append((x, y, s, side))
        _barnacle(b, x, y, hull.cz + side * out, s, "z+" if side > 0 else "z-")


def _spots(b: ArenaArea, hull: Hull, x0: float, x1: float, y0: float, y1: float, n: int, rng: random.Random,
           colour: str, size: Tuple[float, float] = (0.8, 2.2), sides: Sequence[float] = (-1.0, 1.0)) -> None:
    """Pale freckles along the flanks."""
    for _ in range(n):
        s = rng.uniform(*size)
        x, y, side = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.choice(list(sides))
        out = _on_flank(hull, x, y, s, s)
        if out is not None:
            at = hull.cz + side * out
            _d(b, x - s / 2.0, x + s / 2.0, y - s / 2.0, y + s / 2.0, min(at, at + side * 0.12), max(at, at + side * 0.12),
               colour)


def _mouth(b: ArenaArea, hull: Hull, corner: Tuple[float, float], nose: Tuple[float, float], colour: str,
           sag: float = 2.0, sides: Sequence[float] = (-1.0, 1.0)) -> None:
    """The line of a shut mouth along both flanks, from its corner to the nose."""
    n = int(round((nose[0] - corner[0]) / hull.dx))
    for k in range(n):
        x = corner[0] + (k + 0.5) * hull.dx
        f = (k + 0.5) / n
        y = corner[1] + (nose[1] - corner[1]) * f - math.sin(f * math.pi) * sag
        out = hull.side(x, y)
        if not out:
            continue
        for side in sides:
            at = hull.cz + side * out
            _d(b, x - hull.dx / 2.0, x + hull.dx / 2.0, y - 0.45, y + 0.45, min(at, at + side * 0.2),
               max(at, at + side * 0.2), colour)


def _drape(b: ArenaArea, hull: Hull, x: float, side: float, top: float, n: int, wide: float, colours: Sequence[str]) -> None:
    """Something hanging down a flank from the height ``top`` -- ivy, weed -- over the
    ledges and down the risers, ``n`` slabs of it."""
    i, ya, yb, out = hull.slab(x, top)
    if not out or _on_flank(hull, x, (ya + yb) / 2.0, wide, 0.2) is None:
        return
    k = hull.levels.index(ya)
    for j in range(n):
        if k + j + 1 >= len(hull.levels):
            return
        ya, yb = hull.levels[k + j], hull.levels[k + j + 1]
        w = hull.width(i, ya, yb)
        if not w or (j and w < out):
            return
        col = colours[j % len(colours)]
        if j and w > out + 0.1:                                # along the ledge
            z0, z1 = sorted((hull.cz + side * (out + 0.02), hull.cz + side * (w + 0.16)))
            _d(b, x - wide / 2.0, x + wide / 2.0, ya, ya + 0.16, z0, z1, col)
        z0, z1 = sorted((hull.cz + side * w, hull.cz + side * (w + 0.16)))
        low = yb if j + 1 < n else yb + (ya - yb) * 0.45
        _d(b, x - wide / 2.0 * (0.94 if j % 2 else 1.0), x + wide / 2.0 * (0.94 if j % 2 else 1.0), low, ya, z0, z1, col)
        out = w


# ============================================ 1. Backwater, on Oona's back
OONA_HULL = Hull(((-202.0, 6.0, 15.0, 8.0), (-188.0, 13.0, 19.0, 2.0), (-174.0, 23.0, 23.5, -6.0),
                  (-154.0, 31.0, 25.5, -13.0), (-132.0, 34.0, 25.5, -17.0), (-104.0, 34.0, 25.5, -18.0),
                  (-82.0, 31.0, 25.0, -16.0), (-68.0, 26.0, 23.5, -11.0), (-58.0, 18.0, 20.0, -5.0),
                  (-52.0, 10.0, 15.0, 0.0)), 96.0,
                 (25.5, 24.0, 22.5, 21.0, 19.5, 17.5, 15.0, 12.0, 8.5, 5.0, 1.5, -2.0, -5.5, -9.0, -12.5, -16.0, -18.0))
ROOF = 41.5                      # the fish hall's roof, which can be run over


def _cottage(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float, wall: str,
             roof: str, face: str, door: str = TEAL, trim: str = WHITE, shutter: str = "", base: float = 13.0,
             along: str = "x", pots: str = "", door_at: Optional[float] = None,
             chimney: Optional[Tuple[float, float]] = None, tiers: int = 5, beams: str = PLANK_D) -> None:
    """A cottage in the village: a plinth down to the whale, its walls, corner
    boards, the front with its door and windows, and a stepped roof with a
    chimney on it."""
    _b(b, x0 - 0.4, x1 + 0.4, base, y + 0.8, z0 - 0.4, z1 + 0.4, STONE_D)
    _b(b, x0, x1, y + 0.8, y + h, z0, z1, wall)
    for x in (x0, x1):
        for z in (z0, z1):
            _b(b, x - 0.25, x + 0.25, y + 0.8, y + h - 0.02, z - 0.25, z + 0.25, trim)
    on_z = face[0] == "z"
    at = {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[face]
    ua, ub = (x0, x1) if on_z else (z0, z1)
    mid = (ua + ub) / 2.0 if door_at is None else door_at
    _door(b, face, at, mid, y, door, hood=roof)
    wide = ub - ua
    for du in (-0.32, 0.32):
        u = (ua + ub) / 2.0 + du * wide
        if abs(u - mid) > 3.8 and wide > 9.5:
            _window(b, face, at, u, y + 4.6, shutter=shutter, box=pots)
    if h > 11.5:
        for du in ((-0.3, 0.0, 0.3) if wide > 11.0 else (-0.24, 0.24)):
            _window(b, face, at, (ua + ub) / 2.0 + du * wide, y + h - 2.9, 2.0, 2.4, lit=du != 0.0)
    # the back and the ends: a window each, so no side is a blank wall
    back = {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[face]
    _window(b, back, {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[back], (ua + ub) / 2.0, y + h * 0.55, 2.0, 2.6, lit=False)
    for side in (("x-", "x+") if on_z else ("z-", "z+")):
        _window(b, side, {"z+": z1, "z-": z0, "x+": x1, "x-": x0}[side],
                (z0 + z1) / 2.0 if on_z else (x0 + x1) / 2.0, y + h * 0.55, 1.8, 2.4)
    # a band of timber round it at the height of the lintels, and studs under that
    band = y + 7.5
    for side, w in (("z-", z0), ("z+", z1), ("x-", x0), ("x+", x1)):
        ua_, ub_ = (x0, x1) if side[0] == "z" else (z0, z1)
        _face(b, side, w, (ua_ + ub_) / 2.0, band, ub_ - ua_ - 0.5, 0.45, 0.16, beams, collide=True)
        if side != face:
            for f in (0.2, 0.8):
                _face(b, side, w, ua_ + (ub_ - ua_) * f, (y + 0.8 + band - 0.22) / 2.0, 0.45, band - 0.22 - y - 0.8, 0.14, beams)
    _b(b, x0 - 0.8, x1 + 0.8, y + h, y + h + 0.7, z0 - 0.8, z1 + 0.8, trim)
    gable(b, (x0, x1, z0, z1), y + h + 0.7, roof, along=along, tiers=tiers, rise=1.3, overhang=0.7)
    # the ridge, a round of light in each gable, a gutter with its pipe down one corner
    top = y + h + 0.7 + 1.3 * tiers
    if along == "x":
        _b(b, x0 - 0.9, x1 + 0.9, top, top + 0.45, (z0 + z1) / 2.0 - 0.6, (z0 + z1) / 2.0 + 0.6, beams)
        for side, w in (("x-", x0 - 0.7), ("x+", x1 + 0.7)):
            _face(b, side, w, (z0 + z1) / 2.0, y + h + 2.6, 2.3, 2.3, 0.2, trim)
            _face(b, side, w, (z0 + z1) / 2.0, y + h + 2.6, 1.5, 1.5, 0.1, WARM, lift=0.2, material="neon")
    else:
        _b(b, (x0 + x1) / 2.0 - 0.6, (x0 + x1) / 2.0 + 0.6, top, top + 0.45, z0 - 0.9, z1 + 0.9, beams)
        for side, w in (("z-", z0 - 0.7), ("z+", z1 + 0.7)):
            _face(b, side, w, (x0 + x1) / 2.0, y + h + 2.6, 2.3, 2.3, 0.2, trim)
            _face(b, side, w, (x0 + x1) / 2.0, y + h + 2.6, 1.5, 1.5, 0.1, WARM, lift=0.2, material="neon")
    px, pz = x1 + 0.45, z1 + 0.45
    _b(b, px - 0.2, px + 0.2, y + 0.8, y + h, pz - 0.2, pz + 0.2, IRON)
    if chimney:
        cx, cz = chimney
        top = y + h + 0.7 + 1.3 * tiers + 2.2
        _b(b, cx - 1.0, cx + 1.0, y + h + 0.7, top, cz - 1.0, cz + 1.0, "#b85c40")
        _b(b, cx - 1.3, cx + 1.3, top, top + 0.5, cz - 1.3, cz + 1.3, STONE_D)
        _b(b, cx - 0.5, cx + 0.5, top + 0.5, top + 1.6, cz - 0.5, cz + 0.5, "#d87a50")
        b.rig("skywhales_smoke", cx, top + 1.8, cz, seed=round(cx, 1))


def _lamp(b: ArenaArea, x: float, y: float, z: float, h: float = 7.0) -> None:
    """A street lamp: an iron post and a lit lantern."""
    _b(b, x - 0.5, x + 0.5, y, y + 0.6, z - 0.5, z + 0.5, IRON, material="metal")
    _b(b, x - 0.2, x + 0.2, y + 0.6, y + h, z - 0.2, z + 0.2, IRON, material="metal")
    _b(b, x - 0.6, x + 0.6, y + h, y + h + 0.25, z - 0.6, z + 0.6, IRON, material="metal")
    _b(b, x - 0.45, x + 0.45, y + h + 0.25, y + h + 1.5, z - 0.45, z + 0.45, WARM, material="neon")
    _d(b, x - 0.75, x + 0.75, y + h + 1.5, y + h + 1.8, z - 0.75, z + 0.75, IRON, material="metal")
    _d(b, x - 0.3, x + 0.3, y + h + 1.8, y + h + 2.2, z - 0.3, z + 0.3, IRON, material="metal")


def _crate(b: ArenaArea, x: float, y: float, z: float, s: float = 2.6, colour: str = PLANK, stars: bool = False) -> None:
    """A crate, slatted -- or an open one full of the night's catch of stars."""
    h = s * (0.62 if stars else 1.0)
    _b(b, x - s / 2.0, x + s / 2.0, y, y + h, z - s / 2.0, z + s / 2.0, colour)
    for v in (0.12, h - 0.42):
        _d(b, x - s / 2.0 - 0.1, x + s / 2.0 + 0.1, y + v, y + v + 0.3, z - s / 2.0 - 0.1, z + s / 2.0 + 0.1, PLANK_D)
    if stars:
        _d(b, x - s / 2.0 + 0.2, x + s / 2.0 - 0.2, y + h, y + h + 0.12, z - s / 2.0 + 0.2, z + s / 2.0 - 0.2, "#dff2ff")
        for k in range(5):
            a = k * 2.4
            b.add("star", [x + math.cos(a) * s * 0.26, y + h + 0.32 + 0.1 * (k % 2), z + math.sin(a) * s * 0.26],
                  [0.95, 0.9, 0.3], "#fff0a8", collide=False, material="neon", r=[-1.2 + 0.2 * (k % 3), a, 0.0])


def _barrel(b: ArenaArea, x: float, y: float, z: float, r: float = 1.1, h: float = 2.8, colour: str = PLANK) -> None:
    b.add("cask", [x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], colour)
    for v in (0.22, 0.78):
        b.cyl([x, y + h * v, z], [r * 2.02, 0.22, r * 2.02], IRON, collide=False, material="metal")


def _folk(b: ArenaArea, x: float, y: float, z: float, yaw: float, act: str, **kw: Any) -> None:
    b.rig("skywhales_folk", x, y, z, yaw=yaw, act=act, **kw)


def _village(c: Course, rng: random.Random) -> None:
    """Backwater, pop. 214 and one whale: the start deck on the harbour wall,
    Herring Square, the fish hall, the inn and the mill, and the pier out past
    her nose.  The street goes through the hall and the mill; whoever can jump
    goes over the roofs."""
    b = c.b
    hull = OONA_HULL
    hull.build(b, _skin(OONA, OONA_D, OONA_L, lambda u: 0.5 + 5.0 * max(0.0, (u - 0.6) / 0.4) - 3.0 * (1.0 - u), 19.0),
               solid=8.0, studs=6.0)
    for x in (-157.0, -131.0, -106.0):
        hull.strap(b, x, 2.2, PLANK_D, buckle=BRASS)
    _barnacles(b, hull, -186.0, -60.0, -10.0, 4.0, 40, rng)
    _spots(b, hull, -190.0, -60.0, -6.0, 8.0, 46, rng, OONA_L)
    _mouth(b, hull, (-90.0, 4.0), (-52.0, 8.0), "#2c4a72", sag=5.0)
    for s in (-1.0, 1.0):
        b.rig("skywhales_eye", -96.0, 9.5, 96.0 + s * 34.0, yaw=0.0 if s > 0 else math.pi, s=5.6, skin=OONA, lid=OONA_D,
              iris="#ffb84a", seed=1.0 + s)
        b.rig("skywhales_fin", -112.0, -3.0, 96.0 + s * 32.0, side=s, len=46.0, skin=OONA, under=BELLY, seed=s)
    b.rig("skywhales_tail", -200.0, 11.5, 96.0, span=58.0, skin=OONA, dark=OONA_D, under=BELLY, seed=1.0)
    b.rig("skywhales_wake", -126.0, -7.0, 96.0, len=150.0, half=33.0, seed=1.0)
    _start(c, rng)
    _square(c, rng)
    _hall(c, rng)
    _mill(c, rng)
    _pier(c, rng)


def _start(c: Course, rng: random.Random) -> None:
    """The harbour wall at the root of her tail: the start deck, its buttresses, the
    harbour-master's hut and a signpost for anybody who is lost."""
    b = c.b
    c.start(-170.0, 27.0, 96.0, EAST, width=34.0, depth=20.0)
    c.node(-163.0, 27.0, 96.0)
    _b(b, -179.6, -160.0, 12.0, 25.4, 79.4, 112.6, STONE_D)
    for z0, z1 in ((77.8, 79.4), (112.6, 114.2)):              # a cornice, and the buttresses under it
        _b(b, -180.0, -160.0, 24.6, 26.6, z0, z1, STONE)
        for x in (-177.0, -170.0, -163.0):
            _b(b, x - 1.0, x + 1.0, 10.0, 24.6, z0 + 0.35, z1 - 0.35, STONE)
    # the hut, on a bracket of its own beside the deck, and the lamp on its roof
    _b(b, -180.4, -166.4, 14.0, 26.9, 114.2, 118.0, STONE_D)
    _cottage(b, -179.0, -172.0, 116.4, 123.0, 26.9, 8.0, "#fdf0dc", BLUE, "z-", door=RED, base=13.4, tiers=4)
    _sign(b, "z-", 116.4, -175.5, 36.5, 5.6, 1.0, "HARBOUR MASTER", "#1e3a5a", "#ffe9b0")
    _lamp(b, -169.0, 26.9, 116.4, 6.0)
    # the signpost
    _b(b, -182.6, -180.2, 12.0, 26.0, 75.6, 81.0, STONE_D)
    px, pz = -181.4, 78.2
    _b(b, px - 0.3, px + 0.3, 26.0, 38.0, pz - 0.3, pz + 0.3, PLANK_D)
    for k, (text, bg, w, dz) in enumerate((("BACKWATER", "#fdf5e6", 7.0, 0.4), ("POP. 214 + 1 WHALE", "#ffe08a", 7.0, 0.4),
                                           ("HOME: 3 DAYS >", "#bfe6ff", 6.0, 0.9), ("< WHERE WE WERE", "#ffc8b0", 6.0, -0.9))):
        _face(b, "x+", px + 0.3, pz + dz, 36.8 - k * 1.55, w, 1.3, 0.3, bg, collide=True, decal="t~%s~%s~#3a2a20~%.2f" % (text, bg, w / 1.3))
    # rails on the harbour wall behind everybody
    _rail(b, -180.0, -179.4, 79.4, 112.6, 27.0)
    _folk(b, -158.0, 24.0, 80.0, 2.6, "cheer", n=2, seed=4.0)
    b.rig("skywhales_bunting", -161.6, 36.0, 80.0, q=[-179.7, 35.0, 79.6], sag=1.6, seed=3.0)
    b.rig("skywhales_bunting", -161.6, 36.0, 112.0, q=[-179.7, 35.0, 112.4], sag=1.6, seed=4.0)
    for z in (79.6, 112.4):
        _b(b, -179.9, -179.5, 29.2, 35.4, z - 0.2, z + 0.2, WHITE)
    # the quay steps up to the square
    flight(b, "x", -160.0, -154.0, 84.0, 108.0, 27.0, 30.0, COBBLE_D, fill=14.0, rise=1.0)
    for z in (83.2, 108.8):
        _b(b, -160.0, -154.0, 14.0, 31.4, z - 0.8, z + 0.8, STONE)
        _b(b, -160.2, -158.4, 31.4, 32.4, z - 0.9, z + 0.9, STONE_D)


def _square(c: Course, rng: random.Random) -> None:
    """Herring Square: the mosaic, the pump, the notice board and the market,
    cottages on one side and the inn on the other."""
    b = c.b
    y = 30.0
    _b(b, -154.0, -128.0, 13.0, 29.0, 82.0, 110.0, STONE_D)
    _b(b, -154.0, -128.0, 29.0, y, 82.0, 110.0, COBBLE, studs=True)
    for z0, z1 in ((82.0, 83.2), (108.8, 110.0)):
        _d(b, -154.0, -128.0, y, y + 0.08, z0, z1, COBBLE_D)
    for x in (-150.0, -132.6):
        _d(b, x, x + 0.6, y, y + 0.05, 83.2, 108.8, COBBLE_D)
    # the whale in the middle of it, in little tiles
    b.box([-141.0, y + 0.06, 96.0], [15.0, 15.0, 0.08], "#eadcc6", r=[-math.pi / 2.0, 0.0, 0.0], collide=False,
          decal="sw_mosaic")
    c.node(-151.0, y, 96.0)
    # the pump
    px, pz = -147.0, 105.6
    _b(b, px - 2.0, px + 2.0, y, y + 1.4, pz - 2.0, pz + 2.0, STONE)
    _d(b, px - 1.6, px + 1.6, y + 1.4, y + 1.46, pz - 1.6, pz + 1.6, WATER, material="glass")
    _b(b, px - 0.5, px + 0.5, y + 1.4, y + 5.4, pz - 0.5, pz + 0.5, TEAL)
    _b(b, px - 0.8, px + 0.8, y + 5.4, y + 6.0, pz - 0.8, pz + 0.8, TEAL)
    _b(b, px - 0.25, px + 0.25, y + 3.6, y + 4.0, pz - 1.6, pz - 0.5, IRON)
    b.rig("skywhales_drip", px, y + 3.6, pz - 1.5, fall=2.1)
    # the notice board
    nx, nz = -139.0, 107.4
    for dx in (-3.0, 3.0):
        _b(b, nx + dx - 0.25, nx + dx + 0.25, y, y + 6.4, nz - 0.25, nz + 0.25, PLANK_D)
    _b(b, nx - 2.75, nx + 2.75, y + 2.4, y + 6.0, nz - 0.15, nz + 0.15, PLANK)
    _d(b, nx - 3.6, nx + 3.6, y + 6.4, y + 6.8, nz - 0.9, nz + 0.9, RED)
    for u, v, w, h, dec in ((-1.75, 4.4, 1.5, 2.0, "sw_poster_bell"), (0.0, 4.3, 1.5, 1.9, "sw_poster_lost"),
                            (1.75, 4.4, 1.5, 2.0, "sw_poster_tide")):
        b.box([nx + u, y + v, nz - 0.2], [w, h, 0.08], PAPER, r=[0.0, math.pi, 0.0], collide=False, decal=dec)
    # stalls: striped awnings over trestles of the catch
    for sx, sz, col in ((-150.6, 87.0, RED), (-136.6, 86.6, BLUE)):
        _stall(b, sx, y, sz, col)
    for x, z in ((-153.0, 84.2), (-153.0, 107.6), (-129.2, 84.4)):
        _lamp(b, x, y, z)
    b.rig("skywhales_bunting", -153.0, y + 8.6, 84.2, q=[-129.0, y + 9.8, 107.6], sag=2.2, seed=1.0)
    b.rig("skywhales_bunting", -153.0, y + 8.6, 107.6, q=[-129.2, y + 8.6, 84.4], sag=2.4, seed=2.0)
    _b(b, -129.5, -128.9, y, y + 20.0, 108.9, 109.5, WHITE)      # the pole everybody hoists a remora on
    _b(b, -129.8, -128.6, y + 20.0, y + 21.0, 108.6, 109.8, BRASS, material="metal")
    b.rig("skywhales_streamers", -129.4, y + 18.8, 109.2, n=4, seed=0)
    _folk(b, -143.4, y, 105.6, 2.4, "gossip", n=2, seed=1.0)
    _folk(b, -136.6, y, 89.8, math.pi, "shop", n=1, seed=2.0)
    _folk(b, -150.6, y, 84.2, 0.0, "wave", n=1, seed=3.0)
    # crates for a stair: over the roofs is quicker, if you can jump
    _b(b, -134.0, -128.6, y, y + 3.5, 103.2, 108.4, PLANK)
    _b(b, -131.8, -128.6, y + 3.5, y + 7.4, 104.4, 108.4, PLANK_L)
    for x0, x1, y0, y1, z0, z1 in ((-134.1, -128.5, y + 0.3, y + 0.7, 103.1, 108.5), (-134.1, -128.5, y + 2.8, y + 3.2, 103.1, 108.5),
                                   (-131.9, -128.5, y + 3.8, y + 4.2, 104.3, 108.5), (-131.9, -128.5, y + 6.7, y + 7.1, 104.3, 108.5)):
        _d(b, x0, x1, y0, y1, z0, z1, PLANK_D)
    # north: the chandler's and the telegraph office
    _cottage(b, -153.4, -143.0, 68.0, 82.0, y, 10.0, "#f4b89a", "#3e6a9a", "z+", door=YELLOW, shutter=TEAL, pots=RED,
             chimney=(-150.4, 72.0))
    _sign(b, "z+", 82.0, -148.2, y + 9.0, 7.4, 1.2, "ROPE & RUDDER", "#7a3a24", "#ffe9b0")
    _cottage(b, -140.6, -129.0, 68.0, 82.0, y, 12.6, "#bfe0dc", RED, "z+", door=BLUE, pots=YELLOW, along="z", tiers=5,
             chimney=(-131.6, 74.0))
    _sign(b, "z+", 82.0, -134.8, y + 8.1, 8.0, 1.2, "GULL POST OFFICE", "#fff6e8", "#b03020")
    b.rig("skywhales_washing", -142.6, y + 9.0, 75.0, q=[-141.0, y + 9.0, 75.0], n=1, seed=5.0)
    # south: the inn, its balcony, and the net loft
    _cottage(b, -153.4, -139.4, 110.0, 124.0, y, 14.6, "#fbe6b8", "#9a4a5a", "z-", door=TEAL, shutter="#9a4a5a", pots=PINK,
             chimney=(-142.0, 119.0), tiers=6)
    _sign(b, "z-", 110.0, -146.4, y + 9.0, 9.6, 1.5, "THE BLOWHOLE INN", "#2a4a6a", "#ffe9b0")
    b.rig("skywhales_vane", -149.0, y + 14.6 + 0.7 + 7.8 + 0.45, 117.0, seed=1.0)
    for x, z in ((-155.0, 113.0), (-138.8, 109.2)):
        _barrel(b, x, 30.0 if x > -150.0 else OONA_HULL.back(x, z - 96.0), z, 1.0, 2.6, TEAL)
    _loft(c, rng)


def _loft(c: Course, rng: random.Random) -> None:
    """The net loft on its stilts, nets hung out to dry under it."""
    b = c.b
    x0, x1, z0, z1, y = -137.4, -129.4, 111.2, 122.7, 30.0
    for x in (x0 + 0.5, x1 - 0.5):
        for z in (z0 + 0.5, z1 - 0.5):
            _b(b, x - 0.5, x + 0.5, y, y + 8.0, z - 0.5, z + 0.5, PLANK_D)
    _b(b, x0, x1, 13.0, y, z0, z1, STONE_D)
    _b(b, x0 - 0.4, x1 + 0.4, y + 8.0, y + 9.0, z0 - 0.4, z1 + 0.4, PLANK)
    _b(b, x0, x1, y + 9.0, y + 16.0, z0, z1, "#7a8ea6")
    for k in range(4):
        _d(b, x0 - 0.06, x1 + 0.06, y + 10.2 + k * 1.6, y + 10.35 + k * 1.6, z0 - 0.06, z1 + 0.06, "#64788e")
    _window(b, "z-", z0, -133.4, y + 12.6, 2.6, 3.0, shutter=YELLOW)
    _window(b, "x+", x1, 117.0, y + 12.6, 2.6, 3.0)
    _window(b, "x-", x0, 117.0, y + 12.6, 2.6, 3.0, lit=False)
    _window(b, "z+", z1, -133.4, y + 12.6, 2.6, 3.0, lit=False)
    _b(b, x0 - 0.7, x1 + 0.7, y + 16.0, y + 16.6, z0 - 0.7, z1 + 0.7, WHITE)
    gable(b, (x0, x1, z0, z1), y + 16.6, "#3e6a9a", along="z", tiers=4, rise=1.3, overhang=0.6)
    # the hoist, and what is stored below
    _b(b, -134.0, -132.8, y + 18.4, y + 19.4, z0 - 3.6, z0 - 0.6, PLANK_D)
    b.rig("skywhales_hoist", -133.4, y + 18.4, z0 - 3.0, drop=7.0, seed=1.0)
    _barrel(b, -135.6, y, 121.0)
    _barrel(b, -132.8, y, 121.2, colour=TEAL)
    _crate(b, -135.4, y, 117.6, 3.0)
    b.rig("skywhales_net", x0 + 0.5, y + 7.8, z0 + 0.4, q=[x1 - 0.5, y + 7.8, z0 + 0.4], drop=4.4, seed=2.0)


def _stall(b: ArenaArea, x: float, y: float, z: float, colour: str) -> None:
    """A market stall: a trestle, boxes of fish and fallen stars, a striped awning."""
    _b(b, x - 2.6, x + 2.6, y, y + 2.6, z - 1.2, z + 1.2, PLANK_L)
    _d(b, x - 2.7, x + 2.7, y + 1.1, y + 1.5, z - 1.3, z + 1.3, PLANK_D)
    for dx in (-2.8, 2.8):
        _b(b, x + dx - 0.15, x + dx + 0.15, y, y + 7.4, z - 1.5, z - 1.2, WHITE)
        _b(b, x + dx - 0.15, x + dx + 0.15, y, y + 6.6, z + 1.2, z + 1.5, WHITE)
    for k in range(6):
        b.box([x - 3.0 + (k + 0.5), y + 7.3, z], [1.0, 0.25, 4.4], (colour, WHITE)[k % 2], r=[0.24, 0.0, 0.0], collide=False)
    for k, dx in enumerate((-1.7, 0.0, 1.7)):
        _d(b, x + dx - 0.7, x + dx + 0.7, y + 2.6, y + 3.0, z - 0.9, z + 0.9, ("#8ab8d0", PLANK, "#e8f4fa")[k])
        for j in range(3):
            _d(b, x + dx - 0.45, x + dx + 0.45, y + 3.0, y + 3.25, z - 0.7 + j * 0.5, z - 0.4 + j * 0.5,
               ("#6a8aa8", "#f0a03a", "#fff0a8")[k], material="neon" if k == 2 else "")


def _hall(c: Course, rng: random.Random) -> None:
    """The fish hall: in at one end, down the ice past the counters, out at the
    other.  Its roof is a terrace, with skylights to look down through."""
    b = c.b
    x0, x1, z0, z1, y, top = -128.0, -108.0, 84.0, 108.0, 30.0, 40.0
    _b(b, x0, x1, 13.0, 29.0, z0, z1, STONE_D)
    _b(b, x0, x1, 29.0, y, z0, 90.0, PLANK_L)
    _b(b, x0, x1, 29.0, y, 102.0, z1, PLANK_L)
    _b(b, x0, x1, 29.0, y, 90.0, 102.0, "#d2f0fb", studs=True, material="glass")
    for z in (90.0, 102.0):
        _d(b, x0 + 1.0, x1 - 1.0, y, y + 0.1, z - 0.2, z + 0.2, "#8ac8e0")
    c.ice(x0 + 0.5, x1 - 0.5, 90.0, 102.0, y, grip=5.0)
    wall = "#e8efe8"
    for x in (x0, x1 - 1.0):                                  # the ends, each with its wide doorway
        _b(b, x, x + 1.0, y, top, z0, 90.0, wall)
        _b(b, x, x + 1.0, y, top, 102.0, z1, wall)
        _b(b, x, x + 1.0, 39.0, top, 90.0, 102.0, wall)
    for za, zb in ((z0, z0 + 1.0), (z1 - 1.0, z1)):
        _b(b, x0 + 1.0, x1 - 1.0, y, top, za, zb, wall)
    for face, at in (("z-", z0), ("z+", z1)):
        for x in (-122.5, -118.0, -113.5):
            _window(b, face, at, x, y + 5.4, 2.6, 3.4, frame=TEAL)
        _face(b, face, at, -118.0, y + 1.4, 20.4, 0.5, 0.18, TEAL)
    # the doorways' green frames and the boards over them
    for face, at in (("x-", x0), ("x+", x1)):
        for z in (89.6, 102.4):
            _face(b, face, at, z, y + 4.6, 0.8, 9.2, 0.5, TEAL, collide=True)
        _face(b, face, at, 96.0, y + 9.5, 13.6, 0.7, 0.6, TEAL)
    _sign(b, "x-", x0, 96.0, 40.75, 12.0, 1.5, "STARFISH MARKET", "#1e4a5a", "#fff0a8", frame=BRASS)
    _sign(b, "x+", x1, 96.0, 40.75, 12.0, 1.5, "FALLEN FRESH DAILY", "#1e4a5a", "#fff0a8", frame=BRASS)
    # the roof, its parapet (open where the crates come up and where the mill is), its skylights
    _b(b, x0 - 0.7, x1 + 0.7, top, ROOF, z0 - 0.7, z1 + 0.7, "#5a94a8", studs=True)
    for xa, xb, za, zb in ((x0 - 0.7, x0 - 0.1, z0 - 0.7, 102.0), (x1 + 0.1, x1 + 0.7, z0 - 0.7, 98.0),
                           (x0 - 0.1, x1 + 0.1, z0 - 0.7, z0 - 0.1), (x0 - 0.1, x1 + 0.1, z1 + 0.1, z1 + 0.7)):
        _b(b, xa, xb, ROOF, ROOF + 1.4, za, zb, WHITE)
    for z in (90.0, 96.5):
        _b(b, -122.0, -114.0, ROOF, ROOF + 1.6, z - 1.6, z + 1.6, WHITE)
        _b(b, -121.6, -114.4, ROOF + 1.6, ROOF + 2.0, z - 1.3, z + 1.3, WARM, material="neon")
    c.power(-112.0, ROOF, 104.0)
    b.rig("skywhales_washing", -126.0, ROOF + 7.0, 86.0, q=[-110.0, ROOF + 7.0, 86.0], n=6, seed=1.0)
    for x in (-126.0, -110.0):
        _b(b, x - 0.2, x + 0.2, ROOF, ROOF + 7.4, 85.8, 86.2, PLANK_D)
    b.rig("skywhales_cat", -123.6, ROOF + 1.4, 108.4, yaw=2.6, seed=1.0)
    # inside: rafters, with floats and the smaller stars hung up to dry
    for x in (-123.0, -118.0, -113.0):
        _b(b, x - 0.4, x + 0.4, 39.0, top, 85.0, 107.0, PLANK_D)
        for k in range(7):
            z = 88.6 + k * 2.5
            d = 0.5 + 0.35 * ((k * 3 + int(-x)) % 3)
            _d(b, x - 0.05, x + 0.05, 39.0 - d, 39.0, z - 0.05, z + 0.05, IRON)
            if (k + int(-x)) % 2:
                b.add("star", [x, 39.0 - d - 0.35, z], [0.9, 0.9, 0.28], "#fff0a8", collide=False, material="neon", r=[0.0, math.pi / 2.0, 0.3 * k])
            else:
                _d(b, x - 0.35, x + 0.35, 39.0 - d - 0.7, 39.0 - d, z - 0.35, z + 0.35, ("#ff8a3a", TEAL, YELLOW)[k % 3])
    # inside: counters with the night's catch, scales, crates, lamps on long flexes
    for za, zb, s in ((85.0, 88.0, 1.0), (104.0, 107.0, -1.0)):
        _b(b, -125.0, -111.0, y, y + 3.0, za, zb, "#d8e8ec")
        _d(b, -125.2, -110.8, y + 2.6, y + 3.02, za - 0.2, zb + 0.2, TEAL)
        for k in range(5):
            x = -123.6 + k * 2.8
            _d(b, x - 1.1, x + 1.1, y + 3.0, y + 3.2, za + 0.4, zb - 0.4, "#f4fbff")
            for j in range(3):
                if (k + (s > 0)) % 2:
                    b.add("star", [x - 0.6 + j * 0.6, y + 3.42, (za + zb) / 2.0 + 0.3 * (j % 2)], [0.8, 0.8, 0.26], "#fff0a8",
                          collide=False, material="neon", r=[-1.2, j * 0.8, 0.0])
                else:
                    _d(b, x - 0.9 + j * 0.65, x - 0.5 + j * 0.65, y + 3.2, y + 3.43, za + 0.7, zb - 0.7,
                       ("#7a9ab8", "#f08a5a", "#8ab88a")[j])
        for x in (-122.0, -114.0):
            _b(b, x - 0.06, x + 0.06, 39.3, top, (za + zb) / 2.0 - 0.06, (za + zb) / 2.0 + 0.06, IRON)
            _d(b, x - 0.9, x + 0.9, 38.9, 39.3, (za + zb) / 2.0 - 0.9, (za + zb) / 2.0 + 0.9, TEAL)
            _d(b, x - 0.5, x + 0.5, 38.5, 38.9, (za + zb) / 2.0 - 0.5, (za + zb) / 2.0 + 0.5, WARM, material="neon")
    _picture(b, "z+", 85.0, -118.0, y + 6.6, 3.4, 3.2, "sw_chart", frame=PLANK_D)
    _sign(b, "z-", 107.0, -118.0, y + 9.1, 8.0, 0.9, "NO WISHING ON STOCK", "#f8f4e8", "#1e4a5a")
    _crate(b, -110.4, y, 87.6, 2.4, stars=True)
    _folk(b, -120.0, y, 84.9 + 0.0, 0.0, "monger", n=1, seed=6.0, up=0.0)
    _folk(b, -115.0, y, 107.1, math.pi, "monger", n=1, seed=7.0, up=0.0)
    c.node(-129.0, y, 96.0)
    c.node(-110.0, y, 96.0)


def _mill(c: Course, rng: random.Random) -> None:
    """The mill on her shoulders, over the street: in at its door between the sails and
    out at the back.  The stage round it is the way for whoever comes by the roofs."""
    b = c.b
    y = 33.0
    # up three steps to the mill yard
    flight(b, "x", -108.0, -105.0, 88.0, 104.0, 30.0, y, COBBLE_D, fill=13.0, rise=1.0)
    _b(b, -108.0, -105.0, 13.0, y, 84.0, 88.0, STONE)
    _b(b, -108.0, -105.0, 13.0, y, 104.0, 108.0, STONE)
    _b(b, -105.0, -79.0, 13.0, 32.0, 84.0, 108.0, STONE_D)
    _b(b, -105.0, -95.0, 32.0, y, 84.0, 108.0, GRASS, studs=True, material="grass")
    _d(b, -105.0, -95.0, y, y + 0.06, 92.0, 100.0, COBBLE)
    for za, zb in ((84.0, 87.0), (105.0, 108.0)):
        _b(b, -95.0, -79.0, 32.0, y, za, zb, GRASS, studs=True, material="grass")
    hub = (-96.8, 50.0, 96.0)
    sails = c.machine("skywhales_sails", p=b.at(*hub), r=16.5, r0=2.0, w=4.0, arms=4, speed=0.9, th=0.8,
                      look="skywhales_sails", c=["#fff6e8", "#e8dcc4", PLANK_D, RED])
    # the ground floor, with the street through it
    x0, x1 = -95.0, -79.0
    brick, pale = "#fdf2dc", "#efdcbc"
    _b(b, x0, x1, 32.0, y, 87.0, 105.0, PLANK_L)
    _b(b, x0, x1, y, 42.5, 87.0, 92.0, brick)
    _b(b, x0, x1, y, 42.5, 100.0, 105.0, brick)
    _b(b, x0, x1, 42.5, 47.0, 87.0, 105.0, brick)
    _b(b, x0 + 1.0, x1 - 1.0, 47.0, 55.0, 88.0, 104.0, pale)
    _b(b, x0 + 2.0, x1 - 2.0, 55.0, 62.0, 89.0, 103.0, brick)
    for ya, yb, m in ((62.0, 63.4, 1.0), (63.4, 65.6, 2.6), (65.6, 67.4, 4.4), (67.4, 68.6, 6.0)):
        _b(b, x0 + m, x1 - m, ya, yb, 87.0 + m, 105.0 - m, RED if m != 2.6 else "#c23a2c")
    _b(b, x0 + 0.8, x1 - 0.8, 54.6, 55.2, 87.8, 104.2, PLANK_D)
    _b(b, x0 + 1.8, x1 - 1.8, 61.6, 62.2, 88.8, 103.2, PLANK_D)
    # the axle and its cap, out through the wall to the hub
    _b(b, -97.4, -94.0, 49.2, 50.8, 95.2, 96.8, PLANK_D)
    for z0, z1 in ((91.6, 92.0), (100.0, 100.4)):             # the door posts and the lintel
        _face(b, "x-", x0, (z0 + z1) / 2.0, y + 4.75, 1.0, 9.5, 0.5, RED, collide=True)
        _face(b, "x+", x1, (z0 + z1) / 2.0, y + 4.75, 1.0, 9.5, 0.5, RED, collide=True)
    _face(b, "x-", x0, 96.0, 43.0, 9.8, 0.9, 0.6, RED, collide=True)
    _face(b, "x+", x1, 96.0, 43.0, 9.8, 0.9, 0.6, RED, collide=True)
    _sign(b, "x-", x0, 96.0, 45.1, 9.0, 1.7, "MIND THE SAILS", "#fff6e8", "#b03020")
    for face, at, u in (("z-", 88.0, -87.0), ("z+", 104.0, -87.0)):
        _window(b, face, at, u, 52.0, 2.4, 3.0, frame=PLANK_D)
    _window(b, "x-", x0 + 2.0, 96.0, 58.0, 2.4, 3.0, frame=PLANK_D)
    _window(b, "x+", x1 - 1.0, 96.0, 52.0, 2.4, 3.0, frame=PLANK_D)
    # inside: sacks, the stones, and the gears going round overhead
    for x, z, s in ((-92.6, 93.0, 1.0), (-90.4, 93.0, 1.2), (-82.0, 99.0, 1.1), (-84.4, 99.0, 0.9)):
        _b(b, x - 1.0, x + 1.0, y, y + 1.8 * s, z - 0.9, z + 0.9, "#ead9b8")
        _d(b, x - 0.4, x + 0.4, y + 1.8 * s, y + 1.8 * s + 0.4, z - 0.4, z + 0.4, "#c8b48c")
    b.rig("skywhales_gears", -87.0, 41.2, 96.0, seed=1.0)
    for x in (-91.0, -83.0):
        _face(b, "z+", 92.0, x, y + 6.6, 1.0, 1.4, 0.18, WARM, material="neon")
        _face(b, "z-", 100.0, x, y + 6.6, 1.0, 1.4, 0.18, WARM, material="neon")
    # the stage
    for xa, xb, za, zb in ((-95.0, -75.0, 105.0, 109.4), (-79.0, -75.0, 87.0, 105.0)):
        _b(b, xa, xb, 41.7, 42.5, za, zb, PLANK_L, studs=True)
    for x in (-93.0, -87.0, -81.0):
        b.box([x, 39.4, 107.0], [0.5, 6.4, 0.5], PLANK_D, r=[0.78, 0.0, 0.0], collide=False)
    for z in (89.0, 103.0):
        b.box([-77.0, 39.4, z], [0.5, 6.4, 0.5], PLANK_D, r=[0.0, 0.0, 0.78], collide=False)
    _rail(b, -93.0, -75.0, 109.0, 109.4, 42.5)
    _b(b, -87.9, -86.1, 42.5, 48.0, 104.0, 104.4, BLUE)
    # the yard: a hay cart's worth of flour, hens and the miller
    _b(b, -104.4, -101.6, y, y + 2.6, 85.0, 88.6, "#ead9b8")
    _barrel(b, -103.0, y, 106.0)
    _lamp(b, -104.2, y, 104.6)
    _lamp(b, -104.2, y, 90.4)
    b.rig("skywhales_hens", -99.5, y, 105.8, r=2.2, n=3, seed=1.0)
    _folk(b, -99.4, y, 86.0, 0.6, "miller", n=1, seed=8.0)
    c.node(-101.8, y, 96.0, m=sails)
    c.node(-91.0, y, 96.0)


def _pier(c: Course, rng: random.Random) -> None:
    """The pier, out over her brow and on past her nose, two bays of it long gone.
    At the end of it people fish for stars, and the calves come by."""
    b = c.b
    y = 33.0
    for x0, x1, z0, z1 in ((-79.0, -70.0, 90.0, 102.0), (-64.0, -57.0, 91.0, 101.0), (-50.0, -38.0, 87.0, 105.0)):
        n = int(round((x1 - x0) / 1.0))
        for k in range(n):
            _b(b, x0 + k * (x1 - x0) / n + 0.04, x0 + (k + 1) * (x1 - x0) / n - 0.04, y - 0.5, y, z0, z1,
               (PLANK_L, PLANK)[k % 2] if (k * 7) % 5 else "#c98a50")
        for z in (z0 + 1.2, z1 - 1.2):
            _b(b, x0, x1, y - 1.5, y - 0.5, z - 0.5, z + 0.5, PLANK_D)
    hull = OONA_HULL
    for x in (-77.0, -71.4, -62.8, -58.2):
        for z in (92.2, 99.8):
            _b(b, x - 0.6, x + 0.6, hull.back(x, z - 96.0) - 2.0, y - 1.5, z - 0.6, z + 0.6, PLANK_D)
    for z in (90.0, 102.0):                                   # the last bay stands on long struts off her brow
        b.box([-52.0, 25.0, z], [0.9, 18.0, 0.9], PLANK_D, r=[0.0, 0.0, -0.72], collide=False)
        b.box([-49.0, 27.6, z], [0.7, 12.0, 0.7], PLANK_D, r=[0.0, 0.0, -0.5], collide=False)
        zz = 88.2 if z < 96.0 else 103.8
        _d(b, -51.0, -39.0, y - 2.1, y - 1.5, zz - 0.4, zz + 0.4, PLANK_D)
    for x in (-49.4, -38.6):
        for z in (87.6, 104.4):
            _b(b, x - 0.5, x + 0.5, y - 4.0, y + 3.0, z - 0.5, z + 0.5, PLANK_D)
            _b(b, x - 0.7, x + 0.7, y + 3.0, y + 3.5, z - 0.7, z + 0.7, WHITE)
    # what is on it
    _lamp(b, -72.0, y, 91.2)
    _lamp(b, -57.8, y, 100.2, 6.0)
    _crate(b, -76.6, y, 100.4, 2.6, stars=True)
    _crate(b, -46.6, y, 103.4, 2.6, stars=True)
    _barrel(b, -44.0, y, 88.4, 1.0, 2.4, TEAL)
    # the departures board
    for z in (88.6, 91.8):
        _b(b, -49.4, -49.0, y, y + 8.0, z - 0.2, z + 0.2, PLANK_D)
    _b(b, -49.5, -48.9, y + 4.9, y + 8.4, 88.0, 92.4, "#1c3048")
    _face(b, "x-", -49.5, 90.2, y + 7.6, 4.0, 1.1, 0.1, "#1c3048", decal="t~CALVES~#1c3048~#ffd86a~3.60")
    _face(b, "x-", -49.5, 90.2, y + 6.55, 4.0, 0.8, 0.1, "#1c3048", decal="t~EVERY 3 SECONDS~#1c3048~#bfe6ff~5.00")
    _face(b, "x-", -49.5, 90.2, y + 5.6, 4.0, 0.8, 0.1, "#1c3048", decal="t~MIND THE GAP~#1c3048~#ff9a7a~5.00")
    _folk(b, -43.0, y, 104.0, 0.0, "fish", n=2, seed=9.0)
    _folk(b, -42.0, y, 88.0, math.pi, "fish", n=1, seed=11.0)
    _folk(b, -48.4, y, 101.6, 1.3, "point", n=1, seed=12.0)
    # her blowhole, beside the pier: fall off by it and she puts you back
    hy = hull.back(-74.0, 13.0)
    _b(b, -79.0, -69.0, hy - 1.5, hy + 0.5, 78.4, 88.4, OONA_L)
    for z in (81.6, 85.2):
        _b(b, -76.6, -71.4, hy + 0.5, hy + 1.1, z - 0.6, z + 0.6, OONA_D)
    c.spout(-74.0, hy + 0.5, 83.4, rise=15.0, r=2.2, every=5.0, blows=1.4, line=False, look="skywhales_spout", s=0.8)
    c.node(-80.6, y, 96.0)
    c.node(-71.6, y, 96.0, JUMP)
    c.node(-60.5, y, 96.0)
    c.node(-58.6, y, 96.0, JUMP)
    c.node(-47.0, y, 96.0)
    c.checkpoint(-45.0, y, 96.0, "the pier", yaw=EAST, r=5.0)


# ================================ 2. the school run, and Tilda in the middle of it
CALF = [(0.0, -6.5, 6.4), (0.0, 0.0, 7.4), (0.0, 6.5, 6.4)]      # what there is to stand on


def _school_run(c: Course, rng: random.Random) -> None:
    """The calves going round and round between the grown-ups: three on a level loop
    from the pier to Tilda, a ray who has been a zebra crossing for years, and three
    that come up out of the cloud, go by the Lamplighter's landing stage and dive."""
    b = c.b
    c.mover([(-24.0, 31.5, 97.0), (-11.0, 32.0, 95.5), (2.0, 32.0, 97.0), (9.0, 30.0, 104.5), (2.0, 27.0, 112.5),
             (-11.0, 26.0, 114.5), (-24.0, 27.0, 112.5), (-30.0, 29.5, 104.5)], loop=True, n=3, turn=True,
            beads=CALF, thick=4.0, speed=11.0, bob=0.8, bob_every=4.0, board=JUMP, leave=JUMP,
            start=(-39.8, 33.0, 96.0), look="skywhales_calf", c=["#6aa8dc", "#4f88bf", "#a8d4f2", BELLY], who=0,
            twist={"bob": 2.4})
    _tilda(b, rng)
    c.node(21.0, 33.0, 96.0)
    c.mover([(46.0, 32.0, 94.0), (58.0, 34.0, 92.0), (70.0, 33.0, 91.0), (80.0, 24.0, 88.0), (80.0, 9.0, 80.0),
             (64.0, 0.0, 75.0), (46.0, 1.0, 76.0), (38.0, 8.0, 82.0), (39.0, 21.0, 90.0)], loop=True, n=3, turn=True,
            beads=CALF, thick=4.0, speed=12.0, low=29.5, board=JUMP, leave=JUMP, start=(32.4, 33.0, 95.0),
            look="skywhales_calf", c=["#58b8b0", "#2f9298", "#a4e4dc", BELLY], who=3, bob=0.3, bob_every=4.0,
            twist={"bob": 1.8})


def _tilda(b: ArenaArea, rng: random.Random) -> None:
    """Tilda the ray: a back broad enough to stand on, a zebra crossing painted across it
    and a beacon at each end of that."""
    top, dark, pale = "#465088", "#38406e", "#6c78b4"
    y = 33.0
    _b(b, 16.0, 34.0, 31.2, y, 88.0, 104.0, top, studs=True)
    _b(b, 18.0, 32.0, 29.6, 31.2, 90.0, 102.0, BELLY)
    for s in (-1.0, 1.0):
        z0, z1 = sorted((96.0 + s * 8.0, 96.0 + s * 13.0))
        _b(b, 17.0, 32.0, 31.0, y - 0.8, z0, z1, dark, studs=True)
        _b(b, 18.0, 31.0, 30.2, 31.0, z0, z1, BELLY)
        z0, z1 = sorted((96.0 + s * 3.2, 96.0 + s * 5.6))
        _b(b, 34.0, 38.0, 31.0, 32.6, z0, z1, dark)                # the horns either side of her mouth
        _b(b, 37.0, 39.4, 30.4, 32.0, z0 + 0.3, z1 - 0.3, pale)
        b.rig("skywhales_raywing", 25.0, 31.6, 96.0 + s * 13.0, side=s, skin=dark, under=BELLY, seed=s)
        # her eye, on the corner of her head
        _b(b, 31.4, 33.4, y, y + 1.2, 96.0 + s * 7.4 - 0.7, 96.0 + s * 7.4 + 0.7, pale)
        _d(b, 33.4, 33.56, y + 0.2, y + 1.0, 96.0 + s * 7.4 - 0.5, 96.0 + s * 7.4 + 0.5, "#fff6d8")
        _d(b, 33.56, 33.66, y + 0.3, y + 0.8, 96.0 + s * 7.4 - 0.2, 96.0 + s * 7.4 + 0.2, "#1c1c2a")
    b.rig("skywhales_raytail", 16.4, 31.2, 96.0, len=24.0, skin=dark, seed=1.0)
    for k in range(6):                                         # the crossing
        _d(b, 17.6 + k * 2.5, 19.0 + k * 2.5, y, y + 0.08, 92.4, 99.6, "#fdfaf0")
    for x, z in ((17.4, 90.0), (32.6, 102.0)):                 # its beacons
        for k in range(5):
            _b(b, x - 0.3, x + 0.3, y + k * 1.4, y + (k + 1) * 1.4, z - 0.3, z + 0.3, ("#22222a", "#fdfaf0")[k % 2])
        b.rig("skywhales_beacon", x, y + 7.0, z, seed=x)
    for x, z, s in ((19.0, 102.6, 1.2), (28.0, 89.4, 1.6), (24.0, 102.8, 0.9), (22.0, 89.6, 1.0), (31.4, 89.8, 0.8)):
        _d(b, x - s / 2.0, x + s / 2.0, y, y + 0.06, z - s / 2.0, z + s / 2.0, "#e8ecff")
    _folk(b, 25.0, y, 101.4, math.pi, "patrol", n=1, seed=20.0)


# ================================================= 3. the Lamplighter's lighthouse
LAMP_HULL = Hull(((38.0, 5.0, 27.0, 20.0), (50.0, 12.0, 31.0, 13.0), (66.0, 22.0, 34.0, 4.0), (86.0, 28.0, 35.0, -3.0),
                  (112.0, 30.0, 35.0, -6.0), (134.0, 27.0, 34.5, -3.0), (148.0, 20.0, 31.0, 4.0), (157.0, 11.0, 26.0, 10.0)),
                 112.0, (35.0, 33.5, 32.0, 30.5, 28.5, 26.0, 23.0, 19.5, 16.0, 12.5, 9.0, 5.5, 2.0, -1.5, -6.0))
TX0, TX1, TZ0, TZ1 = 90.0, 112.0, 101.0, 123.0                 # the tower
STEP = "#d8ccc0"


def _lamplighter(c: Course, rng: random.Random) -> None:
    """The second whale: the landing stage by her tail, the keeper's garden, and the
    lighthouse she has carried so long that she glows in the dark."""
    b = c.b
    hull = LAMP_HULL
    hull.build(b, _skin(LAMP, LAMP_D, LAMP_L, lambda u: 10.0 + 6.0 * max(0.0, (u - 0.6) / 0.4) - 2.0 * (1.0 - u), 28.0,
                        seed=5), solid=13.0, studs=16.0)
    _barnacles(b, hull, 56.0, 148.0, 0.0, 10.0, 26, rng)
    _spots(b, hull, 50.0, 150.0, 4.0, 13.0, 40, rng, GLOW, (0.6, 1.5))
    _mouth(b, hull, (122.0, 14.0), (157.0, 17.0), "#184c54", sag=4.0)
    for x in (84.0, 118.0):
        hull.strap(b, x, 2.0, PLANK_D, buckle=BRASS)
    for s in (-1.0, 1.0):
        b.rig("skywhales_eye", 116.0, 19.4, 112.0 + s * 30.0, yaw=0.0 if s > 0 else math.pi, s=5.0, skin=LAMP, lid=LAMP_D,
              iris="#9af0e0", seed=3.0 + s)
        b.rig("skywhales_fin", 104.0, 7.0, 112.0 + s * 28.0, side=s, len=38.0, skin=LAMP, under=BELLY, seed=2.0 + s)
    b.rig("skywhales_tail", 40.0, 23.5, 112.0, span=46.0, skin=LAMP, dark=LAMP_D, under=BELLY, seed=2.0)
    b.rig("skywhales_wake", 98.0, 4.0, 112.0, len=116.0, half=28.0, seed=2.0)
    _landing_stage(c, rng)
    _garden(c, rng)
    _tower(c, rng)
    _foredeck(b, rng)
    for k in range(16):
        _drape(b, hull, rng.uniform(52.0, 150.0), rng.choice((-1.0, 1.0)), 29.0, rng.randint(2, 5), rng.choice((1.2, 1.8, 2.6)), ("#2c9a6a", "#3cb27c"))


def _foredeck(b: ArenaArea, rng: random.Random) -> None:
    """Forward of the tower, where only the keeper goes: the fog horn, the boat on its
    davits, the oil store, a bench for looking at it all."""
    hull = LAMP_HULL
    y = hull.back(128.0)
    _b(b, 113.0, 146.0, y - 2.6, y + 0.5, 106.0, 118.0, PLANK_L, studs=True)
    for k in range(7):
        _d(b, 113.0 + k * 4.8, 113.3 + k * 4.8, y + 0.5, y + 0.55, 106.0, 118.0, PLANK_D)
    y += 0.5
    _b(b, 130.0, 134.0, y, y + 3.0, 110.0, 114.0, IRON)                          # the horn
    for k, (x0, x1, r) in enumerate(((128.0, 134.0, 0.9), (134.0, 137.0, 1.3), (137.0, 139.6, 1.9), (139.6, 141.6, 2.7), (141.6, 143.0, 3.6))):
        _b(b, x0, x1, y + 5.0 - r, y + 5.0 + r, 112.0 - r, 112.0 + r, (BRASS, "#d09a34")[k % 2], material="metal")
    _d(b, 143.0, 143.1, y + 2.4, y + 7.6, 109.4, 114.6, "#3a2a1a")
    _b(b, 131.4, 132.6, y + 3.0, y + 4.2, 111.4, 112.6, IRON)
    for k in range(5):                                                         # oil
        _barrel(b, 118.0 + (k % 3) * 2.5, y + (2.8 if k > 2 else 0.0), 107.4 + (0.3 if k > 2 else 0.0), 1.15, 2.8, ("#e2503c", TEAL, "#e2503c")[k % 3])
    _b(b, 120.0, 126.0, y + 1.3, y + 1.7, 115.6, 117.2, PLANK)                  # the bench
    for x in (120.6, 125.4):
        _b(b, x - 0.2, x + 0.2, y, y + 1.3, 115.8, 117.0, PLANK_D)
    _b(b, 120.0, 126.0, y + 2.2, y + 3.4, 117.2, 117.5, PLANK)
    for x in (122.0, 138.0):                                                   # the boat, slung out over her side
        _b(b, x - 0.3, x + 0.3, hull.back(x, 24.0) - 1.0, y + 7.0, 134.4, 135.0, WHITE)
        _b(b, x - 0.3, x + 0.3, y + 7.0, y + 7.6, 134.4, 141.0, WHITE)
        _d(b, x - 0.06, x + 0.06, y + 2.6, y + 7.0, 140.3, 140.42, "#e8dcc0")
    for x0, x1, y0, y1, z0, z1, col in ((120.0, 140.0, y + 0.6, y + 2.6, 138.4, 142.4, RED), (118.6, 120.0, y + 1.2, y + 2.8, 139.2, 141.6, RED), (140.0, 141.6, y + 1.2, y + 2.8, 139.2, 141.6, RED),
                                        (121.0, 139.0, y - 0.2, y + 0.6, 139.2, 141.6, WHITE), (124.0, 125.0, y + 2.6, y + 2.9, 138.4, 142.4, PLANK), (134.0, 135.0, y + 2.6, y + 2.9, 138.4, 142.4, PLANK)):
        _b(b, x0, x1, y0, y1, z0, z1, col)
    for x in (116.0, 145.0):
        _lamp(b, x, y, 117.0, 6.0)


def _landing_stage(c: Course, rng: random.Random) -> None:
    b = c.b
    y = 36.0
    c.deck(58.0, 78.0, 98.5, 116.0, y, skip=("x1",))
    for x in (60.0, 67.0, 74.0):
        for z in (100.0, 107.0, 114.5):
            _b(b, x - 0.6, x + 0.6, LAMP_HULL.back(x, z - 112.0) - 1.6, y - 2.4, z - 0.6, z + 0.6, PLANK_D)
    for x in (60.4, 75.6):
        _b(b, x - 0.5, x + 0.5, y, y + 2.6, 98.9, 99.9, PLANK_D)
        _b(b, x - 0.7, x + 0.7, y + 2.6, y + 3.0, 98.7, 100.1, WHITE)
    _lamp(b, 60.0, y, 114.6)
    _crate(b, 63.4, y, 114.2, 2.8, stars=True)
    _crate(b, 66.8, y, 114.6, 2.2)
    b.rig("skywhales_lifebuoy", 75.6, y + 2.0, 98.86, seed=1.0)
    _b(b, 59.0, 59.6, y, y + 15.0, 99.2, 99.8, WHITE)
    _b(b, 58.7, 59.9, y + 15.0, y + 15.8, 98.9, 100.1, BRASS, material="metal")
    b.rig("skywhales_streamers", 59.1, y + 14.0, 99.5, n=3, seed=2)
    _folk(b, 61.4, y, 111.6, 2.2, "wave", n=1, seed=22.0)
    c.node(69.0, y, 104.0)
    c.node(73.0, y, 107.0)
    c.checkpoint(74.0, y, 107.0, "the Lamplighter", yaw=EAST, r=5.0)


def _garden(c: Course, rng: random.Random) -> None:
    """The keeper's garden: beds in rows, a bean row, a scarecrow for the gulls, the
    hens and the cottage."""
    b = c.b
    y = 38.0
    flight(b, "x", 78.0, 80.0, 100.0, 116.0, 36.0, y, COBBLE_D, fill=26.0, rise=1.0)
    _b(b, 80.0, 90.0, 26.0, y - 0.8, 99.0, 125.0, STONE_D)
    _b(b, 80.0, 90.0, y - 0.8, y, 99.0, 125.0, GRASS, studs=True, material="grass")
    _d(b, 80.0, 90.0, y, y + 0.06, 108.4, 115.6, COBBLE)
    _b(b, 78.0, 80.0, 26.0, y, 116.0, 125.0, STONE)
    _b(b, 78.0, 80.0, 26.0, 36.0, 96.6, 100.0, STONE)
    for k, z in enumerate((100.4, 102.8, 105.2, 118.4, 120.8, 123.2)):
        _b(b, 81.0, 89.0, y, y + 0.5, z - 0.8, z + 0.8, "#7a5638")
        for j in range(5):
            x = 81.9 + j * 1.55
            if k % 3 == 0:                                     # cabbages, carrots, sunflowers
                _d(b, x - 0.55, x + 0.55, y + 0.5, y + 1.15, z - 0.55, z + 0.55, LEAF)
                _d(b, x - 0.32, x + 0.32, y + 1.15, y + 1.5, z - 0.32, z + 0.32, "#a8e088")
            elif k % 3 == 1:
                _d(b, x - 0.2, x + 0.2, y + 0.5, y + 0.8, z - 0.2, z + 0.2, "#ff8a3a")
                _d(b, x - 0.4, x + 0.4, y + 0.8, y + 1.4, z - 0.1, z + 0.1, LEAF)
            else:
                _d(b, x - 0.1, x + 0.1, y + 0.5, y + 3.2 + 0.4 * (j % 2), z - 0.1, z + 0.1, LEAF_D)
                _d(b, x - 0.55, x + 0.55, y + 3.2 + 0.4 * (j % 2), y + 4.3 + 0.4 * (j % 2), z - 0.16, z + 0.16, YELLOW)
                _d(b, x - 0.26, x + 0.26, y + 3.5 + 0.4 * (j % 2), y + 4.0 + 0.4 * (j % 2), z - 0.22, z + 0.22, "#6a4422")
    b.rig("skywhales_hens", 85.0, y, 107.0, r=2.6, n=3, seed=2.0)
    # the cottage, on her shoulder
    _cottage(b, 78.0, 90.0, 127.0, 138.0, y, 10.0, "#fdf6e6", TEAL, "z-", door="#e06a3a", shutter=RED, pots=YELLOW, base=20.0,
             chimney=(80.6, 134.0))
    _sign(b, "z-", 127.0, 84.0, y + 9.0, 7.6, 1.2, "KEEPER'S COTTAGE", "#2a5a5e", "#ffe9b0")
    _b(b, 80.0, 90.0, 26.0, y, 125.0, 126.6, COBBLE_D)
    b.rig("skywhales_washing", 92.0, y + 7.0, 126.4, q=[108.0, y + 6.0, 134.0], n=6, seed=3.0)
    _b(b, 91.8, 92.2, 26.0, y + 7.4, 126.2, 126.6, PLANK_D)
    _b(b, 107.8, 108.2, 24.0, y + 6.4, 133.8, 134.2, PLANK_D)


def _tower(c: Course, rng: random.Random) -> None:
    """The lighthouse: a square stair round the inside of it, the weight that turns the
    lamp hanging down the middle, the gallery, and the lamp over all."""
    b = c.b
    y0, gal = 38.0, 68.0
    ix0, ix1, iz0, iz1 = TX0 + 2.0, TX1 - 2.0, TZ0 + 2.0, TZ1 - 2.0
    _b(b, TX0 - 1.0, TX1 + 1.0, 24.0, y0 - 0.6, TZ0 - 1.0, TZ1 + 1.0, STONE_D)
    _b(b, ix0, ix1, y0 - 0.6, y0, iz0, iz1, "#8a5a44", studs=True)
    # the walls, in bands of red and white; the street door in the west one and the gallery's in the east
    bands = (38.0, 44.0, 50.0, 56.0, 62.0, 68.0, 77.0)
    for k, (ya, yb) in enumerate(zip(bands, bands[1:])):
        col = (WHITE, "#e2503c")[k % 2]
        for xa, xb in ((TX0, ix0), (ix1, TX1)):
            door = (109.0, 115.0, 47.0) if xa == TX0 else (115.7, 120.8, 77.0)
            low = 38.0 if xa == TX0 else 68.0
            for piece in _cut((xa, xb, ya, yb, TZ0, TZ1), [(xa, xb, low, door[2], door[0], door[1])]):
                _b(b, *piece, col)
        _b(b, ix0, ix1, ya, yb, TZ0, iz0, col)
        _b(b, ix0, ix1, ya, yb, iz1, TZ1, col)
        if k < 5:                                              # a proud course where the bands meet
            for face, at in (("x-", TX0), ("x+", TX1), ("z-", TZ0), ("z+", TZ1)):
                if not (k == 0 and face == "x-"):
                    _face(b, face, at, 101.0 if face[0] == "z" else 112.0, yb, 22.6, 0.5, 0.25, STONE)
    for face, at, u in (("x-", TX0, 112.0),):
        for du in (-3.4, 3.4):
            _face(b, face, at, u + du, y0 + 4.7, 0.8, 9.4, 0.5, STONE, collide=True)
        _face(b, face, at, u, y0 + 9.4, 7.6, 0.8, 0.6, STONE)
    _sign(b, "x-", TX0, 112.0, 49.4, 9.4, 1.5, "PLEASE WIPE YOUR FEET", "#1e4a5a", "#ffe9b0", frame=BRASS)
    for face, at, spots in (("x-", TX0, ((105.0, 59.0), (112.0, 65.0))), ("x+", TX1, ((112.0, 47.0), (106.0, 59.0))),
                            ("z-", TZ0, ((101.0, 53.0), (97.0, 65.0))), ("z+", TZ1, ((101.0, 47.0), (105.0, 59.0)))):
        for u, v in spots:
            _window(b, face, at, u, v, 2.4, 3.0, frame=BRASS)
            inner = {"x-": ("x+", ix0), "x+": ("x-", ix1), "z-": ("z+", iz0), "z+": ("z-", iz1)}[face]
            _face(b, inner[0], inner[1], u, v, 2.0, 2.6, 0.08, "#ffd8b0", material="neon")
            for dv in (-1.55, 1.55):
                _face(b, inner[0], inner[1], u, v + dv, 3.0, 0.4, 0.16, PLANK_D)
            for du in (-1.25, 0.0, 1.25):
                _face(b, inner[0], inner[1], u + du, v, 0.4 if du else 0.16, 2.7, 0.14, PLANK_D)
    # a rope to hold on to, up the walls, and who has kept the light
    for face, at, ua, ub, ya, yb in (("z-", iz1, 97.5, 104.5, 38.0, 44.0), ("x-", ix1, 115.5, 108.5, 44.0, 50.0), ("z+", iz0, 104.5, 97.5, 50.0, 56.0),
                                     ("x+", ix0, 108.5, 115.5, 56.0, 62.0), ("z-", iz1, 97.5, 104.5, 62.0, 68.0)):
        for k in range(6):
            u, v = ua + (ub - ua) * (k + 0.5) / 6.0, ya + (yb - ya) * (k + 0.5) / 6.0 + 3.2
            _face(b, face, at, u, v, 1.22, 0.24, 0.17, "#e8c888")
            if k % 2 == 0:
                _face(b, face, at, u, v - 0.1, 0.3, 0.7, 0.19, BRASS)
    for face, at, u, v, dec in (("z+", iz0, 107.0, 54.4, "sw_keeper1"), ("z-", iz1, 94.6, 66.4, "sw_keeper2"), ("x-", ix1, 118.0, 72.6, "sw_keeper3")):
        _picture(b, face, at, u, v, 2.6, 3.2, dec, frame=BRASS)
    # the stair: a flight along each wall and a landing in each corner
    def go(axis: str, near: float, far: float, lo: float, hi: float, a: float, z: float) -> None:
        flight(b, axis, near, far, lo, hi, a, z, STEP, fill=min(a, z) - 1.2 if a > 40.0 else y0, rise=1.0)

    def land(xa: float, xb: float, za: float, zb: float, y: float) -> None:
        _b(b, xa, xb, y - 1.2, y, za, zb, "#b8a494", studs=True)
    wx0, wx1, wz0, wz1 = ix0 + 5.5, ix1 - 5.5, iz0 + 5.5, iz1 - 5.5
    go("x", wx0, wx1, wz1, iz1, 38.0, 44.0)
    land(wx1, ix1, wz1, iz1, 44.0)
    go("z", wz1, wz0, wx1, ix1, 44.0, 50.0)
    land(wx1, ix1, iz0, wz0, 50.0)
    go("x", wx1, wx0, iz0, wz0, 50.0, 56.0)
    land(ix0, wx0, iz0, wz0, 56.0)
    go("z", wz0, wz1, ix0, wx0, 56.0, 62.0)
    land(ix0, wx0, wz1, iz1, 62.0)
    go("x", wx0, wx1, wz1, iz1, 62.0, gal)
    land(wx1, ix1, wz1, iz1, gal)
    # lamps up the walls, and what the keeper has about the place
    for x, z, y, face in ((101.0, iz1, 50.0, "z-"), (ix1, 112.0, 56.0, "x-"), (101.0, iz0, 62.0, "z+"), (ix0, 112.0, 69.0, "x+"),
                          (ix1, 106.0, 44.0, "x-"), (101.0, iz1, 74.0, "z-")):
        u = x if face[0] == "z" else z
        at = z if face[0] == "z" else x
        _face(b, face, at, u, y, 1.2, 0.3, 0.7, BRASS, material="metal")
        _face(b, face, at, u, y + 0.75, 0.7, 1.2, 0.5, WARM, lift=0.06, material="neon")
    _b(b, 104.6, 108.8, y0, y0 + 3.0, iz0 + 0.2, iz0 + 2.0, PLANK_D)              # a dresser of bottled evenings
    for k in range(5):
        _d(b, 104.9 + k * 0.8, 105.5 + k * 0.8, y0 + 3.0, y0 + 4.0, iz0 + 0.8, iz0 + 1.4,
           ("#ffb84a", "#ff8a7a", "#c88af0", "#8ab8ff", "#ffe08a")[k], material="neon")
    _face(b, "z+", iz0, 106.7, y0 + 5.4, 4.4, 1.0, 0.12, "#2a5a5e", decal="t~BOTTLED EVENINGS~#2a5a5e~#ffe9b0~4.40")
    _b(b, 94.0, 97.0, y0, y0 + 2.2, iz0 + 0.3, iz0 + 3.0, "#3a3e4a")                 # the stove
    _d(b, 94.6, 96.4, y0 + 0.5, y0 + 1.5, iz0 + 3.0, iz0 + 3.1, "#ff8a3a", material="neon")
    _b(b, 95.2, 95.8, y0 + 2.2, 49.9, iz0 + 0.8, iz0 + 1.4, "#3a3e4a")
    b.rig("skywhales_kettle", 95.0, y0 + 2.2, iz0 + 2.1, seed=1.0)
    _barrel(b, 98.6, y0, iz0 + 1.6)
    b.rig("skywhales_weight", 101.0, 76.0, 112.0, low=46.0, seed=1.0)
    _b(b, ix0, ix1, 77.0, 78.4, iz0, iz1, STONE_D)
    # the watch room, from outside: a white course, portholes, lamps either side of the door
    for face, at, mid in (("x-", TX0, 112.0), ("x+", TX1, 112.0), ("z-", TZ0, 101.0), ("z+", TZ1, 101.0)):
        for v, w, h, col in ((69.0, 22.3, 2.0, WHITE), (76.0, 22.3, 1.4, WHITE)):
            if face == "x+" and v < 70.0:
                _face(b, face, at, 108.3, v, 14.6, h, 0.15, col, collide=True)
            else:
                _face(b, face, at, mid, v, w, h, 0.15, col, collide=True)
        for du in (-6.0, 0.0) if face == "x+" else (-7.0, 0.0, 7.0):
            _face(b, face, at, mid + du, 72.8, 2.8, 2.8, 0.18, BRASS, collide=True)
            _face(b, face, at, mid + du, 72.8, 2.0, 2.0, 0.1, WARM, lift=0.18, material="neon")
    for z in (115.0, 121.5):
        _face(b, "x+", TX1, z, 73.0, 0.7, 1.4, 0.7, BRASS, collide=True)
        _face(b, "x+", TX1, z, 74.2, 0.6, 1.0, 0.6, WARM, material="neon", lift=0.05, collide=True)
    _sign(b, "x+", TX1, 107.0, 74.9, 8.0, 0.9, "LAMP: DO NOT FEED", "#1e4a5a", "#ffe9b0", frame=BRASS)
    # the gallery
    g0, g1, h0, h1 = 83.0, 119.0, 94.0, 130.0
    for piece in _cut((g0, g1, gal - 1.2, gal, h0, h1), [(TX0, TX1, 0.0, 99.0, TZ0, TZ1)]):
        _b(b, *piece, "#d8a06a", studs=True)
    for piece in _cut((g0 + 2.4, g1 - 2.4, gal - 3.0, gal - 1.2, h0 + 2.4, h1 - 2.4), [(TX0, TX1, 0.0, 99.0, TZ0, TZ1)]):
        _b(b, *piece, STONE)
    for xa, xb, za, zb in ((g0, g0 + 0.5, h0, h1), (g1 - 0.5, g1, h0, h1), (g0 + 0.5, 96.0, h0, h0 + 0.5),
                           (104.0, g1 - 0.5, h0, h0 + 0.5), (g0 + 0.5, g1 - 0.5, h1 - 0.5, h1)):
        _b(b, xa, xb, gal, gal + 2.0, za, zb, WHITE)
        _b(b, xa - 0.1, xb + 0.1, gal + 2.0, gal + 2.4, za - 0.1, zb + 0.1, RED)
    for x in (95.4, 104.6):                                    # the gantry the line leaves from
        _b(b, x - 0.4, x + 0.4, gal, gal + 9.0, 94.6, 95.4, PLANK_D)
    _b(b, 94.4, 105.6, gal + 9.0, gal + 9.8, 94.5, 95.5, PLANK_D)
    _sign(b, "z+", 95.5, 100.0, gal + 10.9, 9.0, 1.4, "NIGHT NIGHT LINE", "#4a3a7a", "#ffe9b0", frame=BRASS)
    _b(b, 99.6, 100.4, gal + 9.8, gal + 10.2, 94.8, 95.4, PLANK_D)
    c.power(86.6, gal, 126.0)
    _folk(b, 115.6, gal, 126.0, 2.4, "keeper", n=1, seed=24.0)
    b.rig("skywhales_telescope", 87.0, gal, 98.0, yaw=-2.4, seed=1.0)
    # the lamp room, its glass, its red cap; the light itself goes round in the script
    _b(b, 92.0, 110.0, 78.4, 80.0, 103.0, 121.0, "#e2503c")
    for x in (94.4, 107.6):
        for z in (105.4, 118.6):
            _b(b, x - 0.4, x + 0.4, 80.0, 89.0, z - 0.4, z + 0.4, IRON, material="metal")
    _b(b, 94.8, 107.2, 80.0, 89.0, 105.8, 118.2, "#fff2c0", material="glass", alpha=0.22)
    for ya, yb, m in ((89.0, 90.4, 0.0), (90.4, 92.4, 2.0), (92.4, 94.2, 4.4), (94.2, 95.6, 6.6)):
        _b(b, 92.6 + m, 109.4 - m, ya, yb, 103.6 + m, 120.4 - m, "#e2503c" if m != 2.0 else "#c84030")
    b.cyl([101.0, 97.4, 112.0], [0.5, 3.8, 0.5], BRASS, material="metal")
    b.rig("skywhales_beam", 101.0, 84.4, 112.0, len=230.0, seed=1.0)
    b.rig("skywhales_gulls", 101.0, 92.0, 112.0, r=26.0, n=7, seed=2.0)
    for x, y, z in ((90.6, 38.0, 112.0), (94.6, 38.0, 118.2), (107.2, 44.0, 118.2), (107.2, 50.0, 105.8), (94.7, 56.0, 105.8),
                    (94.7, 62.0, 118.2), (107.2, gal, 118.2), (115.4, gal, 118.2), (115.4, gal, 97.6)):
        c.node(x, y, z)
    line = c.zipline((100.0, gal, 95.8), (69.0, 46.0, 53.0), sag=1.6, speed=34.0, lead=2.6)
    c.node(100.0, gal, 95.8, zip=line)


# ======================================================== 4. Mumble, asleep
MUMBLE_HULL = Hull(((26.0, 6.0, 37.0, 30.0), (38.0, 13.0, 41.0, 22.0), (54.0, 21.0, 43.5, 14.0), (74.0, 24.0, 44.5, 9.0),
                    (98.0, 25.0, 44.5, 8.0), (120.0, 24.0, 44.5, 10.0), (136.0, 21.0, 43.0, 14.0), (148.0, 14.0, 39.0, 19.0),
                    (155.0, 8.0, 35.0, 23.0)), 48.0,
                   (44.5, 43.0, 41.5, 40.0, 38.0, 35.5, 32.5, 29.5, 26.0, 22.5, 19.0, 15.5, 12.0, 8.0))


def _mumble(c: Course, rng: random.Random) -> int:
    """The third whale, fast asleep and swimming anyway: a quilt over him from the
    dorsal to the tail, a nightcap, a bear, and the sheep he is counting."""
    b = c.b
    hull = MUMBLE_HULL
    hull.build(b, _skin(MUMBLE, MUMBLE_D, MUMBLE_L, lambda u: 20.0 + 5.0 * max(0.0, (u - 0.6) / 0.4) - 2.0 * (1.0 - u), 39.0,
                        belly=("#ffe8dc", "#f8cfc4"), seed=9), solid=21.0, studs=26.0)
    _barnacles(b, hull, 60.0, 146.0, 10.0, 19.0, 14, rng)
    _spots(b, hull, 40.0, 150.0, 12.0, 21.0, 30, rng, MUMBLE_L)
    _mouth(b, hull, (116.0, 24.0), (155.0, 28.0), "#54428a", sag=4.0)
    for s in (-1.0, 1.0):
        b.rig("skywhales_eye", 112.0, 29.0, 48.0 + s * 25.0, yaw=0.0 if s > 0 else math.pi, s=4.6, skin=MUMBLE, lid=MUMBLE_D,
              asleep=1, seed=5.0 + s)
        b.rig("skywhales_fin", 100.0, 16.0, 48.0 + s * 23.0, side=s, len=32.0, skin=MUMBLE, under="#ffe8dc", seed=4.0 + s,
              slow=1)
    b.rig("skywhales_tail", 28.0, 33.5, 48.0, span=42.0, skin=MUMBLE, dark=MUMBLE_D, under="#ffe8dc", seed=3.0)
    b.rig("skywhales_zzz", 152.0, 44.0, 48.0, seed=1.0)
    _quilt(c, rng)
    _nightcap(b)
    return _snore(c, rng)


def _quilt(c: Course, rng: random.Random) -> None:
    """The quilt: patches in rows, level along his spine and stepping down his sides,
    a dark blanket under them showing at the seams.  The line runs along it, across the
    way of the sheep."""
    b = c.b
    y = 46.0
    rows = ((28.0, 33.0, 42.6), (33.0, 38.0, 45.0), (38.0, 43.0, y), (43.0, 48.0, y), (48.0, 53.0, y), (53.0, 58.0, y),
            (58.0, 63.0, 45.0), (63.0, 68.0, 42.6))
    patterns = ("sw_dots", "sw_stripes", "sw_stars", "sw_checks")
    last: Dict[int, int] = {}
    for j, (z0, z1, top) in enumerate(rows):
        _b(b, 58.0, 128.0, 37.2, top - 0.7, z0 + 0.06, z1 - 0.06, "#4c3e86")
        before = -1
        for i in range(14):
            x0 = 58.0 + i * 5.0
            k = rng.choice([q for q in range(len(QUILT)) if q not in (before, last.get(i, -1))])
            before, last[i] = k, k
            _b(b, x0 + 0.12, x0 + 4.88, top - 0.7, top, z0 + 0.12, z1 - 0.12, QUILT[k], studs=(i + j) % 3 == 0)
            if (i * 3 + j * 5) % 4 == 1:
                b.box([x0 + 2.5, top + 0.04, (z0 + z1) / 2.0], [4.6, 4.6, 0.06], QUILT[k], r=[-math.pi / 2.0, 0.0, 0.0],
                      collide=False, decal=patterns[(i + j) % 4])
    for z, s in ((28.0, -1.0), (68.0, 1.0)):                   # it hangs down over his sides, with a fringe
        for i in range(14):
            x0 = 58.0 + i * 5.0
            za, zb = sorted((z, z + s * 1.12))
            _b(b, x0 + 0.12, x0 + 4.88, 37.4 - (i % 3) * 0.6, 41.9, za, zb, QUILT[(i * 5 + (3 if s > 0 else 1)) % 8])
            for q in range(4):
                _d(b, x0 + 0.6 + q * 1.2, x0 + 1.0 + q * 1.2, 36.2 - (i % 3) * 0.6, 37.4 - (i % 3) * 0.6, za + 0.3, zb - 0.3, "#f6f0e0")
    for x, z in ((63.0, 43.0), (73.0, 58.0), (88.0, 38.0), (103.0, 58.0), (118.0, 38.0)):          # its buttons
        b.cyl([x, y + 0.2, z], [2.2, 0.4, 2.2], "#fff6e8")
        for dx, dz in ((-0.4, -0.4), (0.4, 0.4), (0.4, -0.4), (-0.4, 0.4)):
            b.cyl([x + dx, y + 0.42, z + dz], [0.36, 0.1, 0.36], "#8a6a5a", collide=False)
    # a fold in it, before the sheep and after them
    for x0, col in ((72.0, QUILT[2]), (117.6, QUILT[7])):
        _b(b, x0, x0 + 3.0, y, y + 0.9, 38.4, 57.6, col, studs=True)
        _b(b, x0 + 0.7, x0 + 2.3, y + 0.9, y + 1.6, 38.8, 57.2, col, studs=True)
    # his slippers, side by side where he will find them
    for z, s in ((40.0, 0.0), (49.0, 0.6)):
        top = MUMBLE_HULL.back(44.0, z - 48.0)
        _b(b, 38.6 + s, 49.0 + s, top, top + 0.8, z, z + 5.0, "#6a4a3a")
        _b(b, 39.0 + s, 44.4 + s, top + 0.8, top + 2.6, z + 0.3, z + 4.7, "#c8485a", studs=True)
        _b(b, 39.8 + s, 43.4 + s, top + 2.6, top + 3.4, z + 0.9, z + 4.1, "#dc5a6c")
        _b(b, 44.4 + s, 48.8 + s, top + 0.8, top + 1.2, z + 0.5, z + 4.5, "#fff0dc")
        _b(b, 40.8 + s, 42.6 + s, top + 3.4, top + 5.0, z + 1.6, z + 3.4, "#fff8ee")
    # the bear, tucked in beside the way, and the alarm clock
    _bear(b, 63.0, y, 61.6)
    _b(b, 60.0, 64.0, 42.6, 44.4, 29.4, 32.2, PLANK)
    b.rig("skywhales_alarm", 62.0, 44.4, 30.8, seed=1.0)
    _sign_post(b, 60.4, y, 40.0, "SHHH...", "#4a3a7a", "#ffe9b0")
    c.node(69.0, y, 53.0)
    lanes = [[b.at(x, 0.0, 0.0)[0], way, ph] for x, way, ph in ((84.0, 1, 0.0), (96.0, -1, 9.0), (108.0, 1, 5.0))]
    flock = c.machine("skywhales_sheep", lanes=lanes, z0=b.at(0.0, 0.0, 14.0)[2], z1=b.at(0.0, 0.0, 82.0)[2], y=y, v=9.0,
                      gap=17.0, hop=5.0, stride=8.5, bounce=48.0, look="skywhales_sheep", twist={"hop": 7.5})
    for x in (84.0, 96.0, 108.0):                              # the little gates they come and go by
        for z in (26.6, 69.4):
            for dx in (-2.6, 2.6):
                _b(b, x + dx - 0.25, x + dx + 0.25, 38.0, 46.4, z - 0.25, z + 0.25, WHITE)
            for v in (43.0, 44.8):
                _b(b, x - 2.6, x + 2.6, v, v + 0.4, z - 0.12, z + 0.12, WHITE)
    c.node(78.5, y, 49.0, m=flock)
    c.node(90.0, y, 48.0, m=flock)
    c.node(102.0, y, 48.0, m=flock)
    c.node(113.6, y, 48.0)


def _sign_post(b: ArenaArea, x: float, y: float, z: float, text: str, paper: str, ink: str, face: str = "x-") -> None:
    _b(b, x - 0.2, x + 0.2, y, y + 7.4, z - 0.2, z + 0.2, PLANK_D)
    if face[0] == "x":
        _b(b, x - 0.3, x + 0.3, y + 5.5, y + 7.5, z - 2.4, z + 2.4, paper)
        at = x + (0.3 if face == "x+" else -0.3)
        _face(b, face, at, z, y + 6.5, 4.4, 1.7, 0.08, paper, decal="t~%s~%s~%s~2.60" % (text, paper, ink))
    else:
        _b(b, x - 2.4, x + 2.4, y + 5.5, y + 7.5, z - 0.3, z + 0.3, paper)
        at = z + (0.3 if face == "z+" else -0.3)
        _face(b, face, at, x, y + 6.5, 4.4, 1.7, 0.08, paper, decal="t~%s~%s~%s~2.60" % (text, paper, ink))


def _bear(b: ArenaArea, x: float, y: float, z: float) -> None:
    """His bear: only the top half is out of the covers."""
    fur, dark, pale = "#c88a4c", "#a86e38", "#f0d0a0"
    _b(b, x - 2.6, x + 2.6, 44.0, y + 3.4, z - 1.8, z + 1.8, fur)
    _b(b, x - 2.2, x + 2.2, y + 3.4, y + 7.2, z - 1.8, z + 1.8, fur)
    _b(b, x - 1.1, x + 1.1, y + 3.9, y + 5.4, z - 2.5, z - 1.8, pale)
    _b(b, x - 0.45, x + 0.45, y + 4.9, y + 5.5, z - 2.7, z - 2.5, "#3a2a20")
    for s in (-1.0, 1.0):
        _b(b, x + s * 1.9 - 0.8, x + s * 1.9 + 0.8, y + 6.6, y + 8.2, z - 0.5, z + 0.7, dark)
        _d(b, x + s * 0.95 - 0.25, x + s * 0.95 + 0.25, y + 5.7, y + 6.2, z - 1.92, z - 1.8, "#2a2020")
        xa, xb = sorted((x + s * 2.6, x + s * 3.8))
        _b(b, xa, xb, y + 0.6, y + 3.2, z - 1.6, z + 0.6, dark)
    _d(b, x - 2.7, x + 2.7, y + 3.1, y + 3.7, z - 1.95, z + 1.95, "#dc4634")


def _nightcap(b: ArenaArea) -> None:
    """The nightcap: a white band round his brow and the stripes piled up behind it,
    falling over to one side; its bobble swings in the script."""
    for x0, x1, z0, z1, y0, y1, col in ((145.0, 150.0, 34.5, 61.5, 37.5, 45.5, "#fdf8ee"), (150.0, 154.0, 36.0, 60.0, 36.0, 44.5, "#5a86d8"),
                                        (154.0, 157.6, 38.5, 57.5, 37.0, 45.0, "#fdf8ee"), (157.6, 161.0, 40.0, 55.5, 38.0, 45.6, "#5a86d8"),
                                        (161.0, 164.0, 41.0, 53.0, 39.0, 45.6, "#fdf8ee"), (164.0, 167.0, 41.0, 50.0, 38.6, 44.6, "#5a86d8")):
        _b(b, x0, x1, y0, y1, z0, z1, col)
    b.rig("skywhales_bobble", 166.6, 41.4, 45.6, seed=1.0)
    # the pillow under his chin
    for x0, x1, y0, y1, m in ((138.0, 170.0, 12.0, 17.0, 3.0), (134.0, 174.0, 17.0, 22.0, 0.0), (138.0, 170.0, 22.0, 25.0, 3.0)):
        b.add("rbox", [(x0 + x1) / 2.0, (y0 + y1) / 2.0, 48.0], [x1 - x0, y1 - y0, 52.0 - 2.0 * m], "#fff8f0", collide=False)
    for k in range(5):
        z = 28.0 + k * 10.0
        _d(b, 133.8, 174.2, 18.4, 20.6, z - 1.2, z + 1.2, "#a8c8f4")


def _snore(c: Course, rng: random.Random) -> int:
    """His blowhole: he snores through it, and whoever is standing there goes up."""
    b = c.b
    y = 46.0
    _b(b, 128.0, 144.6, 40.0, y, 40.0, 56.0, MUMBLE_D, studs=True)
    _b(b, 129.0, 144.0, 40.0, 44.6, 36.6, 40.0, MUMBLE)
    _b(b, 129.0, 144.0, 40.0, 44.6, 56.0, 59.4, MUMBLE)
    for z0, z1 in ((43.4, 44.2), (49.8, 50.6)):                # the lips of it
        _d(b, 134.0, 140.0, y, y + 0.4, z0, z1, MUMBLE_L)
    _sign_post(b, 130.0, y, 54.0, "STAND CLEAR", "#fff6e8", "#b03020")
    _sign_post(b, 130.0, y, 42.0, "(OR DON'T)", "#fff6e8", "#4a3a7a")
    spout = c.spout(137.0, y, 47.0, rise=22.0, r=2.8, every=4.6, blows=1.7, look="skywhales_spout", s=1.2)
    return spout


# ======================================================== 5. Old Bones
def _bones(c: Course, rng: random.Random, spout: int) -> None:
    """Old Bones, who died long ago and still swims with the pod.  In at his cheek,
    through the skull, down the nave of his ribs under the light where his heart was
    (some of the pieces are loose), and up his tail."""
    b = c.b
    _skull(c, rng)
    _ribs(c, rng)
    _tailbones(c, rng)
    b.rig("skywhales_ghost", 78.0, 75.0, 8.0, x0=0.0, x1=156.0, seed=1.0)


def _moss(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, rng: random.Random, flowers: int = 2) -> None:
    """A cushion of moss on a flat bone, with a flower or two."""
    _d(b, x - w / 2.0, x + w / 2.0, y, y + 0.22, z - d / 2.0, z + d / 2.0, MOSS)
    _d(b, x - w * 0.3, x + w * 0.24, y + 0.22, y + 0.4, z - d * 0.3, z + d * 0.26, MOSS_D)
    for k in range(flowers):
        fx, fz = x + rng.uniform(-0.3, 0.3) * w, z + rng.uniform(-0.3, 0.3) * d
        _d(b, fx - 0.05, fx + 0.05, y + 0.3, y + 1.0, fz - 0.05, fz + 0.05, LEAF_D)
        _d(b, fx - 0.22, fx + 0.22, y + 1.0, y + 1.22, fz - 0.22, fz + 0.22, (WHITE, "#b8a0ff", "#ff9ab8")[k % 3])


def _skull(c: Course, rng: random.Random) -> None:
    """The skull: you come in under the long upper jaw from the cheekbone and go out
    where his neck was.  He watches, as far as that goes."""
    b = c.b
    y, cz = 64.0, 8.0
    # the cheekbone, out over the sleeper's back, and the palate
    _b(b, 128.0, 146.0, y - 2.4, y, 21.0, 41.0, BONE, studs=True)
    _b(b, 130.0, 144.0, y - 4.2, y - 2.4, 27.0, 38.0, BONE_D)
    _b(b, 116.0, 146.0, y - 3.0, y, -5.0, 21.0, BONE, studs=True)
    _b(b, 118.0, 142.0, y - 5.0, y - 3.0, -1.0, 17.0, BONE_D)
    _b(b, 112.0, 116.0, y - 3.0, y, 1.0, 15.0, BONE, studs=True)
    # the lower jaws, long as a boat each and bowed, meeting out in front
    for s in (-1.0, 1.0):
        for k, (x0, x1, a, e, lo, hi) in enumerate(((113.0, 122.0, 13.4, 17.0, 57.0, 62.4), (122.0, 134.0, 14.6, 17.8, 56.8, 61.4), (134.0, 146.0, 14.2, 17.2, 57.0, 61.0),
                                                    (146.0, 155.0, 12.0, 15.2, 57.8, 61.6), (155.0, 162.0, 8.6, 12.8, 58.8, 62.4), (162.0, 167.0, 3.0, 9.6, 59.8, 63.2))):
            z0, z1 = sorted((cz + s * a, cz + s * e))
            _b(b, x0, x1, lo, hi, z0, z1, (BONE_D, BONE)[k % 2])
    _b(b, 165.0, 168.6, 60.2, 63.6, cz - 3.0, cz + 3.0, BONE)
    # the sides of his head, with an eye in each, the near one open under the cheek
    for z0, z1, near in ((-8.0, -5.0, False), (21.0, 24.0, True)):
        for x0, x1, lo, hi in ((114.0, 119.0, y, 80.0), (119.0, 127.0, y, 67.6), (119.0, 127.0, 75.0, 80.0), (127.0, 130.0 if near else 134.0, y, 80.0)):
            _b(b, x0, x1, lo, hi, z0, z1, BONE)
        if near:
            _b(b, 130.0, 134.0, 74.6, 80.0, z0, z1, BONE)
        za, zb = (z0 - 1.1, z0) if not near else (z1, z1 + 1.1)
        for x0, x1, lo, hi in ((117.6, 128.4, 75.0, 76.8), (117.6, 128.4, 65.9, 67.6), (117.6, 119.0, 67.6, 75.0), (127.0, 128.4, 67.6, 75.0)):
            _b(b, x0, x1, lo, hi, za, zb, BONE_D)
    for z0, z1 in ((-8.0, 1.0), (15.0, 24.0)):
        _b(b, 112.0, 114.0, y - 3.0, 80.0, z0, z1, BONE_D)
    _b(b, 112.0, 114.0, 74.6, 80.0, 1.0, 15.0, BONE_D)
    # the dome of it
    for x0, x1, lo, hi, w, col in ((111.0, 135.0, 80.0, 82.4, 17.4, BONE), (113.6, 131.6, 82.4, 84.8, 13.4, BONE_D), (117.0, 128.0, 84.8, 86.6, 8.6, BONE)):
        _b(b, x0, x1, lo, hi, cz - w, cz + w, col, studs=True)
    _b(b, 128.0, 131.0, 84.8, 85.8, cz - 3.0, cz + 3.0, BONE_S)
    # the upper jaw, two long bones and the groove between them
    for k, (w, lo, hi) in enumerate(((12.6, 74.6, 79.8), (11.6, 73.6, 78.4), (10.2, 72.4, 76.8), (8.4, 71.0, 75.0), (6.6, 69.6, 73.2), (4.8, 68.4, 71.6))):
        x0, x1 = 134.0 + k * 6.0, 140.0 + k * 6.0 - (1.0 if k == 5 else 0.0)
        for s in (-1.0, 1.0):
            z0, z1 = sorted((cz + s * 1.7, cz + s * w))
            _b(b, x0, x1, lo, hi, z0, z1, (BONE, BONE_D)[k % 2])
        _b(b, x0, x1, lo + 0.5, hi - 1.3, cz - 1.7, cz + 1.7, BONE_S)
    # what has moved in: moss, lanterns, a nest
    for x, z, w, d in ((131.0, 38.0, 4.0, 3.4), (143.6, 24.0, 3.2, 4.6), (118.4, -2.4, 4.0, 4.0), (143.0, -2.4, 4.6, 3.6), (118.6, 18.6, 4.0, 3.8)):
        _moss(b, x, y, z, w, d, rng)
    for x, z in ((122.6, -1.0), (122.6, 17.0)):
        b.rig("skywhales_lantern", x, 80.0, z, drop=5.4, col="#9af0ff", seed=x + z)
    for z in (-6.5, 22.5):
        b.rig("skywhales_soul", 123.0, 71.2, z, seed=z)
    _b(b, 140.6, 143.6, y, y + 0.9, -4.4, -1.6, "#9a7a4a")
    for k in range(3):
        _d(b, 141.1 + k * 0.8, 141.7 + k * 0.8, y + 0.9, y + 1.6, -3.4 + 0.4 * (k % 2), -2.8 + 0.4 * (k % 2), "#e8f4ff")
    _barnacle(b, 145.0, y, 39.6, 1.8, collide=True)
    _barnacle(b, 129.4, y, 31.4, 1.5, collide=True)
    _barnacle(b, 126.0, 86.6, 3.0, 2.2, collide=True)
    c.node(137.0, y, 33.6)
    c.node(136.0, y, 10.0)
    c.checkpoint(129.0, y, 8.0, "Old Bones", yaw=-EAST, r=5.0)
    c.node(113.6, y, 8.0, JUMP)


def _vertebra(b: ArenaArea, x: float, y: float, z: float, s: float, below: float = 3.0) -> None:
    """One bone of his back, flat enough on top to land on: its block, and a wing out
    to either side."""
    _b(b, x - s / 2.0, x + s / 2.0, y - below, y, z - s / 2.0, z + s / 2.0, BONE, studs=True)
    _b(b, x - s * 0.3, x + s * 0.3, y - below - 1.6, y - below, z - s * 0.32, z + s * 0.32, BONE_D)
    for side in (-1.0, 1.0):
        for k, (a, e, w) in enumerate(((0.5, 0.95, 0.62), (0.95, 1.3, 0.4))):
            z0, z1 = sorted((z + side * a * s, z + side * e * s))
            _b(b, x - s * w / 2.0, x + s * w / 2.0, y - 1.5 - k * 0.4, y - 0.5 - k * 0.5, z0, z1, (BONE_D, BONE_S)[k])


RIBS = (98.0, 90.0, 82.0, 74.0, 66.0, 58.0, 50.0)


def _ribs(c: Course, rng: random.Random) -> None:
    b = c.b
    cz, y = 8.0, 66.0
    _vertebra(b, 106.0, 65.2, cz, 6.4)
    c.node(106.0, 65.2, cz, JUMP)
    # the floor: his breastbone, in three pieces, and the loose ones between
    for x0, x1, z0, z1 in ((87.0, 100.0, 1.0, 15.0), (61.0, 74.0, 0.0, 16.0)):
        _b(b, x0, x1, y - 2.0, y, z0, z1, BONE, studs=True)
        _b(b, x0 + 1.0, x1 - 1.0, y - 3.6, y - 2.0, z0 + 2.0, z1 - 2.0, BONE_D)
        for x in (x0 + 0.5, x1 - 0.5):
            _b(b, x - 0.5, x + 0.5, y - 1.6, y - 0.4, z0 - 1.6, z0, BONE_S)
            _b(b, x - 0.5, x + 0.5, y - 1.6, y - 0.4, z1, z1 + 1.6, BONE_S)
    c.node(96.6, y, cz)
    c.node(89.0, y, cz, JUMP, crumble=["skywhales_rib0"])
    c.crumble("skywhales_rib0", 77.4, 83.6, 4.0, 12.0, y, BONE_D)
    c.node(80.5, y, cz, JUMP)
    c.node(69.4, y, cz)
    c.node(63.0, y, cz, JUMP, crumble=["skywhales_rib1"])
    c.crumble("skywhales_rib1", 50.6, 57.0, 4.0, 12.0, y, BONE_D)
    c.node(53.8, y, cz, JUMP)
    # the ribs over it, and the spine they hang from
    for k, x in enumerate(RIBS):
        w = 1.1
        fat = 1.0 - 0.04 * abs(k - 2)
        for s in (-1.0, 1.0):
            for a, e, lo, hi, col in ((1.8, 7.2, 86.0, 88.8, BONE), (6.8, 11.2, 83.2, 87.2, BONE_D), (10.6, 13.6, 76.6, 84.0, BONE),
                                      (12.6, 15.4, 69.4, 77.4, BONE_D), (11.4, 14.2, 64.6, 70.0, BONE), (8.4, 12.2, 62.2, 65.4, BONE_D)):
                za, zb = sorted((cz + s * a * fat, cz + s * e * fat))
                _b(b, x - w, x + w, lo, hi, za, zb, col)
        _b(b, x - 2.7, x + 2.7, 85.6, 89.6, cz - 2.2, cz + 2.2, BONE, studs=True)
        _b(b, x - 1.0, x + 1.4, 89.6, 93.0 + 1.6 * math.sin(k * 0.7), cz - 0.6, cz + 0.6, BONE_D)
        if k + 1 < len(RIBS):
            _b(b, x - 5.3, x - 2.7, 86.4, 88.8, cz - 1.5, cz + 1.5, BONE_S)
        if k % 2 == 0:                                         # what grows on them
            _moss(b, x, 89.6, cz + 1.4, 3.0, 1.4, rng, 1)
        for s in (-1.0, 1.0):
            if (k + (s > 0)) % 2:
                n = 3 + (k % 3)
                for j in range(n):
                    zz = cz + s * 9.0 * fat
                    _d(b, x - 0.22, x + 0.22, 83.2 - (j + 1) * 1.5, 83.2 - j * 1.5, zz - 0.22 + 0.08 * (j % 2), zz + 0.22 + 0.08 * (j % 2),
                       (MOSS, MOSS_D)[j % 2])
    for x, z, w, d in ((98.0, 3.0, 3.0, 3.0), (72.4, 14.4, 2.8, 2.6), (62.6, 2.0, 2.6, 3.4), (88.6, 13.4, 2.4, 2.8)):
        _moss(b, x, y, z, w, d, rng)
    b.rig("skywhales_heart", 67.5, 78.6, cz, soul=1, s=3.4, seed=1.0)
    b.rig("skywhales_flutter", 72.0, 76.0, cz, r=11.0, n=9, seed=2.0)
    c.power(68.0, y, 13.0)
    _folk(b, 63.4, y, 13.6, 2.4, "sit", n=1, seed=30.0)


def _tailbones(c: Course, rng: random.Random) -> None:
    """The way up his tail, bone by bone, to the end of it and the wind that is
    always blowing there."""
    b = c.b
    cz = 8.0
    for x, y, s in ((43.6, 68.5, 6.6), (33.6, 71.5, 6.4), (23.8, 74.5, 6.2)):
        _vertebra(b, x, y, cz, s)
        c.node(x, y, cz, JUMP)
    y = 77.0
    _b(b, 4.0, 17.0, y - 2.2, y, 0.0, 16.0, BONE, studs=True)
    _b(b, 6.0, 15.0, y - 4.0, y - 2.2, 3.0, 13.0, BONE_D)
    # the bones of his flukes, fanned out behind and to either side
    for s in (-1.0, 1.0):
        for k, (length, turn, z) in enumerate(((17.0, 0.35, 11.0), (21.0, 0.75, 13.0), (22.0, 1.15, 13.6))):
            b.box([8.0 - math.cos(turn) * length * 0.42, y - 1.4 - 0.2 * k, cz + s * (z - 8.0 + math.sin(turn) * length * 0.5)],
                  [length, 1.3, 1.7], (BONE, BONE_D, BONE_S)[k], r=[0.0, s * turn, 0.0], collide=False)
    _moss(b, 15.0, y, 2.0, 3.0, 2.6, rng)
    _moss(b, 6.0, y, 14.0, 3.0, 2.8, rng)
    # a windsock on a rib somebody has stood on end, and a word of advice
    _b(b, 14.6, 15.4, y, y + 11.0, 13.8, 14.6, BONE_S)
    b.rig("skywhales_windsock", 15.0, y + 10.6, 14.2, seed=1.0)
    _sign_post(b, 9.6, y, 14.4, "HOLD ONTO", "#fff6e8", "#4a3a7a", face="x+")
    _sign_post(b, 9.6, y, 1.6, "YOUR HAT", "#fff6e8", "#b03020", face="x+")
    c.node(13.0, y, cz)


# ======================================================== 6. Thunder
STREAM = [(-4.0, 83.0, 7.5), (-20.0, 85.0, 4.0), (-38.0, 85.0, -8.0), (-50.0, 83.5, -28.0), (-54.0, 82.0, -50.0),
          (-49.0, 81.0, -72.0), (-34.0, 80.5, -86.0), (-12.0, 80.5, -90.0), (20.0, 82.0, -90.0), (56.0, 85.0, -90.0),
          (88.0, 87.0, -90.0)]
THUNDER_HULL = Hull(((-40.0, 15.0, 95.0, 70.0), (-22.0, 21.0, 99.0, 66.0), (4.0, 26.0, 101.5, 62.0), (40.0, 27.0, 102.0, 61.0),
                     (72.0, 25.0, 101.5, 63.0), (94.0, 21.0, 99.0, 67.0), (108.0, 17.0, 96.0, 71.0)), -90.0,
                    (102.0, 100.0, 98.0, 95.0, 91.0, 87.0, 83.0, 79.0, 75.0, 71.0, 67.0, 64.0, 61.0))
TUNNEL = ((-44.0, -20.0, 71.5, 90.0, -100.0, -70.0), (-20.0, 12.0, 72.0, 91.0, -99.0, -81.0), (12.0, 44.0, 73.5, 93.0, -99.0, -81.0),
          (44.0, 76.0, 76.0, 95.0, -99.0, -81.0), (76.0, 90.0, 78.5, 96.0, -100.0, -80.0), (90.0, 112.0, 80.8, 97.0, -101.0, -79.0))


def _thunder(c: Course, rng: random.Random) -> None:
    """The storm whale: weather in the shape of one of them.  The jet stream goes in at
    his tail and out at his mouth, and so do you."""
    b = c.b
    c.current((5.8, 77.0, 8.0), STREAM, (97.0, 82.0, -90.0), r=4.2, speed=32.0, look="skywhales_jet",
              c=["#dff4ff", "#a8e0ff", "#ffffff", STORM_R])
    hull = THUNDER_HULL

    def paint(u: float, y: float, x: float) -> str:
        k = math.sin(math.floor(x / 8.0) * 12.9898 + math.floor(y / 4.0) * 78.233) * 43758.5453
        k -= math.floor(k)
        if y > 97.0:
            return STORM_R if k < 0.4 else STORM_L
        if y < 70.0:
            return STORM_D
        return STORM_L if k < 0.24 else (STORM_D if k > 0.8 else STORM)
    hull.build(b, paint, holes=TUNNEL, solid=58.0)
    # billows along the top of him and round his jaw
    for x, z, w, d, y0, h in ((-20.0, -90.0, 22.0, 24.0, 99.0, 4.0), (22.0, -96.0, 30.0, 22.0, 101.0, 3.4), (30.0, -74.0, 18.0, 12.0, 95.4, 5.2),
                              (62.0, -84.0, 26.0, 26.0, 101.0, 3.0), (60.0, -112.0, 20.0, 10.0, 88.0, 6.0), (-4.0, -114.0, 20.0, 9.0, 84.0, 6.0),
                              (14.0, -66.0, 24.0, 8.0, 82.0, 7.0), (52.0, -66.0, 20.0, 8.0, 78.0, 7.0)):
        _b(b, x - w / 2.0, x + w / 2.0, y0, y0 + h, z - d / 2.0, z + d / 2.0, STORM_L)
    # rings of paler cloud down the inside: you see how fast you are going
    for k, (x, y0, y1) in enumerate(((-16.0, 72.0, 91.0), (0.0, 72.0, 91.0), (16.0, 73.5, 93.0), (32.0, 73.5, 93.0), (48.0, 76.0, 95.0),
                                     (64.0, 76.0, 95.0), (80.0, 78.5, 96.0))):
        z0, z1 = (-99.0, -81.0) if x < 76.0 else (-100.0, -80.0)
        col = (STORM_R, STORM_L)[k % 2]
        _b(b, x - 1.2, x + 1.2, y0, y0 + 1.6, z0, z1, col)
        _b(b, x - 1.2, x + 1.2, y1 - 1.6, y1, z0, z1, col)
        _b(b, x - 1.2, x + 1.2, y0 + 1.6, y1 - 1.6, z0, z0 + 1.6, col)
        _b(b, x - 1.2, x + 1.2, y0 + 1.6, y1 - 1.6, z1 - 1.6, z1, col)
    b.rig("skywhales_lightning", 30.0, 84.0, -90.0, x0=-34.0, x1=84.0, half=8.6, seed=1.0)
    b.rig("skywhales_rain", 30.0, 60.0, -90.0, x0=-30.0, x1=92.0, half=22.0, drop=62.0, seed=1.0)
    for s in (-1.0, 1.0):
        b.rig("skywhales_eye", 88.0, 89.0, -90.0 + s * 22.4, yaw=0.0 if s > 0 else math.pi, s=5.0, skin=STORM, lid=STORM_D,
              iris="#fff27a", storm=1, seed=7.0 + s)
        b.rig("skywhales_fin", 60.0, 74.0, -90.0 + s * 24.0, side=s, len=34.0, skin=STORM_L, under=STORM_D, seed=6.0 + s)
    b.rig("skywhales_tail", -36.0, 93.5, -92.0, span=44.0, skin=STORM, dark=STORM_L, under=STORM_D, seed=4.0, up=1)
    _eye_of_the_storm(c, rng)


def _eye_of_the_storm(c: Course, rng: random.Random) -> None:
    """Where the wind drops you: the tongue of cloud in his mouth, where everybody's
    umbrella has ended up."""
    b = c.b
    y = 82.0
    _b(b, 90.0, 112.0, y - 1.2, y, -101.0, -79.0, "#b8b2e0", studs=True)
    _b(b, 92.0, 110.0, y - 3.4, y - 1.2, -99.0, -81.0, STORM_L)
    for z0, z1 in ((-103.1, -101.1), (-78.9, -76.9)):          # his lower lip
        _b(b, 96.3, 110.3, y - 3.1, y + 1.6, z0, z1, STORM_R)
    # umbrellas, blown in and stuck where they landed
    for k, (x, z, col, lean) in enumerate(((93.0, -98.6, RED, 0.3), (95.4, -80.8, YELLOW, -0.25), (92.6, -95.6, TEAL, -0.2),
                                           (108.6, -99.2, PINK, 0.2), (107.4, -80.6, BLUE, 0.3), (92.4, -83.0, "#fdf5e6", 0.15))):
        b.cyl([x, y + 2.6, z], [0.24, 5.2, 0.24], "#3a3a44", r=[lean, 0.0, 0.0], collide=False)
        for q, (w, h) in enumerate(((4.4, 0.0), (3.2, 0.5), (1.6, 0.95))):
            b.box([x, y + 5.2 + h, z + math.sin(lean) * 2.6], [w, 0.5, w], col if q != 1 else WHITE, r=[lean, 0.6 * k, 0.0],
                  collide=False)
    _sign_post(b, 94.0, y, -101.6 + 1.0, "UMBRELLAS", "#fff6e8", "#3a3664", face="z+")
    _folk(b, 98.4, y, -98.4, 0.7, "umbrella", n=1, seed=33.0)
    # and which way to run
    for k in range(3):
        b.box([104.4 + k * 2.3, y + 0.06, -84.4], [1.5, 0.08, 1.5], "#fff27a", r=[0.0, math.pi / 4.0, 0.0], collide=False)
        b.box([104.4 + k * 2.3, y + 0.06, -95.6], [1.5, 0.08, 1.5], "#fff27a", r=[0.0, math.pi / 4.0, 0.0], collide=False)
    _sign_post(b, 109.6, y, -81.2, "RUN TO THE", "#fff27a", "#3a3664")
    _sign_post(b, 109.6, y, -98.8, "FAR TIP!", "#fff27a", "#3a3664")
    c.node(99.0, y, -90.0)
    c.checkpoint(101.0, y, -90.0, "the eye of the storm", yaw=EAST, r=5.0)


# ======================================================== 7. the Diver
DX, DZ = 139.0, -90.0


def _diver(c: Course, rng: random.Random) -> None:
    """The Diver is always just going down.  His tail stands up out of the cloud, flat as a
    table (all of him is drawn by the script, he never keeps still); get on, run to the
    far tip, and when he slaps it you go up."""
    b = c.b
    keys = [[0.0, 0.0], [0.36, 0.0], [0.60, 9.0], [0.70, 9.0], [0.735, 6.5], [0.765, 14.0], [0.80, 12.0], [1.0, 0.0]]
    lo, hi = b.at(DX + 12.0, 0.0, DZ - 8.0), b.at(DX + 26.6, 0.0, DZ + 8.0)
    al, ah = b.at(DX - 26.6, 0.0, DZ - 8.0), b.at(DX + 26.6, 0.0, DZ + 8.0)
    tail = c.machine("skywhales_fluke", p=b.at(DX, 82.0, DZ), keys=keys, period=8.0, slap=[0.752, 0.775],
                     body=[[-17.6, 0.0, 18.0, 13.0, -1.6, 0.0], [0.0, 0.0, 17.2, 9.0, -1.6, 0.0],
                           [17.6, 0.0, 18.0, 15.0, -1.6, 0.0]],
                     tip=[lo[0], hi[0], lo[2], hi[2]], all=[al[0], ah[0], al[2], ah[2]], land=b.at(140.0, 118.2, -71.0),
                     mid=b.at(DX + 17.0, 90.0, DZ), out=1.75, look="skywhales_fluke", c=[DIVER, DIVER_D, DIVER_W, "#fff27a"])
    b.rig("skywhales_ring_wake", DX, -8.0, DZ, r=30.0, seed=1.0)
    c.node(108.6, 82.0, -90.0, m=tail)


# ======================================================== 8. the Old One
OLD_HULL = Hull(((-98.0, 5.0, 141.0, 127.0), (-84.0, 12.0, 147.0, 119.0), (-64.0, 24.0, 152.0, 111.0), (-36.0, 35.0, 155.0, 106.0),
                 (0.0, 40.0, 156.0, 104.0), (60.0, 41.0, 156.0, 103.0), (100.0, 39.0, 156.0, 104.0), (124.0, 35.0, 154.0, 105.0),
                 (136.0, 30.0, 150.0, 108.0), (142.0, 27.0, 147.0, 110.0)), -68.0,
                (156.0, 154.5, 153.0, 151.0, 149.0, 146.5, 143.5, 140.0, 136.0, 132.0, 128.0, 124.0, 120.0, 116.0, 112.0, 108.0, 103.0))
MZ = -68.0                                                     # the middle of him
MOUTH = ((99.0, 139.0, 111.6, 117.0, -82.1, -57.9), (96.0, 142.0, 117.0, 131.0, -93.0, -43.0), (98.0, 142.0, 131.0, 135.0, -89.0, -47.0), (100.0, 142.0, 135.0, 139.0, -83.0, -53.0))
THROAT = ((84.0, 96.0, 117.0, 131.0, -78.0, -58.0),)
BELLY_ROOM = ((20.0, 84.0, 112.0, 132.0, -98.0, -38.0), (23.0, 81.0, 132.0, 138.0, -92.0, -44.0), (27.0, 77.0, 138.0, 142.0, -85.0, -51.0),
              (44.0, 64.0, 119.0, 135.0, -105.0, -98.0))
SHAFT = ((26.0, 42.0, 142.0, 158.0, -74.0, -58.0),)
CREASE = ((62.0, 106.0, 145.0, 158.0, -130.0, -6.0),)
LAKE = ((-56.0, -28.0, 151.6, 158.0, -82.0, -56.0), (-53.0, -47.0, 151.6, 158.0, -56.0, -20.0))
BROW = ((106.0, 124.0, 154.5, 158.0, -78.6, -53.4),)


def _old_one(c: Course, rng: random.Random) -> None:
    """The Old One.  In at his mouth, over his tongue and past his heart, up through his
    blowhole and along his back, where there is a wood, and the bell."""
    b = c.b
    hull = OLD_HULL
    hull.build(b, _skin(OLD, OLD_D, OLD_L, lambda u: 118.0 + 5.0 * max(0.0, (u - 0.66) / 0.34) - 3.0 * (1.0 - u), 147.0, pleat=4.0,
                        seed=3), holes=MOUTH + THROAT + BELLY_ROOM + SHAFT + CREASE + LAKE + BROW, solid=100.0, studs=142.0)
    _barnacles(b, hull, -60.0, 138.0, 106.0, 136.0, 60, rng, (1.6, 4.6))
    _spots(b, hull, -80.0, 100.0, 112.0, 142.0, 60, rng, OLD_L, (1.0, 3.0))
    for s in (-1.0, 1.0):
        b.rig("skywhales_eye", 110.0, 130.0, MZ + s * 38.4, yaw=0.0 if s > 0 else math.pi, s=9.0, skin=OLD, lid=OLD_D,
              iris="#ffd86a", old=1, seed=9.0 + s)
        b.rig("skywhales_fin", 66.0, 108.0, MZ + s * 38.0, side=s, len=70.0, skin=OLD, under=BELLY, seed=8.0 + s, slow=1)
    b.rig("skywhales_tail", -96.0, 134.0, MZ, span=88.0, skin=OLD, dark=OLD_D, under=BELLY, seed=5.0, slow=1)
    _overgrown(b, rng)
    _face_of_him(b, rng)
    _gob(c, rng)
    _gullet(b)
    _belly(c, rng)
    _blowhole(c, rng)
    _back(c, rng)
    _crease(c, rng)
    _brow(c, rng)


def _overgrown(b: ArenaArea, rng: random.Random) -> None:
    """Ivy and moss down his shoulders, and the long scars of somebody he once met."""
    hull = OLD_HULL
    for k in range(64):
        x, side = rng.uniform(-78.0, 134.0), (-1.0, 1.0)[k % 2]
        if 58.0 < x < 110.0 or -58.0 < x < -42.0:
            continue
        _drape(b, hull, x, side, rng.choice((152.0, 150.0, 147.5)), rng.randint(3, 8), rng.choice((1.4, 2.0, 3.0, 3.8)),
               (("#3f9a72", "#4fb080"), (MOSS_D, MOSS), ("#2f8062", "#3f9a72"))[k % 3])
    for x, y in ((6.0, 139.0), (14.0, 137.4), (22.0, 135.8)):
        out = hull.side(x, y)
        for q in range(4):
            xx = x + q * 2.0
            if hull.side(xx, y - q * 1.0) == out:
                _d(b, xx - 1.0, xx + 1.0, y - q - 0.3, y - q + 0.3, MZ + out, MZ + out + 0.14, OLD_L)


def _face_of_him(b: ArenaArea, rng: random.Random) -> None:
    """What you see coming: his upper lip, the lower one stuck out under it for a landing
    stage, and years of barnacles for a beard."""
    for x0, x1, y0, y1, m in ((142.0, 144.6, 140.0, 146.6, 0.0), (144.6, 147.0, 140.6, 144.6, 5.0)):
        _b(b, x0, x1, y0, y1, MZ - 26.0 + m, MZ + 26.0 - m, OLD)
    for z0, z1 in ((MZ - 27.0, MZ - 24.6), (MZ + 24.6, MZ + 27.0)):
        _b(b, 142.0, 144.0, 118.0, 140.0, z0, z1, OLD_L)
    for x0, x1, y0, y1, m, col in ((142.0, 152.0, 113.6, 117.0, 0.0, BELLY), (142.0, 149.0, 110.6, 113.6, 4.0, BELLY_D), (142.0, 146.0, 108.0, 110.6, 9.0, BELLY)):
        _b(b, x0, x1, y0, y1, MZ - 23.0 + m, MZ + 23.0 - m, col)
    _b(b, 142.0, 150.8, 117.0, 118.0, MZ - 21.8, MZ + 21.8, FLESH_D, studs=True)
    _b(b, 150.8, 152.0, 117.0, 118.9, MZ - 23.0, MZ + 23.0, FLESH_L)
    for z0, z1 in ((MZ - 23.0, MZ - 21.8), (MZ + 21.8, MZ + 23.0)):
        _b(b, 142.0, 150.8, 117.0, 118.9, z0, z1, FLESH_L)
    for z, y, s in ((-88.0, 115.2, 2.6), (-82.6, 114.8, 3.2), (-76.0, 115.4, 2.4), (-58.0, 115.0, 3.0), (-52.2, 115.4, 2.4), (-48.0, 114.9, 2.8)):
        _barnacle(b, 152.0, y, z, s, "x+")
    for z, y, s in ((-86.0, 143.4, 3.6), (-79.0, 142.8, 2.6), (-55.0, 143.2, 3.4), (-49.6, 143.6, 2.6)):
        _barnacle(b, 147.0 if abs(z - MZ) < 21.0 - s * 0.5 else 144.6, y, z, s, "x+")
    b.rig("skywhales_sigh", 146.0, 126.0, MZ, seed=1.0)


def _lining(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw: Any) -> None:
    _b(b, x0, x1, y0, y1, z0, z1, colour, **kw)


def _gob(c: Course, rng: random.Random) -> None:
    """His mouth: the tongue for a hill, a brook of krill either side of it, baleen
    down both walls and swinging from the roof."""
    b = c.b
    y = 118.0
    for piece in _cut((96.0, 142.0, 117.0, y, -93.0, -43.0), [(99.0, 139.0, 110.0, 119.0, -82.1, -57.9)]):
        _lining(b, *piece, FLESH_D, studs=True)
    _lining(b, 99.0, 139.0, 111.6, 112.4, -82.1, -57.9, "#a8485e")
    for z0, z1 in ((-93.0, -92.0), (-44.0, -43.0)):
        _lining(b, 97.0, 142.0, y, 131.0, z0, z1, FLESH)
    for z0, z1 in ((-89.0, -88.0), (-48.0, -47.0)):
        _lining(b, 99.0, 142.0, 131.0, 135.0, z0, z1, FLESH)
    for z0, z1 in ((-83.0, -82.0), (-54.0, -53.0)):
        _lining(b, 101.0, 142.0, 135.0, 139.0, z0, z1, FLESH)
    _lining(b, 101.0, 142.0, 138.2, 139.0, -82.0, -54.0, FLESH_L)
    for za, zb in ((-92.0, -88.0), (-48.0, -44.0)):
        _lining(b, 97.0, 142.0, 130.2, 131.0, za, zb, FLESH_L)
    for za, zb in ((-88.0, -82.0), (-54.0, -48.0)):
        _lining(b, 99.0, 142.0, 134.2, 135.0, za, zb, FLESH_L)
    for k in range(9):                                         # the ridges of his palate
        x = 104.0 + k * 4.4
        _b(b, x - 0.7, x + 0.7, 136.8, 138.2, -82.0, -54.0, FLESH)
    # the back of it, round the way down his throat
    for z0, z1 in ((-93.0, -77.0), (-59.0, -43.0)):
        _lining(b, 96.0, 97.0, y, 131.0, z0, z1, FLESH_D)
    _lining(b, 98.0, 99.0, 131.0, 135.0, -89.0, -47.0, FLESH_D)
    _lining(b, 100.0, 101.0, 135.0, 139.0, -83.0, -53.0, FLESH_D)
    # the tongue, which is never quite still
    hill = (118.8, 119.7, 120.7, 121.5, 122.0, 122.1, 121.6, 120.7, 119.7, 118.8)
    wide = (14.0, 19.0, 22.0, 24.0, 24.0, 24.0, 23.0, 21.0, 18.0, 14.0)
    plates = [[b.at(137.0 - 4.0 * k, 0.0, 0.0)[0], b.at(0.0, 0.0, -70.0)[2], 3.97, wide[k], hill[k]] for k in range(10)]
    tongue = c.machine("skywhales_swell", plates=plates, amp=0.9, wave=34.0, period=4.0, h=5.0, twist={"amp": 1.25},
                       look="skywhales_tongue", c=[FLESH, "#ee7f8e", FLESH_D, "#ffd0cc"])
    # krill, running down either side
    for z0, z1 in ((-91.0, -84.0), (-52.0, -45.0)):
        _d(b, 98.0, 141.0, y, y + 0.16, z0, z1, "#3ac8d8", material="glass", alpha=0.7)
    b.rig("skywhales_krill", 119.0, y + 1.6, -87.5, dx=20.0, dz=2.8, n=22, v=3.0, seed=1.0)
    b.rig("skywhales_krill", 119.0, y + 1.6, -48.5, dx=20.0, dz=2.8, n=22, v=3.0, seed=2.0)
    # baleen: fixed plates along the jaws, and the curtains across that swing
    for k in range(21):
        x = 100.6 + k * 2.0
        for za, zb in ((-92.0, -89.4), (-46.6, -44.0)):
            _b(b, x - 0.3, x + 0.3, 122.6 - 0.8 * (k % 3), 130.2, za, zb, (BALEEN, BALEEN_D)[k % 2])
    for k, x in enumerate((134.0, 122.0, 101.8)):
        b.rig("skywhales_baleen", x, 137.6, MZ, half=13.0, drop=8.6 if k < 2 else 7.0, n=12, seed=float(k))
    for x, z in ((138.4, -56.0), (99.4, -80.0)):
        b.rig("skywhales_lantern", x, 138.0, z, drop=6.0, col=WARM, seed=x)
    _sign_post(b, 138.6, y, -86.0, "WIPE FEET", "#fff6e8", "#b03020", face="x+")
    c.node(141.4, y, -71.0, m=tongue)
    c.node(97.4, y, MZ)


def _gullet(b: ArenaArea) -> None:
    y = 118.0
    _lining(b, 84.0, 96.0, 117.0, y, -78.0, -58.0, FLESH_L, studs=True)
    for z0, z1 in ((-78.0, -77.0), (-59.0, -58.0)):
        _lining(b, 84.0, 96.0, y, 131.0, z0, z1, FLESH)
    _lining(b, 84.0, 96.0, 130.0, 131.0, -77.0, -59.0, FLESH_D)
    for x in (86.0, 90.0, 94.0):
        for z0, z1 in ((-77.0, -75.6), (-60.4, -59.0)):
            _b(b, x - 0.8, x + 0.8, y, 128.4, z0, z1, FLESH_D)
        _b(b, x - 0.8, x + 0.8, 128.4, 130.0, -77.0, -59.0, FLESH_D)
    b.rig("skywhales_uvula", 92.0, 128.4, MZ, seed=1.0)


def _belly(c: Course, rng: random.Random) -> None:
    """Inside: a lake with a light in it, the deck of a ship called Hopeful, his heart
    going behind the wall, and Mr. Pocket, who came in with the tide and liked it."""
    b = c.b
    y = 118.0
    # the floor of the lake, the water, the walls and the vault
    _lining(b, 20.0, 84.0, 112.0, 113.4, -98.0, -38.0, "#a8485e", studs=True)
    _d(b, 21.0, 83.0, 114.6, 114.9, -97.0, -39.0, "#2ad0c8", material="glass", alpha=0.6)
    for z0, z1 in ((-39.0, -38.0),):
        _lining(b, 21.0, 83.0, 113.4, 132.0, z0, z1, FLESH_D)
    for x0, x1, y0, y1 in ((21.0, 44.0, 113.4, 132.0), (64.0, 83.0, 113.4, 132.0), (44.0, 64.0, 113.4, 119.0)):
        _lining(b, x0, x1, y0, y1, -98.0, -97.0, FLESH_D)
    _lining(b, 20.0, 21.0, 113.4, 132.0, -98.0, -38.0, FLESH_D)
    for z0, z1 in ((-98.0, -77.0), (-59.0, -38.0)):
        _lining(b, 83.0, 84.0, 113.4, 132.0, z0, z1, FLESH_D)
    _lining(b, 83.0, 84.0, 113.4, 117.0, -77.0, -59.0, FLESH_D)
    _lining(b, 83.0, 84.0, 131.0, 132.0, -77.0, -59.0, FLESH_D)
    for za, zb in ((-97.0, -92.0), (-44.0, -39.0)):
        _lining(b, 21.0, 83.0, 131.0, 132.0, za, zb, FLESH)
    for za, zb in ((-92.0, -91.0), (-45.0, -44.0)):
        _lining(b, 24.0, 80.0, 132.0, 138.0, za, zb, FLESH)
    for xa, xb in ((23.0, 24.0), (80.0, 81.0)):
        _lining(b, xa, xb, 132.0, 138.0, -92.0, -44.0, FLESH)
    for za, zb in ((-91.0, -85.0), (-51.0, -45.0)):
        _lining(b, 24.0, 80.0, 137.0, 138.0, za, zb, FLESH_L)
    for piece in _cut((27.0, 77.0, 141.0, 142.0, -85.0, -51.0), [(27.0, 41.0, 140.0, 143.0, -73.0, -59.0)]):
        _lining(b, *piece, FLESH_L)
    # his ribs, from the inside: they glow a little
    for x in (76.0, 65.6, 42.4, 23.4):
        for s in (-1.0, 1.0):
            for a, e, lo, hi in ((26.6, 29.0, 113.4, 130.0), (21.4, 24.0, 129.0, 136.4), (15.0, 21.8, 135.4, 138.0)):
                za, zb = sorted((MZ + s * a, MZ + s * e))
                _b(b, x - 1.0, x + 1.0, lo, hi, za, zb, FLESH_L)
            za, zb = sorted((MZ + s * 26.4, MZ + s * 26.6))
            _d(b, x - 0.25, x + 0.25, 119.0, 129.0, za, zb, "#ffd0a8", material="neon")
        if x > 45.0:
            _b(b, x - 1.0, x + 1.0, 139.6, 141.0, -85.0, -51.0, FLESH_L)
    # the wreck of the Hopeful: her deck is the way across
    for k in range(20):
        x0 = 44.0 + k * 2.0
        if 62.0 <= x0 < 68.0:                                  # (this is where she hit something)
            continue
        half = 5.6 + (0.5 if k % 3 == 1 else 0.0) - (0.7 if k % 4 == 2 else 0.0)
        _b(b, x0 + 0.05, x0 + 1.95, y - 0.6, y, MZ - half, MZ + half, (PLANK_L, PLANK, "#c98a50")[k % 3])
    for x0, x1 in ((44.0, 63.2), (66.8, 84.0)):
        for z in (-72.4, -63.6):
            _b(b, x0, x1, y - 1.8, y - 0.6, z - 0.6, z + 0.6, PLANK_D)
    for x in (48.0, 58.0, 68.0, 78.0):
        for z in (-72.4, -63.6):
            _b(b, x - 0.6, x + 0.6, 113.4, y - 1.8, z - 0.6, z + 0.6, PLANK_D)
    _b(b, 72.4, 73.6, y, 134.0, -75.6, -74.4, PLANK_D)          # her mast, and a rag of sail
    _b(b, 72.0, 74.0, 129.6, 130.4, -81.0, -69.0, PLANK_D)
    b.rig("skywhales_rag", 73.0, 129.4, -75.0, half=5.4, drop=8.0, seed=1.0)
    b.box([75.0, y - 1.3, -61.9], [9.0, 2.4, 0.5], PLANK, decal="t~HOPEFUL~%s~#fff6e8~3.40" % PLANK)
    # where he spouts: a boss of old barnacles in the lake
    _b(b, 25.0, 44.0, 113.4, y - 0.8, MZ - 9.0, MZ + 11.0, STONE_D)
    _b(b, 24.0, 44.0, y - 0.8, y, MZ - 10.0, MZ + 12.0, "#d8c8b4", studs=True)
    for x, z, s in ((26.2, -76.0, 2.4), (29.6, -76.4, 1.7), (25.8, -57.6, 2.8), (41.6, -76.2, 1.8), (42.0, -57.6, 1.6)):
        _barnacle(b, x, y, z, s, collide=True)
    b.rig("skywhales_krill", 52.0, 115.6, MZ, dx=28.0, dz=26.0, n=46, v=1.2, seed=3.0)
    b.rig("skywhales_heart", 54.0, 127.0, -101.0, s=8.0, seed=2.0)
    _b(b, 44.0, 64.0, 119.0, 132.0, -97.95, -97.6, "#ff9aa8", material="glass", alpha=0.28)
    for x in (44.0, 63.2):
        _b(b, x, x + 0.8, 119.0, 132.0, -97.6, -96.8, FLESH_L)
    _b(b, 44.8, 63.2, 119.0, 119.8, -97.6, -96.8, FLESH_L)
    _hermit(c, rng)
    c.node(82.0, y, MZ)
    c.node(69.6, y, MZ, JUMP)
    c.node(58.4, y, MZ)
    c.node(47.0, y, -66.0)
    c.spout(34.0, y, -66.0, rise=43.0, r=3.4, every=6.0, blows=2.4, look="skywhales_spout", s=1.8, big=1)


def _hermit(c: Course, rng: random.Random) -> None:
    """Mr. Pocket's: a boat turned over on an island, a lamp, a stove, a shelf of books that
    have dried out, and a view of the lake."""
    b = c.b
    y = 118.0
    _b(b, 46.0, 68.0, 113.4, y - 0.7, -55.6, -41.0, STONE_D)
    _b(b, 45.4, 68.6, y - 0.7, y, -56.2, -40.4, "#d8b48c", studs=True)
    _b(b, 52.0, 58.0, y - 0.55, y - 0.02, -61.85, -56.2, PLANK_L)     # the gangplank
    # the house: planks to shoulder height, the boat for a roof
    hx0, hx1, hz0, hz1 = 52.0, 66.0, -51.0, -42.0
    for piece in _cut((hx0, hx1, y, y + 5.6, hz0, hz1), [(hx0 + 0.6, hx1 - 0.6, y, y + 6.0, hz0 + 0.6, hz1 - 0.6),
                                                         (57.0, 62.0, y, y + 6.0, hz0, hz0 + 0.6)]):
        _b(b, *piece, "#8ab0b8")
    for k, (m, h0, h1, col) in enumerate(((-1.2, 5.6, 6.6, PLANK_D), (-0.4, 6.6, 8.2, RED), (0.8, 8.2, 9.8, "#c23a2c"), (2.2, 9.8, 11.0, RED), (3.6, 11.0, 11.7, PLANK_D))):
        _b(b, hx0 + m * 1.4 - 1.0, hx1 - m * 1.4 + 1.0, y + h0, y + h1, hz0 + m, hz1 - m, col)
    _b(b, hx0 - 0.4, hx1 + 0.4, y + 11.7, y + 12.4, -46.9, -46.1, PLANK_D)
    b.box([60.0, y + 7.4, hz0 + 0.24], [6.0, 1.1, 0.3], RED, r=[0.0, math.pi, 0.0], collide=False, decal="t~MR. POCKET~%s~#fff6e8~5.40" % RED)
    _b(b, 63.6, 64.8, y + 9.4, y + 14.4, -45.4, -44.2, "#3a3e4a")
    b.rig("skywhales_smoke", 64.2, y + 14.6, -44.8, seed=7.0)
    _b(b, 53.0, 56.4, y, y + 2.0, -44.6, -42.8, "#e8dcc4")      # the bed, and books
    _b(b, 53.0, 54.2, y + 2.0, y + 2.6, -44.6, -42.8, WHITE)
    _b(b, 63.0, 65.2, y, y + 4.6, -44.0, -42.8, PLANK_D)
    for j in range(3):
        for k in range(5):
            _d(b, 63.2 + k * 0.4, 63.5 + k * 0.4, y + 0.6 + j * 1.4, y + 1.6 + j * 1.4, -44.2, -44.0, QUILT[(j * 3 + k) % 8])
    _d(b, 58.6, 60.4, y + 4.9, y + 5.6, -47.4, -45.6, WARM, material="neon")
    # outside: his chair, the lamp, washing, the letter box and the fish that stowed away
    _b(b, 49.4, 51.0, y, y + 7.0, -55.4, -55.0, PLANK_D)
    _b(b, 48.6, 51.8, y + 7.0, y + 7.4, -55.6, -53.4, PLANK_D)
    b.rig("skywhales_lantern", 50.2, y + 7.0, -54.0, drop=1.2, col=WARM, seed=4.0)
    _folk(b, 49.0, y, -49.6, 3.4, "accordion", n=1, seed=40.0)
    _b(b, 47.6, 50.4, y, y + 1.2, -50.6, -48.6, PLANK_D)
    _b(b, 63.6, 66.0, y, y + 3.0, -55.0, -53.4, PLANK)
    b.rig("skywhales_goldfish", 64.8, y + 3.0, -54.2, seed=1.0)
    _b(b, 67.4, 67.8, y, y + 4.0, -50.2, -49.8, PLANK_D)        # the letter box: he writes; nobody collects
    _b(b, 66.8, 68.4, y + 4.0, y + 5.4, -51.0, -49.0, RED)
    b.box([66.72, y + 4.75, -50.0], [1.6, 1.2, 0.1], PAPER, r=[0.0, -math.pi / 2.0, 0.0], collide=False, decal="sw_postcard")
    b.rig("skywhales_washing", 46.4, y + 6.4, -44.0, q=[52.0, y + 5.2, -43.0], n=3, seed=6.0)
    _b(b, 46.2, 46.6, y, y + 6.8, -44.2, -43.8, PLANK_D)
    c.power(57.0, y, -52.6)


def _blowhole(c: Course, rng: random.Random) -> None:
    """Up and out: the shaft, lit in rings, and its lips on his back."""
    b = c.b
    top = 156.0
    for x0, x1, z0, z1 in ((26.0, 27.0, -74.0, -58.0), (41.0, 42.0, -74.0, -58.0), (27.0, 41.0, -74.0, -73.0), (27.0, 41.0, -59.0, -58.0)):
        _lining(b, x0, x1, 142.0, top, z0, z1, FLESH)
    for y in (144.6, 149.0, 153.4):
        for x0, x1, z0, z1 in ((27.0, 27.2, -73.0, -59.0), (40.8, 41.0, -73.0, -59.0), (27.2, 40.8, -73.0, -72.8), (27.2, 40.8, -59.2, -59.0)):
            _d(b, x0, x1, y, y + 0.5, z0, z1, "#8af0ff", material="neon")
    for x0, x1, z0, z1, h in ((22.0, 26.0, -77.0, -55.0, 1.6), (26.0, 38.0, -78.0, -74.0, 1.2), (26.0, 38.0, -58.0, -54.0, 1.2)):
        _b(b, x0, x1, top, top + h, z0, z1, OLD_L, studs=True)
    for x, z, s in ((23.0, -53.0, 2.4), (20.4, -70.0, 2.0), (39.6, -77.4, 1.6)):
        _barnacle(b, x, top, z, s, collide=True)
    c.node(47.0, top, -66.0)
    c.checkpoint(50.0, top, -66.0, "out by the blowhole", yaw=EAST, r=5.0)


def _tree(b: ArenaArea, x: float, y: float, z: float, s: float, rng: random.Random, blossom: bool = False) -> None:
    """A tree of blocks, bent a little by years of headwind."""
    leaf = ("#f4a0c0", "#ffc4d8", "#e880a8") if blossom else (("#3f9a72", "#58b884", "#2f8062") if rng.random() < 0.6 else ("#5aa84a", "#78c45c", "#458a3c"))
    h = 5.4 * s
    _b(b, x - 0.6 * s, x + 0.6 * s, y - 0.4, y + h, z - 0.6 * s, z + 0.6 * s, "#7a563c")
    lean = -0.5 * s
    for w, y0, y1, dx, col in ((5.6, 0.0, 2.2, 0.0, leaf[2]), (6.6, 2.2, 4.8, lean, leaf[0]), (4.8, 4.8, 7.0, lean * 2.0, leaf[1]), (2.8, 7.0, 8.4, lean * 2.8, leaf[1])):
        w *= s * rng.uniform(0.92, 1.06)
        _b(b, x + dx - w / 2.0, x + dx + w / 2.0, y + h - 1.6 * s + y0 * s, y + h - 1.6 * s + y1 * s, z - w / 2.0, z + w / 2.0, col, collide=False)


def _back(c: Course, rng: random.Random) -> None:
    """His back: the wood, the lake in it, the waterfall it goes over his side by, the
    fin like a sail, and whoever has camped there."""
    b = c.b
    hull = OLD_HULL
    # turf in patches over the middle of him, each a different height
    for x0, x1, z0, z1, h in ((-70.1, -56.1, -80.1, -56.1, 0.6), (-27.9, -6.0, -86.1, -50.1, 0.7), (-6.0, 12.0, -84.1, -72.0, 0.5),
                              (-6.0, 20.0, -64.0, -50.2, 0.8), (12.0, 22.0, -72.0, -64.0, 0.4), (42.0, 61.0, -86.0, -78.0, 0.6), (42.0, 61.0, -56.0, -50.0, 0.6)):
        y = min(hull.back(x, z - MZ) for x in (x0 + 1.0, x1 - 1.0) for z in (z0, z1))
        _b(b, x0, x1, y - 1.4, max(hull.back((x0 + x1) / 2.0), y) + h, z0, z1, (GRASS, GRASS_D)[int(h * 10) % 2], studs=True, material="grass")
    spots = [(-66.0, -74.0, 1.2, False), (-60.0, -60.0, 1.0, True), (-62.0, -68.0, 1.4, False), (-24.0, -82.0, 1.3, False), (-14.0, -80.0, 1.1, True),
             (-20.0, -54.0, 1.4, False), (-10.0, -56.0, 1.0, False), (-3.0, -80.0, 1.2, False), (6.0, -76.0, 1.4, True), (2.0, -55.0, 1.3, False),
             (12.0, -58.0, 1.1, True), (17.0, -53.0, 1.3, False), (-24.0, -68.0, 1.0, False), (-9.0, -68.0, 1.5, False), (45.0, -83.0, 1.0, False),
             (54.0, -82.0, 1.2, True), (48.0, -53.0, 1.1, True), (57.0, -52.6, 1.0, False), (17.0, -69.0, 0.9, False)]
    for x, z, s, bloom in spots:
        _tree(b, x, b.surface(x, z, 170.0), z, s, rng, bloom)
    # more on his shoulders, rooted in the terraces
    for k in range(26):
        x, side = rng.uniform(-70.0, 58.0), rng.choice((-1.0, 1.0))
        off = rng.uniform(22.0, 33.0)
        y = hull.back(x, off)
        if y < 134.0 or -58.0 < x < -42.0 and side > 0:
            continue
        _tree(b, x, y, MZ + side * off, rng.uniform(0.7, 1.1), rng, rng.random() < 0.3)
    # the lake, and the brook out of it to the edge of him
    _b(b, -56.0, -28.0, 151.6, 152.0, -82.0, -56.0, "#2a5a7a")
    _d(b, -56.0, -28.0, 153.2, 153.5, -82.0, -56.0, WATER, material="glass", alpha=0.75)
    _b(b, -53.0, -47.0, 151.6, 152.0, -56.0, MZ + hull.side(-50.0, 151.8), "#2a5a7a")
    _d(b, -53.0, -47.0, 153.0, 153.3, -56.0, MZ + hull.side(-50.0, 151.8), WATER, material="glass", alpha=0.75)
    lip = MZ + hull.side(-50.0, 130.0)
    b.rig("skywhales_falls", -50.0, 151.4, MZ + hull.side(-50.0, 151.8), wide=6.0, lip=round(lip - MZ - hull.side(-50.0, 151.8), 1), drop=164.0, seed=1.0)
    b.rig("skywhales_lilies", -42.0, 153.5, -69.0, dx=11.0, dz=10.0, n=7, seed=1.0)
    # the tent on the shore, the fire, and the two who are staying up for the stars
    ty = b.surface(-24.0, -62.0, 170.0)
    for k in range(4):
        _b(b, -26.6 + k * 0.8, -20.4 - k * 0.8, ty + k * 1.1, ty + (k + 1) * 1.1, -66.0, -60.0, ("#ff9a4a", "#ffb468")[k % 2])
    b.rig("skywhales_campfire", -24.0, b.surface(-24.0, -56.6, 170.0), -56.6, seed=1.0)
    _folk(b, -21.4, b.surface(-21.4, -57.4, 170.0), -57.4, -1.2, "stars", n=1, seed=50.0)
    _folk(b, -26.8, b.surface(-26.8, -57.8, 170.0), -57.8, 1.0, "stars", n=1, seed=51.0)
    # his fin, with a flag somebody got up there
    for k, (x0, x1, h) in enumerate(((-88.0, -66.0, 7.0), (-87.0, -69.0, 12.0), (-86.0, -73.0, 17.0), (-85.6, -77.0, 21.0), (-85.4, -80.6, 24.0))):
        base = 146.0 if k == 0 else 146.0 + (7.0, 12.0, 17.0, 21.0)[k - 1]
        _b(b, x0, x1, base, 146.0 + h, MZ - 2.4 + 0.3 * k, MZ + 2.4 - 0.3 * k, (OLD, OLD_D)[k % 2])
    b.cyl([-83.0, 174.0, MZ], [0.4, 9.0, 0.4], WHITE)
    b.rig("skywhales_flag", -83.0, 177.0, MZ, seed=1.0)


def _crease(c: Course, rng: random.Random) -> None:
    """The crease behind his head: his spine crosses it, and rolls as he swims; the water
    out of the wood goes both ways along the bottom and over his sides."""
    b = c.b
    hull = OLD_HULL
    y, low = 156.0, 145.0
    plates = [[b.at(64.0 + 4.0 * k, 0.0, 0.0)[0], b.at(0.0, 0.0, -66.0)[2], 3.96, 14.0 - 0.8 * (k % 2), y] for k in range(11)]
    swell = c.machine("skywhales_swell", plates=plates, amp=3.0, wave=64.0, period=5.0, h=6.0, twist={"amp": 4.6},
                      look="skywhales_swell", c=[OLD_L, OLD, BONE, MOSS])
    half = hull.side(84.0, 144.0)
    for side in (-1.0, 1.0):                                   # banks, and the brook between them
        za, zb = sorted((MZ + side * 11.0, MZ + side * (half - 0.5)))
        _b(b, 62.0, 70.0, low, low + 3.0, za, zb, ROCK_D, studs=True)
        _b(b, 98.0, 106.0, low, low + 3.4, za, zb, ROCK, studs=True)
        _b(b, 62.0, 66.0, low + 3.0, low + 6.4, za, zb, ROCK, studs=True)
        _b(b, 102.0, 106.0, low + 3.4, low + 7.0, za, zb, ROCK_D, studs=True)
        b.rig("skywhales_falls", 84.0, low + 0.6, MZ + side * half, wide=10.0, lip=1.0, side=side, drop=158.0, seed=2.0 + side)
        for x, h in ((68.0, 3.0), (100.0, 3.4)):
            z = MZ + side * rng.uniform(16.0, 30.0)
            _d(b, x - 1.0, x + 1.0, low + h, low + h + 0.3, z - 1.4, z + 1.4, MOSS)
    _d(b, 70.0, 98.0, low, low + 0.4, MZ - half, MZ + half, WATER, material="glass", alpha=0.75)
    # a way back up for whoever goes in: steps at both ends
    for near, far, z0, z1 in ((95.0, 106.0, -56.0, -50.0), (73.0, 62.0, -88.0, -82.0)):
        flight(b, "x", near, far, z0, z1, low, y, STONE, fill=low - 0.6, rise=1.1)
    for x, z in ((60.6, -76.0), (60.6, -56.0), (107.4, -76.0), (107.4, -56.0)):
        _b(b, x - 0.4, x + 0.4, y, y + 5.0, z - 0.4, z + 0.4, PLANK_D)
        b.rig("skywhales_lantern", x, y + 5.6, z, drop=0.6, col=WARM, seed=x + z, post=1)
        _b(b, x - 0.7, x + 0.7, y + 5.0, y + 5.6, z - 0.7, z + 0.7, PLANK_D)
    c.node(59.6, y, -66.0, m=swell)


def _brow(c: Course, rng: random.Random) -> None:
    """His brow, and the bell: home is straight ahead, and there are all those stars."""
    b = c.b
    y = 156.0
    hull = OLD_HULL
    c.deck(106.0, 122.0, -78.0, -54.0, y, colour="#6c86bc", trim=OLD_L, skip=("x0", "x1"), under=False)
    for k in range(3):
        _b(b, 116.0 + k * 2.0, 122.0, y + k * 0.66, y + (k + 1) * 0.66, -72.0, -60.0, STONE, studs=k == 2)
    c.deck(122.0, 142.0, -79.0, -53.0, 158.0, trim=BRASS, skip=("x0",))
    for x, z in ((124.0, -77.0), (124.0, -55.0), (132.0, -77.0), (132.0, -55.0), (140.0, -77.0), (140.0, -55.0)):
        _b(b, x - 0.7, x + 0.7, hull.back(x, z - MZ) - 2.0, 155.6, z - 0.7, z + 0.7, PLANK_D)
    # the frame of the bell, right out at the front
    for z in (-73.0, -59.0):
        _b(b, 138.4, 140.0, 158.0, 172.0, z - 0.9, z + 0.9, PLANK_D)
        _b(b, 137.6, 140.8, 158.0, 159.2, z - 1.6, z + 1.6, STONE)
    _b(b, 138.2, 140.2, 172.0, 173.6, -76.0, -56.0, PLANK_D)
    _b(b, 137.0, 141.4, 173.6, 174.4, -77.0, -55.0, RED)
    _b(b, 138.0, 140.4, 174.4, 175.4, -74.0, -58.0, RED)
    b.rig("skywhales_bell", 139.2, 171.8, -66.0, seed=1.0)
    _sign(b, "x-", 138.2, -66.0, 172.8, 9.0, 1.2, "NEARLY HOME", "#1e2a5a", "#ffe9b0", frame=BRASS)
    for z0, z1 in ((-79.0, -74.6), (-57.4, -53.0)):
        _rail(b, 141.4, 142.0, z0, z1, 158.0, colour=BRASS)
    for x in (123.0, 131.0, 139.6):
        for z in (-78.4, -53.6):
            _b(b, x - 0.3, x + 0.3, 158.0, 164.0, z - 0.3, z + 0.3, PLANK_D)
    b.rig("skywhales_lights", 123.0, 164.0, -78.4, q=[131.0, 164.0, -78.4], sag=1.2, seed=1.0)
    b.rig("skywhales_lights", 131.0, 164.0, -78.4, q=[139.6, 164.0, -78.4], sag=1.2, seed=2.0)
    b.rig("skywhales_lights", 123.0, 164.0, -53.6, q=[131.0, 164.0, -53.6], sag=1.2, seed=3.0)
    b.rig("skywhales_lights", 131.0, 164.0, -53.6, q=[139.6, 164.0, -53.6], sag=1.2, seed=4.0)
    _folk(b, 126.0, 158.0, -76.4, 0.5, "cheer", n=2, seed=60.0)
    _folk(b, 134.0, 158.0, -55.4, math.pi - 0.4, "accordion", n=1, seed=62.0, stand=1)
    _folk(b, 128.6, 158.0, -55.2, math.pi, "clap", n=2, seed=63.0)
    _tree(b, 111.0, y, -74.6, 0.9, rng, True)
    _tree(b, 113.0, y, -57.0, 1.0, rng, True)
    c.power(112.0, y, -62.0)
    c.node(108.6, y, -66.0)
    c.node(115.0, y, -66.0)
    c.node(124.0, 158.0, -66.0)
    c.checkpoint(129.0, 158.0, -66.0, "the bell", yaw=EAST, r=6.0, finish=True)
    c.node(129.5, 158.0, -66.0)


# ======================================================== the sky they swim in
def _sky(b: ArenaArea) -> None:
    b.rig("skywhales_sky", 0.0, 0.0, 0.0, sun=SKY["sun"])
    b.rig("skywhales_stars", 0.0, 0.0, 0.0, n=240, seed=1.0)
    b.rig("skywhales_sea", 0.0, 0.0, 0.0)
    b.rig("skywhales_cumulus", 0.0, 0.0, 0.0, n=16, seed=1.0)
    b.rig("skywhales_wisps", 0.0, 60.0, 0.0, n=26, seed=1.0)
    b.rig("skywhales_pod", 0.0, 0.0, 0.0, seed=1.0)
    b.rig("skywhales_breach", 0.0, 0.0, 0.0, seed=1.0)
    b.rig("skywhales_rays", 0.0, 96.0, 0.0, n=5, seed=1.0)
    b.rig("skywhales_gulls", -140.0, 52.0, 96.0, r=34.0, n=9, seed=1.0)
    b.rig("skywhales_gulls", 60.0, 176.0, -68.0, r=48.0, n=8, seed=3.0)
    b.rig("skywhales_song", 0.0, 0.0, 0.0, seed=1.0)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(8128)
    b.void = True
    b.kill_y = -60.0
    _sky(b)
    c = Course(b, THEME)
    _village(c, rng)
    _school_run(c, rng)
    _lamplighter(c, rng)
    snore = _mumble(c, rng)
    _bones(c, rng, snore)
    _thunder(c, rng)
    _diver(c, rng)
    _old_one(c, rng)
    # the song: rings of it going out over the sky, while the twist is on
    c.machine("skywhales_ring", p=b.at(20.0, 0.0, -10.0), v=52.0, every=2.4, band=11.0, far=330.0, f=13.0, tw=1, look="skywhales_ring")
    b.camera(-196.0, 58.0, 132.0, -110.0, 34.0, 84.0)
    b.camera(-52.0, 62.0, 150.0, 40.0, 40.0, 70.0)
    b.camera(40.0, 74.0, 98.0, 110.0, 48.0, 40.0)
    b.camera(160.0, 84.0, 60.0, 90.0, 70.0, 0.0)
    b.camera(-96.0, 110.0, 20.0, -20.0, 92.0, -70.0)
    b.camera(196.0, 130.0, -40.0, 130.0, 118.0, -74.0)
    b.camera(40.0, 176.0, -30.0, 110.0, 158.0, -66.0)
    for name, x, z in (("Backwater", -141.0, 96.0), ("the fish hall", -118.0, 96.0), ("the mill", -87.0, 96.0), ("the pier", -45.0, 96.0),
                       ("Tilda the ray", 25.0, 96.0), ("the lighthouse", 101.0, 112.0), ("Mumble's quilt", 94.0, 48.0),
                       ("Mumble's blowhole", 137.0, 47.0), ("Old Bones' skull", 131.0, 8.0), ("Old Bones' ribs", 72.0, 8.0),
                       ("the jet stream", -52.0, -50.0), ("the inside of Thunder", 30.0, -90.0), ("the Diver's tail", 139.0, -90.0),
                       ("the Old One's mouth", 120.0, -68.0), ("Mr. Pocket's", 58.0, -48.0), ("the Old One's back", 50.0, -66.0),
                       ("the bell", 129.0, -66.0)):
        b.landmark(x, z, name)
    c.done(fall_y=-2.0, twist="song", accent="#ffb08a", twist_every=[36.0, 50.0], twist_for=20.0, warn=4.0,
           round_seconds=240.0, twist_rates={"beat": 1.7},
           twist_text={"warn": "SOMETHING VERY DEEP...", "warnSub": "They are all taking a breath",
                       "on": "THE SONG!", "onSub": "The whales dive and rise together -- ride the rings, mind the dive",
                       "off": "The last note dies away over the clouds", "colour": "#ffb08a", "chip": "THE SONG"})
