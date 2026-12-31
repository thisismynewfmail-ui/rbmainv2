"""Grounds and odds and ends for Prop Panic's newer places: covers laid on a
raised level, stepped hills, boulders, tower roofs, battlements, fences --
and the hiding places and search stops every place gives its bots, checked
against the place's own solids as they are marked.

Everything follows the kit's rules (app/game/maps/events/kit.py): solids
abut, covers never overlap (a :class:`Layer` carves each new rectangle round
what it already holds, the way ``Surfaces`` does on the ground), every tier
of a hill sits on the one below it, and anything a body can reach is solid.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import carve, crenels, plate, rect, slab
from ...lastlight.kit import Surfaces  # noqa: F401  (re-exported)

Rect = Tuple[float, float, float, float]

BODY_W, BODY_H, BODY_D = 3.2, 5.4, 2.0      # app.game.instance.PLAYER_SIZE


class Layer:
    """Covers laid on a raised level (a terrace, a crag top, a deck): each
    a box from ``base`` up to its own top, carved round everything laid on
    this layer before it -- so they never overlap, and a lower cover never
    hides under a higher one."""

    def __init__(self, b, base: float):
        self.b = b
        self.base = float(base)
        self.laid: List[Rect] = []

    def lay(self, area: Rect, top: float, colour: str, collide: bool = True, studs: bool = False,
            material: str = "", decal: str = "") -> None:
        pieces = carve(area, self.laid)
        self.laid.append(area)
        for x0, x1, z0, z1 in pieces:
            if x1 - x0 < 1e-3 or z1 - z0 < 1e-3:
                continue
            part = self.b.box([(x0 + x1) / 2.0, (self.base + top) / 2.0, (z0 + z1) / 2.0],
                              [x1 - x0, top - self.base, z1 - z0], colour, collide=collide,
                              studs=studs, material=material, decal=decal)
            if decal:
                part["dw"] = 1

    def reserve(self, area: Rect) -> None:
        self.laid.append(area)


def tiers(s, area: Rect, steps: Sequence[Tuple[float, float]], colour: str,
          top_colour: str = "", material: str = "") -> List[Rect]:
    """A stepped hill on a ``Surfaces`` (or ``Layer``): ``steps`` is
    (inset, top) from the outside in, each tier inset from the last and
    higher; the highest is laid first so the lower ones fit round it.
    Returns the tiers' rectangles, outermost first."""
    x0, x1, z0, z1 = area
    rects = []
    for inset, top in steps:
        rects.append((rect(x0 + inset, x1 - inset, z0 + inset, z1 - inset), top))
    for i in range(len(rects) - 1, -1, -1):
        r, top = rects[i]
        colour_i = top_colour if (top_colour and i == len(rects) - 1) else colour
        s.lay(r, top, colour_i, studs=True, material=material)
    return [r for r, _ in rects]


def boulder(b, x: float, z: float, y: float, size: float, colour: str, seed: int = 0) -> None:
    """A rock: a squat block with a smaller one on it, solid."""
    rng = random.Random(seed * 7919 + int(x * 13 + z * 7))
    w, d = size * rng.uniform(0.8, 1.2), size * rng.uniform(0.7, 1.1)
    h = size * rng.uniform(0.45, 0.7)
    b.box([x, y + h / 2.0, z], [w, h, d], colour)
    h2 = h * rng.uniform(0.4, 0.7)
    b.box([x + w * rng.uniform(-0.12, 0.12), y + h + h2 / 2.0, z + d * rng.uniform(-0.1, 0.1)],
          [w * 0.62, h2, d * 0.6], colour)


def scatter(rng: random.Random, area: Rect, n: int, keep_out: Sequence[Rect] = (),
            gap: float = 6.0) -> List[Tuple[float, float]]:
    """``n`` points in ``area``, ``gap`` apart, none inside ``keep_out``."""
    x0, x1, z0, z1 = area
    out: List[Tuple[float, float]] = []
    tries = 0
    while len(out) < n and tries < n * 40:
        tries += 1
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        if any(k[0] - 1.0 < x < k[1] + 1.0 and k[2] - 1.0 < z < k[3] + 1.0 for k in keep_out):
            continue
        if any(math.hypot(x - a, z - c) < gap for a, c in out):
            continue
        out.append((round(x, 2), round(z, 2)))
    return out


def stepped_roof(b, area: Rect, y: float, colour: str, tiers_n: int = 4, rise: float = 1.4,
                 inset: float = 0.0, spire: str = "", spire_h: float = 0.0,
                 trim: str = "") -> float:
    """A hipped roof in steps on a flat top whose height is ``y``: each tier
    narrower all round; an optional spire (a cone) on top.  Returns the top."""
    x0, x1, z0, z1 = area
    w, d = x1 - x0, z1 - z0
    top = y
    for i in range(tiers_n):
        k = (i + 1) / (tiers_n + 0.8)
        r = rect(x0 + w / 2.0 * k + inset, x1 - w / 2.0 * k - inset,
                 z0 + d / 2.0 * k + inset, z1 - d / 2.0 * k - inset)
        slab(b, r, top + rise, rise, trim if (trim and i == 0) else colour)
        top += rise
    if spire and spire_h > 0:
        cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
        b.cone([cx, top + spire_h / 2.0, cz], [w * 0.22, spire_h, d * 0.22], spire,
               collide=False)
    return top


def cone_roof(b, cx: float, cz: float, y: float, w: float, h: float, colour: str,
              finial: str = "") -> None:
    """A witch's-hat roof on a round or square tower: a cone, out of reach
    (it does not collide), with a ball on the point."""
    b.cone([cx, y + h / 2.0, cz], [w, h, w], colour, collide=False)
    if finial:
        b.sphere([cx, y + h + 0.5, cz], [1.2, 1.2, 1.2], finial, collide=False, material="metal")


def battlements(b, area: Rect, y: float, colour: str, every: float = 7.0, size: float = 3.2,
                height: float = 2.4, thickness: float = 1.4,
                sides: Sequence[str] = ("x-", "x+", "z-", "z+")) -> None:
    """Merlons round the edge of a flat roof whose top is ``y``."""
    x0, x1, z0, z1 = area
    t = thickness / 2.0
    if "z-" in sides:
        crenels(b, "x", z0 + t, x0 + thickness, x1 - thickness, y, colour, every, size, height,
                thickness)
    if "z+" in sides:
        crenels(b, "x", z1 - t, x0 + thickness, x1 - thickness, y, colour, every, size, height,
                thickness)
    if "x-" in sides:
        crenels(b, "z", x0 + t, z0, z1, y, colour, every, size, height, thickness)
    if "x+" in sides:
        crenels(b, "z", x1 - t, z0, z1, y, colour, every, size, height, thickness)


def rail(b, axis: str, at: float, lo: float, hi: float, y: float, colour: str,
         h: float = 3.2, t: float = 0.4, posts: str = "", every: float = 6.0) -> None:
    """A balustrade or a fence: a solid rail ``h`` high, with posts proud of
    it every ``every`` units."""
    if axis == "x":
        b.box([(lo + hi) / 2.0, y + h / 2.0, at], [hi - lo, h, t], colour)
    else:
        b.box([at, y + h / 2.0, (lo + hi) / 2.0], [t, h, hi - lo], colour)
    if not posts:
        return
    n = max(1, int((hi - lo) // every))
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        u = min(hi - 0.25, max(lo + 0.25, u))       # proud of the rail's ends
        if axis == "x":
            b.box([u, y + (h + 0.4) / 2.0, at], [0.7, h + 0.4, t + 0.3], posts)
        else:
            b.box([at, y + (h + 0.4) / 2.0, u], [t + 0.3, h + 0.4, 0.7], posts)


def flowers(b, rng: random.Random, area: Rect, y: float, n: int,
            colours: Sequence[str] = ("#e85a8a", "#f2c230", "#c86ad8", "#ffffff")) -> None:
    """Blooms dotted over a bed (paint and petals: nothing to walk into)."""
    x0, x1, z0, z1 = area
    for _ in range(n):
        x, z = rng.uniform(x0 + 0.4, x1 - 0.4), rng.uniform(z0 + 0.4, z1 - 0.4)
        s = rng.uniform(0.5, 0.9)
        b.sphere([x, y + s * 0.3, z], [s, s * 0.6, s], rng.choice(list(colours)), collide=False)


def wall_with(b, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float,
              colour: str, doors: Sequence[Tuple[float, float, float, float]] = (),
              windows: Sequence[Tuple[float, float, float, float]] = (), frame: str = "#e8e4dc",
              out: int = 1, glass: bool = True, trims: bool = True,
              glass_colour: str = "#9ab8d8") -> None:
    """A wall with doorways (start, end, bottom, top) and windows (start,
    end, sill, top), glazed and framed; the doorways trimmed."""
    from .rooms import openings, trim, window
    openings(b, axis, at, t, lo, hi, y0, y1, colour, list(doors) + list(windows))
    for a, c, sill, top in windows:
        if glass:
            if axis == "z":
                b.box([at, (sill + top) / 2.0, (a + c) / 2.0], [t * 0.3, top - sill, c - a],
                      glass_colour, material="glass", alpha=0.42)
            else:
                b.box([(a + c) / 2.0, (sill + top) / 2.0, at], [c - a, top - sill, t * 0.3],
                      glass_colour, material="glass", alpha=0.42)
        if frame:
            window(b, axis, at, t, a, c, sill, top, frame, out=out)
    if trims and frame:
        for a, c, bottom, top in doors:
            if top < y1 - 0.8:
                trim(b, axis, at, t, a, c, max(y0, bottom), top, frame)


def flat(b, x: float, y: float, z: float, w: float, h: float, colour: str, decal: str,
         facing: str, depth: float = 0.2, collide: bool = True) -> None:
    """Something flat hung on a wall -- a banner, a board, an awning's
    valance -- printed on the side that faces ``facing``, its back on the
    plane through (x, z)."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    b.box([x + out[0] * depth / 2.0, y, z + out[1] * depth / 2.0], [w, h, depth], colour,
          r=[0.0, turn, 0.0], decal=decal, collide=collide)


def water(b, area: Rect, bed: float, surface: float, colour: str, bed_colour: str,
          shelf: float = 5.0, shelf_side: str = "z-") -> None:
    """A body of water dug into the ground (``area`` must be a hole in the
    ground plate): a bed ``bed`` deep, a shelf at -1.5 along one side to
    climb out by, the surface a hair under the ground."""
    x0, x1, z0, z1 = area
    if shelf_side == "z-":
        main, edge = rect(x0, x1, z0 + shelf, z1), rect(x0, x1, z0, z0 + shelf)
    else:
        main, edge = rect(x0, x1, z0, z1 - shelf), rect(x0, x1, z1 - shelf, z1)
    slab(b, main, bed, 4.0, bed_colour)
    slab(b, edge, -1.5, 5.5, "#5a5048")
    mx0, mx1, mz0, mz1 = main
    b.box([(mx0 + mx1) / 2.0, surface - 0.05, (mz0 + mz1) / 2.0], [mx1 - mx0, 0.1, mz1 - mz0],
          colour, material="glass", alpha=0.86, collide=False)
    ex0, ex1, ez0, ez1 = edge
    b.box([(ex0 + ex1) / 2.0, -1.5 + 0.45, (ez0 + ez1) / 2.0], [ex1 - ex0, 0.1, ez1 - ez0], colour,
          material="glass", alpha=0.55, collide=False)


def skirt_ring(b, colour: str, reach: float = 220.0) -> None:
    """Ground beyond the edge of the world (under the backdrop), as a ring
    round the area rather than a plate under all of it -- so a lake or a
    pit dug into the area is not lidded by it.  Its top is a hair under
    the area's ground, out of reach."""
    m = b.margin
    hx, hz = b.half_x + m, b.half_z + m
    outer = rect(-hx - reach, hx + reach, -hz - reach, hz + reach)
    for x0, x1, z0, z1 in carve(outer, [rect(-hx, hx, -hz, hz)]):
        b.box([(x0 + x1) / 2.0, -1.05, (z0 + z1) / 2.0], [x1 - x0, 2.0, z1 - z0], colour,
              collide=False)


# ============================================================== rigs
def rig(b, kind: str, x: float, y: float, z: float, yaw: float = 0.0, **params: Any) -> None:
    """A rig, with every place among its parameters moved with the area:
    ``*_p`` a point, ``*_path`` a list of points, ``*_rect`` an [x0, x1,
    z0, z1] rectangle, ``*_rects`` a list of those, ``*_xz`` a list of
    [x, z] (ArenaArea.rig itself moves only single points)."""
    out: Dict[str, Any] = {}
    for key, value in params.items():
        if key.endswith("_path"):
            value = [b.at(*pt) for pt in value]
        elif key.endswith("_rect"):
            value = [round(value[0] + b.ox, 2), round(value[1] + b.ox, 2),
                     round(value[2] + b.oz, 2), round(value[3] + b.oz, 2)]
        elif key.endswith("_rects"):
            value = [[round(r[0] + b.ox, 2), round(r[1] + b.ox, 2), round(r[2] + b.oz, 2),
                      round(r[3] + b.oz, 2)] for r in value]
        elif key.endswith("_xz"):
            value = [[round(pt[0] + b.ox, 2), round(pt[1] + b.oz, 2)] + list(pt[2:]) for pt in value]
        out[key] = value
    if kind == "pp_birds":
        from . import catalogue as cat
        if b.id in cat.OWN:
            # animals are built of boxes; the first places' flocks stay as they are
            out.setdefault("blocks", True)
    b.rig(kind, x, y, z, yaw=yaw, **out)


# ======================================================== bots' places
def solid_boxes(b) -> List[Tuple[List[float], List[float]]]:
    """Every solid of the area the way the server's collision sees it, in
    area coordinates: a part turned a quarter about the vertical has its
    width and depth swapped (the shared Area._solids leaves every turned
    part out, so a bot could be put down inside a turned bed); one tilted
    any other way is not solid; a sphere, a cylinder and a cone are the
    engine's fraction of their box, a ring is not solid at all."""
    out = []
    for part in b.parts[b.start:]:
        if not part.get("col"):
            continue
        sx, sy, sz = part["s"]
        turn = part.get("r")
        if turn:
            rx, ry, rz = turn
            if abs(rx) > 1e-3 or abs(rz) > 1e-3:
                continue
            turns = ry / (math.pi / 2.0)
            if abs(turns - round(turns)) > 1e-3:
                continue
            if int(round(turns)) % 2:
                sx, sz = sz, sx
        kind = part.get("t", "box")
        if kind == "sph":
            sx, sy, sz = sx * 0.78, sy * 0.78, sz * 0.78
        elif kind == "cyl":
            sx, sz = sx * 0.86, sz * 0.86
        elif kind == "cone":
            sx, sz = sx * 0.62, sz * 0.62
        elif kind == "torus":
            continue
        px, py, pz = part["p"]
        out.append(([px - sx / 2.0 - b.ox, py - sy / 2.0, pz - sz / 2.0 - b.oz],
                    [px + sx / 2.0 - b.ox, py + sy / 2.0, pz + sz / 2.0 - b.oz]))
    return out


FACING = {"z+": 0, "x+": 1, "z-": 2, "x-": 3}       # the quarter turn that faces each way


class Dresser:
    """Furnishes a room with things that fit.  Everything is tried against
    the place's solids, and against whatever the dresser has put down
    already, before it is placed: it must stand on something, all of it, and
    overlap nothing -- so a room can be filled by the dozen without one thing
    in a wall, a doorway (``keep``) or another thing::

        dress = Dresser(b, rng, keep=[(x0, x1, z0, z1), ...])   # once the walls are up
        dress.put("armchair", 4.0, 10.0, y, 1)            # there, or as near as it goes
        dress.row("x", z_of_the_wall, x0, x1, y, ["crate", "barrel"], "z+")
        dress.strew((x0, x1, z0, z1), y, ["stool", "bucket"], 8)
        dress.strew(table_top_rect, y + 3.0, ["teapot", "mug"], 4, gap=0.2)

    A ``keep`` of six numbers is only kept clear between its last two (the
    heights of one storey).  What would not go anywhere is in ``missed``."""

    CELL = 12.0

    def __init__(self, b, rng: random.Random, keep: Sequence[Sequence[float]] = ()):
        self.b, self.rng = b, rng
        self.keep = [tuple(k) for k in keep]
        self.missed: List[Tuple[str, float, float, float]] = []
        self.placed = 0
        self.look_again()

    def look_again(self) -> None:
        """Take stock of the solids again (something was built since)."""
        self.grid: Dict[Tuple[int, int], List[Tuple[List[float], List[float]]]] = {}
        for lo, hi in solid_boxes(self.b):
            self._file(lo, hi)
        for held in getattr(self.b, "dynamics", {}).values():
            for lo, hi in held.get("boxes") or []:
                self._file([lo[0] - self.b.ox, lo[1], lo[2] - self.b.oz],
                           [hi[0] - self.b.ox, hi[1], hi[2] - self.b.oz])

    def _file(self, lo: Sequence[float], hi: Sequence[float]) -> None:
        for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
            for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                self.grid.setdefault((cx, cz), []).append((list(lo), list(hi)))

    def _near(self, x0: float, x1: float, z0: float, z1: float):
        seen = set()
        for cx in range(int(x0 // self.CELL), int(x1 // self.CELL) + 1):
            for cz in range(int(z0 // self.CELL), int(z1 // self.CELL) + 1):
                for box in self.grid.get((cx, cz), ()):
                    if id(box) not in seen:
                        seen.add(id(box))
                        yield box

    def fits(self, key: str, x: float, z: float, y: float, quarter: int = 0,
             gap: float = 0.0) -> bool:
        """Can a ``key`` stand at (x, y, z), with ``gap`` clear round it?"""
        from . import catalogue as cat
        w, h, d = cat.hull(cat.named(self.b, key), quarter)
        x0, x1, z0, z1 = x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0
        for k in self.keep:
            if len(k) > 5 and not (k[4] - 0.5 <= y <= k[5]):
                continue
            if x1 > k[0] and x0 < k[1] and z1 > k[2] and z0 < k[3]:
                return False
        near = list(self._near(x0 - gap - 0.5, x1 + gap + 0.5, z0 - gap - 0.5, z1 + gap + 0.5))
        for lo, hi in near:
            if hi[0] > x0 - gap + 0.02 and lo[0] < x1 + gap - 0.02 and hi[2] > z0 - gap + 0.02 \
                    and lo[2] < z1 + gap - 0.02 and hi[1] > y + 0.06 and lo[1] < y + h - 0.02:
                return False
        # something under the middle and under every corner of it
        for u, v in ((0.0, 0.0), (0.42, 0.42), (-0.42, 0.42), (0.42, -0.42), (-0.42, -0.42)):
            px, pz = x + w * u, z + d * v
            if not any(lo[0] <= px <= hi[0] and lo[2] <= pz <= hi[2] and abs(hi[1] - y) < 0.12
                       for lo, hi in near):
                return False
        return True

    def _down(self, key: str, x: float, z: float, y: float, quarter: int, **how: Any) -> None:
        from . import catalogue as cat
        cat.place(self.b, key, x, z, y, quarter, **how)
        w, h, d = cat.hull(cat.named(self.b, key), quarter)
        self._file([x - w / 2.0, y, z - d / 2.0], [x + w / 2.0, y + h, z + d / 2.0])
        self.placed += 1

    def put(self, key: str, x: float, z: float, y: float = 0.0, quarter: int = 0,
            reach: float = 4.0, gap: float = 0.0, **how: Any) -> Optional[Tuple[float, float]]:
        """One of them at (x, y, z), or at the nearest place within ``reach``
        where it fits; where it went, or None.  (``how``: ``place``'s
        ``hide`` and ``loose``.)"""
        if self.fits(key, x, z, y, quarter, gap):
            self._down(key, x, z, y, quarter, **how)
            return (x, z)
        r = 0.5
        while r <= reach:
            for k in range(12):
                a = k * math.pi / 6.0
                px, pz = round(x + math.cos(a) * r, 2), round(z + math.sin(a) * r, 2)
                if self.fits(key, px, pz, y, quarter, gap):
                    self._down(key, px, pz, y, quarter, **how)
                    return (px, pz)
            r += 0.5
        self.missed.append((key, x, y, z))
        return None

    def row(self, axis: str, at: float, lo: float, hi: float, y: float, keys: Sequence[str],
            facing: str, gap: float = 0.4, **how: Any) -> int:
        """Things side by side along a wall, their backs to it: ``axis`` is
        the way the wall runs, ``at`` where its face is, ``facing`` the way
        they look (away from it).  The keys go round until the wall is full;
        how many went in."""
        from . import catalogue as cat
        q, sign = FACING[facing], 1.0 if facing.endswith("+") else -1.0
        cursor, i, n = lo, 0, 0
        while i < 400:
            key = keys[i % len(keys)]
            i += 1
            w, _h, d = cat.hull(cat.named(self.b, key), q)
            wide, deep = (w, d) if axis == "x" else (d, w)
            if cursor + wide > hi:
                break
            along, off = round(cursor + wide / 2.0, 2), round(at + sign * (deep / 2.0 + 0.04), 2)
            x, z = (along, off) if axis == "x" else (off, along)
            if self.fits(key, x, z, y, q):
                self._down(key, x, z, y, q, **how)
                n += 1
                cursor += wide + gap
            else:
                cursor += 0.5
        return n

    def strew(self, area: Rect, y: float, keys: Sequence[str], n: int, gap: float = 1.4,
              turn: bool = True, **how: Any) -> int:
        """``n`` things picked from ``keys``, scattered about a floor (or a
        table, a shelf, a deck: anything whose top is ``y``), ``gap`` clear
        round each.  How many found room."""
        x0, x1, z0, z1 = area
        done = 0
        for _ in range(n):
            key = self.rng.choice(list(keys))
            for _try in range(40):
                x, z = round(self.rng.uniform(x0, x1), 2), round(self.rng.uniform(z0, z1), 2)
                q = self.rng.randrange(4) if turn else 0
                if self.fits(key, x, z, y, q, gap):
                    self._down(key, x, z, y, q, **how)
                    done += 1
                    break
            else:
                self.missed.append((key, (x0 + x1) / 2.0, y, (z0 + z1) / 2.0))
        return done


class Spots:
    """The hiding places and search stops of a place, checked as they go
    in: a spot must have a player's body of clear air over a floor, or it
    is moved to the nearest one that does (and a spot nothing can be found
    for is left out and reported)."""

    def __init__(self, b, verbose: bool = False):
        self.b = b
        self.verbose = verbose
        self._boxes: Optional[List[Tuple[List[float], List[float]]]] = None
        self.dropped: List[Tuple[float, float, float]] = []

    def boxes(self):
        if self._boxes is None:
            self._boxes = solid_boxes(self.b)
        return self._boxes

    def floor(self, x: float, z: float, level: float) -> float:
        """The highest solid top under (x, z) at or below ``level`` + 1 --
        like Area.surface, but a cellar dug under the ground counts, and a
        turned part is where the server has it."""
        below, best = level + 1.0, None
        for lo, hi in self.boxes():
            if not (lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2]):
                continue
            top = hi[1]
            if top <= below and (best is None or top > best):
                best = top
        return best if best is not None else 0.0

    def free(self, x: float, y: float, z: float, pad: float = 0.9) -> bool:
        hw, hd = BODY_W / 2.0 + pad, BODY_D / 2.0 + pad
        for lo, hi in self.boxes():
            if hi[0] > x - hw and lo[0] < x + hw and hi[2] > z - hd and lo[2] < z + hd \
                    and hi[1] > y + 0.05 and lo[1] < y + BODY_H + 0.6:
                return False
        return True

    def find(self, level: float, x: float, z: float, reach: float = 7.0, pad: float = 0.9
             ) -> Optional[Tuple[float, float, float]]:
        y = self.floor(x, z, level)
        if abs(y - level) < 1.2 and self.free(x, y, z, pad):
            return (x, y, z)
        r = 1.0
        while r <= reach:
            for k in range(12):
                a = k * math.pi / 6.0
                px, pz = x + math.cos(a) * r, z + math.sin(a) * r
                py = self.floor(px, pz, level)
                if abs(py - level) < 1.2 and self.free(px, py, pz, pad):
                    return (round(px, 2), py, round(pz, 2))
            r += 1.0
        return None

    def mark(self, kind: str, level: float, x: float, z: float, **extra: Any
             ) -> Optional[Tuple[float, float, float]]:
        spot = self.find(level, x, z)
        if spot is None:
            self.dropped.append((level, x, z))
            if self.verbose:
                print("  (no room for a %s at %.1f, %.1f, %.1f)" % (kind, x, level, z))
            return None
        self.b.mark(kind, spot[0], spot[1], spot[2], **extra)
        return spot

    def spawn(self, team: str, level: float, x: float, z: float, yaw: float = 0.0
              ) -> Optional[Tuple[float, float, float]]:
        """Where one of a side comes in ("props" or "hunters"), settled the
        same way: clear of whatever has been stood about since."""
        spot = self.find(level, x, z, pad=1.25)
        if spot is None:
            self.dropped.append((level, x, z))
            return None
        self.b.team_spawn(team, spot[0], spot[1] + 0.6, spot[2], yaw)
        return spot
