"""Breaker's Beach -- a shipbreaking beach at a hazy sunset.

Colossal hulls driven up the sand to be cut apart, plot after plot along
the shore.  In the middle lies a supertanker's midsection, its ends cut
clean off: the teams muster in the compartments at its two cut ends, red
west and blue east, and come out onto the sand or into the hold -- a
cathedral of steel ribs open to the sky, its side decks thirty up, a gantry
across between them.  Each half runs out over the beach's terraces of
drifted sand, past stacked plate, the winch dragging a cut section up the
sand, the gas store and the foreman's hut, to the flag: on the forecastle
of a freighter's bow section beached at each end -- red's hull red, blue's
blue -- up the gangway to her stem from the yard, up from her main deck,
or out of her hold.  Behind the beach the yard: a liner's bridge block set
down whole, her funnel stood on end, a propeller on a plinth, lifeboats,
the scrap hill and the shanty town with its goats and kites.  Seaward the
flat, a creek wandering down it, a beached tug, a trawler rolled over in
the shallows, the freighters' stern sections and a half-sunk barge.  Under
it all the bilge tunnel runs from the tanker's hold to each freighter's
hold.

Layout (red to the west; mirrored about x = 0)::

    z +210 .... the yard's back fence, the town and its hills beyond ...........
    z +185   the shanty town      the bridge block, the funnel     the propeller
    z  +96   ---- the yard's edge: the winch, plate, lifeboats ---- the bow gangway
    z    0  TANKER (relay) ..... the dunes, the drag marks ..... FREIGHTER (flag at 24)
    z  -35          the gas-cylinder store            (the bow section, z -10..92)
    z  -84   the creek, the beached tug ...... the boiler ...... the freighter's stern
    z -165 .... the capsized trawler, the sandbars, the barge, the buoys, the sea ....
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import Half, carve, halves, rect, room_walls, slab

HALF = (300.0, 210.0)
SKY = {"top": "#5a4a7a", "horizon": "#ff9a62", "sun": [-0.25, 0.14, -0.96],
       "clouds": 0.5, "tint": "#ffdcc0"}
AMBIENT = "#b8a08e"
GROUND = "#7a6a4a"
FOG = 700.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
RUST = "#a85a2a"
RUST_LIGHT = "#c8783a"
RUST_DARK = "#7a3e1e"
HULL_RED = "#8a2a24"
HULL_TEAL = "#2a6a6a"
HULL_BLACK = "#2a2a2c"
STEEL = "#8a8f96"
STEEL_DARK = "#5a5f66"
SAND = "#c8b088"
SAND_DRY = "#d8c49a"
SAND_WET = "#8a7a5a"
OIL = "#2a2a3a"
CONCRETE = "#a8a49a"
SPARK = "#ffd23a"
CORR = ("#c84a3a", "#3a8ac8", "#e8b83a", "#4aa86a", "#c86ac8", "#e87a3a")

# ------------------------------------------------------------------ layout
TIERS = ((-60.0, 10.0, 1.0), (10.0, 60.0, 2.0), (60.0, 96.0, 3.0))   # the beach: z0, z1, top
YARD = (96.0, 210.0, 6.0)
SEA_Z = -110.0
HULL = (66.0, 36.0)            # the tanker: half-length (x), half-beam (z)
HOLD_Y = 3.0
DECK_Y = 30.0
ROOM_X = (52.0, 66.0)
ROOM_TOP = 13.0
TUN_Z = (-4.0, 4.0)
T_FLOOR = -15.0
DOWN = (4.0, 24.0)             # the tunnel's stair down from the hold
UP = (226.0, 250.0)            # and up into the freighter's hold
FR = (232.0, 272.0, -10.0, 70.0)
FR_DECK = 18.0
FOC_Z = 40.0                   # the forecastle, from here to the bow
FOC_Y = 24.0
HATCH = (240.0, 264.0, 0.0, 30.0)
PEAK = (250.0, 262.0, 42.0, 48.0)   # the hatch in the forecastle the forepeak's stair comes up through
FLAG = (252.0, 58.0)
PROW = ((70.0, 75.0, 233.0, 271.0), (75.0, 80.0, 236.0, 268.0), (80.0, 85.0, 240.0, 264.0),
        (85.0, 89.0, 245.0, 259.0), (89.0, 92.0, 249.0, 255.0))   # her bow, stepping in to the stem
TRAWLER_Z = -165.0
CREEK = ((78.0, 86.0, -110.0, -92.0), (82.0, 90.0, -92.0, -78.0), (86.0, 94.0, -78.0, -64.0))
BRIDGE = (70.0, 96.0, 146.0, 160.0)   # a liner's bridge block, cut off and set down in the yard
HUT = (150.0, 176.0, 104.0, 120.0)
STORE = (160.0, 186.0, -44.0, -26.0)
WALL_LOW = 4.0
WALL_GLASS = 40.0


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


def rod(b, a, c, w, colour, **kw):
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, phi, 0.0], **kw)


def _spans(lo, hi, gaps):
    out, cur = [], lo
    for a, c in sorted(gaps):
        a, c = max(lo, min(hi, a)), max(lo, min(hi, c))
        if a - cur > 1e-6:
            out.append((cur, a))
        cur = max(cur, c)
    if hi - cur > 1e-6:
        out.append((cur, hi))
    return out


def pipe_run(b, along, lo, hi, a0, a1, y):
    """One straight run of pipe rail: a top rail and a mid rail on
    stanchions, solid."""
    if hi - lo < 0.6:
        return
    for y0, y1 in ((y + 0.5, y + 0.7), (y + 1.2, y + 1.4)):
        if along == "x":
            box(b, lo, hi, y0, y1, a0, a1, "#d8c060")
        else:
            box(b, a0, a1, y0, y1, lo, hi, "#d8c060")
    n = max(1, int(round((hi - lo) / 10.0)))
    for k in range(n + 1):
        p = min(max(lo + (hi - lo) * k / n, lo + 0.5), hi - 0.5)
        if along == "x":
            box(b, p - 0.15, p + 0.15, y, y + 1.5, a0 - 0.05, a1 + 0.05, STEEL_DARK)
        else:
            box(b, a0 - 0.05, a1 + 0.05, y, y + 1.5, p - 0.15, p + 0.15, STEEL_DARK)


def rails(b, area, y, gaps=None, sides=("x-", "x+", "z-", "z+"), t=0.3):
    x0, x1, z0, z1 = area
    gaps = gaps or {}
    if "x-" in sides:
        for lo, hi in _spans(z0, z1, gaps.get("x-", ())):
            pipe_run(b, "z", lo, hi, x0, x0 + t, y)
    if "x+" in sides:
        for lo, hi in _spans(z0, z1, gaps.get("x+", ())):
            pipe_run(b, "z", lo, hi, x1 - t, x1, y)
    if "z-" in sides:
        for lo, hi in _spans(x0 + t, x1 - t, gaps.get("z-", ())):
            pipe_run(b, "x", lo, hi, z0, z0 + t, y)
    if "z+" in sides:
        for lo, hi in _spans(x0 + t, x1 - t, gaps.get("z+", ())):
            pipe_run(b, "x", lo, hi, z1 - t, z1, y)


def open_stair(b, axis, near, far, lo, hi, y_near, y_far, colour=STEEL_DARK):
    """A steel stair of open treads on two stringers."""
    drop = abs(y_far - y_near)
    steps = max(1, int(math.ceil(drop / 2.0 - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(steps):
        a, c = near + run * i, near + run * (i + 1)
        top = y_near + dy * (i + 1)
        a, c = min(a, c), max(a, c)
        if axis == "x":
            box(b, a, c, top - 0.5, top, lo, hi, colour, studs=True)
        else:
            box(b, lo, hi, top - 0.5, top, a, c, colour, studs=True)
    low, high = (near, far) if y_far > y_near else (far, near)
    ylo, yhi = min(y_near, y_far), max(y_near, y_far)
    for side in (lo - 0.25, hi + 0.25):
        if axis == "x":
            rod(b, [low, ylo - 0.4, side], [high, yhi - 0.4, side], 0.4, "#c8a83a")
        else:
            rod(b, [side, ylo - 0.4, low], [side, yhi - 0.4, high], 0.4, "#c8a83a")


def plates(b, h: Half, x, z, w, d, n, y, seed):
    """A stack of cut plate, each a little askew of the one below."""
    rng = random.Random(seed)
    for k in range(n):
        dx, dz = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
        hbox(h, x - w / 2.0 + dx, x + w / 2.0 + dx, y + k * 1.0, y + (k + 1) * 1.0, z - d / 2.0 + dz,
             z + d / 2.0 + dz, (RUST, RUST_DARK, "#9a5a32", STEEL_DARK)[(k + seed) % 4], studs=True)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the tanker's midsection", 66.0)
    b.intro = ["Breaker's Beach -- a shipbreaking beach at a hazy sunset, the hulls driven up the "
               "sand to be cut apart.",
               "Muster in the cut ends of the supertanker in the middle; the flags are on the "
               "forecastles of the freighters' bow sections beached at each end.",
               "The bilge tunnel runs under the beach from the tanker's hold up into each "
               "freighter's hold."]
    b.extra.update({"accent": "#ff8a3a", "weather": "haze"})
    holes = []
    for h in halves(b):
        holes += [h.r(DOWN[0], DOWN[1], *TUN_Z), h.r(UP[0] + 4.0, UP[1], *TUN_Z)]
        holes += [h.r(*c) for c in CREEK]
    kit.ground(b, SAND_WET, soil="#5a4a32", holes=holes, material="")
    _beach(b)
    _tanker(b)
    for h in halves(b):
        _muster(b, h)
        _tunnel(b, h)
        _freighter(b, h)
        _prow(b, h)
        _yard(b, h)
        _bridge(b, h)
        _scrap(b, h)
        _town(b, h)
        _flat(b, h)
        _dunes(b, h)
        _hut(b, h)
        _store(b, h)
    _trawler(b)
    _edge(b)
    _neighbours(b)
    _rigs(b)
    _landmarks(b)


# =================================================================== beach
def _beach(b: kit.RelayArea) -> None:
    """The beach's terraces of sand up from the flat, and the yard's
    concrete above them, cut round the hulls lying on them; ramps of
    sand between."""
    hx, m = HALF[0], b.margin
    tx, tz = HULL
    cuts = [rect(-tx, tx, -tz, tz)]
    for h in halves(b):
        cuts.append(h.r(FR[0], FR[1], FR[2], FR[3]))
        cuts += [h.r(xa, xb, za, zb) for za, zb, xa, xb in PROW]
    y = 0.0
    for k, (z0, z1, top) in enumerate(TIERS):
        for piece in carve(rect(-hx, hx, z0, z1), cuts):
            slab(b, piece, top, top, (SAND_WET, SAND, SAND_DRY)[k], studs=True)
        y = top
    yz0, yz1, ytop = YARD
    for piece in carve(rect(-hx, hx, yz0, yz1), cuts):
        slab(b, piece, ytop, ytop, CONCRETE, studs=True)
    # the yard's edge: a sheet-pile wall face, stairs up it
    stairs = ((30.0, 40.0), (126.0, 136.0), (196.0, 206.0))
    gaps = [h.xs(a, c) for h in halves(b) for a, c in stairs]
    for lo, hi in _spans(-hx, hx, gaps):
        box(b, lo, hi, TIERS[2][2], ytop, yz0 - 0.12, yz0, RUST_DARK, collide=False)
    for h in halves(b):
        for x0, x1 in stairs:
            h.flight_z(yz0 - 6.0, yz0, x0, x1, TIERS[2][2], ytop, CONCRETE, fill=TIERS[2][2])
    # wet sand and oily pools on the flat
    rng = random.Random(0xB3A)
    for h in halves(b):
        for k in range(9):
            x, z = rng.uniform(40.0, 220.0), rng.uniform(-200.0, -70.0)
            if any(c[0] - 12.0 < x < c[1] + 12.0 and c[2] - 8.0 < z < c[3] + 8.0 for c in CREEK):
                continue
            b.sphere([h.x(x), 0.03, z], [rng.uniform(10.0, 22.0), 0.1, rng.uniform(6.0, 14.0)],
                     (OIL, "#3a3a4a", "#4a4060")[k % 3], collide=False, alpha=0.85)


# ================================================================== tanker
def _tanker(b: kit.RelayArea) -> None:
    """The supertanker's midsection: its double bottom, its sides with the
    breakers' cuts through them, the ribs of the hold, the side decks thirty
    up and the gantry walkway across between them."""
    tx, tz = HULL
    holes = []
    for h in halves(b):
        holes.append(h.r(DOWN[0], DOWN[1], *TUN_Z))
    for piece in carve(rect(-tx, tx, -tz + 2.0, tz - 2.0), holes):
        slab(b, piece, HOLD_Y, HOLD_Y, "#5a4a3a", studs=True)
    gaps = [(-32.0, -16.0, ROOM_TOP), (16.0, 32.0, ROOM_TOP)]
    for sz in (-1, 1):
        at = sz * (tz - 1.0)
        kit.wall(b, "x", at, 2.0, -tx, tx, 0.0, 10.0, HULL_RED, gaps=gaps)
        kit.holed_wall(b, "x", at, 2.0, -tx, tx, 10.0, DECK_Y, HULL_BLACK,
                       holes=[(-32.0, -16.0, 10.0, ROOM_TOP), (16.0, 32.0, 10.0, ROOM_TOP),
                              (-50.0, -38.0, 16.0, 25.0), (38.0, 50.0, 16.0, 25.0)])
        # the jagged tops of the plating left standing at the cut ends
        for sx in (-1, 1):
            for xa, xb, ytop in ((54.0, 59.0, 32.0), (59.0, 63.0, 34.5), (63.0, 66.0, 31.5)):
                box(b, *sorted((sx * xa, sx * xb)), DECK_Y, ytop, *sorted((sz * tz, sz * (tz - 2.0))), HULL_BLACK)
        box(b, -tx, tx, 9.7, 10.3, *sorted((sz * tz, sz * (tz + 0.12))), "#e8e4dc", collide=False)
    # the hold's ribs: web frames up the sides, beams across under the decks
    for k in range(5):
        for sx in (-1, 1):
            x = sx * (6.0 + k * 9.0)
            for sz in (-1, 1):
                box(b, x - 0.7, x + 0.7, HOLD_Y, 28.0, *sorted((sz * (tz - 5.0), sz * (tz - 2.0))), RUST)
                rod(b, [x, HOLD_Y, sz * (tz - 8.0)], [x, HOLD_Y + 6.0, sz * (tz - 2.0)], 1.0, RUST_DARK)
            box(b, x - 0.7, x + 0.7, 26.6, 28.0, -tz + 5.0, tz - 5.0, RUST)
    # the side decks, their rails, the gantry walkway across the middle
    for sz in (-1, 1):
        z0, z1 = sorted((sz * (tz - 10.0), sz * (tz - 2.0)))
        slab(b, rect(-tx, tx, z0, z1), DECK_Y, 1.0, "#6a6a62", studs=True)
        inner = z0 if sz > 0 else z1 - 0.3
        for lo, hi in _spans(-tx, tx, [(-2.0, 2.0)]):
            pipe_run(b, "x", lo, hi, inner, inner + 0.3, DECK_Y)
        outer = z1 - 0.3 if sz > 0 else z0
        pipe_run(b, "x", -tx, tx, outer, outer + 0.3, DECK_Y)
    slab(b, rect(-2.0, 2.0, -tz + 10.0, tz - 10.0), DECK_Y, 1.0, STEEL_DARK, studs=True)
    for sz in (-1, 1):
        for k, dz in enumerate((3.5, 5.0)):
            b.cyl([0.0, DECK_Y + 0.6, sz * (tz - dz)], [1.0, 2 * tx - 2.0, 1.0], ("#6a8a6a", "#8a6a4a")[k],
                  r=[0.0, 0.0, math.pi / 2.0], collide=False)
        for x in (-30.0, 30.0):
            box(b, x - 3.0, x + 3.0, DECK_Y, DECK_Y + 2.2, *sorted((sz * (tz - 2.5), sz * (tz - 6.5))), "#c83a2a",
                studs=True)
    rng = random.Random(0x7A4)
    for sz in (-1, 1):
        for k in range(14):
            x = -tx + 6.0 + k * (2 * tx - 12.0) / 13.0
            if any(abs(abs(x) - c) < 9.0 for c in (24.0, 44.0)):
                continue
            panel(b, x, 21.0 - rng.uniform(0.0, 6.0), sz * tz, rng.uniform(1.2, 2.6), rng.uniform(5.0, 12.0),
                  "z+" if sz > 0 else "z-", (RUST, RUST_DARK, "#9a5a32")[k % 3], d=0.06)
    for sx in (-1, 1):
        for z in (-26.0, -14.0, 14.0, 26.0):
            box(b, *sorted((sx * (tx - 0.8), sx * tx)), ROOM_TOP + 1.0, DECK_Y - 1.0, z - 0.6, z + 0.6, RUST_DARK)
    for x in (-2.0, 1.7):
        pipe_run(b, "z", -tz + 10.0, tz - 10.0, x, x + 0.3, DECK_Y)
    # the stairs up to the side decks, one each side of the hold
    for h in halves(b):
        open_stair(b, "z", -tz + 10.0, tz - 10.0, *h.xs(44.0, 50.0), HOLD_Y, DECK_Y)
        # the tunnel's stairwell, railed
        for za, zb in ((TUN_Z[0] - 1.0, TUN_Z[0]), (TUN_Z[1], TUN_Z[1] + 1.0)):
            hbox(h, DOWN[0], DOWN[1], HOLD_Y, HOLD_Y + 1.6, za, zb, STEEL_DARK)
        hbox(h, DOWN[1], DOWN[1] + 1.0, HOLD_Y, HOLD_Y + 1.6, TUN_Z[0] - 1.0, TUN_Z[1] + 1.0, STEEL_DARK)
        # debris in the hold: cut sections, a gas cart
        for x, z, w, d in ((30.0, -18.0, 6.0, 4.0), (22.0, 20.0, 4.0, 8.0), (38.0, 8.0, 5.0, 3.0)):
            hbox(h, x - w / 2.0, x + w / 2.0, HOLD_Y, HOLD_Y + 3.0, z - d / 2.0, z + d / 2.0, RUST_DARK, studs=True)
    b.sphere([0.0, HOLD_Y + 0.03, 0.0], [30.0, 0.1, 18.0], OIL, collide=False, alpha=0.8)
    kit.board_letters(b, 0.0, 20.0, tz, "OCEAN PRIDE", 3.0, HULL_BLACK, "#e8e4dc", facing="z+",
                      solid=False, depth=0.12)
    kit.board_letters(b, 0.0, 20.0, -tz, "OCEAN PRIDE", 3.0, HULL_BLACK, "#e8e4dc", facing="z-",
                      solid=False, depth=0.12)


def _muster(b, h: Half) -> None:
    """A cut end of the tanker: the muster compartment in the bottom of it,
    a door out onto the sand through the cut, doors into the hold."""
    x0, x1 = ROOM_X
    tz = HULL[1]
    room_walls(b, h.r(x0, x1, -tz + 2.0, tz - 2.0), 2.0, HOLD_Y, ROOM_TOP, STEEL,
               doors={h.outward: [(-6.0, 6.0, ROOM_TOP - 2.0)], h.inward: [(-22.0, -14.0, ROOM_TOP - 2.0),
                                                                            (14.0, 22.0, ROOM_TOP - 2.0)]},
               sides=("x-", "x+"))
    hbox(h, x0, x1, ROOM_TOP, ROOM_TOP + 1.0, -tz + 2.0, tz - 2.0, "#6a6a62", studs=True)
    hbox(h, x0, x0 + 2.0, ROOM_TOP + 1.0, DECK_Y - 1.0, -tz + 2.0, tz - 2.0, STEEL)
    for i, z in enumerate((-24.0, -16.0, -8.0, 8.0, 16.0, 24.0)):
        b.muster(h.team, h.x(59.0), HOLD_Y, z, h.yaw_out)
    h.sign(x0 + 2.36, HOLD_Y + 8.0, 0.0, 8.0, 2.6, "sign_%s" % h.team, "x-")
    kit.strip_light(b, h.x(59.0), 0.0, ROOM_TOP, 60.0, "z", "#fff2d8")
    hbox(h, 56.0, 62.0, HOLD_Y, HOLD_Y + 0.06, -2.0, 2.0, h.colour, collide=False)


# ================================================================== tunnel
def _tunnel(b, h: Half) -> None:
    """The bilge tunnel: down from the tanker's hold, along its pipeline
    under the beach, up into the freighter's hold."""
    z0, z1 = TUN_Z
    f = T_FLOOR
    h.flight_x(DOWN[0], DOWN[1], z0, z1, HOLD_Y, f, STEEL_DARK, fill=f - 1.0)
    h.slab(DOWN[1], UP[0], z0, z1, f, 1.0, "#3a3a3e", studs=True)
    for za, zb in ((z0 - 1.0, z0), (z1, z1 + 1.0)):
        hbox(h, DOWN[0], UP[1], f - 1.0, -6.0, za, zb, "#4a4a50")
    h.flight_x(UP[0], UP[1], z0, z1, f, HOLD_Y, STEEL_DARK, fill=f - 1.0)
    # the pipeline along its wall, valves, lamps
    hbox(h, DOWN[1], UP[0], f + 0.5, f + 2.5, z1 - 2.2, z1, "#6a5a4a", studs=True)
    for k, x in enumerate(range(40, int(UP[0]) - 10, 30)):
        hbox(h, float(x), x + 1.2, f + 2.5, f + 3.4, z1 - 1.6, z1 - 0.6, "#c83a2a")
        kit.strip_light(b, h.x(float(x) + 10.0), 0.0, -6.0, 6.0, "x", "#ffc870")
    b.rig("breakers_drips", h.x(120.0), -6.0, 0.0, x0=h.x(30.0), x1=h.x(UP[0] - 6.0))
    # frames along it, bilge water standing on its floor
    for x in range(35, int(UP[0]) - 5, 30):
        hbox(h, x - 0.6, x + 0.6, -6.6, -6.0, z0, z1, RUST_DARK)
        hbox(h, x - 0.6, x + 0.6, f, -6.6, z0, z0 + 0.4, RUST_DARK)
        hbox(h, x - 0.6, x + 0.6, f + 2.5, -6.6, z1 - 0.4, z1, RUST_DARK)
    for k, x in enumerate((58.0, 121.0, 178.0)):
        b.cyl([h.x(x), f + 0.03, -1.0 + k], [7.0 + k, 0.06, 4.0], "#3a4a5a", collide=False, alpha=0.7)


# =============================================================== freighter
def _freighter(b, h: Half) -> None:
    """The freighter's bow section, the rest of her cut away: her hold
    open at the cut, her main deck round its hatch, the forecastle where
    the flag stands, the gangways up her side and her bow."""
    x0, x1, z0, z1 = FR
    paint = HULL_RED if h.team == "red" else "#1a4a8a"
    # the double bottom, the tunnel's stair up through it
    for piece in carve(h.r(x0 + 2.0, x1 - 2.0, z0, z1 - 2.0), [h.r(UP[0], UP[1], *TUN_Z)]):
        slab(b, piece, HOLD_Y, HOLD_Y, "#5a4a3a", studs=True)
    # her sides: plating up to the main deck, up to the forecastle forward;
    # a cut in her outward side; her stem
    for xa, xb in ((x0, x0 + 2.0), (x1 - 2.0, x1)):
        hbox(h, xa, xb, 0.0, 8.0, z0, z1, RUST_DARK)
        hbox(h, xa, xb, 8.0, FR_DECK, z0, FOC_Z, paint)
        hbox(h, xa, xb, 8.0, FOC_Y, FOC_Z, z1, paint)
    hbox(h, x0 + 2.0, x1 - 2.0, 0.0, FOC_Y, z1 - 2.0, z1, paint)
    hbox(h, x0 - 0.1, x0, 8.0, 8.6, 30.0, z1, "#e8e4dc", collide=False)
    hbox(h, x1, x1 + 0.1, 8.0, 8.6, z0, z1, "#e8e4dc", collide=False)
    # the web frames of her hold
    for z in (8.0, 16.0, 24.0, 32.0):
        for xa, xb in ((x0 + 2.0, x0 + 3.2), (x1 - 3.2, x1 - 2.0)):
            hbox(h, xa, xb, HOLD_Y, FR_DECK - 1.0, z - 0.7, z + 0.7, RUST)
    # the main deck round the cargo hatch, the coaming; the forecastle deck
    hx0, hx1, hz0, hz1 = HATCH
    for piece in carve(h.r(x0 + 2.0, x1 - 2.0, z0, FOC_Z), [h.r(hx0, hx1, hz0, hz1)]):
        slab(b, piece, FR_DECK, 1.0, "#6a6a62", studs=True)
    rails(b, h.r(hx0, hx1, hz0, hz1), FR_DECK, gaps={"z-": [h.xs(258.0, 264.0)]}, t=0.3)
    for piece in carve(h.r(x0 + 2.0, x1 - 2.0, FOC_Z, z1 - 2.0), [h.r(*PEAK)]):
        slab(b, piece, FOC_Y, 1.0, "#6a6a62", studs=True)
    hbox(h, x0 + 2.0, x1 - 2.0, FR_DECK, FOC_Y - 1.0, FOC_Z, FOC_Z + 1.0, STEEL)
    # rails round the decks' edges, gapped where the stairs come
    rails(b, h.r(x0, x1, z0, FOC_Z), FR_DECK,
          gaps={h.inward: [(22.0, 30.0)], "z-": [h.xs(x0, x1)]}, sides=(h.inward, h.outward, "z-"))
    rails(b, h.r(x0, x1, FOC_Z, z1), FOC_Y,
          gaps={"z-": [h.xs(x0, 240.0), h.xs(264.0, x1)]}, sides=("x-", "x+", "z-"))
    rails(b, h.r(*PEAK), FOC_Y, gaps={h.inward: [(PEAK[2], PEAK[3])]}, sides=(h.inward, "z-", "z+"))
    # stairs: up out of the hold through the hatch, up to the forecastle
    # both sides, up the forepeak to its hatch, the gangways
    open_stair(b, "z", hz1, hz0, *h.xs(258.0, 264.0), HOLD_Y, FR_DECK)
    for xa, xb in ((x0 + 0.4, x0 + 6.0), (x1 - 6.0, x1 - 0.4)):
        open_stair(b, "z", 26.0, FOC_Z, *h.xs(xa, xb), FR_DECK, FOC_Y)
    open_stair(b, "x", h.x(236.0), h.x(PEAK[1]), PEAK[2], PEAK[3], HOLD_Y, FOC_Y)
    open_stair(b, "z", -8.0, 30.0, *h.xs(x0 - 6.0, x0), TIERS[0][2], FR_DECK)
    open_stair(b, "z", PROW[-1][1] + 32.0, PROW[-1][1], *h.xs(PROW[-1][2], PROW[-1][3]), YARD[2], FOC_Y)
    # the forecastle's gear: the windlass, the chains, bollards; the flag
    hbox(h, 240.0, 246.0, FOC_Y, FOC_Y + 2.4, 64.0, 67.0, STEEL_DARK, studs=True)
    hbox(h, 258.0, 264.0, FOC_Y, FOC_Y + 2.4, 64.0, 67.0, STEEL_DARK, studs=True)
    for x in (236.0, 268.0):
        h.cyl(x, FOC_Y + 1.0, 50.0, 1.6, 2.0, 1.6, HULL_BLACK)
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], FOC_Y, h.colour, h.neon, base=STEEL_DARK, wide=12.0,
                       top_w=7.0)
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    kit.banner_mast(b, h.x(x1 - 5.0), FOC_Z + 3.0, FOC_Y, 24.0, h.team, h.inward)
    kit.board_letters(b, h.x(x0), 13.0, 20.0, "MARIA" if h.team == "red" else "NEREID", 2.6, paint,
                      "#e8e4dc", facing=h.inward, solid=False, depth=0.12)
    kit.strip_light(b, h.x(252.0), 34.0, FR_DECK - 1.0, 14.0, "x", "#fff2d8")
    hbox(h, 250.0, 254.0, FR_DECK, FR_DECK + 4.0, 34.0, 38.0, paint, studs=True)
    h.cyl(252.0, FR_DECK + 4.0 + 13.0, 36.0, 1.6, 26.0, 1.6, "#e8e4dc")
    h.box(252.0, FR_DECK + 22.0, 36.0, 12.0, 0.6, 0.6, "#e8e4dc", collide=False)
    for dx in (-1, 1):
        rod(b, [h.x(252.0 + dx * 1.0), FR_DECK + 5.0, 34.0], [h.x(252.0 + dx * 9.0), FR_DECK + 10.0, 14.0], 0.7,
            "#e8e4dc")
        rod(b, [h.x(252.0), FR_DECK + 26.0, 36.0], [h.x(252.0 + dx * 9.0), FR_DECK + 10.0, 14.0], 0.12, "#3a3a3a")
    # her stern section, cut off and left in the shallows
    hbox(h, x0 + 4.0, x1 - 4.0, 0.0, 6.0, -150.0, -112.0, RUST_DARK, studs=True)
    hbox(h, x0 + 4.0, x1 - 4.0, 6.0, 14.0, -150.0, -112.0, paint, studs=True)
    hbox(h, x0 + 12.0, x1 - 12.0, 14.0, 22.0, -146.0, -128.0, "#e8e4dc", studs=True)
    h.cyl(252.0, 25.0, -138.0, 4.0, 6.0, 4.0, HULL_BLACK)
    hbox(h, x0 + 11.0, x1 - 11.0, 22.0, 22.6, -147.0, -127.0, "#c8c4bc", studs=True)
    panel(b, h.x(252.0), 20.0, -128.0, 14.0, 1.6, "z+", "#2a3a4a", d=0.06)
    for xx, facing in ((x0 + 12.0, h.inward), (x1 - 12.0, h.outward)):
        panel(b, h.x(xx), 20.0, -137.0, 16.0, 1.6, facing, "#2a3a4a", d=0.06)
        for z in (-143.0, -139.0, -135.0, -131.0):
            b.cyl([h.x(xx) + (0.05 if facing == "x+" else -0.05), 17.0, z], [1.2, 0.1, 1.2], "#2a3440",
                  r=[0.0, 0.0, math.pi / 2.0], collide=False)
    h.cyl(252.0, 26.0, -134.0, 0.5, 8.0, 0.5, STEEL_DARK)
    # her rudder and her screw at her stern, her name and port across her transom
    hbox(h, 251.0, 253.0, 0.0, 9.0, -153.0, -150.0, RUST_DARK)
    b.sphere([h.x(252.0), 5.0, -150.8], [1.6, 1.6, 1.6], "#b8903a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(4):
        a = k * math.pi / 2.0 + 0.4
        b.sphere([h.x(252.0) + math.sin(a) * 2.2, 5.0 + math.cos(a) * 2.2, -151.0], [1.4, 3.6, 0.5], "#c8a050",
                 r=[0.0, 0.0, -a], collide=False)
    kit.board_letters(b, h.x(252.0), 12.2, -150.0, "MARIA" if h.team == "red" else "NEREID", 2.0, paint, "#e8e4dc",
                      facing="z-", solid=False, depth=0.12)
    kit.board_letters(b, h.x(252.0), 9.9, -150.0, "MONROVIA", 1.2, paint, "#e8e4dc", facing="z-", solid=False,
                      depth=0.12)
    for xa, xb in ((x0 + 4.0, x0 + 4.3), (x1 - 4.3, x1 - 4.0)):
        pipe_run(b, "z", -150.0, -112.0, *h.xs(xa, xb), 14.0)


def _prow(b, h: Half) -> None:
    """Her bow: the hull stepping in to her stem, the forecastle deck run
    out over it to the gangway, railed; the hawse pipes and her anchors,
    the chain from the windlasses, the bulb under her forefoot, the draft
    marks up her stem and her name on her bows."""
    paint = HULL_RED if h.team == "red" else "#1a4a8a"
    n = len(PROW)
    for k, (za, zb, xa, xb) in enumerate(PROW):
        hbox(h, xa, xb, 0.0, 8.0, za, zb, RUST_DARK)
        hbox(h, xa, xb, 8.0, FOC_Y - 1.0, za, zb, paint)
        hbox(h, xa, xb, FOC_Y - 1.0, FOC_Y, za, zb, "#6a6a62", studs=True)
        hbox(h, xa - 0.1, xa, 8.0, 8.6, za, zb, "#e8e4dc", collide=False)
        hbox(h, xb, xb + 0.1, 8.0, 8.6, za, zb, "#e8e4dc", collide=False)
        lo, hi = h.xs(xa, xb)
        pipe_run(b, "z", za, zb, lo, lo + 0.3, FOC_Y)
        pipe_run(b, "z", za, zb, hi - 0.3, hi, FOC_Y)
        if k + 1 < n:
            na, nb = PROW[k + 1][2], PROW[k + 1][3]
            for a, c in ((xa - 0.1, na - 0.1), (nb + 0.1, xb + 0.1)):
                hbox(h, a, c, 8.0, 8.6, zb, zb + 0.1, "#e8e4dc", collide=False)
            for a, c in ((xa + 0.3, na + 0.3), (nb - 0.3, xb - 0.3)):
                pipe_run(b, "x", *h.xs(a, c), zb - 0.3, zb, FOC_Y)
        else:
            hbox(h, xa - 0.1, xb + 0.1, 8.0, 8.6, zb, zb + 0.1, "#e8e4dc", collide=False)
    # the anchors in their hawse pipes, the chain across the deck to them
    za, zb, xa, xb = PROW[1]
    zc = 0.5 * (za + zb)
    for side, xf, xw in ((-1, xa, 243.0), (1, xb, 261.0)):
        xo = xf + side * 0.8
        hbox(h, *sorted((xf, xo)), 12.0, 19.4, zc - 0.4, zc + 0.4, HULL_BLACK)
        hbox(h, *sorted((xf, xo)), 19.4, 20.0, zc - 1.6, zc + 1.6, HULL_BLACK)
        for dz in (-1, 1):
            rod(b, [h.x(xf + side * 0.4), 12.2, zc], [h.x(xf + side * 0.4), 14.2, zc + dz * 2.4], 0.7, HULL_BLACK)
        b.cyl([h.x(xf + side * 0.1), 21.0, zc], [2.2, 0.2, 2.2], "#1a1a1c", r=[0.0, 0.0, math.pi / 2.0],
              collide=False)
        rod(b, [h.x(xw), FOC_Y + 0.3, 66.6], [h.x(xf - side * 1.6), FOC_Y + 0.3, zc], 0.5, "#3a3a3c")
        h.cyl(xf - side * 1.6, FOC_Y + 0.3, zc, 1.4, 0.6, 1.4, STEEL_DARK)
    # the bulb under her forefoot, the draft marks up her stem
    tip = PROW[-1]
    h.sphere(0.5 * (tip[2] + tip[3]), 4.4, tip[1] - 0.4, 7.0, 5.0, 6.0, RUST_DARK)
    for y, mark in ((9.0, "8M"), (11.4, "10M")):
        kit.board_letters(b, h.x(0.5 * (tip[2] + tip[3])), y, tip[1], mark, 1.3, paint, "#e8e4dc",
                          facing="z+", solid=False, depth=0.12)
    kit.board_letters(b, h.x(FR[1]), 15.0, 56.0, "MARIA" if h.team == "red" else "NEREID", 2.6, paint,
                      "#e8e4dc", facing=h.outward, solid=False, depth=0.12)


# ==================================================================== yard
def _yard(b, h: Half) -> None:
    """The yard: plate stacked in lines, the scrap hill, the winch and its
    cable down the sand to a cut section, floodlights."""
    y = YARD[2]
    for k, (x, z, w, d, n) in enumerate(((80.0, 112.0, 10.0, 16.0, 4), (100.0, 113.0, 8.0, 12.0, 3),
                                         (184.0, 132.0, 10.0, 14.0, 5), (216.0, 110.0, 8.0, 12.0, 2),
                                         (60.0, 140.0, 12.0, 8.0, 3))):
        plates(b, h, x, z, w, d, n, y, k)
    for k, (x, z, w, d, n) in enumerate(((100.0, 30.0, 8.0, 12.0, 3), (150.0, 66.0, 12.0, 8.0, 2),
                                         (190.0, 24.0, 8.0, 14.0, 4), (124.0, -20.0, 10.0, 6.0, 2),
                                         (206.0, 70.0, 8.0, 8.0, 3), (88.0, -44.0, 6.0, 10.0, 2))):
        tier = next(t for z0, z1, t in TIERS if z0 <= z < z1)
        plates(b, h, x, z, w, d, n, tier, 10 + k)
    kit.mound(b, h.x(126.0), 136.0, 24.0, 14.0, 4, 2.0, [RUST_DARK, RUST, "#8a4a26", RUST_LIGHT], y0=y, band=4.0)
    # the winch on its plinth, the cut section it drags up the beach
    hbox(h, 160.0, 170.0, y, y + 3.0, 98.0, 104.0, "#e8b83a", studs=True)
    h.cyl(165.0, y + 4.4, 101.0, 3.0, 2.8, 3.0, STEEL_DARK)
    hbox(h, 150.0, 172.0, TIERS[1][2], TIERS[1][2] + 6.0, 34.0, 38.0, RUST, studs=True)
    hbox(h, 150.0, 154.0, TIERS[1][2], TIERS[1][2] + 6.0, 38.0, 48.0, RUST_DARK, studs=True)
    # the crane's tower (its jib and its load turn on it)
    hbox(h, 209.0, 215.0, y, y + 40.0, 147.0, 153.0, "#e8b83a", studs=True)
    for yy in range(int(y) + 6, int(y) + 40, 8):
        rod(b, [h.x(209.0), float(yy), 146.9], [h.x(215.0), yy + 7.0, 146.9], 0.4, "#c8982a")
    hbox(h, 207.0, 217.0, y, y + 1.6, 145.0, 155.0, CONCRETE, studs=True)
    # containers stacked in the yard: cover, and a perch on top
    for k, (x, z, n) in enumerate(((44.0, 126.0, 2), (64.0, 126.0, 1), (196.0, 182.0, 2), (230.0, 120.0, 1))):
        for j in range(n):
            hbox(h, x - 7.0, x + 7.0, y + j * 6.0, y + (j + 1) * 6.0, z - 3.0, z + 3.0, CORR[(k * 2 + j) % len(CORR)],
                 studs=True)
    open_stair(b, "x", h.x(30.0), h.x(37.0), 129.4, 133.0, y, y + 6.0)
    # the beach's clutter: oil drums, gas cylinders, cable reels, scrap
    rng = random.Random(0xC1A)
    keep = [(0.0, 70.0, -40.0, 40.0), (FR[0] - 10.0, FR[1] + 2.0, FR[2] - 12.0, FR[3] + 34.0),
            (STORE[0] - 4.0, STORE[1] + 4.0, STORE[2] - 4.0, STORE[3] + 4.0), (146.0, 176.0, 28.0, 52.0),
            (24.0, 46.0, 88.0, 104.0), (120.0, 142.0, 88.0, 104.0), (190.0, 212.0, 88.0, 104.0),
            (104.0, 136.0, -110.0, -60.0), (148.0, 173.0, -22.0, 36.0), (86.0, 204.0, -18.0, -2.0)]
    keep += [(x - rx - 3.0, x + rx + 3.0, z - rz - 3.0, z + rz + 3.0) for x, z, rx, rz, t in DUNES]
    placed, spots = 0, []
    for k in range(200):
        if placed >= 30:
            break
        x, z = rng.uniform(70.0, 226.0), rng.uniform(-58.0, 92.0)
        if any(r[0] < x < r[1] and r[2] < z < r[3] for r in keep):
            continue
        if any(abs(x - px) < w2 + 4.0 and abs(z - pz) < d2 + 4.0 for px, pz, w2, d2, n in
               ((84.0, 112.0, 5.0, 8.0, 0), (100.0, 30.0, 4.0, 6.0, 0), (150.0, 66.0, 6.0, 4.0, 0),
                (190.0, 24.0, 4.0, 7.0, 0), (124.0, -20.0, 5.0, 3.0, 0), (206.0, 70.0, 4.0, 4.0, 0),
                (88.0, -44.0, 3.0, 5.0, 0))):
            continue
        if any(math.hypot(x - a, z - c) < 9.0 for a, c in spots):
            continue
        spots.append((x, z))
        placed += 1
        tier = next(t for z0, z1, t in TIERS if z0 <= z < z1)
        kind = k % 4
        if kind == 0:
            for j in range(3):
                h.cyl(x + j * 1.7, tier + 1.4, z + (j % 2) * 1.4, 1.6, 2.8, 1.6, ("#2a5a8a", "#c83a2a", "#3a6a3a")[j])
        elif kind == 1:
            h.cyl(x, tier + 1.6, z, 3.2, 3.2, 3.2, "#7a5a36")
            h.cyl(x, tier + 1.6, z, 3.6, 0.6, 3.6, "#5a4a32")
        elif kind == 2:
            hbox(h, x - 3.0, x + 3.0, tier, tier + 2.2, z - 1.5, z + 1.5, RUST_DARK, studs=True)
            hbox(h, x - 2.0, x + 1.0, tier + 2.2, tier + 3.6, z - 1.0, z + 1.0, RUST, studs=True)
        else:
            for j in range(5):
                b.sphere([h.x(x + j * 1.4), tier + 0.35, z + math.sin(j) * 1.2], [1.4, 0.7, 0.9], STEEL_DARK,
                         collide=False)
    for x, z in ((40.0, 100.0), (220.0, 160.0), (100.0, -60.0), (200.0, -58.0)):
        tier = YARD[2] if z >= YARD[0] else next(t for z0, z1, t in TIERS if z0 <= z < z1)
        kit.floodlight(b, h.x(x), z, tier, 18.0, "#ffe8b8")


def _bridge(b, h: Half) -> None:
    """A liner's bridge block, cut off her and set down in the yard: two
    decks of cabins in rows of portholes, the wheelhouse on top with its
    windows all round and its radar, a stair up the front to the bridge
    deck -- a lookout over the yard."""
    x0, x1, z0, z1 = BRIDGE
    y = YARD[2]
    top = y + 12.0
    hbox(h, x0, x1, y, y + 6.0, z0, z1, "#e8e4dc", studs=True)
    hbox(h, x0, x1, y + 6.0, top, z0, z1, "#f2efe6", studs=True)
    hbox(h, x0 - 0.1, x1 + 0.1, y + 5.8, y + 6.2, z0 - 0.1, z1 + 0.1, "#8a6a4a", collide=False)
    # portholes, deck by deck, all round
    for yy in (y + 3.0, y + 9.0):
        for x in range(int(x0) + 3, int(x1) - 1, 4):
            for z, rx in ((z0 - 0.05, -math.pi / 2.0), (z1 + 0.05, math.pi / 2.0)):
                if z < z0 and 84.0 <= x <= 104.0 and yy > y + 6.0:
                    continue
                b.cyl([h.x(float(x)), yy, z], [1.4, 0.1, 1.4], "#2a3440", r=[rx, 0.0, 0.0], collide=False)
        for z in range(int(z0) + 3, int(z1) - 1, 4):
            for x in (x0, x1):
                b.cyl([h.x(x) + (0.05 if h.x(x) > h.x((x0 + x1) / 2.0) else -0.05), yy, float(z)],
                      [1.4, 0.1, 1.4], "#2a3440", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    # the bridge deck, railed, the stair up the front to it
    rails(b, h.r(x0, x1, z0, z1), top, gaps={"z-": [h.xs(84.0, 88.0)]})
    open_stair(b, "x", h.x(104.0), h.x(84.0), z0 - 5.0, z0, y, top)
    # the wheelhouse: its windows all round, its roof, the radar mast
    wx0, wx1, wz0, wz1 = 76.0, 90.0, 150.0, 158.0
    hbox(h, wx0, wx1, top, top + 6.0, wz0, wz1, "#f2efe6", studs=True)
    for facing, (px, pz, w) in (("z-", ((wx0 + wx1) / 2.0, wz0, wx1 - wx0 - 1.0)),
                                ("z+", ((wx0 + wx1) / 2.0, wz1, wx1 - wx0 - 1.0))):
        panel(b, h.x(px), top + 3.8, pz, w, 2.0, facing, "#2a3a4a", d=0.06)
    for xx in (wx0, wx1):
        facing = h.outward if xx == wx1 else h.inward
        panel(b, h.x(xx), top + 3.8, (wz0 + wz1) / 2.0, wz1 - wz0 - 1.0, 2.0, facing, "#2a3a4a", d=0.06)
    hbox(h, wx0 - 1.0, wx1 + 1.0, top + 6.0, top + 6.6, wz0 - 1.0, wz1 + 1.0, "#c8c4bc", studs=True)
    h.cyl(84.0, top + 8.6, 154.0, 0.6, 4.0, 0.6, STEEL_DARK)
    b.rig("breakers_radar", h.x(84.0), top + 10.6, 154.0, seed=h.sx)
    # her name, and her lifeboat hung at her side
    kit.board_letters(b, h.x((x0 + x1) / 2.0), y + 11.0, z1, "SPLENDIDA", 1.6, "#f2efe6", "#1a3a6a", facing="z+",
                      solid=False, depth=0.12)
    xo = x0 - 2.4
    b.add("capsule", [h.x(xo), y + 9.0, (z0 + z1) / 2.0], [2.4, 10.0, 3.2], "#e8702a",
          r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for z in ((z0 + z1) / 2.0 - 3.5, (z0 + z1) / 2.0 + 3.5):
        hbox(h, x0 - 3.0, x0, y + 11.0, y + 11.6, z - 0.3, z + 0.3, STEEL_DARK)
        rod(b, [h.x(x0 - 2.6), y + 11.0, z], [h.x(x0 - 2.4), y + 10.0, z], 0.12, "#3a3a3a")


def _scrap(b, h: Half) -> None:
    """What the yard has taken off the ships: a funnel stood on end, a
    propeller up on a plinth, pipe stacked in a pyramid, lifeboats on
    chocks, heaps of scrap."""
    y = YARD[2]
    # the funnel, in her company's colours
    h.cyl(112.0, y + 8.8, 160.0, 10.0, 14.4, 10.0, "#c83a2a")
    h.cyl(112.0, y + 18.0, 160.0, 10.0, 4.0, 10.0, HULL_BLACK)
    h.cyl(112.0, y + 10.0, 160.0, 10.2, 2.4, 10.2, "#e8b83a", collide=False)
    h.cyl(112.0, y + 0.8, 160.0, 11.0, 1.6, 11.0, RUST_DARK)
    # the propeller up on its plinth
    hbox(h, 184.0, 196.0, y, y + 2.0, 154.0, 162.0, CONCRETE, studs=True)
    hbox(h, 189.0, 191.0, y + 2.0, y + 12.0, 157.0, 159.0, STEEL_DARK)
    hub = [h.x(190.0), y + 14.0, 158.0]
    b.cyl(hub, [4.4, 3.0, 4.4], "#b8903a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.cone([hub[0], hub[1], 160.0], [3.0, 2.4, 3.0], "#b8903a", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(4):
        a = k * math.pi / 2.0 + 0.5
        b.sphere([hub[0] - math.sin(a) * 6.0, hub[1] + math.cos(a) * 6.0, 158.0], [3.8, 10.0, 0.9], "#c8a050",
                 r=[0.0, 0.25, a], collide=False)
    # pipe stacked in a pyramid
    hbox(h, 44.5, 59.5, y, y + 4.0, 105.6, 110.4, "#3a3430")
    for row, n in enumerate((3, 2, 1)):
        for j in range(n):
            z = 108.0 + (j - (n - 1) / 2.0) * 2.4
            b.cyl([h.x(52.0), y + 1.2 + row * 2.08, z], [2.4, 16.0, 2.4],
                  ("#6a7a6a", "#7a6a5a", "#5a6a7a")[(row + j) % 3], r=[0.0, 0.0, math.pi / 2.0], collide=False)
    # lifeboats on chocks
    for k, (x, z) in enumerate(((114.0, 111.0), (114.0, 116.4))):
        for dx in (-3.5, 3.5):
            hbox(h, x + dx - 0.8, x + dx + 0.8, y, y + 1.2, z - 1.4, z + 1.4, "#6a5a4a")
        hbox(h, x - 4.6, x + 4.6, y + 1.2, y + 2.4, z - 1.2, z + 1.2, "#c85a20")
        b.add("capsule", [h.x(x), y + 2.6, z], [2.4, 12.0, 3.2], "#e8702a", r=[0.0, 0.0, math.pi / 2.0],
              collide=False)
        b.add("capsule", [h.x(x), y + 3.6, z], [1.6, 8.0, 2.4], "#f2efe6", r=[0.0, 0.0, math.pi / 2.0],
              collide=False)
    # heaps of scrap
    for k, (x, z, rx, rz) in enumerate(((200.0, 122.0, 7.0, 5.0), (150.0, 158.0, 8.0, 5.0))):
        top = kit.mound(b, h.x(x), z, rx, rz, 3, 1.2, [RUST_DARK, RUST, "#8a4a26"], y0=y, band=2.0, shrink=0.5)
        rng = random.Random(0x5C + k)
        for j in range(5):
            px, pz = x + rng.uniform(-rx * 0.4, rx * 0.4), z + rng.uniform(-rz * 0.3, rz * 0.3)
            b.box([h.x(px), top + 0.3, pz], [rng.uniform(2.0, 4.0), 0.4, rng.uniform(1.4, 3.0)],
                  (RUST_LIGHT, STEEL_DARK, RUST)[j % 3], r=[rng.uniform(-0.5, 0.5), rng.uniform(0.0, 3.0), 0.3],
                  collide=False)


DUNES = ((110.0, -36.0, 14.0, 7.0, 0), (205.0, -32.0, 12.0, 7.0, 0), (82.0, 36.0, 10.0, 6.0, 1),
         (120.0, 40.0, 12.0, 7.0, 1), (200.0, 40.0, 10.0, 6.0, 1), (100.0, 78.0, 12.0, 6.0, 2),
         (170.0, 80.0, 12.0, 6.0, 2))
RUTS = ((150.0, 153.0), (168.0, 171.0))   # the drag marks down the sand from the winch's section
SANDBARS = ((70.0, -160.0, 22.0, 8.0), (210.0, -192.0, 20.0, 7.0))


def _dunes(b, h: Half) -> None:
    """Nothing on the beach is flat: drifts of sand on its terraces, the
    drag marks of the sections hauled up it, a creek wandering down the
    flat, sandbars out in the shallows, plate half buried, a boiler."""
    tones = ((SAND, SAND, SAND_DRY), (SAND_DRY, SAND_DRY, "#e2d0a8"), ("#e2d0a8", "#e2d0a8", "#ecdcb6"))
    for x, z, rx, rz, t in DUNES:
        kit.mound(b, h.x(x), z, rx, rz, 3, 1.0, list(tones[t]), y0=TIERS[t][2], band=3.0, shrink=0.5)
    for xa, xc in RUTS:
        for z0, z1, top in TIERS[:2]:
            lo, hi = max(z0, -20.0), min(z1, 34.0)
            if hi > lo:
                hbox(h, xa, xc, top, top + 0.06, lo, hi, "#7a6a4a", collide=False)
    for c in CREEK:
        kit.channel(b, h.r(*c), 1.2, "#6a5a3e")
        kit.water_sheet(b, h.r(*c), -0.4, "#5a7a8a", alpha=0.6)
    for x, z, rx, rz in SANDBARS:
        kit.mound(b, h.x(x), z, rx, rz, 2, 0.6, [SAND_WET, SAND], y0=0.0, band=3.0, shrink=0.5)
    # plate half buried in the flat, a boiler rolled off a barge
    for k, (x, z, yaw) in enumerate(((60.0, -126.0, 0.4), (150.0, -120.0, -0.3), (230.0, -84.0, 0.9),
                                     (200.0, -140.0, 0.2))):
        hbox(h, x - 3.0, x + 3.0, 0.0, 0.5, z - 2.0, z + 2.0, RUST_DARK, studs=True)
        b.box([h.x(x + 1.0), 1.4, z + 1.2], [7.0, 0.5, 4.0], (RUST, "#9a5a32")[k % 2],
              r=[0.35, yaw * h.sx, 0.0], collide=False)
    hbox(h, 175.0, 185.0, 0.0, 5.0, -92.5, -87.5, "#4a3a2e")
    b.cyl([h.x(180.0), 3.0, -90.0], [6.0, 12.0, 6.0], "#6a4a3a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([h.x(186.2), 3.0, -90.0], [4.0, 0.4, 4.0], "#3a2a22", r=[0.0, 0.0, math.pi / 2.0], collide=False)


def _neighbours(b: kit.RelayArea) -> None:
    """The next plots along the beach: more ships run up the sand to be
    broken, bows in and sterns in the sea, some half gone to their ribs;
    a crane between."""
    rng = random.Random(0xB0A7)
    hx, m = HALF[0], b.margin
    paints = ("#8a2a24", "#2a2a2c", "#1a4a8a", "#2a6a4a", "#d8d4cc", "#5a3a5a")
    for side in (-1, 1):
        x = hx + m + 46.0
        for k in range(5):
            w = rng.uniform(30.0, 46.0)
            cx = side * (x + w / 2.0)
            x += w + rng.uniform(30.0, 64.0)
            bow = rng.uniform(-30.0, 70.0)
            broken = k % 2 == 1
            L = rng.uniform(150.0, 230.0) * (0.45 if broken else 1.0)
            z0, z1 = bow - L, bow
            hgt = rng.uniform(28.0, 42.0)
            c = paints[(k * 2 + (side > 0)) % len(paints)]
            box(b, cx - w / 2.0, cx + w / 2.0, -1.0, 8.0, z0, z1 - 12.0, RUST_DARK, collide=False)
            box(b, cx - w / 2.0, cx + w / 2.0, 8.0, hgt, z0, z1 - 12.0, c, collide=False)
            box(b, cx - w * 0.38, cx + w * 0.38, -1.0, hgt + 3.0, z1 - 12.0, z1 - 5.0, c, collide=False)
            box(b, cx - w * 0.2, cx + w * 0.2, -1.0, hgt + 3.0, z1 - 5.0, z1, c, collide=False)
            if broken:
                for j in range(4):
                    zz = z0 + 2.0 + j * 7.0
                    box(b, cx - w / 2.0 + 1.0, cx + w / 2.0 - 1.0, hgt, hgt + 1.4, zz, zz + 1.4, RUST, collide=False)
                    for sx in (-1, 1):
                        xx = cx + sx * (w / 2.0 - 2.0)
                        box(b, xx - 0.6, xx + 0.6, hgt + 1.4, hgt + 8.0 - j * 2.0, zz + 0.1, zz + 1.3, RUST,
                            collide=False)
            else:
                hh = rng.uniform(12.0, 20.0)
                box(b, cx - w * 0.4, cx + w * 0.4, hgt, hgt + hh, z0 + 6.0, z0 + 26.0, "#e8e4dc", collide=False)
                box(b, cx - w * 0.4 - 0.2, cx + w * 0.4 + 0.2, hgt + hh - 3.0, hgt + hh - 1.6, z0 + 5.8, z0 + 26.2,
                    "#2a3440", collide=False)
                b.cyl([cx, hgt + hh + 6.0, z0 + 14.0], [6.0, 12.0, 6.0], ("#c83a2a", "#e8b83a", "#2a2a2c")[k % 3],
                      collide=False)
        # a yard crane between the plots
        cx = side * (hx + m + 30.0 + rng.uniform(0.0, 120.0))
        box(b, cx - 3.0, cx + 3.0, 0.0, 44.0, 90.0, 96.0, "#e8b83a", collide=False)
        box(b, *sorted((cx - side * 30.0, cx + side * 10.0)), 44.0, 47.0, 91.5, 94.5, "#e8b83a", collide=False)


# ==================================================================== town
def _town(b, h: Half) -> None:
    """The workers' shanty town at the back of the yard: corrugated huts
    in rows, an alley between, a roof or two to climb onto."""
    y = YARD[2]
    rng = random.Random(0x5A7)
    for k, x in enumerate(range(44, 230, 22)):
        for row, (z0, z1) in enumerate(((168.0, 180.0), (190.0, 204.0))):
            if rng.random() < 0.2:
                continue
            w = rng.uniform(12.0, 16.0)
            hgt = rng.uniform(6.0, 9.0) + (4.0 if (k + row) % 4 == 0 else 0.0)
            c = CORR[(k * 2 + row) % len(CORR)]
            hbox(h, x, x + w, y, y + hgt, z0, z1, c, studs=True)
            hbox(h, x - 0.6, x + w + 0.6, y + hgt, y + hgt + 0.5, z0 - 0.6, z1 + 0.6, STEEL, studs=True)
            facing = "z-" if row == 0 else "z+"
            zf = z0 if row == 0 else z1
            panel(b, h.x(x + w * 0.35), y + 2.6, zf, 3.0, 5.2, facing, "#4a3a2a")
            panel(b, h.x(x + w * 0.72), y + 4.2, zf, 2.6, 2.0, facing, "#ffd890")


# ==================================================================== flat
def _flat(b, h: Half) -> None:
    """The tidal flat: the beached tug, the half-sunk barge, the anchor and
    its chain, posts of an old jetty; the shallows over it all seaward."""
    # the tug, high and dry, her wheelhouse up a ladder
    hbox(h, 112.0, 128.0, 0.0, 6.0, -100.0, -70.0, "#2a5a6a", studs=True)
    hbox(h, 114.0, 126.0, 0.0, 6.0, -70.0, -66.0, "#2a5a6a", studs=True)
    hbox(h, 117.0, 123.0, 0.0, 6.0, -66.0, -63.0, "#2a5a6a", studs=True)
    hbox(h, 114.0, 126.0, 6.0, 6.4, -98.0, -72.0, "#8a7a5a", studs=True)
    hbox(h, 115.0, 125.0, 6.4, 12.0, -90.0, -80.0, "#e8e4dc", studs=True)
    hbox(h, 114.5, 125.5, 12.0, 12.4, -90.5, -79.5, "#c8c4bc", studs=True)
    panel(b, h.x(120.0), 10.2, -80.0, 8.0, 1.6, "z+", "#2a3a4a", d=0.06)
    panel(b, h.x(120.0), 10.2, -90.0, 8.0, 1.6, "z-", "#2a3a4a", d=0.06)
    h.cyl(120.0, 15.4, -84.0, 0.5, 6.0, 0.5, STEEL_DARK)
    h.cyl(120.0, 10.2, -94.0, 3.2, 7.6, 3.2, "#c84a3a")
    h.cyl(120.0, 14.6, -94.0, 3.2, 1.2, 3.2, HULL_BLACK)
    open_stair(b, "z", -108.0, -100.0, *h.xs(117.0, 123.0), 0.0, 6.0)
    pipe_run(b, "z", -100.0, -70.0, *h.xs(112.0, 112.3), 6.0)
    pipe_run(b, "z", -100.0, -70.0, *h.xs(127.7, 128.0), 6.0)
    for a, c in ((112.3, 117.0), (123.0, 127.7)):
        pipe_run(b, "x", *h.xs(a, c), -100.0, -99.7, 6.0)
    for z in (-96.0, -88.0, -80.0, -74.0):
        for x in (111.6, 128.4):
            b.cyl([h.x(x), 3.4, z], [2.2, 0.8, 2.2], "#1a1a1c", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    # buoys out in the shallows
    for k, (x, z) in enumerate(((90.0, -196.0), (170.0, -201.0), (250.0, -194.0))):
        h.sphere(x, 1.2, z, 2.6, 2.6, 2.6, ("#c83a2a", "#e8b83a", "#2a8a4a")[k])
        h.cone(x, 3.0, z, 1.0, 1.2, 1.0, ("#c83a2a", "#e8b83a", "#2a8a4a")[k])
    # the barge in the shallows, the anchor, the jetty's stumps
    hbox(h, 140.0, 186.0, 0.0, 3.0, -176.0, -150.0, RUST_DARK, studs=True)
    hbox(h, 140.0, 142.0, 3.0, 5.0, -176.0, -150.0, RUST)
    hbox(h, 184.0, 186.0, 3.0, 5.0, -176.0, -150.0, RUST)
    hbox(h, 56.0, 60.0, 0.0, 1.6, -94.0, -80.0, STEEL_DARK, studs=True)
    hbox(h, 50.0, 66.0, 0.0, 1.0, -96.0, -92.0, STEEL_DARK, studs=True)
    for k in range(8):
        b.sphere([h.x(62.0 + k * 2.2), 0.3, -78.0 + k * 1.6], [1.6, 0.6, 1.0], STEEL_DARK, collide=False)
    for z in range(-200, -120, 12):
        h.cyl(36.0, 2.0, float(z), 1.4, 4.0, 1.4, "#5a4a32")
    kit.water_sheet(b, h.r(0.0, HALF[0], -HALF[1], SEA_Z), 0.7, "#5a7a8a", alpha=0.55)


# ================================================================ outposts
def _hut(b, h: Half) -> None:
    """The foreman's hut on the yard: a portacabin, its steps -- an outpost."""
    x0, x1, z0, z1 = HUT
    y = YARD[2]
    room_walls(b, h.r(x0, x1, z0, z1), 1.0, y, y + 8.0, "#e8e4dc",
               doors={h.inward: [(108.0, 116.0, y + 6.5)], "z-": [(*h.xs(156.0, 164.0), y + 6.5)]})
    hbox(h, x0 - 0.6, x1 + 0.6, y + 8.0, y + 8.6, z0 - 0.6, z1 + 0.6, STEEL, studs=True)
    for x in (157.0, 169.0):
        b.outpost(h.team, h.x(x), y, 112.0, h.yaw_in)
    panel(b, h.x((x0 + x1) / 2.0), y + 7.0, z0, 12.0, 1.4, "z-", "#e8b83a",
          decal=kit.sign_decal("FOREMAN", "#e8b83a", "#2a2a2c", 8.6))
    hbox(h, x1 - 5.0, x1 - 1.0, y, y + 2.6, z1 - 3.0, z1 - 1.0, "#6a5a4a", studs=True)


def _store(b, h: Half) -> None:
    """The gas-cylinder store on the beach: a cage of a shed, racks of
    cylinders along its back -- the other outpost."""
    x0, x1, z0, z1 = STORE
    y = TIERS[0][2]
    room_walls(b, h.r(x0, x1, z0, z1), 1.0, y, y + 7.0, "#9aa0a8",
               doors={"z+": [(*h.xs(164.0, 182.0), y + 6.0)], h.inward: [(-40.0, -30.0, y + 6.0)]})
    hbox(h, x0 - 0.6, x1 + 0.6, y + 7.0, y + 7.6, z0 - 0.6, z1 + 0.6, "#c8783a", studs=True)
    for k in range(7):
        h.cyl(164.0 + k * 3.0, y + 2.4, z0 + 2.2, 1.6, 4.8, 1.6, ("#e8b83a", "#c83a2a", "#3a8a5a")[k % 3])
    for x in (167.0, 179.0):
        b.outpost(h.team, h.x(x), y, -34.0, h.yaw_in)
    panel(b, h.x((x0 + x1) / 2.0), y + 6.4, z1, 12.0, 1.2, "z+", "#c83a2a",
          decal=kit.sign_decal("GAS - NO SMOKING", "#c83a2a", "#f2f2f2", 10.0))


def _trawler(b: kit.RelayArea) -> None:
    """A trawler rolled over in the shallows between the two halves, her
    keel to the sky: a whaleback of red bottom paint to climb, a lookout
    over the flat; her screw in the air, weed and barnacles at her
    waterline."""
    cz = TRAWLER_Z
    for x, y0, y1, dz, c in ((26.0, 0.0, 2.0, 8.0, HULL_BLACK), (24.0, 2.0, 4.0, 7.0, "#8a2a24"),
                             (21.0, 4.0, 6.0, 5.0, "#9a3a2a"), (19.0, 6.0, 7.0, 1.0, RUST_DARK)):
        box(b, -x, x, y0, y1, cz - dz, cz + dz, c, studs=True)
    for sx in (-1, 1):
        box(b, *sorted((sx * 26.0, sx * 30.0)), 0.0, 3.0, cz - 3.0, cz + 3.0, HULL_BLACK, studs=True)
        box(b, *sorted((sx * 24.0, sx * 26.0)), 2.0, 3.0, cz - 5.0, cz + 5.0, "#8a2a24", studs=True)
    box(b, -26.1, 26.1, 1.2, 1.6, cz - 8.1, cz + 8.1, "#e8e4dc", collide=False)
    # her screw and its shaft, up in the air at her stern
    b.cyl([-24.5, 5.5, cz], [1.0, 7.0, 1.0], STEEL_DARK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.sphere([-28.4, 5.5, cz], [1.4, 1.4, 1.4], "#b8903a", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for k in range(3):
        a = k * 2.0 * math.pi / 3.0
        b.sphere([-28.4, 5.5 + math.cos(a) * 1.8, cz + math.sin(a) * 1.8], [0.5, 3.2, 1.4], "#b8903a",
                 r=[a, 0.0, 0.3], collide=False)
    # weed and barnacles along her waterline
    rng = random.Random(0x7A3)
    for k in range(18):
        sx = -1 if k % 2 else 1
        x = sx * rng.uniform(2.0, 24.0)
        z = cz + (8.0 if (k // 2) % 2 else -8.0) * (1 if k % 3 else -1)
        b.sphere([x, 1.0, z], [rng.uniform(1.0, 2.2), 0.8, 0.6], ("#3a6a3a", "#4a7a3a", "#c8c0a8")[k % 3],
                 collide=False)


# ==================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """A fence round the yard and the beach, a breakwater along the sea,
    glass above; the sea out to the sunset, ships waiting off the beach,
    the town and its hills behind."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, WALL_LOW, "#6a6a62")
    box(b, -hx, hx, YARD[2], YARD[2] + 6.0, hz - 4.0, hz, "#8a8a82", studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m)))
        box(b, lo, hi, WALL_LOW, WALL_GLASS, -hz - m, hz + m, "#cfe8ff", alpha=0.06, material="glass")
    box(b, -hx, hx, WALL_LOW, WALL_GLASS, -hz - m, -hz, "#cfe8ff", alpha=0.06, material="glass")
    box(b, -hx, hx, WALL_LOW, WALL_GLASS, hz, hz + m, "#cfe8ff", alpha=0.06, material="glass")
    far = 1200.0
    box(b, -far, far, -0.6, -0.2, -BAND, -hz - m, "#5a6a7a", collide=False, material="glass", alpha=0.9)
    for lo, hi, z0, z1 in ((-far, far, hz + m, BAND), (-far, -hx - m, -hz - m, hz + m),
                           (hx + m, far, -hz - m, hz + m)):
        box(b, lo, hi, -0.5, 0.0, z0, z1, "#6a5a42", collide=False)
    rng = random.Random(0xB4E)
    for k in range(9):
        x = (k - 4) * 150.0 + rng.uniform(-30.0, 30.0)
        z = -hz - m - rng.uniform(160.0, 420.0)
        L, w, hgt = rng.uniform(60.0, 120.0), rng.uniform(12.0, 18.0), rng.uniform(14.0, 26.0)
        box(b, x - L / 2.0, x + L / 2.0, 0.0, hgt, z - w / 2.0, z + w / 2.0, "#3a3438", collide=False)
        box(b, x + L * 0.2, x + L * 0.38, hgt, hgt + 10.0, z - w * 0.3, z + w * 0.3, "#4a4448", collide=False)
    # the breakers' town behind the yard, its minarets and water tower; the hills
    walls = ("#d8c8a8", "#c8b08a", "#e0d4bc", "#b8c8c0", "#d8b8a8", "#c8c0a0")
    roofs = ("#8a4a32", "#6a6a6a", "#7a5a3a", "#5a6a7a")
    for row in range(3):
        for k in range(16):
            x = (k - 7.5) * 72.0 + rng.uniform(-14.0, 14.0)
            z = hz + m + 34.0 + row * 58.0 + rng.uniform(-8.0, 8.0)
            w, d = rng.uniform(18.0, 34.0), rng.uniform(14.0, 24.0)
            hgt = rng.uniform(8.0, 18.0) + row * 4.0
            box(b, x - w / 2.0, x + w / 2.0, 0.0, hgt, z - d / 2.0, z + d / 2.0, walls[(k + row) % len(walls)],
                collide=False)
            box(b, x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, hgt, hgt + 1.4, z - d / 2.0 - 1.0, z + d / 2.0 + 1.0,
                roofs[(k * 3 + row) % len(roofs)], collide=False)
            box(b, x - w * 0.3, x + w * 0.3, hgt * 0.45, hgt * 0.45 + 2.0, z - d / 2.0 - 0.1, z - d / 2.0, "#3a3440",
                collide=False)
    for x in (-210.0, 270.0):
        b.cyl([x, 30.0, 440.0], [7.0, 60.0, 7.0], "#e8e4dc", collide=False)
        b.cyl([x, 52.0, 440.0], [9.0, 2.0, 9.0], "#c8c0a8", collide=False)
        b.cone([x, 66.0, 440.0], [7.0, 12.0, 7.0], "#4a8a6a", collide=False)
    for dx, dz in ((-6.0, -6.0), (6.0, -6.0), (-6.0, 6.0), (6.0, 6.0)):
        box(b, 60.0 + dx - 0.8, 60.0 + dx + 0.8, 0.0, 34.0, 440.0 + dz - 0.8, 440.0 + dz + 0.8, "#6a6a6a",
            collide=False)
    b.cyl([60.0, 42.0, 440.0], [20.0, 16.0, 20.0], "#8ab0c8", collide=False)
    for k in range(6):
        b.sphere([(k - 2.5) * 260.0 + rng.uniform(-40.0, 40.0), 0.0, 600.0 + rng.uniform(-20.0, 20.0)],
                 [420.0, 140.0 + rng.uniform(0.0, 80.0), 300.0], ("#7a6a52", "#6a5a46", "#5a5a42")[k % 3],
                 collide=False)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    b.rig("breakers_sun", 0.0, 60.0, -720.0, r=150.0)
    b.rig("breakers_waves", 0.0, 0.7, SEA_Z, hx=HALF[0])
    b.rig("breakers_gantry", 0.0, DECK_Y, 0.0, hz=HULL[1] - 6.0, hx=HULL[0] - 14.0)
    b.rig("breakers_horn", 0.0, 24.0, 0.0)
    b.rig("breakers_gulls", 0.0, 40.0, -40.0, r=180.0, n=10)
    b.rig("breakers_dog", 0.0, TIERS[0][2], -54.0, x0=-180.0, x1=180.0)
    b.rig("breakers_ship", 0.0, 0.0, -520.0, reach=700.0, period=900.0)
    b.rig("breakers_duck", 130.0, 0.7, -135.0)
    b.rig("breakers_bottle", -64.0, 0.0, -104.0)
    for h in halves(b):
        # the cutters kneel where they work (the rig is at their knees, the
        # flame ``work`` up and two ahead): on the hold floor at the cut
        # section's face, on the yard at the standing plate's face, on the
        # beached block's deck
        b.rig("breakers_torch", h.x(34.8), HOLD_Y, -18.0, yaw=h.yaw_in, work=1.4)
        b.rig("breakers_torch", h.x(160.0), TIERS[1][2], 39.6, yaw=math.pi, work=1.6)
        b.rig("breakers_torch", h.x(241.0), 14.0, -116.0, yaw=0.0, work=0.1)
        b.rig("breakers_winch", h.x(165.0), YARD[2] + 4.4, 101.0, b_p=[h.x(161.0), TIERS[1][2] + 3.0, 38.0])
        b.rig("breakers_crane", h.x(212.0), YARD[2], 150.0, yaw=h.yaw_out, seed=h.sx)
        b.rig("breakers_workers", h.x(105.0), YARD[2], 100.0, x0=h.x(60.0), x1=h.x(150.0), n=4, seed=h.sx, dz=4.0)
        b.rig("breakers_workers", h.x(160.0), TIERS[0][2], -10.0, x0=h.x(90.0), x1=h.x(200.0), n=3, seed=h.sx * 2,
              dz=8.0)
        b.rig("breakers_kites", h.x(130.0), YARD[2] + 10.0, 186.0, n=3, r=60.0, seed=h.sx + 2)
        b.rig("breakers_goats", h.x(130.0), YARD[2], 185.0, x0=h.x(50.0), x1=h.x(220.0), n=2, seed=h.sx + 5)
        b.rig("breakers_smoke", h.x(126.0), YARD[2] + 8.0, 136.0, n=8)
        b.rig("breakers_smoke", h.x(120.0), 15.2, -94.0, n=5)
        b.rig("breakers_dozer", h.x(140.0), YARD[2], 140.0, x0=h.x(96.0), x1=h.x(110.0))
        b.rig("breakers_laundry", h.x(120.0), YARD[2], 185.0, x0=h.x(60.0), x1=h.x(200.0))
        b.rig("breakers_bunting", h.x(130.0), YARD[2] + 12.0, 185.0, x0=h.x(50.0), x1=h.x(220.0))
        b.rig("breakers_sparks", h.x(252.0), FR_DECK + 2.0, 10.0)
    b.rig("breakers_figurehead", -252.0, FOC_Y - 7.0, PROW[-1][1] + 0.4)
    # (knelt on the upturned trawler's bottom, cutting at its keel)
    b.rig("breakers_torch", 8.0, 6.0, TRAWLER_Z + 3.4, yaw=math.pi, work=0.6)
    b.rig("breakers_beacons", 0.0, DECK_Y, 0.0, hx=HULL[0], hz=HULL[1])
    for h in halves(b):
        b.rig("breakers_cutter", h.x(186.0), TIERS[1][2], 52.0, yaw=h.yaw_in, seed=h.sx)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the tanker"), (0, 30, "the side decks"), (0, -100, "the flat")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG[0], FLAG[1], "the %s freighter's forecastle" % team)
        for x, z, name in ((126, 136, "the scrap hill"), (163, 112, "the foreman's hut"),
                           (173, -35, "the gas store"), (120, -85, "the tug"), (130, 186, "the shanty town"),
                           (252, -130, "the stern section"), (163, -163, "the barge"), (78, 153, "the bridge block"),
                           (190, 158, "the propeller")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-100.0, 30.0, -80.0, -250.0, 20.0, 40.0)
    b.camera(-40.0, 40.0, 60.0, 0.0, 16.0, 0.0)
    b.camera(0.0, 26.0, -170.0, 0.0, 14.0, 0.0)
