"""The Tomb of Amenkhet -- an excavation in the Valley of the Kings,
November 1922: the steps found under the workmen's huts, the sealed doors
opened, the gold glinting in the candlelight.

Layout (north is -z)::

    z -72 .. -44  the head of the valley: the cliffs, old tomb mouths
    z -41 ..  18  THE TOMB under the valley floor (8 down): sixteen steps
                  from the floor of the valley to the sealed door, the
                  corridor, the antechamber crammed with couches, chariots
                  and caskets, the two guardians either side of the sealed
                  doorway to the burial chamber and its gilded shrine, the
                  annex, the treasury and its Anubis -- and behind a
                  painted wall in the treasury, a robbers' tunnel, freshly
                  dug, up into the dig house's storeroom
    x  30 ..  58  the DIG HOUSE: the storeroom, the director's office, the
                  veranda, the stair up to its roof
    z  18 ..  72  the CAMP: the tents, the sorting tent, the generator and
                  its lamps on their poles, the spoil heaps and the cart on
                  its rails, the guards' hut, the donkeys

The twist is the pharaoh's curse: the lamps gutter and the tomb goes
dark -- nobody can see who is who.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, backdrop, carve, flight, ground, letters, perimeter, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import stamp
from ..prop_panic.rooms import covering, tiled
from .common import Walls, flight_rail, hang, paint_room, rail, rail_gaps, rig, room, stair, wall_pic
from .hacienda import _candle

HALF = (72.0, 72.0)
SKY = {"top": "#2a3a6a", "horizon": "#ffb070", "sun": [0.6, 0.12, 0.5], "clouds": 0.15, "tint": "#ffd8a8"}
AMBIENT = "#8a6a5a"
GROUND = "#d8b480"
FOG = 650.0

# ------------------------------------------------------------------ palette
SAND = "#d8b480"
ROCK = "#b89060"
ROCK_DARK = "#8a6a44"
PLASTER = "#e8d0a0"        # the tomb's plastered walls, painted
GOLD = "#e8b83a"
BLACK = "#1a1612"
CANVAS = "#e8dcc0"
WOOD = "#8a6a44"
WOOD_DARK = "#5a4028"
MUD = "#c8a070"            # the dig house's mudbrick
IRON = "#2a2a30"
BLUE = "#2a5aa8"

# ----------------------------------------------------------------- levels
T, P = 1.0, 0.6
H = P / 2.0
BASE = 0.0
UG = -8.0                  # the tomb's floor
LID = -1.0                 # the underside of the rock over it
HF = 0.6                   # the dig house's floor
HC = 9.0                   # its ceiling
HR = 9.6                   # its roof
DOOR = 6.2                 # the tomb's doorways are low
# the tomb's spaces: their holes in the valley floor (the walls stand in
# the rims, the rock round them)
COURT = (-3.6, 3.6, 2.0, 18.0)                  # the steps down and the court at their foot
STEPS = (-3.0, 3.0, 18.0, 8.0)                  # lane x0, x1; top z, foot z
CORR = (-3.6, 3.6, -10.6, 2.0)
ANTE = (-16.6, 16.6, -22.6, -10.6)
ANNEX = (-28.6, -16.6, -21.6, -11.4)
BURIAL = (-12.6, 12.6, -36.6, -22.6)
TREAS = (12.6, 24.6, -40.6, -25.4)
TUNNEL = (24.6, 43.2, -35.6, -27.2)
HOLES = [COURT, CORR, ANTE, ANNEX, BURIAL, TREAS, TUNNEL]
SHRINE = (-4.0, 4.0, -33.0, -27.6)
# the robbers' stair up into the storeroom: lane z0, z1; foot x, top x
ROBBERS = (-35.0, -27.8, 34.6, 43.2)
WELL_ROBBERS = (ROBBERS[2] - 4.0, ROBBERS[3], ROBBERS[0], ROBBERS[1])
HOUSE = (30.0, 58.0, -40.0, -20.0)
VERANDA = (30.0, 58.0, -20.0, -13.0)
ROOFSTAIR = (58.6, 64.6, -14.0, -26.0)          # lane x0, x1; foot z, top z
LANDING = (58.4, 64.6, -30.0, -26.0)
TENTS = [(-46.0, 30.0), (-30.0, 50.0), (34.0, 46.0), (52.0, 30.0)]
SORTING = (6.0, 26.0, 30.0, 44.0)
GENERATOR = (-26.0, 24.0)
HEAPS = [(-44.0, -26.0, 4.0), (56.0, 6.0, 3.0), (-50.0, 58.0, 3.0)]
RAILS = [(-6.0, 24.0), (-20.0, 30.0), (-40.0, 30.0), (-50.0, 22.0)]
POLES = [(-18.0, 14.0), (18.0, 14.0), (-20.0, 30.6), (26.0, -10.0)]


def _door(a: float, c: float, y: float = UG, h: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (a, c, y, y + h, "open")


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(GOLD, WOOD_DARK)
    w.proud = 0.08
    dg = _door
    # ---- the tomb: the court and the corridor (their walls rise to the
    # valley floor in the open court)
    for x in (-3.3, 3.3):
        w.add("z", x, COURT[2], COURT[3], UG, BASE, ROCK)
        w.add("z", x, CORR[2], CORR[3], UG, LID, ROCK)
    w.add("x", -10.9, ANTE[0], ANTE[1], UG, LID, PLASTER, [dg(-3.0, 3.0)])
    w.add("x", -22.3, ANTE[0], ANTE[1], UG, LID, PLASTER, [dg(-3.0, 3.0)])
    w.add("z", -16.3, -22.0, -11.2, UG, LID, PLASTER, [dg(-20.0, -14.6)])
    w.add("z", 16.3, -22.0, -11.2, UG, LID, PLASTER)
    for z in (-21.3, -11.7):
        w.add("x", z, ANNEX[0], -16.6, UG, LID, ROCK)
    w.add("z", -28.3, -21.0, -12.0, UG, LID, ROCK)
    w.add("z", -12.3, -36.0, -22.6, UG, LID, PLASTER)
    w.add("z", 12.3, -36.0, -22.6, UG, LID, PLASTER, [dg(-34.0, -28.6)])
    w.add("z", 12.9, -40.0, -26.0, UG, LID, PLASTER, [dg(-34.0, -28.6)])
    w.add("x", -36.3, -12.6, 12.6, UG, LID, PLASTER)
    w.add("x", -40.3, 12.6, TREAS[1], UG, LID, PLASTER)
    w.add("x", -25.7, 12.6, TREAS[1], UG, LID, PLASTER)
    w.add("z", 24.3, -40.0, -26.0, UG, LID, PLASTER, [dg(ROBBERS[0], ROBBERS[1])])
    for z in (-35.3, -27.5):
        w.add("x", z, TUNNEL[0], HOUSE[0], UG, LID, ROCK_DARK)
        w.add("x", z, HOUSE[0], ROBBERS[3], UG, BASE, ROCK_DARK)
    # ---- the dig house
    hx0, hx1, hz0, hz1 = HOUSE
    win = lambda a, c: (a, c, HF + 3.0, HF + 6.4, "win")
    w.add("x", hz1 - H, hx0, hx1, HF, HC, MUD, [(36.0, 41.4, HF, HF + 7.0, "door"), win(44.0, 46.4),
                                                 (50.0, 55.4, HF, HF + 7.0, "door")], out=1)
    w.add("x", hz0 + H, hx0, hx1, HF, HC, MUD, [win(34.0, 37.0), win(52.0, 55.0)], out=-1)
    w.add("z", hx0 + H, hz0 + P, hz1 - P, HF, HC, MUD, [win(-26.0, -23.0)], out=-1)
    w.add("z", hx1 - H, hz0 + P, hz1 - P, HF, HC, MUD, [win(-34.0, -31.0)], out=1)
    w.add("z", 47.7, hz0 + P, hz1 - P, HF, HC, MUD, [(-27.4, -22.6, HF, HF + 7.0, "door")])
    w.trim_from_door = True
    return w


# ================================================================ the ground
def _terrain(b: ArenaArea) -> None:
    """The rock over the tomb (its lid, the court open to the sky), the
    tomb's floors, the dig house's floor (the robbers' stairwell in it),
    the spoil heaps, the valley's head."""
    for rect in HOLES:
        slab(b, rect, UG, 1.0, ROCK_DARK)
    lid_area = [r for r in HOLES if r is not COURT]
    for rect in lid_area:
        x0, x1, z0, z1 = rect
        if x1 > HOUSE[0] and rect is TUNNEL:
            x1 = HOUSE[0]
        slab(b, (x0, x1, z0, z1), BASE, -LID, ROCK)
        tiled(b, (x0, x1, z0, z1), BASE, SAND, "tomb_sand", 12.0)
    covering(b, (-3.0, 3.0, COURT[2], STEPS[3]), UG, "#b89a70", "tomb_sand")
    # the dig house's floor round the robbers' stairwell
    hx0, hx1, hz0, hz1 = HOUSE
    for piece in carve((hx0, hx1, hz0, hz1), [WELL_ROBBERS]):
        slab(b, piece, HF, HF, "#a88a60")
    slab(b, (hx0, hx1, hz1, VERANDA[3]), HF, HF, "#a88a60")
    # the spoil heaps: sand in tiers
    for x, z, n in HEAPS:
        for k in range(int(n)):
            s = 16.0 - k * 4.0
            b.box([x, 0.6 + k * 1.2, z], [s, 1.2, s * 0.8], "#d0a870" if k % 2 else "#c89e66")
    # the head of the valley: rock heaped against the north wall, old tomb
    # mouths cut in it
    rng = random.Random(7)
    for k in range(12):
        x0 = -72.0 + k * 12.0
        h = rng.uniform(16.0, 30.0)
        d = rng.uniform(10.0, 18.0)
        b.box([x0 + 6.0, h / 2.0, -72.0 + d / 2.0], [12.0, h, d], ROCK if k % 2 else "#a88050")
        if k in (2, 5, 9):
            b.box([x0 + 6.0, 3.6, -72.0 + d + 0.05], [4.0, 7.2, 0.1], "#1a1410", collide=False)


# ================================================================ the floors
def _slabs(b: ArenaArea) -> None:
    hx0, hx1, hz0, hz1 = HOUSE
    slab(b, (hx0 - 0.4, hx1 + 0.4, hz0 - 0.4, hz1 + 0.4), HR, HR - HC, "#b89060")
    vx0, vx1, vz0, vz1 = VERANDA
    slab(b, (vx0, vx1, vz0 + 0.4, vz1), 8.4, 0.4, WOOD_DARK)
    for x in (31.0, 38.0, 45.0, 52.0, 57.0):
        b.box([x, (HF + 8.0) / 2.0, vz1 - 0.6], [0.6, 8.0 - HF, 0.6], WOOD)
    slab(b, LANDING, HR, HR, MUD)


# ================================================================ the stairs
def _stairs(b: ArenaArea) -> None:
    flight(b, "z", STEPS[3], STEPS[2], STEPS[0], STEPS[1], UG, BASE, "#c8a070", fill=UG, rise=1.0)
    flight(b, "x", ROBBERS[2], ROBBERS[3], ROBBERS[0], ROBBERS[1], UG, HF, ROCK_DARK, fill=UG)
    flight(b, "z", ROOFSTAIR[2], ROOFSTAIR[3], ROOFSTAIR[0], ROOFSTAIR[1], BASE, HR, WOOD, fill=BASE)
    flight_rail(b, "z", ROOFSTAIR[1] - 0.2, ROOFSTAIR[2], ROOFSTAIR[3], BASE, HR, WOOD_DARK, cap=WOOD_DARK)
    # the veranda's step, the house's
    flight(b, "z", VERANDA[3] + 1.2, VERANDA[3], 34.0, 44.0, BASE, HF, MUD, fill=BASE, rise=0.6)


def _rails(b: ArenaArea) -> None:
    """The stones round the court's mouth; the robbers' stairwell; the dig
    house's roof."""
    rail(b, "z", -3.9, COURT[2], COURT[3], BASE, "#c8a070", height=2.4, cap="#c8a070")
    rail(b, "z", 3.9, COURT[2], COURT[3], BASE, "#c8a070", height=2.4, cap="#c8a070")
    rail(b, "x", COURT[2] - 0.3, -4.2, 4.2, BASE, "#c8a070", height=2.4, cap="#c8a070")
    rail(b, "x", ROBBERS[0] - 0.3, HOUSE[0] + P, ROBBERS[3], HF, WOOD, cap=WOOD_DARK, screen=1.0)
    rail(b, "x", ROBBERS[1] + 0.3, HOUSE[0] + P, ROBBERS[3], HF, WOOD, cap=WOOD_DARK, screen=1.0)
    hx0, hx1, hz0, hz1 = HOUSE
    rail(b, "x", hz0 + 0.3, hx0, hx1, HR, MUD, height=2.4, cap="#b89060")
    rail(b, "x", hz1 - 0.3, hx0, hx1, HR, MUD, height=2.4, cap="#b89060")
    rail(b, "z", hx0 + 0.3, hz0 + 0.6, hz1 - 0.6, HR, MUD, height=2.4, cap="#b89060")
    rail_gaps(b, "z", hx1 - 0.3, hz0 + 0.6, hz1 - 0.6, HR, MUD, [(LANDING[2], LANDING[3])], height=2.4, cap="#b89060")
    rail(b, "x", LANDING[2] + 0.3, hx1, LANDING[1], HR, MUD, height=2.4, cap="#b89060")
    rail(b, "z", LANDING[1] - 0.3, LANDING[2] + 0.6, LANDING[3], HR, MUD, height=2.4, cap="#b89060")


# ================================================================== the rooms
ROOMS = [
    ("the antechamber", (-16.0, 16.0, -22.0, -11.2), UG, LID, PLASTER, "#a88a60", "tomb_sand", "#c8b088"),
    ("the annex", (ANNEX[0] + P, -16.6, -21.0, -12.0), UG, LID, "#c8a878", "#a88a60", "tomb_sand", "#b89a70"),
    ("the burial chamber", (-12.0, 12.0, -36.0, -22.6), UG, LID, "#e8c060", "#a88a60", "tomb_sand", "#2a2a5a"),
    ("the treasury", (13.2, 24.0, -40.0, -26.0), UG, LID, PLASTER, "#a88a60", "tomb_sand", "#c8b088"),
    ("the storeroom", (HOUSE[0] + P, 47.4, HOUSE[2] + P, HOUSE[3] - P), HF, HC, "#e8d8b8", "#a88a60", "planks",
     "#c8b898"),
    ("the office", (48.0, HOUSE[1] - P, HOUSE[2] + P, HOUSE[3] - P), HF, HC, "#d8e0d0", "#8a6a48", "planks",
     "#c8b898"),
]
DECOR = {"the antechamber": "tomb_frieze", "the treasury": "tomb_frieze"}


def _rooms(b: ArenaArea, w: Walls) -> None:
    for name, inner, y0, y1, colour, floor, decal, ceil in ROOMS:
        skip = [WELL_ROBBERS] if name == "the storeroom" else []
        paint_room(b, w, inner, y0, y1, colour, floor=floor, decal=decal, ceil=ceil,
                   ceil_decal="tomb_stars" if name == "the burial chamber" else "", floor_skip=skip)
    # the painted walls of the tomb's rooms, a frieze over the plaster
    for name, inner, y0, y1, colour, floor, decal, ceil in ROOMS[:4]:
        dec = DECOR.get(name)
        if not dec:
            continue
        x0, x1, z0, z1 = inner
        for face, at, lo, hi in (("z-", z0, x0, x1), ("z+", z1, x0, x1), ("x-", x0, z0, z1), ("x+", x1, z0, z1)):
            out = 0.07
            if face[0] == "z":
                z = at + (out if face == "z-" else -out)
                b.box([(lo + hi) / 2.0, y0 + 5.4, z], [hi - lo - 0.4, 1.6, 0.04], "#e8c060", collide=False, decal=dec)
            else:
                x = at + (out if face == "x-" else -out)
                b.box([x, y0 + 5.4, (lo + hi) / 2.0], [0.04, 1.6, hi - lo - 0.4], "#e8c060", collide=False, decal=dec)
    # the corridor and the court: rough rock, sand underfoot
    covering(b, (-3.0, 3.0, -10.0, COURT[2]), UG, "#b89a70", "tomb_sand")


# ================================================================ furniture
def _casket(b: ArenaArea, x: float, z: float, y: float, w: float, d: float, h: float, colour: str) -> None:
    b.box([x, y + h / 2.0, z], [w, h, d], colour)
    b.box([x, y + h + 0.1, z], [w + 0.2, 0.2, d + 0.2], GOLD, material="metal")


def _couch(b: ArenaArea, x0: float, x1: float, z: float, y: float, head: str) -> None:
    """A ritual couch: a gilded bed on beast-legs, the beast's head at its
    end."""
    b.box([(x0 + x1) / 2.0, y + 2.0, z], [x1 - x0, 0.4, 2.2], GOLD, material="metal")
    for x in (x0 + 0.4, x1 - 0.4):
        for dz in (-0.8, 0.8):
            b.box([x, y + 0.9, z + dz], [0.4, 1.8, 0.4], GOLD, material="metal")
    b.box([x1 - 0.2, y + 3.4, z], [0.6, 2.4, 1.6], GOLD, material="metal")
    b.box([x1 + 0.1, y + 4.6, z], [1.2, 1.2, 1.4], head, material="metal")


def _tent(b: ArenaArea, x: float, z: float, w: float = 6.0, d: float = 8.0) -> None:
    b.box([x, 2.0, z], [w, 4.0, d], CANVAS)
    b.wedge([x, 5.0, z], [w + 0.4, 2.0, d + 0.4], CANVAS, r=[0.0, 0.0, 0.0])
    b.box([x, 1.8, z + d / 2.0 + 0.03], [2.0, 3.6, 0.06], "#3a3020", collide=False)


def _furnish(b: ArenaArea) -> List[Tuple[float, float, float]]:
    wicks: List[Tuple[float, float, float]] = []
    y = UG
    # ---- the court: the sealed door's plaster, broken, the stones
    for x in (-2.4, 2.2):
        b.box([x, y + 0.5, 4.0], [1.6, 1.0, 1.4], ROCK)
    # ---- the antechamber: couches along the south wall, the chariots,
    # caskets along the north, the guardians either side of the doorway
    _couch(b, -15.0, -9.6, -12.6, y, "#e8c870")
    _couch(b, -9.0, -5.0, -12.6, y, "#2a2a2a")
    for x in (6.0, 11.0):
        b.box([x, y + 1.6, -13.2], [3.6, 1.6, 2.6], GOLD, material="metal")
        b.cyl([x, y + 1.4, -11.8], [2.8, 0.3, 2.8], WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0])
    for x, w, d, h, c in ((-13.0, 3.0, 1.8, 2.0, "#f2e8d0"), (-9.0, 2.4, 1.6, 2.6, WOOD), (9.0, 2.6, 1.8, 2.2, "#3a2a1a"),
                          (13.0, 3.0, 1.6, 1.8, "#f2e8d0")):
        _casket(b, x, -21.0, y, w, d, h, c)
    for x in (-4.6, 4.6):
        b.box([x, y + 0.8, -21.0], [1.8, 1.6, 1.8], BLACK)
    # ---- the annex: the jumble the robbers left
    for x, z, s, c in ((-26.0, -13.6, 2.0, WOOD), (-23.0, -13.4, 1.6, "#f2e8d0"), (-26.6, -19.4, 2.4, WOOD_DARK),
                       (-19.4, -19.6, 1.8, GOLD)):
        b.box([x, y + s / 2.0, z], [s, s, s], c, material="metal" if c == GOLD else "")
    b.box([-25.6, y + 2.6, -19.4], [1.4, 0.8, 1.6], "#a87a4a")
    b.box([-21.0, y + 0.8, -20.2], [3.6, 1.6, 1.4], "#5a4028")
    # ---- the burial chamber: the gilded shrine, the paintings
    sx0, sx1, sz0, sz1 = SHRINE
    b.box([(sx0 + sx1) / 2.0, y + 3.6, (sz0 + sz1) / 2.0], [sx1 - sx0, 7.2, sz1 - sz0], GOLD, material="metal",
          decal="tomb_shrine")
    b.box([(sx0 + sx1) / 2.0, y + 7.5, (sz0 + sz1) / 2.0], [sx1 - sx0 + 0.6, 0.6, sz1 - sz0 + 0.6], GOLD,
          material="metal")
    b.box([0.0, y + 3.0, sz1 + 0.05], [2.4, 4.2, 0.1], "#2a5ab8", collide=False)
    for x in (-10.0, 10.0):
        wicks.append(_candle(b, x, -24.4, y, 1.4))
    # ---- the treasury: the canopic shrine, model boats, the caskets
    b.box([18.0, y + 3.0, -37.4], [4.0, 6.0, 4.0], GOLD, material="metal", decal="tomb_shrine")
    b.box([18.0, y + 6.3, -37.4], [4.6, 0.6, 4.6], GOLD, material="metal")
    for x in (14.4, 22.4):
        _casket(b, x, -38.6, y, 2.4, 1.6, 1.8, "#3a2a1a")
    b.box([18.0, y + 1.0, -27.2], [4.0, 2.0, 1.6], BLACK)
    b.box([18.0, y + 2.05, -27.2], [4.2, 0.1, 1.8], GOLD, material="metal")
    # ---- the robbers' tunnel: their candle-ends, a dropped scarab, a basket
    b.box([27.0, y + 0.5, -33.6], [1.6, 1.0, 1.0], "#a87a4a")
    wicks.append(_candle(b, 29.0, -29.0, y, 0.5))
    # ---- the dig house: the storeroom's shelves of finds, crates; the
    # office: the desk, the typewriter, the safe, the map
    y = HF
    b.box([HOUSE[0] + P + 0.66, y + 3.0, -24.0], [1.2, 6.0, 6.0], WOOD, decal="tomb_finds")
    b.box([40.0, y + 3.0, HOUSE[2] + P + 0.66], [10.0, 6.0, 1.2], WOOD, decal="tomb_finds")
    for x, z in ((35.0, -23.0), (38.0, -23.6), (44.6, -37.6)):
        b.box([x, y + 1.0, z], [2.0, 2.0, 2.0], "#c8a878")
    b.box([53.0, y + 1.6, -36.6], [4.4, 3.2, 2.2], WOOD_DARK)
    b.box([53.0, y + 3.4, -36.6], [1.2, 0.5, 0.9], "#2a2a2a")
    b.box([HOUSE[1] - P - 0.86, y + 1.8, -24.0], [1.6, 3.6, 2.0], IRON, material="metal")
    wall_pic(b, "x+", HOUSE[1] - P, -30.0, y + 5.0, 5.0, 3.4, "tomb_plan", frame=WOOD_DARK)
    wicks.append(_candle(b, 51.6, -36.6, y + 3.2, 0.6))
    # ---- the veranda: deck chairs, a table, the water jars
    for x in (40.0, 44.0):
        b.box([x, 0.9, -16.0], [1.8, 1.8, 2.4], CANVAS)
    b.cyl([48.0, 1.6, -16.6], [2.4, 0.2, 2.4], WOOD)
    b.cyl([48.0, 0.8, -16.6], [0.4, 1.6, 0.4], WOOD_DARK)
    # ---- the roof: chairs, a telescope on its tripod
    b.box([40.0, HR + 0.9, -32.0], [1.8, 1.8, 2.4], CANVAS)
    b.box([50.0, HR + 2.0, -30.0], [0.3, 4.0, 0.3], IRON, material="metal")
    # ---- the camp: tents, the sorting tent and its tables of pots, the
    # guards' hut, the generator's shed, poles for the lamps
    for x, z in TENTS:
        _tent(b, x, z)
    sx0, sx1, sz0, sz1 = SORTING
    for x in (sx0, sx1):
        for z in (sz0, sz1):
            b.box([x, 4.1, z], [0.4, 8.2, 0.4], WOOD)
    b.box([(sx0 + sx1) / 2.0, 8.3, (sz0 + sz1) / 2.0], [sx1 - sx0 + 1.0, 0.2, sz1 - sz0 + 1.0], CANVAS, collide=False)
    for z in (34.0, 40.0):
        b.box([16.0, 1.5, z], [10.0, 0.2, 2.4], WOOD)
        for dx in (-4.4, 4.4):
            b.box([16.0 + dx, 0.7, z], [0.3, 1.4, 2.0], WOOD_DARK)
        for k in range(6):
            b.cyl([12.0 + k * 1.6, 2.0, z], [0.8, 0.8, 0.8], ["#c86a4a", "#e8d8b0", "#3a6a8a"][k % 3])
    b.box([-60.0, 3.0, 4.0], [6.0, 6.0, 6.0], MUD)
    b.box([-60.0, 6.2, 4.0], [7.0, 0.4, 7.0], WOOD_DARK)
    gx, gz = GENERATOR
    b.box([gx, 1.6, gz], [4.0, 3.2, 3.0], "#3a4a3a", material="metal")
    for x, z in POLES:
        b.box([x, 6.0, z], [0.4, 12.0, 0.4], WOOD_DARK)
    # the rails and their sleepers from the court to the heap
    for (ax, az), (bx, bz) in zip(RAILS, RAILS[1:]):
        n = int(math.hypot(bx - ax, bz - az) // 2.0)
        yaw = math.atan2(bx - ax, bz - az)
        for k in range(n):
            u = (k + 0.5) / n
            b.box([ax + (bx - ax) * u, 0.1, az + (bz - az) * u], [3.0, 0.2, 0.6], WOOD_DARK, collide=False,
                  r=[0.0, yaw, 0.0])
        for side in (-0.8, 0.8):
            mx, mz = (ax + bx) / 2.0 + math.cos(yaw) * side, (az + bz) / 2.0 - math.sin(yaw) * side
            b.box([mx, 0.3, mz], [0.2, 0.2, math.hypot(bx - ax, bz - az)], "#5a5a60", material="metal",
                  collide=False, r=[0.0, yaw, 0.0])
    return wicks


def _boulder(b: ArenaArea, x: float, z: float, s: float, rng: random.Random) -> None:
    b.sphere([x, s * 0.35, z], [s, s * 0.8, s * rng.uniform(0.8, 1.1)], ROCK if rng.random() < 0.5 else ROCK_DARK)


def _dressing(b: ArenaArea, rng: random.Random) -> None:
    """The treasures packed into the tomb, the paintings on the burial
    chamber's walls, the camp's clutter, the director's motor car, the
    rock path up to the lookout."""
    y = UG
    # ---- the antechamber: alabaster vases on the caskets, the golden
    # throne, bundles of food cases
    for x, h in ((-13.0, 2.0), (-9.0, 2.6), (9.0, 2.2), (13.0, 1.8)):
        b.cyl([x, y + h + 0.2 + 0.8, -21.0], [0.8, 1.6, 0.8], "#f2ece0", collide=False)
        b.cone([x, y + h + 0.2 + 2.0, -21.0], [0.6, 0.8, 0.6], "#f2ece0", collide=False)
    b.box([14.4, y + 1.4, -18.0], [2.0, 0.4, 2.0], GOLD, material="metal")
    b.box([14.4, y + 3.0, -18.9], [2.0, 2.8, 0.3], GOLD, material="metal", decal="tomb_throne")
    for dx in (-0.8, 0.8):
        for dz in (-0.8, 0.8):
            b.box([14.4 + dx, y + 0.6, -18.0 + dz], [0.3, 1.2, 0.3], GOLD, material="metal")
    for k in range(2):
        b.box([-6.6, y + 0.6 + k * 1.2, -21.4], [1.6, 1.2, 1.0], "#f2ece0")
    # ---- the burial chamber's paintings, the shrine's doors standing open
    wall_pic(b, "z-", -36.0, -6.0, y + 4.2, 9.0, 4.4, "tomb_painted", colour="#e8c060", frame="#2a2a5a")
    wall_pic(b, "z-", -36.0, 6.0, y + 4.2, 9.0, 4.4, "tomb_opening", colour="#e8c060", frame="#2a2a5a")
    wall_pic(b, "x-", -12.0, -29.0, y + 4.2, 10.0, 4.4, "tomb_baboons", colour="#e8c060", frame="#2a2a5a")
    wall_pic(b, "x+", 12.0, -24.6, y + 4.2, 2.6, 4.4, "tomb_painted", colour="#e8c060", frame="#2a2a5a")
    sx0, sx1, sz0, sz1 = SHRINE
    for x in (sx0 - 0.05, sx1 + 0.05):
        b.box([x, y + 3.6, sz1 - 1.0], [0.1, 6.4, 1.8], GOLD, material="metal", collide=False, decal="tomb_shrine")
    b.box([0.0, y + 2.6, sz1 + 0.12], [1.8, 2.4, 0.06], "#c8b090", collide=False)
    # ---- the treasury: model boats on the chests, shabti boxes
    for x in (14.4, 22.4):
        b.box([x, y + 2.3, -38.6], [0.8, 0.4, 2.4], "#8a5a2a", collide=False)
        b.box([x, y + 3.0, -38.6], [0.1, 1.2, 0.1], "#5a3a1a", collide=False)
        b.box([x, y + 3.1, -38.6], [0.06, 0.8, 1.0], "#f2ece0", collide=False)
    for x in (14.6, 16.4, 20.6, 22.4):
        b.box([x, y + 0.7, -26.7], [1.4, 1.4, 1.2], BLACK)
        b.box([x, y + 1.42, -26.7], [1.5, 0.06, 1.3], GOLD, material="metal", collide=False)
    # ---- the annex: the robbers' jumble, the coffin of an older burial
    b.box([-25.4, y + 0.5, -16.0], [5.0, 1.0, 1.8], "#3a2a1a")
    for x, z in ((-27.0, -13.0), (-25.6, -13.0), (-27.0, -20.0)):
        b.cyl([x, y + 0.7, z], [1.2, 1.4, 1.2], "#c8a058")
    b.box([-24.0, y + 1.2, -20.2], [1.6, 0.3, 1.4], "#8a5a2a")
    # ---- the camp: two more tents, crates and baskets, the guards' fire,
    # the water cart, the director's motor car, boulders
    for x, z in ((-56.0, 48.0), (60.0, 52.0)):
        _tent(b, x, z)
    for x, z in ((-40.0, 36.0), (-38.0, 38.4), (28.0, 40.0), (46.0, 38.0), (-24.0, 56.0)):
        b.box([x, 0.9, z], [1.8, 1.8, 1.8], "#c8a878")
    for x, z in ((-44.0, 38.6), (30.6, 41.6), (-26.0, 58.4)):
        b.cyl([x, 0.8, z], [1.6, 1.6, 1.6], "#a87a3a")
    for k in range(7):
        a = k * math.tau / 7.0
        b.sphere([-52.0 + math.cos(a) * 1.6, 0.3, 16.0 + math.sin(a) * 1.6], [0.9, 0.6, 0.9], ROCK_DARK)
    b.box([-52.0, 0.1, 16.0], [1.4, 0.2, 1.4], "#3a2418", collide=False)
    b.cyl([10.0, 1.8, 58.0], [3.0, 3.6, 3.0], WOOD, r=[0.0, 0.0, math.pi / 2.0])
    b.box([10.0, 1.0, 56.0], [0.4, 2.0, 0.4], WOOD_DARK)
    car = (44.0, 4.0)
    b.box([car[0], 2.4, car[1]], [3.6, 1.6, 7.0], "#1a1a1e")
    b.box([car[0], 3.9, car[1] - 0.6], [3.4, 1.4, 3.4], "#1a1a1e")
    b.box([car[0], 4.7, car[1] + 1.4], [3.4, 0.1, 1.4], "#2a2a30", material="glass", alpha=0.5)
    for dz in (-2.4, 2.4):
        for dx in (-1.9, 1.9):
            b.cyl([car[0] + dx, 1.2, car[1] + dz], [2.4, 0.4, 2.4], "#2a2a2a", r=[0.0, 0.0, math.pi / 2.0])
    for x, z, s in ((-34.0, 8.0, 2.4), (22.0, 6.0, 1.8), (-8.0, 50.0, 2.0), (36.0, 62.0, 2.6), (-40.0, 4.0, 2.2),
                    (64.0, -4.0, 2.4), (-20.0, -40.0, 3.0), (30.0, -48.0, 2.8)):
        _boulder(b, x, z, s, rng)
    # ---- the rock path up the valley's side to the lookout
    for k, (z0, z1) in enumerate(((-16.0, -10.0), (-22.0, -16.0), (-28.0, -22.0), (-34.0, -28.0), (-44.0, -34.0))):
        top = 2.0 * (k + 1)
        b.box([-64.0, top / 2.0, (z0 + z1) / 2.0], [12.0, top, z1 - z0], ROCK if k % 2 else "#a88050")
    rail(b, "z", -58.3, -44.0, -34.0, 10.0, ROCK_DARK, height=2.4, cap=ROCK_DARK)
    rail(b, "x", -43.7, -70.0, -58.6, 10.0, ROCK_DARK, height=2.4, cap=ROCK_DARK)


def _treasures(b: ArenaArea, rng: random.Random) -> None:
    """The antechamber's and the treasury's packing: boxes, jars, baskets,
    gilded statuettes, stacked along the walls clear of the doorways."""
    y = UG
    golds = [GOLD, "#f2ece0", WOOD, "#3a2a1a", "#c8a058", "#2a5aa8"]
    # spots along the walls (x, z, ok-width) clear of every doorway
    spots = [(x, -11.9) for x in (-15.0, 14.6)] + [(-15.2, z) for z in (-21.0, -12.4)] + \
            [(15.2, z) for z in (-15.0, -13.0, -21.2)] + [(x, -21.2) for x in (-11.0, -7.0, 7.0, 11.0)]
    for i, (x, z) in enumerate(spots):
        kind = i % 4
        c = golds[i % len(golds)]
        if kind == 0:
            b.box([x, y + 0.5, z], [1.2, 1.0, 1.0], c, material="metal" if c == GOLD else "")
            b.box([x, y + 1.25, z], [0.9, 0.5, 0.7], golds[(i + 2) % len(golds)])
        elif kind == 1:
            b.cyl([x, y + 0.8, z], [1.0, 1.6, 1.0], "#f2ece0")
            b.cone([x, y + 1.9, z], [0.7, 0.6, 0.7], "#f2ece0", collide=False)
        elif kind == 2:
            b.cyl([x, y + 0.6, z], [1.2, 1.2, 1.2], "#c8a058")
        else:
            b.box([x, y + 0.9, z], [0.8, 1.8, 0.8], BLACK)
            b.box([x, y + 2.1, z], [0.6, 0.6, 0.6], GOLD, material="metal")
    # the treasury: the four goddesses round the canopic shrine, its sledge
    for dx, dz in ((-2.3, 0.0), (2.3, 0.0), (0.0, 2.3)):
        b.box([18.0 + dx, y + 1.8, -37.4 + dz], [0.5 if dx else 1.0, 3.6, 1.0 if dx else 0.5], GOLD, material="metal")
    b.box([18.0, y + 0.15, -37.4], [5.0, 0.3, 5.0], WOOD_DARK)


def _camp(b: ArenaArea, rng: random.Random) -> None:
    """The camp's mess tent, the conservator's laboratory, the donkeys' pen,
    the sieves, the washing line, lanterns, baskets."""
    # ---- the mess tent: a long table, its benches, a lamp
    mx, mz = (-36.0, 62.0)
    for dx in (-6.0, 6.0):
        for dz in (-4.0, 4.0):
            b.box([mx + dx, 4.0, mz + dz], [0.4, 8.0, 0.4], WOOD)
    b.box([mx, 8.1, mz], [13.0, 0.2, 9.0], CANVAS, collide=False)
    b.box([mx, 1.5, mz], [9.0, 0.2, 2.4], WOOD)
    for dx in (-3.8, 3.8):
        b.box([mx + dx, 0.7, mz], [0.3, 1.4, 2.0], WOOD_DARK)
    for dz in (-2.0, 2.0):
        b.box([mx, 0.6, mz + dz], [8.0, 1.2, 0.8], WOOD_DARK)
    # ---- the laboratory tent: benches of bottles, the preserving bath
    lx, lz = (40.0, 26.0)
    b.box([lx, 2.6, lz], [10.0, 5.2, 7.0], CANVAS)
    b.wedge([lx, 6.2, lz], [10.4, 2.0, 7.4], CANVAS)
    b.box([lx, 2.2, lz + 3.53], [3.0, 4.4, 0.06], "#3a3020", collide=False)
    # ---- the donkeys' pen: its rails, the trough
    px0, px1, pz0, pz1 = (-62.0, -46.0, 30.0, 44.0)
    for x0, x1, z0, z1 in ((px0, px1, pz0, pz0), (px0, px1, pz1, pz1), (px0, px0, pz0, pz1)):
        n = max(1, int(max(x1 - x0, z1 - z0) // 4.0))
        for k in range(n + 1):
            u = k / n
            b.box([x0 + (x1 - x0) * u, 1.8, z0 + (z1 - z0) * u], [0.4, 3.6, 0.4], WOOD_DARK)
        for yy in (1.4, 2.9):
            b.box([(x0 + x1) / 2.0, yy, (z0 + z1) / 2.0], [max(0.25, x1 - x0), 0.3, max(0.25, z1 - z0)], WOOD)
    b.box([-56.0, 0.8, 38.0], [6.0, 1.6, 1.6], "#6a5a4a")
    b.box([-56.0, 1.62, 38.0], [5.4, 0.04, 1.0], "#3a6a8a", collide=False)
    # ---- the sieves on their frames, heaps of sifted sand
    for x, z in ((-40.0, 14.0), (34.0, 14.0)):
        for dx in (-1.6, 1.6):
            b.box([x + dx, 1.0, z], [0.3, 2.0, 0.3], WOOD)
        b.box([x, 2.1, z], [3.6, 0.2, 2.4], "#8a8a80", material="metal")
        b.box([x, 0.4, z + 2.6], [3.0, 0.8, 2.0], "#d8b888")
    # ---- lanterns on stakes
    for x, z in ((-46.0, 22.0), (-30.0, 42.0), (34.0, 38.0), (52.0, 22.0), (0.0, 40.0), (-10.0, 64.0)):
        b.box([x, 2.5, z], [0.2, 5.0, 0.2], WOOD_DARK)
        b.box([x, 5.4, z], [0.8, 1.0, 0.8], "#ffc870", material="neon")


def _valley(b: ArenaArea, rng: random.Random) -> None:
    """The valley's sides in stepped rock, the stones on its floor, the
    ruined workmen's huts over the steps, the hoist, the cables, the
    painted corridor."""
    # ---- rock stepped up the east and west sides of the valley
    for side, z_from, wmax in ((-1.0, -6.0, 5.0), (1.0, 20.0, 4.0)):
        z = z_from
        while z < 66.0:
            d = rng.uniform(8.0, 12.0)
            h = rng.uniform(10.0, 24.0)
            w = rng.uniform(3.0, wmax)
            x = side * (72.0 - w / 2.0)
            b.box([x, h / 2.0, z + d / 2.0], [w, h, d], ROCK if rng.random() < 0.5 else "#a88050")
            if side < 0:
                b.box([x - side * (w / 2.0 + 1.0), h * 0.3, z + d / 2.0], [2.0, h * 0.6, d * 0.7], ROCK_DARK)
            z += d
    # ---- stones on the valley floor
    for k in range(60):
        x, z = rng.uniform(-64.0, 64.0), rng.uniform(-40.0, 68.0)
        if abs(x) < 8.0 and -14.0 < z < 22.0:
            continue
        if 28.0 < x < 66.0 and -42.0 < z < -10.0:
            continue
        s = rng.uniform(0.4, 1.0)
        b.sphere([x, s * 0.3, z], [s, s * 0.6, s], "#c8a070" if k % 2 else "#a88a60", collide=False)
    # ---- the ruined huts of the old workmen, over the head of the steps
    for x0, x1, z0, z1 in ((-14.0, -6.0, 10.0, 16.0), (6.0, 14.0, 6.0, 12.0)):
        for (a, c, z, axis) in ((x0, x1, z0, "x"), (x0, x1, z1, "x")):
            b.box([(a + c) / 2.0, 0.7, z], [c - a, 1.4, 0.8], "#b8956a")
        for x in (x0, x1):
            b.box([x, 0.5, (z0 + z1) / 2.0], [0.8, 1.0, z1 - z0 - 0.8], "#b8956a")
    # ---- the hoist over the court: its frame, its beam, the pulley
    for x in (-4.6, 4.6):
        b.box([x, 4.0, 6.0], [0.4, 8.0, 0.4], WOOD)
    b.box([0.0, 8.2, 6.0], [9.6, 0.4, 0.4], WOOD_DARK)
    b.cyl([0.0, 7.6, 6.0], [0.8, 0.3, 0.8], IRON, material="metal", r=[math.pi / 2.0, 0.0, 0.0])
    b.box([0.0, 2.8, 6.0], [0.06, 10.4, 0.06], "#c8b890", collide=False)
    # ---- the cables from the generator to the lamp poles
    gx, gz = GENERATOR
    for (ax, az, ay), (bx, bz, by) in (((gx, gz, 3.2), (-18.0, 14.0, 11.6)), ((-18.0, 14.0, 11.6), (18.0, 14.0, 11.6)),
                                       ((gx, gz, 3.2), (-20.0, 30.6, 11.6))):
        L = math.hypot(bx - ax, bz - az)
        yaw = math.atan2(bx - ax, bz - az)
        pitch = math.atan2(by - ay, L)
        b.box([(ax + bx) / 2.0, (ay + by) / 2.0, (az + bz) / 2.0], [0.08, 0.08, math.hypot(L, by - ay)], IRON,
              collide=True, r=[-pitch, yaw, 0.0])
    # ---- the corridor and the court painted with the dead king's names
    for z in (-6.0, 0.0):
        wall_pic(b, "x-", -3.0, z, UG + 3.4, 4.0, 2.4, "tomb_glyphs", colour="#e8d0a0", frame="#8a6a44")
        wall_pic(b, "x+", 3.0, z, UG + 3.4, 4.0, 2.4, "tomb_glyphs", colour="#e8d0a0", frame="#8a6a44")
    # ---- the office's bookcase, a crate of finds in the storeroom
    b.box([HOUSE[1] - P - 0.66, HF + 3.0, -36.0], [1.2, 6.0, 4.0], WOOD_DARK, decal="tomb_finds")
    for x in (40.0, 42.4):
        b.box([x, HF + 1.0, -37.4], [2.0, 2.0, 2.0], "#c8a878")


# ===================================================================== rigs
def _rigs(b: ArenaArea, wicks: Sequence) -> None:
    at = b.at
    gx, gz = GENERATOR
    rig(b, "tomb_generator", gx, 0.0, gz, 0.0)
    rig(b, "tomb_lamps", 0.0, 0.0, 0.0, 0.0,
        pts=[(0.0, LID - 1.6, z) for z in (-4.0, -14.0)] + [(x, LID - 1.6, -16.0) for x in (-10.0, 10.0)] +
            [(x, LID - 1.6, -29.0) for x in (-8.0, 8.0)] + [(18.0, LID - 1.6, -32.0), (-22.0, LID - 1.6, -16.4)] +
            [(x, 11.4, z) for x, z in POLES])
    rig(b, "tomb_cart", 0.0, 0.0, 0.0, 0.0, path=[(x, 0.2, z) for x, z in RAILS])
    rig(b, "tomb_donkeys", -30.0, 0.0, 40.0, 0.0, path=[(-30.0, 0.0, 40.0), (0.0, 0.0, 60.0), (30.0, 0.0, 60.0)])
    rig(b, "tomb_photographer", -5.0, UG, -16.0, -0.6)
    rig(b, "tomb_anubis", 18.0, UG + 2.1, -27.2, math.pi)
    rig(b, "tomb_mummy", -23.0, UG + 0.0, -16.0, math.pi / 2.0)
    rig(b, "tomb_guardians", 0.0, 0.0, 0.0, 0.0, pts=[(-4.6, UG + 1.6, -21.0), (4.6, UG + 1.6, -21.0)])
    rig(b, "tomb_scarabs", 0.0, UG, -29.0, 0.0, r=9.0)
    rig(b, "tomb_dust", 0.0, UG + 3.0, -16.0, 0.0, rx=14.0, rz=5.0)
    rig(b, "tomb_dust", 0.0, UG + 3.0, -29.0, 0.0, rx=10.0, rz=6.0, seed=2)
    rig(b, "tomb_secret", TREAS[1] - H, UG, (ROBBERS[0] + ROBBERS[1]) / 2.0, 0.0, w=ROBBERS[1] - ROBBERS[0])
    rig(b, "tomb_flag", 44.0, HR + 0.0, -24.0, 0.0)
    rig(b, "tomb_sieve", -40.0, BASE, 16.4, 0.4)
    rig(b, "tomb_sieve", 34.0, BASE, 16.4, -0.6, seed=2)
    # ---- the people: the director at his typewriter, the foreman, the
    # guards, the cook; the candles, the generator's smoke, the kites
    # (the director typing at his desk in the dig house, the foreman over
    # the finds, a guard on a bench against his hut, an excavator taking
    # notes at a gilded chest)
    rig(b, "wd_npc", 53.0, HF, -34.2, math.pi, act="work", style="type", look="excavator", seat=1.8, top=3.2, bench=1,
        seed=1)
    rig(b, "wd_npc", 16.0, BASE, 37.0, 0.0, act="read", look="excavator", hold="notebook", seed=2)
    rig(b, "wd_npc", -60.0, BASE, 7.9, 0.0, act="sit", look="guard", seat=1.4, bench=5.0, hold="mug", seed=3)
    rig(b, "wd_npc", 6.0, UG, -15.9, 0.0, act="read", look="excavator", hold="notebook", seed=4)
    rig(b, "wd_walker", -10.0, BASE, 30.0, 0.0, look="fellah", carry="tray", speed=3.0, pause=4.0, seed=1,
        path=[(-6.0, BASE, 22.0), (-40.0, BASE, 34.0), (-50.0, BASE, 46.0)])
    rig(b, "wd_walker", 30.0, BASE, 10.0, 0.0, look="fellah", speed=3.4, pause=5.0, seed=2,
        path=[(20.0, BASE, 10.0), (40.0, BASE, -6.0), (40.0, BASE, 20.0)])
    rig(b, "wd_walker", 0.0, UG, -16.0, 0.0, look="excavator", carry="lamp", speed=2.6, pause=6.0, seed=3,
        path=[(-12.0, UG, -16.0), (12.0, UG, -16.0)])
    rig(b, "wd_candles", 0.0, 0.0, 0.0, 0.0, pts=list(wicks))
    # ---- more hands and more light about the dig
    for x, y, z, rx, rz, seed in ((-22.0, UG + 3.0, -16.4, 4.0, 3.0, 3), (18.0, UG + 3.0, -33.0, 4.0, 5.0, 4),
                                  (0.0, UG + 3.0, -4.0, 2.0, 5.0, 5)):
        rig(b, "tomb_dust", x, y, z, 0.0, rx=rx, rz=rz, seed=seed)
    rig(b, "tomb_lamps", 0.0, 0.0, 0.0, 0.0, pts=[(x, 7.4, -13.6) for x in (34.0, 44.0, 54.0)], seed=2)
    rig(b, "tomb_lamps", 0.0, 0.0, 0.0, 0.0, pts=[(-36.0, 7.4, 62.0), (40.0, 5.4, 26.0)], seed=3)
    rig(b, "tomb_lamps", 0.0, 0.0, 0.0, 0.0, pts=[(0.0, 7.0, 6.0)], seed=4)
    rig(b, "tomb_sieve", -40.0, BASE, 11.6, 3.0, seed=3)
    rig(b, "tomb_sieve", 34.0, BASE, 11.6, 2.6, seed=4)
    rig(b, "tomb_scarabs", 18.0, UG, -31.0, 0.0, r=4.0)
    rig(b, "tomb_flag", 26.0, 8.4, 30.0, 0.5)
    # (the cook at his pot on the end of the mess table, a guard sat on the
    # ground at the fire, a workman sweeping the annex, an excavator's notes)
    rig(b, "wd_npc", -30.2, BASE, 62.0, -math.pi / 2.0, act="stir", look="fellah", top=1.6, pot=1, seed=5)
    rig(b, "wd_npc", -52.0, BASE, 11.9, 0.0, act="sit", look="guard", ground=1, seed=6)
    rig(b, "wd_npc", -20.0, UG, -14.0, math.pi / 2.0, act="sweep", look="fellah", seed=7)
    rig(b, "wd_npc", -3.6, UG, -14.0, 0.6, act="read", look="excavator", hold="notebook", seed=8)
    rig(b, "wd_smoke", -52.0, 0.6, 16.0, 0.0, n=5, rise=8.0, spread=1.0, size=1.2, colour="#8a8a8a", a=0.3, seed=2)
    rig(b, "wd_smoke", -30.0, 2.0, 62.0, 0.0, n=4, rise=6.0, spread=1.0, size=1.0, colour="#a8a8a8", a=0.25, seed=3)
    rig(b, "wd_walker", 20.0, BASE, 60.0, 0.0, look="fellah", speed=2.8, pause=6.0, seed=4,
        path=[(10.0, BASE, 60.0), (30.0, BASE, 54.0), (50.0, BASE, 40.0)])
    rig(b, "wd_birds", 40.0, 40.0, -50.0, 0.0, n=4, r=24.0, colour="#2a2420", speed=0.3, seed=3)
    rig(b, "wd_smoke", gx + 1.2, 3.8, gz, 0.0, n=6, rise=10.0, spread=1.2, size=1.4, colour="#5a5a5a", a=0.35)
    rig(b, "wd_birds", 0.0, 50.0, 0.0, 0.0, n=6, r=40.0, colour="#2a2420", speed=0.35)


# ===================================================================== marks
def _meta(b: ArenaArea) -> None:
    # the party arrives in the camp, round the head of the steps
    spots = [(x, 22.0) for x in (-14.0, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0)] + \
            [(x, 28.0) for x in (-12.0, -8.0, -4.0, 0.0)] + [(x, 34.0) for x in (-12.0, -8.0, -4.0, 0.0)]
    for x, z in spots:
        b.team_spawn("start", x, BASE, z, yaw=math.pi)
    snap = dict(snap=True)
    room(b, "the camp", 0.0, BASE, 30.0, [(-20.0, 40.0), (20.0, 56.0), (-40.0, 60.0), (44.0, 60.0)], **snap)
    room(b, "the sorting tent", 16.0, BASE, 37.0, [(9.0, 43.0)], **snap)
    room(b, "the generator", -26.0, BASE, 18.0, [], **snap)
    room(b, "the spoil heap", -40.0, BASE, 22.0, [(-50.0, -12.0), (56.0, 16.0)], **snap)
    room(b, "the guards' hut", -56.0, BASE, 10.0, [], **snap)
    room(b, "the head of the valley", -20.0, BASE, -46.0, [(20.0, -46.0), (-50.0, -40.0), (60.0, -50.0)], **snap)
    room(b, "the steps", 0.0, BASE, 21.0, [], **snap)
    room(b, "the court", 0.0, UG, 4.6, [], **snap)
    room(b, "the corridor", 0.0, UG, -4.0, [], **snap)
    room(b, "the antechamber", 0.0, UG, -16.0, [(-12.0, -16.0), (12.0, -17.0)], **snap)
    room(b, "the annex", -21.0, UG, -16.0, [(-25.0, -15.0)], **snap)
    room(b, "the burial chamber", 8.0, UG, -30.0, [(-8.0, -30.0), (0.0, -34.4)], **snap)
    room(b, "the treasury", 18.0, UG, -31.0, [(15.0, -34.0)], **snap)
    room(b, "the robbers' tunnel", 28.0, UG, -31.4, [], **snap)
    room(b, "the storeroom", 46.0, HF, -24.0, [(34.0, -37.0), (40.0, -24.0)], **snap)
    room(b, "the office", 52.0, HF, -28.0, [(53.0, -24.0)], **snap)
    room(b, "the veranda", 40.0, BASE, -16.4, [(52.0, -16.4)], **snap)
    room(b, "the dig house roof", 44.0, HR, -26.0, [(34.0, -36.0)], **snap)
    # ---- every staircase, both ends
    stair(b, (0.0, UG, STEPS[3] - 1.8), (0.0, BASE, STEPS[2] + 1.6))
    rz = (ROBBERS[0] + ROBBERS[1]) / 2.0 + 0.2
    stair(b, (ROBBERS[2] - 1.8, UG, rz), (ROBBERS[3] + 1.6, HF, rz))
    sx = (ROOFSTAIR[0] + ROOFSTAIR[1]) / 2.0 - 0.2
    stair(b, (sx, BASE, ROOFSTAIR[2] + 1.8), (sx, HR, ROOFSTAIR[3] - 2.0))
    # ---- the spectators' shots
    b.camera(-50.0, 40.0, 70.0, 0.0, 0.0, 0.0)
    b.camera(10.0, UG + 5.0, -12.0, -8.0, UG + 2.0, -20.0)
    b.camera(60.0, 30.0, 10.0, 20.0, 0.0, -30.0)
    b.extra.update({
        "accent": "#e8b83a", "twist": "storm", "twist_every": [38.0, 52.0], "twist_for": 12.0, "twist_warn": 5.0,
        "round_seconds": 190.0,
        "twist_text": {"warn": "THE CURSE STIRS", "warnSub": "The lamps are guttering...", "on": "THE PHARAOH'S CURSE",
                       "onSub": "Death comes on swift wings -- in the dark nobody can see who is who",
                       "off": "The lamps come back"},
    })


def build(b: ArenaArea) -> None:
    rng = random.Random(1922)
    ground(b, GROUND, soil="#a88050", material="", holes=HOLES)
    perimeter(b, 40.0, ROCK, rng=rng, ragged=14.0)
    walls = _walls()
    walls.build(b)
    _terrain(b)
    _slabs(b)
    _stairs(b)
    _rails(b)
    _rooms(b, walls)
    wicks = _furnish(b)
    _dressing(b, rng)
    _treasures(b, rng)
    _camp(b, rng)
    _valley(b, rng)
    _rigs(b, wicks)
    _meta(b)
    backdrop(b, "mesas", -10.0, rng, colours=["#c89060", "#b8804e", "#d8a070"], depth=220.0)
