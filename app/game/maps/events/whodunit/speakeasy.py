"""The Blue Parrot -- a speakeasy under a barbershop on Halsted Street,
Chicago, on a wet night in 1927.

Layout (north is -z; the street is to the south, +z)::

    z -56 ................ the ALLEY: the fire escape, the delivery door ..........
    z -30 +====================================================+===============+
          | LOADING ROOM  | HALL (main  | BACK ROOM (the closet  |  the CHINESE  |
          | (the service  |  stair up)  |  that is a stair down) |  LAUNDRY      |
          |  stair down)  |             |                        |  (its cellar, |
    z  -3 +---------------+             +------------------------+   the tunnel) |
          | ROSSI'S CIGARS|             |  SAL'S BARBERSHOP      |               |
    z  17 +======= the street door =====+======= the window =====+===============+
          the STREET: the pavement, the streetcar tracks, the paddy wagon

Below (-15) is the Blue Parrot itself: the club two storeys high, the
bandstand, the dance floor and the mirror ball, the long bar, the balcony
(-7) round two sides of it; the vestibule at the foot of the barbershop's
hidden stair (knock, and say Joe sent you), the kitchen, the wine cellar and
the tunnel through to the laundry's cellar next door.  Up the main stair:
the gaming parlor, Big Lou's office and the counting room (12); the
lookout, the gin room, the singer's room and Lou's apartment (23); the roof
with its water tower and pigeons (34), and the fire escape down to the
alley.

The twist is the raid: a whistle, then the cops' flashlights sweep the club
and the parlor, and anybody caught in one goes in the paddy wagon until it
is over.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import (ArenaArea, Surfaces, backdrop, carve, flight, ground, letters, perimeter, rect, slab)
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, BLACK, C, K, R, S, WHITE, place, stamp
from ..prop_panic.furniture import COUNTER_TOP, TABLE_TOP
from ..prop_panic.rooms import DECAL_TILE, covering, interior, skirt, tiled
from .common import (Walls, ceiling, chandelier, clear_spot, flat_lamp, flight_rail, hang, paint_room, rail,
                     rail_gaps, rig, room, stair, wall_pic)

HALF = (80.0, 72.0)
SKY = {"top": "#06080f", "horizon": "#1e2236", "sun": [0.3, 0.5, -0.4], "clouds": 0.95,
       "tint": "#b8c0e0"}
AMBIENT = "#4a4e66"
GROUND = "#2a2c34"
FOG = 420.0

# ------------------------------------------------------------------ palette
BRICK = "#7a3a2c"
BRICK_DARK = "#5a2a20"
STONE = "#8a8478"
TEAL = "#1e6a6a"           # the Parrot's own colour
TEAL_DARK = "#124848"
GOLD = "#d8a838"
BRASS = "#c89a3a"
CHROME = "#d8dce4"
MAHOGANY = "#5a2a1a"
WALNUT = "#6a4428"
CREAM = "#efe4c8"
PLASTER = "#d8ccb0"
BLACK_LAC = "#1a1a1e"
RED_VELVET = "#8a1a24"
GREEN_FELT = "#2a6a3a"
TILE_W = "#e8e8e0"
WET = "#2e3038"            # the street under the rain
PAVE = "#5a5a60"
IRON = "#2a2a30"
LAMP = "#ffd88a"
NEON_PINK = "#ff4aa8"
NEON_TEAL = "#4affe0"

# ----------------------------------------------------------------- levels
T, P = 1.0, 0.6            # brick walls, partitions
H = P / 2.0
CL = -15.0                 # the club's floor
BAL = -7.0                 # its balcony
CC = 0.4                   # the club's ceiling (the ground floor's slab under it)
GF, F1, F2, ROOF = 1.0, 12.0, 23.0, 34.0
C0, C1, C2 = F1 - 0.6, F2 - 0.6, ROOF - 0.6
DOOR = 8.0

X0, X1, Z0, Z1 = -40.0, 30.0, -30.0, 18.0        # the Parrot's building
LX0, LX1 = 31.0, 54.0                              # the laundry next door
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
XH0, XH1 = -7.0, 5.0       # the hall's walls (its stair between)
XB = 16.0                  # downstairs east: the back room | the hidden stair's closet
ZM = -3.0                  # the front rooms | the back rooms
CLUB_X1 = 10.0             # the club | the vestibule, the kitchen, the wine cellar
BAL_Z = 10.0               # the balcony along the south wall (z 10 .. 17)
BAL_X = 3.0                # and down the east side (x 3 .. 10)
STAGE = (-39.0, -29.0, -8.0, 8.0)                  # the bandstand
STAGE_Y = CL + 1.6
DANCE = (-26.0, -8.0, -12.0, 0.0)
BAR = (-26.0, -6.0, -23.6, -22.0)                  # the bar's counter (z0, z1 its front)
# stairs
HID_A = (16.5, 22.5)       # the hidden stair: lane A (the lower flight) ...
HID_B = (22.5, 28.5)       # ... lane B (the upper), the landing at z -27 .. -21
HID_Z = (-29.0, -21.0, -13.0)                      # landing z0, z1; the flights' far ends
SVC = (-39.0, -27.0)       # the service stair's lanes' x (A -39..-33, B -33..-27)
SVC_Z = (-29.0, -22.6, -14.6)                      # its landing, its flights' far ends
HALL_A = (-6.7, -1.0)      # the main stair: lane A ...
HALL_B = (-1.0, 4.7)       # ... lane B
HALL_Z = (-17.0, -5.0)     # its flights run between these
BAL_STAIRS = ((-27.0, -21.0, 10.0), (-21.4, -15.4, 3.0))  # club floor up to the balcony
FE_X = (-30.0, -18.0)      # the fire escape's flights (x), landings either end
FE_L = 7.0                 # its landings' length
FE_A = (-35.4, -30.0)      # its lanes (z): A against the wall ...
FE_B = (-40.8, -35.4)      # ... and B outside it
WAGON = (-24.0, -10.0, 27.4, 35.0)                 # the paddy wagon at the kerb
TRACK_Z = 43.0             # the streetcar's track (its rails 2 either side)
LFS = (47.0, 53.0, -42.0, -30.0)                    # the laundry's iron stair: x, its foot z, top z
HID_WELL = (HID_B[0], X1 - T, Z0 + T, HID_Z[2])     # the wells in the ground floor
SVC_WELL = (SVC[0], SVC[0] + 6.0, SVC_Z[1] - 4.0, SVC_Z[2])
LAU_WELL = (47.0, 53.0, -27.0, -15.0)
EL_Z = (-66.0, -60.0)      # the elevated railway behind the alley
EL_Y = 21.0                # its deck's top
BOOTHS = (-35.0, -13.5, -6.0, 4.0)                  # the booths under the south balcony
UPPER_WINDOWS = (-36.0, -28.0, -20.0, -12.0, -3.0, 8.0, 16.0, 24.0)    # the front's windows, upstairs
TABLES = ((-2.0, -10.0), (-2.0, -2.5), (-4.0, 5.0), (-11.0, 7.0))


def _w(b: ArenaArea, x: float, y: float, z: float) -> List[float]:
    return b.at(x, y, z)


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(MAHOGANY, IRON)
    w.proud = 0.08
    w.trim_from_door = True
    dg = lambda a, c, y=GF, h=DOOR: (a, c, y, y + h, "door")              # noqa: E731
    win = lambda a, c, y0, y1: (a, c, y0, y1, "win")                    # noqa: E731
    top = ROOF + 3.0
    # ---- the street front: the cigar store, the hall's door, the barbershop
    # and its window; windows up the floors above
    front = [dg(-34.0, -28.6), win(-24.0, -12.0, GF + 2.0, GF + 8.0), dg(-4.2, 1.8, h=DOOR + 1.0),
             dg(7.4, 12.8), win(15.0, 27.0, GF + 1.6, GF + 8.4)]
    for y0 in (F1, F2):
        front += [win(x, x + 4.0, y0 + 2.5, y0 + 8.0) for x in UPPER_WINDOWS]
    w.add("x", Z1 - T / 2.0, X0, X1, CL, top, BRICK, front, t=T, out=1)
    # ---- the alley side: the loading door, the hall's back door; the fire
    # escape's doors at its landings
    fx0, fx1 = FE_X
    back = [dg(-26.0, -20.6), dg(-4.2, 1.8), dg(fx0 - FE_L + 0.6, fx0 - 0.6, F1),
            dg(fx1 + 0.6, fx1 + FE_L - 0.6, F2), (fx0 - FE_L + 0.4, fx0 - 0.4, ROOF, top, "open")]
    for y0 in (F1, F2):
        back += [win(x, x + 4.0, y0 + 2.5, y0 + 8.0) for x in (-26.0, 8.0, 16.0, 24.0)]
    w.add("x", Z0 + T / 2.0, X0, X1, CL, top, BRICK, back, t=T, out=-1)
    w.add("z", X0 + T / 2.0, Z0 + T, Z1 - T, CL, top, BRICK_DARK, t=T, out=-1)
    # the party wall with the laundry: the tunnel through it under the
    # street, Big Lou's window-door out onto the laundry's roof
    w.add("z", X1 - T / 2.0, Z0 + T, Z1 - T, CL, top, BRICK_DARK,
          [dg(8.0, 13.4, CL, 6.4), dg(4.0, 9.4, F1)], t=T, out=1)
    # ---- the laundry next door, its front and its back, its far wall
    w.add("x", Z1 - T / 2.0, X1, LX1, CL, F1 + 3.0, "#8a5a3a",
          [dg(36.0, 41.4), win(43.0, 51.0, GF + 2.0, GF + 8.0)], t=T, out=1)
    w.add("x", Z0 + T / 2.0, X1, LX1, CL, F1 + 3.0, "#8a5a3a",
          [dg(33.0, 38.4), (LFS[0] + 0.05, LFS[1] - 0.05, F1, F1 + 3.0, "open")], t=T, out=-1)
    w.add("z", LX1 - T / 2.0, Z0 + T, Z1 - T, CL, F1 + 3.0, "#6a4a32", t=T, out=1)
    # ---- the basement: the club | the vestibule, the kitchen, the cellar
    w.add("z", CLUB_X1, Z0 + T, Z1 - T, CL, CC, PLASTER,
          [dg(-24.0, -18.6, CL, 6.4), dg(-6.0, -0.6, CL, 6.4), dg(8.0, 13.4, CL, 6.4)])
    w.add("x", -9.0, CLUB_X1 + H, X1 - T, CL, CC, PLASTER)
    w.add("x", 4.0, CLUB_X1 + H, X1 - T, CL, CC, PLASTER, [dg(23.4, 28.8, CL, 6.4)])
    # the laundry: its shop | its wash house
    w.add("x", ZM, X1, LX1 - T, GF, F1 - 0.6, "#c8b898", [dg(33.0, 38.4)])
    # ---- the hall, up all three floors (a wall a floor, each standing on
    # the slab under it) and the stair hut over them
    for x, per in ((XH0, ((GF, (5.0, 10.4), (-24.0, -18.6)), (F1, (5.0, 10.4), (-28.0, -22.6)),
                          (F2, (5.0, 10.4), (-22.6, -17.2)))),
                   (XH1, ((GF, (5.0, 10.4), (-24.0, -18.6)), (F1, (5.0, 10.4), (-22.6, -17.2)),
                          (F2, (5.0, 10.4), (-28.0, -22.6))))):
        for y0, d0, d1 in per:
            w.add("z", x, Z0 + T, Z1 - T, y0, y0 + 10.4, PLASTER, [dg(d0[0], d0[1], y0), dg(d1[0], d1[1], y0)])
    # ground floor: the cigar store | the loading room; the barbershop | the
    # back room; the closet round the hidden stair
    w.add("x", ZM, X0 + T, XH0 - H, GF, F1 - 0.6, PLASTER, [dg(-36.0, -30.6)])
    w.add("x", ZM, XH1 + H, X1 - T, GF, F1 - 0.6, PLASTER, [dg(10.0, 15.4)])
    w.add("z", HID_B[0] - H, Z0 + T, ZM - H, GF, F1 - 0.6, PLASTER, [dg(-11.0, -5.6)])
    # first floor: the office | the counting room
    w.add("x", ZM, XH1 + H, X1 - T, F1, F2 - 0.6, "#6a4a3a", [dg(10.0, 15.4, F1)])
    # second floor: the lookout | the gin room; the apartment | the singer's
    w.add("x", ZM, X0 + T, XH0 - H, F2, ROOF - 0.6, PLASTER)
    w.add("x", ZM, XH1 + H, X1 - T, F2, ROOF - 0.6, "#e8c8c8", [dg(16.0, 21.4, F2)])
    # the stair hut on the roof
    for x in (HALL_A[0] - H, HALL_A[1] + H):
        w.add("z", x, -22.0, -4.0, ROOF, ROOF + 9.0, BRICK)
    w.add("x", -22.0 + H, HALL_A[0], HALL_A[1], ROOF, ROOF + 9.0, BRICK)
    w.add("x", -4.0 - H, HALL_A[0], HALL_A[1], ROOF, ROOF + 9.0, BRICK,
          [(HALL_A[0] + 0.05, HALL_A[1] - 0.05, ROOF, ROOF + DOOR, "open")])
    return w


# ================================================================ the floors
def _slabs(b: ArenaArea) -> None:
    """The basement's floor under both buildings, the floors over it, the
    wells for the stairs, the balcony, the roofs and their parapets."""
    slab(b, (X0, LX1, Z0, Z1), CL, 1.2, "#4a4440")
    # the ground floor: the club's ceiling; the wells of the hidden stair,
    # the service stair, the laundry's stair
    gf_holes = [HID_WELL, SVC_WELL, LAU_WELL]
    for piece in carve((X0 + T, X1 - T, Z0 + T, Z1 - T), gf_holes[:2]):
        slab(b, piece, GF, 0.6, "#5a4a3a")
    for piece in carve((X1, LX1 - T, Z0 + T, Z1 - T), gf_holes[2:]):
        slab(b, piece, GF, 0.6, "#5a4a3a")
    # the floors above, the hall's wells in them; the laundry's flat roof
    for y, hole in ((F1, WELL_F1), (F2, WELL_F2), (ROOF, WELL_RF)):
        for piece in carve((X0 + T, X1 - T, Z0 + T, Z1 - T), [hole]):
            slab(b, piece, y, 0.6, "#5a4a3a" if y < ROOF else "#4a4a50")
    slab(b, (X1, LX1 - T, Z0 + T, Z1 - T), F1, 0.6, "#4a4a50")
    # the club's balcony, south and east
    slab(b, (X0 + T, CLUB_X1 - H, BAL_Z, Z1 - T), BAL, 0.8, MAHOGANY)
    slab(b, (BAL_X, CLUB_X1 - H, -22.0, BAL_Z), BAL, 0.8, MAHOGANY)
    # the bandstand
    sx0, sx1, sz0, sz1 = STAGE
    b.box([(sx0 + sx1) / 2.0, (CL + STAGE_Y) / 2.0, (sz0 + sz1) / 2.0], [sx1 - sx0, STAGE_Y - CL, sz1 - sz0],
          "#3a1a14")
    # the stair hut's roof
    slab(b, (HALL_A[0] - P, HALL_A[1] + P, -22.0, -4.0), ROOF + 9.6, 0.6, "#4a4a50")


# ================================================================ the stairs
def open_flight(b: ArenaArea, axis: str, near: float, far: float, lo: float, hi: float, y_near: float,
                y_far: float, colour: str, rise: float = 2.0, thick: float = 0.6) -> None:
    """An open stair (an iron fire escape's): kit.flight's treads, but each
    one a plate with the air under it."""
    steps = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(steps):
        a, c = near + run * i, near + run * (i + 1)
        top = y_near + dy * (i + 1)
        if axis == "x":
            b.box([(a + c) / 2.0, top - thick / 2.0, (lo + hi) / 2.0], [abs(c - a), thick, hi - lo], colour,
                  material="metal")
        else:
            b.box([(lo + hi) / 2.0, top - thick / 2.0, (a + c) / 2.0], [hi - lo, thick, abs(c - a)], colour,
                  material="metal")


def _switchback(b: ArenaArea, lane_a: Tuple[float, float], lane_b: Tuple[float, float], zs: Tuple[float, ...],
                y0: float, y1: float, colour: str, rail_colour: str, open_x: float) -> None:
    """Two flights along z with a landing at one end: lane A up from ``y0``
    at z = zs[2] to the landing (zs[0] .. zs[1]) half way, lane B from the
    landing up to ``y1`` back at zs[2]; ``open_x`` is where the landing's
    open side gets its rail."""
    mid = (y0 + y1) / 2.0
    flight(b, "z", zs[2], zs[1], lane_a[0], lane_a[1], y0, mid, colour, fill=y0)
    flight(b, "z", zs[1], zs[2], lane_b[0], lane_b[1], mid, y1, colour, fill=mid)
    slab(b, (min(lane_a[0], lane_b[0]), max(lane_a[1], lane_b[1]), zs[0], zs[1]), mid, 0.8, colour)
    if lane_b[0] >= lane_a[1] - 1e-6:
        ea, eb = lane_a[1] - 0.2, lane_b[0] + 0.2
    else:
        ea, eb = lane_a[0] + 0.2, lane_b[1] - 0.2
    flight_rail(b, "z", ea, zs[2], zs[1], y0, mid, rail_colour, first=1)
    flight_rail(b, "z", eb, zs[1], zs[2], mid, y1, rail_colour, first=1)
    rail(b, "z", open_x, zs[0], zs[1], mid, rail_colour)


def _stairs(b: ArenaArea) -> None:
    # ---- the main stair up the hall: lane A, lane B, lane A
    za, zb = HALL_Z
    flight(b, "z", za, zb, HALL_A[0], HALL_A[1], GF, F1, WALNUT, fill=GF)
    flight(b, "z", zb, za, HALL_B[0], HALL_B[1], F1, F2, WALNUT, fill=F1)
    flight(b, "z", za, zb, HALL_A[0], HALL_A[1], F2, ROOF, WALNUT, fill=F2)
    flight_rail(b, "z", HALL_A[1] - 0.2, za, zb, GF, F1, MAHOGANY)
    flight_rail(b, "z", HALL_B[0] + 0.2, zb, za, F1, F2, MAHOGANY)
    flight_rail(b, "z", HALL_A[1] - 0.2, za, zb, F2, ROOF, MAHOGANY)
    # round the wells: F1 (lane A), F2 (lane B)
    rail(b, "z", HALL_A[1] + 0.3, -21.0, za, F1, MAHOGANY, screen=2.0)
    rail(b, "x", -21.3, HALL_A[0], HALL_A[1], F1, MAHOGANY, screen=2.0)
    rail(b, "z", HALL_B[0] - 0.3, zb, -1.0, F2, MAHOGANY, screen=2.0)
    rail(b, "x", -0.7, HALL_B[0], HALL_B[1], F2, MAHOGANY, screen=2.0)
    # ---- the hidden stair from the barbershop's back room down to the
    # vestibule, and the service stair from the loading room to the club
    _switchback(b, HID_A, HID_B, HID_Z, CL, GF, "#4a3a2e", IRON, HID_A[0] - 0.3)
    _switchback(b, (SVC[0] + 6.0, SVC[1]), (SVC[0], SVC[0] + 6.0), SVC_Z, CL, GF, "#4a3a2e", IRON, SVC[1] + 0.3)
    rail(b, "z", SVC[0] + 6.3, SVC_Z[1] - 4.0, SVC_Z[2], GF, IRON, screen=2.0)
    rail(b, "x", SVC_Z[1] - 4.3, SVC[0], SVC[0] + 6.6, GF, IRON, screen=2.0)
    # ---- the laundry's stair down to its cellar
    _switchback(b, (41.0, 47.0), (47.0, 53.0), (-29.0, -23.0, -15.0), CL, GF, "#5a4a3a", IRON, 40.7)
    rail(b, "z", 46.7, -27.0, -15.0, GF, IRON, screen=2.0)
    rail(b, "x", -27.3, 47.0, 53.0, GF, IRON, screen=2.0)
    # ---- up to the club's balcony, from the floor by the dance floor and
    # from beside the bar
    x0, x1, zf = BAL_STAIRS[0]
    flight(b, "z", zf - 8.0, zf, x0, x1, CL, BAL, MAHOGANY, fill=CL)
    for x in (x0 + 0.2, x1 - 0.2):
        flight_rail(b, "z", x, zf - 8.0, zf, CL, BAL, BLACK_LAC, cap=GOLD)
    z0, z1, xf = BAL_STAIRS[1]
    flight(b, "x", xf - 8.0, xf, z0, z1, CL, BAL, MAHOGANY, fill=CL)
    for z in (z0 + 0.2, z1 - 0.2):
        flight_rail(b, "x", z, xf - 8.0, xf, CL, BAL, BLACK_LAC, cap=GOLD)
    # the balcony's rail, gaps where the stairs come up
    rail_gaps(b, "x", BAL_Z + 0.3, X0 + T, BAL_X, BAL, MAHOGANY, [(x0, x1)], cap=GOLD)
    rail_gaps(b, "z", BAL_X + 0.3, -22.0, BAL_Z, BAL, MAHOGANY, [(z0, z1)], cap=GOLD)
    rail(b, "x", -21.7, BAL_X + 0.6, CLUB_X1 - H, BAL, MAHOGANY, cap=GOLD)
    # the Parrot's emblem on the end of the stair by the bar, for whoever
    # comes in at the door
    wall_pic(b, "x-", xf, (z0 + z1) / 2.0, CL + 4.0, 4.6, 6.0, "speakeasy_parrot", colour="#f2f0ea", frame=GOLD)
    # the balcony's front: gilt balusters painted on the mahogany
    for k in range(int((BAL_X - X0 - T) // 1.2)):
        x = X0 + T + 0.6 + k * 1.2
        if x0 - 0.3 < x < x1 + 0.3:
            continue
        b.box([x, BAL + 1.6, BAL_Z - 0.02], [0.3, 2.6, 0.04], GOLD, collide=False, material="metal")
    for k in range(int((BAL_Z + 22.0) // 1.2)):
        z = -22.0 + 0.6 + k * 1.2
        if z0 - 0.3 < z < z1 + 0.3 or z > BAL_Z - 0.4:
            continue
        b.box([BAL_X - 0.02, BAL + 1.6, z], [0.04, 2.6, 0.3], GOLD, collide=False, material="metal")


def _open_posts(b: ArenaArea, axis: str, at: float, near: float, far: float, y_near: float, y_far: float,
                colour: str) -> None:
    """An iron stair's handrail: on every step but the first a clear panel
    (to stop a body), a length of handrail stepped over it, a baluster."""
    steps = max(1, int(math.ceil(abs(y_far - y_near) / 2.0 - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(1, steps):
        top = y_near + dy * (i + 1)
        m = near + run * (i + 0.5)
        a = near + run * i
        if axis == "x":
            b.box([m, top + 1.45, at], [abs(run), 2.86, 0.1], "#cfd8e0", material="glass", alpha=0.08)
            b.box([m, top + 3.0 - 0.12, at], [abs(run), 0.24, 0.3], colour, material="metal")
            b.box([a, top + 1.47, at], [0.16, 2.94, 0.16], colour, material="metal")
        else:
            b.box([at, top + 1.45, m], [0.1, 2.86, abs(run)], "#cfd8e0", material="glass", alpha=0.08)
            b.box([at, top + 3.0 - 0.12, m], [0.3, 0.24, abs(run)], colour, material="metal")
            b.box([at, top + 1.47, a], [0.16, 2.94, 0.16], colour, material="metal")


def _iron_rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, height: float = 3.2) -> None:
    """An iron railing round a landing: a clear panel that stops a body (and
    the bots' graph), a handrail and a mid rail, a baluster every yard."""
    if hi - lo < 0.05:
        return
    span, m = hi - lo, (lo + hi) / 2.0
    n = max(1, int(span // 1.2))
    if axis == "x":
        b.box([m, y + 0.02 + (height - 0.14) / 2.0, at], [span, height - 0.14, 0.1], "#cfd8e0", material="glass",
              alpha=0.08)
        b.box([m, y + height - 0.12, at], [span, 0.24, 0.3], IRON, material="metal")
        b.box([m, y + height * 0.5, at], [span, 0.16, 0.24], IRON, material="metal")
        for k in range(n + 1):
            b.box([lo + span * k / n, y + (height - 0.06) / 2.0, at], [0.16, height - 0.06, 0.16], IRON,
                  material="metal")
    else:
        b.box([at, y + 0.02 + (height - 0.14) / 2.0, m], [0.1, height - 0.14, span], "#cfd8e0", material="glass",
              alpha=0.08)
        b.box([at, y + height - 0.12, m], [0.3, 0.24, span], IRON, material="metal")
        b.box([at, y + height * 0.5, m], [0.24, 0.16, span], IRON, material="metal")
        for k in range(n + 1):
            b.box([at, y + (height - 0.06) / 2.0, lo + span * k / n], [0.16, height - 0.06, 0.16], IRON,
                  material="metal")


def _fire_escape(b: ArenaArea) -> None:
    """Iron stairs up the back of the building from the alley, a landing at
    every floor and at the roof."""
    fx0, fx1 = FE_X
    open_flight(b, "x", fx1, fx0, FE_B[0], FE_B[1], 0.0, F1, IRON)
    open_flight(b, "x", fx0, fx1, FE_A[0], FE_A[1], F1, F2, IRON)
    open_flight(b, "x", fx1, fx0, FE_B[0], FE_B[1], F2, ROOF, IRON)
    for x0, x1, y in ((fx0 - FE_L, fx0, F1), (fx1, fx1 + FE_L, F2), (fx0 - FE_L, fx0, ROOF)):
        slab(b, (x0, x1, FE_B[0], FE_A[1]), y, 0.6, IRON, material="metal")
        _iron_rail(b, "x", FE_B[0] + 0.2, x0, x1, y)
        end = x0 + 0.3 if x1 <= fx0 + 0.01 else x1 - 0.3
        _iron_rail(b, "z", end, FE_B[0] + 0.4, FE_A[1], y)
        # the brackets under the landing, into the brick
        for x in (x0 + 0.6, x1 - 0.6):
            b.box([x, y - 0.8, (FE_B[0] + FE_A[1]) / 2.0], [0.4, 0.4, FE_A[1] - FE_B[0]], IRON, material="metal")
            b.box([x, y - 2.2, FE_A[1] - 0.2], [0.4, 2.4, 0.4], IRON, material="metal")
    _open_posts(b, "x", FE_B[0] + 0.2, fx1, fx0, 0.0, F1, IRON)
    _open_posts(b, "x", FE_B[1] - 0.2, fx1, fx0, 0.0, F1, IRON)
    _open_posts(b, "x", FE_A[0] + 0.2, fx0, fx1, F1, F2, IRON)
    _open_posts(b, "x", FE_B[0] + 0.2, fx1, fx0, F2, ROOF, IRON)
    _open_posts(b, "x", FE_B[1] - 0.2, fx1, fx0, F2, ROOF, IRON)


def _laundry_stair(b: ArenaArea) -> None:
    """The laundry's own iron stair up its back wall from the alley to its
    flat roof (and Big Lou's window)."""
    x0, x1, zf, zt = LFS
    open_flight(b, "z", zf, zt, x0, x1, 0.0, F1, IRON)
    for x in (x0 + 0.2, x1 - 0.2):
        _open_posts(b, "z", x, zf, zt, 0.0, F1, IRON)
    # the props under its top, off the alley
    for x in (x0 + 0.3, x1 - 0.3):
        b.box([x, (F1 - 0.6) / 2.0, zt - 1.2], [0.4, F1 - 0.6, 0.4], IRON, material="metal")


def _elevated(b: ArenaArea, rng: random.Random) -> None:
    """The L: the elevated railway on its steel trestles behind the alley,
    out of reach, its train rattling past every so often."""
    z0, z1 = EL_Z
    zc = (z0 + z1) / 2.0
    for x in range(-90, 91, 20):
        for z in (z0 + 0.6, z1 - 0.6):
            b.box([x, (EL_Y - 1.6) / 2.0, z], [1.0, EL_Y - 1.6, 1.0], "#3a3e44", material="metal")
        b.box([x, EL_Y - 2.2, zc], [1.0, 1.2, z1 - z0 - 1.2], "#3a3e44", material="metal")
        b.box([x, EL_Y * 0.45, zc], [0.4, 0.4, z1 - z0 - 2.2], "#2e3238", material="metal")
    b.box([0.0, EL_Y - 1.1, z0 + 0.6], [180.0, 1.0, 1.0], "#3a3e44", material="metal")
    b.box([0.0, EL_Y - 0.9, z1 - 0.3], [180.0, 2.6, 0.6], "#3a3e44", material="metal")
    b.box([0.0, EL_Y - 0.3, zc - 0.3], [180.0, 0.6, z1 - z0 - 0.6], "#2a2e34", material="metal")
    for z in (zc - 1.2, zc + 1.2):
        b.box([0.0, EL_Y + 0.1, z], [180.0, 0.2, 0.3], "#8a8e96", collide=False, material="metal")
    for x in range(-88, 90, 3):
        b.box([x, EL_Y + 0.02, zc], [0.6, 0.04, 4.0], "#4a3a2e", collide=False)
    # the station's sign at the end of the alley, its lamps
    letters(b, 40.0, EL_Y - 1.0, z1, "HALSTED", 1.4, "#1e2a4a", "#f4ecd8", facing="z+")
    for x in (28.0, 52.0):
        b.box([x, EL_Y + 1.8, z1 - 1.0], [0.3, 3.6, 0.3], IRON, material="metal")
        b.box([x, EL_Y + 3.8, z1 - 1.0], [0.9, 0.6, 0.9], LAMP, material="neon")


# ================================================================== the rooms
WELL_F1 = (HALL_A[0], HALL_A[1], -21.0, -5.0)       # the hall's wells: in the first floor ...
WELL_F2 = (HALL_B[0], HALL_B[1], -17.0, -1.0)       # ... the second ...
WELL_RF = (HALL_A[0], HALL_A[1], -21.0, -5.0)       # ... and the roof
ROOMS = [
    # name, rect, floor y, ceiling y, wall colour, floor colour, decal, ceiling colour, floor skip, ceiling skip
    ("the Blue Parrot", (X0 + T, CLUB_X1 - H, Z0 + T, Z1 - T), CL, CC, "#1e4a4e", "#3a2a24", "planks",
     "#1a2a2e", [], [SVC_WELL]),
    ("the vestibule", (CLUB_X1 + H, X1 - T, Z0 + T, -9.0 - H), CL, CC, "#5a3a2a", "#3a3a40", "tiles", "#2a2420",
     [], [HID_WELL]),
    ("the kitchen", (CLUB_X1 + H, X1 - T, -9.0 + H, 4.0 - H), CL, CC, TILE_W, "#c8d0d0", "tiles", "#e8e8e0",
     [], []),
    ("the wine cellar", (CLUB_X1 + H, X1 - T, 4.0 + H, Z1 - T), CL, CC, "#6a4a38", "#5a4a40", "bricks",
     "#3a2a24", [], []),
    ("the laundry cellar", (X1, LX1 - T, Z0 + T, Z1 - T), CL, CC, "#7a6a58", "#4a4440", "bricks", "#3a3430",
     [], [LAU_WELL]),
    ("Rossi's cigar store", (X0 + T, XH0 - H, ZM + H, Z1 - T), GF, C0, "#5a6a4a", "#6a4a2a", "planks",
     "#c8b898", [], []),
    ("the loading room", (X0 + T, XH0 - H, Z0 + T, ZM - H), GF, C0, "#8a7a68", "#6a5a48", "planks", "#8a7a68",
     [(SVC_WELL[0], SVC_WELL[1] + 0.6, SVC_WELL[2] - 0.6, SVC_WELL[3])], []),
    ("the hall", (XH0 + H, XH1 - H, Z0 + T, Z1 - T), GF, C0, "#8a5a4a", RED_VELVET, "speakeasy_runner",
     "#c8b898", [], [WELL_F1]),
    ("Sal's barbershop", (XH1 + H, X1 - T, ZM + H, Z1 - T), GF, C0, "#e8f0f0", "#e8e8e8", "speakeasy_checker",
     "#f0f0e8", [], []),
    ("the back room", (XH1 + H, HID_B[0] - P, Z0 + T, ZM - H), GF, C0, "#a89878", "#6a5a48", "planks",
     "#c8b898", [], []),
    ("the closet", (HID_B[0], X1 - T, Z0 + T, ZM - H), GF, C0, "#6a4a38", "#4a3a2e", "planks", "#6a4a38",
     [HID_WELL], []),
    ("the laundry", (X1, LX1 - T, ZM + H, Z1 - T), GF, C0, "#d8e0e0", "#c8c8c0", "tiles", "#e8ecec", [], []),
    ("the wash house", (X1, LX1 - T, Z0 + T, ZM - H), GF, C0, "#b8c0c0", "#8a9090", "tiles", "#c8d0d0",
     [(LAU_WELL[0] - 0.6, LAU_WELL[1], LAU_WELL[2] - 0.6, LAU_WELL[3])], []),
    ("the gaming parlor", (X0 + T, XH0 - H, Z0 + T, Z1 - T), F1, C1, "#5a1a24", RED_VELVET, "speakeasy_carpet",
     "#2a1a14", [], []),
    ("the hall upstairs", (XH0 + H, XH1 - H, Z0 + T, Z1 - T), F1, C1, "#8a5a4a", RED_VELVET, "speakeasy_runner",
     "#c8b898", [(WELL_F1[0], WELL_F1[1] + 0.6, WELL_F1[2] - 0.6, WELL_F1[3])], [WELL_F2]),
    ("Big Lou's office", (XH1 + H, X1 - T, ZM + H, Z1 - T), F1, C1, "#3a4a3a", "#5a2a24", "speakeasy_carpet",
     "#2a2a24", [], []),
    ("the counting room", (XH1 + H, X1 - T, Z0 + T, ZM - H), F1, C1, "#8a8a70", "#6a5a48", "planks", "#c8c0a8",
     [], []),
    ("the lookout", (X0 + T, XH0 - H, ZM + H, Z1 - T), F2, C2, "#6a6a7a", "#5a4a3a", "planks", "#c8c0b0",
     [], []),
    ("the gin room", (X0 + T, XH0 - H, Z0 + T, ZM - H), F2, C2, "#8a9a8a", "#9aa8a8", "tiles", "#c8d0c8",
     [], []),
    ("the top landing", (XH0 + H, XH1 - H, Z0 + T, Z1 - T), F2, C2, "#8a5a4a", RED_VELVET, "speakeasy_runner",
     "#c8b898", [(WELL_F2[0] - 0.6, WELL_F2[1], WELL_F2[2], WELL_F2[3] + 0.6)], [WELL_RF]),
    ("Lou's apartment", (XH1 + H, X1 - T, ZM + H, Z1 - T), F2, C2, "#d8c8a0", "#3a5a6a", "speakeasy_carpet",
     "#e8dcc0", [], []),
    ("the singer's room", (XH1 + H, X1 - T, Z0 + T, ZM - H), F2, C2, "#e8c8c8", "#8a4a5a", "speakeasy_carpet",
     "#f0e0e0", [], []),
]


PLAIN_CEILINGS = {"the vestibule", "the kitchen", "the wine cellar", "the laundry cellar", "the loading room",
                  "the laundry", "the wash house", "the gin room", "the counting room", "the lookout", "the closet",
                  "the back room"}


def _rooms(b: ArenaArea, w: Walls) -> None:
    for name, inner, y0, y1, colour, floor, decal, ceil, skip, cskip in ROOMS:
        paint_room(b, w, inner, y0, y1, colour, floor=floor, decal=decal, ceil=ceil,
                   ceil_decal="" if name in PLAIN_CEILINGS else "speakeasy_tin", floor_skip=skip, ceil_skip=cskip)
    # the dance floor's squares, on the club's boards
    dx0, dx1, dz0, dz1 = DANCE
    tiled(b, (dx0, dx1, dz0, dz1), CL + 0.04, "#e8e0d0", "speakeasy_checker", 6.0)


# ================================================================ furniture
def _round_table(b: ArenaArea, x: float, z: float, y: float, top: str = "#f2f0ea", chairs: int = 3,
                 r: float = 2.6) -> None:
    b.cyl([x, y + 1.4, z], [0.5, 2.8, 0.5], BLACK_LAC)
    b.cyl([x, y + 2.95, z], [2.6, 0.3, 2.6], top)
    for k in range(chairs):
        a = k * 2.0 * math.pi / chairs + 0.4
        cx, cz = x + math.cos(a) * r, z + math.sin(a) * r
        b.cyl([cx, y + 0.9, cz], [1.3, 1.8, 1.3], RED_VELVET)
        b.cyl([cx, y + 1.85, cz], [1.4, 0.1, 1.4], GOLD, collide=False, material="metal")


def _furnish_club(b: ArenaArea) -> None:
    y = CL
    # ---- the bandstand: the upright piano, the drums, the singer's mike;
    # the curtain behind
    sx0, sx1, sz0, sz1 = STAGE
    b.box([sx0 + 1.6, STAGE_Y + 2.4, -4.0], [2.4, 4.8, 6.0], BLACK_LAC)
    b.box([sx0 + 3.0, STAGE_Y + 2.6, -4.0], [0.6, 0.3, 5.0], WHITE)
    for dz, d in ((2.0, 2.4), (4.4, 1.6), (5.6, 1.4)):
        b.cyl([sx0 + 3.0, STAGE_Y + 0.9, dz], [d, 1.8, d], "#c83a3a")
    b.cyl([sx1 - 1.2, STAGE_Y + 2.4, 0.0], [0.2, 4.8, 0.2], CHROME, material="metal")
    wall_pic(b, "x-", X0 + T, 0.0, CL + 8.0, 15.0, 11.0, "speakeasy_curtain", colour="#8a1a24", frame=GOLD)
    # ---- the bar: the counter, its brass rail, the stools; the back bar
    bx0, bx1, bz0, bz1 = BAR
    b.box([(bx0 + bx1) / 2.0, y + 1.8, (bz0 + bz1) / 2.0], [bx1 - bx0, 3.6, bz1 - bz0], MAHOGANY)
    b.box([(bx0 + bx1) / 2.0, y + 3.7, (bz0 + bz1) / 2.0], [bx1 - bx0, 0.2, bz1 - bz0], "#2a1a14")
    b.box([(bx0 + bx1) / 2.0, y + 0.5, bz1 + 0.15], [bx1 - bx0, 0.3, 0.3], BRASS, material="metal")
    for x in (-23.5, -20.0, -16.5, -13.0, -9.5):
        b.cyl([x, y + 1.2, bz1 + 1.4], [1.0, 2.4, 1.0], CHROME, material="metal")
        b.cyl([x, y + 2.55, bz1 + 1.4], [1.4, 0.3, 1.4], RED_VELVET)
    stamp(b, fx.shelf_unit(bx1 - bx0, 2, 1.2, MAHOGANY, metal=False), (bx0 + bx1) / 2.0, Z0 + T + 0.7, y)
    letters(b, (bx0 + bx1) / 2.0, y + 12.8, Z0 + T + 0.05, "BLUE PARROT", 2.4, TEAL_DARK, "#4affe0",
            facing="z+")
    # ---- tables round the dance floor, booths under the balcony
    for x, z in TABLES:
        _round_table(b, x, z, y)
    # the balcony's columns, black and gold
    for x, z in ((-33.0, BAL_Z + 0.3), (-11.0, BAL_Z + 0.3), (-3.0, BAL_Z + 0.3), (BAL_X + 0.3, BAL_Z + 0.3),
                 (BAL_X + 0.3, -0.5), (BAL_X + 0.3, -12.5)):
        b.box([x, (CL + BAL - 0.8) / 2.0, z], [0.8, BAL - 0.8 - CL, 0.8], BLACK_LAC)
        b.box([x, BAL - 1.2, z], [1.2, 0.8, 1.2], GOLD, material="metal")
        b.box([x, CL + 0.3, z], [1.2, 0.6, 1.2], GOLD, material="metal")
    for x in BOOTHS:
        b.box([x, y + 0.9, Z1 - T - 0.9], [6.0, 1.8, 1.8], RED_VELVET)
        b.box([x, y + 2.6, Z1 - T - 0.35], [6.0, 1.6, 0.6], "#6a1018")
        stamp(b, fx.table(4.0, 1.8, MAHOGANY, BLACK_LAC), x, Z1 - T - 3.0, y)
    # sconces round the walls
    for x in (-34.0, -24.0, -14.0, -4.0, 6.0):
        for z, face in ((Z0 + T, 1.0), (Z1 - T, -1.0)):
            b.box([x, y + 5.5, z + face * 0.2], [0.8, 1.2, 0.4], "#ffb86a", collide=False, material="neon")
            b.box([x, y + 4.8, z + face * 0.15], [1.0, 0.3, 0.3], GOLD, collide=False, material="metal")
    # ---- the vestibule: the coat check, the peephole door's frame
    b.box([CLUB_X1 + 3.0, y + 1.8, Z0 + T + 1.4], [5.0, 3.6, 1.6], MAHOGANY)
    stamp(b, fx.shelf_unit(6.0, 2, 1.2, WALNUT, metal=False), X1 - T - 0.7, -12.5, y, 1)
    flat_lamp(b, 13.0, CC, -20.0, 2.0, 1.0)
    # ---- the kitchen: the ranges, the sink, the icebox
    for x in (13.0, 16.6):
        stamp(b, fx.stove(3.4, 2.6), x, 3.7 - 1.4, y, 2)
    stamp(b, fx.sink_unit(4.0, 2.6), 20.6, 3.7 - 1.4, y, 2)
    stamp(b, fx.fridge("#e8f0f0", 3.4, 3.0, 7.6), X1 - T - 1.6, -5.0, y, 3)
    stamp(b, fx.counter(6.0, 2.4, "#e8e2d4", "#8a8e96"), 15.0, -8.7 + 1.3, y)
    flat_lamp(b, 18.0, CC, -2.0, 3.0, 1.0)
    # ---- the wine cellar: barrels down both sides, the racks
    for x in (12.4, 15.2, 18.0, 20.8):
        b.cyl([x, y + 1.6, Z1 - T - 1.6], [2.6, 3.2, 2.6], "#6a4428")
        b.cyl([x, y + 1.6, Z1 - T - 1.6], [2.7, 0.3, 2.7], IRON, collide=False, material="metal")
    stamp(b, fx.shelf_unit(8.0, 2, 1.4, WALNUT, metal=False), 15.0, 4.3 + 0.8, y)
    for k in range(8):
        b.cyl([11.85 + k * 0.9, y + 0.3 + 3.4 + 0.3 + 0.5, 5.1], [0.5, 1.0, 0.5], "#2a4a2a")
    flat_lamp(b, 20.0, CC, 10.0, 2.0, 1.0)
    # ---- the laundry's cellar: the boiler, coal, crates of the good stuff
    b.cyl([47.0, y + 4.0, 9.0], [6.0, 8.0, 6.0], "#3a3a40", material="metal")
    for k, (x, z) in enumerate(((50.0, -2.0), (50.0, 0.6), (47.4, -2.0), (33.4, -26.6), (36.0, -26.6))):
        b.box([x, y + 1.0, z], [2.4, 2.0, 2.4], "#8a6a44")
        if k < 2:
            b.box([x, y + 3.0, z], [2.2, 2.0, 2.2], "#7a5a3a")
    b.box([34.0, y + 0.8, -6.0], [6.0, 1.6, 6.0], "#1a1a1e")
    for k in range(7):
        b.sphere([32.0 + (k % 3) * 2.0, y + 1.7 + (k % 2) * 0.3, -7.8 + (k // 3) * 1.8], [1.6, 1.0, 1.4], "#222226",
                 collide=False)
    b.box([37.6, y + 1.6, -3.4], [0.2, 3.2, 0.2], "#8a6a44", collide=False)
    b.box([37.6, y + 0.15, -3.2], [0.8, 0.3, 1.0], IRON, collide=False, material="metal")
    flat_lamp(b, 40.0, CC, 0.0, 2.0, 1.0)


def _furnish_up(b: ArenaArea) -> None:
    # ---- Sal's barbershop: the chairs, the mirrors, the waiting bench
    y = GF
    for z in (2.0, 8.0, 14.0):
        b.cyl([XH1 + 4.6, y + 0.9, z], [1.6, 1.8, 1.6], CHROME, material="metal")
        b.box([XH1 + 4.6, y + 2.3, z], [2.2, 1.0, 2.2], "#c8402a")
        b.box([XH1 + 5.6, y + 3.8, z], [0.4, 2.6, 2.0], "#c8402a")
        wall_pic(b, "x-", XH1 + H, z, y + 6.0, 3.0, 3.4, "speakeasy_mirror", colour="#c8d8e0", frame=CHROME)
    b.box([XH1 + 1.2, y + 1.6, 8.0], [1.4, 3.2, 14.0], "#e8e8e0")
    b.box([X1 - T - 1.0, y + 0.9, 7.0], [1.6, 1.8, 7.0], "#6a4a3a")
    place(b, "umbrella_stand", 26.6, 15.6, y, 0)
    flat_lamp(b, 16.0, C0, 7.0, 3.0, 1.2)
    # the back room: crates, the desk
    for k, (x, z) in enumerate(((7.4, -27.0), (10.0, -27.0), (7.4, -24.4))):
        b.box([x, y + 1.0, z], [2.4, 2.0, 2.4], "#8a6a44")
    stamp(b, fx.table(4.0, 2.4, WALNUT, WALNUT), 12.0, -17.0, y)
    flat_lamp(b, 13.0, C0, -16.0, 2.4, 1.0)
    # ---- Rossi's: the counter and its case of cigars, the news rack
    b.box([-22.0, y + 1.6, 6.0], [12.0, 3.2, 2.0], WALNUT)
    b.box([-22.0, y + 3.4, 6.0], [11.6, 0.4, 1.8], "#cfe8ff", material="glass", alpha=0.4)
    stamp(b, fx.shelf_unit(10.0, 2, 1.2, WALNUT, metal=False), -22.0, ZM + H + 0.7, y, 0)
    b.box([X0 + T + 1.2, y + 2.4, 12.0], [1.6, 4.8, 4.0], "#8a5a3a")
    flat_lamp(b, -22.0, C0, 10.0, 3.0, 1.2)
    # ---- the loading room: crates of "machine parts", barrels, the hoist
    for k, (x, z) in enumerate(((-20.0, -26.0), (-17.4, -26.0), (-14.8, -26.0), (-20.0, -23.4), (-12.0, -10.0))):
        b.box([x, y + 1.0, z], [2.4, 2.0, 2.4], "#8a6a44")
        if k % 2 == 0:
            b.box([x, y + 3.0, z], [2.2, 2.0, 2.2], "#7a5a3a")
    for x in (-24.0, -26.6):
        b.cyl([x, y + 1.6, -8.0], [2.4, 3.2, 2.4], "#6a4428")
    flat_lamp(b, -20.0, C0, -16.0, 2.4, 1.0)
    # ---- the laundry: the counter, the parcels, the presses
    b.box([38.0, y + 1.6, 6.0], [10.0, 3.2, 1.6], "#c8b898")
    stamp(b, fx.shelf_unit(9.0, 2, 1.2, "#a89878", metal=False), 48.44, Z1 - T - 0.66, y, 2)
    for x in (34.0, 40.0, 46.0):
        b.box([x, y + 1.8, -12.0], [3.0, 3.6, 2.4], "#8a8e96", material="metal")
    stamp(b, fx.bathtub(4.0, 7.0), 34.0, -22.0, y)
    flat_lamp(b, 42.0, C0, 6.0, 2.4, 1.0)
    flat_lamp(b, 40.0, C0, -16.0, 2.4, 1.0)
    # ---- the gaming parlor: the roulette table, the card tables, the
    # craps table
    y = F1
    b.box([-24.0, y + 1.5, -14.0], [8.0, 3.0, 4.4], GREEN_FELT)
    b.box([-24.0, y + 3.05, -14.0], [8.0, 0.1, 4.4], "#1e5a2e", collide=False)
    for x, z in ((-30.0, 4.0), (-16.0, 4.0)):
        b.cyl([x, y + 1.5, z], [4.6, 3.0, 4.6], GREEN_FELT)
        for k in range(4):
            a = k * math.pi / 2.0 + 0.78
            b.cyl([x + math.cos(a) * 3.4, y + 0.9, z + math.sin(a) * 3.4], [1.3, 1.8, 1.3], RED_VELVET)
    b.box([-34.0, y + 1.5, -24.0], [6.0, 3.0, 3.4], "#2a6a3a")
    for x in (-30.0, -18.0):
        for z in (-14.0, 4.0):
            flat_lamp(b, x, C1, z, 2.4, 2.4, rim=GOLD, glow="#ffe2a8")
    # ---- Big Lou's office: the desk, the chair, the safe, the portrait
    b.box([17.0, y + 1.6, 9.0], [7.0, 3.2, 3.4], MAHOGANY)
    b.box([17.0, y + 1.0, 12.2], [2.4, 2.0, 2.0], "#3a1a14")
    b.box([17.0, y + 3.2, 13.0], [2.4, 2.4, 0.6], "#3a1a14")
    b.box([X1 - T - 1.2, y + 2.0, 1.2], [2.0, 4.0, 2.4], "#3a3e44", material="metal")
    flat_lamp(b, 17.0, C1, 6.0, 3.0, 1.2)
    # ---- the counting room: the tables of money, the scales
    for x in (12.0, 22.0):
        stamp(b, fx.table(6.0, 3.0, WALNUT, WALNUT), x, -16.0, y)
        for k in range(4):
            b.box([x - 2.0 + k * 1.3, y + TABLE_TOP + 0.3, -16.0], [1.0, 0.6, 0.6], "#5a8a4a")
    flat_lamp(b, 17.0, C1, -16.0, 3.0, 1.2)
    # ---- the lookout: the chair at the window, the cot
    y = F2
    b.box([-20.0, y + 0.9, 14.0], [1.8, 1.8, 1.8], "#6a4a3a")
    stamp(b, fx.bed("#6a6a5a", 3.0, 7.0, "#e8e8e0"), -34.0, 6.0, y, 1)
    flat_lamp(b, -22.0, C2, 8.0, 2.4, 1.0)
    # the gin room: the bathtub still, jugs, barrels
    stamp(b, fx.bathtub(4.4, 8.0), -24.0, -16.0, y)
    for k in range(6):
        b.cyl([-34.0 + k * 1.2, y + 0.8, -27.2], [1.0, 1.6, 1.0], "#c8c0a8")
    for x in (-36.0, -32.6):
        b.cyl([x, y + 1.6, -8.0], [2.4, 3.2, 2.4], "#6a4428")
    flat_lamp(b, -22.0, C2, -16.0, 2.4, 1.0)
    # Lou's apartment: the bed, the sofa, the gramophone's cabinet
    stamp(b, fx.bed("#3a5a7a", 6.0, 8.0, "#f0f0e8"), 24.0, 12.0, y, 2)
    stamp(b, fx.sofa("#7a2232", 7.0, 3.0), 12.0, 1.8, y, 0)
    b.box([8.0, y + 1.6, 14.0], [2.4, 3.2, 2.4], WALNUT)
    flat_lamp(b, 17.0, C2, 8.0, 3.0, 1.2)
    # the singer's room: the dressing table, the rack, the chaise
    b.box([13.0, y + 1.6, -27.4], [6.0, 3.2, 2.0], "#e8d8d8")
    wall_pic(b, "z-", Z0 + T, 13.0, y + 6.4, 5.0, 3.4, "speakeasy_mirror", colour="#c8d8e0", frame=GOLD)
    for k in range(6):
        b.box([10.6 + k * 1.0, y + 8.6, Z0 + T + 0.2], [0.4, 0.4, 0.3], "#fff4c8", collide=False, material="neon")
    b.box([24.0, y + 4.0, -27.4], [6.0, 0.3, 0.6], CHROME, material="metal")
    for x in (21.2, 26.8):
        b.box([x, y + 2.0, -27.4], [0.3, 4.0, 0.3], CHROME, material="metal")
    stamp(b, fx.sofa("#c86a8a", 6.0, 2.8), 20.0, -10.0, y, 2)
    flat_lamp(b, 17.0, C2, -16.0, 3.0, 1.2)
    # ---- the roof: the water tower, the pigeon loft, chimneys
    y = ROOF
    for dx in (-2.4, 2.4):
        for dz in (-2.4, 2.4):
            b.box([-26.0 + dx, y + 4.0, 8.0 + dz], [0.6, 8.0, 0.6], "#5a4a3a")
    b.cyl([-26.0, y + 12.0, 8.0], [8.0, 8.0, 8.0], "#7a5a3a")
    b.cone([-26.0, y + 18.0, 8.0], [8.6, 4.0, 8.6], "#4a3a2a")
    b.box([18.0, y + 2.4, -20.0], [8.0, 4.8, 5.0], "#8a7a6a")
    b.box([18.0, y + 5.0, -20.0], [8.6, 0.4, 5.6], "#5a4a3a")
    for x, z in ((24.0, 10.0), (-36.0, -20.0), (10.0, 14.0)):
        b.box([x, y + 3.0, z], [2.4, 6.0, 2.4], BRICK_DARK)


# ================================================================ outside
def _vehicle(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, body: str, height: float = 5.0,
             cab: float = 4.0) -> None:
    """A 1920s motor: the body, the cab at the +x end, the running boards,
    four wheels, the lamps."""
    zc = (z0 + z1) / 2.0
    b.box([(x0 + x1 - cab) / 2.0, 1.0 + height / 2.0, zc], [x1 - x0 - cab, height, z1 - z0], body)
    b.box([x1 - cab / 2.0, 1.0 + height * 0.35, zc], [cab, height * 0.7, z1 - z0 - 0.4], body)
    b.box([x1 - cab / 2.0 + 0.4, 1.0 + height * 0.85, zc], [cab - 0.8, height * 0.3, z1 - z0 - 0.8], "#9fb8c8",
          material="glass", alpha=0.5)
    for wx in (x0 + 2.0, x1 - 2.0):
        for wz in (z0 - 0.1, z1 + 0.1):
            b.box([wx, 1.0, wz], [2.0, 2.0, 0.8], "#1a1a1e")
    for wz in (z0 + 1.0, z1 - 1.0):
        b.box([x1 + 0.2, 1.0 + height * 0.45, wz], [0.4, 0.8, 0.8], "#fff4c8", collide=False, material="neon")


def _wagon(b: ArenaArea) -> None:
    """The paddy wagon at the kerb: a box on wheels with barred windows,
    shut tight -- the raid's catch waits in it."""
    x0, x1, z0, z1 = WAGON
    floor, roof = 1.6, 8.2
    slab(b, (x0, x1, z0, z1), floor, floor, "#1e2a4a")
    slab(b, (x0, x1, z0, z1), roof + 0.6, 0.6, "#1e2a4a")
    w = Walls("#1e2a4a", IRON)
    w.proud = 0.08
    bars = lambda a, c: (a, c, floor + 3.0, floor + 5.2, "open")      # noqa: E731
    w.add("x", z0 + H, x0, x1, floor, roof, "#1e2a4a", [bars(x0 + 2.0, x0 + 5.0), bars(x1 - 5.0, x1 - 2.0)])
    w.add("x", z1 - H, x0, x1, floor, roof, "#1e2a4a", [bars(x0 + 2.0, x0 + 5.0), bars(x1 - 5.0, x1 - 2.0)])
    w.add("z", x0 + H, z0 + P, z1 - P, floor, roof, "#1e2a4a", [bars(z0 + 2.5, z1 - 2.5)])
    w.add("z", x1 - H, z0 + P, z1 - P, floor, roof, "#1e2a4a")
    w.build(b)
    for x in (x0 + 2.6, x0 + 3.5, x0 + 4.4, x1 - 4.4, x1 - 3.5, x1 - 2.6):
        for z in (z0 + H, z1 - H):
            b.box([x, floor + 4.1, z], [0.18, 2.2, 0.18], IRON, material="metal")
    for z in (z0 + 3.3, (z0 + z1) / 2.0, z1 - 3.3):
        b.box([x0 + H, floor + 4.1, z], [0.18, 2.2, 0.18], IRON, material="metal")
    # its back step and door, mudguards, the cab's grille, a rail round
    # its roof
    zc = (z0 + z1) / 2.0
    b.box([x0 - 0.5, 0.9, zc], [1.0, 0.3, 4.0], IRON, material="metal")
    b.box([x0 - 0.04, floor + 2.6, zc], [0.08, 0.3, 4.4], IRON, material="metal")
    b.box([x0 - 0.06, floor + 1.4, zc + 1.6], [0.12, 0.6, 0.3], CHROME, material="metal")
    for wx in (x0 + 2.2, x1 - 2.2):
        for wz in (z0 - 0.4, z1 + 0.4):
            b.box([wx, 2.55, wz], [3.0, 0.3, 1.0], "#1e2a4a")
    b.box([x1 + 4.04, 3.2, zc], [0.08, 2.4, 3.0], CHROME, material="metal")
    for z in (z0 + 0.3, z1 - 0.3):
        b.box([(x0 + x1) / 2.0, roof + 0.9 + 0.15, z], [x1 - x0 - 1.0, 0.3, 0.3], IRON, material="metal")
    # the cab in front, the wheels, the lettering
    b.box([x1 + 2.0, 1.0 + 2.8, (z0 + z1) / 2.0], [4.0, 5.6, z1 - z0], "#1e2a4a")
    b.box([x1 + 2.6, 1.0 + 4.8, (z0 + z1) / 2.0], [2.6, 1.6, z1 - z0 - 0.6], "#9fb8c8", material="glass", alpha=0.5)
    for wx in (x0 + 2.2, x1 - 2.2, x1 + 2.2):
        for wz in (z0 - 0.4, z1 + 0.4):
            b.box([wx, 1.2, wz], [2.4, 2.4, 0.8], "#1a1a1e")
    for z, face in ((z0, "z-"), (z1, "z+")):
        letters(b, (x0 + x1) / 2.0, floor + 1.6, z + (0.0 if face == "z+" else 0.0), "POLICE", 1.2,
                "#1e2a4a", "#f4ecd8", facing=face)


def _outside(b: ArenaArea, rng: random.Random) -> List[Tuple[float, float, float, float]]:
    # ---- the street: the pavements, the road, the streetcar's tracks
    covering(b, (X0 - 40.0, 80.0, Z1, 26.0), 0.0, PAVE, "tiles")
    covering(b, (-80.0, 80.0, 52.0, 58.0), 0.0, PAVE, "tiles")
    for z in (TRACK_Z - 2.0, TRACK_Z + 2.0):
        b.box([0.0, 0.05, z], [160.0, 0.1, 0.4], "#8a8e96", collide=False, material="metal")
    for z in (26.0, 52.0):
        b.box([0.0, 0.15, z + (0.3 if z < 30 else -0.3)], [160.0, 0.3, 0.6], "#7a7a80")
    _wagon(b)
    _vehicle(b, 14.0, 26.0, 28.6, 33.6, "#2a2a30", 4.6, 4.0)            # a Packard, parked
    # lamp posts, a hydrant, the newsstand, a telephone pole
    for x in (-34.0, -6.0, 22.0, 46.0):
        b.cyl([x, 6.0, 24.6], [0.8, 12.0, 0.8], IRON, material="metal")
        b.box([x, 12.4, 24.6], [1.6, 0.8, 1.6], IRON, material="metal")
        b.box([x, 11.6, 24.6], [1.2, 0.8, 1.2], LAMP, collide=False, material="neon")
    b.cyl([-12.0, 1.2, 23.6], [1.2, 2.4, 1.2], "#c83a2a")
    b.box([34.0, 3.0, 22.6], [6.0, 6.0, 3.0], "#3a5a3a")
    b.box([34.0, 6.3, 22.6], [6.6, 0.6, 3.6], "#2a3a2a")
    # ---- the street's far side: shopfronts and signs, all lit
    fronts = [(-80.0, -48.0, 30.0, "#5a4a5a"), (-48.0, -20.0, 22.0, "#6a4a3a"), (-20.0, 10.0, 36.0, "#4a4a5a"),
              (10.0, 40.0, 26.0, "#5a3a3a"), (40.0, 80.0, 32.0, "#3a4a4a")]
    signs = [(x - _sign_width(t, h) / 2.0 - 1.0, x + _sign_width(t, h) / 2.0 + 1.0, y - h / 2.0 - 1.0,
              y + h / 2.0 + 1.0) for x, y, t, h, c in FAR_SIGNS]
    for x0, x1, h, col in fronts:
        b.box([(x0 + x1) / 2.0, h / 2.0, 65.0], [x1 - x0, h, 14.0], col)
        for k in range(int((x1 - x0) // 6)):
            for row in range(1, int(h // 8)):
                wx, wy = x0 + 3.0 + k * 6.0, row * 8.0 + 1.0
                lit = rng.random() < 0.55
                if any(a - 1.4 < wx < c + 1.4 and lo - 1.8 < wy < hi + 1.8 for a, c, lo, hi in signs):
                    continue
                b.box([wx, wy, 57.95], [2.6, 3.4, 0.1], "#ffd88a" if lit else "#2a2a34", collide=False,
                      material="neon" if lit else "")
        # its shop at the foot: a lit window, a door
        b.box([(x0 + x1) / 2.0 - 3.0, 3.6, 57.95], [min(12.0, x1 - x0 - 10.0), 4.4, 0.1], "#ffe8b0",
              collide=False, material="neon")
        b.box([(x0 + x1) / 2.0 + (x1 - x0) / 2.0 - 4.0, 3.6, 57.95], [3.0, 7.2, 0.1], "#3a2a20", collide=False)
    for x, y, t, h, c in FAR_SIGNS:
        letters(b, x, y, 58.0, t, h, "#1a1a20", c, facing="z-")
    # ---- the tenement to the west, the block to the east, their windows
    b.box([-60.0, 23.0, -6.0], [40.0, 46.0, 48.0], "#6a3a2c")
    for x in range(-76, -42, 6):
        for row in range(1, 5):
            for z, face in ((Z1 + 0.05, 1.0), (Z0 - 0.05, -1.0)):
                b.box([x + 0.0, row * 10.0 + 1.0, z], [2.6, 4.0, 0.1], "#ffd88a" if (x + row) % 3 else "#2a2a34",
                      collide=False, material="neon" if (x + row) % 3 else "")
    b.box([67.0, 15.0, -6.0], [26.0, 30.0, 48.0], "#5a4a40")
    wall_pic(b, "x+", 54.0, -6.0, 22.0, 20.0, 9.0, "speakeasy_ad", colour="#e8d8b0", frame="#3a2a1a")
    # ---- the alley: the back wall, the bins, the crates, the delivery truck
    b.box([0.0, 6.0, -57.0], [160.0, 12.0, 2.0], BRICK_DARK)
    for x, z in ((-8.0, -33.0), (-5.6, -33.0), (30.0, -33.0)):
        b.cyl([x, 1.6, z], [2.0, 3.2, 2.0], "#5a5e66", material="metal")
    for k, (x, z) in enumerate(((36.0, -34.0), (38.6, -34.0), (36.0, -36.6))):
        b.box([x, 1.0, z], [2.4, 2.0, 2.4], "#8a6a44")
    _vehicle(b, 8.0, 24.0, -46.0, -40.0, "#3a4a2a", 5.6, 4.6)
    # puddles everywhere
    laid: List[Tuple[float, float, float, float]] = []
    for k in range(40):
        x, z = rng.uniform(-70.0, 70.0), rng.choice((rng.uniform(19.0, 25.0), rng.uniform(27.0, 50.0),
                                                     rng.uniform(-54.0, -31.0)))
        w, d = rng.uniform(3.0, 7.0), rng.uniform(2.0, 4.0)
        if WAGON[0] - 2 < x < WAGON[1] + 6 and WAGON[2] - 2 < z < WAGON[3] + 2:
            continue
        if any(abs(x - px) < (w + pw) / 2.0 + 0.5 and abs(z - pz) < (d + pd) / 2.0 + 0.5 for px, pz, pw, pd in laid):
            continue
        laid.append((x, z, w, d))
        b.box([x, 0.03, z], [w, 0.04, d], "#1a2030", collide=False, material="glass", alpha=0.6)
        if len(laid) >= 18:
            break
    return laid


# ================================================================ the front
def _facade(b: ArenaArea) -> None:
    """The street front's stone: string courses, sills and lintels, the
    cornice and its dentils; the shops' signs and awnings; the laundry's own
    front; the barber's pole's brackets."""
    zf = Z1
    for y in (F1 + 1.0, F2 + 1.0):
        b.box([(X0 + X1) / 2.0, y, zf + 0.2], [X1 - X0, 0.8, 0.4], STONE)
    top = ROOF + 3.0
    b.box([(X0 + X1) / 2.0, top - 1.25, zf + 0.25], [X1 - X0, 1.1, 0.5], STONE)
    b.box([(X0 + X1) / 2.0, top - 0.35, zf + 0.6], [X1 - X0, 0.7, 1.2], STONE)
    for k in range(int((X1 - X0) // 1.6)):
        b.box([X0 + 0.8 + k * 1.6, top - 2.0, zf + 0.2], [0.6, 0.4, 0.4], STONE)
    for y0 in (F1, F2):
        for x in UPPER_WINDOWS:
            b.box([x + 2.0, y0 + 2.5 - 0.7, zf + 0.3], [5.6, 0.4, 0.6], STONE)
            b.box([x + 2.0, y0 + 8.0 + 0.8, zf + 0.15], [5.4, 0.6, 0.3], STONE)
    # the shop windows' sills
    b.box([-18.0, GF + 2.0 - 0.7, zf + 0.3], [13.6, 0.4, 0.6], STONE)
    b.box([21.0, GF + 1.6 - 0.7, zf + 0.3], [13.6, 0.4, 0.6], STONE)
    # awnings over the shop windows, striped, their scalloped valances
    for x0, x1, y, col in ((-24.0, -12.0, GF + 8.6, "#7a1a24"), (15.0, 27.0, GF + 9.0, "#1e5a5a"),
                           (43.0, 51.0, GF + 8.6, "#2a5a2a")):
        b.box([(x0 + x1) / 2.0, y + 0.15, zf + 1.7], [x1 - x0 + 0.8, 0.3, 3.4], col, collide=False,
              decal="speakeasy_awning")
        b.box([(x0 + x1) / 2.0, y - 0.3, zf + 3.35], [x1 - x0 + 0.8, 0.6, 0.1], col, collide=False,
              decal="speakeasy_valance")
        for x in (x0 - 0.2, x1 + 0.2):
            b.box([x, y - 0.6, zf + 1.7], [0.12, 0.12, 3.4], IRON, collide=False, material="metal")
            b.box([x, y - 0.25, zf + 3.35], [0.12, 0.6, 0.12], IRON, collide=False, material="metal")
    # the signs over the shops, the street number over the hall's door
    letters(b, 17.6, GF + 10.3, zf, "SAL'S BARBER SHOP", 1.1, "#1a1a1e", "#f4ecd8", facing="z+")
    letters(b, -23.0, GF + 10.3, zf, "ROSSI CIGARS", 1.1, "#1a1a1e", "#e8c060", facing="z+")
    letters(b, -1.2, GF + 10.2, zf, "1927", 0.9, "#1a1a1e", GOLD, facing="z+")
    letters(b, 42.0, GF + 10.3, zf, "LEE HAND LAUNDRY", 1.1, "#7a1a1a", "#f4ecd8", facing="z+")
    # the laundry's own cornice, a course under its windows
    b.box([(X1 + LX1) / 2.0, F1 + 2.6, zf + 0.3], [LX1 - X1, 0.8, 0.6], "#a89878")
    # the barber's pole's brackets (the pole itself turns: speakeasy_barberpole)
    for y in (GF + 2.7, GF + 7.3):
        b.box([13.9, y, zf + 0.45], [1.0, 0.3, 0.9], CHROME, material="metal")
    # the fire escape's drop ladder, hooked up under its first landing
    fx0 = FE_X[0]
    for z in (FE_B[0] + 0.8, FE_B[0] + 2.6):
        b.box([fx0 - FE_L + 1.2, F1 - 3.4, z], [0.2, 5.6, 0.2], IRON, material="metal")
    for k in range(5):
        b.box([fx0 - FE_L + 1.2, F1 - 5.6 + k * 1.1, FE_B[0] + 1.7], [0.2, 0.2, 1.6], IRON, material="metal")


# ============================================================ the furnishing
def _little_table(b: ArenaArea, x: float, z: float, y: float, along: str = "x", cloth: str = "#f2f0ea") -> None:
    """A table for two: a pedestal, a round top, a chair either side."""
    b.cyl([x, y + 1.3, z], [0.4, 2.6, 0.4], BLACK_LAC)
    b.cyl([x, y + 2.7, z], [2.2, 0.2, 2.2], cloth)
    for s in (-1.0, 1.0):
        cx, cz = (x + s * 2.0, z) if along == "x" else (x, z + s * 2.0)
        b.cyl([cx, y + 0.9, cz], [1.2, 1.8, 1.2], RED_VELVET)
        b.cyl([cx, y + 1.85, cz], [1.3, 0.1, 1.3], GOLD, collide=False, material="metal")
    b.cyl([x, y + 3.0, z], [0.3, 0.4, 0.3], "#fff4c8", collide=False, material="neon")


def _bottles(b: ArenaArea, x0: float, x1: float, y: float, z: float, seed: int, step: float = 0.75) -> None:
    rng = random.Random(seed)
    x = x0
    while x < x1:
        h = rng.uniform(1.0, 1.6)
        b.cyl([x, y + h / 2.0, z], [0.45, h, 0.45], rng.choice(("#2a5a2a", "#6a3a1a", "#c8a050", "#3a2a5a",
                                                                 "#8a2a2a", "#d8e0e0")),
              collide=False, material="glass", alpha=0.85)
        x += step


def _details(b: ArenaArea) -> None:
    """Everything that makes the rooms the rooms."""
    y = CL
    # ---- the club: beams under its ceiling, two chandeliers, the
    # proscenium round the bandstand, footlights, the band's stands, the
    # piano's bench
    for x in (-25.0, -15.0, -5.0, 5.0):
        b.box([x, CC - 0.44, (Z0 + Z1) / 2.0], [0.8, 0.8, Z1 - Z0 - 2 * T], "#2a1a14")
    for x, z in ((-20.0, -18.0), (-1.0, -6.0)):
        hang(b, chandelier(drop=3.2, arms=8), x, CC - 0.04, z)
    sx0, sx1, sz0, sz1 = STAGE
    head = CC - 3.0
    for z in (sz0 - 0.4, sz1 + 0.4):
        b.box([sx1 - 0.4, (STAGE_Y + head) / 2.0, z], [0.8, head - STAGE_Y, 0.8], GOLD, material="metal")
    b.box([sx1 - 0.4, (head + CC - 0.04) / 2.0, 0.0], [1.0, CC - 0.04 - head, sz1 - sz0 + 1.6], GOLD,
          material="metal")
    b.box([sx1 + 0.12, head + 1.0, 0.0], [0.04, 0.8, sz1 - sz0 + 1.0], TEAL, collide=False)
    for k in range(11):
        b.box([sx1 - 0.3, STAGE_Y + 0.15, sz0 + 0.8 + k * 1.44], [0.4, 0.3, 0.7], "#fff1b0", collide=False,
              material="neon")
    b.box([sx1 + 0.02, STAGE_Y - 0.25, 0.0], [0.04, 0.3, sz1 - sz0], GOLD, collide=False, material="metal")
    for z in (-5.6, 5.6):
        b.box([sx1 - 3.2, STAGE_Y + 1.6, z], [0.15, 3.2, 0.15], CHROME, material="metal")
        b.box([sx1 - 3.1, STAGE_Y + 3.3, z], [0.12, 1.0, 1.4], BLACK_LAC, decal="speakeasy_stand", collide=False)
    b.box([sx0 + 3.6, STAGE_Y + 0.8, -4.0], [1.2, 1.6, 3.0], BLACK_LAC)
    # the back bar: a mirror, bottles on its shelves; on the counter the
    # coffee urn and the teacups (it's a soda parlour, officer), the till
    bx0, bx1, bz0, bz1 = BAR
    wall_pic(b, "z-", Z0 + T, (bx0 + bx1) / 2.0, y + 8.6, 18.0, 2.4, "speakeasy_mirror", colour="#c8d8e0",
             frame=GOLD)
    for k in range(3):
        _bottles(b, bx0 + 0.9, bx1 - 0.9, y + 0.3 + k * 3.4, Z0 + T + 0.7, 7 + k)
    b.cyl([bx0 + 1.4, y + 4.9, bz0 + 0.8], [1.4, 2.2, 1.4], CHROME, material="metal")
    b.box([bx1 - 1.4, y + 4.4, bz0 + 0.8], [1.6, 1.2, 1.2], BRASS, material="metal")
    for k in range(6):
        b.cyl([bx0 + 4.0 + k * 2.6, y + 3.95, bz0 + 0.9], [0.6, 0.3, 0.6], "#f2f0ea", collide=False)
    for k in range(7):
        b.box([bx0 + 1.0 + k * 3.0, y + 1.8, bz1 + 0.02], [0.2, 3.2, 0.04], GOLD, collide=False, material="metal")
    # lamps on the booths' tables, little tables round the balcony
    for x in BOOTHS:
        b.cyl([x, y + TABLE_TOP + 0.5, Z1 - T - 3.0], [0.5, 1.0, 0.5], GOLD, collide=False, material="metal")
        b.box([x, y + TABLE_TOP + 1.3, Z1 - T - 3.0], [1.0, 0.6, 1.0], "#ffd27a", collide=False, material="neon")
    for x in (-35.0, -13.0, -2.0):
        _little_table(b, x, Z1 - T - 1.5, BAL)
    _little_table(b, CLUB_X1 - H - 1.6, -9.0, BAL, along="z")
    # the vestibule: coats behind the check, the sign over the door
    for k in range(6):
        b.box([CLUB_X1 + 1.2 + k * 0.8, y + 5.2, Z0 + T + 0.35], [0.6, 3.0, 0.5],
              ("#3a3a40", "#6a4a3a", "#2a2a3a", "#7a2a2a", "#4a4a30", "#1a1a1e")[k], collide=False)
    b.box([CLUB_X1 + 3.2, y + 6.8, Z0 + T + 0.15], [5.4, 0.2, 0.3], BRASS, material="metal")
    letters(b, CLUB_X1 + H, y + 7.6, -21.3, "MEMBERS ONLY", 0.7, "#1a1a1e", GOLD, facing="x+")
    # the kitchen: pots on the ranges, pans over the counter, sacks
    for x in (12.2, 17.4):
        b.cyl([x, y + COUNTER_TOP + 0.6, 2.0], [1.4, 1.2, 1.4], "#8a8e96", material="metal")
    for k in range(4):
        b.box([13.0 + k * 1.3, CC - 1.4, -7.6], [1.0, 0.1, 1.0], "#5a5e66", collide=False, material="metal")
        b.box([13.0 + k * 1.3, CC - 0.8, -7.6], [0.08, 1.2, 0.08], IRON, collide=False, material="metal")
    for k, (x, z) in enumerate(((21.0, -7.8), (23.2, -7.8), (21.0, -5.8))):
        b.box([x, y + 0.8, z], [1.8, 1.6, 1.6], "#d8c8a0")
    # the wine cellar: a tasting table at the far end
    _little_table(b, 25.5, 15.0, y, cloth="#5a2a24")
    # the laundry cellar: the boiler's flue, its pipes, the hooch in soap
    # crates, the night man's cot
    b.cyl([47.0, (y + 8.0 + CC) / 2.0, 9.0], [0.9, CC - y - 8.0, 0.9], IRON, material="metal")
    b.box([40.0, CC - 0.3, 9.0], [14.0, 0.6, 0.6], "#8a5a3a", material="metal")
    for x, z in ((33.4, -24.0), (36.0, -24.0)):
        b.box([x, y + 1.0, z], [2.4, 2.0, 2.4], "#a8946a", decal="speakeasy_soap")
    stamp(b, fx.bed("#5a5a48", 3.0, 7.0, "#c8c0b0"), 40.0, 15.3, y, 1)
    # ---- Sal's: bottles of tonic along the counter, the basins, the
    # radio, the price card, a calendar
    gy = GF
    for z in (2.0, 8.0, 14.0):
        b.box([XH1 + 1.2, gy + 3.4, z], [1.2, 0.2, 1.6], WHITE)
    for k in range(12):
        z = 1.5 + k * 1.15
        if abs(z - 2.0) < 1.0 or abs(z - 8.0) < 1.0 or abs(z - 14.0) < 1.0:
            continue
        b.cyl([XH1 + 0.9, gy + 3.2 + 0.6, z], [0.4, 1.2, 0.4],
              ("#2a6a5a", "#c8a050", "#8a2a4a", "#3a5a8a")[k % 4], collide=False, material="glass", alpha=0.85)
    b.box([26.0, gy + 1.8, ZM + H + 0.76], [2.4, 3.6, 1.4], WALNUT)
    b.box([26.0, gy + 2.4, ZM + H + 1.48], [1.6, 1.4, 0.04], "#c8a050", collide=False, decal="speakeasy_grille")
    wall_pic(b, "x+", X1 - T, 3.0, gy + 6.4, 3.4, 4.2, "speakeasy_prices", colour="#f2f0ea", frame=WALNUT)
    wall_pic(b, "z-", ZM + H, 20.0, gy + 6.6, 2.6, 3.4, "speakeasy_calendar", colour="#f2f0ea", frame=WALNUT)
    # the back room: chairs at the table, a hand truck; the broom closet's
    # sign over its door
    for z in (-19.6, -14.4):
        b.box([12.0, gy + 1.0, z], [1.6, 2.0, 1.6], WALNUT)
    b.box([8.0, gy + 2.0, -10.0], [0.3, 4.0, 0.3], IRON, material="metal")
    b.box([8.0, gy + 0.2, -9.4], [1.6, 0.4, 1.4], IRON, material="metal")
    letters(b, HID_B[0] - P, gy + 10.0, -8.3, "BROOMS", 0.7, "#6a4a38", "#f4ecd8", facing="x-")
    b.box([28.4, gy + 2.6, -4.2], [0.14, 5.2, 0.14], "#a07a52")
    b.box([27.6, gy + 2.6, -4.2], [0.14, 5.2, 0.14], "#a07a52")
    b.cyl([28.0, gy + 0.8, -5.6], [1.4, 1.6, 1.4], "#8a8e96", material="metal")
    # Rossi's: cigar boxes along the shelf, the telephone booth
    for k in range(10):
        b.box([-26.4 + k * 0.95, gy + 2.6 + 0.6 + 0.25, -2.0], [0.8, 0.5, 0.9],
              ("#c8402a", "#e8c060", "#6a3a1a", "#2a5a8a", "#f2f0ea")[k % 5], collide=False)
    b.box([-10.0, gy + 4.0, 14.6], [3.2, 8.0, 3.2], WALNUT)
    b.box([-10.0, gy + 4.4, 12.98], [2.2, 5.6, 0.06], "#cfe8ff", collide=False, material="glass", alpha=0.5)
    letters(b, -10.0, gy + 7.4, 12.96, "PHONE", 0.5, WALNUT, "#f4ecd8", facing="z-")
    # the loading room: the board of deliveries
    wall_pic(b, "x-", X0 + T, -18.0, gy + 6.0, 6.0, 3.6, "speakeasy_deliveries", colour="#2a3a2a", frame=WALNUT)
    # the hall: the letter boxes, a stand by the door
    wall_pic(b, "x+", XH1 - H, 14.0, gy + 4.6, 3.0, 2.4, "speakeasy_mail", colour="#c89a3a", frame=WALNUT)
    b.box([XH0 + H + 0.8, gy + 3.0, 13.6], [1.4, 6.0, 2.6], WALNUT)
    # the laundry: parcels on its shelves, washing in baskets
    for k in range(8):
        b.box([44.8 + k * 1.05, gy + 0.3 + 2.6 + 0.5, Z1 - T - 0.8], [0.9, 0.7, 0.9], "#c8b898", collide=False,
              decal="speakeasy_parcel")
    for x, z in ((48.0, -10.0), (51.0, -6.0)):
        b.cyl([x, gy + 0.8, z], [2.2, 1.6, 2.2], "#c8a878")
        b.cyl([x, gy + 1.7, z], [1.9, 0.2, 1.9], "#f2f0ea", collide=False)
    # the laundry's rack of pressed shirts in paper, its scale and its bell
    b.box([50.0, gy + 6.4, 1.0], [0.2, 0.2, 9.0], CHROME, material="metal")
    for z in (-3.2, 5.2):
        b.box([50.0, gy + 3.2, z + 0.1], [0.2, 6.4, 0.2], CHROME, material="metal")
    for k in range(8):
        b.box([50.0, gy + 5.2, -2.2 + k * 1.05], [1.6, 2.2, 0.16], ("#f2f0ea", "#e8eef8", "#f2e8d8")[k % 3],
              collide=False)
    b.box([35.0, gy + 3.2 + 0.4, 6.0], [1.4, 0.8, 1.0], "#8a8e96", material="metal")
    b.cyl([35.0, gy + 3.2 + 1.2, 6.0], [1.2, 0.1, 1.2], BRASS, material="metal")
    b.sphere([40.6, gy + 3.2 + 0.25, 6.0], [0.6, 0.5, 0.6], BRASS, material="metal")
    # the cellars' beams
    for x in (15.0, 22.0):
        b.box([x, CC - 0.44, (4.0 + Z1 - T) / 2.0 + 0.15], [0.8, 0.8, Z1 - T - 4.0 - 0.3], "#3a2a1a")
    for z in (-20.0, -4.0, 10.0):
        b.box([(X1 + 47.0) / 2.0, CC - 0.44, z], [47.0 - X1 - 0.2, 0.8, 0.8], "#3a2a1a")
    # ---- the gaming parlor: the cashier's cage, the race board, spittoons
    fy = F1
    cx0, cz0 = X0 + T, 11.0
    b.box([cx0 + 2.8, fy + 1.8, cz0], [5.6, 3.6, 0.8], MAHOGANY)
    b.box([cx0 + 5.6, fy + 1.8, (cz0 + Z1 - T) / 2.0], [0.8, 3.6, Z1 - T - cz0], MAHOGANY)
    for k in range(9):
        b.box([cx0 + 0.4 + k * 0.62, fy + 5.6, cz0], [0.12, 4.0, 0.12], BRASS, material="metal")
    for k in range(9):
        b.box([cx0 + 5.6, fy + 5.6, cz0 + 0.4 + k * 0.62], [0.12, 4.0, 0.12], BRASS, material="metal")
    b.box([cx0 + 2.8, fy + 7.7, cz0], [5.6, 0.2, 0.3], BRASS, material="metal")
    b.box([cx0 + 5.6, fy + 7.7, (cz0 + Z1 - T) / 2.0], [0.3, 0.2, Z1 - T - cz0], BRASS, material="metal")
    letters(b, cx0 + 2.8, fy + 8.4, cz0 - 0.4, "CASHIER", 0.6, "#1a1a1e", GOLD, facing="z-")
    wall_pic(b, "x-", X0 + T, -10.0, fy + 6.0, 9.0, 4.4, "speakeasy_races", colour="#1a1a1e", frame=GOLD)
    for x, z in ((-26.0, 8.6), (-20.0, -0.4), (-36.0, -16.0)):
        b.cyl([x, fy + 0.5, z], [0.9, 1.0, 0.9], BRASS, material="metal")
    # Big Lou's office: the cabinets, the ward map, the bar cart, the
    # window-door's leaves folded back
    for x in (21.0, 23.4):
        b.box([x, fy + 2.6, ZM + H + 1.06], [2.2, 5.2, 2.0], "#5a5e56", material="metal")
    wall_pic(b, "x-", XH1 + H, 10.0, fy + 6.6, 6.0, 4.4, "speakeasy_wards", colour="#e8dcb8", frame=WALNUT)
    wall_pic(b, "x+", X1 - T, 13.6, fy + 6.6, 3.6, 4.4, "speakeasy_lou", colour="#5a4a3a", frame=GOLD)
    b.box([26.6, fy + 1.4, 15.6], [2.4, 2.8, 1.4], WALNUT)
    for k in range(4):
        b.cyl([25.8 + k * 0.5, fy + 2.8 + 0.6, 15.6], [0.4, 1.2, 0.4], ("#c8a050", "#6a3a1a")[k % 2],
              collide=False, material="glass", alpha=0.8)
    # the counting room: banker's lamps, ledgers, the big scale
    for x in (12.0, 22.0):
        b.cyl([x + 2.2, fy + TABLE_TOP + 0.4, -17.2], [0.5, 0.8, 0.5], BRASS, material="metal")
        b.box([x + 2.2, fy + TABLE_TOP + 1.0, -17.2], [1.4, 0.4, 0.7], "#2a8a4a", material="neon")
        b.box([x - 2.0, fy + TABLE_TOP + 0.2, -14.6], [1.6, 0.4, 1.2], "#5a2a1a")
    b.box([26.6, fy + 2.0, -27.4], [2.6, 4.0, 2.2], "#3a3e44", material="metal")
    b.cyl([26.6, fy + 4.6, -27.4], [1.6, 1.2, 1.6], BRASS, material="metal")
    # ---- the lookout: the telephone, the buzzer to downstairs
    sy = F2
    b.box([-12.0, sy + 1.2, 15.2], [2.2, 2.4, 1.6], WALNUT)
    b.box([-12.0, sy + 2.7, 15.2], [0.8, 0.6, 0.6], BLACK_LAC, collide=False)
    b.box([XH0 - H - 0.08, sy + 5.0, 12.0], [0.12, 0.8, 0.6], "#c83a2a", collide=False)
    # the gin room: the copper pot of the still, empties in crates
    b.cyl([-29.0, sy + 2.4, -16.0], [3.0, 4.8, 3.0], "#b8683a", material="metal")
    b.cone([-29.0, sy + 5.6, -16.0], [3.0, 1.6, 3.0], "#b8683a", material="metal")
    for x, z in ((-16.0, -27.0), (-13.4, -27.0), (-16.0, -24.4)):
        b.box([x, sy + 0.9, z], [2.4, 1.8, 2.4], "#8a6a44")
        for k in range(4):
            b.cyl([x - 0.6 + (k % 2) * 1.2, sy + 2.2, z - 0.6 + (k // 2) * 1.2], [0.5, 0.8, 0.5], "#cfe8ff",
                  collide=False, material="glass", alpha=0.6)
    # Lou's apartment: the wardrobe, a floor lamp, the rug
    b.box([11.0, sy + 4.0, ZM + H + 1.26], [5.0, 8.0, 2.4], WALNUT)
    b.cyl([27.0, sy + 3.0, 3.0], [0.3, 6.0, 0.3], BRASS, material="metal")
    b.cone([27.0, sy + 6.6, 3.0], [2.0, 1.4, 2.0], "#f2d8a8", collide=False)
    b.box([16.0, sy + 0.05, 6.0], [10.0, 0.06, 6.0], "#8a2a3a", collide=False, decal="speakeasy_rug")
    # the singer's room: dresses on the rack, the screen, flowers, a trunk
    for k, col in enumerate(("#c83a6a", "#f2f0ea", "#1a1a1e", "#d8a838", "#5a2a8a")):
        b.box([21.8 + k * 1.1, sy + 2.6, -27.4], [0.9, 2.8, 0.6], col, collide=False)
    for k in range(3):
        b.box([13.0 + k * 1.6, sy + 3.0, -20.0], [1.5, 6.0, 0.2], "#e8d0b8", decal="speakeasy_screen")
    b.cyl([15.0, sy + 3.2 + 0.6, -27.6], [0.6, 1.2, 0.6], "#cfe8ff", collide=False, material="glass", alpha=0.6)
    for k in range(5):
        a = k * 1.256
        b.sphere([15.0 + math.cos(a) * 0.5, sy + 4.9, -27.6 + math.sin(a) * 0.4], [0.7, 0.7, 0.7],
                 ("#c83a3a", "#f2f0ea", "#ff9ac8")[k % 3], collide=False)
    b.box([26.0, sy + 1.2, -6.0], [4.0, 2.4, 2.4], "#6a3a2a")
    # ---- the roof: the billboard to the street, the loft's mesh and
    # perches, the washing lines' posts, its own puddles
    ry = ROOF
    b.box([-25.0, ry + 9.5, 15.0], [22.0, 9.0, 0.5], "#3a3a40")
    wall_pic(b, "z-", 15.25, -25.0, ry + 9.5, 21.0, 8.4, "speakeasy_billboard", colour="#f2e8c8", frame="#2a2a30")
    for x in (-34.0, -16.0):
        b.box([x, ry + 7.0, 14.4], [0.5, 14.0, 0.5], IRON, material="metal")
        b.box([x, ry + 5.0, 11.0], [0.4, 0.4, 6.4], IRON, material="metal")
        b.box([x, ry + 2.5, 8.0], [0.4, 5.0, 0.4], IRON, material="metal")
    for k in range(5):
        b.box([-33.0 + k * 4.0, ry + 13.6, 15.5], [0.6, 0.4, 0.6], IRON, collide=False, material="metal")
        b.box([-33.0 + k * 4.0, ry + 13.3, 16.0], [0.5, 0.4, 0.6], "#fff4c8", collide=False, material="neon")
    b.box([18.0, ry + 2.6, -17.4], [7.6, 4.4, 0.1], "#5a5e66", collide=False, material="glass", alpha=0.35)
    for k in range(3):
        b.box([15.4 + k * 2.6, ry + 5.6, -17.2], [1.8, 0.2, 0.6], "#7a6a5a")
    for x, z in ((-36.0, -10.0), (-4.0, -10.0), (8.0, 4.0), (26.0, 4.0)):
        b.box([x, ry + 3.3, z], [0.4, 6.6, 0.4], "#6a5a4a")
    for x0, x1, z in ((-36.0, -4.0, -10.0), (8.0, 26.0, 4.0)):
        b.box([(x0 + x1) / 2.0, ry + 6.4, z], [x1 - x0, 0.06, 0.06], "#e8e8e0", collide=False)
    for x, z, w, d in ((-12.0, 2.0, 5.0, 3.0), (6.0, -14.0, 4.0, 2.6), (20.0, 8.0, 6.0, 3.0)):
        b.box([x, ry + 0.07, z], [w, 0.04, d], "#1a2030", collide=False, material="glass", alpha=0.6)
    # tar paper on the roof, round the hut's well
    for piece in carve((X0 + T, X1 - T, Z0 + T, Z1 - T), [(HALL_A[0] - P, HALL_A[1] + P, -22.0, -4.0)]):
        tiled(b, piece, ry, "#3a3a40", "speakeasy_tar", 10.0)
    # the deck the water tower stands on, a step up, and its own rail
    b.box([-26.0, ry + 0.5, 6.0], [16.0, 1.0, 12.0], "#5a4a3a", decal="planks")
    for x in (-33.6, -18.4):
        b.box([x, ry + 1.0 + 1.6, 1.0], [0.4, 3.2, 0.4], "#5a4a3a")
    b.box([-26.0, ry + 1.0 + 3.1, 1.0], [15.6, 0.2, 0.3], "#5a4a3a")
    # mushroom vents, a skylight over the parlor, the coping on the parapet
    for x, z in ((-14.0, -24.0), (12.0, -6.0), (-30.0, -6.0), (24.0, -26.0)):
        b.cyl([x, ry + 1.2, z], [0.8, 2.4, 0.8], "#8a8e96", material="metal")
        b.cyl([x, ry + 2.6, z], [1.8, 0.5, 1.8], "#8a8e96", material="metal")
    b.box([-22.0, ry + 0.8, -14.0], [8.0, 1.6, 6.0], "#5a5e66", material="metal")
    b.box([-22.0, ry + 1.65, -14.0], [7.4, 0.1, 5.4], "#cfe8ff", collide=False, material="glass", alpha=0.45)
    for k in range(3):
        b.box([-24.5 + k * 2.5, ry + 1.75, -14.0], [0.12, 0.12, 5.4], IRON, collide=False, material="metal")
    top = ROOF + 3.0
    for z, x0_, x1_ in ((Z0 + T / 2.0, X0, FE_X[0] - FE_L + 0.4), (Z0 + T / 2.0, FE_X[0] - 0.4, X1)):
        b.box([(x0_ + x1_) / 2.0, top + 0.15, z], [x1_ - x0_, 0.3, T + 0.2], STONE)
    for x in (X0 + T / 2.0, X1 - T / 2.0):
        b.box([x, top + 0.15, (Z0 + Z1) / 2.0], [T + 0.2, 0.3, Z1 - Z0 - 2.0 * T], STONE)
    # the laundry's flat roof: a skylight, the line's posts
    b.box([40.0, F1 + 0.6, 6.0], [6.0, 1.2, 4.0], "#8a8e96", material="metal")
    b.box([40.0, F1 + 1.25, 6.0], [5.4, 0.1, 3.4], "#cfe8ff", collide=False, material="glass", alpha=0.5)
    for x in (33.0, 51.0):
        b.box([x, F1 + 3.3, -6.0], [0.4, 6.6, 0.4], "#6a5a4a")
    b.box([42.0, F1 + 6.4, -6.0], [18.0, 0.06, 0.06], "#e8e8e0", collide=False)
    # ---- the street: the trolley wire on its span wires, a police call
    # box, a mail box, a manhole with steam coming off it
    for x in (-50.0, -10.0, 30.0, 70.0):
        for z in (25.2, 52.8):
            b.cyl([x, 9.4, z], [0.6, 18.8, 0.6], "#3a3e44", material="metal")
        b.box([x, 18.2, 39.0], [0.12, 0.2, 27.6], "#2a2a30", material="metal")
    b.box([0.0, 18.08, TRACK_Z], [158.0, 0.14, 0.14], "#2a2a30", collide=False, material="metal")
    b.cyl([-44.0, 2.6, 24.6], [0.8, 5.2, 0.8], "#1e3a7a", material="metal")
    b.box([-44.0, 5.8, 24.6], [1.4, 1.6, 1.0], "#1e3a7a", material="metal")
    b.box([-44.0, 6.9, 24.6], [0.6, 0.6, 0.6], "#ff4a3a", collide=False, material="neon")
    b.box([28.0, 1.8, 24.0], [1.6, 3.6, 1.6], "#1e3a6a", material="metal")
    b.cyl([28.0, 3.8, 24.0], [1.6, 0.6, 1.6], "#1e3a6a", material="metal")
    b.cyl([-2.0, 0.05, 45.0], [2.4, 0.1, 2.4], "#3a3a40", collide=False, material="metal")
    # a wanted poster in the alley, and the alley's telephone pole
    wall_pic(b, "z+", Z0, -12.0, 5.2, 3.0, 4.0, "speakeasy_wanted", colour="#e8dcb8", frame="#8a7a5a")
    b.cyl([-30.0, 11.0, -50.0], [0.9, 22.0, 0.9], "#5a4a3a")
    b.box([-30.0, 20.4, -50.0], [6.0, 0.4, 0.4], "#5a4a3a")


# ===================================================================== rigs
FAR_SIGNS = (
    # x, y, text, height, colour: the neon across the street
    (-64.0, 21.0, "HOTEL", 3.0, "#ff5a5a"),
    (-34.0, 14.0, "CHOP SUEY", 2.2, "#4affe0"),
    (-5.0, 25.0, "DANCING", 2.6, "#ff4aa8"),
    (25.0, 16.0, "DRUGS", 2.4, "#5affa0"),
    (60.0, 22.0, "TALKIES", 2.8, "#ffd84a"),
)


def _sign_width(text: str, h: float) -> float:
    return sum(h * 0.86 * (0.55 if ch == " " else 1.0) for ch in text)


def _rigs(b: ArenaArea, puddles: Sequence[Tuple[float, float, float, float]]) -> None:
    at = b.at
    sx0, sx1, sz0, sz1 = STAGE
    rig(b, "speakeasy_band", (sx0 + sx1) / 2.0, STAGE_Y, 0.0, 0.0)
    dx0, dx1, dz0, dz1 = DANCE
    cx, cz = (dx0 + dx1) / 2.0, (dz0 + dz1) / 2.0
    rig(b, "speakeasy_dancers", cx, CL + 0.06, cz, 0.0, r=5.0, n=4)
    rig(b, "speakeasy_mirrorball", cx, CC, cz, 0.0, drop=5.0, floor=CL + 0.08, rx=11.0, rz=8.0)
    rig(b, "speakeasy_doorman", CLUB_X1 - H, CL, -24.0, 0.0)
    rig(b, "speakeasy_bartender", -16.0, CL, -25.6, 0.0, dx0=-8.0, dx1=8.0)
    # upstairs: the tables, the still, the office, the music
    rig(b, "speakeasy_roulette", -24.0, F1 + 3.05, -14.0, 0.0)
    rig(b, "speakeasy_cards", -30.0, F1 + 3.0, 4.0, 0.0, seed=1)
    rig(b, "speakeasy_cards", -16.0, F1 + 3.0, 4.0, 0.0, seed=2)
    rig(b, "speakeasy_dice", -34.0, F1 + 3.0, -24.0, 0.0)
    rig(b, "speakeasy_still", -24.0, F2, -16.0, 0.0, pot=at(-29.0, F2 + 6.4, -16.0))
    rig(b, "speakeasy_ticker", 14.2, F1 + 3.2, 9.0, 0.0)
    rig(b, "speakeasy_phone", 19.8, F1 + 3.2, 8.2, 0.0)
    rig(b, "speakeasy_adder", 22.0, F1 + TABLE_TOP, -16.0, 0.0)
    rig(b, "speakeasy_gramophone", 8.0, F2 + 3.2, 14.0, 0.0)
    rig(b, "speakeasy_lookout", -18.0, F2, 15.0, 0.0)
    rig(b, "speakeasy_drunk", 25.5, CL, -26.0, 0.0)
    rig(b, "speakeasy_rats", 40.0, CL, 0.0, 0.0,
        path=[(31.7, CL, 16.2), (31.7, CL, -12.0), (39.6, CL, -28.3), (52.2, CL, -12.0), (52.2, CL, 4.0)])
    # the shops
    rig(b, "speakeasy_barber", XH1 + 4.6, GF, 8.0, 0.0)
    rig(b, "speakeasy_barberpole", 13.9, GF + 2.85, Z1 + 0.45, 0.0, h=4.3)
    rig(b, "speakeasy_press", 40.0, GF, -12.0, 0.0, dxs=[-6.0, 0.0, 6.0])
    rig(b, "speakeasy_laundry", 40.0, GF, -12.0, 0.0,
        lines=[[at(-36.0, ROOF + 6.4, -10.0), at(-4.0, ROOF + 6.4, -10.0)],
               [at(8.0, ROOF + 6.4, 4.0), at(26.0, ROOF + 6.4, 4.0)],
               [at(33.0, F1 + 6.4, -6.0), at(51.0, F1 + 6.4, -6.0)],
               [at(31.2, C0 - 0.4, -8.0), at(52.8, C0 - 0.4, -8.0)]])
    # the street, the alley, the roof
    rig(b, "speakeasy_streetcar", 0.0, 0.0, TRACK_Z, 0.0, span=100.0, wire=18.0)
    rig(b, "speakeasy_el", 0.0, EL_Y, (EL_Z[0] + EL_Z[1]) / 2.0, 0.0, span=112.0)
    rig(b, "speakeasy_wagon", (WAGON[0] + WAGON[1]) / 2.0, 0.0, (WAGON[2] + WAGON[3]) / 2.0, 0.0,
        len=WAGON[1] - WAGON[0], wide=WAGON[3] - WAGON[2])
    rig(b, "speakeasy_cat", -6.8, 3.2, -33.0, 0.0)
    rig(b, "speakeasy_pigeons", 18.0, ROOF + 4.8, -20.0, 0.0)
    rig(b, "speakeasy_neon", 0.0, 20.0, 57.7, 0.0,
        signs=[at(x, y, 57.7) + [round(_sign_width(t, h), 2), h, c] for x, y, t, h, c in FAR_SIGNS])
    rig(b, "speakeasy_puddles", 0.0, 0.06, 30.0, 0.0, pts=[(x, 0.06, z) for x, z, w, d in puddles],
        sizes=[[round(w, 2), round(d, 2)] for x, z, w, d in puddles])
    fx0, fx1 = FE_X
    rig(b, "speakeasy_drips", -20.0, 10.0, -36.0, 0.0,
        pts=[(fx0 - FE_L + 0.4, F1 - 0.6, FE_B[0] + 0.2), (fx0 - 0.6, F1 - 0.6, FE_B[0] + 0.2),
             (fx1 + 0.6, F2 - 0.6, FE_B[0] + 0.2), (fx1 + FE_L - 0.4, F2 - 0.6, FE_B[0] + 0.2),
             (fx0 - FE_L + 0.4, ROOF - 0.6, FE_B[0] + 0.2), (-24.0, GF + 8.2, Z1 + 3.4),
             (-14.0, GF + 8.2, Z1 + 3.4), (17.0, GF + 8.6, Z1 + 3.4), (25.0, GF + 8.6, Z1 + 3.4),
             (47.0, GF + 8.2, Z1 + 3.4), (49.0, F1 - 0.4, -36.0)])
    # ---- the house's own: the weather, the birds, the help
    rig(b, "wd_weather", 0.0, 70.0, 0.0, 0.0, weather="rain", r=90.0,
        inside=[[X0, X1, Z0, Z1, CL - 2.0, ROOF + 0.5], [X1, LX1, Z0, Z1, CL - 2.0, F1 + 0.5],
                [HALL_A[0] - P, HALL_A[1] + P, -22.0, -4.0, ROOF, ROOF + 10.0],
                [WAGON[0], WAGON[1] + 4.0, WAGON[2], WAGON[3], 0.0, 9.2],
                [EL_Z[0] - 100.0, EL_Z[0] + 100.0, EL_Z[0], EL_Z[1], 0.0, EL_Y]])
    rig(b, "wd_birds", -8.0, ROOF + 16.0, -6.0, 0.0, n=6, r=20.0, colour="#8a8e96", speed=0.3)
    rig(b, "wd_walker", -6.0, CL, -14.0, 0.0, look="waiter", carry="tray", speed=5.0, pause=2.0,
        path=[(-6.0, CL, -14.0), (-6.4, CL, 1.4), (-14.4, CL, 2.4), (-16.0, CL, 9.0)])
    rig(b, "wd_walker", -34.0, BAL, 12.6, 0.0, look="usher", carry="tray", speed=4.0, pause=3.0, seed=4,
        path=[(-36.0, BAL, 12.6), (-6.0, BAL, 12.6), (6.6, BAL, 11.6), (6.6, BAL, -16.0)])
    rig(b, "wd_walker", -40.0, 0.0, 22.4, 0.0, look="copper", carry="stick", speed=3.0, pause=4.0, seed=7,
        path=[(-38.0, 0.0, 22.2), (-12.0, 0.0, 21.4), (10.0, 0.0, 21.0), (26.0, 0.0, 19.6), (44.0, 0.0, 19.6)])
    # (the cooks at the range and the worktop; the newsboy by his kiosk;
    # Big Lou in his chair behind his desk with his cigar; a house man with
    # the racing form; the laundryman at his counter)
    rig(b, "wd_npc", 13.0, CL, -0.4, 0.0, act="stir", look="chef", top=3.2, pot=1, seed=1)
    rig(b, "wd_npc", 15.0, CL, -4.85, math.pi, act="chop", look="chef", top=3.2, seed=3)
    rig(b, "wd_npc", 29.4, 0.0, 21.6, 0.0, act="wave", look="newsboy", hold="newspaper", seed=5)
    rig(b, "wd_npc", 17.0, F1 + 0.4, 12.2, math.pi, act="sit", look="gent", seat=1.6, hold="cigar", seed=8)
    rig(b, "wd_npc", -36.0, F1, 14.2, 0.0, act="read", look="waiter", hold="newspaper", seed=6)
    rig(b, "wd_npc", 38.0, GF, 8.15, math.pi, act="work", style="write", look="laundryman", top=3.2, seed=9)
    # smoke: Lou's cigar, the card players', the manhole's steam, the
    # chimneys, the kitchen, the haze over the dance floor
    for x, y, z, n, rise, size, col, a, seed in (
            (17.0, F1 + 4.6, 11.4, 5, 5.0, 0.8, "#c8c8d0", 0.35, 1), (-30.0, F1 + 5.0, 4.0, 5, 6.0, 1.2, "#b8b8c0", 0.25, 2),
            (-16.0, F1 + 5.0, 4.0, 5, 6.0, 1.2, "#b8b8c0", 0.25, 3), (-2.0, 0.1, 45.0, 7, 9.0, 2.0, "#e8e8f0", 0.35, 4),
            (24.0, ROOF + 6.0, 10.0, 6, 12.0, 2.2, "#8a8a90", 0.4, 5), (-36.0, ROOF + 6.0, -20.0, 6, 12.0, 2.2, "#8a8a90", 0.4, 6),
            (12.2, CL + 4.4, 2.0, 5, 5.0, 1.0, "#f0f0f0", 0.3, 7), (-17.0, CL + 8.0, -6.0, 6, 5.0, 4.0, "#a8a8c0", 0.12, 8)):
        rig(b, "wd_smoke", x, y, z, 0.0, n=n, rise=rise, spread=1.0, size=size, colour=col, a=a, seed=seed)
    rig(b, "wd_fan", 16.0, C0, 7.0, 0.0, r=3.0, speed=2.4)
    rig(b, "wd_fan", -23.0, C1, -5.0, 0.0, r=3.4, speed=1.8, seed=1)
    rig(b, "wd_fan", 22.0, C1, 3.0, 0.0, r=2.8, speed=2.0, seed=2)
    rig(b, "wd_clock", XH1 - H - 0.06, GF + 6.5, 10.0, -math.pi / 2.0, r=1.4)
    rig(b, "wd_clock", X1 - T - 0.06, F1 + 7.0, -16.0, -math.pi / 2.0, r=1.2)
    rig(b, "wd_candles", -2.0, CL + 3.1, -3.0, 0.0,
        pts=[(x, CL + 3.1, z) for x, z in TABLES] + [(x, BAL + 2.8, Z1 - T - 1.5) for x in (-35.0, -13.0, -2.0)])


# ===================================================================== marks
def _box(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float) -> List[float]:
    return [round(x0 + b.ox, 2), round(x1 + b.ox, 2), round(z0 + b.oz, 2), round(z1 + b.oz, 2), y]


def _meta(b: ArenaArea) -> None:
    spawns = [(-24.0, -10.0), (-20.0, -10.0), (-16.0, -10.0), (-12.0, -10.0), (-24.0, -5.0), (-20.0, -5.0),
              (-16.0, -5.0), (-12.0, -5.0), (-16.0, 2.4), (-8.5, -2.0), (-30.0, -12.0), (-14.0, -17.0),
              (-9.0, -16.0), (-24.0, 13.0), (-20.0, -16.5), (-27.5, 13.5)]
    for x, z in spawns:
        b.team_spawn("start", x, CL, z, yaw=-1.5708)
    snap = dict(snap=True)
    # the club and the rooms under the street
    room(b, "the Blue Parrot", -14.0, CL, 9.0, [(-34.0, -14.0), (8.0, 14.0), (-37.0, 14.0)], **snap)
    room(b, "the dance floor", -17.0, CL, -6.0, [(-24.0, -1.0), (-10.0, -11.0)], **snap)
    room(b, "the bandstand", -34.0, STAGE_Y, 2.0, [(-31.0, 6.0)], **snap)
    room(b, "the bar", 6.0, CL, -26.0, [(-4.0, -26.0), (-20.0, -19.6)], **snap)
    room(b, "the balcony", -20.0, BAL, 13.6, [(-37.0, 13.6), (-4.0, 13.6), (6.4, 0.0)], **snap)
    room(b, "the vestibule", 13.0, CL, -18.0, [(13.0, -27.0)], **snap)
    room(b, "the kitchen", 20.0, CL, -4.0, [(26.0, -7.0)], **snap)
    room(b, "the wine cellar", 20.0, CL, 10.0, [(27.0, 8.0), (12.0, 14.0)], **snap)
    room(b, "the laundry cellar", 42.0, CL, -4.0, [(50.0, 14.0), (33.0, -26.0)], **snap)
    # the ground floor and the street
    room(b, "Sal's barbershop", 18.0, GF, 6.0, [(26.0, 2.0), (13.0, 15.0)], **snap)
    room(b, "the back room", 12.0, GF, -16.0, [(8.0, -20.0), (19.0, -27.0)], **snap)
    room(b, "Rossi's cigar store", -24.0, GF, 12.0, [(-36.0, 2.0), (-12.0, 15.0)], **snap)
    room(b, "the loading room", -20.0, GF, -14.0, [(-12.0, -26.0), (-24.0, -5.0)], **snap)
    room(b, "the hall", -1.0, GF, 8.0, [(2.0, -26.0)], **snap)
    room(b, "the laundry", 42.0, GF, 10.0, [(50.0, 2.0)], **snap)
    room(b, "the wash house", 36.0, GF, -20.0, [(42.0, -6.0)], **snap)
    room(b, "the street", 0.0, 0.0, 31.0, [(-36.0, 22.0), (30.0, 46.0), (44.0, 22.0), (-30.0, 48.0)], **snap)
    room(b, "the alley", -6.0, 0.0, -46.0, [(30.0, -50.0), (-34.0, -48.0), (40.0, -40.0)], **snap)
    # upstairs
    room(b, "the gaming parlor", -22.0, F1, -4.0, [(-36.0, -27.0), (-10.0, 14.0), (-34.0, 14.0)], **snap)
    room(b, "the first-floor landing", 2.0, F1, 10.0, [(-4.0, -26.0)], **snap)
    room(b, "Big Lou's office", 13.0, F1, 4.0, [(26.0, 14.0)], **snap)
    room(b, "the counting room", 17.0, F1, -22.0, [(26.0, -8.0)], **snap)
    room(b, "the laundry roof", 42.0, F1, 0.0, [(50.0, -24.0), (34.0, 14.0)], **snap)
    room(b, "the fire escape", -33.0, F1, -36.0, [(-15.0, F2 - F2 - 36.0)], roam=False)
    b.mark("clue", -15.0, F2, -36.0)
    room(b, "the lookout", -22.0, F2, 8.0, [(-10.0, 14.0)], **snap)
    room(b, "the gin room", -30.0, F2, -20.0, [(-12.0, -26.0)], **snap)
    room(b, "the top landing", 2.0, F2, 10.0, [], **snap)
    room(b, "Lou's apartment", 16.0, F2, 6.0, [(26.0, 2.0)], **snap)
    room(b, "the singer's room", 17.0, F2, -18.0, [(26.0, -6.0)], **snap)
    room(b, "the roof", -10.0, ROOF, 8.0, [(-36.0, -26.0), (26.0, -26.0), (20.0, 14.0)], **snap)
    # hiding places from the raid (anywhere the flashlights do not go)
    for x, y, z in ((20.0, CL, 10.0), (42.0, CL, -4.0), (-30.0, F2, -20.0), (-22.0, F2, 8.0), (16.0, F2, 6.0),
                    (17.0, F2, -18.0), (-10.0, ROOF, 8.0), (13.0, CL, -18.0), (20.0, CL, -4.0), (12.0, GF, -16.0)):
        cx, cz = clear_spot(b, x, y, z)
        b.mark("hide", cx, y, cz)
    # ---- every staircase
    za, zb = HALL_Z
    ma, mb = (HALL_A[0] + HALL_A[1]) / 2.0, (HALL_B[0] + HALL_B[1]) / 2.0
    stair(b, (ma, GF, za - 1.8), (ma, F1, zb + 1.6))
    stair(b, (mb, F1, zb + 1.8), (mb, F2, za - 1.6))
    stair(b, (ma, F2, za - 1.8), (ma, ROOF, -2.4))
    for lane_a, lane_b, zs in ((HID_A, HID_B, HID_Z), ((SVC[0] + 6.0, SVC[1]), (SVC[0], SVC[0] + 6.0), SVC_Z),
                               ((41.0, 47.0), (47.0, 53.0), (-29.0, -23.0, -15.0))):
        a, c = (lane_a[0] + lane_a[1]) / 2.0, (lane_b[0] + lane_b[1]) / 2.0
        stair(b, (a, CL, zs[2] + 1.8), (a, BAL, zs[1] - 1.6))
        stair(b, (c, BAL, zs[1] - 1.6), (c, GF, zs[2] + 1.6))
    x0, x1, zf = BAL_STAIRS[0]
    stair(b, ((x0 + x1) / 2.0, CL, zf - 9.8), ((x0 + x1) / 2.0, BAL, zf + 1.6))
    z0, z1, xf = BAL_STAIRS[1]
    stair(b, (xf - 9.8, CL, (z0 + z1) / 2.0), (xf + 1.6, BAL, (z0 + z1) / 2.0))
    fx0, fx1 = FE_X
    mfa, mfb = (FE_A[0] + FE_A[1]) / 2.0, (FE_B[0] + FE_B[1]) / 2.0
    stair(b, (fx1 + 1.6, 0.0, mfb), (fx0 - 1.6, F1, mfb))
    stair(b, (fx0 - 1.6, F1, mfa), (fx1 + 1.6, F2, mfa))
    stair(b, (fx1 + 1.6, F2, mfb), (fx0 - 1.6, ROOF, mfb))
    # ---- the spectators' shots
    b.camera(-10.0, 24.0, 90.0, -6.0, 8.0, 0.0)
    b.camera(16.0, CL + 9.0, 14.0, -26.0, CL + 3.0, -10.0)
    b.camera(-60.0, 60.0, -70.0, -6.0, 20.0, -10.0)
    club = _box(b, X0 + T, CLUB_X1 - H, Z0 + T, Z1 - T, CL)
    b.extra.update({
        "accent": "#ffd86a", "twist": "raid", "twist_every": [36.0, 50.0], "twist_for": 15.0,
        "twist_warn": 6.0, "round_seconds": 190.0,
        "raid_area": [club, _box(b, X0 + T, XH0 - H, Z0 + T, Z1 - T, F1), club,
                      _box(b, X0 + T, CLUB_X1 - H, BAL_Z, Z1 - T, BAL)],
        "raid_beams": 4,
        "wagon": b.at((WAGON[0] + WAGON[1]) / 2.0, 1.6, (WAGON[2] + WAGON[3]) / 2.0),
        "wagon_out": b.at((WAGON[0] + WAGON[1]) / 2.0, 0.0, 23.0),
    })


def build(b: ArenaArea) -> None:
    rng = random.Random(1927)
    ground(b, WET, soil="#3a3430", holes=[(X0, LX1, Z0, Z1)])
    perimeter(b, 20.0, "#2a2a30")
    walls = _walls()
    walls.build(b)
    _slabs(b)
    _stairs(b)
    _fire_escape(b)
    _laundry_stair(b)
    _rooms(b, walls)
    _furnish_club(b)
    _furnish_up(b)
    laid = _outside(b, rng)
    _facade(b)
    _details(b)
    _elevated(b, rng)
    # the ground out past the edge (round the hole the basement is dug in),
    # the city beyond it
    reach = 220.0
    for piece in carve(rect(-HALF[0] - b.margin - reach, HALF[0] + b.margin + reach, -HALF[1] - b.margin - reach,
                            HALF[1] + b.margin + reach), [(X0, LX1, Z0, Z1)]):
        x0, x1, z0, z1 = piece
        b.box([(x0 + x1) / 2.0, -1.05, (z0 + z1) / 2.0], [x1 - x0, 2.0, z1 - z0], "#1a1c22", collide=False)
    backdrop(b, "city", 0.0, rng, colours=["#14141c", "#1a1a24", "#201c26"])
    _rigs(b, laid)
    _meta(b)
