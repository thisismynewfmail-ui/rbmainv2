"""What the newest islands share besides common.py (the ships, the piers, the
dressing) and wilds.py (hills, jungle, bridges, huts): measuring, building
one half and getting the other, ground shaped out of columns, the open sea,
the edge of the world, rooms with headroom to fight in, stairs that wind up a
tower -- and rides, which carry you (app/game/worlds/plunder_rides.py).

Every island built before this wrote these for itself; they are the versions
that came out of all that, and they keep what the map checker and the bots
ask of a map:

* a height is stepped, never sloped (a turned part is not solid);
* nothing's top lies on the water's own plane (``SEA_TOP``);
* pieces abut, they never overlap with a face on the same plane;
* a ceiling is ``CEILING`` over its floor or more, a doorway ``DOOR_W`` wide.

Coordinates are the island's own, like everything else a map is drawn with.
"""
from __future__ import annotations

import math
import random
from contextlib import contextmanager
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, building, carve, flight, gable, slab, threshold
from .common import IRON, PLANK, ROPE, SEA_TOP, SEABED, TIMBER, Isle

Rect = Tuple[float, float, float, float]

CEILING = 9.0               # floor to ceiling: a body is 5.4 tall and jumps nine
DOOR_W = 7.4                # a doorway the bots are sure of whichever way it faces and wherever
                            # their grid falls (at 5.6 it is two times in three, at 4.6 one)
DOOR_H = 7.2
STAIR_W = 4.6               # a flight with an open side: the bots walk a grid of fours (one
                            # between two walls wants a doorway's width)
HANG = 6.9                  # from a rider's feet up to the rope in their hands
GRAVITY = 62.0


# ============================================================== measuring
def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z), at or below ``below`` -- the
    seabed counted, which the kit's own ``surface`` (and ``Isle.top``) does
    not: they stop at 0."""
    wx, wz = x + b.ox, z + b.oz
    best = -60.0
    for part in b.parts[b.start:]:
        if not part.get("col") or "r" in part:
            continue
        px, py, pz = part["p"]
        sx, sy, sz = part["s"]
        if part.get("t") == "cyl":
            sx, sz = sx * 0.86, sz * 0.86
        if abs(wx - px) > sx / 2.0 or abs(wz - pz) > sz / 2.0:
            continue
        top = py + sy / 2.0
        if best < top <= below:
            best = top
    return best


def highest(b: ArenaArea, r: Rect, below: float = 60.0) -> float:
    """The highest top anywhere over a rectangle: what something standing on
    broken ground has to stand on not to be buried in it."""
    x0, x1, z0, z1 = r
    return max(floor(b, x0 + (x1 - x0) * i / 4.0, z0 + (z1 - z0) * j / 4.0, below)
               for i in range(5) for j in range(5))


def noise(x: float, z: float, scale: float = 1.0) -> float:
    """A smooth, repeatable roughness from about -1.4 to 1.4: the same
    numbers for the same place every time the map is built."""
    x, z = x * scale, z * scale
    return (math.sin(x * 0.31 + z * 0.17) * math.cos(z * 0.23 - x * 0.11)
            + 0.5 * math.sin(x * 0.07 + z * 0.29 + 1.3))


def oval(x: float, z: float, cx: float, cz: float, rx: float, rz: float, turn: float = 0.0) -> float:
    """How far out of an oval (x, z) is: 0 at its middle, 1 on its edge."""
    dx, dz = x - cx, z - cz
    c, s = math.cos(turn), math.sin(turn)
    return math.hypot((dx * c + dz * s) / rx, (-dx * s + dz * c) / rz)


def ease(d: float, top: float, low: float, core: float = 0.4) -> float:
    """A hill's profile by :func:`oval`: flat at ``top`` out to ``core`` of
    the way, then easing down to ``low`` at the edge and staying there."""
    if d >= 1.0:
        return low
    if d <= core:
        return top
    k = (d - core) / (1.0 - core)
    k = k * k * (3.0 - 2.0 * k)
    return top + (low - top) * k


# ================================================================== parts
def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
        **kw: Any) -> Dict[str, Any]:
    """A box by its faces rather than its middle; the ends of x and z may
    come either way round (which is what :class:`Half` hands back)."""
    xa, xb = sorted((x0, x1))
    za, zb = sorted((z0, z1))
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def post(b: ArenaArea, x: float, z: float, y0: float, y1: float, d: float, colour: str, **kw: Any) -> Dict[str, Any]:
    """An upright cylinder from ``y0`` to ``y1``."""
    return b.cyl([x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour, **kw)


def line(b: ArenaArea, a: Sequence[float], c: Sequence[float], w: float, colour: str, **kw: Any) -> Dict[str, Any]:
    """A rope, a spar or a brace from one point to another.  It is turned,
    so it is never solid: keep it over people's heads or tight against
    something that is."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = max(1e-6, math.sqrt(vx * vx + vy * vy + vz * vz))
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour, collide=False,
                 r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


@contextmanager
def switched(isle: Isle, key: str, on: bool = True, group: str = "") -> Iterator[List[Dict[str, Any]]]:
    """Everything built inside the block is one thing the island's twist can
    take away and put back (``self.w.set_dynamic(key, on)``): a bridge, a
    gate, a hull.  ``on`` is how a haul finds it, and what the bots' paths
    were worked out with."""
    with isle.b.detached() as parts:
        yield parts
    isle.b.dynamic(key, parts, on=on, group=group)


# ================================================================= halves
class Half:
    """One half of an island, written once in the east's coordinates.

    ``for h in halves(): ...`` builds the west as the east's reflection;
    ``halves(turn=True)`` builds it as the east turned half way round, which
    is just as fair -- the ships' walkways land the same either way -- and
    looks like no island that is a mirror image of itself."""

    def __init__(self, east: bool, turn: bool = False):
        self.east = east
        self.s = 1.0 if east else -1.0            # what x is multiplied by ...
        self.t = -1.0 if turn and not east else 1.0   # ... and z

    def x(self, v: float) -> float:
        return self.s * v

    def z(self, v: float) -> float:
        return self.t * v

    def at(self, x: float, z: float) -> Tuple[float, float]:
        return self.s * x, self.t * z

    def rect(self, x0: float, x1: float, z0: float, z1: float) -> Rect:
        xa, xb = sorted((self.s * x0, self.s * x1))
        za, zb = sorted((self.t * z0, self.t * z1))
        return (xa, xb, za, zb)

    def r(self, r: Rect) -> Rect:
        return self.rect(*r)

    def side(self, name: str) -> str:
        """Which way "x+" (or "z-") of the east faces over here."""
        flip = self.s if name[0] == "x" else self.t
        return name if flip > 0 else name[0] + ("-" if name[1] == "+" else "+")

    def yaw(self, yaw: float) -> float:
        """Somebody facing ``yaw`` in the east (0 is +z, pi/2 is +x)."""
        return math.atan2(self.s * math.sin(yaw), self.t * math.cos(yaw))


def halves(turn: bool = False) -> Tuple[Half, Half]:
    return Half(True, turn), Half(False, turn)


def steps(isle: Isle, h: Half, axis: str, near: float, far: float, lo: float, hi: float, y_near: float,
          y_far: float, colour: str, rise: float = 0.9, base: Optional[float] = None, **kw: Any) -> None:
    """A flight in one half of the island: along ``axis`` from ``near`` (its
    foot or its head) to ``far``, ``lo`` to ``hi`` across, its two ends flush
    with the floors at ``y_near`` and ``y_far``; solid down to ``base`` (the
    lower of the two floors, unless told otherwise)."""
    along, over = (h.x, h.z) if axis == "x" else (h.z, h.x)
    c0, c1 = sorted((over(lo), over(hi)))
    flight(isle.b, axis, along(near), along(far), c0, c1, y_near, y_far, colour,
           fill=min(y_near, y_far) if base is None else base, rise=rise, **kw)


# ================================================================= ground
def field(isle: Isle, area: Rect, height: Callable[[float, float], Optional[float]],
          cell: Tuple[float, float] = (4.6, 6.4), colours: Sequence[str] = (),
          colour: Optional[Callable[[float, float, float, random.Random], str]] = None,
          cover: Optional[Callable[[float, float, float, random.Random], Optional[Tuple[str, float, float]]]] = None,
          keep: Sequence[Rect] = (), base: float = SEABED, quant: float = 0.4, jitter: float = 0.25,
          lowest: float = 0.3, shift: float = 0.0, half: Sequence[Half] = (), studs: bool = True
          ) -> List[Tuple[Rect, float]]:
    """Ground shaped out of columns, the way the best islands' is: ``area``
    cut into files and rows of uneven width (``cell``), each column's top
    ``height(x, z)`` at its middle, stepped to ``quant`` with a little
    ``jitter``, standing on ``base``.  Where ``height`` says None, or less
    than ``lowest`` over the base, there is none.

    ``keep`` are rectangles (in the same coordinates) the ground is cut
    round, so it comes right up to whatever stands in them; what is built
    there brings its own floor.  ``colours`` is picked from at random, or
    ``colour(top, x, z, rng)`` says.  ``cover(top, x, z, rng)`` may lay
    something on a column -- (colour, thickness, share of it covered), under
    0.4 thick, since nobody bumps into it: turf, moss, snow, leaves.

    With ``half=halves()`` (or ``halves(turn=True)``) the area is the east's
    and the west gets the same.  ``shift`` is added to every top once it has
    been stepped: where two fields meet, 0.1 on one of them keeps their tops
    off the same plane.  Returns each column's (rect, top), in the
    coordinates ``area`` was given in.

    Keep neighbouring heights within a step (2.1) wherever people should
    walk: a quarter of the cell's width a unit is an easy hill, twice that is
    a stair."""
    b, rng = isle.b, isle.rng
    x0, x1, z0, z1 = area

    def cuts(a0: float, a1: float) -> List[float]:
        out = [a0]
        while a1 - out[-1] > cell[1] * 1.4:
            out.append(out[-1] + rng.uniform(*cell))
        out.append(a1)
        return out

    made: List[Tuple[Rect, float]] = []
    xs, zs = cuts(x0, x1), cuts(z0, z1)
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            r = (xs[i], xs[i + 1], zs[j], zs[j + 1])
            holes = [o for o in keep if r[0] < o[1] and r[1] > o[0] and r[2] < o[3] and r[3] > o[2]]
            pieces = [p for p in (carve(r, holes) if holes else [r]) if p[1] - p[0] > 0.3 and p[3] - p[2] > 0.3]
            if not pieces:
                continue
            cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
            h = height(cx, cz)
            if h is None:
                continue
            h = round((h + rng.uniform(-jitter, jitter)) / quant) * quant + shift
            if abs(h - SEA_TOP) < 0.05:
                h -= quant                         # never level with the water
            if h < base + lowest:
                continue
            paint = colour(h, cx, cz, rng) if colour is not None else rng.choice(list(colours) or ["#c8b88a"])
            laid = cover(h, cx, cz, rng) if cover is not None and not holes else None
            for piece in pieces:
                for side in (half or (Half(True),)):
                    rr = side.r(piece)
                    box(b, rr[0], rr[1], base, h, rr[2], rr[3], paint, studs=studs)
                    if laid is not None:
                        c, thick, share = laid
                        mx, mz = (rr[1] - rr[0]) * (1.0 - share) / 2.0, (rr[3] - rr[2]) * (1.0 - share) / 2.0
                        box(b, rr[0] + mx, rr[1] - mx, h, h + min(0.4, thick), rr[2] + mz, rr[3] - mz, c, collide=False)
                made.append((piece, h))
    return made


# ================================================================ the sea
def _blend(a: str, b: str, k: float) -> str:
    p, q = (int(a[1:], 16), int(b[1:], 16))
    return "#%02x%02x%02x" % tuple(int(round((p >> n & 255) + ((q >> n & 255) - (p >> n & 255)) * k)) for n in (16, 8, 0))


def open_sea(isle: Isle, bed: Sequence[str], water: str, sea: str, deep: Sequence[Tuple[Rect, float, str]] = (),
             alpha: float = 0.5, far: float = 1100.0, under: str = "#1a4a5e", fade: int = 6) -> None:
    """The seabed under the whole of an island's square, one sheet of water
    over it, and the sea beyond the edge of the world out to the horizon:
    the bottom falling away there in ``fade`` rings, each deeper and darker,
    so that the shallows run out into the blue instead of stopping at a line.
    ``bed`` colours the bottom (its pieces take turns), ``deep`` are places
    dug below it -- (rectangle, height of its bottom, colour), a couple of
    units apart from each other -- for :func:`field` or the map to shape.
    Build the island up out of it; there is no turf and nothing to leave a
    hole in.  (``far`` is as far as the sea may go: the islands stand 2600
    apart on the world's one map, and the next one's begins there.)"""
    b = isle.b
    hx, hz, m = b.half_x, b.half_z, b.margin
    far = min(far, 1298.0 - max(hx, hz) - m)
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    lowest = min([SEABED] + [y for _, y, _ in deep])
    for k, piece in enumerate(carve(whole, [r for r, _, _ in deep])):
        slab(b, piece, SEABED, 3.0, bed[k % len(bed)], studs=True)
    for r, y, c in deep:
        slab(b, r, y, 3.0, c, studs=True)
        # its sides, so nobody looks out under the seabed from down there
        for x0, x1, z0, z1 in ((r[0] - 1.0, r[0], r[2], r[3]), (r[1], r[1] + 1.0, r[2], r[3]),
                               (r[0], r[1], r[2] - 1.0, r[2]), (r[0], r[1], r[3], r[3] + 1.0)):
            if y < SEABED - 3.0:
                box(b, x0, x1, y - 3.0, SEABED - 3.0, z0, z1, c)
    isle.water(whole, lowest, colour=water, alpha=alpha)

    def ring(near: float, wide: float, y0: float, y1: float, colour: str, **kw: Any) -> None:
        X, Z = hx + m, hz + m
        for x0, x1, z0, z1 in ((-X - wide, -X - near, -Z - wide, Z + wide), (X + near, X + wide, -Z - wide, Z + wide),
                               (-X - near, X + near, -Z - wide, -Z - near), (-X - near, X + near, Z + near, Z + wide)):
            box(b, x0, x1, y0, y1, z0, z1, colour, collide=False, **kw)

    # (the water out there is a skin, not a block: a block's side would show
    # through its top as a dark line; and it lies a hair under the lagoon's
    # own top, which is also where the older islands' seas are)
    near, floor_y, skin = 0.0, lowest - 3.05, (SEA_TOP - 0.07, SEA_TOP - 0.01)
    for k in range(fade):
        f = (k + 1.0) / (fade + 1.0)
        wide = near + 16.0 + 9.0 * k
        ring(near, wide, floor_y, SEABED - 0.35 * (k + 1), _blend(bed[k % len(bed)], under, f))
        ring(near, wide, *skin, _blend(water, sea, f), material="glass", alpha=alpha + (0.62 - alpha) * f)
        near = wide
    ring(near, far, *skin, sea, material="glass", alpha=0.62)
    skirt(b, hx, hz, under, reach=far, top=floor_y)


def banks(isle: Isle, colours: Sequence[str], land: Callable[[float, float], bool], half: Sequence[Half] = (),
          rough: float = 1.4, cell: Tuple[float, float] = (7.0, 10.0), keep: Sequence[Rect] = (),
          cover: Optional[Callable[[float, float, float, random.Random], Optional[Tuple[str, float, float]]]] = None
          ) -> List[Tuple[Rect, float]]:
    """Banks of sand and weed on the bottom of the sea wherever ``land(x, z)``
    says the island is not, up to ``rough`` high and never quite out of the
    water: nobody wading home crosses a bare, level floor.  ``half`` as for
    :func:`field` -- without it the whole square is done, each side its own."""
    b = isle.b
    x0 = 0.0 if half else -b.half_x

    def height(x: float, z: float) -> Optional[float]:
        n = noise(x + 40.0, z - 17.0, 0.8)
        if n < -0.15 or land(x, z):
            return None
        return min(SEA_TOP - 0.4, SEABED + 0.5 + rough * (n + 0.15) / 1.5)

    return field(isle, (x0, b.half_x, -b.half_z, b.half_z), height, cell=cell, colours=colours, cover=cover, keep=keep,
                 shift=0.1, half=half)


def world_edge(isle: Isle, colours: Sequence[str], heights: Sequence[float] = (-1.8, -1.4, -0.6, 0.6, 1.8, 3.4, 5.2),
               pieces: Tuple[int, int] = (18, 22), wall: float = 225.0, cap: str = "") -> None:
    """The edge of the world: a broken reef of rocks all round the margin,
    and behind it a wall nobody sees, so that somebody wading out to sea
    stops there instead of walking off the bottom of the world.  ``heights``
    are what the rocks' tops are picked from, ``pieces`` how many there are
    along (z, x).  (The wall goes up past 220, which is as high as the bots'
    graph looks for somewhere to stand: none of them ever wants its top.)"""
    b, rng = isle.b, isle.rng
    hx, hz, m = b.half_x, b.half_z, b.margin
    base = SEABED

    def rock(cx: float, cz: float, w: float, d: float, k: int) -> None:
        h = rng.choice(list(heights))
        box(b, cx - w / 2.0, cx + w / 2.0, base, h, cz - d / 2.0, cz + d / 2.0, colours[k % len(colours)], studs=True)
        if cap and h > 0.5:
            box(b, cx - w * 0.36, cx + w * 0.36, h, h + 0.12, cz - d * 0.36, cz + d * 0.36, cap, collide=False)

    n = pieces[0]
    for k in range(n):
        span = 2 * (hz + m - 1.5) / n
        for sx in (-1.0, 1.0):
            rock(sx * (hx + m / 2.0 + rng.uniform(-1.4, 0.6)), -hz - m + 1.5 + (k + 0.5) * span,
                 rng.uniform(6.0, m - 5.0), span - rng.uniform(1.0, 4.0), k)
    n = pieces[1]
    for k in range(n):
        span = 2 * hx / n
        for sz in (-1.0, 1.0):
            rock(-hx + (k + 0.5) * span, sz * (hz + m / 2.0 + rng.uniform(-1.4, 0.6)),
                 span - rng.uniform(1.0, 4.0), rng.uniform(6.0, m - 5.0), k + 1)
    # (a hand in from the rim, so none of its faces lies on the seabed's own)
    X, Z, t = hx + m - 0.4, hz + m - 0.4, 0.8
    for x0, x1, z0, z1 in ((-X, -X + t, -Z, Z), (X - t, X, -Z, Z), (-X + t, X - t, -Z, -Z + t), (-X + t, X - t, Z - t, Z)):
        box(b, x0, x1, base, wall, z0, z1, "#cfe8ff", alpha=0.0)


# =============================================================== buildings
def house(isle: Isle, area: Rect, y: float, doors: Sequence[str], wall: str, roof: str, height: float = CEILING,
          t: float = 0.8, floor_colour: str = PLANK, windows: bool = True, glass: bool = False, gabled: int = 3,
          rise: float = 1.2, along: str = "", lights: str = "#ffcf8a", door_w: float = DOOR_W,
          parapet: float = 0.0, parapet_gaps: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None,
          roof_holes: Sequence[Rect] = ()) -> float:
    """A building with room inside: four walls, a doorway wide enough for the
    bots on each of ``doors`` ("z+", "x-" ...), open windows between them (so
    that it is somewhere to shoot out of and be shot in, never a dead end:
    give it two doors), a ceiling ``height`` over the floor.  ``gabled`` tiers
    of pitched roof stand on top of it, or none (0): a flat roof to stand on,
    with a ``parapet``, for a stair up the outside (:func:`round_stair`,
    ``wilds.stairs``).  Returns the height of the flat roof's top.

    The ground under ``area`` has to be level (or ``keep`` it clear and build
    it up to ``y`` first): the walls start at ``y``."""
    b = isle.b
    x0, x1, z0, z1 = area
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    opening: Dict[str, List[Tuple[float, float, float]]] = {}
    panes: Dict[str, List[Tuple[float, float, float, float]]] = {}
    for side in ("x-", "x+", "z-", "z+"):
        mid = cz if side[0] == "x" else cx
        lo, hi = (z0, z1) if side[0] == "x" else (x0, x1)
        lo, hi = lo + t, hi - t
        gap = 0.0
        if side in doors:
            w = min(door_w, hi - lo - 1.0)
            opening[side] = [(mid - w / 2.0, mid + w / 2.0, y + min(DOOR_H, height - 1.0))]
            gap = w / 2.0 + 0.8
        if windows:
            spots = []
            for a, c in (((lo, mid - gap), (mid + gap, hi)) if gap else ((lo, hi),)):
                n = int((c - a) // 4.4)
                for k in range(n):
                    u = a + (k + 0.5) * (c - a) / n
                    spots.append((u - 1.1, u + 1.1, y + 2.6, y + 5.4))
            panes[side] = spots
    building(b, area, y, height, wall, t=t, roof_colour=roof, roof_t=0.6, floor_colour=floor_colour,
             doors=opening, windows=panes, glass=glass, lights=lights, studs_roof=not gabled,
             parapet=parapet, parapet_gaps=parapet_gaps, roof_holes=roof_holes)
    for side, spans in opening.items():
        threshold(b, area, side, (spans[0][0], spans[0][1]), t=t, y0=y)
    top = y + height + 0.6
    if gabled:
        gable(b, area, top, roof, along or ("x" if x1 - x0 >= z1 - z0 else "z"), tiers=gabled, rise=rise, overhang=0.8)
    return top


def round_stair(isle: Isle, core: Rect, y0: float, y1: float, colour: str, width: float = STAIR_W,
                first: str = "z+", rise: float = 0.8, base: Optional[float] = None, slope: float = 0.36) -> str:
    """A stair winding up round the outside of a square tower or a rock
    (``core``, which has to be there already) from the ground at ``y0`` to
    ``y1``: a flight along each face, a landing on each corner, solid from
    ``base`` (its foot's height, unless told otherwise) while it is on its
    first time round and a slab after that.  The first flight runs along the
    ``first`` face; it turns anticlockwise seen from above.  Returns the face
    along which the last flight arrives, at whose far corner is a landing at
    ``y1``: put the way in there.

    Every flight climbs ``slope`` of its own length, so a tower twelve
    across gains about four and a half on each side and the second time
    round is well over the heads of the first (one that goes round more
    than once wants to be ten across or more)."""
    b = isle.b
    x0, x1, z0, z1 = core
    w = width
    base = y0 if base is None else base
    # each face: the axis its flight runs along, from where to where, the
    # strip it takes up across, and the landing at its far corner
    faces = {
        "z+": ("x", x0, x1, z1, z1 + w, (x1, x1 + w, z1, z1 + w), "x+"),
        "x+": ("z", z1, z0, x1, x1 + w, (x1, x1 + w, z0 - w, z0), "z-"),
        "z-": ("x", x1, x0, z0 - w, z0, (x0 - w, x0, z0 - w, z0), "x-"),
        "x-": ("z", z0, z1, x0 - w, x0, (x0 - w, x0, z1, z1 + w), "z+"),
    }
    y, face, turned, last = y0, first, 0, first
    while y < y1 - 0.01 and turned < 24:
        axis, near, far, lo, hi, corner, then = faces[face]
        up = min(y1, y + abs(far - near) * slope)
        if y1 - up < 1.2:
            up = y1
        solid = turned < 4
        flight(b, axis, near, far, lo, hi, y, up, colour, fill=base if solid else y - 0.6, rise=rise)
        box(b, corner[0], corner[1], base if solid else up - 0.6, up, corner[2], corner[3], colour, studs=True)
        y, last, face = up, face, then
        turned += 1
    return last


# ================================================================== rides
def ride(isle: Isle, a: Sequence[float], b: Sequence[float], name: str, verb: str, look: str = "",
         colour: str = "#ffcf7a", rig: Optional[Dict[str, Any]] = None, **spec: Any) -> Dict[str, Any]:
    """Put a ride on the island: from the pad at ``a`` to the landing at
    ``b`` (a rider's *feet*, [x, y, z] in the island's coordinates, each on a
    level floor eight across), named ``name``, with the prompt "E: ``verb``".
    ``spec`` is anything else a ride has (app/game/worlds/plunder_rides.py:
    kind, path, speed, ease, vy, time, r, auto, gap, drop, hop, pose);
    ``look`` is what the client draws for it, "" when a rig of the island's
    own does.  The helpers below are this with the sums done.

    Every ride wants its twin on the other crew's side, nothing in the way
    of a whole body all along it, a way there and back on foot as well, and a
    landing at least twenty-six from either hold.  The world's self-test
    says what is wrong with one."""
    area = isle.b
    rides = area.extra.setdefault("rides", [])
    if spec.get("path"):
        spec["path"] = [area.at(*p) for p in spec["path"]]
    body: Dict[str, Any] = {"a": area.at(*a), "b": area.at(*b), "name": name, "verb": verb}
    body.update(spec)
    if look:
        area.rig("pb_ride", a[0], a[1], a[2], ride=body, i=len(rides), look=look, colour=colour, **(rig or {}))
    rides.append(body)
    return body


def _heading(a: Sequence[float], b: Sequence[float]) -> Tuple[float, float, float]:
    """From a to b along the ground: a unit's x and z, and how far."""
    n = max(1e-6, math.hypot(b[0] - a[0], b[2] - a[2]))
    return (b[0] - a[0]) / n, (b[2] - a[2]) / n, n


def zip_line(isle: Isle, a: Sequence[float], b: Sequence[float], name: str, verb: str = "Take the line down",
             speed: float = 32.0, posts: Tuple[bool, bool] = (True, True), edge: float = 3.0, rope: str = ROPE,
             colour: str = "#ffcf7a", look: str = "zip", **spec: Any) -> Dict[str, Any]:
    """A rope from over the pad to over the landing, with a block and a bar
    on it to hang from; whoever is on it can let go (jump).  It picks its
    rider up off the pad far enough to clear the ``edge`` of what he stands
    on, that far from the pad's middle, and the edge he comes in over.
    ``posts`` are what each end is made fast to, three units behind the pad
    and beyond the landing: False where the island has something of its own
    there (a mast, a tower, a tree) for the rope to reach."""
    area = isle.b
    ux, uz, n = _heading(a, b)
    slope = (b[1] - a[1]) / n
    lift = max(1.4, abs(slope) * (edge + 1.9) + 0.3)
    back, on = 3.2, 3.2
    up = HANG + lift
    top = (a[0] - ux * back, a[1] + up - slope * back, a[2] - uz * back)
    foot = (b[0] + ux * on, b[1] + up + slope * on, b[2] + uz * on)
    line(area, top, foot, 0.16, rope)
    for want, p, y in ((posts[0], top, a[1]), (posts[1], foot, b[1])):
        if want:
            post(area, p[0], p[2], floor(area, p[0], p[2], y + 0.6), p[1] + 0.6, 1.0, TIMBER)
            post(area, p[0], p[2], p[1] - 0.3, p[1] + 0.3, 1.3, IRON, material="metal", collide=False)
    spec.setdefault("drop", True)
    spec.setdefault("pose", "jump")
    off = 1.2
    path = [list(a), [a[0] + ux * off, a[1] + lift + slope * off, a[2] + uz * off],
            [b[0] - ux * off, b[1] + lift - slope * off, b[2] - uz * off], list(b)]
    return ride(isle, a, b, name, verb, look=look, colour=colour, rig={"rope": rope}, path=path, speed=speed, **spec)


def _there_and_back(isle: Isle, a: Sequence[float], b: Sequence[float], name: str, verb: str, look: str, colour: str,
                    rig: Dict[str, Any], both: bool, path: Sequence[Sequence[float]], **spec: Any) -> Dict[str, Any]:
    """A ride, and the same thing the other way: what it hangs from stays on
    the side it was last taken to."""
    index = len(isle.b.extra.get("rides") or [])
    if both:
        rig = dict(rig, back=index + 1)
    out = ride(isle, a, b, name, verb, look=look, colour=colour, rig=rig, path=path, **spec)
    if both:
        ride(isle, b, a, name + " back", verb, path=[list(p) for p in reversed(path)], **spec)
    return out


def swing(isle: Isle, a: Sequence[float], b: Sequence[float], pivot: Sequence[float], name: str,
          verb: str = "Swing across", rope: str = ROPE, colour: str = "#ffcf7a", look: str = "swing",
          both: bool = True, edge: float = 3.0, **spec: Any) -> Dict[str, Any]:
    """A rope hung from ``pivot`` (a yard, a bough, a beam: the island builds
    it, above the middle of the gap) to swing from ``a`` to ``b`` on, and
    back (``both``).  You jump for it, as high as it takes to swing clear of
    the ``edge`` of what you stand on, that far from the pad's middle.  The
    further apart the ends are for the height of the pivot, the deeper it
    dips between them: leave room under it for a body, or water."""
    count = 16
    path: List[List[float]] = []
    long = [0.0, 0.0]
    for tenth in range(12, 80, 2):
        lift = tenth / 10.0
        hands = [(p[0] - pivot[0], p[1] + lift + HANG - pivot[1], p[2] - pivot[2]) for p in (a, b)]
        long = [math.sqrt(sum(v * v for v in h)) for h in hands]
        dirs = [[v / n for v in h] for h, n in zip(hands, long)]
        angle = max(1e-3, math.acos(max(-1.0, min(1.0, sum(p * q for p, q in zip(*dirs))))))
        arc = []
        for k in range(count + 1):
            f = k / float(count)
            wa, wb = math.sin((1.0 - f) * angle) / math.sin(angle), math.sin(f * angle) / math.sin(angle)
            n = long[0] + (long[1] - long[0]) * f
            arc.append([pivot[i] + (dirs[0][i] * wa + dirs[1][i] * wb) * n - (HANG if i == 1 else 0.0) for i in range(3)])
        path = [list(a)] + arc + [list(b)]
        if all(q[1] >= p[1] + 0.2 for p in (a, b) for q in arc if math.hypot(q[0] - p[0], q[2] - p[2]) <= edge + 2.6):
            break
    whole = sum(math.dist(p, q) for p, q in zip(path, path[1:]))
    # half a swing of a pendulum that long, fastest at the bottom
    period = math.pi * math.sqrt(sum(long) / 2.0 / GRAVITY)
    spec.setdefault("drop", True)
    spec.setdefault("pose", "jump")
    spec.setdefault("hop", 9.0)
    return _there_and_back(isle, a, b, name, verb, look, colour, {"pivot_p": tuple(pivot), "rope": rope}, both, path,
                           speed=round(2.0 * whole / period, 2), ease=round(period / 2.0, 3), **spec)


def mortar(isle: Isle, at: Sequence[float], b: Sequence[float], apex: float, name: str,
           verb: str = "Light the fuse", tub: float = 1.8, bronze: str = "#8a6a2a", look: str = "mortar",
           colour: str = "#ffb04a", **spec: Any) -> Dict[str, Any]:
    """The big gun that fires pirates: a squat barrel ``tub`` high standing on
    the floor at ``at`` (one step up onto it), which throws whoever is on it
    up to ``apex`` and down at ``b``.  With ``tub`` 0 and a ``look`` of the
    island's own it is anything else that throws people: a whale's spout, a
    catapult, a springy great mushroom."""
    r = float(spec.setdefault("r", 2.4))
    if tub > 0:
        y = at[1]
        post(isle.b, at[0], at[2], y, y + tub, r * 2.0 + 2.0, bronze, material="metal")
        for dy in (0.25, tub - 0.45):
            post(isle.b, at[0], at[2], y + dy, y + dy + 0.35, r * 2.0 + 2.5, "#6a4e1c", material="metal")
    a = [at[0], at[1] + tub, at[2]]
    vy = math.sqrt(2.0 * GRAVITY * max(1.0, apex - a[1]))
    time = vy / GRAVITY + math.sqrt(2.0 * max(0.5, apex - b[1]) / GRAVITY)
    spec.setdefault("gap", 1.6)
    return ride(isle, a, b, name, verb, look=look, colour=colour, kind="arc", vy=round(vy, 4), time=round(time, 4), **spec)


def raft(isle: Isle, a: Sequence[float], b: Sequence[float], name: str, verb: str = "Haul yourself across",
         speed: float = 13.0, colour: str = "#7ad8e8", look: str = "raft", both: bool = True,
         **spec: Any) -> Dict[str, Any]:
    """A raft on a rope across the water, and back (``both``): slow, dry,
    and nowhere to hide.  ``a`` and ``b`` are landing stages just over the
    water (the raft lies round one of them, a finger over its floor)."""
    area = isle.b
    ux, uz, _ = _heading(a, b)
    side = (-uz, ux)
    ends = []
    for p, back in ((a, -4.4), (b, 4.4)):
        x, z = p[0] + ux * back + side[0] * 3.0, p[2] + uz * back + side[1] * 3.0
        base = floor(area, x, z, p[1] + 0.6)
        post(area, x, z, base, p[1] + 3.4, 0.9, TIMBER)
        ends.append((x, p[1] + 3.0, z))
    line(area, ends[0], ends[1], 0.16, ROPE)
    spec.setdefault("pose", "idle")
    spec.setdefault("gap", 2.0)
    spec.setdefault("ease", 1.2)
    return _there_and_back(isle, a, b, name, verb, look, colour, {}, both, [list(a), list(b)], speed=speed, **spec)


def chute(isle: Isle, points: Sequence[Sequence[float]], name: str, verb: str = "", speed: float = 30.0,
          **spec: Any) -> Dict[str, Any]:
    """Down a slide the island has built: the feet go through ``points`` from
    the first (the lip, stepped onto and gone: no E) to the last."""
    spec.setdefault("auto", True)
    spec.setdefault("pose", "sit")
    spec.setdefault("hop", 12.0)
    return ride(isle, points[0], points[-1], name, verb or name, path=[list(p) for p in points], speed=speed, **spec)
