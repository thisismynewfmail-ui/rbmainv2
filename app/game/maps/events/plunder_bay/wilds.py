"""Building blocks the newer Plunder Bay islands share (common.py has the
ships, the piers and the dressing every island has).

Terrain here is *added*, never dug, except where water runs: a mound is
tiers of slabs each standing on the one below, a step high or less, so a
body can walk up any of it; a river or a pool is a hole in the ground
plate with its own bed and the water over it.  Everything a body can
reach is solid.  The helpers take an :class:`~.common.Isle` and work in the
island's own coordinates.
"""
from __future__ import annotations

import math
from typing import Iterable, List, Optional, Sequence, Tuple

from ..kit import flight, rect, slab
from .common import IRON, PLANK, ROCK, ROCK_DARK, ROPE, SEA_TOP, TIMBER, Isle

Rect = Tuple[float, float, float, float]


def centre(r: Rect) -> Tuple[float, float]:
    return (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0


def mirror(r: Rect) -> Rect:
    """A rectangle's twin across x = 0."""
    return (-r[1], -r[0], r[2], r[3])


def grow(r: Rect, by: float) -> Rect:
    return (r[0] - by, r[1] + by, r[2] - by, r[3] + by)


def inside(r: Rect, x: float, z: float, pad: float = 0.0) -> bool:
    return r[0] - pad <= x <= r[1] + pad and r[2] - pad <= z <= r[3] + pad


# ================================================================ terrain
def tiers(isle: Isle, area: Rect, tops: Sequence[float], colours: Sequence[str],
          inset: float = 4.0, base: float = 0.0, studs: bool = True,
          insets: Optional[Sequence[Tuple[float, float, float, float]]] = None) -> List[Rect]:
    """A stepped hill on ``area``: one slab per height in ``tops``, each
    standing on the one below and drawn in by ``inset`` all round (or by
    ``insets``: (west, east, north, south) per tier).  Returns each tier's
    rectangle."""
    b = isle.b
    x0, x1, z0, z1 = area
    out = []
    below = base
    for k, top in enumerate(tops):
        if insets is not None:
            w, e, n, s = insets[k]
            r = (x0 + w, x1 - e, z0 + n, z1 - s)
        else:
            r = (x0 + inset * k, x1 - inset * k, z0 + inset * k, z1 - inset * k)
        if r[1] - r[0] < 1.0 or r[3] - r[2] < 1.0:
            break
        b.box([(r[0] + r[1]) / 2.0, (below + top) / 2.0, (r[2] + r[3]) / 2.0],
              [r[1] - r[0], top - below, r[3] - r[2]], colours[k % len(colours)], studs=studs)
        out.append(r)
        below = top
    return out


def mound(isle: Isle, x: float, z: float, sizes: Sequence[Tuple[float, float, float]],
          colours: Sequence[str], y: Optional[float] = None, studs: bool = True) -> float:
    """A round-ish mound: tiers of (width, depth, height), each on the one
    below; returns its top."""
    b = isle.b
    y = isle.top(x, z) if y is None else y
    for k, (w, d, h) in enumerate(sizes):
        b.box([x, y + h / 2.0, z], [w, h, d], colours[k % len(colours)], studs=studs)
        y += h
    return y


def boulder(isle: Isle, x: float, z: float, size: float, colours: Sequence[str] = (ROCK, ROCK_DARK),
            y: Optional[float] = None, moss: str = "", seed: int = 0) -> float:
    """A chunky boulder: a big block, a smaller one off its shoulder and a
    cap -- all solid, all standing on the ground.  Returns its top."""
    b = isle.b
    rng = isle.rng
    y = isle.top(x, z) if y is None else y
    w, d, h = size * rng.uniform(0.9, 1.2), size * rng.uniform(0.8, 1.1), size * rng.uniform(0.55, 0.8)
    b.box([x, y + h / 2.0, z], [w, h, d], colours[seed % len(colours)])
    top = y + h
    cw, cd = w * rng.uniform(0.5, 0.7), d * rng.uniform(0.5, 0.7)
    ch = h * rng.uniform(0.25, 0.4)
    cx, cz = x + rng.uniform(-0.12, 0.12) * w, z + rng.uniform(-0.12, 0.12) * d
    b.box([cx, top + ch / 2.0, cz], [cw, ch, cd], colours[(seed + 1) % len(colours)])
    if moss:
        b.box([cx, top + ch + 0.08, cz], [cw * 0.8, 0.16, cd * 0.8], moss, collide=False)
    side = 1.0 if rng.random() < 0.5 else -1.0
    sh = h * rng.uniform(0.4, 0.6)
    b.box([x + side * (w / 2.0 + w * 0.14), y + sh / 2.0, z + rng.uniform(-0.2, 0.2) * d],
          [w * 0.28, sh, d * 0.55], colours[(seed + 1) % len(colours)])
    return top + ch


class Keep:
    """Rectangles a scatter has to keep off (features, trails, what it has
    already put down), each with its own margin."""

    def __init__(self, rects: Iterable[Rect] = (), margin: float = 1.5):
        self.rects: List[Rect] = [grow(r, margin) for r in rects]

    def add(self, r: Rect, margin: float = 1.5) -> None:
        self.rects.append(grow(r, margin))

    def free(self, r: Rect) -> bool:
        return not any(r[0] < o[1] and r[1] > o[0] and r[2] < o[3] and r[3] > o[2] for o in self.rects)


def lumps(isle: Isle, region: Rect, n: int, keep: Keep, colours: Sequence[str],
          size: Tuple[float, float] = (6.0, 14.0), rise: Tuple[float, float] = (0.8, 1.6),
          steps: int = 2, mirror_x: bool = True, tries: int = 40) -> List[Tuple[float, float, float]]:
    """Low turf lumps scattered over ``region`` (and its mirror across
    x = 0): ``steps`` tiers each ``rise`` high, never overlapping anything
    in ``keep`` or each other -- the ground is never left flat for long.
    Returns (x, z, top) of each (the east one of a mirrored pair)."""
    rng = isle.rng
    out = []
    for _ in range(n):
        for _try in range(tries):
            w, d = rng.uniform(*size), rng.uniform(*size)
            x, z = rng.uniform(region[0] + w / 2.0, region[1] - w / 2.0), rng.uniform(region[2] + d / 2.0,
                                                                                     region[3] - d / 2.0)
            r = (x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
            if not keep.free(r) or (mirror_x and not keep.free(mirror(r))):
                continue
            h = rng.uniform(*rise)
            sizes = [(w - k * min(w, d) * 0.3, d - k * min(w, d) * 0.3, h) for k in range(steps)]
            top = 0.0
            for sx in ((-1.0, 1.0) if mirror_x else (1.0,)):
                top = mound(isle, sx * x, z, sizes, colours, y=0.0)
                keep.add(mirror(r) if sx < 0 else r)
            out.append((x, z, top))
            break
    return out


def bush(isle: Isle, x: float, z: float, size: float, colours: Sequence[str], y: Optional[float] = None) -> None:
    """A solid clump of jungle: two or three leafy balls you go round."""
    b = isle.b
    y = isle.top(x, z) if y is None else y
    rng = isle.rng
    b.sphere([x, y + size * 0.42, z], [size, size * 0.9, size], colours[0])
    b.sphere([x + size * 0.32, y + size * 0.3, z - size * 0.22], [size * 0.66, size * 0.6, size * 0.66], colours[1 % len(colours)])
    if size > 3.0:
        b.sphere([x - size * 0.3, y + size * 0.28, z + size * 0.28], [size * 0.6, size * 0.55, size * 0.6],
                 colours[2 % len(colours)])
    if rng.random() < 0.5:
        b.sphere([x + size * 0.1, y + size * 0.86, z], [size * 0.3, size * 0.3, size * 0.3], "#e85aa8",
                 collide=False)


def clumps(isle: Isle, region: Rect, n: int, keep: Keep, colours: Sequence[str],
           size: Tuple[float, float] = (2.6, 5.0), mirror_x: bool = True, tries: int = 30) -> None:
    """Clumps of solid jungle scattered like :func:`lumps`."""
    rng = isle.rng
    for _ in range(n):
        for _try in range(tries):
            s = rng.uniform(*size)
            x, z = rng.uniform(region[0] + s, region[1] - s), rng.uniform(region[2] + s, region[3] - s)
            r = (x - s * 0.8, x + s * 0.8, z - s * 0.8, z + s * 0.8)
            if not keep.free(r) or (mirror_x and not keep.free(mirror(r))):
                continue
            for sx in ((-1.0, 1.0) if mirror_x else (1.0,)):
                bush(isle, sx * x, z, s, colours)
                keep.add(mirror(r) if sx < 0 else r, 0.5)
            break


# ================================================================== water
def channel(isle: Isle, rects: Sequence[Rect], bed: float, colour: str, water: str,
            alpha: float = 0.6, top: float = SEA_TOP) -> None:
    """A river or a pool in holes already left in the ground plate: its
    bed (solid) and the water over it.  ``rects`` must not overlap."""
    b = isle.b
    for r in rects:
        slab(b, r, bed, 3.0, colour, studs=True)
        if top > bed:
            x0, x1, z0, z1 = r
            b.box([(x0 + x1) / 2.0, (bed + top) / 2.0, (z0 + z1) / 2.0], [x1 - x0, top - bed, z1 - z0],
                  water, material="glass", alpha=alpha, collide=False)


def stones(isle: Isle, points: Iterable[Tuple[float, float]], top: float, colour: str,
           size: float = 3.2) -> None:
    """Stepping stones standing up out of a river bed to ``top``."""
    b = isle.b
    for k, (x, z) in enumerate(points):
        bed = isle.top(x, z, top - 0.1)
        s = size * (0.9 + 0.2 * ((k * 7) % 3) / 2.0)
        b.box([x, (bed + top) / 2.0, z], [s, top - bed, s * 0.9], colour, studs=True)


# ================================================================ bridges
def plank_bridge(isle: Isle, axis: str, a0: float, a1: float, c: float, top: float, width: float,
                 bed: float, colours: Sequence[str] = (PLANK, "#9a7a52"), rails: bool = True,
                 post: str = TIMBER, rope: str = ROPE) -> None:
    """A plank bridge along ``axis`` from a0 to a1, centred at ``c`` across,
    its deck's top at ``top``, on beams and posts down to ``bed``; rope
    rails between the end posts, well over the head of anybody standing on
    the ground beside its ends."""
    b = isle.b
    length = abs(a1 - a0)
    lo = min(a0, a1)
    n = max(2, int(length // 2.0))

    def box(u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, colour: str, **kw) -> None:
        if axis == "x":
            b.box([(u0 + u1) / 2.0, (y0 + y1) / 2.0, (v0 + v1) / 2.0], [u1 - u0, y1 - y0, v1 - v0], colour, **kw)
        else:
            b.box([(v0 + v1) / 2.0, (y0 + y1) / 2.0, (u0 + u1) / 2.0], [v1 - v0, y1 - y0, u1 - u0], colour, **kw)

    def cyl(u: float, v: float, y0: float, y1: float, d: float, colour: str, **kw) -> None:
        x, z = (u, v) if axis == "x" else (v, u)
        b.cyl([x, (y0 + y1) / 2.0, z], [d, y1 - y0, d], colour, **kw)

    for k in range(n):
        u0 = lo + k * length / n
        box(u0 + 0.06, u0 + length / n - 0.06, c - width / 2.0, c + width / 2.0, top - 0.4, top,
            colours[k % len(colours)])
    for dv in (-width / 2.0 + 0.45, width / 2.0 - 0.45):
        box(lo, lo + length, c + dv - 0.45, c + dv + 0.45, top - 0.95, top - 0.4, TIMBER)
    if not rails:
        return
    for u in (lo + 0.5, lo + length - 0.5):
        for dv in (-width / 2.0 - 0.45, width / 2.0 + 0.45):
            cyl(u, c + dv, bed, top + 4.0, 0.8, post)
    for dv in (-width / 2.0 - 0.45, width / 2.0 + 0.45):
        box(lo + 0.9, lo + length - 0.9, c + dv - 0.12, c + dv + 0.12, top + 3.62, top + 3.86, rope,
            collide=False)


def stairs(isle: Isle, axis: str, near: float, far: float, lo: float, hi: float, y_near: float,
           y_far: float, colour: str, rise: float = 1.0) -> None:
    """A flight standing on the floor it starts from (its blocks go down to
    the lower of its two floors, never into the ground under it)."""
    flight(isle.b, axis, near, far, lo, hi, y_near, y_far, colour, fill=min(y_near, y_far), rise=rise)


# ================================================================ buildings
def stilt_hut(isle: Isle, area: Rect, floor: float, door: str, colour: str, roof: str,
              height: float = 7.0, porch: float = 4.0, ground: float = 0.0, post: str = TIMBER,
              deck: str = PLANK, lights: str = "#ffcf8a", stair_w: float = 4.0) -> Rect:
    """A hut on stilts: posts at the corners, a plank floor at ``floor``, a
    porch ``porch`` deep on the ``door`` side with stairs down off its end
    to ``ground``, walls with the door, a flat roof under a stepped thatch.
    Returns the porch's rectangle (somewhere to stand, up out of the way)."""
    from ..kit import building, gable
    b = isle.b
    x0, x1, z0, z1 = area
    # the porch
    if door == "z+":
        pr = (x0, x1, z1, z1 + porch)
    elif door == "z-":
        pr = (x0, x1, z0 - porch, z0)
    elif door == "x+":
        pr = (x1, x1 + porch, z0, z1)
    else:
        pr = (x0 - porch, x0, z0, z1)
    whole = (min(x0, pr[0]), max(x1, pr[1]), min(z0, pr[2]), max(z1, pr[3]))
    slab(b, whole, floor, 0.5, deck, studs=True)
    for px in (whole[0] + 0.6, whole[1] - 0.6):
        for pz in (whole[2] + 0.6, whole[3] - 0.6):
            b.cyl([px, (ground + floor - 0.5) / 2.0, pz], [1.0, floor - 0.5 - ground, 1.0], post)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    along = cx if door in ("z-", "z+") else cz
    span = (along - 1.6, along + 1.6)
    building(b, area, floor, height, colour, t=0.6, roof_colour=roof, roof_t=0.5, floor_colour="",
             doors={door: [(span[0], span[1], floor + 5.4)]}, lights=lights, studs_roof=False)
    gable(b, area, floor + height + 0.5, roof, "x" if x1 - x0 >= z1 - z0 else "z", tiers=3, rise=1.1,
          overhang=0.8)
    # stairs down off the porch's far end (along the wall it runs beside)
    if door in ("z+", "z-"):
        out = 1.0 if door == "z+" else -1.0
        edge = pr[3] if door == "z+" else pr[2]
        sx = (pr[0] + 1.0, pr[0] + 1.0 + stair_w)
        flight(b, "z", edge + out * (floor - ground) * 1.1, edge, sx[0], sx[1], ground, floor, post,
               fill=ground, rise=1.0)
    else:
        out = 1.0 if door == "x+" else -1.0
        edge = pr[1] if door == "x+" else pr[0]
        sz = (pr[2] + 1.0, pr[2] + 1.0 + stair_w)
        flight(b, "x", edge + out * (floor - ground) * 1.1, edge, sz[0], sz[1], ground, floor, post,
               fill=ground, rise=1.0)
    return pr


# =================================================================== props
def canopy_tree(isle: Isle, x: float, z: float, y: Optional[float], h: float, k: int,
                leaves: Sequence[str] = ("#2e7a2a", "#3a8a34", "#46963c"),
                bark: Sequence[str] = ("#a89a7a", "#9a8a6a", "#b0a282")) -> None:
    """A rainforest tree: a pale trunk on buttress roots (solid), a crown of
    leaves in two layers high overhead, a liana hanging."""
    b = isle.b
    y = isle.top(x, z) if y is None else y
    b.cyl([x, y + h / 2.0, z], [2.0, h, 2.0], bark[k % len(bark)])
    for j in range(4):
        a = j * math.pi / 2.0 + 0.4 + k
        b.box([x + math.sin(a) * 1.5, y + 0.7, z + math.cos(a) * 1.5],
              [0.6 if j % 2 else 2.2, 1.4, 2.2 if j % 2 else 0.6], "#8a7a5a")
    for j in range(3):
        a = j * math.tau / 3.0 + k
        b.sphere([x + math.sin(a) * 3.4, y + h + 0.6, z + math.cos(a) * 3.4], [8.0, 3.6, 8.0],
                 leaves[(j + k) % len(leaves)], collide=False)
    b.sphere([x, y + h + 2.4, z], [9.0, 4.0, 9.0], leaves[(k + 1) % len(leaves)], collide=False)
    b.box([x + 1.6, y + h - 5.4, z], [0.24, 10.0, 0.24], "#3a7a2e", collide=False)


def fern(isle: Isle, x: float, z: float, y: Optional[float] = None, colour: str = "#4a9a3a",
         n: int = 6, size: float = 1.0) -> None:
    """Fronds lying flat on the ground in a star (nothing to walk into)."""
    b = isle.b
    y = isle.top(x, z) if y is None else y
    for k in range(n):
        a = k * math.tau / n + isle.rng.uniform(-0.2, 0.2) + 0.13
        b.box([x + math.cos(a) * 1.5 * size, y + 0.07, z + math.sin(a) * 1.5 * size],
              [3.0 * size, 0.12, 0.9 * size], colour, collide=False, r=[0.0, -a, 0.0])


def crate(isle: Isle, x: float, z: float, s: float = 2.6, y: Optional[float] = None,
          colour: str = "#a07a52") -> float:
    y = isle.top(x, z) if y is None else y
    isle.b.box([x, y + s / 2.0, z], [s, s, s], colour, decal="planks")
    return y + s


def lamp(isle: Isle, x: float, z: float, y: Optional[float] = None, h: float = 5.0,
         glow: str = "#ffcf7a", pole: str = TIMBER) -> None:
    """A lantern on a post: the post solid, the lantern fixed on its top."""
    b = isle.b
    y = isle.top(x, z) if y is None else y
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], pole)
    b.box([x, y + h + 0.15, z], [1.1, 0.3, 1.1], IRON, material="metal")
    b.box([x, y + h + 0.85, z], [0.8, 1.1, 0.8], glow, material="neon")
    b.box([x, y + h + 1.55, z], [1.0, 0.3, 1.0], IRON, material="metal")


def sign(isle: Isle, x: float, z: float, text: str, face: str = "z+", y: Optional[float] = None,
         board: str = "#c8a878", ink: str = "#3a2010", w: float = 4.4, h: float = 2.2,
         post_h: float = 4.0) -> None:
    """A painted board on a post (text decals print on +Z: the board is
    turned to face ``face``)."""
    from ..kit import sign_decal
    b = isle.b
    y = isle.top(x, z) if y is None else y
    b.cyl([x, y + post_h / 2.0, z], [0.5, post_h, 0.5], TIMBER)
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[face]
    off = {"z+": (0.0, 0.31), "z-": (0.0, -0.31), "x+": (0.31, 0.0), "x-": (-0.31, 0.0)}[face]
    b.box([x + off[0], y + post_h - h / 2.0 + 0.3, z + off[1]], [w, h, 0.24], board,
          r=[0.0, turn, 0.0], decal=sign_decal(text, board, ink, w / h))
