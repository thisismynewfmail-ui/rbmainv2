"""The Paragon Opera House -- a gilded opera house on a snowy night in 1899.

Layout (north is -z; the square is to the south, +z)::

    z -82 +===================== the scene dock yard ======================+
          | STAGE LEFT  |            THE STAGE             |  STAGE RIGHT  |
          | (the prompt |  (the fly tower over it; the     |  (the pin     |
          |  corner)    |   trap room, the cellar lake and |   rail, the   |
          |             |   the prop store underneath)     |   stage door) | the
    z -50 +=============+=====( the proscenium )===========+===============+ STAGE
          | the WEST    |  the orchestra pit               |  the EAST     | DOOR
          | CORRIDOR    |  THE STALLS (raked, boxes along  |  CORRIDOR     | ALLEY
          | (stairs)    |  both sides, the dress circle    |  (stairs)     |
    z -10 +-------------+  and the gods behind) -----------+---------------+
          | the GLACIER |  THE GRAND STAIRCASE             |  the SMOKING  |
          | SALON       |  (open to the skylight)          |  ROOM         |
    z  14 +-------------+----------------------------------+---------------+
          | BOX OFFICE  |  THE VESTIBULE                   |  CLOAKROOM    |
    z  38 +=============+====== the portico, the steps =====+===============+
              the SQUARE: the frozen fountain, the carriage, the cafe

Upstairs (17): the Grand Foyer and its loggia over the square, the Salons of
the Moon and the Sun at its ends, the galleries round the grand staircase,
the dress circle, eight boxes (Box Five nearest the stage, west), the box
corridors, and backstage the dressing rooms (the prima donna's mirror is a
door) and the costume workshop.  Above (30): the gods, the Foyer de la
Danse, the archive, the chandelier room, the paint frame and the fly
galleries.  The roof (43): Apollo and his lyre, the dome, the snow.  Under
the stage (-8): the trap room, the cellar lake and the prop store.

The twist is the overture: the house lights go down and the follow spot
picks out one guest after another -- whoever stands in it is seen by all.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import (ArenaArea, Surfaces, backdrop, carve, flight, ground, lamp_post, letters, perimeter,
                   plate, rect, slab, step_paint, strip_light)
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import B, BLACK, C, K, R, S, WHITE, place, stamp
from ..prop_panic.furniture import COUNTER_TOP, TABLE_TOP
from ..prop_panic.rooms import DECAL_TILE, covering, grow, interior, skirt, tiled
from .common import Walls, candelabra, chandelier, clear_spot, hang, rig, room, stair

HALF = (128.0, 120.0)
SKY = {"top": "#0a0e22", "horizon": "#3e4262", "sun": [0.25, 0.45, 0.6], "clouds": 0.85,
       "tint": "#c8d0f0"}
AMBIENT = "#5c6488"
GROUND = "#e4e8f0"
FOG = 520.0

# ------------------------------------------------------------------ palette
STONE = "#d8c8a0"          # the cream limestone of the front
STONE_DARK = "#a89470"
STONE_PALE = "#ece2c8"
GILT = "#d8b040"
GILT_DARK = "#a8842a"
VELVET = "#8a1a24"
VELVET_DARK = "#5a0e16"
MARBLE = "#e8e4dc"
MARBLE_GREEN = "#2a5a4a"
ONYX = "#c8a070"
COPPER = "#4a8a72"         # the verdigris of the dome and the roofs
ZINC = "#6a7480"
SNOW = "#eef2f8"
COBBLE = "#6a6a74"
WOOD_STAGE = "#8a6a44"
WOOD_DARK = "#4a2e1a"
IRON = "#2a2a30"
LAMP = "#ffd88a"
CREAM_WALL = "#efe3c8"
IVORY = "#f4ecd8"

# ----------------------------------------------------------------- levels
T, P = 1.2, 0.6
F1 = 4.5                   # the ground floor, up on its podium
STAGE = 7.5                # the boards
CELLAR = -8.0              # under the stage
F2, F3, ROOF = 17.0, 30.0, 43.0
C1, C2, C3 = F2 - 0.6, F3 - 0.6, ROOF - 0.6
FLY_TOP = 60.0
X0, X1, Z0, Z1 = -56.0, 56.0, -82.0, 38.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
XW, XE = -36.0, 36.0       # the auditorium's and the stair hall's side walls
ZP, ZA, ZF = -50.0, -10.0, 14.0   # the proscenium, the back of the house, the front block
H = T / 2.0
DOOR = 9.0
XFW, XFE = -20.0, 20.0     # the front block's partitions downstairs
XSW, XSE = -40.0, 40.0     # upstairs: the salons at the ends of the foyer
XDR = -30.0                # backstage: the dressing rooms' wall, over stage left
XCW = 30.0                 # the costume workshop's, over stage right
XSH = -48.6                # the shaft of the hidden stair behind the mirror

# the stairs (x0, x1, z0, z1 of their wells)
GRAND_C = (-8.0, 8.0, 0.0, 12.0)            # F1 up to the landing, toward -z
LANDING = (-22.0, 22.0, -8.0, 0.0)          # LAND_Y
LAND_Y = (F1 + F2) / 2.0
GRAND_W = (-22.0, -12.0, 0.0, 10.0)         # the landing up to F2, toward +z
GRAND_E = (12.0, 22.0, 0.0, 10.0)
SVC_W = (-54.8, -48.8, -44.0, -24.0)        # west service stair (F1 -> F2 -> F3)
SVC_E = (48.8, 54.8, -44.0, -24.0)
CEL_W = (-38.0, -32.0, -76.0, -56.0)        # stage left down to the cellar
CEL_E = (32.0, 38.0, -76.0, -56.0)
BACK = (24.0, 29.7, -68.0, -56.0)           # stage right up to the workshop, F2
SECRET = (-54.8, -48.9, -75.0, -63.0)       # the mirror's stair, F2 down to the boards
ROOFST = (36.6 + 1.0, 42.6, -9.4, 4.0)      # the east block, F3 up to the roof (x0, x1, z0, z1)
PIT = (-22.0, 22.0, -49.4, -41.0)
STEPS_W = (-32.0, -26.0, -49.4, -41.0)      # the stalls up to the boards, beside the pit
STEPS_E = (26.0, 32.0, -49.4, -41.0)
ARCH = (-20.0, 20.0)                        # the proscenium opening
ARCH_TOP = 27.0


def _w(b: ArenaArea, x: float, y: float, z: float) -> List[float]:
    return b.at(x, y, z)


def _wrect(b: ArenaArea, r: Tuple[float, float, float, float]) -> List[float]:
    x0, x1, z0, z1 = r
    return [round(x0 + b.ox, 2), round(x1 + b.ox, 2), round(z0 + b.oz, 2), round(z1 + b.oz, 2)]


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(GILT_DARK, GILT_DARK)
    d1 = lambda a, c, head=F1 + DOOR: (a, c, F1, head, "door")            # noqa: E731
    d2 = lambda a, c, head=F2 + DOOR: (a, c, F2, head, "door")            # noqa: E731
    d3 = lambda a, c, head=F3 + DOOR: (a, c, F3, head, "door")            # noqa: E731
    ds = lambda a, c, head=STAGE + DOOR: (a, c, STAGE, head, "door")      # noqa: E731
    win = lambda a, c, y0, y1: (a, c, y0, y1, "win")                      # noqa: E731
    # ---- the front: the doors under the portico, the loggia's doors
    # upstairs, windows up the rest
    front = [d1(-14.0, -8.0, F1 + 10.0), d1(-3.0, 3.0, F1 + 10.0), d1(8.0, 14.0, F1 + 10.0),
             win(-46.0, -40.0, F1 + 2.5, F1 + 9.5), win(-32.0, -26.0, F1 + 2.5, F1 + 9.5),
             win(26.0, 32.0, F1 + 2.5, F1 + 9.5), win(40.0, 46.0, F1 + 2.5, F1 + 9.5),
             d2(-30.0, -25.0, F2 + 10.0), d2(-17.0, -12.0, F2 + 10.0), d2(12.0, 17.0, F2 + 10.0),
             d2(25.0, 30.0, F2 + 10.0),
             win(-50.0, -45.0, F2 + 2.0, F2 + 10.0), win(45.0, 50.0, F2 + 2.0, F2 + 10.0),
             win(-4.0, 4.0, F2 + 3.0, F2 + 10.0)]
    for x in (-46.0, -30.0, -17.0, -2.0, 13.0, 26.0, 42.0):
        front.append(win(x, x + 4.0, F3 + 2.5, F3 + 9.0))
    w.add("x", Z1 - H, IX0, IX1, 0.0, ROOF, STONE, front, t=T, floor=F1, out=1)
    # ---- the back of the stage house: the scene dock's great door
    back = [ds(32.0, 44.0, STAGE + 14.0)]
    for x in (-46.0, -38.0, 34.0, 42.0):
        back.append(win(x, x + 4.0, F2 + 3.0, F2 + 9.0))
        back.append(win(x, x + 4.0, F3 + 3.0, F3 + 9.0))
    w.add("x", Z0 + H, IX0, IX1, CELLAR - 2.2, ROOF, STONE, back, t=T, floor=STAGE, out=-1)
    # ---- the sides: the stage house's (down to the cellar) and the rest
    west_stage = [win(-62.0, -56.0, F3 + 3.0, F3 + 9.0), win(-76.0, -70.0, F3 + 3.0, F3 + 9.0)]
    east_stage = [ds(-72.0, -66.0), win(-62.0, -56.0, F2 + 3.0, F2 + 9.0),
                  win(-76.0, -70.0, F2 + 3.0, F2 + 9.0), win(-62.0, -56.0, F3 + 3.0, F3 + 9.0),
                  win(-76.0, -70.0, F3 + 3.0, F3 + 9.0)]
    w.add("z", X0 + H, Z0, ZP + H, CELLAR - 2.2, ROOF, STONE, west_stage, t=T, floor=STAGE, out=-1)
    w.add("z", X1 - H, Z0, ZP + H, CELLAR - 2.2, ROOF, STONE, east_stage, t=T, floor=STAGE, out=1)
    west = [d1(-2.0, 4.0, F1 + 10.0), win(6.0, 11.0, F1 + 2.5, F1 + 9.5),
            win(-18.0, -13.0, F1 + 2.5, F1 + 9.5)]
    east = [d1(-20.0, -15.0, F1 + 9.0), win(6.0, 11.0, F1 + 2.5, F1 + 9.5),
            win(-6.0, -1.0, F1 + 2.5, F1 + 9.5)]
    for side in (west, east):
        for z in (-18.0, -6.0, 6.0, 20.0, 30.0):
            side.append(win(z, z + 4.5, F2 + 3.0, F2 + 9.5))
            side.append(win(z, z + 4.5, F3 + 3.0, F3 + 9.0))
    w.add("z", X0 + H, ZP + H, Z1, 0.0, ROOF, STONE, west, t=T, floor=F1, out=-1)
    w.add("z", X1 - H, ZP + H, Z1, 0.0, ROOF, STONE, east, t=T, floor=F1, out=1)
    # ---- the auditorium's and the stair hall's side walls: the stalls'
    # side doors, the salons', the boxes upstairs, the slips above them
    boxes = [(-48.2, -43.8), (-41.4, -37.0), (-34.6, -30.2), (-27.8, -23.4)]
    for x in (XW, XE):
        holes = [d1(-16.0, -11.6), d1(0.0, 6.0), d2(-2.0, 2.4), d3(-2.0, 2.4),
                 d3(-34.6, -30.2), d3(-27.8, -23.4)]
        holes += [d2(a, c) for a, c in boxes]
        w.add("z", x, ZP + H, ZF - H, 0.0, ROOF, CREAM_WALL, holes, t=T, floor=F1)
    # ---- the back of the house: the stalls' doors, the circle's, the gods'
    w.add("x", ZA, XW + H, XE - H, 0.0, ROOF, CREAM_WALL,
          [d1(-30.0, -25.6), d1(25.6, 30.0), d2(-31.0, -26.6), d2(26.6, 31.0),
           d3(-31.0, -26.6), d3(26.6, 31.0)], t=T, floor=F1)
    # ---- the front block's back wall: the vestibule onto the grand stair,
    # the foyer's three arches onto the gallery, the end rooms' doors
    w.add("x", ZF, IX0, IX1, 0.0, ROOF, CREAM_WALL,
          [d1(-18.0, 18.0, F1 + 11.0), d1(-50.0, -45.6), d1(45.6, 50.0),
           d2(-18.0, -10.0, F2 + 10.0), d2(-4.0, 4.0, F2 + 10.0), d2(10.0, 18.0, F2 + 10.0),
           d2(-50.0, -45.6), d2(45.6, 50.0), d3(-4.0, 4.0), d3(-50.0, -45.6), d3(45.6, 50.0)],
          t=T, floor=F1)
    # ---- the proscenium: the arch, the pass doors from the steps, the
    # pass doors upstairs into the dressing rooms and the workshop
    w.add("x", ZP, IX0, IX1, CELLAR - 2.2, ROOF, CREAM_WALL,
          [(ARCH[0], ARCH[1], STAGE, ARCH_TOP, "open"), ds(-32.0, -26.0), ds(26.0, 32.0),
           (VAULT[0], VAULT[1], CELLAR, CELLAR + DOOR, "open"),
           d2(-46.0, -41.6), d2(41.6, 46.0), d3(-46.0, -41.6), d3(41.6, 46.0)],
          t=T, floor=STAGE)
    # ---- partitions: the front block, the side blocks, the boxes
    for x in (XFW, XFE):
        w.add("z", x, ZF + H, IZ1, F1, C1, CREAM_WALL, [d1(22.0, 26.4)])
    for x in (XSW, XSE):
        w.add("z", x, ZF + H, IZ1, F2, C2, CREAM_WALL, [d2(22.0, 26.4)])
        w.add("z", x, ZF + H, IZ1, F3, C3, CREAM_WALL, [d3(22.0, 26.4)])
    for lo, hi, a, c in ((IX0, XW - H, -46.0, -41.6), (XE + H, IX1, 41.6, 46.0)):
        w.add("x", ZA, lo, hi, F1, C1, CREAM_WALL, [d1(a, c)])
        w.add("x", ZA, lo, hi, F2, C2, CREAM_WALL, [d2(a, c)])
        w.add("x", ZA, lo, hi, F3, C3, CREAM_WALL, [d3(a, c)])
    for sx in (-1.0, 1.0):
        lo, hi = (XW + H, -29.0) if sx < 0 else (29.0, XE - H)
        for z in (-42.6, -35.8, -29.0, -22.2):
            w.add("x", z, lo, hi, F2, C2, VELVET_DARK)
    # ---- backstage: the hidden stair's shaft (the mirror upstairs, a
    # panel in stage left), the dressing rooms, the workshop, the fly tower
    w.add("z", XSH, Z0 + T, ZP - H, STAGE, C2, CREAM_WALL,
          [ds(-80.0, -75.6), (-62.4, -58.0, F2, F2 + DOOR, "door")])
    w.add("x", -57.0, XSH + P / 2.0, XDR - P / 2.0, F2, C2, CREAM_WALL,
          [d2(-46.0, -41.6), d2(-36.0, -31.6)])
    w.add("z", -40.0, Z0 + T, -57.0 - P / 2.0, F2, C2, CREAM_WALL)
    w.add("z", XDR, Z0 + T, ZP - H, F2, FLY_TOP, CREAM_WALL, [d3(-62.0, -57.6)])
    w.add("z", XCW, Z0 + T, ZP - H, F2, FLY_TOP, CREAM_WALL, [d2(-72.4, -68.0), d3(-62.0, -57.6)])
    # ---- under the stage: the lake | the trap room | the prop store
    for x in (-26.0, 26.0):
        w.add("z", x, Z0 + T, ZP - H, CELLAR, STAGE - 0.6, "#5a5650",
              [(-70.0, -65.6, CELLAR, CELLAR + DOOR, "door")])
    return w


# ============================================================ small fittings
def _rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float,
          colour: str = GILT_DARK, height: float = 3.2, t: float = 0.5, cap: str = GILT) -> None:
    """A balustrade along ``axis`` at ``at``, from ``lo`` to ``hi``, standing
    on ``y``: a solid rail and a gilded cap rail on top of it."""
    if hi - lo < 0.05:
        return
    if axis == "x":
        b.box([(lo + hi) / 2.0, y + height / 2.0, at], [hi - lo, height, t], colour)
        b.box([(lo + hi) / 2.0, y + height + 0.1, at], [hi - lo, 0.2, t + 0.2], cap, material="metal")
    else:
        b.box([at, y + height / 2.0, (lo + hi) / 2.0], [t, height, hi - lo], colour)
        b.box([at, y + height + 0.1, (lo + hi) / 2.0], [t + 0.2, 0.2, hi - lo], cap, material="metal")


def _flight_rail(b: ArenaArea, x: float, near: float, far: float, y_near: float, y_far: float,
                 colour: str = GILT_DARK, rise: float = 2.0) -> None:
    """A balustrade up the side of a flight along z at ``x``: a post on
    every step, the way the treads were laid (kit.flight's arithmetic)."""
    steps = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(steps):
        top = y_near + dy * (i + 1)
        z = near + run * (i + 0.5)
        b.box([x, top + 1.5, z], [0.4, 3.0, abs(run)], colour)
        b.box([x, top + 3.1, z], [0.6, 0.2, abs(run)], GILT, material="metal")


def _column(b: ArenaArea, x: float, z: float, y0: float, y1: float, shaft: str = MARBLE_GREEN,
            cap: str = GILT, w: float = 1.6) -> None:
    """A column: a plinth, a round shaft, a gilded capital."""
    b.box([x, y0 + 0.4, z], [w + 0.8, 0.8, w + 0.8], STONE_PALE)
    b.cyl([x, (y0 + 0.8 + y1 - 0.9) / 2.0, z], [w, y1 - y0 - 1.7, w], shaft)
    b.box([x, y1 - 0.45, z], [w + 0.9, 0.9, w + 0.9], cap, material="metal")


def _seats(b: ArenaArea, x0: float, x1: float, z: float, y: float, facing: int = -1,
           colour: str = VELVET, step: float = 2.2) -> None:
    """A row of theatre seats from ``x0`` to ``x1`` facing -z (``facing``
    -1) or +z, their backs to the other side: each a solid seat and back."""
    run = x1 - x0 - 0.2
    # the row's seats are one bench to the feet, its backs one board, a
    # gilt strip along the top of the backs
    b.box([(x0 + x1) / 2.0, y + 0.7, z], [run, 1.4, 1.4], colour)
    b.box([(x0 + x1) / 2.0, y + 1.6, z - facing * 0.95], [run, 3.2, 0.5], VELVET_DARK)
    b.box([(x0 + x1) / 2.0, y + 3.25, z - facing * 0.95], [run, 0.1, 0.5], GILT, material="metal",
          collide=False)
    n = max(1, int(run // step))
    for k in range(1, n):
        # the arms between the seats, on the bench
        b.box([x0 + 0.1 + k * run / n, y + 1.6, z + facing * 0.1], [0.2, 0.4, 1.0], VELVET_DARK)


# ============================================================ floors, stairs
LANE_A_W = (-54.8, -50.2)
LANE_B_W = (-50.2, -45.6)
LANE_Z = (-44.0, -24.0)
VOID = (-22.0, 22.0, ZA + H, 8.0)
SKYLIGHT = VOID
TRAP = (-4.0, 4.0, -66.0, -60.0)
LAKE = (-50.0, -40.0, -74.0, -56.0)
# the vault stair: the west corridor straight down to the cellar lake
VAULT = (-42.6, -36.6, -49.4, -30.0)
VAULT_PIT = (-43.2, -36.0, -49.4, -29.4)
# the stalls' rake: (z0, z1, floor), the back aisle at the doors' level
TERRACES = [(-15.0, ZA - H, 4.5), (-19.0, -15.0, 3.9), (-23.0, -19.0, 3.3),
            (-27.0, -23.0, 2.7), (-31.0, -27.0, 2.1), (-41.0, -31.0, 1.5)]
SEAT_BLOCKS = [(-29.0, -17.0), (-12.0, 12.0), (17.0, 29.0)]
# the dress circle's and the gods' tiers: (z0, z1, below the floor)
TIERS = [(-15.2, ZA - H, 0.0), (-17.6, -15.2, -0.6), (-19.8, -17.6, -1.2), (-21.9, -19.8, -1.8)]
ROOF_HOLE = (46.0, 51.0, -9.4, 8.8)


def _floors(b: ArenaArea) -> None:
    front = rect(IX0, IX1, ZF + H, IZ1)
    west = rect(IX0, XW - H, ZP + H, ZF - H)
    east = rect(XE + H, IX1, ZP + H, ZF - H)
    hall = rect(XW + H, XE - H, ZA + H, ZF - H)
    lane_a = [rect(LANE_A_W[0], LANE_A_W[1], *LANE_Z), rect(-LANE_A_W[1], -LANE_A_W[0], *LANE_Z)]
    lane_b = [rect(LANE_B_W[0], LANE_B_W[1], *LANE_Z), rect(-LANE_B_W[1], -LANE_B_W[0], *LANE_Z)]
    # ---- the podium: the ground floor stands on solid stone
    for area in [front, east, hall] + carve(west, [rect(*VAULT)]):
        slab(b, area, F1, F1, "#8a7a62")
    # ---- the stalls, raked down to the pit, and the pit
    for z0, z1, top in TERRACES:
        slab(b, rect(XW + H, XE - H, z0, z1), top, top, VELVET_DARK)
    for x0, x1 in ((XW + H, PIT[0]), (PIT[1], XE - H)):
        for piece in carve(rect(x0, x1, ZP + H, PIT[3]), [STEPS_W[:2] + STEPS_W[2:], STEPS_E[:2] + STEPS_E[2:]]):
            slab(b, piece, 1.5, 1.5, VELVET_DARK)
    slab(b, rect(*PIT), 0.6, 0.6, "#3a2418")
    # ---- the boards and what is under them
    stage = rect(IX0, IX1, IZ0, ZP - H)
    plate(b, carve(stage, [rect(*CEL_W), rect(*CEL_E), rect(*TRAP)]), STAGE, 0.6, "#5a4028")
    plate(b, carve(stage, [rect(*LAKE)]), CELLAR, 2.2, "#4a4a50")
    slab(b, rect(*LAKE), CELLAR - 1.6, 0.6, "#2a3a38")
    # ---- upstairs
    gallery = carve(hall, [rect(*VOID)])
    plate(b, [front] + gallery, F2, 0.6, "#6a4a30")
    plate(b, carve(west, [lane_a[0]]) + carve(east, [lane_a[1]]), F2, 0.6, "#6a4a30")
    slab(b, rect(XW + H, -29.0, ZP + H, -21.9), F2, 0.6, VELVET_DARK)
    slab(b, rect(29.0, XE - H, ZP + H, -21.9), F2, 0.6, VELVET_DARK)
    for z0, z1, drop in TIERS:
        slab(b, rect(XW + H, XE - H, z0, z1), F2 + drop, 1.2, VELVET_DARK)
    slab(b, rect(XSH + P / 2.0, XDR + P / 2.0, IZ0, ZP - H), F2, 0.6, "#5a4a3a")
    slab(b, rect(XCW - P / 2.0, IX1, IZ0, ZP - H), F2, 0.6, "#5a4a3a")
    slab(b, rect(24.0, XCW - P / 2.0, -74.0, -68.0), F2, 0.6, "#5a4a3a")
    slab(b, rect(IX0, XSH - P / 2.0, -63.0, ZP - H), F2, F2 - STAGE, "#4a3a2a")
    # ---- above: the gods and the slips, the upper rooms, the fly galleries
    plate(b, [front] + gallery, F3, 0.6, "#6a4a30")
    plate(b, carve(west, [lane_b[0]]) + carve(east, [lane_b[1]]), F3, 0.6, "#6a4a30")
    slab(b, rect(XW + H, -29.0, ZP + H, -21.9), F3, 0.6, VELVET_DARK)
    slab(b, rect(29.0, XE - H, ZP + H, -21.9), F3, 0.6, VELVET_DARK)
    for z0, z1, drop in TIERS:
        slab(b, rect(XW + H, XE - H, z0, z1), F3 + drop, 1.2, VELVET_DARK)
    slab(b, rect(IX0, XDR - P / 2.0, IZ0, ZP - H), F3, 0.6, "#5a4a3a")
    slab(b, rect(XCW + P / 2.0, IX1, IZ0, ZP - H), F3, 0.6, "#5a4a3a")
    slab(b, rect(XDR + P / 2.0, -24.2, IZ0, ZP - H), F3, 0.6, "#3a2a1a")
    slab(b, rect(24.2, XCW - P / 2.0, IZ0, ZP - H), F3, 0.6, "#3a2a1a")
    # ---- the roof (the skylight, the roof stair's hatch)
    plate(b, [front, west] + carve(east, [rect(*ROOF_HOLE)]) + carve(hall, [rect(*SKYLIGHT)]),
          ROOF, 0.6, ZINC)
    slab(b, rect(XW + H, XE - H, ZP + H, ZA - H), ROOF, 0.6, ZINC)
    slab(b, rect(IX0, XDR - P / 2.0, IZ0, ZP - H), ROOF, 0.6, ZINC)
    slab(b, rect(XCW + P / 2.0, IX1, IZ0, ZP - H), ROOF, 0.6, ZINC)
    slab(b, rect(*SKYLIGHT), ROOF, 0.4, "#b8d0e0", material="glass", alpha=0.45)


def _stairs(b: ArenaArea) -> None:
    # ---- the grand staircase: up the middle to the landing, then the two
    # flights back to the gallery
    x0, x1, z0, z1 = GRAND_C
    flight(b, "z", z1, z0, -12.0, 12.0, F1, LAND_Y, MARBLE, fill=F1)
    slab(b, rect(*LANDING[:2], ZA + H, 0.0), LAND_Y, LAND_Y - F1, MARBLE)
    for lo, hi in ((-22.0, -12.0), (12.0, 22.0)):
        flight(b, "z", 0.0, 8.0, lo, hi, LAND_Y, F2, MARBLE, fill=F1)
    for x in (-11.75, 11.75):
        _flight_rail(b, x, 12.0, 0.0, F1, LAND_Y, ONYX)
    # its balustrades: up the central flight's sides, round the landing,
    # round the gallery's edge (open where the flights arrive)
    for x in (-22.0, 22.0):
        _rail(b, "z", x + (0.25 if x < 0 else -0.25), ZA + H, 0.0, LAND_Y, ONYX)
    for y in (F2, F3):
        _rail(b, "x", 8.25, -12.0 if y == F2 else -22.0, 12.0 if y == F2 else 22.0, y, ONYX)
        for x in (-22.0, 22.0):
            _rail(b, "z", x - (0.25 if x < 0 else -0.25), ZA + H, 8.0, y, ONYX)
    # the newels at the foot, lamps on them
    for x in (-13.0, 13.0):
        b.box([x, F1 + 2.6, 12.7], [1.6, 5.2, 1.6], ONYX)
        b.box([x, F1 + 5.4, 12.7], [1.9, 0.4, 1.9], GILT, material="metal")
        b.cyl([x, F1 + 7.0, 12.7], [0.4, 2.8, 0.4], GILT, material="metal")
        b.sphere([x, F1 + 8.9, 12.7], [1.4, 1.4, 1.4], LAMP, material="neon")
    # ---- the service stairs, west and east: F1 up to F2 in one lane, F2
    # up to F3 in the next
    for sx in (-1.0, 1.0):
        a0, a1 = (LANE_A_W if sx < 0 else (-LANE_A_W[1], -LANE_A_W[0]))
        c0, c1 = (LANE_B_W if sx < 0 else (-LANE_B_W[1], -LANE_B_W[0]))
        flight(b, "z", LANE_Z[1], LANE_Z[0], a0, a1, F1, F2, "#6a5a48", fill=F1)
        flight(b, "z", LANE_Z[0], LANE_Z[1], c0, c1, F2, F3, "#6a5a48", fill=F2)
        _rail(b, "x", LANE_Z[1] + 0.25, a0, a1, F2, WOOD_DARK)
        _rail(b, "x", LANE_Z[0] - 0.25, c0, c1, F3, WOOD_DARK)
        outer = c1 if sx < 0 else c0
        _rail(b, "z", outer + 0.25 * sx * -1.0, LANE_Z[0] - 0.5, LANE_Z[1], F3, WOOD_DARK)
        inner = c0 if sx < 0 else c1
        _rail(b, "z", inner - 0.25 * sx * -1.0, LANE_Z[0] - 0.5, LANE_Z[1], F3, WOOD_DARK)
    # ---- the stalls up to the boards, either side of the pit
    for x0, x1, z0, z1 in (STEPS_W, STEPS_E):
        flight(b, "z", z1, z0, x0, x1, 1.5, STAGE, "#5a3a24", fill=0.0)
    # ---- the wings down to the cellar
    for x0, x1, z0, z1 in (CEL_W, CEL_E):
        flight(b, "z", z0, z1, x0, x1, CELLAR, STAGE, "#4a4038", fill=CELLAR)
        _rail(b, "z", x0 - 0.25, z0 - 0.5, z1, STAGE, IRON)
        _rail(b, "z", x1 + 0.25, z0 - 0.5, z1, STAGE, IRON)
        _rail(b, "x", z0 - 0.25, x0, x1, STAGE, IRON)
    # ---- the vault stair: down from the west corridor, under the
    # proscenium, into the lake's cellar; its pit lined in stone
    x0, x1, z0, z1 = VAULT
    flight(b, "z", z1, z0, x0, x1, F1, CELLAR, "#5a5650", fill=CELLAR - 2.2)
    px0, px1, pz0, pz1 = VAULT_PIT
    b.box([(px0 + x0) / 2.0, (CELLAR - 2.2) / 2.0, (pz0 + pz1) / 2.0], [x0 - px0, -(CELLAR - 2.2), pz1 - pz0],
          "#6a6660")
    b.box([(x1 + px1) / 2.0, (CELLAR - 2.2) / 2.0, (pz0 + pz1) / 2.0], [px1 - x1, -(CELLAR - 2.2), pz1 - pz0],
          "#6a6660")
    b.box([(x0 + x1) / 2.0, (CELLAR - 2.2) / 2.0, (z1 + pz1) / 2.0], [x1 - x0, -(CELLAR - 2.2), pz1 - z1],
          "#6a6660")
    _rail(b, "z", x0 - 0.25, z0, z1 - 0.5, F1, WOOD_DARK)
    _flight_rail(b, x0 + 0.25, z1, z0, F1, CELLAR, WOOD_DARK)
    # ---- the hidden stair behind the mirror: the dressing room's landing
    # (F2) down to a panel in stage left
    x0, x1, z0, z1 = SECRET
    flight(b, "z", z0, z1, x0, x1, STAGE, F2, "#3a2a1e", fill=STAGE)
    # ---- backstage: stage right up to the workshop's door
    x0, x1, z0, z1 = BACK
    flight(b, "z", z1, z0, x0, x1, STAGE, F2, "#5a4a3a", fill=STAGE)
    _flight_rail(b, x0 + 0.25, z1, z0, STAGE, F2, IRON)
    _rail(b, "z", x0 + 0.25, -74.0, z0, F2, IRON)
    _rail(b, "x", -73.75, x0 + 0.5, XCW - P / 2.0, F2, IRON)
    # ---- the roof stair, in the chandelier room
    x0, x1, z0, z1 = ROOF_HOLE
    flight(b, "z", z1, z0, x0, x1, F3, ROOF, "#6a5a48", fill=F3)
    _rail(b, "z", x0 - 0.25, z0, z1 + 0.5, ROOF, ZINC, cap=ZINC)
    _rail(b, "z", x1 + 0.25, z0, z1 + 0.5, ROOF, ZINC, cap=ZINC)
    _rail(b, "x", z1 + 0.25, x0, x1, ROOF, ZINC, cap=ZINC)


# ================================================================ the paint
ROOMS = [
    # key, name, inner, y0, y1, walls, floor, decal
    ("vestibule", "the vestibule", rect(XFW + P / 2.0, XFE - P / 2.0, ZF + H, IZ1), F1, C1, IVORY,
     MARBLE, "opera_marble"),
    ("boxoffice", "the box office", rect(IX0, XFW - P / 2.0, ZF + H, IZ1), F1, C1, "#6a2a2e",
     "#6a4a2a", "opera_parquet"),
    ("cloakroom", "the cloakroom", rect(XFE + P / 2.0, IX1, ZF + H, IZ1), F1, C1, "#3a4a3a",
     "#6a4a2a", "opera_parquet"),
    ("glacier", "the Glacier Salon", rect(IX0, XW - H, ZA + P / 2.0, ZF - H), F1, C1, "#bcd8e0",
     MARBLE, "opera_marble"),
    ("smoking", "the smoking room", rect(XE + H, IX1, ZA + P / 2.0, ZF - H), F1, C1, "#4a2a1e",
     "#5a3a22", "opera_parquet"),
    ("westcorr", "the west corridor", rect(IX0, XW - H, ZP + H, ZA - P / 2.0), F1, C1, "#c8b088",
     VELVET, ""),
    ("eastcorr", "the east corridor", rect(XE + H, IX1, ZP + H, ZA - P / 2.0), F1, C1, "#c8b088",
     VELVET, ""),
    ("foyer", "the Grand Foyer", rect(XSW + P / 2.0, XSE - P / 2.0, ZF + H, IZ1), F2, C2, "#e8d4a0",
     "#7a5432", "opera_parquet"),
    ("moon", "the Salon of the Moon", rect(IX0, XSW - P / 2.0, ZF + H, IZ1), F2, C2, "#9aaac8",
     "#5a6a8a", "opera_parquet"),
    ("sun", "the Salon of the Sun", rect(XSE + P / 2.0, IX1, ZF + H, IZ1), F2, C2, "#e8b060",
     "#8a5a2a", "opera_parquet"),
    ("lounge", "the subscribers' lounge", rect(IX0, XW - H, ZA + P / 2.0, ZF - H), F2, C2, "#5a2a3a",
     VELVET_DARK, ""),
    ("office", "the manager's office", rect(XE + H, IX1, ZA + P / 2.0, ZF - H), F2, C2, "#2a4a3a",
     "#5a3a22", "opera_parquet"),
    ("boxwest", "the west box corridor", rect(IX0, XW - H, ZP + H, ZA - P / 2.0), F2, C2, "#8a2a2e",
     VELVET, ""),
    ("boxeast", "the east box corridor", rect(XE + H, IX1, ZP + H, ZA - P / 2.0), F2, C2, "#8a2a2e",
     VELVET, ""),
    ("danse", "the Foyer de la Danse", rect(XSW + P / 2.0, XSE - P / 2.0, ZF + H, IZ1), F3, C3, "#f0e4cc",
     "#9a7448", "opera_parquet"),
    ("music", "the music library", rect(IX0, XSW - P / 2.0, ZF + H, IZ1), F3, C3, "#3a2a22",
     "#5a3a22", "opera_parquet"),
    ("wigs", "the wig room", rect(XSE + P / 2.0, IX1, ZF + H, IZ1), F3, C3, "#d8c0c8", "#8a6a5a", ""),
    ("archive", "the archive", rect(IX0, XW - H, ZA + P / 2.0, ZF - H), F3, C3, "#5a4a3a", "#4a3a2a",
     "opera_parquet"),
    ("chandroom", "the chandelier room", rect(XE + H, IX1, ZA + P / 2.0, ZF - H), F3, C3, "#6a6a70",
     "#4a4a50", ""),
    ("upwest", "the upper west corridor", rect(IX0, XW - H, ZP + H, ZA - P / 2.0), F3, C3, "#c8b088",
     VELVET_DARK, ""),
    ("upeast", "the upper east corridor", rect(XE + H, IX1, ZP + H, ZA - P / 2.0), F3, C3, "#c8b088",
     VELVET_DARK, ""),
    ("dresscorr", "the dressing-room corridor", rect(XSH + P / 2.0, XDR - P / 2.0, -56.7, ZP - H), F2,
     C2, "#c8a8a0", "#6a4a3a", ""),
    ("prima", "the prima donna's dressing room", rect(XSH + P / 2.0, -40.3, IZ0, -57.3), F2, C2,
     "#e8b8c0", "#8a3a4a", ""),
    ("ballet", "the ballet dressing room", rect(-39.7, XDR - P / 2.0, IZ0, -57.3), F2, C2, "#c8d8e8",
     "#7a6a5a", "opera_parquet"),
    ("workshop", "the costume workshop", rect(XCW + P / 2.0, IX1, IZ0, ZP - H), F2, C2, "#d8c8a8",
     "#7a6a5a", "opera_parquet"),
    ("paintframe", "the paint frame", rect(IX0, XDR - P / 2.0, IZ0, ZP - H), F3, C3, "#a8a090",
     "#6a645a", ""),
    ("ropeloft", "the rope loft", rect(XCW + P / 2.0, IX1, IZ0, ZP - H), F3, C3, "#8a7a68", "#5a4a3a",
     ""),
    ("lake", "the cellar lake", rect(IX0, -26.3, IZ0, ZP - H), CELLAR, STAGE - 0.6, "#4a4844", "", ""),
    ("traproom", "the trap room", rect(-25.7, 25.7, IZ0, ZP - H), CELLAR, STAGE - 0.6, "#5a5650", "",
     ""),
    ("props", "the prop store", rect(26.3, IX1, IZ0, ZP - H), CELLAR, STAGE - 0.6, "#5a5650",
     "#4a4038", "planks"),
]
BOXES = [(-49.4, -42.9), (-42.3, -36.1), (-35.5, -29.3), (-28.7, -22.5)]


def _paint(b: ArenaArea, w: Walls) -> None:
    for key, name, inner, y0, y1, colour, floor, decal in ROOMS:
        holes = w.holes_for(inner, y0, y1)
        if key in ("westcorr", "eastcorr", "boxwest", "boxeast", "upwest", "upeast", "workshop",
                   "lake", "traproom"):
            interior(b, inner, y0, y1, colour, holes)        # floors cut round stairs below
        else:
            interior(b, inner, y0, y1, colour, holes, floor=floor, floor_decal=decal)
    # the corridors' carpets, round the service stairs' wells
    for sx in (-1.0, 1.0):
        lo, hi = (IX0, XW - H) if sx < 0 else (XE + H, IX1)
        lane_a = rect(*LANE_A_W, *LANE_Z) if sx < 0 else rect(-LANE_A_W[1], -LANE_A_W[0], *LANE_Z)
        lane_b = rect(*LANE_B_W, *LANE_Z) if sx < 0 else rect(-LANE_B_W[1], -LANE_B_W[0], *LANE_Z)
        corr = rect(lo, hi, ZP + H, ZA - P / 2.0)
        vault = [grow(rect(*VAULT), 0.1)] if sx < 0 else []
        for piece in carve(corr, [grow(lane_a, 0.1)] + vault):
            covering(b, piece, F1, VELVET)
        for piece in carve(corr, [grow(lane_a, 0.1), grow(lane_b, 0.1)]):
            covering(b, piece, F2, VELVET)
        for piece in carve(corr, [grow(lane_b, 0.1), grow(rect(lo, hi, LANE_Z[0] - 0.6, LANE_Z[0]), 0.0)]):
            covering(b, piece, F3, VELVET_DARK)
    # the stair hall: its marble round the stairs, its three storeys of
    # onyx and cream, the gallery carpets
    hall = rect(XW + H, XE - H, ZA + H, ZF - H)
    interior(b, hall, F1, C3, IVORY, w.holes_for(hall, F1, C3))
    for piece in carve(hall, [rect(-22.1, 22.1, ZA + H, 12.1)]):
        tiled(b, piece, F1, MARBLE, "opera_marble", 8.0)
    for y in (F2, F3):
        for piece in carve(hall, [grow(rect(*VOID), 0.1)]):
            covering(b, piece, y, VELVET)
    # the auditorium: red to the gods
    house = rect(XW + H, XE - H, ZP + H, ZA - H)
    interior(b, house, 0.0, C3, VELVET, w.holes_for(house, 0.0, C3))
    # the boxes, each its own red room
    for sx in (-1.0, 1.0):
        lo, hi = (XW + H, -29.0) if sx < 0 else (29.0, XE - H)
        for z0, z1 in BOXES:
            inner = rect(lo, hi, z0, z1)
            covering(b, inner, F2, VELVET)
    # the stage house: black, the boards
    for piece in carve(rect(IX0, IX1, IZ0, ZP - H), [grow(rect(*CEL_W), 0.1), grow(rect(*CEL_E), 0.1),
                                                     grow(rect(*TRAP), 0.1), rect(IX0, XSH + P / 2.0, IZ0, ZP - H),
                                                     grow(rect(*BACK), 0.1)]):
        tiled(b, piece, STAGE, WOOD_STAGE, "planks", 18.0)


# ============================================================== the house
def _house(b: ArenaArea) -> None:
    # ---- the stalls: a row on every step of the rake, three blocks and
    # four aisles; the back aisle at the doors
    for (z0, z1, y), dz in zip(TERRACES[1:5], (0.0, 0.0, 0.0, 0.0)):
        for x0, x1 in SEAT_BLOCKS:
            _seats(b, x0, x1, (z0 + z1) / 2.0 + 0.6 + dz, y)
    for x0, x1 in SEAT_BLOCKS:
        _seats(b, x0, x1, -33.4, 1.5)
    # the rail round the pit, open at its ends; the pit's chairs, stands,
    # the timpani and the conductor's podium (the players are scenery)
    _rail(b, "x", -40.75, -18.0, 18.0, 1.5, VELVET_DARK, height=2.6)
    b.box([0.0, 0.6 + 0.5, -42.6], [2.6, 1.0, 2.6], WOOD_DARK)
    for x in (-16.0, -11.0, -6.0, 6.0, 11.0, 16.0):
        b.box([x, 0.6 + 0.9, -48.2], [1.6, 1.8, 1.6], WOOD_DARK)
        b.box([x, 0.6 + 1.85, -47.6], [1.6, 0.1, 0.4], VELVET, collide=False)
    for x in (-19.0, 19.0):
        b.cyl([x, 0.6 + 1.4, -48.0], [2.6, 2.8, 2.6], "#a8642a", material="metal")
        b.cyl([x, 0.6 + 2.85, -48.0], [2.5, 0.1, 2.5], "#e8e0cc")
    # ---- the boxes: their gilt fronts, two chairs and a table in each
    for sx in (-1.0, 1.0):
        edge = 29.25 * sx
        for k, (z0, z1) in enumerate(BOXES):
            _rail(b, "z", edge, z0, z1, F2, GILT_DARK, height=3.0)
            mid = (z0 + z1) / 2.0
            for dz in (-1.6, 1.6):
                place(b, "dining_chair", sx * 31.6, mid + dz, F2, 1 if sx < 0 else 3, hide=False)
            b.box([sx * 34.6, F2 + 3.6, mid], [0.4, 1.2, 1.2], GILT, material="metal", collide=False)
            b.box([sx * 34.4, F2 + 4.6, mid], [0.3, 0.7, 0.4], LAMP, material="neon", collide=False)
            # the swag under each box, outside, over the stalls
            b.box([edge + sx * 0.05, F2 - 1.6, mid], [0.4, 2.0, z1 - z0 - 0.6], GILT_DARK, collide=False)
        _rail(b, "z", edge, ZP + H, -21.9, F3, GILT_DARK, height=3.0)
        for z in (-46.0, -40.0, -34.0, -28.0):
            b.box([sx * 34.2, F3 + 0.8, z], [1.6, 1.6, 4.0], VELVET_DARK)
    # ---- the dress circle and the gods: rows on the middle tiers, a gilt
    # parapet along each front
    for base in (F2, F3):
        for z, y in ((-16.95, base - 0.6), (-19.0, base - 1.2)):
            for x0, x1 in ((-28.0, -17.0), (-12.0, 12.0), (17.0, 28.0)):
                _seats(b, x0, x1, z, y)
        _rail(b, "x", -21.65, -29.0, 29.0, base - 1.8, GILT_DARK, height=2.8)
        b.box([0.0, base - 3.2, -21.95], [58.0, 1.4, 0.1], GILT, material="metal", collide=False)
    b.box([0.0, F3 + 1.3, -12.0], [1.2, 2.6, 1.2], "#2a2a30", material="metal")
    # ---- the proscenium: a gilt frame round the arch, the valance, the
    # footlights, the clock over it all
    for x in (-21.0, 21.0):
        b.box([x, (STAGE + ARCH_TOP) / 2.0, ZP + H + 0.36], [2.0, ARCH_TOP - STAGE, 0.6], GILT,
              material="metal")
    b.box([0.0, ARCH_TOP + 1.0, ZP + H + 0.36], [44.0, 2.0, 0.6], GILT, material="metal")
    b.box([0.0, ARCH_TOP - 1.6, ZP], [40.0, 3.2, 1.0], VELVET, collide=False)
    for k in range(9):
        b.box([-16.0 + k * 4.0, ARCH_TOP - 3.4, ZP], [0.6, 0.6, 1.02], GILT, material="metal", collide=False)
    b.box([0.0, STAGE + 0.15, ZP], [38.0, 0.3, 0.5], "#fff0c0", material="neon", collide=False)
    b.box([0.0, ARCH_TOP + 5.0, ZP + H + 0.26], [7.0, 7.0, 0.4], GILT, material="metal")
    b.cyl([0.0, ARCH_TOP + 5.0, ZP + H + 0.51], [5.2, 0.1, 5.2], "#f2ead8", r=[math.pi / 2.0, 0.0, 0.0],
          collide=False)
    # the masks of comedy and tragedy either side of the clock
    for x, c in ((-9.0, "#f2ead8"), (9.0, "#d8c8b0")):
        b.box([x, ARCH_TOP + 5.0, ZP + H + 0.36], [3.0, 3.6, 0.6], c)
        b.box([x - 0.6, ARCH_TOP + 5.6, ZP + H + 0.69], [0.6, 0.4, 0.06], BLACK, collide=False)
        b.box([x + 0.6, ARCH_TOP + 5.6, ZP + H + 0.69], [0.6, 0.4, 0.06], BLACK, collide=False)
        b.box([x, ARCH_TOP + 4.2 + (0.3 if x < 0 else -0.2), ZP + H + 0.69], [1.4, 0.3, 0.06], BLACK,
              collide=False)
    # ---- the ceiling: the painted ring round the chandelier's rose
    b.box([0.0, C3 - 0.06, -30.0], [56.0, 0.1, 34.0], "#c8a860", collide=False,
          decal="opera_ceiling")["dw"] = 1
    b.cyl([0.0, C3 - 0.3, -30.0], [8.0, 0.5, 8.0], GILT, material="metal", collide=False)
    # the house wall lamps, in pairs between the boxes and round the back
    for sx in (-1.0, 1.0):
        for z in (-20.0, -14.0):
            for y in (8.0, F2 + 6.0, F3 + 6.0):
                b.box([sx * 35.2, y, z], [0.3, 1.0, 0.6], GILT, material="metal", collide=False)
                b.box([sx * 34.9, y + 0.9, z], [0.4, 0.8, 0.5], LAMP, material="neon", collide=False)


# ============================================================== the stage
def _stage(b: ArenaArea) -> None:
    y = STAGE
    # the prompter's hood at the front of the boards
    b.box([0.0, y + 1.0, -52.4], [5.0, 2.0, 2.4], GILT_DARK)
    b.box([0.0, y + 2.3, -52.4], [5.4, 0.6, 2.8], GILT, material="metal")
    # the wing flats: painted trees, three each side, gaps between to go on
    for sx in (-1.0, 1.0):
        for z0, z1 in ((-58.0, -54.0), (-66.0, -62.0), (-74.0, -70.0)):
            b.box([sx * 22.0, y + 7.0, (z0 + z1) / 2.0], [0.6, 14.0, z1 - z0], "#3a5a3a")
            b.box([sx * 22.0 - sx * 0.35, y + 7.0, (z0 + z1) / 2.0], [z1 - z0 - 0.4, 13.6, 0.1],
                  "#4a7a4a", collide=False, decal="opera_trees",
                  r=[0.0, -math.pi / 2.0 * sx, 0.0])
            b.box([sx * 22.0 + sx * 1.0, y + 0.3, (z0 + z1) / 2.0], [1.4, 0.6, 1.0], WOOD_DARK)
    # the painted cloth on the back wall: a moonlit garden
    b.box([0.0, y + 12.0, IZ0 + 0.08], [50.0, 23.0, 0.06], "#2a3a6a", collide=False, decal="opera_backdrop")
    # the balcony set (the garden scene): a platform and its steps, the
    # balustrade, the flowers
    sx0, sx1, sz0, sz1 = -18.0, -8.0, -78.0, -70.0
    slab(b, rect(sx0, sx1, sz0, sz1), y + 5.0, 5.0, "#8a7a6a")
    flight(b, "z", -62.0, sz1, -18.0, -12.0, y, y + 5.0, "#8a7a6a", fill=y)
    _rail(b, "x", sz1 - 0.25, -12.0, sx1, y + 5.0, STONE_PALE, height=2.6, cap=STONE_PALE)
    _rail(b, "z", sx1 - 0.25, sz0, sz1 - 0.5, y + 5.0, STONE_PALE, height=2.6, cap=STONE_PALE)
    for x in (-17.0, -9.0):
        place(b, "flower_pot", x, sz0 + 1.2, y + 5.0, 0, hide=False)
    b.box([(sx0 + sx1) / 2.0, y + 2.5, sz1 + 0.06], [sx1 - sx0, 4.6, 0.1], "#9a8a7a", collide=False,
          decal="sp_stone")
    # a garden bench and an urn downstage
    stamp(b, fx.bench(6.0, "#c8c0b0", "#8a8478"), 8.0, -58.0, y, 0)
    place(b, "urn", 14.0, -60.0, y, 0, hide=False)
    place(b, "urn", 14.0, -72.0, y, 0, hide=False)
    # ---- stage left: the prompt corner's desk, its cue lights, a stool
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 4.4, 2.4, WOOD_DARK), B(0.0, 4.4, 0.0, 4.2, 0.2, 2.6, "#2a1a10")],
          -36.0, -52.8, y)
    b.box([-36.0, y + 4.75, -53.6], [4.2, 0.3, 0.6], "#1a1a1e", collide=False)
    place(b, "dining_chair", -36.0, -55.6, y, 2, hide=False)
    b.box([-36.0, y + 9.0, ZP - H - 0.2], [6.0, 4.0, 0.4], "#2a2a30", collide=False)
    for k in range(12):
        b.box([-38.4 + (k % 6) * 1.0, y + 8.0 + (k // 6) * 2.0, ZP - H - 0.45], [0.5, 0.5, 0.1],
              ("#ffcc66", "#66ccff", "#ff6666")[k % 3], material="neon", collide=False)
    # fire buckets on their rack, a rope coil, a ladder up the wall
    b.box([-52.0, y + 4.0, -52.0], [4.0, 0.4, 1.2], "#8a2a1e")
    for k in range(3):
        b.cyl([-53.2 + k * 1.2, y + 3.2, -52.0], [1.0, 1.2, 1.0], "#c83a2a")
    b.cyl([-46.0, y + 0.4, -78.0], [3.0, 0.8, 3.0], "#a88a5a")
    # ---- stage right: the thunder sheet's frame, the wind machine, the
    # property table, chairs, the doorkeeper's booth by the stage door
    b.box([50.0, y + 0.3, -54.0], [6.0, 0.6, 2.0], WOOD_DARK)
    for x in (47.4, 52.6):
        b.box([x, y + 6.0, -54.0], [0.6, 11.4, 0.6], WOOD_DARK)
    b.box([50.0, y + 11.9, -54.0], [6.0, 0.6, 0.6], WOOD_DARK)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 2.4, 3.0, WOOD_DARK), B(-1.4, 2.4, 0.0, 0.4, 3.2, 3.0, WOOD_DARK),
              B(1.4, 2.4, 0.0, 0.4, 3.2, 3.0, WOOD_DARK)], 42.0, -54.0, y)
    stamp(b, fx.table(8.0, 3.2, WOOD_DARK, WOOD_DARK), 46.0, -60.0, y)
    for x, k in ((43.0, "teapot"), (46.0, "birdcage"), (49.0, "book_stack")):
        place(b, k, x, -60.0, y + TABLE_TOP, 0, hide=False)
    place(b, "dining_chair", 52.0, -64.0, y, 3, hide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 5.0, 8.0, 5.0, "#4a3a2a"), B(0.0, 8.0, 0.0, 5.6, 0.4, 5.6, "#2a1a10"),
              B(-2.55, 4.6, 0.0, 0.1, 2.4, 3.2, "#c8d8e0", m="glass", ghost=True)], 51.0, -76.0, y)
    # ---- the fly galleries up in the tower: the pin rails and their ropes
    for sx in (-1.0, 1.0):
        edge = 24.2 * sx
        _rail(b, "z", edge - sx * 0.25, IZ0, ZP - H, F3, IRON, height=3.4)
        for k in range(14):
            z = -79.0 + k * 2.0
            b.cyl([edge - sx * 0.25, F3 + 3.9, z], [0.18, 0.8, 0.18], "#c8b890", collide=False)
    # the grid at the top of the tower, the battens' lines into it
    for x in range(-24, 26, 6):
        b.box([float(x), FLY_TOP - 2.0, (IZ0 + ZP - H) / 2.0], [0.6, 0.6, ZP - H - IZ0], IRON, collide=False)


# =============================================================== the cellar
def _cellar(b: ArenaArea) -> None:
    y = CELLAR
    # ---- the lake: dark water on the flooded floor, the stones round it,
    # the Phantom's organ in the corner and his candles
    x0, x1, z0, z1 = LAKE
    b.box([(x0 + x1) / 2.0, y - 0.5, (z0 + z1) / 2.0], [x1 - x0, 0.2, z1 - z0], "#163038",
          material="glass", alpha=0.78, collide=False)
    for k in range(5):
        b.box([x1 + 0.6, y + 0.2, z0 + 2.0 + k * 3.6], [1.2, 0.4, 2.4], "#6a6a68")
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 3.4, 3.2, "#2a1a14"), B(0.0, 3.4, -0.2, 8.4, 0.4, 3.6, "#1a100a"),
              B(0.0, 2.2, 1.62, 7.2, 0.5, 0.06, WHITE, ghost=True)], -49.0, -78.6, y)
    for k in range(9):
        h = 4.0 + (k % 5) * 0.8 + (3 - abs(4 - k)) * 0.7
        b.cyl([-52.6 + k * 0.9, y + 3.8 + h / 2.0, -80.0], [0.7, h, 0.7], GILT, material="metal")
    for x, z in ((-52.0, -60.0), (-52.0, -70.0), (-39.0, -58.0), (-39.0, -72.0), (-44.0, -77.0)):
        b.cyl([x, y + 2.6, z], [0.5, 5.2, 0.5], IRON, material="metal")
        stamp(b, candelabra(GILT_DARK), x, z, y + 5.2)
    for x, z in ((-36.0, -62.0), (-36.0, -74.0), (-30.0, -54.0)):
        b.cyl([x, (y + STAGE - 0.6) / 2.0, z], [2.4, STAGE - 0.6 - y, 2.4], "#6a6660")
    # the vault: brick on the walls, the boards' joists overhead, a lantern
    # on every pillar, the iron gate across the lair
    for z0, z1 in ((IZ0, ZP - H),):
        for x0, x1, face in ((IX0, -26.3, "x"),):
            b.box([x0 + 0.08, (y + STAGE - 0.6) / 2.0, (z0 + z1) / 2.0], [z1 - z0, STAGE - 0.6 - y, 0.06],
                  "#7a4a3a", collide=False, decal="bricks", r=[0.0, math.pi / 2.0, 0.0])
    b.box([(IX0 - 26.3) / 2.0, (y + STAGE - 0.6) / 2.0, IZ0 + 0.08], [-26.3 - IX0, STAGE - 0.6 - y, 0.06],
          "#7a4a3a", collide=False, decal="bricks")
    for x in range(-52, 54, 6):
        b.box([float(x), STAGE - 1.04, (IZ0 + ZP - H) / 2.0], [0.8, 0.8, ZP - H - IZ0], WOOD_DARK)
    for x, z in ((-36.0, -62.0), (-36.0, -74.0), (-14.0, -58.0), (14.0, -58.0), (-14.0, -74.0),
                 (14.0, -74.0)):
        b.box([x + 1.15, y + 9.0, z], [0.5, 1.0, 0.5], IRON, material="metal")
        b.box([x + 1.15, y + 8.0, z], [0.6, 1.0, 0.6], "#ffb860", material="neon", collide=False)
    for x in (-53.6, -51.2):
        b.box([x, y + 4.0, -54.0], [0.4, 8.0, 0.4], IRON, material="metal")
    b.box([-52.4, y + 7.8, -54.0], [2.8, 0.4, 0.4], IRON, material="metal")
    # ---- the trap room: pillars, the lift's posts round the trap above,
    # the winch drums and their counterweights
    for x in (-14.0, 14.0):
        for z in (-58.0, -74.0):
            b.cyl([x, (y + STAGE - 0.6) / 2.0, z], [2.4, STAGE - 0.6 - y, 2.4], "#6a6660")
    tx0, tx1, tz0, tz1 = TRAP
    for x in (tx0 - 0.4, tx1 + 0.4):
        for z in (tz0 - 0.4, tz1 + 0.4):
            b.box([x, (y + STAGE - 0.6) / 2.0, z], [0.8, STAGE - 0.6 - y, 0.8], WOOD_DARK)
    for x in (-20.0, 20.0):
        b.box([x, y + 1.6, -66.0], [3.2, 3.2, 8.0], "#5a4a36")
        b.box([x, y + 1.6, -61.9], [3.6, 3.6, 0.2], IRON, material="metal")
        b.box([x, y + 1.6, -70.1], [3.6, 3.6, 0.2], IRON, material="metal")
        b.box([x + (2.6 if x > 0 else -2.6), y + 2.4, -56.0], [1.6, 4.8, 1.6], "#3a3a3e", material="metal")
    for z in (-79.0, -76.0):
        stamp(b, [B(0.0, 0.0, 0.0, 6.0, 1.2, 2.2, "#4a3a2a")], 0.0, z, y)
    # ---- the prop store: shelves, a throne, armour, the coach, the
    # elephant's head from Aida
    for z in (-79.4,):
        stamp(b, fx.shelf_unit(12.0, 3, 2.4, "#6a5a48", metal=False), 47.0, z, y, 0)
    for k, item in enumerate(("globe", "treasure_chest", "urn", "marble_bust", "birdcage", "statuette")):
        place(b, item, 42.0 + k * 2.0, -79.4, y + fx.shelf_tops(3)[1 + k % 2], 0, hide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 1.0, 4.0, GILT_DARK), B(0.0, 1.0, 0.0, 3.0, 1.6, 3.0, VELVET),
              B(0.0, 2.6, -1.3, 3.4, 5.0, 0.6, GILT, m="metal")], 46.0, -66.0, y)
    place(b, "armour", 52.0, -58.0, y, 3, hide=False)
    place(b, "armour", 52.0, -62.0, y, 3, hide=False)
    # the pumpkin coach
    b.sphere([36.0, y + 4.4, -58.0], [7.0, 6.0, 7.0], "#e8822a")
    for dx in (-3.4, 3.4):
        for dz in (-2.6, 2.6):
            b.cyl([36.0 + dx, y + 1.6, -58.0 + dz], [0.4, 3.2, 0.4], GILT, material="metal")
    # the elephant's head
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 5.0, 5.0, "#8a8a92"), B(0.0, 5.0, 0.0, 5.0, 3.0, 4.0, "#8a8a92"),
              B(-3.6, 3.0, 0.0, 1.2, 5.0, 4.0, "#7a7a82"), B(3.6, 3.0, 0.0, 1.2, 5.0, 4.0, "#7a7a82"),
              B(0.0, 0.0, 2.9, 1.4, 5.0, 0.8, "#8a8a92"), B(-1.4, 1.6, 2.7, 0.4, 0.4, 1.4, IVORY),
              B(1.4, 1.6, 2.7, 0.4, 0.4, 1.4, IVORY), B(0.0, 8.0, 0.0, 3.0, 0.6, 3.0, "#c83a3a"),
              B(0.0, 8.6, 0.0, 1.4, 0.6, 1.4, GILT, m="metal")], 46.0, -74.0, y)


# ========================================================= front of house
def _torchere(b: ArenaArea, x: float, z: float, y: float) -> None:
    """A torchere: a bronze girl on a marble pedestal, one arm up holding a
    cluster of glowing globes."""
    bronze = "#7a6030"
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 3.4, 3.0, MARBLE), B(0.0, 3.4, 0.0, 3.4, 0.4, 3.4, ONYX),
              B(0.0, 3.8, 0.0, 1.6, 3.0, 1.2, bronze, m="metal"),
              B(0.0, 6.8, 0.0, 1.8, 2.4, 1.1, bronze, m="metal"),
              B(0.0, 9.2, 0.0, 1.0, 1.1, 1.0, bronze, m="metal"),
              B(0.0, 10.3, -0.1, 1.1, 0.5, 0.9, "#5a4624", m="metal"),
              B(-1.25, 6.8, 0.0, 0.6, 2.2, 0.6, bronze, m="metal"),
              B(1.1, 8.6, 0.0, 0.6, 3.2, 0.6, bronze, m="metal"),
              C(1.1, 11.8, 0.0, 0.3, 1.2, 0.3, "#5a4624", m="metal"),
              B(1.1, 13.0, 0.0, 3.2, 0.3, 0.4, "#5a4624", m="metal")], x, z, y)
    for dx in (-1.3, 0.0, 1.3):
        b.sphere([x + 1.1 + dx, y + 13.8 + (0.4 if dx == 0.0 else 0.0), z], [1.1, 1.2, 1.1], LAMP,
                 material="neon")


def _composer(b: ArenaArea, x: float, z: float, y: float, turn: int) -> None:
    """A composer in bronze in his chair on a marble plinth."""
    bronze, dark = "#7a6030", "#5a4624"
    stamp(b, [B(0.0, 0.0, 0.0, 3.4, 2.4, 3.4, MARBLE), B(0.0, 2.4, 0.0, 3.0, 0.3, 3.0, ONYX),
              B(0.0, 2.7, -0.3, 2.6, 1.4, 2.6, dark, m="metal"),
              B(0.0, 2.7, -1.75, 2.4, 4.2, 0.3, dark, m="metal"),
              B(0.0, 4.1, -0.4, 1.9, 2.2, 1.2, bronze, m="metal"),
              B(-0.55, 4.1, 0.6, 0.7, 0.8, 1.6, bronze, m="metal"),
              B(0.55, 4.1, 0.6, 0.7, 0.8, 1.6, bronze, m="metal"),
              B(-0.55, 2.7, 1.25, 0.7, 1.4, 0.6, bronze, m="metal"),
              B(0.55, 2.7, 1.25, 0.7, 1.4, 0.6, bronze, m="metal"),
              B(-1.25, 4.4, 0.1, 0.6, 1.8, 0.7, bronze, m="metal"),
              B(1.25, 4.6, 0.3, 0.6, 1.6, 0.7, bronze, m="metal"),
              B(0.0, 6.3, -0.3, 1.1, 1.2, 1.1, bronze, m="metal"),
              B(0.0, 7.5, -0.3, 1.2, 0.4, 1.2, dark, m="metal"),
              B(0.0, 1.0, 1.72, 2.0, 0.6, 0.06, GILT, m="metal")], x, z, y, turn)


def _front(b: ArenaArea) -> None:
    y = F1
    # ---- the vestibule: four composers, the ticket men's lecterns, three
    # chandeliers
    for x, z, q in ((-16.5, 31.5, 1), (16.5, 31.5, 3), (-16.5, 17.4, 1), (16.5, 17.4, 3)):
        _torchere(b, x, z, y)
    for x in (-5.0, 5.0):
        stamp(b, [B(0.0, 0.0, 0.0, 1.6, 3.8, 1.2, WOOD_DARK), B(0.0, 3.8, 0.0, 2.0, 0.2, 1.6, GILT, m="metal")],
              x, 27.0, y)
    for x, z in ((0.0, 26.0), (-11.0, 20.0), (11.0, 20.0)):
        hang(b, chandelier(4.0, 8, GILT), x, C1, z)
    # ---- the box office: the counter and its grilles, the queue posts,
    # posters, a bench for the queue
    stamp(b, fx.counter(24.0, 2.4, "#3a1a1a", GILT, "#5a2a22"), -38.0, 21.0, y, 0)
    for k in range(5):
        x = -48.0 + k * 5.0
        b.box([x, y + COUNTER_TOP + 1.6, 21.0], [3.6, 3.2, 0.1], "#c8d8e0", material="glass", alpha=0.35,
              collide=False)
        b.box([x - 1.85, y + COUNTER_TOP + 1.6, 21.0], [0.12, 3.2, 0.3], GILT, material="metal")
    for k in range(4):
        place(b, "stanchion", -44.0 + k * 4.0, 25.6, y, 0, hide=False)
    stamp(b, fx.bench(8.0, "#5a2a22", IRON), -44.0, 35.4, y, 2)
    for z in (20.0, 30.0):
        b.box([IX0 + 0.08, y + 6.0, z], [4.0, 6.0, 0.06], "#e8d8b0", collide=False, decal="opera_poster",
              r=[0.0, math.pi / 2.0, 0.0])
    for x in (-34.0, -25.0):
        b.box([x, y + 6.0, IZ1 - 0.08], [4.0, 6.0, 0.06], "#e8d8b0", collide=False, decal="opera_poster",
              r=[0.0, math.pi, 0.0])
    for x in (-46.0, -30.0):
        hang(b, fx.pendant(2.2, GILT), x, C1, 28.0)
    place(b, "potted_plant", -23.0, 34.6, y, 0, hide=False)
    # ---- the cloakroom: its counter, the coats on their rails behind
    stamp(b, fx.counter(22.0, 2.4, "#2a3a2a", GILT, "#3a4a3a"), 39.0, 24.0, y, 0)
    coats = ("#1a1a24", "#3a2a2a", "#2a3a4a", "#5a4a3a", "#1a1a1a", "#4a2a3a")
    for z in (17.4, 20.6):
        for xa, xb in ((30.0, 40.0), (42.0, 52.0)):
            for x in (xa, xb):
                b.cyl([x, y + 3.4, z], [0.4, 6.8, 0.4], GILT, material="metal")
            b.box([(xa + xb) / 2.0, y + 6.6, z], [xb - xa, 0.2, 0.2], GILT, material="metal")
            for k in range(int((xb - xa - 1.0) // 1.0)):
                b.box([xa + 0.9 + k * 1.0, y + 4.4, z], [0.8, 4.2, 1.6], coats[(k * 5 + int(z)) % 6])
    for x in (32.0, 46.0):
        place(b, "hatbox", x, 24.0, y + COUNTER_TOP, 0, hide=False)
        place(b, "umbrella_stand", x + 6.0, 34.6, y, 0, hide=False)
    for x in (30.0, 46.0):
        hang(b, fx.pendant(2.2, CREAM_WALL), x, C1, 30.0)
    # ---- the grand staircase hall: marble columns round the well on every
    # floor, a torchere on each side of the landing, sofas in the aisles
    for yy, top in ((F1, C1), (F2, C2), (F3, C3)):
        for x in (-24.6, 24.6):
            for z in (-5.0, 3.0):
                _column(b, x, z, yy, top, MARBLE_GREEN)
    for x in (-19.5, 19.5):
        b.box([x, LAND_Y + 1.0, -4.0], [2.0, 2.0, 2.0], MARBLE)
        b.box([x, LAND_Y + 4.0, -4.0], [1.0, 4.0, 1.0], "#6a5430", material="metal")
        b.box([x, LAND_Y + 6.6, -4.0], [2.2, 1.2, 0.4], GILT, material="metal")
        b.sphere([x, LAND_Y + 7.8, -4.0], [1.4, 1.4, 1.4], LAMP, material="neon")
    for x in (-31.0, 31.0):
        stamp(b, fx.sofa(VELVET, 7.0, 3.0), x, 11.4, y, 2)
    # ---- the Glacier Salon: the bar, its mirrors, tables, the ice swan
    stamp(b, fx.counter(7.0, 2.4, "#c8e0e8", "#e8f4f8", "#a8c8d8"), -53.0, 9.4, y, 1)
    b.box([IX0 + 0.08, y + 7.0, 9.4], [7.0, 4.0, 0.06], "#c8d8e0", collide=False, decal="mirror",
          r=[0.0, math.pi / 2.0, 0.0])
    for x, z in ((-46.0, -4.0), (-46.0, 8.0), (-40.0, 2.0)):
        stamp(b, [C(0.0, 0.0, 0.0, 0.6, TABLE_TOP, 0.6, GILT, m="metal"),
                  C(0.0, TABLE_TOP, 0.0, 3.2, 0.2, 3.2, MARBLE)], x, z, y)
        place(b, "dining_chair", x - 2.6, z, y, 1, hide=False)
        place(b, "dining_chair", x + 2.6, z, y, 3, hide=False)
    stamp(b, [C(0.0, 0.0, 0.0, 2.4, 3.0, 2.4, MARBLE), S(0.0, 3.0, 0.0, 2.0, 1.6, 2.6, "#d8f0f8", m="glass"),
              C(0.0, 4.4, 1.0, 0.5, 1.8, 0.5, "#d8f0f8", m="glass")], -51.0, -6.0, y)
    hang(b, chandelier(3.6, 8, "#c8d8e0", "#e8f4ff"), -45.0, C1, 2.0)
    # ---- the smoking room: leather chairs at the fire, the billiard table
    stamp(b, fx.fireplace(8.0, 7.0, 2.4), IX1 - 1.2, 2.0, y, 3)
    for z in (-2.0, 6.0):
        place(b, "armchair", 47.0, z, y, 1, hide=False)
    stamp(b, fx.table(9.0, 5.0, "#1e5a3a", WOOD_DARK, h=3.0), 44.0, -5.0, y)
    stamp(b, fx.bookcase(6.0, 8.6, 1.8, WOOD_DARK, seed=7), 44.0, ZF - H - 0.9, y, 2)
    place(b, "side_table", 51.0, 10.0, y, 0, hide=False)
    hang(b, fx.pendant(2.4, "#c8a040"), 44.0, C1, 2.0)
    # ---- the corridors: benches between the stalls doors, sconces
    for sx in (-1.0, 1.0):
        stamp(b, fx.bench(6.0, VELVET, GILT_DARK), sx * 38.2, -24.0, y, 1 if sx < 0 else 3)
        place(b, "marble_bust", sx * 38.0, -18.0, y, 1 if sx < 0 else 3, hide=False)
        for z in (-46.0, -30.0, -16.0):
            hang(b, fx.pendant(2.0, CREAM_WALL), sx * 42.0, C1, z)


def _upstairs(b: ArenaArea) -> None:
    y = F2
    # ---- the Grand Foyer: gilt columns down both sides, three chandeliers,
    # mirrors at the ends, benches
    for z in (16.6, 34.8):
        for x in (-35.0, -21.0, -7.0, 7.0, 21.0, 35.0):
            _column(b, x, z, y, C2, GILT_DARK, GILT, 1.4)
    for x in (-24.0, 0.0, 24.0):
        hang(b, chandelier(5.0, 10, GILT), x, C2, 25.7)
    for x in (-14.0, 14.0):
        stamp(b, fx.bench(8.0, VELVET, GILT_DARK), x, 25.7, y, 0)
    for x, turn in ((XSW + P / 2.0 + 0.08, math.pi / 2.0), (XSE - P / 2.0 - 0.08, -math.pi / 2.0)):
        b.box([x, y + 6.0, 31.0], [6.0, 8.0, 0.06], "#c8d8e0", collide=False, decal="mirror",
              r=[0.0, turn, 0.0])
    b.box([0.0, C2 - 0.06, 25.7], [70.0, 0.1, 18.0], "#e8c870", collide=False,
          decal="ea26_filigree")["dw"] = 1
    # ---- the loggia over the square: its balustrade (its floor is built
    # with the portico)
    # ---- the Salons of the Moon and the Sun
    for sx, col in ((-1.0, "#c8d0e8"), (1.0, "#f0c060")):
        cx = sx * 47.5
        stamp(b, [C(0.0, 0.0, 0.0, 4.4, 0.4, 4.4, col, m="metal"), C(0.0, 0.4, 0.0, 1.0, 2.4, 1.0, col, m="metal"),
                  C(0.0, 2.8, 0.0, 5.0, 0.3, 5.0, WOOD_DARK)], cx, 25.7, y)
        for dz in (-4.4, 4.4):
            place(b, "armchair", cx, 25.7 + dz, y, 0 if dz < 0 else 2, hide=False)
        b.cyl([cx, C2 - 0.1, 25.7], [9.0, 0.2, 9.0], col, material="metal", collide=False)
        hang(b, chandelier(3.6, 6, col), cx, C2, 25.7)
    # ---- the subscribers' lounge and the manager's office
    for z in (-4.0, 6.0):
        place(b, "armchair", -50.0, z, y, 1, hide=False)
        place(b, "armchair", -42.0, z, y, 3, hide=False)
    stamp(b, fx.table(5.0, 3.0, WOOD_DARK, WOOD_DARK), -46.0, 1.0, y)
    place(b, "globe", -52.0, 11.0, y, 0, hide=False)
    stamp(b, fx.bookcase(6.0, 8.6, 1.8, WOOD_DARK, seed=12), -46.0, ZF - H - 0.9, y, 2)
    hang(b, fx.pendant(2.2, "#c8a040"), -46.0, C2, 1.0)
    stamp(b, fx.table(8.0, 4.0, WOOD_DARK, WOOD_DARK), 46.0, 4.0, y)
    stamp(b, [B(0.0, 0.0, 0.0, 2.2, 0.1, 1.6, "#f2ead8"), B(0.6, 0.1, 0.2, 0.8, 0.06, 0.5, "#c83a2a")],
          46.0, 4.0, y + TABLE_TOP)
    place(b, "armchair", 46.0, 8.0, y, 2, hide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 4.2, 2.8, "#3a3a3a", m="metal"),
              C(0.0, 2.1, 1.44, 1.0, 0.12, 1.0, "#c8ccd4", m="metal")], 52.6, -7.0, y, 3)
    for z in (-4.0, 0.0):
        stamp(b, [B(0.0, 0.0, 0.0, 2.2, 6.0, 2.2, "#5a5a4a", m="metal")], 53.6, z, y)
    stamp(b, fx.painting(4.0, 5.0, "portrait"), 46.0, ZF - H, y + 4.6, 2)
    hang(b, fx.pendant(2.2, "#c8a040"), 46.0, C2, 2.0)
    # ---- the box corridors: a mirror and a sconce between each box door
    for sx in (-1.0, 1.0):
        for z in (-42.6, -35.8, -29.0):
            b.box([sx * (36.6 + 0.12), y + 7.4, z], [0.14, 2.0, 1.2], GILT, material="metal", collide=False)
            b.box([sx * (36.6 + 0.3), y + 8.6, z], [0.4, 0.6, 0.5], LAMP, material="neon", collide=False)
    y = F3
    # ---- the Foyer de la Danse: the barres, the long mirror, the piano
    for z in (15.4, 36.0):
        for xa, xb in ((-38.0, -14.0), (14.0, 38.0)):
            for x in (xa, (xa + xb) / 2.0, xb):
                b.box([x, y + 1.7, z], [0.3, 3.4, 0.6], GILT_DARK)
            b.box([(xa + xb) / 2.0, y + 3.5, z], [xb - xa, 0.3, 0.4], GILT, material="metal")
    for x in (-30.0, -12.0, 6.0, 24.0):
        b.box([x, y + 6.0, ZF + H + 0.08], [16.0, 9.0, 0.06], "#d8e8f0", collide=False, decal="mirror")
    stamp(b, [C(-2.0, 0.0, -2.4, 0.4, 2.4, 0.4, BLACK), C(2.0, 0.0, -2.4, 0.4, 2.4, 0.4, BLACK),
              C(0.0, 0.0, 2.4, 0.4, 2.4, 0.4, BLACK), R(0.0, 2.4, 0.0, 5.0, 1.4, 6.0, BLACK),
              B(0.0, 3.0, -3.2, 5.0, 0.4, 1.0, WHITE)], 32.0, 24.0, y, 3)
    for x in (-24.0, 0.0, 24.0):
        hang(b, chandelier(3.6, 8, GILT), x, C3, 25.7)
    # ---- the music library, the wig room
    for z in (18.0, 26.0):
        stamp(b, fx.bookcase(6.0, 9.0, 2.0, WOOD_DARK, seed=int(z)), IX0 + 1.0, z, y, 1)
    stamp(b, fx.table(6.0, 3.6, WOOD_DARK, WOOD_DARK), -47.0, 30.0, y)
    place(b, "book_stack", -47.0, 30.0, y + TABLE_TOP, 0, hide=False)
    for k in range(4):
        x = 44.0 + k * 3.0
        stamp(b, [C(0.0, 0.0, 0.0, 0.8, 0.2, 0.8, WOOD_DARK), C(0.0, 0.2, 0.0, 0.2, 4.0, 0.2, WOOD_DARK),
                  S(0.0, 4.2, 0.0, 1.4, 1.6, 1.4, "#e8d8c0"),
                  S(0.0, 4.9, -0.2, 1.8, 1.4, 1.8, ("#f2ead8", "#c8a070", "#8a5a3a", "#e8e0d0")[k])],
              x, 33.0, y)
    stamp(b, fx.table(8.0, 3.0, "#8a6a5a", WOOD_DARK), 47.5, 20.0, y)
    # ---- the archive and the chandelier room's winch
    for z in (-6.0, 2.0):
        stamp(b, fx.shelf_unit(10.0, 3, 2.0, "#5a4a3a", metal=False), -45.0, z, y, 0)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 4.0, 4.0, IRON, m="metal"), B(0.0, 4.0, 0.0, 6.4, 0.6, 4.4, "#5a5a60"),
              B(-3.4, 1.0, 0.0, 0.6, 5.0, 0.6, "#8a5a2a")], 42.0, -4.0, y)
    b.cyl([42.0, (y + 4.6 + C3) / 2.0, -4.0], [0.3, C3 - y - 4.6, 0.3], "#8a8a90", material="metal",
          collide=False)
    # ---- the upper corridors: benches for the gods' queue
    for sx in (-1.0, 1.0):
        stamp(b, fx.bench(6.0, VELVET_DARK, IRON), sx * 38.2, -18.0, y, 1 if sx < 0 else 3)


def _backstage(b: ArenaArea) -> None:
    y = F2
    # ---- the prima donna's dressing room: the mirror that is a door, her
    # table and its bulbs, the chaise, the flowers, the screen
    mz0, mz1 = -62.4, -58.0
    for z in (mz0 - 0.4, mz1 + 0.4):
        b.box([XSH + P / 2.0 + 0.25, y + 4.8, z], [0.5, 9.6, 0.8], GILT, material="metal")
    b.box([XSH + P / 2.0 + 0.25, y + 9.9, (mz0 + mz1) / 2.0], [0.5, 0.8, mz1 - mz0 + 1.6], GILT,
          material="metal")
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 3.0, 2.4, "#e8c8d0"), B(0.0, 3.0, 0.0, 8.2, 0.2, 2.6, GILT, m="metal")],
          -45.0, IZ0 + 1.3, y, 0)
    b.box([-45.0, y + 7.0, IZ0 + 0.08], [7.0, 5.0, 0.06], "#d8e8f0", collide=False, decal="mirror")
    for k in range(7):
        for yy in (y + 4.4, y + 9.6):
            b.box([-48.2 + k * 1.07, yy, IZ0 + 0.2], [0.4, 0.4, 0.3], "#fff4d8", material="neon", collide=False)
    stamp(b, fx.sofa("#e8a8b8", 7.0, 3.0), -41.8, -70.0, y, 3)
    for x, z in ((-47.0, -66.0), (-42.0, -60.0)):
        place(b, "flower_pot", x, z, y, 0, hide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 0.3, 7.0, 4.0, "#c8a8b0"), B(0.0, 0.0, 4.2, 0.3, 7.0, 4.0, "#d8b8c0")],
          -41.6, -78.0, y)
    # ---- the ballet dressing room: the long mirror and counter, tutus on
    # their rail, the barre
    stamp(b, fx.counter(20.0, 2.0, "#e8e0d8", "#c8b8a8", "#d8d0c8"), XDR - P / 2.0 - 1.0, -69.0, y, 3)
    b.box([XDR - P / 2.0 - 0.08, y + 7.0, -69.0], [20.0, 4.0, 0.06], "#d8e8f0", collide=False, decal="mirror",
          r=[0.0, -math.pi / 2.0, 0.0])
    for x in (-38.4, -34.4):
        b.cyl([x, y + 3.4, -78.8], [0.3, 6.8, 0.3], GILT, material="metal")
    b.box([-36.4, y + 6.6, -78.8], [4.0, 0.2, 0.2], GILT, material="metal")
    for k in range(3):
        b.cyl([-37.6 + k * 1.2, y + 4.8, -78.8], [1.4, 0.4, 1.4], ("#f8e8f0", "#e8f0f8", "#f8f0e0")[k])
        b.box([-37.6 + k * 1.2, y + 5.6, -78.8], [0.5, 1.4, 0.4], ("#f0d0e0", "#d0e0f0", "#f0e0c0")[k])
    for z in (-74.0, -62.0):
        stamp(b, fx.bench(5.0, "#c8b8a8", WOOD_DARK), -36.0, z, y, 1)
    # ---- the corridor behind: a rail of costumes
    for x in (-48.0, -38.0):
        b.cyl([x, y + 3.4, -51.8], [0.3, 6.8, 0.3], IRON, material="metal")
    b.box([-43.0, y + 6.6, -51.8], [10.0, 0.2, 0.2], IRON, material="metal")
    for k in range(9):
        b.box([-47.0 + k * 1.0, y + 4.4, -51.8], [0.8, 4.0, 1.6],
              ("#8a1a2a", "#1a3a6a", "#d8b040", "#2a6a3a", "#6a2a6a")[k % 5])
    # ---- the costume workshop: cutting tables, the dress forms, bolts of
    # cloth on the shelves, the big rail
    for z in (-74.0, -64.0):
        stamp(b, fx.table(10.0, 4.0, "#c8b898", WOOD_DARK), 42.0, z, y)
    for k, col in enumerate(("#8a1a2a", "#d8b040", "#1a3a6a", "#f2ead8")):
        stamp(b, [C(0.0, 0.0, 0.0, 1.0, 0.2, 1.0, WOOD_DARK), C(0.0, 0.2, 0.0, 0.2, 3.0, 0.2, WOOD_DARK),
                  R(0.0, 3.2, 0.0, 1.6, 2.6, 1.2, col), C(0.0, 5.8, 0.0, 0.5, 0.6, 0.5, WOOD_DARK)],
              50.0, -78.0 + k * 3.2 + 4.0, y)
    stamp(b, fx.shelf_unit(14.0, 3, 2.0, "#6a5a48", metal=False), 44.0, ZP - H - 1.0, y, 2)
    for k, top in enumerate(fx.shelf_tops(3)[1:]):
        for j in range(5):
            b.cyl([38.0 + j * 2.8, y + top + 0.6, ZP - H - 1.0], [1.0, 1.2, 1.0],
                  ("#8a1a2a", "#1a3a6a", "#d8b040", "#2a6a3a", "#e8e0d8")[(j + k) % 5], collide=False)
    for x in (40.0, 48.0):
        hang(b, fx.pendant(2.0, CREAM_WALL), x, C2, -69.0)
    y = F3
    # ---- the paint frame: the cloth on its frame, the pots, the bridge
    b.box([-42.0, y + 6.6, IZ0 + 0.08], [22.0, 10.0, 0.06], "#a8b8c8", collide=False, decal="opera_backdrop")
    b.box([-42.0, y + 11.9, IZ0 + 0.35], [22.6, 0.6, 0.6], WOOD_DARK)
    stamp(b, fx.table(12.0, 3.0, "#8a7a6a", WOOD_DARK), -42.0, -70.0, y)
    for k in range(5):
        b.cyl([-47.0 + k * 2.4, y + TABLE_TOP + 0.6, -70.0], [1.0, 1.2, 1.0],
              ("#c83a2a", "#2a6ac8", "#e8c040", "#3aa04a", "#f2f0ea")[k])
    # ---- the rope loft: coils, sandbags, a winch
    for x, z in ((40.0, -76.0), (46.0, -76.0), (52.0, -60.0)):
        b.cyl([x, y + 0.5, z], [3.4, 1.0, 3.4], "#a88a5a")
    for k in range(4):
        b.box([36.0 + k * 1.8, y + 0.9, -54.0], [1.4, 1.8, 1.4], "#a8946a")
    for sx in (-1.0, 1.0):
        hang(b, fx.pendant(2.0, CREAM_WALL), sx * 42.0, C3, -66.0)


# ================================================================ the roof
def _statue(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, colour: str = GILT,
            solid: bool = True) -> None:
    """A gilded figure, arms raised, on whatever is under (x, y, z)."""
    b.box([x, y + 1.4 * s, z], [2.0 * s, 2.8 * s, 1.4 * s], colour, material="metal", collide=solid)
    b.box([x, y + 4.2 * s, z], [1.8 * s, 2.8 * s, 1.2 * s], colour, material="metal", collide=solid)
    b.box([x, y + 6.1 * s, z], [1.1 * s, 1.0 * s, 1.1 * s], colour, material="metal", collide=solid)
    for dx in (-1.1, 1.1):
        b.box([x + dx * s, y + 6.4 * s, z], [0.6 * s, 3.2 * s, 0.6 * s], colour, material="metal",
              collide=solid)


def _roof(b: ArenaArea) -> None:
    y = ROOF
    # ---- the parapet all round (open nowhere: it is a long way down)
    _rail(b, "x", Z1 - H, IX0 + 0.6, IX1 - 0.6, y, STONE, height=2.6, t=1.2, cap=STONE_PALE)
    _rail(b, "z", X0 + H, ZP + H, Z1 - T, y, STONE, height=2.6, t=1.2, cap=STONE_PALE)
    _rail(b, "z", X1 - H, ZP + H, Z1 - T, y, STONE, height=2.6, t=1.2, cap=STONE_PALE)
    _rail(b, "z", X0 + H, Z0 + T, ZP - H, y, STONE, height=2.6, t=1.2, cap=STONE_PALE)
    _rail(b, "z", X1 - H, Z0 + T, ZP - H, y, STONE, height=2.6, t=1.2, cap=STONE_PALE)
    for lo, hi in ((IX0, XDR - P / 2.0), (XCW + P / 2.0, IX1)):
        _rail(b, "x", Z0 + H, lo, hi, y, STONE, height=2.6, t=1.2, cap=STONE_PALE)
    # ---- the dome over the auditorium, tier on tier of green copper, gilt
    # ribs and the lantern on its crown
    for k, (r, h) in enumerate(((31.0, 2.4), (26.0, 2.4), (20.0, 2.6), (13.0, 2.6), (7.0, 2.4))):
        y0 = y + sum(t for _, t in ((31.0, 2.4), (26.0, 2.4), (20.0, 2.6), (13.0, 2.6), (7.0, 2.4))[:k])
        b.cyl([0.0, y0 + h / 2.0, -30.0], [r * 2.0 * 0.62, h, r * 2.0 * 0.62], COPPER)
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([math.sin(a) * 14.0, y + 2.6, -30.0 + math.cos(a) * 14.0], [1.0, 0.4, 1.0], GILT,
              material="metal")
    b.cyl([0.0, y + 13.6, -30.0], [3.0, 2.8, 3.0], GILT, material="metal")
    b.cone([0.0, y + 16.6, -30.0], [3.4, 3.2, 3.4], GILT, material="metal")
    # ---- the skylight's iron frame over the grand staircase
    x0, x1, z0, z1 = SKYLIGHT
    for k in range(1, 6):
        b.box([x0 + (x1 - x0) * k / 6.0, y + 0.08, (z0 + z1) / 2.0], [0.3, 0.16, z1 - z0], IRON,
              material="metal", collide=False)
    b.box([0.0, y + 0.08, (z0 + z1) / 2.0], [x1 - x0, 0.16, 0.3], IRON, material="metal", collide=False)
    # ---- Apollo with his lyre over the front, Harmony and Poetry at the
    # corners, Pegasus on each corner of the fly tower
    b.box([0.0, y + 1.6, 33.6], [8.0, 3.2, 4.0], STONE_PALE)
    _statue(b, 0.0, y + 3.2, 33.6, 1.3)
    b.box([0.0, y + 3.2 + 10.6, 33.6], [3.6, 3.6, 0.5], GILT, material="metal", collide=False)
    for x in (-50.0, 50.0):
        b.box([x, y + 1.2, 33.6], [4.0, 2.4, 4.0], STONE_PALE)
        _statue(b, x, y + 2.4, 33.6, 1.0)
    for x in (-27.0, 27.0):
        for z in (Z0 + 3.0, ZP - 2.4):
            b.box([x, FLY_TOP + 1.6, z], [2.0, 1.6, 4.0], GILT, material="metal", collide=False)
            b.box([x, FLY_TOP + 3.0, z + 1.6], [1.0, 1.6, 1.0], GILT, material="metal", collide=False)
            b.box([x, FLY_TOP + 2.6, z], [4.2, 0.3, 1.6], GILT, material="metal", collide=False)
    # ---- chimneys, snow drifts, a duckboard path to the stair's hatch
    for x, z in ((-46.0, -30.0), (46.0, -30.0), (-46.0, 24.0), (46.0, 24.0)):
        b.box([x, y + 3.0, z], [3.0, 6.0, 4.0], "#7a4a3a", decal="bricks")
        b.box([x, y + 6.2, z], [3.6, 0.4, 4.6], "#5a3a2e")
    for x, z, w_, d in ((-40.0, 30.0, 10.0, 4.0), (30.0, -40.0, 6.0, 10.0), (-50.0, -20.0, 4.0, 12.0),
                        (12.0, 22.0, 14.0, 4.0), (-20.0, -70.0, 8.0, 6.0), (44.0, 6.0, 6.0, 6.0)):
        b.box([x, y + 0.3, z], [w_, 0.6, d], SNOW)
    slab(b, rect(38.0, 44.0, -8.0, 30.0), y + 0.3, 0.3, "#6a5a44")


# ============================================================== outside
def _outside(b: ArenaArea, s: Surfaces, rng: random.Random) -> None:
    # ---- the portico: the terrace before the doors, the steps down to the
    # square, the loggia over it on its columns
    slab(b, rect(-48.0, 48.0, Z1, 48.0), F1, F1, STONE_DARK)
    s.reserve(rect(-48.0, 48.0, Z1, 54.0))
    flight(b, "z", 54.0, 48.0, -30.0, 30.0, 0.0, F1, STONE_PALE, fill=0.0)
    for lo, hi in ((-48.0, -30.0), (30.0, 48.0)):
        _rail(b, "x", 47.75, lo, hi, F1, STONE_PALE, height=2.6, cap=STONE)
    for x in (-47.75, 47.75):
        _rail(b, "z", x, Z1, 47.5, F1, STONE_PALE, height=2.6, cap=STONE)
    slab(b, rect(-40.0, 40.0, Z1, 44.0), F2, 1.0, STONE)
    _rail(b, "x", 43.75, -40.0, 40.0, F2, STONE_PALE, height=2.8, cap=GILT)
    for x in (-39.75, 39.75):
        _rail(b, "z", x, Z1, 43.5, F2, STONE_PALE, height=2.8, cap=GILT)
    for x in (-37.0, -28.0, -19.0, -5.5, 5.5, 19.0, 28.0, 37.0):
        _column(b, x, 42.0, F1, F2 - 1.0, MARBLE_GREEN, GILT, 1.6)
    # lamps at the foot of the steps: a bronze figure holding up the lamps
    for x in (-33.0, 33.0):
        b.box([x, 1.6, 52.0], [3.0, 3.2, 3.0], STONE_PALE)
        b.box([x, 5.2, 52.0], [1.2, 4.0, 1.0], "#5a4a2a", material="metal")
        b.cyl([x, 8.8, 52.0], [0.5, 3.2, 0.5], "#5a4a2a", material="metal")
        b.box([x, 10.5, 52.0], [4.2, 0.4, 0.4], "#5a4a2a", material="metal", collide=False)
        for dx in (-2.0, 0.0, 2.0):
            b.sphere([x + dx, 11.4 - (0.1 if dx == 0 else 0.0), 52.0], [1.3, 1.5, 1.3], LAMP, material="neon",
                     collide=False)
    # the name across the front, over the loggia
    b.box([0.0, F3 + 10.8, Z1 + 0.3], [60.0, 3.4, 0.6], STONE_DARK)
    letters(b, 0.0, F3 + 10.8, Z1 + 0.6, "ACADEMIE DE MUSIQUE", 2.2, STONE_DARK, GILT, "z+", depth=0.2)
    for x in (-26.0, 26.0):
        b.box([x, F3 + 5.0, Z1 + 0.25], [5.0, 5.0, 0.5], GILT, material="metal")
        b.cyl([x, F3 + 5.0, Z1 + 0.55], [3.2, 0.1, 3.2], "#2a6a5a")
    # ---- the square: the street before the opera, the island with its
    # frozen fountain, the cafe's terrace, the kiosk and the column
    deck = rect(-124.0, -92.0, 54.0, 100.0)
    s.reserve(deck)
    s.lay(rect(-HALF[0], HALF[0], 54.0, 66.0), 0.12, COBBLE)
    island = rect(-60.0, 60.0, 72.0, 108.0)
    slab(b, island, 1.2, 1.2, "#c8ccd4", studs=True)
    s.reserve(island)
    s.lay(rect(-HALF[0], HALF[0], 66.0, HALF[1]), 0.12, COBBLE)
    b.cyl([0.0, 1.2 + 1.0, 90.0], [36.0, 2.0, 24.0], STONE_PALE)
    b.cyl([0.0, 1.2 + 2.05, 90.0], [32.0, 0.1, 20.0], "#c8e8f4", material="glass", alpha=0.9)
    b.cyl([0.0, 1.2 + 4.6, 90.0], [4.0, 4.8, 4.0], STONE_PALE)
    b.cyl([0.0, 1.2 + 7.2, 90.0], [9.0, 0.6, 9.0], STONE_PALE)
    for k in range(6):
        a = k * math.pi / 3.0
        b.cone([math.sin(a) * 3.0, 1.2 + 7.2, 90.0 + math.cos(a) * 3.0], [0.6, 3.0, 0.6], "#e8f4ff",
               material="glass", alpha=0.85, collide=False)
    for x, z in ((-50.0, 76.0), (50.0, 76.0), (-50.0, 104.0), (50.0, 104.0), (-24.0, 104.0), (24.0, 104.0)):
        b.cyl([x, 1.2 + 5.5, z], [0.7, 11.0, 0.7], IRON, material="metal")
        b.box([x, 1.2 + 11.2, z], [1.6, 0.4, 1.6], IRON, material="metal")
        b.box([x, 1.2 + 12.2, z], [1.2, 1.6, 1.2], LAMP, material="neon")
    for x in (-36.0, 36.0):
        for z in (78.0, 102.0):
            stamp(b, fx.bench(6.0, "#5a3a22", IRON), x, z, 1.2, 0 if z > 90 else 2)
    for x, z in ((-56.0, 80.0), (56.0, 80.0), (-56.0, 100.0), (56.0, 100.0)):
        b.box([x, 1.2 + 1.0, z], [3.0, 2.0, 3.0], STONE_PALE)
    # the Morris column in its posters
    b.cyl([-80.0, 3.0, 70.0], [5.0, 6.0, 5.0], "#2a4a3a")
    b.cyl([-80.0, 7.6, 70.0], [4.0, 3.2, 4.0], "#e8d8b0", decal="opera_poster")
    b.cyl([-80.0, 9.6, 70.0], [5.4, 0.8, 5.4], "#2a4a3a")
    b.cone([-80.0, 11.0, 70.0], [5.0, 2.0, 5.0], "#2a4a3a")
    # the newspaper kiosk
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 6.0, 5.0, "#2a4a3a"), B(0.0, 6.0, 0.0, 8.4, 0.6, 6.4, "#1a3a2a"),
              B(0.0, 6.6, 0.0, 5.0, 1.6, 4.0, "#2a4a3a"), B(0.0, 2.4, 2.56, 6.0, 2.4, 0.06, "#e8e0d0")],
          80.0, 70.0, 0.12)
    # ---- the Cafe de la Paix: its terrace deck, tables, the awning
    slab(b, deck, 1.0, 1.0, "#6a4a2a")
    for z in (60.0, 70.0, 80.0, 90.0):
        for x in (-116.0, -104.0):
            stamp(b, [C(0.0, 0.0, 0.0, 0.5, TABLE_TOP, 0.5, IRON, m="metal"),
                      C(0.0, TABLE_TOP, 0.0, 2.8, 0.2, 2.8, MARBLE)], x, z, 1.0)
            place(b, "dining_chair", x - 2.4, z, 1.0, 1, hide=False)
            place(b, "dining_chair", x + 2.4, z, 1.0, 3, hide=False)
    b.box([-120.0, 11.5, 77.0], [16.0, 0.4, 46.0], "#8a1a24", collide=False)
    for z in (55.0, 99.0):
        b.cyl([-113.0, 6.3, z], [0.5, 10.6, 0.5], IRON, material="metal")
    letters(b, -HALF[0] + 0.1, 16.0, 77.0, "CAFE DE LA PAIX", 2.4, "#1a1a1e", GILT, "x+", depth=0.2)
    # ---- the west: the carriage drive up to the Emperor's door
    for k in range(6):
        z0 = 34.0 - (k + 1) * 4.3
        slab(b, rect(-72.0, -58.0, z0, z0 + 4.3), 0.75 * (k + 1), 0.75 * (k + 1), STONE_DARK)
    s.reserve(rect(-72.0, -56.0, -6.0, 34.0))
    slab(b, rect(-72.0, -56.0, -6.0, 8.2), F1, F1, STONE_DARK)
    _rail(b, "x", -5.75, -72.0, -56.0, F1, STONE_PALE, height=2.6, cap=STONE)
    _rail(b, "z", -71.75, -5.5, 8.2, F1, STONE_PALE, height=2.6, cap=STONE)
    for x, z in ((-70.0, -4.0), (-70.0, 6.4)):
        _column(b, x, z, F1, F1 + 11.0, STONE_PALE, STONE, 1.6)
    slab(b, rect(-72.0, -56.0, -6.0, 8.2), F1 + 12.0, 1.0, STONE)
    b.box([-64.0, F1 + 12.1, 1.1], [15.6, 0.2, 13.8], SNOW, collide=False)
    # the west garden in the snow: hedges, a statue, bare trees
    for x, z, w_, d in ((-110.0, 20.0, 4.0, 30.0), (-90.0, -40.0, 30.0, 4.0), (-110.0, -70.0, 4.0, 30.0)):
        b.box([x, 2.0, z], [w_, 4.0, d], "#2a4a2e")
        b.box([x, 4.2, z], [w_ - 0.4, 0.4, d - 0.4], SNOW)
    s.reserve(rect(-128.0, -58.0, -118.0, 48.0))
    s.lay(rect(-128.0, -58.0, -118.0, 48.0), 0.4, "#dde2ea", studs=True)
    b.box([-92.0, 1.4, 10.0], [4.0, 2.0, 4.0], STONE_PALE)
    _statue(b, -92.0, 2.4, 10.0, 1.0, "#5a6a5a")
    # ---- the east: the stage door alley, its steps, the side door's
    pave = rect(114.0, HALF[0], -118.0, 50.0)
    s.reserve(pave)
    slab(b, pave, 0.6, 0.6, "#8a8680")
    s.lay(rect(58.0, HALF[0], -118.0, 54.0), 0.12, COBBLE)
    slab(b, rect(X1, 62.0, -76.0, -62.0), STAGE, STAGE, STONE_DARK)
    flight(b, "x", 72.0, 62.0, -74.0, -64.0, 0.0, STAGE, STONE_DARK, fill=0.0)
    _rail(b, "x", -75.75, X1, 62.0, STAGE, IRON, height=3.0)
    _rail(b, "x", -62.25, X1, 62.0, STAGE, IRON, height=3.0)
    b.box([59.0, STAGE + 10.4, -69.0], [6.0, 0.4, 7.0], IRON, material="metal", collide=False)
    b.box([X1 + 0.3, STAGE + 11.6, -69.0], [0.4, 1.6, 6.0], "#2a2a30", collide=False)
    letters(b, X1 + 0.52, STAGE + 11.6, -69.0, "STAGE DOOR", 0.9, "#2a2a30", LAMP, "x+", depth=0.04)
    slab(b, rect(X1, 61.0, -22.0, -13.0), F1, F1, STONE_DARK)
    flight(b, "x", 67.0, 61.0, -21.0, -14.0, 0.0, F1, STONE_DARK, fill=0.0)
    for x, z in ((76.0, -40.0), (80.0, -20.0), (110.0, -90.0), (118.0, 10.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 4.0, 4.0, 4.0, "#8a6a42")], x, z, 0.12)
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 2.6, 3.0, "#5a5a60", m="metal")], 70.0, -50.0, 0.12)
    # the scenery wagon in the alley, its flats lashed on
    stamp(b, [B(0.0, 1.4, 0.0, 6.0, 1.0, 16.0, "#5a3a22"), B(0.0, 2.4, 0.0, 0.8, 10.0, 14.0, "#5a7a5a")],
          96.0, -50.0, 0.12)
    for dz in (-6.0, 6.0):
        for dx in (-3.2, 3.2):
            b.box([96.0 + dx, 1.5, -50.0 + dz], [0.6, 3.0, 3.0], WOOD_DARK)
    # ---- the north: the scene dock's platform and its steps
    slab(b, rect(26.0, 50.0, -92.0, Z0), STAGE, STAGE, STONE_DARK)
    flight(b, "x", 60.0, 50.0, -92.0, -86.0, 0.0, STAGE, STONE_DARK, fill=0.0)
    flight(b, "x", 16.0, 26.0, -92.0, -86.0, 0.0, STAGE, STONE_DARK, fill=0.0)
    _rail(b, "x", -91.75, 26.0, 50.0, STAGE, IRON, height=3.0)
    for x in (26.25, 49.75):
        _rail(b, "z", x, -85.5, Z0, STAGE, IRON, height=3.0)
    s.reserve(rect(16.0, 60.0, -92.0, Z0))
    s.lay(rect(-58.0, 58.0, -118.0, Z0), 0.12, COBBLE)
    for x in (-10.0, -4.0, 4.0, 10.0):
        b.box([x, 0.12 + 7.0, -100.0], [0.6, 14.0, 8.0], "#4a6a4a")
        b.box([x + 1.3, 0.12 + 0.4, -100.0], [2.0, 0.8, 1.0], WOOD_DARK)
    # ---- the neighbours: the square's tall houses, windows lit
    _facades(b, rng)


def _facades(b: ArenaArea, rng: random.Random) -> None:
    hx, hz = HALF
    for side in ("x-", "x+", "z-", "z+"):
        along_x = side in ("z-", "z+")
        span = 2 * (hx if along_x else hz)
        at = (hz if along_x else hx) * (-1.0 if side.endswith("-") else 1.0)
        inward = -1.0 if side.endswith("+") else 1.0
        n = int(span // 11)
        for i in range(n):
            u = -span / 2.0 + (i + 0.5) * span / n
            for row, yy in enumerate((9.0, 16.0, 23.0)):
                if rng.random() < 0.25:
                    continue
                lit = rng.random() < 0.55
                colour = rng.choice((LAMP, "#ffc070", "#ffe8b0")) if lit else "#1a2030"
                face = at + inward * 0.12
                if along_x:
                    b.box([u, yy, face], [3.0, 4.2, 0.2], colour, material="neon" if lit else "glass",
                          collide=False)
                else:
                    b.box([face, yy, u], [0.2, 4.2, 3.0], colour, material="neon" if lit else "glass",
                          collide=False)
        # the mansard along the top
        if along_x:
            b.box([0.0, 32.0, at - inward * 2.5], [span - 8.0, 5.0, 3.0], "#4a5060", collide=False)
            b.box([0.0, 34.7, at - inward * 2.5], [span - 8.4, 0.4, 3.4], SNOW, collide=False)
        else:
            b.box([at - inward * 2.5, 32.0, 0.0], [3.0, 5.0, span - 12.0], "#4a5060", collide=False)
            b.box([at - inward * 2.5, 34.75, 0.0], [3.4, 0.4, span - 12.4], SNOW, collide=False)


# ======================================================= the city round it
def _paris(b: ArenaArea, rng: random.Random) -> None:
    """Beyond the square's houses: the roofs of Paris -- six storeys of
    cream stone under grey mansards, chimney pots, lit windows -- and the
    new iron tower on the skyline."""
    hx, hz = HALF[0] + b.margin, HALF[1] + b.margin
    for side in ("x-", "x+", "z-", "z+"):
        along_x = side in ("z-", "z+")
        span = 2 * (hx if along_x else hz) + 60.0
        sign = -1.0 if side.endswith("-") else 1.0
        n = int(span // 26)
        for row in range(2):
            for i in range(n):
                u = -span / 2.0 + (i + 0.5) * span / n + rng.uniform(-3.0, 3.0)
                d = (hz if along_x else hx) + 14.0 + row * 34.0 + rng.uniform(0.0, 6.0)
                h = rng.uniform(30.0, 44.0) + row * 8.0
                w_, deep = span / n - 1.0, rng.uniform(18.0, 26.0)
                x, z = (u, sign * d) if along_x else (sign * d, u)
                size = [w_, h + 4.0, deep] if along_x else [deep, h + 4.0, w_]
                stone = rng.choice(("#c8b896", "#d8c8a8", "#b8a888", "#c0b090"))
                sink = 3.0 + ((i * 7 + row * 5 + ("x-", "x+", "z-", "z+").index(side) * 11) % 41) * 0.037
                size[1] = h + sink
                b.box([x, (h - sink) / 2.0, z], size, stone, collide=False)
                roof = [size[0] - 2.0, 7.0, size[2] - 2.0]
                b.box([x, h - 2.0 + 3.5, z], roof, "#4a5060", collide=False)
                b.box([x, h - 2.0 + 7.2, z], [roof[0] - 1.0, 0.4, roof[2] - 1.0], SNOW, collide=False)
                for k in range(2):
                    cx = x + (rng.uniform(-0.35, 0.35) * size[0])
                    cz = z + (rng.uniform(-0.35, 0.35) * size[2])
                    b.box([cx, h + 6.0 + k * 1.3, cz], [2.0, 5.0 + k * 0.6, 2.0], "#8a4a3a", collide=False)
                if row == 0:
                    face = (z - sign * deep / 2.0 - sign * 0.1) if along_x else (x - sign * deep / 2.0 - sign * 0.1)
                    for floor in range(3):
                        for k in range(3):
                            if rng.random() < 0.45:
                                continue
                            off = (k - 1) * size[0 if along_x else 2] * 0.28
                            wy = 34.0 + floor * 6.0
                            if wy > h - 4.0:
                                continue
                            if along_x:
                                b.box([x + off, wy, face], [2.4, 3.4, 0.2], rng.choice((LAMP, "#ffc070")),
                                      material="neon", collide=False)
                            else:
                                b.box([face, wy, z + off], [0.2, 3.4, 2.4], rng.choice((LAMP, "#ffc070")),
                                      material="neon", collide=False)
    # the tower, far off over the roofs to the south-west
    tx, tz, top = -300.0, 420.0, 230.0
    iron = "#5a4636"
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([tx + sx * 18.0, 40.0, tz + sz * 18.0], [6.0, 84.0, 6.0], iron, collide=False,
                  r=[sz * 0.22, 0.0, -sx * 0.22])
    b.box([tx, 78.0, tz], [44.0, 4.0, 44.0], iron, collide=False)
    b.box([tx, 128.0, tz], [10.0, 96.0, 10.0], iron, collide=False)
    b.box([tx, 132.0, tz], [22.0, 3.0, 22.0], iron, collide=False)
    b.box([tx, 196.0, tz], [5.0, 64.0, 5.0], iron, collide=False)
    b.box([tx, top, tz], [2.0, 10.0, 2.0], "#ffd88a", material="neon", collide=False)
    for y in (80.0, 133.0, 180.0):
        b.box([tx, y + 2.6, tz], [8.0, 1.2, 8.0], "#ffd88a", material="neon", collide=False)


def _tree(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A plane tree in winter: a trunk taller than any jump, square boughs
    off the top of it, twigs, and the snow lying along the boughs."""
    trunk = 10.6 * s
    b.cyl([x, y + trunk / 2.0, z], [1.3 * s, trunk, 1.3 * s], "#5a4a3e")
    top = y + trunk
    for k, (dx, dz) in enumerate(((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))):
        lift = (k % 2) * 1.0 * s
        reach = (3.6 - (k % 2) * 0.6) * s
        size = [reach if dx else 0.6 * s, 0.6 * s, reach if dz else 0.6 * s]
        cx, cz = x + dx * reach / 2.0, z + dz * reach / 2.0
        b.box([cx, top - 0.3 * s + lift, cz], size, "#5a4a3e")
        b.box([cx, top + 0.05 * s + lift, cz], [size[0] * 0.9, 0.1 * s, size[2] * 0.9], SNOW, collide=False)
        tx, tz = x + dx * (reach - 0.3 * s), z + dz * (reach - 0.3 * s)
        b.box([tx, top + lift + 1.0 * s, tz], [0.4 * s, 2.6 * s, 0.4 * s], "#5a4a3e")
    b.box([x, top + 1.6 * s, z], [0.7 * s, 3.2 * s, 0.7 * s], "#5a4a3e")


def _dressing(b: ArenaArea, s: Surfaces, rng: random.Random) -> None:
    """The façade's pilasters and cornice, the stage house's pediment, the
    gardens on their terraces, the snowbanks, the alley and the yard."""
    # ---- pilasters up both sides, a cornice under the parapet
    for sx in (-1.0, 1.0):
        x = sx * (X1 + 0.3)
        for z in (-79.5, -64.0, -53.0, -28.0, -11.0, 15.0, 27.0, 36.0):
            b.box([x, (0.0 + ROOF) / 2.0, z], [0.6, ROOF, 1.6], STONE_PALE)
            b.box([x + sx * 0.15, ROOF - 1.4, z], [0.9, 1.2, 2.2], GILT_DARK, collide=False)
        b.box([sx * (X1 + 0.45), ROOF - 0.6, (Z0 + Z1) / 2.0], [0.9, 1.2, Z1 - Z0 + 1.8], STONE_PALE,
              collide=False)
    b.box([0.0, ROOF - 0.6, Z0 - 0.45], [X1 - X0, 1.2, 0.9], STONE_PALE, collide=False)
    b.box([0.0, ROOF - 0.6, Z1 + 0.45], [X1 - X0, 1.2, 0.9], STONE_PALE, collide=False)
    # gilt busts in medallions between the top windows, over the loggia
    for x in (-36.0, -22.0, -8.5, 8.5, 22.0, 36.0):
        b.cyl([x, F3 + 6.0, Z1 + 0.06], [3.4, 0.12, 3.4], GILT, material="metal",
              r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([x, F3 + 6.0, Z1 + 0.1], [1.2, 1.8, 0.2], "#a8842a", material="metal", collide=False)
    # ---- the stage house's pediment, and Apollo with his lyre on it
    for k in range(5):
        w_ = 60.0 - k * 12.0
        b.box([0.0, FLY_TOP + 0.8 + 1.2 + k * 2.4, ZP + 0.0], [w_, 2.4, 1.6], STONE, collide=False)
    b.box([0.0, FLY_TOP + 0.8 + 13.2, ZP], [3.0, 2.4, 2.0], STONE_PALE, collide=False)
    _statue(b, 0.0, FLY_TOP + 0.8 + 14.4, ZP, 1.8, GILT, solid=False)
    b.box([0.0, FLY_TOP + 0.8 + 14.4 + 8.0 * 1.8 + 2.0, ZP], [4.0, 4.4, 0.6], GILT, material="metal",
          collide=False)
    # ---- the west garden: a terrace with the bandstand, hedges, snowbanks
    terrace = rect(-124.0, -84.0, -62.0, -14.0)
    s.reserve(terrace)
    slab(b, terrace, 1.8, 1.8, "#a8a094")
    b.box([-104.0, 1.8 + 0.04, -38.0], [38.0, 0.08, 46.0], SNOW, collide=False)
    kiosk = (-104.0, -38.0)
    b.cyl([kiosk[0], 1.8 + 0.8, kiosk[1]], [20.0, 1.6, 20.0], STONE_PALE)
    for k in range(8):
        a = k * math.pi / 4.0
        b.cyl([kiosk[0] + math.sin(a) * 7.6, 3.4 + 4.6, kiosk[1] + math.cos(a) * 7.6], [0.6, 9.2, 0.6],
              "#2a4a3a", material="metal")
    b.cyl([kiosk[0], 3.4 + 9.6, kiosk[1]], [19.0, 0.8, 19.0], "#2a4a3a")
    b.cone([kiosk[0], 3.4 + 12.0, kiosk[1]], [18.0, 4.0, 18.0], "#2a4a3a")
    b.cone([kiosk[0], 3.4 + 12.2, kiosk[1]], [15.0, 3.6, 15.0], SNOW, collide=False)
    b.sphere([kiosk[0], 3.4 + 14.4, kiosk[1]], [1.2, 1.2, 1.2], GILT, material="metal")
    for z0, z1 in ((-58.0, -50.0), (-26.0, -18.0)):
        for x0, x1 in ((-120.0, -112.0), (-96.0, -88.0)):
            b.box([(x0 + x1) / 2.0, 1.8 + 1.2, (z0 + z1) / 2.0], [x1 - x0, 2.4, z1 - z0], "#2a4a2e")
            b.box([(x0 + x1) / 2.0, 1.8 + 2.5, (z0 + z1) / 2.0], [x1 - x0 - 0.4, 0.2, z1 - z0 - 0.4], SNOW,
                  collide=False)
    for x, z, w_, d, h in ((-126.0, -100.0, 3.0, 30.0, 1.6), (-126.0, 30.0, 3.0, 24.0, 1.2),
                           (-70.0, -116.0, 20.0, 3.0, 1.4), (-100.0, 44.0, 26.0, 3.0, 1.0),
                           (126.0, -60.0, 3.0, 40.0, 1.4), (126.0, 30.0, 3.0, 30.0, 1.0),
                           (90.0, -116.0, 30.0, 3.0, 1.6), (-40.0, -116.0, 24.0, 3.0, 1.2),
                           (40.0, -116.0, 18.0, 3.0, 1.0), (-110.0, 116.0, 30.0, 3.0, 1.4),
                           (100.0, 116.0, 30.0, 3.0, 1.2), (0.0, 117.0, 40.0, 3.0, 1.0)):
        b.box([x, 0.4 + h / 2.0, z], [w_, h, d], SNOW)
    for x, z in ((-120.0, -2.0), (-76.0, -96.0), (-100.0, 30.0), (-72.0, -40.0), (-118.0, -84.0)):
        _tree(b, x, 0.4, z, 1.0)
    for x, z in ((-56.0, 80.0), (56.0, 80.0), (-56.0, 100.0), (56.0, 100.0)):
        _tree(b, x, 3.2, z, 1.1)
    for x, z in ((-36.0, 112.0), (36.0, 112.0), (-110.0, 64.0)):
        _tree(b, x, 0.12, z, 1.2)
    # ---- the alley: its raised pavement, a coal heap, barrels, a cab
    b.box([114.2, 0.75, -34.0], [0.4, 0.3, 168.0], "#6a6660", collide=False)
    for k in range(5):
        b.box([62.0 + k * 1.5, 0.12 + 0.9 - k * 0.15, -80.0 + (k % 2) * 1.2], [3.0, 1.8 - k * 0.3, 4.0], "#1a1a1e")
    for x, z in ((66.0, -56.0), (68.5, -56.0), (66.0, -58.5), (102.0, 10.0), (104.5, 10.0)):
        b.cyl([x, 0.12 + 1.4, z], [2.2, 2.8, 2.2], "#6a4a2a")
    stamp(b, [B(0.0, 1.6, 0.0, 4.2, 4.0, 6.0, "#1a1a24"), B(0.0, 5.6, 0.0, 4.4, 0.4, 6.4, "#2a2a34"),
              B(0.0, 6.0, 0.0, 4.0, 0.4, 5.8, SNOW)], 96.0, 20.0, 0.12)
    for dz in (-2.4, 2.4):
        for dx in (-2.4, 2.4):
            b.box([96.0 + dx, 0.12 + 0.9, 20.0 + dz], [0.4, 1.8, 1.8], "#3a1a1a")
    # ---- the yard behind: the boiler house and its stack
    stamp(b, [B(0.0, 0.0, 0.0, 16.0, 10.0, 12.0, "#8a4a3a", dec="bricks"),
              B(0.0, 10.0, 0.0, 17.0, 1.0, 13.0, "#5a5a60"), B(0.0, 11.0, 0.0, 16.0, 0.4, 12.0, SNOW)],
          -40.0, -104.0, 0.12)
    b.cyl([-34.0, 0.12 + 10.0 + 9.0, -100.0], [3.4, 18.0, 3.4], "#7a3a2e")
    b.cyl([-34.0, 0.12 + 28.4, -100.0], [4.0, 0.8, 4.0], "#3a3a3e")


def _ceilings(b: ArenaArea) -> None:
    """A painted ceiling in every room that has one of its own (the
    corridors' and the stair hall's are the floors above them)."""
    plain = {"vestibule": "ea26_filigree", "foyer": "", "moon": "", "sun": "", "danse": "",
             "boxoffice": "", "cloakroom": "", "glacier": "frost", "smoking": "", "lounge": "",
             "office": "", "music": "", "wigs": "", "archive": "", "prima": "", "ballet": "",
             "workshop": "", "dresscorr": "", "ropeloft": "", "paintframe": "", "lake": "planks",
             "traproom": "planks", "props": "planks"}
    for key, name, inner, y0, y1, colour, floor, decal in ROOMS:
        if key not in plain or key == "foyer":
            continue
        x0, x1, z0, z1 = inner
        part = b.box([(x0 + x1) / 2.0, y1 - 0.02, (z0 + z1) / 2.0], [x1 - x0, 0.04, z1 - z0],
                     "#efe6d0" if key not in ("smoking", "office", "archive", "music", "lake", "traproom",
                                              "props") else "#4a3020",
                     collide=False, decal=plain[key])
        if plain[key]:
            part["dw"] = 1


# =================================================================== shell
def _shell(b: ArenaArea, w: Walls) -> None:
    w.build(b)
    # the fly tower over the stage, its walls on the proscenium's and the
    # back wall's tops and its roof
    for z in (ZP, Z0 + H):
        b.box([0.0, (ROOF + FLY_TOP) / 2.0, z], [XCW - XDR - P, FLY_TOP - ROOF, T], STONE)
    slab(b, rect(XDR - P / 2.0, XCW + P / 2.0, Z0, ZP + H), FLY_TOP + 0.8, 0.8, ZINC)


# ==================================================================== rigs
def _rigs(b: ArenaArea) -> None:
    """Everything that moves (static/js/worlds/whodunit/opera.js, and the
    world's own kinds in whodunit_rigs.js)."""
    # ---- the house
    rig(b, "opera_chandelier", 0.0, C3 - 0.5, -30.0, drop=10.0)
    rig(b, "opera_curtain", 0.0, ARCH_TOP - 0.2, ZP - 0.1, w=40.0, h=19.0)
    rig(b, "opera_spotlamp", 0.0, F3 + 6.0, -12.0)
    rig(b, "wd_clock", 0.0, ARCH_TOP + 5.0, ZP + H + 0.6, r=2.4)
    for k, (x, thing) in enumerate(((-16.0, "violin"), (-11.0, "violin"), (-6.0, "cello"), (6.0, "horn"),
                                     (11.0, "violin"), (16.0, "violin"))):
        # each perched against the front of a stool, facing the conductor
        rig(b, "wd_npc", x, 0.6, -46.85, 0.0, act="play", thing=thing, seed=k, look="musician")
    # the timpanist in front of his drum (its head 2.85 up), his back to the house
    rig(b, "wd_npc", 19.0, 0.6, -44.9, math.pi, act="play", thing="drum", top=2.85, seed=7, look="musician")
    rig(b, "wd_npc", 0.0, 1.6, -42.3, math.pi, act="conduct", seed=3, look="musician")
    # ---- the boards, the flies, the effects
    rig(b, "opera_ballet", 8.0, STAGE, -70.0, n=3, r=5.0)
    rig(b, "opera_flies", 0.0, FLY_TOP - 2.0, -66.0, zs=[-60.0, -69.0, -78.0], w=44.0, top=FLY_TOP - 4.0,
        bottom=STAGE + 24.0)
    rig(b, "opera_sandbags", 0.0, F3 + 3.0, -66.0,
        pts=[(sx * 24.9, F3 + 2.0, z) for sx in (-1.0, 1.0) for z in (-77.0, -71.0, -65.0, -59.0, -53.0)])
    rig(b, "opera_thunder", 50.0, STAGE, -54.0, q=(42.0, STAGE, -54.0))
    rig(b, "opera_cuelights", -37.6, STAGE + 4.6, -53.6, n=6)
    rig(b, "wd_walker", -10.0, STAGE, -79.0, path=[(-20.0, STAGE, -79.0), (20.0, STAGE, -79.0)], speed=2.4,
        look="stagehand", carry="mop", seed=2)
    rig(b, "wd_birds", 0.0, FLY_TOP - 8.0, -66.0, n=4, r=12.0, bats=True, seed=4)
    # ---- under the stage
    rig(b, "opera_lift", 0.0, CELLAR, -63.0, travel=12.0)
    rig(b, "opera_boat", -45.0, CELLAR - 0.35, -65.0, rx=1.8, rz=5.0)
    rig(b, "opera_organ", -49.0, CELLAR + 3.8, -79.4)
    rig(b, "opera_lakecandles", -45.0, CELLAR - 0.4, -65.0,
        pts=[(-48.6, CELLAR - 0.4, -57.6), (-41.4, CELLAR - 0.4, -57.6), (-48.6, CELLAR - 0.4, -72.4),
             (-41.4, CELLAR - 0.4, -72.4)])
    rig(b, "wd_smoke", -45.0, CELLAR - 0.3, -65.0, n=7, rise=1.8, spread=4.0, size=4.5, colour="#e8f0f4",
        a=0.16, rate=0.06, wind=[0.0, 0.3], seed=9)
    rig(b, "opera_rats", -40.0, CELLAR, -80.0, path=[(-28.0, CELLAR, -80.2), (-43.0, CELLAR, -80.2)], n=2)
    rig(b, "opera_rats", 40.0, CELLAR, -51.2, path=[(28.0, CELLAR, -51.2), (50.0, CELLAR, -51.2)], n=3)
    # ---- the front of the house and upstairs
    rig(b, "opera_mask", -33.6, F2 + 4.6, -46.2, math.pi / 2.0)
    rig(b, "wd_walker", 0.0, F2, 30.0, path=[(-32.0, F2, 29.0), (32.0, F2, 29.0)], speed=4.0, look="usher",
        carry="lamp", seed=5)
    rig(b, "wd_walker", -44.0, F1, 2.0, path=[(-50.0, F1, -2.0), (-38.0, F1, 6.0)], speed=4.0, look="waiter",
        carry="tray", seed=8)
    # the rehearsal pianist on his bench at the grand's keys (x 35.2, 3.4 up)
    rig(b, "wd_npc", 36.65, F3, 24.0, -math.pi / 2.0, act="play", thing="piano", seat=1.8, top=3.4, bench=1, seed=6,
        look="musician")
    rig(b, "opera_ballet", -4.0, F3, 25.7, n=2, r=7.0)
    rig(b, "opera_sewing", 42.0, F2 + TABLE_TOP, -69.0,
        pts=[(39.0, F2 + TABLE_TOP, -74.0), (45.0, F2 + TABLE_TOP, -74.0), (39.0, F2 + TABLE_TOP, -64.0),
             (45.0, F2 + TABLE_TOP, -64.0)])
    # the seamstresses on their stools at the near machines
    for k, x in enumerate((39.0, 45.0)):
        rig(b, "wd_npc", x, F2, -76.6, 0.0, act="work", style="sew", seat=1.8, top=TABLE_TOP, bench=1, seed=10 + k,
            look="maid")
    # ---- the roof and the square
    for x, z in ((-46.0, -30.0), (46.0, -30.0), (-46.0, 24.0), (46.0, 24.0)):
        rig(b, "wd_smoke", x, ROOF + 6.4, z, n=6, rise=14.0, size=2.0, colour="#c8c8d0", a=0.35,
            seed=int(x + z))
    for x, y, z, seed in ((-20.0, ROOF, 27.0, 1), (30.0, ROOF, -40.0, 2), (-42.0, ROOF, -66.0, 3)):
        rig(b, "opera_pigeons", x, y, z, n=6, seed=seed)
    rig(b, "opera_carriage", 0.0, 0.12, 63.0,
        path=[(-68.0, 0.12, 62.0), (68.0, 0.12, 62.0), (68.0, 0.12, 114.0), (-68.0, 0.12, 114.0),
              (-68.0, 0.12, 62.0)], speed=9.0)
    rig(b, "opera_skaters", 0.0, 1.2 + 2.1, 90.0, n=3, rx=11.0, rz=6.0)
    lamps = [(x, 1.2 + 12.2, z) for x, z in ((-50.0, 76.0), (50.0, 76.0), (-50.0, 104.0), (50.0, 104.0),
                                            (-24.0, 104.0), (24.0, 104.0))]
    lamps += [(x + dx, 11.4, 52.0) for x in (-33.0, 33.0) for dx in (-2.0, 0.0, 2.0)]
    rig(b, "opera_gaslamps", 0.0, 12.0, 80.0, pts=lamps)
    rig(b, "wd_weather", 0.0, 0.0, 0.0, weather="snow", wind=[0.4, 0.2],
        inside=[[X0, X1, Z0, Z1, -20.0, ROOF - 0.5], [-40.0, 40.0, Z1, 44.0, 0.0, 16.0],
                [-72.0, -56.0, -6.0, 8.2, 0.0, F1 + 11.0]])


# ==================================================================== meta
def _meta(b: ArenaArea) -> None:
    # the guests arrive in the vestibule and at the foot of the grand stair
    starts = [(-10.0, 20.0), (0.0, 18.5), (10.0, 20.0), (-12.0, 27.0), (12.0, 27.0), (-6.0, 33.0),
              (6.0, 33.0), (0.0, 29.0), (-30.0, 4.0), (30.0, 4.0), (-30.0, -1.0), (30.0, -1.0),
              (-31.0, -6.5), (31.0, -6.5), (-17.0, 11.0), (17.0, 11.0)]
    for x, z in starts:
        b.team_spawn("start", x, F1, z, yaw=3.14159)
    g, u, top = F1, F2, F3
    # ---- downstairs
    room(b, "the vestibule", 0.0, g, 23.0, [(-10.0, 33.0), (10.0, 33.0)], snap=True)
    room(b, "the box office", -38.0, g, 29.0, [(-30.0, 17.5), (-50.0, 32.0)], snap=True)
    room(b, "the cloakroom", 38.0, g, 31.0, [(24.0, 30.0), (50.0, 30.0)], snap=True)
    room(b, "the grand staircase", -30.0, g, -1.0, [(30.0, -1.0)], snap=True)
    b.mark("clue", 0.0, LAND_Y, -5.0)
    room(b, "the Glacier Salon", -42.0, g, 1.0, [(-40.0, -5.0), (-50.0, 2.0)], snap=True)
    room(b, "the smoking room", 45.0, g, 1.0, [(40.0, -6.0), (50.0, 10.0)], snap=True)
    room(b, "the west corridor", -42.0, g, -30.0, [(-40.0, -46.0), (-46.0, -14.0)], snap=True)
    room(b, "the east corridor", 42.0, g, -30.0, [(40.0, -46.0), (46.0, -14.0)], snap=True)
    room(b, "the stalls", 0.0, 4.5, -12.8, [], snap=True)
    for x, y, z in ((-24.0, 1.5, -37.6), (24.0, 1.5, -37.6), (-32.2, 3.3, -21.3), (32.2, 3.3, -21.3)):
        cx, cz = clear_spot(b, x, y, z)
        b.mark("clue", cx, y, cz)
    room(b, "the orchestra pit", -8.0, 0.6, -45.0, [], snap=True)
    # ---- the boards, and under them
    room(b, "the stage", 9.0, STAGE, -64.0, [(-4.0, -56.0), (12.0, -77.0)], snap=True)
    b.mark("clue", *_snap(b, -13.0, STAGE + 5.0, -74.0))
    room(b, "stage left", -42.0, STAGE, -64.0, [(-46.0, -56.0), (-30.0, -78.0)], snap=True)
    room(b, "stage right", 42.0, STAGE, -66.0, [(36.0, -79.0), (40.0, -52.0)], snap=True)
    room(b, "the cellar lake", -35.0, CELLAR, -64.0, [(-52.0, -62.0), (-40.0, -78.0)], snap=True)
    room(b, "the trap room", 0.0, CELLAR, -74.0, [(-10.0, -54.0), (10.0, -78.0)], snap=True)
    room(b, "the prop store", 40.0, CELLAR, -66.0, [(32.0, -54.0), (52.0, -70.0)], snap=True)
    # ---- the first floor
    room(b, "the Grand Foyer", 0.0, u, 25.7, [(-28.0, 30.0), (28.0, 21.0)], snap=True)
    room(b, "the Salon of the Moon", -47.5, u, 19.0, [(-50.0, 33.0)], snap=True)
    room(b, "the Salon of the Sun", 47.5, u, 19.0, [(50.0, 33.0)], snap=True)
    room(b, "the loggia", 0.0, u, 41.0, [(-30.0, 41.0), (30.0, 41.0)], snap=True)
    room(b, "the gallery", -30.0, u, -1.0, [(30.0, -1.0), (0.0, 11.0)], snap=True)
    room(b, "the dress circle", 0.0, u, -12.9, [(-22.0, -12.9)], snap=True)
    room(b, "Box Five", -32.2, u, -46.2, [], roam=False)
    room(b, "the boxes", 32.2, u, -32.4, [], roam=False)
    room(b, "the west box corridor", -42.0, u, -30.0, [(-42.0, -14.0), (-40.0, -47.0)], snap=True)
    room(b, "the east box corridor", 42.0, u, -30.0, [(42.0, -14.0), (40.0, -47.0)], snap=True)
    room(b, "the subscribers' lounge", -46.0, u, 1.0, [(-40.0, -6.0)], snap=True)
    room(b, "the manager's office", 43.0, u, -3.0, [(40.0, 10.0)], snap=True)
    room(b, "the dressing-room corridor", -35.0, u, -53.65, [], snap=True)
    room(b, "the prima donna's dressing room", -44.3, u, -66.0, [(-44.0, -74.0)], snap=True)
    room(b, "the ballet dressing room", -35.0, u, -66.0, [(-35.0, -76.0)], snap=True)
    room(b, "the costume workshop", 40.0, u, -58.0, [(38.0, -69.0), (50.0, -62.0)], snap=True)
    # ---- the second floor
    room(b, "the Foyer de la Danse", 0.0, top, 25.7, [(-20.0, 25.7), (20.0, 30.0)], snap=True)
    room(b, "the music library", -47.0, top, 22.0, [(-48.0, 34.0)], snap=True)
    room(b, "the wig room", 47.5, top, 26.0, [(48.0, 18.0)], snap=True)
    room(b, "the archive", -46.0, top, -6.0, [(-40.0, 8.0)], snap=True)
    room(b, "the chandelier room", 41.0, top, 4.0, [(40.0, -7.0)], snap=True)
    room(b, "the gods", 0.0, top, -12.9, [(-22.0, -12.9)], snap=True)
    for x in (-32.2, 32.2):
        b.mark("clue", *_snap(b, x, top, -37.0))
    room(b, "the upper west corridor", -42.0, top, -30.0, [(-42.0, -14.0)], snap=True)
    room(b, "the upper east corridor", 42.0, top, -30.0, [(42.0, -14.0)], snap=True)
    room(b, "the paint frame", -42.0, top, -60.0, [(-50.0, -76.0)], snap=True)
    room(b, "the rope loft", 42.0, top, -66.0, [(36.0, -58.0)], snap=True)
    room(b, "the fly gallery", -27.0, top, -66.0, [], roam=False)
    # ---- the roof and outside
    room(b, "the roof", 0.0, ROOF, 23.0, [(-44.0, -22.0), (24.0, -44.0)], snap=True)
    room(b, "the portico", -14.0, g, 45.5, [(14.0, 45.5)], snap=True)
    room(b, "the square", 0.0, 1.2, 75.5, [(-40.0, 90.0), (40.0, 90.0)], snap=True)
    b.mark("clue", *_snap(b, 0.0, 0.12, 112.0))
    room(b, "the Cafe de la Paix", -108.0, 1.0, 75.0, [(-110.0, 95.0)], snap=True)
    room(b, "the stage door alley", 90.0, 0.12, -30.0, [(110.0, -100.0), (76.0, 20.0)], snap=True)
    room(b, "the Emperor's drive", -64.0, g, 1.0, [], snap=True)
    room(b, "the west garden", -95.0, 0.4, -20.0, [(-100.0, -100.0), (-120.0, 30.0)], snap=True)
    room(b, "the scene dock", 38.0, STAGE, -87.0, [], snap=True)
    b.mark("clue", *_snap(b, -40.0, 0.12, -110.0))
    # ---- every staircase, for the bots
    for x in (-17.0, 17.0):
        stair(b, (0.0, g, 14.3), (x, u, 9.6))
    for sx in (-1.0, 1.0):
        stair(b, (sx * 50.5, g, -21.6), (sx * 50.5, u, -46.2))
        stair(b, (sx * 47.9, u, -46.2), (sx * 47.9, top, -21.6))
        stair(b, (sx * 29.0, 1.5, -38.6), (sx * 29.0, STAGE, -52.6))
        stair(b, (sx * 35.0, STAGE, -53.8), (sx * 35.0, CELLAR, -78.4))
    stair(b, (-51.85, STAGE, -77.9), (-51.85, u, -61.0))
    stair(b, (-39.6, CELLAR, -53.2), (-39.6, g, -27.6))
    stair(b, (26.85, STAGE, -53.8), (33.5, u, -70.2))
    stair(b, (48.5, top, 11.1), (48.5, ROOF, -11.6))
    stair(b, (0.0, 0.12, 56.4), (0.0, g, 45.8))
    stair(b, (69.9, 0.12, -17.5), (51.8, g, -17.5))
    stair(b, (74.9, 0.12, -69.0), (51.0, STAGE, -69.0))
    stair(b, (62.9, 0.12, -89.0), (38.0, STAGE, -87.0))
    stair(b, (-65.0, 0.4, 40.0), (-64.0, g, 1.0))
    b.camera(0.0, 60.0, 130.0, 0.0, 10.0, 0.0)
    b.camera(-110.0, 70.0, -40.0, 0.0, 10.0, -30.0)
    b.camera(0.0, 24.0, -13.0, 0.0, 10.0, -62.0)
    b.extra.update({"accent": "#ffd27a", "twist": "overture", "twist_every": [38.0, 52.0],
                    "twist_for": 16.0, "twist_warn": 8.0, "round_seconds": 190.0,
                    "spot_area": _wrect(b, (XW + H, XE - H, Z0 + T, ZA - H)),
                    "spot_y": [0.0, F3 + 1.0],
                    "spot_floors": [STAGE, 4.5, 1.5, F2, F3],
                    "spot_from": _w(b, 0.0, F3 + 3.8, -12.0)})


def _snap(b: ArenaArea, x: float, y: float, z: float) -> Tuple[float, float, float]:
    cx, cz = clear_spot(b, x, y, z)
    return cx, y, cz


def build(b: ArenaArea) -> None:
    rng = random.Random(1899)
    hole = rect(X0, X1, Z0, ZP + H)
    ground(b, SNOW, soil="#4a4440", holes=[hole, rect(*VAULT_PIT)])
    s = Surfaces(b)
    s.reserve(rect(X0, X1, Z0, Z1))
    perimeter(b, 30.0, "#3a3640")
    skirt(b, HALF[0] + b.margin, HALF[1] + b.margin, "#c8ccd8")
    _paris(b, rng)
    walls = _walls()
    _shell(b, walls)
    _floors(b)
    _stairs(b)
    _paint(b, walls)
    _house(b)
    _stage(b)
    _cellar(b)
    _front(b)
    _upstairs(b)
    _backstage(b)
    _roof(b)
    _outside(b, s, rng)
    _dressing(b, s, rng)
    _ceilings(b)
    _rigs(b)
    _meta(b)
