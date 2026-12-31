"""What the railroads built after Longhorn Stockyards share, beyond common.py:

* a lane assembled from **pieces**, each with heights of its own -- a line
  that runs into a headshunt and backs out again (a zig-zag), climbs a
  bank, crosses a river on a ferry -- rather than one profile from end to
  end (:func:`pieced`);
* **termini** that stand at whatever height the line ends at, at whatever
  x the line ends (:func:`terminus`), and start yards likewise
  (:func:`start_yard`);
* brake levers at the fractions a line asks for (:func:`levers_at`), so
  none lands in a headshunt or on a ferry;
* a scatter loop that keeps its clutter off the lines and out of whatever
  the map has built (:func:`scatter`), and the smooth-step everybody uses.

Everything here follows the kit's rules: solids abut, anything a body can
reach is solid, thin things lie on something.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from ..kit import WARM, WOOD, WOOD_DARK, ArenaArea, building, gable, lantern, rect, sign_decal, threshold
from . import rails
from .land import Land, cumulative, densify
from .rails import beside, buffer_stop, clear_of, lever, stair

Point = Tuple[float, float]
Rect = Tuple[float, float, float, float]


def smooth(k: float) -> float:
    k = max(0.0, min(1.0, k))
    return k * k * (3.0 - 2.0 * k)


def unit(a: Point, b: Point) -> Point:
    d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


# ==================================================================== lanes
def pieced(pieces: Sequence[Tuple[Sequence[Point], Sequence[Tuple[float, float]]]],
           step: float = 8.0) -> Tuple[List[Point], List[float]]:
    """A lane from pieces laid end to end: each piece is (points, profile),
    the profile [(fraction of the piece, height), ...]; each piece starts
    where the last one ended (its first point is dropped if it repeats the
    join).  Returns the lane's points (densified every ``step``) and a
    height for each."""
    out: List[Point] = []
    ys: List[float] = []
    for pts, profile in pieces:
        pts = densify(list(pts), step)
        cum = cumulative(pts)
        total = cum[-1] or 1.0
        for k, (p, d) in enumerate(zip(pts, cum)):
            if out and k == 0 and math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) < 1e-6:
                continue
            f = d / total
            y = profile[-1][1]
            for (f0, y0), (f1, y1) in zip(profile, profile[1:]):
                if f <= f1:
                    y = y0 + (y1 - y0) * (0.0 if f1 <= f0 else (f - f0) / (f1 - f0))
                    break
            if f <= profile[0][0]:
                y = profile[0][1]
            out.append((round(p[0], 4), round(p[1], 4)))
            ys.append(round(y, 3))
    return out, ys


def lay_piece(b: ArenaArea, path: Sequence[Point], ys: Sequence[float], rise: float = 0.0,
              ballast: str = rails.GRAVEL, **kw) -> None:
    """``land.lay_graded`` for one piece of a lane, every part of it lifted
    by ``rise`` -- so where three pieces meet (a zig-zag's points: the leg
    coming in, the headshunt, the leg going out) no two lie in one plane."""
    from . import land as land_module
    start = len(b.parts)
    land_module.lay_graded(b, path, ys, ballast=ballast, **kw)
    if rise:
        for part in b.parts[start:]:
            part["p"][1] = round(part["p"][1] + rise, 3)


def dist_along(path: Sequence[Point], point: Point, after: float = 0.0) -> float:
    """How far along ``path`` the first vertex at ``point`` is, at or after
    ``after`` (a lane that doubles back passes some points twice)."""
    cum = cumulative(path)
    for (x, z), d in zip(path, cum):
        if d >= after - 1e-6 and math.hypot(x - point[0], z - point[1]) < 1e-3:
            return d
    raise ValueError("point %r is not on the path" % (point,))


# ==================================================================== yards
def start_yard(b: ArenaArea, lane: str, path: Sequence[Point], side: float, name: str, roof: str,
               keep: List[Rect], base: float = 0.0, length: float = 54.0, post: str = WOOD_DARK,
               sign_bg: str = rails.CREAM, sign_fg: str = "#3a2414",
               dress: Optional[rails.Dress] = None) -> None:
    """Where a company starts: a platform beside the first ``length`` of its
    line (``side`` +1 is the line's right), a roofed shelter, the yard's
    name, twelve spawns, a buffer stop behind the cart.  The line must run
    straight along x for the platform's length.  ``dress`` builds what stands
    on the platform instead (rails.depot): the spawns are in two rows, 1.4
    either side of its middle, all along it."""
    (x0, z0), (x1, z1) = path[0], path[1]
    east = 1.0 if x1 > x0 else -1.0
    # (rails.beside's right of a line heading +x is -z, of one heading -x +z)
    pz = z0 - east * side * 15.0
    xa, xb = sorted((x0 - east * 4.0, x0 + east * (length - 4.0)))
    rails.platform(b, rect(xa, xb, pz - 6.0, pz + 6.0), base=base)
    far = xb if east > 0 else xa
    stair(b, "x", far + east * 3.0, far, pz - 3.0, pz + 3.0, base, base + 1.2, WOOD)
    if dress is not None:
        dress(b, rect(xa, xb, pz - 6.0, pz + 6.0), base + 1.2, 0.0 if z0 > pz else math.pi, name)
    else:
        sh = rect(xa + 6.0, xb - 6.0, pz - 3.4, pz + 3.4)
        rails.shelter(b, sh, base + 1.2, 9.0, roof, post=post)
        mid = (sh[0] + sh[1]) / 2.0
        w = sh[1] - sh[0] - 6.0
        b.box([mid, base + 1.2 + 9.6 + 1.2, pz], [w, 2.4, 0.5], sign_bg,
              decal=sign_decal(name, sign_bg, sign_fg, w / 2.4))
    yaw = math.pi / 2.0 if east > 0 else -math.pi / 2.0
    for k in range(6):
        sx = xa + 3.0 + k * (xb - xa - 6.0) / 5.0
        for w2 in (-1.4, 1.4):
            b.team_spawn(lane, sx, base + 1.51, pz + w2, yaw, 0)
    buffer_stop(b, x0 - east * 1.5, z0, math.pi / 2.0, roof, base=base)
    lantern(b, far - east * 3.0, base + 9.8, pz, WARM)
    b.mark("start", x0 + east * 10.0, base + 0.5, z0, lane=lane)
    keep.append(rect(xa - 4.0, xb + 4.0, min(pz, z0) - 9.0, max(pz, z0) + 9.0))


def terminus(b: ArenaArea, lane: str, path: Sequence[Point], side: float, name: str, roof: str,
             keep: List[Rect], base: float = 0.0, length: float = 64.0,
             sign_bg: str = rails.GOLD, sign_fg: str = "#3a2414",
             house: Optional[Callable[[ArenaArea, Rect, float, str], None]] = None,
             house_colour: str = "#c8a070", trim: str = "#4a3a2e",
             dress: Optional[rails.Dress] = None) -> Rect:
    """Where a line ends: a platform beside its last ``length`` (the line
    runs straight along x there), a shelter, the name board, a buffer stop,
    the finish mark and the station house behind -- ``house(b, area,
    side_z, roof)`` builds it another way, and ``dress`` (rails.depot) what
    stands on the platform.  Returns the house's area."""
    (x1, z1), (x0, z0) = path[-1], path[-2]
    east = 1.0 if x1 > x0 else -1.0
    sz = -east * side                        # the platform's side, in z
    pz = z1 + sz * 15.0
    xa, xb = sorted((x1 - east * (length - 8.0), x1 + east * 8.0))
    rails.platform(b, rect(xa, xb, pz - 6.0, pz + 6.0), base=base)
    near = xa if east > 0 else xb
    stair(b, "x", near - east * 3.0, near, pz - 3.0, pz + 3.0, base, base + 1.2, WOOD)
    if dress is not None:
        dress(b, rect(xa, xb, pz - 6.0, pz + 6.0), base + 1.2, 0.0 if z1 > pz else math.pi, name)
    else:
        sh = rect(xa + 6.0, xb - 6.0, pz - 3.4, pz + 3.4)
        rails.shelter(b, sh, base + 1.2, 9.0, roof)
        w = sh[1] - sh[0] - 8.0
        b.box([(sh[0] + sh[1]) / 2.0, base + 1.2 + 9.6 + 1.2, pz], [w, 2.4, 0.5], sign_bg,
              decal=sign_decal(name, sign_bg, sign_fg, w / 2.4))
    buffer_stop(b, x1 + east * 1.5, z1, math.pi / 2.0, roof, base=base)
    area = rect(xa + 4.0, xb - 4.0, pz + sz * 8.0, pz + sz * 26.0)
    if house is not None:
        house(b, area, sz, roof)
    else:
        lo, hi = min(area[2], area[3]), max(area[2], area[3])
        mid = (area[0] + area[1]) / 2.0
        building(b, area, base, 12.0, house_colour, roof_colour=roof,
                 doors={"x-" if east > 0 else "x+": [(lo + 6.0, hi - 6.0, base + 9.0)]},
                 windows={"z-" if sz > 0 else "z+": [(area[0] + 4.0, mid - 4.0, base + 4.0, base + 9.0),
                                                     (mid + 4.0, area[1] - 4.0, base + 4.0, base + 9.0)]},
                 glass=True, lights=WARM)
        threshold(b, area, "x-" if east > 0 else "x+", (lo + 6.0, hi - 6.0), y0=base)
        gable(b, area, base + 13.2, trim, "x", 4, 1.3, 0.8)
    b.mark("finish", x1 - east * 10.0, base + 0.5, z1, lane=lane)
    keep.append(rect(xa - 4.0, xb + 4.0, min(pz - 8.0, area[2], z1 - 4.0) - 2.0,
                     max(pz + 8.0, area[3], z1 + 4.0) + 2.0))
    return area


# ===================================================================== rim
def rim(b: ArenaArea, height: Callable[[float, float], float], rng: random.Random,
        strata: Sequence[str], cap: Optional[str] = None, trees: Optional[str] = None,
        rise: float = 14.0, spread: float = 18.0, step: float = 22.0,
        keep: Sequence[Rect] = (), sides: Sequence[str] = ("z-", "z+", "x-", "x+"),
        buttress: float = 0.35, tree_shape: str = "cone") -> None:
    """The edge of the world as a ragged mountain wall instead of a flat one:
    a column every ``step`` along each side, each ``rise`` to ``rise +
    spread`` above the highest land beside it (so its top is never in
    reach of a jump), banded in ``strata`` from the foot up, a ``cap`` of
    snow or grass laid on top and ``trees`` standing on it (pointed firs, or
    with ``tree_shape`` "round" broad round crowns); now and then a
    buttress juts out into the area, as tall as its column."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    # every solid already standing near the edge: a roof or a tree a jump
    # from the wall would otherwise be a way up onto it
    near_edge = []
    for part in b.parts[b.start:]:
        if not part.get("col") or ("r" in part and any(abs(v) > 1e-3 for v in part["r"])):
            continue
        px, py, pz = part["p"][0] - b.ox, part["p"][1], part["p"][2] - b.oz
        sx, sy, sz = part["s"]
        if min(hx - abs(px) - sx / 2.0, hz - abs(pz) - sz / 2.0) < 10.0:
            near_edge.append((px - sx / 2.0, px + sx / 2.0, pz - sz / 2.0, pz + sz / 2.0, py + sy / 2.0))
    for side in sides:
        along_x = side in ("z-", "z+")
        sign = -1.0 if side.endswith("-") else 1.0
        lo, hi = ((-hx - m, hx + m) if along_x else (-hz, hz))
        n = max(4, int((hi - lo) // step))
        for i in range(n):
            u0 = lo + (hi - lo) * i / n
            u1 = lo + (hi - lo) * (i + 1) / n
            um = (u0 + u1) / 2.0
            # the highest ground (or anything solid) within a jump's reach of
            # this column: beside it and a few units either way along the wall
            inner = sign * (hz if along_x else hx)
            zone = (u0 - 8.0, u1 + 8.0, min(inner, inner - sign * 9.0), max(inner, inner - sign * 9.0))
            samples = [top for x0, x1, z0, z1, top in near_edge
                       if (along_x and x1 > zone[0] and x0 < zone[1] and z1 > zone[2] and z0 < zone[3]) or
                       (not along_x and z1 > zone[0] and z0 < zone[1] and x1 > zone[2] and x0 < zone[3])]
            samples = [s for s in samples if s < 200.0]
            u = u0 - 8.0
            while u <= u1 + 8.0:
                for d in (1.0, 4.0, 7.5):
                    edge = (hz - d) if along_x else (hx - d)
                    uu = max(lo + 1.0, min(hi - 1.0, u))
                    samples.append(height(uu, sign * edge) if along_x else height(sign * edge, uu))
                u += 2.5
            h = max(samples) + rise + rng.uniform(0.0, spread)
            at = sign * ((hz if along_x else hx) + m / 2.0)
            # the bands' joins are ledges as far as a climber is concerned:
            # the lowest is well over a jump above the land beside it
            low = max(samples) + 12.0 + rng.uniform(0.0, 2.0)
            h = max(h, low + 1.5)
            heights = [0.0, low, low + (h - low) * 0.6, h]
            y = 0.0
            for k in range(len(strata)):
                # (a band too thin to show is folded into the next, so the
                # column always reaches its top and the cap sits on it)
                y0, y1 = y, (h if k == len(strata) - 1 else heights[min(k + 1, 3)])
                if y1 - y0 < 0.1:
                    continue
                if along_x:
                    b.box([um, (y0 + y1) / 2.0, at], [u1 - u0, y1 - y0, m], strata[k])
                else:
                    b.box([at, (y0 + y1) / 2.0, um], [m, y1 - y0, u1 - u0], strata[k])
                y = y1
            if cap:
                c = rng.uniform(1.2, 3.6)
                w = (u1 - u0) * rng.uniform(0.6, 0.95)
                if along_x:
                    b.box([um + rng.uniform(-1.0, 1.0), h + c / 2.0, at], [w, c, m * 0.8], cap, collide=False)
                else:
                    b.box([at, h + c / 2.0, um + rng.uniform(-1.0, 1.0)], [m * 0.8, c, w], cap, collide=False)
            if trees and rng.random() < 0.55:
                for k in range(2):
                    tx = um + rng.uniform(-(u1 - u0) * 0.35, (u1 - u0) * 0.35)
                    s = rng.uniform(5.0, 9.0)
                    td = at + sign * rng.uniform(-m * 0.25, m * 0.25)
                    px, pz = (tx, td) if along_x else (td, tx)
                    if tree_shape == "round":
                        b.sphere([px, h + s * 0.45, pz], [s * 1.5, s * 0.9, s * 1.5], trees, collide=False)
                    else:
                        b.cone([px, h + s * 0.9, pz], [s, s * 1.8, s], trees, collide=False)
            # a buttress jutting out from the wall, as tall as its column
            if rng.random() < buttress:
                depth = rng.uniform(3.0, 6.0)
                bw = (u1 - u0) * rng.uniform(0.3, 0.6)
                bu = um + rng.uniform(-(u1 - u0 - bw) / 2.0, (u1 - u0 - bw) / 2.0)
                inner = sign * (hz if along_x else hx)
                if along_x:
                    area = (bu - bw / 2.0, bu + bw / 2.0, min(inner, inner - sign * depth), max(inner, inner - sign * depth))
                else:
                    area = (min(inner, inner - sign * depth), max(inner, inner - sign * depth), bu - bw / 2.0, bu + bw / 2.0)
                if not any(k2[0] - 3 < area[1] and k2[1] + 3 > area[0] and k2[2] - 3 < area[3] and k2[3] + 3 > area[2]
                           for k2 in keep):
                    bh = h - rng.uniform(1.0, 4.0)
                    b.box([(area[0] + area[1]) / 2.0, bh / 2.0, (area[2] + area[3]) / 2.0],
                          [area[1] - area[0], bh, area[3] - area[2]], strata[min(1, len(strata) - 1)])


# =================================================================== levers
def levers_at(b: ArenaArea, land: Land, lanes: Dict[str, Sequence[Point]],
              spots: Dict[str, Sequence[Tuple[float, float]]], keep: List[Rect]) -> None:
    """The brake levers at the fractions each lane asks for: (fraction,
    side), side +1 the line's right."""
    for lane, rows in spots.items():
        path = lanes[lane]
        total = rails.length(path)
        for index, (f, side) in enumerate(rows):
            x, z, _yaw = beside(path, total * f, side * 6.5)
            base = land.height(x, z)
            level = all(abs(land.height(x + dx, z + dz) - base) < 1e-6
                        for dx in (-2.6, 2.6) for dz in (-2.6, 2.6))
            lever(b, lane, path, f, side, index, base=base, plate=level)
            keep.append(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))


# ================================================================== scatter
def scatter(rng: random.Random, area: Rect, count: int, tries: int,
            ok: Callable[[float, float], bool], place: Callable[[float, float], bool]) -> int:
    """Drop things at random in ``area`` until ``count`` are down: ``ok(x,
    z)`` says whether a spot may be used, ``place(x, z)`` puts one there
    (and says whether it did)."""
    placed = n = 0
    while placed < count and n < tries:
        n += 1
        x, z = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
        if ok(x, z) and place(x, z):
            placed += 1
    return placed


def blocked_by(keep: Sequence[Rect], x: float, z: float, pad: float = 2.0) -> bool:
    for x0, x1, z0, z1 in keep:
        if x0 - pad < x < x1 + pad and z0 - pad < z < z1 + pad:
            return True
    return False


def off_lines(paths: Sequence[Sequence[Point]], x: float, z: float, r: float, margin: float = 12.0) -> bool:
    return clear_of(rect(x - r, x + r, z - r, z + r), paths, margin)


def level_at(land: Land, x: float, z: float, r: float, tol: float = 0.6) -> Optional[float]:
    """The ground's height at (x, z) if it is near enough level for ``r``
    round it, else None."""
    base = land.height(x, z)
    for dx, dz in ((r, 0.0), (-r, 0.0), (0.0, r), (0.0, -r)):
        if abs(land.height(x + dx, z + dz) - base) > tol:
            return None
    return base
