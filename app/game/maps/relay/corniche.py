"""Corniche Grand Prix -- race day in a harbour town on the Riviera.

Noon, and the cars are out: they scream along the corniche road cut into
the mountain above the town, down the headlands, along the sea wall, over
the bridge high across the middle of town and through the road tunnel --
while the town carries on round them: pastel streets climbing the hill a
terrace at a time, yachts in the harbour, the crowd in the grandstands.
Both teams muster in the pit building on the start straight, red out of the
west garage, blue out of the east.  The flags are in the ballrooms of the
two grand hotels high on their garden headlands at either end of the bay,
the hairpin wound round the front of each.

Layout (red to the west; mirrored about x = 0; heights in brackets)::

    z +212 ....... the mountain: the corniche road cut into the cliff ..........
    z +178  villas and gardens (22)        the chapel of Sainte-Devote (18)
    z +150  the upper town (18)
    z +110  CASINO SQUARE (14) round the bridge's pier, houses behind
    z  +90  the lower town (10)
    z  +66  THE UPPER ROAD (6) ------------------- past the hotel hill -----
    z  +46  paddock terrace (3): HOSPITALITY  | Turn 1's climb | HOTEL HILL
    z    0  PIT BUILDING (relay) == the straight == Turn 1 | the HOTEL (16, flag)
    z  -44  the promenade (2): grandstands, footbridges, the carousel
    z  -90  the quay: the TABAC (outpost)       | the harbour road, the pool
    z -150  THE HARBOUR: pontoons and yachts    | the mole: containers, crane

The footbridges carry the promenade over the straight onto the pit
building's roof.  The tunnel runs from the pit building's stairs under the
whole town to a stair up into each hotel's cellar, and the cellar's stair
comes up through the ballroom floor.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import Half, Surfaces, carve, halves, rect, room_walls, slab, strip_light

HALF = (310.0, 212.0)
SKY = {"top": "#2f86e0", "horizon": "#c8ecff", "sun": [0.3, 0.8, -0.5],
       "clouds": 0.25, "tint": "#ffffff"}
AMBIENT = "#b4bccc"
GROUND = "#dcd2be"
FOG = 1100.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
PAVE = "#e2d8c2"
PAVE_DARK = "#cfc3a8"
STONE = "#d9c49a"          # the town's honey limestone retaining walls
STONE_DARK = "#c4ad80"
ROCK = "#b8a688"
ROCK_DARK = "#9a8a70"
LAWN = "#8cc46a"
LAWN_DARK = "#78b25a"
ASPHALT = "#4a4e56"
ASPHALT_DARK = "#3e4248"
LINE = "#f2f2f2"
KERB_RED = "#e83a2a"
PEACH = "#f2b48a"
LEMON = "#f2d36a"
ROSE = "#e8a0a0"
MINT = "#9ad8b8"
SKY_BLUE = "#9ac8f0"
CREAM = "#f6ecd8"
LILAC = "#d8b8e8"
TERRACOTTA = "#c4603a"
TERRA_DARK = "#a84e2e"
HARBOUR = "#1f8fd8"
HARBOUR_DEEP = "#1a6ab8"
WHITE = "#f8f8f4"
TYRE = "#1e1e22"
STEEL = "#8a9098"
GOLD = "#e8c050"
GLASS = "#d8ecff"
BOUGAIN = "#e8489a"
PASTELS = (PEACH, LEMON, ROSE, MINT, SKY_BLUE, CREAM, LILAC, "#f2c4e0")

# ------------------------------------------------------------------ layout
PIT = (50.0, -6.0, 38.0)          # |x| <= 50, z -6..38
WING_X = (22.0, 50.0)
ROOF_Y = 15.4
TOWER = (12.0, 10.0, 26.0)        # race control: |x| <= 12, z 10..26
TOWER_Y = 25.4
STRAIGHT = (-40.0, -20.0)
PITLANE = (-18.0, -6.0)
PROM = (176.0, -80.0, -44.0)      # the promenade: |x| < 176, raised
PROM_Y = 2.0
STAND = (60.0, 150.0, -72.0, -48.0)
FOOT = (40.0, 50.0)               # the footbridges over the straight
BASIN = (170.0, -200.0, -100.0)   # |x| < 170
KIOSK = (150.0, 176.0, -100.0, -82.0)
HROAD = (176.0, -96.0, -78.0)     # the harbour road, |x| 176 to the wall
POOL = (196.0, 228.0, -136.0, -112.0)
TIERS = ((46.0, 66.0, 3.0), (66.0, 90.0, 6.0), (90.0, 110.0, 10.0),
         (110.0, 150.0, 14.0), (150.0, 178.0, 18.0), (178.0, 212.0, 22.0))
ROAD2 = (68.0, 82.0)              # the upper road along terrace 2
RAMP = (184.0, 204.0, 26.0, 66.0)  # Turn 1's climb up to the upper road
HILL = ((204.0, -74.0, 66.0, 4.0), (210.0, -68.0, 66.0, 8.0),
        (216.0, -62.0, 60.0, 12.0), (222.0, -56.0, 54.0, 16.0))
HOTEL = (236.0, 292.0, -32.0, 32.0)
HOTEL_Y = 16.0
BALL_H = 16.0
FLAG = (266.0, -12.0)
GRAND = (204.0, 226.0, -10.0, 10.0)   # the grand stair up the hill
GSTAIR = (252.0, 264.0)               # the garden stairs, north and south
TUN_Z = (4.0, 14.0)
T_FLOOR = -16.0
T_END = 228.0                     # the tunnel's stair up into the cellar starts here
CELLAR = (228.0, 266.0, 4.0, 28.0)
CELLAR_TOP = 14.0
UP = (252.0, 262.0, 6.0, 26.0)    # the cellar stair up through the ballroom floor
CASINO = (30.0, 132.0, 150.0)
BRIDGE_Y = 44.0
WALL_SEA = 18.0
WALL_HEAD = 30.0
WALL_HILL = 46.0
LEDGE_Y = 58.0                    # the corniche road in the cliff behind town
TIER_Y = {k + 1: t[2] for k, t in enumerate(TIERS)}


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


def terrace(b, area, top, base=0.0, side=STONE, cap=PAVE, studs=True):
    """A terrace block: limestone sides, a coping of paving (or turf) on
    top -- the town is built of these."""
    slab(b, area, top - 0.5, top - 0.5 - base, side)
    slab(b, area, top, 0.5, cap, studs=studs)


def stair_up(h: Half, x0, x1, face, lo, hi, colour=PAVE_DARK):
    """Steps up the face of a terrace at z = ``face`` from the street at
    ``lo`` in front of it to the terrace at ``hi``: one-high steps."""
    steps = int(math.ceil(hi - lo - 1e-6))
    h.flight_z(face - 2.0 * steps, face, x0, x1, lo, hi, colour, fill=lo, rise=1.0)


def tyres(b, h: Half, x0, x1, z0, z1, band=None, y=0.0):
    """A tyre wall: black, a coloured band round its middle -- cover."""
    hbox(h, x0, x1, y, y + 3.2, z0, z1, TYRE, studs=True)
    hbox(h, x0 - 0.06, x1 + 0.06, y + 1.2, y + 2.0, z0 - 0.06, z1 + 0.06, band or KERB_RED,
         collide=False)


def kerb_paint(b, x0, x1, z0, z1, y, along="x", n=None):
    """Red and white kerb stripes painted on a road's edge."""
    length = (x1 - x0) if along == "x" else (z1 - z0)
    n = n or max(2, int(length // 3.0))
    for i in range(n):
        c = KERB_RED if i % 2 == 0 else LINE
        if along == "x":
            a = x0 + length * i / n
            box(b, a, a + length / n, y, y + 0.08, z0, z1, c, collide=False)
        else:
            a = z0 + length * i / n
            box(b, x0, x1, y, y + 0.08, a, a + length / n, c, collide=False)


def palm(b, x, z, y=0.0, s=1.0):
    b.cyl([x, y + 7.0 * s, z], [1.3 * s, 14.0 * s, 1.3 * s], "#9a7a52")
    b.rig("corniche_palm", x, y + 14.0 * s, z, seed=x * 0.13 + z * 0.07, s=s)


def cypress(b, x, z, y, s=1.0):
    b.cyl([x, y + 1.0 * s, z], [1.0 * s, 2.0 * s, 1.0 * s], "#6a5038")
    b.cone([x, y + 2.0 * s + 5.0 * s, z], [3.2 * s, 10.0 * s, 3.2 * s], "#2f5a34", collide=False)


def plane_tree(b, x, z, y, s=1.0):
    """A plane tree in a stone planter: shade over a street."""
    b.box([x, y + 0.5, z], [3.0, 1.0, 3.0], STONE_DARK, studs=True)
    b.cyl([x, y + 1.0 + 3.5 * s, z], [1.0 * s, 7.0 * s, 1.0 * s], "#8a7a5a")
    b.sphere([x, y + 1.0 + 9.0 * s, z], [7.0 * s, 5.0 * s, 7.0 * s], "#5aa04a", collide=False)


def lamp(b, x, z, y, hgt=9.0):
    """A cast-iron street lamp, its lantern solid."""
    b.cyl([x, y + hgt / 2.0, z], [0.9, hgt, 0.9], "#2a3a4a", material="metal")
    b.box([x, y + hgt + 0.6, z], [2.4, 1.2, 2.4], "#2a3a4a")
    b.box([x, y + hgt - 0.25, z], [1.8, 0.5, 1.8], "#fff2c0", material="neon", collide=False)


def cafe_table(b, h: Half, x, z, y, colour):
    """A round cafe table and its parasol."""
    h.cyl(x, y + 1.0, z, 3.0, 2.0, 3.0, WHITE, studs=True)
    h.box(x, y + 4.0, z, 0.3, 4.0, 0.3, "#f2f2f2")
    b.add("hemi", [h.x(x), y + 6.0, z], [7.0, 2.0, 7.0], colour, collide=False)


def house(b, h: Half, x0, x1, z0, z1, y, hgt, c, *, balcony=True, cafe="", door=True,
          sides=(True, True), flush=True):
    """A pastel town house: shuttered windows on its street front, a door,
    a balcony with geraniums (solid -- a perch), a terracotta roof you can
    walk on, a chimney.  ``flush``: its back stands against the next
    terrace, so the roof only overhangs the front and the ends."""
    top = y + hgt
    hbox(h, x0, x1, y, top, z0, z1, c)
    hbox(h, x0 - 0.6, x1 + 0.6, top, top + 1.0, z0 - 0.6, z1 if flush else z1 + 0.6, TERRACOTTA,
         studs=True)
    hbox(h, x0 + 1.4, x1 - 1.4, top + 1.0, top + 1.8, z0 + 1.4, z1 - 1.4, TERRA_DARK, studs=True)
    hbox(h, x1 - 4.4, x1 - 2.8, top + 1.8, top + 3.6, (z0 + z1) / 2.0 - 0.8, (z0 + z1) / 2.0 + 0.8,
         "#b8a890")
    n = max(1, int((x1 - x0) // 8.0))
    mid = n // 2
    for i in range(n):
        wx = x0 + (x1 - x0) * (i + 0.5) / n
        for wy in (y + 6.5, y + 11.0, y + 15.5):
            if wy + 1.6 > top - 0.4:
                continue
            panel(b, h.x(wx), wy, z0, 2.6, 3.2, "z-", "#3a6a9a", decal="corniche_shutter")
        if door and i == mid:
            panel(b, h.x(wx), y + 2.1, z0, 3.0, 4.2, "z-", "#4a3a2a", decal="corniche_door")
    for show, xx, facing in ((sides[0], x0, h.inward), (sides[1], x1, h.outward)):
        if show and hgt >= 9.0:
            panel(b, h.x(xx), y + 6.5, (z0 + z1) / 2.0, 2.6, 3.2, facing, "#3a6a9a",
                  decal="corniche_shutter")
    w = x1 - x0
    xa, xb = x0 + w * 0.2, x1 - w * 0.2
    if cafe:
        # a striped awning over the cafe's tables (solid: you can get up on it)
        hbox(h, xa, xb, y + 4.6, y + 5.0, z0 - 3.0, z0, cafe, decal="canvas")
        for k in range(2):
            h.cyl(xa + (xb - xa) * (0.25 + 0.5 * k), y + 1.0, z0 - 1.8, 3.0, 2.0, 3.0, WHITE, studs=True)
    elif balcony:
        hbox(h, xa, xb, y + 4.4, y + 4.8, z0 - 1.4, z0, "#f2ece0")
        hbox(h, xa, xb, y + 4.8, y + 5.8, z0 - 1.4, z0 - 1.1, "#2a2a2a")
        for k in range(3):
            h.sphere(xa + (xb - xa) * (k + 0.5) / 3.0, y + 5.2, z0 - 0.6, 1.4, 0.8, 0.9,
                     ("#ff4a6a", BOUGAIN, "#ff8a3a")[k], collide=False)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the pit building", 60.0)
    b.intro = ["Corniche Grand Prix -- race day on the Riviera, and the cars never stop.",
               "Muster in the pit garages on the straight; the flags are in the ballrooms of the "
               "grand hotels high on the headlands at either end of the bay.",
               "The circuit's road tunnel runs from the pit building's stairs to a stair up into "
               "each hotel's cellar, and on up through the ballroom floor."]
    b.extra.update({"accent": "#ff3a3a"})
    hx_, za, zb = BASIN
    holes = [rect(-hx_, hx_, za, zb)]
    for h in halves(b):
        holes += [h.r(*POOL), h.r(4.0, 20.2, *TUN_Z), h.r(T_END + 2.4, T_END + 19.2, *TUN_Z)]
    kit.ground(b, PAVE, soil="#8a7a62", holes=holes, material="")
    s = Surfaces(b)
    _roads(b, s)
    _pits(b)
    _bridge(b)
    _harbour(b)
    _promenade(b)
    _town(b)
    for h in halves(b):
        _footbridge(b, h)
        _tunnel(b, h)
        _hill(b, h)
        _hotel(b, h)
        _stand(b, h)
        _pool(b, h)
        _paddock(b, h)
        _hospitality(b, h)
        _kiosk(b, h)
        _mole(b, h)
        _houses(b, h)
        _street_life(b, h)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# ==================================================================== roads
def _roads(b: kit.RelayArea, s: Surfaces) -> None:
    """The circuit at sea level: the straight, the pit lane, Turn 1's run
    north to its climb, the harbour road along the mole -- asphalt, lines,
    kerbs, and the gravel trap at the end of the straight."""
    for h in halves(b):
        s.reserve(h.r(4.0, 20.2, *TUN_Z))
    s.lay(rect(-204.0, 204.0, STRAIGHT[0], STRAIGHT[1]), 0.3, ASPHALT)
    s.lay(rect(-120.0, 120.0, PITLANE[0], PITLANE[1]), 0.3, ASPHALT_DARK)
    for h in halves(b):
        s.lay(h.r(RAMP[0], RAMP[1], STRAIGHT[1], RAMP[2]), 0.3, ASPHALT)        # Turn 1
        s.lay(h.r(HROAD[0], HALF[0], HROAD[1], HROAD[2]), 0.3, ASPHALT)         # harbour road
        s.lay(h.r(PROM[0], RAMP[1], HROAD[2], STRAIGHT[0]), 0.2, "#d8c8a0", studs=True)  # gravel
        hbox(h, 10.0, 200.0, 0.3, 0.36, -30.4, -29.6, LINE, collide=False)
        for k in range(5):
            hbox(h, 193.7, 194.3, 0.3, 0.36, -16.0 + k * 8.0, -12.0 + k * 8.0, LINE, collide=False)
        for k in range(12):
            hbox(h, 186.0 + k * 10.0, 190.0 + k * 10.0, 0.3, 0.36, -87.3, -86.7, LINE, collide=False)
        lo, hi = h.xs(RAMP[0], RAMP[0] + 4.0)
        kerb_paint(b, lo, hi, STRAIGHT[0], STRAIGHT[1], 0.3, along="z", n=6)
        lo, hi = h.xs(RAMP[1] - 4.0, RAMP[1])
        kerb_paint(b, lo, hi, -10.0, 20.0, 0.3, along="z", n=8)
        lo, hi = h.xs(HROAD[0] + 2.0, 300.0)
        kerb_paint(b, lo, hi, HROAD[2] - 2.0, HROAD[2], 0.3, along="x", n=40)
        # Turn 1's climb: a long gentle flight up to the upper road
        h.flight_z(RAMP[2], RAMP[3], RAMP[0], RAMP[1], 0.0, TIER_Y[2], ASPHALT, fill=0.0, rise=0.5)
        for k in range(6):
            hbox(h, 193.7, 194.3, 0.5 * (2 * k + 1) + 0.0, 0.5 * (2 * k + 1) + 0.06,
                 RAMP[2] + (2 * k) * 10.0 / 3.0 + 0.6, RAMP[2] + (2 * k + 1) * 10.0 / 3.0 - 0.6, LINE,
                 collide=False)
    box(b, -1.0, 1.0, 0.3, 0.36, STRAIGHT[0], STRAIGHT[1], LINE, collide=False)
    for k in range(6):
        for h in halves(b):
            hbox(h, 8.0 + k * 14.0, 12.0 + k * 14.0, 0.3, 0.36, -38.0 if k % 2 else -34.0,
                 -36.0 if k % 2 else -32.0, LINE, collide=False)


# ==================================================================== pits
def _pits(b: kit.RelayArea) -> None:
    """The pit building: a garage at each end (the muster halls), race
    control between them with its lobby and the stairs down to the tunnel,
    the podium on the tower on its roof."""
    hx, z0, z1 = PIT
    y1 = ROOF_Y - 1.4
    for h in halves(b):
        x0, x1 = WING_X
        area = h.r(x0, x1, z0, z1)
        room_walls(b, area, 3.0, 0.0, y1, WHITE,
                   doors={h.outward: [(8.0, 22.0, 10.0)],
                          h.inward: [(0.0, 8.0, 9.0), (22.0, 30.0, 9.0)]})
        slab(b, area, ROOF_Y, 1.4, "#c8ccd2", studs=True)
        strip_light(b, h.x(36.0), 16.0, y1, 34.0, "z", "#f4f8ff")
        for i in range(3):
            for zz in (6.5, 25.5):
                b.muster(h.team, h.x(28.7 + 7.3 * i), 0.0, zz, h.yaw_out)
        h.sign(x1 - 3.36, 11.0, 15.0, 12.0, 3.4, "sign_%s" % h.team, "x+")
        for zz in (-2.0, 34.0):
            hbox(h, 26.0, 46.0, 0.0, 2.2, zz - 1.0, zz + 1.0, STEEL, studs=True)
        for xx in (26.0, 46.0):
            for zz in (2.0, 30.0):
                h.cyl(xx, 1.6, zz, 2.6, 3.2, 2.6, TYRE)
        hbox(h, 27.0, 45.0, 0.0, 0.06, 13.0, 17.0, h.colour, collide=False)
        panel(b, h.x(x1), 12.0, 15.0, 13.0, 2.0, h.outward, h.colour,
              decal=kit.sign_decal("TEAM %s" % h.team.upper(), h.colour, WHITE, 6.0))
        hbox(h, 26.0, 46.0, 0.3, 0.34, -16.0, -8.0, h.light, collide=False)
        _f1(b, h, 36.0, -12.0, h.colour)
    area = rect(-WING_X[0], WING_X[0], z0, z1)
    room_walls(b, area, 2.0, 0.0, y1, WHITE, sides=("z-", "z+"),
               doors={"z-": [(-6.0, 6.0, 10.0)], "z+": [(-6.0, 6.0, 10.0)]})
    slab(b, area, ROOF_Y, 1.4, "#c8ccd2", studs=True)
    for h in halves(b):
        for zz in (TUN_Z[0] - 1.0, TUN_Z[1]):
            hbox(h, 4.0, 20.2, 0.0, 2.6, zz, zz + 1.0, STEEL, material="metal")
    strip_light(b, 0.0, 30.0, y1, 30.0, "x", "#f4f8ff")
    strip_light(b, 0.0, -2.0, y1, 30.0, "x", "#f4f8ff")
    panel(b, 0.0, 9.0, z1 - 2.0, 14.0, 5.0, "z-", "#1a2a3a", decal="corniche_timing")
    tx, tz0, tz1 = TOWER
    box(b, -tx, tx, ROOF_Y, TOWER_Y, tz0, tz1, "#e8ecf0", studs=True)
    for sz, zz in ((-1, tz0), (1, tz1)):
        for x in (-8.0, 0.0, 8.0):
            panel(b, x, ROOF_Y + 5.0, zz, 5.0, 5.0, "z+" if sz > 0 else "z-", "#2a3a4a",
                  material="glass")
    for h in halves(b):
        h.flight_x(26.0, tx, tz0, tz0 + 8.0, ROOF_Y, TOWER_Y, STEEL, fill=ROOF_Y)
        # the roof: a stair up the back from the paddock terrace, parapets
        h.flight_z(56.0, z1, 30.0, 40.0, TIER_Y[1], ROOF_Y, STEEL, fill=0.0)
        hbox(h, hx - 1.0, hx, ROOF_Y, ROOF_Y + 2.2, z0, z1 - 10.0, WHITE)
    box(b, -3.0, 3.0, TOWER_Y, TOWER_Y + 2.0, tz0 + 4.0, tz0 + 10.0, WHITE, studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * 3.0, sx * 9.0))
        box(b, lo, hi, TOWER_Y, TOWER_Y + 1.0, tz0 + 4.0, tz0 + 10.0, WHITE, studs=True)
    box(b, -9.0, 9.0, TOWER_Y, TOWER_Y + 0.06, tz0 + 2.0, tz0 + 4.0, KERB_RED, collide=False)
    b.rig("corniche_trophy", 0.0, TOWER_Y + 2.0, tz0 + 7.0)
    b.rig("corniche_podium", 0.0, TOWER_Y, tz0 + 7.0)
    kit.board_letters(b, 0.0, ROOF_Y - 3.0, z0, "RACE CONTROL", 1.8, "#1a2a3a", WHITE,
                      facing="z-", solid=False, depth=0.12)
    # the pit wall and its gantries, between the lane and the track
    for h in halves(b):
        hbox(h, 4.0, 118.0, 0.3, 2.6, PITLANE[0] - 1.6, PITLANE[0] - 0.4, WHITE)
        for x in (20.0, 52.0, 84.0):
            hbox(h, x - 6.0, x + 6.0, 2.6, 3.0, PITLANE[0] - 1.6, PITLANE[0] - 0.4, STEEL,
                 collide=False)
            for dx in (-5.0, 5.0):
                h.box(x + dx, 5.2, PITLANE[0] - 1.0, 0.6, 4.4, 0.6, STEEL)
            hbox(h, x - 6.4, x + 6.4, 7.4, 7.8, PITLANE[0] - 3.4, PITLANE[0] + 1.4, "#2a2e36")
            panel(b, h.x(x), 6.55, PITLANE[0] + 1.4, 6.0, 1.7, "z+", "#1a2a3a",
                  decal="corniche_timing")


def _f1(b, h: Half, x, z, colour, y=0.3):
    """A racing car parked, solid: a low tub, wings, big black tyres."""
    hbox(h, x - 5.0, x + 5.0, y, y + 1.4, z - 1.4, z + 1.4, colour, studs=True)
    hbox(h, x - 1.0, x + 1.8, y + 1.4, y + 2.4, z - 0.9, z + 0.9, "#1e1e22")
    hbox(h, x + 4.6, x + 5.8, y + 0.2, y + 0.6, z - 2.6, z + 2.6, colour)
    hbox(h, x - 5.8, x - 4.6, y + 2.2, y + 2.6, z - 2.2, z + 2.2, colour)
    hbox(h, x - 5.4, x - 5.0, y + 1.4, y + 2.2, z - 0.4, z + 0.4, "#2a2a2a")
    for dx in (-3.4, 3.4):
        for dz in (-2.1, 2.1):
            h.cyl(x + dx, y + 1.0, z + dz, 2.0, 1.2, 2.0, TYRE, r=[math.pi / 2.0, 0.0, 0.0],
                  collide=False)


def _footbridge(b, h: Half) -> None:
    """A footbridge from the promenade over the straight and the pit lane
    onto the pit building's roof: a stair up from the promenade, a deck in
    the sponsor's colours, a sign along its girder."""
    x0, x1 = FOOT
    h.slab(x0, x1, -44.0, PIT[1], ROOF_Y, 1.2, "#c8ccd2", studs=True)
    hbox(h, x0, x1, 11.8, ROOF_Y - 1.2, -40.0, -10.0, WHITE)
    for z0 in (-43.0, -20.0):
        hbox(h, x0 + 1.0, x0 + 5.0, 0.0, 11.8 if z0 > -30 else ROOF_Y - 1.2, z0, z0 + 2.0, "#b8bec6")
    for xa, xb in ((x0, x0 + 0.5), (x1 - 0.5, x1)):
        hbox(h, xa, xb, ROOF_Y, ROOF_Y + 1.2, -44.0, PIT[1], "#e83a2a")
    h.flight_z(-64.0, -44.0, x0, x1, PROM_Y, ROOF_Y, "#c8ccd2", fill=PROM_Y)
    for xx, facing in ((x0, h.inward), (x1, h.outward)):
        panel(b, h.x(xx), 13.0, -25.0, 26.0, 2.2, facing, "#1a1a1a",
              decal=kit.sign_decal("CORNICHE  GRAND PRIX", "#1a1a1a", GOLD, 11.8))


# =================================================================== bridge
def _bridge(b: kit.RelayArea) -> None:
    """The circuit's bridge, high over the middle of town from the
    mountain to the sea: piers, deck, catch fences.  The cars cross it."""
    hz = HALF[1] + b.margin
    box(b, -8.0, 8.0, BRIDGE_Y - 1.6, BRIDGE_Y, -hz - 30.0, hz + 30.0, "#b8bec6")
    box(b, -6.0, 6.0, BRIDGE_Y, BRIDGE_Y + 0.1, -hz - 30.0, hz + 30.0, ASPHALT, collide=False)
    for sx in (-1, 1):
        lo, hi = sorted((sx * 7.6, sx * 8.0))
        box(b, lo, hi, BRIDGE_Y, BRIDGE_Y + 4.0, -hz - 30.0, hz + 30.0, "#d8dce0", collide=False,
            alpha=0.6, material="glass")
        lo, hi = sorted((sx * 8.0, sx * 8.6))
        box(b, lo, hi, BRIDGE_Y - 1.2, BRIDGE_Y - 0.2, -hz - 30.0, hz + 30.0, KERB_RED, collide=False)
    for z, foot in ((-190.0, -5.0), (-120.0, -5.0), (60.0, 0.0), (121.0, 0.0), (190.0, 0.0)):
        b.cyl([0.0, (BRIDGE_Y - 1.6 + foot) / 2.0, z], [5.0, BRIDGE_Y - 1.6 - foot, 5.0], "#c8ccd2")
        b.box([0.0, BRIDGE_Y - 2.4, z], [16.0, 1.6, 6.0], "#b8bec6", collide=False)
    for z in (-150.0, 30.0, 100.0):
        b.box([0.0, BRIDGE_Y - 3.0, z], [15.6, 3.0, 0.3], "#1a2a3a", collide=False,
              decal=kit.sign_decal("CORNICHE GP", "#1a2a3a", "#ffd23a", 5.2))


# ================================================================== harbour
def _harbour(b: kit.RelayArea) -> None:
    """The harbour: the basin, its pontoons and the yachts moored at them,
    the quay along the front, the breakwater's lighthouses."""
    hx_, za, zb = BASIN
    kit.channel(b, rect(-hx_, hx_, za, zb), 5.0, "#2a5a7a", studs=True)
    kit.water_sheet(b, rect(-hx_, hx_, za, zb), -1.0, HARBOUR, alpha=0.72)
    for h in halves(b):
        h.slab(8.0, 160.0, -128.0, -124.0, 0.0, 1.0, "#b8a080", studs=True, decal="planks")
        for x in (40.0, 84.0, 128.0):
            h.slab(x - 2.0, x + 2.0, -186.0, -128.0, 0.0, 1.0, "#b8a080", studs=True, decal="planks")
            for z in (-150.0, -180.0):
                h.cyl(x + 2.4, -1.0, z, 1.0, 4.0, 1.0, "#6a5a42")
        h.slab(100.0, 108.0, -124.0, zb, 0.0, 1.0, "#b8a080", studs=True, decal="planks")
        for x, z, L, c in ((62.0, -160.0, 30.0, WHITE), (106.0, -156.0, 26.0, "#e8f0f8"),
                           (150.0, -162.0, 24.0, WHITE)):
            _yacht(b, h, x, z, L, c)
        lx, lz = 150.0, -205.0
        h.cyl(lx, 6.0, lz, 8.0, 12.0, 8.0, WHITE)
        h.cyl(lx, 13.0, lz, 6.0, 2.0, 6.0, KERB_RED)
        h.cyl(lx, 14.6, lz, 4.4, 1.2, 4.4, "#2a2a2a")
        h.sphere(lx, 16.2, lz, 2.6, 2.0, 2.6, "#fff2b0", material="neon", collide=False)
        b.rig("corniche_beacon", h.x(lx), 15.8, lz)
        for x in (20.0, 60.0, 100.0, 140.0):
            h.cyl(x, 0.6, zb + 1.2, 1.4, 1.2, 1.4, "#3a3a3a", material="metal")
        for x in (40.0, 120.0):
            lamp(b, h.x(x), zb + 3.0, 0.0)


def _yacht(b, h: Half, x, z, L, c):
    """A motor yacht moored stern-to: hull, two decks, a flybridge."""
    hull = h.r(x - 4.0, x + 4.0, z - L / 2.0, z + L / 2.0)
    slab(b, hull, 1.6, 6.6, c, studs=True)
    hbox(h, x - 4.06, x + 4.06, -2.0, -1.6, z - L / 2.0 + 0.6, z + L / 2.0 - 0.6, HARBOUR_DEEP,
         collide=False)
    h.cone(x, -0.6, z + L / 2.0 + 2.2, 7.4, 4.4, 4.8, c, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    hbox(h, x - 3.0, x + 3.0, 1.6, 5.0, z - L * 0.3, z + L * 0.1, WHITE)
    hbox(h, x - 3.2, x + 3.2, 3.6, 4.6, z - L * 0.3 - 0.08, z + L * 0.1 + 0.08, "#1a2a3a",
         collide=False)
    hbox(h, x - 2.2, x + 2.2, 5.0, 7.2, z - L * 0.2, z, WHITE)
    h.box(x, 8.6, z - L * 0.1, 0.4, 2.8, 0.4, STEEL, material="metal")
    b.rig("corniche_bob", h.x(x), 1.6, z, L=L)


# ================================================================ promenade
def _promenade(b: kit.RelayArea) -> None:
    """The promenade along the harbour front, a step up from the quay: the
    grandstands stand on it, the carousel turns in the middle of it."""
    px, z0, z1 = PROM
    terrace(b, rect(-px, px, z0, z1), PROM_Y, cap="#e8dcc8")
    b.cyl([0.0, PROM_Y + 0.6, -62.0], [24.0, 1.2, 24.0], "#e8c070", studs=True)
    b.cyl([0.0, PROM_Y + 7.0, -62.0], [2.4, 12.0, 2.4], GOLD, material="metal")
    b.rig("carousel", 0.0, PROM_Y + 1.2, -62.0, r=11.0, h=11.0)
    for h in halves(b):
        for x0, x1 in ((20.0, 30.0), (96.0, 108.0), (130.0, 140.0)):
            stair_up(h, x0, x1, z0, 0.0, PROM_Y)
        # the quay: flower beds, benches, lamps
        for x in (40.0, 76.0, 118.0):
            hbox(h, x - 5.0, x + 5.0, 0.0, 1.4, -96.0, -92.0, "#a8784a", studs=True)
            for k in range(4):
                h.sphere(x - 3.6 + k * 2.4, 1.9, -94.0, 1.8, 1.4, 1.8,
                         ("#ff5a8a", "#ffd23a")[k % 2], collide=False)
        for x in (58.0, 140.0):
            kit.bench(b, h.x(x), -90.0, along="x", colour="#2a6a4a")
        for x in (56.0, 160.0):
            lamp(b, h.x(x), -48.0, PROM_Y)
        # bougainvillea down the promenade's face
        for x in (60.0, 84.0, 160.0):
            panel(b, h.x(x), 1.0, z0, 6.0, 1.6, "z-", BOUGAIN)


# =================================================================== terraces
def _town(b: kit.RelayArea) -> None:
    """The old town climbing the hill north of the straight: six terraces
    of honey limestone, stairs up each face, the casino on its square half
    way up, the chapel above it, villas along the top."""
    for k, (z0, z1, top) in enumerate(TIERS):
        xs = RAMP[0] if k == 0 else HALF[0]
        terrace(b, rect(-xs, xs, z0, z1), top)
    # the upper road along terrace 2, from headland to headland
    slab(b, rect(-HALF[0], HALF[0], ROAD2[0], ROAD2[1]), TIER_Y[2] + 0.3, 0.3, ASPHALT)
    for k in range(-29, 30):
        box(b, k * 10.0 - 2.0, k * 10.0 + 2.0, TIER_Y[2] + 0.3, TIER_Y[2] + 0.36, 74.7, 75.3, LINE,
            collide=False)
    for h in halves(b):
        # stairs up every terrace face
        for x0, x1 in ((10.0, 18.0), (56.0, 64.0), (120.0, 128.0)):
            stair_up(h, x0, x1, TIERS[0][0], 0.0, TIER_Y[1])
        for x0, x1 in ((14.0, 22.0), (100.0, 108.0), (130.0, 138.0)):
            stair_up(h, x0, x1, TIERS[1][0], TIER_Y[1], TIER_Y[2])
        for x0, x1 in ((40.0, 48.0), (110.0, 118.0), (170.0, 178.0), (232.0, 240.0),
                       (284.0, 292.0)):
            stair_up(h, x0, x1, TIERS[2][0], TIER_Y[2], TIER_Y[3])
        for x0, x1 in ((14.0, 22.0), (70.0, 78.0), (140.0, 148.0), (200.0, 208.0),
                       (262.0, 270.0)):
            stair_up(h, x0, x1, TIERS[3][0], TIER_Y[3], TIER_Y[4])
        for x0, x1 in ((48.0, 56.0), (116.0, 124.0), (188.0, 196.0), (250.0, 258.0)):
            stair_up(h, x0, x1, TIERS[4][0], TIER_Y[4], TIER_Y[5])
        for x0, x1 in ((19.0, 27.0), (86.0, 94.0), (162.0, 170.0), (232.0, 240.0),
                       (294.0, 302.0)):
            stair_up(h, x0, x1, TIERS[5][0], TIER_Y[5], TIER_Y[6])
        # bougainvillea and ivy down the faces you see from the road
        for x, k in ((36.0, 1), (80.0, 1), (160.0, 1), (24.0, 2), (76.0, 2), (150.0, 2),
                     (70.0, 3), (140.0, 3), (204.0, 3), (262.0, 3)):
            z0, lo, hi = TIERS[k - 1][0], (TIER_Y[k - 1] if k > 1 else 0.0), TIER_Y[k]
            panel(b, h.x(x), (lo + hi) / 2.0 - 0.2, z0, 7.0, hi - lo - 1.0, "z-",
                  BOUGAIN if int(x) % 3 else "#4a9a3a")
        # kerbs where the upper road meets the climb, and its lamps
        lo, hi = h.xs(RAMP[0], RAMP[1])
        kerb_paint(b, lo, hi, ROAD2[0], ROAD2[0] + 2.0, TIER_Y[2] + 0.3, along="x", n=6)
        for x in (20.0, 80.0, 140.0, 200.0, 262.0):
            lamp(b, h.x(x), 86.0, TIER_Y[2])
    _casino(b)
    _chapel(b)


def _casino(b: kit.RelayArea) -> None:
    """The casino on its square: belle-epoque front, columns, domes; the
    bridge's pier rises from a monument in the square, fountains each side."""
    y = TIER_Y[4]
    cx, cz0, cz1 = CASINO
    box(b, -cx, cx, y, y + 16.0, cz0, cz1, CREAM)
    box(b, -cx - 2.0, cx + 2.0, y + 16.0, y + 17.4, cz0 - 2.0, cz1, "#e8dcc0", studs=True)
    for x in (-24.0, -12.0, 12.0, 24.0):
        b.cyl([x, y + 8.0, cz0 - 1.1], [2.2, 16.0, 2.2], WHITE)
    panel(b, 0.0, y + 4.5, cz0, 8.0, 9.0, "z-", "#3a2a1a", decal="corniche_door")
    for x in (-18.0, 18.0):
        panel(b, x, y + 6.0, cz0, 5.0, 8.0, "z-", "#9ac8f0", decal="corniche_window")
    for sx in (-1, 1):
        chhatri = sx * 22.0
        b.cyl([chhatri, y + 17.9, 141.0], [8.1, 1.0, 8.1], "#4a8aa8")
        b.add("hemi", [chhatri, y + 18.4 + 2.7, 141.0], [7.7, 5.4, 7.7], "#4a8aa8", collide=False)
    b.cyl([0.0, y + 17.9, 141.0], [14.4, 1.0, 14.4], "#4a8aa8")
    b.add("hemi", [0.0, y + 18.4 + 4.0, 141.0], [13.8, 8.0, 13.8], "#4a8aa8", collide=False)
    kit.board_letters(b, 0.0, y + 13.0, cz0, "CASINO", 2.6, CREAM, GOLD, facing="z-", solid=False,
                      depth=0.12)
    for sx in (-1, 1):
        b.cyl([sx * 44.0, y + 1.0, 122.0], [10.0, 2.0, 10.0], WHITE, studs=True)
        b.cyl([sx * 44.0, y + 2.06, 122.0], [8.4, 0.12, 8.4], HARBOUR, collide=False, material="glass",
              alpha=0.8)
        b.rig("fountain", sx * 44.0, y + 2.0, 122.0, h=5.0, w=3.0)
    b.cyl([0.0, y + 1.0, 121.0], [12.0, 2.0, 12.0], WHITE, studs=True)
    b.cyl([0.0, y + 2.6, 121.0], [8.0, 1.2, 8.0], GOLD, material="metal")


def _chapel(b: kit.RelayArea) -> None:
    """The chapel of Sainte-Devote on the upper town's street: a white
    front, a rose window, a stepped roof and its bell in a cote."""
    y = TIER_Y[5]
    z0, z1 = 160.0, TIERS[4][1]
    box(b, -14.0, 14.0, y, y + 12.0, z0, z1, "#f4efe4")
    kit.gable(b, rect(-14.0, 14.0, z0, z1), y + 12.0, TERRACOTTA, along="z", tiers=3, rise=1.4,
              overhang=0.6)
    panel(b, 0.0, y + 2.6, z0, 4.4, 5.2, "z-", "#5a3a22", decal="corniche_door")
    panel(b, 0.0, y + 8.6, z0, 4.4, 4.4, "z-", "#3a6ab8", decal="corniche_rose")
    for sx in (-1, 1):
        lo, hi = sorted((sx * 1.6, sx * 3.0))
        box(b, lo, hi, y + 16.2, y + 21.0, z0 + 1.0, z0 + 3.0, "#f4efe4")
    box(b, -3.4, 3.4, y + 21.0, y + 22.0, z0 + 0.6, z0 + 3.4, TERRACOTTA, studs=True)
    b.rig("church_bell", 0.0, y + 19.0, z0 + 2.0, s=0.8)


# ==================================================================== houses
# (x0, x1, height, colour index, cafe colour or "") per terrace, |x| magnitudes
# per terrace: the depth of its row of houses, the stretches of it between
# the stairs (|x| magnitudes), and the heights its houses take turns at
ROWS = {
    3: ((98.0, 110.0), ((24.0, 64.0), (82.0, 132.0), (152.0, 194.0), (214.0, 256.0), (274.0, 306.0)),
        (10.0, 14.0, 17.0, 12.0)),
    4: ((134.0, 150.0), ((64.0, 110.0), (128.0, 182.0), (200.0, 244.0), (262.0, 306.0)),
        (12.0, 16.0, 10.0, 14.0)),
    5: ((162.0, 178.0), ((30.0, 82.0), (100.0, 156.0), (176.0, 226.0), (246.0, 290.0)),
        (9.0, 13.0, 11.0)),
    6: ((190.0, 204.0), ((40.0, 76.0), (100.0, 140.0), (176.0, 214.0), (250.0, 288.0)), (8.0,)),
}
CAFES = ("#2a8ad8", "#e83a2a", "#ffd23a", "#2ab84a")


def _houses(b, h: Half) -> None:
    """The pastel houses along each terrace, backs to the terrace above,
    shoulder to shoulder at their own heights, stairs up between the
    rows; villas with garden walls along the top."""
    for tier, ((z0, z1), stretches, heights) in ROWS.items():
        y = TIER_Y[tier]
        for si, (a, c) in enumerate(stretches):
            n = 1 if tier == 6 else max(1, int(round((c - a) / 13.0)))
            w = (c - a) / n
            for i in range(n):
                x0, x1 = a + w * i, a + w * (i + 1)
                hgt = heights[(i + si) % len(heights)]
                colour = PASTELS[(tier * 3 + si * 2 + i) % len(PASTELS)]
                cafe = CAFES[(tier + si) % len(CAFES)] if (i == n // 2 and (si + tier) % 2) else ""
                house(b, h, x0, x1, z0, z1, y, hgt, colour, cafe=cafe,
                      balcony=tier != 6 and (i + si) % 2 == 0, flush=tier != 6,
                      sides=(i == 0, i == n - 1))
    # the villas' garden walls and cypresses, along the top
    y = TIER_Y[6]
    for x0, x1 in ROWS[6][1]:
        hbox(h, x0 - 2.0, x1 + 2.0, y, y + 1.6, 184.0, 185.0, "#f2ece0")
        for x in (x0 + 3.0, x1 - 3.0):
            cypress(b, h.x(x), 187.5, y)
    for x in (88.0, 152.0, 230.0, 300.0):
        cypress(b, h.x(x), 200.0, y, 1.2)
    # plane trees in their planters along the streets and the front
    for x, z, y in ((20.0, 92.5, TIER_Y[3]), (90.0, 92.5, TIER_Y[3]), (160.0, 92.5, TIER_Y[3]),
                    (256.0, 92.5, TIER_Y[3]), (90.0, 113.0, TIER_Y[4]), (125.0, 113.0, TIER_Y[4]),
                    (180.0, 113.0, TIER_Y[4]), (230.0, 113.0, TIER_Y[4]), (290.0, 113.0, TIER_Y[4]),
                    (70.0, 153.0, TIER_Y[5]), (140.0, 153.0, TIER_Y[5]), (210.0, 153.0, TIER_Y[5]),
                    (280.0, 153.0, TIER_Y[5]), (70.0, -76.0, PROM_Y), (100.0, -76.0, PROM_Y),
                    (130.0, -76.0, PROM_Y), (50.0, -86.0, 0.0), (90.0, -86.0, 0.0), (125.0, -86.0, 0.0)):
        plane_tree(b, h.x(x), z, y)


# ==================================================================== hill
def _hill(b, h: Half) -> None:
    """The hotel's headland: four garden terraces, each a step of four,
    cut by the grand stair up the front, the garden stairs north and
    south, and the cellar under the ballroom."""
    cuts = [h.r(*GRAND), h.r(*CELLAR), h.r(GSTAIR[0], GSTAIR[1], 54.0, 66.0),
            h.r(GSTAIR[0], GSTAIR[1], -78.0, -56.0)]
    base = 0.0
    for k, (xi, z0, z1, top) in enumerate(HILL):
        for piece in carve(h.r(xi, HALF[0], z0, z1), cuts):
            terrace(b, piece, top, base=base, side=STONE, cap=(LAWN, LAWN_DARK, LAWN, PAVE)[k])
        base = top
    # the cellar's roof is the ballroom's floor, the stair's well left open
    for piece in carve(h.r(*CELLAR[:2], *CELLAR[2:]), [h.r(*UP)]):
        slab(b, piece, HOTEL_Y, HOTEL_Y - CELLAR_TOP, PAVE)
    h.flight_x(GRAND[0], GRAND[1], GRAND[2], GRAND[3], 0.0, HOTEL_Y, WHITE, fill=0.0)
    h.flight_z(70.0, 54.0, GSTAIR[0], GSTAIR[1], TIER_Y[2], HOTEL_Y, WHITE, fill=0.0)
    h.flight_z(HROAD[2], -56.0, GSTAIR[0], GSTAIR[1], 0.0, HOTEL_Y, WHITE, fill=0.0)
    # the hill's gardens: palms, cypresses, flower beds on the terraces
    for x, z, k in ((207.0, -70.0, 1), (207.0, 63.0, 1), (213.0, -64.0, 2), (213.0, 62.0, 2),
                    (280.0, -71.0, 1), (230.0, -71.0, 1), (290.0, 63.0, 2)):
        palm(b, h.x(x), z, HILL[k - 1][3], 1.0)
    for x, z, k in ((219.0, -50.0, 3), (219.0, 46.0, 3), (240.0, -59.0, 3), (290.0, -59.0, 3),
                    (240.0, 57.0, 3), (280.0, 57.0, 3)):
        cypress(b, h.x(x), z, HILL[k - 1][3])
    for x0, x1, z0, z1, k in ((206.0, 208.0, -64.0, -16.0, 1), (206.0, 208.0, 16.0, 60.0, 1),
                              (212.0, 214.0, -58.0, -16.0, 2), (212.0, 214.0, 16.0, 56.0, 2)):
        top = HILL[k - 1][3]
        hbox(h, x0, x1, top, top + 0.8, z0, z1, "#a8784a", studs=True)
        for i in range(int((z1 - z0) // 4.0)):
            h.sphere((x0 + x1) / 2.0, top + 1.2, z0 + 2.0 + i * 4.0, 1.8, 1.0, 1.8,
                     ("#ff4a6a", "#ffd23a", BOUGAIN)[i % 3], collide=False)


# ==================================================================== hotel
def _hotel(b, h: Half) -> None:
    """The grand hotel on its headland: the ballroom with the flag, a door
    on three sides, the hairpin round its forecourt, the lawn with its
    fountain to the north, the sea terrace to the south, and the cellar
    below where the tunnel comes up."""
    x0, x1, z0, z1 = HOTEL
    y = HOTEL_Y
    doors = {h.inward: [(-8.0, 8.0, y + 12.0)],
             "z-": [(*h.xs(250.0, 266.0), y + 10.0)],
             "z+": [(*h.xs(250.0, 266.0), y + 10.0)]}
    room_walls(b, h.r(x0, x1, z0, z1), 2.0, y, y + BALL_H, CREAM, doors=doors)
    hbox(h, x0 - 1.0, x1 + 1.0, y + BALL_H, y + BALL_H + 1.4, z0 - 1.0, z1 + 1.0, "#e8dcc0",
         studs=True)
    for i in range(3):
        ins = 3.0 + i * 4.0
        hbox(h, x0 + ins, x1 - ins, y + BALL_H + 1.4 + i * 2.6, y + BALL_H + 4.0 + i * 2.6,
             z0 + ins, z1 - ins, ("#4a5a6a", "#3a4a5a")[i % 2], decal="shingles")
    b.add("hemi", [h.x(264.0), y + BALL_H + 9.2 + 5.0, 0.0], [16.0, 10.0, 16.0], "#4a8aa8",
          collide=False)
    h.box(264.0, y + BALL_H + 8.6, 0.0, 14.0, 1.2, 14.0, "#3a4a5a", collide=False)
    # its face to the town: columns, arched windows, its name in gold
    for z in (-28.0, -18.0, 18.0, 28.0):
        hbox(h, x0 - 0.6, x0, y, y + BALL_H, z - 1.0, z + 1.0, WHITE)
        panel(b, h.x(x0), y + 9.0, z - 5.0 if z > 0 else z + 5.0, 4.0, 8.0, h.inward, "#9ac8f0",
              decal="corniche_window")
    hbox(h, x0 - 4.0, x0, y + 12.0, y + 12.6, -10.0, 10.0, GOLD, collide=False)
    for z in (-9.0, 9.0):
        h.box(x0 - 3.6, y + 6.0, z, 0.6, 12.0, 0.6, GOLD, material="metal")
    kit.board_letters(b, h.x(x0), y + BALL_H - 1.4, 0.0, "HOTEL", 2.0, CREAM, GOLD,
                      facing=h.inward, solid=False, depth=0.12)
    for zz, facing in ((z0, "z-"), (z1, "z+")):
        for x in (242.0, 276.0, 286.0):
            panel(b, h.x(x), y + 9.0, zz, 4.0, 8.0, facing, "#9ac8f0", decal="corniche_window")
    # inside: the flag on the dance floor, chandeliers, tables, the gallery
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], y, h.colour, h.neon, base="#e8dcc0")
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    hbox(h, 246.0, 286.0, y, y + 0.06, -26.0, 2.0, "#3a2a2a", collide=False, decal="corniche_floor")
    for z in (-14.0, 14.0):
        h.box(260.0, y + BALL_H - 1.0, z, 0.4, 2.0, 0.4, GOLD, collide=False)
        b.rig("corniche_chandelier", h.x(260.0), y + BALL_H - 2.0, z)
    for x, z in ((244.0, 20.0), (244.0, -24.0), (286.0, -18.0)):
        h.cyl(x, y + 1.4, z, 4.4, 2.8, 4.4, "#2a6a3a", studs=True)
    for x, z in ((246.0, 10.0), (246.0, -10.0), (276.0, 14.0), (276.0, -28.0)):
        h.cyl(x, y + BALL_H / 2.0, z, 2.4, BALL_H, 2.4, "#f4efe4")
    for x in (244.0, 276.0):
        panel(b, h.x(x), y + 10.0, z1 - 2.0, 7.0, 5.0, "z-", "#c8a040", decal="corniche_painting")
        panel(b, h.x(x), y + 10.0, z0 + 2.0, 7.0, 5.0, "z+", "#c8a040", decal="corniche_painting")
    panel(b, h.x(x1 - 2.0), y + 12.0, 0.0, 12.0, 6.0, h.inward, "#c8a040", decal="corniche_painting")
    hbox(h, 280.0, 290.0, y + 7.0, y + 8.0, z0 + 2.0, z1 - 2.0, "#8a5a3a", studs=True)
    hbox(h, 280.0, 281.0, y + 8.0, y + 10.4, z0 + 2.0, z1 - 12.0, GOLD, material="metal")
    h.flight_x(271.6, 280.0, z1 - 10.0, z1 - 2.0, y, y + 8.0, "#8a5a3a", fill=y)
    strip_light(b, h.x(264.0), 0.0, y + BALL_H, 40.0, "z", "#fff2c8")
    # the stairwell from the cellar, railed
    ux0, ux1, uz0, uz1 = UP
    hbox(h, ux0 - 1.0, ux0, y, y + 2.6, uz0 - 1.0, uz1, GOLD, material="metal")
    hbox(h, ux1, ux1 + 1.0, y, y + 2.6, uz0 - 1.0, uz1, GOLD, material="metal")
    hbox(h, ux0, ux1, y, y + 2.6, uz0 - 1.0, uz0, GOLD, material="metal")
    # the forecourt is the hairpin: asphalt, kerbs, tyre walls
    for piece in carve(h.r(HILL[3][0], x0, HILL[3][1] + 0.8, HILL[3][2] - 0.8), [h.r(*GRAND)]):
        slab(b, piece, y + 0.3, 0.3, ASPHALT)
    lo, hi = h.xs(HILL[3][0] + 0.6, HILL[3][0] + 3.0)
    kerb_paint(b, lo, hi, 12.0, 52.0, y + 0.3, along="z", n=12)
    kerb_paint(b, lo, hi, -54.0, -12.0, y + 0.3, along="z", n=12)
    tyres(b, h, 224.0, 230.0, 40.0, 46.0, "#ffd23a", y=y + 0.3)
    tyres(b, h, 224.0, 230.0, -46.0, -40.0, "#2a8ad8", y=y + 0.3)
    kit.banner_mast(b, h.x(230.0), 26.0, y + 0.3, 24.0, h.team, h.inward)
    # the lawn to the north: a fountain, beds, palms; the sea terrace to
    # the south: parasols and tables
    h.cyl(272.0, y + 1.0, 44.0, 10.0, 2.0, 10.0, WHITE, studs=True)
    h.cyl(272.0, y + 2.06, 44.0, 8.4, 0.12, 8.4, HARBOUR, collide=False, material="glass", alpha=0.8)
    b.rig("fountain", h.x(272.0), y + 2.0, 44.0, h=4.0, w=2.6)
    for x in (240.0, 300.0):
        palm(b, h.x(x), 44.0, y, 1.1)
    for x in (244.0, 274.0):
        cafe_table(b, h, x, -44.0, y, ("#e83a2a", "#ffd23a")[int(x) % 2])
    for xa, xb in ((HILL[3][0], GSTAIR[0]), (GSTAIR[1], HALF[0])):
        hbox(h, xa, xb, y, y + 1.4, -56.0, -55.2, WHITE)
        hbox(h, xa, xb, y, y + 1.4, 53.2, 54.0, WHITE)
    # behind it, the service yard: crates, laundry baskets, the bins
    for x, z in ((300.0, -40.0), (300.0, -10.0), (300.0, 20.0)):
        hbox(h, x - 3.0, x + 3.0, y, y + 4.0, z - 3.0, z + 3.0, "#b88a5a", studs=True)
    # the cellar: dressed stone walls, wine racks, casks, lamps
    cx0, cx1, cz0, cz1 = CELLAR
    t = 0.3
    hbox(h, cx0, cx0 + t, 0.0, CELLAR_TOP, cz0, cz1, "#c9b48a")
    hbox(h, cx1 - t, cx1, 0.0, CELLAR_TOP, cz0, cz1, "#c9b48a")
    hbox(h, cx0 + t, cx1 - t, 0.0, CELLAR_TOP, cz0, cz0 + t, "#c9b48a")
    hbox(h, cx0 + t, cx1 - t, 0.0, CELLAR_TOP, cz1 - t, cz1, "#c9b48a")
    hbox(h, 230.0, 250.0, 0.0, 7.0, cz1 - t - 2.0, cz1 - t, "#6a4a2a", studs=True)
    panel(b, h.x(240.0), 3.5, cz1 - t - 2.0, 19.0, 6.4, "z-", "#3a2a1a", decal="corniche_rack")
    for x, z in ((236.0, 20.0), (244.0, 20.0), (264.0, 6.0)):
        h.cyl(x, 1.6, z, 3.0, 3.2, 3.0, "#7a4a2a")
    strip_light(b, h.x(246.0), 16.0, CELLAR_TOP, 14.0, "x", "#ffb050")


def _supercar(b, h: Half, x, z, c, y=0.3):
    hbox(h, x - 4.6, x + 4.6, y, y + 1.6, z - 2.0, z + 2.0, c, studs=True)
    hbox(h, x - 2.0, x + 1.6, y + 1.6, y + 2.6, z - 1.6, z + 1.6, "#1a2a3a")
    for dx in (-3.0, 3.0):
        for dz in (-2.06, 2.06):
            h.cyl(x + dx, y + 0.8, z + dz, 1.8, 0.4, 1.8, TYRE, collide=False, r=[math.pi / 2.0, 0.0, 0.0])


# =================================================================== tunnel
def _tunnel(b, h: Half) -> None:
    """The road tunnel: down from race control's lobby, out under the town
    and the hill in sodium light, up into the hotel's cellar."""
    z0, z1 = TUN_Z
    h.flight_x(4.0, 23.2, z0, z1, 0.0, T_FLOOR, STEEL, fill=T_FLOOR - 1.0)
    h.slab(23.2, T_END, z0, z1, T_FLOOR, 1.0, ASPHALT, studs=True)
    h.flight_x(T_END, T_END + 19.2, z0, z1, T_FLOOR, 0.0, "#8a7a62", fill=T_FLOOR - 1.0)
    for sz in (-1, 1):
        zz = z0 - 0.5 if sz < 0 else z1 + 0.5
        hbox(h, 4.0, T_END + 19.2, T_FLOOR, -6.0, zz - 0.5, zz + 0.5, "#9aa0a8")
    for x in range(34, int(T_END), 16):
        strip_light(b, h.x(float(x)), (z0 + z1) / 2.0, -6.0, 6.0, "x", "#ffa040")
    for x in range(30, int(T_END) - 4, 12):
        hbox(h, x, x + 6.0, T_FLOOR, T_FLOOR + 0.06, 8.8, 9.2, LINE, collide=False)
    for x in (60.0, 120.0, 180.0):
        panel(b, h.x(x), -11.0, z1, 10.0, 3.0, "z-", "#1a2a3a",
              decal=kit.sign_decal("TUNNEL", "#1a2a3a", "#ffa040", 3.3))
    b.rig("corniche_tunnelcar", h.x(120.0), T_FLOOR + 0.4, 9.0, x0=h.x(24.0), x1=h.x(T_END - 4.0))
    # the stairwell's rails in the cellar
    hbox(h, T_END + 2.4, T_END + 19.2, 0.0, 2.6, z1, z1 + 1.0, GOLD, material="metal")
    hbox(h, T_END + 1.4, T_END + 2.4, 0.0, 2.6, z0 + 0.3, z1 + 1.0, GOLD, material="metal")


# ================================================================ grandstand
def _stand(b, h: Half) -> None:
    """A grandstand on the promenade: six tiers, the crowd on them, a
    canopy over the top -- the high ground over the straight."""
    x0, x1, z0, z1 = STAND
    for k in range(1, 7):
        h.slab(x0, x1, z0, z1 - 4.0 * (k - 1), PROM_Y + 2.0 * k, 2.0, ("#2a6aa8", "#3a7ab8")[k % 2],
               studs=True)
    top = PROM_Y + 12.0
    for x in (x0 + 2.0, (x0 + x1) / 2.0, x1 - 2.0):
        h.box(x, top + 6.0, z0 + 1.0, 1.2, 12.0, 1.2, STEEL, material="metal")
    hbox(h, x0 - 2.0, x1 + 2.0, top + 12.0, top + 12.8, z0 - 2.0, z0 + 14.0, WHITE)
    panel(b, h.x((x0 + x1) / 2.0), top + 10.7, z0 + 14.0, 30.0, 2.6, "z+", "#e83a2a",
          decal=kit.sign_decal("GRAND PRIX", "#e83a2a", WHITE, 11.0))
    # (the front edge goes as a point, so it lands on the map's own z)
    b.rig("corniche_crowd", h.x((x0 + x1) / 2.0), PROM_Y, (z0 + z1) / 2.0, x0=h.x(x0 + 3.0),
          x1=h.x(x1 - 3.0), rows=6, front_p=[h.x((x0 + x1) / 2.0), PROM_Y, z1])
    hbox(h, x1 + 4.0, x1 + 5.0, PROM_Y, PROM_Y + 20.0, z0 + 6.0, z0 + 8.0, STEEL, material="metal")
    b.rig("corniche_screen", h.x(x1 + 4.5), PROM_Y + 18.0, z0 + 8.4)
    # sponsor banners on the stand's back
    for x in (70.0, 105.0, 140.0):
        c = ("#ffd23a", "#2a8ad8", "#e83a2a")[int(x) % 3]
        panel(b, h.x(x), PROM_Y + 5.0, z0, 12.0, 3.0, "z-", c,
              decal=kit.sign_decal(("RIVIERA", "VELOCE", "AZUR")[int(x) % 3], c, "#1a1a1a", 4.0))
    # catch fence along the straight's south side, gaps to get through
    for xa, xb in ((4.0, 38.0), (52.0, 90.0), (98.0, 176.0)):
        hbox(h, xa, xb, 0.3, 1.4, STRAIGHT[0] - 2.6, STRAIGHT[0] - 1.4, WHITE)
        for x in range(int(xa) + 4, int(xb), 15):
            h.box(float(x), 5.2, STRAIGHT[0] - 2.0, 0.4, 7.6, 0.4, STEEL, material="metal")


# ===================================================================== pool
def _pool(b, h: Half) -> None:
    """The swimming pool on the mole the chicane snakes round: sunk in
    its deck, loungers and parasols, tyre walls on the road."""
    kit.channel(b, h.r(*POOL), 3.0, "#5ab8d8", studs=True)
    kit.water_sheet(b, h.r(*POOL), -0.8, "#3ac8f0", alpha=0.65)
    h.flight_x(POOL[0], POOL[0] + 4.8, -126.0, -122.0, 0.0, -3.0, WHITE, fill=-3.0)
    for x in (200.0, 210.0, 220.0):
        hbox(h, x - 1.6, x + 1.6, 0.0, 1.0, -144.0, -140.0, WHITE, studs=True)
        h.box(x + 3.0, 3.5, -142.0, 0.4, 7.0, 0.4, "#f2f2f2")
        b.add("hemi", [h.x(x + 3.0), 7.0, -142.0], [6.0, 1.6, 6.0],
              ("#ff5a5a", "#ffd23a")[int(x) % 2], collide=False)
    hbox(h, 230.0, 232.0, 0.0, 1.0, -134.0, -114.0, "#f2f2f2")
    tyres(b, h, 182.0, 188.0, -108.0, -100.0, "#ffd23a")
    tyres(b, h, 236.0, 242.0, -110.0, -100.0, "#2a8ad8")
    tyres(b, h, 200.0, 214.0, -104.0, -100.0, KERB_RED)


# ================================================================== paddock
def _paddock(b, h: Half) -> None:
    """The paddock terrace behind the pits: the team's motorhome, tyre
    towers, the hauler -- and the parked supercars of the yacht owners."""
    y = TIER_Y[1]
    x0, x1, z0, z1 = 70.0, 94.0, 52.0, 60.0
    hbox(h, x0, x1, y, y + 7.0, z0, z1, h.colour, studs=True)
    hbox(h, x0, x1, y + 7.0, y + 7.4, z0 - 3.0, z0, "#f2f2f2")
    for xx in (x0 + 0.4, x1 - 0.4):
        h.box(xx, y + 3.5, z0 - 2.6, 0.4, 7.0, 0.4, STEEL)
    panel(b, h.x((x0 + x1) / 2.0), y + 4.6, z0, 18.0, 2.0, "z-", "#1a2a3a", material="glass")
    for x, z, n in ((50.0, 55.0, 4), (116.0, 58.0, 3), (176.0, 56.0, 5)):
        for k in range(n):
            h.cyl(x, y + 0.8 + k * 1.6, z, 3.4, 1.6, 3.4, TYRE if k % 2 else "#2a2a2e")
    # the ground floor of the paddock: the hauler and the tyre stacks
    hbox(h, 58.0, 88.0, 0.0, 8.0, 2.0, 8.0, "#2a2a32", studs=True)
    panel(b, h.x(73.0), 4.5, 2.0, 22.0, 3.0, "z-", h.colour,
          decal=kit.sign_decal("RACING", h.colour, WHITE, 7.0))
    for x, z in ((64.0, 30.0), (84.0, 30.0)):
        for k in range(3):
            h.cyl(x, 0.8 + k * 1.6, z, 3.4, 1.6, 3.4, TYRE if k % 2 else "#2a2a2e")
    for x, z, c in ((62.0, 86.0, "#e83a2a"), (150.0, 86.0, "#ffd23a"), (214.0, 86.0, "#2a2a2a")):
        _supercar(b, h, x, z, c, y=TIER_Y[2])
    for x, z, c in ((96.0, 122.0, "#f2f2f2"), (150.0, 124.0, "#2a8ad8")):
        _supercar(b, h, x, z, c, y=TIER_Y[4])


# ================================================================= outposts
def _hospitality(b, h: Half) -> None:
    """The team's hospitality pavilion on the paddock terrace: glass and
    its colours -- an outpost."""
    x0, x1, z0, z1 = 140.0, 170.0, 48.0, 64.0
    y = TIER_Y[1]
    room_walls(b, h.r(x0, x1, z0, z1), 1.4, y, y + 10.0, WHITE,
               doors={h.inward: [(50.0, 62.0, y + 8.0)], h.outward: [(50.0, 62.0, y + 8.0)]})
    hbox(h, x0, x1, y + 10.0, y + 11.2, z0, z1, h.colour, studs=True)
    for z in (z0, z1):
        panel(b, h.x((x0 + x1) / 2.0), y + 4.4, z, 20.0, 4.6, "z+" if z > 50 else "z-", "#9ac8f0",
              material="glass", alpha=0.7)
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, y + 10.0, 22.0, "x", "#f4f8ff")
    for dx in (-7.0, 7.0):
        b.outpost(h.team, h.x((x0 + x1) / 2.0 + dx), y, (z0 + z1) / 2.0, h.yaw_in)
    hbox(h, 144.0, 150.0, y, y + 2.6, z0 + 2.0, z0 + 5.0, h.dark, studs=True)
    panel(b, h.x((x0 + x1) / 2.0), y + 8.6, z0, 14.0, 2.4, "z-", h.colour,
          decal=kit.sign_decal("HOSPITALITY", h.colour, WHITE, 5.8))


def _kiosk(b, h: Half) -> None:
    """The tabac kiosk on the quay and the marshals' post by the gravel
    trap -- the other outpost."""
    x0, x1, z0, z1 = KIOSK
    y = 0.0
    room_walls(b, h.r(x0, x1, z0, z1), 1.4, y, y + 9.0, "#2a6a4a",
               doors={h.inward: [(-96.0, -86.0, y + 8.0)], h.outward: [(-96.0, -86.0, y + 8.0)]})
    hbox(h, x0 - 1.0, x1, y + 9.0, y + 10.2, z0 - 1.0, z1 + 1.0, "#e83a2a", studs=True)
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, y + 9.0, 16.0, "x", "#fff2c0")
    for dx in (-5.0, 5.0):
        b.outpost(h.team, h.x((x0 + x1) / 2.0 + dx), y, (z0 + z1) / 2.0, h.yaw_in)
    panel(b, h.x((x0 + x1) / 2.0), y + 7.4, z1, 12.0, 2.4, "z+", "#e83a2a",
          decal=kit.sign_decal("TABAC", "#e83a2a", WHITE, 5.0))
    hbox(h, 180.0, 186.0, 0.0, 2.0, -66.0, -60.0, "#f2a020", studs=True)
    b.rig("corniche_marshal", h.x(183.0), 2.0, -63.0, yaw=0.0)


# ===================================================================== mole
def _mole(b, h: Half) -> None:
    """The harbour arm out to the breakwater: containers, a crane, the slip
    with a fishing boat up on it, the loading dock."""
    for x0, z0, c in ((182.0, -170.0, "#2a6aa8"), (210.0, -182.0, "#e83a2a"),
                      (250.0, -160.0, "#ffd23a"), (276.0, -190.0, "#2a8a5a")):
        hbox(h, x0, x0 + 12.0, 0.0, 6.0, z0, z0 + 6.0, c, studs=True)
        hbox(h, x0 + 2.0, x0 + 8.0, 6.0, 9.0, z0 + 0.6, z0 + 5.4, "#3a3a42", studs=True)
    # the loading dock: a step up, its edge
    terrace(b, h.r(254.0, HALF[0], -140.0, -116.0), 3.0, side=STONE_DARK, cap="#b8a890")
    stair_up(h, 262.0, 272.0, -140.0, 0.0, 3.0)
    h.box(290.0, 15.0, -128.0, 2.0, 24.0, 2.0, "#e8a020", material="metal")
    h.box(290.0, 27.6, -136.0, 2.0, 1.2, 18.0, "#e8a020", material="metal", collide=False)
    # the fishing boat up on its slip
    hbox(h, 240.0, 248.0, 0.0, 3.0, -130.0, -114.0, "#2a6aa8", studs=True)
    hbox(h, 240.6, 247.4, 3.0, 3.2, -129.0, -115.0, "#f2e8d0", collide=False)
    # the harbour master's office: two floors, a flag on its roof
    x0, x1, z0, z1 = 284.0, 304.0, -178.0, -160.0
    hbox(h, x0, x1, 0.0, 12.0, z0, z1, "#f2ece0")
    hbox(h, x0 - 0.6, x1 + 0.6, 12.0, 13.2, z0 - 0.6, z1 + 0.6, "#2a6a8a", studs=True)
    for x in (288.0, 300.0):
        for y in (4.0, 9.0):
            panel(b, h.x(x), y, z1, 2.6, 3.2, "z+", "#3a6a9a", decal="corniche_shutter")
    panel(b, h.x(294.0), 2.1, z1, 3.0, 4.2, "z+", "#4a3a2a", decal="corniche_door")
    panel(b, h.x(294.0), 7.0, z1, 8.0, 1.4, "z+", "#2a6a8a",
          decal=kit.sign_decal("CAPITAINERIE", "#2a6a8a", WHITE, 5.7))
    h.cyl(300.0, 17.2, -174.0, 0.4, 8.0, 0.4, STEEL, material="metal")
    # the sea wall's walk along the mole, the open sea beyond its glass
    terrace(b, h.r(BASIN[0], HALF[0], -HALF[1], -204.0), 3.0, side=STONE_DARK, cap="#b8a890")
    for xa, xb in ((196.0, 206.0), (256.0, 266.0)):
        h.flight_z(-198.0, -204.0, xa, xb, 0.0, 3.0, "#b8a890", fill=0.0, rise=1.0)
    for z in (-190.0, -170.0, -150.0, -130.0, -110.0):
        h.cyl(BASIN[0] + 1.6, 0.6, z, 1.4, 1.2, 1.4, "#3a3a3a", material="metal")


# ============================================================== street life
def _street_life(b, h: Half) -> None:
    """Palms along the front and up the hill, cafes under umbrellas on the
    corner by Turn 1, the block of flats on the corner, tyre walls and
    barriers on the roads."""
    for x, z, y in ((30.0, -76.0, PROM_Y), (172.0, -50.0, PROM_Y), (180.0, -10.0, 0.0),
                    (180.0, 50.0, TIER_Y[1]), (24.0, 52.0, TIER_Y[1]), (64.0, 94.0, TIER_Y[3]),
                    (140.0, 94.0, TIER_Y[3]), (230.0, 94.0, TIER_Y[3]), (100.0, 128.0, TIER_Y[4]),
                    (190.0, 128.0, TIER_Y[4]), (96.0, 154.0, TIER_Y[5]), (236.0, 154.0, TIER_Y[5])):
        palm(b, h.x(x), z, y, 1.0)
    for x, z, y in ((200.0, 92.0, TIER_Y[3]), (60.0, 116.0, TIER_Y[4]), (240.0, 116.0, TIER_Y[4]),
                    (150.0, 154.0, TIER_Y[5]), (70.0, 182.0, TIER_Y[6]), (210.0, 182.0, TIER_Y[6])):
        cafe_table(b, h, x, z, y, ("#e83a2a", "#2a8ad8", "#ffd23a")[int(x) % 3])
    tyres(b, h, 196.0, 200.0, -14.0, 0.0, "#ffd23a")
    tyres(b, h, 186.0, 190.0, 12.0, 24.0, KERB_RED)
    tyres(b, h, 182.0, 186.0, -56.0, -46.0, "#2a8ad8")
    tyres(b, h, 196.0, 202.0, -70.0, -64.0, KERB_RED)
    for x, z in ((222.0, -100.0), (270.0, -100.0)):
        hbox(h, x - 6.0, x + 6.0, 0.0, 2.6, z - 0.8, z + 0.8, "#f2f2f2")
        hbox(h, x - 6.0, x + 6.0, 1.2, 1.8, z - 0.86, z + 0.86, KERB_RED, collide=False)
    # the block at Turn 1: two pastel buildings with balconies and a bar
    for x0, x1, hgt, c in ((96.0, 130.0, 14.0, LEMON), (140.0, 176.0, 18.0, ROSE)):
        hbox(h, x0, x1, 0.0, hgt, 10.0, 36.0, c)
        hbox(h, x0 - 0.6, x1 + 0.6, hgt, hgt + 1.2, 9.4, 36.6, TERRACOTTA, studs=True)
        for i in range(int((x1 - x0) // 7)):
            wx = x0 + 3.5 + i * 7.0
            for wy in (4.0, 9.0, 14.0):
                if wy + 2.0 > hgt:
                    continue
                panel(b, h.x(wx), wy, 10.0, 2.4, 3.2, "z-", "#3a6a9a", decal="corniche_shutter")
        hbox(h, x0 + 1.0, x1 - 1.0, 7.0, 7.4, 7.6, 10.0, "#f2f2f2")
        hbox(h, x0 + 1.0, x1 - 1.0, 7.4, 8.4, 7.6, 8.0, "#2a2a2a")
    for x in (100.0, 112.0, 124.0):
        h.cyl(x, 1.0, 4.0, 3.0, 2.0, 3.0, WHITE, studs=True)
        h.box(x, 4.0, 4.0, 0.3, 4.0, 0.3, "#f2f2f2")
        b.add("hemi", [h.x(x), 6.0, 4.0], [7.0, 2.0, 7.0], ("#e83a2a", "#f2f2f2")[int(x) % 2],
              collide=False)
    # scooters parked on the upper road's pavement
    for x in (30.0, 126.0, 190.0):
        hbox(h, x - 1.6, x + 1.6, TIER_Y[2], TIER_Y[2] + 1.6, 87.0, 88.4, ("#7ac8b8", "#e83a2a")[int(x) % 2])


# ===================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """The sea wall round the harbour and behind the headlands (glass up
    top, so the sea is still there), the mountain behind the town with the
    corniche road cut into it, the sea beyond everything else."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    zc = HILL[0][2]
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m)))
        box(b, lo, hi, 0.0, 20.0, -hz - m, zc, STONE_DARK)
        box(b, lo, hi, 20.0, WALL_HEAD, -hz - m, zc, GLASS, alpha=0.14, material="glass")
        box(b, lo, hi, 0.0, WALL_HILL, zc, hz + m, ROCK)
        panel(b, sx * hx, 18.6, (-hz + zc) / 2.0, hz + zc - 4.0, 1.0, "x+" if sx < 0 else "x-",
              KERB_RED)
    box(b, -hx, hx, 0.0, WALL_HILL, hz, hz + m, ROCK)
    box(b, -hx, hx, 0.0, 8.0, -hz - m, -hz, STONE_DARK)
    box(b, -hx, hx, 8.0, WALL_SEA, -hz - m, -hz, GLASS, alpha=0.14, material="glass")
    panel(b, 0.0, 6.6, -hz, 2 * hx - 4.0, 1.0, "z+", KERB_RED)
    # the sea
    far = 1400.0
    box(b, -far, far, -1.4, -1.0, -BAND, -hz - m, HARBOUR, collide=False, material="glass", alpha=0.85)
    for sx in (-1, 1):
        box(b, *sorted((sx * (hx + m), sx * far)), -1.4, -1.0, -hz - m, zc, HARBOUR, collide=False,
            material="glass", alpha=0.85)
    # the mountain: a cliff behind the wall, the corniche road on its
    # ledge, crags above with scrub, umbrella pines and villages, and the
    # two peaks the cable cars climb
    rng = random.Random(0xC1)
    z0 = hz + m
    lime = ("#e2d2b0", "#d6c49e", "#cab690")
    x = -520.0
    while x < 520.0:
        w = rng.uniform(30.0, 56.0)
        top = rng.uniform(47.0, LEDGE_Y - 1.0)
        box(b, x, x + w, 0.0, top, z0, z0 + 14.0, lime[int(x) % 3], collide=False)
        x += w
    box(b, -520.0, 520.0, 0.0, LEDGE_Y - 0.4, z0 + 14.0, z0 + 30.0, "#b4a282", collide=False)
    box(b, -520.0, 520.0, LEDGE_Y - 0.4, LEDGE_Y, z0 + 14.0, z0 + 30.0, ASPHALT, collide=False)
    box(b, -520.0, 520.0, LEDGE_Y, LEDGE_Y + 1.6, z0 + 14.0, z0 + 15.0, "#f2f2f2", collide=False)
    x = -520.0
    while x < 520.0:
        w = rng.uniform(40.0, 80.0)
        top = rng.uniform(78.0, 126.0)
        if abs(abs(x + w / 2.0) - 160.0) < 50.0:
            top = rng.uniform(60.0, 66.0)     # (the cable car's cleft)
        d = rng.uniform(40.0, 80.0)
        box(b, x, x + w, 0.0, top, z0 + 30.0, z0 + 30.0 + d, lime[(int(x) + 1) % 3], collide=False)
        box(b, x + 2.0, x + w - 2.0, top, top + 1.6, z0 + 34.0, z0 + 26.0 + d, "#7a9a56", collide=False)
        g = top + 1.6
        if rng.random() < 0.75:
            for k in range(rng.randint(1, 3)):
                hw = rng.uniform(7.0, 11.0)
                hx0 = x + 3.0 + k * (w - 6.0) / 3.0
                if hx0 + hw > x + w - 3.0:
                    break
                hgt = rng.uniform(6.0, 11.0)
                c = rng.choice(PASTELS)
                hz0 = z0 + 36.0 + rng.uniform(0.0, 6.0)
                box(b, hx0, hx0 + hw, g, g + hgt, hz0, hz0 + 9.0, c, collide=False)
                box(b, hx0 - 0.6, hx0 + hw + 0.6, g + hgt, g + hgt + 1.4, hz0 - 0.6, hz0 + 9.6,
                    TERRACOTTA, collide=False)
        else:
            for k in range(3):
                px = x + 6.0 + k * (w - 12.0) / 2.0
                b.cyl([px, g + 3.0, z0 + 40.0], [1.0, 6.0, 1.0], "#7a5a3a", collide=False)
                b.sphere([px, g + 6.6, z0 + 40.0], [9.0, 3.0, 9.0], "#3f6a34", collide=False)
        x += w
    for sx in (-1, 1):
        px = sx * 160.0
        base = 0.0
        for half, top, za, zb in ((60.0, 96.0, 340.0, 414.0), (40.0, 132.0, 344.0, 404.0),
                                  (22.0, 160.0, 348.0, 392.0), (13.0, 171.0, 354.0, 380.0)):
            box(b, px - half, px + half, base, top, za, zb, lime[int(top) % 3], collide=False)
            base = top
        box(b, px - 58.0, px + 58.0, 96.0, 97.4, 342.0, 344.0, "#7a9a56", collide=False)
    # the cliff's face over the town: strata, ivy, a spring
    for y, hgt, c in ((27.0, 1.6, "#b4a282"), (33.0, 1.2, "#cdbd99"), (39.5, 2.0, "#b4a282")):
        panel(b, 0.0, y, hz, 2 * hx, hgt, "z-", c)
        for sx in (-1, 1):
            panel(b, sx * hx, y, (zc + hz) / 2.0, hz - zc, hgt, "x+" if sx < 0 else "x-", c)
    for sx in (-1, 1):
        for x, y, w in ((30.0, 30.2, 14.0), (96.0, 36.0, 10.0), (150.0, 30.2, 18.0), (214.0, 36.0, 12.0),
                        (268.0, 30.2, 10.0)):
            panel(b, sx * x, y, hz, w, 3.2, "z-", "#5a8a3a")
    # the corniche road comes down the headlands to the sea, on viaducts
    for sx in (-1, 1):
        rx = sx * (hx + m + 22.0)
        run, drop = 2.0 * (hz + 22.0 + m), LEDGE_Y - 1.0
        a = math.atan2(drop, run)
        b.box([rx, (LEDGE_Y + 1.0) / 2.0 - 0.3, 0.0], [16.0, 0.6, math.hypot(run, drop)], ASPHALT,
              collide=False, r=[-a, 0.0, 0.0])
        for z in (-160.0, -60.0, 40.0):
            yz = 1.0 + drop * (z + hz + m + 22.0) / run
            b.box([rx, yz / 2.0 - 1.0, z], [6.0, yz + 1.0, 6.0], "#c8ccd2", collide=False)
    box(b, -520.0, 520.0, -1.0, 1.0, -hz - m - 30.0, -hz - m - 14.0, "#c8ccd2", collide=False)
    kit.backdrop(b, "hills", 0.0, random.Random(0xC0), colours=["#7aa860", "#6a9858", "#8ab870"],
                 sides=("z+",), depth=260.0)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    hx, hz = HALF
    m = b.margin
    b.rig("corniche_racers", 0.0, 0.0, 0.0, hx=hx + m + 22.0, hz=hz + m + 22.0, n=7,
          yn=LEDGE_Y, ys=1.0)
    b.rig("corniche_bridgecar", 0.0, BRIDGE_Y + 0.4, 0.0, len=2 * hz + 2 * m + 60.0)
    b.rig("corniche_heli", 0.0, 78.0, -40.0, r=170.0)
    b.rig("corniche_blimp", 0.0, 110.0, -20.0, r=260.0)
    b.rig("corniche_seaplane", 0.0, -1.0, -150.0)
    b.rig("corniche_safety", 0.0, 0.3, -30.0, x0=-200.0, x1=200.0)
    b.rig("corniche_dog", 0.0, TIER_Y[4], 121.0, r=9.0)
    b.rig("corniche_scooter", 0.0, TIER_Y[2] + 0.3, 72.0, x0=-300.0, x1=300.0, seed=1)
    b.rig("corniche_scooter", 0.0, TIER_Y[2] + 0.3, 78.0, x0=300.0, x1=-300.0, seed=2)
    b.rig("corniche_fireworks", 0.0, 0.0, -170.0)
    b.rig("corniche_gulls", 0.0, 28.0, -150.0, n=8, r=90.0)
    b.rig("clouds", 0.0, 150.0, 0.0, n=7, r=700.0)
    for h in halves(b):
        b.rig("corniche_crew", h.x(36.0), 0.3, -12.0, yaw=h.yaw_in, team=h.team)
        b.rig("corniche_flags", h.x(196.0), 0.3, -42.0, n=6, seed=h.sx)
        b.rig("corniche_gulls", h.x(220.0), 20.0, -160.0, n=5, r=50.0)
        b.rig("corniche_paparazzo", h.x(178.0), TIER_Y[4], 126.0, yaw=math.pi)
        b.rig("corniche_paparazzo", h.x(26.0), PROM_Y, -52.0, yaw=math.pi * 0.85 * -h.sx)
        b.rig("corniche_waiter", h.x(100.0), TIER_Y[3], 94.0, x0=h.x(92.0), x1=h.x(124.0))
        b.rig("corniche_waiter", h.x(150.0), TIER_Y[4], 117.0, x0=h.x(136.0), x1=h.x(178.0))
        b.rig("corniche_cablecar", h.x(160.0), LEDGE_Y, hz + m + 22.0,
              a_p=[h.x(160.0), LEDGE_Y + 1.0, hz + m + 22.0], b_p=[h.x(160.0), 172.0, hz + m + 132.0])
        b.rig("corniche_tyre", h.x(90.0), TIER_Y[6], 186.0, points=[b.at(*pt) for pt in [
            [h.x(90.0), TIER_Y[6] + 1.2, 186.0], [h.x(90.0), TIER_Y[5] + 1.2, 166.0],
            [h.x(120.0), TIER_Y[5] + 1.2, 156.0], [h.x(120.0), TIER_Y[4] + 1.2, 138.0],
            [h.x(144.0), TIER_Y[4] + 1.2, 116.0], [h.x(144.0), TIER_Y[3] + 1.2, 98.0],
            [h.x(114.0), TIER_Y[3] + 1.2, 94.0], [h.x(114.0), TIER_Y[2] + 1.5, 80.0],
            [h.x(60.0), TIER_Y[2] + 1.5, 76.0]]])
        b.rig("corniche_bunting", h.x(50.0), TIER_Y[2] + 9.6, 86.0, points=[b.at(*pt) for pt in [
            [h.x(20.0), TIER_Y[2] + 9.6, 86.0], [h.x(80.0), TIER_Y[2] + 9.6, 86.0],
            [h.x(140.0), TIER_Y[2] + 9.6, 86.0], [h.x(200.0), TIER_Y[2] + 9.6, 86.0],
            [h.x(262.0), TIER_Y[2] + 9.6, 86.0]]], seed=h.sx)
        b.rig("corniche_bunting", h.x(90.0), PROM_Y + 9.6, -48.0, points=[
            b.at(h.x(56.0), PROM_Y + 9.6, -48.0), b.at(h.x(160.0), PROM_Y + 9.6, -48.0)], seed=h.sx + 3)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 10, "the pit building"), (0, 18, "race control"),
                       (0, -30, "the start straight"), (0, -150, "the harbour"),
                       (0, 140, "the casino"), (0, 168, "the chapel"), (0, -62, "the carousel")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG[0], FLAG[1], "the %s hotel" % team)
        for x, z, name in ((194, 0, "Turn 1"), (105, -60, "the grandstand"), (212, -124, "the pool"),
                           (155, 56, "the hospitality pavilion"), (163, -91, "the tabac"),
                           (229, 0, "the hairpin"), (120, -160, "the yachts"),
                           (194, 46, "the climb"), (45, -25, "the footbridge")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-150.0, 70.0, -150.0, -60.0, 12.0, 10.0)
    b.camera(150.0, 56.0, 96.0, 264.0, 18.0, -10.0)
    b.camera(0.0, 96.0, -236.0, 0.0, 12.0, 40.0)
