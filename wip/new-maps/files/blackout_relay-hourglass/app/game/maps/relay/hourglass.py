"""The Hourglass -- everything that was ever lost to time, and the two teams after it.

Somebody has laid an hourglass on its side in its fitted velvet case, on a
watchmaker's desk, in a study so big that from in here it is only a blur.
The whole match is inside the glass.  Red's bulb is the end of the day, a
gold desert in the last of the light; blue's is the start of the next,
silver under the moon; and sticking out of the sand of both is whatever has
gone missing down the years: a railway station still expecting the 8:15, a
street of shops that will be BACK IN 5 MINUTES, a Roman aqueduct, a picture
house showing last week, a ship that put it off, a mountain of odd socks.

Between the bulbs is the NECK: a brass collar station built round the
throat of the glass, a river of sand going past overhead in its tube, and
on each side of it a clock face the size of a cathedral window.  Every
couple of minutes the watchmaker picks the case up and turns it over -- the
room wheels round outside, the river hangs still in the air -- and then the
sand runs the other way: into one bulb it falls, and out of the other it
rises.

Layout (red to the west; mirrored about x = 0)::

      z +206 .... the glass .................................... SOCK MOUNTAIN ..........
      z +150   the crack     footbridge   DATE PALMS and the tide that waits
      z +104   SCHOOL HILL   the 8:15 -- platform 1             CAROUSEL
      z  +72   (rail, thirty EVERNEAR JUNCTION (outpost)                     the back yard,
      z  +50   up, along     Station Road, the subway   the sock drawer      the sundial
      z  +30   the glass)    LOST PROPERTY    drifts    aqueduct
      z    0  THE NECK == steps = square ===== Yesterday Street ==== THE LAST MINUTE (flag)
      z  -30                 THE SECOND HAND  drifts    aqueduct
      z  -51                 ~~~~~~~~ the Runaway, ten down, to the tower's side ~~~~~
      z  -97   ALARM CLOCKS  THE YESTERDAY picture house (outpost)    THE PROCRASTINATION
      z -160   the port      roofs in the sand, the rail along the glass to the tower's roof
      z -206 .... the glass .............................................................

    Outside the waist, between the bulbs' shoulders, is the case itself:
      north, the WATCH TRAY, a pocket watch open on its back;
      south, the CANDLE'S EDGE, where the wax has come over the rim.

Lanes: the street up the middle; the station side and the picture-house
side, each of which can leave the glass by a hole in it and go round the
outside of the neck; the Runaway, a cutting the sand has made; the high way,
by the aqueduct, the footbridge and the brass rail along the glass to the
tower's roof; and the Lost Hours, a gallery on the glass floor under it all,
with a room off it for every hour anybody ever lost.  It does not run
straight to the flag: the time lock is shut at its end, and the way on is
through the last two rooms and the Small Hours, round to the tower's back.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Sequence, Tuple

from . import kit
from .kit import Half, carve, flight, halves, holed_wall, rect, slab, strip_light

HALF = (312.0, 214.0)
SKY = {"top": "#6e4a63", "horizon": "#b98a6a", "sun": [-0.25, 0.8, 0.42],
       "clouds": 0.0, "tint": "#ffe0b0"}
AMBIENT = "#b8a294"
GROUND = "#e3b765"
FOG = 1000.0

# ------------------------------------------------------------------ palette
BRASS = "#e2ae45"
BRASS_DARK = "#b07c30"
BRASS_LIGHT = "#ffd878"
SILVER = "#c2cce0"
SILVER_DARK = "#8c9ab8"
SILVER_LIGHT = "#eef3fc"
COPPER = "#c8703e"
WALNUT = "#6a3d28"
WALNUT_DARK = "#472a1c"
WALNUT_LIGHT = "#8a5638"
CREAM = "#f6ecd4"
IVORY = "#fff8e6"
INK = "#2a2230"
IRON = "#4a4652"
GLASS_C = "#dff4f0"
GLASS_FLOOR = "#9fd8d0"
WAX = "#f7e3b4"
WAX_LIGHT = "#fff2d2"
WAX_DARK = "#eccb8c"
CARPET = "#7a2432"
TILE_A = "#f2e6cc"
TILE_B = "#c9a878"
LEAF = "#4f9a4a"
LEAF_DARK = "#2f7a48"

# what signs are painted in, the same on both sides
PLATE = ("#33263a", "#ffe9bc")          # enamel
CARD = ("#f6ecd4", "#5a2a1a")           # pasteboard
BOARD = ("#6a4632", "#fff2d0")          # a plank
BRASSY = ("#472a1c", "#ffd878")         # walnut, lettered in brass

# the two halves' own colours: the end of a day and the start of one, each
# with one that is nothing like the rest of it ("pop")
TONES: Dict[str, Dict[str, str]] = {
    "red": {
        "s0": "#c98c42", "s1": "#dca350", "s2": "#eab964", "s3": "#f5cf80", "s4": "#fde2a4",
        "rock": "#b0613a", "rock2": "#c98050", "rock3": "#8a4828", "soil": "#b87440",
        "wall": "#d0644a", "wall2": "#e8a060", "wall3": "#b04a3c", "wall4": "#f0cc88",
        "plaster": "#f8e4c0", "roof": "#983a2c", "stone": "#ead0a4", "stone2": "#d2ac7c",
        "wood": "#96603a", "wood2": "#6c4226", "velvet": "#9a2442", "velvet2": "#b83856",
        "velvet3": "#6c142b", "velvet4": "#8c1f3a", "cloth": "#d8402e", "cloth2": "#f8c040", "glow": "#ffbe5a",
        "tile": "#f4deb0", "pave": "#dcb47a", "pave2": "#c6965c", "accent": "#f0602e",
        "metal": BRASS, "metal2": BRASS_DARK, "metal3": BRASS_LIGHT,
        "enamel": "#7c2434", "enamel2": "#96303e", "ivory": "#fff0cc", "numeral": "#40181e",
        "pop": "#1f9a94", "pop2": "#5cc8be", "pop3": "#14706e"},
    "blue": {
        "s0": "#7488ba", "s1": "#8ca2d0", "s2": "#a4b9e4", "s3": "#bdd0f2", "s4": "#d9e6fd",
        "rock": "#5a6aa4", "rock2": "#7486c0", "rock3": "#445288", "soil": "#6476b0",
        "wall": "#4a74c4", "wall2": "#7aace4", "wall3": "#3a5a9c", "wall4": "#b0d2f0",
        "plaster": "#e8f0fc", "roof": "#304688", "stone": "#ccd8ee", "stone2": "#a4b6d8",
        "wood": "#6e78a4", "wood2": "#4b5480", "velvet": "#284498", "velvet2": "#3a5cb6",
        "velvet3": "#192b68", "velvet4": "#23398a", "cloth": "#3488dc", "cloth2": "#a8e8f8", "glow": "#a4e6ff",
        "tile": "#d6e2f6", "pave": "#9cb0d6", "pave2": "#8296c2", "accent": "#34bce0",
        "metal": SILVER, "metal2": SILVER_DARK, "metal3": SILVER_LIGHT,
        "enamel": "#243a80", "enamel2": "#304c9c", "ivory": "#f0f5ff", "numeral": "#16224e",
        "pop": "#c2508a", "pop2": "#ee90b8", "pop3": "#8c2f62"},
}
# what was lost comes in every colour
LOST = ("#e8523e", "#3a8ad8", "#ffc83a", "#4ab06a", "#c05ac8", "#ff8a3a", "#3ac8c0", "#f4f0e4")

# ------------------------------------------------------------------ layout
AXIS_Y = 40.0                 # the glass's own axis
# the glass: half its width across (z) and up (y) at each distance from the
# middle; it starts at the collar and is closed by the brass cap at the end
# (the script draws it from the same table)
PROFILE = ((58.0, 77.0, 69.0), (66.0, 81.0, 73.0), (76.0, 91.0, 83.0), (88.0, 107.0, 97.0),
           (100.0, 124.0, 110.0), (114.0, 143.0, 123.0), (130.0, 161.0, 135.0),
           (150.0, 179.0, 146.0), (170.0, 192.0, 152.0), (190.0, 200.0, 155.0),
           (210.0, 203.0, 156.0), (230.0, 200.0, 154.0), (250.0, 190.0, 148.0),
           (268.0, 172.0, 137.0), (282.0, 147.0, 120.0), (292.0, 116.0, 101.0),
           (300.0, 88.0, 82.0))
END_X = 300.0
CRACK = (100.0, 112.0)        # the hole in the glass on the station's side
PORT = (100.0, 112.0)         # the brass filling port on the other
NECK_X = 58.0
NECK_Z = 62.0
PORCH_X = 74.0
L1 = 15.0
L2 = 30.0
TUBE_R = 11.0
DIAL_K = 0.896                # the great dials are a little wider than they are high
RIM_Y = 20.0                  # the case's own rim

DOWN = (10.0, 50.0)           # the neck's stairs down to the undercroft
DOWN_Z = (24.0, 33.0)
DOWN_HOLE = 34.0

STREET_Y = -6.0
STEPS_W = (80.0, 92.0)
SQUARE = (92.0, 132.0, 22.0)
MOUND = (112.0, -1.2)         # where the river lands on the square, and how high
STREET = (132.0, 196.0, 9.0)
STEPS_E = (196.0, 206.0)
ALLEY = (142.0, 158.0)
AQ_X = (144.0, 156.0)         # the aqueduct
AQ_Y = 18.0
ROOF_Y = 9.0
OFFICE = (94.0, 130.0, 22.0, 44.0)         # Lost Property
SHOP = (94.0, 130.0, -38.0, -22.0)         # the Second Hand

RUN_X = (84.0, 250.0)         # the Runaway
RUN_Z = (-58.0, -44.0)
RUN_Y = -10.0
RUN_OUT = (196.0, 206.0, -76.0, -58.0)     # its stair up on the picture-house side
LINK_X = (240.0, 250.0)       # ...and its way into the tower
RUN_DOWN = (160.0, 182.0, -58.0, -51.0)    # its stair on down to the Lost Hours

TOWER = (216.0, 276.0, 28.0)
FLAG_X = 246.0
DEEP = -26.0                  # the glass floor
TERRACE_Y = 18.0
DRAWER = (240.0, 250.0, 28.0, 60.0)        # the sock drawer: a way in on the other side

HALL_C = -10.0                # the Lost Hours' ceiling
HALL_Z = 8.0
ROOMS = ((60.0, 94.0), (96.0, 130.0), (132.0, 166.0), (168.0, 202.0))
ROOM_Z = 32.0
SUBWAY = (152.0, 190.0, 36.0, 45.0)        # from Station Road down to them
SUBWAY_HOLE = 174.0
LOBBY = (190.0, 199.0, 45.0)               # the foot of the subway stair
WICKET = (182.0, 190.0)                    # the witches' back door, the same on the other side
SMALL_X = (278.0, 288.0)      # the Small Hours: the passage round the tower's back
SMALL_Z = (35.0, 45.0)
SMALL_C = -14.0

STATION = (128.0, 180.0, 60.0, 84.0)
PLATFORM = (112.0, 204.0, 84.0, 98.4)
TRACK = (108.0, 208.0, 98.4, 109.9)
CINEMA = (120.0, 184.0, -130.0, -64.0)
SHIP = (204.0, 268.0, -122.0, -100.0)
SCHOOL = (98.0, 84.0)
CLOCKS = (98.0, -84.0)
CAROUSEL = (240.0, 104.0, 15.0)
SOCKS = (214.0, 160.0)
OASIS = (170.0, 196.0, 130.0, 150.0)
RAIL_Y = 30.0
RAIL_W = 9.0
VELVET_Y = 1.2
WATCH = (0.0, 140.0, 34.0)


# ================================================================== helpers
def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its extents."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], c, **kw)


def hbox(h: Half, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box on ``h``'s half, x given as distances from the middle."""
    return box(h.b, h.sx * x0, h.sx * x1, y0, y1, z0, z1, c, **kw)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def panel(b, x, y, z, w, hgt, facing, colour, decal="", d=0.14, **kw):
    """A flat board on a wall: (x, z) is on the wall's face, y its middle."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * d / 2.0, y, z + oz * d / 2.0], [w, hgt, d], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def way(h: Half, facing: str) -> str:
    """Which way something on ``h``'s half looks, in the world, given the way
    everything here is: "x+" away from the middle of the map, "x-" towards it."""
    if h.sx < 0 and facing[0] == "x":
        return "x-" if facing == "x+" else "x+"
    return facing


def yaw_of(h: Half, facing: str) -> float:
    return TURN[way(h, facing)]


def hpanel(h: Half, x, y, z, w, hgt, facing, colour, decal="", d=0.14, **kw):
    return panel(h.b, h.x(x), y, z, w, hgt, way(h, facing), colour, decal, d, **kw)


def wrapped(part, on=True):
    """Print a part's decal over all its faces (a coat of it, not a sticker)."""
    if on:
        part["dw"] = 1
    return part


def sign(text, back, ink, w, hgt):
    return kit.sign_decal(text, back, ink, w / float(hgt))


def hsign(h: Half, x, y, z, w, hgt, facing, text, back, ink, d=0.16):
    """A painted board on a wall of ``h``'s half."""
    return hpanel(h, x, y, z, w, hgt, facing, back, decal=sign(text, back, ink, w, hgt), d=d)


def post_board(h: Half, x, z, y, height, w, hgt, facing, text, back, ink, post=WALNUT_DARK):
    """A signboard on a post stuck in the sand (both solid)."""
    h.box(x, y + height / 2.0, z, 0.9, height, 0.9, post)
    turn = 1 if facing[0] == "x" else 0
    size = (0.7, w) if turn else (w, 0.7)
    h.box(x, y + height + hgt / 2.0, z, size[0], hgt, size[1], back)
    ox, oz = OUT[facing]
    hpanel(h, x + ox * 0.35, y + height + hgt / 2.0, z + oz * 0.35, w - 0.3, hgt - 0.3, facing, back,
           decal=sign(text, back, ink, w, hgt), d=0.1)


def lamp(h: Half, x, z, y=0.0, high=11.0, c="") -> None:
    """A street lamp: a post with a collar on it, a lit lantern, its cap."""
    t = tone(h)
    c = c or t["metal2"]
    h.box(x, y + 0.6, z, 1.7, 1.2, 1.7, c, material="metal")
    h.box(x, y + 1.2 + (high - 1.2) / 2.0, z, 0.8, high - 1.2, 0.8, c, material="metal")
    h.box(x, y + high - 1.2, z, 2.6, 0.4, 0.5, c, material="metal")
    h.box(x, y + high + 1.1, z, 1.7, 2.2, 1.7, t["glow"], material="neon")
    h.box(x, y + high + 2.4, z, 2.4, 0.5, 2.4, c, material="metal")
    h.box(x, y + high + 2.9, z, 1.2, 0.5, 1.2, t["metal3"], material="metal")


def rod(b, a, c, w, colour, **kw):
    """A bar from point ``a`` to point ``c`` (turned, so only to look at)."""
    dx, dy, dz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    theta = math.acos(max(-1.0, min(1.0, dy / length)))
    phi = math.atan2(dx, dz)
    kw.setdefault("collide", False)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0],
                 [w, length, w], colour, r=[theta, phi, 0.0], **kw)


def hrod(h: Half, a, c, w, colour, **kw):
    return rod(h.b, [h.x(a[0]), a[1], a[2]], [h.x(c[0]), c[1], c[2]], w, colour, **kw)


def _hermite(x: float, column: int) -> float:
    """The glass's profile between its named stations, smooth all the way."""
    pts = PROFILE
    if x <= pts[0][0]:
        return pts[0][column]
    if x >= pts[-1][0]:
        return pts[-1][column]
    i = 0
    while pts[i + 1][0] < x:
        i += 1

    def slope(k):
        lo, hi = max(0, k - 1), min(len(pts) - 1, k + 1)
        return (pts[hi][column] - pts[lo][column]) / (pts[hi][0] - pts[lo][0])
    x0, x1 = pts[i][0], pts[i + 1][0]
    d = x1 - x0
    t = (x - x0) / d
    p0, p1, m0, m1 = pts[i][column], pts[i + 1][column], slope(i) * d, slope(i + 1) * d
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * p0 + (t ** 3 - 2 * t ** 2 + t) * m0 +
            (-2 * t ** 3 + 3 * t ** 2) * p1 + (t ** 3 - t ** 2) * m1)


def glass(x: float, y: float = 0.0) -> float:
    """How far out from the middle line the glass stands, ``x`` from the
    centre of the map and ``y`` up."""
    a, c = _hermite(x, 1), _hermite(x, 2)
    k = 1.0 - ((y - AXIS_Y) / c) ** 2
    return a * math.sqrt(max(0.0, k))


def within(z: float) -> Tuple[float, float]:
    """The stretch of x that is inside the glass, on the sand, ``z`` out."""
    ends = []
    for lo, hi in ((NECK_X, 210.0), (END_X, 210.0)):
        if glass(lo) >= z:
            ends.append(lo)
            continue
        for _ in range(24):
            mid = (lo + hi) / 2.0
            lo, hi = (lo, mid) if glass(mid) >= z else (mid, hi)
        ends.append(hi)
    return ends[0], ends[1]


def tone(h: Half) -> Dict[str, str]:
    return TONES[h.team]


def zz(side: int, a: float, c: float) -> Tuple[float, float]:
    """A span of z on the station's side (1) or the picture house's (-1)."""
    return (min(side * a, side * c), max(side * a, side * c))


def dune(h: Half, cx, cz, rx, rz, levels, rise=1.6, band=4.0, y0=0.0, lee=0.0, tones=None,
         keep=(), top=0.28):
    """A dune in terraces.  ``lee`` 0 is a round one; above it the dune is a
    crescent, its horns running out away from the middle of the map and its
    slip face, on the inside of the crescent, too steep to climb.  It stops
    at the glass, and stays out of the rectangles in ``keep``."""
    t = tone(h)
    colours = tones or (t["s1"], t["s2"], t["s3"], t["s4"], t["s3"], t["s4"])
    for k in range(levels):
        f = 1.0 - (1.0 - top) * k / max(1.0, levels - 0.4)
        n = max(1, int(round(rz * f / band)))
        rows: List[List[float]] = []
        for j in range(-n, n):
            z0, z1 = cz + j * band, cz + (j + 1) * band
            u = (j + 0.5) * band / (rz * f)
            if abs(u) >= 1.0:
                continue
            half = rx * f * math.sqrt(1.0 - u * u)
            left, right = cx - half, cx + half
            if lee > 0.0:
                # the bite out of the lee side, shallower towards the horns
                right = cx + rx * (0.18 - 0.06 * k / levels) + lee * rx * u * u
                right = min(right, cx + half)
                left = max(left, cx - half)
            near, end = within(max(abs(z0), abs(z1)) + 1.5)
            left, right = float(max(round(left), math.ceil(near))), float(min(round(right), math.floor(end)))
            if right - left < 2.5:
                continue
            # (rows as wide as the one before go into it)
            if rows and rows[-1][:2] == [left, right] and abs(rows[-1][3] - z0) < 1e-6:
                rows[-1][3] = z1
            else:
                rows.append([left, right, z0, z1])
        for row in rows:
            for r in carve((row[0], row[1], row[2], row[3]), list(keep)):
                if r[1] - r[0] > 0.9 and r[3] - r[2] > 0.9:
                    hbox(h, r[0], r[1], y0 + rise * k, y0 + rise * (k + 1), r[2], r[3],
                         colours[k % len(colours)], studs=True)
    return y0 + rise * levels


def drift(h: Half, x0, x1, z_low, z_high, top, steps, y0=0.0, ragged=0.0, seed=1):
    """Sand blown up against something: a stair of it across z, from the
    ground at ``z_low`` to ``top`` against ``z_high``, its ends ragged."""
    t = tone(h)
    rng = random.Random(seed)
    run = (z_high - z_low) / steps
    for k in range(steps):
        a, c = z_low + run * k, z_high
        e0, e1 = x0 + rng.uniform(0, ragged) * (k + 1) / steps, x1 - rng.uniform(0, ragged) * (k + 1) / steps
        lo, hi = min(a, c), max(a, c)
        hbox(h, round(e0), round(e1), y0 + top * k / steps, y0 + top * (k + 1) / steps, lo, hi,
             (t["s2"], t["s3"], t["s4"])[k % 3], studs=True)


def ripples(h: Half, cx, cz, n, length, gap=3.2, seed=1, y=0.0, keep=()):
    """Wind ripples on a flat of sand: long low lines of it, a shade off."""
    t = tone(h)
    rng = random.Random(seed)
    for i in range(n):
        z = cz + (i - (n - 1) / 2.0) * gap
        a = cx - length / 2.0 * rng.uniform(0.55, 1.0) + rng.uniform(-3, 3)
        c = cx + length / 2.0 * rng.uniform(0.55, 1.0) + rng.uniform(-3, 3)
        if any(a < k[1] and c > k[0] and z - 0.6 < k[3] and z + 0.6 > k[2] for k in keep):
            continue
        hbox(h, a, c, y, y + 0.14 + 0.02 * (i % 2), z - 0.55, z + 0.55, t["s3"] if i % 2 else t["s0"], collide=False)


# ==================================================================== build
def build(b: kit.RelayArea) -> None:
    b.relay("the Neck", 60.0)
    b.intro = ["The Hourglass -- everything that was ever lost to time, and two flags with it.",
               "Muster in the brass collar round the neck; the flags are at the bottom of the sunken "
               "clocktowers. Stairs in the neck go down to the Lost Hours, which come up behind the flag.",
               "Every couple of minutes somebody turns the glass over. And somebody is watching: a "
               "flag on the run is followed by a very large eye, until it goes underground."]
    b.extra.update({"accent": "#ffcf5e", "weather": "motes"})
    hh = halves(b)
    _ground(b, hh)
    _glass_walls(b, hh)
    _neck(b, hh)
    _undercroft(b, hh)
    for h in hh:
        _porch(b, h)
        _hours(b, h)
        _small_hours(b, h)
        _tower(b, h)
        _drawer(b, h)
        _square(b, h)
        _street(b, h)
        _aqueduct(b, h)
        _station(b, h)
        _train(b, h)
        _school(b, h)
        _runaway(b, h)
        _clock_heap(b, h)
        _cinema(b, h)
        _ship(b, h)
        _carousel(b, h)
        _socks(b, h)
        _oasis(b, h)
        _back_yard(b, h)
        _roofs(b, h)
        _odds_and_ends(b, h)
        _rail(b, h)
        _ways_out(b, h)
        _tray(b, h)
        _wax(b, h)
    _watch(b)
    _rigs(b, hh)
    _landmarks(b)


# =================================================================== ground
def _holes(h: Half) -> List[Tuple[float, float, float, float]]:
    """Everything dug out of the sand on ``h``'s half."""
    cut = [(STEPS_W[0], STEPS_W[1], -14.0, 14.0),
           (SQUARE[0], SQUARE[1], -SQUARE[2], SQUARE[2]),
           OFFICE, SHOP,
           (STREET[0], STEPS_E[1], -STREET[2], STREET[2]),
           (ALLEY[0], ALLEY[1], STREET[2], STREET[2] + 8.0),
           (ALLEY[0], ALLEY[1], -STREET[2] - 8.0, -STREET[2]),
           (RUN_X[0], RUN_X[1], RUN_Z[0], RUN_Z[1]),
           RUN_OUT,
           (LINK_X[0], LINK_X[1], RUN_Z[1], -TOWER[2]),
           (TOWER[0], TOWER[1], -TOWER[2], TOWER[2]),
           DRAWER,
           (SUBWAY[0], SUBWAY_HOLE, SUBWAY[2], SUBWAY[3]),
           CINEMA, OASIS]
    return [h.r(*r) for r in cut]


def _ground(b: kit.RelayArea, hh: Sequence[Half]) -> None:
    """The sand in both bulbs, with everything that is dug out of it; the
    station's floor in the neck; and the velvet of the case outside."""
    mx, mz = b.half_x + b.margin, b.half_z + b.margin
    for h in hh:
        t = tone(h)
        pieces = carve(h.r(NECK_X, mx, -mz, mz), _holes(h))
        kit.plate(b, pieces, 0.0, 0.6, t["s1"], studs=True)
        kit.plate(b, pieces, -0.6, 5.4, t["soil"])
        # outside the waist: the case's floor, and the velvet laid on it
        for sz in (-1, 1):
            slab(b, h.r(0.0, NECK_X, *zz(sz, NECK_Z, mz)), 0.0, 6.0, t["velvet3"])
    _velvet(b, hh)
    stairs = [h.r(DOWN[0], DOWN_HOLE, *zz(sz, *DOWN_Z)) for h in hh for sz in (-1, 1)]
    floor = carve(rect(-NECK_X, NECK_X, -NECK_Z, NECK_Z), stairs + [rect(-8.0, 8.0, -8.0, 8.0)])
    kit.plate(b, floor, 0.0, 0.6, TILE_A, studs=True)
    kit.plate(b, floor, -0.6, 5.4, WALNUT_DARK)
    # the well: a glass eye in the station's floor, the undercroft under it
    slab(b, rect(-8.0, 8.0, -8.0, 8.0), 0.0, 1.2, GLASS_FLOOR, material="glass", alpha=0.42)


def _velvet(b: kit.RelayArea, hh: Sequence[Half]) -> None:
    """The case's padding: up to the glass's shoulders outside the waist and
    round the far corners, buttoned, with a roll of it along the foot of the
    glass."""
    for h in hh:
        t = tone(h)
        for sz in (-1, 1):
            # quilted between the bulbs (a tile of the print to a pad)
            for i in range(3):
                for j in range(8):
                    wrapped(slab(b, h.r(NECK_X * i / 3.0, NECK_X * (i + 1) / 3.0,
                                        *zz(sz, NECK_Z + 19.0 * j, NECK_Z + 19.0 * (j + 1))),
                                 VELVET_Y, VELVET_Y, t["velvet"], decal="hourglass_quilt"))
            x = NECK_X
            while x < HALF[0] - 0.1:
                x1 = min(x + 6.0, HALF[0])
                near = max(glass(x), glass(x1)) + 2.4 if x < END_X else 0.0
                if x1 > END_X + 0.1:
                    near = 60.0
                near = round(min(near, HALF[1] - 3.0), 1)
                if HALF[1] - near > 6.0:
                    slab(b, h.r(x, x1, *zz(sz, near, HALF[1])), VELVET_Y, VELVET_Y,
                         t["velvet"] if int(x / 6) % 2 else t["velvet4"])
                    # the roll it is finished with, all along the glass
                    opening = CRACK if sz > 0 else PORT
                    if not (x1 > opening[0] - 1.0 and x < opening[1] + 1.0):
                        hbox(h, x, x1, VELVET_Y, VELVET_Y + 1.8 + (0.12 if int(x) % 12 else 0.0),
                             *zz(sz, near, near + 3.4), t["velvet2"])
                x = x1
    # the rim of the case: walnut, a brass line let into it all round
    hx, hz, m = HALF[0], HALF[1], b.margin
    kit.room_walls(b, rect(-hx - m, hx + m, -hz - m, hz + m), m, 0.0, RIM_Y, WALNUT)
    # (and nobody climbs out over it)
    kit.room_walls(b, rect(-hx - 1.0, hx + 1.0, -hz - 1.0, hz + 1.0), 0.9, RIM_Y, 90.0, GLASS_C, alpha=0.0)
    for sz in (-1, 1):
        z = sz * hz
        for y0, y1, c in ((RIM_Y - 3.0, RIM_Y - 2.2, BRASS), (6.0, 6.5, BRASS_DARK)):
            box(b, -hx, hx, y0, y1, *zz(1, z, z - sz * 0.12), c, collide=False, material="metal")
        box(b, -hx - m - 1.0, hx + m + 1.0, -44.0, RIM_Y - 0.5, *zz(sz, hz + m, hz + m + 1.0), WALNUT_DARK,
            collide=False)
    for sx in (-1, 1):
        x = sx * hx
        for y0, y1, c in ((RIM_Y - 3.0, RIM_Y - 2.2, BRASS), (6.0, 6.5, BRASS_DARK)):
            box(b, *zz(1, x, x - sx * 0.12), y0, y1, -hz, hz, c, collide=False, material="metal")
        box(b, *zz(sx, hx + m, hx + m + 1.0), -44.0, RIM_Y - 0.5, -hz - m, hz + m, WALNUT_DARK, collide=False)
        # brass corners, as every good case has
        for sz in (-1, 1):
            box(b, *zz(sx, hx - 14.0, hx + m + 1.6), RIM_Y, RIM_Y + 0.8, *zz(sz, hz + 1.0, hz + m + 1.6), BRASS,
                material="metal")
            box(b, *zz(sx, hx + 1.0, hx + m + 1.6), RIM_Y, RIM_Y + 0.8, *zz(sz, hz - 14.0, hz + 1.0), BRASS,
                material="metal")


# ==================================================================== glass
def _glass_walls(b: kit.RelayArea, hh: Sequence[Half]) -> None:
    """What stops a body where the glass is drawn (static/js/worlds/
    blackout_relay/hourglass.js draws it, from the same profile): clear
    blocks stepping round it, open at the foot where there is a hole in it.
    They go straight up from where the glass meets the sand, so that nobody
    can stand on the lean of it -- but along the rail, which is hung where
    the glass is thirty up, they step out to it under the deck."""
    lean = RAIL_Y - 3.0
    for h in hh:
        for sz in (-1, 1):
            opening = CRACK if sz > 0 else PORT
            rail_end = 156.0 if sz > 0 else END_X
            for y0, y1, long in ((-12.0, lean, 4.0), (lean, 70.0, 8.0)):
                x = NECK_X
                while x < END_X - 0.1:
                    # (four units at a time where it turns in sharply)
                    x1 = 60.0 if x < 59.0 else min(END_X, x + (long if x < 235.0 else 4.0))
                    at = lean if y0 > 0.0 and x1 <= rail_end + 0.1 else 0.0
                    g0, g1 = glass(x, at), glass(x1, at)
                    z0, z1 = min(g0, g1) - 0.8, max(g0, g1) + 2.4
                    gap = y0 < 0.0 and opening[0] - 0.1 <= x and x1 <= opening[1] + 0.1
                    # (a hair off the grid everything else stands on)
                    hbox(h, x + 0.017, x1 + 0.017, (14.0 if gap else y0) - 0.013, y1 - 0.013,
                         *zz(sz, round(z0, 2), round(z1, 2)), GLASS_C, alpha=0.0)
                    x = x1
        # the brass cap the bulb ends in (drawn by the script)
        hbox(h, END_X + 0.017, END_X + 3.0, -6.013, 70.0, -96.0, 96.0, GLASS_C, alpha=0.0)


# ===================================================================== neck
DIAL_ROWS = (L1, 18.0, 20.5, 23.0, 26.0, L2, 33.3, 36.6, 40.0, 43.6, 47.2, 51.0, 54.4, 57.8, 61.2, 64.6, 68.0,
             71.4, 74.8, 78.2, 81.6, 85.0, 88.4, 91.8, 95.2, 98.6, 102.0, 105.0, 107.6)
DIAL_RINGS = (23.0, 43.0, 63.0)


def _dial_wall(b, h: Half) -> None:
    """The collar above the terrace: a round wall that fills the glass's rim
    and is a clock face as big as a cathedral window -- a dark middle for the
    works, team enamel, the ivory chapter ring, brass outside -- cut for the
    tube, for the gallery's two arches and for the doors onto the rail."""
    t = tone(h)
    colours = (t["enamel2"], t["enamel"], t["ivory"], t["metal2"])
    holes = ((-23.0, -12.0, L1, 26.0), (12.0, 23.0, L1, 26.0),
             (-42.0, -28.0, L2, 40.0), (28.0, 42.0, L2, 40.0),
             (-TUBE_R, TUBE_R, L2, 51.0))
    for y0, y1 in zip(DIAL_ROWS, DIAL_ROWS[1:]):
        mid = (y0 + y1) / 2.0
        w = round(glass(NECK_X, mid) - 0.6, 1)
        dy = abs(mid - AXIS_Y) / DIAL_K
        marks = [round(math.sqrt(r * r - dy * dy), 1) if r > dy else 0.0 for r in DIAL_RINGS]
        cuts = [(lo, hi) for lo, hi, a, c in holes if a < y1 - 0.1 and c > y0 + 0.1]
        edges = sorted({-w, w} | {s * m for m in marks if 0.0 < m < w for s in (-1, 1)} |
                       {v for c in cuts for v in c if -w < v < w})
        for lo, hi in zip(edges, edges[1:]):
            z = (lo + hi) / 2.0
            if hi - lo < 0.05 or any(a <= z <= c for a, c in cuts):
                continue
            band = sum(1 for m in marks if abs(z) >= m)
            hbox(h, 54.0, NECK_X, y0, y1, lo, hi, colours[band], **({"material": "metal"} if band == 3 else {}))


NUMERALS = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")


def _numerals(b, h: Half) -> None:
    """The hours round the ivory, in strokes of dark enamel, each standing on
    the middle of the face, and the minutes round the edge."""
    t = tone(h)
    x = h.x(NECK_X + 0.2)

    def spot(a, r, u=0.0):
        # clockwise from twelve as seen from the bulb; ``u`` to the right
        out = (math.sin(a), math.cos(a))
        side = (math.cos(a), -math.sin(a))
        zc, yc = out[0] * r + side[0] * u, out[1] * r + side[1] * u
        return [x, AXIS_Y + yc * DIAL_K, -h.sx * zc]

    def stroke(a, u0, r0, u1, r1, w):
        rod(b, spot(a, r0, u0), spot(a, r1, u1), w, t["numeral"])
    for n, text in enumerate(NUMERALS):
        a = n * math.pi / 6.0
        if n in (5, 6, 7):
            continue                       # (these are behind the porch)
        widths = {"I": 2.6, "V": 5.6, "X": 6.0}
        total = sum(widths[ch] for ch in text)
        at = -total / 2.0
        for ch in text:
            m, half = at + widths[ch] / 2.0, widths[ch] / 2.0 - 0.7
            if ch == "I":
                stroke(a, m, 46.4, m, 59.6, 1.5)
            elif ch == "V":
                stroke(a, m - half, 59.6, m, 46.4, 1.5)
                stroke(a, m + half, 59.6, m, 46.4, 1.0)
            else:
                stroke(a, m - half, 59.6, m + half, 46.4, 1.5)
                stroke(a, m + half, 59.6, m - half, 46.4, 1.0)
            at += widths[ch]
    for k in range(60):
        a = k * math.pi / 30.0
        if k % 5 and spot(a, 62.4)[1] > L1 + 0.5:
            rod(b, spot(a, 60.4), spot(a, 62.4), 0.6, t["numeral"])


def _neck(b: kit.RelayArea, hh: Sequence[Half]) -> None:
    """The Neck: the station round the throat of the glass.  Muster halls
    east and west with the clockmaker's gallery on their roofs; a gear hall
    north and south, straight through, with the stairs up to the gallery,
    on up to the walks beside the tube, and down to the undercroft; and the
    atrium in the middle with the river going past over it."""
    for h in hh:
        t = tone(h)
        # the muster hall
        holed_wall(b, "z", h.x(25.0), 2.0, -24.0, 24.0, 0.0, 13.0, t["wall"],
                   holes=[(9.0, 17.0, -1.0, 9.0), (-17.0, -9.0, -1.0, 9.0)])
        for sz in (-1, 1):
            hbox(h, 26.0, 54.0, 0.0, 13.0, *zz(sz, 22.0, 24.0), t["wall"])
            # its panelling and the lockers down the side
            hbox(h, 26.0, 54.0, 0.0, 3.4, *zz(sz, 21.86, 22.0), WALNUT, collide=False)
            hbox(h, 26.0, 54.0, 3.4, 3.8, *zz(sz, 21.84, 22.0), t["metal"], collide=False, material="metal")
            hsign(h, 40.0, 8.0, sz * 22.0, 20.0, 6.0, "z-" if sz > 0 else "z+",
                  "8:15 LATE   9:40 LATER   10:05 TOO LATE" if sz > 0 else "TIME WAITS FOR NO ONE. TAKE A TICKET.", *CARD)
        hbox(h, 24.0, 54.0, 13.0, L1, -24.0, 24.0, t["tile"], studs=True)
        strip_light(b, h.x(40.0), 10.0, 13.0, 22.0, "x", t["glow"])
        strip_light(b, h.x(40.0), -10.0, 13.0, 22.0, "x", t["glow"])
        hbox(h, 26.0, 54.0, 0.0, 0.08, -5.0, 5.0, t["velvet"], collide=False)
        for z in (-5.0, 5.0):
            hbox(h, 26.0, 54.0, 0.0, 0.1, z - 0.3, z + 0.3, t["metal"], collide=False)
        for i in range(2):
            for z in (-17.0, -6.4, 6.4, 17.0):
                b.muster(h.team, h.x(33.0 + 12.6 * i), 0.0, z, h.yaw_out)
        h.sign(53.64, 11.6, 0.0, 12.0, 2.6, "sign_%s" % h.team, "x+")
        # over its doors into the atrium: whose day it is
        words = "LEAVING: THE LAST MINUTE" if h.sx < 0 else "LEAVING: THE FIRST MINUTE"
        hsign(h, 24.0, 11.2, 0.0, 16.0, 2.2, "x-", words, *PLATE)
        # the collar: its foot (behind the porch) and its round face above
        holed_wall(b, "z", h.x(56.0), 4.0, -NECK_Z, NECK_Z, 0.0, L1, WALNUT_LIGHT,
                   holes=[(-7.0, 7.0, -1.0, 10.0), (34.0, 46.0, -1.0, 10.0),
                          (-46.0, -34.0, -1.0, 10.0)])
        _dial_wall(b, h)
        _numerals(b, h)
        for sz in (-1, 1):
            _gear_hall(b, h, sz)
        # rails round the atrium, on the gallery and on the walks
        hbox(h, 24.0, 24.6, L1, L1 + 2.6, -24.0, 24.0, BRASS, material="metal")
        # frames round the ways out through the dial
        for sz in (-1, 1):
            for lo, hi, y0, y1 in ((12.0, 23.0, L1, 26.0), (28.0, 42.0, L2, 40.0)):
                for z in (lo - 0.5, hi + 0.5):
                    hbox(h, NECK_X, NECK_X + 0.9, y0, y1 + 1.0, *zz(sz, z - 0.5, z + 0.5), t["metal"],
                         material="metal")
                hbox(h, NECK_X, NECK_X + 0.9, y1, y1 + 1.0, *zz(sz, lo, hi), t["metal"], material="metal")
    # the outer walls: walnut below, tall glazed windows above, a door out
    # onto the velvet in the middle of each
    for sz in (-1, 1):
        windows = []
        for a, c in ((12.0, 24.0), (29.0, 41.0)):
            windows += [(a, c, 18.0, 41.0), (-c, -a, 18.0, 41.0)]
        holed_wall(b, "x", sz * 61.0, 2.0, -54.0, 54.0, 0.0, 44.0, WALNUT,
                   holes=[(-7.0, 7.0, -1.0, 11.0)] + windows, glass=True)
        face, back = ("z+", "z-") if sz > 0 else ("z-", "z+")
        # pilasters, a cornice and the great dial over the door, outside
        for x in (-48.0, -26.5, -9.6, 9.6, 26.5, 48.0):
            box(b, x - 1.4, x + 1.4, VELVET_Y, 44.0, *zz(sz, 62.0, 63.0), BRASS, material="metal")
        for a, c in ((12.0, 24.0), (29.0, 41.0)):
            for sx in (-1, 1):
                for y in (17.0, 41.0):
                    box(b, *zz(sx, a - 0.8, c + 0.8), y, y + 1.0, *zz(sz, 62.0, 62.8), BRASS_DARK, material="metal")
                for k in (1, 2):
                    m = a + (c - a) * k / 3.0
                    box(b, *zz(sx, m - 0.3, m + 0.3), 18.0, 41.0, *zz(sz, 60.6, 61.4), BRASS_DARK, material="metal")
        box(b, -54.0, 54.0, 44.0, 46.0, *zz(sz, 58.6, 64.0), BRASS_DARK, material="metal")
        panel(b, 0.0, 14.0, sz * 62.0, 15.0, 3.6, face, WALNUT_DARK,
              decal=sign("THE NECK", *BRASSY, 15.0, 3.6), d=0.16)
        panel(b, 0.0, 14.4, sz * 60.0, 17.0, 3.4, back, WALNUT_DARK,
              decal=sign("WATCH TRAY" if sz > 0 else "CANDLE'S EDGE", *BRASSY, 17.0, 3.4), d=0.16)
        b.rig("hourglass_dial", 0.0, 30.0, sz * 62.2, yaw=0.0 if sz > 0 else math.pi, r=8.4, real=1)
        # the throat's walks, thirty up, either side of the tube
        box(b, -54.0, 54.0, L2 - 1.6, L2, *zz(sz, 14.0, 24.0), BRASS_DARK, studs=True, material="metal")
        for z, lo, hi in ((sz * 14.3, -54.0, 54.0), (sz * 23.7, -48.0, 48.0)):
            box(b, lo, hi, L2, L2 + 2.4, z - 0.3, z + 0.3, BRASS, material="metal")
        for x in (-36.0, 36.0):
            box(b, x - 1.2, x + 1.2, L1, L2 - 1.6, *zz(sz, 17.8, 20.2), BRASS, material="metal")
        # the gallery's side walks across the atrium
        box(b, -34.0, 34.0, L1 - 1.6, L1, *zz(sz, 24.0, 33.0), WALNUT_LIGHT, studs=True)
        box(b, -24.0, 24.0, L1, L1 + 2.6, *zz(sz, 24.0, 24.6), BRASS, material="metal")
        box(b, -14.0, 14.0, L1, L1 + 2.6, *zz(sz, 32.4, 33.0), BRASS, material="metal")
        # lamps under it, and the works on the hall's wall
        for x in (-22.0, 22.0):
            strip_light(b, x, sz * 28.5, L1 - 1.6, 12.0, "x", "#ffd890")
        b.rig("hourglass_train", 0.0, 22.0, sz * 59.4, yaw=math.pi if sz > 0 else 0.0, s=1.0, seed=sz)
    # a pendulum over the well, hung from the tube; lamps under the walks;
    # each team's colours let down into the hall on its own side
    b.rig("hourglass_foucault", 0.0, 29.6, 0.0, long=21.4, r=13.0)
    for h in hh:
        for sz in (-1, 1):
            hbox(h, 30.0, 42.0, L2 - 1.9, L2 - 1.6, *zz(sz, 17.0, 21.0), "#ffe6a8", material="neon", collide=False)
            hbox(h, 4.0, 16.0, L2 - 1.9, L2 - 1.6, *zz(sz, 17.0, 21.0), "#ffe6a8", material="neon", collide=False)
            for x in (9.0, 21.0):
                hpanel(h, x, 21.6, sz * 14.0, 6.4, 13.6, "z-" if sz > 0 else "z+", h.colour,
                       decal="banner_%s" % h.team, d=0.16)
                hbox(h, x - 3.6, x + 3.6, 28.0, 28.38, *zz(sz, 13.5, 13.97), BRASS, collide=False, material="metal")
    # the tube the river runs in is drawn; this is what is solid of it
    box(b, -54.0, 54.0, 31.0, 49.0, -9.0, 9.0, GLASS_C, alpha=0.0)
    # the vault's springing: ribs of brass over the hall, wall to wall
    for i in range(7):
        x = -48.0 + 16.0 * i
        n = 14
        for k in range(n):
            a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
            p0 = [x, 45.0 + 60.0 * math.sin(a0), 61.0 * math.cos(a0)]
            p1 = [x, 45.0 + 60.0 * math.sin(a1), 61.0 * math.cos(a1)]
            rod(b, p0, p1, 1.5, BRASS, material="metal")
    box(b, -54.0, 54.0, 104.2, 105.8, -0.9, 0.9, BRASS_LIGHT, collide=False, material="metal")
    for a in (0.55, 1.05, math.pi - 1.05, math.pi - 0.55):
        y, z = 45.0 + 60.0 * math.sin(a), 61.0 * math.cos(a)
        rod(b, [-54.0, y, z], [54.0, y, z], 1.0, BRASS_DARK, material="metal")
    # inlaid round the well: the hours, in brass
    for k in range(12):
        a = k * math.pi / 6.0
        b.box([math.sin(a) * 17.0, 0.04, math.cos(a) * 17.0], [1.2 if k % 3 else 2.2, 0.08, 4.6], BRASS,
              r=[0.0, a, 0.0], collide=False, material="metal")
    for sz in (-1, 1):
        for sx in (-1, 1):
            box(b, *zz(sx, 8.0, 8.8), 0.0, 1.4, *zz(sz, 1.0, 8.8), BRASS, material="metal")
            box(b, *zz(sx, 1.0, 8.0), 0.0, 1.4, *zz(sz, 8.0, 8.8), BRASS, material="metal")


def _gear_hall(b: kit.RelayArea, h: Half, sz: int) -> None:
    """Half of one of the two gear halls: the way straight through the neck
    past the machinery, and all the stairs."""
    t = tone(h)

    def z(a, c):
        return zz(sz, a, c)
    # down to the undercroft, along the muster hall's wall
    h.flight_x(DOWN[0], DOWN[1], *z(*DOWN_Z), 0.0, DEEP, WALNUT_LIGHT, fill=DEEP, lights=t["glow"])
    for a, c, za, zc in ((DOWN[0], 24.0, 23.4, 24.0), (DOWN[0], DOWN_HOLE, 33.0, 33.6),
                         (DOWN_HOLE, DOWN_HOLE + 0.6, 24.0, 33.0)):
        hbox(h, a, c, 0.0, 2.6, *z(za, zc), BRASS, material="metal")
    hsign(h, DOWN_HOLE + 0.6, 6.2, sz * 28.5, 8.0, 2.4, "x+", "LOST HOURS (down)", *BRASSY)
    for zp in (24.6, 32.4):
        hbox(h, DOWN_HOLE, DOWN_HOLE + 0.6, 2.6, 7.6, *z(zp - 0.3, zp + 0.3), BRASS, material="metal")
    hbox(h, DOWN_HOLE, DOWN_HOLE + 0.6, 4.8, 7.6, *z(24.9, 32.1), WALNUT_DARK)
    # up to the gallery, and on up to the walks
    h.flight_x(50.0, 26.0, *z(50.0, 60.0), 0.0, L1, WALNUT_LIGHT, fill=0.0, lights=t["glow"])
    hbox(h, 14.0, 26.0, L1 - 1.6, L1, *z(33.0, 60.0), WALNUT_LIGHT, studs=True)
    h.flight_x(26.0, 48.0, *z(38.0, 48.0), L1, L2, WALNUT_LIGHT, fill=L1 - 1.6, lights=t["glow"])
    hbox(h, 48.0, 54.0, L2 - 1.6, L2, *z(24.0, 60.0), BRASS_DARK, studs=True, material="metal")
    # rails: the landing's edges, the gallery's
    hbox(h, 14.0, 14.6, L1, L1 + 2.6, *z(33.0, 60.0), BRASS, material="metal")
    hbox(h, 25.4, 26.0, L1, L1 + 2.6, *z(33.6, 37.4), BRASS, material="metal")
    hbox(h, 26.0, 34.0, L1, L1 + 2.6, *z(32.4, 33.0), BRASS, material="metal")
    hbox(h, 33.4, 34.0, L1, L1 + 2.6, *z(24.0, 32.4), BRASS, material="metal")
    hbox(h, 48.0, 48.6, L2, L2 + 2.4, *z(24.0, 37.4), BRASS, material="metal")
    hbox(h, 48.0, 48.6, L2, L2 + 2.4, *z(48.6, 60.0), BRASS, material="metal")
    # posts that carry the landing
    for x, zp in ((15.2, 35.0), (15.2, 58.6), (24.8, 35.0)):
        hbox(h, x - 0.9, x + 0.9, 0.0, L1 - 1.6, *z(zp - 0.9, zp + 0.9), BRASS, material="metal")
    # a workbench under a lamp, a rack of mainsprings, a crate of wheels:
    # something to duck behind
    hbox(h, 28.0, 36.0, 0.0, 2.8, *z(36.6, 39.0), WALNUT, studs=True)
    hbox(h, 27.6, 36.4, 2.8, 3.2, *z(36.2, 39.4), WALNUT_LIGHT)
    b.rig("hourglass_bench", h.x(32.0), 3.2, sz * 37.8, seed=h.sx * 2 + sz)
    hbox(h, 1.6, 6.0, 0.0, 2.6, *z(35.0, 38.0), t["wood"], studs=True)
    hbox(h, 29.0, 33.0, L1, L1 + 3.0, *z(4.0, 8.0), WALNUT, studs=True)
    hbox(h, 44.0, 48.0, L1, L1 + 3.0, *z(3.0, 9.0), t["wood"], studs=True)


def _porch(b: kit.RelayArea, h: Half) -> None:
    """The collar's porch into the bulb: three arches through it, the
    terrace on top, a grand stair up each end of it."""
    t = tone(h)
    x0, x1 = NECK_X, PORCH_X
    for lo, hi in ((7.0, 34.0), (46.0, NECK_Z)):
        for sz in (-1, 1):
            hbox(h, x0, x1, 0.0, 13.4, *zz(sz, lo, hi), WALNUT)
    for lo, hi in ((-7.0, 7.0), (34.0, 46.0), (-46.0, -34.0)):
        hbox(h, x0, x1, 10.0, 13.4, lo, hi, WALNUT_LIGHT)
        strip_light(b, h.x((x0 + x1) / 2.0), (lo + hi) / 2.0, 10.0, 10.0, "x", t["glow"])
        # an arch of brass round each way through
        hpanel(h, x1, 11.6, (lo + hi) / 2.0, hi - lo + 3.0, 2.6, "x+", t["metal"], d=0.5, collide=True)
        for z in (lo - 0.9, hi + 0.9):
            hbox(h, x1, x1 + 0.9, 0.0, 10.3, z - 0.9, z + 0.9, t["metal"], material="metal")
    hbox(h, x0, x1, 13.4, L1, -NECK_Z, NECK_Z, t["tile"], studs=True)
    hbox(h, x1 - 1.0, x1, L1, L1 + 1.9, -46.0, 46.0, t["metal"], material="metal")
    for z in (-46.0, -23.0, 0.0, 23.0, 46.0):
        hbox(h, x1 - 1.5, x1 + 0.5, L1, L1 + 3.4, z - 1.0, z + 1.0, t["metal2"], material="metal")
        h.sphere(x1 - 0.5, L1 + 4.4, z, 2.2, 2.2, 2.2, t["glow"], collide=False, material="neon")
    # a band of brass let into the terrace, planters for something to hide behind
    for z in (-34.0, 34.0):
        hbox(h, 62.0, 68.0, L1, L1 + 2.2, z - 3.0, z + 3.0, WALNUT, studs=True)
        b.rig("hourglass_topiary", h.x(65.0), L1 + 2.2, z, seed=z + h.sx, c=LEAF, d=LEAF_DARK)
    for sz in (-1, 1):
        h.flight_x(98.0, x1, *zz(sz, 48.0, 60.0), 0.0, L1, t["stone"], fill=0.0)
        hbox(h, x1, 98.0, 0.0, 1.6, *zz(sz, 47.0, 48.0), t["stone2"])
        # the team's banner either side of the middle arch
        hpanel(h, x1, 6.6, sz * 20.5, 9.0, 11.0, "x+", h.colour, decal="banner_%s" % h.team, d=0.16)
        hpanel(h, x1, 6.4, sz * 54.0, 11.0, 11.0, "x+", BRASS_DARK, decal="hourglass_engrave", d=0.16)
        for z in (15.4, 25.6):
            hbox(h, x1, x1 + 0.7, 0.0, 13.4, *zz(sz, z - 0.4, z + 0.4), t["metal2"], material="metal")
    hpanel(h, x1, 14.2, 0.0, 22.0, 1.5, "x+", WALNUT_DARK, d=0.16,
           decal=sign("MIND THE GAP BETWEEN THEN AND NOW", WALNUT_DARK, "#ffd878", 22.0, 1.5))


def _undercroft(b: kit.RelayArea, hh: Sequence[Half]) -> None:
    """Under the neck: a tall hall on the glass floor where everybody's own
    hourglass stands on the shelves, running, and the Lost Hours start."""
    slab(b, rect(-NECK_X, NECK_X, -33.0, 33.0), DEEP, 1.0, GLASS_FLOOR, material="glass", alpha=0.55)
    for sz in (-1, 1):
        box(b, -NECK_X, NECK_X, DEEP - 1.0, -6.0, *zz(sz, 33.0, 35.0), WALNUT)
        face = "z-" if sz > 0 else "z+"
        # shelf on shelf of them, in arches of brass
        for x in (-5.4, 5.4):
            panel(b, x, DEEP + 9.0, sz * 33.0, 9.8, 15.0, face, WALNUT_LIGHT, decal="hourglass_shelves", material="neon", d=0.16)
        for x in (-10.8, 0.0, 10.8):
            box(b, x - 0.5, x + 0.5, DEEP, DEEP + 17.0, *zz(sz, 32.2, 33.0), BRASS, material="metal")
        box(b, -11.3, 11.3, DEEP + 17.0, DEEP + 18.0, *zz(sz, 32.0, 33.0), BRASS, material="metal")
        panel(b, 0.0, DEEP + 1.0, sz * 33.0, 8.0, 1.4, face, WALNUT_DARK,
              decal=sign("PLEASE DO NOT TURN", WALNUT_DARK, "#ffd878", 8.0, 1.4), d=0.17)
    # the plinth under the well, and the biggest of them all on it
    box(b, -6.0, 6.0, DEEP, DEEP + 1.4, -6.0, 6.0, WALNUT, studs=True)
    box(b, -4.6, 4.6, DEEP + 1.4, DEEP + 2.6, -4.6, 4.6, BRASS_DARK, studs=True, material="metal")
    b.rig("hourglass_timer", 0.0, DEEP + 2.6, 0.0, s=3.6, seed=0.0, c="#ffd35a", big=1)
    b.rig("hourglass_below", 0.0, DEEP - 1.0, 0.0, half=58.0, wide=64.0, seed=0)
    box(b, -2.6, 2.6, DEEP + 2.6, DEEP + 12.4, -2.6, 2.6, GLASS_C, alpha=0.0)
    for h in hh:
        t = tone(h)
        holed_wall(b, "z", h.x(57.0), 2.0, -33.0, 33.0, DEEP, -6.0, WALNUT_DARK,
                   holes=[(-HALL_Z, HALL_Z, DEEP - 1.0, DEEP + 13.0)])
        for sz in (-1, 1):
            # pillars with lamps on them
            hbox(h, 17.0, 20.0, DEEP + 1.6, -6.0, *zz(sz, 14.0, 17.0), BRASS, material="metal")
            hbox(h, 16.4, 20.6, DEEP, DEEP + 1.6, *zz(sz, 13.4, 17.6), BRASS_DARK, material="metal")
            hbox(h, 16.7, 20.3, DEEP + 11.0, DEEP + 12.6, *zz(sz, 13.7, 17.3), t["glow"], material="neon",
                 collide=False)
            # a chest of spare ones on the floor, running anyway
            hbox(h, 26.0, 36.0, DEEP, DEEP + 3.0, *zz(sz, 12.0, 16.0), WALNUT_LIGHT, studs=True)
            hpanel(h, 31.0, DEEP + 1.6, sz * 12.0, 8.0, 2.0, "z-" if sz > 0 else "z+", CREAM,
                   decal=sign("SPARE TIME", CREAM, "#7a2432", 8.0, 2.0))
            for dx in (-3.0, 0.0, 3.0):
                b.rig("hourglass_timer", h.x(31.0 + dx), DEEP + 3.0, sz * 14.0, s=1.0,
                      seed=dx + h.sx * 2 + sz, c=t["s3"])
            # shelves by the way out, the team's own
            hpanel(h, 56.0, DEEP + 8.0, sz * 20.5, 20.0, 13.0, "x-", WALNUT_LIGHT, decal="hourglass_shelves", material="neon", d=0.16)
            hbox(h, 55.2, 56.0, DEEP, DEEP + 15.0, *zz(sz, 9.4, 10.2), t["metal"], material="metal")
            hbox(h, 55.2, 56.0, DEEP, DEEP + 15.0, *zz(sz, 30.8, 31.6), t["metal"], material="metal")
        strip_light(b, h.x(30.0), 0.0, -6.0, 36.0, "x", t["glow"])
        hpanel(h, 56.0, DEEP + 15.0, 0.0, 18.0, 3.0, "x-", WALNUT_DARK, d=0.18,
               decal=sign("THE LOST HOURS", *BRASSY, 18.0, 3.0))


# =============================================================== lost hours
def _hours(b: kit.RelayArea, h: Half) -> None:
    """The Lost Hours: a tall gallery on the glass floor from the undercroft
    to the bottom of the tower, a room either side for every hour anybody
    ever lost, and a door from each room to the next."""
    t = tone(h)
    x_end = TOWER[0]
    y0, y1 = DEEP, HALL_C
    # the gallery's floor is the glass itself; what lies under it, lost
    slab(b, h.r(NECK_X, TOWER[0], -HALL_Z, HALL_Z), y0, 1.0, GLASS_FLOOR, material="glass", alpha=0.5)
    b.rig("hourglass_below", h.x(136.0), y0 - 1.0, 0.0, half=78.0, seed=h.sx)
    slab(b, h.r(NECK_X, x_end, -ROOM_Z - 1.6, ROOM_Z + 1.6), y1 + 2.0, 2.0, t["soil"])
    # the walls between the gallery and the rooms, a wide way into each
    ways = [((a + c) / 2.0 - 6.0, (a + c) / 2.0 + 6.0, y0 - 1.0, y0 + 11.0) for a, c in ROOMS]
    for sz in (-1, 1):
        lo, hi = h.xs(NECK_X, x_end)
        holes = [tuple(sorted((h.x(p), h.x(q)))) + (r, s) for p, q, r, s in ways]
        holed_wall(b, "x", sz * (HALL_Z + 0.75), 1.5, lo, hi, y0 - 1.0, y1, t["plaster"], holes=holes)
        # the back walls, with the way on out of the last room
        gap = LOBBY[:2] if sz > 0 else WICKET
        holes = [tuple(sorted((h.x(gap[0]), h.x(gap[1])))) + (y0 - 1.0, y0 + 9.0)]
        holed_wall(b, "x", sz * (ROOM_Z + 0.8), 1.6, lo, hi, y0 - 1.0, y1, t["plaster"], holes=holes)
        zlo, zhi = sorted((sz * (HALL_Z + 1.5), sz * ROOM_Z))
        hbox(h, NECK_X, ROOMS[0][0], y0 - 1.0, y1, zlo, zhi, t["plaster"])
        for a, c in zip(ROOMS, ROOMS[1:]):
            door = tuple(sorted((sz * 17.0, sz * 25.0))) + (y0 - 1.0, y0 + 9.0)
            holed_wall(b, "z", h.x((a[1] + c[0]) / 2.0), c[0] - a[1], zlo, zhi, y0 - 1.0, y1,
                       t["plaster"], holes=[door])
        hbox(h, ROOMS[-1][1], x_end, y0 - 1.0, y1, zlo, zhi, t["plaster"])
        # a dado and a picture rail down the gallery
        for a, c, yy, col in ((NECK_X, 71.0, 3.0, 0), (83.0, 107.0, 3.0, 0), (119.0, 143.0, 3.0, 0),
                              (155.0, 179.0, 3.0, 0), (191.0, x_end, 3.0, 0)):
            hbox(h, a, c, y0, y0 + yy, *sorted((sz * (HALL_Z - 0.25), sz * HALL_Z)), WALNUT)
            hbox(h, a, c, y0 + yy, y0 + yy + 0.4, *sorted((sz * (HALL_Z - 0.4), sz * HALL_Z)), BRASS,
                 material="metal")
    for x in range(66, 214, 12):
        strip_light(b, h.x(float(x)), 0.0, y1, 6.0, "z", t["glow"])
    # brass hoops round the gallery, where the glass is clamped
    for x in (95.0, 131.0, 167.0, 203.0):
        for sz in (-1, 1):
            hbox(h, x - 0.8, x + 0.8, y0, y1 - 1.0, *sorted((sz * (HALL_Z - 1.0), sz * (HALL_Z - 0.4))), BRASS,
                 material="metal")
        hbox(h, x - 0.8, x + 0.8, y1 - 1.0, y1, -HALL_Z + 0.4, HALL_Z - 0.4, BRASS, material="metal")
    names = (("3 A.M.", "THE BIRTHDAY YOU FORGOT"), ("BEDTIME", "THE WAITING ROOM"),
             ("HAPPY HOUR", "RUSH HOUR"), ("DAYLIGHT SAVINGS", "THE WITCHING HOUR"))
    inks = (("#ff5aa8", "#ffb03a"), ("#8ab8ff", "#7ad8c0"), ("#ffd23a", "#ff6a3a"),
            ("#ffe88a", "#b07aff"))
    for (x0, x1), pair, ink in zip(ROOMS, names, inks):
        for k, sz in enumerate((1, -1)):
            xc = (x0 + x1) / 2.0
            hpanel(h, xc, y0 + 12.8, sz * HALL_Z, 13.0, 2.4, "z-" if sz > 0 else "z+", INK, d=0.3,
                   decal=sign(pair[k], INK, ink[k], 13.0, 2.4))
            zlo, zhi = sorted((sz * (HALL_Z + 1.5), sz * ROOM_Z))
            strip_light(b, h.x(xc), sz * 14.0, y1, 20.0, "x", ink[k])
            strip_light(b, h.x(xc), sz * 27.0, y1, 20.0, "x", ink[k])
    # what everybody gave their hours to stands down the middle of the
    # gallery: something to dodge round, and nobody shoots its whole length
    for k, x in enumerate((95.0, 131.0, 167.0)):
        hbox(h, x - 1.9, x + 1.9, y0, y0 + 1.6, -2.4, 2.4, WALNUT_DARK, studs=True)
        hbox(h, x - 1.5, x + 1.5, y0 + 1.6, y0 + 8.4, -1.9, 1.9, WALNUT)
        hbox(h, x - 1.9, x + 1.9, y0 + 8.4, y0 + 11.4, -2.4, 2.4, WALNUT_LIGHT)
        hbox(h, x - 1.4, x + 1.4, y0 + 11.4, y0 + 12.4, -1.8, 1.8, WALNUT)
        for facing in ("x-", "x+"):
            b.rig("hourglass_dial", h.x(x + (1.9 if facing == "x+" else -1.9)), y0 + 9.9, 0.0,
                  yaw=yaw_of(h, facing), r=1.25, seed=k + h.sx, how="any")
            b.rig("hourglass_pendulum", h.x(x + (1.5 if facing == "x+" else -1.5)), y0 + 7.8, 0.0,
                  yaw=yaw_of(h, facing), long=5.0, seed=k * 1.3, box=1)
    # the end of it: the time lock, which opens yesterday
    hbox(h, TOWER[0] - 1.2, TOWER[0], y0, y1, -HALL_Z, HALL_Z, t["metal2"], material="metal")
    b.rig("hourglass_lock", h.x(TOWER[0] - 1.2), y0 + 7.6, 0.0, yaw=h.yaw_in, r=6.6, c=t["metal"], d=t["metal3"])
    hsign(h, TOWER[0] - 1.2, y0 + 15.0, 0.0, 13.0, 1.5, "x-", "TIME LOCK - OPENS YESTERDAY", *PLATE)
    for sz in (-1, 1):
        hsign(h, 204.5, y0 + 9.6, sz * HALL_Z, 5.6, 2.6, "z-" if sz > 0 else "z+", "THE LONG WAY ROUND >" if sz * h.sx < 0
              else "< THE LONG WAY ROUND", *PLATE)
    _hour_rooms(b, h)
    # the way up out of the bank to Station Road: a subway stair
    sx0, sx1, z0, z1 = SUBWAY
    lx0, lx1, lz1 = LOBBY
    h.flight_x(sx0, sx1, z0, z1, 0.0, y0, t["stone"], fill=y0, lights=t["glow"])
    hbox(h, lx0, lx1, y0 - 1.0, y0, ROOM_Z + 1.6, lz1, t["tile"], studs=True)
    for za, zb in ((z0 - 1.2, z0), (z1, z1 + 1.2)):
        hbox(h, sx0, sx1, y0 - 1.0, -6.0, za, zb, TILE_A)
    hbox(h, lx0 - 1.2, lx0, y0 - 1.0, y1 + 2.0, ROOM_Z + 1.6, z0 - 1.2, TILE_A)
    hbox(h, SUBWAY_HOLE, lx1 + 1.2, -8.0, -6.0, ROOM_Z + 1.6, z1, TILE_B)
    strip_light(b, h.x(186.0), (z0 + z1) / 2.0, -8.0, 18.0, "x", t["glow"])
    hsign(h, 171.0, -13.0, z1, 16.0, 2.4, "z-", "MIND THE STEP (IT WAS HERE A MINUTE AGO)", "#f8f4ea", "#28405c")
    # ...and from the witches' room to the floor of the Runaway
    rx0, rx1, rz0, rz1 = RUN_DOWN
    h.flight_x(rx0, rx1, rz0, rz1, RUN_Y, y0, t["rock2"], fill=y0, lights=t["glow"])
    hbox(h, rx1, WICKET[1], y0 - 1.0, y0, rz0, -ROOM_Z - 1.6, t["tile"], studs=True)
    hbox(h, rx0, WICKET[1], y0 - 1.0, RUN_Y - 3.0, rz0 - 1.4, rz0, t["rock"])
    hbox(h, rx0, rx1, y0 - 1.0, RUN_Y - 3.0, rz1, rz1 + 1.4, t["rock"])
    hbox(h, WICKET[1], WICKET[1] + 1.4, y0 - 1.0, RUN_Y - 3.0, rz0 - 1.4, -SMALL_Z[1] - 1.2, t["rock"])
    hbox(h, rx1 - 1.4, rx1, y0 - 1.0, RUN_Y - 3.0, rz1 + 1.4, -ROOM_Z - 1.6, t["rock"])
    slab(b, h.r(rx1 - 1.4, WICKET[1] + 1.4, RUN_Z[1] + 1.0, -ROOM_Z - 1.6), -6.0, 7.0, t["rock3"])
    strip_light(b, h.x(186.0), -40.0, RUN_Y - 3.0, 8.0, "z", t["glow"])


def _small_hours(b: kit.RelayArea, h: Half) -> None:
    """The Small Hours: the way on from the last two rooms, a night-blue
    passage round the outside of the tower's foot to the door in its back --
    where, over a fence in a scrap of meadow, sheep are being counted."""
    t = tone(h)
    y, c = DEEP, SMALL_C
    x0, x1 = SMALL_X
    z0, z1 = SMALL_Z
    night, night2 = ("#33244e", "#46326a") if h.sx < 0 else ("#22305e", "#30447c")
    starts = {1: LOBBY[1], -1: WICKET[1]}
    for sz in (-1, 1):
        a = starts[sz]
        # floor in cobbles of two colours, walls with stars on them
        n = int((x1 - a) // 9)
        for i in range(n):
            xa, xb = a + (x1 - a) * i / n, a + (x1 - a) * (i + 1) / n
            hbox(h, xa, xb, y - 1.0, y, *zz(sz, z0, z1), night2 if i % 2 else night, studs=True)
        hbox(h, a, x1 + 1.2, y - 1.0, c, *zz(sz, z1, z1 + 1.2), night)
        hbox(h, a, x0, y - 1.0, c, *zz(sz, z0 - 1.2, z0), night)
        hbox(h, a, x1 + 1.2, c, c + 1.6, *zz(sz, z0 - 1.2, z1 + 1.2), night)
        for end, zf, f in ((x1, z1, "z-" if sz > 0 else "z+"), (x0, z0, "z+" if sz > 0 else "z-")):
            k = int(round((end - a) / 14.0))
            w = (end - a) / k
            for i in range(k):
                hpanel(h, a + w * (i + 0.5), y + 6.4, sz * zf, w - 0.1, 10.6, f, night2, decal="hourglass_stars")
        # night-lights along the wall
        for x in range(int(a) + 15, int(x1), 14):
            hbox(h, x - 0.5, x + 0.5, y, y + 1.4, *zz(sz, z1 - 1.0, z1), WALNUT_DARK)
            hbox(h, x - 0.9, x + 0.9, y + 1.4, y + 3.0, *zz(sz, z1 - 1.6, z1), "#ffd98a", material="neon")
            strip_light(b, h.x(float(x)), sz * (z0 + z1) / 2.0, c, 6.0, "z", "#8ea8ff")
        # the back leg, from the corner to the tower's back door
        hbox(h, x0, x1, y - 1.0, y, *zz(sz, 0.0, z0), night2, studs=True)
        hbox(h, TOWER[1], x0, y - 1.0, c, *zz(sz, 5.0, z0 - 1.2), night)
        hbox(h, TOWER[1], x1 + 1.2, c, c + 1.6, *zz(sz, 0.0, z0 - 1.2), night)
        hbox(h, x1, x1 + 1.2, y - 1.0, c, *zz(sz, 14.0, z1), night)
        hpanel(h, x1, y + 6.4, sz * 26.0, 21.8, 10.6, "x-", night2, decal="hourglass_stars")
        hpanel(h, x0, y + 6.4, sz * 20.0, 28.0, 10.6, "x+", night2, decal="hourglass_stars")
        strip_light(b, h.x((x0 + x1) / 2.0), sz * 24.0, c, 6.0, "x", "#8ea8ff")
        # a bedside table in each corner, the lamp still on
        hbox(h, x1 - 2.8, x1 - 0.2, y, y + 2.4, *zz(sz, z1 - 2.8, z1 - 0.2), "#8a5a34", studs=True)
        hbox(h, x1 - 1.8, x1 - 1.2, y + 2.4, y + 3.8, *zz(sz, z1 - 1.8, z1 - 1.2), t["metal"])
        hbox(h, x1 - 2.5, x1 - 0.5, y + 3.8, y + 5.2, *zz(sz, z1 - 2.5, z1 - 0.5), "#ffe2a0", material="neon")
    hbox(h, TOWER[1], x0, y + 10.0, c, -5.0, 5.0, night)
    hbox(h, TOWER[1] - 3.0, x0, y - 1.0, y, -5.0, 5.0, t["stone"], studs=True)
    # the meadow: a step up behind a rail, and a painted sky
    hbox(h, x1, 299.0, y - 1.0, y + 0.8, -14.0, 14.0, "#4a9a56", studs=True)
    hbox(h, 299.0, 300.2, y - 1.0, c, -15.2, 15.2, "#2a3a86")
    for sz in (-1, 1):
        hbox(h, x1 + 1.2, 299.0, y - 1.0, c, *zz(sz, 14.0, 15.2), "#2a3a86")
    hbox(h, x1 + 1.2, 300.2, c, c + 1.6, -15.2, 15.2, night)
    hbox(h, x1, x1 + 1.2, c - 1.6, c, -14.0, 14.0, night2)
    hpanel(h, 299.0, y + 6.4, 0.0, 28.0, 11.2, "x-", "#2a3a86", decal="hourglass_meadow", material="neon")
    hbox(h, 293.0, 294.0, y + 0.8, y + 3.6, -0.4, 0.4, "#f8f0e0")
    hbox(h, 290.4, 298.6, y + 1.8, y + 2.3, -0.3, 0.3, "#f8f0e0")
    hbox(h, 290.4, 298.6, y + 2.8, y + 3.3, -0.3, 0.3, "#f8f0e0")
    b.rig("hourglass_sheep", h.x(294.4), y + 0.8, 0.0, yaw=0.0, span=26.0, seed=h.sx)
    hsign(h, x1 + 0.0, c - 0.8, 0.0, 14.0, 1.4, "x-", "THE SMALL HOURS - SSH, COUNTING", *PLATE)


def _hour_rooms(b: kit.RelayArea, h: Half) -> None:
    """What is in the eight rooms (the solid things the same on both halves,
    their colours and what moves in them each half's own)."""
    t = tone(h)
    y = DEEP

    def floor(k, sz, colour, decal=""):
        x0, x1 = ROOMS[k]
        zlo, zhi = sorted((sz * (HALL_Z + 1.5), sz * ROOM_Z))
        # (the doors' thresholds are floored with it)
        hbox(h, x0 - (2.0 if k else 0.0), x1, y - 1.2, y, zlo, zhi, colour, studs=not decal)
        xc = (x0 + x1) / 2.0
        hbox(h, xc - 6.0, xc + 6.0, y - 1.0, y, *sorted((sz * HALL_Z, sz * (HALL_Z + 1.5))), colour)
        if decal:
            for i in range(3):
                a, c = x0 + (x1 - x0) * i / 3.0, x0 + (x1 - x0) * (i + 1) / 3.0
                wrapped(hbox(h, a + 0.1, c - 0.1, y, y + 0.06, zlo + 0.2, zhi - 0.2, colour,
                             collide=False, decal=decal))

    def wall_paper(k, sz, colour, decal=""):
        x0, x1 = ROOMS[k]
        gap = (190.0, 199.0) if sz > 0 else (182.0, 190.0)
        spans = [(x0, x1)] if k < 3 else [(x0, gap[0]), (gap[1], x1)]
        for a, c in spans:
            n = max(1, int(round((c - a) / 11.0)))
            for i in range(n):
                xa, xc = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
                hpanel(h, (xa + xc) / 2.0, y + 8.0, sz * ROOM_Z, xc - xa - 0.05, 15.9,
                       "z-" if sz > 0 else "z+", colour, decal=decal, d=0.16)

    def b_(x0, x1, y0, y1, z0, z1, c, sz=1, **kw):
        return hbox(h, x0, x1, y + y0, y + y1, *sorted((sz * z0, sz * z1)), c, **kw)

    # ---- 3 A.M.: a diner that never shut
    floor(0, 1, "#e8e4dc", "hourglass_checker")
    wall_paper(0, 1, "#3a2a4a")
    b_(66.0, 88.0, 0.0, 3.4, 25.0, 28.0, "#c8d0d8", material="metal")
    b_(65.6, 88.4, 3.4, 3.9, 24.6, 28.4, "#e8486a")
    for x in (68.0, 72.6, 77.2, 81.8, 86.4):
        h.cyl(x, y + 1.3, 22.4, 1.8, 2.6, 1.8, "#c8d0d8", material="metal")
        h.cyl(x, y + 2.8, 22.4, 2.4, 0.5, 2.4, "#e8486a", collide=False)
    b_(61.0, 64.0, 0.0, 3.0, 11.0, 13.6, "#e8486a", studs=True)
    b_(89.6, 93.6, 0.0, 5.6, 27.0, 31.4, "#ff9a3a")          # the jukebox
    hpanel(h, 91.6, y + 3.2, 27.0, 3.4, 4.0, "z-", "#ffd23a", d=0.16, material="neon")
    hpanel(h, 77.0, y + 12.0, 31.8, 12.0, 3.0, "z-", INK, d=0.3,
           decal=sign("OPEN ALL NIGHT", INK, "#ff5aa8", 12.0, 3.0))
    hpanel(h, 77.0, y + 7.6, 31.8, 14.0, 3.6, "z-", CREAM, d=0.3,
           decal=sign("COFFEE 5c   PIE 10c   REGRETS free", CREAM, "#8a2040", 14.0, 3.6))
    b.rig("hourglass_diner", h.x(77.0), y, 25.0, seed=h.sx)

    # ---- the birthday nobody came to
    floor(0, -1, "#d8a86a", "planks")
    wall_paper(0, -1, "#ffd9e8", "hourglass_party")
    b_(68.0, 86.0, 0.0, 2.6, 17.0, 23.0, "#ffffff", -1)
    b_(67.6, 86.4, 2.6, 3.0, 16.6, 23.4, "#ff8ab8", -1)
    for x in (70.0, 77.0, 84.0):
        b_(x - 1.2, x + 1.2, 0.0, 1.6, 13.4, 15.4, "#3a8ad8", -1)
        b_(x - 1.2, x + 1.2, 0.0, 1.6, 25.0, 27.0, "#ffc83a", -1)
    h.cyl(77.0, y + 4.0, -20.0, 5.0, 2.0, 5.0, "#fff2d8")
    h.cyl(77.0, y + 5.6, -20.0, 3.4, 1.4, 3.4, "#ff8ab8")
    for x, z, s, c in ((90.0, 29.0, 3.4, "#3a8ad8"), (91.0, 25.4, 2.4, "#ffc83a"),
                       (62.6, 29.4, 3.0, "#5ac86a")):
        b_(x - s / 2, x + s / 2, 0.0, s, z - s / 2, z + s / 2, c, -1, studs=True)
        b_(x - 0.3, x + 0.3, 0.0, s + 0.06, z - s / 2 - 0.05, z + s / 2 + 0.05, "#ffffff", -1,
           collide=False)
    hpanel(h, 77.0, y + 11.6, -31.8, 20.0, 3.0, "z+", "#ffffff", d=0.3,
           decal=sign("HAPPY BELATED BIRTHDAY", "#ffffff", "#e8486a", 20.0, 3.0))
    b.rig("hourglass_party", h.x(77.0), y, -20.0, seed=h.sx)

    # ---- bedtime
    floor(1, 1, "#3a4a7a", "")
    wall_paper(1, 1, "#26356e", "hourglass_stars")
    b_(102.0, 114.0, 0.0, 2.2, 20.0, 31.0, "#8a5a34")
    b_(102.4, 113.6, 2.2, 3.4, 20.4, 30.6, "#f4f0ff", studs=True)
    b_(102.2, 113.8, 3.4, 4.0, 20.2, 26.6, t["cloth"])
    b_(101.4, 114.6, 0.0, 7.4, 31.0, 31.8, "#8a5a34")
    b_(103.6, 112.4, 3.4, 4.4, 27.6, 30.2, "#ffffff")
    b_(119.0, 126.0, 0.0, 3.0, 27.0, 31.0, "#e86a5a", studs=True)      # the toy box
    for x, z, c in ((121.0, 21.0, "#ffd23a"), (123.2, 21.8, "#3ac8a0"), (121.8, 23.4, "#e8486a")):
        b_(x - 1.0, x + 1.0, 0.0, 2.0, z - 1.0, z + 1.0, c)
    b.rig("hourglass_bedtime", h.x(108.0), y, 25.0, seed=h.sx, lamp_p=[h.x(122.5), y + 3.0, 29.0])

    # ---- the waiting room: you have been here longer than an hour
    floor(1, -1, "#a8c8b8", "")
    wall_paper(1, -1, "#cfe4d8")
    for x in (100.0, 104.4, 108.8, 117.6, 122.0, 126.4):
        b_(x - 1.7, x + 1.7, 0.0, 1.8, 28.0, 31.0, "#4a9a8a", -1)
        b_(x - 1.7, x + 1.7, 1.8, 4.6, 30.6, 31.6, "#4a9a8a", -1)
    b_(108.0, 118.0, 0.0, 1.6, 18.0, 22.6, "#c89a5a", -1, studs=True)
    b_(98.0, 103.0, 0.0, 6.0, 11.0, 13.4, "#5a6a7a", -1)
    b_(98.3, 102.7, 2.6, 5.6, 13.4, 13.5, "#6ad8f0", -1, collide=False, material="neon")
    hpanel(h, 113.0, y + 10.4, -31.8, 18.0, 3.4, "z+", "#ffffff", d=0.3,
           decal=sign("THE DENTIST WILL BE WITH YOU SHORTLY", "#ffffff", "#2a6a5a", 18.0, 3.4))
    b.rig("hourglass_waiting", h.x(113.0), y, -29.6, seed=h.sx, tank_p=[h.x(100.5), y + 4.1, -13.6])

    # ---- happy hour
    floor(2, 1, "#4a2a5a", "")
    wall_paper(2, 1, "#5a2a6a")
    for i in range(3):
        for j in range(3):
            x, z = 144.0 + i * 5.0, 14.0 + j * 5.0
            b_(x - 2.4, x + 2.4, 0.0, 0.06, z - 2.4, z + 2.4,
               ("#ff5aa8", "#ffd23a", "#3ad8c8", "#8a6aff")[(i * 2 + j) % 4], collide=False,
               material="neon")
    b_(135.0, 139.0, 0.0, 3.6, 13.0, 29.0, "#8a5a34")
    b_(134.6, 139.4, 3.6, 4.1, 12.6, 29.4, "#ffd23a")
    for z in (16.0, 21.0, 26.0):
        h.cyl(141.4, y + 1.4, z, 1.8, 2.8, 1.8, "#c8a05a")
    b_(161.0, 165.0, 0.0, 4.4, 26.0, 31.0, "#2a2230")
    b_(161.0, 165.0, 0.0, 4.4, 11.0, 14.6, "#2a2230")
    hpanel(h, 149.0, y + 11.4, 31.8, 16.0, 3.0, "z-", INK, d=0.3,
           decal=sign("2 FOR 1 ON SECOND CHANCES", INK, "#ffd23a", 16.0, 3.0))
    b.rig("hourglass_disco", h.x(149.0), HALL_C, 19.0, floor=y, seed=h.sx)

    # ---- rush hour, all of it, in here
    floor(2, -1, "#4a5058", "")
    wall_paper(2, -1, "#8a94a0")
    for x, z, c in ((140.0, 14.5, "#e8483a"), (150.5, 14.5, "#ffc83a"), (145.0, 27.0, "#3a8ad8"),
                    (156.6, 27.0, "#5ac86a")):
        kit.sedan(b, h.x(x), -z, along="x", colour=c, y=y, flip=h.sx, length=9.0)
    for x in (138.0, 144.0, 150.0, 156.0, 162.0):
        b_(x - 1.4, x + 1.4, 0.0, 0.07, 20.4, 21.0, "#ffffff", -1, collide=False)
    b_(163.0, 164.0, 0.0, 9.0, 20.0, 21.0, IRON, -1)
    for yy, c in ((8.2, "#ff3a2a"), (6.8, "#5a4a1a"), (5.4, "#1a4a2a")):
        b_(162.8, 163.0, yy - 0.6, yy + 0.6, 20.0, 21.0, c, -1, collide=False, material="neon")
    hpanel(h, 149.0, y + 11.2, -31.8, 16.0, 3.2, "z+", "#1a6a3a", d=0.3,
           decal=sign("EXPECT DELAYS UNTIL 1997", "#1a6a3a", "#ffffff", 16.0, 3.2))
    b.rig("hourglass_jam", h.x(149.0), y, -21.0, seed=h.sx)

    # ---- the Daylight Savings Bank
    floor(3, 1, "#e8dcc0", "")
    wall_paper(3, 1, "#c8b88a")
    b_(172.0, 186.0, 0.0, 3.8, 21.0, 24.0, "#f4ead0", studs=True)
    b_(172.0, 186.0, 3.8, 9.0, 22.2, 22.6, BRASS, material="metal")
    for x in (170.6, 187.4):
        b_(x - 1.2, x + 1.2, 0.0, 12.0, 21.2, 23.8, "#fff4d8")
    for x, z in ((174.0, 29.0), (179.0, 29.4), (184.0, 29.0)):
        b_(x - 2.0, x + 2.0, 0.0, 2.6, z - 1.6, z + 1.6, WALNUT_LIGHT)
    hpanel(h, 179.0, y + 11.0, 31.8, 20.0, 3.0, "z-", "#fff4d8", d=0.3,
           decal=sign("DAYLIGHT SAVINGS BANK", "#fff4d8", "#b8862a", 20.0, 3.0))
    b.rig("hourglass_daylight", h.x(179.0), y + 2.6, 29.2, seed=h.sx)

    # ---- the witching hour
    floor(3, -1, "#3a2a56", "")
    wall_paper(3, -1, "#2a1c44")
    h.cyl(176.0, y + 1.9, -21.0, 6.0, 3.8, 6.0, "#2a2a30")
    h.cyl(176.0, y + 3.75, -21.0, 5.2, 0.2, 5.2, "#8aff6a", collide=False, material="neon")
    b_(194.0, 200.0, 0.0, 11.0, 28.0, 31.4, WALNUT_DARK, -1)
    b_(168.8, 171.0, 0.0, 7.0, 26.0, 31.0, "#4a3a2a", -1)
    b_(196.0, 200.6, 0.0, 2.8, 12.0, 17.0, "#4a3a2a", -1, studs=True)
    b.rig("hourglass_dial", h.x(197.0), y + 8.2, -27.9, yaw=0.0, r=1.5, back=0, real=0)
    b.rig("hourglass_witching", h.x(176.0), y + 3.8, -21.0, seed=h.sx)




# ==================================================================== tower
def _tower(b: kit.RelayArea, h: Half) -> None:
    """The Last Minute (and blue's the First): a clocktower sunk in the sand
    to its bell chamber.  In by the arches at the top and down the stairs
    round the inside; or by the Runaway half-way down one side, or the sock
    drawer half-way down the other; or out of the Small Hours by the door in
    its back, at the bottom, where the flag stands under the lit backs of the
    clock's own faces."""
    t = tone(h)
    x0, x1, zw = TOWER
    y = DEEP
    wall_c = t["wall"]
    top = TERRACE_Y - 1.6
    # the shaft and, on top of it at the level of the sand, the arcade
    holed_wall(b, "z", h.x(x0 + 1.5), 3.0, -zw, zw, y - 1.0, top, wall_c,
               holes=[(-9.0, 9.0, 0.0, 11.0)])
    _windows_wall(b, "z", h.x(x1 - 1.5), 3.0, -zw, zw, y - 1.0, top, wall_c,
                  [(-5.0, 5.0, y - 2.0, y + 10.0), (-9.0, 9.0, 0.0, 11.0), (-22.0, -14.0, 3.0, 11.0),
                   (14.0, 22.0, 3.0, 11.0)])
    lo, hi = h.xs(x0 + 3.0, x1 - 3.0)
    for sz in (-1, 1):
        holes = [tuple(sorted((h.x(LINK_X[0]), h.x(LINK_X[1])))) + (RUN_Y, -1.6)]
        for a, c in ((223.0, 233.0), (240.0, 252.0), (259.0, 269.0)):
            holes.append(tuple(sorted((h.x(a), h.x(c)))) + (3.0, 11.0))
        _windows_wall(b, "x", sz * (zw - 1.5), 3.0, lo, hi, y - 1.0, top, wall_c, holes)
    # the bottom, and the two landings at the level of the arches
    slab(b, h.r(x0 + 3.0, x1 - 3.0, -zw + 3.0, zw - 3.0), y, 1.0, t["stone"], studs=True)
    slab(b, h.r(x0 + 3.0, 228.0, -zw + 3.0, zw - 3.0), 0.0, 1.6, t["stone2"], studs=True)
    slab(b, h.r(265.0, x1 - 3.0, -zw + 3.0, zw - 3.0), 0.0, 1.6, t["stone2"], studs=True)
    for lo_, hi_ in ((-17.0, -4.0), (4.0, 17.0)):
        hbox(h, 227.2, 228.0, 0.0, 2.2, lo_, hi_, BRASS, material="metal")
        hbox(h, 265.0, 265.8, 0.0, 2.2, lo_, hi_, BRASS, material="metal")
    for sz in (-1, 1):
        zlo, zhi = zz(sz, 17.0, zw - 3.0)
        h.flight_x(228.0, LINK_X[0], zlo, zhi, 0.0, RUN_Y, t["stone2"], fill=y, lights=t["glow"])
        hbox(h, LINK_X[0], LINK_X[1], y, RUN_Y, zlo, zhi, t["stone2"], studs=True)
        h.flight_x(LINK_X[1], 270.0, zlo, zhi, RUN_Y, y, t["stone2"], fill=y, lights=t["glow"])
        # a brass handrail down the open side
        for a, c, ya, yc in ((228.0, 240.0, 0.0, RUN_Y), (240.0, 250.0, RUN_Y, RUN_Y),
                             (250.0, 270.0, RUN_Y, y)):
            hrod(h, (a, ya + 3.2, sz * 17.2), (c, yc + 3.2, sz * 17.2), 0.35, BRASS, material="metal")
        for x, yy in ((228.0, 0.0), (240.0, RUN_Y), (250.0, RUN_Y), (260.0, -18.0), (270.0, y)):
            hbox(h, x - 0.25, x + 0.25, yy - (1.7 if x in (240.0, 260.0) else 0.0), yy + 3.4,
                 *zz(sz, 17.05, 17.4), BRASS, material="metal")
    # the flag
    flag_top = kit.pedestal(b, h.x(FLAG_X), 0.0, y, h.colour, h.neon, base=BRASS_DARK, wide=20.0,
                            top_w=12.0)
    b.flag(h.team, h.x(FLAG_X), flag_top, 0.0)
    for k in range(12):
        a = k * math.pi / 6.0
        h.b.box([h.x(FLAG_X) + math.sin(a) * 14.2, y + 0.04, math.cos(a) * 14.2],
                [1.0 if k % 3 else 1.8, 0.08, 3.0], BRASS, r=[0.0, a, 0.0], collide=False,
                material="metal")
    # one of the clock's faces, lit from behind, over the back door
    b.rig("hourglass_dial", h.x(x1 - 3.0), y + 17.2, 0.0, yaw=h.yaw_in, r=6.4, back=1, c=t["glow"], run=h.sx)
    # the inside of the time lock, across from it: shut from this side too
    hbox(h, x0 + 3.0, x0 + 3.8, y, y + 15.0, -8.4, 8.4, t["metal2"], material="metal")
    b.rig("hourglass_lock", h.x(x0 + 3.8), y + 7.6, 0.0, yaw=h.yaw_out, r=6.2, c=t["metal"],
          d=t["metal3"])
    for sz in (-1, 1):
        # reading lamps on brackets, and what the clock has been told to mind
        for x in (223.0, 234.0, 258.0):
            hpanel(h, x, y + 9.7, sz * (zw - 3.0), 1.2, 1.8, "z-" if sz > 0 else "z+", t["glow"], material="neon")
    b.rig("hourglass_clockwork", h.x(FLAG_X), top, 0.0, floor=y, c=t["glow"], run=h.sx)
    # four columns to stand behind, a lamp on each; the team's colours; and
    # down the walls, in brass, the seconds that are left, a ring of marks
    # every four
    for x in (231.0, 261.0):
        for sz in (-1, 1):
            hbox(h, x - 1.3, x + 1.3, y + 1.4, y + 12.0, *zz(sz, 11.7, 14.3), t["stone"])
            hbox(h, x - 1.8, x + 1.8, y, y + 1.4, *zz(sz, 11.2, 14.8), t["stone2"])
            hbox(h, x - 1.8, x + 1.8, y + 12.0, y + 13.2, *zz(sz, 11.2, 14.8), t["stone2"])
            hbox(h, x - 1.0, x + 1.0, y + 13.2, y + 15.0, *zz(sz, 12.0, 14.0), t["glow"], material="neon")
            hbox(h, x - 1.4, x + 1.4, y + 15.0, y + 15.6, *zz(sz, 11.6, 14.4), t["metal"], material="metal")
    for sz in (-1, 1):
        for x, f in ((x0 + 3.0, "x+"), (x1 - 3.0, "x-")):
            hpanel(h, x, y + 9.4, sz * 12.9, 7.0, 9.0, f, h.colour, decal="banner_%s" % h.team, d=0.16)
    for yy in (-19.0, -13.0, -7.0, 12.6):
        for x, f in ((x0 + 3.0, "x+"), (x1 - 3.0, "x-")):
            for z0, z1 in ((-25.0, -17.0), (17.0, 25.0)):
                hpanel(h, x, yy, (z0 + z1) / 2.0, 8.0, 0.5, f, BRASS, material="metal")
        for sz in (-1, 1):
            for a, c in ((x0 + 3.2, 239.4), (250.6, x1 - 3.2)):
                hpanel(h, (a + c) / 2.0, yy, sz * (zw - 3.0), c - a, 0.5, "z-" if sz > 0 else "z+", BRASS, material="metal")
                for i in range(5):
                    hpanel(h, a + (c - a) * (i + 0.5) / 5.0, yy + 0.9, sz * (zw - 3.0), 0.3, 1.3 if i % 2 else 0.8,
                           "z-" if sz > 0 else "z+", BRASS, material="metal")
    b.rig("hourglass_weights", h.x(FLAG_X), top, 0.0, low=-13.0, high=-1.0, run=h.sx)
    # the bell chamber's roof, which is the terrace on top
    slab(b, h.r(x0, x1, -zw, zw), TERRACE_Y, 1.6, t["stone"], studs=True)
    p = TERRACE_Y
    hbox(h, x0, x0 + 1.4, p, p + 2.4, -zw, zw, t["stone2"])
    for lo_, hi_ in ((-zw, -20.0), (-8.0, zw)):
        hbox(h, x1 - 1.4, x1, p, p + 2.4, lo_, hi_, t["stone2"])
    for sz in (-1, 1):
        hbox(h, x0 + 1.4, x1 - 1.4, p, p + 2.4, *zz(sz, zw - 1.4, zw), t["stone2"])
        for x in (x0 + 2.0, x1 - 2.0):
            hbox(h, x - 2.4, x + 2.4, p, p + 6.0, *zz(sz, zw - 4.4, zw + 0.4), wall_c)
            hbox(h, x - 2.8, x + 2.8, p + 6.0, p + 7.2, *zz(sz, zw - 4.8, zw + 0.8),
                 t["stone"])
            h.cone(x, p + 10.6, sz * (zw - 2.0), 4.6, 6.8, 4.6, t["roof"], collide=False)
    # the stage with its four dials, and the spire
    hbox(h, 231.0, 261.0, p, 42.0, -15.0, 15.0, wall_c)
    hbox(h, 229.6, 262.4, 42.0, 44.0, -16.4, 16.4, t["stone"], studs=True)
    hbox(h, 230.4, 261.6, p, p + 2.0, -15.6, 15.6, t["stone2"])
    for sx, x in ((-1, 231.0), (1, 261.0)):
        for z in (-14.0, 14.0):
            hbox(h, x - (0.7 if sx < 0 else 0.0), x + (0.0 if sx < 0 else 0.7), p + 2.0, 42.0, z - 1.4,
                 z + 1.4, t["stone"])
    for x, z, yaw in ((230.95, 0.0, h.yaw_in), (261.05, 0.0, h.yaw_out), (246.0, 15.05, 0.0),
                      (246.0, -15.05, math.pi)):
        b.rig("hourglass_dial", h.x(x), 31.0, z, yaw=yaw, r=9.4, back=0, run=h.sx, c=t["glow"])
    for k in range(6):
        w = 13.4 - 2.2 * k
        hbox(h, FLAG_X - w, FLAG_X + w, 44.0 + 5.0 * k, 49.0 + 5.0 * k, -w, w,
             t["roof"] if k % 2 == 0 else t["wall3"])
    b.rig("hourglass_finial", h.x(FLAG_X), 74.0, 0.0, c=t["s3"])
    # what it is called, over the way in
    name = "THE LAST MINUTE" if h.sx < 0 else "THE FIRST MINUTE"
    hpanel(h, x0, 13.6, 0.0, 26.0, 3.4, "x-", WALNUT_DARK, d=0.16,
           decal=sign(name, *BRASSY, 26.0, 3.4))
    for z in (-10.0, 10.0):
        hbox(h, x0 - 0.8, x0, 0.0, 11.0, z - 1.0, z + 1.0, t["stone"])
    # the arcade's dressing: a string course, corner stones, a stone round
    # every arch, buttresses with the sand up against them
    for sz in (-1, 1):
        hbox(h, x0 - 0.6, x1 + 0.6, 11.6, 12.4, *zz(sz, zw, zw + 0.6), t["stone"])
        for x in (x0, x1):
            for k in range(5):
                w_ = 3.0 if k % 2 else 2.0
                hbox(h, x - (0.7 if x == x0 else w_ - 0.7), x + (w_ - 0.7 if x == x0 else 0.7), 2.4 * k, 2.4 * k + 2.2,
                     *zz(sz, zw - (3.4 - w_), zw + 0.7), t["stone"])
        for a, c in ((223.0, 233.0), (240.0, 252.0), (259.0, 269.0)):
            for x in (a - 0.5, c + 0.5):
                hbox(h, x - 0.5, x + 0.5, 2.0, 11.0, *zz(sz, zw, zw + 0.5), t["stone"])
            hbox(h, a - 1.0, c + 1.0, 2.0, 3.0, *zz(sz, zw, zw + 1.0), t["stone2"])
            hbox(h, (a + c) / 2.0 - 1.0, (a + c) / 2.0 + 1.0, 11.0, 13.2, *zz(sz, zw, zw + 0.9), t["stone"])
        for x in (236.5, 255.5):
            hbox(h, x - 1.6, x + 1.6, 0.0, 9.0, *zz(sz, zw, zw + 2.6), wall_c)
            hbox(h, x - 1.9, x + 1.9, 9.0, 10.0, *zz(sz, zw, zw + 2.9), t["stone"])
    for z in (-22.0, 22.0):
        hbox(h, x0 - 2.4, x0, 0.0, 9.0, z - 1.6, z + 1.6, wall_c)
        hbox(h, x0 - 2.7, x0, 9.0, 10.0, z - 1.9, z + 1.9, t["stone"])
    # up the stage: a band of windows' light between the dials' corners
    for x, facing in ((231.0, "x-"), (261.0, "x+")):
        for z in (-10.6, 10.6):
            hpanel(h, x, p + 4.4, z, 2.0, 4.0, facing, t["glow"], material="neon", d=0.12)
    # the calendar on the arcade's side wall, losing its leaves
    b.rig("hourglass_calendar", h.x(x0 - 0.1), 6.2, 15.4, yaw=h.yaw_in, seed=h.sx, side="LAST" if h.sx < 0 else "FIRST")


def _drawer(b: kit.RelayArea, h: Half) -> None:
    """The sock drawer: pulled half out of the sand, as deep as a cellar, and
    with no back to it -- which is where the socks get out, and how you get
    in to the clocktower from the station's side."""
    t = tone(h)
    x0, x1, z0, z1 = DRAWER
    y = RUN_Y
    h.flight_z(z1, 42.0, x0, x1, 0.0, y, t["wood"], fill=y - 3.0, rise=1.7, lights=t["glow"])
    slab(b, h.r(x0, x1, z0, 42.0), y, 3.0, t["wood"], studs=True)
    for x in (x0 - 1.0, x1):
        hbox(h, x, x + 1.0, y - 3.0, -6.0, z0, z1, t["wood2"])
    # the roof of it, under the sand nearest the tower
    slab(b, h.r(x0, x1, z0, 43.0), 0.0, 1.6, t["stone"], studs=True)
    strip_light(b, h.x(245.0), 35.5, -1.6, 12.0, "z", t["glow"])
    # the drawer itself: sides, a front to step over, its knob; a label
    for x in (x0 - 1.6, x1):
        hbox(h, x, x + 1.6, 0.0, 2.4, 43.0, z1 + 2.0, t["wood"], studs=True)
    hbox(h, x0 - 3.0, x1 + 3.0, 0.0, 1.5, z1 + 2.0, z1 + 4.0, WALNUT_LIGHT, studs=True)
    hbox(h, 243.4, 246.6, 0.2, 1.2, z1 + 4.0, z1 + 5.6, t["metal"], material="metal")
    hsign(h, x0 - 1.6, 1.4, 52.0, 10.0, 1.6, "x-", "SOCKS (PAIRS: NONE)", *CARD, d=0.1)
    for x, z, c, d in ((x0 - 0.8, 48.0, LOST[0], LOST[7]), (x1 + 0.8, 55.0, LOST[6], LOST[2]), (x0 - 0.8, 57.6, LOST[4], LOST[3]),
                       (x1 + 0.8, 47.0, LOST[1], LOST[5])):
        out = -1 if x < 245.0 else 1
        hbox(h, *zz(1, x - 1.2, x + 1.2), 2.4, 3.0, z - 1.3, z + 1.3, c)
        hbox(h, *zz(1, x + out * 1.2, x + out * 1.9), 0.3, 3.0, z - 1.3, z + 1.3, d)


def _windows_wall(b, axis, at, thick, lo, hi, y0, y1, colour, holes) -> None:
    """A wall whose openings may stand one over another (a holed_wall takes
    one opening to a stretch)."""
    ys = sorted({y0, y1} | {min(max(v, y0), y1) for hole in holes for v in hole[2:]})
    for a, c in zip(ys, ys[1:]):
        mid = (a + c) / 2.0
        at_ = lo
        for hole in sorted(hole for hole in holes if hole[2] < mid < hole[3]):
            if hole[0] > at_ + 1e-6:
                _wall_piece(b, axis, at, thick, at_, hole[0], a, c, colour)
            at_ = max(at_, hole[1])
        if hi > at_ + 1e-6:
            _wall_piece(b, axis, at, thick, at_, hi, a, c, colour)


def _wall_piece(b, axis, at, thick, lo, hi, y0, y1, colour) -> None:
    if axis == "x":
        box(b, lo, hi, y0, y1, at - thick / 2.0, at + thick / 2.0, colour)
    else:
        box(b, at - thick / 2.0, at + thick / 2.0, y0, y1, lo, hi, colour)




# =========================================================== the square, the street
def frames(b, r, insets, colours, top, thick, **kw):
    """A floor laid in frames one inside the other: ``insets`` from the
    edge, the last colour filling the middle."""
    x0, x1, z0, z1 = r
    rects = [(x0 + i, x1 - i, z0 + i, z1 - i) for i in insets]
    for k, outer in enumerate(rects):
        inner = [rects[k + 1]] if k + 1 < len(rects) else []
        kit.plate(b, carve(outer, inner), top, thick, colours[k % len(colours)], **kw)


def _phone_box(b, h: Half, x, y, z, high, facing, seed=0.0) -> None:
    """A phone box with the sand part of the way up it."""
    t = tone(h)
    c = t["cloth"]
    h.box(x, y + high / 2.0, z, 3.8, high, 3.8, c)
    h.box(x, y + high + 0.5, z, 4.3, 1.0, 4.3, c)
    h.box(x, y + high + 1.3, z, 3.2, 0.6, 3.2, c)
    for f in ("x-", "x+", "z-", "z+"):
        ox, oz = OUT[f]
        hpanel(h, x + ox * 1.9, y + high / 2.0 - 0.4, z + oz * 1.9, 2.9, high - 1.8, f, "#fff2c8", decal="hourglass_panes",
               material="neon", d=0.1)
        hpanel(h, x + ox * 2.15, y + high + 0.5, z + oz * 2.15, 3.4, 0.7, f, CREAM, d=0.08,
               decal=sign("TELEPHONE", CREAM, "#7a2432", 3.4, 0.7))
    b.rig("hourglass_phone", h.x(x), y + high, z, yaw=yaw_of(h, facing), seed=seed + h.sx, c=t["glow"])


def _square(b: kit.RelayArea, h: Half) -> None:
    """The square at the foot of the porch, six down out of the sand, where
    the river comes down (or goes up); Lost Property on one side of it, the
    Second Hand on the other."""
    t = tone(h)
    x0, x1, zq = SQUARE
    y = STREET_Y
    h.flight_x(STEPS_W[0], STEPS_W[1], -14.0, 14.0, 0.0, y, t["stone"], fill=y - 2.0, rise=1.5, lights=t["glow"])
    frames(b, h.r(x0, x1, -zq, zq), (0.0, 2.0, 5.0, 6.4), (t["stone2"], t["pave"], t["stone"], t["pave"]), y, 2.0,
           studs=True)
    # the walls it stands in, coped
    for sz in (-1, 1):
        hbox(h, x0, x0 + 1.0, y, 0.6, *zz(sz, 14.0, zq), t["stone2"])
        hbox(h, x0 - 0.4, x0 + 1.4, 0.6, 1.2, *zz(sz, 14.0, zq), t["stone"])
        hbox(h, x1 - 1.0, x1, y, 0.6, *zz(sz, 9.0, zq), t["stone2"])
        hbox(h, x1 - 1.4, x1 + 0.4, 0.6, 1.2, *zz(sz, 9.0, zq), t["stone"])
        hpanel(h, x1 - 1.0, y + 3.2, sz * 15.4, 7.0, 4.6, "x-", CREAM, decal="hourglass_posters", d=0.1)
        # lamps, a bench, a pillar box nobody has emptied
        lamp(h, 96.0, sz * 19.6, y, 11.0)
        lamp(h, 128.0, sz * 12.0, y, 11.0)
        kit.bench(b, h.x(103.0), sz * 19.8, "x", t["wood"], y)
    _phone_box(b, h, 95.2, y, 16.2, 9.0, "x+", 1.0)
    _phone_box(b, h, 95.2, y, -16.2, 7.2, "x+", 2.0)
    # the hours inlaid round the middle of it
    for k in range(12):
        a = k * math.pi / 6.0
        b.box([h.x(MOUND[0]) + math.sin(a) * 15.6, y + 0.04, math.cos(a) * 15.6], [1.0 if k % 3 else 2.0, 0.08, 3.4],
              t["metal"], r=[0.0, a, 0.0], collide=False, material="metal")
    # where the sand lands: a mound in layers of both bulbs, a kerb round it
    # to catch it, open in the middle of each side
    mx, my = MOUND
    for sz in (-1, 1):
        hbox(h, mx - 12.0, mx - 4.0, y, y + 1.1, *zz(sz, 10.8, 12.0), t["stone"], studs=True)
        hbox(h, mx + 4.0, mx + 12.0, y, y + 1.1, *zz(sz, 10.8, 12.0), t["stone"], studs=True)
        for sx in (-1, 1):
            hbox(h, *zz(1, mx + sx * 10.8, mx + sx * 12.0), y, y + 1.1, *zz(sz, 4.0, 10.8), t["stone"], studs=True)
    r, u = TONES["red"], TONES["blue"]
    dune(h, mx, 0.0, 9.4, 9.4, 4, rise=1.2, band=2.0, y0=y, tones=(u["s2"], r["s3"], u["s3"], r["s4"]), top=0.24)
    _lost_property(b, h)
    _second_hand(b, h)


def _shelving(b, h: Half, x0, x1, y, z, face, tags, seed) -> None:
    """A wall of pigeon-holes with what has been handed in on it, each bay
    labelled with what it is."""
    rng = random.Random(seed)
    sz = 1 if face == "z-" else -1
    n = len(tags)
    hbox(h, x0, x1, y, y + 9.0, *zz(1, z, z - sz * 0.5), WALNUT_DARK)
    for lvl in (0.0, 3.0, 6.0, 9.0):
        hbox(h, x0, x1, y + lvl, y + lvl + 0.4, *zz(1, z - sz * 0.5, z - sz * 2.4), WALNUT_LIGHT)
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        hbox(h, max(x0, x - 0.25), min(x1, x + 0.25), y + 0.4, y + 9.0, *zz(1, z - sz * 0.5, z - sz * 2.4), WALNUT)
    for k, tag in enumerate(tags):
        xa, xb = x0 + (x1 - x0) * k / n + 0.4, x0 + (x1 - x0) * (k + 1) / n - 0.4
        for lvl in (0.4, 3.4, 6.4):
            at = xa
            while at < xb - 0.8:
                w = rng.uniform(0.8, 1.7)
                hgt = rng.uniform(0.9, 2.2)
                hbox(h, at, min(xb, at + w), y + lvl, y + lvl + hgt, *zz(1, z - sz * 0.7, z - sz * rng.uniform(1.6, 2.2)),
                     rng.choice(LOST), collide=False)
                at += w + 0.15
        hpanel(h, (xa + xb) / 2.0, y + 9.0, z - sz * 2.4, xb - xa, 0.8, face, CREAM, d=0.1,
               decal=sign(tag, CREAM, "#5a2a1a", xb - xa, 0.8))


def _lost_property(b, h: Half) -> None:
    """Lost Property: everything handed in, on shelves, by what it was."""
    t = tone(h)
    x0, x1, z0, z1 = OFFICE
    y = STREET_Y
    lo, hi = h.xs(x0, x1)
    front = [tuple(sorted((h.x(107.0), h.x(117.0)))) + (y - 1.0, y + 9.0)]
    front += [tuple(sorted((h.x(a), h.x(c)))) + (y + 3.0, y + 10.0) for a, c in ((97.5, 104.5), (119.5, 126.5))]
    slab(b, h.r(x0, x1, z0, z1), y, 2.0, t["wood"], studs=True)
    holed_wall(b, "x", z0 + 1.0, 2.0, lo, hi, y, ROOF_Y - 1.0, t["plaster"], holes=front, glass=True)
    holed_wall(b, "x", z1 - 1.0, 2.0, lo, hi, y, ROOF_Y - 1.0, t["plaster"],
               holes=[tuple(sorted((h.x(117.0), h.x(127.0)))) + (0.0, ROOF_Y - 1.0)])
    for x in (x0 + 1.0, x1 - 1.0):
        hbox(h, x - 1.0, x + 1.0, y, ROOF_Y - 1.0, z0 + 2.0, z1 - 2.0, t["plaster"])
    slab(b, h.r(x0, x1, z0, z1), ROOF_Y, 1.0, t["pop3"], studs=True)
    _roof_dressing(b, h, x0, x1, z0, z1, 1)
    # the stair to its back door, at the level of the sand
    h.flight_x(98.0, 110.0, 36.0, 42.0, y, 0.0, t["wood2"], fill=y, rise=1.5, lights=t["glow"])
    hbox(h, 110.0, 128.0, y, 0.0, 36.0, 42.0, t["wood2"], studs=True)
    # the counter, its bell, the clerk's stool; the shelves
    hbox(h, 98.5, 105.5, y, y + 3.2, 28.0, 30.4, WALNUT, studs=True)
    hbox(h, 98.0, 106.0, y + 3.2, y + 3.7, 27.6, 30.8, WALNUT_LIGHT)
    b.rig("hourglass_clerk", h.x(102.0), y, 33.0, yaw=math.pi, seed=h.sx, top=3.7)
    _shelving(b, h, 111.0, 127.5, y - 0.0, 36.0, "z-", ("MARBLES", "TEMPERS", "THE PLOT", "TOUCH"), 11 + h.sx)
    strip_light(b, h.x(112.0), 29.0, ROOF_Y - 1.0, 26.0, "x", t["glow"])
    b.rig("hourglass_umbrellas", h.x(122.5), y, 28.6, seed=h.sx)
    # its face
    hsign(h, 112.0, y + 11.2, z0, 22.0, 2.4, "z-", "LOST PROPERTY", *PLATE)
    for a, c in ((97.0, 105.0), (119.0, 127.0)):
        hbox(h, a, c, y + 10.0, y + 10.6, z0 - 2.6, z0, t["cloth"])
        for k in range(4):
            xa = a + (c - a) * k / 4.0
            hbox(h, xa, xa + (c - a) / 8.0, y + 10.6, y + 10.7, z0 - 2.6, z0, CREAM, collide=False)
        hbox(h, a, c, y + 2.4, y + 3.0, z0 - 1.0, z0, t["stone"])
    for x in (106.5, 117.5):
        hbox(h, x - 0.5, x + 0.5, y, y + 9.6, z0 - 0.6, z0, t["stone"])


def _second_hand(b, h: Half) -> None:
    """The Second Hand: clocks bought, sold and stopped, no two agreeing."""
    t = tone(h)
    x0, x1, z0, z1 = SHOP
    y = STREET_Y
    lo, hi = h.xs(x0, x1)
    front = [tuple(sorted((h.x(107.0), h.x(117.0)))) + (y - 1.0, y + 9.0)]
    front += [tuple(sorted((h.x(a), h.x(c)))) + (y + 3.0, y + 10.0) for a, c in ((97.5, 104.5), (119.5, 126.5))]
    slab(b, h.r(x0, x1, z0, z1), y, 2.0, WALNUT_LIGHT, studs=True)
    holed_wall(b, "x", z1 - 1.0, 2.0, lo, hi, y, ROOF_Y - 1.0, t["wall4"], holes=front, glass=True)
    holed_wall(b, "x", z0 + 1.0, 2.0, lo, hi, y, ROOF_Y - 1.0, t["wall4"],
               holes=[tuple(sorted((h.x(117.0), h.x(127.0)))) + (0.0, ROOF_Y - 1.0)])
    for x in (x0 + 1.0, x1 - 1.0):
        hbox(h, x - 1.0, x + 1.0, y, ROOF_Y - 1.0, z0 + 2.0, z1 - 2.0, t["wall4"])
    slab(b, h.r(x0, x1, z0, z1), ROOF_Y, 1.0, t["roof"], studs=True)
    _roof_dressing(b, h, x0, x1, z0, z1, 2)
    h.flight_x(100.0, 112.0, -36.0, -31.0, y, 0.0, WALNUT, fill=y, rise=1.5, lights=t["glow"])
    hbox(h, 112.0, 128.0, y, 0.0, -36.0, -31.0, WALNUT, studs=True)
    hbox(h, 112.0, 128.0, 0.0, 2.4, -31.0, -30.6, t["metal"], material="metal")
    # the counter, and clocks on every wall of it, all right in turn
    hbox(h, 119.5, 126.0, y, y + 3.2, -28.6, -26.6, WALNUT_DARK, studs=True)
    hbox(h, 119.0, 126.5, y + 3.2, y + 3.7, -29.0, -26.2, t["metal"], material="metal")
    k = 0
    for x, yy, r in ((97.6, 3.4, 1.5), (101.4, 6.4, 1.1), (103.6, 3.0, 1.0), (115.2, 9.4, 1.2), (119.0, 10.4, 1.6),
                     (123.4, 9.0, 1.1), (126.4, 10.6, 0.9)):
        zc = -36.0
        b.rig("hourglass_dial", h.x(x), y + yy + (3.4 if x < 110 else 0.0), zc, yaw=0.0, r=r, seed=k * 1.7 + h.sx,
              how="any")
        k += 1
    for zc, yy, r in ((-33.6, 10.6, 1.0), (-29.4, 9.0, 1.5), (-26.0, 5.0, 1.0)):
        for x, f in ((96.0, "x+"), (128.0, "x-")):
            b.rig("hourglass_dial", h.x(x), y + yy, zc, yaw=yaw_of(h, f), r=r, seed=k * 1.3 + h.sx, how="any")
            k += 1
    # long-case clocks in the corner, and the cuckoo that has opinions
    for x in (97.8, 101.2):
        hbox(h, x - 1.2, x + 1.2, y, y + 7.0, -30.4, -28.4, WALNUT_DARK)
        hbox(h, x - 1.5, x + 1.5, y + 7.0, y + 9.4, -30.7, -28.1, WALNUT)
        b.rig("hourglass_dial", h.x(x), y + 8.2, -28.1, yaw=0.0, r=1.0, seed=x, how="any")
        b.rig("hourglass_pendulum", h.x(x), y + 6.4, -28.4, yaw=0.0, long=4.2, seed=x, box=1)
    b.rig("hourglass_cuckoo", h.x(112.0), y + 11.6, -24.0, yaw=math.pi, seed=h.sx)
    strip_light(b, h.x(112.0), -28.0, ROOF_Y - 1.0, 26.0, "x", t["glow"])
    # its face
    hsign(h, 112.0, y + 11.2, z1, 22.0, 2.4, "z+", "THE SECOND HAND", *CARD)
    hsign(h, 122.9, y + 1.6, z1, 6.0, 1.6, "z+", "BACK IN 5 MINUTES", "#f0e6cc", "#b8a88c")
    for a, c in ((97.0, 105.0), (119.0, 127.0)):
        hbox(h, a, c, y + 10.0, y + 10.6, z1, z1 + 2.6, t["cloth2"])
        for k in range(4):
            xa = a + (c - a) * k / 4.0
            hbox(h, xa, xa + (c - a) / 8.0, y + 10.6, y + 10.7, z1, z1 + 2.6, CREAM, collide=False)
        hbox(h, a, c, y + 2.4, y + 3.0, z1, z1 + 1.0, t["stone"])
    for x in (106.5, 117.5):
        hbox(h, x - 0.5, x + 0.5, y, y + 9.6, z1, z1 + 0.6, t["stone"])


def _roof_dressing(b, h: Half, x0, x1, z0, z1, kind) -> None:
    """What stands on a flat roof: a parapet with a gap or two in it, a
    chimney, a skylight -- cover, up there."""
    t = tone(h)
    y = ROOF_Y
    for a, c in ((x0, x0 + 9.0), (x1 - 9.0, x1)):
        hbox(h, a, c, y, y + 1.8, z0, z0 + 0.8, t["stone2"])
        hbox(h, a, c, y, y + 1.8, z1 - 0.8, z1, t["stone2"])
    if kind == 1:
        hbox(h, x0 + 5.0, x0 + 8.4, y, y + 5.4, z1 - 8.0, z1 - 4.6, t["wall3"])
        hbox(h, x0 + 4.6, x0 + 8.8, y + 5.4, y + 6.2, z1 - 8.4, z1 - 4.2, t["stone"])
        hbox(h, x1 - 14.0, x1 - 6.0, y, y + 2.2, z0 + 6.0, z0 + 12.0, t["metal2"], material="metal")
        hbox(h, x1 - 13.4, x1 - 6.6, y + 2.2, y + 2.6, z0 + 6.6, z0 + 11.4, t["glow"], material="neon", collide=False)
    else:
        hbox(h, x0 + 8.0, x0 + 11.0, y, y + 4.4, z0 + 3.0, z0 + 6.0, t["wall3"])
        hbox(h, x0 + 7.6, x0 + 11.4, y + 4.4, y + 5.2, z0 + 2.6, z0 + 6.4, t["stone"])
        hbox(h, x1 - 12.0, x1 - 7.0, y, y + 3.0, z0 + 6.0, z0 + 10.0, WALNUT, studs=True)


SHOPS = {
    1: ((132.0, 142.0, "YESTERDAY'S NEWS", "plaster", "news"), (158.0, 176.0, "DEJA BREW", "pop", "cafe"),
        (176.0, 196.0, "SHORT CUTS", "wall2", "barber")),
    -1: ((132.0, 142.0, "BORROWED TIME", "wall2", "pawn"), (158.0, 176.0, "MINUTE STEAKS", "wall4", "butcher"),
         (176.0, 196.0, "DAILY BREAD", "pop2", "baker")),
}


def _street(b: kit.RelayArea, h: Half) -> None:
    """Yesterday Street: six down in the sand between its shops, whose roofs
    the sand has nearly reached from behind; an alley up out of it on both
    sides under the aqueduct, and steps up to the tower's yard."""
    t = tone(h)
    x0, x1, zs = STREET
    y = STREET_Y
    # the road: a gutter down the middle that the sand runs in, cobbles, kerbs
    for a, c, col, top in ((-1.4, 1.4, t["s2"], y - 0.3), (1.4, 5.2, t["pave2"], y - 0.16), (5.2, zs, t["pave"], y)):
        for sz in ((-1, 1) if a > 0 else (1,)):
            slab(b, h.r(x0, x1, *zz(sz, a, c)) if a > 0 else h.r(x0, x1, a, c), top, 2.0, col, studs=True)
    for x in range(int(x0) + 4, int(x1), 8):
        for sz in (-1, 1):
            hbox(h, x - 0.3, x + 0.3, y, y + 0.06, *zz(sz, 5.2, zs), t["stone2"], collide=False)
    h.flight_x(STEPS_E[1], STEPS_E[0], -zs, zs, 0.0, y, t["stone"], fill=y - 2.0, rise=1.5, lights=t["glow"])
    for sz in (-1, 1):
        h.flight_z(sz * zs, sz * (zs + 8.0), ALLEY[0], ALLEY[1], y, 0.0, t["stone2"], fill=y - 2.0, rise=1.5,
                   lights=t["glow"])
        for k, (a, c, name, wall_c, what) in enumerate(SHOPS[sz]):
            _shopfront(b, h, sz, a, c, name, t[wall_c], what, k)
        # sand up the backs of them, as far as the gutters
        drift(h, 159.0, 196.0, sz * 36.0 if sz < 0 else 35.0, sz * 22.0, 8.0, 5, ragged=9.0, seed=5 + sz)
        drift(h, 131.0, 141.0, sz * 36.0, sz * 22.0, 8.0, 5, ragged=3.0, seed=8 + sz)
        # a lamp each way, and strings of them across
        for x in (137.0, 166.0, 193.4):
            lamp(h, x, sz * 5.4, y, 10.0)
        # the plank from roof to roof over the alley
        hbox(h, 141.0, 159.0, ROOF_Y, ROOF_Y + 0.5, *zz(sz, 15.6, 19.2), t["wood"], studs=True)
        for x in (143.0, 157.0):
            hbox(h, x - 0.4, x + 0.4, ROOF_Y - 1.4, ROOF_Y, *zz(sz, 15.6, 19.2), t["wood2"])
    drift(h, 99.0, 114.0, 57.0, 44.0, 8.0, 5, ragged=5.0, seed=3)
    b.rig("hourglass_gutter", h.x(x0 + 1.0), y - 0.3, 0.0, q=[h.x(x1 - 1.0), y - 0.3, 0.0], w=2.4, side=h.sx)
    # a bus stop, a cart gone over, a crate of clocks: cover down the middle
    hbox(h, 169.0, 173.0, y, y + 3.0, -3.4, 0.6, WALNUT, studs=True)
    hbox(h, 172.0, 175.0, y, y + 2.0, 0.6, 3.4, WALNUT_LIGHT, studs=True)
    hbox(h, 183.6, 190.4, y + 0.8, y + 2.8, 2.6, 6.2, t["cloth"], studs=True)
    hbox(h, 184.0, 190.0, y, y + 0.8, 3.0, 5.8, IRON)
    b.rig("hourglass_barrow", h.x(187.0), y + 2.8, 4.4, seed=h.sx)
    post_board(h, 135.6, -7.4, y, 6.0, 7.4, 1.8, "x-", "YESTERDAY ST.", *PLATE)
    # the yard at its end, and the way in
    for sz in (-1, 1):
        lamp(h, 211.0, sz * 13.6, 0.0, 11.0)
        hbox(h, 207.0, 211.0, 0.0, 2.4, *zz(sz, 18.0, 26.0), t["stone2"], studs=True)
        hbox(h, 206.6, 211.4, 2.4, 3.0, *zz(sz, 17.6, 26.4), t["stone"])
        b.rig("hourglass_topiary", h.x(209.0), 3.0, sz * 22.0, seed=sz + h.sx * 3, c=LEAF, d=LEAF_DARK)


def _shopfront(b, h: Half, sz: int, x0, x1, name, wall_c, what, k) -> None:
    """One of the street's shops: shut (back in five minutes), but a whole
    front of it: window, door, blind, fascia, a room upstairs, a roof."""
    t = tone(h)
    y = STREET_Y
    zf = 8.4                                # the face of it, a little proud of the sand
    face = "z-" if sz > 0 else "z+"
    w = x1 - x0
    xc = (x0 + x1) / 2.0
    # the front, as deep as the street, with a doorway and a window let in
    door = x0 + (2.6 if w < 14 else 3.4)
    dw = 3.4
    win = (door + dw + 1.4, x1 - 1.4)
    for a, c, ya, yb in ((x0, door, y, y + 8.0), (door + dw, win[0], y, y + 8.0), (win[1], x1, y, y + 8.0),
                         (win[0], win[1], y, y + 2.2), (x0, x1, y + 8.0, ROOF_Y)):
        hbox(h, a, c, ya, yb, *zz(sz, zf, 9.0), wall_c)
    hbox(h, x0, x1, 0.0, ROOF_Y - 1.0, *zz(sz, 9.0, 22.0), wall_c)
    hbox(h, x0, x1, ROOF_Y - 1.0, ROOF_Y, *zz(sz, 9.0, 22.0), t["roof"], studs=True)
    hbox(h, x0, x1, ROOF_Y, ROOF_Y + 1.0, *zz(sz, zf - 0.6, 9.4), t["stone"])
    # what is in the window, lit; the door, its fanlight
    hpanel(h, (win[0] + win[1]) / 2.0, y + 5.1, sz * 9.0, win[1] - win[0], 5.8, face, "#fff0c4", d=0.1,
           decal="hourglass_shop_%s" % what, material="neon")
    hbox(h, win[0], win[1], y + 2.2, y + 2.7, *zz(sz, zf - 0.5, zf), t["stone"])
    hpanel(h, door + dw / 2.0, y + 3.4, sz * 9.0, dw, 6.8, face, t["wood2"], d=0.1, decal="hourglass_door")
    hpanel(h, door + dw / 2.0, y + 7.4, sz * 9.0, dw, 1.2, face, t["glow"], d=0.1, material="neon")
    if k == 1:
        hpanel(h, door + dw / 2.0, y + 6.1, sz * 8.9, 2.4, 1.2, face, "#f0e6cc", d=0.05,
               decal=sign("BACK IN 5 MINUTES", "#f0e6cc", "#b8a88c", 2.4, 1.2))
    # fascia, blind, brackets
    hsign(h, xc, y + 9.3, sz * zf, w - 1.6, 1.5, face, name, *(CARD if k % 2 else PLATE))
    a, c = win[0] - 0.4, win[1] + 0.4
    stripe = t["cloth"] if k % 2 else t["cloth2"]
    hbox(h, a, c, y + 8.0, y + 8.3, *zz(sz, zf - 2.4, zf), stripe)
    n = max(3, int((c - a) // 2.0))
    for i in range(0, n, 2):
        xa = a + (c - a) * i / n
        hbox(h, xa, xa + (c - a) / n, y + 8.3, y + 8.38, *zz(sz, zf - 2.4, zf), CREAM, collide=False)
        hbox(h, xa, xa + (c - a) / n, y + 7.4, y + 8.2, *zz(sz, zf - 2.5, zf - 2.4), CREAM, collide=False)
    # upstairs: shuttered windows with sills and pots
    for i in range(2 if w > 12 else 1):
        xw = xc + (i - 0.5) * w * 0.48 if w > 12 else xc
        hpanel(h, xw, y + 12.1, sz * zf, 3.0, 3.6, face, "#fff0c4", decal="hourglass_panes", material="neon", d=0.1)
        for s in (-1, 1):
            hpanel(h, xw + s * 2.4, y + 12.1, sz * zf, 1.6, 3.8, face, t["pop3"] if k % 2 == 0 else t["cloth"], d=0.16)
        hbox(h, xw - 2.2, xw + 2.2, y + 10.0, y + 10.4, *zz(sz, zf - 0.8, zf), t["stone"])
    # on the roof: a stack, a water butt, something to be behind
    if w > 12:
        hbox(h, x1 - 5.0, x1 - 2.0, ROOF_Y, ROOF_Y + 5.0, *zz(sz, 11.0, 14.0), t["wall3"])
        hbox(h, x1 - 5.4, x1 - 1.6, ROOF_Y + 5.0, ROOF_Y + 5.8, *zz(sz, 10.6, 14.4), t["stone"])
        hbox(h, x0 + 3.0, x0 + 7.4, ROOF_Y, ROOF_Y + 3.2, *zz(sz, 15.0, 18.4), t["wood"] if k == 1 else t["metal2"],
             studs=True)


def _aqueduct(b: kit.RelayArea, h: Half) -> None:
    """The aqueduct the Romans mislaid: over the street from the picture
    house's roof to the station's, sand running along the top of it."""
    t = tone(h)
    x0, x1 = AQ_X
    y = AQ_Y
    lo, hi = CINEMA[3], 58.0
    under = y - 2.2
    slab(b, h.r(x0, x1, lo, hi), y, 2.2, t["stone"], studs=True)
    # its piers: two legs each, so that the alley and the street go between
    rows = (-61.6, -41.6, -30.0, -12.0, 12.0, 31.6, 48.6, 57.0)
    for z in rows:
        for a, c in ((x0 - 0.5, x0 + 2.2), (x1 - 2.2, x1 + 0.5)):
            base = STREET_Y if abs(z) < 17.0 else 0.0
            zc = z
            hbox(h, a, c, base, under - 1.4, zc - 1.7, zc + 1.7, t["stone"])
            hbox(h, a - 0.4, c + 0.4, under - 1.4, under, zc - 2.1, zc + 2.1, t["stone2"])
            hbox(h, a - 0.35, c + 0.35, 0.0 if base < 0 else base, 1.2, zc - 2.05, zc + 2.05, t["stone2"])
    # the arches between them, stepped in like the blocks they are
    for za, zb in zip(rows, rows[1:]):
        a, c = za + 1.7, zb - 1.7
        wide = c - a
        if wide < 6.0:
            continue
        for k, (reach, drop) in enumerate(((0.10, 3.0), (0.2, 1.8), (0.32, 0.8))):
            d = round(wide * reach, 2)
            top = under
            e = 0.04 * k                       # (each a hair behind the last)
            hbox(h, x0 + 0.1 * k, x1 - 0.1 * k, top - drop, top, a + e, a + d, t["stone"] if k % 2 else t["stone2"])
            hbox(h, x0 + 0.1 * k, x1 - 0.1 * k, top - drop, top, c - d, c - e, t["stone"] if k % 2 else t["stone2"])
        hbox(h, x0 - 0.3, x1 + 0.3, under - 1.0, under + 0.8, (a + c) / 2.0 - 0.9, (a + c) / 2.0 + 0.9, t["stone2"])
    # the cornice and the parapets, broken where time got at them and open
    # where a stair comes up
    for x, s in ((x0, -1), (x1, 1)):
        hbox(h, *zz(1, x, x + s * 0.7), y - 0.9, y - 0.1, lo + 2.0, hi - 2.0, t["stone2"])
        gaps = ((-26.0, -21.5), (21.5, 26.0)) if s < 0 else ((-20.0, -14.0), (30.0, 34.0))
        at = lo
        for a, c in gaps + ((hi, hi),):
            hbox(h, *zz(1, x - s * 0.1, x - s * 1.3), y, y + 2.0, at, a, t["stone"])
            at = c
    b.rig("hourglass_channel", h.x((x0 + x1) / 2.0), y, lo + 4.0, q=[h.x((x0 + x1) / 2.0), y, hi - 4.0], w=3.0,
          side=h.sx, spill_p=[h.x(x1 + 0.4), y, -17.0], floor=STREET_Y)
    # up to it from the shops' roofs, either side of the street
    for sz in (-1, 1):
        h.flight_z(sz * 10.6, sz * 21.6, 136.6, 142.0, ROOF_Y, y, t["stone2"], fill=ROOF_Y, lights=t["glow"])
        hbox(h, 136.6, x0, y - 1.4, y, *zz(sz, 21.6, 26.0), t["stone2"], studs=True)
        hbox(h, 136.6, 137.8, 0.0, y - 1.4, *zz(sz, 24.4, 25.8), t["stone2"])
        hbox(h, 136.6, 137.2, y, y + 2.2, *zz(sz, 21.6, 26.0), t["stone"])


# ==================================================================== the station's side
def _station(b: kit.RelayArea, h: Half) -> None:
    """Evernear Junction: a booking hall still expecting the 8:15, its
    platform, and the footbridge over its roof."""
    t = tone(h)
    x0, x1, z0, z1 = STATION
    top = 14.0
    fl = 1.2
    lo, hi = h.xs(x0, x1)
    wall_c, trim = t["wall2"], t["stone"]
    slab(b, h.r(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), fl, fl, t["tile"], studs=True)
    for a, c, za in ((146.0, 154.0, z0), (168.0, 176.0, z0), (134.0, 142.0, z1 - 2.0), (160.0, 170.0, z1 - 2.0)):
        hbox(h, a, c, 0.0, fl, za, za + 2.0, t["stone"], studs=True)
    for x in (x0, x1 - 2.0):
        hbox(h, x, x + 2.0, 0.0, fl, 68.0, 76.0, t["stone"], studs=True)
    # tiles down the hall in the other colour, chessboard fashion
    for i in range(6):
        for j in range(2):
            xa, za = x0 + 2.0 + i * 8.0 + (j % 2) * 4.0, z0 + 2.0 + j * 10.0
            hbox(h, xa, xa + 4.0, fl, fl + 0.06, za, za + 10.0, t["pave2"], collide=False)

    def door(a, c, head):
        return tuple(sorted((h.x(a), h.x(c)))) + (fl - 1.0, head)

    def window(a, c):
        return tuple(sorted((h.x(a), h.x(c)))) + (4.6, 10.6)
    holed_wall(b, "x", z0 + 1.0, 2.0, lo, hi, 0.0, top, wall_c, glass=True,
               holes=[door(146.0, 154.0, 11.0), door(168.0, 176.0, 10.0), window(131.0, 137.0), window(138.6, 143.0),
                      window(158.0, 164.0)])
    holed_wall(b, "x", z1 - 1.0, 2.0, lo, hi, 0.0, top, wall_c, glass=True,
               holes=[door(134.0, 142.0, 10.0), door(160.0, 170.0, 10.0), window(145.0, 151.0), window(152.6, 158.0),
                      window(172.0, 177.0)])
    for x in (x0 + 1.0, x1 - 1.0):
        holed_wall(b, "z", h.x(x), 2.0, z0 + 2.0, z1 - 2.0, 0.0, top, wall_c,
                   holes=[(68.0, 76.0, fl - 1.0, 10.0)])
    slab(b, h.r(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), top + 1.2, 1.2, t["roof"], studs=True)
    # bands of stone, corner stones, the arches' keystones
    for sz, zf in ((-1, z0), (1, z1)):
        hbox(h, x0 - 0.3, x1 + 0.3, 11.6, 12.4, *zz(1, zf, zf + sz * 0.5), trim)
        hbox(h, x0 - 0.3, x1 + 0.3, 13.2, 14.0, *zz(1, zf, zf + sz * 0.7), trim)
        for a, c, hd in (((146.0, 154.0, 11.0), (168.0, 176.0, 10.0)) if sz < 0 else
                         ((134.0, 142.0, 10.0), (160.0, 170.0, 10.0))):
            for x in (a - 0.6, c + 0.6):
                hbox(h, x - 0.6, x + 0.6, 0.0, hd + 0.8, *zz(1, zf, zf + sz * 0.6), trim)
            hbox(h, (a + c) / 2.0 - 1.0, (a + c) / 2.0 + 1.0, hd - 0.4, hd + 1.3, *zz(1, zf, zf + sz * 0.8), trim)
    for x in (x0, x1):
        s = -1 if x == x0 else 1
        hbox(h, *zz(1, x, x + s * 0.5), 11.6, 12.4, z0, z1, trim)
        for z in (66.8, 77.2):
            hbox(h, *zz(1, x, x + s * 0.6), 0.0, 10.8, z - 0.6, z + 0.6, trim)
        # the sand has got in at the ends as well
    drift(h, 119.0, 128.0, 60.0, 66.6, 3.2, 2, seed=21)
    drift(h, 180.0, 190.0, 88.0, 77.8, 4.8, 3, seed=22)
    # its canopy over Station Road, on iron posts
    hbox(h, 130.0, 143.0, 10.6, 11.2, 52.0, z0, t["pop3"], studs=True)
    hbox(h, 161.0, 180.0, 10.6, 11.2, 52.0, z0, t["pop3"], studs=True)
    for x in (131.0, 142.0, 162.0, 179.0):
        h.box(x, 5.3, 53.0, 0.9, 10.6, 0.9, t["pop3"])
    for a, c in ((130.0, 143.0), (161.0, 180.0)):
        n = int((c - a) // 1.6)
        for i in range(n):
            xa = a + (c - a) * i / n
            hbox(h, xa + 0.2, xa + (c - a) / n - 0.2, 9.8 - 0.4 * (i % 2), 10.6, 51.9, 52.05, t["cloth2"] if i % 2 else CREAM,
                 collide=False)
    hsign(h, 136.6, 12.9, z0, 13.6, 1.8, "z-", "EVERNEAR JUNCTION", *PLATE)
    hsign(h, 168.0, 12.9, z0, 13.6, 1.8, "z-", "CHANGE HERE FOR THEN", *PLATE)
    # inside: the ticket office, benches back to back, the board, the clock
    hbox(h, 130.0, 134.6, fl, fl + 8.6, 62.0, 67.6, WALNUT)
    hbox(h, 129.8, 135.0, fl + 8.6, fl + 9.2, 62.0, 68.0, t["metal"], material="metal")
    hpanel(h, 134.6, fl + 5.0, 64.8, 3.6, 3.4, "x+", "#fff0c4", decal="hourglass_ticket", material="neon", d=0.12)
    hsign(h, 134.6, fl + 7.8, 64.8, 5.0, 1.2, "x+", "TICKETS (SINGLES TO YESTERDAY)", *BRASSY)
    for z in (67.2, 77.2):
        for x in (152.0, 160.2):
            hbox(h, x - 3.5, x + 3.5, fl, fl + 1.7, z - 1.9, z + 1.9, t["wood"], studs=True)
            hbox(h, x - 3.5, x + 3.5, fl + 1.7, fl + 4.4, z - 0.35, z + 0.35, t["wood2"])
    hbox(h, 172.6, 177.6, fl, fl + 2.6, 61.9, 64.6, "#8a4a2a", studs=True)
    hbox(h, 173.2, 176.4, fl + 2.6, fl + 4.6, 62.2, 64.2, "#3a6a8a", studs=True)
    b.rig("hourglass_board", h.x(143.6), fl + 9.6, z1 - 2.0, yaw=math.pi, seed=h.sx)
    b.rig("hourglass_backclock", h.x(154.0), top, 72.0, seed=h.sx, c=t["metal"], d=t["ivory"])
    strip_light(b, h.x(154.0), 65.0, top, 40.0, "x", t["glow"])
    strip_light(b, h.x(154.0), 79.0, top, 40.0, "x", t["glow"])
    # lockdown pads down the hall
    for x, z in ((166.6, 72.2), (174.6, 72.2), (145.0, 72.2)):
        b.outpost(h.team, h.x(x), fl, z, h.yaw_out)
    # on the roof: its name in lights, a lantern of glass, a tank
    hbox(h, 158.0, 172.0, top + 1.2, top + 3.4, 68.0, 76.0, t["metal2"], material="metal")
    hbox(h, 158.6, 171.4, top + 3.4, top + 3.8, 68.6, 75.4, t["glow"], material="neon", collide=False)
    hbox(h, 130.0, 137.0, top + 1.2, top + 5.6, 66.0, 73.0, t["wood"], studs=True)
    for za in (z0 - 1.0, z1 + 0.2):
        for a, c in ((x0 - 1.0, 138.0), (170.0, x1 + 1.0)):
            hbox(h, a, c, top + 1.2, top + 2.8, za, za + 0.8, t["stone2"])
    # the footbridge: on along the top of the hall, over the platform and the
    # train, with stairs down at its end -- one way to the sand, the other up
    # to the rail along the glass
    y = AQ_Y
    a, c = 146.0, 154.0
    slab(b, h.r(a, c, 58.0, 122.0), y, 1.6, t["wood"], studs=True)
    hbox(h, a + 0.4, c - 0.4, top + 1.2, y - 1.6, z0 - 1.0, z1 + 1.0, t["stone2"])
    for x, s in ((a, -1), (c, 1)):
        hbox(h, *zz(1, x, x - s * 0.5), y, y + 2.6, 86.0 if s < 0 else 91.0, 112.6 if s < 0 else 122.0, t["metal"],
             material="metal")
        for z in (97.6, 111.4):
            h.box(x - s * 1.2, (y - 1.6) / 2.0, z, 1.2, y - 1.6, 1.2, IRON)
    for x in (a - 2.2, c):               # two steps between the bridge and the roof, either side
        hbox(h, x, x + 2.2, top + 1.2, top + 2.6, 76.0, 82.0, t["stone"], studs=True)
    # down to the platform
    h.flight_x(c, 172.0, 86.0, 91.0, y, 2.4, t["wood2"], fill=2.4, lights=t["glow"])
    # down to the sand by the crack
    h.flight_x(a, 122.0, 113.0, 121.0, y, 0.0, t["wood2"], fill=0.0, lights=t["glow"])


def _train(b: kit.RelayArea, h: Half) -> None:
    """The 7:59, which got as far as here: an engine with its nose in a dune
    and two carriages you can walk through, along platform 1."""
    t = tone(h)
    px0, px1, pz0, pz1 = PLATFORM
    py = 2.4
    # the platform, its edge, its steps at the ends
    slab(b, h.r(px0, px1, pz0, pz1), py, py, t["stone2"], studs=True)
    hbox(h, px0, px1, py, py + 0.08, pz1 - 1.8, pz1 - 1.1, CREAM, collide=False)
    hbox(h, px0, px1, py, py + 0.06, pz1 - 0.8, pz1, t["cloth2"], collide=False)
    hbox(h, px0 - 3.0, px0, 0.0, 1.2, pz0, pz1, t["stone"], studs=True)
    hbox(h, px1, px1 + 3.0, 0.0, 1.2, pz0, pz1, t["stone"], studs=True)
    # the canopy, on iron columns, its valance
    cy = 13.4
    for a, c in ((114.0, 145.0), (174.0, 202.0)):
        hbox(h, a, c, cy, cy + 0.8, 86.0, 97.6, t["pop3"], studs=True)
        n = int((c - a) // 2.0)
        for i in range(n):
            xa = a + (c - a) * i / n
            hbox(h, xa + 0.2, xa + (c - a) / n - 0.2, cy - 1.2 + 0.4 * (i % 2), cy, 97.45, 97.6,
                 t["cloth"] if i % 2 else CREAM, collide=False)
        for x in (a + 3.0, (a + c) / 2.0, c - 3.0):
            h.box(x, (py + cy) / 2.0, 92.0, 1.0, cy - py, 1.0, t["pop3"])
            h.box(x, cy - 0.6, 92.0, 3.0, 1.2, 1.4, t["pop"])
    # signs hung under it, trunks, a trolley, a weighing machine
    for x in (129.0, 188.0):
        b.rig("hourglass_hangsign", h.x(x), cy, 95.0, yaw=0.0, seed=x, text="1" if x < 150 else "WAY OUT")
    for x, z, s, c in ((118.0, 87.4, 2.6, "#8a4a2a"), (121.0, 87.2, 2.0, "#3a6a8a"), (182.0, 87.4, 2.8, "#9a5a34"),
                       (185.0, 87.2, 2.2, "#5a3a6a"), (196.6, 88.0, 3.0, "#3a7a5a")):
        hbox(h, x - s * 0.7, x + s * 0.7, py, py + s * 0.8, z - s / 2.0, z + s / 2.0, c, studs=True)
    hbox(h, 134.6, 137.4, py, py + 6.6, 85.0, 87.4, t["cloth"])
    hpanel(h, 136.0, py + 4.8, 87.4, 2.2, 2.2, "z+", CREAM, decal="hourglass_scale", d=0.12)
    kit.bench(b, h.x(126.0), 87.0, "x", t["wood"], py)
    kit.bench(b, h.x(191.0), 87.0, "x", t["wood"], py)
    b.rig("hourglass_skeleton", h.x(126.0), py + 1.45, 87.0, yaw=0.0, seed=h.sx)
    b.rig("hourglass_commuters", h.x(158.0), py, 94.6, half=36.0, seed=h.sx)
    # the track
    tx0, tx1, tz0, tz1 = TRACK
    slab(b, h.r(tx0, tx1, tz0, tz1), 0.5, 0.5, "#7a6a60", studs=True)
    for x in range(int(tx0) + 2, int(tx1), 5):
        hbox(h, x - 0.8, x + 0.8, 0.5, 0.7, 99.4, 109.4, "#5a4030", collide=False)
    for z in (101.4, 107.0):
        hbox(h, tx0, tx1, 0.7, 1.2, z - 0.2, z + 0.2, "#a8b0b8", material="metal")
    # the engine: a boiler, a cab, a chimney, a buffer beam in the sand
    z0, z1 = 99.6, 108.6
    zc = (z0 + z1) / 2.0
    body, dark = t["cloth"], "#2c2c34"
    hbox(h, 116.0, 141.0, 1.2, 3.4, z0 + 1.0, z1 - 1.0, dark)
    hbox(h, 118.0, 134.0, 3.4, 9.4, zc - 3.0, zc + 3.0, body)
    hbox(h, 118.6, 133.4, 9.4, 10.2, zc - 2.0, zc + 2.0, body)
    for x in (120.6, 126.0, 131.0):
        hbox(h, x - 0.4, x + 0.4, 3.3, 9.6, zc - 3.12, zc + 3.12, t["metal"], collide=False)
    hbox(h, 134.0, 141.0, 3.4, 11.6, z0, z1, body)
    hbox(h, 133.4, 142.0, 11.6, 12.4, z0 - 0.4, z1 + 0.4, dark, studs=True)
    h.cyl(121.0, 12.2, zc, 2.8, 4.4, 2.8, dark)
    h.cyl(121.0, 14.6, zc, 3.8, 0.8, 3.8, t["metal"], material="metal")
    h.cyl(127.4, 11.2, zc, 3.0, 2.2, 3.0, t["metal"], material="metal")
    for sz in (-1, 1):
        for x, r in ((120.4, 3.0), (125.6, 5.4), (131.6, 5.4)):
            h.cyl(x, 1.2 + r / 2.0 - 0.4, zc + sz * 3.75, r, 0.7, r, t["metal2"], r=[math.pi / 2.0, 0.0, 0.0], collide=False,
                  material="metal")
        hpanel(h, 137.5, 8.4, zc + sz * 4.5, 3.6, 3.0, "z+" if sz > 0 else "z-", "#fff0c4", decal="hourglass_panes",
               material="neon", d=0.12)
        hsign(h, 126.2, 6.4, zc + sz * 3.0, 8.0, 1.6, "z+" if sz > 0 else "z-", "7:59", *PLATE)
    b.rig("hourglass_steam", h.x(121.0), 15.0, zc, c="#f4f0ea")
    # the carriages: two saloons with a door each side at both ends
    for k, (a, c) in enumerate(((146.0, 173.0), (175.0, 202.0))):
        paint = t["pop3"] if k else t["cloth"]
        hbox(h, a + 1.0, c - 1.0, 1.2, 1.8, z0 + 0.8, z1 - 0.8, dark)
        hbox(h, a, c, 1.8, py, z0, z1, t["wood"], studs=True)
        lo, hi = h.xs(a, c)
        doors = [tuple(sorted((h.x(p), h.x(p + 5.6)))) + (py - 1.0, 11.0) for p in (a + 2.0, c - 7.6)]
        panes = [tuple(sorted((h.x(p), h.x(p + 3.4)))) + (5.6, 9.6) for p in (a + 9.2, a + 14.4)]
        for zw in (z0 + 0.4, z1 - 0.4):
            holed_wall(b, "x", zw, 0.8, lo, hi, py, 11.4, paint, holes=doors + panes, glass=True)
        for x in (a + 0.4, c - 0.4):
            hbox(h, x - 0.4, x + 0.4, py, 11.4, z0 + 0.8, z1 - 0.8, paint)
        hbox(h, a - 0.4, c + 0.4, 11.4, 12.2, z0 - 0.5, z1 + 0.5, dark, studs=True)
        hbox(h, a + 2.0, c - 2.0, 12.2, 13.4, zc - 2.4, zc + 2.4, dark, studs=True)
        for zs, f in ((z0, "z-"), (z1, "z+")):
            hsign(h, (a + c) / 2.0, 10.5, zs, 9.0, 1.0, f, "SOMEDAY EXPRESS" if k else "THE PAST CLASS", *PLATE)
        strip_light(b, h.x((a + c) / 2.0), zc, 11.4, 18.0, "x", "#ffe8b0")
        # seats down the far side, a table with somebody's lunch
        for x in (a + 10.4, a + 16.4):
            hbox(h, x - 2.2, x + 2.2, py, py + 1.6, z1 - 3.2, z1 - 0.8, t["velvet2"], studs=True)
            hbox(h, x - 2.2, x + 2.2, py + 1.6, py + 3.0, z1 - 1.5, z1 - 0.8, t["velvet"])
        for x in (a + 5.0, c - 5.0):
            for zw in (zc - 2.6, zc + 2.6):
                h.cyl(x, 1.2, zw, 2.6, 0.8, 2.6, "#8a8a92", r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    # the sand it ran into
    dune(h, 110.0, 104.0, 12.0, 7.0, 4, rise=1.5, band=2.0, keep=((109.0, 207.0, 84.0, 98.4),))


def _school(b: kit.RelayArea, h: Half) -> None:
    """School Hill: a dune with a class still sitting on it, every desk
    facing the blackboard at the top."""
    t = tone(h)
    cx, cz = SCHOOL
    top = dune(h, cx, cz, 21.0, 21.0, 6, band=3.0, keep=((74.0, 98.0, 47.0, 60.0), (109.0, 207.0, 84.0, 98.4)))
    # the blackboard and the desk before it
    hbox(h, cx - 5.4, cx + 5.4, top, top + 7.4, cz - 3.4, cz - 2.8, WALNUT_LIGHT)
    hpanel(h, cx, top + 4.4, cz - 2.8, 10.0, 5.2, "z+", "#2a5a48", decal="hourglass_blackboard", d=0.12)
    hpanel(h, cx, top + 4.4, cz - 3.4, 10.0, 5.2, "z-", "#2a5a48", decal="hourglass_blackboard2", d=0.12)
    hbox(h, cx - 5.6, cx + 5.6, top + 1.4, top + 1.7, cz - 2.8, cz - 2.2, WALNUT)
    hbox(h, cx - 2.6, cx + 2.6, top, top + 2.4, cz - 0.2, cz + 2.2, t["wood"], studs=True)
    b.rig("hourglass_teacher", h.x(cx), top + 2.4, cz + 1.0, seed=h.sx, floor=top)
    # the desks, down the terraces in rows
    for j, z in enumerate((cz + 6.6, cz + 11.0, cz + 15.4)):
        for x in ((cx - 5.0, cx + 5.0) if j % 2 else (cx - 8.0, cx, cx + 8.0)):
            y = _dune_top(z - cz, x - cx, 21.0, 21.0, 6, 3.0)
            hbox(h, x - 1.7, x + 1.7, y - 0.06, y + 2.0, z - 1.0, z + 0.6, t["wood"], studs=True)
            hbox(h, x - 1.9, x + 1.9, y + 2.0, y + 2.4, z - 1.2, z + 0.8, WALNUT_LIGHT)
    post_board(h, cx - 13.0, cz + 15.0, 0.0, 5.4, 9.0, 2.0, "z+", "CLASS IS NOT DISMISSED", *BOARD)


def _dune_top(dz, dx, rx, rz, levels, band, rise=1.6, top=0.28) -> float:
    """How high a round :func:`dune` stands at an offset from its middle."""
    y = 0.0
    for k in range(levels):
        f = 1.0 - (1.0 - top) * k / max(1.0, levels - 0.4)
        n = max(1, int(round(rz * f / band)))
        j = math.floor(dz / band)
        if not -n <= j < n:
            break
        u = (j + 0.5) * band / (rz * f)
        if abs(u) >= 1.0 or abs(dx) > round(rx * f * math.sqrt(1.0 - u * u)):
            break
        y = rise * (k + 1)
    return y


# =============================================================== the picture house's side
def _runaway(b: kit.RelayArea, h: Half) -> None:
    """The Runaway: a cutting the running sand has made, ten down, from the
    porch's foot along to the tower's side, with rock in its walls, bridges
    over it, a stair out of it half-way and another on down."""
    t = tone(h)
    x0, x1 = RUN_X
    z0, z1 = RUN_Z
    y = RUN_Y
    down = RUN_DOWN
    floor = carve((x0 + 16.0, x1, z0, z1), [down])
    for r in floor:
        slab(b, h.r(*r), y, 3.0, t["s2"], studs=True)
    slab(b, h.r(LINK_X[0], LINK_X[1], z1, -TOWER[2]), y, 3.0, t["stone2"], studs=True)
    # down into it at the near end
    h.flight_x(x0, x0 + 16.0, z0, z1, 0.0, y, t["rock2"], fill=y - 3.0, rise=1.7, lights=t["glow"])
    # its sides below the sand: rock, open where the ways out are
    lo, hi = h.xs(x0, x1)
    gap = tuple(sorted((h.x(LINK_X[0]), h.x(LINK_X[1])))) + (y - 1.0, -5.0)
    out = tuple(sorted((h.x(RUN_OUT[0]), h.x(RUN_OUT[1])))) + (y - 1.0, -5.0)
    holed_wall(b, "x", z1 + 0.5, 1.0, lo, hi, y - 3.0, -6.0, t["rock"], holes=[gap])
    holed_wall(b, "x", z0 - 0.5, 1.0, lo, hi, y - 3.0, -6.0, t["rock"], holes=[out])
    hbox(h, x1, x1 + 1.0, y - 3.0, -6.0, z0 - 1.0, z1 + 1.0, t["rock"])
    for s, x in ((-1, LINK_X[0]), (1, LINK_X[1])):
        hbox(h, *zz(1, x, x + s), y - 1.0, -6.0, z1 + 1.0, -TOWER[2], t["rock"])
    # layers in the walls, ledges to stand behind, slabs come off them
    rng = random.Random(77)
    x = x0 + 18.0
    while x < x1 - 8.0:
        w = rng.uniform(7.0, 13.0)
        for sz, zf in ((1, z1), (-1, z0)):
            if sz > 0 and x + w > LINK_X[0] - 2.0 or sz < 0 and x + w > RUN_OUT[0] - 2.0 and x < RUN_OUT[1] + 2.0:
                continue
            d = rng.uniform(0.5, 1.3)
            k = rng.randrange(3)
            top = (y + 3.4, y + 5.4, y + 7.8)[k]
            hbox(h, x, x + w - 1.0, y, top, *zz(1, zf, zf - sz * d), (t["rock2"], t["rock"], t["rock3"])[k], studs=True)
        x += w + rng.uniform(1.0, 5.0)
    for x, z, w, d, hgt in ((108.0, -47.6, 5.0, 3.4, 3.0), (131.0, -54.6, 4.4, 4.0, 3.6), (171.0, -46.8, 6.0, 3.0, 2.6),
                            (192.0, -48.4, 4.0, 4.4, 3.4), (214.0, -54.4, 5.4, 4.0, 3.0), (229.0, -47.4, 4.4, 4.0, 4.2)):
        hbox(h, x - w / 2.0, x + w / 2.0, y, y + hgt, z - d / 2.0, z + d / 2.0, t["rock2"], studs=True)
        hbox(h, x - w / 2.0 + 0.7, x + w / 2.0 - 1.1, y + hgt, y + hgt + 1.0, z - d / 2.0 + 0.6, z + d / 2.0 - 0.6,
             t["s3"], studs=True)
    # rails round the hole of the stair on down
    hbox(h, down[0], down[1], y, y + 2.2, down[3], down[3] + 0.6, t["metal"], material="metal")
    hbox(h, down[1], down[1] + 0.6, y, y + 2.2, down[2], down[3] + 0.6, t["metal"], material="metal")
    # out of it on the picture house's side
    h.flight_z(RUN_OUT[3], RUN_OUT[2], RUN_OUT[0], RUN_OUT[1], y, 0.0, t["rock2"], fill=y - 3.0, rise=1.7,
               lights=t["glow"])
    for x in (RUN_OUT[0] - 1.0, RUN_OUT[1]):
        hbox(h, x, x + 1.0, y - 1.0, -6.0, RUN_OUT[2], z0 - 1.0, t["rock"])
    # the bridges: planks, planks, and one of rock the sand left
    for a, c, rock in ((112.0, 122.0, 0), (144.0, 156.0, 0), (184.0, 193.0, 0), (218.0, 230.0, 1)):
        if rock:
            hbox(h, a, c, -1.6, 0.02, z0 - 0.6, z1 + 0.6, t["rock2"], studs=True)
            hbox(h, a + 1.5, c - 1.5, 0.02, 0.9, z0 + 0.4, z0 + 1.8, t["rock"], studs=True)
            for zf, s in ((z0, 1), (z1, -1)):
                hbox(h, a + 0.8, c - 0.8, -3.4, -1.6, *zz(1, zf, zf + s * 3.2), t["rock"])
                hbox(h, a + 1.6, c - 1.6, -5.4, -3.4, *zz(1, zf, zf + s * 1.6), t["rock3"])
        else:
            n = 7
            for i in range(n):
                za, zb = z0 - 1.0 + (z1 - z0 + 2.0) * i / n, z0 - 1.0 + (z1 - z0 + 2.0) * (i + 1) / n
                hbox(h, a, c, 0.0, 0.5 + 0.05 * (i % 2), za, zb, t["wood"] if i % 2 else t["wood2"], studs=True)
            for x in (a + 0.8, c - 0.8):
                hbox(h, x - 0.5, x + 0.5, -1.2, 0.0, z0, z1, t["wood2"])
            for x in (a, c - 0.5):
                hbox(h, x, x + 0.5, 0.5, 2.7, z0 - 1.0, z1 + 1.0, t["wood2"])
    b.rig("hourglass_runaway", h.x(x0 + 18.0), y, (z0 + z1) / 2.0, q=[h.x(x1 - 2.0), y, (z0 + z1) / 2.0], w=5.0,
          side=h.sx)
    # lamps let into the rock, so that it can be seen down there
    for x in range(int(x0) + 24, int(x1) - 6, 18):
        for sz, zf in ((1, z1), (-1, z0)):
            if sz > 0 and x > LINK_X[0] - 3.0 or sz < 0 and RUN_OUT[0] - 2.0 < x < RUN_OUT[1] + 2.0:
                continue
            hpanel(h, float(x), y + 8.6, zf, 1.6, 1.4, "z-" if sz > 0 else "z+", t["glow"], material="neon")
    post_board(h, 81.0, -42.6, 0.0, 5.0, 8.4, 2.0, "x-", "THE RUNAWAY (IT GOT AWAY)", *BOARD)
    # the room of the link under the sand: a ceiling to go under
    slab(b, h.r(LINK_X[0], LINK_X[1], -42.0, -TOWER[2]), 0.0, 1.6, t["stone"], studs=True)
    strip_light(b, h.x(245.0), -35.0, -1.6, 7.0, "x", t["glow"])


def _clock_heap(b: kit.RelayArea, h: Half) -> None:
    """The alarm clocks: every one that was ever slept through, in a heap."""
    t = tone(h)
    cx, cz = CLOCKS
    top = dune(h, cx, cz, 20.0, 18.0, 3, band=3.0, keep=((74.0, 98.0, -60.0, -47.0), (0.0, 400.0, -60.0, 0.0)), top=0.55)
    # each a solid block the script draws a clock round
    colours = ("#e8523e", "#3a8ad8", "#ffc83a", "#4ab06a", "#c05ac8", "#ff8a3a", "#3ac8c0", "#f0ece0")
    shift = 0 if h.sx < 0 else 3
    for i, (dx, dz, r, up) in enumerate(((-9.0, 0.0, 5.2, 0.0), (-1.0, 1.4, 5.8, 0.0), (7.4, -0.6, 5.2, 0.0),
                                         (-5.4, -6.4, 5.0, 0.0), (3.4, -6.8, 5.4, 0.0), (-5.0, 0.4, 4.6, 8.32),
                                         (3.4, 0.4, 4.8, 9.28), (-1.0, -6.6, 4.4, 8.64))):
        x, z, y = cx + dx, cz + dz, top + up + r * 0.8
        c = colours[(i + shift) % 8]
        h.box(x, y, z, r * 1.6, r * 1.6, 3.4, c, studs=True)
        b.rig("hourglass_alarm", h.x(x), y, z, yaw=0.0, r=r, seed=i * 1.9 + h.sx, c=c)
    r = 6.0
    base = top + 9.28 + 4.8 * 1.6
    h.box(cx - 0.6, base + r * 0.8, cz + 0.4, r * 1.6, r * 1.6, 3.8, "#ffd23a", studs=True)
    b.rig("hourglass_alarm", h.x(cx - 0.6), base + r * 0.8, cz + 0.4, yaw=0.0, r=r, seed=33.0 + h.sx, c="#ffd23a", king=1)
    # small ones rolled down the slope
    for x, z, s, c in ((cx + 13.0, cz + 9.0, 2.6, 2), (cx - 12.0, cz + 10.0, 2.2, 5), (cx + 15.0, cz - 6.0, 3.0, 0),
                       (cx - 14.0, cz - 9.0, 2.4, 6)):
        y = _dune_top(z - cz, x - cx, 20.0, 18.0, 3, 3.0, top=0.55)
        h.box(x, y + s * 0.8, z, s * 1.6, s * 1.6, 1.8, colours[c], studs=True)
        b.rig("hourglass_alarm", h.x(x), y + s * 0.8, z, yaw=0.0, r=s, seed=x + z, c=colours[c], small=1)
    post_board(h, cx + 12.0, cz + 16.0, 0.0, 5.0, 8.4, 2.0, "z+", "FIVE MORE MINUTES", *BOARD)


def _cinema(b: kit.RelayArea, h: Half) -> None:
    """THE YESTERDAY: a picture house showing last week.  A foyer behind a
    lit front, the stalls going down to the screen; up the stairs the circle
    bar, through it the balcony with the projector, and on up to the roof,
    where screen two is a sheet -- and where there is a hole, so that there
    is a dune in the back stalls."""
    t = tone(h)
    x0, x1, z0, z1 = CINEMA
    fl, bar, roof = -1.2, 8.6, 17.6               # (the foyer is a step down off the street)
    slab_t = 0.8
    y1 = roof - slab_t
    foot = -9.0
    mid = -86.0                                   # the wall between foyer and stalls
    lo, hi = h.xs(x0, x1)
    wall_c = t["pop"]

    def hole(a, c, sill, head):
        return tuple(sorted((h.x(a), h.x(c)))) + (sill, head)
    # ---- the walls, all the way round and down to the bottom of the stalls
    holed_wall(b, "x", z1 - 1.0, 2.0, lo, hi, foot, y1, wall_c,
               holes=[hole(132.0, 141.0, 0.0, bar - slab_t), hole(163.0, 172.0, 0.0, bar - slab_t)])
    holed_wall(b, "x", z0 + 1.0, 2.0, lo, hi, foot, y1, wall_c)
    for x in (x0 + 1.0, x1 - 1.0):
        holed_wall(b, "z", h.x(x), 2.0, z0 + 2.0, z1 - 2.0, foot, y1, wall_c, holes=[(-124.0, -115.0, 0.0, 9.0)])
    # the one across the middle: two ways through below, two above
    _windows_wall(b, "x", mid - 1.0, 2.0, *h.xs(x0 + 2.0, x1 - 2.0), fl, y1, t["enamel"],
                  [hole(133.0, 142.0, fl - 1.0, bar - slab_t), hole(162.0, 171.0, fl - 1.0, bar - slab_t),
                   hole(146.0, 154.0, bar, y1 - 0.4), hole(160.0, 168.0, bar, y1 - 0.4)])

    # ---- the foyer: kiosk, notices, a stair up at the end
    slab(b, h.r(x0 + 2.0, x1 - 2.0, mid - 2.0, z1 - 2.0), fl, 2.0, CARPET if h.sx < 0 else "#2a3f86", studs=True)
    for i in range(7):
        xa = x0 + 6.0 + i * 8.0
        hbox(h, xa, xa + 3.0, fl, fl + 0.05, -83.0, -68.0, t["metal"], collide=False)
    hbox(h, 148.0, 156.0, fl, fl + 3.4, -76.0, -71.0, WALNUT, studs=True)
    hbox(h, 147.6, 156.4, fl + 3.4, fl + 3.9, -76.4, -70.6, t["metal"], material="metal")
    b.rig("hourglass_popcorn", h.x(152.0), fl + 3.9, -73.4, yaw=0.0, seed=h.sx, c=t["cloth"])
    hsign(h, 147.6, fl + 5.4, mid, 6.0, 5.6, "z+", "COMING YESTERDAY", *CARD)
    hsign(h, 156.4, fl + 5.4, mid, 6.0, 5.6, "z+", "HELD OVER FROM LAST WEEK", *CARD)
    strip_light(b, h.x(152.0), -75.0, bar - slab_t, 40.0, "x", t["glow"])
    for x in (139.6, 164.4, 173.0):               # lockdown pads
        b.outpost(h.team, h.x(x), fl, -72.0, h.yaw_out)
    h.flight_x(142.0, 125.0, -84.0, -78.0, fl, bar, t["wood"], fill=fl, rise=1.7, lights=t["glow"])

    # ---- the stalls: dug down to the screen in terraces, seats on each
    sx0, sx1, sz0, sz1 = x0 + 2.0, x1 - 2.0, z0 + 2.0, mid - 2.0
    rows, run, deep = 5, 6.0, 1.2
    for k in range(rows):
        za, zb, y = sz1 - run * (k + 1), sz1 - run * k, fl - deep * k
        slab(b, h.r(sx0, sx1, za, zb), y, y - foot, t["velvet"], studs=True)
        for a, c in ((130.4, 145.6), (158.4, 173.6)):
            hbox(h, a, c, y, y + 1.5, za + 1.0, za + 2.8, t["velvet2"], studs=True)
            hbox(h, a, c, y + 1.5, y + 3.3, za + 2.2, za + 2.8, t["cloth"])
        # a strip of light at each step, down the middle
        hbox(h, 146.4, 157.6, y - 0.5, y - 0.2, za - 0.06, za, "#ffd98a", material="neon", collide=False)
    bottom = fl - deep * rows
    slab(b, h.r(sx0, sx1, sz0, sz1 - run * rows), bottom, bottom - foot, t["wood2"], studs=True)
    for s, xe in ((-1, sx0), (1, sx1)):           # out at the front of it, either hand
        h.flight_x(xe - s * 10.0, xe, -124.0, -115.0, bottom, 0.0, t["wood"], fill=bottom, rise=1.5, lights=t["glow"])
    # the stage, the screen in its curtains, the picture
    hbox(h, 137.0, 167.0, bottom, bottom + 2.4, sz0, sz0 + 6.0, WALNUT, studs=True)
    hbox(h, 134.0, 170.0, bottom + 2.4, y1, sz0, sz0 + 1.0, "#1a1620")
    hbox(h, 133.0, 136.0, bottom + 2.4, 12.4, sz0 + 1.0, sz0 + 2.4, t["cloth"])
    hbox(h, 168.0, 171.0, bottom + 2.4, 12.4, sz0 + 1.0, sz0 + 2.4, t["cloth"])
    hbox(h, 132.6, 171.4, 12.4, y1, sz0 + 1.0, sz0 + 2.8, t["velvet"])
    b.rig("hourglass_film", h.x(152.0), 4.8, sz0 + 1.02, yaw=0.0, w=30.0, h=14.0, from_p=[h.x(152.0), 13.0, -96.4],
          seed=h.sx)
    # a dune, where the roof has let it in
    dune(h, 164.5, -106.0, 10.0, 9.0, 4, rise=1.3, band=2.0, y0=-4.8,
         keep=((0.0, 400.0, -100.0, 0.0), (0.0, 400.0, -200.0, -112.0)))
    b.rig("hourglass_trickle", h.x(164.5), 60.0, -106.0, foot=1.0, w=1.6, seed=5.0 + h.sx, c=t["s4"])
    for z in (-93.0, -103.0, -112.0):             # house lights, the exits lit
        for x, f in ((x0 + 2.0, "x+"), (x1 - 2.0, "x-")):
            hpanel(h, x, 5.0 if z > -98.0 else 7.6, z, 1.6, 2.6, f, "#ffcf8a", material="neon", d=0.16)
    for x, f in ((x0 + 2.0, "x+"), (x1 - 2.0, "x-")):
        hsign(h, x, 10.4, -119.5, 5.0, 1.4, f, "WAY OUT", "#1c6a3a", "#f0fff4")

    # ---- the balcony: over the back rows, the projector on it
    hbox(h, x0 + 2.0, x1 - 2.0, bar - slab_t, bar, -98.0, mid - 2.0, t["wood"], studs=True)
    hbox(h, x0 + 2.0, x1 - 2.0, bar, bar + 2.4, -98.0, -97.4, t["metal2"], material="metal")
    for x in (134.0, 170.0):
        hbox(h, x - 0.7, x + 0.7, fl - deep, bar - slab_t, -97.6, -96.2, t["metal"], material="metal")
    hbox(h, 149.6, 154.4, bar, bar + 2.8, -96.4, -92.4, IRON, studs=True)
    b.rig("hourglass_projector", h.x(152.0), bar + 2.8, -94.4, yaw=math.pi, seed=h.sx)
    for a, c in ((126.0, 140.0), (164.0, 178.0)):
        hbox(h, a, c, bar, bar + 1.5, -96.0, -94.2, t["velvet2"], studs=True)
        hbox(h, a, c, bar + 1.5, bar + 3.3, -94.8, -94.2, t["cloth"])

    # ---- the circle bar over the foyer: its floor, round the stair; a rail
    # along the stair; the counter with the bottles behind it, tables, and
    # last week's stars down the wall
    for r in carve((x0 + 2.0, x1 - 2.0, mid, z1 - 2.0), [(122.0, 145.0, -84.0, -78.0)]):
        hbox(h, r[0], r[1], bar - slab_t, bar, r[2], r[3], t["wood2"], studs=True)
    hbox(h, 122.0, 125.0, bar - slab_t, bar, -84.0, -78.0, t["wood2"], studs=True)
    hbox(h, 125.0, 145.6, bar, bar + 2.4, -78.0, -77.4, t["metal"], material="metal")
    hbox(h, 125.0, 143.6, bar, bar + 2.4, -84.6, -84.0, t["metal"], material="metal")
    hbox(h, 145.0, 145.6, bar, bar + 2.4, -83.0, -78.0, t["metal"], material="metal")
    hbox(h, 124.0, 155.0, bar, bar + 0.1, -76.4, -67.0, t["velvet2"], collide=False)
    hbox(h, 147.0, 172.0, bar, bar + 0.1, -85.4, -77.0, t["velvet2"], collide=False)
    hbox(h, 174.0, 176.4, bar, bar + 3.2, -86.0, -76.0, WALNUT, studs=True)
    hbox(h, 173.6, 176.8, bar + 3.2, bar + 3.7, -86.0, -75.6, t["metal"], material="metal")
    hbox(h, 181.0, 182.0, bar, bar + 6.6, -85.0, -75.0, WALNUT_DARK)
    for k in range(3):
        hbox(h, 180.2, 181.0, bar + 2.0 + 1.9 * k, bar + 2.2 + 1.9 * k, -84.6, -75.4, t["metal"], material="metal")
        for i in range(7):
            hbox(h, 180.3, 180.9, bar + 2.2 + 1.9 * k, bar + 3.3 + 1.9 * k + 0.3 * ((i + k) % 2), -84.2 + 1.3 * i,
                 -83.5 + 1.3 * i, LOST[(i * 3 + k) % 8])
    b.rig("hourglass_barkeep", h.x(178.4), bar, -80.0, yaw=yaw_of(h, "x-"), seed=h.sx)
    for i, x in enumerate((141.0, 157.0, 170.6)):
        hpanel(h, x, bar + 4.6, mid, 3.0, 4.6, "z+", CREAM, decal="hourglass_film_%d" % (i % 2), d=0.14)
    for x in (128.0, 136.0, 144.0, 152.0):
        hpanel(h, x, bar + 5.0, z1 - 2.0, 1.4, 2.4, "z-", "#ffd98a", material="neon", d=0.16)
    strip_light(b, h.x(138.0), -72.0, y1, 24.0, "x", "#ffe2b0")
    strip_light(b, h.x(160.0), -81.0, y1, 24.0, "x", "#ffe2b0")
    for x, z in ((131.0, -70.6), (143.0, -70.6), (154.0, -79.6)):
        h.cyl(x, bar + 1.4, z, 3.0, 2.8, 3.0, t["wood"])
        h.cyl(x, bar + 2.95, z, 4.2, 0.3, 4.2, t["metal"], material="metal")
    h.flight_x(156.0, 176.0, -73.0, -67.0, bar, roof, t["wood"], fill=bar, lights=t["glow"])

    # ---- the roof, round that stair and round the hole the sand comes in by
    stair, leak = (158.0, 176.0, -73.0, -67.0), (158.0, 171.0, -112.0, -100.0)
    for r in carve((x0, x1, z0, z1), [stair, leak]):
        hbox(h, r[0], r[1], y1, roof, r[2], r[3], t["pop3"], studs=True)
    a, c, za, zb = leak
    for r in ((a - 1.0, c + 1.0, za - 1.0, za), (a - 1.0, c + 1.0, zb, zb + 1.0), (a - 1.0, a, za, zb), (c, c + 1.0, za, zb)):
        hbox(h, r[0], r[1], roof, roof + 0.4, r[2], r[3], t["stone2"])
    a, c, za, zb = stair
    for r in ((a - 0.6, c, zb, zb + 0.6), (a - 0.6, c, za - 0.6, za), (a - 0.6, a, za, zb)):
        hbox(h, r[0], r[1], roof, roof + 2.2, r[2], r[3], t["metal"], material="metal")
    slab(b, h.r(*AQ_X, z1 - 6.0, z1), AQ_Y, AQ_Y - roof, t["stone"], studs=True)
    for a, c in ((x0, 143.0), (157.0, x1)):
        hbox(h, a, c, roof, roof + 2.0, z1 - 0.8, z1, t["stone2"])
    for x in (x0, x1 - 0.8):
        hbox(h, x, x + 0.8, roof, roof + 2.0, z0 + 8.0, z1 - 0.8, t["stone2"])
    # screen two and its deck chairs; the plant, a tank, planters
    for z in (-122.0, -105.6):
        hbox(h, 126.0, 126.6, roof, 27.0, z, z + 0.6, WALNUT_DARK)
    hbox(h, 126.1, 126.5, 19.8, 26.6, -121.4, -105.6, "#fffaf0")
    b.rig("hourglass_sheetfilm", h.x(126.56), 23.2, -113.5, yaw=yaw_of(h, "x+"), w=15.0, h=6.2, seed=h.sx)
    for i, x in enumerate((134.0, 140.0, 146.0)):
        for k, z in enumerate((-119.0, -113.5, -108.0)):
            if (i + k) % 4 != 3:
                c = LOST[(i * 3 + k) % 8]
                hbox(h, x - 1.3, x + 1.0, roof, roof + 1.3, z - 1.3, z + 1.3, c, studs=True)
                hbox(h, x + 1.0, x + 1.7, roof, roof + 3.6, z - 1.3, z + 1.3, c)
    hbox(h, 174.0, 182.0, roof, roof + 4.0, -96.0, -88.0, t["metal2"], studs=True, material="metal")
    hbox(h, 175.0, 181.0, roof + 4.0, roof + 4.6, -95.0, -89.0, IRON)
    hbox(h, 174.0, 181.0, roof, 23.0, -126.0, -119.0, t["wood"], studs=True)
    hbox(h, 173.6, 181.4, 23.0, 24.0, -126.4, -118.6, t["roof"], studs=True)
    for x, z in ((126.0, -92.0), (140.0, -94.0), (163.0, -94.0)):
        hbox(h, x - 3.0, x + 3.0, roof, roof + 1.8, z - 1.6, z + 1.6, WALNUT, studs=True)
        b.rig("hourglass_topiary", h.x(x), roof + 1.8, z, seed=x + h.sx, c=LEAF, d=LEAF_DARK)
    for xa in (122.0, 132.0, 178.4):              # seams in the lead
        hbox(h, xa, xa + 4.4, roof, roof + 0.06, z0 + 9.0, z1 - 3.0, t["pop"], collide=False)

    # ---- the front: the marquee, its name up on the roof, film bills
    hbox(h, 126.0, 178.0, 11.4, 13.6, -64.0, -58.6, t["enamel"], studs=True)
    for x in range(127, 178, 3):
        hbox(h, x + 0.2, x + 1.0, 11.1, 11.4, -59.6, -58.8, "#ffe9a8", material="neon", collide=False)
    b.rig("hourglass_marquee", h.x(152.0), 12.5, -58.6, half=26.0, seed=h.sx)
    hsign(h, 139.0, 12.5, -58.6, 24.0, 1.8, "z+", "NOW SHOWING: LAST WEEK", *CARD)
    hsign(h, 165.0, 12.5, -58.6, 24.0, 1.8, "z+", "NEXT WEEK: LAST WEEK II", *CARD)
    kit.board_letters(b, h.x(152.0), 29.4, z1 - 1.4, "YESTERDAY", 5.0, *PLATE, "z+", 0.4)
    hbox(h, 131.0, 173.0, 26.0, 26.9, z1 - 2.0, z1 - 1.0, t["metal2"], material="metal")
    for x in (131.0, 142.0, 161.0, 172.0):
        hbox(h, x, x + 1.0, roof, 26.0, z1 - 2.0, z1 - 1.0, t["metal2"], material="metal")
    for x in (131.5, 142.5):
        hrod(h, (x, 25.6, z1 - 1.6), (x, roof + 0.2, z1 - 8.0), 0.6, t["metal2"], material="metal")
    for a, c in ((132.0, 141.0), (163.0, 172.0)):
        for x in (a - 0.6, c + 0.6):
            hbox(h, x - 0.6, x + 0.6, 0.0, 8.6, z1, z1 + 0.6, t["stone"])
        hbox(h, a, c, 7.8, 8.6, z1, z1 + 0.6, t["stone"])
        hbox(h, a, c, 0.0, 0.6, z1, z1 + 2.0, t["stone"], studs=True)
    for i, x in enumerate((125.6, 146.0, 158.0, 178.4)):
        hpanel(h, x, 5.6, z1, 5.0, 7.0, "z+", CREAM, decal="hourglass_film_%d" % (i % 2), d=0.14)
    # pilasters up the sides and the back, so that they are not blank; blinds
    # over the exits; sand up against it
    for x, s in ((x0, -1), (x1, 1)):
        for z in (-70.0, -84.0, -98.0, -110.0, -128.0):
            hbox(h, *zz(1, x, x + s * 0.8), 0.0, roof, z - 1.2, z + 1.2, t["pop2"])
        hbox(h, *zz(1, x, x + s * 0.5), 12.6, 13.4, z0, z1, t["ivory"])
        hbox(h, *zz(1, x, x + s * 2.4), 9.0, 9.6, -125.0, -114.0, t["cloth"])
    for x in (130.0, 141.0, 152.0, 163.0, 174.0):
        hbox(h, x - 1.2, x + 1.2, 0.0, roof, z0 - 0.8, z0, t["pop2"])
    drift(h, 122.0, 146.0, -146.0, z0, 6.4, 4, ragged=8.0, seed=31)


def _ship(b: kit.RelayArea, h: Half) -> None:
    """The Procrastination, which sails tomorrow: up to her knees in a dune,
    a hole in her side to get into the hold by, and washing on her yards."""
    t = tone(h)
    x0, x1, z0, z1 = SHIP
    zc = (z0 + z1) / 2.0
    wood, dark, light = "#a06a3e", "#6e4426", "#c89058"
    if h.sx > 0:
        wood, dark, light = "#6f7fae", "#4a5684", "#9cb0dc"
    deck = 10.6
    # the hull: a floor in the sand, two sides with a way in through each, bow and stern in steps
    slab(b, h.r(x0 + 6.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), 0.6, 0.6, dark, studs=True)
    lo, hi = h.xs(x0 + 6.0, x1)
    for zw, holes in ((z1 - 1.0, [(224.0, 234.0)]), (z0 + 1.0, [(240.0, 250.0)])):
        cut = [tuple(sorted((h.x(a), h.x(c)))) + (-1.0, 8.8) for a, c in holes]
        holed_wall(b, "x", zw, 2.0, lo, hi, 0.0, deck - 1.4, wood, holes=cut)
        holed_wall(b, "x", zw, 2.0, lo, hi, deck - 1.4, deck, dark)
    hbox(h, x1 - 2.0, x1, 0.0, deck + 4.8, z0 + 2.0, z1 - 2.0, wood)
    for k, (a, c, inset) in enumerate(((x0 + 3.0, x0 + 6.0, 3.4), (x0 + 0.2, x0 + 3.0, 6.2), (x0 - 2.4, x0 + 0.2, 8.8))):
        hbox(h, a, c, 0.0, deck + 1.2 * k, z0 + inset, z1 - inset, wood if k % 2 else dark)
        hbox(h, a - 0.3, c, deck + 1.2 * k, deck + 1.2 * k + 0.7, z0 + inset - 0.4, z1 - inset + 0.4, light, studs=True)
    # planking lines, a stripe of paint, gun ports nobody opened
    for zw, s in ((z0, -1), (z1, 1)):
        hbox(h, x0 + 6.0, x1, 4.0, 4.5, *zz(1, zw, zw + s * 0.4), dark)
        for x in range(214, 266, 8):
            if (s > 0 and 221 < x < 237) or (s < 0 and 237 < x < 253):
                continue
            hpanel(h, float(x), 7.0, zw, 2.6, 2.2, "z+" if s > 0 else "z-", INK, d=0.12)
            hbox(h, x - 1.5, x + 1.5, 8.2, 8.6, *zz(1, zw, zw + s * 0.7), t["cloth"])
    # the deck, round the hatch; the hatch's ladder
    hatch = (236.0, 252.0, zc - 3.0, zc + 3.0)
    for r in carve((x0 + 6.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), [hatch]):
        hbox(h, r[0], r[1], deck - 1.4, deck, r[2], r[3], light, studs=True)
    h.flight_x(hatch[0], hatch[1], hatch[2], hatch[3], deck, 0.6, wood, fill=0.6, lights=t["glow"])
    for z in (hatch[2] - 0.5, hatch[3]):
        hbox(h, hatch[0], hatch[1], deck, deck + 1.4, z, z + 0.5, dark)
    hbox(h, hatch[1], hatch[1] + 0.5, deck, deck + 1.4, hatch[2] - 0.5, hatch[3] + 0.5, dark)
    # bulwarks, open where the plank comes aboard
    for zw, gap in ((z1, (212.0, 218.0)), (z0, (256.0, 262.0))):
        s = 1 if zw == z1 else -1
        for a, c in ((x0 + 6.0, gap[0]), (gap[1], x1)):
            hbox(h, a, c, deck, deck + 2.4, *zz(1, zw, zw - s * 0.9), wood)
            hbox(h, a, c, deck + 2.4, deck + 2.9, *zz(1, zw + s * 0.2, zw - s * 1.1), light)
    # the quarterdeck, its stair, the wheel, the stern lantern; the cabin under it
    q = deck + 4.8
    hbox(h, 258.0, x1 - 2.0, deck, q, z0 + 2.0, z1 - 2.0, wood)
    hbox(h, 257.4, x1 + 0.6, q, q + 0.6, z0 - 0.4, z1 + 0.4, light, studs=True)
    h.flight_x(250.0, 257.4, z1 - 5.6, z1 - 1.0, deck, q + 0.6, wood, fill=deck, rise=1.4)
    for zw, s in ((z0 - 0.4, 1), (z1 + 0.4, -1)):
        hbox(h, 257.4, x1 + 0.6, q + 0.6, q + 2.8, *zz(1, zw, zw + s * 0.7), wood)
    hbox(h, x1 - 0.1, x1 + 0.6, q + 0.6, q + 2.8, z0 + 0.3, z1 - 0.3, wood)
    hpanel(h, 258.0, deck + 2.4, zc - 3.0, 4.0, 4.6, "x-", dark, decal="hourglass_door", d=0.14)
    b.rig("hourglass_wheel", h.x(261.0), q + 0.6, zc, yaw=yaw_of(h, "x-"), seed=h.sx, c=light, d=dark)
    b.rig("hourglass_lantern", h.x(x1 + 0.2), q + 2.8, zc, c=t["glow"])
    hsign(h, x1, q - 1.8, zc, 17.0, 2.4, "x+", "PROCRASTINATION", *PLATE)
    # masts, yards, a crow's nest; sails and washing are the script's
    for x, hgt in ((222.0, 46.0), (244.0, 54.0)):
        z = zc - (5.6 if x == 244.0 else 0.0)
        h.cyl(x, deck + (hgt - deck) / 2.0, z, 1.8, hgt - deck, 1.8, dark)
        for yy, w in ((deck + 14.0, 21.0), (deck + 25.0, 15.0)):
            hbox(h, x - 0.5, x + 0.5, yy, yy + 0.9, z - w / 2.0, z + w / 2.0, dark, collide=False)
        b.rig("hourglass_sail", h.x(x), deck + 14.0, z, yaw=yaw_of(h, "x-"), w=19.0, top=11.0, seed=x + h.sx, c="#f4ecd8",
              n=1 if x == 222.0 else 2)
    hbox(h, 219.6, 224.4, 38.0, 38.8, zc - 2.4, zc + 2.4, light, collide=False)
    b.rig("hourglass_pennant", h.x(244.0), 54.0, zc - 5.6, c=h.colour, seed=h.sx)
    # the hold: barrels of tomorrow, lamps
    for x, z in ((214.0, z0 + 5.0), (218.4, z0 + 4.6), (216.2, z0 + 8.6), (258.0, z1 - 5.0), (262.0, z1 - 5.4)):
        h.cyl(x, 0.6 + 1.9, z, 3.6, 3.8, 3.6, wood)
        h.cyl(x, 0.6 + 1.9, z, 3.75, 0.6, 3.75, t["metal2"], collide=False, material="metal")
    hbox(h, 211.0, 215.6, 0.6, 4.4, z1 - 7.0, z1 - 3.0, light, studs=True)
    hbox(h, 260.0, 264.6, 0.6, 5.0, z0 + 3.0, z0 + 7.6, light, studs=True)
    for x in (220.0, 232.0, 256.0):
        strip_light(b, h.x(x), zc, deck - 1.4, 8.0, "z", t["glow"])
    # the plank up from the sand, the dune she is in
    h.flight_z(z1 + 14.0, z1, 212.0, 218.0, 0.0, deck, wood, fill=0.0, rise=1.8)
    dune(h, 206.0, zc, 17.0, 17.0, 4, band=3.0, keep=((x0 + 2.8, x1, z0, z1), (0.0, 188.0, -400.0, 0.0), (211.5, 218.5, z1, z1 + 15.0)))
    dune(h, 262.0, z0 - 2.0, 18.0, 11.0, 4, rise=1.5, band=3.0, keep=((x0, x1 + 0.6, z0 - 0.4, z1), (0.0, 251.0, -400.0, 0.0)))
    post_board(h, 226.0, z1 + 9.0, 0.0, 5.4, 10.0, 2.2, "z+", "SAILS TOMORROW", *BOARD)


# =================================================================== the far sand
def _carousel(b: kit.RelayArea, h: Half) -> None:
    """The carousel that stopped: it only goes round when the glass does."""
    t = tone(h)
    cx, cz, r = CAROUSEL
    for k, (rr, y, c) in enumerate(((r + 3.0, 0.8, t["stone2"]), (r + 1.4, 1.6, t["stone"]), (r, 2.6, t["cloth2"]))):
        for p in kit.ellipse_rects(cx, cz, rr, rr, 3.0):
            hbox(h, p[0], p[1], 0.0 if k == 0 else (0.8, 1.6)[k - 1], y, p[2], p[3], c, studs=True)
    hbox(h, cx - 2.6, cx + 2.6, 2.6, 12.0, cz - 2.6, cz + 2.6, t["cloth"])
    for f in ("x-", "x+", "z-", "z+"):
        ox, oz = OUT[f]
        hpanel(h, cx + ox * 2.6, 7.2, cz + oz * 2.6, 4.4, 7.4, f, IVORY, decal="hourglass_fair", d=0.12)
    b.rig("hourglass_carousel", h.x(cx), 2.6, cz, r=r, seed=h.sx, c=t["cloth"], d=t["cloth2"], e=t["metal"])
    # its pay box, its board
    hbox(h, cx - 21.0, cx - 17.6, 0.0, 6.4, cz + 9.0, cz + 12.4, t["cloth"])
    hbox(h, cx - 21.6, cx - 17.0, 6.4, 7.2, cz + 8.4, cz + 13.0, t["cloth2"], studs=True)
    hpanel(h, cx - 19.3, 4.4, cz + 9.0, 2.4, 2.2, "z-", "#fff0c4", decal="hourglass_ticket", material="neon", d=0.12)
    post_board(h, cx - 14.0, cz - 17.4, 0.0, 5.0, 9.0, 2.2, "z-", "ONE MORE GO", *BOARD)


def _sock(h: Half, x, y, z, s, c, d, lie) -> None:
    """An odd sock, as big as a cow, knocked together out of blocks: a leg,
    a heel, a foot, stripes.  ``lie`` is which way the leg points."""
    dx, dz = {"x+": (1, 0), "x-": (-1, 0), "z+": (0, 1), "z-": (0, -1)}[lie]
    ux, uz = -dz, dx                                    # the way the toe points

    def part(a0, a1, u0, u1, y0, y1, col, **kw):
        xs = [x + dx * a * s + ux * u * s for a in (a0, a1) for u in (u0, u1)]
        zs = [z + dz * a * s + uz * u * s for a in (a0, a1) for u in (u0, u1)]
        hbox(h, min(xs), max(xs), y + y0 * s, y + y1 * s, min(zs), max(zs), col, **kw)
    part(-1.6, 7.0, -1.6, 1.6, 0.0, 2.6, c, studs=True)                    # the leg
    part(-4.0, -1.6, -1.6, 1.6, 0.0, 2.5, d, studs=True)                   # the heel
    part(-4.0, -0.8, 1.6, 5.2, 0.0, 2.4, c, studs=True)                    # the foot
    part(-3.9, -0.9, 5.2, 6.8, 0.0, 2.1, d, studs=True)                    # the toe
    part(7.0, 8.2, -1.9, 1.9, -0.0, 2.9, d, studs=True)                    # the cuff
    for a in (0.4, 2.6, 4.8):
        part(a, a + 1.0, -1.66, 1.66, 0.02, 2.66, d, collide=False)


def _socks(b: kit.RelayArea, h: Half) -> None:
    """Sock Mountain, where the other one always was."""
    t = tone(h)
    cx, cz = SOCKS
    top = dune(h, cx, cz, 25.0, 21.0, 4, band=3.0, top=0.5, keep=((0.0, 197.0, 128.0, 152.0),))
    rng = random.Random(9)
    cols = list(LOST)
    heap = [(-12.9, -8.0, 0, 1.0, "x+"), (4.0, -13.0, 0, 1.0, "x-"), (15.1, -4.0, 0, 1.0, "z+"), (-14.9, 7.0, 0, 1.0, "z-"),
            (-3.0, 12.0, 0, 1.0, "x+"), (11.0, 10.0, 0, 1.0, "x-"),
            (-5.0, -3.6, 1, 1.0, "x+"), (4.6, 4.0, 1, 1.0, "x-"), (-7.0, 6.0, 1, 0.9, "x+"), (6.0, -5.0, 1, 0.9, "z+")]
    for i, (dx, dz, lvl, s, lie) in enumerate(heap):
        c, d = rng.sample(cols, 2)
        y = top - 1.6 + 2.6 * lvl if lvl else _dune_top(dz, dx, 25.0, 21.0, 4, 3.0, top=0.5) - 0.4
        y += 0.07 * i
        _sock(h, cx + dx, y, cz + dz, s, c, d, lie)
    # the one that everybody is looking for, at the top, under glass
    hbox(h, cx - 2.4, cx + 2.4, top - 1.0, top + 6.8, cz - 2.0, cz + 2.0, WALNUT_DARK, studs=True)
    hbox(h, cx - 1.9, cx + 1.9, top + 6.8, top + 7.4, cz - 1.6, cz + 1.6, t["velvet2"])
    b.rig("hourglass_missing", h.x(cx), top + 7.4, cz, seed=h.sx)
    hsign(h, cx, top + 5.4, cz - 2.0, 4.6, 1.6, "z-", "FOUND: ONE (1) SOCK", *CARD)
    # a line of them, pegged out, still not dry
    for x in (cx - 24.0, cx - 4.0):
        h.box(x, 6.0, cz - 27.0, 0.9, 12.0, 0.9, WALNUT_DARK)
    b.rig("hourglass_washing", h.x(cx - 24.0), 11.4, cz - 27.0, q=[h.x(cx - 4.0), 11.4, cz - 27.0], seed=h.sx)
    post_board(h, cx - 26.0, cz - 16.0, 0.0, 4.6, 9.4, 2.2, "z-", "ODD SOCKS (ALL OF THEM)", *BOARD)


def _oasis(b: kit.RelayArea, h: Half) -> None:
    """A pool where the tide that waited is, and round it date palms, with
    dates on: the thirtieth of February, the twelfth of never."""
    t = tone(h)
    x0, x1, z0, z1 = OASIS
    slab(b, h.r(x0, x1, z0, z1), -1.5, 1.6, t["s0"], studs=True)
    slab(b, h.r(x0, x1, z0, z1), -3.1, 2.9, t["soil"])
    lo = h.r(x0, x1, z0, z1)
    kit.water_sheet(b, lo, -0.45, "#3ac0d8" if h.sx < 0 else "#4a8ae8", 0.62)
    # its banks: green, a step up, broken where people come down to it
    green = "#6cae4c" if h.sx < 0 else "#5a9a8a"
    for a, c, za, zb, hgt in ((x0 - 4.0, x0, z0 - 4.0, z1 + 4.0, 0.9), (x1, x1 + 4.0, z0 - 4.0, z1 + 4.0, 0.9),
                              (x0, x0 + 9.0, z0 - 4.0, z0, 0.9), (x1 - 9.0, x1, z0 - 4.0, z0, 0.9),
                              (x0, x1, z1, z1 + 4.0, 0.9)):
        hbox(h, a, c, 0.0, hgt, za, zb, green, studs=True)
    hbox(h, x0 + 9.0, x1 - 9.0, -1.5, -0.8, z0, z0 + 3.0, t["stone"], studs=True)
    for i, (x, z, hgt) in enumerate(((x0 - 2.0, z0 - 1.0, 13.0), (x1 + 2.0, z0 + 3.0, 15.0), (x1 + 1.6, z1 + 1.6, 11.6),
                                     (x0 - 1.6, z1 + 1.0, 14.4), (x0 + 12.0, z1 + 2.2, 12.6))):
        y = 0.9
        for k in range(4):
            h.box(x, y + hgt * (k + 0.5) / 4.0, z, 1.7 - 0.2 * k, hgt / 4.0, 1.7 - 0.2 * k, ("#8a6238", "#9c7244")[k % 2])
        b.rig("hourglass_datepalm", h.x(x), y + hgt, z, seed=i * 1.7 + h.sx, c=LEAF if h.sx < 0 else "#4a9a8a",
              d=LEAF_DARK if h.sx < 0 else "#2f6f7a")
    for x, z, w in ((x0 + 3.0, z0 + 6.0, 3.0), (x1 - 4.0, z1 - 4.0, 3.6), (x0 + 6.0, z1 - 3.0, 2.4)):
        hbox(h, x - w / 2.0, x + w / 2.0, -1.5, 0.5, z - w / 2.4, z + w / 2.4, t["rock2"], studs=True)
    b.rig("hourglass_tide", h.x((x0 + x1) / 2.0), -0.45, (z0 + z1) / 2.0, w=x1 - x0, d=z1 - z0, seed=h.sx)
    post_board(h, x0 + 5.0, z0 - 6.4, 0.0, 4.6, 8.0, 2.0, "z-", "DATES - DO NOT PICK", *BOARD)
    post_board(h, x1 - 3.0, z0 - 6.4, 0.0, 4.6, 8.0, 2.0, "z-", "THE TIDE (WAITING)", *BOARD)


def _back_yard(b: kit.RelayArea, h: Half) -> None:
    """Behind the tower, in the last curve of the glass: a sundial, and it is
    right; a statue of somebody who will be famous; low walls to be behind."""
    t = tone(h)
    # the sundial
    sx, sz = 286.0, 34.0
    for rr, y0, y1, c in ((6.6, 0.0, 0.9, t["stone2"]), (5.0, 0.9, 1.8, t["stone"])):
        for p in kit.ellipse_rects(sx, sz, rr, rr, 2.0):
            hbox(h, p[0], p[1], y0, y1, p[2], p[3], c, studs=True)
    hbox(h, sx - 1.4, sx + 1.4, 1.8, 4.6, sz - 1.4, sz + 1.4, t["stone"])
    h.cyl(sx, 4.9, sz, 6.4, 0.6, 6.4, t["stone2"])
    b.rig("hourglass_sundial", h.x(sx), 5.2, sz, r=3.0, c=t["metal"], d=t["ivory"])
    post_board(h, sx - 8.0, sz + 8.0, 0.0, 4.2, 6.4, 1.8, "z-", "THIS ONE IS RIGHT", *BOARD)
    # the statue's plinth and feet; the rest of them is coming
    hbox(h, 280.0, 288.0, 0.0, 1.0, 62.0, 70.0, t["stone2"], studs=True)
    hbox(h, 281.4, 286.6, 1.0, 5.4, 63.4, 68.6, t["stone"])
    hpanel(h, 284.0, 3.4, 63.4, 4.6, 2.6, "z-", t["metal2"], d=0.12,
           decal=sign("TO SOMEBODY, SOME DAY", *BRASSY, 4.6, 2.6))
    for x in (282.9, 285.1):
        hbox(h, x - 0.8, x + 0.8, 5.4, 6.4, 64.6, 67.6, t["stone2"])
    # broken walls either side of the back door
    for za, zb in ((12.0, 22.0), (-34.0, -26.0), (46.0, 56.0), (-70.0, -58.0)):
        hbox(h, 283.0, 285.0, 0.0, 3.0, za, zb, t["stone2"], studs=True)
        hbox(h, 283.0, 285.0, 3.0, 4.4, za + 3.0, zb - 2.6, t["stone"], studs=True)
    dune(h, 284.0, 92.0, 13.0, 14.0, 3, band=2.0)
    dune(h, 286.0, -88.0, 11.0, 15.0, 4, rise=1.5, band=2.0, keep=((0.0, 268.6, -400.0, 0.0),))
    lamp(h, 280.0, 9.0, 0.0, 11.0)
    lamp(h, 280.0, -24.0, 0.0, 11.0)


def _roofs(b: kit.RelayArea, h: Half) -> None:
    """The far dunes on the picture house's side, and a street that the sand
    has got to the top of: ridge tiles, chimneys, one attic still lit."""
    t = tone(h)
    for i, (cx, cz, w, d, up, along) in enumerate(((178.0, -158.0, 17.0, 13.0, 1.4, "x"), (205.0, -164.0, 13.0, 17.0, 0.2, "z"),
                                                   (232.0, -152.0, 17.0, 12.0, 0.8, "x"))):
        roof = (t["roof"], t["wall3"], t["roof"])[i]
        r = h.r(cx - w / 2.0, cx + w / 2.0, cz - d / 2.0, cz + d / 2.0)
        if up > 0.3:
            slab(b, r, up, up, t["wall4"])
        kit.gable(b, r, up, roof, along, tiers=4, rise=1.5, overhang=0.8)
        # a chimney at one end, and the lit window of the attic
        x, z = (cx + w * 0.32, cz + 2.0) if along == "x" else (cx + 2.0, cz + d * 0.30)
        hbox(h, x - 1.3, x + 1.3, 0.1, up + 9.4, z - 1.3, z + 1.3, t["wall3"])
        hbox(h, x - 1.7, x + 1.7, up + 9.4, up + 10.2, z - 1.7, z + 1.7, t["stone"])
        b.rig("hourglass_steam", h.x(x), up + 10.2, z, c="#d8d0c8", s=0.6)
        dx, dz = (cx - w * 0.16, cz + d / 2.0 - 1.4) if along == "x" else (cx - w / 2.0 + 1.4, cz - 2.0)
        if along == "x":
            hbox(h, dx - 1.9, dx + 1.9, up, up + 4.4, dz - 2.2, dz + 1.4, t["wall4"])
            hbox(h, dx - 2.3, dx + 2.3, up + 4.4, up + 5.0, dz - 2.4, dz + 1.9, roof, studs=True)
            hpanel(h, dx, up + 2.4, dz + 1.4, 2.4, 2.6, "z+", "#fff0c4", decal="hourglass_panes", material="neon", d=0.12)
    dune(h, 152.0, -166.0, 21.0, 22.0, 5, band=3.0, lee=0.75, keep=((0.0, 400.0, -148.0, 0.0),))
    dune(h, 254.0, -152.0, 13.0, 16.0, 4, rise=1.5, band=2.0, keep=((222.0, 241.6, -160.0, -140.0),))
    ripples(h, 204.0, -142.0, 5, 34.0, seed=3)
    # a street lamp up to its neck, and the top of the sign
    h.box(192.0, 1.7, -147.0, 0.8, 3.4, 0.8, IRON)
    hbox(h, 191.0, 193.0, 3.4, 5.6, -148.0, -146.0, t["glow"], material="neon")
    post_board(h, 220.0, -142.0, 0.0, 1.2, 9.0, 1.8, "z+", "LAST YEAR'S ROW", *PLATE)
    # on the station's side: a crescent dune under the footbridge's end, ripples
    dune(h, 126.0, 146.0, 15.0, 18.0, 5, band=3.0, lee=0.7, keep=((0.0, 114.0, 100.0, 400.0), (0.0, 400.0, 0.0, 130.0)))
    ripples(h, 176.0, 122.0, 3, 30.0, seed=4)
    ripples(h, 250.0, 134.0, 5, 34.0, seed=5)
    ripples(h, 232.0, -84.0, 4, 18.0, seed=6)
    ripples(h, 226.0, 50.0, 4, 16.0, seed=7)
    dune(h, 266.0, 130.0, 11.0, 16.0, 4, rise=1.6, band=2.0, lee=0.5)
    dune(h, 212.0, 50.0, 12.0, 8.0, 3, rise=1.5, band=2.0)
    dune(h, 262.0, 66.0, 10.0, 8.0, 3, rise=1.6, band=2.0)
    dune(h, 216.0, -80.0, 9.0, 7.0, 3, rise=1.5, band=2.0)


def _odds_and_ends(b: kit.RelayArea, h: Half) -> None:
    """What else has turned up in the sand: the last bus, a piano that is
    still sustaining, the far end of a long weekend, a fallen arch."""
    t = tone(h)
    # the last bus: on two decks, in to the axles, and everybody missed it
    x0, x1, z0, z1 = 200.0, 221.0, 66.0, 73.6
    c, dark = "#d83a2a", "#2c2c34"
    hbox(h, x0, x1, 0.2, 5.0, z0, z1, c)
    hbox(h, x0, x1, 5.0, 7.0, z0 + 0.3, z1 - 0.3, dark)
    hbox(h, x0, x1, 7.0, 8.4, z0, z1, c)
    hbox(h, x0, x1, 8.4, 11.0, z0 + 0.3, z1 - 0.3, dark)
    hbox(h, x0, x1, 11.0, 12.0, z0, z1, c, studs=True)
    for x in range(int(x0) + 3, int(x1), 4):
        for zf, f in ((z0 + 0.3, "z-"), (z1 - 0.3, "z+")):
            hpanel(h, float(x), 6.0, zf, 3.0, 1.6, f, "#ffe9b0", material="neon")
            hpanel(h, float(x), 9.7, zf, 3.0, 2.0, f, "#ffe9b0", material="neon")
    for x in (204.0, 217.0):
        for zf in (z0, z1):
            h.cyl(x, 0.9, zf, 3.6, 0.7, 3.6, dark, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    hsign(h, x0, 9.8, (z0 + z1) / 2.0, 6.0, 1.7, "x-", "LAST BUS", *PLATE)
    hsign(h, 210.5, 7.7, z0, 15.0, 1.1, "z-", "YOU HAVE JUST MISSED IT", *CARD)
    hsign(h, 210.5, 7.7, z1, 15.0, 1.1, "z+", "YOU HAVE JUST MISSED IT", *CARD)
    drift(h, 205.0, 219.0, 61.0, z0, 3.2, 2, ragged=5.0, seed=41)
    b.rig("hourglass_busstop", h.x(197.0), 0.0, 64.0, seed=h.sx)
    # the piano: its lid up, the last chord still going
    hbox(h, 226.0, 234.0, 1.8, 3.6, -72.0, -66.6, "#241e2c", studs=True)
    hbox(h, 226.0, 234.0, 1.2, 2.2, -66.6, -65.0, "#241e2c")
    hbox(h, 226.4, 233.6, 2.2, 2.4, -66.5, -65.2, IVORY)
    for x, z in ((226.6, -71.4), (233.4, -71.4), (226.6, -65.6), (233.4, -65.6)):
        hbox(h, x - 0.4, x + 0.4, 0.0, 1.8 if z < -70 else 1.2, z - 0.4, z + 0.4, "#241e2c")
    hbox(h, 228.4, 231.6, 0.0, 1.7, -62.8, -61.2, t["cloth"], studs=True)
    b.rig("hourglass_piano", h.x(230.0), 3.6, -69.3, seed=h.sx, keys_p=[h.x(230.0), 2.44, -65.9])
    # a fallen arch of the aqueduct's, along Station Road
    for x, z, w, d, hgt in ((166.0, 54.6, 5.0, 4.0, 3.6), (172.4, 52.0, 4.0, 3.6, 2.8), (186.0, 47.0, 5.4, 4.0, 4.4),
                            (192.6, 51.6, 4.0, 4.6, 3.0), (184.6, 56.4, 3.4, 3.4, 2.2)):
        hbox(h, x - w / 2.0, x + w / 2.0, 0.0, hgt, z - d / 2.0, z + d / 2.0, t["stone"], studs=True)
        hbox(h, x - w / 2.0 + 0.5, x + w / 2.0 - 0.5, hgt, hgt + 0.8, z - d / 2.0 + 0.5, z + d / 2.0 - 0.8, t["stone2"],
             studs=True)
    # the long weekend: a tent, two deck chairs, a fire that does not go out
    for k in range(5):
        hbox(h, 254.4 + k * 1.1, 266.4 - k * 1.1, 1.4 * k, 1.4 * (k + 1), 40.0, 50.0, t["pop"] if k % 2 else CREAM)
    hpanel(h, 260.4, 2.4, 40.0, 4.0, 4.8, "z-", "#33263a")
    for x in (253.6, 266.6):
        hbox(h, x - 1.2, x + 1.2, 0.0, 1.3, 33.0, 36.4, t["cloth2"], studs=True)
        hbox(h, x - 1.2, x + 1.2, 1.3, 3.8, 35.6, 36.4, t["cloth2"])
    b.rig("hourglass_campfire", h.x(260.2), 0.0, 34.6, seed=h.sx)
    post_board(h, 271.4, 42.0, 0.0, 4.4, 8.0, 2.0, "z-", "THE LONG WEEKEND", *BOARD)
    # a grandfather clock up to its chin, and one laid out on the sand
    hbox(h, 202.0, 205.6, 0.0, 6.6, -98.6, -95.6, WALNUT)
    hbox(h, 201.4, 206.2, 6.6, 10.6, -99.2, -95.0, WALNUT_LIGHT)
    hbox(h, 202.4, 205.2, 10.6, 11.6, -98.4, -95.8, WALNUT)
    b.rig("hourglass_dial", h.x(203.8), 8.6, -95.0, yaw=0.0, r=1.6, seed=3.3 + h.sx, how="any")
    hbox(h, 243.0, 256.0, 0.0, 2.4, 76.0, 79.6, WALNUT, studs=True)
    hbox(h, 256.0, 260.0, 0.0, 2.8, 75.4, 80.2, WALNUT_LIGHT, studs=True)


# ===================================================================== the rail
def _rail_x(z: float) -> float:
    """Where along x the glass is ``z`` out from the middle, towards the end."""
    lo, hi = 215.0, END_X
    if glass(hi, RAIL_Y) >= z:
        return hi
    for _ in range(30):
        mid = (lo + hi) / 2.0
        if glass(mid, RAIL_Y) > z:
            lo = mid
        else:
            hi = mid
    return lo


def _rail_edge(x: float) -> float:
    """How far out the rail's inner edge is on the length of it about ``x``."""
    return round(glass(x, RAIL_Y) - 3.6 - RAIL_W, 1)


def _rail(b: kit.RelayArea, h: Half) -> None:
    """The meridian rail: a brass walk thirty up along the inside of the
    glass.  On the picture house's side it goes all the way round from the
    neck to the tower's roof; on the station's, as far as the footbridge."""
    t = tone(h)
    y = RAIL_Y
    wide = RAIL_W
    deck, rail = t["metal2"], t["metal"]
    for sz in (-1, 1):
        # off the neck's walk and along the dial's edge
        slab(b, h.r(NECK_X, 68.0, *zz(sz, 28.0, 79.0)), y, 1.4, deck, studs=True, material="metal")
        hbox(h, 67.5, 68.0, y, y + 2.4, *zz(sz, 28.0, 69.4), rail, material="metal")
        hbox(h, NECK_X, 67.5, y, y + 2.4, *zz(sz, 28.0, 28.5), rail, material="metal")
        for z in (34.0, 52.0, 70.0):
            hrod(h, (67.0, y - 1.4, sz * z), (NECK_X, y - 9.0, sz * z), 0.9, rail, material="metal")
        end = 262.0 if sz < 0 else 154.0
        x = 68.0
        prev = None
        k = 0
        while x < end - 0.1:
            x1 = min(x + 6.0, end)
            inn = _rail_edge((x + x1) / 2.0)
            out = round(inn + wide, 1)
            slab(b, h.r(x, x1, *zz(sz, inn, out)), y, 1.4, deck, studs=True, material="metal")
            # (a gap where a stair comes up to it)
            if not (146.0 - 0.1 < x < 156.0):
                hbox(h, x, x1, y, y + 2.4, *zz(sz, inn, inn + 0.5), rail, material="metal")
                if prev is not None and abs(inn - prev) > 0.55:
                    hbox(h, x, x + 0.5, y, y + 2.4, *zz(sz, min(inn, prev) + 0.5, max(inn, prev)), rail, material="metal")
            if k % 3 == 1:
                hrod(h, (x + 3.0, y - 0.8, sz * out), (x + 3.0, y - 8.0, sz * (glass(x + 3.0, y - 8.0) - 0.6)), 0.8, rail,
                     material="metal")
                hbox(h, x + 2.6, x + 3.4, y, y + 4.6, *zz(sz, out - 0.8, out), rail, material="metal")
                h.sphere(x + 3.0, y + 5.4, sz * (out - 0.4), 1.8, 1.8, 1.8, t["glow"], collide=False, material="neon")
            prev = inn
            x = x1
            k += 1
        if sz > 0:
            # the end of it over the station: a lookout, and the stair to the footbridge
            hbox(h, end - 0.5, end, y, y + 2.4, *zz(1, prev, prev + wide), rail, material="metal")
            near = _rail_edge(149.0)
            slab(b, h.r(146.0, 152.0, 146.0, near), y, 1.4, deck, studs=True, material="metal")
            slab(b, h.r(152.0, 154.0, 146.0, prev), y, 1.4, deck, studs=True, material="metal")
            h.flight_z(122.0, 146.0, 146.0, 154.0, AQ_Y, y, t["wood"], fill=AQ_Y - 1.6, rise=1.8, lights=t["glow"])
            for x, zi in ((146.0, near), (153.5, prev)):
                hbox(h, x, x + 0.5, y, y + 2.4, 146.0, zi, rail, material="metal")
            for z in (131.0, 145.0):
                for x in (147.0, 153.0):
                    h.box(x, 8.2, z, 1.3, 16.4, 1.3, IRON)
    # round the end of the bulb, behind the tower
    z = -172.0
    prev = None
    k = 0
    while z < -45.9:
        z1 = min(z + 6.0, -45.0)
        out = round(min(_rail_x(abs(z + z1) / 2.0), END_X) - 4.0, 1)
        inn = round(out - wide, 1)
        lo = max(inn, 262.0) if prev is None else inn
        slab(b, h.r(lo, out, z, z1), y, 1.4, deck, studs=True, material="metal")
        if z1 > -166.0:
            hbox(h, inn, inn + 0.5, y, y + 2.4, max(z, -166.0), z1, rail, material="metal")
        if prev is not None and abs(inn - prev) > 0.55 and z > -166.0:
            hbox(h, min(inn, prev) + 0.5, max(inn, prev), y, y + 2.4, z, z + 0.5, rail, material="metal")
        if k % 3 == 1:
            hbox(h, out - 0.8, out, y, y + 4.6, z + 2.6, z + 3.4, rail, material="metal")
            h.sphere(out - 0.4, y + 5.4, z + 3.0, 1.8, 1.8, 1.8, t["glow"], collide=False, material="neon")
            hrod(h, (out, y - 0.8, z + 3.0), (out + 3.4, y - 7.0, z + 3.0), 0.8, rail, material="metal")
        prev = inn
        z = z1
        k += 1
    # down to the tower's roof
    h.flight_z(-45.0, -21.0, 287.0, 296.0, y, TERRACE_Y, t["metal2"], fill=TERRACE_Y - 1.4, rise=1.7, lights=t["glow"],
               material="metal")
    slab(b, h.r(TOWER[1], 296.0, -21.0, -9.0), TERRACE_Y, 1.4, deck, studs=True, material="metal")
    hbox(h, TOWER[1], 296.0, TERRACE_Y, TERRACE_Y + 2.4, -9.5, -9.0, rail, material="metal")
    hbox(h, TOWER[1], 287.0, TERRACE_Y, TERRACE_Y + 2.4, -21.0, -20.5, rail, material="metal")
    for x, z in ((288.0, -20.0), (295.0, -20.0), (288.0, -10.0), (295.0, -10.0)):
        h.box(x, (TERRACE_Y - 1.4) / 2.0, z, 1.2, TERRACE_Y - 1.4, 1.2, IRON)
    # up to it from the picture house's roof
    h.flight_z(-130.0, -154.0, 148.0, 156.0, 17.6, y, t["wood"], fill=16.2, rise=1.8, lights=t["glow"])
    for a, c, x, mid in ((148.0, 152.0, 148.0, 149.0), (152.0, 156.0, 155.5, 155.0)):
        near = _rail_edge(mid)
        slab(b, h.r(a, c, -near, -154.0), y, 1.4, deck, studs=True, material="metal")
        hbox(h, x, x + 0.5, y, y + 2.4, -near, -154.0, rail, material="metal")
    for z in (-140.0, -153.0):
        for x in (149.0, 155.0):
            h.box(x, 8.1, z, 1.3, 16.2, 1.3, IRON)


# ================================================================ out of the glass
def _ways_out(b: kit.RelayArea, h: Half) -> None:
    """The two holes in the glass: the crack on the station's side, with what
    fell out of it lying about, and the brass port on the other that the sand
    was poured in by."""
    t = tone(h)
    # the crack: shards stood in the sand, a plank down onto the velvet
    b.rig("hourglass_crack", h.x(106.0), 0.0, 120.0, sx=h.sx)
    for x, z, w, hgt, turn in ((97.0, 109.0, 5.0, 7.0, 0.5), (116.0, 128.0, 6.0, 9.0, -0.6), (95.0, 124.0, 4.0, 5.0, 1.1),
                               (118.0, 140.0, 4.6, 6.0, 0.3), (104.0, 141.0, 3.6, 4.0, -0.9)):
        h.b.add("tri", [h.x(x), (VELVET_Y if z > 122 else 0.0) + hgt * 0.42, z], [w, hgt, 1.6], "#e8fbff",
                r=[0.12, turn * h.sx, 0.1 * h.sx], collide=False, material="glass", alpha=0.45)
    post_board(h, 92.6, 104.0, 0.0, 4.6, 7.0, 2.0, "z-", "MIND THE GLASS", *BOARD)
    post_board(h, 117.6, 146.0, VELVET_Y, 4.2, 6.4, 1.8, "z+", "WAY BACK IN", *BOARD)
    # the port: a frame of brass following the glass, its cap hung open
    x = PORT[0]
    while x < PORT[1] - 0.1:
        g0, g1 = glass(x), glass(x + 4.0)
        hbox(h, x, x + 4.0, 14.0, 16.0, -max(g0, g1) - 2.6, -min(g0, g1) + 1.0, t["metal"], material="metal")
        x += 4.0
    for x, s in ((PORT[0] - 0.04, -1), (PORT[1] + 0.04, 1)):
        g = glass(x)
        hbox(h, *zz(1, x, x + s * 1.8), 0.0, 16.0, -g - 3.4, -g + 2.4, t["metal"], material="metal")
        hbox(h, *zz(1, x - s * 0.02, x + s * 2.4), 0.0, 2.0, -g - 4.0, -g + 3.0, t["metal2"], material="metal")
    g = glass(PORT[1])
    b.rig("hourglass_cap", h.x(PORT[1] + 2.0), 8.6, -g - 3.4, r=7.4, sx=h.sx, c=t["metal"], d=t["metal2"])
    hsign(h, 106.0, 15.0, -min(glass(104.0), glass(108.0)) + 1.0, 3.9, 1.6, "z+", "OUT", *BRASSY)
    post_board(h, 94.0, -104.0, 0.0, 4.4, 7.0, 1.8, "z+", "FILL HERE", *PLATE)


def _tray(b: kit.RelayArea, h: Half) -> None:
    """The watch tray, outside the waist on the station's side: the tools of
    the trade left lying on the velvet."""
    t = tone(h)
    v = VELVET_Y
    # a chest of little drawers against the rim
    hbox(h, 22.0, 50.0, v, v + 7.0, 201.0, 212.0, WALNUT, studs=True)
    hbox(h, 22.0, 41.0, v + 7.0, v + 11.0, 204.0, 212.0, WALNUT_LIGHT, studs=True)
    for i, (x, name) in enumerate(((27.0, "MAINSPRINGS"), (36.0, "COGS (TEETH)"), (45.0, "ODD SECONDS"))):
        hbox(h, x - 3.9, x + 3.9, v + 1.0, v + 6.2, 200.7, 201.0, WALNUT_LIGHT)
        hsign(h, x, v + 4.6, 200.7, 6.4, 1.4, "z-", name, *CARD, d=0.1)
        h.cyl(x, v + 2.4, 200.4, 1.4, 0.7, 1.4, BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    # a drawer left open to climb up by
    hbox(h, 50.0, 56.0, v, v + 3.4, 203.0, 211.0, WALNUT_LIGHT, studs=True)
    # a screwdriver, a cotton reel, a spring that got away, screws
    hbox(h, 18.0, 34.0, v, v + 3.2, 88.0, 91.2, t["cloth"], studs=True)
    hbox(h, 34.0, 36.0, v + 0.4, v + 2.8, 88.4, 90.8, t["metal"], material="metal")
    hbox(h, 36.0, 52.0, v + 1.0, v + 2.2, 89.0, 90.2, "#c8d0d8", material="metal")
    hbox(h, 52.0, 54.4, v + 0.9, v + 2.3, 88.4, 90.8, "#aab4c0", material="metal")
    for x, z in ((60.0, 170.0), (84.0, 178.0)):
        h.cyl(x, v + 0.5, z, 9.0, 1.0, 9.0, t["wood"])
        h.cyl(x, v + 3.4, z, 6.0, 4.8, 6.0, t["cloth"] if x < 70 else t["cloth2"])
        h.cyl(x, v + 6.3, z, 9.0, 1.0, 9.0, t["wood"])
    for x, z, s in ((45.0, 112.0, 1.0), (64.0, 128.0, 1.4), (78.0, 150.0, 1.1), (52.0, 184.0, 1.2), (100.0, 190.0, 1.5)):
        h.cyl(x, v + 0.5 * s, z, 4.4 * s, 1.0 * s, 4.4 * s, "#c8d0d8", material="metal")
        hbox(h, x - 1.9 * s, x + 1.9 * s, v + 1.0 * s, v + 1.04 * s, z - 0.35 * s, z + 0.35 * s, "#5a6470", collide=False)
    b.rig("hourglass_spring", h.x(72.0), v, 196.0, s=1.0, seed=h.sx, c=t["metal"])
    # his loupe, stood on its edge: a ring to run through
    b.rig("hourglass_loupe", h.x(62.0), v, 110.0, yaw=yaw_of(h, "x+"), seed=h.sx, c=INK)
    for z in (102.6, 117.4):
        hbox(h, 60.4, 63.6, v, v + 9.0, z - 1.2, z + 1.2, INK, alpha=0.0)
    # tweezers laid across two reels: a way up and along
    hbox(h, 60.0, 84.0, v + 6.8, v + 7.6, 172.6, 175.4, "#c8d0d8", studs=True, material="metal")


def _watch(b: kit.RelayArea) -> None:
    """The pocket watch, open on its back in the middle of the tray."""
    cx, cz, r = WATCH
    v = VELVET_Y
    for rr, y0, y1, c, m in ((r, v, v + 1.6, BRASS, "metal"), (r - 3.0, v + 1.6, v + 2.4, IVORY, "")):
        for p in kit.ellipse_rects(cx, cz, rr, rr, 4.0):
            box(b, p[0], p[1], y0, y1, p[2], p[3], c, studs=True, **({"material": m} if m else {}))
    # its winder, its bow
    box(b, -4.0, 4.0, v, v + 5.0, cz - r - 6.0, cz - r + 0.4, BRASS_DARK, studs=True, material="metal")
    box(b, -6.0, 6.0, v + 0.8, v + 4.4, cz - r - 9.0, cz - r - 6.0, BRASS, studs=True, material="metal")
    # the lid, stood open behind it (the script draws it round)
    box(b, -24.0, 24.0, v, v + 46.0, cz + r + 2.0, cz + r + 3.4, BRASS, alpha=0.0)
    b.rig("hourglass_watch", cx, v + 2.4, cz, r=r - 3.0, lid=r + 2.6)
    panel(b, 0.0, v + 24.0, cz + r + 2.0, 30.0, 7.0, "z-", BRASS_LIGHT, d=0.2,
          decal=sign("TO WHOM IT MAY CONCERN: HURRY UP", BRASS_LIGHT, "#7a4a1a", 30.0, 7.0))


def _wax(b: kit.RelayArea, h: Half) -> None:
    """The candle's edge: wax has come over the case's rim and down onto the
    velvet, tier on tier, like a hot spring's terraces; a matchbox to hide
    in, and a spent match to climb by."""
    t = tone(h)
    v = VELVET_Y
    rng = random.Random(5)
    tiers = 9
    rise = 1.95
    tones = (WAX_DARK, WAX, WAX_LIGHT)
    lobes = [rng.uniform(0.82, 1.12) for _ in range(12)]
    for k in range(tiers):
        reach = 78.0 * (1.0 - k / (tiers + 0.35)) ** 1.15
        half = 62.0 * (1.0 - k / (tiers + 3.0))
        n = int(half // 6)
        for i in range(n):
            x = i * 6.0
            u = (x + 3.0) / half
            d = reach * lobes[i] * math.sqrt(max(0.0, 1.0 - u * u * 0.86)) + (k * 7 + i * 3) % 4 * 0.7
            if d < 3.0:
                continue
            hbox(h, x, x + 6.0, v + rise * k, v + rise * (k + 1), -HALF[1], -HALF[1] + round(d, 1),
                 tones[k % 3], studs=True)
    # what the wax has run down off in strings, and the stubs of smaller
    # candles set in it, lit
    for x, z, w, base in ((6.0, -206.0, 4.0, 7), (19.0, -198.0, 3.4, 6), (31.0, -208.0, 4.4, 6), (14.0, -182.0, 3.0, 4), (44.0, -204.0, 3.6, 4)):
        y = v + rise * base
        for k, (ww, hh_) in enumerate(((w, 5.0), (w * 0.76, 4.4), (w * 0.52, 3.6))):
            hbox(h, x - ww / 2.0, x + ww / 2.0, y, y + hh_, z - ww / 2.0, z + ww / 2.0, (WAX_DARK, WAX, WAX_LIGHT)[k], studs=True)
            y += hh_
    for i, (x, z, hgt, c) in enumerate(((12.0, -150.0, 7.0, LOST[0]), (27.0, -164.0, 9.0, LOST[1]), (38.0, -176.0, 6.4, LOST[3]),
                                        (22.0, -138.0, 5.0, LOST[4]), (50.0, -190.0, 8.0, LOST[6]))):
        hbox(h, x - 1.5, x + 1.5, v, v + hgt + 8.0, z - 1.5, z + 1.5, c, studs=True)
        b.rig("hourglass_flame", h.x(x), v + hgt + 8.0, z, seed=i * 1.3 + h.sx)
    # drips that got further than the rest, and lumps
    for x, z, w, hgt in ((22.0, -124.0, 5.0, 1.2), (41.0, -131.0, 4.0, 0.9), (9.0, -118.0, 3.6, 1.0), (52.0, -146.0, 4.4, 1.3)):
        hbox(h, x - w / 2.0, x + w / 2.0, v, v + hgt, z - w * 0.7, z + w * 0.7, WAX, studs=True)
    b.rig("hourglass_wax", h.x(26.0), v + rise * tiers, -206.0, seed=h.sx, far_p=[h.x(26.0), v, -128.0], tiers=tiers, rise=rise)
    # the matchbox, its tray pushed half out: a room to run through
    x0, x1, z0, z1 = 66.0, 92.0, -174.0, -158.0
    c = t["cloth"]
    hbox(h, x0, x1, v, v + 0.8, z0, z1, "#e8d8b4", studs=True)
    for za, zb in ((z0, z0 + 1.0), (z1 - 1.0, z1)):
        hbox(h, x0, x1, v + 0.8, v + 10.0, za, zb, c)
    hbox(h, x0, x1, v + 10.0, v + 11.0, z0, z1, c, studs=True)
    for za, f in ((z0, "z-"), (z1, "z+")):
        hpanel(h, (x0 + x1) / 2.0, v + 5.6, za, 22.0, 6.4, f, "#6a4030", decal="canvas", d=0.12)
    b.rig("hourglass_matchlabel", h.x((x0 + x1) / 2.0), v + 11.0, (z0 + z1) / 2.0, w=24.0, d=14.0, c=c)
    for i in range(4):
        hbox(h, x0 + 1.5, x1 - 5.0, v + 0.8, v + 1.7, z0 + 2.0 + i * 1.3, z0 + 3.0 + i * 1.3, "#f0dca8")
        hbox(h, x1 - 5.0, x1 - 3.0, v + 0.8, v + 1.9, z0 + 1.9 + i * 1.3, z0 + 3.1 + i * 1.3, "#d8402e")
    strip_light(b, h.x((x0 + x1) / 2.0), (z0 + z1) / 2.0, v + 10.0, 16.0, "x", t["glow"])
    # spent matches, one of them propped on the wax
    hbox(h, 60.0, 88.0, v, v + 1.8, -138.0, -136.2, "#e8d0a0", studs=True)
    hbox(h, 54.0, 60.0, v, v + 2.2, -138.3, -135.9, "#2a2420", studs=True)
    hbox(h, 84.0, 86.0, v, v + 1.8, -132.0, -108.0, "#e8d0a0", studs=True)
    hbox(h, 20.0, 24.0, v, v + 2.6, -92.0, -86.0, WAX_DARK, studs=True)
    hbox(h, 36.0, 42.0, v, v + 3.4, -106.0, -100.0, WAX, studs=True)
    post_board(h, 12.0, -78.0, v, 4.4, 9.0, 2.2, "z+", "WAX: STILL WARM", *BOARD)


# ===================================================================== life
def _rigs(b: kit.RelayArea, hh: Sequence[Half]) -> None:
    """Everything else that moves (static/js/worlds/blackout_relay/hourglass.js)."""
    b.rig("hourglass_world", 0.0, 0.0, 0.0)
    b.rig("hourglass_glass", 0.0, 0.0, 0.0)
    b.rig("hourglass_river", 0.0, AXIS_Y, 0.0, tube=TUBE_R, mouth=NECK_X, reach=MOUND[0], land=MOUND[1])
    b.rig("hourglass_watcher", 0.0, 0.0, 0.0)
    b.rig("hourglass_shafts", 0.0, 0.0, 0.0)
    for h in hh:
        b.rig("hourglass_works", h.x(NECK_X), AXIS_Y, 0.0, side=h.sx, r=62.0)
        # thin streams from overhead, each building its cone and losing it
        for i, (x, z, foot) in enumerate(((206.0, 88.0, 0.0), (112.0, 62.0, 0.0), (262.0, 150.0, 0.0), (214.0, -96.0, 0.0),
                                          (128.0, -152.0, 0.0), (272.0, -60.0, 0.0))):
            b.rig("hourglass_trickle", h.x(x), 150.0, z, foot=foot, w=1.0 + 0.3 * (i % 3), seed=i * 1.7 + h.sx,
                  c=tone(h)["s4"])
        # and round the dunes
        b.rig("hourglass_devil", h.x(222.0), 0.0, 124.0, rx=26.0, rz=14.0, seed=h.sx, c=tone(h)["s3"])
        b.rig("hourglass_devil", h.x(196.0), 0.0, -148.0, rx=34.0, rz=8.0, seed=2.0 + h.sx, c=tone(h)["s3"])
        b.rig("hourglass_scorpion", h.x(228.0), 0.0, 84.0, rx=11.0, rz=4.0, seed=h.sx, c=tone(h)["metal"],
              d=tone(h)["metal2"])
        b.rig("hourglass_scorpion", h.x(172.0), 0.0, -140.0, rx=13.0, rz=2.4, seed=3.0 + h.sx, c=tone(h)["metal"],
              d=tone(h)["metal2"])
        b.rig("hourglass_drifters", h.x(170.0), 0.0, 0.0, seed=h.sx)
        b.rig("hourglass_floaters", h.x(160.0), 0.0, 0.0, seed=h.sx, y0=STREET_Y)


def _landmarks(b: kit.RelayArea) -> None:
    b.landmark(0.0, 0.0, "the Neck")
    b.landmark(0.0, 140.0, "the watch tray")
    b.landmark(0.0, -150.0, "the candle's edge")
    for sx, team, name in ((-1, "red", "the Last Minute"), (1, "blue", "the First Minute")):
        b.landmark(sx * FLAG_X, 0.0, name)
        for x, z, what in ((112.0, 0.0, "the square"), (112.0, 33.0, "Lost Property"),
                           (150.0, 0.0, "the aqueduct"), (186.0, 0.0, "Yesterday Street"),
                           (154.0, 72.0, "Evernear Junction"), (174.0, 104.0, "the 7:59"),
                           (152.0, -92.0, "the picture house"), (236.0, -112.0, "the ship"),
                           (240.0, 104.0, "the carousel"), (214.0, 160.0, "Sock Mountain"),
                           (183.0, 140.0, "the date palms"), (98.0, 84.0, "School Hill"),
                           (98.0, -84.0, "the alarm clocks"), (168.0, -51.0, "the Runaway"),
                           (107.0, 124.0, "the crack"), (107.0, -124.0, "the port"),
                           (283.0, 0.0, "the Small Hours")):
            b.landmark(sx * x, z, "%s (%s side)" % (what, team))
    b.camera(-168.0, 58.0, 84.0, -30.0, 26.0, -14.0)
    b.camera(92.0, 34.0, 60.0, 232.0, 6.0, -40.0)
    b.camera(20.0, 21.0, 28.0, -34.0, 30.0, -20.0)
    b.camera(-262.0, 40.0, -120.0, -120.0, 6.0, 20.0)
    b.camera(0.0, 74.0, 205.0, 0.0, 14.0, 20.0)
