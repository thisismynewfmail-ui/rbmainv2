"""Shipwright's Slip: a shipyard on launch day.  The yard climbs the hill
from the harbour in terraces of packed earth and sawdust, and down the
middle of it runs the great slipway: on it the new hull, finished and
painted -- black topsides, a gold stripe, red below the waterline, the
Unsinkable II on her stern -- standing on her cradle with the scaffolding
round her and bunting everywhere.  At her bow a christening stand on each
side; at the head of the slip, on the hilltop, the shipwrights' altar with
the idol on it; below her the slip runs on down between the spectators'
stands into the launch basin, its quays, its breakwaters and their
beacons.  Round about: the mould loft on the hilltop, the timber stacks and
the saw pit, the steam box, the forge, the rope walk running down the hill;
below the slope the timber yard's terrace with the joinery shop and the
seasoning stacks, the launch bell in its frame by the stands, the gun park
where her guns wait on their skids, the saluting battery on the shore, the
dry dock with a half-built hull standing in it, the sail loft, the mast
pond, the tavern and its well, the market, the cottages, cranes on the
quays, the harbour beach.  She is dressed overall for the day: flags from
the end of her bowsprit over her mastheads to her taffrail.

Layout (north is -z; the Scarlet Corsairs' ship off the west shore, the
Azure Buccaneers' off the east)::

    z -105     mould loft       ( the altar, the idol )      mould loft
    z  -70   rope walk  forge  saw pit  [ THE HULL ON THE SLIP ]  ...
   SCARLET   timber  steam box        [  scaffolding round her  ]      BLUE
    QUEEN    z  -44     christening stands at her bow                 MARLIN
    z  -10  timber yard  bell  stands == the slip runs on == stands  bell  timber yard
    z   16   gun park   dry dock  [ THE LAUNCH BASIN ]  dry dock   gun park
    z   40   battery  sail loft   [                  ]  sail loft  battery
    z  108       breakwaters and beacons, the harbour mouth

The halves are mirror images.  The slip lane is the middle of everything:
to get from one half to the other you cross it -- round its head, over
the hull's deck from the scaffolding, across the lower slip, through the
basin.

The twist is the launch (``extra["twist"] = "launch"``,
app/game/worlds/plunder_twists.py): the hull -- a switchable solid
(``hull_slip``) -- is knocked free and thunders down the slip into the
basin, crushing whoever is in its way and sweeping the treasure on the
ways down into the water; the wave it makes runs out over the basin and
the quays.  The next hull goes onto the ways once they are clear.
"""
from __future__ import annotations

import math
import random

from ..calamity_coast.town import skirt
from ..kit import ArenaArea, carve, flight, gable, holed_wall, sign_decal, slab
from .common import IRON, ROPE, SEA_TOP, SEABED, SHIP_X, SHORE_X, TIMBER, Isle, galleon
from .wilds import mirror

HALF = (170.0, 120.0)
SKY = {"top": "#3a86d8", "horizon": "#f2ead6", "sun": [0.35, 0.78, 0.5], "clouds": 0.35, "tint": "#fff4e2"}
AMBIENT = "#d8d4cc"
GROUND = "#2a7ab0"
FOG = 680.0

# ----------------------------------------------------------------- colours
SAWDUST = ("#e2cc94", "#d8bc80", "#ceb276")
COBBLE = ("#9a948a", "#8e887c", "#a6a094")
GRANITE = ("#b4aea2", "#a8a296", "#bcb6aa")
GRASS = ("#6a9a4a", "#78a852", "#5e8e42")
OAK = ("#c8a070", "#b88a5a", "#a87a4a")
TAR = "#3a2e24"
BLACK = "#2a2420"
RED = "#a8382a"
GOLD = "#e0b040"
WHITE = "#f2ece0"
SLATE = ("#5a6470", "#4e5864")
TILE = ("#a8503a", "#9a4632")
LIME = ("#e8e0cc", "#ddd4bc")
CANVAS = ("#ece4cc", "#e0d6b8")
SEA = "#2a7ab0"
BUNTING = ("#c8302a", "#f2ece0", "#2a5aa8", "#e0b040", "#3a8a4a")

# ------------------------------------------------------------------ layout
LANE = 9.5                     # the slip lane's half width
Z_TOP = -96.0                  # the head of the slip
TOP = 12.6                     # its floor there
SLOPE = 0.14                   # how much it falls per unit south
STEP = 5.0                     # the terraces' (and the slip's) steps
RISE = 0.7
QUAY = 2.1                     # the quays and the lower yard (a whole number of rises)
TY = QUAY + 1.4                # the timber yard's terrace and the battery
PLATEAU = 14.0                 # the hilltop
STERN, BOW = -92.0, -46.0      # where the hull's ends rest
KEEL = 12.3                    # the bottom of her hull
DECK_Y = 21.0                  # her main deck
QDECK = 23.6                   # her quarterdeck
BEAM = 6.0                     # her half beam
RUN = 54.0                     # how far she slides before she is in the water
HALF_WAY = 7.2                 # the half width she sweeps
BASIN = (-36.0, 36.0, 12.0, 88.0)
BASIN_BED = -6.0
DOCK = (44.0, 66.0, 16.0, 56.0)        # the dry dock (east; the west is its mirror)
DOCK_FLOOR = -3.2
SAWPIT = (38.0, 48.0, -71.0, -68.0)
SAWPIT_DEPTH = 4.2             # (a man under the log on its trestles has his head clear of it)
ROPEWALK = (84.0, 90.0, -100.0, -28.0)
POND = (68.0, 100.0, 56.0, 80.0)               # the mast pond
LOFT = (24.0, 52.0, -111.0, -99.0)
YARD_T = (44.0, 104.0, -22.0, 2.0)            # the timber yard's terrace
BATTERY = (98.0, 112.0, 30.0, 54.0)           # the saluting battery on the shore
BELL = (28.0, 36.0, -18.0, -10.0)             # the launch bell's plinth
NORTH = -112.0
SOUTH = 100.0
POLES = []                     # the bunting poles' tops, for the rigs


def floor_at(z: float) -> float:
    """The slope of the yard and the slip, falling south from the head of
    the slip."""
    return TOP - SLOPE * (z - Z_TOP)


def stepped_at(z: float) -> float:
    """The height of the terrace (or slip step) that z lies on."""
    k = math.floor((z - NORTH) / STEP)
    mid = NORTH + (k + 0.5) * STEP
    return round(max(QUAY, min(PLATEAU, floor_at(mid))) / RISE) * RISE


def lane_at(z: float) -> float:
    """The slip's floor (its steps run on below the quays into the basin)."""
    k = math.floor((z - NORTH) / STEP)
    mid = NORTH + (k + 0.5) * STEP
    y = round(min(PLATEAU, floor_at(mid)) / 0.1) * 0.1
    return y - 0.1 if abs(y - SEA_TOP) < 0.05 else y


def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z) at or below ``below`` (the kit's
    surface stops at 0)."""
    wx, wz = x + b.ox, z + b.oz
    best = -40.0
    for part in b.parts[b.start:]:
        if not part.get("col") or "r" in part:
            continue
        px, py, pz = part["p"]
        sx, sy, sz = part["s"]
        if part.get("t") == "cyl":
            sx, sz = sx * 0.86, sz * 0.86
        if abs(wx - px) > sx / 2.0 or abs(wz - pz) > sz / 2.0:
            continue
        top = py + sy / 2.0
        if best < top <= below:
            best = top
    return best


def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw):
    xa, xb = sorted((x0, x1))
    za, zb = sorted((z0, z1))
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def line(b: ArenaArea, a, c, w: float, colour: str, **kw):
    """A rope (or a spar) from a to c."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz)
    return b.box([(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour, collide=False,
                 r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


def pole(b: ArenaArea, x: float, z: float, y: float, h: float = 10.0, colour: str = WHITE) -> None:
    """A festival pole for the bunting and the flags."""
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], colour)
    b.sphere([x, y + h + 0.3, z], [0.7, 0.7, 0.7], GOLD, material="metal")
    POLES.append((x, y + h, z))


# ================================================================ the ground
def _sea(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    m = b.margin
    whole = (-hx - m, hx + m, -hz - m, hz + m)
    for k, piece in enumerate(carve(whole, [BASIN])):
        slab(b, piece, SEABED, 3.0, ("#7a9aa0", "#6e8e94")[k % 2], studs=True)
    slab(b, BASIN, BASIN_BED, 3.0, "#5a7a82", studs=True)
    isle.water(whole, BASIN_BED, colour=SEA, alpha=0.55)
    far = 1500.0
    for x0, x1, z0, z1 in ((-hx - m - far, -hx - m, -hz - m - far, hz + m + far),
                           (hx + m, hx + m + far, -hz - m - far, hz + m + far),
                           (-hx - m, hx + m, -hz - m - far, -hz - m),
                           (-hx - m, hx + m, hz + m, hz + m + far)):
        b.box([(x0 + x1) / 2.0, (BASIN_BED + SEA_TOP) / 2.0, (z0 + z1) / 2.0],
              [x1 - x0, SEA_TOP - BASIN_BED, z1 - z0], SEA, material="glass", alpha=0.62, collide=False)
    skirt(b, hx, hz, "#1e5a78", reach=1500.0, top=BASIN_BED - 3.05)


def _yard(isle: Isle) -> None:
    """The ground: the hilltop, the yard stepping down it in terraces either
    side of the slip lane, the quays round the basin; cliffs along the north,
    beach steps along the shores and the harbour beach in the south."""
    b = isle.b
    rng = isle.rng
    holes = [DOCK, SAWPIT, POND, YARD_T, BATTERY, (LANE, BASIN[1], BASIN[2], BASIN[3])]
    z = NORTH
    k = 0
    while z < SOUTH:
        y = stepped_at(z)
        z1 = z + STEP
        if y <= QUAY + 0.01:
            z1 = SOUTH
        strip = (LANE, SHORE_X, z, z1)
        mine = [h for h in holes if h[0] < strip[1] and h[1] > strip[0] and h[2] < strip[3] and h[3] > strip[2]]
        for piece in carve(strip, mine):
            if y >= PLATEAU - 0.01:
                colour = GRASS[k % 3]
            elif y > QUAY + 0.01:
                colour = SAWDUST[k % 3]
            else:
                colour = COBBLE[k % 3]
            for sx in (1.0, -1.0):
                rr = piece if sx > 0 else mirror(piece)
                box(b, rr[0], rr[1], SEABED, y, rr[2], rr[3], colour, studs=True)
        z = z1
        k += 1
    # the hilltop across the head of the lane
    box(b, -LANE, LANE, SEABED, PLATEAU, NORTH, Z_TOP - STEP, GRASS[1], studs=True)
    # the saw pit's floor, deep enough for the pit man to stand under the log
    for sx in (1.0, -1.0):
        r = SAWPIT if sx > 0 else mirror(SAWPIT)
        box(b, r[0], r[1], SEABED, stepped_at(-69.0) - SAWPIT_DEPTH, r[2], r[3], "#8a6a46", studs=True)
    # the cliffs along the north edge, the sea at their foot
    for k in range(14):
        x0 = -SHORE_X + k * 2 * SHORE_X / 14.0
        h = PLATEAU + rng.choice((0.0, 1.4, 2.8, 4.2))
        d = rng.uniform(6.0, 10.0)
        box(b, x0 + 0.3, x0 + 2 * SHORE_X / 14.0 - 0.3, SEABED, h, NORTH - d, NORTH, GRANITE[k % 3], studs=True)
        box(b, x0 + 1.5, x0 + 2 * SHORE_X / 14.0 - 1.5, SEABED, h - rng.uniform(5.0, 8.0), NORTH - d - 5.0, NORTH - d,
            GRANITE[(k + 1) % 3], studs=True)
    # beach steps along the shores east and west (open where the walkways come in)
    for sx in (1.0, -1.0):
        for k, (a, c, y) in enumerate(((SHORE_X, SHORE_X + 3.0, -0.4), (SHORE_X + 3.0, SHORE_X + 6.0, -1.6))):
            for z0, z1 in ((NORTH, -18.0), (18.0, SOUTH)):
                box(b, sx * a, sx * c, SEABED, y, z0, z1, ("#d8c49a", "#c8b48a")[k], studs=True)
    # the harbour beach south of the quays
    for k, (z0, z1, y) in enumerate(((SOUTH, SOUTH + 5.0, 1.2), (SOUTH + 5.0, SOUTH + 10.0, 0.0),
                                      (SOUTH + 10.0, SOUTH + 15.0, -1.6))):
        for sx in (1.0, -1.0):
            box(b, sx * 18.0, sx * SHORE_X, SEABED, y, z0, z1, ("#e0cc9a", "#d8c490", "#c8b48a")[k], studs=True)


def _terraces(isle: Isle) -> None:
    """The lower yard's raised ground: the timber yard's terrace by the foot
    of the slope, granite-faced, flights down from it on three sides; the
    saluting battery on the shore, two tiers of granite and a parapet; the
    launch bell's plinth beside the stands."""
    b = isle.b
    for sx in (1.0, -1.0):
        X = sx
        r = YARD_T if X > 0 else mirror(YARD_T)
        box(b, r[0], r[1], SEABED, TY - 0.3, r[2], r[3], GRANITE[0], studs=True)
        box(b, r[0], r[1], TY - 0.3, TY, r[2], r[3], SAWDUST[2], studs=True)
        for a, c in ((52.0, 58.0), (82.0, 88.0)):
            xa, xb = sorted((X * a, X * c))
            flight(b, "z", YARD_T[3] + 3.6, YARD_T[3], xa, xb, QUAY, TY, GRANITE[1], fill=QUAY - 0.5, rise=0.7)
        flight(b, "x", X * (YARD_T[0] - 3.6), X * YARD_T[0], -14.0, -8.0, QUAY, TY, GRANITE[1], fill=QUAY - 0.5,
               rise=0.7)
        flight(b, "x", X * (YARD_T[1] + 3.6), X * YARD_T[1], -17.0, -11.0, QUAY, TY, GRANITE[1], fill=QUAY - 0.5,
               rise=0.7)
        # the battery: the lower tier, the gun platform up on it, a parapet
        # with embrasures along its seaward sides, flights up from the quay
        r = BATTERY if X > 0 else mirror(BATTERY)
        box(b, r[0], r[1], SEABED, TY, r[2], r[3], GRANITE[1], studs=True)
        g = (101.0, 112.0, 40.0, 54.0)
        rr = g if X > 0 else mirror(g)
        box(b, rr[0], rr[1], TY, TY + 1.4, rr[2], rr[3], GRANITE[0], studs=True)
        for x0, x1 in ((101.0, 103.4), (105.6, 107.4), (109.6, 112.0)):
            xa, xb = sorted((X * x0, X * x1))
            box(b, xa, xb, TY + 1.4, TY + 2.8, 52.8, 54.0, GRANITE[2], studs=True)
        for z0, z1 in ((40.0, 44.0), (46.4, 52.8)):
            xa, xb = sorted((X * 110.8, X * 112.0))
            box(b, xa, xb, TY + 1.4, TY + 2.8, z0, z1, GRANITE[2], studs=True)
        # the saluting guns in the embrasures, on their carriages
        for x in (104.5, 108.5):
            box(b, X * x - 0.9, X * x + 0.9, TY + 1.4, TY + 2.2, 49.4, 52.4, OAK[2])
            b.cyl([X * x, TY + 2.8, 51.6], [0.9, 3.8, 0.9], IRON, material="metal", r=[math.pi / 2.0, 0.0, 0.0])
        xa, xb = sorted((X * 102.0, X * 107.0))
        flight(b, "z", BATTERY[2] - 3.6, BATTERY[2], xa, xb, QUAY, TY, GRANITE[2], fill=QUAY - 0.5, rise=0.7)
        flight(b, "z", g[2] - 2.4, g[2], xa, xb, TY, TY + 1.4, GRANITE[2], fill=TY - 0.5, rise=0.7)
        # the watch house at the battery's corner, shot piled by the guns
        box(b, X * 98.4, X * 101.6, TY, TY + 4.4, 30.4, 34.4, LIME[0])
        xa, xb = sorted((X * 98.0, X * 102.0))
        slab(b, (xa, xb, 30.0, 34.8), TY + 4.7, 0.3, SLATE[0])
        b.box([X * 101.64, TY + 1.5, 32.4], [0.08, 3.0, 1.6], "#3a2a1a", collide=False)
        for dx, dz, dy in ((-0.5, -0.5, 0.45), (0.5, -0.5, 0.45), (-0.5, 0.5, 0.45), (0.5, 0.5, 0.45), (0.0, 0.0, 1.2)):
            b.sphere([X * (102.4 + dx), TY + 1.4 + dy, 49.6 + dz], [0.9, 0.9, 0.9], "#2a2a2e", material="metal")
        # the launch bell's plinth, its frame and roof (the bell is a rig)
        r = BELL if X > 0 else mirror(BELL)
        box(b, r[0], r[1], QUAY, QUAY + 0.7, r[2], r[3], GRANITE[2], studs=True)
        cz = (BELL[2] + BELL[3]) / 2.0
        for x in (29.4, 34.6):
            b.cyl([X * x, QUAY + 0.7 + 3.8, cz], [0.7, 7.6, 0.7], OAK[2])
        xa, xb = sorted((X * 28.8, X * 35.2))
        box(b, xa, xb, QUAY + 8.3, QUAY + 8.9, cz - 0.4, cz + 0.4, OAK[1])
        slab(b, (xa - 0.4, xb + 0.4, cz - 1.8, cz + 1.8), QUAY + 9.2, 0.3, TILE[0])
        gable(b, (xa, xb, cz - 1.4, cz + 1.4), QUAY + 9.2, TILE[1], along="x", tiers=2, rise=0.6, overhang=0.3)


def _edges(isle: Isle) -> None:
    b = isle.b
    hx, hz = HALF
    rng = isle.rng
    m = b.margin
    for k in range(16):
        z = -hz - m + (k + 0.5) * (2 * hz + 2 * m) / 16.0
        h = rng.choice((-1.8, -0.6, 0.8, 2.4, 4.0))
        d = (2 * hz + 2 * m) / 16.0 - rng.uniform(1.0, 4.0)
        w = rng.uniform(5.0, m - 3.0)
        jit = rng.uniform(-1.5, 1.5)
        for sgn in (-1.0, 1.0):
            b.box([sgn * (hx + m / 2.0 + jit), (SEABED + h) / 2.0, z], [w, h - SEABED, d], GRANITE[k % 3], studs=True)
    for k in range(20):
        x = -hx + (k + 0.5) * 2 * hx / 20.0
        for sgn in (-1.0, 1.0):
            h = rng.choice((-1.8, -0.6, 0.8, 2.0, 3.4))
            b.box([x, (SEABED + h) / 2.0, sgn * (hz + m / 2.0) + rng.uniform(-1.5, 1.5)],
                  [2 * hx / 20.0 - rng.uniform(1.0, 4.0), h - SEABED, rng.uniform(5.0, m - 3.0)],
                  GRANITE[(k + 1) % 3], studs=True)


# ================================================================= the slip
def _slip(isle: Isle) -> None:
    """The slip lane: its floor coming down in steps from the head into the
    basin, the ground ways greased along it."""
    b = isle.b
    z = Z_TOP - STEP
    k = 0
    while z < BASIN[2] + 3.0:
        y = lane_at(z + 0.1)
        box(b, -LANE, LANE, min(SEABED, y - 3.0), y, z, z + STEP, ("#a89878", "#9c8c6c")[k % 2], studs=True)
        if z > Z_TOP - STEP:
            for sx in (1.0, -1.0):
                box(b, sx * 2.4, sx * 3.8, y, y + 0.3, z, z + STEP, ("#5a4630", "#4e3c28")[k % 2])
        z += STEP
        k += 1


def _hull_parts(b: ArenaArea) -> None:
    """The new hull on the ways: her cradle, her bottom red, a white
    boot-top, her topsides black with a gold stripe and gunports, the main
    deck and its bulwarks, the quarterdeck and its stern gallery, the
    forecastle, the stem and a gilded lion, the stumps of her masts, the
    gangways to the scaffolding, the shores along her sides.  Her name is on
    her stern."""
    # the cradle: poppets under her bottom, down to the slip's floor
    for z in (-89.0, -81.0, -73.0, -65.0, -57.0, -49.0):
        fy = lane_at(z) + 0.3
        if KEEL - fy > 0.3:
            for sx in (1.0, -1.0):
                box(b, sx * 1.4, sx * 4.0, fy, KEEL, z - 1.6, z + 1.6, OAK[2])
    # her bottom, red, in steps
    for hw, y0, y1, inset in ((2.6, KEEL, KEEL + 1.2, 2.5), (4.4, KEEL + 1.2, KEEL + 2.6, 1.4),
                              (5.5, KEEL + 2.6, KEEL + 4.0, 0.6)):
        box(b, -hw, hw, y0, y1, STERN + inset, BOW - inset, RED)
    # the boot-top, her topsides
    box(b, -BEAM, BEAM, KEEL + 4.0, KEEL + 4.5, STERN, BOW, WHITE)
    box(b, -BEAM, BEAM, KEEL + 4.5, DECK_Y - 0.4, STERN, BOW, BLACK)
    # the main deck, its bulwarks, the gold stripe and the gunports along her sides
    box(b, -BEAM + 0.5, BEAM - 0.5, DECK_Y - 0.4, DECK_Y, -80.0, BOW, OAK[0], studs=True)
    for sx in (1.0, -1.0):
        box(b, sx * (BEAM - 0.5), sx * BEAM, DECK_Y - 0.4, DECK_Y + 1.2, -80.0, BOW, BLACK)
        box(b, sx * BEAM, sx * (BEAM + 0.06), DECK_Y - 2.4, DECK_Y - 1.8, STERN, BOW, GOLD, material="metal",
            collide=False)
        for z in range(-86, -48, 6):
            box(b, sx * BEAM, sx * (BEAM + 0.08), DECK_Y - 4.6, DECK_Y - 3.4, z - 0.6, z + 0.6, "#141010",
                collide=False)
            # the port's lid, hinged at its top and propped open
            ang = math.radians(52.0)
            b.box([sx * (BEAM + 0.08 + math.sin(ang) * 0.6), DECK_Y - 3.4 + math.cos(ang) * 0.6, z],
                  [0.12, 1.2, 1.3], RED, collide=False, r=[0.0, 0.0, -math.atan2(sx * math.sin(ang), math.cos(ang))])
        # a quarter gallery on each side of her stern, glazed, gilded on top
        box(b, sx * BEAM, sx * (BEAM + 0.8), DECK_Y - 2.0, QDECK + 0.6, STERN + 0.5, STERN + 5.0, BLACK, collide=False)
        box(b, sx * (BEAM + 0.8), sx * (BEAM + 0.86), DECK_Y - 0.8, DECK_Y + 1.6, STERN + 1.2, STERN + 4.3, "#ffe6a0",
            material="glass", alpha=0.6, collide=False)
        box(b, sx * BEAM, sx * (BEAM + 1.0), QDECK + 0.6, QDECK + 0.9, STERN + 0.3, STERN + 5.2, GOLD,
            material="metal", collide=False)
    # the bow: her sides drawn in to the stem, the forecastle over it
    for k, (z0, z1, hw) in enumerate(((BOW, BOW + 3.0, 4.6), (BOW + 3.0, BOW + 5.0, 3.0), (BOW + 5.0, BOW + 6.4, 1.4))):
        box(b, -hw, hw, KEEL + 3.0 + k * 0.6, DECK_Y + 1.2, z0, z1, BLACK)
        box(b, -hw + 0.4, hw - 0.4, KEEL + 1.6 + k * 0.8, KEEL + 3.0 + k * 0.6, z0, z1 - 0.4, RED)
    box(b, -0.6, 0.6, KEEL + 2.0, DECK_Y + 3.2, BOW + 6.4, BOW + 7.2, OAK[2])
    box(b, -BEAM + 0.5, BEAM - 0.5, DECK_Y + 1.2, DECK_Y + 1.6, BOW - 8.0, BOW, OAK[1], studs=True)
    # the figurehead, a gilded lion, and the bowsprit up and out over it
    box(b, -0.7, 0.7, DECK_Y - 2.0, DECK_Y + 0.6, BOW + 7.2, BOW + 8.4, GOLD, material="metal", collide=False)
    b.sphere([0.0, DECK_Y + 1.2, BOW + 8.0], [1.6, 1.6, 1.6], GOLD, material="metal", collide=False)
    ang = math.radians(28.0)
    length = 12.0
    b.cyl([0.0, DECK_Y + 2.0 + math.sin(ang) * length / 2.0, BOW + 7.0 + math.cos(ang) * length / 2.0],
          [0.9, length, 0.9], OAK[2], collide=False, r=[math.pi / 2.0 - ang, 0.0, 0.0])
    # the quarterdeck over her stern, its rail, the gilded taffrail, the stern
    # gallery's windows and her name
    box(b, -BEAM, BEAM, DECK_Y - 0.4, QDECK, STERN, -80.0, BLACK)
    box(b, -BEAM + 0.5, BEAM - 0.5, QDECK, QDECK + 0.3, STERN + 0.5, -80.5, OAK[0], studs=True)
    for sx in (1.0, -1.0):
        box(b, sx * (BEAM - 0.5), sx * BEAM, QDECK, QDECK + 1.3, STERN + 0.5, -80.0, BLACK)
    box(b, -BEAM, BEAM, QDECK, QDECK + 1.3, STERN, STERN + 0.5, BLACK)
    box(b, -BEAM + 0.4, BEAM - 0.4, QDECK + 1.3, QDECK + 2.3, STERN, STERN + 0.5, GOLD, material="metal")
    flight(b, "z", -75.5, -80.0, -2.0, 2.0, DECK_Y, QDECK, OAK[1], fill=DECK_Y, rise=0.9)
    for k in range(5):
        x = -4.0 + k * 2.0
        box(b, x - 0.6, x + 0.6, DECK_Y - 1.6, DECK_Y + 0.2, STERN - 0.08, STERN, "#ffe6a0", material="glass",
            alpha=0.6, collide=False)
    name = box(b, -3.6, 3.6, DECK_Y - 4.2, DECK_Y - 2.8, STERN - 0.1, STERN - 0.02, BLACK, collide=False,
               decal=sign_decal("UNSINKABLE II", BLACK, GOLD, 5.1))
    name["dw"] = 1
    # her lower masts, stepped before the launch: their tops, their caps,
    # the shrouds down to the channels on her sides
    heads = []
    for z, h, top in ((-56.0, 15.0, 11.0), (-68.0, 17.0, 12.5), (-86.0, 11.0, 8.0)):
        y0 = QDECK + 0.3 if z < -80.0 else DECK_Y
        ch = QDECK + 1.3 if z < -80.0 else DECK_Y + 1.2
        b.cyl([0.0, y0 + h / 2.0, z], [1.3, h, 1.3], OAK[2])
        box(b, -1.8, 1.8, y0 + top, y0 + top + 0.4, z - 1.5, z + 1.5, OAK[1], collide=False)
        box(b, -0.9, 0.9, y0 + h, y0 + h + 0.5, z - 0.9, z + 0.9, BLACK, collide=False)
        heads.append((0.0, y0 + h + 0.5, z))
        for sx in (1.0, -1.0):
            box(b, sx * BEAM, sx * (BEAM + 0.7), ch - 0.3, ch, z - 2.4, z + 2.4, BLACK, collide=False)
            for dz in (-1.6, 0.0, 1.6):
                line(b, (sx * (BEAM + 0.5), ch, z + dz), (sx * 1.6, y0 + top, z + dz * 0.3), 0.14, ROPE)
    # dressed overall: a line of flags from the end of the bowsprit over her
    # mastheads to the taffrail
    pts = [(0.0, DECK_Y + 2.0 + math.sin(math.radians(28.0)) * 12.0, BOW + 7.0 + math.cos(math.radians(28.0)) * 12.0)]
    pts += heads + [(0.0, QDECK + 2.3, STERN + 0.25)]
    k = 0
    for a, c in zip(pts, pts[1:]):
        line(b, a, c, 0.12, ROPE)
        n = max(2, int(math.hypot(c[1] - a[1], c[2] - a[2]) / 2.2))
        for j in range(n):
            t = (j + 1.0) / (n + 1.0)
            y = a[1] + (c[1] - a[1]) * t
            z = a[2] + (c[2] - a[2]) * t
            b.box([0.0, y - 0.62, z], [0.06, 1.1, 0.9], BUNTING[k % len(BUNTING)], collide=False,
                  r=[(0.07, -0.05, 0.03)[k % 3], 0.0, 0.0])
            k += 1
    b.cyl([0.0, QDECK + 1.6, -82.0], [0.4, 2.6, 0.4], OAK[2])
    b.cyl([0.0, QDECK + 2.6, -82.2], [2.6, 0.3, 2.6], OAK[1], r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # gangways from the scaffolding's top stage to her deck
    for sx in (1.0, -1.0):
        for z in (-78.0, -62.0):
            box(b, sx * BEAM, sx * 7.6, DECK_Y - 0.4, DECK_Y, z - 1.4, z + 1.4, OAK[1], studs=True)
    # the shores, knocked out at the launch: timbers from the slip to her sides
    for sx in (1.0, -1.0):
        for z in (-88.0, -70.0, -60.0, -50.0):
            top = (sx * BEAM, KEEL + 3.4)
            foot = (sx * 8.6, lane_at(z) + 0.2)
            vx, vy = foot[0] - top[0], foot[1] - top[1]
            b.box([(top[0] + foot[0]) / 2.0, (top[1] + foot[1]) / 2.0, z], [0.7, math.hypot(vx, vy), 0.7], OAK[2],
                  collide=False, r=[0.0, 0.0, -math.atan2(vx, vy)])


def _hull(isle: Isle) -> None:
    """The hull as a switchable solid (the twist takes it away at the launch
    and puts the next one back), and her parts again in ``extra`` for the
    client to draw her going down the slip."""
    b = isle.b
    with b.detached() as parts:
        _hull_parts(b)
    b.dynamic("hull_slip", parts, on=True, group="hull")
    keep = []
    for part in parts:
        px, py, pz = part["p"]
        entry = [part.get("t", "box"), round(px - b.ox, 3), round(py, 3), round(pz - b.oz, 3)] + list(part["s"]) + \
            [part["c"]]
        more = {}
        for key in ("r", "m", "a", "dec", "dw"):
            if part.get(key) is not None:
                more[key] = part[key]
        if more:
            entry.append(more)
        keep.append(entry)
    b.extra["hull_parts"] = keep


def _scaffold(isle: Isle) -> None:
    """The scaffolding along both sides of her, two stages high, its
    standards outside the boards, stairs up at its head and between the
    stages, a rail along the outside."""
    b = isle.b
    for sx in (1.0, -1.0):
        xa, xb = sorted((sx * 8.0, sx * 11.4))
        for top, z0, z1 in ((15.6, -90.0, -50.0), (DECK_Y - 0.4, -88.0, -54.0)):
            box(b, xa, xb, top - 0.4, top, z0, (z0 + z1) / 2.0, OAK[1], studs=True)
            box(b, xa, xb, top - 0.4, top, (z0 + z1) / 2.0, z1, OAK[2], studs=True)
            box(b, sx * 11.2, sx * 11.4, top + 2.3, top + 2.5, z0, z1, ROPE)
        for z in (-91.0, -83.0, -75.0, -67.0, -59.0, -51.0):
            for x, gy in ((sx * 7.7, lane_at(z)), (sx * 11.7, stepped_at(z))):
                b.cyl([x, (gy + DECK_Y + 2.2) / 2.0, z], [0.5, DECK_Y + 2.2 - gy, 0.5], TIMBER)
        # up to the first stage at its head, from the ground
        gy = stepped_at(-93.0)
        flight(b, "z", -96.0, -90.0, xa, xb, gy, 15.6, OAK[0], fill=gy - 1.0, rise=0.8)
        # up from the first stage to the second, outside it
        la, lb = sorted((sx * 11.4, sx * 15.2))
        box(b, la, lb, 15.2, 15.6, -66.0, -64.0, OAK[1], studs=True)
        sa, sb = sorted((sx * 12.2, sx * 15.2))
        flight(b, "z", -64.0, -55.0, sa, sb, 15.6, DECK_Y - 0.4, OAK[0], fill=15.2, rise=0.8)
        for z in (-65.0, -56.0):
            b.cyl([sx * 14.8, (stepped_at(z) + 15.2) / 2.0, z], [0.5, 15.2 - stepped_at(z), 0.5], TIMBER)


def _christening(isle: Isle) -> None:
    """A christening stand at her bow on each side: a platform hung with
    bunting, steps up, the frame the bottle swings from (a rig)."""
    b = isle.b
    for sx in (1.0, -1.0):
        xa, xb = sorted((sx * 10.0, sx * 16.0))
        gy = stepped_at(-44.0)
        top = gy + 4.2
        box(b, xa, xb, SEABED, top, -48.0, -40.0, LIME[0], studs=True)
        flight(b, "z", -34.4, -40.0, xa + 1.0, xb - 1.0, stepped_at(-37.0), top, LIME[1], fill=stepped_at(-37.0) - 1.0,
               rise=0.8)
        box(b, xa, xb, top, top + 0.25, -48.0, -46.6, GOLD, material="metal")
        b.cyl([sx * 10.4, top + 3.2, -45.0], [0.4, 6.4, 0.4], WHITE)
        b.cyl([sx * 15.6, top + 3.2, -45.0], [0.4, 6.4, 0.4], WHITE)
        box(b, xa + 0.2, xb - 0.2, top + 6.4, top + 6.8, -45.2, -44.8, BUNTING[2])
        pole(b, sx * 16.6, -40.4, gy, 9.0)


def _altar(isle: Isle) -> None:
    """The shipwrights' altar at the head of the slip, on the hilltop: a dais
    up steps, the idol on it, banners either side."""
    b = isle.b
    y = PLATEAU
    box(b, -7.0, 7.0, y, y + 0.7, -112.0, -100.0, GRANITE[2], studs=True)
    box(b, -5.0, 5.0, y + 0.7, y + 1.4, -110.0, -102.0, GRANITE[0], studs=True)
    isle.idol(0.0, y + 1.4, -106.0, colour=LIME[0])
    for sx in (1.0, -1.0):
        b.cyl([sx * 6.2, y + 0.7 + 4.5, -111.0], [0.5, 9.0, 0.5], OAK[2])
        box(b, sx * 4.4, sx * 8.0, y + 6.8, y + 9.4, -111.08, -110.92, ("#c8302a", "#2a5aa8")[sx > 0], collide=False)
        box(b, sx * 4.4, sx * 8.0, y + 7.8, y + 8.2, -111.12, -110.88, GOLD, material="metal", collide=False)
        pole(b, sx * 7.4, -101.0, y + 0.7, 8.0)


def _stands(isle: Isle) -> None:
    """The spectators' stands either side of the lower slip: tiers of
    benches rising from the lane's edge, a rail at the back, poles for the
    bunting at their corners."""
    b = isle.b
    for sx in (1.0, -1.0):
        for k in range(4):
            xa, xb = sorted((sx * (11.0 + k * 3.6), sx * (14.6 + k * 3.6)))
            box(b, xa, xb, QUAY, QUAY + 0.8 * (k + 1), -18.0, 6.0, (OAK[0], OAK[1])[k % 2], studs=True)
        xa, xb = sorted((sx * 25.4, sx * 25.8))
        box(b, xa, xb, QUAY + 3.2, QUAY + 4.6, -18.0, 6.0, OAK[2])
        for z in (-17.6, 5.6):
            pole(b, sx * 26.4, z, QUAY, 10.0)
        pole(b, sx * 10.4, 5.6, QUAY, 8.0)


def _basin(isle: Isle) -> None:
    """The launch basin: granite quay faces, bollards, stairs down to the
    water, rowing boats tied up; the breakwaters at its mouth, a beacon at
    the end of each."""
    b = isle.b
    x0, x1, z0, z1 = BASIN
    # the quay's stone face along the basin's edges, a kerb on top
    for sx in (1.0, -1.0):
        box(b, sx * x1, sx * (x1 - 0.6), BASIN_BED, QUAY - 0.05, z0, z1, GRANITE[0], studs=True)
        box(b, sx * x1, sx * (x1 + 0.8), QUAY, QUAY + 0.3, z0, z1, GRANITE[2])
        # bollards, stairs down to the water, boats tied up at them
        for z in (22.0, 40.0, 58.0, 76.0):
            b.cyl([sx * (x1 + 1.2), QUAY + 0.6, z], [1.0, 1.2, 1.0], IRON, material="metal")
        flight(b, "x", sx * (x1 - 8.0), sx * (x1 - 0.6), 46.0, 50.0, -1.8, QUAY, GRANITE[1], fill=BASIN_BED, rise=0.8)
        boat = (sx * (x1 - 4.0), 56.0)
        box(b, boat[0] - 1.3, boat[0] + 1.3, SEA_TOP - 0.7, SEA_TOP + 0.5, boat[1] - 3.0, boat[1] + 3.0, ("#2a5aa8", "#c8302a")[sx > 0])
        box(b, boat[0] - 1.0, boat[0] + 1.0, SEA_TOP + 0.5, SEA_TOP + 0.6, boat[1] - 2.6, boat[1] + 2.6, OAK[0])
    # the breakwaters at the harbour mouth, a beacon at the end of each
    for sx in (1.0, -1.0):
        xa, xb = sorted((sx * LANE, sx * 17.0))
        box(b, xa, xb, SEABED, 2.8, SOUTH, SOUTH + 16.0, GRANITE[0], studs=True)
        box(b, xa, xb, SEABED, 1.6, SOUTH + 16.0, SOUTH + 19.0, GRANITE[1], studs=True)
        bx = sx * 13.2
        b.cyl([bx, 2.8 + 3.5, SOUTH + 12.0], [4.4, 7.0, 4.4], WHITE)
        b.cyl([bx, 2.8 + 7.25, SOUTH + 12.0], [5.4, 0.5, 5.4], RED)
        b.cyl([bx, 2.8 + 8.4, SOUTH + 12.0], [2.4, 1.8, 2.4], "#ffe08a", material="neon")
        b.cone([bx, 2.8 + 10.2, SOUTH + 12.0], [3.2, 1.8, 3.2], RED)


def _dock(isle: Isle) -> None:
    """The dry dock beside the basin: stepped granite altars down to its
    floor, its gate shut against the basin, and in it a hull half built --
    her keel on the blocks, her stem and sternpost up, her frames standing
    like ribs, the first strakes of planking on them."""
    b = isle.b
    x0, x1, z0, z1 = DOCK
    for sx in (1.0, -1.0):
        X = sx
        # the altars: rings of steps down from the quay to the floor
        for k, (top, inset) in enumerate(((0.8, 0.0), (-0.6, 2.0), (-2.0, 4.0))):
            for r in ((x0 + inset, x1 - inset, z0 + inset, z0 + inset + 2.0), (x0 + inset, x1 - inset, z1 - inset - 2.0, z1 - inset),
                      (x0 + inset, x0 + inset + 2.0, z0 + inset + 2.0, z1 - inset - 2.0),
                      (x1 - inset - 2.0, x1 - inset, z0 + inset + 2.0, z1 - inset - 2.0)):
                rr = r if sx > 0 else mirror(r)
                box(b, rr[0], rr[1], SEABED - 1.0 if k == 0 else DOCK_FLOOR, top, rr[2], rr[3], GRANITE[k], studs=True)
        rr = (x0 + 6.0, x1 - 6.0, z0 + 6.0, z1 - 6.0)
        rr = rr if sx > 0 else mirror(rr)
        box(b, rr[0], rr[1], SEABED - 1.0, DOCK_FLOOR, rr[2], rr[3], "#6a6a62", studs=True)
        # the gate, shut, between the dock and the basin
        ga, gb = sorted((X * (BASIN[1] + 0.8), X * x0))
        box(b, ga, gb, QUAY, QUAY + 0.6, 30.0, 42.0, "#3a3a40", material="metal")
        box(b, ga, gb, QUAY + 0.6, QUAY + 0.9, 30.6, 41.4, "#5a5a60", material="metal")
        # the half-built hull: keel blocks, keel, stem, sternpost, frames, strakes
        cx = X * (x0 + x1) / 2.0
        for z in (24.0, 36.0, 48.0):
            box(b, cx - 1.2, cx + 1.2, DOCK_FLOOR, DOCK_FLOOR + 1.0, z - 1.0, z + 1.0, OAK[2])
        box(b, cx - 0.5, cx + 0.5, DOCK_FLOOR + 1.0, DOCK_FLOOR + 1.8, 21.0, 51.0, OAK[1])
        box(b, cx - 0.5, cx + 0.5, DOCK_FLOOR + 1.8, DOCK_FLOOR + 9.0, 50.2, 51.0, OAK[1])
        box(b, cx - 0.5, cx + 0.5, DOCK_FLOOR + 1.8, DOCK_FLOOR + 8.0, 21.0, 21.8, OAK[1])
        for k, z in enumerate((25.0, 29.0, 33.0, 37.0, 41.0, 45.0)):
            hw = 4.6 - abs(k - 2.5) * 0.4
            box(b, cx - hw, cx + hw, DOCK_FLOOR + 1.8, DOCK_FLOOR + 2.4, z - 0.25, z + 0.25, OAK[0])
            for e in (-1.0, 1.0):
                box(b, cx + e * (hw - 0.5), cx + e * hw, DOCK_FLOOR + 2.4, DOCK_FLOOR + 8.2, z - 0.25, z + 0.25, OAK[0])
        for e in (-1.0, 1.0):
            box(b, cx + e * 4.2, cx + e * 4.5, DOCK_FLOOR + 3.0, DOCK_FLOOR + 4.2, 24.0, 46.0, OAK[1])


def _loft(isle: Isle) -> None:
    """The mould loft on the hilltop: a long barn, its great doors open, the
    ship's lines chalked out on its floor, templates against its walls."""
    b = isle.b
    x0, x1, z0, z1 = LOFT
    y = PLATEAU + 0.35
    h = 7.0
    for sx in (1.0, -1.0):
        xa, xb = sorted((sx * x0, sx * x1))
        box(b, xa, xb, SEABED, y, z0, z1, GRANITE[1], studs=True)
        holed_wall(b, "x", z1 - 0.3, 0.6, xa, xb, y, y + h, LIME[0],
                   holes=[((xa + xb) / 2.0 - 3.0, (xa + xb) / 2.0 + 3.0, y, y + 5.8)])
        box(b, xa, xb, y, y + h, z0, z0 + 0.6, LIME[1])
        holed_wall(b, "z", xa + 0.3, 0.6, z0 + 0.6, z1 - 0.6, y, y + h, LIME[0], holes=[(-106.0, -104.0, y + 2.6, y + 4.6)])
        holed_wall(b, "z", xb - 0.3, 0.6, z0 + 0.6, z1 - 0.6, y, y + h, LIME[0], holes=[(-106.0, -104.0, y + 2.6, y + 4.6)])
        slab(b, (xa - 0.6, xb + 0.6, z0 - 0.6, z1 + 0.6), y + h + 0.3, 0.3, SLATE[0])
        gable(b, (xa, xb, z0, z1), y + h + 0.3, SLATE[1], along="x", tiers=4, rise=0.9, overhang=0.5)
        # the lines chalked on the floor, the templates
        lines = b.box([(xa + xb) / 2.0, y + 0.04, (z0 + z1) / 2.0], [xb - xa - 4.0, 0.08, z1 - z0 - 4.0], "#3a3428",
                      collide=False, decal="pb_map")
        lines["dw"] = 1
        for k in range(4):
            x = xa + 3.0 + k * 6.0
            box(b, x, x + 2.4, y, y + 4.6, z0 + 0.6, z0 + 0.9, OAK[k % 2])


def _yardwork(isle: Isle) -> None:
    """The yard's work: timber stacked, the saw pit with a log across it,
    the steam box, the forge, the rope walk down the hill."""
    b = isle.b
    for sx in (1.0, -1.0):
        X = sx
        # log piles, three on two on one, lying across the slope
        for cx, cz in ((22.0, -79.5), (30.0, -64.5), (20.0, -59.5)):
            gy = stepped_at(cz)
            for k, (dz, dy) in enumerate(((-1.4, 0.7), (0.0, 0.7), (1.4, 0.7), (-0.7, 1.9), (0.7, 1.9), (0.0, 3.1))):
                b.cyl([X * cx, gy + dy, cz + dz], [1.4, 7.0, 1.4], ("#9a7048", "#8a6440", "#a87a50")[k % 3],
                      r=[0.0, 0.0, math.pi / 2.0])
        # planks stacked
        for k, (cx, cz) in enumerate(((34.0, -84.5), (40.0, -54.5))):
            gy = stepped_at(cz)
            box(b, X * (cx - 3.0), X * (cx + 3.0), gy, gy + 1.0, cz - 1.6, cz + 1.6, OAK[0])
            box(b, X * (cx - 2.6), X * (cx + 2.6), gy + 1.0, gy + 1.8, cz - 1.2, cz + 1.2, OAK[1])
        # the saw pit: a trestle at each end, a log along it
        gy = stepped_at(-69.0)
        cz = (SAWPIT[2] + SAWPIT[3]) / 2.0
        for x0, x1 in ((SAWPIT[0] - 1.2, SAWPIT[0]), (SAWPIT[1], SAWPIT[1] + 1.2)):
            box(b, X * x0, X * x1, gy, gy + 1.4, cz - 1.0, cz + 1.0, TIMBER)
        b.cyl([X * (SAWPIT[0] + SAWPIT[1]) / 2.0, gy + 2.1, cz], [1.6, 12.0, 1.6], "#9a7048", r=[0.0, 0.0, math.pi / 2.0])
        # the steam box: a long chest on legs, its boiler and stack at one end
        gy = stepped_at(-84.5)
        box(b, X * 56.0, X * 72.0, gy + 1.4, gy + 3.2, -86.0, -83.4, OAK[2])
        for x in (57.0, 64.0, 71.0):
            for z in (-85.6, -83.8):
                b.cyl([X * x, gy + 0.7, z], [0.4, 1.4, 0.4], TIMBER)
        b.cyl([X * 74.6, gy + 1.8, -84.7], [3.0, 3.6, 3.0], IRON, material="metal")
        b.cyl([X * 74.6, gy + 3.6 + 2.5, -84.7], [0.9, 5.0, 0.9], IRON, material="metal")
        # the forge: a stone plinth, an open shed on posts, the hearth and its
        # chimney, the anvil, a great anchor being made
        fx0, fx1, fz0, fz1 = 58.0, 74.0, -61.0, -51.0
        fy = stepped_at(-59.0) + 0.35
        box(b, X * fx0, X * fx1, SEABED, fy, fz0, fz1, GRANITE[2], studs=True)
        for x in (fx0 + 0.6, fx1 - 0.6):
            for z in (fz0 + 0.6, fz1 - 0.6):
                b.cyl([X * x, fy + 3.2, z], [0.7, 6.4, 0.7], TIMBER)
        slab(b, (min(X * (fx0 - 0.6), X * (fx1 + 0.6)), max(X * (fx0 - 0.6), X * (fx1 + 0.6)), fz0 - 0.6, fz1 + 0.6),
             fy + 6.7, 0.3, TILE[0])
        gable(b, (min(X * fx0, X * fx1), max(X * fx0, X * fx1), fz0, fz1), fy + 6.7, TILE[1], along="x", tiers=3,
              rise=0.8, overhang=0.4)
        box(b, X * 70.0, X * 73.6, fy, fy + 2.2, -60.4, -57.0, GRANITE[0])
        box(b, X * 70.6, X * 73.0, fy + 2.2, fy + 2.5, -59.8, -57.6, "#ff6a1a", material="neon")
        box(b, X * 70.8, X * 72.8, fy + 2.2, fy + 13.0, -60.4, -58.6, GRANITE[1])
        box(b, X * 64.0, X * 65.4, fy, fy + 1.6, -56.4, -55.2, IRON, material="metal")
        box(b, X * 63.6, X * 65.8, fy + 1.6, fy + 2.0, -56.6, -55.0, "#2a2a2e", material="metal")
        box(b, X * 59.6, X * 66.0, fy, fy + 0.8, -53.0, -52.2, "#3a3a40", material="metal")
        box(b, X * 59.2, X * 60.4, fy, fy + 3.6, -53.6, -51.6, "#3a3a40", material="metal")
        # the rope walk: a long shed down the hill on posts, roofed in steps
        rx0, rx1, rz0, rz1 = ROPEWALK
        z = rz0
        while z < rz1 - 0.1:
            gy = stepped_at(z + 0.1)
            for x in (rx0, rx1):
                b.cyl([X * x, gy + 2.9, z + 2.5], [0.5, 5.8, 0.5], TIMBER)
            box(b, X * (rx0 - 0.6), X * (rx1 + 0.6), gy + 5.8, gy + 6.2, z, z + STEP, TILE[(int(z) // 5) % 2])
            z += STEP


def _town(isle: Isle) -> None:
    """The lower yard: the sail loft with sails hung out of its upper doors,
    the tavern with its tables outside, cranes on the quays, the landing
    quays by the ships, barrels and crates."""
    b = isle.b
    for sx in (1.0, -1.0):
        X = sx
        # the sail loft: two storeys, a loading door high up
        lx0, lx1, lz0, lz1 = 72.0, 96.0, 30.0, 46.0
        xa, xb = sorted((X * lx0, X * lx1))
        h = 10.0
        holed_wall(b, "z", X * lx0 + X * 0.3, 0.6, lz0, lz1, QUAY, QUAY + h, LIME[0],
                   holes=[(36.0, 40.0, QUAY, QUAY + 5.8), (40.6, 42.6, QUAY + 6.4, QUAY + 9.4)])
        holed_wall(b, "z", X * lx1 - X * 0.3, 0.6, lz0, lz1, QUAY, QUAY + h, LIME[1], holes=[(36.0, 40.0, QUAY + 6.0, QUAY + 8.0)])
        box(b, xa + 0.6, xb - 0.6, QUAY, QUAY + h, lz0, lz0 + 0.6, LIME[1])
        box(b, xa + 0.6, xb - 0.6, QUAY, QUAY + h, lz1 - 0.6, lz1, LIME[1])
        box(b, xa + 0.6, xb - 0.6, QUAY + 6.0, QUAY + 6.4, lz0 + 0.6, lz1 - 0.6, OAK[1])
        slab(b, (xa - 0.6, xb + 0.6, lz0 - 0.6, lz1 + 0.6), QUAY + h + 0.3, 0.3, SLATE[0])
        gable(b, (xa, xb, lz0, lz1), QUAY + h + 0.3, SLATE[1], along="x", tiers=4, rise=0.9, overhang=0.5)
        sign = b.box([X * lx0 - X * 0.06, QUAY + 5.9, 38.0], [0.12, 0.8, 4.4], "#2a3a4a", collide=False,
                     decal=sign_decal("SAIL LOFT", "#2a3a4a", "#f2e8c8", 5.5), r=[0.0, X * math.pi / 2.0, 0.0])
        sign["dw"] = 1
        # the tavern, The Launching Ways: a low house, its sign, tables outside
        tx0, tx1, tz0, tz1 = 44.0, 60.0, 66.0, 78.0
        ta, tb = sorted((X * tx0, X * tx1))
        holed_wall(b, "x", tz0 + 0.3, 0.6, ta, tb, QUAY, QUAY + 6.4, "#c8a878",
                   holes=[((ta + tb) / 2.0 - 2.5, (ta + tb) / 2.0 + 2.5, QUAY, QUAY + 5.8)])
        box(b, ta, tb, QUAY, QUAY + 6.4, tz1 - 0.6, tz1, "#c8a878")
        box(b, ta, ta + 0.6, QUAY, QUAY + 6.4, tz0 + 0.6, tz1 - 0.6, "#b89868")
        box(b, tb - 0.6, tb, QUAY, QUAY + 6.4, tz0 + 0.6, tz1 - 0.6, "#b89868")
        slab(b, (ta - 0.6, tb + 0.6, tz0 - 0.8, tz1 + 0.6), QUAY + 6.7, 0.3, TILE[0])
        gable(b, (ta, tb, tz0, tz1), QUAY + 6.7, TILE[1], along="x", tiers=3, rise=0.9, overhang=0.6)
        sign = b.box([(ta + tb) / 2.0, QUAY + 6.0, tz0 - 0.06], [6.0, 1.0, 0.12], "#3a2414", collide=False,
                     decal=sign_decal("THE LAUNCHING WAYS", "#3a2414", "#e0b040", 6.0))
        sign["dw"] = 1
        for k, (x, z) in enumerate(((48.0, 60.0), (56.0, 60.0))):
            box(b, X * (x - 1.4), X * (x + 1.4), QUAY + 1.6, QUAY + 1.9, z - 1.0, z + 1.0, OAK[1])
            b.cyl([X * x, QUAY + 0.8, z], [0.6, 1.6, 0.6], TIMBER)
            for dz in (-1.8, 1.8):
                box(b, X * (x - 1.2), X * (x + 1.2), QUAY, QUAY + 0.9, z + dz - 0.4, z + dz + 0.4, OAK[2])
        # a crane on the basin's quay: post, jib, brace (the load is a rig)
        cx, cz = X * 40.0, 4.0
        b.cyl([cx, QUAY + 7.0, cz], [1.2, 14.0, 1.2], TIMBER)
        box(b, cx - X * 0.4, cx - X * 9.0, QUAY + 13.2, QUAY + 14.0, cz - 0.4, cz + 0.4, TIMBER)
        ax, ay, ex, ey = cx - X * 0.6, QUAY + 9.0, cx - X * 5.0, QUAY + 13.2
        b.box([(ax + ex) / 2.0, (ay + ey) / 2.0, cz], [0.4, math.hypot(ex - ax, ey - ay), 0.4], TIMBER, collide=False,
              r=[0.0, 0.0, -math.atan2(ex - ax, ey - ay)])
        # the landing quays by the walkways: bollards, barrels, crates, a crane
        for z in (-26.0, -6.0, 6.0, 26.0):
            b.cyl([X * 108.0, QUAY + 0.6, z], [1.0, 1.2, 1.0], IRON, material="metal")
        for k, (x, z) in enumerate(((100.0, -24.0), (106.5, -21.0), (98.0, 24.0))):
            b.cyl([X * x, QUAY + 0.9, z], [1.5, 1.8, 1.5], ("#7a5232", "#6a4a2e", "#8a6040")[k])
        for k, (x, z, s) in enumerate(((96.0, 26.6, 2.4), (93.4, 26.8, 2.0))):
            box(b, X * x - s / 2.0, X * x + s / 2.0, QUAY, QUAY + s, z - s / 2.0, z + s / 2.0, ("#a07a52", "#8a6a3a")[k],
                decal="planks")
        cx, cz = X * 104.0, -34.0
        b.cyl([cx, QUAY + 6.0, cz], [1.0, 12.0, 1.0], TIMBER)
        box(b, cx + X * 0.4, cx + X * 7.0, QUAY + 11.4, QUAY + 12.0, cz - 0.3, cz + 0.3, TIMBER)



# ======================================================= the yard's furniture
def _furniture(isle: Isle) -> None:
    """Everything else in the yard: granite kerbs along the slip, oaks on the
    hilltop and a fence along the cliffs, cannons waiting to be fitted, carts,
    sheds, anchors, rope, barrels and crates, grass in the corners."""
    b = isle.b
    rng = isle.rng
    for sx in (1.0, -1.0):
        X = sx
        # kerbs along the lane's edge, terrace by terrace
        z = Z_TOP - STEP
        while z < -21.7:
            y = stepped_at(z + 0.1)
            box(b, X * LANE, X * (LANE + 0.9), y, y + 0.4, z + 0.05, z + STEP - 0.05, GRANITE[(int(z) // 5) % 3])
            z += STEP
        # oaks on the hilltop
        for k, (x, z, h) in enumerate(((70.0, -108.0, 9.0), (90.0, -106.0, 10.0), (104.0, -109.0, 8.5),
                                       (16.0, -109.0, 8.0))):
            y = stepped_at(z)
            b.cyl([X * x, y + h / 2.0, z], [1.6, h, 1.6], "#6a4a2e")
            for j in range(3):
                a = j * math.tau / 3.0 + k
                b.sphere([X * x + math.sin(a) * 2.6, y + h + 0.4, z + math.cos(a) * 2.6], [7.0, 3.6, 7.0],
                         GRASS[(j + k) % 3], collide=False)
            b.sphere([X * x, y + h + 2.2, z], [7.6, 4.0, 7.6], GRASS[(k + 1) % 3], collide=False)
        # a fence along the cliff top
        for k in range(12):
            x = 12.0 + k * 8.6
            b.cyl([X * x, PLATEAU + 1.4, NORTH + 0.6], [0.5, 2.8, 0.5], OAK[2])
        box(b, X * 12.0, X * 106.6, PLATEAU + 2.0, PLATEAU + 2.3, NORTH + 0.45, NORTH + 0.75, OAK[1])
        # cannons waiting to be fitted, on skids by the mould loft
        for k in range(4):
            x = 60.0 + k * 6.0
            y = stepped_at(-96.0)
            box(b, X * (x - 1.4), X * (x + 1.4), y, y + 0.6, -97.2, -94.8, OAK[2])
            b.cyl([X * x, y + 1.3, -96.0], [1.1, 4.2, 1.1], IRON, material="metal", r=[math.pi / 2.0, 0.0, 0.0])
        # timber carts on the slope
        for k, (x, z) in enumerate(((52.0, -89.5), (44.0, -34.5))):
            y = stepped_at(z)
            box(b, X * (x - 2.2), X * (x + 2.2), y + 1.2, y + 1.6, z - 1.4, z + 1.4, OAK[1])
            for e in (-1.0, 1.0):
                b.cyl([X * x, y + 1.0, z + e * 1.7], [2.0, 0.3, 2.0], TIMBER, r=[math.pi / 2.0, 0.0, 0.0])
            b.cyl([X * x, y + 2.2, z], [1.0, 4.0, 1.0], "#9a7048", r=[0.0, 0.0, math.pi / 2.0])
            box(b, X * (x + 2.2), X * (x + 5.0), y + 1.2, y + 1.4, z - 0.9, z - 0.7, OAK[2])
            box(b, X * (x + 2.2), X * (x + 5.0), y + 1.2, y + 1.4, z + 0.7, z + 0.9, OAK[2])
        # the tool shed on the slope, its door open
        sx0, sx1, sz0, sz1 = 30.0, 38.0, -96.0, -91.4
        y = stepped_at(-94.0)
        xa, xb = sorted((X * sx0, X * sx1))
        holed_wall(b, "x", sz1 - 0.25, 0.5, xa, xb, y, y + 6.0, OAK[1], holes=[((xa + xb) / 2.0 - 1.4, (xa + xb) / 2.0 + 1.4, y, y + 5.6)])
        box(b, xa, xb, y, y + 6.0, sz0, sz0 + 0.5, OAK[2])
        box(b, xa, xa + 0.5, y, y + 6.0, sz0 + 0.5, sz1 - 0.5, OAK[2])
        box(b, xb - 0.5, xb, y, y + 6.0, sz0 + 0.5, sz1 - 0.5, OAK[2])
        slab(b, (xa - 0.5, xb + 0.5, sz0 - 0.5, sz1 + 0.5), y + 6.3, 0.3, TILE[1])
        # anchors by the forge, a great coil of cable, barrels and crates about
        y = stepped_at(-49.5)
        for k, x in enumerate((60.0, 68.0)):
            box(b, X * (x - 0.4), X * (x + 0.4), y, y + 5.0, -48.6, -47.8, "#3a3a40", material="metal")
            box(b, X * (x - 2.0), X * (x + 2.0), y, y + 0.8, -48.6, -47.8, "#3a3a40", material="metal")
            box(b, X * (x - 1.6), X * (x + 1.6), y + 4.2, y + 4.6, -48.7, -47.7, OAK[2])
        b.cyl([X * 76.0, stepped_at(-44.5) + 0.4, -44.5], [3.6, 0.8, 3.6], "#c8a878")
        for k, (x, z) in enumerate(((26.0, -44.5), (27.6, -43.0), (36.0, -79.5), (48.0, -59.5), (80.0, -74.5),
                                    (100.0, -84.5), (102.0, -83.0), (96.0, -40.5))):
            y = stepped_at(z)
            if k % 3 == 2:
                box(b, X * x - 1.1, X * x + 1.1, y, y + 2.2, z - 1.1, z + 1.1, ("#a07a52", "#8a6a3a")[k % 2], decal="planks")
            else:
                b.cyl([X * x, y + 0.9, z], [1.5, 1.8, 1.5], ("#7a5232", "#6a4a2e", "#8a6040")[k % 3])
        # grass in the corners of the terraces
        for k, (x, z) in enumerate(((104.0, -94.5), (100.0, -74.5), (106.0, -54.5), (14.0, -29.5), (52.0, -24.5))):
            y = stepped_at(z)
            box(b, X * (x - 3.0), X * (x + 3.0), y, y + 0.3, z - 2.0, z + 2.0, GRASS[k % 3], collide=False)
        rng.random()


def _lowyard(isle: Isle) -> None:
    """The lower yard and the harbour: the joinery shop up on its platform,
    sawn timber stacked to season, the mast pond with masts floating in it,
    the row of cottages on their terrace, the market, lamps and plane trees
    along the quays."""
    b = isle.b
    for sx in (1.0, -1.0):
        X = sx
        # the joinery shop, on a stone platform with steps
        jx0, jx1, jz0, jz1 = 44.0, 66.0, -18.0, 0.0
        xa, xb = sorted((X * jx0, X * jx1))
        top = TY
        holed_wall(b, "x", jz1 - 0.5, 0.6, xa + 1.0, xb - 1.0, top, top + 7.0, OAK[0],
                   holes=[((xa + xb) / 2.0 - 3.0, (xa + xb) / 2.0 + 3.0, top, top + 5.8)])
        box(b, xa + 1.0, xb - 1.0, top, top + 7.0, jz0 + 1.0, jz0 + 1.6, OAK[1])
        holed_wall(b, "z", xa + 1.3, 0.6, jz0 + 1.6, jz1 - 0.8, top, top + 7.0, OAK[1], holes=[(-11.0, -7.0, top + 2.4, top + 4.6)])
        holed_wall(b, "z", xb - 1.3, 0.6, jz0 + 1.6, jz1 - 0.8, top, top + 7.0, OAK[1], holes=[(-11.0, -7.0, top + 2.4, top + 4.6)])
        slab(b, (xa + 0.4, xb - 0.4, jz0 + 0.4, jz1 - 0.2), top + 7.3, 0.3, SLATE[0])
        gable(b, (xa + 1.0, xb - 1.0, jz0 + 1.0, jz1 - 0.8), top + 7.3, SLATE[1], along="x", tiers=3, rise=0.9, overhang=0.6)
        box(b, X * 50.0, X * 60.0, top, top + 1.6, -14.0, -12.6, OAK[2])
        box(b, X * 51.0, X * 59.0, top + 1.6, top + 1.8, -13.9, -12.7, OAK[0])
        # sawn timber stacked to season on the timber yard: boards in layers,
        # stickers between them to let the air through, a lid of boards
        for k, (x, z) in enumerate(((76.0, -16.0), (90.0, -16.0), (76.0, -5.0), (90.0, -5.0))):
            y = TY
            box(b, X * (x - 4.0), X * (x + 4.0), y, y + 0.4, z - 2.4, z + 2.4, TAR)
            y += 0.4
            for j in range(2 + k % 2):
                box(b, X * (x - 3.6), X * (x + 3.6), y, y + 0.9, z - 2.0, z + 2.0, OAK[(j + k) % 3])
                box(b, X * (x - 3.3), X * (x + 3.3), y + 0.9, y + 1.1, z - 1.8, z + 1.8, TAR)
                y += 1.1
            box(b, X * (x - 4.2), X * (x + 4.2), y, y + 0.3, z - 2.6, z + 2.6, OAK[2])
        # a timber cart on the terrace, its shafts down
        x, z, y = 99.0, -3.0, TY
        box(b, X * (x - 2.2), X * (x + 2.2), y + 1.2, y + 1.6, z - 1.4, z + 1.4, OAK[1])
        for e in (-1.0, 1.0):
            b.cyl([X * x, y + 1.0, z + e * 1.7], [2.0, 0.3, 2.0], TIMBER, r=[math.pi / 2.0, 0.0, 0.0])
        box(b, X * (x - 1.6), X * (x + 1.6), y + 1.6, y + 2.6, z - 1.0, z + 1.0, OAK[0])
        # the mast pond: masts seasoning afloat, a kerb round it
        px0, px1, pz0, pz1 = POND
        for r in ((px0, px1, pz0 - 0.6, pz0), (px0, px1, pz1, pz1 + 0.6), (px0 - 0.6, px0, pz0 - 0.6, pz1 + 0.6),
                  (px1, px1 + 0.6, pz0 - 0.6, pz1 + 0.6)):
            rr = r if X > 0 else mirror(r)
            box(b, rr[0], rr[1], QUAY, QUAY + 0.4, rr[2], rr[3], GRANITE[2])
        rr = (px0, px1, pz0, pz1) if X > 0 else mirror((px0, px1, pz0, pz1))
        box(b, rr[0], rr[1], SEABED, -2.6, rr[2], rr[3], "#5a6a6a", studs=True)
        for k, z in enumerate((59.0, 63.0, 67.5, 72.0, 76.5)):
            ln = 26.0 - (k % 2) * 6.0
            b.cyl([X * (px0 + px1) / 2.0 + X * (k % 3 - 1) * 1.5, SEA_TOP + 0.1, z], [1.4, ln, 1.4],
                  ("#b88a5a", "#a87a4a", "#c8a070")[k % 3], r=[0.0, 0.0, math.pi / 2.0])
        # the cottages on their terrace by the harbour beach
        tx0, tx1, tz0, tz1 = 60.0, 108.0, 82.0, 98.0
        ta, tb = sorted((X * tx0, X * tx1))
        tt = QUAY + 1.4
        box(b, ta, tb, QUAY, tt, tz0, tz1, GRANITE[1], studs=True)
        for z0 in (tz0,):
            flight(b, "z", z0 - 3.6, z0, X * 64.0 if X > 0 else X * 70.0, X * 70.0 if X > 0 else X * 64.0, QUAY, tt,
                   GRANITE[0], fill=QUAY - 0.5, rise=0.7)
        for k in range(3):
            cx0 = 62.0 + k * 15.0
            ca, cb = sorted((X * (cx0 + 1.0), X * (cx0 + 12.0)))
            colour = (LIME[0], "#e8d0b0", "#d8e0e8")[k]
            holed_wall(b, "x", tz0 + 4.3, 0.6, ca, cb, tt, tt + 6.0, colour,
                       holes=[((ca + cb) / 2.0 - 1.4, (ca + cb) / 2.0 + 1.4, tt, tt + 5.6), (ca + 1.2, ca + 3.0, tt + 2.6, tt + 4.2)])
            box(b, ca, cb, tt, tt + 6.0, tz1 - 1.6, tz1 - 1.0, colour)
            box(b, ca, ca + 0.6, tt, tt + 6.0, tz0 + 4.6, tz1 - 1.6, colour)
            box(b, cb - 0.6, cb, tt, tt + 6.0, tz0 + 4.6, tz1 - 1.6, colour)
            slab(b, (ca - 0.4, cb + 0.4, tz0 + 3.6, tz1 - 0.6), tt + 6.3, 0.3, TILE[k % 2])
            gable(b, (ca, cb, tz0 + 4.0, tz1 - 1.0), tt + 6.3, TILE[(k + 1) % 2], along="x", tiers=3, rise=0.8, overhang=0.4)
            box(b, ca + 1.0, ca + 2.2, tt + 6.3, tt + 10.4, tz1 - 3.6, tz1 - 2.4, GRANITE[2])
        # the market on the quay: striped awnings over trestle counters
        for k, (x, z) in enumerate(((44.0, 86.0), (52.0, 86.0), (44.0, 94.0), (52.0, 94.0))):
            for dx in (-2.6, 2.6):
                for dz in (-1.6, 1.6):
                    b.cyl([X * (x + dx), QUAY + 3.4, z + dz], [0.3, 6.8, 0.3], OAK[2])
            box(b, X * (x - 3.0), X * (x + 3.0), QUAY + 6.8, QUAY + 7.1, z - 2.0, z + 2.0, ("#c8302a", "#2a5aa8", "#e0b040", "#3a8a4a")[k])
            box(b, X * (x - 2.2), X * (x + 2.2), QUAY + 7.1, QUAY + 7.3, z - 2.0, z + 2.0, WHITE)
            box(b, X * (x - 2.2), X * (x + 2.2), QUAY, QUAY + 1.6, z - 1.0, z + 1.0, OAK[1])
            box(b, X * (x - 1.8), X * (x + 1.8), QUAY + 1.6, QUAY + 1.9, z - 0.8, z + 0.8,
                ("#e86a2a", "#e8d040", "#c8302a", "#6ab04a")[k], collide=False)
        # lamps along the basin's quay, plane trees between them
        for z in (24.0, 50.0, 76.0):
            lx = X * (BASIN[1] + 2.6)
            b.cyl([lx, QUAY + 3.0, z], [0.5, 6.0, 0.5], IRON, material="metal")
            box(b, lx - 0.55, lx + 0.55, QUAY + 6.0, QUAY + 6.3, z - 0.55, z + 0.55, IRON, material="metal")
            box(b, lx - 0.4, lx + 0.4, QUAY + 6.3, QUAY + 7.4, z - 0.4, z + 0.4, "#ffe6a0", material="neon")
            box(b, lx - 0.5, lx + 0.5, QUAY + 7.4, QUAY + 7.7, z - 0.5, z + 0.5, IRON, material="metal")
        for k, z in enumerate((60.0, 86.0)):
            tx = X * (BASIN[1] + 4.0)
            b.cyl([tx, QUAY + 4.0, z], [1.4, 8.0, 1.4], "#8a7a62")
            b.sphere([tx, QUAY + 9.6, z], [8.0, 5.0, 8.0], GRASS[k], collide=False)
            b.sphere([tx + X * 1.4, QUAY + 11.4, z + 1.0], [5.6, 3.6, 5.6], GRASS[(k + 1) % 3], collide=False)
        # a cutter up on trestles for her bottom to be scraped and tarred
        bx, bz = X * 96.0, 8.0
        for dz in (-3.0, 3.0):
            box(b, bx - 1.6, bx + 1.6, QUAY, QUAY + 1.0, bz + dz - 0.4, bz + dz + 0.4, TIMBER)
        box(b, bx - 0.5, bx + 0.5, QUAY + 1.0, QUAY + 1.6, bz - 5.6, bz + 5.6, TAR)
        box(b, bx - 1.4, bx + 1.4, QUAY + 1.6, QUAY + 2.6, bz - 4.6, bz + 4.6, RED)
        box(b, bx - 1.9, bx + 1.9, QUAY + 2.6, QUAY + 3.8, bz - 5.0, bz + 4.0, "#3a6a8a")
        box(b, bx - 1.0, bx + 1.0, QUAY + 2.6, QUAY + 3.8, bz + 4.0, bz + 5.6, "#3a6a8a")
        box(b, bx - 1.9, bx + 1.9, QUAY + 3.8, QUAY + 4.0, bz - 5.0, bz + 4.0, WHITE)
        b.cyl([bx, QUAY + 6.3, bz + 1.0], [0.5, 5.0, 0.5], OAK[2])
        b.cyl([bx + X * 3.0, QUAY + 0.6, bz - 2.0], [1.2, 1.2, 1.2], TAR)
        # the gun park: her guns on their skids in rows, waiting to go aboard
        # once she is afloat, shot piled by them
        for z in (13.0, 20.0):
            for x in (75.0, 80.0, 85.0, 90.0):
                box(b, X * x - 1.3, X * x + 1.3, QUAY, QUAY + 0.6, z - 1.2, z + 1.2, OAK[2])
                b.cyl([X * x, QUAY + 1.1, z], [1.0, 4.0, 1.0], IRON, material="metal", r=[math.pi / 2.0, 0.0, 0.0])
            for dx, dz, dy in ((-0.5, -0.5, 0.45), (0.5, -0.5, 0.45), (-0.5, 0.5, 0.45), (0.5, 0.5, 0.45), (0.0, 0.0, 1.2)):
                b.sphere([X * (70.0 + dx), QUAY + dy, z + dz], [0.9, 0.9, 0.9], "#2a2a2e", material="metal")
        # nets hung out to dry on racks by the shore, lobster pots
        for z in (60.0, 69.0):
            for dz in (0.0, 3.0, 6.0):
                b.cyl([X * 106.0, QUAY + 2.0, z + dz], [0.4, 4.0, 0.4], OAK[2])
            box(b, X * 105.8, X * 106.2, QUAY + 4.0, QUAY + 4.3, z - 0.2, z + 6.2, OAK[1])
            b.box([X * 106.0, QUAY + 2.5, z + 3.0], [0.1, 2.8, 5.6], "#5a6a5a", alpha=0.55, collide=False)
        for k, (x, z) in enumerate(((103.0, 78.0), (104.6, 76.6), (102.4, 76.0))):
            b.cyl([X * x, QUAY + 0.5, z], [1.2, 1.0, 1.2], ("#8a6a3a", "#7a5a32", "#9a7a48")[k])
        # a well in the tavern's yard
        wx, wz = X * 64.0, 62.0
        b.cyl([wx, QUAY + 0.6, wz], [3.0, 1.2, 3.0], GRANITE[0])
        for e in (-1.0, 1.0):
            b.cyl([wx + e * 1.2, QUAY + 2.8, wz], [0.3, 3.2, 0.3], OAK[2])
        box(b, wx - 1.6, wx + 1.6, QUAY + 4.4, QUAY + 4.7, wz - 1.0, wz + 1.0, TILE[0])

# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    b = isle.b
    for sx in (1.0, -1.0):
        X = sx
        for x, z, name in ((64.0, -109.0, "the hilltop"), (26.0, -72.0, "the timber stacks"),
                           (48.0, -42.0, "below the forge"), (55.0, 8.0, "by the dry dock"),
                           (100.0, -62.0, "the foot of the rope walk"), (84.0, 76.0, "by the tavern"),
                           (60.0, 102.5, "the harbour beach")):
            isle.dig(X * x, floor(b, X * x, z), z, name)
        isle.loot(X * 9.7, DECK_Y - 0.4, -72.0, "bar", "the scaffolding")
        isle.loot(X * 55.0, DOCK_FLOOR + 1.8, 34.0, "bar", "the half-built hull")
        isle.loot(X * 87.0, floor(b, X * 87.0, -64.0, below=20.0), -64.0, "any", "the rope walk")
        isle.loot(X * 62.0, floor(b, X * 62.0, -58.0, below=20.0), -58.0, "bar", "the forge")
        isle.loot(X * 23.0, QUAY + 3.2, -6.0, "any", "the stands")
        isle.loot(X * 15.0, 2.8, SOUTH + 6.0, "gem", "the breakwater")
        isle.loot(X * 38.0, PLATEAU + 0.35, -106.0, "any", "the mould loft")
    for X in (1.0, -1.0):
        isle.dig(X * 104.0, TY + 1.4, 47.0, "the battery")
        isle.loot(X * 83.0, TY, -10.5, "any", "the timber yard")
    isle.dig(-14.0, floor(b, -14.0, -109.0), -109.0, "behind the altar")
    isle.dig(14.0, floor(b, 14.0, -109.0), -109.0, "behind the altar")
    isle.loot(0.0, DECK_Y, -66.0, "gem", "the new hull's deck")
    isle.loot(0.0, BASIN_BED, 50.0, "any", "the bottom of the basin")


# ================================================================== life
def _crowd_spots(b: ArenaArea, sx: float) -> list:
    """Where the crowd sits and stands in one side's stands (see _stands):
    on the front edge of a tier, feet on the one below ("sit": the feet's
    height, the hips just back of the edge), or up on the top tier ("stand",
    "kid"), everybody facing the slip, staggered so no two heads line up."""
    out = []
    face = -sx * math.pi / 2.0
    rows = ((0, "sit", (-15.0, -9.5, -4.0, 1.5)), (1, "sit", (-12.5, -7.0, -1.5, 3.8)),
            (2, "sit", (-15.5, -10.0, -4.5, 1.0)), (3, "stand", (-12.5, -6.0, 2.5)), (3, "kid", (-0.1,)))
    for k, act, zs in rows:
        edge = 11.0 + k * 3.6
        for z in zs:
            if act == "sit":
                x, y = edge + 0.45, QUAY + 0.8 * k
            else:
                x, y = edge + 1.8, QUAY + 0.8 * (k + 1)
            out.append(b.at(sx * x, y, z) + [round(face, 4), act])
    return out


def _life(isle: Isle) -> None:
    b = isle.b
    # bunting strung between the poles, near to near
    tops = list(POLES)
    used = set()
    for i, a in enumerate(tops):
        best, bd = None, 1e9
        for j, c in enumerate(tops):
            if j == i or (min(i, j), max(i, j)) in used:
                continue
            d = math.hypot(a[0] - c[0], a[2] - c[2])
            if 4.0 < d < 30.0 and d < bd:
                best, bd = j, d
        if best is not None:
            used.add((min(i, best), max(i, best)))
            c = tops[best]
            b.rig("slip_bunting", a[0], a[1] - 0.4, a[2], q=[c[0], c[1] - 0.4, c[2]], seed=i)
    # flags on the tallest poles
    for k, (x, y, z) in enumerate(POLES[:8]):
        b.rig("slip_flags", x, y, z, colour=BUNTING[k % len(BUNTING)], seed=k)
    # the crowd in the stands, the band on the hilltop, the dignitaries at her bow
    for sx in (1.0, -1.0):
        b.rig("slip_crowd", sx * 18.0, QUAY, -6.0, side=sx, seed=int(sx + 2), hull_p=(0.0, 17.0, (STERN + BOW) / 2.0),
              spots=_crowd_spots(b, sx))
        b.rig("slip_dignitary", sx * 13.0, stepped_at(-44.0) + 4.2, -45.0, side=sx, seed=int(sx + 2))
        b.rig("slip_sawyers", sx * (SAWPIT[0] + SAWPIT[1]) / 2.0, stepped_at(-69.0), (SAWPIT[2] + SAWPIT[3]) / 2.0,
              pit=SAWPIT_DEPTH, seed=int(sx + 2))
        b.rig("slip_forge", sx * 66.0, stepped_at(-59.0) + 0.35, -57.0, side=sx,
              anvil_p=(sx * 64.7, stepped_at(-59.0) + 0.35 + 2.0, -55.8))
        b.rig("slip_steambox", sx * 64.0, stepped_at(-84.5), -84.7, side=sx)
        # (its ends and the terraces it steps down, in the world's own z)
        walk_z = [b.at(0.0, 0.0, z)[2] for z in (ROPEWALK[2] + 2.0, ROPEWALK[3] - 2.0)]
        steps = [[b.at(0.0, 0.0, z)[2], round(stepped_at(z + 0.1), 2)]
                 for z in [ROPEWALK[2] + k * STEP for k in range(int((ROPEWALK[3] - ROPEWALK[2]) // STEP) + 1)]]
        b.rig("slip_ropewalk", sx * 87.0, 0.0, -64.0, z0=walk_z[0], z1=walk_z[1], steps=steps, side=sx)
        b.rig("slip_crane", sx * 31.4, QUAY + 13.0, 4.0, drop=9.0, seed=int(sx + 2))
        b.rig("slip_crane", sx * 110.6, QUAY + 11.4, -34.0, drop=8.0, seed=int(sx + 5))
        # caulkers at the stages' inner edges: below, only where the stage
        # over it leaves headroom; above, along her quarterdeck, where her
        # side stands high enough to work
        for k, (y, zs) in enumerate(((15.6, (-89.2, -52.2)), (DECK_Y - 0.4, (-86.0, -82.0)))):
            b.rig("slip_caulkers", sx * 9.6, y, sum(zs) / 2.0, side=sx, seed=k,
                  zs=[b.at(0.0, 0.0, z)[2] for z in zs])
        b.rig("slip_smoke", sx * 71.8, stepped_at(-59.0) + 0.35 + 13.0, -59.5, seed=int(sx + 2))
        b.rig("slip_smoke", sx * 74.6, stepped_at(-84.5) + 8.6, -84.7, seed=int(sx + 4), thin=1)
        b.rig("slip_boats", sx * 20.0, SEA_TOP, 58.0, r=9.0, seed=int(sx + 2))
        b.rig("slip_confetti", sx * 18.0, QUAY + 12.0, -6.0, r=12.0, seed=int(sx + 2))
    for sx in (1.0, -1.0):
        b.rig("slip_bell", sx * 32.0, QUAY + 8.3, (BELL[2] + BELL[3]) / 2.0, side=sx)
        b.rig("slip_salute", sx * 106.5, TY + 1.4, 50.0, side=sx)
        b.cyl([sx * 106.0, TY + 1.4 + 7.0, 44.5], [0.6, 14.0, 0.6], WHITE)
        b.sphere([sx * 106.0, TY + 1.4 + 14.3, 44.5], [0.8, 0.8, 0.8], GOLD, material="metal")
        b.rig("slip_flags", sx * 106.0, TY + 1.4 + 14.0, 44.5, colour=("#2a5aa8" if sx > 0 else "#c8302a"), seed=9,
              big=1)
    # the band on the hilltop west of the altar, in an arc facing down the slip
    band = [(-21.0, -105.0, 0.5, "drum"), (-17.6, -103.6, 0.42, "horn"), (-14.0, -103.0, 0.36, "tuba"),
            (-10.4, -102.6, 0.3, "horn"), (-15.8, -106.8, 0.42, "horn")]
    b.rig("slip_band", -14.0, PLATEAU, -104.0,
          spots=[b.at(x, stepped_at(z), z) + [yaw, what] for x, z, yaw, what in band])
    b.rig("slip_cat", 0.0, DECK_Y + 1.6, BOW - 4.0)
    b.rig("slip_dog", 0.0, QUAY, 0.0, r=26.0)
    # shared: gulls, the surf on the shores
    b.rig("rr_gulls", 0.0, 40.0, -60.0, r=60.0, n=6, seed=3)
    b.rig("rr_gulls", 0.0, 26.0, 50.0, r=40.0, n=5, seed=8)
    for sx in (1.0, -1.0):
        b.rig("rr_surf", sx * (SHORE_X + 6.5), SEA_TOP + 0.3, -60.0, w=90.0, yaw=sx * math.pi / 2.0)
        b.rig("rr_surf", sx * 66.0, SEA_TOP + 0.3, SOUTH + 15.5, w=90.0, yaw=0.0)


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"),
                       (0.0, -70.0, "the slip"), (0.0, -106.0, "the altar"), (0.0, 50.0, "the launch basin")):
        b.landmark(x, z, name)
    b.camera(140.0, 26.0, 30.0, 0.0, 10.0, -40.0)
    b.camera(0.0, 60.0, 150.0, 0.0, 8.0, -40.0)
    b.camera(40.0, 22.0, -20.0, 0.0, 16.0, -70.0)
    b.camera(24.0, 6.0, 20.0, 0.0, 6.0, -30.0)
    b.extra.update({"twist": "launch", "hull_key": "hull_slip", "launch_every": [44.0, 58.0], "launch_for": 14.0,
                    "warn": 7.0, "accent": "#e0b040", "twist_line": "the launch",
                    "slip": {"x": 0.0, "half": HALF_WAY, "stern": STERN, "bow": BOW, "run": RUN, "top": lane_at(STERN),
                             "slope": SLOPE, "height": 17.0, "foot": BASIN[2] - 4.0, "keel": KEEL}})


def build(b: ArenaArea) -> None:
    rng = random.Random(0x5A1F)
    isle = Isle(b, rng)
    POLES.clear()
    _sea(isle)
    _edges(isle)
    _yard(isle)
    _terraces(isle)
    _slip(isle)
    _hull(isle)
    _scaffold(isle)
    _christening(isle)
    _altar(isle)
    _stands(isle)
    _basin(isle)
    _dock(isle)
    _loft(isle)
    _yardwork(isle)
    _town(isle)
    _furniture(isle)
    _lowyard(isle)
    _treasure(isle)
    _life(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _meta(isle)
