"""Hacienda de las Calaveras -- an old hacienda in the agave country of
Jalisco on the Day of the Dead, 1895.

Layout (north is -z)::

    z -78 .. -46  the CHAPEL (its bell gable over the door, the altar and
                  its gilt retablo) and the CEMETERY beside it, a candle on
                  every grave and the family's MAUSOLEUM in the corner
    z -48 .. -32  the atrium: the marigold path the dead follow home
    z -32 ..  32  the HOUSE round its PATIO: the arcade round the fountain
                  on the ground floor (2), the gallery over it (13), the
                  roof terrace -- the azotea -- round the patio's sky (24).
                  Ground floor: the sala and the room of the ofrenda (N),
                  the kitchen and the pantry (E), the zaguan -- the gateway
                  -- the hacendado's study and the company store (S), the
                  tack room and the dining room (W).  Upstairs the bedrooms,
                  the nursery, the library, the sewing room.  Behind a
                  painted saint in the study, a stair down to the old
                  escape tunnel, out under the fields to the arroyo.
    x  44 ..  76  the TABERNA: the distillery and its copper stills, the
                  tahona's pit (the great stone wheel, the mule), the ovens
    x -76 .. -46  the STABLES (the hayloft over them) and the corral
                  agave fields all round, the road south over the dry
                  arroyo by its stone bridge, the fireworks' castillo

The twist is the masquerade, the hacienda's way: the mariachis strike up
and everybody puts on a calavera -- the same painted skull on every face,
and no names.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from ..kit import ArenaArea, backdrop, carve, flight, ground, letters, perimeter, slab
from ..prop_panic import furniture as fx
from ..prop_panic.catalogue import stamp
from ..prop_panic.furniture import TABLE_TOP
from ..prop_panic.rooms import covering, tiled
from .common import (Walls, ceiling, chandelier, flight_rail, hang, paint_room, rail, rail_gaps, rig, room, stair,
                     wall_pic)

HALF = (80.0, 80.0)
SKY = {"top": "#101432", "horizon": "#d8604a", "sun": [0.75, 0.04, -0.3], "clouds": 0.35, "tint": "#ffc0a0"}
AMBIENT = "#6a4a62"
GROUND = "#a8804a"
FOG = 560.0

# ------------------------------------------------------------------ palette
ADOBE = "#e8c8a0"          # whitewashed adobe, the evening on it
ADOBE_DARK = "#c8a07a"
OCHRE = "#d8883a"
TERRACOTTA = "#b8583a"
BLUE = "#2a5aa8"           # the doors and shutters, Mexican blue
PINK = "#e85a8a"
MARIGOLD = "#ff9a1a"
WOOD = "#6a4428"
WOOD_DARK = "#4a2e1a"
STONE = "#a89880"
STONE_DARK = "#8a7a64"
TILE = "#c86a4a"
AGAVE = "#6a9a8a"
EARTH = "#a8804a"
SOIL = "#7a5a3a"
GOLD = "#d8a838"
IRON = "#2a2a30"
STRAW = "#d8b868"
CLOTH = "#f2ece0"

# ----------------------------------------------------------------- levels
T, P = 1.0, 0.6
H = P / 2.0
BASE, GF, F1, ROOF = 0.0, 2.0, 13.0, 24.0
C0, C1 = F1 - 0.6, ROOF - 0.6
PARAPET = ROOF + 3.0
DOOR = 7.6
UG = -6.0                  # the escape tunnel's floor, the arroyo's bed
PIT = -3.0                 # the tahona's pit
HX = 32.0                  # the house: x and z from -HX to HX
RX = 21.0                  # the rooms' inner wall (the arcade inside it)
PX = 14.0                  # the patio's edge (the arcade's columns)
GATE = (-3.0, 3.0)         # the zaguan through the south wing
# the stairs: lane x0, x1; the foot's z, the top's z
MAIN = (15.0, 20.7, 7.0, -5.0)          # the patio's stair up the east arcade
BACK = (24.7, 30.7, 4.7, 16.7)          # the servants' stair in the pantry
ROOFST = (-30.7, -24.7, -6.0, -18.0)    # up from the library to the azotea
HIDDEN = (-25.6, -16.6, 25.0, 31.0)     # the study's secret stair: foot x, top x, lane z0, z1
WELL_MAIN = (MAIN[0], MAIN[1], MAIN[3], MAIN[2] + 4.0)
WELL_BACK = (BACK[0], BACK[1], BACK[2] - 4.0, BACK[3])
WELL_ROOF = (ROOFST[0], ROOFST[1], ROOFST[3], ROOFST[2] + 4.0)
WELL_HID = (-HX + T, HIDDEN[1], HIDDEN[2], HIDDEN[3])
SECRET_X = -16.3           # the study's false wall, the painted saint in it
TUNNEL = (-31.6, -24.4, HIDDEN[2], 56.0)
COLS = [(x, z) for x in (-PX, PX) for z in (-PX, -7.0, 0.0, 7.0, PX)] + \
       [(x, z) for z in (-PX, PX) for x in (-7.0, 0.0, 7.0)]
# ---- outside
CHAPEL = (-10.0, 10.0, -78.0, -52.0)
CH_TOP = 18.0
SANCT = -70.0              # the sanctuary's step
CEM = (16.0, 60.0, -78.0, -46.0)
MAUS = (44.0, 58.0, -77.0, -64.0)
PLOTS = [(x, -74.4) for x in (20.0, 25.0, 30.0)] + [(x, -63.6) for x in (24.0, 29.0)] + \
        [(x, -51.0) for x in (24.0, 29.0, 45.0, 50.0, 55.0)]
DIST = (44.0, 76.0, -44.0, -14.0)       # the distillery
SHED = (46.0, 74.0, -8.0, 20.0)         # the tahona's shed
PITR = (52.0, 68.0, -2.0, 14.0)
TAHONA = (60.0, 6.0)
OVENS = ((50.0, 28.0), (64.0, 28.0))
STABLE = (-76.0, -46.0, -40.0, -14.0)
AISLE = (-30.6, -23.4)
LOFT, LOFT_X = 10.0, -63.0
CORRAL = (-78.0, -44.0, -8.0, 30.0)
ARROYO = (56.0, 70.0)
ROAD = (-6.0, 6.0)
CASTILLO = (-18.0, 44.0)
CARRIAGE = (17.0, 45.0)
NORTH_FLIGHTS = ((-50.0, -44.0), (36.0, 42.0))
SOUTH_FLIGHTS = ((-40.0, -34.0), (44.0, 50.0))


def _door(a: float, c: float, y: float = GF, h: float = DOOR) -> Tuple[float, float, float, float, str]:
    return (a, c, y, y + h, "door")


def _win(a: float, c: float, y0: float, y1: float) -> Tuple[float, float, float, float, str]:
    return (a, c, y0, y1, "win")


# ================================================================ the walls
def _walls() -> Walls:
    w = Walls(BLUE, BLUE)
    w.proud = 0.08
    w.trim_from_door = True
    dg, win = _door, _win
    top = PARAPET
    # ---- the outer walls: the zaguan's gate on the south (its stone frame
    # is the house's own), small windows, a door out to each yard
    south = [(GATE[0], GATE[1], GF, GF + DOOR + 1.4, "open")]
    south += [win(x, x + 3.0, GF + 3.0, GF + 7.0) for x in (-13.0, 12.0, 22.0)]
    south += [win(x, x + 3.0, F1 + 3.0, F1 + 7.0) for x in (-26.0, -16.0, 13.0, 23.0)]
    w.add("x", HX - T / 2.0, -HX, HX, GF, top, ADOBE, south, t=T, out=1)
    north = [dg(-3.0, 3.0), win(-28.0, -25.0, GF + 3.0, GF + 7.0)]
    north += [win(x, x + 3.0, F1 + 3.0, F1 + 7.0) for x in (-26.0, -16.0, 12.0, 22.0)]
    w.add("x", -HX + T / 2.0, -HX, HX, GF, top, ADOBE, north, t=T, out=-1)
    east = [dg(-12.0, -6.6)] + [win(-18.0, -15.0, GF + 3.0, GF + 7.0)]
    east += [win(z, z + 3.0, F1 + 3.0, F1 + 7.0) for z in (-18.0, -5.0, 8.0, 26.0)]
    w.add("z", HX - T / 2.0, -HX + T, HX - T, GF, top, ADOBE, east, t=T, out=1)
    west = [dg(-12.0, -6.6)] + [win(z, z + 3.0, GF + 3.0, GF + 7.0) for z in (6.0, 15.0)]
    west += [win(z, z + 3.0, F1 + 3.0, F1 + 7.0) for z in (-26.0, 6.0, 15.0, 26.0)]
    w.add("z", -HX + T / 2.0, -HX + T, HX - T, GF, top, ADOBE, west, t=T, out=-1)
    # ---- the ring of rooms round the arcade, both floors
    for y0, y1 in ((GF, C0), (F1, C1)):
        gf = y0 == GF
        n = [dg(-12.0, -6.6, y0), dg(8.0, 13.4, y0)]
        s_ = [dg(8.0, 13.4, y0)]
        s_ += [dg(-10.0, -4.6, y0), (GATE[0], GATE[1], y0, y0 + DOOR + 1.0, "open")] if gf else [dg(-13.4, -8.0, y0)]
        e = [dg(-12.0, -6.6, y0)] + ([] if gf else [dg(14.6, 20.0, y0)])
        wst = [dg(-12.0, -6.6, y0), dg(6.6, 12.0, y0)] if gf else [dg(-6.4, -1.0, y0), dg(6.6, 12.0, y0)]
        w.add("x", -RX, -RX - H, RX + H, y0, y1, ADOBE, n)
        w.add("x", RX, -RX - H, RX + H, y0, y1, ADOBE, s_)
        w.add("z", RX, -RX + H, RX - H, y0, y1, ADOBE, e)
        w.add("z", -RX, -RX + H, RX - H, y0, y1, ADOBE, wst)
        # the corners: the north and south wings run full width; walls close
        # the east and west wings off them (a door through some)
        doors = {(-1, -1): gf, (1, -1): not gf, (-1, 1): not gf, (1, 1): not gf}
        for sx, (x0, x1) in ((-1, (-HX + T, -RX - H)), (1, (RX + H, HX - T))):
            for sz in (-1, 1):
                mid = (x0 + x1) / 2.0
                w.add("x", sz * RX, x0, x1, y0, y1, ADOBE, [dg(mid - 2.7, mid + 2.7, y0)] if doors[(sx, sz)] else [])
        # inside the wings
        w.add("z", 4.0, -HX + T, -RX - H, y0, y1, ADOBE, [dg(-28.0, -22.6, y0)])
        if gf:
            w.add("z", GATE[0] - H, RX + H, HX - T, y0, y1, ADOBE)
            w.add("z", GATE[1] + H, RX + H, HX - T, y0, y1, ADOBE, [dg(23.6, 29.0, y0)])
            w.add("z", SECRET_X, RX + H, HX - T, y0, y1, ADOBE, [(HIDDEN[2], HIDDEN[3] - 0.6, y0, y0 + DOOR, "open")])
        else:
            w.add("z", 0.0, RX + H, HX - T, y0, y1, ADOBE, [dg(23.6, 29.0, y0)])
        w.add("x", 0.0, RX + H, HX - T, y0, y1, ADOBE, [dg(23.0, 28.4, y0)] if gf else [])
        w.add("x", 0.0, -HX + T, -RX - H, y0, y1, ADOBE, [dg(-28.0, -22.6, y0)])
    # ---- the chapel: its facade (the bell gable on top), the side door to
    # the cemetery, high windows
    cx0, cx1, cz0, cz1 = CHAPEL
    w.add("x", cz1 - T / 2.0, cx0, cx1, GF, 24.0, ADOBE,
          [(-3.0, 3.0, GF, GF + 10.0, "open"), win(-1.5, 1.5, 14.6, 17.6)], t=T, out=1)
    w.add("x", cz1 - T / 2.0, -8.0, 8.0, 24.0, 34.0, ADOBE,
          [(-6.4, -2.4, 25.0, 30.0, "open"), (2.4, 6.4, 25.0, 30.0, "open"), (-1.6, 1.6, 30.8, 33.2, "open")],
          t=T)
    w.add("x", cz0 + T / 2.0, cx0, cx1, GF, CH_TOP, ADOBE, [], t=T, out=-1)
    w.add("z", cx0 + T / 2.0, cz0 + T, cz1 - T, GF, CH_TOP, ADOBE,
          [win(z, z + 3.0, 9.0, 14.0) for z in (-74.0, -67.0, -60.0)], t=T, out=-1)
    w.add("z", cx1 - T / 2.0, cz0 + T, cz1 - T, GF, CH_TOP, ADOBE,
          [win(-74.0, -71.0, 9.0, 14.0), win(-67.0, -64.0, 9.0, 14.0), dg(-58.6, -53.2)], t=T, out=1)
    # ---- the mausoleum
    mx0, mx1, mz0, mz1 = MAUS
    w.add("x", mz1 - T / 2.0, mx0, mx1, BASE, 10.0, STONE, [(48.3, 53.7, 0.6, 0.6 + DOOR, "door")], t=T, out=1)
    w.add("x", mz0 + T / 2.0, mx0, mx1, BASE, 10.0, STONE, [], t=T, out=-1)
    for x in (mx0 + T / 2.0, mx1 - T / 2.0):
        w.add("z", x, mz0 + T, mz1 - T, BASE, 10.0, STONE, [], t=T)
    # ---- the distillery
    dx0, dx1, dz0, dz1 = DIST
    w.add("z", dx0 + T / 2.0, dz0 + T, dz1 - T, BASE, 14.0, ADOBE_DARK,
          [(-24.0, -18.6, 0.0, DOOR, "door"), win(-38.0, -34.0, 6.0, 10.0), win(-32.0, -28.0, 6.0, 10.0)], t=T,
          out=-1)
    w.add("z", dx1 - T / 2.0, dz0 + T, dz1 - T, BASE, 14.0, ADOBE_DARK,
          [win(z, z + 4.0, 6.0, 10.0) for z in (-38.0, -30.0, -22.0)], t=T, out=1)
    w.add("x", dz1 - T / 2.0, dx0, dx1, BASE, 14.0, ADOBE_DARK,
          [(56.0, 61.4, 0.0, DOOR, "door"), win(48.0, 52.0, 6.0, 10.0), win(66.0, 70.0, 6.0, 10.0)], t=T, out=1)
    w.add("x", dz0 + T / 2.0, dx0, dx1, BASE, 14.0, ADOBE_DARK,
          [win(x, x + 4.0, 8.0, 12.0) for x in (48.0, 58.0, 68.0)], t=T, out=-1)
    # ---- the stables
    sx0, sx1, sz0, sz1 = STABLE
    w.add("z", sx1 - T / 2.0, sz0 + T, sz1 - T, BASE, 16.0, "#b88a5a",
          [(AISLE[0] + 0.9, AISLE[1] - 0.9, 0.0, 9.0, "door")], t=T, out=1)
    w.add("z", sx0 + T / 2.0, sz0 + T, sz1 - T, BASE, 16.0, "#b88a5a",
          [win(-30.0, -24.0, LOFT + 1.4, LOFT + 4.6)], t=T, out=-1)
    w.add("x", sz0 + T / 2.0, sx0, sx1, BASE, 16.0, "#b88a5a",
          [win(x, x + 3.0, 4.0, 7.0) for x in (-70.0, -60.0, -52.0)], t=T, out=-1)
    w.add("x", sz1 - T / 2.0, sx0, sx1, BASE, 16.0, "#b88a5a",
          [win(x, x + 3.0, 4.0, 7.0) for x in (-70.0, -60.0, -52.0)], t=T, out=1)
    return w


# ================================================================ the ground
HOLES = [(-31.6, HIDDEN[1], HIDDEN[2], 31.6), (TUNNEL[0], TUNNEL[1], 31.6, TUNNEL[3]),
         (-80.0, 80.0, ARROYO[0], ARROYO[1]), PITR]


def _terrain(b: ArenaArea) -> None:
    """The house's plinth, the chapel's, the tunnel dug under the fields to
    the arroyo, the arroyo's bed, the tahona's pit, the road, the bridge."""
    # the house on its plinth (the secret stair's well in it)
    for piece in carve((-HX, HX, -HX, HX), [WELL_HID]):
        slab(b, piece, GF, GF, STONE)
    # the chapel's, a porch before its door
    cx0, cx1, cz0, cz1 = CHAPEL
    slab(b, (cx0, cx1, cz0, cz1 + 4.0), GF, GF, STONE)
    # the tunnel and the stairwell: floor, the bank of earth over the tunnel
    slab(b, (-31.6, HIDDEN[1], HIDDEN[2], 31.6), UG, 1.0, STONE_DARK)
    slab(b, (TUNNEL[0], TUNNEL[1], 31.6, TUNNEL[3]), UG, 1.0, STONE_DARK)
    slab(b, (TUNNEL[0] - 1.0, TUNNEL[1] + 1.0, HX, TUNNEL[3]), 0.6, 0.6, "#8a7a4a")
    # the arroyo's bed of sand and stones, the pit's floor
    slab(b, (-80.0, 80.0, ARROYO[0], ARROYO[1]), UG, 1.0, "#c8a878")
    tiled(b, (-80.0, 80.0, ARROYO[0], ARROYO[1]), UG, "#c8a878", "hac_gravel", 16.0)
    slab(b, PITR, PIT, 1.0, STONE_DARK)
    # the pit's stone walls, a low rim, the gap for its steps
    x0, x1, z0, z1 = PITR
    for box in ((x0, x1, z0, z0 + P), (x0, x1, z1 - P, z1), (x1 - P, x1, z0 + P, z1 - P),
                (x0, x0 + P, z0 + P, 3.0), (x0, x0 + P, 9.0, z1 - P)):
        b.box([(box[0] + box[1]) / 2.0, (PIT + 1.2) / 2.0, (box[2] + box[3]) / 2.0],
              [box[1] - box[0], 1.2 - PIT, box[3] - box[2]], STONE)
    slab(b, (x0, x0 + P, 3.0, 9.0), 0.0, -PIT, STONE)
    covering(b, (x0 + P, x1 - P, z0 + P, z1 - P), PIT, "#a8885a")
    # the road to the gate and on over the bridge; the bridge on the banks
    tiled(b, (ROAD[0], ROAD[1], HX + 2.4, ARROYO[0] - 2.0), BASE, "#9a8a70", "hac_cobbles", 10.0)
    tiled(b, (ROAD[0], ROAD[1], ARROYO[1] + 2.0, HALF[1]), BASE, "#9a8a70", "hac_cobbles", 10.0)
    slab(b, (ROAD[0] - 0.6, ROAD[1] + 0.6, ARROYO[0] - 2.0, ARROYO[1] + 2.0), 0.6, 0.6, STONE)
    tiled(b, (ROAD[0], ROAD[1], ARROYO[0] - 2.0, ARROYO[1] + 2.0), 0.6, "#9a8a70", "hac_cobbles", 8.0)
    for x in (ROAD[0] - 0.3, ROAD[1] + 0.3):
        rail(b, "z", x, ARROYO[0] - 2.0, ARROYO[1] + 2.0, 0.6, STONE, height=2.4, cap=STONE_DARK)
    # the atrium's flags
    tiled(b, (-20.0, 20.0, cz1 + 4.0, -HX), BASE, "#b8a890", "hac_flags", 10.0)


# ================================================================ the floors
def _slabs(b: ArenaArea) -> None:
    inner = (-HX + T, HX - T, -HX + T, HX - T)
    patio = (-PX, PX, -PX, PX)
    for piece in carve(inner, [patio, WELL_MAIN, WELL_BACK]):
        slab(b, piece, F1, 0.6, WOOD)
    for piece in carve(inner, [patio, WELL_ROOF]):
        slab(b, piece, ROOF, 0.6, "#c8a07a")
    # the parapet's coping, merlons over the gate
    for (x0, x1, z0, z1) in ((-HX, HX, HX - T, HX), (-HX, HX, -HX, -HX + T), (HX - T, HX, -HX + T, HX - T),
                             (-HX, -HX + T, -HX + T, HX - T)):
        b.box([(x0 + x1) / 2.0, PARAPET + 0.2, (z0 + z1) / 2.0], [x1 - x0, 0.4, z1 - z0], ADOBE_DARK)
    for x in (-6.0, -2.0, 2.0, 6.0):
        b.box([x, PARAPET + 1.4, HX - T / 2.0], [2.0, 2.0, T], ADOBE)
    # the chapel's roof, the gable's cornice and its cross
    cx0, cx1, cz0, cz1 = CHAPEL
    slab(b, (cx0 - 0.4, cx1 + 0.4, cz0 - 0.4, cz1 - T), CH_TOP + 0.6, 0.6, TERRACOTTA)
    b.box([0.0, 34.3, cz1 - T / 2.0], [17.0, 0.6, 1.4], ADOBE_DARK)
    for x in (-9.25, 9.25):
        b.box([x, 24.2, cz1 - T / 2.0], [2.5, 0.4, 1.4], ADOBE_DARK)
    for x in (-9.0, 9.0):
        b.box([x, 25.4, cz1 - T / 2.0], [1.6, 2.0, 1.6], ADOBE_DARK)
        b.sphere([x, 27.0, cz1 - T / 2.0], [1.4, 1.4, 1.4], ADOBE_DARK)
    b.box([0.0, 36.6, cz1 - T / 2.0], [0.5, 4.0, 0.5], IRON, material="metal")
    b.box([0.0, 37.4, cz1 - T / 2.0], [2.2, 0.5, 0.5], IRON, material="metal")
    # the sanctuary's step
    slab(b, (cx0 + T, cx1 - T, cz0 + T, SANCT), GF + 1.0, 1.0, "#b8a888")
    # the mausoleum's floor, roof and dome, its cross
    mx0, mx1, mz0, mz1 = MAUS
    slab(b, (mx0 + T, mx1 - T, mz0 + T, mz1 - T), 0.6, 0.6, STONE_DARK)
    slab(b, (mx0 - 0.4, mx1 + 0.4, mz0 - 0.4, mz1 + 0.4), 10.6, 0.6, STONE)
    b.cyl([(mx0 + mx1) / 2.0, 11.6, (mz0 + mz1) / 2.0], [8.0, 2.0, 8.0], "#c8b8a0")
    b.sphere([(mx0 + mx1) / 2.0, 12.6, (mz0 + mz1) / 2.0], [8.0, 5.0, 8.0], "#c8b8a0", collide=False)
    b.box([(mx0 + mx1) / 2.0, 16.4, (mz0 + mz1) / 2.0], [0.4, 2.8, 0.4], IRON, material="metal")
    b.box([(mx0 + mx1) / 2.0, 17.0, (mz0 + mz1) / 2.0], [1.6, 0.4, 0.4], IRON, material="metal")
    # the distillery's roof, its chimney; the stables' roof in tiers
    dx0, dx1, dz0, dz1 = DIST
    slab(b, (dx0 - 0.6, dx1 + 0.6, dz0 - 0.6, dz1 + 0.6), 14.6, 0.6, TERRACOTTA)
    b.box([70.0, 18.6, -40.0], [3.0, 8.0, 3.0], "#8a5a3a")
    sx0, sx1, sz0, sz1 = STABLE
    for k, inset in enumerate((0.0, 3.0, 6.0, 9.0)):
        slab(b, (sx0 - 0.6, sx1 + 0.6, sz0 - 0.6 + inset, sz1 + 0.6 - inset), 16.6 + k * 1.2, 1.2 if k else 0.6,
             TERRACOTTA if k % 2 == 0 else "#a84a32")
    # the hayloft
    slab(b, (sx0 + T, LOFT_X, sz0 + T, sz1 - T), LOFT, 0.6, WOOD)


# ================================================================ the stairs
def _stairs(b: ArenaArea) -> None:
    flight(b, "z", MAIN[2], MAIN[3], MAIN[0], MAIN[1], GF, F1, WOOD, fill=GF)
    flight_rail(b, "z", MAIN[0] + 0.2, MAIN[2], MAIN[3], GF, F1, IRON, cap=IRON)
    flight(b, "z", BACK[2], BACK[3], BACK[0], BACK[1], GF, F1, WOOD, fill=GF)
    flight_rail(b, "z", BACK[0] + 0.2, BACK[2], BACK[3], GF, F1, WOOD, cap=WOOD)
    flight(b, "z", ROOFST[2], ROOFST[3], ROOFST[0], ROOFST[1], F1, ROOF, WOOD, fill=F1)
    flight_rail(b, "z", ROOFST[1] - 0.2, ROOFST[2], ROOFST[3], F1, ROOF, WOOD, cap=WOOD)
    flight(b, "x", HIDDEN[0], HIDDEN[1], HIDDEN[2], HIDDEN[3], UG, GF, STONE_DARK, fill=UG)
    # the doors' steps up onto the plinths
    flight(b, "z", HX + 2.4, HX, GATE[0] - 1.2, GATE[1] + 1.2, BASE, GF, STONE, fill=BASE, rise=1.0)
    flight(b, "z", -HX - 2.4, -HX, -4.2, 4.2, BASE, GF, STONE, fill=BASE, rise=1.0)
    for sgn in (-1.0, 1.0):
        flight(b, "x", sgn * (HX + 2.4), sgn * HX, -12.6, -6.0, BASE, GF, STONE, fill=BASE, rise=1.0)
    cx0, cx1, cz0, cz1 = CHAPEL
    flight(b, "z", cz1 + 6.4, cz1 + 4.0, -6.0, 6.0, BASE, GF, STONE, fill=BASE, rise=1.0)
    flight(b, "x", cx1 + 2.4, cx1, -58.6, -53.2, BASE, GF, STONE, fill=BASE, rise=1.0)
    # the hayloft's stair up the stables' aisle
    flight(b, "x", -51.0, LOFT_X, AISLE[0], AISLE[1], BASE, LOFT, WOOD, fill=BASE)
    for z in (AISLE[0] + 0.2, AISLE[1] - 0.2):
        flight_rail(b, "x", z, -51.0, LOFT_X, BASE, LOFT, WOOD_DARK, cap=WOOD_DARK)
    # down into the arroyo, and up the far bank
    for x0, x1 in NORTH_FLIGHTS:
        flight(b, "z", ARROYO[0] + 6.0, ARROYO[0], x0, x1, UG, BASE, STONE, fill=UG)
    for x0, x1 in SOUTH_FLIGHTS:
        flight(b, "z", ARROYO[1] - 6.0, ARROYO[1], x0, x1, UG, BASE, STONE, fill=UG)
    # down into the tahona's pit
    flight(b, "x", PITR[0] + P + 3.0, PITR[0] + P, 3.0, 9.0, PIT, BASE, STONE, fill=PIT, rise=1.5)


# ======================================================= the rails, the posts
def _rails(b: ArenaArea) -> None:
    """The gallery's rail round the patio and the azotea's parapet round its
    sky; the wells; the columns of the arcade and the gallery's posts."""
    for y, colour, screen in ((F1, WOOD, 2.0), (ROOF, ADOBE, 0.0)):
        cap = WOOD_DARK if y == F1 else ADOBE_DARK
        for at in (-PX - 0.3, PX + 0.3):
            rail(b, "x", at, -PX - 0.6, PX + 0.6, y, colour, cap=cap, screen=screen)
            rail(b, "z", at, -PX, PX, y, colour, cap=cap, screen=screen)
    rail(b, "x", WELL_MAIN[3] + 0.3, PX + 0.6, MAIN[1], F1, WOOD, cap=WOOD_DARK, screen=2.0)
    rail(b, "z", BACK[0] - 0.3, H, BACK[3], F1, WOOD, cap=WOOD_DARK, screen=2.0)
    rail(b, "z", ROOFST[1] + 0.3, WELL_ROOF[2], WELL_ROOF[3] + 0.6, ROOF, ADOBE, cap=ADOBE_DARK)
    rail(b, "x", WELL_ROOF[3] + 0.3, -HX + T, ROOFST[1], ROOF, ADOBE, cap=ADOBE_DARK)
    rail(b, "x", HIDDEN[2] - 0.3, -HX + T, HIDDEN[1], GF, WOOD, cap=WOOD_DARK, screen=2.0)
    # the hayloft's edge
    rail_gaps(b, "z", LOFT_X - 0.3, STABLE[2] + T, STABLE[3] - T, LOFT, WOOD, [AISLE], cap=WOOD_DARK)
    # the arcade's stone columns, the gallery's posts and their corbels
    for x, z in COLS:
        b.cyl([x, GF + 0.4, z], [1.4, 0.8, 1.4], STONE)
        b.cyl([x, (GF + 0.8 + C0 - 0.6) / 2.0, z], [1.2, C0 - 0.6 - GF - 0.8, 1.2], ADOBE)
        b.box([x, C0 - 0.3, z], [1.9, 0.6, 1.9], STONE)
        b.box([x, (F1 + C1) / 2.0, z], [0.8, C1 - F1, 0.8], WOOD)
        along_x = abs(z) == PX and abs(x) != PX
        b.box([x, C1 - 0.4, z], [2.8 if along_x else 0.9, 0.8, 0.9 if along_x else 2.8], WOOD_DARK)
    # the beams along the patio's edge under the roof
    for at in (-PX, PX):
        b.box([0.0, C1 - 1.1, at], [2 * PX + 0.8, 0.6, 0.6], WOOD_DARK, collide=False)
        b.box([at, C1 - 1.1, 0.0], [0.6, 0.6, 2 * PX - 0.6], WOOD_DARK, collide=False)


# ================================================================== the rooms
ROOMS = [
    # name, inner, floor y, ceiling y, walls, floor, floor decal, ceiling, floor skip, ceiling skip
    ("the sala", (-HX + T, 4.0 - H, -HX + T, -RX - H), GF, C0, "#f2e2c8", TILE, "hac_tiles", "#e8dcc8", [], []),
    ("the ofrenda", (4.0 + H, HX - T, -HX + T, -RX - H), GF, C0, "#f2c8b0", TILE, "hac_tiles", "#e8dcc8", [], []),
    ("the kitchen", (RX + H, HX - T, -RX + H, -H), GF, C0, "#f2f0e2", "#a8583a", "hac_talavera", "#d8ccb8", [],
     []),
    ("the pantry", (RX + H, HX - T, H, RX - H), GF, C0, "#e8dcc0", "#a8583a", "tiles", "#d8ccb8", [], [WELL_BACK]),
    ("the study", (SECRET_X + H, GATE[0] - P, RX + H, HX - T), GF, C0, "#c8d8c0", WOOD, "planks", "#e8dcc8", [], []),
    ("the secret stair", (-HX + T, SECRET_X - H, RX + H, HX - T), GF, C0, "#c8b8a0", STONE_DARK, "", "#b8a890",
     [WELL_HID], []),
    ("the zaguan", (GATE[0], GATE[1], RX + H, HX - T), GF, C0, "#f2e2c8", STONE, "hac_flags", "#e8dcc8", [], []),
    ("the company store", (GATE[1] + P, HX - T, RX + H, HX - T), GF, C0, "#e8d8b0", STONE, "tiles", "#e8dcc8", [],
     []),
    ("the tack room", (-HX + T, -RX - H, -RX + H, -H), GF, C0, "#d8c0a0", WOOD, "planks", "#d8ccb8", [], []),
    ("the dining room", (-HX + T, -RX - H, H, RX - H), GF, C0, "#a8c8e8", TILE, "hac_tiles", "#e8dcc8", [], []),
    ("the master bedroom", (-HX + T, 4.0 - H, -HX + T, -RX - H), F1, C1, "#c8a8d8", WOOD, "planks", "#e8dcc8", [],
     []),
    ("the guest room", (4.0 + H, HX - T, -HX + T, -RX - H), F1, C1, "#a8d8c8", WOOD, "planks", "#e8dcc8", [], []),
    ("the nursery", (RX + H, HX - T, -RX + H, -H), F1, C1, "#f2d0dc", WOOD, "planks", "#f2e8e0", [], []),
    ("the servants' landing", (RX + H, HX - T, H, RX - H), F1, C1, "#e8e0d0", WOOD, "planks", "#e8dcc8",
     [WELL_BACK], []),
    ("the blue bedroom", (-HX + T, -H, RX + H, HX - T), F1, C1, "#a8c0e8", WOOD, "planks", "#e8dcc8", [], []),
    ("the yellow bedroom", (H, HX - T, RX + H, HX - T), F1, C1, "#f2e0a0", WOOD, "planks", "#e8dcc8", [], []),
    ("the library", (-HX + T, -RX - H, -RX + H, -H), F1, C1, "#8aa88a", WOOD, "planks", "#e8dcc8", [], [WELL_ROOF]),
    ("the sewing room", (-HX + T, -RX - H, H, RX - H), F1, C1, "#e8c8c8", WOOD, "planks", "#e8dcc8", [], []),
    ("the chapel", (CHAPEL[0] + T, CHAPEL[1] - T, CHAPEL[2] + T, CHAPEL[3] - T), GF, CH_TOP, "#f2e8d8", "#c8b8a0",
     "hac_flags", "#e8dcc8", [(CHAPEL[0] + T, CHAPEL[1] - T, CHAPEL[2] + T, SANCT)], []),
    ("the mausoleum", (MAUS[0] + T, MAUS[1] - T, MAUS[2] + T, MAUS[3] - T), 0.6, 10.0, "#d8ccb8", STONE_DARK,
     "hac_flags", "#c8bca8", [], []),
    ("the distillery", (DIST[0] + T, DIST[1] - T, DIST[2] + T, DIST[3] - T), BASE, 14.0, "#e0c8a8", "#8a7a64",
     "tiles", "#8a6a4a", [], []),
    ("the stables", (STABLE[0] + T, STABLE[1] - T, STABLE[2] + T, STABLE[3] - T), BASE, 16.0, "#c8a070", STRAW,
     "hac_straw", "", [], []),
]


def _rooms(b: ArenaArea, w: Walls) -> None:
    for name, inner, y0, y1, colour, floor, decal, ceil, skip, cskip in ROOMS:
        paint_room(b, w, inner, y0, y1, colour, floor=floor, decal=decal, ceil=ceil,
                   ceil_decal="hac_beams" if ceil and y1 in (C0, C1) else "", floor_skip=skip, ceil_skip=cskip)
    # the sanctuary's floor
    tiled(b, (CHAPEL[0] + T, CHAPEL[1] - T, CHAPEL[2] + T, SANCT), GF + 1.0, "#d8c8a8", "hac_tiles", 9.0)
    # the hayloft's boards
    tiled(b, (STABLE[0] + T, LOFT_X, STABLE[2] + T, STABLE[3] - T), LOFT, STRAW, "hac_straw", 12.0)
    # the arcade and the gallery over it, the patio's flags, the azotea
    ring = (-RX + H, RX - H, -RX + H, RX - H)
    patio = (-PX, PX, -PX, PX)
    for piece in carve(ring, [patio]):
        tiled(b, piece, GF, TILE, "hac_tiles", 8.0)
    for piece in carve(ring, [patio, WELL_MAIN]):
        tiled(b, piece, F1, WOOD, "planks", 8.0)
        ceiling(b, piece, C0, "#e8dcc8", "hac_beams")
    for piece in carve(ring, [patio]):
        ceiling(b, piece, C1, "#e8dcc8", "hac_beams")
    tiled(b, patio, GF, "#b8a890", "hac_flags", 7.0)
    for piece in carve((-HX + T, HX - T, -HX + T, HX - T), [patio, WELL_ROOF]):
        tiled(b, piece, ROOF, "#c8885a", "hac_tiles", 10.0)


# ================================================================ furniture
def _chair(b: ArenaArea, x: float, z: float, y: float, face: float, colour: str = "#8a5a2a") -> None:
    """An equipal: a barrel-seated chair of pigskin and cedar, the sitter
    facing ``face`` (its back behind them)."""
    b.cyl([x, y + 1.0, z], [1.7, 2.0, 1.7], colour)
    dx, dz = -math.sin(face) * 0.7, -math.cos(face) * 0.7
    b.box([x + dx, y + 3.0, z + dz], [1.6 if abs(dz) > 0.1 else 0.3, 2.0, 0.3 if abs(dz) > 0.1 else 1.6], colour)


def _pot(b: ArenaArea, x: float, z: float, y: float, bloom: str = PINK, s: float = 1.0) -> None:
    """A big clay pot, bougainvillea spilling over it."""
    b.cyl([x, y + 1.1 * s, z], [2.6 * s, 2.2 * s, 2.6 * s], TERRACOTTA)
    b.cyl([x, y + 2.9 * s, z], [0.35 * s, 1.4 * s, 0.35 * s], "#5a3a24")
    b.sphere([x, y + 4.6 * s, z], [3.6 * s, 2.8 * s, 3.6 * s], "#3a6a2a", collide=False)
    for k in range(5):
        a = k * 1.26
        b.sphere([x + math.cos(a) * 1.2 * s, y + 4.8 * s + math.sin(a * 2) * 0.6, z + math.sin(a) * 1.2 * s],
                 [1.0 * s, 0.8 * s, 1.0 * s], bloom, collide=False)


def _lantern(b: ArenaArea, x: float, z: float, y: float, h: float = 7.0, glow: str = "#ffc870") -> None:
    """A lantern on an iron post."""
    b.box([x, y + h / 2.0, z], [0.3, h, 0.3], IRON, material="metal")
    b.box([x, y + h + 0.6, z], [1.0, 1.2, 1.0], glow, material="neon")
    b.box([x, y + h + 1.35, z], [1.3, 0.3, 1.3], IRON, material="metal")


def _hanging_lantern() -> List:
    """A tin lantern on a chain (for ``hang``)."""
    from ..prop_panic.catalogue import B as BX, K as KX
    return [BX(0.0, -1.2, 0.0, 0.1, 1.2, 0.1, IRON, m="metal", ghost=True),
            BX(0.0, -2.4, 0.0, 0.9, 1.2, 0.9, "#ffc870", m="neon", ghost=True),
            KX(0.0, -1.2, 0.0, 1.3, 0.6, 1.3, IRON, m="metal", ghost=True)]


def _cactus(b: ArenaArea, x: float, z: float, y: float, h: float, rng: random.Random) -> None:
    """An organ-pipe cactus."""
    for k in range(rng.randint(2, 4)):
        hh = h * rng.uniform(0.6, 1.0)
        dx, dz = (math.cos(k * 2.1) * 0.9, math.sin(k * 2.1) * 0.9) if k else (0.0, 0.0)
        b.cyl([x + dx, y + hh / 2.0, z + dz], [0.9, hh, 0.9], "#4a7a4a")


def _agave(b: ArenaArea, x: float, z: float, y: float, rng: random.Random, s: float = 1.0) -> None:
    """A blue agave: its heart, a rosette of spiked leaves."""
    b.cyl([x, y + 0.6 * s, z], [1.4 * s, 1.2 * s, 1.4 * s], "#5a8a7a")
    turn = rng.uniform(0, math.pi)
    for k in range(7):
        a = turn + k * math.tau / 7.0
        lift = 0.75 if k % 2 else 0.45
        b.box([x + math.sin(a) * 1.5 * s, y + 1.2 * s + lift * s, z + math.cos(a) * 1.5 * s],
              [0.55 * s, 0.18 * s, 3.4 * s], AGAVE if k % 2 else "#7aa898", collide=False,
              r=[-lift, a, 0.0])


def _tree(b: ArenaArea, x: float, z: float, y: float, crown: str, h: float = 9.0) -> None:
    b.cyl([x, y + h / 2.0, z], [1.4, h, 1.4], "#5a4030")
    for dx, dy, dz, r in ((0.0, 0.0, 0.0, 7.0), (2.4, -0.8, 1.0, 5.0), (-2.2, -0.6, -1.4, 5.0), (0.6, 1.4, -2.0, 4.6)):
        b.sphere([x + dx, y + h + 1.0 + dy, z + dz], [r, r * 0.7, r], crown, collide=False)


def _candle(b: ArenaArea, x: float, z: float, y: float, h: float = 1.0) -> Tuple[float, float, float]:
    """A wax candle standing on ``y``; where its flame goes (wd_candles)."""
    b.box([x, y + h / 2.0, z], [0.3, h, 0.3], "#f2ecd8", collide=False)
    return (x, y + h, z)


# the ofrenda's tiers: x0, x1, depth from the wall, height of its top over the floor
TIERS = ((12.0, 28.0, 4.0, 1.6), (13.0, 27.0, 2.6, 3.2), (14.0, 26.0, 1.4, 4.8), (17.0, 23.0, 0.8, 6.4))


def _furnish(b: ArenaArea, rng: random.Random) -> List[Tuple[float, float, float]]:
    """The house's furniture; returns the candles' wicks."""
    wicks: List[Tuple[float, float, float]] = []
    y = GF
    # ---- the patio: the fountain, the pots of bougainvillea
    b.cyl([0.0, y + 0.8, 0.0], [9.0, 1.6, 9.0], STONE)
    b.cyl([0.0, y + 1.55, 0.0], [8.2, 0.1, 8.2], "#3a7aa8", material="glass", alpha=0.7, collide=False)
    b.cyl([0.0, y + 2.8, 0.0], [1.4, 2.4, 1.4], STONE)
    b.cyl([0.0, y + 4.3, 0.0], [4.2, 0.6, 4.2], STONE)
    b.cyl([0.0, y + 5.3, 0.0], [0.8, 1.4, 0.8], STONE)
    b.sphere([0.0, y + 6.3, 0.0], [1.2, 1.0, 1.2], STONE)
    for x in (-11.4, 11.4):
        for z in (-11.4, 11.4):
            _pot(b, x, z, y, PINK if x * z > 0 else MARIGOLD)
    # ---- the arcade: equipales, tin lanterns from the beams, retablos
    for x, z, face in ((-17.0, -17.6, math.pi), (-13.0, 19.6, 0.0), (17.0, 19.6, 0.0), (-17.6, 15.0, math.pi / 2.0)):
        _chair(b, x, z, y, face)
    for x in (-10.5, 0.0, 10.5):
        for z in (-17.4, 17.4):
            hang(b, _hanging_lantern(), x, C0, z)
    for z in (-10.5, 10.5):
        for x in (-17.4, 17.4):
            hang(b, _hanging_lantern(), x, C0, z)
    wall_pic(b, "z-", -RX + H, 1.0, y + 6.0, 3.0, 4.0, "hac_retablo", frame=GOLD)
    wall_pic(b, "x-", -RX + H, -16.0, y + 6.0, 3.0, 4.0, "hac_virgin", frame=GOLD)
    wall_pic(b, "x+", RX - H, 14.0, y + 6.0, 3.0, 4.0, "hac_retablo", frame=GOLD)
    # ---- the sala: the hearth on the north wall and the founder over it,
    # the sofa, the piano, the tall clock, chandeliers
    stamp(b, fx.fireplace(8.0, 7.0, 2.4), -20.0, -HX + T + 1.26, y, 0)
    wall_pic(b, "z-", -HX + T, -20.0, y + 8.6, 5.0, 3.6, "hac_founder", frame=GOLD)
    stamp(b, fx.sofa("#7a2a3a", 7.0, 3.6), -19.0, -24.4, y, 2)
    stamp(b, fx.rug(10.0, 5.0, "#a83a2a", decal="hac_sarape"), -19.0, -26.6, y, 0)
    b.box([-9.0, y + 2.6, -HX + T + 1.06], [6.0, 5.2, 2.0], "#3a2418")
    b.box([-9.0, y + 5.3, -HX + T + 1.06], [6.2, 0.2, 2.2], "#2a1810")
    b.box([-30.0, y + 4.4, -22.5], [1.8, 8.8, 1.6], WOOD_DARK)
    for x in (-18.0, -6.0):
        hang(b, chandelier(drop=2.6, arms=6, metal=IRON), x, C0, -26.0)
    # ---- the room of the ofrenda: the altar in its tiers, candles on every
    # tier, the photographs of the dead, the petals to it from the door
    zw = -HX + T + 0.06
    base = y
    for k, (x0, x1, d, h) in enumerate(TIERS):
        b.box([(x0 + x1) / 2.0, (base + y + h) / 2.0, zw + d / 2.0], [x1 - x0, y + h - base, d],
              CLOTH if k % 2 == 0 else "#e85a8a")
        b.box([(x0 + x1) / 2.0, y + h - 0.3, zw + d + 0.03], [x1 - x0, 0.6, 0.06], "#9a3ad8", collide=False,
              decal="hac_picado")
        if k < 3:
            for x in (x0 + 0.8, (x0 + x1) / 2.0 - 2.2, (x0 + x1) / 2.0 + 2.2, x1 - 0.8):
                wicks.append(_candle(b, x, zw + d - 0.5, y + h, 0.8 + 0.3 * k))
            for x in ((x0 + x1) / 2.0 - 4.4, (x0 + x1) / 2.0 + 4.4):
                b.box([x, y + h + 0.45, zw + d - 0.6], [0.9, 0.9, 0.8], "#f2f0ea", decal="hac_sugarskull")
        base = y + h
    wall_pic(b, "z-", -HX + T, 20.0, y + 9.4, 7.0, 3.0, "hac_photos", frame=WOOD_DARK)
    for k in range(9):
        b.box([11.0 + k * 1.0, y + 0.04, -22.2 - k * 0.55], [0.9, 0.06, 0.9], MARIGOLD, collide=False)
    for x in (6.2, 9.4):
        _chair(b, x, -29.4, y, 0.0)
    # ---- the kitchen: the fogon along the north wall, the table, the
    # dresser of blue plates; the water jar by the yard door
    b.box([(RX + H + HX - T) / 2.0, y + 1.8, -RX + H + 1.33], [HX - T - RX - H - 0.12, 3.6, 2.54], "#d8c8b0",
          decal="hac_talavera")
    for x in (23.5, 26.5, 29.5):
        b.cyl([x, y + 3.7, -RX + H + 1.3], [2.0, 0.2, 2.0], "#2a2a2a", material="metal", collide=False)
    b.box([26.0, y + 1.6, -14.5], [4.0, 3.2, 2.0], "#8a6a4a")
    b.box([HX - T - 0.56, y + 3.0, -3.2], [1.0, 6.0, 4.4], "#3a5a8a", decal="hac_plates")
    for k in range(5):
        b.cyl([HX - T - 0.56, y + 6.45, -5.0 + k * 0.9], [0.7, 0.9, 0.7], TERRACOTTA, collide=False)
    b.cyl([29.6, y + 1.5, -13.6], [2.0, 3.0, 2.0], TERRACOTTA)
    # ---- the pantry: shelves of jars, the grain bins in the corner
    b.box([RX + H + 0.66, y + 4.0, 12.0], [1.2, 8.0, 15.0], WOOD, decal="hac_jars")
    b.box([(BACK[0] + HX - T - 0.06) / 2.0, (GF + C0) / 2.0, (BACK[3] + RX - H - 0.06) / 2.0],
          [HX - T - 0.06 - BACK[0], C0 - GF, RX - H - 0.06 - BACK[3]], "#8a6a4a", decal="hac_bins")
    # ---- the study: the desk, the safe, the cabinet; the hacienda's map
    b.box([-8.0, y + 1.6, 29.2], [4.4, 3.2, 2.2], WOOD_DARK)
    _chair(b, -8.0, 26.9, y, 0.0, "#5a3a24")
    b.box([-14.5, y + 1.8, 22.6], [2.6, 3.6, 2.4], IRON, material="metal")
    b.box([GATE[0] - P - 0.56, y + 4.0, 28.0], [1.0, 8.0, 4.0], WOOD_DARK, decal="hac_books")
    wall_pic(b, "z-", RX + H, -11.0, y + 6.4, 6.0, 4.0, "hac_map", frame=WOOD_DARK)
    # ---- the secret stair's room: the founder's strongbox in the dark
    b.box([-29.0, y + 0.9, 22.8], [2.6, 1.8, 1.6], "#5a3a20")
    b.box([-29.0, y + 1.95, 22.8], [2.8, 0.3, 1.8], GOLD, material="metal")
    wicks.append(_candle(b, -26.6, 22.4, y, 1.2))
    # ---- the zaguan: the great doors stand open against its walls
    for x in (GATE[0] + 0.1, GATE[1] - 0.1):
        b.box([x, y + 4.5, HX - T - 2.6], [0.2, 9.0, 5.0], BLUE)
    for z in (24.0, 29.0):
        hang(b, _hanging_lantern(), 0.0, C0, z)
    # ---- the company store: the counter, the shelves, the sacks of maize
    b.box([20.9, y + 1.7, 24.9], [1.8, 3.4, 6.0], WOOD)
    b.box([20.9, y + 3.5, 24.9], [2.0, 0.2, 6.2], "#8a6a48")
    b.box([28.0, y + 3.5, HX - T - 0.66], [5.0, 7.0, 1.2], WOOD, decal="hac_shelves")
    b.box([HX - T - 0.66, y + 3.5, 25.2], [1.2, 7.0, 5.6], WOOD, decal="hac_shelves")
    for k, x in enumerate((9.0, 11.4, 14.0, 16.6)):
        b.cyl([x, y + 1.3, 29.6], [2.0, 2.6, 2.0], "#c8b888" if k % 2 else "#8a5a3a")
    # ---- the tack room: saddles on their racks
    for x, z in ((-30.2, -18.0), (-30.2, -14.6), (-22.1, -18.0), (-22.1, -14.6), (-30.2, -3.0)):
        b.box([x, y + 2.0, z], [1.4, 4.0, 1.4], WOOD_DARK)
        b.box([x, y + 4.4, z], [1.6, 0.9, 2.4], "#8a4a2a")
    # ---- the dining room: the long table laid for the living and the dead
    stamp(b, fx.table(2.6, 12.0, WOOD_DARK, WOOD_DARK, cloth=CLOTH), -29.1, 13.0, y, 0)
    _chair(b, -29.1, 5.6, y, 0.0)
    b.sphere([-29.1, y + 2.4, 5.6], [1.0, 0.8, 1.0], MARIGOLD, collide=False)
    b.box([-RX - H - 0.66, y + 2.0, 17.0], [1.2, 4.0, 6.0], WOOD_DARK)
    hang(b, chandelier(drop=2.4, arms=6, metal=IRON), -27.0, C0, 13.0)
    for z in (9.0, 13.0, 17.0):
        wicks.append(_candle(b, -29.1, z, y + TABLE_TOP, 0.9))
    # ---- upstairs: beds, wardrobes, a cradle (hacienda_cradle), the linen
    y = F1
    stamp(b, fx.bed("#7a3a5a", 7.0, 10.0), -25.94, -26.0, y, 1)
    stamp(b, fx.wardrobe(WOOD_DARK, 6.0, 8.0, 3.0), -9.5, -HX + T + 1.56, y, 0)
    stamp(b, fx.dresser(WOOD, 5.0, 2.6, 3.4), -3.4, -HX + T + 1.36, y, 0)
    wall_pic(b, "z-", -HX + T, -26.0, y + 7.0, 2.4, 3.4, "hac_crucifix", frame=WOOD_DARK)
    stamp(b, fx.bed("#3a7a6a", 7.0, 8.0), 18.0, -HX + T + 4.06, y, 0)
    stamp(b, fx.wardrobe(WOOD, 5.0, 8.0, 3.0), HX - T - 1.56, -28.5, y, 3)
    b.box([28.6, y + 1.2, -9.0], [3.0, 2.4, 5.0], "#f2d8e0")
    b.box([24.0, y + 1.4, -3.0], [2.4, 2.8, 1.0], "#a86a3a")
    b.box([28.4, y + 0.3, -3.4], [3.6, 0.6, 2.4], WOOD_DARK)
    b.box([RX + H + 1.26, y + 4.0, 8.4], [2.4, 8.0, 11.0], WOOD, decal="hac_linen")
    stamp(b, fx.bed("#2a4a8a", 7.0, 8.0), -19.0, HX - T - 4.06, y, 2)
    stamp(b, fx.wardrobe(WOOD_DARK, 4.4, 8.0, 3.0), -10.0, HX - T - 1.56, y, 2)
    stamp(b, fx.bed("#c8a83a", 7.0, 8.0), 18.0, HX - T - 4.06, y, 2)
    stamp(b, fx.wardrobe(WOOD, 5.0, 8.0, 3.0), 9.5, HX - T - 1.56, y, 2)
    # the library: the shelves in the stair's corner and along its side
    b.box([(-HX + T + 0.06 + ROOFST[1]) / 2.0, (F1 + C1) / 2.0, (-RX + H + 0.06 + ROOFST[3]) / 2.0],
          [ROOFST[1] - (-HX + T + 0.06), C1 - F1, ROOFST[3] - (-RX + H + 0.06)], WOOD_DARK, decal="hac_books")
    b.box([-RX - H - 0.66, y + 4.0, -12.0], [1.2, 8.0, 12.0], WOOD_DARK, decal="hac_books")
    # the sewing room: the machine, a gown on its form, bolts of cloth
    b.box([-29.6, y + 1.8, 8.0], [2.4, 3.6, 3.4], "#2a2a2a")
    b.box([-29.6, y + 3.7, 8.0], [2.6, 0.2, 3.6], WOOD)
    b.cyl([-29.0, y + 0.3, 14.0], [1.6, 0.6, 1.6], WOOD_DARK)
    b.box([-HX + T + 0.66, y + 3.0, 18.4], [1.2, 6.0, 4.0], WOOD, decal="hac_bolts")
    # ---- the azotea: the mirador, the chimneys, the water jars, chiles
    y = ROOF
    for x, z in ((24.6, -30.4), (30.4, -30.4), (24.6, -24.6), (30.4, -24.6)):
        b.box([x, y + 4.0, z], [0.6, 8.0, 0.6], WOOD_DARK)
    slab(b, (24.0, 31.0, -31.0, -24.0), y + 8.4, 0.4, TERRACOTTA)
    b.box([27.5, y + 0.9, -27.0], [2.0, 1.8, 2.0], WOOD)
    b.box([29.0, y + 3.0, -19.0], [2.4, 6.0, 2.4], "#b89878")
    b.box([-20.0, y + 3.5, -HX + T + 1.2], [3.0, 7.0, 2.4], "#b89878")
    for k in range(5):
        b.cyl([-28.0 + (k % 3) * 2.4, y + 1.4, 27.0 + (k // 3) * 2.4], [2.0, 2.8, 2.0], TERRACOTTA)
    b.box([10.0, y + 2.0, 28.6], [8.0, 4.0, 0.3], WOOD_DARK)
    for k in range(10):
        b.box([6.4 + k * 0.8, y + 3.0, 28.4], [0.4, 1.6, 0.1], "#c82a1a", collide=False)
    return wicks


# ============================================================ the chapel
def _chapel(b: ArenaArea) -> List[Tuple[float, float, float]]:
    wicks: List[Tuple[float, float, float]] = []
    cx0, cx1, cz0, cz1 = CHAPEL
    y = GF
    # the pews, the aisle between them
    for z in (-67.5, -64.5, -61.5):
        for x0, x1 in ((-8.4, -2.8), (2.8, 8.4)):
            b.box([(x0 + x1) / 2.0, y + 0.5, z], [x1 - x0, 1.0, 1.4], WOOD)
            b.box([(x0 + x1) / 2.0, y + 2.3, z + 0.55], [x1 - x0, 2.6, 0.3], WOOD_DARK)
    # the altar on its step, its cloth; the gilt retablo on the wall over it
    ya = y + 1.0
    b.box([0.0, ya + 1.6, -73.8], [6.0, 3.2, 2.4], "#d8c8a8")
    b.box([0.0, ya + 3.25, -73.8], [6.4, 0.1, 2.8], CLOTH)
    b.box([0.0, ya + 2.0, -72.57], [6.0, 2.0, 0.06], MARIGOLD, collide=False, decal="hac_picado")
    for x in (-2.4, -0.8, 0.8, 2.4):
        wicks.append(_candle(b, x, -74.4, ya + 3.3, 1.2))
    zf = cz0 + T
    for x in (-6.0, -2.0, 2.0, 6.0):
        b.box([x, y + 9.0, zf + 0.4], [0.8, 14.0, 0.6], GOLD, material="metal")
    for yy in (y + 2.4, y + 9.4, y + 16.0):
        b.box([0.0, yy, zf + 0.36], [13.0, 0.6, 0.5], GOLD, material="metal")
    for x, yy, dec in ((-4.0, y + 6.0, "hac_saint"), (4.0, y + 6.0, "hac_saint"), (-4.0, y + 12.6, "hac_virgin"),
                       (4.0, y + 12.6, "hac_saint"), (0.0, y + 12.6, "hac_virgin")):
        b.box([x, yy, zf + 0.18], [3.0, 4.4, 0.24], "#f2e8d0", collide=False, decal=dec)
    b.box([0.0, y + 6.0, zf + 0.18], [3.0, 4.4, 0.24], "#2a1a12", collide=False)
    b.box([0.0, y + 6.0, zf + 0.4], [0.4, 3.6, 0.2], GOLD, material="metal", collide=False)
    b.box([0.0, y + 6.8, zf + 0.4], [1.8, 0.4, 0.2], GOLD, material="metal", collide=False)
    # candle stands either side of the step; the font by the door
    for x in (-7.0, 7.0):
        b.cyl([x, ya + 1.6, -71.2], [0.6, 3.2, 0.6], GOLD, material="metal")
        wicks.append(_candle(b, x, -71.2, ya + 3.2, 0.8))
    b.cyl([-6.0, y + 1.6, -55.0], [1.6, 3.2, 1.6], STONE)
    # the door's stone frame on the facade
    for x in (-3.6, 3.6):
        b.box([x, y + 5.4, cz1 + 0.15], [1.2, 10.8, 0.3], "#c8a878")
    b.box([0.0, y + 10.9, cz1 + 0.15], [8.4, 1.2, 0.3], "#c8a878")
    return wicks


# ============================================================ the cemetery
def _cemetery(b: ArenaArea, rng: random.Random) -> List[Tuple[float, float, float]]:
    wicks: List[Tuple[float, float, float]] = []
    x0, x1, z0, z1 = CEM
    wall = "#d8c0a0"
    # its low wall, the gates: west to the chapel's side door, south
    for axis, at, lo, hi, gaps in (("z", x0 + H, z0, z1, [(-58.6, -53.2)]), ("z", x1 - H, z0, z1, []),
                                   ("x", z1 - H, x0 + P, x1 - P, [(32.8, 41.2)]), ("x", z0 + H, x0 + P, x1 - P, [])):
        cursor = lo
        for g0, g1 in gaps + [(hi, hi)]:
            if g0 - cursor > 0.05:
                mid = (cursor + g0) / 2.0
                if axis == "z":
                    b.box([at, 1.8, mid], [P, 3.6, g0 - cursor], wall)
                    b.box([at, 3.75, mid], [P, 0.3, g0 - cursor], TERRACOTTA)
                else:
                    b.box([mid, 1.8, at], [g0 - cursor, 3.6, P], wall)
                    b.box([mid, 3.75, at], [g0 - cursor, 0.3, P], TERRACOTTA)
            cursor = g1
    # the south gate's arch
    for x in (33.4, 40.6):
        b.box([x, 4.0, z1 - H], [1.2, 8.0, 1.2], wall)
    b.box([37.0, 8.6, z1 - H], [8.4, 1.2, 1.2], wall)
    b.box([37.0, 10.2, z1 - H], [0.4, 2.0, 0.4], IRON, material="metal")
    b.box([37.0, 10.6, z1 - H], [1.4, 0.4, 0.4], IRON, material="metal")
    # the graves: a mound, a headstone or a cross at its head, flowers,
    # candles
    for i, (x, z) in enumerate(PLOTS):
        b.box([x, 0.4, z], [2.6, 0.8, 4.6], "#8a6a4a")
        hz = z - 1.9
        if i % 3 == 0:
            b.box([x, 2.8, hz], [0.4, 4.0, 0.4], WOOD_DARK)
            b.box([x, 3.8, hz], [2.0, 0.4, 0.4], WOOD_DARK)
        else:
            b.box([x, 2.4, hz], [2.2, 3.2, 0.5], "#c8c0b0", decal="hac_grave" if i % 2 else "")
        for k in range(4):
            b.sphere([x + rng.uniform(-0.8, 0.8), 0.95, z + rng.uniform(-0.6, 1.8)], [0.7, 0.5, 0.7],
                     MARIGOLD if k % 2 else "#c8306a", collide=False)
        for dx, dz in ((-0.8, 1.6), (0.8, 1.2)):
            wicks.append(_candle(b, x + dx, z + dz, 0.8, 0.7))
    # the great cross at the head of the path
    b.box([37.0, 1.0, -74.4], [3.0, 2.0, 3.0], STONE)
    b.box([37.0, 6.0, -74.4], [0.8, 8.0, 0.8], STONE)
    b.box([37.0, 8.0, -74.4], [4.0, 0.8, 0.8], STONE)
    # petals along the path between the graves
    for k in range(14):
        b.box([37.0 + rng.uniform(-1.6, 1.6), 0.03, -48.0 - k * 1.8], [0.9, 0.06, 0.9], MARIGOLD, collide=False)
    # the mausoleum: its sarcophagus, niches of skulls, its step
    mx0, mx1, mz0, mz1 = MAUS
    b.box([51.0, 1.5, -73.4], [3.2, 1.8, 5.0], "#c8c0b0")
    for z in (-74.0, -69.0):
        wall_pic(b, "x-", mx0 + T, z, 5.0, 2.6, 2.6, "hac_niche", colour="#2a2420", frame=STONE_DARK)
        wall_pic(b, "x+", mx1 - T, z, 5.0, 2.6, 2.6, "hac_niche", colour="#2a2420", frame=STONE_DARK)
    wall_pic(b, "z-", mz0 + T, 51.0, 6.4, 4.0, 3.0, "hac_niche", colour="#2a2420", frame=STONE_DARK)
    flight(b, "z", mz1 + 1.4, mz1, 48.3, 53.7, BASE, 0.6, STONE, fill=BASE, rise=0.6)
    wicks += [_candle(b, 47.0, -75.0, 0.6, 1.4), _candle(b, 55.0, -75.0, 0.6, 1.4)]
    return wicks


# ============================================================ the taberna
def _taberna(b: ArenaArea) -> None:
    # the distillery: the stills on their furnaces, the vats, the barrels
    for x in (51.0, 60.0, 69.0):
        b.cyl([x, 1.5, -38.0], [4.4, 3.0, 4.4], "#8a5a3a")
        b.cyl([x, 4.6, -38.0], [3.6, 3.2, 3.6], "#c87a3a", material="metal")
        b.cone([x, 7.4, -38.0], [3.0, 2.4, 3.0], "#c87a3a", material="metal")
        b.cyl([x + 2.8, 2.0, -41.6], [2.4, 4.0, 2.4], WOOD)
    for x in (54.0, 66.0):
        b.cyl([x, 2.2, -28.0], [4.4, 4.4, 4.4], WOOD)
        b.cyl([x, 4.45, -28.0], [4.0, 0.1, 4.0], "#d8c890", collide=False)
    for x0, x1 in ((46.0, 55.0), (63.0, 74.0)):
        b.box([(x0 + x1) / 2.0, 0.3, -16.2], [x1 - x0, 0.6, 1.4], WOOD_DARK)
        n = int((x1 - x0) // 2.0)
        for k in range(n):
            b.cyl([x0 + 1.0 + k * 2.0, 1.4, -16.2], [1.6, 1.4, 1.6], "#8a5a2a", r=[math.pi / 2.0, 0.0, 0.0])
            if k < n - 1:
                b.cyl([x0 + 2.0 + k * 2.0, 2.6, -16.2], [1.6, 1.4, 1.6], "#7a4a22", r=[math.pi / 2.0, 0.0, 0.0],
                      collide=False)
    # the tahona's shed: posts, beams, the roof
    sx0, sx1, sz0, sz1 = SHED
    for x in (sx0, (sx0 + sx1) / 2.0, sx1):
        for z in (sz0, sz1):
            b.box([x, 6.0, z], [1.0, 12.0, 1.0], WOOD_DARK)
    for z in (sz0, sz1):
        b.box([(sx0 + sx1) / 2.0, 11.6, z], [sx1 - sx0 - 1.0, 0.8, 0.8], WOOD_DARK)
    for x in (sx0, sx1):
        b.box([x, 11.6, (sz0 + sz1) / 2.0], [0.8, 0.8, sz1 - sz0 - 1.0], WOOD_DARK)
    slab(b, (sx0 - 1.0, sx1 + 1.0, sz0 - 1.0, sz1 + 1.0), 12.6, 0.6, TERRACOTTA)
    cx, cz = TAHONA
    b.cyl([cx, PIT + 3.0, cz], [1.2, 6.0, 1.2], WOOD_DARK)
    covering(b, (cx - 6.0, cx + 6.0, cz - 6.0, cz + 6.0), PIT + 0.04, "#8a7a5a", "hac_track")
    for dx, dz in ((-6.2, -6.2), (6.2, -6.2), (6.2, 6.2)):
        for k in range(3):
            b.sphere([cx + dx + (k - 1) * 0.5, PIT + 0.6 + (k % 2) * 0.5, cz + dz + (k % 2) * 0.4], [1.2, 1.2, 1.2],
                     "#d8a85a", collide=False)
    # the ovens, the piles of agave hearts by them
    for ox, oz in OVENS:
        b.cyl([ox, 1.5, oz], [8.0, 3.0, 8.0], "#8a6a4a")
        b.sphere([ox, 3.0, oz], [8.0, 6.0, 8.0], "#a87a5a", collide=False)
        b.box([ox, 1.4, oz - 3.8], [2.8, 2.6, 1.0], "#3a2a22")
        for k in range(6):
            b.sphere([ox + 5.0 + (k % 3) * 1.3, 0.8 + (k // 3) * 1.0, oz - 2.0 + (k % 2) * 1.2], [1.6, 1.6, 1.6],
                     "#e8b85a", collide=False)
    # a cart loaded with hearts in the yard
    for z in (11.0, 15.0):
        for x in (37.4 + 1.9, 37.4 - 1.9):
            b.cyl([x, 1.5, z], [3.0, 0.4, 3.0], WOOD_DARK, r=[0.0, 0.0, math.pi / 2.0])
    b.box([37.4, 2.2, 13.0], [3.4, 1.2, 6.0], WOOD)
    for k in range(5):
        b.sphere([36.8 + (k % 2) * 1.2, 3.4, 11.2 + k * 0.9], [1.4, 1.2, 1.4], "#e8b85a", collide=False)


# ============================================================ the stables
def _stables(b: ArenaArea) -> None:
    sx0, sx1, sz0, sz1 = STABLE
    xi0, xi1 = sx0 + T + 0.06, sx1 - T - 0.06
    # the stalls either side of the aisle: their fronts, partitions
    for zf, zw in ((AISLE[0] - 0.3, sz0 + T), (AISLE[1] + 0.3, sz1 - T)):
        b.box([(xi0 + xi1) / 2.0, 2.0, zf], [xi1 - xi0, 4.0, 0.6], WOOD)
        for x in (-69.4, -63.8, -58.2, -52.6):
            b.box([x, 3.0, (zf + zw) / 2.0], [0.4, 6.0, abs(zw - zf) - 0.6], WOOD_DARK)
    # the hay stored under the loft, at the aisle's end
    b.box([(xi0 + LOFT_X) / 2.0, (LOFT - 0.6) / 2.0, (AISLE[0] + AISLE[1]) / 2.0],
          [LOFT_X - xi0, LOFT - 0.6, AISLE[1] - AISLE[0]], STRAW, decal="hac_hay")
    # bales up in the loft
    for x, z in ((-73.0, -36.0), (-73.0, -18.0), (-70.0, -37.0), (-66.6, -17.2)):
        b.box([x, LOFT + 1.0, z], [3.0, 2.0, 2.0], STRAW, decal="hac_hay")
    # the corral: its fence, the trough, the windmill's tower and tank
    cx0, cx1, cz0, cz1 = CORRAL
    for axis, at, lo, hi, gaps in (("x", cz0, cx0, cx1, [(-62.0, -56.0)]), ("z", cx1, cz0, cz1, [(8.0, 14.0)]),
                                   ("x", cz1, cx0, cx1, [])):
        cursor = lo
        for g0, g1 in gaps + [(hi, hi)]:
            if g0 - cursor > 0.5:
                n = max(1, int((g0 - cursor) // 4.0))
                for k in range(n + 1):
                    u = cursor + (g0 - cursor) * k / n
                    p = [u, 1.8, at] if axis == "x" else [at, 1.8, u]
                    b.box(p, [0.5, 3.6, 0.5], WOOD_DARK)
                for yy in (1.4, 2.9):
                    mid = (cursor + g0) / 2.0
                    p = [mid, yy, at] if axis == "x" else [at, yy, mid]
                    s = [g0 - cursor, 0.4, 0.25] if axis == "x" else [0.25, 0.4, g0 - cursor]
                    b.box(p, s, "#8a6a4a")
            cursor = g1
    b.box([-58.0, 0.9, 18.0], [8.0, 1.8, 2.0], "#6a5a4a")
    b.box([-58.0, 1.75, 18.0], [7.4, 0.1, 1.4], "#3a6a8a", collide=False)
    for dx in (-2.0, 2.0):
        for dz in (-2.0, 2.0):
            b.box([-70.0 + dx, 9.0, 22.0 + dz], [0.4, 18.0, 0.4], IRON, material="metal")
    b.box([-70.0, 18.2, 22.0], [4.6, 0.4, 4.6], WOOD_DARK)
    b.cyl([-62.0, 2.2, 24.0], [5.0, 4.4, 5.0], "#8a8a90", material="metal")


# ============================================================ outside
def _petal(b: ArenaArea, x: float, z: float, y: float) -> None:
    b.box([x, y, z], [0.9, 0.06, 0.9], MARIGOLD, collide=False)


def _outside(b: ArenaArea, rng: random.Random) -> None:
    # the gate's stone frame, the name over it
    for x in (GATE[0] - 0.7, GATE[1] + 0.7):
        b.box([x, GF + 5.4, HX + 0.2], [1.4, 10.8, 0.4], "#c8a878")
    b.box([0.0, GF + 11.4, HX + 0.2], [8.8, 1.2, 0.4], "#c8a878")
    letters(b, 0.0, 17.6, HX, "HACIENDA", 1.6, ADOBE, "#3a2418", facing="z+", depth=0.2)
    letters(b, 0.0, 15.2, HX, "DE LAS CALAVERAS", 1.6, ADOBE, "#3a2418", facing="z+", depth=0.2)
    # the painted band round the house's foot, round its doors
    for z, gap in ((HX + 0.05, (GATE[0] - 1.4, GATE[1] + 1.4)), (-HX - 0.05, (-3.5, 3.5))):
        for x0, x1 in ((-HX, gap[0]), (gap[1], HX)):
            b.box([(x0 + x1) / 2.0, GF + 1.5, z], [x1 - x0, 3.0, 0.1], TERRACOTTA, collide=False)
    for x in (HX + 0.05, -HX - 0.05):
        for z0, z1 in ((-HX, -12.5), (-6.1, HX)):
            b.box([x, GF + 1.5, (z0 + z1) / 2.0], [0.1, 3.0, z1 - z0], TERRACOTTA, collide=False)
    # blue shutters folded back beside the outer walls' windows
    for axis, face, out, wins in (
            ("x", HX, 1.0, [(x, y) for x in (-13.0, 12.0, 22.0) for y in (GF,)] +
             [(x, F1) for x in (-26.0, -16.0, 13.0, 23.0)]),
            ("x", -HX, -1.0, [(-28.0, GF)] + [(x, F1) for x in (-26.0, -16.0, 12.0, 22.0)]),
            ("z", HX, 1.0, [(-18.0, GF)] + [(z, F1) for z in (-18.0, -5.0, 8.0, 26.0)]),
            ("z", -HX, -1.0, [(z, GF) for z in (6.0, 15.0)] + [(z, F1) for z in (-26.0, 6.0, 15.0, 26.0)])):
        for a, y in wins:
            for u0 in (a - 2.0, a + 3.5):
                mid, yy = u0 + 0.75, y + 5.0
                if axis == "x":
                    b.box([mid, yy, face + out * 0.12], [1.5, 4.0, 0.24], BLUE)
                else:
                    b.box([face + out * 0.12, yy, mid], [0.24, 4.0, 1.5], BLUE)
    for x in (-6.0, 6.0):
        b.box([x, GF + 8.0, HX + 0.4], [0.3, 0.3, 0.8], IRON, material="metal")
        b.box([x, GF + 7.3, HX + 0.65], [0.9, 1.2, 0.9], "#ffc870", material="neon")
    # the tunnel's timbering, a lantern on every other frame
    for k, z in enumerate((34.0, 40.0, 46.0, 52.0)):
        for x in (TUNNEL[0] + 0.2, TUNNEL[1] - 0.2):
            b.box([x, UG / 2.0, z], [0.4, -UG, 0.4], WOOD_DARK)
        b.box([(TUNNEL[0] + TUNNEL[1]) / 2.0, -0.2, z], [TUNNEL[1] - TUNNEL[0] - 0.8, 0.4, 0.4], WOOD_DARK)
        if k % 2 == 0:
            b.box([TUNNEL[0] + 0.6, UG + 4.4, z], [0.4, 0.7, 0.4], "#ffb860", material="neon")
    # the bridge's abutments, faced with dressed stone
    for z, d in ((ARROYO[0] + 0.05, 1.0), (ARROYO[1] - 0.05, -1.0)):
        b.box([0.0, UG / 2.0, z], [2 * ROAD[1] + 1.2, -UG, 0.1], STONE, collide=False, decal="hac_flags")
    # a clothesline on the azotea, the washing high enough to walk under
    for z in (2.0, 14.0):
        b.box([28.0, ROOF + 3.5, z], [0.3, 7.0, 0.3], WOOD_DARK)
    b.box([28.0, ROOF + 6.7, 8.0], [0.08, 0.08, 11.7], CLOTH, collide=False)
    for k, c in enumerate((PINK, CLOTH, BLUE, MARIGOLD)):
        b.box([28.0, ROOF + 6.15, 3.8 + k * 2.8], [0.06, 1.0, 1.8], c, collide=False)
    # trees by the chapel and in the yards
    for x, z, crown in ((-16.0, -40.0, "#8a6ac8"), (16.0, -40.0, "#8a6ac8"), (38.0, -6.0, "#4a7a3a"),
                        (-40.6, 8.0, "#4a7a3a"), (-14.0, 72.6, "#4a7a3a")):
        _tree(b, x, z, BASE, crown)
    # the castillo for the fireworks: its tower of poles
    fx_, fz_ = CASTILLO
    for dx in (-1.6, 1.6):
        for dz in (-1.6, 1.6):
            b.box([fx_ + dx, 12.0, fz_ + dz], [0.5, 24.0, 0.5], "#8a6a3a")
    for yy in (6.0, 12.0, 18.0):
        for dz in (-1.6, 1.6):
            b.box([fx_, yy, fz_ + dz], [2.7, 0.3, 0.3], "#8a6a3a", collide=False)
    # the carriage by the road
    cx, cz = CARRIAGE
    b.box([cx, 4.6, cz], [4.4, 4.4, 8.0], "#3a2a4a")
    b.box([cx, 7.0, cz], [4.8, 0.4, 8.4], "#2a1a2a")
    for dz in (-2.8, 2.8):
        for dx in (-2.4, 2.4):
            b.cyl([cx + dx, 1.8, cz + dz], [3.6, 0.4, 3.6], "#8a2a1a", r=[0.0, 0.0, math.pi / 2.0])
    # lanterns along the road and the atrium; the cacti; rocks in the arroyo
    for z in (38.0, 48.0, 74.0):
        for x in (ROAD[0] - 1.6, ROAD[1] + 1.6):
            _lantern(b, x, z, BASE)
    for x in (-8.0, 8.0):
        _lantern(b, x, -44.0, BASE)
    for x, z, h in ((-44.0, 34.0, 8.0), (30.0, 52.0, 9.0), (-64.0, 54.0, 7.0), (70.0, 34.6, 8.0), (24.0, 71.5, 8.0),
                    (-60.0, 71.6, 9.0), (34.0, -2.0, 7.0), (-36.0, -42.0, 8.0)):
        _cactus(b, x, z, BASE, h, rng)
    keep = [(-10.0, 10.0), (-35.0, -21.0)] + [(a - 3.0, c + 3.0) for a, c in NORTH_FLIGHTS + SOUTH_FLIGHTS]
    for k in range(16):
        x = rng.uniform(-76.0, 76.0)
        if any(a < x < c for a, c in keep):
            continue
        b.sphere([x, UG + 0.6, rng.uniform(ARROYO[0] + 1.5, ARROYO[1] - 1.5)], [2.4, 1.6, 2.0], "#9a8a78")
    # the agave fields: rows on their banks, and beyond the arroyo
    for x0, x1 in ((-76.0, -38.0), (36.0, 76.0)):
        for r in range(3):
            z = 38.0 + r * 6.4
            b.box([(x0 + x1) / 2.0, 0.25, z], [x1 - x0, 0.5, 2.0], "#8a6a40")
            x = x0 + 3.0
            while x < x1 - 2.0:
                _agave(b, x, z, 0.5, rng)
                x += 6.2
    for x0, x1 in ((-76.0, -10.0), (10.0, 76.0)):
        b.box([(x0 + x1) / 2.0, 0.25, 76.0], [x1 - x0, 0.5, 2.0], "#8a6a40")
        x = x0 + 3.0
        while x < x1 - 2.0:
            _agave(b, x, 76.0, 0.5, rng, s=1.1)
            x += 6.6
    # the petals of the path home, from the cemetery gate to the house door
    path = [(14.0, -55.9), (12.0, -50.0), (6.0, -46.0), (0.0, -40.0), (0.0, -34.8)]
    for (ax, az), (bx, bz) in zip(path, path[1:]):
        n = int(math.hypot(bx - ax, bz - az) // 1.4)
        for k in range(n):
            u = k / max(1, n)
            px, pz = ax + (bx - ax) * u + rng.uniform(-0.5, 0.5), az + (bz - az) * u + rng.uniform(-0.5, 0.5)
            atrium = -48.0 < pz < -HX and abs(px) < 20.0
            _petal(b, px, pz, 0.08 if atrium else 0.03)


# ===================================================================== rigs
def _rigs(b: ArenaArea, wicks: Sequence, chapel: Sequence, graves: Sequence) -> None:
    at = b.at
    rig(b, "hacienda_fountain", 0.0, GF + 6.6, 0.0, 0.0, basin=GF + 1.6)
    rig(b, "hacienda_mariachi", -18.2, GF, 0.0, math.pi / 2.0, n=5, gap=4.0)
    rig(b, "hacienda_catrina", 0.0, GF, -17.4, 0.0, path=[(-12.0, GF, -17.4), (12.0, GF, -17.4)], seed=1)
    rig(b, "hacienda_catrina", 0.0, BASE, -40.0, 0.0,
        path=[(-10.0, BASE, -36.0), (10.0, BASE, -36.0), (10.0, BASE, -44.0), (-10.0, BASE, -44.0)], seed=2,
        dress="#3a1a5a")
    rig(b, "hacienda_catrina", 37.0, BASE, -60.0, 0.0, path=[(37.0, BASE, -49.0), (37.0, BASE, -69.0)], seed=3,
        dress="#1a1a1a")
    rig(b, "hacienda_ofrenda", 20.0, GF, -HX + T, 0.0)
    rig(b, "hacienda_souls", 0.0, BASE, -46.0, 0.0,
        path=[(20.0, 1.0, -55.9), (14.0, 1.0, -55.9), (12.0, 1.0, -50.0), (6.0, 1.0, -46.0), (0.0, 1.0, -40.0),
              (0.0, GF + 1.0, -30.0), (0.0, GF + 1.0, -25.2), (8.0, GF + 1.0, -25.2), (16.0, GF + 1.0, -26.0)])
    zb = CHAPEL[3] - T / 2.0
    rig(b, "hacienda_bells", 0.0, 30.0, zb, 0.0, pts=[(-4.4, 29.6, zb), (4.4, 29.6, zb), (0.0, 33.0, zb)])
    rig(b, "hacienda_tahona", TAHONA[0], PIT, TAHONA[1], 0.0, r=3.6)
    for i, x in enumerate((51.0, 60.0, 69.0)):
        rig(b, "hacienda_still", x, 0.0, -38.0, 0.0, seed=i)
    for i, (x, z) in enumerate(OVENS):
        rig(b, "hacienda_oven", x, 0.0, z - 4.3, 0.0, seed=i)
    rig(b, "hacienda_horses", -61.0, 0.0, -35.0, 0.0,
        pts=[(x, 0.0, -35.0) for x in (-72.2, -66.6, -61.0, -55.4, -49.8)], face=0.0, mode="stall")
    rig(b, "hacienda_horses", -61.0, 0.0, -19.0, 0.0,
        pts=[(x, 0.0, -19.0) for x in (-72.2, -61.0, -55.4, -49.8)], face=math.pi, mode="stall", seed=3)
    x0, _, z0 = at(-74.0, 0.0, -4.0)
    x1, _, z1 = at(-48.0, 0.0, 27.0)
    rig(b, "hacienda_horses", -60.0, 0.0, 10.0, 0.0,
        pts=[(-66.0, 0.0, 4.0), (-52.0, 0.0, 22.0), (-70.0, 0.0, 10.0)], mode="corral", seed=5, box=[x0, x1, z0, z1])
    rig(b, "hacienda_windmill", -70.0, 19.6, 22.0, math.pi / 4.0)
    rig(b, "hacienda_castillo", CASTILLO[0], 0.0, CASTILLO[1], 0.0, h=24.0)
    rig(b, "hacienda_rockets", 0.0, 0.0, 74.0, 0.0, span=120.0)
    for i, (x, z) in enumerate((PLOTS[1], PLOTS[3], PLOTS[6], PLOTS[8])):
        rig(b, "hacienda_vigil", x, 0.0, z + 3.4, math.pi, seed=i, n=2 - i % 2)
    rig(b, "hacienda_xolo", 0.0, GF, 0.0, 0.0,
        path=[(-9.0, GF, -10.0), (9.0, GF, -10.0), (17.5, GF, -17.0), (17.5, GF, 17.5), (0.0, GF, 18.0),
              (0.0, GF, 26.0), (0.0, BASE, 40.0), (-10.0, BASE, 44.0)])
    rig(b, "hacienda_alebrije", -66.0, LOFT, -37.6, 0.0)
    rig(b, "hacienda_secret", SECRET_X, GF, (HIDDEN[2] + HIDDEN[3] - 0.6) / 2.0, 0.0, w=HIDDEN[3] - 0.6 - HIDDEN[2])
    rig(b, "hacienda_cradle", 28.4, F1 + 0.6, -3.4, -math.pi / 2.0)
    rig(b, "hacienda_carriage", CARRIAGE[0], 0.0, CARRIAGE[1], math.pi)
    rig(b, "hacienda_lid", 51.0, 2.4, -73.4, 0.0)
    for i, pts in enumerate(([(-PX, PARAPET - 1.0, -PX), (PX, PARAPET - 1.0, PX)],
                             [(-PX, PARAPET - 1.0, PX), (PX, PARAPET - 1.0, -PX)],
                             [(-PX, C1 - 2.0, 0.0), (PX, C1 - 2.0, 0.0)],
                             [(-16.0, 9.0, -40.0), (16.0, 9.0, -40.0)],
                             [(37.0, 8.6, -46.3), (37.0, 7.6, -74.4)],
                             [(-7.6, 8.6, 38.0), (7.6, 8.6, 38.0)],
                             [(46.0, 11.0, -8.0), (74.0, 11.0, 20.0)])):
        rig(b, "hacienda_papel", 0.0, 0.0, 0.0, 0.0, pts=pts, seed=i)
    # ---- the house's people, the candles, the smoke, the bats
    # (each placed against what they are busy at: the kitchen table, a
    # still's furnace door, the sala's upright, the altar, the store's
    # counter; up on the azotea, a guitar on the mirador's bench)
    rig(b, "wd_npc", 26.0, GF, -12.15, math.pi, act="chop", look="maid", top=3.2, seed=1)
    rig(b, "wd_npc", 60.0, 0.0, -34.2, math.pi, act="stoke", look="campesino", seed=2)
    rig(b, "wd_npc", -9.0, GF, -27.4, math.pi, act="play", thing="piano", look="maid", seat=1.4, top=3.0, bench=1,
        keys=1.5, seed=3)
    rig(b, "wd_npc", 0.0, GF + 1.0, -71.0, math.pi, act="pray", look="mourner", seed=4)
    rig(b, "wd_npc", 23.2, GF, 25.0, -math.pi / 2.0, act="read", look="storekeeper", seed=5)
    rig(b, "wd_npc", 27.5, ROOF, -27.2, 0.0, act="play", thing="guitar", look="campesino", seat=1.8, seed=6)
    rig(b, "wd_walker", 0.0, GF, 17.6, 0.0, look="maid", carry="tray", speed=4.0, pause=3.0, seed=1,
        path=[(-17.6, GF, 17.6), (17.6, GF, 17.6), (17.6, GF, 11.6)])
    rig(b, "wd_walker", -38.0, BASE, 0.0, 0.0, look="campesino", speed=3.0, pause=5.0, seed=2,
        path=[(-38.0, BASE, -24.0), (-38.0, BASE, 20.0), (-40.0, BASE, 34.0)])
    rig(b, "wd_walker", 40.0, BASE, 0.0, 0.0, look="campesino", speed=3.2, pause=4.0, seed=3,
        path=[(40.0, BASE, -20.0), (40.0, BASE, 20.0), (56.0, BASE, 24.0)])
    for pts in (wicks, chapel, graves):
        rig(b, "wd_candles", 0.0, 0.0, 0.0, 0.0, pts=list(pts))
    for x, y, z, seed in ((29.0, ROOF + 6.4, -19.0, 1), (-20.0, ROOF + 7.4, -HX + T + 1.2, 2), (70.0, 23.0, -40.0, 3),
                          (OVENS[0][0], 6.4, OVENS[0][1], 4), (OVENS[1][0], 6.4, OVENS[1][1], 5)):
        rig(b, "wd_smoke", x, y, z, 0.0, n=5, rise=12.0, spread=1.6, size=1.8, colour="#a8a0a8", a=0.3, seed=seed)
    rig(b, "wd_birds", 0.0, 44.0, -62.0, 0.0, n=6, r=18.0, bats=True, seed=1)
    rig(b, "wd_birds", -60.0, 30.0, -26.0, 0.0, n=5, r=14.0, bats=True, seed=2)
    rig(b, "wd_clock", -30.0, GF + 7.4, -22.5 + 0.86, 0.0, r=0.8, pendulum=2.4)


# ===================================================================== marks
def _meta(b: ArenaArea) -> None:
    for u in (-6.0, -2.0, 2.0, 6.0):
        b.team_spawn("start", u, GF, 8.0, yaw=math.pi)
        b.team_spawn("start", u, GF, -8.0, yaw=0.0)
        b.team_spawn("start", 8.0, GF, u, yaw=-math.pi / 2.0)
        b.team_spawn("start", -8.0, GF, u, yaw=math.pi / 2.0)
    snap = dict(snap=True)
    room(b, "the patio", 9.0, GF, 9.6, [(-9.6, -9.6), (9.6, -9.6)], **snap)
    room(b, "the arcade", -17.4, GF, -14.0, [(17.4, 16.0), (-17.4, 16.0), (0.0, -17.4)], **snap)
    room(b, "the sala", -14.0, GF, -25.0, [(-27.0, -24.0), (2.0, -29.0)], **snap)
    room(b, "the room of the ofrenda", 18.0, GF, -24.0, [(29.0, -24.0)], **snap)
    room(b, "the kitchen", 25.0, GF, -9.0, [(25.0, -3.0)], **snap)
    room(b, "the pantry", 27.6, GF, 2.5, [], **snap)
    room(b, "the study", -10.0, GF, 24.4, [(-6.0, 27.0)], **snap)
    b.landmarks.append({"p": b.at(-24.0, GF, 23.0), "name": "the secret stair"})
    room(b, "the zaguan", 0.0, GF, 26.0, [], **snap)
    room(b, "the company store", 12.0, GF, 25.0, [(26.0, 25.6)], **snap)
    room(b, "the tack room", -26.0, GF, -9.0, [(-26.0, -16.0)], **snap)
    room(b, "the dining room", -24.0, GF, 4.0, [(-24.0, 17.0)], **snap)
    room(b, "the gallery", -17.4, F1, 0.0, [(17.4, -12.0), (0.0, -17.4), (0.0, 17.4)], **snap)
    room(b, "the master bedroom", -10.0, F1, -24.6, [(-17.0, -24.0)], **snap)
    room(b, "the guest room", 10.0, F1, -26.0, [(27.0, -24.0)], **snap)
    room(b, "the nursery", 25.0, F1, -13.0, [(25.0, -3.0)], **snap)
    room(b, "the servants' landing", 26.0, F1, 18.8, [], **snap)
    room(b, "the blue bedroom", -12.0, F1, 26.0, [(-27.0, 26.0)], **snap)
    room(b, "the yellow bedroom", 8.0, F1, 26.0, [(26.0, 24.0)], **snap)
    room(b, "the library", -27.0, F1, -3.4, [], **snap)
    room(b, "the sewing room", -25.0, F1, 4.0, [(-25.0, 16.0)], **snap)
    room(b, "the azotea", -24.0, ROOF, 0.0, [(-24.0, 24.0), (24.0, 24.0), (24.0, -12.0), (0.0, -24.0), (0.0, 24.0)],
         **snap)
    room(b, "the mirador", 27.5, ROOF, -22.6, [], **snap)
    room(b, "the tunnel", -28.0, UG, 44.0, [(-28.0, 34.0)], **snap)
    room(b, "the atrium", 0.0, BASE, -40.0, [(-14.0, -44.0), (14.0, -36.0)], **snap)
    room(b, "the chapel", 0.0, GF, -57.0, [(-5.0, -69.0), (5.0, -56.0)], **snap)
    room(b, "the cemetery", 37.0, BASE, -58.0, [(22.0, -69.0), (50.0, -56.0), (37.0, -69.0), (22.0, -57.0)], **snap)
    room(b, "the mausoleum", 51.0, 0.6, -66.6, [], **snap)
    room(b, "the distillery", 60.0, BASE, -32.0, [(48.0, -21.0), (72.0, -22.0)], **snap)
    room(b, "the tahona pit", 56.0, PIT, 11.0, [], **snap)
    room(b, "the tahona's shed", 60.0, BASE, 17.6, [(72.0, -4.0), (48.0, -5.0)], **snap)
    room(b, "the ovens", 57.0, BASE, 33.0, [(44.0, 34.0)], **snap)
    room(b, "the stables", -49.0, BASE, -27.0, [], **snap)
    room(b, "the hayloft", -68.0, LOFT, -27.0, [(-69.0, -35.0), (-69.0, -20.0)], **snap)
    room(b, "the corral", -60.0, BASE, 8.0, [(-70.0, 0.0), (-50.0, 26.0)], **snap)
    room(b, "the east yard", 38.0, BASE, 2.0, [(38.0, 26.0), (38.0, -26.0)], **snap)
    room(b, "the west yard", -39.0, BASE, -4.0, [(-39.0, -30.0), (-38.0, 24.0)], **snap)
    room(b, "the agave fields", -56.0, BASE, 41.2, [(56.0, 41.2), (-66.0, 47.6), (66.0, 47.6)], **snap)
    room(b, "the road", 0.0, BASE, 44.0, [(-10.0, 50.0), (10.0, 36.0)], **snap)
    room(b, "the bridge", 0.0, 0.6, 63.0, [], **snap)
    room(b, "the arroyo", -16.0, UG, 63.0, [(22.0, 63.0), (-62.0, 63.0), (62.0, 63.0)], **snap)
    room(b, "the far fields", 40.0, BASE, 72.4, [(-40.0, 72.4)], **snap)
    # ---- every staircase, both ends
    mx = (MAIN[0] + MAIN[1]) / 2.0 + 0.2
    stair(b, (mx, GF, MAIN[2] + 1.8), (mx, F1, MAIN[3] - 1.6))
    bx = (BACK[0] + BACK[1]) / 2.0 + 0.2
    stair(b, (bx, GF, BACK[2] - 1.8), (bx, F1, BACK[3] + 1.6))
    rx = (ROOFST[0] + ROOFST[1]) / 2.0 - 0.2
    stair(b, (rx, F1, ROOFST[2] + 1.8), (rx, ROOF, ROOFST[3] - 1.6))
    hz = (HIDDEN[2] + HIDDEN[3]) / 2.0
    stair(b, (HIDDEN[0] - 1.8, UG, hz), (HIDDEN[1] + 1.6, GF, hz))
    az = (AISLE[0] + AISLE[1]) / 2.0
    stair(b, (-51.0 + 1.8, BASE, az), (LOFT_X - 1.6, LOFT, az))
    for x0, x1 in NORTH_FLIGHTS:
        stair(b, ((x0 + x1) / 2.0, UG, ARROYO[0] + 7.8), ((x0 + x1) / 2.0, BASE, ARROYO[0] - 1.6))
    for x0, x1 in SOUTH_FLIGHTS:
        stair(b, ((x0 + x1) / 2.0, UG, ARROYO[1] - 7.8), ((x0 + x1) / 2.0, BASE, ARROYO[1] + 1.6))
    stair(b, (PITR[0] + P + 3.8, PIT, 6.0), (PITR[0] - 1.6, BASE, 6.0))
    # ---- the spectators' shots
    b.camera(-60.0, 50.0, 90.0, 0.0, 8.0, 0.0)
    b.camera(12.0, GF + 9.0, 12.0, -6.0, GF + 3.0, -6.0)
    b.camera(40.0, 40.0, -20.0, 0.0, 10.0, -60.0)
    b.extra.update({
        "accent": "#ff9a1a", "twist": "masks", "twist_every": [40.0, 55.0], "twist_for": 12.0, "twist_warn": 3.0,
        "round_seconds": 190.0, "mask": "calavera",
        "twist_text": {"warn": "THE MARIACHIS STRIKE UP", "warnSub": "Calaveras on...", "on": "LAS CALAVERAS",
                       "onSub": "Every face the same painted skull -- no names", "off": "The skulls come off"},
    })


def build(b: ArenaArea) -> None:
    rng = random.Random(1895)
    ground(b, EARTH, soil=SOIL, material="", holes=HOLES)
    perimeter(b, 30.0, "#8a6a52", rng=rng, ragged=8.0)
    walls = _walls()
    walls.build(b)
    _terrain(b)
    _slabs(b)
    _stairs(b)
    _rails(b)
    _rooms(b, walls)
    wicks = _furnish(b, rng)
    chapel = _chapel(b)
    graves = _cemetery(b, rng)
    _taberna(b)
    _stables(b)
    _outside(b, rng)
    _rigs(b, wicks, chapel, graves)
    _meta(b)
    backdrop(b, "mesas", -10.0, rng, colours=["#5a3a4a", "#4a3242", "#6a4a52"], depth=200.0)
