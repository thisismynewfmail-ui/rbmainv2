"""Patang Stepwells -- kite day in a desert town of blue houses.

It is Uttarayan, the kite festival, late on a golden afternoon, and the sky
over the old town is so full of kites you could walk on them.  The houses
are washed indigo against the heat; the Palace of Winds stands pink in the
middle of the town with its honeycomb of little windows; and at either end
of town a great stepwell drops twenty units into the rock, its flights of
steps criss-crossing down three sides to a pool of green water and the
flag on its island.  Both teams muster in the palace's two wings.

Layout (red to the west; mirrored about x = 0)::

    z +190 ....... city wall .... camel fair, dunes, the shrine on the bank .......
    z +126 ====== THE NULLAH: a dry riverbed, eight down, bridges and ghats =======
    z  +94 NULLAH CHHATRI (outpost)   haveli          ghat           ...
    z    0 STEPWELL+GALLERY = plaza = A4 [] A3 |POL| A2 [] A1 = PALACE OF WINDS = ...
    z  -94 MARKET CHHATRI (outpost)   the kite market  caravanserai   ...
    z -160 ....... the farmed hill and its temple, the banyan .......................

The bazaar street runs from the palace to the well, under the pol gate; the
flat roofs either side are a second street, plank bridges over the alleys
and the gate's deck to cross on.  The qanat -- the old water channel --
runs under the street from the baoli in the palace courtyard to the bottom
of each stepwell, coming out under the pavilion gallery, with a branch up
to the nullah chhatri.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import (Half, Surfaces, carve, flight, halves, holed_wall, rect, room_walls, slab,
                  strip_light)

HALF = (312.0, 212.0)
SKY = {"top": "#5d8fe0", "horizon": "#ffcf96", "sun": [-0.62, 0.34, 0.42],
       "clouds": 0.22, "tint": "#ffe2b8"}
AMBIENT = "#b8a090"
GROUND = "#ddb87e"
FOG = 900.0

# ------------------------------------------------------------------ palette
SAND = "#ddb87e"
SAND_DARK = "#cca36a"
SAND_LIGHT = "#e8cc98"
SOIL = "#a8804e"
STONE = "#d9a066"            # sandstone
STONE_DARK = "#c98a4b"
STONE_LIGHT = "#e8bc84"
ROSE = "#e7a0a0"             # the palace
ROSE_DARK = "#d4807e"
ROSE_LIGHT = "#f4c4bc"
INDIGO = "#3a6fd8"           # the blue houses
INDIGO_MID = "#4f86e8"
INDIGO_LIGHT = "#79a8f0"
INDIGO_DEEP = "#2c58b8"
WHITE = "#f6f1e6"
MARBLE = "#f2ede4"
MARIGOLD = "#ff9a1a"
SAFFRON = "#ff7a2a"
TURQ = "#2fb5b0"
PARROT = "#3cc44a"
MUD = "#b48c5c"
WOOD = "#8a5a32"
WOOD_DARK = "#5e3c22"
FIELD = "#8ab43a"
FIELD_DARK = "#6a9a2a"
MUSTARD = "#f2c21e"
WATER = "#2fb5b0"
LAMP = "#ffd890"

# ------------------------------------------------------------------ layout
PALACE_X = 58.0
PALACE_Z = 40.0
HALL_X = (22.0, 58.0)
HALL_Z = 20.0
SCREEN_Z = (32.0, 40.0)
BAOLI_X = (4.0, 21.0)
QZ = 5.0                      # the qanat's half width
Q_FLOOR = -16.0
WELL_X = (200.0, 282.0)       # the stepwell's hole, gallery included
WELL_Z = 48.0
GAL_X = 214.0                 # the gallery's face onto the pit
FLOOR_Y = -20.0
POOL = (218.0, 254.0, -20.0, 20.0)
ISLAND = (223.0, 249.0, -13.0, 13.0)
FLAG_X = 236.0
STAIR_X = (228.0, 240.0)      # the north and south grand stairs
TERRACE = 6.0
BR_X = (176.0, 186.0)         # the qanat's branch to the nullah chhatri
BR_Z = (63.0, 81.2)
NULLAH_X = 206.0
NULLAH_Z = (114.0, 138.0)
NULLAH_D = 8.0
ROOF = 12.0                   # the bazaar's flat roofs
ROW_A = (13.0, 35.0)
HOUSES = ((68.0, 86.0), (104.0, 114.0), (132.0, 144.0), (162.0, 180.0))
GATE_X = (114.0, 132.0)
FLIGHTS = ((86.0, 94.0, "east"), (154.0, 162.0, "west"))
NORTH_CHHATRI = (166.0, 94.0)
SOUTH_CHHATRI = (166.0, -94.0)
HILL = (150.0, -158.0, 58.0, 46.0)
SERAI = (56.0, -96.0, -180.0)


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [x1 - x0, y1 - y0, z1 - z0], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, x given as distances from the middle."""
    lo, hi = h.xs(x0, x1)
    return box(h.b, lo, hi, y0, y1, z0, z1, c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.12, **kw):
    """A flat panel standing proud of a wall face at (x, z) facing out."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def jharokha(b, x, y, z, facing, w=3.2, c=ROSE, trim=WHITE, solid=False, dome=True):
    """A jharokha: a little bay window corbelled out of a wall, latticed,
    under a domed hood.  (x, y, z) is the foot of its middle on the wall."""
    ox, oz = OUT[facing]
    d = 1.6
    turn = TURN[facing]

    def at(out, up):
        return [x + ox * out, y + up, z + oz * out]
    b.box(at(d / 2.0, 0.4), [w * 0.8, 0.8, d], trim, r=[0.0, turn, 0.0], collide=solid)
    b.box(at(d / 2.0, 2.3), [w, 3.0, d], c, r=[0.0, turn, 0.0], collide=solid)
    b.box(at(d + 0.06, 2.3), [w * 0.7, 2.2, 0.12], "#f8e8d0", r=[0.0, turn, 0.0], collide=False,
          decal="stepwells_jali")
    b.box(at(d / 2.0 + 0.1, 4.05), [w + 0.5, 0.5, d + 0.4], trim, r=[0.0, turn, 0.0],
          collide=solid)
    if dome:
        b.add("hemi", at(d / 2.0 + 0.1, 4.3 + w * 0.32), [w * 0.9, w * 0.64, d + 0.2], c,
              collide=False)


def chhatri_top(b, x, y, z, w, c=MARBLE, finial=MARIGOLD):
    """A dome on a drum with a finial, sitting on a flat roof at ``y``."""
    b.cyl([x, y + 0.5, z], [w * 0.9, 1.0, w * 0.9], c)
    b.add("hemi", [x, y + 1.0 + w * 0.32, z], [w * 0.86, w * 0.64, w * 0.86], c, collide=False)
    b.sphere([x, y + 1.0 + w * 0.64 + 0.5, z], [1.0, 1.0, 1.0], finial, collide=False,
             material="metal")


# ==================================================================== build
def _placed(b, r):
    """A rectangle of the area's own given to a rig in the world's
    coordinates (the relay's rig() only moves points under q and *_p)."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


def build(b: kit.RelayArea) -> None:
    b.relay("the Palace of Winds", 64.0)
    b.intro = ["Patang Stepwells -- kite day over the blue town, and every string gets cut.",
               "Muster in the Palace of Winds; the flags are on islands at the bottom of the "
               "two great stepwells.",
               "The old qanat runs from the baoli in the palace courtyard to the bottom of each "
               "well -- it comes out under the pavilion gallery."]
    b.extra.update({"accent": "#ff9a3c", "weather": "dust"})
    holes = [h.r(WELL_X[0], WELL_X[1], -WELL_Z, WELL_Z) for h in halves(b)]
    holes += [rect(-NULLAH_X, NULLAH_X, NULLAH_Z[0], NULLAH_Z[1])]
    holes += [h.r(BAOLI_X[0], BAOLI_X[1], -QZ, QZ) for h in halves(b)]
    holes += [h.r(BR_X[0], BR_X[1], BR_Z[0], BR_Z[1]) for h in halves(b)]
    kit.ground(b, GROUND, soil=SOIL, holes=holes, material="")
    s = Surfaces(b)
    _palace(b, s)
    for h in halves(b):
        _stepwell(b, h)
        _gallery(b, h)
        _qanat(b, h)
        _bazaar(b, h, s)
        _chhatri(b, h, NORTH_CHHATRI[0], NORTH_CHHATRI[1], "the nullah chhatri")
        _chhatri(b, h, SOUTH_CHHATRI[0], SOUTH_CHHATRI[1], "the market chhatri")
        _haveli(b, h)
        _market(b, h)
        _hill(b, h)
        _rim(b, h)
        _north_bank(b, h)
        _rows(b, h)
        _well_yards(b, h)
        _terrain(b, h)
    _nullah(b)
    _serai(b)
    _centre(b)
    _cenotaphs(b)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    """Everything that moves: the sky full of kites, the duel over the
    palace, flyers on the roofs, washing, monkeys, garlands, the sleeper,
    the chaiwala, peacocks on the wall, pigeons over the wells."""
    for x, z, n, r, seed in ((-170.0, 0.0, 30, 170.0, 1.0), (170.0, 0.0, 30, 170.0, 2.0),
                             (0.0, 120.0, 22, 140.0, 3.0), (0.0, -120.0, 18, 140.0, 4.0)):
        b.rig("stepwells_sky", x, 30.0, z, n=n, r=r, seed=seed)
    b.rig("stepwells_duel", 0.0, 15.4, 0.0, red_p=[-40.0, 15.4, -8.0], blue_p=[40.0, 15.4, -8.0])
    b.rig("stepwells_lanterns", 0.0, 0.0, 0.0)
    for h in halves(b):
        for x, y, z, seed in ((77.0, ROOF, 26.0, 1.0), (138.0, ROOF, -26.0, 2.0),
                              (118.0, 14.0, 74.0, 3.0), (123.0, ROOF, 0.0, 4.0),
                              (77.0, 14.0, -66.0, 5.0), (161.0, 10.0, 62.0, 6.0),
                              (296.0, 0.0, -30.0, 7.0)):
            b.rig("stepwells_kites", h.x(x), y, z, n=1, seed=seed * 3.7 + h.sx)
        # washing on the roofs
        for sz in (-1, 1):
            z0, z1 = sorted((sz * 17.0, sz * 31.0))
            for zz in (z0, z1):
                h.box(109.0, ROOF + 3.5, zz, 0.6, 7.0, 0.6, WOOD_DARK)
            b.rig("stepwells_laundry", h.x(109.0), ROOF, (z0 + z1) / 2.0, yaw=math.pi / 2.0,
                  w=14.0, seed=sz * 2.0 + h.sx)
        b.rig("stepwells_sleeper", h.x(100.0), 1.6, 44.0, yaw=math.pi / 2.0)
        b.rig("stepwells_sleeper", h.x(148.0), 1.6, -44.0, yaw=-math.pi / 2.0)
        # the chaiwala in front of his counter, his stove on it
        b.rig("stepwells_chai", h.x(109.6), 0.4, -7.4, yaw=math.pi)
        b.rig("stepwells_monkeys", h.x(150.0), 13.4, 14.0,
              points=[b.at(h.x(x), 13.4, sz * 13.4) for x, sz in ((133.0, 1), (143.0, 1), (163.0, 1),
                                                              (178.0, 1), (178.0, -1), (163.0, -1))])
        for x, marigold in ((79.0, True), (96.0, False), (140.0, True), (158.0, False)):
            b.rig("stepwells_bunting", h.x(x), 10.8, -13.0, q=[h.x(x), 10.8, 13.0],
                  marigold=marigold, seed=x * 0.1, sag=2.4)
        b.rig("stepwells_pigeons", h.x(FLAG_X), 12.0, 0.0, n=9, r=36.0, seed=h.sx * 5.0)
        b.rig("stepwells_peacock", h.x(200.0), 22.0, 220.0, seed=2.0 + h.sx)
        b.rig("stepwells_peacock", h.x(90.0), 22.0, -220.0, seed=4.0 + h.sx)


# ==================================================================== palace
def _palace(b: kit.RelayArea, s: Surfaces) -> None:
    """The Palace of Winds: two muster wings, a courtyard with the baoli
    down to the qanat, the famous honeycomb screens north and south rising
    in tiers to a crown, roof decks you can climb to."""
    for h in halves(b):
        s.reserve(h.r(BAOLI_X[0], BAOLI_X[1], -QZ, QZ))
    s.lay(rect(-HALL_X[0], HALL_X[0], -SCREEN_Z[0], SCREEN_Z[0]), 0.3, "#e8c8b0",
          studs=True)
    for h in halves(b):
        x0, x1 = HALL_X
        area = h.r(x0, x1, -HALL_Z, HALL_Z)
        room_walls(b, area, 3.0, 0.0, 14.0, ROSE,
                   doors={h.outward: [(-7.0, 7.0, 10.0)],
                          h.inward: [(6.0, 14.0, 9.0), (-14.0, -6.0, 9.0)]})
        slab(b, area, 15.4, 1.4, ROSE_DARK, studs=True)
        strip_light(b, h.x(40.0), 0.0, 14.0, 28.0, "z", LAMP)
        for i in range(3):
            for j in (-1, 1):
                b.muster(h.team, h.x(30.0 + 10.0 * i), 0.0, j * 8.5, h.yaw_out)
        h.sign(x1 - 3.36, 11.4, 0.0, 12.0, 3.4, "sign_%s" % h.team, "x+")
        # the hall inside: carpets, bolsters, a brass lamp stand
        hbox(h, 26.0, 54.0, 0.0, 0.08, -3.0, 3.0, "#b8282a", collide=False)
        for zz in (-15.5, 15.5):
            hbox(h, 27.0, 53.0, 0.0, 1.6, zz - 1.5, zz + 1.5, h.dark, studs=True)
        # corner blocks, solid, their tops the roof deck
        for sz in (-1, 1):
            zlo, zhi = sorted((sz * HALL_Z, sz * SCREEN_Z[0]))
            hbox(h, x0, x1, 0.0, 15.4, zlo, zhi, ROSE, studs=True)
            # the palace stair up the screen's face to its first tier
            h.flight_x(64.0, 44.8, sz * SCREEN_Z[1], sz * (SCREEN_Z[1] + 10.0), 0.0, 16.0,
                       ROSE_DARK, fill=0.0)
            hbox(h, 44.8, 64.0, 0.0, 0.06, *sorted((sz * 50.0, sz * 50.5)), WHITE, collide=False)
        # parapets round the roof deck: cover, with gaps to drop through
        for lo, hi in ((-32.0, -10.0), (-6.0, 6.0), (10.0, 32.0)):
            hbox(h, x1 - 1.0, x1, 15.4, 17.8, lo, hi, ROSE_LIGHT)
        for lo, hi in ((-32.0, -22.0), (-16.0, 16.0), (22.0, 32.0)):
            hbox(h, x0, x0 + 1.0, 15.4, 17.6, lo, hi, ROSE_LIGHT)
        # roof kiosks: little domed chhatris on four posts
        for sz in (-1, 1):
            kx, kz = 48.0, sz * 24.0
            for dx in (-2.4, 2.4):
                for dz in (-2.4, 2.4):
                    h.box(kx + dx, 15.4 + 3.0, kz + dz, 1.0, 6.0, 1.0, WHITE)
            hbox(h, kx - 3.4, kx + 3.4, 21.4, 22.2, kz - 3.4, kz + 3.4, ROSE_LIGHT)
            chhatri_top(b, h.x(kx), 22.2, kz, 6.0, ROSE_LIGHT)
        # the baoli in the courtyard: railings along its sides
        for sz in (-1, 1):
            zlo, zhi = sorted((sz * QZ, sz * (QZ + 1.0)))
            hbox(h, BAOLI_X[0], BAOLI_X[1], 0.3, 2.8, zlo, zhi, STONE_LIGHT)
        hbox(h, BAOLI_X[1], HALL_X[0], 0.3, 2.8, -QZ - 1.0, QZ + 1.0, STONE_LIGHT)
        # courtyard: orange trees in planters, a lotus fountain each side
        for sz in (-1, 1):
            fx, fz = 10.0, sz * 21.0
            h.cyl(fx, 1.0, fz, 9.0, 1.4, 9.0, MARBLE, studs=True)
            h.cyl(fx, 1.74, fz, 7.4, 0.1, 7.4, WATER, collide=False, material="glass", alpha=0.8)
            h.cyl(fx, 2.6, fz, 1.2, 1.8, 1.2, MARBLE)
            h.cone(fx, 4.0, fz, 2.4, 1.2, 2.4, ROSE_LIGHT, collide=False)
            b.rig("fountain", h.x(fx), 3.5, fz, h=3.0, w=2.4)
            for px in (16.5,):
                h.box(px, 1.5, sz * 27.0, 4.0, 2.4, 4.0, STONE_DARK, studs=True)
                h.cyl(px, 5.0, sz * 27.0, 0.8, 4.6, 0.8, WOOD_DARK)
                h.sphere(px, 8.4, sz * 27.0, 5.4, 4.6, 5.4, "#3a8a3a", collide=False)
                for k in range(4):
                    a = k * 1.7
                    h.sphere(px + math.cos(a) * 1.8, 8.0 + (k % 2) * 1.2, sz * 27.0 + math.sin(a) * 1.8,
                             0.9, 0.9, 0.9, "#ff9a1a", collide=False)
    # the screens, north and south
    for sz in (-1, 1):
        _screen(b, sz)
    # the courtyard's middle: a mandala inlaid between the baolis
    b.cyl([0.0, 0.34, 0.0], [7.0, 0.08, 7.0], "#c83a3a", collide=False)
    b.cyl([0.0, 0.39, 0.0], [5.0, 0.08, 5.0], MARIGOLD, collide=False)
    b.cyl([0.0, 0.44, 0.0], [2.6, 0.08, 2.6], WHITE, collide=False)
    kit.board_letters(b, 0.0, 12.2, -PALACE_Z - 0.0, "HAWA MAHAL", 2.4, ROSE_DARK, WHITE,
                      facing="z-", solid=False, depth=0.12)
    kit.board_letters(b, 0.0, 12.2, PALACE_Z + 0.0, "HAWA MAHAL", 2.4, ROSE_DARK, WHITE,
                      facing="z+", solid=False, depth=0.12)


def _screen(b: kit.RelayArea, sz: int) -> None:
    """One of the honeycomb screens: tiers of pink sandstone stepping up to
    a crown, every face crowded with little latticed bay windows."""
    z0, z1 = SCREEN_Z
    face = "z+" if sz > 0 else "z-"
    inner = "z-" if sz > 0 else "z+"
    holed_wall(b, "x", sz * (z0 + z1) / 2.0, z1 - z0, -PALACE_X, PALACE_X, 0.0, 16.0, ROSE,
               holes=[(-6.0, 6.0, -1.0, 10.0)])
    tiers = ((44.0, 16.0, 24.0, 0.0), (30.0, 24.0, 32.0, 0.0), (16.0, 32.0, 40.0, 0.0))
    for half_w, y0, y1, recede in tiers:
        zlo, zhi = sorted((sz * z0, sz * (z1 - recede)))
        box(b, -half_w, half_w, y0, y1, zlo, zhi, ROSE, studs=True)
    # the crown: a chhatri over the middle, and two smaller ones
    chhatri_top(b, 0.0, 40.0, sz * 36.0, 8.0, ROSE_LIGHT)
    for sx in (-1, 1):
        chhatri_top(b, sx * 12.0, 40.0, sz * 36.0, 4.0, ROSE_LIGHT)
        chhatri_top(b, sx * 26.0, 32.0, sz * 36.0, 4.6, ROSE_LIGHT)
        chhatri_top(b, sx * 40.0, 24.0, sz * 36.0, 5.0, ROSE_LIGHT)
    # white trim lines along each tier's face
    for half_w, y, front in ((PALACE_X, 16.0, z1), (44.0, 24.0, z1), (30.0, 32.0, z1),
                             (16.0, 40.0, z1)):
        zz = sz * front
        zlo, zhi = sorted((zz, zz + sz * 0.1))
        box(b, -half_w, half_w, y - 0.5, y - 0.1, zlo, zhi, WHITE, collide=False)
    # the honeycomb: rows of jharokhas, out of reach of the ground (the
    # first row starts above head height) and clear of the stair
    rows = ((10.0, 41.0, z1), (18.0, 42.0, z1), (26.0, 28.0, z1), (34.0, 14.0, z1))
    for y, half_w, front in rows:
        n = int(half_w * 2 // 7.0)
        for i in range(n):
            x = -half_w + (i + 0.5) * (half_w * 2) / n
            if y < 16 and abs(x) < 11.0:
                continue
            jharokha(b, x, y, sz * front, face, w=3.0)
    # the courtyard side: an arcade painted in white niches
    for i in range(8):
        x = -19.25 + i * 5.5
        if abs(x) < 7.0:
            continue
        panel(b, x, 5.5, sz * z0, 3.2, 6.0, inner, "#f4d8d0", decal="stepwells_arch")


# ================================================================= stepwell
def _stepwell(b: kit.RelayArea, h: Half) -> None:
    """The stepwell: terraces four high stepping down three sides to a
    floor twenty down, the gallery on the fourth (inner) side, a pool of
    green water with the flag on its island, a grand stair down the middle
    of each terraced side."""
    x0, x1 = WELL_X
    # the floor, with the pool let into it
    for piece in carve(h.r(x0, x1, -WELL_Z, WELL_Z), [h.r(*POOL)]):
        slab(b, piece, FLOOR_Y, 1.0, STONE_DARK, studs=True)
    slab(b, h.r(*POOL), FLOOR_Y - 1.0, 1.0, "#2a6a5a", studs=True)
    slab(b, h.r(*ISLAND), FLOOR_Y, 1.0, MARBLE, studs=True)
    for piece in carve(h.r(*POOL), [h.r(*ISLAND)]):
        kit.water_sheet(b, piece, FLOOR_Y - 0.25, WATER, alpha=0.7)
    top = kit.pedestal(b, h.x(FLAG_X), 0.0, FLOOR_Y, h.colour, h.neon, base=MARBLE)
    b.flag(h.team, h.x(FLAG_X), top, 0.0)
    # the terraces: ring k is four lower than ring k-1, six in from it
    colours = (STONE, STONE_LIGHT, STONE, STONE_LIGHT)
    for k in range(1, 5):
        ytop = -4.0 * k
        thick = ytop - FLOOR_Y
        za, zb = WELL_Z - TERRACE * k, WELL_Z - TERRACE * (k - 1)
        xo = x1 - TERRACE * (k - 1)
        xi = x1 - TERRACE * k
        pieces = []
        for sz in (-1, 1):
            zlo, zhi = sorted((sz * za, sz * zb))
            strip = h.r(GAL_X, xo, zlo, zhi)
            pieces += carve(strip, [h.r(STAIR_X[0], STAIR_X[1], zlo, zhi)])
        outer = h.r(xi, xo, -za, za)
        pieces += carve(outer, [h.r(xi, xo, -6.0, 6.0)])
        for piece in pieces:
            slab(b, piece, ytop, thick, colours[k - 1], studs=True)
        # the zig-zag of little steps painted down every riser
        y = ytop - 2.0
        for sz in (-1, 1):
            zf = sz * za
            facing = "z-" if sz > 0 else "z+"
            for lo, hi in ((GAL_X, STAIR_X[0]), (STAIR_X[1], xi)):
                n = max(1, int(round((hi - lo) / 8.0)))
                for i in range(n):
                    a = lo + (hi - lo) * i / n
                    c = lo + (hi - lo) * (i + 1) / n
                    panel(b, h.x((a + c) / 2.0), y, zf, c - a - 0.2, 3.8, facing, STONE_LIGHT,
                          decal="stepwells_zigzag")
        for lo, hi in ((-za, -6.0), (6.0, za)):
            n = max(1, int(round((hi - lo) / 8.0)))
            for i in range(n):
                a = lo + (hi - lo) * i / n
                c = lo + (hi - lo) * (i + 1) / n
                panel(b, h.x(xi), y, (a + c) / 2.0, c - a - 0.2, 3.8, h.inward, STONE_LIGHT,
                      decal="stepwells_zigzag")
    # the grand stairs: north, south and out the back
    for sz in (-1, 1):
        h.flight_z(sz * 24.0, sz * WELL_Z, STAIR_X[0], STAIR_X[1], FLOOR_Y, 0.0, STONE_DARK,
                   fill=FLOOR_Y)
    h.flight_x(258.0, x1, -6.0, 6.0, FLOOR_Y, 0.0, STONE_DARK, fill=FLOOR_Y)
    # little shrines in niches on the risers, lamps lit
    for sz in (-1, 1):
        for x in (220.0, 250.0):
            zf = sz * (WELL_Z - TERRACE * 4)
            facing = "z-" if sz > 0 else "z+"
            panel(b, h.x(x), -18.0, zf, 2.6, 3.2, facing, "#f8e0c0", decal="stepwells_niche",
                  d=0.14)
    # stepping stones across the pool to the island, and lotus pads
    for z in (-17.0, 17.0):
        h.cyl(236.0, FLOOR_Y - 0.5, z, 3.2, 1.0, 3.2, STONE_LIGHT, studs=True)
    for x, z in ((221.0, -6.0), (252.0, 8.0), (230.0, 16.0), (244.0, -16.5)):
        h.sphere(x, FLOOR_Y - 0.28, z, 2.2, 0.12, 2.2, "#4aa84a", collide=False)
    b.rig("stepwells_sparkle", h.x(236.0), FLOOR_Y - 0.2, 0.0, area=_placed(b, h.r(*POOL)))


# ================================================================== gallery
def _gallery(b: kit.RelayArea, h: Half) -> None:
    """The pavilion gallery down the inner face: a tall arcaded hall at the
    bottom (the qanat comes in at its back), the pavilion on the rim above
    with a roof terrace, and a stair down each end from one to the other."""
    gx0, gx1 = WELL_X[0], GAL_X
    # the hall's walls: the back (the qanat's door in it), the ends, and
    # the arcade facing the pool
    holed_wall(b, "z", h.x(gx0 + 0.5), 1.0, -WELL_Z, WELL_Z, FLOOR_Y, -1.0, STONE_DARK,
               holes=[(-QZ, QZ, FLOOR_Y - 1.0, FLOOR_Y + 9.0)])
    arches = []
    for i in range(6):
        zc = -20.0 + i * 8.0
        arches.append((zc - 3.0, zc + 3.0, FLOOR_Y - 1.0, FLOOR_Y + 11.0))
    holed_wall(b, "z", h.x(gx1 - 0.5), 1.0, -WELL_Z, WELL_Z, FLOOR_Y, -1.0, STONE, holes=arches)
    # cusped arch heads and a balcony course of jharokhas over the arcade
    for zc in [-20.0 + i * 8.0 for i in range(6)]:
        panel(b, h.x(gx1), FLOOR_Y + 12.4, zc, 6.0, 2.6, h.outward, STONE_LIGHT,
              decal="stepwells_cusp")
        jharokha(b, h.x(gx1), -10.4, zc, h.outward, w=3.4, c=STONE, trim=STONE_LIGHT)
    for zc in (-36.0, -28.0, 28.0, 36.0):
        panel(b, h.x(gx1), -12.0, zc, 4.0, 6.0, h.outward, STONE_LIGHT, decal="stepwells_arch")
    # the pavilion floor on the rim (the ground carries its ends)
    hole_n = h.r(gx0 + 1.0, gx1 - 1.0, 24.0, WELL_Z)
    hole_s = h.r(gx0 + 1.0, gx1 - 1.0, -WELL_Z, -24.0)
    for piece in carve(h.r(gx0, gx1, -WELL_Z, WELL_Z), [hole_n, hole_s]):
        slab(b, piece, 0.0, 1.0, STONE_LIGHT, studs=True)
    for sz in (-1, 1):
        h.flight_z(sz * WELL_Z, sz * 24.0, gx0 + 1.0, gx1 - 1.0, 0.0, FLOOR_Y, STONE_DARK,
                   fill=FLOOR_Y)
    # columns, roof, roof terrace
    for i in range(15):
        z = -56.0 + i * 8.0
        for xx in (gx0 + 0.8, gx1 - 0.8):
            if abs(z) < 47.0 and xx < gx0 + 2.0:
                pass
            h.box(xx, 4.5, z, 1.6, 9.0, 1.6, STONE_LIGHT)
    roof = h.r(gx0, gx1, -56.0, 56.0)
    slab(b, roof, 10.0, 1.0, STONE, studs=True)
    for zlo, zhi in ((-56.0, -48.0), (48.0, 56.0)):
        pass
    for lo, hi in ((-46.0, -4.0), (4.0, 46.0)):
        hbox(h, gx1 - 1.0, gx1, 10.0, 11.8, lo, hi, STONE_LIGHT)
        hbox(h, gx0, gx0 + 1.0, 10.0, 11.8, lo, hi, STONE_LIGHT)
    # balustrade between the pavilion and the drop into the pit
    for lo, hi in ((-46.6, -4.0), (4.0, 46.6)):
        hbox(h, gx1 - 1.2, gx1 - 0.2, 0.0, 2.4, lo, hi, STONE)
    # steps up to the roof from the plaza at each end
    for sz in (-1, 1):
        h.flight_x(186.0, gx0, sz * 48.0, sz * 56.0, 0.0, 10.0, STONE_DARK, fill=0.0)
    # kiosks on the roof's corners
    for sz in (-1, 1):
        for xx in (gx0 + 7.0,):
            kz = sz * 52.0
            for dx in (-2.6, 2.6):
                for dz in (-2.6, 2.6):
                    h.box(xx + dx, 13.0, kz + dz, 1.0, 6.0, 1.0, MARBLE)
            hbox(h, xx - 3.6, xx + 3.6, 16.0, 16.8, kz - 3.6, kz + 3.6, MARBLE)
            chhatri_top(b, h.x(xx), 16.8, kz, 6.4, MARBLE)
    # inside the hall: lamps on the back wall, idols in niches
    for z in (-16.0, 0.0, 16.0):
        panel(b, h.x(gx0 + 1.0), -13.0, z + 4.0, 2.4, 3.6, h.outward, "#f8e0c0",
              decal="stepwells_niche", d=0.14)
        hbox(h, gx0 + 1.0, gx0 + 1.5, -8.6, -8.0, z - 0.4, z + 0.4, "#3a2a1a", collide=False)
        hbox(h, gx0 + 1.5, gx0 + 2.3, -9.8, -8.6, z - 0.4, z + 0.4, LAMP, material="neon",
             collide=False)
    strip_light(b, h.x((gx0 + gx1) / 2.0), 0.0, -1.0, 40.0, "z", LAMP)
    hbox(h, gx0 - 0.3, gx0 + 0.7, 7.6, 9.0, -56.0, 56.0, STONE_DARK, collide=False)
    kit.board_letters(b, h.x(gx0 - 0.3), 8.3, 0.0, "BAORI", 1.2, STONE_DARK, "#ffe8c0",
                      facing=h.inward, solid=False, depth=0.12)


# ==================================================================== qanat
def _qanat(b: kit.RelayArea, h: Half) -> None:
    """The qanat: down the baoli from the palace courtyard, under the
    street to the gallery at the bottom of the well, a branch up to the
    nullah chhatri."""
    h.flight_x(BAOLI_X[0], 23.2, -QZ, QZ, 0.3, Q_FLOOR, STONE, fill=Q_FLOOR)
    h.slab(BAOLI_X[0], 190.0, -QZ, QZ, Q_FLOOR, 1.0, "#8a6a4a", studs=True)
    h.flight_x(190.0, WELL_X[0], -QZ, QZ, Q_FLOOR, FLOOR_Y, STONE_DARK, fill=FLOOR_Y)
    h.slab(190.0, WELL_X[0], -QZ, QZ, FLOOR_Y, 1.0, "#8a6a4a")
    lo, hi = h.xs(BAOLI_X[0], WELL_X[0])
    gap = h.xs(BR_X[0], BR_X[1])
    for sz in (-1, 1):
        at = sz * (QZ + 0.5)
        holes = [(gap[0], gap[1], FLOOR_Y - 1.0, -5.0)] if sz > 0 else []
        holed_wall(b, "x", at, 1.0, lo, hi, Q_FLOOR, -6.0, "#9a7a52", holes=holes)
        # where the floor drops to the gallery the walls go down with it
        a, c = h.xs(190.0, WELL_X[0])
        box(b, a, c, FLOOR_Y, Q_FLOOR, *sorted((at - 0.5, at + 0.5)), "#9a7a52")
    for x in range(30, 190, 20):
        strip_light(b, h.x(float(x)), 0.0, -6.0, 5.0, "z", "#9fe8ff")
    # the water channel down the middle of the floor, and brick arches
    h.box(110.0, Q_FLOOR + 0.04, 0.0, 150.0, 0.08, 1.4, WATER, collide=False)
    for x in range(40, 190, 24):
        for sz in (-1, 1):
            h.box(float(x), -10.5, sz * (QZ - 0.6), 1.2, 9.0, 1.2, "#b07a4a")
        h.box(float(x), -6.6, 0.0, 1.2, 0.8, 2 * QZ - 2.4, "#b07a4a")
    # the branch: north under the alley to a stair up by the chhatri
    bx0, bx1 = BR_X
    h.slab(bx0, bx1, QZ + 1.0, 62.0, Q_FLOOR, 1.0, "#8a6a4a", studs=True)
    h.flight_z(62.0, BR_Z[1], bx0, bx1, Q_FLOOR, 0.0, STONE, fill=Q_FLOOR)
    for xx in (bx0 - 0.5, bx1 + 0.5):
        hbox(h, xx - 0.5, xx + 0.5, Q_FLOOR, -6.0, QZ + 1.0, BR_Z[1], "#9a7a52")
    hbox(h, bx0, bx1, Q_FLOOR, -6.0, 61.0, 62.0, "#9a7a52")
    for z in (20.0, 40.0):
        strip_light(b, h.x((bx0 + bx1) / 2.0), z, -6.0, 5.0, "x", "#9fe8ff")
    # railings round the stairwell where it comes up
    for xx in (bx0 - 1.0, bx1):
        hbox(h, xx, xx + 1.0, 0.0, 2.6, BR_Z[0] - 1.0, BR_Z[1], STONE_LIGHT)
    hbox(h, bx0, bx1, 0.0, 2.6, BR_Z[0] - 1.0, BR_Z[0], STONE_LIGHT)


# =================================================================== bazaar
def _house(b, h: Half, x0, x1, z0, z1, height, colour, rng, door="z-", roof=True,
           gaps=()):
    """A blue house: a solid cube, whitewashed parapet, painted door and
    shuttered windows on the street side, a water tank on the roof."""
    hbox(h, x0, x1, 0.0, height, z0, z1, colour, studs=True)
    trim = WHITE
    # the parapet round the roof (gaps where a bridge or stair joins)
    t = 0.8
    sides = {"z-": (x0, x1, z0, z0 + t), "z+": (x0, x1, z1 - t, z1),
             "x-": (x0, x0 + t, z0 + t, z1 - t), "x+": (x1 - t, x1, z0 + t, z1 - t)}
    for side, (a, c, e, f) in sides.items():
        cuts = [g for g in gaps if g[0] == side]
        if side in ("z-", "z+"):
            spans = [(a, c)]
            for _s, lo, hi in cuts:
                spans = [piece for sp in spans for piece in ((sp[0], min(sp[1], lo)), (max(sp[0], hi), sp[1]))
                         if piece[1] - piece[0] > 0.5]
            for lo, hi in spans:
                hbox(h, lo, hi, height, height + 1.4, e, f, trim)
        else:
            spans = [(e, f)]
            for _s, lo, hi in cuts:
                spans = [piece for sp in spans for piece in ((sp[0], min(sp[1], lo)), (max(sp[0], hi), sp[1]))
                         if piece[1] - piece[0] > 0.5]
            for lo, hi in spans:
                hbox(h, a, c, height, height + 1.4, lo, hi, trim)
    # the street face: door, windows, a little balcony
    zf = z0 if door == "z-" else z1
    facing = door
    xc = (x0 + x1) / 2.0
    w = x1 - x0
    dcol = rng.choice((TURQ, MARIGOLD, "#c83a3a", "#2a8a4a", "#f2e2b0"))
    panel(b, h.x(xc + w * 0.2), 3.2, zf, 3.0, 6.0, facing, dcol, decal="stepwells_door")
    for wx in (xc - w * 0.25, xc + w * 0.25):
        panel(b, h.x(wx), 8.6, zf, 2.4, 2.8, facing, "#f6f1e6", decal="stepwells_window")
    if w > 14.0:
        panel(b, h.x(xc - w * 0.25), 3.6, zf, 2.4, 2.8, facing, "#f6f1e6", decal="stepwells_window")
    # a whitewashed band and handprints by the door, as on every house
    hbox(h, x0 + 0.2, x1 - 0.2, height - 1.1, height - 0.5,
         *sorted((zf, zf + (-0.1 if door == "z-" else 0.1))), trim, collide=False)


def _bazaar(b: kit.RelayArea, h: Half, s: Surfaces) -> None:
    """The blue town between the palace and the well: the street, the
    houses either side with the rooftop lane over them, the pol gate."""
    rng = random.Random(0xB1A)
    s.lay(h.r(PALACE_X, WELL_X[0] - 14.0, -9.0, 9.0), 0.4, "#c9a070")
    blues = (INDIGO, INDIGO_MID, INDIGO_LIGHT, INDIGO_DEEP, "#5a90e0")
    for sz in (-1, 1):
        za, zb = sorted((sz * ROW_A[0], sz * ROW_A[1]))
        door = "z-" if sz > 0 else "z+"
        for i, (x0, x1) in enumerate(HOUSES):
            gaps = []
            # bridges join the houses either side of each alley
            if i in (0, 3):
                gaps.append(("x+" if i == 0 else "x-", min(sz * 13.0, sz * 23.0),
                             max(sz * 13.0, sz * 23.0)))
            if i in (1, 2):
                gaps.append(("x+" if i == 1 else "x-", za, zb))
            _house(b, h, x0, x1, za, zb, ROOF, blues[(i + (sz > 0)) % len(blues)], rng, door=door,
                   gaps=gaps)
        # the plank bridges over the alleys, at roof height
        for a, c in ((HOUSES[0][1], HOUSES[1][0]), (HOUSES[2][1], HOUSES[3][0])):
            zlo, zhi = sorted((sz * 13.0, sz * 23.0))
            hbox(h, a, c, ROOF - 1.0, ROOF, zlo, zhi, WOOD, studs=True, decal="planks")
            # rope rails along the street side, posts solid
            zr = sz * 13.4
            for xx in (a + 1.0, (a + c) / 2.0, c - 1.0):
                h.box(xx, ROOF + 1.2, zr, 0.5, 2.4, 0.5, WOOD_DARK)
            hbox(h, a + 1.0, c - 1.0, ROOF + 2.0, ROOF + 2.2, zr - 0.1, zr + 0.1, "#e8d8b0")
        # the stairs up to the roofs, in the alleys
        for a, c, which in FLIGHTS:
            zlo, zhi = sorted((sz * 23.0, sz * 37.4))
            h.flight_z(sz * 37.4, sz * 23.0, a, c, 0.0, ROOF, STONE, fill=0.0)
    # the pol gate across the street, its deck joining the two rows
    g0, g1 = GATE_X
    for sz in (-1, 1):
        zlo, zhi = sorted((sz * 9.0, sz * ROW_A[1]))
        hbox(h, g0, g1, 0.0, ROOF, zlo, zhi, STONE, studs=True)
        # merlons along the deck's street edges
        for xx in (g0 + 1.0, g1 - 1.0):
            for k in range(2):
                zc = sz * (11.0 + k * 6.0)
                h.box(xx, ROOF + 1.2, zc, 2.0, 2.4, 2.4, STONE_LIGHT)
        # kiosks
        kz = sz * 28.0
        kx = (g0 + g1) / 2.0
        for dx in (-2.6, 2.6):
            for dz in (-2.6, 2.6):
                h.box(kx + dx, ROOF + 3.0, kz + dz, 1.0, 6.0, 1.0, STONE_LIGHT)
        hbox(h, kx - 3.6, kx + 3.6, ROOF + 6.0, ROOF + 6.8, kz - 3.6, kz + 3.6, STONE_LIGHT)
        chhatri_top(b, h.x(kx), ROOF + 6.8, kz, 6.4, ROSE_LIGHT)
    hbox(h, g0, g1, 10.0, ROOF, -9.0, 9.0, STONE_DARK, studs=True)
    for sz in (-1, 1):
        face = "z-" if sz < 0 else "z+"
        panel(b, h.x((g0 + g1) / 2.0), 11.0, sz * 9.0, g1 - g0 - 1.0, 2.0, "z-" if sz > 0 else "z+",
              "#f2d8b0", decal="stepwells_elephants")
        del face
    for xx, facing in ((g0, h.inward), (g1, h.outward)):
        panel(b, h.x(xx), 11.0, 0.0, 18.0, 2.0, facing, MARIGOLD, decal="stepwells_garland")
    # street life: stalls, cows, rickshaws, charpais
    _street_props(b, h)


def _street_props(b, h: Half) -> None:
    """What makes the street a bazaar, and the cover on it."""
    # stalls against the house fronts (counters solid, awnings overhead)
    stalls = ((76.0, 1, "KITES", "#c83a3a"), (108.0, -1, "CHAI", TURQ),
              (138.0, 1, "SPICES", SAFFRON), (170.0, -1, "MALA", MARIGOLD),
              (76.0, -1, "LASSI", "#2a8a4a"), (170.0, 1, "PATANG", "#8a3ab8"))
    for x, sz, name, colour in stalls:
        zc = sz * 11.2
        hbox(h, x - 4.0, x + 4.0, 0.4, 2.8, *sorted((zc - 1.2, zc + 1.2)), WOOD, studs=True)
        for dx in (-3.6, 3.6):
            h.box(x + dx, 4.4, sz * 9.8, 0.4, 8.0, 0.4, WOOD_DARK)
        zlo, zhi = sorted((sz * 9.4, sz * 13.0))
        hbox(h, x - 4.4, x + 4.4, 8.4, 8.8, zlo, zhi, colour, decal="stepwells_awning")
        panel(b, h.x(x), 7.8, sz * 9.6, 5.0, 1.2, "z-" if sz < 0 else "z+", "#f6f1e6",
              decal=kit.sign_decal(name, "#f6f1e6", colour, 4.0))
        if name in ("SPICES",):
            for k in range(4):
                h.cyl(x - 3.0 + k * 2.0, 3.4, zc, 1.4, 1.2, 1.4,
                      ("#d83a1a", "#f2c21e", "#c87a2a", "#3a8a3a")[k])
        if name in ("KITES", "PATANG"):
            for k in range(3):
                hbox(h, x - 3.0 + k * 3.0 - 1.0, x - 3.0 + k * 3.0 + 1.0, 4.4, 6.2,
                     *sorted((sz * 12.9, sz * 13.0)),
                     ("#ff3a6a", "#3a8aff", "#ffd23a")[k], collide=False)
    # cows lying in the street, and an auto-rickshaw or two
    for x, z in ((96.0, -3.0), (150.0, 4.0)):
        _cow(b, h, x, z)
    for x, z, col in ((124.0, -5.0, "#2a9a3a"), (186.0, 4.0, MUSTARD)):
        _rickshaw(b, h, x, z, col)
    for x, z in ((100.0, 44.0), (148.0, -44.0)):
        _charpai(b, h, x, z)


def _cow(b, h: Half, x, z, y=0.4):
    """A white cow lying in the road, as cows do: solid, so it is cover."""
    h.box(x, y + 1.3, z, 6.0, 2.6, 3.0, "#f2eee6", studs=True)
    h.box(x - 3.6, y + 2.0, z, 1.8, 1.8, 1.6, "#f2eee6")
    h.box(x - 4.8, y + 1.7, z, 1.0, 1.0, 1.2, "#e8b8a8")
    for dz in (-0.7, 0.7):
        h.cone(x - 3.4, y + 3.3, z + dz, 0.4, 1.0, 0.4, "#e8d8b8", collide=False)
    h.box(x + 1.2, y + 2.65, z, 1.6, 0.1, 1.4, "#c83a3a", collide=False)


def _rickshaw(b, h: Half, x, z, colour, y=0.4):
    """An auto-rickshaw: black and yellow (or green), solid."""
    h.box(x, y + 1.6, z, 7.0, 2.4, 4.2, colour, studs=True)
    h.box(x + 0.8, y + 4.2, z, 5.0, 2.8, 4.4, "#1e1e1e")
    h.box(x - 3.6, y + 2.6, z, 0.2, 2.4, 3.6, "#9fd8e8", collide=False, material="glass", alpha=0.6)
    for dz in (-2.2, 2.2):
        h.cyl(x + 2.2, y + 0.4, z + dz, 1.6, 0.6, 1.6, "#1b1b1b", collide=False,
              r=[math.pi / 2.0, 0.0, 0.0])
    h.cyl(x - 3.0, y + 0.4, z, 1.6, 0.6, 1.6, "#1b1b1b", collide=False,
          r=[math.pi / 2.0, 0.0, 0.0])


def _charpai(b, h: Half, x, z, y=0.0):
    """A string bed: a step high, the place everybody naps."""
    h.box(x, y + 1.4, z, 7.0, 0.4, 3.6, "#e8d8b0", studs=True, decal="wicker")
    for dx in (-3.2, 3.2):
        for dz in (-1.5, 1.5):
            h.box(x + dx, y + 0.6, z + dz, 0.5, 1.2, 0.5, WOOD_DARK)


# ================================================================= outposts
def _chhatri(b, h: Half, cx, cz, name) -> None:
    """A marble chhatri on a plinth: a domed pavilion on eight pillars,
    lattice screens on two sides -- where a team falls back to while its
    flag is out."""
    y = 4.0
    hbox(h, cx - 10.0, cx + 10.0, 0.0, y, cz - 10.0, cz + 10.0, MARBLE, studs=True)
    h.flight_x(cx - 14.8, cx - 10.0, cz - 5.0, cz + 5.0, 0.0, y, MARBLE, fill=0.0)
    h.flight_x(cx + 14.8, cx + 10.0, cz - 5.0, cz + 5.0, 0.0, y, MARBLE, fill=0.0)
    for dx in (-9.0, 0.0, 9.0):
        for dz in (-9.0, 9.0):
            h.box(cx + dx, y + 4.5, cz + dz, 2.0, 9.0, 2.0, WHITE)
    for dx in (-9.0, 9.0):
        h.box(cx + dx, y + 4.5, cz, 2.0, 9.0, 2.0, WHITE)
    # the screens: solid stone lattice, cover
    for dz in (-9.0, 9.0):
        for a, c in ((cx - 8.0, cx - 1.0), (cx + 1.0, cx + 8.0)):
            hbox(h, a, c, y, y + 6.0, cz + dz - 0.4, cz + dz + 0.4, MARBLE, decal="stepwells_jali")
    hbox(h, cx - 10.0, cx + 10.0, y + 9.0, y + 10.2, cz - 10.0, cz + 10.0, MARBLE, studs=True)
    chhatri_top(b, h.x(cx), y + 10.2, cz, 14.0, MARBLE)
    for dx in (-8.0, 8.0):
        for dz in (-8.0, 8.0):
            chhatri_top(b, h.x(cx + dx), y + 10.2, cz + dz, 2.4, MARBLE)
    for k, dz in enumerate((-4.0, 4.0)):
        b.outpost(h.team, h.x(cx), y, cz + dz, h.yaw_in)
    hbox(h, cx - 0.4, cx + 0.4, y + 7.0, y + 9.0, cz - 0.4, cz + 0.4, "#3a2a1a", collide=False)
    hbox(h, cx - 0.7, cx + 0.7, y + 5.8, y + 7.0, cz - 0.7, cz + 0.7, LAMP, material="neon",
         collide=False)
    del name


# =================================================================== haveli
def _haveli(b, h: Half) -> None:
    """The merchant's haveli north of the street: a big blue block with a
    roof garden, a stair up its north face, painted elephants by its door."""
    x0, x1, z0, z1 = 98.0, 144.0, 56.0, 84.0
    hbox(h, x0, x1, 0.0, 14.0, z0, z1, INDIGO_DEEP, studs=True)
    h.flight_x(x0 - 1.0, x0 + 18.2, z1, z1 + 8.0, 0.0, 14.0, STONE, fill=0.0)
    for lo, hi in ((x0 + 22.0, x1),):
        hbox(h, lo, hi, 14.0, 15.4, z1 - 0.8, z1, WHITE)
    hbox(h, x0, x1, 14.0, 15.4, z0, z0 + 0.8, WHITE)
    hbox(h, x1 - 0.8, x1, 14.0, 15.4, z0 + 0.8, z1 - 0.8, WHITE)
    # the roof garden: planters, a swing, a pigeon coop
    for x in (108.0, 120.0, 132.0):
        hbox(h, x - 2.0, x + 2.0, 14.0, 15.6, 62.0, 66.0, STONE_DARK, studs=True)
        h.sphere(x, 17.0, 64.0, 3.6, 2.8, 3.6, "#3a9a3a", collide=False)
    panel(b, h.x(121.0), 5.0, z0, 4.0, 8.0, "z-", MARIGOLD, decal="stepwells_door")
    for x in (106.0, 136.0):
        panel(b, h.x(x), 6.0, z0, 6.0, 6.0, "z-", "#f2d8b0", decal="stepwells_elephant")
    for x in (104.0, 114.0, 128.0, 138.0):
        jharokha(b, h.x(x), 7.6, z0, "z-", w=3.0, c=INDIGO, trim=WHITE, solid=False)


# =================================================================== market
def _market(b, h: Half) -> None:
    """The kite market south of the street: rows of stalls under striped
    awnings, spools and kites stacked high."""
    colours = ("#c83a3a", TURQ, MARIGOLD, "#8a3ab8", PARROT, "#ff5aa8")
    k = 0
    for x in (96.0, 116.0, 136.0):
        for z in (-60.0, -76.0):
            hbox(h, x - 5.0, x + 5.0, 0.0, 2.6, z - 2.0, z + 2.0, WOOD, studs=True)
            for dx in (-4.6, 4.6):
                for dz in (-2.6, 2.6):
                    h.box(x + dx, 4.2, z + dz, 0.4, 8.4, 0.4, WOOD_DARK)
            hbox(h, x - 5.4, x + 5.4, 8.4, 8.8, z - 3.0, z + 3.0, colours[k % 6],
                 decal="stepwells_awning")
            for i in range(3):
                h.cyl(x - 3.0 + i * 3.0, 3.2, z, 1.4, 1.2, 1.4, colours[(k + i + 1) % 6])
            k += 1


# ===================================================================== hill
def _hill(b, h: Half) -> None:
    """The farmed hill south of town: terraces of mustard and millet two
    high a step, a small temple with its shikhara on top, the banyan."""
    cx, cz, rx, rz = HILL
    tiers = []
    for k in range(6):
        f = 1.0 - k * 0.15
        tiers.append(kit.ellipse_rects(h.x(cx), cz, rx * f, rz * f, band=6.0))
    colours = (SAND_DARK, FIELD, MUSTARD, FIELD_DARK, FIELD, SAND_LIGHT)
    top = kit.tier_stack(b, tiers, 0.0, [2.0], colours, studs=True)
    # the temple on the top tier
    tx, tz = cx, cz
    hbox(h, tx - 8.0, tx + 8.0, top, top + 2.0, tz - 8.0, tz + 8.0, STONE_LIGHT, studs=True)
    y = top + 2.0
    room_walls(b, h.r(tx - 6.0, tx + 2.0, tz - 4.0, tz + 4.0), 1.0, y, y + 8.0, STONE_LIGHT,
               doors={h.inward: [(-2.0, 2.0, y + 6.0)]})
    hbox(h, tx - 6.0, tx + 2.0, y + 8.0, y + 9.0, tz - 4.0, tz + 4.0, STONE)
    for k in range(5):
        w = 8.0 - k * 1.3
        hbox(h, tx - 2.0 - w / 2.0, tx - 2.0 + w / 2.0, y + 9.0 + k * 3.0, y + 12.0 + k * 3.0,
             tz - w / 2.0, tz + w / 2.0, STONE if k % 2 else STONE_LIGHT)
    h.cyl(tx - 2.0, y + 24.6, tz, 3.4, 1.2, 3.4, STONE_LIGHT)
    h.sphere(tx - 2.0, y + 25.9, tz, 1.4, 1.6, 1.4, MARIGOLD, collide=False, material="metal")
    h.box(tx - 2.0, y + 28.2, tz, 0.2, 3.0, 0.2, WOOD_DARK, collide=False)
    h.box(tx - 1.0, y + 29.0, tz, 2.0, 1.2, 0.1, SAFFRON, collide=False)
    # the porch: four pillars and a flat roof
    for dx in (3.0, 7.0):
        for dz in (-3.4, 3.4):
            h.box(tx + dx, y + 3.5, tz + dz, 1.0, 7.0, 1.0, STONE_LIGHT)
    hbox(h, tx + 2.0, tx + 8.0, y + 7.0, y + 7.8, tz - 4.4, tz + 4.4, STONE)
    b.rig("stepwells_bell", h.x(tx + 5.0), y + 7.0, tz, team=h.team)
    # the banyan: a great trunk, roots coming down, a canopy over the hill
    bx, bz = cx + 30.0, cz + 8.0
    by = b.surface(h.x(bx), bz, 40.0)
    h.cyl(bx, by + 8.0, bz, 5.0, 16.0, 5.0, "#7a5a3a")
    for k in range(6):
        a = k * math.pi / 3.0 + 0.3
        rx_, rz_ = bx + math.cos(a) * 8.0, bz + math.sin(a) * 8.0
        ry = b.surface(h.x(rx_), rz_, 40.0)
        h.cyl(rx_, (ry + by + 15.0) / 2.0, rz_, 0.8, by + 15.0 - ry, 0.8, "#8a6a4a")
    for dx, dz, s in ((0.0, 0.0, 1.0), (7.0, 4.0, 0.8), (-6.0, -5.0, 0.85), (4.0, -8.0, 0.75)):
        h.sphere(bx + dx, by + 18.0, bz + dz, 20.0 * s, 9.0 * s, 18.0 * s, "#3f8a3a", collide=False)


# ======================================================================= rim
def _rim(b, h: Half) -> None:
    """Round the well: a low wall on the rim (cover for whoever holds it),
    chhatris on the back corners, the banner mast, the Persian wheel."""
    x0, x1 = WELL_X
    for sz in (-1, 1):
        zz = sz * (WELL_Z + 0.5)
        for lo, hi in ((GAL_X, STAIR_X[0] - 1.0), (STAIR_X[1] + 1.0, x1 + 1.0)):
            hbox(h, lo, hi, 0.0, 2.4, zz - 0.5, zz + 0.5, STONE_LIGHT)
    for lo, hi in ((-WELL_Z, -7.0), (7.0, WELL_Z)):
        hbox(h, x1, x1 + 1.0, 0.0, 2.4, lo, hi, STONE_LIGHT)
    # the back corners: raised chhatris, a stair up each
    for sz in (-1, 1):
        cx, cz = 296.0, sz * 60.0
        hbox(h, cx - 7.0, cx + 7.0, 0.0, 4.0, cz - 7.0, cz + 7.0, STONE, studs=True)
        h.flight_z(sz * 47.0, sz * 53.0, cx - 4.0, cx + 4.0, 0.0, 4.0, STONE_DARK, fill=0.0)
        for dx in (-6.0, 6.0):
            for dz in (-6.0, 6.0):
                h.box(cx + dx, 8.5, cz + dz, 1.4, 9.0, 1.4, MARBLE)
        hbox(h, cx - 7.0, cx + 7.0, 13.0, 14.0, cz - 7.0, cz + 7.0, MARBLE)
        chhatri_top(b, h.x(cx), 14.0, cz, 11.0, MARBLE)
    kit.banner_mast(b, h.x(300.0), 0.0, 0.0, 32.0, h.team, h.inward)
    # the Persian wheel at the back of the well, its ox in the yard
    b.rig("stepwells_rahat", h.x(x1 - 4.0), 2.0, 26.0, yaw=(math.pi / 2.0) * -h.sx,
          ox_p=[h.x(298.0), 0.0, 26.0], r=7.0)
    hbox(h, 290.0, 306.0, 0.0, 0.3, 18.0, 34.0, SAND_DARK, collide=False)
    h.cyl(298.0, 1.0, 26.0, 2.0, 2.0, 2.0, WOOD_DARK)
    h.box(286.0, 1.0, 26.0, 4.0, 2.0, 8.0, STONE_DARK, studs=True)


# ================================================================ north bank
def _north_bank(b, h: Half) -> None:
    """North of the nullah: dunes, a palm grove, the camel fair's pens."""
    for cx, cz, rx, rz in ((80.0, 168.0, 30.0, 18.0), (230.0, 176.0, 40.0, 20.0),
                           (150.0, 190.0, 30.0, 12.0)):
        kit.mound(b, h.x(cx), cz, rx, rz, 3, 2.0, [SAND_DARK, SAND, SAND_LIGHT], band=6.0)
    for x, z in ((40.0, 150.0), (52.0, 160.0), (120.0, 150.0), (186.0, 152.0), (276.0, 150.0)):
        y = b.surface(h.x(x), z, 30.0)
        h.cyl(x, y + 7.0, z, 1.4, 14.0, 1.4, "#8a6a42")
        for k in range(6):
            a = k * math.pi / 3.0
            h.box(x + math.cos(a) * 3.0, y + 14.0, z + math.sin(a) * 3.0, 6.0, 0.4, 1.6, "#3a9a3a",
                  collide=False, r=[0.0, -a, 0.35])
    # the camel pens
    for x0, x1, z0, z1 in ((150.0, 190.0, 146.0, 176.0),):
        for zz in (z0, z1):
            hbox(h, x0, x1, 0.0, 2.6, zz - 0.4, zz + 0.4, WOOD)
        for xx in (x0, x1):
            hbox(h, xx - 0.4, xx + 0.4, 0.0, 2.6, z0 + 0.4, z0 + 10.0, WOOD)
            hbox(h, xx - 0.4, xx + 0.4, 0.0, 2.6, z1 - 10.0, z1 - 0.4, WOOD)
        for x in (160.0, 176.0):
            hbox(h, x - 2.0, x + 2.0, 0.0, 3.0, 160.0, 164.0, "#e8c860", studs=True)
    b.rig("stepwells_camel", h.x(170.0), 0.0, 168.0, seed=h.sx * 3.0)
    b.rig("stepwells_camel", h.x(156.0), 0.0, 152.0, seed=h.sx * 7.0)


# =================================================================== nullah
def _nullah(b: kit.RelayArea) -> None:
    """The nullah: a dry riverbed eight down across the whole town, its
    bed cracked mud, stone ghats down its banks, bridges over it."""
    z0, z1 = NULLAH_Z
    area = rect(-NULLAH_X, NULLAH_X, z0, z1)
    kit.channel(b, area, NULLAH_D, MUD, wall_c=STONE_DARK, studs=True)
    for h in halves(b):
        h.flight_x(186.0, NULLAH_X, z0, z1, -NULLAH_D, 0.0, STONE, fill=-NULLAH_D)
        # ghats down the banks
        h.flight_z(z0, z0 + 9.6, 60.0, 76.0, 0.0, -NULLAH_D, STONE, fill=-NULLAH_D)
        h.flight_z(z1, z1 - 9.6, 130.0, 146.0, 0.0, -NULLAH_D, STONE, fill=-NULLAH_D)
        h.flight_z(z0, z0 + 9.6, 18.0, 32.0, 0.0, -NULLAH_D, STONE, fill=-NULLAH_D)
        # bridges
        for x in (100.0, 166.0):
            hbox(h, x - 6.0, x + 6.0, 0.0, 1.0, z0 - 2.0, z1 + 2.0, STONE_LIGHT, studs=True)
            for xx in (x - 6.0, x + 5.2):
                hbox(h, xx, xx + 0.8, 1.0, 2.6, z0 - 2.0, z1 + 2.0, STONE)
        # boulders and dead thorn bushes on the bed
        for x, z in ((48.0, 120.0), (120.0, 131.0), (150.0, 118.0)):
            kit.boulder(b, h.x(x), z, -NULLAH_D, 1.4, "#c8a878")
        for x, z in ((86.0, 128.0), (140.0, 121.0)):
            h.cyl(x, -NULLAH_D + 1.0, z, 3.0, 2.0, 3.0, "#8a6a3a")
    box(b, -6.0, 6.0, 0.0, 1.0, z0 - 2.0, z1 + 2.0, STONE_LIGHT, studs=True)
    for sx in (-1, 1):
        box(b, sx * 6.0 - (0.8 if sx > 0 else 0.0), sx * 6.0 + (0.0 if sx > 0 else 0.8), 1.0, 2.6,
            z0 - 2.0, z1 + 2.0, STONE)


# ================================================================ caravanserai
def _serai(b: kit.RelayArea) -> None:
    """The caravanserai south of the palace: a walled yard with cells round
    it, gates east, west and north, a well under a dome in the middle."""
    hx, za, zb = SERAI
    area = rect(-hx, hx, zb, za)
    room_walls(b, area, 3.0, 0.0, 12.0, STONE,
               doors={"x-": [(-146.0, -130.0, 10.0)], "x+": [(-146.0, -130.0, 10.0)],
                      "z+": [(-8.0, 8.0, 10.0)]})
    for sx in (-1, 1):
        for zc in (-112.0, -164.0):
            box(b, *sorted((sx * (hx - 3.0), sx * (hx - 10.0))), 0.0, 8.0, zc - 6.0, zc + 6.0,
                STONE_LIGHT, studs=True)
    # the well under its dome
    b.cyl([0.0, 1.2, -138.0], [10.0, 2.4, 10.0], STONE_LIGHT, studs=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([sx * 6.0, 5.0, -138.0 + sz * 6.0], [1.2, 10.0, 1.2], WHITE)
    b.box([0.0, 10.4, -138.0], [14.0, 0.8, 14.0], WHITE)
    chhatri_top(b, 0.0, 10.8, -138.0, 12.0, WHITE)
    b.rig("stepwells_camel", 0.0, 0.0, -116.0, seed=11.0)
    b.rig("stepwells_camel", 0.0, 0.0, -162.0, seed=5.0)
    # the arcade of cells round the yard: piers, lintels, painted arches
    for sx in (-1, 1):
        for z in (-104.0, -120.0, -152.0, -168.0):
            box(b, *sorted((sx * (hx - 3.0), sx * (hx - 5.0))), 0.0, 9.0, z - 1.0, z + 1.0, STONE_LIGHT)
            panel(b, sx * (hx - 3.0), 5.0, z + 4.0 if z < -136 else z - 4.0,
                  4.0, 7.0, "x+" if sx < 0 else "x-", "#e8c898", decal="stepwells_arch")
    for sz_z in (-99.0, -177.0):
        face = "z-" if sz_z > -138 else "z+"
        for x in (-40.0, -24.0, 24.0, 40.0):
            panel(b, x, 5.0, sz_z + (-0.0 if face == "z-" else 0.0), 6.0, 7.0, face, "#e8c898",
                  decal="stepwells_arch")
    # bales, sacks and a trough in the yard
    for sx in (-1, 1):
        box(b, *sorted((sx * 18.0, sx * 26.0)), 0.0, 3.0, -128.0, -122.0, "#e8c860", studs=True)
        box(b, *sorted((sx * 20.0, sx * 24.0)), 3.0, 5.4, -127.0, -123.0, "#e0b850", studs=True)
        b.cyl([sx * 30.0, 1.4, -150.0], [3.0, 2.8, 3.0], "#c8a878")
        b.cyl([sx * 33.4, 1.4, -151.0], [3.0, 2.8, 3.0], "#b8986a")
    box(b, -6.0, 6.0, 0.0, 1.6, -158.0, -155.0, STONE_DARK, studs=True)
    kit.board_letters(b, 0.0, 11.0, SERAI[1], "SERAI", 1.8, STONE_DARK, "#ffe8c0",
                      facing="z+", solid=False, depth=0.12)


# ============================================================ second rows
def _rows(b, h: Half) -> None:
    """The second rows of the blue town, north and south of the back
    alleys, and the low houses along the nullah bank."""
    rng = random.Random(0x2B0)
    blues = (INDIGO_MID, INDIGO_LIGHT, INDIGO, "#5a90e0", INDIGO_DEEP)
    k = 0
    for sz in (-1, 1):
        for x0, x1, za, zb, hgt in ((64.0, 90.0, 51.0, 75.0, 14.0), (152.0, 170.0, 51.0, 71.0, 10.0)):
            zlo, zhi = sorted((sz * za, sz * zb))
            door = "z-" if sz > 0 else "z+"
            _house(b, h, x0, x1, zlo, zhi, hgt, blues[k % 5], rng, door=door)
            k += 1
        # roof clutter: black water tanks
        for x, z, top in ((70.0, 62.0, 14.0), (160.0, 60.0, 10.0)):
            h.cyl(x, top + 1.6, sz * z, 3.0, 3.2, 3.0, "#2a2a2a")
    # low houses on the bank, flat roofs to stand on
    for x0, x1, z0, z1 in ((64.0, 84.0, 86.0, 104.0), (112.0, 132.0, 90.0, 106.0)):
        _house(b, h, x0, x1, z0, z1, 8.0, rng.choice(blues), rng, door="z-")
        h.flight_x(x1 + 9.6, x1, z0 + 1.0, z0 + 9.0, 0.0, 8.0, STONE, fill=0.0)
    # the dhobi ghat: washing stones on the bank and lines of washing
    for x in (88.0, 96.0, 104.0):
        h.box(x, 0.8, 110.0, 4.0, 1.6, 3.0, STONE_LIGHT, studs=True)
    for x, z, w in ((96.0, 100.0, 18.0), (150.0, -100.0, 16.0)):
        b.rig("stepwells_laundry", h.x(x), 0.0, z, w=w, seed=x * 0.3 + h.sx)
        for dx in (-w / 2.0, w / 2.0):
            h.box(x + dx, 3.5, z, 0.6, 7.0, 0.6, WOOD_DARK)
    # the south row's yard: haystacks
    for x, z in ((100.0, -96.0), (126.0, -100.0)):
        h.cyl(x, 2.0, z, 6.0, 4.0, 6.0, "#e8c860", studs=True)
        h.cone(x, 5.4, z, 6.6, 2.8, 6.6, "#d8b850", collide=False)


def _well_yards(b, h: Half) -> None:
    """The ground round each well: dunes, the well-keeper's house, a halt
    of camel tents, troughs, and the golden kite's hidden shrine."""
    for cx, cz, rx, rz, lv in ((240.0, 92.0, 40.0, 14.0, 3), (262.0, -96.0, 40.0, 16.0, 3),
                               (282.0, -170.0, 26.0, 24.0, 4)):
        kit.mound(b, h.x(cx), cz, rx, rz, lv, 2.0, [SAND_DARK, SAND, SAND_LIGHT, SAND], band=4.0)
    # the well-keeper's house, its roof shrine the golden kite flies from
    x0, x1, z0, z1 = 286.0, 306.0, 76.0, 98.0
    _house(b, h, x0, x1, z0, z1, 10.0, INDIGO_DEEP, random.Random(0x6D), door="z-")
    hbox(h, 294.0, 298.0, 10.0, 12.6, 85.0, 89.0, MARBLE, studs=True)
    hbox(h, 294.4, 297.6, 12.6, 13.2, 85.4, 88.6, MARIGOLD, material="metal")
    b.rig("stepwells_golden_kite", h.x(296.0), 13.2, 87.0)
    # the camel halt: tents and a fire
    for x, z in ((262.0, -132.0), (290.0, -140.0)):
        for dx in (-5.0, 5.0):
            for dz in (-4.0, 4.0):
                h.box(x + dx, 3.5, z + dz, 0.5, 7.0, 0.5, WOOD_DARK)
        hbox(h, x - 5.6, x + 5.6, 7.0, 7.6, z - 4.6, z + 4.6, "#c83a3a" if x < 280 else "#e8a020",
             decal="stepwells_awning")
        hbox(h, x - 3.0, x + 3.0, 0.0, 1.0, z - 2.0, z + 2.0, "#8a3a5a", studs=True, decal="felt")
    b.rig("hearth_fire", h.x(276.0), 0.4, -150.0, w=2.6, h=2.4)
    h.cyl(276.0, 0.2, -150.0, 4.0, 0.4, 4.0, "#5a4a3a", studs=True)
    # troughs and water pots by the well
    for z in (-62.0, 62.0):
        hbox(h, 244.0, 256.0, 0.0, 1.6, z - 1.5, z + 1.5, STONE_DARK, studs=True)
        hbox(h, 244.4, 255.6, 1.6, 1.66, z - 1.1, z + 1.1, WATER, collide=False, material="glass",
             alpha=0.8)
    for x, z in ((222.0, 60.0), (226.0, 61.0), (224.0, 64.0), (270.0, -61.0), (273.0, -63.0)):
        h.sphere(x, 1.2, z, 2.4, 2.4, 2.4, "#b85a2a")


def _khejri(b, h: Half, x, z, s=1.0):
    """A khejri tree: a twisted trunk and a flat, feathery crown."""
    y = b.surface(h.x(x), z, 30.0)
    h.cyl(x, y + 4.0 * s, z, 1.4 * s, 8.0 * s, 1.4 * s, "#6a4a2e")
    for k in range(3):
        a = k * 2.1 + x * 0.1
        h.box(x + math.cos(a) * 2.2 * s, y + 8.4 * s, z + math.sin(a) * 2.2 * s, 5.0 * s, 0.6 * s,
              0.6 * s, "#5a3e26", collide=False, r=[0.0, a, 0.5])
    h.sphere(x, y + 9.6 * s, z, 12.0 * s, 3.6 * s, 11.0 * s, "#6a9a3a", collide=False)
    h.sphere(x + 2.0 * s, y + 10.8 * s, z - 1.0 * s, 7.0 * s, 2.6 * s, 7.0 * s, "#7aaa4a",
             collide=False)


def _terrain(b, h: Half) -> None:
    """No bare sand: dunes in the corners, khejri trees, rock outcrops by
    the wall, paving painted round the well and down the lanes, cattle
    in the nullah."""
    for cx, cz, rx, rz, lv in ((292.0, 128.0, 18.0, 12.0, 2), (70.0, 204.0, 26.0, 6.0, 2),
                               (230.0, -200.0, 50.0, 10.0, 2), (74.0, -150.0, 14.0, 22.0, 2),
                               (300.0, -60.0, 10.0, 6.0, 2)):
        kit.mound(b, h.x(cx), cz, rx, rz, lv, 2.0, [SAND_DARK, SAND_LIGHT], band=4.0)
    for x, z, s in ((100.0, 182.0, 1.0), (64.0, 196.0, 0.9), (262.0, 128.0, 1.1), (214.0, 104.0, 0.8),
                    (70.0, -96.0, 1.0), (232.0, -150.0, 1.2), (300.0, -200.0, 0.9),
                    (76.0, -196.0, 1.0), (300.0, 196.0, 1.0), (196.0, -116.0, 0.9)):
        _khejri(b, h, x, z, s)
    rng = random.Random(0xB0)
    for cx, cz in ((304.0, 186.0), (250.0, 204.0), (304.0, -110.0), (160.0, -208.0), (30.0, 204.0)):
        for k in range(3):
            s = rng.uniform(1.2, 2.2)
            kit.boulder(b, h.x(cx + rng.uniform(-5.0, 5.0)), cz + rng.uniform(-4.0, 4.0), 0.0, s,
                        rng.choice(("#b88a5a", "#c89a6a", "#a87a4a")))
    # paving: round the well's rim, down the middle lanes, in the alleys
    paint = "#e8c898"
    for sz in (-1, 1):
        zlo, zhi = sorted((sz * 49.2, sz * 58.0))
        hbox(h, GAL_X, 283.0, 0.0, 0.06, zlo, zhi, paint, collide=False)
        zlo, zhi = sorted((sz * 35.2, sz * 50.8))
        hbox(h, 64.0, 152.0, 0.0, 0.06, zlo, zhi, "#d8b480", collide=False)
    hbox(h, 186.0, 199.8, 0.0, 0.06, -46.0, 46.0, paint, collide=False)
    # the south lane: a round well with its pulley, a shrine with a flag,
    # bundles of firewood -- something to duck behind every few strides
    wx, wz = 200.0, -78.0
    h.cyl(wx, 1.4, wz, 9.0, 2.8, 9.0, STONE_LIGHT, studs=True)
    h.cyl(wx, 2.86, wz, 6.4, 0.08, 6.4, "#1a4a4a", collide=False)
    for dx in (-3.6, 3.6):
        h.box(wx + dx, 6.0, wz, 0.6, 6.4, 0.6, WOOD_DARK)
    h.box(wx, 9.4, wz, 8.0, 0.5, 0.5, WOOD_DARK, collide=False)
    h.cyl(wx, 8.6, wz, 1.4, 0.6, 1.4, "#8a8a8a", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    sx_, sz_ = 84.0, -122.0
    hbox(h, sx_ - 5.0, sx_ + 5.0, 0.0, 2.0, sz_ - 5.0, sz_ + 5.0, STONE, studs=True)
    hbox(h, sx_ - 2.5, sx_ + 2.5, 2.0, 7.0, sz_ - 2.5, sz_ + 2.5, "#f2d0a0")
    hbox(h, sx_ - 3.0, sx_ + 3.0, 7.0, 7.8, sz_ - 3.0, sz_ + 3.0, STONE_DARK)
    chhatri_top(b, h.x(sx_), 7.8, sz_, 4.6, "#f2d0a0")
    h.box(sx_ + 2.0, 12.0, sz_, 0.2, 6.0, 0.2, WOOD_DARK, collide=False)
    h.box(sx_ + 3.2, 14.2, sz_, 2.4, 1.4, 0.1, SAFFRON, collide=False)
    for x, z in ((168.0, -114.0), (120.0, -108.0), (240.0, -60.0)):
        hbox(h, x - 3.0, x + 3.0, 0.0, 2.4, z - 1.5, z + 1.5, "#8a6a42", studs=True, decal="planks")
    # outside the serai: a row of traders' stalls along its west and east walls
    for z in (-112.0, -160.0):
        hbox(h, 58.0, 64.0, 0.0, 2.6, z - 4.0, z + 4.0, WOOD, studs=True)
        for dz in (-3.6, 3.6):
            h.box(63.6, 4.2, z + dz, 0.4, 8.4, 0.4, WOOD_DARK)
        hbox(h, 56.0, 64.4, 8.4, 8.8, z - 4.4, z + 4.4, ("#c83a3a", TURQ)[z < -130], decal="stepwells_awning")
    # cattle wandering the dry bed of the nullah
    b.rig("stepwells_cattle", h.x(120.0), -NULLAH_D, 126.0, n=4, seed=h.sx * 9.0,
          area=_placed(b, h.r(60.0, 180.0, NULLAH_Z[0] + 3.0, NULLAH_Z[1] - 3.0)))


# ================================================================== centre
def _centre(b: kit.RelayArea) -> None:
    """Between the palace and the nullah, the pigeon tower on its
    platform; south of the palace, the kite ground."""
    # the kabutar khana: a tower for the pigeons, fed every morning
    box(b, -9.0, 9.0, 0.0, 2.0, 70.0, 88.0, STONE_LIGHT, studs=True)
    b.cyl([0.0, 9.0, 79.0], [3.4, 14.0, 3.4], STONE)
    b.cyl([0.0, 16.6, 79.0], [12.0, 1.2, 12.0], STONE_LIGHT, collide=False)
    b.add("hemi", [0.0, 19.2, 79.0], [9.0, 5.4, 9.0], WHITE, collide=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([sx * 4.0, 18.0, 79.0 + sz * 4.0], [0.6, 3.2, 0.6], STONE, collide=False)
    b.rig("stepwells_pigeons", 0.0, 17.0, 79.0, n=14, r=40.0)
    for sx in (-1, 1):
        box(b, *sorted((sx * 22.0, sx * 40.0)), 0.0, 2.0, 60.0, 98.0, STONE, studs=True)
        b.cyl([sx * 31.0, 6.0, 90.0], [1.8, 8.0, 1.8], "#7a5a3a")
        b.sphere([sx * 31.0, 13.0, 90.0], [13.0, 8.0, 13.0], "#3f8a3a", collide=False)
        for z in (66.0, 74.0):
            box(b, *sorted((sx * 25.0, sx * 32.0)), 2.0, 3.2, z - 1.2, z + 1.2, WOOD, studs=True)
    # the paths from the palace's doors, paved
    box(b, -6.0, 6.0, 0.0, 0.06, 40.2, 69.8, "#e8c898", collide=False)
    box(b, -6.0, 6.0, 0.0, 0.06, -57.8, -40.2, "#e8c898", collide=False)
    # the kite ground south of the palace: a terrace a step up, children
    # flying kites from it, the kite-maker's stall
    box(b, -40.0, 40.0, 0.0, 2.0, -88.0, -58.0, SAND_LIGHT, studs=True)
    box(b, -26.0, 26.0, 2.0, 4.0, -82.0, -64.0, STONE_LIGHT, studs=True)
    for sx in (-1, 1):
        b.rig("stepwells_kites", sx * 14.0, 4.0, -72.0, n=3, seed=sx * 5.0 + 2.0, kid=True)
        b.cyl([sx * 34.0, 4.0, -66.0], [1.6, 4.0, 1.6], "#7a5a3a")
        b.sphere([sx * 34.0, 9.0, -66.0], [10.0, 6.0, 10.0], "#4a9a3a", collide=False)
    b.box([0.0, 5.3, -80.0], [10.0, 2.6, 3.0], WOOD, studs=True)
    for sx in (-1, 1):
        b.box([sx * 4.6, 7.8, -80.0], [0.4, 7.6, 0.4], WOOD_DARK)
    b.box([0.0, 11.8, -80.0], [10.4, 0.4, 4.0], "#c83a3a", decal="stepwells_awning")
    # the snake charmer sat on the kite ground's lower step, his basket in
    # front of him (both on it, not floating off its edge)
    b.rig("stepwells_cobra", 0.0, 2.0, -62.5)


def _cenotaphs(b: kit.RelayArea) -> None:
    """North of the nullah: the royal cenotaphs, white marble chhatris on a
    stepped platform -- the last high ground before the wall."""
    for k, (hx_, z0, z1) in enumerate(((46.0, 150.0, 198.0), (38.0, 156.0, 192.0),
                                       (30.0, 162.0, 186.0))):
        box(b, -hx_, hx_, 2.0 * k, 2.0 * k + 2.0, z0, z1, MARBLE if k % 2 == 0 else "#e4ddd2",
            studs=True)
    y = 6.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([sx * 8.0, y + 5.0, 174.0 + sz * 8.0], [1.6, 10.0, 1.6], MARBLE)
        b.box([sx * 8.0, y + 5.0, 174.0], [1.6, 10.0, 1.6], MARBLE)
    for sz in (-1, 1):
        b.box([0.0, y + 5.0, 174.0 + sz * 8.0], [1.6, 10.0, 1.6], MARBLE)
    box(b, -9.0, 9.0, y + 10.0, y + 11.2, 165.0, 183.0, MARBLE)
    chhatri_top(b, 0.0, y + 11.2, 174.0, 14.0, MARBLE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * 22.0, 174.0 + sz * 9.0
            for dx in (-2.0, 2.0):
                for dz in (-2.0, 2.0):
                    b.box([cx + dx, y + 3.0, cz + dz], [0.8, 6.0, 0.8], MARBLE)
            box(b, cx - 2.8, cx + 2.8, y + 6.0, y + 6.8, cz - 2.8, cz + 2.8, MARBLE)
            chhatri_top(b, cx, y + 6.8, cz, 5.0, MARBLE)
    b.rig("stepwells_peacock", 0.0, y, 160.0, seed=1.0)


# ===================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """The city wall round it all -- sandstone, battlemented, bastions at
    the corners and along it -- and the desert beyond, the fort on its rock."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, 22.0, STONE)
    # merlons along the top, out of anybody's reach
    for sz in (-1, 1):
        n = 40
        for i in range(n):
            x = -hx - m + (i + 0.5) * (2 * (hx + m)) / n
            box(b, x - 3.0, x + 3.0, 22.0, 25.0, *sorted((sz * (hz + m), sz * (hz + m - 3.0))),
                STONE_LIGHT, collide=False)
    for sx in (-1, 1):
        n = 28
        for i in range(n):
            z = -hz + (i + 0.5) * (2 * hz) / n
            box(b, *sorted((sx * (hx + m), sx * (hx + m - 3.0))), 22.0, 25.0, z - 3.0, z + 3.0,
                STONE_LIGHT, collide=False)
    # bastions: round towers standing out from the wall's outer face
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.cyl([sx * (hx + m), 15.0, sz * (hz + m)], [30.0, 30.0, 30.0], STONE_DARK,
                  collide=False)
            b.cyl([sx * (hx + m), 31.0, sz * (hz + m)], [32.0, 2.0, 32.0], STONE, collide=False)
        for z in (-110.0, 110.0):
            b.cyl([sx * (hx + m + 8.0), 13.0, z], [22.0, 26.0, 22.0], STONE_DARK, collide=False)
    for x in (-150.0, 0.0, 150.0):
        for sz in (-1, 1):
            b.cyl([x, 13.0, sz * (hz + m + 8.0)], [22.0, 26.0, 22.0], STONE_DARK, collide=False)
    kit.backdrop(b, "hills", 0.0, random.Random(0x57E9), colours=["#e0b878", "#d4a868", "#e8c48c"],
                 depth=90.0)
    # the fort on its rock, far off to the north: a crag of red stone and
    # the walls and palaces stacked along its top
    zf = hz + 330.0
    for x, w, hgt, d in ((-150.0, 150.0, 60.0, 90.0), (-40.0, 180.0, 90.0, 110.0),
                         (90.0, 160.0, 74.0, 96.0), (190.0, 120.0, 44.0, 80.0)):
        b.sphere([x, hgt * 0.3, zf + 10.0], [w, hgt * 1.4, d], "#a8724a", collide=False)
    box(b, -120.0, 130.0, 60.0, 92.0, zf - 18.0, zf - 8.0, "#c48a5a", collide=False)
    for x0, x1, top in ((-110.0, -50.0, 112.0), (-40.0, 30.0, 124.0), (40.0, 110.0, 108.0)):
        box(b, x0, x1, 88.0, top, zf - 20.0, zf + 10.0, "#d09a64", collide=False)
        for k in range(int((x1 - x0) // 10)):
            box(b, x0 + 2.0 + k * 10.0, x0 + 7.0 + k * 10.0, top, top + 4.0, zf - 20.0, zf - 16.0,
                "#d8a874", collide=False)
    for x in (-60.0, 0.0, 70.0, 120.0):
        b.cyl([x, 100.0, zf - 19.0], [16.0, 40.0, 16.0], "#c48a5a", collide=False)
    b.rig("stepwells_caravan", 0.0, 0.0, -hz - 140.0, len=900.0)
    b.rig("stepwells_caravan", 0.0, 0.0, hz + 160.0, len=800.0, seed=3.0)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the Palace of Winds"), (0, 126, "the nullah"),
                       (0, -138, "the caravanserai")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG_X, 0.0, "the %s stepwell" % team)
        for x, z, name in ((123, 0, "the pol gate"), (166, 94, "the nullah chhatri"),
                           (166, -94, "the market chhatri"), (207, 0, "the gallery"),
                           (150, -158, "the temple hill"), (120, -68, "the kite market"),
                           (120, 70, "the haveli")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-180.0, 70.0, -150.0, -40.0, 0.0, 0.0)
    b.camera(150.0, 60.0, 120.0, 236.0, -16.0, 0.0)
    b.camera(0.0, 90.0, -200.0, 0.0, 10.0, 10.0)
