"""The Clay Legion -- dawn in the great dig hall over a buried army.

A hall the size of a hangar, roofed in steel arches and skylights, built
over the pits where a terracotta army has stood in its trenches for two
thousand years.  Both teams muster in the conservation lab in the middle,
red out of the west wing, blue out of the east, among the half-mended
soldiers on the benches; the visitors' gallery runs over the lab's roof
from wall to wall.  Each half is a pit: long trenches between rammed-earth
walls, the files of warriors in them, horses and chariots, scaffolds and a
plank walkway -- and beyond it, sunk on its own, the command post, where
the general's chariot stands by the flag.  Out through the great doors are
the loess terraces, the persimmon orchards and the emperor's burial mound.

Layout (red to the west; mirrored about x = 0)::

    z +200 ..... the burial mound, the persimmon orchards (outside) ........
    z +120 ===== the hall's north wall (a door near the middle) =============
    z +109  the RESTORATION WORKSHOP (outpost) on the visitors' walk
    z  +88  -------------------- the pit's railing ---------------------
    z    0  LAB (relay) | the PIT: trenches of warriors | COMMAND POST (flag) | doors | terraces
    z  -88  -------------------- the pit's railing ---------------------
    z -120 ===== the hall's south wall ======================================
    z -140  the TOOL SHED (outpost), the coach, the loess fields (outside)

Under it all runs the old tomb drain, from the lab's cellar stairs beneath
the pit to a stair up into each command post.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import Half, carve, halves, rect, room_walls, slab, strip_light

HALF = (290.0, 200.0)
SKY = {"top": "#3a4a78", "horizon": "#f2b48a", "sun": [-0.6, 0.45, -0.35],
       "clouds": 0.3, "tint": "#fff0e0"}
AMBIENT = "#b8aaa0"
GROUND = "#c8a070"
FOG = 900.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
CLAY = ("#b8643a", "#c97a4a", "#a45a34", "#b8704a")
LOESS = "#c8a070"
LOESS_DARK = "#b08a5a"
EARTH = "#a8845a"
BRICK = "#8e8c8a"
BRICK_DARK = "#767472"
FLOOR = "#9a9894"
STEEL = "#8a8f96"
STEEL_DARK = "#5a5f66"
CINNABAR = "#c43a2a"
LACQUER = "#1e1a1a"
JADE = "#4aa880"
WOOD = "#8a6a42"
WOOD_DARK = "#6a4a2a"
WHITE = "#f2f0ea"
GLASS = "#dceaf4"
PERSIMMON = "#f2802a"
LEAF = "#5a7a3a"

# ------------------------------------------------------------------ layout
HALL = (240.0, 120.0)
HALL_WALL = 28.0
LAB = (52.0, 30.0)
WING_X = (22.0, 52.0)
LAB_H = 12.0
GALLERY_Y = 13.4
PIT = (64.0, 196.0, -88.0, 88.0)
PIT_D = 9.0
PART_Z = (12.0, 32.0, 52.0, 72.0)
PART_X = (76.0, 184.0)
CUT = (196.0, 204.0, -6.0, 6.0)          # the trench into the command post
CP = (204.0, 236.0, -24.0, 24.0)
FLAG = (214.0, 0.0)
TUN_Z = (-6.0, 4.0)
T_FLOOR = -22.0
T_CEIL = -13.0
CP_HOLE = (226.0, 236.0, 10.0, 24.0)    # where the drain's stair comes up
WORKSHOP = (120.0, 152.0, 98.0, 120.0)
SHED = (120.0, 146.0, -150.0, -130.0)
SIDE_DOOR = (30.0, 46.0)
END_DOORS = ((-76.0, -40.0), (40.0, 76.0))
WALL_LOW = 6.0
WALL_GLASS = 34.0
R_ARC = 255.0                             # the roof: an arc through the wall tops
ARC_C = HALL_WALL - math.sqrt(R_ARC ** 2 - HALL[1] ** 2)


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, z0, z1, c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def _placed(b, r):
    """A rectangle of the area's own given to a rig in the world's
    coordinates (the relay's rig() only moves points under q and *_p)."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


def dig(b, area, depth, floor, wall, holes=(), open_sides=()):
    """A pit dug into the ground: its floor ``depth`` down (holed where a
    stair comes up through it), its sides lined below the soil."""
    x0, x1, z0, z1 = area
    for piece in carve(area, list(holes)):
        slab(b, piece, -depth, 3.0, floor, studs=True)
    t = 0.8
    if "z-" not in open_sides:
        box(b, x0 - t, x1 + t, -depth, -6.0, z0 - t, z0, wall)
    if "z+" not in open_sides:
        box(b, x0 - t, x1 + t, -depth, -6.0, z1, z1 + t, wall)
    if "x-" not in open_sides:
        box(b, x0 - t, x0, -depth, -6.0, z0, z1, wall)
    if "x+" not in open_sides:
        box(b, x1, x1 + t, -depth, -6.0, z0, z1, wall)


def warrior(h: Half, x, z, y, k, kneel=False, head=True):
    """A terracotta warrior on his little plinth: robe, armour, head --
    solid, and as tall as you."""
    c = CLAY[k % len(CLAY)]
    a = CLAY[(k + 1) % len(CLAY)]
    if kneel:
        h.box(x, y + 1.1, z, 2.0, 2.2, 2.2, c)
        h.box(x, y + 3.1, z, 2.0, 1.8, 1.5, a)
        if head:
            h.box(x, y + 4.6, z, 1.1, 1.2, 1.1, c)
        return
    h.box(x, y + 0.2, z, 2.2, 0.4, 2.0, "#9a5a38")
    h.box(x, y + 2.0, z, 1.8, 3.2, 1.5, c)
    h.box(x, y + 4.6, z, 2.2, 2.0, 1.6, a)
    if head:
        h.box(x, y + 6.15, z, 1.1, 1.1, 1.1, c)


def horse(h: Half, x, z, y, k):
    """A clay horse in harness, solid, facing the lab."""
    c = CLAY[(k + 2) % len(CLAY)]
    h.box(x, y + 1.4, z, 4.8, 2.8, 1.6, c)
    h.box(x, y + 3.7, z, 6.0, 1.8, 2.2, c)
    h.box(x - 3.6, y + 5.0, z, 1.4, 2.4, 1.2, c)


def chariot(b, h: Half, x, z, y, colour=LACQUER, canopy=False):
    """A war chariot: its box, its big spoked wheels, and for the general a
    parasol over it."""
    h.box(x, y + 2.4, z, 4.0, 1.6, 3.6, colour)
    for dz in (-2.3, 2.3):
        h.cyl(x, y + 2.4, z + dz, 4.8, 0.5, 4.8, colour, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    h.box(x - 3.4, y + 2.6, z, 2.8, 0.4, 0.5, colour)
    if canopy:
        h.cyl(x, y + 5.6, z, 0.3, 4.8, 0.3, WOOD_DARK)
        b.add("hemi", [h.x(x), y + 8.6, z], [7.0, 1.6, 7.0], CINNABAR, collide=False)


def tree(b, x, z, y, s=1.0, fruit=True):
    """A persimmon tree, its fruit hanging on after the leaves."""
    b.cyl([x, y + 2.5 * s, z], [1.0 * s, 5.0 * s, 1.0 * s], "#5a4030")
    b.sphere([x, y + 7.0 * s, z], [8.0 * s, 5.0 * s, 8.0 * s], LEAF, collide=False)
    if fruit:
        for k in range(5):
            a = k * 1.25
            b.sphere([x + math.cos(a) * 3.3 * s, y + 6.2 * s + (k % 2) * 1.2, z + math.sin(a) * 3.3 * s],
                     [1.0, 1.0, 1.0], PERSIMMON, collide=False)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the conservation lab", 60.0)
    b.intro = ["The Clay Legion -- dawn in the great dig hall over a buried army.",
               "Muster in the conservation lab in the middle; the flags are in the sunken command "
               "posts beyond the pits, beside the generals' chariots.",
               "The old tomb drain runs from the lab's cellar stairs beneath the pits to a stair up "
               "into each command post."]
    b.extra.update({"accent": "#e0703a", "weather": "dust"})
    holes = []
    for h in halves(b):
        holes += [h.r(*PIT), h.r(*CP), h.r(*CUT), h.r(4.0, 18.0, *TUN_Z)]
    kit.ground(b, LOESS, soil="#8a6a4a", holes=holes, material="")
    _hall(b)
    _roof(b)
    _lab(b)
    for h in halves(b):
        _wing(b, h)
        _tunnel(b, h)
        _pit(b, h)
        _warriors(b, h)
        _command(b, h)
        _workshop(b, h)
        _shed(b, h)
        _outside(b, h)
    _mound(b)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# ==================================================================== hall
def _hall(b: kit.RelayArea) -> None:
    """The hall's walls of grey brick: high windows, the great doors at the
    ends, a door in each long side near the middle; the gables up into the
    arch of the roof; the visitors' floor of grey brick inside."""
    hx, hz = HALL
    t = 2.0
    gaps = sorted([(-SIDE_DOOR[1], -SIDE_DOOR[0], 14.0), (SIDE_DOOR[0], SIDE_DOOR[1], 14.0)])
    for sz in (-1, 1):
        kit.wall(b, "x", sz * (hz + t / 2.0), t, -hx - t, hx + t, 0.0, HALL_WALL, BRICK, gaps=gaps)
    for sx in (-1, 1):
        kit.wall(b, "z", sx * (hx + t / 2.0), t, -hz, hz, 0.0, HALL_WALL,
                 BRICK, gaps=[(a, c, 22.0) for a, c in END_DOORS])
        # the gable, stepped up under the arch
        y = HALL_WALL
        while y < R_ARC + ARC_C - 2.0:
            top = min(y + 5.0, R_ARC + ARC_C - 1.0)
            half = math.sqrt(max(0.0, R_ARC ** 2 - (top - ARC_C) ** 2))
            lo, hi = sorted((sx * hx, sx * (hx + t)))
            box(b, lo, hi, y, top, -half, half, BRICK_DARK)
            y = top
    # the long walls' high windows and the red bands of the visitor signs
    for sz in (-1, 1):
        zz = sz * hz
        facing = "z-" if sz > 0 else "z+"
        for k in range(-7, 8):
            x = k * 30.0
            if abs(abs(x) - (SIDE_DOOR[0] + SIDE_DOOR[1]) / 2.0) < 14.0:
                continue
            panel(b, x, 17.0, zz, 10.0, 8.0, facing, "#3a4a5a", decal="claylegion_window")
        for xa, xb in ((-hx, -SIDE_DOOR[1]), (-SIDE_DOOR[0], SIDE_DOOR[0]), (SIDE_DOOR[1], hx)):
            panel(b, (xa + xb) / 2.0, 10.0, zz, xb - xa, 1.2, facing, CINNABAR)
    # the visitors' floor: grey brick laid over the loess inside the hall
    for h in halves(b):
        for piece in carve(h.r(0.0, hx, -hz, hz), [h.r(*PIT), h.r(*CP), h.r(*CUT),
                                                    h.r(0.0, LAB[0], -LAB[1], LAB[1]),
                                                    h.r(4.0, 18.0, *TUN_Z)]):
            slab(b, piece, 0.06, 0.06, FLOOR, collide=False)
    # the gantry crane's rails along the long walls
    for sz in (-1, 1):
        lo, hi = sorted((sz * (hz - 2.0), sz * hz))
        box(b, -hx, hx, 23.0, 24.0, lo, hi, STEEL_DARK)


def _roof(b: kit.RelayArea) -> None:
    """The roof: steel arches every thirty, panels between them, a band of
    skylights down the crown (all of it out of reach, so all of it light)."""
    hx, hz = HALL
    n = 10
    phi0 = math.asin(hz / R_ARC)
    pts = []
    for i in range(n + 1):
        phi = -phi0 + 2.0 * phi0 * i / n
        pts.append((R_ARC * math.sin(phi), ARC_C + R_ARC * math.cos(phi)))
    for i in range(n):
        (za, ya), (zb, yb) = pts[i], pts[i + 1]
        zm, ym = (za + zb) / 2.0, (ya + yb) / 2.0
        L = math.hypot(zb - za, yb - ya)
        a = -math.atan2(yb - ya, zb - za)
        for k in range(17):
            x = -hx + k * 30.0
            b.box([x, ym - 1.0, zm], [1.4, 2.0, L + 0.6], STEEL, collide=False, r=[a, 0.0, 0.0])
        sky = 3 <= i <= 6
        for k in range(16):
            x = -hx + 15.0 + k * 30.0
            b.box([x, ym + 0.3, zm], [28.6, 0.4, L], GLASS if sky else "#6a6e74", collide=False,
                  r=[a, 0.0, 0.0], **({"alpha": 0.35, "material": "glass"} if sky else {}))
    box(b, -hx, hx, R_ARC + ARC_C - 1.0, R_ARC + ARC_C + 0.6, -1.0, 1.0, STEEL_DARK, collide=False)


# ===================================================================== lab
def _lab(b: kit.RelayArea) -> None:
    """The conservation lab: the atrium in the middle with its benches of
    half-mended soldiers, the gong, the drain's stairs; the roof is the
    visitors' gallery, and its bridges run out to the long walls."""
    lx, lz = LAB
    area = rect(-WING_X[0], WING_X[0], -lz, lz)
    room_walls(b, area, 2.0, 0.0, LAB_H, "#e8e4dc", sides=("z-", "z+"),
               doors={"z-": [(-8.0, 8.0, 10.0)], "z+": [(-8.0, 8.0, 10.0)]})
    slab(b, rect(-lx, lx, -lz, lz), GALLERY_Y, GALLERY_Y - LAB_H, "#c8c4bc", studs=True)
    strip_light(b, 0.0, 0.0, LAB_H, 50.0, "z", "#f4f8ff")
    kit.board_letters(b, 0.0, LAB_H - 2.6, -lz, "CONSERVATION", 1.6, "#2a2a2a", WHITE,
                      facing="z-", solid=False, depth=0.12)
    # the benches: soldiers in pieces, a head on a stand, a torso on its back
    for sx in (-1, 1):
        x = sx * 11.0
        box(b, *sorted((x - 3.0, x + 3.0)), 0.0, 3.0, 12.0, 24.0, "#d8d0c4", studs=True)
        b.box([x, 3.6, 15.0], [1.8, 1.2, 1.6], CLAY[0])
        b.box([x, 3.55, 20.0], [2.2, 1.1, 3.4], CLAY[1])
        b.box([x, 2.0, -20.0], [3.0, 4.0, 3.0], "#d8d0c4")
        b.box([x, 4.6, -20.0], [1.1, 1.2, 1.1], CLAY[2])
    b.box([0.0, 1.0, -24.0], [8.0, 2.0, 3.0], "#4a4a52", studs=True)
    b.rig("claylegion_screens", 0.0, 2.0, -24.0, n=3)
    b.rig("claylegion_gong", 0.0, 0.0, 24.0)
    b.box([0.0, 0.3, 24.0], [6.0, 0.6, 3.0], WOOD_DARK)
    # the gallery's glass parapet round the roof, and its bridges
    t = 0.5
    for z0, z1 in ((-lz, -lz + t), (lz - t, lz)):
        for xa, xb in ((-lx, -27.0), (-22.0, -8.0), (8.0, 22.0), (27.0, lx)):
            box(b, xa, xb, GALLERY_Y, GALLERY_Y + 1.2, z0, z1, GLASS, alpha=0.4, material="glass")
    for x0, x1 in ((-lx, -lx + t), (lx - t, lx)):
        box(b, x0, x1, GALLERY_Y, GALLERY_Y + 1.2, -lz + t, lz - t, GLASS, alpha=0.4, material="glass")
    hz = HALL[1]
    for sz in (-1, 1):
        z0, z1 = sorted((sz * lz, sz * hz))
        box(b, -8.0, 8.0, LAB_H, GALLERY_Y, z0, z1, "#c8c4bc", studs=True)
        for xa, xb in ((-8.0, -7.5), (7.5, 8.0)):
            box(b, xa, xb, GALLERY_Y, GALLERY_Y + 1.2, z0, z1, GLASS, alpha=0.4, material="glass")
        for zz in (60.0, 92.0):
            for xs in (-1, 1):
                lo, hi = sorted((xs * 5.0, xs * 7.0))
                box(b, lo, hi, 0.0, LAB_H, sz * zz - 1.0, sz * zz + 1.0, STEEL)
        b.box([0.0, LAB_H - 1.2, sz * 75.0], [15.8, 2.4, 0.4], CINNABAR,
              decal=kit.sign_decal("PIT ONE", CINNABAR, WHITE, 6.6))


def _wing(b, h: Half) -> None:
    """A wing of the lab: the team's muster hall among crates of finds and
    racks of tools, the stairs up the outside to the gallery."""
    x0, x1 = WING_X
    lz = LAB[1]
    room_walls(b, h.r(x0, x1, -lz, lz), 3.0, 0.0, LAB_H, "#e8e4dc",
               doors={h.outward: [(-7.0, 7.0, 10.0)],
                      h.inward: [(-26.0, -16.0, 9.0), (16.0, 26.0, 9.0)]})
    for z0, z1 in ((-lz, -lz + 2.0), (lz - 2.0, lz)):
        hbox(h, 20.0, x0, 0.0, LAB_H, z0, z1, "#e8e4dc")
    strip_light(b, h.x(37.0), 0.0, LAB_H, 50.0, "z", "#f4f8ff")
    for i in range(3):
        for zz in (-18.0, 18.0):
            b.muster(h.team, h.x(29.5 + 7.5 * i), 0.0, zz, h.yaw_out)
    h.sign(x1 - 3.36, 8.0, 18.0, 10.0, 3.0, "sign_%s" % h.team, "x+")
    hbox(h, 28.0, 46.0, 0.0, 0.06, -4.0, 4.0, h.colour, collide=False)
    for zz in (-26.0, 26.0):
        hbox(h, 30.0, 46.0, 0.0, 2.4, zz - 1.0, zz + 1.0, WOOD, studs=True)
    for x, z in ((27.0, -6.0), (27.0, 6.0), (47.0, -10.0), (47.0, 10.0)):
        hbox(h, x - 1.6, x + 1.6, 0.0, 3.0, z - 1.6, z + 1.6, "#a88a5a", studs=True)
    # the stairs up the lab's faces onto the gallery
    for z0, z1 in ((lz, lz + 6.0), (-lz - 6.0, -lz)):
        h.flight_x(x1, x0, z0, z1, 0.0, GALLERY_Y, STEEL, fill=0.0)
    # the drain's stairs down from the atrium, railed
    for zz in (TUN_Z[0] - 1.0, TUN_Z[1]):
        hbox(h, 4.0, 18.0, 0.0, 2.6, zz, zz + 1.0, STEEL, material="metal")


# ================================================================== tunnel
def _tunnel(b, h: Half) -> None:
    """The tomb drain: down from the lab, under the whole pit in the light
    of a string of lamps, past its fallen props and rubble, up a stair into
    the command post."""
    z0, z1 = TUN_Z
    h.flight_x(4.0, 30.4, z0, z1, 0.0, T_FLOOR, STEEL, fill=T_FLOOR - 1.0)
    h.slab(30.4, CP[1], z0, z1, T_FLOOR, 1.0, "#8a7a62", studs=True)
    hbox(h, 30.4, CP[1], T_CEIL - 1.0, T_CEIL, z0, z1, EARTH)
    for za, zb in ((z0 - 1.0, z0), (z1, z1 + 1.0)):
        hbox(h, 4.0, 30.4, T_FLOOR, -6.0, za, zb, "#9a8468")
    hbox(h, 30.4, CP[1] + 1.0, T_FLOOR, T_CEIL, z0 - 1.0, z0, "#9a8468")
    hbox(h, 30.4, CP_HOLE[0], T_FLOOR, T_CEIL, z1, z1 + 1.0, "#9a8468")
    hbox(h, CP[1], CP[1] + 1.0, T_FLOOR, T_CEIL, z0, z1, "#9a8468")
    for x in range(40, int(CP[0]), 20):
        strip_light(b, h.x(float(x)), (z0 + z1) / 2.0, T_CEIL - 1.0, 5.0, "x", "#ffb050")
        h.box(float(x) + 6.0, (T_FLOOR + T_CEIL) / 2.0 - 0.5, z0 + 0.4, 0.8, T_CEIL - T_FLOOR - 1.0, 0.8, WOOD_DARK)
    rng = random.Random(0xC1A)
    for k in range(8):
        x = 46.0 + k * 22.0 + rng.uniform(-3.0, 3.0)
        s = rng.uniform(1.4, 2.4)
        h.sphere(x, T_FLOOR + s * 0.35, z1 - s * 0.6, s * 1.4, s, s * 1.2, "#8a7458")
    # the stair up into the command post, along z under its floor
    cx0, cx1, cz0, cz1 = CP_HOLE
    h.flight_z(z1, cz1, cx0, cx1, T_FLOOR, -PIT_D, "#8a7a62", fill=T_FLOOR - 1.0)
    hbox(h, cx0 - 1.0, cx0, T_FLOOR, -12.0, z1 + 1.0, cz1, "#9a8468")
    hbox(h, cx1, cx1 + 1.0, T_FLOOR, -12.0, z1, cz1, "#9a8468")
    hbox(h, cx0 - 1.0, cx1 + 1.0, T_FLOOR, -12.0, cz1, cz1 + 1.0, "#9a8468")
    b.rig("claylegion_drips", h.x(120.0), T_CEIL - 1.2, (z0 + z1) / 2.0, x0=h.x(40.0), x1=h.x(190.0))


# ===================================================================== pit
def _pit(b, h: Half) -> None:
    """The excavation pit: dug nine down, nine long trenches between
    rammed-earth walls, cross corridors at the ends, the stairs and the
    plank walkway, the archaeologists' scaffolds, the visitors' railing."""
    x0, x1, z0, z1 = PIT
    dig(b, h.r(x0, x1, z0, z1), PIT_D, LOESS_DARK, EARTH, open_sides=(h.outward,))
    for za, zb in ((z0, CUT[2]), (CUT[3], z1)):
        hbox(h, x1, x1 + 0.8, -PIT_D, -6.0, za, zb, EARTH)
    for zc in PART_Z:
        for sz in (-1, 1):
            hbox(h, PART_X[0], PART_X[1], -PIT_D, -1.0, sz * zc - 2.0, sz * zc + 2.0, LOESS, studs=True)
    # the unexcavated outer trenches: baulks of earth still in them
    for sz in (-1, 1):
        for xa, xb in ((112.0, 128.0), (168.0, 180.0)):
            hbox(h, xa, xb, -PIT_D, -5.0, *sorted((sz * 76.0, sz * 86.0)), EARTH, studs=True)
    # the stairs: down from the lab end, and from the walks at the sides
    h.flight_x(x0, x0 + 14.0, -4.0, 4.0, 0.0, -PIT_D, WOOD, fill=-PIT_D)
    for xa in (100.0, 156.0):
        h.flight_z(z1, z1 - 12.0, xa, xa + 8.0, 0.0, -PIT_D, WOOD, fill=-PIT_D)
        h.flight_z(z0, z0 + 12.0, xa, xa + 8.0, 0.0, -PIT_D, WOOD, fill=-PIT_D)
    # the plank walkway across the pit, and the archaeologists' scaffolds
    hbox(h, 130.0, 134.0, -0.6, 0.0, z0 - 1.0, z1 + 1.0, WOOD, studs=True)
    for zc in (-42.0, 42.0):
        hbox(h, 152.0, 162.0, -3.6, -3.0, zc - 5.0, zc + 5.0, WOOD, studs=True)
        for x in (152.3, 161.7):
            for z in (zc - 4.7, zc + 4.7):
                h.box(x, -PIT_D + (PIT_D - 3.6) / 2.0, z, 0.6, PIT_D - 3.6, 0.6, WOOD_DARK)
    # the visitors' railing round the edge, gaps at the stairs and walkway
    rail = STEEL
    for sz in (-1, 1):
        zr = sorted((sz * z1, sz * (z1 + 0.6)))
        for xa, xb in ((x0, 100.0), (108.0, 130.0), (134.0, 156.0), (164.0, x1)):
            hbox(h, xa, xb, 0.06, 1.2, *zr, rail)
    for za, zb in ((z0, -4.0), (4.0, z1)):
        hbox(h, x0 - 0.6, x0, 0.06, 1.2, za, zb, rail)
    for za, zb in ((z0, CUT[2] - 1.0), (CUT[3] + 1.0, z1)):
        hbox(h, x1, x1 + 0.6, 0.06, 1.2, za, zb, rail)
    # the visitors' viewing stands on the walks, three steps up over the
    # pit's edge, and the glass cases of finds along the walls
    for x0s, x1s, zf, zb in ((72.0, 96.0, 92.0, 104.0), (164.0, 190.0, -92.0, -104.0)):
        sz = 1.0 if zb > zf else -1.0
        for k in range(3):
            za, zc = sorted((zf + sz * 4.0 * k, zb))
            hbox(h, x0s, x1s, 1.6 * k, 1.6 * (k + 1), za, zc, ("#7a7874", "#86847e", "#92908a")[k], studs=True)
    for x, z in ((110.0, 114.0), (176.0, 114.0), (90.0, -114.0), (130.0, -114.0)):
        hbox(h, x - 3.0, x + 3.0, 0.0, 2.4, z - 1.6, z + 1.6, "#4a3a2a", studs=True)
        hbox(h, x - 2.6, x + 2.6, 2.4, 5.0, z - 1.2, z + 1.2, GLASS, alpha=0.35, material="glass")
        h.box(x, 3.2, z, 1.2, 1.6, 1.0, CLAY[int(x) % 4])
    b.rig("claylegion_diggers", h.x(170.0), -PIT_D, 62.0, n=2)
    # (the south dig is past the end of that trench's file of soldiers)
    b.rig("claylegion_diggers", h.x(145.0), -PIT_D, -62.0, n=3)


def _warriors(b, h: Half) -> None:
    """The legion: files of soldiers down the trenches, facing the lab;
    horses and chariots at the head of two trenches; a row of kneeling
    archers along the near corridor."""
    k = 0
    files = {0.0: (-4.5, 4.5), 22.0: (-3.5, 3.5), -22.0: (-3.5, 3.5), 42.0: (-3.5, 3.5),
             -42.0: (-3.5, 3.5), 62.0: (0.0,), -62.0: (0.0,)}
    for zc, offs in files.items():
        xs = [82.0 + 10.0 * i for i in range(10)]
        if abs(zc) == 42.0:
            xs = [112.0 + 10.0 * i for i in range(4)]
        if abs(zc) == 62.0:
            xs = [82.0 + 10.0 * i for i in range(5)]
        for off in offs:
            for x in xs:
                z = zc + off
                watcher = (zc == 0.0 and off < 0 and x == 132.0)
                phone = (zc == 22.0 and off > 0 and x == 102.0)
                warrior(h, x, z, -PIT_D, k, head=not watcher)
                if watcher:
                    b.rig("claylegion_watcher", h.x(x), -PIT_D + 5.6, z, yaw=h.yaw_in)
                if phone:
                    b.rig("claylegion_phone", h.x(x), -PIT_D + 4.6, z, yaw=h.yaw_in)
                k += 1
    # horses and chariots at the head of the forty-two trenches
    for zc in (-42.0, 42.0):
        chariot(b, h, 98.0, zc, -PIT_D)
        for i, dz in enumerate((-1.6, 1.6)):
            horse(h, 89.0, zc + dz, -PIT_D, i)
    # kneeling archers along the near corridor
    for z in (-60.0, -48.0, -36.0, -24.0, -14.0, 14.0, 24.0, 36.0, 48.0, 60.0):
        warrior(h, 70.0, z, -PIT_D, int(z), kneel=True, head=(z != 24.0))
        if z == 24.0:
            b.rig("claylegion_archer", h.x(70.0), -PIT_D + 4.6, z, yaw=h.yaw_in)


# ================================================================= command
def _command(b, h: Half) -> None:
    """The command post: sunk on its own beyond the pit, the trench cut
    through to it under a plank bridge, the walkways down its sides, the
    flag by the general's chariot, his guard of honour round the walls."""
    x0, x1, z0, z1 = CP
    dig(b, h.r(x0, x1, z0, z1), PIT_D, LOESS_DARK, EARTH, holes=[h.r(*CP_HOLE)], open_sides=(h.inward,))
    for za, zb in ((z0, CUT[2]), (CUT[3], z1)):
        hbox(h, x0 - 0.8, x0, -PIT_D, -6.0, za, zb, EARTH)
    # the cut from the pit's far corridor
    cx0, cx1, cz0, cz1 = CUT
    slab(b, h.r(cx0, cx1, cz0, cz1), -PIT_D, 3.0, LOESS_DARK, studs=True)
    for zz in (cz0 - 0.8, cz1):
        hbox(h, cx0 + 0.8, cx1 - 0.8, -PIT_D, -6.0, zz, zz + 0.8, EARTH)
    hbox(h, cx0, cx1, -0.6, 0.0, cz0 - 1.0, cz1 + 1.0, WOOD, studs=True)
    # the walkways down
    for za, zb in ((16.0, 24.0), (-24.0, -16.0)):
        h.flight_x(x0, x0 + 16.0, za, zb, 0.0, -PIT_D, WOOD, fill=-PIT_D)
    # the flag on its altar, the general's chariot under its parasol
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], -PIT_D, h.colour, h.neon, base=LOESS,
                       wide=12.0, top_w=8.0)
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    chariot(b, h, 229.0, -16.0, -PIT_D, CINNABAR, canopy=True)
    for i, dz in enumerate((-1.6, 1.6)):
        horse(h, 223.0, -16.0 + dz, -PIT_D, i)
    for z in (-6.0, 0.0, 6.0):
        warrior(h, 233.0, z, -PIT_D, int(z) + 3)
    # the drain's stair-well, railed
    hx0, hx1, hz0, hz1 = CP_HOLE
    hbox(h, hx0 - 1.0, hx0, -PIT_D, -PIT_D + 2.6, hz0 - 1.0, hz1, STEEL, material="metal")
    hbox(h, hx0, hx1, -PIT_D, -PIT_D + 2.6, hz0 - 1.0, hz0, STEEL, material="metal")
    b.rig("claylegion_lanterns", h.x(220.0), 0.0, 0.0, points=[
        b.at(h.x(x), 7.0, z) for x, z in ((206.0, -26.0), (234.0, -26.0), (206.0, 26.0), (234.0, 26.0))])
    for x, z in ((206.0, -26.0), (234.0, -26.0), (206.0, 26.0), (234.0, 26.0)):
        h.cyl(x, 3.6, z, 0.6, 7.2, 0.6, LACQUER)
        h.box(x, 7.4, z + (1.2 if z > 0 else -1.2), 0.4, 0.4, 2.8, LACQUER, collide=False)


# ================================================================ outposts
def _workshop(b, h: Half) -> None:
    """The restoration workshop on the visitors' walk: benches, a kiln, the
    soldiers waiting to be mended -- an outpost."""
    x0, x1, z0, z1 = WORKSHOP
    room_walls(b, h.r(x0, x1, z0, z1), 1.4, 0.0, 10.0, "#d8d0c4",
               doors={"z-": [(*h.xs(128.0, 144.0), 8.0)], h.inward: [(102.0, 116.0, 8.0)],
                      h.outward: [(102.0, 116.0, 8.0)]})
    hbox(h, x0, x1, 10.0, 11.2, z0, z1, "#a8a49c", studs=True)
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, 10.0, 24.0, "x", "#f4f8ff")
    for dx in (-6.0, 6.0):
        b.outpost(h.team, h.x((x0 + x1) / 2.0 + dx), 0.0, 108.0, h.yaw_in)
    hbox(h, 124.0, 148.0, 0.0, 3.0, 114.0, 118.0, "#c8c0b0", studs=True)
    h.cyl(146.0, 2.6, 101.6, 3.6, 5.2, 3.6, "#8a5a3a")
    panel(b, h.x((x0 + x1) / 2.0), 9.0, z0, 16.0, 1.8, "z-", "#2a2a2a",
          decal=kit.sign_decal("RESTORATION", "#2a2a2a", WHITE, 8.9))
    b.rig("claylegion_restorer", h.x(136.0), 0.0, 112.6, yaw=0.0)


def _shed(b, h: Half) -> None:
    """The tool shed out on the loess: barrows, sieves, sacks -- the other
    outpost."""
    x0, x1, z0, z1 = SHED
    room_walls(b, h.r(x0, x1, z0, z1), 1.4, 0.0, 9.0, "#8a7a62",
               doors={h.inward: [(-146.0, -134.0, 7.6)], h.outward: [(-146.0, -134.0, 7.6)]})
    hbox(h, x0 - 1.0, x1 + 1.0, 9.0, 10.0, z0 - 1.0, z1 + 1.0, "#6a7a8a", studs=True)
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, 9.0, 18.0, "x", "#ffe8c0")
    for dx in (-6.0, 6.0):
        b.outpost(h.team, h.x((x0 + x1) / 2.0 + dx), 0.0, (z0 + z1) / 2.0, h.yaw_in)
    hbox(h, 123.0, 143.0, 0.0, 2.6, z1 - 4.0, z1 - 1.6, WOOD, studs=True)
    panel(b, h.x((x0 + x1) / 2.0), 7.0, z1, 12.0, 1.8, "z+", "#2a2a2a",
          decal=kit.sign_decal("TOOLS", "#2a2a2a", WHITE, 6.7))


# ================================================================= outside
def _outside(b, h: Half) -> None:
    """Out through the great doors: loess terraces stepping up to the end of
    the valley, a gateway, red lanterns; the persimmon orchard north of the
    hall, the coach and the fields to the south."""
    hx, hz = HALL
    ex = HALF[0]
    # the terraces at the end
    for xa, top in ((256.0, 3.0), (270.0, 6.0)):
        slab(b, h.r(xa, ex, -HALF[1], HALF[1]), top, 3.0, (LOESS, LOESS_DARK)[int(top) // 3 - 1], studs=True)
    for za, zb in ((-60.0, -50.0), (50.0, 60.0)):
        h.flight_x(250.0, 256.0, za, zb, 0.0, 3.0, LOESS_DARK, fill=0.0, rise=1.0)
        h.flight_x(264.0, 270.0, za, zb, 3.0, 6.0, LOESS_DARK, fill=3.0, rise=1.0)
    # a gateway outside each great door
    for za, zb in END_DOORS:
        zm = (za + zb) / 2.0
        for z in (za + 2.0, zb - 2.0):
            h.box(248.0, 9.0, z, 2.4, 18.0, 2.4, CINNABAR)
        hbox(h, 246.0, 250.0, 18.0, 19.6, za - 2.0, zb + 2.0, LACQUER)
        hbox(h, 245.4, 250.6, 19.6, 20.6, za - 3.0, zb + 3.0, "#3a5a4a", studs=True)
    # the persimmon orchard north of the hall, terraced
    slab(b, h.r(104.0, 236.0, 140.0, 196.0), 2.0, 2.0, LOESS_DARK, studs=True)
    for x in (116.0, 140.0, 164.0, 188.0, 212.0):
        for z in (150.0, 170.0, 188.0):
            tree(b, h.x(x), z, 2.0, 1.0)
    # the coach in the car park, the loess fields beyond
    hbox(h, 60.0, 92.0, 0.0, 7.0, -160.0, -150.0, "#e8e0d0", studs=True)
    hbox(h, 60.6, 91.4, 3.4, 5.6, -160.06, -149.94, "#3a4a5a", collide=False)
    for x in (66.0, 86.0):
        for z in (-160.2, -149.8):
            h.cyl(x, 0.9, z, 1.8, 0.4, 1.8, "#1a1a1a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(7):
        z = -196.0 + k * 5.0
        hbox(h, 160.0, 236.0, 0.0, 1.4, z - 1.2, z + 1.2, ("#d8b858", "#c8a848")[k % 2], studs=True)
    for x, z in ((40.0, -150.0), (100.0, 160.0), (60.0, 186.0), (240.0, 150.0)):
        tree(b, h.x(x), z, 0.0, 1.1, fruit=False)


def _mound(b: kit.RelayArea) -> None:
    """The emperor's burial mound north of the hall: terraced loess, a
    stele on its top, the dragon kite flying from it."""
    top = kit.mound(b, 0.0, 170.0, 64.0, 24.0, 5, 3.0, [LOESS, LOESS_DARK], band=6.0, shrink=0.3)
    b.box([0.0, top + 3.0, 170.0], [3.0, 6.0, 1.2], "#5a5a5a")
    b.box([0.0, top + 6.4, 170.0], [3.8, 0.8, 1.6], "#3a3a3a")
    b.rig("claylegion_dragon", 0.0, top + 6.0, 170.0, r=40.0)


# ==================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """Rammed-earth walls round it all, glass above them; the loess hills
    going on in the morning haze."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, WALL_LOW, LOESS_DARK)
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m)))
        box(b, lo, hi, WALL_LOW, WALL_GLASS, -hz - m, hz + m, GLASS, alpha=0.1, material="glass")
    for sz in (-1, 1):
        lo, hi = sorted((sz * hz, sz * (hz + m)))
        box(b, -hx, hx, WALL_LOW, WALL_GLASS, lo, hi, GLASS, alpha=0.1, material="glass")
    far = 1300.0
    for lo, hi, z0, z1 in ((-far, far, hz + m, BAND), (-far, far, -BAND, -hz - m),
                           (-far, -hx - m, -hz - m, hz + m), (hx + m, far, -hz - m, hz + m)):
        box(b, lo, hi, -0.5, 0.0, z0, z1, LOESS_DARK, collide=False)
    rng = random.Random(0xC1B)
    for side in ("z+", "z-", "x-", "x+"):
        for k in range(7):
            u = (k - 3) * 220.0 + rng.uniform(-40.0, 40.0)
            d = 320.0 + rng.uniform(0.0, 160.0)
            w = rng.uniform(240.0, 360.0)
            hgt = rng.uniform(40.0, 90.0)
            c = ("#c8a070", "#b89060", "#d4b084", "#a8946a")[k % 4]
            if side in ("z+", "z-"):
                p, s = [u, 0.0, (hz + d) if side == "z+" else (-hz - d)], [w, hgt * 2.0, w * 0.45]
            else:
                p, s = [(hx + d) if side == "x+" else (-hx - d), 0.0, u], [w * 0.45, hgt * 2.0, w]
            b.sphere(p, s, c, collide=False)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    hx, hz = HALL
    b.rig("claylegion_shafts", 0.0, R_ARC + ARC_C - 4.0, 0.0, n=10, hx=200.0, hz=60.0)
    b.rig("claylegion_crane", 0.0, 22.0, 0.0, x0=-210.0, x1=210.0, hz=hz - 1.0)
    b.rig("claylegion_swallows", 0.0, 40.0, 0.0, n=8, r=120.0)
    b.rig("claylegion_mist", 0.0, 2.0, 160.0, n=14, r=220.0)
    b.rig("claylegion_mist", 0.0, 2.0, -170.0, n=12, r=220.0)
    b.rig("claylegion_drone", 0.0, 20.0, 0.0, r=150.0)
    b.rig("clouds", 0.0, 170.0, 0.0, n=6, r=700.0, tint="#ffe0c8")
    b.rig("claylegion_crows", 0.0, 22.0, 170.0, n=7, r=40.0)
    for x in (-180.0, -120.0, -60.0, 60.0, 120.0, 180.0):
        b.rig("claylegion_fan", x, R_ARC + ARC_C - 9.0, 0.0, r=9.0, seed=x)
    for x in (-150.0, -90.0, 90.0, 150.0):
        for z in (-60.0, 60.0):
            b.rig("claylegion_banner", x, HALL_WALL + 8.0, z, len=14.0, seed=x + z)
    for h in halves(b):
        # the tours walk the visitors' floor between the pit's railing and
        # the wall, clear of the viewing stands (north x 72-96, south 164-190)
        b.rig("claylegion_guide", h.x(144.0), 0.0, 93.0, x0=h.x(100.0), x1=h.x(188.0), n=6)
        b.rig("claylegion_guide", h.x(115.0), 0.0, -93.0, x0=h.x(158.0), x1=h.x(72.0), n=5)
        b.rig("claylegion_lanterns", h.x(248.0), 0.0, 58.0, points=[
            b.at(h.x(248.0), 17.0, z) for z in (-70.0, -58.0, -46.0, 46.0, 58.0, 70.0)])
        for zz in (-112.0, 112.0):
            b.rig("claylegion_lanterns", h.x(150.0), 0.0, zz, points=[
                b.at(h.x(x), 18.0, zz) for x in (80.0, 110.0, 140.0, 170.0, 200.0, 230.0)], string=1)
        b.rig("claylegion_persimmons", h.x(170.0), 2.0, 170.0, area=_placed(b, h.r(110.0, 230.0, 146.0, 192.0)))


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the lab"), (0, 75, "the gallery"), (0, 170, "the burial mound"),
                       (0, -75, "the south gallery")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG[0], FLAG[1], "the %s command post" % team)
        for x, z, name in ((130, 0, "the pit"), (132, 0, "the walkway"), (136, 109, "the workshop"),
                           (133, -140, "the tool shed"), (241, 58, "the great door"),
                           (170, 168, "the persimmons"), (70, 0, "the archers")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-60.0, 22.0, -104.0, -170.0, -6.0, 20.0)
    b.camera(-150.0, 20.0, 100.0, -220.0, -6.0, 0.0)
    b.camera(0.0, 18.0, -100.0, 0.0, 2.0, 40.0)
