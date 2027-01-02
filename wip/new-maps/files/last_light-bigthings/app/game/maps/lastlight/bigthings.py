"""Big Things Park -- a bankrupt roadside park on the old highway (work in progress)."""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from .kit import (
    Area, barrel_spot, bench, car, carve, deploy_pad, holed_wall, plate, rect, room_walls,
    sign_decal, slab, strip_light, supply_ammo, supply_med, wall, wall_sign)

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#6d5bb0", "horizon": "#ffb088", "sun": [-0.62, 0.36, -0.50],
       "clouds": 0.55, "tint": "#ffc4a4"}
AMBIENT = "#c09aa6"
GROUND = "#c2ad48"
FOG = 720.0

# ----------------------------------------------------------------- palette
# the prairie at the end of a hot day, in three patches
GRASS = {"grass0": "#b4b43c", "grass1": "#cdb347", "grass2": "#9cab3a"}
PATH = "#f0d2a0"
ASPHALT = "#514a56"
SAND = "#eec084"
CLAY = "#cf6a3e"
DIRT = "#a9683e"
CREAM = "#fff0d8"
WHITE = "#fbf6ea"
INK = "#231c28"
CHERRY = "#e0263c"
TURQ = "#22b8b2"
TURQ_DARK = "#168a8c"
GOLD = "#f4b62c"
PINK = "#f583ac"
WOOD = "#9a5f36"
WOOD_DARK = "#6d3f25"
WOOD_LIGHT = "#c98f55"
STEEL = "#8d8a96"
STEEL_DARK = "#4d4858"
CONCRETE = "#cfc3b6"
LAMP = "#ffe6a8"

# the badlands, a colour to a step: from the bottom of the gully up
STRATA = ["#6f2b2b", "#8d3a2c", "#a94a30", "#c55f36", "#d97b42", "#eeb67a", "#d9835a", "#b9553f",
          "#9c4238", "#c86a4a", "#e39a5c", "#f3cf9a", "#d8895f", "#b65a44"]

CELL = 4.0      # the land is laid in squares this wide,
RISE = 2.0      # in steps this high: one stride,
SKIN = 0.4      # with this much turf (or road, or sand) on top of the rock
BED = -10       # the lowest step there is: the museum's floor, rock from there down
CREEK = -5      # the bed of the dry creek
UNDER = -20.0   # the floor of the museum
BEDS = ((-16.4, 4.0, "#7a2f2c"), (-12.4, 4.0, "#933c2d"), (-10.4, 2.0, "#ab4b31"))


# ================================================================ the land
def runs(row: Sequence[Any], keep: Callable[[Any], Any]) -> List[Tuple[int, int, Any]]:
    """``(start, end, what)`` for every stretch of a row that ``keep`` says
    the same thing about (nothing where it says None)."""
    out: List[Tuple[int, int, Any]] = []
    last, start = None, 0
    for i, cell in enumerate(row):
        what = keep(cell)
        if what != last:
            if last is not None:
                out.append((start, i, last))
            last, start = what, i
    if last is not None:
        out.append((start, len(row), last))
    return out


def stacked(rows: Sequence[Sequence[Tuple[int, int, Any]]]) -> List[Tuple[int, int, int, int, Any]]:
    """The runs of consecutive rows glued into rectangles where they match:
    ``(i0, i1, k0, k1, what)``."""
    out = []
    open_: Dict[Tuple[int, int, Any], int] = {}
    for k in range(len(rows) + 1):
        here = set(rows[k]) if k < len(rows) else set()
        for run in [r for r in open_ if r not in here]:
            out.append((run[0], run[1], open_.pop(run), k, run[2]))
        for run in here:
            open_.setdefault(run, k)
    return out


def patches(grid: Sequence[Sequence[Any]], keep: Callable[[Any], Any]) -> List[Tuple[int, int, int, int, Any]]:
    """A grid's cells as few rectangles: laid along x or along z, whichever
    takes fewer.  ``grid[i][k]``, i along x."""
    along_z = [(k0, k1, i0, i1, w) for k0, k1, i0, i1, w in stacked([runs(col, keep) for col in grid])]
    along_z = [(i0, i1, k0, k1, w) for k0, k1, i0, i1, w in along_z]
    along_x = stacked([runs(row, keep) for row in zip(*grid)])
    return along_x if len(along_x) <= len(along_z) else along_z


def quilt(must: set, may: set) -> List[Tuple[int, int, int, int]]:
    """Rectangles ``(i0, i1, k0, k1)`` over every square in ``must``, never
    overlapping, free to run on through the squares in ``may`` (where
    something else is laid over them)."""
    left, taken, out = set(must), set(), []

    def grow(i: int, k: int, turned: bool) -> Tuple[int, int, int]:
        """The furthest a rectangle from here gets, one way first and then
        the other: how many squares it does, and its size."""
        def ok(a: int, c: int) -> bool:
            sq = (i + c, k + a) if turned else (i + a, k + c)
            return sq not in taken and (sq in left or sq in may)

        def need(a: int, c: int) -> bool:
            return ((i + c, k + a) if turned else (i + a, k + c)) in left
        run = 1
        while ok(run, 0):
            run += 1
        while not need(run - 1, 0):
            run -= 1
        rows, good, best = 1, 1, sum(need(a, 0) for a in range(run))
        done = best
        while all(ok(a, rows) for a in range(run)):
            done += sum(need(a, rows) for a in range(run))
            rows += 1
            if done > best:
                best, good = done, rows
        return best, run, good

    for i, k in sorted(must):
        if (i, k) not in left:
            continue
        n, run, rows = grow(i, k, False)
        m, run2, rows2 = grow(i, k, True)
        di, dk = (run, rows) if n >= m else (rows2, run2)
        out.append((i, i + di, k, k + dk))
        for a in range(i, i + di):
            for c in range(k, k + dk):
                taken.add((a, c))
                left.discard((a, c))
    return out


def coarse(v: float) -> float:
    """The middle of the big square (two by two) that ``v`` is in: hills are
    cut in these, so their terraces are broad enough to fight on."""
    return math.floor(v / (2.0 * CELL)) * 2.0 * CELL + CELL


class Land:
    """The ground, as a grid of squares: each has a height in whole steps and
    something growing (or poured) on it.  It is built the way it would be cut
    by a river: a layer of rock to a step, every layer its own colour, with
    the turf laid on whatever is left bare."""

    def __init__(self, reach: float) -> None:
        self.reach = reach
        self.n = int(round(2 * reach / CELL))
        self.y = [[0.0] * self.n for _ in range(self.n)]
        self.cover = [["grass0"] * self.n for _ in range(self.n)]
        self.cuts: List[Tuple[Rect, float, float]] = []

    def mid(self, i: int) -> float:
        return -self.reach + (i + 0.5) * CELL

    def span(self, lo: float, hi: float) -> range:
        a = int(math.ceil((lo + self.reach) / CELL - 0.5))
        c = int(math.floor((hi + self.reach) / CELL - 0.5))
        return range(max(0, a), min(self.n, c + 1))

    def each(self, area: Rect) -> Iterable[Tuple[int, int, float, float]]:
        ks = [(k, self.mid(k)) for k in self.span(area[2], area[3])]
        for i in self.span(area[0], area[1]):
            x = self.mid(i)
            for k, z in ks:
                yield i, k, x, z

    # ------------------------------------------------------------ shaping
    def hill(self, cx: float, cz: float, rx: float, rz: float, h: float, flat: float = 0.0,
             power: float = 1.0) -> None:
        """A hill ``h`` high, level on top out to ``flat`` of its radius."""
        for i, k, x, z in self.each((cx - rx, cx + rx, cz - rz, cz + rz)):
            x, z = coarse(x), coarse(z)
            d = math.hypot((x - cx) / rx, (z - cz) / rz)
            if d < 1.0:
                f = 1.0 if d <= flat else ((1.0 - d) / (1.0 - flat)) ** power
                self.y[i][k] = max(self.y[i][k], h * f)

    def pad(self, area: Rect, y: float, blend: float = 0.0, cover: str = "") -> None:
        """Level ground at ``y``, eased into what is round it over ``blend``."""
        grown = (area[0] - blend, area[1] + blend, area[2] - blend, area[3] + blend)
        for i, k, x, z in self.each(grown):
            dx = max(area[0] - x, x - area[1], 0.0)
            dz = max(area[2] - z, z - area[3], 0.0)
            d = math.hypot(dx, dz)
            if d <= 1e-6:
                self.y[i][k] = y
                if cover:
                    self.cover[i][k] = cover
            elif d < blend:
                f = d / blend
                f = f * f * (3.0 - 2.0 * f)
                self.y[i][k] = y + (self.y[i][k] - y) * f

    def oval_pad(self, cx: float, cz: float, rx: float, rz: float, y: float, blend: float = 0.0,
                 cover: str = "") -> None:
        for i, k, x, z in self.each((cx - rx - blend, cx + rx + blend, cz - rz - blend, cz + rz + blend)):
            d = math.hypot((x - cx) / rx, (z - cz) / rz)
            out = (d - 1.0) * min(rx, rz)
            if out <= 0.0:
                self.y[i][k] = y
                if cover:
                    self.cover[i][k] = cover
            elif out < blend:
                f = out / blend
                f = f * f * (3.0 - 2.0 * f)
                self.y[i][k] = y + (self.y[i][k] - y) * f

    def paint(self, area: Rect, cover: str) -> None:
        for i, k, _x, _z in self.each(area):
            self.cover[i][k] = cover

    def trail(self, points: Sequence[Tuple[float, float]], width: float, cover: str) -> None:
        """A path painted along a line of points."""
        half = width / 2.0
        for (xa, za), (xb, zb) in zip(points, points[1:]):
            length = math.hypot(xb - xa, zb - za) or 1.0
            box = (min(xa, xb) - half, max(xa, xb) + half, min(za, zb) - half, max(za, zb) + half)
            for i, k, x, z in self.each(box):
                t = max(0.0, min(1.0, ((x - xa) * (xb - xa) + (z - za) * (zb - za)) / (length * length)))
                if math.hypot(x - xa - (xb - xa) * t, z - za - (zb - za) * t) <= half:
                    self.cover[i][k] = cover

    def road(self, points: Sequence[Tuple[float, float, float]], width: float, cover: str = "") -> None:
        """A way up (or down) a slope: ground ``width`` wide along a line of
        ``(x, z, y)`` points, cut in or banked up to the height between them."""
        half = width / 2.0
        for (xa, za, ya), (xb, zb, yb) in zip(points, points[1:]):
            length = math.hypot(xb - xa, zb - za) or 1.0
            box = (min(xa, xb) - half, max(xa, xb) + half, min(za, zb) - half, max(za, zb) + half)
            for i, k, x, z in self.each(box):
                t = max(0.0, min(1.0, ((x - xa) * (xb - xa) + (z - za) * (zb - za)) / (length * length)))
                if math.hypot(x - xa - (xb - xa) * t, z - za - (zb - za) * t) <= half:
                    self.y[i][k] = ya + (yb - ya) * t
                    if cover:
                        self.cover[i][k] = cover

    def cut(self, area: Rect, floor: float, ceiling: float = 1e9) -> None:
        """Dig a tunnel out of the rock (or, with no ceiling, a pit)."""
        self.cuts.append((area, floor, ceiling))

    # ------------------------------------------------------------- reading
    def step(self, i: int, k: int) -> int:
        return int(math.floor(self.y[i][k] / RISE + 0.5))

    def top(self, x: float, z: float) -> float:
        """The height of the ground at a point."""
        i = max(0, min(self.n - 1, int((x + self.reach) // CELL)))
        k = max(0, min(self.n - 1, int((z + self.reach) // CELL)))
        return self.step(i, k) * RISE

    def floor(self, x: float, z: float) -> float:
        """What a foot stands on there: the ground, and what is laid on it."""
        i = max(0, min(self.n - 1, int((x + self.reach) // CELL)))
        k = max(0, min(self.n - 1, int((z + self.reach) // CELL)))
        return self.step(i, k) * RISE + 0.06 * list(COVERS).index(self.cover[i][k])

    # ------------------------------------------------------------- building
    def lay(self, b: Area) -> None:
        r, x0 = self.reach, -self.reach
        steps = [[max(BED, self.step(i, k)) for k in range(self.n)] for i in range(self.n)]
        slab(b, (-r, r, -r, r), BED * RISE - SKIN, 4.0, STRATA[0])

        def spread(boxes, y1: float, thick: float, colour: str, **kw: Any) -> None:
            holes = [c[0] for c in self.cuts if c[1] < y1 - 1e-6 and c[2] > y1 - thick + 1e-6]
            for i0, i1, k0, k1, _w in boxes:
                area = (x0 + i0 * CELL, x0 + i1 * CELL, x0 + k0 * CELL, x0 + k1 * CELL)
                near = [h for h in holes if h[0] < area[1] and h[1] > area[0] and h[2] < area[3] and h[3] > area[2]]
                plate(b, carve(area, near) if near else [area], y1, thick, colour, **kw)

        # under the creek's bed nothing is shaped: three thick beds of rock
        # are enough (and a tunnel cut through them needs no more walls)
        everywhere = [(0, self.n, 0, self.n, None)]
        for y1, thick, colour in BEDS:
            spread(everywhere, y1, thick, colour)
        # above it a layer to a step; the rows as runs of one height, so a
        # layer reads a few runs a row rather than every square of it
        for level in range(CREEK + 1, max(map(max, steps)) + 1):
            spread(patches(steps, lambda s, level=level: True if s >= level else None),
                   level * RISE - SKIN, RISE, STRATA[(level - BED) % len(STRATA)])
        # what grows on it, laid over one another like carpets, each a hair
        # higher than the last: so a field runs on under the path across it
        order = list(COVERS)
        byl: Dict[int, Dict[int, set]] = {}
        for i in range(self.n):
            for k in range(self.n):
                byl.setdefault(steps[i][k], {}).setdefault(order.index(self.cover[i][k]), set()).add((i, k))
        def brink(i: int, k: int, level: int) -> bool:
            """Does the ground drop away on some side of this square?"""
            if any(not (0 <= a < self.n and 0 <= c < self.n) or steps[a][c] < level
                   for a, c in ((i - 1, k), (i + 1, k), (i, k - 1), (i, k + 1))):
                return True
            x, z, y = x0 + i * CELL, x0 + k * CELL, level * RISE
            return any(c[1] < y and c[2] > y - SKIN and c[0][0] < x + CELL + 0.5 and c[0][1] > x - 0.5
                       and c[0][2] < z + CELL + 0.5 and c[0][3] > z - 0.5 for c in self.cuts)
        for level, kinds in sorted(byl.items()):
            for rank, squares in sorted(kinds.items()):
                over = {q for r, sq in kinds.items() if r > rank for q in sq if not brink(q[0], q[1], level)}
                colour, kw = COVERS[order[rank]]
                lift = rank * 0.06
                spread([q + (None,) for q in quilt(squares, over)], level * RISE + lift, SKIN + lift, colour, **kw)


COVERS: Dict[str, Tuple[str, Dict[str, Any]]] = {
    "grass0": (GRASS["grass0"], {"studs": True, "material": "grass"}),
    "grass1": (GRASS["grass1"], {"studs": True, "material": "grass"}),
    "grass2": (GRASS["grass2"], {"studs": True, "material": "grass"}),
    "path": (PATH, {"studs": True}),
    "asphalt": (ASPHALT, {}),
    "sand": (SAND, {"studs": True}),
    "clay": (CLAY, {"studs": True}),
    "dirt": (DIRT, {"studs": True}),
    "rock": ("#b9553f", {"studs": True}),
    "felt": ("#2fae62", {}),
    "lot": ("#6a606c", {}),
    "tile": ("#7fd8dc", {"studs": True}),
}


# ============================================================ the giants
def bricks(cells: Dict[Tuple[int, int, int], str], hidden: set, axes: Tuple[int, int, int]
           ) -> List[Tuple[Tuple[int, int, int], Tuple[int, int, int], str]]:
    """A heap of coloured cells as a few boxes: runs along the first axis,
    glued along the second and then the third.  A cell nobody can see (all
    its neighbours are there) may be any colour, so it breaks no run."""
    a, c, d = axes
    rows: Dict[Tuple[int, int], List[Tuple[int, str]]] = {}
    for key, colour in cells.items():
        rows.setdefault((key[d], key[c]), []).append((key[a], "" if key in hidden else colour))
    layers: Dict[int, Dict[int, List[Tuple[int, int, str]]]] = {}
    for (kd, kc), row in rows.items():
        row.sort()
        out: List[Tuple[int, int, str]] = []
        start, last, seen, colour = 0, -10 ** 9, 0, ""
        for at, what in row:
            if at == last + 1 and (not what or not colour or what == colour):
                last = at
                if what:
                    colour, seen = what, at
                    if start is None:
                        start = at
                continue
            if colour:
                out.append((start, seen + 1, colour))
            last = at
            start, seen, colour = (at, at, what) if what else (None, at, "")
        if colour:
            out.append((start, seen + 1, colour))
        if out:
            layers.setdefault(kd, {})[kc] = out
    boxes: Dict[Tuple[int, int, int, int, str], List[int]] = {}
    for kd, lines in layers.items():
        keys = sorted(lines)
        open_: Dict[Tuple[int, int, str], int] = {}
        prev = None
        for kc in keys + [None]:
            here = set(lines[kc]) if kc is not None else set()
            broken = kc is None or (prev is not None and kc != prev + 1)
            for run in [r for r in open_ if broken or r not in here]:
                boxes.setdefault((run[0], run[1], open_.pop(run), prev + 1, run[2]), []).append(kd)
            for run in here:
                open_.setdefault(run, kc)
            prev = kc
    done = []
    for (a0, a1, c0, c1, colour), ds in boxes.items():
        ds.sort()
        start = last = ds[0]
        for at in ds[1:] + [None]:
            if at is not None and at == last + 1:
                last = at
                continue
            lo, hi = [0, 0, 0], [0, 0, 0]
            lo[a], hi[a], lo[c], hi[c], lo[d], hi[d] = a0, a1, c0, c1, start, last + 1
            done.append((tuple(lo), tuple(hi), colour))
            start = last = at if at is not None else 0
    return done


class Sculpt:
    """One of the giants, built the way they would be built out of bricks: a
    heap of coloured cells ``v`` wide and ``h`` high on a lattice the whole
    park shares, made into as few boxes as will do.  Everything it is built
    of is an upright box, so what you see is exactly what you bump into."""

    def __init__(self, v: float = 2.0, h: float = 2.0) -> None:
        self.v, self.h = v, h
        self.c: Dict[Tuple[int, int, int], str] = {}

    def _span(self, lo: float, hi: float, size: float) -> range:
        return range(int(math.ceil(lo / size - 0.5)), int(math.floor(hi / size - 0.5)) + 1)

    def form(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
             fn: Callable[[float, float, float], Optional[str]]) -> None:
        """Every cell whose middle is in the box becomes what ``fn`` makes of
        that middle: a colour, "" for air, or None to leave it as it is."""
        v, h, c = self.v, self.h, self.c
        xs = [(i, (i + 0.5) * v) for i in self._span(x0, x1, v)]
        zs = [(k, (k + 0.5) * v) for k in self._span(z0, z1, v)]
        for j in self._span(y0, y1, h):
            y = (j + 0.5) * h
            for i, x in xs:
                for k, z in zs:
                    got = fn(x, y, z)
                    if got is None:
                        continue
                    if got:
                        c[(i, j, k)] = got
                    else:
                        c.pop((i, j, k), None)

    def box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str) -> None:
        self.form(x0, x1, y0, y1, z0, z1, lambda x, y, z: colour)

    def dig(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
        self.form(x0, x1, y0, y1, z0, z1, lambda x, y, z: "")

    def ball(self, cx: float, cy: float, cz: float, rx: float, ry: float, rz: float, colour: Any,
             power: float = 2.0) -> None:
        """An egg of bricks; a ``power`` over 2 squares its shoulders."""
        def fn(x: float, y: float, z: float) -> Optional[str]:
            d = abs((x - cx) / rx) ** power + abs((y - cy) / ry) ** power + abs((z - cz) / rz) ** power
            if d > 1.0:
                return None
            return colour if isinstance(colour, str) else colour(x, y, z)
        self.form(cx - rx, cx + rx, cy - ry, cy + ry, cz - rz, cz + rz, fn)

    def turned(self, cx: float, cz: float, y0: float, y1: float, radius: Callable[[float], float],
               colour: Any, wall: float = 0.0, near: int = 1) -> None:
        """A shape off the potter's wheel: ``radius(y)`` at every height.
        With a ``wall`` it is hollow, and the wall is thick enough at every
        course to meet the ones above and below it (``near`` courses away)."""
        v, h, c = self.v, self.h, self.c
        for j in self._span(y0, y1, h):
            y = (j + 0.5) * h
            out = radius(y)
            inner = min(out, radius(max(y0 + 0.01, y - near * h)), radius(min(y1 - 0.01, y + near * h))) - wall \
                if wall else -1.0
            for i in self._span(cx - out, cx + out, v):
                x = (i + 0.5) * v
                left = out * out - (x - cx) ** 2
                if left <= 0.0:
                    continue
                reach = math.sqrt(left)
                for k in self._span(cz - reach, cz + reach, v):
                    z = (k + 0.5) * v
                    if inner > 0.0 and (x - cx) ** 2 + (z - cz) ** 2 < inner * inner:
                        continue
                    got = colour if isinstance(colour, str) else colour(x, y, z)
                    if got:
                        c[(i, j, k)] = got

    def tube(self, points: Sequence[Tuple[float, float, float, float]], colour: Any) -> None:
        """A limb, a spout, a handle: a string of balls ``(x, y, z, r)``."""
        for (xa, ya, za, ra), (xb, yb, zb, rb) in zip(points, points[1:]):
            n = max(1, int(math.dist((xa, ya, za), (xb, yb, zb)) / (0.5 * self.v)))
            for s in range(n + 1):
                f = s / n
                r = ra + (rb - ra) * f
                self.ball(xa + (xb - xa) * f, ya + (yb - ya) * f, za + (zb - za) * f, r, r, r, colour)

    def build(self, b: Area, y: float = 0.0, studs: bool = True, **kw: Any) -> int:
        """Into the map, ``y`` higher than it was drawn."""
        cells, v, h = self.c, self.v, self.h
        hidden = {(i, j, k) for (i, j, k) in cells
                  if (i + 1, j, k) in cells and (i - 1, j, k) in cells and (i, j + 1, k) in cells
                  and (i, j - 1, k) in cells and (i, j, k + 1) in cells and (i, j, k - 1) in cells}
        best = min((bricks(cells, hidden, axes) for axes in ((0, 2, 1), (2, 0, 1), (1, 0, 2), (1, 2, 0))), key=len)
        for lo, hi, colour in best:
            b.box([(lo[0] + hi[0]) * v / 2.0, y + (lo[1] + hi[1]) * h / 2.0, (lo[2] + hi[2]) * v / 2.0],
                  [(hi[0] - lo[0]) * v, (hi[1] - lo[1]) * h, (hi[2] - lo[2]) * v], colour, studs=studs, **kw)
        return len(best)


def curve(points: Sequence[Tuple[float, float]]) -> Callable[[float], float]:
    """A smooth line through ``(at, value)`` points, for an outline."""
    pts = list(points)

    def at(t: float) -> float:
        if t <= pts[0][0]:
            return pts[0][1]
        for n in range(len(pts) - 1):
            (t0, v0), (t1, v1) = pts[n], pts[n + 1]
            if t <= t1:
                s0 = (v1 - pts[n - 1][1]) / (t1 - pts[n - 1][0]) if n else (v1 - v0) / (t1 - t0)
                s1 = (pts[n + 2][1] - v0) / (pts[n + 2][0] - t0) if n + 2 < len(pts) else (v1 - v0) / (t1 - t0)
                w, f = t1 - t0, (t - t0) / (t1 - t0)
                return ((2 * f ** 3 - 3 * f * f + 1) * v0 + (f ** 3 - 2 * f * f + f) * w * s0
                        + (3 * f * f - 2 * f ** 3) * v1 + (f ** 3 - f * f) * w * s1)
        return pts[-1][1]
    return at


# =============================================================== carpentry
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def discs(cx: float, cz: float, r: float, inner: float = 0.0, band: float = 2.0) -> List[Rect]:
    """A round floor (or, with an ``inner`` radius, a ring) as few rectangles."""
    out: List[Rect] = []
    n = int(math.ceil(r / band))
    strips: List[Tuple[float, float, float]] = []
    for k in range(-n, n):
        mid = (k + 0.5) * band
        if abs(mid) >= r:
            continue
        a = math.floor(math.sqrt(r * r - mid * mid) / band + 0.35) * band
        c = math.floor(math.sqrt(inner * inner - mid * mid) / band + 0.35) * band if abs(mid) < inner else 0.0
        if a > c:
            strips.append((k * band, a, c))
    merged: List[List[float]] = []
    for z, a, c in strips:
        if merged and merged[-1][2] == a and merged[-1][3] == c and abs(merged[-1][1] - z) < 1e-6:
            merged[-1][1] = z + band
        else:
            merged.append([z, z + band, a, c])
    for z0, z1, a, c in merged:
        if c > 0.0:
            out += [(cx - a, cx - c, cz + z0, cz + z1), (cx + c, cx + a, cz + z0, cz + z1)]
        else:
            out.append((cx - a, cx + a, cz + z0, cz + z1))
    return out


def decked(b: Area, rects: Sequence[Rect], holes: Sequence[Rect], top: float, thick: float, colour: str,
           **kw: Any) -> None:
    """A floor of rectangles with holes in it."""
    for r in rects:
        plate(b, carve(r, holes), top, thick, colour, **kw)


def steps(b: Area, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
          thick: float = 0.0, base: Optional[float] = None, rise: float = 1.0, nose: str = "", **kw: Any) -> None:
    """A flight from ``y0`` at ``near`` to ``y1`` at ``far``, whose last tread
    is flush with the floor it arrives at.  Treads hang ``thick`` deep, or
    stand on ``base``; ``nose`` paints every edge."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    for k in range(n):
        a, c = near + run * k, near + run * (k + 1)
        top = y0 + dy * (k + 1)
        bottom = top - thick if thick else (min(y0, y1) if base is None else base)
        if top - bottom < 1e-6:
            continue
        x0, x1, z0, z1 = (min(a, c), max(a, c), lo, hi) if axis == "x" else (lo, hi, min(a, c), max(a, c))
        slab(b, (x0, x1, z0, z1), top, top - bottom, colour, **kw)
        if nose:
            edge = a if dy > 0 else c
            sign = 1.0 if (run > 0) == (dy > 0) else -1.0
            ends = sorted((edge, edge + sign * 0.35))
            area = (ends[0], ends[1], lo + 0.3, hi - 0.3) if axis == "x" else (lo + 0.3, hi - 0.3, ends[0], ends[1])
            slab(b, area, top + 0.06, 0.12, nose, collide=False)


def spiral(b: Area, cx: float, cz: float, y0: float, y1: float, colour: str, landing: str = "", *, wx: float = 24.0,
           wz: float = 22.0, lx: float = 8.0, lz: float = 7.0, start: int = 0, thick: float = 1.2, rail: str = "",
           core: str = "", rail_from: float = 0.0, nose: str = "") -> int:
    """A square stair winding round a post: a landing at every corner, a
    flight of four risers to a side, sixteen up to a turn.  Corners are
    numbered 0 (x-, z-), 1 (x+, z-), 2 (x+, z+), 3 (x-, z+); ``start`` is the
    one it sets off from, and the one it ends on is returned."""
    x = (cx - wx / 2.0, cx - wx / 2.0 + lx, cx + wx / 2.0 - lx, cx + wx / 2.0)
    z = (cz - wz / 2.0, cz - wz / 2.0 + lz, cz + wz / 2.0 - lz, cz + wz / 2.0)
    corner = ((x[0], x[1], z[0], z[1]), (x[2], x[3], z[0], z[1]), (x[2], x[3], z[2], z[3]), (x[0], x[1], z[2], z[3]))
    if core:
        b.box([cx, (y0 + y1) / 2.0, cz], [x[2] - x[1], y1 - y0, z[2] - z[1]], core)
    at, y = start, y0
    while y < y1 - 1e-6:
        up = min(4.0, y1 - y)
        flight = (("x", x[1], x[2], z[0], z[1]), ("z", z[1], z[2], x[2], x[3]), ("x", x[2], x[1], z[2], z[3]),
                  ("z", z[2], z[1], x[0], x[1]))[at]
        steps(b, flight[0], flight[1], flight[2], flight[3], flight[4], y, y + up, colour, thick=thick, nose=nose)
        if rail and y + up > y0 + rail_from:
            outer = (z[0] + 0.25, x[3] - 0.25, z[3] - 0.25, x[0] + 0.25)[at]
            lo, hi = sorted((flight[1], flight[2]))
            mid, size = (lo + hi) / 2.0, hi - lo
            for half in (0, 1):
                part = lo + size * (0.25 + 0.5 * half)
                ahead = half if flight[2] > flight[1] else 1 - half
                ry = y + up * (0.5 + 0.5 * ahead)
                b.box([part, ry + 1.3, outer] if flight[0] == "x" else [outer, ry + 1.3, part],
                      [size / 2.0, 2.6, 0.5] if flight[0] == "x" else [0.5, 2.6, size / 2.0], rail)
        y += up
        at = (at + 1) % 4
        if y < y1 - 1e-6:
            slab(b, corner[at], y, thick, landing or colour, studs=True)
            if rail and y > y0 + rail_from - 4.0:
                cxx = (corner[at][0] + corner[at][1]) / 2.0
                czz = (corner[at][2] + corner[at][3]) / 2.0
                ox = x[0] + 0.25 if at in (0, 3) else x[3] - 0.25
                oz = z[0] + 0.25 if at in (0, 1) else z[3] - 0.25
                if (y - y0) % 16.0 > 1e-6:           # (a whole turn up is a floor's way out)
                    b.box([ox, y + 1.3, czz], [0.5, 2.6, lz], rail)
                    b.box([cxx + (0.25 if at in (0, 3) else -0.25), y + 1.3, oz], [lx - 0.5, 2.6, 0.5], rail)
        else:
            slab(b, corner[at], y, thick, landing or colour, studs=True)
    return at


def sticker(b: Area, x: float, y: float, z: float, w: float, d: float, decal: str, yaw: float = 0.0) -> None:
    """Something painted on the ground (only the paint shows): read by
    somebody looking towards -z when ``yaw`` is 0."""
    b.box([x, y + 0.07, z], [w, d, 0.02], "#ffffff", r=[-math.pi / 2.0, yaw, 0.0], collide=False, alpha=-1.0,
          decal=decal)


def picture(b: Area, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str,
            colour: str = "#ffffff", thick: float = 0.3, collide: bool = True, material: str = "") -> None:
    """A painted board whose back is on the plane through (x, z)."""
    collide = True
    ox, oz = OUT[facing]
    b.box([x + ox * thick / 2.0, y, z + oz * thick / 2.0], [w, h, thick], colour, r=[0.0, TURN[facing], 0.0],
          decal=decal, collide=collide, material=material)


def papered(part: Dict[str, Any]) -> Dict[str, Any]:
    """Print a part's decal over the whole of it, not only its front."""
    part["dw"] = 1
    return part


def tiled(b: Area, area: Rect, top: float, thick: float, colour: str, decal: str, size: float = 16.0,
          holes: Sequence[Rect] = (), **kw: Any) -> None:
    """A patterned floor: the pattern printed once to every ``size`` square."""
    for x0, x1, z0, z1 in carve(area, holes):
        nx = max(1, int(round((x1 - x0) / size)))
        nz = max(1, int(round((z1 - z0) / size)))
        for i in range(nx):
            for k in range(nz):
                papered(slab(b, (x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx,
                                 z0 + (z1 - z0) * k / nz, z0 + (z1 - z0) * (k + 1) / nz), top, thick, colour,
                             decal=decal, **kw))


# ======================================================== the lie of the land
ROAD = (-212.0, -180.0)            # the old highway, on its bank, right across the park
ROAD_Y = 6.0
EDGE = 268.0                       # where the badlands start, give or take a buttress


def gully_line(x: float) -> float:
    """Where the middle of the dry creek runs, across the park."""
    return 164.0 + 8.0 * math.sin(x / 58.0 + 0.6) + 4.0 * math.sin(x / 23.0)


def shape_land() -> Land:
    land = Land(HALF + 16.0)
    # the prairie: long low swells, and grass in patches of three colours
    for i in range(land.n):
        x = coarse(coarse(land.mid(i)))
        for k in range(land.n):
            z = coarse(land.mid(k))
            swell = math.sin(x / 41.0 + 1.1) * math.cos(z / 37.0 - 0.6) + 0.7 * math.sin((x + 1.3 * z) / 53.0)
            land.y[i][k] = 2.0 if swell > 0.55 else 0.0
            u, v = x, coarse(z)
            g = math.sin(u / 19.0 + 0.8 * math.sin(v / 27.0)) + math.cos(v / 17.0 + math.sin(u / 31.0))
            land.cover[i][k] = "grass1" if g > 0.75 else ("grass2" if g < -0.85 else "grass0")
    # the hills
    land.hill(-196.0, 226.0, 80.0, 50.0, 22.0, 0.42)                 # the chicken's
    land.hill(-20.0, 296.0, 150.0, 112.0, 34.0, 0.0, 0.85)           # the mystery hillside
    land.hill(-214.0, -70.0, 54.0, 18.0, 8.0, 0.25)
    land.hill(100.0, 116.0, 46.0, 34.0, 8.0, 0.3)                    # the mini-golf
    land.hill(-140.0, 96.0, 26.0, 18.0, 6.0, 0.3)
    land.hill(-262.0, 116.0, 30.0, 60.0, 10.0, 0.2)
    land.hill(262.0, -72.0, 40.0, 22.0, 12.0, 0.3)
    land.hill(60.0, -262.0, 52.0, 30.0, 8.0, 0.2)
    land.hill(-262.0, -252.0, 40.0, 34.0, 12.0, 0.2)
    land.hill(252.0, -250.0, 44.0, 36.0, 12.0, 0.2)
    # the butte: three storeys of it, sheer (its stairs are carpentry)
    for r, y in ((50.0, 8.0), (38.0, 16.0), (26.0, 24.0)):
        for i, k, x, z in land.each((184.0 - r, 184.0 + r, 220.0 - r, 220.0 + r)):
            wob = 3.0 * math.sin(3.0 * math.atan2(z - 220.0, x - 184.0) + r)
            if math.hypot(x - 184.0, (z - 220.0) * 1.15) < r + wob:
                land.y[i][k] = y
                land.cover[i][k] = "clay" if y < 20.0 else "grass1"
    # the gully, down in steps from both banks
    for i in range(land.n):
        x = math.floor(land.mid(i) / 16.0) * 16.0 + 8.0          # (its banks in lengths you can hold)
        mid, half = gully_line(x), 11.0 + 2.0 * math.sin(x / 34.0)
        for k in land.span(mid - half - 14.0, mid + half + 14.0):
            z = land.mid(k)
            d = abs(z - mid)
            floor = -10.0 if d < half else -10.0 + (d - half) * 1.1
            if floor < land.y[i][k]:
                land.y[i][k] = floor
                land.cover[i][k] = "sand" if floor < -9.0 else ("clay" if floor < -3.0 else "dirt")
    # tracks down into it, one way and another
    for points in (((-232.0, 124.0, 0.0), (-228.0, 158.0, -10.0)), ((-216.0, 196.0, 4.0), (-228.0, 164.0, -10.0)),
                   ((-86.0, 128.0, 0.0), (-68.0, 158.0, -10.0)), ((-92.0, 198.0, 2.0), (-76.0, 164.0, -10.0)),
                   ((52.0, 146.0, 0.0), (74.0, 172.0, -10.0)), ((96.0, 206.0, 0.0), (84.0, 174.0, -10.0)),
                   ((232.0, 124.0, 0.0), (240.0, 152.0, -10.0)), ((260.0, 190.0, 2.0), (244.0, 158.0, -10.0))):
        land.road(points, 10.0, "dirt")
    return land


_LAND: List[Land] = []


def land_top(x: float, z: float) -> float:
    """The height of the ground at a point, once it is laid."""
    return _LAND[-1].top(x, z)


def _lots(land: Land) -> None:
    """The level places the giants stand on, and the paths between them."""
    land.pad((-300.0, 300.0, ROAD[0], ROAD[1]), ROAD_Y, 12.0, "asphalt")
    land.pad((-64.0, 64.0, -176.0, -152.0), 2.0, 6.0, "lot")
    land.oval_pad(0.0, -100.0, 56.0, 52.0, 0.0, 8.0, "path")
    land.oval_pad(92.0, -100.0, 32.0, 32.0, 0.0, 8.0, "path")
    land.oval_pad(0.0, 24.0, 64.0, 64.0, 0.0, 10.0, "path")
    land.pad((-52.0, 48.0, 84.0, 140.0), 0.0, 6.0, "path")
    land.pad((-144.0, -80.0, -72.0, 64.0), 2.0, 6.0, "path")
    land.pad((64.0, 128.0, -36.0, 76.0), 0.0, 6.0, "path")
    land.pad((140.0, 268.0, -44.0, 44.0), 4.0, 10.0, "path")
    land.pad((-256.0, -172.0, -28.0, 56.0), 2.0, 8.0, "path")
    land.pad((-256.0, -176.0, 72.0, 128.0), 0.0, 6.0, "dirt")
    land.pad((-268.0, -96.0, -148.0, -84.0), 0.0, 8.0, "sand")
    # the pool, in two overlapping halves, with a step all round it
    for area, y in (((-236.0, -196.0, -112.0, -92.0), -2.0), ((-208.0, -168.0, -108.0, -88.0), -2.0),
                    ((-232.0, -196.0, -108.0, -96.0), -4.0), ((-208.0, -172.0, -104.0, -92.0), -4.0)):
        land.pad(area, y, 0.0, "tile")
    land.pad((-248.0, -166.0, 200.0, 248.0), 22.0, 4.0, "grass1")
    land.pad((68.0, 160.0, -176.0, -160.0), 2.0, 4.0, "path")
    land.pad((64.0, 80.0, 104.0, 136.0), 2.0, 2.0)
    land.pad((88.0, 108.0, 84.0, 100.0), 4.0, 2.0)
    land.pad((64.0, 88.0, 76.0, 104.0), 0.0, 0.0, "path")
    land.pad((108.0, 124.0, 88.0, 120.0), 6.0, 2.0)
    land.pad((84.0, 104.0, 104.0, 128.0), 8.0, 4.0)
    land.pad((124.0, 156.0, 96.0, 136.0), 2.0, 4.0)
    land.pad((132.0, 268.0, -148.0, -88.0), 2.0, 8.0, "path")
    land.pad((-48.0, 12.0, 216.0, 256.0), 14.0, 6.0, "dirt")
    land.pad((112.0, 192.0, -276.0, -222.0), 2.0, 8.0, "lot")
    land.pad((-44.0, 4.0, -276.0, -222.0), 2.0, 8.0, "path")
    land.pad((-236.0, -104.0, -272.0, -224.0), 2.0, 8.0, "dirt")
    # the paths
    land.trail([(0.0, -60.0), (0.0, -30.0)], 16.0, "path")
    land.trail([(-50.0, -112.0), (-100.0, -112.0)], 12.0, "path")
    land.trail([(-92.0, -110.0), (-88.0, -66.0)], 12.0, "path")
    land.trail([(-40.0, -70.0), (-84.0, -36.0)], 12.0, "path")
    land.trail([(-172.0, 14.0), (-140.0, 14.0)], 12.0, "path")
    land.trail([(-214.0, 56.0), (-214.0, 74.0)], 12.0, "path")
    land.trail([(-214.0, -92.0), (-190.0, -60.0), (-190.0, -26.0)], 12.0, "path")
    land.trail([(-172.0, 100.0), (-120.0, 118.0), (-84.0, 118.0), (-46.0, 110.0)], 12.0, "path")
    land.trail([(-128.0, 118.0), (-128.0, 134.0)], 12.0, "path")
    land.trail([(-58.0, 116.0), (-58.0, 134.0)], 12.0, "path")
    land.trail([(-58.0, 184.0), (-24.0, 192.0)], 12.0, "path")
    land.trail([(132.0, 116.0), (132.0, 138.0)], 12.0, "path")
    land.trail([(132.0, 188.0), (110.0, 206.0), (110.0, 222.0)], 12.0, "path")
    land.trail([(-112.0, 62.0), (-108.0, 112.0)], 12.0, "path")
    land.trail([(120.0, -96.0), (134.0, -100.0)], 12.0, "path")
    land.trail([(40.0, -66.0), (84.0, -34.0)], 12.0, "path")
    land.trail([(200.0, -90.0), (200.0, -42.0)], 12.0, "path")
    land.trail([(126.0, 0.0), (142.0, 0.0)], 14.0, "path")
    land.trail([(46.0, 112.0), (76.0, 104.0)], 12.0, "path")
    land.trail([(206.0, 42.0), (214.0, 90.0), (200.0, 128.0), (172.0, 134.0)], 12.0, "path")
    land.trail([(150.0, 112.0), (200.0, 110.0)], 12.0, "path")
    # up to the crooked house, and up the chicken's hill
    land.road([(-24.0, 190.0, 0.0), (-24.0, 220.0, 14.0)], 14.0, "path")
    land.road([(-126.0, 188.0, 2.0), (-134.0, 206.0, 4.0), (-128.0, 244.0, 14.0), (-160.0, 252.0, 21.0),
               (-172.0, 244.0, 22.0)], 11.0, "path")


# ---------------------------------------------------------------- the badlands
# the beds of the cliffs: (from, to, colour), the same all the way round
CLIFF = ((-4.0, 6.0, "#9c4238"), (6.0, 10.0, "#eeb67a"), (10.0, 20.0, "#c55f36"), (20.0, 23.0, "#f3cf9a"),
         (23.0, 34.0, "#b9553f"), (34.0, 38.0, "#eeb67a"), (38.0, 50.0, "#c86a4a"), (50.0, 54.0, "#f3cf9a"),
         (54.0, 66.0, "#a94a30"))


def _badlands(b: Area, land: Land) -> None:
    """The edge of the world: a wall of banded cliffs in ragged buttresses,
    sheer for well over a jump above whatever ground is at its foot and only
    stepping back higher up; and far behind it, the mesas."""
    rng = random.Random(0xB16)
    out = 304.0
    for side in ("z-", "z+", "x-", "x+"):
        along_x = side[0] == "z"
        sign = -1.0 if side[1] == "-" else 1.0
        at = -out if along_x else -EDGE + 4.0
        end = out if along_x else EDGE - 4.0
        spans: List[Tuple[float, float, float, float]] = []
        while at < end - 1e-6:
            wide = rng.choice((24.0, 28.0, 36.0, 44.0))
            hi = min(end, at + wide)
            if end - hi < 16.0:
                hi = end
            face = EDGE + rng.choice((-4.0, 0.0, 4.0, 4.0, 8.0))
            foot = max(land.top(u, sign * (face - d)) if along_x else land.top(sign * (face - d), u)
                       for u in (at + 2.0, (at + hi) / 2.0, hi - 2.0) for d in (2.0, 8.0, 14.0))
            top = max(foot + 16.0, rng.choice((23.0, 23.0, 34.0, 34.0, 38.0, 50.0)))
            if not along_x and at < ROAD[1] + 4.0 and hi > ROAD[0] - 4.0:
                face, top = EDGE + 2.0, 50.0          # (a flat rock face across the end of the road)
            spans.append((at, hi, face, top))
            at = hi
        for u0, u1, face, top in spans:
            foot = min(land.top(u, sign * (face - 2.0)) if along_x else land.top(sign * (face - 2.0), u)
                       for u in (u0 + 2.0, (u0 + u1) / 2.0, u1 - 2.0))
            sheer = max(foot, 0.0) + 15.0
            back = 0.0
            for y0, y1, colour in CLIFF:
                if y1 <= foot - 3.0:
                    continue
                if y0 >= top - 1e-6:
                    break
                if y0 > sheer:
                    back += rng.choice((0.0, 2.0, 3.0))
                lo, hi = sorted((sign * (face + back), sign * out))
                if hi - lo < 4.0:
                    break
                inset = min(3.0, back * 0.6)
                area = (u0 + inset, u1 - inset, lo, hi) if along_x else (lo, hi, u0 + inset, u1 - inset)
                slab(b, area, y1, y1 - y0, colour)
            # a cap of turf on whatever ended up on top
            cap = max(y1 for y0, y1, _c in CLIFF if y0 < top - 1e-6)
            lo, hi = sorted((sign * (face + back + 0.8), sign * (out - 1.0)))
            if hi - lo > 5.0:
                inset = min(3.0, back * 0.6) + 0.8
                area = (u0 + inset, u1 - inset, lo, hi) if along_x else (lo, hi, u0 + inset, u1 - inset)
                slab(b, area, cap + 0.7, 0.7, GRASS[rng.choice(("grass0", "grass1"))], studs=True)
    # nobody walks along the top of the world: glass to the sky, not there to be seen
    room_walls(b, (-out + 2.0, out - 2.0, -out + 2.0, out - 2.0), 2.0, 20.0, 150.0, "#ffffff", alpha=0.0)
    # the mesas on the horizon
    for k in range(15):
        a = 2.0 * math.pi * (k + 0.5 * rng.random()) / 15.0
        far = rng.uniform(400.0, 540.0)
        x, z = math.sin(a) * far, math.cos(a) * far
        w, d, h = rng.uniform(60.0, 124.0), rng.uniform(60.0, 124.0), rng.uniform(46.0, 104.0)
        if max(abs(x), abs(z)) < 390.0:                    # (well clear of the cliffs, at the corners too)
            x, z = (v * 390.0 / max(abs(x), abs(z)) for v in (x, z))
        y, n = -6.0, 5
        for j in range(n):
            f = (0.34, 0.12, 0.26, 0.08, 0.20)[j]
            shrink = (1.30, 1.10, 1.0, 1.04, 0.94)[j]
            b.box([x, y + h * f / 2.0, z], [w * shrink, h * f, d * shrink],
                  ("#a94a30", "#eeb67a", "#b9553f", "#f3cf9a", "#9c4238")[j], collide=False)
            y += h * f
    # and the prairie they stand on
    for area in carve((-900.0, 900.0, -900.0, 900.0), [(-out, out, -out, out)]):
        slab(b, area, -6.0, 2.0, GRASS["grass1"], collide=False, material="grass")


# ================================================================== fittings
def tilted(b: Area, x: float, y: float, z: float, size: Sequence[float], colour: str, yaw: float = 0.0,
           pitch: float = 0.0, roll: float = 0.0, t: str = "box", **kw: Any) -> None:
    """Something at an angle: to look at, never to bump into."""
    kw.setdefault("collide", False)
    b.add(t, [x, y, z], size, colour, r=[pitch, yaw, roll], **kw)


def stool(b: Area, x: float, y: float, z: float, seat: str = CHERRY) -> None:
    b.cyl([x, y + 1.1, z], [0.9, 2.2, 0.9], "#d8dde2", material="metal")
    b.cyl([x, y + 2.4, z], [2.6, 0.5, 2.6], seat)


def booth(b: Area, x: float, y: float, z: float, along: str = "x", seat: str = CHERRY, top: str = WHITE) -> None:
    """Two benches with a table between them, ``along`` the way it is walked into."""
    for s in (-1, 1):
        dx, dz = (3.9 * s, 0.0) if along == "z" else (0.0, 3.9 * s)
        ex, ez = (5.0 * s, 0.0) if along == "z" else (0.0, 5.0 * s)
        w, d = (2.2, 6.0) if along == "z" else (6.0, 2.2)
        b.box([x + dx, y + 1.1, z + dz], [w, 2.2, d], seat)
        w, d = (0.8, 6.0) if along == "z" else (6.0, 0.8)
        b.box([x + ex, y + 2.6, z + ez], [w, 5.2, d], CREAM)
    b.cyl([x, y + 1.2, z], [1.0, 2.4, 1.0], "#d8dde2", material="metal")
    w, d = (3.6, 5.6) if along == "z" else (5.6, 3.6)
    b.box([x, y + 2.65, z], [w, 0.5, d], top)
    b.box([x + 0.4, y + 3.3, z + 0.2], [0.6, 0.8, 0.6], CHERRY, collide=False)          # ketchup


def table(b: Area, x: float, y: float, z: float, colour: str = WOOD_LIGHT, along: str = "x") -> None:
    """A park table: the top, and a bench down each side."""
    w, d = (7.0, 3.0) if along == "x" else (3.0, 7.0)
    b.box([x, y + 2.9, z], [w, 0.5, d], colour, studs=True)
    b.box([x, y + 1.35, z], [w * 0.3 if along == "x" else 1.0, 2.7, 1.0 if along == "x" else d * 0.3], WOOD_DARK)
    for s in (-1, 1):
        px, pz = (0.0, 3.4 * s) if along == "x" else (3.4 * s, 0.0)
        w, d = (7.0, 1.5) if along == "x" else (1.5, 7.0)
        b.box([x + px, y + 0.8, z + pz], [w, 1.6, d], colour)


def parasol(b: Area, x: float, y: float, z: float, c1: str = CHERRY, c2: str = WHITE, h: float = 10.4,
            r: float = 5.0) -> None:
    """A square sunshade in two colours, on its pole."""
    b.cyl([x, y + h / 2.0, z], [0.6, h, 0.6], WHITE)
    for k, (f, c) in enumerate(((1.0, c1), (0.72, c2), (0.4, c1))):
        b.box([x, y + h + 0.35 + 0.7 * k, z], [2 * r * f, 0.7, 2 * r * f], c)


def lamp(b: Area, x: float, y: float, z: float, h: float = 13.0, colour: str = TURQ, light: str = LAMP) -> None:
    """The park's own lamp post: a globe in a collar, a ring of its colour."""
    b.box([x, y + 0.6, z], [2.6, 1.2, 2.6], CREAM)
    b.cyl([x, y + h / 2.0, z], [0.9, h, 0.9], colour)
    b.cyl([x, y + h + 0.3, z], [2.6, 0.6, 2.6], CREAM)
    b.sphere([x, y + h + 1.9, z], [2.9, 2.9, 2.9], light, material="neon")


def cactus(b: Area, x: float, y: float, z: float, s: float = 1.0, k: int = 0) -> None:
    """A saguaro with its arms up."""
    c = ("#4e9a4a", "#5fa850", "#438a4c")[k % 3]
    b.box([x, y + 5.0 * s, z], [2.0 * s, 10.0 * s, 2.0 * s], c, studs=True)
    for side, at, up in ((-1, 4.6, 4.2), (1, 3.2, 5.0)):
        b.box([x + side * 1.9 * s, y + at * s, z], [1.8 * s, 1.4 * s, 1.4 * s], c)
        b.box([x + side * 3.1 * s, y + (at + up / 2.0 - 0.7) * s, z], [1.4 * s, up * s, 1.4 * s], c, studs=True)
    b.box([x, y + 10.25 * s, z], [1.2 * s, 0.5 * s, 1.2 * s], ("#ff7aa8", "#ffd23a", "#ff8a4a")[k % 3])


def flowers(b: Area, area: Rect, y: float, rng: random.Random, n: int = 8, kerb_c: str = CREAM,
            soil: str = "#7d4a30") -> None:
    """A planted bed with a kerb round it."""
    x0, x1, z0, z1 = area
    room_walls(b, area, 0.8, y, y + 1.4, kerb_c)
    slab(b, (x0 + 0.8, x1 - 0.8, z0 + 0.8, z1 - 0.8), y + 1.0, 1.0, soil)
    for _ in range(n):
        x, z = rng.uniform(x0 + 1.6, x1 - 1.6), rng.uniform(z0 + 1.6, z1 - 1.6)
        h = rng.uniform(1.2, 2.4)
        b.box([x, y + 1.0 + h / 2.0, z], [0.35, h, 0.35], "#4e9a4a", collide=False)
        b.box([x, y + 1.2 + h, z], [1.3, 0.6, 1.3], rng.choice((CHERRY, GOLD, PINK, WHITE, "#ff8a3a")), collide=False)
        b.box([x, y + 1.6 + h, z], [0.6, 0.3, 0.6], GOLD if rng.random() < 0.6 else CHERRY, collide=False)


def neon(b: Area, x: float, y: float, z: float, text: str, size: float, colour: str, facing: str = "z-",
         mode: str = "", back: str = "", w: float = 0.0, h: float = 0.0, posts: float = 0.0, **kw: Any) -> None:
    """A line of neon lettering (drawn by its rig), and the board behind it
    when it has one: ``w`` by ``h``, solid, on two ``posts`` that long."""
    ox, oz = OUT[facing]
    if back:
        size3 = [w, h, 0.8] if oz else [0.8, h, w]
        b.box([x - ox * 0.6, y, z - oz * 0.6], size3, back)
        rim = 0.6
        for s in (-1, 1):
            b.box([x - ox * 0.45, y + s * (h / 2.0 + rim / 2.0), z - oz * 0.45],
                  [w + 2 * rim, rim, 1.3] if oz else [1.3, rim, w + 2 * rim], kw.get("rim", CREAM))
            u = s * (w / 2.0 + rim / 2.0)
            b.box([x - ox * 0.45 + (u if oz else 0.0), y, z - oz * 0.45 + (0.0 if oz else u)],
                  [rim, h, 1.3] if oz else [1.3, h, rim], kw.get("rim", CREAM))
        if posts:
            for s in (-1, 1):
                u = s * w * 0.36
                b.box([x - ox * 1.3 + (u if oz else 0.0), y - h / 2.0 - posts / 2.0 + 0.5 * h, z - oz * 1.3 + (0.0 if oz else u)],
                      [1.2, posts + h, 0.6] if oz else [0.6, posts + h, 1.2], STEEL_DARK, material="metal")
    b.rig("bigthings_neon", x, y, z, TURN[facing], text=text, size=size, colour=colour, mode=mode,
          **{k: v for k, v in kw.items() if k != "rim"})


# ======================================================= the Teapot Cafe
POT = (0.0, -100.0)
POT_F = (2.4, 18.4, 34.4)          # the diner, the gallery, the roof deck
CUP = (92.0, -100.0)


def _teapot(b: Area) -> None:
    """The World's Largest Teapot, and the safe room: a diner round the belly
    with a gallery of portholes over it, a deck round the lid, and stairs up
    the spout to a lookout over the World's Largest Teacup."""
    cx, cz = POT
    f0, f1, f2 = POT_F
    # the saucer it stands on
    dish = Sculpt(2.0, 1.0)
    dish.turned(cx, cz, 0.0, 1.0, lambda y: 50.0, lambda x, y, z: CHERRY if math.hypot(x - cx, z - cz) > 47.0 else WHITE)
    dish.turned(cx, cz, 1.0, 2.0, lambda y: 45.0, lambda x, y, z: WHITE if math.hypot(x - cx, z - cz) > 41.0 else CREAM)
    dish.build(b)

    pot = Sculpt()
    line = curve([(2.0, 28.4), (6.0, 32.6), (10.0, 35.6), (16.0, 37.4), (20.0, 37.6), (26.0, 35.8), (30.0, 33.4),
                  (34.0, 30.6)])

    def out(y: float) -> float:
        # (courses in pairs, so the bricks are chunky and the belly smooth)
        return line(math.floor((y - 2.0) / 4.0) * 4.0 + 4.0)

    def enamel(x: float, y: float, z: float) -> str:
        if math.hypot(x - cx, z - cz) < out(y) - 2.0:
            return CREAM
        return WHITE if y > 30.0 or y < 6.0 else TURQ
    pot.turned(cx, cz, 2.0, 34.0, out, enamel, wall=3.6, near=2)
    # the rim round the roof deck, and the lid: a round house over the stairs
    pot.turned(cx, cz, 34.0, 38.0, lambda y: 31.6, CHERRY, wall=2.0)
    lid = curve([(34.0, 19.0), (44.0, 19.0), (47.0, 17.4), (50.0, 13.6), (53.0, 7.0)])
    pot.turned(cx, cz, 34.0, 54.0, lid, lambda x, y, z: CREAM if y < 36.0 or 42.0 < y < 44.0 else TURQ, wall=2.4)
    pot.turned(cx, cz, 54.0, 58.0, lambda y: 3.4, WHITE)
    pot.ball(cx, 62.0, cz, 5.6, 5.4, 5.6, CHERRY)
    # the handle, clear over the side door
    pot.tube([(cx - 34.0, 31.0, cz, 4.0), (cx - 46.0, 34.5, cz, 4.0), (cx - 56.0, 31.0, cz, 4.0),
              (cx - 60.0, 24.0, cz, 4.0), (cx - 56.0, 18.0, cz, 4.0), (cx - 46.0, 16.4, cz, 4.0),
              (cx - 36.0, 18.0, cz, 4.0)], lambda x, y, z: CHERRY)
    # the spout: a stair runs up the top of it, between its own two sides
    pot.tube([(cx + 32.0, 11.0, cz, 9.6), (cx + 42.0, 15.4, cz, 8.4), (cx + 52.0, 20.8, cz, 7.6),
              (cx + 62.0, 26.4, cz, 7.2), (cx + 71.0, 30.4, cz, 7.2)],
             lambda x, y, z: TURQ if x < cx + 66.0 else CHERRY)

    def stairwell(x: float, y: float, z: float) -> Optional[str]:
        floor = 18.0 + max(0.0, min(14.0, (x - cx - 42.0) * 0.5))
        return "" if y > floor - 1.0 and abs(z - cz) < 4.0 else None
    pot.form(cx + 36.0, cx + 80.0, 16.0, 46.0, cz - 5.0, cz + 5.0, stairwell)
    # rooms: the hollow of the belly out through the wall at the spout's foot
    pot.dig(cx + 28.0, cx + 38.0, 18.0, 28.0, cz - 4.0, cz + 4.0)
    pot.form(cx - 34.0, cx + 34.0, 2.0, 34.0, cz - 34.0, cz + 34.0,
             lambda x, y, z: "" if math.hypot(x - cx, z - cz) < out(y) - 5.0 else None)
    # the doors, each in a porch of its own
    for x0, x1, z0, z1, along in ((-6.0, 6.0, cz + 22.0, cz + 42.0, "z"), (-4.0, 4.0, cz - 42.0, cz - 22.0, "z"),
                                  (-42.0, -22.0, cz - 4.0, cz + 4.0, "x")):
        if along == "z":
            pot.form(x0 - 2.0, x1 + 2.0, 2.0, 14.0, z0, z1,
                     lambda x, y, z: CHERRY if math.hypot(x - cx, z - cz) > out(y) - 4.6 else None)
            pot.dig(x0, x1, 2.0, 12.0, z0, z1)
        else:
            pot.form(x0, x1, 2.0, 14.0, z0 - 2.0, z1 + 2.0,
                     lambda x, y, z: CHERRY if math.hypot(x - cx, z - cz) > out(y) - 4.6 else None)
            pot.dig(x0, x1, 2.0, 12.0, z0, z1)
    for z0 in (cz + 14.0, cz - 22.0):
        pot.dig(-4.0, 4.0, 34.0, 44.0, z0, z0 + 8.0)
    # the portholes: a ring of them round the gallery to shoot from
    ports = [math.radians(a) for a in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5)]
    for a in ports:
        px, pz = cx + math.sin(a) * out(24.0), cz + math.cos(a) * out(24.0)
        pot.form(px - 7.0, px + 7.0, 20.0, 30.0, pz - 7.0, pz + 7.0,
                 lambda x, y, z: "" if math.hypot((x - px) * math.cos(a) - (z - pz) * math.sin(a), y - 25.0) < 4.2
                 else None)
    for a in (math.radians(48.0), math.radians(132.0), math.radians(228.0), math.radians(312.0)):
        px, pz = cx + math.sin(a) * out(9.0), cz + math.cos(a) * out(9.0)
        pot.form(px - 8.0, px + 8.0, 4.0, 14.0, pz - 8.0, pz + 8.0,
                 lambda x, y, z: "" if math.hypot((x - px) * math.cos(a) - (z - pz) * math.sin(a), y - 9.0) < 4.4
                 else None)
        b.sphere([px - math.sin(a) * 1.4, 9.0, pz - math.cos(a) * 1.4], [8.6, 9.0, 8.6], "#bfe9ee", material="glass",
                 alpha=0.34)
    pot.build(b)
    # polka dots, as big as cartwheels, baked on
    for y, n, d, skip in ((17.0, 16, 7.6, (0.0, 90.0, 180.0, 270.0)), (31.6, 8, 4.8, (270.0,))):
        for k in range(n):
            deg = 360.0 * k / n
            if any(abs((deg - s + 180.0) % 360.0 - 180.0) < 9.0 for s in skip):
                continue
            a = math.radians(deg)
            r = out(y) - 0.4
            tilted(b, cx + math.sin(a) * r, y, cz + math.cos(a) * r, [d, 3.4, d], WHITE if y < 30.0 else CHERRY,
                   yaw=a, pitch=math.pi / 2.0, t="cyl")

    # floors: checks in the diner, boards in the gallery, cork on the deck
    hole = (cx - 12.0, cx + 12.0, cz - 11.0, cz + 11.0)
    decked(b, discs(cx, cz, 27.0), [], f0, 0.4, "#f7efe2")
    for i in range(-6, 6):
        for k in range(-6, 6):
            x, z = cx + (i + 0.5) * 4.0, cz + (k + 0.5) * 4.0
            if (i + k) % 2 and 13.0 < max(abs(x - cx) + 1.0, abs(z - cz) + 2.0) and math.hypot(x - cx, z - cz) < 25.0:
                slab(b, (x - 2.0, x + 2.0, z - 2.0, z + 2.0), f0 + 0.06, 0.1, TURQ, collide=False)
    decked(b, discs(cx, cz, 31.6), [hole], f1, 1.2, "#c98f55", studs=True)
    decked(b, discs(cx, cz, 29.0), [hole], f2, 1.2, "#e9c08a", studs=True)
    spiral(b, cx, cz, f0, f2, "#e9d9c2", CHERRY, rail=CHERRY, core=CREAM, start=0)
    steps(b, "x", cx + 42.0, cx + 70.0, cz - 4.0, cz + 4.0, f1, f1 + 14.0, CREAM, thick=1.6)
    _teapot_inside(b)


def _teapot_inside(b: Area) -> None:
    """The diner, the gallery and the deck, fitted out."""
    cx, cz = POT
    f0, f1, f2 = POT_F
    # the counter, with the kitchen behind it on the spout's side
    b.box([20.0, f0 + 1.7, cz], [2.6, 3.4, 26.0], TURQ)
    b.box([20.0, f0 + 3.6, cz], [3.4, 0.4, 26.8], WHITE)
    for k in range(4):
        b.box([18.65, f0 + 0.8 + 0.8 * k, cz], [0.1, 0.24, 25.0], "#d8dde2", material="metal", collide=False)
    for k in range(5):
        stool(b, 16.2, f0, cz - 10.4 + 5.2 * k)
    b.box([28.4, f0 + 1.7, cz - 5.0], [2.8, 3.4, 13.0], "#d8dde2", material="metal")                # the range
    for k in range(3):
        b.cyl([28.4, f0 + 3.5, cz - 9.4 + 4.2 * k], [2.2, 0.2, 2.2], "#ff7a2a", material="neon", collide=False)
        b.cyl([28.4, f0 + 4.4, cz - 9.4 + 4.2 * k], [2.0, 1.6, 2.0], ("#d8dde2", CHERRY, "#d8dde2")[k], material="metal")
    b.box([28.2, f0 + 4.4, cz + 8.0], [3.6, 8.8, 7.0], CREAM)                                         # the fridge
    b.box([26.3, f0 + 5.2, cz + 10.4], [0.4, 3.6, 0.5], "#d8dde2", material="metal", collide=False)
    b.box([20.0, f0 + 5.0, cz + 9.6], [2.6, 2.4, 4.4], "#bfe9ee", material="glass", alpha=0.4)        # the pies
    for k in range(3):
        b.cyl([20.0, f0 + 4.3, cz + 8.2 + 1.5 * k], [1.3, 0.6, 1.3], ("#c8742c", CHERRY, GOLD)[k], collide=False)
    b.box([20.0, f0 + 5.0, cz - 9.6], [1.8, 2.4, 2.4], CHERRY, material="metal")                      # the till
    # booths by the windows, the jukebox, the menu over the counter
    booth(b, -20.4, f0, cz + 14.6, "x")
    booth(b, -20.4, f0, cz - 14.6, "x")
    b.rig("bigthings_jukebox", 17.4, f0, cz + 20.4, math.radians(218.0))
    b.box([17.4, f0 + 2.6, cz + 20.4], [3.2, 5.2, 3.2], CHERRY, alpha=0.0)
    supply_ammo(b, -13.8, f0, cz - 21.0, "z+")
    supply_med(b, 14.6, f0, cz - 21.6, "z+")
    # the light: a ring of tube under the gallery, a globe over each booth
    under = f1 - 1.2
    for x, z, w, d in ((0.0, cz + 18.0, 26.0, 1.4), (0.0, cz - 18.0, 26.0, 1.4), (-18.0, cz, 1.4, 26.0),
                       (24.0, cz, 1.4, 26.0)):
        b.box([x, under - 0.15, z], [w, 0.5, d], ("#ff9ac0", "#ff9ac0", "#8ff0ea", LAMP)[int(x > 1) * 3 + int(x < -1) * 2],
              material="neon", collide=False)
    for z in (cz + 14.6, cz - 14.6):
        b.box([-20.4, under - 1.9, z], [0.2, 3.8, 0.2], INK, collide=False)
        b.sphere([-20.4, under - 4.6, z], [2.6, 2.2, 2.6], LAMP, material="neon", collide=False)
    picture(b, 0.0, f0 + 9.4, cz + 11.0, 15.4, 6.4, sign_decal("TODAY: TEA. TOMORROW: MORE TEA", "#23403f", "#fff0d8", 2.4), "z+",
            collide=False)
    picture(b, 0.0, f0 + 9.4, cz - 11.0, 15.4, 6.4, sign_decal("WELCOME TO THE WORLD'S LARGEST TEAPOT", CHERRY, WHITE, 2.4),
            "z-", collide=False)
    # over the doors, outside
    neon(b, 0.0, 17.6, cz + 38.6, "TEAPOT CAFE", 3.6, "#ff5a7a", "z+", "sign", "#23403f", 34.0, 6.4)
    neon(b, 0.0, 17.6, cz - 38.6, "TEAPOT CAFE", 3.6, "#ff5a7a", "z-", "sign", "#23403f", 34.0, 6.4)

    # the gallery: tea chests to shoot over, cots, the World's Largest Tea Bag
    for x, z, w, h in ((-19.0, cz + 23.0, 4.6, 3.2), (-23.4, cz + 19.0, 4.0, 3.2), (21.0, cz + 22.6, 5.0, 3.2),
                       (-20.0, cz - 23.6, 5.0, 3.2), (22.0, cz - 21.6, 4.6, 3.2)):
        b.box([x, f1 + h / 2.0, z], [w, h, w], WOOD_LIGHT, studs=True,
              decal=sign_decal("TEA", "#c98f55", "#5a2f1c", 1.4))
        for s in (-1, 1):
            b.box([x + s * (w / 2.0 + 0.05), f1 + h / 2.0, z], [0.14, h, 0.5], "#5a2f1c", collide=False)
    for z in (cz - 6.0, cz + 6.0):
        b.box([-27.4, f1 + 0.9, z], [4.0, 1.8, 8.0], "#e8e0d0")
        b.box([-27.4, f1 + 2.0, z - 0.8], [4.1, 0.5, 6.0], (CHERRY, TURQ)[z > cz])
        b.box([-27.4, f1 + 2.1, z + 3.0], [3.2, 0.6, 1.6], WHITE)
    b.box([0.0, f1 + 8.0, cz - 21.0], [9.0, 8.0, 2.6], "#d9b98a")
    b.box([0.0, f1 + 12.4, cz - 21.0], [7.0, 0.9, 2.4], "#c9a06a")
    b.box([0.0, f1 + 14.0, cz - 21.0], [0.3, 2.6, 0.3], WHITE, collide=False)
    b.box([5.6, f1 + 8.4, cz - 19.4], [3.0, 3.0, 0.2], CHERRY, collide=False)
    tilted(b, 4.2, f1 + 11.4, cz - 19.6, [0.2, 5.6, 0.2], WHITE, roll=-0.5)
    supply_ammo(b, 0.0, f1, cz + 27.4, "z-")
    for x, z in ((14.0, cz + 26.0), (-14.0, cz - 26.0), (14.0, cz - 26.0), (-14.0, cz + 26.0)):
        b.box([x, f2 - 1.35, z], [6.0, 0.4, 1.4], LAMP, material="neon", collide=False)

    # the deck: sugar lumps to crouch behind, a telescope, sunshades
    for x, z in ((-22.0, cz + 15.0), (-15.0, cz + 22.6), (15.0, cz + 22.6), (22.0, cz + 15.0), (-22.0, cz - 15.0),
                 (22.0, cz - 15.0), (-15.0, cz - 22.6), (15.0, cz - 22.6)):
        b.box([x, f2 + 1.5, z], [3.0, 3.0, 3.0], WHITE, studs=True)
    parasol(b, -25.0, f2, cz, TURQ, WHITE, 9.6, 3.4)
    b.cyl([0.0, f2 + 1.9, cz + 27.0], [0.7, 3.8, 0.7], "#d8dde2", material="metal")
    tilted(b, 0.0, f2 + 4.4, cz + 27.4, [1.2, 5.0, 1.2], GOLD, pitch=1.32, t="cyl", material="metal")
    # the spout's lookout
    b.box([78.6, 34.0, cz], [1.2, 3.2, 8.0], CHERRY)
    for z in (cz - 4.6, cz + 4.6):
        b.box([73.6, 34.0, z], [8.8, 3.2, 1.2], CHERRY)
    # and where everybody deploys
    pads = [(-6.6, 22.0), (0.0, 17.6), (6.6, 22.0), (-14.8, 4.4), (-14.8, -4.4), (-22.0, 3.6), (-22.0, -3.6),
            (-6.6, -21.4), (0.0, -16.4), (6.6, -21.4), (-26.4, 0.0), (10.8, 15.4), (0.0, 23.4), (0.0, -22.4),
            (8.6, -15.4), (-7.4, 14.6)]
    for k, (x, dz) in enumerate(pads):
        b.safe_spawn(x, f0, cz + dz, math.atan2(x, dz))
        if k < 10:
            slab(b, (x - 2.2, x + 2.2, cz + dz - 2.2, cz + dz + 2.2), f0 + 0.14, 0.1, (CHERRY, GOLD)[k % 2],
                 collide=False)


def _teacup(b: Area) -> None:
    """The World's Largest Teacup, always being filled: a teaspoon to walk
    up, sugar lumps to stand on and the tea only up to the knee."""
    cx, cz = CUP
    dish = Sculpt(2.0, 1.0)
    dish.turned(cx, cz, 0.0, 1.0, lambda y: 28.0, lambda x, y, z: CHERRY if math.hypot(x - cx, z - cz) > 25.4 else WHITE)
    dish.build(b)
    cup = Sculpt()
    side = curve([(1.0, 12.0), (5.0, 16.0), (11.0, 18.6), (15.0, 19.4)])

    def glaze(x: float, y: float, z: float) -> str:
        if math.hypot(x - cx, z - cz) < side(y) - 2.2:
            return CREAM
        return CHERRY if y > 12.0 else WHITE
    cup.turned(cx, cz, 0.0, 14.0, lambda y: side(math.floor(y / 4.0) * 4.0 + 2.0), glaze, wall=3.0)
    cup.turned(cx, cz, 0.0, 8.0, lambda y: 15.0, "#7a3f22")
    cup.tube([(cx, 11.0, cz - 19.0, 2.2), (cx, 11.0, cz - 26.0, 2.2), (cx, 5.0, cz - 26.0, 2.2),
              (cx, 4.0, cz - 17.0, 2.2)], lambda x, y, z: CHERRY)
    cup.build(b)
    decked(b, discs(cx, cz, 15.0), [], 8.4, 0.4, "#8a4a26")
    for r in discs(cx, cz, 16.4):
        slab(b, r, 10.6, 0.5, "#b8622a", collide=False, material="glass", alpha=0.62)
    for x, z, s in ((cx - 7.0, cz + 5.0, 5.0), (cx + 6.0, cz - 6.0, 5.0), (cx + 8.0, cz + 6.0, 4.0)):
        b.box([x, 8.4 + s * 0.46, z], [s, s * 0.92, s], WHITE, studs=True)
    # the teaspoon: its handle is the way up, its bowl rests on the rim
    steps(b, "z", cz + 46.0, cz + 20.0, cx - 4.0, cx + 4.0, 0.0, 14.0, "#cfd6dc", thick=1.4, material="metal")
    slab(b, (cx - 4.0, cx + 4.0, cz + 15.6, cz + 20.0), 14.0, 1.4, "#cfd6dc", material="metal")
    steps(b, "z", cz + 15.6, cz + 9.6, cx - 4.0, cx + 4.0, 14.0, 8.4, "#cfd6dc", base=8.0, rise=1.4, material="metal")
    for z in (cz + 24.0, cz + 33.0):
        y = 14.0 - (z - cz - 20.0) / 26.0 * 14.0
        b.box([cx, y / 2.0 - 0.9, z], [2.0, y - 1.8, 2.0], WHITE)
    b.rig("bigthings_pour", 80.0, 27.0, cz, 0.0, to_p=[cx, 10.4, cz])


# ============================================ the World's Largest Stump
STUMP = (0.0, 24.0)
STUMP_Y = 3.0


def _stump(b: Area) -> None:
    """The killing ground: a slab of the biggest tree there ever was, its
    rings going back to before the flood.  The Lumberjack is still at it."""
    cx, cz = STUMP
    decked(b, discs(cx, cz, 60.0, 0.0, 4.0), [], 1.5, 1.5, "#6d4128", studs=True)
    for r in discs(cx, cz, 56.0, 0.0, 4.0):
        slab(b, r, STUMP_Y, STUMP_Y - 1.5, "#efc483")
    # the bark: a ragged rim, never too high to step over
    n = 44
    for k in range(n):
        a = 2.0 * math.pi * k / n
        if k % 11 == 0:
            continue
        r = 56.0 + (0.8 if k % 2 else 0.0)
        x = cx + round(math.sin(a) * r / 2.0) * 2.0
        z = cz + round(math.cos(a) * r / 2.0) * 2.0
        b.box([x, 1.5 + (1.9 + 0.35 * (k % 3)) / 2.0, z], [6.0, 1.9 + 0.35 * (k % 3), 6.0],
              ("#7d4c2e", "#6d4128", "#87542f")[k % 3], studs=True)
    # the rings, painted a quarter at a time and turned round the middle
    for q in range(4):
        yaw = q * math.pi / 2.0
        c, sn = math.cos(yaw), math.sin(yaw)
        for u in range(2):
            for v in range(2):
                dx, dz = 28.0 * (u + 0.5), 28.0 * (v + 0.5)
                sticker(b, cx + dx * c + dz * sn, STUMP_Y, cz - dx * sn + dz * c, 28.0, 28.0,
                        "bt_rings%d%d" % (u, v), yaw)


# ======================================================== the Lumberjack
JACK = (0.0, 110.0)
SHIRT = "#d42a34"
JEANS = "#3568b8"
JEANS_LIGHT = "#6f9adb"
SKIN_C = "#f3b78c"
CHEST_Y = 57.4


def _plaid(b: Area, x0: float, x1: float, y0: float, y1: float, at: float, facing: str,
           skip: Sequence[Rect] = ()) -> None:
    """Buffalo check, painted on a wall of the shirt a square at a time."""
    ox, oz = OUT[facing]
    nx, ny = max(1, int(round((x1 - x0) / 9.0))), max(1, int(round((y1 - y0) / 9.5)))
    for i in range(nx):
        for j in range(ny):
            w, h = (x1 - x0) / nx, (y1 - y0) / ny
            u, y = x0 + w * (i + 0.5), y0 + h * (j + 0.5)
            if any(r[0] < u + w / 2.0 - 0.1 and r[1] > u - w / 2.0 + 0.1 and r[2] < y + h / 2.0 - 0.1
                   and r[3] > y - h / 2.0 + 0.1 for r in skip):
                continue
            p = [u, y, at + oz * 0.08] if oz else [at + ox * 0.08, y, u]
            b.box(p, [w, h, 0.04], "#ffffff", r=[0.0, TURN[facing], 0.0], collide=False, alpha=-1.0, decal="bt_plaid")


def _jack(b: Area) -> None:
    """The World's Largest Lumberjack, facing his stump: the ticket office in
    his left boot, the stair in his right leg, the works of his voice in his
    chest -- and out of his sleeve, the palm of his hand.  His head, his axe
    arm and his string are rigs."""
    # the boots: rounded toes, thick soles
    for side in (-1, 1):
        boot = Sculpt()
        mid = 18.0 * side

        def leather(x: float, y: float, z: float, mid: float = mid) -> Optional[str]:
            w = 16.0 if y < 4.0 else 15.0
            front = 84.0 + (0.0 if y < 6.0 else (y - 5.0) * 1.1)
            u = abs(x - mid) / w
            if z < 98.0:
                if u ** 2.6 + max(0.0, (98.0 - z) / (98.0 - front)) ** 2.6 > 1.0:
                    return None
            elif u > 1.0 or z > 125.0:
                return None
            if y < 2.0:
                return "#3a2a24"
            if y < 4.0:
                return CREAM
            return "#c8742c" if y < 12.0 else "#a85c22"
        boot.form(mid - 18.0, mid + 18.0, 0.0, 16.0, 82.0, 126.0, leather)
        boot.dig(mid - 12.0, mid + 12.0, 1.0, 16.0, 98.0, 120.0)
        # the way in, through the toe
        door = (10.0, 18.0) if side > 0 else (-22.0, -14.0)
        boot.dig(door[0], door[1], 1.0, 12.0, 80.0, 98.0)
        # and out at the side, over the welt
        out = (28.0, 40.0) if side > 0 else (-40.0, -28.0)
        boot.dig(out[0], out[1], 1.0, 12.0, 105.0, 113.0)
        boot.build(b)
        # yellow laces up the instep
        for k in range(3):
            b.box([mid + (6.0 if side > 0 else 7.0), 9.4 + k * 2.2, 88.6 + k * 2.4], [8.0, 0.9, 0.8], GOLD)
    # the legs: the west one is solid from the office up, the east one a shaft
    for x0, x1 in ((-32.0, -4.0), (4.0, 32.0)):
        room_walls(b, (x0, x1, 96.0, 122.0), 2.0, 16.0, 48.0, JEANS)
        b.box([(x0 + x1) / 2.0, 17.6, 109.0], [29.2, 3.2, 27.2], JEANS_LIGHT) if x0 < 0 else room_walls(
            b, (x0 - 0.6, x1 + 0.6, 95.4, 122.6), 0.6, 16.0, 19.2, JEANS_LIGHT)
        # the side seams, stitched in gold
        for sx in (x0 - 0.05, x1 + 0.05):
            b.box([sx, 33.6, 109.0], [0.3, 28.8, 0.8], GOLD)
    slab(b, (-30.0, -6.0, 98.0, 120.0), 16.0, 2.0, WOOD)
    shaft = (6.0, 30.0, 98.0, 120.0)
    # the hips and the belt
    decked(b, [(-34.0, 34.0, 95.0, 123.0)], [shaft], 57.0, 9.0, JEANS)
    room_walls(b, (-34.8, 34.8, 94.2, 123.8), 0.8, 50.4, 55.8, "#2c2028")
    b.box([0.0, 53.1, 93.9], [15.0, 8.0, 0.7], GOLD, material="metal")
    b.box([0.0, 53.1, 93.5], [10.0, 4.4, 0.3], "#2c2028")
    slab(b, (6.0, 30.0, 98.0, 120.0), 1.4, 0.4, "#c9a06a")
    slab(b, (10.0, 18.0, 84.0, 98.0), 1.4, 0.4, "#c9a06a")
    slab(b, (-30.0, -6.0, 98.0, 120.0), 1.4, 0.4, "#c9a06a")
    slab(b, (-22.0, -14.0, 84.0, 98.0), 1.4, 0.4, "#c9a06a")
    slab(b, (30.0, 33.6, 105.0, 113.0), 1.4, 0.4, "#c9a06a")
    slab(b, (-33.6, -30.0, 105.0, 113.0), 1.4, 0.4, "#c9a06a")
    spiral(b, 18.0, 109.0, 1.4, CHEST_Y, "#d9a566", "#b9793f", start=1, core="#e8c79a", nose=GOLD)
    # the chest: a hall with windows in the shirt
    f = CHEST_Y
    body = (-36.0, 36.0, 94.0, 124.0)
    decked(b, [(-34.0, 34.0, 96.0, 122.0)], [shaft], f, 0.4, "#b9793f", studs=True)
    windows = [(-27.0, -18.0, f + 3.0, f + 9.4), (-9.0, 0.0, f + 3.0, f + 9.4)]
    holed_wall(b, "x", 95.0, 2.0, -36.0, 36.0, 57.0, 90.0, SHIRT, holes=windows)
    holed_wall(b, "x", 123.0, 2.0, -36.0, 36.0, 57.0, 90.0, SHIRT, holes=[(-8.0, 0.0, 50.0, f + 10.4)])
    holed_wall(b, "z", -35.0, 2.0, 96.0, 122.0, 57.0, 90.0, SHIRT, holes=[(97.0, 105.0, 50.0, f + 11.0)])
    holed_wall(b, "z", 35.0, 2.0, 96.0, 122.0, 57.0, 90.0, SHIRT)
    slab(b, body, 91.4, 1.4, SHIRT)
    slab(b, (-31.0, 31.0, 97.0, 121.0), 95.0, 3.6, SHIRT)
    slab(b, (-13.0, 13.0, 99.0, 119.0), 98.0, 3.0, SKIN_C)
    row = [(-27.0, -18.0, 57.0, 66.5), (-9.0, 0.0, 57.0, 66.5)]
    _plaid(b, -36.0, 36.0, 57.0, 90.0, 94.0, "z-", row)
    _plaid(b, -36.0, 36.0, 57.0, 90.0, 124.0, "z+", [(-9.0, 0.5, 56.0, 68.0), (-37.0, -18.0, 56.0, 75.0),
                                                     (-37.0, -27.0, 74.0, 84.0)])
    _plaid(b, 94.0, 124.0, 57.0, 90.0, 36.0, "x+")
    _plaid(b, 104.0, 124.0, 57.0, 90.0, -36.0, "x-")
    # braces over his shoulders, buttons down the front
    for x in (-23.0, 23.0):
        for z in (93.7, 124.3):
            b.box([x, 74.2 if x > 0 or z > 100.0 else 79.0, z], [5.0, 34.4 if x > 0 or z > 100.0 else 24.8, 0.6], GOLD)
        b.box([x, 91.7, 109.0], [5.0, 0.6, 31.2], GOLD)
    for y in (71.0, 79.0, 87.0):
        b.cyl([9.0, y, 93.8], [4.4, 0.5, 4.4], CREAM, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the left arm: down from the shoulder, and held out level over the stump
    b.box([-45.0, 81.0, 113.0], [18.0, 22.0, 18.0], SHIRT)
    b.box([-45.0, 59.0, 113.0], [16.0, 22.0, 16.0], SHIRT)
    b.box([-45.0, 93.0, 113.0], [14.0, 2.0, 14.0], SHIRT)
    _plaid(b, 104.0, 122.0, 70.0, 92.0, -54.0, "x-")
    _plaid(b, -54.0, -36.0, 70.0, 92.0, 104.0, "z-")
    _plaid(b, -54.0, -36.0, 70.0, 92.0, 122.0, "z+")
    arm = (-53.0, -37.0, 62.0, 105.0)
    b.box([-45.0, 52.4, 83.5], [16.0, 10.0, 43.0], SHIRT)
    b.box([-45.0, 52.4, 113.0], [16.0, 10.0, 16.0], SHIRT)
    for x in (-52.4, -37.6):
        b.box([x, f + 1.8, 79.5 if x > -40.0 else 83.5], [1.2, 3.6, 35.0 if x > -40.0 else 43.0], SHIRT)
    _plaid(b, 62.0, 121.0, 47.4, 57.4, -53.0, "x-")
    _plaid(b, 62.0, 105.0, 47.4, 57.4, -37.0, "x+")
    room_walls(b, (-55.0, -35.0, 56.0, 62.0), 2.0, 46.6, f, "#f2e4d0", sides=("x-", "x+"))
    slab(b, (-53.0, -37.0, 56.0, 62.0), f, 10.0, "#f2e4d0")
    # the hand, palm up: the fingers are the parapet
    slab(b, (-60.0, -30.0, 30.0, 56.0), f, 5.0, SKIN_C, studs=True)
    slab(b, (-58.0, -32.0, 32.0, 58.0), f - 5.0, 3.0, SKIN_C)
    for k in range(4):
        x = -56.4 + k * 7.6
        b.box([x, f + 1.6, 31.6], [6.2, 3.2, 3.2], SKIN_C)
        b.box([x, f + 4.6, 32.6], [5.6, 2.8, 3.2], SKIN_C)
        b.box([x, f + 7.0, 34.2], [5.0, 2.0, 3.2], SKIN_C)
    b.box([-28.6, f - 1.0, 46.0], [3.0, 5.0, 8.0], SKIN_C)
    b.box([-28.2, f + 4.0, 42.6], [3.0, 5.0, 6.0], SKIN_C)
    for x in (-59.4, -30.6):
        b.box([x, f + 1.8, 44.8], [1.2, 3.6, 22.4], SKIN_C)
    for x in (-56.6, -33.4):                                   # (and the heel of it, either side of the cuff)
        b.box([x, f + 1.8, 55.4], [6.0, 3.6, 1.2], SKIN_C)
    # his right shoulder; the rest of that arm is a rig, and swings an axe
    b.box([45.0, 83.0, 112.0], [18.0, 17.0, 18.0], SHIRT)
    b.box([45.0, 92.4, 112.0], [14.0, 1.8, 14.0], SHIRT)
    _plaid(b, 36.0, 54.0, 74.5, 91.5, 103.0, "z-")
    _plaid(b, 36.0, 54.0, 74.5, 91.5, 121.0, "z+")
    _plaid(b, 103.0, 121.0, 74.5, 91.5, 54.0, "x+")


def _jack_inside(b: Area) -> None:
    """The ticket office in one boot, the foot of the stair in the other, and
    the works in the chest: the heart, and the voice."""
    f = CHEST_Y
    # the ticket office
    y = 1.4
    b.box([-18.0, y + 1.8, 112.6], [15.0, 3.6, 2.4], TURQ)
    b.box([-18.0, y + 3.8, 112.6], [16.0, 0.4, 3.2], CREAM)
    for x in (-25.0, -11.0):
        b.box([x, y + 7.0, 112.6], [0.8, 6.0, 0.8], CREAM)
    b.box([-18.0, y + 11.0, 112.6], [16.0, 2.8, 1.0], CHERRY, decal=sign_decal("TICKETS (SOLD OUT SINCE 1974)", CHERRY, CREAM, 5.7),
          r=[0.0, math.pi, 0.0])
    for k in range(5):
        b.box([-23.4 + 2.7 * k, y + 7.0, 112.6], [0.24, 5.6, 0.24], GOLD, material="metal", collide=False)
    b.box([-9.4, y + 1.6, 103.4], [2.6, 3.2, 2.6], WOOD)                       # the guest book, on its stand
    b.box([-9.4, y + 3.5, 103.4], [3.0, 0.5, 2.2], WHITE, collide=False)
    picture(b, -6.0, y + 7.0, 103.4, 7.0, 5.0,
            sign_decal("GUEST BOOK: 'ate the snack bar. five stars.' -- 'BRAAAINS' -- 'too big.' -- 'where is the exit'", CREAM, INK, 1.4),
            "x-", collide=False)
    picture(b, -30.0, y + 7.6, 102.0, 5.0, 7.4, "bt_map", "x+", collide=False)
    for k, c in enumerate((CHERRY, GOLD, TURQ, PINK)):                          # the postcard rack
        b.box([-29.4, y + 1.6 + 1.7 * k, 116.4], [0.8, 1.3, 4.6], c)
    b.box([-29.6, y + 4.4, 116.4], [0.4, 8.6, 5.4], WOOD_DARK)
    strip_light(b, -18.0, 109.0, 14.0, 14.0, "x", LAMP)
    supply_ammo(b, -13.0, y, 117.6, "z-")
    # the foot of the stair
    picture(b, 30.0, y + 7.2, 109.0, 8.0, 5.0, sign_decal("TO THE HAND: 56 STEPS. HOLD THE RAIL.", GOLD, INK, 1.6), "x-",
            collide=False)
    for h in (14.0, 30.0, 46.0):
        for z in (98.0, 120.0):
            s = 1.0 if z < 109.0 else -1.0
            b.box([18.0, h, z + 0.15 * s], [6.0, 0.6, 0.4], LAMP, material="neon", collide=False)
    # the chest: lamps, the heart on its chains, the voice against the back
    for x in (-30.4, 32.0):
        for z in (99.0, 119.0):
            b.box([x + (0.0 if x < 0 else 1.5) - (3.0 if x < 0 else 0.0) + 0.0, f + 12.0, z], [0.9, 9.0, 1.2], LAMP,
                  material="neon", collide=False)
    for x in (-33.4, 33.4):
        for z in (106.0, 112.0) if x < 0 else (100.0, 109.0, 118.0):
            b.box([x, 73.7, z], [1.2, 32.6, 1.4], WOOD_LIGHT)
        b.box([x - 0.1 * x / abs(x), 76.0, 109.0], [1.0, 1.4, 25.6], WOOD)
    for z, xs in ((96.6, (-31.0, -15.0, 4.0, 14.0, 24.0)), (121.4, (-15.4, 4.0, 14.0, 24.0))):
        for x in xs:
            b.box([x, 73.7, z], [1.4, 32.6, 1.2], WOOD_LIGHT)
        b.box([0.0, 76.0, z + (0.1 if z < 109.0 else -0.1)], [65.0, 1.4, 1.0], WOOD)
        tilted(b, 9.0, 67.0, z + (0.3 if z < 109.0 else -0.3), [1.0, 19.0, 0.6], WOOD, roll=0.5)
        tilted(b, 19.0, 84.0, z + (0.3 if z < 109.0 else -0.3), [1.0, 15.0, 0.6], WOOD, roll=-0.6)
    for x in (-22.0, 0.0, 22.0):
        b.box([x, 88.8, 109.0], [1.8, 2.4, 25.6], WOOD)
    picture(b, 0.0, f + 14.4, 121.9, 7.0, 7.0, sign_decal("YOU ARE NOW INSIDE THE LUMBERJACK. PLEASE WIPE YOUR FEET", CREAM, CHERRY, 1.0), "z-", CREAM)
    b.rig("bigthings_heart", -14.0, f + 17.0, 107.0, top=90.0)
    b.box([-25.0, f + 5.4, 120.2], [16.0, 10.8, 3.6], "#3a3240")
    b.box([-25.0, f + 11.1, 120.2], [17.0, 0.6, 4.2], GOLD, material="metal")
    picture(b, -25.0, f + 1.9, 118.4, 14.0, 2.6, sign_decal("THE VOICE  (DO NOT FEED)", "#3a3240", GOLD, 5.4), "z-", collide=False)
    b.rig("bigthings_reels", -25.0, f + 7.0, 118.3)
    # the horn, up to the neck
    for k, (y0, w) in enumerate(((11.4, 3.0), (15.0, 4.0), (18.6, 5.6), (22.2, 8.0), (25.8, 11.0))):
        b.box([-25.0 + 1.6 * k, f + y0 + 1.8, 119.6 - 1.2 * k], [w, 3.6, w * 0.7], GOLD, material="metal", collide=k < 1)
    supply_med(b, 0.6, f, 98.0, "z+")
    b.box([-29.0, f + 1.0, 98.4], [6.0, 2.0, 2.6], WOOD_LIGHT, studs=True)       # a box to shoot from, at the window
    b.box([-13.6, f + 1.0, 97.6], [5.0, 2.0, 2.0], WOOD_LIGHT, studs=True)
    barrel_spot(b, -4.0, f, 114.0)


def _scaffold(b: Area) -> None:
    """The restorers' scaffolding up the Lumberjack's back, abandoned with
    half the plaid still to do: the other way up to the chest."""
    f = CHEST_Y
    rise = f / 5.0
    plank, pole = "#d9a866", "#8d8a96"
    lanes = ((126.0, 132.4), (132.4, 138.8))
    for k in range(5):
        lo, hi = lanes[k % 2]
        a, c = (-36.0, -8.0) if k % 2 == 0 else (-8.0, -36.0)
        steps(b, "x", a, c, lo, hi, rise * k, rise * (k + 1), plank, thick=0.9, nose=GOLD if k % 2 else CREAM)
        x0, x1 = (-8.0, 0.0) if k % 2 == 0 else (-44.0, -36.0)
        z0 = 124.0 if k == 4 else 126.0
        slab(b, (x0, x1, z0, 138.8), rise * (k + 1), 0.9, WOOD_LIGHT, studs=True)
        # rails on the open sides of the landing, and stepped down the flight
        y = rise * (k + 1)
        b.box([(x0 + x1) / 2.0, y + 1.5, 138.5], [8.0, 0.5, 0.5], pole, material="metal")
        b.box([(x0 + x1) / 2.0, y + 2.9, 138.5], [8.0, 0.5, 0.5], pole, material="metal")
        ox = x1 - 0.25 if k % 2 == 0 else x0 + 0.25
        if k < 4:
            for h in (1.5, 2.9):
                b.box([(x0 + x1) / 2.0, y + h, 126.2], [8.0, 0.5, 0.4], pole, material="metal")
        if k % 2 == 0:
            for q in range(4):
                u = a + (c - a) * (q + 0.5) / 4.0
                b.box([u, rise * k + rise * (q + 1) / 4.0 + 2.6, 126.2], [7.0, 0.5, 0.4], pole, material="metal")
        for h in (1.5, 2.9):
            b.box([ox, y + h, 132.0], [0.5, 0.5, 12.6], pole, material="metal")
        if k % 2:
            for q in range(4):
                u = a + (c - a) * (q + 0.5) / 4.0
                b.box([u, rise * k + rise * (q + 1) / 4.0 + 2.6, 138.5], [7.0, 0.5, 0.5], pole, material="metal")
    # the poles
    for x in (-44.0, -36.0, -22.0, -8.0, 0.0):
        for z in (125.7, 139.0):
            top = f + (6.6 if x > -10.0 else -6.0)
            b.cyl([x, top / 2.0, z], [0.7, top, 0.7], pole, material="metal")
    for k in range(5):
        y0 = 2.0 + 11.0 * k
        for x0, s in ((-36.0, 1.0), (-22.0, -1.0)):
            tilted(b, x0 + 7.0, y0 + 5.0, 139.5, [0.45, 17.4, 0.45], pole, roll=s * 0.95, t="cyl", material="metal")
    # the paint: pots, the last roller-stroke of plaid, the notice
    for x, z, c in ((-41.6, 128.0, CHERRY), (-39.0, 127.6, INK), (-41.0, 130.0, GOLD)):
        b.cyl([x, rise * 4 + 0.9, z], [2.0, 1.8, 2.0], "#d8dde2", material="metal")
        b.cyl([x, rise * 4 + 1.85, z], [1.8, 0.1, 1.8], c, collide=False)
    b.box([-22.0, 6.0, 139.6], [20.0, 7.0, 0.6], GOLD, decal=sign_decal("UNDER RESTORATION SINCE 1974. PARDON OUR DUST.", GOLD, INK, 2.8))


def _string(b: Area) -> None:
    """The string in the Lumberjack's back, and where you stand to pull it."""
    b.cyl([20.0, 0.4, 131.0], [13.0, 0.8, 13.0], CHERRY)
    b.cyl([20.0, 0.5, 131.0], [10.0, 0.9, 10.0], CREAM)
    b.box([20.0, 72.0, 124.4], [5.0, 5.0, 0.8], GOLD, material="metal")
    b.box([20.0, 72.0, 124.9], [2.4, 2.4, 0.4], INK, collide=False)
    b.rig("bigthings_string", 20.0, 70.0, 126.6, foot=6.2)
    b.box([28.6, 4.0, 133.4], [0.8, 8.0, 0.8], WOOD_DARK)
    wall_sign(b, 28.6, 9.2, 133.4, 9.0, 4.6, sign_decal("PULL MY STRING! (STAND WELL BACK)", CHERRY, CREAM, 2.0), "z+", CHERRY)
    b.set_lure(20.0, 0.9, 131.0, "the Lumberjack's string", "Pull the string", "ll_bigthings_howdy", (0.0, 3.0, 24.0))


# ======================================================== the Shoe House
SHOE_X = -112.0
SHOE_F = (4.0, 18.0, 32.0)
GRAPE = "#8a4fd0"
GRAPE_DARK = "#6b35ae"


def _shoe(b: Area) -> None:
    """The World's Largest Shoe: a high-top somebody lives in.  Three floors
    in the ankle, a stair of laces up the tongue from the toe to the collar,
    and, at the heel, the box it came in -- with the way down inside."""
    cx, g = SHOE_X, 2.0
    f1, f2, f3 = SHOE_F

    def half(z: float, w: float, heel: float, toe: float) -> float:
        """Half the shoe's width at ``z``: square in the middle, round at both ends."""
        if z < heel + 12.0:
            return w * max(0.0, 1.0 - ((heel + 12.0 - z) / 12.0) ** 3.0) ** (1.0 / 3.0)
        if z > toe - 20.0:
            return w * max(0.0, 1.0 - ((z - toe + 20.0) / 20.0) ** 2.6) ** (1.0 / 2.6)
        return w

    def top(z: float) -> float:
        """How high the shoe is at ``z``: the collar, the laces, the toe."""
        if z < 22.0:
            return 36.0
        if z < 50.0:
            return 2.0 * math.floor((34.0 - (z - 22.0) * 0.857) / 2.0 + 0.5)
        return 10.0
    shoe = Sculpt()

    def upper(x: float, y: float, z: float) -> Optional[str]:
        w = half(z, 16.0, -8.0, 56.0)
        u = abs(x - cx)
        if u > w or y > top(z):
            return None
        shell = u > w - 2.0 or y > top(z) - 2.0 or z < -4.0 or (z > 52.0)
        if z < 22.0:
            shell = u > w - 2.0 or z < -5.0 or (z > 20.0 and y > f1)
        if not shell:
            return None
        if y < 6.0:
            return WHITE if y < 4.0 else CHERRY
        if z > 44.0 and y < 12.0:
            return WHITE                                    # the rubber toe
        if z >= 22.0 and u < 6.0:
            return GRAPE_DARK                               # the tongue, under the laces
        if (y > 34.0 and z < 22.0) or (z < -5.0 and y > 26.0 and u < 4.0):
            return GOLD                                     # the collar, and the loop to pull it on by
        if u > w - 2.0 and 8.0 < y < 26.0 and z > 16.0 and int((z - 0.6 * y) // 4.0) in (2, 4):
            return WHITE                                    # two stripes, for speed
        return GRAPE
    shoe.form(cx - 18.0, cx + 18.0, g, 38.0, -10.0, 58.0, upper)
    # the sole stands proud all round
    shoe.form(cx - 20.0, cx + 20.0, g, 6.0, -10.0, 60.0,
              lambda x, y, z: (WHITE if y < 4.0 else CHERRY) if half(z, 18.0, -10.0, 59.0) - 2.6 < abs(x - cx)
              <= half(z, 18.0, -10.0, 59.0) else None)
    # doors: the side that looks on the stump, and the heel
    shoe.dig(cx + 12.0, cx + 22.0, g, 14.0, 6.0, 14.0)
    shoe.dig(cx - 4.0, cx + 4.0, g, 14.0, -12.0, -2.0)
    # windows: the ankle's, floor by floor, and the way out of the collar
    for y in (f2 + 4.0, ):
        for z in (-2.0, 8.0):
            shoe.dig(cx + 12.0, cx + 18.0, y, y + 6.0, z, z + 6.0)
        shoe.dig(cx - 18.0, cx - 12.0, y, y + 6.0, 4.0, 10.0)
        shoe.dig(cx - 4.0, cx + 4.0, y, y + 6.0, -10.0, -4.0)
    for z in (18.0, 28.0):
        shoe.dig(cx + 12.0, cx + 18.0, f1 + 4.0, f1 + 10.0, z, z + 6.0)
    shoe.dig(cx - 4.0, cx + 4.0, f3, 38.0, 18.0, 24.0)
    shoe.dig(cx - 20.0, cx - 12.0, f3, 38.0, 4.0, 12.0)              # (to the string bridge)
    shoe.build(b)
    # floors, and the two flights
    decked(b, [(cx - 14.0, cx + 14.0, -5.0, 44.0)], [], f1, 0.4, "#e9c08a", studs=True)
    slab(b, (cx + 14.0, cx + 18.6, 6.0, 14.0), f1, 1.4, "#e9c08a")
    slab(b, (cx - 4.0, cx + 4.0, -11.0, -5.0), f1, 1.4, "#e9c08a")
    slab(b, (cx + 18.6, cx + 21.0, 5.0, 15.0), 3.0, 1.0, CREAM)
    up1, up2 = (cx - 14.0, cx - 7.6), (cx - 7.6, cx - 1.2)
    decked(b, [(cx - 14.0, cx + 14.0, -5.0, 27.6)], [(up1[0], up1[1], -4.0, 14.6)], f2, 1.2, "#d9a566", studs=True)
    decked(b, [(cx - 14.0, cx + 14.0, -5.0, 20.0)], [(up2[0], up2[1], 4.6, 20.0)], f3, 1.2, "#e9c08a", studs=True)
    steps(b, "z", 24.0, -4.0, up1[0], up1[1], f1, f2, WOOD_LIGHT, thick=1.4, nose=GOLD)
    steps(b, "z", -4.0, 20.0, up2[0], up2[1], f2, f3, WOOD_LIGHT, thick=1.4, nose=GOLD)
    slab(b, (cx - 4.0, cx + 4.0, 20.0, 22.0), f3, 1.2, "#e9c08a", studs=True)
    b.box([up2[1] + 0.3, f3 + 1.4, 12.3], [0.6, 2.8, 15.4], WHITE)
    b.box([(up2[0] + up2[1]) / 2.0, f3 + 1.4, 4.3], [6.4, 2.8, 0.6], WHITE)
    # the laces: gold rungs across the tongue, and the bow on the toe
    for k, z in enumerate((25.0, 29.0, 33.0, 37.0, 41.0)):
        y = top(z)
        for s in (-1, 1):
            b.cyl([cx + s * 8.6, y + 0.1, z], [2.2, 0.5, 2.2], "#d8dde2", material="metal", collide=False)
            b.box([cx + s * 7.0, y + 0.3, z], [5.0, 0.6, 1.3], GOLD, collide=False)
        b.box([cx, y + 0.3, z], [9.0, 0.6, 1.3], GOLD, collide=False)
    # window frames and boxes, an awning over the door, the number on it
    for wx, y, z0, z1 in ((cx + 16.0, f2 + 4.0, -2.0, 4.0), (cx + 16.0, f2 + 4.0, 8.0, 14.0), (cx - 16.0, f2 + 4.0, 4.0, 10.0),
                          (cx + 16.0, f1 + 4.0, 18.0, 24.0), (cx + 16.0, f1 + 4.0, 28.0, 34.0)):
        o = 0.3 if wx > cx else -0.3
        zm = (z0 + z1) / 2.0
        b.box([wx + o, y + 6.4, zm], [0.9, 0.8, z1 - z0 + 1.6], WHITE)
        b.box([wx + 2.4 * o, y - 0.6, zm], [2.0, 1.2, z1 - z0 + 1.6], WHITE)
        for z in (z0 - 0.4, z1 + 0.4):
            b.box([wx + o, y + 3.0, z], [0.9, 6.0, 0.8], WHITE)
        for k in range(3):
            b.box([wx + 2.4 * o, y + 0.5, zm - 2.0 + 2.0 * k], [1.1, 1.2, 1.1], (CHERRY, GOLD, PINK)[k])
    for k in range(4):
        b.box([cx + 17.6 + 1.4 * k, 15.6 - 0.7 * k, 10.0], [1.4, 0.7, 10.4], (CHERRY, WHITE)[k % 2])
    b.box([cx + 24.0, 4.4, 2.0], [0.8, 4.8, 0.8], WOOD_DARK)
    b.box([cx + 24.0, 7.6, 2.0], [3.4, 2.2, 2.0], GOLD, decal=sign_decal("NO. 1066", GOLD, INK, 1.6))
    # the bow at the top of the laces, its ends down the sides
    for s in (-1, 1):
        b.box([cx + s * 9.4, 35.0, 24.2], [7.0, 1.4, 4.4], GOLD)
        b.box([cx + s * 14.0, 34.6, 25.0], [3.0, 1.4, 5.0], GOLD)
        b.box([cx + s * 16.7, 29.0, 25.0], [0.8, 12.0, 1.6], GOLD)
    # the badge on the ankle
    picture(b, cx + 16.0, 27.4, 17.6, 6.6, 6.6, "bt_star", "x+", GRAPE, 0.2)
    # the toe's step, and the chimney
    slab(b, (cx - 6.0, cx + 6.0, 58.0, 61.0), 4.0, 2.0, WHITE, studs=True)
    b.box([cx + 11.4, f3 + 7.0, -2.6], [4.0, 14.0, 4.0], "#b8553a", studs=True)
    b.box([cx + 11.4, f3 + 14.5, -2.6], [5.0, 1.0, 5.0], CREAM)
    b.rig("bigthings_smoke", cx + 11.4, f3 + 15.0, -2.6)
    _shoe_inside(b)
    _shoebox(b)


def _shoe_inside(b: Area) -> None:
    cx = SHOE_X
    f1, f2, f3 = SHOE_F
    # the parlour in the toe: a sofa like a tongue, a rug, the range
    b.box([cx + 5.0, f1 + 1.3, 40.6], [10.0, 2.6, 3.4], CHERRY, studs=True)
    b.box([cx + 5.0, f1 + 3.6, 42.6], [10.0, 4.6, 1.2], CHERRY)
    slab(b, (cx - 1.0, cx + 11.0, 26.0, 37.0), f1 + 0.08, 0.1, TURQ, collide=False)
    slab(b, (cx + 0.4, cx + 9.6, 27.4, 35.6), f1 + 0.14, 0.1, CREAM, collide=False)
    b.box([cx + 4.6, f1 + 1.1, 31.4], [5.0, 2.2, 3.0], WOOD_LIGHT)
    b.box([cx + 12.2, f1 + 1.8, 0.4], [3.4, 3.6, 8.0], WHITE)
    b.box([cx + 12.0, f1 + 3.7, 0.4], [3.8, 0.4, 8.4], "#d8dde2", material="metal")
    for z in (-1.8, 2.2):
        b.cyl([cx + 12.0, f1 + 4.0, z], [2.2, 0.3, 2.2], "#ff7a2a", material="neon", collide=False)
    b.cyl([cx + 12.0, f1 + 5.0, -1.8], [2.6, 2.0, 2.6], TURQ, material="metal")
    b.box([cx - 2.4, f1 + 1.5, -1.0], [3.0, 3.0, 5.0], WOOD_LIGHT, studs=True)
    picture(b, cx + 14.0, f1 + 7.6, 1.0, 6.0, 4.0, sign_decal("HOME SWEET SOLE", CREAM, CHERRY, 1.5), "x-", collide=False)
    supply_med(b, cx + 9.0, f1, 23.0, "z-")
    under = f2 - 1.2
    strip_light(b, cx + 4.0, 10.0, under, 16.0, "z", LAMP)
    # the children's room: eight in a bed
    b.box([cx + 6.4, f2 + 1.1, 20.4], [13.0, 2.2, 7.0], WOOD)
    b.box([cx + 6.4, f2 + 2.5, 19.8], [12.6, 0.8, 5.8], TURQ)
    for k in range(4):
        b.box([cx + 1.8 + 3.1 * k, f2 + 2.7, 23.2], [2.4, 0.8, 1.4], WHITE)
    b.box([cx + 6.4, f2 + 3.0, 24.4], [13.0, 6.0, 0.8], WOOD)
    b.box([cx - 11.6, f2 + 2.0, 21.6], [4.0, 4.0, 4.0], GOLD, studs=True, decal=sign_decal("A", GOLD, CHERRY, 1.0))
    b.box([cx - 11.0, f2 + 5.4, 21.8], [2.8, 2.8, 2.8], TURQ, decal=sign_decal("B", TURQ, WHITE, 1.0))
    strip_light(b, cx + 5.0, 8.0, f3 - 1.2, 14.0, "z", "#ff9ac0")
    supply_ammo(b, cx + 9.0, f2, -1.6, "z+")
    # the deck in the collar: washing on a line (a rig), a tub, a deckchair
    b.cyl([cx + 6.0, f3 + 1.2, 15.0], [5.6, 2.4, 5.6], "#d8dde2", material="metal")
    b.cyl([cx + 6.0, f3 + 2.3, 15.0], [4.8, 0.3, 4.8], "#9fe4ea", collide=False)
    b.box([cx - 11.0, f3 + 1.0, 16.0], [5.0, 2.0, 3.0], WOOD_LIGHT, studs=True)
    for z in (-1.0, 14.0):
        b.box([cx + 13.6 if z > 0 else cx + 6.0, f3 + 4.4, z], [0.5, 8.8, 0.5], WHITE)
    b.rig("bigthings_washing", cx + 6.0, f3 + 8.4, -1.0, to_p=[cx + 13.6, f3 + 8.4, 14.0])


def _shoebox(b: Area) -> None:
    """The box the shoe came in, on its side at the heel; the stair down to
    THE THING? goes from the far end of the tissue paper."""
    cx, g = SHOE_X, 2.0
    card, card_dark = "#d9a45f", "#b9813f"
    x0, x1, z0, z1 = cx - 9.0, cx + 9.0, -66.0, -11.0
    room_walls(b, (x0, x1, z0, z1), 1.2, g, 15.0, card,
               doors={"z+": [(cx - 4.0, cx + 4.0, 12.4)], "x+": [(-21.4, -13.0, 12.4)], "x-": [(-21.4, -13.0, 12.4)]})
    # the lid, not quite square on
    slab(b, (x0 - 1.4, x1 + 1.4, z0 + 1.6, z1 + 3.0), 17.2, 2.2, CHERRY)
    slab(b, (x0 + 3.0, x1 - 3.0, z0 + 6.0, z1 - 2.0), 17.5, 0.3, CREAM, collide=False)
    for z in (-54.0, -38.0, -22.0):
        b.box([x1 + 1.2, 13.6, z], [0.7, 5.0, 11.0], CHERRY)
        b.box([x0 - 1.2, 13.6, z], [0.7, 5.0, 11.0], CHERRY)
    picture(b, cx, 9.0, z0, 14.0, 9.0, sign_decal("WORLD'S LARGEST SHOE. SIZE 1,066. PURPLE. ONE (1) ONLY.", CREAM, INK, 1.55), "z-",
            CREAM, collide=False)
    picture(b, x1, 8.6, -42.0, 26.0, 7.0, sign_decal("THE THING?  THIS WAY DOWN", GOLD, INK, 3.7), "x+", GOLD, collide=False)
    picture(b, x0, 8.6, -42.0, 26.0, 7.0, sign_decal("THE THING?  THIS WAY DOWN", GOLD, INK, 3.7), "x-", GOLD, collide=False)
    # tissue paper round the top of the stair
    slab(b, (x0 + 1.2, x1 - 1.2, -22.0, z1), g + 0.3, 0.3, WHITE)
    for s in (-1, 1):
        b.box([cx + s * 5.9, g + 1.5, -42.0], [3.2, 3.0, 40.0], WHITE)
        for k in range(5):
            tilted(b, cx + s * 5.2, g + 3.4, -58.0 + 8.0 * k, [3.4, 0.3, 6.0], CREAM, yaw=0.3 * (k % 3 - 1), roll=s * 0.35)
    strip_light(b, cx, -40.0, 15.0, 36.0, "z", "#ffd23a")
    steps(b, "z", -22.0, -62.0, cx - 4.3, cx + 4.3, g, UNDER, "#c98f55", base=UNDER - 0.4, nose=GOLD)


# ==================================================== the Upright Piano
KEYS_Y = 14.4
PIANO_TOP = 39.2
WALNUT = "#a9592c"
WALNUT_DARK = "#74381c"
WALNUT_LIGHT = "#c97a3e"


def _piano(b: Area) -> None:
    """The World's Largest Upright, its keyboard a gallery along the east of
    the stump; hammers the height of a door inside it, a metronome on top."""
    x0, x1, z0, z1 = 86.0, 108.0, -28.0, 76.0
    k = KEYS_Y
    top = PIANO_TOP
    # the case: side cheeks, the front with its two doors, the back with two
    doors = [(-20.0, -12.0), (58.0, 66.0)]
    holed_wall(b, "z", x0 + 1.0, 2.0, z0, z1, 0.0, top - 1.2, WALNUT, holes=[(a, c, k - 0.4, k + 10.0) for a, c in doors])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0, z1, 0.0, top - 1.2, WALNUT,
               holes=[(-12.0, -4.0, -1.0, 10.0), (50.0, 58.0, -1.0, 10.0), (14.0, 34.0, k + 4.0, k + 11.0),
                      (-22.0, -14.0, k + 4.0, k + 11.0), (60.0, 68.0, k + 4.0, k + 11.0)])
    for z in (z0 + 1.0, z1 - 1.0):
        holed_wall(b, "x", z, 2.0, x0 + 2.0, x1 - 2.0, 0.0, top - 1.2, WALNUT)
    # plinth, cornice and corner posts in the dark wood
    for z in (z0 - 0.5, z1 + 0.5):
        b.box([97.0, 20.0, z], [23.0, 38.4, 1.0], WALNUT_DARK)
        b.box([97.0, 21.0, z + (0.3 if z > 0 else -0.3)], [15.0, 26.0, 1.0], WALNUT_LIGHT)
    # the lid
    decked(b, [(x0 - 1.6, x1 + 1.6, z0 - 1.6, z1 + 1.6)], [(88.0, 95.4, 26.0, 45.0)], top, 1.2, WALNUT_DARK, studs=True)
    b.box([95.7, top + 1.4, 36.0], [0.6, 2.8, 18.6], GOLD)
    b.box([91.4, top + 1.4, 45.3], [7.8, 2.8, 0.6], GOLD)
    for z in (z0 - 1.0, z1 + 1.0):
        b.box([97.0, top + 1.3, z], [25.2, 2.6, 1.2], WALNUT_LIGHT)
    for a, c in ((-28.4, 1.6), (10.4, 76.4)):                  # (a gap where the dinosaur has it)
        b.box([x1 + 1.0, top + 1.3, (a + c) / 2.0], [1.2, 2.6, c - a], WALNUT_LIGHT)
    for a, c in ((-27.4, 4.0), (12.0, 36.0), (44.0, 75.4)):
        b.box([x0 - 1.0, top + 1.3, (a + c) / 2.0], [1.2, 2.6, c - a], WALNUT_LIGHT)
    # the key bed on its two legs
    slab(b, (69.0, x0, z0, z1), k - 2.0, 2.2, WALNUT_DARK)
    for z in (z0 + 3.0, z1 - 3.0):
        b.box([72.6, 5.1, z], [4.0, 10.2, 4.0], WALNUT)
        b.box([72.6, 1.0, z], [6.0, 2.0, 6.0], WALNUT_DARK)
        b.box([72.6, 9.4, z], [5.4, 1.6, 5.4], WALNUT_LIGHT)
        b.box([77.4, k + 0.6, z + (-1.2 if z < 0 else 1.2)], [17.0, 5.6, 3.4], WALNUT)
    # the keys themselves: ivories to run along, the blacks half a step up
    n = 24
    lo, wide = z0 + 3.6, (z1 - z0 - 7.2) / n
    for i in range(n):
        a = lo + wide * i
        slab(b, (68.0, x0, a + 0.1, a + wide - 0.1), k, 2.0, WHITE)
        if i % 7 in (0, 1, 3, 4, 5) and i < n - 1:
            zz = a + wide
            if any(c + 1.5 > zz - 1.2 and d - 1.5 < zz + 1.2 for c, d in doors):
                continue
            slab(b, (77.0, x0, zz - 1.2, zz + 1.2), k + 1.5, 1.5, INK)
    b.rig("bigthings_keys", 68.0, k, lo, 0.0, n=n, wide=round(wide, 3), x1=x0)
    # the desk: a tune to play by, either side of the roll in its window
    b.box([x0 - 0.6, k + 14.6, 24.0], [1.2, 1.0, 72.0], WALNUT_LIGHT)
    for z, d in ((6.0, "bt_music0"), (42.0, "bt_music1")):
        picture(b, x0, k + 20.4, z, 16.0, 10.6, d, "x-", WHITE, 0.6, collide=False)
    b.box([x0 - 0.3, k + 20.0, 24.0], [0.6, 11.4, 16.0], INK)
    b.rig("bigthings_roll", x0 - 0.8, k + 20.0, 24.0, -math.pi / 2.0)
    picture(b, x0, k + 7.6, 24.0, 40.0, 6.0, sign_decal("BIGGS & SONS  -  UPRIGHT, GRAND", WALNUT_DARK, GOLD, 6.6), "x-", WALNUT_DARK, 0.5,
            collide=False)
    # the pedals, big as rowing boats
    for z in (17.0, 24.0, 31.0):
        b.box([80.0, 1.7, z], [11.0, 1.0, 4.0], GOLD, material="metal")
        b.box([74.0, 1.7, z], [2.4, 1.0, 5.0], GOLD, material="metal")
    b.box([85.6, 5.4, 24.0], [0.8, 10.8, 44.0], WALNUT_LIGHT)
    # the way up at this end: a pile of music
    books = (("SCALES", CHERRY), ("MORE SCALES", TURQ), ("BIG BAND", GOLD), ("CHOPSTICKS (GIANT)", "#8a4fd0"),
             ("MUSIC FOR LARGE HANDS", PINK), ("KEYS: A HISTORY", "#3f8f5a"), ("DUETS FOR GIANTS", CHERRY), ("ENCORE", TURQ))
    y, thick = 0.0, KEYS_Y / 8.0
    for i in range(8):
        title, c = books[i]
        far = 82.0 + (7 - i) * 3.4
        slab(b, (68.6, 85.6, 77.7, far), y + thick, thick - 0.4, c)
        slab(b, (69.0, 85.0, 78.0, far - 0.4), y + 0.4, 0.4, CREAM)
        picture(b, 77.0, y + 0.4 + (thick - 0.4) / 2.0, far, 11.0, 1.1, sign_decal(title, c, CREAM, 10.0), "z+", c, 0.12, collide=False)
        y += thick
    _piano_inside(b)
    _piano_top(b)


def _piano_inside(b: Area) -> None:
    """Behind the front: the strings and their frame below, the hammers on
    the floor above, and the stairs from one to the next to the lid."""
    x0, x1, z0, z1 = 88.0, 106.0, -26.0, 74.0
    k, top = KEYS_Y, PIANO_TOP
    slab(b, (x0, x1, z0, z1), 0.4, 0.4, "#d9a566", studs=True)
    up1 = (98.8, 106.0)                      # against the back
    up2 = (88.0, 95.2)
    # the floors, with the wells for the flights
    decked(b, [(x0, x1, z0, z1)], [(up1[0], up1[1], 4.0, 22.0)], k, 1.2, "#c98f55", studs=True)
    for a, c in ((-12.0, -4.0), (50.0, 58.0)):
        slab(b, (x1, x1 + 2.0, a, c), 0.4, 0.4, "#d9a566")
    steps(b, "z", -4.0, 24.0, up1[0], up1[1], 0.4, k, WOOD_LIGHT, thick=1.4, nose=GOLD)
    # from the hammers to the landing, and back along the front to the lid
    y2 = k + 13.0
    steps(b, "z", 26.0, 52.0, up1[0], up1[1], k, y2, WOOD_LIGHT, thick=1.4, nose=GOLD)
    slab(b, (x0, x1, 52.0, 60.0), y2, 1.4, "#c98f55", studs=True)
    steps(b, "z", 52.0, 26.0, up2[0], up2[1], y2, top, WOOD_LIGHT, thick=1.4, nose=GOLD)
    # the iron frame, gold, and the strings: down one side, clear of the walk
    for z in (-24.4, 34.0, 72.4):
        b.box([89.0, 6.8, z], [1.2, 12.8, 1.6], GOLD, material="metal")
    b.box([89.0, 11.6, 5.0], [1.0, 1.4, 57.0], GOLD, material="metal")
    b.box([89.0, 11.6, 53.0], [1.0, 1.4, 37.0], GOLD, material="metal")
    b.rig("bigthings_strings", 89.0, 0.4, -23.0, 0.0, z1=33.0, n=20, high=10.6)
    b.rig("bigthings_strings", 89.0, 0.4, 35.4, 0.0, z1=71.6, n=14, high=10.6)
    # hammers, felt heads nodding (a rig), on a rail over the walk
    b.box([97.0, top - 5.2, -8.0], [1.4, 1.4, 34.0], WALNUT_LIGHT)
    b.rig("bigthings_hammers", 97.0, top - 5.2, -24.0, 0.0, z1=8.0, n=9)
    for z in (-16.0, 40.0, 66.0):
        strip_light(b, 92.6, z, k - 1.2, 10.0, "z", LAMP)
    for z in (-14.0, 2.0, 66.0):
        strip_light(b, 101.0, z, top - 1.2, 8.0, "z", LAMP)
    supply_ammo(b, 91.6, k, 70.0, "z-")
    supply_med(b, 104.0, k, 68.0, "x-")
    b.box([91.0, 2.0, 20.0], [4.0, 3.2, 4.0], WOOD, studs=True)
    b.box([91.4, 5.0, 20.4], [3.0, 2.8, 3.0], WOOD_LIGHT, studs=True)


def _piano_top(b: Area) -> None:
    """On the lid: what people put on pianos, only bigger."""
    y = PIANO_TOP
    # the metronome
    for q, (w, h) in enumerate(((12.0, 2.0), (10.6, 6.0), (8.6, 6.0), (6.6, 6.0), (4.6, 4.0))):
        yy = y + (0.0, 2.0, 8.0, 14.0, 20.0)[q]
        b.box([100.0, yy + h / 2.0, 62.0], [w * 0.8, h, w], (WALNUT_DARK, WALNUT, WALNUT, WALNUT, GOLD)[q])
    b.rig("bigthings_metronome", 95.0, y + 3.0, 62.0, -math.pi / 2.0)
    # a lamp with a fringe
    b.cyl([98.0, y + 0.6, -18.0], [7.0, 1.2, 7.0], GOLD, material="metal")
    b.cyl([98.0, y + 6.6, -18.0], [1.4, 11.0, 1.4], GOLD, material="metal")
    b.box([98.0, y + 13.4, -18.0], [12.0, 4.0, 12.0], "#ff9ac0", material="neon")
    b.box([98.0, y + 16.2, -18.0], [8.0, 1.8, 8.0], CHERRY)
    b.box([98.0, y + 11.2, -18.0], [12.6, 0.6, 12.6], CHERRY)
    # a vase of daisies (their heads nod: a rig), a framed photograph
    b.box([99.0, y + 3.4, 14.0], [6.0, 6.8, 6.0], TURQ)
    b.box([99.0, y + 7.2, 14.0], [7.0, 0.8, 7.0], WHITE)
    b.rig("bigthings_daisies", 99.0, y + 7.6, 14.0)
    b.box([102.6, y + 5.0, 38.0], [1.0, 10.0, 12.0], GOLD, material="metal")
    picture(b, 102.1, y + 5.0, 38.0, 10.4, 8.4, "bt_family", "x-", WHITE, 0.2, collide=False)
    b.box([104.4, y + 2.0, 38.0], [3.0, 4.0, 1.4], GOLD, material="metal")
    b.box([92.0, y + 0.9, 52.0], [5.0, 1.8, 7.0], CREAM, studs=True)               # a stack of doilies to kneel behind
    b.box([92.4, y + 0.9, -4.0], [5.0, 1.8, 7.0], CREAM, studs=True)
    barrel_spot(b, 101.0, y, 26.0)


# ======================================================== the Dinosaur
DINO_G = 4.0                       # the ground it stands on
DINO_DECK = 26.0
LIME = "#5fbf4a"
LIME_DARK = "#3f9a44"
BELLY = "#ffc36a"


def _dinosaur(b: Area) -> None:
    """The World's Largest Dinosaur, poured in 1961 and eating the piano ever
    since: a gift shop in its belly, its tail for a front stair, its back a
    terrace with a fence of spikes, and its neck the bridge to the piano's
    lid, out between its teeth."""
    g, deck = DINO_G, DINO_DECK
    x0, x1, z0, z1 = 186.0, 242.0, -10.0, 22.0
    door = (209.0, 219.0)
    # the belly
    holed_wall(b, "x", z0 + 1.0, 2.0, x0, x1, g, 20.0, LIME, holes=[(door[0], door[1], g - 1.0, 16.4),
                                                                   (194.0, 202.0, 11.0, 17.0), (226.0, 234.0, 11.0, 17.0)])
    holed_wall(b, "x", z1 - 1.0, 2.0, x0, x1, g, 20.0, LIME, holes=[(door[0], door[1], g - 1.0, 16.4),
                                                                   (194.0, 202.0, 11.0, 17.0), (226.0, 234.0, 11.0, 17.0)])
    holed_wall(b, "z", x0 + 1.0, 2.0, z0 + 2.0, z1 - 2.0, g, 20.0, BELLY, holes=[(2.0, 10.0, 11.0, 17.0)])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0 + 2.0, z1 - 2.0, g, 20.0, LIME)
    slab(b, (x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), 22.6, 2.6, LIME)
    slab(b, (x0 + 1.4, x1 - 1.4, z0 + 4.0, z1 - 4.0), deck, 3.4, LIME, studs=True)
    for z, s in ((z0, -1.0), (z1, 1.0)):
        for a, c in ((x0 + 1.0, door[0] - 1.6), (door[1] + 1.6, x1 - 1.0)):
            b.box([(a + c) / 2.0, g + 2.0, z + s * 0.35], [c - a, 4.0, 0.9], BELLY)
        # door frame: a tooth to each side, a sign over
        for x in (door[0] - 0.8, door[1] + 0.8):
            b.box([x, g + 6.6, z + s * 0.5], [1.6, 13.2, 1.4], WHITE)
        b.box([214.0, 17.8, z + s * 0.5], [13.2, 2.8, 1.4], CHERRY,
              r=[0.0, TURN["z+" if s > 0 else "z-"], 0.0], decal=sign_decal("DINO-MITE GIFTS", CHERRY, WHITE, 4.7))
        slab(b, (door[0], door[1], min(z, z + s * 3.0), max(z, z + s * 3.0)), g + 1.0, 1.0, CREAM)
    slab(b, (door[0], door[1], z0, z0 + 2.0), 6.0, 1.4, CREAM)
    slab(b, (door[0], door[1], z1 - 2.0, z1), 6.0, 1.4, CREAM)
    # spots
    for x, y, w, h, z in ((191.0, 18.2, 6.0, 4.0, z0), (205.0, 19.0, 4.0, 3.0, z0), (223.0, 9.4, 5.0, 4.0, z0), (237.0, 14.0, 6.0, 5.0, z0),
                          (190.0, 12.4, 5.0, 5.0, z1), (204.6, 9.6, 4.6, 4.0, z1), (223.6, 18.4, 5.0, 3.0, z1), (237.6, 17.0, 5.0, 4.0, z1)):
        b.box([x, y, z + (-0.15 if z < 0 else 0.15)], [w, h, 0.5], LIME_DARK)
    # legs, and toenails
    for x in (194.0, 234.0):
        for s in (-1, 1):
            z = 6.0 + s * 19.0
            b.box([x, g + 7.0, z], [12.0, 14.0, 6.0], LIME)
            b.box([x, g + 14.6, z - s * 0.5], [10.0, 1.4, 5.0], LIME)
            for k in (-1, 0, 1):
                b.box([x + 3.8 * k, g + 1.0, z + s * 3.6], [3.0, 2.0, 1.6], CREAM)
    # the fence of spikes along the back
    for k in range(9):
        x = 191.0 + 5.7 * k
        for z in (-4.8, 16.8):
            if z < 0 and 236.0 < x:
                continue
            b.box([x, deck + 1.3, z], [3.4, 2.6, 1.8], GOLD, studs=True)
            b.box([x, deck + 3.2, z], [1.8, 1.4, 1.6], "#ff8a3a")
    # the tail: down from the rump, round the corner and along the ground
    steps(b, "x", 240.6, 250.0, 0.0, 12.0, deck, 22.0, LIME, base=g, nose=LIME_DARK)
    slab(b, (250.0, 262.0, 0.0, 12.0), 22.0, 18.0, LIME, studs=True)
    steps(b, "z", 0.0, -36.0, 251.0, 261.0, 22.0, g, LIME, base=g - 1.0, nose=LIME_DARK)
    for k, (z, y) in enumerate(((10.6, 22.0), (2.0, 22.0))):
        b.box([261.2, y + 1.5, z - 1.0], [1.4, 3.0, 3.6], GOLD)
    b.box([256.0, 23.5, 11.3], [8.0, 3.0, 1.4], GOLD)
    b.box([248.0, g + 1.2, -36.6], [6.0, 2.4, 5.0], LIME)
    b.box([244.0, g + 0.8, -38.4], [4.0, 1.6, 3.0], LIME)
    # the neck: a stair between two crests, up and out over the path
    steps(b, "x", 187.4, 138.0, 1.0, 11.0, deck, 44.0, LIME, thick=6.0, nose=LIME_DARK)
    for k in range(8):
        a = 186.0 - 6.0 * k
        y = deck + 18.0 * (187.4 - a + 3.0) / 49.4
        for z in (0.2, 11.8):
            b.box([a - 3.0, y - 2.2, z], [6.0, 8.6, 1.6], LIME)
        b.box([a - 3.0, y - 8.0, 6.0], [6.0, 6.4, 11.0 - 0.3 * k], LIME if k % 2 else LIME_DARK)
        if k % 2 == 0:
            for z in (0.2, 11.8):
                b.box([a - 3.0, y + 2.9, z], [2.4, 1.6, 1.4], GOLD)
    # the head: the mouth a room, its tongue the floor, the teeth its fence
    fl = 44.0
    slab(b, (112.0, 138.0, -4.0, 16.0), fl - 1.0, 5.0, LIME)
    slab(b, (112.0, 138.0, -2.0, 14.0), fl, 1.0, "#ff8fa8", studs=True)
    for z in (-3.0, 15.0):
        b.box([129.0, fl + 4.0, z], [18.0, 10.0, 2.0], LIME)
        b.box([116.0, fl + 0.6, z], [8.0, 3.2, 2.0], LIME)
        for k in range(3):
            b.box([113.4 + 3.0 * k, fl + 3.0, z], [1.8, 1.8, 1.6], WHITE)
            b.box([113.4 + 3.0 * k, fl + 8.0, z], [1.8, 2.2, 1.6], WHITE)
    b.box([137.0, fl + 4.6, -0.2], [2.0, 9.2, 3.6], LIME)
    b.box([137.0, fl + 4.6, 12.2], [2.0, 9.2, 3.6], LIME)
    slab(b, (110.0, 140.0, -4.4, 16.4), fl + 12.0, 3.0, LIME)
    slab(b, (112.0, 138.0, -2.0, 14.0), fl + 15.0, 3.0, LIME, studs=True)
    for z in (1.0, 11.0):
        b.box([111.0, fl + 7.9, z], [1.8, 2.2, 1.8], WHITE)
        b.box([110.8, fl + 12.8, z], [2.4, 1.6, 2.4], LIME_DARK)                   # nostrils
    for z in (-1.4, 13.4):
        b.box([128.0, fl + 17.6, z], [8.0, 5.6, 4.0], LIME)
        s = -1.0 if z < 0 else 1.0
        b.box([127.4, fl + 17.8, z + s * 2.1], [5.0, 4.0, 0.4], WHITE)
        b.box([126.6, fl + 17.8, z + s * 2.4], [2.0, 3.0, 0.4], INK)
        b.box([128.0, fl + 20.9, z], [8.6, 1.0, 4.6], LIME_DARK)
    b.rig("bigthings_dino", 111.0, fl + 12.0, 6.0, -math.pi / 2.0, eyes_path=[[126.6, fl + 17.8, -3.9], [126.6, fl + 17.8, 15.9]])
    # and down off the lip on to the piano it has hold of
    steps(b, "x", 112.0, 106.4, 2.0, 10.0, fl, PIANO_TOP, "#ff8fa8", thick=1.6, rise=0.9)
    _dino_shop(b)


def _dino_shop(b: Area) -> None:
    """The gift shop: everything in it, a dinosaur."""
    f = 6.0
    well = (204.4, 222.4, 3.7, 12.3)
    decked(b, [(188.0, 240.0, -8.0, 20.0)], [well], f, 1.4, "#f2dcb8", studs=True)
    steps(b, "x", 174.0, 222.4, 3.7, 12.3, UNDER, f, "#c98f55", base=UNDER - 0.4, nose=GOLD)
    b.box([213.0, f + 1.5, 3.4], [17.0, 3.0, 0.6], GOLD)
    b.box([213.0, f + 1.5, 12.6], [17.0, 3.0, 0.6], GOLD)
    b.box([204.1, f + 1.5, 8.0], [0.6, 3.0, 9.8], GOLD)
    for x in (192.0, 236.0):
        strip_light(b, x, 6.0, 20.0, 18.0, "z", LAMP)
    strip_light(b, 214.0, -4.0, 20.0, 18.0, "x", "#b8ff9a")
    strip_light(b, 214.0, 16.0, 20.0, 18.0, "x", "#b8ff9a")
    # shelves of them, one by one
    rng = random.Random(61)
    for x, z, side in ((191.0, -4.0, 1), (191.0, 16.0, 1), (237.6, -4.0, -1), (237.6, 15.0, -1)):
        b.box([x - 2.0 * side, f + 4.6, z], [0.8, 9.2, 7.0], WOOD_DARK)
        for h in (0.2, 3.2, 6.2):
            b.box([x, f + h + 0.2, z], [3.6, 0.4, 7.0], WOOD_LIGHT)
            for k in range(3):
                c = rng.choice((LIME, "#ff8a3a", TURQ, PINK, GOLD))
                zz = z - 2.2 + 2.2 * k
                b.box([x, f + h + 1.1, zz], [1.8, 0.9, 1.0], c, collide=False)
                b.box([x + 0.9 * side, f + h + 1.9, zz], [0.5, 1.4, 0.6], c, collide=False)
                b.box([x + 1.2 * side, f + h + 2.5, zz], [0.9, 0.5, 0.7], c, collide=False)
    b.box([229.0, f + 1.7, 17.4], [11.0, 3.4, 2.6], CHERRY)
    b.box([229.0, f + 3.6, 17.4], [11.8, 0.4, 3.2], WHITE)
    b.box([226.0, f + 4.8, 17.4], [2.2, 2.0, 1.8], "#d8dde2", material="metal")
    picture(b, 229.0, f + 9.0, 20.0, 12.0, 4.0, sign_decal("YOU BITE IT, YOU BOUGHT IT", GOLD, INK, 3.0), "z-", GOLD, collide=False)
    # the rack of shirts, and one egg: not for sale
    b.box([198.0, f + 5.6, 16.6], [0.5, 0.5, 6.0], "#d8dde2", material="metal")
    for z in (13.8, 19.4):
        b.box([198.0, f + 2.9, z], [0.5, 5.8, 0.5], "#d8dde2", material="metal")
    for k, c in enumerate((CHERRY, GOLD, TURQ, LIME, PINK)):
        b.box([198.0, f + 4.0, 14.6 + 1.0 * k], [2.4, 2.8, 0.4], c)
    supply_ammo(b, 226.0, f, -5.6, "z+")
    supply_med(b, 200.6, f, -6.2, "z+")


# ================================================= the Pink Elephant
ELE_F = 22.4
ELE_DECK = 38.4
ROSE = "#f58ab6"
ROSE_DARK = "#d9659a"
PURPLE = "#6b3fc0"


def _elephant(b: Area) -> None:
    """The World's Largest Pink Elephant.  Picnics in the shade between its
    feet; up its trunk or up its back stairs to the Peanut Gallery inside,
    and from there to the howdah."""
    g, f, deck = 2.0, ELE_F, ELE_DECK
    x0, x1, z0, z1 = 190.0, 232.0, -133.0, -103.0
    cz = (z0 + z1) / 2.0
    for x in (197.0, 225.0):
        for z in (-126.0, -110.0):
            b.box([x, g + 9.0, z], [12.0, 18.0, 12.0], ROSE)
            b.box([x, g + 1.2, z], [13.4, 2.4, 13.4], ROSE)
            for k in (-1, 0, 1):
                b.box([x - 6.9, g + 1.0, z + 4.0 * k], [0.8, 2.0, 2.8], CREAM)
    slab(b, (x0, x1, z0, z1), f, 2.4, ROSE, studs=True)
    slab(b, (x0 + 4.0, x1 - 4.0, z0 + 4.0, z1 - 4.0), f - 2.4, 1.6, ROSE_DARK)
    holed_wall(b, "x", z0 + 1.0, 2.0, x0, x1, f, 36.0, ROSE, holes=[(197.0, 205.0, f + 3.4, f + 9.4), (217.0, 225.0, f + 3.4, f + 9.4)])
    holed_wall(b, "x", z1 - 1.0, 2.0, x0, x1, f, 36.0, ROSE, holes=[(198.0, 204.0, f + 3.4, f + 9.4)])
    holed_wall(b, "z", x0 + 1.0, 2.0, z0 + 2.0, z1 - 2.0, f, 36.0, ROSE, holes=[(cz - 4.0, cz + 4.0, f - 1.0, f + 11.0)])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0 + 2.0, z1 - 2.0, f, 36.0, ROSE, holes=[(cz - 4.0, cz + 4.0, f - 1.0, f + 11.0)])
    well = (199.0, 221.0, -111.6, -105.0)
    decked(b, [(x0, x1, z0, z1)], [well], deck, 2.4, ROSE, studs=True)
    # its blanket: purple and gold over both flanks and the back
    slab(b, (x0 + 5.0, x1 - 5.0, z0 + 1.0, -112.6), deck + 0.16, 0.3, PURPLE)
    for z, s in ((z0, -1.0), (z1, 1.0)):
        for a, c in ((195.0, 197.0), (205.0, 217.0), (225.0, 227.0)) if s < 0 else ((195.0, 198.0), (204.0, 227.0)):
            b.box([(a + c) / 2.0, 31.0, z + s * 0.4], [c - a, 15.4, 0.8], PURPLE)
        b.box([211.0, 24.0, z + s * 0.5], [33.0, 1.6, 1.0], GOLD)
        for k in range(9):
            b.box([196.5 + 3.62 * k, 22.3, z + s * 0.5], [1.4, 1.8, 0.8], (GOLD, CHERRY)[k % 2])
    picture(b, 211.0, 31.4, z0 - 0.8, 8.4, 8.4, "bt_star", "z-", PURPLE, 0.1, collide=False)
    picture(b, 215.0, 31.4, z1 + 0.8, 8.4, 8.4, "bt_star", "z+", PURPLE, 0.1, collide=False)
    # the head, hollow, and the trunk for a stair
    hx0, hx1 = 168.0, 190.0
    for z in (cz - 7.4, cz + 7.4):
        b.box([(hx0 + hx1) / 2.0, 34.2, z], [22.0, 28.4, 5.8], ROSE)
    b.box([(hx0 + hx1) / 2.0, 41.0, cz], [22.0, 14.8, 9.0], ROSE)
    slab(b, (hx0, hx1, cz - 4.5, cz + 4.5), f, 2.4, ROSE)
    b.box([179.4, 49.6, cz], [16.0, 2.6, 15.0], ROSE)
    b.box([178.4, 51.6, cz], [9.0, 1.6, 9.0], GOLD)
    for s in (-1, 1):
        z = cz + s * 10.4
        b.box([173.6, 38.8, z], [4.6, 5.4, 0.8], WHITE)
        b.box([172.6, 38.6, z + s * 0.4], [2.2, 3.4, 0.6], INK)
        b.box([173.6, 42.4, z + s * 0.2], [6.0, 1.6, 1.4], ROSE_DARK)
        # tusks
        b.box([163.0, 23.6, cz + s * 8.0], [11.0, 3.2, 3.2], CREAM)
        b.box([156.6, 25.6, cz + s * 8.0], [3.6, 6.0, 2.8], CREAM)
    b.rig("bigthings_ears", 180.0, 47.0, cz, 0.0, reach=10.6)
    steps(b, "x", 168.0, 128.0, cz - 5.0, cz + 5.0, f, g, ROSE, thick=3.4, nose=ROSE_DARK)
    for k in range(4):
        x = 162.0 - 9.0 * k
        y = f - (168.0 - x) * (f - g) / 40.0
        for s in (-1, 1):
            b.box([x, y - 0.4, cz + s * 5.5], [3.0, 4.6, 1.4], ROSE_DARK if k % 2 else ROSE)
    b.box([127.0, g + 1.6, cz + 8.0], [6.0, 3.2, 5.0], "#c98f55", studs=True)              # one peanut
    b.box([131.6, g + 1.3, cz + 8.0], [5.0, 2.6, 4.2], "#c98f55", studs=True)
    b.box([125.0, g + 4.4, cz - 9.0], [0.8, 8.8, 0.8], WOOD_DARK)
    wall_sign(b, 125.0, g + 10.4, cz - 9.0, 10.0, 4.4, sign_decal("PLEASE USE REAR ENTRANCE", CREAM, CHERRY, 2.3), "x-", CREAM)
    # the back stairs, and the tail for a bell pull
    slab(b, (x1, x1 + 14.0, cz - 5.0, cz + 4.0), f, 1.2, WOOD_LIGHT, studs=True)
    steps(b, "z", cz + 4.0, cz + 26.0, x1 + 0.4, x1 + 7.0, f, 12.4, WOOD_LIGHT, thick=1.2, nose=GOLD)
    slab(b, (x1, x1 + 14.0, cz + 26.0, cz + 33.0), 12.4, 1.2, WOOD_LIGHT, studs=True)
    steps(b, "z", cz + 26.0, cz + 5.0, x1 + 7.2, x1 + 14.0, 12.4, g, WOOD_LIGHT, thick=1.2, nose=GOLD)
    for x in (x1 + 0.7, x1 + 13.4):
        for z in (cz - 4.4, cz + 32.4):
            h = f if z < cz else 12.4
            b.box([x, g + (h - 1.2 - g) / 2.0, z], [1.2, h - 1.2 - g, 1.2], WOOD_DARK)
    for z, y in ((cz - 4.7, f), (cz + 32.7, 12.4)):
        b.box([x1 + 7.0, y + 1.5, z], [14.0, 3.0, 0.5], CHERRY)
    b.box([x1 + 13.7, f + 1.5, cz - 0.6], [0.5, 3.0, 8.4], CHERRY)
    b.box([x1 + 13.7, 12.4 + 1.5, cz + 29.4], [0.5, 3.0, 6.0], CHERRY)
    b.box([x1 + 0.9, 38.4, cz], [1.8, 2.0, 2.0], ROSE)
    b.rig("bigthings_tail", x1 + 1.8, 38.2, cz)
    # inside: the arcade
    slab(b, (192.0, 230.0, -131.0, -105.0), f + 0.1, 0.1, PURPLE, collide=False)
    steps(b, "x", 228.4, 199.0, -111.6, -105.0, f, deck, CREAM, thick=1.2, nose=GOLD)
    for k in range(4):
        x = 205.6 + 4.6 * k
        c = (CHERRY, TURQ, GOLD, "#8a4fd0")[k]
        b.box([x, f + 3.4, -129.2], [3.6, 6.8, 3.2], c)
        b.box([x, f + 2.9, -127.2], [3.4, 0.7, 1.4], INK)
    b.rig("bigthings_arcade", 212.5, f + 4.9, -127.5, 0.0, n=4, gap=4.6)
    b.box([194.6, f + 1.6, -128.0], [4.0, 3.2, 4.0], "#d9a45f", studs=True, decal=sign_decal("PEANUTS", "#d9a45f", INK, 1.6))
    b.box([198.8, f + 1.2, -128.4], [3.4, 2.4, 3.4], "#d9a45f", studs=True)
    b.box([195.0, f + 4.2, -128.2], [3.0, 2.0, 3.0], "#d9a45f", studs=True)
    strip_light(b, 211.0, -122.0, 36.0, 26.0, "x", "#ff9ac0")
    supply_ammo(b, 227.0, f, -128.0, "x-")
    # the howdah
    hx = 214.0
    hz = -122.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([hx + sx * 9.0, deck + 5.6, hz + sz * 8.0], [1.4, 11.2, 1.4], GOLD, material="metal")
    for k, (w, d, c) in enumerate(((22.0, 20.0, TURQ), (17.0, 15.0, WHITE), (12.0, 10.0, TURQ), (7.0, 6.0, WHITE), (3.0, 3.0, GOLD))):
        b.box([hx, deck + 12.1 + 1.8 * k, hz], [w, 1.8, d], c)
    b.box([hx + 10.0, deck + 1.5, hz], [1.2, 3.0, 14.6], CHERRY, studs=True)
    b.box([hx, deck + 1.0, hz - 7.6], [16.4, 2.0, 1.4], CHERRY, studs=True)
    for a, c in ((192.0, 204.0), (212.0, 230.0)):
        b.box([(a + c) / 2.0, deck + 1.3, z0 + 0.6], [c - a, 2.6, 1.2], GOLD)
    b.box([226.0, deck + 1.3, z1 - 0.6], [10.0, 2.6, 1.2], GOLD)
    b.box([210.0, deck + 1.3, -112.1], [22.0, 2.6, 0.8], GOLD)
    b.box([221.4, deck + 1.3, -108.4], [0.8, 2.6, 6.8], GOLD)
    barrel_spot(b, 197.0, deck, -127.0)
    # the picnic in the shade
    for x, z, a in ((211.0, -118.0, "x"), (211.0, -129.0, "z"), (178.0, -138.0, "x"), (180.0, -98.0, "x")):
        table(b, x, g, z, (WOOD_LIGHT, TURQ, GOLD)[int(x) % 3], a)
    parasol(b, 178.0, g, -143.0, CHERRY, WHITE)
    parasol(b, 187.0, g, -97.0, GOLD, WHITE)


# ================================================== the Ball of Twine
TWINE = (-214.0, 14.0)
TWINE_TOP = 32.0
STRING = "#e2bd7a"
STRING_DARK = "#c39a55"


def _twine(b: Area) -> None:
    """The World's Largest Ball of Twine (Rolled by One Person, Mostly), in
    the shrine they built round it: a walk that climbs once about it to a
    gallery on the shoe's side, and a bridge of what was left over."""
    cx, cz = TWINE
    g, top = 2.0, TWINE_TOP
    slab(b, (cx - 42.0, cx + 42.0, cz - 42.0, cz + 42.0), 3.2, 1.2, CREAM, studs=True)
    slab(b, (cx - 38.0, cx + 38.0, cz - 38.0, cz + 38.0), 4.4, 1.2, "#f2dcb8", studs=True)
    base = 4.4
    # the ball itself is a rig, slowly turning; this is what stops you
    for y0, y1, r in ((base, 13.0, 15.0), (13.0, 21.0, 20.0), (21.0, 36.0, 21.6), (36.0, 44.0, 19.0), (44.0, 49.0, 11.0)):
        h, y = y1 - y0, (y0 + y1) / 2.0
        b.box([cx, y, cz], [r * 1.42, h, r * 1.42], STRING, alpha=0.0)
        b.box([cx, y, cz], [r * 1.86, h, r * 0.78], STRING, alpha=0.0)
        b.box([cx, y, cz], [r * 0.78, h, r * 1.86], STRING, alpha=0.0)
    b.rig("bigthings_twine", cx, 28.0, cz, r=22.0)
    for r in discs(cx, cz, 16.0, 11.0):
        slab(b, r, base + 3.4, 3.4, "#b9793f", studs=True)
    # the walk: in from the shoe's corner, along the north, the west and the
    # south, and the last side level: the gallery
    ri, ro = 25.0, 34.0
    legs = (("x", 25.0, -25.0, cz + ri, cz + ro), ("z", 25.0, -25.0, cx - ro, cx - ri), ("x", -25.0, 25.0, cz - ro, cz - ri))
    rise = (top - base) / 3.0
    y = base
    for k, (axis, a, c, lo, hi) in enumerate(legs):
        o = cx if axis == "x" else cz
        steps(b, axis, o + a, o + c, lo, hi, y, y + rise, "#d9a566", thick=1.2, nose=STRING_DARK)
        y += rise
        corner = ((cx - ro, cx - ri, cz + ri, cz + ro), (cx - ro, cx - ri, cz - ro, cz - ri), (cx + ri, cx + ro, cz - ro, cz - ri))[k]
        slab(b, corner, y, 1.2, "#c98f55", studs=True)
        # the outside rail, in lengths that climb
        for q in range(5):
            f = (q + 0.5) / 5.0
            u = o + a + (c - a) * f
            ry = y - rise + rise * (q + 1) / 5.0 + 1.3
            out = hi - 0.3 if k == 0 else lo + 0.3
            b.box([u, ry, out] if axis == "x" else [out, ry, u], [10.0, 2.6, 0.6] if axis == "x" else [0.6, 2.6, 10.0], CHERRY)
        ox, oz = ((cx - ro + 0.3, cz + 29.5), (cx - ro + 0.3, cz - 29.5), (cx + 29.5, cz - ro + 0.3))[k]
        b.box([ox, y + 1.3, oz], [0.6, 2.6, 9.0] if k < 2 else [9.0, 2.6, 0.6], CHERRY)
        ox, oz = ((cx - 29.2, cz + ro - 0.3), (cx - 29.2, cz - ro + 0.3), (cx + ro - 0.3, cz - 29.2))[k]
        b.box([ox, y + 1.3, oz], [8.4, 2.6, 0.6] if k < 2 else [0.6, 2.6, 8.4], CHERRY)
    slab(b, (cx + ri, cx + ro, cz - ri, cz + ro), top, 1.2, "#c98f55", studs=True)
    for a, c in ((cz - ri, cz - 10.6), (cz - 1.4, cz + ro)):
        b.box([cx + ro - 0.3, top + 1.3, (a + c) / 2.0], [0.6, 2.6, c - a], CHERRY)
    b.box([cx + 29.2, top + 1.3, cz + ro - 0.3], [8.4, 2.6, 0.6], CHERRY)
    # pillars under it all, and the four that carry the roof
    for k in range(4):
        for f in (-25.0, 0.0, 25.0):
            px, pz = ((f, 35.4), (-35.4, f), (f, -35.4), (35.4, f))[k]
            b.box([cx + px, 26.4, cz + pz], [2.8, 44.0, 2.8], WHITE)
            b.box([cx + px, base + 1.0, cz + pz], [3.8, 2.0, 3.8], GOLD)
            b.box([cx + px, 47.4, cz + pz], [3.8, 2.0, 3.8], GOLD)
    for k in range(4):
        px, pz = ((-35.4, 35.4), (-35.4, -35.4), (35.4, -35.4), (35.4, 35.4))[k]
        b.box([cx + px, 26.4, cz + pz], [4.0, 44.0, 4.0], WHITE)
    room_walls(b, (cx - 38.0, cx + 38.0, cz - 38.0, cz + 38.0), 5.0, 48.4, 53.0, CREAM)
    for face, (ox, oz) in (("z-", (0.0, -38.0)), ("z+", (0.0, 38.0)), ("x-", (-38.0, 0.0)), ("x+", (38.0, 0.0))):
        picture(b, cx + ox, 50.7, cz + oz, 56.0, 3.6, sign_decal("WORLD'S LARGEST BALL OF TWINE", CREAM, CHERRY, 12.0), face,
                CREAM, 0.15, collide=False)
    for k, (w, c) in enumerate(((80.0, TURQ), (68.0, WHITE), (56.0, TURQ), (44.0, WHITE), (32.0, TURQ), (20.0, WHITE))):
        for r in carve((cx - w / 2.0, cx + w / 2.0, cz - w / 2.0, cz + w / 2.0),
                       [(cx - w / 2.0 + 8.0, cx + w / 2.0 - 8.0, cz - w / 2.0 + 8.0, cz + w / 2.0 - 8.0)] if w > 24.0 else []):
            slab(b, r, 54.6 + 1.6 * k, 1.6, c)
    # a cotton reel on top, with the needle through it
    b.cyl([cx, 65.2, cz], [10.0, 1.4, 10.0], WOOD_LIGHT)
    b.cyl([cx, 69.0, cz], [6.4, 6.4, 6.4], CHERRY)
    b.cyl([cx, 72.8, cz], [10.0, 1.4, 10.0], WOOD_LIGHT)
    tilted(b, cx, 72.0, cz, [0.9, 26.0, 0.9], "#d8dde2", roll=0.5, t="cyl", material="metal")
    # the bridge of what was left over
    a, c = cx + ro, SHOE_X - 14.0
    n = 9
    for k in range(n):
        u0, u1 = a + (c - a) * k / n, a + (c - a) * (k + 1) / n
        slab(b, (u0 + 0.1, u1 - 0.1, 4.0, 12.0), top, 0.9, (STRING, "#d9a566")[k % 2], studs=True)
        for z in (4.2, 11.8):
            b.box([(u0 + u1) / 2.0, top + 2.6, z], [u1 - u0, 0.5, 0.5], STRING_DARK)
            b.box([u0 + 0.4, top + 1.2, z], [0.4, 2.6, 0.4], STRING)
    wall_sign(b, cx + 43.0, 9.0, cz + 26.0, 11.0, 6.0, sign_decal("DO NOT PULL THE LOOSE END", CREAM, CHERRY, 1.8), "x+", CREAM)
    b.box([cx + 42.4, 4.6, cz + 26.0], [0.8, 5.0, 0.8], WOOD_DARK)
    barrel_spot(b, cx + 40.0, base - 1.2, cz - 30.0)


# ==================================================== the Pineapple Motel
PINE = (-122.0, -122.0)
MOTEL = (-258.0, -146.0, -146.0, -128.0)
MOTEL_UP = 14.4
MINT = "#a8e6cf"
CORAL = "#ff8f70"


def _motel(b: Area) -> None:
    """The Pineapple Motel: its lobby is the World's Largest Pineapple, two
    storeys of rooms run off it, and there is a duck in the pool."""
    px, pz = PINE
    up = MOTEL_UP
    fruit = Sculpt(4.0, 4.0)
    line = curve([(0.0, 21.0), (8.0, 22.8), (20.0, 23.2), (32.0, 21.0), (42.0, 15.0), (48.0, 9.0)])

    def skin(x: float, y: float, z: float) -> str:
        i, j, k = int(math.floor(x / 4.0)), int(math.floor(y / 4.0)), int(math.floor(z / 4.0))
        return ("#f4b62c", "#dd8f22")[(i + j + k) % 2]
    fruit.turned(px, pz, 0.0, 44.0, line, skin, wall=4.4)
    fruit.form(px - 14.0, px + 14.0, 44.0, 48.0, pz - 14.0, pz + 14.0,
               lambda x, y, z: skin(x, y, z) if math.hypot(x - px, z - pz) < 13.0 else None)
    for x0, x1, z0, z1, y0, y1 in ((-128.0, -116.0, -112.0, -96.0, 0.0, 12.0), (-128.0, -116.0, -148.0, -132.0, 0.0, 12.0),
                                   (-148.0, -132.0, -128.0, -120.0, 12.0, 24.0), (-128.0, -116.0, -108.0, -96.0, 16.0, 24.0),
                                   (-112.0, -96.0, -128.0, -116.0, 16.0, 24.0), (-128.0, -116.0, -148.0, -136.0, 20.0, 28.0)):
        fruit.dig(x0, x1, y0, y1, z0, z1)
    fruit.build(b)
    # the crown: blades in three rings, leaning out
    for ring, (n, r, h, lean, y) in enumerate(((9, 9.0, 17.0, 0.62, 47.0), (7, 5.6, 20.0, 0.38, 49.0), (4, 2.6, 24.0, 0.16, 50.0))):
        for k in range(n):
            a = 2.0 * math.pi * (k + 0.5 * ring) / n
            for j, (w, f, bend) in enumerate(((4.4, 0.55, 0.0), (3.0, 0.6, 0.35))):
                t = lean + bend
                yy = y + (h * 0.27 if j == 0 else h * 0.72)
                rr = r + math.sin(t) * (h * 0.27 if j == 0 else h * 0.66)
                tilted(b, px + math.sin(a) * rr, yy, pz + math.cos(a) * rr, [w, h * f, 1.2],
                       ("#3f9a44", "#57b84e", "#2f8240")[(k + j + ring) % 3], yaw=a, pitch=t)
    # the lobby, and the gallery round it that the upstairs rooms share
    decked(b, discs(px, pz, 18.6), [], 0.4, 0.4, MINT)
    decked(b, discs(px, pz, 19.6, 10.0), [(px - 14.0, px + 13.4, pz - 18.0, pz - 9.4)], up, 1.2, WOOD_LIGHT, studs=True)
    slab(b, (-128.0, -116.0, -103.4, -98.0), 0.4, 0.4, MINT)
    slab(b, (-128.0, -116.0, -146.0, -140.6), 0.4, 0.4, MINT)
    steps(b, "x", px + 13.4, px - 14.0, pz - 16.0, pz - 9.6, 0.4, up, CREAM, thick=1.3, nose=CORAL)
    for x0, x1, z in ((px - 10.0, px + 10.0, pz + 9.6), (px - 10.0, px + 10.0, pz - 8.9)):
        b.box([(x0 + x1) / 2.0, up + 1.4, z], [x1 - x0, 2.8, 0.6], CORAL)
    for x in (px - 9.7, px + 9.7):
        b.box([x, up + 1.4, pz + 0.3], [0.6, 2.8, 17.6], CORAL)
    b.box([px + 11.0, 2.0, pz + 1.0], [2.6, 3.2, 12.0], CORAL)                      # the desk, with its keys and bell
    b.box([px + 11.0, 3.8, pz + 1.0], [3.4, 0.4, 12.8], WHITE)
    b.cyl([px + 10.6, 4.3, pz + 4.0], [1.0, 0.6, 1.0], GOLD, material="metal", collide=False)
    b.box([px + 17.0, 7.0, pz + 1.0], [0.8, 5.0, 10.0], WOOD_DARK)
    for k in range(12):
        b.box([px + 16.5, 5.6 + 1.4 * (k // 6), pz - 3.0 + 1.6 * (k % 6)], [0.3, 0.9, 0.4], GOLD, material="metal", collide=False)
    b.cyl([px, 0.9, pz], [9.0, 1.0, 9.0], CORAL)
    b.cyl([px, 1.8, pz], [4.0, 1.0, 4.0], CORAL)
    b.rig("bigthings_chandelier", px, 43.0, pz, drop=15.0)
    supply_med(b, px - 13.0, 0.4, pz + 6.0, "x+")
    supply_ammo(b, px + 15.0, up, pz + 2.0, "x-")

    # the rooms: seven bays, two floors, a breezeway through the middle one
    x0, x1, z0, z1 = MOTEL
    bay = 16.0
    for floor, y in enumerate((0.4, up)):
        head = 13.2 if floor == 0 else 27.2
        slab(b, (x0, x1, z0, z1), y, 0.4 if floor == 0 else 1.2, "#e8d2ae" if floor == 0 else WOOD_LIGHT)
        doors, wins, back = [], [], []
        for k in range(7):
            a = x0 + bay * k
            if k == 3:
                doors.append((a + 1.0, a + 15.0, y - 1.0, y + 10.4))
                back.append((a + 4.0, a + 12.0, y - 1.0 if floor == 0 else y + 3.0, y + 9.6))
                continue
            doors.append((a + 1.8, a + 8.4, y - 1.0, y + 9.6))
            wins.append((a + 9.8, a + 14.6, y + 3.0, y + 8.4))
            if k in ((1, 5) if floor == 0 else (0, 4)):
                back.append((a + 5.0, a + 11.0, y + 3.2, y + 8.2))
        colour = (MINT, "#ffd9a8")[floor]
        lo = 0.4 if floor == 0 else up
        holed_wall(b, "x", z1 - 0.8, 1.6, x0, x1, lo, head, colour, holes=doors + wins)
        holed_wall(b, "x", z0 + 0.8, 1.6, x0, x1, lo, head, colour, holes=back)
        open_ = (0, 4) if floor == 0 else (1, 5)            # (somebody has been through these walls)
        for k in range(8):
            x = min(max(x0 + bay * k, x0 + 0.7), x1 - 0.7)
            holes = [(z0 + 5.0, z0 + 12.0, lo - 1.0, lo + 9.0)] if k - 1 in open_ else []
            holed_wall(b, "z", x, 1.4, z0 + 1.6, z1 - 1.6, lo, head, "#fff0d8" if 0 < k < 7 else colour, holes=holes)
        for k in range(7):
            _motel_room(b, floor, k, x0 + bay * k, y, z0 + 1.6)
            if k != 3:
                # a door, open, in its colour, and the number on it
                c = (CHERRY, TURQ, GOLD, "", CORAL, "#8a4fd0", CHERRY)[k]
                b.box([x0 + bay * k + 1.3, y + 4.8, z1 - 4.4], [0.4, 9.2, 5.4], c)
    slab(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 9.0), 28.4, 1.2, WHITE)
    slab(b, (x0 - 1.6, x1 + 1.0, z1 + 9.0, z1 + 9.8), 29.0, 2.2, CORAL)
    slab(b, (x0 + 4.0, x1 - 4.0, z0 + 2.0, z1 + 4.0), 29.6, 1.2, MINT, studs=True)
    # the walkway upstairs, its rail, the posts, and the stair at the far end
    slab(b, (x0 - 8.0, x1 + 2.6, z1, z1 + 8.0), up, 1.2, "#e9c08a", studs=True)
    for a, c in ((x0 + 0.4, x0 + 30.0), (x0 + 38.0, x0 + 74.0), (x0 + 82.0, x1 + 2.0)):
        b.box([(a + c) / 2.0, up + 2.8, z1 + 7.7], [c - a, 0.5, 0.5], WHITE)
        b.box([(a + c) / 2.0, up + 1.2, z1 + 7.7], [c - a, 1.6, 0.4], CORAL)
    for k in range(8):
        b.box([x0 + 0.6 + 15.8 * k, 13.6, z1 + 8.5], [1.0, 27.2, 1.0], WHITE)
    b.box([x0 - 7.7, up + 1.4, z1 + 0.6], [0.6, 2.8, 8.4], CORAL)
    b.box([x0 - 4.0, up + 1.4, z1 - 0.3], [8.0, 2.8, 0.6], CORAL)
    steps(b, "z", z1 + 34.6, z1 + 8.0, x0 - 8.0, x0 - 0.6, 0.0, up, CREAM, thick=1.4, nose=CORAL)
    # the pool: a kidney of it, a duck in it, loungers by it
    slab(b, (-236.0, -196.0, -112.0, -92.0), -0.7, 0.4, "#4fd6e0", collide=False, material="glass", alpha=0.6)
    slab(b, (-196.0, -168.0, -108.0, -88.0), -0.7, 0.4, "#4fd6e0", collide=False, material="glass", alpha=0.6)
    b.rig("bigthings_duck", -204.0, -0.7, -101.0)
    b.box([-204.0, 1.5, -101.0], [10.0, 11.0, 12.0], GOLD, alpha=0.0)
    for k, x in enumerate((-232.0, -224.0, -186.0, -178.0)):
        z = -116.6 if k < 2 else -112.4
        c = (CHERRY, TURQ, GOLD, CORAL)[k]
        b.box([x, 0.9, z], [3.4, 0.8, 7.0], WHITE)
        for s in (-2.6, 2.6):
            b.box([x, 0.3, z + s], [3.0, 0.6, 0.6], STEEL)
        b.box([x, 1.45, z + 0.6], [3.0, 0.3, 5.2], c)
        tilted(b, x, 2.3, z - 3.4, [3.2, 0.4, 3.0], WHITE, pitch=0.8)
    parasol(b, -228.0, 0.0, -117.0, CORAL, WHITE)
    parasol(b, -182.0, 0.0, -113.0, TURQ, WHITE)
    # flamingos on the lawn, of course
    for k, (x, z) in enumerate(((-150.0, -96.0), (-156.0, -92.0), (-161.0, -98.0), (-243.0, -92.0), (-248.0, -98.0))):
        b.box([x, 1.9, z], [0.4, 3.8, 0.4], "#ff8fa8")
        b.box([x, 4.4, z], [1.8, 1.6, 3.2], PINK, studs=True)
        b.box([x, 6.0, z + 1.6], [0.7, 3.2, 0.7], PINK)
        b.box([x, 7.6, z + 2.0], [1.0, 1.0, 1.6], PINK)
        b.box([x, 7.3, z + 3.1], [0.6, 0.6, 0.8], INK)
    # and the sign, on the road
    b.box([-172.0, 17.0, -170.0], [2.0, 34.0, 2.0], STEEL_DARK, material="metal")
    b.box([-152.0, 17.0, -170.0], [2.0, 34.0, 2.0], STEEL_DARK, material="metal")
    for f in ("z-", "z+"):
        neon(b, -162.0, 31.0, -170.0 + (0.7 if f == "z+" else -0.7), "PINEAPPLE", 5.0, "#ffd23a", f, "sign", "#2b4a3a" if f == "z-" else "", 38.0, 14.0)
        neon(b, -162.0, 24.6 if f == "z-" else 24.6, -170.0 + (0.7 if f == "z+" else -0.7), "MOTEL", 3.4, "#5affea", f, "sign")
        neon(b, -162.0, 19.0, -170.0 + (1.0 if f == "z+" else -1.0), "NO VACANCY", 2.2, "#ff5a5a", f, "dead")


def _motel_room(b: Area, floor: int, k: int, x: float, y: float, z: float) -> None:
    """A room of the motel, ``x`` its left wall and ``z`` its back wall: no
    two of them quite right."""
    lit = LAMP if (floor + k) % 3 else "#ff9ac0"
    b.box([x + 8.0, y + 12.75, z + 7.0], [5.0, 0.4, 1.2], lit, material="neon", collide=False)
    c = (CHERRY, TURQ, GOLD, MINT, CORAL, "#8a4fd0", PINK)[(k + 3 * floor) % 7]
    if k == 3:
        # the breezeway: ice, and something to drink
        b.box([x + 13.0, y + 3.6, z + 2.2], [3.6, 7.2, 3.2], CHERRY, material="metal")
        b.box([x + 13.0, y + 4.4, z + 3.9], [2.8, 4.4, 0.2], "#8ff0ea", material="neon", collide=False)
        b.box([x + 2.6, y + 2.0, z + 2.0], [3.4, 4.0, 3.0], "#d8dde2", material="metal")
        return
    if (floor, k) == (1, 5):
        return                                          # (the bed next door comes through)
    if (floor, k) == (1, 6):
        # the World's Largest Motel Bed, a bay and a half of it
        b.box([x - 1.0, y + 1.2, z + 5.0], [21.0, 2.4, 9.0], WOOD)
        b.box([x - 1.0, y + 2.9, z + 5.4], [20.4, 1.0, 8.4], CHERRY)
        for q in range(4):
            b.box([x - 8.6 + 5.0 * q, y + 3.5, z + 1.9], [4.2, 0.8, 1.9], WHITE)
        picture(b, x + 8.0, y + 8.0, z, 8.0, 3.4, sign_decal("SLEEPS 14", CREAM, CHERRY, 2.4), "z+", CREAM, collide=False)
        return
    if (floor, k) == (0, 6):
        # this one is upside down
        b.box([x + 9.0, y + 11.6, z + 5.0], [6.0, 2.2, 8.4], WOOD, collide=False)
        b.box([x + 9.0, y + 10.2, z + 5.2], [5.8, 0.7, 8.0], c, collide=False)
        b.box([x + 13.4, y + 11.4, z + 1.6], [2.0, 2.8, 2.0], WOOD_DARK, collide=False)
        b.box([x + 13.4, y + 9.4, z + 1.6], [1.6, 1.4, 1.6], LAMP, material="neon", collide=False)
        b.box([x + 4.0, y + 0.3, z + 3.0], [4.0, 0.6, 1.4], lit, material="neon")
        return
    bx = x + (9.6 if (k + floor) % 2 else 6.0)
    b.box([bx, y + 1.0, z + 4.6], [6.0, 2.0, 8.6], WOOD)
    b.box([bx, y + 2.3, z + 5.0], [5.7, 0.7, 7.6], c)
    b.box([bx, y + 2.6, z + 1.5], [4.6, 0.8, 1.7], WHITE)
    b.box([bx, y + 3.4, z + 0.3], [6.6, 4.8, 0.6], WOOD_DARK)
    tx = x + (3.4 if (k + floor) % 2 else 13.0)
    b.box([tx, y + 1.3, z + 1.7], [2.4, 2.6, 2.4], WOOD_DARK)
    if k in (0, 2, 4):
        b.box([tx, y + 3.7, z + 1.6], [2.8, 2.2, 2.0], "#5a4a40")
        b.box([tx, y + 3.8, z + 2.65], [2.2, 1.6, 0.1], ("#8ff0ea", "#d8e8ff")[floor], material="neon", collide=False)
    else:
        b.box([tx, y + 3.4, z + 1.6], [0.5, 1.6, 0.5], GOLD, collide=False)
        b.box([tx, y + 4.8, z + 1.6], [1.9, 1.5, 1.9], lit, material="neon", collide=False)
    if (floor, k) == (0, 1):
        picture(b, x + 12.6, y + 7.6, z, 4.6, 4.6, "bt_duck", "z+", WHITE, collide=False)


# ============================================ Gerald, and the Powerhouse
WHEEL = (-196.0, 30.0, 100.0)
HOUSE_P = (-254.0, -218.0, 78.0, 112.0)


def _powerhouse(b: Area) -> None:
    """Every light in the park runs off one hamster.  The wheel is as big as a
    Ferris wheel and so, nearly, is he; the works are next door, with a roof
    to stand on."""
    wx, wy, wz = WHEEL
    for x in (wx - 9.0, wx + 9.0):
        b.box([x, wy / 2.0 + 1.5, wz], [3.0, wy + 3.0, 4.0], WOOD_DARK)
        for s in (-1, 1):
            tilted(b, x, wy / 2.0, wz + s * 11.0, [2.0, 37.0, 2.4], WOOD, pitch=s * 0.63)
    # the pit it turns in, and the mesh that keeps fingers out
    room_walls(b, (wx - 12.0, wx + 12.0, wz - 30.0, wz + 30.0), 1.4, 0.0, 2.6, CONCRETE)
    slab(b, (wx - 10.6, wx + 10.6, wz - 28.6, wz + 28.6), 0.3, 0.3, "#c9a06a", studs=True)
    room_walls(b, (wx - 11.6, wx + 11.6, wz - 29.6, wz + 29.6), 0.5, 2.6, 12.0, "#c8d0d8", alpha=0.26, material="metal")
    for x in (wx - 11.3, wx + 11.3):
        for k in range(7):
            b.box([x, 7.4, wz - 29.3 + 9.77 * k], [0.8, 9.8, 0.8], CHERRY)
    b.rig("bigthings_hamster", wx, wy, wz, r=26.0, wide=12.0)
    neon(b, wx + 13.4, 8.0, wz - 16.0, "GERALD", 3.4, "#ffd23a", "x+", "write", "#3a3240", 24.0, 6.0)
    picture(b, wx + 12.0, 6.0, wz + 14.0, 14.0, 6.0, sign_decal("GERALD (10) RUNS THE WHOLE PARK. DO NOT TAP THE MESH.", CREAM, INK, 2.3),
            "x+", CREAM, 0.4, collide=False)
    # the works
    x0, x1, z0, z1 = HOUSE_P
    h, brick = 16.0, "#b8553a"
    holed_wall(b, "z", x0 + 1.0, 2.0, z0, z1, 0.0, h, brick, holes=[(88.0, 94.0, 5.0, 11.0), (100.0, 106.0, 5.0, 11.0)])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0, z1, 0.0, h, brick, holes=[(90.0, 99.0, -1.0, 11.0), (81.0, 86.0, 5.0, 11.0), (103.0, 108.0, 5.0, 11.0)])
    holed_wall(b, "x", z0 + 1.0, 2.0, x0 + 2.0, x1 - 2.0, 0.0, h, brick, holes=[(-234.0, -226.0, 5.0, 11.0)])
    holed_wall(b, "x", z1 - 1.0, 2.0, x0 + 2.0, x1 - 2.0, 0.0, h, brick, holes=[(-240.0, -231.0, -1.0, 11.0)])
    slab(b, (x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), 0.4, 0.4, "#c9bba8")
    slab(b, (x1 - 2.0, x1, 90.0, 99.0), 0.4, 0.4, "#c9bba8")
    slab(b, (-240.0, -231.0, z1 - 2.0, z1), 0.4, 0.4, "#c9bba8")
    slab(b, (x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), h + 1.2, 1.2, CREAM, studs=True)
    for x, w in ((x0 - 0.3, 0.8), (x1 + 0.3, 0.8)):
        b.box([x, 12.8, 95.0], [w, 1.2, 34.6], CREAM)
    for z in (z0 - 0.3, z1 + 0.3):
        b.box([-236.0, 12.8, z], [35.0, 1.2, 0.8], CREAM)
    room_walls(b, (x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), 1.2, h + 1.2, h + 4.0, brick, doors={"z-": [(-254.0, -246.6, 99.0)]})
    # the stack, the skylight, the way up the outside
    b.box([-249.0, h + 13.0, 106.6], [5.0, 23.6, 5.0], brick, studs=True)
    b.box([-249.0, h + 25.4, 106.6], [6.4, 1.6, 6.4], CREAM)
    b.rig("bigthings_smoke", -249.0, h + 26.4, 106.6)
    for k in range(3):
        b.box([-226.6, h + 2.2, 84.0 + 9.0 * k], [8.0, 2.0, 5.0], "#8ff0ea", material="neon")
        b.box([-226.6, h + 1.7, 84.0 + 9.0 * k], [9.0, 1.0, 6.0], STEEL_DARK)
    steps(b, "x", -222.0, -246.6, 71.6, 77.2, 0.0, h + 1.2, STEEL, thick=1.0, nose=GOLD, material="metal")
    slab(b, (-254.0, -246.6, 71.6, 77.2), h + 1.2, 1.0, STEEL, material="metal")
    b.box([-253.7, h + 2.7, 74.4], [0.5, 3.0, 5.6], GOLD)
    b.box([-250.3, h + 2.7, 71.8], [7.2, 3.0, 0.5], GOLD)
    for x in (-253.4, -247.2):
        b.box([x, (h + 0.2) / 2.0, 72.2], [1.0, h + 0.2, 1.0], STEEL_DARK)
    # inside: the dynamo on its bed, the board of switches
    b.box([-243.0, 1.4, 88.0], [8.0, 2.0, 14.0], STEEL_DARK)
    b.cyl([-243.0, 6.0, 88.0], [9.0, 10.0, 9.0], TURQ, r=[math.pi / 2.0, 0.0, 0.0])
    b.box([-243.0, 5.6, 88.0], [7.0, 8.0, 9.4], TURQ, alpha=0.0)
    for z in (83.0, 93.0):
        b.cyl([-243.0, 6.0, z], [10.0, 0.8, 10.0], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.rig("bigthings_dynamo", -243.0, 6.0, 94.2)
    b.box([-226.0, 6.2, 81.2], [12.0, 11.6, 2.0], "#3a4a52")
    b.rig("bigthings_gauges", -226.0, 7.0, 82.3)
    b.box([-248.4, 2.4, 107.0], [6.0, 4.0, 4.0], WOOD_LIGHT, studs=True)                 # sunflower seed
    picture(b, -248.4, 2.6, 105.0, 4.4, 2.4, sign_decal("SEED", "#c98f55", INK, 1.8), "z-", "#c98f55", 0.1, collide=False)
    for z in (86.0, 104.0):
        strip_light(b, -234.0, z, h, 24.0, "x", LAMP)
    supply_ammo(b, -223.0, 0.4, 107.6, "z-")
    barrel_spot(b, -224.0, 0.0, 122.0)


# ==================================================== the Giant Chicken
HEN = (-196.0, 226.0)
HEN_Y = 22.0


def _chicken(b: Area) -> None:
    """The Giant Chicken, on her nest on her hill: a coop inside her, a hen
    ladder up her side to the saddle of her back, and one egg too many."""
    cx, cz = HEN
    y = HEN_Y
    deck = y + 22.0
    white, shade = "#fbf3e4", "#e6d6c0"
    x0, x1, z0, z1 = cx - 14.0, cx + 14.0, cz - 18.0, cz + 16.0
    # the nest: straw, trodden down at the front and the back
    for k in range(28):
        a = 2.0 * math.pi * k / 28.0
        px, pz = cx + math.sin(a) * 25.0, cz + math.cos(a) * 24.0
        if abs(px - cx) < 7.0:
            continue
        w = 6.2 + 1.2 * (k % 3)
        b.box([px, y + 1.5 + 0.35 * (k % 3), pz], [w, 3.0 + 0.7 * (k % 3), w], ("#e8c45a", "#d9ae45", "#f2d478")[k % 3], studs=True)
    # the body: a coop with a hen round it
    holed_wall(b, "x", z0 + 1.0, 2.0, x0, x1, y, y + 14.0, white, holes=[(cx - 5.0, cx + 5.0, y - 1.0, y + 10.4)])
    holed_wall(b, "x", z1 - 1.0, 2.0, x0, x1, y, y + 14.0, white, holes=[(cx - 4.0, cx + 4.0, y - 1.0, y + 10.4)])
    holed_wall(b, "z", x0 + 1.0, 2.0, z0 + 2.0, z1 - 2.0, y, y + 14.0, white, holes=[(cz - 5.0, cz + 2.0, y + 3.6, y + 8.4)])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0 + 2.0, z1 - 2.0, y, y + 14.0, white, holes=[(cz - 10.0, cz - 5.0, y + 3.6, y + 8.4)])
    slab(b, (x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), y + 0.4, 0.4, "#e8c45a", studs=True)
    slab(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), y + 17.0, 3.0, white)
    slab(b, (x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), y + 20.0, 3.0, white)
    slab(b, (x0 + 2.0, x1 - 2.0, z0 + 3.0, z1 - 3.0), deck, 2.0, shade, studs=True)
    # breast feathers, scallop over scallop, either side of the door
    for r, yy in enumerate((y + 12.4, y + 9.4, y + 6.4)):
        for k in range(6):
            fx = x0 + 2.6 + 4.6 * k + (1.0 if r % 2 else 0.0)
            if abs(fx - cx) < 7.0:
                continue
            b.box([fx, yy, z0 - 0.3], [4.0, 2.4, 0.8], shade if (k + r) % 2 else WHITE)
    b.box([cx, y + 11.6, z0 - 0.6], [12.0, 2.4, 1.4], CHERRY, r=[0.0, math.pi, 0.0], decal=sign_decal("COOP COOP", CHERRY, CREAM, 5.0))
    # the neck (the head is a rig, and looks about), and the tail
    b.box([cx, deck + 3.0, z0 + 5.0], [14.0, 8.0, 10.0], white)
    b.box([cx, deck + 10.0, z0 + 4.0], [11.0, 6.0, 9.0], white)
    b.rig("bigthings_hen", cx, deck + 13.0, z0 + 4.0, wing_path=[[x0 - 1.0, y + 17.0, cz - 1.0], [x1 + 1.0, y + 17.0, cz - 1.0]])
    for k, (w, h, dz, c) in enumerate(((16.0, 14.0, 0.0, white), (13.0, 20.0, 3.0, shade), (10.0, 24.0, 6.0, white), (6.0, 21.0, 9.0, shade))):
        b.box([cx, deck - 4.0 + h / 2.0, z1 + 0.5 + dz], [w, h, 3.0], c, studs=True)
    # the hen ladder
    steps(b, "z", cz - 26.0, cz + 12.0, x1 + 1.4, x1 + 8.4, y, deck, WOOD_LIGHT, thick=1.4, nose="#e8c45a")
    slab(b, (x1 - 2.0, x1 + 8.4, cz + 12.0, cz + 19.0), deck, 1.4, WOOD_LIGHT, studs=True)
    b.box([x1 + 8.1, deck + 1.4, cz + 15.5], [0.6, 2.8, 7.0], WOOD)
    b.box([x1 + 3.2, deck + 1.4, cz + 18.7], [10.4, 2.8, 0.6], WOOD)
    for z in (cz - 6.0, cz + 4.0, cz + 16.0):
        h = 22.0 * min(1.0, (z - cz + 26.0) / 38.0)
        b.box([x1 + 7.6, y + h / 2.0 - 1.0, z], [1.2, h - 1.4, 1.2], WOOD_DARK)
    for k in range(4):
        z = cz - 6.0 + 4.6 * k
        b.box([x0 + 2.5, deck + 1.2, z], [1.6, 2.4, 3.6], white, studs=True)
    # inside: perches, nest boxes, an egg collection
    for h in (3.4, 6.8):
        b.box([cx - 9.6, y + h, cz + 8.0], [4.4, 0.6, 11.0], WOOD)
        for k in range(3):
            b.box([cx - 9.6, y + h + 1.2, cz + 4.4 + 3.6 * k], [2.0, 1.8, 2.4], (WHITE, "#d9a45f", MINT)[k], collide=False)
    b.box([cx - 11.6, y + 4.6, cz + 8.0], [0.6, 8.4, 11.6], WOOD_DARK)
    strip_light(b, cx, cz - 2.0, y + 14.0, 18.0, "z", "#ffb84a")
    supply_ammo(b, cx + 8.4, y + 0.4, cz + 6.0, "x-")
    # the egg: an actual Easter egg, big enough to hide in
    ex, ez = cx - 38.0, cz - 10.0
    egg = Sculpt()
    line = curve([(0.0, 8.6), (5.0, 10.8), (10.0, 11.4), (16.0, 9.6), (21.0, 6.4), (24.0, 2.6)])
    egg.turned(ex, ez, 0.0, 24.0, line,
               lambda x, yy, z: (PINK, PINK, WHITE, TURQ, TURQ, WHITE, GOLD, GOLD, WHITE, "#8a4fd0", "#8a4fd0", PINK)[int(yy // 2) % 12],
               wall=2.4)
    egg.dig(ex + 2.0, ex + 14.0, 0.0, 10.0, ez - 4.0, ez + 4.0)
    egg.build(b, y=land_top(ex, ez))
    b.sphere([ex - 5.0, land_top(ex, ez) + 1.4, ez], [2.2, 2.8, 2.2], GOLD, material="metal", collide=False)


# ======================================================== the Jackalope
JACKAL = (184.0, 222.0)
JACKAL_Y = 24.0


def _jackalope(b: Area) -> None:
    """The World's Largest Jackalope, on the butte, where you can see it from
    three counties; a dollar to sit in the saddle."""
    cx, cz = JACKAL
    y = JACKAL_Y
    fur, light, dark = "#d9a566", "#fbe6c4", "#b47d42"
    deck = y + 20.0
    # haunches, back, chest and paws
    b.box([cx, y + 9.0, cz + 6.0], [24.0, 18.0, 26.0], fur)
    b.box([cx, y + 19.0, cz + 5.0], [20.0, 2.0, 24.0], fur, studs=True)
    for s in (-1, 1):
        b.box([cx + s * 13.0, y + 7.0, cz + 9.0], [4.0, 13.0, 16.0], dark)
        b.box([cx + s * 11.0, y + 1.6, cz - 9.0], [6.0, 3.2, 16.0], fur, studs=True)
        b.box([cx + s * 5.4, y + 9.0, cz - 12.6], [5.4, 18.0, 5.4], fur)
        b.box([cx + s * 5.4, y + 1.6, cz - 15.4], [6.0, 3.2, 8.0], light)
    b.box([cx, y + 16.0, cz - 9.0], [18.0, 24.0, 12.0], fur)
    b.box([cx, y + 15.0, cz - 15.2], [12.0, 18.0, 1.0], light)
    b.box([cx, y + 6.0, cz + 21.0], [9.0, 9.0, 6.0], WHITE, studs=True)                       # the scut
    # the head, high up and looking down at the park
    hy = y + 28.0
    b.box([cx, hy + 7.0, cz - 13.0], [15.0, 14.0, 16.0], fur)
    b.box([cx, hy + 4.6, cz - 22.4], [9.6, 8.0, 4.0], light)
    b.box([cx, hy + 7.4, cz - 24.6], [3.4, 2.2, 1.0], "#c45a6a")
    b.box([cx, hy + 1.8, cz - 24.5], [3.0, 2.8, 0.6], WHITE)
    for s in (-1, 1):
        b.box([cx + s * 7.7, hy + 9.0, cz - 16.6], [0.6, 4.4, 4.0], WHITE)
        b.box([cx + s * 8.0, hy + 9.0, cz - 17.2], [0.6, 3.2, 2.2], INK)
        b.box([cx + s * 7.6, hy + 12.0, cz - 16.4], [1.4, 1.4, 5.0], dark)
        # antlers
        ax = cx + s * 4.6
        b.box([ax + s * 1.4, hy + 18.0, cz - 13.0], [2.4, 9.0, 2.4], CREAM)
        b.box([ax + s * 5.0, hy + 23.4, cz - 13.0], [7.0, 2.4, 2.4], CREAM)
        b.box([ax + s * 8.4, hy + 29.0, cz - 13.0], [2.4, 11.0, 2.4], CREAM)
        b.box([ax + s * 2.4, hy + 28.6, cz - 13.0], [2.0, 8.6, 2.0], CREAM)
        b.box([ax + s * 12.0, hy + 27.6, cz - 13.0], [5.0, 2.0, 2.0], CREAM)
        b.box([ax + s * 14.0, hy + 31.4, cz - 13.0], [2.0, 7.0, 2.0], CREAM)
    b.rig("bigthings_hareears", cx, hy + 13.0, cz - 8.0, math.pi)
    # the saddle, and the steps up to it
    b.box([cx, deck + 0.9, cz + 4.0], [14.0, 1.8, 12.0], CHERRY, studs=True)
    b.box([cx, deck + 3.2, cz + 9.4], [12.0, 4.0, 1.6], CHERRY)
    b.box([cx, deck + 3.4, cz - 1.6], [2.0, 4.4, 1.6], GOLD, material="metal")
    for s in (-1, 1):
        b.box([cx + s * 12.4, y + 13.4, cz + 1.0], [0.8, 11.0, 3.0], CHERRY)
    sx = cx - 23.0
    steps(b, "z", cz - 16.0, cz + 18.0, sx, sx + 7.0, y, deck, WOOD_LIGHT, thick=1.2, nose=GOLD)
    slab(b, (sx, cx - 10.0, cz + 18.0, cz + 25.0), deck, 1.2, WOOD_LIGHT, studs=True)
    slab(b, (cx - 10.0, cx + 10.0, cz + 18.0, cz + 25.0), deck, 1.2, WOOD_LIGHT, studs=True)
    for x, z in ((sx + 0.8, cz + 24.2), (cx + 9.2, cz + 24.2), (sx + 0.8, cz + 6.0)):
        top = deck - 1.2 if z > cz + 10.0 else y + 20.0 * (22.0 / 34.0) - 1.6
        b.box([x, (y + top) / 2.0, z], [1.2, top - y, 1.2], WOOD_DARK)
    b.box([(sx + cx + 10.0) / 2.0, deck + 1.4, cz + 24.7], [cx + 10.0 - sx, 2.8, 0.6], GOLD)
    b.box([sx + 0.3, deck + 1.4, cz + 21.5], [0.6, 2.8, 7.0], GOLD)
    b.box([cx + 9.7, deck + 1.4, cz + 21.5], [0.6, 2.8, 7.0], GOLD)
    b.box([cx + 21.0, y + 4.0, cz - 14.0], [0.8, 8.0, 0.8], WOOD_DARK)
    wall_sign(b, cx + 21.0, y + 9.4, cz - 14.0, 9.0, 5.0, sign_decal("SIT ON THE JACKALOPE $1", CREAM, CHERRY, 1.8), "z-", CREAM)
    barrel_spot(b, cx + 18.0, y, cz + 8.0)
    # the two great stairs up the butte
    for a, c in ((114.0, 160.0), (254.0, 208.0)):
        steps(b, "x", a, c, 216.0, 226.0, 0.0, y, WOOD_LIGHT, base=-1.0, nose=GOLD)
        for z in (215.4, 226.6):
            for k in range(5):
                x = a + (c - a) * (k + 0.5) / 5.0
                h = y * (k + 0.5) / 5.0
                b.box([x, h + 1.2, z], [abs(c - a) / 5.0 - 0.4, 4.8, 1.0], WOOD)


# ======================================================= the Mystery Spot
CROOKED = (-42.0, 2.0, 222.0, 250.0)
CROOKED_Y = 14.4
LEAN = 0.25                        # how far a wall goes over for every unit it goes up
PLANK = ("#8f6a4e", "#a57b58", "#7d5a42")
LILAC = ("#c9b3e6", "#b79ad8", "#d9c9ee")


def _leaning(b: Area, area: Rect, y0: float, courses: int, lean: float, holes: Sequence[Tuple[str, float, float, float, float]],
             t: float = 1.6, sides: Sequence[str] = ("x-", "x+", "z-", "z+"), h: float = 2.0,
             paint: Sequence[str] = LILAC) -> None:
    """Four walls that lean: laid in courses, each a little further over than
    the one under it, so what you see is what stops you.  A hole is ``(side,
    from, to, bottom, top)``, and leans with the wall it is in."""
    x0, x1, z0, z1 = area
    for k in range(courses):
        y, off = y0 + h * k, lean * h * k
        c = paint[k % len(paint)]
        for side in sides:
            along_x = side[0] == "z"
            lo, hi = (x0 + t, x1 - t) if along_x else (z0, z1)
            cuts = [(a, d) for s, a, d, ya, yb in holes if s == side and ya < y + h * 0.5 < yb]
            at = {"x-": x0 + t / 2.0, "x+": x1 - t / 2.0, "z-": z0 + t / 2.0, "z+": z1 - t / 2.0}[side]
            cursor = lo
            for a, d in sorted(cuts) + [(hi, hi)]:
                if a - cursor > 0.05:
                    m, w = (a + cursor) / 2.0, a - cursor
                    b.box([m + off, y + h / 2.0, at] if along_x else [at + off, y + h / 2.0, m],
                          [w, h, t] if along_x else [t, h, w], c)
                cursor = max(cursor, d)


def _mystery(b: Area) -> None:
    """The Mystery Spot: a house that leans one way downstairs and the other
    way up, on floors that are perfectly level.  Balls roll up in it, water
    runs up beside it, and there is somebody sitting on the wall."""
    x0, x1, z0, z1 = CROOKED
    y = CROOKED_Y
    slab(b, (x0 - 3.0, x1 + 6.0, z0 - 6.0, z1 + 3.0), y, 0.4, "#c98f55", studs=True)
    up = y + 14.0
    _leaning(b, CROOKED, y, 7, LEAN, [("z-", -27.0, -17.0, y - 1.0, y + 10.0), ("z-", -39.0, -33.0, y + 3.9, y + 9.0),
                                      ("z-", -9.0, -3.0, y + 3.9, y + 9.0), ("x+", 232.0, 240.0, y - 1.0, y + 10.0),
                                      ("x-", 232.0, 239.0, y + 3.9, y + 9.0), ("z+", -32.0, -24.0, y + 3.9, y + 9.0)])
    for px, gap, paint in ((-29.4, (238.0, 246.0), ("#ffd98a", "#f4c04c")), (-13.6, (226.0, 234.0), ("#9fdcc4", "#7cc8ab"))):
        _leaning(b, (px, px + 2.0, z0 + 1.6, z1 - 1.6), y, 7, LEAN, [("x-", gap[0], gap[1], y - 1.0, y + 10.0)], 1.4, ("x-",), paint=paint)
    off = LEAN * 14.0
    decked(b, [(x0 + off - 1.6, x1 + off + 1.6, z0 - 1.6, z1 + 1.6)], [], up + 1.2, 1.2, "#6b4a38", studs=True)
    deck = up + 1.2
    # upstairs: a smaller house, leaning back the other way
    small = (-30.0, -6.0, 228.0, 247.0)
    _leaning(b, small, deck, 6, -LEAN, [("z-", -23.0, -13.0, deck - 1.0, deck + 9.9), ("x+", 234.0, 241.0, deck + 3.9, deck + 9.0),
                                        ("x-", 234.0, 241.0, deck + 3.9, deck + 9.0)], paint=("#ffd98a", "#f4c04c", "#ffe6b0"))
    for k in range(5):
        shift = -LEAN * 12.0 - 0.5 * k
        w = 1.6 + 0.0 * k
        slab(b, (small[0] + shift - 1.8 + 2.6 * k, small[1] + shift + 1.8 - 2.6 * k, small[2] - 1.8 + 2.0 * k, small[3] + 1.8 - 2.0 * k),
             deck + 12.0 + w * (k + 1), w, ("#3f8f8a", "#56aaa2")[k % 2], studs=True)
    for k in range(6):                                     # a chimney that could not decide
        b.box([-10.0 - 3.0 + (0.7, 1.4, 1.9, 1.2, 0.4, -0.4)[k], deck + 15.0 + 2.0 * k, 242.0], [3.4, 2.0, 3.4], "#b8553a", studs=k == 5)
    # a rail round the roof, bent
    for a, c, z in ((x0 + off - 1.0, x1 + off + 1.0, z0 - 1.0),):
        for k in range(8):
            u = a + (c - a) * (k + 0.5) / 8.0
            b.box([u, deck + 1.3 + 0.25 * (k % 3), z], [(c - a) / 8.0 - 0.6, 2.6 + 0.5 * (k % 3), 0.8], PLANK[k % 3])
    for x in (x0 + off - 1.0, x1 + off + 1.0):
        for k in range(4):
            if x < -20.0 and k == 3:
                continue
            b.box([x, deck + 1.3 + 0.25 * (k % 2), z0 + 2.6 + 6.6 * k], [0.8, 2.6 + 0.5 * (k % 2), 5.4], PLANK[k % 3])
    # the way on to it from the hill behind
    gx = -34.0
    hy = land_top(gx, 262.0)
    slab(b, (gx - 4.0, gx + 4.0, z1 + 1.6, 260.0), deck, 1.2, PLANK[1], studs=True)
    if hy < deck - 0.5:
        steps(b, "z", 260.0 + (deck - hy) * 2.0, 260.0, gx - 4.0, gx + 4.0, hy, deck, PLANK[0], base=hy - 2.0)
    _mystery_inside(b, y, deck)
    # outside: the fence, the notices, the trees, all of them sure they are upright
    for k in range(7):
        for s in (-1, 1):
            z = 190.0 + 4.6 * k
            gy = land_top(-24.0 + s * 9.0, z)
            tilted(b, -24.0 + s * 9.0 + 0.7, gy + 2.2, z, [0.9, 5.4, 0.9], PLANK[k % 3], roll=-0.24)
    for x, z, text in ((-37.0, 196.0, "LAWS OF PHYSICS SUSPENDED BEYOND THIS POINT"), (-10.0, 208.0, "YOU ARE NOT LEANING. EVERYTHING ELSE IS.")):
        gy = land_top(x, z)
        b.box([x, gy + 3.0, z + 0.7], [0.9, 7.0, 0.9], WOOD_DARK)
        tilted(b, x, gy + 7.4, z, [11.0, 5.0, 0.5], CREAM, yaw=math.pi, roll=0.24, decal=sign_decal(text, CREAM, "#6b35ae", 2.2))
        b.box([x, gy + 7.4, z + 0.7], [8.6, 3.0, 0.5], WOOD_DARK)
    for x, z, s in ((-58.0, 206.0, 1.0), (22.0, 214.0, 1.2), (30.0, 236.0, 0.9), (-66.0, 232.0, 1.1), (16.0, 262.0, 1.0)):
        gy = land_top(x, z)
        b.box([x, gy + 2.0, z], [2.2, 4.0, 2.2], WOOD_DARK)
        tilted(b, x + 1.6 * s, gy + 8.0 * s, z, [1.8, 12.0 * s, 1.8], WOOD_DARK, roll=-0.3)
        for k, (w, c) in enumerate(((11.0, "#7a9a3a"), (8.4, "#8fb040"), (5.0, "#a6c24a"))):
            tilted(b, x + (3.4 + 1.2 * k) * s, gy + (13.0 + 3.0 * k) * s, z, [w * s, 3.2 * s, w * s], c, roll=-0.3)
    # the flume: water that would sooner go up
    b.rig("bigthings_uphill", 13.0, 0.0, 0.0, 0.0, low_p=[13.0, 4.0, 192.0], high_p=[13.0, 17.6, 232.0])
    for k in range(5):
        z = 194.0 + 9.0 * k
        gy = land_top(13.0, z)
        ty = 4.0 + 13.6 * (z - 192.0) / 40.0
        if ty - 1.0 > gy:
            b.box([13.0, (gy + ty - 0.9) / 2.0, z], [1.0, ty - 0.9 - gy, 1.0], WOOD_DARK)


def _mystery_inside(b: Area, y: float, deck: float) -> None:
    tip = math.atan(LEAN)
    # chairs, a table laid for tea and a lamp: on the west wall
    b.rig("bigthings_wallpeople", -38.6, y, 244.6, math.pi / 2.0, lean=round(tip, 3))
    b.rig("bigthings_plumb", -20.0, y + 13.6, 228.4, 0.0, lean=round(tip, 3), drop=8.0)
    b.rig("bigthings_uproll", -20.6, y + 3.6, 245.6, 0.0, lean=round(tip, 3))
    b.box([-20.6, y + 1.6, 245.6], [9.0, 3.2, 3.0], WOOD_LIGHT)
    b.box([-6.0, y + 1.5, 247.0], [7.0, 3.0, 2.6], WOOD, studs=True)
    b.box([-37.4, y + 1.7, 229.0], [3.0, 3.4, 9.0], "#6b35ae")                       # the desk: nobody at it
    b.box([-37.4, y + 3.6, 229.0], [3.8, 0.4, 9.8], CREAM)
    for x, w, h, z, d in ((-34.0, 5.0, 6.0, 248.3, sign_decal("THIS PICTURE IS STRAIGHT", CREAM, INK, 0.9)),
                          (-7.6, 7.0, 5.0, 248.3, sign_decal("WHICH WAY IS UP? (IT IS NOT)", GOLD, "#6b35ae", 1.4))):
        off = LEAN * 7.6
        tilted(b, x + off, y + 8.0, z, [w, h, 0.3], WHITE, yaw=math.pi, roll=tip, decal=d)
    for x in (-34.0, -20.0, -4.0):
        tilted(b, x + LEAN * 13.4, y + 13.7, 236.0, [1.4, 0.5, 12.0], ("#c9a0ff", LAMP, "#8ff0ea")[int(x > -30) + int(x > -10)], material="neon")
    supply_med(b, -1.8, y, 226.6, "x-")
    supply_ammo(b, -36.4, y, 246.0, "z-")
    # upstairs: dinner, on the ceiling
    b.rig("bigthings_ceiling", -20.4, deck + 11.7, 238.0)
    b.box([-25.4, deck + 1.4, 243.4], [4.0, 2.8, 3.4], WOOD, studs=True)
    barrel_spot(b, 0.0, deck, 244.0)


# ========================================================= the mini-golf
def _golf(b: Area) -> None:
    """Six holes nobody has ever finished: a windmill to walk through, the
    World's Largest Golf Ball on its tee, and a loop."""
    def green(area: Rect, y: float, cup: Tuple[float, float], n: int, gap: str = "") -> None:
        slab(b, area, y + 0.2, 0.5, "#2fae62")
        x0, x1, z0, z1 = area
        room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.0, y - 0.6, y + 1.3, WHITE,
                   doors={gap: [((x0 + x1) / 2.0 - 3.5, (x0 + x1) / 2.0 + 3.5, 99.0)]} if gap else {})
        b.cyl([cup[0], y + 0.26, cup[1]], [1.8, 0.1, 1.8], INK, collide=False)
        b.rig("bigthings_flag", cup[0], y + 0.2, cup[1], n=n)
    green((66.0, 76.0, 108.0, 134.0), 2.0, (71.0, 130.0), 1)
    green((90.0, 106.0, 88.0, 98.0), 4.0, (93.0, 93.0), 2)
    green((110.0, 120.0, 90.0, 116.0), 6.0, (115.0, 112.0), 4)
    green((128.0, 150.0, 122.0, 132.0), 2.0, (131.0, 127.0), 5)
    for z in (116.0, 122.0):                                 # humps, for the look of it
        b.box([71.0, 2.5, z], [10.0, 0.7, 2.6], "#27955a")
    # the windmill on the crown of the hill
    wx, wz = 94.0, 116.0
    y = land_top(wx, wz)
    for k, (w, c) in enumerate(((14.0, WHITE), (12.6, WHITE), (11.2, WHITE))):
        h = (11.0, 6.0, 6.0)[k]
        yy = (0.0, 11.0, 17.0)[k]
        room_walls(b, (wx - w / 2.0, wx + w / 2.0, wz - w / 2.0, wz + w / 2.0), 1.6, y + yy, y + yy + h, c,
                   doors={"z-": [(wx - 3.8, wx + 3.8, y + 9.4)], "z+": [(wx - 3.8, wx + 3.8, y + 9.4)]} if k == 0 else {})
        b.box([wx, y + yy + h - 0.4, wz], [w + 0.8, 0.8, w + 0.8], CHERRY) if k else None
    for k in range(4):
        w = 12.6 - 3.2 * k
        b.box([wx, y + 23.8 + 1.8 * k, wz], [w, 1.8, w], (TURQ, "#1a9a98")[k % 2], studs=True)
    slab(b, (wx - 5.4, wx + 5.4, wz - 7.0, wz + 7.0), y + 0.2, 0.5, "#2fae62")
    b.rig("bigthings_sails", wx, y + 18.0, wz - 7.6, math.pi, r=15.0)
    # the ball on its tee
    tx, tz = 146.0, 108.0
    ty = land_top(tx, tz)
    b.cyl([tx, ty + 3.4, tz], [3.0, 6.8, 3.0], CORAL)
    b.cyl([tx, ty + 7.6, tz], [8.0, 1.8, 8.0], CORAL)
    b.sphere([tx, ty + 16.0, tz], [17.0, 17.0, 17.0], WHITE)
    for k in range(26):
        a, e = k * 2.4, math.asin(max(-0.98, min(0.98, 1.0 - 2.0 * (k + 0.5) / 26.0)))
        dx, dy, dz = math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)
        tilted(b, tx + dx * 8.4, ty + 16.0 + dy * 8.4, tz + dz * 8.4, [1.7, 0.4, 1.7], "#d9d0c4", yaw=a, pitch=math.pi / 2.0 - e, t="cyl")
    # the loop
    lx, lz = 124.0, 104.0
    ly = land_top(lx, lz)
    for k in range(14):
        a = 2.0 * math.pi * (k + 0.5) / 14.0
        tilted(b, lx + 4.4, ly + 8.6 - math.cos(a) * 8.0, lz + math.sin(a) * 8.0, [4.0, 0.7, 3.9], (CHERRY, GOLD)[k % 2], pitch=-a)
    for z in (lz - 8.6, lz + 8.6):
        b.box([lx + 4.4, ly + 4.0, z], [1.2, 8.0, 0.8], STEEL)
    b.box([84.0, land_top(84.0, 106.0) + 4.0, 106.0], [0.8, 8.0, 0.8], WOOD_DARK)
    wall_sign(b, 84.0, land_top(84.0, 106.0) + 9.4, 106.0, 11.0, 5.0,
              sign_decal("MINI-GOLF. COURSE RECORD: LEFT HALFWAY ROUND", CREAM, "#1f7a48", 2.2), "z-", CREAM)


# ========================================================== the bridges
def _bridges(b: Area) -> None:
    """Three ways over the creek: the World's Largest Harmonica, a plank
    bridge of the ordinary kind, and the World's Largest Ruler."""
    # the harmonica: chrome over a comb of reeds
    x0, x1, z0, z1 = -133.0, -123.0, 134.0, 186.0
    slab(b, (x0, x1, z0, z1), 2.0, 0.8, "#dfe6ea", material="metal")
    slab(b, (x0 + 0.6, x1 - 0.6, z0 + 0.6, z1 - 0.6), 1.2, 3.0, CHERRY)
    slab(b, (x0, x1, z0, z1), -1.8, 0.8, "#dfe6ea", material="metal")
    for k in range(12):
        z = z0 + 3.6 + 4.07 * k
        for x in (x0 + 0.55, x1 - 0.55):
            b.box([x, -0.3, z], [0.2, 2.0, 2.4], INK, collide=False)
    for x in (x0 + 0.5, x1 - 0.5):
        b.box([x, 2.5, (z0 + z1) / 2.0], [1.0, 1.0, z1 - z0 - 6.0], "#c6d0d6", material="metal")
    b.rig("bigthings_harmonica", (x0 + x1) / 2.0, 0.0, 160.0)
    # planks
    x0, x1, z0, z1 = -63.0, -53.0, 134.0, 184.0
    y0, y1 = land_top(-58.0, 132.0), land_top(-58.0, 186.0)
    n = 15
    for k in range(n):
        a, c = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        f = (k + 0.5) / n
        y = y0 + (y1 - y0) * f + 0.4 - 1.6 * math.sin(math.pi * f)
        slab(b, (x0 + 0.3 * (k % 2), x1 - 0.3 * ((k + 1) % 2), a + 0.12, c - 0.12), y, 0.9, (WOOD, WOOD_LIGHT, "#b57a44")[k % 3], studs=True)
        for x in (x0 + 0.2, x1 - 0.2):
            b.box([x, y + 2.5, (a + c) / 2.0], [0.4, 0.4, c - a], STRING_DARK)
            if k % 2 == 0:
                b.box([x, y + 1.2, a + 0.6], [0.4, 2.6, 0.4], WOOD_DARK)
    for z, y in ((z0 - 0.4, y0), (z1 + 0.4, y1)):
        for x in (x0 - 0.6, x1 + 0.6):
            b.box([x, y + 1.6, z], [1.6, 6.4, 1.6], WOOD_DARK)
    # the ruler: twelve inches, each of them four feet
    x0, x1, z0, z1 = 127.0, 137.0, 136.0, 190.0
    slab(b, (x0, x1, z0, z1), 2.0, 1.6, "#ffd23a")
    slab(b, (x0 + 1.0, x1 - 1.0, z0 + 2.0, z1 - 2.0), 0.4, 2.4, WOOD)
    for k in range(25):
        z = z0 + 3.0 + 2.0 * k
        long_ = 4.4 if k % 4 == 0 else (2.8 if k % 2 == 0 else 1.6)
        b.box([x0 + long_ / 2.0 + 0.2, 2.06, z], [long_, 0.1, 0.4], INK, collide=False)
        if k % 4 == 0 and k:
            sticker(b, x1 - 3.0, 2.0, z, 3.2, 3.2, sign_decal(str(k // 4), "#ffd23a", INK, 1.0), math.pi / 2.0)
    for z in (150.0, 163.0, 176.0):
        b.box([132.0, -5.4, z], [6.0, 9.2, 2.4], WOOD_DARK)


# ================================================ the row of giants, the lot
def _giants(b: Area) -> None:
    """Hall of Fibreglass Fame: four roadside giants on their plinth (rigs:
    they breathe), and a fifth who is on a break."""
    y = 4.0
    slab(b, (70.0, 158.0, -174.0, -160.0), y - 1.4, 3.4, CREAM)
    slab(b, (71.0, 157.0, -173.0, -161.0), y, 1.4, "#e8c9a0", studs=True)
    who = (("cowboy", "TEX (22 FT)", CHERRY), ("chef", "CHEF BIGG (22 FT)", TURQ), ("hardhat", "THE MUFFLER MAN (23 FT)", GOLD),
           ("tophat", "THE GREAT GUSTO (24 FT)", "#8a4fd0"))
    for k, (kind, name, c) in enumerate(who):
        x = 80.0 + 17.0 * k
        b.cyl([x, y + 0.5, -167.0], [11.0, 1.0, 11.0], c)
        b.box([x, y + 9.4, -167.0], [8.8, 17.0, 5.0], SKIN_C, alpha=0.0)
        b.rig("bigthings_giant", x, y + 1.0, -167.0, math.pi, who=kind, k=k)
        picture(b, x, y - 1.6, -174.0, 11.0, 2.2, sign_decal(name, c, WHITE, 5.0), "z-", c, 0.3, collide=False)
    b.cyl([148.0, y + 0.5, -167.0], [11.0, 1.0, 11.0], CORAL)
    picture(b, 148.0, y - 1.6, -174.0, 11.0, 2.2, sign_decal("BACK IN 5 MINUTES", CORAL, WHITE, 5.0), "z-", CORAL, 0.3, collide=False)
    for k in range(6):                                      # size 60, and heading for the doughnuts
        s = 1.4 if k % 2 else -1.4
        gx, gz = 148.0 + 2.2 * k + s, -178.5 - 5.6 * k
        b.box([gx, _LAND[-1].floor(gx, gz) + 0.04, gz], [2.2, 0.12, 4.6], "#3a3240", collide=False)


def _lot(b: Area) -> None:
    """The car park, the gate over the road into it, and how hot it has got."""
    y = 2.0
    for s in (-1, 1):
        for k in range(5):
            x = s * (18.0 + 10.0 * k)
            b.box([x, y + 0.14, -157.6], [0.7, 0.08, 10.0], WHITE, collide=False)
    car(b, 23.0, -158.0, "z", CORAL, 12.0, y=y)
    car(b, 43.0, -157.6, "z", "#6fc3e8", 12.0, y=y)
    car(b, -33.0, -158.4, "z", GOLD, 12.0, y=y)
    car(b, -53.0, -157.8, "z", MINT, 12.0, y=y)
    # the tour bus, doors open, engine cold
    bx, bz = -44.0, -170.0
    b.box([bx, y + 1.2, bz], [30.0, 1.6, 7.0], INK)
    b.box([bx, y + 4.4, bz], [32.0, 4.8, 8.4], CREAM, studs=False)
    b.box([bx, y + 8.6, bz], [31.0, 3.6, 8.0], "#3a5a66")
    b.box([bx, y + 11.2, bz], [32.0, 1.6, 8.4], TURQ, studs=True)
    for z in (bz - 4.25, bz + 4.25):
        b.box([bx, y + 5.6, z], [32.2, 1.0, 0.2], CHERRY, collide=False)
    picture(b, bx - 1.0, y + 3.8, bz + 4.2, 22.0, 2.4, sign_decal("BIG THINGS! SMALL PRICES! COACH TOURS", CREAM, CHERRY, 9.0), "z+",
            CREAM, 0.15, collide=False)
    for dx in (-10.0, 10.0):
        for z in (bz - 4.0, bz + 4.0):
            b.cyl([bx + dx, y + 1.5, z], [3.0, 0.8, 3.0], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the gate: a board on two posts, and an arrow of light bulbs
    gz = -179.0
    for x in (-34.0, 34.0):
        b.box([x, 24.0, gz], [3.0, 44.0, 3.0], CHERRY)
        b.box([x, 4.0, gz], [5.0, 5.0, 5.0], CREAM)
        b.box([x, 47.0, gz], [4.4, 2.4, 4.4], GOLD, material="metal")
    neon(b, 0.0, 36.0, gz - 1.0, "", 7.4, "#ffd23a", "z-", "write", "#8c1f33", 64.0, 19.0)
    b.rig("bigthings_neon", 0.0, 40.0, gz - 1.0, math.pi, text="BIG THINGS", size=7.4, colour="#ffd23a", mode="write")
    b.rig("bigthings_neon", 0.0, 30.6, gz - 1.0, math.pi, text="PARK", size=6.4, colour="#5affea", mode="sign")
    b.rig("bigthings_neon", 0.0, 36.0, gz + 1.0, 0.0, text="COME BACK BIGGER", size=5.0, colour="#ff9ac0", mode="sign")
    b.box([0.0, 36.0, gz + 0.35], [64.0, 19.0, 0.5], "#8c1f33")
    b.box([0.0, 24.0, gz], [44.0, 3.0, 1.0], TURQ)
    picture(b, 0.0, 24.0, gz - 0.5, 42.0, 2.8, sign_decal("NOTHING SMALL ABOUT IT  *  ESTD 1961  *  BANKRUPT 1974", TURQ, CREAM, 12.0), "z-",
            TURQ, 0.12, collide=False)
    b.rig("bigthings_arrow", 34.0, 48.0, gz - 2.4, math.pi)
    # the thermometer: it goes up a mark a wave
    tx, tz = 50.0, -146.0
    b.box([tx, 21.0, tz], [9.0, 38.0, 1.6], WHITE)
    b.box([tx, 2.6, tz], [13.0, 5.2, 5.0], CHERRY, studs=True)
    b.box([tx, 40.6, tz], [10.0, 1.4, 2.4], CHERRY)
    b.rig("bigthings_thermometer", tx, 5.0, tz, high=33.0)
    for f in ("z-", "z+"):
        picture(b, tx, 37.6, tz + (0.8 if f == "z+" else -0.8), 8.0, 3.4, sign_decal("WAVE", WHITE, CHERRY, 2.4), f, WHITE, 0.1, collide=False)


# ================================================ across the road
def _billboard(b: Area, x: float, z: float, seed: int, facing: str = "z+") -> None:
    """A road hoarding with a catwalk; its picture is slats that turn (a rig)."""
    y = land_top(x, z)
    base = y + 14.0
    for dx in (-14.0, 0.0, 14.0):
        b.box([x + dx, (y + base) / 2.0, z], [1.6, base - y, 1.6], STEEL_DARK, material="metal")
    slab(b, (x - 19.0, x + 19.0, z - 3.0, z + 10.0), base, 0.8, WOOD_LIGHT, studs=True)
    b.box([x, base + 9.0, z - 1.6], [38.0, 17.0, 1.0], "#3a3240")
    for dy in (0.0, 18.2):
        b.box([x, base + dy + 0.2, z - 1.0], [40.0, 1.2, 2.8], CREAM)
    for dx in (-19.6, 19.6):
        b.box([x + dx, base + 9.2, z - 1.0], [1.2, 17.0, 2.8], CREAM)
    b.rig("bigthings_billboard", x, base + 9.2, z, TURN[facing], seed=seed)
    b.box([x, base + 1.4, z + 9.7], [38.0, 2.8, 0.5], GOLD)
    b.box([x + 18.7, base + 1.4, z + 6.2], [0.5, 2.8, 6.4], GOLD)
    for dx in (-14.0, 14.0):
        b.box([x + dx, (land_top(x + dx, z + 9.0) + base) / 2.0 - 0.4, z + 9.0], [1.2, base - land_top(x + dx, z + 9.0) - 0.8, 1.2], STEEL_DARK, material="metal")
    steps(b, "x", x - 19.0 - (base - y) * 1.9, x - 19.0, z + 3.4, z + 9.8, y, base, WOOD, thick=1.2, nose=GOLD)


def _doughnut(b: Area) -> None:
    """THE HOLE TRUTH: open all night, every night, and turning on its roof
    the World's Largest Doughnut."""
    x0, x1, z0, z1 = 126.0, 178.0, -262.0, -234.0
    g, h = 2.0, 16.0
    pink, glaze = "#ffb3cf", "#ff7fae"
    holed_wall(b, "x", z1 - 1.0, 2.0, x0, x1, g, h, pink, holes=[(130.0, 146.0, g + 4.0, g + 10.4), (149.0, 158.0, g - 1.0, g + 10.6),
                                                                (161.0, 174.0, g + 4.0, g + 10.4)])
    holed_wall(b, "x", z0 + 1.0, 2.0, x0, x1, g, h, pink, holes=[(158.0, 166.0, g - 1.0, g + 10.4)])
    holed_wall(b, "z", x0 + 1.0, 2.0, z0 + 2.0, z1 - 2.0, g, h, pink, holes=[(-252.0, -244.0, g + 4.0, g + 10.4)])
    holed_wall(b, "z", x1 - 1.0, 2.0, z0 + 2.0, z1 - 2.0, g, h, pink, holes=[(-254.0, -246.0, g - 1.0, g + 10.4)])
    slab(b, (x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), g + 0.4, 0.4, WHITE)
    for a in ((149.0, 158.0, z1 - 2.0, z1), (158.0, 166.0, z0, z0 + 2.0), (x1 - 2.0, x1, -254.0, -246.0)):
        slab(b, a, g + 0.4, 0.4, WHITE)
    slab(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), h + 1.2, 1.2, WHITE, studs=True)
    # icing over the edge of the roof
    for k in range(18):
        x = x0 + 1.4 + 2.9 * k
        d = (2.6, 4.0, 1.8, 3.2)[k % 4]
        for z in (z0 - 1.3, z1 + 1.3):
            b.box([x, h + 1.4 - d / 2.0, z], [2.9, d, 0.7], glaze)
    room_walls(b, (x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.2, h + 1.2, h + 3.8, glaze, doors={"x-": [(z0 + 1.0, z0 + 8.4, 99.0)]})
    for x, z in ((140.0, -248.0), (152.0, -240.0), (165.0, -254.0)):
        b.box([x, h + 2.2, z], [5.0, 2.0, 5.0], (GOLD, TURQ, CHERRY)[int(x) % 3], studs=True)
    dx, dz = 152.0, -252.0
    b.cyl([dx, h + 8.0, dz], [2.6, 14.0, 2.6], "#d8dde2", material="metal")
    b.cyl([dx, h + 1.9, dz], [8.0, 1.4, 8.0], STEEL_DARK)
    b.rig("bigthings_doughnut", dx, h + 26.0, dz)
    steps(b, "z", z1 + 2.0, z0 + 8.4, x0 - 8.0, x0 - 1.0, g, h + 1.2, WHITE, thick=1.2, nose=glaze)
    slab(b, (x0 - 8.0, x0 - 1.0, z0 + 1.0, z0 + 8.4), h + 1.2, 1.2, WHITE, studs=True)
    b.box([x0 - 7.7, h + 2.6, z0 + 4.7], [0.6, 2.8, 7.4], glaze)
    b.box([x0 - 4.5, h + 2.6, z0 + 1.3], [5.8, 2.8, 0.6], glaze)
    for z in (z0 + 1.8, z0 + 7.6):
        b.box([x0 - 7.2, (g + h) / 2.0, z], [1.0, h - g, 1.0], "#d8dde2", material="metal")
    neon(b, 153.5, h - 2.6, z1 + 2.2, "THE HOLE TRUTH", 2.05, "#ffffff", "z+", "sign", CHERRY, 26.0, 3.6)
    neon(b, 153.5, h + 6.4, z1 + 1.6, "OPEN ALL NIGHT", 2.7, "#5affea", "z+", "chase", "#3a3240", 42.0, 5.4)
    # inside: the counter, the case, the fryer, a stool for everybody
    f = g + 0.4
    b.box([146.0, f + 1.7, -249.0], [30.0, 3.4, 2.6], glaze)
    b.box([146.0, f + 3.6, -249.0], [30.8, 0.4, 3.4], WHITE)
    for k in range(6):
        stool(b, 133.4 + 5.0 * k, f, -245.2, CHERRY)
    b.box([138.0, f + 5.0, -249.0], [9.0, 2.4, 2.4], "#cfeef2", material="glass", alpha=0.35)
    for k in range(5):
        b.cyl([134.6 + 1.7 * k, f + 4.3, -249.0], [1.4, 0.6, 1.4], ("#d9a45f", glaze, "#5a3018", WHITE, GOLD)[k], collide=False)
    b.box([136.0, f + 2.0, -257.6], [12.0, 4.0, 3.6], "#d8dde2", material="metal")
    b.box([136.0, f + 4.1, -257.6], [10.0, 0.3, 2.6], "#ffb84a", material="neon", collide=False)
    b.box([149.0, f + 4.4, -258.0], [7.0, 8.8, 3.6], WHITE)
    booth(b, 170.0, f, -239.4, "x", glaze)
    picture(b, 142.0, f + 9.4, -260.0, 22.0, 4.4, sign_decal("HOLES  5c     DOUGHNUTS (NO HOLE)  50c", "#3a3240", CREAM, 5.0), "z+", CREAM, collide=False)
    strip_light(b, 146.0, -243.0, h, 30.0, "x", "#ff9ac0")
    strip_light(b, 160.0, -254.0, h, 20.0, "x", LAMP)
    supply_ammo(b, 173.6, f, -258.0, "x-")
    supply_med(b, 156.0, f, -259.0, "z+")
    barrel_spot(b, 184.0, g, -240.0)


def _tailfins(b: Area) -> None:
    """Nose down in the prairie in a row, and painted by everybody who ever
    stopped: long finned cars, for shooting round and climbing on."""
    y = 2.0
    slab(b, (-232.0, -108.0, -254.0, -240.0), y + 0.2, 0.4, "#b87a4a", studs=True)
    colours = ((CORAL, TURQ), ("#6fc3e8", CHERRY), (GOLD, "#8a4fd0"), (MINT, CHERRY), (PINK, INK), (TURQ, GOLD), ("#c9a0ff", "#3f9a44"), (CHERRY, WHITE))
    for k, (c, trim) in enumerate(colours):
        x = -224.0 + 15.4 * k
        pitch = 0.92 + 0.07 * (k % 3)
        # the car as it is seen: its tail in the air, its nose under the field
        f = [math.cos(pitch), math.sin(pitch)]           # (along the car, up and to the south)

        def at(u: float, v: float) -> Tuple[float, float]:
            """``u`` up the car from the ground, ``v`` out from its floor."""
            return y + u * f[1] + v * f[0], -245.0 - u * f[0] + v * f[1]
        for u, v, w, l, h, col in ((7.0, 0.0, 6.0, 17.0, 2.6, c), (5.4, 2.0, 5.2, 7.6, 2.4, "#2b3a44"), (5.4, 3.5, 5.0, 6.4, 0.5, c),
                                   (12.4, 1.7, 6.0, 5.0, 0.9, c)):
            py, pz = at(u, v)
            tilted(b, x, py, pz, [w, h, l], col, pitch=pitch, decal="bt_graffiti%d" % (k % 2) if l > 16 else "")
        for s in (-1, 1):
            py, pz = at(13.6, 2.6)
            tilted(b, x + s * 2.7, py, pz, [0.5, 2.6, 5.4], trim, pitch=pitch)
            py, pz = at(15.7, 0.6)
            tilted(b, x + s * 2.0, py, pz, [1.1, 1.1, 0.4], "#ff4a3a", pitch=pitch, material="neon")
            py, pz = at(10.6, -0.9)
            tilted(b, x + s * 2.7, py, pz, [3.6, 0.9, 3.6], INK, roll=math.pi / 2.0, pitch=0.0, t="cyl")
        # and as it is walked into: three upright blocks under the slope of it
        b.box([x, y + 2.6, -246.6], [6.0, 5.2, 5.0], c, alpha=0.0)
        b.box([x, y + 6.0, -249.4], [6.0, 12.0, 4.0], c, alpha=0.0)
        b.box([x, y + 7.6, -252.2], [6.0, 9.0, 2.6], c, alpha=0.0)
    b.box([-100.0, y + 3.2, -240.0], [0.8, 8.0, 0.8], WOOD_DARK)
    wall_sign(b, -100.0, y + 9.0, -240.0, 11.0, 5.2, sign_decal("WORLD'S LARGEST CAR PARK (VERTICAL)", CREAM, CHERRY, 2.1), "x+", CREAM)
    # the World's Second-Largest Ball of Twine, which would rather you did not laugh
    x, z = -84.0, -232.0
    gy = land_top(x, z)
    b.box([x, gy + 1.6, z], [5.0, 3.2, 5.0], CREAM)
    b.sphere([x, gy + 4.6, z], [3.4, 3.0, 3.4], STRING)
    for k in range(4):
        tilted(b, x, gy + 4.6, z, [3.5, 0.24, 3.5], STRING_DARK, pitch=0.8 * k, roll=0.5 * k, t="cyl")
    picture(b, x, gy + 1.7, z + 2.5, 4.6, 2.6, sign_decal("WORLD'S SECOND LARGEST BALL OF TWINE. BE KIND.", CREAM, INK, 1.8), "z+", CREAM, 0.12, collide=False)


def _highway(b: Area) -> None:
    """The old road: its paint, its poles, the pile-up at one end of it and
    the tunnel at the other, which is only paint."""
    y = ROAD_Y + 0.24
    for k in range(27):
        x = -252.0 + 19.4 * k
        b.box([x, y + 0.03, -196.0], [9.0, 0.08, 0.9], "#ffd23a", collide=False)
    for z in (-210.4, -181.6):
        for k in range(6):
            b.box([-220.0 + 88.0 * k, y + 0.03, z], [87.0, 0.08, 0.7], WHITE, collide=False)
    # poles, and their wires
    for k in range(9):
        x = -248.0 + 62.0 * k
        if abs(x) < 40.0:
            continue
        gy = land_top(x, -216.0)
        b.cyl([x, gy + 14.0, -216.0], [1.2, 28.0, 1.2], WOOD_DARK)
        b.box([x, gy + 25.0, -216.0], [0.8, 0.9, 10.0], WOOD_DARK)
        for dz in (-4.0, 0.0, 4.0):
            b.box([x, gy + 25.9, -216.0 + dz], [0.6, 0.9, 0.6], TURQ, collide=False)
    # the east end: a tunnel that did not fool everybody
    picture(b, 269.8, 19.6, -196.0, 30.0, 26.0, "bt_tunnel", "x-", "#b9553f", 0.3, collide=False)
    cx = 262.0
    b.box([cx, ROAD_Y + 3.4, -190.0], [12.0, 4.6, 6.6], GOLD, material="metal")
    b.box([cx - 1.0, ROAD_Y + 7.0, -190.0], [8.0, 2.8, 6.0], "#2b3a44")
    b.box([cx - 1.0, ROAD_Y + 8.7, -190.0], [8.4, 0.6, 6.4], GOLD)
    tilted(b, cx + 4.6, ROAD_Y + 6.4, -190.0, [4.6, 0.5, 6.4], GOLD, roll=0.7)
    for dx in (-3.6, 3.6):
        for z in (-193.2, -186.8):
            b.cyl([cx + dx, ROAD_Y + 1.6, z], [2.8, 0.8, 2.8], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the west end: a jack-knifed lorry-load of the World's Largest Oranges
    b.box([-258.0, ROAD_Y + 5.0, -200.0], [9.0, 9.0, 8.4], CHERRY, material="metal")
    b.box([-253.2, ROAD_Y + 6.4, -200.0], [0.8, 4.0, 7.4], "#2b3a44")
    b.box([-262.0, ROAD_Y + 5.6, -187.0], [9.0, 10.0, 16.0], CREAM)
    picture(b, -257.5, ROAD_Y + 6.4, -187.0, 14.0, 6.0, sign_decal("BIGG'S ORANGES. EACH ONE A MEAL", CREAM, "#ff7a2a", 2.3), "x+", CREAM, 0.12, collide=False)
    for x, z, d in ((-244.0, -190.0, 7.0), (-238.0, -200.0, 7.0), (-247.0, -206.0, 6.4), (-230.0, -187.0, 6.4)):
        b.sphere([x, ROAD_Y + d * 0.42, z], [d, d, d], "#ff8a2a")
        b.box([x, ROAD_Y + d * 0.9, z], [0.8, 0.8, 0.8], "#3f9a44", collide=False)
    for x, z in ((-150.0, -190.0), (70.0, -203.0), (196.0, -188.0)):
        car(b, x, z, "x", ("#6fc3e8", CORAL, MINT)[int(abs(x)) % 3], 13.0, y=ROAD_Y + 0.2)
    _billboard(b, -62.0, -226.0, 0)
    _billboard(b, 82.0, -236.0, 1)
    _billboard(b, 226.0, -230.0, 2)


def _kiosk(b: Area) -> None:
    """Where you pay to see THE THING?, on the far side of the road."""
    g = 2.0
    x0, x1, z0, z1 = -37.0, -17.0, -264.0, -222.0
    doors = {"x+": [(-262.0, -253.6, g + 10.6)], "x-": [(-262.0, -253.6, g + 10.6)]}
    room_walls(b, (x0, x1, z0, z1), 1.4, g, 15.0, GOLD, doors=doors)
    for s, x in ((-1, x0 - 0.3), (1, x1 + 0.3)):
        b.box([x, 5.6, -238.0], [0.6, 3.0, 29.0], INK)
        picture(b, x + s * 0.3, 10.4, -238.0, 26.0, 5.6, sign_decal("SEE THE THING?", GOLD, INK, 4.6), "x+" if s > 0 else "x-", GOLD, 0.2, collide=False)
    slab(b, (x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4), 16.4, 1.4, INK, studs=True)
    for k in range(3):
        b.box([-27.0, 17.6 + 1.6 * k, -243.0], [18.0 - 5.0 * k, 1.6, 38.0 - 5.0 * k], GOLD if k % 2 == 0 else INK)
    b.rig("bigthings_question", -27.0, 32.0, -243.0)
    slab(b, (x0 + 1.4, x1 - 1.4, z0 + 1.4, -252.0), g + 0.3, 0.3, "#e8c9a0")
    for s in (-1, 1):
        b.box([-27.0 + s * 7.0, g + 1.5, -238.0], [5.2, 3.0, 28.0], "#3a3240", studs=True)
    steps(b, "z", -252.0, -208.0, -31.3, -22.7, g, UNDER, "#c98f55", base=UNDER - 0.4, nose=GOLD)
    strip_light(b, -27.0, -240.0, 15.0, 34.0, "z", "#ffd23a")
    b.box([-27.0, g + 2.0, -262.0], [6.0, 4.0, 1.6], CHERRY)
    picture(b, -27.0, g + 7.4, -262.6, 11.0, 5.0, sign_decal("ADMIT ONE. ADMIT NOTHING.", CREAM, INK, 2.2), "z+", CREAM, collide=False)
    barrel_spot(b, -10.0, g, -258.0)


def _hoodoos(b: Area) -> None:
    """Hoodoo Alley: the one part of the park nobody built: columns of rock
    with their hats on, and one that has balanced since the last ice age."""
    rng = random.Random(77)
    spots = [(224.0, 74.0), (240.0, 88.0), (252.0, 104.0), (226.0, 104.0), (238.0, 118.0), (208.0, 60.0), (256.0, 66.0), (184.0, 84.0),
             (190.0, 118.0), (246.0, 134.0), (174.0, 96.0)]
    for k, (x, z) in enumerate(spots):
        g = land_top(x, z)
        h = rng.uniform(16.0, 34.0)
        y, w = g - 1.0, rng.uniform(6.0, 9.0)
        n = 5
        for j in range(n):
            t = h / n * (0.8 + 0.4 * rng.random())
            ww = w * (1.25, 0.9, 0.72, 0.62, 0.7)[j]
            b.box([x + rng.uniform(-0.5, 0.5), y + t / 2.0, z + rng.uniform(-0.5, 0.5)], [ww, t, ww * rng.uniform(0.85, 1.15)],
                  ("#9c4238", "#eeb67a", "#c55f36", "#f3cf9a", "#b9553f")[(j + k) % 5])
            y += t
        b.box([x, y + 1.6, z], [w * 1.25, 3.2, w * 1.2], ("#7d4a3a", "#8a5442")[k % 2], studs=True)
    g = land_top(212.0, 92.0)
    b.box([212.0, g + 4.0, 92.0], [12.0, 9.0, 12.0], "#c55f36", studs=True)
    b.box([212.0, g + 10.0, 92.0], [4.0, 3.4, 4.0], "#eeb67a")
    b.box([212.6, g + 17.6, 92.0], [16.0, 12.0, 15.0], "#b9553f", studs=True)
    b.box([212.6, g + 24.4, 92.0], [12.0, 1.8, 11.0], "#9c4238", studs=True)
    b.box([200.0, g + 2.6, 98.0], [0.8, 6.4, 0.8], WOOD_DARK)
    wall_sign(b, 200.0, g + 7.4, 98.0, 9.0, 4.4, sign_decal("DO NOT LEAN ON ROCK", CREAM, CHERRY, 2.0), "x-", CREAM)


# ==================================================== THE THING? museum
LOFT = -6.4                        # the rock over it
LOBBY = (-124.0, -100.0, -84.0, -62.0)
ODD_1 = (-100.0, -46.0, -80.0, -66.0)
ODD_2 = (-60.0, -46.0, -66.0, 31.0)
ODD_3 = (-46.0, -24.0, 17.0, 31.0)
CHAMBER = (-24.0, 24.0, 0.0, 48.0)
EAST_1 = (24.0, 84.0, 17.0, 31.0)
NEON_HALL = (84.0, 124.0, 4.0, 44.0)
EAST_2 = (124.0, 174.0, 1.0, 15.0)
MILES_1 = (-7.0, 7.0, -54.0, 0.0)
SMALL_HALL = (-22.0, 22.0, -94.0, -54.0)
MILES_2 = (-7.0, 7.0, -180.0, -94.0)
MILES_3 = (-34.0, 7.0, -194.0, -180.0)
MILES_4 = (-34.0, -20.0, -208.0, -194.0)
WORKS_1 = (-7.0, 7.0, 48.0, 98.0)
WORKS_2 = (-15.0, 15.0, 98.0, 122.0)
WAY_OUT = (-6.0, 6.0, 122.0, 158.0)
HALLS = (LOBBY, ODD_1, ODD_2, ODD_3, CHAMBER, EAST_1, NEON_HALL, EAST_2, MILES_1, SMALL_HALL, MILES_2, MILES_3, MILES_4,
         WORKS_1, WORKS_2)
# the dioramas, let into the walls: (rectangle, the way it looks out, what is in it)
NICHES = (((-92.0, -80.0, -85.0, -80.0), "z+", "slipper"), ((-72.0, -60.0, -85.0, -80.0), "z+", "mermaid"),
          ((-65.0, -60.0, -44.0, -32.0), "x+", "sandwich"), ((-65.0, -60.0, -20.0, -8.0), "x+", "invisible"),
          ((32.0, 44.0, 31.0, 36.0), "z-", "crumb"), ((58.0, 70.0, 31.0, 36.0), "z-", "chicken"),
          ((140.0, 152.0, 15.0, 20.0), "z-", "egg"), ((7.0, 12.0, 58.0, 70.0), "x-", "toothpick"))


def _dig_museum(land: Land) -> None:
    for r in HALLS:
        land.cut(r, UNDER - 0.4, LOFT)
    for r, _face, _what in NICHES:
        land.cut(r, -17.0, -8.4)
    land.cut((WAY_OUT[0], WAY_OUT[1], 122.0, 142.0), UNDER - 0.4, -2.4)
    land.cut((WAY_OUT[0], WAY_OUT[1], 142.0, WAY_OUT[3]), UNDER - 0.4)


def _case(b: Area, x: float, z: float, label: str, things: Sequence[Tuple[Sequence[float], Sequence[float], str]],
          size: float = 5.0, light: str = "#8ff0ea") -> None:
    """A glass case on its plinth, the exhibit in it, the card on the front."""
    f = UNDER
    b.box([x, f + 1.5, z], [size, 3.0, size], "#3a3240")
    b.box([x, f + 3.1, z], [size - 0.6, 0.2, size - 0.6], light, material="neon")
    for p, s, c in things:
        b.box([x + p[0], f + 3.2 + p[1] + s[1] / 2.0, z + p[2]], s, c, collide=False)
    b.box([x, f + 5.6, z], [size - 0.4, 4.8, size - 0.4], "#d8f4f6", material="glass", alpha=0.2)
    b.box([x, f + 8.2, z], [size, 0.4, size], GOLD, material="metal")
    for s in (-1, 1):
        picture(b, x, f + 1.7, z + s * size / 2.0, size - 0.8, 2.0, sign_decal(label, CREAM, INK, 2.1), "z+" if s > 0 else "z-", CREAM,
                0.12, collide=False)


def _niche(b: Area, r: Rect, face: str, what: str) -> None:
    """A diorama behind glass: a lit back, a floor, a joke, and its title."""
    x0, x1, z0, z1 = r
    lo, hi = -17.0, -8.4
    ox, oz = OUT[face]
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    slab(b, r, lo + 0.3, 3.7, "#7a2f2c")
    sky = {"slipper": "#7fc4e8", "mermaid": "#3fa8c8", "sandwich": "#ffd98a", "invisible": "#ff9ac0", "crumb": "#c9a0ff",
           "chicken": "#8fdc9a", "egg": "#ffb070", "toothpick": "#8ff0ea"}[what]
    back = [cx - ox * (x1 - x0) / 2.0 + ox * 0.3, (lo + hi) / 2.0, cz - oz * (z1 - z0) / 2.0 + oz * 0.3]
    b.box(back, [0.4, hi - lo, z1 - z0] if ox else [x1 - x0, hi - lo, 0.4], sky, material="neon")
    front = [cx + ox * ((x1 - x0) / 2.0 - 0.3), (lo + hi) / 2.0, cz + oz * ((z1 - z0) / 2.0 - 0.3)]
    b.box(front, [0.3, hi - lo, z1 - z0] if ox else [x1 - x0, hi - lo, 0.3], "#d8f4f6", material="glass", alpha=0.16)

    def put(u: float, v: float, w: float, size: Sequence[float], c: str, **kw: Any) -> None:
        """``u`` along the glass, ``v`` up, ``w`` back from it."""
        p = [cx + (u if oz else 0.0) - ox * w, lo + 0.3 + v, cz + (0.0 if oz else u) - oz * w]
        s = [size[0], size[1], size[2]] if oz else [size[2], size[1], size[0]]
        b.box(p, s, c, **kw)
    title = {"slipper": "BIGFOOT'S SLIPPER (LEFT)", "mermaid": "A GENUINE MERMAID*  *FISH", "sandwich": "WORLD'S OLDEST SANDWICH. 1961",
             "invisible": "THE INVISIBLE MAN (ON LOAN)", "crumb": "WORLD'S LARGEST CRUMB", "chicken": "A NORMAL-SIZED CHICKEN",
             "egg": "WHICH CAME FIRST? THIS DID", "toothpick": "WORLD'S SMALLEST BRIDGE"}[what]
    if what == "slipper":
        put(0.0, 0.8, 0.0, [9.0, 1.4, 3.4], "#8a5a3a")
        put(2.6, 2.2, 0.0, [4.0, 2.0, 3.2], "#a8703f")
        put(4.4, 2.6, 0.0, [1.4, 1.4, 1.4], PINK)
        put(-3.6, 1.7, 0.0, [1.4, 0.6, 2.4], "#f0d8b0")
    elif what == "mermaid":
        put(-2.6, 1.4, 0.0, [5.0, 1.8, 1.8], "#3f9aa8")
        put(-5.0, 2.2, 0.0, [1.2, 3.0, 2.2], "#2f8088")
        put(1.0, 2.0, 0.0, [2.6, 2.6, 2.0], "#5fb8c4")
        put(2.8, 2.6, 0.0, [1.4, 1.4, 1.6], "#5fb8c4")
        put(2.6, 3.9, 0.2, [2.4, 1.0, 2.0], GOLD)
        put(1.4, 3.0, 0.8, [0.8, 2.4, 0.8], GOLD)
    elif what == "sandwich":
        put(0.0, 0.7, 0.0, [6.0, 0.9, 3.6], "#e8c48a")
        put(0.3, 1.3, 0.0, [6.4, 0.4, 3.8], "#5f9a3f")
        put(-0.2, 1.7, 0.0, [6.0, 0.5, 3.6], "#7a8a5a")
        put(0.0, 2.4, 0.0, [6.0, 0.9, 3.6], "#d9ae6a")
        put(1.4, 3.6, 0.0, [0.2, 1.8, 0.2], WOOD)
        put(1.4, 4.4, 0.0, [0.7, 0.7, 0.7], "#5f9a3f")
    elif what == "invisible":
        put(0.0, 1.0, 0.0, [3.0, 0.5, 2.6], WOOD)
        put(0.0, 2.6, -1.0, [3.0, 3.4, 0.5], WOOD)
        put(0.0, 6.6, 0.0, [2.2, 1.2, 2.2], INK)
        put(0.0, 6.0, 0.0, [3.4, 0.3, 3.2], INK)
        put(-1.0, 0.4, 1.0, [0.9, 0.7, 1.6], INK)
        put(1.0, 0.4, 1.0, [0.9, 0.7, 1.6], INK)
    elif what == "crumb":
        put(0.0, 0.6, 0.0, [7.0, 1.0, 3.4], CHERRY)
        put(0.0, 2.6, 0.0, [3.0, 3.0, 2.8], "#e8c48a")
        put(0.9, 4.4, 0.2, [1.6, 1.0, 1.6], "#d9ae6a")
        put(-1.4, 2.0, 0.6, [1.4, 1.6, 1.4], "#d9ae6a")
    elif what == "chicken":
        put(0.0, 0.5, 0.0, [0.3, 1.0, 0.3], "#ff9a3a")
        put(0.0, 1.5, 0.0, [1.7, 1.2, 1.2], WHITE)
        put(0.8, 2.4, 0.0, [0.7, 0.9, 0.7], WHITE)
        put(0.8, 3.0, 0.0, [0.4, 0.4, 0.3], CHERRY)
        put(1.3, 2.4, 0.0, [0.4, 0.25, 0.4], "#ff9a3a")
    elif what == "egg":
        put(0.0, 0.7, 0.0, [4.0, 1.2, 3.0], "#e8c45a")
        put(0.0, 2.6, 0.0, [2.4, 3.0, 2.4], WHITE)
        put(0.0, 4.3, 0.0, [1.4, 0.8, 1.4], WHITE)
    else:
        for u in (-4.0, 4.0):
            put(u, 1.2, 0.0, [3.6, 2.2, 3.4], "#a94a30")
            put(u, 2.5, 0.0, [3.6, 0.4, 3.4], "#8fb040")
        put(0.0, 2.8, 0.0, [6.0, 0.24, 0.3], "#e8c48a")
        put(0.0, 3.06, 0.0, [0.5, 0.3, 0.2], CHERRY)
    y = lo - 1.2
    p = (cx + ox * (x1 - x0) / 2.0, cz + oz * (z1 - z0) / 2.0)
    picture(b, p[0], y, p[1], 10.0, 1.8, sign_decal(title, GOLD, INK, 5.4), face, GOLD, 0.2, collide=False)


def _museum(b: Area) -> None:
    """THE THING? -- a museum down a hole.  Four ways in: from the shoe's box,
    the dinosaur's belly, the far side of the road and the creek; and in the
    middle, under the stump, the exhibit itself.  Which is out."""
    f = UNDER
    floors = {LOBBY: "#8a5a9a", ODD_1: "#c98f55", ODD_2: "#c98f55", ODD_3: "#c98f55", CHAMBER: "#5a3f7a", EAST_1: "#c98f55",
              NEON_HALL: "#3f4a66", EAST_2: "#c98f55", MILES_1: ASPHALT, SMALL_HALL: "#3f8f8a", MILES_2: ASPHALT, MILES_3: ASPHALT,
              MILES_4: ASPHALT, WORKS_1: "#8d8a96", WORKS_2: "#8d8a96"}
    for r, c in floors.items():
        slab(b, r, f, 0.4, c, studs=c != ASPHALT)
    for r, face, what in NICHES:
        _niche(b, r, face, what)
    # light: tubes down the middle of the corridors, a colour to an arm
    for r, axis, c, n in ((ODD_1, "x", "#ffd98a", 3), (ODD_2, "z", "#ffd98a", 5), (ODD_3, "x", "#ffd98a", 1), (EAST_1, "x", "#ff9ac0", 3),
                          (EAST_2, "x", "#b8ff9a", 3), (MILES_1, "z", LAMP, 3), (MILES_2, "z", LAMP, 5), (MILES_3, "x", LAMP, 2),
                          (MILES_4, "z", LAMP, 1), (WORKS_1, "z", "#ffb84a", 3)):
        x0, x1, z0, z1 = r
        for k in range(n):
            u = (k + 0.5) / n
            x = x0 + (x1 - x0) * u if axis == "x" else (x0 + x1) / 2.0
            z = z0 + (z1 - z0) * u if axis == "z" else (z0 + z1) / 2.0
            strip_light(b, x, z, LOFT, min(12.0, 0.66 * ((x1 - x0) if axis == "x" else (z1 - z0)) / n), axis, c)
    # a painted line along the walls, at the height of a hand, and pit props
    for r, axis, c in ((ODD_1, "x", GOLD), (ODD_2, "z", GOLD), (EAST_1, "x", PINK), (EAST_2, "x", LIME)):
        x0, x1, z0, z1 = r
        n = int((x1 - x0 if axis == "x" else z1 - z0) // 18.0)
        for k in range(n):
            u = (x0 if axis == "x" else z0) + 18.0 * (k + 0.5)
            for s in (-1, 1):
                at = ((z0 + 0.7) if s < 0 else (z1 - 0.7)) if axis == "x" else ((x0 + 0.7) if s < 0 else (x1 - 0.7))
                if any(n0[0] - 1.6 < (u if axis == "x" else at) < n0[1] + 1.6 and n0[2] - 1.6 < (at if axis == "x" else u) < n0[3] + 1.6
                       for n0, _f, _w in NICHES):
                    continue
                if r == ODD_2 and s > 0 and u > 14.0:
                    continue
                b.box([u, (f + LOFT) / 2.0, at] if axis == "x" else [at, (f + LOFT) / 2.0, u], [1.4, LOFT - f, 1.4], WOOD)
                b.box([u, f + 6.0, at + (0.75 * -s)] if axis == "x" else [at + (0.75 * -s), f + 6.0, u],
                      [1.6, 1.2, 0.2] if axis == "x" else [0.2, 1.2, 1.6], c, material="neon", collide=False)
            b.box([u, LOFT - 0.7, (z0 + z1) / 2.0] if axis == "x" else [(x0 + x1) / 2.0, LOFT - 0.7, u],
                  [1.4, 1.4, z1 - z0 - 0.02] if axis == "x" else [x1 - x0 - 0.02, 1.4, 1.4], WOOD_DARK)
    _museum_rooms(b)
    _museum_road(b)
    _museum_out(b)


def _museum_rooms(b: Area) -> None:
    f = UNDER
    # the lobby: the desk, the map, one way or the other
    b.box([-119.0, f + 1.7, -79.4], [7.0, 3.4, 3.0], CHERRY)
    b.box([-119.0, f + 3.6, -79.4], [7.8, 0.4, 3.8], WHITE)
    picture(b, -112.0, f + 7.6, -84.0, 9.0, 9.0, "bt_map", "z+", CREAM, collide=False)
    b.box([-104.6, f + 1.4, -64.6], [6.0, 2.8, 2.4], "#3a3240", studs=True)
    for x, z, w, d in ((-112.0, -73.0, 14.0, 1.4),):
        strip_light(b, x, z, LOFT, w, "x", "#ffd23a")
    neon(b, -112.0, f + 11.4, -63.0, "THE THING?", 1.9, "#ffd23a", "z-", "write", INK, 17.0, 3.2)
    b.rig("bigthings_neon", -100.8, f + 7.4, -73.0, -math.pi / 2.0, text=">", size=3.4, colour="#ffd23a", mode="chase")
    # the chamber, under the roots of the stump
    rng = random.Random(9)
    x0, x1, z0, z1 = CHAMBER
    for x, z in ((-16.0, 9.0), (16.0, 9.0), (-16.0, 39.0), (16.0, 39.0)):
        for k, (w, c) in enumerate(((6.0, "#6d4128"), (4.6, "#7d4c2e"), (5.4, "#87542f"), (7.0, "#6d4128"))):
            b.box([x + 0.4 * (k % 2), f + 1.7 + 3.4 * k, z], [w, 3.4, w], c, studs=k == 0)
        for k in range(5):
            a = k * 1.3 + x
            b.box([x + math.sin(a) * 3.0, f + 1.2 + 2.4 * k, z + math.cos(a) * 3.0], [1.4, 0.7, 1.4], ("#7dffb0", "#c98aff")[k % 2],
                  material="neon", collide=False)
    for k in range(18):
        x, z = rng.uniform(x0 + 3.0, x1 - 3.0), rng.uniform(z0 + 3.0, z1 - 3.0)
        h = rng.uniform(1.2, 3.6)
        if math.hypot(x, z - 24.0) < 10.0:
            continue
        b.box([x, LOFT - h / 2.0 + 0.05, z], [rng.uniform(1.0, 2.4), h, rng.uniform(1.0, 2.4)], ("#6d4128", "#87542f")[k % 2], collide=False)
    # the case.  The case is empty.  The case is broken from the inside.
    slab(b, (-9.0, 9.0, 15.0, 33.0), f + 1.0, 1.0, "#3a3240", studs=True)
    slab(b, (-7.0, 7.0, 17.0, 31.0), f + 2.0, 1.0, GOLD, material="metal")
    slab(b, (-6.4, 6.4, 17.6, 30.4), f + 2.2, 0.2, "#8dffb0", material="neon")
    for x, z in ((-6.6, 17.4), (6.6, 17.4), (-6.6, 30.6), (6.6, 30.6)):
        b.box([x, f + 7.6, z], [0.8, 11.2, 0.8], GOLD, material="metal")
    b.box([0.0, f + 13.3, 24.0], [14.0, 0.5, 14.0], GOLD, material="metal")
    for x in (-6.7, 6.7):
        b.box([x, f + 7.4, 24.0], [0.3, 10.4, 12.4], "#d8f4f6", material="glass", alpha=0.2)
    b.box([0.0, f + 7.4, 17.3], [12.4, 10.4, 0.3], "#d8f4f6", material="glass", alpha=0.2)
    for x, y, w, h in ((-5.0, 4.0, 2.4, 4.0), (5.2, 3.6, 2.0, 3.2), (-5.4, 10.0, 1.6, 4.4), (4.8, 11.0, 2.8, 3.0), (0.4, 12.0, 5.0, 1.0)):
        b.box([x, f + y, 30.7], [w, h, 0.3], "#d8f4f6", material="glass", alpha=0.24)
    for k in range(9):                                       # what is left of the front, and which way it went
        a = k * 2.4
        tilted(b, math.sin(a) * (2.0 + k * 0.7), f + 0.08, 35.0 + 0.9 * k, [1.1, 0.16, 0.7], "#d8f4f6", yaw=a, material="glass", alpha=0.5)
    for k in range(7):
        s = 1.5 if k % 2 else -1.5
        b.box([s + 0.2 * k, f + 0.06, 36.4 + 3.4 * k], [2.4, 0.12, 2.9], "#8dffb0", material="neon", collide=False)
    b.box([0.0, f + 1.5, 14.4], [9.0, 3.0, 0.8], CREAM)
    picture(b, 0.0, f + 1.6, 14.0, 8.4, 2.6, sign_decal("THE THING? IS OUT. BACK IN 5 MINUTES", CREAM, CHERRY, 3.2), "z-", CREAM, 0.1, collide=False)
    neon(b, 0.0, f + 10.6, 0.7, "THE THING?", 2.6, "#8dffb0", "z+", "sign", INK, 22.0, 4.2)
    neon(b, 0.0, f + 10.6, 47.3, "SEEN IT?", 2.6, "#c98aff", "z-", "sign", INK, 18.0, 4.2)
    for x, z, w in ((0.0, 8.0, 20.0), (0.0, 41.0, 20.0)):
        strip_light(b, x, z, LOFT, w, "x", "#c98aff")
    supply_ammo(b, -21.0, f, 5.0, "x+")
    supply_med(b, 21.6, f, 43.0, "x-")
    barrel_spot(b, 20.0, f, 6.0)
    # the neon graveyard
    boards = ((94.0, 12.0, "z", "EAT", "#ff5a5a", CHERRY), (104.0, 22.0, "x", "BOWL", "#5affea", "#23403f"), (114.0, 34.0, "z", "PIE", "#ff9ac0", "#8c1f33"),
              (92.0, 36.0, "x", "DRIVE-IN", "#ffd23a", "#3a2a5a"), (113.0, 11.0, "x", "GAS", "#ffa03a", "#2b4a3a"))
    for k, (x, z, axis, text, c, back) in enumerate(boards):
        w, h = 11.0, 7.0
        b.box([x, f + 5.4, z], [w, h, 1.0] if axis == "x" else [1.0, h, w], back)
        for s in (-1, 1):
            b.box([x + (s * 4.4 if axis == "x" else 0.0), f + 1.0, z + (0.0 if axis == "x" else s * 4.4)], [0.8, 2.0, 0.8], STEEL_DARK, material="metal")
            size = min(4.0, 9.6 / max(1.0, len(text)) * 1.12)
            b.rig("bigthings_neon", x + (0.0 if axis == "x" else s * 0.7), f + 5.4, z + (s * 0.7 if axis == "x" else 0.0),
                  (0.0 if s > 0 else math.pi) if axis == "x" else (math.pi / 2.0 if s > 0 else -math.pi / 2.0),
                  text=text, size=round(size, 2), colour=c, mode="dead" if k % 2 else "sign")
    strip_light(b, 104.0, 14.0, LOFT, 22.0, "x", "#7f8fe0")
    strip_light(b, 104.0, 34.0, LOFT, 22.0, "x", "#e07fc0")
    picture(b, 104.0, f + 9.4, 4.0, 20.0, 3.4, sign_decal("NEON REST HOME. PLEASE HUM QUIETLY", "#3a3240", "#8ff0ea", 5.8), "z+", "#3a3240", collide=False)
    supply_ammo(b, 121.0, f, 40.0, "x-")
    barrel_spot(b, 100.0, f, 40.0)
    # the hall of the World's Smallest
    _case(b, -13.0, -84.0, "WORLD'S SMALLEST VIOLIN (PLAYING FOR YOU)", (((0.0, 0.2, 0.0), [1.0, 0.3, 0.5], "#a9592c"), ((0.8, 0.25, 0.0), [0.8, 0.16, 0.14], INK)))
    _case(b, 13.0, -84.0, "WORLD'S SMALLEST CINEMA. TWO SCREENS", (((0.0, 0.0, 0.0), [2.6, 1.6, 1.8], CHERRY), ((0.0, 0.7, 0.95), [1.4, 0.5, 0.1], "#fff2b0"),
                                                                 ((0.0, 0.7, -0.95), [1.4, 0.5, 0.1], "#fff2b0")), light="#ff9ac0")
    _case(b, -13.0, -64.0, "WORLD'S SMALLEST DESERT. PLEASE KEEP OFF", (((0.0, 0.0, 0.0), [3.4, 0.4, 3.0], "#eec084"), ((0.8, 0.4, 0.4), [0.24, 0.8, 0.24], "#4e9a4a"),
                                                                    ((-0.8, 0.4, -0.5), [0.8, 0.3, 0.6], "#c55f36")), light="#ffd98a")
    _case(b, 13.0, -64.0, "WORLD'S SMALLEST CAR PARK. FULL", (((0.0, 0.0, 0.0), [3.4, 0.2, 2.6], ASPHALT), ((-0.7, 0.2, 0.0), [0.5, 0.3, 0.9], CHERRY),
                                                           ((0.0, 0.2, 0.0), [0.5, 0.3, 0.9], TURQ), ((0.7, 0.2, 0.0), [0.5, 0.3, 0.9], GOLD)), light="#b8ff9a")
    # and the World's Smallest Thing, under a glass as big as a cartwheel
    slab(b, (-5.0, 5.0, -79.0, -69.0), f + 0.8, 0.8, CREAM, studs=True)
    b.box([0.0, f + 2.4, -74.0], [2.0, 3.2, 2.0], WHITE)
    b.box([0.0, f + 4.02, -74.0], [0.05, 0.05, 0.05], CHERRY, collide=False)
    b.rig("bigthings_magnifier", 0.0, f + 5.4, -74.0)
    for s in (-1, 1):
        picture(b, 0.0, f + 2.4, -74.0 + s * 1.0, 1.8, 2.4, sign_decal("WORLD'S SMALLEST THING", WHITE, INK, 0.8), "z+" if s > 0 else "z-", WHITE, 0.1, collide=False)
    for x in (-13.0, 13.0):
        strip_light(b, x, -74.0, LOFT, 26.0, "z", "#8ff0ea")
    supply_ammo(b, 18.6, f, -74.0, "x-")


def _museum_road(b: Area) -> None:
    """Two hundred miles of highway in eighty yards: the walls painted with
    the drive, the boards by the road, a car to sit out the slow bits in."""
    f = UNDER
    for z in [-50.0 + 8.0 * k for k in range(7)] + [-176.0 + 8.0 * k for k in range(11)]:
        b.box([0.0, f + 0.05, z], [0.7, 0.1, 4.0], "#ffd23a", collide=False)
    signs = ("THE THING?  200 MILES", "THE THING?  150 MILES", "KIDS! IS IT ALIVE?", "THE THING?  40 MILES", "TURN BACK (TO SEE IT AGAIN)", "WHAT IS IT?",
             "THE THING?  1 MILE", "NEARLY THERE", "IS IT BEHIND YOU?")
    spots = [-168.0, -151.0, -134.0, -117.0, -101.0, -42.0, -25.0, -9.0]
    for k, z in enumerate(spots):
        hour = min(3, k // 2)
        for s, face in ((-1, "x+"), (1, "x-")):
            picture(b, s * 7.0, f + 6.2, z, 15.6, 9.4, "bt_road%d" % hour, face, WHITE, 0.25, collide=False)
        s = -1 if k % 2 else 1
        picture(b, s * 6.7, f + 8.0, z, 8.0, 4.0, sign_decal(signs[k], (GOLD, CREAM, TURQ)[k % 3], INK, 2.0), "x-" if s > 0 else "x+", GOLD, 0.5, collide=False)
    # one car of the family that never got there
    b.box([-3.4, f + 1.9, -140.0], [5.6, 2.6, 13.0], "#6fc3e8", material="metal")
    b.box([-3.4, f + 3.9, -140.6], [5.0, 1.6, 6.4], "#2b3a44", material="metal")
    b.box([-3.4, f + 4.9, -140.6], [5.2, 0.4, 6.8], "#6fc3e8", material="metal")
    for dz in (-4.2, 4.2):
        for dx in (-2.7, 2.7):
            b.cyl([-3.4 + dx, f + 1.2, -140.0 + dz], [2.4, 0.7, 2.4], INK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for dx in (-1.8, 1.8):
        b.box([-3.4 + dx, f + 2.2, -133.4], [1.0, 0.8, 0.2], "#fff2b0", material="neon", collide=False)
    b.rig("bigthings_neon", -13.0, f + 7.4, -193.2, 0.0, text="THIS WAY >", size=2.0, colour="#ffd23a", mode="chase")
    picture(b, 7.0, f + 6.6, -187.0, 11.0, 6.0, sign_decal("THE THING? YOU HAVE GONE TOO FAR", CREAM, CHERRY, 1.8), "x-", CREAM, collide=False)


def _museum_out(b: Area) -> None:
    """Under the Lumberjack: the machinery; and the way out to the creek,
    which could not be better signed."""
    f = UNDER
    x0, x1, z0, z1 = WORKS_2
    b.rig("bigthings_gears", x0 + 0.8, f + 6.6, 110.0, math.pi / 2.0)
    b.rig("bigthings_gears", x1 - 0.8, f + 6.6, 110.0, -math.pi / 2.0)
    for x in (x0 + 2.0, x1 - 2.0):
        b.box([x, f + 0.7, 110.0], [3.0, 1.4, 20.0], STEEL_DARK, studs=True)
    for z in (101.0, 119.0):
        b.box([x0 + 2.4, f + 7.0, z], [2.0, 13.2, 2.0], GOLD, material="metal")
        b.box([x1 - 2.4, f + 7.0, z], [2.0, 13.2, 2.0], GOLD, material="metal")
    strip_light(b, 0.0, 110.0, LOFT, 16.0, "z", "#ffb84a")
    picture(b, 0.0, f + 11.2, z1, 11.6, 2.6, sign_decal("LEFT LEG  <  VOICE  >  RIGHT LEG", GOLD, INK, 4.4), "z-", GOLD, 0.3, collide=False)
    a = (WAY_OUT[0], WAY_OUT[1])
    steps(b, "z", 122.0, 146.0, a[0], a[1], f, -10.0, "#c98f55", base=f - 0.4, nose=GOLD)
    slab(b, (a[0], a[1], 146.0, 158.0), -10.0, 10.4, SAND, studs=True)
    # the World's Largest Exit Sign
    for x in (-18.0, 18.0):
        b.box([x, 7.0, 141.4], [2.4, 14.0, 2.4], STEEL_DARK, material="metal")
    b.box([0.0, 9.0, 141.6], [40.0, 13.0, 1.6], "#0f5a34")
    b.rig("bigthings_neon", 0.0, 9.8, 142.8, 0.0, text="< EXIT >", size=7.0, colour="#7dffb0", mode="sign", thick=0.16)
    picture(b, 0.0, 4.2, 142.4, 30.0, 2.0, sign_decal("WORLD'S LARGEST EXIT SIGN (NO EXIT)", "#0f5a34", WHITE, 12.0), "z+", "#0f5a34", 0.12, collide=False)
    b.box([0.0, 9.0, 140.7], [38.0, 11.0, 0.3], CREAM)


# ======================================================= between the giants
def _board(b: Area, x: float, z: float, facing: str) -> None:
    """YOU ARE HERE (give or take): the park's map on two posts."""
    y = _LAND[-1].floor(x, z)
    along = facing[0] == "z"
    for s in (-1, 1):
        b.box([x + (4.2 * s if along else 0.0), y + 5.0, z + (0.0 if along else 4.2 * s)], [0.9, 10.0, 0.9], WOOD_DARK)
    b.box([x, y + 6.4, z], [9.4, 8.6, 0.6] if along else [0.6, 8.6, 9.4], WOOD)
    b.box([x, y + 11.2, z], [11.0, 1.0, 2.6] if along else [2.6, 1.0, 11.0], CHERRY)
    ox, oz = OUT[facing]
    picture(b, x + ox * 0.3, y + 6.4, z + oz * 0.3, 8.0, 7.6, "bt_map", facing, CREAM, 0.14)


def _signpost(b: Area, x: float, z: float, arms: Sequence[Tuple[str, str, str]]) -> None:
    """A finger post: ``(words, the way it points, its colour)`` an arm."""
    y = _LAND[-1].floor(x, z)
    b.box([x, y + 7.0, z], [1.0, 14.0, 1.0], WHITE)
    b.box([x, y + 14.4, z], [1.8, 0.8, 1.8], CHERRY)
    for k, (text, way, c) in enumerate(arms):
        h = y + 12.6 - 1.9 * k
        ox, oz = OUT[way]
        p = [x + ox * 3.4, h, z + oz * 3.4]
        for s in (-1, 1):
            face = ("z+" if s > 0 else "z-") if ox else ("x+" if s > 0 else "x-")
            fx, fz = OUT[face]
            picture(b, p[0], h, p[2], 6.6, 1.5, sign_decal(text, c, WHITE, 4.4), face, c, 0.2)
        b.box([x + ox * 7.1, h, z + oz * 7.1], [0.9, 0.9, 0.3] if ox else [0.3, 0.9, 0.9], c)


def _footprints(b: Area) -> None:
    """There are boot prints as long as a bus all the way down from the
    hoodoos.  They stop where the Lumberjack stands."""
    way = [(246.0, 78.0, -0.5), (216.0, 58.0, -1.0), (176.0, 60.0, -1.4), (150.0, 78.0, -1.3), (84.0, 128.0, -1.3)]
    for k, (x, z, yaw) in enumerate(way):
        y = _LAND[-1].floor(x, z)
        for u, w, l in ((3.4, 9.0, 11.0), (-6.4, 7.6, 6.0)):
            dx, dz = math.sin(yaw) * u, math.cos(yaw) * u
            gy = _LAND[-1].floor(x + dx, z + dz)
            if abs(gy - y) < 0.7:
                b.box([x + dx, gy + 0.05, z + dz], [w, 0.06, l], "#8a5a3a", r=[0.0, yaw, 0.0], collide=False)


def _picnic(b: Area) -> None:
    """The World's Largest Picnic, left where it was when somebody shouted:
    a sandwich to shelter behind, an apple, and the ants (a rig)."""
    x0, x1, z0, z1 = 66.0, 114.0, -64.0, -42.0
    y = _LAND[-1].floor(90.0, -53.0)
    for i in range(8):
        for k in range(4):
            x, z = x0 + 6.0 * i, z0 + 5.5 * k
            c = (CHERRY, "#f58a98", WHITE)[(i % 2) + (k % 2)]
            slab(b, (x, x + 6.0, z, z + 5.5), y + 0.12, 0.3, c)
    px, pz = 78.0, -54.0
    b.cyl([px, y + 0.5, pz], [16.0, 0.9, 16.0], WHITE)
    b.cyl([px, y + 0.95, pz], [11.0, 0.3, 11.0], "#d8e8f0", collide=False)
    for k, (h, w, c) in enumerate(((1.5, 10.0, "#e8c48a"), (0.6, 10.8, "#5fb84e"), (0.9, 10.2, CHERRY), (0.7, 10.6, GOLD), (1.5, 10.0, "#d9ae6a"))):
        yy = y + 1.1 + (0.0, 1.5, 2.1, 3.0, 3.7)[k]
        b.box([px, yy + h / 2.0, pz], [w, h, 7.6 + 0.3 * (k % 3)], c, studs=k == 4)
    ax, az = 101.0, -48.0
    b.box([ax, y + 3.0, az], [6.4, 5.4, 6.4], CHERRY)
    b.box([ax, y + 5.9, az], [4.4, 0.6, 4.4], "#c21e34")
    b.box([ax, y + 7.1, az], [0.7, 2.2, 0.7], WOOD_DARK)
    b.box([ax + 1.5, y + 7.6, az], [2.6, 0.4, 1.3], "#4e9a4a")
    b.box([102.0, y + 0.7, -59.0], [15.0, 0.8, 1.6], "#cfd6dc", material="metal")                   # a knife, dropped
    b.box([112.4, y + 0.8, -59.0], [6.0, 1.0, 1.8], TURQ)
    b.rig("bigthings_ants", 90.0, y + 0.14, -53.0, way_path=[[64.0, y + 0.1, -38.0], [84.0, y + 0.1, -40.0], [93.0, y + 0.1, -50.0], [92.0, y + 0.1, -60.0],
                                                             [70.0, y + 0.1, -66.0], [60.0, y + 0.1, -56.0], [62.0, y + 0.1, -42.0]])


def _mousetrap(b: Area) -> None:
    """The World's Largest Mousetrap, set.  It goes off when they come."""
    x, z = -62.0, -46.0
    y = _LAND[-1].floor(x, z)
    b.box([x, y + 0.9, z], [30.0, 1.8, 15.0], "#d9a566", studs=True)
    b.box([x, y + 2.1, z], [1.6, 0.8, 15.0], "#8d8a96", material="metal")
    b.box([x + 9.6, y + 3.3, z], [5.0, 3.0, 4.6], GOLD)
    b.box([x + 10.0, y + 5.2, z + 0.6], [3.6, 0.9, 3.0], "#ffd23a")
    b.box([x + 9.6, y + 2.0, z], [7.0, 0.5, 6.4], "#8d8a96", material="metal")
    picture(b, x, y + 1.0, z + 7.5, 20.0, 1.5, sign_decal("WORLD'S LARGEST MOUSETRAP. 0 CAUGHT", "#d9a566", CHERRY, 12.0), "z+", "#d9a566", 0.1)
    b.rig("bigthings_snap", x, y + 2.2, z)


def _playground(b: Area) -> None:
    """In front of the gift shop: the World's Longest Hopscotch, a sandpit
    that says it is the desert, and things on springs."""
    y = _LAND[-1].floor(162.0, 26.0)
    n = 0
    for k in range(10):
        for s in ((0.0,) if k % 3 != 1 else (-2.2, 2.2)):
            n += 1
            x, z = 146.0 + 4.0 * k, 29.0 + s
            b.box([x, y + 0.05, z], [3.7, 0.08, 4.1], ("#ffd23a", "#ff9ac0", "#8ff0ea")[n % 3], collide=False)
    b.box([188.0, y + 1.6, 33.0], [0.5, 3.2, 0.5], WOOD_DARK)
    wall_sign(b, 188.0, y + 4.4, 33.0, 8.0, 2.8, sign_decal("WORLD'S LONGEST HOPSCOTCH. 999,988 TO GO", CREAM, CHERRY, 2.9), "x-", CREAM)
    room_walls(b, (146.0, 168.0, -36.0, -18.0), 1.4, y - 0.4, y + 1.3, CHERRY)
    slab(b, (147.4, 166.6, -34.6, -19.4), y + 0.8, 0.8, SAND, studs=True)
    for k, (x, z, h) in enumerate(((151.0, -31.0, 3.0), (153.6, -30.0, 2.0), (151.6, -28.2, 1.6))):
        b.box([x, y + 0.8 + h / 2.0, z], [2.6, h, 2.6], "#e0b070", studs=True)
    b.cyl([161.0, y + 2.4, -24.0], [5.0, 3.4, 5.0], TURQ)
    b.box([161.0, y + 4.3, -24.0], [0.5, 0.5, 5.6], WHITE)
    wall_sign(b, 157.0, y + 3.4, -36.6, 9.0, 2.6, sign_decal("THE DESERT (PARKS DEPT)", CREAM, INK, 3.4), "z-", CREAM)
    b.rig("bigthings_springers", 176.0, y, -30.0)
    for x in (174.0, 182.0):
        b.box([x, y + 2.0, -30.0], [3.0, 4.0, 5.0], GOLD, alpha=0.0)


def _planting(b: Area) -> None:
    """Beds, benches, sage, cactus and rocks, wherever nothing else is."""
    rng = random.Random(0x5A6E)
    for area in ((-34.0, -14.0, -148.0, -142.0), (14.0, 34.0, -148.0, -142.0), (-60.0, -50.0, -122.0, -112.0), (34.0, 44.0, -58.0, -52.0),
                 (-44.0, -34.0, -56.0, -50.0), (-76.0, -72.0, 0.0, 20.0), (-76.0, -72.0, 34.0, 54.0), (132.0, 138.0, -38.0, -28.0),
                 (132.0, 138.0, 28.0, 38.0), (-170.0, -162.0, -22.0, -12.0), (-170.0, -162.0, 40.0, 50.0), (112.0, 118.0, -140.0, -130.0),
                 (-150.0, -140.0, -90.0, -84.0), (136.0, 144.0, -84.0, -78.0)):
        x, z = (area[0] + area[1]) / 2.0, (area[2] + area[3]) / 2.0
        flowers(b, area, _LAND[-1].floor(x, z), rng, 7)
    for x, z, along in ((-20.0, -44.0, "x"), (20.0, -44.0, "x"), (-70.0, 27.0, "z"), (-34.0, 128.0, "x"), (142.0, -24.0, "z"), (142.0, 24.0, "z"),
                        (-166.0, -4.0, "z"), (-206.0, -88.0, "x"), (-100.0, 72.0, "x"), (120.0, 84.0, "x")):
        bench(b, x, z, along, CORAL, y=_LAND[-1].floor(x, z))
    for k, (x, z, s) in enumerate(((-252.0, -84.0, 1.5), (-236.0, -48.0, 1.1), (-150.0, -52.0, 1.2), (-262.0, 66.0, 1.3), (-244.0, 142.0, 1.2),
                                   (-150.0, 132.0, 1.0), (-96.0, 84.0, 1.1), (-92.0, 214.0, 1.2), (46.0, 196.0, 1.1), (74.0, 226.0, 1.4),
                                   (150.0, 196.0, 1.0), (240.0, 176.0, 1.2), (262.0, 120.0, 1.3), (244.0, -66.0, 1.2), (130.0, -62.0, 1.1),
                                   (-96.0, -210.0 - 8.0, 1.2), (64.0, -254.0, 1.3), (206.0, -232.0, 1.1), (-240.0, -262.0, 1.3), (110.0, 62.0, 1.0),
                                   (168.0, 74.0, 1.2), (-64.0, 196.0, 1.0))):
        cactus(b, x, _LAND[-1].floor(x, z), z, s, k)
    n = 0
    while n < 120:
        x, z = rng.uniform(-262.0, 262.0), rng.uniform(-262.0, 262.0)
        i = int((x + _LAND[-1].reach) // CELL)
        k = int((z + _LAND[-1].reach) // CELL)
        if not _LAND[-1].cover[i][k].startswith(("grass", "sand", "dirt")) or not _bare(b, x, z):
            n += 0.25
            continue
        n += 1
        y = _LAND[-1].floor(x, z)
        s = rng.uniform(0.8, 1.5)
        if n % 7 == 0:
            c = rng.choice(("#9c4238", "#c55f36", "#eeb67a"))
            b.box([x, y + 1.1 * s, z], [4.0 * s, 2.4 * s, 3.4 * s], c, studs=True)
            b.box([x + 1.6 * s, y + 0.7 * s, z + 1.4 * s], [2.6 * s, 1.6 * s, 2.2 * s], rng.choice(("#b9553f", "#d9835a")), studs=True)
        else:
            c = rng.choice(("#8f9f5a", "#a3a34a", "#7f9450", "#b0a04a"))
            b.box([x, y + 0.8 * s, z], [2.6 * s, 1.6 * s, 2.4 * s], c, collide=False, tag="bush")
            b.box([x + 0.5 * s, y + 1.9 * s, z - 0.3 * s], [1.6 * s, 1.0 * s, 1.5 * s], c, collide=False, tag="bush")
            if n % 3 == 0:
                b.box([x - 0.6 * s, y + 1.9 * s, z + 0.6 * s], [0.7, 0.7, 0.7], rng.choice((PINK, GOLD, WHITE, CHERRY)), collide=False, tag="bush")


def _bare(b: Area, x: float, z: float) -> bool:
    """Is there nothing built within a stride or two of here?"""
    grid = _BUILT
    return not any((int(x // 8.0) + i, int(z // 8.0) + k) in grid for i in (-1, 0, 1) for k in (-1, 0, 1))


_BUILT: set = set()


def _survey(b: Area, first: int) -> None:
    """Note which squares of the park have something standing in them."""
    _BUILT.clear()
    for part in b.parts[first:]:
        x, z = part["p"][0] - b.ox, part["p"][2] - b.oz
        w, h, d = part["s"]
        if max(abs(x), abs(z)) > 300.0 or max(w, d) > 120.0 or part["p"][1] + h / 2.0 < land_top(x, z) - 1.0:
            continue
        for i in range(int((x - w / 2.0) // 8.0), int((x + w / 2.0) // 8.0) + 1):
            for k in range(int((z - d / 2.0) // 8.0), int((z + d / 2.0) // 8.0) + 1):
                _BUILT.add((i, k))


def _grounds(b: Area, first: int) -> None:
    for x, z, facing in ((-30.0, -140.0, "z-"), (28.0, -46.0, "z+"), (-78.0, -2.0, "x+"), (134.0, 22.0, "x-"), (-36.0, 200.0, "z-"),
                         (-164.0, 36.0, "x+"), (126.0, -84.0, "z+")):
        _board(b, x, z, facing)
    _signpost(b, 12.0, -48.0, (("SHOE", "x-", "#8a4fd0"), ("PIANO", "x+", "#a9592c"), ("TEA", "z-", "#168a8c"), ("TIMBER", "z+", CHERRY)))
    _signpost(b, -124.0, 82.0, (("TWINE", "x-", "#a8803a"), ("CHICKEN", "z+", CHERRY), ("SHOE", "z-", "#8a4fd0"), ("GERALD", "x-", "#168a8c")))
    _signpost(b, 128.0, 52.0, (("DINOSAUR", "x+", "#3f9a44"), ("GOLF", "z+", "#1f7a48"), ("ELEPHANT", "z-", "#d9659a")))
    _signpost(b, -70.0, 190.0, (("WHICH WAY", "x-", "#6b35ae"), ("IS UP", "z+", "#6b35ae"), ("DOWN", "z-", "#6b35ae")))
    _footprints(b)
    _picnic(b)
    _mousetrap(b)
    _playground(b)
    _survey(b, first)
    _planting(b)


# ==================================================== lamps, string, weeds
def _lights(b: Area) -> None:
    """The park's lamps along its paths, and the coloured bulbs round the
    stump, post to post."""
    for k, (x, z) in enumerate(((-24.0, -146.0), (24.0, -146.0), (-60.0, -128.0), (58.0, -134.0), (-62.0, -84.0), (56.0, -60.0),
                                (-92.0, -92.0), (-78.0, -44.0), (84.0, -38.0), (128.0, -78.0), (-72.0, 74.0), (-148.0, 24.0),
                                (-166.0, 4.0), (-166.0, 24.0), (-140.0, 70.0), (-100.0, 126.0), (-60.0, 104.0), (62.0, 100.0),
                                (118.0, 82.0), (132.0, -14.0), (132.0, 14.0), (146.0, -36.0), (146.0, 38.0), (182.0, -76.0),
                                (218.0, -80.0), (222.0, 48.0), (202.0, 128.0), (-206.0, 66.0), (-200.0, -66.0), (-152.0, -86.0),
                                (-104.0, -92.0), (-14.0, 190.0), (-34.0, 190.0), (122.0, 206.0), (-118.0, 190.0), (112.0, -218.0),
                                (198.0, -218.0), (-8.0, -218.0), (-46.0, -230.0), (-100.0, -216.0))):
        lamp(b, x, land_top(x, z), z, 13.0, (TURQ, CHERRY, GOLD)[k % 3])
    posts = []
    n = 14
    for k in range(n):
        a = 2.0 * math.pi * (k + 0.5) / n
        x, z = STUMP[0] + math.sin(a) * 68.0, STUMP[1] + math.cos(a) * 66.0
        y = land_top(x, z)
        if abs(x) < 50.0 and z > 82.0:                       # (the Lumberjack's boots are in the way)
            continue
        if x > 60.0:                                         # (and the piano's keys)
            continue
        b.cyl([x, y + 8.0, z], [1.0, 16.0, 1.0], CREAM)
        b.box([x, y + 0.6, z], [2.6, 1.2, 2.6], CHERRY)
        b.sphere([x, y + 16.6, z], [1.8, 1.8, 1.8], GOLD, material="neon")
        posts.append([round(x, 2), round(y + 15.6, 2), round(z, 2)])
    b.rig("bigthings_bulbs", 0.0, 16.0, 24.0, posts_path=posts, open=[_gap(posts)])


def _gap(posts: Sequence[Sequence[float]]) -> int:
    """The one place the ring of bulbs does not close: its widest."""
    return max(range(len(posts)), key=lambda i: math.dist(posts[i], posts[(i + 1) % len(posts)]))


def _loose_end(b: Area) -> None:
    """Follow the string."""
    way = [(-174.0, 40.0), (-164.0, 52.0), (-160.0, 66.0), (-148.0, 74.0), (-150.0, 86.0)]
    pts = []
    for x, z in way:
        pts.append([x, land_top(x, z) + 0.3, z])
    x, z = -152.0, 92.0
    b.rig("bigthings_cat", x, land_top(x, z), z, math.pi, way_path=pts)
    b.box([x, land_top(x, z) + 1.6, z - 0.4], [2.8, 3.2, 4.0], "#f2a24a", alpha=0.0)
    b.box([x + 5.0, land_top(x + 5.0, z) + 1.6, z], [0.6, 3.2, 0.6], WOOD_DARK)
    wall_sign(b, x + 5.0, land_top(x + 5.0, z) + 4.4, z, 6.4, 3.0, sign_decal("WORLD'S MOST ORDINARY CAT", CREAM, INK, 2.1), "z-", CREAM)


def _wild(b: Area) -> None:
    """Weeds, wings, and the exhibit that got out."""
    b.rig("bigthings_weed", 0.0, 0.0, 0.0, way_path=[[-262.0, 6.2, -207.4], [262.0, 6.2, -207.4]], n=3, v=13.0)
    b.rig("bigthings_weed", 0.0, 0.0, 0.0, way_path=[[x, -10.0, gully_line(x)] for x in range(-248, 249, 31)], n=3, v=8.0, r=1.9)
    b.rig("bigthings_wings", 150.0, 60.0, 190.0)
    f = UNDER + 3.4
    spots = [[86.4, f, 41.6], [-21.8, f, 45.6], [-12.4, f, 120.4], [-101.6, f, -82.6], [-32.6, f, -181.4], [-57.8, f, -64.0], [122.6, f, 6.0],
             [-20.6, f, -56.0], [-38.0, 24.0, 247.0], [-27.6, 32.6, 245.0], [-239.4, 25.4, 214.0], [-201.0, 3.6, -140.6], [97.0, 17.6, 73.0]]
    b.rig("bigthings_eyes", 0.0, 0.0, 0.0, spots_path=spots)


# ================================================= who comes, and from where
def _infected(b: Area) -> None:
    for x, z, tag in ((-256.0, -196.0, "the road"), (250.0, -203.0, "the painted tunnel"), (-252.0, -236.0, "the badlands"),
                      (-170.0, -262.0, "Tailfin Row"), (24.0, -262.0, ""), (98.0, -262.0, ""), (204.0, -262.0, "the doughnut's bins"),
                      (252.0, -236.0, ""), (252.0, -102.0, ""), (256.0, -58.0, ""), (260.0, 34.0, ""), (258.0, 88.0, "Hoodoo Alley"),
                      (228.0, 126.0, "Hoodoo Alley"), (258.0, 150.0, "the creek"), (250.0, 208.0, ""), (222.0, 256.0, ""), (140.0, 256.0, ""),
                      (92.0, 248.0, ""), (44.0, 258.0, "the hillside"), (-78.0, 258.0, "the hillside"), (-122.0, 262.0, ""),
                      (-254.0, 232.0, "the chicken's hill"), (-258.0, 160.0, "the creek"), (-260.0, 94.0, ""), (-262.0, 14.0, ""),
                      (-260.0, -62.0, ""), (-262.0, -138.0, "the motel's back"), (-20.0, 176.0, "the creek"), (150.0, 172.0, "the creek"),
                      (-150.0, 162.0, "the creek")):
        b.zombie_spawn(x, z, tag, _LAND[-1].floor(x, z))
    for x, z, y in ((-118.0, -79.0, UNDER), (106.0, 39.0, UNDER), (0.0, 112.0, UNDER), (-27.0, -198.0, UNDER), (158.0, 8.0, UNDER)):
        b.zombie_spawn(x, z, "THE THING?", y)


def _named(b: Area) -> None:
    for x, z, name, use in (
            (0, -100, "the Teapot Cafe", "shp"), (92, -100, "the World's Largest Teacup", "ec"), (0, 24, "the Stump", "r"),
            (0, 108, "the Lumberjack", "spe"), (18, 129, "the Lumberjack's string", "h"), (-112, 20, "the Shoe House", "spc"),
            (-112, -40, "the shoebox", "e"), (76, 24, "the Upright Piano", "spc"), (214, 6, "the Dinosaur", "sp"),
            (126, 6, "the dinosaur's mouth", "ep"), (211, -118, "the Pink Elephant", "spc"), (-214, 14, "the Ball of Twine", "spe"),
            (-122, -120, "the Pineapple Motel", "sh"), (-202, -100, "the motel pool", "h"), (-196, 100, "Gerald's wheel", "e"),
            (-236, 95, "the Powerhouse", "sp"), (-196, 222, "the Giant Chicken", "spc"), (-234, 216, "the Easter egg", "e"),
            (184, 214, "the Jackalope", "spc"), (-20, 236, "the Mystery Spot", "se"), (94, 108, "the mini-golf", "ec"),
            (0, -164, "the car park", "h"), (110, -156, "the roadside giants", "h"), (152, -248, "the Hole Truth", "sp"),
            (-170, -236, "Tailfin Row", "cr"), (-27, -258, "THE THING?", "er"), (230, 100, "Hoodoo Alley", "r"),
            (0, 156, "the World's Largest Exit Sign", "re"), (132, 162, "the Ruler", "r"), (-128, 160, "the Harmonica", "r")):
        b.landmark(float(x), float(z), name, use)
    b.camera(6.0, 20.0, -232.0, 0.0, 34.0, -60.0)
    b.camera(-40.0, 26.0, -46.0, 14.0, 48.0, 110.0)
    b.camera(168.0, 34.0, -40.0, 100.0, 40.0, 40.0)
    b.camera(-150.0, 46.0, 176.0, -20.0, 20.0, 20.0)
    b.camera(0.0, -13.5, 4.0, 0.0, -14.0, 40.0)


def _solid(b: Area) -> None:
    """Anything upright that a body could come up against stops it, however
    small: only paint, leaves, light on the ceiling and things at an angle
    are for looking at."""
    for part in b.parts[b.start:]:
        if part.get("col") or part.get("a", 1.0) < 0.95 or part["t"] == "cone":
            continue
        rx, ry, rz = part.get("r", (0.0, 0.0, 0.0))
        quarter = ry / (math.pi / 2.0)
        if abs(rx) > 1e-3 or abs(rz) > 1e-3 or abs(quarter - round(quarter)) > 1e-3:
            continue
        x, z = part["p"][0] - b.ox, part["p"][2] - b.oz
        if part["s"][1] > 0.32 and max(abs(x), abs(z)) < 300.0:
            part["col"] = 1


def _give_way(b: Area, first: int) -> None:
    """No two faces on one plane, or they shimmer: everything here is laid on
    the same grid of fours and twos, so whatever was built later, from part
    ``first`` on, draws its face in by a hair where it falls on another's."""
    planes: Dict[Tuple[int, int, float], List[Tuple[float, float, float, float, int]]] = {}
    sides: Dict[int, Tuple[float, float, float]] = {}
    for n in range(b.start, len(b.parts)):
        part = b.parts[n]
        if part["t"] != "box":
            continue
        rx, ry, rz = part.get("r", (0.0, 0.0, 0.0))
        quarter = ry / (math.pi / 2.0)
        if abs(rx) > 1e-3 or abs(rz) > 1e-3 or abs(quarter - round(quarter)) > 1e-3:
            continue
        w, h, d = part["s"]
        size = (d, h, w) if int(round(quarter)) % 2 else (w, h, d)
        sides[n] = size
        lo = [part["p"][i] - size[i] / 2.0 for i in range(3)]
        hi = [part["p"][i] + size[i] / 2.0 for i in range(3)]
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            for way, at in ((-1, lo[axis]), (1, hi[axis])):
                planes.setdefault((axis, way, round(at, 3)), []).append((lo[u], hi[u], lo[v], hi[v], n))
    moves: Dict[int, List[Tuple[int, int, float]]] = {}
    for (axis, way, _at), faces in planes.items():
        if len(faces) < 2 or all(f[4] < first for f in faces):
            continue
        faces.sort()
        clash: Dict[int, List[int]] = {}
        for i, f in enumerate(faces):
            for g in faces[i + 1:]:
                if g[0] >= f[1] - 1e-6:
                    break
                if max(f[4], g[4]) < first:
                    continue
                du, dv = min(f[1], g[1]) - g[0], min(f[3], g[3]) - max(f[2], g[2])
                if dv > 1e-6 and du * dv > 0.25:
                    clash.setdefault(max(f[4], g[4]), []).append(min(f[4], g[4]))
        step: Dict[int, int] = {}
        for n in sorted(clash):
            taken = {step.get(m, 0) for m in clash[n]}
            step[n] = next(k for k in range(1, 99) if k not in taken)
            moves.setdefault(n, []).append((axis, way, 0.045 * step[n]))
    for n, list_ in moves.items():
        part, size = b.parts[n], list(sides[n])
        p = list(part["p"])
        for axis, way, d in list_:
            if size[axis] - d < 0.05:                      # (paint: it stands out by a hair instead)
                d = -d
            size[axis] -= d
            p[axis] -= way * d / 2.0
        if int(round(part.get("r", (0.0, 0.0, 0.0))[1] / (math.pi / 2.0))) % 2:
            size = [size[2], size[1], size[0]]
        part["p"] = [round(v, 4) for v in p]
        part["s"] = [round(v, 4) for v in size]


def build(b: Area) -> None:
    b.extra.update({"weather": "dust", "accent": "#e0263c"})
    land = shape_land()
    _lots(land)
    land.cut((SHOE_X - 4.3, SHOE_X + 4.3, -62.0, -22.0), UNDER)
    land.cut((-31.3, -22.7, -252.0, -222.0), UNDER)
    land.cut((-31.3, -22.7, -222.0, -208.0), UNDER, -2.4)
    land.cut((174.0, 188.0, 3.7, 12.3), UNDER, -2.4)
    land.cut((188.0, 222.4, 3.7, 12.3), UNDER)
    _LAND[:] = [land]
    _dig_museum(land)
    land.lay(b)
    first = len(b.parts)
    _badlands(b, land)
    _teapot(b)
    _teacup(b)
    _stump(b)
    _jack(b)
    _jack_inside(b)
    _scaffold(b)
    _string(b)
    _shoe(b)
    _piano(b)
    _dinosaur(b)
    _elephant(b)
    _twine(b)
    _motel(b)
    _powerhouse(b)
    _chicken(b)
    _jackalope(b)
    _mystery(b)
    _golf(b)
    _bridges(b)
    _giants(b)
    _lot(b)
    _highway(b)
    _doughnut(b)
    _tailfins(b)
    _kiosk(b)
    _hoodoos(b)
    _museum(b)
    b.rig("bigthings_sunset", 0.0, 0.0, 0.0)
    b.rig("bigthings_head", 0.0, 98.0, 109.0)
    b.rig("bigthings_ticker", 0.0, 53.1, 94.0, half=33.0, hide=8.6)
    b.rig("bigthings_axe", 45.0, 84.0, 112.0, foot_p=[26.0, 3.0, 62.0])
    _lights(b)
    _loose_end(b)
    _wild(b)
    _grounds(b, first)
    _infected(b)
    _named(b)
    _solid(b)
    _give_way(b, first)
