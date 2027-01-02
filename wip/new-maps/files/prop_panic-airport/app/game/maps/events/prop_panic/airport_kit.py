"""Jetway Terminal's own kit: its palette, where everything in it is (the
named rectangles and heights every other airport_* module measures from), and
the pieces it is put together out of -- stairs you can stand under, glass
curtains hung from a curved roof, lamps, signs, walls of suitcases.

The place itself is airport.py; the jumbo jet is airport_jumbo.py, the land
round it all airport_grounds.py, the things in it airport_things.py.
"""
from __future__ import annotations

import math
import random
from typing import Sequence, Tuple

from ..kit import carve, rect, sign_decal
from .catalogue import place
from .grounds import flat

Rect = Tuple[float, float, float, float]

HALF = (190.0, 160.0)

# ---------------------------------------------------------------- palette
WHITE = "#f6f3ef"
SHADE = "#dcd6e2"
PALE = "#e9e3da"
ORANGE = "#f2722a"
ORANGE_DARK = "#c8501a"
TURQ = "#1eb4ae"
TURQ_DARK = "#12827e"
VIOLET = "#5a3a92"
VIOLET_DARK = "#3a2668"
YELLOW = "#ffc83a"
PINK = "#ff7ab0"
CREAM = "#f8e8cc"
WALNUT = "#7a4a2c"
WALNUT_DARK = "#56331e"
CHROME = "#cfd4dc"
STEEL = "#8c94a2"
DARK = "#2c2e3a"
ASPHALT = "#4a4a5e"
ASPHALT_DARK = "#3c3c4e"
GRASS = "#5fae46"
GRASS_DARK = "#438a38"
GLASS = "#a8d8f0"
LAMP = "#fff0c8"
LEAD = "#5a6070"
RED = "#e0342a"
BLACK2, GOLD2 = "#1c1e26", "#d8b050"

# ---------------------------------------------------------------- the plan
T, P = 1.2, 0.6
W = 110.0                             # the terminal is 2 W wide
ZN, ZD, ZM, ZS = -6.0, 40.0, 68.0, 118.0
IW, IZN, IZS = W - T, ZN + T, ZS - T
L1, L2 = 14.0, 28.0                   # departures; the mezzanine and the deck
C0, C1 = 13.0, 27.0                   # the undersides of those floors
HALL = 56.0                           # the hall is 2 HALL wide, its wings beyond
STAIR_X = (41.8, 48.2)                # the hall's stairs (both sides)
BALCONY_Z = 92.0                      # the balconies end (the stairs up arrive)
PIT = rect(-17.0, 17.0, 84.0, 106.0)  # the sunken lounge in the hall
PIT_IN = rect(-14.2, 14.2, 86.8, 103.2)
UG, UC = -13.0, -1.4                  # the tunnel's floor and ceiling
TUNNEL = rect(-108.0, -86.0, -102.0, 42.0)
TUN_DOWN = rect(-108.0, -86.0, 20.0, 42.0)      # the way down in reclaim
TUN_UP = rect(-108.0, -86.0, -102.0, -80.0)     # the way up in the hangar
VAULT = rect(-82.0, -42.0, -34.0, 8.0)
VAULT_WAY = rect(-86.0, -82.0, -24.0, -14.0)
VAULT_UP = rect(-42.0, -20.0, 0.0, 7.0)
RECLAIM = rect(-IW, -34.3, 14.3, 66.8)
DOCK = rect(-IW, -34.3, IZN, 13.7)
BAGGAGE = rect(-33.7, IW, IZN, 66.8)
HOLE_STAFF = rect(82.0, 104.0, 53.6, 59.4)      # the staff stairs down
HOLE_DECK = rect(62.0, 84.0, 31.0, 37.0)        # the stairs from the lounge to the deck
CHUTE = (-39.4, 54.0)                 # the luggage helter-skelter, 9 across
HOLE_CHUTE = rect(-44.2, -34.4, 49.0, 59.0)
SKYLIGHTS = [rect(-80.0, -48.0, 12.0, 22.0), rect(44.0, 58.0, 12.0, 22.0)]
ATRIUM = rect(-30.0, 30.0, ZN, 20.0)  # where the lounge goes up through the deck
# the jumbo: down the middle, its nose at the lounge's window
JX = 12.5                             # half its width
JIN = 11.3                            # ... and inside
JZ0, JZ1 = -24.0, -134.0              # the cabin's two ends
MAIN, MAINC = 16.0, 26.0
UPPER, UPPERC = 27.2, 36.2
HOLD, HOLDC = 7.2, 15.2
JET_W, JET_E = rect(-38.0, -30.0, -44.4, ZN), rect(30.0, 38.0, -56.4, ZN)
TOWER = rect(126.0, 170.0, -38.0, 10.0)
SHAFT = rect(140.0, 162.0, -26.0, -4.0)
CAB, CABC = 56.0, 68.0
HANGAR = rect(-180.0, -80.0, -148.0, -78.0)
GATES = [(-80.0, -72.0), (-38.0, -30.0), (30.0, 38.0)]      # 13, 14 and 15, in the north wall
HUT = rect(-62.0, -46.0, -26.0, ZN)             # gate 13 1/2


# ================================================================ odds and ends
def put(b, y: float, things: Sequence[Tuple]) -> None:
    """Props standing at height ``y``: (key, x, z[, quarter[, up]])."""
    for t in things:
        key, x, z = t[0], t[1], t[2]
        place(b, key, x, z, y + (t[4] if len(t) > 4 else 0.0), t[3] if len(t) > 3 else 0)


def unseen(b, area: Rect, y0: float, y1: float) -> None:
    """Something solid that is not drawn: behind a curved skin, round the
    edge of the world."""
    x0, x1, z0, z1 = area
    b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], WHITE,
          alpha=0.0)


def bx(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    """A box by its six faces."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def steps(b, axis: str, near: float, far: float, lo: float, hi: float, y_near: float, y_far: float,
          colour: str, thick: float = 1.5, solid_below: float = 8.5, fill: float = 0.0,
          rise: float = 1.2, nose: str = "", sides: str = "") -> None:
    """A staircase you can stand under: its treads are ``thick`` slabs, solid
    down to ``fill`` only while there is less than ``solid_below`` of room
    under them.  ``sides`` puts a string of that colour down both edges."""
    up = y_far > y_near
    n = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y_near + dy * (i + 1 if up else i)     # (the top step is flush with its floor)
        base = fill if top - thick - fill < solid_below else top - thick
        if axis == "x":
            bx(b, a, c, base, top, lo, hi, colour)
        else:
            bx(b, lo, hi, base, top, a, c, colour)
        if nose:
            face = (c if (run > 0) != up else a)
            d = 0.35 if (run > 0) != up else -0.35
            e0, e1 = sorted((face, face - d))
            if axis == "x":
                bx(b, e0, e1, top, top + 0.05, lo + 0.3, hi - 0.3, nose, collide=False)
            else:
                bx(b, lo + 0.3, hi - 0.3, top, top + 0.05, e0, e1, nose, collide=False)
    if sides:
        length = math.hypot(far - near, y_far - y_near)
        ang = math.atan2(abs(y_far - y_near), abs(far - near))
        rising = (y_far > y_near) == (far > near)
        my, mu = (y_near + y_far) / 2.0 - 0.2, (near + far) / 2.0
        for at in (lo - 0.16, hi + 0.16):
            if axis == "x":
                b.box([mu, my, at], [length, 2.2, 0.3], sides, r=[0.0, 0.0, ang if rising else -ang],
                      collide=False)
            else:
                b.box([at, my, mu], [0.3, 2.2, length], sides, r=[-ang if rising else ang, 0.0, 0.0],
                      collide=False)


def banister(b, axis: str, near: float, far: float, at: float, y_near: float, y_far: float,
             colour: str, h: float = 3.4, t: float = 0.2, n: int = 8) -> None:
    """The side of a staircase: a stepped pane (solid) under a rail that
    follows the slope (drawn)."""
    dy, run = (y_far - y_near) / n, (far - near) / n
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        y = y_near + dy * (i + 0.5)
        if axis == "x":
            bx(b, a, c, y - 0.6, y + h - 0.3, at - t / 2.0, at + t / 2.0, GLASS, material="glass", alpha=0.3)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, y - 0.6, y + h - 0.3, a, c, GLASS, material="glass", alpha=0.3)
    ang = math.atan2(abs(y_far - y_near), abs(far - near))
    rising = (y_far > y_near) == (far > near)
    length = math.hypot(far - near, y_far - y_near)
    my, mu = (y_near + y_far) / 2.0 + h, (near + far) / 2.0
    if axis == "x":
        b.box([mu, my, at], [length + 0.4, 0.4, 0.6], colour, r=[0.0, 0.0, ang if rising else -ang], collide=False)
    else:
        b.box([at, my, mu], [0.6, 0.4, length + 0.4], colour, r=[-ang if rising else ang, 0.0, 0.0], collide=False)


def glass_rail(b, axis: str, at: float, lo: float, hi: float, y: float, cap: str = ORANGE,
               h: float = 3.2) -> None:
    """A balustrade: a pane with a coloured rail along it, a post at each end."""
    if axis == "x":
        bx(b, lo, hi, y, y + h, at - 0.12, at + 0.12, GLASS, material="glass", alpha=0.32)
        bx(b, lo, hi, y + h, y + h + 0.3, at - 0.3, at + 0.3, cap)
    else:
        bx(b, at - 0.12, at + 0.12, y, y + h, lo, hi, GLASS, material="glass", alpha=0.32)
        bx(b, at - 0.3, at + 0.3, y + h, y + h + 0.3, lo, hi, cap)


def flare(b, x: float, z: float, y0: float, y1: float, w0: float, w1: float, colour: str = WHITE,
          tiers: int = 9, power: float = 2.4, depth: float = 1.0) -> None:
    """A pier that opens out like a trumpet toward the shell it holds up."""
    for i in range(tiers):
        a, c = y0 + (y1 - y0) * i / tiers, y0 + (y1 - y0) * (i + 1) / tiers
        k = (i / float(tiers - 1)) ** power
        w = w0 + (w1 - w0) * k
        d = w0 * depth + (w1 * 0.7 - w0 * depth) * k
        b.box([x, (a + c) / 2.0, z], [w, c - a, d], colour)


def shell_y(x: float, z: float) -> float:
    """The height of the roof's shells: a crest over the hall's middle, down
    to the piers at 49, and up and out again like a gull's wings; the front
    and back edges lift."""
    u = abs(x)
    if u <= 49.0:
        f = 40.0 + 15.0 * math.cos(math.pi / 2.0 * max(0.0, u - 3.0) / 46.0) ** 2
    else:
        f = 40.0 + 13.0 * ((u - 49.0) / 63.0) ** 1.7
    return f + 6.5 * ((z - 94.0) / 42.0) ** 2


SHELL_X = [3.0 + 46.0 * i / 8.0 for i in range(8)] + [49.0 + 64.0 * i / 7.0 for i in range(8)]
SHELL_Z = [60.0 + 15.2 * i for i in range(6)]


def curved(b, x0: float, x1: float, z0: float, z1: float, thick: float, colour: str, drop: float = 0.0,
           wide: float = 0.0, over: float = 0.2, **kw) -> None:
    """One plate of a shell, laid along its curve between four points of it
    (``drop`` under it; a beam if ``wide`` is its depth across z)."""
    xm, zm = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    ex, ez = 0.02, 0.5
    sx = (shell_y(x1, zm) - shell_y(x0, zm)) / (x1 - x0)
    sz = (shell_y(xm, zm + ez) - shell_y(xm, zm - ez)) / (2.0 * ez)
    rx = -math.atan(sz)
    rz = math.atan(sx / math.cos(rx))
    y = (shell_y(x0, z0) + shell_y(x1, z0) + shell_y(x0, z1) + shell_y(x1, z1)) / 4.0 - drop
    lx = (x1 - x0) * math.sqrt(1.0 + sx * sx) + over
    lz = wide or (z1 - z0) * math.sqrt(1.0 + sz * sz) + over
    b.box([xm, y, zm], [lx, thick, lz], colour, r=[rx, 0.0, rz], collide=False, **kw)


def _rim_beam(b, axis: str, at: float, lo: float, hi: float, depth: float, t: float, colour: str) -> None:
    """The beam a glass wall ends in, following the shell over it."""
    if axis == "x":
        xs = [x for s in (-1, 1) for x in (s * v for v in SHELL_X)]
        xs = sorted(x for x in xs + [lo, hi] if lo - 1e-6 <= x <= hi + 1e-6)
        for x0, x1 in zip(xs, xs[1:]):
            if x1 - x0 < 0.05:
                continue
            ym = (shell_y(x0, at) + shell_y(x1, at)) / 2.0
            sx = (shell_y(x1, at) - shell_y(x0, at)) / (x1 - x0)
            b.box([(x0 + x1) / 2.0, ym - 0.6 - depth / 2.0, at], [(x1 - x0) * math.sqrt(1.0 + sx * sx) + 0.5, depth, t],
                  colour, r=[0.0, 0.0, math.atan(sx)], collide=False)
    else:
        for z0, z1 in zip(SHELL_Z, SHELL_Z[1:]):
            z0, z1 = max(lo, z0), min(hi, z1)
            if z1 - z0 < 0.05:
                continue
            ym = (shell_y(at, z0) + shell_y(at, z1)) / 2.0
            sz = (shell_y(at, z1) - shell_y(at, z0)) / (z1 - z0)
            b.box([at, ym - 0.6 - depth / 2.0, (z0 + z1) / 2.0], [t, depth, (z1 - z0) * math.sqrt(1.0 + sz * sz) + 0.4],
                  colour, r=[-math.atan(sz), 0.0, 0.0], collide=False)


def curtain(b, axis: str, at: float, cuts: Sequence[float], y0: float, top, doors: Sequence[Tuple[float, float]] = (),
            head: float = 9.4, rails: Sequence[float] = (), post: str = WHITE, deep: float = 1.0,
            tint: str = GLASS, beam: float = 4.0) -> None:
    """A wall of glass hung from under a shell: a post at every cut, a pane
    between them as high as the shell lets it be (``top``: a height, or how
    high the roof is along the wall), rails across it, doorways in the bays
    named in ``doors``."""
    fn = top if callable(top) else (lambda u: top)
    lo, hi = cuts[0], cuts[-1]

    def piece(a: float, c: float, ya: float, yb: float, t: float, colour: str, **kw) -> None:
        if axis == "x":
            bx(b, a, c, ya, yb, at - t / 2.0, at + t / 2.0, colour, **kw)
        else:
            bx(b, at - t / 2.0, at + t / 2.0, ya, yb, a, c, colour, **kw)

    for u in cuts:
        a, c = u - 0.35, u + 0.35
        if u == lo:
            a, c = u, u + 0.5
        elif u == hi:
            a, c = u - 0.5, u
        piece(a, c, y0, fn(u) - 1.4, deep, post)
    for a, c in zip(cuts, cuts[1:]):
        door = any(d0 <= (a + c) / 2.0 <= d1 for d0, d1 in doors)
        t1 = min(fn(a), fn((a + c) / 2.0), fn(c)) - 1.6
        base = y0 + (head if door else 0.0)
        piece(a, c, base, t1, 0.24, tint, material="glass", alpha=0.3)
        if door:
            piece(a, c, y0 + head, y0 + head + 0.8, deep + 0.4, ORANGE)
        else:
            piece(a, c, y0, y0 + 0.9, deep * 0.8, SHADE)
    for r in rails:
        piece(lo, hi, r, r + 0.5, deep * 0.62, post)
    if callable(top) and beam:
        _rim_beam(b, axis, at, lo, hi, beam, deep + 0.3, WHITE)


CASES = ["#c8502a", "#2a6a8a", "#8a5a34", "#5a3a92", "#3a7a4a", "#d8a83a", "#a02a3a", "#4a4a5a", "#d8c8a8", "#1e9a94",
         "#b8703a", "#7a2a5a"]


def stack(b, area: Rect, y: float, h: float, seed: int, metal: bool = False) -> None:
    """A wall of piled-up cases: solid, in courses that never line up, every
    one a different size and colour (they are part of the wall: you cannot
    be one of these)."""
    rng = random.Random(seed * 101 + 7)
    x0, x1, z0, z1 = area
    along_x = x1 - x0 >= z1 - z0
    lo, hi = (x0, x1) if along_x else (z0, z1)
    a0, a1 = (z0, z1) if along_x else (x0, x1)
    top = y
    course = 0
    while top < y + h - 0.6:
        ch = min(y + h - top, rng.choice((1.5, 1.8, 2.1, 1.6)))
        u = lo + (0.0 if course % 2 else 0.0)
        first = True
        while u < hi - 0.05:
            w = rng.uniform(2.4, 4.2) * (0.6 if first and course % 2 else 1.0)
            first = False
            if hi - (u + w) < 1.6:
                w = hi - u
            inset0, inset1 = rng.uniform(0.0, 0.35), rng.uniform(0.0, 0.35)
            c = rng.choice(CASES)
            if along_x:
                bx(b, u + 0.03, u + w - 0.03, top, top + ch - 0.02, a0 + inset0, a1 - inset1, c,
                   decal="airport_case" if rng.random() < 0.7 else "")
            else:
                b.box([(a0 + inset0 + a1 - inset1) / 2.0, top + ch / 2.0 - 0.01, u + w / 2.0],
                      [w - 0.06, ch - 0.02, a1 - a0 - inset0 - inset1], c,
                      r=[0.0, math.pi / 2.0 * (1 if (course + seed) % 2 else -1), 0.0],
                      decal="airport_case" if rng.random() < 0.7 else "")
            u += w
        top += ch
        course += 1
HUMP_Z = (-72.0, -20.0)


# ================================================================ dressing
def downlights(b, area: Rect, ceiling: float, step: float = 9.0, colour: str = LAMP, d: float = 2.4,
               skip: Sequence[Rect] = ()) -> None:
    """Round lamps set flush in a ceiling."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int((x1 - x0) // step)), max(1, int((z1 - z0) // step))
    for i in range(nx):
        for k in range(nz):
            x, z = x0 + (x1 - x0) * (i + 0.5) / nx, z0 + (z1 - z0) * (k + 0.5) / nz
            if any(r[0] - d < x < r[1] + d and r[2] - d < z < r[3] + d for r in skip):
                continue
            b.cyl([x, ceiling - 0.06, z], [d, 0.3, d], colour, material="neon", collide=False)


def baffles(b, area: Rect, ceiling: float, axis: str, gap: float, colours: Sequence[str], h: float = 1.0,
            skip: Sequence[Rect] = ()) -> None:
    """Fins hung edge-on under a ceiling, a colour each in turn: a low
    ceiling you look at rather than into."""
    x0, x1, z0, z1 = area
    lo, hi = (z0, z1) if axis == "x" else (x0, x1)
    n = max(1, int((hi - lo) // gap))
    for i in range(n):
        u = lo + (hi - lo) * (i + 0.5) / n
        row = rect(x0, x1, u - 0.15, u + 0.15) if axis == "x" else rect(u - 0.15, u + 0.15, z0, z1)
        for r in carve(row, list(skip)):
            if (r[1] - r[0] if axis == "x" else r[3] - r[2]) > 1.0:
                bx(b, r[0], r[1], ceiling - h, ceiling + 0.05, r[2], r[3], colours[i % len(colours)], collide=False)


def column(b, x: float, z: float, y0: float, y1: float, d: float = 2.4, colour: str = WHITE, foot: str = ORANGE) -> None:
    """A round pier with a coloured foot and a flared head."""
    b.cyl([x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour)
    b.cyl([x, y0 + 0.4, z], [d + 0.5, 0.8, d + 0.5], foot)
    for i, w in enumerate((1.4, 3.2)):
        b.cyl([x, y1 - 1.2 + 0.6 * i + 0.3, z], [d + w, 0.6, d + w], colour, collide=False)


def poster(b, x: float, y: float, z: float, facing: str, decal: str, w: float = 4.4, h: float = 6.0,
           frame: str = WHITE) -> None:
    """A framed poster flat on a wall."""
    flat(b, x, y, z, w + 0.5, h + 0.5, frame, "", facing, 0.12, collide=False)
    out = {"z+": (0.0, 0.12), "z-": (0.0, -0.12), "x+": (0.12, 0.0), "x-": (-0.12, 0.0)}[facing]
    flat(b, x + out[0], y, z + out[1], w, h, "#ffffff", decal, facing, 0.06, collide=False)


def sign(b, x: float, y: float, z: float, facing: str, text: str, w: float, h: float, back: str = ORANGE,
         ink: str = "#ffffff", depth: float = 0.35) -> None:
    """A lit sign on the wall behind it."""
    flat(b, x, y, z, w, h, back, sign_decal(text, back, ink, w / h), facing, depth, collide=y < 0)


def hung(b, x: float, z: float, ceiling: float, drop: float, facing: str, text: str, w: float, h: float,
         back: str = YELLOW, ink: str = DARK) -> None:
    """A sign on two rods from the ceiling, printed on both faces."""
    along_x = facing in ("z+", "z-")
    y = ceiling - drop - h / 2.0
    for s in (-1, 1):
        px, pz = (x + s * (w / 2.0 - 0.6), z) if along_x else (x, z + s * (w / 2.0 - 0.6))
        b.box([px, ceiling - drop / 2.0, pz], [0.14, drop, 0.14], STEEL, collide=False)
    pair = ("z+", "z-") if along_x else ("x+", "x-")
    for f in pair:
        flat(b, x, y, z, w, h, back, sign_decal(text, back, ink, w / h), f, 0.2, collide=False)


def flap(ch: str) -> str:
    """One letter as the departures board has it (airport_board's rig draws
    the same ones), so a number on a wall costs no picture of its own."""
    return sign_decal(ch, "#20222a", "#fff3cf", 0.6)


def lettering(b, x: float, y: float, z: float, parts: Sequence[str], h: float, back: str, ink: str, facing: str,
              wide: float = 0.0) -> None:
    """A long name in stretched capitals, three or so letters to a board,
    its boards butted together and centred on the point."""
    runs = [wide or len(p) * h * 1.18 for p in parts]
    at = -sum(runs) / 2.0
    dx, dz = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    for p, run in zip(parts, runs):
        u = at + run / 2.0
        flat(b, x + dx * u, y, z + dz * u, run - 0.06, h, back, sign_decal(p, back, ink, run / h), facing, 0.14, collide=False)
        at += run


def grow2(r: Rect, by: float) -> Rect:
    return (r[0] - by, r[1] + by, r[2] - by, r[3] + by)


# ================================================================ landside
def palm_tree(b, x: float, z: float, y: float, h: float = 15.0, seed: int = 0) -> None:
    """A tall palm: a ringed trunk (solid) and seven fronds of two boxes,
    drooping."""
    rng = random.Random(seed * 31 + int(x * 7 + z))
    b.box([x, y + h / 2.0, z], [1.2, h, 1.2], "#a87a4a")
    for i in range(3):
        b.box([x, y + h * (0.2 + 0.28 * i), z], [1.5, 0.5, 1.5], "#8a5f38", collide=False)
    turn = rng.uniform(0.0, 0.8)
    for k in range(7):
        a = turn + k * math.tau / 7.0
        c = "#3f9a48" if k % 2 else "#55b45a"
        px, py, pz = x, y + h, z
        for j, (length, droop, w) in enumerate(((3.8, -0.3, 1.5), (4.0, 0.5, 1.3))):
            dx, dz = math.sin(a) * math.cos(droop), math.cos(a) * math.cos(droop)
            cx, cy, cz = px + dx * length / 2.0, py - math.sin(droop) * length / 2.0, pz + dz * length / 2.0
            b.box([cx, cy, cz], [w, 0.24, length + 0.2], c, r=[droop, a, 0.0], collide=False)
            px, py, pz = px + dx * length, py - math.sin(droop) * length, pz + dz * length
    b.box([x, y + h + 0.1, z], [1.5, 0.8, 1.5], "#7a4a2a")
