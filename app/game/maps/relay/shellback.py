"""Shellback -- a fishing town on the back of a sea turtle, out at sea.

The turtle is the size of a mountain, and it is swimming.  Its shell is the
map: a dome of scutes stepping up in terraces to the keel along the middle,
the town spread over it in whitewash and coral, and round the edge the
marginal scutes rise in a lip with the open ocean beyond.  Its head comes up
out of the sea past the north rim -- bigger than a house, turning, blinking,
looking at whoever is carrying a flag -- its flippers sweep past either
side, and the sea streams by.  Both teams muster in the Lantern Temple on
the summit; red holds the west flank, blue the east.

Layout (red to the west; mirrored about x = 0)::

    z +205 ................ the north lip, the PROW lookout, the HEAD beyond ........
    z +150      NET LOFT (outpost)       terraces of the costal scutes        ...
    z  +90  HARBOUR HALL (flag) -- the trough -- huts -- ... the keel ridge ...
    z    0  RIM WALK  BARNACLE CHAPEL (outpost)   ... LANTERN TEMPLE (relay) ...
    z -130  kelp pools, cisterns, rear flipper ...........     ...
    z -190 ................ the STERN MARKET, the tail beyond ..........................

The Hollow runs inside the shell: from the stair in the temple's atrium down
to a junction under the keel, and out along the flank to a stair that comes
up inside each harbour hall, beside the flag.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import (Half, carve, flight, halves, holed_wall, rect, room_walls, slab, strip_light)

HALF = (300.0, 215.0)
SKY = {"top": "#3a9ae8", "horizon": "#dcf4ff", "sun": [0.35, 0.72, 0.45],
       "clouds": 0.55, "tint": "#ffffff"}
AMBIENT = "#a0bccc"
GROUND = "#6e5e36"
FOG = 950.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
SCUTES = ("#6e5e36", "#7a6a3a", "#a08a4a", "#8a7a44", "#9a8648", "#7a6a3a", "#a89452",
          "#8a7a44", "#b09a58")
AMBER = ("#b8903e", "#c8a040", "#a88232")
BROWN = ("#6e5226", "#7a5a2a", "#5e4622")
MOSS = "#5a7a3a"
MOSS_LIGHT = "#6e9a46"
BARNACLE = "#efe9dc"
BARNACLE_SHADE = "#d6cebe"
CORAL = "#ff7a6a"
CORAL_ORANGE = "#ff9a5a"
CORAL_PINK = "#ff8aa8"
TEAL = "#1fb0b8"
DEEP = "#1a5fa8"
SEA = "#1a86c8"
WHITE = "#f4f1ea"
AQUA = "#4ad8d8"
LEMON = "#f2e25a"
DRIFT = "#b8a080"
DRIFT_DARK = "#8a7458"
KELP = "#3a8a4a"
LAMP = "#ffe2a8"
GLOW = "#5affd8"
GLOW_VIOLET = "#a88aff"
STONE = "#c8bca4"

HUTS = ((86.0, 52.0, 12.0, 10.0), (104.0, -34.0, 12.0, 10.0), (132.0, 76.0, 14.0, 10.0),
        (148.0, -84.0, 12.0, 12.0), (96.0, 122.0, 12.0, 10.0), (72.0, -112.0, 12.0, 10.0),
        (204.0, -44.0, 12.0, 10.0), (124.0, 18.0, 10.0, 10.0), (206.0, 30.0, 10.0, 10.0),
        (176.0, -132.0, 12.0, 10.0), (64.0, 86.0, 10.0, 10.0), (130.0, -150.0, 12.0, 10.0),
        (176.0, 96.0, 12.0, 10.0), (110.0, 160.0, 12.0, 10.0), (190.0, -176.0, 10.0, 10.0),
        (230.0, -20.0, 10.0, 12.0), (60.0, 120.0, 10.0, 10.0), (90.0, -186.0, 12.0, 10.0))

# ------------------------------------------------------------------ layout
P = 2.2                       # the dome's contours: superellipses of this power
LEVELS = 8                    # terraces up to the keel, each a step (2) high
CELL_X, CELL_Z = 24.0, 18.0   # the scutes: a brick grid, alternate rows offset
TEMPLE_Y = 16.0
WING = (20.0, 52.0)
WING_Z = 18.0
TEMPLE_Z = 34.0
SHAFT_X = 6.0
SHAFT = (7.6, 41.2)           # the open part of the stairwell into the Hollow
Q_FLOOR = -16.0
TUNNEL_Z = (46.0, 58.0)
TURN_X = (236.0, 246.0)
HALL = (222.0, 282.0, 62.0, 118.0)
HALL_H = 14.0
POOL = (256.0, 278.0, 70.0, 110.0)
HOLLOW_UP = (68.4, 85.2)      # the hole the Hollow's last stair comes up through
FLAG = (240.0, 102.0)
CHAPEL = (176.0, 10.0)
LOFT = (166.0, 150.0)
RIM = (284.0, 300.0)
RIM_Y = 6.0
WALL_H = 16.0


def level_r(k):
    return 240.0 - 25.0 * (k - 1), 190.0 - 11.0 * (k - 1)


def level_at(x, z):
    """How many terraces stand under the point (x, z)."""
    for k in range(LEVELS, 0, -1):
        rx, rz = level_r(k)
        if (abs(x) / rx) ** P + (abs(z) / rz) ** P <= 1.0:
            return k
    return 0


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


def barnacle(b, x, z, y, s=1.0, c=BARNACLE):
    """A barnacle: a squat white volcano, solid -- cover on the shell."""
    b.cyl([x, y + 1.0 * s, z], [5.0 * s, 2.0 * s, 5.0 * s], c)
    b.cyl([x, y + 2.6 * s, z], [3.6 * s, 1.2 * s, 3.6 * s], BARNACLE_SHADE)
    b.cyl([x, y + 3.25 * s, z], [2.0 * s, 0.1 * s, 2.0 * s], "#4a3a2a", collide=False)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Lantern Temple", 60.0)
    b.intro = ["Shellback -- a town on the back of a sea turtle, and the ground is swimming.",
               "Muster in the Lantern Temple on the summit of the shell; the flags are in the "
               "harbour halls down on its flanks.",
               "The Hollow runs inside the shell, from the temple's stair to a stair beside each "
               "flag."]
    b.extra.update({"accent": "#3ad4c0", "weather": "spray"})
    reserved = []
    for h in halves(b):
        reserved += [h.r(*HALL[:2], HALL[2], HALL[3]),
                     h.r(CHAPEL[0] - 16.8, CHAPEL[0] + 16.8, CHAPEL[1] - 12.0, CHAPEL[1] + 12.0),
                     h.r(LOFT[0] - 22.0, LOFT[0] + 14.0, LOFT[1] - 12.0, LOFT[1] + 20.0),
                     h.r(RIM[0], RIM[1], -150.0, 150.0)]
    reserved.append(rect(-SHAFT_X, SHAFT_X, SHAFT[0], SHAFT[1]))
    holes = [rect(-SHAFT_X, SHAFT_X, SHAFT[0], SHAFT[1])]
    for h in halves(b):
        holes.append(h.r(*POOL))
        holes.append(h.r(TURN_X[0], TURN_X[1], *HOLLOW_UP))
    kit.ground(b, GROUND, soil="#4e4228", holes=holes, material="")
    _dome(b, reserved)
    _temple(b)
    _hollow(b)
    for h in halves(b):
        _hall(b, h)
        _chapel(b, h)
        _loft(b, h)
        _rim_walk(b, h)
        _town(b, h)
        _dressing(b, h)
    _margins(b)
    _prow(b)
    _stern(b)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# ===================================================================== dome
def _dome(b: kit.RelayArea, reserved) -> None:
    """The shell: terraces of scutes, a step at a time, up to the keel.

    The scutes are a brick grid -- rows of cells, every other row offset by
    half a cell -- and a cell stands as many terraces high as the dome is
    over its middle, so every terrace's edge zig-zags the way the plates of
    a shell do.  A row's cells at a level are one run, so each row is one
    slab per level."""
    rows = int(200.0 // CELL_Z)
    for r in range(-rows, rows + 1):
        zc = r * CELL_Z
        z0, z1 = max(-207.0, zc - CELL_Z / 2.0), min(207.0, zc + CELL_Z / 2.0)
        off = CELL_X / 2.0 if r % 2 else 0.0
        for k in range(1, LEVELS + 1):
            a = None
            c = 0
            while True:
                xc = off + c * CELL_X
                if xc > 280.0:
                    break
                if level_at(xc, zc) >= k:
                    a = xc + CELL_X / 2.0
                c += 1
            if a is None:
                continue
            for piece in carve(rect(-a, a, z0, z1), reserved):
                if piece[1] - piece[0] < 0.5 or piece[3] - piece[2] < 0.5:
                    continue
                colour = (AMBER if (k + r) % 2 else BROWN)[k % 3]
                slab(b, piece, 2.0 * k, 2.0, colour, studs=True)


# =================================================================== temple
def _temple(b: kit.RelayArea) -> None:
    """The Lantern Temple on the summit: coral walls and driftwood, two
    muster wings, the atrium under the great shell-lantern with the stair
    down into the Hollow, roof decks to climb to."""
    y = TEMPLE_Y
    for h in halves(b):
        x0, x1 = WING
        area = h.r(x0, x1, -WING_Z, WING_Z)
        room_walls(b, area, 3.0, y, y + 12.0, CORAL,
                   doors={h.outward: [(-7.0, 7.0, y + 10.0)],
                          h.inward: [(-14.0, -6.0, y + 9.0), (6.0, 14.0, y + 9.0)]})
        slab(b, area, y + 13.4, 1.4, DRIFT, studs=True, decal="planks")
        strip_light(b, h.x(36.0), 0.0, y + 12.0, 26.0, "z", LAMP)
        for i in range(3):
            for j in (-1, 1):
                b.muster(h.team, h.x(27.3 + 8.7 * i), y, j * 7.5, h.yaw_out)
        h.sign(x1 - 3.36, y + 9.4, 0.0, 12.0, 3.4, "sign_%s" % h.team, "x+")
        # inside: nets on the walls, a rack of oars, coral in pots
        for zz in (-15.4, 15.4):
            hbox(h, 26.0, 48.0, y, y + 1.6, zz - 1.2, zz + 1.2, DRIFT_DARK, studs=True)
        panel(b, h.x(x0 + 3.0), y + 6.0, 0.0, 6.0, 5.0, h.outward, "#d8c8a0", decal="netting")
        # the corner blocks (their tops the roof deck)
        for sz in (-1, 1):
            zlo, zhi = sorted((sz * WING_Z, sz * TEMPLE_Z))
            hbox(h, x0, x1, y, y + 13.4, zlo, zhi, CORAL_ORANGE, studs=True)
            for xx in (x0 + 8.0, x0 + 24.0):
                panel(b, h.x(xx), y + 7.0, sz * TEMPLE_Z, 6.0, 8.0, "z+" if sz > 0 else "z-",
                      "#ffd0c0", decal="shellback_porthole")
            # the stair up the outside to the roof deck
            h.flight_x(60.8, 44.0, sz * TEMPLE_Z, sz * (TEMPLE_Z + 8.0), y, y + 13.4, DRIFT,
                       fill=y)
        # parapets round the roof deck
        for lo, hi in ((-34.0, -9.0), (9.0, 34.0)):
            hbox(h, x1 - 1.0, x1, y + 13.4, y + 15.6, lo, hi, DRIFT_DARK)
        # shell finials on the roof corners
        for sz in (-1, 1):
            b.add("hemi", [h.x(x1 - 4.0), y + 13.4 + 1.6, sz * (TEMPLE_Z - 4.0)], [5.0, 3.2, 5.0],
                  CORAL_PINK, collide=False)
            h.box(x1 - 4.0, y + 13.4 + 0.5, sz * (TEMPLE_Z - 4.0), 4.0, 1.0, 4.0, BARNACLE)
    # the atrium's end walls, a door in each (the north one over the stair)
    for sz in (-1, 1):
        holed_wall(b, "x", sz * (TEMPLE_Z - 2.0), 4.0, -WING[0], WING[0], y, y + 14.0, CORAL,
                   holes=[(-SHAFT_X, SHAFT_X, y - 1.0, y + 10.0)])
    # the atrium roof, high, and the great lantern hung from it
    box(b, -WING[0], WING[0], y + 14.0, y + 15.2, -TEMPLE_Z, TEMPLE_Z, DRIFT, studs=True)
    box(b, -3.0, 3.0, y + 13.4, y + 14.0, -3.0, 3.0, DRIFT_DARK, collide=False)
    box(b, -1.6, 1.6, y + 12.6, y + 13.4, -1.6, 1.6, GLOW, material="neon", collide=False)
    b.rig("shellback_lantern", 0.0, y + 12.6, 0.0)
    b.add("hemi", [0.0, y + 15.2 + 5.0, 0.0], [30.0, 10.0, 40.0], CORAL_PINK)
    # the stair down into the Hollow: railings either side of the well
    for sx in (-1, 1):
        lo, hi = sorted((sx * SHAFT_X, sx * (SHAFT_X + 1.0)))
        box(b, lo, hi, y, y + 2.6, SHAFT[0], TEMPLE_Z - 4.0, DRIFT_DARK)
        box(b, lo, hi, y, y + 2.6, TEMPLE_Z, SHAFT[1], DRIFT_DARK)
    box(b, -SHAFT_X - 1.0, SHAFT_X + 1.0, y, y + 2.6, SHAFT[1], SHAFT[1] + 1.0, DRIFT_DARK)
    # the tiny turtle on its plinth (and the baby that circles it)
    box(b, -2.5, 2.5, y, y + 2.0, -22.0, -17.0, BARNACLE, studs=True)
    b.sphere([0.0, y + 2.9, -19.5], [3.2, 1.6, 3.8], "#7a8a3a", collide=False)
    b.sphere([0.0, y + 2.6, -17.4], [1.2, 1.0, 1.2], "#8a9a4a", collide=False)
    b.rig("shellback_baby", 0.0, y, -19.5)
    kit.board_letters(b, 0.0, y + 11.5, -TEMPLE_Z, "LANTERN TEMPLE", 1.6, CORAL, WHITE,
                      facing="z-", solid=False, depth=0.12)


# =================================================================== hollow
def _hollow(b: kit.RelayArea) -> None:
    """The Hollow: the stair from the atrium down under the keel, the
    junction, and a tunnel down each flank to its harbour hall -- inside
    the shell, lit by anemones."""
    y = TEMPLE_Y
    flight(b, "z", SHAFT[0], SHAFT[0] + 38.4, -SHAFT_X, SHAFT_X, y, Q_FLOOR, DRIFT_DARK,
           fill=Q_FLOOR - 1.0)
    for sx in (-1, 1):
        lo, hi = sorted((sx * SHAFT_X, sx * (SHAFT_X + 1.0)))
        box(b, lo, hi, Q_FLOOR, -6.0, SHAFT[0], TUNNEL_Z[0] - 1.0, "#5a4a32")
    # the junction under the keel
    jz0, jz1 = TUNNEL_Z[0], TUNNEL_Z[1] + 6.0
    box(b, -24.0, 24.0, Q_FLOOR - 1.0, Q_FLOOR, jz0, jz1, "#4a3e2a", studs=True)
    box(b, -25.0, 25.0, Q_FLOOR, -6.0, jz1, jz1 + 1.0, "#5a4a32")
    for sx in (-1, 1):
        lo, hi = sorted((sx * SHAFT_X, sx * 24.0))
        box(b, lo, hi, Q_FLOOR, -6.0, jz0 - 1.0, jz0, "#5a4a32")
    for h in halves(b):
        z0, z1 = TUNNEL_Z
        h.slab(24.0, TURN_X[1], z0, z1, Q_FLOOR, 1.0, "#4a3e2a", studs=True)
        hbox(h, 24.0, TURN_X[1] + 1.0, Q_FLOOR, -6.0, z0 - 1.0, z0, "#5a4a32")
        holed_wall(b, "x", z1 + 0.5, 1.0, *h.xs(24.0, TURN_X[1]), Q_FLOOR, -6.0, "#5a4a32",
                   holes=[(*h.xs(TURN_X[0], TURN_X[1]), Q_FLOOR - 1.0, -5.0)])
        hbox(h, 24.0, 25.0, Q_FLOOR, -6.0, z1 + 1.0, jz1, "#5a4a32")
        hbox(h, TURN_X[1], TURN_X[1] + 1.0, Q_FLOOR, -6.0, z0, z1 + 1.0, "#5a4a32")
        # the turn north, and the stair up into the harbour hall
        h.slab(TURN_X[0], TURN_X[1], z1, 66.0, Q_FLOOR, 1.0, "#4a3e2a", studs=True)
        h.flight_z(66.0, HOLLOW_UP[1], TURN_X[0], TURN_X[1], Q_FLOOR, 0.0, DRIFT_DARK, fill=Q_FLOOR)
        for xx in (TURN_X[0] - 1.0, TURN_X[1]):
            hbox(h, xx, xx + 1.0, Q_FLOOR, -6.0, z1 + 1.0, HOLLOW_UP[1], "#5a4a32")
        # glowing anemones on the walls, pools of light on the floor
        for x in range(36, 236, 22):
            side = 1 if (x // 22) % 2 else -1
            zz = z1 - 0.9 if side > 0 else z0 + 0.9
            h.sphere(float(x), Q_FLOOR + 1.0, zz, 1.8, 1.8, 1.8, GLOW if side > 0 else GLOW_VIOLET,
                     material="neon", collide=False)
            b.rig("shellback_anemone", h.x(float(x)), Q_FLOOR, zz, seed=x * 0.37 + h.sx,
                  c=GLOW if side > 0 else GLOW_VIOLET)
        for x in (70.0, 130.0, 190.0):
            h.box(x, -6.4, (z0 + z1) / 2.0, 4.0, 0.8, 2.0, "#9fe8ff", material="neon", collide=False)
            b.rig("shellback_drips", h.x(x), -6.8, (z0 + z1) / 2.0 + 2.0, seed=x)
        # stalactites of shell from the roof, glowing spots on the walls
        rng = random.Random(0x40110)
        for k in range(18):
            x = 30.0 + k * 11.5 + rng.uniform(-3.0, 3.0)
            z = rng.uniform(z0 + 1.5, z1 - 1.5)
            hgt = rng.uniform(1.6, 3.2)
            h.cone(x, -6.0 - hgt / 2.0, z, 1.6, hgt, 1.6, "#6a5a3a", collide=False,
                   r=[math.pi, 0.0, 0.0])
        for k in range(16):
            x = 34.0 + k * 13.0
            zz = z0 + 0.3 if k % 2 else z1 - 0.3
            h.sphere(x, rng.uniform(-14.0, -8.0), zz, 0.9, 0.9, 0.9,
                     rng.choice((GLOW, GLOW_VIOLET, "#7affa8")), material="neon", collide=False)
        # boulders on the floor to duck behind
        for x, z in ((100.0, z0 + 2.4), (160.0, z1 - 2.6), (214.0, z0 + 2.2)):
            h.sphere(x, Q_FLOOR + 1.4, z, 4.4, 3.4, 4.0, "#6a5a3a")
        # a message somebody carved in the shell
        panel(b, h.x(118.0), -10.0, z1, 8.0, 3.0, "z-", "#8a7a5a",
              decal=kit.sign_decal("TURTLES ALL THE WAY DOWN", "#8a7a5a", "#e8f0d8", 3.0))


# ===================================================================== hall
def _hall(b: kit.RelayArea, h: Half) -> None:
    """The harbour hall over the front flipper: a big boathouse, the
    slipway down into a fenced tidepool, a gallery on the sea side that the
    rim walk comes into, the Hollow's stair up beside the flag."""
    x0, x1, z0, z1 = HALL
    t = 2.0
    doors = {h.inward: [(80.0, 100.0, 10.0)],
             "z+": [(*h.xs(236.0, 250.0), 10.0)],
             "z-": [(*h.xs(250.0, 264.0), 10.0)]}
    room_walls(b, h.r(x0, x1, z0, z1), t, 0.0, HALL_H, WHITE, doors=doors,
               sides=[s for s in ("x-", "x+", "z-", "z+") if s != h.outward])
    # the sea-side wall, with its high door onto the rim walk
    holed_wall(b, "z", h.x(x1 - t / 2.0), t, z0, z1, 0.0, HALL_H, WHITE,
               holes=[(84.0, 96.0, RIM_Y, RIM_Y + 7.6)])
    # roof: a broad plank deck, a stepped gable over it
    slab(b, h.r(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), HALL_H + 1.2, 1.2, DRIFT_DARK, studs=True)
    for i in range(4):
        inset = (x1 - x0) / 2.0 * (i + 1) / 4.6
        hbox(h, x0 - 1.0 + inset, x1 + 1.0 - inset, HALL_H + 1.2 + i * 2.2, HALL_H + 3.4 + i * 2.2,
             z0 - 1.0, z1 + 1.0, ("#2a8a8a", "#3a9a9a")[i % 2], decal="shingles")
    for zz in (z0 + 14.0, z0 + 28.0, z0 + 42.0):
        strip_light(b, h.x((x0 + x1) / 2.0 - 10.0), zz, HALL_H, 24.0, "x", LAMP)
    # the floor: planks over the shell, round the pool and the stairwell
    floor = h.r(x0 + t, x1 - t, z0 + t, z1 - t)
    holes = [h.r(*POOL), h.r(TURN_X[0] - 1.0, TURN_X[1] + 1.0, HOLLOW_UP[0] - 1.0, HOLLOW_UP[1])]
    for piece in carve(floor, holes):
        slab(b, piece, 0.3, 0.3, "#c8aa80", decal="planks")
    # the tidepool, the slipway into it, the fence round it
    kit.channel(b, h.r(*POOL), 4.0, "#2a6a6a", studs=True)
    kit.water_sheet(b, h.r(*POOL), -1.0, TEAL, alpha=0.7)
    h.flight_x(POOL[0], POOL[0] + 4.8, 84.0, 96.0, 0.3, -4.0, DRIFT_DARK, fill=-4.0)
    for lo, hi in ((POOL[2], 84.0), (96.0, POOL[3])):
        hbox(h, POOL[0] - 1.0, POOL[0], 0.3, 2.6, lo, hi, DRIFT)
    for zz in (POOL[2] - 1.0, POOL[3]):
        hbox(h, POOL[0] - 1.0, POOL[1], 0.3, 2.6, zz, zz + 1.0, DRIFT)
    # the gallery on the sea side, posts down into the pool, a stair up
    hbox(h, 270.0, x1 - t, RIM_Y - 1.0, RIM_Y, z0 + t, z1 - t, DRIFT_DARK, studs=True, decal="planks")
    for z in (72.0, 90.0, 108.0):
        h.box(271.0, (RIM_Y - 1.0 - 4.0) / 2.0, z, 1.2, RIM_Y - 1.0 + 4.0, 1.2, DRIFT_DARK)
    hbox(h, 270.0, 271.0, RIM_Y, RIM_Y + 2.6, z0 + t, z1 - 12.0, DRIFT)
    h.flight_x(262.8, 270.0, z1 - 10.0, z1 - t, 0.3, RIM_Y, DRIFT, fill=0.0)
    # the Hollow comes up here: railings round its stairwell
    for xx in (TURN_X[0] - 1.0, TURN_X[1]):
        hbox(h, xx, xx + 1.0, 0.3, 2.9, HOLLOW_UP[0] - 1.0, HOLLOW_UP[1], DRIFT)
    hbox(h, TURN_X[0], TURN_X[1], 0.3, 2.9, HOLLOW_UP[0] - 1.0, HOLLOW_UP[0], DRIFT)
    # the flag on its pedestal, a boat on the slipway, nets, crates
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], 0.3, h.colour, h.neon, base=STONE)
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    kit.banner_mast(b, h.x(x0 - 8.0), 56.0, b.surface(h.x(x0 - 8.0), 56.0, 40.0), 30.0, h.team,
                    h.inward)
    for x, z in ((228.0, 70.0), (230.0, 112.0), (264.0, 66.0)):
        hbox(h, x - 2.5, x + 2.5, 0.3, 5.3, z - 2.5, z + 2.5, DRIFT, studs=True, decal="planks")
    panel(b, h.x(x0 + t), 8.0, 74.0, 10.0, 6.0, h.outward, "#d8c8a0", decal="netting")
    panel(b, h.x(x0 + t), 8.0, 108.0, 10.0, 6.0, h.outward, "#d8c8a0", decal="netting")
    b.rig("shellback_boat", h.x(POOL[0] + 10.0), -1.0, 90.0, yaw=0.0, c=h.colour)
    # inside: lanterns from the beams, floats and oars on the walls, barrels
    for z in (74.0, 96.0, 112.0):
        h.box(234.0, HALL_H - 0.8, z, 0.3, 1.6, 0.3, DRIFT_DARK, collide=False)
        h.box(234.0, HALL_H - 2.2, z, 1.4, 1.4, 1.4, LAMP, material="neon", collide=False)
    for z in (70.0, 78.0, 104.0, 112.0):
        h.sphere(x0 + t + 0.6, 7.0, z, 1.4, 1.4, 1.4, ("#ff5a3a", "#f2e25a")[int(z) % 2], collide=False)
    for x, z in ((226.0, 106.0), (228.0, 66.5), (252.0, 114.0)):
        h.cyl(x, 0.3 + 1.8, z, 3.0, 3.6, 3.0, "#8a5a2a")
    # driftwood framing on the town side, a coral band, round windows
    for z in (66.0, 76.0, 104.0, 114.0):
        hbox(h, x0 - 0.12, x0, 0.0, HALL_H, z - 0.8, z + 0.8, DRIFT_DARK, collide=False)
    hbox(h, x0 - 0.1, x0, HALL_H - 1.6, HALL_H - 0.6, z0, z1, CORAL, collide=False)
    for z in (71.0, 109.0):
        panel(b, h.x(x0), 8.0, z, 4.0, 4.0, h.inward, "#bfe8f8", decal="shellback_porthole")
    for xx in (230.0, 268.0):
        for zf, face in ((z0, "z-"), (z1, "z+")):
            hbox(h, xx - 0.8, xx + 0.8, 0.0, HALL_H, *sorted((zf, zf + (0.12 if face == "z+" else -0.12))),
                 DRIFT_DARK, collide=False)
    hbox(h, x0 - 0.62, x0 - 0.1, HALL_H - 2.8, HALL_H - 0.2, 82.0, 98.0, CORAL, collide=False)
    kit.board_letters(b, h.x(x0 - 0.62), HALL_H - 1.5, 90.0, "HARBOUR", 1.8, CORAL, WHITE,
                      facing=h.inward, solid=False, depth=0.12)


# =================================================================== chapel
def _chapel(b, h: Half) -> None:
    """The Barnacle Chapel: one giant barnacle, hollow, its plates a ring
    of white walls and its crater open to the sky -- an outpost."""
    cx, cz = CHAPEL
    y = 6.0
    hbox(h, cx - 12.0, cx + 12.0, 0.0, y, cz - 12.0, cz + 12.0, BARNACLE_SHADE, studs=True)
    for k, (dx, dy0, dy1) in enumerate(((12.0, y, y + 9.0), (9.0, y + 9.0, y + 13.0))):
        doors = {}
        if k == 0:
            doors = {h.inward: [(cz - 5.0, cz + 5.0, y + 8.0)],
                     h.outward: [(cz - 5.0, cz + 5.0, y + 8.0)]}
        room_walls(b, h.r(cx - dx, cx + dx, cz - dx, cz + dx), 3.0 if k == 0 else 2.0, dy0, dy1,
                   BARNACLE if k == 0 else BARNACLE_SHADE, doors=doors)
    # the crater's beak plates, a lamp of glowing coral inside
    for dz in (-6.5, 6.5):
        b.add("hemi", [h.x(cx), y + 13.0 + 1.0, cz + dz], [6.0, 2.6, 3.0], "#c8beaa", collide=False)
    hbox(h, cx - 9.0, cx - 7.0, y + 6.0, y + 8.0, cz - 1.0, cz + 1.0, CORAL, collide=False)
    hbox(h, cx - 7.0, cx - 6.4, y + 6.4, y + 7.6, cz - 0.6, cz + 0.6, CORAL_PINK, material="neon",
         collide=False)
    for dz in (-5.0, 5.0):
        b.outpost(h.team, h.x(cx), y, cz + dz, h.yaw_in)
    # steps up to its doors from the terraces round it
    for xx, far in ((cx - 12.0, cx - 16.8), (cx + 12.0, cx + 16.8)):
        h.flight_x(far, xx, cz - 5.0, cz + 5.0, y - 4.0, y, BARNACLE_SHADE, fill=0.0)
        for zlo, zhi in ((cz - 12.0, cz - 5.0), (cz + 5.0, cz + 12.0)):
            hbox(h, *sorted((far, xx)), 0.0, y - 4.0, zlo, zhi, BARNACLE_SHADE, studs=True)
    for dx, dz in ((-14.0, -10.0), (14.0, 12.0), (-10.0, 14.0)):
        barnacle(b, h.x(cx + dx), cz + dz, b.surface(h.x(cx + dx), cz + dz, 30.0), 0.8)


# ===================================================================== loft
def _loft(b, h: Half) -> None:
    """The Net Loft: a fish loft up on stilts, nets drying from its eaves,
    crates under it -- the other outpost."""
    cx, cz = LOFT
    y = 8.0
    x0, x1, z0, z1 = cx - 14.0, cx + 14.0, cz - 12.0, cz + 12.0
    hbox(h, x0, x1, 0.0, 0.4, z0, z1, DRIFT_DARK, studs=True)
    for xx in (x0 + 1.0, cx, x1 - 1.0):
        for zz in (z0 + 1.0, z1 - 1.0):
            h.box(xx, (0.4 + y - 1.0) / 2.0, zz, 1.4, y - 1.0 - 0.4, 1.4, DRIFT_DARK)
    hbox(h, x0, x1, y - 1.0, y, z0, z1, DRIFT, studs=True, decal="planks")
    room_walls(b, h.r(x0, x1, z0, z1), 1.5, y, y + 8.0, WHITE,
               doors={h.inward: [(cz - 4.0, cz + 4.0, y + 7.0)], "z+": [(*h.xs(cx - 4.0, cx + 4.0), y + 7.0)]})
    slab(b, h.r(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), y + 9.2, 1.2, CORAL, studs=True)
    kit.gable(b, h.r(x0, x1, z0, z1), y + 9.2, CORAL, along="x", tiers=3, rise=1.8)
    strip_light(b, h.x(cx), cz, y + 8.0, 14.0, "x", LAMP)
    h.flight_x(x0 - 8.0, x0, cz - 4.0, cz + 4.0, 0.4, y, DRIFT, fill=0.0)
    h.flight_z(z1 + 8.0, z1, cx - 4.0, cx + 4.0, 0.0, y, DRIFT, fill=0.0)
    for dx in (-6.0, 6.0):
        b.outpost(h.team, h.x(cx + dx), y, cz - 3.0, h.yaw_in)
    # under it: crates and a net pile -- cover
    for dx, dz in ((-6.0, -4.0), (5.0, 4.0)):
        hbox(h, cx + dx - 2.4, cx + dx + 2.4, 0.4, 4.4, cz + dz - 2.0, cz + dz + 2.0, DRIFT, studs=True)
    panel(b, h.x(x1), y + 3.0, cz, 14.0, 6.0, h.outward, "#d8c8a0", decal="netting")
    kit.board_letters(b, h.x(x0), y + 6.6, cz + 8.0, "NETS", 1.4, WHITE, DEEP, facing=h.inward,
                      solid=False, depth=0.12)


# ================================================================= rim walk
def _margins(b: kit.RelayArea) -> None:
    """The marginal scutes along the north and south lips: plates a knee
    high, amber and brown in turn, all the way along."""
    hx, hz = HALF
    n = 25
    w = 2 * hx / n
    for sz in (-1, 1):
        for i in range(n):
            x0 = -hx + i * w
            x1 = x0 + w
            if sz > 0 and x1 > -18.0 and x0 < 18.0:
                continue
            zlo, zhi = sorted((sz * 200.0, sz * hz))
            colour = (AMBER if i % 2 else BROWN)[i % 3]
            box(b, x0 + 0.3, x1 - 0.3, 0.0, 1.2, zlo, zhi, colour, studs=True)
    # the temple's lantern towers by its doors
    for h in halves(b):
        for sz in (-1, 1):
            h.cyl(56.0, TEMPLE_Y + 9.0, sz * 11.0, 3.0, 18.0, 3.0, CORAL_PINK)
            h.cyl(56.0, TEMPLE_Y + 18.5, sz * 11.0, 4.2, 1.0, 4.2, DRIFT_DARK)
            b.add("hemi", [h.x(56.0), TEMPLE_Y + 20.2, sz * 11.0], [3.6, 2.4, 3.6], "#ffe8d0",
                  material="neon", collide=False)


def _rim_walk(b, h: Half) -> None:
    """The rim walk: a ledge of marginal scute along the inside of the lip,
    a stride up a few steps, the sea wall over it."""
    x0, x1 = RIM
    hbox(h, x0, x1, 0.0, RIM_Y, -150.0, 150.0, SCUTES[3], studs=True)
    for z in (-120.0, -40.0, 40.0, 140.0):
        if HALL[2] - 2.0 < z < HALL[3] + 2.0:
            continue
        h.flight_x(x0 - 7.2, x0, z - 4.0, z + 4.0, 0.0, RIM_Y, SCUTES[2], fill=0.0)
    # the bridge from the hall's high door
    hbox(h, HALL[1], x0, RIM_Y - 1.0, RIM_Y, 84.0, 96.0, DRIFT_DARK, studs=True)
    # crab pots, coils of rope, bollards along it
    # (kept to the inner edge: anything near the lip that stood higher
    # than a stride would be a step up onto it, and over into the sea)
    for z in (-130.0, -80.0, -10.0, 20.0, 120.0):
        h.cyl(x0 + 2.0, RIM_Y + 1.2, z, 2.0, 2.4, 2.0, "#3a3a3a", material="metal")
    for z in (-60.0, 60.0):
        h.cyl(x1 - 4.0, RIM_Y + 0.4, z, 3.4, 0.8, 3.4, "#c8b890")


# ===================================================================== town
def _hut(b, h: Half, x, z, w, d, roof, rng, stilts=True):
    """A whitewashed stilt hut with a coloured roof, wherever on the shell."""
    y0 = max(b.surface(h.x(x + sx * w * 0.4), z + sz * d * 0.4, 40.0)
             for sx in (-1, 1) for sz in (-1, 1))
    floor = y0 + (3.0 if stilts else 0.0)
    if stilts:
        for sx in (-1, 1):
            for sz in (-1, 1):
                px, pz = x + sx * (w / 2.0 - 0.6), z + sz * (d / 2.0 - 0.6)
                py = b.surface(h.x(px), pz, 40.0)
                h.box(px, (py + floor) / 2.0, pz, 1.0, floor - py, 1.0, DRIFT_DARK)
        hbox(h, x - w / 2.0, x + w / 2.0, floor - 0.6, floor, z - d / 2.0, z + d / 2.0, DRIFT,
             studs=True)
    hbox(h, x - w / 2.0 + 0.6, x + w / 2.0 - 0.6, floor, floor + 7.0, z - d / 2.0 + 0.6,
         z + d / 2.0 - 0.6, WHITE)
    hbox(h, x - w / 2.0, x + w / 2.0, floor + 7.0, floor + 8.0, z - d / 2.0, z + d / 2.0, roof,
         studs=True)
    hbox(h, x - w / 2.0 + 1.5, x + w / 2.0 - 1.5, floor + 8.0, floor + 9.2, z - d / 2.0 + 1.5,
         z + d / 2.0 - 1.5, roof)
    facing = "z-" if rng.random() < 0.5 else "z+"
    zf = z - d / 2.0 + 0.6 if facing == "z-" else z + d / 2.0 - 0.6
    panel(b, h.x(x - 1.0), floor + 2.6, zf, 2.4, 4.4, facing, rng.choice((TEAL, CORAL, LEMON, DEEP)))
    panel(b, h.x(x + w * 0.25), floor + 4.4, zf, 2.0, 2.0, facing, "#bfe8f8",
          decal="shellback_porthole")
    return floor


def _town(b, h: Half) -> None:
    """The town on the flank: stilt huts, fish racks, cisterns, kelp in the
    rain pools, barnacles to hide behind, palms."""
    rng = random.Random(0x5B)
    roofs = (AQUA, CORAL, LEMON, "#ff9ad8", AQUA, CORAL_ORANGE)
    for i, (x, z, w, d) in enumerate(HUTS):
        _hut(b, h, x, z, w, d, roofs[i % len(roofs)], rng)
    # fish racks: poles and rails, fish hanging (cover you can see through)
    for x, z in ((116.0, 44.0), (156.0, -40.0), (190.0, 70.0), (88.0, -70.0)):
        y = b.surface(h.x(x), z, 40.0)
        for dx in (-5.0, 5.0):
            h.box(x + dx, y + 3.5, z, 0.8, 7.0, 0.8, DRIFT_DARK)
        h.box(x, y + 6.6, z, 11.0, 0.6, 0.6, DRIFT_DARK)
        b.rig("shellback_fish", h.x(x), y + 6.3, z, w=9.0, seed=x + z)
    # rain cisterns: round tanks, a spout, the overflow spilling down
    for x, z in ((60.0, -58.0), (150.0, 112.0), (186.0, -96.0)):
        y = b.surface(h.x(x), z, 40.0)
        h.cyl(x, y + 4.0, z, 8.0, 8.0, 8.0, STONE)
        h.cyl(x, y + 8.2, z, 8.6, 0.4, 8.6, DRIFT_DARK)
        h.box(x + 4.6, y + 7.0, z, 1.6, 0.6, 1.0, DRIFT_DARK, collide=False)
        b.rig("shellback_spill", h.x(x + 5.4), y + 6.8, z, h=6.8)
    # kelp gardens in rain pools on the south slopes
    for x, z, w in ((120.0, -122.0, 14.0), (166.0, -104.0, 12.0), (96.0, -160.0, 14.0)):
        y = b.surface(h.x(x), z, 40.0)
        for sz in (-1, 1):
            zlo, zhi = sorted((z + sz * w / 2.0, z + sz * (w / 2.0 + 1.0)))
            hbox(h, x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, y, y + 1.6, zlo, zhi, STONE)
        for sx in (-1, 1):
            lo, hi = sorted((x + sx * w / 2.0, x + sx * (w / 2.0 + 1.0)))
            hbox(h, lo, hi, y, y + 1.6, z - w / 2.0, z + w / 2.0, STONE)
        hbox(h, x - w / 2.0, x + w / 2.0, y + 0.8, y + 0.9, z - w / 2.0, z + w / 2.0, TEAL,
             collide=False, material="glass", alpha=0.7)
        b.rig("shellback_kelp", h.x(x), y, z, w=w)
    # barnacle clusters down the lanes: cover every few strides
    for x, z, s in ((70.0, 20.0, 1.2), (96.0, 0.0, 1.0), (142.0, -10.0, 1.3), (160.0, 40.0, 1.0),
                    (200.0, 0.0, 1.4), (214.0, 64.0, 1.0), (118.0, 100.0, 1.2), (180.0, 128.0, 1.0),
                    (132.0, -60.0, 1.1), (210.0, -110.0, 1.3), (230.0, -60.0, 1.2),
                    (60.0, 150.0, 1.0), (40.0, -150.0, 1.2), (220.0, 140.0, 1.1)):
        barnacle(b, h.x(x), z, b.surface(h.x(x), z, 40.0), s)
    # palms in the trough by the lip
    for x, z in ((262.0, 20.0), (250.0, -90.0), (268.0, 150.0), (240.0, -160.0), (200.0, 180.0)):
        y = b.surface(h.x(x), z, 40.0)
        h.cyl(x, y + 7.0, z, 1.4, 14.0, 1.4, "#8a6a42")
        b.rig("shellback_palm", h.x(x), y + 14.0, z, seed=x * 0.1 + z * 0.01)
    # coral heads growing on the shell, mossy tufts
    for x, z, c in ((80.0, -10.0, CORAL), (110.0, 60.0, CORAL_ORANGE), (170.0, -20.0, CORAL_PINK),
                    (60.0, -130.0, CORAL), (240.0, 40.0, CORAL_ORANGE)):
        y = b.surface(h.x(x), z, 40.0)
        h.sphere(x, y + 1.4, z, 3.6, 3.0, 3.4, c)
        h.sphere(x + 1.6, y + 2.6, z - 0.8, 2.0, 2.4, 2.0, c, collide=False)


def _dressing(b, h: Half) -> None:
    """Everything a fishing town leaves lying about on its shell: boats up
    on stands, lobster pots, crates, shell lanterns along the lanes, coral
    gardens, starfish, net piles, moss."""
    rng = random.Random(0xD2E55)
    keep = [(222.0, 300.0, 56.0, 124.0), (152.0, 200.0, -6.0, 26.0), (140.0, 184.0, 134.0, 174.0),
            (0.0, 64.0, -44.0, 52.0), (276.0, 300.0, -156.0, 156.0), (0.0, 18.0, 176.0, 210.0),
            (0.0, 66.0, -194.0, -150.0)]
    used = []
    for hx, hz, w, d in HUTS:
        used.append((hx - w / 2.0 - 2.0, hx + w / 2.0 + 2.0, hz - d / 2.0 - 2.0, hz + d / 2.0 + 2.0))

    def free(x, z, r):
        for x0, x1, z0, z1 in keep + used:
            if x0 - r < x < x1 + r and z0 - r < z < z1 + r:
                return False
        return abs(z) < 200.0 and 20.0 < x < 280.0

    def spot(r):
        for _ in range(60):
            x, z = rng.uniform(24.0, 276.0), rng.uniform(-196.0, 196.0)
            if free(x, z, r):
                used.append((x - r, x + r, z - r, z + r))
                return x, z
        return None

    # boats up on their stands in the trough
    for x, z, c in ((254.0, -40.0, CORAL), (240.0, -132.0, AQUA), (252.0, 172.0, LEMON)):
        y = b.surface(h.x(x), z, 40.0)
        for dz in (-3.5, 3.5):
            h.box(x, y + 1.1, z + dz, 3.6, 2.2, 1.0, DRIFT_DARK)
        h.box(x, y + 3.6, z, 4.4, 2.8, 12.0, c, studs=True)
        h.box(x, y + 5.1, z, 3.8, 0.2, 10.6, "#f2e8d0", collide=False)
        h.cone(x, y + 3.6, z + 7.2, 3.4, 2.4, 2.6, c, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        used.append((x - 4.0, x + 4.0, z - 8.0, z + 8.0))
    # shell lanterns down the middle lane and the flanks
    for x, z in ((70.0, -8.0), (110.0, 8.0), (150.0, -8.0), (196.0, 18.0), (90.0, 92.0),
                 (140.0, 100.0), (100.0, -92.0), (160.0, -60.0), (210.0, -150.0), (64.0, 160.0)):
        if not free(x, z, 1.0):
            continue
        y = b.surface(h.x(x), z, 40.0)
        h.cyl(x, y + 3.5, z, 0.8, 7.0, 0.8, DRIFT_DARK)
        b.add("hemi", [h.x(x), y + 7.6, z], [2.6, 1.4, 2.6], "#ffe8d0", material="neon",
              collide=False)
        used.append((x - 1.0, x + 1.0, z - 1.0, z + 1.0))
    # lobster pots and crates in heaps: cover
    for _ in range(14):
        at = spot(4.0)
        if not at:
            continue
        x, z = at
        y = b.surface(h.x(x), z, 40.0)
        if rng.random() < 0.5:
            for i in range(3):
                h.box(x + (i - 1) * 2.4, y + 1.1, z, 2.2, 2.2, 2.6, "#8a6a3a", decal="wicker")
            h.box(x, y + 3.3, z, 2.2, 2.2, 2.6, "#7a5a32", decal="wicker")
        else:
            hbox(h, x - 2.5, x + 2.5, y, y + 4.4, z - 2.0, z + 2.0, DRIFT, studs=True, decal="planks")
            hbox(h, x - 1.6, x + 1.6, y + 4.4, y + 6.8, z - 1.4, z + 1.4, DRIFT_DARK, studs=True)
    # coral gardens, starfish, net piles, moss cushions -- the shell is alive
    for _ in range(16):
        at = spot(3.0)
        if not at:
            continue
        x, z = at
        y = b.surface(h.x(x), z, 40.0)
        kind = rng.random()
        if kind < 0.35:
            c = rng.choice((CORAL, CORAL_ORANGE, CORAL_PINK, "#b85aff", LEMON))
            h.sphere(x, y + 1.0, z, 2.6, 2.0, 2.6, c)
            for k in range(3):
                h.cone(x + math.cos(k * 2.1) * 1.4, y + 2.6, z + math.sin(k * 2.1) * 1.4, 0.8, 2.4, 0.8,
                       c, collide=False)
        elif kind < 0.55:
            b.add("star", [h.x(x), y + 0.08, z], [2.6, 0.16, 2.6],
                  rng.choice((CORAL_ORANGE, "#ff5a5a", "#ffb04a")), collide=False,
                  r=[math.pi / 2.0, 0.0, 0.0])
            h.sphere(x + 2.0, y + 0.2, z + 1.0, 1.4, 0.4, 1.4, MOSS_LIGHT, collide=False)
        elif kind < 0.8:
            h.sphere(x, y + 0.5, z, 5.0, 1.2, 4.0, "#c8b890", collide=False)
            h.sphere(x + 1.0, y + 0.9, z - 0.6, 3.0, 1.0, 2.6, "#d8c8a0", collide=False)
        else:
            for k in range(3):
                h.sphere(x + k * 1.8 - 1.8, y + 0.3, z + (k % 2) * 1.2, 2.6, 0.7, 2.2, MOSS, collide=False)


# ==================================================================== north
def _prow(b: kit.RelayArea) -> None:
    """The Prow: a roofed lookout on the north lip, over the head."""
    z0, z1 = 186.0, 207.0
    box(b, -14.0, 14.0, 0.0, 6.0, z0, z1, SCUTES[4], studs=True)
    flight(b, "z", z0 - 7.2, z0, -6.0, 6.0, 0.0, 6.0, SCUTES[3], fill=0.0)
    for sx in (-1, 1):
        for z in (z0 + 1.0, z1 - 1.0):
            b.box([sx * 13.0, 6.0 + 6.0, z], [1.4, 12.0, 1.4], DRIFT_DARK)
    box(b, -15.0, 15.0, 18.0, 19.2, z0 - 1.0, z1 + 1.0, CORAL, studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * 7.0, sx * 14.0))
        box(b, lo, hi, 6.0, 8.6, z0, z0 + 1.0, DRIFT)
    box(b, -14.0, 14.0, 6.0, 8.6, z1 - 1.0, z1, DRIFT)
    b.rig("shellback_chimes", 0.0, 18.0, (z0 + z1) / 2.0)
    kit.board_letters(b, 0.0, 18.6, z0 - 1.0, "THE PROW", 1.4, CORAL, WHITE, facing="z-",
                      solid=False, depth=0.12)


def _stern(b: kit.RelayArea) -> None:
    """The stern market at the tail end of the shell: stalls under sails."""
    colours = (CORAL, AQUA, LEMON, CORAL_PINK, TEAL, CORAL_ORANGE)
    k = 0
    for sx in (-1, 1):
        for x, z in ((16.0, -176.0), (38.0, -160.0), (58.0, -184.0)):
            xx = sx * x
            y = b.surface(xx, z, 40.0)
            box(b, xx - 5.0, xx + 5.0, y, y + 2.6, z - 2.0, z + 2.0, DRIFT, studs=True)
            for dx in (-4.6, 4.6):
                b.box([xx + dx, y + 4.4, z + 2.6], [0.4, 8.8, 0.4], DRIFT_DARK)
            b.rig("shellback_sail", xx, y + 8.8, z + 2.6, w=10.0, c=colours[k % 6], seed=k)
            for i in range(3):
                b.cyl([xx - 3.0 + i * 3.0, y + 3.2, z], [1.6, 1.2, 1.6],
                      ("#c8c8d8", "#e8a060", "#f2f2e8")[i])
            k += 1


# ===================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """The lip of the shell -- its marginal scutes standing up as a sea
    wall, barnacled -- and the open ocean all round."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, WALL_H, SCUTES[2])
    rng = random.Random(0x5EA)
    for sz in (-1, 1):
        for i in range(30):
            x = -hx - m + (i + 0.5) * (2 * (hx + m)) / 30
            box(b, x - 7.0, x + 7.0, WALL_H, WALL_H + 1.5, *sorted((sz * (hz + m), sz * (hz + 3.0))),
                SCUTES[4 + i % 3], collide=False)
    for sx in (-1, 1):
        for i in range(22):
            z = -hz + (i + 0.5) * (2 * hz) / 22
            box(b, *sorted((sx * (hx + m), sx * (hx + 3.0))), WALL_H, WALL_H + 1.5, z - 7.0, z + 7.0,
                SCUTES[4 + i % 3], collide=False)
    # barnacles crusting the lip's inner face, out of reach
    for k in range(40):
        side = rng.choice(("x", "z"))
        if side == "x":
            sx = rng.choice((-1, 1))
            z = rng.uniform(-hz + 10.0, hz - 10.0)
            b.sphere([sx * (hx + 0.6), rng.uniform(10.0, 14.0), z], [2.4, 2.4, 2.4], BARNACLE,
                     collide=False)
        else:
            sz = rng.choice((-1, 1))
            x = rng.uniform(-hx + 10.0, hx - 10.0)
            b.sphere([x, rng.uniform(10.0, 14.0), sz * (hz + 0.6)], [2.4, 2.4, 2.4], BARNACLE,
                     collide=False)
    # the sea, out to the horizon, and the turtle's body under it
    far = 1400.0
    for x0, x1, z0, z1 in ((-far, far, hz + m, BAND), (-far, far, -BAND, -hz - m),
                           (-far, -hx - m, -hz - m, hz + m), (hx + m, far, -hz - m, hz + m)):
        box(b, x0, x1, -1.4, -1.0, z0, z1, SEA, collide=False, material="glass", alpha=0.8)
    b.sphere([0.0, -16.0, 0.0], [760.0, 30.0, 560.0], "#3a5a2a", collide=False)
    for sx in (-1, 1):
        b.sphere([sx * 120.0, -2.6, hz + 300.0], [90.0, 16.0, 60.0], "#e8d8a0", collide=False)
        b.sphere([sx * 120.0, 4.0, hz + 300.0], [40.0, 20.0, 30.0], "#4a9a4a", collide=False)


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    hx, hz = HALF
    b.rig("shellback_head", 0.0, 0.0, hz + 90.0, s=2.6)
    b.rig("shellback_tail", 0.0, 0.0, -hz - 30.0)
    for h in halves(b):
        b.rig("shellback_flipper", h.x(hx + 60.0), 2.0, 86.0, side=h.sx, front=1, phase=0.0)
        b.rig("shellback_flipper", h.x(hx + 40.0), 2.0, -130.0, side=h.sx, front=0, phase=1.6)
        b.rig("shellback_dolphins", h.x(hx + 140.0), 0.0, -20.0, seed=h.sx * 3.0)
        b.rig("shellback_crab", h.x(hx - 2.0), WALL_H, 0.0, seed=h.sx * 2.0, span=300.0)
        b.rig("shellback_gulls", h.x(200.0), 30.0, 0.0, n=6, r=70.0)
    b.rig("shellback_sea", 0.0, -1.0, 0.0, hx=hx + 16.0, hz=hz + 16.0)
    b.rig("shellback_whale", -520.0, -1.0, 380.0, seed=1.0)
    b.rig("shellback_whale", 600.0, -1.0, -300.0, seed=7.0)
    b.rig("shellback_flyfish", 0.0, -1.0, hz + 120.0, seed=2.0)
    b.rig("shellback_towboat", 0.0, -1.0, -hz - 120.0)
    b.rig("shellback_gulls", 0.0, 34.0, 0.0, n=8, r=90.0)
    b.rig("clouds", 0.0, 120.0, 0.0, n=10, r=700.0)
    b.rig("shellback_sigh", 0.0, 10.0, hz + 40.0)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the Lantern Temple"), (0, 196, "the Prow"),
                       (0, -176, "the stern market"), (0, 52, "the Hollow")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG[0], FLAG[1], "the %s harbour hall" % team)
        for x, z, name in ((176, 10, "the Barnacle Chapel"), (166, 150, "the Net Loft"),
                           (292, -40, "the rim walk"), (120, -122, "the kelp pools"),
                           (120, 60, "the costal huts")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-200.0, 70.0, -160.0, -40.0, 10.0, 20.0)
    b.camera(160.0, 50.0, 30.0, 250.0, 0.0, 90.0)
    b.camera(0.0, 80.0, -230.0, 0.0, 14.0, 40.0)
