"""The Tomorrow Fair -- a world's fair of the future as 1964 saw it, at night.

Googie neon on everything: boomerang canopies, starburst signs, palm-shaped
light poles, a monorail looping overhead, searchlights raking the sky.  Both
teams muster under the Pavilion of Tomorrow in the middle -- a flying saucer
on its legs, red out of the west wing beneath it, blue out of the east; the
escalators climb into its ring, where the carousel of progress turns, and
the stairs on up to its roof deck, where the radar turns.  The needle tower
beside it wears a turning restaurant.  Each half runs out along its Avenue
of Nations, past the moon dome, the House of the Future up on its pedestal,
the Fountain of Planets, the ticket booths and the Pavilion of the Atom, to
the flag: red's in the Pavilion of Mars, blue's in the Pavilion of Neptune,
each up on its railed terrace under a planet the size of a house.

Layout (red to the west; mirrored about x = 0)::

    z +184 ..... the monorail's loop .........................................
    z +130   SPACE PARK terraces, rockets, gantry   THE GLOBE    ASTRO-ORBITER
    z  +50   MOON DOME   HOUSE OF THE FUTURE   PAVILION OF THE ATOM (outpost)
    z    0  SAUCER (relay) ==== the Avenue of Nations ==== PAVILION OF MARS (flag)
    z  -21            the people mover's walk, up on its pillars, to the terrace
    z  -54   FOUNTAIN OF PLANETS                 TICKET BOOTHS (outpost)
    z  -96   the skyride's towers ............................ its station
    z -130   TOWER OF LIGHT   the car park deck   THE BANDSHELL   THE GIANT TYRE
    z -184 ..... the monorail's loop .........................................

Lanes: the avenue (the front stair up onto the terrace), the north plaza
(the House's lookout, the Atom, the ramp up the terrace's north side), the
south plaza (the fountain, the booths, the south ramp) with the people
mover's walk above it -- ten up, straight onto the terrace.  Under it all is
the dark ride: its track through neon dioramas of the city of tomorrow, from
under the saucer up through the floor of each pavilion's exhibit hall.
"""
from __future__ import annotations

import math
import random

from . import kit
from .kit import Half, carve, halves, rect, room_walls, slab, strip_light

HALF = (290.0, 200.0)
SKY = {"top": "#060a22", "horizon": "#2a3064", "sun": [0.25, 0.7, 0.4],
       "clouds": 0.12, "tint": "#c8d4ff"}
AMBIENT = "#7c86ac"
GROUND = "#cfc8bc"
FOG = 1000.0
BAND = 790.0     # far scenery keeps within this of the centre along z (the next map is 1600 off)

# ------------------------------------------------------------------ palette
TURQ = "#2ad4c8"
ORANGE = "#ff8a2a"
PINK = "#ff5aa8"
YELLOW = "#ffd23a"
CHROME = "#c8d0d8"
CONCRETE = "#e8e4dc"
TERRAZZO = "#ddd5c9"
KERB = "#a9a397"
TERRAZZO_DARK = "#c4bcb2"
LAWN = "#2f6a44"
HEDGE = "#24563a"
NAVY = "#18204a"
WHITE = "#f4f6f8"
GLASS = "#cfe8ff"
STAIR = "#c8d0d8"
NEONS = (TURQ, PINK, YELLOW, ORANGE)

# ------------------------------------------------------------------ layout
SAUCER_R = 40.0
SAUCER_Y = 22.0
ROOF_R = 24.0
ROOF_Y = 34.0
WING_X = (26.0, 58.0)
WING_Z = 24.0
WING_H = 10.0
TUN_Z = (5.0, 13.0)                    # the dark ride, under the avenue
T_FLOOR = -15.0
DOWN = (4.0, 20.0)                     # its stair down, under the saucer
PLAZA_Y = 2.0
NPLAZA = (64.0, 290.0, 16.0, 78.0)
SPLAZA = (64.0, 290.0, -78.0, -16.0)
AVENUE = (60.0, 226.0, -16.0, 16.0)
MOVER = (78.0, 226.0, -24.0, -18.0)    # the people mover's walk, onto the terrace
MOVER_Y = 10.0
PAV = (226.0, 290.0, -28.0, 28.0)      # the pavilion's terrace
PAV_Y = 10.0
HALL = (236.0, 282.0, -18.0, 18.0)     # its exhibit hall
HALL_H = 14.0
FLAG = (258.0, -6.0)
UP = (246.0, 272.0)                    # the dark ride's stair up into the hall
DOME = (108.0, 50.0)
HOUSE = (160.0, 50.0)
ATOM = (192.0, 222.0, 38.0, 64.0)
BOOTHS = (168.0, 204.0, -66.0, -40.0)
FOUNTAIN = (124.0, -54.0, 16.0)
GLOBE = (0.0, 142.0, 32.0)
CAPSULE = (0.0, 106.0)
BANDSHELL = (0.0, -150.0)
LAGOON = (100.0, 196.0, -168.0, -112.0)   # the Lagoon of Nations, sunk in the south lawns
LAGOON_D = 4.0
ISLE = (148.0, -140.0)
BRIDGE = (170.0, 178.0)
TERR_N = (232.0, 286.0, 40.0, 76.0)    # the Planetarium garden, a terrace by the north ramp
TERR_S = (232.0, 286.0, -76.0, -40.0)  # the Futurama terrace by the south ramp
TERR_Y = 5.0
LAWN_Y = 0.6                           # the lawn beds of the parkland
STATION = (238.0, 262.0, -108.0, -84.0)
SKY_Z = -96.0
ORBITER = (248.0, 124.0)
TYRE = (250.0, -152.0)
LIGHT = (72.0, -150.0)
MONO = (284.0, 184.0)
MONO_Y = 32.0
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
    """A flat board whose face looks along ``facing``; ``x, z`` is the
    plane of its back."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def rod(b, a, c, w, colour, **kw):
    """A bar from point ``a`` to point ``c`` (turned, so decoration)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, phi, 0.0], **kw)


def _placed(b, r):
    """A rectangle of the area's own given to a rig in the world's
    coordinates (the relay's rig() only moves points under q and *_p)."""
    return [r[0] + b.ox, r[1] + b.ox, r[2] + b.oz, r[3] + b.oz]


def disc(b, cx, cz, r, top, thick, colour, band=4.0, holes=(), **kw):
    """A round platform as strips (round enough, and solid where it looks
    solid); returns the strips."""
    out = []
    for piece in kit.ellipse_rects(cx, cz, r, r, band):
        for p in carve(piece, list(holes)):
            slab(b, p, top, thick, colour, **kw)
            out.append(p)
    return out


def kerb_ring(b, pieces, t, y0, y1, colour, **kw):
    """A kerb round the outside of a stack of z-bands (an ellipse_rects
    shape): down both ends of every band, across the steps between bands,
    and over the first and last -- never two kerbs on the same spot."""
    bands = sorted(pieces, key=lambda p: p[2])
    for i, (x0, x1, z0, z1) in enumerate(bands):
        box(b, x0 - t, x0, y0, y1, z0, z1, colour, **kw)
        box(b, x1, x1 + t, y0, y1, z0, z1, colour, **kw)
        if i == 0:
            box(b, x0 - t, x1 + t, y0, y1, z0 - t, z0, colour, **kw)
        if i == len(bands) - 1:
            box(b, x0 - t, x1 + t, y0, y1, z1, z1 + t, colour, **kw)
        if i + 1 < len(bands):
            n0, n1 = bands[i + 1][0], bands[i + 1][1]
            if n0 > x0 + 1e-6:            # the next band is narrower: kerb our top edge
                box(b, x0 - t, n0 - t, y0, y1, z1, z1 + t, colour, **kw)
                box(b, n1 + t, x1 + t, y0, y1, z1, z1 + t, colour, **kw)
            elif n0 < x0 - 1e-6:          # wider: kerb its bottom edge
                box(b, n0 - t, x0 - t, y0, y1, z1 - t, z1, colour, **kw)
                box(b, x1 + t, n1 + t, y0, y1, z1 - t, z1, colour, **kw)


def palm_pole(b, x, z, y, colour, height=10.0):
    """A light pole like a palm: a chrome trunk, neon fronds, a lamp."""
    b.cyl([x, y + height / 2.0, z], [0.7, height, 0.7], CHROME, material="metal")
    top = y + height
    for k in range(6):
        a = k * math.pi / 3.0 + 0.4
        tip = [x + math.sin(a) * 3.8, top - 1.4, z + math.cos(a) * 3.8]
        rod(b, [x, top, z], tip, 0.32, colour, material="neon")
    b.sphere([x, top + 0.2, z], [1.3, 1.3, 1.3], "#fff6e0", collide=False, material="neon")


def starburst(b, x, z, base, top, s, colour):
    """A starburst sign on a chrome pole."""
    b.cyl([x, (base + top - s * 0.3) / 2.0, z], [0.5, top - s * 0.3 - base, 0.5], CHROME,
          material="metal")
    b.add("star", [x, top, z], [s, s, s * 0.25], colour, collide=False, material="neon")
    b.sphere([x, top, z], [s * 0.45, s * 0.45, s * 0.36], CHROME, collide=False, material="metal")


def bubble_car(b, h: Half, x, z, c, y=0.0):
    """A car of tomorrow: a body like a bar of soap under a glass bubble."""
    hbox(h, x - 2.6, x + 2.6, y, y + 1.6, z - 1.6, z + 1.6, c, studs=True)
    b.add("hemi", [h.x(x + 0.3), y + 2.6, z], [3.6, 2.0, 2.8], GLASS, collide=False, alpha=0.5)
    hbox(h, x + 2.6, x + 3.0, y + 0.4, y + 1.2, z - 1.4, z + 1.4, "#e8ecf0")


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Pavilion of Tomorrow", 60.0)
    b.intro = ["The Tomorrow Fair -- a world's fair of the future, the way 1964 saw it, at night.",
               "Muster under the flying saucer; red's flag is in the Pavilion of Mars, blue's in "
               "the Pavilion of Neptune, at the far ends of the Avenues of Nations.",
               "The people mover's walk runs ten up beside each avenue onto the pavilion's "
               "terrace; the dark ride runs under it all, up through the pavilion's floor."]
    b.extra.update({"accent": "#2ad4c8"})
    holes = []
    for h in halves(b):
        holes += [h.r(DOWN[0], DOWN[1], *TUN_Z), h.r(UP[0], UP[1], *TUN_Z), h.r(*LAGOON)]
    kit.ground(b, GROUND, soil="#4a4440", holes=holes, material="")
    _saucer(b)
    _needle(b)
    _globe(b)
    _capsule(b)
    _bandshell(b)
    for h in halves(b):
        _wing(b, h)
        _tunnel(b, h)
        _plazas(b, h)
        _avenue(b, h)
        _dome(b, h)
        _house(b, h)
        _atom(b, h)
        _booths(b, h)
        _fountain(b, h)
        _mover(b, h)
        _pavilion(b, h)
        _space_park(b, h)
        _orbiter(b, h)
        _lagoon(b, h)
        _terraces(b, h)
        _parkland(b, h)
        _skyride(b, h)
        _tyre(b, h)
        _light_tower(b, h)
        _centre(b, h)
    _monorail(b)
    _edge(b)
    _rigs(b)
    _landmarks(b)


# ================================================================== saucer
def _rim(b, strips, y0, y1, colour):
    """Neon round the edge of a disc built as strips."""
    zs = [p[2] for p in strips] + [p[3] for p in strips]
    lo_z, hi_z = min(zs), max(zs)
    for x0, x1, z0, z1 in strips:
        box(b, x0 - 0.3, x0, y0, y1, z0, z1, colour, collide=False, material="neon")
        box(b, x1, x1 + 0.3, y0, y1, z0, z1, colour, collide=False, material="neon")
        if abs(z0 - lo_z) < 1e-6:
            box(b, x0, x1, y0, y1, z0 - 0.3, z0, colour, collide=False, material="neon")
        if abs(z1 - hi_z) < 1e-6:
            box(b, x0, x1, y0, y1, z1, z1 + 0.3, colour, collide=False, material="neon")


def _saucer(b: kit.RelayArea) -> None:
    """The Pavilion of Tomorrow: a saucer on four legs, its floor a ring you
    climb to by escalator, the carousel of progress turning in it, its roof
    deck above with the radar turning on it."""
    strips = disc(b, 0.0, 0.0, SAUCER_R, SAUCER_Y, 2.0, WHITE, studs=True)
    _rim(b, strips, SAUCER_Y - 1.5, SAUCER_Y - 0.5, TURQ)
    b.add("hemi", [0.0, SAUCER_Y - 2.0 - 5.0, 0.0], [2 * SAUCER_R + 2.0, 10.0, 2 * SAUCER_R + 2.0],
          CHROME, collide=False, r=[math.pi, 0.0, 0.0], material="metal")
    b.add("hemi", [0.0, SAUCER_Y - 12.0 - 1.0, 0.0], [10.0, 2.0, 10.0], TURQ, collide=False,
          r=[math.pi, 0.0, 0.0], material="neon")
    for sx in (-1, 1):
        for sz in (-1, 1):
            box(b, *sorted((sx * 18.5, sx * 21.5)), 0.0, SAUCER_Y - 2.0,
                *sorted((sz * 24.5, sz * 27.5)), CHROME, material="metal")
            rod(b, [sx * 26.0, 0.0, sz * 33.0], [sx * 20.0, SAUCER_Y - 2.0, sz * 26.0], 1.0, CHROME,
                material="metal")
    # the ring's roof on its columns, and the roof deck
    roof = disc(b, 0.0, 0.0, ROOF_R, ROOF_Y, 2.0, "#e0e4ec", studs=True)
    _rim(b, roof, ROOF_Y - 1.5, ROOF_Y - 0.5, PINK)
    for k in range(8):
        a = (k + 0.5) * math.pi / 4.0
        b.cyl([math.cos(a) * 20.0, (SAUCER_Y + ROOF_Y - 2.0) / 2.0, math.sin(a) * 20.0],
              [1.6, ROOF_Y - 2.0 - SAUCER_Y, 1.6], CHROME, material="metal")
    strip_light(b, 0.0, 0.0, ROOF_Y - 2.0, 30.0, "x", "#e8f4ff")
    box(b, -2.5, 2.5, ROOF_Y, ROOF_Y + 2.0, -2.5, 2.5, "#8a929c", studs=True)
    b.rig("tomorrow_antenna", 0.0, ROOF_Y + 2.0, 0.0)
    b.rig("tomorrow_progress", 0.0, SAUCER_Y, 0.0, r=12.0)
    # the escalators up into the ring, north and south, each half; the stairs
    # from the ring to the roof deck
    for sx in (-1, 1):
        lo, hi = sorted((sx * 4.0, sx * 12.0))
        for sz in (-1, 1):
            kit.flight(b, "z", sz * 64.0, sz * SAUCER_R, lo, hi, 0.0, SAUCER_Y, "#b8c0c8", fill=0.0,
                       lights=TURQ)
            for x in (lo, hi):
                rod(b, [x, 3.4, sz * 64.0], [x, SAUCER_Y + 3.4, sz * SAUCER_R], 0.4, CHROME,
                    material="metal")
        kit.flight(b, "x", sx * 38.0, sx * 23.0, -3.0, 3.0, SAUCER_Y, ROOF_Y, "#b8c0c8",
                   fill=SAUCER_Y, lights=PINK)


def _needle(b: kit.RelayArea) -> None:
    """The needle tower north of the saucer, its restaurant turning on top
    and its lift capsules running up and down it."""
    disc(b, 0.0, 84.0, 8.0, 1.6, 1.6, CONCRETE, band=2.0, studs=True)
    b.cyl([0.0, 1.6 + 35.0, 84.0], [5.0, 70.0, 5.0], CHROME, material="metal")
    for k in range(3):
        a = k * 2.0 * math.pi / 3.0 + math.pi / 6.0
        rod(b, [math.cos(a) * 6.6, 1.6, 84.0 + math.sin(a) * 6.6],
            [math.cos(a) * 2.2, 44.0, 84.0 + math.sin(a) * 2.2], 1.3, "#e8ecf0")
        rod(b, [math.cos(a) * 2.2, 44.0, 84.0 + math.sin(a) * 2.2],
            [math.cos(a) * 5.0, 66.0, 84.0 + math.sin(a) * 5.0], 1.0, "#e8ecf0")
    b.rig("tomorrow_restaurant", 0.0, 70.0, 84.0, r=14.0)


def _globe(b: kit.RelayArea) -> None:
    """The great steel globe north of the saucer in its round pool, its
    continents and its three orbits."""
    gx, gz, gr = GLOBE
    pool = kit.ellipse_rects(gx, gz, gr, gr * 0.7, 4.0)
    stand = kit.ellipse_rects(gx, gz, 6.0, 6.0, 2.0)
    for piece in pool:
        slab(b, piece, 0.3, 0.3, "#1a4a66")
        for wet in carve(piece, stand):
            kit.water_sheet(b, wet, 0.75, "#3ab8e8", alpha=0.5)
    kerb_ring(b, pool, 1.2, 0.0, 1.0, "#d8d2c6", studs=True)
    disc(b, gx, gz, 6.0, 3.0, 2.7, "#8a9098", band=2.0, studs=True)
    disc(b, gx, gz, 3.0, 9.0, 6.0, "#6a7078", band=2.0)
    b.rig("tomorrow_globe", gx, 30.0, gz, r=16.0)
    b.rig("tomorrow_jets", gx, 0.8, gz, r=gr * 0.62, n=16, h=8.0, rz=0.7)


def _capsule(b: kit.RelayArea) -> None:
    """The time capsule's vault between the needle and the globe: a granite
    plinth, its glass, its plaque (stand on the plaque)."""
    cx, cz = CAPSULE
    box(b, cx - 6.0, cx + 6.0, 0.0, 1.2, cz - 4.0, cz + 4.0, "#5a5660", studs=True)
    for x0, x1, z0, z1 in ((cx - 5.0, cx + 5.0, cz - 3.0, cz - 2.8), (cx - 5.0, cx + 5.0, cz + 2.8, cz + 3.0),
                           (cx - 5.0, cx - 4.8, cz - 2.8, cz + 2.8), (cx + 4.8, cx + 5.0, cz - 2.8, cz + 2.8)):
        box(b, x0, x1, 1.2, 4.4, z0, z1, GLASS, alpha=0.3, material="glass")
    box(b, cx - 2.0, cx + 2.0, 0.0, 0.06, cz - 9.0, cz - 5.0, "#c8a040", collide=False, material="metal")
    b.rig("tomorrow_capsule", cx, 1.2, cz, plaque_p=[cx, 0.0, cz - 7.0])


def _bandshell(b: kit.RelayArea) -> None:
    """The bandshell south of the saucer: its stage under nested arches, the
    seats in terraces rising behind the crowd."""
    cx, cz = BANDSHELL
    zs = cz + 24.0                                     # the stage front
    box(b, -20.0, 20.0, 0.0, 3.0, zs, zs + 10.0, "#e0dcd4", studs=True)
    for i in range(6):
        radius = 26.0 - i * 2.6
        zc = zs + 0.8 + i * 1.5
        n = 14
        colour = (WHITE, "#dfe8ee")[i % 2]
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
            p0 = [radius * math.cos(a0), radius * math.sin(a0), zc]
            p1 = [radius * math.cos(a1), radius * math.sin(a1), zc]
            ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            chord = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + 0.5
            b.box([(p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0, zc], [chord, 1.4, 1.4], colour,
                  r=[0.0, 0.0, ang], collide=False)
            if i == 0:
                inner = radius - 0.9
                q0 = [inner * math.cos(a0), inner * math.sin(a0)]
                q1 = [inner * math.cos(a1), inner * math.sin(a1)]
                b.box([(q0[0] + q1[0]) / 2.0, (q0[1] + q1[1]) / 2.0, zc - 0.5],
                      [chord, 0.4, 0.4], TURQ, r=[0.0, 0.0, ang], collide=False, material="neon")
    # the back of the shell: a half-disc of slats on the stage
    for j in range(10):
        y0, y1 = 3.0 + j * 1.0, 4.0 + j * 1.0
        half = math.floor(math.sqrt(max(0.0, 13.5 ** 2 - y1 ** 2)) * 2.0) / 2.0
        if half < 1.0:
            continue
        box(b, -half, half, y0, y1, zs + 9.0, zs + 10.0, ("#f0f2f4", "#e2eaf0")[j % 2])
    panel(b, 0.0, 1.5, zs, 22.0, 2.0, "z-", NAVY, decal=kit.sign_decal("BANDSHELL", NAVY, YELLOW, 11.0))
    # the seats, rising south
    base = 0.0
    for k in range(5):
        hw = 54.0 - k * 6.0
        za, zb = cz - 30.0, cz + 18.0 - k * 6.0
        box(b, -hw, hw, base, base + 1.6, za, zb, ("#c8c0b4", "#d4ccc0")[k % 2], studs=True)
        base += 1.6
    b.rig("tomorrow_band", 0.0, 3.0, zs + 6.0, n=5)


# ==================================================================== wing
def _wing(b, h: Half) -> None:
    """A wing under the saucer: the team's muster hall, its boomerang canopy
    over the door, neon along its roof."""
    x0, x1 = WING_X
    room_walls(b, h.r(x0, x1, -WING_Z, WING_Z), 2.0, 0.0, WING_H, CONCRETE,
               doors={h.outward: [(-7.0, 7.0, 8.5)],
                      h.inward: [(-20.0, -12.0, 8.5), (12.0, 20.0, 8.5)]})
    hbox(h, x0, x1, WING_H, WING_H + 1.4, -WING_Z, WING_Z, "#38b4ac", studs=True)
    for za, zb in ((-WING_Z - 0.3, -WING_Z), (WING_Z, WING_Z + 0.3)):
        hbox(h, x0, x1, WING_H + 0.3, WING_H + 1.1, za, zb, PINK, collide=False, material="neon")
    # the boomerang canopy over the outer door
    hbox(h, x1, x1 + 6.0, 9.0, 9.6, -12.0, 12.0, ORANGE, studs=True)
    hbox(h, x1 + 6.0, x1 + 6.3, 9.0, 9.6, -12.0, 12.0, YELLOW, collide=False, material="neon")
    for z in (-11.4, 11.4):
        h.box(x1 + 5.4, 4.5, z, 0.6, 9.0, 0.6, CHROME, material="metal")
    strip_light(b, h.x(42.0), 0.0, WING_H, 40.0, "z", "#e8f4ff")
    for i in range(3):
        for zz in (-14.0, 14.0):
            b.muster(h.team, h.x(33.5 + 7.5 * i), 0.0, zz, h.yaw_out)
    h.sign(x1 - 2.36, 8.4, 17.0, 8.0, 2.6, "sign_%s" % h.team, "x+")
    hbox(h, 32.0, 52.0, 0.0, 0.06, -4.0, 4.0, h.colour, collide=False)
    for zz in (-19.5, 19.5):
        hbox(h, 50.2, 53.8, 0.0, 2.4, zz - 1.2, zz + 1.2, "#8a96a8", studs=True)
        h.cone(52.0, 2.4 + 1.6, zz, 1.6, 3.2, 1.6, (ORANGE, TURQ)[zz > 0], collide=False)
    # the dark ride's stairs down, railed, under the saucer; its sign
    for za, zb in ((TUN_Z[0] - 1.0, TUN_Z[0]), (TUN_Z[1], TUN_Z[1] + 1.0)):
        hbox(h, DOWN[0], DOWN[1], 0.0, 2.6, za, zb, CHROME, material="metal")
        hbox(h, DOWN[0] - 1.0, DOWN[0], 0.0, 7.0, za, zb, CHROME, material="metal")
    hbox(h, DOWN[1], DOWN[1] + 1.0, 0.0, 2.6, TUN_Z[0] - 1.0, TUN_Z[1] + 1.0, CHROME, material="metal")
    panel(b, h.x(DOWN[0]), 8.0, (TUN_Z[0] + TUN_Z[1]) / 2.0, 10.0, 2.0, h.inward, NAVY,
          decal=kit.sign_decal("DARK RIDE", NAVY, PINK, 5.0), d=1.0, collide=True)


# ================================================================== tunnel
def _tunnel(b, h: Half) -> None:
    """The dark ride: down from under the saucer, along its track through
    neon dioramas of the city of tomorrow, up into the pavilion."""
    z0, z1 = TUN_Z
    h.flight_x(DOWN[0], DOWN[1], z0, z1, 0.0, T_FLOOR, "#4a4e5a", fill=T_FLOOR - 1.0, lights=TURQ)
    h.slab(DOWN[1], UP[0], z0, z1, T_FLOOR, 1.0, "#2a2e3a", studs=True)
    for za, zb in ((z0 - 1.0, z0), (z1, z1 + 1.0)):
        hbox(h, DOWN[0], UP[1], T_FLOOR - 1.0, -6.0, za, zb, "#1a1e2a")
    hbox(h, DOWN[1], UP[0], T_FLOOR, T_FLOOR + 0.12, 8.6, 9.4, CHROME, collide=False, material="metal")
    for za, zb, c in ((z0, z0 + 0.4, PINK), (z1 - 0.4, z1, TURQ)):
        hbox(h, DOWN[1], UP[0], T_FLOOR, T_FLOOR + 0.1, za, zb, c, collide=False, material="neon")
    for k, x in enumerate(range(34, int(UP[0]) - 10, 20)):
        side, facing = ((z1, "z-"), (z0, "z+"))[k % 2]
        panel(b, h.x(float(x)), -10.5, side, 14.0, 6.0, facing, NAVY, decal="tomorrow_city")
        strip_light(b, h.x(float(x)), (z0 + z1) / 2.0, -6.0, 8.0, "x", NEONS[k % 4])
    h.flight_x(UP[0], UP[1], z0, z1, T_FLOOR, PAV_Y, "#4a4e5a", fill=T_FLOOR - 1.0, lights=TURQ)
    b.rig("tomorrow_darkride", h.x(130.0), T_FLOOR, 9.0, x0=h.x(24.0), x1=h.x(UP[0] - 4.0))


# ================================================================== plazas
def _plazas(b, h: Half) -> None:
    """The plazas a step up either side of the avenue, out to the fair's
    end round the pavilion's terrace."""
    pav = h.r(*PAV)
    fx, fz, fr = FOUNTAIN
    pool = kit.ellipse_rects(h.x(fx), fz, fr, fr, 4.0)
    for area, cut in ((h.r(*NPLAZA), [pav]), (h.r(*SPLAZA), [pav] + pool)):
        for piece in carve(area, cut):
            slab(b, piece, PLAZA_Y - 0.4, PLAZA_Y - 0.4, KERB)
            slab(b, piece, PLAZA_Y, 0.4, TERRAZZO, studs=True)
    # lawns in hedges on the plazas
    for x0, x1, z0, z1 in ((66.0, 84.0, 22.0, 72.0), (66.0, 100.0, -74.0, -32.0)):
        hbox(h, x0 + 1.2, x1 - 1.2, PLAZA_Y, PLAZA_Y + 0.06, z0 + 1.2, z1 - 1.2, LAWN, collide=False,
             material="grass")
        room_walls(b, h.r(x0, x1, z0, z1), 1.2, PLAZA_Y, PLAZA_Y + 1.6, HEDGE, studs=True,
                   doors={h.inward: [((z0 + z1) / 2.0 - 3.0, (z0 + z1) / 2.0 + 3.0, PLAZA_Y + 1.6)]})
    starburst(b, h.x(75.0), 47.0, PLAZA_Y, PLAZA_Y + 16.0, 6.0, ORANGE)
    starburst(b, h.x(83.0), -53.0, PLAZA_Y, PLAZA_Y + 14.0, 5.0, TURQ)
    for x, z, c in ((140.0, 72.0, YELLOW), (184.0, 26.0, PINK), (160.0, -72.0, PINK),
                    (150.0, -34.0, ORANGE)):
        starburst(b, h.x(x), z, PLAZA_Y, PLAZA_Y + 12.0, 4.4, c)
    for x, z in ((100.0, 22.0), (176.0, 72.0), (106.0, -34.0), (220.0, -72.0), (214.0, 40.0)):
        palm_pole(b, h.x(x), z, PLAZA_Y, NEONS[int(x + z) % 4])
    _stand(b, h, 150.0, -74.0, "WAFFLES", PINK)
    # boomerangs set in the terrazzo; trees in round planters; benches
    for x, z, yaw, c in ((120.0, 21.0, 0.25, PINK), (168.0, 24.0, -0.4, TURQ), (200.0, 72.0, 0.5, YELLOW),
                         (156.0, -56.0, 0.3, TURQ), (214.0, -60.0, -0.6, PINK), (120.0, -31.0, 0.1, YELLOW)):
        boomerang(b, h.x(x), z, PLAZA_Y, 1.0, c, h.sx * yaw)
    for x, z in ((186.0, 72.0), (210.0, 72.0), (160.0, -62.0), (212.0, -46.0), (224.0, -62.0)):
        h.cyl(x, PLAZA_Y + 0.6, z, 3.4, 1.2, 3.4, "#5a6a7a", studs=True)
        lolly(b, h.x(x), z, PLAZA_Y + 1.2, 0.9, "#3a7a4a")
    for x, z, along in ((128.0, -36.0, "x"), (180.0, 70.0, "x"), (226.0, 22.0, "z")):
        kit.bench(b, h.x(x), z, along=along, colour="#ff8a6a", y=PLAZA_Y)


def boomerang(b, x, z, y, s, colour, yaw):
    """A boomerang set flush in the paving: two bars from one corner."""
    for k in (-1, 1):
        a = yaw + k * 0.55
        b.box([x + math.sin(a) * 2.6 * s, y + 0.03, z + math.cos(a) * 2.6 * s], [1.3 * s, 0.06, 5.6 * s], colour,
              r=[0.0, a, 0.0], collide=False)


def _stand(b, h: Half, x, z, name, c, y=PLAZA_Y) -> None:
    """A food stand: a counter, a boomerang roof on chrome legs, a sign."""
    hbox(h, x - 4.0, x + 4.0, y, y + 3.2, z - 2.0, z + 2.0, WHITE, studs=True)
    hbox(h, x - 4.2, x + 4.2, y + 3.2, y + 3.6, z - 2.2, z + 2.2, c)
    hbox(h, x - 6.0, x + 6.0, y + 8.8, y + 9.4, z - 4.0, z + 4.0, c, studs=True)
    for dx in (-5.4, 5.4):
        h.box(x + dx, y + 4.4, z, 0.6, 8.8, 0.6, CHROME, material="metal")
    panel(b, h.x(x), y + 9.4 + 0.9, z - 0.3, 11.0, 1.8, "z-", NAVY,
          decal=kit.sign_decal(name, NAVY, c, 11.0 / 1.8), d=0.6, collide=True)


# ================================================================== avenue
def _avenue(b, h: Half) -> None:
    """The Avenue of Nations: a pink stripe down it, planters, palm-poles,
    the nations' flags along the north plaza, the arch at its head."""
    hbox(h, 60.0, 212.0, 0.0, 0.06, -2.0, 2.0, PINK, collide=False)
    for zz in (-9.0, 9.0):
        hbox(h, 60.0, 212.0, 0.0, 0.06, zz - 0.3, zz + 0.3, TURQ, collide=False)
    for x in (80.0, 108.0, 136.0, 164.0, 192.0):
        for zs in (-1, 1):
            z0, z1 = sorted((zs * 12.6, zs * 15.4))
            hbox(h, x - 4.0, x + 4.0, 0.0, 1.2, z0, z1, "#5a6a7a", studs=True)
            for dx in (-2.0, 2.0):
                h.sphere(x + dx, 1.2 + 1.0, zs * 14.0, 2.6, 2.0, 2.2, LAWN, collide=False)
    for x in (94.0, 122.0, 150.0, 178.0, 206.0):
        for zs in (-1, 1):
            palm_pole(b, h.x(x), zs * 14.0, 0.0, NEONS[(int(x) // 28 + (zs > 0)) % 4])
    xs = [70.0 + 14.0 * k for k in range(11)]
    for x in xs:
        h.cyl(x, PLAZA_Y + 7.0, 17.6, 0.4, 14.0, 0.4, "#e8ecf0", material="metal")
        h.sphere(x, PLAZA_Y + 14.3, 17.6, 0.7, 0.7, 0.7, YELLOW, collide=False, material="metal")
    b.rig("tomorrow_nations", h.x(140.0), PLAZA_Y + 13.6, 17.6, xs=[h.x(x) for x in xs], seed=h.sx)
    # the arch at the head of the avenue
    for zs in (-1, 1):
        z0, z1 = sorted((zs * 16.5, zs * 18.5))
        hbox(h, 61.0, 63.0, 0.0, 20.0, z0, z1, WHITE, studs=True)
        h.sphere(62.0, 21.0, zs * 17.5, 2.0, 2.0, 2.0, ORANGE, collide=False, material="neon")
        rod(b, [h.x(62.0), 20.0, zs * 17.5], [h.x(62.0), 26.0, 0.0], 1.2, TURQ, material="neon")
    panel(b, h.x(62.0), 17.2, 0.0, 33.0, 3.0, h.inward, NAVY,
          decal=kit.sign_decal("AVENUE OF NATIONS", NAVY, YELLOW, 11.0), d=0.6)
    panel(b, h.x(62.0), 17.2, 0.0, 33.0, 3.0, h.outward, NAVY,
          decal=kit.sign_decal("PAVILION OF TOMORROW", NAVY, TURQ, 11.0), d=0.6)


# ==================================================================== dome
def _dome(b, h: Half) -> None:
    """The moon dome: a white drum and its dome on a stepped round base, the
    lunar module on its stand beside it."""
    cx, cz = DOME
    disc(b, h.x(cx), cz, 24.0, PLAZA_Y + 1.5, 1.5, "#d0d4dc", band=4.0, studs=True)
    disc(b, h.x(cx), cz, 21.0, PLAZA_Y + 3.0, 1.5, "#e0e4ea", band=4.0, studs=True)
    h.cyl(cx, PLAZA_Y + 3.0 + 5.0, cz, 34.0, 10.0, 34.0, WHITE)
    h.cyl(cx, PLAZA_Y + 3.0 + 8.6, cz, 34.4, 0.8, 34.4, TURQ, collide=False, material="neon")
    b.add("hemi", [h.x(cx), PLAZA_Y + 13.0 + 8.0, cz], [36.0, 16.0, 36.0], "#e8ecf4", collide=False)
    b.add("hemi", [h.x(cx), PLAZA_Y + 29.0 + 1.0, cz], [6.0, 2.0, 6.0], YELLOW, collide=False,
          material="neon")
    panel(b, h.x(cx), PLAZA_Y + 7.0, cz - 17.0, 6.0, 4.0, "z-", "#2a3050",
          decal=kit.sign_decal("MOON", "#2a3050", YELLOW, 1.5), collide=True)
    # the lander's stand; the sign
    disc(b, h.x(132.0), 72.0, 5.0, PLAZA_Y + 1.2, 1.2, "#8a909a", band=2.0, studs=True)
    b.rig("tomorrow_lander", h.x(132.0), PLAZA_Y + 1.2, 72.0)
    hbox(h, 107.0, 109.0, PLAZA_Y, PLAZA_Y + 9.0, 22.0, 24.0, WHITE, studs=True)
    panel(b, h.x(108.0), PLAZA_Y + 7.6, 22.0, 9.0, 2.4, "z-", NAVY,
          decal=kit.sign_decal("TO THE MOON", NAVY, YELLOW, 3.75), d=0.4)


# =================================================================== house
def _house(b, h: Half) -> None:
    """The House of the Future, up on its pedestal: four plastic wings in a
    cross, glass at their ends, a stair up its side -- a lookout over the
    avenue and the north plaza."""
    hx, hz = HOUSE
    y0 = 14.0
    hbox(h, hx - 4.0, hx + 4.0, PLAZA_Y, y0, hz - 4.0, hz + 4.0, WHITE)
    wings = ((hx - 6.0, hx + 6.0, hz - 6.0, hz + 6.0), (hx - 18.0, hx - 6.0, hz - 4.0, hz + 4.0),
             (hx + 6.0, hx + 18.0, hz - 4.0, hz + 4.0), (hx - 4.0, hx + 4.0, hz + 6.0, hz + 16.0),
             (hx - 4.0, hx + 4.0, hz - 16.0, hz - 6.0))
    for x0, x1, z0, z1 in wings:
        hbox(h, x0, x1, y0, y0 + 1.0, z0, z1, "#f2f2f6", studs=True)
        hbox(h, x0, x1, y0 + 7.0, y0 + 8.0, z0, z1, "#f8f8fb")
    for x0, x1, z0, z1 in ((hx - 18.0, hx - 17.6, hz - 4.0, hz + 4.0),
                           (hx + 17.6, hx + 18.0, hz - 4.0, hz + 4.0),
                           (hx - 4.0, hx + 4.0, hz + 15.6, hz + 16.0),
                           (hx - 4.0, hx + 4.0, hz - 16.0, hz - 15.6)):
        hbox(h, x0, x1, y0 + 1.0, y0 + 7.0, z0, z1, GLASS, alpha=0.35, material="glass")
    # neon along the roof's edges; posts at the wings' ends
    for x0, x1, z0, z1 in wings[1:3]:
        for za, zb in ((z0 - 0.3, z0), (z1, z1 + 0.3)):
            hbox(h, x0, x1, y0 + 7.2, y0 + 7.8, za, zb, PINK, collide=False, material="neon")
    for x0, x1, z0, z1 in wings[3:]:
        for xa, xb in ((x0 - 0.3, x0), (x1, x1 + 0.3)):
            hbox(h, xa, xb, y0 + 7.2, y0 + 7.8, z0, z1, TURQ, collide=False, material="neon")
    for x, z in ((hx - 17.0, hz - 3.4), (hx - 17.0, hz + 3.4), (hx + 17.0, hz - 3.4), (hx + 17.0, hz + 3.4),
                 (hx - 3.4, hz + 15.0), (hx + 3.4, hz + 15.0), (hx - 3.4, hz - 15.0), (hx + 3.4, hz - 15.0)):
        h.cyl(x, y0 + 4.0, z, 0.5, 6.0, 0.5, CHROME, material="metal")
    # the kitchen of tomorrow
    h.cyl(hx, y0 + 1.6, hz, 3.0, 1.2, 3.0, "#ff8a6a")
    hbox(h, hx + 3.0, hx + 5.0, y0 + 1.0, y0 + 3.0, hz - 5.4, hz - 3.6, "#e8e8ee", studs=True)
    panel(b, h.x(hx), PLAZA_Y + 8.0, hz - 4.0, 7.6, 2.0, "z-", NAVY,
          decal=kit.sign_decal("HOUSE OF THE FUTURE", NAVY, PINK, 3.8))
    h.flight_x(140.0, hx - 4.0, 36.0, 42.0, PLAZA_Y, y0 + 1.0, STAIR, fill=PLAZA_Y, lights=PINK)


# ================================================================ outposts
def _atom(b, h: Half) -> None:
    """The Pavilion of the Atom, its nucleus and electrons wheeling over its
    roof -- an outpost."""
    x0, x1, z0, z1 = ATOM
    y = PLAZA_Y
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    room_walls(b, h.r(x0, x1, z0, z1), 1.6, y, y + 10.0, CONCRETE,
               doors={h.inward: [(44.0, 58.0, y + 8.0)], h.outward: [(44.0, 58.0, y + 8.0)],
                      "z-": [(*h.xs(200.0, 214.0), y + 8.0)]})
    hbox(h, x0 - 1.0, x1 + 1.0, y + 10.0, y + 11.4, z0 - 1.0, z1 + 1.0, NAVY, studs=True)
    hbox(h, x0 - 1.0, x1 + 1.0, y + 10.3, y + 11.1, z0 - 1.3, z0 - 1.0, TURQ, collide=False,
         material="neon")
    hbox(h, x0 - 1.0, x1 + 1.0, y + 10.3, y + 11.1, z1 + 1.0, z1 + 1.3, TURQ, collide=False,
         material="neon")
    strip_light(b, h.x(cx), cz, y + 10.0, 24.0, "x", "#dff4ff")
    for dx in (-7.0, 7.0):
        b.outpost(h.team, h.x(cx + dx), y, 51.0, h.yaw_in)
    panel(b, h.x(cx), y + 11.0, z0, 14.0, 1.6, "z-", NAVY, decal=kit.sign_decal("THE ATOM", NAVY, TURQ, 8.75))
    h.cyl(cx, y + 3.0, 59.0, 4.0, 2.0, 4.0, "#5a6270")
    h.cyl(cx, y + 6.0, 59.0, 2.4, 4.0, 2.4, "#2ad4c8", material="neon")
    h.cyl(cx, y + 11.4 + 2.0, cz, 1.2, 4.0, 1.2, CHROME, material="metal")
    b.rig("tomorrow_atom", h.x(cx), y + 22.0, cz, r=7.0)


def _booths(b, h: Half) -> None:
    """The ticket booths under their canopy, turnstiles in front, the
    picturephone on the roof -- the other outpost."""
    x0, x1, z0, z1 = BOOTHS
    y = PLAZA_Y
    hbox(h, x0, x1, y + 10.0, y + 10.8, z0, z1, ORANGE, studs=True)
    hbox(h, x0, x1, y + 10.1, y + 10.7, z1, z1 + 0.3, YELLOW, collide=False, material="neon")
    for x in (x0 + 1.0, x1 - 1.0):
        for z in (z0 + 1.0, z1 - 1.0):
            h.box(x, y + 5.0, z, 0.8, 10.0, 0.8, CHROME, material="metal")
    for x in (174.0, 186.0, 198.0):
        hbox(h, x - 2.4, x + 2.4, y, y + 5.0, z0 + 2.0, z0 + 6.0, WHITE)
        hbox(h, x - 2.6, x + 2.6, y + 5.0, y + 5.6, z0 + 1.8, z0 + 6.2, PINK, studs=True)
        panel(b, h.x(x), y + 3.4, z0 + 6.0, 3.4, 2.0, "z+", "#cfe8ff", material="glass", alpha=0.7)
    for x in range(172, 200, 5):
        h.box(float(x), y + 1.6, -43.0, 1.0, 3.2, 1.0, CHROME, material="metal")
    for dx in (-6.0, 6.0):
        b.outpost(h.team, h.x(186.0 + dx), y, -50.0, h.yaw_in)
    panel(b, h.x((x0 + x1) / 2.0), y + 10.8 + 1.2, z1 - 0.8, 14.0, 2.4, "z+", NAVY,
          decal=kit.sign_decal("TICKETS", NAVY, YELLOW, 5.8), d=0.4, collide=True)
    b.rig("tomorrow_picturephone", h.x(186.0), y + 10.8, -54.0)


# ================================================================ fountain
def _fountain(b, h: Half) -> None:
    """The Fountain of Planets: a round pool sunk below the plaza, planets
    on their stems, the jets dancing round them."""
    fx, fz, fr = FOUNTAIN
    for piece in kit.ellipse_rects(h.x(fx), fz, fr, fr, 4.0):
        slab(b, piece, 0.3, 0.3, "#155a78")
        kit.water_sheet(b, piece, 1.3, "#3ac8e8", alpha=0.5)
    for k, (dx, dz, s, c) in enumerate(((0.0, 0.0, 6.0, "#ffb040"), (8.0, 4.0, 2.6, "#c8402a"),
                                        (-7.0, 6.0, 3.0, "#5a8ad8"), (5.0, -8.0, 3.6, "#d8b070"),
                                        (-8.0, -5.0, 2.2, "#8ad8d0"))):
        hgt = 5.0 if k == 0 else 2.6 + k * 0.9
        h.cyl(fx + dx, 0.3 + hgt / 2.0, fz + dz, 0.6, hgt, 0.6, CHROME, material="metal")
        h.sphere(fx + dx, 0.3 + hgt + s / 2.0 - 0.1, fz + dz, s, s, s, c, collide=False)
    b.rig("tomorrow_jets", h.x(fx), 1.3, fz, r=fr - 2.5, n=12, h=6.0, rz=1.0)


# =================================================================== mover
def _mover(b, h: Half) -> None:
    """The people mover's walk: a deck on pillars beside the avenue, glass
    rails, its stairs, straight onto the pavilion's terrace; the cars run
    on the rail along its avenue side."""
    x0, x1, z0, z1 = MOVER
    hbox(h, x0, x1, MOVER_Y - 1.0, MOVER_Y, z0, z1, "#e8ecf0", studs=True)
    hbox(h, x0, x1, MOVER_Y, MOVER_Y + 1.2, z1 - 0.4, z1, GLASS, alpha=0.4, material="glass")
    for a, c in ((x0, 138.0), (144.0, x1)):
        hbox(h, a, c, MOVER_Y, MOVER_Y + 1.2, z0, z0 + 0.4, GLASS, alpha=0.4, material="glass")
    hbox(h, x0, x1, MOVER_Y - 1.0, MOVER_Y - 0.4, z1, z1 + 2.6, CHROME, collide=False, material="metal")
    hbox(h, x0, x1, MOVER_Y - 0.9, MOVER_Y - 0.5, z0 - 0.3, z0, PINK, collide=False, material="neon")
    for x in range(88, 222, 20):
        h.cyl(float(x), (PLAZA_Y + MOVER_Y - 1.0) / 2.0, (z0 + z1) / 2.0, 1.4, MOVER_Y - 1.0 - PLAZA_Y,
              1.4, CHROME, material="metal")
    h.flight_x(x0 - 10.0, x0, z0 + 0.4, z1 - 0.4, PLAZA_Y, MOVER_Y, STAIR, fill=PLAZA_Y, lights=TURQ)
    h.flight_z(-38.0, z0, 138.0, 144.0, PLAZA_Y, MOVER_Y, STAIR, fill=PLAZA_Y, lights=TURQ)
    b.rig("tomorrow_mover", h.x((x0 + x1) / 2.0), MOVER_Y - 0.4, z1 + 1.3, x0=h.x(x0 + 3.0),
          x1=h.x(x1 - 3.0))


# ================================================================ pavilion
def _pavilion(b, h: Half) -> None:
    """The flag's pavilion -- Mars for red, Neptune for blue: up on its
    railed terrace by the front stair, the ramps up its sides or the mover's
    walk, the exhibit hall under its dome, the rocket by the flag, the dark
    ride's stair up through the floor, and the planet hung over it all."""
    x0, x1, z0, z1 = PAV
    slot = [h.r(UP[0], UP[1], *TUN_Z)]
    for piece in carve(h.r(x0, x1, z0, z1), slot):
        slab(b, piece, PAV_Y - 0.5, PAV_Y - 0.5, "#b8b4c8")
        slab(b, piece, PAV_Y, 0.5, TERRAZZO_DARK, studs=True)
    for za, zb in ((z0 - 0.3, z0), (z1, z1 + 0.3)):
        hbox(h, 256.0, x1, PAV_Y - 1.6, PAV_Y - 1.0, za, zb, h.neon, collide=False, material="neon")
    h.flight_x(212.0, x0, -8.0, 8.0, 0.0, PAV_Y, STAIR, fill=0.0, lights=h.neon)
    for za, zb in ((z1, z1 + 6.0), (z0 - 6.0, z0)):
        h.flight_x(212.0, 256.0, za, zb, PLAZA_Y, PAV_Y, STAIR, fill=PLAZA_Y, rise=1.0)
    kit.rails(b, h.r(x0, x1, z0, z1), PAV_Y, h=2.6, c=CHROME, t=0.8, sides=(h.inward, "z-", "z+"),
              gaps={h.inward: [(-8.0, 8.0), (MOVER[2], MOVER[3])],
                    "z-": [h.xs(249.0, 256.0)], "z+": [h.xs(249.0, 256.0)]})
    # the hall
    hx0, hx1, hz0, hz1 = HALL
    y = PAV_Y
    room_walls(b, h.r(hx0, hx1, hz0, hz1), 2.0, y, y + HALL_H, CONCRETE,
               doors={h.inward: [(-6.0, 6.0, y + 9.0)], "z-": [(*h.xs(246.0, 258.0), y + 9.0)],
                      "z+": [(*h.xs(272.0, 280.0), y + 9.0)]})
    hbox(h, hx0 - 1.0, hx1 + 1.0, y + HALL_H, y + HALL_H + 1.4, hz0 - 1.0, hz1 + 1.0, NAVY, studs=True)
    for za, zb in ((hz0 - 1.3, hz0 - 1.0), (hz1 + 1.0, hz1 + 1.3)):
        hbox(h, hx0 - 1.0, hx1 + 1.0, y + HALL_H + 0.3, y + HALL_H + 1.1, za, zb, h.neon,
             collide=False, material="neon")
    b.add("hemi", [h.x((hx0 + hx1) / 2.0), y + HALL_H + 1.4 + 6.0, 0.0], [30.0, 12.0, 30.0],
          "#dde4f0", collide=False)
    name = "MARS" if h.team == "red" else "NEPTUNE"
    kit.board_letters(b, h.x(hx0), y + HALL_H - 2.3, 0.0, name, 3.0, NAVY, h.neon, facing=h.inward,
                      solid=False, depth=0.12)
    # the canopy over the front door on its two columns; the murals
    hbox(h, hx0 - 7.0, hx0, y + 9.2, y + 9.8, -9.0, 9.0, h.colour, studs=True)
    hbox(h, hx0 - 7.3, hx0 - 7.0, y + 9.2, y + 9.8, -9.0, 9.0, h.neon, collide=False, material="neon")
    for zz in (-8.4, 8.4):
        h.box(hx0 - 6.4, y + 4.6, zz, 0.6, 9.2, 0.6, CHROME, material="metal")
    mural = "tomorrow_%s" % ("mars" if h.team == "red" else "neptune")
    panel(b, h.x(254.0), y + 7.0, hz1, 30.0, 9.0, "z+", WHITE, decal=mural)
    panel(b, h.x(269.0), y + 7.0, hz0, 20.0, 9.0, "z-", WHITE, decal=mural)
    strip_light(b, h.x(259.0), 0.0, y + HALL_H, 36.0, "x", "#e8f0ff")
    for zz in (-11.0, 11.0):
        strip_light(b, h.x(259.0), zz, y + HALL_H, 36.0, "x", h.light)
    top = kit.pedestal(b, h.x(FLAG[0]), FLAG[1], y, h.colour, h.neon, base="#8a90a8", wide=12.0,
                       top_w=8.0)
    b.flag(h.team, h.x(FLAG[0]), top, FLAG[1])
    # the rocket in the corner, the display cases, the exhibit boards
    h.cyl(272.0, y + 5.0, -9.0, 5.0, 10.0, 5.0, "#f2f2f6")
    h.cone(272.0, y + 10.0 + 2.0, -9.0, 5.0, 4.0, 5.0, h.colour, collide=False)
    for dx, dz in ((-3.0, 0.0), (3.0, 0.0), (0.0, -3.0), (0.0, 3.0)):
        h.box(272.0 + dx, y + 1.8, -9.0 + dz, 1.0 if dx else 2.0, 3.6, 2.0 if dx else 1.0, h.colour)
    for x, z in ((244.0, -12.0), (266.0, 0.0)):
        hbox(h, x - 2.0, x + 2.0, y, y + 1.6, z - 1.6, z + 1.6, "#3a4058", studs=True)
        h.sphere(x, y + 2.5, z, 1.8, 1.8, 1.8, h.light, collide=False, material="neon")
    words = ("THE RED PLANET", "MARS BASE 1999") if h.team == "red" else ("THE BLUE GIANT",
                                                                         "NEPTUNE 2001")
    for x, word in ((243.0, words[0]), (263.0, words[1])):
        panel(b, h.x(x), y + 7.0, hz0 + 2.0, 10.0, 2.4, "z+", NAVY,
              decal=kit.sign_decal(word, NAVY, h.neon, 4.2))
    # inside: a band of the team's colour round the walls under the ceiling,
    # planets hung over the floor
    ix0, ix1, iz0, iz1 = hx0 + 2.0, hx1 - 2.0, hz0 + 2.0, hz1 - 2.0
    for z, facing in ((iz0, "z+"), (iz1, "z-")):
        panel(b, h.x((ix0 + ix1) / 2.0), y + 12.6, z, ix1 - ix0 - 0.24, 1.2, facing, h.dark)
    for x, facing in ((ix0, h.outward), (ix1, h.inward)):
        panel(b, h.x(x), y + 12.6, 0.0, iz1 - iz0, 1.2, facing, h.dark)
    for x, z, d, c in ((250.0, 10.0, 3.0, "#e8c070"), (266.0, -14.0, 2.4, "#8ad8d0"), (243.0, -2.0, 2.0, "#c8a8e8")):
        h.sphere(x, y + HALL_H - 2.0 - d / 2.0, z, d, d, d, c, collide=False)
        h.box(x, y + HALL_H - 1.0, z, 0.1, 2.0, 0.1, CHROME, collide=False)
    # the dark ride's hole in the floor, railed
    ux0, ux1 = UP
    for za, zb in ((TUN_Z[0] - 1.0, TUN_Z[0]), (TUN_Z[1], TUN_Z[1] + 1.0)):
        hbox(h, ux0, ux1, y, y + 2.6, za, zb, CHROME, material="metal")
    hbox(h, ux0 - 1.0, ux0, y, y + 2.6, TUN_Z[0] - 1.0, TUN_Z[1] + 1.0, CHROME, material="metal")
    kit.banner_mast(b, h.x(218.0), 22.0, PLAZA_Y, 24.0, h.team, h.inward)
    b.rig("tomorrow_planet", h.x(259.0), 54.0, 0.0, team=h.team, r=11.0)


# ============================================================ space park
def _space_park(b, h: Half) -> None:
    """The Space Park north of the plaza, on its landscaped terraces: two
    rockets on their pads, the gantry with its stair to a lookout, a
    capsule on its cradle, satellites on their masts."""
    kit.tier_stack(b, [[h.r(84.0, 204.0, 92.0, 172.0)], [h.r(100.0, 188.0, 104.0, 160.0)]], 0.0,
                   [4.0], [LAWN, "#3a7a50"], material="grass")
    h.flight_z(84.0, 92.0, 136.0, 148.0, 0.0, 4.0, CONCRETE, fill=0.0)
    h.flight_z(96.0, 104.0, 136.0, 148.0, 4.0, 8.0, CONCRETE, fill=4.0)
    h.flight_x(212.0, 204.0, 124.0, 132.0, 0.0, 4.0, CONCRETE, fill=0.0)
    h.flight_x(196.0, 188.0, 112.0, 120.0, 4.0, 8.0, CONCRETE, fill=4.0)
    for x, z, hgt, d, nose in ((120.0, 132.0, 40.0, 6.0, ORANGE), (168.0, 140.0, 30.0, 5.0, TURQ)):
        disc(b, h.x(x), z, d + 2.0, 9.2, 1.2, "#8a909a", band=2.0, studs=True)
        h.cyl(x, 9.2 + hgt / 2.0, z, d, hgt, d, WHITE)
        h.cone(x, 9.2 + hgt + d * 0.75, z, d, d * 1.5, d, nose, collide=False)
        h.cyl(x, 9.2 + hgt * 0.7, z, d + 0.3, 1.0, d + 0.3, NAVY, collide=False)
        for dx, dz in ((-d * 0.6, 0.0), (d * 0.6, 0.0), (0.0, -d * 0.6), (0.0, d * 0.6)):
            h.box(x + dx, 9.2 + 3.0, z + dz, 0.6 if dx else d * 0.5, 6.0, d * 0.5 if dx else 0.6, NAVY)
    # the gantry beside the tall rocket: a red steel tower, a stair, a lookout
    gx0, gx1, gz0, gz1 = 127.0, 135.0, 127.0, 137.0
    hbox(h, gx0, gx1, 25.0, 26.0, gz0, gz1, "#c8402a", studs=True)
    for x in (gx0 + 0.5, gx1 - 0.5):
        for z in (gz0 + 0.5, gz1 - 0.5):
            h.box(x, 8.0 + 8.5, z, 1.0, 17.0, 1.0, "#c8402a")
    kit.rails(b, h.r(gx0, gx1, gz0, gz1), 26.0, h=1.4, c="#c8402a", t=0.5,
              gaps={h.outward: [(129.0, 135.0)]})
    h.flight_x(160.0, gx1, 129.0, 135.0, 8.0, 26.0, "#8a8f96", fill=8.0, lights=ORANGE)
    hbox(h, 123.0, gx0, 23.6, 24.6, 131.0, 133.0, "#c8402a", collide=False)
    for y0 in (14.0, 20.0):
        hbox(h, gx0, gx1, y0, y0 + 0.6, gz0 + 0.5, gz0 + 1.0, "#a8301e", collide=False)
    b.rig("steam", h.x(120.0), 9.2, 132.0, n=6, c="#e8ecf4")
    # the capsule on its cradle, satellites on masts, the sign
    hbox(h, 88.0, 96.0, 4.0, 6.4, 96.0, 104.0, "#6a707a", studs=True)
    h.cone(92.0, 6.4 + 2.2, 100.0, 5.0, 4.4, 5.0, "#2a2e36", collide=False)
    for x, z in ((110.0, 112.0), (180.0, 112.0), (176.0, 156.0)):
        h.cyl(x, 8.0 + 4.0, z, 0.4, 8.0, 0.4, CHROME, material="metal")
        h.sphere(x, 16.6, z, 2.4, 2.4, 2.4, "#c8ccd2", collide=False, material="metal")
    panel(b, h.x(116.0), 2.0, 92.0, 16.0, 2.4, "z-", NAVY,
          decal=kit.sign_decal("SPACE PARK", NAVY, ORANGE, 6.7))


def _orbiter(b, h: Half) -> None:
    """The Astro-Orbiter in the fair's corner: rockets on arms wheeling
    round a column on a round stand."""
    ox, oz = ORBITER
    disc(b, h.x(ox), oz, 11.0, 2.0, 2.0, "#5a6070", band=2.0, studs=True)
    h.cyl(ox, 2.0 + 7.0, oz, 3.0, 14.0, 3.0, CHROME, material="metal")
    h.cyl(ox, 16.4, oz, 4.0, 0.8, 4.0, ORANGE, collide=False, material="neon")
    b.rig("tomorrow_orbiter", h.x(ox), 16.0, oz, r=9.0)


# ================================================================== lagoon
def _lagoon(b, h: Half) -> None:
    """The Lagoon of Nations, sunk in the south lawns: its island and the
    spire on it, the bridge arched over it, steps down at its ends, a kerb
    round it -- and the fountain show playing on it all night."""
    x0, x1, z0, z1 = LAGOON
    d = LAGOON_D
    area = h.r(x0, x1, z0, z1)
    kit.channel(b, area, d, "#103448")
    ix, iz = ISLE
    isle = disc(b, h.x(ix), iz, 6.0, 0.0, d, "#d8d2c6", band=2.0, studs=True)
    bx0, bx1 = BRIDGE
    dry = isle + [h.r(bx0, bx1, z1 - 6.0, z1), h.r(bx0, bx1, z0, z0 + 6.0),
                  h.r(x0, x0 + 4.0, -146.0, -134.0), h.r(x1 - 4.0, x1, -146.0, -134.0)]
    for wet in carve(area, dry):
        kit.water_sheet(b, wet, -1.0, "#2a7aa8", alpha=0.55)
    # the spire on the island
    h.cyl(ix, 8.0, iz, 1.6, 16.0, 1.6, CHROME, material="metal")
    for k, yy in enumerate((6.6, 10.2, 13.8)):
        h.cyl(ix, yy, iz, 4.6 - k, 0.4, 4.6 - k, NEONS[k], collide=False, material="neon")
    h.sphere(ix, 16.8, iz, 2.0, 2.0, 2.0, YELLOW, collide=False, material="neon")
    # the bridge, stepping up over the water and down again
    for near, far in ((z1, z1 - 6.0), (z0, z0 + 6.0)):
        h.flight_z(near, far, bx0, bx1, 0.0, 3.0, STAIR, fill=-d, rise=1.5)
    h.slab(bx0, bx1, z0 + 6.0, z1 - 6.0, 3.0, 0.6, "#e8e4dc", studs=True)
    for xa, xb in ((bx0, bx0 + 0.4), (bx1 - 0.4, bx1)):
        hbox(h, xa, xb, 3.0, 4.2, z0 + 6.0, z1 - 6.0, GLASS, alpha=0.35, material="glass")
    for xa, xb in ((bx0 - 0.3, bx0), (bx1, bx1 + 0.3)):
        hbox(h, xa, xb, 2.5, 2.9, z0 + 6.0, z1 - 6.0, PINK, collide=False, material="neon")
    # steps down for anyone in the water, and the kerb round it all
    for near, far in ((x0, x0 + 4.0), (x1, x1 - 4.0)):
        h.flight_x(near, far, -146.0, -134.0, 0.0, -2.0, STAIR, fill=-d)
    room_walls(b, h.r(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 1.0, 0.0, 1.2, "#d8d2c6", studs=True,
               doors={"z+": [h.xs(bx0, bx1) + (1.2,)], "z-": [h.xs(bx0, bx1) + (1.2,)],
                      h.inward: [(-146.0, -134.0, 1.2)], h.outward: [(-146.0, -134.0, 1.2)]})
    b.rig("tomorrow_lagoon", h.x((x0 + x1) / 2.0), -1.0, (z0 + z1) / 2.0,
          area=_placed(b, h.r(x0 + 3.0, x1 - 3.0, z0 + 3.0, z1 - 3.0)), isle_p=[h.x(ix), 0.0, iz],
          seed=h.sx)
    kit.board_letters(b, h.x(130.0), 0.6, z1 + 1.0, "LAGOON OF NATIONS", 1.0, NAVY, TURQ, facing="z+",
                      solid=False, depth=0.12)


# ================================================================ terraces
def _terraces(b, h: Half) -> None:
    """Two terraces a few steps up beside the pavilion's ramps: the
    Planetarium garden to the north, its orrery turning; the Futurama
    terrace to the south, the car of tomorrow turning on its table."""
    for (x0, x1, z0, z1), zs in ((TERR_N, 1), (TERR_S, -1)):
        slab(b, h.r(x0, x1, z0, z1), TERR_Y, TERR_Y - PLAZA_Y, "#d8d0c4", studs=True)
        h.flight_x(222.0, x0, *sorted((zs * 66.0, zs * 74.0)), PLAZA_Y, TERR_Y, STAIR, fill=PLAZA_Y,
                   lights=TURQ)
        h.flight_z(zs * 34.0, zs * 40.0, 262.0, 274.0, PLAZA_Y, TERR_Y, STAIR, fill=PLAZA_Y,
                   lights=TURQ)
        edge = zs * 40.0
        for xa, xb in ((x0, 262.0), (274.0, x1)):
            hbox(h, xa, xb, TERR_Y - 1.2, TERR_Y - 0.6, *sorted((edge, edge - zs * 0.1)), PINK,
                 collide=False, material="neon")
        for x, z in ((282.0, zs * 44.0), (282.0, zs * 72.0)):
            palm_pole(b, h.x(x), z, TERR_Y, NEONS[int(x + abs(z)) % 4])
        starburst(b, h.x(238.0), zs * 46.0, TERR_Y, TERR_Y + 12.0, 4.4, (TURQ, YELLOW)[zs < 0])
        word = "PLANETARIUM" if zs > 0 else "FUTURAMA"
        kit.board_letters(b, h.x(x0), PLAZA_Y + 1.5, zs * 53.0, word, 2.2, NAVY, (YELLOW, TURQ)[zs < 0],
                          facing=h.inward, solid=False, depth=0.12)
    # the orrery on its stand; the burger stand
    disc(b, h.x(262.0), 58.0, 8.0, TERR_Y + 0.8, 0.8, "#3a4058", band=2.0, studs=True)
    h.cyl(262.0, TERR_Y + 0.8 + 3.0, 58.0, 1.2, 6.0, 1.2, CHROME, material="metal")
    b.rig("tomorrow_orrery", h.x(262.0), TERR_Y + 6.8, 58.0, r=7.0)
    _stand(b, h, 244.0, 70.0, "ROCKET BURGERS", ORANGE, y=TERR_Y)
    # the turntable and the cars of tomorrow; the soda stand
    disc(b, h.x(262.0), -58.0, 9.0, TERR_Y + 0.8, 0.8, "#3a4058", band=2.0, studs=True)
    b.rig("tomorrow_turntable", h.x(262.0), TERR_Y + 0.8, -58.0, r=8.0)
    for x, z, c in ((240.0, -48.0, PINK), (280.0, -47.0, TURQ)):
        bubble_car(b, h, x, z, c, y=TERR_Y)
    _stand(b, h, 244.0, -70.0, "SODA POP", TURQ, y=TERR_Y)


# =============================================================== parkland
NORTH_BED = (36.0, 290.0, 82.0, 200.0)
SOUTH_BED = (58.0, 290.0, -200.0, -82.0)
MID_BED = (24.0, 58.0, -112.0, -84.0)


def lolly(b, x, z, y, s=1.0, leaf="#2e6a46"):
    """A lollipop tree: a thin trunk, a round head."""
    b.cyl([x, y + 3.0 * s, z], [0.9 * s, 6.0 * s, 0.9 * s], "#5a4a3e")
    b.sphere([x, y + 8.2 * s, z], [6.4 * s, 5.6 * s, 6.4 * s], leaf, collide=False)


def poplar(b, x, z, y, s=1.0, leaf="#24543a"):
    """A poplar: a stub of trunk, a tall narrow head."""
    b.cyl([x, y + 1.5 * s, z], [0.8 * s, 3.0 * s, 0.8 * s], "#5a4a3e")
    b.sphere([x, y + 8.5 * s, z], [3.4 * s, 12.0 * s, 3.4 * s], leaf, collide=False)


def _clear(x, z, area, holes, pad):
    x0, x1, z0, z1 = area
    if not (x0 + pad <= x <= x1 - pad and z0 + pad <= z <= z1 - pad):
        return False
    return all(not (r[0] - pad < x < r[1] + pad and r[2] - pad < z < r[3] + pad) for r in holes)


def _parkland(b, h: Half) -> None:
    """The fair's lawns: beds a kerb up from the paths round the Space Park,
    the Orbiter, the lagoon and the rides, with groves of lollipop trees and
    poplars on them."""
    pylons = [(x, z) for x in (70.0, 120.0, 170.0, 230.0) for z in (MONO[1], -MONO[1])]
    pylons += [(MONO[0], z) for z in (110.0, 150.0, -110.0, -150.0)]
    pyl = [(x - 1.0, x + 1.0, z - 1.0, z + 1.0) for x, z in pylons]
    north = [(80.0, 208.0, 86.0, 176.0), (132.0, 152.0, 82.0, 86.0), (208.0, 216.0, 120.0, 136.0),
             (216.0, 228.0, 82.0, 112.0), (236.0, 260.0, 112.0, 136.0), (146.0, 154.0, 190.0, 198.0)]
    south = [(94.0, 202.0, -174.0, -106.0), (58.0, 86.0, -164.0, -136.0), (104.0, 116.0, -104.0, -88.0),
             (216.0, 264.0, -110.0, -82.0), (236.0, 264.0, -164.0, -140.0), (146.0, 154.0, -198.0, -190.0)]
    beds = ((NORTH_BED, north + [r for r in pyl if r[2] > 0]),
            (SOUTH_BED, south + [r for r in pyl if r[2] < 0]), (MID_BED, []))
    for area, holes in beds:
        for piece in carve(h.r(*area), [h.r(*r) for r in holes]):
            slab(b, piece, LAWN_Y, LAWN_Y, LAWN, studs=True, material="grass")
    rng = random.Random(0x7E)
    spots = []
    for area, holes in beds:
        for k in range(60):
            x, z = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
            if _clear(x, z, area, holes, 4.5) and \
                    all(math.hypot(x - a, z - c) > 10.0 for a, c, _ in spots):
                spots.append((round(x, 1), round(z, 1), rng.random()))
    for x, z, r in spots:
        if r < 0.35:
            poplar(b, h.x(x), z, LAWN_Y, 1.0 + r)
        else:
            lolly(b, h.x(x), z, LAWN_Y, 0.8 + r * 0.5, ("#2e6a46", "#3a7a4a", "#2a5e48")[int(r * 9) % 3])


# ============================================================== skyride
def _skyride(b, h: Half) -> None:
    """The skyride: its tower in the middle of the half, its station at the
    fair's end -- a platform up a stair, under a boomerang roof."""
    h.box(110.0, 18.0, SKY_Z, 2.4, 36.0, 2.4, "#d8dce2")
    h.box(110.0, 36.6, SKY_Z, 2.4, 1.2, 12.0, "#d8dce2", collide=False)
    for dz in (-5.0, 5.0):
        rod(b, [h.x(110.0), 0.0, SKY_Z + dz * 1.2], [h.x(110.0), 30.0, SKY_Z], 0.8, "#d8dce2")
    sx0, sx1, sz0, sz1 = STATION
    hbox(h, sx0, sx1, 11.0, 12.0, sz0, sz1, CONCRETE, studs=True)
    for x in (sx0 + 1.0, sx1 - 1.0):
        for z in (sz0 + 1.0, sz1 - 1.0):
            h.box(x, 5.5, z, 1.2, 11.0, 1.2, CHROME, material="metal")
    kit.rails(b, h.r(sx0, sx1, sz0, sz1), 12.0, h=1.4, c=CHROME, t=0.6,
              gaps={h.inward: [(-100.0, -94.0)]})
    h.flight_x(sx0 - 20.0, sx0, -100.0, -94.0, 0.0, 12.0, STAIR, fill=0.0, lights=PINK)
    hbox(h, sx0 - 1.0, sx1 + 1.0, 19.0, 19.6, sz0 - 1.0, sz1 + 1.0, PINK, studs=True)
    for x in (sx0 + 1.0, sx1 - 1.0):
        for z in (sz0 + 1.0, sz1 - 1.0):
            h.box(x, 15.5, z, 0.8, 7.0, 0.8, CHROME, material="metal")
    hbox(h, sx0 + 6.0, sx1 - 6.0, 12.0, 15.0, SKY_Z - 2.0, SKY_Z + 2.0, "#5a6070", studs=True)
    panel(b, h.x((sx0 + sx1) / 2.0), 20.6, sz1 + 1.0, 14.0, 2.0, "z+", NAVY,
          decal=kit.sign_decal("SKYRIDE", NAVY, PINK, 7.0), d=0.4)


def _tyre(b, h: Half) -> None:
    """The giant tyre: a Ferris wheel inside a tyre, on its A-frames, its
    boarding platform under it."""
    tx, tz = TYRE
    hbox(h, tx - 10.0, tx + 10.0, 0.0, 2.0, tz - 8.0, tz + 8.0, "#5a6070", studs=True)
    for dz in (-4.6, 4.6):
        for dx in (-9.0, 9.0):
            rod(b, [h.x(tx + dx), 2.0, tz + dz], [h.x(tx), 25.0, tz + dz * 0.6], 1.2, "#e8ecf0",
                material="metal")
    b.rig("tomorrow_tyre", h.x(tx), 25.0, tz, r=19.0)


def _light_tower(b, h: Half) -> None:
    """The Tower of Light: prisms of light in a ring of rising heights you
    can climb, round a tall one that throws a beam into the night."""
    lx, lz = LIGHT
    disc(b, h.x(lx), lz, 12.0, 1.6, 1.6, "#3a4058", band=4.0, studs=True)
    ring = ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1))
    for k, (i, j) in enumerate(ring):
        x, z = lx + i * 4.0, lz + j * 4.0
        top = 1.6 + 3.2 * (k + 1)
        hbox(h, x - 2.0, x + 2.0, 1.6, top, z - 2.0, z + 2.0, ("#e8f0ff", "#d0e0ff")[k % 2], studs=True)
        hbox(h, x - 1.4, x + 1.4, top, top + 0.06, z - 1.4, z + 1.4, NEONS[k % 4], collide=False,
             material="neon")
    hbox(h, lx - 2.0, lx + 2.0, 1.6, 27.2, lz - 2.0, lz + 2.0, "#f4f8ff", studs=True)
    hbox(h, lx - 1.4, lx + 1.4, 27.2, 27.26, lz - 1.4, lz + 1.4, YELLOW, collide=False, material="neon")
    b.rig("tomorrow_beam", h.x(lx), 27.2, lz, seed=h.sx)


def _centre(b, h: Half) -> None:
    """Round the saucer's feet: Tomo on his plinth, the phone booths, the
    clock of tomorrow, planters and benches."""
    h.cyl(44.0, 0.6, 36.0, 6.0, 1.2, 6.0, "#5a6070", studs=True)
    b.rig("tomorrow_tomo", h.x(44.0), 1.2, 36.0, yaw=h.yaw_out)
    for k, z in enumerate((60.0, 64.0, 68.0)):
        hbox(h, 51.0, 54.0, 0.0, 6.4, z - 1.5, z + 1.5, ("#d8402a", "#e8e8ee", "#2a6ad8")[k], studs=True)
        panel(b, h.x(51.0), 3.2, z, 2.4, 4.0, h.inward, GLASS, material="glass", alpha=0.6)
    panel(b, h.x(52.5), 7.2, 64.0, 10.0, 1.6, h.inward, NAVY,
          decal=kit.sign_decal("PICTUREPHONE", NAVY, YELLOW, 6.25), d=0.3, collide=True)
    hbox(h, 39.0, 41.0, 0.0, 12.0, -37.0, -35.0, WHITE, studs=True)
    panel(b, h.x(40.0), 9.0, -37.0, 4.0, 4.0, "z-", "#f2f2f6", decal="tomorrow_clock")
    h.cyl(40.0, 12.6, -36.0, 3.0, 1.2, 3.0, PINK, collide=False, material="neon")
    for x0, x1, z0, z1 in ((30.0, 50.0, 46.0, 54.0), (30.0, 50.0, -54.0, -46.0)):
        hbox(h, x0, x1, 0.0, 1.4, z0, z1, "#5a6a7a", studs=True)
        hbox(h, x0 + 0.6, x1 - 0.6, 1.4, 1.46, z0 + 0.6, z1 - 0.6, LAWN, collide=False, material="grass")
        for k in range(3):
            h.sphere(x0 + 4.0 + k * 6.0, 2.8, (z0 + z1) / 2.0, 3.4, 2.8, 3.4, HEDGE, collide=False)
    for z in (-70.0, 70.0):
        kit.bench(b, h.x(40.0), z, along="x", colour="#e86a3a")


# =============================================================== monorail
def _monorail(b: kit.RelayArea) -> None:
    """The monorail's beam looping round the fair on its pylons (the beam
    out of reach, the pylons solid)."""
    mx, mz = MONO
    t = 3.0
    for sz in (-1, 1):
        box(b, -mx - t / 2.0, mx + t / 2.0, MONO_Y, MONO_Y + 1.6, sz * mz - t / 2.0, sz * mz + t / 2.0,
            "#e8ecf0", collide=False)
        box(b, -mx - t / 2.0, mx + t / 2.0, MONO_Y - 0.5, MONO_Y, sz * mz - 0.6, sz * mz + 0.6,
            "#9aa2ac", collide=False)
    for sx in (-1, 1):
        lo, hi = sorted((sx * (mx - t / 2.0), sx * (mx + t / 2.0)))
        box(b, lo, hi, MONO_Y, MONO_Y + 1.6, -mz + t / 2.0, mz - t / 2.0, "#e8ecf0", collide=False)
        lo, hi = sorted((sx * (mx - 0.6), sx * (mx + 0.6)))
        box(b, lo, hi, MONO_Y - 0.5, MONO_Y, -mz + 0.6, mz - 0.6, "#9aa2ac", collide=False)
    pylons = [(x, sz * mz) for x in (20.0, 70.0, 120.0, 170.0, 230.0) for sz in (-1, 1)]
    pylons += [(mx, sz * z) for z in (60.0, 110.0, 150.0) for sz in (-1, 1)]
    for h in halves(b):
        for x, z in pylons:
            h.box(x, (MONO_Y - 0.5) / 2.0, z, 2.0, MONO_Y - 0.5, 2.0, CHROME, material="metal")
            h.box(x, MONO_Y - 1.0, z, 4.0, 1.0, 4.0, CHROME, material="metal")


# ==================================================================== edge
def _edge(b: kit.RelayArea) -> None:
    """A low wall round the fair, glass above it; the city of tomorrow
    beyond, its towers lit, under the night."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, WALL_LOW, "#c8c4bc", studs=True)
    for sx in (-1, 1):
        lo, hi = sorted((sx * hx, sx * (hx + m)))
        box(b, lo, hi, WALL_LOW, WALL_GLASS, -hz - m, hz + m, GLASS, alpha=0.08, material="glass")
    for sz in (-1, 1):
        lo, hi = sorted((sz * hz, sz * (hz + m)))
        box(b, -hx, hx, WALL_LOW, WALL_GLASS, lo, hi, GLASS, alpha=0.08, material="glass")
        box(b, -hx, hx, WALL_LOW - 1.4, WALL_LOW - 0.6, *sorted((sz * hz, sz * (hz - 0.1))),
            TURQ, collide=False, material="neon")
    far = 1300.0
    for lo, hi, z0, z1 in ((-far, far, hz + m, BAND), (-far, far, -BAND, -hz - m),
                           (-far, -hx - m, -hz - m, hz + m), (hx + m, far, -hz - m, hz + m)):
        box(b, lo, hi, -0.5, 0.0, z0, z1, "#141a2a", collide=False)
    rng = random.Random(0x70)
    for side in ("z+", "z-", "x-", "x+"):
        for k in range(14):
            u = (k - 6.5) * 70.0 + rng.uniform(-18.0, 18.0)
            d = 300.0 + rng.uniform(0.0, 220.0)
            w = rng.uniform(26.0, 48.0)
            hgt = rng.uniform(50.0, 170.0)
            if side in ("z+", "z-"):
                zc = (hz + d) if side == "z+" else -(hz + d)
                p, s = [u, hgt / 2.0, zc], [w, hgt, w]
            else:
                xc = (hx + d) if side == "x+" else -(hx + d)
                p, s = [xc, hgt / 2.0, u], [w, hgt, w]
            b.box(p, s, ("#232a48", "#2c3456", "#1f2540")[k % 3], collide=False, decal="tomorrow_windows")
            b.box([p[0], hgt + 1.5, p[2]], [w * 0.5, 3.0, w * 0.5], NEONS[k % 4], collide=False,
                  material="neon")


# ===================================================================== life
def _rigs(b: kit.RelayArea) -> None:
    mx, mz = MONO
    b.rig("tomorrow_monorail", 0.0, MONO_Y + 1.6, 0.0, hx=mx, hz=mz, n=2)
    b.rig("starfield", 0.0, 0.0, 0.0, n=140, r=800.0)
    b.rig("moon", -380.0, 260.0, 520.0, r=34.0)
    b.rig("tomorrow_fireworks", 0.0, 0.0, 0.0)
    b.rig("tomorrow_jetpack", 0.0, 30.0, 0.0, r=70.0)
    b.rig("tomorrow_skyride", 0.0, 0.0, SKY_Z, x0=-STATION[0] - 12.0, x1=STATION[0] + 12.0,
          tower=110.0, n=8)
    for x, z in ((-150.0, 194.0), (150.0, 194.0), (-150.0, -194.0), (150.0, -194.0)):
        b.box([x, 0.8, z], [4.0, 1.6, 4.0], "#3a3e48", studs=True)
        b.rig("tomorrow_searchlight", x, 1.6, z, seed=round(x * 0.01 + z * 0.003, 3))
    for h in halves(b):
        b.rig("tomorrow_starburst", h.x(222.0), 26.0, -36.0, s=7.0)
        b.rig("tomorrow_starburst", h.x(96.0), 22.0, 80.0, s=6.0)
        b.box([h.x(222.0), PLAZA_Y + 12.0, -36.0], [0.6, 24.0, 0.6], CHROME, material="metal")
        b.box([h.x(96.0), 11.0, 80.0], [0.6, 22.0, 0.6], CHROME, material="metal")
        b.rig("tomorrow_crowd", h.x(140.0), 0.0, 0.0, x0=h.x(70.0), x1=h.x(206.0), n=10,
              seed=h.sx)
        # (on the plaza they stroll round the fountain: a straight walk there
        # went through the pool and the ticket booths)
        fx, fz, fr = FOUNTAIN
        b.rig("tomorrow_crowd", h.x(fx), PLAZA_Y, fz, ring=fr + 3.5, n=6, seed=h.sx * 3)
        b.rig("tomorrow_balloons", h.x(94.0), PLAZA_Y, 30.0, n=6)
        b.rig("tomorrow_balloons", h.x(214.0), PLAZA_Y, -74.0, n=5)


def _landmarks(b: kit.RelayArea) -> None:
    for x, z, name in ((0, 0, "the saucer"), (0, 84, "the needle"), (0, 142, "the globe"),
                       (0, -150, "the bandshell"), (0, 106, "the time capsule")):
        b.landmark(float(x), float(z), name)
    for sx, team in ((-1, "red"), (1, "blue")):
        b.landmark(sx * FLAG[0], FLAG[1], "the pavilion of %s" % ("Mars" if team == "red" else "Neptune"))
        for x, z, name in ((140, 0, "the avenue"), (108, 50, "the moon dome"),
                           (160, 50, "the house of the future"), (207, 51, "the atom"),
                           (186, -52, "the ticket booths"), (124, -54, "the fountain"),
                           (150, -21, "the people mover"), (140, 132, "the space park"),
                           (148, -140, "the lagoon"), (250, -96, "the skyride"),
                           (250, -152, "the giant tyre"), (72, -150, "the tower of light"),
                           (248, 124, "the astro-orbiter"), (259, 58, "the planetarium garden"),
                           (259, -58, "the futurama terrace")):
            b.landmark(sx * float(x), float(z), "%s (%s side)" % (name, team))
    b.camera(-150.0, 30.0, -60.0, -250.0, 14.0, 0.0)
    b.camera(-70.0, 40.0, 70.0, 0.0, 22.0, 0.0)
    b.camera(0.0, 60.0, -200.0, 0.0, 12.0, 20.0)
