"""Jetway Terminal -- a jet-age airport on a wet violet evening, home of
Marmalade Air ("Spread your wings").

The land falls away from the road to the runway, so the terminal stands
astride a bank fourteen high: you walk in off the forecourt under two great
white shells of concrete and out of the far side into the air, level with
the jumbo's nose (north, the runway, is -z; the road is to the south)::

    x -190      -110         -56           0           56         110      190
    z -160 ====== the blast fence ======= the runway beyond it ================
           | HANGAR ONE  |        the jumbo's tail          | the CARGO yard   |
           | (the old    |   wing  +--------+  wing         | (stacks, sheds,  |
           |  trimotor,  | ~~~~~~~~| JUMBO  |~~~~~~~~~     |  the emu's crate)|
    z  -78 |  a gantry)  |         | main deck 16, the lounge upstairs 27.2,    |
           +---- apron --+ gate 13 | the hold 6.4   |    +--- CONTROL TOWER ----|
           | plane-      | (stairs)|  nose  |  jetways +  | the fire bay, the    |
    z   -6 | spotters'   +---------+--------+-----------+==skybridge, the cab 56-|
           | hill, 22    |  THE GATE LOUNGE (14)        |  the service road     |
           | high        |  gates 13, 13 1/2, 14, 15    |                       |
    z   40 | (arrivals'  +-- DUTY FREE --+-SECURITY-+-- the staff side (the pen) |
           |  court, 0)  |               | (3 arches) |                         |
    z   68 +-------------+-- lockers ----+----------+-- CREW ACADEMY -+ long-   |
           | the palm    |  the quiet    CHECK-IN HALL  (pilots'      | stay    |
           | garden, 14  |  room; news   (the pit, the   lounge over) | car     |
           |             |  (food court  board, the                   | park, in|
           |             |   over)       globe)                       | terraces|
    z  118 +-------------+-------------------------------------------+         |
           |             the forecourt: the kerb, taxis, the canopy             |
    z  160 ====== the Fly-Inn Motel ============================================

Levels: 0 is the apron, and under the lounge the baggage hall, the reclaim
hall and the loading dock; 14 the forecourt and departures; 28 the food
court, the pilots' lounge, the bridge between them and the observation deck
on the lounge's roof; 56 the tower's cab.  Underneath, at -13, the neon
tunnel runs from reclaim to the hangar with moving walkways in it, and off
it lies the vault where lost luggage has been waiting since 1931.

Ways through: the hall's three arches; the lockers and duty free; the
academy and the crew corridor; four stairs between 0 and 14 (the hall's two,
the staff's, gate 13's), one from the lounge to the deck, two in the hall;
the jumbo has two jetways, airstairs, a belt loader into the hold, an escape
slide and both its wings to walk on; the tower a skybridge.

The twist is the security sweep (the rules' ``xray``): a tall green curtain
of X-rays crosses the whole place, through every wall in it, and shows up
any hider it passes that is not made of metal -- or behind lead: the rooms
listed in ``extra["lead"]``.
"""
from __future__ import annotations

import math
import random
from typing import List

from ..kit import ArenaArea, carve, flight, plate, rect, sign_decal, slab, wall, wall_sign
from . import airport_things as ap
from . import catalogue as cat
from . import furniture as fx
from .airport_kit import (ATRIUM, BAGGAGE, BALCONY_Z, BLACK2, C0, C1, CAB, CABC, CASES, CHROME, CHUTE, CREAM,
                          DARK, DOCK, GATES, GLASS, GOLD2, HALF, HALL, HANGAR, HOLD, HOLDC, HOLE_CHUTE, HOLE_DECK,
                          HOLE_STAFF, HUMP_Z, HUT, IW, IZN, IZS, JIN, JZ0, JZ1, L1, L2, LAMP, LEAD, MAIN,
                          MAINC, ORANGE, ORANGE_DARK, P, PINK, PIT, PIT_IN, RECLAIM, RED, SHELL_X, SHELL_Z,
                          SKYLIGHTS, STAIR_X, STEEL, T, TUN_DOWN, TUN_UP, TUNNEL, TURQ, TURQ_DARK, UC, UG,
                          UPPER, UPPERC, VAULT, VAULT_UP, VAULT_WAY, VIOLET, VIOLET_DARK, W, WALNUT,
                          WALNUT_DARK, WHITE, YELLOW, ZD, ZM, ZN, ZS, baffles, banister, bx, column, curtain,
                          curved, downlights, flap, flare, glass_rail, grow2, hung, lettering, poster, put,
                          Rect, shell_y, sign, stack, steps, unseen)
from .airport_jumbo import cabin, hold, jumbo, upper_deck
from .airport_grounds import (apron, beyond, cargo, carpark, edges, flanks, forecourt, garden, hangar,
                              hangar_things, terrain, tower, tower_things)
from .catalogue import B, C, R, place, stamp
from .grounds import Spots, flat, rig, room, wall_with
from .rooms import PAINT, covering, openings, paint, pen_door, tiled, trim, window

# ---------------------------------------------------------------- the evening
SKY = {"top": "#7a5cd0", "horizon": "#ffa27c", "sun": [-0.60, 0.42, 0.52], "clouds": 0.72,
       "tint": "#ffb48a"}
AMBIENT = "#ffeef6"
GROUND = "#5c5c74"
FOG = 900.0


# ================================================================ the shells
def _shells(b: ArenaArea) -> None:
    """The roof of the hall and its wings: two great shells of board-marked
    concrete with a slot of glass between them, flying out over the kerb.
    The plates follow the curve and are only drawn; behind each is a level
    one that is solid, so the rain stops and nobody climbs through."""
    for s in (-1, 1):
        for x0, x1 in zip(SHELL_X, SHELL_X[1:]):
            xa, xb = sorted((s * x0, s * x1))
            for z0, z1 in zip(SHELL_Z, SHELL_Z[1:]):
                curved(b, xa, xb, z0, z1, 1.2, WHITE)
            for z0, z1 in ((60.0, 80.0), (80.0, 108.0), (108.0, 136.0)):
                y = shell_y((xa + xb) / 2.0, (z0 + z1) / 2.0)
                unseen(b, rect(xa, xb, z0, z1), y - 0.5, y + 0.5)
            # the rims, front and back, an orange line under the front one
            curved(b, xa, xb, 135.6, 137.4, 2.6, WHITE, wide=1.8)
            curved(b, xa, xb, 58.6, 60.4, 2.2, WHITE, wide=1.8)
            curved(b, xa, xb, 136.2, 137.7, 0.5, ORANGE, drop=1.5, wide=1.5)
            curved(b, xa, xb, 134.6, 135.2, 0.3, LAMP, drop=0.9, wide=0.5, material="neon")
        # the wing tips and the lips of the skylight
        for z0, z1 in zip(SHELL_Z, SHELL_Z[1:]):
            xa, xb = sorted((s * 112.6, s * 114.4))
            zm = (z0 + z1) / 2.0
            sz = 13.0 * (zm - 94.0) / (42.0 * 42.0)
            y = (shell_y(xa, z0) + shell_y(xb, z1)) / 2.0
            b.box([s * 113.5, y, zm], [1.8, 2.6, (z1 - z0) * math.sqrt(1.0 + sz * sz) + 0.3], WHITE,
                  r=[-math.atan(sz), 0.0, 0.0], collide=False)
            b.box([s * 3.1, shell_y(3.0, zm) + 0.2, zm],
                  [0.9, 2.4, (z1 - z0) * math.sqrt(1.0 + sz * sz) + 0.3], WHITE, r=[-math.atan(sz), 0.0, 0.0],
                  collide=False)
    # the slot of glass along the crest, violet sky in it
    for z0, z1 in zip(SHELL_Z, SHELL_Z[1:]):
        zm = (z0 + z1) / 2.0
        sz = 13.0 * (zm - 94.0) / (42.0 * 42.0)
        y, rx = shell_y(0.0, zm), -math.atan(sz)
        b.box([0.0, y + 0.3, zm], [5.6, 0.3, (z1 - z0) * math.sqrt(1.0 + sz * sz)], "#c8d8ff", r=[rx, 0.0, 0.0],
              material="glass", alpha=0.35, collide=False)
        b.box([0.0, shell_y(0.0, z0) + 0.2, z0], [5.8, 0.9, 0.7], WHITE, collide=False,
              r=[-math.atan(13.0 * (z0 - 94.0) / 1764.0), 0.0, 0.0])
        unseen(b, rect(-3.0, 3.0, z0, z1), y - 0.4, y + 0.6)
    for z in (136.5, 59.5):
        b.box([0.0, shell_y(0.0, z) + 0.1, z], [7.4, 2.8, 2.2], ORANGE, collide=False)
    # what holds it up: two trumpets on the kerb, three in each arcade
    for s in (-1, 1):
        flare(b, s * 49.0, 129.0, L1, shell_y(49.0, 129.0) - 0.7, 3.0, 13.0, tiers=11, power=2.2)
        for z in (73.4, 91.0, 115.0):
            top = shell_y(49.0, z) - 0.7
            bx(b, s * 48.9 - 0.7, s * 48.9 + 0.7, L1, 33.0, z - 1.2, z + 1.2, WHITE)
            flare(b, s * 48.9, z, 33.0, top, 1.6, 9.0, tiers=6, power=1.8, depth=1.6)


# ================================================================ the hall
def _hall(b: ArenaArea) -> None:
    """The check-in hall: the pit under the board, desks either side, the
    arcades with their stairs, the bridge along the north side."""
    south = [-56.0 + 7.0 * i for i in range(17)]
    curtain(b, "x", ZS - 0.6, south, L1, lambda x: shell_y(x, ZS), rails=(24.6, 33.0, 41.5),
            doors=[(-14.0, -7.0), (7.0, 14.0), (-35.0, -28.0), (28.0, 35.0)])
    # the north side: a wall over the ways through to security, and glass over the bridge
    ways = [(-22.0, -10.0, L1, L1 + 10.0), (-5.0, 5.0, L1, L1 + 10.0), (10.0, 22.0, L1, L1 + 10.0),
            (-40.6, -35.4, L1 + 5.6, L1 + 11.6)]       # (the last is the belts' way through to the shops)
    openings(b, "x", ZM - T / 2.0, T, -HALL, HALL, L1, C1, WHITE, ways)       # (the deck's slab lies on it)
    for a, c, y0, y1 in ways[:3]:
        trim(b, "x", ZM - T / 2.0, T, a, c, L1, y1, ORANGE, width=0.7, proud=0.2)
    curtain(b, "x", ZM - T / 2.0, [-HALL + 7.0 * i for i in range(17)], L2, lambda x: shell_y(x, ZM), rails=(38.0,),
            doors=[(-21.0, -14.0), (14.0, 21.0), (-56.0, -49.0), (49.0, 56.0)])
    # the bridge and the balconies: one slab, an orange edge, glass along it
    s0, s1 = STAIR_X
    bx(b, -HALL, HALL, C1, L2, ZM, 76.0, WHITE)
    for s in (-1, 1):
        x0, x1 = sorted((s * s0, s * HALL))
        bx(b, x0, x1, C1, L2, 76.0, BALCONY_Z, WHITE)
        glass_rail(b, "z", s * (s0 + 0.2), 76.2, BALCONY_Z, L2)
        xa, xb = sorted((s * s1, s * HALL))
        glass_rail(b, "x", BALCONY_Z - 0.2, xa + (0.0 if s < 0 else 1.4), xb - (1.4 if s < 0 else 0.0), L2)
    glass_rail(b, "x", 75.8, -s0 + 0.1, s0 - 0.1, L2)
    for x0, x1, z0, z1 in ((-s0, s0, 76.0, 76.12), (-HALL, -s1, BALCONY_Z, BALCONY_Z + 0.12),
                           (s1, HALL, BALCONY_Z, BALCONY_Z + 0.12), (-s0, -s0 + 0.12, 76.12, BALCONY_Z),
                           (s0 - 0.12, s0, 76.12, BALCONY_Z)):
        bx(b, x0, x1, C1 - 0.1, L2 - 0.05, z0, z1, ORANGE, collide=False)
    tiled(b, rect(-HALL + 0.1, HALL - 0.1, ZM + 0.1, 75.4), L2, "#fbe3c8", "airport_carpet", 12.0)
    # the stairs: up to the balcony, and down through the floor under them
    for s in (-1, 1):
        lo, hi = sorted((s * s0, s * s1))
        steps(b, "z", 113.6, BALCONY_Z, lo, hi, L1, L2, "#e8e2ee", fill=L1, nose=YELLOW, sides=TURQ)
        steps(b, "z", 90.0, 70.0, lo, hi, L1, 0.0, "#e8e2ee", fill=0.0, solid_below=99.0, nose=YELLOW)
        for at in (lo + 0.15, hi - 0.15):
            banister(b, "z", 112.4, BALCONY_Z + 0.4, at, L1 + 0.6, L2, ORANGE)
        for at in (lo - 0.3, hi + 0.3):
            glass_rail(b, "z", at, ZM + 0.2, 89.4, L1)
        # the walls of the well: turquoise tiles, a white line, the way it goes
        for x, face in ((lo, 1), (hi, -1)):
            paint(b, "z", x, face, 70.0, 90.0, 0.0, 13.9, TURQ)
        paint(b, "x", 70.0, 1, lo + PAINT, hi - PAINT, 10.7, 13.9, TURQ)
        wall_sign(b, (lo + hi) / 2.0, 12.3, 70.4, 5.2, 1.5,
                  sign_decal("ARRIVALS" if s < 0 else "STAFF ONLY", ORANGE, "#ffffff", 3.4), "z+", ORANGE)
    _hall_floor(b)


def _hall_floor(b: ArenaArea) -> None:
    """The terrazzo, a border round the pit, the pit's sofas."""
    s0, s1 = STAIR_X
    wells = [rect(-s1 - 0.5, -s0 + 0.5, ZM, 90.0), rect(s0 - 0.5, s1 + 0.5, ZM, 90.0)]
    ring = rect(PIT[0] - 3.0, PIT[1] + 3.0, PIT[2] - 3.0, PIT[3] + 3.0)
    for piece in carve(rect(-HALL + 0.6, HALL - 0.6, ZM + 0.2, ZS - 1.2), wells + [ring]):
        tiled(b, piece, L1, "#f1ebe4", "airport_terrazzo", 17.0)
    for piece in carve(ring, [PIT]):
        tiled(b, piece, L1, ORANGE, "airport_boomerang", 9.0)
    for piece in carve(PIT, [PIT_IN]):
        tiled(b, piece, L1 - 1.2, "#8a5434", "planks", 9.0)
    tiled(b, PIT_IN, L1 - 2.4, "#f0803a", "airport_carpet", 9.5)
    y = L1 - 2.4
    x0, x1, z0, z1 = PIT_IN
    # sofas built in round the pit (their backs are the step above), gaps for the steps
    for z, q in ((z0 + 1.4, 0), (z1 - 1.4, 2)):
        for x in (-9.6, 9.6):
            stamp(b, pit_sofa(8.6, TURQ if x < 0 else PINK), x, z, y, q)
    for x, q in ((x0 + 1.4, 1), (x1 - 1.4, 3)):
        stamp(b, pit_sofa(8.4, YELLOW if x < 0 else VIOLET), x, 95.0, y, q)
    # one step down out of the hall and into the pit, on every side
    for z, d in ((PIT[2], 1), (PIT[3], -1)):
        bx(b, -4.0, 4.0, y, y + 0.6, *sorted((z0 if d > 0 else z1, (z0 if d > 0 else z1) + d * 1.2)), "#a86a40")


def pit_sofa(w: float, colour: str) -> List[cat.Part]:
    """A low sofa with its back to -z, all cushions."""
    n = max(2, int(round(w / 2.9)))
    out = [B(0.0, 0.0, 0.0, w, 0.7, 2.6, WALNUT_DARK)]
    for i in range(n):
        x = -w / 2.0 + (i + 0.5) * w / n
        out.append(R(x, 0.7, 0.25, w / n - 0.1, 0.8, 2.1, colour))
        out.append(R(x, 0.9, -1.0, w / n - 0.1, 2.0, 0.7, colour))
    return out


# ================================================================ the terminal block
# doorways on the departures floor, by the wall they are in: (from, to, foot, head)
D_ZD = [(-98.0, -88.0, L1, 23.6), (-58.0, -48.0, L1, 23.6), (-20.0, -8.0, L1, 24.0), (-5.0, 5.0, L1, 24.0),
        (8.0, 20.0, L1, 24.0), (39.0, 45.0, L1, 23.4), (54.0, 62.0, L1, 23.4), (88.0, 96.0, L1, 23.4)]
D_XW = [(43.0, 52.0, L1, 23.6)]                       # security to duty free
D_XE = [(43.0, 50.0, L1, 23.4), (58.0, 64.0, L1, 23.4)]   # to the confiscated room, to the operators' booth
D_ZMW = [(-74.0, -66.0, L1, 23.6)]                    # lockers to duty free
D_ZME = [(62.0, 70.0, L1, 23.6)]                      # the academy to the crew corridor


def _block(b: ArenaArea) -> None:
    """Security, the shops and the gate lounge on one floor, the baggage
    halls on the one below: the outer walls, the floors, the partitions."""
    # west and east
    west = [(-2.0, 11.0, -1.0, 10.6), (49.0, 62.0, -1.0, 10.6), (0.0, 9.0, 16.4, 25.0), (11.0, 20.0, 16.4, 25.0),
            (22.0, 31.0, 16.4, 25.0), (44.0, 52.0, 17.0, 24.0), (55.0, 63.0, 17.0, 24.0)]
    east = [(18.0, 34.0, -1.0, 11.0), (-2.4, 6.4, L1, 23.6), (12.0, 20.0, 16.4, 25.0), (22.0, 30.0, 16.4, 25.0),
            (32.0, 38.0, 16.4, 25.0), (43.0, 50.0, 17.0, 24.0)]
    for x, holes, out in ((-W + T / 2.0, west, -1), (W - T / 2.0, east, 1)):
        openings(b, "z", x, T, ZN, ZM, 0.0, C1, WHITE, holes)
        for a, c, y0, y1 in holes:
            if y0 > L1:
                bx(b, x - 0.12, x + 0.12, y0, y1, a, c, GLASS, material="glass", alpha=0.32)
                window(b, "z", x, T, a, c, y0, y1, ORANGE, out=out)
    # north, downstairs: the ways in off the apron
    roll = [(-104.0, -92.0), (-88.0, -76.0), (-72.0, -60.0), (-56.0, -44.0),
            (-22.0, -8.0), (6.0, 20.0), (34.0, 48.0), (62.0, 76.0), (86.0, 100.0)]
    openings(b, "x", ZN + T / 2.0, T, -IW, IW, 0.0, L1, "#d2ccd8", [(a, c, -1.0, 10.6) for a, c in roll])
    for i, (a, c) in enumerate(roll):
        # a rolled-up shutter in a yellow frame over each, its number
        bx(b, a - 0.8, c + 0.8, 10.6, 12.4, ZN - 0.9, ZN, YELLOW)
        for x in (a - 0.5, c + 0.5):
            bx(b, x - 0.45, x + 0.45, 0.0, 10.6, ZN - 0.5, ZN, YELLOW, decal="hazard")
        wall_sign(b, (a + c) / 2.0, 11.5, ZN - 1.1, 2.6, 1.5, flap(str(i + 1)), "z-", DARK)
    openings(b, "x", ZM - T / 2.0, T, -IW, IW, 0.0, L1, "#d2ccd8",
             [(-STAIR_X[1], -STAIR_X[0], -1.0, 10.6), (STAIR_X[0], STAIR_X[1], -1.0, 10.6)])
    # the wings' share of the wall between them and the shops
    openings(b, "x", ZM - T / 2.0, T, -IW, -HALL, L1, C1, WHITE, D_ZMW)
    openings(b, "x", ZM - T / 2.0, T, HALL, IW, L1, C1, WHITE, D_ZME)
    # north, upstairs: glass from the floor to the ceiling, one great pane before the nose
    left = [-IW, -101.0, -94.0, -87.0, -80.0, -72.0, HUT[0]]
    near = [HUT[1], -38.0, -30.0]
    right = [30.0, 38.0, 46.0, 54.0, 62.0, 70.0, 78.0, 86.0, 94.0, 101.5, IW]
    for cuts in (left, near, right):
        curtain(b, "x", ZN + T / 2.0, cuts, L1, C1 + 0.8, rails=(23.0,), doors=[(a, c) for a, c in GATES])
    _atrium(b)
    # the floors: departures, and the roof over it
    plate(b, carve(rect(-IW, IW, IZN, 66.8), [HOLE_CHUTE, HOLE_STAFF]), L1, L1 - C0, "#e9e4ee")
    plate(b, carve(rect(-W, W, ZN, ZM), list(SKYLIGHTS) + [HOLE_DECK, ATRIUM]), L2, L2 - C1, "#ece7f0", studs=True)
    # the white band along the front, an orange line in it, the name
    for x0, x1, name in ((-W, ATRIUM[0], ("JET", "WAY")), (ATRIUM[1], W, ("TER", "MIN", "AL"))):
        bx(b, x0, x1, C1 - 0.6, L2 + 4.0, ZN - 0.7, ZN, WHITE)
        bx(b, x0, x1, C1 - 0.2, C1 + 0.5, ZN - 0.84, ZN - 0.7, ORANGE)
        bx(b, x0, x1, C1 + 0.7, C1 + 1.0, ZN - 0.84, ZN - 0.7, TURQ)
        lettering(b, (x0 + x1) / 2.0 + (12.0 if x0 < 0 else -6.0), L2 + 2.0, ZN - 0.7, name, 3.2, WHITE, ORANGE_DARK, "z-")
    bx(b, -W, W, 12.6, L1 - 0.1, ZN - 0.7, ZN, WHITE)
    # ---- the partitions upstairs
    openings(b, "x", ZD, P, -IW, IW, L1, C1, WHITE, D_ZD)
    openings(b, "z", -26.0, P, ZD + P / 2.0, 66.8, L1, C1, WHITE, D_XW)
    openings(b, "z", 26.0, P, ZD + P / 2.0, 66.8, L1, C1, WHITE, D_XE)
    openings(b, "z", 38.0, P, ZD + P / 2.0, 66.8, L1, C1, WHITE, [(60.6, 66.4, L1, 23.0)])
    openings(b, "x", 52.0, P, 26.3, 37.7, L1, C1, LEAD)
    openings(b, "z", 46.0, P, ZD + P / 2.0, 60.3, L1, C1, WHITE)
    openings(b, "x", 60.0, P, 46.3, IW, L1, C1, WHITE, [(102.0, 108.2, L1, 23.0)])
    openings(b, "z", 70.0, P, ZD + P / 2.0, 59.7, L1, C1, WHITE)
    openings(b, "x", 53.1, P, 70.3, IW, L1, C1, WHITE)
    for (a, c, y0, y1), colour in zip(D_ZD, (TURQ, TURQ, ORANGE, ORANGE, ORANGE, STEEL, YELLOW, "#d8b040")):
        trim(b, "x", ZD, P, a, c, y0, y1, colour, width=0.6)
    for x, doors, colour in ((-26.0, D_XW, TURQ), (26.0, D_XE, STEEL)):
        for a, c, y0, y1 in doors:
            trim(b, "z", x, P, a, c, y0, y1, colour, width=0.6)
    trim(b, "z", 38.0, P, 60.6, 66.4, L1, 23.0, STEEL, width=0.4)
    trim(b, "x", 60.0, P, 102.0, 108.2, L1, 23.0, STEEL, width=0.4)
    for doors in (D_ZMW, D_ZME):
        for a, c, y0, y1 in doors:
            trim(b, "x", ZM - T / 2.0, T, a, c, y0, y1, ORANGE, width=0.6)
    pen_door(b, "x", ZD, 54.0, 62.0, L1, 23.4, P, "#d8a030")
    # ---- and downstairs
    openings(b, "z", -34.0, P, IZN, 66.8, 0.0, C0, "#d2ccd8", [(-0.2, 7.2, -1.0, 10.0), (40.0, 49.0, -1.0, 10.0)])
    openings(b, "x", 14.0, P, -IW, -34.3, 0.0, C0, "#d2ccd8", [(-62.0, -52.0, -1.0, 10.0)])
    trim(b, "z", -34.0, P, 40.0, 49.0, 0.0, 10.0, YELLOW, width=0.6)
    trim(b, "x", 14.0, P, -62.0, -52.0, 0.0, 10.0, YELLOW, width=0.6)
    trim(b, "z", -W + T / 2.0, T, 49.0, 62.0, 0.0, 10.6, ORANGE, width=0.8)


def visor(z: float) -> float:
    """The atrium's roof, lifting toward the jumbo like the peak of a cap."""
    return 36.8 + 7.4 * (max(0.0, 21.0 - z) / 33.0) ** 1.4


def _atrium(b: ArenaArea) -> None:
    """The middle of the lounge goes up through the deck: a window forty high
    with the jumbo's whole face in it, a peaked roof over that."""
    x0, x1, z0, z1 = ATRIUM
    curtain(b, "x", ZN + T / 2.0, [x0, -21.0, -11.0, 11.0, 21.0, x1], L1, visor(ZN) + 0.4, rails=(23.0,))
    curtain(b, "x", z1 - 0.5, [x0 + 6.0 * i for i in range(11)], L2, visor(z1) + 0.6)
    for x in (x0 + 0.5, x1 - 0.5):
        curtain(b, "z", x, [z0 + T, 0.0, 6.5, 13.0, z1 - 1.0], L2, lambda z: visor(z) + 0.8, beam=0.0)
    # the edge of the deck, seen from below
    for s in (-1, 1):
        bx(b, *sorted((s * 29.94, s * 29.8)), C1 - 0.12, L2 - 0.1, IZN, z1 - 0.06, ORANGE, collide=False)
    bx(b, x0 + 0.2, x1 - 0.2, C1 - 0.12, L2 - 0.1, z1 - 0.2, z1 - 0.06, ORANGE, collide=False)
    zs = [z0 - 5.0, z0, 0.0, 6.0, 12.0, 18.0, z1 + 3.0]
    for za, zb in zip(zs, zs[1:]):
        ya, yb = visor(za), visor(zb)
        ang = math.atan2(yb - ya, zb - za)
        length = math.hypot(zb - za, yb - ya) + 0.2
        b.box([0.0, (ya + yb) / 2.0 + 0.5, (za + zb) / 2.0], [x1 - x0 + 7.0, 1.0, length], WHITE, r=[-ang, 0.0, 0.0],
              collide=False)
        for s in (-1, 1):
            b.box([s * 33.6, (ya + yb) / 2.0 + 0.4, (za + zb) / 2.0], [0.8, 2.0, length], ORANGE, r=[-ang, 0.0, 0.0],
                  collide=False)
        unseen(b, rect(x0 - 3.0, x1 + 3.0, za, zb), (ya + yb) / 2.0, (ya + yb) / 2.0 + 1.0)
    b.box([0.0, visor(zs[0]) + 0.4, zs[0] - 0.2], [x1 - x0 + 8.0, 2.2, 1.2], ORANGE, collide=False)


def _wings(b: ArenaArea) -> None:
    """Either side of the hall: two rooms to a floor or more, under the
    shells' wings."""
    for s in (-1, 1):
        x0, x1 = sorted((s * HALL, s * IW))
        # the mezzanine's floor, its orange edge over the arcade
        bx(b, x0, x1, C1, L2, ZM, IZS, WHITE)
        # the arcade's wall and what opens on it
        doors = [(72.0, 82.0, L1, 23.6), (100.0, 111.0, L1, 23.6)]
        openings(b, "z", s * 56.3, P, ZM, IZS, L1, C1, WHITE, doors)
        for a, c, y0, y1 in doors:
            trim(b, "z", s * 56.3, P, a, c, y0, y1, ORANGE if s < 0 else VIOLET, width=0.7)
        # the front, solid downstairs with porthole windows, glass upstairs
        front = [(s * 100.0, 5.0), (s * 88.0, 5.0), (s * 76.0, 5.0), (s * 64.0, 5.0)]
        holes = [(x - w / 2.0, x + w / 2.0, 17.4, 24.4) for x, w in front]
        openings(b, "x", ZS - T / 2.0, T, x0, x1, L1, L2, WHITE, holes)
        for a, c, y0, y1 in holes:
            bx(b, a, c, y0, y1, ZS - T / 2.0 - 0.12, ZS - T / 2.0 + 0.12, GLASS, material="glass", alpha=0.32)
            window(b, "x", ZS - T / 2.0, T, a, c, y0, y1, ORANGE if s < 0 else VIOLET, out=1)
        cuts = [x0 + (x1 - x0) * i / 6.0 for i in range(7)]
        curtain(b, "x", ZS - T / 2.0, cuts, L2, lambda x: shell_y(x, ZS), rails=(36.0,))
        curtain(b, "x", ZM - T / 2.0, cuts, L2, lambda x: shell_y(x, ZM), rails=(38.0,),
                doors=[(cuts[2], cuts[3])] if s < 0 else [(cuts[3], cuts[4])])
        # the gable: windows downstairs, glass between white fins above
        side = [(72.0, 77.0, 18.0, 24.0), (88.0, 93.0, 17.0, 25.4), (96.5, 101.5, 17.0, 25.4),
                (105.0, 110.0, 17.0, 25.4)] if s < 0 else \
            [(72.0, 80.0, 17.4, 24.4), (84.0, 92.0, 17.4, 24.4), (96.0, 104.0, 17.4, 24.4)]
        openings(b, "z", s * (W - T / 2.0), T, ZM, ZS, L1, L2, WHITE, side)
        for i, (a, c, y0, y1) in enumerate(side):
            x = s * (W - T / 2.0)
            if s < 0 and i:
                flat(b, x - 0.12, (y0 + y1) / 2.0, (a + c) / 2.0, c - a, y1 - y0, "#ffffff",
                     "airport_glass%d" % i, "x+", 0.24)
            else:
                bx(b, x - 0.12, x + 0.12, y0, y1, a, c, GLASS, material="glass", alpha=0.32)
            window(b, "z", x, T, a, c, y0, y1, ORANGE if s < 0 else VIOLET, out=s)
        curtain(b, "z", s * (W - T / 2.0), [ZM + T] + [ZM + 10.0 * i for i in range(1, 5)] + [IZS], L2,
                lambda z, s=s: shell_y(s * W, z), rails=(38.0,))
        for z in (ZM + T / 2.0, ZS - T / 2.0):
            bx(b, *sorted((s * IW, s * W)), L2, shell_y(W, z) - 1.0, z - T / 2.0, z + T / 2.0, WHITE)
        glass_rail(b, "z", s * 56.25, BALCONY_Z + 0.2, IZS - 0.1, L2, cap=ORANGE if s < 0 else VIOLET)
    # the west's rooms, the east's one big one
    openings(b, "z", -82.0, P, ZM, IZS, L1, C1, WHITE, [(72.0, 79.0, L1, 23.4), (85.6, 92.6, L1, 23.4)])
    openings(b, "x", 94.0, P, -81.7, -56.6, L1, C1, WHITE)
    openings(b, "x", 84.0, P, -IW, -82.3, L1, C1, WHITE)
    trim(b, "z", -82.0, P, 72.0, 79.0, L1, 23.4, TURQ, width=0.5)
    trim(b, "z", -82.0, P, 85.6, 92.6, L1, 23.4, VIOLET, width=0.5)


# ================================================================ underneath
SPECTRUM = ["#5a3ae0", "#8a3ae0", "#c83ad0", "#f03a9a", "#ff5a5a", "#ff8a3a", "#ffc23a", "#c8e03a", "#4ad86a",
            "#2ad0b0", "#2aa8f0", "#4a6af0"]


def _tunnel(b: ArenaArea) -> None:
    """The neon tunnel: from reclaim down under the apron and up in the
    hangar, a moving walkway along either wall, glass blocks lit from
    behind in every colour there is (the tubes overhead are a rig,
    airport_neon)."""
    x0, x1, z0, z1 = TUNNEL
    dark = "#241c48"
    slab(b, TUNNEL, UG, 1.0, "#4a4468")
    door = (VAULT_WAY[2], VAULT_WAY[3])
    for za, zb, top in ((z0, TUN_UP[3], 0.0), (TUN_UP[3], TUN_DOWN[2], UC), (TUN_DOWN[2], z1, 0.0)):
        bx(b, x0, x0 + 1.0, UG, top, za, zb, dark)
        if zb == TUN_DOWN[2]:
            wall(b, "z", x1 - 0.5, 1.0, za, zb, UG, top, dark, gaps=[(door[0], door[1], UG + 10.0)])
        else:
            bx(b, x1 - 1.0, x1, UG, top, za, zb, dark)
    bx(b, x0 + 1.0, x1 - 1.0, UG, 0.0, z0, z0 + 1.0, dark)
    bx(b, x0 + 1.0, x1 - 1.0, UG, 0.0, z1 - 1.0, z1, dark)
    flight(b, "z", TUN_DOWN[2], z1, x0 + 1.0, x1 - 1.0, UG, 0.0, "#b8b0cc", fill=UG - 1.0, lights="#ff8ad8")
    flight(b, "z", TUN_UP[3], z0, x0 + 1.0, x1 - 1.0, UG, 0.0, "#b8b0cc", fill=UG - 1.0, lights="#8ae8ff")
    mid = (x0 + x1) / 2.0
    for near, far, ends in ((TUN_DOWN[2] + 0.6, z1 - 0.8, 1), (TUN_UP[3] - 0.6, z0 + 0.8, -1)):
        banister(b, "z", near, far, mid, UG + 0.6, 0.0, PINK if ends > 0 else TURQ, t=0.5)
    # the glass blocks, a colour every eight units, running through the spectrum
    n = 12
    a0, a1 = TUN_UP[3] + 1.0, TUN_DOWN[2] - 1.0
    for i in range(n):
        za, zb = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        c = SPECTRUM[i % len(SPECTRUM)]
        for x, facing in ((x0 + 1.0, "x+"), (x1 - 1.0, "x-")):
            zm = (za + zb) / 2.0
            if facing == "x-" and za < door[1] + 1.0 and zb > door[0] - 1.0:
                continue
            flat(b, x, UG + 5.3, zm, zb - za - 0.5, 7.6, c, "airport_blocks", facing, 0.2)
            flat(b, x, UG + 0.5, zm, zb - za - 0.5, 1.0, DARK, "", facing, 0.34)
            flat(b, x, UG + 9.7, zm, zb - za - 0.5, 0.5, c, "", facing, 0.5, collide=False)
    # the walkways: a belt, a glass side with a rail along it
    for za, zb in ((a0 + 3.0, door[0] - 3.0), (door[1] + 3.0, a1 - 3.0)):
        for xa, xb, rx in ((x0 + 1.0, x0 + 6.8, x0 + 7.0), (x1 - 6.8, x1 - 1.0, x1 - 7.0)):
            covering(b, rect(xa + 0.3, xb, za, zb), UG, "#1c1c26")
            for z in (za, zb):
                bx(b, xa + 0.3, xb, UG, UG + 0.12, z - 0.6, z + 0.6, YELLOW, decal="hazard", collide=False)
            glass_rail(b, "z", rx, za - 1.0, zb + 1.0, UG, cap="#1c1c26", h=3.0)
    for piece in carve(rect(x0 + 7.4, x1 - 7.4, a0, a1), []):
        tiled(b, piece, UG, "#6a5ab0", "airport_boomerang", 8.0)
    # over the two stairwells: a glass balustrade, the name of the line
    for z, out, zs, ze in ((TUN_DOWN[2], -1, TUN_DOWN[2], z1), (TUN_UP[3], 1, z0, TUN_UP[3])):
        glass_rail(b, "x", z + out * 0.3, x0, x1, 0.0, cap=PINK if out < 0 else TURQ)
        for x in (x0 - 0.3, x1 + 0.3):
            glass_rail(b, "z", x, zs + (0.0 if out < 0 else 0.3), ze - (0.3 if out < 0 else 0.0), 0.0,
                       cap=PINK if out < 0 else TURQ)


def _vault(b: ArenaArea) -> None:
    """Where lost luggage goes: walls of cases six high with ways between
    them, a clerk's cage light over each crossing, the stair up to the
    baggage hall."""
    x0, x1, z0, z1 = VAULT
    brick = "#9a5a4a"
    for r in (VAULT, VAULT_WAY):
        slab(b, r, UG, 1.0, "#6a5a6a")
    # the way in from the tunnel
    for z in (VAULT_WAY[2] + 0.4, VAULT_WAY[3] - 0.4):
        bx(b, VAULT_WAY[0], VAULT_WAY[1], UG, UC, z - 0.4, z + 0.4, brick)
    wall(b, "z", x0 + 0.5, 1.0, z0, z1, UG, UC, brick, gaps=[(VAULT_WAY[2] + 0.8, VAULT_WAY[3] - 0.8, UG + 10.0)],
         decal="bricks")
    wall(b, "z", x1 - 0.5, 1.0, z0, z1, UG, UC, brick, gaps=[(VAULT_UP[2] + 0.1, VAULT_UP[3] - 0.1, UC)], decal="bricks")
    for z in (z0 + 0.5, z1 - 0.5):
        bx(b, x0 + 1.0, x1 - 1.0, UG, UC, z - 0.5, z + 0.5, brick, decal="bricks")
    tiled(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), UG, "#c8a878", "planks", 10.0)
    # the stair up, its shaft lined
    ux0, ux1, uz0, uz1 = VAULT_UP
    slab(b, rect(ux0, ux1, uz0 - 0.6, uz1 + 0.6), UG, 1.0, "#6a5a6a")
    for za, zb in ((uz0 - 0.6, uz0 + 0.06), (uz1 - 0.06, uz1 + 0.6)):
        bx(b, ux0, ux1 + 0.6, UG, -0.7, za, zb, brick, decal="bricks")
    bx(b, ux1 - 0.06, ux1 + 0.6, UG, -0.7, uz0 + 0.06, uz1 - 0.06, brick)
    flight(b, "x", ux0, ux1, uz0 + 0.06, uz1 - 0.06, UG, 0.0, "#a8a0b8", fill=UG, lights=YELLOW)
    for z in (uz0 - 0.3, uz1 + 0.3):
        glass_rail(b, "x", z, ux0 + 0.1, ux1 - 1.0, 0.0, cap=YELLOW)
    glass_rail(b, "z", ux0 - 0.3, uz0 - 0.6, uz1 + 0.6, 0.0, cap=YELLOW)
    # the stacks: a maze of them
    for r, seed in ((rect(-76.0, -70.6, -33.0, -27.4), 1), (rect(-76.0, -70.6, -10.4, 1.0), 2),
                    (rect(-64.4, -59.0, -27.0, -12.0), 3), (rect(-64.4, -59.0, -5.6, 7.0), 4),
                    (rect(-52.8, -47.4, -33.0, -20.6), 5), (rect(-52.8, -47.4, -14.4, -4.0), 6),
                    (rect(-59.0, -52.8, -14.4, -9.4), 7)):
        stack(b, r, UG, 6.6, seed)
    for x, z in ((-67.4, -18.0), (-56.0, -24.0), (-56.0, 2.0), (-45.4, -17.0), (-79.0, -2.0), (-79.0, -29.0)):
        b.cyl([x, UC - 0.9, z], [0.14, 1.8, 0.14], DARK, collide=False)
        b.cone([x, UC - 1.9, z], [2.6, 1.0, 2.6], TURQ_DARK, collide=False, material="metal")
        b.sphere([x, UC - 2.3, z], [1.0, 0.8, 1.0], LAMP, collide=False, material="neon")


def _below(b: ArenaArea) -> None:
    """What people have left in the tunnel and the vault: a clerk's desk by
    the stairs, and everything since 1931."""
    stamp(b, fx.table(6.0, 2.6, top=WALNUT, legs=WALNUT_DARK), -46.0, 4.6, UG, 1)
    sign(b, VAULT[1] - 1.0, -4.0, -4.6, "x-", "LOST SINCE 1931", 7.0, 1.4, YELLOW, DARK)
    sign(b, VAULT_WAY[0] - 0.02, -2.2, -19.0, "x-", "LOST LUGGAGE. LOST.", 7.6, 1.1, YELLOW, DARK)
    put(b, UG, [
        ("typewriter", -46.0, 3.4, 3, fx.TABLE_TOP), ("lantern", -46.0, 6.2, 3, fx.TABLE_TOP), ("bar_stool", -48.6, 4.8),
        # the lanes, west to east
        ("trunk", -79.2, -31.4, 0), ("suitcase", -79.6, -8.0, 1), ("gramophone", -79.4, 5.4, 1), ("golf_bag", -74.0, -25.2), ("birdcage", -73.0, 3.4),
        ("cello", -67.4, -31.8, 0), ("treasure_chest", -67.6, 5.6, 2), ("hatbox", -65.6, -9.0), ("flight_case", -61.8, -30.8, 0), ("diving_helmet", -57.0, -28.0),
        ("mail_sack", -57.4, -18.0), ("case", -54.0, -18.6, 1), ("rocking_horse", -56.6, 4.6, 0), ("emu_crate", -45.4, -30.6, 3), ("vanity", -45.0, -18.4, 3),
        ("surfboard", -44.0, -9.6, 3), ("locker", -61.8, -9.6, 0),
        # the tunnel: the bay by the way in here, and both ends of it
        ("vending", -106.0, -21.6, 1), ("seat", -106.0, -18.4, 1), ("wheelie_bin", -106.0, -15.0, 1), ("palm", -106.0, -12.8), ("payphone", -106.2, -25.0, 1),
        ("bag_trolley", -88.4, 18.0, 0), ("case", -105.6, 18.4, 0), ("mail_sack", -105.8, -78.2), ("chock", -88.6, -78.2), ("flight_case", -88.6, -12.0, 3),
    ])


# ================================================================ gate 13 1/2
def _half_gate(b: ArenaArea) -> None:
    """Between gates 13 and 14 the lounge's glass gives way to a stretch of
    old brick with half a luggage trolley sticking out of it.  Walk round
    the end of that wall and there is another behind it, and a door, and a
    crooked little waiting room on stilts that is not on any plan."""
    x0, x1, z0, z1 = HUT
    brick = "#b0584a"
    # the wall that is really the wall, with the door in it; the one in front that hides it
    openings(b, "x", ZN + T / 2.0, T, x0, x1, L1, C1, brick, [(x0 + 1.4, x0 + 7.6, L1, L1 + 8.6)], decal="bricks")
    bx(b, x0, -51.6, L1, C1, -0.4, 1.0, brick, decal="bricks")
    bx(b, x0, x0 + 1.0, L1, C1, IZN, -0.4, brick)
    bx(b, x1 - 1.0, x1, L1, C1, IZN, -2.0, brick)
    # the hut: a plank floor on stilts, half-timbered, its roof askew
    slab(b, HUT, L1, 0.8, WALNUT)
    timber = "#4a2e20"
    for x in (x0 + 0.8, x1 - 0.8):
        for z in (z0 + 0.8, (z0 + z1) / 2.0, z1 - 1.8):
            b.box([x, 6.6, z], [1.2, 13.2, 1.2], timber)
    for z in (z0 + 0.8, z1 - 1.8):
        b.box([(x0 + x1) / 2.0, 6.0, z], [17.6, 0.7, 0.6], timber, r=[0.0, 0.0, 0.72], collide=False)
    top = L1 + 10.0
    wall_with(b, "z", x0 + 0.4, 0.8, z0, ZN, L1, top, "#e8d8b0", (), [(-19.0, -13.0, L1 + 2.6, L1 + 7.0)],
              frame=timber, out=-1, glass_colour="#ffd890")
    wall_with(b, "z", x1 - 0.4, 0.8, z0, ZN, L1, top, "#e8d8b0", (), [(-20.0, -15.0, L1 + 2.6, L1 + 7.0)],
              frame=timber, out=1, glass_colour="#ffd890")
    wall_with(b, "x", z0 + 0.4, 0.8, x0 + 0.8, x1 - 0.8, L1, top, "#e8d8b0", [(-58.0, -51.6, L1, L1 + 8.6)], (),
              frame=timber, out=-1)
    for z in (z0 + 0.8, -10.0):
        for x, s in ((x0, -1), (x1, 1)):
            bx(b, *sorted((x, x + s * 0.12)), L1, top, z - 0.4, z + 0.4, timber, collide=False)
    slab(b, rect(x0 - 1.4, x1 + 1.4, z0 - 1.4, ZN - 0.7), top + 0.7, 0.7, timber)
    for i in range(4):
        slab(b, rect(x0 - 0.8 + i * 1.7, x1 + 0.8 - i * 1.7, z0 - 0.8 + i * 0.3, ZN - 0.9), top + 0.7 + 1.5 * (i + 1),
             1.5, VIOLET if i % 2 else VIOLET_DARK)
    b.box([x1 - 3.6, top + 6.8, -13.0], [2.2, 7.4, 2.2], "#8a4a3a", decal="bricks", r=[0.0, 0.0, 0.09], collide=False)
    # half a luggage trolley, going in through the bricks with everything still on it
    for dx in (-1.05, 1.05):
        bx(b, -56.4 + dx - 0.07, -56.4 + dx + 0.07, L1 + 0.5, L1 + 0.9, 1.0, 2.7, CHROME, material="metal")
        bx(b, -56.4 + dx - 0.08, -56.4 + dx + 0.08, L1 + 0.9, L1 + 3.6, 2.5, 2.66, CHROME, material="metal")
    bx(b, -57.4, -55.4, L1 + 0.5, L1 + 0.66, 1.0, 2.6, CHROME, material="metal")
    bx(b, -57.6, -55.2, L1 + 3.5, L1 + 3.7, 2.44, 2.72, ORANGE)
    bx(b, -57.2, -55.9, L1 + 0.66, L1 + 2.4, 1.0, 2.2, WALNUT, decal="airport_case")
    bx(b, -56.9, -55.6, L1 + 2.4, L1 + 3.3, 1.0, 1.9, VIOLET)
    bx(b, -57.3, -55.5, L1, L1 + 0.5, 1.3, 1.9, BLACK2)
    flat(b, -53.4, L1 + 5.6, 1.0, 2.3, 1.0, GOLD2, sign_decal("13 1/2", GOLD2, BLACK2, 2.3), "z+", 0.1, collide=False)
    # inside: a sky for a ceiling, a lamp, the destination, a clock with an hour to spare
    bx(b, x0 + 0.8, x1 - 0.8, top - 0.24, top, z0 + 0.8, ZN, "#241a58", collide=False)
    for i in range(11):
        sx, sz = x0 + 1.8 + (i * 5.3) % 12.4, z0 + 2.2 + (i * 7.7) % 16.6
        bx(b, sx - 0.16, sx + 0.16, top - 0.34, top - 0.24, sz - 0.16, sz + 0.16, "#fff6c8", material="neon", collide=False)
    b.cyl([-54.0, top - 1.1, -15.6], [0.1, 1.8, 0.1], GOLD2, collide=False)
    b.cone([-54.0, top - 2.3, -15.6], [2.2, 0.9, 2.2], VIOLET, collide=False)
    b.sphere([-54.0, top - 2.7, -15.6], [0.9, 0.7, 0.9], LAMP, material="neon", collide=False)
    flat(b, -54.8, top - 0.9, z0 + 0.8, 7.0, 1.0, VIOLET_DARK, sign_decal("NOWHERE IN PARTICULAR", VIOLET_DARK, YELLOW, 7.0), "z+", 0.1, collide=False)
    b.cyl([x1 - 0.96, L1 + 6.2, -9.4], [3.0, 0.3, 3.0], WALNUT, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([x1 - 1.1, L1 + 6.2, -9.4], [2.6, 0.2, 2.6], CREAM, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for i in range(13):
        a = i * math.tau / 13.0
        bx(b, x1 - 1.26, x1 - 1.2, L1 + 6.2 + math.cos(a) * 1.06 - 0.09, L1 + 6.2 + math.cos(a) * 1.06 + 0.09,
           -9.4 + math.sin(a) * 1.06 - 0.09, -9.4 + math.sin(a) * 1.06 + 0.09, BLACK2, collide=False)
    b.box([x1 - 1.28, L1 + 6.5, -9.1], [0.06, 0.9, 0.12], RED, r=[0.7, 0.0, 0.0], collide=False)
    b.box([x1 - 1.28, L1 + 5.9, -9.5], [0.06, 0.7, 0.14], BLACK2, r=[0.2, 0.0, 0.0], collide=False)
    slab(b, rect(-57.6, -50.4, -19.0, -11.6), L1 + 0.1, 0.1, "#8a3a5a", collide=False)
    put(b, L1, [("armchair", -58.6, -16.0, 1), ("armchair", -49.4, -16.4, 3), ("school_trunk", -49.4, -22.6, 0), ("owl_cage", -48.8, -12.4, 3), ("broomstick", -60.2, -23.4),
                ("cauldron", -59.4, -10.4), ("crystal_ball", -54.0, -15.4), ("cabin", -59.6, -20.4, 1)])
    # the way out: a rickety flight down to the apron
    steps(b, "z", z0 - 22.0, z0, -58.0, -51.6, 0.0, L1, "#8a6238", solid_below=2.2, thick=0.9, sides=timber)
    for x in (-57.8, -51.8):
        banister(b, "z", z0 - 21.0, z0 - 0.6, x, 0.6, L1, timber, t=0.16)
    for z in (z0 - 7.0, z0 - 14.0):
        h = L1 * (z - (z0 - 22.0)) / 22.0 - 1.4
        for x in (-57.6, -52.0):
            b.box([x, h / 2.0, z], [0.6, h, 0.6], timber)


# ================================================================ the hall's things
def _hall_things(b: ArenaArea) -> None:
    y = L1
    names = {-1: ["MARMALADE AIR", "BAGS ONLY", "LATE BAGS", "VERY LATE BAGS"],
             1: ["NOT THIS ONE", "PETS + CELLOS", "NOT THIS ONE", "OUT OF OFFICE"]}
    for s in (-1, 1):
        q = 1 if s < 0 else 3
        for i, name in enumerate(names[s]):
            z = 83.0 + 8.0 * i
            stamp(b, ap.check_in(5.4, name, ORANGE if s < 0 else VIOLET), s * 30.0, z, y, q)
            if i < 3:
                place(b, "scales", s * 30.2, z + 4.0, y, q)
        # the belt behind them: its bed along the floor, then up through the wall
        x0, x1 = sorted((s * 36.4, s * 39.6))
        bx(b, x0, x1, y, y + 1.0, 80.0, 110.0, STEEL, material="metal")
        bx(b, x0 + 0.3, x1 - 0.3, y + 1.0, y + 1.14, 80.0, 110.0, "#1c1c26")
        bx(b, x0, x1, y, y + 1.6, 110.0, 110.6, ORANGE)
        ang = math.atan2(6.4, 13.0)
        b.box([s * 38.0, y + 4.1, 73.5], [3.2, 0.7, math.hypot(13.0, 6.4) + 0.3], STEEL, r=[ang, 0.0, 0.0],
              collide=False, material="metal")
        for dx in (-1.7, 1.7):
            b.box([s * 38.0 + dx, y + 4.9, 73.5], [0.3, 1.3, math.hypot(13.0, 6.4) + 0.2], ORANGE, r=[ang, 0.0, 0.0],
                  collide=False)
        for i in range(5):
            z1 = 80.0 - 2.4 * i
            unseen(b, rect(x0, x1, z1 - 2.4, z1), y, y + 1.6 + 1.2 * i)
        bx(b, x0 + 0.4, x1 - 0.4, y, y + 3.4, 71.4, 72.4, STEEL)
        for z in (82.0, 109.0):
            bx(b, x0 - 0.05, x1 + 0.05, y, y + 0.9, z - 0.4, z + 0.4, YELLOW)
    # (the east one's bags go through a hatch of rubber flaps, and that is the last anybody sees of them)
    bx(b, 35.2, 40.8, L1 + 5.4, L1 + 11.8, ZM, ZM + 0.16, ORANGE, collide=False)
    bx(b, 35.6, 40.4, L1 + 5.8, L1 + 11.4, ZM + 0.16, ZM + 0.24, BLACK2, collide=False)
    for i in range(5):
        bx(b, 35.8 + i * 0.92, 36.6 + i * 0.92, L1 + 5.8, L1 + 11.2, ZM + 0.24, ZM + 0.32, "#33343e", collide=False)
    # the desk under the board
    stamp(b, [B(0.0, 0.0, 1.6, 9.0, 3.2, 1.2, WHITE), B(-4.1, 0.0, -0.4, 0.8, 3.2, 2.8, WHITE),
              B(4.1, 0.0, -0.4, 0.8, 3.2, 2.8, WHITE), B(0.0, 3.2, 1.6, 9.4, 0.3, 1.6, WALNUT),
              B(0.0, 0.6, 2.22, 8.0, 2.0, 0.06, TURQ, dec=sign_decal("INFORMATION (SOME)", TURQ, "#ffffff", 4.0)),
              B(-4.1, 3.2, -0.4, 1.2, 0.3, 3.2, WALNUT), B(4.1, 3.2, -0.4, 1.2, 0.3, 3.2, WALNUT)], 0.0, 78.6, y)
    # the board: its frame and the wires it hangs by (the flaps are a rig, airport_board)
    bx(b, -18.4, 18.4, 26.4, 37.6, 78.9, 80.0, "#16181f")
    for x0, x1, y0, y1 in ((-18.8, 18.8, 37.6, 38.1), (-18.8, 18.8, 25.9, 26.4)):
        bx(b, x0, x1, y0, y1, 78.7, 80.3, ORANGE)
    for s in (-1, 1):
        bx(b, *sorted((s * 18.4, s * 18.8)), 26.4, 37.6, 78.7, 80.3, ORANGE)
        for x in (6.0, 16.0):
            top = shell_y(s * x, 79.4) - 0.4
            b.cyl([s * x, (37.6 + top) / 2.0, 79.4], [0.16, top - 37.6, 0.16], STEEL, collide=False)
    # the clocks' wall, either side of the ways through
    for s in (-1, 1):
        flat(b, s * 28.6, 21.6, ZM, 11.6, 6.4, TURQ if s < 0 else VIOLET, "", "z+", 0.2, collide=False)
    # a plinth for the globe, in the middle of the pit
    py = L1 - 2.4
    b.cyl([0.0, py + 0.5, 95.0], [7.0, 1.0, 7.0], WHITE)
    b.cyl([0.0, py + 1.3, 95.0], [5.0, 0.6, 5.0], ORANGE)
    b.cyl([0.0, py + 2.4, 95.0], [1.4, 1.6, 1.4], CHROME, material="metal")
    # a small lamp at every other joint of the shells, like the first stars
    for i, x in enumerate(SHELL_X[1:12:2]):
        for z in SHELL_Z[1:5]:
            for s in (-1, 1):
                if z > 72.0 or abs(x) < HALL:
                    b.box([s * x, shell_y(x, z) - 0.74, z + (2.0 if i % 2 else -2.0)], [0.9, 0.3, 0.9], LAMP,
                          material="neon", collide=False)
    # the name over the doors, on a beam between two masts
    bx(b, -25.0, 25.0, 24.8, 25.4, 119.0, 119.8, ORANGE)
    for x in (-25.4, 25.4):
        bx(b, x - 0.4, x + 0.4, L1, 29.4, 119.0, 119.8, WHITE)
    lettering(b, 0.0, 27.2, 119.3, ("JET", "WAY", "TER", "MIN", "AL"), 3.2, WHITE, ORANGE_DARK, "z+")
    bx(b, -25.0, 25.0, 25.4, 29.0, 119.0, 119.3, WHITE)
    # lamps down the arcades, and what stands in them
    for s in (-1, 1):
        for z in (72.0, 80.0, 88.0):
            b.cyl([s * 52.6, C1 - 0.06, z], [2.6, 0.24, 2.6], LAMP, material="neon", collide=False)
    for s, text in ((-1, "SHOPS + LOCKERS"), (1, "CREW ONLY-ISH")):
        hung(b, s * 45.0, 77.6, C1, 0.7, "z+", text, 6.0, 1.3)
    sign(b, 0.0, 25.4, ZM, "z+", "SECURITY", 9.0, 1.7, VIOLET)
    put(b, y, [
        # the queues for the desks
        ("belt_post", -23.6, 81.0, 0), ("belt_post", -23.6, 95.0, 0),
        ("belt_post", 23.6, 81.0, 0), ("belt_post", 23.6, 99.0, 0),
        # by the doors: trolleys nested, palms, bins
        ("bag_trolley", -22.0, 113.4, 1), ("bag_trolley", 23.0, 113.2, 3),
        ("palm", -3.2, 114.6), ("palm", 3.2, 114.6), ("wheelie_bin", -17.6, 114.8, 2), # luggage waiting for its owners
        ("case", -26.4, 91.0, 1), ("cabin", -25.8, 99.4, 2), ("trunk", 26.0, 92.6, 3), ("cello", 26.2, 107.4, 3),
        ("surfboard", -26.2, 109.6, 1), ("golf_bag", 25.8, 84.6, 0), ("cat_carrier", 26.4, 96.6, 3), ("neck_pillow", -30.6, 99.6, 1, 3.4),
        ("brolly", -8.8, 113.6), ("model_plane", -3.0, 80.2, 1, 3.5),
        ("payphone", 34.0, 114.6, 2), ("wet_floor", 12.0, 110.0, 1),
        # under the balconies
        ("vending", -54.4, 86.6, 1), ("locker", -54.6, 70.0, 1), ("vending", 54.4, 86.6, 3), ("fire_extinguisher", 55.2, 97.4, 3), ("seat", 53.8, 93.0, 3), ])
    # in the pit, on its sofas and round the globe
    put(b, py, [("trunk", -8.0, 91.0, 0), ("vanity", 6.4, 91.4, 0), ("duffel", 8.8, 99.0, 1), ("pilot_bear", -10.0, 88.4, 0, 1.5),
                ("neck_pillow", 10.6, 88.4, 0, 1.5), ("palm", -12.6, 101.6), ])
    # upstairs along the balconies and the bridge
    put(b, L2, [("viewer", -34.0, 74.4), ("viewer", 34.0, 74.4), ("palm", -44.6, 90.0), ("seat", -30.0, 70.6, 0), ("cabin", -24.0, 70.4, 0), ("podium", 27.0, 71.0, 0),
                ("model_plane", 0.0, 70.4, 1), ("scales", -39.0, 70.4, 0), ("mail_sack", 47.0, 78.0, 1), ])


# ================================================================ security
def _security(b: ArenaArea) -> None:
    y = L1
    tiled(b, rect(-25.7, 25.7, ZD + 0.3, 66.8), y, "#e8e4f0", "airport_terrazzo", 17.0)
    baffles(b, rect(-25.4, 25.4, ZD + 0.6, 66.6), C1, "z", 5.6, (WHITE, ORANGE))
    downlights(b, rect(-25.0, 25.0, ZD + 1.0, 66.0), C1, 14.0)
    for x in (-16.0, 0.0, 16.0):
        stamp(b, ap.arch(), x, 56.0, y)
    for x, q in ((-8.0, 0), (8.0, 0)):
        stamp(b, ap.scanner(15.0), x, 56.0, y, q)
        for z in (50.4, 61.6):
            bx(b, x - 3.9, x - 1.5, y, y + 2.2, z - 0.15, z + 0.15, GLASS, material="glass", alpha=0.35)
            bx(b, x + 1.5, x + 3.9, y, y + 2.2, z - 0.15, z + 0.15, GLASS, material="glass", alpha=0.35)
    for x0, x1 in ((-25.7, -20.0), (20.0, 25.7)):
        bx(b, x0, x1, y, y + 4.0, 55.8, 56.2, GLASS, material="glass", alpha=0.35)
        bx(b, x0, x1, y + 4.0, y + 4.4, 55.7, 56.3, ORANGE)
    # tables to put it all back on, a shelf of shoes nobody came back for
    for x in (-13.0, 13.0):
        stamp(b, fx.table(6.0, 2.6, top=WHITE, legs=STEEL), x, 46.6, y)
    stamp(b, fx.bench(6.0, wood=ORANGE, iron=STEEL), 0.0, 46.4, y)
    stamp(b, fx.shelf_unit(6.0, 2, d=2.0, colour=STEEL), -23.6, 59.2, y, 1)
    for k, (dz, up) in enumerate(((-1.8, 0.3), (0.0, 0.3), (1.8, 0.3), (-1.0, 3.7), (1.2, 3.7))):
        stamp(b, [B(0.0, 0.0, 0.3, 0.6, 0.3, 1.0, CASES[k * 2]), B(0.0, 0.3, 0.0, 0.5, 0.5, 0.5, CASES[k * 2])],
              -23.5, 59.2 + dz, y + up, 1)
    sign(b, -25.7, 22.0, 60.0, "x+", "SHOES OFF. BOTH.", 6.4, 1.6, YELLOW, DARK)
    sign(b, 25.7, 22.6, 53.6, "x-", "NO GEESE. NO SOUP. NO OPINIONS.", 7.4, 2.6, VIOLET)
    sign(b, 25.7, 24.8, 61.0, "x-", "STAFF ONLY", 4.42, 1.3, ORANGE)
    put(b, y, [("tray", -8.0, 62.0, 1, 2.7), ("tray", 8.0, 49.4, 1, 2.7), ("tray", 14.4, 46.6, 0, 3.0), ("wand", -14.6, 46.8, 0, 3.0), ("wand", -21.2, 53.0), ("wand", 21.2, 53.0),
               ("belt_post", -7.6, 65.4, 0), ("belt_post", -23.2, 65.0, 0),
               ("wheelie_bin", 23.8, 65.4, 3), ("case", 11.4, 46.6, 0, 3.0),
               ("cabin", -4.6, 44.0, 0), ("duffel", 2.0, 46.4, 0, 1.9), ("scales", 23.6, 47.6, 3), ("palm", 23.6, 42.4),
               ("seat", -22.0, 47.6, 1), ("payphone", 21.8, 40.9 + 0.4, 0)])


def _back_rooms(b: ArenaArea) -> None:
    """Behind security: the operators' booth, lined with lead; the cupboard
    of what people tried to take on board; the corridor; the briefing room
    the seekers wait in; the Cloud Club."""
    y = L1
    # the booth
    r = rect(26.3, 37.7, 52.3, 66.8)
    covering(b, r, y, "#4a5060")
    for axis, face, d, lo, hi in (("z", 26.3, 1, 52.3, 57.6), ("z", 26.3, 1, 64.4, 66.8), ("z", 37.7, -1, 52.3, 60.2),
                                  ("x", 52.3, 1, 26.4, 37.6), ("x", 66.8, -1, 26.4, 37.6)):
        paint(b, axis, face, d, lo, hi, y, C1, LEAD)
    sign(b, 32.0, 24.6, 52.35, "z+", "LEAD-LINED: X-RAYS KEEP OUT", 8.4, 1.6, YELLOW, DARK)
    flat(b, 37.65, 21.0, 56.0, 3.0, 3.0, YELLOW, "airport_trefoil", "x-", 0.2, collide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 2.8, 2.4, STEEL, m="metal"), B(0.0, 2.8, 0.0, 9.2, 0.2, 2.6, BLACK2),
              B(-2.8, 3.0, -0.6, 2.6, 2.2, 0.8, BLACK2), B(0.0, 3.0, -0.6, 2.6, 2.2, 0.8, BLACK2),
              B(2.8, 3.0, -0.6, 2.6, 2.2, 0.8, BLACK2)], 31.6, 54.0, y)
    downlights(b, r, C1, 7.0, "#b8ffd8")
    put(b, y, [("bar_stool", 30.0, 57.0), ("bar_stool", 33.6, 57.0), ("water_cooler", 36.6, 58.6, 3), ("tray", 34.6, 54.4, 0, 3.0),
               ("flight_case", 28.2, 65.4, 0), ("wheelie_bin", 36.4, 65.6, 3)])
    # the confiscated
    r = rect(26.3, 37.7, 40.3, 51.7)
    tiled(b, r, y, "#c8a878", "planks", 9.0)
    sign(b, 25.7, 24.9, 46.5, "x-", "CONFISCATED", 6.0, 1.2, RED)
    stamp(b, fx.shelf_unit(9.0, 3, d=2.2, colour="#8a6a44", metal=False, gap=3.2), 36.4, 46.0, y, 3)
    tops = [y + t for t in fx.shelf_tops(3, 3.2)]
    for z, k, key in ((45.0, 0, "toolbox"), (47.6, 0, "treasure_chest"), (42.6, 1, "cactus_pot"),
                      (45.2, 1, "ray_gun"), (47.8, 1, "ship_bottle"), (42.8, 2, "garden_gnome"),
                      (46.6, 2, "lava_lamp")):
        place(b, key, 36.3, z, tops[k], 3)
    stamp(b, fx.table(5.0, 2.6, top=WALNUT, legs=WALNUT_DARK), 30.4, 42.2, y)
    put(b, y, [("fire_axe", 27.6, 41.6), ("mixing_bowl", 31.6, 42.2, 0, 3.0),
               ("oars", 28.0, 51.0, 0), ("armour", 34.0, 50.4, 2)])
    downlights(b, r, C1, 9.0)
    # the corridor
    lino = "#c8c4d8"
    for r in (rect(38.3, 45.7, 40.3, 66.8), rect(45.7, IW, 60.3, 66.8), rect(104.2, IW, 53.4, 60.3)):
        tiled(b, r, y, lino, "airport_boomerang", 11.0)
    for x in (42.0, 56.0, 68.0, 80.0, 92.0, 104.0):
        b.box([x, C1 - 0.12, 63.6 if x > 45 else 52.0], [6.0, 0.3, 1.2] if x > 45 else [1.2, 0.3, 12.0], LAMP,
              material="neon", collide=False)
    poster(b, 52.0, 20.6, 60.3, "z+", "airport_smile", 3.4, 4.6, ORANGE)
    poster(b, 76.0, 20.6, 60.3, "z+", "airport_post_here", 3.4, 4.6, TURQ)
    poster(b, 90.0, 20.6, 60.3, "z+", "airport_post_moon", 3.4, 4.6, VIOLET)
    put(b, y, [("meal_cart", 48.4, 61.9, 1), ("hats", 59.0, 61.6), ("fire_extinguisher", 39.0, 42.0, 1), ("cabin", 44.6, 58.4, 3), ("life_vests", 71.0, 61.6),
               ])
    # the staff stairs
    x0, x1, z0, z1 = HOLE_STAFF
    steps(b, "x", x0, x1, z0, z1, 0.0, L1, "#c8c0d4", fill=0.0, solid_below=5.0, nose=YELLOW)
    glass_rail(b, "z", x0 - 0.2, z0, z1, L1, cap=STEEL)
    # the briefing room: blackboard, benches along the walls, a lectern
    r = rect(46.3, 69.7, 40.3, 59.7)
    tiled(b, r, y, "#8a90b8", "airport_boomerang", 12.0)
    paint(b, "x", 59.7, -1, 46.35, 69.65, y, C1, VIOLET)
    paint(b, "z", 46.3, 1, 40.3, 59.7, y, C1, "#c8c0e8")
    paint(b, "z", 69.7, -1, 40.3, 59.7, y, C1, "#c8c0e8")
    flat(b, 58.0, 20.6, 59.65, 13.0, 6.6, WALNUT, "", "z-", 0.2, collide=False)
    flat(b, 58.0, 20.6, 59.45, 12.4, 6.0, "#24443a", "airport_brief", "z-", 0.1, collide=False)
    for x, q in ((47.8, 1), (68.2, 3)):
        stamp(b, fx.bench(12.0, wood=ORANGE, iron=STEEL), x, 50.0, y, q)
    downlights(b, r, C1, 9.0)
    put(b, y, [("podium", 50.4, 57.6, 2), ("hats", 67.8, 58.0), ("coffee_pot", 47.8, 46.0, 1, 1.9)])
    # the Cloud Club
    r = rect(70.3, IW, 40.3, 52.8)
    tiled(b, r, y, "#3a5a9a", "airport_carpet", 13.0)
    for axis, face, d, lo, hi, holes in (("z", 70.3, 1, 40.3, 52.8, ()), ("x", 52.8, -1, 70.35, IW, ()),
                                         ("x", 40.3, 1, 70.35, IW, [(87.4, 96.6, y - 1.0, 24.0)])):
        paint(b, axis, face, d, lo, hi, y, C1, "#24305a", holes)
    for i in range(6):
        flat(b, 74.0 + i * 6.2, 22.6, 52.75, 4.6, 2.2, "#c8d8ff", "airport_cloud", "z-", 0.12, collide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 3.6, 2.2, WALNUT_DARK), B(0.0, 3.6, 0.0, 9.4, 0.3, 2.6, GOLD2, m="metal"),
              B(0.0, 0.6, 1.12, 8.2, 2.4, 0.06, TURQ)], 100.0, 48.0, y, 0)
    stamp(b, fx.bookcase(6.0, 8.0, 1.6, colour=WALNUT_DARK, seed=9), 105.0, 41.3, y)
    for x, c in ((74.6, ORANGE), (80.0, PINK), (85.0, TURQ)):
        stamp(b, ap.round_table(WHITE, 3.0, 2.4), x, 46.4, y)
    downlights(b, r, C1, 8.0, "#ffd8a0")
    sign(b, 92.0, 25.0, 39.7, "z-", "THE CLOUD CLUB (FULL)", 9.0, 1.4, "#24305a", "#ffe08a")
    put(b, y, [("armchair", 74.6, 50.2, 2), ("seat", 80.0, 49.8, 2), ("armchair", 85.0, 50.0, 2), ("globe", 71.8, 41.8), ("grandfather_clock", 77.0, 41.2), ("champagne_bucket", 82.6, 51.0),
               ("cocktail_shaker", 98.0, 48.0, 0, 3.9), ("bar_stool", 97.6, 45.4),
               ("palm", 107.0, 51.0), ("model_plane", 74.6, 46.4, 0, 2.4), ("teapot", 80.0, 46.4, 0, 2.4),
               ])


# ================================================================ duty free
def _duty_free(b: ArenaArea) -> None:
    y = L1
    r = rect(-IW, -26.3, ZD + 0.3, 66.8)
    x, z = CHUTE
    for piece in carve(r, [HOLE_CHUTE]):
        tiled(b, piece, y, "#fdf0f6", "airport_tiles", 15.0)
    for axis, face, d, lo, hi, holes in (
            ("z", -26.3, -1, r[2], r[3], [(42.4, 52.6, y - 1, 24.2)]), ("z", -IW, 1, r[2], r[3], [(43.4, 52.6, 16.4, 24.6), (54.4, 63.6, 16.4, 24.6)]),
            ("x", r[2], 1, -IW, -26.35, [(-98.6, -87.4, y - 1, 24.2), (-58.6, -47.4, y - 1, 24.2)]),
            ("x", r[3], -1, -IW, -26.35, [(-74.6, -65.4, y - 1, 24.2), (-40.7, -35.3, 19.5, 25.7)])):
        paint(b, axis, face, d, lo, hi, y, C1, "#ff9ac0" if axis == "z" else "#ffb8d4", holes)
    for i in range(11):
        if not 7 <= i <= 9:
            flat(b, -104.0 + i * 7.2, 25.6, 66.75, 7.0, 1.6, (ORANGE, TURQ, YELLOW, VIOLET, RED)[i % 5], "", "z-", 0.12,
                 collide=False)
    downlights(b, r, C1, 10.0, "#fff4e0", skip=[rect(-44.0, -32.0, 44.0, 66.8)])
    # the gondolas, end on to the light
    goods = [[PINK, "#ffd0e4", GOLD2, WHITE, VIOLET], [YELLOW, RED, WALNUT, ORANGE, CREAM], ["#3a8a4a", "#b86a2a", GOLD2, "#7a1a2a", WHITE],
             [TURQ, ORANGE, YELLOW, "#4a6af0", WHITE]]
    for i, (gx, name) in enumerate(((-103.0, "SMELLS"), (-84.0, "SWEETS"), (-68.0, "DRINKS"), (-52.0, "TOYS"))):
        for gz in (48.0, 60.0):
            if gx == -68.0 and gz > 55.0:
                continue
            stamp(b, ap.shelf(8.0, (PINK, YELLOW, "#3a8a4a", TURQ)[i], goods[i]), gx, gz, y, 1)
            flat(b, gx + 0.62, y + 7.85, gz, 5.0, 0.8, (PINK, YELLOW, "#3a8a4a", TURQ)[i],
                 sign_decal(name, (PINK, YELLOW, "#3a8a4a", TURQ)[i], DARK if i == 1 else "#ffffff", 6.2), "x+", 0.08, collide=False)
    # the tills by the ways out
    stamp(b, fx.till_counter(7.0, 2.8), -78.0, 44.0, y, 0)
    sign(b, -78.0, 24.6, 40.35, "z+", "LAST CHANCE TO BUY THE ALPS", 11.0, 1.8, RED, YELLOW)
    # round the helter-skelter: a kerb, glass all the way up, a sign
    hx0, hx1, hz0, hz1 = HOLE_CHUTE
    for za in (hz0 - 0.2, hz1 + 0.2):
        bx(b, hx0 - 0.4, hx1 + 0.4, y, y + 1.0, za - 0.2, za + 0.2, ORANGE)
        bx(b, hx0, hx1, y + 1.0, C1, za - 0.1, za + 0.1, GLASS, material="glass", alpha=0.22)
    for xa in (hx0 - 0.2, hx1 + 0.2):
        bx(b, xa - 0.2, xa + 0.2, y, y + 1.0, hz0, hz1, ORANGE)
        bx(b, xa - 0.1, xa + 0.1, y + 1.0, C1, hz0, hz1, GLASS, material="glass", alpha=0.22)
        for za in (hz0, hz1):
            bx(b, xa - 0.3, xa + 0.3, y, C1, za - 0.3, za + 0.3, WHITE)
    b.cyl([x, 13.2, z], [1.6, 26.0, 1.6], YELLOW)
    _helix(b)
    # the belt from check-in arriving over the shelves
    bx(b, -41.2, -36.4, 20.2, 20.9, 59.4, 66.8, STEEL, material="metal")
    for xa in (-41.3, -36.3):
        bx(b, xa - 0.15, xa + 0.15, 20.2, 21.8, 59.4, 66.8, ORANGE)
    for xa in (-41.3, -36.3):
        b.box([xa, (21.8 + C1) / 2.0, 63.0], [0.3, C1 - 21.8, 0.3], STEEL, collide=False)
    put(b, y, [
        ("perfume", -96.0, 44.0), ("perfume", -96.0, 47.4), ("shades", -92.0, 55.0), ("shades", -76.6, 55.0),
        ("chocolate", -91.0, 62.8), ("chocolate", -88.0, 65.0), ("pilot_bear", -45.6, 63.6, 3),
        ("pilot_bear", -52.0, 65.6, 2), ("model_plane", -58.8, 45.0, 1), ("model_plane", -46.0, 44.6, 0),
        ("vending", -28.0, 63.6, 3), ("bag_trolley", -30.6, 42.6, 0), ("perfume", -80.0, 44.0, 0, 3.0),
        ("cash_register", -76.6, 44.0, 0, 3.0), ("brolly", -29.6, 57.0), ("gift_box", -62.6, 57.0), ("wine_crate", -72.6, 60.0, 1), ("palm", -28.2, 65.4), ("golf_bag", -106.8, 42.4), ("surfboard", -84.0, 41.4, 0),
        ("doughnuts", -65.6, 44.0), ("locker", -107.4, 54.2, 1),
    ])


def _helix(b: ArenaArea) -> None:
    """The luggage helter-skelter: a trough winding three times down round
    its pole, from the belt over duty free straight to reclaim, which saves
    everybody a flight (the cases on it are a rig: airport_bags)."""
    cx, cz = CHUTE
    turns, y0, y1, r = 2.75, 20.4, 3.4, 3.1
    n = 26
    for i in range(n):
        a = -math.pi / 2.0 + turns * math.tau * (i + 0.5) / n
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        x, z = cx + math.cos(a) * r, cz - math.sin(a) * r
        pitch = math.atan2((y0 - y1) / n, r * turns * math.tau / n)
        yaw = a + math.pi / 2.0
        colour = (ORANGE, YELLOW, WHITE)[i % 3]
        b.box([x, yy, z], [2.6, 0.3, 2.5], colour, r=[pitch, yaw + math.pi / 2.0, 0.0], collide=False)
        b.box([cx + math.cos(a) * (r + 1.3), yy + 0.5, cz - math.sin(a) * (r + 1.3)], [0.24, 1.1, 3.1], colour,
              r=[pitch, yaw + math.pi / 2.0, 0.0], collide=False)


# ================================================================ the gate lounge
WALKWAY = rect(-58.0, 26.0, 30.0, 35.6)         # the lounge's moving walkway (east to west)


def _lounge(b: ArenaArea) -> None:
    """Two hundred and twenty units of waiting: carpet, the picture window,
    seats in rows, a walkway for the impatient, a corner for children, a
    gallery of chairs with televisions in them."""
    y = L1
    whole = rect(-IW, IW, IZN, ZD - 0.3)
    pave = [rect(-IW, IW, ZD - 5.4, ZD - 0.3), WALKWAY]
    tiled(b, pave[0], y, "#f1ebe4", "airport_terrazzo", 18.0)
    for piece in carve(whole, pave):
        x0, x1, z0, z1 = piece
        # a different carpet for every gate
        for a, c, colour in ((-IW, -64.0, "#ffb45a"), (-64.0, -44.0, "#d86a8a"), (-44.0, 30.0, "#f0803a"), (30.0, 66.0, "#3ab0c0"),
                             (66.0, IW, "#8a6ad0")):
            xa, xb = max(x0, a), min(x1, c)
            if xb - xa > 0.1:
                tiled(b, rect(xa, xb, z0, z1), y, colour, "airport_carpet", 17.0)
    # the walkway: a belt between glass sides (the comb and the tread are a rig)
    x0, x1, z0, z1 = WALKWAY
    covering(b, WALKWAY, y, "#1c1c26")
    for z in (z0 - 0.2, z1 + 0.2):
        glass_rail(b, "x", z, x0 + 2.0, x1 - 2.0, y, cap="#1c1c26", h=3.0)
    for x in (x0 + 0.6, x1 - 0.6):
        bx(b, x - 0.6, x + 0.6, y + 0.04, y + 0.12, z0, z1, YELLOW, decal="hazard", collide=False)
    # what holds the deck up
    for x in (-100.0, -84.0, -40.0, 40.0, 64.0, 88.0):
        column(b, x, 6.0, y, C1)
    for x in (-100.0, -72.0, -44.0, 44.0, 100.0):
        column(b, x, 27.4, y, C1)
    for s in (-1, 1):
        for z in (8.0, 23.4):
            column(b, s * 32.4, z, y, C1, d=2.0, foot=TURQ)
    skip = [grow2(r, 1.0) for r in SKYLIGHTS] + [grow2(ATRIUM, 1.0), grow2(HOLE_DECK, 0.6)]
    baffles(b, rect(-IW + 0.4, IW - 0.4, IZN + 0.4, ZD - 0.6), C1, "z", 7.4, (WHITE, ORANGE, WHITE, TURQ), skip=skip)
    downlights(b, rect(-IW, IW, IZN, ZD - 0.3), C1, 16.0, skip=skip)
    # ---- gates: a desk, a board on the wall over it, the seats before it
    for (a, c), name, n in ((GATES[0], "13", 13), (GATES[1], "14", 14), (GATES[2], "15", 15)):
        x = (a + c) / 2.0
        hung(b, x, 3.4, C1, 0.7, "z+", "GATE " + name, 5.6, 2.2)
    hung(b, 0.0, 37.0, C1, 0.6, "z+", "< 13 - 14     15 >", 13.0, 1.7)
    hung(b, 74.0, 24.0, C1, 0.7, "z+", "TOWER  (NO PASSENGERS)  >", 9.0, 1.6)
    rows = [  # x, z, seats, facing, colours
        (-20.0, 12.0, 5, 2, (ORANGE, TURQ)), (-20.0, 17.0, 5, 0, (TURQ, ORANGE)), (18.0, 12.0, 5, 2, (TURQ, YELLOW)),
        (18.0, 17.0, 5, 0, (YELLOW, ORANGE)), (-22.0, 24.4, 6, 2, (ORANGE, ORANGE, TURQ)), (14.0, 24.4, 6, 2, (TURQ, TURQ, ORANGE)),
        (-92.0, 15.0, 5, 2, (YELLOW, ORANGE)), (-92.0, 20.0, 5, 0, (ORANGE, TURQ)), (54.0, 6.0, 5, 2, (VIOLET, PINK)),
        (54.0, 25.2, 5, 2, (PINK, VIOLET)), (76.0, 12.0, 4, 2, (TURQ, WHITE)), (76.0, 17.0, 4, 0, (WHITE, TURQ)),
    ]
    for x, z, n, q, colours in rows:
        stamp(b, ap.tandem(n, list(colours)), x, z, y, q)
    # the television chairs, in two tiers so the back row can see
    bx(b, 94.0, IW, y, y + 1.2, 14.0, 24.0, WALNUT)
    tiled(b, rect(94.0, IW, 14.0, 24.0), y + 1.2, "#8a6ad0", "airport_carpet", 10.0)
    for i, z in enumerate((15.6, 18.6, 21.6)):
        stamp(b, ap.tv_chair((ORANGE, TURQ, PINK)[i]), 97.6, z, y + 1.2, 3)
        stamp(b, ap.tv_chair((YELLOW, VIOLET, ORANGE)[i]), 105.4, z, y + 1.2, 3)
    # telephones, a shoe-shine throne, vending machines
    for i, x in enumerate((62.6, 67.8, 73.0)):
        stamp(b, ap.booth((ORANGE, TURQ, YELLOW)[i]), x, 38.0 - 0.2, y, 2)
    _playground(b)
    # the stair up to the deck, in the east
    x0, x1, z0, z1 = HOLE_DECK
    steps(b, "x", x0, x1, z0, z1, y, L2, "#e8e2ee", fill=y, nose=YELLOW, sides=TURQ)
    for z in (z0 + 0.15, z1 - 0.15):
        banister(b, "x", x0 + 1.2, x1 - 0.4, z, y + 0.6, L2, TURQ)
    put(b, y, [
        ("podium", -72.6, 1.0, 0), ("podium", -28.0, 0.6, 0), ("podium", 28.0, 0.6, 0), ("belt_post", -40.6, 1.6, 0),
        ("belt_post", -83.4, 1.6, 0), ("meal_cart", -26.0, -2.6, 1), # hand luggage among the seats
        ("case", -13.0, 14.6, 1), ("cabin", -26.6, 14.4, 0), ("vanity", 11.0, 14.6, 1),
        ("cello", 24.4, 21.8, 0), ("golf_bag", 25.4, 14.4, 0), ("cat_carrier", 6.0, 23.8, 0), ("trunk", -30.4, 38.0, 0),
        ("neck_pillow", -17.7, 12.1, 2, 1.76), ("pilot_bear", 13.4, 16.9, 0, 1.76), ("brolly", -85.0, 17.6), ("surfboard", -107.4, 21.4, 1), ("flight_case", 60.8, 25.0, 1), ("mail_sack", 47.2, 22.0), ("vanity", 70.6, 14.6, 1),
        ("palm", -8.6, 28.2), ("palm", 8.6, 28.2), ("flight_case", 5.4, 28.4, 0), ("vending", 42.0, 38.2, 2), ("vending", -80.0, 38.2, 2), ("wheelie_bin", 48.4, 38.2, 2), ("viewer", 16.0, -2.4, 2), ("bag_trolley", -106.8, 36.8, 1), ("bag_trolley", 81.4, 38.0, 1), ("payphone", 100.0, -2.8, 0), ("fire_extinguisher", 63.0, 28.6, 0), ("television", 107.4, 10.6, 3),
        ("seat", 104.0, 8.4, 2), ("tray", -92.0, 24.4, 0), ("wand", 22.4, 1.0),
        ("telescope", 3.4, -2.2, 2),
    ])


def _playground(b: ArenaArea) -> None:
    """The little airport for little passengers: a soft plane with a slide
    for a tail, a control tower of blocks, a pool of balls."""
    y = L1
    # a plump plane you climb: fuselage in steps, wings to sit on
    for x0, x1, h, c in ((-108.0, -104.6, 2.0, ORANGE), (-104.6, -99.6, 3.6, YELLOW), (-99.6, -96.4, 2.0, ORANGE)):
        bx(b, x0, x1, y, y + h, 4.6, 8.6, c)
    bx(b, -104.0, -100.6, y, y + 1.4, 1.0, 4.6, TURQ)
    bx(b, -104.0, -100.6, y, y + 1.4, 8.6, 12.0, TURQ)
    bx(b, -108.2, -106.8, y + 2.0, y + 5.0, 6.0, 7.2, TURQ)
    for z in (5.4, 7.8):
        bx(b, -96.42, -96.3, y + 0.9, y + 1.6, z - 0.3, z + 0.3, BLACK2, collide=False)
    bx(b, -96.42, -96.28, y + 0.35, y + 0.6, 5.6, 7.6, RED, collide=False)
    # the ball pool: a rim to climb over, balls to be one of
    x0, x1, z0, z1 = -80.0, -68.0, 6.6, 15.4
    for a, c, za, zb in ((x0, x1, z0, z0 + 0.8), (x0, x1, z1 - 0.8, z1), (x0, x0 + 0.8, z0 + 0.8, z1 - 0.8),
                         (x1 - 0.8, x1, z0 + 0.8, z1 - 0.8)):
        bx(b, a, c, y, y + 1.6, za, zb, PINK)
    rng = random.Random(77)
    bx(b, x0 + 0.8, x1 - 0.8, y, y + 0.5, z0 + 0.8, z1 - 0.8, "#c84a8a")
    for i in range(22):
        s = rng.uniform(1.2, 1.6)
        b.sphere([rng.uniform(x0 + 1.5, x1 - 1.5), y + 0.5 + s * 0.36, rng.uniform(z0 + 1.5, z1 - 1.5)], [s, s, s],
                 rng.choice((ORANGE, TURQ, YELLOW, RED, VIOLET, "#4ad86a")), collide=False)
    for x, z in ((-78.0, 8.4), (-70.4, 13.2), (-74.0, 11.0), (-76.8, 13.4)):
        place(b, "ball_pit_ball", x, z, y + 0.5)
    put(b, y, [("toy_car", -88.4, 4.4, 1),
               ("rocking_horse", -84.0, 4.0, 1), ("beach_ball", -90.6, 6.6), ("toy_rocket", -92.0, 10.6)])


# ================================================================ the west wing, downstairs
def _lockers(b: ArenaArea) -> None:
    y = L1
    r = rect(-81.7, -56.6, ZM, 93.7)
    tiled(b, r, y, "#d8f0ee", "airport_tiles", 13.0)
    downlights(b, r, C1, 9.0)
    stamp(b, ap.lockers(8), -72.0, 92.4, y, 2)
    stamp(b, ap.lockers(4), -61.6, 92.4, y, 2)
    for x, c in ((-75.4, TURQ), (-66.4, ORANGE)):
        stamp(b, ap.lockers(4, c), x - 1.2, 82.4, y, 1)
        stamp(b, ap.lockers(4, c), x - 3.6, 82.4, y, 3)
    paint(b, "z", -81.7, 1, ZM, 93.7, y, C1, YELLOW, [(71.4, 79.6, y - 1, 24.0), (85.0, 93.2, y - 1, 24.0)])
    sign(b, -56.0, 25.4, 77.0, "x+", "LEFT LUGGAGE", 8.0, 1.6)
    put(b, y, [("locker", -62.0, 70.6, 0), ("trunk", -59.8, 84.6, 1), ("case", -61.0, 70.0 + 5.0, 0),
               ("cello", -80.4, 81.6, 1), ("duffel", -72.6, 88.0, 0), ("bag_trolley", -77.0, 70.4, 1), ("mail_sack", -58.4, 86.6),
               ("hatbox", -71.0, 77.0), ("golf_bag", -62.4, 87.0), ])
    # the washrooms
    r = rect(-IW, -82.3, ZM, 83.7)
    tiled(b, r, y, "#ffd0b0", "airport_tiles", 13.0)
    for axis, face, d, lo, hi, holes in (("z", -IW, 1, ZM, 83.7, [(71.4, 77.6, 17.4, 24.6)]), ("x", ZM, 1, -IW + 0.05, -82.35, ()),
                                         ("x", 83.7, -1, -IW + 0.05, -82.35, ())):
        paint(b, axis, face, d, lo, hi, y, y + 7.0, ORANGE, holes)
    downlights(b, r, C1, 8.0, "#ffffff")
    for i in range(4):
        x = -106.0 + i * 5.2
        stamp(b, fx.toilet(), x, 81.6, y, 2)
        bx(b, x + 2.4, x + 2.8, y + 0.8, y + 8.0, 78.4, 83.6, WHITE)
        if i in (1, 3):
            bx(b, x - 2.2, x + 2.3, y + 0.8, y + 7.6, 78.2, 78.5, TURQ)
    for i in range(4):
        stamp(b, fx.basin(), -105.0 + i * 4.6, ZM + 1.3, y)
    flat(b, -98.0, y + 6.6, ZM + 0.05, 20.0, 4.0, "#c8e8f8", "mirror", "z+", 0.12, collide=False)
    sign(b, -81.7, 25.0, 75.4, "x+", "WASHROOMS", 5.6, 1.2, TURQ)
    put(b, y, [("vanity", -100.4, 69.0, 0, 3.2), ("wet_floor", -92.0, 74.6), ("wheelie_bin", -107.0, 74.0 + 5.0, 1),
               ("rubber_duck", -95.8, 69.4, 0, 3.2), ("brolly", -86.0, 78.0)])


def _quiet_room(b: ArenaArea) -> None:
    """The Quiet Room: pews, an organ, three windows with aeroplanes for
    saints, and the last calm in the building."""
    y = L1
    r = rect(-IW, -82.3, 84.3, IZS)
    tiled(b, r, y, "#7a5a8a", "planks", 12.0)
    dusk = "#4a3a78"
    side = [(87.5, 93.5, 16.4, 26.0), (96.0, 102.0, 16.4, 26.0), (104.5, 110.5, 16.4, 26.0)]
    paint(b, "z", -IW, 1, r[2], r[3], y, C1, dusk, side)
    paint(b, "z", -82.3, -1, r[2], r[3], y, C1, dusk, [(85.0, 93.2, y - 1, 24.0)])
    paint(b, "x", r[2], 1, -IW + 0.05, -82.35, y, C1, dusk)
    paint(b, "x", r[3], -1, -IW + 0.05, -82.35, y, C1, dusk, [(-103.1, -96.9, 16.8, 25.0), (-91.1, -84.9, 16.8, 25.0)])
    # the platform, a table on it, candles; the organ against the north wall
    bx(b, -IW, -101.0, y, y + 0.8, 86.0, 112.0, WALNUT)
    stamp(b, fx.table(2.8, 7.0, top=WHITE, legs=WALNUT_DARK), -105.0, 99.0, y + 0.8)
    for z in (96.8, 101.2):
        place(b, "candelabra", -105.0, z, y + 0.8 + fx.TABLE_TOP, 1)
    place(b, "model_plane", -105.0, 99.0, y + 0.8 + fx.TABLE_TOP, 1)
    for x in (-97.4, -93.4, -89.4):
        for z in (93.6, 105.4):
            stamp(b, [B(0.0, 0.0, 0.0, 8.0, 1.5, 0.3, WALNUT_DARK), B(0.0, 1.5, 0.3, 8.0, 0.3, 1.6, WALNUT),
                      B(0.0, 1.5, -0.6, 8.0, 2.6, 0.3, WALNUT), B(-3.8, 0.0, 0.2, 0.3, 1.5, 1.8, WALNUT_DARK),
                      B(3.8, 0.0, 0.2, 0.3, 1.5, 1.8, WALNUT_DARK)], x, z, y, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 4.0, 2.0, WALNUT_DARK), B(0.0, 2.6, 1.2, 5.6, 0.3, 1.0, WHITE)] +
          [C(-3.0 + 0.75 * i, 4.0, -0.2, 0.6, 3.0 + 3.6 * math.sin(math.pi * i / 8.0), 0.6, GOLD2, m="metal") for i in range(9)],
          -93.0, 86.4, y)
    b.cyl([-95.0, C1 - 0.9, 100.0], [0.2, 1.8, 0.2], DARK, collide=False)
    b.box([-95.0, C1 - 2.2, 100.0], [3.0, 1.0, 3.0], "#ffd8a0", material="neon", collide=False)
    sign(b, -81.7, 24.9, 89.0, "x+", "THE QUIET ROOM. SHH", 7.0, 1.2, VIOLET)
    put(b, y, [("bar_stool", -93.0, 89.6), ("urn", -99.0, 112.6), ("palm", -85.0, 114.4), ("umbrella_stand", -84.0, 96.0), ("duffel", -96.6, 99.6, 1), ("hats", -85.0, 110.6), ("neck_pillow", -93.0, 107.6, 1, 1.8), ("vase", -106.8, 90.0, 0, 0.8), ])


def _news(b: ArenaArea) -> None:
    """The Daily Delay: papers, sweets, airline posters, postcards of here."""
    y = L1
    r = rect(-81.7, -56.6, 94.3, IZS)
    tiled(b, r, y, "#fbe3a8", "airport_boomerang", 12.0)
    front = [(-79.1, -72.9, 16.8, 25.0), (-67.1, -60.9, 16.8, 25.0)]
    paint(b, "z", -81.7, 1, r[2], r[3], y, C1, TURQ)
    paint(b, "x", r[2], 1, -81.65, -56.65, y, C1, TURQ)
    paint(b, "x", r[3], -1, -81.65, -56.65, y, C1, TURQ, front)
    downlights(b, r, C1, 9.0)
    for i, d in enumerate(("airport_post_here", "airport_post_moon", "airport_post_paris", "airport_post_reef")):
        poster(b, -78.2 + i * 5.6, 21.6, 94.35, "z+", d, 4.0, 5.4, WHITE)
    # racks of papers under them, a counter, a postcard tree
    stamp(b, [B(0.0, 0.0, 0.0, 20.0, 1.0, 1.6, WALNUT)] + [B(-8.6 + i * 2.15, 1.0, 0.0, 1.9, 2.2, 1.1, (WHITE, CREAM, "#ffd0e4", "#c8e8ff")[i % 4],
                                                            dec="airport_paper") for i in range(9)], -70.0, 95.2, y)
    stamp(b, fx.counter(7.0, 2.6, body=ORANGE, top=WALNUT, doors=YELLOW), -78.6, 108.0, y, 1)
    stamp(b, ap.shelf(7.0, ORANGE, [YELLOW, PINK, TURQ, RED, WHITE], h=6.0), -69.0, 106.0, y, 1)
    sign(b, -56.0, 25.4, 105.5, "x+", "THE DAILY DELAY", 9.6, 1.6, TURQ)
    put(b, y, [("cash_register", -78.6, 106.4, 1, 3.2), ("gumball_machine", -59.4, 113.8), ("shades", -63.6, 114.6), ("mail_sack", -80.0, 114.4, 1), ("chocolate", -73.2, 114.6, 2),
               ("pilot_bear", -58.4, 99.0 + 0.6, 3), ("book_stack", -66.0, 101.2), ("vending", -80.2, 100.2, 1),
                                                                                ("case", -63.0, 108.6, 1)])


# ================================================================ the crew academy
def _academy(b: ArenaArea) -> None:
    """Where crews are made: half an aeroplane on a stage to be calm in, a
    slide into a pool of foam to be brisk down, a wall of mirrors to smile
    at until it stops hurting."""
    y = L1
    r = rect(56.6, IW, ZM, IZS)
    tiled(b, r, y, "#c8d0f0", "airport_boomerang", 14.0)
    paint(b, "x", ZM, 1, 56.65, IW - 0.05, y, C1, "#ff9a6a", [(61.4, 70.6, y - 1, 24.2)])
    paint(b, "z", 56.6, 1, ZM, IZS, y, C1, "#ff9a6a", [(71.3, 82.7, y - 1, 24.4), (99.3, 111.7, y - 1, 24.4)])
    downlights(b, r, C1, 11.0, skip=[rect(82.0, IW, 74.0, 106.0)])
    # the stage and the cabin on it: ribs, a curved wall, windows with painted sky
    x0, x1, z0, z1 = 86.0, 106.4, 74.0, 104.0
    fl = y + 2.4
    bx(b, x0, x1, y, fl, z0, z1, STEEL, material="metal")
    tiled(b, rect(x0 + 0.1, x1 - 0.1, z0 + 0.1, z1 - 0.1), fl, "#3ab0c0", "airport_carpet", 11.0)
    bx(b, x0 - 2.8, x0, y, y + 0.8, 92.0, 100.0, YELLOW)
    bx(b, x0 - 1.4, x0, y + 0.8, y + 1.6, 92.0, 100.0, YELLOW)
    bx(b, x1 - 0.8, x1, fl, C1 - 1.2, z0, z1, WHITE)
    for z in (z0 + 0.4, z0 + 7.7, z0 + 15.0, z0 + 22.3, z1 - 0.4):
        bx(b, x1 - 1.6, x1 - 0.8, fl, C1 - 1.2, z - 0.4, z + 0.4, ORANGE)
        bx(b, x0 + 1.0, x1, C1 - 1.2, C1 - 0.4, z - 0.4, z + 0.4, ORANGE)
    for i in range(4):
        z = z0 + 4.05 + 7.3 * i
        flat(b, x1 - 0.8, fl + 4.6, z, 4.2, 3.4, "#8ad0ff", "airport_cloud", "x-", 0.14, collide=False)
        stamp(b, ap.plane_seats(3, (ORANGE, TURQ)[i % 2]), x1 - 5.8, z + 0.6, fl, 2)
    # the slide off the north end into the foam
    steps(b, "x", 71.4, x0, 75.0, 80.4, y, fl + 0.0, "#ffd84a", rise=0.7, solid_below=9.0, fill=y)
    for xa, xb, za, zb in ((58.6, 71.4, 74.2, 75.0), (58.6, 71.4, 85.0, 85.8), (58.6, 59.4, 75.0, 85.0)):
        bx(b, xa, xb, y, y + 1.6, za, zb, TURQ)
    bx(b, 59.4, 71.4, y, y + 0.5, 75.0, 85.0, "#2a7ad0")
    rng = random.Random(5)
    for i in range(16):
        s = rng.uniform(1.2, 1.7)
        b.box([rng.uniform(60.6, 70.0), y + 0.5 + s / 2.0 - 0.1, rng.uniform(76.2, 83.8)], [s, s, s],
              rng.choice((ORANGE, YELLOW, PINK, WHITE)), r=[0.0, rng.uniform(0.2, 1.3), 0.0], collide=False)
    # the smiling wall
    flat(b, 78.0, 20.0, IZS, 30.0, 8.0, "#cfe8f8", "mirror", "z-", 0.14, collide=False)
    sign(b, 78.0, 25.2, IZS, "z-", "TEETH. EYES. BROCHURE.", 16.0, 1.6, VIOLET)
    sign(b, 56.0, 25.4, 105.5, "x-", "CREW ACADEMY", 9.6, 1.6, VIOLET)
    sign(b, 80.0, 24.6, 68.05, "z+", "IN CASE OF PANIC, SMILE", 13.0, 1.8, YELLOW, DARK)
    stamp(b, fx.wardrobe(colour=VIOLET, w=4.4, h=8.0, d=2.4), 75.2, 69.5, y)
    put(b, y, [("cabin", 62.0, 113.6, 2), ("cabin", 68.0, 113.6, 2), ("cabin", 74.0, 113.6, 2),
               ("hats", 58.6, 114.6), ("hats", 98.0, 114.4), ("dress_form", 88.0, 113.6, 2), ("life_vests", 82.4, 90.0, 1),
               ("meal_cart", 83.4, 70.4, 0), ("vanity", 104.0, 114.2, 2),
               ("megaphone", 74.0, 92.0),
        ("podium", 73.4, 100.0, 1), ("fire_extinguisher", 107.6, 108.0, 3), ("wheelie_bin", 58.8, 88.6, 1), ("seat", 62.6, 95.0, 1), ("bag_trolley", 79.0, 70.6, 1)])
    put(b, fl, [("meal_cart", 90.0, 101.6, 0), ("life_vests", 88.2, 76.2, 0), ("neck_pillow", 100.6, 78.6, 2, 1.7), ])


# ================================================================ upstairs
def _food_court(b: ArenaArea) -> None:
    """The food court under the west shell: a noodle bar whose bowls go
    round on a belt like luggage, a doughnut the size of a car, tables over
    the hall."""
    y = L2
    r = rect(-IW, -56.0, ZM + 0.1, IZS)
    tiled(b, r, y, "#ffe0b8", "airport_boomerang", 14.0)
    # the noodle bar: an island, a kitchen in the middle of it, the belt round its top
    cx, cz, hw, hd = -84.0, 94.0, 10.0, 7.6
    for xa, xb, za, zb in ((cx - hw, cx + hw, cz - hd, cz - hd + 2.6), (cx - hw, cx - 3.0, cz + hd - 2.6, cz + hd), (cx + 3.0, cx + hw, cz + hd - 2.6, cz + hd),
                           (cx - hw, cx - hw + 2.6, cz - hd + 2.6, cz + hd - 2.6), (cx + hw - 2.6, cx + hw, cz - hd + 2.6, cz + hd - 2.6)):
        bx(b, xa, xb, y, y + 3.2, za, zb, RED)
        bx(b, xa, xb, y + 3.2, y + 3.4, za, zb, BLACK2)
    for xa, xb, za, zb in ((cx - hw - 0.06, cx + hw + 0.06, cz - hd - 0.06, cz - hd), (cx - hw - 0.06, cx - hw, cz - hd, cz + hd), (cx + hw, cx + hw + 0.06, cz - hd, cz + hd)):
        bx(b, xa, xb, y + 1.0, y + 1.8, za, zb, YELLOW, collide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 3.0, 3.0, CHROME, m="metal"), C(-2.4, 3.0, 0.0, 2.4, 1.4, 2.4, STEEL, m="metal"), C(1.0, 3.0, 0.0, 2.4, 1.4, 2.4, STEEL, m="metal"),
              B(3.2, 3.0, 0.0, 1.2, 0.8, 1.6, WHITE)], cx, cz + 0.4, y)
    # its lanterns and its roof of slats on four red posts
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([cx + sx * (hw - 0.5), y + 5.6, cz + sz * (hd - 0.5)], [0.7, 4.4, 0.7], RED)
    for i in range(7):
        bx(b, cx - hw - 1.0, cx + hw + 1.0, y + 7.8, y + 8.2, cz - hd - 1.0 + i * 2.7, cz - hd + 0.6 + i * 2.7, RED if i % 2 else ORANGE_DARK)
    for sz in (-1, 1):
        flat(b, cx, y + 9.2, cz + sz * (hd + 0.6), 14.0, 2.0, RED, sign_decal("NOODLES (LAST CALL)", RED, YELLOW, 7.0), "z+" if sz > 0 else "z-", 0.3, collide=False)
    for i, x in enumerate((-9.0, -5.4, -1.8, 1.8, 5.4, 9.0)):
        place(b, "bar_stool", cx + x, cz - hd - 1.6, y)
    # the doughnut bar by the front, its sign a rig (airport_doughnut)
    stamp(b, [B(0.0, 0.0, 0.0, 12.0, 3.2, 2.6, PINK), B(0.0, 3.2, 0.0, 12.4, 0.3, 3.0, WHITE), B(0.0, 0.8, 1.32, 11.0, 1.6, 0.06, WHITE,
                                                                                         dec=sign_decal("HOLE FOODS", WHITE, PINK, 6.9))], -68.0, 111.0, y, 2)
    b.cyl([-74.6, y + 4.4, 113.0], [0.8, 8.8, 0.8], CHROME, material="metal")
    # tables: round ones along the glass, four at the rail over the hall
    for i, (x, z) in enumerate(((-105.0, 74.0), (-105.0, 83.0), (-105.0, 104.0), (-105.0, 112.4), (-96.0, 111.0), (-88.0, 111.6), (-62.0, 97.0), (-62.0, 104.0),
                                (-66.0, 74.6), (-76.0, 76.6))):
        c = (ORANGE, TURQ, YELLOW, PINK)[i % 4]
        stamp(b, ap.round_table(WHITE, 3.8), x, z, y)
        for dx, dz, q in ((0.0, 3.0, 2), (0.0, -3.0, 0)) if i % 2 else ((3.0, 0.0, 3), (-3.0, 0.0, 1)):
            stamp(b, ap.tulip_chair(c), x + dx, z + dz, y, q)
    stamp(b, ap.planter(14.0, 2.0), -100.0, 70.0, y)
    put(b, y, [("noodles", -105.0, 74.0, 0, 3.0), ("noodles", -105.0, 104.0, 0, 3.0), ("milkshake", -62.0, 97.0, 0, 3.0),
               ("burger_basket", -62.0, 104.0, 0, 3.0), ("teapot", -88.0, 111.6, 0, 3.0), ("doughnuts", -72.0, 111.0, 2, 3.5), ("doughnuts", -64.6, 111.0, 2, 3.5),
               ("noodles", cx - 6.0, cz + hd - 1.3, 0, 3.4), ("noodles", cx + 6.0, cz + hd - 1.3, 0, 3.4), 
               ("vending", -57.6, 113.6, 3), ("vending", -107.4, 94.0, 1), ("wheelie_bin", -107.4, 98.4, 1), ("palm", -107.0, 89.0), ("case", -101.6, 82.4, 0), ("duffel", -65.0, 100.6, 1),
               ("bag_trolley", -84.0, 71.0, 1), ("payphone", -57.8, 70.2, 0), ("brolly", -94.0, 78.0)])


def _pilots(b: ArenaArea) -> None:
    """The pilots' lounge under the east shell: a runway of a rug, leather,
    a bar on a wing, a globe with a date for every dot on it."""
    y = L2
    r = rect(56.0, IW, ZM + 0.1, IZS)
    tiled(b, r, y, "#8a5a3a", "planks", 14.0)
    openings(b, "z", 56.3, 0.5, ZM + 0.1, BALCONY_Z, y, y + 9.6, WALNUT, [(76.0, 85.0, y, y + 8.6)])
    bx(b, 55.9, 56.8, y + 9.6, y + 10.2, ZM + 0.1, BALCONY_Z, ORANGE)
    trim(b, "z", 56.3, 0.5, 76.0, 85.0, y, y + 8.6, ORANGE, width=0.5)
    # a rug painted like a runway
    slab(b, rect(66.0, 74.0, 74.0, 112.0), y + 0.1, 0.1, "#3a3a48", collide=False)
    for i in range(6):
        slab(b, rect(69.6, 70.4, 76.4 + i * 6.0, 80.0 + i * 6.0), y + 0.16, 0.06, WHITE, collide=False)
    for z in (74.8, 110.4):
        for k in range(4):
            slab(b, rect(66.8 + k * 1.8, 67.8 + k * 1.8, z, z + 1.0), y + 0.16, 0.06, WHITE, collide=False)
    # the bar: an old wing on two engine cowlings
    for z in (80.0, 92.0):
        b.cyl([100.0, y + 1.5, z], [3.4, 3.0, 3.4], STEEL, material="metal")
    bx(b, 97.6, 102.4, y + 3.0, y + 3.5, 74.0, 98.0, CHROME, material="metal")
    bx(b, 97.5, 97.62, y + 3.05, y + 3.45, 74.0, 98.0, ORANGE, collide=False)
    stamp(b, fx.bookcase(10.0, 8.0, 1.8, colour=WALNUT_DARK, seed=3), IW - 1.0, 84.0, y, 3)
    # leather, tables, a billiard table with a world map for baize
    for x, z, w, q, c in ((61.0, 98.0, 9.0, 1, "#8a3a24"), (80.0, 74.0, 9.0, 0, "#8a3a24"), (80.0, 112.0, 9.0, 2, "#2a4a6a")):
        stamp(b, fx.sofa(c, w), x, z, y, q)
    stamp(b, [B(-4.0, 0.0, -2.0, 0.8, 2.6, 0.8, WALNUT_DARK), B(4.0, 0.0, -2.0, 0.8, 2.6, 0.8, WALNUT_DARK), B(-4.0, 0.0, 2.0, 0.8, 2.6, 0.8, WALNUT_DARK),
              B(4.0, 0.0, 2.0, 0.8, 2.6, 0.8, WALNUT_DARK), B(0.0, 2.6, 0.0, 10.0, 0.6, 6.0, WALNUT), B(0.0, 3.2, 0.0, 9.0, 0.06, 5.0, "#2a8a6a")], 84.0, 92.0, y)
    for i, (dx, dz, c) in enumerate(((-2.4, 0.6, RED), (0.4, -1.0, YELLOW), (1.6, 1.2, VIOLET), (3.0, -0.4, ORANGE), (-0.8, 1.6, WHITE))):
        b.sphere([84.0 + dx, y + 3.26 + 0.25, 92.0 + dz], [0.5, 0.5, 0.5], c, collide=False)
    for z in (79.4, 106.6):
        stamp(b, ap.round_table(WALNUT, 3.4, 2.4), 80.0, z, y)
    flat(b, 56.6, y + 5.4, 71.6, 6.0, 5.0, "#ffffff", "airport_map", "x+", 0.2, collide=False)
    sign(b, 56.05, y + 9.9 - 0.35, 80.5, "x-", "PILOTS (REAL ONES)", 8.4, 1.1, VIOLET)
    put(b, y, [("hats", 58.6, 74.6), ("hats", 59.0, 88.6), ("globe", 62.4, 72.0), ("armchair", 62.0, 108.0, 1), ("armchair", 90.0, 76.6, 3),
               ("model_plane", 80.0, 79.4, 1, 2.4), ("cocktail_shaker", 100.0, 78.0, 0, 3.5), ("champagne_bucket", 104.4, 76.4), ("bar_stool", 95.8, 78.0), ("bar_stool", 95.8, 88.0), ("golf_bag", 106.8, 71.6), ("trunk", 92.0, 113.8, 2), ("telescope", 74.4, 114.0, 2), ("coffee_pot", 80.0, 106.6, 0, 2.4),
               ("gramophone", 106.6, 103.0, 3), ("cabin", 72.0, 70.8), ("palm", 107.0, 114.0), ("wheelie_bin", 107.0, 98.0, 3),
               ("flight_case", 98.4, 113.8, 2)])


# ================================================================ the deck
def _deck(b: ArenaArea) -> None:
    """The observation deck on the lounge's roof: telescopes along the rail,
    glass lanterns over the lounge, a corner for jet lag, and round the back
    of it the machinery that keeps everybody cool."""
    y = L2
    # the front rail and the sides', with a step to stand on for the view
    for x0, x1 in ((-W, ATRIUM[0]), (ATRIUM[1], W)):
        bx(b, x0, x1, y, y + 1.0, ZN, ZN + 5.0, "#d8d2e0", studs=True)
    for x in (-W + 0.3, W - 0.3):
        glass_rail(b, "z", x, ZN + 0.2, ZM - 1.4, y)
    # the skylights: glass lanterns you can walk round (and see down through)
    for r in SKYLIGHTS:
        x0, x1, z0, z1 = r
        for a, c, za, zb in ((x0 - 0.8, x1 + 0.8, z0 - 0.8, z0), (x0 - 0.8, x1 + 0.8, z1, z1 + 0.8), (x0 - 0.8, x0, z0, z1), (x1, x1 + 0.8, z0, z1)):
            bx(b, a, c, y, y + 2.2, za, zb, ORANGE)
        bx(b, x0, x1, y + 1.6, y + 1.9, z0, z1, "#c8e8ff", material="glass", alpha=0.35)
        n = int((x1 - x0) // 6.0)
        for i in range(1, n):
            bx(b, x0 + (x1 - x0) * i / n - 0.15, x0 + (x1 - x0) * i / n + 0.15, y + 1.5, y + 2.1, z0, z1, WHITE)
    # the house over the stair from the lounge
    x0, x1, z0, z1 = HOLE_DECK
    for z, holes in ((z0 - 0.4, ()), (z1 + 0.4, ())):
        openings(b, "x", z, 0.8, x0, x1 + 8.0, y, y + 10.0, WHITE, holes)
    bx(b, x0 - 0.8, x0, y, y + 10.0, z0 - 0.8, z1 + 0.8, WHITE)
    openings(b, "z", x1 + 7.6, 0.8, z0, z1, y, y + 10.0, WHITE, [(z0 + 0.3, z1 - 0.3, y, y + 8.8)])
    slab(b, rect(x0 - 1.2, x1 + 8.8, z0 - 1.6, z1 + 1.6), y + 10.8, 0.8, TURQ)
    slab(b, rect(x0 + 2.0, x1 + 4.0, z0 - 0.4, z1 + 0.4), y + 12.2, 1.4, WHITE)
    sign(b, x1 + 8.0, y + 9.4, (z0 + z1) / 2.0, "x+", "LOUNGE", 4.0, 0.9)
    # west: "It is always eight in the morning here": loungers under lamps
    bx(b, -106.0, -86.0, y, y + 0.5, 12.0, 50.0, "#d8a868", studs=True)
    for i, z in enumerate((16.0, 24.0, 32.0, 40.0, 47.0)):
        c = (ORANGE, TURQ, YELLOW, PINK, VIOLET)[i]
        for x, q in ((-101.0, 1), (-91.0, 3)):
            stamp(b, [B(0.0, 0.0, 0.0, 2.6, 0.9, 6.0, WHITE), R(0.0, 0.9, 0.6, 2.5, 0.4, 4.6, c), R(0.0, 1.0, -2.4, 2.5, 1.9, 0.9, c)], x, z, y + 0.5, q)
    for z in (20.0, 36.0):
        b.cyl([-96.0, y + 5.5, z], [0.5, 10.0, 0.5], CHROME, material="metal")
        b.cyl([-96.0, y + 10.7, z], [5.0, 0.6, 5.0], ORANGE)
        b.cyl([-96.0, y + 10.35, z], [4.2, 0.2, 4.2], "#fff6c8", material="neon", collide=False)
    wall_sign(b, -96.0, y + 3.2, 50.6, 16.0, 2.4, sign_decal("JET LAG LAWN: IT IS ALWAYS 8 A.M.", TURQ, "#ffffff", 6.6), "z-", TURQ)
    for x in (-103.0, -89.0):
        b.cyl([x, y + 2.0, 50.7], [0.5, 4.0, 0.5], CHROME, material="metal")
    # the roof garden by the food court's doors
    for x, z, w, d in ((-76.0, 34.0, 14.0, 3.0), (-60.0, 40.0, 3.0, 14.0), (-76.0, 46.0, 14.0, 3.0), (-44.0, 30.0, 10.0, 3.0), (-38.0, 44.0, 3.0, 12.0)):
        stamp(b, ap.planter(max(w, d), min(w, d)), x, z, y, 0 if w > d else 1)
    for x, z in ((-69.0, 40.0), (-50.0, 52.0), (-28.0, 52.0), (-14.0, 40.0), (14.0, 40.0)):
        stamp(b, ap.round_table(WHITE, 3.8), x, z, y)
        b.cyl([x, y + 5.6, z], [0.3, 5.2, 0.3], CHROME)
        b.cone([x, y + 8.6, z], [8.0, 1.8, 8.0], (ORANGE, TURQ)[int(abs(x)) % 2], collide=False)
        for dx, q in ((3.0, 3), (-3.0, 1)):
            stamp(b, ap.tulip_chair(YELLOW if x < -30 else PINK), x + dx, z, y, q)
    # the machinery: a maze of it, east
    for x, z, w, q in ((72.0, 8.0, 9.0, 0), (72.0, 20.0, 9.0, 0), (88.0, 8.0, 9.0, 1), (98.0, 22.0, 9.0, 1), (86.0, 22.0, 8.0, 0), (100.0, 8.0, 8.0, 1), (62.0, 50.0, 9.0, 0),
                       (76.0, 48.0, 9.0, 1), (92.0, 50.0, 10.0, 0), (100.0, 38.0, 8.0, 1)):
        stamp(b, ap.ac_unit(w), x, z, y, q)
    for x0, x1, z0, z1, h in ((76.6, 83.6, 6.4, 9.6, 3.0), (66.0, 68.0, 23.0, 30.2, 2.0), (80.6, 87.0, 49.0, 51.0, 3.2)):
        bx(b, x0, x1, y + h - 1.4, y + h, z0, z1, CHROME, material="metal")
    b.cyl([54.0, y + 5.0, 42.0], [11.0, 10.0, 11.0], "#a86ad0")
    b.cone([54.0, y + 11.6, 42.0], [12.0, 3.2, 12.0], VIOLET_DARK)
    b.cyl([54.0, y + 3.0, 42.0], [11.4, 0.6, 11.4], ORANGE, collide=False)
    b.cyl([54.0, y + 7.6, 42.0], [11.4, 0.6, 11.4], ORANGE, collide=False)
    for x in (-24.0, 24.0):
        b.box([x, y + 0.9, 26.0], [6.0, 1.8, 2.4], WHITE)
        b.box([x, y + 2.0, 26.0], [6.4, 0.4, 2.8], ORANGE)
    put(b, y + 1.0, [("viewer", -36.0, ZN + 2.6, 2), ("viewer", -70.0, ZN + 2.6, 2), ("viewer", 36.0, ZN + 2.6, 2), ("viewer", 78.0, ZN + 2.6, 2), ("telescope", -43.0, ZN + 2.4, 2),
                     ("telescope", 44.0, ZN + 2.4, 2), ("palm", -106.6, ZN + 2.2), ])
    put(b, y, [("palm", -34.0, 24.6), ("palm", 34.0, 24.6), ("seat", -8.0, 25.0, 2), ("seat", 5.0, 25.0, 2), ("wheelie_bin", 18.0, 25.0, 2), ("noodles", -50.0, 52.0, 0, 3.0), ("milkshake", -28.0, 52.0, 0, 3.0),
               ("toolbox", 90.6, 15.0), ("oxygen_tank", 86.0, 43.0), ("satellite_model", 106.0, 14.8, 3), ("beacon", 106.0, 30.0), ("model_plane", -14.0, 40.0, 0, 3.0),
               ("brolly", -76.0, 40.0), ("case", -46.0, 44.0, 0), ("wheelie_bin", -41.0, 47.4, 1), ("lawn_flamingo", -106.8, 54.0),
               ("flight_case", 106.0, 46.0, 3), ("golf_bag", -84.0, 52.0), ("neck_pillow", -101.2, 24.2, 1, 1.8),
               ])


# ================================================================ downstairs: reclaim and the dock
CAROUSELS = [rect(-78.0, -48.0, 22.0, 33.0), rect(-78.0, -48.0, 46.0, 57.0)]


def _reclaim(b: ArenaArea) -> None:
    """Arrivals: two carousels, a wall of welcome, customs, the way down to
    the tunnel."""
    r = RECLAIM
    for piece in carve(r, [TUN_DOWN]):
        tiled(b, piece, 0.0, "#d8eef0", "airport_terrazzo", 17.0)
    paint(b, "x", r[3], -1, r[0], r[1], 0.0, C0, TURQ, [(-48.8, -41.2, -1.0, 11.0)])
    paint(b, "z", r[0], 1, r[2], r[3] - 0.05, 0.0, C0, ORANGE, [(48.2, 62.8, -1.0, 11.4)])
    paint(b, "z", r[1], -1, r[2], r[3] - 0.05, 0.0, C0, "#a8dcd8", [(39.2, 49.8, -1.0, 10.8)])
    paint(b, "x", r[2], 1, r[0] + 0.05, r[1] - 0.05, 0.0, C0, "#a8dcd8", [(-62.8, -51.2, -1.0, 10.8)])
    for x0, x1, z0, z1 in CAROUSELS:
        # a sloping hood in the middle, plates round it (what turns is a rig)
        bx(b, x0, x1, 0.0, 1.2, z0, z1, STEEL, material="metal")
        bx(b, x0 + 0.3, x1 - 0.3, 1.2, 1.4, z0 + 0.3, z1 - 0.3, "#24242e")
        bx(b, x0 + 3.6, x1 - 3.6, 1.4, 2.8, z0 + 3.6, z1 - 3.6, WHITE)
        bx(b, x0 + 4.4, x1 - 4.4, 2.8, 3.4, z0 + 4.4, z1 - 4.4, ORANGE)
        zm = (z0 + z1) / 2.0
        bx(b, x0 + 9.0, x1 - 9.0, 3.4, 6.2, zm - 0.4, zm + 0.4, BLACK2)
        for f, dz in (("z+", 0.4), ("z-", -0.4)):
            flat(b, (x0 + x1) / 2.0, 4.8, zm + dz, 11.0, 2.2, BLACK2, sign_decal("FLIGHT 13: ANY MINUTE", BLACK2, YELLOW, 5.0), f, 0.1, collide=False)
        for x in (x0 + 0.2, x1 - 0.2):
            bx(b, x - 0.25, x + 0.25, 0.0, 1.5, z0 - 0.1, z1 + 0.1, YELLOW)
    for x, z in ((-40.0, 26.0), (-82.0, 40.0), (-60.0, 40.0), (-82.0, 62.0)):
        column(b, x, z, 0.0, C0)
    # where the helter-skelter lands: a plinth, and the heap of what has come down it
    cx, cz = CHUTE
    bx(b, cx - 4.6, cx + 4.6, 0.0, 2.2, cz - 4.6, cz + 4.6, STEEL, material="metal")
    bx(b, cx - 4.8, cx + 4.8, 2.2, 2.5, cz - 4.8, cz + 4.8, ORANGE)
    stack(b, rect(cx - 5.0, cx - 0.6, cz + 4.9, cz + 7.6), 0.0, 3.2, 51)
    downlights(b, rect(-84.0, -36.0, 16.0, 66.0), C0, 11.0)
    downlights(b, rect(-108.0, -86.0, 44.0, 66.0), C0, 10.0)
    # customs: green, red, and a third thing
    for i, (z, c, text) in enumerate(((46.0, "#2a9a4a", "NOTHING TO DECLARE"), (55.6, RED, "SOMETHING"), (65.2, VIOLET, "AN EMU"))):
        if i:
            hung(b, -92.0, z - 4.8, C0, 0.6, "x+", text, 7.4, 1.6, c, "#ffffff")
    for z in (45.4, 64.6):
        stamp(b, fx.table(3.0, 7.0, top=STEEL, legs=DARK), -92.0, z - (0.0 if z < 60 else 1.6), 0.0)
    sign(b, -62.0, 11.0, r[3] - 0.05, "z-", "WELCOME TO HERE", 22.0, 3.0, ORANGE)
    sign(b, -97.0, 10.6, r[2] + 0.05, "z+", "HANGAR + TUNNEL  (MIND THE COLOURS)", 18.0, 2.0, VIOLET, "#ffd0f0")
    sign(b, r[1] - 0.05, 11.6, 44.5, "x-", "NO", 3.0, 1.5, RED)
    poster(b, -72.0, 6.2, r[2] + 0.05, "z+", "airport_post_here", 4.6, 6.2)
    # two suitcases that have each other's name tags, on a stand to themselves
    bx(b, -61.0, -52.6, 0.0, 0.9, 37.6, 41.6, WHITE)
    for x, c, text in ((-58.9, TURQ, "MINE IS THE ORANGE ONE"), (-54.7, ORANGE, "MINE IS THE BLUE ONE")):
        bx(b, x - 1.5, x + 1.5, 0.9, 4.4, 39.0, 40.3, c)
        for dx in (-0.9, 0.9):
            bx(b, x + dx - 0.16, x + dx + 0.16, 0.9, 4.46, 38.94, 40.36, WALNUT_DARK, collide=False)
        bx(b, x - 0.6, x + 0.6, 4.4, 4.9, 39.5, 39.8, BLACK2)
        for f, z in (("z+", 40.36), ("z-", 38.94)):
            flat(b, x, 2.5, z, 2.5, 1.5, CREAM, sign_decal(text, CREAM, BLACK2, 1.7), f, 0.08, collide=False)
    poster(b, -44.0, 6.2, r[2] + 0.05, "z+", "airport_post_paris", 4.6, 6.2)
    put(b, 0.0, [("bag_trolley", -44.0, 20.0, 1), ("bag_trolley", -83.4, 50.0, 0), ("bag_trolley", -38.0, 34.0, 3), ("case", -66.0, 39.6, 0),
                 ("cello", -46.0, 38.4, 0), ("duffel", -66.0, 36.0, 0), ("surfboard", -36.2, 37.0, 3), ("golf_bag", -52.6, 60.6),
                 ("trunk", -80.0, 17.0, 0), ("trunk", -80.0, 17.0, 1, 2.0), ("wheelie_bin", -36.4, 16.4, 3), ("vending", -36.2, 62.4, 3), ("palm", -106.6, 46.0), ("tray", -92.0, 44.0, 1, 3.0), ("cat_carrier", -92.0, 65.0, 1, 3.0),
                 ("emu_crate", -101.0, 44.4, 0), ("podium", -100.6, 56.0, 3), ("payphone", -38.0, 65.4, 2), ("seat", -52.0, 64.8, 2), ("seat", -58.8, 64.8, 2), ("scales", -84.0, 57.6, 1), ])


def _dock(b: ArenaArea) -> None:
    """The loading dock under the lounge's west end: trains of carts, and
    the stair to the vault coming up in the middle of it."""
    for piece in carve(DOCK, [grow2(rect(-42.0, -34.0, 0.0, 7.0), 0.05)]):
        tiled(b, piece, 0.0, "#8a88a0", "airport_slab", 18.0)
    paint(b, "x", DOCK[3], -1, DOCK[0], DOCK[1], 0.0, 4.0, YELLOW, [(-62.8, -51.2, -1.0, 10.8)])
    stamp(b, ap.tug(ORANGE), -98.0, 5.0, 0.0, 1)
    for i, x in enumerate((-88.6, -79.6, -70.6)):
        stamp(b, ap.dolly(), x, 5.0, 0.0, 1)
        stack(b, rect(x - 2.8, x + 2.8, 3.4, 6.6), 1.4, (3.4, 2.0, 4.0)[i], 20 + i)
    for x in (-90.0, -74.0, -58.0):
        column(b, x, -0.6, 0.0, C0, d=2.0, foot=YELLOW)
    downlights(b, DOCK, C0, 12.0)
    sign(b, -80.0, 8.4, 13.65, "z-", "MIND YOUR BACKS. AND YOUR BAGS.", 20.0, 2.0, YELLOW, DARK)
    put(b, 0.0, [("wheelie_bin", -106.6, 11.6, 1), ("chock", -94.0, 2.0, 1), ("traffic_cone", -107.0, -2.8),
                 ("mail_sack", -64.0, 11.4), ("mail_sack", -65.2, 9.2), ("flight_case", -48.0, 11.6, 2), ("bag_trolley", -44.6, 11.4, 1), ("wand", -50.6, -2.6),
                 ("emu_crate", -47.0, -1.8, 2), ("fuel_can", -70.4, 11.8), ])


# ================================================================ downstairs: the baggage hall
CAGE = rect(78.0, IW, 40.0, 52.0)
LOOP = rect(-6.0, 40.0, 22.0, 46.0)           # the sorting belt's middle line


def _baggage(b: ArenaArea) -> None:
    """Where bags find out where they are going: the foot of the helter-
    skelter, a loop of belt climbing over itself, chutes with their towns
    over them, and a cage of what nobody came for."""
    for piece in carve(BAGGAGE, [grow2(rect(-34.0, -20.0, 0.0, 7.0), 0.05)]):
        tiled(b, piece, 0.0, "#7a7894", "airport_slab", 20.0)
    paint(b, "x", BAGGAGE[3], -1, BAGGAGE[0], BAGGAGE[1], 0.0, 5.0, ORANGE, [(41.2, 48.8, -1.0, 11.0)])
    paint(b, "x", BAGGAGE[3], -1, BAGGAGE[0], BAGGAGE[1], 5.0, 6.0, WHITE, [(41.2, 48.8, -1.0, 11.0)])
    # a yellow road down the middle for the tugs
    for z in (8.4, 17.6):
        slab(b, rect(-18.0, IW - 0.4, z - 0.2, z + 0.2), 0.08, 0.06, YELLOW, collide=False)
    for x in (-10.0, 27.0, 55.0, 80.0):
        for z in (6.0, 20.0) if x != 27.0 else (6.0,):
            column(b, x, z, 0.0, C0, foot=YELLOW)
    for x in (56.0, 72.0):
        column(b, x, 50.0, 0.0, C0, foot=YELLOW)
    # ---- the loop: a bed on legs, low along the front, climbing to go over the back
    x0, x1, z0, z1 = LOOP
    hw = 1.9
    def bed(xa: float, xb: float, za: float, zb: float, top: float) -> None:
        bx(b, xa, xb, top - 0.9, top, za, zb, STEEL, material="metal")
        bx(b, xa + 0.25, xb - 0.25, top, top + 0.1, za + 0.25, zb - 0.25, "#1c1c26")
    bed(x0 - hw, x1 + hw, z1 - hw, z1 + hw, 3.0)
    for x in (x0 + 4.0, (x0 + x1) / 2.0, x1 - 4.0):
        bx(b, x - 0.4, x + 0.4, 0.0, 2.1, z1 - hw + 0.4, z1 + hw - 0.4, YELLOW)
    bed(x0 - hw, x1 + hw, z0 - hw, z0 + hw, 9.4)
    for x in (x0 - hw + 0.6, x0 + 14.0, x1 - 14.0, x1 + hw - 0.6):
        bx(b, x - 0.4, x + 0.4, 0.0, 8.5, z0 - 0.4, z0 + 0.4, YELLOW)
    # its two slopes, along z at either end
    for x in (x0, x1):
        length = math.hypot(z1 - z0 - 2 * hw, 6.4)
        ang = math.atan2(6.4, z1 - z0 - 2 * hw)
        b.box([x, 5.75, (z0 + z1) / 2.0], [2 * hw, 0.9, length + 0.3], STEEL, r=[ang, 0.0, 0.0], collide=False, material="metal")
        b.box([x, 6.24, (z0 + z1) / 2.0], [2 * hw - 0.5, 0.12, length], "#1c1c26", r=[ang, 0.0, 0.0], collide=False)
        for dx in (-hw, hw):
            b.box([x + dx, 6.3, (z0 + z1) / 2.0], [0.24, 1.0, length + 0.3], ORANGE, r=[ang, 0.0, 0.0], collide=False)
        n = 8
        for i in range(n):
            za = z1 - hw - (z1 - z0 - 2 * hw) * (i + 1) / n
            zb = z1 - hw - (z1 - z0 - 2 * hw) * i / n
            top = 3.0 + 6.4 * (i + 0.5) / n
            unseen(b, rect(x - hw, x + hw, za, zb), top - 1.4, top)
    for z, lo, hi, h in ((z1 + hw - 0.1, x0 - hw, x1 + hw, 3.0), (z0 + hw - 0.1, x0 - hw, x1 + hw, 9.4), (z0 - hw + 0.1, x0 - hw, x1 + hw, 9.4)):
        bx(b, lo, hi, h, h + 0.7, z - 0.12, z + 0.12, ORANGE)
    # ---- the chutes: four slides off the high belt to the front, a town over each
    for i, (town, c) in enumerate((("HERE", ORANGE), ("THERE", TURQ), ("ELSEWHERE", YELLOW), ("HOME", PINK))):
        x = -0.6 + i * 12.0
        ang = math.atan2(7.2, 8.0)
        b.box([x, 5.0, z0 + 6.3], [4.0, 0.4, math.hypot(7.2, 8.0)], CHROME, r=[ang, 0.0, 0.0], collide=False, material="metal")
        for dx in (-2.0, 2.0):
            b.box([x + dx, 5.5, z0 + 6.3], [0.24, 1.0, math.hypot(7.2, 8.0)], c, r=[ang, 0.0, 0.0], collide=False)
        for k in range(5):
            top = 8.4 - 1.5 * k
            unseen(b, rect(x - 2.1, x + 2.1, z0 + hw + 1.65 * k, z0 + hw + 1.65 * (k + 1)), max(0.0, top - 3.0) if k < 3 else 0.0, top)
        bx(b, x - 2.2, x + 2.2, 0.0, 1.3, z0 + 10.2, z0 + 12.6, c)
        flat(b, x, 11.0, z0 + hw + 0.1, 5.4, 1.5, c, sign_decal(town, c, DARK if i == 2 else "#ffffff", 3.6), "z+", 0.2, collide=False)
        bx(b, x - 0.14, x + 0.14, 11.7, C0, z0 + hw + 0.12, z0 + hw + 0.3, STEEL, collide=False)
    downlights(b, rect(-32.0, 108.0, -4.0, 66.0), C0, 14.0, skip=[rect(x0, x1, z0 - 3, z0 + 3)])
    # ---- stacks: a lane of them along the south side, another in the east
    for r, seed, h in ((rect(-30.0, -24.6, 52.0, 65.0), 11, 6.4), (rect(-18.4, -13.0, 50.0, 65.0), 12, 5.4), (rect(56.0, 68.0, 60.0, 65.4), 13, 7.0),
                       (rect(56.0, 61.4, 26.0, 40.0), 14, 6.0), (rect(68.0, 73.4, 26.0, 36.0), 15, 5.2), (rect(-32.0, -26.6, 22.0, 34.0), 16, 5.6)):
        stack(b, r, 0.0, h, seed)
    # a train of carts on the road
    stamp(b, ap.tug(TURQ), 14.0, 13.0, 0.0, 1)
    for i, x in enumerate((4.4, -4.6)):
        stamp(b, ap.dolly(), x, 13.0, 0.0, 1)
        stack(b, rect(x - 2.8, x + 2.8, 11.4, 14.6), 1.4, (2.0, 3.6)[i], 30 + i)
    sign(b, 20.0, 9.2, BAGGAGE[3] - 0.05, "z-", "HANDLE WITH CARE  (WE DO)", 26.0, 2.6, YELLOW, DARK)
    _cage(b)
    put(b, 0.0, [("case", -9.0, 32.0, 1), ("case", 45.0, 30.6, 0), ("cabin", 46.0, 34.0, 1), ("trunk", 6.0, 38.4, 0), ("duffel", 28.6, 39.0, 0), ("vanity", 12.0, 38.8, 0),
                 ("cello", 48.4, 44.6, 1), ("golf_bag", 50.0, 41.0), ("surfboard", 52.6, 63.8, 3), ("flight_case", 34.0, 51.4, 0), ("emu_crate", 24.0, 53.6, 0),
                 ("bag_trolley", 20.4, 62.0, 1), ("scales", 30.0, 64.0, 2), ("mail_sack", -8.6, 60.6), ("mail_sack", -6.0, 62.0, 1), ("tray", -10.0, 54.0, 0), ("wheelie_bin", -31.0, 17.0, 1), ("chock", 82.4, 2.6, 1), ("wand", -28.0, 49.0),
                 ("fire_extinguisher", 77.0, 38.6, 3), ("cat_carrier", 64.6, 30.0, 1), ("spare_tyre", 104.0, 4.0), ("locker", 74.8, 64.8, 2), ])
    put(b, 3.1, [("cabin", 4.0, z1, 1), ("case", 32.0, z1, 0)])


def _cage(b: ArenaArea) -> None:
    """Lost Property: a cage of wire, shelves of everything, a hatch with a
    bell on it.  And the film store beside it, lined with lead."""
    x0, x1, z0, z1 = CAGE
    def mesh(axis: str, at: float, lo: float, hi: float, y0: float = 0.0, y1: float = 11.0) -> None:
        if axis == "x":
            bx(b, lo, hi, y0, y1, at - 0.12, at + 0.12, "#c8d0dc", material="metal", alpha=0.3)
        else:
            bx(b, at - 0.12, at + 0.12, y0, y1, lo, hi, "#c8d0dc", material="metal", alpha=0.3)
    mesh("x", z0, x0 + 9.0, x1)
    mesh("x", z0, x0, x0 + 9.0, 9.0)
    mesh("z", x0, z0, z1)
    for x in (x0, x0 + 9.0, x0 + 20.0, x1 - 0.3):
        bx(b, x - 0.3, x + 0.3, 0.0, 11.4, z0 - 0.3, z0 + 0.3, YELLOW)
    bx(b, x0 - 0.3, x0 + 0.3, 0.0, 11.4, z1 - 0.6, z1, YELLOW)
    bx(b, x0 + 0.3, x1, 11.0, 11.4, z0 - 0.3, z0 + 0.3, YELLOW)
    bx(b, x0, x1, 0.0, C0, z1, z1 + 0.6, "#a8a0b8")
    flat(b, x0 + 16.0, 9.4, z0 - 0.12, 13.0, 1.9, YELLOW, sign_decal("LOST PROPERTY", YELLOW, DARK, 6.8), "z-", 0.2, collide=False)
    tops = fx.shelf_tops(2, 3.6)
    for x in (91.0, 102.0):
        stamp(b, fx.shelf_unit(9.0, 2, d=2.4, colour=STEEL, gap=3.6), x, z1 - 1.4, 0.0, 2)
    for x, k, key in ((91.0, 0, "diving_helmet"), (94.0, 0, "trophy"), (88.4, 1, "yorick_skull"), (91.2, 1, "ship_bottle"), (93.8, 1, "top_hat"),
                      (99.0, 0, "toy_robot"), (102.0, 0, "typewriter"), (102.0, 1, "crystal_ball")):
        place(b, key, x, z1 - 1.5, tops[k], 2)
    put(b, 0.0, [("armour", 80.6, 50.4, 2), ("umbrella_stand", 80.0, 46.6, 1), ("brolly", 82.0, 44.4), ("surfboard", 96.6, 41.6), ("rocking_horse", 104.6, 43.6, 3),
                 ("cello", 100.6, 41.6), ("oars", 107.4, 46.4, 3), ("case", 93.4, 44.2, 1)])


def _film_store(b: ArenaArea) -> None:
    """A strongroom for passengers' films, under the staff stairs' landing:
    the X-ray cannot see into it."""
    x0, x1, z0, z1 = 88.0, 100.0, 20.0, 34.0
    openings(b, "z", x0 + 0.5, 1.0, z0, z1, 0.0, 10.4, LEAD, [(24.0, 30.4, 0.0, 8.8)])
    bx(b, x1 - 1.0, x1, 0.0, 10.4, z0, z1, LEAD)
    for z in (z0 + 0.5, z1 - 0.5):
        bx(b, x0 + 1.0, x1 - 1.0, 0.0, 10.4, z - 0.5, z + 0.5, LEAD)
    slab(b, rect(x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 0.4), 11.2, 0.8, "#4a5060")
    trim(b, "z", x0 + 0.5, 1.0, 24.0, 30.4, 0.0, 8.8, YELLOW, width=0.5)
    flat(b, x0, 5.4, 21.9, 2.6, 2.6, YELLOW, "airport_trefoil", "x-", 0.14, collide=False)
    flat(b, x0, 9.9, 27.2, 8.0, 0.9, YELLOW, sign_decal("FILM STORE: LEAD-LINED", YELLOW, DARK, 8.9), "x-", 0.14, collide=False)
    covering(b, rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), 0.0, "#4a5060")
    b.cyl([94.0, 10.3, 27.0], [2.4, 0.24, 2.4], "#ff8a7a", material="neon", collide=False)
    stamp(b, fx.shelf_unit(10.0, 2, d=2.0, colour=STEEL), x1 - 2.2, 27.0, 0.0, 3)
    tops = fx.shelf_tops(2)
    for z, k, key in ((24.0, 0, "hatbox"), (27.0, 0, "tray"), (30.0, 0, "vanity"), (27.4, 1, "hatbox")):
        place(b, key, x1 - 2.2, z, tops[k], 3)
    put(b, 0.0, [("flight_case", 91.0, 22.4, 0), ("wheelie_bin", 90.6, 32.0, 1)])


# ================================================================ moving things
HALF_TURN = math.pi
QUARTER = math.pi / 2.0


def _rigs(b: ArenaArea) -> None:
    """Everything that moves (static/js/worlds/prop_panic/airport.js)."""
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="rain", wind=[0.6, 0.4], sound="pp_ap_rain")
    rig(b, "pp_clouds", 0.0, 0.0, -60.0, n=12, span=900.0, h=190.0, colour="#c88ab8", a=0.5, speed=5.0)
    # ---- the hall
    rig(b, "airport_board", 0.0, 32.0, 80.02, w=35.6, h=10.2)
    rig(b, "airport_globe", 0.0, L1 - 2.4 + 3.2, 95.0, r=3.3)
    for x, z, drop in ((-24.0, 98.0, 15.0), (24.0, 98.0, 15.0), (-13.0, 110.0, 20.0), (13.0, 110.0, 20.0)):
        rig(b, "airport_sputnik", x, shell_y(x, z) - 0.8, z, drop=drop, s=1.25)
    for x, names in ((-28.6, [["HERE", 0.0], ["RED CENTRE", 9.5], ["HOLLOWMERE", 1.2, -1]]),
                     (28.6, [["PLUNDER BAY", 16.3], ["THE ORBITAL", 5.1, 0], ["ELSEWHERE", 13.0]])):
        rig(b, "airport_clocks", x, 21.8, ZM + 0.26, names=names, gap=3.8)
    for s in (-1, 1):
        rig(b, "airport_bags", s * 38.0, 20.0, 80.0, gap=5.4, v=3.4, seed=s + 3,
            line_path=[(s * 38.0, L1 + 1.14, 109.4), (s * 38.0, L1 + 1.14, 80.0), (s * 38.0, L1 + 7.6, 66.9)])
    rig(b, "airport_checkin", 0.0, L1, 95.0,
        clerks_xz=[[s * 33.0, 83.0 + 8.0 * i, -s * QUARTER] for s in (-1, 1) for i in range(4)],
        queue_xz=[[-26.4, 83.0, -QUARTER], [-21.4, 83.6, -QUARTER], [-20.4, 90.6, HALF_TURN], [26.4, 91.0, QUARTER],
                  [21.6, 91.6, QUARTER], [20.6, 86.0, 0.0]])
    rig(b, "airport_polisher", 0.0, L1, 95.0,
        round_path=[(-21.6, L1, 79.0), (-21.6, L1, 110.6), (21.6, L1, 110.6), (21.6, L1, 79.0), (7.0, L1, 82.4), (-7.0, L1, 82.4)])
    rig(b, "airport_late", 0.0, L1, 40.0,
        run_path=[(28.0, L1, 131.0), (10.5, L1, 121.0), (10.5, L1, 112.0), (22.4, L1, 106.0), (22.4, L1, 82.0), (16.0, L1, 72.0),
                  (16.0, L1, 42.0), (4.0, L1, 29.0), (4.0, L1, 20.0), (-6.0, L1, 9.0), (-24.0, L1, 4.0), (-34.0, L1, -3.0), (-34.0, L1, -7.0),
                  (-34.0, MAIN, -31.0), (-34.0, MAIN, -40.0), (-9.0, MAIN, -40.0)])
    rig(b, "airport_crew", 0.0, L1, 60.0,
        walk_path=[(-30.0, L1, 131.0), (-10.5, L1, 124.0), (-10.5, L1, 111.0), (-21.0, L1, 104.0), (-21.0, L1, 80.0), (-16.0, L1, 72.0), (-16.0, L1, 42.0),
                   (-2.0, L1, 28.0), (-2.0, L1, 21.0), (14.0, L1, 8.0), (34.0, L1, 1.0), (34.0, L1, -7.0), (34.0, MAIN, -31.0), (34.0, MAIN, -52.0), (6.0, MAIN, -52.0)])
    # ---- security, the shops
    rig(b, "airport_arches", 0.0, L1, 56.0, at_xz=[[-16.0, 56.0], [0.0, 56.0], [16.0, 56.0]])
    rig(b, "airport_officers", 0.0, L1, 52.0, at_xz=[[-11.2, 53.0, -0.6], [4.4, 50.6, 0.3], [20.6, 52.0, -0.5]])
    rig(b, "airport_scanner", 31.6, L1 + 4.2, 53.96, n=3)
    rig(b, "airport_bags", -8.0, L1 + 2.8, 56.0, line_path=[(-8.0, L1 + 2.7, 63.4), (-8.0, L1 + 2.7, 48.6)], gap=4.8, v=1.6, seed=8)
    rig(b, "airport_bags", 8.0, L1 + 2.8, 56.0, line_path=[(8.0, L1 + 2.7, 63.4), (8.0, L1 + 2.7, 48.6)], gap=5.6, v=1.3, seed=9)
    rig(b, "airport_spritz", -94.0, L1, 51.0, yaw=0.4)
    # the belt over duty free, down the helter-skelter and on to the heap in reclaim
    cx, cz = CHUTE
    way = [(-38.0, L1 + 7.0, 66.9), (-38.0, L1 + 7.0, 62.4), (cx, L1 + 7.0, 59.6)]
    for i in range(45):
        a = -QUARTER + 2.75 * math.tau * i / 44.0
        way.append((cx + math.cos(a) * 3.1, 20.7 - 17.0 * i / 44.0, cz - math.sin(a) * 3.1))
    way.append((cx - 3.1, 3.2, cz + 5.6))
    rig(b, "airport_bags", cx, 12.0, cz, line_path=way, gap=4.6, v=6.0, seed=21)
    # ---- the lounge
    rig(b, "airport_walkway", 0.0, L1, 32.8, belt_rect=list(WALKWAY), along="x", v=-5.0, riders=4)
    at, yaws = [], []
    for x, z, n, q, which in ((-20.0, 12.0, 5, 2, (0, 3)), (-20.0, 17.0, 5, 0, (1, 2)), (18.0, 12.0, 5, 2, (1, 4)), (18.0, 17.0, 5, 0, (2,)), (14.0, 24.4, 6, 2, (0, 5)),
                              (-22.0, 24.4, 6, 2, (4,)), (54.0, 6.0, 5, 2, (2,)), (76.0, 12.0, 4, 2, (1,)), (-92.0, 15.0, 5, 2, (3,))):
        for i in which:
            dx = (-n / 2.0 + i + 0.5) * 2.3
            at.append((x - dx if q else x + dx, L1, z))
            yaws.append(HALF_TURN if q else 0.0)
    rig(b, "airport_waiting", -10.0, L1, 14.0, at_path=at, yaws=yaws, seed=1)
    rig(b, "airport_sleeper", -96.6, L1, 20.0, yaw=0.0)
    rig(b, "airport_birds", 6.0, L1, 10.0, bird="pigeon", n=6, r=12.0, alt=7.0)
    rig(b, "airport_birds", 0.0, L1, 96.0, bird="pigeon", n=5, alt=12.0,
        perch_path=[(-30.0, 23.4, 83.0), (30.0, 23.4, 91.0), (4.0, 38.2, 79.4), (-9.0, 38.2, 79.4), (-20.6, L1, 96.0)])
    # the rain on the glass
    rig(b, "airport_window", 0.0, 24.0, ZS + 0.3, thick=0.7, panes_path=[(-55.0, 15.0, ZS + 0.12), (55.0, 41.0, ZS + 0.12)])
    rig(b, "airport_window", 0.0, 24.0, ZN, thick=1.1, panes_path=[
        (-29.0, 15.0, ZN + 0.3), (29.0, 42.0, ZN + 0.3), (-108.0, 15.0, ZN + 0.3), (-63.0, 26.0, ZN + 0.3), (39.0, 15.0, ZN + 0.3), (108.0, 26.0, ZN + 0.3)])
    # ---- upstairs, next door
    rig(b, "airport_cooks", -84.0, L2, 92.6, yaw=HALF_TURN, pot_p=(-86.4, L2 + 4.6, 94.4), baker_p=(-68.0, L2, 113.6), bakeryaw=HALF_TURN)
    rig(b, "airport_doughnut", -74.6, L2 + 11.6, 113.0)
    tables = [(-102.0, 74.0, 3), (-108.0 + 0.0, 74.0, 1), (-88.0, 114.6, 2), (-62.0, 107.0, 2), (-76.0, 73.6, 0)]
    rig(b, "airport_waiting", -84.0, L2, 92.0, at_path=[(x, L2, z) for x, z, _ in tables], yaws=[0.0 if q == 0 else HALF_TURN if q == 2 else QUARTER if q == 1 else -QUARTER for _, _, q in tables],
        seats=[1.8] * len(tables), seed=3)
    rig(b, "airport_academy", 68.0, L1, 98.0, yaw=0.0, n=4)
    rig(b, "airport_fans", 84.0, L2, 26.0, at_path=[(x, L2 + 5.2, z) for x, z in (
        (72.0, 8.0), (72.0, 20.0), (88.0, 8.0), (98.0, 22.0), (86.0, 22.0), (100.0, 8.0), (62.0, 50.0), (76.0, 48.0), (92.0, 50.0), (100.0, 38.0))])
    for x, z in ((60.0, 55.0), (76.0, 55.6)):
        rig(b, "pp_smoke", x, L2 + 5.4, z - 5.0, colour="#f0e8ff", n=7, rise=2.0, size=2.4, a=0.34)
    # ---- downstairs
    for x0, x1, z0, z1 in CAROUSELS:
        r = rect(x0 + 1.9, x1 - 1.9, z0 + 1.9, z1 - 1.9)
        rig(b, "airport_bags", (x0 + x1) / 2.0, 1.4, (z0 + z1) / 2.0, loop=1, gap=5.2, v=2.6, seed=int(z0), miss=0.3,
            line_path=[(r[0] + 1.0, 1.4, r[2]), (r[1] - 1.0, 1.4, r[2]), (r[1], 1.4, r[2] + 1.0), (r[1], 1.4, r[3] - 1.0), (r[1] - 1.0, 1.4, r[3]), (r[0] + 1.0, 1.4, r[3]),
                       (r[0], 1.4, r[3] - 1.0), (r[0], 1.4, r[2] + 1.0)])
    x0, x1, z0, z1 = LOOP
    rig(b, "airport_bags", (x0 + x1) / 2.0, 6.0, (z0 + z1) / 2.0, loop=1, gap=5.0, v=5.0, seed=5, miss=0.2,
        line_path=[(x0, 3.1, z1), (x1, 3.1, z1), (x1, 9.5, z0), (x0, 9.5, z0)])
    for i in range(4):
        x = -0.6 + i * 12.0
        rig(b, "airport_bags", x, 5.0, z0 + 6.0, gap=14.0, v=7.0, seed=40 + i, miss=0.45, line_path=[(x, 9.5, z0), (x, 8.9, z0 + 2.2), (x, 1.4, z0 + 11.0)])
    rig(b, "airport_neon", -97.0, UC, -29.0, roof_rect=[TUNNEL[0] + 1.0, TUNNEL[1] - 1.0, TUN_UP[3] + 1.0, TUN_DOWN[2] - 1.0])
    for x0, x1, v in ((-106.9, -101.2, 5.0), (-92.8, -87.1, -5.0)):
        for z0, z1 in ((-76.0, -27.0), (-11.0, 16.0)):
            rig(b, "airport_walkway", (x0 + x1) / 2.0, UG, (z0 + z1) / 2.0, belt_rect=[x0, x1, z0, z1], along="z", v=v, riders=1 if z0 < -50 else 0)
    # ---- aboard
    rig(b, "airport_jumbo", 0.0, 20.0, -60.0, fans_path=[(s * x, y, z + 6.9) for x, z, y in ((30.0, -75.0, 9.6), (49.0, -87.0, 11.4)) for s in (-1, 1)], lamp_p=(0.0, 40.2, -50.0),
        tips_path=[(66.8, 19.6, -109.0), (-66.8, 19.6, -109.0)], eyes_p=(0.0, 33.8, HUMP_Z[1]))
    rig(b, "airport_cinema", 0.0, MAIN + 4.8, -64.2, yaw=HALF_TURN)
    rig(b, "airport_waiting", 0.0, MAIN, -80.0, at_path=[(-9.4, MAIN, -68.6), (1.35, MAIN, -73.0), (9.4, MAIN, -90.0), (-1.35, MAIN, -94.4), (-9.4, MAIN, -102.6), (1.35, MAIN, -102.6), (-3.6, MAIN, -27.0)],
        yaws=[0.0] * 7, seats=[1.7] * 6 + [1.8], seed=2)
    rig(b, "airport_pianist", -5.8, UPPER, -39.4, yaw=0.0, dance_p=(5.6, UPPER, -52.0))
    # ---- the tower, the hangar, the hill
    rig(b, "airport_radar", 151.0, CABC + 11.0, -15.0, scope_p=(159.6, 3.52, -25.0))
    rig(b, "airport_controllers", 149.0, CAB, -8.0, yaw=HALF_TURN * 1.2, desk_p=(141.0, CAB, -25.2), deskyaw=HALF_TURN)
    rig(b, "airport_painters", -130.0, 7.0, -112.0, at_path=[(-133.0, 7.0, -105.2), (-127.0, 7.0, -118.6)], yaws=[HALF_TURN, 0.0])
    rig(b, "airport_spotters", -164.0, 21.6, 45.0, at_path=[(-164.0, 21.6, 41.0), (-164.0, 21.6, 45.0), (-164.0, 21.6, 49.0)], yaw=QUARTER)
    rig(b, "airport_washing", 166.2, 4.8 + 6.6, 44.0, to_p=(172.0, 4.8 + 6.0, 52.0))
    # ---- the apron and beyond it
    rig(b, "airport_train", 0.0, 0.0, -80.0, colour=ORANGE, v=11.0, seed=3,
        round_path=[(-66.0, 0.0, -14.0), (-44.0, 0.0, -11.6), (20.0, 0.0, -11.6), (84.0, 0.0, -14.0), (88.0, 0.0, -40.0), (62.0, 0.0, -58.0), (62.0, 0.0, -150.0), (52.0, 0.0, -155.0), (-54.0, 0.0, -155.0),
                    (-64.0, 0.0, -148.0), (-66.0, 0.0, -90.0)])
    rig(b, "airport_props", -76.0, 8.4, -40.0, at_path=[(-85.0, 8.4, -40.4), (-67.0, 8.4, -40.4)], s=5.6)
    rig(b, "airport_marshal", -9.0, 0.0, -17.6, yaw=HALF_TURN)
    rig(b, "airport_loaders", -38.6, 0.0, -50.0, to_p=(-44.6, 0.0, -56.0))
    rig(b, "airport_puddles", 0.0, 0.06, -60.0, at_xz=[[-26.0, -30.0], [18.0, -36.0], [44.0, -34.0], [-50.0, -92.0], [36.0, -126.0], [70.0, -100.0], [-36.0, -144.0], [4.0, -152.0], [100.0, -54.0], [-96.0, -20.0],
                                                     [120.0, -50.0], [-60.0, 138.0, L1 - 0.56], [22.0, 137.0, L1 - 0.56], [76.0, 146.0, L1 - 0.56], [-20.0, 128.6, L1 + 0.03], [-136.0, 84.0, L1 + 0.03]])
    rig(b, "airport_shade", 0.0, 0.0, -84.0)
    rig(b, "airport_emu", 40.0, 0.0, -60.0,
        run_path=[(112.0, 0.0, -98.0), (92.0, 0.0, -60.0), (55.0, 0.0, -22.0), (41.0, 0.0, -10.0), (41.0, 0.0, 12.8), (-14.0, 0.0, 12.8), (-15.0, 0.0, -12.0), (-44.0, 0.0, -24.0), (-44.0, 0.0, -34.0), (-28.0, 0.0, -62.0),
                  (-22.0, 0.0, -110.0), (-10.0, 0.0, -153.0), (40.0, 0.0, -150.0), (88.0, 0.0, -140.0), (104.0, 0.0, -112.0)])
    rig(b, "airport_runway", 0.0, 0.0, -268.0)
    rig(b, "airport_sheep", 0.0, 0.0, -226.0, field_rect=[-150.0, 150.0, -240.0, -212.0], n=10)
    rig(b, "airport_windsock", -72.0, 0.0, -172.0, h=18.0)
    rig(b, "pp_birds", -60.0, 74.0, -60.0, bird="gull", n=6, r=54.0, speed=0.24)
    # ---- the road
    rig(b, "airport_globe", 0.0, L1 + 3.6, 152.0, r=5.2, water=1)
    rig(b, "airport_motel", -66.0, L1 + 30.0, HALF[1] + 9.4 - 0.1, yaw=HALF_TURN)
    rig(b, "airport_birds", -133.0, 1.2, 28.0, bird="duck", mode="swim", n=4, r=4.6, water=1.3)
    rig(b, "airport_waiting", -124.0, L1, 60.0, at_path=[(-123.0, 0.0, 64.0), (18.0, L1, 121.6), (-22.2, L1, 121.6), (-122.0, L1, 156.4)], yaws=[HALF_TURN, 0.0, 0.0, HALF_TURN],
        seats=[1.74, 1.74, 1.74, 1.9], seed=4)


# ================================================================ what the rules read
ROOMS = [   # name, the rectangle its walls enclose, the heights it is between, where to stand in it
    ("the check-in hall", rect(-55.8, 55.8, ZM, 116.8), 10.0, 26.0, (0.0, L1, 111.0)),
    ("the security arches", rect(-25.7, 25.7, 40.3, 66.8), 13.0, 26.0, (0.0, L1, 43.4)),
    ("the duty free", rect(-IW, -26.3, 40.3, 66.8), 13.0, 26.0, (-60.0, L1, 54.0)),
    ("the gate lounge", rect(-IW, IW, IZN, 39.7), 13.0, 26.0, (0.0, L1, 26.0)),
    ("the confiscated room", rect(26.3, 37.7, 40.3, 51.7), 13.0, 26.0, (31.6, L1, 47.0)),
    ("the operators' booth", rect(26.3, 37.7, 52.3, 66.8), 13.0, 26.0, (32.0, L1, 61.0)),
    ("the briefing room", rect(46.3, 69.7, 40.3, 59.7), 13.0, 26.0, (58.0, L1, 48.0)),
    ("the Cloud Club", rect(70.3, IW, 40.3, 52.8), 13.0, 26.0, (92.0, L1, 44.0)),
    ("the lockers", rect(-81.7, -56.6, ZM, 93.7), 13.0, 26.0, (-60.0, L1, 78.0)),
    ("the washrooms", rect(-IW, -82.3, ZM, 83.7), 13.0, 26.0, (-90.0, L1, 76.0)),
    ("the quiet room", rect(-IW, -82.3, 84.3, IZS), 13.0, 26.0, (-86.0, L1, 100.0)),
    ("the news stand", rect(-81.7, -56.6, 94.3, IZS), 13.0, 26.0, (-60.0, L1, 105.0)),
    ("the crew academy", rect(56.6, IW, ZM, IZS), 13.0, 26.0, (77.0, L1, 96.0)),
    ("the food court", rect(-IW, -56.0, ZM, IZS), 27.0, 44.0, (-66.0, L2, 86.0)),
    ("the pilots' lounge", rect(56.8, IW, ZM, IZS), 27.0, 44.0, (70.0, L2, 80.0)),
    ("the observation deck", rect(-W, W, ZN, ZM - 1.2), 27.0, 44.0, (0.0, L2, 46.0)),
    ("the reclaim hall", RECLAIM, -1.0, 12.0, (-70.0, 0.0, 40.0)),
    ("the loading dock", DOCK, -1.0, 12.0, (-80.0, 0.0, 10.4)),
    ("the baggage hall", BAGGAGE, -1.0, 12.0, (48.0, 0.0, 14.0)),
    ("the neon tunnel", TUNNEL, -14.0, -2.0, (-97.0, UG, -30.0)),
    ("the vault of lost luggage", VAULT, -14.0, -2.0, (-67.4, UG, -20.0)),
    ("the jumbo's cabin", rect(-JIN, JIN, JZ1, JZ0), MAIN - 1.0, MAINC, (0.0, MAIN, -44.0)),
    ("the Cloud Nine Lounge", rect(-9.4, 9.4, HUMP_Z[0], HUMP_Z[1]), UPPER - 1.0, UPPERC, (5.6, UPPER, -52.0)),
    ("the hold", rect(-12.0, 12.0, JZ1, JZ0), HOLD - 1.0, HOLDC, (0.0, HOLD, -96.0)),
    ("gate 13 1/2", HUT, 13.0, 24.0, (-54.0, L1, -14.0)),
    ("the control tower", rect(129.0, 173.0, -37.0, 7.0), 50.0, CABC, (150.0, CAB, -22.0)),
    ("the hangar", HANGAR, -1.0, 30.0, (-120.0, 0.0, -90.0)),
]
# where seekers look, out of doors and in the rooms worth a walk (the rest of the rooms they pass on the way)
OUTSIDE = [
    ("the kerb", L1, -8.0, 127.0), ("the apron", 0.0, 44.0, -46.0), ("the tail of the jumbo", 0.0, -22.0, -146.0), ("the cargo yard", 0.0, 147.6, -98.0), ("the cargo shed", 1.2, 147.0, -112.0),
    ("the palm garden", L1, -129.0, 104.0), ("the spotters' hill", 21.6, -170.0, 46.0), ("arrivals' court", 0.0, -118.0, 34.0), ("the long-stay car park", 9.4, 128.0, 74.0),
    ("the caravan", 4.8, 158.0, 53.0), ("the fire bay", 0.4, 133.0, -19.0), ("the tower's briefing room", L1, 133.4, -19.0)]
PASSED = {"the briefing room", "the confiscated room", "the operators' booth", "the washrooms", "the news stand", "gate 13 1/2", "the loading dock", "the Cloud Nine Lounge"}

# where the bots hide: beside something real, and never far from something else
HIDES = {
    L1: [   # the hall, security, the back rooms
         (25.8, 87.7), (-26.0, 103.0), (26.2, 103.9), (-13.7, 114.8), (18.6, 46.6), (-18.6, 65.0), (30.0, 60.0), (89.3, 50.0),
         # the lounge and the half gate off it
         (-79.3, 4.0), (6.0, 20.7), (22.4, 3.8), (-28.0, 3.8), (-95.7, 10.6), (-102.2, 36.8), (-56.1, -20.4),
         # the west wing, duty free, the academy
         (-59.8, 80.8), (-71.0, 73.9), (-85.0, 107.4), (-59.4, 110.8), (-86.0, 74.3), (-92.0, 58.2), (-62.6, 60.2), (-76.6, 51.8), (62.6, 91.5), (88.0, 110.5),
         # the kerb, the car park's top, the skybridge, the tower's first floor
         (-33.4, 121.4), (34.0, 124.3), (112.6, 112.7), (156.1, 106.0), (114.0, 1.7), (133.4, -20.4)],
    L1 + 0.8: [(-103.3, 90.0)], L1 + 2.4: [(92.2, 76.2)],
    L2: [(-82.2, 81.8), (-102.7, 89.0), (-57.8, 73.2), (102.4, 103.0), (90.0, 80.3), (66.2, 72.0), (-46.0, 41.2), (1.0, 25.0), (94.6, 15.0), (-103.3, 54.0)],
    L2 + 1.0: [(47.8, -3.6)],
    CAB: [(144.6, -25.0), (146.4, -5.6)],
    UG: [(-101.9, -18.4), (-50.6, -18.6), (-67.6, 2.5)],
    MAIN: [(-4.2, -84.4), (3.0, -37.0), (-3.8, -130.6)], UPPER: [(-2.2, -39.6)], HOLD: [(2.7, -48.0), (-4.3, -111.0), (-3.5, -63.0)],
    0.0: [   # the baggage halls
          (90.0, 44.2), (94.0, 27.0), (28.5, 53.6), (46.0, 37.1), (-10.0, 50.8), (73.7, 38.6), (-40.0, 11.4), (-69.0, 9.2), (-48.0, 64.8), (-101.0, 48.1), (-83.4, 46.0),
          # the hangar, the apron, arrivals' court, the service road
          (-170.0, -96.4), (-172.0, -122.7), (-114.0, -93.0), (-100.0, -137.1), (-33.0, -76.6), (24.6, -28.0), (22.6, -84.0), (-122.3, 48.8), (128.0, 16.9)],
    7.0: [(-125.6, -103.6)], 0.4: [(132.6, -10.4)], 1.2: [(163.6, -117.7), (143.0, -125.3), (170.0, -136.8)], 4.8: [(153.4, 49.6)], 21.6: [(-175.8, 43.0)],
}


def _rooms(b: ArenaArea) -> None:
    for name, r, y0, y1, stop in ROOMS:
        room(b, name, r, y0, y1, stop)


def _sweep(b: ArenaArea) -> None:
    """What the security sweep wants to know of the place (all of it in the
    world's own coordinates): where the lead is, the walkways, the arches."""
    def world(r: Rect) -> List[float]:
        return [round(r[0] + b.ox, 2), round(r[1] + b.ox, 2), round(r[2] + b.oz, 2), round(r[3] + b.oz, 2)]

    b.extra["lead"] = [{"r": world(r), "y": [y - 1.0, y + 9.0], "stop": b.at(x, y, z)} for r, y, x, z in (
        (rect(26.0, 38.0, 52.0, 67.0), L1, 32.0, 62.0),                # the operators' booth
        (rect(88.0, 100.0, 20.0, 34.0), 0.0, 92.0, 27.2),              # the film store
        (rect(-8.9, -0.3, -82.0, -70.0), HOLD, -4.0, -76.5),           # the box of lead in the hold
        (rect(-178.6, -167.0, -91.0, -79.4), 0.0, -170.4, -84.8))]     # the paint store
    belts = [(WALKWAY, L1, -1.0, 0.0)]
    for x0, x1, v in ((-107.0, -101.0, 1.0), (-93.0, -87.0, -1.0)):
        for z0, z1 in ((-77.0, -26.0), (-12.0, 17.0)):
            belts.append((rect(x0, x1, z0, z1), UG, 0.0, v))
    b.extra["belts"] = [{"r": world(r), "y": y, "v": [vx, vz]} for r, y, vx, vz in belts]
    b.extra["arches"] = [b.at(x, L1, 56.0) for x in (-16.0, 0.0, 16.0)]
    b.extra["sweep"] = {"x": [round(b.ox - 194.0, 2), round(b.ox + 194.0, 2)], "z": [round(b.oz - 164.0, 2), round(b.oz + 164.0, 2)], "y": [-14.0, 74.0]}


def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, y, z in ((-8.0, L1, 111.0), (8.0, L1, 111.0), (-26.0, L1, 127.0), (26.0, L1, 128.6), (-70.0, L1, 126.0), (74.0, L1, 126.0), (-128.0, L1, 100.0),
                    (130.0, L1, 100.4), (-122.0, 0.0, 44.0), (-62.0, L2, 88.0), (66.0, L2, 100.0), (0.0, L2, 54.0), (-60.0, 0.0, 38.0), (48.0, 0.0, 26.0),
                    (-40.0, 0.0, -90.0), (60.0, 0.0, -50.0)):
        b.team_spawn("props", x, y, z, yaw=math.pi)
    for x in (53.0, 58.0, 63.0):
        for z in (44.0, 48.0, 52.0, 56.0):
            b.team_spawn("hunters", x, L1, z, yaw=math.pi)
    b.mark("pen", 58.0, L1, 50.0, r=13.0)
    for level, at in HIDES.items():
        for x, z in at:
            spots.mark("hide", level, x, z)
    stops = [(name, stop[1], stop[0], stop[2]) for name, _, _, _, stop in ROOMS if name not in PASSED] + OUTSIDE
    for name, level, x, z in stops:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.camera(-64.0, 66.0, 214.0, 6.0, 16.0, 40.0)
    b.camera(0.0, L1 + 6.0, 114.6, 0.0, 26.0, 60.0)
    b.camera(-86.0, 58.0, -140.0, 4.0, 14.0, -20.0)
    b.camera(-26.0, L1 + 9.0, 30.0, 6.0, 20.0, -24.0)
    b.camera(-97.0, UG + 6.0, 14.0, -97.0, UG + 4.6, -40.0)
    b.extra.update({"accent": ORANGE, "twist": "xray", "pen_key": "pen", "round_seconds": 270.0})
    _sweep(b)
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(1968)
    land = terrain(b, rng)
    flanks(b, land, rng)
    edges(b, rng)
    _shells(b)
    _hall(b)
    _block(b)
    _wings(b)
    _tunnel(b)
    _vault(b)
    jumbo(b)
    _half_gate(b)
    tower(b)
    hangar(b)
    # what is in it all
    _hall_things(b)
    _security(b)
    _back_rooms(b)
    _duty_free(b)
    _lounge(b)
    _lockers(b)
    _quiet_room(b)
    _news(b)
    _academy(b)
    _food_court(b)
    _pilots(b)
    _deck(b)
    _reclaim(b)
    _dock(b)
    _baggage(b)
    _film_store(b)
    _below(b)
    cabin(b)
    upper_deck(b)
    hold(b)
    tower_things(b)
    hangar_things(b)
    apron(b, rng)
    cargo(b, rng)
    forecourt(b, rng)
    garden(b, rng)
    carpark(b, rng)
    beyond(b, rng)
    _rigs(b)
    _rooms(b)
    _meta(b)
    cat.finish(b, "case")
