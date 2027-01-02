"""The land round Jetway Terminal: the apron and the bank it stands on, the
control tower, Hangar One, the cargo yard, the forecourt, the palm garden
over arrivals' court, the plane-spotters' hill, the long-stay car park in
terraces -- and, past the fence, the runway and the hills.
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, carve, flight, ground, plate, rect, sign_decal, slab
from . import airport_things as ap
from . import furniture as fx
from .airport_kit import (ASPHALT, ASPHALT_DARK, BLACK2, C0, C1, CAB, CABC, CASES, CHROME, CREAM, DARK, GATES, GLASS,
                          GOLD2, GRASS, GRASS_DARK, HALF, HANGAR, L1, L2, LAMP, LEAD, ORANGE, ORANGE_DARK, P,
                          PALE, PINK, PIT, PIT_IN, RED, SHAFT, STAIR_X, STEEL, T, TOWER, TUN_DOWN, TUN_UP,
                          TUNNEL, TURQ, TURQ_DARK, UC, VAULT, VAULT_UP, VAULT_WAY, VIOLET, VIOLET_DARK, W,
                          WALNUT, WHITE, YELLOW, ZM, ZN, ZS, banister, bx, downlights, flap, glass_rail,
                          lettering, palm_tree, put, sign, stack, steps, unseen)
from .airport_jumbo import SILVER
from .catalogue import B, C, R, place, stamp
from .grounds import Layer, flat, skirt_ring, wall_with
from .rooms import openings, tiled, trim, window


# ================================================================ the ground
def terrain(b: ArenaArea, rng: random.Random) -> Layer:
    """The apron and everything under it left open; the landside, fourteen up."""
    ground(b, ASPHALT, soil="#4a4250", material="",
           holes=[TUNNEL, VAULT, VAULT_WAY, VAULT_UP])
    # the apron carries on over the tunnel and the vault, thinner
    plate(b, carve(TUNNEL, [TUN_DOWN, TUN_UP]), 0.0, -UC, ASPHALT, studs=True)
    for r in (VAULT, VAULT_WAY):
        slab(b, r, 0.0, -UC, ASPHALT, studs=True)
    m = b.margin
    hx, hz = HALF[0] + m, HALF[1] + m
    land = Layer(b, 0.0)
    for s in (-1, 1):
        lo, hi = sorted((s * STAIR_X[0], s * STAIR_X[1]))
        land.reserve(rect(lo, hi, ZM, 90.0))
        bx(b, lo, hi, 10.6, L1, ZM, 70.0, WHITE)           # the lintel over the foot of the stairs
    # the sunken lounge, two steps down into the hall's floor
    land.lay(PIT_IN, L1 - 2.4, ORANGE_DARK)
    land.lay(PIT, L1 - 1.2, WALNUT)
    land.lay(rect(-W, W, ZM, ZS), L1, PALE)
    # the kerb, the road, the island in it
    land.lay(rect(-150.0, 150.0, ZS, 134.0), L1, "#c8c2cc", studs=True)
    land.lay(rect(-30.0, 30.0, 146.0, 158.0), L1 + 0.4, GRASS, studs=True, material="grass")
    land.lay(rect(-34.0, 34.0, 142.0, 160.0), L1, "#c8c2cc", studs=True)
    land.lay(rect(-150.0, 150.0, 134.0, 152.0), L1 - 0.6, ASPHALT, studs=True)
    land.lay(rect(-150.0, 150.0, 152.0, hz), L1, "#c8c2cc", studs=True)
    return land


def flanks(b: ArenaArea, land: Layer, rng: random.Random) -> None:
    """West, the palm garden over arrivals' court and the plane-spotters'
    hill; east, the long-stay car park going down to the apron in terraces."""
    m = b.margin
    hx, hz = HALF[0] + m, HALF[1] + m
    # ---- the garden: lawns either side of a path to the great steps
    land.lay(rect(-148.0, -132.0, 92.0, 114.0), L1 + 0.8, GRASS, studs=True, material="grass")
    land.lay(rect(-126.0, -114.0, 92.0, 114.0), L1 + 0.8, GRASS, studs=True, material="grass")
    land.lay(rect(-150.0, -W, ZM, ZS), L1, "#d8d0c8", studs=True)
    flight(b, "z", 46.0, ZM, -146.0, -134.0, 0.0, L1, WHITE, fill=0.0, rise=1.0)
    for x in (-146.5, -133.5):
        for i in range(4):
            y = 14.0 - i * 3.5
            bx(b, x - 0.5, x + 0.5, 0.0, y + 2.6, 62.5 - i * 5.5, 68.0 - i * 5.5, WHITE)
            bx(b, x - 0.7, x + 0.7, y + 2.6, y + 2.9, 62.3 - i * 5.5, 68.0 - i * 5.5, ORANGE)
    # ---- the hill: tiers of turf, 22 at the top, down to the apron northward
    hill = [(rect(-hx, -162.0, 24.0, 54.0), 21.6), (rect(-hx, -158.0, 18.0, 60.0), 19.2),
            (rect(-hx, -154.0, 10.0, ZM), 16.8), (rect(-hx, -150.0, ZM, hz), L1),
            (rect(-hx, -150.0, -4.0, ZM), 14.4), (rect(-hx, -150.0, -16.0, -4.0), 12.0),
            (rect(-hx, -150.0, -26.0, -16.0), 9.6), (rect(-hx, -150.0, -36.0, -26.0), 7.2),
            (rect(-hx, -150.0, -45.0, -36.0), 4.8), (rect(-hx, -150.0, -53.0, -45.0), 2.4)]
    turf = Layer(b, 0.0)
    for i, (r, top) in enumerate(hill):
        turf.lay(r, top, GRASS if i % 2 else GRASS_DARK, studs=True, material="grass")
    # a step let into every tier, where the path goes up it
    for x0, x1, z, y in ((-176.0, -168.0, -53.0, 0.0), (-176.0, -168.0, -45.0, 2.4), (-176.0, -168.0, -36.0, 4.8),
                         (-176.0, -168.0, -26.0, 7.2), (-176.0, -168.0, -16.0, 9.6), (-176.0, -168.0, -4.0, 12.0),
                         (-176.0, -168.0, 10.0, 14.4), (-176.0, -168.0, 18.0, 16.8), (-176.0, -168.0, 24.0, 19.2)):
        bx(b, x0, x1, y, y + 1.2, z - 2.4, z, "#c8b48a", studs=True)
    for z, y in ((ZM, 14.0), (60.0, 16.8), (54.0, 19.2)):
        up = {14.0: 16.8, 16.8: 19.2, 19.2: 21.6}[y]
        bx(b, -176.0, -168.0, y, (y + up) / 2.0, z, z + 2.4, "#c8b48a", studs=True)
    # ---- the car park: three terraces down to the service road
    land.lay(rect(W, hx, 96.0, ZS), L1, ASPHALT_DARK, studs=True)
    land.lay(rect(150.0, hx, ZS, hz), L1, ASPHALT_DARK, studs=True)
    park = Layer(b, 0.0)
    park.reserve(rect(176.0, 188.0, 26.0, 96.0))
    park.reserve(rect(W + 1.0, W + 8.0, 40.0, 96.0))
    park.lay(rect(W, hx, 64.0, 96.0), 9.4, ASPHALT_DARK, studs=True)
    park.lay(rect(W, hx, 36.0, 64.0), 4.8, ASPHALT_DARK, studs=True)
    # the ramp the cars take, in shallow steps, and the footway beside the terminal
    flight(b, "z", 26.0, 96.0, 176.0, 188.0, 0.0, L1, "#6a6a7e", fill=0.0, rise=0.5)
    flight(b, "z", 40.0, 96.0, W + 1.0, W + 8.0, 0.0, L1, "#c8c2cc", fill=0.0, rise=0.7)


def edges(b: ArenaArea, rng: random.Random) -> None:
    """The edge of the place, which is only felt; the blast fence; and beyond
    it the runway, the lights and the hills."""
    m = b.margin
    hx, hz = HALF
    top = 96.0
    out = m - 0.5
    unseen(b, rect(-hx - out, -hx, -hz - out, hz + out), 0.0, top)
    unseen(b, rect(hx, hx + out, -hz - out, hz + out), 0.0, top)
    unseen(b, rect(-hx, hx, -hz - out, -hz), 0.0, top)
    unseen(b, rect(-hx, hx, hz, hz + out), 0.0, top)
    # the blast fence: slats leaning back against their posts, painted in turns
    n = 24
    for i in range(n):
        x0, x1 = -hx + 2 * hx * i / n, -hx + 2 * hx * (i + 1) / n
        c = ORANGE if i % 2 else WHITE
        for k in range(3):
            b.box([(x0 + x1) / 2.0, 1.4 + k * 2.0, -hz + 0.5 - k * 0.55], [x1 - x0 - 0.5, 1.9, 0.3], c,
                  r=[-0.42, 0.0, 0.0], collide=False)
        b.box([x0, 3.2, -hz - 0.4], [0.5, 6.4, 1.2], STEEL, material="metal")
    skirt_ring(b, "#4f9640")


# ================================================================ the tower
def tower(b: ArenaArea) -> None:
    """The control tower: the fire bay and the radar room at its foot, the
    briefing room over them, a stair winding up seven flights round its core,
    the glass cab with a gallery round it."""
    x0, x1, z0, z1 = TOWER
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    pale = "#efe9f2"
    west = [(-35.0, -20.0, -1.0, 11.4), (-9.0, 0.0, -1.0, 10.0), (-2.4, 6.4, L1, 23.6), (-34.0, -26.0, 17.0, 24.0),
            (-22.0, -14.0, 17.0, 24.0)]
    openings(b, "z", x0 + T / 2.0, T, z0, z1, 0.0, C1, pale, west)
    openings(b, "z", x1 - T / 2.0, T, z0, z1, 0.0, C1, pale,
             [(-30.0, -22.0, 17.0, 24.0), (-16.0, -8.0, 17.0, 24.0), (-30.0, -20.0, 4.0, 10.0)])
    openings(b, "x", z0 + T / 2.0, T, ix0, ix1, 0.0, C1, pale,
             [(152.0, 162.0, -1.0, 10.0), (132.0, 140.0, 17.0, 24.0), (146.0, 154.0, 17.0, 24.0)])
    openings(b, "x", z1 - T / 2.0, T, ix0, ix1, 0.0, C1, pale,
             [(140.0, 148.0, 17.0, 24.0), (154.0, 162.0, 17.0, 24.0), (131.0, 139.0, 4.0, 10.0)])
    for axis, at, out, wins in (("z", x0 + T / 2.0, -1, west[3:]),
                                ("z", x1 - T / 2.0, 1, [(-30.0, -22.0, 17.0, 24.0), (-16.0, -8.0, 17.0, 24.0),
                                                        (-30.0, -20.0, 4.0, 10.0)]),
                                ("x", z0 + T / 2.0, -1, [(132.0, 140.0, 17.0, 24.0), (146.0, 154.0, 17.0, 24.0)]),
                                ("x", z1 - T / 2.0, 1, [(140.0, 148.0, 17.0, 24.0), (154.0, 162.0, 17.0, 24.0),
                                                        (131.0, 139.0, 4.0, 10.0)])):
        for a, c, y0, y1 in wins:
            if axis == "z":
                bx(b, at - 0.12, at + 0.12, y0, y1, a, c, GLASS, material="glass", alpha=0.32)
            else:
                bx(b, a, c, y0, y1, at - 0.12, at + 0.12, GLASS, material="glass", alpha=0.32)
            window(b, axis, at, T, a, c, y0, y1, ORANGE, out=out)
    for a, c, y0, y1 in west[:2]:
        trim(b, "z", x0 + T / 2.0, T, a, c, 0.0, y1, RED if a < -30 else ORANGE, width=0.8)
    trim(b, "x", z0 + T / 2.0, T, 152.0, 162.0, 0.0, 10.0, ORANGE, width=0.8)
    # its floors: the ground's, the briefing room's (the stairs through it), the roof round the shaft
    up = rect(147.0, 169.0, 2.0, iz1)
    slab(b, rect(ix0, ix1, iz0, iz1), 0.4, 0.4, "#b8b0c4")
    plate(b, carve(rect(ix0, ix1, iz0, iz1), [up]), L1, L1 - C0, pale)
    plate(b, carve(rect(x0, x1, z0, z1), [SHAFT]), L2, L2 - C1, "#d8d2e0", studs=True)
    for r in (rect(x0, x1, z0, z0 + 0.8), rect(x0, x1, z1 - 0.8, z1), rect(x0, x0 + 0.8, z0 + 0.8, z1 - 0.8),
              rect(x1 - 0.8, x1, z0 + 0.8, z1 - 0.8)):
        slab(b, r, L2 + 2.0, 2.0, ORANGE)
    steps(b, "x", 147.0, 169.0, 2.4, iz1, 0.4, L1, "#c8c0d4", fill=0.4, nose=YELLOW)
    glass_rail(b, "x", 1.7, 147.0, 168.4, L1)
    glass_rail(b, "z", 146.7, 1.4, iz1, L1)
    # downstairs: the fire bay (west), the radar room (east), the stairs' end
    openings(b, "x", -14.0, P, ix0, ix1, 0.4, C0, pale, [(156.0, 163.0, 0.0, 9.6)])
    openings(b, "z", 150.0, P, iz0, -14.3, 0.4, C0, pale, [(-32.0, -25.0, 0.0, 9.6)])
    # ---- the shaft
    sx0, sx1, sz0, sz1 = SHAFT
    t = 1.0
    glass = [(-19.0, -11.0, 31.0 + 9.0 * k, 36.0 + 9.0 * k) for k in range(3)]
    foot = [(-24.6, -18.4, L1, 23.4)]
    openings(b, "z", sx0 + t / 2.0, t, sz0, sz1, L1, CAB - 1.0, WHITE, foot + glass)
    openings(b, "z", sx1 - t / 2.0, t, sz0, sz1, L1, CAB - 1.0, WHITE, glass)
    openings(b, "x", sz0 + t / 2.0, t, sx0 + t, sx1 - t, L1, CAB - 1.0, WHITE)
    openings(b, "x", sz1 - t / 2.0, t, sx0 + t, sx1 - t, L1, CAB - 1.0, WHITE)
    for x in (sx0 + t / 2.0, sx1 - t / 2.0):
        for a, c, y0, y1 in glass:
            bx(b, x - 0.1, x + 0.1, y0, y1, a, c, GLASS, material="glass", alpha=0.32)
            window(b, "z", x, t, a, c, y0, y1, ORANGE)
    trim(b, "z", sx0 + t / 2.0, t, -24.6, -18.4, L1, 23.4, ORANGE, width=0.5)
    for y in (32.0, 40.0, 48.0):
        for r in (rect(sx0 - 0.3, sx1 + 0.3, sz0 - 0.3, sz0), rect(sx0 - 0.3, sx1 + 0.3, sz1, sz1 + 0.3),
                  rect(sx0 - 0.3, sx0, sz0, sz1), rect(sx1, sx1 + 0.3, sz0, sz1)):
            slab(b, r, y, 1.2, ORANGE)
    # the winding stair: a landing in every corner, five steps between them
    cx0, cx1, cz0, cz1 = sx0 + 7.0, sx1 - 7.0, sz0 + 7.0, sz1 - 7.0      # the core
    bx(b, cx0, cx1, L1, CAB - 1.0, cz0, cz1, TURQ)
    corners = [rect(sx0 + t, cx0, sz0 + t, cz0), rect(sx0 + t, cx0, cz1, sz1 - t),
               rect(cx1, sx1 - t, cz1, sz1 - t), rect(cx1, sx1 - t, sz0 + t, cz0)]
    runs = [("z", cz0, cz1, sx0 + t, cx0), ("x", cx0, cx1, cz1, sz1 - t), ("z", cz1, cz0, cx1, sx1 - t),
            ("x", cx1, cx0, sz0 + t, cz0)]
    y = L1
    for k in range(7):
        axis, near, far, lo, hi = runs[k % 4]
        steps(b, axis, near, far, lo, hi, y, y + 6.0, "#e8a878" if k % 2 else "#f0c8a0", thick=1.4, solid_below=3.0,
              fill=y - 1.0 if k else L1, nose=YELLOW)
        y += 6.0
        if k < 6:
            slab(b, corners[(k + 1) % 4], y, 1.0, "#d8d0e0")
    _cab(b)
    # ---- the skybridge from the lounge
    ya, yb = -3.4, 7.4
    bx(b, W, x0, L1 - 1.4, L1, ya, yb, WHITE)
    tiled(b, rect(W, x0, ya + 0.8, yb - 0.8), L1, "#e88a4a", "airport_carpet", 11.0)
    bx(b, W, x0, 24.6, 25.6, ya - 0.4, yb + 0.4, WHITE)
    for z in (ya + 0.3, yb - 0.3):
        bx(b, W, x0, L1, L1 + 1.0, z - 0.3, z + 0.3, ORANGE)
        bx(b, W, x0, L1 + 1.0, 24.6, z - 0.1, z + 0.1, GLASS, material="glass", alpha=0.28)
        for x in (W + 4.0, W + 8.0, W + 12.0):
            bx(b, x - 0.2, x + 0.2, L1 + 1.0, 24.6, z - 0.25, z + 0.25, WHITE)
    for x in (W - T / 2.0, x0 + T / 2.0):
        trim(b, "z", x, T, -2.4, 6.4, L1, 23.6, ORANGE, width=0.5)
    put(b, L1, [("viewer", 114.0, -1.8, 2), ("palm", 122.6, 5.4), ("seat", 117.4, 5.4, 2)])


CAB_IN = rect(135.0, 167.0, -31.0, 1.0)
GALLERY = rect(129.0, 173.0, -37.0, 7.0)


def _cab(b: ArenaArea) -> None:
    """The cab: a floor wider than its shaft on a flared collar, eight-sided
    to look at, glass all round, a gallery outside."""
    sx0, sx1, sz0, sz1 = SHAFT
    cx, cz = (sx0 + sx1) / 2.0, (sz0 + sz1) / 2.0
    for i, by in enumerate((2.4, 5.0, 8.0)):
        slab(b, rect(sx0 - by, sx1 + by, sz0 - by, sz1 + by), CAB - 4.2 + 1.1 * i, 1.1, WHITE if i % 2 else ORANGE)
    # the floor, open where the last flight comes up (the shaft's north-east corner on to its south-east)
    hole = rect(sx1 - 7.0, sx1 - 1.0, sz0 + 1.0, sz1 - 7.0)
    plate(b, carve(GALLERY, [hole]), CAB, 1.0, "#d8d2e0")
    x0, x1, z0, z1 = CAB_IN
    for piece in carve(CAB_IN, [rect(hole[0] - 0.4, hole[1] + 0.4, hole[2] - 0.4, hole[3] + 0.4)]):
        tiled(b, piece, CAB, TURQ, "airport_boomerang", 12.0)
    # sills, posts and glass; one door each way out to the gallery
    for axis, at, lo, hi, door in (("x", z0, x0, x1, (147.0, 155.0)), ("x", z1, x0, x1, (147.0, 155.0)),
                                   ("z", x0, z0, z1, None), ("z", x1, z0, z1, None)):
        cuts = [lo, lo + 6.0, door[0], door[1], hi - 6.0, hi] if door else [lo, lo + 8.0, lo + 16.0, hi - 8.0, hi]
        for a, c in zip(cuts, cuts[1:]):
            is_door = door is not None and (a, c) == door
            if axis == "x":
                if not is_door:
                    bx(b, a, c, CAB, CAB + 2.6, at - 0.4, at + 0.4, WHITE)
                bx(b, a, c, CAB + (8.8 if is_door else 2.6), CABC, at - 0.1, at + 0.1, "#8ad8e0", material="glass",
                   alpha=0.26)
            else:
                bx(b, at - 0.4, at + 0.4, CAB, CAB + 2.6, a, c, WHITE)
                bx(b, at - 0.1, at + 0.1, CAB + 2.6, CABC, a, c, "#8ad8e0", material="glass", alpha=0.26)
        for u in cuts[1:-1]:
            if axis == "x":
                bx(b, u - 0.3, u + 0.3, CAB + (2.6 if u not in (door or ()) else 0.0), CABC, at - 0.35, at + 0.35, WHITE)
            else:
                bx(b, at - 0.35, at + 0.35, CAB + 2.6, CABC, u - 0.3, u + 0.3, WHITE)
    for x in (x0, x1):
        for z in (z0, z1):
            bx(b, x - 0.5, x + 0.5, CAB, CABC, z - 0.5, z + 0.5, WHITE)
    # the roof: a disc of steps with a red lamp under the radar's mast
    slab(b, rect(x0 - 3.0, x1 + 3.0, z0 - 3.0, z1 + 3.0), CABC + 1.0, 1.0, WHITE)
    slab(b, rect(x0 - 3.4, x1 + 3.4, z0 - 3.4, z1 + 3.4), CABC + 0.8, 0.5, ORANGE)
    slab(b, rect(x0 + 4.0, x1 - 4.0, z0 + 4.0, z1 - 4.0), CABC + 3.0, 2.0, WHITE)
    slab(b, rect(x0 + 10.0, x1 - 10.0, z0 + 10.0, z1 - 10.0), CABC + 5.0, 2.0, ORANGE)
    b.cyl([cx, CABC + 8.0, cz], [1.6, 6.0, 1.6], STEEL, material="metal")
    # the gallery's rail
    gx0, gx1, gz0, gz1 = GALLERY
    for z in (gz0 + 0.3, gz1 - 0.3):
        glass_rail(b, "x", z, gx0, gx1, CAB, cap=ORANGE)
    for x in (gx0 + 0.3, gx1 - 0.3):
        glass_rail(b, "z", x, gz0 + 0.6, gz1 - 0.6, CAB, cap=ORANGE)


# ================================================================ the hangar
def hangar(b: ArenaArea) -> None:
    """Hangar One: a barrel of a roof on steel ribs over the old trimotor, a
    gantry round two sides of it, workshops under the gantry."""
    x0, x1, z0, z1 = HANGAR
    t = 1.4
    sheet = "#8a5ab8"
    h = 30.0
    openings(b, "z", x0 + t / 2.0, t, z0, z1, 0.0, h, sheet, [(-120.0, -106.0, 18.0, 25.0)])
    openings(b, "z", x1 - t / 2.0, t, z0, z1, 0.0, h, sheet, [(-136.0, -108.0, -1.0, 22.0)])
    openings(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, 0.0, h, sheet,
             [(-166.0, -150.0, 18.0, 25.0), (-140.0, -124.0, 18.0, 25.0), (-114.0, -98.0, 18.0, 25.0)])
    openings(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, 0.0, h, sheet, [(-156.0, -120.0, -1.0, 24.0), (-176.0, -169.0, -1.0, 9.6)])
    for a, c in ((-166.0, -150.0), (-140.0, -124.0), (-114.0, -98.0)):
        bx(b, a, c, 18.0, 25.0, z0 + t / 2.0 - 0.1, z0 + t / 2.0 + 0.1, "#ffd8a0", material="glass", alpha=0.45)
    bx(b, x0 + t / 2.0 - 0.1, x0 + t / 2.0 + 0.1, 18.0, 25.0, -120.0, -106.0, "#ffd8a0", material="glass", alpha=0.45)
    # corrugation: a rib every five units outside
    for i in range(20):
        x = x0 + 2.5 + i * 5.0
        if not (-157.0 < x < -119.0 or -177.0 < x < -168.0):
            bx(b, x - 0.4, x + 0.4, 0.0, h, z1, z1 + 0.3, "#7a4aa8")
    for i in range(14):
        z = z0 + 2.5 + i * 5.0
        if not (-137.0 < z < -107.0):
            bx(b, x1, x1 + 0.3, 0.0, h, z - 0.4, z + 0.4, "#7a4aa8")
    # the doors, run back along their rails; HANGAR ONE over them
    bx(b, -157.4, -119.0, 24.0, 25.4, z1, z1 + 1.2, YELLOW)
    for xa, xb in ((-168.0, -157.0), (-119.0, -108.0)):
        bx(b, xa, xb, 0.4, 24.0, z1 + 0.5, z1 + 1.1, WHITE, decal="airport_doors")
    lettering(b, -138.0, 27.6, z1, ("HANGAR", "ONE"), 3.4, VIOLET_DARK, YELLOW, "z+")
    bx(b, x1, x1 + 1.2, 22.0, 23.4, -137.0, -107.0, YELLOW)
    # the roof: seven courses of a barrel along x
    zs = [z0 - 1.0, z0 + 6.0, z0 + 16.0, z0 + 28.0, z1 - 28.0, z1 - 16.0, z1 - 6.0, z1 + 1.0]
    ys = [30.0, 36.0, 41.0, 43.6, 43.6, 41.0, 36.0, 30.0]
    for (za, ya), (zb, yb) in zip(zip(zs, ys), zip(zs[1:], ys[1:])):
        ang = math.atan2(yb - ya, zb - za)
        b.box([(x0 + x1) / 2.0, (ya + yb) / 2.0 + 0.4, (za + zb) / 2.0],
              [x1 - x0 + 2.0, 0.8, math.hypot(zb - za, yb - ya) + 0.4], "#a878d0", r=[-ang, 0.0, 0.0], collide=False)
        unseen(b, rect(x0, x1, za, zb), min(ya, yb) + 0.4, min(ya, yb) + 1.0)
    for x in (x0 + t / 2.0, x1 - t / 2.0):
        for za, zb, y in ((z0 + 6.0, z1 - 6.0, 35.6), (z0 + 16.0, z1 - 16.0, 40.4), (z0 + 26.0, z1 - 26.0, 43.0)):
            bx(b, x - t / 2.0, x + t / 2.0, y - 5.6 if y < 40 else y - 4.8 if y < 42 else y - 2.6, y, za, zb, sheet)
    # ribs under it
    for x in (-166.0, -148.0, -130.0, -112.0, -94.0):
        for (za, ya), (zb, yb) in zip(zip(zs, ys), zip(zs[1:], ys[1:])):
            ang = math.atan2(yb - ya, zb - za)
            b.box([x, (ya + yb) / 2.0 - 0.7, (za + zb) / 2.0], [0.8, 1.2, math.hypot(zb - za, yb - ya) + 0.3], YELLOW,
                  r=[-ang, 0.0, 0.0], collide=False)
        for z in (z0 + t + 0.5, z1 - t - 0.5):
            if z > z1 - 4.0 and -157.0 < x < -119.0:
                bx(b, x - 0.5, x + 0.5, 25.4, 31.0, z - 0.5, z + 0.5, YELLOW)
            else:
                bx(b, x - 0.5, x + 0.5, 0.0, 31.0, z - 0.5, z + 0.5, YELLOW)
    # the floor, but for the way down to the tunnel
    inner = rect(x0 + t, x1 - t, z0 + t, z1 - t)
    for piece in carve(inner, [TUN_UP]):
        tiled(b, piece, 0.0, "#c8b8d8", "airport_slab", 20.0)
    # the gantry: along the west side and the north
    gy = 13.0
    west, north = rect(x0 + t, x0 + 10.0, z0 + t, z1 - 14.0), rect(x0 + 10.0, -108.0, z0 + t, z0 + 9.0)
    for r in (west, north):
        slab(b, r, gy, 0.8, "#6a7080", studs=True)
    glass_rail(b, "z", x0 + 9.8, z0 + 9.2, z1 - 14.0, gy, cap=YELLOW)
    glass_rail(b, "x", z0 + 8.8, x0 + 9.6, -108.0, gy, cap=YELLOW)
    steps(b, "x", -87.0, -108.0, z0 + t + 0.4, z0 + 8.4, 0.0, gy, STEEL, nose=YELLOW, sides=YELLOW)
    banister(b, "x", -88.6, -107.6, z0 + 8.2, 0.6, gy, YELLOW)
    steps(b, "x", x0 + 31.0, x0 + 10.0, z1 - 22.0, z1 - 14.6, 0.0, gy, STEEL, nose=YELLOW, sides=YELLOW)
    for z in (z1 - 21.8, z1 - 14.8):
        banister(b, "x", x0 + 29.4, x0 + 10.4, z, 0.6, gy, YELLOW)
    glass_rail(b, "x", z1 - 14.2, x0 + t, x0 + 10.0, gy, cap=YELLOW)
    for x in (-160.0, -146.0, -132.0, -118.0):
        b.cyl([x, (gy - 0.8) / 2.0, z0 + 8.4], [0.9, gy - 0.8, 0.9], YELLOW, material="metal")
    for z in (-130.0, -116.0, -102.0):
        b.cyl([x0 + 9.4, (gy - 0.8) / 2.0, z], [0.9, gy - 0.8, 0.9], YELLOW, material="metal")


# ================================================================ the tower's rooms
def _tender(b: ArenaArea, x: float, z: float, y: float) -> None:
    """The airport's fire engine, nose to the west: yellow, with a cannon on
    its roof it has always wanted to use."""
    bx(b, x - 8.0, x + 8.0, y + 1.1, y + 1.9, z - 2.9, z + 2.9, BLACK2)
    bx(b, x - 8.0, x - 3.4, y + 1.9, y + 7.2, z - 3.0, z + 3.0, YELLOW)
    bx(b, x - 8.12, x - 8.0, y + 4.2, y + 6.6, z - 2.6, z + 2.6, "#2c3a4a", collide=False)
    for s in (-1, 1):
        bx(b, x - 7.2, x - 4.2, y + 4.2, y + 6.6, *sorted((z + s * 3.0, z + s * 3.08)), "#2c3a4a", collide=False)
        bx(b, x - 8.2, x - 8.0, y + 2.3, y + 3.1, *sorted((z + s * 1.4, z + s * 2.5)), LAMP, material="neon", collide=False)
        for dx in (-5.6, 1.4, 5.0):
            b.cyl([x + dx, y + 1.3, z + s * 2.7], [2.6, 1.0, 2.6], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for i in range(3):
            bx(b, x - 2.6 + i * 3.4, x + 0.4 + i * 3.4, y + 2.4, y + 5.6, *sorted((z + s * 3.0, z + s * 3.1)), CHROME, material="metal", collide=False)
        bx(b, x - 3.0, x + 7.9, y + 5.9, y + 6.4, *sorted((z + s * 3.0, z + s * 3.1)), WHITE, collide=False)
    bx(b, x - 3.0, x + 8.0, y + 1.9, y + 6.8, z - 3.0, z + 3.0, YELLOW)
    bx(b, x - 7.0, x - 5.0, y + 7.2, y + 7.8, z - 2.2, z + 2.2, "#4a8aff", material="neon")
    bx(b, x - 2.0, x - 0.4, y + 6.8, y + 8.0, z - 0.8, z + 0.8, STEEL, material="metal")
    b.cyl([x - 3.4, y + 8.4, z], [0.9, 4.6, 0.9], RED, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for s in (-1, 1):
        bx(b, x + 0.6, x + 7.6, y + 6.8, y + 7.1, *sorted((z + s * 1.2, z + s * 1.5)), CHROME, material="metal")


def tower_things(b: ArenaArea) -> None:
    x0, x1, z0, z1 = TOWER
    ix0, ix1, iz0, iz1 = x0 + T, x1 - T, z0 + T, z1 - T
    g = 0.4
    # the fire bay: a floor of red tiles, racks, the crash tender asleep with its nose to the door
    _tender(b, 138.4, -27.4, g)
    tiled(b, rect(ix0, 149.7, iz0, -14.3), g, "#d86a5a", "airport_tiles", 12.0)
    tiled(b, rect(150.3, ix1, iz0, -14.3), g, "#5a6aa0", "airport_boomerang", 12.0)
    for piece in carve(rect(ix0, ix1, -13.7, iz1), [rect(146.8, 169.0, 2.2, iz1)]):
        tiled(b, piece, g, "#d8d0e8", "airport_terrazzo", 15.0)
    downlights(b, rect(ix0, ix1, iz0, 1.0), C0, 11.0)
    sign(b, 138.6, 11.4, -14.3, "z-", "FIRE BAY: MIND THE DOG", 14.0, 1.8, RED, YELLOW)
    put(b, g, [("hydrant", 128.8, -17.0), ("hose_reel", 134.0, -15.8, 2), ("fire_boots", 142.4, -15.6, 2), ("turnout_gear", 148.4, -18.4, 3),
               ("coiled_hose", 143.0, -35.0), ("fire_helmet", 146.8, -34.6), ("station_dog", 131.0, -34.0, 1), ("fire_axe", 148.2, -35.4),
               ("wheelie_bin", 128.6, -10.4, 1), ("chock", 136.6, -33.0), ])
    # the radar room: a table of green light, consoles, reels
    cx, cz = 159.6, -25.0
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 2.6, 8.0, "#3a4468"), B(0.0, 2.6, 0.0, 8.4, 0.4, 8.4, CHROME, m="metal"), C(0.0, 3.0, 0.0, 7.0, 0.1, 7.0, "#0a2a1a")], cx, cz, g)
    for i in range(3):
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 3.0, 2.0, "#6a7498"), B(0.0, 3.0, -0.5, 4.4, 3.4, 1.0, "#6a7498"), B(0.0, 3.6, 0.02, 3.4, 2.2, 0.06, "#1a3a2a", dec="airport_dials")], 153.4 + i * 5.4, -15.6, g, 2)
    sign(b, 158.0, 11.2, iz0, "z+", "RADAR: THAT ONE IS A PIGEON", 14.0, 1.6, "#3a4468", "#8affc8")
    put(b, g, [("bar_stool", 153.4, -18.4), ("bar_stool", 158.8, -18.4), ("water_cooler", 167.4, -16.2, 3), ("satellite_model", 166.6, -34.6, 3), ("flight_case", 165.6, -31.0, 3),
               ("payphone", 166.6, -11.8, 2), ("palm", 129.0, 6.6), ("seat", 133.0, 7.0, 2), ("mail_sack", 131.0, -4.0)])
    # upstairs: the weather office and the crew's briefing table
    for piece in carve(rect(ix0, ix1, iz0, iz1), [rect(146.4, 169.0, 1.4, iz1), SHAFT]):
        tiled(b, piece, L1, "#a8c8e8", "airport_boomerang", 13.0)
    downlights(b, rect(ix0, 139.0, iz0, iz1), C1, 9.0)
    downlights(b, rect(162.6, ix1, iz0, 0.0), C1, 9.0)
    stamp(b, fx.table(9.0, 5.0, top="#2a6a9a", legs=DARK), 133.4, -28.0, L1)
    flat(b, 139.94, 20.4, -8.6, 7.0, 6.0, "#ffffff", "airport_weather", "x-", 0.2, collide=False)
    sign(b, 139.9, 25.4, -21.4, "x-", "UP: 6 FLIGHTS AND A BIT", 7.0, 1.2, ORANGE)
    put(b, L1, [("globe", 128.8, -35.0), ("telescope", 129.0, -10.0, 3), ("model_plane", 131.0, -28.0, 0, 3.0), ("typewriter", 135.8, -28.0, 0, 3.0), ("dining_chair", 133.4, -23.6, 2), ("umbrella_stand", 128.6, -12.6), ("vending", 166.6, -35.0, 0), ("palm", 167.0, -6.0),
                ("seat", 167.0, -13.6, 3), ("flight_suit", 152.0, -35.8, 0), ("radio", 133.4, -28.0, 0, 3.0),
                ("golf_bag", 129.0, 7.8)])
    # the cab: a ring of consoles facing out, a kettle, a pair of binoculars
    x0, x1, z0, z1 = CAB_IN
    y = CAB
    for x, z, w, q in ((141.0, z0 + 2.4, 9.0, 2), (161.6, z0 + 2.4, 8.0, 2), (141.0, z1 - 2.4, 9.0, 0), (161.6, z1 - 2.4, 8.0, 0), (x0 + 2.4, -15.0, 12.0, 3)):
        stamp(b, [B(0.0, 0.0, 0.0, w, 2.8, 2.2, "#6a7498"), B(0.0, 2.8, 0.0, w, 0.2, 2.6, WALNUT), B(0.0, 2.2, -1.12, w - 0.8, 0.5, 0.06, "#1a3a2a", dec="airport_dials")], x, z, y, q)
    glass_rail(b, "z", 154.4, -25.4, -10.6, y, cap=YELLOW)
    glass_rail(b, "x", -10.6, 154.4, 161.4, y, cap=YELLOW)
    downlights(b, CAB_IN, CABC, 11.0, "#b8ffe0")
    put(b, y, [("bar_stool", 141.0, -25.0), ("bar_stool", 161.6, -5.6), ("bar_stool", 139.4, -15.0), ("coffee_pot", 139.0, z0 + 2.4, 0, 3.0), ("radio", 143.4, z0 + 2.4, 2, 3.0), ("viewer", 164.4, -20.0, 1),
               ("telescope", 142.6, -5.6, 0), ("wheelie_bin", 165.0, -26.0, 3), ("model_plane", 159.6, z1 - 2.4, 0, 3.0), ("megaphone", 164.0, z0 + 2.4, 2, 3.0), ("seat", 148.0, -20.0, 0), ])
    put(b, y, [("viewer", 131.6, -34.4, 2), ("viewer", 131.6, 4.4, 0), ("lawn_flamingo", 170.4, 4.6, 0)])


# ================================================================ in the hangar
def hangar_things(b: ArenaArea) -> None:
    """The old trimotor on its trestles, half its new paint on; benches, an
    engine on a stand, a paint store lined with lead."""
    x0, x1, z0, z1 = HANGAR
    # the plane: nose to the west, a corrugated tube, wings over it, three engines
    cx, cz, y = -140.0, -112.0, 3.4
    old, new = "#d8b888", ORANGE
    for xa, xb, w, y0, y1, c in ((-162.0, -158.0, 5.0, 4.4, 9.4, new), (-158.0, -140.0, 6.6, y, 11.2, new), (-140.0, -124.0, 6.6, y, 11.2, old),
                                 (-124.0, -114.0, 5.0, 4.2, 10.4, old), (-114.0, -106.4, 3.4, 5.4, 9.6, old)):
        bx(b, xa, xb, y0, y1, cz - w / 2.0, cz + w / 2.0, c)
    for i in range(5):
        for s in (-1, 1):
            bx(b, -155.4 + i * 5.6, -152.4 + i * 5.6, 7.4, 9.6, *sorted((cz + s * 3.3, cz + s * 3.36)), "#3a4a6a", collide=False)
    for i in range(9):
        for s in (-1, 1):
            bx(b, -157.6 + i * 3.7, -157.2 + i * 3.7, y + 0.1, 11.1, *sorted((cz + s * 3.3, cz + s * 3.42)), "#c8501a" if -157.6 + i * 3.7 < -140 else "#c0a070", collide=False)
    # the wing across the top of it, two engines under that, one in the nose
    bx(b, -153.0, -142.6, 11.2, 12.4, cz - 27.0, cz + 27.0, new)
    for s in (-1, 1):
        bx(b, -153.4, -142.2, 11.6, 12.1, *sorted((cz + s * 20.0, cz + s * 27.4)), YELLOW, collide=False)
        b.cyl([-153.6, 9.0, cz + s * 11.0], [4.2, 4.6, 4.2], STEEL, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        unseen(b, rect(-155.8, -151.4, cz + s * 11.0 - 1.8, cz + s * 11.0 + 1.8), 7.2, 11.0)
        for xx in (-151.0, -145.0):
            bx(b, xx - 0.25, xx + 0.25, 10.4, 11.3, cz + s * 11.0 - 0.3, cz + s * 11.0 + 0.3, STEEL)
        bx(b, -114.0, -108.0, 8.6, 9.2, *sorted((cz + s * 1.7, cz + s * 10.0)), old)
        b.cyl([-150.0, 2.0, cz + s * 5.4], [4.0, 1.4, 4.0], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        unseen(b, rect(-151.8, -148.2, cz + s * 5.4 - 0.7, cz + s * 5.4 + 0.7), 0.0, 3.8)
        bx(b, -150.3, -149.7, 3.0, 11.2, cz + s * 4.9 - 0.3, cz + s * 4.9 + 0.3, STEEL)
    b.cyl([-162.6, 7.0, cz], [4.4, 2.0, 4.4], STEEL, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, -112.0, -107.0, 9.6, 16.0, cz - 0.3, cz + 0.3, YELLOW)
    bx(b, -107.6, -106.0, 0.0, 5.4, cz - 0.6, cz + 0.6, STEEL)
    # (they have got as far as the third letter)
    lettering(b, -149.4, 5.4, cz + 3.3, ("MAR",), 1.9, WHITE, ORANGE_DARK, "z+", wide=10.2)
    # staging either side: planks on trestles, seven up, a stair to each
    for s in (-1, 1):
        za, zb = sorted((cz + s * 5.4, cz + s * 11.8))
        if s < 0:
            zb = cz - 6.0
        bx(b, -140.0, -118.0, 6.4, 7.0, za, zb, "#b8874a", studs=True)
        for x in (-139.4, -129.0, -118.6):
            for z in (za + 0.4, zb - 0.4):
                bx(b, x - 0.3, x + 0.3, 0.0, 6.4, z - 0.3, z + 0.3, YELLOW)
        steps(b, "x", -107.0, -118.0, za + 0.2, zb - 0.2, 0.0, 7.0, "#b8874a", rise=1.2, solid_below=3.0, nose=YELLOW)
    # the benches and the engine that is being thought about
    stamp(b, fx.table(18.0, 3.4, top="#8a6a44", legs=DARK), -152.0, z0 + 3.6, 0.0)
    stamp(b, fx.shelf_unit(12.0, 2, d=2.2, colour=STEEL), -128.0, z0 + 2.8, 0.0)
    b.cyl([-90.0, 5.4, -128.0], [6.0, 7.0, 6.0], STEEL, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([-93.8, 5.4, -128.0], [6.6, 1.0, 6.6], ORANGE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    unseen(b, rect(-94.0, -86.4, -130.6, -125.4), 2.8, 8.0)
    for x in (-92.6, -87.6):
        bx(b, x - 0.4, x + 0.4, 0.0, 3.4, -130.4, -125.6, YELLOW)
    # the paint store: lead walls, tins to the ceiling
    px0, px1, pz0, pz1 = x0 + 1.4, x0 + 13.0, z1 - 13.0, z1 - 1.4
    bx(b, px0, px1, 0.0, 10.0, pz0, pz0 + 1.0, LEAD)
    openings(b, "z", px1 - 0.5, 1.0, pz0 + 1.0, pz1, 0.0, 10.0, LEAD, [(pz0 + 3.0, pz0 + 9.4, 0.0, 8.8)])
    slab(b, rect(px0, px1 + 0.4, pz0 - 0.4, pz1), 10.8, 0.8, "#4a5060")
    trim(b, "z", px1 - 0.5, 1.0, pz0 + 3.0, pz0 + 9.4, 0.0, 8.8, YELLOW, width=0.4)
    flat(b, px1, 9.8, pz0 + 6.2, 8.0, 0.8, YELLOW, sign_decal("LEAD PAINT. LEAD STORE.", YELLOW, DARK, 10.0), "x+", 0.14, collide=False)
    b.cyl([px0 + 5.0, 9.9, pz0 + 6.0], [2.4, 0.24, 2.4], "#ff8a7a", material="neon", collide=False)
    stamp(b, fx.shelf_unit(8.0, 2, d=2.0, colour=STEEL), px0 + 1.2, pz0 + 6.0, 0.0, 1)
    tops = fx.shelf_tops(2)
    for z, k in ((pz0 + 3.6, 0), (pz0 + 6.0, 0), (pz0 + 8.6, 0), (pz0 + 4.4, 1), (pz0 + 7.6, 1)):
        place(b, "paint_can", px0 + 1.2, z, tops[k], 1)
    g = 0.0
    put(b, g, [("paint_can", -137.0, -100.0), ("paint_can", -121.0, -124.6), ("step_ladder", -162.0, -104.6, 1), ("toolbox", -158.0, z0 + 3.6, 0, 3.0),
               ("model_plane", -152.6, z0 + 3.6, 1, 3.0), ("spare_tyre", -170.0, -100.0, 0, 1.0), ("fuel_can", -165.0, -118.0),
               ("chock", -153.6, -106.6, 0), ("wand", -118.0, -84.0), ("bag_trolley", -100.0, -140.6, 1), ("flight_case", -84.0, -134.0, 3),
               ("wheelie_bin", -83.4, -104.6, 3), ("gas_pump", -172.0, -126.0, 1), ("traffic_cone", -114.0, -96.0), ("milk_churn", -128.0, z0 + 2.8, 0, tops[1]),
               ("coiled_hose", -98.0, -124.0), ("armchair", -103.0, -144.4, 0), ])
    put(b, 7.0, [("paint_can", -136.0, cz + 9.0), ("paint_can", -124.0, cz - 9.0), ("bag_trolley", -121.0, cz + 8.4, 1)])
    put(b, 13.0, [("flight_case", x0 + 4.0, -140.0, 1), ("model_plane", x0 + 4.0, -118.0), ("trunk", -150.0, z0 + 4.4, 0), ("cello", -138.0, z0 + 3.0, 0), ("mail_sack", -122.0, z0 + 4.0), ("viewer", x0 + 5.0, -98.0, 1)])


# ================================================================ out on the apron
def apron(b: ArenaArea, rng: random.Random) -> None:
    """Concrete, paint and puddles; the trucks that feed a jumbo; islands of
    kerb with lamps on."""
    for r in (rect(-78.0, 124.0, -160.0, -146.0), rect(-79.0, 124.0, -60.0, -50.0)):
        tiled(b, r, 0.0, "#6a687e", "airport_slab", 20.0)
    # the stand's paint: a lead-in line, stop bars, the safety line round the jumbo
    for x0, x1, z0, z1, c in ((-0.4, 0.4, -31.0, -10.0, YELLOW), (-5.0, 5.0, -36.0, -35.2, YELLOW)):
        slab(b, rect(x0, x1, z0, z1), 0.09, 0.07, c, collide=False)
    for s in (-1, 1):
        for z0, z1 in ((-46.0, -20.0), (-118.0, -106.0)):
            slab(b, rect(*sorted((s * 22.0, s * 22.6)), z0, z1), 0.09, 0.07, RED, collide=False)
    # islands with lamps on them, a kerb to sit on
    for x, z in ((-70.0, -128.0), (74.0, -128.0), (74.0, -66.0), (100.0, -30.0)):
        bx(b, x - 6.0, x + 6.0, 0.0, 1.0, z - 3.0, z + 3.0, "#b8b0c4", studs=True)
        bx(b, x - 6.3, x + 6.3, 0.0, 0.7, z - 3.3, z + 3.3, YELLOW)
        b.cyl([x, 11.0, z], [1.0, 20.0, 1.0], WHITE, material="metal")
        for dx in (-2.4, 2.4):
            b.box([x + dx, 20.8, z], [3.4, 1.0, 2.6], ORANGE)
            b.box([x + dx, 20.2, z], [2.8, 0.24, 2.0], LAMP, material="neon", collide=False)
        b.box([x, 20.8, z], [2.0, 0.5, 0.5], WHITE)
    # the catering truck, its box up at the jumbo's far door
    tx, tz = 23.0, -101.0
    bx(b, tx - 4.4, tx + 4.4, 1.0, 2.0, tz - 9.0, tz + 6.0, BLACK2)
    bx(b, tx - 4.4, tx + 4.4, 2.0, 7.6, tz - 14.4, tz - 9.0, TURQ)
    bx(b, tx - 3.8, tx + 3.8, 4.6, 7.0, tz - 14.5, tz - 14.4, "#2a3a4a", collide=False)
    bx(b, tx - 4.4, tx + 4.4, 7.0, 13.6, tz - 8.6, tz + 6.0, WHITE)
    bx(b, tx - 4.46, tx + 4.46, 9.0, 10.4, tz - 8.0, tz + 5.4, ORANGE)
    for s in (-1, 1):
        for a in (-0.72, 0.72):
            b.box([tx + s * 3.0, 4.6, tz - 1.4], [0.5, 0.6, 12.0], YELLOW, r=[a * 0.55, 0.0, 0.0], collide=False)
        for z in (tz - 11.6, tz - 5.0, tz + 3.6):
            b.cyl([tx + s * 3.6, 1.4, z], [2.8, 1.2, 2.8], "#1c1e24", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    unseen(b, rect(tx - 4.4, tx + 4.4, tz - 9.0, tz + 6.0), 2.0, 7.0)
    flat(b, tx + 4.4, 11.8, tz - 1.4, 11.0, 2.0, WHITE, sign_decal("CHICKEN OR CHICKEN", WHITE, ORANGE_DARK, 5.5), "x+", 0.1, collide=False)
    # the fuel bowser under the west wing, its hose
    fx0, fz = -46.0, -72.0
    b.cyl([fx0, 5.0, fz], [6.4, 15.0, 6.4], RED, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    unseen(b, rect(fx0 - 7.4, fx0 + 7.4, fz - 2.8, fz + 2.8), 2.0, 7.9)
    for dx in (-7.6, 7.6):
        b.cyl([fx0 + dx, 5.0, fz], [6.6, 0.4, 6.6], WHITE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(b, fx0 - 8.0, fx0 + 8.0, 1.2, 2.2, fz - 2.6, fz + 2.6, BLACK2)
    bx(b, fx0 - 13.4, fx0 - 8.2, 1.0, 7.0, fz - 3.0, fz + 3.0, WHITE)
    bx(b, fx0 - 13.5, fx0 - 13.4, 4.0, 6.4, fz - 2.5, fz + 2.5, "#2a3a4a", collide=False)
    flat(b, fx0, 5.0, fz + 3.16, 10.0, 1.2, WHITE, "", "z+", 0.08, collide=False)
    for dx in (-11.0, -4.0, 5.0):
        for s in (-1, 1):
            b.cyl([fx0 + dx, 1.4, fz + s * 2.6], [2.8, 1.1, 2.8], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the stand to the west: a little propeller plane at the foot of gate 13
    _puddlejumper(b, -76.0, -50.0)
    # the pushback tug at the nose, a follow-me car, dollies of containers
    stamp(b, ap.tug(WHITE), 0.0, -19.8, 0.0, 0)
    bx(b, -0.3, 0.3, 1.6, 2.0, -31.6, -23.6, YELLOW)
    fx1, fz1 = 60.0, -30.0
    bx(b, fx1 - 5.0, fx1 + 5.0, 1.0, 3.2, fz1 - 2.6, fz1 + 2.6, YELLOW)
    bx(b, fx1 - 3.0, fx1 + 2.0, 3.2, 5.2, fz1 - 2.3, fz1 + 2.3, "#3a4a5a")
    bx(b, fx1 - 3.2, fx1 + 2.2, 5.2, 5.5, fz1 - 2.5, fz1 + 2.5, BLACK2)
    flat(b, fx1 - 0.5, 6.4, fz1, 5.6, 1.6, BLACK2, sign_decal("FOLLOW ME?", BLACK2, YELLOW, 3.5), "z+", 0.3)
    flat(b, fx1 - 0.5, 6.4, fz1, 5.6, 1.6, BLACK2, sign_decal("FOLLOW ME?", BLACK2, YELLOW, 3.5), "z-", 0.3)
    for dx in (-3.2, 3.2):
        for s in (-1, 1):
            b.cyl([fx1 + dx, 1.1, fz1 + s * 2.4], [2.2, 0.8, 2.2], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for x, z, c, name in ((-20.0, -128.0, ORANGE, "ECHOES"), (-29.0, -128.0, TURQ, ""), (-20.0, -137.0, VIOLET, "SPARE SKY"), (48.0, -138.0, YELLOW, "ONE GLOVE"), (56.4, -138.0, ORANGE, "OTHER GLOVE")):
        stamp(b, ap.container(c, 7.4, 6.4, 6.0, name), x, z, 0.0)
    put(b, 0.0, [("chock", -3.6, -31.0, 1), ("chock", 9.8, -90.6, 1), ("traffic_cone", -14.0, -122.0), ("traffic_cone", 14.6, -58.0), ("traffic_cone", 40.6, -118.6),
                 ("traffic_cone", 30.0, -66.6), ("wand", -4.4, -14.6), ("wand", 26.0, -36.0), ("bag_trolley", 20.0, -28.0, 1),
                 ("case", 27.6, -22.0, 0), ("golf_bag", 44.0, -14.0), ("trunk", 42.0, -20.0, 1), ("flight_case", -26.0, -48.4, 0), ("fuel_can", -36.6, -76.6), ("toolbox", 26.6, -84.0), ("step_ladder", 33.6, -84.6), ("spare_tyre", 12.0, -80.6, 0, 1.0), ("meal_cart", 14.6, -108.0, 0), ("wheelie_bin", -72.0, -123.6, 0), ("mail_sack", 44.6, -70.0), ("life_vests", 47.6, -61.0), ("coiled_hose", -39.4, -66.8), ("fire_extinguisher", -30.0, -66.0),
                 ("belt_post", -84.0, -30.0, 0), ("cabin", -72.6, -36.4, 0), ("milk_churn", -26.0, -132.6), ("scales", 88.0, -11.0, 0), ])


def _puddlejumper(b: ArenaArea, x: float, z: float) -> None:
    """A stubby propeller plane, its door open and its step down (its
    propellers are a rig)."""
    for za, zb, w, y0, y1, c in ((z + 14.0, z + 11.6, 3.6, 4.6, 8.0, ORANGE), (z + 11.6, z - 4.0, 6.0, 3.4, 9.6, WHITE), (z - 4.0, z - 10.0, 4.6, 4.2, 9.4, WHITE), (z - 10.0, z - 15.0, 2.8, 5.4, 9.2, ORANGE)):
        bx(b, x - w / 2.0, x + w / 2.0, y0, y1, *sorted((za, zb)), c)
    bx(b, x - 3.05, x + 3.05, 6.0, 6.6, z - 3.8, z + 11.4, ORANGE, collide=False)
    for i in range(4):
        for s in (-1, 1):
            bx(b, *sorted((x + s * 3.0, x + s * 3.07)), 7.0, 8.6, z - 2.4 + i * 3.2, z - 0.6 + i * 3.2, "#3a4a6a", collide=False)
    bx(b, x - 2.6, x + 2.6, 7.6, 9.2, z + 11.6, z + 11.72, "#3a4a6a", collide=False)
    bx(b, x - 21.0, x + 21.0, 9.6, 10.6, z + 1.0, z + 7.6, WHITE)
    bx(b, x - 21.2, x - 16.0, 9.9, 10.3, z + 0.9, z + 7.7, ORANGE, collide=False)
    bx(b, x + 16.0, x + 21.2, 9.9, 10.3, z + 0.9, z + 7.7, ORANGE, collide=False)
    for s in (-1, 1):
        bx(b, x + s * 9.0 - 1.4, x + s * 9.0 + 1.4, 7.2, 9.6, z + 2.0, z + 9.4, ORANGE)
        bx(b, *sorted((x + s * 1.4, x + s * 8.0)), 7.8, 8.3, z - 14.6, z - 11.2, WHITE)
        b.cyl([x + s * 3.4, 1.2, z + 4.0], [2.4, 1.0, 2.4], "#1c1e24", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        bx(b, x + s * 3.0 - 0.3, x + s * 3.0 + 0.3, 1.2, 3.4, z + 3.7, z + 4.3, STEEL)
    bx(b, x - 0.3, x + 0.3, 9.2, 14.4, z - 15.0, z - 11.6, ORANGE)
    bx(b, x - 0.5, x + 0.5, 0.0, 5.4, z - 13.0, z - 12.0, STEEL)
    # gate 13's own stairs, down from the lounge
    a, c = GATES[0]
    bx(b, a - 0.4, c + 0.4, 12.8, L1, ZN - 5.0, ZN, WHITE)
    steps(b, "z", ZN - 27.0, ZN - 5.0, a + 0.4, c - 0.4, 0.0, L1, "#e8e2ee", solid_below=4.0, nose=YELLOW, sides=ORANGE)
    for xx in (a + 0.55, c - 0.55):
        banister(b, "z", ZN - 25.8, ZN - 5.4, xx, 0.6, L1, ORANGE)
    for xx in (a - 0.2, c + 0.2):
        glass_rail(b, "z", xx, ZN - 5.0, ZN - 0.8, L1)
    for zz in (ZN - 2.0, ZN - 9.0):
        for xx in (a - 0.4, c + 0.4):
            b.cyl([xx, (24.6 if zz > ZN - 5 else 24.6) / 2.0, zz], [0.7, 24.6, 0.7], WHITE, material="metal")
    bx(b, a - 1.4, c + 1.4, 24.6, 25.2, ZN - 14.0, ZN - 0.7, ORANGE)


def cargo(b: ArenaArea, rng: random.Random) -> None:
    """The cargo yard: containers two and three high with lanes between, a
    shed of racks open to the apron, and the crate the emu got out of."""
    for x, z, c, q, name, up in ((128.0, -66.0, ORANGE, 0, "BEES (ASLEEP)", 1), (128.0, -76.0, TURQ, 0, "ECHOES", 2), (141.0, -66.0, YELLOW, 0, "ONE GLOVE", 0), (141.0, -78.0, VIOLET, 0, "A PIANO", 1),
                                 (154.0, -70.0, ORANGE, 0, "SAND, LOOSE", 2), (154.0, -84.0, RED, 0, "OTHER GLOVE", 0), (167.0, -68.0, TURQ, 0, "SPARE SKY", 1), (167.0, -82.0, YELLOW, 0, "BAGPIPES", 0),
                                 (112.0, -72.0, VIOLET, 1, "SAND, LOOSE", 0), (112.0, -86.0, ORANGE, 1, "BEES (ASLEEP)", 1)):
        stamp(b, ap.container(c, 9.0, 6.6, 6.6, name), x, z, 0.0, q)
        for k in range(up):
            stamp(b, ap.container((TURQ, YELLOW, WHITE)[(int(x) + k) % 3], 9.0, 6.6, 6.6, ""), x + (0.8 if k % 2 else -0.6), z, 6.6 * (k + 1), q)
    # the shed: a lean-to roof on posts, racks, a counter with a bell
    x0, x1, z0, z1 = 116.0, 184.0, -148.0, -104.0
    slab(b, rect(x0, x1, z0, z1), 1.2, 1.2, "#8a86a0", studs=True)
    flight(b, "z", z1 + 2.4, z1, 130.0, 142.0, 0.0, 1.2, "#b8b0c4", fill=0.0)
    flight(b, "z", z1 + 2.4, z1, 160.0, 172.0, 0.0, 1.2, "#b8b0c4", fill=0.0)
    flight(b, "x", x0 - 2.4, x0, -132.0, -122.0, 0.0, 1.2, "#b8b0c4", fill=0.0)
    bx(b, x0, x1, 1.2, 17.0, z0, z0 + 1.2, "#c86a3a")
    bx(b, x1 - 1.2, x1, 1.2, 17.0, z0 + 1.2, z1, "#c86a3a")
    for x in (x0 + 1.0, 133.0, 150.0, 167.0):
        for z in (z1 - 1.0, -126.0):
            bx(b, x - 0.6, x + 0.6, 1.2, 17.0 if z > -110 else 18.8, z - 0.6, z + 0.6, YELLOW)
    ang = math.atan2(4.0, z1 - z0 + 4.0)
    b.box([(x0 + x1) / 2.0, 19.0, (z0 + z1) / 2.0 + 1.0], [x1 - x0 + 4.0, 0.7, math.hypot(z1 - z0 + 4.0, 4.0)], TURQ_DARK, r=[ang, 0.0, 0.0], collide=False)
    unseen(b, rect(x0, x1, z0, -126.0), 18.8, 19.8)
    unseen(b, rect(x0, x1, -126.0, z1), 17.0, 18.0)
    for i, ch in enumerate("CARGO"):
        flat(b, 142.8 + 3.6 * i, 15.2, z1 + 0.3, 3.3, 3.8, DARK, flap(ch), "z+", 0.16, collide=False)
    bx(b, 140.0, 160.0, 13.0, 17.4, z1 - 0.3, z1 + 0.3, ORANGE)
    for x in (126.0, 142.0, 158.0, 174.0):
        stamp(b, fx.shelf_unit(11.0, 3, d=3.4, colour=ORANGE, gap=4.0), x, z0 + 3.2, 1.2)
        for k in range(1, 4):
            for i, dx in enumerate((-3.6, 0.0, 3.6)):
                s = 2.0 + ((i * 3 + k * 5 + int(x)) % 4) * 0.35
                bx(b, x + dx - s / 2.0, x + dx + s / 2.0, 1.5 + k * 4.0, 1.5 + k * 4.0 + s * 0.9, z0 + 2.0, z0 + 4.4,
                   CASES[(i + k * 2 + int(x)) % len(CASES)], decal="airport_case")
    stack(b, rect(120.0, 133.0, -120.0, -115.0), 1.2, 5.4, 41)
    stack(b, rect(176.0, 181.6, -136.0, -118.0), 1.2, 6.2, 42)
    # the emu's crate, burst open
    ex, ez = 150.0, -116.0
    bx(b, ex - 4.0, ex + 4.0, 1.2, 1.7, ez - 3.4, ez + 3.4, WALNUT)
    bx(b, ex - 4.0, ex - 3.6, 1.7, 9.0, ez - 3.4, ez + 3.4, "#b8874a", decal="planks")
    bx(b, ex + 3.6, ex + 4.0, 1.7, 9.0, ez - 3.4, ez + 3.4, "#b8874a", decal="planks")
    bx(b, ex - 3.6, ex + 3.6, 1.7, 9.0, ez - 3.4, ez - 3.0, "#b8874a")
    bx(b, ex - 4.2, ex + 4.2, 9.0, 9.4, ez - 3.6, ez + 3.6, WALNUT)
    flat(b, ex - 4.0, 5.4, ez, 4.6, 2.4, "#e8d8a8", sign_decal("LIVE EMU (EMPTY)", "#e8d8a8", BLACK2, 1.9), "x-", 0.1, collide=False)
    b.box([ex + 1.4, 1.9, ez + 6.6], [6.8, 0.3, 6.6], "#b8874a", r=[0.0, 0.34, 0.0], collide=False)
    put(b, 1.2, [("emu_crate", 163.6, -114.0, 0), ("emu_crate", 167.6, -117.6, 1), ("trunk", 137.6, -110.0, 0), ("flight_case", 124.0, -108.0, 1), ("mail_sack", 170.0, -140.0), ("flight_case", 172.4, -133.4, 0), ("mail_sack", 172.4, -141.4, 1),
                 ("scales", 156.6, -108.0, 0), ("bag_trolley", 146.0, -108.4, 1), ("golf_bag", 135.0, -140.4), ("cello", 150.0, -140.6), ("surfboard", 166.0, -140.0), ("cat_carrier", 154.6, -124.0),
                 ("hay_bale", 143.0, -122.0, 0), ("hay_bale", 143.0, -122.0, 0, 2.0), ("toolbox", 134.0, -128.0), ])
    put(b, 0.0, [("wheelie_bin", 134.6, -60.0, 0), ("traffic_cone", 120.6, -62.0), ("chock", 160.6, -76.0, 1), ("flight_case", 134.6, -86.0, 0), ("trunk", 160.6, -62.0, 0), ("wand", 121.0, -92.0), ("bag_trolley", 147.6, -72.0, 0),
                 ("fuel_can", 176.0, -90.0), ("spare_tyre", 178.0, -74.0), ("box_pallet", 100.0, -96.0), ])


def taxi(b, x: float, z: float, y: float, colour: str, along: str = "x") -> None:
    """A round-shouldered cab with a lamp on its roof."""
    def box(cx, y0, y1, cz, sx, sz, c, **kw):
        if along == "x":
            bx(b, x + cx - sx / 2.0, x + cx + sx / 2.0, y + y0, y + y1, z + cz - sz / 2.0, z + cz + sz / 2.0, c, **kw)
        else:
            bx(b, x + cz - sz / 2.0, x + cz + sz / 2.0, y + y0, y + y1, z + cx - sx / 2.0, z + cx + sx / 2.0, c, **kw)
    box(0.0, 0.9, 3.0, 0.0, 12.0, 5.2, colour)
    box(-0.4, 3.0, 4.9, 0.0, 6.4, 4.6, "#2c3a4a")
    box(-0.4, 4.9, 5.4, 0.0, 6.0, 4.4, colour)
    box(-0.4, 5.4, 6.2, 0.0, 2.2, 0.9, "#fff0a8", material="neon", collide=False)
    box(0.0, 1.8, 2.3, 0.0, 12.1, 5.3, WHITE, collide=False)
    for s in (-1, 1):
        box(6.02, 1.8, 2.6, s * 1.7, 0.1, 1.0, LAMP, material="neon", collide=False)
        box(-6.02, 1.8, 2.5, s * 1.7, 0.1, 0.9, RED, material="neon", collide=False)
        for e in (-3.8, 3.8):
            r = [math.pi / 2.0, 0.0, 0.0] if along == "x" else [0.0, 0.0, math.pi / 2.0]
            p = [x + e, y + 1.15, z + s * 2.4] if along == "x" else [x + s * 2.4, y + 1.15, z + e]
            b.cyl(p, [2.3, 0.9, 2.3], "#1c1e24", r=r, collide=False)


def forecourt(b: ArenaArea, rng: random.Random) -> None:
    """The kerb: taxis under the canopy, porters' trolleys, the globe
    fountain on its island, the bus that never came, the motel over the road."""
    y = L1
    # kerb stones, a crossing, bays
    bx(b, -150.0, 150.0, y - 0.6, y + 0.05, 133.6, 134.1, YELLOW)
    for i in range(7):
        slab(b, rect(-9.4 + i * 2.8, -7.8 + i * 2.8, 134.4, 141.6), y - 0.54, 0.08, WHITE, collide=False)
    for x in range(-140, 141, 20):
        if abs(x) > 24:
            slab(b, rect(x - 3.0, x + 3.0, 142.9, 143.4), y - 0.54, 0.08, WHITE, collide=False)
    for x, c in ((-72.0, ORANGE), (-52.0, ORANGE), (38.0, YELLOW), (98.0, TURQ)):
        taxi(b, x, 138.0, y - 0.6, c)
    _bus(b, -112.0, 147.6, y - 0.6)
    for x in (-96.0, -80.0, -64.0, -32.0, -18.0, 18.0, 32.0, 64.0, 80.0, 96.0):
        b.cyl([x, y + 1.2, 132.6], [0.9, 2.4, 0.9], WHITE)
        b.cyl([x, y + 2.0, 132.6], [1.0, 0.4, 1.0], ORANGE)
    # the island: a round basin, the globe over it (turning: airport_globe), four jets
    b.cyl([0.0, y + 1.0, 152.0], [17.0, 1.4, 17.0], WHITE)
    b.cyl([0.0, y + 1.72, 152.0], [15.0, 0.1, 15.0], "#3a8ad0", material="glass", alpha=0.85, collide=False)
    b.cyl([0.0, y + 2.6, 152.0], [3.4, 2.4, 3.4], ORANGE)
    for x in (-24.0, 24.0):
        palm_tree(b, x, 152.0, y + 0.4, 16.0, seed=int(x))
        stamp(b, ap.planter(8.0, 2.4), x * 0.62, 156.4, y + 0.4)
    # palms and planters along the front; shelter, ticket machine, post box
    for i, x in enumerate((-104.0, -88.0, -70.0, 70.0, 88.0, 104.0)):
        stamp(b, ap.planter(9.0, 2.6), x, 120.6, y)
        if i % 2 == 0:
            palm_tree(b, x + 8.0, 122.0, y, 13.0, seed=i)
    for s in (-1, 1):
        stamp(b, ap.tandem(4, [ORANGE, TURQ]), s * 21.0, 121.6, y, 0)
    # the shelter
    for x in (-128.0, -112.0):
        bx(b, x - 0.3, x + 0.3, y, y + 9.4, 154.2, 154.8, STEEL)
    bx(b, -129.0, -111.0, y + 9.4, y + 10.0, 152.6, 158.6, TURQ)
    bx(b, -128.0, -112.0, y + 1.0, y + 8.6, 157.8, 158.1, GLASS, material="glass", alpha=0.35)
    stamp(b, fx.bench(9.0, wood=ORANGE, iron=STEEL), -120.0, 156.6, y, 2)
    flat(b, -120.0, y + 9.7, 152.6, 12.0, 1.0, TURQ, sign_decal("NEXT BUS: 1971", TURQ, "#ffffff", 12.0), "z-", 0.1, collide=False)
    put(b, y, [("bag_trolley", -18.0, 126.0, 1), ("bag_trolley", 16.0, 126.4, 1), ("bag_trolley", 60.0, 124.0, 1), ("case", -30.0, 124.0, 0), ("trunk", -33.4, 124.6, 0), ("cello", 34.0, 121.4, 0), ("cabin", 30.0, 127.0, 1),
               ("golf_bag", 44.6, 124.6), ("surfboard", -58.0, 120.8, 0), ("brolly", -40.0, 128.6), ("wheelie_bin", -54.0, 120.6), ("belt_post", -76.0, 130.0, 0),
               ("parking_meter", -92.0, 131.6), ("parking_meter", 84.0, 131.6), ("payphone", -44.0, 120.4), ("vanity", 26.0, 121.6), ("cat_carrier", -26.0, 121.0), ("seat", 80.0, 121.0), ("palm", -14.6, 119.8), ("mail_sack", 112.0, 122.0), ("hydrant", 66.0, 132.0), ("case", -124.0, 156.0, 0), ("vending", -108.6, 157.0, 2), ])


def _bus(b: ArenaArea, x: float, z: float, y: float) -> None:
    """The hotel's courtesy coach, waiting since before anybody asked."""
    bx(b, x - 15.0, x + 15.0, y + 1.0, y + 4.4, z - 3.6, z + 3.6, VIOLET)
    bx(b, x - 14.8, x + 14.8, y + 4.4, y + 7.6, z - 3.4, z + 3.4, "#2c3a4a")
    for i in range(6):
        bx(b, x - 14.9 + i * 5.92, x - 14.5 + i * 5.92, y + 4.4, y + 7.6, z - 3.5, z + 3.5, WHITE)
    bx(b, x - 15.0, x + 15.0, y + 7.6, y + 8.6, z - 3.6, z + 3.6, WHITE)
    bx(b, x - 15.06, x + 15.06, y + 3.0, y + 3.7, z - 3.66, z + 3.66, YELLOW, collide=False)
    flat(b, x, y + 2.2, z - 3.6, 16.0, 1.4, VIOLET, sign_decal("FLY-INN COURTESY COACH", VIOLET, YELLOW, 11.4), "z-", 0.1, collide=False)
    for dx in (-9.6, 9.6):
        for s in (-1, 1):
            b.cyl([x + dx, y + 1.4, z + s * 3.2], [2.8, 1.1, 2.8], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)


def garden(b: ArenaArea, rng: random.Random) -> None:
    """The palm garden, arrivals' court below it, and the plane-spotters'
    hill: chairs, flasks, a tent, a trig point, a bed sheet that says
    WELCOME HOME SUSAN."""
    y = L1
    for i, (x, z) in enumerate(((-143.0, 97.0), (-137.0, 108.0), (-122.0, 96.0), (-118.0, 109.0), (-114.0, 74.0), (-128.0, 80.0))):
        palm_tree(b, x, z, y + (0.8 if z > 92 else 0.0), 12.0 + (i % 3) * 2.0, seed=i + 9)
    for x, z in ((-140.0, 103.0), (-120.0, 102.4)):
        for _ in range(6):
            s = rng.uniform(0.7, 1.1)
            b.box([x + rng.uniform(-5, 5), y + 0.8 + s * 0.4, z + rng.uniform(-8, 8)], [s, s * 0.8, s], rng.choice((ORANGE, PINK, YELLOW, WHITE)), collide=False)
    for z, q in ((84.0, 1), (111.0, 1)):
        stamp(b, fx.bench(7.0, wood=ORANGE, iron=STEEL), -148.4, z, y, q)
    # a propeller on a plinth: the place's founder
    bx(b, -132.0, -126.0, y, y + 1.0, 84.0, 90.0, "#b8b0c4")
    bx(b, -130.4, -127.6, y + 1.0, y + 5.0, 85.6, 88.4, WHITE)
    b.cyl([-129.0, y + 7.4, 87.0], [1.4, 1.6, 1.4], GOLD2, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.box([-129.0, y + 7.4, 87.4], [9.0, 0.9, 0.3], GOLD2, r=[0.0, 0.0, 0.7], collide=False, material="metal")
    flat(b, -129.0, y + 3.0, 88.4, 2.5, 1.6, GOLD2, sign_decal("SHE CIRCLED BACK", GOLD2, DARK, 1.6), "z+", 0.08, collide=False)
    # arrivals' court: paving, a fountain of a duck pond, a bus stop that works
    tiled(b, rect(-149.4, -W - 0.2, 10.0, 46.0), 0.0, "#d8c8b8", "airport_terrazzo", 18.0)
    tiled(b, rect(-133.0, -W - 0.2, 46.0, ZM - 0.2), 0.0, "#d8c8b8", "airport_terrazzo", 18.0)
    for x0, x1, z0, z1 in ((-141.0, -125.0, 22.0, 23.2), (-141.0, -125.0, 32.8, 34.0), (-141.0, -139.8, 23.2, 32.8), (-126.2, -125.0, 23.2, 32.8)):
        bx(b, x0, x1, 0.0, 1.8, z0, z1, WHITE)
    bx(b, -139.8, -126.2, 0.0, 1.1, 23.2, 32.8, "#2a6ab0", studs=False)
    bx(b, -139.8, -126.2, 1.1, 1.3, 23.2, 32.8, "#4aa0e0", material="glass", alpha=0.6, collide=False)
    bx(b, -135.0, -131.0, 1.1, 2.4, 26.0, 30.0, "#b8b0c4")
    for x, z in ((-146.0, 14.0), (-114.0, 14.0), (-114.0, 40.0)):
        palm_tree(b, x, z, 0.0, 14.0, seed=int(x + z))
    stamp(b, ap.tandem(4, [TURQ, YELLOW]), -124.0, 64.0, 0.0, 2)
    put(b, y, [("viewer", -148.6, 74.0, 3), ("lawn_flamingo", -136.0, 98.0, 0, 0.8), ("garden_gnome", -144.4, 110.0, 1, 0.8), ("wheelbarrow", -112.6, 88.0, 0), ("wheelie_bin", -112.4, 115.6, 3), ("brolly", -128.0, 104.0), ("seat", -112.6, 80.0, 3)])
    put(b, 0.0, [("bag_trolley", -114.0, 46.6, 3), ("trunk", -128.6, 48.6, 0), ("cabin", -126.0, 48.8, 0), ("golf_bag", -146.6, 22.0), ("payphone", -148.0, 28.0, 1), ("rubber_duck", -129.0, 25.0, 1, 1.1), ("parking_meter", -122.0, 12.0), ])
    # ---- the hill
    top = 21.6
    b.box([-178.0, top + 1.6, 46.0], [2.0, 3.2, 2.0], "#e8e4dc")
    b.box([-178.0, top + 3.5, 46.0], [1.4, 0.6, 1.4], GOLD2)
    # the tent
    for s in (-1, 1):
        b.box([-168.0 + s * 1.9, top + 2.7, 33.0], [6.6, 0.3, 7.0], TURQ, r=[0.0, 0.0, -s * 0.96], collide=False)
    unseen(b, rect(-170.6, -165.4, 29.6, 36.4), top, top + 3.4)
    bx(b, -170.8, -165.2, top, top + 0.2, 29.4, 36.6, TURQ_DARK, collide=False)
    # the sheet between two poles
    for x in (-187.0, -172.0):
        b.cyl([x, top + 4.6, 25.6], [0.5, 9.2, 0.5], WALNUT)
    flat(b, -179.5, top + 6.8, 25.7, 14.4, 3.6, "#fbf6ea", sign_decal("WELCOME HOME SUSAN", "#fbf6ea", RED, 4.0), "z-", 0.12, collide=False)
    for x, z in ((-164.0, 45.0), (-164.0, 49.0), (-164.0, 41.0)):
        stamp(b, [B(0.0, 0.0, 0.0, 2.2, 1.3, 1.8, STEEL), R(0.0, 1.3, 0.0, 2.3, 0.3, 2.0, "#3a7ad0"), R(0.0, 1.5, -0.95, 2.3, 2.0, 0.3, "#3a7ad0")], x, z, top, 1)
    for i, (x, z, yy) in enumerate(((-186.0, 90.0, 14.0), (-172.0, 104.0, 14.0), (-158.0, 88.0, 14.0), (-160.0, 124.0, 14.0), (-184.0, 128.0, 14.0), (-170.0, 146.0, 14.0), (-186.0, 0.0, 14.4), (-156.0, 2.0, 14.4), (-186.0, -22.0, 9.6),
                                    (-157.0, -31.0, 7.2), (-186.0, -48.0, 2.4))):
        b.tree(x, z, yy, 1.2 + (i % 3) * 0.2, leaf_c=("#3f9a48", "#55b45a", "#2f7a3e")[i % 3])
    put(b, top, [("telescope", -166.0, 28.0, 1), ("viewer", -175.0, 27.6, 2), ("radio", -172.0, 43.0), ("coffee_pot", -166.6, 47.0),
                 ("book_stack", -167.0, 42.6), ("model_plane", -174.0, 50.0), ("duffel", -172.6, 33.0, 1), ])
    put(b, 14.0, [("lawn_flamingo", -166.0, 84.0), ("beehive", -184.0, 108.0), ("garden_gnome", -164.0, 98.0), ("hay_bale", -160.0, 108.0), ("scarecrow", -174.0, 134.0),
                  ])
    put(b, 14.4, [("viewer", -153.0, 20.0, 1), ("brolly", -156.0, 40.0), ("trunk", -152.6, 54.0, 1)])
    put(b, 9.6, [("lawn_flamingo", -160.0, -21.0), ])
    put(b, 4.8, [("milk_churn", -164.0, -40.0), ])


def carpark(b: ArenaArea, rng: random.Random) -> None:
    """Long stay: three terraces of cars, some of them since 1968, a booth
    with a barrier, a caravan that has given up."""
    colours = ["#d8563a", "#3a8ab0", "#e8c23a", "#5a9a5a", "#c8c0b0", "#8a5ab0", "#e88ab0", "#4a4a5e"]
    def bay(x: float, z: float, y: float, i: int, old: bool = False) -> None:
        c = colours[i % len(colours)] if not old else "#8a8478"
        taxi_like(b, x, z, y, c, old)
    for x in (122.0, 134.0, 146.0, 158.0, 170.0, 182.0):
        slab(b, rect(x - 0.2, x + 0.2, 98.0, 110.0), L1 + 0.07, 0.05, WHITE, collide=False)
        if x < 176.0:
            slab(b, rect(x - 6.2, x - 5.8, 80.0, 92.0), 9.4 + 0.07, 0.05, WHITE, collide=False)
            slab(b, rect(x - 6.2, x - 5.8, 50.0, 62.0), 4.8 + 0.07, 0.05, WHITE, collide=False)
    for i, x in enumerate((128.0, 140.0, 164.0, 176.0)):
        bay(x, 104.0, L1, i)
    for i, x in enumerate((122.0, 146.0, 158.0, 170.0)):
        bay(x, 86.0, 9.4, i + 4, old=i == 1)
    for i, x in enumerate((134.0, 146.0, 170.0)):
        bay(x, 56.0, 4.8, i + 2, old=i != 1)
    # cobwebs on the one from 1968, a parking ticket the size of a towel
    for dx in (-3.6, 3.6):
        b.box([146.0 + dx * 0.5, 9.4 + 5.0, 86.0], [4.0, 0.06, 4.0], "#e8e8f0", r=[0.3, 0.4, 0.2 * dx], collide=False, alpha=0.45, decal="cobweb")
    # the retaining walls' lips, rails along the edges
    for z, y in ((ZS - 22.0, L1), (64.0, 9.4), (36.0, 4.8)):
        bx(b, W + 8.4, 175.6, y, y + 1.2, z, z + 0.8, WHITE)
        bx(b, W + 8.4, 175.6, y + 1.2, y + 1.6, z - 0.1, z + 0.9, YELLOW)
    # the booth and its barrier at the head of the ramp
    bx(b, 168.4, 174.0, L1, L1 + 1.0, 112.0, 118.0, "#b8b0c4")
    wall_with(b, "z", 168.9, 0.6, 112.4, 117.6, L1 + 1.0, L1 + 9.0, TURQ, (), [(113.4, 116.6, L1 + 4.0, L1 + 7.6)], out=-1)
    wall_with(b, "z", 173.5, 0.6, 112.4, 117.6, L1 + 1.0, L1 + 9.0, TURQ, (), [(113.4, 116.6, L1 + 4.0, L1 + 7.6)], out=1)
    for z in (112.7, 117.3):
        bx(b, 169.2, 173.2, L1 + 1.0, L1 + 9.0, z - 0.3, z + 0.3, TURQ)
    bx(b, 167.8, 174.6, L1 + 9.0, L1 + 9.6, 111.6, 118.4, ORANGE)
    flat(b, 171.2, L1 + 8.0, 118.0 - 0.4, 4.4, 1.2, YELLOW, sign_decal("1 HR: 40 / 1 YR: ASK", YELLOW, DARK, 3.6), "z+", 0.1, collide=False)
    b.box([181.0, L1 + 3.4, 97.0], [13.0, 0.5, 0.4], WHITE, r=[0.0, 0.0, 0.6], collide=False)
    bx(b, 174.6, 175.6, L1, L1 + 3.6, 96.4, 97.6, ORANGE)
    # the caravan on the lowest terrace, somebody's washing (a rig)
    bx(b, 150.0, 166.0, 4.8 + 1.2, 4.8 + 7.6, 41.0, 47.4, CREAM)
    bx(b, 149.94, 166.06, 4.8 + 3.4, 4.8 + 4.4, 40.94, 47.46, ORANGE, collide=False)
    for x in (153.0, 163.0):
        b.cyl([x, 4.8 + 1.0, 47.0], [2.0, 0.8, 2.0], "#1c1e24", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        bx(b, x - 1.4, x + 1.4, 4.8 + 4.8, 4.8 + 6.8, 47.4, 47.5, "#8ab0d0", collide=False)
    bx(b, 150.6, 151.4, 4.8, 4.8 + 1.2, 43.0, 45.4, STEEL)
    bx(b, 164.6, 165.4, 4.8, 4.8 + 1.2, 43.0, 45.4, STEEL)
    for x, z, y in ((186.0, 112.0, L1), (116.0, 112.0, L1)):
        stamp(b, fx.lamp_stand(12.0, colour=ORANGE), x, z, y)
    for x, z, y in ((166.0, 78.0, 9.4), (126.0, 44.0, 4.8)):
        stamp(b, fx.lamp_stand(12.0, colour=ORANGE), x, z, y)
    put(b, L1, [("parking_meter", 122.0, 111.0), ("parking_meter", 134.0, 111.0), ("wheelie_bin", 112.6, 116.0, 1), ("bag_trolley", 152.0, 106.0, 0), ("traffic_cone", 166.0, 110.6), ("cabin", 148.6, 100.0, 1), ])
    put(b, 9.4, [("parking_meter", 134.0, 93.6), ("trunk", 134.0, 82.0, 0), ("bag_trolley", 120.6, 70.0, 1), ("wheelie_bin", 172.6, 68.0, 3), ("surfboard", 140.0, 72.0, 0), ("beach_ball", 160.0, 74.0), ])
    put(b, 4.8, [("lawn_flamingo", 147.0, 40.0), ("lawn_flamingo", 168.6, 41.0), ("television", 157.6, 49.6, 0), ("fuel_can", 150.4, 51.0), ("armchair", 160.6, 50.4, 0), ("wheelie_bin", 172.4, 40.0, 3), ("garden_gnome", 146.6, 45.0), ("gas_pump", 119.6, 50.0, 1)])
    put(b, 0.0, [("traffic_cone", 128.0, 20.0), ("hydrant", 172.0, 14.0), ("wheelie_bin", 114.0, 30.6, 1), ("flight_case", 113.6, 14.0, 1), ("bag_trolley", 160.0, 20.0, 1), ("chock", 134.0, 26.0)])


def taxi_like(b, x: float, z: float, y: float, colour: str, old: bool) -> None:
    """A parked car, nose to the north."""
    bx(b, x - 2.6, x + 2.6, y + 0.9, y + 2.9, z - 5.6, z + 5.6, colour)
    bx(b, x - 2.3, x + 2.3, y + 2.9, y + 4.6, z - 2.6, z + 3.4, "#2c3a4a" if not old else "#5a5a5a")
    bx(b, x - 2.2, x + 2.2, y + 4.6, y + 5.0, z - 2.4, z + 3.2, colour)
    for s in (-1, 1):
        bx(b, x + s * 1.6 - 0.5, x + s * 1.6 + 0.5, y + 1.7, y + 2.4, z - 5.7, z - 5.6, LAMP if not old else "#6a6a60", collide=False)
        for e in (-3.6, 3.6):
            b.cyl([x + s * 2.3, y + (1.1 if not old else 0.7), z + e], [2.2, 0.9, 2.2 if not old else 2.0], "#1c1e24", r=[0.0, 0.0, math.pi / 2.0], collide=False)


# ================================================================ beyond the fence
def beyond(b: ArenaArea, rng: random.Random) -> None:
    """What you look at from the deck: the taxiway, the runway and its
    paint, the far lights of the city under violet hills, other piers of the
    same airline going off either side; over the road, the Fly-Inn Motel."""
    hx, hz = HALF
    # grass, taxiway, grass, runway
    for z0, z1, c, y in ((-208.0, -192.0, "#4c4a60", 0.06), (-292.0, -244.0, "#3c3a4e", 0.06)):
        slab(b, rect(-700.0, 700.0, z0, z1), y, 0.2, c, collide=False)
    for x in range(-680, 681, 40):
        slab(b, rect(x - 10.0, x + 10.0, -200.4, -199.6), 0.12, 0.08, YELLOW, collide=False)
        slab(b, rect(x - 13.0, x + 13.0, -268.8, -267.2), 0.12, 0.08, WHITE, collide=False)
    for k in range(8):
        slab(b, rect(-420.0, -380.0, -290.0 + k * 5.6, -287.0 + k * 5.6), 0.12, 0.08, WHITE, collide=False)
        slab(b, rect(380.0, 420.0, -290.0 + k * 5.6, -287.0 + k * 5.6), 0.12, 0.08, WHITE, collide=False)
    for z in (-242.6, -293.4):
        slab(b, rect(-700.0, 700.0, z - 0.5, z + 0.5), 0.1, 0.06, WHITE, collide=False)
    # the piers either side: long lit boxes with round ends, a tail at every gate
    for s in (-1, 1):
        px = s * 330.0
        b.box([px, 12.0, -20.0], [150.0, 26.0, 34.0], WHITE, collide=False)
        b.box([px, 16.0, -38.0 + 0.7], [148.0, 8.0, 0.4], "#ffd8a0", material="neon", collide=False)
        b.box([px, 26.0, -20.0], [156.0, 2.4, 40.0], ORANGE if s < 0 else TURQ, collide=False)
        b.cyl([px + s * 78.0, 13.0, -20.0], [44.0, 28.0, 44.0], WHITE, collide=False)
        b.cyl([px + s * 78.0, 18.0, -20.0], [44.6, 7.0, 44.6], "#ffd8a0", material="neon", collide=False)
        b.cyl([px + s * 78.0, 28.0, -20.0], [48.0, 2.4, 48.0], ORANGE if s < 0 else TURQ, collide=False)
        for i in range(4):
            x, z = px + s * (-60.0 + i * 36.0), -86.0
            c = (ORANGE, TURQ, VIOLET, YELLOW)[(i + (1 if s > 0 else 0)) % 4]
            b.box([x, 14.0, z], [12.0, 13.0, 70.0], WHITE, collide=False)
            b.box([x, 14.0, z], [12.2, 1.6, 68.0], c, collide=False)
            b.box([x, 34.0, z - 28.0], [1.2, 28.0, 14.0], c, r=[-0.4, 0.0, 0.0], collide=False)
            b.box([x, 10.0, z], [70.0, 1.4, 16.0], SILVER, collide=False)
            b.box([x, 5.0, z], [3.0, 8.0, 40.0], DARK, collide=False)
    # hills behind, two ranks of them, and the city's lights at their foot
    for rank, (d, h, c) in enumerate(((760.0, 90.0, "#6a4a9a"), (620.0, 52.0, "#4e3a82"))):
        for i in range(13):
            a = math.pi * (1.02 + 0.96 * i / 12.0)
            x, z = math.cos(a) * d * 1.25, math.sin(a) * d - 60.0
            w = rng.uniform(210.0, 300.0)
            hh = h * rng.uniform(0.7, 1.25)
            for t in range(3):
                ww = w * (1.0 - t * 0.27)
                b.box([x + rng.uniform(-8, 8), hh * (t + 0.5) / 3.0 - 2.0 - rank * 0.3 - i * 0.05, z], [ww, hh / 3.0 + 4.0, 60.0 - t * 9.0], c, collide=False)
    for i in range(40):
        x = rng.uniform(-560.0, 560.0)
        h = rng.uniform(16.0, 70.0) * (1.4 if abs(x) < 160 else 0.8)
        z = -520.0 - rng.uniform(0.0, 40.0)
        w = rng.uniform(16.0, 32.0)
        b.box([x, h / 2.0 - 2.0, z], [w, h + 4.0, 14.0], rng.choice(("#3e3072", "#4a3a86", "#352a62")), collide=False)
        b.box([x, h * 0.5, z + 7.1], [w * 0.8, h * 0.8, 0.2], rng.choice(("#ffd890", "#ffb86a", "#ffe8c0")), collide=False, decal="airport_city")
    # the road's other side: the Fly-Inn Motel, a pool sign, billboards, trees
    zf = hz + 16.0
    b.box([0.0, 14.0 + 7.0, zf + 11.0], [190.0, 14.0, 22.0], "#ff9ac0", collide=False)
    b.box([0.0, 14.0 + 14.4, zf + 10.0], [196.0, 0.9, 28.0], TURQ, collide=False)
    b.box([0.0, 14.0 + 7.0, zf - 2.0], [192.0, 0.7, 4.4], TURQ, collide=False)
    for i in range(12):
        x = -88.0 + i * 16.0
        for k in range(2):
            y = 14.0 + k * 7.3
            c = (ORANGE, YELLOW, TURQ, VIOLET)[(i + k) % 4]
            b.box([x, y + 2.8, zf - 0.06], [3.0, 5.6, 0.14], c, collide=False)
            lit = (i * 7 + k * 5) % 3 != 0
            b.box([x + 4.8, y + 3.6, zf - 0.06], [4.2, 3.0, 0.14], "#ffe0a0" if lit else "#3a3a5a", material="neon" if lit else "", collide=False)
        if i % 2 == 0:
            b.box([x - 3.0, 14.0 + 7.0, zf - 3.8], [0.4, 14.0, 0.4], WHITE, collide=False)
    b.box([0.0, 14.0 + 8.4, zf - 4.1], [192.0, 0.3, 0.2], WHITE, collide=False)
    # its sign on a mast: a neon plane landing on a bed (what lights is a rig, airport_motel)
    b.box([-66.0, 14.0 + 16.0, zf - 6.0], [2.0, 32.0, 2.0], WHITE, collide=False)
    b.box([-66.0, 14.0 + 30.0, zf - 6.6], [26.0, 11.0, 1.2], VIOLET_DARK, collide=False)
    for x, d in ((60.0, "airport_post_reef"), (104.0, "airport_post_moon"), (-124.0, "airport_post_paris")):
        b.box([x, 14.0 + 24.0, zf + 26.0], [28.0, 15.0, 1.0], WHITE, collide=False)
        b.box([x, 14.0 + 24.0, zf + 25.4], [26.6, 13.6, 0.24], "#ffffff", r=[0.0, math.pi, 0.0], decal=d, collide=False)
        for dx in (-10.0, 10.0):
            b.box([x + dx, 14.0 + 8.0, zf + 26.0], [1.0, 18.0, 1.0], STEEL, collide=False)
    b.box([0.0, 14.0 - 7.2, zf + 60.0], [2 * hx + 500.0, 14.0, 150.0], "#5a5872", collide=False)
    for i in range(20):
        x = -330.0 + i * 34.0 + rng.uniform(-6, 6)
        z = zf + rng.uniform(34.0, 70.0)
        h = rng.uniform(14.0, 24.0)
        b.box([x, 14.0 + h * 0.3, z], [2.0, h * 0.6, 2.0], "#7a4a2a", collide=False)
        b.box([x, 14.0 + h * 0.75, z], [h * 0.7, h * 0.6, h * 0.7], ("#2f6a3e", "#3f8a48", "#2a5a4a")[i % 3], collide=False)
        if i % 2:
            b.box([x, 14.0 + h * 1.15, z], [h * 0.42, h * 0.35, h * 0.42], "#55a45a", collide=False)
    # west and east: fields, a hedge, more trees
    for s in (-1, 1):
        for i in range(10):
            z = -150.0 + i * 34.0 + rng.uniform(-8, 8)
            x = s * (hx + 16.0 + rng.uniform(14.0, 60.0))
            h = rng.uniform(14.0, 26.0)
            b.box([x, h * 0.3, z], [2.0, h * 0.6 + 2.0, 2.0], "#7a4a2a", collide=False)
            b.box([x, h * 0.75, z], [h * 0.7, h * 0.6, h * 0.7], ("#2f6a3e", "#3f8a48", "#2a5a4a")[i % 3], collide=False)
            b.box([x, h * 1.15, z], [h * 0.42, h * 0.35, h * 0.42], ("#3f8a48", "#55a45a")[i % 2], collide=False)
