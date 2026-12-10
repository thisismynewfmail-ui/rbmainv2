"""Le Grand Chef -- a three-star restaurant in a Paris townhouse on the quay
above the Seine, on a wet autumn evening: the lamps lit, the cobbles
shining, the Eiffel Tower across the river.

Layout (north is -z; the river is to the south)::

    z -150  ===== shops and flats all round (the edge walls, dressed) =====
            the carousel's place  |  the market hall on its platform  |  the boules court,
            the crêpe stand       |  (the clock over its south door)  |  Escoffier's statue
    z  -70  ---- the back alley: the delivery bay (the seekers' pen), bins, crates ----
    z  -46  +--- KITCHEN (the line, the pass) ---+- PASTRY -+- PANTRY / COLD ROOM -+
     square |                                   |          |                      | the
     Escof- |   (upstairs: the dry store, the roof garden over the back half)     | boulan-
     fier,  +--- DINING ROOM (the bar) ---------------+---- FOYER (the stair) -----+ gerie,
     the    |   (upstairs: the private salon, the chef's office, the staff room)  | a cafe
     Metro  +--------------------------------------------------------------------+
    z   30  the terrace: bistro tables, parasols, strings of bulbs; the cellar hatch
    z   74  ===== the quay wall: the stairs down, the cellar door in its areaway =====
            the quay: the accordionist, the painter, the barge at its moorings
    z  116  ===== the Seine, a bridge over each end ===== the far bank, the Eiffel Tower

The street is six up, built over the quay, with pavements a step up along
the buildings; the restaurant's ground floor is at 6.6, its upper floor at
21.6 and its roof garden at 34.6; the wine cellar is dug under the terrace,
three below the quay, with its door down an areaway off the quay and a stair
up through a hatch.  The far bank and the bridges stand out of a jump from
the river.  The twist is the health inspector (the rules' ``inspector``):
every room listed in ``extra["rooms"]`` has an inventory, and he writes up
anything in the rooms he visits that the room does not have.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import (ArenaArea, Surfaces, carve, flight, ground, letters, plate, rect, sign_decal,
                   slab, wall, wall_sign)
from ...lastlight.kit import car, van
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, R, S, place, stamp
from .grounds import (Spots, boulder, flat, rail, rig, scatter, skirt_ring, stepped_roof,
                      wall_with, water)
from .rooms import (DECAL_TILE, PAINT, covering, door_holes, grow, paint, pen_door, tiled)

HALF = (170.0, 150.0)
SKY = {"top": "#1c2438", "horizon": "#7a6a80", "sun": [0.4, 0.35, 0.6], "clouds": 0.85,
       "tint": "#ffd8b0"}
AMBIENT = "#7a7a92"
GROUND = "#6a6a70"
FOG = 560.0

# ---------------------------------------------------------------- palette
LIMESTONE = "#d8ccb4"
LIMESTONE_DARK = "#b8ac94"
ZINC = "#5a6878"
ZINC_DARK = "#46525e"
COBBLE = "#6e6c72"
COBBLE_WET = "#5a5a64"
CREAM = "#f4ecd8"
CLARET = "#7a1a2a"
VELVET = "#a01e2e"
BRASS = "#d0a048"
OAK = "#7a5030"
OAK_DARK = "#4e321e"
IRON = "#2a3a34"
SEINE = "#3a5a7a"
TERRACOTTA = "#c0663a"
LEAF = "#3e6a34"
AWNING = "#a01e2e"

# ---------------------------------------------------------------- the plan
STREET = 6.0
T, P = 1.4, 0.6
F1, C1 = 6.6, 20.6
F2, C2 = 21.6, 33.6
ROOF = 34.6
X0, X1, Z0, Z1 = -60.0, 60.0, -46.0, 30.0
IX0, IX1, IZ0, IZ1 = X0 + T, X1 - T, Z0 + T, Z1 - T
ZM = -6.0
XD, XK, XP, XS = 22.0, 10.0, 32.0, -6.0
ZC = -22.0
GD, UD = F1 + 11.0, F2 + 10.0
STAIR = (50.0, 56.0, 8.0, 24.0)          # x0, x1, z top, z bottom (the foyer)
ROOF_STAIR = (-50.0, -34.0, IZ0, IZ0 + 6.0)   # x bottom, x top, z0, z1 (the dry store)
CELLAR = rect(-40.0, 40.0, 36.0, 70.0)
CELLAR_FLOOR = -3.0
CELLAR_DOOR = rect(-6.0, 6.0, 70.0, 74.0)
AREAWAY = rect(-6.0, 6.0, 74.0, 84.0)      # the steps down from the quay to the cellar door
HATCH = rect(-38.0, -32.0, 52.0, 64.0)
QUAY_WALL = 74.0
RIVER = rect(-HALF[0] - 16.0, HALF[0] + 16.0, 116.0, HALF[1])
BED = -3.0
WATER_Y = -0.6
HULL = rect(-130.0, -60.0, 121.5, 134.0)
CABIN = rect(-112.0, -78.0, 122.6, 132.8)
DECK = 1.0
HALL = rect(-50.0, 50.0, -140.0, -86.0)
HALL_TOP = 7.6
BAY = rect(-124.0, -88.0, -74.0, -48.0)
BAY_DOOR = (-116.0, -96.0)
SQUARE = rect(-150.0, -80.0, -50.0, 20.0)
METRO = rect(-150.0, -138.0, 30.0, 54.0)
EAST_STAIRS = rect(110.0, 130.0, 58.0, QUAY_WALL)
WEST_STAIRS = rect(-152.0, -140.0, 60.0, QUAY_WALL)
SHOP = rect(80.0, 120.0, -40.0, -4.0)


# ================================================================ furniture
def bistro_table(top: str = "#e8e4dc") -> List[cat.Part]:
    return [C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, "#2a2a2a", m="metal"),
            C(0.0, 0.2, 0.0, 0.3, 2.6, 0.3, "#2a2a2a", m="metal"),
            C(0.0, 2.8, 0.0, 3.4, 0.2, 3.4, top)]


def dining_table(cloth: str = "#f8f4ec") -> List[cat.Part]:
    """A round table under a long cloth (the floor under it is cloth, not a
    hiding place)."""
    return [C(0.0, 0.0, 0.0, 4.6, 2.9, 4.6, cloth),
            C(0.0, 2.9, 0.0, 4.8, 0.1, 4.8, cloth)]


def banquette(w: float, colour: str = VELVET) -> List[cat.Part]:
    """A velvet bench against the wall behind it (-z)."""
    return [B(0.0, 0.0, 0.0, w, 1.6, 2.6, OAK_DARK),
            R(0.0, 1.6, 0.2, w - 0.2, 0.5, 2.2, colour),
            R(0.0, 1.6, -1.05, w - 0.2, 3.2, 0.5, colour),
            B(0.0, 4.8, -1.05, w, 0.4, 0.6, OAK_DARK)]


def parasol(colour: str = AWNING) -> List[cat.Part]:
    """A parasol over a terrace table: its pole solid, its canopy overhead."""
    return [C(0.0, 0.0, 0.0, 0.3, 9.0, 0.3, "#e8e4dc"),
            K(0.0, 8.0, 0.0, 7.0, 1.6, 7.0, colour, ghost=True),
            C(0.0, 7.9, 0.0, 7.2, 0.2, 7.2, CREAM, ghost=True)]


def stove_line(w: float) -> List[cat.Part]:
    """The line: a run of ranges, flat-tops and ovens, a steel shelf over it."""
    parts = [B(0.0, 0.0, 0.0, w, 3.0, 3.6, "#3a3a40", m="metal"),
             B(0.0, 3.0, 0.0, w, 0.2, 3.6, "#2a2a2e", m="metal")]
    n = max(1, int(w // 3.0))
    for k in range(n):
        x = -w / 2.0 + (k + 0.5) * w / n
        parts.append(C(x, 3.2, 0.4, 1.4, 0.1, 1.4, "#1a1a1e"))
        parts.append(B(x, 0.5, 1.82, w / n - 0.4, 1.6, 0.04, "#5a5a62", m="metal"))
        parts.append(B(x, 2.3, 1.85, w / n - 0.6, 0.16, 0.12, "#c8ccd2", m="metal"))
    parts.append(B(0.0, 6.4, -1.4, w, 0.2, 1.0, "#c8ccd2", m="metal"))
    for k in range(n + 1):
        parts.append(B(-w / 2.0 + 0.1 + k * (w - 0.2) / n, 3.2, -1.7, 0.2, 3.2, 0.2,
                       "#a8acb2", m="metal"))
    return parts


def steel_bench(w: float, d: float = 3.4) -> List[cat.Part]:
    """A stainless prep bench, a shelf under it."""
    return [B(0.0, 2.9, 0.0, w, 0.3, d, "#c8ccd2", m="metal"),
            B(-w / 2.0 + 0.3, 0.0, 0.0, 0.4, 2.9, d - 0.4, "#a8acb2", m="metal"),
            B(w / 2.0 - 0.3, 0.0, 0.0, 0.4, 2.9, d - 0.4, "#a8acb2", m="metal"),
            B(0.0, 0.8, 0.0, w - 1.0, 0.2, d - 0.4, "#a8acb2", m="metal")]


def wine_rack(w: float, h: float = 8.0) -> List[cat.Part]:
    """A rack of bottles against the wall behind it, their ends showing."""
    parts = [B(0.0, 0.0, 0.0, w, h, 1.6, OAK_DARK)]
    rows = int(h // 1.0)
    for r in range(rows):
        for k in range(int(w // 0.8)):
            if (r * 3 + k) % 5 == 0:
                continue
            parts.append(C(-w / 2.0 + 0.4 + k * 0.8, 0.3 + r * 1.0, 0.83, 0.5, 0.5, 0.04,
                           "#2a4a2a" if (r + k) % 3 else CLARET))
    return parts


def bar_counter(w: float) -> List[cat.Part]:
    return [B(0.0, 0.0, 0.0, w, 3.4, 2.4, OAK_DARK),
            B(0.0, 3.4, 0.0, w + 0.4, 0.3, 2.8, "#2a2a2a"),
            B(0.0, 0.4, 1.22, w - 0.6, 2.4, 0.04, BRASS, m="metal"),
            B(0.0, 0.3, 1.5, w, 0.2, 0.4, BRASS, m="metal")]


def piano() -> List[cat.Part]:
    """A grand piano, lid up."""
    return [B(0.0, 0.0, 0.0, 0.5, 2.6, 0.5, "#1a1a1a"),
            B(-2.0, 0.0, -2.6, 0.5, 2.6, 0.5, "#1a1a1a"), B(2.0, 0.0, -2.6, 0.5, 2.6, 0.5, "#1a1a1a"),
            B(0.0, 2.6, -1.4, 5.0, 1.2, 5.2, "#1a1a1a"),
            B(0.0, 3.0, 1.3, 4.6, 0.3, 0.8, "#f4f4f4"),
            B(0.0, 3.8, -2.0, 4.6, 0.2, 3.6, "#1a1a1a")]


def stall(w: float = 9.0, colour: str = "#2a6a3a") -> List[cat.Part]:
    """A market stall: a counter, its awning overhead on posts."""
    return [B(0.0, 0.0, 0.0, w, 3.0, 3.0, "#8a6a44", dec="planks"),
            B(0.0, 3.0, 0.0, w + 0.2, 0.2, 3.2, "#6a4a2a"),
            B(-w / 2.0 + 0.2, 0.0, -1.9, 0.3, 9.0, 0.3, "#3a3a3a", m="metal"),
            B(w / 2.0 - 0.2, 0.0, -1.9, 0.3, 9.0, 0.3, "#3a3a3a", m="metal"),
            B(0.0, 9.0, -0.4, w + 0.4, 0.2, 3.6, colour),
            B(0.0, 8.4, 1.4, w + 0.4, 0.8, 0.1, CREAM, dec=sign_decal("MARCHE", CREAM, colour, 4.0))]


# ================================================================ terrain
CAROUSEL = (-112.0, -114.0)
PIT = rect(92.0, 128.0, -130.0, -110.0)     # the boules court, a step down in the gravel
STATUE = (146.0, -100.0)


def _plaza(b: ArenaArea, rng: random.Random) -> None:
    """The carousel in the little place behind the delivery bay: its deck a
    step up, the mirrored column, the striped canopy (the horses are a rig,
    chef_carousel); the crêpe stand, the ticket booth, benches round it."""
    cx, cz = CAROUSEL
    y = STREET
    b.cyl([cx, y + 0.6, cz], [27.0, 1.2, 27.0], "#8a5a3a")
    b.add("torus", [cx, y + 1.2, cz], [27.2, 0.5, 27.2], BRASS, collide=False, material="metal")
    b.cyl([cx, y + 1.2 + 5.9, cz], [4.0, 11.8, 4.0], "#c8a048", decal="mirror")
    b.cyl([cx, y + 13.8, cz], [29.0, 1.6, 29.0], "#f4ecd8", decal="bigtop_stripes")
    b.cone([cx, y + 14.6 + 3.2, cz], [29.0, 6.4, 29.0], "#a01e2e", decal="bigtop_stripes")
    b.sphere([cx, y + 21.4, cz], [1.6, 1.6, 1.6], "#f2c230", material="metal", collide=False)
    letters(b, cx, y + 13.8, cz + 14.5, "CARROUSEL", 1.2, "#a01e2e", "#f2c230")
    # the ticket booth and the crêpe stand
    tx, tz = cx + 19.0, cz - 8.0
    b.box([tx, y + 3.0, tz], [4.4, 6.0, 4.4], "#2e5a3a")
    b.box([tx, y + 3.4, tz + 2.25], [3.0, 1.8, 0.1], "#ffe8b0", material="neon", collide=False)
    b.cone([tx, y + 7.2, tz], [6.0, 2.4, 6.0], "#f2c230", collide=False)
    wall_sign(b, tx, y + 5.3, tz + 2.55, 3.6, 0.8, sign_decal("TICKETS", "#2e5a3a", "#f2c230", 4.5), "z+",
              "#2e5a3a")
    sx, sz = -150.0, -96.0
    b.box([sx, y + 1.6, sz], [10.0, 3.2, 6.0], "#e8dcc0")
    b.box([sx, y + 3.3, sz], [10.4, 0.2, 6.4], "#8a6a44")
    for dx in (-4.8, 4.8):
        b.box([sx + dx, y + 3.4 + 2.6, sz - 2.8], [0.4, 5.2, 0.4], "#2a2a2a", material="metal")
    b.box([sx, y + 8.8, sz - 0.6], [11.0, 0.4, 7.4], "#a01e2e")
    b.box([sx, y + 8.0, sz + 3.0], [11.0, 1.2, 0.2], "#f4ecd8", decal=sign_decal("CREPES", "#f4ecd8", "#a01e2e", 9.0))
    for dx, k in ((-3.0, "macarons"), (0.0, "croissants"), (3.0, "gateau")):
        place(b, k, sx + dx, sz + 0.6, y + 3.4)
    # benches round the carousel, lamps, plane trees
    for a in (0.6, 2.2, 3.8, 5.3):
        bx, bz = cx + math.cos(a) * 21.0, cz + math.sin(a) * 21.0
        q = int(round((-a + math.pi / 2.0) / (math.pi / 2.0))) % 4
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), bx, bz, y, (q + 2) % 4)
    for lx, lz in ((cx - 18.0, cz - 18.0), (cx + 18.0, cz - 18.0), (cx - 18.0, cz + 18.0)):
        stamp(b, fx.lamp_stand(11.0, colour=IRON), lx, lz, y)
    for tx2, tz2 in ((-156.0, -134.0), (-80.0, -138.0), (-156.0, -60.0), (-74.0, -96.0)):
        b.tree(tx2, tz2, y, 1.5, leaf_c="#4a7a3a")
    for x, z, k, q in ((cx + 9.0, cz - 6.0, "beach_ball", 0), (cx - 7.0, cz + 8.0, "rocking_horse", 1),
                       (cx + 2.0, cz + 10.0, "teddy_bear", 2), (-142.0, -104.0, "bin", 0),
                       (-158.0, -104.0, "menu_easel", 1), (cx + 23.0, cz + 14.0, "traffic_cone", 0),
                       (cx - 22.0, cz + 2.0, "flower_pot", 0), (cx + 4.0, cz - 21.5, "umbrella_stand", 0),
                       (-90.0, -128.0, "bin", 0), (-136.0, -140.0, "box_pallet", 0)):
        place(b, k, x, z, y + (1.2 if math.hypot(x - cx, z - cz) < 12.5 else 0.0), q)


def _petanque(b: ArenaArea, rng: random.Random) -> None:
    """The boules court in the plane trees by the north-east corner, a step
    down into its gravel (three old men play on it: chef_petanque); the
    statue of Escoffier on his plinth; benches, a fountain."""
    x0, x1, z0, z1 = PIT
    fy = STREET - 0.4
    slab(b, PIT, fy, fy, "#c8b48a", studs=True)
    for zz in (z0 + 0.15, z1 - 0.15):
        b.box([(x0 + x1) / 2.0, fy + 0.25, zz], [x1 - x0, 0.5, 0.3], OAK_DARK)
    for xx in (x0 + 0.15, x1 - 0.15):
        b.box([xx, fy + 0.25, (z0 + z1) / 2.0], [0.3, 0.5, z1 - z0 - 0.6], OAK_DARK)
    for x in (x0 + 6.0, (x0 + x1) / 2.0, x1 - 6.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, z1 + 3.0, STREET, 2)
    for x in range(int(x0) - 4, int(x1) + 6, 12):
        b.tree(float(x), z0 - 6.0, STREET, 1.6, leaf_c="#4a7a3a")
    # Escoffier on his plinth, a ladle raised
    sx, sz = STATUE
    bronze = "#6a5a32"
    b.box([sx, STREET + 1.0, sz], [7.0, 2.0, 7.0], LIMESTONE_DARK)
    b.box([sx, STREET + 4.5, sz], [5.0, 5.0, 5.0], LIMESTONE)
    wall_sign(b, sx, STREET + 4.6, sz + 2.86, 4.4, 1.0, sign_decal("ESCOFFIER", LIMESTONE, "#3a3020", 4.4),
              "z+", LIMESTONE)
    top = STREET + 7.0
    for dx in (-0.6, 0.6):
        b.box([sx + dx, top + 1.2, sz], [0.9, 2.4, 0.9], bronze, material="metal")
    b.box([sx, top + 3.4, sz], [2.4, 2.2, 1.2], bronze, material="metal")
    b.box([sx, top + 2.4, sz + 0.1], [2.5, 1.8, 1.3], bronze, material="metal")
    b.box([sx - 1.6, top + 3.6, sz], [0.8, 2.2, 0.8], bronze, material="metal")
    b.box([sx + 1.6, top + 5.2, sz], [0.8, 2.2, 0.8], bronze, material="metal")
    b.box([sx + 1.6, top + 6.8, sz], [0.2, 1.4, 0.2], bronze, material="metal")
    b.sphere([sx + 1.6, top + 7.6, sz + 0.3], [0.9, 0.5, 0.9], bronze, material="metal")
    b.cyl([sx, top + 5.0, sz], [1.3, 1.3, 1.3], bronze, material="metal")
    b.cyl([sx, top + 6.3, sz], [1.4, 1.3, 1.4], bronze, material="metal")
    b.sphere([sx, top + 7.1, sz], [1.8, 0.9, 1.8], bronze, material="metal")
    for x, z, k in ((x0 - 3.0, z1 + 6.0, "bin"), (x1 + 4.0, z0 + 2.0, "urn"), (sx - 6.0, sz + 4.0, "flower_pot"),
                    (sx + 6.0, sz + 4.0, "flower_pot"), (x0 + 2.0, z0 - 2.0, "watering_can"),
                    (150.0, -138.0, "birdbath"), (84.0, -140.0, "marble_bust")):
        place(b, k, x, z, STREET)


def _cars(b: ArenaArea) -> None:
    """Cars parked along the kerbs."""
    for x, z, along, colour in ((-157.0, -40.0, "z", "#3a5a8a"), (-157.0, -6.0, "z", "#c8c0a8"),
                                (156.0, -66.0, "z", "#8a2a24"), (156.0, 0.0, "z", "#2a4a3a"),
                                (156.0, 46.0, "z", "#e8e0d0"), (40.0, -74.0, "x", "#5a5a62")):
        car(b, x, z, along, colour=colour, length=11.0, y=STREET)


def _terrace_east(b: ArenaArea) -> None:
    """A second café's tables on the east street, under its awning."""
    for i, z in enumerate((-36.0, -26.0, -16.0, 20.0, 28.0)):
        stamp(b, bistro_table("#f4f0e8"), 150.0, z, STREET)
        place(b, ["wine_bottle", "rose_vase", "croissants", "cocktail_shaker", "goblet"][i], 150.6, z, STREET + 3.0)
        for dz, q in ((-3.0, 0), (3.0, 2)):
            place(b, "bistro_chair", 150.0, z + dz, STREET, q)
    place(b, "menu_easel", 158.0, -46.0, STREET, 3)


def _ground(b: ArenaArea, s: Surfaces) -> None:
    """The street is six up over the quay; the market hall stands on a
    platform higher still.  The cellar, its door, its hatch, the Metro's
    stair and the stairs down to the quay are left out of it."""
    for r in (CELLAR, CELLAR_DOOR, AREAWAY, METRO, EAST_STAIRS, WEST_STAIRS):
        s.reserve(r)
    s.lay(rect(HALL[0] - 6.0, HALL[1] + 6.0, HALL[2] - 6.0, HALL[3] + 6.0), HALL_TOP, LIMESTONE_DARK,
          studs=True)
    s.lay(SQUARE, STREET + 1.4, "#4e6e44", studs=True, material="grass")
    # under the restaurant and the boulangerie the street runs on; round
    # them, and along the buildings at the edge, a pavement a step up
    s.lay(rect(X0, X1, Z0, Z1), STREET, COBBLE)
    s.lay(SHOP, STREET, COBBLE)
    pave = "#a8a49c"
    s.lay(rect(X0 - 6.0, X1 + 6.0, Z0 - 6.0, Z1 + 2.0), PAVE, pave, studs=True)
    s.lay(rect(SHOP[0] - 4.0, SHOP[1] + 4.0, SHOP[2] - 4.0, SHOP[3] + 4.0), PAVE, pave, studs=True)
    hx, hz = HALF
    s.lay(rect(-hx, -hx + 5.0, -hz, QUAY_WALL - 1.4), PAVE, pave, studs=True)
    s.lay(rect(hx - 5.0, hx, -hz, QUAY_WALL - 1.4), PAVE, pave, studs=True)
    s.lay(rect(-hx + 5.0, hx - 5.0, -hz, -hz + 5.0), PAVE, pave, studs=True)
    s.reserve(PIT)
    s.lay(rect(-HALF[0], HALF[0], -HALF[1], QUAY_WALL), STREET, COBBLE, studs=True)
    s.lay(rect(-HALF[0], HALF[0], QUAY_WALL, RIVER[2] - 2.0), 0.2, COBBLE_WET, studs=True)
    s.reserve(rect(-96.0, -90.0, RIVER[2] - 2.0, RIVER[2]))
    s.lay(rect(-HALF[0], HALF[0], RIVER[2] - 2.0, RIVER[2]), 1.2, LIMESTONE_DARK)
    # stairs up to the market platform, all four sides
    for side in range(4):
        hx0, hx1, hz0, hz1 = rect(HALL[0] - 6.0, HALL[1] + 6.0, HALL[2] - 6.0, HALL[3] + 6.0)
        if side == 0:
            flight(b, "z", hz1 + 3.2, hz1, -8.0, 8.0, STREET, HALL_TOP, LIMESTONE, fill=STREET)
        elif side == 1:
            flight(b, "z", hz0 - 3.2, hz0, -8.0, 8.0, STREET, HALL_TOP, LIMESTONE, fill=STREET)
        elif side == 2:
            flight(b, "x", hx0 - 3.2, hx0, -118.0, -108.0, STREET, HALL_TOP, LIMESTONE, fill=STREET)
        else:
            flight(b, "x", hx1 + 3.2, hx1, -118.0, -108.0, STREET, HALL_TOP, LIMESTONE, fill=STREET)
    # the square's steps up from the street
    flight(b, "x", SQUARE[1] + 2.8, SQUARE[1], -20.0, -10.0, STREET, STREET + 1.4, LIMESTONE,
           fill=STREET)
    flight(b, "z", SQUARE[3] + 2.8, SQUARE[3], -122.0, -108.0, STREET, STREET + 1.4, LIMESTONE,
           fill=STREET)
    # the stairs down to the quay: Montmartre's, and the west steps
    flight(b, "z", QUAY_WALL, EAST_STAIRS[2], EAST_STAIRS[0] + 0.0, EAST_STAIRS[1], 0.2, STREET,
           LIMESTONE, fill=0.0, rise=1.0)
    flight(b, "z", QUAY_WALL, WEST_STAIRS[2], WEST_STAIRS[0], WEST_STAIRS[1], 0.2, STREET,
           LIMESTONE, fill=0.0, rise=1.0)


def _river(b: ArenaArea) -> None:
    water(b, RIVER, BED, WATER_Y, SEINE, "#3a4a52", shelf=5.0, shelf_side="z-")


def _quay(b: ArenaArea, rng: random.Random) -> None:
    """The quay wall's piers, its mooring rings, the parapet over it with the
    booksellers' green boxes, the cellar door."""
    for x in range(-160, 161, 16):
        if -10.0 < x < 10.0 or EAST_STAIRS[0] - 2 < x < EAST_STAIRS[1] + 2 or \
                WEST_STAIRS[0] - 2 < x < WEST_STAIRS[1] + 2:
            continue
        b.box([float(x), STREET / 2.0 + 0.1, QUAY_WALL + 0.8], [2.4, STREET - 0.2, 1.6], LIMESTONE_DARK)
        b.add("torus", [float(x) + 3.0, 2.4, QUAY_WALL + 0.1], [1.2, 0.3, 1.2], "#3a3a3a",
              collide=False, material="metal")
    # the cellar door down in its areaway: a beam over it, posts either side
    for x in (-6.6, 6.6):
        b.box([x, 0.2 + 1.9, QUAY_WALL + 0.3], [1.2, 3.8, 0.6], OAK_DARK)
    b.box([0.0, 4.5, QUAY_WALL + 0.3], [14.4, 1.0, 0.6], OAK_DARK)
    wall_sign(b, 0.0, 5.45, QUAY_WALL + 0.06, 7.0, 0.8, sign_decal("CAVE", OAK_DARK, CREAM, 6.0),
              "z+", OAK_DARK)
    for x in (-6.25, 6.25):
        rail(b, "z", x, QUAY_WALL + 0.6, AREAWAY[3], 0.2, IRON, h=3.0, t=0.5)
    # the parapet along the top, with gaps for the stairs
    gaps = [(EAST_STAIRS[0], EAST_STAIRS[1]), (WEST_STAIRS[0], WEST_STAIRS[1])]
    x = -HALF[0]
    for a, c in sorted(gaps) + [(HALF[0], HALF[0])]:
        if a - x > 0.5:
            b.box([(x + a) / 2.0, STREET + 1.6, QUAY_WALL - 0.7], [a - x, 3.2, 1.4], LIMESTONE)
        x = c
    for x0, x1 in ((-132.0, -66.0), (64.0, 106.0)):
        for i in range(int((x1 - x0) // 6.0)):
            bx = x0 + 3.0 + i * 6.0
            b.box([bx, STREET + 3.2 + 1.2, QUAY_WALL - 0.7], [5.0, 2.4, 1.6], "#2e5a3a")
            b.box([bx, STREET + 3.2 + 2.5, QUAY_WALL - 0.7], [5.2, 0.2, 1.8], "#244a2e")
    # lamps, benches, trees in their grates, bollards, the curb on the edge
    for x in range(-150, 151, 30):
        if x == 0:
            continue
        stamp(b, fx.lamp_stand(11.0, colour=IRON), float(x), QUAY_WALL + 6.0, 0.2)
    for x in (-122.0, -40.0, 40.0, 96.0, 150.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, QUAY_WALL + 4.0, 0.2, 2)
    for x in (-70.0, -14.0, 70.0, 140.0):
        b.box([x, 0.3, 96.0], [5.0, 0.2, 5.0], "#3a3a3a", collide=False, material="metal")
        b.tree(x, 96.0, 0.2, 1.4, leaf_c="#4a7a3a")
    for x in range(-150, 151, 25):
        if -100 < x < -86:
            continue
        b.cyl([float(x), 0.2 + 1.0, RIVER[2] - 3.2], [1.0, 2.0, 1.0], "#2a2a2a", material="metal")


def _barge(b: ArenaArea) -> None:
    """A péniche moored at the quay, its cabin a little home."""
    x0, x1, z0, z1 = HULL
    slab(b, HULL, DECK, DECK - BED, "#5a2a24")
    b.box([(x0 + x1) / 2.0, DECK - 0.4, z1 + 0.05], [x1 - x0 - 1.0, 0.4, 0.1], "#f4ecd8",
          collide=False)
    b.box([(x0 + x1) / 2.0, DECK - 0.4, z0 - 0.05], [x1 - x0 - 1.0, 0.4, 0.1], "#f4ecd8",
          collide=False)
    slab(b, rect(-96.0, -90.0, RIVER[2] - 2.0, z0), DECK, 0.4, OAK)
    cx0, cx1, cz0, cz1 = CABIN
    wall_with(b, "z", cx0 + 0.4, 0.8, cz0, cz1, DECK, DECK + 8.0, "#e8dcc0", (),
              [(125.0, 130.0, DECK + 3.0, DECK + 6.0)], frame="#2e5a3a", out=-1)
    wall_with(b, "z", cx1 - 0.4, 0.8, cz0, cz1, DECK, DECK + 8.0, "#e8dcc0",
              [(124.6, 131.0, 0.0, DECK + 6.6)], (), frame="#2e5a3a", out=1)
    for z, out in ((cz0 + 0.4, -1), (cz1 - 0.4, 1)):
        wall_with(b, "x", z, 0.8, cx0 + 0.8, cx1 - 0.8, DECK, DECK + 8.0, "#e8dcc0", (),
                  [(-108.0, -102.0, DECK + 3.0, DECK + 6.0), (-98.0, -92.0, DECK + 3.0, DECK + 6.0),
                   (-88.0, -82.0, DECK + 3.0, DECK + 6.0)], frame="#2e5a3a", out=out)
    slab(b, rect(cx0 - 0.4, cx1 + 0.4, cz0 - 0.4, cz1 + 0.4), DECK + 8.6, 0.6, "#2e5a3a")
    covering(b, rect(cx0 + 0.8, cx1 - 0.8, cz0 + 0.8, cz1 - 0.8), DECK, "#8a5a3a", "planks")
    # inside: a sofa, a table, plants, the wheel up front
    y = DECK
    stamp(b, fx.sofa("#3a6a8a", 7.0, 3.0), -100.0, cz1 - 2.4, y, 2)
    stamp(b, fx.table(4.0, 3.0, top=OAK, legs=OAK_DARK), -100.0, 127.4, y)
    place(b, "teapot", -100.4, 127.4, y + fx.TABLE_TOP)
    place(b, "herb_pot", -109.6, 124.6, y)
    place(b, "rose_vase", -91.0, 124.6, y)
    place(b, "armchair", -86.0, 127.6, y, 3)
    place(b, "book_stack", -108.6, 130.6, y)
    # on deck: the wheel at the bow, coils of rope, the lifebuoy, crates
    b.cyl([-124.0, DECK + 2.0, 127.8], [0.4, 4.0, 0.4], OAK_DARK)
    b.add("torus", [-124.0, DECK + 4.2, 127.8], [2.4, 0.3, 2.4], OAK, r=[0.0, 0.0, 1.5708],
          collide=False)
    for x, z, k, q in ((-118.0, 125.0, "rope_coil", 0), (-70.0, 131.0, "rope_coil", 0),
                       (-66.0, 124.6, "lifebuoy", 0), (-72.0, 124.4, "wine_crate", 1),
                       (-126.0, 131.6, "lantern", 0), (-64.0, 129.0, "herb_pot", 0)):
        place(b, k, x, z, DECK, q)


# ================================================================ the restaurant
def _shell(b: ArenaArea) -> None:
    gs, gt = F1 + 2.0, F1 + 9.5
    us, ut = F2 + 1.0, F2 + 9.4
    south_d = [(30.0, 38.0, 0.0, F1 + 9.6)]
    south_w = [(-54.0, -44.0, gs, gt), (-38.0, -28.0, gs, gt), (-22.0, -12.0, gs, gt),
               (-6.0, 4.0, gs, gt), (44.0, 54.0, gs, gt),
               (-52.0, -46.0, us, ut), (-38.0, -32.0, us, ut), (-24.0, -18.0, us, ut),
               (-10.0, -4.0, us, ut), (4.0, 10.0, us, ut), (16.0, 22.0, us, ut),
               (30.0, 36.0, us, ut), (44.0, 50.0, us, ut)]
    north_d = [(-20.0, -12.0, 0.0, F1 + 9.0), (50.0, 58.0, 0.0, F1 + 9.0)]
    north_w = [(-8.0, 2.0, F1 + 6.0, F1 + 10.0),
               (14.0, 26.0, F1 + 6.0, F1 + 10.0), (-52.0, -44.0, us, ut), (-14.0, -6.0, us, ut),
               (16.0, 24.0, us, ut), (36.0, 44.0, us, ut)]
    west_w = [(4.0, 14.0, gs, gt), (18.0, 26.0, gs, gt), (-36.0, -28.0, F1 + 4.0, F1 + 10.0),
              (-20.0, -12.0, F1 + 4.0, F1 + 10.0), (4.0, 12.0, us, ut), (18.0, 24.0, us, ut),
              (-36.0, -28.0, us, ut)]
    east_w = [(4.0, 12.0, gs, gt), (18.0, 24.0, gs, gt), (-38.0, -30.0, F1 + 4.0, F1 + 9.5),
              (4.0, 12.0, us, ut), (16.0, 24.0, us, ut), (-38.0, -30.0, us, ut),
              (-20.0, -14.0, us, ut)]
    wall_with(b, "z", X0 + T / 2.0, T, Z0, Z1, STREET, C2 + 1.0, LIMESTONE, (), west_w, out=-1)
    wall_with(b, "z", X1 - T / 2.0, T, Z0, Z1, STREET, C2 + 1.0, LIMESTONE, (), east_w, out=1)
    wall_with(b, "x", Z0 + T / 2.0, T, IX0, IX1, STREET, C2 + 1.0, LIMESTONE, north_d, north_w,
              out=-1)
    wall_with(b, "x", Z1 - T / 2.0, T, IX0, IX1, STREET, C2 + 1.0, LIMESTONE, south_d, south_w,
              out=1)
    # the cornice and the string course, rusticated base
    for y, h, colour in ((F2 - 0.4, 0.8, LIMESTONE_DARK), (STREET + 1.2, 1.2, LIMESTONE_DARK),
                         (C2 + 1.0, 0.6, LIMESTONE)):
        slab(b, rect(X0 - 0.3, X1 + 0.3, Z1, Z1 + 0.3), y + h, h, colour)
        slab(b, rect(X0 - 0.3, X1 + 0.3, Z0 - 0.3, Z0), y + h, h, colour)
        slab(b, rect(X0 - 0.3, X0, Z0, Z1), y + h, h, colour)
        slab(b, rect(X1, X1 + 0.3, Z0, Z1), y + h, h, colour)
    # doorsteps
    slab(b, rect(30.0, 38.0, IZ1, Z1), F1, F1 - STREET, LIMESTONE)
    for a, c in ((-20.0, -12.0), (50.0, 58.0)):
        slab(b, rect(a, c, Z0, IZ0), F1, F1 - STREET, LIMESTONE)
    # floors: the ground floor, the upper floor (the foyer's stairwell), the
    # roof (the stair up from the dry store), the parapet round the garden
    slab(b, rect(IX0, IX1, IZ0, IZ1), F1, F1 - STREET, "#8a7a68")
    plate(b, carve(rect(IX0, IX1, IZ0, IZ1), [rect(STAIR[0], STAIR[1], STAIR[2], STAIR[3])]),
          F2, F2 - C1, "#d8d0c4")
    plate(b, carve(rect(IX0, IX1, IZ0, IZ1), [rect(ROOF_STAIR[0], ROOF_STAIR[1], ROOF_STAIR[2],
                                                    ROOF_STAIR[3])]), ROOF, ROOF - C2, "#8a8a8a",
          studs=True)
    for r in (rect(X0, X1, Z0, Z0 + 0.8), rect(X0, X0 + 0.8, Z0 + 0.8, ZM),
              rect(X1 - 0.8, X1, Z0 + 0.8, ZM)):
        slab(b, r, ROOF + 3.0, 3.0 - 0.0, LIMESTONE)
    # the mansard over the front half: stepped zinc, dormers, chimneys
    top = ROOF
    for i, inset in enumerate((0.0, 3.0, 6.0, 9.0)):
        r = rect(X0 + inset, X1 - inset, ZM + inset * 0.6, Z1 - inset)
        slab(b, r, top + 2.6, 2.6, ZINC if i % 2 else ZINC_DARK)
        top += 2.6
    for x in (-44.0, -24.0, -4.0, 16.0, 36.0):
        b.box([x, ROOF + 3.6, Z1 - 0.3], [5.0, 4.6, 1.2], LIMESTONE)
        b.box([x, ROOF + 3.8, Z1 + 0.33], [3.0, 2.6, 0.06], "#ffd890", material="neon",
              collide=False)
        b.box([x, ROOF + 6.2, Z1 - 0.3], [5.6, 0.6, 1.8], ZINC_DARK)
    for x, z in ((-50.0, 6.0), (-20.0, 4.0), (10.0, 6.0), (40.0, 4.0), (-56.0, -40.0), (56.0, -40.0)):
        base = top if z > 0 else ROOF
        b.box([x, base + 2.0, z], [4.0, 4.0, 2.4], "#b86a4a", decal="bricks")
        for dx in (-1.0, 0.0, 1.0):
            b.cyl([x + dx, base + 4.6, z], [0.6, 1.2, 0.6], TERRACOTTA)
    # the name across the front, the awning over the terrace doors
    letters(b, -8.0, STREET + 13.4, Z1 + 0.3, "LE GRAND CHEF", 2.2, CLARET, "#f4d878")
    slab(b, rect(-56.0, 56.0, Z1, Z1 + 4.0), STREET + 11.0, 0.4, AWNING, collide=False)
    flat(b, 0.0, STREET + 10.2, Z1 + 4.0, 112.0, 0.8, AWNING, "", "z+", 0.1, collide=False)


def _partitions(b: ArenaArea) -> None:
    inner = "#d8ccb8"
    g = [(-8.0, 0.0, 0.0, GD), (23.0, 31.0, 0.0, GD)]
    u = [(-40.0, -32.0, F2 - 1.0, UD), (36.0, 44.0, F2 - 1.0, UD)]
    wall_with(b, "x", ZM, P, IX0, IX1, F1, C1, inner, g, [(-40.0, -16.0, F1 + 3.4, F1 + 7.2)],
              glass=False)
    wall_with(b, "x", ZM, P, IX0, IX1, F2, C2, inner, u, ())
    wall_with(b, "z", XD, P, ZM + P / 2.0, IZ1, F1, C1, inner, [(4.0, 20.0, 0.0, F1 + 11.0)], ())
    wall_with(b, "z", XD, P, ZM + P / 2.0, IZ1, F2, C2, inner, [(10.0, 18.0, F2 - 1.0, UD)], ())
    wall_with(b, "z", XS, P, ZM + P / 2.0, IZ1, F2, C2, inner, [(10.0, 18.0, F2 - 1.0, UD)], ())
    wall_with(b, "z", XK, P, IZ0, ZM - P / 2.0, F1, C1, "#e8e8e8", [(-30.0, -22.0, 0.0, GD)], ())
    wall_with(b, "z", XK, P, IZ0, ZM - P / 2.0, F2, C2, inner, [(-30.0, -22.0, F2 - 1.0, UD)], ())
    wall_with(b, "z", XP, P, IZ0, ZM - P / 2.0, F1, C1, "#e8e8e8",
              [(-38.0, -30.0, 0.0, GD), (-16.0, -10.0, 0.0, GD)], ())
    wall_with(b, "x", ZC, P, XP + P / 2.0, IX1, F1, C1, "#e8e8e8", [(42.0, 48.0, 0.0, GD)], ())


def _stairs(b: ArenaArea) -> None:
    x0, x1, ztop, zbot = STAIR
    flight(b, "z", zbot, ztop, x0, x1, F1, F2, CLARET, fill=F1 - 0.3)
    rail(b, "z", x0 - 0.25, ztop, zbot, F2, BRASS, h=3.2, t=0.5)
    rail(b, "x", zbot + 0.25, x0 - 0.5, x1, F2, BRASS, h=3.2, t=0.5)
    bx, tx, z0, z1 = ROOF_STAIR
    flight(b, "x", bx, tx, z0, z1, F2, ROOF, "#8a8a8a", fill=F2 - 0.3)
    rail(b, "x", z1 + 0.25, bx - 0.5, tx, ROOF, IRON, h=3.0, t=0.5)
    rail(b, "z", bx - 0.25, z0, z1, ROOF, IRON, h=3.0, t=0.5)


def _paint(b: ArenaArea) -> None:
    gs, gt = F1 + 2.0, F1 + 9.5
    us, ut = F2 + 1.0, F2 + 9.4

    def dh(doors, y0):
        return door_holes(list(doors), y0)

    rooms = [
        ("dining", rect(IX0, XD - P / 2.0, ZM + P / 2.0, IZ1), F1, C1, "#7a1e2a", "#6a4a30", "planks",
         [[(4.0, 14.0, gs, gt), (18.0, 26.0, gs, gt)], dh([(4.0, 20.0, F1 + 11.0)], F1),
          dh([(-8.0, 0.0, GD)], F1) + [(-40.0, -16.0, F1 + 3.4, F1 + 7.2)],
          [(-54.0, -44.0, gs, gt), (-38.0, -28.0, gs, gt), (-22.0, -12.0, gs, gt),
           (-6.0, 4.0, gs, gt)]]),
        ("foyer", rect(XD + P / 2.0, IX1, ZM + P / 2.0, IZ1), F1, C1, "#e8d8b8", "#f0ece4", "tiles",
         [dh([(4.0, 20.0, F1 + 11.0)], F1), [(4.0, 12.0, gs, gt), (18.0, 24.0, gs, gt)],
          dh([(23.0, 31.0, GD)], F1), dh([(30.0, 38.0, F1 + 9.6)], F1) + [(44.0, 54.0, gs, gt)]]),
        ("kitchen", rect(IX0, XK - P / 2.0, IZ0, ZM - P / 2.0), F1, C1, "#e8ece8", "#c8ccc8", "tiles",
         [[(-36.0, -28.0, F1 + 4.0, F1 + 10.0), (-20.0, -12.0, F1 + 4.0, F1 + 10.0)],
          dh([(-30.0, -22.0, GD)], F1),
          dh([(-20.0, -12.0, F1 + 9.0)], F1) + [(-8.0, 2.0, F1 + 6.0, F1 + 10.0)],
          dh([(-8.0, 0.0, GD)], F1) + [(-40.0, -16.0, F1 + 3.4, F1 + 7.2)]]),
        ("pastry", rect(XK + P / 2.0, XP - P / 2.0, IZ0, ZM - P / 2.0), F1, C1, "#f8e8f0", "#f0e8e0",
         "tiles",
         [dh([(-30.0, -22.0, GD)], F1), dh([(-38.0, -30.0, GD), (-16.0, -10.0, GD)], F1),
          [(14.0, 26.0, F1 + 6.0, F1 + 10.0)], dh([(23.0, 31.0, GD)], F1)]),
        ("pantry", rect(XP + P / 2.0, IX1, IZ0, ZC - P / 2.0), F1, C1, "#d8c8a0", "#8a7a5a", "bricks",
         [dh([(-38.0, -30.0, GD)], F1), [(-38.0, -30.0, F1 + 4.0, F1 + 9.5)],
          dh([(50.0, 58.0, F1 + 9.0)], F1), dh([(42.0, 48.0, GD)], F1)]),
        ("cold", rect(XP + P / 2.0, IX1, ZC + P / 2.0, ZM - P / 2.0), F1, C1, "#d8ecf4", "#c8d8e0",
         "tiles",
         [dh([(-16.0, -10.0, GD)], F1), [], dh([(42.0, 48.0, GD)], F1), []]),
        ("salon", rect(IX0, XS - P / 2.0, ZM + P / 2.0, IZ1), F2, C2, "#f0e4c8", "#7a5030", "planks",
         [[(4.0, 12.0, us, ut), (18.0, 24.0, us, ut)], dh([(10.0, 18.0, UD)], F2),
          dh([(-40.0, -32.0, UD)], F2),
          [(-52.0, -46.0, us, ut), (-38.0, -32.0, us, ut), (-24.0, -18.0, us, ut),
           (-10.0, -4.0, us, ut)]]),
        ("office", rect(XS + P / 2.0, XD - P / 2.0, ZM + P / 2.0, IZ1), F2, C2, "#2e4a3a", "#5a3a24",
         "planks",
         [dh([(10.0, 18.0, UD)], F2), dh([(10.0, 18.0, UD)], F2), [],
          [(-10.0, -4.0, us, ut), (4.0, 10.0, us, ut), (16.0, 22.0, us, ut)]]),
        ("staff", rect(XD + P / 2.0, IX1, ZM + P / 2.0, IZ1), F2, C2, "#c8d8e8", "#8a8a90", "",
         [dh([(10.0, 18.0, UD)], F2), [(4.0, 12.0, us, ut), (16.0, 24.0, us, ut)],
          dh([(36.0, 44.0, UD)], F2), [(30.0, 36.0, us, ut), (44.0, 50.0, us, ut)]]),
        ("drystore", rect(IX0, XK - P / 2.0, IZ0, ZM - P / 2.0), F2, C2, "#d8ccb4", "#9a8a70", "planks",
         [[(-36.0, -28.0, us, ut)], dh([(-30.0, -22.0, UD)], F2),
          [(-52.0, -44.0, us, ut), (-14.0, -6.0, us, ut)], dh([(-40.0, -32.0, UD)], F2)]),
        ("laundry", rect(XK + P / 2.0, IX1, IZ0, ZM - P / 2.0), F2, C2, "#d8e8f0", "#b8c0c8", "tiles",
         [dh([(-30.0, -22.0, UD)], F2), [(-38.0, -30.0, us, ut), (-20.0, -14.0, us, ut)],
          [(16.0, 24.0, us, ut), (36.0, 44.0, us, ut)], dh([(36.0, 44.0, UD)], F2)]),
    ]
    for name, inner, y0, y1, colour, floor, decal, holes in rooms:
        x0, x1, z0, z1 = inner
        paint(b, "z", x0, 1, z0, z1, y0, y1, colour, holes[0])
        paint(b, "z", x1, -1, z0, z1, y0, y1, colour, holes[1])
        paint(b, "x", z0, 1, x0 + PAINT, x1 - PAINT, y0, y1, colour, holes[2])
        paint(b, "x", z1, -1, x0 + PAINT, x1 - PAINT, y0, y1, colour, holes[3])
        cut = []
        if name == "foyer":
            cut = [rect(STAIR[0] - 0.1, STAIR[1] + 0.1, STAIR[2] - 0.1, STAIR[3] + 0.1)]
        elif name == "staff":
            cut = [rect(STAIR[0] - 0.1, STAIR[1] + 0.1, STAIR[2] - 0.1, STAIR[3] + 0.1)]
        elif name == "drystore":
            cut = [rect(ROOF_STAIR[0] - 0.1, ROOF_STAIR[1] + 0.1, ROOF_STAIR[2] - 0.1,
                        ROOF_STAIR[3] + 0.1)]
        for piece in carve(inner, cut) if cut else [inner]:
            if decal:
                tiled(b, piece, y0, floor, decal, DECAL_TILE.get(decal, 8.0))
            else:
                covering(b, piece, y0, floor)


def _lights(b: ArenaArea) -> None:
    for x, z, y in ((-40.0, -26.0, C1), (-16.0, -26.0, C1), (21.0, -26.0, C1), (45.0, -34.0, C1),
                    (45.0, -14.0, C1), (40.0, 12.0, C1), (-30.0, -26.0, C2), (34.0, -26.0, C2),
                    (8.0, 12.0, C2), (40.0, 12.0, C2)):
        stamp(b, fx.pendant(2.4, shade="#e8dcc0", lamp="#ffe0a0"), x, z, y)
    # the chandeliers: the dining room's and the salon's
    for x, z, y in ((-20.0, 12.0, C1), (-32.0, 12.0, C2)):
        stamp(b, [C(0.0, -2.4, 0.0, 0.2, 2.4, 0.2, BRASS, m="metal", ghost=True),
                  C(0.0, -2.9, 0.0, 5.0, 0.5, 5.0, BRASS, m="metal", ghost=True),
                  S(0.0, -2.85, 0.0, 3.2, 1.1, 3.2, "#fff4d8", m="neon", ghost=True)], x, z, y)


# ================================================================ the rooms
def _dining(b: ArenaArea) -> None:
    y = F1
    # banquettes along the west wall, round tables, the bar by the arch
    stamp(b, banquette(20.0), IX0 + PAINT + 1.4, 12.0, y, 1)
    for i, (x, z) in enumerate(((-44.0, 4.0), (-44.0, 20.0), (-30.0, 12.0), (-16.0, 4.0),
                                (-16.0, 20.0), (-2.0, 12.0))):
        stamp(b, dining_table(), x, z, y)
        place(b, ["rose_vase", "champagne_bucket", "cloche", "wine_bottle", "rose_vase", "goblet"][i]
              if i != 1 else "cloche", x, z, y + 3.0)
        for dx, dz, q in ((0.0, 4.0, 2), (0.0, -4.0, 0), (4.0, 0.0, 3), (-4.0, 0.0, 1)):
            if (i + int(dx) + int(dz)) % 3 == 0:
                continue
            place(b, "bistro_chair", x + dx, z + dz, y, q)
    stamp(b, bar_counter(12.0), 10.0, 22.4, y, 2)
    for x in (5.0, 9.0, 13.0):
        place(b, "bar_stool", x, 19.6, y)
    for x, k in ((6.0, "cocktail_shaker"), (10.0, "wine_bottle"), (14.0, "champagne_bucket")):
        if k == "champagne_bucket":
            continue
        place(b, k, x, 22.6, y + 3.7)
    stamp(b, wine_rack(12.0, 9.0), 10.0, IZ1 - PAINT - 0.8, y, 2)
    place(b, "champagne_bucket", 17.6, 16.0, y)
    place(b, "potted_plant", 19.6, -3.0, y)
    place(b, "potted_plant", IX0 + PAINT + 1.2, -3.2, y)
    place(b, "menu_easel", 2.0, -3.4, y)
    stamp(b, fx.painting(8.0, 5.0, "sunset_grid"), -50.0, ZM + P / 2.0 + PAINT, y + 6.0)


def _foyer(b: ArenaArea) -> None:
    y = F1
    stamp(b, [B(0.0, 0.0, 0.0, 4.0, 3.6, 2.0, OAK_DARK), B(0.0, 3.6, 0.0, 4.4, 0.3, 2.4, BRASS)],
          34.0, 18.0, y)
    place(b, "rose_vase", 34.6, 18.0, y + 3.9)
    place(b, "book_stack", 33.0, 18.0, y + 3.9)
    stamp(b, [C(0.0, 0.0, 0.0, 1.4, 0.2, 1.4, BRASS, m="metal"), C(0.0, 0.2, 0.0, 0.2, 6.0, 0.2, BRASS,
                                                                    m="metal"),
              B(0.0, 5.6, 0.0, 2.6, 0.2, 0.2, BRASS, m="metal")], 26.0, 24.0, y)
    place(b, "umbrella_stand", 24.2, 26.8, y)
    place(b, "armchair", 26.0, 4.0, y, 1)
    place(b, "potted_plant", 56.6, -3.6, y)
    place(b, "potted_plant", 44.0, 26.6, y)
    stamp(b, fx.painting(6.0, 4.0, "portrait"), IX1 - PAINT, 0.0, y + 6.0, 3)
    wall_sign(b, 40.0, y + 10.6, ZM + P / 2.0 + 0.36, 10.0, 1.6,
              sign_decal("* * *  GUIDE ROUGE", "#2a2a2a", "#f2c230", 6.2), "z+", "#2a2a2a")


def _kitchen(b: ArenaArea) -> None:
    y = F1
    stamp(b, stove_line(30.0), -41.0, IZ0 + PAINT + 1.9, y)
    for x, k in ((-50.0, "stock_pot"), (-44.0, "copper_pan"), (-38.0, "stock_pot"),
                 (-32.0, "copper_pan")):
        place(b, k, x, IZ0 + PAINT + 2.2, y + 3.2)
    # the pass: a bench under the hatch, heat lamps over it
    stamp(b, steel_bench(24.0, 3.0), -28.0, ZM - P / 2.0 - 1.75, y)
    for x, k in ((-36.0, "cloche"), (-30.0, "cloche"), (-24.0, "roast"), (-19.0, "gateau")):
        place(b, k, x, ZM - P / 2.0 - 1.75, y + 3.2)
    # the prep island, the plonge, the copper rail
    stamp(b, steel_bench(20.0, 4.0), -26.0, -26.0, y)
    for x, k in ((-34.0, "knife_block"), (-29.0, "mixing_bowl"), (-23.0, "veg_crate"),
                 (-18.0, "copper_pan")):
        place(b, k, x, -26.0, y + 3.2)
    stamp(b, fx.sink_unit(8.0, 3.6), IX0 + PAINT + 1.9, -18.0, y, 1)
    place(b, "stock_pot", IX0 + PAINT + 1.6, -30.0, y)
    place(b, "wet_floor", -48.0, -10.0, y)
    place(b, "fire_extinguisher", 8.6, -42.8, y)
    place(b, "flour_sack", -4.0, -42.8, y)
    place(b, "milk_churn", 0.0, -42.8, y)
    place(b, "veg_crate", -10.0, -26.0, y)


def _pastry(b: ArenaArea) -> None:
    y = F1
    stamp(b, steel_bench(16.0, 4.0), 21.0, -24.0, y, 1)
    for z, k in ((-31.0, "gateau"), (-27.0, "croquembouche"), (-22.0, "macarons"), (-18.0, "mixing_bowl")):
        place(b, k, 21.0, z, y + 3.2)
    stamp(b, fx.counter(16.0, d=3.4, body="#f4f0e8", top="#e8e4dc", doors="#f0c8d8"), 21.0,
          IZ0 + PAINT + 1.7, y)
    for x, k in ((15.0, "croissants"), (19.0, "macarons"), (23.0, "cookie_jar"), (27.0, "gateau")):
        place(b, k, x, IZ0 + PAINT + 1.6, y + fx.COUNTER_TOP)
    place(b, "flour_sack", 12.6, -9.0, y)
    place(b, "flour_sack", 12.6, -13.0, y, 1)
    place(b, "milk_churn", 14.6, -18.0, y)


def _pantry(b: ArenaArea) -> None:
    y = F1
    tops = [y + t for t in fx.shelf_tops(3)]
    stamp(b, fx.shelf_unit(14.0, 3, d=2.4, colour="#8a6a44", metal=False), 40.5, IZ0 + PAINT + 1.3, y)
    stock = ["cheese_wheel", "wine_bottle", "baguettes", "veg_crate", "ham_leg", "cookie_jar"]
    for i, dx in enumerate((-10.5, -5.5, -0.5)):
        for level in (1, 2, 3):
            k = stock[(i * 2 + level) % len(stock)]
            if k in ("baguettes", "veg_crate") and level == 3:
                k = "cheese_wheel"
            place(b, k, 46.0 + dx, IZ0 + PAINT + 1.5, tops[level])
    stamp(b, fx.table(8.0, 3.6, top="#8a6a44", legs=OAK_DARK), 50.0, -28.0, y)
    place(b, "ham_leg", 48.6, -28.0, y + fx.TABLE_TOP)
    place(b, "cheese_wheel", 52.6, -28.0, y + fx.TABLE_TOP)
    place(b, "veg_crate", 36.6, -38.0, y)
    place(b, "baguettes", 35.6, -26.0, y, 1)
    place(b, "wine_crate", 56.2, -36.0, y, 1)
    place(b, "pumpkin", 56.0, -24.4, y)
    # the cold room: hanging carcasses' hooks, ice, the lobster tank
    stamp(b, fx.shelf_unit(14.0, 2, d=2.4, colour="#b8c0c8"), 46.0, ZM - P / 2.0 - PAINT - 1.3, y, 2)
    ctops = [y + t for t in fx.shelf_tops(2)]
    for dx, k in ((-4.0, "fish_tray"), (0.0, "milk_churn"), (4.0, "cheese_wheel")):
        place(b, k, 46.0 + dx, ZM - P / 2.0 - PAINT - 1.4, ctops[1], 2)
    place(b, "lobster_tank", 52.0, -16.0, y, 3)
    place(b, "fish_tray", 38.0, -19.6, y)
    place(b, "milk_churn", 56.4, -9.0, y)


def _cellar(b: ArenaArea) -> None:
    """The wine cellar under the terrace: barrels in rows, racks, the
    tasting table, candles; the stair up through the hatch."""
    x0, x1, z0, z1 = CELLAR
    fy = CELLAR_FLOOR
    top = STREET - 0.6
    brick = "#8a4a3a"
    # the floor, the landing inside the door, the steps down from the quay
    slab(b, CELLAR, fy, 3.0, "#5a4a3a")
    slab(b, rect(CELLAR_DOOR[0], CELLAR_DOOR[1], z1, AREAWAY[2] + 2.0), fy, 3.0, "#5a4a3a")
    flight(b, "z", AREAWAY[3], AREAWAY[2] + 2.0, AREAWAY[0], AREAWAY[1], 0.2, fy, LIMESTONE_DARK,
           fill=fy - 3.0, rise=1.0)
    slab(b, CELLAR_DOOR, STREET, STREET - 4.0, LIMESTONE)
    plate(b, carve(CELLAR, [HATCH]), STREET, 0.6, COBBLE, studs=True)
    flight(b, "z", HATCH[3], HATCH[2], HATCH[0], HATCH[1], fy, STREET, LIMESTONE_DARK, fill=fy)
    # brick walls all round, the door through the south one
    b.box([x0 + 0.5, (fy + top) / 2.0, (z0 + z1) / 2.0], [1.0, top - fy, z1 - z0], brick, decal="bricks")
    b.box([x1 - 0.5, (fy + top) / 2.0, (z0 + z1) / 2.0], [1.0, top - fy, z1 - z0], brick, decal="bricks")
    b.box([0.0, (fy + top) / 2.0, z0 + 0.5], [x1 - x0 - 2.0, top - fy, 1.0], brick, decal="bricks")
    wall(b, "x", z1 - 0.5, 1.0, x0 + 1.0, x1 - 1.0, fy, top, brick,
         gaps=[(CELLAR_DOOR[0], CELLAR_DOOR[1], 4.0)], decal="bricks")
    for piece in carve(rect(x0 + 1.0, x1 - 1.0, z0 + 1.0, z1 - 1.0), [grow(HATCH, 0.1)]):
        tiled(b, piece, fy, "#7a5a44", "bricks", 10.0)
    # vault ribs under the ceiling
    for x in range(-32, 33, 16):
        b.box([float(x), top - 0.3, (z0 + z1) / 2.0], [1.0, 0.6, z1 - z0 - 2.0], LIMESTONE_DARK)
    for z in (40.0, 48.0):
        for x in (-20.0, -12.0, 12.0, 20.0, 28.0):
            place(b, "wine_barrel", x, z, fy)
    for x in (-20.0, 20.0, 28.0):
        place(b, "wine_barrel", x, 56.0, fy)
    for x in (-26.0, 0.0, 26.0):
        stamp(b, wine_rack(10.0, 6.0), x, z0 + 1.8, fy)
    stamp(b, fx.table(6.0, 3.6, top=OAK, legs=OAK_DARK), 0.0, 54.0, fy)
    for x, k in ((-2.0, "wine_bottle"), (0.0, "candelabra"), (2.0, "cheese_wheel")):
        place(b, k, x, 54.0, fy + fx.TABLE_TOP)
    for x, k in ((-30.0, "wine_crate"), (32.0, "wine_crate"), (36.0, "lantern"), (-24.0, "wine_bottle"),
                 (14.0, "wine_crate"), (-14.0, "lantern")):
        place(b, k, x, 66.4, fy)
    place(b, "wine_barrel", 36.0, 40.0, fy)
    place(b, "rope_coil", -8.0, 44.0, fy)


def _salon(b: ArenaArea) -> None:
    y = F2
    stamp(b, fx.table(26.0, 6.0, top=OAK_DARK, legs=OAK_DARK, cloth="#f8f4ec"), -32.0, 12.0, y)
    for x in (-42.0, -36.0, -30.0, -24.0):
        place(b, "dining_chair", x, 7.0, y, 0)
        place(b, "dining_chair", x, 17.0, y, 2)
    for x, k in ((-42.0, "candelabra"), (-36.0, "cloche"), (-30.0, "champagne_bucket"),
                 (-24.0, "rose_vase"), (-21.0, "goblet")):
        if k == "champagne_bucket":
            continue
        place(b, k, x, 12.0, y + fx.TABLE_TOP)
    stamp(b, piano(), -50.0, 24.0, y, 2)
    place(b, "champagne_bucket", -14.0, 25.6, y)
    place(b, "floor_lamp", -55.6, -3.0, y)
    place(b, "armchair", -12.0, 0.0, y, 3)
    for x in (-44.0, -24.0):
        stamp(b, fx.painting(6.0, 5.0, "portrait"), x, ZM + P / 2.0 + PAINT, y + 3.4)


def _office(b: ArenaArea) -> None:
    y = F2
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 2.8, 3.6, OAK_DARK), B(0.0, 2.8, 0.0, 8.4, 0.2, 4.0, "#2a2a2a")],
          8.0, 4.0, y)
    for x, k in ((5.6, "book_stack"), (8.0, "rose_vase"), (10.6, "inkwell")):
        place(b, k, x, 4.0, y + 3.0)
    place(b, "armchair", 8.0, 0.4, y, 0)
    stamp(b, fx.bookcase(8.0, 9.0, 2.0, colour=OAK_DARK, seed=41), XD - P / 2.0 - PAINT - 1.0, 2.0,
          y, 3)
    place(b, "globe", 18.0, 24.0, y)
    place(b, "potted_plant", -2.0, 24.6, y)
    for x in (2.0, 8.0, 14.0):
        b.box([x, y + 7.0, ZM + P / 2.0 + PAINT + 0.35], [2.4, 2.4, 0.7], "#f2c230", material="metal")


def _staff(b: ArenaArea) -> None:
    y = F2
    for i in range(3):
        b.box([IX1 - PAINT - 1.2, y + 4.0, -3.6 + i * 3.0], [2.4, 8.0, 2.8], "#6a8aa8", material="metal")
    stamp(b, fx.bench(8.0, wood=OAK, iron="#8a8f96"), 40.0, 2.0, y, 1)
    place(b, "laundry_basket", 26.0, 26.6, y)
    place(b, "bin", 26.0, -3.6, y)
    place(b, "potted_plant", 48.0, 26.6, y)
    stamp(b, fx.table(5.0, 4.0, top=OAK, legs=OAK_DARK), 34.0, 22.0, y)
    place(b, "teapot", 33.0, 22.0, y + fx.TABLE_TOP)
    place(b, "croissants", 35.6, 22.0, y + fx.TABLE_TOP)


def _upstairs_back(b: ArenaArea) -> None:
    y = F2
    # the dry store: sacks, crates, shelves
    tops = [y + t for t in fx.shelf_tops(2)]
    for x in (-20.0, -2.0):
        stamp(b, fx.shelf_unit(12.0, 2, d=2.4, colour="#8a6a44", metal=False), x,
              ZM - P / 2.0 - PAINT - 1.3, y, 2)
        for dx, k in ((-3.0, "flour_sack"), (3.0, "wine_crate")):
            place(b, k, x + dx, ZM - P / 2.0 - PAINT - 1.4, tops[1], 2)
    for x, z, k in ((-54.0, -30.0, "flour_sack"), (-54.0, -24.0, "veg_crate"), (-24.0, -40.0, "wine_crate"),
                    (-14.0, -40.0, "flour_sack"), (-30.0, -28.0, "veg_crate"), (2.0, -30.0, "baguettes")):
        place(b, k, x, z, y)
    # the laundry: tables of folded linen, baskets, lines of aprons
    stamp(b, fx.table(10.0, 4.0, top="#e8e4dc", legs="#8a8f96"), 30.0, -26.0, y)
    for x in (27.0, 33.0):
        b.box([x, y + fx.TABLE_TOP + 0.6, -26.0], [4.0, 1.2, 3.0], "#f4f4f4")
    for x, z, k in ((14.0, -42.6, "laundry_basket"), (22.0, -42.6, "laundry_basket"),
                    (50.0, -12.0, "laundry_basket"), (56.0, -30.0, "bin"), (44.0, -42.6, "milk_churn")):
        place(b, k, x, z, y)
    stamp(b, [B(0.0, 0.0, 0.0, 3.6, 3.6, 3.4, "#f4f4f4"), C(0.0, 1.0, 1.72, 2.2, 2.2, 0.06,
                                                              "#9ad0e8", m="glass")],
          IX1 - PAINT - 1.8, -42.0, y, 3)


def _roof(b: ArenaArea) -> None:
    """The roof garden over the back half: herb beds, the beehives, a
    potting table, the chimneys, and the city to look at."""
    y = ROOF
    for x in (-44.0, -28.0, 28.0, 44.0):
        stamp(b, fx.raised_bed(10.0, 3.2, plants="#5a9a3a", wood="#8a6a44"), x, -34.0, y)
    for x in (-12.0, 12.0):
        stamp(b, fx.raised_bed(8.0, 3.2, plants="#7aaa4a", wood="#8a6a44"), x, -20.0, y)
    for x, z, k in ((-56.0, -12.0, "beehive"), (-50.0, -12.0, "beehive"), (54.0, -14.0, "herb_pot"),
                    (0.0, -42.4, "herb_pot"), (-4.0, -42.4, "herb_pot"), (20.0, -12.0, "watering_can"),
                    (30.0, -12.0, "herb_pot"), (-30.0, -12.0, "flower_pot"), (44.0, -12.0, "beehive"),
                    (8.0, -30.0, "garden_gnome")):
        place(b, k, x, z, y)
    stamp(b, fx.table(6.0, 3.0, top="#8a6a44", legs=OAK_DARK), -18.0, -42.0, y)
    place(b, "herb_pot", -19.0, -42.0, y + fx.TABLE_TOP)
    stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), 0.0, -9.0, y, 2)


def wash_machine() -> List[cat.Part]:
    """A washing machine, its round window to the front (+z)."""
    return [B(0.0, 0.0, 0.0, 3.6, 3.6, 3.4, "#f4f4f4"),
            C(0.0, 1.0, 1.72, 2.2, 2.2, 0.06, "#9ad0e8", m="glass"),
            B(0.0, 3.0, 1.72, 2.8, 0.4, 0.06, "#c8ccd2", m="metal")]


def deck_chair(colour: str) -> List[cat.Part]:
    """A striped deck chair, its back to -z."""
    return [B(-1.0, 0.0, 0.6, 0.2, 1.2, 0.2, OAK), B(1.0, 0.0, 0.6, 0.2, 1.2, 0.2, OAK),
            B(-1.0, 0.0, -1.2, 0.2, 2.6, 0.2, OAK), B(1.0, 0.0, -1.2, 0.2, 2.6, 0.2, OAK),
            B(0.0, 1.0, -0.2, 2.0, 0.12, 1.8, colour, dec="jl_vstripes"),
            B(0.0, 1.2, -1.3, 2.0, 1.8, 0.12, colour, dec="jl_vstripes")]


def _furnish(b: ArenaArea) -> None:
    """More of everything a working restaurant keeps in every room."""
    # ---------------------------------------------------------- the kitchen
    y = F1
    b.box([-41.0, y + 10.2, IZ0 + 2.2], [30.0, 2.4, 4.0], "#b8bcc2", material="metal")
    b.box([-41.0, (y + 11.4 + C1) / 2.0, IZ0 + 1.6], [6.0, C1 - y - 11.4, 2.4], "#a8acb2", material="metal")
    for x in (-33.0, -19.0):
        b.box([x, C1 - 0.8, -26.0], [0.16, 1.6, 0.16], IRON, collide=False)
    b.box([-26.0, C1 - 1.75, -26.0], [16.0, 0.3, 0.3], IRON, collide=False, material="metal")
    for i, x in enumerate((-32.0, -29.6, -27.2, -24.8, -22.4, -20.0)):
        r = 1.2 + (i % 3) * 0.3
        b.box([x, C1 - 2.4, -26.0], [0.12, 1.0, 0.12], "#2a2a2a", collide=False)
        b.cyl([x, C1 - 2.9 - r / 2.0, -26.0], [r, 0.2, r], "#c8733a", collide=False, material="metal",
              r=[1.5708, 0.0, 0.0])
    stamp(b, steel_bench(12.0, 4.0), -48.0, -26.0, y)
    for x, k in ((-52.0, "cheese_wheel"), (-48.0, "ham_leg"), (-44.0, "mixing_bowl")):
        place(b, k, x, -26.0, y + 3.2)
    stamp(b, fx.sink_unit(8.0, 3.6), XK - P / 2.0 - PAINT - 1.9, -14.0, y, 3)
    place(b, "bin", 6.6, -36.0, y)
    place(b, "stock_pot", 6.4, -40.0, y)
    wall_sign(b, -52.0, y + 7.0, ZM - P / 2.0 - PAINT - 0.35, 6.0, 3.0,
              sign_decal("COMMANDES", "#2a2a2a", "#f4f4f4", 2.0), "z-", "#2a2a2a")
    # ---------------------------------------------------------- the pastry kitchen
    tops = [y + t for t in fx.shelf_tops(3)]
    stamp(b, fx.shelf_unit(12.0, 3, d=2.4, colour="#f0e8e8", metal=False), XP - P / 2.0 - PAINT - 1.25, -23.0,
          y, 3)
    for i, z in enumerate((-27.0, -23.0, -19.0)):
        for lv, k in ((1, "macarons"), (2, "cookie_jar"), (3, "croissants")):
            place(b, ["macarons", "cookie_jar", "croissants", "gateau"][(i + lv) % 4], XP - P / 2.0 - PAINT - 1.3, z,
                  tops[lv], 3)
    stamp(b, fx.table(4.0, 4.0, top="#f4f0e8", legs="#c8c0b8"), 14.0, -36.0, y)
    stamp(b, [C(0.0, 0.0, 0.0, 2.6, 0.3, 2.6, "#c8ccd2", m="metal"), C(0.0, 0.3, 0.0, 0.3, 2.2, 0.3, "#c8ccd2", m="metal"),
              C(0.0, 0.9, 0.0, 2.0, 0.5, 2.0, "#5a3020"), C(0.0, 1.6, 0.0, 1.3, 0.4, 1.3, "#6a3a24"),
              C(0.0, 2.2, 0.0, 0.7, 0.3, 0.7, "#7a4428")], 14.0, -36.0, y + fx.TABLE_TOP)
    # ---------------------------------------------------------- the foyer
    stamp(b, fx.sofa("#7a1a2a", 7.0, 3.2), 44.0, ZM + P / 2.0 + PAINT + 1.6, y, 0)
    stamp(b, fx.display_case(5.0, 3.0, 3.2), 40.0, 8.0, y)
    for k in range(3):
        b.box([38.6 + k * 1.4, y + 3.26 + 0.4, 8.0], [0.8, 0.8, 0.1], "#f2c230", material="metal")
    place(b, "grandfather_clock", 56.6, 27.4, y, 2)
    place(b, "rose_vase", 24.2, 1.0, y)
    # ---------------------------------------------------------- the office
    y = F2
    stamp(b, fx.sofa("#5a3a24", 7.0, 3.2), 8.0, IZ1 - PAINT - 1.6, y, 2)
    stamp(b, fx.table(5.0, 3.0, top=OAK_DARK, legs=OAK_DARK, h=1.8), 8.0, 21.6, y)
    place(b, "goblet", 7.0, 21.6, y + 1.8)
    place(b, "cloche", 9.4, 21.6, y + 1.8)
    place(b, "grandfather_clock", XS + P / 2.0 + PAINT + 1.2, 3.0, y, 1)
    place(b, "hat_stand", -3.4, 24.0, y)
    place(b, "floor_lamp", 19.6, 20.4, y)
    place(b, "marble_bust", -2.8, -2.6, y)
    # ---------------------------------------------------------- the staff room
    place(b, "television", 30.0, ZM + P / 2.0 + PAINT + 1.1, y)
    stamp(b, fx.sofa("#6a6a3a", 7.0, 3.2), 30.0, 5.0, y, 2)
    place(b, "water_cooler", 46.0, ZM + P / 2.0 + PAINT + 1.1, y)
    for x, q in ((30.0, 1), (38.0, 3)):
        place(b, "dining_chair", x, 22.0, y, q)
    stamp(b, fx.counter(6.0, d=3.0, body="#c8d0d8", top="#8a8f96", doors="#b8c0c8"), 40.0, IZ1 - PAINT - 1.5, y, 2)
    place(b, "toaster", 38.6, IZ1 - PAINT - 1.5, y + fx.COUNTER_TOP, 2)
    place(b, "radio", 41.6, IZ1 - PAINT - 1.5, y + fx.COUNTER_TOP, 2)
    place(b, "hat_stand", 24.0, 7.0, y)
    place(b, "umbrella_stand", 24.0, 20.4, y)
    # ---------------------------------------------------------- the dry store
    tops = [y + t for t in fx.shelf_tops(3)]
    for z, q in ((-18.0, 0), (-32.0, 2)):
        stamp(b, fx.shelf_unit(18.0, 3, d=2.4, colour="#8a6a44", metal=False), -16.0, z, y, q)
        for i, x in enumerate((-22.0, -16.0, -10.0)):
            for lv in (1, 2, 3):
                k = ["cereal_box", "toilet_rolls", "cookie_jar", "flour_sack", "wine_bottle"][(i * 2 + lv + q) % 5]
                if k == "flour_sack" and lv == 3:
                    k = "cereal_box"
                place(b, k, x, z, tops[lv], q)
    for x, z, k, q in ((-44.0, -14.0, "box_pallet", 0), (-50.0, -14.0, "box_pallet", 1), (-4.0, -14.0, "trolley", 1),
                       (6.0, -40.0, "pedal_bin", 0), (-56.0, -10.0, "flour_sack", 0)):
        place(b, k, x, z, y, q)
    for cy in (1.3, 3.9):
        b.box([-30.4, y + cy, -43.0], [2.6, 2.6, 2.6], "#a07a52", decal="crate_logo")
    # ---------------------------------------------------------- the laundry
    for z in (-38.2, -34.4):
        stamp(b, wash_machine(), IX1 - PAINT - 1.8, z, y, 3)
    stamp(b, [B(0.0, 2.6, 0.0, 6.0, 0.2, 1.6, "#d8dce2"), B(-2.4, 0.0, 0.0, 0.2, 2.6, 1.2, "#8a8f96", m="metal"),
              B(2.4, 0.0, 0.0, 0.2, 2.6, 1.2, "#8a8f96", m="metal"), B(1.6, 2.8, 0.0, 1.6, 0.6, 1.0, "#c8ccd2", m="metal")],
          40.0, -16.0, y)
    stamp(b, [B(-2.8, 0.0, 0.0, 0.2, 5.6, 0.2, "#c8ccd2", m="metal"), B(2.8, 0.0, 0.0, 0.2, 5.6, 0.2, "#c8ccd2", m="metal"),
              B(0.0, 5.4, 0.0, 5.8, 0.2, 0.2, "#c8ccd2", m="metal"), B(-1.4, 2.8, 0.1, 1.8, 2.6, 0.06, "#f8f8f4"),
              B(1.4, 3.0, 0.1, 1.8, 2.4, 0.06, "#f0ece4")], 20.0, -16.0, y)
    tops = [y + t for t in fx.shelf_tops(3)]
    stamp(b, fx.shelf_unit(12.0, 3, d=2.4, colour="#b8c0c8"), 34.0, IZ0 + PAINT + 1.3, y)
    for lv in (1, 2, 3):
        for dx in (-3.5, 0.0, 3.5):
            b.box([34.0 + dx, tops[lv] + 0.5, IZ0 + PAINT + 1.3], [2.6, 1.0, 1.8], "#f8f8f4")
    for x, z, k in ((48.0, -20.0, "wet_floor"), (56.0, -24.0, "pedal_bin"), (28.0, -12.0, "laundry_basket")):
        place(b, k, x, z, y)


def _roof_more(b: ArenaArea) -> None:
    """The roof garden's glasshouse, its pergola, deck chairs, the tank."""
    y = ROOF
    gx0, gx1, gz0, gz1 = -40.0, -20.0, -30.0, -19.0
    glass = "#cfe8f0"
    for z in (gz0 + 0.2,):
        b.box([(gx0 + gx1) / 2.0, y + 4.0, z], [gx1 - gx0, 8.0, 0.4], glass, material="glass", alpha=0.35)
    for x in (gx0 + 0.2, gx1 - 0.2):
        b.box([x, y + 4.0, (gz0 + gz1) / 2.0], [0.4, 8.0, gz1 - gz0 - 0.8], glass, material="glass", alpha=0.35)
    for a, c in ((gx0 + 0.4, -33.0), (-27.0, gx1 - 0.4)):
        b.box([(a + c) / 2.0, y + 4.0, gz1 - 0.2], [c - a, 8.0, 0.4], glass, material="glass", alpha=0.35)
    b.box([-30.0, y + 7.5, gz1 - 0.2], [6.0, 1.0, 0.4], glass, material="glass", alpha=0.35)
    b.box([(gx0 + gx1) / 2.0, y + 8.2, (gz0 + gz1) / 2.0], [gx1 - gx0, 0.4, gz1 - gz0], glass, material="glass",
          alpha=0.35)
    for x in (gx0, -35.0, -30.0, -25.0, gx1):
        b.box([min(gx1 - 0.15, max(gx0 + 0.15, x)), y + 8.5, (gz0 + gz1) / 2.0], [0.3, 0.2, gz1 - gz0], "#2a3a34",
              material="metal")
    stamp(b, fx.table(12.0, 3.0, top="#8a6a44", legs=OAK_DARK), -30.0, gz0 + 2.4, y)
    for x, k in ((-35.0, "herb_pot"), (-31.0, "venus_trap"), (-27.0, "mandrake_pot")):
        place(b, k, x, gz0 + 2.4, y + fx.TABLE_TOP)
    for x in (-37.0, -23.0):
        stamp(b, fx.raised_bed(3.0, 5.0, plants="#3a7a2a", wood="#8a6a44"), x, -23.0, y)
    # the pergola over the bench, vines along its beams
    for x in (-5.0, 5.0):
        for z in (-13.0, -7.4):
            b.box([x, y + 4.0, z], [0.5, 8.0, 0.5], OAK_DARK)
    for z in (-13.0, -7.4):
        b.box([0.0, y + 8.2, z], [10.5, 0.4, 0.5], OAK_DARK)
    b.box([0.0, y + 8.6, -10.2], [11.0, 0.4, 6.6], "#4a7a3a")
    for x, c in ((-36.0, "#a01e2e"), (-42.0, "#2a4a8a"), (24.0, "#2a7a3a")):
        stamp(b, deck_chair(c), x, -9.6, y, 2)
    # the water tank on its legs in the corner
    for dx in (-2.0, 2.0):
        for dz in (-2.0, 2.0):
            b.box([52.0 + dx, y + 2.0, -40.0 + dz], [0.5, 4.0, 0.5], IRON)
    b.cyl([52.0, y + 7.0, -40.0], [6.0, 6.0, 6.0], "#8a8f96", material="metal")
    b.cone([52.0, y + 11.0, -40.0], [6.2, 2.0, 6.2], "#7a7f86", collide=False)


def _facade_more(b: ArenaArea) -> None:
    """Wrought-iron balconies under the upper windows on the front, the
    door's canopy and its lamps."""
    us = F2 + 1.0
    for a, c in ((-52.0, -46.0), (-38.0, -32.0), (-24.0, -18.0), (-10.0, -4.0), (4.0, 10.0), (16.0, 22.0),
                 (30.0, 36.0), (44.0, 50.0)):
        b.box([(a + c) / 2.0, us - 0.2, Z1 + 0.6], [c - a + 1.2, 0.4, 1.2], LIMESTONE_DARK)
        b.box([(a + c) / 2.0, us + 0.8, Z1 + 1.12], [c - a + 1.2, 1.6, 0.16], "#1a1a1a", decal="netting")
        for x in (a - 0.5, c + 0.5):
            b.box([x, us + 0.8, Z1 + 0.6], [0.16, 1.6, 0.9], "#1a1a1a")
    # the door's two lamps
    for x in (29.4, 38.6):
        b.box([x, F1 + 6.0, Z1 + 0.35], [0.6, 1.4, 0.7], "#1a1a1a", material="metal")
        b.box([x, F1 + 5.0, Z1 + 0.35], [0.5, 0.7, 0.5], "#ffe8b0", material="neon")


def _bay(b: ArenaArea, s: Surfaces) -> None:
    """The delivery bay in the back alley: the seekers' pen, the van parked
    inside, the roller door onto the alley."""
    x0, x1, z0, z1 = BAY
    s.reserve(BAY)
    wall_with(b, "z", x0 + 0.6, 1.2, z0, z1, 0.0, 16.0, LIMESTONE_DARK, (), (), out=-1)
    wall_with(b, "z", x1 - 0.6, 1.2, z0, z1, 0.0, 16.0, LIMESTONE_DARK, (), (), out=1)
    wall_with(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, 0.0, 16.0, LIMESTONE_DARK, (), (), out=-1)
    wall_with(b, "x", z1 - 0.6, 1.2, x0 + 1.2, x1 - 1.2, 0.0, 16.0, LIMESTONE_DARK,
              [(BAY_DOOR[0], BAY_DOOR[1], 0.0, STREET + 10.0)], (), out=1, trims=False)
    slab(b, rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2), STREET, STREET, "#6a6a70")
    slab(b, rect(BAY_DOOR[0], BAY_DOOR[1], z1 - 1.2, z1), STREET, STREET, "#6a6a70")
    slab(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), 17.0, 1.0, ZINC_DARK)
    pen_door(b, "x", z1 - 0.6, BAY_DOOR[0], BAY_DOOR[1], STREET, STREET + 10.0, 0.6, "#8a8f96",
             decal="panels")
    van(b, -117.6, -61.0, "z", colour="#f4f4f4", stripe=CLARET, length=18.0, y=STREET, front=1)
    wall_sign(b, (BAY_DOOR[0] + BAY_DOOR[1]) / 2.0, STREET + 11.6, z1 + 0.4, 12.0, 1.6,
              sign_decal("LIVRAISONS", "#2a2a2a", CREAM, 7.0), "z+", "#2a2a2a")
    place(b, "wine_crate", -92.0, -70.0, STREET, hide=False)
    place(b, "veg_crate", -92.0, -66.0, STREET, hide=False)


def _alley(b: ArenaArea, rng: random.Random) -> None:
    y = STREET
    for x, z, k, q in ((-40.0, -50.0, "bin", 0), (-44.0, -50.0, "bin", 0), (40.0, -50.0, "bin", 0),
                       (63.0, -49.0, "veg_crate", 0), (-28.0, -50.2, "milk_churn", 0),
                       (-32.0, -50.2, "milk_churn", 0), (20.0, -49.6, "baguettes", 0),
                       (6.0, -49.4, "box_pallet", 0), (-56.0, -49.0, "pedal_bin", 0)):
        place(b, k, x, z, PAVE, q)
    for x, z, k, q in ((61.0, -56.0, "wine_crate", 1), (68.0, -54.0, "flour_sack", 0),
                       (-60.0, -56.0, "rope_coil", 0), (-8.0, -57.0, "traffic_cone", 0),
                       (52.0, -60.0, "trolley", 1), (-36.0, -58.0, "wheelbarrow", 1)):
        place(b, k, x, z, y, q)
    for x in (-50.0, 0.0, 30.0, 70.0):
        b.box([x, y + 1.3, -66.0], [2.6, 2.6, 2.6], "#a07a52", decal="crate_logo")
    stamp(b, fx.bench(5.0, wood=OAK, iron=IRON), -4.0, -68.6, y, 0)
    van(b, 20.0, -62.0, "x", colour="#e8c84a", stripe="#2a2a2a", length=16.0, y=y)


def _market(b: ArenaArea, rng: random.Random) -> None:
    """The market hall: iron columns, a glass roof, stalls in rows."""
    x0, x1, z0, z1 = HALL
    y = HALL_TOP
    iron = "#2a4a3a"
    roof_y = y + 18.0
    girder = roof_y - 1.2
    zs = (z0, (z0 + z1) / 2.0, z1)
    for x in range(int(x0), int(x1) + 1, 20):
        for z in zs:
            b.cyl([float(x), (y + girder) / 2.0, z], [1.4, girder - y, 1.4], iron, material="metal")
            b.cyl([float(x), y + 0.4, z], [2.2, 0.8, 2.2], iron, material="metal")
    # girders: along x on the three column lines, along z between them
    for z in zs:
        b.box([(x0 + x1) / 2.0, girder + 0.6, z], [x1 - x0 + 2.0, 1.2, 1.0], iron, material="metal")
    for x in range(int(x0), int(x1) + 1, 20):
        for za, zb in ((zs[0] + 0.5, zs[1] - 0.5), (zs[1] + 0.5, zs[2] - 0.5)):
            b.box([float(x), girder + 0.6, (za + zb) / 2.0], [0.8, 1.2, zb - za], iron, material="metal")
            # an iron bracket under the girder at each column
            for zz, sgn in ((za, 1.0), (zb, -1.0)):
                b.box([float(x), girder - 0.8, zz + sgn * 1.2], [0.5, 1.6, 2.4], iron,
                      material="metal", collide=False)
    # the roof: zinc round the edge, a lantern of glass in the middle
    inner = rect(x0 + 12.0, x1 - 12.0, z0 + 10.0, z1 - 10.0)
    for piece in carve(rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0), [inner]):
        slab(b, piece, roof_y + 1.0, 1.0, ZINC_DARK)
    for piece in carve(rect(x0 + 3.0, x1 - 3.0, z0 + 3.0, z1 - 3.0), [inner]):
        slab(b, piece, roof_y + 2.0, 1.0, ZINC)
    ix0, ix1, iz0, iz1 = inner
    b.box([(ix0 + ix1) / 2.0, roof_y + 0.5, (iz0 + iz1) / 2.0], [ix1 - ix0, 1.0, iz1 - iz0],
          "#a8d0d8", material="glass", alpha=0.35)
    # the lantern's glass sides and its glass top, iron ribs over it
    lt = roof_y + 5.0
    for zz in (iz0 + 0.3, iz1 - 0.3):
        b.box([(ix0 + ix1) / 2.0, (roof_y + 1.0 + lt) / 2.0, zz], [ix1 - ix0, lt - roof_y - 1.0, 0.6],
              "#a8d0d8", material="glass", alpha=0.35)
    for xx in (ix0 + 0.3, ix1 - 0.3):
        b.box([xx, (roof_y + 1.0 + lt) / 2.0, (iz0 + iz1) / 2.0], [0.6, lt - roof_y - 1.0, iz1 - iz0 - 1.2],
              "#a8d0d8", material="glass", alpha=0.35)
    b.box([(ix0 + ix1) / 2.0, lt + 0.3, (iz0 + iz1) / 2.0], [ix1 - ix0, 0.6, iz1 - iz0], "#a8d0d8",
          material="glass", alpha=0.35)
    for k in range(int((ix1 - ix0) // 6.0) + 1):
        xx = ix0 + k * (ix1 - ix0) / int((ix1 - ix0) // 6.0)
        xx = min(ix1 - 0.2, max(ix0 + 0.2, xx))
        b.box([xx, lt + 0.8, (iz0 + iz1) / 2.0], [0.4, 0.4, iz1 - iz0], iron, material="metal")
    b.box([(ix0 + ix1) / 2.0, lt + 1.4, (iz0 + iz1) / 2.0], [ix1 - ix0, 0.8, 0.8], ZINC_DARK)
    # its name over the north and south doors, on the girder's face
    for zz, facing in ((z1 + 0.5, "z+"), (z0 - 0.5, "z-")):
        b.box([0.0, girder - 1.6, zz + (0.15 if facing == "z+" else -0.15) - (0.0)], [27.0, 2.8, 0.3],
              iron, collide=False)
        letters(b, 0.0, girder - 1.6, zz + (0.3 if facing == "z+" else -0.3), "LES HALLES", 2.2, iron,
                "#f2c230", facing=facing)
    colours = ["#2a6a3a", "#a01e2e", "#2a4a8a", "#c8862a"]
    goods = [["veg_crate", "pumpkin", "watermelon"], ["fish_tray", "lobster_tank", "fish_tray"],
             ["cheese_wheel", "ham_leg", "cheese_wheel"], ["baguettes", "croissants", "gateau"]]
    i = 0
    for z in (-128.0, -114.0, -100.0):
        for x in (-40.0, -20.0, 0.0, 20.0, 40.0):
            stamp(b, stall(8.0, colours[i % 4]), x, z, y, 2 if z > -114 else 0)
            for j, dx in enumerate((-2.6, 0.0, 2.6)):
                k = goods[i % 4][j]
                if k == "lobster_tank":
                    place(b, k, x + dx, z + (2.8 if z > -114 else -2.8), y, 2 if z > -114 else 0)
                    continue
                place(b, k, x + dx, z, y + 3.2)
            i += 1
    for x, z, k in ((-46.0, -136.0, "veg_crate"), (46.0, -136.0, "wine_crate"), (-46.0, -90.0, "flower_pot"),
                    (46.0, -90.0, "baguettes"), (0.0, -137.0, "milk_churn"), (-24.0, -90.4, "pumpkin"),
                    (24.0, -90.4, "veg_crate"), (0.0, -107.0, "menu_easel")):
        place(b, k, x, z, y)


def _streets(b: ArenaArea, rng: random.Random) -> None:
    """The square, the Metro, the kiosks, the boulangerie, the terrace."""
    y = STREET
    # the terrace: a deck in front of the restaurant, planters, tables
    slab(b, rect(-56.0, 56.0, 32.0, 50.0), y + 0.8, 0.8, OAK)
    for x0, x1 in ((-56.0, -40.0), (-32.0, -4.0), (4.0, 28.0), (40.0, 56.0)):
        b.box([(x0 + x1) / 2.0, y + 0.8 + 0.8, 49.0], [x1 - x0, 1.6, 2.0], "#6a4a2a")
        b.sphere([(x0 + x1) / 2.0, y + 0.8 + 2.1, 49.0], [x1 - x0 - 0.4, 1.6, 1.8], "#4a7a3a",
                 collide=False)
    for i, (x, z) in enumerate(((-46.0, 40.0), (-30.0, 38.0), (-14.0, 42.0), (14.0, 38.0),
                                (30.0, 42.0), (46.0, 38.0))):
        stamp(b, bistro_table(), x, z, y + 0.8)
        stamp(b, parasol(AWNING if i % 2 else "#f4ecd8"), x, z, y + 3.8)
        place(b, ["rose_vase", "wine_bottle", "croissants", "cocktail_shaker", "rose_vase",
                  "wine_bottle"][i], x + 0.6, z, y + 3.8)
        for dx, q in ((-3.0, 1), (3.0, 3)):
            place(b, "bistro_chair", x + dx, z, y + 0.8, q)
    place(b, "menu_easel", 0.0, 36.0, y + 0.8)
    # the cellar hatch's rail on the promenade
    hx0, hx1, hz0, hz1 = HATCH
    rail(b, "z", hx0 - 0.25, hz0, hz1, y, IRON, h=3.0, t=0.5)
    rail(b, "z", hx1 + 0.25, hz0, hz1, y, IRON, h=3.0, t=0.5)
    rail(b, "x", hz1 + 0.25, hx0 - 0.5, hx1 + 0.5, y, IRON, h=3.0, t=0.5)
    # lamps and benches on the promenade, a Wallace fountain, a Morris column
    for x in (-110.0, -80.0, 80.0, 110.0, 150.0, -150.0):
        stamp(b, fx.lamp_stand(11.0, colour=IRON), x, 62.0, y)
    for x in (-90.0, 90.0):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, 66.0, y, 0)
    for wx, wz in ((-70.0, -60.0), (130.0, -90.0)):
        b.cyl([wx, y + 0.6, wz], [3.0, 1.2, 3.0], IRON)
        for k in range(4):
            a = k * math.pi / 2.0
            b.box([wx + math.cos(a) * 1.0, y + 1.2 + 2.0, wz + math.sin(a) * 1.0], [0.6, 4.0, 0.6],
                  "#2e5a3a")
        b.cone([wx, y + 5.2 + 0.8, wz], [3.0, 1.6, 3.0], "#2e5a3a")
    for mx, mz in ((-64.0, 40.0), (140.0, -40.0)):
        b.cyl([mx, y + 4.5, mz], [3.6, 9.0, 3.6], "#2e5a3a")
        b.cyl([mx, y + 4.5, mz], [3.7, 6.0, 3.7], "#e8dcc0", decal="sp_coins", collide=False)
        b.cone([mx, y + 9.0 + 1.0, mz], [4.2, 2.0, 4.2], "#2e5a3a", collide=False)
    # the Metro: its green iron arch, the steps down, the shut gate below
    mx0, mx1, mz0, mz1 = METRO
    flight(b, "z", mz0, mz0 + 14.0, mx0, mx1, STREET, 0.0, LIMESTONE_DARK, fill=0.0, rise=1.0)
    b.box([(mx0 + mx1) / 2.0, 4.0, mz1 - 0.5], [mx1 - mx0, 8.0, 1.0], IRON, decal="netting")
    for x in (mx0 - 0.5, mx1 + 0.5):
        b.box([x, y + 4.0, mz0 + 0.5], [1.0, 8.0, 1.0], "#2e5a3a")
    b.box([(mx0 + mx1) / 2.0, y + 8.4, mz0 + 0.5], [mx1 - mx0 + 2.0, 0.8, 1.0], "#2e5a3a")
    wall_sign(b, (mx0 + mx1) / 2.0, y + 9.6, mz0 + 0.5, 11.0, 1.4,
              sign_decal("METROPOLITAIN", "#2e5a3a", "#f2c230", 7.8), "z+", "#2e5a3a")
    place(b, "lantern", (mx0 + mx1) / 2.0, mz1 - 2.0, 0.0)
    # the square: the bandstand on its plinth, hedges, plane trees
    sx0, sx1, sz0, sz1 = SQUARE
    sy = STREET + 1.4
    b.cyl([-115.0, sy + 0.8, -15.0], [20.0, 1.6, 20.0], LIMESTONE)
    for k in range(8):
        a = k * math.pi / 4.0
        b.cyl([-115.0 + math.cos(a) * 8.6, sy + 1.6 + 4.75, -15.0 + math.sin(a) * 8.6], [0.8, 9.5, 0.8],
              "#2e5a3a", material="metal")
    b.cyl([-115.0, sy + 11.4, -15.0], [21.0, 0.6, 21.0], "#2e5a3a")
    b.cone([-115.0, sy + 11.7 + 3.0, -15.0], [21.0, 6.0, 21.0], "#3a6a4a", collide=False)
    for x, z in ((-146.0, -46.0), (-84.0, -46.0), (-146.0, 16.0), (-84.0, 16.0), (-146.0, -15.0)):
        b.tree(x, z, sy, 1.5, leaf_c="#4a7a3a")
    for x, z, q in ((-132.0, -15.0, 1), (-98.0, -15.0, 3)):
        stamp(b, fx.bench(6.0, wood=OAK, iron=IRON), x, z, sy, q)
    for x, z, k in ((-115.0, -15.0, "menu_easel"), (-140.0, 8.0, "flower_pot"), (-90.0, -40.0, "flower_pot"),
                    (-120.0, -42.0, "garden_gnome"), (-110.0, 12.0, "birdbath")):
        place(b, k, x, z, sy + (1.6 if k == "menu_easel" else 0.0))
    # plane trees along the streets
    for x, z in ((-80.0, 36.0), (80.0, 36.0), (-160.0, -80.0), (160.0, -84.0), (-60.0, -142.0),
                 (68.0, 60.0), (142.0, 4.0)):
        b.tree(x, z, y, 1.5, leaf_c="#4a7a3a")
    # the flower stall and the newspaper kiosk
    stamp(b, stall(8.0, "#c83a6a"), 136.0, 20.0, y, 3)
    for dz, k in ((-2.5, "rose_vase"), (0.0, "flower_pot"), (2.5, "rose_vase")):
        place(b, k, 136.0, 20.0 + dz, y + 3.2)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 7.0, 5.0, "#2e5a3a"), B(0.0, 7.0, 0.0, 7.0, 0.6, 6.0, "#244a2e"),
              B(0.0, 3.0, 2.55, 4.6, 3.0, 0.06, "#f4f0e8", dec="sp_coins")], -74.0, 6.0, y)
    for x, z, k, q in ((-70.0, 11.6, "baguettes", 0), (60.0, 56.0, "bin", 0), (-60.0, 56.0, "bin", 0),
                       (100.0, 40.0, "menu_easel", 0), (-100.0, 50.0, "rope_coil", 0),
                       (120.0, 52.0, "flower_pot", 0), (-160.0, 40.0, "lantern", 0),
                       (164.0, -60.0, "wine_crate", 0), (90.0, 10.0, "baguettes", 0)):
        place(b, k, x, z, y, q)


def _shop(b: ArenaArea, s: Surfaces) -> None:
    """The boulangerie: a shop you can walk into, its bread in the window."""
    x0, x1, z0, z1 = SHOP
    top = F1 + 11.0
    wall_with(b, "z", x0 + 0.6, 1.2, z0, z1, STREET, top + 9.0, "#e8d8c0", [(-26.0, -18.0, 0.0, F1 + 9.0)],
              [(-14.0, -8.0, F1 + 2.0, F1 + 9.0), (-14.0, -8.0, top + 2.0, top + 7.0),
               (-34.0, -28.0, top + 2.0, top + 7.0)], out=-1)
    wall_with(b, "z", x1 - 0.6, 1.2, z0, z1, STREET, top + 9.0, "#e8d8c0", (),
              [(-34.0, -26.0, top + 2.0, top + 7.0)], out=1)
    wall_with(b, "x", z0 + 0.6, 1.2, x0 + 1.2, x1 - 1.2, STREET, top + 9.0, "#e8d8c0", (), (), out=-1)
    wall_with(b, "x", z1 - 0.6, 1.2, x0 + 1.2, x1 - 1.2, STREET, top + 9.0, "#e8d8c0",
              [(96.0, 104.0, 0.0, F1 + 9.0)],
              [(84.0, 94.0, F1 + 1.6, F1 + 9.0), (106.0, 116.0, F1 + 1.6, F1 + 9.0),
               (86.0, 92.0, top + 2.0, top + 7.0), (108.0, 114.0, top + 2.0, top + 7.0)], out=1,
              frame="#3a5a8a")
    inner = rect(x0 + 1.2, x1 - 1.2, z0 + 1.2, z1 - 1.2)
    slab(b, inner, F1, F1 - STREET, "#8a6a44")
    for a, c in ((96.0, 104.0),):
        slab(b, rect(a, c, z1 - 1.2, z1), F1, F1 - STREET, LIMESTONE)
    slab(b, rect(x0, x0 + 1.2, -26.0, -18.0), F1, F1 - STREET, LIMESTONE)
    tiled(b, inner, F1, "#c8a878", "tiles", 8.0)
    slab(b, inner, top + 1.0, 1.0, "#e8e0d0")
    slab(b, rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), top + 10.0, 1.0, ZINC_DARK)
    stepped_roof(b, rect(x0 - 0.8, x1 + 0.8, z0 - 0.8, z1 + 0.8), top + 10.0, ZINC, tiers_n=3,
                 rise=2.0)
    letters(b, 100.0, F1 + 11.6, z1 + 0.35, "BOULANGERIE", 1.6, "#3a5a8a", "#f4ecd8")
    y = F1
    stamp(b, fx.counter(20.0, d=3.0, body="#3a5a8a", top="#f4f0e8", doors="#4a6a9a"), 100.0, -16.0, y)
    stamp(b, fx.display_case(8.0, 3.0, 2.6), 88.0, -9.0, y)
    for x, k in ((94.0, "baguettes"), (100.0, "croissants"), (104.0, "gateau"), (108.0, "macarons")):
        place(b, k, x, -16.0, y + fx.COUNTER_TOP)
    tops = [y + t for t in fx.shelf_tops(2)]
    stamp(b, fx.shelf_unit(20.0, 2, d=2.4, colour="#a07a52", metal=False), 100.0, z0 + 2.6, y)
    for dx, k in ((-6.0, "baguettes"), (0.0, "croissants"), (6.0, "baguettes")):
        place(b, k, 100.0 + dx, z0 + 2.6, tops[1])
        place(b, "croissants" if k == "baguettes" else "gateau", 100.0 + dx, z0 + 2.6, tops[2])
    stamp(b, fx.fireplace(8.0, 7.0, 2.4), x1 - 2.4, -28.0, y, 3)
    place(b, "flour_sack", 84.0, -36.6, y)
    place(b, "flour_sack", 116.0, -10.0, y)
    stamp(b, bistro_table(), 112.0, -8.0, y)
    place(b, "bistro_chair", 112.0, -11.4, y, 0)


CITY_TOP = 34.0               # the next buildings' cornices, round the streets
BRIDGE_DECK = 10.4            # the bridges over the river's ends: out of a jump from the quay
FAR_BANK = 12.0               # the far quay: out of a jump from the river bed
PAVE = STREET + 0.6           # the pavements along the buildings
SHOPS = [("PHARMACIE", "#2a7a3a"), ("TABAC", "#a01e2e"), ("FROMAGERIE", "#c8862a"),
         ("LIBRAIRIE", "#2a4a3a"), ("BRASSERIE", "#7a1a2a"), ("FLEURISTE", "#8a3a6a"),
         ("CHARCUTERIE", "#8a2a2a"), ("PATISSERIE", "#c86a8a"), ("BOUCHERIE", "#a01e2e"),
         ("CAVE A VINS", "#5a1a2a"), ("HOTEL DU QUAI", "#2a3a5a"), ("CAFE DES ARTS", "#2a5a3a"),
         ("QUINCAILLERIE", "#4a4a5a"), ("CHAPELLERIE", "#3a2a4a"), ("EPICERIE", "#5a6a2a"),
         ("COIFFEUR", "#2a5a8a"), ("BIJOUTERIE", "#6a5a2a"), ("CREMERIE", "#4a6a8a")]


def _frontage(b: ArenaArea, rng: random.Random, facing: str, at: float, lo: float, hi: float,
              g: float, skip: Sequence[Tuple[float, float]] = ()) -> None:
    """The fronts of the next buildings, dressed on the inner face of the
    edge wall (the face at ``at``, looking along ``facing``; ``g`` the
    pavement): shopfronts -- a window, a door, a fascia with the name, an
    awning -- with pilasters between them, two floors of windows over them
    with a wrought-iron balcony along the first, an attic row, the
    cornice; a zinc mansard on top with dormers and chimneys.  ``skip``
    leaves stretches of street level plain (a stair down)."""
    sgn = 1.0 if facing.endswith("+") else -1.0
    along_x = facing in ("z+", "z-")

    def put(u: float, y0: float, y1: float, w: float, d0: float, d1: float, colour: str,
            **kw) -> None:
        cd = at + sgn * (d0 + d1) / 2.0
        if along_x:
            b.box([u, (y0 + y1) / 2.0, cd], [w, y1 - y0, d1 - d0], colour, **kw)
        else:
            b.box([cd, (y0 + y1) / 2.0, u], [d1 - d0, y1 - y0, w], colour, **kw)

    def clear(a: float, c: float) -> bool:
        return all(c <= s0 or a >= s1 for s0, s1 in skip)

    stone = ["#d8ccb4", "#e0d4bc", "#cfc2a8", "#d4c8ae"]
    u = lo
    k = rng.randrange(len(SHOPS))
    while u < hi - 8.0:
        w = min(hi - u, rng.choice((18.0, 20.0, 22.0, 24.0)))
        if hi - (u + w) < 10.0:
            w = hi - u
        a, c = u + 0.6, u + w - 0.6
        if clear(u, u + w):
            name, colour = SHOPS[k % len(SHOPS)]
            k += 1
            lit = rng.random() < 0.6
            left = rng.random() < 0.5
            da, dc = (a + 1.0, a + 4.4) if left else (c - 4.4, c - 1.0)
            wa, wc = (dc + 1.0, c - 1.0) if left else (a + 1.0, da - 1.0)
            put((wa + wc) / 2.0, g + 0.6, g + 5.8, wc - wa, 0.0, 0.12, "#ffd8a0" if lit else "#232a36",
                material="neon" if lit else "glass", collide=False)
            for mu in (wa + (wc - wa) / 3.0, wa + 2.0 * (wc - wa) / 3.0):
                put(mu, g + 0.6, g + 5.8, 0.24, 0.12, 0.22, colour, collide=False)
            put((wa + wc) / 2.0, g, g + 0.6, wc - wa + 0.6, 0.0, 0.3, colour)
            put((da + dc) / 2.0, g, g + 6.0, dc - da, 0.0, 0.14, colour, collide=False)
            put((da + dc) / 2.0, g + 4.2, g + 5.6, dc - da - 0.8, 0.14, 0.2,
                "#ffe8b0" if lit else "#3a4250", material="neon" if lit else "glass", collide=False)
            put((a + c) / 2.0, g + 6.3, g + 7.7, c - a - 1.0, 0.0, 0.4, colour,
                decal=sign_decal(name, colour, "#f4ecd8", (c - a - 1.0) / 1.4), collide=False)
            if rng.random() < 0.65:
                awn = rng.choice((colour, "#2a2a2a", "#e8e0d0"))
                put((a + c) / 2.0, g + 8.1, g + 8.5, c - a - 1.0, 0.0, 3.2, awn, collide=False)
                put((a + c) / 2.0, g + 7.5, g + 8.1, c - a - 1.0, 3.0, 3.2, awn, collide=False)
        if u + w < hi - 0.1:
            put(u + w, g, g + 9.0, 1.2, 0.0, 0.14, stone[0], collide=False)
        u += w
    # the string course, the balcony along the first floor, the cornice
    put((lo + hi) / 2.0, g + 9.0, g + 9.8, hi - lo, 0.0, 0.5, stone[2], collide=False)
    put((lo + hi) / 2.0, g + 10.4, g + 10.8, hi - lo, 0.0, 1.2, "#1a1a1a", collide=False)
    put((lo + hi) / 2.0, g + 10.8, g + 11.8, hi - lo, 1.05, 1.2, "#1a1a1a", collide=False)
    put((lo + hi) / 2.0, CITY_TOP - 1.0, CITY_TOP, hi - lo, 0.0, 1.0, stone[2], collide=False)
    floors = [(g + 10.8, g + 15.0, 3.0), (g + 16.8, g + 20.6, 2.8), (g + 22.4, g + 25.2, 2.4)]
    n = int((hi - lo - 4.0) // 7.0)
    for f, (y0, y1, ww) in enumerate(floors):
        for i in range(n):
            wu = lo + 2.0 + (i + 0.5) * (hi - lo - 4.0) / n
            lit = rng.random() < 0.3
            put(wu, y0, y1, ww, 0.0, 0.1, rng.choice(("#ffd890", "#ffe8c0", "#ffc070")) if lit else "#262c38",
                material="neon" if lit else "glass", collide=False)
            put(wu, y1, y1 + 0.5, ww + 0.8, 0.0, 0.3, stone[1], collide=False)
            if f == 1 and rng.random() < 0.4:
                put(wu, y0, y0 + 1.0, ww + 0.6, 0.0, 0.7, "#1a1a1a", collide=False)
    # the mansard on the wall's top: zinc in two steps, dormers, chimneys
    m = b.margin
    put((lo + hi) / 2.0, CITY_TOP, CITY_TOP + 4.0, hi - lo, -m + 0.5, -1.0, "#4a5260", collide=False)
    put((lo + hi) / 2.0, CITY_TOP + 4.0, CITY_TOP + 7.0, hi - lo, -m + 0.5, -4.0, "#5a6270", collide=False)
    n = int((hi - lo) // 12.0)
    for i in range(n):
        du = lo + (i + 0.5) * (hi - lo) / n
        put(du, CITY_TOP, CITY_TOP + 4.2, 3.4, -1.0, 0.4, stone[3], collide=False)
        lit = rng.random() < 0.4
        put(du, CITY_TOP + 0.8, CITY_TOP + 3.4, 1.8, 0.4, 0.5, "#ffd890" if lit else "#262c38",
            material="neon" if lit else "glass", collide=False)
        put(du, CITY_TOP + 4.2, CITY_TOP + 4.8, 4.0, -1.2, 0.6, "#3a4250", collide=False)
        if i % 2 == 0:
            cu = du + (hi - lo) / n / 2.0
            put(cu, CITY_TOP + 7.0, CITY_TOP + 11.0, 3.0, -8.0, -5.0, "#b86a4a", collide=False)
            for dx in (-0.8, 0.8):
                put(cu + dx, CITY_TOP + 11.0, CITY_TOP + 12.2, 0.6, -6.8, -6.2, TERRACOTTA, collide=False)


def _landmark_roofs(b: ArenaArea, rng: random.Random) -> None:
    """Paris round about, beyond the walls: rows of roofs at one height,
    and over them Sacré-Coeur on its hill, Notre-Dame's towers and the
    Panthéon's dome.  None of it collides."""
    hx, hz = b.half_x + b.margin, b.half_z + b.margin
    cream = ["#d8ccb4", "#cfc2a8", "#e0d4bc", "#c8bca4", "#bfb39b"]
    for side in ("x-", "x+", "z-"):
        along_x = side == "z-"
        sgn = -1.0 if side.endswith("-") else 1.0
        lo, hi = (-hx - 60.0, hx + 60.0) if along_x else (-hz - 60.0, RIVER[2] + 20.0)
        for ring, dist in enumerate((20.0, 70.0)):
            n = int((hi - lo) // 46.0)
            for i in range(n):
                u = lo + (i + 0.5) * (hi - lo) / n + rng.uniform(-6.0, 6.0)
                d = (hz if along_x else hx) + dist + rng.uniform(4.0, 30.0)
                x, z = (u, sgn * d) if along_x else (sgn * d, u)
                w, dp = rng.uniform(36.0, 52.0), rng.uniform(26.0, 40.0)
                h = rng.uniform(38.0, 48.0) + ring * 6.0
                sink = 2.4 + (i % 7) * 0.13 + ring * 0.05
                sx, sz = (w, dp) if along_x else (dp, w)
                b.box([x, h / 2.0 - sink / 2.0, z], [sx, h + sink, sz], rng.choice(cream), collide=False)
                b.box([x, h + 2.5, z], [sx - 4.0, 5.0, sz - 4.0], "#4a5260", collide=False)
                b.box([x + rng.uniform(-8, 8), h + 7.0, z + rng.uniform(-6, 6)], [3.0, 4.0, 2.0], "#b86a4a",
                      collide=False)
                for slot in range(3):
                    if rng.random() < 0.6:
                        wu = (slot - 1) * w / 3.0
                        wy = rng.uniform(14.0, h - 6.0)
                        if along_x:
                            b.box([x + wu, wy, z - sgn * (dp / 2.0 + 0.06)], [2.6, 3.2, 0.12], "#ffd890",
                                  material="neon", collide=False)
                        else:
                            b.box([x - sgn * (dp / 2.0 + 0.06), wy, z + wu], [0.12, 3.2, 2.6], "#ffd890",
                                  material="neon", collide=False)
    # Sacré-Coeur on Montmartre, to the north
    sx, sz = -70.0, -340.0
    b.sphere([sx, -40.0, sz], [300.0, 170.0, 160.0], "#3a4a3a", collide=False)
    b.box([sx, 58.0, sz], [60.0, 24.0, 36.0], "#f4f0e8", collide=False)
    b.cyl([sx, 76.0, sz], [24.0, 14.0, 24.0], "#f4f0e8", collide=False)
    b.sphere([sx, 88.0, sz], [26.0, 30.0, 26.0], "#f8f4ec", collide=False)
    b.cyl([sx, 106.0, sz], [5.0, 8.0, 5.0], "#f4f0e8", collide=False)
    b.cone([sx, 113.0, sz], [3.0, 7.0, 3.0], "#f4f0e8", collide=False)
    for dx, dz in ((-20.0, 10.0), (20.0, 10.0), (-20.0, -10.0), (20.0, -10.0)):
        b.cyl([sx + dx, 72.0, sz + dz], [9.0, 4.0, 9.0], "#f4f0e8", collide=False)
        b.sphere([sx + dx, 77.0, sz + dz], [10.0, 10.0, 10.0], "#f8f4ec", collide=False)
    b.box([sx, 92.0, sz - 26.0], [10.0, 44.0, 10.0], "#f4f0e8", collide=False)
    b.sphere([sx, 116.0, sz - 26.0], [9.0, 10.0, 9.0], "#f8f4ec", collide=False)
    # Notre-Dame, its two square towers and its spire, to the east
    nx, nz = 390.0, -40.0
    b.box([nx + 20.0, 22.0, nz], [110.0, 44.0, 34.0], "#b8b0a0", collide=False)
    b.box([nx + 20.0, 46.0, nz], [104.0, 6.0, 28.0], "#6a6e78", collide=False)
    for dz in (-12.0, 12.0):
        b.box([nx - 40.0, 36.0, nz + dz], [16.0, 72.0, 14.0], "#b8b0a0", collide=False)
        b.box([nx - 40.0, 73.0, nz + dz], [17.0, 2.0, 15.0], "#a8a090", collide=False)
    b.cone([nx + 30.0, 70.0, nz], [6.0, 44.0, 6.0], "#5a5e68", collide=False)
    b.cyl([nx - 48.06, 40.0, nz], [12.0, 0.12, 12.0], "#4a5a9a", collide=False, r=[0.0, 0.0, 1.5708])
    # the Panthéon's dome, to the west
    px, pz = -380.0, -100.0
    b.box([px, 20.0, pz], [60.0, 40.0, 60.0], "#d8ccb4", collide=False)
    b.cyl([px, 50.0, pz], [34.0, 20.0, 34.0], "#d8ccb4", collide=False)
    b.sphere([px, 64.0, pz], [34.0, 30.0, 34.0], "#c8c0b0", collide=False)
    b.cyl([px, 82.0, pz], [6.0, 8.0, 6.0], "#d8ccb4", collide=False)
    b.cone([px, 89.0, pz], [5.0, 6.0, 5.0], "#c8c0b0", collide=False)


def _left_bank(b: ArenaArea, rng: random.Random) -> None:
    """Across the river: the far quay wall, solid, its lamps and trees, and
    the row of buildings along the quai on the other side."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    far, top = hz, FAR_BANK
    b.box([0.0, top / 2.0, far + m / 2.0], [2 * (hx + m), top, m], LIMESTONE_DARK)
    b.box([0.0, top + 0.6, far + 0.6], [2 * (hx + m), 1.2, 1.2], LIMESTONE)
    for x in range(-165, 166, 30):
        b.cyl([float(x), top + 5.5, far + 4.0], [0.5, 11.0, 0.5], IRON, collide=False)
        b.sphere([float(x), top + 11.4, far + 4.0], [1.4, 1.4, 1.4], "#ffe8b0", material="neon",
                 collide=False)
    for x in range(-150, 151, 40):
        b.cyl([float(x), top + 4.0, far + 10.0], [1.0, 8.0, 1.0], "#5a4030", collide=False)
        b.sphere([float(x), top + 11.0, far + 10.0], [10.0, 8.0, 10.0], "#3e6a34", collide=False)
    cream = ["#d8ccb4", "#cfc2a8", "#e0d4bc", "#c8bca4"]
    front = far + m
    x = -300.0
    while x < 300.0:
        w = rng.uniform(34.0, 50.0)
        h = rng.uniform(44.0, 50.0)
        cx = x + w / 2.0
        b.box([cx, h / 2.0 - 1.0, front + 16.0], [w - 0.4, h + 2.0, 32.0], rng.choice(cream), collide=False)
        b.box([cx, h + 2.5, front + 17.0], [w - 4.0, 5.0, 28.0], "#4a5260", collide=False)
        b.box([cx, h - 0.6, front - 0.4], [w - 0.4, 1.2, 0.8], "#bfb39b", collide=False)
        b.box([cx, top + 3.4, front - 0.06], [w - 6.0, 4.2, 0.12], "#ffd8a0" if rng.random() < 0.5 else "#2a3040",
              material="neon", collide=False)
        for row, (y0, y1) in enumerate(((20.0, 24.6), (27.0, 31.0), (33.4, 37.0))):
            for k in range(int(w // 7.0)):
                wx = x + 3.5 + k * 7.0
                lit = rng.random() < 0.35
                b.box([wx, (y0 + y1) / 2.0, front - 0.06], [2.6, y1 - y0, 0.12],
                      rng.choice(("#ffd890", "#ffc070")) if lit else "#262c38",
                      material="neon" if lit else "glass", collide=False)
            if row == 0:
                b.box([cx, y0 + 0.5, front - 0.4], [w - 2.0, 1.0, 0.8], "#1a1a1a", collide=False)
        b.box([x + rng.uniform(6, w - 6), h + 7.0, front + 14.0], [3.0, 4.0, 2.0], "#b86a4a", collide=False)
        x += w


def _bridges(b: ArenaArea) -> None:
    """The river's two ends: a stone bridge over each, solid down to the
    bed, so the Seine leaves the place under an arch rather than off the
    edge of the world."""
    hx, m = b.half_x, b.margin
    z0, z1 = RIVER[2], RIVER[3]
    shelf = z0 + 5.0
    deck = BRIDGE_DECK
    for sgn in (-1.0, 1.0):
        x0, x1 = sorted((sgn * hx, sgn * (hx + m - 0.1)))
        cx, w = (x0 + x1) / 2.0, x1 - x0
        b.box([cx, (-1.5 + deck) / 2.0, (z0 + shelf) / 2.0], [w, deck + 1.5, shelf - z0], LIMESTONE_DARK)
        b.box([cx, (BED + deck) / 2.0, (shelf + z1) / 2.0], [w, deck - BED, z1 - shelf], LIMESTONE_DARK)
        b.box([cx, deck + 0.8, (z0 + z1) / 2.0], [w, 1.6, z1 - z0], LIMESTONE)
        # the arch drawn on its face, dark water under it
        face = sgn * (hx - 0.06)
        mid = (z0 + z1) / 2.0
        b.box([face, 1.4, mid], [0.12, 4.8, 24.0], "#141a22", collide=False)
        b.cyl([face, 3.8, mid], [8.0, 0.12, 24.0], "#141a22", collide=False, r=[0.0, 0.0, 1.5708])
        b.box([face, deck - 0.6, mid], [0.12, 1.2, z1 - z0], LIMESTONE, collide=False)
        for lz in (z0 + 4.0, z1 - 4.0):
            b.cyl([sgn * (hx + 2.0), deck + 1.6 + 5.0, lz], [0.5, 10.0, 0.5], IRON, collide=False)
            b.sphere([sgn * (hx + 2.0), deck + 1.6 + 10.4, lz], [1.4, 1.4, 1.4], "#ffe8b0",
                     material="neon", collide=False)


def _eiffel(b: ArenaArea) -> None:
    """The Eiffel Tower across the river: four legs on their arches, the
    first and second floors, the shaft and the spire.  Its lights are a rig
    (chef_eiffel)."""
    ex, ez = -90.0, 330.0
    rust = "#7a4a34"
    for dx, dz in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        b.box([ex + dx * 10.0, 26.0, ez + dz * 10.0], [4.4, 54.0, 4.4], rust, collide=False,
              r=[-dz * 0.16, 0.0, dx * 0.16], decal="netting")
    # the great arches between the legs, in five pieces each
    for k in range(5):
        a = math.pi * (k + 0.5) / 5.0
        ax, ay = math.cos(a) * 10.0, 28.6 + math.sin(a) * 21.4
        for dz in (-12.0, 12.0):
            b.box([ex + ax, ay, ez + dz], [7.4, 1.4, 1.4], rust, collide=False, r=[0.0, 0.0, a - math.pi / 2.0])
        for dx in (-12.0, 12.0):
            b.box([ex + dx, ay, ez + ax], [1.4, 1.4, 7.4], rust, collide=False, r=[a - math.pi / 2.0, 0.0, 0.0])
    b.box([ex, 52.0, ez], [30.0, 3.0, 30.0], rust, collide=False)
    for dx, dz in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        b.box([ex + dx * 4.4, 80.0, ez + dz * 4.4], [2.6, 56.0, 2.6], rust, collide=False,
              decal="netting")
    b.box([ex, 108.0, ez], [16.0, 2.4, 16.0], rust, collide=False)
    b.box([ex, 150.0, ez], [5.4, 84.0, 5.4], rust, collide=False, decal="netting")
    b.box([ex, 192.0, ez], [7.0, 2.0, 7.0], rust, collide=False)
    b.cone([ex, 200.0, ez], [3.0, 16.0, 3.0], rust, collide=False)


def _edges(b: ArenaArea, rng: random.Random) -> None:
    """The edge of the place: the next buildings round the streets (solid,
    as thick as the margin, dressed as shops and flats), the bridges over
    the river's ends, the far bank, and Paris beyond."""
    hx, hz, m = b.half_x, b.half_z, b.margin
    stone = "#d8ccb4"
    river = RIVER[2]
    for sgn in (-1.0, 1.0):
        b.box([sgn * (hx + m / 2.0), CITY_TOP / 2.0, (-hz - m + river) / 2.0], [m, CITY_TOP, river + hz + m],
              stone)
    b.box([0.0, CITY_TOP / 2.0, -hz - m / 2.0], [2 * hx, CITY_TOP, m], stone)
    _frontage(b, rng, "x+", -hx, -hz + 1.4, QUAY_WALL - 0.7, PAVE,
              skip=[(WEST_STAIRS[2] - 2.0, QUAY_WALL)])
    _frontage(b, rng, "x-", hx, -hz + 1.4, QUAY_WALL - 0.7, PAVE,
              skip=[(EAST_STAIRS[2] - 2.0, QUAY_WALL)])
    _frontage(b, rng, "z+", -hz, -hx + 1.4, hx - 1.4, PAVE)
    # the embankment's arches along the quay's two ends
    for sgn in (-1.0, 1.0):
        for z in (84.0, 100.0):
            b.box([sgn * (hx - 0.06), 3.0, z], [0.12, 5.4, 8.0], "#141a22", collide=False)
    _bridges(b)
    _left_bank(b, rng)
    _landmark_roofs(b, rng)
    _eiffel(b)
    skirt_ring(b, "#4a4a52")


# ================================================================ moving things
def _rigs(b: ArenaArea) -> None:
    # the weather: rain off the river, low cloud, the city's glow
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="rain", wind=[0.5, 0.8], sound="pp_chef_rain")
    rig(b, "pp_clouds", 0.0, 0.0, 0.0, n=14, span=700.0, h=160.0, colour="#5a5a6e", a=0.7, speed=4.0)
    rig(b, "chef_eiffel", -90.0, 0.0, 330.0)
    # the kitchen: the brigade on the line and at the pass, the flambes, the
    # steam, and the little chef who lives behind the skirting
    rig(b, "chef_brigade", -41.0, F1, IZ0 + PAINT + 5.6, pass_p=(-28.0, F1, -11.2),
        island_p=(-31.0, F1, -29.6))
    rig(b, "chef_flambe", -41.0, F1 + 3.2, IZ0 + 2.4, spots_xz=[[-47.0, IZ0 + 2.4], [-35.0, IZ0 + 2.4]])
    for x in (-47.0, -35.0):
        rig(b, "pp_smoke", x, F1 + 5.0, IZ0 + 2.4, colour="#f0f0f0", n=7, rise=1.6, size=1.6, a=0.3)
    rig(b, "chef_rat", -24.0, F1, IZ0 + PAINT, crumb_p=(-21.0, F1, -37.0))
    # the dining room: waiters on their rounds, the diners, the barman, the
    # chandeliers; upstairs the pianist in the salon
    rig(b, "chef_waiters", -20.0, F1, 12.0,
        route_path=[(-4.0, F1, -2.5), (-9.0, F1, 8.0), (-9.0, F1, 25.5), (-37.0, F1, 25.5),
                    (-37.0, F1, 6.0), (-23.0, F1, 6.0), (-23.0, F1, -1.5)])
    half = math.pi / 2.0
    rig(b, "chef_diners", -20.0, F1, 12.0,
        seats_xz=[[-44.0, 16.0, 0.0], [-48.0, 20.0, half], [-30.0, 16.0, math.pi], [-26.0, 12.0, -half],
                  [-16.0, 16.0, 0.0], [-20.0, 20.0, half], [-2.0, 16.0, math.pi], [2.0, 12.0, -half]])
    rig(b, "chef_barman", 10.0, F1, 25.0, yaw=math.pi)
    rig(b, "chef_chandelier", -20.0, C1 - 2.9, 12.0)
    rig(b, "chef_chandelier", -32.0, C2 - 2.9, 12.0)
    rig(b, "chef_pianist", -50.0, F2, 21.2)
    # the roof: the bees at their hives, a cat among the herbs, the aprons on the line
    rig(b, "chef_bees", -53.0, ROOF + 2.0, -12.0)
    rig(b, "chef_bees", 44.0, ROOF + 2.0, -12.0, n=8)
    rig(b, "chef_cat", 16.0, ROOF, -28.0,
        route_path=[(16.0, ROOF, -28.0), (34.0, ROOF, -26.0), (54.0, ROOF, -26.0), (54.0, ROOF, -20.0),
                    (30.0, ROOF, -16.0), (8.0, ROOF, -16.0), (-6.0, ROOF, -24.0), (-14.0, ROOF, -30.0),
                    (-2.0, ROOF, -38.0), (14.0, ROOF, -38.0)])
    rig(b, "chef_washing", 37.0, ROOF, -41.6, w=26.0)
    # the town: the baker, the kiosk, the pigeons, the scooter, the market, its clock
    rig(b, "chef_baker", 100.0, F1, -19.2, oven_p=(113.4, F1, -28.0))
    rig(b, "chef_kiosk", -74.0, STREET, 9.6)
    rig(b, "chef_pigeons", -20.0, HALL_TOP, -82.0, n=10)
    rig(b, "chef_pigeons", 90.0, STREET, 50.0, n=8)
    rig(b, "chef_pigeons", -100.0, STREET + 1.4, 8.0, n=7)
    rig(b, "chef_scooter", 0.0, STREET, 57.0, span=140.0)
    rig(b, "chef_2cv", -74.0, STREET, 54.0)
    rig(b, "chef_market", 0.0, HALL_TOP, -114.0)
    rig(b, "chef_carousel", CAROUSEL[0], STREET + 1.2, CAROUSEL[1])
    rig(b, "chef_petanque", (PIT[0] + PIT[1]) / 2.0, STREET - 0.4, (PIT[2] + PIT[3]) / 2.0)
    rig(b, "chef_clock", 0.0, 18.6, HALL[3])
    rig(b, "chef_mime", -110.5, STREET + 1.4 + 1.6, -15.0, yaw=half)
    for x in (-38.0, -22.0, 0.0, 22.0, 38.0):
        rig(b, "chef_festoon", x, STREET + 10.6, Z1 + 4.0, ends_path=[(x, STREET + 10.6, Z1 + 4.0),
                                                                    (x, STREET + 0.8, 48.6)])
    # the quay and the river: the accordionist, the painter, the walkers in
    # the rain, the lovers, the boats, the fish
    rig(b, "chef_accordion", -30.0, 0.2, 92.0, yaw=math.pi)
    rig(b, "chef_painter", 60.0, 0.2, 99.0, yaw=-0.58)
    rig(b, "chef_umbrellas", 0.0, 0.2, 106.0, n=6)
    rig(b, "chef_lovers", -22.0, 0.2, 110.0)
    rig(b, "chef_boats", 0.0, WATER_Y, 142.0)
    rig(b, "chef_fish", 0.0, WATER_Y, 132.0)
    for x, z in ((-110.0, 62.0), (-80.0, 62.0), (80.0, 62.0), (110.0, 62.0), (150.0, 62.0),
                 (-150.0, 62.0)):
        rig(b, "chef_puddle", x, STREET + 0.05, z + 3.0)
    for x in range(-150, 151, 30):
        if x != 0:
            rig(b, "chef_puddle", float(x), 0.25, QUAY_WALL + 9.0)
    for x in (-44.0, -24.0, -4.0, 16.0, 36.0):
        rig(b, "pp_glow", x, ROOF + 3.8, Z1 + 0.37, size=[3.0, 2.6, 0.06], colour="#ffd890", flicker=1)
    for x, z in ((-50.0, 6.0), (-20.0, 4.0), (10.0, 6.0), (40.0, 4.0)):
        rig(b, "pp_smoke", x, ROOF + 10.4 + 5.2, z, colour="#b8b8c0", n=6, rise=2.2, size=2.0, a=0.35)
    rig(b, "pp_smoke", (METRO[0] + METRO[1]) / 2.0, 1.0, METRO[3] - 4.0, colour="#d8d8e0", n=6,
        rise=1.4, size=2.2, a=0.25)
    rig(b, "pp_birds", -100.0, 60.0, -100.0, bird="pigeon", n=7, r=26.0, speed=0.4)


# ================================================================ the meta
def _rooms(b: ArenaArea) -> None:
    """The rooms the inspector knows, each with where he stands in it."""
    rooms = [
        ("the dining room", (IX0, XD, ZM, IZ1), (F1, C1), (-20.0, F1, 8.0)),
        ("the foyer", (XD, IX1, ZM, IZ1), (F1, C1), (36.0, F1, 10.0)),
        ("the kitchen", (IX0, XK, IZ0, ZM), (F1, C1), (-12.0, F1, -18.0)),
        ("the pastry kitchen", (XK, XP, IZ0, ZM), (F1, C1), (16.0, F1, -14.0)),
        ("the pantry", (XP, IX1, IZ0, ZC), (F1, C1), (42.0, F1, -36.0)),
        ("the cold room", (XP, IX1, ZC, ZM), (F1, C1), (40.0, F1, -12.0)),
        ("the private salon", (IX0, XS, ZM, IZ1), (F2, C2), (-30.0, F2, 0.0)),
        ("the chef's office", (XS, XD, ZM, IZ1), (F2, C2), (8.0, F2, 14.0)),
        ("the staff room", (XD, IX1, ZM, IZ1), (F2, C2), (34.0, F2, 2.0)),
        ("the dry store", (IX0, XK, IZ0, ZM), (F2, C2), (-16.0, F2, -22.0)),
        ("the laundry", (XK, IX1, IZ0, ZM), (F2, C2), (40.0, F2, -24.0)),
        ("the roof garden", (X0, X1, Z0, ZM), (ROOF, ROOF + 10.0), (-4.0, ROOF, -26.0)),
        ("the wine cellar", CELLAR, (CELLAR_FLOOR, STREET), (4.0, CELLAR_FLOOR, 44.0)),
        ("the terrace", (-60.0, 60.0, 30.0, 66.0), (STREET, STREET + 8.0), (0.0, STREET + 0.8, 44.0)),
        ("the market hall", HALL, (HALL_TOP, HALL_TOP + 10.0), (0.0, HALL_TOP, -107.0)),
        ("the boulangerie", SHOP, (F1, F1 + 10.0), (100.0, F1, -24.0)),
        ("the barge", HULL, (DECK, DECK + 8.0), (-84.0, DECK, 127.6)),
        ("the back alley", (-84.0, 84.0, -76.0, -46.0), (STREET, STREET + 8.0), (0.0, STREET, -58.0)),
    ]
    out = []
    for name, r, (y0, y1), stop in rooms:
        x0, x1, z0, z1 = r
        out.append({"name": name, "r": [round(x0 + b.ox, 2), round(x1 + b.ox, 2),
                                        round(z0 + b.oz, 2), round(z1 + b.oz, 2)],
                    "y": [y0, y1], "stop": b.at(*stop)})
    b.extra["rooms"] = out
    b.extra["inspector_door"] = b.at(-66.0, STREET, 40.0)


def _meta(b: ArenaArea) -> None:
    spots = Spots(b)
    for x, z in ((-80.0, 46.0), (80.0, 46.0), (-100.0, 56.0), (100.0, 56.0), (-120.0, 46.0),
                 (120.0, 44.0), (-130.0, 56.0), (140.0, 60.0), (-70.0, 60.0), (70.0, 64.0),
                 (-90.0, 30.0), (90.0, 30.0), (-160.0, 20.0), (160.0, 30.0), (-110.0, 34.0),
                 (110.0, 30.0)):
        b.team_spawn("props", x, None, z, yaw=0.0)
    for x in (-109.0, -103.0, -97.0):
        for z in (-70.0, -65.0, -60.0, -55.0):
            b.team_spawn("hunters", x, STREET, z, yaw=0.0)
    b.mark("pen", -104.0, STREET, -60.0, r=14.0)
    hides = [
        # ground floor
        (F1, -50.0, 22.0), (F1, -36.0, 6.0), (F1, -8.0, 24.0), (F1, 4.0, 4.0), (F1, 16.0, 12.0),
        (F1, 28.0, 0.0), (F1, 44.0, 22.0), (F1, 40.0, -2.0), (F1, -48.0, -38.0), (F1, -40.0, -20.0),
        (F1, -14.0, -12.0), (F1, 0.0, -36.0), (F1, 16.0, -40.0), (F1, 28.0, -16.0),
        (F1, 38.0, -32.0), (F1, 54.0, -30.0), (F1, 38.0, -10.0), (F1, 54.0, -12.0),
        # upstairs
        (F2, -52.0, 4.0), (F2, -18.0, 24.0), (F2, -40.0, 24.0), (F2, 2.0, 18.0), (F2, 16.0, 2.0),
        (F2, 30.0, 18.0), (F2, 50.0, 0.0), (F2, -52.0, -40.0), (F2, -28.0, -20.0), (F2, -8.0, -36.0),
        (F2, 20.0, -36.0), (F2, 46.0, -20.0), (F2, 54.0, -38.0),
        # the roof garden, the cellar
        (ROOF, -36.0, -26.0), (ROOF, 36.0, -26.0), (ROOF, 0.0, -36.0), (ROOF, -54.0, -40.0),
        (CELLAR_FLOOR, -16.0, 40.0), (CELLAR_FLOOR, 24.0, 52.0), (CELLAR_FLOOR, -24.0, 60.0),
        (CELLAR_FLOOR, 36.0, 64.0), (CELLAR_FLOOR, 6.0, 46.0),
        # the terrace, the streets, the square, the market
        (STREET + 0.8, -38.0, 44.0), (STREET + 0.8, 22.0, 34.0), (STREET, -72.0, 20.0),
        (STREET, 72.0, 10.0), (STREET + 1.4, -128.0, -30.0), (STREET + 1.4, -96.0, 4.0),
        (STREET, -160.0, -20.0), (STREET, 156.0, -10.0), (HALL_TOP, -24.0, -121.0),
        (HALL_TOP, 24.0, -107.0), (HALL_TOP, 0.0, -133.0), (HALL_TOP, -44.0, -100.0),
        (STREET, -150.0, -110.0), (STREET, 150.0, -120.0), (STREET, 60.0, -66.0), (STREET, -50.0, -58.0),
        # the boulangerie, the quay, the barge, the Metro
        (F1, 90.0, -26.0), (F1, 112.0, -30.0), (0.2, -100.0, 84.0), (0.2, 20.0, 90.0),
        (0.2, 110.0, 84.0), (0.2, -150.0, 100.0), (DECK, -96.0, 127.6), (DECK, -122.0, 128.0),
        (DECK, -66.0, 128.0), (0.0, -144.0, 50.0),
        # the carousel's place, the boules court, the cafe, the parked cars
        (STREET + 1.2, -104.0, -110.0), (STREET + 1.2, -120.0, -122.0), (STREET, -150.0, -104.0),
        (STREET, -93.0, -128.0), (STREET - 0.4, 100.0, -120.0), (STREET, 132.0, -106.0),
        (STREET, 146.0, -109.0), (STREET, 146.0, -30.0), (STREET, 146.0, 26.0), (STREET, -152.0, -24.0),
        (STREET, 152.0, -78.0), (STREET, -84.0, -142.0),
    ]
    for level, x, z in hides:
        spots.mark("hide", level, x, z)
    searches = [
        (F1, -24.0, 10.0, "the dining room"), (F1, 10.0, 16.0, "the bar"), (F1, 38.0, 8.0, "the foyer"),
        (F1, -28.0, -18.0, "the kitchen"), (F1, 22.0, -14.0, "the pastry kitchen"),
        (F1, 44.0, -32.0, "the pantry"), (F1, 44.0, -12.0, "the cold room"),
        (F2, -30.0, 2.0, "the private salon"), (F2, 8.0, 14.0, "the chef's office"),
        (F2, 36.0, 4.0, "the staff room"), (F2, -20.0, -22.0, "the dry store"),
        (F2, 34.0, -24.0, "the laundry"), (ROOF, 0.0, -26.0, "the roof garden"),
        (CELLAR_FLOOR, 0.0, 48.0, "the wine cellar"), (STREET + 0.8, 0.0, 44.0, "the terrace"),
        (HALL_TOP, 0.0, -107.0, "the market hall"), (F1, 100.0, -24.0, "the boulangerie"),
        (STREET, 0.0, -60.0, "the back alley"), (STREET + 1.4, -115.0, 4.0, "Square Escoffier"),
        (0.2, -60.0, 90.0, "the quay"), (DECK, -84.0, 127.6, "the barge"),
        (STREET, 130.0, 10.0, "the flower stall"),
        (STREET + 1.2, -112.0, -104.0, "the carousel"), (STREET - 0.4, 110.0, -120.0, "the boules court"),
        (STREET, 140.0, -20.0, "the cafe"), (STREET, -74.0, 15.0, "the kiosk"),
        (0.0, -144.0, 48.0, "the Metro"),
    ]
    for level, x, z, name in searches:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.landmark(-104.0, -60.0, "the delivery bay")
    b.camera(40.0, 40.0, 112.0, -10.0, 12.0, 10.0)
    b.camera(-50.0, F1 + 9.0, 26.0, -10.0, F1 + 2.0, 0.0)
    b.camera(-30.0, 50.0, -150.0, 0.0, 10.0, -90.0)
    b.extra.update({"accent": "#e8b04a", "twist": "inspector", "pen_key": "pen",
                    "round_seconds": 250.0})
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def build(b: ArenaArea) -> None:
    rng = random.Random(2211)
    ground(b, COBBLE, soil="#4a4038", material="", holes=[RIVER, CELLAR,
                                                          rect(-6.0, 6.0, 70.0, 84.0)])
    s = Surfaces(b)
    _edges(b, rng)
    _river(b)
    _bay(b, s)
    _ground(b, s)
    _quay(b, rng)
    _barge(b)
    _shell(b)
    _partitions(b)
    _stairs(b)
    _paint(b)
    _lights(b)
    _dining(b)
    _foyer(b)
    _kitchen(b)
    _pastry(b)
    _pantry(b)
    _cellar(b)
    _salon(b)
    _office(b)
    _staff(b)
    _upstairs_back(b)
    _roof(b)
    _furnish(b)
    _roof_more(b)
    _facade_more(b)
    _alley(b, rng)
    _plaza(b, rng)
    _petanque(b, rng)
    _cars(b)
    _terrace_east(b)
    _market(b, rng)
    _streets(b, rng)
    _shop(b, s)
    _rigs(b)
    _rooms(b)
    _meta(b)
    cat.finish(b, "wine_bottle")
