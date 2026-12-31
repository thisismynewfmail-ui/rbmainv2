"""Pieces the relay's maps are put together from, past what the kit has.

The rotation's later maps each worked these out for themselves; they are the
ones that turned out to be the same on every map, kept in one place for the
maps still to come.  Everything here keeps to the kit's rules: what looks solid
is solid, what is not solid is out of a body's way, nothing shares a plane with
its neighbour, and what is given to ``h`` (a :class:`~.kit.Half`) comes out the
same on both halves.

Coordinates are extents rather than centres and sizes -- ``x0, x1, y0, y1, z0,
z1`` -- because walls that have to meet are easier to write down by their edges.
With ``h``, x is a distance from the centre line; with ``b`` it is the map's own.

``facing`` is which way a face looks: "x+", "x-", "z+", "z-".  On a half, "away
from the middle" is ``h.outward`` and "towards it" ``h.inward``.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import kit
from .kit import STEEL, STEEL_DARK, Half, Rect, carve, room_walls, slab

TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}

BAND = 790.0        # far scenery keeps within this of the map's middle along z: the next map is 1600 off


# ================================================================== the basics
def box(b, x0, x1, y0, y1, z0, z1, c, **kw) -> Dict[str, Any]:
    """A box by its extents: solid unless ``collide=False``."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw) -> Dict[str, Any]:
    """A box on ``h``'s half, x given as distances from the middle."""
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, z0, z1, c, **kw)


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw) -> Dict[str, Any]:
    """A flat board on a face: (x, z) is on the face it is fixed to, y its
    middle, and it stands ``d`` proud.  Windows, shutters, doors painted shut,
    murals, signs.  Not solid: it is too thin to be in anybody's way."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def rod(b, a: Sequence[float], c: Sequence[float], w: float, colour: str, kind: str = "box",
        **kw) -> Dict[str, Any]:
    """A bar from point ``a`` to point ``c`` at any angle: ropes, struts,
    guy wires, branches.  Turned, so it never collides: keep it over people's
    heads or against something solid."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = max(1e-6, math.sqrt(dx * dx + dy * dy + dz * dz))
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    kw.setdefault("collide", False)
    return b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, math.atan2(dx, dz), 0.0], **kw)


def spans(lo: float, hi: float, gaps: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """What is left of ``lo``..``hi`` between the gaps."""
    out, cur = [], lo
    for a, c in sorted(gaps):
        a, c = max(lo, min(hi, a)), max(lo, min(hi, c))
        if a - cur > 1e-6:
            out.append((cur, a))
        cur = max(cur, c)
    if hi - cur > 1e-6:
        out.append((cur, hi))
    return out


# ================================================================ up and down
def terrace(b, area: Rect, top: float, side: str, cap: str, base: float = 0.0, skin: float = 0.5,
            studs: bool = True, **kw) -> None:
    """A block of ground from ``base`` to ``top``: its sides one colour, a
    skin of another on it (paving, turf)."""
    slab(b, area, top - skin, top - skin - base, side)
    slab(b, area, top, skin, cap, studs=studs, **kw)


def deck(b, area: Rect, top: float, colour: str, holes: Sequence[Rect] = (), thick: float = 0.8,
         **kw) -> None:
    """A floor with nothing under it, round its ``holes`` (stairs come up
    through one).  Leave eight clear under it, or nobody can stand there."""
    kw.setdefault("studs", True)
    for piece in carve(area, list(holes)):
        slab(b, piece, top, thick, colour, **kw)


def open_stair(b, axis: str, near: float, far: float, lo: float, hi: float, y_near: float,
               y_far: float, colour: str = STEEL_DARK, string: str = STEEL, tread: float = 0.6,
               under: Optional[float] = None) -> None:
    """A stair of loose treads on two stringers, open underneath, from
    ``y_near`` at ``near`` to ``y_far`` at ``far`` (either may be the higher):
    ``lo``..``hi`` across.  Two units up a tread, so give it at least three
    along for each: ``far - near`` >= 1.5 times the climb.  The last tread is
    flush with ``far``: butt it against the floor it reaches.

    ``under`` is the floor below it, if people can get under it: the low end is
    then closed in, as far as the treads are too low to walk beneath."""
    steps = max(1, int(math.ceil(abs(y_far - y_near) / 2.0 - 1e-6)))
    dy, run = (y_far - y_near) / steps, (far - near) / steps
    for i in range(steps):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y_near + dy * (i + 1)
        if axis == "x":
            box(b, a, c, top - tread, top, lo, hi, colour, studs=True)
        else:
            box(b, lo, hi, top - tread, top, a, c, colour, studs=True)
        if under is not None and 0.2 < top - tread - under < 8.4:
            if axis == "x":
                box(b, a, c, under, top - tread, lo + 0.3, hi - 0.3, string)
            else:
                box(b, lo + 0.3, hi - 0.3, under, top - tread, a, c, string)
    low, high = (near, far) if y_far > y_near else (far, near)
    ylo, yhi = min(y_near, y_far), max(y_near, y_far)
    for side in (lo - 0.25, hi + 0.25):
        p, q = ([low, ylo - 0.4, side], [high, yhi - 0.4, side]) if axis == "x" else \
               ([side, ylo - 0.4, low], [side, yhi - 0.4, high])
        rod(b, p, q, 0.4, string)


def disc(b, cx: float, cz: float, r: float, top: float, thick: float, colour: str,
         band: float = 4.0, holes: Sequence[Rect] = (), **kw) -> List[Rect]:
    """A round floor as strips ``band`` deep -- round enough to look at and
    solid where it looks solid, which a cylinder is not (a cylinder collides as
    a box, a little inside its rim).  Returns the strips, for ``kerb_ring``."""
    out = []
    for strip in kit.ellipse_rects(cx, cz, r, r, band):
        for piece in carve(strip, list(holes)):
            slab(b, piece, top, thick, colour, **kw)
            out.append(piece)
    return out


def kerb_ring(b, strips: Sequence[Rect], t: float, y0: float, y1: float, colour: str, **kw) -> None:
    """A kerb (or a wall) round the outside of ``disc``'s strips."""
    bands = sorted(strips, key=lambda p: p[2])
    for i, (x0, x1, z0, z1) in enumerate(bands):
        box(b, x0 - t, x0, y0, y1, z0, z1, colour, **kw)
        box(b, x1, x1 + t, y0, y1, z0, z1, colour, **kw)
        if i == 0:
            box(b, x0 - t, x1 + t, y0, y1, z0 - t, z0, colour, **kw)
        if i == len(bands) - 1:
            box(b, x0 - t, x1 + t, y0, y1, z1, z1 + t, colour, **kw)
        if i + 1 < len(bands):
            n0, n1 = bands[i + 1][0], bands[i + 1][1]
            if n0 > x0 + 1e-6:            # the next strip is narrower: our own far edge shows
                box(b, x0 - t, n0 - t, y0, y1, z1, z1 + t, colour, **kw)
                box(b, n1 + t, x1 + t, y0, y1, z1, z1 + t, colour, **kw)
            elif n0 < x0 - 1e-6:          # wider: its near edge does
                box(b, n0 - t, x0 - t, y0, y1, z1 - t, z1, colour, **kw)
                box(b, x1 + t, n1 + t, y0, y1, z1 - t, z1, colour, **kw)


# ===================================================================== railings
def rail_run(b, along: str, lo: float, hi: float, a0: float, a1: float, y: float,
             bar: str = "#d8c060", post: str = STEEL_DARK, heights: Sequence[float] = (0.5, 1.2),
             every: float = 10.0) -> None:
    """One straight run of railing on a floor at ``y``: bars, and the posts
    that carry them, all solid.  It is hip high: it stops a walk off the edge
    and nobody's shot, and anybody can jump it."""
    if hi - lo < 0.6:
        return

    def piece(p0, p1, y0, y1, out, c):
        if along == "x":
            box(b, p0, p1, y0, y1, a0 - out, a1 + out, c)
        else:
            box(b, a0 - out, a1 + out, y0, y1, p0, p1, c)
    for up in heights:
        piece(lo, hi, y + up, y + up + 0.2, 0.0, bar)
    n = max(1, int(round((hi - lo) / every)))
    end = min(0.5, (hi - lo) / 2.0)
    for p in sorted({round(min(max(lo + (hi - lo) * k / n, lo + end), hi - end), 4) for k in range(n + 1)}):
        piece(p - 0.15, p + 0.15, y, y + max(heights) + 0.3, 0.05, post)


def railing(b, area: Rect, y: float, gaps: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None,
            sides: Sequence[str] = ("x-", "x+", "z-", "z+"), t: float = 0.3, **kw) -> None:
    """Railings round a deck, with gaps ((start, end) along a side, in the
    map's own numbers: ``h.xs(a, c)`` for one along x on a half) where the
    stairs and the bridges come.  See :func:`rail_run` for the look of it."""
    x0, x1, z0, z1 = area
    gaps = gaps or {}
    for side in sides:
        if side[0] == "x":
            a0 = x0 if side == "x-" else x1 - t
            for lo, hi in spans(z0, z1, gaps.get(side, ())):
                rail_run(b, "z", lo, hi, a0, a0 + t, y, **kw)
        else:
            a0 = z0 if side == "z-" else z1 - t
            for lo, hi in spans(x0 + t, x1 - t, gaps.get(side, ())):
                rail_run(b, "x", lo, hi, a0, a0 + t, y, **kw)


# ======================================================================= green
def cypress(b, x: float, z: float, y: float = 0.0, s: float = 1.0, leaf: str = "#2f5a34") -> None:
    b.cyl([x, y + 1.0 * s, z], [1.0 * s, 2.0 * s, 1.0 * s], "#6a5038")
    b.cone([x, y + 7.0 * s, z], [3.2 * s, 10.0 * s, 3.2 * s], leaf, collide=False)


def round_tree(b, x: float, z: float, y: float = 0.0, s: float = 1.0, seed: int = 0,
               leaves: Sequence[str] = ("#4a8a3a", "#5a9a44", "#3f7a34"), trunk: str = "#7a5a3a",
               blossom: str = "") -> None:
    """A broad tree: a solid trunk, a crown of four or five clusters over
    head height, a scatter of ``blossom`` (or fruit) in it if given."""
    rng = random.Random(seed * 7919 + 13)
    b.cyl([x, y + 4.0 * s, z], [1.6 * s, 8.0 * s, 1.6 * s], trunk)
    top = y + 9.4 * s
    b.sphere([x, top + 1.6 * s, z], [8.0 * s, 5.6 * s, 8.0 * s], leaves[0], collide=False)
    for k in range(4):
        a = k * math.pi / 2.0 + rng.uniform(-0.4, 0.4)
        r = rng.uniform(2.4, 3.6) * s
        b.sphere([x + math.cos(a) * r, top + rng.uniform(-0.6, 1.4) * s, z + math.sin(a) * r],
                 [rng.uniform(4.6, 6.0) * s, rng.uniform(3.4, 4.4) * s, rng.uniform(4.6, 6.0) * s],
                 leaves[(k + 1) % len(leaves)], collide=False)
    if blossom:
        for k in range(7):
            a, r = rng.uniform(0.0, 6.283), rng.uniform(2.0, 4.6) * s
            b.sphere([x + math.cos(a) * r, top + rng.uniform(-0.4, 3.0) * s, z + math.sin(a) * r],
                     [1.2 * s, 1.0 * s, 1.2 * s], blossom, collide=False)


def bush(b, x: float, z: float, y: float = 0.0, s: float = 1.0, seed: int = 0,
         leaves: Sequence[str] = ("#3f7a34", "#4f8f40"), solid: bool = True) -> None:
    """A clump: solid at the middle (it is cover), leaf round it."""
    rng = random.Random(seed * 31 + 7)
    b.sphere([x, y + 1.1 * s, z], [3.4 * s, 2.8 * s, 3.4 * s], leaves[0], collide=solid)
    for k in range(3):
        a = k * 2.1 + rng.uniform(0.0, 0.8)
        b.sphere([x + math.cos(a) * 1.5 * s, y + 0.8 * s, z + math.sin(a) * 1.5 * s],
                 [2.2 * s, 1.9 * s, 2.2 * s], leaves[(k + 1) % len(leaves)], collide=False)


def fern(b, x: float, z: float, y: float = 0.0, s: float = 1.0, seed: int = 0,
         leaves: Sequence[str] = ("#3a7a2e", "#5a9a3e", "#3a9a3a")) -> None:
    """Fronds fanned round a crown, flat on the floor."""
    rng = random.Random(seed)
    for k in range(5):
        a = k * 2.0 * math.pi / 5.0 + rng.uniform(-0.3, 0.3)
        b.add("leaf", [x + math.sin(a) * 1.3 * s, y + 0.9 * s, z + math.cos(a) * 1.3 * s],
              [1.2 * s, 3.0 * s, 0.2], leaves[k % len(leaves)], collide=False, r=[1.1, a, 0.0])


# ============================================================ the edge of it all
def bounds(b, low: float = 4.0, low_c: str = "#6a6a62", head: float = 40.0, glass: float = 0.06,
           glass_c: str = "#cfe8ff", sides: Sequence[str] = ("x-", "x+", "z-", "z+")) -> None:
    """The edge of the playable map: a wall ``low`` high all round it (the
    margin thick), and glass above to ``head``, so nobody jumps out and
    everybody can see out.  The glass has to stand higher than anything that
    can be reached near it, by a jump (nine) or more."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    area = (-hx - m, hx + m, -hz - m, hz + m)
    room_walls(b, area, m, 0.0, low, low_c, sides=sides)
    room_walls(b, area, m, low, head, glass_c, sides=sides, material="glass", alpha=glass)


def far_ground(b, colour: str, water: str = "", water_sides: Sequence[str] = (), y: float = 0.0,
               reach: float = 1200.0) -> None:
    """The country beyond the walls, to the horizon: land, and on
    ``water_sides`` the sea.  It keeps inside the map's own band."""
    hx, hz, m = b.half_x + b.margin, b.half_z + b.margin, 0.5
    for side, (x0, x1, z0, z1) in (("z-", (-reach, reach, -BAND, -hz)), ("z+", (-reach, reach, hz, BAND)),
                                   ("x-", (-reach, -hx, -hz, hz)), ("x+", (hx, reach, -hz, hz))):
        if side in water_sides:
            box(b, x0, x1, y - m - 0.4, y - 0.4, z0, z1, water or "#3a6f8f", collide=False,
                material="glass", alpha=0.92)
        else:
            box(b, x0, x1, y - m, y, z0, z1, colour, collide=False)


def far_hills(b, colours: Sequence[str], seed: int = 1, count: int = 7, low: float = 60.0,
              high: float = 140.0, sides: Sequence[str] = ("z+", "z-", "x-", "x+"),
              depth: float = 0.0) -> None:
    """Rounded hills along the horizon, out of the fog's way and out of the
    next map's: a line of them on each of ``sides``."""
    rng = random.Random(seed)
    for side in sides:
        along_x = side[0] == "z"
        sign = 1.0 if side[1] == "+" else -1.0
        for k in range(count):
            wide, tall = rng.uniform(240.0, 380.0), rng.uniform(low, high)
            u = (k - (count - 1) / 2.0) * 210.0 + rng.uniform(-40.0, 40.0)
            deep = rng.uniform(140.0, 200.0)
            d = depth or (BAND - deep / 2.0 - 10.0 if along_x else 900.0)
            at = [u, 0.0, sign * d] if along_x else [sign * d, 0.0, u * 0.8]
            if not along_x and abs(at[2]) + wide / 2.0 > BAND:
                continue
            size = [wide, tall * 2.0, deep] if along_x else [deep, tall * 2.0, wide]
            b.sphere(at, size, colours[(k + (sign > 0)) % len(colours)], collide=False)


def window_grid(b, x0: float, x1: float, y0: float, y1: float, at: float, facing: str, colour: str,
                cols: int, rows: int, w: float = 2.0, hgt: float = 3.0, decal: str = "",
                lit: str = "", lit_share: float = 0.0, seed: int = 0) -> None:
    """Rows of windows on a wall: ``x0``..``x1`` along it, ``at`` the plane of
    its face.  ``lit_share`` of them glow in ``lit``."""
    rng = random.Random(seed)
    for r in range(rows):
        for c in range(cols):
            u = x0 + (x1 - x0) * (c + 0.5) / cols
            y = y0 + (y1 - y0) * (r + 0.5) / rows
            on = bool(lit) and rng.random() < lit_share
            x, z = (u, at) if facing[0] == "z" else (at, u)
            panel(b, x, y, z, w, hgt, facing, lit if on else colour, decal="" if on else decal,
                  **({"material": "neon"} if on else {}))
