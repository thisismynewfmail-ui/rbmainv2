"""Hulltown: a pirate city built entirely out of wrecked ships.  A century of
storms threw them onto one rock, wreck on wreck, and people moved into
every one: hulls on their keels are houses, their decks the streets on top
of them; hulls on their heads are roofs; sterns with their windows lit are
town halls and taverns; hulls stood on end are towers; bows jut out over
the alleys, masts are bridges.  It is the blue hour, the rain has just
gone, every plank is wet and a thousand lanterns are swaying.

Layout (north is -z; the Scarlet Corsairs' ship off the west quay, the
Azure Buccaneers' off the east).  The city is a wedding cake of five decks::

    y  42  the COURT OF PIRATES: the stern half of the greatest ship ever
           wrecked, sawn across like a doll's house, open to the south; the
           idol on the judge's bench under the stained glass; the galleries,
           and out of them the MAST FOREST's yards.  The Plank.
    y  32  the poop: masts, the robing room under the court; the decks of the
           TWO SISTERS, wrecks jammed in the flanks, their bows out over the
           quays towards each crew's ship
    y  22  the sail loft round the Drop; the Sisters' holds; Net Street
    y  12  KEEL ALLEY west and east; FIGUREHEAD SQUARE south; the ROPE MARKET
           inside; the ropewalk north; the towers at the corners
    y   2  the quays: the UPSIDE-DOWN TAVERN (west) and the CANNON FOUNDRY
           (east) under two capsized galleons, the dry docks, the Strand, the
           harbour moles
    y  -1  the BILGES under it all: the Great Bilge and its Moon Pool, two
           holds east and two west, Ballast Row and its cells, the water gate
           south, the keelson walk north

    z -118        the careening beach: THE RIBS
    z  -74   dry dock  |  towers, Net Street   |   dry dock
   SCARLET   ------ +  Keel Alley [ T3 [ T4 COURT ] ] Keel Alley + ------  BLUE
    QUEEN    great stair >>  MERRY WIDOW [plank] SORRY BRIDE  << great stair MARLIN
    z  +58   tavern    |  FIGUREHEAD SQUARE    |   foundry
    z  +72   mole      |  the Strand, the water gate  |   mole
    z +100   shot tower~~~  THE PRISON HULK  ~~~ harbour light

The halves are mirror images in everything solid; what the shops sell is not.

The twist is the Black Spot (``extra["twist"] = "blackspot"``,
app/game/worlds/area_rules/plunder_bay/hulltown.py).  The Drop -- an open
shaft under the Court's plank, down through every deck into the Moon Pool --
is the quick way home for whoever dares it.

The light is baked: every lantern hung here also warms the colour of the
planks and hulls round it as the map is built (``_lamplight``), so the
streets have pools of amber between teal shadows without a single light in
the renderer.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, carve, sign_decal
from .common import IRON, SEA_TOP, SEABED, SHIP_X, Isle, galleon

Rect = Tuple[float, float, float, float]

HALF = (170.0, 120.0)
SKY = {"top": "#0e2348", "horizon": "#2f7484", "sun": [0.24, 0.36, 0.9], "clouds": 0.32, "tint": "#a9c4d8"}
AMBIENT = "#7c98b4"
GROUND = "#1d4654"
FOG = 520.0

# ----------------------------------------------------------------- colours
OAK = ("#b98a5c", "#a97b4e", "#c4966a", "#9d7046")            # deck planks
WET = ("#8f7f72", "#837366", "#9a8a7c", "#776a5f")            # weathered ones, out in the rain
QUAYWOOD = ("#a08468", "#93775c", "#ab9074", "#866c54")
SETTS = ("#7e8892", "#727c86", "#8a949c", "#69737e")          # the quays' stones
SAND = ("#a8987c", "#9c8c70", "#b3a388")
SEAM = "#2c211b"                                              # what shows between two planks
TAR = "#372b26"
TIMBER = "#6d4e36"
BEAM = "#543a29"
RIB = "#7a583c"
GOLD = "#e8b23e"
BRASS = "#c8923a"
ROCK = ("#4e5662", "#454d59", "#59616d")
ROPE = "#c8ab7a"
CANVAS = ("#e8d9b4", "#dccba2", "#f0e4c4")
GLOW = "#ffc56a"
GLOWS = ("#ffc56a", "#ffb04a", "#ffd78a", "#ff9c3e")
BILGE_GREEN = "#2fe59a"
VERDIGRIS = "#4f8f80"

# a wreck's paint: her bottom, her topsides, the wale along her side, the
# stripe over it, her trim
PAINT: Dict[str, Tuple[str, str, str, str, str]] = {
    "oxblood": ("#7c2a26", "#b23a30", "#2e2220", "#e6bd58", "#e8d9b4"),
    "cream": ("#cbb98e", "#ecdfbc", "#39404e", "#2f7d92", "#8e2f28"),
    "navy": ("#223c66", "#2f5488", "#e4d6b0", "#dc9a30", "#e8d9b4"),
    "bottle": ("#23573f", "#2f7453", "#241f1c", "#e2d29a", "#c8923a"),
    "ochre": ("#b9782a", "#dc9c38", "#2c2420", "#8e2f28", "#f0e4c4"),
    "tar": ("#2b2628", "#3a3436", "#e4d6b0", "#b23a30", "#c8923a"),
    "teal": ("#1f6e74", "#2f949a", "#24282c", "#f0c85a", "#f0e4c4"),
    "rose": ("#a24e60", "#cc7282", "#352a30", "#f0e4c4", "#2f7d92"),
    "violet": ("#4c3a72", "#6b5398", "#e4d6b0", "#e6bd58", "#2e2220"),
    "copper": ("#3f7a6c", "#57a08e", "#33281f", "#e6bd58", "#e8d9b4"),
    "grey": ("#5a646e", "#76828c", "#2a2e34", "#c86a3a", "#e8d9b4"),
}

# ------------------------------------------------------------------ layout
QUAY = 2.0                                       # the quays
BILGE = -0.6                                     # the bilges' walks (a hair above the sea)
BED = -2.6                                       # their channels' beds (a step down from the walks)
L2, L3, L4, L5 = 12.0, 22.0, 32.0, 42.0          # the decks
T1: Rect = (-78.0, 78.0, -74.0, 58.0)            # each tier's footprint
T2: Rect = (-58.0, 58.0, -56.0, 36.0)
T3: Rect = (-38.0, 38.0, -40.0, 20.0)
T4: Rect = (-20.0, 20.0, -44.0, 2.0)
DROP: Rect = (-5.0, 5.0, 6.0, 16.0)              # the shaft down through every deck
POOL: Rect = (-13.0, 13.0, 0.0, 22.0)            # the Moon Pool under it
GREAT: Rect = (-27.0, 27.0, -24.0, 30.0)         # the Great Bilge
GATE: Rect = (-11.0, 11.0, 30.0, 58.0)           # the water gate, out to the Strand
KEELSON: Rect = (-9.0, 9.0, -74.0, -24.0)        # the keelson walk, out to the beach
HOLD_N: Rect = (27.0, 78.0, -24.0, -10.0)        # the holds (east; the west are their mirrors)
HOLD_S: Rect = (27.0, 78.0, 12.0, 28.0)
BALLAST: Rect = (44.0, 58.0, -10.0, 12.0)        # Ballast Row between them
HATCH: Rect = (19.5, 26.5, 0.8, 19.6)            # the hatch stairs' hole in the Rope Market's floor
STREET = 11.0                                    # Keel Alley's clear width
DOCK: Rect = (85.0, 107.0, -72.0, -30.0)         # the dry dock (east)
CAPSIZED: Rect = (85.0, 108.0, 30.0, 74.0)       # the capsized galleon (east: the foundry)
SHORE = 112.0
STRAND = 72.0                                    # the Strand's edge
MOLE: Rect = (72.0, 112.0, 78.0, 114.0)          # the harbour mole (east)
HULK: Rect = (-34.0, 34.0, 90.0, 106.0)          # the prison hulk

# what the bake reads: every lantern's light, and which parts are floors
# (lit from above only) or ceilings (from below only)
LAMPS: List[Tuple[float, float, float, float, float, Tuple[float, float, float]]] = []
HOOKS: List[Tuple[float, float, float, float, int]] = []
FLOORS: set = set()
CEILINGS: set = set()
AMBER = (1.0, 0.64, 0.27)
GREEN = (0.22, 1.0, 0.56)
ROSE = (1.0, 0.42, 0.45)
MOON = (0.60, 0.70, 0.90)

TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


# ================================================================== the kit
def mirror(r: Rect) -> Rect:
    return (-r[1], -r[0], r[2], r[3])


def side_of(r: Rect, X: float) -> Rect:
    return r if X > 0 else mirror(r)


def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    xa, xb = (x0, x1) if x0 < x1 else (x1, x0)
    za, zb = (z0, z1) if z0 < z1 else (z1, z0)
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def rod(b: ArenaArea, a, c, w: float, colour: str, kind: str = "box", **kw):
    """A rope or a spar from a to c (never solid)."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz) or 1e-6
    return b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour,
                 collide=False, r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


def on(b: ArenaArea, side: str, at: float, u0: float, u1: float, y0: float, y1: float, d0: float, d1: float,
       colour: str, **kw):
    """A box on a wall facing ``side`` whose face is the plane ``at``: from
    u0 to u1 along it, d0 to d1 out from it."""
    if side == "x+":
        return box(b, at + d0, at + d1, y0, y1, u0, u1, colour, **kw)
    if side == "x-":
        return box(b, at - d1, at - d0, y0, y1, u0, u1, colour, **kw)
    if side == "z+":
        return box(b, u0, u1, y0, y1, at + d0, at + d1, colour, **kw)
    return box(b, u0, u1, y0, y1, at - d1, at - d0, colour, **kw)


def spot(side: str, at: float, u: float, d: float) -> Tuple[float, float]:
    """(x, z) of a point ``u`` along a wall and ``d`` out from it."""
    if side == "x+":
        return at + d, u
    if side == "x-":
        return at - d, u
    if side == "z+":
        return u, at + d
    return u, at - d


def panel(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: float, d0: float, d1: float,
          colour: str, decal: str = "", **kw):
    """A board on a wall with its picture facing out."""
    x, z = spot(side, at, u, (d0 + d1) / 2.0)
    return b.box([x, y, z], [w, h, d1 - d0], colour, r=[0.0, TURN[side], 0.0], decal=decal, **kw)


def sign(b: ArenaArea, side: str, at: float, u: float, y: float, w: float, h: float, text: str,
         board: str = "#3a2418", ink: str = "#f0d48a", d: float = 0.0, frame: str = GOLD) -> None:
    """A painted name board in its frame."""
    panel(b, side, at, u, y, w + 0.5, h + 0.5, d, d + 0.16, frame, collide=False)
    panel(b, side, at, u, y, w, h, d + 0.1, d + 0.24, board, decal=sign_decal(text, board, ink, w / h),
          collide=False)


class Rel:
    """A little frame to build something in that faces any way at all: x to
    its left, y up, z ahead, scaled by ``s``.  Turned by anything but a
    quarter turn it is not solid, as nothing turned is."""

    def __init__(self, b: ArenaArea, x: float, y: float, z: float, yaw: float = 0.0, s: float = 1.0):
        self.b, self.x, self.y, self.z, self.yaw, self.s = b, x, y, z, yaw, s
        self.c, self.n = math.cos(yaw), math.sin(yaw)
        quarter = yaw / (math.pi / 2.0)
        self.square = abs(quarter - round(quarter)) < 1e-3

    def at(self, p) -> List[float]:
        lx, ly, lz = p[0] * self.s, p[1] * self.s, p[2] * self.s
        return [self.x + lx * self.c + lz * self.n, self.y + ly, self.z - lx * self.n + lz * self.c]

    def part(self, t: str, p, size, colour: str, r=(0.0, 0.0, 0.0), solid: bool = False, **kw):
        return self.b.add(t, self.at(p), [v * self.s for v in size], colour,
                          r=[r[0], self.yaw + r[1], r[2]], collide=solid and self.square, **kw)

    def box(self, p, size, colour, r=(0.0, 0.0, 0.0), **kw):
        return self.part("box", p, size, colour, r, **kw)

    def rod(self, a, c, w: float, colour: str, kind: str = "box", **kw):
        return rod(self.b, self.at(a), self.at(c), w * self.s, colour, kind, **kw)


# ----------------------------------------------------------------- lanterns
def light(x: float, y: float, z: float, r: float = 18.0, s: float = 1.0, colour=AMBER) -> None:
    """Light for the bake alone (a window, a fire, a glowing pool)."""
    LAMPS.append((x, y, z, r, s, colour))


def lantern(x: float, y: float, z: float, drop: float = 1.0, kind: int = 0, r: float = 19.0,
            s: float = 1.15) -> None:
    """A lantern swinging from a hook at (x, y, z): the lantern is a rig
    (hulltown_lanterns), its light goes into the bake.  ``kind``: 0 amber,
    1 green (the bilges'), 2 red glass, 3 a big ship's lantern."""
    HOOKS.append((x, y, z, drop, kind))
    light(x, y - drop - 0.8, z, r, s, GREEN if kind == 1 else ROSE if kind == 2 else AMBER)


def wall_lamp(b: ArenaArea, side: str, at: float, u: float, y: float, reach: float = 1.6, drop: float = 0.5,
              kind: int = 0, **kw) -> None:
    """A lantern on an iron bracket out from a wall."""
    on(b, side, at, u - 0.12, u + 0.12, y - 0.12, y + 0.12, 0.0, reach + 0.2, IRON, material="metal", collide=False)
    x, z = spot(side, at, u, reach)
    lantern(x, y - 0.12, z, drop, kind, **kw)


def lamp_post(b: ArenaArea, x: float, z: float, y: float, h: float = 9.0, arm: str = "", kind: int = 0,
              colour: str = BEAM, **kw) -> None:
    """A mast stump with a lantern on a cross-tree (``arm``: which way, or
    both ways along x or z)."""
    b.cyl([x, y + h / 2.0, z], [0.8, h, 0.8], colour)
    b.cyl([x, y + 0.3, z], [1.5, 0.6, 1.5], TAR)
    arms = {"": ("x+",), "x": ("x-", "x+"), "z": ("z-", "z+")}.get(arm, (arm,))
    for a in arms:
        dx, dz = OUT[a]
        b.box([x + dx * 1.1, y + h - 0.5, z + dz * 1.1], [2.4 if dx else 0.3, 0.3, 0.3 if dx else 2.4], colour,
              collide=False)
        lantern(x + dx * 1.9, y + h - 0.65, z + dz * 1.9, 0.3, kind, **kw)


# ----------------------------------------------------------------- planking
def slabs(b: ArenaArea, area: Rect, y: float, t: float, colour: str = SEAM, holes: Sequence[Rect] = (),
          **kw) -> None:
    """A deck's own solid boards (what shows between the planks laid on it,
    and the ceiling of what is under it)."""
    for x0, x1, z0, z1 in (carve(area, list(holes)) if holes else [area]):
        if x1 - x0 < 1e-3 or z1 - z0 < 1e-3:
            continue
        p = box(b, x0, x1, y - t, y, z0, z1, colour, **kw)
        CEILINGS.add(id(p))


def planks(b: ArenaArea, area: Rect, y: float, axis: str = "x", tones: Sequence[str] = OAK,
           holes: Sequence[Rect] = (), width: float = 3.0, seed: int = 0, studs: bool = True) -> None:
    """Planks laid on a floor that is already there: rows ``width`` wide
    along ``axis``, butted at staggered joints, a dark seam between them."""
    x0, x1, z0, z1 = area
    if axis == "x":
        a0, a1, c0, c1 = x0, x1, z0, z1
    else:
        a0, a1, c0, c1 = z0, z1, x0, x1
    n = max(1, int(round((c1 - c0) / width)))
    w = (c1 - c0) / n
    for k in range(n):
        r0, r1 = c0 + k * w, c0 + (k + 1) * w
        strip = (a0, a1, r0, r1) if axis == "x" else (r0, r1, a0, a1)
        pieces = carve(strip, list(holes)) if holes else [strip]
        for q, (px0, px1, pz0, pz1) in enumerate(pieces):
            u0, u1, v0, v1 = (px0, px1, pz0, pz1) if axis == "x" else (pz0, pz1, px0, px1)
            if v1 - v0 < 0.5:
                continue
            u = u0
            j = 0
            while u < u1 - 0.2:
                step = (11.0, 13.0, 9.0, 12.0)[(k * 3 + j + seed + q) % 4]
                if j == 0:
                    step = (5.0, 9.0, 13.0)[(k + seed) % 3]
                e = min(u1, u + step)
                if u1 - e < 2.5:
                    e = u1
                tone = tones[(k * 5 + j * 3 + (k * j) % 3 + seed) % len(tones)]
                a, c = u + 0.07, e - 0.07
                if axis == "x":
                    p = box(b, a, c, y - 0.05, y + 0.06, v0 + 0.07, v1 - 0.07, tone, studs=studs, collide=False)
                else:
                    p = box(b, v0 + 0.07, v1 - 0.07, y - 0.05, y + 0.06, a, c, tone, studs=studs, collide=False)
                FLOORS.add(id(p))
                u = e
                j += 1


def deck(b: ArenaArea, area: Rect, y: float, axis: str = "x", tones: Sequence[str] = OAK,
         holes: Sequence[Rect] = (), t: float = 1.0, seed: int = 0) -> None:
    slabs(b, area, y, t, holes=holes)
    planks(b, area, y, axis, tones, holes, seed=seed)


def setts(b: ArenaArea, area: Rect, y: float, holes: Sequence[Rect] = (), tones: Sequence[str] = SETTS,
          size: Tuple[float, float] = (7.0, 5.0), seed: int = 0) -> None:
    """Big wet paving stones on a quay, laid in courses."""
    x0, x1, z0, z1 = area
    rows = max(1, int(round((z1 - z0) / size[1])))
    d = (z1 - z0) / rows
    for k in range(rows):
        strip = (x0, x1, z0 + k * d, z0 + (k + 1) * d)
        for q, (px0, px1, pz0, pz1) in enumerate(carve(strip, list(holes)) if holes else [strip]):
            if pz1 - pz0 < 0.6:
                continue
            n = max(1, int(round((px1 - px0) / size[0])))
            w = (px1 - px0) / n
            cut = (0.0, 0.5)[(k + seed) % 2] if n > 1 else 0.0
            edges = [px0] + [px0 + (i + cut) * w for i in range(0 if cut else 1, n)] + [px1]
            edges = sorted({round(e, 4) for e in edges})
            for i, (a, c) in enumerate(zip(edges, edges[1:])):
                tone = tones[(k * 7 + i * 3 + (i * k) % 4 + seed + q) % len(tones)]
                lift = ((k * 5 + i * 11 + seed) % 3) * 0.03
                p = box(b, a + 0.06, c - 0.06, y - 0.05, y + 0.05 + lift, pz0 + 0.06, pz1 - 0.06, tone, studs=True,
                        collide=False)
                FLOORS.add(id(p))


# ------------------------------------------------------------ stairs, rails
def stairs(b: ArenaArea, axis: str, a0: float, a1: float, lo: float, hi: float, y0: float, y1: float,
           tones: Sequence[str] = OAK, fill: Optional[float] = None, rise: float = 1.0) -> None:
    """A flight from its foot at a0 (the floor there at y0) up to a1 (y1),
    solid down to ``fill``, its last tread flush with the deck it reaches."""
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (a1 - a0) / n
    base = fill if fill is not None else y0 - 0.4
    for i in range(n):
        top = y0 + dy * (i + 1)
        a, c = a0 + run * i, a0 + run * (i + 1)
        tone = tones[i % len(tones)]
        if axis == "x":
            box(b, a, c, base, top, lo, hi, tone, studs=True)
        else:
            box(b, lo, hi, base, top, a, c, tone, studs=True)


def parapet(b: ArenaArea, axis: str, a0: float, a1: float, at: float, y0: float, y1: float, colour: str,
            cap: str = BRASS, t: float = 0.6, h: float = 2.6, base: Optional[float] = None, every: int = 3,
            rise: float = 1.0) -> None:
    """A stepped side to a flight (the same arithmetic as :func:`stairs`):
    blocks of ``every`` treads, each as tall as its highest tread and a
    rail's height over it."""
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (a1 - a0) / n
    bottom = base if base is not None else y0 - 0.4
    for i in range(0, n, every):
        j = min(n, i + every)
        top = y0 + dy * j + h
        a, c = a0 + run * i, a0 + run * j
        if axis == "x":
            box(b, a, c, bottom, top, at - t / 2.0, at + t / 2.0, colour)
            box(b, a, c, top, top + 0.25, at - t / 2.0 - 0.15, at + t / 2.0 + 0.15, cap)
        else:
            box(b, at - t / 2.0, at + t / 2.0, bottom, top, a, c, colour)
            box(b, at - t / 2.0 - 0.15, at + t / 2.0 + 0.15, top, top + 0.25, a, c, cap)


def bulwark(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, paint: str,
            gaps: Sequence[Tuple[float, float]] = (), h: float = 2.5, t: float = 0.6, lamps: float = 0.0,
            kind: int = 0) -> None:
    """A ship's side along the edge of a street: a low planked side, posts
    and a cap rail, open at ``gaps``."""
    _, upper, wale, stripe, trim = PAINT[paint]
    cursor = lo
    runs = []
    for g0, g1 in sorted(gaps):
        if g0 > cursor:
            runs.append((cursor, g0))
        cursor = max(cursor, g1)
    if cursor < hi:
        runs.append((cursor, hi))

    def put(a: float, c: float, y0: float, y1: float, w: float, colour: str) -> None:
        if axis == "x":
            box(b, a, c, y0, y1, at - w / 2.0, at + w / 2.0, colour)
        else:
            box(b, at - w / 2.0, at + w / 2.0, y0, y1, a, c, colour)

    for a, c in runs:
        if c - a < 0.4:
            continue
        put(a, c, y, y + 1.05, t, upper)
        put(a, c, y + 1.05, y + 1.3, t + 0.2, stripe)
        put(a, c, y + h - 0.3, y + h, t + 0.35, trim)
        n = max(1, int(round((c - a) / 5.5)))
        for k in range(n + 1):
            u = a + 0.3 + (c - a - 0.6) * k / n
            put(u - 0.28, u + 0.28, y + 1.3, y + h - 0.3, 0.56, wale)
        if lamps:
            m = max(1, int((c - a) // lamps))
            for k in range(m):
                u = a + (c - a) * (k + 0.5) / m
                x, z = (u, at) if axis == "x" else (at, u)
                b.cyl([x, y + h + 1.9, z], [0.5, 3.8, 0.5], BEAM)
                b.box([x, y + h + 3.9, z], [0.9, 0.25, 0.9], IRON, material="metal", collide=False)
                _post_lantern(b, x, y + h + 4.0, z, kind)


def _post_lantern(b: ArenaArea, x: float, y: float, z: float, kind: int = 0) -> None:
    """A lantern fixed on the top of a post (it does not swing)."""
    glow = {0: GLOW, 1: BILGE_GREEN, 2: "#ff5a4a"}.get(kind, GLOW)
    b.box([x, y + 0.55, z], [0.8, 1.05, 0.8], glow, material="neon", collide=False)
    b.box([x, y + 1.18, z], [1.05, 0.22, 1.05], IRON, material="metal", collide=False)
    b.box([x, y + 1.42, z], [0.4, 0.3, 0.4], IRON, material="metal", collide=False)
    light(x, y + 0.6, z, 17.0, 1.0, GREEN if kind == 1 else ROSE if kind == 2 else AMBER)


# --------------------------------------------------------------- the wrecks
# a ship's side in section, bottom to top: (from, to, how far out, which paint)
SECTION = ((0.0, 0.17, 0.0, 0), (0.17, 0.32, 0.34, 0), (0.32, 0.43, 0.72, 2), (0.43, 0.68, 0.46, 1),
           (0.68, 0.76, 0.64, 3), (0.76, 1.0, 0.22, 1))


def bulge(y: float, y0: float, y1: float) -> float:
    """How far a ship's side stands out at height y (see :func:`topsides`)."""
    k = (y - y0) / (y1 - y0)
    for a, c, d, _ in SECTION:
        if a <= k <= c:
            return d
    return 0.0


def topsides(b: ArenaArea, side: str, at: float, lo: float, hi: float, y0: float, y1: float, paint: str,
             t: float = 2.0, doors: Sequence[Tuple[float, float, float]] = (), round_ends: bool = True,
             posts: bool = True) -> None:
    """A wreck's side as a wall: strakes bulging out to the wale and
    tumbling home over it, drawn in at both ends, a stem post at each.
    ``doors`` are (from, to, head) openings from the floor up."""
    colours = PAINT[paint]
    ends = 2.4 if round_ends and hi - lo > 9.0 else 0.0
    spans = [(lo, lo + ends, 0.35), (lo + ends, hi - ends, 1.0), (hi - ends, hi, 0.35)] if ends else [(lo, hi, 1.0)]
    holes = [(d0, d1, y0 - 1.0, head) for d0, d1, head in doors]
    for a, c, k0, which in SECTION:
        ya, yb = y0 + (y1 - y0) * a, y0 + (y1 - y0) * c
        n = max(1, int(round((yb - ya) / 1.25)))
        for u0, u1, k in spans:
            for p0, p1, q0, q1 in (carve((u0, u1, ya, yb), holes) if holes else [(u0, u1, ya, yb)]):
                on(b, side, at, p0, p1, q0, q1, -t, k0 * k, colours[which], decal="hulltown_seam%d" % min(3, n))["dw"] = 1
    if posts:
        for u in (lo, hi):
            on(b, side, at, u - 0.45, u + 0.45, y0, y1 + 0.5, -0.4, 0.95, colours[2])


def window(b: ArenaArea, side: str, at: float, u: float, y: float, w: float = 2.2, h: float = 2.6, d: float = 0.0,
           pane: str = "hulltown_lattice", frame: str = GOLD, glow: str = "", lit: float = 0.55, k: int = 0) -> None:
    """A lit window: its frame, the glowing panes, a sill."""
    panel(b, side, at, u, y, w + 0.5, h + 0.5, d, d + 0.12, frame, collide=False)
    panel(b, side, at, u, y, w, h, d + 0.06, d + 0.19, glow or GLOWS[k % 4], decal=pane, material="neon", collide=False)
    if lit:
        x, z = spot(side, at, u, d + 1.2)
        light(x, y, z, 10.0, lit)


def gunport(b: ArenaArea, side: str, at: float, u: float, y: float, d: float, lid: str = "#8e2f28", lit: bool = True,
            size: float = 1.7, k: int = 0) -> None:
    """A gunport, its lid propped up on a rope: light behind most of them."""
    panel(b, side, at, u, y, size + 0.4, size + 0.4, d, d + 0.1, BEAM, collide=False)
    panel(b, side, at, u, y, size, size, d + 0.05, d + 0.17, GLOWS[k % 4] if lit else "#0c0a0c",
          material="neon" if lit else "", collide=False)
    x, z = spot(side, at, u, d + 0.1 + size * 0.49)
    b.box([x, y + size / 2.0 + size * 0.09, z], [size + 0.3, size, 0.16], lid, collide=False,
          r=[-1.75, TURN[side], 0.0])
    if lit:
        x, z = spot(side, at, u, d + 1.4)
        light(x, y, z, 7.0, 0.35)


def capsize(b: ArenaArea, area: Rect, y: float, h: float, paint: str, axis: str = "z", bow: int = 1,
            layers: int = 5, rim: bool = True, keel: bool = True, taper: float = 0.24, solid: bool = True) -> None:
    """A hull upside down on ``area`` as a roof: strakes stepping in to the
    keel, drawn in to the stem at its ``bow`` end (+1 or -1 along ``axis``)."""
    lower, upper, wale, stripe, trim = PAINT[paint]
    x0, x1, z0, z1 = area
    if axis == "z":
        a0, a1, c, w = z0, z1, (x0 + x1) / 2.0, x1 - x0
    else:
        a0, a1, c, w = x0, x1, (z0 + z1) / 2.0, z1 - z0
    length = a1 - a0

    def put(p0: float, p1: float, half: float, ya: float, yb: float, colour: str, dec: str = "", **kw) -> None:
        # along the hull from its transom (0) to its stem (1)
        u0, u1 = (a0 + length * p0, a0 + length * p1) if bow > 0 else (a1 - length * p1, a1 - length * p0)
        if axis == "z":
            part = box(b, c - half, c + half, ya, yb, u0, u1, colour, decal=dec, collide=solid, **kw)
        else:
            part = box(b, u0, u1, ya, yb, c - half, c + half, colour, decal=dec, collide=solid, **kw)
        if dec:
            part["dw"] = 1

    step = h / layers
    for k in range(layers):
        f = math.sqrt(max(0.0, 1.0 - ((k + 0.25) / layers) ** 1.9))
        half = w / 2.0 * f
        ya, yb = y + step * k, y + step * (k + 1)
        colour = (upper, stripe if k == 1 else upper, lower)[min(2, k)] if k < 2 else lower
        if k == 1:
            colour = wale
        inset = 0.012 * k
        dec = "hulltown_seam%d" % max(1, min(3, int(round(step / 1.25))))
        put(inset, 1.0 - taper, half, ya, yb, colour, dec)
        put(1.0 - taper, 1.0 - taper * 0.5, half * 0.74, ya, yb, colour, dec)
        put(1.0 - taper * 0.5, 1.0 - 0.02 - 0.01 * k, half * 0.40, ya, yb, colour, dec)
    if rim:
        put(-0.004, 1.0 - taper + 0.004, w / 2.0 + 0.45, y - 0.55, y, trim)
        put(1.0 - taper + 0.004, 1.0 - taper * 0.5 + 0.004, w / 2.0 * 0.74 + 0.45, y - 0.55, y, trim)
        put(1.0 - taper * 0.5 + 0.004, 1.0, w / 2.0 * 0.40 + 0.45, y - 0.55, y, trim)
    if keel:
        put(0.0, 1.0, 0.45, y + h, y + h + 0.9, wale)
        put(0.97, 1.012, 0.42, y - 0.55, y + h, wale)
