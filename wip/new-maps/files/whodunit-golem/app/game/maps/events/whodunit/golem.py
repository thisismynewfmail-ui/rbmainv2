"""Golem Lane -- the alchemists' quarter of Prague on a snowy evening in 1590:
six levels of crooked lanes from the frozen mill race up to the castle, and a
clay giant asleep in the library's attic.

Layout (north is -z, and uphill; the number is the floor's height)::

    z -72 .. -50  THE CASTLE (35): the castle garden, the Observatory (its deck
                  at 49), the Royal Cabinet of Curiosities, the forecourt.
    z -50 .. -36  ALCHEMISTS' ROW (25): eight tiny painted houses -- the Gold
                  Maker's, the Potion Brewer's, the Coffee Alchemist's and the
                  Maker's can be gone into -- and over their back rooms the Long
                  Gallery (35), the castle's old rampart walk.
    z -36 .. -26  the lane of the Row itself.
    z -26 ..  -2  two old houses with a walk hidden between their roofs (37),
                  the OLD LIBRARY (15, 25; the Golem's Attic at 37), the golem's
                  own stair up the outside of it, the CLOCKMAKER'S three floors
                  in the clock tower (15, 25, 37; the bell loft at 50), and the
                  cliff steps over the race.
    z  -2 ..  32  CLOCK SQUARE (15), its arcade (W) and the bridge tower (E).
    z  32 ..  50  the inn AT THE TWO SUNS, the Broad Steps, the PUPPET THEATRE,
                  the APOTHECARY: each house a floor on the square (15) and one
                  on the Lower Lane (5).
    z  50 ..  72  the LOWER LANE (5) and the belvedere over the lower town.
    x -80 .. -64  the Crooked Lane, zigzag from 5 up to 25 (and the castle).
    x  34 ..  50  the MILL RACE, frozen (0), from its frozen fall (z -42) down
                  under the Stone Bridge (15 .. 17).
    x  50 ..  80  the far bank (15): the linden yard, the GLASSBLOWER'S, the
                  castle steps (15 .. 35); the MILL and its yard (5).
    under the square (0, twelve high): the Great Laboratory, the crystal
                  grotto, the clay pit the golem came out of (its hollow is
                  still there), the culvert out onto the ice.  Ways down: the
                  inn's cellar, the apothecary's still room, a bookcase in the
                  library, the ice.

The twist is the golem: the great bell tolls, the word on its brow lights,
and it gets up and walks the lanes (rules: area_rules/whodunit/golem.py; its
way is the ``walk`` marks laid here).  It never hurts anybody.  Whoever runs
near it is picked up and set down at the well.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, ground, sign_decal, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import stamp
from ..prop_panic.rooms import covering, tiled
from .common import Walls, ceiling, flight_rail, paint_room, rail, rig, room, stair, wall_pic

Rect = Tuple[float, float, float, float]

HALF = (80.0, 72.0)
SKY = {"top": "#25336e", "horizon": "#c8909c", "sun": [-0.52, 0.36, 0.52], "clouds": 0.34, "tint": "#ffd0b8"}
AMBIENT = "#8288b8"
GROUND = "#5c6480"
FOG = 780.0

# ------------------------------------------------------------------ palette
SNOW = "#dbe6f6"
SNOW_BLUE = "#b4c6e4"
COBBLE = "#79809a"
COBBLE_DARK = "#5f6680"
STONE = "#b8a88e"           # the pale stone of towers and trims
STONE_DARK = "#8a7f78"
ROCK = "#5a5f78"
ROCK_DARK = "#474c64"
CREAM = "#f4e6c2"
OCHRE = "#eaa83c"
ROSE = "#e2705e"
MINT = "#72c09c"
SKYBLUE = "#5f9ad6"
LILAC = "#a486cc"
BRICKRED = "#c2543a"
TEAL = "#2c8f90"
LEMON = "#f0ce58"
PLUM = "#7c4a7c"
TILE = "#b9442e"
TILE_DARK = "#93352a"
SLATE = "#46567a"
VERDI = "#4fae92"           # old copper
TIMBER = "#4c2f20"
OAK = "#7c5232"
OAK_LIGHT = "#a87848"
PINE = "#c49a62"
IRON = "#2b2d3a"
BRASS = "#d8a83a"
GOLD = "#f4c430"
COPPER = "#cc7440"
HONEY = "#ffb648"
EMBER = "#ff7a2a"
TERRA = "#b8603e"
CLAY = "#a8674a"
CLAY_DARK = "#80492f"
ICE = "#a4d8f4"
CHERRY = "#c02c3c"
EMERALD = "#2fbf71"
RUBY = "#e0304e"
SAPPHIRE = "#3a70e8"
AMETHYST = "#a04ae0"

# ------------------------------------------------------------------- levels
ICE_Y, LOW, SQ, ROW, CAS, HIGH, STAR, BELL = 0.0, 5.0, 15.0, 25.0, 35.0, 37.0, 49.0, 50.0
VAULT = 12.2                # the tunnels' ceiling (their floor is 0)
T, P = 1.0, 0.6             # an outside wall, a partition
H = P / 2.0
DOOR = 7.8

# --------------------------------------------------------------------- plan
RACE = (34.0, 50.0, -42.0, 88.0)
PIT = (50.0, 54.0, 34.0, 54.0)                    # the wheel's own bay of the race
# under the hill (x0, x1, z0, z1)
U_LAB = (-26.0, 6.0, 0.0, 26.0)
U_GROT = (-58.0, -36.0, 0.0, 22.0)
U_CLAY = (-41.0, -16.0, -25.0, -1.0)
U_WEST = (-36.0, -26.0, 8.0, 16.0)
U_NORTH = (-24.0, -16.0, -1.0, 0.0)
U_CULV = (6.0, 34.0, 0.6, 8.6)
U_INN = (-58.0, -52.0, 22.0, 33.0)
U_APO = (14.0, 20.0, 8.6, 33.0)
UNDER = [U_LAB, U_GROT, U_CLAY, U_WEST, U_NORTH, U_CULV, U_INN, U_APO]
# open right up through the hill: over the secret stair, the two cellar
# stairs, and the grating in the square over the Great Laboratory
SH_SECRET = (-41.0, -35.0, -23.0, -8.6)
SH_INN = (-58.0, -52.0, 33.0, 41.5)
SH_APO = (14.0, 20.0, 33.0, 41.5)
SH_GRATE = (-14.0, -10.0, 21.0, 25.0)
SHAFTS = [SH_SECRET, SH_INN, SH_APO, SH_GRATE]
# the houses
INN = (-60.0, -22.0, 32.0, 50.0)
STEPS = (-22.0, -10.0, 33.0, 48.0)                # the Broad Steps: x0, x1, top z, foot z
THEATRE = (-10.0, 12.0, 32.0, 50.0)
APOTHECARY = (12.0, 32.0, 32.0, 50.0)
LIBRARY = (-42.0, -10.0, -26.0, -2.0)
GSTAIR = (-10.0, -2.0, -24.0, -4.0)               # the golem's stair, square to Row: x0, x1, top z, foot z
GUP = (-18.0, -10.0, -24.0, -10.0)                # and Row to attic: x0, x1, foot z, top z
CLOCK = (-2.0, 28.0, -26.0, -2.0)
TOWER = (-2.0, 16.0, -20.0, -2.0)                 # the part of it that is the tower
CLIFF = (28.0, 34.0, -22.0, -4.0)                 # the cliff steps
LOTS = [-64.0, -52.0, -41.0, -30.0, -19.0, -8.0, 3.0, 15.0, 28.0]      # the Row's houses, wall to wall
ROW_Z = (-50.0, -36.0)
GAL = (-64.0, 28.0, -50.0, -42.0)                 # the Long Gallery
FALLS = (30.0, 50.0, -50.0, -42.0)                # the stair over the frozen fall, 25 (W) to 35 (E)
GARDEN = (-80.0, -34.0, -72.0, -50.0)
STARS = (-34.0, -10.0, -72.0, -50.0)
CABINET = (-10.0, 40.0, -72.0, -50.0)
FORECOURT = (40.0, 80.0, -72.0, -42.0)
CSTEPS = (51.0, 61.0, -42.0, -8.0)                # the castle steps
GLASSW = (60.0, 80.0, -8.0, 14.0)
MILL = (54.0, 80.0, 30.0, 54.0)
BRIDGE = (34.0, 50.0, 9.0, 21.0)
GATE = (23.0, 34.0, 6.0, 24.0)                    # the bridge tower
WELL = (3.0, 20.0)                                # the well in the square (x, z)

TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


# ============================================================ a small kit
def on(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: float, d: float, colour: str,
       proud: float = 0.0, solid: bool = False, **kw: Any) -> Dict[str, Any]:
    """Something fixed flat to a wall face: ``side`` is the way the face looks,
    ``at`` its plane, ``u`` along it, ``y`` up; its back stands ``proud`` of
    the face and its front (where a decal goes) looks out."""
    ox, oz = OUT[side]
    k = at + (ox + oz) * (proud + d / 2.0)
    return b.box([k, y, u] if ox else [u, y, k], [w, h, d], colour, r=[0.0, TURN[side], 0.0],
                 collide=solid, **kw)


def panels(b: ArenaArea, side: str, at: float, u0: float, u1: float, y0: float, y1: float, colour: str,
           decal: str, size: float = 8.0, holes: Sequence[Rect] = (), d: float = 0.06, high: float = 0.0,
           **kw: Any) -> None:
    """A wall face dressed in squares of about ``size`` (stone courses, brick,
    timber framing), round ``holes`` (u0, u1, y0, y1)."""
    for a, c, ya, yc in carve((u0, u1, y0, y1), list(holes)):
        nx = max(1, int(round((c - a) / size)))
        ny = max(1, int(round((yc - ya) / (high or size))))
        for i in range(nx):
            for j in range(ny):
                w, h = (c - a) / nx, (yc - ya) / ny
                on(b, side, at, a + (i + 0.5) * w, ya + (j + 0.5) * h, w, h, d, colour, decal=decal, **kw)


def snow(b: ArenaArea, r: Rect, y: float, t: float = 0.3, colour: str = SNOW, solid: bool = False,
         studs: bool = True) -> None:
    """Snow lying on something whose top is ``y``."""
    x0, x1, z0, z1 = r
    b.box([(x0 + x1) / 2.0, y + t / 2.0, (z0 + z1) / 2.0], [x1 - x0, t, z1 - z0], colour, collide=solid,
          studs=studs)


def flat(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, decal: str, yaw: float = 0.0,
         glow: bool = False, colour: str = "#ffffff") -> None:
    """A picture lying on the floor with clear edges: a pool of lamplight, a
    drift's ragged rim, a track of footprints."""
    part = b.box([x, y + 0.06, z], [w, 0.02, d], colour, r=[0.0, yaw + 0.012, 0.0], collide=False, alpha=-1.0,
                 decal=decal, material="neon" if glow else "")
    part["dw"] = 1


def pool(b: ArenaArea, x: float, z: float, y: float, r: float = 7.0, decal: str = "gol_glow") -> None:
    """Lamplight on the snow."""
    flat(b, x, z, y, r * 2.0, r * 2.0, decal, glow=True)


def drift(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, h: float = 0.36) -> None:
    """A snowdrift: three low heaps, each its own height."""
    k = (int(abs(x) * 13 + abs(z) * 7) % 5) * 0.012
    h = min(h, 0.34)
    b.box([x, y + h / 2.0 + k, z], [w, h + 2 * k, d], SNOW, collide=False, studs=True)
    b.box([x + w * 0.16, y + h * 0.31 + k, z + d * 0.1], [w * 0.92, h * 0.62 + 2 * k, d * 1.5], SNOW, collide=False)
    b.box([x - w * 0.12, y + h * 0.18 + k, z - d * 0.06], [w * 1.24, h * 0.36 + 2 * k, d * 1.9], SNOW_BLUE,
          collide=False)


def climb(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
          colour: str, fill: float, rise: float = 1.25, snowy: bool = False, mark: bool = True,
          offs: Tuple[float, float] = (1.9, 1.9), side: float = 0.0) -> None:
    """A straight stair from its foot at ``near`` (y0) up to its head at
    ``far`` (y1), solid down to ``fill``; ``snowy`` leaves snow along both
    sides of the treads.  Its two ends are marked for the bots."""
    flight(b, axis, near, far, lo, hi, y0, y1, colour, fill=fill, rise=rise)
    steps = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    run = (far - near) / steps
    if snowy:
        for i in range(steps):
            top = y0 + (y1 - y0) * (i + 1) / steps
            m = near + run * (i + 0.5)
            for k, (a, w) in enumerate(((lo, 1.5 - (i % 3) * 0.3), (hi, -1.2 - (i % 2) * 0.5))):
                c = a + w / 2.0
                p, s = ([m, top + 0.1, c], [abs(run) - 0.06, 0.2, abs(w)]) if axis == "x" else \
                    ([c, top + 0.1, m], [abs(w), 0.2, abs(run) - 0.06])
                b.box(p, s, SNOW, collide=False)
    if mark:
        d = 1.0 if far > near else -1.0
        mid = (lo + hi) / 2.0 + side
        low, high = near - d * offs[0], far + d * offs[1]
        if axis == "x":
            stair(b, (low, y0, mid), (high, y1, mid))
        else:
            stair(b, (mid, y0, low), (mid, y1, high))


def treads(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float,
           colour: str, rise: float = 1.2, thick: float = 1.5) -> None:
    """An open stair: its treads hang on the wall, nothing under them."""
    steps = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    run = (far - near) / steps
    for i in range(steps):
        top = y0 + (y1 - y0) * (i + 1) / steps
        t = min(thick, top - y0)
        m = near + run * (i + 0.5)
        if axis == "x":
            b.box([m, top - t / 2.0, (lo + hi) / 2.0], [abs(run), t, hi - lo], colour)
        else:
            b.box([(lo + hi) / 2.0, top - t / 2.0, m], [hi - lo, t, abs(run)], colour)
    d = 1.0 if far > near else -1.0
    mid = (lo + hi) / 2.0
    if axis == "x":
        stair(b, (near - d * 1.9, y0, mid), (far + d * 1.9, y1, mid))
    else:
        stair(b, (mid, y0, near - d * 1.9), (mid, y1, far + d * 1.9))


def parapet(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = STONE,
            height: float = 3.2, t: float = 1.0, cap: str = "", snowy: bool = True, piers: float = 0.0) -> None:
    """A low stone wall along the edge of a drop, a course of coping on it no
    wider than it is, snow on the coping and (every ``piers``) a pier."""
    if hi - lo < 0.1:
        return
    mid, span = (lo + hi) / 2.0, hi - lo

    def bar(c: float, w: float, y0: float, h: float, depth: float, col: str, solid: bool = True) -> None:
        if axis == "x":
            b.box([c, y0 + h / 2.0, at], [w, h, depth], col, collide=solid)
        else:
            b.box([at, y0 + h / 2.0, c], [depth, h, w], col, collide=solid)
    bar(mid, span, y, height - 0.4, t, colour)
    bar(mid, span, y + height - 0.4, 0.4, t, cap or STONE_DARK)
    if snowy:
        bar(mid, span - 0.2, y + height, 0.26, t - 0.12, SNOW, False)
    if piers:
        n = max(1, int(round(span / piers)))
        for k in range(n + 1):
            c = lo + 0.8 + (span - 1.6) * k / n
            bar(c, 1.5, y + height + 0.02, 0.8, t - 0.04, colour)
            bar(c, 1.6, y + height + 0.82, 0.3, t, STONE_DARK)
            bar(c, 1.4, y + height + 1.12, 0.3, t - 0.1, SNOW, False)


# ---------------------------------------------------------------- windows
PANES = ["gol_pane", "gol_pane", "gol_pane_cat", "gol_pane", "gol_pane_man", "gol_pane"]


def lit(b: ArenaArea, side: str, at: float, u: float, y: float, w: float = 2.4, h: float = 3.6,
        trim: str = CREAM, pane: str = "", dark: bool = False, shutters: str = "", low: bool = False,
        flowers: bool = False) -> None:
    """A window in a wall nobody goes behind: its frame, leaded panes with the
    evening's lamps behind them (or ``dark``), a hood over it and a sill under
    it with snow along it.  ``low``: beside a lane, so nothing stands out."""
    pane = pane or PANES[int(abs(u) * 3 + abs(y) * 5 + abs(at)) % len(PANES)]
    glass = ("#33456e", "gol_frost", "") if dark else (HONEY, pane, "neon")
    if low:
        on(b, side, at, u, y, w + 0.7, h + 0.7, 0.05, trim)
        on(b, side, at, u, y, w, h, 0.05, glass[0], proud=0.045, decal=glass[1], material=glass[2])
        return
    on(b, side, at, u, y, w + 0.8, h + 0.8, 0.26, trim)
    on(b, side, at, u, y, w, h, 0.1, glass[0], proud=0.22, decal=glass[1], material=glass[2])
    on(b, side, at, u, y + h / 2.0 + 0.63, w + 1.5, 0.46, 0.7, trim)
    on(b, side, at, u, y - h / 2.0 - 0.46, w + 1.3, 0.3, 0.66, SNOW)
    if shutters:
        for s in (-1, 1):
            on(b, side, at, u + s * (w * 0.75 + 0.5), y, w / 2.0, h, 0.16, shutters, decal="gol_shutter")


def shut_door(b: ArenaArea, side: str, at: float, u: float, y: float, colour: str, trim: str = STONE,
              w: float = 3.6, h: float = 6.8, lamp: bool = True, glyph: str = "") -> None:
    """A front door that stays shut: a stone surround, the leaf, a lantern
    over it (and its light on the snow) and a house sign."""
    on(b, side, at, u, y + h / 2.0 + 0.3, w + 1.5, h + 0.9, 0.08, trim)
    on(b, side, at, u, y + h / 2.0 + 0.02, w, h, 0.05, colour, proud=0.075, decal="gol_door")
    hood = 0.8 if lamp else 0.16
    on(b, side, at, u, y + h + 1.0, w + 2.2, 0.5, hood, trim)
    on(b, side, at, u, y + h + 1.33, w + 2.0, 0.2, hood - 0.06, SNOW)
    if glyph:
        on(b, side, at, u, y + h + 2.9, 2.8, 2.8, 0.3, STONE)
        on(b, side, at, u, y + h + 2.9, 2.4, 2.4, 0.06, CREAM, proud=0.3, decal=glyph)
    ox, oz = OUT[side]
    if lamp:
        k = at + (ox + oz) * 2.4
        pool(b, *((k, u) if ox else (u, k)), y, 4.6)


# ------------------------------------------------------------------ roofs
def pitch(b: ArenaArea, r: Rect, y: float, rise: float, axis: str, colour: str = TILE, over: float = 0.8,
          ends: Sequence[int] = (-1, 1), gable: str = "", tier: float = 2.6, seg: float = 9.0,
          cap: bool = True, walls: bool = True) -> None:
    """A steep roof over ``r`` with its eaves at ``y`` and its ridge ``rise``
    higher, along ``axis``: snowy tiles on both slopes, a cap of snow at the
    ridge, plaster in the gables at ``ends``.  What it is to a body (or a
    bullet) is the stack of tiers inside it."""
    x0, x1, z0, z1 = r
    lo, hi = (x0, x1) if axis == "x" else (z0, z1)
    a0, a1 = (z0, z1) if axis == "x" else (x0, x1)
    mid, half = (a0 + a1) / 2.0, (a1 - a0) / 2.0

    def put(t: str, along: float, across: float, yc: float, length: float, h: float, depth: float, yaw: float,
            c: str, **kw: Any) -> None:
        p = [along, yc, across] if axis == "x" else [across, yc, along]
        b.add(t, p, [length, h, depth], c, r=[0.0, yaw, 0.0], **kw)
    n = max(2, int(math.ceil(rise / tier)))
    for i in range(n):
        w = half * (1.0 - (i + 1.0) / n) + 0.02
        if w < 0.3:
            continue
        ya, yb = y + rise * i / n, y + rise * (i + 1) / n
        if axis == "x":
            b.box([(lo + hi) / 2.0, (ya + yb) / 2.0, mid], [hi - lo, yb - ya, 2 * w], colour)
        else:
            b.box([mid, (ya + yb) / 2.0, (lo + hi) / 2.0], [2 * w, yb - ya, hi - lo], colour)
    big = rise * (half + over) / half
    base = y - (big - rise)
    run = half + over
    la, lb = lo - (over if -1 in ends else 0.0), hi + (over if 1 in ends else 0.0)
    k = max(1, int(round((lb - la) / seg)))
    turns = (0.0, math.pi) if axis == "x" else (math.pi / 2.0, -math.pi / 2.0)
    for s, yaw in zip((1.0, -1.0), turns):
        for i in range(k):
            c = la + (lb - la) * (i + 0.5) / k
            put("wedge", c, mid + s * run / 2.0, base + big / 2.0, (lb - la) / k, big, run, yaw, colour,
                collide=False, decal="gol_tiles" if (i + int(s > 0)) % 2 else "gol_tiles2")
        if cap:
            f = 0.30
            put("wedge", (la + lb) / 2.0, mid + s * run * f / 2.0, y + rise - big * f / 2.0 + 0.36, lb - la + 0.1,
                big * f, run * f, yaw, SNOW, collide=False)
    if gable and walls:
        for e in ends:
            at = (lo if e < 0 else hi) + e * 0.12
            for s, yaw in zip((1.0, -1.0), turns):
                put("wedge", at, mid + s * half / 2.0, y + rise / 2.0 - 0.25, 0.3, rise - 0.3, half, yaw, gable,
                    collide=False)


def stepped(b: ArenaArea, side: str, at: float, u0: float, u1: float, y: float, rise: float, colour: str,
            trim: str = CREAM, n: int = 4, t: float = 1.0, eye: str = "gol_pane", finial: str = GOLD) -> None:
    """A stepped gable standing on a front: tiers each narrower than the last,
    white copings with snow on them, a round window and a finial."""
    ox, oz = OUT[side]
    mid, half = (u0 + u1) / 2.0, (u1 - u0) / 2.0
    k = at + (ox + oz) * (0.25 - t / 2.0)
    for i in range(n):
        w = 2.0 * half * (1.0 - i / float(n))
        ya, yb = y + rise * i / n, y + rise * (i + 1) / n
        c = [k, (ya + yb) / 2.0, mid] if ox else [mid, (ya + yb) / 2.0, k]
        b.box(c, [t, yb - ya, w] if ox else [w, yb - ya, t], colour)
        # the coping shows on the two shoulders the next tier leaves
        nw = 2.0 * half * (1.0 - (i + 1.0) / n) if i < n - 1 else 0.0
        for s in ((-1, 1) if nw else (0,)):
            cw = (w - nw) / 2.0 if nw else w
            cu = mid + s * (nw / 2.0 + cw / 2.0)
            for dy, h, extra, col in ((0.15, 0.3, 0.3, trim), (0.42, 0.24, 0.16, SNOW)):
                p = [k, yb + dy, cu] if ox else [cu, yb + dy, k]
                b.box(p, [t + extra, h, cw - 0.02] if ox else [cw - 0.02, h, t + extra], col, collide=col == trim)
    if eye:
        on(b, side, at + (ox + oz) * 0.25, mid, y + rise * 0.36, 3.0, 3.0, 0.16, trim)
        on(b, side, at + (ox + oz) * 0.25, mid, y + rise * 0.36, 2.3, 2.3, 0.08, HONEY, proud=0.16, decal=eye,
           material="neon")
    if finial:
        p = [k, y + rise + 1.3, mid] if ox else [mid, y + rise + 1.3, k]
        b.box(p, [0.36, 2.2, 0.36], finial, material="metal")
        b.sphere([p[0], p[1] + 1.4, p[2]], [0.9, 0.9, 0.9], finial, collide=False, material="metal")


SMOKES: List[Tuple[float, float, float]] = []


def chimney(b: ArenaArea, x: float, z: float, y: float, h: float, colour: str = BRICKRED, smoke: bool = True,
            w: float = 1.8) -> None:
    b.box([x, y + h / 2.0, z], [w, h, w], colour, decal="gol_bricks")["dw"] = 1
    b.box([x, y + h + 0.2, z], [w + 0.5, 0.4, w + 0.5], STONE_DARK)
    b.box([x + 0.15, y + h + 0.52, z], [w * 0.8, 0.24, w + 0.3], SNOW, collide=False)
    b.cyl([x, y + h + 0.9, z], [0.8, 1.0, 0.8], BRICKRED)
    if smoke:
        SMOKES.append((x, y + h + 1.6, z))


def dormer(b: ArenaArea, side: str, at: float, u: float, y: float, colour: str, roof: str = TILE, w: float = 3.0,
           h: float = 3.0, d: float = 4.0, dark: bool = False) -> None:
    """A little gabled window standing out of a roof slope: ``at`` is the
    plane its face stands on."""
    ox, oz = OUT[side]
    k = at - (ox + oz) * d / 2.0
    b.box([k, y + h / 2.0, u] if ox else [u, y + h / 2.0, k], [d, h, w] if ox else [w, h, d], colour)
    on(b, side, at, u, y + h / 2.0 + 0.1, w - 0.6, h - 0.7, 0.12, CREAM)
    on(b, side, at, u, y + h / 2.0 + 0.1, w - 1.1, h - 1.2, 0.08, "#33456e" if dark else HONEY, proud=0.1,
       decal="gol_frost" if dark else "gol_pane", material="" if dark else "neon")
    half = w / 2.0 + 0.4
    kk = k + (ox + oz) * 0.3
    for s in (1.0, -1.0):
        yaw = {("z", 1.0): math.pi / 2.0, ("z", -1.0): -math.pi / 2.0, ("x", 1.0): 0.0, ("x", -1.0): math.pi}[
            ("x" if ox else "z", s)]
        p = [kk, y + h + 0.75, u + s * half / 2.0] if ox else [u + s * half / 2.0, y + h + 0.75, kk]
        b.wedge(p, [d + 0.6, 1.7, half], roof, r=[0.0, yaw, 0.0], collide=False)
        p2 = list(p)
        p2[1] += 0.34
        b.wedge(p2, [d + 0.5, 1.5, half * 0.9], SNOW, r=[0.0, yaw, 0.0], collide=False)


# ================================================================ the hill
def clip(a: Rect, c: Rect) -> Optional[Rect]:
    x0, x1, z0, z1 = max(a[0], c[0]), min(a[1], c[1]), max(a[2], c[2]), min(a[3], c[3])
    return (x0, x1, z0, z1) if x1 - x0 > 1e-6 and z1 - z0 > 1e-6 else None


def hill(b: ArenaArea, r: Rect, top: float, colour: str = ROCK, base: float = 0.0, studs: bool = False) -> None:
    """A step of the hill, solid from ``base`` up to ``top``, hollow where the
    laboratories are and open where a shaft goes down through it."""
    for x0, x1, z0, z1 in carve(r, UNDER + SHAFTS) if base < VAULT else [r]:
        b.box([(x0 + x1) / 2.0, (base + top) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - base, z1 - z0], colour,
              studs=studs)
    if top <= VAULT or base >= VAULT:
        return
    for u in UNDER:
        inside = clip(u, r)
        for piece in carve(inside, SHAFTS) if inside else ():
            slab(b, piece, top, top - VAULT, colour, studs=studs)


def crooked(b: ArenaArea) -> None:
    """The Crooked Lane's own ground: landings and the solid steps' sides are
    laid here; the stairs are in _stairs."""
    for z0, z1, top in ((34.0, 42.0, 10.0), (6.0, 26.0, SQ), (-10.0, -2.0, 20.0), (-36.0, -18.0, ROW)):
        hill(b, (-80.0, -64.0, z0, z1), top, COBBLE_DARK, studs=True)
    # beside each flight, the ground its little house stands on
    for x0, x1, z0, z1, top in ((-80.0, -74.0, 42.0, 50.0, LOW), (-66.0, -64.0, 42.0, 50.0, 10.0),
                                (-80.0, -78.0, 26.0, 34.0, SQ), (-70.0, -64.0, 26.0, 34.0, 10.0),
                                (-80.0, -74.0, -2.0, 6.0, SQ), (-66.0, -64.0, -2.0, 6.0, 20.0),
                                (-80.0, -78.0, -18.0, -10.0, ROW), (-70.0, -64.0, -18.0, -10.0, 20.0)):
        hill(b, (x0, x1, z0, z1), top, COBBLE_DARK, studs=True)


def _hill(b: ArenaArea) -> None:
    # ---- the race: its bed, the black water, and the ice you can walk on
    for r in (RACE, PIT):
        x0, x1, z0, z1 = r
        slab(b, r, -5.0, 1.0, "#22304e")
        b.box([(x0 + x1) / 2.0, -0.35, (z0 + z1) / 2.0], [x1 - x0, 0.7, z1 - z0], ICE, material="glass", alpha=0.62)
    # ---- the steps of the hill, from the lower town up
    hill(b, (-80.0, 26.0, 50.0, 72.0), LOW, COBBLE_DARK, studs=True)
    hill(b, (26.0, 34.0, 50.0, 53.0), LOW, COBBLE_DARK, studs=True)       # beside the quay steps
    hill(b, (26.0, 34.0, 61.0, 72.0), LOW, COBBLE_DARK, studs=True)
    hill(b, (-64.0, 34.0, 32.0, 50.0), LOW, COBBLE_DARK, studs=True)
    crooked(b)
    hill(b, (-64.0, 34.0, -26.0, 32.0), SQ, ROCK)
    hill(b, (-64.0, 30.0, -50.0, -26.0), ROW, ROCK)
    hill(b, (30.0, 34.0, -42.0, -26.0), ROW, ROCK)
    # the castle's rock, its margin included, and the forecourt over the race's head
    hill(b, (-80.0, 80.0, -88.0, -50.0), CAS, ROCK)
    hill(b, (50.0, 80.0, -50.0, -42.0), CAS, ROCK)
    # the far bank
    hill(b, (50.0, 80.0, -8.0, 30.0), SQ, ROCK)
    hill(b, (50.0, 54.0, 30.0, 34.0), SQ, ROCK)
    hill(b, (54.0, 80.0, 30.0, 54.0), LOW, COBBLE_DARK, studs=True)
    hill(b, (58.0, 80.0, 54.0, 72.0), LOW, COBBLE_DARK, studs=True)
    hill(b, (50.0, 58.0, 54.0, 56.0), LOW, COBBLE_DARK, studs=True)
    hill(b, (50.0, 58.0, 64.0, 72.0), LOW, COBBLE_DARK, studs=True)
    # beside the castle steps, the ground their houses stand on, step by step
    for z0, z1, top in ((-19.0, -8.0, 22.0), (-31.0, -19.0, 29.0), (-42.0, -31.0, CAS)):
        hill(b, (62.6, 80.0, z0, z1), top, ROCK)
    hill(b, (61.0, 62.6, -42.0, -8.0), SQ, ROCK)


def _stairs(b: ArenaArea) -> None:
    """Every way up out of doors."""
    # ---- the Crooked Lane
    climb(b, "z", 50.0, 42.0, -74.0, -66.0, LOW, 10.0, STONE_DARK, 0.0, snowy=True)
    climb(b, "z", 34.0, 26.0, -78.0, -70.0, 10.0, SQ, STONE_DARK, 0.0, snowy=True)
    climb(b, "z", 6.0, -2.0, -74.0, -66.0, SQ, 20.0, STONE_DARK, 0.0, snowy=True)
    climb(b, "z", -10.0, -18.0, -78.0, -70.0, 20.0, ROW, STONE_DARK, 0.0, snowy=True)
    climb(b, "z", -36.0, -50.0, -77.0, -67.0, ROW, CAS, STONE, 0.0, snowy=True)
    for x0, x1 in ((-80.0, -77.0), (-67.0, -64.0)):
        hill(b, (x0, x1, -50.0, -36.0), ROW, ROCK)
    # ---- the Broad Steps, down to the Lower Lane
    climb(b, "z", STEPS[3], STEPS[2], STEPS[0], STEPS[1], LOW, SQ, STONE, LOW, rise=1.0, snowy=True)
    hill(b, (STEPS[0], STEPS[1], 32.0, STEPS[2]), SQ, STONE, base=LOW)
    # ---- the golem's own stairs: square to Row, Row to attic
    climb(b, "z", GSTAIR[3], GSTAIR[2], GSTAIR[0], GSTAIR[1], SQ, ROW, STONE, SQ, rise=1.0, snowy=True)
    hill(b, (GSTAIR[0], GSTAIR[1], -26.0, GSTAIR[2]), ROW, STONE, base=SQ)
    climb(b, "z", GUP[2], GUP[3], GUP[0], GUP[1], ROW, HIGH, STONE, ROW, rise=1.2, snowy=True)
    # ---- the cliff steps, over the race
    climb(b, "z", CLIFF[3], CLIFF[2], CLIFF[0], CLIFF[1] - 1.0, SQ, ROW, STONE_DARK, SQ, rise=1.0, snowy=True)
    hill(b, (CLIFF[0], CLIFF[1], -26.0, CLIFF[2]), ROW, STONE_DARK, base=SQ)
    # ---- over the frozen fall, up to the forecourt
    climb(b, "x", 33.0, 49.0, FALLS[2], FALLS[3], ROW, CAS, STONE, 0.0, rise=1.0, snowy=True)
    hill(b, (30.0, 33.0, FALLS[2], FALLS[3]), ROW, STONE)
    hill(b, (49.0, 50.0, FALLS[2], FALLS[3]), CAS, STONE)
    # ---- the castle steps, in three flights
    x0, x1 = CSTEPS[0], CSTEPS[1]
    flights = ((-8.0, -17.1, SQ, 22.0), (-20.1, -29.2, 22.0, 29.0), (-32.2, -42.0, 29.0, CAS))
    for near, far, y0, y1 in flights:
        climb(b, "z", near, far, x0, x1, y0, y1, STONE, 0.0, rise=1.0, snowy=True, mark=False)
    hill(b, (x0, x1, -20.1, -17.1), 22.0, STONE)
    hill(b, (x0, x1, -32.2, -29.2), 29.0, STONE)
    hill(b, (50.0, 51.0, -42.0, -8.0), SQ, ROCK)
    stair(b, (56.0, SQ, -6.0), (56.0, CAS, -44.0))
    # ---- down onto the ice: the quay steps, the mill yard's
    climb(b, "x", 34.0, 26.0, 53.0, 61.0, ICE_Y, LOW, STONE_DARK, 0.0, snowy=True)
    climb(b, "x", 50.0, 58.0, 56.0, 64.0, ICE_Y, LOW, STONE_DARK, 0.0, snowy=True)
    # ---- up onto the roof walk, at the top of the Crooked Lane
    climb(b, "z", -34.0, -20.0, -70.0, -64.6, ROW, HIGH, TIMBER, ROW, rise=1.2, snowy=True)


# ================================================= the houses nobody goes into
SIGNS = ["gol_key", "gol_frog", "gol_swan", "gol_hearts", "gol_moon", "gol_lute", "gol_ship", "gol_owl"]


def awning(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, colour: str, reach: float = 2.6) -> None:
    """A striped awning over a shop window, snow slipping down it."""
    ox, oz = OUT[side]
    yaw = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[side]
    k = at + (ox + oz) * reach / 2.0
    p = [k, y, u] if ox else [u, y, k]
    b.wedge(p, [w, 1.6, reach], colour, r=[0.0, yaw, 0.0], collide=False, decal="gol_awning")
    k2 = at + (ox + oz) * reach * 0.3
    p2 = [k2, y + 0.62, u] if ox else [u, y + 0.62, k2]
    b.wedge(p2, [w * 0.96, 0.98, reach * 0.6], SNOW, r=[0.0, yaw, 0.0], collide=False)


def shopfront(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, goods: str, colour: str,
              h: float = 4.6) -> None:
    """A lit shop window with its goods in it and an awning over it."""
    on(b, side, at, u, y + 1.1, w + 0.8, 2.2, 0.08, colour)
    on(b, side, at, u, y + 2.2 + h / 2.0, w + 0.8, h, 0.06, CREAM)
    on(b, side, at, u, y + 2.2 + h / 2.0, w, h - 0.7, 0.05, HONEY, proud=0.055, decal=goods, material="neon")
    awning(b, side, at, u, y + 7.9, w + 1.4, colour)
    ox, oz = OUT[side]
    k = at + (ox + oz) * 2.6
    pool(b, *((k, u) if ox else (u, k)), y, 4.4)


def house(b: ArenaArea, r: Rect, y0: float, eave: float, front: str, colour: str, trim: str = CREAM,
          roof: str = TILE, rise: float = 8.0, ridge: str = "along", ground_floor: str = "door", door: str = OAK,
          sign: str = "", shutters: str = "", pattern: str = "", cols: int = 0, sides: Sequence[str] = (),
          chimneys: int = 1, dormers: int = 0, steps: int = 4, seed: int = 0, base: Optional[float] = None,
          goods: str = "", first: float = 9.4, back_eave: bool = True, flush: float = 0.0, lamp: bool = True) -> None:
    """One of the quarter's old houses, solid all through: rows of lit windows,
    a door or a shop on the lane, a string course and a cornice, and a steep
    roof with its ridge ``along`` the front (and dormers) or ``out`` to it
    (and a stepped gable).  Windows lower than ``flush`` lie flat in the wall
    (a stair climbs past them)."""
    x0, x1, z0, z1 = r
    b0 = y0 if base is None else base
    b.box([(x0 + x1) / 2.0, (b0 + eave) / 2.0, (z0 + z1) / 2.0], [x1 - x0, eave - b0, z1 - z0], colour)
    along = "x" if front[0] == "z" else "z"
    at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[front]
    u0, u1 = (x0, x1) if along == "x" else (z0, z1)
    span = u1 - u0
    n = cols or max(2, int(span / 4.9))
    us = [u0 + span * (k + 0.5) / n for k in range(n)]
    way = 1 if front[1] == "+" else -1
    if pattern:
        panels(b, front, at, u0 + 0.05, u1 - 0.05, y0 + first, eave - 0.1, colour, pattern, size=span / max(1, round(span / 6.4)),
               high=(eave - y0 - first) / max(1, round((eave - y0 - first) / 6.4)))
    # ---- the street: a door, windows beside it (or a shop)
    if ground_floor in ("door", "shop"):
        d = seed % n
        for k, u in enumerate(us):
            if k == d:
                shut_door(b, front, at, u, y0, door, glyph=sign, lamp=lamp)
            elif ground_floor == "shop" and abs(k - d) == 1 and (k + seed) % 2 == 0 or \
                    ground_floor == "shop" and n == 2:
                shopfront(b, front, at, u, y0, min(5.0, span / n - 0.8), goods or "gol_shop", [CHERRY, TEAL, PLUM][seed % 3])
            else:
                lit(b, front, at, u, y0 + 4.7, 2.2, 3.2, trim, low=True, dark=(seed + k) % 4 == 3)
        on(b, front, at, (u0 + u1) / 2.0, y0 + 0.5, span - 0.1, 1.0, 0.04, STONE_DARK)
    # ---- the storeys over it
    floors = max(1, int(round((eave - y0 - first) / 7.6))) if ground_floor != "none" else \
        max(1, int(round((eave - y0) / 7.6)))
    low = y0 + first if ground_floor != "none" else y0
    for f in range(floors):
        step = (eave - low) / floors
        yc = low + step * (f + 0.5) + 0.1
        if ground_floor == "none" and f == 0 and yc - 2.4 < y0 + 5.6:
            yc = y0 + 8.2 if step > 10 else yc
        for k, u in enumerate(us):
            lit(b, front, at, u, yc, 2.3, 3.5, trim, dark=(seed * 3 + k * 5 + f * 7) % 9 == 0, shutters=shutters, low=yc < flush)
    if ground_floor != "none":
        on(b, front, at, (u0 + u1) / 2.0, y0 + first - 0.35, span, 0.5, 0.42, trim)
        on(b, front, at, (u0 + u1) / 2.0, y0 + first - 0.0, span - 0.1, 0.2, 0.38, SNOW)
    on(b, front, at, (u0 + u1) / 2.0, eave - 0.5, span, 1.04, 0.55, trim)
    for u in (u0 + 0.45, u1 - 0.45):
        on(b, front, at, u, (y0 + eave) / 2.0 - 0.3, 0.9, eave - y0 - 0.7, 0.045, trim)
    for s in sides:
        sat = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[s]
        a, c = (z0, z1) if s[0] == "x" else (x0, x1)
        m = max(1, int((c - a) / 5.6))
        for f in range(floors):
            step = (eave - low) / floors
            for k in range(m):
                yc = low + step * (f + 0.5) + 0.1
                lit(b, s, sat, a + (c - a) * (k + 0.5) / m, yc, 2.2, 3.3, trim, dark=(seed + k * 3 + f * 5) % 4 == 0, low=yc < flush)
    # ---- the roof
    if ridge == "along":
        pitch(b, r, eave, rise, along, roof, gable=colour)
        half = (abs(x1 - x0) if along == "z" else abs(z1 - z0)) / 2.0
        for k in range(dormers):
            u = u0 + span * (k + 0.5) / dormers
            dormer(b, front, at - way * half * 0.22, u, eave + rise * 0.2, colour, roof, d=half * 0.55,
                   dark=(seed + k) % 5 == 0)
        for k in range(chimneys):
            u = u0 + span * (0.24 + 0.52 * k + (seed % 3) * 0.07)
            c = (z0 + z1) / 2.0 if along == "x" else (x0 + x1) / 2.0
            c -= way * half * 0.3
            chimney(b, *((u, c) if along == "x" else (c, u)), eave + rise * 0.45, rise * 0.55 + 2.6)
    else:
        inner = list(r)
        i = {"x-": 0, "x+": 1, "z-": 2, "z+": 3}[front]
        inner[i] -= way * 0.7
        far = -way
        pitch(b, (inner[0], inner[1], inner[2], inner[3]), eave, rise, "z" if along == "x" else "x", roof,
              ends=(far,) if back_eave else (), gable=colour)
        stepped(b, front, at, u0 + 0.1, u1 - 0.1, eave, rise + 1.0, colour, trim, n=steps,
                eye=["gol_pane", "gol_sun", "gol_star"][seed % 3])
        for k in range(chimneys):
            c = (z0 + z1) / 2.0 if along == "x" else (x0 + x1) / 2.0
            c -= way * (3.0 - k * 6.0)
            u = u0 + span * (0.3 if (seed + k) % 2 else 0.7)
            chimney(b, *((u, c) if along == "x" else (c, u)), eave + rise * 0.4, rise * 0.6 + 2.0)


def _houses(b: ArenaArea) -> None:
    # ---- the two old houses between the Crooked Lane and the library, a walk
    # hidden between their roofs
    house(b, (-64.0, -53.0, -13.0, -2.0), SQ, HIGH, "z+", OCHRE, rise=9.0, ridge="out", sign="gol_key", door="#7a2a2a",
          seed=3, ground_floor="shop", goods="gol_candles")
    house(b, (-53.0, -42.0, -13.0, -2.0), SQ, HIGH, "z+", SKYBLUE, rise=8.0, ridge="along", dormers=2, sign="gol_frog",
          door="#24506a", seed=1, pattern="gol_sgraf")
    house(b, (-64.0, -53.0, -26.0, -19.0), ROW, HIGH, "z-", ROSE, rise=5.6, ridge="along", sign="gol_hearts", seed=2,
          base=SQ, chimneys=1, dormers=1, door="#5a2a3a")
    house(b, (-53.0, -42.0, -26.0, -19.0), ROW, HIGH, "z-", CREAM, trim=OAK, rise=5.0, ridge="along", sign="gol_owl",
          seed=4, base=SQ, pattern="gol_timber", dormers=2, chimneys=1)
    b.box([-53.0, (SQ + HIGH) / 2.0, -16.0], [22.0, HIGH - SQ, 6.0], STONE_DARK)
    # ---- west of the square: three houses over the arcade
    house(b, (-64.0, -44.0, -2.0, 11.0), SQ + 9.8, 40.0, "x+", LILAC, rise=9.0, ridge="out", steps=5, seed=5,
          ground_floor="none", sides=("x-",), chimneys=2)
    house(b, (-64.0, -44.0, 11.0, 19.0), SQ + 9.8, 38.0, "x+", LEMON, rise=6.4, ridge="out", steps=3, seed=6,
          ground_floor="none", cols=1, chimneys=1)
    house(b, (-64.0, -44.0, 19.0, 32.0), SQ + 9.8, 39.0, "x+", MINT, trim="#f6f0e0", rise=9.0, ridge="along", dormers=2,
          seed=7, ground_floor="none", chimneys=2)
    for z0, z1, c in ((-2.0, 11.0, LILAC), (19.0, 32.0, MINT)):
        b.box([-57.5, (SQ + SQ + 9.8) / 2.0, (z0 + z1) / 2.0], [13.0, 9.8, z1 - z0], c)
    # ---- the little houses that make the Crooked Lane crooked
    house(b, (-80.0, -74.0, 42.0, 50.0), LOW, 20.0, "x+", BRICKRED, rise=5.0, ridge="along", seed=2, cols=2, chimneys=1,
          ground_floor="none", first=0.0, flush=19.0)
    b.box([-67.0, (10.0 + 23.0) / 2.0, 30.0], [6.0, 13.0, 8.0], TEAL)
    pitch(b, (-70.0, -64.0, 26.0, 34.0), 23.0, 5.0, "z", SLATE, gable=TEAL)
    for z in (28.0, 32.0):
        lit(b, "x-", -70.0, z, 19.6, 2.0, 2.6, low=True)
    lit(b, "z+", 34.0, -67.0, 20.6, 2.4, 2.6)
    shut_door(b, "z+", 34.0, -67.0, 10.0, "#d8a83a", w=3.4, h=6.0, glyph="gol_moon")
    chimney(b, -66.0, 28.4, 25.0, 5.0, BRICKRED)
    house(b, (-80.0, -74.0, -2.0, 6.0), SQ, 30.0, "x+", OCHRE, rise=5.0, ridge="along", seed=4, cols=2, chimneys=1,
          ground_floor="none", first=0.0, roof=TILE_DARK, flush=29.0)
    # the one whose flat roof is the head of the roof stair
    b.box([-67.0, (20.0 + HIGH) / 2.0, -14.0], [6.0, HIGH - 20.0, 8.0], ROSE)
    b.box([-67.0, (ROW + HIGH) / 2.0, -19.0], [6.0, HIGH - ROW, 2.0], ROSE)
    for z in (-12.4, -16.6):
        lit(b, "x-", -70.0, z, 33.0, 2.0, 2.8)
    shut_door(b, "z+", -10.0, -67.0, 20.0, "#3a6a4a", w=3.4, h=6.4, glyph="gol_swan")
    # ---- the south side of the Lower Lane, either side of the belvedere
    house(b, (-80.0, -66.0, 62.0, 72.0), LOW, 22.8, "z-", MINT, rise=8.0, ridge="out", seed=2, sign="gol_ship",
          door="#7a3a22", sides=("z+",))
    house(b, (-66.0, -50.0, 62.0, 72.0), LOW, 21.0, "z-", CREAM, trim=OAK, rise=8.0, ridge="along", dormers=3, seed=5,
          pattern="gol_timber", ground_floor="shop", goods="gol_ginger", sides=("z+",))
    house(b, (-50.0, -34.0, 62.0, 72.0), LOW, 24.0, "z-", ROSE, rise=8.6, ridge="out", steps=5, seed=4, sign="gol_lute",
          door="#2a4a6a", sides=("z+", "x+"))
    house(b, (-4.0, 9.0, 62.0, 72.0), LOW, 21.0, "z-", LEMON, rise=8.0, ridge="out", seed=1, sign="gol_moon",
          door="#3a5a3a", sides=("z+", "x-"))
    house(b, (9.0, 21.0, 62.0, 72.0), LOW, 23.0, "z-", SKYBLUE, rise=8.0, ridge="along", dormers=2, seed=3,
          sign="gol_swan", door="#8a2a2a", sides=("z+", "x+"))
    # ---- up the castle steps, each a step higher than the last
    house(b, (62.6, 80.0, -19.0, -8.0), 22.0, 36.0, "x-", BRICKRED, rise=8.0, ridge="out", seed=1, door="#2a3a5a",
          sign="gol_star", sides=("z+",), lamp=False, flush=40.0)
    house(b, (62.6, 80.0, -31.0, -19.0), 29.0, 43.0, "x-", CREAM, trim=OAK, rise=7.0, ridge="along", dormers=2, seed=2,
          pattern="gol_timber", door="#4a5a2a", sign="gol_frog", lamp=False, flush=38.0)
    house(b, (62.6, 80.0, -42.0, -31.0), CAS, 49.0, "x-", TEAL, trim="#f0e8d0", rise=8.0, ridge="out", seed=0,
          door="#8a5a2a", sign="gol_key", sides=("z-",), lamp=False)


# ===================================================== the lanes and the square
def lantern_arm(b: ArenaArea, side: str, at: float, u: float, y: float, reach: float = 1.9) -> Tuple[float, float, float]:
    """A wrought bracket on a wall for a hanging lantern (the lantern itself
    swings: rigs); returns where it hangs from."""
    on(b, side, at, u, y, 0.5, 1.7, 0.16, IRON, material="metal")
    on(b, side, at, u, y + 0.7, 0.2, 0.2, reach, IRON, proud=0.16, material="metal")
    on(b, side, at, u, y + 0.2, 0.14, 0.14, reach * 0.55, IRON, proud=0.16, material="metal")
    ox, oz = OUT[side]
    k = at + (ox + oz) * reach
    return (k, y + 0.6, u) if ox else (u, y + 0.6, k)


def post_lamp(b: ArenaArea, x: float, z: float, y: float, h: float = 8.4) -> None:
    """A lamp on a post, lit by the lamplighter: a stone foot, an iron post, a
    glazed head with snow on its hat, and its pool of light."""
    b.box([x, y + 0.5, z], [1.7, 1.0, 1.7], STONE_DARK)
    b.cyl([x, y + 1.0 + (h - 1.0) / 2.0, z], [0.62, h - 1.0, 0.62], IRON, material="metal")
    b.box([x, y + h - 1.2, z], [2.2, 0.16, 0.16], IRON, collide=False, material="metal")
    b.box([x, y + h + 0.1, z], [1.5, 0.2, 1.5], IRON, collide=False, material="metal")
    b.box([x, y + h + 0.95, z], [1.15, 1.5, 1.15], HONEY, collide=False, material="neon", decal="gol_pane")["dw"] = 1
    b.box([x, y + h + 1.82, z], [1.7, 0.24, 1.7], IRON, collide=False, material="metal")
    b.cone([x, y + h + 2.3, z], [1.4, 0.8, 1.4], IRON, collide=False, material="metal")
    b.box([x + 0.05, y + h + 2.02, z], [1.5, 0.18, 1.5], SNOW, collide=False)
    pool(b, x, z, y, 7.5)
    POSTS.append((x, y + h + 0.95, z))


def barrel(b: ArenaArea, x: float, z: float, y: float, h: float = 3.2, colour: str = OAK, r: float = 2.4,
           snowy: bool = False) -> None:
    part = b.cyl([x, y + h / 2.0, z], [r, h, r], colour, decal="gol_barrel")
    part["dw"] = 1
    b.cyl([x, y + h + 0.02, z], [r * 0.84, 0.1, r * 0.84], SNOW if snowy else OAK_LIGHT, collide=False)


def crate(b: ArenaArea, x: float, z: float, y: float, s: float = 2.6, colour: str = OAK_LIGHT, snowy: bool = False
          ) -> None:
    b.box([x, y + s / 2.0, z], [s, s, s], colour, decal="gol_crate")["dw"] = 1
    if snowy:
        snow(b, (x - s * 0.46, x + s * 0.46, z - s * 0.46, z + s * 0.46), y + s, 0.24)


def sack(b: ArenaArea, x: float, z: float, y: float, colour: str = "#c8b088", h: float = 2.0) -> None:
    b.add("rbox", [x, y + h / 2.0, z], [1.7, h, 1.4], colour)
    b.add("rbox", [x, y + h + 0.16, z], [0.7, 0.5, 0.6], colour, collide=False)


def woodpile(b: ArenaArea, x: float, z: float, y: float, w: float = 6.0, along: str = "x", h: float = 3.0) -> None:
    """Split logs stacked against a wall, their ends showing."""
    s = [w, h, 2.0] if along == "x" else [2.0, h, w]
    b.box([x, y + h / 2.0, z], s, OAK, decal="gol_logs", r=[0.0, 0.0, 0.0])["dw"] = 1
    b.box([x, y + h + 0.16, z], [s[0] - 0.2, 0.3, s[2] - 0.2], SNOW, collide=False, studs=True)


def bench(b: ArenaArea, x: float, z: float, y: float, along: str = "x", w: float = 5.4, colour: str = OAK_LIGHT,
          snowy: bool = False) -> None:
    s = [w, 0.34, 1.5] if along == "x" else [1.5, 0.34, w]
    b.box([x, y + 1.5, z], s, colour)
    for k in (-1, 1):
        dx, dz = (k * (w / 2.0 - 0.7), 0.0) if along == "x" else (0.0, k * (w / 2.0 - 0.7))
        b.box([x + dx, y + 0.665, z + dz], [0.5, 1.33, 1.2] if along == "x" else [1.2, 1.33, 0.5], TIMBER)
    if snowy:
        b.box([x, y + 1.78, z], [s[0] - 0.2, 0.22, s[2] - 0.2], SNOW, collide=False)


def table(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, colour: str = OAK, legs: str = TIMBER,
          h: float = 3.0) -> None:
    stamp(b, fx.table(w, d, colour, legs, h=h), x, z, y, 0)


def stall(b: ArenaArea, x: float, z: float, y: float, face: str, colour: str, goods: str, sign: str) -> None:
    """A market stall: a counter with its goods, four posts, a striped roof
    with snow on it, a board with what it sells."""
    q = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}[face]
    c, s = [1, 0, -1, 0][q], [0, 1, 0, -1][q]

    def at(lx: float, lz: float) -> Tuple[float, float]:
        return x + lx * c + lz * s, z - lx * s + lz * c

    def box(lx: float, ly: float, lz: float, w: float, h: float, d: float, col: str, solid: bool = True, **kw: Any
            ) -> Dict[str, Any]:
        px, pz = at(lx, lz)
        return b.box([px, y + ly, pz], [w, h, d], col, r=[0.0, q * math.pi / 2.0, 0.0], collide=solid, **kw)
    box(0.0, 1.5, 1.4, 7.0, 3.0, 1.8, OAK)
    box(0.0, 1.5, 2.33, 6.6, 2.4, 0.05, colour, False, decal="gol_awning")
    box(0.0, 1.75, 2.38, 5.6, 1.1, 0.05, TIMBER, False, decal=sign_decal(sign, "#4c2f20", "#f4c430", 5.1))
    box(0.0, 3.1, 1.4, 7.4, 0.2, 2.2, OAK_LIGHT)
    box(0.0, 3.24, 1.4, 7.0, 0.08, 1.8, "#e8dcc0", False, decal=goods)["dw"] = 1
    for lx in (-3.4, 3.4):
        for lz in (-1.9, 2.2):
            px, pz = at(lx, lz)
            b.box([px, y + 4.1, pz], [0.4, 8.2, 0.4], TIMBER)
    for sgn, turn in ((1.0, 0.0), (-1.0, math.pi)):
        px, pz = at(0.0, 0.15 + sgn * 1.45)
        b.wedge([px, y + 9.1, pz], [8.0, 1.9, 2.9], colour, r=[0.0, q * math.pi / 2.0 + turn, 0.0], collide=False,
                decal="gol_awning")
        px, pz = at(0.0, 0.15 + sgn * 0.85)
        b.wedge([px, y + 9.72, pz], [7.8, 1.2, 1.7], SNOW, r=[0.0, q * math.pi / 2.0 + turn, 0.0], collide=False)
    pool(b, *at(0.0, 3.6), y, 5.0)


LAMPS: List[Tuple[float, float, float]] = []       # every lamp's flame, for the lamplighter
POSTS: List[Tuple[float, float, float]] = []       # those of them that stand on posts
TREE: List[Tuple[float, float, float]] = []        # where a lantern hangs in the linden
CRYSTALS: List[Tuple[float, float, float, str]] = []


def _paving(b: ArenaArea) -> None:
    """What is underfoot out of doors: fans of little stones on the square, old
    cobbles in the lanes, flags on the bridge and in the castle, snow trodden
    thin down the middle and lying where nobody walks."""
    # the square, round the dais and the grating
    dais = (-2.0, 17.0, -2.0, 6.0)
    for piece in carve((-44.0, 34.0, -2.0, 32.0), [dais, SH_GRATE, GATE]):
        tiled(b, piece, SQ, COBBLE, "gol_fan", 9.0)
    tiled(b, (-64.0, -51.0, 11.0, 19.0), SQ, COBBLE, "gol_cobbles", 8.0)
    # the dais before the clock, two steps up
    b.box([7.5, SQ + 0.6, 2.0], [19.0, 1.2, 8.0], STONE)
    b.box([7.5, SQ + 0.3, 6.5], [21.0, 0.6, 1.0], STONE_DARK)
    tiled(b, dais, SQ + 1.2, STONE, "gol_flags", 8.0)
    for x in (-2.5, 17.5):
        b.box([x, SQ + 0.3, 2.0], [1.0, 0.6, 8.0], STONE_DARK)
    # the lanes
    tiled(b, (-64.0, 26.0, 50.0, 62.0), LOW, COBBLE, "gol_cobbles", 9.0)
    tiled(b, (-80.0, -64.0, 50.0, 62.0), LOW, COBBLE, "gol_cobbles", 8.0)
    tiled(b, (-34.0, -4.0, 62.0, 71.0), LOW, STONE, "gol_flags", 8.0)
    tiled(b, (21.0, 34.0, 62.0, 71.0), LOW, COBBLE, "gol_cobbles", 8.0)
    tiled(b, (-64.0, 34.0, -36.0, -26.0), ROW, COBBLE, "gol_cobbles", 9.0)
    tiled(b, (28.0, 34.0, -42.0, -36.0), ROW, COBBLE, "gol_cobbles", 6.0)
    tiled(b, (28.0, 33.0, -50.0, -42.0), ROW, COBBLE, "gol_cobbles", 6.0)
    for r, y in (((-80.0, -64.0, 34.0, 42.0), 10.0), ((-80.0, -64.0, 6.0, 26.0), SQ),
                 ((-80.0, -64.0, -10.0, -2.0), 20.0), ((-80.0, -70.0, -36.0, -18.0), ROW)):
        tiled(b, r, y, COBBLE, "gol_cobbles", 8.0)
    # the far bank, the mill's yard, the castle's court
    tiled(b, (50.0, 60.0, -8.0, 30.0), SQ, COBBLE, "gol_cobbles", 9.0)
    tiled(b, (60.0, 80.0, 14.0, 30.0), SQ, COBBLE, "gol_fan", 9.0)
    tiled(b, (58.0, 80.0, 54.0, 71.0), LOW, COBBLE, "gol_cobbles", 8.0)
    tiled(b, (40.0, 80.0, -72.0, -50.0), CAS, STONE, "gol_flags", 10.0)
    tiled(b, (49.0, 80.0, -50.0, -43.0), CAS, STONE, "gol_flags", 10.0)
    tiled(b, (-80.0, -34.0, -72.0, -50.0), CAS, SNOW_BLUE, "gol_snow", 11.0)


def _arcade(b: ArenaArea) -> None:
    """The arcade down the west side of the square: a raised walk behind fat
    pillars, shops lit along its back wall, and the passage through to the
    Crooked Lane."""
    y = SQ + 0.8
    b.box([-47.5, SQ + 0.4, 13.0], [7.0, 0.8, 30.0], STONE)
    tiled(b, (-51.0, -44.0, -2.0, 28.0), y, STONE, "gol_flags", 7.0)
    tiled(b, (-51.0, -44.0, 28.0, 32.0), SQ, STONE, "gol_flags", 7.0)
    b.box([-51.6, SQ + 0.4, 15.0], [1.2, 0.8, 8.0], STONE)
    b.box([-52.6, SQ + 0.2, 15.0], [0.8, 0.4, 8.0], STONE_DARK)
    zs = [-1.2, 5.0, 11.0, 19.0, 25.4, 31.2]
    top = SQ + 9.8
    for z in zs:
        y0 = y if z < 28.0 else SQ
        b.box([-44.8, (y0 + top) / 2.0, z], [1.6, top - y0, 1.6], CREAM)
        b.box([-44.8, y0 + 0.5, z], [2.0, 1.0, 2.0], STONE_DARK)
        b.box([-44.8, top - 2.4, z], [2.0, 0.5, 2.0], STONE_DARK)
    for za, zc in zip(zs, zs[1:]):
        # the arch between two pillars, stepped
        for k, (inset, h) in enumerate(((0.8, 1.7), (1.7, 1.0), (2.6, 0.5))):
            if inset + 1.0 > (zc - za) / 2.0:
                continue
            for s, z in ((1.0, za + inset + 0.0), (-1.0, zc - inset)):
                w = 0.9
                b.box([-44.8, top - h / 2.0, z + s * w / 2.0], [1.5 - k * 0.04, h, w], CREAM)
    # beams over the walk, and the shops
    for z in range(1, 32, 4):
        b.box([-47.7, top - 0.3, float(z)], [6.6, 0.6, 0.7], TIMBER, collide=False)
    shopfront(b, "x+", -51.0, 2.0, y, 6.4, "gol_ginger", CHERRY, h=4.4)
    shut_door(b, "x+", -51.0, 8.0, y, "#7a2a2a", h=6.4, lamp=False)
    shopfront(b, "x+", -51.0, 23.0, y, 5.6, "gol_toys", TEAL, h=4.4)
    shut_door(b, "x+", -51.0, 29.8, SQ, "#24506a", h=6.4, lamp=False)
    on(b, "x+", -51.0, 2.0, y + 9.0 - 0.6, 5.4, 0.9, 0.1, TIMBER, decal=sign_decal("GINGERBREAD", "#4c2f20", "#f4c430", 6.0))
    on(b, "x+", -51.0, 23.0, y + 9.0 - 0.6, 5.4, 0.9, 0.1, TIMBER, decal=sign_decal("TOYS & TRICKS", "#4c2f20", "#f4c430", 6.0))
    # the passage: its ceiling, its lamp, the wheel-stones at its corners
    ceiling(b, (-64.0, -51.0, 11.0, 19.0), SQ + 9.8, OAK, "gol_beams")
    for x in (-63.2, -52.0):
        for z in (11.7, 18.3):
            b.box([x, SQ + 1.1 + (0.4 if x > -53 else 0.0), z], [1.0, 2.2, 1.0], STONE_DARK)


def _edges(b: ArenaArea) -> None:
    """The walls along the drops."""
    # the square's, the cliff steps', the Row's and the quay's, over the race
    parapet(b, "z", 33.5, 24.0, 32.0, SQ, piers=8.0)
    parapet(b, "z", 33.5, -4.0, 6.0, SQ, piers=10.0)
    for i in range(6):
        z0, z1 = -22.0 + i * 3.0, -19.0 + i * 3.0
        top = ROW - 10.0 * (i + 0.0) / 6.0
        b.box([33.5, (SQ + top + 3.0) / 2.0, (z0 + z1) / 2.0], [1.0, top + 3.0 - SQ, 3.0], STONE)
        b.box([33.5, top + 3.13, (z0 + z1) / 2.0], [0.9, 0.26, 2.9], SNOW, collide=False)
    parapet(b, "z", 33.5, -42.0, -22.0, ROW, piers=7.0)
    parapet(b, "z", 33.5, 61.0, 72.0, LOW, piers=6.0)
    parapet(b, "x", 52.5, 26.0, 33.0, LOW, height=2.6)
    parapet(b, "z", 33.5, 50.0, 53.0, LOW, height=2.6)
    # the quay under the apothecary's: too narrow to walk, so it is wall
    b.box([33.0, (LOW + SQ) / 2.0, 41.0], [2.0, SQ - LOW, 18.0], ROCK)
    snow(b, (32.05, 33.95, 32.05, 49.95), SQ, 0.4)
    # over the frozen fall, stepping up with its stair
    for i in range(6):
        x0, x1 = 34.0 + i * 16.0 / 6.0, 34.0 + (i + 1) * 16.0 / 6.0
        top = min(CAS, ROW + 10.0 * (x1 - 33.0) / 16.0 + 0.6)
        b.box([(x0 + x1) / 2.0, (ROW + top + 3.0) / 2.0, -41.5], [x1 - x0, top + 3.0 - ROW, 1.0], STONE)
        b.box([(x0 + x1) / 2.0, top + 3.13, -41.5], [x1 - x0 - 0.1, 0.26, 0.9], SNOW, collide=False)
    # the far bank's and the forecourt's
    parapet(b, "z", 50.5, 21.0, 34.0, SQ, piers=6.0)
    parapet(b, "z", 50.5, -8.0, 9.0, SQ, piers=8.0)
    parapet(b, "z", 50.5, 64.0, 72.0, LOW, piers=7.0)
    parapet(b, "x", 55.5, 50.0, 58.0, LOW, height=2.6)
    parapet(b, "x", -42.5, 62.6, 80.0, CAS, piers=8.0)
    # beside the castle steps, over the ravine: a balustrade a flight at a time
    for i in range(10):
        z0, z1 = -8.0 - i * 3.4, -11.4 - i * 3.4
        zz = (z0 + z1) / 2.0
        y = _cstep(z1)
        b.box([50.5, (SQ + y + 3.2) / 2.0, zz], [1.0, y + 3.2 - SQ, 3.4], STONE)
        b.box([50.5, y + 3.33, zz], [0.9, 0.26, 3.3], SNOW, collide=False)
        y2 = y - 0.0
        b.box([61.8, (SQ + y2 + 2.4) / 2.0, zz], [1.6, y2 + 2.4 - SQ, 3.4], STONE_DARK)
        b.box([61.8, y2 + 2.53, zz], [1.5, 0.26, 3.3], SNOW, collide=False)
    # the south edge: the belvedere, the quay, the mill's yard
    parapet(b, "x", 71.5, -34.0, -4.0, LOW, piers=10.0)
    parapet(b, "x", 71.5, 21.0, 33.0, LOW, piers=12.0)
    parapet(b, "x", 71.5, 51.0, 80.0, LOW, piers=10.0)
    # the roof walk's west end, over the Crooked Lane
    parapet(b, "z", -69.6, -20.0, -10.0, HIGH, colour=ROSE, t=0.8)
    parapet(b, "x", -10.4, -69.2, -64.0, HIGH, colour=ROSE, t=0.8)


def _cstep(z: float) -> float:
    """How high the castle steps are at ``z``."""
    for near, far, y0, y1 in ((-8.0, -17.1, SQ, 22.0), (-20.1, -29.2, 22.0, 29.0), (-32.2, -42.0, 29.0, CAS)):
        if z >= near:
            return y0
        if z >= far:
            return y0 + (y1 - y0) * (near - z) / (near - far)
        if z >= far - 3.0:
            return y1
    return CAS


# ============================================================ the stone bridge
def carved(b: ArenaArea, x: float, z: float, y: float, side: float, kind: int) -> None:
    """One of the bridge's old stone people on its pedestal, looking across the
    bridge (``side`` the way it faces along z): a robe, folded sleeves, a cowl
    or a crown, snow on the shoulders, and what it carries."""
    b.box([x, y + 0.7, z], [2.6, 1.4, 2.4], STONE_DARK)
    b.box([x, y + 1.55, z], [2.2, 0.3, 2.0], STONE)
    c = ["#9a94a0", "#8f8c9c", "#a49a98"][kind % 3]
    y += 1.7
    b.add("rbox", [x, y + 1.7, z], [2.0, 3.4, 1.6], c)
    b.add("rbox", [x, y + 4.2, z], [2.3, 2.0, 1.5], c)
    for s in (-1, 1):
        b.add("rbox", [x + s * 1.25, y + 3.7, z + side * 0.2], [0.8, 2.4, 1.0], c, collide=False)
        b.box([x + s * 0.95, y + 5.3, z], [1.1, 0.24, 1.3], SNOW, collide=False)
    if kind % 6 != 3:                      # (one of them turns its head: rigs)
        b.add("rbox", [x, y + 6.0, z], [1.2, 1.4, 1.2], c)
        b.box([x, y + 6.8, z], [1.1, 0.2, 1.1], SNOW, collide=False)
    if kind % 6 == 0:                      # a book, open
        b.box([x, y + 3.4, z + side * 1.2], [1.6, 0.3, 1.1], STONE, r=[0.4 * side, 0.0, 0.0], collide=False)
    elif kind % 6 == 1:                    # a lantern that really burns
        b.box([x + 1.1, y + 2.7, z + side * 0.9], [0.8, 1.1, 0.8], HONEY, material="neon", collide=False)
        b.box([x + 1.1, y + 3.35, z + side * 0.9], [1.0, 0.2, 1.0], IRON, collide=False)
        LAMPS.append((x + 1.1, y + 2.7, z + side * 0.9))
    elif kind % 6 == 2:                    # a key as long as an arm
        b.box([x - 0.9, y + 3.0, z + side * 1.0], [0.3, 3.4, 0.3], BRASS, collide=False, material="metal")
        b.box([x - 0.55, y + 1.6, z + side * 1.0], [0.6, 0.5, 0.24], BRASS, collide=False, material="metal")
    elif kind % 6 == 4:                    # a retort
        b.sphere([x, y + 3.5, z + side * 1.2], [1.3, 1.3, 1.3], EMERALD, material="glass", alpha=0.75, collide=False)
    elif kind % 6 == 5:                    # a sword, point down
        b.box([x, y + 2.0, z + side * 1.1], [0.34, 3.8, 0.2], "#c8ccd8", collide=False, material="metal")
        b.box([x, y + 3.6, z + side * 1.1], [1.5, 0.28, 0.3], BRASS, collide=False, material="metal")


def _bridge(b: ArenaArea) -> None:
    x0, x1, z0, z1 = BRIDGE
    zc, w = (z0 + z1) / 2.0, z1 - z0
    # the arch, stepped up from both banks to its crown; its last course is the deck
    for a, c, under, top in ((34.0, 36.0, 6.6, 16.5), (36.0, 38.2, 10.6, 17.0), (38.2, 40.4, 13.0, 17.0),
                             (40.4, 43.6, 14.3, 17.0), (43.6, 45.8, 13.0, 17.0), (45.8, 48.0, 10.6, 17.0),
                             (48.0, 50.0, 6.6, 16.5)):
        b.box([(a + c) / 2.0, (under + top) / 2.0, zc], [c - a, top - under, w], STONE)
        for s, face in ((-1, "z-"), (1, "z+")):
            on(b, face, zc + s * w / 2.0, (a + c) / 2.0, under + 0.5, c - a, 1.0, 0.24, STONE_DARK)
    # the rise to it, through the tower, and the fall on the far bank
    for a, c, top in ((24.0, 26.6, 15.5), (26.6, 29.4, 16.0), (29.4, 34.0, 16.5), (50.0, 52.6, 16.5),
                      (52.6, 55.2, 16.0), (55.2, 57.8, 15.5)):
        b.box([(a + c) / 2.0, (SQ + top) / 2.0, 15.0], [c - a, top - SQ, 10.0], STONE_DARK)
        tiled(b, (a, c, 10.0, 20.0), top, STONE, "gol_flags", 6.0)
    for a, c, top in ((34.0, 36.0, 16.5), (36.0, 48.0, 17.0), (48.0, 50.0, 16.5)):
        tiled(b, (a, c, 10.0, 20.0), top, STONE, "gol_flags", 6.0)
    # the parapets and their people
    for s, z in ((1.0, 9.5), (-1.0, 20.5)):
        for a, c, y in ((34.0, 36.0, 16.5), (36.0, 48.0, 17.0), (48.0, 50.0, 16.5)):
            b.box([(a + c) / 2.0, y + 1.5, z], [c - a, 3.0, 1.0], STONE)
            b.box([(a + c) / 2.0, y + 3.15, z], [c - a, 0.3, 1.0], STONE_DARK)
            b.box([(a + c) / 2.0, y + 3.43, z], [c - a - 0.1, 0.26, 0.9], SNOW, collide=False)
        for k, x in enumerate((36.6, 42.0, 47.4)):
            kind = k if s > 0 else k + 3
            b.box([x, 17.0 + 1.72, z - s * 0.6], [2.6, 3.4, 2.4], STONE)
            carved(b, x, z - s * 0.6, 17.0 + 3.42, s, kind)
        # wing walls on the far bank
        b.box([53.4, (SQ + 18.2) / 2.0, z], [6.8, 18.2 - SQ, 1.0], STONE)
        b.box([53.4, 18.33, z], [6.7, 0.26, 0.9], SNOW, collide=False)
        b.box([57.4, SQ + 2.2, z], [1.8, 4.4, 1.8], STONE_DARK)
        b.sphere([57.4, SQ + 5.2, z], [1.7, 1.7, 1.7], STONE)
    # icicles under the arch
    for k in range(9):
        x = 38.6 + k * 0.85
        h = 0.9 + (k * 7 % 5) * 0.4
        for z in (9.4, 20.6):
            b.cone([x, 12.98 - h / 2.0 if not 40.4 < x < 43.6 else 14.28 - h / 2.0, z], [0.42, h, 0.42], ICE,
                   r=[math.pi, 0.0, 0.0], collide=False, material="glass", alpha=0.85)


def spire(b: ArenaArea, x: float, z: float, y: float, w: float, h: float, colour: str = SLATE, ball: str = GOLD) -> None:
    """A pointed roof: a drum, a tall cone, a gilt ball and a vane's rod."""
    b.box([x, y + 0.3, z], [w + 0.7, 0.6, w + 0.7], STONE_DARK, collide=True)
    b.box([x, y + 0.72, z], [w + 0.5, 0.24, w + 0.5], SNOW, collide=False)
    for k, yaw in enumerate((0.0, math.pi / 4.0)):
        b.add("cone", [x, y + 0.6 + h / 2.0, z], [w * (1.18 - 0.1 * k), h, w * (1.18 - 0.1 * k)], colour,
              r=[0.0, yaw, 0.0], collide=False)
    b.cyl([x, y + h + 1.4, z], [0.22, 3.2, 0.22], ball, collide=False, material="metal")
    b.sphere([x, y + h + 0.9, z], [0.9, 0.9, 0.9], ball, collide=False, material="metal")


def _gate(b: ArenaArea) -> None:
    """The bridge tower: an arch thirteen high (the golem goes through it),
    two storeys over it with old glass lit gold, four turrets."""
    x0, x1, z0, z1 = GATE
    xc, zc = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    d = x1 - x0
    spring = SQ + 13.6
    for a, c in ((z0, 10.0), (20.0, z1)):
        b.box([xc, (SQ + spring) / 2.0, (a + c) / 2.0], [d, spring - SQ, c - a], STONE)
    for a, c, y in ((10.0, 11.4, SQ + 10.4), (18.6, 20.0, SQ + 10.4), (11.4, 13.0, SQ + 12.2), (17.0, 18.6, SQ + 12.2)):
        b.box([xc, (y + spring) / 2.0, (a + c) / 2.0], [d, spring - y, c - a], STONE)
    top = 50.0
    b.box([xc, (spring + top) / 2.0, zc], [d, top - spring, z1 - z0], STONE)
    for side, at in (("x-", x0), ("x+", x1)):
        panels(b, side, at, z0, 10.0, SQ + 1.4, spring, STONE, "gol_ashlar", 4.0, high=6.0)
        panels(b, side, at, 20.0, z1, SQ + 1.4, spring, STONE, "gol_ashlar", 4.0, high=6.0)
        panels(b, side, at, z0, z1, spring + 0.8, top, STONE, "gol_ashlar", 6.0)
        # the arch's ring, a course with shields, two tall windows, a gallery
        for u, y in ((10.0, SQ + 5.2), (20.0, SQ + 5.2)):
            on(b, side, at, u + (-0.5 if u < 15 else 0.5), y, 0.9, 10.4, 0.3, STONE_DARK)
        on(b, side, at, 15.0, spring + 0.4, 18.4, 0.8, 0.5, STONE_DARK)
        for k, u in enumerate((8.0, 11.5, 15.0, 18.5, 22.0)):
            on(b, side, at, u, spring + 2.7, 2.3, 2.7, 0.3, [CHERRY, CREAM, SAPPHIRE, CREAM, CHERRY][k])
            on(b, side, at, u, spring + 2.7, 1.9, 2.3, 0.05, [CHERRY, CREAM, SAPPHIRE, CREAM, CHERRY][k], proud=0.3,
               decal=["gol_glyph_gold", "gol_star", "gol_glyph_gold", "gol_star", "gol_glyph_gold"][k])
        for u in (10.6, 19.4):
            on(b, side, at, u, 38.6, 3.4, 8.4, 0.3, CREAM)
            on(b, side, at, u, 38.6, 2.5, 7.4, 0.1, HONEY, proud=0.28, decal="gol_lancet", material="neon")
            on(b, side, at, u, 43.2, 4.2, 0.5, 0.7, CREAM)
            on(b, side, at, u, 43.55, 4.1, 0.2, 0.66, SNOW)
        on(b, side, at, 15.0, 46.6, 18.6, 0.6, 0.6, CREAM)
        for k in range(6):
            on(b, side, at, 7.5 + k * 3.0, 48.2, 1.5, 2.2, 0.1, HONEY if k % 3 else "#33456e", decal="gol_pane" if k % 3 else "gol_frost",
               material="neon" if k % 3 else "")
    for side, at in (("z-", z0), ("z+", z1)):
        panels(b, side, at, x0, x1, SQ + 1.4, spring, STONE, "gol_ashlar", 5.5)
        panels(b, side, at, x0, x1, spring + 0.8, top, STONE, "gol_ashlar", 5.5)
        lit(b, side, at, xc, 40.0, 2.6, 5.0, pane="gol_lancet")
    # a plinth of darker stone, and the roof
    b.box([xc, top + 0.4, zc], [d + 1.4, 0.8, z1 - z0 + 1.4], STONE_DARK)
    pitch(b, (x0 + 0.6, x1 - 0.6, z0 + 2.0, z1 - 2.0), top + 0.8, 15.0, "z", SLATE, over=0.3, gable=SLATE, tier=4.0,
          seg=7.0)
    for x in (x0 + 0.8, x1 - 0.8):
        for z in (z0 + 0.8, z1 - 0.8):
            b.box([x, top + 3.4, z], [3.0, 5.2, 3.0], STONE)
            spire(b, x, z, top + 6.0, 3.0, 8.0, SLATE)
    for z in (z0 + 5.0, z1 - 5.0):
        b.cyl([xc, top + 18.6, z], [0.26, 5.6, 0.26], GOLD, collide=False, material="metal")
        b.sphere([xc, top + 21.6, z], [1.1, 1.1, 1.1], GOLD, collide=False, material="metal")
    # a lamp over the way through, and the notice everybody ought to read
    LAMPS.append(lantern_arm(b, "x-", x0, 9.0, SQ + 9.0))
    on(b, "x-", x0, 21.9, SQ + 5.4, 3.4, 4.6, 0.1, "#efe2bf", decal="gol_notice")


def _square(b: ArenaArea) -> None:
    """The well, the market, the lamps."""
    y = SQ
    wx, wz = WELL
    # ---- the well: a stepped base, a round curb, an iron cage with a gilt
    # star on it, and the snow trodden flat all round
    b.box([wx, y + 0.25, wz], [8.4, 0.5, 8.4], STONE_DARK)
    b.box([wx, y + 0.28, wz], [7.0, 0.56 * 1.7, 7.0], STONE)
    b.cyl([wx, y + 1.9, wz], [5.4, 2.3, 5.4], STONE)
    b.cyl([wx, y + 3.1, wz], [5.8, 0.4, 5.8], STONE_DARK)
    b.cyl([wx, y + 3.16, wz], [4.2, 0.34, 4.2], "#101828", collide=False)
    for k in range(4):
        a = math.pi / 4.0 + k * math.pi / 2.0
        px, pz = wx + math.cos(a) * 2.3, wz + math.sin(a) * 2.3
        b.cyl([px, y + 6.2, pz], [0.3, 6.0, 0.3], IRON, material="metal")
        b.box([wx + math.cos(a) * 1.2, y + 9.7, wz + math.sin(a) * 1.2], [0.24, 0.24, 3.0], IRON,
              r=[-0.55, math.pi / 2.0 - a, 0.0], collide=False, material="metal")
    b.sphere([wx, y + 10.6, wz], [1.0, 1.0, 1.0], GOLD, collide=False, material="metal")
    b.add("star", [wx, y + 12.0, wz], [1.8, 1.8, 0.3], GOLD, collide=False, material="metal")
    b.cyl([wx, y + 9.0, wz], [0.5, 3.6, 0.5], OAK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    # ---- the market
    stall(b, -36.5, 4.0, y, "x+", CHERRY, "gol_ginger", "GINGERBREAD")
    stall(b, -36.5, 23.0, y, "x+", "#2f8f6a", "gol_candles", "CANDLES")
    stall(b, -28.5, 28.4, y, "z-", SAPPHIRE, "gol_glass", "FINE GLASS")
    stall(b, 13.0, 28.4, y, "z-", "#d88a2a", "gol_toys", "PUPPETS")
    # the carp tub: supper, still swimming
    b.cyl([-31.0, y + 1.0, 12.6], [5.0, 2.0, 5.0], OAK, decal="gol_barrel")["dw"] = 1
    b.cyl([-31.0, y + 2.02, 12.6], [4.4, 0.08, 4.4], "#2a6a8a", material="glass", alpha=0.7, collide=False)
    b.box([-31.0, y + 3.4, 10.2], [2.6, 1.3, 0.16], TIMBER, collide=False, decal=sign_decal("CARP", "#4c2f20", "#f4e6c2", 2.0))
    b.box([-31.0, y + 1.5, 10.2], [0.3, 3.0, 0.3], TIMBER)
    # the brazier everybody warms their hands at, benches round it
    bx, bz = -17.0, 15.0
    for a in range(3):
        t = a * 2.094
        b.box([bx + math.cos(t) * 0.9, y + 0.8, bz + math.sin(t) * 0.9], [0.24, 1.6, 0.24], IRON, material="metal")
    b.cyl([bx, y + 2.0, bz], [3.0, 1.2, 3.0], IRON, material="metal")
    b.cyl([bx, y + 2.62, bz], [2.6, 0.1, 2.6], EMBER, material="neon", collide=False)
    pool(b, bx, bz, y, 9.0, "gol_fireglow")
    bench(b, bx, bz + 5.4, y, "x", snowy=False)
    bench(b, bx - 5.6, bz, y, "z")
    # ---- lamps, drifts, barrels, a cart of firewood
    for x, z in ((-40.6, 12.0), (-26.0, 5.0), (-8.6, 24.6), (14.0, 11.0), (-24.4, 24.0), (20.4, 25.6)):
        post_lamp(b, x, z, y)
    for x, z, w, d in ((-42.0, 29.8, 3.2, 1.6), (-31.0, 0.6, 7.0, 1.6), (6.0, 30.6, 7.0, 1.4), (30.6, 29.0, 3.4, 3.0),
                       (-12.0, -0.8, 2.6, 1.2), (-40.0, -0.4, 5.0, 1.8), (30.8, 1.6, 3.0, 5.0)):
        drift(b, x, z, y, w, d)
    barrel(b, -22.6, 30.6, y, snowy=True)
    barrel(b, -24.9, 30.3, y, 2.6, snowy=True)
    crate(b, -41.8, 26.8, y, 2.4, snowy=True)
    # the handcart, its load of logs
    cx, cz = 19.4, 2.6 + 6.6
    b.box([cx, y + 2.3, cz - 0.4], [5.6, 0.4, 3.0], OAK)
    b.box([cx, y + 3.4, cz - 0.4], [5.0, 1.8, 2.4], OAK, decal="gol_logs")["dw"] = 1
    b.box([cx, y + 4.42, cz - 0.4], [4.8, 0.24, 2.3], SNOW, collide=False)
    for dz in (-2.0, 1.2):
        b.cyl([cx + 0.6, y + 1.3, cz + dz], [2.6, 0.3, 2.6], TIMBER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([cx, y + 1.1, cz - 0.4], [1.0, 2.0, 2.4], TIMBER)


# ================================================== houses with an inside
WICKS: List[Tuple[float, float, float]] = []
Hole = Tuple[float, float, float, float, str]


def _door(a: float, c: float, y: float, h: float = DOOR) -> Hole:
    return (a, c, y, y + h, "door")


def _win(a: float, c: float, y0: float, y1: float) -> Hole:
    return (a, c, y0, y1, "win")


def _open(a: float, c: float, y0: float, y1: float) -> Hole:
    return (a, c, y0, y1, "open")


def _walls(trim: str, frame: str = "") -> Walls:
    w = Walls(trim, frame or trim)
    w.proud = 0.08
    w.trim_from_door = True
    return w


def shell(w: Walls, r: Rect, y0: float, y1: float, colour: str, south: Sequence[Hole] = (), north: Sequence[Hole] = (),
          west: Sequence[Hole] = (), east: Sequence[Hole] = ()) -> None:
    """A house's four outside walls."""
    x0, x1, z0, z1 = r
    w.add("x", z1 - T / 2.0, x0, x1, y0, y1, colour, south, t=T, out=1)
    w.add("x", z0 + T / 2.0, x0, x1, y0, y1, colour, north, t=T, out=-1)
    w.add("z", x0 + T / 2.0, z0 + T, z1 - T, y0, y1, colour, west, t=T, out=-1)
    w.add("z", x1 - T / 2.0, z0 + T, z1 - T, y0, y1, colour, east, t=T, out=1)


def inside(r: Rect, t: float = T) -> Rect:
    return (r[0] + t, r[1] - t, r[2] + t, r[3] - t)


def sills(b: ArenaArea, w: Walls) -> None:
    """Snow on the outside sill and hood of every window above the lane."""
    for wall in w.walls:
        for a, c, bottom, top, kind in wall["holes"]:
            if kind != "win" or wall["t"] < T:
                continue
            k = wall["at"] + wall["out"] * (wall["t"] / 2.0 + 0.2)
            for y in (bottom + 0.05, top + 0.5):
                p = [k, y + 0.1, (a + c) / 2.0] if wall["axis"] == "z" else [(a + c) / 2.0, y + 0.1, k]
                s = [0.4, 0.2, c - a + 0.7] if wall["axis"] == "z" else [c - a + 0.7, 0.2, 0.4]
                b.box(p, s, SNOW, collide=False)


def beams(b: ArenaArea, r: Rect, y: float, axis: str = "z", every: float = 4.0, colour: str = TIMBER, d: float = 0.6,
          skip: Sequence[Rect] = ()) -> None:
    """Beams under a ceiling whose underside is ``y``, running along ``axis``."""
    x0, x1, z0, z1 = r
    lo, hi = (x0, x1) if axis == "z" else (z0, z1)
    n = max(1, int((hi - lo) / every))
    for k in range(n):
        u = lo + (hi - lo) * (k + 0.5) / n
        strip = (u - 0.35, u + 0.35, z0, z1) if axis == "z" else (x0, x1, u - 0.35, u + 0.35)
        for a0, a1, c0, c1 in carve(strip, list(skip)):
            if (a1 - a0) > 0.5 and (c1 - c0) > 0.5:
                b.box([(a0 + a1) / 2.0, y - d / 2.0 - 0.03, (c0 + c1) / 2.0], [a1 - a0, d, c1 - c0], colour, collide=False)


def candle(b: ArenaArea, x: float, z: float, y: float, h: float = 0.8, colour: str = "#f4ead0") -> None:
    """A candle on a dish, its wick for the flames."""
    b.cyl([x, y + 0.06, z], [0.7, 0.12, 0.7], BRASS, collide=False, material="metal")
    b.cyl([x, y + 0.1 + h / 2.0, z], [0.3, h, 0.3], colour, collide=False)
    WICKS.append((x, y + 0.1 + h, z))


def chandel(b: ArenaArea, x: float, z: float, ceil: float, drop: float = 3.0, arms: int = 6, r: float = 1.7) -> None:
    """A cartwheel of candles on a chain."""
    b.cyl([x, ceil - drop / 2.0, z], [0.14, drop, 0.14], IRON, collide=False, material="metal")
    b.add("torus", [x, ceil - drop, z], [r * 2.5, 1.0, r * 2.5], TIMBER, collide=False)
    for yaw in (0.0, math.pi / 2.0):
        b.box([x, ceil - drop, z], [r * 2.0, 0.2, 0.3], TIMBER, r=[0.0, yaw, 0.0], collide=False)
    for k in range(arms):
        a = k * math.tau / arms
        px, pz = x + math.cos(a) * r, z + math.sin(a) * r
        b.cyl([px, ceil - drop + 0.45, pz], [0.24, 0.6, 0.24], "#f4ead0", collide=False)
        WICKS.append((px, ceil - drop + 0.75, pz))


def shelf(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: float, decal: str, colour: str = OAK,
          d: float = 1.4, tile: float = 5.0) -> None:
    """A wall of shelves with what is on them, standing against the wall face
    ``at`` that looks ``side``."""
    ox, oz = OUT[side]
    k = at + (ox + oz) * d / 2.0
    b.box([k, y + h / 2.0, u] if ox else [u, y + h / 2.0, k], [d, h, w] if ox else [w, h, d], colour)
    n = max(1, int(round(w / tile)))
    for i in range(n):
        on(b, side, at + (ox + oz) * d, u - w / 2.0 + (i + 0.5) * w / n, y + h / 2.0, w / n - 0.2, h - 0.5, 0.06, colour,
           decal=decal)
    p = [k, y + h + 0.15, u] if ox else [u, y + h + 0.15, k]
    b.box(p, [d + 0.3, 0.3, w + 0.3] if ox else [w + 0.3, 0.3, d + 0.3], TIMBER, collide=False)


def flask(b: ArenaArea, x: float, z: float, y: float, colour: str, s: float = 1.0, glow: bool = True) -> None:
    """A round-bellied flask with something bright in it."""
    b.sphere([x, y + 0.5 * s, z], [1.0 * s, 1.0 * s, 1.0 * s], "#dff2ff", material="glass", alpha=0.45, collide=False)
    b.sphere([x, y + 0.42 * s, z], [0.82 * s, 0.66 * s, 0.82 * s], colour, material="neon" if glow else "", collide=False)
    b.cyl([x, y + 1.2 * s, z], [0.26 * s, 0.7 * s, 0.26 * s], "#dff2ff", material="glass", alpha=0.6, collide=False)
    b.cyl([x, y + 1.6 * s, z], [0.3 * s, 0.2 * s, 0.3 * s], OAK_LIGHT, collide=False)


def hearth(b: ArenaArea, side: str, at: float, u: float, y: float, w: float = 7.0, h: float = 6.4, d: float = 2.4,
           stone: str = STONE, flue: float = 0.0) -> Tuple[float, float, float]:
    """A big stone fireplace against a wall, its fire burning; returns where
    the flames are."""
    ox, oz = OUT[side]
    way = ox + oz

    def bx(u0: float, u1: float, y0: float, y1: float, d0: float, d1: float, c: str, solid: bool = True, **kw: Any
           ) -> None:
        k = at + way * (d0 + d1) / 2.0
        p = [k, y + (y0 + y1) / 2.0, u + (u0 + u1) / 2.0] if ox else [u + (u0 + u1) / 2.0, y + (y0 + y1) / 2.0, k]
        s = [d1 - d0, y1 - y0, u1 - u0] if ox else [u1 - u0, y1 - y0, d1 - d0]
        b.box(p, s, c, collide=solid, **kw)
    j = w / 2.0
    bx(-j, -j + 1.3, 0.0, h - 1.8, 0.0, d, stone)
    bx(j - 1.3, j, 0.0, h - 1.8, 0.0, d, stone)
    bx(-j - 0.3, j + 0.3, h - 1.8, h, 0.0, d + 0.3, stone)
    bx(-j - 0.5, j + 0.5, h, h + 0.4, 0.0, d + 0.6, TIMBER)
    bx(-j + 1.3, j - 1.3, 0.0, h - 1.8, 0.0, 0.2, "#1a1418")
    bx(-j + 1.3, j - 1.3, 0.0, 0.5, 0.2, d - 0.2, "#2a2024")
    bx(-j + 1.8, j - 1.8, 0.5, 0.9, 0.6, d - 0.8, EMBER, False, material="neon")
    if flue:
        bx(-j + 1.0, j - 1.0, h + 0.4, flue, 0.0, d * 0.7, stone)
    k = at + way * d * 0.5
    return (k, y + 0.9, u) if ox else (u, y + 0.9, k)


FIRES: List[Tuple[float, float, float]] = []


def _rug(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, colour: str, decal: str = "gol_rug") -> None:
    part = b.box([x, y + 0.075, z], [w, 0.05, d], colour, collide=False, decal=decal)
    part["dw"] = 1


# ------------------------------------------------------------ the inn
def _inn(b: ArenaArea) -> None:
    """At the Two Suns: the taproom and the kitchen on the Lower Lane, the
    long room and a bedroom on the square, the cellar stair to the tunnels."""
    r, inner = INN, inside(INN)
    x0, x1, z0, z1 = r
    top, eave = 24.6, 25.4
    well = (-28.5, -23.0, 34.5, 45.2)
    w = _walls(OAK, OAK)
    lo, hi = LOW + 3.4, LOW + 7.2
    up0, up1 = SQ + 3.2, SQ + 7.0
    shell(w, r, LOW, eave, "#f0c868",
          south=[_door(-38.0, -32.4, LOW), _win(-45.6, -41.4, lo, hi), _win(-51.6, -48.4, lo, hi)] +
                [_win(x, x + 3.2, up0, up1) for x in (-57.0, -45.6, -39.0, -32.4)],
          north=[_open(-58.0, -52.0, LOW, 9.6), _door(-41.0, -35.4, SQ), _win(-57.0, -53.8, up0, up1),
                 _win(-32.6, -29.4, up0, up1)],
          east=[_win(38.0, 41.2, up0, up1)])
    w.add("z", -47.0, z0 + T, z1 - T, LOW, SQ - 0.6, "#e8dcc0", [_door(43.0, 48.4, LOW)])
    w.add("z", -47.0, z0 + T, z1 - T, SQ, top, "#e8dcc0", [_door(41.0, 46.4, SQ)])
    w.build(b)
    sills(b, w)
    # ---- the floors, the stairs
    for piece in carve(inner, [well]):
        slab(b, piece, SQ, 0.6, OAK)
    slab(b, inner, top + 0.6, 0.6, OAK)
    climb(b, "z", 46.5, 34.5, -28.5, -23.0, LOW, SQ, OAK, LOW, offs=(1.2, 0.4))
    flight_rail(b, "z", -28.3, 46.5, 34.5, LOW, SQ, TIMBER, cap=BRASS, rise=1.25)
    rail(b, "z", -28.8, 36.6, 45.5, SQ, OAK, cap=BRASS, screen=2.2)
    rail(b, "x", 45.5, -28.5, -23.0, SQ, OAK, cap=BRASS, screen=2.2)
    climb(b, "z", 34.0, 41.5, -58.0, -52.0, 0.0, LOW, STONE_DARK, 0.0, offs=(3.0, 1.9))
    rail(b, "z", -51.7, 33.0, 41.5, LOW, OAK, cap=IRON)
    rail(b, "z", -58.5, 33.0, 41.5, LOW, OAK, cap=IRON, t=1.0)
    # ---- the rooms' paint
    kitchen = (inner[0], -47.0 - H, inner[2], inner[3])
    tap = (-47.0 + H, inner[1], inner[2], inner[3])
    paint_room(b, w, kitchen, LOW, SQ - 0.6, "#e8dcc0", floor=TERRA, decal="gol_floortiles", ceil="#d8c4a0",
               floor_skip=[SH_INN])
    paint_room(b, w, tap, LOW, SQ - 0.6, "#e0a850", floor=OAK, decal="gol_planks", ceil="#c89a5a", ceil_skip=[well])
    paint_room(b, w, (inner[0], -47.0 - H, inner[2], inner[3]), SQ, top, "#7aa8c8", floor=OAK_LIGHT, decal="gol_planks",
               ceil="#e8dcc0")
    paint_room(b, w, tap, SQ, top, "#d8745a", floor=OAK, decal="gol_planks", ceil="#e8c890", floor_skip=[well])
    beams(b, kitchen, SQ - 0.6, "x", 4.6)
    beams(b, tap, SQ - 0.6, "x", 4.0, skip=[well])
    beams(b, tap, top, "z", 4.6)
    # ---- the roof, and the front of it
    pitch(b, r, eave, 10.5, "x", TILE, gable="#f0c868", seg=9.5)
    for x in (-52.0, -41.0, -30.0):
        dormer(b, "z+", 47.6, x, eave + 2.0, "#f0c868", TILE, d=5.0, dark=x == -41.0)
        dormer(b, "z-", 34.4, x + 2.0, eave + 2.0, "#f0c868", TILE, d=5.0, dark=x == -52.0)
    chimney(b, -48.6, 38.0, eave + 5.0, 9.0)
    chimney(b, -26.0, 44.0, eave + 3.0, 9.0)
    for side, at, y in (("z+", z1, LOW + 9.6), ("z-", z0, SQ + 9.4)):
        on(b, side, at, (x0 + x1) / 2.0, y if side == "z+" else y - 0.2, x1 - x0, 0.5, 0.14, OAK)
        for u in (x0 + 0.5, -47.0, x1 - 0.5):
            on(b, side, at, u, (LOW + eave) / 2.0 if side == "z+" else (SQ + eave) / 2.0, 0.9,
               eave - (LOW if side == "z+" else SQ), 0.045, OAK)
    # the two suns, on a bracket over each door
    for side, at, u, y in (("z+", z1, -29.4, LOW + 11.6), ("z-", z0, -44.6, SQ + 7.6)):
        on(b, side, at, u, y, 3.4, 3.4, 0.24, TIMBER, solid=False)
        on(b, side, at, u, y, 3.0, 3.0, 0.06, SKYBLUE, proud=0.24, decal="gol_suns")
    on(b, "z+", z1, -36.0, LOW + 11.6, 9.4, 1.7, 0.16, TIMBER,
       decal=sign_decal("AT THE TWO SUNS", "#4c2f20", "#f4c430", 5.6))
    LAMPS.append(lantern_arm(b, "z+", z1, -39.6, LOW + 8.4))
    LAMPS.append(lantern_arm(b, "z-", z0, -34.0, SQ + 8.0))
    pool(b, -35.2, 53.4, LOW, 6.0)
    pool(b, -38.2, 29.4, SQ, 6.0)
    # ---- the taproom: two long tables, the bar and its barrels, the hearth
    y = LOW
    FIRES.append(hearth(b, "x+", -47.0 + H, 38.0, y, 7.0, 6.4, flue=SQ - 0.6 - y))
    for z in (36.6, 42.8):
        table(b, -36.4, z, y, 9.0, 2.6, OAK_LIGHT)
        bench(b, -36.4, z + 2.3, y, "x", 8.4)
        if z > 40.0:
            bench(b, -36.4, z - 2.3, y, "x", 8.4)
        candle(b, -38.6, z, y + 3.0)
        candle(b, -34.0, z + 0.2, y + 3.0, 0.5)
    b.box([-42.4, y + 1.7, 48.0], [5.6, 3.4, 1.6], OAK, decal="gol_panel")
    b.box([-42.4, y + 3.5, 48.0], [6.0, 0.24, 2.0], OAK_LIGHT)
    for k in range(3):
        barrel(b, -45.6 + k * 2.4, 34.4, y, 2.6, r=2.2)
    shelf(b, "z+", 33.0 + 0.05, -31.4, y + 0.0, 4.6, 8.0, "gol_mugs", OAK, 1.2, 4.6)
    chandel(b, -36.4, 39.8, SQ - 0.6, 1.9)
    wall_pic(b, "x+", -23.0, 47.6, y + 7.4, 2.0, 2.4, "gol_portrait")
    # ---- the kitchen: the range, the spit, the sink with somebody small at it
    y = LOW
    FIRES.append(hearth(b, "z-", inner[3], -55.4, y, 6.4, 6.0, 2.2, BRICKRED, flue=SQ - 0.6 - y))
    b.box([-49.9, y + 1.5, 48.1], [4.6, 3.0, 1.7], OAK)
    b.box([-49.9, y + 3.1, 48.1], [4.8, 0.2, 1.8], STONE)
    b.box([-49.9, y + 3.26, 48.0], [2.6, 0.12, 1.2], "#8fc4e0", collide=False, material="glass", alpha=0.8)
    table(b, -49.6, 37.0, y, 3.0, 6.0, OAK_LIGHT)
    for k, c in enumerate(("#d8a83a", "#c8683a", "#7a9a4a", "#e8d8a8")):
        b.sphere([-49.8 + (k % 2) * 0.8, y + 3.34, 34.8 + k * 1.2], [0.8, 0.7, 0.8], c, collide=False)
    for k in range(4):
        b.cyl([-47.9, y + 7.2, 34.6 + k * 1.3], [0.24, 1.0, 0.7], COPPER, r=[0.0, 0.0, math.pi / 2.0], collide=False,
              material="metal")
    # ---- upstairs: the long room, laid for a feast that nobody dares start
    y = SQ
    table(b, -39.0, 46.0, y, 11.0, 3.0, OAK)
    b.box([-39.0, y + 3.03, 46.0], [10.6, 0.05, 2.6], CREAM, collide=False)
    bench(b, -39.0, 43.4, y, "x", 9.6)
    for x in (-42.6, -39.0, -35.4):
        candle(b, x, 46.0, y + 3.0, 1.0)
        b.cyl([x + 1.5, y + 3.12, 45.6], [1.1, 0.1, 1.1], "#c8ccd4", collide=False, material="metal")
    b.sphere([-40.8, y + 3.5, 46.2], [1.5, 1.0, 1.1], "#b8682a", collide=False)       # the goose
    chandel(b, -36.0, 40.4, top, 2.6)
    _rug(b, -38.6, 38.6, y, 9.0, 6.0, CHERRY)
    shelf(b, "x+", -47.0 + H, 36.0, y, 5.0, 8.0, "gol_mugs", OAK, 1.2)
    # ---- the bedroom: the best bed in the house, a clay footstep in the rug
    stamp(b, fx.bed("#3a5ab8", 6.6, 8.4), -54.6, 37.3, y, 0)
    for dx in (-3.1, 3.1):
        b.box([-54.6 + dx, y + 4.4, 41.2], [0.4, 8.8, 0.4], TIMBER)
    b.box([-54.6, y + 8.9, 37.4], [7.0, 0.3, 8.2], "#3a5ab8", collide=False, decal="gol_starfloor")["dw"] = 1
    stamp(b, fx.wardrobe(OAK, 5.0, 8.0, 2.4), -55.8, 47.7, y, 2)
    _rug(b, -51.0, 45.0, y, 5.0, 5.0, "#7a4a9a", "gol_rug")
    candle(b, -50.2, 34.4, y + 3.0)
    b.box([-50.2, y + 1.5, 34.4], [1.8, 3.0, 1.8], OAK)



# ----------------------------------------------------- the puppet theatre
def _theatre(b: ArenaArea) -> None:
    """The puppet theatre: benches and a painted stage on the Lower Lane, and
    over it on the square the shop where the puppets are carved."""
    r, inner = THEATRE, inside(THEATRE)
    x0, x1, z0, z1 = r
    top, eave = 24.6, 25.4
    wall = "#a83a5a"
    well = (-9.0, -3.5, 36.8, 46.3)
    w = _walls(GOLD, GOLD)
    up0, up1 = SQ + 3.2, SQ + 7.0
    shell(w, r, LOW, eave, wall,
          south=[_door(-1.6, 4.0, LOW)] + [_win(x, x + 3.0, up0, up1) for x in (-7.2, -0.6, 6.0)],
          north=[_door(1.0, 6.6, SQ), _win(-7.6, -4.4, up0, up1), _win(8.2, 10.6, up0, up1)],
          west=[_win(38.0, 41.0, up0, up1)])
    w.build(b)
    sills(b, w)
    for piece in carve(inner, [well]):
        slab(b, piece, SQ, 0.6, OAK)
    slab(b, inner, top + 0.6, 0.6, OAK)
    climb(b, "z", 35.5, 46.3, -9.0, -3.5, LOW, SQ, OAK, LOW, offs=(1.2, 1.3))
    flight_rail(b, "z", -3.7, 35.5, 46.3, LOW, SQ, TIMBER, cap=GOLD, rise=1.25)
    rail(b, "z", -3.2, 36.5, 46.2, SQ, OAK, cap=GOLD, screen=2.2)
    rail(b, "x", 36.5, -9.0, -3.5, SQ, OAK, cap=GOLD, screen=2.2)
    paint_room(b, w, inner, LOW, SQ - 0.6, "#8a2440", floor=OAK, decal="gol_planks", ceil="#5a2038", ceil_skip=[well])
    paint_room(b, w, inner, SQ, top, "#d8b878", floor=OAK_LIGHT, decal="gol_planks", ceil="#c8a060", floor_skip=[well])
    beams(b, inner, top, "z", 4.8)
    # ---- the stage: its boards, the proscenium, the painted cloth behind
    y = LOW
    sx = 4.6
    b.box([(sx + 11.0) / 2.0, y + 0.8, 41.0], [11.0 - sx, 1.6, 16.0], OAK_LIGHT)
    tiled(b, (sx, 11.0, 33.0, 49.0), y + 1.6, OAK_LIGHT, "gol_planks", 5.4)
    for za, zc in ((33.0, 35.6), (46.4, 49.0)):
        b.box([sx + 0.4, (y + 1.6 + SQ - 0.6) / 2.0, (za + zc) / 2.0], [0.8, SQ - 0.6 - y - 1.6, zc - za], "#6a1a30")
        on(b, "x-", sx, (za + zc) / 2.0, y + 6.0, 1.7, 7.6, 0.12, GOLD, decal="gol_scroll")
    b.box([sx + 0.4, y + 9.4 - 0.9, 41.0], [0.8, 1.8, 10.8], "#6a1a30")
    on(b, "x-", sx, 41.0, y + 8.5, 10.6, 1.6, 0.14, GOLD, decal="gol_scroll")
    for s in (-1, 1):                                  # the curtains, drawn back
        for k in range(3):
            b.box([sx + 1.3 + 0.12 * k, y + 5.6, 41.0 + s * (4.9 - k * 0.55)], [0.5, 8.0 - 0.02 * k, 0.6], CHERRY if k % 2 else "#a02038",
                  collide=False)
    on(b, "x-", 10.95, 41.0, y + 6.0, 11.6, 8.0, 0.05, SKYBLUE, decal="gol_scene")
    for k, z in enumerate((36.6, 39.5, 42.5, 45.4)):   # the footlights
        b.box([sx + 0.35, y + 1.85, z], [0.5, 0.5, 0.8], BRASS, collide=False, material="metal")
        WICKS.append((sx + 0.5, y + 2.1, z))
    # ---- the house: benches, a rug, bills on the wall
    for x in (-1.6, 1.8):
        bench(b, x, 41.4, y, "z", 11.4, CHERRY)
    _rug(b, -1.6, 34.9, y, 6.0, 3.0, "#d8a83a", "gol_rug")
    wall_pic(b, "z-", 33.0, 1.6, y + 5.4, 3.2, 4.2, "gol_poster")
    chandel(b, 0.4, 41.0, SQ - 0.6, 1.9, 5, 1.3)
    # ---- upstairs: the carver's bench, limbs on hooks, puppets hung in rows
    y = SQ
    table(b, 5.6, 46.6, y, 7.4, 2.6, OAK)
    for k in range(4):
        b.box([3.2 + k * 1.4, y + 3.2, 46.4 + (k % 2) * 0.6], [0.4, 0.4, 1.2], PINE, collide=False)
    b.sphere([7.8, y + 3.5, 46.4], [1.0, 1.1, 1.0], PINE, collide=False)
    b.box([9.6, y + 1.5, 36.0], [2.2, 3.0, 5.0], OAK)
    b.box([9.6, y + 3.1, 36.0], [2.4, 0.2, 5.2], OAK_LIGHT)
    shelf(b, "x-", 11.0, 41.6, y, 5.0, 8.0, "gol_masks", OAK, 1.2)
    for x in (0.6, 4.2):
        b.box([x, y + 8.2, 41.0], [0.3, 0.3, 9.0], TIMBER, collide=False)
        for z in (36.8, 45.2):
            b.box([x, y + 8.8, z], [0.16, 1.2, 0.16], IRON, collide=False, material="metal")
    candle(b, 4.0, 47.2, y + 3.0)
    # ---- the roof and both fronts
    pitch(b, r, eave, 9.4, "z", TILE_DARK, gable=wall, ends=())
    stepped(b, "z-", z0, x0 + 0.1, x1 - 0.1, eave, 10.6, wall, GOLD, n=5, eye="gol_mask")
    stepped(b, "z+", z1, x0 + 0.1, x1 - 0.1, eave, 10.6, wall, GOLD, n=5, eye="gol_mask")
    chimney(b, -4.0, 39.0, eave + 4.0, 8.0)
    for side, at, yb in (("z+", z1, LOW), ("z-", z0, SQ)):
        for u in (x0 + 0.5, x1 - 0.5):
            on(b, side, at, u, (yb + eave) / 2.0, 0.9, eave - yb, 0.045, GOLD)
        on(b, side, at, 1.0, eave - 0.4, 21.6, 0.7, 0.5, GOLD)
    on(b, "z+", z1, 1.0, SQ - 0.4, 21.6, 0.5, 0.4, GOLD)
    on(b, "z+", z1, 1.2, LOW + 9.2, 14.0, 1.5, 0.2, "#4a1024", proud=0.0,
       decal=sign_decal("PUPPET THEATRE", "#4a1024", "#f4c430", 9.3))
    on(b, "z+", z1, 7.6, LOW + 4.4, 3.6, 5.0, 0.08, CREAM, decal="gol_poster")
    on(b, "z+", z1, -6.0, LOW + 4.4, 3.6, 5.0, 0.08, CREAM, decal="gol_poster")
    on(b, "z-", z0, 3.8, SQ + 9.0, 7.0, 0.9, 0.16, "#4a1024", decal=sign_decal("PUPPETS CARVED", "#4a1024", "#f4c430", 7.7))
    LAMPS.append(lantern_arm(b, "z+", z1, -3.4, LOW + 7.6))
    LAMPS.append(lantern_arm(b, "z-", z0, -0.6, SQ + 7.4))
    pool(b, 1.2, 53.6, LOW, 6.0)
    pool(b, 3.8, 29.4, SQ, 5.0)


# ------------------------------------------------------------ the apothecary
def _apothecary(b: ArenaArea) -> None:
    """The apothecary: the shop on the square, all drawers and coloured glass;
    the still room under it on the Lower Lane, and its cellar stair."""
    r, inner = APOTHECARY, inside(APOTHECARY)
    x0, x1, z0, z1 = r
    top, eave = 25.0, 25.8
    wall = "#3f9a7a"
    well = (25.5, 31.0, 34.5, 44.2)
    w = _walls("#e8dcc0", "#e8dcc0")
    up0, up1 = SQ + 3.2, SQ + 7.4
    shell(w, r, LOW, eave, wall,
          south=[_door(14.0, 19.6, LOW), _win(23.0, 27.4, LOW + 3.4, LOW + 7.2)] +
                [_win(x, x + 3.2, up0, up1) for x in (14.4, 20.4, 26.6)],
          north=[_open(14.0, 20.0, LOW, 9.6), _door(17.6, 23.2, SQ), _win(13.6, 16.4, up0, up1)],
          east=[_win(38.0, 42.6, up0, up1)])
    w.build(b)
    sills(b, w)
    for piece in carve(inner, [well]):
        slab(b, piece, SQ, 0.6, OAK)
    slab(b, inner, top + 0.6, 0.6, OAK)
    climb(b, "z", 45.3, 34.5, 25.5, 31.0, LOW, SQ, OAK, LOW, offs=(1.9, 0.6))
    flight_rail(b, "z", 25.7, 45.3, 34.5, LOW, SQ, TIMBER, cap=BRASS, rise=1.25)
    rail(b, "z", 25.2, 36.6, 44.5, SQ, OAK, cap=BRASS, screen=2.2)
    rail(b, "x", 44.5, 25.5, 31.0, SQ, OAK, cap=BRASS, screen=2.2)
    climb(b, "z", 34.0, 41.5, 14.0, 20.0, 0.0, LOW, STONE_DARK, 0.0, offs=(3.0, 1.9))
    rail(b, "z", 20.3, 33.0, 41.5, LOW, OAK, cap=IRON)
    rail(b, "z", 13.5, 33.0, 41.5, LOW, OAK, cap=IRON, t=1.0)
    paint_room(b, w, inner, LOW, SQ - 0.6, "#c8b89a", floor=STONE_DARK, decal="gol_flags", ceil="#a8947a",
               floor_skip=[SH_APO], ceil_skip=[well])
    paint_room(b, w, inner, SQ, top, "#d8e4c0", floor=OAK, decal="gol_chequer", ceil="#e8e0c8", floor_skip=[well])
    beams(b, inner, SQ - 0.6, "x", 4.0, skip=[well])
    beams(b, inner, top, "z", 4.4)
    # ---- the shop: drawers to the ceiling, jars, the counter and the scales
    y = SQ
    shelf(b, "x+", 13.0, 41.6, y, 13.0, 8.6, "gol_drawers", OAK, 1.3, 4.4)
    shelf(b, "z-", 49.0, 19.0, y, 8.0, 8.6, "gol_jars", OAK, 1.3, 4.0)
    b.box([18.6, y + 1.7, 42.6], [2.0, 3.4, 7.4], OAK, decal="gol_panel")["dw"] = 1
    b.box([18.6, y + 3.5, 42.6], [2.5, 0.24, 7.8], STONE)
    for k, c in enumerate((RUBY, EMERALD, SAPPHIRE, "#f4a030")):
        flask(b, 18.5, 40.0 + k * 1.1, y + 3.62, c, 0.8)
    b.cyl([18.6, y + 4.2, 45.4], [0.14, 1.2, 0.14], BRASS, collide=False, material="metal")
    b.box([18.6, y + 4.8, 45.4], [0.12, 0.12, 1.8], BRASS, collide=False, material="metal")
    for dz in (-0.8, 0.8):
        b.cyl([18.6, y + 4.4, 45.4 + dz], [0.7, 0.7, 0.7], BRASS, collide=False, material="metal")
    # in the window: three great show flasks, ruby, emerald and amber, for the lane to see
    b.box([29.8, y + 1.6, 47.6], [2.0, 3.2, 2.6], OAK)
    for k, (c, z) in enumerate(((RUBY, 47.0), (EMERALD, 48.2))):
        flask(b, 29.8, z, y + 3.2, c, 1.1)
    for k, x in enumerate((15.0, 21.0, 27.2)):
        b.box([x + 0.6, y + 2.7, 48.5], [3.0, 0.3, 1.0], OAK)
        flask(b, x + 0.6, 48.5, y + 2.85, [SAPPHIRE, "#f4a030", AMETHYST][k], 1.0)
    for x in (22.0, 24.2):
        b.box([x, y + 7.8, 38.0], [0.2, 0.2, 8.0], TIMBER, collide=False)
        for z in (35.0, 37.0, 39.0, 41.0):
            b.box([x, y + 7.1, z], [0.5, 1.3, 0.4], ["#6a9a3a", "#b89a4a", "#8a5a8a", "#4a7a3a"][int(z) // 2 % 4], collide=False)
            b.box([x, y + 8.9, z], [0.1, 2.0, 0.1], TIMBER, collide=False)
    # ---- the still room: the great copper still, herbs, mortars, the cellar stair
    y = LOW
    shelf(b, "x-", 31.0, 47.4, y, 2.6, 8.0, "gol_jars", OAK, 1.0, 2.6)
    FIRES.append(hearth(b, "z+", 33.0, 23.0, y, 4.8, 5.4, 1.8, flue=SQ - 0.6 - y))
    b.cyl([23.0, y + 1.0, 38.2], [3.4, 2.0, 3.4], BRICKRED, decal="gol_bricks")["dw"] = 1
    b.sphere([23.0, y + 3.4, 38.2], [3.2, 3.2, 3.2], COPPER, material="metal")
    b.cone([23.0, y + 5.6, 38.2], [1.6, 2.0, 1.6], COPPER, material="metal", collide=False)
    b.cyl([23.0, y + 6.4, 39.8], [0.4, 3.4, 0.4], COPPER, r=[1.05, 0.0, 0.0], collide=False, material="metal")
    table(b, 23.8, 41.8, y, 2.2, 3.0, OAK)
    flask(b, 23.8, 40.9, y + 3.0, "#a8e030", 0.8)
    b.cyl([23.8, y + 3.4, 42.0], [1.0, 0.8, 1.0], STONE, collide=False)
    b.box([24.0, y + 4.0, 42.0], [0.2, 1.1, 0.2], OAK_LIGHT, r=[0.3, 0.0, 0.3], collide=False)
    candle(b, 23.8, 42.9, y + 3.0)
    # ---- the roof and both fronts
    pitch(b, r, eave, 9.8, "x", SLATE, gable=wall, ends=(1,))
    dormer(b, "z-", 34.4, 17.4, eave + 2.0, wall, SLATE, d=5.0)
    dormer(b, "z-", 34.4, 26.6, eave + 2.0, wall, SLATE, d=5.0, dark=True)
    dormer(b, "z+", 47.6, 22.0, eave + 2.0, wall, SLATE, d=5.0)
    chimney(b, 23.0, 38.6, eave + 5.0, 8.0)
    for side, at, yb in (("z+", z1, LOW), ("z-", z0, SQ), ("x+", x1, SQ)):
        u0, u1 = (x0, x1) if side[0] == "z" else (z0, z1)
        for u in (u0 + 0.5, u1 - 0.5):
            on(b, side, at, u, (yb + eave) / 2.0, 0.9, eave - yb, 0.045, CREAM)
        on(b, side, at, (u0 + u1) / 2.0, eave - 0.4, u1 - u0 - 0.1, 0.7, 0.5, CREAM)
    on(b, "z+", z1, 22.0, SQ - 0.4, 19.8, 0.5, 0.4, CREAM)
    for side, at, u, y in (("z+", z1, 21.4, LOW + 9.0), ("z-", z0, 26.8, SQ + 5.0)):
        on(b, side, at, u, y, 3.4, 3.4, 0.24 if y > SQ + 6.0 or side == "z+" else 0.05, TIMBER)
        on(b, side, at, u, y, 3.0, 3.0, 0.06 if side == "z+" else 0.04, CREAM, proud=0.24 if side == "z+" else 0.045,
           decal="gol_unicorn")
    on(b, "z-", z0, 20.4, SQ + 9.2, 7.6, 1.0, 0.16, "#1f4a3a", decal=sign_decal("APOTHECARY", "#1f4a3a", "#f4e6c2", 7.6))
    LAMPS.append(lantern_arm(b, "z+", z1, 21.2, LOW + 7.2))
    LAMPS.append(lantern_arm(b, "z-", z0, 24.6, SQ + 7.8))
    pool(b, 16.8, 53.4, LOW, 5.0)
    pool(b, 20.4, 29.4, SQ, 5.0)


# ============================================== the library and the golem's attic
ATTIC = (-41.0, -19.0, -25.0, -3.0)
EAVE, RIDGE, RIDGE_X = 41.5, 56.0, -30.0
LSTAIR = (-34.6, -29.1, -17.0, -5.0)               # library, 15 to 25: lane x0, x1; top z, foot z
ASTAIR = (-33.6, -22.0, -25.0, -19.5)              # and 25 to the attic: top x, foot x; lane z0, z1
GDOOR = (-9.7, -3.2)                               # the golem's own door (z), 12.6 high
GOLEM_SEAT = (-31.0, -13.4)                        # where it sits (x, z)


def slope(b: ArenaArea, xa: float, ya: float, xb: float, yb: float, z0: float, z1: float, t: float, colour: str,
          decal: str = "", seg: float = 8.0, lift: float = 0.0) -> None:
    """A leaning slab from (xa, ya) to (xb, yb), between z0 and z1: a rafter's
    line, a roof seen from both sides.  Only a picture: what stops a body is
    built beside it."""
    ang = math.atan2(yb - ya, xb - xa)
    length = math.hypot(xb - xa, yb - ya)
    nx, ny = -math.sin(ang), math.cos(ang)
    if ny < 0:
        nx, ny = -nx, -ny
    cx, cy = (xa + xb) / 2.0 + nx * (lift + t / 2.0), (ya + yb) / 2.0 + ny * (lift + t / 2.0)
    n = max(1, int(round((z1 - z0) / seg)))
    for i in range(n):
        zc = z0 + (z1 - z0) * (i + 0.5) / n
        part = b.box([cx, cy, zc], [length, t, (z1 - z0) / n], colour, r=[0.0, 0.0, ang], collide=False, decal=decal)
        if decal:
            part["dw"] = 1


def _library(b: ArenaArea) -> None:
    r = LIBRARY
    x0, x1, z0, z1 = r
    wall = "#e6c890"
    xe = GUP[0]                                    # where the attic's side ends and the golem's stair starts
    w = _walls(STONE_DARK, STONE_DARK)
    south = [_door(-26.4, -19.0, SQ, 9.0), _win(-32.6, -29.8, SQ + 3.0, SQ + 8.0)]
    w.add("x", z1 - 0.5, x0, xe, SQ, ROW, wall, south, t=T, out=1)
    w.add("x", z1 - 0.5, xe, x1, SQ, ROW - 0.6, wall, [_win(-16.4, -12.6, SQ + 3.0, SQ + 8.0)], t=T, out=1)
    w.add("x", z1 - 0.5, x0, xe, ROW, EAVE, wall,
          [_win(x, x + 3.0, ROW + 3.2, ROW + 9.0) for x in (-39.4, -31.5, -23.6)], t=T, out=1)
    w.add("x", z0 + 0.5, x0, xe, SQ, ROW, wall, [], t=T, out=-1)
    w.add("x", z0 + 0.5, xe, x1, SQ, ROW - 0.6, wall, [], t=T, out=-1)
    w.add("x", z0 + 0.5, x0, xe, ROW, EAVE, wall,
          [_door(-40.4, -34.8, ROW), _win(-31.6, -28.4, ROW + 3.2, ROW + 7.6), _win(-25.0, -21.8, ROW + 3.2, ROW + 7.6)],
          t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, SQ, EAVE, wall, [_door(-18.8, -13.2, HIGH)], t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, SQ, ROW - 0.6, wall, [_win(-9.0, -5.6, SQ + 3.6, SQ + 8.0)], t=T, out=1)
    w.add("z", xe - 0.5, z0 + T, z1 - T, ROW, 50.4, wall, [_open(GDOOR[0], GDOOR[1], HIGH, HIGH + 12.6)], t=T, out=1)
    # inside: the wall of books that hides the stair, the end of its closet
    w.add("z", -35.0, z0 + T, -8.1, SQ, ROW - 0.6, OAK, [_open(-24.6, -19.2, SQ, SQ + DOOR)])
    w.add("x", -8.4, x0 + T, -35.3, SQ, ROW - 0.6, OAK, [])
    w.build(b)
    sills(b, w)
    # ---- the floors
    inner = inside(r)
    well = (LSTAIR[0], LSTAIR[1], LSTAIR[2], -6.6)
    awell = (ASTAIR[0], -23.6, ASTAIR[2], ASTAIR[3])
    for piece in carve(ATTIC, [well]):
        slab(b, piece, ROW, 0.6, OAK)
    slab(b, (-19.0, xe, z0 + T, z1 - T), ROW, 0.6, STONE_DARK)
    slab(b, (xe, x1, z0, z1), ROW, 0.6, STONE_DARK)
    for piece in carve(ATTIC, [awell]):
        slab(b, piece, HIGH, 0.6, OAK)
    # ---- the stairs: hall to gallery, gallery to attic, and the one behind the books
    climb(b, "z", LSTAIR[3], LSTAIR[2], LSTAIR[0], LSTAIR[1], SQ, ROW, OAK, SQ, offs=(1.2, 1.4))
    flight_rail(b, "z", LSTAIR[1] - 0.2, LSTAIR[3], LSTAIR[2], SQ, ROW, TIMBER, cap=BRASS, rise=1.25)
    rail(b, "z", LSTAIR[1] + 0.3, LSTAIR[2] + 0.1, well[3] + 0.6, ROW, OAK, cap=BRASS, screen=3.0)
    rail(b, "z", LSTAIR[0] - 0.3, LSTAIR[2] + 0.1, well[3] + 0.6, ROW, OAK, cap=BRASS, screen=3.0)
    rail(b, "x", well[3] + 0.3, LSTAIR[0], LSTAIR[1], ROW, OAK, cap=BRASS, screen=3.0)
    climb(b, "x", ASTAIR[1], ASTAIR[0], ASTAIR[2], ASTAIR[3], ROW, HIGH, OAK, ROW, rise=1.5, offs=(1.6, 1.9))
    flight_rail(b, "x", ASTAIR[3] - 0.2, ASTAIR[1], ASTAIR[0], ROW, HIGH, TIMBER, cap=BRASS, rise=1.5)
    rail(b, "x", ASTAIR[3] + 0.3, ASTAIR[0], awell[1] + 0.6, HIGH, OAK, cap=IRON)
    rail(b, "z", awell[1] + 0.3, ASTAIR[2], ASTAIR[3], HIGH, OAK, cap=IRON)
    climb(b, "z", -5.0, -23.0, -41.0, -35.0, 0.0, SQ, STONE_DARK, 0.0, offs=(1.8, 0.8))
    # ---- paint
    hall = (-35.0 + H, x1 - T, z0 + T, z1 - T)
    paint_room(b, w, hall, SQ, ROW - 0.6, "#a8683a", floor=OAK, decal="gol_planks", ceil="#d8b078", ceil_skip=[well])
    paint_room(b, w, (x0 + T, -35.0 - H, z0 + T, -8.4 - H), SQ, ROW - 0.6, "#6a6478", ceil="#5a5468")
    paint_room(b, w, (x0 + T, -35.0 - H, -8.4 + H, z1 - T), SQ, ROW - 0.6, "#a8683a", floor=OAK, decal="gol_planks",
               ceil="#d8b078", sides=("x-", "z-", "z+"))
    paint_room(b, w, ATTIC, ROW, HIGH - 0.6, "#3a7a78", floor=OAK_LIGHT, decal="gol_planks", ceil="#d8b078",
               floor_skip=[well], ceil_skip=[awell])
    beams(b, hall, ROW - 0.6, "z", 4.2, skip=[well])
    beams(b, ATTIC, HIGH - 0.6, "x", 4.4, skip=[awell])
    # ---- the reading hall: books to the ceiling, desks, the great globe
    y = SQ
    shelf(b, "x-", x1 - T, -18.0, y, 13.0, 8.6, "gol_books", OAK, 1.6, 4.4)
    shelf(b, "z+", z0 + T, -21.0, y, 14.0, 8.6, "gol_books", OAK, 1.6, 4.6)
    for x, z in ((-22.6, -16.0), (-15.6, -8.6)):
        table(b, x, z, y, 6.4, 3.0, OAK)
        bench(b, x, z + 2.6, y, "x", 5.6)
        candle(b, x - 1.6, z, y + 3.0, 0.9)
        b.box([x + 1.0, y + 3.12, z + 0.1], [1.6, 0.22, 1.2], "#f2ead8", collide=False, r=[0.0, 0.3, 0.0])
        b.box([x + 2.4, y + 3.3, z - 0.5], [1.0, 0.6, 1.4], ["#8a2a2a", "#2a4a8a"][x < -20.0])
    for x in (-27.4, -18.2):
        b.cyl([x, (SQ + ROW - 0.6) / 2.0, -12.4], [1.5, ROW - 0.6 - SQ, 1.5], OAK)
        b.box([x, SQ + 0.4, -12.4], [2.1, 0.8, 2.1], TIMBER)
        b.box([x, ROW - 1.2, -12.4], [2.4, 0.7, 2.4], TIMBER, collide=False)
    chandel(b, -22.8, -8.0, ROW - 0.6, 2.2, 6, 1.8)
    _rug(b, -22.7, -6.4, y, 7.0, 6.0, "#2a5a7a", "gol_rug")
    # the nook at the foot of the stairs: a chair, a stove, a sleeping cat's cushion
    b.add("rbox", [-39.4, y + 1.0, -6.6], [2.4, 2.0, 2.4], "#7a3a2a")
    b.add("rbox", [-40.5, y + 2.6, -6.6], [0.7, 3.2, 2.4], "#7a3a2a")
    b.box([-36.8, y + 1.2, -4.4], [1.8, 2.4, 1.8], OAK)
    candle(b, -36.8, -4.4, y + 2.4)
    # ---- the gallery over it: maps, the model of the town, papers that will not lie still
    y = ROW
    shelf(b, "x-", -19.0, -13.0, y, 14.0, 9.4, "gol_scrolls", OAK, 1.6, 4.7)
    shelf(b, "x+", -41.0, -16.0, y, 12.0, 9.4, "gol_books", OAK, 1.6, 4.0)
    b.box([-24.6, y + 1.3, -9.4], [6.6, 2.6, 5.6], OAK, decal="gol_panel")["dw"] = 1
    b.box([-24.6, y + 2.7, -9.4], [7.0, 0.24, 6.0], OAK_LIGHT)
    _model(b, -24.6, y + 2.82, -9.4)
    wall_pic(b, "z+", z1 - T, -27.4, y + 6.0, 3.0, 4.0, "gol_map")
    wall_pic(b, "z+", z1 - T, -35.4, y + 6.0, 3.0, 4.0, "gol_stars_chart")
    chandel(b, -26.0, -13.6, HIGH - 0.6, 3.0, 6, 1.8)


def _model(b: ArenaArea, x: float, y: float, z: float) -> None:
    """The town in little, on a table: the hill's steps, the race, the clock
    tower, the castle -- and a clay figure no bigger than a thumb."""
    s = 1.0 / 28.0
    for r, top, c in (((-80.0, 34.0, 50.0, 72.0), LOW, COBBLE), ((-64.0, 34.0, -26.0, 50.0), SQ, COBBLE),
                      ((-64.0, 34.0, -50.0, -26.0), ROW, COBBLE), ((-80.0, 80.0, -72.0, -50.0), CAS, SNOW),
                      ((50.0, 80.0, -8.0, 72.0), SQ, COBBLE), ((50.0, 80.0, -50.0, -8.0), 28.0, SNOW),
                      ((-80.0, -64.0, -50.0, 50.0), 18.0, SNOW)):
        x0, x1, z0, z1 = [v * s for v in r]
        h = top * s * 1.2
        b.box([x + (x0 + x1) / 2.0, y + h / 2.0, z + (z0 + z1) / 2.0], [x1 - x0, h, z1 - z0], c, collide=False)
    for px, pz, base, w, h, c in ((7.0, -11.0, SQ, 18.0, 60.0, STONE), (-30.0, -14.0, SQ, 24.0, 30.0, OCHRE),
                                  (-40.0, 41.0, LOW, 30.0, 24.0, LEMON), (15.0, -61.0, CAS, 40.0, 20.0, CREAM),
                                  (-22.0, -61.0, CAS, 16.0, 26.0, VERDI), (28.0, 15.0, SQ, 12.0, 40.0, STONE),
                                  (66.0, 42.0, SQ, 20.0, 16.0, TILE), (0.0, 41.0, LOW, 18.0, 24.0, CHERRY),
                                  (-54.0, 20.0, SQ, 14.0, 24.0, MINT)):
        yb = y + base * s * 1.2
        b.box([x + px * s, yb + h * s / 2.0, z + pz * s], [w * s, h * s, w * s * 0.8], c, collide=False)
    b.box([x - 0.6, y + 15.0 * s * 1.2 + 0.18, z + 0.4], [0.16, 0.36, 0.12], CLAY, collide=False)
    b.box([x, y + 0.8, z], [6.4, 1.6, 5.4], COBBLE, alpha=0.0)


def _attic(b: ArenaArea) -> None:
    """The golem's attic: a roof like an upturned ship, the stone it sits on,
    what the children have left it -- and its own door, onto its own stair."""
    y = HIGH
    x0, x1, z0, z1 = LIBRARY[0], GUP[0], LIBRARY[2], LIBRARY[3]
    cut = -10.7                                    # the roof stops here on the east side: the door's own gable
    tiled_floor = [p for p in carve(ATTIC, [(ASTAIR[0], -23.6, ASTAIR[2], ASTAIR[3])])]
    for piece in tiled_floor:
        tiled(b, piece, y, OAK, "gol_planks", 8.0)
    # ---- the roof: tiles outside, boards within, the rafters
    ov = 1.0
    run, rise = RIDGE_X - x0, RIDGE - EAVE
    k = rise / run
    for xa, side, zb in ((x0 - ov, 1.0, z1 - 0.9), (x1 + ov, -1.0, cut)):
        ya = EAVE - ov * k
        slope(b, *((xa, ya, RIDGE_X, RIDGE) if side > 0 else (RIDGE_X, RIDGE, xa, ya)), z0 - 0.6, zb, 0.5, TILE,
              "gol_tiles_flat", 8.0, lift=0.24)
        slope(b, *((xa, ya, RIDGE_X, RIDGE) if side > 0 else (RIDGE_X, RIDGE, xa, ya)), z0 + 0.4, min(zb, z1 - 1.0), 0.2,
              OAK, "gol_planks", 8.0)
        for i in range(5):
            zc = z0 + 2.4 + i * 4.6
            if zc > zb - 0.6:
                continue
            slope(b, *((xa + side * 2.0, ya + 2.0 * k, RIDGE_X, RIDGE) if side > 0 else
                       (RIDGE_X, RIDGE, xa - 2.0, ya + 2.0 * k)), zc - 0.3, zc + 0.3, 0.7, TIMBER, lift=-0.75)
        # what a head meets: the same slope in steps nobody sees
        for i in range(6):
            xs = x0 + 0.05 + i * run / 6.0 if side > 0 else x1 - 0.06 - (i + 1) * run / 6.0
            yb = EAVE + i * rise / 6.0 + rise / 12.0
            za, zc = z0 + 1.02, (z1 - 1.02 if side > 0 else cut)
            b.box([xs + run / 12.0, yb + 1.6, (za + zc) / 2.0], [run / 6.0, 3.2, zc - za], TILE, alpha=0.0)
        zs = [z0 - 0.6, zb]
        b.wedge([RIDGE_X + (-side) * 2.0, RIDGE - 1.6, (zs[0] + zs[1]) / 2.0], [zs[1] - zs[0], 5.0, 4.0], SNOW,
                r=[0.0, -math.pi / 2.0 if side > 0 else math.pi / 2.0, 0.0], collide=False)
    b.box([RIDGE_X, RIDGE + 0.7, (z0 + z1) / 2.0], [1.0, 0.7, z1 - z0 + 0.4], STONE_DARK, collide=False)
    for i in range(5):                             # collar beams, high enough for a giant
        zc = z0 + 2.4 + i * 4.6
        b.box([RIDGE_X, 51.6, zc], [7.4, 0.7, 0.6], TIMBER, collide=False)
    # ---- the two gables
    for side, at in (("z-", z0), ("z+", z1)):
        n = 7
        for i in range(n):
            ha = (x1 - x0) / 2.0 * (1.0 - i / float(n))
            ya, yb = EAVE + (rise + 1.6) * i / n, EAVE + (rise + 1.6) * (i + 1) / n
            way = 1.0 if side == "z+" else -1.0
            b.box([RIDGE_X, (ya + yb) / 2.0, at - way * 0.5], [2.0 * ha, yb - ya, 1.0], "#e6c890")
            nx = (x1 - x0) / 2.0 * (1.0 - (i + 1.0) / n) if i < n - 1 else 0.0
            for s in ((-1, 1) if nx else (0,)):
                cw = ha - nx if nx else 2.0 * ha
                cx = RIDGE_X + s * (nx + cw / 2.0)
                b.box([cx, yb + 0.15, at - way * 0.5], [cw - 0.02, 0.3, 1.4], CREAM)
                b.box([cx, yb + 0.42, at - way * 0.5], [cw - 0.1, 0.24, 1.2], SNOW, collide=False)
        on(b, side, at, RIDGE_X, 46.6, 5.4, 7.0, 0.3, CREAM)
        on(b, side, at, RIDGE_X, 46.6, 4.4, 6.0, 0.1, HONEY, proud=0.28, decal="gol_lancet", material="neon")
        for u in (-37.0, -23.0):
            on(b, side, at, u, EAVE + 0.6, 2.6, 2.6, 0.24, CREAM)
            on(b, side, at, u, EAVE + 0.6, 2.0, 2.0, 0.1, HONEY, proud=0.22, decal="gol_pane", material="neon")
        ins = "z+" if side == "z-" else "z-"
        on(b, ins, at + (1.0 if side == "z-" else -1.0), RIDGE_X, 46.6, 4.4, 6.0, 0.06, HONEY, decal="gol_lancet", material="neon")
        on(b, side, at, (x0 + x1) / 2.0, EAVE - 0.6, x1 - x0, 0.6, 0.5, CREAM)
        on(b, side, at, (x0 + x1) / 2.0, HIGH - 0.3, x1 - x0, 0.5, 0.14, CREAM)
    on(b, "z+", z1, RIDGE_X, 53.0, 2.8, 2.8, 0.3, CREAM)
    on(b, "z+", z1, RIDGE_X, 53.0, 2.2, 2.2, 0.06, "#7a2a3a", proud=0.3, decal="gol_star")
    # ---- the golem's door: a gable of its own over the landing, open to the
    # stair, an arch to look out over the square by
    dz0, dz1, dtop = -10.4, -2.0, 50.4
    slab(b, (-25.4, GUP[1], dz0 - 0.4, dz1), dtop + 0.7, 0.7, OAK)
    b.box([-22.0, (EAVE + dtop) / 2.0, dz0 - 0.1], [6.0, dtop - EAVE, 0.6], "#e6c890")
    hill(b, (GUP[0], GUP[1], GUP[3], LIBRARY[3]), HIGH, STONE, base=ROW)
    panels(b, "z+", LIBRARY[3], GUP[0] + 0.05, GUP[1] - 0.05, ROW + 0.6, HIGH - 0.4, STONE, "gol_ashlar", 4.0, high=5.6)
    on(b, "z+", LIBRARY[3], -14.0, 31.0, 4.8, 4.8, 0.12, STONE_DARK)
    on(b, "z+", LIBRARY[3], -14.0, 31.0, 4.0, 4.0, 0.05, CLAY, proud=0.12, decal="gol_glyph")
    panels(b, "x+", GUP[1], -10.0, -2.05, ROW + 0.1, HIGH - 0.1, STONE, "gol_ashlar", 4.0, high=6.0)
    tiled(b, (GUP[0], GUP[1], GUP[3], LIBRARY[3]), HIGH, STONE, "gol_flags", 8.0)
    for px, pz in ((-10.7, -2.7), (-10.7, -9.7), (-17.2, -2.7)):
        b.box([px, (HIGH + dtop) / 2.0, pz], [1.4, dtop - HIGH, 1.4], STONE)
    b.box([-14.0, HIGH + 1.5, -2.7], [5.0, 3.0, 1.0], STONE)
    b.box([-14.0, HIGH + 3.12, -2.7], [5.0, 0.24, 0.9], SNOW, collide=False)
    for za, zc in ((-9.0, -8.2), (-4.2, -3.4)):
        b.box([-10.7, dtop - 1.2, (za + zc) / 2.0], [1.2, 2.4, zc - za], STONE)
    for xa, xc in ((-16.5, -15.7), (-12.2, -11.4)):
        b.box([(xa + xc) / 2.0, dtop - 1.2, -2.7], [xc - xa, 2.4, 1.2], STONE)
    pitch(b, (-25.4, GUP[1], dz0 - 0.4, dz1), dtop + 0.7, 7.0, "x", TILE, over=0.6, ends=(1,), gable="#e6c890", tier=3.5)
    on(b, "x+", GUP[1], -6.4, dtop + 3.2, 2.2, 2.2, 0.1, CLAY, proud=0.3, decal="gol_glyph")
    # the doorposts: big timbers, and iron the size of a man
    for zc in (GDOOR[0] - 0.4, GDOOR[1] + 0.3):
        b.box([-18.5, HIGH + 6.3, zc], [1.5, 12.6, 0.7], TIMBER)
    b.box([-18.5, HIGH + 13.0, -6.45], [1.5, 0.8, 7.9], TIMBER)
    # ---- where it sits, and what it has been given
    gx, gz = GOLEM_SEAT
    b.box([gx - 3.0, y + 1.3, gz], [3.4, 2.6, 7.0], STONE_DARK)
    b.box([gx - 3.0, y + 2.75, gz], [3.6, 0.3, 7.2], "#c8a860", collide=False, decal="gol_straw")["dw"] = 1
    b.box([gx, y + 0.09, gz], [11.0, 0.1, 11.0], "#c8a860", collide=False, decal="gol_straw")["dw"] = 1
    for x, z in ((gx + 5.4, gz - 4.4), (gx + 5.8, gz + 4.6), (gx - 1.0, gz + 6.0), (gx - 4.6, gz - 5.2)):
        candle(b, x, z, y, 0.7 + (int(x * 3) % 3) * 0.3)
    b.cyl([gx + 3.6, y + 1.0, gz + 6.6], [2.2, 2.0, 2.2], "#7aa8c8")                       # its mug
    b.add("torus", [gx + 5.0, y + 1.1, gz + 6.6], [1.6, 1.0, 1.6], "#7aa8c8", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([gx - 6.0, y + 0.7, gz + 7.6], [3.2, 1.4, 4.2], "#8a2a2a", decal="gol_gentle")["dw"] = 1
    b.box([-40.2, y + 1.2, -9.0], [1.6, 2.4, 6.0], OAK, decal="gol_books")
    for k, (z, dec) in enumerate(((-8.6, "gol_kids"), (-5.2, "gol_kids"))):
        wall_pic(b, "x-", -41.0, z, y + 3.2, 2.6, 2.2, dec, frame=OAK_LIGHT)
    b.box([-38.6, y + 1.4, -23.4], [3.0, 2.8, 2.6], OAK, decal="gol_crate")["dw"] = 1
    # a patched blanket big enough, folded; a birdcage with its door left open
    b.add("rbox", [-23.0, y + 0.8, -22.0 + 5.0], [3.4, 1.6, 2.6], "#5a7ab8", decal="xm_quilt")
    # clay feet, on the straw, over the sill, down the stair
    for k, (fx_, fz, turn) in enumerate(((-24.6, -11.0, 0.9), (-22.2, -7.6, 1.2), (-19.9, -8.4, 1.5), (-16.4, -5.4, 1.9),
                                         (-13.4, -7.6, 2.9))):
        flat(b, fx_, fz, y, 1.9, 2.9, "gol_clayprint", yaw=turn)
    steps = 10
    for i in range(1, steps, 2):
        top = ROW + 1.2 * i
        zc = GUP[2] + 1.4 * (i - 0.5)
        flat(b, -14.0 + (1.7 if i % 4 == 1 else -1.7), zc, top, 1.8, 1.3, "gol_clayprint", yaw=math.pi)



# ================================================ the clock and the clockmaker's
DIAL = (7.0, 42.5, 7.2)                            # the great dial: x, y, radius (on the tower's south face)
CAL = (7.0, 29.4, 4.3)                             # the calendar under it
CSTAIR1 = (21.5, 27.0, -22.0, -10.0)               # 15 to 25: lane x0, x1; top z, foot z
CSTAIR2 = (-1.0, 4.5, -22.0, -8.0)                 # 25 to 37: lane; foot z, top z
CSTAIR3 = (0.2, 14.2, -19.0, -13.5)                # 37 to 50: top x, foot x; lane z0, z1


def _clockmaker(b: ArenaArea) -> None:
    r, inner = CLOCK, inside(CLOCK)
    x0, x1, z0, z1 = r
    tx0, tx1, tz0, tz1 = TOWER
    wall = "#b85a48"
    w1 = (CSTAIR1[0], CSTAIR1[1], CSTAIR1[2], -11.4)
    w2 = (CSTAIR2[0], CSTAIR2[1], -19.0, CSTAIR2[3])
    w3 = (CSTAIR3[0], 9.6, CSTAIR3[2], CSTAIR3[3])
    w = _walls(STONE_DARK, STONE_DARK)
    # the tower's lower half in stone, the shop beside it in brick-red plaster
    w.add("x", z1 - 0.5, x0, tx1, SQ, HIGH, STONE, [_win(-0.2, 1.8, SQ + 3.4, SQ + 8.0), _win(12.2, 14.2, SQ + 3.4, SQ + 8.0)],
          t=T, out=1)
    w.add("x", z1 - 0.5, tx1, x1, SQ, HIGH, wall,
          [_door(19.2, 24.8, SQ), _win(17.6, 20.6, ROW + 3.4, ROW + 7.6), _win(23.4, 26.4, ROW + 3.4, ROW + 7.6)], t=T, out=1)
    w.add("x", z0 + 0.5, x0, x1, SQ, HIGH, wall,
          [_door(6.4, 12.0, ROW), _win(1.2, 4.4, ROW + 3.4, ROW + 7.6), _win(14.4, 17.6, ROW + 3.4, ROW + 7.6),
           _win(21.6, 24.8, ROW + 3.4, ROW + 7.6)], t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, SQ, HIGH, STONE, [_win(-14.0, -11.0, ROW + 3.4, ROW + 8.0)], t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, SQ, HIGH, wall, [_win(-8.4, -5.4, SQ + 3.6, SQ + 7.6), _win(-15.0, -12.0, ROW + 3.4, ROW + 7.6)],
          t=T, out=1)
    w.add("z", tx1, z0 + T, z1 - T, SQ, ROW - 0.6, wall, [_open(-13.0, -5.0, SQ, SQ + 8.4)])
    w.add("z", tx1, z0 + T, z1 - T, ROW, HIGH - 0.6, wall, [_open(-19.0, -11.0, ROW, ROW + 9.0)])
    # the tower above the roofs
    t = _walls(STONE_DARK, STONE_DARK)
    t.add("x", tz1 - 0.5, tx0, tx1, HIGH, 62.0, STONE, [], t=T, out=1)
    t.add("x", tz0 + 0.5, tx0, tx1, HIGH, 62.0, STONE, [_win(5.4, 8.6, HIGH + 3.6, HIGH + 8.6), _open(3.0, 11.0, 53.4, 60.0)],
          t=T, out=-1)
    t.add("z", tx0 + 0.5, tz0 + T, tz1 - T, HIGH, 62.0, STONE, [_door(-8.8, -3.4, HIGH), _open(-15.0, -7.0, 53.4, 60.0)], t=T, out=-1)
    t.add("z", tx1 - 0.5, tz0 + T, tz1 - T, HIGH, 62.0, STONE, [_door(-8.8, -3.4, HIGH), _open(-15.0, -7.0, 53.4, 60.0)], t=T, out=1)
    w.build(b)
    t.build(b)
    sills(b, w)
    # ---- the floors
    for piece in carve(inner, [w1]):
        slab(b, piece, ROW, 0.6, OAK)
    whole = (x0, x1, z0, z1)
    for piece in carve(inner, [w2]):
        slab(b, piece, HIGH, 0.6, OAK)
    tin = inside(TOWER)
    for piece in carve(tin, [w3]):
        slab(b, piece, BELL, 0.6, OAK)
    slab(b, (tx0 - 0.5, tx1 + 0.5, tz0 - 0.5, tz1 + 0.5), 62.8, 0.8, STONE_DARK)
    # ---- the stairs
    climb(b, "z", CSTAIR1[3], CSTAIR1[2], CSTAIR1[0], CSTAIR1[1], SQ, ROW, OAK, SQ, offs=(1.9, 1.4))
    flight_rail(b, "z", CSTAIR1[0] + 0.2, CSTAIR1[3], CSTAIR1[2], SQ, ROW, TIMBER, cap=BRASS, rise=1.25)
    rail(b, "z", w1[0] - 0.3, w1[2] + 0.1, w1[3] + 0.6, ROW, OAK, cap=BRASS, screen=3.0)
    rail(b, "x", w1[3] + 0.3, w1[0], w1[1], ROW, OAK, cap=BRASS, screen=3.0)
    climb(b, "z", CSTAIR2[2], CSTAIR2[3], CSTAIR2[0], CSTAIR2[1], ROW, HIGH, OAK, ROW, rise=1.2, offs=(1.4, 1.9))
    flight_rail(b, "z", CSTAIR2[1] - 0.2, CSTAIR2[2], CSTAIR2[3], ROW, HIGH, TIMBER, cap=BRASS, rise=1.2)
    rail(b, "z", w2[1] + 0.3, -13.4, w2[3] - 0.1, HIGH, OAK, cap=BRASS)
    treads(b, "x", CSTAIR3[1], CSTAIR3[0], CSTAIR3[2], CSTAIR3[3], HIGH, BELL, OAK, rise=1.2)
    rail(b, "x", w3[3] + 0.3, w3[0] + 1.6, w3[1] + 0.6, BELL, OAK, cap=BRASS)
    rail(b, "z", w3[1] + 0.3, w3[2], w3[3], BELL, OAK, cap=BRASS)
    # ---- paint
    pend, shop = (inner[0], tx1 - H, inner[2], inner[3]), (tx1 + H, inner[1], inner[2], inner[3])
    paint_room(b, w, pend, SQ, ROW - 0.6, "#6a4a58", floor=STONE_DARK, decal="gol_flags", ceil="#5a4048")
    paint_room(b, w, shop, SQ, ROW - 0.6, "#e0b060", floor=OAK, decal="gol_planks", ceil="#d8b078", ceil_skip=[w1])
    paint_room(b, w, pend, ROW, HIGH - 0.6, "#5a8a9a", floor=OAK_LIGHT, decal="gol_planks", ceil="#d8b078", ceil_skip=[w2])
    paint_room(b, w, shop, ROW, HIGH - 0.6, "#5a8a9a", floor=OAK_LIGHT, decal="gol_planks", ceil="#d8b078", floor_skip=[w1])
    paint_room(b, t, tin, HIGH, BELL - 0.6, "#7a5a4a", floor=OAK, decal="gol_planks", ceil="#6a4a3a", floor_skip=[w2],
               ceil_skip=[w3])
    paint_room(b, t, tin, BELL, 62.0, "#9a8a78", floor=OAK, decal="gol_planks", ceil="#6a4a3a", floor_skip=[w3])
    beams(b, shop, ROW - 0.6, "x", 4.4, d=0.34, skip=[w1])
    beams(b, pend, HIGH - 0.6, "x", 4.6, skip=[w2])
    beams(b, shop, HIGH - 0.6, "x", 4.6)
    # ---- the shop: clocks on every wall, the counter, a clock in pieces
    y = SQ
    shelf(b, "x+", tx1 + H, -18.4, y, 8.0, 8.6, "gol_clocks", OAK, 1.3, 4.0)
    shelf(b, "z+", z0 + T, 19.0, y, 4.6, 8.6, "gol_clocks", OAK, 1.3, 4.6)
    b.box([18.7, y + 1.7, -7.2], [1.8, 3.4, 5.6], OAK, decal="gol_panel")["dw"] = 1
    b.box([18.7, y + 3.5, -7.2], [2.2, 0.24, 6.0], OAK_LIGHT)
    for k, dz in enumerate((-2.0, 0.0, 1.9)):
        b.add("cog", [18.7, y + 3.72, -7.2 + dz], [1.1, 1.1, 0.3], [BRASS, COPPER, GOLD][k], r=[math.pi / 2.0, 0.0, 0.0],
              collide=False, material="metal")
    on(b, "z-", z1 - T, 17.6, y + 5.6, 1.9, 2.4, 0.08, CREAM, decal="gol_hours")
    chandel(b, 19.6, -14.4, ROW - 0.6, 1.8, 5, 1.2)
    # ---- behind the shop: the bottom of the clock -- weights, the pendulum's pit
    b.box([7.4, y + 0.5, -14.0], [9.4, 1.0, 1.0], STONE)
    b.box([7.4, y + 0.5, -6.0], [9.4, 1.0, 1.0], STONE)
    b.box([2.2, y + 0.5, -10.0], [1.0, 1.0, 9.0], STONE)
    b.box([12.6, y + 0.5, -10.0], [1.0, 1.0, 9.0], STONE)
    b.box([7.4, y + 0.08, -10.0], [9.4, 0.08, 7.0], "#2a2430", collide=False)
    for x, z in ((1.0, -23.0), (3.6, -23.4), (13.8, -22.8)):
        barrel(b, x, z, y, 2.8, COPPER)
    b.add("cog", [14.3, y + 3.2, -20.2], [6.0, 6.0, 0.7], BRASS, r=[0.0, math.pi / 2.0, 0.0], collide=False, material="metal")
    b.box([14.7, y + 3.0, -20.2], [1.2, 6.0, 6.0], STONE_DARK, alpha=0.0)
    # ---- the workshop: benches under the windows, a hundred little drawers
    y = ROW
    shelf(b, "x+", tx1 + H, -7.0, y, 7.0, 9.0, "gol_drawers", OAK, 1.3, 3.5)
    b.box([24.6, y + 1.5, -4.2], [4.6, 3.0, 2.2], OAK)
    b.box([24.6, y + 3.1, -4.2], [4.8, 0.2, 2.4], OAK_LIGHT)
    for k in range(3):
        b.add("cog", [23.2 + k * 1.3, y + 3.36, -4.2], [1.1, 1.1, 0.24], [GOLD, BRASS, COPPER][k], r=[math.pi / 2.0, 0.0, 0.0],
              collide=False, material="metal")
    candle(b, 26.4, -4.6, y + 3.2)
    table(b, 10.6, -7.4, y, 6.4, 3.0, OAK)
    b.sphere([10.0, y + 3.9, -7.4], [2.0, 2.0, 2.0], BRASS, material="metal", collide=False)
    b.add("cog", [12.4, y + 3.8, -7.4], [1.6, 1.6, 0.3], COPPER, collide=False, material="metal")
    b.box([12.6, y + 1.5, -4.0], [5.0, 3.0, 1.6], OAK, decal="gol_arms")
    wall_pic(b, "x+", tx1 - H, -7.6, y + 6.4, 4.4, 3.4, "gol_hours")
    chandel(b, 9.4, -14.6, HIGH - 0.6, 2.6, 6, 1.5)
    chandel(b, 20.4, -8.0, HIGH - 0.6, 2.6, 5, 1.3)
    # ---- up in the tower: the frame the works turn in
    y = HIGH
    for x in (9.0, 14.4):
        for z in (-10.8, -4.0):
            b.box([x, (y + BELL - 0.6) / 2.0, z], [0.6, BELL - 0.6 - y, 0.6], IRON, material="metal")
    for z in (-10.8, -4.0):
        b.box([11.7, y + 10.6, z], [5.0, 0.5, 0.5], IRON, material="metal", collide=False)
    # ---- the bell loft
    y = BELL
    b.box([7.0, 60.2, -9.6], [16.0, 1.2, 1.2], TIMBER, collide=False)
    for x in (3.4, 10.6):
        b.box([x, 60.2, -11.0], [0.9, 0.9, 16.0], TIMBER, collide=False)
    # ---- the terrace on the shop's roof, a dovecote on it, the roof behind
    tiled(b, (tx1, x1, -12.0, z1), HIGH, STONE, "gol_flags", 6.0)
    parapet(b, "x", z1 - 0.5, tx1, x1, HIGH, colour=wall, piers=6.0)
    parapet(b, "z", x1 - 0.5, -12.0, z1 - 1.0, HIGH, colour=wall)
    b.box([25.4, HIGH + 2.0, -9.6], [0.8, 4.0, 0.8], TIMBER)
    b.box([25.4, HIGH + 5.2, -9.6], [3.0, 2.6, 3.0], CREAM, decal="gol_crate")["dw"] = 1
    for s, yaw in ((1.0, 0.0), (-1.0, math.pi)):
        b.wedge([25.4, HIGH + 7.2, -9.6 + s * 0.95], [3.8, 1.5, 1.9], TILE, r=[0.0, yaw, 0.0], collide=False)
        b.wedge([25.4, HIGH + 7.5, -9.6 + s * 0.8], [3.7, 1.3, 1.6], SNOW, r=[0.0, yaw, 0.0], collide=False)
    drift(b, 18.4, -4.4, HIGH, 2.6, 1.8)
    pitch(b, (tx1 + 0.1, x1, z0, -12.0), HIGH, 8.6, "x", TILE, gable=wall, ends=(1,))
    pitch(b, (x0, tx1, z0, tz0 + 0.02), HIGH, 6.4, "x", TILE, gable=STONE, ends=(-1,))
    dormer(b, "z-", z0 + 1.4, 22.0, HIGH + 1.0, wall, TILE)
    chimney(b, 24.8, -17.6, HIGH + 5.0, 7.0)
    _clockfront(b, wall)


def _clockfront(b: ArenaArea, wall: str) -> None:
    """What the square sees of the clock, but for what moves."""
    tx0, tx1, tz0, tz1 = TOWER
    x0, x1, z0, z1 = CLOCK
    dx, dy, dr = DIAL
    cx, cy, cr = CAL
    s0 = dr * 2.0 + 1.6
    holes = [(dx - s0 / 2.0, dx + s0 / 2.0, dy - s0 / 2.0, dy + s0 / 2.0), (cx - cr - 0.7, cx + cr + 0.7, cy - cr - 0.7, cy + cr + 0.7),
             (-0.8, 2.4, SQ + 2.8, SQ + 8.6), (11.6, 14.8, SQ + 2.8, SQ + 8.6)]
    panels(b, "z+", z1, tx0 + 0.05, tx1 - 0.05, SQ + 1.3, 61.4, STONE, "gol_ashlar", 6.0, holes=holes)
    panels(b, "z-", tz0, tx0 + 0.05, tx1 - 0.05, 43.0, 52.8, STONE, "gol_ashlar", 6.0, holes=[(4.6, 9.4, 40.0, 46.2)])
    for side, at in (("x-", tx0), ("x+", tx1)):
        panels(b, side, at, tz0 + 0.05, tz1 - 0.05, HIGH + 0.1, 61.4, STONE, "gol_ashlar", 6.0,
               holes=[(-9.4, -2.8, HIGH, HIGH + 8.6), (-15.4, -6.6, 52.8, 60.4)])
    panels(b, "x-", x0, -25.0, tz1 - 0.05, SQ + 4.0, HIGH - 0.1, STONE, "gol_ashlar", 6.0, holes=[(-14.8, -10.2, ROW + 2.8, ROW + 8.6)])
    # courses, corner strips
    for y, h, d in ((HIGH - 0.4, 0.8, 0.6), (BELL - 0.5, 0.9, 0.7), (61.6, 1.0, 0.9)):
        for side, at, u, span in (("z+", z1, 7.0, 18.0), ("x-", tx0, -11.0, 17.9), ("x+", tx1, -11.0, 17.9), ("z-", tz0, 7.0, 18.0)):
            if y < BELL - 1.0 and side != "z+":
                continue
            on(b, side, at, u, y, span + (d * 2.0 if side[0] == "z" else 0.0), h, d, STONE_DARK)
            on(b, side, at, u, y + h / 2.0 + 0.1, span, 0.2, d - 0.1, SNOW)
    # ---- the great dial: its square of carved stone, a gilt star in each
    # corner, the blue disc; under it the ledge the figures stand on
    on(b, "z+", z1, dx, dy, s0, s0, 0.4, STONE_DARK)
    on(b, "z+", z1, dx, dy, s0 - 1.0, s0 - 1.0, 0.16, "#24386a", proud=0.4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.add("star", [dx + sx * (s0 / 2.0 - 1.6), dy + sy * (s0 / 2.0 - 1.6), z1 + 0.72], [1.7, 1.7, 0.24], GOLD, collide=False,
                  material="metal")
    b.cyl([dx, dy, z1 + 0.75], [dr * 2.0, 0.5, dr * 2.0], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.cyl([dx, dy, z1 + 0.85], [dr * 1.9, 0.5, dr * 1.9], "#2a4a9a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([dx, dy, z1 + 1.13], [dr * 1.86, dr * 1.86, 0.04], "#ffffff", collide=False, alpha=-1.0, decal="gol_astro",
          r=[0.0, 0.0, 0.002])
    on(b, "z+", z1, dx, dy - s0 / 2.0 - 0.5, 17.4, 0.7, 2.4, STONE)
    on(b, "z+", z1, dx, dy - s0 / 2.0 - 0.05, 17.2, 0.2, 2.3, SNOW)
    for k in range(5):
        on(b, "z+", z1, dx - 7.6 + k * 3.8, dy - s0 / 2.0 - 1.4, 0.9, 1.2, 1.5, STONE_DARK)
    # ---- the calendar: twelve painted months in a gilt wheel
    on(b, "z+", z1, cx, cy, cr * 2.0 + 1.4, cr * 2.0 + 1.4, 0.4, STONE_DARK)
    b.cyl([cx, cy, z1 + 0.55], [cr * 2.0, 0.5, cr * 2.0], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for sx in (-1, 1):
        b.box([cx + sx * (cr + 1.7), cy, z1 + 0.25], [0.8, cr * 2.0 + 1.0, 0.5], STONE, collide=False)
    # ---- the little doors the procession comes by, a gable over them, the cock
    for x in (dx - 2.8, dx + 2.8):
        on(b, "z+", z1, x, 53.9, 3.8, 4.8, 0.3, CREAM)
        on(b, "z+", z1, x, 53.9, 2.8, 4.0, 0.06, "#1a1a2a", proud=0.3)
    on(b, "z+", z1, dx, 56.9, 10.4, 0.7, 1.4, STONE_DARK)
    on(b, "z+", z1, dx, 57.35, 10.2, 0.2, 1.3, SNOW)
    on(b, "z+", z1, dx, 51.3, 10.4, 0.6, 1.8, STONE_DARK)
    # ---- the shop's own front: a sign, a lantern, strips and cornice
    on(b, "z+", z1, 22.0, SQ + 9.4, 9.0, 1.4, 0.16, "#3a2418", decal=sign_decal("CLOCKMAKER", "#3a2418", "#f4c430", 6.4))
    on(b, "z+", z1, 22.0, ROW - 0.1, 11.9, 0.6, 0.4, CREAM)
    on(b, "z+", z1, 22.0, HIGH - 0.3, 11.9, 0.6, 0.5, CREAM)
    for u in (tx1 + 0.5, x1 - 0.5):
        on(b, "z+", z1, u, 26.0, 0.9, 21.6, 0.045, CREAM)
        on(b, "x+", x1, -2.5, 26.0, 0.9, 21.6, 0.045, CREAM)
    on(b, "z+", z1, 26.7, SQ + 5.0, 1.8, 1.8, 0.05, CREAM, decal="gol_key")
    LAMPS.append(lantern_arm(b, "z+", z1, 17.6, SQ + 9.0))
    pool(b, 22.0, 0.6, SQ, 5.0)
    LAMPS.append(lantern_arm(b, "z-", z0, 13.4, ROW + 8.0))
    on(b, "z-", z0, 9.2, ROW + 9.8, 6.4, 1.0, 0.16, "#3a2418", decal=sign_decal("WORKSHOP", "#3a2418", "#f4c430", 6.4))
    pool(b, 9.2, -28.4, ROW, 5.0)
    for u in (-1.5, 27.5):
        on(b, "z-", z0, u, 31.0, 0.9, 11.6, 0.045, CREAM)
    # ---- the roof: a steep dark spire and four turrets, the way of old Prague
    y = 62.8
    for x in (tx0 + 1.6, tx1 - 1.6):
        for z in (tz0 + 1.6, tz1 - 1.6):
            b.box([x, y + 2.4, z], [3.6, 4.8, 3.6], STONE)
            spire(b, x, z, y + 4.8, 3.6, 10.0, SLATE)
    n = 7
    for i in range(n):
        s = 14.0 * (1.0 - i / float(n)) ** 1.15 + 0.6
        b.box([7.0, y + 3.0 * i + 1.5, -11.0], [s, 3.0, s], SLATE, decal="gol_tiles2")["dw"] = 1
        if i < n - 1:
            b.box([7.0, y + 3.0 * i + 3.08, -11.0], [s + 0.2, 0.2, s + 0.2], SNOW, collide=False)
    b.cyl([7.0, y + 23.6, -11.0], [0.4, 6.0, 0.4], GOLD, collide=False, material="metal")
    b.sphere([7.0, y + 22.6, -11.0], [1.6, 1.6, 1.6], GOLD, collide=False, material="metal")


def _roofwalk(b: ArenaArea) -> None:
    """The hidden walk between the two old houses' roofs, and the plank bridge
    from the golem's landing to the clock tower."""
    y = HIGH
    tiled(b, (-64.0, -42.0, -19.0, -13.0), y, SNOW_BLUE, "gol_snow", 6.0)
    for k in range(5):
        x = -62.0 + k * 4.6
        b.box([x, y + 0.14, -16.0 + 0.3 * (-1) ** k], [4.3, 0.16, 1.7], OAK_LIGHT, collide=False)
    tiled(b, (-70.0, -64.0, -20.0, -10.8), y, SNOW_BLUE, "gol_snow", 6.0)
    # washing frozen stiff, a crow's nest of a chair, a skylight with a lamp under it
    b.box([-60.6, y + 7.4, -16.0], [0.12, 0.12, 6.4], "#d8d0c0", collide=False)
    b.box([-56.6, y + 0.3, -18.0], [2.6, 0.6, 1.6], STONE_DARK)
    b.box([-56.6, y + 0.64, -18.0], [2.2, 0.1, 1.2], HONEY, collide=False, material="neon", decal="gol_pane")["dw"] = 1
    barrel(b, -46.0, -14.2, y, 2.6, snowy=True)
    # the bridge: planks, ropes, a lantern half way
    xa, xb = GUP[1], TOWER[0]
    n = 8
    for k in range(n):
        x = xa + (xb - xa) * (k + 0.5) / n
        b.box([x, y - 0.3 - (0.03 if k % 2 else 0.0), -6.0], [(xb - xa) / n - 0.08, 0.6, 5.4], OAK if k % 2 else OAK_LIGHT)
    b.box([(xa + xb) / 2.0, y - 0.9, -6.0], [xb - xa, 0.5, 4.4], TIMBER)
    for z in (-3.0, -9.0):
        for x in (xa + 0.3, xb - 0.3):
            b.box([x, y + 1.9, z], [0.5, 4.6, 0.4], TIMBER)
        for dy in (1.6, 3.1):
            b.box([(xa + xb) / 2.0, y + dy, z], [xb - xa - 0.8, 0.22, 0.22], "#c8a870", collide=False)
        b.box([(xa + xb) / 2.0, y + 1.7, z], [xb - xa - 0.8, 3.2, 0.12], TIMBER, alpha=0.0)


# ========================================================== Alchemists' Row
RCEIL, REAVE, RRISE = 33.4, 34.0, 8.4              # the little houses' ceilings, their eaves, their roofs' rise
RSTAIR = (14.2, 25.8, -49.0, -43.5)                # the stair house: top x, foot x; lane z0, z1
ROW_COLOURS = [LILAC, "#f0b83a", "#4a9ac8", "#e8dcc0", "#d8604a", "#6ab88a", "#e88aa8", "#5a78c8"]


def leanto(b: ArenaArea, x0: float, x1: float, colour: str, windows: Sequence[float] = (), wall: str = CREAM,
           stack: Optional[float] = None) -> None:
    """A little house's roof: one steep slope from its low eave up to the
    gallery's wall, a dormer or two, a crooked chimney."""
    zf, zb = ROW_Z[1], GAL[3]
    ov = 1.0
    run = zf - zb
    k = RRISE / run
    big = RRISE + ov * k
    n = max(1, int(round((x1 - x0) / 6.0)))
    for i in range(n):
        w = (x1 - x0 - 0.1) / n
        x = x0 + 0.05 + (i + 0.5) * w
        b.wedge([x, REAVE + RRISE - big / 2.0, (zb + zf + ov) / 2.0], [w, big, run + ov], colour, collide=False,
                decal="gol_tiles" if i % 2 else "gol_tiles2")
    b.wedge([(x0 + x1) / 2.0, REAVE + RRISE - big * 0.17 + 0.34, zb + (run + ov) * 0.17], [x1 - x0 - 0.1, big * 0.34, (run + ov) * 0.34],
            SNOW, collide=False)
    for i in range(3):
        d = run * (1.0 - (i + 1.0) / 3.0) + 0.3
        b.box([(x0 + x1) / 2.0, REAVE + RRISE * (i + 0.5) / 3.0, zb + d / 2.0], [x1 - x0, RRISE / 3.0, d], colour)
    for u in windows:
        dormer(b, "z+", zf - 1.4, u, REAVE + 0.9, wall, colour, w=2.6, h=2.7, d=3.4)
    if stack is not None:
        chimney(b, stack, zb + 2.0, REAVE + RRISE - 3.0, 6.4)


def _rowfront(b: ArenaArea, x0: float, x1: float, colour: str, trim: str) -> None:
    """The strips, the eaves board and the snowy step of a little house."""
    z = ROW_Z[1]
    for u in (x0 + 0.35, x1 - 0.35):
        on(b, "z+", z, u, (ROW + REAVE) / 2.0, 0.7, REAVE - ROW, 0.045, trim)
    on(b, "z+", z, (x0 + x1) / 2.0, REAVE - 0.3, x1 - x0 - 0.1, 0.6, 0.14, trim)
    on(b, "z+", z, (x0 + x1) / 2.0, ROW + 0.4, x1 - x0 - 1.4, 0.8, 0.04, STONE_DARK)


def _row(b: ArenaArea) -> None:
    z0, z1 = ROW_Z
    wz = z1 - 0.5
    top = REAVE
    w = _walls(OAK, CREAM)
    # ---- fronts, each its own colour: a door and a window apiece
    for k in (1, 2, 4, 5, 7):
        a, c = LOTS[k], LOTS[k + 1]
        w.add("x", wz, a, c, ROW, top, ROW_COLOURS[k],
              [_door(a + 1.3, a + 6.7, ROW), _win(a + 7.9, a + 10.0, ROW + 3.0, ROW + 6.2)], t=T, out=1)
    pairs = [(LOTS[1], LOTS[3], LOTS[2]), (LOTS[4], LOTS[6], LOTS[5]), (LOTS[7], LOTS[8], None)]
    for a, c, mid in pairs:
        w.add("z", a + 0.5, z0 + T, z1 - T, ROW, top, "#c8b8a0", [], t=T, out=-1)
        w.add("z", c - 0.5, z0 + T, z1 - T, ROW, top, "#c8b8a0", [], t=T, out=1)
        w.add("x", z0 + 0.5, a, c, ROW, top, "#c8b8a0", [], t=T, out=-1)
        if mid is not None:
            w.add("z", mid, z0 + T, z1 - T, ROW, top, "#c8b8a0", [_door(-47.6, -42.2, ROW)], t=T)
    w.build(b)
    sills(b, w)
    # ---- the houses nobody goes into
    for k, sign, door in ((0, "gol_owl", "#5a3a7a"), (3, "gol_moon", "#2a5a4a"), (6, "gol_hearts", "#7a2a4a")):
        a, c = LOTS[k], LOTS[k + 1]
        b.box([(a + c) / 2.0, (ROW + top) / 2.0, (z0 + z1) / 2.0], [c - a, top - ROW, z1 - z0], ROW_COLOURS[k])
        shut_door(b, "z+", z1, a + 3.8, ROW, door, w=3.2, h=6.0, lamp=k == 3)
        lit(b, "z+", z1, a + 8.4, ROW + 4.6, 2.6, 3.0, low=True, pane=["gol_pane_cat", "", "gol_pane_man"][k // 3])
        on(b, "z+", z1, a + 3.8, ROW + 7.9, 1.7, 1.7, 0.1, CREAM, decal=sign)
    # ---- ceilings, roofs, fronts
    for a, c, mid in pairs:
        cuts = [(RSTAIR[0], 27.0, RSTAIR[2], RSTAIR[3])] if mid is None else []
        for piece in carve((a + T, c - T, z0 + T, z1 - T), cuts):
            slab(b, piece, top, 0.6, OAK)
    for k in range(8):
        a, c = LOTS[k], LOTS[k + 1]
        leanto(b, a, c, [TILE, TILE_DARK, SLATE, TILE, TILE, TILE_DARK, SLATE, TILE][k],
               windows=[(a + c) / 2.0] if k % 3 else [a + 3.2, c - 3.2], wall=ROW_COLOURS[k],
               stack=a + 2.4 + (k * 3 % 5) * 1.4 if k != 7 else c - 2.4)
        _rowfront(b, a, c, ROW_COLOURS[k], CREAM if k != 3 else OAK)
    # signs hung out over the doors, a lantern to every other house
    for k, dec in ((1, "gol_ingot"), (2, "gol_retort"), (4, "gol_cup"), (5, "gol_hand"), (7, "gol_star")):
        a = LOTS[k]
        on(b, "z+", z1, a + 8.9, ROW + 7.9, 2.0, 2.0, 0.12, OAK)
        on(b, "z+", z1, a + 8.9, ROW + 7.9, 1.7, 1.7, 0.05, CREAM, proud=0.12, decal=dec)
        pool(b, a + 4.0, z1 + 2.8, ROW, 4.6)
        LAMPS.append(lantern_arm(b, "z+", z1, a + 0.9, ROW + 7.4, 1.4))
    for x, h in ((-46.0, 0.9), (-25.4, 1.2), (-2.0, 0.8), (9.0, 1.2)):
        drift(b, x + 5.6, z1 + 0.9, ROW, 2.4, 1.3, 0.3 + h * 0.1)
    for x in (-52.4, -30.4, 2.6):
        barrel(b, x, z1 + 1.5, ROW, 2.6, r=2.0, snowy=True)
    _rooms_gold(b, w)
    _rooms_brewer(b, w)
    _rooms_coffee(b, w)
    _rooms_maker(b, w)
    # ---- the stair house: up to the Long Gallery, pikes in racks at its foot
    inner = (LOTS[7] + T, LOTS[8] - T, z0 + T, z1 - T)
    paint_room(b, w, inner, ROW, RCEIL, "#9a8aa8", floor=STONE_DARK, decal="gol_flags", ceil="#8a7a98",
               ceil_skip=[(RSTAIR[0], 27.0, RSTAIR[2], RSTAIR[3])])
    climb(b, "x", RSTAIR[1], RSTAIR[0], RSTAIR[2], RSTAIR[3], ROW, CAS, OAK, ROW, mark=False)
    stair(b, (24.6, ROW, -41.6), (12.0, CAS, -46.0))
    flight_rail(b, "x", RSTAIR[3] - 0.2, RSTAIR[1], 16.2, ROW, 33.2, TIMBER, cap=BRASS, rise=1.25, first=2)
    shelf(b, "x+", 16.0, -39.4, ROW, 3.6, 7.6, "gol_arms", OAK, 0.9, 3.6)


def _rooms_gold(b: ArenaArea, w: Walls) -> None:
    """The Gold Maker's: forty years of work, and one bar that is nearly."""
    r = (LOTS[1] + T, LOTS[2] - 0.5, ROW_Z[0] + T, ROW_Z[1] - T)
    y = ROW
    paint_room(b, w, r, y, RCEIL, "#a85a2a", floor=TERRA, decal="gol_floortiles", ceil="#7a4a2a")
    beams(b, r, RCEIL, "x", 4.0)
    FURNACES.append((-49.6, y, -47.2, 0.0, 0))
    b.box([-49.6, y + 1.5, -47.6], [3.0, 3.0, 2.8], BRICKRED, decal="gol_bricks")["dw"] = 1
    b.cyl([-49.6, y + 4.6, -47.6], [2.6, 3.2, 2.6], BRICKRED, decal="gol_bricks")["dw"] = 1
    b.cyl([-49.6, y + 7.2, -47.8], [1.1, 2.6, 1.1], COPPER, collide=False, material="metal")
    b.box([-50.1, y + 1.5, -40.6], [1.8, 3.0, 5.6], OAK)
    b.box([-50.1, y + 3.1, -40.6], [2.0, 0.2, 5.8], OAK_LIGHT)
    b.box([-50.1, y + 3.4, -41.8], [0.9, 0.4, 1.8], "#c8b050", collide=False, material="metal", decal="gol_nearly")["dw"] = 1
    for k in range(3):
        b.box([-50.3 + (k % 2) * 0.5, y + 3.32, -39.8 + k * 0.7], [0.6, 0.24, 0.5], "#8a8a92", collide=False)
    wall_pic(b, "x-", -51.0, -40.8, y + 6.2, 3.6, 2.4, "gol_days")
    wall_pic(b, "z-", -49.0, -45.2, y + 5.6, 3.0, 3.8, "gol_formula")
    candle(b, -50.4, -38.4, y + 3.2)
    b.box([-42.6, y + 1.2, -39.0], [2.0, 2.4, 2.4], OAK, decal="gol_crate")["dw"] = 1


def _rooms_brewer(b: ArenaArea, w: Walls) -> None:
    """The Potion Brewer's: every colour of flask there is, a crocodile on
    chains, and somebody very small in a jar."""
    r = (LOTS[2] + 0.5, LOTS[3] - T, ROW_Z[0] + T, ROW_Z[1] - T)
    y = ROW
    paint_room(b, w, r, y, RCEIL, "#3a6a8a", floor=OAK, decal="gol_planks", ceil="#2a4a5a")
    beams(b, r, RCEIL, "x", 4.0)
    shelf(b, "z+", r[2], -36.2, y, 6.4, 7.6, "gol_flasks", OAK, 1.3, 3.2)
    b.box([-32.0, y + 1.5, -43.0], [2.0, 3.0, 8.6], OAK)
    b.box([-32.0, y + 3.1, -43.0], [2.3, 0.2, 8.9], STONE)
    for k, c in enumerate((RUBY, "#f4a030", EMERALD, SAPPHIRE, AMETHYST)):
        flask(b, -31.9, -46.6 + k * 1.35, y + 3.2, c, 0.9 + (k % 2) * 0.2)
    b.cyl([-32.0, y + 4.5, -39.6], [1.5, 2.6, 1.5], "#dff2ff", material="glass", alpha=0.35, collide=False)
    b.cyl([-32.0, y + 5.86, -39.6], [1.6, 0.24, 1.6], BRASS, collide=False, material="metal")
    b.cyl([-32.0, y + 3.28, -39.6], [1.6, 0.16, 1.6], BRASS, collide=False, material="metal")
    b.cyl([-38.4, y + 1.0, -45.0], [3.0, 2.0, 3.0], IRON, material="metal")
    b.cyl([-38.4, y + 2.02, -45.0], [2.5, 0.08, 2.5], "#52e07a", material="neon", collide=False)
    candle(b, -31.6, -38.8, y + 3.2, 0.5)


def _rooms_coffee(b: ArenaArea, w: Walls) -> None:
    """The Coffee Alchemist's: the black elixir that banishes sleep.  Nobody
    has asked for gold here in years."""
    r = (LOTS[4] + T, LOTS[5] - 0.5, ROW_Z[0] + T, ROW_Z[1] - T)
    y = ROW
    paint_room(b, w, r, y, RCEIL, "#c8843a", floor=OAK, decal="gol_planks", ceil="#8a5a2a")
    beams(b, r, RCEIL, "x", 4.0)
    wall_pic(b, "x-", r[0], -41.0, y + 5.8, 3.4, 4.4, "gol_recipe")
    b.box([-16.9, y + 1.5, -46.6], [2.2, 3.0, 4.4], OAK)
    b.box([-16.9, y + 3.1, -46.6], [2.4, 0.2, 4.6], COPPER, material="metal")
    b.sphere([-16.9, y + 4.3, -47.6], [2.0, 2.2, 2.0], COPPER, material="metal", collide=False)
    b.cyl([-16.9, y + 5.8, -47.6], [0.6, 1.4, 0.6], COPPER, material="metal", collide=False)
    for k in range(3):
        b.cyl([-16.6, y + 3.45, -46.0 + k * 0.7], [0.5, 0.5, 0.5], CREAM, collide=False)
    for x, z, c in ((-9.8, -38.4, "#8a6a42"), (-11.6, -38.2, "#a07a4a"), (-10.6, -40.0, "#8a6a42")):
        sack(b, x, z, y, c, 2.2)
    b.cyl([-10.2, y + 0.9, -48.0], [2.0, 1.8, 2.0], OAK)
    candle(b, -16.4, -44.8, y + 3.2, 0.6)


def _rooms_maker(b: ArenaArea, w: Walls) -> None:
    """The Maker's house: where the golem was thought of.  Clay hands on the
    shelf, slips of parchment with words on them, a sink -- and a very small
    golem, doing the dishes."""
    r = (LOTS[5] + 0.5, LOTS[6] - T, ROW_Z[0] + T, ROW_Z[1] - T)
    y = ROW
    paint_room(b, w, r, y, RCEIL, "#e0c8a0", floor=TERRA, decal="gol_floortiles", ceil="#a88a62")
    beams(b, r, RCEIL, "x", 4.0)
    wall_pic(b, "z-", r[2], -3.0, y + 5.4, 5.0, 4.6, "gol_golemplan")
    b.box([-3.0, y + 1.5, -47.9], [5.6, 3.0, 1.9], OAK)
    b.box([-3.0, y + 3.1, -47.9], [5.8, 0.2, 2.0], OAK_LIGHT)
    b.add("rbox", [-4.4, y + 3.8, -47.8], [1.1, 1.2, 1.0], CLAY, collide=False)
    b.add("rbox", [-2.2, y + 3.5, -47.8], [1.8, 0.6, 1.0], CLAY, collide=False)
    for k in range(4):
        b.add("rbox", [-1.3, y + 3.7, -48.1 + k * 0.2], [0.8, 0.16, 0.16], CLAY, collide=False)
    b.box([0.9, y + 1.4, -42.6], [1.9, 2.8, 4.0], STONE)
    b.box([0.8, y + 2.84, -42.6], [1.3, 0.08, 3.0], "#8fc4e0", material="glass", alpha=0.8, collide=False)
    wall_pic(b, "x+", r[1], -46.0, y + 5.6, 2.4, 3.0, "gol_formula")
    candle(b, -5.4, -47.8, y + 3.2, 0.6)
    b.box([-7.0, y + 0.8, -38.4], [1.4, 1.6, 1.4], OAK)


FURNACES: List[Tuple[float, float, float, float, int]] = []


# ------------------------------------------------------- the Long Gallery
def _gallery(b: ArenaArea) -> None:
    """The old rampart walk over the Row's back rooms: suits of armour, a
    hundred paces of floorboards, a door for every tower of the castle."""
    x0, x1, z0, z1 = GAL
    y, top = CAS, 45.4
    w = _walls(OAK, STONE_DARK)
    wall = "#d8c8b0"
    slits = [_win(x, x + 1.6, 43.0, 44.9) for x in (-58.4, -47.4, -36.4, -25.4, -14.4, -3.4, 7.6, 20.4)]
    w.add("x", z1 - 0.5, x0, x1, REAVE, top + 0.6, wall, slits, t=T, out=1)
    w.add("x", z0 + 0.5, x0, x1, y, top + 0.6, wall,
          [_door(-60.0, -54.4, y), _open(-25.0, -19.4, y, y + DOOR), _open(2.0, 7.6, y, y + DOOR)], t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, y, top + 0.6, wall, [_win(-47.6, -44.6, y + 3.4, y + 7.0)], t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, REAVE, top + 0.6, wall, [_win(-47.6, -44.6, y + 3.4, y + 7.0)], t=T, out=1)
    w.build(b)
    inner = (x0 + T, x1 - T, z0 + T, z1 - T)
    well = (RSTAIR[0], 27.0, RSTAIR[2], z1 - T)
    for piece in carve(inner, [well]):
        slab(b, piece, y, 1.0, OAK)
    slab(b, (RSTAIR[0], 27.0, -43.5, z1 - T), y, 1.0, OAK)
    slab(b, inner, top + 0.6, 0.6, OAK)
    paint_room(b, w, inner, y, top, "#b84a3a", floor=OAK, decal="gol_planks", ceil="#e0d0b0",
               floor_skip=[well])
    beams(b, inner, top, "z", 5.2)
    # the armour, on low plinths, and tapestries between the doors
    for x in (-50.0, -39.0, -28.0, -17.0, -6.0, 10.0):
        armour(b, x, y, -43.7)
    for x, dec in ((-46.0, "gol_tapestry"), (-34.0, "gol_tapestry"), (-10.0, "gol_tapestry"), (12.0, "gol_tapestry")):
        on(b, "z+", z0 + T + 0.05, x, y + 5.0, 6.4, 6.4, 0.06, "#7a2a3a", decal=dec)
        on(b, "z+", z0 + T + 0.05, x, y + 8.4, 7.0, 0.24, 0.2, BRASS, material="metal")
    for x in (-62.0, -44.5, -22.2, 4.8):
        _rug(b, x + (2.0 if x < -60 else 0.0), -46.0, y, 6.0, 3.0, CHERRY, "gol_rug")
    for x in (-52.0, -30.0, -14.0, 0.0):
        on(b, "z+", z0 + T + 0.05, x, y + 6.2, 0.5, 1.2, 0.5, IRON, material="metal")
        WICKS.append((x, y + 6.9, z0 + T + 0.35))
    # ---- its roof, along behind the little ones
    pitch(b, (x0, x1, z0, z1), top + 0.6, 6.0, "x", TILE_DARK, over=0.7, gable=wall, seg=9.0)
    for x in (-58.0, -20.0, 14.0):
        chimney(b, x, -46.6, top + 4.0, 5.0, STONE_DARK, smoke=x != -20.0)


def armour(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A suit of armour on a plinth against the gallery's south wall, facing
    in.  (One of them is not empty: rigs.)"""
    b.box([x, y + 0.3, z], [2.2, 0.6, 1.3], STONE_DARK)
    c = "#a8b0c0"
    for s in (-1, 1):
        b.box([x + s * 0.42, y + 1.7, z], [0.6, 2.2, 0.7], c, collide=False, material="metal")
        b.add("rbox", [x + s * 1.0, y + 3.9, z - 0.1], [0.55, 2.0, 0.7], c, collide=False, material="metal")
    b.box([x, y + 2.9, z], [1.6, 4.6, 0.9], c, alpha=0.0)
    b.add("rbox", [x, y + 3.8, z], [1.6, 2.0, 0.95], c, collide=False, material="metal")
    b.add("rbox", [x, y + 5.4, z], [1.0, 1.1, 1.0], c, collide=False, material="metal")
    b.box([x, y + 5.45, z - 0.5], [0.8, 0.14, 0.1], "#14161e", collide=False)
    b.box([x + 1.0, y + 4.0, z - 0.5], [0.14, 6.8, 0.14], OAK, collide=False)
    b.box([x + 1.0, y + 7.3, z - 0.5], [0.7, 0.9, 0.1], "#c8ccd8", collide=False, material="metal")


# ================================================================= the castle
OSTAIR = (-30.6, -15.0, -71.0, -65.5)              # the Observatory's stair: top x, foot x; lane z0, z1


def lancet(b: ArenaArea, side: str, at: float, u: float, y: float, w: float = 2.8, h: float = 8.0, trim: str = CREAM) -> None:
    """A tall castle window, lit."""
    on(b, side, at, u, y, w + 1.0, h + 1.0, 0.3, trim)
    on(b, side, at, u, y, w, h, 0.1, HONEY, proud=0.26, decal="gol_lancet", material="neon")
    on(b, side, at, u, y + h / 2.0 + 0.8, w + 1.8, 0.5, 0.8, trim)
    on(b, side, at, u, y + h / 2.0 + 1.14, w + 1.6, 0.2, 0.74, SNOW)


def showcase(b: ArenaArea, x: float, z: float, y: float, w: float = 3.4, d: float = 2.4, h: float = 2.6, glass: float = 2.6,
             label: str = "", face: str = "z+") -> float:
    """A cabinet with a glass lid and a brass label; returns the height its
    treasure stands at."""
    b.box([x, y + h / 2.0, z], [w, h, d], OAK, decal="gol_panel")["dw"] = 1
    b.box([x, y + h + 0.1, z], [w + 0.3, 0.2, d + 0.3], BRASS, material="metal")
    b.box([x, y + h + 0.2 + glass / 2.0, z], [w - 0.2, glass, d - 0.2], "#cfe8ff", material="glass", alpha=0.22)
    b.box([x, y + h + 0.26 + glass, z], [w, 0.14, d], BRASS, material="metal", collide=False)
    if label:
        at = {"z+": z + d / 2.0, "z-": z - d / 2.0, "x+": x + w / 2.0, "x-": x - w / 2.0}[face]
        on(b, face, at, x if face[0] == "z" else z, y + h - 0.7, (w if face[0] == "z" else d) - 0.6, 0.62, 0.06, GOLD,
           decal=sign_decal(label, "#d8a83a", "#2a1810", ((w if face[0] == "z" else d) - 0.6) / 0.62))
    return y + h + 0.2


def _cabinet(b: ArenaArea) -> None:
    """The Royal Cabinet of Curiosities: everything rare, and several things
    that are not what the label says."""
    r, inner = CABINET, inside(CABINET)
    x0, x1, z0, z1 = r
    y, ceil, eave = CAS, 49.4, 58.0
    wall = "#e8d8b4"
    w = _walls(GOLD, CREAM)
    nw = [_win(x, x + 3.4, y + 3.4, y + 11.6) for x in (-5.4, 3.4, 12.2, 21.0, 29.8)]
    w.add("x", z1 - 0.5, x0, x1, y, eave, wall, [_door(2.0, 7.6, y)], t=T, out=1)
    w.add("x", z0 + 0.5, x0, x1, y, eave, wall, nw, t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, y, eave, wall, [_door(-64.0, -58.4, y)], t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, y, eave, wall, [_door(-65.0, -57.0, y, 10.0)], t=T, out=1)
    w.build(b)
    slab(b, inner, ceil + 1.0, 1.0, OAK)
    paint_room(b, w, inner, y, ceil, "#2f6a62", floor=CREAM, decal="gol_chequer", ceil="#d8b878")
    for i in range(6):                              # the painted vault, bay by bay
        x = inner[0] + (inner[1] - inner[0]) * (i + 0.5) / 6.0
        part = b.box([x, ceil - 0.08, -61.0], [7.6, 0.06, 19.0], "#24386a", collide=False, decal="gol_vault")
        part["dw"] = 1
    for i in range(7):
        x = inner[0] + (inner[1] - inner[0]) * i / 6.0
        x = min(max(x, inner[0] + 0.5), inner[1] - 0.5)
        b.box([x, ceil - 0.5, -61.0], [0.8, 0.9, 19.9], GOLD, collide=False)
        for z in (-70.5, -51.5):
            if z > -52.0 and 1.0 < x < 9.0:
                continue                            # the door to the gallery
            b.box([x, (y + ceil) / 2.0, z], [1.2, ceil - y, 0.9], CREAM)
            b.box([x, ceil - 1.4, z], [1.7, 0.8, 1.3], GOLD, collide=False)
    for x in (-1.0, 15.0, 31.0):
        chandel(b, x, -61.0, ceil, 3.4, 8, 2.2)
    # a red runner down the middle, from the court to the Observatory
    for k in range(5):
        _rug(b, -4.6 + k * 9.6, -61.2, y, 9.4, 4.4, CHERRY, "gol_runner")
    # ---- the treasures.  The unicorn's horn (a very long tooth):
    b.cyl([9.0, y + 0.8, -67.4], [4.4, 1.6, 4.4], CREAM)
    b.cyl([9.0, y + 1.8, -67.4], [3.2, 0.5, 3.2], CHERRY)
    b.cone([9.0, y + 6.6, -67.4], [1.0, 9.4, 1.0], "#f4ecd8", collide=False, decal="gol_twist")["dw"] = 1
    b.cyl([9.0, y + 3.6, -67.4], [0.8, 3.4, 0.8], "#f4ecd8", alpha=0.0)
    on(b, "z+", -65.2, 9.0, y + 0.8, 2.8, 0.8, 0.06, GOLD, decal=sign_decal("HORN OF A UNICORN", "#d8a83a", "#2a1810", 3.5))
    # and over it, out of the light, the beast it came off
    _narwhal(b, 22.0, ceil - 3.6, -66.4)
    # the giant's shoe, size enormous
    b.box([-1.0, y + 0.6, -67.0], [8.4, 1.2, 4.4], CREAM)
    b.add("rbox", [-2.4, y + 2.5, -67.0], [3.2, 2.6, 2.8], "#7a4424")
    b.add("rbox", [0.4, y + 2.1, -67.0], [4.4, 1.8, 3.0], "#8a5030")
    b.box([-1.0, y + 1.35, -67.0], [7.4, 0.34, 3.2], TIMBER)
    b.box([0.4, y + 2.9, -67.0], [1.0, 0.5, 2.4], GOLD, collide=False, material="metal")
    b.box([-2.4, y + 3.9, -67.0], [2.4, 0.14, 2.0], "#2a1a14", collide=False)
    on(b, "z+", -64.8, -1.0, y + 0.6, 3.6, 0.7, 0.06, GOLD, decal=sign_decal("SHOE OF A GIANT", "#d8a83a", "#2a1810", 5.0))
    # the mermaid, the dragon's egg, the mandrake, the unbreakable cup, a phoenix (chicken)
    h = showcase(b, 15.6, -54.6, y, 4.6, 2.4, label="A MERMAID", face="z-")
    b.add("rbox", [14.8, h + 0.7, -54.6], [1.3, 1.0, 0.9], "#7a8a5a", collide=False)
    b.add("rbox", [14.0, h + 1.0, -54.6], [0.8, 0.8, 0.8], "#6a5a4a", collide=False)
    b.box([16.2, h + 0.5, -54.6], [1.8, 0.6, 0.6], "#4a9a8a", collide=False, decal="gol_scales")["dw"] = 1
    b.box([17.3, h + 0.6, -54.6], [0.5, 0.2, 1.5], "#4a9a8a", collide=False)
    h = showcase(b, 24.0, -54.6, y, 3.0, 2.4, label="DRAGON'S EGG", face="z-")
    b.sphere([24.0, h + 1.0, -54.6], [1.5, 2.0, 1.5], "#c83a5a", collide=False, decal="gol_scales")["dw"] = 1
    h = showcase(b, 31.6, -54.6, y, 3.4, 2.4, label="MANDRAKE. DO NOT PULL", face="z-")
    b.cyl([31.6, h + 0.5, -54.6], [1.2, 1.0, 1.2], TERRA, collide=False)
    b.add("rbox", [31.6, h + 1.4, -54.6], [0.6, 1.0, 0.5], "#a8804a", collide=False)
    b.box([31.6, h + 2.1, -54.6], [1.2, 0.3, 0.3], "#4a9a3a", collide=False)
    h = showcase(b, 36.4, -68.4, y, 3.4, 2.6, label="STAR, FALLEN", face="z+")
    b.add("gem", [36.4, h + 1.1, -68.4], [1.6, 1.8, 1.6], "#9adcff", collide=False, material="neon")
    h = showcase(b, -6.4, -54.4, y, 3.0, 2.2, label="FINGER OF A SAINT (LEFT)", face="z-")
    b.cyl([-6.4, h + 0.9, -54.4], [0.4, 1.4, 0.4], "#e8dcc0", collide=False)
    # the table the wind-up galleon sails up and down (rigs), a globe, portraits
    b.box([27.0, y + 1.5, -67.6], [11.0, 3.0, 2.8], OAK, decal="gol_panel")["dw"] = 1
    b.box([27.0, y + 3.1, -67.6], [11.4, 0.2, 3.2], "#2a6a9a")
    b.cyl([36.2, y + 1.4, -55.0], [0.6, 2.8, 0.6], OAK)
    b.sphere([36.2, y + 4.4, -55.0], [3.6, 3.6, 3.6], "#5a9ac8", decal="gol_globe")["dw"] = 1
    for x, dec in ((-4.0, "gol_fruitface"), (11.6, "gol_portrait"), (20.0, "gol_portrait"), (28.0, "gol_fruitface")):
        wall_pic(b, "z+", inner[3], x, y + 9.6, 4.4, 5.2, dec, frame=GOLD)
    for x in (-8.2, 38.2):
        for z in (-68.6, -53.4) if x > 0 else (-69.4,):
            b.cyl([x, y + 1.3, z], [1.8, 2.6, 1.8], CREAM)
            b.add("rbox", [x, y + 3.6, z], [1.4, 2.0, 1.2], "#e8e4dc", collide=False)
            b.add("rbox", [x, y + 5.0, z], [1.0, 1.1, 1.0], "#e8e4dc", collide=False)
    # ---- outside: the frieze over the Row's roofs, the roof, its lanterns
    panels(b, "z+", z1, x0 + 0.1, x1 - 0.1, 52.0, eave - 0.6, wall, "gol_frieze", 5.6)
    for k in range(6):
        u = -5.8 + k * 8.4
        lit(b, "z+", z1, u, 54.9, 2.4, 3.0)
    panels(b, "x+", x1, z0 + 0.1, z1 - 0.1, 47.4, eave - 0.6, wall, "gol_sgraf", 5.6)
    panels(b, "x+", x1, z0 + 0.1, -66.4, y + 0.4, 47.4, wall, "gol_sgraf", 5.6)
    panels(b, "x+", x1, -55.6, z1 - 0.1, y + 0.4, 47.4, wall, "gol_sgraf", 5.6)
    for u in (-69.2, -52.8):
        lancet(b, "x+", x1, u, 44.8, 2.4, 6.0)
    lancet(b, "x+", x1, -61.0, 52.4, 3.4, 6.4)
    on(b, "x+", x1, -61.0, 46.4, 9.6, 0.8, 1.4, CREAM)
    on(b, "x+", x1, -61.0, 46.9, 9.4, 0.2, 1.3, SNOW)
    on(b, "x+", x1, -61.0, 47.8, 2.4, 1.6, 0.3, CHERRY, decal="gol_glyph_gold")
    for side, at, u, span in (("z+", z1, 15.0, 50.0), ("x+", x1, -61.0, 22.0), ("z-", z0, 15.0, 50.0)):
        on(b, side, at, u, eave - 0.4, span, 0.9, 0.7, CREAM)
    pitch(b, r, eave, 13.0, "x", VERDI, over=1.0, gable=wall, tier=3.4, seg=10.0)
    for x in (4.0, 26.0):
        b.box([x, eave + 13.6, -61.0], [3.4, 5.0, 3.4], CREAM)
        for side, at in (("z+", -59.3), ("z-", -62.7)):
            on(b, side, at, x, eave + 14.2, 1.8, 2.8, 0.1, HONEY, decal="gol_lancet", material="neon")
        spire(b, x, -61.0, eave + 16.0, 3.6, 9.0, VERDI)


def _narwhal(b: ArenaArea, x: float, y: float, z: float) -> None:
    """Hung on wires from the vault: a sea beast, all boxes, with a stump on
    its nose where something has been sawn off."""
    g, belly = "#8a98a8", "#d8dce0"
    b.box([x, y, z], [7.0, 2.4, 2.4], g, collide=False, decal="gol_scales")["dw"] = 1
    b.box([x, y - 1.0, z], [6.6, 0.6, 2.2], belly, collide=False)
    b.box([x - 4.6, y + 0.1, z], [2.6, 1.8, 1.8], g, collide=False, decal="gol_scales")["dw"] = 1
    b.box([x + 4.2, y + 0.1, z], [2.0, 1.4, 1.4], g, collide=False)
    b.box([x + 5.6, y + 0.3, z], [1.4, 0.4, 3.6], g, collide=False)
    b.box([x - 6.1, y + 0.3, z], [0.5, 0.5, 0.5], "#f4ecd8", collide=False)
    for s in (-1, 1):
        b.box([x - 1.6, y - 1.2, z + s * 1.6], [1.6, 0.3, 1.6], g, collide=False)
        b.box([x - 5.2, y + 0.4, z + s * 0.92], [0.3, 0.3, 0.06], "#101018", collide=False)
    for dx in (-3.0, 3.0):
        b.box([x + dx, y + 2.4, z], [0.08, 2.6, 0.08], IRON, collide=False)


def _observatory(b: ArenaArea) -> None:
    """The Observatory: quadrants and star charts under a deck open to the
    sky, and over the deck an armillary sphere as big as a house (rigs)."""
    r, inner = STARS, inside(STARS)
    x0, x1, z0, z1 = r
    y, ceil = CAS, STAR - 0.6
    wall = "#8f8ab8"
    well = (OSTAIR[0], -19.6, OSTAIR[2], OSTAIR[3])
    w = _walls(BRASS, CREAM)
    w.add("x", z1 - 0.5, x0, x1, y, STAR, wall, [_door(-25.0, -19.4, y)], t=T, out=1)
    w.add("x", z0 + 0.5, x0, x1, y, STAR, wall, [_win(-31.0, -28.0, y + 9.0, y + 12.4)], t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, y, STAR, wall, [_door(-63.0, -57.4, y)], t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, y, STAR, wall, [_open(-64.0, -58.4, y, y + DOOR)], t=T, out=1)
    w.build(b)
    for piece in carve(inner, [well]):
        slab(b, piece, STAR, 0.6, OAK)
    paint_room(b, w, inner, y, ceil, "#2a3a78", floor=SLATE, decal="gol_starfloor", ceil="#1c2858", ceil_skip=[well])
    beams(b, inner, ceil, "z", 5.4, BRASS, 0.5, skip=[(OSTAIR[0], OSTAIR[1], OSTAIR[2], OSTAIR[3] + 1.2)])
    climb(b, "x", OSTAIR[1], OSTAIR[0], OSTAIR[2], OSTAIR[3], y, STAR, OAK, y, rise=1.2, offs=(1.9, 1.2))
    flight_rail(b, "x", OSTAIR[3] - 0.2, OSTAIR[1], OSTAIR[0], y, STAR, TIMBER, cap=BRASS, rise=1.2)
    # ---- the mural quadrant: a quarter circle of brass taller than a house
    qx = x0 + T
    b.add("torus", [qx + 0.35, y + 6.6, -54.4], [8.0, 0.9, 8.0], BRASS, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    b.box([qx + 0.35, y + 6.6, -54.4], [0.16, 6.0, 0.3], BRASS, r=[0.7, 0.0, 0.0], collide=False, material="metal")
    wall_pic(b, "z-", inner[2], -13.4, y + 6.0, 3.4, 5.0, "gol_stars_chart", frame=BRASS)
    shelf(b, "x-", inner[1], -54.0, y, 4.8, 8.0, "gol_scrolls", OAK, 1.3)
    # ---- the big table: charts, dividers, a half-eaten supper
    b.cyl([-22.0, y + 1.4, -59.6], [1.6, 2.8, 1.6], OAK)
    b.cyl([-22.0, y + 2.95, -59.6], [7.6, 0.3, 7.6], OAK_LIGHT)
    b.box([-22.4, y + 3.13, -59.4], [4.6, 0.05, 3.4], "#f0e4c4", collide=False, decal="gol_stars_chart", r=[0.0, 0.3, 0.0])["dw"] = 1
    b.add("torus", [-20.2, y + 3.7, -60.6], [1.6, 0.8, 1.6], BRASS, r=[1.2, 0.4, 0.0], collide=False, material="metal")
    candle(b, -23.8, -61.2, y + 3.1, 0.9)
    chandel(b, -22.0, -57.0, ceil, 4.6, 8, 2.0)
    for x in (-31.4, -13.0):
        b.box([x, y + 1.2, -52.4], [2.4, 2.4, 1.8], OAK, decal="gol_books")
    # ---- the deck: flags, a parapet with crenels, the sphere's four feet
    y = STAR
    for piece in carve(r, [well]):
        tiled(b, piece, y, "#7a84a8", "gol_starfloor", 8.0)
    for side in (0, 1):
        for at, lo, hi, axis in (((z0 + 0.5, z1 - 0.5)[side], x0, x1, "x"), ((x0 + 0.5, x1 - 0.5)[side], z0 + T, z1 - T, "z")):
            parapet(b, axis, at, lo, hi, y, colour=wall, piers=7.0)
    rail(b, "x", well[3] + 0.3, well[0] + 1.6, well[1] + 0.6, y, OAK, cap=BRASS)
    rail(b, "z", well[1] + 0.3, well[2], well[3], y, OAK, cap=BRASS)
    for x in (-31.6, -12.4):
        for z in (-68.6 if x < -20 else -69.6, -52.4):
            b.box([x, y + 0.9, z], [1.8, 1.8, 1.8], STONE_DARK)
            b.box([x, y + 5.4, z], [0.7, 7.4, 0.7], VERDI, material="metal")
    # a bench for looking up from, a clerk's desk with an idea on it
    bench(b, -15.6, -61.0, y, "z", 6.0, snowy=True)
    b.box([-28.4, y + 1.5, -54.4], [3.4, 3.0, 2.0], OAK)
    b.box([-28.4, y + 3.08, -54.4], [2.4, 0.06, 1.5], CREAM, collide=False, decal="gol_idea")["dw"] = 1
    b.cyl([-15.4, y + 1.8, -54.0], [0.4, 3.6, 0.4], OAK)
    b.add("torus", [-15.4, y + 5.2, -54.0], [4.0, 0.9, 4.0], BRASS, r=[1.0, 0.6, 0.0], collide=False, material="metal")
    # ---- outside: courses of brick lozenges, tall windows, star boards
    for side, at, a, c, holes in (("x-", x0, z0, z1, [(-64.0, -56.4, y - 14.0, y - 5.0)]), ("z+", z1, x0, x1, [])):
        panels(b, side, at, a + 0.05, c - 0.05, 46.4 if side == "z+" else CAS + 0.4, STAR - 0.1, wall, "gol_sgraf", 5.4, holes=holes)
        on(b, side, at, (a + c) / 2.0, STAR + 0.1, c - a, 0.7, 0.6, CREAM)
    lancet(b, "x-", x0, -53.6, 42.4, 2.2, 6.0)
    lancet(b, "x-", x0, -68.0, 42.4, 2.2, 6.0)
    on(b, "x-", x0, -60.2, 45.6, 3.0, 3.0, 0.3, CREAM)
    on(b, "x-", x0, -60.2, 45.6, 2.5, 2.5, 0.06, "#24386a", proud=0.3, decal="gol_star")


def topiary(b: ArenaArea, x: float, z: float, y: float, kind: int) -> None:
    """A clipped yew in a stone tub, snow on it: a cone, a stack or a beast."""
    b.box([x, y + 0.7, z], [2.6, 1.4, 2.6], STONE_DARK)
    g = "#2a6a4a"
    if kind == 0:
        b.cone([x, y + 4.4, z], [3.2, 6.2, 3.2], g)
        b.cone([x, y + 6.4, z], [1.7, 2.6, 1.7], SNOW, collide=False)
    elif kind == 1:
        for k, s in enumerate((3.0, 2.3, 1.6)):
            b.box([x, y + 2.3 + k * 1.9, z], [s, 1.5, s], g)
            b.box([x, y + 3.16 + k * 1.9, z], [s + 0.05, 0.22, s + 0.05], SNOW, collide=False)
            b.box([x, y + 1.5 + k * 1.9, z], [0.5, 0.5, 0.5], TIMBER, collide=False)
    else:                                  # a hare, sitting up
        b.box([x, y + 2.6, z], [2.0, 2.4, 2.4], g)
        b.box([x, y + 4.5, z + 0.5], [1.5, 1.4, 1.5], g)
        for s in (-1, 1):
            b.box([x + s * 0.4, y + 6.0, z + 0.3], [0.4, 1.7, 0.5], g, collide=False)
        b.box([x, y + 5.28, z + 0.5], [1.4, 0.18, 1.4], SNOW, collide=False)


def pine(b: ArenaArea, x: float, z: float, y: float, s: float = 1.0) -> None:
    """A snowy fir, stepped."""
    b.box([x, y + 1.0 * s, z], [1.2 * s, 2.0 * s, 1.2 * s], TIMBER)
    b.box([x, y + 6.8 * s, z], [0.6 * s, 9.6 * s, 0.6 * s], TIMBER, collide=False)
    for k in range(4):
        w = (6.4 - k * 1.5) * s
        b.box([x, y + (2.6 + k * 2.3) * s, z], [w, 1.7 * s, w], "#245a48", collide=k == 0, r=[0.0, 0.0 if k == 0 else 0.4 * k, 0.0])
        b.box([x, y + (3.56 + k * 2.3) * s, z], [w * 0.92, 0.3 * s, w * 0.92], SNOW, collide=False, r=[0.0, 0.4 * k, 0.0])
    b.box([x, y + 12.0 * s, z], [0.8 * s, 1.6 * s, 0.8 * s], "#245a48", collide=False)


def _castle(b: ArenaArea) -> None:
    """The garden on the rampart, the forecourt, and the walls round them."""
    y = CAS
    # ---- the curtain wall along the north, and round the garden's west end
    for a, c in ((-80.0, -34.0), (40.0, 80.0)):
        b.box([(a + c) / 2.0, y + 7.0, -72.8], [c - a, 14.0, 1.6], "#8a86a0")
        panels(b, "z+", -72.0, a, c, y + 0.4, y + 14.0, "#8a86a0", "gol_ashlar", 7.0)
        n = int((c - a) / 4.6)
        for k in range(n):
            u = a + (c - a) * (k + 0.5) / n
            b.box([u, y + 15.2, -72.8], [2.5, 2.4, 1.7], "#8a86a0")
            b.box([u, y + 16.52, -72.8], [2.6, 0.24, 1.8], SNOW, collide=False)
    b.box([-80.8, y + 5.0, -61.0], [1.6, 10.0, 22.0], "#8a86a0")
    panels(b, "x+", -80.0, -72.0, -50.0, y + 0.4, y + 10.0, "#8a86a0", "gol_ashlar", 7.0)
    for k in range(5):
        b.box([-80.8, y + 11.2, -70.0 + k * 4.6], [1.7, 2.4, 2.5], "#8a86a0")
        b.box([-80.8, y + 12.52, -70.0 + k * 4.6], [1.8, 0.24, 2.6], SNOW, collide=False)
    # the stair's side walls, and the drop beside the Crooked Lane's top
    parapet(b, "x", -50.5, -80.0, -77.0, y, height=3.4)
    parapet(b, "x", -50.5, -67.0, -64.0, y, height=3.4)
    # ---- the garden: a frozen basin with an ice swan, beds, yews, firs
    b.box([-57.0, y + 0.5, -61.0], [13.0, 1.0, 9.0], STONE)
    b.box([-57.0, y + 1.06, -61.0], [11.4, 0.12, 7.4], ICE, material="glass", alpha=0.85)
    b.box([-57.0, y + 1.14, -61.0], [11.0, 0.04, 7.0], "#ffffff", collide=False, alpha=-1.0, decal="gol_icecracks")["dw"] = 1
    b.box([-57.0, y + 1.5, -61.0], [3.0, 1.0, 2.0], ICE, material="glass", alpha=0.8)
    b.add("rbox", [-57.2, y + 2.7, -61.0], [3.2, 1.6, 1.8], "#d8f0ff", material="glass", alpha=0.9)
    b.box([-58.8, y + 4.3, -61.0], [0.7, 2.8, 0.7], "#d8f0ff", r=[0.0, 0.0, 0.16], material="glass", alpha=0.9, collide=False)
    b.box([-59.4, y + 5.8, -61.0], [1.3, 0.7, 0.8], "#d8f0ff", material="glass", alpha=0.9, collide=False)
    b.box([-60.2, y + 5.7, -61.0], [0.5, 0.3, 0.4], "#f0a040", collide=False)
    for s in (-1, 1):
        b.box([-56.6, y + 3.4, -61.0 + s * 1.1], [2.8, 1.5, 0.3], "#e8f8ff", r=[0.2 * s, 0.0, 0.0], material="glass", alpha=0.85, collide=False)
    for k, (x, z) in enumerate(((-66.4, -56.0), (-66.4, -66.0), (-47.6, -56.0), (-47.6, -66.0), (-38.0, -53.0), (-38.0, -69.0))):
        topiary(b, x, z, y, k % 3)
    for x, z, s in ((-77.0, -69.0, 1.1), (-70.6, -69.6, 0.9), (-77.4, -61.6, 0.8), (-42.2, -69.6, 1.0), (-52.4, -70.0, 0.8), (-60.4, -70.2, 0.95)):
        pine(b, x, z, y, s)
    for x0, x1, z in ((-64.0, -50.0, -54.4), (-64.0, -50.0, -67.4)):
        b.box([(x0 + x1) / 2.0, y + 1.1, z], [x1 - x0, 2.2, 1.6], "#2a6a4a")
        snow(b, (x0 + 0.05, x1 - 0.05, z - 0.75, z + 0.75), y + 2.2, 0.34)
    bench(b, -72.0, -60.0, y, "z", 5.4, snowy=True)
    for x, z in ((-70.0, -52.4), (-44.0, -61.0)):
        post_lamp(b, x, z, y)
    for x, z, w, d in ((-60.0, -51.4, 5.0, 1.6), (-40.0, -61.0, 2.4, 6.0), (-74.4, -57.0, 3.0, 3.0)):
        drift(b, x, z, y, w, d)
    # ---- the forecourt: the frozen fountain, the gate nobody opens tonight,
    # sentry boxes, a cannon asleep under snow, the emperor's sleigh
    b.cyl([64.0, y + 0.9, -58.0], [12.0, 1.8, 12.0], STONE)
    b.cyl([64.0, y + 1.84, -58.0], [10.6, 0.1, 10.6], ICE, material="glass", alpha=0.85, collide=False)
    b.cyl([64.0, y + 3.4, -58.0], [2.0, 4.4, 2.0], STONE)
    b.cyl([64.0, y + 5.8, -58.0], [5.6, 0.7, 5.6], STONE)
    b.cyl([64.0, y + 7.4, -58.0], [1.0, 3.0, 1.0], STONE)
    b.add("star", [64.0, y + 10.0, -58.0], [2.6, 2.6, 0.5], GOLD, collide=False, material="metal")
    for k in range(12):
        a = k * math.tau / 12.0
        h = 2.2 + (k * 5 % 4) * 0.5
        b.cone([64.0 + math.cos(a) * 2.5, y + 5.5 - h / 2.0, -58.0 + math.sin(a) * 2.5], [0.6, h, 0.6], ICE, r=[math.pi, 0.0, 0.0],
               collide=False, material="glass", alpha=0.9)
    gx = 80.0
    b.box([gx + 0.8, y + 8.0, -57.0], [1.6, 16.0, 30.0], "#8a86a0")
    panels(b, "x-", gx, -72.0, -42.0, y + 0.4, y + 16.0, "#8a86a0", "gol_ashlar", 7.0, holes=[(-63.0, -51.0, y, y + 13.0)])
    on(b, "x-", gx, -57.0, y + 6.5, 12.0, 12.9, 0.5, STONE, solid=True)
    on(b, "x-", gx, -57.0, y + 5.4, 9.0, 10.8, 0.1, OAK, proud=0.5, decal="gol_door")
    on(b, "x-", gx, -57.0, y + 13.6, 13.6, 0.9, 1.2, STONE_DARK)
    on(b, "x-", gx, -57.0, y + 14.15, 13.4, 0.22, 1.1, SNOW)
    for z in (-65.0, -49.0):
        b.box([gx - 0.2, y + 11.05, z], [3.0, 21.9, 4.4], "#8a86a0")
        lancet(b, "x-", gx - 1.7, z, y + 13.0, 1.6, 4.0)
        spire(b, gx - 0.2, z, y + 22.0, 4.4, 10.0, VERDI)
    for z in (-51.0, -63.0):                        # the sentries' boxes, striped
        b.box([76.8, y + 3.6, z], [2.6, 7.2, 2.8], CHERRY, decal="gol_awning")["dw"] = 1
        b.cone([76.8, y + 8.0, z], [3.8, 1.8, 3.8], SLATE, collide=False)
        on(b, "x-", 75.5, z, y + 3.2, 1.7, 5.4, 0.05, "#1a1420")
    # the cannon
    b.cyl([47.4, y + 1.9, -68.6], [1.7, 5.4, 1.7], "#5a5e6a", r=[math.pi / 2.0 - 0.12, 0.6, 0.0], collide=False, material="metal")
    b.box([47.4, y + 1.0, -68.4], [2.0, 2.0, 3.4], OAK)
    for s in (-1, 1):
        b.cyl([47.4 + s * 1.3, y + 1.0, -68.6], [2.0, 0.4, 2.0], TIMBER, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for k in range(3):
        b.sphere([50.6 + k * 1.1, y + 0.55, -69.4], [1.1, 1.1, 1.1], "#3a3e4a", material="metal")
    b.sphere([51.6, y + 1.4, -69.4], [1.1, 1.1, 1.1], "#3a3e4a", material="metal")
    # the sleigh
    sx, sz = 71.6, -46.8
    b.add("rbox", [sx, y + 2.4, sz], [6.4, 2.0, 3.0], CHERRY)
    b.add("rbox", [sx + 2.6, y + 4.0, sz], [1.4, 2.6, 3.0], CHERRY)
    b.add("rbox", [sx - 3.4, y + 3.0, sz], [1.0, 2.4, 2.4], GOLD, material="metal", collide=False)
    b.box([sx, y + 3.45, sz], [3.6, 0.3, 2.4], "#f0e0c8", collide=False)
    for s in (-1, 1):
        b.box([sx, y + 0.35, sz + s * 1.2], [8.0, 0.24, 0.24], GOLD, collide=False, material="metal")
        for dx in (-2.0, 2.0):
            b.box([sx + dx, y + 0.95, sz + s * 1.2], [0.24, 1.1, 0.24], GOLD, collide=False, material="metal")
    for x, z in ((44.6, -53.4), (44.6, -68.6 + 1.0), (56.4, -49.4), (71.4, -68.4), (71.4, -51.6)):
        post_lamp(b, x, z, y)
    for k, (x, z) in enumerate(((42.0, -55.4), (42.0, -66.6), (58.0, -69.4), (66.0, -69.4))):
        topiary(b, x, z, y, k % 2)
    for x, z, w, d in ((75.0, -70.4, 6.0, 1.8), (56.0, -70.6, 5.0, 1.6), (78.0, -44.6, 2.0, 2.6)):
        drift(b, x, z, y, w, d)


# ================================================================ the far bank
MSTAIR = (73.4, 78.9, 38.0, 49.0)                  # the mill's stair: lane x0, x1; top z, foot z
WHEEL = (51.9, 3.2, 44.4, 7.6)                     # the mill wheel: x, y, z of its axle, its radius


def _glassblower(b: ArenaArea) -> None:
    """The Glassblower's: one tall hot room, a furnace like a beehive, and
    every colour light can be made to go through."""
    r, inner = GLASSW, inside(GLASSW)
    x0, x1, z0, z1 = r
    y, ceil, eave = SQ, 27.0, 28.0
    wall = "#c86a4a"
    w = _walls(OAK, OAK)
    w.add("x", z1 - 0.5, x0, x1, y, eave, wall, [_door(66.0, 71.6, y), _win(61.8, 64.4, y + 3.2, y + 8.4), _win(73.4, 77.6, y + 3.2, y + 8.4)],
          t=T, out=1)
    w.add("x", z0 + 0.5, x0, x1, y, eave, wall, [], t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, y, eave, wall, [_door(-0.6, 5.0, y), _win(-6.0, -2.4, y + 3.2, y + 8.4), _win(7.6, 12.2, y + 3.2, y + 8.4)],
          t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, y, eave, wall, [], t=T, out=1)
    w.build(b)
    sills(b, w)
    slab(b, inner, ceil + 1.0, 1.0, OAK)
    paint_room(b, w, inner, y, ceil, "#e8b070", floor=TERRA, decal="gol_floortiles", ceil="#8a5a3a")
    beams(b, inner, ceil, "x", 4.6)
    # ---- the furnace, its three glory holes, the kiln beside it
    fx0, fz0 = 74.4, -1.6
    b.cyl([fx0, y + 3.0, fz0], [9.0, 6.0, 9.0], BRICKRED, decal="gol_bricks")["dw"] = 1
    b.add("hemi", [fx0, y + 7.2, fz0], [7.8, 2.6, 7.8], BRICKRED)
    b.box([fx0, y + 3.05, fz0], [9.0, 6.1, 9.0], BRICKRED, alpha=0.0)
    b.cyl([fx0, (y + 8.0 + ceil) / 2.0, fz0], [2.4, ceil - y - 8.0, 2.4], BRICKRED, decal="gol_bricks")["dw"] = 1
    for k, (dx, dz) in enumerate(((-3.9, 0.0), (-2.75, 2.75), (0.0, 3.9))):
        yaw = [-math.pi / 2.0, -math.pi / 4.0, 0.0][k]
        b.box([fx0 + dx, y + 3.6, fz0 + dz], [2.0, 2.0, 0.5], STONE_DARK, r=[0.0, yaw, 0.0], collide=False)
        b.box([fx0 + dx * 1.05, y + 3.6, fz0 + dz * 1.05], [1.3, 1.3, 0.5], "#ff9a3a", r=[0.0, yaw, 0.0], collide=False, material="neon")
    b.box([65.0, y + 2.0, -5.6], [5.0, 4.0, 2.6], BRICKRED, decal="gol_bricks")["dw"] = 1
    on(b, "z+", -4.3, 65.0, y + 2.0, 2.0, 1.6, 0.08, EMBER, material="neon")
    # ---- the bench, the marver, the bucket, the shelves of glass
    bench(b, 68.6, 1.6, y, "z", 5.0)
    b.box([66.4, y + 1.4, -1.6], [2.4, 2.8, 2.4], IRON, material="metal")
    b.cyl([71.0, y + 0.9, 5.4], [1.6, 1.8, 1.6], OAK)
    b.cyl([71.0, y + 1.76, 5.4], [1.3, 0.1, 1.3], "#5a9ac8", collide=False, material="glass", alpha=0.7)
    shelf(b, "x-", inner[1], 9.0, y, 7.6, 8.4, "gol_glass", OAK, 1.3, 3.8)
    shelf(b, "z+", inner[2], 71.6 - 1.0, y, 3.4, 8.4, "gol_glass", OAK, 1.2, 3.4)
    b.box([63.0, y + 1.5, 9.8], [2.0, 3.0, 5.0], OAK)
    b.box([63.0, y + 3.1, 9.8], [2.3, 0.2, 5.3], OAK_LIGHT)
    for k, c in enumerate((RUBY, "#f4a030", EMERALD, SAPPHIRE, AMETHYST)):
        b.cyl([63.0, y + 3.7, 8.0 + k * 0.95], [0.6, 1.0, 0.6], c, material="glass", alpha=0.8, collide=False)
        b.sphere([63.0, y + 4.5, 8.0 + k * 0.95], [0.8, 0.8, 0.8], c, material="glass", alpha=0.75, collide=False)
    # ---- the roof and its fronts, a sign of coloured glass
    pitch(b, r, eave, 10.4, "z", TILE, gable=wall, ends=(-1,))
    stepped(b, "z+", z1, x0 + 0.1, x1 - 0.1, eave, 11.4, wall, CREAM, n=5, eye="gol_sun")
    b.box([fx0, eave + 7.5, fz0], [3.2, 9.0, 3.2], BRICKRED, decal="gol_bricks")["dw"] = 1
    b.box([fx0, eave + 12.2, fz0], [3.8, 0.5, 3.8], STONE_DARK)
    SMOKES.append((fx0, eave + 13.0, fz0))
    for u in (z0 + 0.5, z1 - 0.5):
        on(b, "x-", x0, u, (y + eave) / 2.0, 0.9, eave - y, 0.045, CREAM)
    for u in (x0 + 0.5, x1 - 0.5):
        on(b, "z+", z1, u, (y + eave) / 2.0, 0.9, eave - y, 0.045, CREAM)
    on(b, "x-", x0, 3.0, y + 11.6, 21.8, 0.6, 0.5, CREAM)
    on(b, "z+", z1, 70.0, eave - 0.4, 19.8, 0.7, 0.5, CREAM)
    on(b, "x-", x0, 2.2, y + 9.6, 8.0, 1.3, 0.16, "#3a1c14", decal=sign_decal("GLASSBLOWER", "#3a1c14", "#ffd27a", 6.1))
    LAMPS.append(lantern_arm(b, "x-", x0, 6.4, y + 7.6))
    LAMPS.append(lantern_arm(b, "z+", z1, 65.2, y + 9.4))
    pool(b, 56.6, 2.2, y, 6.0)
    pool(b, 68.8, 17.4, y, 6.0)


def _linden(b: ArenaArea) -> None:
    """The linden yard: the old tree with its lanterns, the giant the children
    have built of snow (they know who it is)."""
    y = SQ
    x, z = 71.0, 23.0
    b.cyl([x, y + 0.6, z], [9.0, 1.2, 9.0], STONE_DARK)
    b.cyl([x, y + 1.24, z], [8.2, 0.14, 8.2], SNOW, collide=False)
    b.box([x, y + 6.0, z], [2.6, 10.0, 2.6], "#4a3a34")
    b.box([x, y + 1.9, z], [3.6, 1.6, 3.6], "#4a3a34")
    for k in range(9):
        a = k * 2.4
        h = 9.0 + (k % 4) * 1.6
        ln = 5.4 - (k % 3) * 0.9
        cx, cz = x + math.sin(a) * ln * 0.42, z + math.cos(a) * ln * 0.42
        b.box([cx, y + h + 1.2, cz], [0.8, 0.8, ln], "#4a3a34", r=[-0.62, a, 0.0], collide=False)
        b.box([cx, y + h + 1.72, cz], [0.7, 0.3, ln * 0.9], SNOW, r=[-0.62, a, 0.0], collide=False)
        ex, ez = x + math.sin(a) * ln * 0.86, z + math.cos(a) * ln * 0.86
        b.box([ex, y + h + 3.0, ez], [0.4, 0.4, ln * 0.7], "#4a3a34", r=[-1.0, a + 0.5, 0.0], collide=False)
        TREE.append((ex, y + h + 1.6, ez))
    for a in range(4):
        dx, dz = [(5.6, 0.0), (0.0, 5.6), (-5.6, 0.0), (0.0, -5.6)][a]
        if a != 1:
            bench(b, x + dx, z + dz, y, "z" if dx else "x", 4.6, snowy=a != 0)
    # the snow giant: coal for eyes, a slip of paper on its brow, somebody's scarf
    gx, gz = 61.6, 27.0
    b.add("rbox", [gx, y + 1.5, gz], [3.4, 3.0, 2.6], SNOW)
    b.add("rbox", [gx, y + 4.0, gz], [3.8, 2.6, 2.4], SNOW)
    b.add("rbox", [gx, y + 6.3, gz], [1.9, 2.0, 1.9], SNOW)
    for s in (-1, 1):
        b.add("rbox", [gx + s * 2.3, y + 3.5, gz + 0.2], [1.1, 3.4, 1.3], SNOW, collide=False)
        b.box([gx + s * 0.4, y + 6.5, gz - 0.98], [0.3, 0.3, 0.1], "#1a1a20", collide=False)
    b.box([gx, y + 7.0, gz - 0.99], [0.9, 0.5, 0.06], CREAM, collide=False, decal="gol_glyph", r=[0.0, math.pi, 0.0])
    b.box([gx, y + 5.3, gz], [2.3, 0.6, 2.3], CHERRY, collide=False)
    b.box([gx + 0.8, y + 4.3, gz - 1.26], [0.7, 2.0, 0.16], CHERRY, collide=False)
    for px, pz in ((55.6, 27.4), (77.6, 16.4)):
        post_lamp(b, px, pz, y)
    for dx, dz, w, d in ((78.0, 28.4, 3.0, 2.4), (62.0, 15.2, 3.0, 1.4), (53.0, -5.4, 2.6, 2.6), (66.0, 29.0, 4.0, 1.4)):
        drift(b, dx, dz, y, w, d)
    b.box([57.8, y + 1.3, -4.0], [2.6, 2.6, 5.0], OAK, decal="gol_crate")["dw"] = 1
    snow(b, (56.6, 59.0, -6.4, -1.6), y + 2.6, 0.3)
    parapet(b, "x", 29.5, 54.0, 60.6, y, piers=6.0)


def _mill(b: ArenaArea) -> None:
    """The mill: the wheel in its bay of ice, its gears on the yard's floor,
    the stones over them, and sacks of something that is not flour."""
    r, inner = MILL, inside(MILL)
    x0, x1, z0, z1 = r
    top, eave = 24.6, 25.4
    wall = "#9a8a78"
    well = (MSTAIR[0], MSTAIR[1], MSTAIR[2], 47.6)
    w = _walls(OAK, OAK)
    up0, up1 = SQ + 3.2, SQ + 6.8
    w.add("x", z1 - 0.5, x0, x1, LOW, eave, wall,
          [_door(60.0, 66.0, LOW, 8.4), _win(69.0, 72.0, LOW + 3.4, LOW + 7.0)] + [_win(x, x + 2.8, up0, up1) for x in (57.0, 65.4, 73.6)],
          t=T, out=1)
    w.add("x", z0 + 0.5, x0, x1, LOW, eave, wall, [_door(61.4, 67.0, SQ), _win(56.0, 58.8, up0, up1), _win(70.6, 73.4, up0, up1)], t=T, out=-1)
    w.add("z", x0 + 0.5, z0 + T, z1 - T, LOW, eave, wall, [_win(33.4, 36.0, up0, up1), _win(40.6, 43.4, up0, up1), _win(48.0, 50.8, up0, up1)], t=T, out=-1)
    w.add("z", x1 - 0.5, z0 + T, z1 - T, LOW, eave, wall, [_win(33.0, 36.0, up0, up1)], t=T, out=1)
    w.build(b)
    sills(b, w)
    for piece in carve(inner, [well]):
        slab(b, piece, SQ, 0.6, OAK)
    slab(b, inner, top + 0.6, 0.6, OAK)
    climb(b, "z", MSTAIR[3], MSTAIR[2], MSTAIR[0], MSTAIR[1], LOW, SQ, OAK, LOW, offs=(1.6, 1.9))
    flight_rail(b, "z", MSTAIR[0] + 0.2, MSTAIR[3], MSTAIR[2], LOW, SQ, TIMBER, cap=IRON, rise=1.25)
    rail(b, "z", MSTAIR[0] - 0.3, MSTAIR[2] + 0.1, 48.2, SQ, OAK, cap=IRON, screen=2.2)
    rail(b, "x", 47.9, MSTAIR[0], MSTAIR[1], SQ, OAK, cap=IRON, screen=2.2)
    paint_room(b, w, inner, LOW, SQ - 0.6, "#b8a488", floor=STONE_DARK, decal="gol_flags", ceil="#8a7258", ceil_skip=[well])
    paint_room(b, w, inner, SQ, top, "#c8a878", floor=OAK_LIGHT, decal="gol_planks", ceil="#a88458", floor_skip=[well])
    beams(b, inner, SQ - 0.6, "z", 4.8, skip=[well])
    beams(b, inner, top, "z", 4.8)
    # ---- the yard floor: what the gears stand in (they turn: rigs)
    y = LOW
    b.box([57.0, y + 0.4, 44.4], [3.6, 0.8, 10.4], STONE)
    for z in (38.4, 50.4):
        b.box([57.0, y + 2.6, z], [1.4, 5.2, 1.2], TIMBER)
    b.box([57.0, y + 4.6, 44.4], [3.0, 8.4, 9.6], TIMBER, alpha=0.0)
    b.box([61.4, y + 4.7, 44.4], [2.8, 9.4, 2.8], TIMBER, alpha=0.0)
    b.box([61.4, y + 0.4, 44.4], [3.0, 0.8, 3.0], STONE)
    for k, (x, z) in enumerate(((56.6, 32.8), (58.8, 32.6), (61.0, 32.8), (57.8, 34.6), (77.4, 34.2), (75.4, 33.0), (77.2, 36.4))):
        sack(b, x, z, y, ["#c8b088", "#b89a6a", "#d8c49a"][k % 3], 2.2)
    table(b, 68.6, 34.0, y, 5.6, 2.6, OAK)
    b.box([67.6, y + 3.4, 34.0], [1.2, 0.8, 1.2], OAK_LIGHT)
    b.cyl([69.4, y + 3.5, 34.0], [0.6, 1.0, 0.6], COPPER, collide=False, material="metal")
    wall_pic(b, "z-", inner[2], 65.4, y + 6.0, 4.4, 2.4, "gol_nogold")
    for x in (56.4, 58.6):
        barrel(b, x, 52.2, y, 2.8)
    # ---- the stones, the hopper, the hoist's trapdoor and its chain
    y = SQ
    b.box([61.4, y + 0.6, 42.0], [6.4, 1.2, 6.4], OAK)
    b.cyl([61.4, y + 1.7, 42.0], [5.6, 1.0, 5.6], "#b8b4ac", decal="gol_millstone")
    b.box([61.4, y + 3.6, 42.0], [4.6, 2.8, 4.6], OAK, alpha=0.0)
    for dx in (-2.8, 2.8):
        b.box([61.4 + dx, y + 3.6, 42.0], [0.4, 6.0, 0.4], TIMBER)
    b.box([61.4, y + 6.5, 42.0], [6.0, 0.4, 0.5], TIMBER, collide=False)
    b.cone([61.4, y + 5.2, 42.0], [3.4, 2.8, 3.4], OAK_LIGHT, r=[math.pi, 0.0, 0.0], collide=False)
    for k, (x, z) in enumerate(((56.4, 32.4), (58.4, 32.6), (70.2, 52.0), (72.2, 52.2), (68.0, 52.2), (71.0, 50.0))):
        sack(b, x, z, y, ["#c8b088", "#b89a6a"][k % 2], 2.4)
    b.box([70.0, y + 0.1, 33.6], [3.6, 0.16, 3.6], OAK, collide=False, decal="gol_crate")["dw"] = 1
    b.cyl([70.0, y + 4.9, 33.6], [0.16, 9.4, 0.16], IRON, collide=False, material="metal")
    candle(b, 56.4, 51.6, y + 2.4)
    b.box([56.4, y + 1.2, 51.6], [1.8, 2.4, 1.8], OAK)
    # ---- the roof, the hoist beam over the yard door
    pitch(b, r, eave, 11.0, "x", TILE_DARK, gable=wall)
    for x in (60.0, 71.0):
        dormer(b, "z+", 51.4, x, eave + 2.0, wall, TILE_DARK, d=5.0, dark=x == 60.0)
    dormer(b, "z-", 32.6, 66.0, eave + 2.0, wall, TILE_DARK, d=5.0)
    chimney(b, 74.0, 46.0, eave + 5.0, 7.0)
    for side, at, yb in (("z+", z1, LOW), ("z-", z0, SQ)):
        for u in (x0 + 0.5, x1 - 0.5):
            on(b, side, at, u, (yb + eave) / 2.0, 0.9, eave - yb, 0.045, OAK)
    panels(b, "z+", z1, x0 + 1.0, x1 - 1.0, SQ - 0.2, eave - 0.6, wall, "gol_timber", 6.0, high=5.2,
           holes=[(x - 0.6, x + 3.4, up0 - 0.6, up1 + 0.6) for x in (57.0, 65.4, 73.6)])
    on(b, "z+", z1, 67.0, SQ - 0.4, 26.0, 0.6, 0.14, OAK)
    panels(b, "x-", x0, z0 + 0.1, z1 - 0.1, 11.6, eave - 0.2, wall, "gol_timber", 5.8, high=6.6,
           holes=[(32.8, 36.6, up0 - 0.6, up1 + 0.6), (40.0, 44.0, up0 - 0.6, up1 + 0.6), (47.4, 51.4, up0 - 0.6, up1 + 0.6)])
    panels(b, "x-", x0, z0 + 4.0, z1 - 0.1, 0.1, 11.4, STONE_DARK, "gol_ashlar", 5.6)
    LAMPS.append(lantern_arm(b, "z+", z1, 67.6, LOW + 8.0))
    LAMPS.append(lantern_arm(b, "z-", z0, 68.6, SQ + 8.0))
    pool(b, 63.0, 57.4, LOW, 6.0)
    pool(b, 64.2, 27.4, SQ, 5.0)
    # ---- the wheel's box (it turns: rigs) and what it hangs on
    wx, wy, wz, wr = WHEEL
    b.box([wx, 5.4, wz], [2.8, 10.6, wr * 1.86], OAK, alpha=0.0)
    for z in (wz - wr - 0.9, wz + wr + 0.9):
        b.box([wx, 1.2, z], [3.4, 2.4, 1.2], STONE_DARK)
        snow(b, (wx - 1.6, wx + 1.6, z - 0.5, z + 0.5), 2.4, 0.3)
    # ---- the yard: a cart, a woodpile, hens' house, drifts
    y = LOW
    woodpile(b, 76.6, 55.4, y, 5.6, "x", 3.4)
    b.box([72.0, y + 2.3, 64.6], [7.0, 0.5, 3.8], OAK)
    for dz in (-1.8, 1.8):
        b.box([72.0, y + 3.2, 64.6 + dz], [7.0, 1.4, 0.3], OAK)
        for dx in (-2.4, 2.4):
            b.cyl([72.0 + dx, y + 1.4, 64.6 + dz * 1.25], [2.8, 0.4, 2.8], TIMBER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([72.0, y + 1.0, 64.6], [5.0, 2.0, 2.6], TIMBER)
    for k in range(4):
        sack(b, 69.8 + k * 1.5, 64.6, y + 2.55, ["#c8b088", "#b89a6a"][k % 2], 1.7)
    b.box([78.0, y + 1.6, 69.4], [3.0, 2.0, 3.0], OAK_LIGHT)
    for s, yaw in ((1.0, math.pi / 2.0), (-1.0, -math.pi / 2.0)):
        b.wedge([78.0 + s * 0.95, y + 3.3, 69.4], [3.6, 1.4, 1.9], TILE, r=[0.0, yaw, 0.0], collide=False)
    on(b, "z-", 67.9, 78.0, y + 1.4, 1.0, 1.4, 0.05, "#1a1420")
    b.box([78.0, y + 0.3, 69.4], [2.0, 0.6, 2.0], TIMBER)
    post_lamp(b, 61.6, 69.0, y)
    for x, z, w, d in ((52.6, 68.6, 2.6, 4.0), (66.0, 70.2, 6.0, 1.6), (79.0, 60.0, 1.4, 4.0)):
        drift(b, x, z, y, w, d)



# ================================================================= the lower lane
def _lowerlane(b: ArenaArea) -> None:
    y = LOW
    # ---- the belvedere: benches, a stone table with the view cut into it
    bench(b, -27.0, 68.6, y, "x", 6.0, snowy=True)
    bench(b, -11.0, 68.6, y, "x", 6.0, snowy=True)
    b.cyl([-19.0, y + 1.4, 68.8], [2.6, 2.8, 2.6], STONE)
    b.cyl([-19.0, y + 2.95, 68.8], [4.0, 0.3, 4.0], STONE_DARK)
    b.cyl([-19.0, y + 3.12, 68.8], [3.4, 0.05, 3.4], BRASS, collide=False, material="metal")
    for x in (-32.0, -6.0):
        b.box([x, y + 1.0, 65.0], [2.6, 2.0, 2.6], STONE)
        b.box([x, y + 2.2, 65.0], [3.0, 0.4, 3.0], STONE_DARK)
        b.sphere([x, y + 3.5, 65.0], [2.4, 2.4, 2.4], STONE)
        b.box([x, y + 4.5, 65.0], [1.4, 0.4, 1.4], SNOW, collide=False)
    for x, z in ((-56.0, 60.4), (-29.6, 63.6), (-8.4, 63.6), (12.0, 60.4), (24.0, 69.0)):
        post_lamp(b, x, z, y)
    woodpile(b, -49.6, 51.4, y, 5.0, "x", 3.0)
    barrel(b, -28.4, 51.5, y, snowy=True)
    barrel(b, -26.0, 51.6, y, 2.6, snowy=True)
    crate(b, 9.6, 51.7, y, 2.6, snowy=True)
    crate(b, 22.4, 51.8, y, 2.8, snowy=True)
    sack(b, 24.6, 51.6, y)
    # a sledge left against the wall, the quay's bollards and rope
    b.box([-46.0, y + 0.7, 60.6], [5.0, 0.24, 2.2], OAK_LIGHT)
    for dz in (-0.9, 0.9):
        b.box([-46.0, y + 0.28, 60.6 + dz], [5.6, 0.36, 0.24], CHERRY)
    for z in (63.4, 67.0, 70.4):
        b.cyl([31.6, y + 0.9, z], [1.3, 1.8, 1.3], IRON, material="metal")
        b.cyl([31.6, y + 1.86, z], [1.5, 0.2, 1.5], SNOW, collide=False)
    for x, z, w, d in ((-77.6, 52.0, 3.0, 3.0), (-60.0, 61.2, 7.0, 1.2), (-22.8, 61.4, 3.0, 1.4), (6.0, 61.3, 7.0, 1.2),
                       (-31.0, 70.4, 5.0, 1.4), (23.0, 64.0, 2.4, 4.0), (-1.0, 51.0, 2.0, 1.2)):
        drift(b, x, z, y, w, d)
    # the narrow house, four paces wide, next to the inn
    house(b, (-64.0, -60.0, 32.0, 50.0), LOW, 29.0, "z+", PLUM, trim="#f0e0c8", rise=4.4, ridge="out", steps=3, seed=1, cols=1,
          ground_floor="none", first=0.0, chimneys=1, sides=("z-",), flush=13.0)
    shut_door(b, "z+", 50.0, -62.0, LOW, "#2a7a5a", w=2.6, h=6.0)


# ============================================================ on and by the ice
def _ice(b: ArenaArea) -> None:
    x0, x1, z0, z1 = RACE
    # skates' tracks and cracks, laid over the ice
    for i in range(12):
        z = -36.0 + i * 9.6
        flat(b, 42.0, z, ICE_Y, 15.6, 9.6, "gol_icecracks" if i % 2 else "gol_icecracks", yaw=0.0 if i % 3 else math.pi)
    # the walls of the race: the hill's own rock on both sides, stepped ledges of it, icicles
    for side, at, spans in (("x+", 34.0, [(-42.0, -26.0, ROW), (-26.0, -2.0, SQ), (-2.0, 0.6, SQ), (8.6, 50.0, SQ), (50.0, 53.0, LOW)]),
                            ("x-", 50.0, [(-42.0, -8.0, SQ), (-8.0, 9.0, SQ), (21.0, 34.0, SQ), (54.0, 56.0, LOW), (64.0, 72.0, LOW)]),
                            ("z+", 34.0, [(50.0, 54.0, SQ)]), ("z-", 54.0, [(50.0, 54.0, LOW)])):
        for a, c, top in spans:
            panels(b, side, at, a + 0.02, c - 0.02, 0.02, top - 0.1, ROCK, "gol_rock", 7.6)
    panels(b, "x+", 34.0, 61.0, 72.0, 0.02, LOW - 0.1, ROCK, "gol_rock", 5.4, high=4.9)
    rng = random.Random(1590)
    for side, at, za, zc, top in ((1.0, 34.0, -41.0, -3.0, 13.0), (1.0, 34.0, 25.0, 49.0, 6.0), (-1.0, 50.0, -41.0, 6.0, 13.0),
                                  (-1.0, 50.0, 23.0, 32.0, 12.0)):
        z = za
        while z < zc - 2.0:
            w, h, d = rng.uniform(2.6, 5.4), rng.uniform(1.6, top), rng.uniform(0.8, 2.0)
            w = min(w, zc - z)
            zz = z + w / 2.0
            b.box([at + side * d / 2.0, h / 2.0, zz], [d, h, w - 0.1], ROCK if rng.random() < 0.5 else ROCK_DARK)
            b.box([at + side * d / 2.0, h + 0.16, zz], [d, 0.32, w - 0.2], SNOW, collide=False)
            z += w + rng.uniform(0.0, 3.0)
        z = za
        while z < zc:
            h = rng.uniform(1.4, 4.6)
            b.cone([at + side * 0.3, (ROW if za < -8.0 and z < -26.0 and side > 0 else SQ if top > 5.0 else LOW) - 0.3 - h / 2.0, z],
                   [0.7, h, 0.7], ICE, r=[math.pi, 0.0, 0.0], collide=False, material="glass", alpha=0.85)
            z += rng.uniform(1.0, 3.2)
    # ---- the frozen fall at its head: curtains of ice in front of the rock,
    # a cave of blue light behind them
    panels(b, "z+", -42.0, 34.0, 50.0, 0.02, ROW + 0.4, ROCK, "gol_rock", 8.0)
    b.box([42.0, 11.0, -41.9], [9.0, 20.0, 0.1], "#2a6ad8", collide=False, material="neon", decal="gol_deepice")
    for k in range(15):
        x = 36.0 + k * 0.86
        h = 21.0 + math.sin(k * 1.7) * 2.4 - abs(k - 7) * 0.3
        d = 1.2 + (k * 5 % 4) * 0.5
        base = 0.0 if k % 3 else rng.uniform(2.0, 8.0)
        b.box([x, (base + h) / 2.0, -42.0 + d / 2.0 + 0.3], [0.8, h - base, d], ["#c8ecff", ICE, "#e4f6ff"][k % 3], material="glass", alpha=0.8)
        if base:
            b.cone([x, base - 1.0, -42.0 + d / 2.0 + 0.3], [0.8, 2.0, 0.8], ICE, r=[math.pi, 0.0, 0.0], collide=False, material="glass", alpha=0.8)
    for k in range(8):
        a = -1.2 + k * 0.34
        x, z = 42.0 + math.sin(a) * (4.0 + k % 3), -38.4 + math.cos(a) * 1.6
        h = 1.6 + (k * 7 % 5) * 0.5
        b.cone([x, h / 2.0, z], [2.0, h, 2.0], "#d8f2ff", material="glass", alpha=0.9)
    # ---- the arch out from under the hill, a lamp over it
    on(b, "x+", 34.0, 0.3, 6.2, 0.6, 12.4, 0.8, STONE_DARK, solid=True)
    on(b, "x+", 34.0, 8.9, 6.2, 0.6, 12.4, 0.8, STONE_DARK, solid=True)
    on(b, "x+", 34.0, 4.6, 12.7, 9.4, 1.0, 1.0, STONE_DARK, solid=True)
    LAMPS.append(lantern_arm(b, "x+", 34.0, 10.6 - 1.2, 8.6, 1.6))
    # ---- a fisherman's camp: a hole in the ice, a stool, a bucket, a fire in a pan
    b.cyl([45.4, 0.06, 26.0], [2.8, 0.1, 2.8], "#0c1a34", collide=False)
    b.add("torus", [45.4, 0.1, 26.0], [3.6, 0.8, 3.6], SNOW, collide=False)
    b.box([47.6, 0.7, 26.0], [1.4, 1.4, 1.4], OAK)
    b.cyl([46.8, 0.6, 28.4], [1.2, 1.2, 1.2], OAK)
    b.cyl([44.0, 0.5, 29.2], [1.8, 1.0, 1.8], IRON, material="metal")
    b.cyl([44.0, 1.02, 29.2], [1.4, 0.1, 1.4], EMBER, collide=False, material="neon")
    pool(b, 44.0, 29.2, ICE_Y, 4.6, "gol_fireglow")
    # ---- the water gate in the town wall, its bars let down into the ice
    b.box([42.0, 9.0, 73.0], [16.0, 8.0, 2.0], STONE_DARK)
    panels(b, "z-", 72.0, 34.0, 50.0, 5.0, 13.0, STONE_DARK, "gol_ashlar", 5.4)
    for k in range(10):
        b.box([34.8 + k * 1.6, 2.6, 72.6], [0.4, 5.2, 0.4], IRON, material="metal")
    b.box([42.0, 2.4, 72.6], [16.0, 0.4, 0.5], IRON, material="metal", collide=False)
    b.box([42.0, 2.5, 72.9], [16.0, 5.0, 0.1], IRON, alpha=0.0)
    snow(b, (34.1, 49.9, 72.1, 73.9), 13.0, 0.4)
    for k in range(4):
        b.box([36.0 + k * 4.0, 14.2, 73.0], [2.2, 2.4, 1.9], STONE_DARK)


# ================================================================ under the hill
def torch(b: ArenaArea, side: str, at: float, u: float, y: float) -> None:
    """A torch in an iron ring, and its light on the wall behind it."""
    ox, oz = OUT[side]
    way = ox + oz
    on(b, side, at, u, y - 0.2, 0.5, 0.9, 0.3, IRON, proud=0.06, material="metal")
    k = at + way * 0.85
    b.cyl([k, y + 0.3, u] if ox else [u, y + 0.3, k], [0.34, 1.7, 0.34], OAK, r=[0.0, 0.0, -0.3 * way] if ox else [0.3 * way, 0.0, 0.0],
          collide=False)
    WICKS.append((k + way * 0.2, y + 1.05, u) if ox else (u, y + 1.05, k + way * 0.2))
    b.box([at + way * 0.1, y + 1.0, u] if ox else [u, y + 1.0, at + way * 0.1], [6.4, 6.4, 0.02], "#ffffff",
          r=[0.0, TURN[side], 0.0], collide=False, alpha=-1.0, decal="gol_glow", material="neon")


def _dig(b: ArenaArea, r: Rect, wall: str, decal: str, floor: str, fdecal: str, ceil: str, cdecal: str, size: float = 6.2,
         holes: Optional[Dict[str, List[Tuple[float, float]]]] = None, sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
         skip: Sequence[Rect] = (), top: float = VAULT) -> None:
    """A room under the hill: its walls, its floor and its vault."""
    x0, x1, z0, z1 = r
    holes = holes or {}
    for side in sides:
        face = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}[side]
        at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side]
        a, c = (z0, z1) if side[0] == "x" else (x0, x1)
        panels(b, face, at, a + 0.02, c - 0.02, 0.05, top - 0.02, wall, decal, size,
               holes=[(p, q, -1.0, 40.0) for p, q in holes.get(side, ())])
    for piece in carve(r, list(skip)):
        tiled(b, piece, 0.0, floor, fdecal, 8.0)
    for px0, px1, pz0, pz1 in carve(r, SHAFTS):
        nx, nz = max(1, int(round((px1 - px0) / 8.0))), max(1, int(round((pz1 - pz0) / 8.0)))
        for i in range(nx):
            for j in range(nz):
                a0, a1 = px0 + (px1 - px0) * i / nx, px0 + (px1 - px0) * (i + 1) / nx
                c0, c1 = pz0 + (pz1 - pz0) * j / nz, pz0 + (pz1 - pz0) * (j + 1) / nz
                part = b.box([(a0 + a1) / 2.0, top - 0.04, (c0 + c1) / 2.0], [a1 - a0, 0.06, c1 - c0], ceil, collide=False, decal=cdecal)
                part["dw"] = 1


def crystals(b: ArenaArea, x: float, z: float, y: float, colour: str, s: float = 1.0, seed: int = 0) -> None:
    """A cluster of crystals, lit from within, standing out of the rock."""
    rng = random.Random(seed * 7 + 3)
    b.box([x, y + 0.5 * s, z], [3.4 * s, 1.0 * s, 3.0 * s], ROCK_DARK)
    b.box([x, y + 1.9 * s, z], [1.7 * s, 2.0 * s, 1.5 * s], colour, alpha=0.0)
    for k in range(6):
        a = k * 1.05 + seed
        h = (2.4 + rng.random() * 3.4) * s * (1.25 if k == 0 else 0.85)
        d = 0.0 if k == 0 else 0.85 * s
        lean = 0.0 if k == 0 else 0.32 + rng.random() * 0.3
        px, pz = x + math.sin(a) * d, z + math.cos(a) * d
        b.add("hexprism", [px + math.sin(a) * lean * h * 0.4, y + 0.8 * s + h * 0.42, pz + math.cos(a) * lean * h * 0.4],
              [0.95 * s, h, 0.85 * s], colour, r=[lean, a, 0.0], collide=False, material="neon" if k % 2 == 0 else "glass",
              alpha=1.0 if k % 2 == 0 else 0.75)
    CRYSTALS.append((x, y + 2.0 * s, z, colour))



def _under(b: ArenaArea) -> None:
    brick, dark = "#9a86a8", "#6a5a7c"
    # ---- the Great Laboratory: arches of brick, five furnaces that burn the
    # colours of the rainbow, the tower furnace in the middle of it all
    _dig(b, U_LAB, brick, "gol_bricks", STONE_DARK, "gol_flags", dark, "gol_bricks",
         holes={"x-": [(8.0, 16.0)], "x+": [(0.6, 8.6)], "z-": [(-24.0, -16.0)]})
    for x in (-19.0, -1.0):
        for z in (7.0, 19.4):
            b.box([x, VAULT / 2.0, z], [2.0, VAULT, 2.0], brick, decal="gol_bricks")["dw"] = 1
            b.box([x, 0.5, z], [2.6, 1.0, 2.6], STONE_DARK)
            b.box([x, 9.4, z], [2.6, 0.7, 2.6], STONE_DARK, collide=False)
            for s in (-1, 1):
                b.box([x + s * 1.7, 10.4, z], [1.4, 1.2, 1.8], brick, collide=False)
                b.box([x + s * 3.0, 11.2, z], [1.4, 0.9, 1.8], brick, collide=False)
        b.box([x, VAULT - 0.45, 13.0], [1.8, 0.8, 25.8], brick, collide=False)
    for z in (7.0, 19.4):
        b.box([-10.0, VAULT - 0.5, z], [31.8, 0.7, 1.7], brick, collide=False)
    for k, x in enumerate((-23.0, -16.0, -6.4, 1.6)):
        colour = [RUBY, "#ff9a2a", EMERALD, SAPPHIRE][k]
        b.box([x, 1.6, 23.9], [4.4, 3.2, 4.0], BRICKRED, decal="gol_bricks")["dw"] = 1
        b.add("hemi", [x, 4.3, 23.9], [4.0, 2.2, 3.6], BRICKRED)
        b.cyl([x, (5.2 + VAULT) / 2.0, 24.4], [1.2, VAULT - 5.2, 1.2], COPPER, material="metal")
        on(b, "z-", 21.9, x, 1.7, 2.4, 2.2, 0.16, IRON, material="metal")
        on(b, "z-", 21.9, x, 1.7, 1.8, 1.6, 0.05, colour, proud=0.16, material="neon")
        FURNACES.append((x, 0.0, 21.8, math.pi, k + 1))
        flat(b, x, 19.4, 0.0, 7.0, 6.0, ["gol_fireglow", "gol_fireglow", "gol_glow_green", "gol_glow_blue"][k], glow=True)
    # the tower furnace: it has not gone out since 1563
    b.cyl([-10.0, 1.0, 12.4], [8.0, 2.0, 8.0], STONE_DARK)
    b.cyl([-10.0, 5.0, 12.4], [5.0, 6.0, 5.0], BRICKRED, decal="gol_bricks")["dw"] = 1
    b.add("hemi", [-10.0, 8.8, 12.4], [4.6, 1.8, 4.6], COPPER, material="metal")
    b.cyl([-10.0, 10.8, 12.4], [1.4, 2.8, 1.4], COPPER, material="metal", collide=False)
    for k in range(4):
        a = k * math.pi / 2.0
        b.box([-10.0 + math.sin(a) * 2.3, 4.0, 12.4 + math.cos(a) * 2.3], [1.9, 2.3, 0.6], IRON, r=[0.0, a + 0.001, 0.0], collide=False, material="metal")
        b.box([-10.0 + math.sin(a) * 2.38, 4.0, 12.4 + math.cos(a) * 2.38], [1.4, 1.8, 0.6], EMBER, r=[0.0, a + 0.001, 0.0], collide=False, material="neon",
              decal="gol_fireglow")
    # the long tables, the shelf of failures, chalk on the wall
    table(b, -21.0, 3.6, 0.0, 6.0, 2.8, OAK)
    table(b, 3.6, 14.6, 0.0, 2.8, 7.0, OAK)
    for k, c in enumerate((AMETHYST, "#a8e030", RUBY)):
        flask(b, -23.0 + k * 1.7, 3.6, 3.0, c, 1.0)
    for k, c in enumerate((SAPPHIRE, "#f4a030", EMERALD, "#ff6ad0")):
        flask(b, 3.6, 12.0 + k * 1.7, 3.0, c, 0.9 + (k % 2) * 0.3)
    wall_pic(b, "z-", 0.0, -9.0, 6.2, 7.6, 4.6, "gol_formula", frame=OAK)
    wall_pic(b, "z-", 0.0, -1.0, 6.4, 4.0, 2.8, "gol_days", frame=OAK)
    shelf(b, "x-", 6.0, 13.0, 0.0, 6.6, 8.2, "gol_flasks", OAK, 0.9, 3.3)
    for x, z in ((-24.4, 18.6), (-24.6, 20.6), (4.2, 20.4)):
        barrel(b, x, z, 0.0, 2.8, "#6a8a9a")
    torch(b, "x+", -26.0, 4.0, 6.6)
    torch(b, "x+", -26.0, 20.0, 6.6)
    torch(b, "x-", 6.0, 22.4, 6.6)
    torch(b, "z+", 0.0, -14.4, 6.6)
    torch(b, "z+", 0.0, 3.6, 6.6)
    # the grating in the square over it: glass and iron, so its light shows up there
    gx0, gx1, gz0, gz1 = SH_GRATE
    b.box([(gx0 + gx1) / 2.0, SQ - 0.25, (gz0 + gz1) / 2.0], [gx1 - gx0, 0.5, gz1 - gz0], "#ffd890", material="glass", alpha=0.5)
    for k in range(3):
        b.box([gx0 + 1.0 + k * 1.0, SQ + 0.05, (gz0 + gz1) / 2.0], [0.2, 0.14, 4.0], IRON, collide=False, material="metal")
        b.box([(gx0 + gx1) / 2.0, SQ + 0.03, gz0 + 1.0 + k * 1.0], [4.0, 0.12, 0.2], IRON, collide=False, material="metal")
    # ---- the way out under the bridge, and up to the apothecary's
    stone = "#7c7a98"
    _dig(b, U_CULV, stone, "gol_ashlar", STONE_DARK, "gol_flags", dark, "gol_bricks", holes={"z+": [(14.0, 20.0)]}, sides=("z-", "z+"))
    _dig(b, U_APO, stone, "gol_ashlar", STONE_DARK, "gol_flags", dark, "gol_bricks", sides=("x-", "x+"))
    for x in (10.0, 24.0, 30.0):
        torch(b, "z+", 0.6, x, 6.8)
    for z in (13.0, 21.0, 29.0):
        torch(b, "x-", 20.0, z, 6.8)
    for x in (8.0, 20.0, 27.0):                     # ribs of dressed stone
        b.box([x, VAULT - 0.5, 4.6], [1.2, 0.8, 8.0], STONE_DARK, collide=False)
        for z in (0.85, 8.35):
            b.box([x, VAULT / 2.0, z], [1.2, VAULT - 0.1, 0.5], STONE_DARK)
    # ---- the crystal grotto
    rock = "#5c6a92"
    _dig(b, U_GROT, rock, "gol_rock", "#4a5678", "gol_rock", "#3c4668", "gol_rock", 7.4,
         holes={"x+": [(8.0, 16.0)], "z+": [(-58.0, -52.0)]})
    rng = random.Random(77)
    for k, (x, z, w, d, h) in enumerate(((-56.6, 12.0, 2.8, 5.0, 4.6), (-57.0, 17.0, 2.0, 3.4, 2.4), (-49.0, 20.8, 6.0, 2.4, 3.2),
                                         (-43.0, 21.0, 4.0, 2.0, 5.6), (-37.4, 19.4, 2.8, 4.0, 3.4), (-37.2, 3.0, 2.4, 4.6, 6.0),
                                         (-41.6, 1.2, 4.6, 2.4, 3.0))):
        b.box([x, h / 2.0, z], [w, h, d], [ROCK, ROCK_DARK][k % 2], decal="gol_rock")["dw"] = 1
        b.box([x + 0.2, h + 0.4, z], [w * 0.6, 0.8, d * 0.6], ROCK)
    for k, (x, z, c, s) in enumerate(((-55.6, 7.6, "#48c8ff", 1.3), (-46.2, 18.6, AMETHYST, 1.1), (-38.6, 6.0, "#ff6ad0", 1.0),
                                      (-39.0, 18.2, EMERALD, 1.0), (-47.4, 2.4, "#7a6aff", 1.2), (-56.2, 19.8 - 5.0, "#a8f04a", 0.9))):
        crystals(b, x, z, 0.0, c, s, k)
        flat(b, x, z, 0.0, 9.0 * s, 9.0 * s, "gol_glow_" + ["blue", "violet", "violet", "green", "blue", "green"][k], glow=True)
    for k in range(16):
        x, z = rng.uniform(-57.0, -37.0), rng.uniform(1.0, 21.0)
        h = rng.uniform(1.4, 4.0)
        b.cone([x, VAULT - h / 2.0, z], [1.1, h, 1.1], ROCK, r=[math.pi, 0.0, 0.0], collide=False)
    # its pool, that nobody has found the bottom of
    b.box([-52.6, 0.35, 3.4], [6.4, 0.7, 5.6], ROCK_DARK)
    b.box([-52.6, 0.74, 3.4], [5.6, 0.1, 4.8], "#38d8e8", collide=False, material="neon", decal="gol_deepice")["dw"] = 1
    _dig(b, U_WEST, rock, "gol_rock", "#4a5678", "gol_rock", "#3c4668", "gol_rock", 7.0, sides=("z-", "z+"))
    _dig(b, U_INN, rock, "gol_rock", "#4a5678", "gol_rock", "#3c4668", "gol_rock", 6.0, sides=("x-", "x+"))
    for x in (-34.0, -28.0):
        for z in (8.5, 15.5):
            b.box([x, 5.6, z], [0.9, 11.2, 0.9], TIMBER)
        b.box([x, 11.6, 12.0], [1.0, 1.0, 8.0], TIMBER, collide=False)
    torch(b, "z+", 8.0, -31.0, 6.4)
    torch(b, "z-", 16.0, -31.0, 6.4)
    torch(b, "x-", -52.0, 28.0, 6.4)
    for z in (24.4, 30.6):
        for side, x in (("x+", -58.0), ("x-", -52.0)):
            on(b, side, x, z, 5.6, 0.9, 11.2, 0.16, TIMBER)
        b.box([-55.0, 11.6, z], [5.9, 1.0, 1.0], TIMBER, collide=False)
    # ---- the clay pit: the bank the golem was dug out of, and the shape it left
    clay = "#b87858"
    _dig(b, U_CLAY, clay, "gol_claywall", "#9a6248", "gol_claywall", "#7a4c38", "gol_claywall", 7.0,
         holes={"z+": [(-24.0, -16.0)]})
    hx, hz = -25.0, -25.0
    dark_clay = "#4a2a20"
    for u, y, w, h in ((0.0, 7.2, 5.4, 4.2), (0.0, 10.2, 2.6, 2.4), (-3.5, 6.4, 1.7, 5.6), (3.5, 6.4, 1.7, 5.6), (-1.4, 2.7, 2.1, 5.2),
                       (1.4, 2.7, 2.1, 5.2)):
        on(b, "z+", hz, hx + u, y, w, h, 0.06, dark_clay, proud=0.07, decal="gol_claywall")
    for u, y, w, h, d in ((-5.6, 6.0, 1.9, 12.0, 1.4), (5.6, 6.0, 1.9, 12.0, 1.6), (-3.0, 11.2, 2.8, 1.9, 1.2), (3.0, 11.2, 2.8, 1.9, 1.3),
                          (0.0, 0.25, 9.0, 0.5, 1.0)):
        b.box([hx + u, y, hz + d / 2.0], [w, h, d], clay, decal="gol_claywall")
    on(b, "z+", hz + 1.4, hx - 5.6, 7.4, 1.5, 1.5, 0.05, CLAY_DARK, proud=0.02, decal="gol_glyph")
    for x, z, w, d, h in ((-19.0, -22.4, 4.4, 3.6, 2.2), (-17.4, -17.6, 2.4, 4.6, 3.4), (-33.0, -23.4, 3.0, 2.6, 1.4), (-17.6, -5.0, 2.6, 3.2, 1.8)):
        b.box([x, h / 2.0, z], [w, h, d], clay, decal="gol_claywall")["dw"] = 1
        b.box([x + 0.2, h + 0.3, z - 0.1], [w * 0.6, 0.6, d * 0.6], CLAY)
    # a ladder, buckets, spades, the wheelbarrow, trestles with the first try
    for k in range(9):
        b.box([-30.6, 1.0 + k * 1.2, -24.2 + k * 0.05], [1.8, 0.2, 0.24], OAK_LIGHT, collide=False)
    for s in (-1, 1):
        b.box([-30.6 + s * 0.95, 5.8, -24.1], [0.24, 11.6, 0.3], OAK_LIGHT, collide=False)
    b.box([-30.6, 5.0, -24.3], [2.2, 10.0, 0.6], OAK_LIGHT, alpha=0.0)
    for x, z in ((-21.8, -22.8), (-28.6, -22.6), (-27.4, -23.4)):
        b.cyl([x, 0.7, z], [1.3, 1.4, 1.3], OAK, decal="gol_barrel")["dw"] = 1
    table(b, -29.4, -11.0, 0.0, 6.6, 3.0, OAK_LIGHT)
    b.add("rbox", [-30.8, 3.8, -11.0], [1.6, 1.5, 1.5], CLAY, collide=False)
    b.add("rbox", [-28.6, 3.5, -11.0], [2.8, 0.9, 1.7], CLAY, collide=False)
    torch(b, "x-", -16.0, -12.0, 6.6)
    torch(b, "z+", -25.0, -34.0 + 1.6, 7.0)
    torch(b, "z-", -1.0, -29.0, 6.6)


# ============================================================ round about
def _roofs(b: ArenaArea, x: float, z: float, base: float, top: float, w: float, d: float, axis: str, wall: str, roof: str,
           lit_side: str, seed: int, solid: bool = False) -> None:
    """A house of the town beyond: its body, a snowy roof, its windows lit on
    the side that is seen."""
    b.box([x, (base + top) / 2.0, z], [w, top - base, d], wall, collide=solid)
    rise = (d if axis == "x" else w) * 0.62
    run = (d if axis == "x" else w) / 2.0 + 0.6
    for s, yaw in ((1.0, 0.0), (-1.0, math.pi)):
        if axis == "x":
            b.wedge([x, top + rise / 2.0, z + s * run / 2.0], [w + 0.8, rise, run], roof, r=[0.0, yaw, 0.0], collide=False)
        else:
            b.wedge([x + s * run / 2.0, top + rise / 2.0, z], [d + 0.8, rise, run], roof, r=[0.0, math.pi / 2.0 * s, 0.0], collide=False)
    at = {"z-": z - d / 2.0, "z+": z + d / 2.0, "x-": x - w / 2.0, "x+": x + w / 2.0}[lit_side]
    span = w if lit_side[0] == "z" else d
    h = min(12.0, top - base)
    on(b, lit_side, at, x if lit_side[0] == "z" else z, top - h / 2.0 - 0.4, span * 0.96, h, 0.12, "#ffffff", alpha=-1.0,
       decal="gol_town" if seed % 2 else "gol_town2", material="neon")
    if seed % 3 == 0:
        b.box([x + (w * 0.24 if axis == "x" else 0.0), top + rise * 0.8, z + (0.0 if axis == "x" else d * 0.24)], [1.4, rise * 0.9, 1.4],
              "#6a4a50", collide=solid)


def _church(b: ArenaArea, x: float, z: float, base: float, h: float, w: float, roof: str = "#3a4a72", twin: bool = True) -> None:
    """A church of the lower town: a nave, and one spire or two."""
    wall = "#8a86a4"
    b.box([x, base + h * 0.25, z + w * 1.3], [w * 1.9, h * 0.5, w * 2.6], wall, collide=False)
    for s, yaw in ((1.0, math.pi / 2.0), (-1.0, -math.pi / 2.0)):
        b.wedge([x + s * w * 0.5, base + h * 0.5 + w * 0.6, z + w * 1.3], [w * 2.7, w * 1.2, w], SNOW_BLUE, r=[0.0, yaw, 0.0], collide=False)
    for s in ((-0.62, 0.62) if twin else (0.0,)):
        tx = x + s * w * 1.2
        b.box([tx, base + h * 0.36 - 1.0, z], [w * 0.8, h * 0.72 + 2.0, w * 0.8], wall, collide=False)
        b.cone([tx, base + h * 0.72 + h * 0.2, z], [w * 1.05, h * 0.4, w * 1.05], roof, collide=False)
        b.sphere([tx, base + h * 1.13, z], [w * 0.16, w * 0.16, w * 0.16], GOLD, collide=False, material="metal")
        for sd, at in (("z-", z - w * 0.4), ("z+", z + w * 0.4)):
            on(b, sd, at, tx, base + h * 0.58, w * 0.3, h * 0.12, 0.2, HONEY, material="neon", decal="gol_lancet")


def _beyond(b: ArenaArea) -> None:
    """The town going down to the river in the south, the castle's church
    behind it in the north, roofs on every side, and hills under the snow --
    and round the edge of what can be walked, walls nobody sees."""
    rng = random.Random(1583)
    # ---- the houses that stand right at the edge
    house(b, (-92.0, -80.0, 50.0, 62.0), LOW, 24.0, "x+", CREAM, trim=OAK, rise=7.0, ridge="out", seed=1, door="#7a2a2a", sign="gol_key",
          base=0.0, back_eave=False)
    house(b, (-92.0, -80.0, 34.0, 50.0), 10.0, 31.0, "x+", OCHRE, rise=7.0, ridge="along", dormers=2, seed=6, ground_floor="none",
          base=0.0, cols=3, flush=16.0)
    house(b, (-92.0, -80.0, 19.0, 34.0), SQ, 34.0, "x+", ROSE, rise=7.0, ridge="out", steps=5, seed=3, door="#2a4a6a", sign="gol_lute",
          base=0.0, back_eave=False)
    house(b, (-92.0, -80.0, 6.0, 19.0), SQ, 33.0, "x+", MINT, rise=7.0, ridge="along", dormers=2, seed=4, door="#8a5a2a", sign="gol_ship",
          base=0.0)
    house(b, (-92.0, -80.0, -10.0, 6.0), 20.0, 40.0, "x+", BRICKRED, rise=7.0, ridge="out", seed=2, ground_floor="none", base=0.0,
          back_eave=False, cols=3, flush=27.0)
    house(b, (-92.0, -80.0, -23.0, -10.0), ROW, 43.0, "x+", CREAM, trim=OAK, rise=7.0, ridge="along", dormers=2, seed=8, door="#5a2a5a",
          sign="gol_frog", base=0.0, pattern="gol_timber")
    house(b, (-92.0, -80.0, -36.0, -23.0), ROW, 41.0, "x+", SKYBLUE, rise=7.0, ridge="out", steps=4, seed=5, door="#8a2a2a",
          sign="gol_owl", base=0.0, back_eave=False)
    house(b, (-92.0, -77.0, -50.0, -36.0), 31.0, 46.0, "x+", LEMON, rise=7.0, ridge="along", dormers=2, seed=7, ground_floor="none",
          base=ROW, cols=3, flush=42.0)
    b.box([-65.5, (ROW + 38.4) / 2.0, -43.0], [3.0, 38.4 - ROW, 14.0], STONE)
    snow(b, (-66.9, -64.1, -49.9, -36.1), 38.4, 0.4)
    panels(b, "x-", -67.0, -50.0, -36.0, ROW, 38.2, STONE, "gol_ashlar", 5.0)
    panels(b, "z+", -36.0, -67.0, -64.0, ROW, 38.2, STONE, "gol_ashlar", 4.4)
    house(b, (80.0, 92.0, 14.0, 30.0), SQ, 34.0, "x-", LEMON, rise=8.0, ridge="along", dormers=3, seed=4, door="#5a2a3a", sign="gol_swan",
          base=0.0, ground_floor="shop", goods="gol_candles")
    house(b, (80.0, 92.0, 54.0, 72.0), LOW, 23.0, "x-", TEAL, rise=8.0, ridge="along", dormers=3, seed=1, door="#d8a83a", sign="gol_frog",
          base=0.0)
    b.box([86.0, 10.0, 0.0], [12.0, 20.0, 28.0], ROCK)
    b.box([86.0, 10.0, 42.0], [12.0, 20.0, 24.0], ROCK)
    # ---- the land out there, and the river down in it
    far = -26.0
    b.box([0.0, far - 1.0, 60.0], [1500.0, 2.0, 1500.0], "#8398c4", collide=False)
    for x, z, w, d in ((-260.0, 176.0, 560.0, 54.0), (180.0, 190.0, 380.0, 54.0), (420.0, 230.0, 260.0, 60.0), (42.0, 130.0, 20.0, 90.0)):
        b.box([x, far + 0.05 + (w % 7) * 0.02, z], [w, 0.3, d], "#5f8fc8", collide=False)
    for k in range(26):
        x, z = rng.uniform(-420.0, 360.0), rng.uniform(154.0, 206.0)
        b.box([x, far + 0.15 + k * 0.011, z], [rng.uniform(6.0, 22.0), 0.6, rng.uniform(4.0, 12.0)], "#dce8f8", collide=False)
    # the long bridge over it, far off, its towers lit
    for k in range(9):
        z = 146.0 + k * 9.0
        b.box([-120.0, far + 5.0, z], [8.0, 9.0, 3.4], "#77739a", collide=False)
    b.box([-120.0, far + 10.6, 182.0], [8.0, 2.4, 84.0], "#8a86a4", collide=False)
    for z in (140.0, 224.0):
        b.box([-120.0, far + 16.0, z], [12.0, 32.0, 10.0], "#77739a", collide=False)
        b.cone([-120.0, far + 40.0, z], [14.0, 16.0, 14.0], "#3a4a72", collide=False)
        on(b, "z-", z - 5.0, -120.0, far + 24.0, 3.0, 6.0, 0.2, HONEY, material="neon", decal="gol_lancet")
    walls = ["#c8a878", "#b87a6a", "#8aa8a0", "#d8c8a0", "#9a8ab0", "#b88a5a", "#7a98b8"]
    roofs = [SNOW, SNOW_BLUE, SNOW, "#c8d6ee", SNOW]
    n = 0
    # south: down the slope to the water, and up again past it
    for z, base, y in ((82.0, 0.0, 3.0), (98.0, far, -8.0), (114.0, far, -12.0), (230.0, far, -13.0), (250.0, far, -6.0)):
        x = -210.0 if z < 200.0 else -300.0
        while x < (210.0 if z < 200.0 else 270.0):
            w = rng.uniform(12.0, 18.0) if z < 200.0 else rng.uniform(16.0, 24.0)
            if 30.0 < x + w / 2.0 < 54.0 and z < 200.0 or z < 90.0 and (abs(x) > 104.0 or -36.0 < x + w / 2.0 < 0.0 and z < 90.0):
                x += w + 1.0
                continue
            if z < 90.0:
                _roofs(b, x + w / 2.0, z, 0.0, rng.uniform(1.0, 2.4), w - 0.8, 10.0, "x", rng.choice(walls), rng.choice(roofs), "z-", n, solid=True)
            else:
                _roofs(b, x + w / 2.0, z + rng.uniform(-2.0, 2.0), base, y + rng.uniform(-2.0, 4.0), w, rng.uniform(9.0, 12.0),
                       "x" if rng.random() < 0.7 else "z", rng.choice(walls), rng.choice(roofs), "z-", n)
            n += 1
            x += w + rng.uniform(1.0, 9.0)
    # firs on the bank under the belvedere
    for k in range(9):
        pine(b, -34.0 + k * 4.0, 78.0 + (k * 7 % 5) * 1.8, 0.0, 0.42 + (k % 3) * 0.05)
    for x, z, h, w, twin in ((-60.0, 118.0, 62.0, 11.0, True), (96.0, 116.0, 54.0, 10.0, False), (-190.0, 122.0, 70.0, 12.0, True),
                             (24.0, 262.0, 74.0, 13.0, True), (-230.0, 256.0, 66.0, 12.0, False), (190.0, 258.0, 80.0, 13.0, True),
                             (-150.0, 20.0, 74.0, 11.0, False), (150.0, 76.0, 66.0, 11.0, True), (168.0, -40.0, 84.0, 11.0, False)):
        _church(b, x, z, far if abs(x) < 145.0 or z > 100.0 else -10.0, h, w, ["#3a4a72", VERDI, "#7a3a3a"][int(h) % 3], twin)
    # west and east: roofs climbing with the hill
    for side in (-1.0, 1.0):
        for ring in range(2):
            z = -96.0
            while z < 124.0:
                d = rng.uniform(13.0, 19.0)
                up = max(0.0, min(1.0, (60.0 - z) / 130.0))
                y = 2.0 + up * 30.0 - ring * 5.0 + rng.uniform(-3.0, 4.0)
                x = side * (106.0 + ring * 19.0 + rng.uniform(-3.0, 3.0))
                _roofs(b, x, z + d / 2.0, far, y, rng.uniform(10.0, 14.0), d, "z" if rng.random() < 0.6 else "x", rng.choice(walls),
                       rng.choice(roofs), "x+" if side < 0 else "x-", n)
                n += 1
                z += d + rng.uniform(0.5, 7.0)
    # ---- behind the castle's wall: the great church, towers, the palace roofs
    cx, cz = 10.0, -118.0
    stone = "#8682a6"
    b.box([cx, CAS + 20.0, cz], [74.0, 40.0, 20.0], stone, collide=False)
    for s, yaw in ((1.0, 0.0), (-1.0, math.pi)):
        b.wedge([cx, CAS + 48.0, cz + s * 5.6], [76.0, 16.0, 11.2], "#33426a", r=[0.0, yaw, 0.0], collide=False)
        b.wedge([cx, CAS + 51.4, cz + s * 3.4], [75.0, 11.0, 7.0], SNOW_BLUE, r=[0.0, yaw, 0.0], collide=False)
    for k in range(9):
        x = cx - 32.0 + k * 8.0
        b.box([x - 4.0, CAS + 19.0, cz + 11.6], [1.6, 38.0, 4.0], "#76729a", collide=False)
        b.cone([x - 4.0, CAS + 40.6, cz + 12.0], [2.2, 6.0, 2.2], "#76729a", collide=False)
        on(b, "z+", cz + 10.0, x, CAS + 24.0, 4.6, 20.0, 0.3, HONEY, material="neon", decal="gol_lancet")
    for tx, h in ((cx - 47.0, 58.0), (cx - 33.0, 58.0), (cx + 41.0, 74.0)):
        b.box([tx, CAS + h / 2.0 - 1.0, cz], [12.0, h + 2.0, 13.0], stone, collide=False)
        for y in (CAS + h * 0.55, CAS + h * 0.8):
            on(b, "z+", cz + 6.5, tx, y, 4.0, 10.0, 0.3, HONEY, material="neon", decal="gol_lancet")
        for sx in (-1, 1):
            for sz in (-1, 1):
                b.cone([tx + sx * 5.4, CAS + h + 5.0, cz + sz * 5.8], [3.0, 11.0, 3.0], "#33426a", collide=False)
        b.cone([tx, CAS + h + 17.0, cz], [12.0, 34.0, 12.0], "#33426a" if h < 60.0 else VERDI, collide=False)
        b.sphere([tx, CAS + h + 34.6, cz], [1.6, 1.6, 1.6], GOLD, collide=False, material="metal")
    for k, (x0, x1, h, c, rf) in enumerate(((-150.0, -96.0, 18.0, "#d8c090", VERDI), (-92.0, -52.0, 24.0, "#c8a0a0", "#33426a"),
                                            (66.0, 104.0, 26.0, "#d8c090", "#33426a"), (108.0, 156.0, 20.0, "#a8b0c8", VERDI))):
        z = -100.0 - (k % 2) * 6.0
        b.box([(x0 + x1) / 2.0, CAS + h / 2.0 - 8.0, z], [x1 - x0, h + 16.0, 16.0], c, collide=False)
        for s, yaw in ((1.0, 0.0), (-1.0, math.pi)):
            b.wedge([(x0 + x1) / 2.0, CAS + h + 5.0, z + s * 4.4], [x1 - x0 + 1.0, 10.0, 8.8], rf, r=[0.0, yaw, 0.0], collide=False)
            b.wedge([(x0 + x1) / 2.0, CAS + h + 7.4, z + s * 2.6], [x1 - x0, 6.4, 5.4], SNOW_BLUE, r=[0.0, yaw, 0.0], collide=False)
        m = int((x1 - x0) / 9.0)
        for i in range(m):
            on(b, "z+", z + 8.0, x0 + (x1 - x0) * (i + 0.5) / m, CAS + h - 5.0, 3.0, 5.0, 0.2, HONEY, material="neon", decal="gol_pane")
    b.box([0.0, 4.0, -94.0], [330.0, 62.0, 12.0], ROCK_DARK, collide=False)
    # ---- the hills, blue with snow
    for k in range(16):
        a = k * math.tau / 16.0 + 0.2
        r = 560.0 + (k * 37 % 5) * 30.0
        w = 210.0 + (k * 53 % 7) * 22.0
        b.add("hemi", [math.sin(a) * r, far + 14.0 + (k % 4) * 5.0, math.cos(a) * r], [w * 1.5, 60.0 + (k % 3) * 26.0, w],
              ["#93a4cc", "#8194c2", "#a4b2d6"][k % 3], collide=False)
    # ---- what nobody walks through
    hx, hz = HALF
    for p, s in (([hx + 1.3, 113.0, 0.0], [2.0, 240.0, 2 * hz + 6.0]), ([-hx - 1.3, 113.0, 0.0], [2.0, 240.0, 2 * hz + 6.0]),
                 ([0.0, 113.0, hz + 1.5], [2 * hx + 0.4, 240.0, 2.0]), ([0.0, 113.0, -hz - 2.9], [2 * hx + 0.4, 240.0, 2.0])):
        b.box(p, s, "#8090b0", alpha=0.0)


# ===================================================================== rigs
def _rigs(b: ArenaArea) -> None:
    dx, dy, dr = DIAL
    rig(b, "wd_weather", 0.0, 30.0, 0.0, weather="snow", density=1.0, wind=[0.5, 0.25],
        inside=[[-26.0, 6.0, 0.0, 26.0, -1.0, 12.4], [-58.0, -36.0, 0.0, 33.0, -1.0, 12.4], [-41.0, -16.0, -25.0, 0.0, -1.0, 12.4],
                [6.0, 34.0, 0.0, 33.0, -1.0, 12.4]])
    # ---- the clock, its works, its bell
    rig(b, "gol_clock", dx, dy, -2.0, 0.0, r=dr, cal=[0.0, CAL[1] - dy, CAL[2]], doors=[54.0 - dy, 2.8], cock=59.4 - dy, ledge=-8.3)
    rig(b, "gol_works", 11.7, HIGH, -7.4, 0.0, h=12.4)
    rig(b, "gol_pendulum", 7.4, ROW - 0.8, -10.0, 0.0, l=8.0)
    rig(b, "gol_bell", 7.0, 59.6, -9.6, 0.0)
    rig(b, "gol_carousel", 7.0, BELL, -5.2, 0.0, r=2.4)
    # ---- the golem asleep, and what is left of it when it is out
    rig(b, "gol_rest", GOLEM_SEAT[0], HIGH, GOLEM_SEAT[1], math.pi / 2.0)
    # ---- light: lanterns that swing, the lamplighter's round, candles, fires
    rig(b, "gol_lanterns", 0.0, 15.0, 0.0, 0.0, pts=list(LAMPS))
    rig(b, "gol_lanterns", 0.0, 24.0, 23.0, 0.0, pts=TREE, seed=3, small=1)
    rig(b, "gol_lanterns", -6.0, HIGH, -6.0, 0.0, pts=[(-6.0, HIGH + 3.0, -9.0)], seed=9)
    rig(b, "wd_candles", 0.0, 0.0, 0.0, pts=[w for w in WICKS], s=0.9)
    rig(b, "gol_fires", 0.0, 0.0, 0.0, 0.0, pts=[f for f in FIRES], s=1.6)
    rig(b, "gol_fires", 0.0, 0.0, 0.0, 0.0, pts=[(-17.0, SQ + 2.7, 15.0)], s=2.4, seed=5, sparks=1)
    rig(b, "gol_fires", 0.0, 0.0, 0.0, 0.0, pts=[(44.0, 1.1, 29.2)], s=1.2, seed=7)
    for x, y, z, yaw, k in FURNACES:
        rig(b, "gol_furnace", x, y, z, yaw, hue=k)
    rig(b, "gol_crystals", -46.0, 4.0, 11.0, 0.0, pts=[c[:3] for c in CRYSTALS], cols=[c[3] for c in CRYSTALS])
    # ---- the laboratories: the still's bubbling pipes, somebody in a jar, the crocodile
    rig(b, "gol_still", -10.0, 0.0, 12.4, 0.0)
    rig(b, "gol_homunculus", -32.0, ROW + 3.36, -39.6, -math.pi / 2.0)
    rig(b, "gol_croc", -35.6, RCEIL - 2.2, -40.6, 0.5)
    rig(b, "gol_cauldron", -38.4, ROW + 2.0, -45.0, 0.0)
    rig(b, "gol_brew", -16.9, ROW + 3.2, -47.6, 0.0)
    rig(b, "gol_dishes", 0.0, ROW, -42.6, math.pi / 2.0)
    rig(b, "gol_bookcase", -35.0, SQ, -21.9, 0.0, w=5.4, h=8.0)
    # ---- the theatre, the glassblower, the mill
    rig(b, "gol_puppets", 7.4, LOW + 1.6, 41.0, -math.pi / 2.0)
    rig(b, "gol_hung", 0.6, SQ + 8.0, 41.0, 0.0, n=5, l=8.4)
    rig(b, "gol_hung", 4.2, SQ + 8.0, 41.0, 0.0, n=5, l=8.4, seed=4)
    rig(b, "gol_blower", 69.4, SQ, 0.2, 0.7)
    rig(b, "gol_baubles", 66.0, 27.0, 6.0, 0.0)
    rig(b, "gol_wheel", WHEEL[0], WHEEL[1], WHEEL[2], 0.0, r=WHEEL[3])
    rig(b, "gol_gears", 57.0, LOW, 44.4, 0.0, stone=[61.4 - 57.0, SQ + 2.3 - LOW, 42.0 - 44.4])
    # ---- the castle
    rig(b, "gol_armillary", -22.0, STAR + 13.4, -61.0, 0.0, r=8.0)
    rig(b, "gol_galleon", 27.0, CAS + 3.2, -67.6, 0.0, l=8.4)
    rig(b, "gol_knight", -6.0, CAS + 0.6, -43.7, math.pi)
    rig(b, "gol_mouse", -2.4, CAS + 4.0, -67.0, 0.0)
    for x, z, y in ((40.9, -65.8, 51.0), (40.9, -56.2, 51.0)):
        rig(b, "gol_banner", x, y, z, math.pi / 2.0, w=3.0, l=9.0, seed=int(-z))
    for x, z in ((23.0 - 0.5, 7.6), (23.0 - 0.5, 22.4)):
        rig(b, "gol_banner", x, SQ + 21.0, z, -math.pi / 2.0, w=2.6, l=8.0, seed=int(z))
    # ---- the ice, and who is on it (and under it)
    rig(b, "gol_underice", 42.0, 0.09, 16.0, 0.0, hx=7.0, hz=52.0)
    rig(b, "gol_skaters", 42.0, 0.0, 47.0, 0.0, n=4, rx=5.0, rz=14.0)
    rig(b, "gol_fisher", 46.8, 0.0, 28.4, -2.5, hole=[45.4 - 46.8, 0.0, 26.0 - 28.4])
    rig(b, "gol_fall", 42.0, 0.0, -39.6, 0.0)
    # ---- the bridge's old stone people: one of them turns its head
    rig(b, "gol_statue", 36.6, 17.0 + 3.42 + 1.7 + 6.0, 21.1, math.pi, who=0)
    # ---- animals
    rig(b, "gol_crows", 6.0, 63.0, -11.0, 0.0, seed=1,
        pts=[(-30.0, 58.0, -2.6), (-36.0, 47.2, 11.0), (2.0, 47.0, 31.0), (28.0, 66.6, 15.0), (7.0, 58.9, -1.2)])
    for k, path in enumerate((
            [(-62.0, HIGH, -15.0), (-52.0, HIGH, -17.0), (-44.0, HIGH, -14.6)],
            [(-40.0, SQ + 0.0, 9.0), (-30.0, SQ, 8.4), (-22.0, SQ, 10.4), (-28.0, SQ, 17.6)],
            [(-60.0, ROW, -34.6), (-40.0, ROW, -34.2), (-20.0, ROW, -34.8), (2.0, ROW, -34.2)],
            [(20.0, HIGH, -4.0), (24.0, HIGH, -6.0), (20.0, HIGH, -9.6)])):
        rig(b, "gol_cat", 0.0, 0.0, 0.0, 0.0, path=path, seed=k)
    rig(b, "gol_catnap", -39.4, SQ + 2.0, -6.6, 1.2)
    rig(b, "gol_hens", 73.0, LOW, 68.4, 0.0, n=4)
    rig(b, "gol_dog", -14.4, SQ, 20.0, 2.6)
    rig(b, "gol_carp", -31.0, SQ + 2.0, 12.6, 0.0)
    rig(b, "gol_doves", 25.4, HIGH + 6.6, -9.6, 0.0)
    rig(b, "wd_birds", 0.0, 78.0, -10.0, n=9, r=46.0, colour="#1c2030", speed=0.3)
    # ---- vanes, smoke, paper, washing
    for x, y, z in ((7.0, 62.8 + 27.0, -11.0), (28.5, 72.6, 11.0), (4.0, 85.4, -61.0)):
        rig(b, "gol_vane", x, y, z, 0.0, seed=int(x))
    for k, (x, y, z) in enumerate(SMOKES[::2]):
        rig(b, "wd_smoke", x, y, z, n=5, rise=11.0, spread=1.5, size=1.7, colour="#c8cbe0", a=0.32, seed=k, wind=[0.7, 0.3])
    rig(b, "gol_papers", -28.0, ROW + 5.0, -13.0, 0.0, n=9, r=5.0)
    rig(b, "gol_washing", -60.6, HIGH + 7.4, -16.0, 0.0)
    rig(b, "gol_stars", -22.0, STAR + 13.4, -61.0, 0.0)
    # ---- who lives here
    rig(b, "gol_lamplighter", 0.0, 0.0, 0.0, 0.0,
        path=[(-40.6, SQ, 14.0), (-26.0, SQ, 7.2), (-10.0, SQ, 9.0), (12.0, SQ, 12.6), (12.0, SQ, 24.0), (-8.6, SQ, 26.6), (-24.4, SQ, 26.0)],
        lamps_path=[list(p) for p in POSTS if abs(p[1] - (SQ + 9.35)) < 0.5])
    folk = (
        ("wd_npc", -36.5 - 0.9, SQ, 4.0, math.pi / 2.0, dict(act="wave", look="gol_baker", seed=1)),
        ("wd_npc", -36.5 - 0.9, SQ, 23.0, math.pi / 2.0, dict(act="stand", look="gol_chandler", hold="gol_candle", seed=2)),
        ("wd_npc", -28.5, SQ, 28.4 + 0.9, math.pi, dict(act="stand", look="gol_lady", seed=3)),
        ("wd_npc", 13.0, SQ, 28.4 + 0.9, math.pi, dict(act="wave", look="gol_puppeteer", hold="gol_marionette", seed=4)),
        ("wd_npc", -17.0, SQ, 20.4, math.pi, dict(act="sit", look="gol_watchman", seat=1.67, seed=5)),
        ("wd_npc", -19.4, SQ, 20.4, math.pi, dict(act="sit", look="gol_scholar", seat=1.67, hold="mug", seed=6)),
        ("wd_npc", -42.4, LOW, 45.6, 0.0 + math.pi, dict(act="shake", look="gol_innkeeper", top=3.6, seed=7)),
        ("wd_npc", -38.4, LOW, 38.9, math.pi, dict(act="sit", look="gol_scholar", seat=1.67, hold="mug", seed=8)),
        ("wd_npc", -34.6, LOW, 45.1, math.pi, dict(act="sit", look="gol_watchman", seat=1.67, hold="mug", seed=9)),
        ("wd_npc", -55.4, LOW, 45.4, 0.0, dict(act="stir", look="cook", top=2.6, pot=1, seed=10)),
        ("wd_npc", 5.6, SQ, 44.4, 0.0, dict(act="work", style="sew", look="gol_puppeteer", top=3.0, seed=11)),
        ("wd_npc", 16.6, SQ, 42.6, math.pi / 2.0, dict(act="work", look="gol_apothecary", top=3.5, seed=12)),
        ("wd_npc", 22.6, LOW, 43.6, 0.0, dict(act="stoke", look="gol_apprentice", seed=13)),
        ("wd_npc", 16.9, SQ, -7.2, math.pi / 2.0, dict(act="work", style="sew", look="gol_clockmaker", top=3.5, seed=14)),
        ("wd_npc", 10.4, ROW, -9.9, 0.0, dict(act="work", style="sew", look="gol_clockmaker", top=3.0, seed=15)),
        ("wd_npc", -22.8, SQ, -13.2 - 0.9, math.pi, dict(act="work", look="gol_scholar", top=3.0, seat=1.67, seed=16)),
        ("wd_npc", -50.0 + 2.2, ROW, -40.6, -math.pi / 2.0, dict(act="work", look="gol_alchemist", top=3.1, seed=17)),
        ("wd_npc", -34.4, ROW, -43.6, math.pi / 2.0, dict(act="stir", look="gol_alchemist", top=3.1, seed=18)),
        ("wd_npc", -14.4, ROW, -46.4, -math.pi / 2.0, dict(act="stand", look="gol_coffee", hold="mug", seed=19)),
        ("wd_npc", -13.4, 0.0, 17.0, 2.6, dict(act="stoke", look="gol_alchemist", seed=20)),
        ("wd_npc", -21.0, 0.0, 6.2, math.pi, dict(act="work", look="gol_alchemist", top=3.0, seed=21)),
        ("wd_npc", -20.6, STAR, -57.0, 0.6, dict(act="watch", look="gol_stargazer", seed=22)),
        ("wd_npc", -24.6, CAS, -55.6, math.pi, dict(act="work", look="gol_stargazer", top=3.1, seed=23)),
        ("wd_npc", 76.0, CAS, -53.4, -math.pi / 2.0, dict(act="stand", look="gol_guard", hold="gol_halberd", seed=24)),
        ("wd_npc", 76.0, CAS, -60.6, -math.pi / 2.0, dict(act="stand", look="gol_guard", hold="gol_halberd", seed=25)),
        ("wd_npc", 38.0, CAS, -56.4, -math.pi / 2.0, dict(act="read", look="gol_keeper", seed=26)),
        ("wd_npc", 66.4, LOW, 60.0, 0.4, dict(act="sweep", look="gol_miller", seed=27)),
        ("wd_npc", 66.6, SQ, 41.0, math.pi / 2.0, dict(act="stand", look="gol_miller", seed=28)),
        ("wd_npc", -47.8, LOW, 54.0, math.pi, dict(act="chop", look="gol_apprentice", top=2.8, hold="cleaver", seed=29)),
    )
    for kind, x, y, z, yaw, kw in folk:
        rig(b, kind, x, y, z, yaw, **kw)
    rig(b, "wd_walker", 0.0, LOW, 56.0, look="gol_watchman", carry="lamp", speed=3.4, pause=4.0, seed=1,
        path=[(-62.0, LOW, 57.0), (-30.0, LOW, 56.0), (4.0, LOW, 57.0), (22.0, LOW, 56.0)])
    rig(b, "wd_walker", 0.0, ROW, -30.0, look="gol_alchemist", carry="tray", speed=3.0, pause=3.0, seed=2,
        path=[(-58.0, ROW, -31.0), (-20.0, ROW, -30.2), (24.0, ROW, -31.0)])
    rig(b, "wd_walker", 50.0, CAS, -46.0, look="gol_guard", carry="lamp", speed=2.8, pause=5.0, seed=3,
        path=[(52.0, CAS, -46.0), (62.0, CAS, -46.4), (74.0, CAS, -50.4)])



# ===================================================================== marks
def _marks(b: ArenaArea) -> None:
    snap = dict(snap=True)
    # the guests come in together, on the square, looking up at the clock
    for i in range(16):
        x, z = (-27.0 + i * 4.0, 9.6) if i < 10 else (-12.0 + (i - 10) * 4.0, 13.2)
        b.team_spawn("start", x, SQ, z, yaw=math.pi)
    # ---- the square and round it
    room(b, "Clock Square", -8.0, SQ, 12.0, [(-31.0, 18.6), (22.0, 8.0), (8.6, 24.6)], **snap)
    room(b, "the well", 3.0, SQ, 14.4, [], **snap)
    room(b, "the market", -33.0, SQ, 17.0, [(-24.6, 27.0), (14.0, 24.6)], **snap)
    room(b, "the arcade", -48.0, SQ + 0.8, 14.0, [(-48.0, 4.0), (-48.0, 25.0)], **snap)
    room(b, "the clock's steps", 7.0, SQ + 1.2, 2.0, [], **snap)
    room(b, "the Stone Bridge", 42.0, 17.0, 15.0, [(47.0, 13.0)], **snap)
    room(b, "the cliff steps", 31.0, SQ, 0.0, [], **snap)
    # ---- the houses on the square
    room(b, "the inn's long room", -38.0, SQ, 38.6, [(-30.6, 36.0)], **snap)
    room(b, "the best bedroom", -51.6, SQ, 43.6, [(-57.0, 43.4)], **snap)
    room(b, "the taproom", -33.0, LOW, 46.8, [(-30.6, 40.0)], **snap)
    room(b, "the inn's kitchen", -50.0, LOW, 42.6, [(-48.8, 45.0)], **snap)
    room(b, "the puppet theatre", 0.2, LOW, 35.4, [(3.2, 47.4)], **snap)
    room(b, "the puppet carver's", 1.0, SQ, 39.6, [(8.0, 39.6)], **snap)
    room(b, "the apothecary", 21.4, SQ, 38.0, [(15.8, 47.0), (22.4, 46.6)], **snap)
    room(b, "the still room", 18.6, LOW, 45.4, [(28.6, 47.4)], **snap)
    room(b, "the Old Library", -24.0, SQ, -11.0, [(-14.4, -21.6), (-29.6, -21.6)], **snap)
    b.landmarks.append({"p": b.at(-38.0, SQ, -17.0), "name": "the stair behind the books"})
    room(b, "the map gallery", -27.0, ROW, -17.0, [(-22.0, -5.4), (-38.4, -6.0)], **snap)
    room(b, "the Golem's Attic", -24.0, HIGH, -14.0, [(-37.6, -12.0), (-26.0, -5.0)], **snap)
    room(b, "the clockmaker's shop", 20.6, SQ, -10.0, [(24.6, -5.6)], **snap)
    room(b, "the pendulum room", 7.0, SQ, -20.0, [(0.8, -6.0)], **snap)
    room(b, "the clockmaker's workshop", 12.0, ROW, -14.0, [(18.4, -21.6), (18.6, -5.0)], **snap)
    room(b, "the works of the clock", 7.2, HIGH, -8.0, [(12.6, -15.8 + 3.4)], **snap)
    room(b, "the bell loft", 11.6, BELL, -9.0, [(3.0, -9.8)], **snap)
    # ---- over the roofs
    room(b, "the roof walk", -52.0, HIGH, -16.0, [(-60.0, -15.0)], **snap)
    room(b, "the dove terrace", 20.4, HIGH, -7.4, [(18.4, -10.4)], **snap)
    room(b, "the golem's landing", -14.0, HIGH, -6.4, [], **snap)
    # ---- the Row, the gallery, the castle
    room(b, "Alchemists' Row", -10.0, ROW, -31.0, [(-58.0, -29.0), (24.6, -29.0)], **snap)
    room(b, "the Gold Maker's", -46.4, ROW, -42.6, [(-44.0, -47.4)], **snap)
    room(b, "the Potion Brewer's", -36.4, ROW, -41.0, [], **snap)
    room(b, "the Coffee Alchemist's", -13.4, ROW, -42.0, [(-10.6, -44.6)], **snap)
    room(b, "the Maker's house", -3.4, ROW, -42.6, [(-6.0, -44.4)], **snap)
    room(b, "the stair house", 21.6, ROW, -40.4, [], **snap)
    room(b, "the Long Gallery", -34.0, CAS, -46.4, [(-56.6, -46.6), (-11.4, -46.6), (9.6, -46.8)], **snap)
    room(b, "the Cabinet of Curiosities", 15.0, CAS, -61.0, [(3.4, -68.4), (20.0, -65.4), (36.4, -61.0)], **snap)
    room(b, "the Observatory", -24.0, CAS, -63.0, [(-30.0, -52.6 - 1.6)], **snap)
    room(b, "the Observatory's deck", -26.0, STAR, -58.0, [(-14.4, -66.8)], **snap)
    room(b, "the castle garden", -45.0, CAS, -61.0, [(-73.4, -65.0), (-56.0, -69.4 + 0.6)], **snap)
    room(b, "the castle forecourt", 56.0, CAS, -62.0, [(46.0, -60.4), (72.0, -56.6), (62.0, -46.4)], **snap)
    room(b, "the frozen fall", 31.0, ROW, -44.0, [], **snap)
    room(b, "the castle steps", 56.0, 22.0, -18.6, [], **snap)
    # ---- the far bank, the mill
    room(b, "the far bank", 55.4, SQ, 25.0, [(54.0, -3.6)], **snap)
    room(b, "the linden yard", 64.0, SQ, 20.6, [(76.8, 26.4)], **snap)
    room(b, "the Glassblower's", 67.0, SQ, 7.4, [(63.4, -3.0)], **snap)
    room(b, "the mill", 66.0, LOW, 42.0, [(64.0, 50.8), (70.0, 38.4)], **snap)
    room(b, "the millstones", 68.0, SQ, 41.0, [(57.4, 40.0)], **snap)
    room(b, "the mill yard", 62.0, LOW, 62.0, [(76.0, 61.0)], **snap)
    # ---- the Lower Lane, the Crooked Lane
    room(b, "the Lower Lane", -40.0, LOW, 56.0, [(-70.0, 56.0), (6.0, 56.0)], **snap)
    room(b, "the belvedere", -19.0, LOW, 65.4, [(-29.6, 67.0)], **snap)
    room(b, "the quay", 25.6, LOW, 65.4, [], **snap)
    room(b, "the Crooked Lane", -72.0, SQ, 14.0, [(-71.0, 38.0), (-75.4, -6.0)], **snap)
    room(b, "the top of the Crooked Lane", -74.0, ROW, -28.0, [], **snap)
    # ---- the ice and under the hill
    room(b, "the frozen race", 42.0, 0.0, 6.0, [(40.0, -30.0), (38.0, 40.0), (44.0, 60.0)], **snap)
    room(b, "the Great Laboratory", -10.0, 0.0, 4.4, [(-22.4, 11.0), (2.0, 20.0 - 0.6), (-13.0, 20.2)], **snap)
    room(b, "the crystal grotto", -46.0, 0.0, 11.0, [(-53.6, 13.0), (-41.0, 16.4)], **snap)
    room(b, "the clay pit", -26.0, 0.0, -17.0, [(-31.8, -7.0), (-19.6, -13.0)], **snap)
    room(b, "the culvert", 24.0, 0.0, 4.6, [], **snap)
    # ---- the golem's way
    way = {
        "bed": (-24.4, HIGH, -10.0), "door": (-14.0, HIGH, -6.4), "foot": (-14.0, ROW, -25.2), "row0": (-14.0, ROW, -31.0),
        "row1": (-30.0, ROW, -31.0), "row2": (-46.0, ROW, -31.0), "row3": (-62.0, ROW, -31.0), "top": (-74.0, ROW, -29.0),
        "row4": (2.0, ROW, -31.0), "row5": (17.0, ROW, -31.0), "row6": (30.6, ROW, -31.0), "fall0": (31.0, ROW, -46.0),
        "fall1": (50.6, CAS, -46.0), "court0": (56.0, CAS, -47.0), "court1": (52.0, CAS, -60.0), "court2": (71.6, CAS, -58.0),
        "court3": (62.0, CAS, -48.6),
        "cs0": (56.0, CAS, -43.0), "cs1": (56.0, 29.0, -30.7), "cs2": (56.0, 22.0, -18.6), "cs3": (55.6, SQ, -6.4),
        "bank0": (55.4, SQ, 2.0), "bank1": (57.6, SQ, 15.0), "bank2": (57.0, SQ, 25.0), "linden": (64.4, SQ, 20.0),
        "br0": (51.0, 16.5, 15.0), "br1": (42.0, 17.0, 15.0), "br2": (33.0, 16.5, 15.0), "br3": (21.6, SQ, 15.0),
        "s0": (12.0, SQ, 14.6), "s1": (-4.0, SQ, 11.0), "s2": (-6.0, SQ, 1.0), "s3": (-20.0, SQ, 6.0), "s4": (-32.0, SQ, 8.0),
        "s5": (-40.0, SQ, 17.0), "s6": (-27.0, SQ, 19.4), "s7": (-14.0, SQ, 26.0), "s8": (4.0, SQ, 28.0), "s9": (22.0, SQ, 27.0),
        "gs1": (-6.0, ROW, -26.4), "bs0": (-16.0, SQ, 32.0), "bs1": (-16.0, LOW, 49.4), "l0": (-16.0, LOW, 55.6),
        "l1": (-34.0, LOW, 56.6), "l2": (-52.0, LOW, 56.0), "l3": (-71.0, LOW, 56.0), "l4": (4.0, LOW, 56.6), "l5": (20.0, LOW, 56.6),
        "bel": (-19.0, LOW, 65.0), "c0": (-70.0, LOW, 51.0), "c1": (-70.0, 10.0, 41.0), "c2": (-74.0, 10.0, 35.4), "c3": (-74.0, SQ, 24.6),
        "c4": (-71.0, SQ, 14.0), "c5": (-70.0, SQ, 7.0), "c6": (-70.0, 20.0, -3.2), "c7": (-74.0, 20.0, -9.0), "c8": (-74.0, ROW, -19.6),
        "g0": (-72.0, ROW, -35.0), "g1": (-72.0, CAS, -51.6), "g2": (-70.0, CAS, -61.0), "g3": (-46.0, CAS, -60.0),
    }
    joins = ("bed door foot row0 row1 row2 row3 top g0 g1 g2 g3|row0 gs1 s2 s1 s0 br3 br2 br1 br0 bank1 bank0 cs3 cs2 cs1 cs0 court0 fall1 "
             "fall0 row6 row5 row4 row0|court0 court1 court2 court3 court0|bank1 bank2 linden bank1|"
             "s1 s3 s4 s5 s6 s7 s8 s9 br3|s2 s3|s0 s8|s3 s6|s1 s7|s7 bs0 bs1 l0 l1 l2 l3 c0 c1 c2 c3 c4 c5 c6 c7 c8 top|l0 l4 l5|l0 bel")
    names = list(way)
    links: Dict[str, List[int]] = {k: [] for k in names}
    for run in joins.split("|"):
        steps = run.split()
        for p, q in zip(steps, steps[1:]):
            links[p].append(names.index(q))
    for i, name in enumerate(names):
        b.mark("walk", *way[name], i=i, to=links[name], n=name)
    # where it sets people down: round the well
    for k in range(6):
        a = k * math.tau / 6.0 + 0.4
        b.mark("putdown", WELL[0] + math.sin(a) * 7.2, SQ, WELL[1] + math.cos(a) * 6.4, yaw=round(a + math.pi, 3))
    b.mark("bed", GOLEM_SEAT[0] + 7.0, HIGH, GOLEM_SEAT[1])
    # ---- the spectators' shots
    b.camera(-24.0, 34.0, 62.0, 2.0, 27.0, -20.0)
    b.camera(60.0, 40.0, 44.0, 10.0, 20.0, 0.0)
    b.camera(-19.0, SQ + 6.0, 29.0, 6.0, SQ + 16.0, -4.0)
    b.camera(42.0, 6.0, 56.0, 41.0, 13.0, 4.0)
    b.camera(-4.0, 9.0, 3.0, -14.0, 3.0, 22.0)
    b.camera(26.0, ROW + 7.0, -28.0, -40.0, ROW + 5.0, -36.0)
    b.camera(60.0, CAS + 9.0, -44.5, 8.0, CAS + 10.0, -64.0)
    b.extra.update({"accent": "#ffb648", "twist": "golem", "twist_every": [30.0, 44.0], "twist_for": 28.0, "twist_warn": 5.0,
                    "round_seconds": 188.0})



def build(b: ArenaArea) -> None:
    for kept in (SMOKES, LAMPS, POSTS, WICKS, FIRES, FURNACES, TREE, CRYSTALS):
        del kept[:]
    ground(b, GROUND, soil=ROCK_DARK, material="", studs=False, holes=[RACE, PIT])
    _hill(b)
    _stairs(b)
    _paving(b)
    _houses(b)
    _arcade(b)
    _edges(b)
    _bridge(b)
    _gate(b)
    _square(b)
    _inn(b)
    _theatre(b)
    _apothecary(b)
    _library(b)
    _attic(b)
    _clockmaker(b)
    _roofwalk(b)
    _row(b)
    _gallery(b)
    _cabinet(b)
    _observatory(b)
    _castle(b)
    _glassblower(b)
    _linden(b)
    _mill(b)
    _lowerlane(b)
    _ice(b)
    _under(b)
    _beyond(b)
    _rigs(b)
    _marks(b)
