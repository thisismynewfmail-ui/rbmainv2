"""The LZ Aurelia -- a luxury airship crossing the Alps at sunset, 1936.

The ship lies along x, the bow at +x, a long way above the clouds::

    x -150 .. -100 | -100 ....................................... 60 | 60 .. 118
      the tail       THE HULL: the passenger decks low in the middle,     the bow:
      (the fins,     the keel corridor along the bottom from end to end,  the radio
      the steering   the axial gangway through the gas cells along the    room, the
      station in     middle, two open bays where the cells stand aside    freight
      the lower fin) (THE EMPTY CELL aft, THE FORE BAY forward), and      room, the
                     the dorsal walk along the top                        mooring room

    The passenger decks (x -50 .. 28):
    A-DECK (14)  port promenade | DINING SALON + the servery | THE GRAND STAIR | cabins
                 starboard      | LOUNGE | WRITING ROOM     |   (the hall)    | cross passage
                 promenade                                                     the BRIDAL SUITE
    B-DECK (4)   GALLEY | OFFICERS' MESS | purser, linen | MAIL ROOM | CREW MESS
                 SMOKING ROOM | AIRLOCK | BAR | shower, surgery | LUGGAGE HOLD | crew stair | pantry

Below the bow hangs the control car (the bridge, the navigation room),
reached down a companionway from the keel; out on the hull's flanks four
engine cars are reached along open catwalks; the bays' girder towers climb
from the keel past the gangway to hatches in the top of the hull.  The
Bridal Suite's wardrobe has no back: a crawl through the hull comes out on
the Fore Bay's tower.

Over a rail is over the side: the rules take anybody who falls into the
clouds (``fall_y``).  The twist is the turbulence: the captain warns of
rough air, and then the ship lurches every couple of seconds -- hardest out
on the catwalks and the top of the hull (``shelter``: the cabins).
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, List, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, letters, rect, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, BLACK, C, K, R, S, WHITE, place, stamp
from ..prop_panic.furniture import COUNTER_TOP, TABLE_TOP
from ..prop_panic.rooms import DECAL_TILE, covering, interior, openings, tiled
from .common import Walls, chandelier, clear_spot, hang, rig, room, stair

HALF = (162.0, 74.0)
SKY = {"top": "#2a3470", "horizon": "#ffb27a", "sun": [-0.78, 0.17, 0.4], "clouds": 0.55,
       "tint": "#ffdcc0"}
AMBIENT = "#8a7a8e"
GROUND = "#f0d8cc"
FOG = 1100.0

# ------------------------------------------------------------------ palette
SILVER = "#c8ccd4"         # the doped fabric of the hull
SILVER_B = "#bec2cc"
BELLY = "#9aa0ac"
ALU = "#b8bcc6"            # duralumin girders
ALU_DARK = "#8a909c"
FABRIC = "#e4d4a8"         # the gas cells' goldbeater's skin
FABRIC_DARK = "#c8b480"
CREAM = "#efe6d2"
IVORY = "#f6f0e2"
WALNUT = "#6a4428"
WALNUT_LIGHT = "#8a5e3a"
NAVY = "#1e2e58"           # the Aurelia Line
LINE_RED = "#b02838"
BRASS = "#c89a3a"
CHROME = "#d8dce4"
LINO = "#5a6e72"
CARPET = "#7a2232"
CARPET_BLUE = "#2a4a7a"
IRON = "#2e3036"
LAMP = "#ffe2a8"
TILE = "#d8e8e8"
GLASS = "#9fd0e8"
CLOUD = "#f6e2d8"
CLOUD_SHADE = "#d8c0c8"
ROCK = "#6a6274"
SNOW_PINK = "#f8e4e4"

# ------------------------------------------------------------------ the hull
# the widest section, band by band from the keel up (y0, y1, half-width);
# the ends of the ship are the same section shrunk about the axis
HY = 34.0
PROFILE = [(0.0, 4.0, 14.0), (4.0, 9.5, 21.0), (9.5, 14.0, 25.5), (14.0, 19.5, 27.0),
           (19.5, 25.0, 29.0), (25.0, 30.0, 30.0), (30.0, 38.0, 30.5), (38.0, 43.0, 30.0),
           (43.0, 48.5, 29.0), (48.5, 54.0, 27.0), (54.0, 58.5, 25.5), (58.5, 64.0, 21.0),
           (64.0, 68.0, 14.0)]
MID = (-100.0, 60.0)
SEGS = [(-149.0, -147.0, 0.18), (-147.0, -144.0, 0.3), (-144.0, -140.0, 0.42), (-140.0, -135.0, 0.54),
        (-135.0, -129.0, 0.65), (-129.0, -123.0, 0.75), (-123.0, -116.0, 0.84), (-116.0, -108.0, 0.9),
        (-108.0, -100.0, 0.96), (MID[0], MID[1], 1.0), (60.0, 72.0, 0.97), (72.0, 83.0, 0.92),
        (83.0, 93.0, 0.86), (93.0, 101.0, 0.8), (101.0, 107.0, 0.68), (107.0, 112.0, 0.55),
        (112.0, 115.5, 0.4), (115.5, 117.5, 0.23)]
# the keel corridor's floor in each section (it climbs where the hull does)
KEEL = {1.0: 4.0, 0.97: 4.0, 0.96: 4.0, 0.92: 4.7, 0.86: 6.6, 0.8: 8.5, 0.9: 5.4, 0.84: 7.3}
KEEL_SPAN = (-110.0, 94.0)

# ----------------------------------------------------------------- levels
T, P = 1.2, 0.6
H = P / 2.0
BF, BC = 4.0, 13.6         # B-deck (and the keel), its ceiling
AF, AC = 14.0, 24.4        # A-deck
KH = 8.0                   # the keel corridor's height
GF, GC = 32.0, 40.0        # the axial gangway
TOP = 68.0                 # the top of the hull, amidships
SF = -5.0                  # the emergency steering station, in the lower fin
CF = -9.0                  # the control car
DOOR = 7.6

PX0, PX1 = -50.0, 28.0     # the passenger decks
PROM = 17.5                # the promenades' inner edge (|z|)
PROM_OUT = 25.5            # their windows (the upper panes lean out to 27)
BW = 14.0                  # B-deck's half-width
GRAND = (-18.0, -4.0, -4.0, 4.0)       # the grand stair: B-deck (x -18) up to A-deck (x -4)
CREW = (15.5, 21.5, 4.0, 14.0)         # the crew stair: B-deck (z 4) up to A-deck (z 14)
HALL = (-22.0, 2.0)                    # the grand stair hall (both decks)
CAB_A = (2.0, 9.5)                     # the cabins aft of the cross passage
CROSS = (9.5, 21.5)
CAB_B = (21.5, PX1)
SERVERY = (PX0, -38.0, -13.0, -5.0)
DINING_TABLES = ((-26.0, -15.0), (-26.0, -3.0), (-46.5, -15.6))
NOOK = (-46.0, -40.0)                  # the smoking room's bay window

FORE_BAY = (38.0, 60.0)
EMPTY_CELL = (-96.0, -74.0)
CELL_TOWER = -96.0                     # where the Empty Cell's tower starts (its x0)
ENG_FORE = (29.5, 36.5)                # the engine passages (x)
ENG_AFT = (-61.5, -54.5)
LOFT = (-73.0, -63.0)
HATCH_ROOM = (60.0, 82.0)              # the control car's companionway, in the keel
CAR = (56.0, 82.0, -10.0, 10.0)        # the control car (under the bow)
CAR_STAIR = (62.0, 76.0)               # car (x 62) up to the keel (x 76)
RADIO = (84.0, 92.0)
BOW_ROOM = (94.0, 100.0)
STEER = (-130.0, -118.0)               # the steering station
STEER_STAIR = (-122.0, -110.0)         # station (x -122) up to the keel (x -110)
JUNCTIONS = (-62.0, -36.0, -10.0, 16.0, 76.0)
GANG = (-104.0, 96.0)
SECRET = (28.0, 38.0, 4.6, 9.4)        # the Bridal Suite's wardrobe to the Fore Bay


def _bands(s: float) -> List[Tuple[float, float, float]]:
    return [(round(HY + (y0 - HY) * s, 3), round(HY + (y1 - HY) * s, 3), round(hw * s, 3))
            for y0, y1, hw in PROFILE]


def _seg(x: float) -> float:
    """The section's scale at ``x``."""
    for x0, x1, s in SEGS:
        if x0 - 1e-6 <= x <= x1 + 1e-6:
            return s
    return 0.0


def top_at(x: float) -> float:
    return HY + (68.0 - HY) * _seg(x)


def bottom_at(x: float) -> float:
    return HY - HY * _seg(x)


def keel_at(x: float) -> float:
    return KEEL.get(_seg(x), BF)


def _w(b: ArenaArea, x: float, y: float, z: float) -> List[float]:
    return b.at(x, y, z)


def _wbox(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y0: float, y1: float) -> List[float]:
    return [round(x0 + b.ox, 2), round(x1 + b.ox, 2), round(z0 + b.oz, 2), round(z1 + b.oz, 2),
            round(y0, 2), round(y1, 2)]


# ============================================================== the cavities
Box6 = Tuple[float, float, float, float, float, float]


def _profile(x0: float, x1: float, s: float, y_lo: float, y_hi: float, skin: float = 1.5) -> List[Box6]:
    """The inside of the hull between ``y_lo`` and ``y_hi`` (a bay where a
    gas cell stands aside): each band hollowed to its skin, but never wider
    than the band under it, so every ledge it leaves stands on hull."""
    out: List[Box6] = []
    below = None
    for y0, y1, hw in _bands(s):
        if y1 <= y_lo + 1e-6:
            below = hw
            continue
        if y0 >= y_hi - 1e-6:
            break
        w = hw - skin
        if below is not None:
            w = min(w, below)
        out.append((x0, x1, -w, w, max(y0, y_lo), min(y1, y_hi)))
        below = hw
    return out


def _windows() -> List[Box6]:
    """The promenades' windows, two rows leaning out with the hull, and the
    smoking room's bay window."""
    out: List[Box6] = []
    x = PX0 + 2.6
    while x + 4.4 <= PX1 - 1.0:
        for side in (-1.0, 1.0):
            z0, z1 = (PROM_OUT - 0.01, 27.01) if side > 0 else (-27.01, -PROM_OUT + 0.01)
            out.append((x, x + 4.4, z0, z1, AF + 1.6, AF + 5.0))
            z0, z1 = (26.99, 29.01) if side > 0 else (-29.01, -26.99)
            out.append((x, x + 4.4, z0, z1, 20.2, 23.8))
        x += 6.0
    out.append((NOOK[0] + 0.6, NOOK[1] - 0.6, 19.99, 21.01, 5.8, 9.2))
    return out


WINDOWS = _windows()


def _cavities(x0: float, x1: float, s: float) -> List[Box6]:
    """Every hollow in the hull between ``x0`` and ``x1`` (a section scaled
    ``s``): the rooms, the corridors, the bays, the wells and the windows."""
    out: List[Box6] = []
    if s >= 0.999:
        out += [
            # B-deck and A-deck (the promenades lean out with the hull)
            (PX0, PX1, -BW, BW, BF, BC),
            (PX0, PX1, -PROM_OUT, PROM_OUT, AF, 19.5),
            (PX0, PX1, -27.0, 27.0, 19.5, AC),
            (GRAND[0], GRAND[1], GRAND[2], GRAND[3], BC, AF),
            (CREW[0], CREW[1], CREW[2], CREW[3], BC, AF),
            (NOOK[0], NOOK[1], BW - 0.1, 20.0, BF + 1.0, BF + 7.0),
            # the sailmaker's loft and the spares store
            (LOFT[0], LOFT[1], -13.0, -3.6, BF, BF + KH),
            (LOFT[0], LOFT[1], 3.6, 13.0, BF, BF + KH),
            # the passages out to the engine cars (a step up from the keel)
            (ENG_FORE[0], ENG_FORE[1], -25.6, -3.0, BF + 1.0, BF + 8.5),
            (ENG_FORE[0], ENG_FORE[1], 3.0, 25.6, BF + 1.0, BF + 8.5),
            (ENG_AFT[0], ENG_AFT[1], -25.6, -3.0, BF + 1.0, BF + 8.5),
            (ENG_AFT[0], ENG_AFT[1], 3.0, 25.6, BF + 1.0, BF + 8.5),
            # the wardrobe that goes nowhere a wardrobe should
            (SECRET[0], SECRET[1], SECRET[2], SECRET[3], AF, AF + 7.4),
        ]
        out += _profile(FORE_BAY[0], FORE_BAY[1], 1.0, BF, 64.0)
        out += _profile(EMPTY_CELL[0], EMPTY_CELL[1], 1.0, BF, 64.0)
        # the hatches out of the bays' towers onto the top of the hull
        out.append((FORE_BAY[0] + 6.0, FORE_BAY[0] + 18.0, 3.4, 9.4, 64.0, TOP))
        out.append((CELL_TOWER + 6.0, CELL_TOWER + 18.0, -9.4, -3.4, 64.0, TOP))
        out += WINDOWS
    # the keel corridor, end to end (its floor climbs with the hull)
    k0, k1 = max(x0, KEEL_SPAN[0]), min(x1, KEEL_SPAN[1])
    if k1 > k0:
        kf = KEEL.get(s, BF)
        out.append((k0, k1, -3.0, 3.0, kf, kf + KH))
    # the axial gangway through the gas cells, and its junctions
    out.append((GANG[0], GANG[1], -3.0, 3.0, GF, GC))
    for r in JUNCTIONS:
        out.append((r - 3.0, r + 3.0, -7.0, 7.0, GF, GC))
    # the control car's companionway: the hatch room round its well, the well
    out.append((HATCH_ROOM[0], 72.0, -9.0, 9.0, BF, BF + KH))
    out.append((72.0, HATCH_ROOM[1], -9.0, 9.0, KEEL[0.92], KEEL[0.92] + KH))
    out.append((CAR_STAIR[0], CAR_STAIR[1], -3.0, 3.0, -1.0, BF + KH))
    out.append((CAR_STAIR[0] - 4.0, CAR_STAIR[0] - 2.0, -3.0, 3.0, -1.0, 1.0))
    out.append((CAR_STAIR[0] - 2.0, CAR_STAIR[0], -3.0, 3.0, -1.0, 2.6))
    # forward: the radio room and the freight room, the mooring room and
    # the glass panel in its floor
    out.append((RADIO[0], RADIO[1], 3.6, 12.0, KEEL[0.86], KEEL[0.86] + KH))
    out.append((RADIO[0], RADIO[1], -12.0, -3.6, KEEL[0.86], KEEL[0.86] + KH))
    for d0, d1, head, side in _keel_doors():
        if head < 8.0:
            kf = keel_at((d0 + d1) / 2.0)
            z0, z1 = (2.9, 3.7) if side > 0 else (-3.7, -2.9)
            out.append((d0, d1, z0, z1, kf, kf + head))
    out.append((BOW_ROOM[0], BOW_ROOM[1], -6.0, 6.0, KEEL[0.8], KEEL[0.8] + 8.0))
    out.append((95.0, 99.0, -2.0, 2.0, 0.0, KEEL[0.8]))
    # aft: the steering station's stair down through the bottom of the hull
    out.append((STEER_STAIR[0] - 4.0, STEER_STAIR[1], -3.0, 3.0, SF, KEEL[0.9] + KH))
    return [c for c in out if c[1] > x0 + 1e-6 and c[0] < x1 - 1e-6]


def _hull(b: ArenaArea) -> None:
    """The hull: every band of every section a solid slab, with the
    cavities carved out of it -- so the outside is the ship's stepped
    silver skin and the inside is wherever a room has been hollowed."""
    for sx0, sx1, s in SEGS:
        n = max(1, int(round((sx1 - sx0) / 16.0)))
        bands = _bands(s)
        holes = _cavities(sx0, sx1, s)
        for k in range(n):
            px0 = round(sx0 + (sx1 - sx0) * k / n, 3)
            px1 = round(sx0 + (sx1 - sx0) * (k + 1) / n, 3)
            mine = [h for h in holes if h[1] > px0 + 1e-6 and h[0] < px1 - 1e-6]
            skin = SILVER if (k + int(sx0)) % 2 == 0 else SILVER_B
            pieces: Dict[Tuple, List[List[float]]] = {}
            for bi, (y0, y1, hw) in enumerate(bands):
                colour = BELLY if bi == 0 else skin
                cuts = {y0, y1}
                for h in mine:
                    for v in (h[4], h[5]):
                        if y0 + 1e-6 < v < y1 - 1e-6:
                            cuts.add(v)
                levels = sorted(cuts)
                for ya, yb in zip(levels, levels[1:]):
                    rects = [h[:4] for h in mine if h[4] < yb - 1e-6 and h[5] > ya + 1e-6]
                    for r in carve((px0, px1, -hw, hw), rects):
                        key = (round(r[0], 3), round(r[1], 3), round(r[2], 3), round(r[3], 3), colour)
                        runs = pieces.setdefault(key, [])
                        if runs and abs(runs[-1][1] - ya) < 1e-6:
                            runs[-1][1] = yb
                        else:
                            runs.append([ya, yb])
            for (rx0, rx1, rz0, rz1, colour), runs in pieces.items():
                for ya, yb in runs:
                    b.box([(rx0 + rx1) / 2.0, (ya + yb) / 2.0, (rz0 + rz1) / 2.0],
                          [rx1 - rx0, yb - ya, rz1 - rz0], colour, studs=True)


# ===================================================== the passenger decks
def _walls() -> Walls:
    """Every partition on A-deck and B-deck (the hull is their outside)."""
    w = Walls(WALNUT_LIGHT, ALU_DARK)
    w.proud = 0.08
    da = lambda a, c: (a, c, AF, AF + DOOR, "door")              # noqa: E731
    db = lambda a, c: (a, c, BF, BF + DOOR, "door")              # noqa: E731
    # ---- A-deck: the dining salon | the lounge; the lounge | the writing
    # room; the stair hall's walls; the servery inside the dining salon
    w.add("x", 0.0, PX0, HALL[0] - H, AF, AC, CREAM, [da(-48.4, -43.0)])
    w.add("z", -34.0, H, PROM, AF, AC, CREAM, [da(7.0, 11.4)])
    w.add("z", HALL[0], -PROM, PROM, AF, AC, CREAM, [da(-12.0, -7.6), da(7.6, 12.0)])
    w.add("z", HALL[1], -PROM - P, PROM + P, AF, AC, CREAM, [(-3.0, 3.0, AF, AF + DOOR, "open")])
    for z in (SERVERY[2] - H, SERVERY[3] + H):
        w.add("x", z, PX0, SERVERY[1] - H, AF, AC, IVORY)
    w.add("z", SERVERY[1], SERVERY[2] - P, SERVERY[3] + P, AF, AC, IVORY, [da(-11.6, -6.6)])
    # ---- the cabins: either side of the corridor, an inner row (doors on
    # the corridor) and an outer row (doors on the promenade)
    for x0, x1 in (CAB_A, CAB_B):
        lo, hi = x0 + H, (x1 - H if x1 < PX1 else x1)
        for sz in (-1.0, 1.0):
            # doors as wide as the cabin allows (a body is 3.2 across)
            door = (lo + 0.6, lo + 6.0) if x1 < PX1 else (lo + 0.4, hi - 0.6)
            doors_in = [da(*door)]
            doors_out = [da(*door)]
            w.add("x", sz * (3.0 + H), lo, hi, AF, AC, IVORY, doors_in)
            w.add("x", sz * 10.6, lo, hi, AF, AC, IVORY)
            w.add("x", sz * (PROM + H), lo, hi, AF, AC, IVORY, doors_out)
    for x in (CROSS[0], CROSS[1]):
        for sz in (-1.0, 1.0):
            a, c = sorted((sz * 3.0, sz * (PROM + P)))
            w.add("z", x, a, c, AF, AC, IVORY)
    # ---- B-deck: the corridor's walls, the stair foyer's, the rooms'
    w.add("x", -(3.0 + H), PX0, HALL[0] - H, BF, BC, CREAM, [db(-46.8, -41.4), db(-31.0, -25.6)])
    w.add("x", 3.0 + H, PX0, HALL[0] - H, BF, BC, CREAM, [db(-29.4, -24.0)])
    w.add("x", -(3.0 + H), HALL[1] + H, PX1, BF, BC, CREAM, [db(5.4, 10.8), db(20.6, 26.0)])
    w.add("x", 3.0 + H, HALL[1] + H, PX1, BF, BC, CREAM,
          [db(5.4, 10.8), (CREW[0], CREW[1], BF, BC, "open"), db(22.4, 27.6)])
    w.add("x", -(9.0 + H), HALL[0] + H, HALL[1] - H, BF, BC, CREAM, [db(-20.4, -15.0), db(-7.2, -1.8)])
    w.add("x", 9.0 + H, HALL[0] + H, HALL[1] - H, BF, BC, CREAM, [db(-20.4, -15.0), db(-7.2, -1.8)])
    for x in HALL:
        w.add("z", x, -BW, -3.0, BF, BC, CREAM)
        w.add("z", x, 3.0, BW, BF, BC, CREAM)
    w.add("z", -34.0, -BW, -3.0 - P, BF, BC, CREAM, [db(-11.0, -7.0)])
    w.add("z", -10.0, -BW, -9.0 - P, BF, BC, CREAM)
    w.add("z", 14.9, -BW, -3.0 - P, BF, BC, CREAM)
    w.add("z", -36.0, 3.0 + P, BW, BF, BC, CREAM, [db(6.6, 11.4)])
    w.add("z", -32.0, 3.0 + P, BW, BF, BC, CREAM, [db(6.6, 11.4)])
    w.add("z", -12.0, 9.0 + P, BW, BF, BC, CREAM)
    w.add("z", CREW[0] - H, 3.0 + P, BW, BF, BC, CREAM)
    w.add("z", CREW[1] + H, 3.0 + P, BW, BF, BC, CREAM)
    return w


# a room's paint: (name, rect its walls' faces enclose, floor y, ceiling y,
# wall colour, floor colour, floor decal, ceiling colour, painted sides)
ROOMS = [
    # A-deck
    ("the dining salon", (PX0, HALL[0] - H, -PROM, -H), AF, AC, "#f0e2c6", CARPET, "airship_carpet",
     IVORY, ("x-", "x+", "z+")),
    ("the servery", (PX0, SERVERY[1] - H, SERVERY[2], SERVERY[3]), AF, AC, "#e4e0d4", LINO, "tiles",
     IVORY, ("x-", "x+", "z-", "z+")),
    ("the lounge", (PX0, -34.0 - H, H, PROM), AF, AC, "#e6d8bc", CARPET_BLUE, "airship_carpet",
     IVORY, ("x-", "x+", "z-")),
    ("the writing room", (-34.0 + H, HALL[0] - H, H, PROM), AF, AC, "#d8e2d0", "#3e5a3a", "felt",
     IVORY, ("x-", "x+", "z-")),
    ("the grand stair", (HALL[0] + H, HALL[1] - H, -PROM, PROM), AF, AC, CREAM, WALNUT_LIGHT,
     "airship_parquet", IVORY, ("x-", "x+")),
    # B-deck
    ("the galley", (PX0, -34.0 - H, -BW, -3.0 - P), BF, BC, "#e8ece8", "#c8d0d0", "tiles", WHITE,
     ("x-", "x+", "z-", "z+")),
    ("the officers' mess", (-34.0 + H, HALL[0] - H, -BW, -3.0 - P), BF, BC, "#d8c8a8", WALNUT,
     "planks", IVORY, ("x-", "x+", "z-", "z+")),
    ("the purser's office", (HALL[0] + H, -10.0 - H, -BW, -9.0 - P), BF, BC, "#d8d0b8", "#5a4a3a",
     "planks", IVORY, ("x-", "x+", "z-", "z+")),
    ("the linen room", (-10.0 + H, HALL[1] - H, -BW, -9.0 - P), BF, BC, "#e8e8e0", LINO, "", WHITE,
     ("x-", "x+", "z-", "z+")),
    ("the mail room", (HALL[1] + H, 14.9 - H, -BW, -3.0 - P), BF, BC, "#d8ccb0", "#6a5a44", "planks",
     IVORY, ("x-", "x+", "z-", "z+")),
    ("the crew mess", (14.9 + H, PX1, -BW, -3.0 - P), BF, BC, "#c8d0c0", LINO, "", WHITE,
     ("x-", "x+", "z-", "z+")),
    ("the smoking room", (PX0, -36.0 - H, 3.0 + P, BW), BF, BC, "#8a5a3a", "#5a2a24", "airship_carpet",
     "#d8c8a8", ("x-", "x+", "z-", "z+")),
    ("the airlock", (-36.0 + H, -32.0 - H, 3.0 + P, BW), BF, BC, "#b8bcc4", "#6a6e76", "rivets",
     "#d8dce0", ("x-", "x+", "z-", "z+")),
    ("the bar", (-32.0 + H, HALL[0] - H, 3.0 + P, BW), BF, BC, "#7a4a2e", "#3a2a24", "planks",
     "#d8c8a8", ("x-", "x+", "z-", "z+")),
    ("the shower room", (HALL[0] + H, -12.0 - H, 9.0 + P, BW), BF, BC, TILE, "#e8f0f0", "tiles", WHITE,
     ("x-", "x+", "z-", "z+")),
    ("the ship's surgery", (-12.0 + H, HALL[1] - H, 9.0 + P, BW), BF, BC, "#e8f0ec", LINO, "",
     WHITE, ("x-", "x+", "z-", "z+")),
    ("the luggage hold", (HALL[1] + H, CREW[0] - P, 3.0 + P, BW), BF, BC, "#a89878", "#6a5a44",
     "planks", "#d8d0c0", ("x-", "x+", "z-", "z+")),
    ("the steward's pantry", (CREW[1] + P, PX1, 3.0 + P, BW), BF, BC, "#e0dccc", LINO, "", WHITE,
     ("x-", "x+", "z-", "z+")),
]


def _merge_holes(*parts: Dict[str, List]) -> Dict[str, List]:
    out: Dict[str, List] = {"x-": [], "x+": [], "z-": [], "z+": []}
    for d in parts:
        for k, v in d.items():
            out.setdefault(k, []).extend(v)
    return out


def _paint(b: ArenaArea, w: Walls, inner: Tuple[float, float, float, float], y0: float, y1: float,
           colour: str, sides: Sequence[str], extra: Dict[str, List] = None, floor: str = "",
           decal: str = "", wainscot: str = "") -> None:
    """A room's paint: its walls (doors and windows left open), a dado of
    ``wainscot`` round the bottom if asked, its floor covering."""
    holes = _merge_holes(w.holes_for(inner, y0, y1), extra or {})
    interior(b, inner, y0, y1, colour, holes=holes, sides=list(sides))
    if floor and decal:
        tiled(b, inner, y0, floor, decal, DECAL_TILE.get(decal, 8.0))
    elif floor:
        covering(b, inner, y0, floor)


def _floors(b: ArenaArea, areas: Sequence[Tuple[float, float, float, float]], y: float, colour: str,
            decal: str = "") -> None:
    for a in areas:
        if decal:
            tiled(b, a, y, colour, decal, DECAL_TILE.get(decal, 8.0))
        else:
            covering(b, a, y, colour)


def _ceiling(b: ArenaArea, area: Tuple[float, float, float, float], y: float, colour: str,
             decal: str = "") -> None:
    """A coat on the underside of the deck above (the hull's own silver
    otherwise), its decal on the face you see."""
    x0, x1, z0, z1 = area
    part = b.box([(x0 + x1) / 2.0, y - 0.02, (z0 + z1) / 2.0], [x1 - x0, 0.04, z1 - z0], colour,
                 collide=False, decal=decal)
    if decal:
        part["dw"] = 1


def _rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str = WALNUT,
          height: float = 3.2, t: float = 0.6, cap: str = BRASS, screen: float = 0.0) -> None:
    """A rail along ``axis`` at ``at`` from ``lo`` to ``hi``, standing on
    ``y``: solid to the cap, a brass (or chrome) cap on top, and on A-deck
    a glass screen ``screen`` high above that (nobody stands on a rail with
    the ceiling that close over it, so nobody climbs one to drop down a
    stairwell)."""
    if hi - lo < 0.05:
        return
    if axis == "x":
        b.box([(lo + hi) / 2.0, y + height / 2.0, at], [hi - lo, height, t], colour)
        b.box([(lo + hi) / 2.0, y + height + 0.1, at], [hi - lo, 0.2, t], cap, material="metal")
        if screen:
            b.box([(lo + hi) / 2.0, y + height + 0.2 + screen / 2.0, at], [hi - lo, screen, t], GLASS,
                  material="glass", alpha=0.3)
    else:
        b.box([at, y + height / 2.0, (lo + hi) / 2.0], [t, height, hi - lo], colour)
        b.box([at, y + height + 0.1, (lo + hi) / 2.0], [t, 0.2, hi - lo], cap, material="metal")
        if screen:
            b.box([at, y + height + 0.2 + screen / 2.0, (lo + hi) / 2.0], [t, screen, hi - lo], GLASS,
                  material="glass", alpha=0.3)


def _rail_gaps(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float,
               gaps: Sequence[Tuple[float, float]], colour: str = WALNUT, cap: str = BRASS,
               height: float = 3.2, screen: float = 0.0) -> None:
    cursor = lo
    for g0, g1 in sorted(gaps):
        _rail(b, axis, at, cursor, g0, y, colour, height=height, cap=cap, screen=screen)
        cursor = g1
    _rail(b, axis, at, cursor, hi, y, colour, height=height, cap=cap, screen=screen)


def _flight_rail(b: ArenaArea, axis: str, at: float, near: float, far: float, y_near: float,
                 y_far: float, colour: str = WALNUT, cap: str = BRASS, rise: float = 2.0,
                 first: int = 0) -> None:
    """A banister up the side of a flight (kit.flight's arithmetic): a post
    on every step from step ``first``, a cap rail along them."""
    steps = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(first, steps):
        top = y_near + dy * (i + 1)
        m = near + run * (i + 0.5)
        if axis == "x":
            b.box([m, top + 1.5, at], [abs(run), 3.0, 0.4], colour)
            b.box([m, top + 3.1, at], [abs(run), 0.2, 0.6], cap, material="metal")
        else:
            b.box([at, top + 1.5, m], [0.4, 3.0, abs(run)], colour)
            b.box([at, top + 3.1, m], [0.6, 0.2, abs(run)], cap, material="metal")


def _decks(b: ArenaArea, w: Walls) -> None:
    """Paint, floors, ceilings, the stairs and the rails of both decks."""
    for name, inner, y0, y1, colour, floor, decal, ceil, sides in ROOMS:
        extra: Dict[str, List] = {}
        if name == "the dining salon":
            extra = {"x-": [(SERVERY[2] - P, SERVERY[3] + P, y0 - 1.0, y1 + 1.0)]}
        elif name == "the smoking room":
            extra = {"z+": [(NOOK[0], NOOK[1], BF + 1.0, BF + 7.0)]}
        _paint(b, w, inner, y0, y1, colour, sides, extra)
        x0, x1, z0, z1 = inner
        if name == "the grand stair":
            gx0, gx1, gz0, gz1 = GRAND
            pieces = carve(inner, [(gx0 - 0.6, gx1, gz0 - 0.6, gz1 + 0.6)])
            _floors(b, pieces, y0, floor, decal)
            _ceiling(b, inner, y1, ceil, "panels")
        elif name == "the dining salon":
            pieces = carve(inner, [(PX0, SERVERY[1] + H, SERVERY[2] - P, SERVERY[3] + P)])
            _floors(b, pieces, y0, floor, decal)
            for piece in pieces:
                _ceiling(b, piece, y1, ceil, "panels")
        else:
            _floors(b, [inner], y0, floor, decal)
            _ceiling(b, inner, y1, ceil, "panels" if y0 == AF else "")
    # ---- the B-deck corridor and the stair foyer
    for x0, x1 in ((PX0, HALL[0] - H), (HALL[1] + H, PX1)):
        inner = (x0, x1, -3.0, 3.0)
        _paint(b, w, inner, BF, BC, CREAM, ("z-", "z+"))
        _floors(b, [inner], BF, CARPET, "airship_runner")
        _ceiling(b, inner, BC, IVORY)
    foyer = (HALL[0] + H, HALL[1] - H, -9.0, 9.0)
    gap = {"x-": [(-3.0, 3.0, BF - 1.0, BC + 1.0)], "x+": [(-3.0, 3.0, BF - 1.0, BC + 1.0)]}
    _paint(b, w, foyer, BF, BC, CREAM, ("x-", "x+", "z-", "z+"), gap)
    gx0, gx1, gz0, gz1 = GRAND
    _floors(b, carve(foyer, [(gx0, gx1, gz0, gz1)]), BF, WALNUT_LIGHT, "airship_parquet")
    for piece in carve(foyer, [(gx0, gx1, gz0, gz1)]):
        _ceiling(b, piece, BC, IVORY)
    # ---- A-deck: the cabin corridor, the cross passage, the cabins
    for x0, x1 in ((CAB_A[0] + H, CAB_A[1] - H), (CAB_B[0] + H, PX1)):
        inner = (x0, x1, -3.0, 3.0)
        sides = ("z-", "z+", "x+") if x1 >= PX1 else ("z-", "z+")
        _paint(b, w, inner, AF, AC, IVORY, sides)
        _floors(b, [inner], AF, CARPET, "airship_runner")
        _ceiling(b, inner, AC, IVORY, "panels")
    cross = (CROSS[0] + H, CROSS[1] - H, -PROM, PROM)
    gap = {"x-": [(-3.0, 3.0, AF - 1.0, AC + 1.0)], "x+": [(-3.0, 3.0, AF - 1.0, AC + 1.0)]}
    _paint(b, w, cross, AF, AC, IVORY, ("x-", "x+"), gap)
    cx0, cx1, cz0, cz1 = CREW
    well = (cx0 - 0.6, cx1, cz0 - 0.6, cz1)
    _floors(b, carve(cross, [well]), AF, WALNUT_LIGHT, "airship_parquet")
    _ceiling(b, cross, AC, IVORY, "panels")
    for (x0, x1) in (CAB_A, CAB_B):
        lo, hi = x0 + H, (x1 - H if x1 < PX1 else x1)
        for sz in (-1.0, 1.0):
            for za, zb in ((3.0 + P, 10.6 - H), (10.6 + H, PROM)):
                inner = (lo, hi, min(sz * za, sz * zb), max(sz * za, sz * zb))
                sides = ("x-", "x+", "z-", "z+")
                extra = {}
                if x1 >= PX1 and sz > 0 and za < 5.0:
                    extra = {"x+": [(SECRET[2], SECRET[3], AF - 1.0, AF + 7.4)]}
                bridal = x1 >= PX1 and sz > 0 and za < 5.0
                _paint(b, w, inner, AF, AC, "#f2d8dc" if bridal else ("#e8e0cc" if za < 5.0 else "#dce4ec"),
                       sides, extra, "#8a4a5a" if bridal else ("#6a4a3a" if za < 5.0 else CARPET_BLUE),
                       "airship_carpet" if bridal else "")
                _ceiling(b, inner, AC, IVORY)
    # ---- the promenades: the deck, the leaning windows' wall, the ends
    for sz in (-1.0, 1.0):
        z0, z1 = sorted((sz * (PROM + P), sz * PROM_OUT))
        fz0, fz1 = sorted((sz * PROM, sz * PROM_OUT))
        _floors(b, [(PX0, PX1, fz0, fz1)], AF, "#b89a70", "planks")
        face = sz * PROM_OUT
        lower = [(x0, x1, AF + 1.6, AF + 5.0) for x0, x1, a, c, y0, y1 in WINDOWS
                 if AF < y0 < 16.0 and (a > 0) == (sz > 0)]
        _wall_coat(b, "x", face - sz * 0.025, PX0, PX1, AF, 19.5, IVORY, lower)
        upper = [(x0, x1, 20.2, 23.8) for x0, x1, a, c, y0, y1 in WINDOWS
                 if y0 > 19.0 and (a > 0) == (sz > 0)]
        _wall_coat(b, "x", sz * 27.0 - sz * 0.025, PX0, PX1, 19.5, AC, IVORY, upper)
        # the panes, at the outside of the skin
        for x0, x1, a, c, y0, y1 in WINDOWS:
            if (a > 0) != (sz > 0) or y0 < AF:
                continue
            outer = c if sz > 0 else a
            b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, outer - sz * 0.3], [x1 - x0, y1 - y0, 0.2], GLASS,
                  material="glass", alpha=0.3)
        # the sill between the two rows of panes, and the ceiling over the walk
        za, zb = sorted((sz * PROM_OUT, sz * 27.0))
        b.box([(PX0 + PX1) / 2.0, 19.52, (za + zb) / 2.0], [PX1 - PX0, 0.04, zb - za], WALNUT_LIGHT,
              collide=False)
        zc, zd = sorted((sz * (PROM + P), sz * 27.0))
        _ceiling(b, (PX0, PX1, zc, zd), AC, IVORY, "panels")
        for x in (PX0, PX1):
            _wall_coat(b, "z", x + (0.025 if x == PX0 else -0.025), z0, z1, AF, 19.5, IVORY, [])
            _wall_coat(b, "z", x + (0.025 if x == PX0 else -0.025), min(za, z0), max(zb, z1), 19.5, AC,
                       IVORY, [])
    # ---- the stairs: the grand stair up the middle of the hall, the crew
    # stair in the cross passage
    gx0, gx1, gz0, gz1 = GRAND
    flight(b, "x", gx0, gx1, gz0, gz1, BF, AF, WALNUT, fill=BF)
    for z in (gz0 + 0.2, gz1 - 0.2):
        _flight_rail(b, "x", z, gx0, gx1, BF, AF, WALNUT, BRASS, rise=2.0, first=1)
    _rail(b, "x", gz0 - 0.3, gx0 - 0.6, gx1, AF, screen=2.0)
    _rail(b, "x", gz1 + 0.3, gx0 - 0.6, gx1, AF, screen=2.0)
    _rail(b, "z", gx0 - 0.3, gz0, gz1, AF, screen=2.0)
    cx0, cx1, cz0, cz1 = CREW
    flight(b, "z", cz0, cz1, cx0, cx1, BF, AF, "#5a4a3a", fill=BF)
    _rail(b, "z", cx0 - 0.3, cz0 - 0.6, cz1, AF, IRON, cap=CHROME, screen=2.0)
    _rail(b, "x", cz0 - 0.3, cx0, cx1, AF, IRON, cap=CHROME, screen=2.0)
    # ---- the promenade balustrades in front of the public rooms
    for sz in (-1.0, 1.0):
        at = sz * (PROM + H)
        if sz < 0:
            _rail_gaps(b, "x", at, PX0, HALL[0], AF, [(-43.0, -37.4), (-36.6, -31.0)], screen=2.0)
        else:
            _rail_gaps(b, "x", at, PX0, -34.0 - H, AF, [(-46.0, -40.0)], screen=2.0)
            _rail_gaps(b, "x", at, -34.0 + H, HALL[0], AF, [(-30.6, -25.0)], screen=2.0)
        _rail_gaps(b, "x", at, HALL[0] + H, HALL[1] - H, AF, [(-17.0, -11.0), (-5.0, 1.0)], screen=2.0)


def _wall_coat(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y0: float, y1: float,
               colour: str, holes: Sequence[Tuple[float, float, float, float]]) -> None:
    """A coat of paint 0.05 thick centred on ``at`` (a wall face +- half a
    coat), its windows and doors left open."""
    openings(b, axis, at, 0.05, lo, hi, y0, y1, colour, list(holes), collide=False)


# ============================================ the keel, the bays, the gangway
def _post(b: ArenaArea, x: float, z: float, y0: float, y1: float, colour: str = ALU_DARK,
          w: float = 0.6) -> None:
    if y1 - y0 > 0.05:
        b.box([x, (y0 + y1) / 2.0, z], [w, y1 - y0, w], colour, material="metal")


def _floor_under(z: float) -> float:
    """The floor of a bay under a point ``z`` from its middle: the keel's,
    or the ledges the hull's bands leave up its sides."""
    z = abs(z)
    if z <= 14.0:
        return BF
    if z <= 21.0:
        return 9.5
    return AF


def _tower(b: ArenaArea, x0: float, sign: float, scaffold: bool = False) -> List[Tuple[Tuple[float, float, float],
                                                                Tuple[float, float, float]]]:
    """A girder stair tower up a bay, from the keel past the gangway to a
    hatch in the top of the hull: two lanes of flights (A next to the
    middle, B outside it), landings at either end, every step of the way
    railed.  ``x0`` is the bay's aft end, ``sign`` the side.  Returns the
    flights' ends (for the bots' stair marks)."""
    def lane(name: str) -> Tuple[float, float]:
        a, c = (3.4, 9.4) if name == "A" else (9.4, 15.4)
        return (a, c) if sign > 0 else (-c, -a)

    out = []
    # (lane, near x, far x, y near, y far)
    flights = [("A", x0 + 16.0, x0 + 6.0, BF, AF), ("B", x0 + 6.0, x0 + 16.0, AF, 24.0),
               ("A", x0 + 16.0, x0 + 8.0, 24.0, GF), ("B", x0 + 6.0, x0 + 16.0, GF, 42.0),
               ("A", x0 + 16.0, x0 + 6.0, 42.0, 52.0), ("B", x0 + 6.0, x0 + 12.0, 52.0, 58.0),
               ("A", x0 + 16.0, x0 + 6.0, 58.0, TOP)]
    for name, near, far, yn, yf in flights:
        lo, hi = lane(name)
        flight(b, "x", near, far, lo, hi, yn, yf, ALU, fill=yn)
        for z in (lo + 0.2, hi - 0.2):
            _flight_rail(b, "x", z, near, far, yn, yf, ALU_DARK, CHROME)
        d = 1.6 if far > near else -1.6
        mid = (lo + hi) / 2.0
        out.append(((near - d, yn, mid), (far + d, yf, mid)))
    # landings: (x0, x1, lanes, top)
    landings = [(x0, x0 + 6.0, "AB", AF), (x0 + 16.0, x0 + 22.0, "AB", 24.0),
                (x0, x0 + 8.0, "A", GF), (x0, x0 + 6.0, "B", GF),
                (x0 + 16.0, x0 + 22.0, "AB", 42.0), (x0, x0 + 6.0, "AB", 52.0),
                (x0 + 12.0, x0 + 22.0, "B", 58.0), (x0 + 16.0, x0 + 22.0, "A", 58.0)]
    for lx0, lx1, lanes, top in landings:
        a, c = lane("A") if lanes == "A" else lane("B") if lanes == "B" else \
            (min(lane("A")[0], lane("B")[0]), max(lane("A")[1], lane("B")[1]))
        if top == GF and lanes == "A":
            a, c = (3.0, c) if sign > 0 else (a, -3.0)       # out to the gangway's bridge
        slab(b, (lx0, lx1, a, c), top, 0.8, ALU, material="metal")
        b.box([(lx0 + lx1) / 2.0, top - 1.05, (a + c) / 2.0], [1.2, 0.5, 1.2], LAMP, material="neon",
              collide=False)
        b.box([(lx0 + lx1) / 2.0, top + 0.02, (a + c) / 2.0], [lx1 - lx0, 0.04, c - a], "#7a808a",
              collide=False, decal="rivets").update({"dw": 1})
        outer = c if sign > 0 else a
        if "B" in lanes:
            _rail(b, "x", outer - sign * 0.3, lx0, lx1, top, ALU_DARK, cap=CHROME)
        inner = a if sign > 0 else c
        if "A" in lanes and top != GF and not (scaffold and top == AF):
            _rail(b, "x", inner + sign * 0.3, lx0, lx1, top, ALU_DARK, cap=CHROME)
    # the hatch's coaming on the top of the hull
    lo, hi = lane("A")
    for z in (lo - 0.3, hi + 0.3):
        _rail(b, "x", z, x0 + 6.0, x0 + 18.0, TOP, ALU_DARK, cap=CHROME)
    _rail(b, "z", x0 + 18.3, lo - 0.6, hi + 0.6, TOP, ALU_DARK, cap=CHROME)
    return out


def _bridge(b: ArenaArea, x0: float, x1: float, gap: Tuple[float, float], sign: float) -> None:
    """The axial gangway across a bay, a railed bridge (the tower's landing
    joins it on one side)."""
    slab(b, (x0, x1, -3.0, 3.0), GF, 0.8, ALU, material="metal")
    covering(b, (x0, x1, -3.0, 3.0), GF, "#7a808a", "rivets")
    _rail(b, "x", -sign * 3.3, x0, x1, GF - 0.8, ALU_DARK, height=4.0, cap=CHROME)
    _rail_gaps(b, "x", sign * 3.3, x0, x1, GF - 0.8, [gap], ALU_DARK, cap=CHROME, height=4.0)


def _bay(b: ArenaArea, x0: float, x1: float, sign: float, aft_holes: Sequence = (),
         fore_holes: Sequence = ()) -> List:
    """A bay where a gas cell stands aside: its tower, the gangway's bridge,
    its walls of gas cell (the two cells either side, painted), the ring
    girders round them, lamps."""
    flights = _tower(b, x0, sign, scaffold=sign < 0)
    covering(b, (x0, x1, -3.0, 3.0), BF, "#8a7458", "planks")
    _bridge(b, x0, x1, (x0, x0 + 8.0), sign)
    keel = (-3.0, 3.0, BF - 1.0, BF + KH)
    gang = (-3.0, 3.0, GF - 1.0, GC)
    for x, face, extra in ((x0, 1.0, aft_holes), (x1, -1.0, fore_holes)):
        for _, _, z0, z1, y0, y1 in _profile(x0, x1, 1.0, BF, 64.0):
            holes = [h for h in [keel, gang] + list(extra) if h[3] > y0 and h[2] < y1]
            openings(b, "z", x + face * 0.025, 0.05, z0, z1, y0, y1, FABRIC, holes, collide=False)
            # the cell's seams, and the main ring's girder round its edge
            for z in (z0 + 0.3, z1 - 0.3):
                b.box([x + face * 0.09, (y0 + y1) / 2.0, z], [0.08, y1 - y0, 0.6], ALU, collide=False,
                      material="metal")
        for zs in (-1.0, 1.0):
            for k in range(1, 5):
                z = zs * k * 5.0
                ys = [(y0, y1) for _, _, za, zb, y0, y1 in _profile(x0, x1, 1.0, BF, 64.0) if abs(z) < zb - 0.8]
                for y0, y1 in ys:
                    if any(h[2] < y1 and h[3] > y0 and h[0] - 0.4 < z < h[1] + 0.4 for h in [keel, gang] + list(extra)):
                        continue
                    b.box([x + face * 0.06, (y0 + y1) / 2.0, z], [0.06, y1 - y0, 0.25], FABRIC_DARK,
                          collide=False)
    # lamps on the ring girders, down both sides
    for x in (x0 + 0.6, x1 - 0.6):
        for zs in (-1.0, 1.0):
            for y in (22.0, 46.0):
                w = [zb for _, _, za, zb, ya, yb in _profile(x0, x1, 1.0, BF, 64.0) if ya <= y < yb][0]
                b.box([x, y, zs * (w - 0.35)], [0.8, 1.2, 0.7], LAMP, material="neon", collide=False)
    return flights


def _keel(b: ArenaArea) -> None:
    """The keel corridor from the steering station's stair to the mooring
    room: its walkway, its girders, its lamps, and the rooms off it."""
    spans = []
    for sx0, sx1, s in SEGS:
        k0, k1 = max(sx0, KEEL_SPAN[0]), min(sx1, KEEL_SPAN[1])
        if k1 <= k0:
            continue
        kf = KEEL.get(s, BF)
        # skip the stretches that are something else (the decks, the bays,
        # the hatch room)
        cut = [(PX0, PX1), FORE_BAY, EMPTY_CELL, HATCH_ROOM]
        pieces = [(k0, k1)]
        for c0, c1 in cut:
            nxt = []
            for a, c in pieces:
                if c <= c0 or a >= c1:
                    nxt.append((a, c))
                    continue
                if a < c0:
                    nxt.append((a, c0))
                if c > c1:
                    nxt.append((c1, c))
            pieces = nxt
        for a, c in pieces:
            if c - a > 0.1:
                spans.append((a, c, kf))
    for a, c, kf in spans:
        holes_n = [(h[0], h[1], kf - 1.0, kf + h[2] + 1.0) for h in _keel_doors()
                   if h[3] < 0 and h[0] < c and h[1] > a]
        holes_s = [(h[0], h[1], kf - 1.0, kf + h[2] + 1.0) for h in _keel_doors()
                   if h[3] > 0 and h[0] < c and h[1] > a]
        openings(b, "x", -3.0 + 0.025, 0.05, a, c, kf, kf + KH, "#d4d0c4", holes_n, collide=False)
        openings(b, "x", 3.0 - 0.025, 0.05, a, c, kf, kf + KH, "#d4d0c4", holes_s, collide=False)
        covering(b, (a, c, -3.0, 3.0), kf, "#8a7458", "planks")
        # the keel's girders overhead, a lamp every so often
        x = math.ceil(a / 6.0) * 6.0
        while x < c - 0.5:
            if not any(h[0] - 0.6 < x < h[1] + 0.6 for h in _keel_doors()):
                for z in (-2.92, 2.92):
                    b.box([x, kf + KH / 2.0, z], [0.5, KH, 0.12], ALU_DARK, collide=False, material="metal")
            b.box([x, kf + KH - 0.15, 0.0], [0.5, 0.3, 6.0], ALU_DARK, collide=False, material="metal")
            if int(round(x / 6.0)) % 2 == 0:
                b.box([x + 1.5, kf + KH - 0.25, 0.0], [1.2, 0.5, 1.2], LAMP, material="neon", collide=False)
            x += 6.0


def _keel_doors() -> List[Tuple[float, float, float, float]]:
    """The doorways off the keel corridor: (x0, x1, head, side)."""
    out = []
    for c0, c1 in (LOFT, RADIO):
        mid = (c0 + c1) / 2.0
        for side in (-1.0, 1.0):
            out.append((mid - 2.8, mid + 2.8, 7.6, side))
    for e0, e1 in (ENG_FORE, ENG_AFT):
        for side in (-1.0, 1.0):
            out.append((e0, e1, 9.0, side))
    return out


def _keel_rooms(b: ArenaArea) -> None:
    """The sailmaker's loft, the spares store, the
    radio room, the freight room, the mooring room: their walls round the
    doorways off the keel, their paint, their floors."""
    rooms = [((LOFT[0], LOFT[1], -13.0, -3.6), BF, "#d8d0b8", "#7a6a54"),
             ((LOFT[0], LOFT[1], 3.6, 13.0), BF, "#c8c4b8", "#6a6a6a"),
             ((RADIO[0], RADIO[1], 3.6, 12.0), KEEL[0.86], "#c8d0d8", LINO),
             ((RADIO[0], RADIO[1], -12.0, -3.6), KEEL[0.86], "#b8b0a0", "#7a6a54")]
    for (x0, x1, z0, z1), y, wall, floor in rooms:
        side = "z+" if z0 < 0 else "z-"
        mid = (x0 + x1) / 2.0
        holes = {side: [(mid - 2.8, mid + 2.8, y - 1.0, y + 7.6)]}
        interior(b, (x0, x1, z0, z1), y, y + KH, wall, holes=holes)
        covering(b, (x0, x1, z0, z1), y, floor, "planks" if floor.startswith("#7") else "")
        _ceiling(b, (x0, x1, z0, z1), y + KH, "#e8e4d8")
        b.box([mid, y + KH - 0.25, (z0 + z1) / 2.0], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)
    # the engine passages: a step up off the keel, out through the hull to
    # the catwalks
    for e0, e1 in (ENG_FORE, ENG_AFT):
        for sz in (-1.0, 1.0):
            z0, z1 = sorted((sz * 3.0, sz * 21.0))
            interior(b, (e0, e1, z0, z1), BF + 1.0, BF + 8.5, "#b8bcc4", sides=("x-", "x+"))
            covering(b, (e0, e1, z0, z1), BF + 1.0, "#6a6e76", "rivets")
            b.box([(e0 + e1) / 2.0, BF + 8.25, sz * 12.0], [1.4, 0.5, 1.4], LAMP, material="neon",
                  collide=False)
            # a warning painted on the floor at the hatch
            b.box([(e0 + e1) / 2.0, BF + 1.06, sz * 19.5], [e1 - e0 - 0.4, 0.04, 2.0], "#f2b01e",
                  collide=False, decal="hazard")
    # the mooring room: its walls, the glass panel in its floor
    x0, x1 = BOW_ROOM
    y = KEEL[0.8]
    interior(b, (x0, x1, -6.0, 6.0), y, y + 8.0, "#b8bcc4", holes={"x-": [(-3.0, 3.0, y - 1.0, y + 8.0)]})
    for piece in carve((x0, x1, -6.0, 6.0), [(95.0, 99.0, -2.0, 2.0)]):
        covering(b, piece, y, "#6a6e76", "rivets")
    b.box([97.0, y - 0.3, 0.0], [4.0, 0.6, 4.0], GLASS, material="glass", alpha=0.35)
    _ceiling(b, (x0, x1, -6.0, 6.0), y + 8.0, "#d8dce0")


def _gangway(b: ArenaArea) -> None:
    """The axial gangway: a narrow walk between the gas cells, end to end,
    a junction at every main ring."""
    bays = [FORE_BAY, EMPTY_CELL]
    cuts = sorted([(GANG[0], GANG[0])] + bays + [(GANG[1], GANG[1])])
    runs = []
    for (a0, a1), (c0, c1) in zip(cuts, cuts[1:]):
        if c0 - a1 > 0.1:
            runs.append((a1, c0))
    for a, c in runs:
        holes_n = [(r - 3.0, r + 3.0, GF - 1.0, GC + 1.0) for r in JUNCTIONS if a < r < c]
        openings(b, "x", -3.0 + 0.025, 0.05, a, c, GF, GC, FABRIC, holes_n, collide=False)
        openings(b, "x", 3.0 - 0.025, 0.05, a, c, GF, GC, FABRIC, holes_n, collide=False)
        covering(b, (a, c, -3.0, 3.0), GF, "#7a808a", "rivets")
        x = math.ceil(a / 8.0) * 8.0
        while x < c - 0.5:
            if not any(abs(x - r) < 4.0 for r in JUNCTIONS):
                b.box([x, GC - 0.15, 0.0], [0.5, 0.3, 6.0], ALU_DARK, collide=False, material="metal")
                if int(round(x / 8.0)) % 2 == 0:
                    b.box([x + 1.0, GC - 0.25, 0.0], [1.0, 0.5, 1.0], LAMP, material="neon", collide=False)
            x += 8.0
    for r in JUNCTIONS:
        inner = (r - 3.0, r + 3.0, -7.0, 7.0)
        holes = {"z-": [], "z+": [], "x-": [(-3.0, 3.0, GF - 1.0, GC + 1.0)],
                 "x+": [(-3.0, 3.0, GF - 1.0, GC + 1.0)]}
        interior(b, inner, GF, GC, FABRIC, holes=holes)
        covering(b, (r - 3.0, r + 3.0, -7.0, -3.0), GF, "#7a808a", "rivets")
        covering(b, (r - 3.0, r + 3.0, 3.0, 7.0), GF, "#7a808a", "rivets")
        # the main ring's girders round it, the gas valves' wheels
        b.box([r, GC - 0.25, 0.0], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)
        for zs in (-1.0, 1.0):
            b.box([r - 2.95, GF + 4.0, zs * 5.0], [0.1, 8.0 - 0.02, 0.5], ALU, collide=False, material="metal")
            b.box([r + 2.95, GF + 4.0, zs * 5.0], [0.1, 8.0 - 0.02, 0.5], ALU, collide=False, material="metal")
            # a gas valve's handwheel and a fire bucket on the cell wall
            b.box([r, GF + 5.0, zs * 6.93], [1.6, 1.6, 0.08], LINE_RED, collide=False)
            b.box([r + 1.8, GF + 0.8, zs * 6.2], [0.9, 1.6, 0.9], LINE_RED)


# ====================================================== under and outside
def _hatch_room(b: ArenaArea) -> None:
    """The keel widens round the companionway down to the control car: the
    well's rails, the lockers, the paint."""
    x0, x1 = HATCH_ROOM
    sx0, sx1 = CAR_STAIR
    for a, c, y in ((x0, 72.0, BF), (72.0, x1, KEEL[0.92])):
        holes = {"x-": [(-3.0, 3.0, y - 1.0, y + KH + 1.0)], "x+": [(-3.0, 3.0, y - 1.0, y + KH + 1.0)]}
        sides = ("z-", "z+") + (("x-",) if a == x0 else ("x+",))
        interior(b, (a, c, -9.0, 9.0), y, y + KH, "#c8c8c0", holes=holes, sides=sides)
        well = (max(a, sx0 - 0.6), min(c, sx1), -3.6, 3.6)
        for piece in carve((a, c, -9.0, 9.0), [well]):
            covering(b, piece, y, "#6a6e76", "rivets")
        _ceiling(b, (a, c, -9.0, 9.0), y + KH, "#d8d8d0")
        for z in (-3.3, 3.3):
            _rail(b, "x", z, max(a, sx0), min(c, sx1), y, IRON, cap=CHROME)
    _rail(b, "z", sx0 - 0.3, -3.6, 3.6, BF, IRON, cap=CHROME)
    flight(b, "x", sx0, sx1, -3.0, 3.0, CF, KEEL[0.92], "#8a6a44", fill=CF)
    for z in (-2.8, 2.8):
        _flight_rail(b, "x", z, sx0, sx1, CF, KEEL[0.92], IRON, CHROME)
    b.box([69.0, BF + KH - 0.25, -6.0], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)
    b.box([69.0, BF + KH - 0.25, 6.0], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)


def _car(b: ArenaArea) -> None:
    """The control car under the bow: the bridge forward with windows all
    round, the navigation room aft, the companionway coming down between
    them; its fairing up to the hull."""
    x0, x1, z0, z1 = CAR
    nose = x1 + 3.0
    sx0, sx1 = CAR_STAIR
    w = Walls(ALU_DARK, ALU_DARK)
    w.proud = 0.08
    win = lambda a, c: (a, c, CF + 2.4, CF + 6.8, "win")     # noqa: E731
    side = [win(57.6, 60.8)] + [win(x, x + 3.2) for x in (64.0, 68.0, 72.0, 76.0)] + [win(80.4, 81.6)]
    for z in (z0 + H, z1 - H):
        w.add("x", z, x0, x1, CF, -1.0, NAVY, side, out=1 if z > 0 else -1)
    w.add("z", x0 + H, z0 + P, z1 - P, CF, -1.0, NAVY, [win(-6.0, -2.0), win(2.0, 6.0)], out=-1)
    # the nose: narrower, glazed all round
    w.add("z", nose - H, -7.0 + P, 7.0 - P, CF, -1.0, NAVY, [win(-5.6, -1.6), win(1.6, 5.6)], out=1)
    for z in (-7.0 + H, 7.0 - H):
        w.add("x", z, x1, nose, CF, -1.0, NAVY, [win(x1 + 0.4, nose - 1.0)], out=1 if z > 0 else -1)
    for zs in (-1.0, 1.0):
        b.box([x1 - H, (CF - 1.0) / 2.0, zs * 8.2], [P, -1.0 - CF, 2.4], NAVY)
    w.build(b)
    # the floor, the roof (the well through it), the keel under it
    slab(b, (x0, x1, z0, z1), CF, 0.8, NAVY)
    slab(b, (x1, nose, -7.0, 7.0), CF, 0.8, NAVY)
    for piece in carve((x0, x1, z0, z1), [(sx0 - 4.0, sx1, -3.0, 3.0)]):
        slab(b, piece, 0.0, 1.0, SILVER_B)
    slab(b, (x1, nose, -7.0, 7.0), 0.0, 1.0, SILVER_B)
    b.box([(x0 + nose) / 2.0, CF - 1.2, 0.0], [nose - x0 - 6.0, 0.8, 6.0], BELLY)
    b.box([(x0 + nose) / 2.0, CF - 2.0, 0.0], [nose - x0 - 14.0, 0.8, 3.0], BELLY)
    # the fairing up to the hull's bottom
    for fx0, fx1, top in ((60.0, 72.0, bottom_at(66.0)), (72.0, x1, bottom_at(76.0))):
        for piece in carve((fx0, fx1, z0, z1), [(sx0 - 4.0, sx1, -3.0, 3.0)]):
            slab(b, piece, top, top, SILVER)
    slab(b, (x1, 83.0, -7.0, 7.0), bottom_at(80.0), bottom_at(80.0), SILVER)
    slab(b, (83.0, nose, -7.0, 7.0), bottom_at(84.0), bottom_at(84.0), SILVER)
    # the paint: teak and cream inside, a linoleum floor, the ceiling
    inner = (x0 + P, x1, z0 + P, z1 - P)
    interior(b, inner, CF, -1.0, "#e8dcc0", holes=w.holes_for(inner, CF, -1.0), sides=("x-", "z-", "z+"))
    nose_in = (x1, nose - P, -7.0 + P, 7.0 - P)
    interior(b, nose_in, CF, -1.0, "#e8dcc0", holes=w.holes_for(nose_in, CF, -1.0), sides=("x+", "z-", "z+"))
    for piece in carve(inner, [(sx0, sx1, -3.0, 3.0)]):
        covering(b, piece, CF, LINO, "tiles")
    for piece in carve(inner, [(sx0 - 4.0, sx1, -3.0, 3.0)]):
        _ceiling(b, piece, -1.0, "#f0ece0")
    covering(b, nose_in, CF, LINO, "tiles")
    _ceiling(b, nose_in, -1.0, "#f0ece0")
    # the bridge: the helm amidships at the nose, the elevator wheel to
    # port, the telegraphs and the gas and ballast boards to starboard
    b.box([nose - 2.4, CF + 1.6, 0.0], [1.4, 3.2, 1.4], WALNUT)                 # the helm's pedestal
    b.box([nose - 2.4, CF + 3.4, 0.0], [1.0, 0.4, 1.0], BRASS, material="metal")
    b.box([x1 - 3.0, CF + 1.6, -7.6], [3.0, 3.2, 1.4], WALNUT)                  # the elevator stand
    for k in range(4):
        b.box([x1 - 7.0 + k * 1.3, CF + 2.2, 7.8], [0.9, 4.4, 0.9], "#3a3a40")   # telegraphs
        b.box([x1 - 7.0 + k * 1.3, CF + 4.5, 7.8], [1.1, 0.4, 1.1], BRASS, material="metal")
    b.box([62.4, CF + 4.6, z1 - P - 0.04], [2.6, 3.2, 0.06], "#2a2a30", collide=False,
          decal="airship_board", r=[0.0, math.pi, 0.0])
    b.box([62.4, CF + 4.6, z0 + P + 0.04], [2.6, 3.2, 0.06], "#2a2a30", collide=False, decal="airship_board")
    # the navigation room: the chart table, the chronometers, the sextant
    stamp(b, fx.table(5.0, 3.4, WALNUT, WALNUT), x0 + 3.6, -6.0, CF)
    b.box([x0 + 3.6, CF + TABLE_TOP + 0.03, -6.0], [4.4, 0.06, 2.8], "#e8dcb0", collide=False,
          decal="airship_chart")["dw"] = 1
    place(b, "dining_chair", x0 + 3.6, -3.6, CF, 2)
    place(b, "grandfather_clock", x0 + 1.4, 7.6, CF, 1)
    b.box([(x0 + x1) / 2.0, -1.25, -6.5], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)
    b.box([(x0 + x1) / 2.0, -1.25, 6.5], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)
    b.box([nose - 4.0, -1.25, 0.0], [1.4, 0.5, 1.4], LAMP, material="neon", collide=False)


def _engines(b: ArenaArea) -> None:
    """Four engine cars out on the hull's flanks, each at the end of an open
    catwalk from a hatch in the keel: the diesel, the mechanic's seat, the
    telegraph repeater; struts back to the hull."""
    for e0, e1 in (ENG_FORE, ENG_AFT):
        cx0, cx1 = e0 - 3.0, e1 + 3.0
        for sz in (-1.0, 1.0):
            z0, z1 = sorted((sz * 21.0, sz * 38.0))
            slab(b, (e0, e1, z0, z1), BF + 1.0, 0.6, ALU, material="metal")
            covering(b, (e0, e1, z0, z1), BF + 1.0, "#7a808a", "rivets")
            for x in (e0 + H, e1 - H):
                _rail(b, "z", x, z0, z1, BF + 1.0, ALU_DARK, cap=CHROME)
            # under the catwalk, its girder
            b.box([(e0 + e1) / 2.0, BF + 0.1, (z0 + z1) / 2.0], [1.2, 0.6, z1 - z0], ALU_DARK, material="metal")
            # the car
            c0, c1 = sorted((sz * 38.0, sz * 50.0))
            inner_z = (sz * 38.0 + sz * P, sz * 50.0 - sz * P)
            iz0, iz1 = sorted(inner_z)
            slab(b, (cx0, cx1, c0, c1), BF + 1.0, 0.6, NAVY)
            slab(b, (cx0, cx1, c0, c1), 13.0, 0.6, SILVER)
            w = Walls(ALU_DARK, ALU_DARK)
            w.proud = 0.08
            inner_wall = sz * 38.0 + sz * H
            outer_wall = sz * 50.0 - sz * H
            w.add("x", inner_wall, cx0, cx1, BF + 1.0, 12.4, SILVER, [(e0 + P, e1 - P, BF + 1.0, BF + 7.6, "door")])
            w.add("x", outer_wall, cx0, cx1, BF + 1.0, 12.4, SILVER,
                  [(cx0 + 2.0, cx0 + 5.0, BF + 4.0, BF + 6.6, "win"), (cx1 - 5.0, cx1 - 2.0, BF + 4.0, BF + 6.6, "win")],
                  out=1 if sz > 0 else -1)
            w.add("z", cx0 + H, iz0, iz1, BF + 1.0, 12.4, SILVER)
            w.add("z", cx1 - H, iz0, iz1, BF + 1.0, 12.4, SILVER,
                  [(min(sz * 42.0, sz * 46.0), max(sz * 42.0, sz * 46.0), BF + 4.0, BF + 6.6, "win")], out=1)
            w.build(b)
            inner = (cx0 + P, cx1 - P, iz0, iz1)
            interior(b, inner, BF + 1.0, 12.4, "#9aa0aa", holes=w.holes_for(inner, BF + 1.0, 12.4))
            covering(b, inner, BF + 1.0, "#5a5e66", "rivets")
            _ceiling(b, inner, 12.4, "#b8bcc4")
            # the diesel, its exhaust stack, the mechanic's seat, the repeater
            ex = cx0 + 4.0
            b.box([ex + 1.5, BF + 3.0, sz * 45.5], [4.0, 4.0, 3.4], "#3a3a40", material="metal")
            b.box([ex + 1.5, BF + 5.2, sz * 45.5], [3.4, 0.4, 2.8], "#5a5e66", material="metal")
            b.box([cx1 - 1.8, BF + 1.8, sz * 47.6], [1.6, 1.6, 1.6], "#6a4a2a")
            b.box([(cx0 + cx1) / 2.0, 12.15, sz * 44.0], [1.2, 0.5, 1.2], LAMP, material="neon", collide=False)
            # the radiator on the nose, the line's stripe, the exhaust stack
            b.box([cx1 + 0.8, 8.4, sz * 44.0], [1.6, 5.2, 8.0], "#2a2a30", material="metal")
            b.box([cx1 + 1.63, 8.4, sz * 44.0], [7.0, 4.4, 0.06], "#5a5e66", collide=False, decal="rivets",
                  r=[0.0, math.pi / 2.0, 0.0])
            b.box([(cx0 + cx1) / 2.0, 11.3, sz * 50.03], [cx1 - cx0, 0.6, 0.06], LINE_RED, collide=False)
            b.cyl([cx0 + 5.5, 14.6, sz * 45.5], [1.0, 3.2, 1.0], "#3a3a40", material="metal")
            # the struts back to the hull, and the propeller's shaft
            for x in (cx0 + 0.6, cx1 - 0.6):
                zz0, zz1 = sorted((sz * PROM_OUT, sz * 38.0))
                b.box([x, 13.0, (zz0 + zz1) / 2.0], [0.8, 0.8, zz1 - zz0], ALU_DARK, material="metal")
            b.box([cx0 - 0.6, 8.7, sz * 44.0], [1.2, 1.2, 1.2], "#3a3a40", material="metal")


def _dorsal(b: ArenaArea) -> None:
    """The top of the hull: the walkway along the spine between its rails,
    the hatches' coamings (the towers'), and the lookout's platform."""
    x_lo, x_hi = -108.0, 83.0
    for sx0, sx1, s in SEGS:
        a, c = max(sx0, x_lo), min(sx1, x_hi)
        if c - a < 0.05:
            continue
        y = HY + (TOP - HY) * s
        holes = []
        for hx0 in (FORE_BAY[0] + 6.0, CELL_TOWER + 6.0):
            hz = (3.4, 9.4) if hx0 > 0 else (-9.4, -3.4)
            holes.append((hx0 - 0.6, hx0 + 12.6, hz[0] - 0.6, hz[1] + 0.6))
        for piece in carve((a, c, -3.0, 3.0), holes):
            covering(b, piece, y, "#8a7458", "planks")
        for z in (-11.0, 11.0):
            _rail(b, "x", z, a, c, y, ALU_DARK, cap=CHROME)
    for x, y in ((x_lo + H, top_at(x_lo + 1.0)), (x_hi - H, top_at(x_hi - 1.0))):
        _rail(b, "z", x, -11.0 + H, 11.0 - H, y, ALU_DARK, cap=CHROME)
    # the lookout: a railed platform a step up, the windbreak, the sextant
    lx0, lx1 = -22.0, -8.0
    b.box([(lx0 + lx1) / 2.0, TOP + 0.5, 0.0], [lx1 - lx0, 1.0, 11.2], ALU, material="metal")
    covering(b, (lx0, lx1 - P, -5.0, 5.0), TOP + 1.0, "#8a7458", "planks")
    _rail(b, "x", -5.3, lx0, lx1 - P, TOP + 1.0, ALU_DARK, cap=CHROME)
    _rail(b, "x", 5.3, lx0, lx1 - P, TOP + 1.0, ALU_DARK, cap=CHROME)
    _rail(b, "z", lx1 - 0.3, -5.6, 5.6, TOP + 1.0, ALU_DARK, cap=CHROME)
    b.box([lx1 - 1.6, TOP + 4.0, 0.0], [0.6, 6.0, 8.0], "#c8b888")                 # the windbreak
    b.box([lx0 + 4.0, TOP + 2.6, 0.0], [0.6, 3.2, 0.6], BRASS, material="metal")   # the sextant's stand
    b.box([lx0 + 4.0, TOP + 4.4, 0.0], [1.2, 0.4, 0.8], BRASS, material="metal")


FIN_TOP = [(-116.0, -112.0, 70.0), (-123.0, -116.0, 76.0), (-129.0, -123.0, 83.0),
           (-135.0, -129.0, 89.0), (-140.0, -135.0, 92.0), (-144.0, -140.0, 92.0),
           (-147.0, -144.0, 92.0), (-149.0, -147.0, 92.0)]
FIN_SIDE = [(-116.0, -112.0, 32.0), (-123.0, -116.0, 38.0), (-129.0, -123.0, 43.0),
            (-135.0, -129.0, 46.0), (-140.0, -135.0, 46.0), (-144.0, -140.0, 46.0),
            (-147.0, -144.0, 46.0), (-149.0, -147.0, 46.0)]
STATION = (-129.0, -110.0, -8.0, 8.0)
FIN_BOT = {-116.0: -10.0, -123.0: -15.0, -129.0: -20.0, -135.0: -23.0, -140.0: -24.0, -144.0: -24.0,
           -147.0: -24.0, -149.0: -24.0}


def _fins(b: ArenaArea) -> None:
    """The four fins, the tail cone's cross behind them, and the steering
    station in the lower fin's root."""
    for (x0, x1, ytop), (_, _, zmax) in zip(FIN_TOP, FIN_SIDE):
        s = _seg((x0 + x1) / 2.0)
        top, bot = HY + (TOP - HY) * s, HY - HY * s
        b.box([(x0 + x1) / 2.0, (top + ytop) / 2.0, 0.0], [x1 - x0, ytop - top, 2.4], SILVER, studs=True)
        ybot = FIN_BOT[x0]
        sx0, sx1, sz0, sz1 = STATION
        if x1 <= sx0 or x0 >= sx1:
            b.box([(x0 + x1) / 2.0, (ybot + bot) / 2.0, 0.0], [x1 - x0, bot - ybot, 2.4], SILVER, studs=True)
        else:
            # under the station, and the fairing between its roof and the hull
            b.box([(x0 + x1) / 2.0, (ybot + SF - 0.6) / 2.0, 0.0], [x1 - x0, SF - 0.6 - ybot, 2.4], SILVER,
                  studs=True)
        hw = 30.5 * s
        for zs in (-1.0, 1.0):
            za, zb = sorted((zs * hw, zs * zmax))
            b.box([(x0 + x1) / 2.0, 34.0, (za + zb) / 2.0], [x1 - x0, 2.4, zb - za], SILVER, studs=True)
    # behind the tail cone, where the fins meet
    b.box([-150.0, (-24.0 + 92.0) / 2.0, 0.0], [2.0, 92.0 + 24.0, 2.4], SILVER_B)
    for zs in (-1.0, 1.0):
        za, zb = sorted((zs * 1.2, zs * 46.0))
        b.box([-150.0, 34.0, (za + zb) / 2.0], [2.0, 2.4, zb - za], SILVER_B)
    # the fins' trailing edges in the line's colours, the crest on the top fin
    for zs in (-1.0, 1.0):
        b.box([-139.0, 82.0, zs * 1.23], [8.0, 8.0, 0.06], NAVY, collide=False, decal="airship_crest",
              r=[0.0, 0.0 if zs > 0 else math.pi, 0.0])
    # ---- the emergency steering station
    sx0, sx1, sz0, sz1 = STATION
    w = Walls(ALU_DARK, ALU_DARK)
    w.proud = 0.08
    win = lambda a, c: (a, c, SF + 2.0, SF + 6.0, "win")     # noqa: E731
    for z in (sz0 + H, sz1 - H):
        w.add("x", z, sx0, sx1, SF, SF + 7.4, SILVER, [win(-127.4, -123.4), win(-118.0, -114.0)],
              out=1 if z > 0 else -1)
    w.add("z", sx0 + H, sz0 + P, sz1 - P, SF, SF + 7.4, SILVER, [win(-4.0, 4.0)], out=-1)
    w.add("z", sx1 - H, sz0 + P, sz1 - P, SF, SF + 7.4, SILVER, [(-3.0, 3.0, SF, SF + 7.4, "open")])
    w.build(b)
    slab(b, (sx0, sx1, sz0, sz1), SF, 0.6, NAVY)
    roof = SF + 7.4
    sx0s, sx1s = STEER_STAIR
    for piece in carve((sx0, sx1, sz0, sz1), [(sx0s - 4.0, sx1s, -3.0, 3.0)]):
        slab(b, piece, roof + 0.6, 0.6, SILVER)
    # the fairing from the station's roof up to the hull
    for x0, x1, s in SEGS:
        a, c = max(x0, sx0), min(x1, sx1)
        if c - a < 0.05:
            continue
        bot = HY - HY * s
        if bot > roof + 0.6 + 0.05:
            for piece in carve((a, c, sz0, sz1), [(sx0s - 4.0, sx1s, -3.0, 3.0)]):
                slab(b, piece, bot, bot - roof - 0.6, SILVER)
    # the stair's sides under the hull, where it climbs out of the station
    flight(b, "x", sx0s, sx1s, -3.0, 3.0, SF, KEEL[0.9], "#8a6a44", fill=SF)
    for z in (-2.8, 2.8):
        _flight_rail(b, "x", z, sx0s, sx1s, SF, KEEL[0.9], IRON, CHROME)
    inner = (sx0 + P, sx1 - P, sz0 + P, sz1 - P)
    interior(b, inner, SF, roof, "#c8ccd4", holes=w.holes_for(inner, SF, roof))
    for piece in carve(inner, [(sx0s, sx1s, -3.0, 3.0)]):
        covering(b, piece, SF, "#5a5e66", "rivets")
    for piece in carve(inner, [(sx0s - 4.0, sx1s, -3.0, 3.0)]):
        _ceiling(b, piece, roof, "#d8dce0")
    b.box([sx0 + 1.2, SF + 1.8, -6.4], [1.2, 3.6, 1.2], WALNUT)                    # the wheel's pedestal
    b.box([sx0 + 6.0, roof - 0.25, -5.0], [1.2, 0.5, 1.2], LAMP, material="neon", collide=False)
    b.box([sx0 + 6.0, roof - 0.25, 5.0], [1.2, 0.5, 1.2], LAMP, material="neon", collide=False)


def _sky(b: ArenaArea, rng: random.Random) -> None:
    """The sea of cloud far below, the Alps standing out of it, the sunset."""
    sea = -90.0
    b.box([0.0, sea - 0.1, 0.0], [2600.0, 0.2, 2600.0], CLOUD, collide=False, alpha=0.97)
    for k in range(64):
        a = rng.uniform(0.0, 2.0 * math.pi)
        d = rng.uniform(200.0, 1050.0)
        x, z = math.cos(a) * d, math.sin(a) * d * 0.9
        w = rng.uniform(90.0, 210.0)
        h = rng.uniform(8.0, 22.0)
        b.sphere([x, sea + h * 0.1, z], [w, h, w * rng.uniform(0.5, 0.9)],
                 CLOUD if k % 3 else CLOUD_SHADE, collide=False)
    peaks = [(520.0, -260.0, 230.0, 240.0), (640.0, 160.0, 260.0, 270.0), (420.0, 380.0, 200.0, 220.0),
             (-380.0, -440.0, 220.0, 250.0), (-560.0, 240.0, 250.0, 260.0), (140.0, -560.0, 210.0, 230.0),
             (-140.0, 540.0, 230.0, 240.0), (760.0, -480.0, 280.0, 300.0), (-720.0, -160.0, 240.0, 260.0),
             (260.0, 640.0, 200.0, 220.0), (820.0, 360.0, 240.0, 280.0), (-480.0, 620.0, 210.0, 230.0),
             (40.0, -360.0, 170.0, 190.0), (-260.0, 360.0, 160.0, 180.0)]
    for x, z, h, w in peaks:
        b.cone([x, sea + h / 2.0, z], [w, h, w * 0.9], ROCK, collide=False)
        f = 0.38
        b.cone([x, sea + h - h * f / 2.0 + 0.2, z], [w * f * 1.06, h * f, w * 0.9 * f * 1.06], SNOW_PINK,
               collide=False)
        # a shoulder to the side
        b.cone([x + w * 0.3, sea + h * 0.32, z - w * 0.1], [w * 0.7, h * 0.64, w * 0.6], "#5a5464",
               collide=False)
    # the Matterhorn, dead ahead
    b.cone([980.0, sea + 170.0, -60.0], [200.0, 340.0, 180.0], ROCK, collide=False)
    b.cone([980.0, sea + 340.0 - 60.0, -60.0], [72.0, 120.0, 64.0], SNOW_PINK, collide=False)


def _letters(b: ArenaArea) -> None:
    for sz, facing in ((1.0, "z+"), (-1.0, "z-")):
        letters(b, 28.0, HY, sz * 30.5, "LZ AURELIA", 5.6, NAVY, "#f4ecd8", facing=facing)
    # the line's stripe along the widest band, fore and aft of the name
    for sz in (-1.0, 1.0):
        for x0, x1 in ((-96.0, 0.0), (56.0, 59.0)):
            b.box([(x0 + x1) / 2.0, HY + 3.4, sz * 30.53], [x1 - x0, 0.8, 0.06], LINE_RED, collide=False)


# ================================================================ furniture
def _wall_pic(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, decal: str,
              colour: str = WHITE, frame: str = WALNUT) -> None:
    """A picture (a mural, a map, a notice) on the wall face ``face`` ("x-":
    the face at x = ``at`` looking +x, and so on), centred on ``u`` along it
    and ``y`` up: a frame a hair proud, the picture on it."""
    out = {"x-": (1.0, 0.0), "x+": (-1.0, 0.0), "z-": (0.0, 1.0), "z+": (0.0, -1.0)}[face]
    turn = {"z-": 0.0, "z+": math.pi, "x-": math.pi / 2.0, "x+": -math.pi / 2.0}[face]
    for depth, size, c, dec in ((0.05, (w + 0.5, h + 0.5), frame, ""), (0.1, (w, h), colour, decal)):
        d = 0.04 + depth / 2.0 if depth == 0.05 else 0.075
        if face[0] == "x":
            p = [at + out[0] * d, y, u]
        else:
            p = [u, y, at + out[1] * d]
        b.box(p, [size[0], size[1], 0.05], c, collide=False, decal=dec, r=[0.0, turn, 0.0])


def _lamp(b: ArenaArea, x: float, ceiling: float, z: float, w: float = 2.4, d: float = 1.0) -> None:
    """A flat art deco ceiling light, fixed to the ceiling."""
    b.box([x, ceiling - 0.24, z], [w + 0.4, 0.12, d + 0.4], CHROME, collide=False, material="metal")
    b.box([x, ceiling - 0.45, z], [w, 0.3, d], LAMP, collide=False, material="neon")


def _chairs4(b: ArenaArea, x: float, z: float, y: float, gap: float = 2.7, both: bool = True) -> None:
    place(b, "dining_chair", x, z - gap, y, 0)
    place(b, "dining_chair", x, z + gap, y, 2)
    if both:
        place(b, "dining_chair", x - gap, z, y, 1)
        place(b, "dining_chair", x + gap, z, y, 3)


def _furnish_a(b: ArenaArea) -> None:
    y = AF
    # ---- the dining salon: tables down either side of the aisle from the
    # hall's door to the servery's, the map of the line's routes, the
    # servery with its dumbwaiter
    for x, z in DINING_TABLES:
        stamp(b, fx.table(3.2, 3.0, IVORY, WALNUT), x, z, y)
        b.box([x, y + TABLE_TOP + 0.02, z], [2.6, 0.04, 2.4], WHITE, collide=False, decal="linen")["dw"] = 1
        place(b, "dining_chair", x - 2.6, z, y, 1)
        place(b, "dining_chair", x + 2.6, z, y, 3)
    _wall_pic(b, "z+", -H, -29.0, y + 6.0, 12.0, 5.2, "airship_map", frame=WALNUT_LIGHT)
    for x in (-44.0, -30.0):
        _lamp(b, x, AC, -9.0, 3.0, 1.2)
    _lamp(b, -44.0, AC, -15.5, 3.0, 1.0)
    _lamp(b, -44.0, AC, -2.4, 3.0, 1.0)
    # the servery
    sx0, sx1, sz0, sz1 = SERVERY
    stamp(b, fx.counter(6.8, 2.0, "#e8e2d4", WALNUT), sx0 + 1.0, (sz0 + sz1) / 2.0, y, 1)
    b.box([sx0 + 0.08, y + 6.0, (sz0 + sz1) / 2.0], [0.06, 2.6, 2.6], "#2a2a30", collide=False)
    b.box([sx0 + 0.11, y + 7.6, (sz0 + sz1) / 2.0], [0.06, 0.4, 3.0], BRASS, collide=False, material="metal")
    stamp(b, fx.shelf_unit(4.0, 2, 1.4, WALNUT_LIGHT, metal=False), -43.0, sz1 - 0.8, y, 2)
    _lamp(b, -44.0, AC, (sz0 + sz1) / 2.0, 2.4, 1.0)
    # ---- the lounge: the aluminium piano, the armchairs, the mural of the
    # Aurelia's voyages, the palms
    b.box([-46.3, y + 2.95, 6.2], [4.4, 1.1, 5.4], CHROME, material="metal")        # the piano's case
    for px, pz in ((-48.0, 4.2), (-48.0, 8.2), (-44.6, 6.2)):
        b.cyl([px, y + 1.2, pz], [0.5, 2.4, 0.5], CHROME, material="metal")
    b.box([-43.85, y + 3.0, 6.2], [0.9, 0.3, 4.4], WHITE)                            # the keys
    b.box([-42.4, y + 0.9, 6.2], [1.2, 1.8, 3.0], "#2a2a30")                          # the bench
    place(b, "armchair", -41.6, 14.2, y, 1)
    place(b, "armchair", -36.6, 14.2, y, 3)
    stamp(b, fx.table(2.2, 2.2, WALNUT_LIGHT, CHROME, h=2.0), -39.1, 14.2, y)
    stamp(b, fx.sofa("#4a5a8a", 6.0, 3.2), -48.3, 13.6, y, 1)
    _wall_pic(b, "x-", PX0, 4.0, y + 6.4, 6.0, 4.4, "airship_voyages", frame=CHROME)
    place(b, "potted_plant", -36.0, 2.0, y, 0)
    place(b, "floor_lamp", -48.6, 9.8, y, 0)
    for z in (5.0, 12.0):
        _lamp(b, -42.0, AC, z, 3.0, 1.2)
    # ---- the writing room: the desks under the lamps, the bookcase, the
    # post box (letters posted aboard carry the airship's own stamp)
    for x in (-31.4, -27.6, -23.8):
        stamp(b, fx.table(3.0, 1.8, WALNUT, WALNUT), x, H + 0.95, y)
        place(b, "dining_chair", x, H + 3.0, y, 2)
        b.box([x + 0.9, y + TABLE_TOP + 0.4, H + 0.7], [0.5, 0.8, 0.5], BRASS, material="metal")
        b.box([x + 0.9, y + TABLE_TOP + 1.0, H + 0.7], [0.9, 0.4, 0.9], "#3a7a4a", collide=False)
        b.box([x + 0.9, y + TABLE_TOP + 0.75, H + 0.7], [0.5, 0.12, 0.5], LAMP, collide=False, material="neon")
    stamp(b, fx.bookcase(4.4, 8.0, 1.6, WALNUT, seed=3), -32.9, 15.0, y, 1)
    b.cyl([-23.6, y + 2.2, 15.6], [1.4, 4.4, 1.4], LINE_RED)
    b.box([-23.6, y + 4.5, 15.6], [1.7, 0.3, 1.7], "#8a1a24")
    place(b, "globe", -27.0, 15.4, y, 0)
    _lamp(b, -28.0, AC, 9.0, 3.0, 1.2)
    # ---- the grand stair hall: the Count's busts, the model of the ship
    # in its case, the sofas, the palms, the clock
    for z in (-8.0, 8.0):
        stamp(b, fx.plinth(2.0, 2.4, "#e8e4dc"), 0.0, z, y)
        place(b, "marble_bust", 0.0, z, y + 2.6, 3)
    stamp(b, fx.display_case(5.4, 3.0, 2.4), -10.0, 12.6, y)
    b.sphere([-10.0, y + 3.65, 12.6], [3.9, 1.2, 1.2], SILVER)                       # the model
    b.box([-11.7, y + 4.35, 12.6], [0.7, 0.5, 0.1], SILVER)
    b.box([-10.0, y + 2.95, 12.6], [1.0, 0.5, 0.5], NAVY)
    for z in (-15.4, 15.4):
        stamp(b, fx.sofa("#7a2232", 5.6, 3.0), -8.0, z, y, 0 if z < 0 else 2)
    for x, z in ((-20.4, -15.8), (-20.4, 15.8), (-14.0, -13.0), (-2.4, -15.0)):
        place(b, "potted_plant", x, z, y, 0)
    _wall_pic(b, "x-", HALL[0] + H, 0.0, y + 6.0, 4.0, 5.0, "portrait", frame=BRASS)
    for x in (-14.0, -6.0):
        for z in (-9.0, 9.0):
            _lamp(b, x, AC, z, 2.4, 2.4)
    # ---- the cabins: bunks, a basin, luggage; the Bridal Suite
    for (x0, x1) in (CAB_A, CAB_B):
        lo, hi = x0 + H, (x1 - H if x1 < PX1 else x1)
        for sz in (-1.0, 1.0):
            for k, (za, zb) in enumerate(((3.0 + P, 10.6 - H), (10.6 + H, PROM))):
                # the door is on the corridor (the inner row) or on the
                # promenade (the outer): the bunks are against the wall
                # across from it
                back = sz * zb if k == 0 else sz * za
                toward = -sz if k == 0 else sz
                if x1 >= PX1 and sz > 0 and k == 0:
                    # the Bridal Suite: a double bed, and the wardrobe that
                    # is a way out
                    stamp(b, fx.bed("#e8c8d0", 3.2, 3.4, WHITE), 23.6, back + toward * 1.7, y, 1)
                    for z in (SECRET[2] - 0.3, SECRET[3] + 0.3):
                        b.box([PX1 - 0.8, y + 4.0, z], [1.6, 8.0, 0.6], WALNUT_LIGHT)
                    b.box([PX1 - 0.8, y + 7.8, (SECRET[2] + SECRET[3]) / 2.0],
                          [1.6, 0.8, SECRET[3] - SECRET[2]], WALNUT_LIGHT)
                    continue
                bz = back + toward * 1.6
                stamp(b, fx.bed("#5a6a8a" if k else "#7a5a4a", 2.8, 4.4, WHITE), lo + 2.4, bz, y, 1)
                za_, zb_ = sorted((back + toward * 0.06, back + toward * 3.0))
                b.box([lo + 2.4, y + 4.6, (za_ + zb_) / 2.0], [4.4, 0.6, zb_ - za_], "#7a5a4a" if k == 0 else "#5a6a8a")
                b.box([lo + 2.4, y + 5.05, bz], [4.0, 0.3, 2.4], WHITE)
                if x1 < PX1:
                    stamp(b, fx.basin(), hi - 1.1, bz, y, 3)
    # ---- the promenades: tables for two by the windows, the walk free
    for sz in (-1.0, 1.0):
        for x in (-44.0, -32.0, -20.0, -8.0, 4.0, 16.0):
            tz = sz * 23.6
            stamp(b, fx.table(2.4, 2.4, IVORY, CHROME), x, tz, y)
            place(b, "dining_chair", x - 2.1, tz, y, 1)
            place(b, "dining_chair", x + 2.1, tz, y, 3)
        for x in range(-46, 26, 8):
            _lamp(b, x + 2.0, AC, sz * 22.0, 2.4, 0.9)


def _furnish_b(b: ArenaArea, rng: random.Random) -> None:
    y = BF
    # ---- the galley: the ranges and the sinks along the hull, the icebox,
    # the chef's block in the middle
    for x in (-48.2, -44.6):
        stamp(b, fx.stove(3.4, 2.6), x, -12.6, y)
    stamp(b, fx.sink_unit(4.0, 2.6), -40.6, -12.6, y)
    stamp(b, fx.counter(3.6, 2.6, "#e8e2d4", "#8a8e96"), -36.8, -12.6, y)
    stamp(b, fx.fridge("#e8f0f0", 3.4, 3.0, 7.6), -48.4, -8.0, y, 1)
    for x in (-46.0, -40.0):
        _lamp(b, x, BC, -8.8, 2.4, 1.0)
    # ---- the officers' mess: the long table, the captain's portrait
    stamp(b, fx.table(7.6, 3.2, WALNUT, WALNUT), -28.0, -10.2, y)
    for x in (-30.6, -28.0, -25.4):
        place(b, "dining_chair", x, -12.6, y, 0)
        place(b, "dining_chair", x, -7.8, y, 2)
    _wall_pic(b, "z-", -BW, -28.0, y + 6.0, 3.4, 4.0, "portrait", frame=BRASS)
    _lamp(b, -28.0, BC, -10.2, 4.0, 1.0)
    # ---- the purser's office: the desk, the safe, the board of keys
    stamp(b, fx.table(2.0, 3.6, WALNUT, WALNUT), -11.4, -11.8, y)
    place(b, "dining_chair", -13.4, -11.8, y, 1)
    b.box([-20.4, y + 1.6, -12.6], [2.0, 3.2, 2.0], "#3a3e44", material="metal")       # the safe
    b.box([-20.4, y + 2.0, -11.58], [0.5, 0.5, 0.06], BRASS, collide=False, material="metal")
    _wall_pic(b, "z-", -BW, -16.0, y + 5.6, 3.0, 2.4, "keys", frame=WALNUT)
    _lamp(b, -15.0, BC, -11.8, 2.4, 1.0)
    # ---- the linen room: shelves of linen
    stamp(b, fx.shelf_unit(9.0, 2, 1.6, "#d8dcdf"), -4.0, -13.1, y)
    for x in (-7.0, -4.0, -1.0):
        for k in range(2):
            b.box([x, y + 0.3 + k * 3.4 + 0.3 + 0.6, -13.1], [2.0, 1.2, 1.2], WHITE if k else "#e8e0f0")
    place(b, "laundry_basket", 0.4, -10.8, y, 0)
    _lamp(b, -4.0, BC, -11.8, 2.4, 1.0)
    # ---- the mail room: the pigeonholes, the sorting table, the sacks
    stamp(b, fx.shelf_unit(9.0, 2, 1.6, WALNUT_LIGHT, metal=False), 8.4, -13.1, y)
    _wall_pic(b, "z-", -BW, 8.4, y + 8.2, 8.4, 1.4, "airship_mail", frame=WALNUT)
    stamp(b, fx.table(5.0, 2.6, "#a08a64", WALNUT), 8.4, -8.6, y)
    for x, z in ((12.6, -11.4), (13.8, -11.4), (13.2, -10.1), (13.8, -8.8)):
        b.box([x, y + 1.0, z], [1.1, 2.0, 1.0], "#c8b88a")
    b.box([13.0, y + 0.02, -6.4], [2.0, 0.04, 2.0], "#2a2a30", collide=False)           # the chute
    _lamp(b, 8.4, BC, -8.6, 3.0, 1.0)
    # ---- the crew mess: two tables and their benches, the wireless set
    for x in (19.0, 25.0):
        stamp(b, fx.table(3.2, 5.0, "#b8a888", "#5a5e66"), x, -9.4, y)
        stamp(b, fx.bench(5.0, "#8a7458", "#5a5e66"), x - 2.6, -9.4, y, 1)
    place(b, "radio", 26.6, -13.2, y + 0.0, 0)
    _lamp(b, 22.0, BC, -9.0, 3.0, 1.0)
    # ---- the smoking room: leather chairs, the electric lighter, the bay
    # window's bench
    for x, z, q in ((-47.4, 7.0, 1), (-43.2, 7.0, 3), (-47.4, 11.6, 1), (-38.6, 12.8, 3)):
        place(b, "armchair", x, z, y, q)
    stamp(b, fx.table(2.0, 2.0, WALNUT, BRASS, h=2.2), -45.3, 7.0, y)
    b.box([-49.92, y + 5.0, 5.0], [0.06, 1.8, 1.2], BRASS, collide=False, material="metal")   # the lighter
    b.box([-49.86, y + 5.0, 5.0], [0.06, 0.5, 0.5], "#ff6a2a", collide=False, material="neon")
    nx0, nx1 = NOOK
    b.box([(nx0 + nx1) / 2.0, 7.5, 20.7], [nx1 - nx0 - 1.2, 3.4, 0.2], GLASS, material="glass", alpha=0.3)
    b.box([(nx0 + nx1) / 2.0, BF + 2.0, 19.3], [nx1 - nx0, 2.0, 1.4], "#6a3a2a")              # the bench
    b.box([(nx0 + nx1) / 2.0, BF + 3.1, 19.3], [nx1 - nx0, 0.2, 1.4], "#8a5a3a")
    interior(b, (nx0, nx1, BW, 20.0), BF + 1.0, BF + 7.0, "#8a5a3a", sides=("x-", "x+"))
    covering(b, (nx0, nx1, BW, 20.0), BF + 1.0, "#5a2a24")
    for x in (-46.0, -40.0):
        _lamp(b, x, BC, 9.0, 2.4, 1.0)
    # ---- the airlock: the notice
    _wall_pic(b, "z+", BW, -34.0, y + 5.4, 2.2, 1.6, "airship_noflame", frame=LINE_RED)
    _lamp(b, -34.0, BC, 8.8, 1.6, 1.0)
    # ---- the bar: the counter, the stools, the bottles behind
    b.box([-27.0, y + 1.6, 11.2], [6.4, 3.2, 1.4], "#5a3420")
    b.box([-27.0, y + 3.3, 11.2], [6.4, 0.2, 1.4], CHROME, material="metal")
    for x in (-25.6, -23.6):
        b.cyl([x, y + 1.1, 9.2], [1.0, 2.2, 1.0], CHROME, material="metal")
        b.cyl([x, y + 2.35, 9.2], [1.4, 0.3, 1.4], "#8a2a2a")
    _wall_pic(b, "z+", BW, -27.4, y + 5.6, 7.0, 3.4, "airship_bottles", frame=WALNUT)
    _lamp(b, -27.4, BC, 9.0, 4.0, 1.0)
    # ---- the shower room: the stall and its curtain, the bench
    b.box([-13.05, y + 4.0, 12.0], [1.4, 8.0, 0.4], TILE)
    b.box([-15.6, y + 0.6, 13.2], [3.6, 1.2, 1.4], WALNUT_LIGHT)
    b.box([-12.6, BC - 0.6, 12.9], [0.6, 0.6, 0.6], CHROME, collide=False, material="metal")
    _lamp(b, -17.0, BC, 11.8, 2.4, 1.0)
    # ---- the ship's surgery: the couch, the cabinet, the skeleton's corner
    stamp(b, fx.bed(WHITE, 2.8, 6.0, "#d8e8e8"), -7.0, 12.4, y, 1)
    stamp(b, fx.wardrobe(WHITE, 3.0, 7.0, 1.4), -1.0, 13.2, y, 2)
    _lamp(b, -5.0, BC, 11.8, 2.4, 1.0)
    # ---- the luggage hold: trunks stacked, hatboxes, skis for the Alps
    trunks = ["#7a3a24", "#2a4a6a", "#5a4a3a", "#3a5a3a", "#8a6a3a", "#4a2a4a"]
    for k, (x, z) in enumerate(((3.6, 12.6), (6.4, 12.6), (9.2, 12.6), (12.0, 12.6), (3.6, 10.2), (12.6, 9.6))):
        h = 2.0 + (k % 3) * 0.6
        b.box([x, y + h / 2.0, z], [2.4, h, 2.0], trunks[k % len(trunks)])
        b.box([x, y + h / 2.0, z], [2.5, 0.3, 2.1], "#c8a040")
        if k < 4:
            b.box([x, y + h + 0.8, z], [2.0, 1.6, 1.6], trunks[(k + 2) % len(trunks)])
    for z in (5.0, 5.8, 6.6):
        b.box([14.2, y + 3.6, z], [0.3, 7.2, 0.5], "#c8402a")
    place(b, "hatbox", 4.0, 5.2, y, 0)
    place(b, "hatbox", 4.0, 5.2, y + 1.3, 0)
    _lamp(b, 8.4, BC, 8.8, 3.0, 1.0)
    # ---- the steward's pantry: china on the shelves, the tea trolley
    stamp(b, fx.shelf_unit(5.2, 2, 1.4, WHITE), 24.9, 13.2, y)
    for k in range(5):
        b.cyl([23.0 + k * 0.95, y + 0.3 + 3.4 + 0.3 + 0.3, 13.2], [0.8, 0.6, 0.8], "#f4f0e8")
    b.box([26.6, y + 1.8, 8.0], [1.6, 0.2, 3.0], CHROME, material="metal")
    b.box([26.6, y + 1.0, 8.0], [1.6, 0.2, 3.0], CHROME, material="metal")
    for z in (6.7, 9.3):
        b.box([26.6, y + 0.9, z], [1.4, 1.8, 0.2], CHROME, material="metal")
    _lamp(b, 24.9, BC, 9.0, 2.4, 1.0)
    # ---- the stair foyer: palms where the corridor comes in
    for x in (HALL[0] + 1.4, HALL[1] - 1.4):
        for z in (-7.4, 7.4):
            place(b, "potted_plant", x, z, y, 0)
    for x in (-12.0, -6.0):
        for z in (-6.6, 6.6):
            _lamp(b, x, BC, z, 2.4, 1.0)
    for x in range(-46, -22, 6):
        _lamp(b, x + 2.0, BC, 0.0, 2.0, 1.0)
    for x in range(4, 28, 6):
        _lamp(b, x + 1.0, BC, 0.0, 2.0, 1.0)


def _furnish_keel(b: ArenaArea, rng: random.Random) -> None:
    y = BF
    # ---- the sailmaker's loft: the cutting table under its spread of
    # cloth, the bolts of fabric
    x0, x1 = LOFT
    stamp(b, fx.table(7.0, 3.4, "#a08a64", "#6a5a44"), (x0 + x1) / 2.0, -9.4, y)
    b.box([(x0 + x1) / 2.0, y + TABLE_TOP + 0.03, -9.4], [6.6, 0.06, 3.0], FABRIC, collide=False)
    for k in range(4):
        b.box([x0 + 1.6 + k * 2.2, y + 0.8, -12.0], [1.6, 1.6, 1.6], FABRIC if k % 2 else SILVER)
    # ---- the spares store: racks of parts, a spare propeller blade
    stamp(b, fx.shelf_unit(8.0, 2, 1.6, "#8a8e96"), (x0 + x1) / 2.0, 12.1, y, 2)
    for k in range(3):
        b.box([x0 + 2.0 + k * 3.0, y + 0.3 + 3.4 + 0.3 + 0.7, 12.1], [1.6, 1.4, 1.2], "#6a4a2a")
    b.box([x0 + 1.0, y + 0.3, 7.0], [1.2, 0.6, 6.0], WALNUT)                     # the blade, on blocks
    b.box([x0 + 1.0, y + 0.8, 7.0], [0.9, 0.4, 5.6], "#8a6a44")
    # ---- the radio room: the transmitters and the receivers
    ry = KEEL[0.86]
    for k in range(3):
        b.box([RADIO[0] + 1.6 + k * 2.6, ry + 2.6, 11.2], [2.2, 5.2, 1.4], "#3a3e44")
        b.box([RADIO[0] + 1.6 + k * 2.6, ry + 3.4, 10.47], [1.8, 2.4, 0.06], "#c8c0a8", collide=False,
              decal="airship_dial")
    stamp(b, fx.table(5.0, 2.0, WALNUT, WALNUT), (RADIO[0] + RADIO[1]) / 2.0, 8.0, ry)
    # ---- the freight room: crates, a motor car going to Milan, the crate
    # that moves
    for k, (x, z) in enumerate(((85.4, -10.8), (87.6, -10.8), (85.4, -8.6))):
        b.box([x, ry + 1.0, z], [2.0, 2.0, 2.0], "#8a6a44")
        b.box([x, ry + 1.0, z], [2.1, 0.3, 2.1], "#5a4a3a")
    b.box([89.4, ry + 1.2, -9.0], [4.6, 1.4, 2.4], "#7a1a24")                        # the car
    b.box([89.6, ry + 2.4, -9.0], [2.6, 1.0, 2.2], "#7a1a24")
    for wx in (88.0, 90.8):
        for wz in (-10.2, -7.8):
            b.cyl([wx, ry + 0.5, wz], [1.0, 1.0, 0.4], "#1a1a1e")
    # ---- the mooring room: the winch's frame, the coiled lines
    my = KEEL[0.8]
    for z in (-4.4, 4.4):
        b.box([97.0, my + 1.6, z], [2.0, 3.2, 0.6], IRON)
    for x, z in ((95.4, -3.0), (98.6, 3.0)):
        b.cyl([x, my + 0.4, z], [1.8, 0.8, 1.8], "#c8b888")
    # ---- the bays: fuel tanks and ballast across from the towers
    for bx0, sign in ((FORE_BAY[0], -1.0), (EMPTY_CELL[0], 1.0)):
        for k in range(3):
            x = bx0 + 4.0 + k * 5.0
            b.cyl([x, y + 2.2, sign * 9.0], [3.6, 4.4, 3.6], "#8a8e96" if k % 2 else "#a8acb4", material="metal")
            b.box([x, y + 0.3, sign * 9.0], [3.8, 0.6, 3.8], ALU_DARK, material="metal")
        b.box([bx0 + 16.0, y + 1.2, sign * 12.6], [1.0, 2.4, 1.0], LINE_RED)
    # ---- the Empty Cell: the patching scaffold from the tower to the far
    # ledge, and up on that ledge the stowaway's nest
    sx0 = CELL_TOWER
    slab(b, (sx0, sx0 + 6.0, -3.4, 21.0), AF, 0.8, ALU, material="metal")
    covering(b, (sx0, sx0 + 6.0, -3.4, 21.0), AF, "#7a808a", "rivets")
    _rail(b, "z", sx0 + 5.7, -3.4, 21.0, AF, ALU_DARK, cap=CHROME)
    nest_x = sx0 + 10.0
    b.box([nest_x, AF + 0.2, 23.4], [4.0, 0.4, 3.0], "#8a5a4a")
    b.box([nest_x - 2.6, AF + 0.9, 24.2], [1.6, 1.8, 1.6], "#8a6a44")
    b.box([nest_x + 2.6, AF + 0.5, 22.6], [1.0, 1.0, 1.0], "#6a4a2a")


# ===================================================================== rigs
def _rigs(b: ArenaArea) -> None:
    """Everything aboard that moves (static/js/worlds/whodunit/airship.js
    and the world's own kinds)."""
    x1 = CAR[1]
    nose = x1 + 3.0
    # ---- the engines: the propellers, the diesels and their mechanics
    for e0, e1 in (ENG_FORE, ENG_AFT):
        cx0 = e0 - 3.0
        for sz in (-1.0, 1.0):
            rig(b, "airship_prop", cx0 - 1.3, 8.7, sz * 44.0, 0.0, r=6.4, seed=int(cx0) + int(sz))
            rig(b, "airship_engine", cx0 + 5.5, BF + 5.4, sz * 45.5, 0.0, side=sz, seed=int(cx0))
    # ---- the sky going by: cloud banks below, alongside and above; the
    # geese; the biplane that comes to look; the ship's shadow on the clouds
    rig(b, "airship_clouds", 0.0, -70.0, 0.0, 0.0, n=14, spread=560.0, lo=-86.0, hi=-58.0, gap=70.0, speed=18.0)
    rig(b, "airship_clouds", 0.0, 34.0, 0.0, 0.0, n=8, spread=560.0, lo=0.0, hi=70.0, gap=150.0, speed=26.0,
        seed=7)
    rig(b, "airship_clouds", 0.0, 150.0, 0.0, 0.0, n=6, spread=600.0, lo=130.0, hi=190.0, gap=0.0, speed=9.0,
        seed=13, thin=1)
    rig(b, "airship_geese", 0.0, 46.0, 0.0, 0.0, r=230.0, n=9)
    rig(b, "airship_biplane", 0.0, 52.0, 0.0, 0.0, r=210.0)
    rig(b, "airship_shadow", 0.0, -89.85, 0.0, 0.0, len=268.0, w=62.0)
    lights = [(-140.0, 34.0, 46.4), (-140.0, 34.0, -46.4), (-140.0, 92.4, 0.0), (-140.0, -24.4, 0.0),
              (117.8, 34.0, 0.0), (nose + 0.4, -5.0, 0.0)]
    rig(b, "airship_navlights", 0.0, 34.0, 0.0, 0.0, pts=lights)
    rig(b, "airship_rudder", -151.0, 34.0, 0.0, 0.0)
    rig(b, "airship_pennant", -146.0, 92.0, 0.0, 0.0)
    # ---- the bridge: the helm, the elevator wheel, the telegraphs; the
    # captain at the windows
    # (the helmsman behind his wheel looks ahead out of the nose; the
    # elevator man at his, out to port)
    rig(b, "airship_wheel", nose - 2.4, CF + 3.6, 0.0, math.pi / 2.0, crew=1, hub=3.6)
    rig(b, "airship_wheel", x1 - 3.0, CF + 3.2, -7.6, math.pi, crew=1, hub=3.2)
    rig(b, "airship_telegraph", x1 - 7.0, CF + 4.7, 7.8, 0.0, n=4, dx=1.3)
    rig(b, "wd_npc", x1 - 1.0, CF, 4.6, math.pi / 2.0, act="watch", look="captain", seed=3)
    # ---- the passengers' decks
    rig(b, "airship_piano", -46.3, AF, 6.2, math.pi / 2.0)
    for x, z, y in ((-42.0, 9.0, AC), (-29.0, -9.0, AC), (-44.0, 9.0, BC), (-27.4, 8.0, BC), (-10.0, 0.0, AC)):
        rig(b, "airship_pendant", x, y, z, 0.0, drop=2.6 if y == BC else 3.4, big=1 if x == -10.0 else 0)
    rig(b, "airship_glasses", -27.4, BF + 3.4, 11.2, 0.0)
    rig(b, "wd_walker", -36.0, AF, -9.0, 0.0, look="waiter", carry="tray", speed=5.0, pause=2.5,
        path=[(-36.0, AF, -9.0), (-23.6, AF, -9.0), (-23.6, AF, -11.0), (-36.0, AF, -11.0)])
    rig(b, "wd_walker", -46.0, AF, 20.2, 0.0, look="waiter", carry="tray", speed=6.0, pause=4.0, seed=2,
        path=[(-46.0, AF, 20.2), (24.0, AF, 20.2), (-46.0, AF, 20.2)])
    rig(b, "wd_walker", -48.0, BF, -1.0, 0.0, look="porter", carry="suitcase", speed=5.0, pause=3.0, seed=5,
        path=[(-48.0, BF, -1.0), (-23.0, BF, -1.0), (-48.0, BF, -1.0)])
    rig(b, "wd_npc", -36.8, BF, -9.95, math.pi, act="chop", look="chef", seed=1)        # at the worktop
    rig(b, "wd_npc", -27.4, BF, 12.9, math.pi, act="shake", look="waiter", top=3.4, seed=4)
    rig(b, "wd_npc", -26.0, AF, 24.4, 0.0, act="wave", look="lady", seed=6)
    rig(b, "wd_npc", 10.0, AF, -24.4, math.pi, act="photo", look="gent", seed=8)
    rig(b, "wd_npc", 0.6, BF, 12.7, math.pi, act="stand", look="skeleton", seed=9)
    rig(b, "wd_smoke", -45.3, BF + 2.5, 7.0, 0.0, n=6, rise=6.0, spread=0.8, size=1.0, colour="#c8c0b8", a=0.35)
    rig(b, "wd_smoke", -48.2, BF + 3.6, -12.6, 0.0, n=7, rise=7.0, spread=1.0, size=1.4, colour="#f0f0f0", a=0.3,
        seed=3)
    rig(b, "wd_clock", HALL[1] - H - 0.06, AF + 7.4, 10.0, -math.pi / 2.0, r=1.6)
    rig(b, "wd_candles", -26.0, AF + 3.05, -9.0, 0.0,
        pts=[(x, AF + 3.05, z) for x, z in DINING_TABLES])
    # ---- the keel, the bays, the cells
    rig(b, "airship_radio", (RADIO[0] + RADIO[1]) / 2.0, KEEL[0.86], 8.0, 0.0)
    rig(b, "airship_bearcrate", 85.4, KEEL[0.86] + 2.0, -8.6, 0.0)
    rig(b, "airship_winch", 97.0, KEEL[0.8] + 2.6, 0.0, 0.0)
    rig(b, "airship_sailmaker", -68.0, BF, -6.6, math.pi)
    rig(b, "airship_stowaway", CELL_TOWER + 10.0, AF + 0.4, 23.4, -math.pi / 2.0)
    rig(b, "airship_slackcell", -85.0, 62.0, 12.0, 0.0, w=20.0, drop=38.0)
    for x0, x1_ in (FORE_BAY, EMPTY_CELL):
        rig(b, "airship_cells", (x0 + x1_) / 2.0, 34.0, 0.0, 0.0, x0=x0, x1=x1_)
        rig(b, "airship_truss", (x0 + x1_) / 2.0, 34.0, 0.0, 0.0, x0=x0, x1=x1_)
    rig(b, "airship_gasbags", 0.0, GF, 0.0, 0.0, x0=-74.0, x1=42.0)
    rig(b, "airship_lookout", -17.0, TOP + 1.0, 0.0, math.pi / 2.0)
    rig(b, "airship_wheel", STATION[0] + 1.2, SF + 3.8, -6.4, math.pi / 2.0, crew=0)


# ===================================================================== marks
def _meta(b: ArenaArea, towers: Sequence) -> None:
    # ---- the guests come aboard along the promenades and in the hall
    for x in (-38.0, -26.0, -14.0, -2.0, 10.0, 22.0):
        for sz in (-1.0, 1.0):
            b.team_spawn("start", x, AF, sz * 20.6, yaw=1.5708)
    for x, z in ((-12.0, 8.5), (-12.0, -8.5), (-4.0, 9.6), (-4.0, -9.6)):
        b.team_spawn("start", x, AF, z, yaw=1.5708)
    snap = dict(snap=True)
    # A-deck
    room(b, "the dining salon", -30.0, AF, -9.0, [(-41.0, -15.8), (-33.0, -2.4), (-24.0, -9.4)], **snap)
    room(b, "the servery", -42.0, AF, -9.0, [(-40.0, -6.4)], **snap)
    room(b, "the lounge", -40.0, AF, 8.0, [(-48.6, 2.0), (-36.0, 16.4), (-44.0, 12.0)], **snap)
    room(b, "the writing room", -28.0, AF, 9.0, [(-31.0, 6.0), (-24.4, 12.0)], **snap)
    room(b, "the grand stair", -10.0, AF, 9.0, [(-20.4, -8.0), (0.0, -12.6), (-4.0, 15.4)], **snap)
    room(b, "the port promenade", -20.0, AF, -20.4, [(-38.0, -20.4), (10.0, -20.4), (25.0, -21.6)], **snap)
    room(b, "the starboard promenade", -14.0, AF, 20.4, [(-26.0, 20.4), (6.0, 20.4), (-47.0, 21.4)], **snap)
    room(b, "the cabin corridor", 5.8, AF, 0.0, [(25.6, 0.0)], **snap)
    room(b, "the cross passage", 12.5, AF, 9.0, [(12.4, -13.0), (19.0, -8.0)], **snap)
    cabins = {(0, 1.0, 0): "the Colonel's cabin", (0, 1.0, 1): "the Baroness's cabin",
              (0, -1.0, 0): "the Professor's cabin", (0, -1.0, 1): "the film star's cabin",
              (1, 1.0, 0): "the Bridal Suite", (1, 1.0, 1): "the banker's cabin",
              (1, -1.0, 0): "the novelist's cabin", (1, -1.0, 1): "the inventor's cabin"}
    for (blk, sz, k), name in cabins.items():
        x0, x1 = (CAB_A, CAB_B)[blk]
        lo, hi = x0 + H, (x1 - H if x1 < PX1 else x1)
        za, zb = ((3.0 + P, 10.6 - H), (10.6 + H, PROM))[k]
        door = sz * za if k == 0 else sz * zb
        z = door - sz * 1.6 if k == 1 else door + sz * 1.6
        room(b, name, (lo + hi) / 2.0, AF, z, [((lo + hi) / 2.0 + 1.0, z)] if (blk + k) % 2 == 0 else [], **snap)
    # B-deck
    room(b, "the galley", -42.0, BF, -7.0, [(-36.4, -5.6), (-40.0, -9.0)], **snap)
    room(b, "the officers' mess", -28.0, BF, -5.8, [(-29.0, -5.2)], **snap)
    room(b, "the purser's office", -16.0, BF, -11.6, [(-12.8, -10.6)], **snap)
    room(b, "the linen room", -4.0, BF, -10.8, [(0.6, -12.6)], **snap)
    room(b, "the mail room", 8.4, BF, -5.6, [(3.4, -6.0)], **snap)
    room(b, "the crew mess", 22.0, BF, -5.6, [(27.0, -6.0)], **snap)
    room(b, "the smoking room", -44.0, BF, 9.6, [(-38.4, 5.4)], **snap)
    b.mark("clue", -43.0, BF + 1.0, 17.0)
    room(b, "the airlock", -34.0, BF, 9.0, [], **snap)
    room(b, "the bar", -27.0, BF, 6.4, [(-23.6, 5.0)], **snap)
    room(b, "the shower room", -17.4, BF, 11.8, [], **snap)
    room(b, "the ship's surgery", -3.4, BF, 11.4, [(-10.6, 10.4)], **snap)
    room(b, "the luggage hold", 8.4, BF, 7.4, [(4.0, 8.6)], **snap)
    room(b, "the steward's pantry", 24.9, BF, 7.4, [(23.0, 9.0)], **snap)
    room(b, "the stair foyer", -10.0, BF, 6.6, [(-20.2, -6.0), (0.4, 6.4)], **snap)
    # the keel, its rooms, the bays
    room(b, "the keel corridor", 36.0, BF, 0.0, [(43.0, 0.0), (-52.0, 0.0), (64.0, -6.0)], **snap)
    room(b, "the aft keel", -66.0, BF, 0.0, [(-99.0, 0.0), (-104.0, 0.0)], **snap)
    room(b, "the sailmaker's loft", -68.0, BF, -5.0, [(-71.6, -12.0)], **snap)
    room(b, "the spares store", -68.0, BF, 8.0, [(-64.0, 5.0)], **snap)
    room(b, "the Fore Bay", 51.0, BF, -4.6, [(58.0, -6.0), (44.0, 12.6)], **snap)
    room(b, "the Fore Bay's tower", 58.0, 24.0, 9.4, [], **snap)
    b.mark("roam", 58.0, 42.0, 9.4)
    b.mark("clue", 58.4, 42.0, 13.0)
    b.mark("clue", 41.0, 52.0, 12.6)
    room(b, "the Empty Cell", -85.0, BF, -4.6, [(-80.0, 4.6), (-94.0, 2.0)], **snap)
    room(b, "the patching scaffold", -93.0, AF, 9.0, [(-93.0, 18.0)], **snap)
    room(b, "the stowaway's ledge", -80.0, AF, 23.2, [(-90.0, 23.2)], **snap)
    room(b, "the Empty Cell's tower", -77.0, 24.0, -9.4, [], **snap)
    b.mark("roam", -77.0, 42.0, -9.4)
    b.mark("clue", -76.6, 42.0, -13.0)
    b.mark("clue", -93.0, 52.0, -12.6)
    room(b, "the axial gangway", -20.0, GF, 0.0, [(-36.0, -5.0), (16.0, 5.0), (76.0, -5.0), (-62.0, 5.0)], **snap)
    room(b, "the gas valve station", -101.0, GF, 0.0, [(94.0, 0.0)], **snap)
    room(b, "the companionway", 68.0, BF, 6.0, [(74.0, -6.0)], **snap)
    room(b, "the bridge", 79.0, CF, -4.0, [(83.4, 4.0)], **snap)
    room(b, "the navigation room", 58.6, CF, 2.0, [(58.6, -8.6), (70.0, 7.6)], **snap)
    room(b, "the radio room", 88.0, KEEL[0.86], 6.0, [(85.0, 5.0)], **snap)
    room(b, "the freight room", 88.0, KEEL[0.86], -5.6, [(91.2, -5.0)], **snap)
    room(b, "the mooring room", 97.0, KEEL[0.8], 0.0, [(95.0, 4.0)], **snap)
    room(b, "the steering station", -125.6, SF, 3.6, [(-127.6, -6.0), (-116.0, 5.6)], **snap)
    for e0, e1, name in ((ENG_FORE[0], ENG_FORE[1], "fore"), (ENG_AFT[0], ENG_AFT[1], "aft")):
        cx0, cx1 = e0 - 3.0, e1 + 3.0
        for sz, side in ((-1.0, "port"), (1.0, "starboard")):
            room(b, "the %s %s engine car" % (side, name), cx1 - 2.4, BF + 1.0, sz * 41.0,
                 [(cx0 + 2.0, sz * 40.0)], **snap)
            room(b, "the %s %s catwalk" % (side, name), (e0 + e1) / 2.0, BF + 1.0, sz * 30.0,
                 [((e0 + e1) / 2.0, sz * 34.0)], roam=False)
    # the top of the hull
    room(b, "the dorsal walk", 30.0, TOP, 0.0, [(56.0, 0.0), (-60.0, 0.0)])
    for x in (78.0, -104.0):
        b.mark("clue", x, top_at(x), 0.0)
    room(b, "the lookout", -16.0, TOP + 1.0, 0.0, [(-19.0, 3.0)], **snap)
    # ---- every staircase, both ends
    gx0, gx1, _, _ = GRAND
    stair(b, (gx0 - 1.8, BF, 0.0), (gx1 + 1.6, AF, 0.0))
    cx0, cx1, cz0, cz1 = CREW
    stair(b, ((cx0 + cx1) / 2.0, BF, 1.6), ((cx0 + cx1) / 2.0, AF, cz1 + 1.6))
    sx0, sx1 = CAR_STAIR
    stair(b, (sx0 - 1.6, CF, 0.0), (sx1 + 1.6, KEEL[0.92], 0.0))
    tx0, tx1 = STEER_STAIR
    stair(b, (tx0 - 1.8, SF, 0.0), (tx1 + 1.2, KEEL[0.9], 0.0))
    for low, high in towers:
        stair(b, low, high)
    # ---- the spectators' shots
    b.camera(-40.0, 70.0, 210.0, -10.0, 30.0, 0.0)
    b.camera(190.0, 40.0, -90.0, 40.0, 30.0, 0.0)
    b.camera(-10.0, 140.0, 40.0, 0.0, 40.0, 0.0)
    shelter = [(PX0, PX1, -27.5, 27.5, BF - 0.5, AC + 0.5), (28.0, 38.0, -12.0, 12.0, BF - 0.5, BF + 9.0),
               (-74.0, PX0, -14.0, 14.0, BF - 0.5, BF + 9.0), (-131.0, -96.0, -9.0, 9.0, SF - 1.0, 15.0),
               (60.0, 101.0, -13.0, 13.0, BF - 0.5, 18.0), (CAR[0], CAR[1] + 3.0, -10.5, 10.5, CF - 1.0, 0.5),
               (GANG[0], EMPTY_CELL[0], -7.5, 7.5, GF - 1.0, GC + 1.0),
               (EMPTY_CELL[1], FORE_BAY[0], -7.5, 7.5, GF - 1.0, GC + 1.0),
               (FORE_BAY[1], GANG[1], -7.5, 7.5, GF - 1.0, GC + 1.0)]
    for e0, e1 in (ENG_FORE, ENG_AFT):
        for sz in (-1.0, 1.0):
            za, zb = sorted((sz * 38.0, sz * 50.0))
            shelter.append((e0 - 3.0, e1 + 3.0, za, zb, BF, 13.0))
    b.extra.update({
        "accent": "#9fd8ff", "twist": "turbulence", "twist_every": [34.0, 48.0], "twist_for": 14.0,
        "twist_warn": 6.0, "round_seconds": 190.0, "fall_y": -30.0, "fall_what": "a fall into the clouds",
        "shelter": [_wbox(b, *box) for box in shelter],
    })


def build(b: ArenaArea) -> None:
    rng = random.Random(1936)
    b.void = True
    _sky(b, rng)
    _hull(b)
    walls = _walls()
    walls.build(b)
    _decks(b, walls)
    _keel(b)
    _keel_rooms(b)
    _gangway(b)
    towers = _bay(b, FORE_BAY[0], FORE_BAY[1], 1.0, aft_holes=[(SECRET[2], SECRET[3], AF, AF + 7.4)])
    towers += _bay(b, EMPTY_CELL[0], EMPTY_CELL[1], -1.0)
    _hatch_room(b)
    _car(b)
    _engines(b)
    _dorsal(b)
    _fins(b)
    _letters(b)
    _furnish_a(b)
    _furnish_b(b, rng)
    _furnish_keel(b, rng)
    _rigs(b)
    _meta(b, towers)
