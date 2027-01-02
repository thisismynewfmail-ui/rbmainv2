"""Parc del Drac -- a hillside park in broken tile, by an architect who hated
straight lines.

The city gave Mestre Rodo a bare hill over the sea and asked for a park.  He
gave them back a hall with a hundred columns (ninety-six; the other four are
on the roof, holding up the sky), a plaza on top of it with a serpent for a
bench, streets that lean, and two dragons, Foc and Mar.  Everything a hand can
reach is trencadis -- old plates smashed and laid again as suns, fish and
lizards -- and at sunset, when the light comes in low off the sea, the
dragons' scales ripple.  Each has its jaws open at the end of a grand stair, a
tongue to walk up and a flag in its mouth, and it does not take its eyes off
anybody who makes away with one.

The hill climbs from the sea (south, +z) to the top of the park (north, -z)
in four great steps, each one's edge a leaning colonnade with a way along the
top and another in the shade underneath.  Layout (red to the west; mirrored
about x = 0)::

    z -214 ......... the hill goes on up: pines, the funicular, the summit ..........
           y 36   almond terraces    THE UNFINISHED TOWER   almond terraces, the nest
    z -150 ===nest viaduct======================================nest viaduct===
           y 24   high   dovecote  cactus  |  THEATRE  |  cactus    ...          ||
                  viaduct (outpost) garden |  castell  |                    (the high
    z  -74 ===the wave===============================|       |====the wave== viaduct,
           y 12  gill    lily garden   | PLAZA (30), serpent bench, the Eye | to the
    z    0 DRAGON'S HEAD = palm avenue = HALL OF A HUNDRED COLUMNS (14) === crown)
           stair & tongue  chimney garden | CISTERN (-8) under it |
    z  +84 ===potters' arcade, the kilns behind it=====water stair====...
           y  0  tail pond  umbrellas  tile street, roofs   gate court, the lodges
    z +200 .... the promenade and its balustrade; the city and the sea, far below ..

Down the hillside at u = 165 on either side runs the stair street, the only
straight line in the park.  The town hall insisted.  There is a sign.

Under it all: from the cistern a tunnel runs out level with the street,
beneath the avenue, past the back door of the kilns and a way out under the
arcade, to the dragon's belly; the belly climbs inside the neck to the
throat, behind the flag.  Over it all: the dragon's back is a walk between its
spines, from the tip of the tail in the tail pond to the crown, where the high
viaduct joins it and the blowhole drops straight onto the flag.

The sun stands low over the sea on the park's own middle line, so shadows run
due north up the hill; they are laid by hand (``shade``), which is what an
hour before sunset looks like here.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from . import kit
from .kit import Half, carve, flight, halves, holed_wall, rect, room_walls, sign_decal, slab

HALF = (316.0, 214.0)
SKY = {"top": "#8c86f4", "horizon": "#ffc487", "sun": [0.0, 0.44, 0.9],
       "clouds": 0.4, "tint": "#ffc08a"}
AMBIENT = "#ffdcb8"
GROUND = "#ffd272"
FOG = 1000.0

# ------------------------------------------------------------------ palette
GROUT = "#fbf3e2"
EARTH = "#ffd272"            # the park's raked golden earth
EARTH_DARK = "#e8b058"
SOIL = "#a87646"
STONE = "#ecc284"            # honey stone
STONE_DARK = "#d8a662"
STONE_LIGHT = "#f8dfae"
PLASTER = "#fff4de"
PAVE = "#ffe6b4"
LAWN = "#93c83e"
LAWN_DARK = "#6aa83a"
LEAF = "#3f9a42"
LEAF_LIGHT = "#6cbc3a"
PINE = "#2f7a48"
CYPRESS = "#245c3c"
TURQ = "#21c2b4"
TEAL = "#128c8c"
COBALT = "#1560c4"
NAVY = "#0d3a86"
SKYBLUE = "#4ab4ec"
LEMON = "#ffd23a"
ORANGE = "#ff8420"
VERMILION = "#e8461e"
CRIMSON = "#b81e1e"
MAGENTA = "#e8307a"
BLOSSOM = "#ffc8d8"
VIOLET = "#7a48c4"
TERRA = "#d87040"
WATER = "#2ac0cc"
IRON = "#2c3038"
WOOD = "#96622f"
WOOD_DARK = "#5e3c22"
BARK = "#b8875a"
LAMP = "#ffe2a0"
OCULUS = "#9fe8ff"
SHADOW = "#54306a"           # (evening shadows are violet)

# each side's dragon: fire in the west, the sea in the east
SKIN = {"red": VERMILION, "blue": COBALT}
SKIN_DARK = {"red": CRIMSON, "blue": NAVY}
SKIN_LIGHT = {"red": ORANGE, "blue": SKYBLUE}
BELLY = {"red": LEMON, "blue": TURQ}
SPINE = {"red": TURQ, "blue": ORANGE}
GLOW = {"red": "#ff9a3a", "blue": "#5ae0ff"}
HIDE = {"red": "mosaic_scalef", "blue": "mosaic_scales"}
EMBER = {"red": "mosaic_glowf", "blue": "mosaic_glows"}     # (the same, lit from inside)
PLATES = {"red": "mosaic_bellyf", "blue": "mosaic_bellys"}
MIX = {"red": "mosaic_fire", "blue": "mosaic_sea"}
WAVES = {"red": "mosaic_ember", "blue": "mosaic_wave"}
# a stair's risers run through these from bottom to top: embers, the sea, or
# every colour there is
RAMPS = {"red": ("#8c1430", "#b81e1e", "#dc341c", "#f05c1c", "#ff8420", "#ffae22", "#ffd23a", "#ffe88a"),
         "blue": ("#0d2a6a", "#0d47a1", "#1560c4", "#1f86dc", "#1aa6c4", "#21c2b4", "#6fdcd2", "#b8f4ec"),
         "all": (VERMILION, ORANGE, LEMON, "#8cc83a", TURQ, SKYBLUE, COBALT, VIOLET, MAGENTA)}
NAME = {"red": "FOC", "blue": "MAR"}

# ------------------------------------------------------------------ heights
L1, L2, L3 = 12.0, 24.0, 36.0
HALL_Y = 14.0
PLAZA = 30.0
CIST = -8.0
WATER_Y = -6.6
MOUTH = 20.0                 # the floor of the dragon's mouth
CROWN = 46.0

# ------------------------------------------------------------------- layout
PITCH = 11.5
ROWS = [PITCH * (i - 4.5) for i in range(10)]        # the hall's column lines
HX = 58.0                    # the hall
EYE = [(-10.0, 10.0, -6.5, 6.5), (-6.5, 6.5, -10.0, -6.5), (-6.5, 6.5, 6.5, 10.0)]
TUN = (29.0, 40.0)           # the tunnel, z
WELL = (8.0, 30.0, -49.5, -42.5)       # the stair from the hall up to the plaza
STREET = (158.0, 172.0)      # the stair street, u
LILY = (96.0, 140.0, -54.0, -26.0)
KILNS = (88.0, 146.0, 42.0, 70.0)
KILN_DOORS = ((94.0, 102.0), (113.0, 121.0), (132.0, 140.0))
PASSAGE = (186.0, 194.0, 40.0, 70.0)   # from the tunnel out under the arcade
TRENCH = (66.0, 98.0, 19.0, 27.0)
BELLY_U = (268.0, 291.0)
BELLY_Z = (28.0, 138.0)
BODY_U = (262.0, 298.0)
THEATRE_U = 62.0

# the terraces' edges wander: (u0, u1, z) for each stretch, from the middle out
E1 = ((62, 74, 84), (74, 86, 86), (86, 98, 88), (98, 110, 88), (110, 122, 86), (122, 134, 84),
      (134, 146, 82), (146, 158, 82), (158, 172, 84), (172, 184, 84), (184, 196, 82), (196, 208, 80))
E2 = ((78, 90, -68), (90, 102, -70), (102, 114, -72), (114, 126, -74), (126, 138, -75),
      (138, 150, -74), (150, 158, -73), (158, 172, -74), (172, 184, -72), (184, 196, -70),
      (196, 208, -69), (208, 220, -69), (220, 234, -70), (234, 248, -72), (248, 262, -74),
      (262, 276, -74), (276, 298, -74))
E3 = ((62, 78, -146), (78, 90, -145), (90, 102, -146), (102, 114, -148), (114, 126, -150),
      (126, 138, -152), (138, 150, -153), (150, 158, -152), (158, 172, -150), (172, 184, -148),
      (184, 196, -146), (196, 208, -145), (208, 220, -146), (220, 234, -148), (234, 248, -150),
      (248, 262, -151), (262, 276, -150), (276, 298, -150))
BACK = 10.4                  # from a viaduct's edge to the rock at its back

# the tail: (u, z, width along x, along z, top), from the body to the tip
TAIL = ((280, 146, 32, 10, 18.6), (279, 156, 28, 14, 17.2), (275, 167, 26, 14, 15.8), (267, 177, 25, 15, 14.4),
        (256, 185, 23, 15, 13.0), (244, 190, 20, 14, 11.6), (231, 191, 19, 13, 10.2), (219, 188, 17, 14, 8.8),
        (210, 180, 15, 15, 7.4), (205, 168, 13, 15, 6.0), (203, 156, 12, 14, 4.6), (204, 145, 11, 13, 3.2),
        (207, 135, 9, 11, 1.8))
POND = (236.0, 160.0, 21.0, 19.0)


# ================================================================== helpers
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), y1 - y0, abs(z1 - z0)], c, **kw)


def hbox(h: Half, u0, u1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, u being the distance from the middle line."""
    lo, hi = h.xs(u0, u1)
    return box(h.b, lo, hi, y0, y1, min(z0, z1), max(z0, z1), c, **kw)


def tiled(part, decal):
    """The decal printed all over a part, not only on its front."""
    part["dec"] = decal
    part["dw"] = 1
    return part


def shape(b, kind, x, y, z, w, hgt, d, c, yaw=0.0, dec="", m="", a=1.0, rx=0.0, rz=0.0):
    """One of the park's sculpted shapes (or any other), to look at: what
    there is to bump into is put behind it separately."""
    part = b.add(kind, [x, y, z], [w, hgt, d], c, r=[rx, yaw, rz], collide=False, material=m, alpha=a)
    return tiled(part, dec) if dec else part


def ghost(b, x0, x1, y0, y1, z0, z1):
    """Something solid nobody sees: the block behind a curved shape."""
    return box(b, min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), STONE, alpha=0.0)


def hghost(h: Half, u0, u1, y0, y1, z0, z1):
    lo, hi = h.xs(u0, u1)
    return ghost(h.b, lo, hi, y0, y1, z0, z1)


def pick(value, k):
    return value if isinstance(value, str) else value[k % len(value)]


def skin(b, facing, at, a0, a1, y0, y1, colour, decal, cell=8.0, tall=0.0, d=0.16, holes=(), relief=0.0, over=0.0, m=""):
    """A wall's face laid in tile: panels about ``cell`` across, flat on the
    plane at ``at`` facing ``facing``, from a0 to a1 along it, round the
    ``holes`` ((a, c, y0, y1) each).  ``colour`` and ``decal`` may be lists to
    go through; ``relief`` lets some panels stand out from the wall, those
    above ``over`` (lower ones would be something to walk into)."""
    ox, oz = OUT[facing]
    whole = (min(a0, a1), max(a0, a1), y0, y1)
    cuts = [(min(p[0], p[1]), max(p[0], p[1]), p[2], p[3]) for p in holes]
    for lo, hi, ya, yb in (carve(whole, cuts) if cuts else [whole]):
        n = max(1, int(round((hi - lo) / cell)))
        rows = max(1, int(round((yb - ya) / (tall or cell))))
        step, hgt = (hi - lo) / n, (yb - ya) / rows
        for j in range(rows):
            for i in range(n):
                u = lo + step * (i + 0.5)
                k = i + j * 2
                t = d + (relief * ((i * 5 + j * 3) % 4) / 3.0 if ya + hgt * j >= over - 1e-6 else 0.0)
                x, z = (at + ox * t / 2.0, u) if ox else (u, at + oz * t / 2.0)
                b.box([x, ya + hgt * (j + 0.5), z], [step, hgt, t], pick(colour, k),
                      r=[0.0, TURN[facing], 0.0], collide=False, decal=pick(decal, k), material=m)


def hskin(h: Half, facing, at, a0, a1, y0, y1, colour, decal, holes=(), **kw):
    """The same on a half: ``facing`` is "out" (away from the middle line) or
    "in" with ``at`` a distance out, or "z+"/"z-" with the run given so."""
    if facing in ("in", "out"):
        skin(h.b, h.outward if facing == "out" else h.inward, h.x(at), a0, a1, y0, y1, colour, decal,
             holes=holes, **kw)
    else:
        lo, hi = h.xs(a0, a1)
        skin(h.b, facing, at, lo, hi, y0, y1, colour, decal,
             holes=[(*h.xs(p[0], p[1]), p[2], p[3]) for p in holes], **kw)


def paint(b, x0, x1, z0, z1, y, colour, decal, cell=8.0, d=0.1, holes=(), **kw):
    """Tile laid on a floor at ``y``: squares about ``cell`` across."""
    whole = (min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1))
    for lo, hi, lz, hz in (carve(whole, list(holes)) if holes else [whole]):
        nx = max(1, int(round((hi - lo) / cell)))
        nz = max(1, int(round((hz - lz) / cell)))
        sx, sz = (hi - lo) / nx, (hz - lz) / nz
        for i in range(nx):
            for j in range(nz):
                tiled(b.box([lo + sx * (i + 0.5), y + d / 2.0, lz + sz * (j + 0.5)], [sx, d, sz],
                            pick(colour, i + j), collide=False, **kw), pick(decal, i + j))


def hpaint(h: Half, u0, u1, z0, z1, y, colour, decal, holes=(), **kw):
    lo, hi = h.xs(u0, u1)
    paint(h.b, lo, hi, z0, z1, y, colour, decal, holes=[h.r(*p) for p in holes], **kw)


def cover(b, area, y, rise, colour, holes=(), **kw):
    """A low solid layer over a floor (a lawn, a bed) round what is in it."""
    for piece in carve(area, list(holes)):
        slab(b, piece, y + rise, rise, colour, **kw)


def block(h: Half, u0, u1, y0, y1, z0, z1, colour, decal, cell=9.0, studs=True):
    """A solid block in pieces about ``cell`` across, tiled all over."""
    nu = max(1, int(round(abs(u1 - u0) / cell)))
    nz = max(1, int(round(abs(z1 - z0) / cell)))
    for i in range(nu):
        for j in range(nz):
            tiled(hbox(h, u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu, y0, y1,
                       z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz, pick(colour, i + j),
                       studs=studs), pick(decal, i + j))


def ramp(name: str, k: int, n: int) -> str:
    """The ``k``-th of ``n`` colours up a ramp."""
    run = RAMPS[name]
    if name == "all":
        return run[k % len(run)]
    return run[min(len(run) - 1, int((k + 0.5) * len(run) / max(1, n)))]


def stairs(b, axis, low, high, lo, hi, y0, y1, colour, fill, riser="all", rise=1.34, studs=False, wide=26.0):
    """A flight from ``low`` (at y0) up to ``high`` (at y1), its risers laid
    in broken tile."""
    lo, hi = min(lo, hi), max(lo, hi)
    n = max(1, int(math.ceil((y1 - y0) / rise - 1e-6)))
    flight(b, axis, low, high, lo, hi, y0, y1, colour, fill=fill, rise=(y1 - y0) / n + 1e-6, studs=studs)
    if not riser:
        return
    run, dy = (high - low) / n, (y1 - y0) / n
    facing = axis + ("-" if high > low else "+")
    m = max(1, int(round((hi - lo) / wide)))
    for i in range(n):
        c, dec = (ramp(riser, i, n), "mosaic_riser") if riser in RAMPS else (GROUT, riser)
        skin(b, facing, low + run * i, lo, hi, y0 + dy * i, y0 + dy * (i + 1), c, dec, cell=(hi - lo) / m, tall=dy, d=0.1)


def hstairs(h: Half, axis, low, high, lo, hi, y0, y1, colour, fill, **kw):
    """``stairs`` on a half: along "x", low and high are distances out."""
    if axis == "x":
        stairs(h.b, "x", h.x(low), h.x(high), lo, hi, y0, y1, colour, fill, **kw)
    else:
        a, c = h.xs(lo, hi)
        stairs(h.b, "z", low, high, a, c, y0, y1, colour, fill, **kw)


def arch(b, axis, at, thick, lo, hi, y0, y1, colour, dec=""):
    """The curve of an arch set into a square opening in a wall running
    along ``axis`` at ``at``, lo..hi wide and y0..y1 high."""
    mid, w = (lo + hi) / 2.0, abs(hi - lo)
    x, z, yaw = (mid, at, 0.0) if axis == "x" else (at, mid, math.pi / 2.0)
    shape(b, "mosaic_arch", x, (y0 + y1) / 2.0, z, w, y1 - y0, thick, colour, yaw=yaw, dec=dec)


def board(b, x, y, z, w, hgt, facing, colour, decal="", d=0.4, **kw):
    """A flat board whose back lies on the plane through (x, z), its face
    looking along ``facing``."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", kw.get("alpha", 1.0) > 0)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def notice(b, x, y, z, w, hgt, facing, text, bg="#fff4de", ink="#1a3a6a", d=0.4, **kw):
    """A sign fixed flat to something, in the park's own cream and blue."""
    return board(b, x, y, z, w, hgt, facing, bg, sign_decal(text, bg, ink, w / hgt), d=d, **kw)


def post(b, x, z, y, text, w=6.0, hgt=2.6, facing="z+", up=3.2, bg="#fff4de", ink="#1a3a6a"):
    """A notice on two short posts: solid, as anything at eye height is."""
    ox, oz = OUT[facing]
    for s in (-1, 1):
        px, pz = (x + s * (w / 2.0 - 0.5), z) if oz else (x, z + s * (w / 2.0 - 0.5))
        b.box([px, y + (up + hgt) / 2.0, pz], [0.4, up + hgt, 0.4], WOOD_DARK)
    notice(b, x + ox * 0.2, y + up + hgt / 2.0, z + oz * 0.2, w, hgt, facing, text, bg, ink, d=0.3)


def rod(b, a, c, w, colour, **kw):
    """A bar from point ``a`` to point ``c`` (turned, so decoration)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    kw.setdefault("collide", False)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, length, w], colour,
                 r=[math.acos(max(-1.0, min(1.0, dy / length))), math.atan2(dx, dz), 0.0], **kw)


_shades = [0]


def shade(b, x, z, y, w, length, a=0.2, c=SHADOW):
    """The evening shadow of something ``w`` wide standing at (x, z) on a
    floor at ``y``: the sun is due south, so it lies due north."""
    _shades[0] += 1
    top = y + 0.13 + (_shades[0] * 7 % 23) * 0.0045
    box(b, x - w / 2.0, x + w / 2.0, y, top, z - length, z, c, alpha=a, collide=False)


# ================================================================== planting
def clump(b, x, y, z, w, hgt, d, c=LEAF, dec="mosaic_leafy", yaw=0.0):
    shape(b, "mosaic_puff", x, y, z, w, hgt, d, c, yaw=yaw + 0.37, dec=dec)


def foot(b, x, z, y, w=4.4, dec="mosaic_plate"):
    """The square of tile a tree stands in."""
    tiled(b.box([x, y + 0.35, z], [w, 0.7, w], "#ffffff"), dec)


def palm(b, x, z, y, hgt=17.0, seed=0, shadow=12.0):
    """A palm: a ringed trunk (solid) and a head of fronds."""
    shape(b, "mosaic_trunk", x, y + hgt / 2.0, z, 3.0, hgt, 3.0, BARK, yaw=seed * 1.7, dec="mosaic_bark")
    ghost(b, x - 0.75, x + 0.75, y, y + hgt, z - 0.75, z + 0.75)
    for k in range(8):
        a = k * math.tau / 8.0 + seed * 0.7
        low = k % 2
        ln = 11.0 if low else 9.2
        b.add("mosaic_frond", [x + math.sin(a) * ln / 2.0, y + hgt + (0.9 if low else 2.0), z + math.cos(a) * ln / 2.0],
              [4.6, 4.2, ln], LEAF if low else LEAF_LIGHT, r=[0.0, a, 0.0], collide=False)
    if shadow:
        shade(b, x, z, y, 1.3, shadow)


def orange_tree(b, x, z, y, s=1.0, seed=0, fruit=ORANGE, leaf=LEAF):
    b.cyl([x, y + 2.4 * s, z], [0.9 * s, 4.8 * s, 0.9 * s], WOOD)
    clump(b, x, y + 6.8 * s, z, 6.8 * s, 5.8 * s, 6.8 * s, leaf, yaw=seed)
    for k in range(4):
        a = seed + k * 1.7
        e = 0.3 * math.sin(k * 1.9 + seed)
        r = 3.05 * s * math.cos(e)
        b.sphere([x + math.sin(a) * r, y + 6.8 * s + math.sin(e) * 2.7 * s, z + math.cos(a) * r],
                 [1.05 * s] * 3, fruit, r=[0.0, 0.6, 0.0], collide=False)


def tub(b, x, z, y, w=4.0, c=COBALT, tree="orange", seed=0, s=0.9):
    """A tiled tub with something growing in it: cover, wherever it stands."""
    tiled(b.box([x, y + 1.3, z], [w, 2.6, w], c), "mosaic_plate" if seed % 2 else "mosaic_candy")
    b.box([x, y + 2.75, z], [w + 0.5, 0.3, w + 0.5], GROUT)
    if tree == "orange":
        orange_tree(b, x, z, y + 2.9, s, seed)
    else:
        clump(b, x, y + 4.6, z, w * 1.25, 3.8, w * 1.25, MAGENTA if tree == "bloom" else LEAF_LIGHT,
              dec="mosaic_petals" if tree == "bloom" else "mosaic_leafy", yaw=seed)


def cypress(b, x, z, y, hgt=20.0, w=4.6):
    b.cyl([x, y + 1.0, z], [1.0, 2.0, 1.0], WOOD_DARK)
    clump(b, x, y + 1.2 + hgt * 0.42, z, w, hgt * 0.84, w, CYPRESS)
    b.cone([x, y + 1.2 + hgt * 0.78, z], [w * 0.8, hgt * 0.5, w * 0.8], CYPRESS, r=[0.0, 0.4, 0.0], collide=False)


def stone_pine(b, x, z, y, hgt=17.0, w=17.0, seed=0, solid=True):
    """An umbrella pine: a bare leaning trunk and a flat dark head."""
    lean = 1.6 * math.sin(seed * 2.1)
    rod(b, [x, y - 0.2, z], [x + lean, y + hgt, z], 1.5, WOOD)
    if solid:
        ghost(b, x - 0.8, x + 0.8, y, y + hgt * 0.7, z - 0.8, z + 0.8)
    clump(b, x + lean, y + hgt + 1.4, z, w, 5.4, w * 0.9, PINE, yaw=seed)
    clump(b, x + lean + w * 0.18, y + hgt + 3.4, z - w * 0.1, w * 0.62, 4.0, w * 0.58, "#3f8c50", yaw=seed + 1.0)


def almond(b, x, z, y, s=1.0, seed=0):
    """An almond in blossom."""
    b.cyl([x, y + 2.2 * s, z], [1.0 * s, 4.4 * s, 1.0 * s], WOOD_DARK)
    for k, (dx, dy, dz, w) in enumerate(((0.3, 8.0, 0.0, 6.8), (2.5, 5.9, 1.2, 4.8), (-2.3, 6.3, -1.4, 5.0))):
        a = seed * 1.3
        b_x = dx * math.cos(a) + dz * math.sin(a)
        b_z = dz * math.cos(a) - dx * math.sin(a)
        clump(b, x + b_x * s, y + dy * s, z + b_z * s, w * s, w * 0.78 * s, w * s, (BLOSSOM, "#ffdce6", "#ffb4cc")[(k + seed) % 3],
              dec="mosaic_petals", yaw=seed + k)


def bloom(b, x, y, z, w, hgt, d, seed=0, c=MAGENTA):
    """Bougainvillea fallen over the edge of something."""
    clump(b, x, y, z, w, hgt, d, c, dec="mosaic_petals", yaw=seed * 1.1)
    clump(b, x + w * 0.34, y - hgt * 0.24, z + d * 0.1, w * 0.62, hgt * 0.7, d * 0.8, (c, "#ff6aa0")[seed % 2],
          dec="mosaic_petals", yaw=seed + 2.0)
    clump(b, x - w * 0.36, y - hgt * 0.1, z, w * 0.5, hgt * 0.6, d * 0.8, LEAF, yaw=seed)


def saguaro(h: Half, u, z, y, hgt=9.0, seed=0):
    """A cactus with its arms up, all blocks: solid, and it looks it."""
    c = ("#3f9a4a", "#4aa84e", "#378a52")[seed % 3]
    tiled(hbox(h, u - 1.1, u + 1.1, y, y + hgt, z - 1.1, z + 1.1, c), "mosaic_cactus")
    side = 1 if seed % 2 else -1
    for s, at, up in ((side, 0.42, 0.34), (-side, 0.58, 0.26)):
        a0, a1 = sorted((u + s * 1.1, u + s * 3.4))
        hbox(h, a0, a1, y + hgt * at, y + hgt * at + 1.5, z - 0.75, z + 0.75, c)
        b0, b1 = sorted((u + s * 1.9, u + s * 3.4))
        tiled(hbox(h, b0, b1, y + hgt * at + 1.5, y + hgt * (at + up) + 1.5, z - 0.75, z + 0.75, c), "mosaic_cactus")
    hbox(h, u - 0.6, u + 0.6, y + hgt, y + hgt + 0.6, z - 0.6, z + 0.6, (MAGENTA, LEMON, ORANGE)[seed % 3])


def prickly(h: Half, u, z, y, s=1.0, seed=0):
    """Prickly pear: pads on pads, the fruit along their edges."""
    c = ("#5fae4a", "#4a9c50")[seed % 2]
    pads = ((0.0, 0.0, 3.0, 3.4), (-1.5, 3.0, 2.4, 2.8), (1.7, 2.8, 2.6, 3.0), (0.3, 5.4, 2.2, 2.4))
    for k, (du, dy, w, t) in enumerate(pads):
        tiled(hbox(h, u + (du - w / 2.0) * s, u + (du + w / 2.0) * s, y + dy * s, y + (dy + t) * s,
                   z - 0.45 * s + k * 0.12, z + 0.45 * s + k * 0.12, c), "mosaic_cactus")
        for f in ((-0.3, 0.32) if k in (1, 3) else (0.1,)):
            fu = u + (du + f * w) * s
            hbox(h, fu - 0.3 * s, fu + 0.3 * s, y + (dy + t) * s, y + (dy + t + 0.7) * s, z - 0.3 * s + k * 0.12,
                 z + 0.3 * s + k * 0.12, ("#d8285a", "#ff8a2a")[(k + seed) % 2])


def agave(b, x, z, y, s=1.0, c="#6ab89a", seed=0):
    """An agave: a rosette of stiff blades round a solid heart."""
    b.box([x, y + 0.9 * s, z], [1.5 * s, 1.8 * s, 1.5 * s], c)
    for k in range(7):
        a = k * math.tau / 7.0 + seed * 0.4
        r = (1.7 if k % 2 else 1.3) * s
        b.wedge([x + math.sin(a) * r, y + (1.2 if k % 2 else 1.7) * s, z + math.cos(a) * r], [0.7 * s, 2.2 * s, 2.6 * s], c,
                r=[-0.5, a + math.pi, 0.0], collide=False)


def lamp(b, x, z, y, hgt=10.5, c=TURQ, shadow=True):
    """One of the park's lamps: a tiled foot, an iron stem, a mushroom of a
    cap with the light under it."""
    shape(b, "mosaic_column", x, y + 1.5, z, 2.0, 3.0, 2.0, c, dec="mosaic_tile")
    b.cyl([x, y + hgt / 2.0, z], [0.62, hgt, 0.62], IRON, material="metal")
    ghost(b, x - 0.8, x + 0.8, y, y + 2.8, z - 0.8, z + 0.8)
    b.sphere([x, y + hgt - 0.5, z], [1.7, 1.9, 1.7], LAMP, material="neon", collide=False)
    shape(b, "mosaic_cap", x, y + hgt + 1.0, z, 4.4, 2.8, 4.4, c, dec="mosaic_tile", m="metal")
    if shadow:
        shade(b, x, z, y, 0.9, 11.0)


# ----------------------------------------------------------- the serpent
WL, WA, WH, WD = 18.0, 3.1, 4.0, 10.0       # as static/js/worlds/blackout_relay/mosaic.js draws it
QUARTER = WL / 4.0


def bench(b, run, at, start, n, back, y, decals, sgn=1, first=0, ends=(True, True)):
    """The serpent bench: ``n`` quarter waves of it from ``start`` along
    ``run`` ("x" or "z"), its middle line at ``at`` and its back towards
    ``back`` (+1/-1).  ``sgn`` is the way the run goes (a half's own side);
    ``first`` the quarter of the wave it starts on.  The curve is drawn; the
    seat and the back are stepped blocks behind it."""
    if run == "x":
        yaw, fwd = (0.0, 1) if back > 0 else (math.pi, -1)
    else:
        yaw, fwd = (math.pi / 2.0, -1) if back > 0 else (-math.pi / 2.0, 1)

    def put(s0, s1, d0, d1, y0, y1):
        a, c = sorted((sgn * s0, sgn * s1))
        e, f = sorted((at + back * d0, at + back * d1))
        if run == "x":
            ghost(b, a, c, y0, y1, e, f)
        else:
            ghost(b, e, f, y0, y1, a, c)

    for end, at_q in ((0, first), (n, first + n)):
        if not ends[end > 0]:
            continue
        # a post at either end of it, tiled like the rest
        d0 = WA * math.sin(at_q / 4.0 * 2.0 * math.pi)
        a = sgn * (start + end * QUARTER)
        e = at + back * (d0 - 0.2)
        w = [2.0, 4.5, 4.0] if run == "x" else [4.0, 4.5, 2.0]
        tiled(b.box([a, y + 2.25, e] if run == "x" else [e, y + 2.25, a], w, "#ffffff"), pick(decals, first + end + 1))
    for i in range(n):
        q = (first + i) % 4
        s = start + i * QUARTER
        mid = sgn * (s + QUARTER / 2.0)
        mesh = q if fwd == sgn else (1 - q) % 4
        x, z = (mid, at) if run == "x" else (at, mid)
        shape(b, "mosaic_bench%d" % mesh, x, y + WH / 2.0, z, QUARTER, WH, WD, "#ffffff", yaw=yaw,
              dec=pick(decals, first + i))
        for half in (0, 1):
            t0, t1 = (q + half * 0.5) / 4.0, (q + half * 0.5 + 0.5) / 4.0
            d0, d1 = (WA * math.sin(t * 2.0 * math.pi) for t in (t0, t1))
            s0 = s + half * QUARTER / 2.0
            # (each step's top a hair off its neighbours', so none share a plane)
            hair = ((i * 2 + half) % 5) * 0.012
            put(s0, s0 + QUARTER / 2.0, min(d0, d1) - 0.1, max(d0, d1) + 1.2, y, y + WH - 0.1 - hair)
            put(s0, s0 + QUARTER / 2.0, min(d0, d1) - 1.7, min(d0, d1) - 0.1, y, y + 1.55 - hair)


# ===================================================================== build
def build(b: kit.RelayArea) -> None:
    _shades[0] = 0
    b.relay("the Hall of a Hundred Columns", 66.0)
    b.intro = ["Parc del Drac -- the architect hated straight lines, and the dragons are awake.",
               "Muster in the Hall of a Hundred Columns; the flags stand in the dragons' open jaws, "
               "up the tongue at either end of the park.",
               "From the cistern under the hall a tunnel runs to each dragon's belly, and the stair "
               "in its neck comes up behind the flag. Or drop in through the blowhole."]
    b.extra.update({"accent": "#21c2b4", "weather": "pollen"})
    holes = [rect(-54, 54, -48, 48)]
    for h in halves(b):
        holes += _pond_rects(h)
    kit.ground(b, EARTH, soil=SOIL, holes=holes, material="")
    _cistern(b)
    _hall(b)
    _plaza(b)
    _theatre(b)
    _tower(b)
    _water_stair(b)
    _gate_court(b)
    for h in halves(b):
        _terraces(b, h)
        _viaducts(b, h)
        _tunnel(b, h)
        _kilns(b, h)
        _chimney_garden(b, h)
        _avenue(b, h)
        _lawns(b, h)
        _stair_street(b, h)
        _head(b, h)
        _paws(b, h)
        _haunch(b, h)
        _neck(b, h)
        _belly(b, h)
        _back(b, h)
        _tail(b, h)
        _high_viaduct(b, h)
        _bank(b, h)
        _bowl_garden(b, h)
        _lily_garden(b, h)
        _cactus_garden(b, h)
        _dovecote(b, h)
        _tile_street(b, h)
        _umbrellas(b, h)
        _promenade(b, h)
        _top_terrace(b, h)
    _edge(b)
    _backdrop(b)
    _life(b)
    _landmarks(b)


def _pond_rects(h: Half) -> List[Tuple[float, float, float, float]]:
    cx, cz, rx, rz = POND
    return kit.ellipse_rects(h.x(cx), cz, rx, rz, band=4.75, quant=1.0)


# =================================================================== terraces
def _terraces(b, h: Half) -> None:
    """The hill itself: blocks of it, round the places inside it."""
    top = EARTH
    # the first step, from the hall out to the dragon's neck
    voids = [h.r(0, 54, -48, 48), h.r(54, 262, *TUN), h.r(7.5, 15.5, 48, 70), h.r(*TRENCH),
             h.r(89, 97, 27, 29), h.r(*KILNS), h.r(113, 121, 40, 42), h.r(*PASSAGE), h.r(*LILY),
             h.r(0, 78, -62, -58)]
    for piece in carve(h.r(0, 262, -62, 70), voids):
        slab(b, piece, L1, L1, top, studs=True)
    for piece in carve(h.r(0, 62, 70, 72), [h.r(7.5, 15.5, 70, 72)]):
        slab(b, piece, L1, L1, top, studs=True)
    slab(b, h.r(62, 78, -60, -58), L1, L1, top, studs=True)
    slab(b, h.r(*LILY), 8.0, 8.0, STONE, studs=True)
    # the second, behind the wave; the third, behind the nests
    slab(b, h.r(0, 78, -156.4, -60), L2, L2, top, studs=True)
    slab(b, h.r(0, 58, -60, -58), L2, L2, top, studs=True)
    for u0, u1, ze in E2:
        slab(b, h.r(u0, u1, ze - BACK, -62), L1, L1, top, studs=True)
        slab(b, h.r(u0, u1, -156.4, ze - BACK), L2, L2, top, studs=True)
    slab(b, h.r(0, THEATRE_U, -214, -156.4), L3, L3 - L2, top, studs=True)
    for u0, u1, ze in E3:
        if ze - BACK > -156.4:
            slab(b, h.r(u0, u1, -214, ze - BACK), L3, L3 - L2, top, studs=True)
        else:
            slab(b, h.r(u0, u1, ze - BACK, -156.4), L2, L2, top, studs=True)
            slab(b, h.r(u0, u1, -214, ze - BACK), L3, L3 - L2, top, studs=True)
    slab(b, h.r(0, 298, -214, -156.4), L2, L2, SOIL)
    # the dragon's garden, north of its head; the bank down to the tail pond
    slab(b, h.r(262, 298, -62, -20), L1, L1, top, studs=True)
    for k in range(6):
        slab(b, h.r(208, 262, 70 + 3.4 * k, 73.4 + 3.4 * k), L1 - 2.0 * k, L1 - 2.0 * k,
             (LAWN, LAWN_DARK)[k % 2], studs=True, material="grass")


def _viaduct(b, h: Half, u0, u1, ze, y, wall, trim, frieze, gap=False, back=BACK, doors=(), curl=True) -> None:
    """One bay of a leaning viaduct: the deck, the curl of its underside, the
    rock at its back faced in dry stone, and the wavy parapet."""
    slab(b, h.r(u0, u1, ze - back, ze), y, 2.0, STONE, studs=True)
    hbox(h, u0, u1, y - 3.7, y - 2.0, ze - 1.4, ze, frieze, decal="mosaic_riser")
    xm, w = h.x((u0 + u1) / 2.0), u1 - u0
    depth = back + 1.6
    if curl:
        shape(b, "mosaic_curl", xm, y - 7.0, ze - depth / 2.0, w, 10.0, depth, wall, dec="mosaic_stone")
    else:
        # over the kilns' doors: beams instead of the curl
        for k in range(2):
            uu = u0 + w * (k + 0.5) / 2.0
            hbox(h, uu - 0.6, uu + 0.6, y - 2.9, y - 2.0, ze - back, ze - 1.4, WOOD)
    hskin(h, "z+", ze - back, u0, u1, y - 12.0, y - 5.0 if curl else y - 2.0, wall, "mosaic_stone",
          cell=12.0, tall=8.0, holes=doors)
    if gap:
        return
    n = max(1, int(round(w / 13.0)))
    hbox(h, u0, u1, y, y + 1.6, ze - 1.3, ze - 0.1, STONE_LIGHT)
    for i in range(n):
        shape(b, "mosaic_wave", h.x(u0 + w * (i + 0.5) / n), y + 2.3, ze - 0.7, w / n, 1.6, 1.2, trim, dec="mosaic_tile")


def _prop(b, h: Half, u, ze, y, c=STONE, dec="mosaic_stone", lean=3.2, tall=10.0) -> None:
    """One of the leaning columns: its foot out in the open, its head under
    the edge of the deck at ``y``."""
    x = h.x(u)
    top = y - 2.0
    shape(b, "mosaic_lean", x, top - tall / 2.0, ze + 0.2, lean * 2.0, tall, lean, c, yaw=math.pi / 2.0, dec=dec)
    ghost(b, x - 1.25, x + 1.25, top - tall, top - tall + 6.6, ze + 0.2, ze + 3.0)
    ghost(b, x - 1.25, x + 1.25, top - tall + 6.6, top, ze - 2.6, ze + 0.6)
    if y < L3:
        shade(b, x, ze + 2.4, top - tall, 2.6, 11.0, a=0.16)


def _viaducts(b, h: Half) -> None:
    """The three leaning colonnades, one along the edge of each step."""
    trims = (TURQ, LEMON, h.colour, ORANGE, COBALT)
    doors = [(a, c, -1.0, 9.0) for a, c in KILN_DOORS] + [(PASSAGE[0], PASSAGE[1], -1.0, 9.6)]
    for k, (u0, u1, ze) in enumerate(E1):
        # (the potters' arcade is deeper: the rock behind it is a straight wall)
        mine = [d for d in doors if d[0] < u1 and d[1] > u0]
        _viaduct(b, h, u0, u1, ze, L1, STONE, trims[k % 5], trims[(k + 2) % 5], gap=(u0 == STREET[0]), back=ze - 70.0,
                 doors=mine, curl=not (mine or 86 <= u0 < 146))
        if u0 != STREET[0]:
            _prop(b, h, {62: 62.9, 172: 174.6}.get(u0, u0), ze, L1)
    _prop(b, h, 206.4, 80.0, L1)
    for k, (u0, u1, ze) in enumerate(E2):
        if u0 >= 276:
            slab(b, h.r(u0, u1, ze - BACK, ze), L2, 2.0, STONE, studs=True)
            continue
        _viaduct(b, h, u0, u1, ze, L2, STONE_DARK, trims[(k + 2) % 5], ramp(h.team, k, len(E2)), gap=(u0 == STREET[0]))
        if u0 not in (78, STREET[0], 172):
            _prop(b, h, u0, ze, L2)
    for k, (u0, u1, ze) in enumerate(E3):
        _viaduct(b, h, u0, u1, ze, L3, STONE, trims[(k + 4) % 5], trims[(k + 1) % 5], gap=(u0 in (STREET[0], 262)))
        if u0 not in (62, STREET[0], 172, 262, 276):
            _prop(b, h, u0, ze, L3)
    # bougainvillea over the parapets, the big stone nests on them
    for u, z, y, seed in ((93, 88.4, L1, 0), (128, 84.4, L1, 1), (190, 82.4, L1, 2), (105, -71.4, L2, 1),
                          (143, -73.4, L2, 0), (203, -68.6, L2, 3), (96, -145.4, L3, 2), (134, -151.4, L3, 1),
                          (214, -145.4, L3, 0)):
        bloom(b, h.x(u), y + 1.3, z, 7.0, 3.6, 2.6, seed, (MAGENTA, "#ff7a2a", "#a848d8")[seed % 3])


# ===================================================================== cistern
def _cistern(b: kit.RelayArea) -> None:
    """The park's rain water, under the hall: a drowned forest of columns,
    lit through glass eyes in the floor above."""
    wall_c = "#2a9aa0"
    doors = [(30.5, 38.5, 0.0, 9.6)]
    for sx in (-1, 1):
        holed_wall(b, "z", sx * 53.0, 2.0, -48.0, 48.0, CIST - 1.0, L1, wall_c, holes=doors)
        arch(b, "z", sx * 53.0, 2.0, 30.5, 38.5, 0.0, 9.6, wall_c, dec="mosaic_tile")
        skin(b, "x-" if sx > 0 else "x+", sx * 52.0, -46.0, 46.0, WATER_Y, L1, GROUT,
             ["mosaic_wave", "mosaic_fish", "mosaic_wave", "mosaic_sun4", "mosaic_sea"], cell=11.5, tall=9.3,
             holes=[(29.5, 39.5, -9.0, 10.6)])
    holed_wall(b, "x", -47.0, 2.0, -52.0, 52.0, CIST - 1.0, L1, wall_c)
    holed_wall(b, "x", 47.0, 2.0, -52.0, 52.0, CIST - 1.0, L1, wall_c,
               holes=[(-15.5, -7.5, 0.0, 9.6), (7.5, 15.5, 0.0, 9.6)])
    skin(b, "z+", -46.0, -52.0, 52.0, WATER_Y, L1, GROUT, ["mosaic_fish", "mosaic_wave", "mosaic_sea", "mosaic_wave"],
         cell=11.5, tall=9.3)
    skin(b, "z-", 46.0, -52.0, 52.0, WATER_Y, L1, GROUT, ["mosaic_wave", "mosaic_sea", "mosaic_fish"], cell=11.5, tall=9.3,
         holes=[(-16.5, -6.5, -9.0, 10.4), (6.5, 16.5, -9.0, 10.4)])
    slab(b, rect(-52, 52, -46, 46), CIST, 1.0, "#1f7f8c", studs=True)
    kit.water_sheet(b, rect(-52, 52, -46, 46), WATER_Y, "#2fd0d8", alpha=0.5)
    lines = [r for r in ROWS if abs(r) < 46.0]
    blues = ("#8fe0da", "#6cc4e8", "#d8f0ea", "#58c8bc", "#9ad0f0")
    for i, x in enumerate(lines):
        for j, z in enumerate(lines):
            if abs(x) < 6.0 and abs(z) < 6.0:
                continue
            c = blues[(min(i, 7 - i) * 2 + j) % 5]
            for k in range(2):
                tiled(b.cyl([x, CIST + 4.0 + 8.0 * k, z], [3.3, 8.0, 3.3], c), "mosaic_tile")
            box(b, x - 1.7, x + 1.7, 8.0, L1, z - 1.7, z + 1.7, "#bfe6e0")
    for i, a in enumerate(lines):
        for c0, c1 in zip(lines, lines[1:]):
            if abs(c0 + c1) < 0.1 and abs(a) < 6.0:
                continue
            arch(b, "x", a, 1.6, c0 + 1.7, c1 - 1.7, 6.4, L1, "#a8dcd8", dec="mosaic_tile")
            arch(b, "z", a, 1.6, c0 + 1.7, c1 - 1.7, 6.4, L1, "#a8dcd8", dec="mosaic_tile")
    # the dais under the Eye, and the stepping tiles to it and to every stair
    for piece in kit.ellipse_rects(0.0, 0.0, 7.4, 7.4, 2.0):
        slab(b, piece, -5.7, -CIST - 5.7, "#e8f4ec", studs=True)
    paint(b, -4.0, 4.0, -4.0, 4.0, -5.7, "#ffffff", "mosaic_sun1", cell=8.0, d=0.08)
    pics = ("mosaic_fish", "mosaic_flower", "mosaic_lizard", "mosaic_sun4", "mosaic_wave", "mosaic_sun3")
    for k, (z0, z1) in enumerate(((8.4, 13.0), (14.2, 18.8), (19.9, 26.1), (-14.0, -8.6), (-21.4, -16.0), (-28.8, -23.4))):
        tiled(box(b, -2.9, 2.9, CIST, -6.25, z0, z1, "#ffffff"), pics[k])
    # glass eyes in the ceiling, the light coming down through them
    for x in (-34.5, -11.5, 11.5, 34.5):
        for z in (-34.5, -11.5, 11.5):
            b.cyl([x, L1 - 0.12, z], [4.2, 0.24, 4.2], OCULUS, material="neon", collide=False)
            b.cyl([x, (L1 + WATER_Y) / 2.0, z], [3.6, L1 - WATER_Y, 3.6], OCULUS, collide=False, alpha=0.10)
    for h in halves(b):
        for k, (a, c, z0, z1) in enumerate(((4.4, 9.6, 19.9, 26.1), (11.0, 16.2, 19.9, 26.1), (17.6, 22.8, 19.9, 26.1), (24.2, 29.4, 19.9, 26.1),
                                            (30.8, 35.9, 19.9, 26.1), (30.8, 35.9, 27.6, 32.8), (30.8, 35.9, 34.2, 38.4))):
            tiled(hbox(h, a, c, CIST, -6.25, z0, z1, "#ffffff"), pics[(k * 3 + 1) % 6])
        # up to the tunnel, and up to the grotto behind the waterfall
        hstairs(h, "x", 36.0, 52.0, 30.5, 38.5, CIST, 0.0, "#e8f4ec", CIST, riser="blue")
        hstairs(h, "z", 28.0, 46.0, 7.5, 15.5, CIST, 0.0, "#e8f4ec", CIST, riser="blue")
        hbox(h, 52.0, 54.0, -0.6, 0.0, 30.5, 38.5, "#e8f4ec")
        hbox(h, 7.5, 15.5, -0.6, 0.0, 46.0, 48.0, "#e8f4ec")
        notice(b, h.x(26.0), -1.0, -45.8, 11.0, 2.4, "z+", "NO DIVING  NO FISHING  NO STRAIGHT LINES")


# ======================================================================== hall
def _hall(b: kit.RelayArea) -> None:
    """The Hall of a Hundred Columns: ten rows of ten, less the four over the
    Eye; dished ceilings with a sun in each; a porch down each side behind a
    wavy screen, where the teams come in."""
    for piece in carve(rect(-HX, HX, -HX, HX), list(EYE)):
        slab(b, piece, HALL_Y, 2.0, PAVE, studs=True)
    paint(b, -57.5, 57.5, -57.5, 57.5, HALL_Y, (PAVE, "#f6cf90"), "mosaic_panot", cell=16.5, d=0.06,
          holes=[rect(-12.0, 12.0, -12.0, 12.0)], studs=True)
    suns = ("mosaic_sun1", "mosaic_sun2", "mosaic_sun4", "mosaic_sun3")
    for i, x in enumerate(ROWS):
        for j, z in enumerate(ROWS):
            if abs(x) < 6.0 and abs(z) < 6.0:
                continue
            team = "red" if x < 0 else "blue"
            shape(b, "mosaic_column", x, HALL_Y + 5.75, z, 4.7, 11.5, 4.7, PLASTER)
            ghost(b, x - 1.9, x + 1.9, HALL_Y, HALL_Y + 11.5, z - 1.9, z + 1.9)
            tiled(b.cyl([x, HALL_Y + 1.9, z], [4.8, 3.8, 4.8], "#ffffff"),
                  MIX[team] if (min(i, 9 - i) + j) % 3 == 0 else "mosaic_plate")
            if j == 9:
                # the front row's shadows reach in across the floor, the sun between them
                shade(b, x, z - 1.8, HALL_Y, 3.8, 21.0, a=0.17)
    for i in range(9):
        x = PITCH * (i - 4)
        box(b, x - 3.7, x + 3.7, HALL_Y, HALL_Y + 0.12, 35.0, 57.6, "#ffcf6a", collide=False, alpha=0.26)
    wells = [h.r(*WELL) for h in halves(b)]
    for i in range(9):
        for j in range(9):
            x, z = PITCH * (i - 4), PITCH * (j - 4)
            if i == 4 and j == 4:
                continue
            if any(w[0] - 4 < x < w[1] + 4 and w[2] < z < w[3] for w in wells):
                continue
            k = (min(i, 8 - i) + j * 2) % 4
            shape(b, "mosaic_dish", x, PLAZA - 3.3, z, PITCH, 2.4, PITCH, PLASTER, dec=suns[k])
            if (i % 2, j % 2) == (1, 1):
                # a lamp let down from the middle of the dish
                b.cyl([x, 26.1, z], [0.14, 3.4, 0.14], IRON, collide=False)
                shape(b, "mosaic_cap", x, 24.2, z, 3.0, 1.8, 3.0, (TURQ, ORANGE, LEMON, MAGENTA)[(i // 2 + j // 2) % 4],
                      dec="mosaic_tile")
                b.sphere([x, 23.3, z], [1.4, 1.4, 1.4], LAMP, material="neon", collide=False)
    # the roof is the plaza; its rim is a frieze of waves
    for piece in carve(rect(-60, 60, -60, 60), list(EYE) + wells):
        slab(b, piece, PLAZA, 2.0, PAVE, studs=True)
    for sx in (-1, 1):
        box(b, *sorted((sx * 55.5, sx * 58.5)), 25.4, 28.0, -58.5, 58.5, PLASTER)
        skin(b, "x+" if sx > 0 else "x-", sx * 58.5, -58.5, 58.5, 25.4, 28.0, GROUT,
             "mosaic_wave" if sx > 0 else "mosaic_ember", cell=6.5)
        skin(b, "x+" if sx > 0 else "x-", sx * 60.0, -60.0, 60.0, 28.0, 29.9, RAMPS["blue" if sx > 0 else "red"][1:], "mosaic_riser", cell=13.3, d=0.1)
    box(b, -55.5, 55.5, 25.4, 28.0, 55.5, 58.5, PLASTER)
    box(b, -55.5, 55.5, 24.0, 28.0, -58.5, -55.5, PLASTER)
    for h in halves(b):
        hskin(h, "z+", 58.5, 0.0, 58.5, 25.4, 28.0, GROUT, WAVES[h.team], cell=6.5)
        hskin(h, "z+", 60.0, 0.0, 60.0, 28.0, 29.9, RAMPS[h.team][1:], "mosaic_riser", cell=12.0, d=0.1)
        # (drips of tile under the rim, like a wet edge)
        for k in range(5):
            shape(b, "mosaic_drip", h.x(5.8 + 11.7 * k), 24.5, 57.6, 11.7, 1.9, 0.5, (TURQ, LEMON, ORANGE, COBALT)[k % 4],
                  dec="mosaic_tile")
        _porch(b, h)
        # up to the plaza
        hstairs(h, "x", 34.0, 8.0, WELL[2], WELL[3], HALL_Y, PLAZA, STONE_LIGHT, HALL_Y, riser=h.team)
        for u, c, kind, seed in ((5.75, ORANGE, "bloom", 2), (28.75, COBALT, "bloom", 1), (51.75, TURQ, "orange", 3)):
            tub(b, h.x(u), 64.2, L1, 3.6, c, kind, seed)
    # the rock at the back of the hall, in tile
    skin(b, "z+", -58.0, -57.5, 57.5, HALL_Y, 25.0, GROUT,
         ["mosaic_plate", "mosaic_fish", "mosaic_plate", "mosaic_lizard", "mosaic_plate", "mosaic_flower"], cell=5.5)
    for h in halves(b):
        notice(b, h.x(33.6), HALL_Y + 5.4, -57.8, 9.0, 3.0, "z+", "COLUMNS IN THIS HALL: 96. THE OTHER FOUR ARE UPSTAIRS.")
    # (one step down to the terrace in front)
    box(b, -HX, HX, L1, 13.0, HX, 61.0, STONE_LIGHT, studs=True)


def _porch(b, h: Half) -> None:
    for z0, z1 in ((-58.0, -51.75), (-51.75, -40.25), (-40.25, -28.75), (-17.25, -5.75), (5.75, 17.25), (28.75, 40.25),
                   (40.25, 51.75), (51.75, 58.0)):
        hbox(h, 39.4, 41.1, HALL_Y, HALL_Y + 7.0, z0, z1, PLASTER)
        for facing, at in (("out", 41.1), ("in", 39.4)):
            hskin(h, facing, at, z0, z1, HALL_Y, HALL_Y + 7.0, GROUT, MIX[h.team] if facing == "out" else "mosaic_plate",
                  cell=5.8, tall=7.0)
        shape(b, "mosaic_wave", h.x(40.25), HALL_Y + 8.3, (z0 + z1) / 2.0, z1 - z0, 2.6, 1.7, GROUT,
              yaw=math.pi / 2.0, dec="mosaic_plate")
    for z in (-46.0, -34.5, -23.0, -11.5, 11.5, 23.0, 34.5, 46.0):
        b.muster(h.team, h.x(46.0), HALL_Y, z, h.yaw_out, size=6.5)
    # a tile sun stood in the middle of it, so that nobody shoots from one
    # dragon's mouth into the other's through the hall
    hbox(h, 45.2, 46.8, HALL_Y, HALL_Y + 10.8, -4.2, 4.2, PLASTER)
    for facing, at, sun in (("out", 46.8, ("mosaic_sun1", "mosaic_sun4")[h.team == "blue"]), ("in", 45.2, "mosaic_sun2")):
        hskin(h, facing, at, -4.2, 4.2, HALL_Y + 2.4, HALL_Y + 10.8, GROUT, sun, cell=8.4, tall=8.4)
        hskin(h, facing, at, -4.2, 4.2, HALL_Y, HALL_Y + 2.4, SKIN[h.team], "mosaic_tile", cell=4.2, tall=2.4)
    shape(b, "mosaic_wave", h.x(46.0), HALL_Y + 11.3, 0.0, 8.4, 1.0, 1.6, h.colour, yaw=math.pi / 2.0, dec="mosaic_tile")
    # two steps down to the avenue, the whole width of the porch
    hbox(h, HX, 61.0, L1, 13.0, -46.0, 46.0, STONE_LIGHT, studs=True)
    hskin(h, "out", 61.0, -46.0, 46.0, L1, 13.0, RAMPS[h.team][1:7], "mosaic_riser", cell=11.5, tall=1.0)
    hskin(h, "out", 58.0, -46.0, 46.0, 13.0, 14.0, RAMPS[h.team][2:8], "mosaic_riser", cell=11.5, tall=1.0)
    # each side's dragon over its own way out
    notice(b, h.x(58.66), 27.7, 0.0, 16.0, 3.2, h.outward, "%s IS AWAKE" % NAME[h.team], h.dark, "#fff4de", collide=False)


# ======================================================================= plaza
SERP = ("mosaic_sea", "mosaic_candy", "mosaic_fire", "mosaic_leaf", "mosaic_candy")


def _plaza(b: kit.RelayArea) -> None:
    """The plaza on the hall's roof: the serpent bench round its rim, the
    Eye in the middle, the bandstand over the sea, the dancers behind."""
    # a carpet of swirls round the Eye, runners out of it to every side
    ring = rect(-22.0, 22.0, -22.0, 22.0)
    paint(b, *ring, PLAZA, "#ffffff", ("mosaic_sun2", "mosaic_flower"), cell=11.0, d=0.07, holes=[rect(-12.0, 12.0, -12.0, 12.0)])
    paint(b, -5.0, 5.0, -58.0, -22.0, PLAZA, "#ffffff", "mosaic_plate", cell=10.0, d=0.07)
    for x0, x1 in ((-50.0, -22.0), (22.0, 50.0)):
        paint(b, x0, x1, 4.5, 50.0, PLAZA, EARTH, "mosaic_raked", cell=15.0, d=0.05, studs=True)
        paint(b, x0, x1, -41.4, -4.5, PLAZA, EARTH, "mosaic_raked", cell=14.0, d=0.05, studs=True)
    for h in halves(b):
        hpaint(h, 22.0, 58.0, -4.5, 4.5, PLAZA, "#ffffff", WAVES[h.team], cell=9.0, d=0.07)
        # the bench along the west (east) rim, a gap in the middle to go over
        bench(b, "z", h.x(54.4), -54.0, 10, h.sx, PLAZA, SERP)
        bench(b, "z", h.x(54.4), 9.0, 10, h.sx, PLAZA, SERP, first=2, ends=(True, False))
        # and along the front, over the sea
        bench(b, "x", 54.4, 4.5, 11, 1, PLAZA, SERP, sgn=h.sx, first=1)
        # the stairwell's rail
        hbox(h, 8.0, 31.0, PLAZA, PLAZA + 2.4, WELL[3], WELL[3] + 1.0, PLASTER)
        hbox(h, 8.0, 31.0, PLAZA, PLAZA + 2.4, WELL[2] - 1.0, WELL[2], PLASTER)
        hbox(h, 30.0, 31.0, PLAZA, PLAZA + 2.4, WELL[2], WELL[3], PLASTER)
        hskin(h, "z+", WELL[3] + 1.0, 8.0, 31.0, PLAZA, PLAZA + 2.4, GROUT, MIX[h.team], cell=5.8, tall=2.4)
        # the last two of the hundred columns on this side, and what they are for
        for sz in (-1, 1):
            u, z = 18.5, sz * 18.5
            shape(b, "mosaic_column", h.x(u), PLAZA + 6.5, z, 4.7, 13.0, 4.7, PLASTER)
            hghost(h, u - 1.9, u + 1.9, PLAZA, PLAZA + 13.0, z - 1.9, z + 1.9)
            tiled(h.cyl(u, PLAZA + 1.9, z, 4.8, 3.8, 4.8, "#ffffff"), MIX[h.team])
            shade(b, h.x(u), z - 1.8, PLAZA, 3.6, 20.0, a=0.16)
        notice(b, h.x(18.5), PLAZA + 5.4, 20.6, 4.2, 1.8, "z+", "HOLDING UP THE SKY")
        _kiosk(b, h, 37.0, 32.0, ("XURROS", "ORXATA")[h.team == "blue"], (VERMILION, TURQ)[h.team == "blue"])
        for u, z, seed, kind in ((26.0, 47.0, 0, "orange"), (45.0, 12.0, 1, "orange"), (44.0, -14.0, 2, "bloom"),
                                 (45.0, -30.0, 3, "orange"), (37.0, -56.0, 4, "bloom"), (47.0, -57.0, 5, "orange")):
            tub(b, h.x(u), z, PLAZA, 4.0, (COBALT, ORANGE, TURQ)[seed % 3], kind, seed)
        for u, z in ((46.0, 46.0), (46.0, -46.0), (12.0, 48.0)):
            lamp(b, h.x(u), z, PLAZA, 11.0, (h.colour, LEMON)[u < 20])
    # down to the second step at the back
    stairs(b, "z", -72.0, -60.0, -40.0, 40.0, L2, PLAZA, STONE_LIGHT, L2)
    # the Eye: a well through plaza and hall to the water
    for y in (PLAZA, HALL_Y):
        for x0, x1, z0, z1 in ((-12.0, -10.0, -6.5, -2.6), (-12.0, -10.0, 2.6, 6.5), (10.0, 12.0, -6.5, -2.6), (10.0, 12.0, 2.6, 6.5),
                               (-10.0, -6.5, -8.5, -6.5), (6.5, 10.0, -8.5, -6.5), (-10.0, -6.5, 6.5, 8.5), (6.5, 10.0, 6.5, 8.5),
                               (-6.5, 6.5, -12.0, -10.0), (-6.5, 6.5, 10.0, 12.0)):
            tiled(box(b, x0, x1, y, y + 2.0, z0, z1, GROUT), "mosaic_candy")
    _bandstand(b, 0.0, 34.0, PLAZA)


def _kiosk(b, h: Half, u, z, word, c) -> None:
    """A kiosk under a mushroom: a counter all round and somebody's supper."""
    y = PLAZA
    tiled(hbox(h, u - 4.0, u + 4.0, y, y + 3.4, z - 4.0, z + 4.0, "#ffffff"), "mosaic_plate")
    hbox(h, u - 4.6, u + 4.6, y + 3.4, y + 3.9, z - 4.6, z + 4.6, c, studs=True)
    hbox(h, u - 2.4, u + 2.4, y + 3.9, y + 9.0, z - 2.4, z + 2.4, PLASTER)
    shape(b, "mosaic_cap", h.x(u), y + 12.6, z, 14.0, 8.0, 14.0, c, dec="mosaic_tile", m="metal")
    hghost(h, u - 4.6, u + 4.6, y + 10.6, y + 14.4, z - 4.6, z + 4.6)
    for facing, dx, dz in (("z+", 0.0, 2.4), ("z-", 0.0, -2.4)):
        notice(b, h.x(u) + dx, y + 7.6, z + dz, 4.6, 1.8, facing, word, "#fff4de", "#a81e2a", d=0.16)
    for k, (du, dz) in enumerate(((3.2, 3.2), (-3.2, 3.2), (3.2, -3.2), (-3.2, -3.2))):
        h.cyl(u + du, y + 4.5, z + dz, 1.3, 1.2, 1.3, (LEMON, "#fff8ea", ORANGE, "#fff8ea")[k])


def _bandstand(b, x, z, y) -> None:
    for piece in kit.ellipse_rects(x, z, 11.0, 11.0, 2.5):
        slab(b, piece, y + 1.4, 1.4, STONE_LIGHT, studs=True)
    paint(b, x - 5.0, x + 5.0, z - 5.0, z + 5.0, y + 1.4, "#ffffff", "mosaic_sun1", cell=10.0, d=0.06)
    for k in range(8):
        a = (k + 0.5) * math.pi / 4.0
        px, pz = x + math.sin(a) * 9.2, z + math.cos(a) * 9.2
        shape(b, "mosaic_column", px, y + 1.4 + 5.2, pz, 1.5, 10.4, 1.5, (TURQ, LEMON, ORANGE, COBALT)[k % 4], dec="mosaic_tile")
        ghost(b, px - 0.6, px + 0.6, y + 1.4, y + 11.8, pz - 0.6, pz + 0.6)
    shape(b, "mosaic_cap", x, y + 16.4, z, 27.0, 11.0, 27.0, TURQ, dec="mosaic_tile", m="metal")
    ghost(b, x - 9.6, x + 9.6, y + 11.8, y + 16.0, z - 9.6, z + 9.6)
    b.sphere([x, y + 22.4, z], [2.2, 2.2, 2.2], LEMON, collide=False, material="metal")
    for k in range(12):
        a = k * math.tau / 12.0
        shape(b, "mosaic_drip", x + math.sin(a) * 9.7, y + 11.4, z + math.cos(a) * 9.7, 5.2, 1.6, 0.4, "#ffffff",
              yaw=a, dec="mosaic_icing")


# ===================================================================== theatre
STRIPS = (0.0, 10.0, 20.0, 29.0, 37.0, 44.0, 50.0, 56.0, 62.0)


def _seat(u: float, k: int) -> float:
    """The front edge of the theatre's ``k``-th row at ``u`` from the middle."""
    return -114.0 - 4.5 * (k - 1) + 26.0 * (u / THEATRE_U) ** 2


def _theatre(b: kit.RelayArea) -> None:
    """The theatre behind the plaza: rows of seats in a horseshoe climbing
    to the top of the park, and the round stage the castellers build on."""
    rows = (STONE_LIGHT, "#f6cf90")
    for h in halves(b):
        for a, c in zip(STRIPS, STRIPS[1:]):
            um = (a + c) / 2.0
            for k in range(1, 9):
                z1 = _seat(um, k)
                z0 = _seat(um, k + 1) if k < 8 else -156.4
                top = L2 + 1.5 * k
                hbox(h, a, c, L2, top, z0, z1, rows[k % 2] if k < 8 else EARTH, studs=True)
                hskin(h, "z+", z1, a, c, top - 1.5, top, ramp(h.team, k - 1, 8), "mosaic_riser", cell=12.0, tall=1.5, d=0.1)
                if c == THEATRE_U:
                    hskin(h, "out", THEATRE_U, max(z0, -146.0), z1, L2, top - 0.06, STONE, "mosaic_stone", cell=9.0, tall=7.0)
        # the wings: an arch each side the players come on through
        for u in (45.0, 57.0):
            tiled(hbox(h, u - 1.6, u + 1.6, L2, L2 + 11.0, -77.6, -74.4, PLASTER), "mosaic_candy")
        shape(b, "mosaic_arch", h.x(51.0), L2 + 7.5, -76.0, 12.0, 7.0, 3.0, PLASTER, dec="mosaic_plate")
        hbox(h, 43.4, 58.6, L2 + 11.0, L2 + 12.6, -77.8, -74.2, TURQ, studs=True)
        notice(b, h.x(51.0), L2 + 14.0, -76.5, 15.0, 2.8, "z+",
               ("TODAY: A HUMAN TOWER", "TOMORROW: A TALLER ONE")[h.team == "blue"], "#fff4de", "#a81e2a", collide=True, d=0.5)
        for z in (-86.0, -104.0):
            lamp(b, h.x(36.0 if z > -90 else 28.0), z, L2, 10.0, ORANGE)
    for piece in kit.ellipse_rects(0.0, -92.0, 10.0, 10.0, 2.5):
        slab(b, piece, L2 + 1.2, 1.2, "#e8c88e", studs=True)
    paint(b, -5.5, 5.5, -97.5, -86.5, L2 + 1.2, "#ffffff", "mosaic_sun4", cell=11.0, d=0.06)


# ======================================================================= tower
def _tower(b: kit.RelayArea) -> None:
    """The unfinished tower: the architect's workshop in its foot, a stair up
    either side of it to a deck over the whole park, and the spire he has not
    decided about, in its scaffolding, with him asleep on it."""
    y0, y1 = L3, 54.0
    room_walls(b, rect(-12, 12, -199, -175), 3.0, y0, y1 - 1.6, "#f0cd96",
               doors={"z+": [(-5.0, 5.0, y0 + 10.0)], "z-": [(-5.0, 5.0, y0 + 10.0)]})
    slab(b, rect(-12, 12, -199, -175), y1, 1.6, STONE_LIGHT, studs=True)
    for zz, facing in ((-176.5, "z+"), (-197.5, "z-")):
        shape(b, "mosaic_arch", 0.0, y0 + 5.0, zz, 10.0, 10.0, 3.0, "#f0cd96", dec="mosaic_biscuit")
    skin(b, "z+", -175.0, -12.0, 12.0, y0, y1, "#f0cd96", "mosaic_biscuit", cell=6.0, holes=[(-5.0, 5.0, y0 - 1.0, y0 + 10.0)],
         relief=0.5, over=47.0)
    for h in halves(b):
        hstairs(h, "z", -173.0, -199.0, 12.0, 18.5, y0, 50.0, STONE_LIGHT, y0, riser=h.team)
        hskin(h, "out", 18.5, -199.0, -173.0, y0, y0 + 3.0, STONE, "mosaic_biscuit", cell=9.0, tall=3.0)
        hskin(h, "out", 18.5, -199.0, -186.0, y0 + 3.0, y0 + 9.0, STONE, "mosaic_biscuit", cell=6.5, tall=6.0)
        # the back landing on its piers, the last steps in to the deck
        hbox(h, 0.0, 18.5, 48.0, 50.0, -206.0, -199.0, STONE_LIGHT, studs=True)
        hbox(h, 15.8, 18.5, y0, 48.0, -206.0, -199.0, "#f0cd96")
        hstairs(h, "x", 12.0, 5.0, -206.0, -199.0, 50.0, y1, STONE_LIGHT, 50.0, riser=h.team)
        hbox(h, 0.0, 5.0, 50.0, y1, -206.0, -199.0, STONE_LIGHT, studs=True)
        hbox(h, 0.0, 18.5, 50.0, 57.0, -207.2, -206.0, PLASTER)
        # parapets round the deck; a twisted pinnacle at each corner
        hbox(h, 5.0, 12.0, y1, y1 + 2.6, -199.0, -197.8, PLASTER)
        hbox(h, 10.8, 12.0, y1, y1 + 2.6, -197.8, -176.2, PLASTER)
        hbox(h, 0.0, 12.0, y1, y1 + 2.6, -176.2, -175.0, PLASTER)
        for k in range(4):
            shape(b, "mosaic_wave", h.x(1.5 + 3.0 * k), y1 + 3.2, -175.6, 3.0, 1.3, 1.1, (LEMON, TURQ)[k % 2], dec="mosaic_tile")
        for z, c in ((-177.8, (VERMILION, COBALT)[h.team == "blue"]), (-195.8, LEMON)):
            shape(b, "mosaic_chimney", h.x(9.2), y1 + 8.0, z, 3.8, 16.0, 3.8, c, dec="mosaic_tile", m="metal")
            hghost(h, 7.8, 10.6, y1, y1 + 12.0, z - 1.4, z + 1.4)
        # the scaffolding
        for z in (-179.6, -194.4):
            hbox(h, 6.3, 6.9, y1, 92.0, z - 0.3, z + 0.3, WOOD)
        for yy in (68.0, 80.0):
            hbox(h, 6.0, 8.2, yy, yy + 0.4, -196.0, -178.0, WOOD)
            hbox(h, 0.0, 6.0, yy, yy + 0.4, -180.2, -178.0, WOOD)
            hbox(h, 0.0, 6.0, yy, yy + 0.4, -196.0, -193.8, WOOD)
        rod(b, [h.x(6.6), 54.0, -179.6], [h.x(6.6), 68.0, -194.4], 0.35, WOOD_DARK)
        rod(b, [h.x(6.6), 80.0, -179.6], [h.x(6.6), 68.0, -194.4], 0.35, WOOD_DARK)
        # in the workshop: his drawings on the walls, a table, a stool
        for z in (-182.0, -191.0):
            board(b, h.x(9.0), y0 + 8.0, z, 6.4, 6.4, h.inward, "#ffffff", "mosaic_plan", d=0.14)
        hbox(h, 5.4, 9.0, y0, y0 + 3.2, -190.0, -184.0, WOOD, studs=True)
        tiled(hbox(h, 6.6, 8.6, y0 + 3.2, y0 + 5.0, -186.0, -184.6, PLASTER), "mosaic_candy")
        tiled(hbox(h, 6.8, 8.4, y0 + 3.2, y0 + 6.4, -189.4, -188.0, PLASTER), "mosaic_biscuit")
    ghost(b, -4.6, 4.6, y1, 68.0, -191.6, -182.4)
    shape(b, "mosaic_chimney", 0.0, 77.0, -187.0, 11.6, 46.0, 11.6, "#f0cd96", dec="mosaic_biscuit")
    b.sphere([0.0, y1 - 2.4, -187.0], [1.8, 1.8, 1.8], LAMP, material="neon", collide=False)
    b.cyl([0.0, y1 - 1.9, -187.0], [0.2, 0.8, 0.2], IRON, collide=False)
    post(b, 0.0, -168.0, L3, "TO BE FINISHED SHORTLY (1911)", 10.0, 3.0, "z+", up=2.4)


# ================================================================= water stair
def _water_stair(b: kit.RelayArea) -> None:
    """South of the hall the hill drops to the gate in a double stair, a
    cascade down the middle of it, two grottoes behind the falling water."""
    for z0, z1, y in ((72.0, 78.0, 9.6), (78.0, 84.0, 6.6), (84.0, 90.0, 3.6)):
        tiled(box(b, -6.0, 6.0, 0.0, y, z0, z1, GROUT), "mosaic_sea")
        for sx in (-1, 1):
            tiled(box(b, *sorted((sx * 6.0, sx * 7.2)), 0.0, y + 1.3, z0, z1, GROUT), "mosaic_candy")
    # the basin at the foot
    for x0, x1, z0, z1 in ((-10.0, 10.0, 103.0, 104.4), (-10.0, -8.6, 90.0, 103.0), (8.6, 10.0, 90.0, 103.0)):
        tiled(box(b, x0, x1, 0.0, 1.9, z0, z1, GROUT), "mosaic_plate")
    paint(b, -8.6, 8.6, 90.0, 103.0, 0.0, "#ffffff", ("mosaic_fish", "mosaic_wave"), cell=6.5, d=0.08)
    kit.water_sheet(b, rect(-8.6, 8.6, 90.0, 103.0), 1.3, WATER, alpha=0.45)
    # over the grottoes: the balustrade between the two stairs
    box(b, -17.0, 17.0, L1, L1 + 1.6, 70.4, 71.6, STONE_LIGHT)
    for k in range(6):
        shape(b, "mosaic_wave", -14.2 + 5.68 * k, L1 + 2.3, 71.0, 5.68, 1.6, 1.1, (TURQ, LEMON, ORANGE)[k % 3], dec="mosaic_tile")
    for h in halves(b):
        slab(b, h.r(7.5, 15.5, 48.0, 72.0), L1, 2.0, STONE, studs=True)
        arch(b, "x", 71.0, 2.0, *h.xs(7.5, 15.5), 0.0, 10.0, STONE, dec="mosaic_stone")
        for facing, at in (("out", 7.5), ("in", 15.5)):
            hskin(h, facing, at, 48.0, 70.0, 0.0, 10.0, GROUT, ("mosaic_wave", "mosaic_sea"), cell=7.4, tall=5.0)
        hbox(h, 8.4, 14.6, 9.75, 10.0, 52.0, 52.8, OCULUS, collide=False, material="neon")
        hbox(h, 8.4, 14.6, 9.75, 10.0, 62.0, 62.8, OCULUS, collide=False, material="neon")
        hstairs(h, "z", 100.0, 72.0, 18.0, 32.0, 0.0, L1, STONE_LIGHT, 0.0, riser=h.team)
        for u in (17.0, 32.0):
            for k in range(5):
                za = 100.0 - 5.6 * k
                tiled(hbox(h, u, u + 1.0, 0.0, 12.0 * (k + 1) / 5.0 + 1.6, za - 5.6, za, GROUT), "mosaic_candy")
        hskin(h, "z+", 72.0, 33.0, 62.0, 0.0, L1, STONE, "mosaic_stone", cell=9.0, tall=6.0)
        hskin(h, "z+", 72.0, 0.0, 7.5, 0.0, L1, STONE, "mosaic_stone", cell=7.5, tall=6.0)
        hbox(h, 33.0, 62.0, L1, L1 + 1.6, 70.7, 71.9, STONE_LIGHT)
        for k in range(5):
            shape(b, "mosaic_wave", h.x(35.9 + 5.8 * k), L1 + 2.3, 71.3, 5.8, 1.6, 1.1, (TURQ, LEMON, h.colour)[k % 3], dec="mosaic_tile")
        bloom(b, h.x(40.0), L1 + 1.2, 72.6, 8.0, 4.4, 2.6, 0)
        bloom(b, h.x(55.0), L1 + 1.4, 72.4, 6.0, 3.6, 2.4, 1, "#ff7a2a")
        for u in (38.0, 52.0):
            palm(b, h.x(u), 80.0, 0.0, 15.0, int(u), shadow=7.5)
        cover(b, h.r(35.0, 60.0, 74.0, 86.0), 0.0, 1.0, LAWN, studs=True, material="grass")
        hbox(h, 34.0, 61.0, 0.0, 1.5, 86.0, 87.0, GROUT)
        for u, z, s in ((44.0, 78.0, 0), (57.0, 82.0, 1), (47.0, 83.5, 2)):
            clump(b, h.x(u), 2.4, z, 4.6, 3.6, 4.6, (LEAF_LIGHT, MAGENTA, VIOLET)[s], ("mosaic_leafy", "mosaic_petals")[s > 0], yaw=s)


def _gate_court(b: kit.RelayArea) -> None:
    """The court inside the gate: a giant's dance floor of tile, and the two
    lodges, which are gingerbread in every way but one."""
    paint(b, -20.0, 20.0, 118.0, 158.0, 0.0, "#ffffff", ("mosaic_plate", "mosaic_sun3", "mosaic_plate", "mosaic_sun1"), cell=10.0, d=0.08)
    for h in halves(b):
        hpaint(h, 20.0, 30.0, 118.0, 158.0, 0.0, (PAVE, "#f6cf90"), "mosaic_panot", cell=10.0, d=0.06, studs=True)
        hpaint(h, 0.0, 30.0, 158.0, 198.0, 0.0, ("#f6cf90", PAVE), "mosaic_panot", cell=10.0, d=0.06, studs=True)
        hpaint(h, 0.0, 30.0, 104.6, 118.0, 0.0, ("#f6cf90", PAVE), "mosaic_panot", cell=10.0, d=0.06, studs=True)
        _lodge(b, h)
        # raised beds along the sides, hedged in tile
        for z0, z1 in ((106.0, 130.0), (140.0, 156.0)):
            cover(b, h.r(36.0, 60.0, z0, z1), 0.0, 1.4, LAWN, studs=True, material="grass")
            c = TURQ if z0 < 120 else ORANGE
            tiled(hbox(h, 34.8, 36.0, 0.0, 2.0, z0, z1, c), "mosaic_riser")
            for zz in (z0 - 1.2, z1):
                tiled(hbox(h, 34.8, 60.0, 0.0, 2.0, zz, zz + 1.2, c), "mosaic_riser")
        for u, z, s in ((42.0, 112.0, 1), (52.0, 124.0, 2), (44.0, 148.0, 3), (55.0, 150.0, 4)):
            if s % 2:
                orange_tree(b, h.x(u), z, 1.4, 1.15, s)
                shade(b, h.x(u), z, 1.4, 5.4, 5.6)
            else:
                palm(b, h.x(u), z, 1.4, 15.0 + s, s, shadow=9.0)
        for u, z, s in ((40.0, 122.0, 0), (56.0, 110.0, 1), (38.5, 144.0, 2), (50.0, 144.0, 1)):
            clump(b, h.x(u), 2.6, z, 5.0, 3.4, 5.0, (MAGENTA, LEAF_LIGHT, VIOLET)[s], ("mosaic_petals", "mosaic_leafy")[s == 1], yaw=s)
        for z in (110.0, 136.0, 160.0):
            lamp(b, h.x(27.0), z, 0.0, 11.0, (h.colour, TURQ, LEMON)[int(z) % 3])
        # the gate: a leaning pier each side, the iron leaves shut between
        shape(b, "mosaic_lean", h.x(17.5), 8.0, 200.0, 9.0, 16.0, 4.6, STONE, yaw=0.0 if h.sx > 0 else math.pi, dec="mosaic_stone")
        hghost(h, 14.6, 20.4, 0.0, 16.0, 198.2, 201.8)
        for k in range(2):
            board(b, h.x(3.7 + 7.4 * k), 5.6, 200.0, 7.2, 11.2, "z+", "#ffffff", "mosaic_iron", d=0.3, alpha=-1)
            board(b, h.x(3.7 + 7.4 * k), 5.6, 200.0, 7.2, 11.2, "z-", "#ffffff", "mosaic_iron", d=0.3, alpha=-1)
        hghost(h, 0.0, 14.6, 0.0, 22.0, 199.6, 200.4)
        hbox(h, 20.4, 62.0, 0.0, 9.0, 199.0, 201.0, STONE)
        hskin(h, "z-", 199.0, 20.4, 62.0, 0.0, 9.0, STONE, "mosaic_stone", cell=8.4, tall=9.0)
        for k in range(7):
            shape(b, "mosaic_wave", h.x(23.4 + 5.94 * k), 9.8, 200.0, 5.94, 1.6, 2.2, (LEMON, TURQ, h.colour)[k % 3], dec="mosaic_tile")
        for u in (30.0, 46.0, 58.0):
            bloom(b, h.x(u), 9.4, 198.6, 6.4, 4.0, 2.4, int(u) % 3)
        for k, bill in enumerate(("mosaic_billfesta", "mosaic_billlost")):
            board(b, h.x(48.0 + 5.0 * k), 5.4, 198.84, 4.0, 4.0, "z-", "#ffffff", bill, d=0.12)
    # its name over it, on a curl of iron
    for k in range(9):
        a = math.pi * (k + 0.5) / 9.0
        rod(b, [-17.5 * math.cos(a - math.pi / 18), 15.4 + 6.0 * math.sin(a - math.pi / 18), 200.0],
            [-17.5 * math.cos(a + math.pi / 18), 15.4 + 6.0 * math.sin(a + math.pi / 18), 200.0], 0.7, IRON, material="metal")
    box(b, -15.4, 15.4, 16.1, 16.7, 199.7, 200.3, IRON, material="metal")
    box(b, -0.3, 0.3, 16.7, 21.2, 199.8, 200.2, IRON, material="metal")
    for facing, z, way in (("z-", 199.8, -1), ("z+", 200.2, 1)):
        for k, (word, w) in enumerate((("PARC", 9.0), ("DEL", 6.4), ("DRAC", 9.0))):
            notice(b, way * (k - 1) * 9.4, 18.3 + (1.0 if k == 1 else 0.0), z, w, 3.2, facing, word, "#fff4de", "#1560c4", d=0.4, collide=False)


def _lodge(b, h: Half) -> None:
    """A gatehouse of biscuit and icing: a door each way, a counter, and a
    spire with a snail on it."""
    u0, u1, z0, z1 = 33.0, 57.0, 163.0, 187.0
    um, zm, y1 = 45.0, 175.0, 13.0
    b_ = "#dc9a50"
    room_walls(b, h.r(u0, u1, z0, z1), 2.0, 0.0, y1, b_,
               doors={"z-": [(*h.xs(41.0, 49.0), 9.0)], "z+": [(*h.xs(41.0, 49.0), 9.0)], h.inward: [(171.0, 179.0, 9.0)]})
    slab(b, h.r(u0 - 1.0, u1 + 1.0, z0 - 1.0, z1 + 1.0), y1 + 1.4, 1.4, "#fff8ee", studs=True)
    door = [(41.0, 49.0, -1.0, 9.0)]
    hskin(h, "z-", z0, u0, u1, 0.0, y1, GROUT, "mosaic_biscuit", cell=8.0, tall=6.5, holes=door)
    hskin(h, "z+", z1, u0, u1, 0.0, y1, GROUT, "mosaic_biscuit", cell=8.0, tall=6.5, holes=door)
    hskin(h, "in", u0, z0, z1, 0.0, y1, GROUT, "mosaic_biscuit", cell=8.0, tall=6.5, holes=[(171.0, 179.0, -1.0, 9.0)])
    hskin(h, "out", u1, z0, z1, 0.0, y1, GROUT, "mosaic_biscuit", cell=8.0, tall=6.5)
    for z in (z0 + 1.0, z1 - 1.0):
        arch(b, "x", z, 2.0, *h.xs(41.0, 49.0), 0.0, 9.0, "#fff8ee", dec="mosaic_icing")
    arch(b, "z", h.x(u0 + 1.0), 2.0, 171.0, 179.0, 0.0, 9.0, "#fff8ee", dec="mosaic_icing")
    # icing running down from the eaves all round
    for k in range(3):
        uu, zz = u0 + 4.0 + 8.0 * k, z0 + 4.0 + 8.0 * k
        for z, yaw in ((z0 - 1.0, 0.0), (z1 + 1.0, 0.0)):
            shape(b, "mosaic_drip", h.x(uu), y1 - 0.9, z, 8.0, 2.8, 0.7, "#ffffff", yaw=yaw, dec="mosaic_icing")
        for u in (u0 - 1.0, u1 + 1.0):
            shape(b, "mosaic_drip", h.x(u), y1 - 0.9, zz, 8.0, 2.8, 0.7, "#ffffff", yaw=math.pi / 2.0, dec="mosaic_icing")
    # the roof: a great soft mushroom of it, a cherry of a chimney, the spire
    shape(b, "mosaic_cap", h.x(um), y1 + 7.2, zm, 31.0, 15.0, 31.0, "#ffffff", dec="mosaic_icing")
    hghost(h, um - 9.0, um + 9.0, y1 + 1.4, y1 + 10.0, zm - 9.0, zm + 9.0)
    for k in range(9):
        a = k * math.tau / 9.0
        b.sphere([h.x(um) + math.sin(a) * 13.6, y1 + 9.0, zm + math.cos(a) * 13.6], [2.4, 2.4, 2.4],
                 (VERMILION, LEMON, TURQ, MAGENTA)[k % 4], collide=False)
    shape(b, "mosaic_chimney", h.x(um + 4.0), y1 + 21.0, zm - 2.0, 6.0, 26.0, 6.0, "#ffffff",
          dec=("mosaic_candy", "mosaic_sea")[h.team == "blue"], m="metal")
    if h.team == "red":
        shape(b, "mosaic_shell", h.x(um - 5.0), y1 + 18.0, zm + 3.0, 9.0, 9.0, 5.0, ORANGE, dec="mosaic_candy", yaw=0.5)
        shape(b, "mosaic_cap", h.x(um + 4.0), y1 + 35.0, zm - 2.0, 7.0, 5.0, 7.0, VERMILION, dec="mosaic_plate")
    else:
        for k in range(4):
            board(b, h.x(um - 5.0) + (0.0, 1.9, 0.0, -1.9)[k], y1 + 19.0, zm + 3.0 + (1.9, 0.0, -1.9, 0.0)[k], 5.0, 5.0,
                  ("z+", "x+", "z-", "x-")[k], "#ffffff", "mosaic_clock", d=0.5, collide=False)
        shape(b, "mosaic_chimney", h.x(um - 5.0), y1 + 18.0, zm + 3.0, 4.6, 14.0, 4.6, TURQ, dec="mosaic_tile")
        shape(b, "mosaic_cap", h.x(um + 4.0), y1 + 35.0, zm - 2.0, 7.0, 5.0, 7.0, LEMON, dec="mosaic_plate")
    # windows, each a different idea of a circle
    for z, w in ((166.4, 4.4), (183.4, 4.0)):
        board(b, h.x(u0), 7.2, z, w, w * 1.2, h.inward, "#fff8ee", "mosaic_windowl", d=0.3)
    for z in (168.0, 175.0, 182.0):
        board(b, h.x(u1), 6.6, z, 4.4, 5.4, h.outward, "#fff8ee", "mosaic_windowl", d=0.3)
    words = ("BAKED, NOT TILED", "TILED, NOT BAKED")[h.team == "blue"]
    notice(b, h.x(u0 - 1.0), y1 + 0.7, zm, 13.0, 1.5, h.inward, words, d=0.14)
    # inside: a counter, shelves, the stock
    slab(b, h.r(u0 + 2.0, u1 - 2.0, z0 + 2.0, z1 - 2.0), 0.1, 0.1, "#fff0d0", collide=False)
    tiled(hbox(h, 50.0, 52.4, 0.0, 3.4, 168.0, 182.0, GROUT), "mosaic_plate")
    hbox(h, 49.6, 52.8, 3.4, 3.8, 167.6, 182.4, WOOD, studs=True)
    for y in (4.0, 7.0):
        hbox(h, 53.6, 55.0, y, y + 0.3, 166.0, 184.0, WOOD)
        for k in range(4):
            z = 169.0 + 4.0 * k
            h.cyl(54.3, y + 0.95, z, 1.3, 1.3, 1.3, (MAGENTA, TURQ, LEMON, ORANGE, COBALT)[(k + int(y)) % 5])
    b.cyl([h.x(um), y1 - 1.0, zm], [0.16, 2.0, 0.16], IRON, collide=False)
    b.sphere([h.x(um), y1 - 2.4, zm], [2.0, 2.0, 2.0], LAMP, material="neon", collide=False)


# ==================================================================== tunnel
def _ring(b, cx, cz, r0, r1, y0, y1, colour, dec="", band=1.5, **kw) -> None:
    """A round kerb as strips: what is between two circles."""
    inner = kit.ellipse_rects(cx, cz, r0, r0, band, quant=0.5)
    for piece in kit.ellipse_rects(cx, cz, r1, r1, band, quant=0.5):
        for p in carve(piece, inner):
            part = box(b, p[0], p[1], y0, y1, p[2], p[3], colour, **kw)
            if dec:
                tiled(part, dec)


def _tunnel(b, h: Half) -> None:
    """Under the avenue, level with the street: from the cistern's door to
    the dragon's belly, with a stair down from the porch, the back door of
    the kilns and a way out under the arcade opening off it."""
    lid = [h.r(54, 262, *TUN), h.r(90, 98, 19, 27), h.r(89, 97, 27, 29), h.r(113, 121, 40, 42), h.r(*PASSAGE)]
    for piece in lid:
        slab(b, piece, L1, 0.8, EARTH, studs=True)
        slab(b, piece, L1 - 0.8, 1.2, "#f0e2cc")
    # the stair down from the porch, railed
    hstairs(h, "x", 88.0, 66.0, 19.0, 27.0, 0.0, L1, STONE_LIGHT, 0.0, riser=h.team)
    for z0, z1, u0 in ((18.0, 19.0, 66.0), (27.0, 28.0, 66.0)):
        tiled(hbox(h, u0, 91.0, L1, L1 + 2.4, z0, z1, BELLY[h.team]), "mosaic_riser")
    tiled(hbox(h, 90.0, 91.0, L1, L1 + 2.4, 19.0, 27.0, BELLY[h.team]), "mosaic_riser")
    notice(b, h.x(90.0), L1 + 4.0, 23.0, 7.0, 2.4, h.inward, "TO THE CISTERN AND THE BELLY", collide=True, d=0.5)
    for zz in (20.4, 25.6):
        hbox(h, 89.4, 89.9, L1 + 2.4, L1 + 5.2, zz - 0.25, zz + 0.25, WOOD_DARK)
    hskin(h, "z+", 19.0, 66.0, 98.0, 0.0, 10.0, GROUT, "mosaic_plate", cell=8.0, tall=10.0)
    hskin(h, "in", 98.0, 19.0, 27.0, 0.0, 10.0, GROUT, "mosaic_sun2", cell=8.0, tall=10.0)
    hskin(h, "z-", 27.0, 66.0, 98.0, 0.0, 10.0, GROUT, "mosaic_plate", cell=8.0, tall=10.0, holes=[(89, 97, -1, 11)])
    # both walls in tile, a rib of it every so often, lamps down the middle
    pics = ("mosaic_plate", WAVES[h.team], "mosaic_plate", "mosaic_fish", "mosaic_plate", WAVES[h.team], "mosaic_plate", "mosaic_lizard")
    hskin(h, "z+", 29.0, 54.0, 262.0, 0.0, 10.0, GROUT, pics, cell=10.4, tall=10.0, holes=[(89, 97, -1, 11)])
    hskin(h, "z-", 40.0, 54.0, 262.0, 0.0, 10.0, GROUT, pics, cell=10.4, tall=10.0,
          holes=[(113, 121, -1, 9.4), (PASSAGE[0], PASSAGE[1], -1, 11)])
    for k in range(9):
        u = 64.0 + 23.6 * k
        shape(b, "mosaic_arch", h.x(u), 5.0, 34.5, 11.0, 10.0, 2.0, (BELLY[h.team], SKIN_LIGHT[h.team])[k % 2],
              yaw=math.pi / 2.0, dec="mosaic_tile")
        hbox(h, u + 11.0, u + 12.4, 9.7, 10.0, 31.0, 38.0, (LAMP, GLOW[h.team])[k % 2], material="neon", collide=False)
    hpaint(h, 54.0, 262.0, 32.0, 37.0, 0.0, "#ffffff", WAVES[h.team], cell=8.0, d=0.08)
    hpaint(h, PASSAGE[0] + 1.5, PASSAGE[1] - 1.5, 40.0, 70.0, 0.0, "#ffffff", "mosaic_plate", cell=6.0, d=0.08)
    for facing, at in (("out", PASSAGE[0]), ("in", PASSAGE[1])):
        hskin(h, facing, at, 40.0, 70.0, 0.0, 10.0, GROUT, ("mosaic_ocre", "mosaic_azul")[h.team == "blue"], cell=7.5, tall=5.0)
    for z in (48.0, 60.0):
        hbox(h, PASSAGE[0] + 1.6, PASSAGE[1] - 1.6, 9.7, 10.0, z, z + 1.2, LAMP, material="neon", collide=False)
    # one tile for every other garden the relay has been played in
    for k in range(3):
        board(b, h.x(137.5 + 7.0 * k), 5.0, 29.42, 6.6, 6.6, "z+", "#ffffff", "mosaic_relic%d" % k, d=0.16)
    notice(b, h.x(144.5), 9.1, 29.42, 17.0, 1.2, "z+", "WITH LOVE FROM ALL THE OTHER FIELDS", d=0.16)
    # ...and one plain grey one
    board(b, h.x(171.0), 5.2, 39.58, 3.0, 3.0, "z-", "#8f9296", "", d=0.16)
    notice(b, h.x(171.0), 3.1, 39.58, 1.7, 0.6, "z-", "sorry", d=0.12)


# ===================================================================== kilns
def _kilns(b, h: Half) -> None:
    """The pottery under the chimney garden: two bottle kilns, a table each
    side, shelves, heaps of what the park is made of."""
    u0, u1, z0, z1 = KILNS
    third = (u1 - u0) / 3.0
    tops = (16.0, 18.0, 16.0)
    for k, y in enumerate(tops):
        a, c = u0 + third * k, u0 + third * (k + 1)
        deep = 2.0 if k == 1 else 1.6            # (its underside meets the tops either side)
        holed_wall(b, "x", z1 - 1.0, 2.0, *h.xs(a, c), 0.0, y - deep, TERRA,
                   holes=[(*h.xs(d0, d1), -1.0, 9.0) for d0, d1 in KILN_DOORS if a < d0 < c])
        slab(b, h.r(a, c, z0, z1), y, deep, TERRA, studs=True)
        hbox(h, a, c, L1, y - deep, z0, z0 + 1.5, TERRA)
        hskin(h, "z+", z1, a, c, L1, y, TERRA, "mosaic_brick", cell=6.5, tall=y - L1)
        hskin(h, "z-", z0, a, c, L1, y, TERRA, "mosaic_brick", cell=6.5, tall=y - L1)
    for a, c in ((u0, u0 + 1.5), (u1 - 1.5, u1)):
        hbox(h, a, c, L1, 14.4, z0 + 1.5, z1 - 2.0, TERRA)
    for a, c in ((u0 + third - 0.8, u0 + third), (u1 - third, u1 - third + 0.8)):
        hbox(h, a, c, 13.4, 14.4, z0 + 1.5, z1 - 2.0, WOOD_DARK)
    for d0, d1 in KILN_DOORS:
        arch(b, "x", z1 - 1.0, 2.2, *h.xs(d0, d1), 0.0, 9.0, "#f0b070", dec="mosaic_brick")
    # brick all round the inside
    hskin(h, "z+", z0, u0, u1, 0.0, L1, TERRA, "mosaic_brick", cell=9.6, tall=6.0, holes=[(113.0, 121.0, -1.0, 9.4)])
    hskin(h, "out", u0, z0, z1 - 2.0, 0.0, L1, TERRA, "mosaic_brick", cell=8.6, tall=6.0)
    hskin(h, "in", u1, z0, z1 - 2.0, 0.0, L1, TERRA, "mosaic_brick", cell=8.6, tall=6.0)
    hpaint(h, u0 + 0.3, u1 - 0.3, z0 + 0.3, z1 - 2.0, 0.0, ("#e0a070", "#d08a58"), "mosaic_panot", cell=9.6, d=0.06, studs=True)
    for u in (97.0, 137.0):
        # a bottle kiln: a square foot, shoulders, a neck up into the roof
        for w, y, t in ((9.6, 0.0, 6.0), (7.6, 6.0, 3.0), (5.4, 9.0, 2.6), (3.6, 11.6, 2.8)):
            tiled(hbox(h, u - w / 2.0, u + w / 2.0, y, y + t, 47.6 - w / 2.0, 47.6 + w / 2.0, "#c85a34"), "mosaic_brick")
        hbox(h, u - 2.0, u + 2.0, 0.6, 4.4, 52.4, 52.5, "#ff9a3a", material="neon", collide=False)
        for du in (-2.5, 2.5):
            hbox(h, u + du - 0.5, u + du + 0.5, 0.0, 4.6, 52.4, 52.8, IRON)
        hbox(h, u - 3.0, u + 3.0, 4.6, 5.4, 52.4, 52.8, IRON)
    for a, c in ((99.0, 110.0), (124.0, 135.0)):
        hbox(h, a, c, 2.6, 3.2, 57.0, 61.0, WOOD, studs=True)
        for uu in (a + 0.6, c - 0.6):
            hbox(h, uu - 0.4, uu + 0.4, 0.0, 2.6, 57.4, 60.6, WOOD_DARK)
        for k in range(4):
            tiled(hbox(h, a + 1.0 + 2.5 * k, a + 2.6 + 2.5 * k, 3.2, 3.5, 58.0, 59.8, "#ffffff"),
                  ("mosaic_sun1", "mosaic_fish", "mosaic_flower", "mosaic_sun2")[k])
    # shelves of plates waiting to be broken
    for uu, facing in ((u0 + 0.3, 1), (u1 - 0.3, -1)):
        for y in (3.0, 6.4):
            a, c = sorted((uu, uu + facing * 1.8))
            hbox(h, a, c, y, y + 0.35, 55.0, 67.0, WOOD)
            for k in range(4):
                h.cyl((a + c) / 2.0, y + 0.35 + 0.6, 56.8 + 2.8 * k, 1.8, 1.2, 1.8,
                      (TURQ, LEMON, "#fff8ea", ORANGE, COBALT, MAGENTA)[(k + int(y)) % 6])
        for z in (55.0, 67.0):
            a, c = sorted((uu, uu + facing * 1.8))
            hbox(h, a, c, 0.0, 6.75, z - 0.2, z + 0.2, WOOD_DARK)
    # heaps of shards
    for u, z, w, dec in ((92.5, 64.0, 5.0, "mosaic_sea"), (126.5, 45.6, 5.6, "mosaic_fire"), (108.0, 45.4, 4.6, "mosaic_leaf"),
                         (142.0, 64.4, 5.0, "mosaic_candy")):
        tiled(hbox(h, u - w / 2.0, u + w / 2.0, 0.0, 1.1, z - w * 0.4, z + w * 0.4, "#ffffff"), dec)
        tiled(hbox(h, u - w * 0.32, u + w * 0.26, 1.1, 2.1, z - w * 0.24, z + w * 0.2, "#ffffff"), dec)
        tiled(hbox(h, u - w * 0.12, u + w * 0.12, 2.1, 2.8, z - w * 0.1, z + w * 0.1, "#ffffff"), dec)
    for u in (104.0, 130.0):
        hbox(h, u - 5.0, u + 5.0, 14.0, 14.4, 54.0, 55.4, LAMP, material="neon", collide=False)
    hbox(h, 111.0, 123.0, 15.6, 16.0, 54.0, 55.4, LAMP, material="neon", collide=False)
    notice(b, h.x(107.5), 5.8, 70.16, 8.0, 3.2, "z+", "PLATES SMASHED WHILE YOU WAIT", d=0.4)
    notice(b, h.x(117.0), 11.0, 42.16, 10.0, 1.8, "z+", "MIND THE FLOOR. AND THE WALLS.", d=0.3)


CHIMNEYS = ((93.0, 47.0, 15.0, 5.6, TURQ), (102.0, 62.5, 10.0, 4.4, LEMON), (104.0, 49.5, 12.5, 4.6, MAGENTA),
            (111.5, 60.0, 9.0, 4.0, COBALT), (122.5, 64.0, 14.0, 5.0, VERMILION), (123.0, 47.0, 10.0, 4.2, LEMON),
            (131.0, 50.0, 16.0, 5.6, ORANGE), (136.5, 62.0, 9.5, 4.2, TURQ), (142.0, 49.0, 12.0, 4.8, COBALT))


def _roof_y(u: float) -> float:
    return 18.0 if KILNS[0] + 19.4 < u < KILNS[0] + 38.6 else 16.0


def _chimney_garden(b, h: Half) -> None:
    """The kilns' roof: a grove of twisted chimneys to get lost in."""
    hstairs(h, "z", 32.0, 42.0, 110.0, 124.0, L1, 18.0, STONE_LIGHT, L1, riser=h.team)
    hstairs(h, "z", 76.0, 70.0, 94.0, 104.0, L1, 16.0, STONE_LIGHT, L1, riser="all")
    hstairs(h, "x", 153.0, 146.0, 50.0, 59.0, L1, 16.0, STONE_LIGHT, L1, riser="all")
    for k, (u, z, t, w, c) in enumerate(CHIMNEYS):
        y = _roof_y(u)
        tiled(hbox(h, u - w * 0.62, u + w * 0.62, y, y + 1.0, z - w * 0.62, z + w * 0.62, GROUT), ("mosaic_plate", "mosaic_candy")[k % 2])
        shape(b, "mosaic_chimney", h.x(u), y + 1.0 + t / 2.0, z, w, t, w, c, yaw=k, dec="mosaic_tile", m="metal")
        hghost(h, u - w * 0.36, u + w * 0.36, y + 1.0, y + 1.0 + t * 0.94, z - w * 0.36, z + w * 0.36)
        if k % 3 == 0:
            shape(b, "mosaic_cap", h.x(u), y + t + 1.8, z, w * 1.5, w * 0.9, w * 1.5, (LEMON, TURQ, ORANGE)[k // 3 % 3], dec="mosaic_plate")
        shade(b, h.x(u), z - w * 0.6, y, w * 0.7, min(9.0, z - KILNS[2] - w * 0.6), a=0.18)
    for u, z, s in ((98.0, 55.0, 0), (117.0, 52.0, 1), (128.0, 58.0, 2)):
        clump(b, h.x(u), _roof_y(u) + 1.0, z, 4.0, 2.6, 4.0, (MAGENTA, LEAF_LIGHT, "#ff7a2a")[s], ("mosaic_petals", "mosaic_leafy")[s == 1], yaw=s)
    post(b, h.x(117.0), 44.0, 18.0, "CHIMNEYS SMOKE WHEN THEY LIKE", 7.0, 2.6, "z-", up=2.4)


# ==================================================================== avenue
def _avenue(b, h: Half) -> None:
    """The avenue of palms, a river of tile down it, the Lizard Fountain in
    the middle of that."""
    y = L1
    for a, c in ((61.4, 109.0), (133.0, 162.8)):
        hpaint(h, a, c, -5.0, 5.0, y, GROUT, WAVES[h.team], cell=10.0, d=0.08)
        for side in (-1, 1):
            z0, z1 = sorted((side * 5.0, side * 6.4))
            n = int(round((c - a) / 9.4))
            for k in range(n):
                tiled(hbox(h, a + (c - a) * k / n, a + (c - a) * (k + 1) / n, y, y + 0.4, z0, z1, (LEMON, TURQ, ORANGE, COBALT)[k % 4]), "mosaic_riser")
    # round the fountain
    fu = 121.0
    hpaint(h, 109.0, 133.0, -12.0, 12.0, y, (PAVE, "#f6cf90"), "mosaic_panot", cell=8.0, d=0.06, studs=True)
    fx = h.x(fu)
    _ring(b, fx, 0.0, 6.6, 8.4, y, y + 1.9, "#ffffff", "mosaic_candy")
    for piece in kit.ellipse_rects(fx, 0.0, 6.6, 6.6, 1.5, quant=0.5):
        slab(b, piece, y + 0.3, 0.3, TEAL)
        kit.water_sheet(b, piece, y + 1.5, WATER, alpha=0.5)
    shape(b, "mosaic_column", fx, y + 2.1, 0.0, 3.2, 4.2, 3.2, GROUT, dec=MIX[h.enemy])
    hghost(h, fu - 1.3, fu + 1.3, y + 0.3, y + 4.2, -1.3, 1.3)
    shape(b, "hemi", fx, y + 5.3, 0.0, 7.6, 2.8, 7.6, (LEMON, ORANGE)[h.team == "blue"], dec="mosaic_plate", rx=math.pi)
    hghost(h, fu - 3.0, fu + 3.0, y + 4.2, y + 6.5, -3.0, 3.0)
    b.cyl([fx, y + 6.72, 0.0], [7.0, 0.14, 7.0], WATER, r=[0.0, 0.3, 0.0], collide=False, alpha=0.75)
    shade(b, fx, -8.4, y, 8.0, 6.0, a=0.16)
    # palms both sides, the benches between them, lamps
    for k, u in enumerate((70.0, 87.0, 104.0, 138.0, 155.0, 172.0)):
        for side in (-1, 1):
            if side > 0 and u in (70.0, 87.0):
                continue
            palm(b, h.x(u), side * 12.4, y, 16.0 + (k * 5 % 4) * 1.4, k + (side > 0) * 3, shadow=11.0)
            foot(b, h.x(u), side * 12.4, y)
    for side in (-1, 1):
        bench(b, "x", side * 20.2, 100.0 if side > 0 else 78.0, 10, side, y, SERP, sgn=h.sx)
        for u in (95.5, 146.5, 164.0):
            lamp(b, h.x(u), side * 10.4, y, 10.5, (h.colour, TURQ, LEMON)[int(u) % 3])
    bench(b, "x", -20.2, 142.0, 6, -1, y, SERP, sgn=h.sx, first=1)
    for u, z, s in ((66.0, 14.0, 2), (150.0, 17.0, 4), (176.0, 17.0, 6), (132.0, -20.0, 1)):
        tub(b, h.x(u), z, y, 4.0, (COBALT, TURQ)[s % 4 // 2], "bloom", s)


def _lawns(b, h: Half) -> None:
    """The gardens either side of the avenue: an orange grove, a knoll with
    an umbrella pine on it, a snail."""
    y = L1
    def bed(u0, u1, z0, z1, rise=1.0, c=LAWN):
        cover(b, h.r(u0 + 1.0, u1 - 1.0, z0 + 1.0, z1 - 1.0), y, rise, c, studs=True, material="grass")
        for r in ((u0, u1, z0, z0 + 1.0), (u0, u1, z1 - 1.0, z1), (u0, u0 + 1.0, z0 + 1.0, z1 - 1.0), (u1 - 1.0, u1, z0 + 1.0, z1 - 1.0)):
            tiled(hbox(h, r[0], r[1], y, y + rise + 0.5, r[2], r[3], (TURQ, LEMON, COBALT, ORANGE)[int(u0) % 4]), "mosaic_riser")
    # the orange grove by the porch
    bed(63.0, 85.0, 43.0, 67.0)
    for i in range(3):
        for j in range(2):
            s = i * 2 + j
            orange_tree(b, h.x(67.0 + 7.0 * i), 49.0 + 11.0 * j, y + 1.0, 1.0 + 0.1 * (s % 3), s)
            shade(b, h.x(67.0 + 7.0 * i), 49.0 + 11.0 * j - 1.0, y + 1.0, 5.0, 4.6 if j == 0 else 7.0, a=0.16)
    # the knoll
    top = kit.mound(b, h.x(168.4), 47.0, 15.0, 15.0, 4, 1.3, (LAWN, LAWN_DARK, LAWN, LAWN_DARK), y0=y, band=3.75, shrink=0.32)
    stone_pine(b, h.x(168.4), 47.0, top, 15.0, 19.0, 2)
    shade(b, h.x(168.4), 44.0, top, 8.0, 3.0, a=0.16)
    for u, z in ((154.0, 64.0), (184.0, 62.0)):
        # a picnic nobody has cleared away
        hbox(h, u - 3.0, u + 3.0, y + 2.4, y + 2.9, z - 1.6, z + 1.6, WOOD, studs=True)
        hbox(h, u - 0.6, u + 0.6, y, y + 2.4, z - 1.0, z + 1.0, WOOD_DARK)
        for s in (-1, 1):
            hbox(h, u - 3.0, u + 3.0, y, y + 1.4, *sorted((z + s * 2.6, z + s * 3.8)), WOOD)
    # cypresses along the way to the gill, a bed of colour under them
    for u0, u1, z0, z1 in ((197.0, 206.0, 22.0, 30.0), (197.0, 206.0, 46.0, 66.0)):
        bed(u0, u1, z0, z1)
    cypress(b, h.x(201.5), 26.0, y + 1.0, 21.0)
    for z in (50.0, 56.5, 63.0):
        cypress(b, h.x(201.5), z, y + 1.0, 18.0 + z % 5)
    # north of the avenue: flower beds either side of the lily garden
    bed(80.0, 92.0, -56.0, -28.0, 1.0)
    for u, z, s in ((86.0, -34.0, 0), (83.6, -41.0, 1), (88.4, -46.0, 2), (85.0, -52.0, 3)):
        clump(b, h.x(u), y + 2.4, z, 5.4, 4.0, 5.4, (MAGENTA, LEAF_LIGHT, VIOLET, "#ff7a2a")[s], ("mosaic_petals", "mosaic_leafy")[s == 1], yaw=s)
    bed(143.0, 155.0, -58.0, -30.0, 1.0)
    # a snail the size of a cart, taking its time
    su, sz = 149.0, -44.0
    tiled(hbox(h, su - 4.9, su + 4.9, y + 1.0, y + 2.8, sz - 2.0, sz + 2.0, "#ffd9a0"), "mosaic_plate")
    shape(b, "mosaic_shell", h.x(su + 2.2), y + 7.2, sz, 10.0, 10.0, 5.6, h.colour, dec="mosaic_candy", yaw=0.0 if h.sx > 0 else math.pi)
    hghost(h, su - 1.8, su + 6.0, y + 2.8, y + 11.0, sz - 1.7, sz + 1.7)
    tiled(hbox(h, su - 4.8, su - 2.6, y + 2.8, y + 6.4, sz - 1.3, sz + 1.3, "#ffd9a0"), "mosaic_plate")
    for s in (-1, 1):
        hbox(h, su - 4.6, su - 4.1, y + 6.4, y + 8.2, sz + s * 0.9 - 0.2, sz + s * 0.9 + 0.2, "#ffd9a0")
        hbox(h, su - 4.8, su - 3.9, y + 8.2, y + 9.0, sz + s * 0.9 - 0.45, sz + s * 0.9 + 0.45, "#1b1b28")
    for z, s in ((-34.0, 1), (-54.0, 2)):
        clump(b, h.x(149.0), y + 2.2, z, 7.0, 3.4, 5.0, (LEAF_LIGHT, VIOLET)[s - 1], ("mosaic_leafy", "mosaic_petals")[s - 1], yaw=s)
    bed(175.0, 207.0, -60.0, -50.0)
    for u, s in ((179.0, 0), (191.0, 1), (203.0, 2)):
        cypress(b, h.x(u), -55.0, y + 1.0, 18.0 + u % 4)
    for u, s in ((185.0, 0), (197.0, 2)):
        clump(b, h.x(u), y + 2.3, -55.0, 7.4, 3.6, 5.6, (MAGENTA, LEAF_LIGHT, VIOLET)[s], "mosaic_petals", yaw=s)
    for u, z, s in ((216.0, -54.0, 4), (231.0, -56.0, 1), (246.0, -55.0, 2)):
        tub(b, h.x(u), z, y, 4.0, (TURQ, COBALT)[s % 2], ("bloom", "orange")[s % 2], s)
    for side in (-1, 1):
        z0, z1 = sorted((side * 21.4, side * 29.0))
        hpaint(h, 184.0, 214.0, z0, z1, y, "#ffffff", ("mosaic_plate", "mosaic_flower"), cell=7.6, d=0.07)


# =============================================================== stair street
def _stair_street(b, h: Half) -> None:
    """The only straight line in the park."""
    a, c = STREET
    for low, high, y0, y1, ends in ((108.0, 84.0, 0.0, L1, (84.0, 84.0)), (-50.0, -74.0, L1, L2, (-73.0, -72.0)), (-126.0, -150.0, L2, L3, (-150.0, -148.0))):
        hstairs(h, "z", low, high, a, c, y0, y1, STONE_LIGHT, y0, riser="all")
        for u, end in zip((a - 1.0, c), ends):
            # a kerb each side, up to the edge of the viaduct's bay next to it
            for k in range(4):
                z1 = low - 6.0 * k
                tiled(hbox(h, u, u + 1.0, y0, y0 + 3.0 * (k + 1) + 1.8, max(z1 - 6.0, end), z1, GROUT), "mosaic_candy")
    hstairs(h, "z", -36.0, -60.0, 64.0, 76.0, L1, L2, STONE_LIGHT, L1, riser=h.team)
    post(b, h.x(175.6), 110.0, 0.0, "THE ONLY STRAIGHT LINE IN THE PARK. THE TOWN HALL INSISTED.", 6.4, 3.4, "z+")
    post(b, h.x(177.0), -46.4, L1, "ESCALATOR. PLEASE STAND STILL.", 5.4, 2.6, "z+")
    post(b, h.x(154.0), -122.4, L2, "ALMOST THERE. SO IS EVERYBODY.", 5.4, 2.6, "z+")


# =================================================================== the dragon
def back_treads() -> List[Tuple[float, float, float]]:
    """The dragon's back, a stride at a time from the nape to the tail."""
    out = []
    for k in range(9):
        out.append((20.0 + k * 42.0 / 9.0, 20.0 + (k + 1) * 42.0 / 9.0, CROWN - (k + 1) * 12.0 / 9.0))
    for k in range(12):
        z0 = 62.0 + k * 88.0 / 12.0
        if z0 >= 141.0:
            break
        out.append((z0, min(141.0, z0 + 88.0 / 12.0), 34.0 - (k + 1) * 16.0 / 12.0))
    return out


def _tooth(h: Half, u, z, y, tall, w, up=True) -> None:
    """A tooth of glazed cream, a plain block inside it: up from ``y``, or
    down from it."""
    out = 0.0 if h.sx > 0 else math.pi
    shape(h.b, "mosaic_tooth", h.x(u), y + (tall if up else -tall) / 2.0, z, w, tall, w, "#fffaf0", yaw=out,
          rx=0.0 if up else math.pi)
    y0, y1 = (y, y + tall * 0.7) if up else (y - tall * 0.7, y)
    hghost(h, u - w * 0.36, u + w * 0.4, y0, y1, z - w * 0.36, z + w * 0.36)


def _head(b, h: Half) -> None:
    """The jaws: the grand stair and the tongue up into them, the flag on its
    dish, teeth, the skull over it, a door in each gill and one in the
    throat."""
    s, sd, sl, bl = SKIN[h.team], SKIN_DARK[h.team], SKIN_LIGHT[h.team], BELLY[h.team]
    hide, tile = HIDE[h.team], "mosaic_tile"
    # the lower jaw, its floor a tongue's pink, a rim of gum with teeth on it
    hbox(h, 206.0, 250.0, L1, MOUTH, -20.0, 20.0, s, studs=True)
    hpaint(h, 206.0, 248.0, -16.6, 16.6, MOUTH, "#ffffff", "mosaic_tongue", cell=8.4, d=0.08)
    for side in (-1, 1):
        lo, hi = sorted((side * 7.0, side * 18.0))
        hstairs(h, "x", 182.0, 206.0, lo, hi, L1, MOUTH, STONE_LIGHT, L1, riser=h.team)
        z0, z1 = sorted((side * 17.0, side * 20.0))
        tiled(hbox(h, 206.0, 228.0, MOUTH, MOUTH + 1.0, z0, z1, "#e83a7a", studs=True), "mosaic_gum")
        # the stair's outer rail, a step at a time; small blocks beside the tongue
        for k in range(4):
            z2, z3 = sorted((side * 18.0, side * 19.6))
            tiled(hbox(h, 182.0 + 6.0 * k, 188.0 + 6.0 * k, L1, L1 + 2.0 * (k + 1) + 1.6, z2, z3, sl), "mosaic_tile")
        hskin(h, "z+" if side > 0 else "z-", side * 20.0, 206.0, 214.0, L1, MOUTH, GROUT, hide, cell=8.0)
        for u, t in ((208.6, 6.6), (214.0, 4.6), (219.0, 4.0), (224.0, 4.6)):
            _tooth(h, u, side * 18.5, MOUTH + 1.0, t, 3.0 if t > 6 else 2.4)
    # the tongue: a stair of it, its fork lying on the avenue
    hstairs(h, "x", 180.0, 206.0, -5.6, 5.6, L1, MOUTH, "#ff6a9a", L1, riser="mosaic_tongue")
    for side in (-1, 1):
        for u0, u1, w0, w1 in ((174.0, 180.0, 0.8, 5.2), (168.0, 174.0, 2.2, 5.6), (163.0, 168.0, 4.0, 6.0)):
            tiled(hbox(h, u0, u1, L1, L1 + 0.7, *sorted((side * w0, side * w1)), "#ffffff"), "mosaic_tongue")
    # the cheeks, with the gills in them
    for side in (-1, 1):
        at, face = side * 18.3, ("z+" if side > 0 else "z-")
        holed_wall(b, "x", at, 3.4, *h.xs(228.0, 250.0), MOUTH, 36.0, s, holes=[(*h.xs(236.0, 244.0), MOUTH - 1, 30.0)])
        gill = [(236.0, 244.0, MOUTH - 1.0, 30.0)]
        hskin(h, face, side * 20.0, 226.0, 262.0, 30.0, 46.0, GROUT, hide, cell=9.0, tall=8.0, relief=0.5, over=38.0)
        hskin(h, face, side * 20.0, 228.0, 250.0, MOUTH, 30.0, GROUT, hide, cell=8.0, tall=10.0, holes=gill)
        hskin(h, "z-" if side > 0 else "z+", side * 16.6, 228.0, 248.0, MOUTH, 36.0, GROUT, "mosaic_gum", cell=8.0, tall=8.0, holes=gill)
        arch(b, "x", at, 3.6, *h.xs(236.0, 244.0), MOUTH, 30.0, bl, dec=tile)
        a0, a1 = sorted((side * 16.6, side * 20.0))
        hskin(h, "in", 228.0, a0, a1, MOUTH + 1.0, 36.0, GROUT, EMBER[h.team], cell=3.4, tall=5.0, m="neon")
        a0, a1 = sorted((side * 18.0, side * 20.0))
        hskin(h, "in", 226.0, a0, a1, 36.0, 46.0, GROUT, EMBER[h.team], cell=2.0, tall=5.0, m="neon")
        # the gill's fringe, three long slits of colour behind the door
        for k in range(3):
            uu = 246.6 + 2.6 * k
            z2, z3 = sorted((side * 20.0, side * 20.9))
            tiled(hbox(h, uu, uu + 1.2, 26.0 + k * 0.8, 35.0 - k * 0.8, z2, z3, (bl, sl, bl)[k], collide=False), tile)
        z0, z1 = sorted((side * 20.0, side * 29.0))
        hstairs(h, "x", 214.0, 236.0, z0, z1, L1, MOUTH, STONE_LIGHT, L1, riser=h.team)
        hbox(h, 236.0, 250.0, L1, MOUTH, z0, z1, STONE_LIGHT, studs=True)
        z2, z3 = sorted((side * 28.0, side * 29.0))
        tiled(hbox(h, 236.0, 250.0, MOUTH, MOUTH + 2.2, z2, z3, GROUT), "mosaic_candy")
        hskin(h, face, side * 29.0, 236.0, 250.0, L1, MOUTH, GROUT, hide, cell=7.0, tall=8.0)
        hskin(h, "out", 250.0, z0, z1, L1, MOUTH, GROUT, hide, cell=9.0, tall=8.0)
    holed_wall(b, "z", h.x(249.0), 2.0, -16.6, 16.6, MOUTH, 36.0, s, holes=[(-5.0, 5.0, MOUTH - 1, 31.0)])
    hskin(h, "in", 248.0, -16.6, 16.6, MOUTH, 36.0, GROUT, "mosaic_gum", cell=8.3, tall=8.0, holes=[(-5.0, 5.0, MOUTH - 1, 31.0)])
    arch(b, "z", h.x(249.0), 2.4, -5.0, 5.0, MOUTH, 31.0, bl, dec=tile)
    # the upper jaw and the skull, stepping up and back
    hole = h.r(238.0, 246.0, -4.0, 4.0)
    for piece in carve(h.r(226.0, 262.0, -20.0, 20.0), [hole]):
        slab(b, piece, CROWN, 10.0, s, studs=True)
    for u0, u1, y0, y1, w in ((214.0, 226.0, 36.0, 44.0, 18.0), (204.0, 214.0, 36.0, 42.0, 15.0), (198.0, 204.0, 35.0, 41.0, 12.0)):
        tiled(hbox(h, u0, u1, y0, y1, -w, w, sl, studs=True), tile)
        for side in (-1, 1):
            hskin(h, "z+" if side > 0 else "z-", side * w, u0, u1, y0, y1, GROUT, hide, cell=10.0, tall=8.0, relief=0.3)
        hskin(h, "in", u0, -w, w, y0, y1, GROUT, EMBER[h.team], cell=8.0, tall=8.0, m="neon")
    # the roof of the mouth, the maw rounded at its corners, upper teeth
    for u0, u1, w in ((204.0, 214.0, 15.0), (214.0, 226.0, 16.6), (226.0, 238.0, 16.6)):
        hpaint(h, u0, u1, -w, w, 35.76, "#ffffff", "mosaic_gum", cell=8.4, d=0.24)
    for w0, w1 in ((-16.6, -4.0), (4.0, 16.6)):
        hpaint(h, 238.0, 248.0, w0, w1, 35.76, "#ffffff", "mosaic_gum", cell=9.0, d=0.24)
    shape(b, "mosaic_arch", h.x(227.6), 28.0, 0.0, 33.4, 16.0, 2.6, "#e83a7a", yaw=math.pi / 2.0, dec="mosaic_gum")
    for z in (-7.6, -3.8, 0.0, 3.8, 7.6):
        _tooth(h, 200.6, z, 35.0, 4.6, 2.9, up=False)
    for side in (-1, 1):
        _tooth(h, 201.2, side * 11.0, 35.0, 7.4, 3.6, up=False)
        for u, t in ((206.5, 4.4), (211.0, 4.0), (216.0, 4.6), (221.0, 4.0)):
            _tooth(h, u, side * (13.4 if u < 214 else 15.8), 36.0, t, 2.6, up=False)
    # nostrils, dark, a rim round each (the steam comes out of them)
    for side in (-1, 1):
        z0, z1 = sorted((side * 3.4, side * 7.4))
        hbox(h, 197.4, 198.0, 38.6, 41.4, z0, z1, "#2a0a14", collide=False)
        for y0, y1 in ((38.0, 38.7), (41.3, 42.0)):
            tiled(hbox(h, 196.8, 198.0, y0, y1, z0 - 0.6, z1 + 0.6, bl), tile)
        for zz in (z0, z1):
            tiled(hbox(h, 196.8, 198.0, 38.7, 41.3, zz - 0.6, zz + 0.1 if zz == z0 else zz + 0.6, bl), tile)
    # the eyes: two towers of brow, the ball set in the front of each (it looks about: a rig)
    for side in (-1, 1):
        z0, z1 = sorted((side * 6.6, side * 17.6))
        zm = side * 12.1
        tiled(hbox(h, 216.0, 226.0, 44.0, 56.0, z0, z1, sl, studs=True), tile)
        for face, at, a0, a1 in (("z+" if side > 0 else "z-", side * 17.6, 216.0, 226.0), ("out", 226.0, z0, z1),
                                 ("z-" if side > 0 else "z+", side * 6.6, 216.0, 226.0)):
            hskin(h, face, at, a0, a1, 46.0 if face == "out" else 44.0, 56.0, GROUT, hide, cell=10.0, tall=10.0)
        for a0, a1 in ((z0, zm - 5.4), (zm + 5.4, z1)):
            if a1 - a0 > 0.05:
                hbox(h, 215.9, 216.0, 44.0, 56.0, a0, a1, bl, collide=False)
        tiled(hbox(h, 217.4, 225.0, 56.0, 57.8, zm - 4.2, zm + 4.2, sl, studs=True), tile)
        tiled(hbox(h, 218.8, 223.8, 57.8, 59.0, zm - 2.8, zm + 2.8, sl, studs=True), tile)
        for y0, y1, w in ((44.4, 45.4, 5.4), (55.0, 56.0, 5.4)):
            tiled(hbox(h, 215.2, 216.0, y0, y1, zm - w, zm + w, bl), tile)
        for zz in (zm - 5.4, zm + 4.4):
            tiled(hbox(h, 215.2, 216.0, 45.4, 55.0, zz, zz + 1.0, bl), tile)
        hbox(h, 215.84, 216.0, 45.4, 55.0, zm - 4.4, zm + 4.4, "#fffaf0", collide=False)
    # horns sweeping back off the skull, frills of folded tile behind the gills
    back = 0.0 if h.sx < 0 else math.pi
    for side in (-1, 1):
        shape(b, "mosaic_horn", h.x(248.4), CROWN + 14.0, side * 15.4, 25.0, 29.0, 6.6, "#ffffff", yaw=back, dec=PLATES[h.team])
        hghost(h, 236.6, 242.2, CROWN, CROWN + 8.0, side * 15.4 - 2.4, side * 15.4 + 2.4)
        shape(b, "mosaic_frill", h.x(256.6), 51.0, side * 33.0, 35.0, 35.0, 6.0, "#ffffff",
              yaw=-math.pi / 2.0 if side > 0 else math.pi / 2.0, dec=("mosaic_fanf", "mosaic_fans")[h.team == "blue"])
    # the crest: fins down the middle of the brow
    for u, y, w, t in ((207.0, 42.0, 5.0, 5.0), (213.0, 42.4, 6.4, 8.0), (220.0, 44.0, 8.0, 12.0), (254.0, CROWN, 9.0, 12.0)):
        shape(b, "mosaic_fin", h.x(u + 1.0), y + t / 2.0, 0.0, w, t, 1.8, SPINE[h.team], yaw=back, dec=tile)
        hghost(h, u - w * 0.3, u + w * 0.38, y, y + t * 0.55, -0.7, 0.7)
    # a low kerb round the blowhole, lit from below
    for r in ((236.8, 238.0, -5.2, 5.2), (246.0, 247.2, -5.2, 5.2), (238.0, 246.0, -5.2, -4.0), (238.0, 246.0, 4.0, 5.2)):
        tiled(hbox(h, r[0], r[1], CROWN, CROWN + 1.2, r[2], r[3], bl), tile)
    for r in ((238.0, 238.2, -4.0, 4.0), (245.8, 246.0, -4.0, 4.0)):
        hbox(h, r[0], r[1], 44.0, 45.0, r[2], r[3], GLOW[h.team], material="neon", collide=False)
    top = kit.pedestal(b, h.x(230.0), 0.0, MOUTH, h.colour, h.neon, base=PLASTER, wide=18.0, top_w=12.0)
    b.flag(h.team, h.x(230.0), top, 0.0)


def _paws(b, h: Half) -> None:
    """The forelegs, lying either side of the grand stair like a cat's:
    climb the toes and you are up beside the jaw."""
    s, sl, bl, hide = SKIN[h.team], SKIN_LIGHT[h.team], BELLY[h.team], HIDE[h.team]
    for side in (-1, 1):
        def zz(a, c):
            return sorted((side * a, side * c))
        block(h, 206.0, 262.0, L1, 21.0, *zz(31.0, 43.0), "#ffffff", hide, cell=9.4, studs=False)
        block(h, 210.0, 262.0, 21.0, 22.6, *zz(32.4, 41.6), sl, "mosaic_tile", cell=10.4)
        tiled(hbox(h, 197.0, 206.0, L1, 18.4, *zz(30.6, 43.4), "#ffffff"), hide)
        tiled(hbox(h, 198.0, 206.0, 18.4, 19.4, *zz(31.6, 42.4), sl, studs=True), "mosaic_tile")
        for k in range(4):
            a = 30.6 + 3.3 * k
            tiled(hbox(h, 187.0, 197.0, L1, 16.2, *zz(a, a + 2.9), sl, studs=True), "mosaic_tile")
            zc = side * (a + 1.45)
            shape(b, "mosaic_tooth", h.x(184.4), 13.5, zc, 2.6, 5.4, 2.4, "#fffaf0", rz=math.pi / 2.0 if h.sx > 0 else -math.pi / 2.0)
            hghost(h, 183.4, 187.0, L1, 14.4, zc - 0.9, zc + 0.9)
        # a bracelet: even a dragon dresses for a feast day
        tiled(hbox(h, 206.0, 208.4, L1, 21.8, *zz(30.4, 43.6), bl), "mosaic_candy")


def _haunch(b, h: Half) -> None:
    """A hind leg folded against the belly, its foot on the grass by the pond."""
    hide, sl = EMBER[h.team], SKIN_LIGHT[h.team]
    for u0, y0, y1, z0, z1 in ((249.0, 0.0, 8.6, 124.6, 140.6), (251.4, 8.6, 12.4, 126.0, 139.6), (255.0, 12.4, 15.4, 128.0, 138.0)):
        zm = (z0 + z1) / 2.0
        for za, zb in ((z0, zm), (zm, z1)):
            tiled(hbox(h, u0, 261.6, y0, y1, za, zb, "#ffffff", material="neon"), hide)
    tiled(hbox(h, 239.0, 249.0, 0.0, 4.4, 127.0, 138.6, sl, studs=True), "mosaic_tile")
    for k in range(3):
        a = 127.0 + 4.0 * k
        tiled(hbox(h, 233.6, 239.0, 0.0, 3.6, a, a + 3.6, sl, studs=True), "mosaic_tile")
        shape(b, "mosaic_tooth", h.x(231.2), 1.5, a + 1.8, 2.8, 5.2, 2.6, "#fffaf0", rz=math.pi / 2.0 if h.sx > 0 else -math.pi / 2.0)
        hghost(h, 230.4, 233.6, 0.0, 2.6, a + 0.8, a + 2.8)
    notice(b, h.x(261.7), 11.9, 117.5, 11.0, 2.2, h.inward, "EMERGENCY EXIT", h.dark, "#fff4de", d=0.3)


def _neck(b, h: Half) -> None:
    """Down inside the neck: the throat, a landing, the stair to the belly."""
    s, bl, hide = SKIN[h.team], BELLY[h.team], HIDE[h.team]
    # either side of the throat
    for z0, z1 in ((-20.0, -5.0), (5.0, 20.0)):
        hbox(h, 250.0, 262.0, L1, 36.0, z0, z1, s)
    hbox(h, 250.0, 262.0, 32.0, 36.0, -5.0, 5.0, s)
    # the block of the neck itself, round the landing and the stair
    hbox(h, 262.0, 298.0, 0.0, CROWN, -20.0, -8.0, s, studs=True)
    hbox(h, 289.0, 298.0, 0.0, CROWN, -8.0, 20.0, s, studs=True)
    hbox(h, 289.0, 298.0, 0.0, 30.0, 20.0, 28.0, s)
    hbox(h, 262.0, 271.0, 0.0, 32.0, 5.0, 20.0, s)
    hbox(h, 262.0, 271.0, 0.0, 30.0, 20.0, 28.0, s)
    hbox(h, 262.0, 271.0, 0.0, 32.0, -8.0, -5.0, s)
    hbox(h, 262.0, 271.0, 0.0, L1, -5.0, 5.0, s)
    hbox(h, 271.0, 289.0, 0.0, L1, -8.0, 8.0, STONE_LIGHT, studs=True)
    hbox(h, 262.0, 289.0, 32.0, CROWN, -8.0, 20.0, s, studs=True)
    hstairs(h, "x", 271.0, 250.0, -5.0, 5.0, L1, MOUTH, STONE_LIGHT, L1, riser=h.team)
    hstairs(h, "z", 28.0, 8.0, 271.0, 289.0, 0.0, L1, STONE_LIGHT, 0.0, riser=h.team)
    # its hide: the north side, over the garden; the south, over the back
    hskin(h, "z-", -20.0, 262.0, 298.0, L1, CROWN - 2.1, GROUT, hide, cell=9.0, tall=8.0, relief=0.6, over=27.0)
    hskin(h, "z-", -20.0, 250.0, 262.0, L1, 30.0, GROUT, hide, cell=12.0, tall=9.0)
    hskin(h, "z+", 20.0, 250.0, 262.0, L1, 30.0, GROUT, hide, cell=12.0, tall=9.0)
    hskin(h, "in", 262.0, 20.0, 28.0, L1, 30.0, GROUT, EMBER[h.team], cell=8.0, tall=9.0, m="neon")
    # the crown's tiles, a rim of short merlons like the edge of a scale
    hpaint(h, 262.0, 298.0, -20.0, 20.0, CROWN, SKIN_LIGHT[h.team], "mosaic_tile", cell=10.0, d=0.08, studs=True)
    hpaint(h, 247.2, 262.0, -20.0, 20.0, CROWN, SKIN_LIGHT[h.team], "mosaic_tile", cell=10.0, d=0.08, studs=True)
    hpaint(h, 226.0, 236.8, -20.0, 20.0, CROWN, SKIN_LIGHT[h.team], "mosaic_tile", cell=10.0, d=0.08, studs=True)
    for k in range(5):
        z = -15.2 + 7.6 * k
        tiled(hbox(h, 296.0, 298.0, CROWN, CROWN + 3.4, z - 2.3, z + 2.3, bl), "mosaic_tile")
    for u in (279.0, 287.0, 294.0):
        tiled(hbox(h, u - 2.3, u + 2.3, CROWN, CROWN + 3.4, -20.0, -18.0, bl), "mosaic_tile")
    # inside: the throat's rings, the landing's round window of light
    for k in range(4):
        u = 252.6 + 5.4 * k
        y = MOUTH - (8.0 * (u - 250.0) / 21.0)
        shape(b, "mosaic_arch", h.x(u), (y + 32.0) / 2.0, 0.0, 10.0, 32.0 - y, 1.3, (bl, "#ff6a9a")[k % 2], yaw=math.pi / 2.0, dec="mosaic_tile")
    for facing, at, a0, a1, y0, y1 in (("z+", -5.0, 250.0, 271.0, L1, 32.0), ("z-", 5.0, 250.0, 271.0, L1, 32.0)):
        hskin(h, facing, at, a0, a1, y0, y1, GROUT, "mosaic_gum", cell=10.5, tall=10.0)
    hskin(h, "z+", -8.0, 271.0, 289.0, L1, 32.0, GROUT, PLATES[h.team], cell=9.0, tall=10.0)
    hskin(h, "in", 289.0, -8.0, 28.0, L1, 32.0, GROUT, PLATES[h.team], cell=9.0, tall=10.0)
    hskin(h, "out", 271.0, 5.0, 28.0, 0.0, 30.0, GROUT, PLATES[h.team], cell=11.5, tall=10.0)
    hskin(h, "in", 289.0, 8.0, 28.0, 0.0, L1, GROUT, PLATES[h.team], cell=10.0, tall=6.0)
    board(b, h.x(280.0), 23.0, -7.84, 7.0, 7.0, "z+", "#ffffff", ("mosaic_irisf", "mosaic_iriss")[h.team == "blue"], d=0.4)
    for zz in (-3.0, 12.0):
        hbox(h, 273.0, 287.0, 31.6, 32.0, zz, zz + 1.2, GLOW[h.team], material="neon", collide=False)
    notice(b, h.x(280.0), 17.4, -7.84, 9.0, 1.8, "z+", "NO RUNNING IN THE THROAT", d=0.3)


# the plinths in the belly: (u, z, width)
SWALLOWED = ((286.0, 47.0, 4.4), (273.0, 56.0, 4.4), (286.0, 66.0, 4.4), (286.0, 98.0, 4.4), (273.0, 129.0, 4.4), (286.0, 126.0, 4.4))


def _belly(b, h: Half) -> None:
    """The gallery in the belly, rib-vaulted: what the dragon has swallowed
    over the years, on plinths, labelled."""
    s, bl, hide = SKIN[h.team], BELLY[h.team], HIDE[h.team]
    z0, z1 = BELLY_Z
    # the inner flank: the tunnel's door, windows where it stands clear of the
    # hill, a door out to the pond
    holes = [(TUN[0], TUN[1], -1.0, 10.0), (91.5, 97.5, 2.8, 9.0), (101.5, 107.5, 2.8, 9.0), (113.0, 122.0, -1.0, 9.6)]
    holed_wall(b, "z", h.x(265.0), 6.0, z0, z1, 0.0, 16.0, s, holes=holes)
    hbox(h, 291.0, 298.0, 0.0, 16.0, z0, z1, s)
    hbox(h, 268.0, 271.0, 0.0, 16.0, z0 - 0.0, z0 + 0.6, s)
    hbox(h, 262.0, 298.0, 0.0, 16.0, z1, 141.0, s)
    # stained glass in the windows
    for a, c in ((91.5, 97.5), (101.5, 107.5)):
        hbox(h, 264.7, 265.3, 2.8, 9.0, a, c, GLOW[h.team], alpha=0.5, material="glass")
        arch(b, "z", h.x(265.0), 6.2, a, c, 2.8, 9.0, bl, dec="mosaic_tile")
    arch(b, "z", h.x(265.0), 6.2, 113.0, 122.0, 0.0, 9.6, bl, dec="mosaic_tile")
    arch(b, "z", h.x(265.0), 6.2, TUN[0], TUN[1], 0.0, 10.0, bl, dec="mosaic_tile")
    # outside: scales, down to the pond
    hskin(h, "in", 262.0, 70.0, 141.0, 0.0, 16.0, GROUT, EMBER[h.team], cell=8.8, tall=8.0, m="neon",
          holes=[(p[0] - 0.01, p[1] + 0.01, p[2], p[3]) for p in holes[1:]])
    hskin(h, "in", 262.0, 28.0, 70.0, L1, 16.0, GROUT, EMBER[h.team], cell=8.4, tall=4.0, m="neon")
    # inside: plates of tile between bone ribs, a barrel of a vault over it
    for facing, at, hs in (("out", 268.0, holes), ("in", 291.0, ())):
        hskin(h, facing, at, z0 + (0.6 if facing == "out" else 0.0), z1, 0.0, 9.8, GROUT, (MIX[h.team], PLATES[h.team]), cell=11.0, tall=9.8, holes=hs)
        hbox(h, *((268.0, 268.5) if facing == "out" else (290.5, 291.0)), 9.8, 10.3, z0 + 12.0, z1, GLOW[h.team], material="neon", collide=False)
    n = 10
    for k in range(n):
        za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        shape(b, "mosaic_vault", h.x(279.5), 13.1, (za + zb) / 2.0, 23.0, 5.6, zb - za, "#ffffff", dec=("mosaic_gum", PLATES[h.team])[k % 2])
        shape(b, "mosaic_arch", h.x(279.5), 7.9, za + 0.8, 23.0, 15.8, 1.6, "#fff2d8", dec="mosaic_plate")
    hskin(h, "z-", z1, 268.0, 291.0, 0.0, 15.0, GROUT, "mosaic_sun2", cell=11.5, tall=15.0)
    hpaint(h, 268.0, 291.0, z0, z1, 0.0, "#ffffff", ("mosaic_plate", WAVES[h.team]), cell=11.5, d=0.07)
    # the plinths down the middle and in the bays
    for u, z, w in SWALLOWED:
        tiled(hbox(h, u - w / 2.0, u + w / 2.0, 0.0, 2.8, z - w / 2.0, z + w / 2.0, GROUT), "mosaic_candy")
    words = (("PIANO. STILL PLAYS.", "HALF A BICYCLE", "THE MAYOR'S HAT", "A CANOE. WHY.", "ONE SHOE", "HOMEWORK (1908)") if h.team == "red" else
             ("ANCHOR. NOT OURS.", "BATH, ONE CAREFUL OWNER", "AN UMBRELLA", "TUBA. HE HICCUPS.", "ALARM CLOCK", "MESSAGE, NO BOTTLE"))
    for (u, z, w), word in zip(SWALLOWED, words):
        if u > 280:
            notice(b, h.x(u - w / 2.0), 1.4, z, 4.0, 1.5, h.inward, word, d=0.12)
        else:
            notice(b, h.x(u + w / 2.0), 1.4, z, 4.0, 1.5, h.outward, word, d=0.12)
    # the heart's cage: a ring of posts round it to run round
    for k in range(6):
        a = k * math.tau / 6.0
        u, z = 279.5 + math.sin(a) * 4.2, 82.0 + math.cos(a) * 4.2
        hbox(h, u - 0.35, u + 0.35, 0.0, 3.0, z - 0.35, z + 0.35, bl)
    tiled(hbox(h, 276.9, 282.1, 0.0, 1.0, 79.4, 84.6, GROUT, studs=True), "mosaic_sun1")


def _back(b, h: Half) -> None:
    """The back: a stair a stride deep all the way from the nape to the tail,
    spines down both sides of it, the flanks falling away in tiers."""
    sl, bl = SKIN_LIGHT[h.team], BELLY[h.team]
    treads = back_treads()
    for k, (z0, z1, y) in enumerate(treads):
        for a, c, col in ((270.0, 276.7, sl), (276.7, 283.3, bl), (283.3, 290.0, sl)):
            if z0 < 28.0 < z1:
                tiled(hbox(h, a, c, 30.0, y, z0, 28.0, col, studs=True), "mosaic_tile")
                tiled(hbox(h, a, c, 16.0, y, 28.0, z1, col, studs=True), "mosaic_tile")
            else:
                tiled(hbox(h, a, c, 30.0 if z0 < 27.9 else 16.0, y, z0, z1, col, studs=True), "mosaic_tile")
        s1, s2 = max(y - 5.0, 17.4), max(y - 11.0, 16.0)
        base = 30.0 if z0 < 27.9 else 16.0
        for a, c, t in ((266.0, 270.0, s1), (290.0, 294.0, s1), (262.0, 266.0, s2), (294.0, 298.0, s2)):
            if t > base + 0.01:
                near = a < 280.0          # (the flank the park sees)
                tiled(hbox(h, a, c, base, t, z0, z1, "#ffffff", material="neon" if near else ""), (EMBER if near else HIDE)[h.team])
    # the spines, one side and then the other: something to run between
    for k in range(13):
        z = 26.0 + 9.0 * k
        y = next(t for z0, z1, t in treads if z0 <= z < z1)
        t = 11.0 - 4.0 * k / 12.0
        for side in (0, 1):
            if (k + side) % 2:
                continue
            u = 271.4 if side == 0 else 288.6
            shape(b, "mosaic_fin", h.x(u), y - 1.5 + t / 2.0, z, t * 0.8, t, 1.9, SPINE[h.team], yaw=math.pi / 2.0, dec="mosaic_tile")
            hghost(h, u - 0.8, u + 0.8, y - 1.4, y - 1.5 + t * 0.6, z - t * 0.3, z + t * 0.28)


def _tail(b, h: Half) -> None:
    """The tail, coiled round its pond, coming down to a tip you can step
    onto from the grass."""
    sl, hide = SKIN_LIGHT[h.team], HIDE[h.team]
    for k, (u, z, w, d, y) in enumerate(TAIL):
        n = max(1, int(round(w / 10.0)))
        for i in range(n):
            a, c = u - w / 2.0 + w * i / n, u - w / 2.0 + w * (i + 1) / n
            tiled(hbox(h, a, c, 0.0, y - 0.6, z - d / 2.0, z + d / 2.0, "#ffffff"), hide)
            tiled(hbox(h, a, c, y - 0.6, y, z - d / 2.0, z + d / 2.0, (sl, BELLY[h.team])[(i + k) % 2], studs=True), "mosaic_tile")
    # the barb on the end of it
    for u, z, w, d, y in ((207.0, 127.4, 13.0, 4.2, 1.5), (207.0, 123.6, 8.4, 3.4, 1.2), (207.0, 120.6, 4.0, 2.6, 0.9)):
        tiled(hbox(h, u - w / 2.0, u + w / 2.0, 0.0, y, z - d / 2.0, z + d / 2.0, SPINE[h.team], studs=True), "mosaic_tile")
    # its spines, along the outside of the curl
    for u, z, y, yaw, t in ((290.0, 156.0, 17.2, 1.57, 6.4), (285.4, 169.0, 15.8, 1.2, 6.0), (274.0, 181.0, 14.4, 0.8, 5.6),
                            (258.0, 190.6, 13.0, 0.3, 5.2), (241.0, 195.4, 11.6, 0.0, 4.8), (225.0, 194.0, 10.2, -0.4, 4.4),
                            (211.0, 186.0, 7.4, -0.9, 4.0), (199.4, 171.0, 6.0, -1.3, 3.6)):
        shape(b, "mosaic_fin", h.x(u), y - 0.4 + t / 2.0, z, t * 0.8, t, 1.4, SPINE[h.team], yaw=-h.sx * yaw if h.sx > 0 else yaw, dec="mosaic_tile")
        hghost(h, u - 0.8, u + 0.8, y - 0.6, y + t * 0.5, z - 0.8, z + 0.8)
    # the pond, a kerb of plates round its inner side, lilies on it
    cx, cz, rx, rz = POND
    for piece in _pond_rects(h):
        slab(b, piece, -1.8, 1.0, TEAL, studs=True)
        kit.water_sheet(b, piece, -0.35, WATER, alpha=0.6)
    for k in range(9):
        a = 0.5 + k * 0.7
        u, z = cx + math.sin(a) * rx * 0.78, cz + math.cos(a) * rz * 0.78
        b.cyl([h.x(u), -0.32, z], [3.6, 0.14, 3.6], (LEAF, LEAF_LIGHT)[k % 2])
        if k % 2:
            clump(b, h.x(u), 0.2, z, 1.5, 1.2, 1.5, ("#ffd0e4", "#ffffff", LEMON)[k % 3], dec="mosaic_petals", yaw=k)
    for du, dz in ((-8.0, 2.0), (-1.0, -3.0), (6.0, 3.0), (0.0, 7.0)):
        tiled(hbox(h, cx + du - 1.9, cx + du + 1.9, -1.8, 0.3, cz + dz - 1.9, cz + dz + 1.9, "#ffffff"), "mosaic_sun3")
    hpaint(h, 208.0, 262.0, 113.0, 122.0, 0.0, (PAVE, "#f6cf90"), "mosaic_panot", cell=13.5, d=0.06, studs=True)
    for u0, u1, z0, z1 in ((212.0, 259.0, 92.5, 111.0), (216.0, 229.0, 125.0, 137.6)):
        cover(b, h.r(u0, u1, z0, z1), 0.0, 0.9, LAWN, studs=True, material="grass")
        tiled(hbox(h, u0 - 1.0, u0, 0.0, 1.5, z0, z1, LEMON), "mosaic_riser")
        tiled(hbox(h, u0 - 1.0, u1, 0.0, 1.5, *((z1, z1 + 1.0) if z0 < 100 else (z0 - 1.0, z0)), LEMON), "mosaic_riser")
    for u, z, s in ((224.0, 104.0, 1), (238.0, 98.0, 2), (250.0, 105.0, 3)):
        orange_tree(b, h.x(u), z, 0.9, 1.15, s)
        shade(b, h.x(u), z - 1.0, 0.9, 5.6, 4.5, a=0.16)
    for u, z, w, s in ((217.0, 97.0, 5.0, 0), (244.0, 108.0, 5.6, 1), (231.0, 107.4, 4.6, 2), (221.0, 133.0, 5.6, 1), (225.6, 128.4, 4.6, 0)):
        clump(b, h.x(u), 2.3, z, w, 3.6, w, (MAGENTA, LEAF_LIGHT, VIOLET)[s], ("mosaic_petals", "mosaic_leafy")[s == 1], yaw=s)
    post(b, h.x(226.0), 139.6, 0.0, "PLEASE DO NOT PULL THE TAIL", 7.0, 2.6, "z-")


def _high_viaduct(b, h: Half) -> None:
    """From the top of the park along the edge of it to the dragon's crown,
    on columns that lean in like people listening."""
    n = 13
    trims = (TURQ, LEMON, h.colour, ORANGE)
    for k in range(n):
        z0, z1 = -150.0 + 10.0 * k, -140.0 + 10.0 * k
        y = L3 + 10.0 * (k + 1) / n
        slab(b, h.r(262, 274, z0, z1), y, 2.0, STONE_LIGHT, studs=True)
        hpaint(h, 266.0, 270.0, z0, z1, y, "#ffffff", WAVES[h.team], cell=5.0, d=0.06)
        for a, c, facing, at in ((262.0, 263.1, "in", 262.0), (272.9, 274.0, "out", 274.0)):
            hbox(h, a, c, y, y + 1.7, z0, z1, STONE)
            shape(b, "mosaic_wave", h.x((a + c) / 2.0), y + 2.5, (z0 + z1) / 2.0, 10.0, 1.7, 1.0, trims[k % 4], yaw=math.pi / 2.0, dec="mosaic_tile")
            hskin(h, facing, at, z0, z1, y - 2.0, y, ramp(h.team, k, n), "mosaic_riser", cell=10.0, tall=2.0)
        if k % 2:
            continue
        # a pair of columns under it, an arch from each to the next
        zc = z0 + 5.0
        ground = L2 if zc < -84.0 else L1
        tall = y - 2.0 - ground
        for sgn, uh in ((-1, 263.4), (1, 272.6)):
            lean = min(3.4, 1.6 + tall * 0.07)
            foot = uh + sgn * lean
            mid = (uh + foot) / 2.0
            turn = (0.0 if sgn < 0 else math.pi) if h.sx > 0 else (math.pi if sgn < 0 else 0.0)
            shape(b, "mosaic_lean", h.x(mid), ground + tall / 2.0, zc, lean * 2.0 + 2.6, tall, 3.2, STONE, yaw=turn, dec="mosaic_stone")
            hghost(h, foot - 1.2, foot + 1.2, ground, ground + tall * 0.5, zc - 1.2, zc + 1.2)
            hghost(h, uh - 1.2, uh + 1.2, ground + tall * 0.5, y - 2.0, zc - 1.2, zc + 1.2)
        if k < n - 1:
            for uh in (263.0, 273.0):
                shape(b, "mosaic_arch", h.x(uh), y - 6.6, zc + 10.0, 17.4, 9.2, 1.8, STONE_LIGHT, yaw=math.pi / 2.0, dec="mosaic_stone")
        shade(b, h.x(268.0), zc, ground, 12.0, 14.0, a=0.12)


def _bank(b, h: Half) -> None:
    """The hill behind the dragon and down each side of the park."""
    rng = random.Random(0xD2AC)
    for i, z0 in enumerate(range(-150, 214, 14)):
        z1 = min(214, z0 + 14)
        foot = L2 if z1 <= -74 else (L1 if z1 <= -18 else (28.0 if z0 < 60 else max(8.0, 24.0 - (z0 - 60) * 0.12)))
        a = rng.uniform(-1.5, 1.5)
        for u0, u1, rise in ((298.0, 306.0 + a, 5.0), (306.0 + a, 332.0, 11.0)):
            hbox(h, u0, u1, 0.0, foot + rise + rng.uniform(-1.0, 1.0), float(z0), float(z1),
                 (LAWN_DARK, "#5f9c36")[(i + (rise > 6)) % 2], studs=True)
        zz = z0 + rng.uniform(3.0, 11.0)
        if i % 3 == 0:
            stone_pine(b, h.x(322.0), zz, foot + 10.0, 15.0 + rng.uniform(0, 5), 17.0, i, solid=False)
        elif i % 3 == 1:
            cypress(b, h.x(312.0), zz, foot + 10.0, 20.0 + rng.uniform(0, 6))
        else:
            clump(b, h.x(302.0), foot + 6.4, zz, 6.0, 4.6, 6.0, (MAGENTA, LEAF_LIGHT, VIOLET)[i % 3], ("mosaic_petals", "mosaic_leafy")[i % 3 == 1], yaw=i)


def _bowl_garden(b, h: Half) -> None:
    """The corner under the high viaduct where the dragon keeps its dish."""
    y, cu, cz = L1, 286.6, -44.0
    x = h.x(cu)
    _ring(b, x, cz, 6.6, 8.6, y, y + 3.2, h.colour, "mosaic_tile")
    for piece in kit.ellipse_rects(x, cz, 6.6, 6.6, 1.5, quant=0.5):
        slab(b, piece, y + 1.0, 1.0, SKIN_DARK[h.team])
        if h.team == "blue":
            kit.water_sheet(b, piece, y + 2.4, "#3ad8f0", alpha=0.55)
    if h.team == "red":
        rng = random.Random(7)
        for k in range(14):
            a, r = rng.uniform(0, math.tau), rng.uniform(0.6, 4.6)
            b.box([x + math.sin(a) * r, y + 1.0 + 0.7, cz + math.cos(a) * r], [1.8, 1.4, 1.6], ("#ff7a2a", "#3a2a2a", "#ffb03a")[k % 3],
                  r=[0.0, a, 0.0], collide=False, material="neon" if k % 3 != 1 else "")
    notice(b, x, y + 1.7, cz + 8.0, 6.4, 2.2, "z+", NAME[h.team], "#fff4de", h.dark, d=0.8)
    # what is left of dinner: a column with bites out of it
    tiled(hbox(h, 268.0, 272.0, y, y + 4.0, -34.0, -30.0, PLASTER), "mosaic_plate")
    tiled(hbox(h, 268.6, 270.6, y + 4.0, y + 6.4, -33.4, -30.6, PLASTER), "mosaic_plate")
    for u, z, s in ((294.0, -28.0, 1), (293.0, -58.0, 2), (276.0, -57.0, 3)):
        clump(b, h.x(u), y + 1.8, z, 6.0, 4.4, 6.0, (LEAF, MAGENTA, LEAF_LIGHT)[s - 1], ("mosaic_leafy", "mosaic_petals")[s == 2], yaw=s)


# =============================================================== lily garden
def _lily_garden(b, h: Half) -> None:
    """A sunken garden: a tiled walk round a pool, a causeway over it, frogs."""
    u0, u1, z0, z1 = LILY
    y = 9.4
    walk = [h.r(u0, u1, z0, z0 + 5), h.r(u0, u1, z1 - 5, z1), h.r(u0, u0 + 6, z0 + 5, z1 - 5), h.r(u1 - 6, u1, z0 + 5, z1 - 5),
            h.r(115, 121, z0 + 5, z1 - 5)]
    for piece in walk:
        slab(b, piece, y, 1.4, STONE_LIGHT, studs=True)
    for a, c in ((u0 + 6, 115.0), (121.0, u1 - 6)):
        kit.water_sheet(b, h.r(a, c, z0 + 5, z1 - 5), 9.0, "#1fa8b4", alpha=0.62)
        hpaint(h, a, c, z0 + 5, z1 - 5, 8.0, "#ffffff", ("mosaic_wave", "mosaic_sea"), cell=9.0, d=0.08)
        for k in range(5):
            um = a + 2.0 + (c - a - 4.0) * ((k * 0.37 + 0.1) % 1.0)
            zm = z0 + 7.5 + (z1 - z0 - 15.0) * (k + 0.5) / 5.0
            b.cyl([h.x(um), 9.06, zm], [3.2 + (k % 2), 0.14, 3.2 + (k % 2)], (LEAF, LEAF_LIGHT, "#4fae5a")[k % 3])
            if k % 2 == 0:
                clump(b, h.x(um + 0.4), 9.5, zm, 1.5, 1.2, 1.5, ("#ffd0e4", "#ffffff", LEMON)[k % 3], dec="mosaic_petals", yaw=k)
    # its walls in glazed tile
    glaze = ("mosaic_ocre", "mosaic_azul")[h.team == "blue"]
    gap = (110.0, 122.0, 0.0, 20.0)
    hskin(h, "z+", z0, u0, u1, 8.0, L1, GROUT, glaze, cell=8.0, tall=4.0, holes=[gap])
    hskin(h, "z-", z1, u0, u1, 8.0, L1, GROUT, glaze, cell=8.0, tall=4.0, holes=[gap])
    hskin(h, "out", u0, z0, z1, 8.0, L1, GROUT, glaze, cell=7.0, tall=4.0)
    hskin(h, "in", u1, z0, z1, 8.0, L1, GROUT, glaze, cell=7.0, tall=4.0)
    hstairs(h, "z", z1 - 4.0, z1, 110.0, 122.0, y, L1, STONE_LIGHT, 8.0, riser="blue")
    hstairs(h, "z", z0 + 4.0, z0, 110.0, 122.0, y, L1, STONE_LIGHT, 8.0, riser="blue")
    # a kerb round the top, arbours of bougainvillea over the two stairs
    for a, c in ((u0 - 1.0, 110.0), (122.0, u1 + 1.0)):
        for z in (z0 - 1.0, z1):
            hbox(h, a, c, L1, L1 + 1.7, z, z + 1.0, GROUT)
    for u in (u0 - 1.0, u1):
        hbox(h, u, u + 1.0, L1, L1 + 1.7, z0, z1, GROUT)
    for z in (z0 + 0.6, z1 - 0.6):
        for u in (109.0, 123.0):
            tiled(hbox(h, u - 0.6, u + 0.6, L1, L1 + 9.6, z - 0.6, z + 0.6, TURQ), "mosaic_tile")
        hbox(h, 107.4, 124.6, L1 + 9.6, L1 + 10.4, z - 0.8, z + 0.8, WOOD)
        for k in range(4):
            clump(b, h.x(109.5 + 4.4 * k), L1 + 10.4 + (k % 2) * 0.6, z, 6.0, 3.4, 4.2, (MAGENTA, "#ff6aa0", LEAF, "#c848d8")[k],
                  ("mosaic_petals", "mosaic_leafy")[k == 2], yaw=k)
    for u, z in ((103.5, -47.4), (132.5, -32.6), (104.4, -33.0), (131.6, -47.0)):
        # rushes at the corners
        for k in range(5):
            a = k * 1.3
            hbox(h, u + math.sin(a) * 0.9 - 0.16, u + math.sin(a) * 0.9 + 0.16, 8.0, 12.0 + (k * 7 % 5) * 0.5, z + math.cos(a) * 0.9 - 0.16,
                 z + math.cos(a) * 0.9 + 0.16, ("#5aa03a", "#7aa83a")[k % 2], collide=False)
    post(b, h.x(126.4), -57.4, L1, "FROGS REHEARSE AT DUSK", 5.8, 2.4, "z+")


# ============================================================= cactus garden
def _cactus_garden(b, h: Half) -> None:
    """Dry-stone islands of cactus on the second step, paths between them."""
    y = L2
    for u, z, rx, rz, n, s in ((92.0, -123.0, 14.0, 9.0, 3, 0), (124.0, -104.0, 16.0, 9.0, 3, 1), (138.0, -129.0, 12.0, 9.0, 2, 2), (79.0, -99.0, 9.0, 6.0, 2, 3)):
        cols = (STONE_DARK, EARTH_DARK, STONE_DARK) if s % 2 else (STONE, STONE_DARK, STONE)
        top = kit.mound(b, h.x(u), z, rx, rz, n, 1.5, cols, y0=y, band=4.5 if rz >= 9.0 else 3.0, shrink=0.6)
        saguaro(h, u - rx * 0.28, z + 0.8, top, 9.5 + s, s)
        prickly(h, u + rx * 0.3, z - 0.8, top, 1.0 + 0.1 * s, s)
        agave(b, h.x(u + 0.6), z + rz * 0.3, top, 0.9, ("#6ab89a", "#8ac878")[s % 2], s)
        tiled(hbox(h, u - 1.1 + rx * 0.05, u + 1.1 + rx * 0.05, top, top + 1.8, z - rz * 0.34 - 1.0, z - rz * 0.34 + 1.0, "#58a848"), "mosaic_cactus")
        hbox(h, u - 0.7 + rx * 0.05, u + 0.7 + rx * 0.05, top + 1.8, top + 2.2, z - rz * 0.34 - 0.6, z - rz * 0.34 + 0.6, MAGENTA)
        shade(b, h.x(u - rx * 0.28), z - 0.4, top, 2.2, rz * 0.5, a=0.16)
    # tall ones standing guard along the stair street and the theatre
    for u, z, s in ((68.0, -132.0, 1), (69.0, -108.0, 2), (152.0, -112.0, 0), (108.0, -132.0, 2), (106.0, -90.0, 1), (150.0, -90.0, 3)):
        tiled(hbox(h, u - 2.2, u + 2.2, y, y + 1.2, z - 2.2, z + 2.2, STONE), "mosaic_stone")
        saguaro(h, u, z, y + 1.2, 10.0 + s, s)
        shade(b, h.x(u), z - 2.2, y, 2.2, 10.0, a=0.16)
    # a path of flags through the middle
    for k in range(9):
        u = 66.0 + 10.4 * k
        z = -114.0 + 5.0 * math.sin(k * 0.9)
        tiled(hbox(h, u - 3.4, u + 3.4, y, y + 0.08, z - 2.6, z + 2.6, PAVE, collide=False), "mosaic_panot")
    post(b, h.x(108.0), -118.0, y, "PLEASE HUG THIS ONE", 5.4, 2.4, "z+")


# ================================================================= dovecote
def _dovecote(b, h: Half) -> None:
    """The dovecote: a round porch on leaning columns, the tower of holes
    over it, and what lives in the holes.  An outpost."""
    y, cu, cz = L2, 191.0, -112.0
    x = h.x(cu)
    for r, t in ((15.0, 0.7), (13.0, 1.4)):
        for piece in kit.ellipse_rects(x, cz, r, r, 3.75 if r > 14 else 3.25):
            slab(b, piece, y + t, 0.7, (STONE_LIGHT, "#f6cf90")[r < 14], studs=True)
    paint(b, x - 4.5, x + 4.5, cz - 4.5, cz + 4.5, y + 1.4, "#ffffff", "mosaic_sun3", cell=9.0, d=0.05)
    for k in range(8):
        a = (k + 0.5) * math.pi / 4.0
        dx, dz = math.sin(a) * 11.0, math.cos(a) * 11.0
        shape(b, "mosaic_column", x + dx, y + 1.4 + 5.6, cz + dz, 2.6, 11.2, 2.6, (STONE, PLASTER)[k % 2], dec=("mosaic_stone", "mosaic_plate")[k % 2])
        ghost(b, x + dx - 1.05, x + dx + 1.05, y + 1.4, y + 12.6, cz + dz - 1.05, cz + dz + 1.05)
    for r, y0, t, c in ((13.0, 12.6, 1.2, h.colour), (11.0, 13.8, 1.2, GROUT), (9.0, 15.0, 1.2, h.colour)):
        for piece in kit.ellipse_rects(x, cz, r, r, r / 3.0):
            slab(b, piece, y + y0 + t, t, c, studs=True)
    for k in range(12):
        a = k * math.tau / 12.0
        shape(b, "mosaic_drip", x + math.sin(a) * 12.2, y + 12.0, cz + math.cos(a) * 12.2, 6.6, 1.8, 0.5, "#ffffff", yaw=a, dec="mosaic_plate")
    # the tower
    b.cyl([x, y + 16.2 + 6.5, cz], [12.0, 13.0, 12.0], "#fff4de")
    for k in range(8):
        a = k * math.pi / 4.0
        for j in range(2):
            aa = a + (j % 2) * math.pi / 8.0 + 0.02
            b.box([x + math.sin(aa) * 6.0, y + 19.4 + 5.0 * j, cz + math.cos(aa) * 6.0], [1.7, 2.3, 0.5], "#3a2a3a", r=[0.0, aa, 0.0], collide=False)
            b.box([x + math.sin(aa) * 6.3, y + 18.0 + 5.0 * j, cz + math.cos(aa) * 6.3], [2.2, 0.3, 1.0], (TURQ, ORANGE, LEMON)[j], r=[0.0, aa, 0.0], collide=False)
    shape(b, "mosaic_cap", x, y + 33.4, cz, 19.0, 9.6, 19.0, (VERMILION, COBALT)[h.team == "blue"], dec="mosaic_tile", m="metal")
    b.sphere([x, y + 38.8, cz], [1.8, 1.8, 1.8], LEMON, collide=False, material="metal")
    b.cyl([x, y + 11.9, cz], [0.16, 1.4, 0.16], IRON, collide=False)
    b.sphere([x, y + 10.6, cz], [1.9, 1.9, 1.9], LAMP, material="neon", collide=False)
    for du, dz in ((-3.0, -5.0), (-3.0, 5.0), (5.0, 0.0)):
        b.outpost(h.team, h.x(cu + du), y + 1.4, cz + dz, h.yaw_in)
    # low walls to come out behind, planted
    for u, z, w, d in ((172.0 + 3.0, -100.0, 3.0, 12.0), (175.0, -124.0, 3.0, 12.0), (209.0, -100.0, 3.0, 10.0), (209.0, -124.0, 3.0, 10.0),
                       (191.0, -92.0, 14.0, 3.0), (191.0, -133.0, 14.0, 3.0)):
        tiled(hbox(h, u - w / 2.0, u + w / 2.0, y, y + 3.2, z - d / 2.0, z + d / 2.0, STONE), "mosaic_stone")
        clump(b, h.x(u), y + 4.0, z, w + 1.6, 2.6, d + 0.8, (MAGENTA, LEAF_LIGHT, VIOLET)[int(u + abs(z)) % 3],
              ("mosaic_petals", "mosaic_leafy")[int(u + abs(z)) % 3 == 1])
    # the aviary, next door: an iron cage of palm leaves with nobody left in it
    au, az = 236.0, -116.0
    for piece in kit.ellipse_rects(h.x(au), az, 13.0, 13.0, 3.0):
        slab(b, piece, y + 0.8, 0.8, "#e8d8a8", studs=True)
    for facing, du, dz in (("z+", 0.0, 10.0), ("z-", 0.0, -10.0), ("x+", 10.0, 0.0), ("x-", -10.0, 0.0)):
        ox, oz = OUT[facing]
        for s in (-1, 1):
            px, pz = (s * 7.4, dz) if oz else (du, s * 7.4)
            b.box([h.x(au) + px, y + 5.8, az + pz], [5.2 if oz else 0.4, 10.0, 0.4 if oz else 5.2], IRON, alpha=0.0)
            for f in (facing, {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[facing]):
                board(b, h.x(au) + px, y + 5.8, az + pz, 5.2, 10.0, f, "#ffffff", "mosaic_iron", d=0.2, alpha=-1)
        b.box([h.x(au) + du, y + 11.2, az + dz], [20.0 if oz else 0.8, 0.8, 0.8 if oz else 20.0], IRON, material="metal")
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([h.x(au) + sx * 10.0, y + 6.0, az + sz * 10.0], [0.9, 11.2, 0.9], IRON, material="metal")
            rod(b, [h.x(au) + sx * 10.0, y + 11.4, az + sz * 10.0], [h.x(au), y + 18.0, az], 0.5, IRON, material="metal")
            rod(b, [h.x(au) + sx * 10.0, y + 11.4, 0.0 + az], [h.x(au), y + 18.0, az], 0.4, IRON, material="metal")
        rod(b, [h.x(au), y + 11.4, az + sx * 10.0], [h.x(au), y + 18.0, az], 0.4, IRON, material="metal")
    b.sphere([h.x(au), y + 18.6, az], [1.8, 1.8, 1.8], LEMON, r=[0.0, 0.4, 0.0], collide=False, material="metal")
    b.cyl([h.x(au), y + 0.8 + 3.0, az], [1.4, 6.0, 1.4], WOOD)
    clump(b, h.x(au), y + 7.8, az, 6.0, 4.6, 6.0, LEAF)
    post(b, h.x(au), -103.4, y, "THE PARROTS ARE FREE. THE CAGE IS FOR VISITORS.", 6.4, 3.0, "z+")


# =============================================================== tile street
def _house(b, h: Half, u0, u1, z0, z1, wall_h, glaze, trim, name, lit, east=False) -> float:
    """A house in the tile street: a shop you can walk through, glazed tile
    from pavement to eaves, a terrace on the roof.  Returns the terrace's height."""
    t = 1.6
    um = (u0 + u1) / 2.0
    door = (um - 4.0, um + 4.0)
    dhole = (door[0], door[1], -1.0, 9.0)
    side = [((z0 + z1) / 2.0 - 4.0, (z0 + z1) / 2.0 + 4.0, 9.0)]
    room_walls(b, h.r(u0, u1, z0, z1), t, 0.0, wall_h, PLASTER,
               doors={"z-": [(*h.xs(*door), 9.0)], "z+": [(*h.xs(*door), 9.0)], h.outward if east else h.inward: side})
    slab(b, h.r(u0 - 0.8, u1 + 0.8, z0 - 0.8, z1 + 0.8), wall_h + 1.4, 1.4, "#f0c890", studs=True)
    for facing, z in (("z-", z0), ("z+", z1)):
        hskin(h, facing, z, u0, u1, 0.0, wall_h, GROUT, glaze, cell=7.0, tall=5.8, holes=[dhole])
        arch(b, "x", z + (t / 2.0 if facing == "z-" else -t / 2.0), t, *h.xs(*door), 0.0, 9.0, trim, dec="mosaic_tile")
        for du in (-9.4, 9.4):
            board(b, h.x(um + du), 6.4, z, 4.8, 6.0, facing, PLASTER, "mosaic_windowl", d=0.34)
        for k in range(3):
            w = (u1 - u0) / 3.0
            shape(b, "mosaic_drip", h.x(u0 + w * (k + 0.5)), wall_h - 0.8, z + (-0.8 if facing == "z-" else 0.8), w, 2.0, 0.5, trim, dec="mosaic_tile")
    sh = [(side[0][0], side[0][1], -1.0, 9.0)]
    hskin(h, "in", u0, z0, z1, 0.0, wall_h, GROUT, glaze, cell=7.0, tall=5.8, holes=() if east else sh)
    hskin(h, "out", u1, z0, z1, 0.0, wall_h, GROUT, glaze, cell=7.0, tall=5.8, holes=sh if east else ())
    at = u1 - t / 2.0 if east else u0 + t / 2.0
    arch(b, "z", h.x(at), t, side[0][0], side[0][1], 0.0, 9.0, trim, dec="mosaic_tile")
    # an awning over the shop's door, its name on it
    for k in range(4):
        b.box([h.x(um - 4.5 + 3.0 * k), 9.9, z0 - 1.6], [3.0, 0.3, 3.4], (trim, "#fff8ea")[k % 2], r=[0.3, 0.0, 0.0], collide=False)
    notice(b, h.x(u1 - 6.9 if east else um), wall_h + 2.3, z0 - 0.86, 12.0, 1.6, "z-", name, "#fff4de", "#a81e2a", d=0.3)
    # indoors: a floor, a counter, lamps
    hpaint(h, u0 + t, u1 - t, z0 + t, z1 - t, 0.0, ("#ffe6bc", "#e8bc88"), "mosaic_panot", cell=9.0, d=0.05, studs=True)
    for facing, at2, a0, a1 in (("z+", z0 + t, u0 + t, u1 - t), ("z-", z1 - t, u0 + t, u1 - t)):
        hskin(h, facing, at2, a0, a1, 0.0, 4.4, GROUT, glaze, cell=9.0, tall=4.4, holes=[dhole])
    for du in (-7.0, 7.0):
        b.cyl([h.x(um + du), wall_h - 0.8, (z0 + z1) / 2.0], [0.14, 1.6, 0.14], IRON, collide=False)
        b.sphere([h.x(um + du), wall_h - 2.0, (z0 + z1) / 2.0], [1.6, 1.6, 1.6], LAMP, material="neon", collide=False)
    return wall_h + 1.4


def _parapet(h: Half, runs, y, trim) -> None:
    """A low solid wall with a wave along its top, in runs (u0, u1, z0, z1)."""
    for k, (u0, u1, z0, z1) in enumerate(runs):
        hbox(h, u0, u1, y, y + 1.7, z0, z1, PLASTER)
        along = abs(u1 - u0) > abs(z1 - z0)
        ln = abs(u1 - u0) if along else abs(z1 - z0)
        n = max(1, int(round(ln / 8.0)))
        for i in range(n):
            f = (i + 0.5) / n
            u, z = (u0 + (u1 - u0) * f, (z0 + z1) / 2.0) if along else ((u0 + u1) / 2.0, z0 + (z1 - z0) * f)
            shape(h.b, "mosaic_wave", h.x(u), y + 2.4, z, ln / n, 1.5, 1.0, pick(trim, i + k), yaw=0.0 if along else math.pi / 2.0, dec="mosaic_tile")


def _tile_street(b, h: Half) -> None:
    """The street under the arcade: a bakery and a plate shop glazed from
    the pavement up, their roofs joined to the terrace above by a bridge."""
    red = h.team == "red"
    hpaint(h, 62.0, 176.0, 91.0, 121.0, 0.0, (PAVE, "#f6cf90", "#ffeecb"), "mosaic_panot", cell=15.0, d=0.06, studs=True)
    ga, gb = ("mosaic_rosa", "mosaic_ocre") if red else ("mosaic_azul", "mosaic_ocre")
    ta, tb = (ORANGE, TURQ) if red else (LEMON, MAGENTA)
    ya = _house(b, h, 66.0, 96.0, 122.0, 150.0, 11.2, ga, ta, "FORN DEL DRAC", True, east=True)
    yb = _house(b, h, 105.0, 133.0, 126.0, 154.0, 13.6, gb, tb, "PLATS I TROSSOS", False)
    # the bakery: an oven, a counter of loaves; the plate shop: plates
    tiled(hbox(h, 68.0, 75.0, 0.0, 6.0, 140.0, 148.0, "#c85a34"), "mosaic_brick")
    hbox(h, 75.0, 75.1, 1.4, 4.0, 142.0, 146.0, "#ff9a3a", material="neon", collide=False)
    tiled(hbox(h, 68.0, 75.6, 0.0, 3.2, 126.0, 129.0, GROUT), "mosaic_plate")
    for k in range(5):
        shape(b, "mosaic_puff", h.x(69.2 + 1.4 * k), 3.7, 127.5, 1.7, 1.1, 2.3, ("#d8923e", "#e8b060")[k % 2])
    tiled(hbox(h, 86.6, 93.0, 0.0, 3.2, 143.0, 146.0, GROUT), "mosaic_candy")
    tiled(hbox(h, 122.0, 130.4, 0.0, 3.2, 130.6, 133.6, GROUT), "mosaic_sea")
    tiled(hbox(h, 107.4, 110.4, 0.0, 3.2, 146.0, 151.6, GROUT), "mosaic_fire")
    for k in range(6):
        z = 130.6 + 3.7 * k
        board(b, h.x(131.4), 6.8, z, 3.0, 3.0, h.inward, "#ffffff", ("mosaic_sun1", "mosaic_fish", "mosaic_sun2", "mosaic_flower", "mosaic_sun4", "mosaic_lizard")[k], d=0.2)
    notice(b, h.x(131.4), 10.4, 140.0, 13.0, 1.6, h.inward, "YOU BREAK IT, WE KEEP IT", d=0.2)
    # the roofs: parapets, a chimney each, tubs, the bridge from the terrace above
    _parapet(h, ((65.2, 76.0, 121.2, 122.2), (83.0, 96.8, 121.2, 122.2), (65.2, 66.2, 122.2, 149.8), (65.2, 96.8, 149.8, 150.8),
                 (95.8, 96.8, 122.2, 132.0), (95.8, 96.8, 139.0, 149.8)), ya, (ta, "#fff8ea"))
    _parapet(h, ((104.2, 133.8, 125.2, 126.2), (104.2, 105.2, 126.2, 132.0), (104.2, 105.2, 139.0, 153.8), (132.8, 133.8, 126.2, 153.8),
                 (104.2, 113.0, 153.8, 154.8), (121.0, 133.8, 153.8, 154.8)), yb, (tb, "#fff8ea"))
    for u, z, y, c in ((71.0, 145.0, ya, VERMILION), (128.0, 148.0, yb, TURQ), (110.0, 130.0, yb, LEMON)):
        shape(b, "mosaic_chimney", h.x(u), y + 5.0, z, 3.8, 10.0, 3.8, c, dec="mosaic_tile", m="metal")
        hghost(h, u - 1.4, u + 1.4, y, y + 9.4, z - 1.4, z + 1.4)
    for u, z, y, s in ((90.0, 127.0, ya, 1), (69.0, 126.0, ya, 2), (126.0, 130.0, yb, 3), (117.0, 146.0, yb, 4)):
        tub(b, h.x(u), z, y, 3.6, (COBALT, ORANGE, TURQ)[s % 3], ("orange", "bloom")[s % 2], s, 0.8)
    hbox(h, 76.0, 83.0, 11.2, 12.4, 86.0, 121.2, STONE_LIGHT, studs=True)
    hpaint(h, 77.5, 81.5, 86.0, 121.2, 12.4, "#ffffff", "mosaic_plate", cell=5.0, d=0.06)
    _parapet(h, ((76.0, 76.9, 86.0, 121.2), (82.1, 83.0, 86.0, 121.2)), 12.4, (TURQ, LEMON))
    for u in (77.2, 81.8):
        for z in (97.0, 114.6):
            tiled(hbox(h, u - 0.9, u + 0.9, 0.0, 11.2, z - 0.9, z + 0.9, STONE), "mosaic_stone")
    shape(b, "mosaic_arch", h.x(79.5), 7.2, 105.8, 15.8, 8.0, 5.6, STONE_LIGHT, yaw=math.pi / 2.0, dec="mosaic_stone")
    # from roof to roof, and down behind to the gardens
    hbox(h, 96.8, 100.6, ya - 0.2, ya + 0.9, 132.0, 139.0, STONE_LIGHT, studs=True)
    hbox(h, 100.6, 104.2, ya + 0.6, ya + 1.8, 132.0, 139.0, STONE_LIGHT, studs=True)
    hstairs(h, "z", 178.0, 154.8, 113.0, 121.0, 0.0, yb, STONE_LIGHT, 0.0, riser="all")
    for u in (112.0, 121.0):
        for k in range(4):
            tiled(hbox(h, u, u + 1.0, 0.0, yb * (k + 1) / 4.0 + 1.8, 178.0 - 5.8 * (k + 1), 178.0 - 5.8 * k, GROUT), "mosaic_candy")
    # the street's own furniture: stalls in the shade, trees, lamps
    for u, z, c, word in ((104.0, 100.0, MAGENTA, "TILES BY THE KILO"), (142.0, 104.0, TURQ, "ODD PLATES EVEN CUPS")):
        tiled(hbox(h, u - 4.4, u + 4.4, 0.0, 3.2, z - 1.6, z + 1.6, GROUT), "mosaic_candy")
        for du in (-4.2, 4.2):
            hbox(h, u + du - 0.2, u + du + 0.2, 3.2, 9.0, z + 1.2, z + 1.6, WOOD_DARK)
            hbox(h, u + du - 0.2, u + du + 0.2, 3.2, 8.0, z - 1.6, z - 1.2, WOOD_DARK)
        for k in range(5):
            b.box([h.x(u - 4.0 + 2.0 * k), 8.9, z], [2.0, 0.24, 4.6], (c, "#fff8ea")[k % 2], r=[-0.32, 0.0, 0.0], collide=False)
        notice(b, h.x(u), 7.2, z - 1.6, 8.0, 1.1, "z-", word, d=0.14)
        for k in range(6):
            tiled(hbox(h, u - 3.9 + 1.35 * k, u - 2.9 + 1.35 * k, 3.2, 4.1 + (k % 3) * 0.3, z - 0.8, z + 0.6, (TURQ, LEMON, ORANGE, COBALT, MAGENTA, "#fff8ea")[k]), "mosaic_tile")
    for u, z, s in ((91.0, 104.0, 1), (126.5, 116.5, 2), (150.0, 117.0, 3)):
        foot(b, h.x(u), z, 0.0, 5.0)
        orange_tree(b, h.x(u), z, 0.0, 1.35, s)
        shade(b, h.x(u), z - 1.0, 0.0, 7.0, 9.0, a=0.16)
    for u, z in ((68.0, 108.0), (114.0, 118.0), (134.0, 96.0)):
        lamp(b, h.x(u), z, 0.0, 11.0, (h.colour, LEMON, TURQ)[int(u) % 3])
    # the back gardens: a pergola, rows of lettuces with a wall round them
    for k in range(5):
        u = 138.0 + 9.2 * k
        for z in (160.0, 171.0):
            tiled(hbox(h, u - 0.8, u + 0.8, 0.0, 10.4, z - 0.8, z + 0.8, STONE), "mosaic_stone")
        hbox(h, u - 0.4, u + 0.4, 10.4, 11.2, 157.4, 173.6, WOOD)
        for j in range(2):
            clump(b, h.x(u + (j - 0.5) * 3.0), 11.7 + 0.5 * ((k + j) % 2), 161.6 + 7.8 * j, 10.0, 3.2, 9.4,
                  (MAGENTA, LEAF, "#c848d8", LEAF_LIGHT, "#ff6aa0")[(k * 2 + j) % 5], ("mosaic_petals", "mosaic_leafy")[(k * 2 + j) % 5 in (1, 3)], yaw=k + j)
        shade(b, h.x(u), 159.0, 0.0, 1.6, 9.0, a=0.14)
    hpaint(h, 134.0, 178.0, 161.0, 170.0, 0.0, "#ffffff", ("mosaic_plate", "mosaic_flower"), cell=9.0, d=0.06)
    for u in (70.0, 82.0, 94.0):
        cover(b, h.r(u - 3.6, u + 3.6, 158.0, 178.0), 0.0, 0.8, SOIL)
        for k in range(4):
            z = 160.8 + 4.8 * k
            clump(b, h.x(u - 1.7), 1.4, z, 2.6, 1.7, 2.6, (LEAF_LIGHT, "#a8d848")[k % 2], yaw=k)
            clump(b, h.x(u + 1.7), 1.4, z, 2.4, 1.6, 2.4, (("#8a4ac8", LEAF_LIGHT)[k % 2], VERMILION)[u == 82.0], yaw=k + 1)


# ================================================================ umbrellas
UMBRELLAS = ((182.0, 109.0, 12.0, 17.0, 0), (195.0, 107.0, 14.0, 19.0, 1), (204.0, 119.0, 11.6, 16.0, 2), (194.0, 130.0, 13.4, 18.0, 3), (181.0, 126.0, 11.4, 16.0, 4))


def _umbrellas(b, h: Half) -> None:
    """Five stone umbrellas nobody has ever managed to close.  The other
    outpost, right across the carrier's road home."""
    paint_c = (VERMILION, LEMON, ORANGE, MAGENTA, TURQ) if h.team == "red" else (COBALT, TURQ, LEMON, SKYBLUE, VIOLET)
    hpaint(h, 177.0, 207.0, 104.0, 134.0, 0.0, "#ffffff", ("mosaic_plate", "mosaic_sun2", "mosaic_plate", "mosaic_flower"), cell=10.0, d=0.07)
    for u, z, t, w, k in UMBRELLAS:
        shape(b, "mosaic_column", h.x(u), t / 2.0, z, 2.6, t, 2.6, GROUT, dec="mosaic_plate")
        hghost(h, u - 1.0, u + 1.0, 0.0, t, z - 1.0, z + 1.0)
        shape(b, "mosaic_cap", h.x(u), t + 2.6, z, w, 6.4, w, paint_c[k], dec="mosaic_tile", m="metal")
        hghost(h, u - w * 0.34, u + w * 0.34, t + 0.6, t + 3.8, z - w * 0.34, z + w * 0.34)
        b.sphere([h.x(u), t + 6.0, z], [1.5, 1.5, 1.5], GROUT, collide=False)
        shade(b, h.x(u), z - 1.0, 0.0, w * 0.7, 8.0, a=0.13)
    for du, dz in ((0.0, -5.0), (0.0, 5.0), (8.0, 0.0)):
        b.outpost(h.team, h.x(188.0 + du), 0.0, 118.0 + dz, h.yaw_in)
    bench(b, "x", 139.0, 177.0, 4, 1, 0.0, SERP, sgn=h.sx)
    tub(b, h.x(176.0), 100.5, 0.0, 4.0, TURQ, "bloom", 1)
    tub(b, h.x(174.5), 132.0, 0.0, 4.0, COBALT, "orange", 2)
    post(b, h.x(207.6), 106.0, 0.0, "UMBRELLAS: PLEASE LEAVE OPEN", 6.4, 2.6, "z-")


# ================================================================ promenade
def _promenade(b, h: Half) -> None:
    """Along the bottom of the park, the walk above the sea: a wavy
    balustrade, palms, a telescope that has seen better coins."""
    slab(b, h.r(62.0, 199.6, 184.0, 187.0), 1.3, 1.3, STONE_LIGHT, studs=True)
    slab(b, h.r(62.0, 199.6, 187.0, 214.0), 2.6, 2.6, EARTH, studs=True)
    slab(b, h.r(199.6, 202.4, 187.0, 214.0), 1.3, 1.3, STONE_LIGHT, studs=True)
    hpaint(h, 63.0, 199.0, 191.0, 201.0, 2.6, "#ffffff", (WAVES[h.team], "mosaic_plate"), cell=10.0, d=0.06)
    # the balustrade the whole width of the park, a hedge beyond it
    for u0, u1, y in ((62.0, 199.6, 2.6), (199.6, 298.0, 0.0)):
        hbox(h, u0, u1, y, y + 1.8, 210.6, 212.0, PLASTER)
        n = int(round((u1 - u0) / 10.0))
        for k in range(n):
            shape(b, "mosaic_wave", h.x(u0 + (u1 - u0) * (k + 0.5) / n), y + 2.7, 211.3, (u1 - u0) / n, 1.9, 1.6,
                  (TURQ, LEMON, COBALT, ORANGE)[k % 4], dec="mosaic_tile")
    for k, u in enumerate((74.0, 98.0, 122.0, 146.0, 170.0, 194.0)):
        palm(b, h.x(u), 206.0, 2.6, 17.0 + (k * 3 % 4), k + 1, shadow=12.0)
        foot(b, h.x(u), 206.0, 2.6)
    for u in (86.0, 134.0, 182.0):
        lamp(b, h.x(u), 189.6, 2.6, 11.0, (h.colour, LEMON, TURQ)[int(u) % 3])
        kit.bench(b, h.x(u), 203.6, along="x", colour=(TURQ, ORANGE)[int(u) % 4 // 2], y=2.6)
    for u in (110.0, 158.0):
        # the telescope: a tiled foot, an iron barrel tipped at the sea
        tiled(hbox(h, u - 1.0, u + 1.0, 2.6, 5.4, 207.0, 209.0, GROUT), "mosaic_candy")
        b.cyl([h.x(u), 6.4, 208.4], [1.1, 4.2, 1.1], IRON, r=[math.pi / 2.0 + 0.14, 0.0, 0.0], collide=False, material="metal")
        b.cyl([h.x(u), 6.1, 210.6], [1.4, 0.6, 1.4], LEMON, r=[math.pi / 2.0 + 0.14, 0.0, 0.0], collide=False, material="metal")
    # the grass round the tail, down to the balustrade
    cover(b, h.r(208.0, 262.0, 199.5, 209.6), 0.0, 1.0, LAWN, studs=True, material="grass")
    cover(b, h.r(268.0, 296.0, 188.0, 209.6), 0.0, 1.4, LAWN_DARK, studs=True, material="grass")
    for u, z, y, s in ((218.0, 204.0, 1.0, 1), (236.0, 205.0, 1.0, 2), (254.0, 203.0, 1.0, 3), (276.0, 198.0, 1.4, 4), (289.0, 204.0, 1.4, 5)):
        if s % 2:
            cypress(b, h.x(u), z, y, 17.0 + s)
        else:
            stone_pine(b, h.x(u), z, y, 14.0, 15.0, s)
    # the ground beyond, inside the edge of everything: hedge and flowers
    for k in range(21):
        u = 7.0 + 15.0 * k
        clump(b, h.x(u), 1.6, 221.0, 16.0, 7.0, 9.0, (LEAF, MAGENTA, LEAF_LIGHT, "#4fae5a", VIOLET)[k % 5],
              ("mosaic_leafy", "mosaic_petals")[k % 5 in (1, 4)], yaw=k)


# ============================================================== top terrace
def _tier(u: float, k: int) -> float:
    """The south edge of the ``k``-th almond terrace."""
    return (-171.0 + 5.0 * math.sin(u * 0.045), -187.0 + 5.0 * math.sin(u * 0.06 + 1.0), -201.0 + 3.0 * math.sin(u * 0.05 + 2.0))[k]


def _top_terrace(b, h: Half) -> None:
    """The almond terraces along the top: dry walls, blossom, a shepherd's
    stone hut, and the nest."""
    us = [26.0 + 22.7 * i for i in range(13)]
    tops = (LAWN, EARTH, LAWN_DARK)
    for a, c in zip(us, us[1:]):
        for k in range(3):
            ze = _tier((a + c) / 2.0, k)
            y = L3 + 1.8 * k
            slab(b, h.r(a, c, -214.0, ze - 0.8), y + 1.8, 1.8, tops[k], studs=True, material="grass" if k != 1 else "")
            hbox(h, a, c, y, y + 1.9, ze - 0.8, ze, STONE)
    for k, (u, z, s) in enumerate(((34.0, -180.0, 1.0), (52.0, -193.0, 1.1), (70.0, -178.0, 1.0), (88.0, -194.0, 1.2), (128.0, -178.0, 1.1), (146.0, -194.0, 1.0),
                                   (164.0, -177.0, 1.05), (182.0, -195.0, 1.1), (252.0, -178.0, 1.1), (270.0, -193.0, 1.0), (286.0, -178.0, 1.1),
                                   (108.0, -207.0, 1.1), (204.0, -207.0, 1.0), (62.0, -207.0, 1.0))):
        t = sum(1.8 for j in range(3) if z < _tier(us[0] + 22.7 * (int((u - us[0]) / 22.7) + 0.5), j) - 0.8)
        almond(b, h.x(u), z, L3 + t, s, k)
        shade(b, h.x(u), z - 0.8, L3 + t, 6.0 * s, 4.0, a=0.14)
    # the hut: rings of stone, each a little smaller, a doorway on its south side
    hu, hz = 108.0, -184.0
    for k in range(5):
        r = 6.6 - 1.1 * max(0, k - 2) - 0.2 * k
        y = L3 + 1.8 + 2.4 * k
        for piece in kit.ellipse_rects(h.x(hu), hz, r, r, 2.2, quant=0.5):
            for p in carve(piece, [h.r(hu - 2.6, hu + 2.6, hz, hz + 9.0)] + ([h.r(hu - 4.0, hu + 4.0, hz - 4.0, hz)] if k < 4 else []) if k < 4 else []):
                box(b, p[0], p[1], y, y + 2.4, p[2], p[3], (STONE, STONE_DARK)[k % 2])
    # dry walls and hives between the trees
    for u, z, w in ((46.0, -164.0, 12.0), (82.0, -164.0, 14.0), (140.0, -165.0, 14.0), (196.0, -163.0, 14.0), (248.0, -164.0, 14.0)):
        tiled(hbox(h, u - w / 2.0, u + w / 2.0, L3, L3 + 3.2, z - 1.0, z + 1.0, STONE), "mosaic_stone")
        clump(b, h.x(u + w * 0.2), L3 + 3.8, z, w * 0.5, 2.0, 3.0, (LEAF_LIGHT, MAGENTA)[int(u) % 4 // 2], ("mosaic_leafy", "mosaic_petals")[int(u) % 4 // 2])
    # the nest: a great basket of iron and stone with three eggs in it
    nu, nz = 226.0, -181.0
    y = L3 + 1.8
    for r0, r1, y0, y1, c in ((7.0, 9.4, 0.0, 1.5, WOOD_DARK), (7.8, 10.4, 1.5, 2.9, WOOD)):
        _ring(b, h.x(nu), nz, r0, r1, y + y0, y + y1, c, band=2.6)
    for k in range(26):
        a, up = k * math.tau / 13.0 + 0.1, k % 3
        rod(b, [h.x(nu) + math.sin(a) * (7.4 + up * 0.8), y + 0.9 + up * 0.8, nz + math.cos(a) * (7.4 + up * 0.8)],
            [h.x(nu) + math.sin(a + 0.9) * (9.8 + up * 0.7), y + 2.6 + up * 0.9, nz + math.cos(a + 0.9) * (9.8 + up * 0.7)], 0.7,
            (WOOD, WOOD_DARK, "#b8875a", "#a87444")[k % 4])
    post(b, h.x(212.0), -170.0, L3, "DO NOT DISTURB", 5.4, 2.2, "z+")


# ======================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    hx, hz, m = HALF[0], HALF[1], b.margin
    for sx in (-1, 1):
        ghost(b, sx * hx, sx * (hx + 2.0), 0.0, 130.0, -hz - m, hz + m)
    ghost(b, -hx, hx, 0.0, 130.0, -hz - 2.0, -hz)
    # (to the south it stands right behind the balustrade: you may lean on
    # that, and look, and not climb down into the hedge)
    ghost(b, -hx, hx, 0.0, 130.0, 212.0, hz + 2.0)


def _backdrop(b: kit.RelayArea) -> None:
    """The country round the park: the mountain behind it, hills either side,
    the city down in front and the sea going gold as far as it goes."""
    rng = random.Random(0xC17)
    greens = ("#6fae3e", "#5f9c3a", "#7ab848", "#4f8f3e")

    def lump(x0, x1, y0, y1, z0, z1, c, **kw):
        box(b, x0, x1, y0, y1, z0, z1, c, collide=False, **kw)
    # ---- the mountain
    tiers = ((-230.0, -292.0, 44.0), (-292.0, -352.0, 62.0), (-352.0, -424.0, 82.0), (-424.0, -524.0, 104.0), (-524.0, -650.0, 132.0))
    for t, (z0, z1, y) in enumerate(tiers):
        wide = 640.0 - 86.0 * t
        n = 14 - t
        for i in range(n):
            x0, x1 = -wide + 2 * wide * i / n, -wide + 2 * wide * (i + 1) / n
            off = abs((x0 + x1) / 2.0) / wide
            top = y - 30.0 * off * off * (1.0 + 0.3 * t) + rng.uniform(-3.0, 3.0)
            lump(x0, x1, -12.0 - t * 0.41 - i * 0.023, top, -660.0 + t * 0.7 + i * 0.13, z0 + 8.0 * math.sin(i * 1.3 + t), greens[(i + t) % 4], studs=False, material="grass")
            for k in range(2):
                x = rng.uniform(x0 + 6, x1 - 6)
                z = z0 - rng.uniform(16.0, 48.0)
                s = rng.uniform(1.0, 1.7)
                if abs(x + 132.0) < 14.0:
                    continue
                if (i + t + k) % 3 == 0:
                    clump(b, x, top + 4.0 * s, z, 15.0 * s, 13.0 * s, 15.0 * s, (PINE, "#3f8c50")[k % 2], yaw=k)
                else:
                    b.cone([x, top + 9.0 * s, z], [11.0 * s, 20.0 * s, 11.0 * s], (PINE, CYPRESS)[k % 2], collide=False)
    # the funicular's track, on its trestle, and a station at each end
    ax, z0, y0, z1, y1 = -132.0, -226.0, 47.0, -540.0, 149.0
    for dx in (-4.2, -2.0, 2.0, 4.2):
        rod(b, [ax + dx, y0, z0], [ax + dx, y1, z1], 0.5, IRON, material="metal")
    ln = math.hypot(z1 - z0, y1 - y0)
    b.box([ax, (y0 + y1) / 2.0 - 0.9, (z0 + z1) / 2.0], [11.0, 0.8, ln], "#c8a878", r=[math.atan2(y1 - y0, abs(z1 - z0)), 0.0, 0.0], collide=False)
    for k in range(9):
        f = (k + 0.5) / 9.0
        lump(ax - 3.6, ax + 3.6, y0 + (y1 - y0) * f - 46.0, y0 + (y1 - y0) * f - 0.6, z0 + (z1 - z0) * f - 1.2, z0 + (z1 - z0) * f + 1.2, STONE)
    lump(ax - 11.0, ax + 11.0, 38.0, 58.0, -238.0, -218.5, PLASTER)
    lump(ax - 12.5, ax + 12.5, 58.0, 60.0, -240.0, -217.5, TERRA)
    skin(b, "z+", -218.5, ax - 11.0, ax + 11.0, 41.4, 58.0, GROUT, "mosaic_azul", cell=5.5)
    board(b, ax, 46.6, -218.3, 7.0, 10.0, "z+", WOOD_DARK, "mosaic_iron", d=0.3, collide=False)
    notice(b, ax, 55.6, -218.3, 18.0, 2.6, "z+", "FUNICULAR", "#fff4de", "#a81e2a", d=0.4, collide=False)
    # up on the summit: the old fair, and a church no two of whose spires agree
    for x, w, t, c in ((40.0, 13.0, 40.0, STONE), (62.0, 10.0, 54.0, STONE_LIGHT), (80.0, 11.0, 46.0, STONE), (98.0, 8.0, 34.0, STONE_LIGHT)):
        shape(b, "mosaic_chimney", x, 128.0 + t / 2.0, -566.0, w, t, w, c, dec="mosaic_biscuit")
    lump(34.0, 104.0, 120.0, 146.0, -580.0, -568.0, STONE)
    for x, c in ((-40.0, VERMILION), (-18.0, LEMON), (4.0, TURQ)):
        shape(b, "mosaic_cap", x, 146.0, -560.0, 18.0, 13.0, 18.0, c, dec="mosaic_tile")
        b.cyl([x, 136.0, -560.0], [6.0, 16.0, 6.0], PLASTER, collide=False)
    # ---- hills either side, villas on them
    for sx in (-1, 1):
        for t, (x0, x1, y) in enumerate(((332.0, 404.0, 26.0), (404.0, 500.0, 48.0), (500.0, 640.0, 74.0))):
            for i in range(9):
                za = -270.0 + 62.0 * i
                drop = max(0.0, (za - 60.0) * 0.17)
                top = y - drop + rng.uniform(-3.5, 3.5) + (6.0 if za < -100 else 0.0)
                inner = x0 + 10.0 * math.sin(i * 1.7 + t)
                lump(*sorted((sx * inner, sx * (700.0 + t * 0.9 + i * 0.17))), -44.0 - t * 0.3 - i * 0.03, top, za + t * 0.7, za + 62.0 + t * 0.7 + 0.3, greens[(i + t + (sx > 0)) % 4], material="grass")
                if t < 2 and (i + t) % 2 == 0:
                    vx, vz = sx * (inner + 34.0), za + 30.0
                    lump(vx - 9.0, vx + 9.0, top - 2.0, top + 11.0, vz - 8.0, vz + 8.0, (PLASTER, "#ffe0b0", "#f6b890")[i % 3])
                    lump(vx - 10.4, vx + 10.4, top + 11.0, top + 12.6 + 0.1 * i, vz - 9.4, vz + 9.4, TERRA)
                    board(b, vx - sx * 9.0, top + 5.0, vz, 11.0, 8.0, "x-" if sx > 0 else "x+", PLASTER, "mosaic_windowl", d=0.3, collide=False)
                for k in range(2):
                    x, z = sx * (inner + rng.uniform(12.0, 62.0)), za + rng.uniform(6.0, 56.0)
                    s = rng.uniform(1.0, 1.6)
                    if k:
                        clump(b, x, top + 4.0 * s, z, 14.0 * s, 11.0 * s, 14.0 * s, (PINE, LEAF)[i % 2], yaw=i)
                    else:
                        b.cone([x, top + 10.0 * s, z], [6.0 * s, 22.0 * s, 6.0 * s], CYPRESS, collide=False)
    # ---- the slope below the gate, the city, the harbour
    for i, (za, zb, y) in enumerate(((230.0, 262.0, -7.0), (262.0, 304.0, -15.0), (304.0, 352.0, -23.0), (352.0, 430.0, -31.0))):
        lump(-700.0 - i, 700.0 + i, -48.0 - i * 0.3, y, za, zb, ("#7ab848", "#c8b070", "#d8bc84", "#e0c898")[i])
    lump(-330.0, 330.0, -6.0, -0.02, 230.0, 232.0, STONE)
    walls = ("#fff0d4", "#ffdcae", "#ffc89a", "#f6e2c0", "#ffd0b8", "#fbe8d8")
    for k in range(92):
        row = k % 4
        z = (250.0, 284.0, 328.0, 384.0)[row] + rng.uniform(-10.0, 12.0) * (1.0 + 0.5 * (row == 3))
        x = -640.0 + 1280.0 * ((k * 0.6180339) % 1.0)
        if abs(x) < 17.0:
            continue
        y = (-7.0, -15.0, -23.0, -31.0)[row]
        w, d = rng.uniform(13.0, 24.0), rng.uniform(12.0, 20.0)
        t = rng.uniform(8.0, 15.0) + 5.0 * row
        tiled(b.box([x, y - 1.5 + t / 2.0, z], [w, t + 3.0, d], walls[k % 6], collide=False), "mosaic_city")
        b.box([x, y + t + 0.6, z], [w + 1.4, 1.4, d + 1.4], (TERRA, "#e08a50", "#c86038")[k % 3], collide=False)
    for k in range(26):
        x = -620.0 + 1240.0 * ((k * 0.7548777) % 1.0)
        if abs(x) > 18.0:
            clump(b, x, 0.0 - (k % 3) * 9.0, 246.0 + (k % 3) * 42.0, 15.0, 13.0, 15.0, (LEAF, PINE, LEAF_LIGHT)[k % 3], yaw=k)
    # the avenue down to the harbour, dead on the middle line, and its lamps
    for i, (za, zb, y) in enumerate(((232.0, 262.0, -7.0), (262.0, 304.0, -15.0), (304.0, 352.0, -23.0), (352.0, 430.0, -31.0))):
        lump(-9.0, 9.0, y - 1.0, y + 0.25, za, zb - 0.3, "#f4e2bc")
        for sx in (-1, 1):
            for z in (za + 8.0, zb - 8.0):
                b.cyl([sx * 11.5, y + 5.0, z], [0.7, 10.0, 0.7], IRON, collide=False)
                b.sphere([sx * 11.5, y + 10.4, z], [2.4, 2.4, 2.4], LAMP, material="neon", collide=False)
    # the mole and the lighthouse on the end of it
    lump(120.0, 300.0, -44.0, -36.0, 470.0, 480.0, STONE)
    lump(120.0, 132.0, -44.3, -35.8, 430.0, 470.0, STONE)
    for k in range(4):
        b.cyl([292.0, -32.0 + 9.0 * k, 475.0], [9.0 - k, 9.0, 9.0 - k], ("#fff4de", VERMILION)[k % 2], collide=False)
    b.sphere([292.0, 3.0, 475.0], [5.0, 5.0, 5.0], LAMP, material="neon", collide=False)
    shape(b, "mosaic_cap", 292.0, 6.4, 475.0, 10.0, 5.0, 10.0, COBALT, dec="mosaic_tile")
    # the sea, brighter and warmer the further out, until it is the sky
    for i, (za, zb, c) in enumerate(((430.0, 500.0, "#2f9ec8"), (500.0, 570.0, "#58a8c4"), (570.0, 640.0, "#8cb2b8"), (640.0, 710.0, "#c4bca4"), (710.0, 788.0, "#f0c08c"))):
        lump(-900.0, 900.0, -46.0, -40.0 - 0.02 * i, za, zb, c)
    for i, (za, zb, w) in enumerate(((430.0, 500.0, 26.0), (500.0, 570.0, 40.0), (570.0, 640.0, 58.0), (640.0, 710.0, 80.0), (710.0, 788.0, 110.0))):
        lump(-w, w, -40.1, -39.7 + 0.01 * i, za + 0.2, zb - 0.2, ("#ffd890", "#ffdc9a", "#ffe0a4", "#ffe2ac", "#ffe4b0")[i], alpha=0.5)


# ===================================================================== life
def _ripple(b, h: Half) -> List[List[float]]:
    """Where a dragon's loose tiles lie, and how far along it each is (0 at
    the root of the tail, 1 at the nose): the client lifts them in a wave."""
    spots = []
    for z0, z1, y in back_treads():
        s1, s2 = max(y - 5.0, 17.4), max(y - 11.0, 16.0)
        for u, top in ((264.0, s2), (268.0, s1), (292.0, s1), (296.0, s2)):
            spots.append((u, top, (z0 + z1) / 2.0))
    spots += [(u, CROWN, z) for u in (252.0, 258.0) for z in (-17.0, -12.0, 12.0, 17.0)]
    spots += [(u, 44.0, z) for u in (218.0, 223.0) for z in (-4.4, 4.4)]
    spots += [(u, 42.0, z) for u in (206.0, 210.0) for z in (-12.0, -7.0, 7.0, 12.0)]
    spots += [(201.0, 41.0, z) for z in (-9.6, -4.8, 0.0, 4.8, 9.6)]
    spots += [(u, 22.6, side * z) for u in (214.0, 226.0, 238.0, 250.0) for side in (-1, 1) for z in (34.6, 39.4)]
    out = []
    for u, y, z in spots:
        along = (141.0 - z) / 185.0 if z > 21.0 and u > 260.0 else 0.66 + (262.0 - min(u, 262.0)) / 64.0 * 0.34
        x, yy, zz = b.at(h.x(u), y, z)
        out.append([x, round(yy + 0.02, 3), zz, round(along, 3)])
    return out


def _life(b: kit.RelayArea) -> None:
    """Everything that moves (static/js/worlds/blackout_relay/mosaic.js)."""
    b.rig("mosaic_sardana", 0.0, PLAZA, -31.0, n=12, r=8.2)
    b.rig("mosaic_cobla", 0.0, PLAZA + 1.4, 34.0)
    b.rig("mosaic_castell", 0.0, L2 + 1.2, -92.0)
    b.rig("mosaic_giants", 0.0, 0.0, 138.0)
    b.rig("mosaic_cascade", 0.0, 0.0, 72.0)
    b.rig("mosaic_cistern", 0.0, -5.7, 0.0, water=WATER_Y)
    b.rig("mosaic_crane", 0.0, 92.0, -187.0, bed_p=[0.0, 68.4, -179.1])
    b.rig("mosaic_sea", 0.0, -40.0, 432.0, l_p=[292.0, 3.0, 475.0])
    b.rig("mosaic_aerostat", 0.0, 128.0, 0.0)
    b.rig("mosaic_summit", -132.0, 48.0, -226.0, a_p=[-132.0, 48.4, -230.0], q=[-132.0, 149.4, -538.0], w_p=[-104.0, 130.0, -560.0])
    b.rig("mosaic_salamander", 0.0, L1, 66.0, pts=[b.at(x, L1, z) for x, z in (
        (-40.0, 67.4), (-18.0, 67.0), (-2.0, 68.0), (17.0, 67.2), (36.0, 68.0), (44.0, 67.0), (57.0, 67.6), (-56.0, 67.8))])
    # strings of lanterns: across the plaza, over the gate court
    def run(x0, y0, z0, x1, y1, z1, drop, n):
        return [b.at(x0, y0, z0), b.at(x1, y1, z1), drop, n]
    top = PLAZA + 12.6
    b.rig("mosaic_lanterns", 0.0, PLAZA, 0.0, r=80.0, runs_=[
        run(-18.5, top, -18.5, 18.5, top, -18.5, 3.0, 7), run(-18.5, top, 18.5, 18.5, top, 18.5, 3.0, 7),
        run(-18.5, top, -18.5, -18.5, top, 18.5, 3.0, 7), run(18.5, top, -18.5, 18.5, top, 18.5, 3.0, 7),
        run(-18.5, top, -18.5, -46.0, PLAZA + 11.0, -46.0, 3.0, 7), run(18.5, top, -18.5, 46.0, PLAZA + 11.0, -46.0, 3.0, 7),
        run(-18.5, top, 18.5, -12.0, PLAZA + 11.0, 48.0, 2.0, 5), run(18.5, top, 18.5, 12.0, PLAZA + 11.0, 48.0, 2.0, 5),
        run(-12.0, PLAZA + 11.0, 48.0, -46.0, PLAZA + 11.0, 46.0, 2.6, 6), run(12.0, PLAZA + 11.0, 48.0, 46.0, PLAZA + 11.0, 46.0, 2.6, 6)])
    b.rig("mosaic_lanterns", 0.0, 0.0, 135.0, r=70.0, runs_=[
        run(-27.0, 11.0, 110.0, 27.0, 11.0, 110.0, 2.6, 11), run(-27.0, 11.0, 160.0, 27.0, 11.0, 160.0, 2.6, 11)])
    things = {"red": ("piano", "bicycle", "hat", "canoe", "shoe", "homework"), "blue": ("anchor", "bath", "umbrella", "tuba", "clock", "message")}
    for h in halves(b):
        red = h.team == "red"
        origin = [0.0, 0.0, 0.0]
        b.rig("mosaic_dragon", h.x(206.0), 40.0, 0.0, team=h.team, sx=h.sx, o_p=origin, pts=_ripple(b, h))
        b.rig("mosaic_heart", h.x(279.5), 8.6, 82.0, yaw=0.0 if red else math.pi, team=h.team)
        for (u, z, w), what in zip(SWALLOWED, things[h.team]):
            b.rig("mosaic_swallowed", h.x(u), 2.8, z, yaw=h.yaw_in if u > 280 else h.yaw_out, what=what)
        b.rig("mosaic_fount", h.x(121.0), L1, 0.0, team=h.team)
        b.rig("mosaic_pottery", h.x(117.0), 0.0, 54.0, sx=h.sx, o_p=origin)
        b.rig("mosaic_smoke", h.x(117.0), 34.0, 56.0, pts=[b.at(h.x(u), _roof_y(u) + t + 1.4, z) for u, z, t, w, c in CHIMNEYS])
        # wings: parakeets between the palms and round the empty cage, doves round their tower
        b.rig("mosaic_flock", h.x(150.0), L1 + 24.0, -6.0, n=9, r=24.0,
              perch=[b.at(h.x(236.0 + du), L2 + y, -116.0 + dz) for du, y, dz in ((-7.0, 11.6, 10.0), (3.0, 11.6, -10.0), (10.0, 11.6, 4.0), (1.6, 10.0, 1.0))])
        b.rig("mosaic_flock", h.x(191.0), L2 + 25.0, -112.0, kindof="dove", n=10, r=15.0,
              perch=[b.at(h.x(191.0) + math.sin(a) * 12.6, L2 + 13.8, -112.0 + math.cos(a) * 12.6) for a in (0.3, 1.4, 2.9, 4.4, 5.2)])
        b.rig("mosaic_balloons", h.x(79.0), L1, -10.4, yaw=h.yaw_in, n=9)
        b.rig("mosaic_washing", h.x(100.0), 15.0, 120.0, a_p=[h.x(100.0), 14.6, 88.4], q=[h.x(104.7), 17.4, 125.7], n=10, seed=2 + h.sx)
        b.rig("mosaic_washing", h.x(81.0), ya_roof() + 8.0, 136.0, a_p=[h.x(71.0), ya_roof() + 8.6, 145.0], q=[h.x(92.0), ya_roof() + 5.4, 127.0], n=7, seed=5 + h.sx)
        b.rig("mosaic_sprinkler", h.x(74.0), L1 + 1.0, 54.5)
        b.rig("mosaic_frogs", h.x(118.0), 9.0, -40.0, pts=[b.at(h.x(u), y, z) for u, y, z in (
            (106.0, 9.12, -45.0), (112.6, 9.12, -38.0), (118.0, 9.4, -36.0), (125.0, 9.12, -42.0), (130.0, 9.12, -36.4), (118.0, 9.4, -46.0), (104.0, 9.12, -36.0))])
        b.rig("mosaic_swans", h.x(POND[0]), -0.35, POND[1])
        b.rig("mosaic_eggs", h.x(226.0), L3 + 1.8, -181.0, team=h.team)
        b.rig("mosaic_blossom", h.x(150.0), L3, -186.0, pts=[b.at(h.x(u), L3 + 2.0, z) for u, z in (
            (34.0, -180.0), (52.0, -193.0), (70.0, -178.0), (88.0, -194.0), (128.0, -178.0), (146.0, -194.0), (164.0, -177.0), (182.0, -195.0), (252.0, -178.0), (270.0, -193.0))])
        # company: along the promenade, on the theatre's steps, by the escalator
        lo, hi = h.x(66.0), h.x(200.0)
        b.rig("mosaic_people", h.x(133.0), 2.6, 196.0, mode="stroll", x0=lo, x1=hi, n=7, wide=7.0, seed=3 + h.sx, r=80.0)
        b.rig("mosaic_people", h.x(110.0), 0.0, 96.0, mode="stroll", x0=h.x(66.0), x1=h.x(154.0), n=4, wide=3.0, seed=7 + h.sx, r=60.0)
        seats = []
        for k, (u, row) in enumerate(((34.0, 3), (39.0, 4), (46.0, 3), (52.0, 5), (43.0, 5), (58.0, 4), (31.0, 5), (55.0, 2), (26.0, 4))):
            z = _seat(u, row + 1) + 0.9
            seats.append(b.at(h.x(u), L2 + 1.5 * row, z) + [round(math.atan2(-h.x(u), -92.0 - z), 3)])
        b.rig("mosaic_people", h.x(44.0), L2 + 6.0, -112.0, mode="seats", pts=seats, seed=5 + h.sx, r=40.0)
        b.rig("mosaic_people", h.x(160.4), L1 + 1.33, -51.2, yaw=math.pi, mode="wait")
        b.rig("mosaic_cat", h.x(33.0 if red else 24.0), PLAZA + 4.0, 55.6 if red else 51.6, yaw=math.pi if red else math.pi + 0.4)
        b.rig("mosaic_lanterns", h.x(110.0), 0.0, 104.0, r=60.0, runs_=[
            run(h.x(68.0), 11.0, 108.0, h.x(114.0), 11.0, 118.0, 3.0, 9), run(h.x(114.0), 11.0, 118.0, h.x(134.0), 11.0, 96.0, 2.4, 6)])
        b.rig("mosaic_lanterns", h.x(125.0), L1, 0.0, r=70.0, runs_=[
            run(h.x(95.5), L1 + 10.5, -10.4, h.x(95.5), L1 + 10.5, 10.4, 1.4, 5), run(h.x(146.5), L1 + 10.5, -10.4, h.x(146.5), L1 + 10.5, 10.4, 1.4, 5),
            run(h.x(164.0), L1 + 10.5, -10.4, h.x(164.0), L1 + 10.5, 10.4, 1.4, 5)])


def ya_roof() -> float:
    """The bakery's roof terrace."""
    return 12.6


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the Hall of a Hundred Columns"), (0, 34, "the bandstand on the plaza"), (0, -100, "the theatre"),
                       (0, -187, "the unfinished tower"), (0, 88, "the water stair"), (0, 180, "the gate")):
        b.landmark(float(x), float(z), name)
    for h in halves(b):
        who = "Foc" if h.team == "red" else "Mar"
        for u, z, name in ((230, 0, "%s's jaws" % who), (280, 80, "%s's belly" % who), (236, 160, "%s's tail pond" % who),
                           (268, -90, "the high viaduct (%s side)" % h.team), (285, -44, "%s's dish" % who)):
            b.landmark(h.x(u), float(z), name)
        for u, z, name in ((121, 0, "the lizard fountain"), (117, 56, "the chimney garden"), (166, 48, "the knoll"), (118, -40, "the lily garden"),
                           (110, -114, "the cactus garden"), (191, -112, "the dovecote"), (190, 118, "the umbrellas"), (81, 136, "the bakery"),
                           (119, 140, "the plate shop"), (165, -62, "the stair street"), (45, 175, "the gatehouse"), (130, 200, "the promenade"),
                           (226, -181, "the nest"), (110, -184, "the almond terraces")):
            b.landmark(h.x(u), float(z), "%s (%s side)" % (name, h.team))
    b.camera(-128.0, 30.0, 34.0, -232.0, 34.0, -2.0)
    b.camera(0.0, 66.0, 196.0, 0.0, 18.0, 0.0)
    b.camera(-40.0, 47.0, -58.0, 20.0, 24.0, 60.0)
    b.camera(120.0, 60.0, 120.0, 262.0, 24.0, 30.0)
    b.camera(0.0, 70.0, -196.0, 0.0, 14.0, 60.0)
