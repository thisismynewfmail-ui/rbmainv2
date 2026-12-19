"""Sainte-Lavande -- Provence in high summer, the golden end of the day.

Hills striped purple with lavender, a field of sunflowers taller than you,
olive terraces, a perched village along its ridge, a dry riverbed with its
stone bridges, and right across the north an old Roman aqueduct whose
channel is a lane high over everything.  Both teams muster in the lavender
distillery on its rise in the middle, red out of the west wing, blue out of
the east, among the copper stills.  The flags stand on the well heads of
the cloisters of the two abbeys at the ends, each behind its own field of
lavender rows.

Layout (red to the west; mirrored about x = 0)::

    z +210 .... the garrigue: sheep, bories, beehives, the sky's balloon ......
    z +150 ===== THE AQUEDUCT (its channel a lane at 30, stairs at the ends) =====
    z +100  the lavender hill (oak on top)  | the perched village on its ridge | olives
    z    0  DISTILLERY (relay) on its rise  | the lavender field | ABBEY: cloister (flag)
    z  -70                                    the DOVECOTE (outpost)   | the abbey garden
    z -100 ~~~~~~~~~~~~ the dry riverbed, its bridges ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    z -150  the boules ground under the planes | the sunflowers | the abbey's farm
          (outside the south wall, the road the peloton races along)

The BORIE (the other outpost) stands in the lavender field.  Under it all
runs the aqueduct's buried channel, from the stills' cellar stairs to each
abbey's crypt, whose stair comes up in the cloister garth beside the flag.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import Half, carve, halves, rect, room_walls, slab, strip_light

HALF = (300.0, 210.0)
SKY = {"top": "#5c58b4", "horizon": "#ffc496", "sun": [-0.5, 0.6, -0.45],
       "clouds": 0.35, "tint": "#fff0e4"}
AMBIENT = "#c8b4b4"
GROUND = "#9aa86a"
FOG = 1000.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
SAGE = "#8aa070"
SAGE_DARK = "#78905e"
DRY = "#b8b07a"
LAV = ("#8a6ad8", "#a88ae8", "#7a5ac8", "#9a7ae0")
LAV_DARK = "#6a4ab8"
HONEY = "#e0c890"
HONEY_DARK = "#c8b078"
HONEY_LIGHT = "#ecd8a8"
DRYSTONE = "#bdb2a0"
DRYSTONE_DARK = "#a49a88"
TERRACOTTA = "#c4603a"
TERRA_DARK = "#a84e2e"
SUNFLOWER = "#f2c21e"
STALK = "#5f9440"
SOIL = "#8a6a4a"
OLIVE = "#9aaa7a"
OLIVE_DARK = "#7a8a5a"
BARK = "#6a5a48"
SHUTTERS = ("#6a9ac8", "#6a9a7a", "#8aa8c8", "#a87a5a")
COPPER = "#c87a4a"
COPPER_DARK = "#a85a32"
PEBBLE = "#d4c4a4"
WATER = "#4aa8c8"
WHITE = "#f4f0e8"
GLASS = "#e8f0ff"

# ------------------------------------------------------------------ layout
DIST = (56.0, 34.0)                 # the distillery: |x| < 56, |z| < 34
WING_X = (22.0, 56.0)
DIST_Y = 4.0
WALL_TOP = 18.0
PLINTH = ((74.0, 52.0, 2.0), (64.0, 44.0, 4.0))
TUN_Z = (-14.0, -4.0)
T_FLOOR = -12.0
T_END = 264.0
FIELD = (112.0, 212.0, -54.0, 54.0)
ABBEY = (214.0, 300.0, -64.0, 64.0)
ABBEY_Y = 2.0
CLOISTER = (232.0, 288.0, -28.0, 28.0)
GARTH = (240.0, 280.0, -20.0, 20.0)
FLAG = (260.0, 0.0)
CRYPT = (264.0, 288.0, -26.0, -4.0)
CSTAIR = (270.0, 278.0, -18.0, 2.0)
CHURCH = (228.0, 296.0, 28.0, 58.0)
REFECT = (228.0, 296.0, -58.0, -28.0)
WEST = (214.0, 232.0, -28.0, 28.0)
EAST = (288.0, 300.0, -28.0, 28.0)
RIVER = (-110.0, -90.0)
RIVER_D = 6.0
SUNF = (80.0, 208.0, -176.0, -118.0)
AQ = (146.0, 154.0)
AQ_TOP = 30.0
RIDGE = ((100.0, 212.0, 64.0, 132.0, 2.0), (104.0, 208.0, 68.0, 128.0, 4.0),
         (108.0, 204.0, 72.0, 124.0, 6.0), (110.0, 202.0, 76.0, 120.0, 8.0),
         (112.0, 200.0, 80.0, 116.0, 10.0))
LANE_Y = 10.0
GROVE = ((216.0, 66.0, 2.0), (216.0, 88.0, 4.0), (216.0, 110.0, 6.0))   # (x0, z0, top) to x 300, z 146
AQ_STAIR = (286.0, 296.0)
BORIE = (141.0, 159.0, 25.0, 43.0)
DOVE = (151.0, 169.0, -81.0, -63.0)
MOUND = (0.0, 100.0, 92.0, 40.0)     # the lavender hill: centre x, z, radii
WALL_LOW = 4.0
WALL_GLASS = 44.0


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
    """A flat panel on a wall face at (x, z), standing ``d`` proud of it."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def sticker(b, x, y, z, w, hgt, facing, decal, d=0.1):
    """A cut-out: only its painted picture shows (an arch's stonework, a
    sunflower's head), the rest of it clear."""
    ox, oz = OUT[facing]
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], "#ffffff",
                 r=[0.0, TURN[facing], 0.0], decal=decal, collide=False, alpha=-1.0)


def terrace(b, area, top, base=0.0, side=HONEY, cap=SAGE, studs=True):
    """A terrace block: stone sides, a skin of turf or paving on top."""
    slab(b, area, top - 0.5, top - 0.5 - base, side)
    slab(b, area, top, 0.5, cap, studs=studs)


def cypress(b, x, z, y, s=1.0):
    b.cyl([x, y + 1.0 * s, z], [1.0 * s, 2.0 * s, 1.0 * s], BARK)
    b.rig("lavande_cypress", x, y + 2.0 * s, z, s=s, seed=round(x * 0.11 + z * 0.07, 2))


def olive(b, x, z, y, s=1.0, lean=1.0):
    """An olive tree: a twisted trunk, a silver-green crown."""
    b.cyl([x, y + 1.6 * s, z], [1.4 * s, 3.2 * s, 1.4 * s], BARK)
    b.cyl([x + lean * 0.6 * s, y + 4.0 * s, z], [1.0 * s, 1.8 * s, 1.0 * s], BARK)
    b.sphere([x, y + 5.4 * s, z], [7.0 * s, 3.6 * s, 7.0 * s], OLIVE, collide=False)
    b.sphere([x + lean * 1.4 * s, y + 6.6 * s, z - 0.8 * s], [4.6 * s, 2.6 * s, 4.6 * s], OLIVE_DARK,
             collide=False)


def plane_tree(b, x, z, y, s=1.0):
    b.cyl([x, y + 4.0 * s, z], [1.3 * s, 8.0 * s, 1.3 * s], "#a8a088")
    b.sphere([x, y + 10.0 * s, z], [10.0 * s, 6.0 * s, 10.0 * s], "#6a9a4a", collide=False)


def _placed(b, r):
    """A rectangle of the area's own given to a rig in the world's
    coordinates (the relay's rig() only moves points under q and *_p)."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


def lavender_row(h: Half, x0, x1, zc, y, k, depth=2.4, hgt=1.6):
    """A row of lavender bushes: low enough to step over, purple."""
    hbox(h, x0, x1, y, y + hgt, zc - depth / 2.0, zc + depth / 2.0, LAV[k % len(LAV)], studs=True)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the distillery", 60.0)
    b.intro = ["Sainte-Lavande -- Provence at the golden end of a summer's day.",
               "Muster in the lavender distillery on its rise; the flags are on the well heads of "
               "the cloisters of the two abbeys at the ends, behind their lavender fields.",
               "The aqueduct's buried channel runs from the stills' cellar stairs to each abbey's "
               "crypt, and its channel on top is a lane high over the whole valley."]
    b.extra.update({"accent": "#a88ae8", "weather": "lavender"})
    holes = [rect(-HALF[0], HALF[0], RIVER[0], RIVER[1])]
    for h in halves(b):
        holes += [h.r(4.0, 20.2, *TUN_Z), h.r(*CRYPT), h.r(*CSTAIR)]
    kit.ground(b, GROUND, soil="#7a6a4a", holes=holes, material="grass")
    _distillery(b)
    _mound(b)
    _aqueduct(b)
    _river(b)
    for h in halves(b):
        _tunnel(b, h)
        _wings(b, h)
        _abbey(b, h)
        _cloister(b, h)
        _church(b, h)
        _field(b, h)
        _borie(b, h)
        _dovecote(b, h)
        _ridge(b, h)
        _grove(b, h)
        _sunflowers(b, h)
        _south(b, h)
        _garrigue(b, h)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# =============================================================== distillery
def _distillery(b: kit.RelayArea) -> None:
    """The lavender distillery on its rise: honey stone, the still room in
    the middle under its tall roof and chimney, the copper stills, the mill
    pond and its wheel on the north side."""
    (ax, az, at), (bx, bz, bt) = PLINTH
    wells = [h.r(4.0, 20.2, *TUN_Z) for h in halves(b)]
    for piece in carve(rect(-ax, ax, -az, az), wells):
        terrace(b, piece, at, side=HONEY_DARK, cap=DRY)
    pond = rect(-12.0, 12.0, 36.0, 44.0)
    for piece in carve(rect(-bx, bx, -bz, bz), [pond] + wells):
        terrace(b, piece, bt, base=at, side=HONEY_DARK, cap="#d8c8a0")
    # the mill pond, sunk in the rise, the wheel turning in it
    slab(b, pond, at + 0.06, 0.06, "#5a7a6a", collide=False)
    kit.water_sheet(b, pond, at + 1.4, WATER, alpha=0.7)
    b.rig("lavande_wheel", 0.0, 9.0, 40.0, r=6.0, w=4.0)
    # the sluice that feeds it, on piers from the hill
    box(b, -2.0, 2.0, 15.0, 16.6, 38.0, 64.0, HONEY_DARK)
    box(b, -1.4, 1.4, 16.6, 16.7, 38.6, 63.4, WATER, collide=False, material="glass", alpha=0.7)
    for zz, foot in ((50.0, at), (62.0, 0.0)):
        box(b, -1.5, 1.5, foot, 15.0, zz - 1.5, zz + 1.5, HONEY_DARK)
    # the still room: front and back walls between the wings, a high roof
    hz = DIST[1]
    area = rect(-WING_X[0], WING_X[0], -hz, hz)
    room_walls(b, area, 2.0, DIST_Y, 26.0, HONEY, sides=("z-", "z+"),
               doors={"z-": [(-8.0, 8.0, DIST_Y + 12.0)],
                      "z+": [(-20.0, -13.0, DIST_Y + 10.0), (13.0, 20.0, DIST_Y + 10.0)]})
    slab(b, area, 27.4, 1.4, TERRACOTTA, studs=True)
    kit.gable(b, area, 27.4, TERRA_DARK, along="z", tiers=3, rise=1.4, overhang=0.6)
    b.cyl([0.0, 36.0, 24.0], [5.0, 24.0, 5.0], "#a85a3a")
    b.cyl([0.0, 48.6, 24.0], [6.0, 1.2, 6.0], "#8a4a2a")
    b.rig("steam", 0.0, 49.4, 24.0, n=10, c="#e8e4ec")
    kit.board_letters(b, 0.0, DIST_Y + 16.0, -hz, "DISTILLERIE", 1.8, HONEY, LAV_DARK,
                      facing="z-", solid=False, depth=0.12)
    strip_light(b, 0.0, 0.0, 26.0, 40.0, "z", "#ffe2b0")
    # the copper stills: two alembics on their fireboxes, their swan necks
    # running to the condenser tubs
    for sx in (-1, 1):
        x = sx * 11.0
        box(b, x - 4.0, x + 4.0, DIST_Y, DIST_Y + 2.4, 8.0, 16.0, "#8a4a32", studs=True)
        b.cyl([x, DIST_Y + 5.4, 12.0], [6.4, 6.0, 6.4], COPPER, material="metal")
        b.add("hemi", [x, DIST_Y + 8.4, 12.0], [6.4, 3.4, 6.4], COPPER_DARK, collide=False)
        b.cyl([x, DIST_Y + 12.2, 12.0], [1.2, 1.6, 1.2], COPPER_DARK, material="metal")
        b.box([x, DIST_Y + 12.6, 17.0], [0.9, 0.9, 9.0], COPPER, material="metal")
        b.cyl([x, DIST_Y + 3.0, 22.0], [5.0, 6.0, 5.0], "#6a7a8a", material="metal")
        b.cyl([x, DIST_Y + 9.4, 21.4], [0.9, 6.8, 0.9], COPPER, material="metal")
        b.rig("hearth_fire", x, DIST_Y + 0.4, 7.6, w=3.0, h=2.0)
        b.rig("steam", x, DIST_Y + 13.0, 12.0, n=6, c="#f0eef4")
    b.rig("lavande_bundles", 0.0, 25.4, 0.0, area=_placed(b, [-18.0, 18.0, -28.0, 28.0]), n=24)
    for sx in (-1, 1):
        for x, z in ((70.0, 48.0), (70.0, -48.0), (40.0, -80.0), (130.0, -84.0), (96.0, 60.0)):
            cypress(b, sx * x, z, b.surface(sx * x, z, 30.0), 1.1)


def _wings(b, h: Half) -> None:
    """A wing of the distillery: the team's muster hall, sacks and crates
    of lavender, the drying loft on its roof up the outside stair; the
    tunnel's stair down from the still room beside it."""
    x0, x1 = WING_X
    hz = DIST[1]
    area = h.r(x0, x1, -hz, hz)
    room_walls(b, area, 3.0, DIST_Y, WALL_TOP, HONEY,
               doors={h.outward: [(-7.0, 7.0, DIST_Y + 10.0)],
                      h.inward: [(-30.0, -18.0, DIST_Y + 9.0), (18.0, 30.0, DIST_Y + 9.0)]})
    slab(b, area, WALL_TOP + 1.4, 1.4, "#d8c8a8", studs=True)
    strip_light(b, h.x(39.0), 0.0, WALL_TOP, 56.0, "z", "#ffe8c0")
    for i in range(3):
        for zz in (-20.0, 20.0):
            b.muster(h.team, h.x(29.5 + 7.5 * i), DIST_Y, zz, h.yaw_out)
    h.sign(x1 - 3.36, DIST_Y + 12.0, 0.0, 12.0, 3.4, "sign_%s" % h.team, "x+")
    # (the still room's corners, and its clerestory over the wing's roof)
    for z0, z1 in ((-hz, -hz + 2.0), (hz - 2.0, hz)):
        hbox(h, 20.0, x0, DIST_Y, 26.0, z0, z1, HONEY)
    hbox(h, 20.0, x0, WALL_TOP + 1.4, 26.0, -hz + 2.0, hz - 2.0, HONEY)
    hbox(h, 28.0, 50.0, DIST_Y, DIST_Y + 0.06, -4.0, 4.0, h.colour, collide=False)
    for zz in (-30.0, 30.0):
        hbox(h, 30.0, 48.0, DIST_Y, DIST_Y + 2.4, zz - 1.2, zz + 1.2, "#b89a6a", studs=True)
    for x, z in ((27.0, -8.0), (27.0, 8.0), (52.0, -26.0), (52.0, 26.0)):
        h.cyl(x, DIST_Y + 1.4, z, 2.6, 2.8, 2.6, "#c8a878")
    # the outside stair up the north face to the roof, and the drying loft
    h.flight_x(62.0, 30.0, hz, hz + 6.0, DIST_Y, WALL_TOP + 1.4, HONEY_DARK, fill=DIST_Y)
    hbox(h, x0, 30.0, DIST_Y, WALL_TOP + 1.4, hz, hz + 6.0, HONEY_DARK, studs=True)
    ly = WALL_TOP + 1.4
    for x in (25.0, 39.0, 53.0):
        for z in (-30.0, 0.0, 30.0):
            h.box(x, ly + 4.0, z, 1.0, 8.0, 1.0, "#8a6a42")
    hbox(h, 24.0, 54.0, ly + 8.0, ly + 9.0, -31.0, 31.0, TERRACOTTA, studs=True)
    b.rig("lavande_bundles", h.x(39.0), ly + 8.0, 0.0, area=_placed(b, h.r(26.0, 52.0, -28.0, 28.0)), n=30)
    for x in (30.0, 48.0):
        hbox(h, x - 2.0, x + 2.0, ly, ly + 1.2, -20.0, 20.0, "#a87a4a", studs=True)
    # the tunnel's stair down from the still room, railed
    for zz in (TUN_Z[0] - 1.0, TUN_Z[1]):
        hbox(h, 4.0, 20.2, DIST_Y, DIST_Y + 2.6, zz, zz + 1.0, "#6a5a48")


# ================================================================== tunnel
def _tunnel(b, h: Half) -> None:
    """The aqueduct's old buried channel: down from the still room, west
    under the fields in lamplight, into the abbey's crypt."""
    z0, z1 = TUN_Z
    h.flight_x(4.0, 23.2, z0, z1, DIST_Y, T_FLOOR, HONEY_DARK, fill=T_FLOOR - 1.0)
    h.slab(23.2, T_END, z0, z1, T_FLOOR, 1.0, "#a89878", studs=True)
    for sz in (-1, 1):
        zz = z0 - 0.5 if sz < 0 else z1 + 0.5
        hbox(h, 4.0, T_END, T_FLOOR, -6.0, zz - 0.5, zz + 0.5, "#b8a888")
    hbox(h, 23.2, T_END, T_FLOOR, T_FLOOR + 0.06, z1 - 1.6, z1 - 0.4, WATER, collide=False,
         material="glass", alpha=0.7)
    for x in range(36, int(T_END), 18):
        strip_light(b, h.x(float(x)), (z0 + z1) / 2.0, -6.0, 5.0, "x", "#ffb050")
    for x in (70.0, 140.0, 210.0):
        panel(b, h.x(x), -9.0, z1, 8.0, 2.4, "z-", "#5a4a3a",
              decal=kit.sign_decal("AQUA SEXTIA", "#5a4a3a", HONEY_LIGHT, 3.3))
    b.rig("lavande_drips", h.x(140.0), -6.2, (z0 + z1) / 2.0, x0=h.x(30.0), x1=h.x(T_END - 4.0))


# =================================================================== mound
def _mound(b: kit.RelayArea) -> None:
    """The lavender hill north of the distillery: contour terraces, a row
    of lavender along every one, the old oak on the top."""
    cx, cz, rx, rz = MOUND
    levels, rise = 5, 2.0
    fracs = [1.0 - 0.72 * k / (levels - 1) for k in range(levels)]
    rings = [kit.ellipse_rects(cx, cz, rx * f, rz * f, 6.0) for f in fracs]
    kit.tier_stack(b, rings, 0.0, [rise], [SAGE, SAGE_DARK, SAGE, SAGE_DARK, "#a8b07a"])
    for k in range(levels - 1):
        y = rise * (k + 1)
        above = {(r[2], r[3]): r for r in rings[k + 1]}
        for r in rings[k]:
            x0, x1, z0, z1 = r
            zc = (z0 + z1) / 2.0
            inner = above.get((z0, z1))
            spans = [(x0 + 1.0, inner[0] - 1.0), (inner[1] + 1.0, x1 - 1.0)] if inner \
                else [(x0 + 1.0, x1 - 1.0)]
            for a, c in spans:
                if c - a < 3.0:
                    continue
                box(b, a, c, y, y + 1.6, zc - 1.2, zc + 1.2, LAV[(k + int(zc)) % len(LAV)], studs=True)
    top = rise * levels
    # the oak on the top, and the truffle pig rooting under it
    b.cyl([0.0, top + 4.0, cz], [2.4, 8.0, 2.4], "#6a5038")
    b.sphere([0.0, top + 11.0, cz], [18.0, 9.0, 14.0], "#5a7a3a", collide=False)
    b.sphere([4.0, top + 14.0, cz + 2.0], [10.0, 6.0, 9.0], "#6a8a44", collide=False)
    b.rig("lavande_pig", 0.0, top, cz - 6.0, r=5.0)


# ================================================================ aqueduct
def _aqueduct(b: kit.RelayArea) -> None:
    """The Roman aqueduct right across the north: two tiers of arches, the
    channel on top a walled lane at 30, stairs up at each end."""
    hx = HALF[0]
    z0, z1 = AQ
    piers = [12.0 + 24.0 * k for k in range(12)]
    for sx in (-1, 1):
        for c in piers:
            lo, hi = sorted((sx * (c - 3.0), sx * (c + 3.0)))
            box(b, lo, hi, 0.0, 18.0, z0, z1, HONEY)
        lo, hi = sorted((sx * 294.0, sx * hx))
        box(b, lo, hi, 0.0, 18.0, z0, z1, HONEY)
    box(b, -hx, hx, 18.0, 21.0, z0, z1, HONEY_DARK)
    uppers = [12.0 * k for k in range(1, 25)]
    box(b, -2.0, 2.0, 21.0, 28.0, z0, z1, HONEY)
    for sx in (-1, 1):
        for c in uppers:
            lo, hi = sorted((sx * (c - 2.0), sx * (c + 2.0)))
            box(b, lo, hi, 21.0, 28.0, z0, z1, HONEY)
        lo, hi = sorted((sx * 296.0, sx * hx))
        box(b, lo, hi, 21.0, 28.0, z0, z1, HONEY)
    box(b, -hx, hx, 28.0, AQ_TOP, z0, z1, HONEY_DARK, studs=True)
    # the channel's walls on top (a gap in the south one where the stairs land)
    for sx in (-1, 1):
        for xa, xb in ((0.0, AQ_STAIR[0]), (AQ_STAIR[1], hx)):
            lo, hi = sorted((sx * xa, sx * xb))
            box(b, lo, hi, AQ_TOP, AQ_TOP + 2.4, z0, z0 + 1.2, HONEY_LIGHT)
        lo, hi = sorted((0.0, sx * hx))
        box(b, lo, hi, AQ_TOP, AQ_TOP + 2.4, z1 - 1.2, z1, HONEY_LIGHT)
    # the arches: cut-outs of their stonework in the tops of the openings
    for sx in (-1, 1):
        edges = [0.0] + [c for p in piers for c in (p - 3.0, p + 3.0)] + [294.0]
        for a, c in [(edges[k], edges[k + 1]) for k in range(2, len(edges) - 1, 2)]:
            w = c - a
            xm = sx * (a + c) / 2.0
            for zz, facing in ((z0, "z-"), (z1, "z+")):
                sticker(b, xm, 13.5, zz, w, 9.0, facing, "lavande_arch")
        ups = [2.0] + [c for p in uppers for c in (p - 2.0, p + 2.0)] + [296.0]
        for k in range(0, len(ups) - 1, 2):
            a, c = ups[k], ups[k + 1]
            if c - a < 1.0:
                continue
            xm = sx * (a + c) / 2.0
            for zz, facing in ((z0, "z-"), (z1, "z+")):
                sticker(b, xm, 25.5, zz, c - a, 5.0, facing, "lavande_arch")
    # the middle arch, the one the two halves share
    for zz, facing in ((z0, "z-"), (z1, "z+")):
        sticker(b, 0.0, 13.5, zz, 18.0, 9.0, facing, "lavande_arch")


# =================================================================== river
def _river(b: kit.RelayArea) -> None:
    """The dry riverbed right across the south: a pebble bed between earth
    banks, boulders, reeds, a trickle; steps down, stone bridges over."""
    z0, z1 = RIVER
    hx = HALF[0]
    kit.channel(b, rect(-hx, hx, z0, z1), RIVER_D, PEBBLE, studs=True)
    box(b, -hx, hx, -RIVER_D, -RIVER_D + 0.06, -101.0, -99.0, WATER, collide=False,
        material="glass", alpha=0.6)
    for h in halves(b):
        rng = random.Random(0x1A7)
        for x0, x1 in ((20.0, 30.0), (200.0, 210.0)):
            h.flight_z(z1, z1 - 6.0, x0, x1, 0.0, -RIVER_D, DRYSTONE, fill=-RIVER_D)
        for x0, x1 in ((100.0, 110.0), (280.0, 290.0)):
            h.flight_z(z0, z0 + 6.0, x0, x1, 0.0, -RIVER_D, DRYSTONE, fill=-RIVER_D)
        for x0, x1 in ((52.0, 64.0), (148.0, 160.0), (238.0, 250.0)):
            hbox(h, x0, x1, -0.2, 1.2, z0 - 2.0, z1 + 2.0, DRYSTONE, studs=True)
            for xa, xb in ((x0, x0 + 1.0), (x1 - 1.0, x1)):
                hbox(h, xa, xb, 1.2, 2.6, z0 - 2.0, z1 + 2.0, DRYSTONE_DARK)
            for xx, facing in ((x0, h.inward), (x1, h.outward)):
                sticker(b, h.x(xx), -3.1, (z0 + z1) / 2.0, z1 - z0, 5.8, facing, "lavande_bridge")
        for k in range(7):
            x = 34.0 + k * 38.0 + rng.uniform(-4.0, 4.0)
            z = rng.uniform(z0 + 3.0, z1 - 3.0)
            if any(a - 3.0 < x < c + 3.0 for a, c in ((52.0, 64.0), (148.0, 160.0), (238.0, 250.0))):
                continue
            s = rng.uniform(2.4, 4.2)
            h.sphere(x, -RIVER_D + s * 0.35, z, s * 1.4, s, s * 1.2, ("#b8ac98", "#a89c88")[k % 2])
        for k in range(10):
            x = 16.0 + k * 28.0
            for zz in (z0 + 0.8, z1 - 0.8):
                h.cone(x, -RIVER_D + 1.4, zz, 0.9, 2.8, 0.9, "#7a9a4a", collide=False)


# =================================================================== abbey
def _abbey(b, h: Half) -> None:
    """The abbey's podium and its ranges round the cloister: the west range
    with the gate, the refectory to the south, the chapter house east."""
    x0, x1, z0, z1 = ABBEY
    y = ABBEY_Y
    cut = [h.r(*CSTAIR)]
    for piece in carve(h.r(x0, x1, z0, z1), cut):
        terrace(b, piece, y, side=HONEY_DARK, cap="#d8c8a8")
    for zc in (-36.0, 36.0):
        h.flight_x(x0 - 4.0, x0, zc - 5.0, zc + 5.0, 0.0, y, HONEY_DARK, fill=0.0, rise=1.0)
    # the west range: the gate through it into the cloister
    wx0, wx1, wz0, wz1 = WEST
    room_walls(b, h.r(wx0, wx1, wz0, wz1), 2.0, y, y + 14.0, HONEY,
               doors={h.inward: [(-6.0, 6.0, y + 11.0)], h.outward: [(-6.0, 6.0, y + 11.0)]})
    hbox(h, wx0 - 0.6, wx1, y + 14.0, y + 15.2, wz0, wz1, "#c8b088", studs=True)
    kit.gable(b, h.r(wx0, wx1, wz0, wz1), y + 15.2, DRYSTONE_DARK, along="z", tiers=3, rise=1.2,
              overhang=0.4)
    sticker(b, h.x(wx0), y + 12.4, 0.0, 12.0, 3.0, h.inward, "lavande_lintel")
    for z in (-18.0, 18.0):
        panel(b, h.x(wx0), y + 8.0, z, 2.4, 4.0, h.inward, "#3a3028", decal="lavande_slit")
    for x, z in ((220.0, -20.0), (226.0, 20.0)):
        hbox(h, x - 1.6, x + 1.6, y, y + 2.6, z - 2.0, z + 2.0, "#8a6a42", studs=True)
    # the refectory: long, plain, a door to the cloister and one out south
    rx0, rx1, rz0, rz1 = REFECT
    room_walls(b, h.r(rx0, rx1, rz0, rz1), 2.0, y, y + 14.0, HONEY,
               doors={"z+": [(*h.xs(252.0, 262.0), y + 10.0)],
                      "z-": [(*h.xs(240.0, 250.0), y + 10.0)],
                      h.inward: [(-50.0, -40.0, y + 10.0)]})
    hbox(h, rx0 - 0.6, rx1, y + 14.0, y + 15.2, rz0 - 0.6, rz1, "#c8b088", studs=True)
    kit.gable(b, h.r(rx0, rx1, rz0, rz1), y + 15.2, DRYSTONE_DARK, along="x", tiers=3, rise=1.2,
              overhang=0.4)
    for x in (238.0, 258.0, 278.0):
        hbox(h, x - 7.0, x + 7.0, y, y + 2.6, -46.0, -40.0, "#8a6a42", studs=True)
    for x in (236.0, 270.0, 286.0):
        panel(b, h.x(x), y + 8.0, rz0, 2.4, 5.0, "z-", "#3a3028", decal="lavande_slit")
    strip_light(b, h.x(262.0), -43.0, y + 14.0, 50.0, "x", "#ffe2b0")
    # the chapter house east of the cloister (against the end of the valley)
    ex0, ex1, ez0, ez1 = EAST
    room_walls(b, h.r(ex0, ex1, ez0, ez1), 2.0, y, y + 14.0, HONEY, sides=("z-", "z+", h.inward),
               doors={h.inward: [(-6.0, 6.0, y + 10.0)]})
    hbox(h, ex0, ex1, y + 14.0, y + 15.2, ez0, ez1, "#c8b088", studs=True)
    for z in (-16.0, 16.0):
        hbox(h, 292.0, 296.0, y, y + 2.0, z - 6.0, z + 6.0, "#8a6a42", studs=True)
    # the abbey garden beyond the refectory: beehives, a stone bench
    for k in range(6):
        x = 226.0 + k * 12.0
        hbox(h, x - 1.6, x + 1.6, 0.0, 2.6, -80.0, -77.0, ("#e8dcc0", "#c8d8e8")[k % 2], studs=True)
    b.rig("lavande_bees", h.x(256.0), 3.0, -78.0, n=20, r=34.0)
    for x, z in ((218.0, 60.0), (218.0, -60.0), (210.0, 46.0), (210.0, -46.0)):
        cypress(b, h.x(x), z, ABBEY_Y if x > 214.0 else 0.0, 1.2)


def _cloister(b, h: Half) -> None:
    """The cloister: four walks under lean-to roofs round the garth, the
    arcade on its piers, the flag on the well head in the middle, and the
    crypt's stair coming up beside it."""
    y = ABBEY_Y
    gx0, gx1, gz0, gz1 = GARTH
    cx0, cx1, cz0, cz1 = CLOISTER
    # the garth's lawn and paths
    well = h.r(CSTAIR[0] - 1.0, CSTAIR[1] + 1.0, CSTAIR[2] - 1.0, CSTAIR[3])
    for piece in carve(h.r(gx0, gx1, gz0, gz1), [well, h.r(253.0, 267.0, -7.0, 7.0)]):
        slab(b, piece, y + 0.06, 0.06, "#8ab060", collide=False)
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], y, h.colour, h.neon, base=HONEY_DARK,
                       wide=14.0, top_w=9.0)
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    # the arcade: piers round the garth, the walks' roofs on them
    ry = y + 10.0
    for k in range(6):
        x = gx0 + k * 8.0
        for z in (gz0, gz1):
            h.box(x, y + 4.0, z, 1.6, 8.0, 1.6, HONEY_LIGHT)
    for k in range(1, 5):
        z = gz0 + k * 8.0
        for x in (gx0, gx1):
            h.box(x, y + 4.0, z, 1.6, 8.0, 1.6, HONEY_LIGHT)
    for z0, z1 in ((gz1 - 0.8, cz1), (cz0, gz0 + 0.8)):
        hbox(h, cx0, cx1, ry - 2.0, ry, z0, z1, HONEY_DARK)
        hbox(h, cx0, cx1, ry, ry + 0.8, z0, z1, TERRACOTTA, studs=True)
    for x0, x1 in ((cx0, gx0 + 0.8), (gx1 - 0.8, cx1)):
        hbox(h, x0, x1, ry - 2.0, ry, gz0 + 0.8, gz1 - 0.8, HONEY_DARK)
        hbox(h, x0, x1, ry, ry + 0.8, gz0 + 0.8, gz1 - 0.8, TERRACOTTA, studs=True)
    for k in range(5):
        xm = gx0 + 4.0 + k * 8.0
        for z, facing in ((gz0 + 0.8, "z+"), (gz0 - 0.8, "z-"), (gz1 - 0.8, "z-"), (gz1 + 0.8, "z+")):
            sticker(b, h.x(xm), y + 6.0, z, 6.4, 4.0, facing, "lavande_arcade", d=0.08)
    for k in range(5):
        zm = gz0 + 4.0 + k * 8.0
        for x, facing in ((gx0 + 0.8, h.outward), (gx0 - 0.8, h.inward), (gx1 - 0.8, h.inward),
                          (gx1 + 0.8, h.outward)):
            sticker(b, h.x(x), y + 6.0, zm, 6.4, 4.0, facing, "lavande_arcade", d=0.08)
    # the crypt stair's well, railed, its top end open to the garth
    sx0, sx1, sz0, sz1 = CSTAIR
    hbox(h, sx0 - 1.0, sx0, y, y + 2.6, sz0 - 1.0, sz1, HONEY_DARK)
    hbox(h, sx1, sx1 + 1.0, y, y + 2.6, sz0 - 1.0, sz1, HONEY_DARK)
    hbox(h, sx0, sx1, y, y + 2.6, sz0 - 1.0, sz0, HONEY_DARK)
    # the walks: a lavender bush in a jar at each corner, the monks' bench
    for x, z in ((236.0, -24.0), (236.0, 24.0), (284.0, 24.0), (284.0, -24.0)):
        h.cyl(x, y + 1.2, z, 2.6, 2.4, 2.6, TERRACOTTA)
        h.sphere(x, y + 3.2, z, 3.0, 2.0, 3.0, LAV[0], collide=False)
    # the brothers pace a loop: along the north walk between its corner
    # jars, in through the arcade, back along the garth's lawn, out again
    b.rig("lavande_monks", h.x(260.0), y, 0.0, area=_placed(b, h.r(gx0 + 4.0, gx1 - 4.0, gz1 - 4.0, gz1 + 4.0)))
    # the crypt below: its floor, its walls, the tunnel coming in
    kx0, kx1, kz0, kz1 = CRYPT
    h.slab(kx0, kx1, kz0, kz1, T_FLOOR, 1.0, "#8a7a62", studs=True)
    t = 0.8
    for xa, xb in ((kx0, kx0 + t), (kx1 - t, kx1)):
        if xa == kx0:
            for za, zb in ((kz0, TUN_Z[0]), (TUN_Z[1], kz1)):
                if zb - za > 0.01:
                    hbox(h, xa, xb, T_FLOOR, 0.0, za, zb, "#9a8a70")
            hbox(h, xa, xb, T_FLOOR + 7.0, 0.0, TUN_Z[0], TUN_Z[1], "#9a8a70")
        else:
            hbox(h, xa, xb, T_FLOOR, 0.0, kz0, kz1, "#9a8a70")
    hbox(h, kx0 + t, kx1 - t, T_FLOOR, 0.0, kz0, kz0 + t, "#9a8a70")
    hbox(h, kx0 + t, sx0, T_FLOOR, 0.0, kz1 - t, kz1, "#9a8a70")
    hbox(h, sx1, kx1 - t, T_FLOOR, 0.0, kz1 - t, kz1, "#9a8a70")
    h.flight_z(sz0, sz1, sx0, sx1, T_FLOOR, y, HONEY_DARK, fill=T_FLOOR)
    for x, z in ((268.0, -22.0), (284.0, -10.0)):
        h.box(x, T_FLOOR + 1.6, z, 3.0, 3.2, 6.0, "#7a6a52", studs=True)
    strip_light(b, h.x(276.0), -22.0, 0.0, 14.0, "x", "#ffb050")


def _church(b, h: Half) -> None:
    """The abbey church north of the cloister: a plain Romanesque nave,
    its portal to the valley, the squat bell tower over the crossing, the
    apse at the end."""
    y = ABBEY_Y
    x0, x1, z0, z1 = CHURCH
    room_walls(b, h.r(x0, x1, z0, z1), 2.0, y, y + 22.0, HONEY,
               doors={h.inward: [(38.0, 48.0, y + 14.0)],
                      "z-": [(*h.xs(252.0, 262.0), y + 10.0)],
                      "z+": [(*h.xs(240.0, 248.0), y + 10.0)]})
    hbox(h, x0 - 0.6, x1 + 0.6, y + 22.0, y + 23.2, z0 - 0.6, z1 + 0.6, "#c8b088", studs=True)
    kit.gable(b, h.r(x0, x1, z0, z1), y + 23.2, DRYSTONE_DARK, along="x", tiers=4, rise=1.4,
              overhang=0.4)
    # the tower over the crossing, its belfry and stone pyramid
    tx, tz = 266.0, 43.0
    hbox(h, tx - 7.0, tx + 7.0, y + 23.2, y + 36.0, tz - 7.0, tz + 7.0, HONEY)
    for facing, (fx, fz) in (("z-", (tx, tz - 7.0)), ("z+", (tx, tz + 7.0))):
        sticker(b, h.x(fx), y + 32.0, fz, 9.0, 6.0, facing, "lavande_belfry")
    for fx, facing in ((tx - 7.0, h.inward), (tx + 7.0, h.outward)):
        sticker(b, h.x(fx), y + 32.0, tz, 9.0, 6.0, facing, "lavande_belfry")
    for k in range(4):
        w = 15.0 - k * 3.4
        hbox(h, tx - w / 2.0, tx + w / 2.0, y + 36.0 + k * 1.6, y + 37.6 + k * 1.6, tz - w / 2.0,
             tz + w / 2.0, DRYSTONE_DARK if k % 2 else DRYSTONE)
    h.box(tx, y + 43.8, tz, 0.4, 3.0, 0.4, "#2a2a2a", material="metal")
    b.rig("lavande_bell", h.x(tx), y + 33.0, tz)
    # the portal: the arch and its carving, the rose window above
    sticker(b, h.x(x0), y + 16.0, 43.0, 14.0, 4.0, h.inward, "lavande_portal")
    panel(b, h.x(x0), y + 20.0, 43.0, 3.6, 3.6, h.inward, "#3a5a8a", decal="lavande_rose")
    for z in (34.0, 52.0):
        panel(b, h.x(x0), y + 10.0, z, 2.0, 6.0, h.inward, "#3a3028", decal="lavande_slit")
    for x in (254.0, 270.0, 286.0):
        panel(b, h.x(x), y + 14.0, z1, 2.4, 6.0, "z+", "#3a3028", decal="lavande_slit")
    # the apse: a half round at the east end, outside
    b.cyl([h.x(296.0), y + 9.0, 43.0], [7.6, 18.0, 16.0], HONEY)
    # inside: the nave's pillars (cover), the altar, candles
    for x in (240.0, 252.0, 278.0):
        for z in (35.0, 51.0):
            h.box(x, y + 11.0, z, 2.2, 22.0, 2.2, HONEY_LIGHT)
    hbox(h, 284.0, 292.0, y, y + 3.2, 38.0, 48.0, "#e8e0d0", studs=True)
    b.rig("lavande_candles", h.x(288.0), y + 3.2, 43.0, n=7)
    strip_light(b, h.x(262.0), 43.0, y + 22.0, 50.0, "x", "#fff0c8")


# =================================================================== field
def _field(b, h: Half) -> None:
    """The abbey's lavender field: rows running at the abbey from the
    valley, low enough to step over, a path up the middle to the gate."""
    x0, x1, z0, z1 = FIELD
    bx0, bx1, bz0, bz1 = BORIE
    k = 0
    z = 7.5
    while z < z1 - 1.0:
        for zc in (z, -z):
            if bz0 - 2.0 < zc < bz1 + 2.0:
                lavender_row(h, x0 + 4.0, bx0 - 3.0, zc, 0.0, k)
                lavender_row(h, bx1 + 3.0, x1 - 4.0, zc, 0.0, k)
            else:
                lavender_row(h, x0 + 4.0, x1 - 4.0, zc, 0.0, k)
        k += 1
        z += 5.0
    hbox(h, x0, x1, 0.0, 0.06, -3.0, 3.0, "#d8c8a0", collide=False)
    # cypresses lining the path up to the abbey gate
    for x in (120.0, 140.0, 180.0, 200.0):
        for z in (-5.0, 5.0):
            cypress(b, h.x(x), z, 0.0, 1.0 + 0.1 * (int(x) % 3))
    b.rig("lavande_harvester", h.x(160.0), 0.0, 22.5, x0=h.x(x0 + 6.0), x1=h.x(x1 - 6.0))
    b.rig("lavande_bees", h.x(150.0), 2.0, -20.0, n=18, r=30.0)
    b.rig("lavande_butterflies", h.x(176.0), 3.0, 30.0, n=7, r=26.0)


# ================================================================ outposts
def _borie(b, h: Half) -> None:
    """A borie in the field: a dry-stone hut corbelled to a point -- an
    outpost, doors front and back."""
    x0, x1, z0, z1 = BORIE
    room_walls(b, h.r(x0, x1, z0, z1), 1.6, 0.0, 8.0, DRYSTONE,
               doors={h.inward: [(29.0, 39.0, 6.4)], h.outward: [(29.0, 39.0, 6.4)]})
    for k in range(4):
        ins = -0.4 + k * 1.8
        hbox(h, x0 + ins, x1 - ins, 8.0 + k * 1.4, 9.4 + k * 1.4, z0 + ins, z1 - ins,
             DRYSTONE_DARK if k % 2 else DRYSTONE, studs=True)
    for dz in (-3.7, 3.7):
        b.outpost(h.team, h.x((x0 + x1) / 2.0), 0.0, (z0 + z1) / 2.0 + dz, h.yaw_in)
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, 8.0, 8.0, "x", "#ffd8a0")


def _dovecote(b, h: Half) -> None:
    """The dovecote: a square stone tower, pigeon holes under its eaves, a
    lean-to roof -- the other outpost."""
    x0, x1, z0, z1 = DOVE
    room_walls(b, h.r(x0, x1, z0, z1), 1.6, 0.0, 18.0, HONEY,
               doors={h.inward: [(-77.0, -67.0, 7.0)], h.outward: [(-77.0, -67.0, 7.0)]})
    hbox(h, x0 - 0.6, x1 + 0.6, 18.0, 19.0, z0 - 0.6, z1 + 0.6, "#c8b088")
    hbox(h, x0 - 0.6, x1 + 0.6, 19.0, 20.2, z0 - 0.6, z1 - 4.0, TERRACOTTA, studs=True)
    hbox(h, x0 - 0.6, x1 + 0.6, 20.2, 21.4, z0 + 2.0, z1 - 8.0, TERRA_DARK, studs=True)
    hbox(h, x0 - 0.3, x1 + 0.3, 11.0, 11.6, z0 - 0.3, z1 + 0.3, HONEY_LIGHT)
    for facing, (px, pz) in (("z-", ((x0 + x1) / 2.0, z0)), ("z+", ((x0 + x1) / 2.0, z1))):
        panel(b, h.x(px), 14.6, pz, 10.0, 4.4, facing, HONEY, decal="lavande_pigeonholes")
    for dz in (-3.7, 3.7):
        b.outpost(h.team, h.x((x0 + x1) / 2.0), 0.0, (z0 + z1) / 2.0 + dz, h.yaw_in)
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, 11.0, 8.0, "x", "#ffd8a0")
    b.rig("lavande_doves", h.x((x0 + x1) / 2.0), 21.4, (z0 + z1) / 2.0, n=8, r=24.0)


# =================================================================== ridge
HOUSES_N = ((112.0, 128.0, 9.0), (128.0, 146.0, 12.0), (152.0, 170.0, 10.0), (170.0, 186.0, 13.0),
            (186.0, 200.0, 9.0))
HOUSES_S = ((112.0, 126.0, 11.0), (132.0, 150.0, 9.0), (166.0, 184.0, 12.0), (184.0, 200.0, 9.0))


def _ridge(b, h: Half) -> None:
    """The perched village along its ridge: terraced gardens up the flanks,
    the lane along the top between stone houses, the little square with
    its fountain and plane tree, stairs down at the ends and the alleys."""
    slots = [h.r(96.0, 112.0, 94.0, 102.0), h.r(200.0, 216.0, 94.0, 102.0),
             h.r(146.0, 152.0, 116.0, 134.0), h.r(152.0, 162.0, 62.0, 80.0)]
    base = 0.0
    for k, (x0, x1, z0, z1, top) in enumerate(RIDGE):
        for piece in carve(h.r(x0, x1, z0, z1), slots):
            terrace(b, piece, top, base=base, side=HONEY_DARK,
                    cap=("#c8c088", "#b8b07a", "#c8c088", "#b8b07a", "#d8ccaa")[k])
        base = top
    y = LANE_Y
    h.flight_x(96.0, 112.0, 94.0, 102.0, 0.0, y, HONEY_DARK, fill=0.0)
    h.flight_x(216.0, 200.0, 94.0, 102.0, GROVE[1][2], y, HONEY_DARK, fill=0.0)
    h.flight_z(134.0, 116.0, 146.0, 152.0, 0.0, y, HONEY_DARK, fill=0.0)
    h.flight_z(62.0, 80.0, 152.0, 162.0, 0.0, y, HONEY_DARK, fill=0.0)
    # the houses, both sides of the lane
    for x0, x1, hgt in HOUSES_N:
        _house(b, h, x0, x1, 104.0, 116.0, y, hgt, "z-")
    for x0, x1, hgt in HOUSES_S:
        _house(b, h, x0, x1, 80.0, 92.0, y, hgt, "z+")
    # the square: fountain, plane tree, the boules players' bench
    h.cyl(158.0, y + 1.0, 86.0, 7.0, 2.0, 7.0, HONEY_LIGHT, studs=True)
    h.cyl(158.0, y + 2.06, 86.0, 5.8, 0.12, 5.8, WATER, collide=False, material="glass", alpha=0.75)
    h.cyl(158.0, y + 3.4, 86.0, 1.2, 2.8, 1.2, HONEY_DARK)
    b.rig("fountain", h.x(158.0), y + 4.8, 86.0, h=2.4, w=1.6)
    plane_tree(b, h.x(164.0), 82.0, y, 0.8)
    b.rig("lavande_laundry", h.x(178.0), y + 8.0, 92.0, q=[h.x(178.0), y + 8.0, 104.0],
          seed=h.sx)
    b.rig("lavande_cat", h.x(126.0), y + 9.0 + 1.0, 112.0, yaw=0.0)


def _house(b, h: Half, x0, x1, z0, z1, y, hgt, front):
    """A village house of honey stone: terracotta roof, painted shutters,
    a door onto the lane, geraniums on the sills."""
    top = y + hgt
    hbox(h, x0, x1, y, top, z0, z1, HONEY if int(x0) % 3 else HONEY_LIGHT)
    hbox(h, x0 - 0.5, x1 + 0.5, top, top + 1.0, z0 - 0.5, z1 + 0.5, TERRACOTTA, studs=True)
    hbox(h, x0 + 1.0, x1 - 1.0, top + 1.0, top + 1.8, z0 + 2.0, z1 - 2.0, TERRA_DARK, studs=True)
    zf = z0 if front == "z-" else z1
    n = max(1, int((x1 - x0) // 7.0))
    shutter = SHUTTERS[int(x0) % len(SHUTTERS)]
    for i in range(n):
        wx = x0 + (x1 - x0) * (i + 0.5) / n
        if i == n // 2:
            panel(b, h.x(wx), y + 2.1, zf, 2.8, 4.2, front, "#5a4a3a", decal="lavande_door")
        else:
            panel(b, h.x(wx), y + 3.0, zf, 2.4, 3.0, front, shutter, decal="lavande_shutter")
        if hgt >= 10.0:
            panel(b, h.x(wx), y + 7.0, zf, 2.4, 3.0, front, shutter, decal="lavande_shutter")
    back = z1 if front == "z-" else z0
    panel(b, h.x((x0 + x1) / 2.0), y + 6.0, back, 2.4, 3.0, "z+" if front == "z-" else "z-", shutter,
          decal="lavande_shutter")


# =================================================================== grove
def _grove(b, h: Half) -> None:
    """The olive terraces at the north end, dry-stone walls, the trees in
    their rows, and the long stair up onto the aqueduct."""
    slot = [h.r(AQ_STAIR[0], AQ_STAIR[1], 110.0, AQ[0])]
    base = 0.0
    for x0, z0, top in GROVE:
        for piece in carve(h.r(x0, HALF[0], z0, AQ[0]), slot):
            terrace(b, piece, top, base=base, side=DRYSTONE, cap=("#b8b07a", "#a8a870", "#b8b07a")[int(top) // 2 - 1])
        base = top
    h.flight_z(110.0, AQ[0], AQ_STAIR[0], AQ_STAIR[1], GROVE[1][2], AQ_TOP, HONEY_DARK, fill=0.0)
    for x, z, k in ((230.0, 77.0, 0), (252.0, 77.0, 0), (274.0, 77.0, 0), (294.0, 77.0, 0),
                    (240.0, 99.0, 1), (262.0, 99.0, 1), (284.0, 99.0, 1),
                    (230.0, 122.0, 2), (252.0, 122.0, 2), (272.0, 122.0, 2),
                    (240.0, 138.0, 2), (262.0, 138.0, 2)):
        olive(b, h.x(x), z, GROVE[k][2], 1.0 + 0.1 * (k % 2), lean=h.sx)
    b.rig("lavande_cicadas", h.x(256.0), 6.0, 100.0, n=3)
    b.rig("lavande_swallows", h.x(250.0), 30.0, 110.0, n=6, r=50.0)


# ============================================================== sunflowers
def _sunflowers(b, h: Half) -> None:
    """The sunflower field south of the riverbed: rows of stalks taller
    than you with gaps to slip through, their heads turned to the sun."""
    x0, x1, z0, z1 = SUNF
    hbox(h, x0, x1, 0.0, 0.06, z0, z1, SOIL, collide=False)
    for i in range(9):
        zc = z1 - 4.0 - i * 6.0
        off = 0.0 if i % 2 == 0 else 13.0
        xa = x0 + 2.0 + off
        while xa < x1 - 6.0:
            xb = min(xa + 20.0, x1 - 2.0)
            hbox(h, xa, xb, 0.0, 6.4, zc - 0.6, zc + 0.6, STALK, studs=True)
            k = 0
            x = xa + 1.6
            while x < xb - 1.0:
                sticker(b, h.x(x), 6.8 + (0.5 if k % 2 else 0.0), zc - 0.6, 2.8, 2.8, "z-",
                        "lavande_sunflower", d=0.14)
                x += 3.4
                k += 1
            xa = xb + 7.0
    b.rig("lavande_bees", h.x(140.0), 4.0, -150.0, n=14, r=30.0)
    b.rig("lavande_sunflowers", h.x(206.0), 0.0, -114.0, n=3)


# =================================================================== south
def _south(b, h: Half) -> None:
    """The south of the valley: the boules ground under the plane trees
    with its cafe, the abbey's farm with hay bales and its cart."""
    # the boules ground (it straddles the middle; each half lays its own)
    hbox(h, 0.0, 56.0, 0.0, 0.08, -172.0, -132.0, "#d8c8a0", collide=False)
    hbox(h, 56.0, 57.0, 0.0, 0.8, -172.0, -132.0, "#a87a4a")
    for x, z in ((12.0, -126.0), (40.0, -126.0), (64.0, -150.0), (40.0, -178.0), (12.0, -178.0)):
        plane_tree(b, h.x(x), z, 0.0)
    if h.sx > 0:
        b.rig("lavande_boules", 0.0, 0.0, -152.0, r=24.0)
    # the cafe on the corner
    hbox(h, 20.0, 50.0, 0.0, 9.0, -200.0, -186.0, HONEY_LIGHT)
    hbox(h, 19.4, 50.6, 9.0, 10.0, -200.6, -185.4, TERRACOTTA, studs=True)
    hbox(h, 22.0, 48.0, 4.6, 5.0, -186.0, -183.0, "#c84a3a", decal="canvas")
    panel(b, h.x(35.0), 7.4, -186.0, 14.0, 2.0, "z+", "#c84a3a",
          decal=kit.sign_decal("BAR DES BOULES", "#c84a3a", WHITE, 7.0))
    for x in (26.0, 36.0, 44.0):
        h.cyl(x, 1.0, -181.0, 2.6, 2.0, 2.6, WHITE, studs=True)
    # the abbey's farm: hay bales (cover), the cart, a well
    for x, z in ((226.0, -134.0), (234.0, -150.0), (262.0, -128.0), (280.0, -146.0), (250.0, -170.0),
                 (270.0, -184.0)):
        h.cyl(x, 2.4, z, 4.8, 4.0, 4.8, "#e0c070", r=[math.pi / 2.0, 0.0, 0.0])
    hbox(h, 290.0, 296.0, 0.0, 2.6, -128.0, -116.0, "#8a6a42", studs=True)
    h.cyl(244.0, 1.4, -126.0, 4.4, 2.8, 4.4, DRYSTONE)
    b.rig("lavande_butterflies", h.x(250.0), 3.0, -150.0, n=6, r=24.0)


# ================================================================ garrigue
def _garrigue(b, h: Half) -> None:
    """Behind the aqueduct: the garrigue -- stony hummocks, thyme, a borie
    or two, the beehives, the sheep."""
    for cx, cz, rx, rz, lv in ((96.0, 182.0, 44.0, 18.0, 3), (220.0, 184.0, 46.0, 16.0, 3)):
        kit.mound(b, h.x(cx), cz, rx, rz, lv, 2.0, [DRY, "#a8a070", "#b8b07a"])
    for x, z in ((40.0, 172.0), (150.0, 196.0), (270.0, 170.0)):
        hbox(h, x - 4.0, x + 4.0, 0.0, 4.0, z - 4.0, z + 4.0, DRYSTONE, studs=True)
        hbox(h, x - 3.0, x + 3.0, 4.0, 6.0, z - 3.0, z + 3.0, DRYSTONE_DARK, studs=True)
    rng = random.Random(0x7A)
    for k in range(14):
        x = 20.0 + k * 20.0 + rng.uniform(-4.0, 4.0)
        z = 162.0 + rng.uniform(0.0, 40.0)
        if b.surface(h.x(x), z, 40.0) > 0.5:
            continue
        h.sphere(x, 0.6, z, 2.4, 1.4, 2.4, ("#8a7aa8", "#9aa07a")[k % 2], collide=False)
    for k in range(5):
        hbox(h, 60.0 + k * 6.0, 62.6 + k * 6.0, 0.0, 2.8, 200.0, 203.0, ("#e8dcc0", "#d8c8a8")[k % 2],
             studs=True)
    b.rig("lavande_bees", h.x(68.0), 3.0, 198.0, n=16, r=20.0)
    b.rig("lavande_sheep", h.x(150.0), 0.0, 176.0, area=_placed(b, h.r(110.0, 190.0, 160.0, 204.0)), n=7)


# ==================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """Low dry-stone walls round the valley with the evening behind glass
    above them: the hills striped with lavender going on for ever, Mont
    Ventoux white on the horizon, the road the peloton races along."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, WALL_LOW, DRYSTONE)
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m)))
        box(b, lo, hi, WALL_LOW, WALL_GLASS, -hz - m, hz + m, GLASS, alpha=0.1, material="glass")
    for sz in (-1, 1):
        lo, hi = sorted((sz * hz, sz * (hz + m)))
        box(b, -hx, hx, WALL_LOW, 26.0, lo, hi, GLASS, alpha=0.1, material="glass")
    # the road outside the south wall, a row of planes along it
    box(b, -900.0, 900.0, -0.2, 0.2, -hz - m - 16.0, -hz - m, "#5a5a5e", collide=False)
    for k in range(-14, 15):
        x = k * 30.0 + 15.0
        b.cyl([x, 5.0, -hz - m - 15.0], [1.2, 10.0, 1.2], "#a8a088", collide=False)
        b.sphere([x, 12.0, -hz - m - 15.0], [9.0, 6.0, 9.0], "#6a9a4a", collide=False)
    # the valley floor going on beyond the walls, rows of lavender on it
    far = 1300.0
    for lo, hi, z0, z1 in ((-far, far, hz + m, BAND), (-far, far, -BAND, -hz - m),
                           (-far, -hx - m, -hz - m, hz + m), (hx + m, far, -hz - m, hz + m)):
        box(b, lo, hi, -0.5, 0.0, z0, z1, "#9aa070", collide=False)
    for k in range(14):
        z = hz + m + 14.0 + k * 9.0
        box(b, -260.0, 260.0, 0.0, 1.2, z, z + 3.0, LAV[k % len(LAV)], collide=False)
    # the hills beyond: long rounded swells, lavender and sage and stubble,
    # a farm or a chapel on the odd one
    rng = random.Random(0x1AB)
    for side in ("z+", "x-", "x+", "z-"):
        for k in range(8):
            u = (k - 3.5) * 190.0 + rng.uniform(-40.0, 40.0)
            d = 300.0 + rng.uniform(0.0, 140.0)
            w = rng.uniform(220.0, 340.0)
            hgt = rng.uniform(34.0, 70.0)
            c = ("#9a8ac8", "#8aa070", "#a89ad0", "#b8b07a")[(k + len(side)) % 4]
            if side == "z+":
                p, s = [u, 0.0, hz + d], [w, hgt * 2.0, w * 0.5]
            elif side == "z-":
                p, s = [u, 0.0, -hz - d], [w, hgt * 2.0, w * 0.5]
            elif side == "x-":
                p, s = [-hx - d, 0.0, u], [w * 0.5, hgt * 2.0, w]
            else:
                p, s = [hx + d, 0.0, u], [w * 0.5, hgt * 2.0, w]
            b.sphere(p, s, c, collide=False)
            if rng.random() < 0.35:
                b.box([p[0], hgt * 0.9 + 3.0, p[2]], [12.0, 8.0, 9.0], HONEY_LIGHT, collide=False)
                b.box([p[0], hgt * 0.9 + 7.6, p[2]], [13.0, 1.2, 10.0], TERRACOTTA, collide=False)
    # Mont Ventoux, its bald white top
    b.cone([-200.0, 120.0, 900.0], [900.0, 240.0, 420.0], "#7a8a7a", collide=False)
    b.cone([-200.0, 196.4, 900.0], [342.0, 88.8, 162.0], "#e8e8ec", collide=False)
    kit.backdrop(b, "hills", 0.0, random.Random(0x1AC), colours=["#8a7ab8", "#9aa070", "#a090c8"],
                 sides=("z+", "z-", "x-", "x+"), depth=420.0)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    hx, hz = HALF
    m = b.margin
    b.rig("lavande_peloton", 0.0, 0.2, -hz - m - 8.0, x0=-760.0, x1=760.0)
    b.rig("lavande_balloon", 60.0, 120.0, 120.0, r=220.0)
    b.rig("lavande_painter", 0.0, PLINTH[0][2], -49.0, yaw=math.pi)
    b.rig("clouds", 0.0, 170.0, 0.0, n=7, r=700.0, tint="#ffd8c8")
    b.rig("lavande_swallows", 0.0, 34.0, 20.0, n=8, r=90.0)
    b.rig("lavande_butterflies", 0.0, 12.0, 84.0, n=8, r=50.0)
    b.rig("lavande_bees", 0.0, 6.0, 90.0, n=20, r=60.0)
    for h in halves(b):
        b.rig("lavande_cicadas", h.x(150.0), 12.0, 70.0, n=2)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the distillery"), (0, 12, "the still room"), (0, 100, "the lavender hill"),
                       (0, 150, "the aqueduct"), (0, -100, "the riverbed"), (0, -152, "the boules ground"),
                       (0, 40, "the mill wheel")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG[0], FLAG[1], "the %s abbey" % team)
        for x, z, name in ((160, 0, "the lavender field"), (150, 34, "the borie"), (160, -72, "the dovecote"),
                           (156, 98, "the village"), (258, 110, "the olive terraces"),
                           (144, -147, "the sunflowers"), (266, 43, "the abbey church"),
                           (291, 128, "the aqueduct stair")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-130.0, 64.0, -150.0, -200.0, 6.0, 0.0)
    b.camera(110.0, 46.0, -40.0, 260.0, 8.0, 0.0)
    b.camera(0.0, 110.0, -250.0, 0.0, 10.0, 60.0)
