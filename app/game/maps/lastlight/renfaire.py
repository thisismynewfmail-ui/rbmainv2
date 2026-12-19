"""Harrowshire Faire -- the Renaissance faire on the hill farm, the last
afternoon of the season, October.

Layout (north is +z)::

   z +280 ....................... the wood ................................................
          THE GREENWOOD (oaks on     CASTLE HARROWSHIRE on its motte:        THE HUMAN CHESS
          their knolls, the archery  the facade, the towers, the royal       BOARD    THE MUD PIT
          butts, the fortune teller, balcony; scaffolding and the crew's     (the stage, the
          the pond and the sword in  yard behind it)                         bleachers)
          the stone, the trebuchet)                                 THE DRAGON FLOAT   THE STABLES
   z  +96 ======================= the King's Road =========================================
          THE BOOKBINDER  THE CHANDLER   THE ARMOURER |  THE DRUNKEN DRAGON (safe room) |
   z    0 ==== CHEAPSIDE ================== P ======= THE MARKET CROSS (the maypole) ===== THE JOUST LISTS
          THE APOTHECARY THE GLASSBLOWER U THE FORGE                                    (the royal box,
          the stocks, the dunk tank     D  the stalls       the kids' kingdom           the bleachers,
          the privies, the puppets      D  of Pudding Lane                              the pavilions)
   z -120 ======================= the King's Road ========================== the gate road ===
                                        THE PETTING ZOO, the pony ring      THE FAIRE GATE
   z -200 ................................................ the palisade ===== [ gate ] ======
                                                           THE PARKING FIELD (the shuttle)
   z -280

Everybody deploys in the Drunken Dragon, the faire's mead hall, on the north
side of the market cross with the maypole in front of its door.

What makes it this place:

* **The castle is a front.**  Castle Harrowshire looks the part from the
  market -- curtain wall, drum towers, the gatehouse with its portcullis and
  the royal balcony -- and it is plywood: round the back it is scaffolding,
  2x4 braces and the crew's yard.  The scaffolding deck behind the
  battlements is the best view in the faire.
* **The lists.**  The tournament field with its tilt, the royal box above the
  north stand and the bleachers along the south.  The lure is the heralds'
  fanfare in the royal box: sound it and the dead file onto the field for
  the joust -- between two stands full of guns.
* **Hill and hollow.**  The castle's motte in three tiers, the greenwood's
  knolls, the bleachers, the sunken mud pit, the dragon float you can climb
  to its head, the chessmen as cover, half-timbered lanes of shops and
  stalls under their bunting.
"""
from __future__ import annotations

import math
import random
from typing import List, Sequence, Tuple

from .kit import (
    CONCRETE, FLOOR, GLASS, STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces,
    barrel_spot, bench, boundary, building, car, carve, crate, deploy_pad, flight, gable, plate,
    rect, room_walls, sign_decal, slab, strip_light, supply_ammo, supply_med, threshold, wall,
    wall_sign, bus)
from ..relay.kit import board_letters, ellipse_rects, pine, tier_stack

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#3a7ad0", "horizon": "#dceaf2", "sun": [-0.55, 0.52, 0.42],
       "clouds": 0.6, "tint": "#fff0d6"}
AMBIENT = "#a09482"

# ----------------------------------------------------------------- palette
MEADOW = "#6a9a3a"
MEADOW_HI = "#78a842"
SOIL = "#5a4a32"
DIRT = "#b8925a"
DIRT_DARK = "#9a7848"
STONE = "#a8a69e"
STONE_DARK = "#8a8880"
PLASTER = "#efe4c8"
TIMBER = "#4a3222"
THATCH = "#c8a252"
HAY = "#e8c870"
SAND = "#d8c08a"
COBBLE = "#9a958a"
PLY = "#b0946a"
RED = "#c42b2a"
BLUE = "#2a5ab8"
GOLD = "#e8b83a"
GREEN = "#2a8a4a"
PURPLE = "#7a3aa8"
WHITE = "#f4f2ea"
BLACK = "#26242a"
AUTUMN = ("#d8742a", "#e8a83a", "#b83a2a", "#c8b03a", "#a85a2a")
MUD = "#5a4430"

# ------------------------------------------------------------------ places
PLAZA = rect(-36.0, 36.0, -40.0, 30.0)
PLAZA_Y = 1.0
MAYPOLE = (0.0, -6.0)
HALL = rect(-44.0, 44.0, 40.0, 80.0)
HALL_H = 15.0
GALLERY_Y = 9.0
MOTTE = (rect(-90.0, 90.0, 110.0, 210.0), rect(-78.0, 78.0, 118.0, 202.0), rect(-66.0, 66.0, 126.0, 194.0))
TOP = 12.0
FACADE_Z = (148.0, 152.0)
DECK = rect(-54.0, 54.0, 152.0, 160.0)
DECK_Y = 27.0
FIELD = rect(130.0, 250.0, -24.0, 24.0)
ROYAL = rect(150.0, 230.0, 30.0, 58.0)
ROYAL_BOX = rect(176.0, 204.0, 44.0, 58.0)
ROYAL_Y = 10.0
BLEACH = rect(140.0, 240.0, -58.0, -30.0)
STABLE = rect(200.0, 268.0, 72.0, 96.0)
PADDOCK = rect(200.0, 268.0, 100.0, 146.0)
CHESS = rect(114.0, 186.0, 166.0, 238.0)
MUDPIT = rect(208.0, 256.0, 182.0, 230.0)
FLOAT = rect(110.0, 126.0, 104.0, 144.0)
POND = rect(-252.0, -196.0, 118.0, 168.0)
ISLE = rect(-232.0, -216.0, 136.0, 150.0)
TREB = (-128.0, 224.0)
BROOK = rect(-196.0, -150.0, 140.0, 146.0)
GATE_X = (80.0, 104.0)
PALISADE_Z = -200.0
ZOO = rect(-60.0, 40.0, -196.0, -136.0)

# roads (dirt), the lanes (cobbled)
ROAD_N = rect(-128.0, 104.0, 86.0, 102.0)
ROAD_E = rect(84.0, 104.0, -200.0, 86.0)
ROAD_W = rect(-128.0, -112.0, -260.0, 86.0)
ROAD_S = rect(-112.0, 84.0, -124.0, -106.0)
CHEAPSIDE = rect(-270.0, -36.0, -8.0, 8.0)
LISTS_PATH = rect(36.0, 84.0, -8.0, 8.0)
LISTS_PATH2 = rect(104.0, 130.0, -8.0, 8.0)


def build(b: Area) -> None:
    rng = random.Random(0x7A1E)
    b.extra.update({"weather": "leaves", "accent": "#e8b83a"})
    s = Surfaces(b)
    _ground(b, s)
    boundary(b, 30.0, "#4a5a32", "#3a4a2a", rng, horizon="forest")
    _plaza(b, s)
    _hall(b, s)
    _castle(b, s)
    _lists(b, s)
    _stables(b, s)
    _chess(b, s)
    _mudpit(b, s)
    _dragon_float(b, s)
    _greenwood(b, s, rng)
    _market(b, s)
    _stalls(b, s)
    _green(b, s)
    _south(b, s)
    _gate(b, s)
    _roads(b, s)
    _bard_stage(b, s)
    _mead_tent(b, s)
    _beer_garden(b, s)
    _rides(b, s)
    _tiltyard(b, s)
    _harvest(b, s, rng)
    _witch(b, s)
    _postmill(b, s)
    _brook(b, s)
    _barrow(b, s)
    _gibbet(b, s)
    _tourney_camp(b, s)
    _crew_camp(b, s)
    _outside(b, s)
    _props(b, s, rng)
    _trees(b, s, rng)
    _rigs(b)
    _zombie_spawns(b)
    _meadows(b, s, rng)
    for x, z, name in ((0, 60, "the Drunken Dragon"), (0, -10, "the maypole"),
                       (0, 140, "Castle Harrowshire"), (0, 176, "the crew yard"),
                       (190, 0, "the joust lists"), (190, 50, "the royal box"),
                       (190, -44, "the bleachers"), (120, 0, "the red pavilion"),
                       (262, 0, "the blue pavilion"), (234, 84, "the stables"),
                       (150, 202, "the chess board"), (232, 206, "the mud pit"),
                       (118, 124, "the dragon float"), (-180, 230, "the archery butts"),
                       (-224, 143, "the sword in the stone"), (-170, 120, "the fortune teller"),
                       (-128, 224, "the trebuchet"), (-200, 0, "Cheapside"),
                       (-84, -30, "the forge"), (-88, 30, "the armourer"),
                       (-220, -30, "the apothecary"), (-120, -78, "Pudding Lane"),
                       (-200, -120, "the stocks"), (-232, -160, "the dunk tank"),
                       (-170, -186, "the privies"), (-10, -166, "the petting zoo"),
                       (-30, -76, "the kids' kingdom"), (92, -186, "the faire gate"),
                       (170, -240, "the parking field"), (-40, 236, "the greenwood"),
                       (-232, 67, "the Bard's Stage"), (-78, 66, "the mead tent"),
                       (65, 50, "the tavern garden"), (14, -76, "the Da Vinci wheel"),
                       (60, -52, "the carousel"), (165, 124, "the tiltyard"),
                       (158, -154, "the hay maze"), (236, -160, "the pumpkin patch"),
                       (-250, -68, "Mother Grimm's"), (-190, -240, "the windmill"),
                       (-166, 143, "the Black Knight's bridge"), (-128, 252, "the barrow")):
        b.landmark(float(x), float(z), name)
    b.camera(0.0, 30.0, -60.0, 0.0, 14.0, 80.0)
    b.camera(140.0, 24.0, -70.0, 200.0, 4.0, 10.0)
    b.camera(-266.0, 16.0, -2.0, -160.0, 8.0, 2.0)
    b.camera(-60.0, 34.0, 230.0, 0.0, 20.0, 150.0)


# ================================================================ helpers
def _beams(b: Area, area: Rect, y0: float, y1: float, sides=("x-", "x+", "z-", "z+"),
           every: float = 8.0, skip: Sequence[Tuple[str, float, float]] = ()) -> None:
    """Half-timbering: dark posts standing proud of a wall's face, a rail at
    the top; ``skip`` keeps them off doorways ((side, a, c))."""
    x0, x1, z0, z1 = area
    for side in sides:
        along_x = side in ("z-", "z+")
        lo, hi = (x0, x1) if along_x else (z0, z1)
        n = max(1, int(round((hi - lo) / every)))
        out = {"z-": z0 - 0.15, "z+": z1 + 0.15, "x-": x0 - 0.15, "x+": x1 + 0.15}[side]
        for k in range(n + 1):
            u = lo + (hi - lo) * k / n
            u = min(max(u, lo + 0.4), hi - 0.4)
            if any(sd == side and a - 0.6 < u < c + 0.6 for sd, a, c in skip):
                continue
            if along_x:
                b.box([u, (y0 + y1) / 2.0, out], [0.8, y1 - y0, 0.3], TIMBER)
            else:
                b.box([out, (y0 + y1) / 2.0, u], [0.3, y1 - y0, 0.8], TIMBER)
        if along_x:
            b.box([(lo + hi) / 2.0, y1 - 0.4, out], [hi - lo, 0.8, 0.32], TIMBER)
        else:
            b.box([out, y1 - 0.4, (lo + hi) / 2.0], [0.32, 0.8, hi - lo - 0.1], TIMBER)


def _braces(b: Area, area: Rect, y0: float, y1: float, side: str, n: int = 3) -> None:
    """The diagonal timbers of an upper storey: out of reach, not solid."""
    x0, x1, z0, z1 = area
    along_x = side in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    out = {"z-": z0 - 0.2, "z+": z1 + 0.2, "x-": x0 - 0.2, "x+": x1 + 0.2}[side]
    span = (hi - lo) / n
    length = math.hypot(span, y1 - y0) - 1.0
    ang = math.atan2(y1 - y0, span)
    for k in range(n):
        c = lo + span * (k + 0.5)
        sgn = 1 if k % 2 else -1
        if along_x:
            b.box([c, (y0 + y1) / 2.0, out], [length, 0.7, 0.3], TIMBER, collide=False,
                  r=[0.0, 0.0, sgn * ang])
        else:
            b.box([out, (y0 + y1) / 2.0, c], [0.3, 0.7, length], TIMBER, collide=False,
                  r=[sgn * ang, 0.0, 0.0])


def _house(b: Area, s: Surfaces, area: Rect, front: str, colour: str, roof: str,
           door: Tuple[float, float], sign: str = "", sign_bg: str = RED,
           enterable: bool = True, upper: bool = True, windows: bool = True) -> float:
    """A half-timbered shop: plaster between dark posts, a door on the lane,
    an upper storey jettied out over it with braces and a thatch roof.
    Returns the ground floor's height."""
    x0, x1, z0, z1 = area
    s.reserve(area)
    h1 = 11.0
    along_x = front in ("z-", "z+")
    lo, hi = (x0, x1) if along_x else (z0, z1)
    wins = []
    back = {"z-": "z+", "z+": "z-", "x-": "x+", "x+": "x-"}[front]
    if windows:
        for f in (0.2, 0.8):
            c = lo + (hi - lo) * f
            if not (door[0] - 3.0 < c < door[1] + 3.0):
                wins.append((c - 3.0, c + 3.0, 3.4, 8.4))
    building(b, area, 0.0, h1, colour, roof_colour=TIMBER, roof_t=1.0,
             floor_colour="#8a6a4a" if enterable else "",
             doors={front: [(door[0], door[1], 9.0)]} if enterable else {},
             windows={front: wins, back: list(wins)} if wins else {}, glass=True,
             lights=WARM if enterable else "",
             studs_roof=False)
    if enterable:
        threshold(b, area, front, door)
    else:
        if along_x:
            zz = z0 - 0.25 if front == "z-" else z1 + 0.25
            b.box([(door[0] + door[1]) / 2.0, 4.5, zz], [door[1] - door[0], 9.0, 0.5], TIMBER)
        else:
            xx = x0 - 0.25 if front == "x-" else x1 + 0.25
            b.box([xx, 4.5, (door[0] + door[1]) / 2.0], [0.5, 9.0, door[1] - door[0]], TIMBER)
    _beams(b, area, 0.0, h1, sides=("x-", "x+", "z-", "z+"), skip=[(front, door[0], door[1])])
    top = h1 + 1.0
    if upper:
        jut = {"z-": (0.0, 0.0, -2.0, 0.0), "z+": (0.0, 0.0, 0.0, 2.0),
               "x-": (-2.0, 0.0, 0.0, 0.0), "x+": (0.0, 2.0, 0.0, 0.0)}[front]
        up = rect(x0 + jut[0], x1 + jut[1], z0 + jut[2], z1 + jut[3])
        building(b, up, top, 9.0, colour, roof_colour=THATCH, roof_t=1.0, roof=True, lights="",
                 windows={front: [((lo + hi) / 2.0 - 3.0, (lo + hi) / 2.0 + 3.0, top + 3.0, top + 7.0)]},
                 glass=True)
        _beams(b, up, top, top + 9.0, sides=("x-", "x+", "z-", "z+"), every=6.0)
        _braces(b, up, top + 0.5, top + 8.5, front, n=4)
        # the jetty: the beam ends under the overhang
        if along_x:
            zz = up[2] + 0.6 if front == "z-" else up[3] - 0.6
            b.box([(x0 + x1) / 2.0, top - 0.4, zz], [x1 - x0, 0.8, 1.2], TIMBER)
        else:
            xx = up[0] + 0.6 if front == "x-" else up[1] - 0.6
            b.box([xx, top - 0.4, (z0 + z1) / 2.0], [1.2, 0.8, z1 - z0], TIMBER)
        gable(b, up, top + 9.0 + 1.0, THATCH, "x" if along_x else "z", tiers=4, rise=1.4, overhang=0.6)
        top += 9.0
    else:
        gable(b, area, top, THATCH, "x" if along_x else "z", tiers=3, rise=1.4, overhang=0.6)
    if sign:
        # the hanging sign on its bracket over the lane
        if along_x:
            zz = z0 - 2.6 if front == "z-" else z1 + 2.6
            xb = x0 + 4.0
            b.box([xb, 10.2, (zz + (z0 if front == "z-" else z1)) / 2.0], [0.4, 0.4, 2.8], TIMBER)
            wall_sign(b, xb, 8.4, zz, 4.6, 3.0, sign_decal(sign, sign_bg, GOLD, 1.5), front, sign_bg)
        else:
            xx = x0 - 2.6 if front == "x-" else x1 + 2.6
            zb = z0 + 4.0
            b.box([(xx + (x0 if front == "x-" else x1)) / 2.0, 10.2, zb], [2.8, 0.4, 0.4], TIMBER)
            wall_sign(b, xx, 8.4, zb, 4.6, 3.0, sign_decal(sign, sign_bg, GOLD, 1.5), front, sign_bg)
    return h1


def _striped(b: Area, area: Rect, y0: float, height: float, c1: str, c2: str,
             doors=None, cone: bool = True, floor: str = "#8a7a5a", lights: str = WARM) -> float:
    """A pavilion tent: canvas walls in two colours of stripe, a peaked roof,
    a pennant on top.  Returns the roof's top."""
    x0, x1, z0, z1 = area
    building(b, area, y0, height, c1, t=0.8, roof_colour=c1, roof_t=0.6, floor_colour=floor,
             doors=doors, lights=lights, studs_roof=False)
    for side, spans in (doors or {}).items():
        for span in spans:
            threshold(b, area, side, (span[0], span[1]), t=0.8, y0=y0)
    # the stripes, proud of the canvas, kept off the doors
    door_spans = {side: [(a, c) for a, c, _h in spans] for side, spans in (doors or {}).items()}
    for side in ("z-", "z+", "x-", "x+"):
        along_x = side in ("z-", "z+")
        lo, hi = (x0, x1) if along_x else (z0, z1)
        out = {"z-": z0 - 0.08, "z+": z1 + 0.08, "x-": x0 - 0.08, "x+": x1 + 0.08}[side]
        u = lo + 1.5
        while u < hi - 1.0:
            if not any(a - 1.0 < u < c + 1.0 for a, c in door_spans.get(side, [])):
                if along_x:
                    b.box([u, y0 + height / 2.0, out], [1.4, height, 0.16], c2, collide=False)
                else:
                    b.box([out, y0 + height / 2.0, u], [0.16, height, 1.4], c2, collide=False)
            u += 3.0
    top = y0 + height + 0.6
    if cone:
        w = max(x1 - x0, z1 - z0)
        b.cone([(x0 + x1) / 2.0, top + w * 0.3, (z0 + z1) / 2.0], [x1 - x0 + 1.0, w * 0.6, z1 - z0 + 1.0], c1,
               collide=False)
        b.cyl([(x0 + x1) / 2.0, top + w * 0.6 + 1.5, (z0 + z1) / 2.0], [0.4, 3.0, 0.4], GOLD, collide=False)
        return top + w * 0.6 + 3.0
    gable(b, area, top, c2, "x" if x1 - x0 >= z1 - z0 else "z", tiers=3, rise=1.4, overhang=0.4)
    return top + 4.2


def _stall(b: Area, s: Surfaces, x: float, z: float, facing: str, c1: str, c2: str,
           goods: Sequence[str], sign: str = "") -> None:
    """An open market stall: a counter on the lane, posts, a striped awning,
    the goods set out; ``facing`` is the way the counter looks."""
    w, d = 12.0, 9.0
    along_x = facing in ("z-", "z+")
    area = rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0) if along_x else \
        rect(x - d / 2.0, x + d / 2.0, z - w / 2.0, z + w / 2.0)
    s.reserve(area)
    x0, x1, z0, z1 = area
    # the back and sides (boards), the counter on the open side
    walls = {"z-": ("x-", "x+", "z+"), "z+": ("x-", "x+", "z-"), "x-": ("z-", "z+", "x+"),
             "x+": ("z-", "z+", "x-")}[facing]
    room_walls(b, area, 0.6, 0.0, 6.0, WOOD, sides=walls)
    front = {"z-": lambda px, pz: pz < z, "z+": lambda px, pz: pz > z,
             "x-": lambda px, pz: px < x, "x+": lambda px, pz: px > x}[facing]
    for (px, pz) in ((x0 + 0.3, z0 + 0.3), (x1 - 0.3, z0 + 0.3), (x0 + 0.3, z1 - 0.3), (x1 - 0.3, z1 - 0.3)):
        ph = 8.25 if front(px, pz) else 9.75
        b.box([px, ph / 2.0, pz], [0.8, ph, 0.8], TIMBER)
    if along_x:
        cz = z0 + 1.4 if facing == "z-" else z1 - 1.4
        b.box([x, 1.6, cz], [w - 1.2, 3.2, 1.6], WOOD_DARK)
        for k, g in enumerate(goods):
            b.box([x - 4.0 + k * (8.0 / max(1, len(goods) - 1)), 3.2 + 0.5, cz], [1.6, 1.0, 1.2], g)
    else:
        cx = x0 + 1.4 if facing == "x-" else x1 - 1.4
        b.box([cx, 1.6, z], [1.6, 3.2, w - 1.2], WOOD_DARK)
        for k, g in enumerate(goods):
            b.box([cx, 3.2 + 0.5, z - 4.0 + k * (8.0 / max(1, len(goods) - 1))], [1.2, 1.0, 1.6], g)
    # the awning in stripes, sloping from the back down over the counter
    n = 4
    for k in range(n):
        if along_x:
            za = z0 + (z1 - z0) * k / n
            zb = z0 + (z1 - z0) * (k + 1) / n
            hi = (k + 1) if facing == "z-" else (n - k)
            b.box([x, 8.0 + hi * 0.5, (za + zb) / 2.0], [w + 0.6, 0.5, zb - za], c1 if k % 2 else c2)
        else:
            xa = x0 + (x1 - x0) * k / n
            xb = x0 + (x1 - x0) * (k + 1) / n
            hi = (k + 1) if facing == "x-" else (n - k)
            b.box([(xa + xb) / 2.0, 8.0 + hi * 0.5, z], [xb - xa, 0.5, w + 0.6], c1 if k % 2 else c2)
    if sign:
        out = {"z-": (0.0, -d / 2.0 + 0.35), "z+": (0.0, d / 2.0 - 0.35),
               "x-": (-d / 2.0 + 0.35, 0.0), "x+": (d / 2.0 - 0.35, 0.0)}[facing]
        wall_sign(b, x + out[0], 8.25 - 0.7, z + out[1], 7.0, 1.4, sign_decal(sign, c2, WHITE, 5.0), facing, c2)


def _knoll(b: Area, cx: float, cz: float, rx: float, rz: float, levels: int, rise: float,
           colours: Sequence[str], y0: float = 0.0) -> float:
    """A blocky hill of elliptical tiers (relay's mound) that never ends in
    an empty tier: small hills narrow less, so the top always has ground,
    and the height returned is the top that is really there."""
    shrink = min(0.9, max(0.25, 6.6 / rz))
    footprints = []
    for k in range(levels):
        f = 1.0 - (1.0 - shrink) * k / max(1, levels - 1)
        rects = ellipse_rects(cx, cz, rx * f, rz * f, 6.0)
        if not rects:
            break
        footprints.append(rects)
    return tier_stack(b, footprints, y0, [rise], colours)


def _oak(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0, k: int = 0) -> None:
    """An autumn oak: a stout trunk, a crown in the colours of October."""
    h = 9.0 * s
    b.cyl([x, y + h / 2.0, z], [2.4 * s, h, 2.4 * s], "#5a4028")
    c = AUTUMN[k % len(AUTUMN)]
    b.sphere([x, y + h + 3.4 * s, z], [13.0 * s, 9.0 * s, 13.0 * s], c, collide=False)
    b.sphere([x + 3.4 * s, y + h + 1.2 * s, z - 2.2 * s], [8.0 * s, 6.0 * s, 8.0 * s],
             AUTUMN[(k + 2) % len(AUTUMN)], collide=False)


# ================================================================ ground
def _ground(b: Area, s: Surfaces) -> None:
    h = b.half + b.margin
    holes = [POND, MUDPIT, BROOK]
    for r in holes:
        s.reserve(r)
    pieces = carve(rect(-h, h, -h, h), holes)
    plate(b, pieces, 0.0, 0.6, MEADOW, studs=True, material="grass")
    plate(b, pieces, -0.6, 5.4, SOIL)
    # the pond: a bed, the island, the water
    x0, x1, z0, z1 = POND
    slab(b, POND, -3.0, 3.0, "#4a5a3a", studs=True)
    b.water((x0 + x1) / 2.0, (z0 + z1) / 2.0, x1 - x0, z1 - z0, -0.8, "#4a8aa0")


# ================================================================= plaza
def _plaza(b: Area, s: Surfaces) -> None:
    """The market cross: cobbles a step up from the lanes, the maypole in the
    middle on its stone foot, the well, benches, a juggler's tub."""
    s.reserve(PLAZA)
    slab(b, PLAZA, PLAZA_Y, PLAZA_Y, COBBLE, studs=True)
    mx, mz = MAYPOLE
    b.box([mx, PLAZA_Y + 0.6, mz], [9.0, 1.2, 9.0], STONE, studs=True)
    b.box([mx, PLAZA_Y + 1.8, mz], [5.0, 1.2, 5.0], STONE_DARK, studs=True)
    b.cyl([mx, PLAZA_Y + 2.4 + 17.0, mz], [1.6, 34.0, 1.6], WHITE)
    b.cyl([mx, PLAZA_Y + 2.4 + 34.0 + 0.4, mz], [3.6, 0.8, 3.6], GOLD)
    b.sphere([mx, PLAZA_Y + 2.4 + 35.6, mz], [2.0, 2.0, 2.0], GOLD, collide=False)
    # the well on the plaza's west side
    wx, wz = -24.0, 18.0
    b.cyl([wx, PLAZA_Y + 1.6, wz], [7.0, 3.2, 7.0], STONE)
    b.cyl([wx, PLAZA_Y + 3.3, wz], [5.4, 0.2, 5.4], "#3a5a7a", collide=False)
    for dx in (-3.0, 3.0):
        b.box([wx + dx, PLAZA_Y + 3.2 + 3.0, wz], [0.6, 6.0, 0.6], TIMBER)
    b.box([wx, PLAZA_Y + 9.4, wz], [7.6, 0.6, 0.6], TIMBER)
    b.box([wx, PLAZA_Y + 10.2, wz], [8.0, 1.0, 6.0], THATCH)
    for (x, z) in ((-26.0, -30.0), (26.0, -30.0), (26.0, 20.0)):
        bench(b, x, z, "x", WOOD_LIGHT, y=PLAZA_Y)
    # hay bales round the dancing ring
    for k in range(6):
        a = k / 6.0 * math.pi * 2.0 + 0.5
        b.box([mx + math.cos(a) * 15.0, PLAZA_Y + 1.2, mz + math.sin(a) * 15.0], [4.0, 2.4, 2.6], HAY, studs=True)
    for (x, z) in ((-32.0, -36.0), (32.0, -36.0), (-32.0, 26.0), (32.0, 26.0)):
        _brazier(b, x, z, PLAZA_Y)
    barrel_spot(b, 30.0, PLAZA_Y, -10.0)


def _brazier(b: Area, x: float, z: float, y: float) -> None:
    b.cyl([x, y + 2.0, z], [0.8, 4.0, 0.8], BLACK, material="metal")
    b.cyl([x, y + 4.4, z], [2.4, 0.8, 2.4], BLACK, material="metal")


# ================================================================== hall
def _hall(b: Area, s: Surfaces) -> None:
    """The Drunken Dragon: the faire's mead hall -- the safe room.  Kegs
    behind the bar, the fireplace, the gallery round the back, the dragon
    over the door."""
    x0, x1, z0, z1 = HALL
    s.reserve(HALL)
    y = PLAZA_Y
    slab(b, HALL, y, y, STONE_DARK)
    building(b, HALL, y, HALL_H, PLASTER, roof_colour=TIMBER, floor_colour="#8a6a44",
             doors={"z-": [(-8.0, 8.0, y + 10.0)], "z+": [(-6.0, 6.0, y + 8.0)],
                    "x-": [(45.0, 53.0, y + 9.0)]},
             windows={"z-": [(-36.0, -20.0, y + 3.6, y + 8.6), (20.0, 36.0, y + 3.6, y + 8.6)],
                      "z+": [(-36.0, -20.0, y + 3.0, y + 7.0), (20.0, 32.0, y + 3.0, y + 7.0)],
                      "x+": [(60.0, 66.0, y + 11.0, y + 14.0)]},
             glass=True, lights=WARM)
    for side, span in (("z-", (-8.0, 8.0)), ("z+", (-6.0, 6.0)), ("x-", (45.0, 53.0))):
        threshold(b, HALL, side, span, y0=y)
    _beams(b, HALL, y, y + HALL_H, skip=[("z-", -8.0, 8.0), ("z+", -6.0, 6.0), ("x-", 45.0, 53.0),
                                          ("x+", 60.0, 66.0)])
    gable(b, HALL, y + HALL_H + 1.2, THATCH, "x", tiers=5, rise=1.6, overhang=1.0)
    # the chimney stack over the hearth; flagpoles at the ends of the ridge
    b.box([41.0, y + HALL_H + 1.2 + 4.4, 47.0], [3.0, 8.8, 4.0], STONE_DARK)
    b.box([41.0, y + HALL_H + 1.2 + 8.8 + 0.3, 47.0], [3.6, 0.6, 4.6], STONE)
    for x in (-38.0, 38.0):
        b.cyl([x, y + HALL_H + 1.2 + 8.0 + 4.0, 60.0], [0.5, 8.0, 0.5], TIMBER)
    # the sign over the door
    board_letters(b, 0.0, y + 12.6, z0 - 0.05, "THE DRUNKEN DRAGON", 2.0, TIMBER, GOLD, facing="z-", solid=True)
    floor = y + FLOOR
    for z in (48.0, 57.0):
        for k in range(8):
            x = -28.0 + k * 8.0
            deploy_pad(b, x, z, floor, GOLD, 5.0)
            b.safe_spawn(x, floor + 0.6, z, math.pi)
    # the minstrels' gallery along the back, up a stair against the east wall
    gy = y + GALLERY_Y
    slab(b, rect(x0 + 2.0, x1 - 2.0, 68.0, z1 - 2.0), gy, 0.8, WOOD, studs=True)
    b.box([-3.0, gy + 1.3, 68.3], [78.0, 2.6, 0.6], TIMBER)
    for x in (-34.0, -14.0, 6.0, 26.0):
        b.box([x, (floor + gy - 0.8) / 2.0, 67.6], [0.8, gy - 0.8 - floor, 0.8], TIMBER)
    flight(b, "z", 54.0, 68.0, 36.0, 42.0, floor, gy, WOOD_DARK, fill=floor)
    supply_ammo(b, -20.0, gy, 74.0, "z-")
    # the bar along the west wall under the gallery, the kegs behind it
    b.box([-37.0, floor + 1.8, 68.0], [3.0, 3.6, 14.0], TIMBER)
    b.box([-37.0, floor + 3.8, 68.0], [3.6, 0.4, 14.6], WOOD_LIGHT)
    for k in range(4):
        b.cyl([-40.6, floor + 1.4, 62.6 + k * 3.6], [2.2, 2.8, 2.2], "#7a5030")
        b.cyl([-40.6, floor + 1.4 + 2.8, 62.6 + k * 3.6], [2.2, 2.8, 2.2], "#6a4426")
    # the fireplace on the east wall, its chimney breast up to the roof
    b.box([40.6, floor + 3.6, 47.0], [2.8, 7.2, 10.0], STONE_DARK)
    b.box([40.6, floor + 3.6 + 3.6 + 0.6, 47.0], [3.4, 1.2, 11.0], STONE)
    b.box([39.15, floor + 1.6, 47.0], [0.1, 3.2, 5.0], "#1e1a18")
    cb0, cb1 = floor + 8.4, y + HALL_H
    b.box([41.0, (cb0 + cb1) / 2.0, 47.0], [2.0, cb1 - cb0, 6.0], STONE_DARK)
    supply_ammo(b, 16.0, floor, 76.0, "z-")
    supply_med(b, -20.0, floor, 43.3, "z+")
    # the front: window boxes of marigolds, lanterns by the door, the ale casks
    for wx in (-28.0, 28.0):
        b.box([wx, y + 3.6 - 0.5, z0 - 0.7], [16.0, 1.0, 1.4], WOOD_DARK)
        for k in range(7):
            b.box([wx - 6.6 + k * 2.2, y + 3.6 + 0.4, z0 - 0.7], [1.2, 0.8, 0.9], ["#e8a82a", "#c42b2a", "#e8762a"][k % 3])
    for lx in (-10.5, 10.5):
        b.box([lx, y + 7.0, z0 - 0.6], [0.4, 0.4, 1.2], BLACK, material="metal")
        b.box([lx, y + 6.2, z0 - 1.0], [0.9, 1.2, 0.9], BLACK, material="metal")
        b.box([lx, y + 6.2, z0 - 1.47], [0.6, 0.7, 0.05], WARM, material="neon", collide=False)
    for (bx, bz) in ((-14.0, 36.0), (-16.8, 36.4), (15.0, 36.2)):
        b.cyl([bx, 1.5, bz], [2.4, 3.0, 2.4], "#7a5030")
    # long tables down the hall behind the rows, a bench along each
    for tx in (-12.0, 12.0):
        b.box([tx, floor + 2.6, 64.0], [12.0, 0.6, 4.0], WOOD)
        for dx in (-5.0, 5.0):
            b.box([tx + dx, floor + 1.15, 64.0], [1.0, 2.3, 3.0], WOOD_DARK)
        b.box([tx, floor + 0.8, 60.6], [11.0, 1.6, 1.6], WOOD_DARK)
    # the dragon's head over the hearth (a trophy, looking glum)
    b.box([39.6, floor + 11.6, 47.0], [1.0, 3.0, 4.0], "#3a7a3a")
    b.box([38.4, floor + 11.2, 47.0], [2.0, 1.6, 2.6], "#3a7a3a")


# ================================================================ castle
def _castle(b: Area, s: Surfaces) -> None:
    """Castle Harrowshire on its motte: from the market, a curtain wall with
    drum towers and a gatehouse; from behind, plywood, braces and the crew's
    yard -- and the scaffolding deck along the battlements."""
    t1, t2, t3 = MOTTE
    s.reserve(t1)
    stair = rect(-12.0, 12.0, t1[2] - 12.0, t3[2])
    s.reserve(stair)
    side_w = rect(t1[0] - 12.0, t3[0], 152.0, 164.0)
    side_e = rect(t3[1], t1[1] + 12.0, 152.0, 164.0)
    for k, (tier, top) in enumerate(((t1, 4.0), (t2, 8.0), (t3, TOP))):
        plate(b, carve(tier, [stair, side_w, side_e]), top, 4.0, MEADOW_HI if k % 2 else MEADOW,
              studs=True, material="grass")
    flight(b, "z", stair[2], stair[3], stair[0], stair[1], 0.0, TOP, STONE, fill=0.0)
    flight(b, "x", side_w[0], side_w[1], side_w[2], side_w[3], 0.0, TOP, STONE, fill=0.0)
    flight(b, "x", side_e[1], side_e[0], side_e[2], side_e[3], 0.0, TOP, STONE, fill=0.0)
    s.reserve(side_w)
    s.reserve(side_e)
    fz0, fz1 = FACADE_Z
    fc = (fz0 + fz1) / 2.0
    # the curtain wall: stone painted on plywood, the gate in the middle
    wall(b, "x", fc, fz1 - fz0, -54.0, 54.0, TOP, TOP + 15.0, STONE, gaps=[(-7.0, 7.0, TOP + 12.0)])
    for k in range(7):
        for sgn in (-1.0, 1.0):
            b.box([sgn * (14.0 + k * 6.0), TOP + 15.0 + 1.5, fz0 + 0.9], [3.0, 3.0, 1.8], STONE)
    # the masonry, painted: darker blocks standing a hair proud of the face
    for row in range(5):
        ya = TOP + row * 3.0
        x = -51.0 + (3.0 if row % 2 else 0.0)
        k = 0
        while x + 5.6 <= 54.0:
            if (k + row) % 2 == 0 and not (x + 5.6 > -13.0 and x < 13.0):
                b.box([x + 2.8, ya + 1.5, fz0 - 0.08], [5.6, 2.8, 0.16], STONE_DARK)
            x += 6.0
            k += 1
    # the drum towers at the ends, the gatehouse over the gate
    for tx in (-60.0, 60.0):
        b.box([tx, TOP + 12.0, fc], [12.0, 24.0, 12.0], STONE)
        for k in range(4):
            for j in (-1, 1):
                b.box([tx + (k - 1.5) * 3.2, TOP + 24.0 + 1.4, fc + j * 5.4], [2.0, 2.8, 1.2], STONE)
        for j in (-1, 1):
            b.box([tx + j * 5.4, TOP + 24.0 + 1.4, fc], [1.2, 2.8, 2.0], STONE)
        b.cone([tx, TOP + 24.0 + 7.0, fc], [11.0, 14.0, 11.0], BLUE if tx < 0 else RED, collide=False)
        for sy in (TOP + 8.0, TOP + 16.0):
            b.box([tx, sy, fc - 6.0 - 0.15], [1.4, 3.6, 0.3], BLACK)
            b.box([tx + (6.15 if tx > 0 else -6.15), sy, fc], [0.3, 3.6, 1.4], BLACK)
    gx0, gx1 = -12.0, 12.0
    b.box([0.0, TOP + 15.0 + 2.5, fc], [gx1 - gx0, 5.0, fz1 - fz0 + 4.0], STONE)
    for x in (-10.0, -5.0, 0.0, 5.0, 10.0):
        b.box([x, TOP + 20.0 + 1.4, fz0 - 1.4], [2.4, 2.8, 1.2], STONE)
    for x in (gx0 + 2.0, gx1 - 2.0):
        b.box([x, TOP + 6.0, fc], [4.0, 12.0, fz1 - fz0 + 4.0], STONE)
    # the royal balcony out over the gate, the banner hanging off it
    bal = rect(-9.0, 9.0, fz0 - 6.0, fz0 - 2.0)
    slab(b, bal, TOP + 15.0, 1.0, STONE_DARK, studs=True)
    b.box([0.0, TOP + 15.0 + 1.3, bal[2] + 0.3], [18.0, 2.6, 0.6], STONE)
    for x in (bal[0] + 0.3, bal[1] - 0.3):
        b.box([x, TOP + 15.0 + 1.3, (bal[2] + bal[3]) / 2.0 + 0.3], [0.6, 2.6, 3.4], STONE)
    b.box([0.0, TOP + 10.5, fz0 - 2.1], [7.0, 7.0, 0.2], RED, collide=False,
          decal=sign_decal("H", RED, GOLD, 1.0))
    # behind the front: plywood, 2x4 braces down to the yard, the deck along
    # the battlements and the stairs up to it
    b.box([0.0, TOP + 7.5, fz1 + 0.12], [100.0, 1.0, 0.24], PLY)
    blen = math.hypot(10.0, 12.0)
    for x in (-48.0, -36.0, -24.0, 24.0, 36.0, 48.0):
        b.box([x, TOP + 6.0, fz1 + 5.0], [0.8, 0.8, blen], PLY, collide=False, r=[math.atan2(12.0, 10.0), 0.0, 0.0])
        b.box([x, TOP + 0.3, fz1 + 10.0], [1.6, 0.6, 1.6], CONCRETE)
    slab(b, DECK, DECK_Y, 0.8, PLY, studs=True)
    for x in (-52.0, -34.0, -20.0, 20.0, 34.0, 52.0):
        b.box([x, (TOP + DECK_Y - 0.8) / 2.0, DECK[3] - 0.6], [1.0, DECK_Y - 0.8 - TOP, 1.0], PLY)
    wall(b, "x", DECK[3] - 0.3, 0.6, -54.0, 54.0, DECK_Y, DECK_Y + 2.6, PLY,
         gaps=[(-46.0, -38.0, DECK_Y + 4.0), (38.0, 46.0, DECK_Y + 4.0)])
    for sx in (-46.0, 38.0):
        flight(b, "z", 190.0, DECK[3], sx, sx + 8.0, TOP, DECK_Y, PLY, fill=TOP)
    wall_sign(b, -20.0, TOP + 3.0, fz1 + 0.35, 20.0, 2.4,
              sign_decal("THIS SIDE TOWARD AUDIENCE", PLY, "#1b1b1b", 8.3), "z+", PLY)
    supply_ammo(b, -28.0, DECK_Y, 156.0, "z-")
    # the crew's yard: the trailer on its blocks, the prop crates, the
    # generator, the crew's own privy
    tr = rect(2.0, 32.0, 170.0, 184.0)
    building(b, tr, TOP + 1.0, 8.0, WHITE, roof_colour="#8a8a86", floor_colour="#7a7a72",
             doors={"x-": [(174.0, 180.0, TOP + 8.0)]}, windows={"z-": [(10.0, 20.0, TOP + 4.0, TOP + 7.0)]},
             glass=True, lights="#e8f0ff")
    threshold(b, tr, "x-", (174.0, 180.0), y0=TOP + 1.0)
    for (cx, cz) in ((tr[0] + 1.0, tr[2] + 1.0), (tr[1] - 1.0, tr[2] + 1.0), (tr[0] + 1.0, tr[3] - 1.0),
                     (tr[1] - 1.0, tr[3] - 1.0)):
        b.box([cx, TOP + 0.5, cz], [1.2, 1.0, 1.2], CONCRETE)
    supply_med(b, 24.0, TOP + 1.0 + FLOOR, tr[3] - 2.0 - 1.3, "z-")
    for (cx, cz, sz) in ((-30.0, 178.0, 5.0), (-24.0, 178.0, 4.0), (-28.0, 184.0, 4.0)):
        crate(b, cx, TOP, cz, sz, WOOD)
    b.box([-58.0, TOP + 2.0, 184.0], [6.0, 4.0, 4.0], "#c8b02a", material="metal")
    b.box([52.0, TOP + 4.0, 186.0], [4.0, 8.0, 4.0], BLUE)
    barrel_spot(b, -8.0, TOP, 182.0)
    # braziers at the foot of the castle stair
    for x in (-16.0, 16.0):
        _brazier(b, x, t1[2] - 14.0, 0.0)


# ================================================================= lists
def _lists(b: Area, s: Surfaces) -> None:
    """The joust: the field and its tilt, the north stand with the royal box
    on top, the bleachers along the south, a pavilion at each end."""
    # the knights' pavilions first, so the paths fit round them
    red_pav = rect(110.0, 126.0, -10.0, 10.0)
    blue_pav = rect(254.0, 270.0, -10.0, 10.0)
    s.reserve(red_pav)
    s.reserve(blue_pav)
    s.lay(FIELD, 0.3, SAND, studs=True)
    fx0, fx1, fz0, fz1 = FIELD
    # the tilt: a striped barrier down the middle
    for k in range(10):
        x = 150.0 + k * 8.0
        b.box([x + 4.0, 2.3, 0.0], [8.0, 4.0, 1.0], RED if k % 2 else WHITE)
    for x in (150.0, 230.0):
        b.box([x, 2.8, 0.0], [1.4, 5.0, 1.4], TIMBER)
        b.sphere([x, 5.3 + 0.7, 0.0], [1.6, 1.6, 1.6], GOLD)
    # the low fence round the field, open at the ends and the stands' stairs
    wall(b, "x", fz1 + 0.4, 0.8, fx0, fx1, 0.3, 3.3, WOOD, gaps=[(150.0, 160.0, 4.0), (184.0, 196.0, 4.0),
                                                              (220.0, 230.0, 4.0)])
    wall(b, "x", fz0 - 0.4, 0.8, fx0, fx1, 0.3, 3.3, WOOD, gaps=[(146.0, 156.0, 4.0), (186.0, 194.0, 4.0),
                                                              (224.0, 234.0, 4.0)])
    # shields of the knights who rode today, hung along the fences
    for k, x in enumerate((140.0, 170.0, 205.0, 240.0)):
        for zz, sgn in ((fz1 - 0.15, -1.0), (fz0 + 0.15, 1.0)):
            if zz > 0 and x in (205.0,):
                continue
            b.box([x, 2.0, zz + sgn * 0.0], [3.0, 3.4, 0.3], [RED, BLUE, GOLD, GREEN][(k + (zz > 0)) % 4])
            b.box([x, 2.4, zz + sgn * 0.2], [1.0, 1.4, 0.1], WHITE)
    # the north stand: three tiers of seats, the royal box raised behind them
    rx0, rx1, rz0, rz1 = ROYAL
    s.reserve(ROYAL)
    tiers = [[rect(rx0, rx1, rz0, rz1)], [rect(rx0 + 2.0, rx1 - 2.0, rz0 + 5.0, rz1)],
             [rect(rx0 + 4.0, rx1 - 4.0, rz0 + 10.0, rz1)]]
    tier_stack(b, tiers, 0.0, [2.0, 2.0, 2.0], [BLUE, WHITE, BLUE])
    bx0, bx1, bz0, bz1 = ROYAL_BOX
    slab(b, ROYAL_BOX, ROYAL_Y, ROYAL_Y - 6.0, WOOD_DARK, studs=True)
    flight(b, "z", rz0 + 10.0, bz0, 186.0, 194.0, 6.0, ROYAL_Y, WOOD, fill=6.0)
    for (px, pz) in ((bx0 + 0.6, bz0 + 0.6), (bx1 - 0.6, bz0 + 0.6), (bx0 + 0.6, bz1 - 0.6), (bx1 - 0.6, bz1 - 0.6)):
        b.box([px, ROYAL_Y + 6.0, pz], [1.0, 12.0, 1.0], GOLD)
    slab(b, rect(bx0 - 1.0, bx1 + 1.0, bz0 - 1.0, bz1 + 1.0), ROYAL_Y + 12.6, 0.6, RED)
    for k in range(4):
        w = bx1 - bx0 + 2.0 - k * 6.0
        b.box([(bx0 + bx1) / 2.0, ROYAL_Y + 12.6 + 0.6 + k * 1.2, (bz0 + bz1) / 2.0], [w, 1.2, bz1 - bz0 + 2.0 - k * 3.0],
              RED if k % 2 else GOLD)
    # the canopy's scalloped valance, red and gold
    for k in range(10):
        x = bx0 - 1.0 + (k + 0.5) * (bx1 - bx0 + 2.0) / 10.0
        b.box([x, ROYAL_Y + 12.0 - 0.7, bz0 - 0.85], [(bx1 - bx0 + 2.0) / 10.0, 1.4, 0.3], GOLD if k % 2 else RED)
    wall(b, "x", bz0 + 0.3, 0.6, bx0 + 1.1, bx1 - 1.1, ROYAL_Y, ROYAL_Y + 2.6, GOLD,
         gaps=[(186.0, 194.0, ROYAL_Y + 4.0)])
    # the thrones
    for x in (184.0, 196.0):
        b.box([x, ROYAL_Y + 1.2, bz1 - 3.0], [4.0, 2.4, 3.0], PURPLE)
        b.box([x, ROYAL_Y + 4.4, bz1 - 1.2], [4.0, 6.4, 0.8], GOLD)
        b.sphere([x, ROYAL_Y + 8.2, bz1 - 1.2], [1.4, 1.4, 1.4], GOLD)
    b.set_lure(190.0, ROYAL_Y, 49.0, "the royal fanfare", "Sound the fanfare",
               "ll_renfaire_fanfare", (190.0, 0.3, 0.0))
    supply_ammo(b, 162.0, 6.0, 52.0, "z-")
    wall_sign(b, 190.0, ROYAL_Y + 11.0 - 2.4, bz0 - 1.0 - 0.35, 20.0, 2.0,
              sign_decal("GOD SAVE THE KING", RED, GOLD, 10.0), "z-", RED)
    # the bleachers along the south, in tiers you climb
    s.reserve(BLEACH)
    lx0, lx1, lz0, lz1 = BLEACH
    tiers = [[rect(lx0, lx1, lz0, lz1)], [rect(lx0 + 2.0, lx1 - 2.0, lz0, lz1 - 5.0)],
             [rect(lx0 + 4.0, lx1 - 4.0, lz0, lz1 - 10.0)], [rect(lx0 + 6.0, lx1 - 6.0, lz0, lz1 - 15.0)]]
    tier_stack(b, tiers, 0.0, [2.0, 2.0, 2.0, 2.0], [WOOD_LIGHT, WOOD, WOOD_LIGHT, WOOD])
    b.box([(lx0 + lx1) / 2.0, 8.0 + 1.3, lz0 + 0.3], [lx1 - lx0 - 12.0, 2.6, 0.6], WOOD_DARK)
    for x in range(int(lx0) + 6, int(lx1) - 5, 16):
        b.box([float(x), 8.0 + 4.0, lz0 + 0.3], [0.8, 8.0, 0.8], TIMBER)
    supply_med(b, 170.0, 8.0, lz0 + 2.4, "z+")
    # the knights' pavilions at the ends of the field: through the red one
    # from the market to the lists
    _striped(b, red_pav, 0.0, 9.0, RED, WHITE, doors={"x+": [(-4.0, 4.0, 8.0)], "x-": [(-4.0, 4.0, 8.0)]})
    _striped(b, blue_pav, 0.0, 9.0, BLUE, WHITE, doors={"x-": [(-4.0, 4.0, 8.0)]})
    supply_ammo(b, 118.0, FLOOR, 6.4, "z-")
    for (x, z, lx) in ((126.0, 18.0, 126.65), (254.0, -18.0, 253.35)):
        b.box([x, 3.0, z], [1.0, 6.0, 4.0], WOOD)
        for k in range(3):
            b.cyl([lx, 5.0, z - 1.4 + k * 1.4], [0.3, 6.0, 0.3], "#c8c8c8")
    # the herald board of the day's lists
    b.box([258.0, 7.0, 34.0], [1.0, 14.0, 1.0], TIMBER)
    b.box([258.0, 7.0, 46.0], [1.0, 14.0, 1.0], TIMBER)
    wall_sign(b, 258.0, 11.0, 40.0, 11.0, 7.0, sign_decal("TODAY SIR ROLAND VS THE BLACK KNIGHT", WHITE, BLACK, 1.6),
              "x-", WHITE)
    barrel_spot(b, 130.0, 0.0, 40.0)
    barrel_spot(b, 250.0, 0.0, -40.0)


def _stables(b: Area, s: Surfaces) -> None:
    """The jousting horses' stable, the paddock with them in it."""
    x0, x1, z0, z1 = STABLE
    s.reserve(STABLE)
    building(b, STABLE, 0.0, 10.0, "#8a5a3a", roof_colour="#5a3a2a", floor_colour="#a08860",
             doors={"z-": [(210.0, 222.0, 8.0), (244.0, 256.0, 8.0)], "x-": [(78.0, 90.0, 8.0)]},
             lights=WARM)
    for side, span in (("z-", (210.0, 222.0)), ("z-", (244.0, 256.0)), ("x-", (78.0, 90.0))):
        threshold(b, STABLE, side, span)
    gable(b, STABLE, 11.2, "#5a3a2a", "x", tiers=3, rise=1.4)
    for x in (206.0, 262.0):
        b.cyl([x, 15.4 + 3.0, 84.0], [0.5, 6.0, 0.5], TIMBER)
    for k in range(5):
        x = 206.0 + k * 13.0
        b.box([x, FLOOR + 2.0, 90.0], [0.6, 4.0, 10.0], WOOD_DARK)
    b.box([238.5, FLOOR + 1.6, 92.0], [8.0, 3.2, 4.0], HAY, studs=True)
    b.box([238.5, FLOOR + 3.2 + 1.0, 92.4], [5.0, 2.0, 3.0], HAY, studs=True)
    for k, x in enumerate((212.5, 225.5, 251.5)):
        b.box([x, FLOOR + 3.0, 94.0 - 0.3], [3.0, 2.4, 0.6], [RED, BLUE, GOLD][k])
    supply_med(b, 262.0, FLOOR, 82.0, "x-")
    # the paddock rails (two rails, posts every eight)
    px0, px1, pz0, pz1 = PADDOCK
    for (a, c, zz) in ((px0, px1, pz1), (px0, 224.0, pz0), (236.0, px1, pz0)):
        for ry in (1.6, 3.2):
            b.box([(a + c) / 2.0, ry, zz], [c - a, 0.5, 0.5], WOOD)
        n = max(1, int((c - a) // 8))
        for k in range(n + 1):
            b.box([a + (c - a) * k / n, 2.0, zz], [0.8, 4.0, 0.8], WOOD_DARK)
    for xx in (px0, px1):
        for ry in (1.6, 3.2):
            b.box([xx, ry, (pz0 + pz1) / 2.0], [0.5, 0.5, pz1 - pz0 - 0.8], WOOD)
        n = int((pz1 - pz0) // 8)
        for k in range(1, n):
            b.box([xx, 2.0, pz0 + (pz1 - pz0) * k / n], [0.8, 4.0, 0.8], WOOD_DARK)
    b.box([248.0, 1.0, 136.0], [6.0, 2.0, 3.0], "#5a5a5a")
    b.box([248.0, 2.025, 136.0], [5.2, 0.05, 2.2], "#5a8aa0", collide=False)


def _chess(b: Area, s: Surfaces) -> None:
    """The living chess board: squares a step up off the meadow and the
    chessmen as big as people, in the middle of a game."""
    x0, x1, z0, z1 = CHESS
    s.reserve(CHESS)
    sq = (x1 - x0) / 8.0
    for i in range(8):
        for j in range(8):
            b.box([x0 + sq * (i + 0.5), 0.4, z0 + sq * (j + 0.5)], [sq, 0.8, sq],
                  "#f2ece0" if (i + j) % 2 else "#3a3436", studs=True)
    pieces = {(0, 0): "r", (2, 0): "b", (4, 0): "k", (5, 1): "p", (6, 1): "p", (3, 2): "n", (0, 1): "p",
              (2, 3): "p", (4, 3): "q",
              (0, 7): "r", (7, 7): "r", (3, 7): "q", (4, 7): "k", (1, 6): "p", (2, 5): "p", (5, 6): "p",
              (6, 5): "n", (4, 4): "p", (5, 7): "b"}
    for (i, j), kind in pieces.items():
        white = j < 4
        cx, cz = x0 + sq * (i + 0.5), z0 + sq * (j + 0.5)
        c = "#f6f2e6" if white else "#2a2628"
        trim = GOLD if white else "#8a2a2a"
        y = 0.8
        b.box([cx, y + 0.6, cz], [6.0, 1.2, 6.0], c)
        if kind == "p":
            b.box([cx, y + 1.2 + 2.0, cz], [2.6, 4.0, 2.6], c)
            b.box([cx, y + 5.2 + 1.0, cz], [3.2, 2.0, 3.2], c)
        elif kind == "r":
            b.box([cx, y + 1.2 + 4.0, cz], [4.4, 8.0, 4.4], c)
            for dx in (-1.6, 1.6):
                for dz in (-1.6, 1.6):
                    b.box([cx + dx, y + 9.2 + 0.8, cz + dz], [1.2, 1.6, 1.2], c)
        elif kind == "n":
            b.box([cx, y + 1.2 + 3.0, cz], [3.0, 6.0, 3.6], c)
            b.box([cx, y + 7.2 + 1.4, cz + 1.4], [3.0, 2.8, 5.0], c)
            b.box([cx, y + 10.0 + 0.6, cz - 0.4], [1.2, 1.2, 1.4], trim)
        elif kind == "b":
            b.box([cx, y + 1.2 + 4.5, cz], [3.0, 9.0, 3.0], c)
            b.box([cx, y + 10.2 + 1.2, cz], [2.0, 2.4, 2.0], c)
            b.box([cx, y + 12.6 + 0.4, cz], [0.8, 0.8, 0.8], trim)
        else:
            tall = 12.0 if kind == "q" else 13.0
            b.box([cx, y + 1.2 + tall / 2.0, cz], [3.6, tall, 3.6], c)
            b.box([cx, y + 1.2 + tall + 0.6, cz], [4.4, 1.2, 4.4], trim)
            if kind == "k":
                b.box([cx, y + 2.4 + tall + 1.4, cz], [0.8, 2.8, 0.8], trim)
                b.box([cx, y + 2.4 + tall + 2.0, cz], [2.6, 0.8, 0.7], trim)
            else:
                b.sphere([cx, y + 2.4 + tall + 0.8, cz], [1.8, 1.8, 1.8], trim)
    post_x = x0 - 6.0
    b.box([post_x, 3.0, (z0 + z1) / 2.0], [0.8, 6.0, 0.8], TIMBER)
    wall_sign(b, post_x, 7.2, (z0 + z1) / 2.0, 9.0, 2.4, sign_decal("LIVING CHESS  3 PM", WHITE, BLACK, 3.75),
              "x-", WHITE)


def _mudpit(b: Area, s: Surfaces) -> None:
    """Ye Olde Mud Show: a pit of mud sunk in the meadow, the stage behind it,
    two rows of bleachers in front."""
    x0, x1, z0, z1 = MUDPIT
    slab(b, MUDPIT, -2.6, 3.4, "#4a3a2a", studs=True)
    b.water((x0 + x1) / 2.0, (z0 + z1) / 2.0, x1 - x0, z1 - z0, -0.7, MUD)
    flight(b, "x", x0 + 6.0, x0, z0 + 4.0, z0 + 12.0, -2.6, 0.0, DIRT_DARK, fill=-3.0)
    stage = rect(x0, x1, z1, z1 + 14.0)
    s.reserve(stage)
    slab(b, stage, 4.0, 4.0, WOOD, studs=True)
    flight(b, "z", z1 + 14.0 + 8.0, z1 + 14.0, x1 - 10.0, x1 - 2.0, 0.0, 4.0, WOOD_DARK, fill=0.0)
    for x in (x0 + 1.0, x1 - 1.0):
        b.box([x, 4.0 + 6.0, z1 + 13.0], [1.0, 12.0, 1.0], TIMBER)
    b.box([(x0 + x1) / 2.0, 16.6, z1 + 13.0], [x1 - x0, 1.2, 1.0], TIMBER)
    b.box([(x0 + x1) / 2.0, 10.0, z1 + 13.0], [x1 - x0 - 3.0, 12.0, 0.4], "#7a2a5a")
    wall_sign(b, (x0 + x1) / 2.0, 14.4, z1 + 12.8 - 0.35, 26.0, 2.0,
              sign_decal("YE OLDE MUD SHOW", "#7a2a5a", GOLD, 13.0), "z-", "#7a2a5a")
    # the mud show's props: a tub, a bucket, the wrestlers' bench
    b.box([x0 + 8.0, 4.0 + 1.0, z1 + 6.0], [6.0, 2.0, 4.0], WOOD_DARK)
    b.cyl([x1 - 8.0, 4.0 + 1.2, z1 + 5.0], [3.0, 2.4, 3.0], "#8a8a8a", material="metal")
    bl = rect(x0, x1, z0 - 14.0, z0 - 2.0)
    s.reserve(bl)
    tier_stack(b, [[bl], [rect(bl[0], bl[1], bl[2], bl[3] - 6.0)]], 0.0, [2.0, 2.0], [WOOD_LIGHT, WOOD])
    barrel_spot(b, x1 + 6.0, 0.0, z1 + 4.0)


def _dragon_float(b: Area, s: Surfaces) -> None:
    """The parade's dragon on its wagon, facing the King's Road: you can
    climb from its tail (trailing on the grass behind) up its back to the
    neck; the head (a rig) smokes and roars fire out over the road."""
    x0, x1, z0, z1 = FLOAT
    cx = (x0 + x1) / 2.0
    s.reserve(rect(x0 - 2.0, x1 + 2.0, z0, z1 + 6.0))
    slab(b, FLOAT, 4.0, 2.4, "#6a4a2a", studs=True)
    b.box([cx, 4.0 - 2.4 - 0.3, (z0 + z1) / 2.0], [x1 - x0 - 4.0, 0.6, z1 - z0 - 6.0], "#3a2a1a")
    for (wz, side) in ((z0 + 4.0, -1), (z1 - 4.0, -1), (z0 + 4.0, 1), (z1 - 4.0, 1)):
        b.cyl([x0 - 0.6 if side < 0 else x1 + 0.6, 2.4, wz], [4.8, 1.0, 4.8], "#3a2a1a",
              r=[0.0, 0.0, math.pi / 2.0])
        b.cyl([x0 - 1.15 if side < 0 else x1 + 1.15, 2.4, wz], [1.4, 0.1, 1.4], GOLD,
              r=[0.0, 0.0, math.pi / 2.0], collide=False)
    # the body in green steps: the tail low at the north, the back rising to
    # the neck at the south end of the wagon
    green, dark = "#3a8a3a", "#2a6a2a"
    steps = [(z1 - 7.0, z1 - 1.0, 6.0, 4.0), (z1 - 13.0, z1 - 7.0, 8.0, 6.0), (z1 - 19.0, z1 - 13.0, 10.0, 8.0),
             (z1 - 25.0, z1 - 19.0, 12.0, 10.0), (z1 - 31.0, z1 - 25.0, 14.0, 10.0),
             (z1 - 36.0, z1 - 31.0, 16.0, 8.0)]
    for k, (a, c, top, w) in enumerate(steps):
        b.box([cx, (4.0 + top) / 2.0, (a + c) / 2.0], [w, top - 4.0, c - a], green if k % 2 else dark,
              studs=True)
        if k + 1 < len(steps):
            # a spine at the foot of the next riser: a half step up
            b.box([cx, top + 0.9, a + 0.55], [1.4, 1.8, 1.1], "#e8c83a")
        # the belly scales down each flank
        for sgn in (-1.0, 1.0):
            b.box([cx + sgn * (w / 2.0 + 0.1), 4.0 + 1.0, (a + c) / 2.0], [0.2, 1.4, c - a - 1.0], "#c8b03a")
    # the tail trailing off the back of the wagon onto the grass
    b.box([cx, 1.0, z1 + 3.0], [3.0, 2.0, 6.0], dark, studs=True)
    b.box([cx + 1.6, 0.6, z1 + 6.4], [2.2, 1.2, 1.2], green)
    # the legs either side, claws on the boards
    for side in (-1, 1):
        for (lz, w) in ((z1 - 10.0, 6.0), (z1 - 28.0, 10.0)):
            b.box([cx + side * (w / 2.0 + 1.0), 4.0 + 2.0, lz], [2.0, 4.0, 3.0], dark)
            b.box([cx + side * (w / 2.0 + 1.0), 4.0 + 0.3, lz - 1.9], [2.2, 0.6, 0.8], "#e8e2d4")
    wall_sign(b, x0 - 0.35, 3.0, (z0 + z1) / 2.0, 14.0, 1.4, sign_decal("THE DRAGON OF HARROWSHIRE", "#6a4a2a", GOLD,
                                                                        10.0), "x-", "#6a4a2a")
    barrel_spot(b, x1 + 8.0, 0.0, z1 - 6.0)


def _greenwood(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The greenwood: oak knolls in their autumn colours, the archery butts,
    the fortune teller's wagon, the faerie ring, the pond with the sword in
    the stone on its island, and the trebuchet aimed at the castle."""
    for (cx, cz, rx, rz, lv) in ((-150.0, 168.0, 22.0, 14.0, 2), (-60.0, 250.0, 30.0, 18.0, 3),
                                 (-250.0, 220.0, 22.0, 34.0, 3), (-120.0, 128.0, 10.0, 10.0, 2),
                                 (-196.0, 192.0, 14.0, 10.0, 2)):
        s.reserve(rect(cx - rx, cx + rx, cz - rz, cz + rz))
        top = _knoll(b, cx, cz, rx, rz, lv, 2.0, [MEADOW, MEADOW_HI, "#82b048"])
        _oak(b, cx + rng.uniform(-1.5, 1.5), cz + rng.uniform(-1.0, 1.0), top, rng.uniform(1.1, 1.4),
             int(cx + cz) % 5)
    # the archery butts: targets on straw at the north end of a lane
    for k, x in enumerate((-212.0, -196.0, -180.0, -164.0)):
        b.box([x, 4.0, 268.0], [8.0, 8.0, 4.0], HAY, studs=True)
        b.cyl([x, 5.0, 265.9], [6.0, 0.2, 6.0], WHITE, r=[math.pi / 2.0, 0.0, 0.0])
        b.cyl([x, 5.0, 265.7], [4.0, 0.2, 4.0], RED, r=[math.pi / 2.0, 0.0, 0.0])
        b.cyl([x, 5.0, 265.5], [1.6, 0.2, 1.6], GOLD, r=[math.pi / 2.0, 0.0, 0.0])
        for (ax, ay) in ((-1.4, 6.0), (1.0, 4.2), (0.3, 5.6)):
            if (k + int(ax * 10)) % 3:
                b.box([x + ax, ay, 264.8], [0.2, 0.2, 2.8], "#e8e2d4", collide=False)
    b.box([-188.0, 1.0, 214.0], [56.0, 2.0, 1.0], WOOD_DARK)
    for x in (-210.0, -188.0, -166.0):
        b.box([x, 2.0, 212.0], [1.6, 4.0, 1.6], "#7a5a3a")
    supply_ammo(b, -200.0, 0.0, 208.0, "z+")
    # the fortune teller's wagon: a red vardo with gold scrolls, steps up
    vx, vz = -170.0, 120.0
    s.reserve(rect(vx - 7.0, vx + 7.0, vz - 9.0, vz + 13.0))
    slab(b, rect(vx - 6.0, vx + 6.0, vz - 8.0, vz + 8.0), 3.0, 1.0, "#5a3a22")
    building(b, rect(vx - 6.0, vx + 6.0, vz - 8.0, vz + 8.0), 3.0, 8.0, "#a8282a", roof=False,
             doors={"z+": [(vx - 2.0, vx + 2.0, 10.0)]}, lights="")
    threshold(b, rect(vx - 6.0, vx + 6.0, vz - 8.0, vz + 8.0), "z+", (vx - 2.0, vx + 2.0), y0=3.0)
    for k in range(3):
        w = 12.6 - k * 3.2
        b.box([vx, 11.0 + k * 1.0 + 0.5, vz], [w, 1.0, 16.6], "#2a6a3a" if k % 2 else "#a8282a")
    for side in (-1, 1):
        for wz in (vz - 5.0, vz + 5.0):
            b.cyl([vx + side * 6.3, 2.3, wz], [4.6, 0.6, 4.6], GOLD, r=[0.0, 0.0, math.pi / 2.0])
    flight(b, "z", vz + 13.0, vz + 8.0, vx - 2.0, vx + 2.0, 0.0, 3.0, "#5a3a22", fill=0.0)
    b.box([vx, 3.0 + FLOOR + 1.4, vz - 4.0], [4.0, 2.8, 3.0], "#3a2a4a")
    b.cyl([vx + 2.0, 14.0 + 1.5, vz + 4.0], [0.8, 3.0, 0.8], "#2a2a2a", material="metal")
    # the faerie ring: toadstools in a circle
    for k in range(9):
        a = k / 9.0 * math.pi * 2.0
        tx, tz = -120.0 + math.cos(a) * 9.0, 196.0 + math.sin(a) * 9.0
        b.cyl([tx, 1.0, tz], [0.8, 2.0, 0.8], WHITE)
        b.cyl([tx, 2.4, tz], [2.4, 0.8, 2.4], RED)
    # the pond's island and the sword in the stone on it
    ix0, ix1, iz0, iz1 = ISLE
    tier_stack(b, [[ISLE], [rect(ix0 + 3.0, ix1 - 3.0, iz0 + 3.0, iz1 - 3.0)]], -3.0, [3.6, 1.4],
               ["#7a8a4a", "#6a9a3a"])
    b.box([-224.0, 2.0 + 1.2, 143.0], [4.0, 2.4, 3.0], STONE)
    b.box([-224.0, 3.4 + 0.8, 143.0], [2.6, 1.6, 2.2], STONE_DARK)
    b.box([-224.0, 5.0 + 2.6, 143.0], [0.4, 5.2, 0.8], "#d8dcea", material="metal")
    b.box([-224.0, 10.4, 143.0], [0.6, 0.6, 3.0], GOLD, material="metal")
    b.box([-224.0, 11.6, 143.0], [0.5, 1.8, 0.5], "#5a2a1a")
    for (sx, sz) in ((-236.0, 118.0), (-206.0, 118.0)):
        flight(b, "z", sz, sz + 4.0, sx - 3.0, sx + 3.0, 0.0, -1.5, STONE_DARK, fill=-3.0)
    # the stepping stones out to the island
    for k, (sx, sz) in enumerate(((-236.0, 124.0), (-233.0, 130.0), (-230.0, 135.0))):
        b.box([sx, -1.6, sz], [3.0, 2.8, 3.0], STONE, studs=True)
    # the trebuchet on its rise, aimed at the castle (its arm is a rig)
    tx, tz = TREB
    s.reserve(rect(tx - 14.0, tx + 14.0, tz - 14.0, tz + 14.0))
    tier_stack(b, [[rect(tx - 14.0, tx + 14.0, tz - 14.0, tz + 14.0)], [rect(tx - 10.0, tx + 10.0, tz - 10.0, tz + 10.0)]],
               0.0, [2.0, 2.0], [MEADOW, MEADOW_HI])
    for side in (-1, 1):
        b.box([tx + side * 4.0, 4.0 + 0.5, tz], [1.4, 1.0, 18.0], TIMBER)
        b.box([tx + side * 4.0, 4.0 + 9.0, tz], [1.4, 16.0, 1.4], TIMBER)
        b.box([tx + side * 4.0, 9.0, tz - 5.0], [1.0, 9.0, 1.0], TIMBER, collide=False, r=[0.55, 0.0, 0.0])
        b.box([tx + side * 4.0, 9.0, tz + 5.0], [1.0, 9.0, 1.0], TIMBER, collide=False, r=[-0.55, 0.0, 0.0])
    b.box([tx, 4.0 + 17.4, tz], [9.4, 1.0, 1.0], TIMBER)
    for k in range(3):
        b.box([tx + 9.0, 4.0 + 1.0, tz - 4.0 + k * 4.0], [3.0, 2.0, 3.0], "#e87a2a", studs=True)
    wall_sign(b, tx, 4.0 + 2.0, tz - 9.0 - 0.36, 9.0, 1.6, sign_decal("SIEGE AT 4 O'CLOCK", WOOD, WHITE, 5.6),
              "z-", WOOD)
    barrel_spot(b, -176.0, 0.0, 204.0)


def _market(b: Area, s: Surfaces) -> None:
    """Cheapside: half-timbered shops each side of the lane -- the armourer,
    the chandler, the bookbinder; the forge, the glassblower, the
    apothecary."""
    # north side of the lane
    _house(b, s, rect(-104.0, -72.0, 14.0, 44.0), "z-", PLASTER, THATCH, (-92.0, -84.0), "ARMS", RED)
    _house(b, s, rect(-176.0, -144.0, 14.0, 44.0), "z-", "#e8d8b0", THATCH, (-164.0, -156.0), "WAX", PURPLE)
    _house(b, s, rect(-236.0, -204.0, 14.0, 44.0), "z-", PLASTER, THATCH, (-224.0, -216.0), "BOOKS", BLUE)
    # south side
    _house(b, s, rect(-176.0, -144.0, -44.0, -14.0), "z+", "#e8d8b0", THATCH, (-164.0, -156.0), "GLASS", GREEN)
    _house(b, s, rect(-236.0, -204.0, -44.0, -14.0), "z+", PLASTER, THATCH, (-224.0, -216.0), "HERBS", GREEN)
    # the armourer's racks: swords and shields along his walls (the ammunition)
    for k in range(4):
        b.box([-100.0 + k * 6.0, FLOOR + 4.0, 41.6], [3.4, 3.4, 0.4], [RED, BLUE, GOLD, GREEN][k])
    b.box([-88.0, FLOOR + 1.6, 34.0], [10.0, 3.2, 3.0], WOOD_DARK)
    supply_ammo(b, -78.0, FLOOR, 38.0, "x-")
    # the chandler's candles, the bookbinder's shelves
    for k in range(5):
        b.cyl([-170.0 + k * 3.0, FLOOR + 3.8, 36.0], [0.8, 2.4, 0.8], "#f2e8c8")
    b.box([-160.0, FLOOR + 1.3, 36.0], [16.0, 2.6, 3.0], WOOD_DARK)
    b.box([-228.0, FLOOR + 4.0, 41.0], [12.0, 8.0, 2.0], WOOD_DARK)
    # the glassblower's furnace, the apothecary's jars and the med cabinet
    b.box([-150.0, FLOOR + 3.0, -38.0], [6.0, 6.0, 6.0], "#8a4a3a")
    b.box([-150.0, FLOOR + 3.0, -34.94], [2.4, 2.0, 0.12], "#ff8a2a", material="neon", collide=False)
    for k in range(6):
        b.cyl([-232.0 + k * 2.4, FLOOR + 4.0, -40.6], [1.2, 1.8, 1.2], ["#3a8aa8", "#8aa83a", "#a83a8a"][k % 3],
              material="glass", alpha=0.7)
    b.box([-226.0, FLOOR + 1.5, -40.6], [16.0, 3.0, 2.4], WOOD_DARK)
    supply_med(b, -212.0, FLOOR, -40.4, "z+")
    # the forge: an open smithy with the forge, the anvil, the bellows
    fx0, fx1, fz0, fz1 = -104.0, -64.0, -44.0, -16.0
    s.reserve(rect(fx0, fx1, fz0, fz1))
    slab(b, rect(fx0, fx1, fz0, fz1), 0.6, 0.6, "#6a6258", studs=True)
    for (px, pz) in ((fx0 + 0.6, fz0 + 0.6), (fx1 - 0.6, fz0 + 0.6), (fx0 + 0.6, fz1 - 0.6), (fx1 - 0.6, fz1 - 0.6),
                     (-84.0, fz1 - 0.6)):
        b.box([px, 0.6 + 5.5, pz], [1.2, 11.0, 1.2], TIMBER)
    slab(b, rect(fx0 - 1.0, fx1 + 1.0, fz0 - 1.0, fz1 + 1.0), 12.2, 0.6, THATCH)
    gable(b, rect(fx0, fx1, fz0, fz1), 12.2, THATCH, "x", tiers=3, rise=1.2, overhang=0.6)
    b.box([(fx0 + fx1) / 2.0, 0.6 + 2.7, fz0 + 0.5], [fx1 - fx0 - 2.4, 5.4, 1.0], STONE_DARK)
    b.box([-96.0, 0.6 + 2.0, -40.0], [8.0, 4.0, 6.0], STONE_DARK)
    b.box([-96.0, 4.6 + 0.3, -38.5], [5.0, 0.6, 3.0], "#3a2a22")
    b.box([-96.0, 4.6 + 6.0, -41.8], [4.0, 12.0, 2.4], STONE_DARK)
    b.box([-102.0, 0.6 + 0.8, -40.0], [3.6, 1.6, 2.6], "#6a4a2a")
    b.box([-102.0, 0.6 + 1.6 + 0.3, -40.0], [3.0, 0.6, 2.0], "#3a2a1a")
    b.box([-84.0, 0.6 + 1.2, -30.0], [2.0, 2.4, 2.0], "#3a3a3e", material="metal")
    b.box([-84.0, 0.6 + 2.8, -30.0], [4.0, 1.0, 1.6], "#4a4a52", material="metal")
    b.box([-104.0 + 4.0, 0.6 + 1.4, -24.0], [5.0, 2.8, 3.0], "#6a4a2a")
    b.box([-100.0, 0.6 + 2.8 + 0.05, -24.0], [4.4, 0.1, 2.4], "#3a5a6a", collide=False)
    # the smith's racks: horseshoes, tongs, blades on the back wall
    for k in range(6):
        b.box([-88.0 + k * 3.4, 4.2, fz0 + 1.0 + 0.1], [1.6, 2.2, 0.2], "#4a4a52", material="metal")
    barrel_spot(b, -70.0, 0.6, -36.0)
    for x in (-92.0, -76.0):
        b.box([x, 0.6 + 2.0, -18.0], [1.0, 4.0, 1.0], TIMBER)


def _stalls(b: Area, s: Surfaces) -> None:
    """Pudding Lane: market stalls both sides under their awnings."""
    west = (("CHEESE", RED, WHITE, ["#f2d86a", "#e8c84a", "#f2e2a0"]),
            ("POTS", BLUE, WHITE, ["#b8683a", "#a85a32", "#c87a4a"]),
            ("CROWNS", PURPLE, GOLD, ["#e84a8a", "#f2f2ee", "#8ae84a"]))
    east = (("MEAD", GOLD, RED, ["#c8882a", "#a8682a", "#e8a83a"]),
            ("LEGS", RED, GOLD, ["#a85a2a", "#8a4a22", "#c87a3a"]),
            ("SWORDS", GREEN, WHITE, ["#c8c8cc", "#8a6a3a", "#c8c8cc"]))
    for k, (name, c1, c2, goods) in enumerate(west):
        _stall(b, s, -138.0, -94.0 + k * 16.0, "x+", c1, c2, goods, name)
    for k, (name, c1, c2, goods) in enumerate(east):
        _stall(b, s, -102.0, -94.0 + k * 16.0, "x-", c1, c2, goods, name)
    # the giant turkey leg over the LEGS stall
    b.box([-102.0, 14.0, -78.0], [2.0, 2.0, 2.0], "#f2e8d8")
    b.box([-102.0, 12.4, -78.0], [3.6, 3.6, 3.6], "#b8642a")
    b.box([-102.0, 10.6 + 0.0, -78.0], [1.0, 1.2, 1.0], "#f2e8d8")
    barrel_spot(b, -120.0, 0.2, -56.0)


def _green(b: Area, s: Surfaces) -> None:
    """The village green, west of Pudding Lane: the stocks, the dunk tank, the
    puppet booth, a row of privies."""
    # the stocks (somebody is still in them: a rig)
    sx, sz = -200.0, -124.0
    b.box([sx, 0.6, sz], [10.0, 1.2, 6.0], WOOD_DARK, studs=True)
    for dx in (-3.6, 3.6):
        b.box([sx + dx, 1.2 + 2.0, sz], [1.0, 4.0, 1.0], TIMBER)
    b.box([sx, 1.2 + 3.4, sz], [8.0, 1.4, 1.2], WOOD)
    # the dunk tank: the seat over the water, the target on its arm
    dx, dz = -232.0, -160.0
    s.reserve(rect(dx - 8.0, dx + 8.0, dz - 8.0, dz + 8.0))
    room_walls(b, rect(dx - 7.0, dx + 7.0, dz - 7.0, dz + 7.0), 1.0, 0.0, 6.0, BLUE)
    slab(b, rect(dx - 6.0, dx + 6.0, dz - 6.0, dz + 6.0), 0.8, 0.8, "#3a5a7a")
    b.box([dx, 3.2, dz], [11.9, 4.8, 11.9], "#5aa8d8", collide=False, material="glass", alpha=0.5)
    b.box([dx - 6.5, 9.0, dz], [1.0, 6.0, 1.0], STEEL_DARK, material="metal")
    b.box([dx - 6.5, 12.3, dz], [1.6, 0.6, 3.6], STEEL_DARK, material="metal")
    b.box([dx + 10.0, 4.0, dz], [0.8, 8.0, 0.8], STEEL_DARK, material="metal")
    wall_sign(b, dx, 7.6, dz - 7.0 - 0.36, 12.0, 1.6, sign_decal("DUNK THE KNAVE", BLUE, WHITE, 7.5), "z-", BLUE)
    b.box([dx + 14.0, 1.0, dz + 3.0], [3.0, 2.0, 3.0], WOOD_DARK)
    for (bx, bz) in ((-0.6, -0.4), (0.5, 0.6), (0.2, -0.2)):
        b.sphere([dx + 14.0 + bx, 2.0 + 0.5, dz + 3.0 + bz], [1.0, 1.0, 1.0], "#e8e2d4")
    # the puppet booth: a striped box with a stage window
    px, pz = -176.0, -96.0
    s.reserve(rect(px - 6.0, px + 6.0, pz - 3.0, pz + 3.0))
    b.box([px, 3.0, pz], [12.0, 6.0, 6.0], RED)
    b.box([px, 9.0, pz], [12.0, 6.0, 1.0], GOLD)
    b.box([px, 13.0, pz], [12.0, 2.0, 6.0], RED)
    for x in (px - 5.5, px + 5.5):
        b.box([x, 9.0, pz + 2.0], [1.0, 6.0, 3.0], RED)
    # the privies in a row (one of them is occupied: a rig knocks)
    for k in range(4):
        x = -190.0 + k * 8.0
        b.box([x, 4.0, -188.0], [6.0, 8.0, 6.0], ["#2a6a3a", "#2a5a8a"][k % 2])
        b.box([x, 8.3, -188.0], [6.4, 0.6, 6.4], "#3a3a3a")
        if k != 1:
            b.box([x, 6.0, -184.94], [1.0, 1.2, 0.12], "#f2d86a", collide=False)
    wall_sign(b, -178.0, 10.4, -188.0 + 3.0 + 0.36, 14.0, 1.6, sign_decal("YE OLDE PRIVIES", WOOD, WHITE, 8.8),
              "z+", WOOD)
    for (x, z) in ((-150.0, -140.0), (-210.0, -86.0)):
        bench(b, x, z, "x", WOOD_LIGHT)
    barrel_spot(b, -150.0, 0.0, -170.0)


def _south(b: Area, s: Surfaces) -> None:
    """South of the market: the kids' kingdom (a wooden fort with a slide),
    the petting zoo's pens and the pony ring."""
    # the kids' kingdom: two towers joined by a bridge, a slide off one
    kx, kz = -30.0, -76.0
    s.reserve(rect(kx - 22.0, kx + 22.0, kz - 16.0, kz + 16.0))
    for tx in (kx - 14.0, kx + 14.0):
        building(b, rect(tx - 5.0, tx + 5.0, kz - 5.0, kz + 5.0), 0.0, 6.0, WOOD, roof_colour=WOOD_DARK,
                 doors={"z-": [(tx - 2.0, tx + 2.0, 5.0)]}, lights="")
        threshold(b, rect(tx - 5.0, tx + 5.0, kz - 5.0, kz + 5.0), "z-", (tx - 2.0, tx + 2.0))
        b.cone([tx, 7.2 + 3.0, kz], [11.0, 6.0, 11.0], RED if tx < kx else BLUE, collide=False)
    slab(b, rect(kx - 9.0, kx + 9.0, kz - 2.0, kz + 2.0), 7.2, 0.6, WOOD_LIGHT, studs=True)
    flight(b, "z", kz + 15.0, kz + 5.0, kx - 16.0, kx - 12.0, 0.0, 7.2, WOOD_LIGHT, fill=0.0)
    b.box([kx + 21.0, 3.6, kz], [8.0, 0.6, 3.0], "#e8c83a", collide=False, r=[0.0, 0.0, -0.75])
    # the petting zoo: pens of sheep and goats, the feed barn
    x0, x1, z0, z1 = ZOO
    s.reserve(ZOO)
    for (a, c, zz) in ((x0, x1, z0), (x0, -22.0, z1), (-14.0, 10.0, z1), (18.0, x1, z1)):
        b.box([(a + c) / 2.0, 1.6, zz], [c - a, 3.2, 0.6], WOOD_LIGHT)
    for xx in (x0, -10.0, x1):
        b.box([xx, 1.6, (z0 + z1) / 2.0], [0.6, 3.2, z1 - z0 - 0.6], WOOD_LIGHT)
    for (gx, gc) in ((-18.0, "#c42b2a"), (14.0, "#2a5ab8")):
        for dx in (-4.4, 4.4):
            b.box([gx + dx, 2.4, z1], [1.2, 4.8, 1.2], TIMBER)
        b.box([gx, 5.4, z1], [10.0, 1.2, 0.8], gc)
    wall_sign(b, -2.0, 4.6, z1 + 0.36, 14.0, 1.8, sign_decal("PET YE BEASTS", WHITE, "#3a2a1a", 6.6), "z+", WHITE)
    barn = rect(-88.0, -66.0, -192.0, -168.0)
    s.reserve(barn)
    building(b, barn, 0.0, 10.0, "#a83a2a", roof_colour="#5a3a2a", floor_colour="#a08860",
             doors={"x+": [(-186.0, -176.0, 8.0)], "z+": [(-82.0, -74.0, 8.0)]}, lights=WARM)
    threshold(b, barn, "x+", (-186.0, -176.0))
    threshold(b, barn, "z+", (-82.0, -74.0))
    gable(b, barn, 11.2, "#5a3a2a", "z", tiers=3, rise=1.4)
    b.box([-83.0, FLOOR + 1.6, -186.0], [6.0, 3.2, 4.0], HAY, studs=True)
    b.box([-83.0, FLOOR + 3.2 + 1.2, -186.0], [4.0, 2.4, 3.0], HAY, studs=True)
    supply_ammo(b, -72.0, FLOOR, -188.0, "z+")
    for (tx, tz) in ((-36.0, -150.0), (14.0, -150.0)):
        b.box([tx, 1.0, tz], [6.0, 2.0, 2.4], "#6a6a6a")
    # the pony ring: an octagon of rails, the post in the middle with its
    # sweep (the ponies still plod round it: a rig)
    pcx, pcz, pr = 62.0, -160.0, 12.0
    s.lay(rect(pcx - pr, pcx + pr, pcz - pr, pcz + pr), 0.25, SAND, studs=True)
    s.reserve(rect(pcx - pr - 1.0, pcx + pr + 1.0, pcz - pr - 1.0, pcz + pr + 1.0))
    for k in range(8):
        a = (k + 0.5) / 8.0 * math.pi * 2.0
        b.cyl([pcx + math.cos(a) * pr, 2.0, pcz + math.sin(a) * pr], [0.9, 4.0, 0.9], TIMBER)
    side = 2.0 * pr * math.sin(math.pi / 8.0)
    rr = pr * math.cos(math.pi / 8.0)
    for k in range(8):
        if k == 6:
            continue                      # the way in, on the south side
        a = k / 8.0 * math.pi * 2.0
        cx, cz = pcx + math.cos(a) * rr, pcz + math.sin(a) * rr
        for ry in (1.6, 3.0):
            if k % 2:
                b.box([cx, ry, cz], [0.5, 0.6, side - 0.9], WHITE, collide=False, r=[0.0, -a, 0.0])
            elif k in (0, 4):
                b.box([cx, ry, cz], [0.5, 0.6, side - 0.9], WHITE)
            else:
                b.box([cx, ry, cz], [side - 0.9, 0.6, 0.5], WHITE)
    b.cyl([pcx, 0.25 + 4.0, pcz], [1.4, 8.0, 1.4], TIMBER)
    b.cyl([pcx, 0.25 + 8.3, pcz], [2.0, 0.6, 2.0], RED)
    barrel_spot(b, 44.0, 0.0, -176.0)


def _gate(b: Area, s: Surfaces) -> None:
    """The faire gate in the palisade, the ticket booths, the parking field
    outside with the shuttle bus still waiting."""
    gx0, gx1 = GATE_X
    pz = PALISADE_Z
    # the palisade: sharpened logs along the south, the gate through it
    for (a, c) in ((-270.0, gx0 - 6.0), (gx1 + 6.0, 270.0)):
        n = int((c - a) // 2.2)
        b.box([(a + c) / 2.0, 4.0, pz], [c - a, 8.0, 1.6], "#7a5a3a")
        for k in range(n):
            x = a + 1.1 + k * 2.2
            b.cone([x, 8.0 + 0.8, pz], [1.8, 1.6, 1.8], "#6a4a2a", collide=False)
    for x in (gx0 - 3.0, gx1 + 3.0):
        b.box([x, 9.0, pz], [6.0, 18.0, 6.0], "#6a4a2a")
        b.cone([x, 18.0 + 3.0, pz], [7.0, 6.0, 7.0], RED, collide=False)
    slab(b, rect(gx0, gx1, pz - 3.0, pz + 3.0), 18.0, 2.0, "#6a4a2a")
    b.box([(gx0 + gx1) / 2.0, 14.6, pz - 3.2], [gx1 - gx0, 4.0, 0.3], GOLD, collide=False,
          decal=sign_decal("HUZZAH  WELCOME TO HARROWSHIRE", GOLD, RED, 6.0))
    # the ticket booths inside the gate
    for bx in (gx0 - 16.0, gx1 + 16.0):
        booth = rect(bx - 5.0, bx + 5.0, pz + 4.0, pz + 12.0)
        s.reserve(booth)
        building(b, booth, 0.0, 8.0, PLASTER, roof_colour=RED, floor_colour="#8a7a62",
                 doors={"z+": [(bx - 2.0, bx + 2.0, 7.0)]}, windows={"z-": [(bx - 3.0, bx + 3.0, 3.4, 6.4)]},
                 glass=True, lights=WARM)
        threshold(b, booth, "z+", (bx - 2.0, bx + 2.0))
        _beams(b, booth, 0.0, 8.0, sides=("z-",), every=5.0)
    # the parking field: rows of cars, the shuttle, the lot's lamp
    s.lay(rect(20.0, 270.0, -276.0, pz - 6.0), 0.2, "#8a9a5a", studs=True, material="grass")
    colours = ["#c83a2a", "#3a5a8a", "#e8e2d4", "#2a2a2e", "#5a8a3a", "#c8a83a", "#7a4a8a"]
    k = 0
    for z in (-266.0, -246.0, -226.0):
        for x in range(40, 260, 24):
            if (x + z * 3) % 5 == 0:
                continue
            car(b, float(x), z, "z", colours[k % len(colours)], y=0.2, wrecked=k % 9 == 4)
            k += 1
    bus(b, -40.0, -250.0, "x", colour="#3a6aa8", label="FAIRE SHUTTLE")
    barrel_spot(b, 200.0, 0.2, -214.0)


def _roads(b: Area, s: Surfaces) -> None:
    """The King's Road round the faire, the lanes, the path to the lists."""
    for r in (CHEAPSIDE, LISTS_PATH, LISTS_PATH2):
        s.lay(r, 0.2, COBBLE, studs=True)
    for r in (ROAD_N, ROAD_E, ROAD_W, ROAD_S, rect(GATE_X[0], GATE_X[1], -276.0, -200.0)):
        s.lay(r, 0.2, DIRT, studs=True)
    for (x, z) in ((-60.0, 12.0), (-60.0, -12.0), (-130.0, 12.0), (-190.0, -12.0), (-250.0, 12.0),
                   (60.0, 12.0), (108.0, -12.0), (80.0, 106.0), (-40.0, 106.0), (-132.0, 60.0),
                   (-132.0, -60.0), (80.0, -60.0), (80.0, -140.0)):
        _torch(b, x, z)


def _torch(b: Area, x: float, z: float) -> None:
    """A torch on a pole (the flame is a rig in the torch kind's list)."""
    b.cyl([x, 4.5, z], [0.6, 9.0, 0.6], TIMBER)
    b.cyl([x, 9.4, z], [1.2, 0.8, 1.2], BLACK)


def _trees(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The wood round the faire: autumn oaks and a few pines on the edges."""
    spots = [(-262.0, -260.0), (-230.0, -268.0), (-140.0, -262.0), (-262.0, -230.0), (-268.0, -112.0),
             (-266.0, -20.0), (-268.0, 98.0), (-266.0, 120.0), (-130.0, 270.0), (-20.0, 268.0),
             (100.0, 268.0), (200.0, 268.0), (266.0, 260.0), (268.0, 200.0),
             (266.0, 160.0), (268.0, -100.0), (266.0, -150.0), (100.0, 230.0), (-100.0, -230.0),
             (-60.0, -230.0), (-10.0, -244.0), (-150.0, -240.0), (150.0, 140.0), (66.0, -80.0),
             (-40.0, 216.0), (-100.0, 120.0), (-104.0, -150.0), (140.0, 100.0)]
    for k, (x, z) in enumerate(spots):
        _oak(b, x, z, 0.0, rng.uniform(1.0, 1.4), k)
    for z in range(-180, 260, 34):
        pine(b, 274.0, float(z), 0.0, rng.uniform(1.2, 1.6))


# ============================================================ more faire
def _bard_stage(b: Area, s: Surfaces) -> None:
    """The Bard's Stage at the west end: a covered stage, and turf terraces
    rising from the pit in front of it (and falling again to the road)."""
    tiers = [[rect(-226.0 + 6.0 * k, -140.0 - 6.0 * k, 50.0 + 2.0 * k, 84.0 - 2.0 * k)] for k in range(4)]
    s.reserve(rect(-268.0, -140.0, 48.0, 86.0))
    tier_stack(b, tiers, 0.0, [1.5], [MEADOW, MEADOW_HI, MEADOW, MEADOW_HI])
    # cushions and dropped programmes on the terraces
    for k, (x, z) in enumerate(((-223.0, 60.0), (-223.0, 76.0), (-217.0, 66.0), (-211.0, 58.0), (-211.0, 74.0),
                                (-200.0, 64.0), (-186.0, 70.0))):
        tier = min(3, int((x + 226.0) // 6.0))
        b.box([x, 1.5 * (tier + 1) + 0.25, z], [2.4, 0.5, 2.4], [RED, BLUE, GOLD, GREEN, PURPLE][k % 5])
    # the stage: boards on a stone footing, steps up its front, the roof
    st = rect(-262.0, -240.0, 54.0, 80.0)
    slab(b, st, 4.0, 4.0, STONE_DARK)
    slab(b, rect(st[0], st[1], st[2], st[3]), 4.0 + 0.4, 0.4, WOOD, studs=True)
    flight(b, "x", -234.0, -240.0, 60.0, 74.0, 0.0, 4.4, WOOD_DARK, fill=0.0)
    for (px, pz) in ((st[0] + 0.6, st[2] + 0.6), (st[1] - 0.6, st[2] + 0.6), (st[0] + 0.6, st[3] - 0.6),
                     (st[1] - 0.6, st[3] - 0.6)):
        b.box([px, 4.4 + 7.0, pz], [1.2, 14.0, 1.2], TIMBER)
    slab(b, rect(st[0] - 1.0, st[1] + 1.0, st[2] - 1.0, st[3] + 1.0), 4.4 + 14.0 + 0.6, 0.6, TIMBER)
    gable(b, rect(st[0], st[1], st[2], st[3]), 4.4 + 14.0 + 0.6, THATCH, "z", tiers=4, rise=1.4, overhang=0.8)
    b.cyl([-251.0, 24.6 + 3.0, 67.0], [0.5, 6.0, 0.5], TIMBER)
    # the painted backcloth (a moonlit wood) and the play's name
    b.box([st[0] + 1.4, 4.4 + 6.5, (st[2] + st[3]) / 2.0], [0.4, 13.0, st[3] - st[2] - 2.4], "#2a4a6a")
    for k, (z, h) in enumerate(((58.0, 7.0), (63.0, 9.0), (71.0, 8.0), (76.0, 6.0))):
        b.box([st[0] + 1.75, 4.4 + h / 2.0, z], [0.3, h, 3.0], "#1e3a2a")
        b.box([st[0] + 1.75, 4.4 + h + 1.6, z], [0.3, 3.2, 5.0], "#2a5a3a")
    b.cyl([st[0] + 1.7, 14.6, 68.0], [3.0, 0.2, 3.0], "#f2ecc8", r=[0.0, 0.0, math.pi / 2.0])
    wall_sign(b, st[1] + 0.35, 4.4 + 14.0 - 0.9, (st[2] + st[3]) / 2.0, 18.0, 1.8,
              sign_decal("A MIDSUMMER NIGHT'S DREAM", "#2a2a4a", GOLD, 10.0), "x+", "#2a2a4a")
    # Bottom's ass's head on its stool, the lovers' bench, a crown on a cushion
    b.box([-252.0, 4.4 + 1.2, 62.0], [2.0, 2.4, 2.0], WOOD_DARK)
    b.box([-252.0, 4.4 + 2.4 + 1.1, 62.0], [2.0, 2.2, 3.0], "#8a8a8a")
    for dz in (-0.6, 0.6):
        b.box([-252.0, 4.4 + 2.4 + 2.2 + 1.0, 62.0 + dz], [0.6, 2.0, 0.5], "#8a8a8a")
    b.box([-250.6, 4.4 + 2.4 + 0.9, 62.0], [1.2, 1.0, 1.6], "#5a5a5a")
    b.box([-248.0, 4.4 + 1.0, 74.0], [3.0, 2.0, 6.0], "#6a3a7a")
    b.box([-246.0, 4.4 + 0.5, 56.6], [2.0, 1.0, 2.0], RED)
    b.box([-246.0, 4.4 + 1.25, 56.6], [1.2, 0.5, 1.2], GOLD)
    supply_med(b, -256.0, 4.4, 77.0, "x+")
    barrel_spot(b, -232.0, 0.0, 86.5)


def _mead_tent(b: Area, s: Surfaces) -> None:
    """The mead tent by the hall: a long striped pavilion with trestles and a
    bar of barrels; the pig on its spit outside."""
    tent = rect(-98.0, -58.0, 52.0, 80.0)
    s.reserve(rect(-100.0, -48.0, 50.0, 84.0))
    _striped(b, tent, 0.0, 10.0, GOLD, RED, doors={"z-": [(-86.0, -76.0, 9.0)], "x+": [(60.0, 70.0, 9.0)]},
             cone=False)
    b.cyl([-78.0, 14.8 + 3.0, 66.0], [0.5, 6.0, 0.5], TIMBER)
    for (tx, tz) in ((-88.0, 62.0), (-74.0, 62.0), (-81.0, 70.5)):
        b.box([tx, 0.4 + 2.6, tz], [9.0, 0.5, 3.4], WOOD_LIGHT)
        for dx in (-3.4, 3.4):
            b.box([tx + dx, 0.4 + 1.18, tz], [0.8, 2.35, 2.6], WOOD_DARK)
        for dz in (-2.6, 2.6):
            b.box([tx, 0.4 + 0.8, tz + dz], [8.0, 1.6, 1.2], WOOD)
        for k in range(3):
            b.cyl([tx - 2.4 + k * 2.4, 0.4 + 2.85 + 0.6, tz + (0.6 if k % 2 else -0.6)], [0.9, 1.2, 0.9],
                  ["#c8a060", "#a87a3a", "#d8b878"][k])
    b.box([-84.0, 0.4 + 1.8, 76.5], [20.0, 3.6, 3.0], TIMBER)
    b.box([-84.0, 0.4 + 3.8, 76.5], [20.6, 0.4, 3.4], WOOD_LIGHT)
    for k in range(3):
        b.cyl([-95.8, 0.4 + 1.4, 60.0 + k * 3.0], [2.2, 2.8, 2.2], "#7a5030")
    for k in range(2):
        b.cyl([-95.8, 0.4 + 2.8 + 1.4, 61.5 + k * 3.0], [2.2, 2.8, 2.2], "#6a4426")
    wall_sign(b, -81.0, 10.1, tent[2] - 0.16 - 0.35, 14.0, 2.2,
              sign_decal("YE MEAD HALL", RED, GOLD, 6.4), "z-", RED)
    # the spit roast: two forked posts, the coals between, the pig turning
    sx, sz = -52.0, 64.0
    b.box([sx, 0.3, sz], [5.0, 0.6, 3.0], "#3a3030")
    b.box([sx, 0.6 + 0.2, sz], [4.0, 0.4, 2.2], "#ff7a2a", material="neon", collide=False)
    for dx in (-3.2, 3.2):
        b.box([sx + dx, 2.4, sz], [0.6, 4.8, 0.6], TIMBER)
        b.box([sx + dx, 4.8 + 0.4, sz], [0.6, 0.8, 1.6], TIMBER)
    supply_ammo(b, -93.0, 0.4, 55.6, "z+")


def _beer_garden(b: Area, s: Surfaces) -> None:
    """The tavern garden east of the hall: a hop arbour over trestles, the
    ale casks, lanterns on the posts."""
    g = rect(50.0, 80.0, 28.0, 72.0)
    s.reserve(g)
    slab(b, g, 0.4, 0.4, "#9a8a6a", studs=True)
    xs = [51.0, 65.0, 79.0]
    zs = [29.0, 43.5, 57.5, 71.0]
    for x in xs:
        for z in zs:
            b.box([x, 0.4 + 5.5, z], [1.0, 11.0, 1.0], TIMBER)
    for z in zs:
        b.box([65.0, 11.4 + 0.4, z], [30.0, 0.8, 0.8], TIMBER)
    for k in range(9):
        x = 52.6 + k * 3.3
        b.box([x, 12.2 + 0.3, 50.0], [0.6, 0.6, 44.0], WOOD)
    for k, (x, z) in enumerate(((56.0, 36.0), (70.0, 40.0), (58.0, 52.0), (74.0, 56.0), (62.0, 66.0), (54.0, 46.0),
                                (76.0, 31.0))):
        b.box([x, 12.8 + 0.6, z], [6.0, 1.2, 4.0], ["#4a8a2a", "#5a9a32", "#3a7a2a"][k % 3])
        b.box([x - 1.0, 12.8 - 1.4, z], [0.6, 2.8, 0.6], "#5a9a32")
        b.box([x - 1.0, 12.8 - 2.6, z + 0.4], [1.0, 0.8, 0.8], "#b8d86a")
    for (tx, tz) in ((58.0, 36.0), (72.0, 36.0), (58.0, 50.5), (72.0, 50.5), (58.0, 64.5), (72.0, 64.5)):
        b.box([tx, 0.4 + 2.6, tz], [8.0, 0.5, 3.0], WOOD_LIGHT)
        for dx in (-3.0, 3.0):
            b.box([tx + dx, 0.4 + 1.18, tz], [0.8, 2.35, 2.2], WOOD_DARK)
        for dz in (-2.3, 2.3):
            b.box([tx, 0.4 + 0.8, tz + dz], [7.0, 1.6, 1.0], WOOD)
    for k in range(3):
        b.cyl([78.6, 0.4 + 1.6, 32.0 + k * 3.2], [2.4, 3.2, 2.4], "#7a5030")
    for k in range(2):
        b.cyl([78.6, 0.4 + 3.2 + 1.2, 33.6 + k * 3.2], [2.0, 2.4, 2.0], "#6a4426")
    wall_sign(b, 65.0, 9.0, 28.5 - 0.35, 12.0, 1.8, sign_decal("THE TAVERN GARDEN", GREEN, GOLD, 6.7),
              "z-", GREEN)
    barrel_spot(b, 46.0, 0.0, 80.0)


def _rides(b: Area, s: Surfaces) -> None:
    """The rides: the Da Vinci wheel (four gondolas, turned by hand), and the
    beasts' carousel of unicorns, dragons and swans under its canopy."""
    # the wheel's frame: two trestle towers either side of the axle
    wx, wz, axle = 14.0, -76.0, 17.0
    s.reserve(rect(wx - 18.0, wx + 18.0, wz - 10.0, wz + 10.0))
    slab(b, rect(wx - 16.0, wx + 16.0, wz - 8.0, wz + 8.0), 0.6, 0.6, WOOD, studs=True)
    for dz in (-6.0, 6.0):
        for dx in (-3.0, 3.0):
            b.box([wx + dx, 0.6 + (axle - 0.6) / 2.0, wz + dz], [1.2, axle - 0.6, 1.2], TIMBER)
        b.box([wx, axle + 0.6, wz + dz], [7.2, 1.2, 1.2], TIMBER)
        b.box([wx, 6.0, wz + dz], [6.0, 0.8, 0.8], TIMBER)
        b.box([wx, 11.6, wz + dz], [6.0, 0.8, 0.8], TIMBER)
    b.cyl([wx, axle, wz], [1.4, 13.4, 1.4], "#4a4a52", material="metal", r=[math.pi / 2.0, 0.0, 0.0])
    # the loading step at the bottom of the wheel and the crank
    slab(b, rect(wx - 4.0, wx + 4.0, wz - 4.0, wz + 4.0), 1.4, 0.8, WOOD_LIGHT, studs=True)
    b.box([wx + 8.0, 2.4, wz - 7.0], [0.8, 3.6, 0.8], TIMBER)
    for dx in (-6.6, 6.6):
        b.box([wx + dx, 2.1, wz - 8.0 - 0.35], [0.6, 4.2, 0.6], TIMBER)
    wall_sign(b, wx, 5.0, wz - 8.0 - 0.35, 12.6, 1.6, sign_decal("DA VINCI'S WONDROUS WHEEL", WOOD_DARK, GOLD, 7.9),
              "z-", WOOD_DARK)
    # the carousel: its round plinth (a cross of boards), the centre post,
    # the canopy; the beasts are a rig
    cx, cz = 60.0, -52.0
    s.reserve(rect(cx - 13.0, cx + 13.0, cz - 13.0, cz + 13.0))
    b.box([cx, 0.5, cz], [22.0, 1.0, 14.0], "#8a2a2a", studs=True)
    b.box([cx, 0.5, cz + 9.0], [14.0, 1.0, 4.0], "#8a2a2a", studs=True)
    b.box([cx, 0.5, cz - 9.0], [14.0, 1.0, 4.0], "#8a2a2a", studs=True)
    b.cyl([cx, 1.0 + 7.0, cz], [2.4, 14.0, 2.4], GOLD)
    b.cyl([cx, 15.0 + 1.0, cz], [23.0, 2.0, 23.0], RED, collide=False)
    b.cone([cx, 17.0 + 3.5, cz], [24.0, 7.0, 24.0], WHITE, collide=False)
    b.sphere([cx, 24.0 + 0.8, cz], [2.0, 2.0, 2.0], GOLD, collide=False)
    b.box([cx, 1.1, cz - 13.5], [12.4, 2.2, 0.6], WOOD_DARK)
    wall_sign(b, cx, 3.0, cz - 13.5 - 0.35, 12.0, 1.6, sign_decal("THE BEASTS' CAROUSEL", RED, GOLD, 7.5), "z-", RED)
    barrel_spot(b, 36.0, 0.0, -100.0)


def _tiltyard(b: Area, s: Surfaces) -> None:
    """The tiltyard by the stables: the quintain at the end of its practice
    lane; the falconer's knoll with its perches and mews."""
    s.lay(rect(132.0, 198.0, 114.0, 134.0), 0.3, SAND, studs=True)
    s.reserve(rect(132.0, 198.0, 112.0, 136.0))
    for zz in (113.6, 134.4):
        for ry in (1.6, 3.0):
            b.box([165.0, ry, zz], [62.0, 0.5, 0.5], WHITE)
        for k in range(9):
            b.box([134.5 + k * 7.5, 2.0, zz], [0.8, 4.0, 0.8], WOOD_DARK)
    b.box([186.0, 3.0 + 2.0, 124.0], [1.2, 10.0, 1.2], TIMBER)
    b.box([186.0, 0.3 + 0.4, 124.0], [3.0, 0.8, 3.0], STONE_DARK)
    b.box([136.0, 0.3 + 1.4, 120.0], [1.0, 2.8, 4.0], WOOD)
    for k in range(3):
        b.cyl([136.65, 0.3 + 3.5, 118.6 + k * 1.4], [0.3, 7.0, 0.3], "#c8c8c8")
    # the falconer's knoll, the perches on it, the mews at its foot
    top = _knoll(b, 174.0, 84.0, 18.0, 11.0, 2, 2.0, [MEADOW, MEADOW_HI])
    s.reserve(rect(156.0, 192.0, 73.0, 95.0))
    for (px, pz) in ((170.0, 84.0), (178.0, 84.0)):
        b.box([px, top + 2.5, pz], [0.6, 5.0, 0.6], TIMBER)
        b.box([px, top + 5.2, pz], [2.4, 0.4, 0.4], TIMBER)
    mews = rect(142.0, 162.0, 60.0, 72.0)
    s.reserve(mews)
    building(b, mews, 0.0, 8.0, WOOD, roof_colour=THATCH, floor_colour="#8a7a5a",
             doors={"x+": [(62.0, 70.0, 7.0)]}, windows={"z+": [(146.0, 156.0, 3.0, 6.0)]}, lights="")
    threshold(b, mews, "x+", (62.0, 70.0))
    wall_sign(b, 152.0, 6.2, 60.0 - 0.35, 10.0, 1.4, sign_decal("THE MEWS", WOOD_DARK, WHITE, 7.1), "z-", WOOD_DARK)
    for k in range(3):
        b.box([145.0 + k * 4.0, 4.6, 69.8], [2.6, 0.3, 0.3], TIMBER)
    supply_ammo(b, 149.0, FLOOR, 65.0, "x+")


def _harvest(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The harvest field south-east of the lists: the hay-bale maze with the
    scarecrow at its heart, the pumpkin patch, the axe-throwing lanes and
    the picnic knoll."""
    # the maze: posts at the grid nodes, two courses of bales between them
    n, cell = 6, 12.0
    mx0, mz0 = 122.0, -190.0
    s.lay(rect(mx0, mx0 + n * cell, mz0, mz0 + n * cell), 0.2, "#b8a26a", studs=True)
    s.reserve(rect(mx0 - 2.0, mx0 + n * cell + 2.0, mz0 - 2.0, mz0 + n * cell + 2.0))
    walls = set()
    for i in range(n + 1):
        for j in range(n):
            walls.add(("v", i, j))
            walls.add(("h", j, i))
    seen = {(0, 0)}
    stack = [(0, 0)]
    order = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    while stack:
        i, j = stack[-1]
        nxt = [(i + di, j + dj) for di, dj in order
               if 0 <= i + di < n and 0 <= j + dj < n and (i + di, j + dj) not in seen]
        if not nxt:
            stack.pop()
            continue
        ni, nj = nxt[int(rng.random() * len(nxt))]
        if ni != i:
            walls.discard(("v", max(i, ni), j))
        else:
            walls.discard(("h", i, max(j, nj)))
        seen.add((ni, nj))
        stack.append((ni, nj))
    # the ways in (north side, two) and out (south side), and the heart
    for w in (("h", 1, n), ("h", 4, n), ("h", 2, 0), ("v", 3, 2), ("v", 3, 3), ("h", 2, 3), ("h", 3, 3)):
        walls.discard(w)
    nodes = set()
    for kind, a, c in walls:
        if kind == "v":
            nodes.update({(a, c), (a, c + 1)})
        else:
            nodes.update({(a, c), (a + 1, c)})
    for (i, j) in nodes:
        b.box([mx0 + i * cell, 2.6, mz0 + j * cell], [2.6, 5.2, 2.6], "#c8a84a", studs=True)
    for kind, a, c in walls:
        if kind == "v":
            x, za, zb = mx0 + a * cell, mz0 + c * cell + 1.3, mz0 + (c + 1) * cell - 1.3
            for ry, col in ((1.2, HAY), (3.6, "#d8b85a")):
                b.box([x, ry, (za + zb) / 2.0], [2.4, 2.4, zb - za], col, studs=True)
        else:
            z, xa, xb = mz0 + c * cell, mx0 + a * cell + 1.3, mx0 + (a + 1) * cell - 1.3
            for ry, col in ((1.2, HAY), (3.6, "#d8b85a")):
                b.box([(xa + xb) / 2.0, ry, z], [xb - xa, 2.4, 2.4], col, studs=True)
    hx, hz = mx0 + 3.0 * cell, mz0 + 3.0 * cell
    b.box([hx, 0.2 + 0.3, hz], [3.0, 0.6, 3.0], WOOD_DARK)
    b.box([hx, 0.8 + 5.0, hz], [0.6, 10.0, 0.6], TIMBER)
    b.box([hx, 0.8 + 7.4, hz], [6.0, 0.5, 0.5], TIMBER)
    wall_sign(b, mx0 + 2.5 * cell, 4.5, mz0 + n * cell + 1.6 + 0.35, 12.0, 1.8,
              sign_decal("YE MAZE OF HAY", HAY, "#5a3a1a", 6.7), "z+", HAY)
    b.box([mx0 + 2.5 * cell, 1.8, mz0 + n * cell + 1.6], [0.8, 3.6, 0.8], TIMBER)
    # the pumpkin patch: rows of them on their vines, some carved
    px0, px1, pz0, pz1 = 206.0, 266.0, -190.0, -132.0
    s.lay(rect(px0, px1, pz0, pz1), 0.3, "#6a5038", studs=True)
    for row in range(5):
        z = pz0 + 6.0 + row * 11.0
        b.box([(px0 + px1) / 2.0, 0.3 + 0.2, z], [px1 - px0 - 6.0, 0.4, 1.0], "#3a6a2a")
        for k in range(7):
            x = px0 + 5.0 + k * 8.4 + (row % 2) * 3.0
            if x > px1 - 4.0:
                continue
            sz = 1.8 + rng.random() * 1.6
            b.box([x, 0.3 + sz * 0.42, z + (1.0 if k % 2 else -1.0)], [sz * 1.2, sz * 0.84, sz * 1.1],
                  ["#e8762a", "#f08a2a", "#d8662a"][(k + row) % 3])
            b.box([x, 0.3 + sz * 0.84 + 0.3, z + (1.0 if k % 2 else -1.0)], [0.4, 0.6, 0.4], "#3a5a22")
    # the axe-throwing lanes: plank backstops, the oche, the target boards
    ax0, ax1 = 210.0, 266.0
    s.reserve(rect(ax0, ax1, -118.0, -74.0))
    for k in range(4):
        lx = ax0 + 4.0 + k * 13.6
        b.box([lx + 4.5, 5.0, -116.0], [10.0, 10.0, 1.2], WOOD_DARK)
        b.box([lx + 4.5, 4.6, -115.3], [5.0, 5.0, 0.2], "#c8a070")
        b.box([lx + 4.5, 4.6, -115.15], [3.0, 3.0, 0.1], "#c42b2a")
        b.box([lx + 4.5, 4.6, -115.05], [1.0, 1.0, 0.1], "#f4f2ea")
        if k < 3:
            b.box([lx + 11.3, 4.0, -108.0], [0.8, 8.0, 17.0], WOOD)
    b.box([(ax0 + ax1) / 2.0, 0.15, -96.0], [ax1 - ax0 - 6.0, 0.3, 0.6], "#c42b2a")
    wall_sign(b, (ax0 + ax1) / 2.0, 11.0, -116.0, 22.0, 2.0,
              sign_decal("AXE THROWING  5 THROWS A CROWN", WOOD_DARK, GOLD, 11.0), "z+", WOOD_DARK)
    supply_ammo(b, 246.0, 0.0, -82.0, "z+")
    # the picnic knoll between the bleachers and the maze
    top = _knoll(b, 150.0, -90.0, 28.0, 14.0, 3, 2.0, [MEADOW, MEADOW_HI, "#82b048"])
    s.reserve(rect(122.0, 178.0, -104.0, -76.0))
    for k, (x, z, c) in enumerate(((144.0, -90.0, RED), (155.0, -88.0, BLUE))):
        b.box([x, top + 0.05, z], [6.0, 0.1, 5.0], c, collide=False)
        b.box([x + 1.0, top + 0.1 + 0.8, z + 0.6], [2.4, 1.6, 1.6], "#a87a3a")
    barrel_spot(b, 200.0, 0.0, -150.0)


def _witch(b: Area, s: Surfaces) -> None:
    """Mother Grimm's: a crooked hut at the end of the green with its
    cauldron on the fire outside, a broom, the pumpkins on the step."""
    h = rect(-262.0, -244.0, -78.0, -60.0)
    s.reserve(rect(-266.0, -228.0, -82.0, -54.0))
    building(b, h, 0.0, 9.0, "#5a4a5a", roof_colour="#3a2a3a", floor_colour="#4a3a3a",
             doors={"x+": [(-72.0, -66.0, 7.6)]}, windows={"z-": [(-256.0, -250.0, 3.6, 6.6)]},
             glass=True, lights="#8aff6a")
    threshold(b, h, "x+", (-72.0, -66.0))
    for k in range(5):
        w = 20.0 - k * 4.0
        b.box([(h[0] + h[1]) / 2.0 + k * 0.6, 9.0 + 1.2 + k * 1.6 + 0.8, (h[2] + h[3]) / 2.0 - k * 0.4],
              [w, 1.6, w], ["#3a2a3a", "#4a3a2a"][k % 2])
    b.box([-248.0, 17.5, -73.4], [2.4, 5.0, 2.4], STONE_DARK)
    # the cauldron on its tripod over the fire
    cx, cz = -238.0, -69.0
    b.box([cx, 0.3, cz], [4.0, 0.6, 4.0], "#3a3030")
    b.cyl([cx, 0.6 + 1.6, cz], [3.6, 3.2, 3.6], "#1e1e22", material="metal")
    for dx in (-2.6, 2.6):
        b.box([cx + dx, 3.2, cz], [0.4, 6.4, 0.4], TIMBER)
    b.box([cx, 6.6, cz], [5.6, 0.4, 0.4], TIMBER)
    b.box([-243.4, 3.0, -63.0], [0.4, 6.0, 0.4], "#6a4a2a")
    b.box([-243.4, 0.6, -63.0], [1.6, 1.2, 1.6], "#c8a050")
    for (x, z, sz) in ((-241.0, -74.6, 2.2), (-241.2, -77.4, 1.6), (-240.6, -58.0, 1.8)):
        b.box([x, sz * 0.42, z], [sz * 1.2, sz * 0.84, sz * 1.1], "#e8762a")
    wall_sign(b, -253.0, 7.8, h[2] - 0.35, 10.0, 1.4, sign_decal("POTIONS & CURSES", "#3a2a3a", "#8aff6a", 7.1),
              "z-", "#3a2a3a")


def _postmill(b: Area, s: Surfaces) -> None:
    """The post mill on its hill outside the palisade: the roundhouse and
    the post; the whole body (a rig) turns to the wind on it."""
    mx, mz = -190.0, -240.0
    s.reserve(rect(mx - 28.0, mx + 28.0, mz - 22.0, mz + 22.0))
    top = _knoll(b, mx, mz, 26.0, 20.0, 3, 2.5, [MEADOW, MEADOW_HI, "#82b048"])
    b.box([mx, top + 3.0, mz], [9.0, 6.0, 9.0], STONE)
    b.box([mx, top + 6.0 + 0.4, mz], [10.0, 0.8, 10.0], STONE_DARK)
    b.cyl([mx, top + 6.8 + 2.0, mz], [2.2, 4.0, 2.2], TIMBER)
    b.box([mx + 4.55, top + 1.2, mz - 2.0], [0.2, 2.4, 2.6], "#2a2a2a")
    for k in range(3):
        b.box([mx + 5.8, top + 0.3, mz + 2.0 - k * 2.5], [1.4, 0.6, 1.2], WHITE)


def _brook(b: Area, s: Surfaces) -> None:
    """The brook out of the pond, and the footbridge over it -- held by
    a knight who has lost both his arms, and minds."""
    x0, x1, z0, z1 = BROOK
    slab(b, BROOK, -2.4, 2.6, "#4a5a3a", studs=True)
    b.water((x0 + x1) / 2.0, (z0 + z1) / 2.0, x1 - x0, z1 - z0, -0.8, "#4a8aa0")
    bx0, bx1 = -170.0, -162.0
    s.reserve(rect(bx0 - 1.0, bx1 + 1.0, z0 - 4.0, z1 + 4.0))
    slab(b, rect(bx0, bx1, z0 - 2.0, z1 + 2.0), 0.6, 0.6, WOOD_LIGHT, studs=True)
    slab(b, rect(bx0, bx1, z0 + 1.0, z1 - 1.0), 1.2, 0.6, WOOD_LIGHT, studs=True)
    for xx in (bx0 + 0.3, bx1 - 0.3):
        for zz in (z0 - 1.7, z1 + 1.7):
            b.box([xx, 0.6 + 1.8, zz], [0.6, 3.6, 0.6], TIMBER)
        b.box([xx, 0.6 + 3.3, (z0 + z1) / 2.0], [0.4, 0.4, z1 - z0 + 2.8], TIMBER)
    b.box([bx0 - 4.0, 2.4, z0 - 6.0], [0.6, 4.8, 0.6], TIMBER)
    wall_sign(b, bx0 - 4.0, 5.6, z0 - 6.0 - 0.65, 6.0, 1.6, sign_decal("NONE SHALL PASS", WHITE, "#1b1b1b", 3.75),
              "z-", WHITE)
    # (the knight's arms, where they fell, are drawn with him: the
    # renfaire_black_knight rig, arm_p and arm2_p)


def _barrow(b: Area, s: Surfaces) -> None:
    """An old barrow in the greenwood: a turf hill with a stone doorway into
    the dark, bones on the grass in front of it.  Something white lives
    there."""
    cx, cz = -128.0, 258.0
    s.reserve(rect(cx - 16.0, cx + 16.0, cz - 12.0, cz + 12.0))
    tier_stack(b, [[rect(cx - 14.0, cx + 14.0, cz - 9.0, cz + 10.0)], [rect(cx - 11.0, cx + 11.0, cz - 6.0, cz + 8.0)],
                   [rect(cx - 7.0, cx + 7.0, cz - 3.0, cz + 6.0)]], 0.0, [3.0], [MEADOW, MEADOW_HI, "#82b048"])
    b.box([cx, 4.0, cz - 9.7], [16.0, 8.0, 1.4], STONE_DARK)
    for dx in (-3.6, 3.6):
        b.box([cx + dx, 3.6, cz - 11.2], [1.6, 7.2, 1.6], STONE)
    b.box([cx, 7.9, cz - 11.3], [9.6, 1.4, 1.8], STONE)
    b.box([cx, 3.4, cz - 10.45], [5.6, 6.8, 0.1], "#0e0c0c")
    for k, (dx, dz) in enumerate(((-6.0, -14.0), (-2.0, -16.0), (3.0, -13.0), (6.4, -15.4), (0.4, -18.0))):
        b.box([cx + dx, 0.25, cz + dz], [2.0 if k % 2 else 0.6, 0.5, 0.6 if k % 2 else 2.0], "#e8e2d0")
    b.sphere([cx + 4.4, 0.6, cz - 12.6], [1.2, 1.2, 1.2], "#e8e2d0")
    b.box([cx - 8.0, 1.6, cz - 13.0], [0.4, 3.2, 0.4], TIMBER)
    wall_sign(b, cx - 8.0, 3.6, cz - 13.0 - 0.55, 6.0, 1.4, sign_decal("BEWARE THE BEAST", WHITE, "#8a1a1a", 4.3),
              "z-", WHITE)


def _gibbet(b: Area, s: Surfaces) -> None:
    """The gibbet at the greenwood's edge (it came with the faire, from a
    haunted-house supplier; the cage swings on its own)."""
    gx, gz = -136.0, 108.0
    b.box([gx, 0.5, gz], [3.0, 1.0, 3.0], STONE_DARK)
    b.box([gx, 1.0 + 8.0, gz], [1.0, 16.0, 1.0], TIMBER)
    b.box([gx + 3.0, 16.6, gz], [7.0, 0.8, 0.8], TIMBER)


def _tourney_camp(b: Area, s: Surfaces) -> None:
    """The knights' camp behind Pudding Lane: their tents round a fire, the
    armour on its stands, the weapons rack, the squires' laundry."""
    s.reserve(rect(-98.0, -56.0, -106.0, -48.0))
    for (cx, cz, c1, c2, side) in ((-90.0, -96.0, RED, WHITE, "z+"), (-62.0, -96.0, BLUE, GOLD, "z+"),
                                   (-90.0, -58.0, GREEN, WHITE, "z-"), (-62.0, -58.0, PURPLE, GOLD, "z-")):
        _striped(b, rect(cx - 5.0, cx + 5.0, cz - 5.0, cz + 5.0), 0.0, 6.0, c1, c2,
                 doors={side: [(cx - 2.0, cx + 2.0, 5.4)]}, lights="")
    fx, fz = -76.0, -77.0
    for k in range(6):
        a = k / 6.0 * math.pi * 2.0
        b.box([fx + math.cos(a) * 2.2, 0.35, fz + math.sin(a) * 2.2], [1.2, 0.7, 1.2], STONE_DARK)
    b.box([fx, 0.25, fz], [2.4, 0.5, 2.4], "#3a3030")
    for (lx, lz, along) in ((fx - 6.0, fz, "z"), (fx + 6.0, fz, "z"), (fx, fz + 6.0, "x")):
        b.box([lx, 0.7, lz], [1.4, 1.4, 5.0] if along == "z" else [5.0, 1.4, 1.4], "#6a4a2a")
    # the armour stands: a cross of timber with a cuirass and a helm on it
    for k, (ax, az) in enumerate(((-82.0, -86.0), (-70.0, -86.0), (-82.0, -68.0))):
        b.box([ax, 0.3, az], [2.2, 0.6, 2.2], WOOD_DARK)
        b.box([ax, 0.6 + 2.6, az], [0.5, 5.2, 0.5], TIMBER)
        b.box([ax, 4.2, az], [2.2, 2.4, 1.4], "#a8acb4", material="metal")
        b.box([ax, 5.8 + 0.1, az], [1.2, 1.2, 1.2], "#8a8e96", material="metal")
        b.box([ax, 4.2, az + 0.75], [1.4, 1.2, 0.1], [RED, BLUE, GOLD][k])
    b.box([-66.0, 2.4, -70.0], [0.6, 4.8, 6.0], WOOD)
    for k in range(4):
        b.box([-65.5, 2.8, -72.4 + k * 1.6], [0.4, 5.6, 0.3], "#c8c8cc", material="metal")
    barrel_spot(b, -93.0, 0.0, -77.0)


def _crew_camp(b: Area, s: Surfaces) -> None:
    """Behind the castle, out of the visitors' sight: where the cast and
    crew live for the season -- campers, a fire pit, a canopy, the truck."""
    s.reserve(rect(0.0, 96.0, 220.0, 272.0))
    for (x0, z0, c) in ((4.0, 244.0, "#e8e2d4"), (46.0, 250.0, "#d8c8a8")):
        rv = rect(x0, x0 + 22.0, z0, z0 + 10.0)
        building(b, rv, 1.0, 8.0, c, roof_colour="#b8b8b2", floor_colour="#7a7a72",
                 doors={"z-": [(x0 + 3.0, x0 + 9.0, 7.6)]},
                 windows={"z-": [(x0 + 12.0, x0 + 19.0, 4.0, 7.0)]}, glass=True, lights="#ffe8c0")
        threshold(b, rv, "z-", (x0 + 3.0, x0 + 9.0), y0=1.0)
        for (cx, cz) in ((x0 + 1.0, z0 + 1.0), (x0 + 21.0, z0 + 1.0), (x0 + 1.0, z0 + 9.0), (x0 + 21.0, z0 + 9.0)):
            b.box([cx, 0.5, cz], [1.2, 1.0, 1.2], CONCRETE)
        b.box([x0 + 1.65, 3.3, z0 - 0.08], [2.3, 0.6, 0.16], "#c42b2a")
        b.box([x0 + 15.35, 3.3, z0 - 0.08], [12.3, 0.6, 0.16], "#c42b2a")
        b.box([x0 + 6.0, 0.5, z0 - 1.6], [6.0, 1.0, 2.0], WOOD)
    # the fire pit and the camp chairs round it
    fx, fz = 34.0, 234.0
    for k in range(8):
        a = k / 8.0 * math.pi * 2.0
        b.box([fx + math.cos(a) * 2.6, 0.4, fz + math.sin(a) * 2.6], [1.2, 0.8, 1.2], STONE_DARK)
    b.box([fx, 0.25, fz], [3.0, 0.5, 3.0], "#3a3030")
    for k, (cx, cz, c) in enumerate(((fx - 6.0, fz + 1.0, BLUE), (fx + 6.0, fz - 1.0, GREEN), (fx + 1.0, fz + 6.0, RED),
                                     (fx - 2.0, fz - 6.0, GOLD))):
        b.box([cx, 1.15, cz], [2.0, 0.3, 2.0], c)
        b.box([cx, 0.5, cz], [1.6, 1.0, 1.6], "#4a4a52", material="metal")
    # the canopy over the costume rail
    cx0, cx1, cz0, cz1 = 70.0, 86.0, 226.0, 238.0
    for (px, pz) in ((cx0, cz0), (cx1, cz0), (cx0, cz1), (cx1, cz1)):
        b.box([px, 3.6, pz], [0.4, 7.2, 0.4], "#c8c8cc", material="metal")
    slab(b, rect(cx0 - 0.6, cx1 + 0.6, cz0 - 0.6, cz1 + 0.6), 7.6, 0.4, "#3a6aa8")
    b.box([78.0, 5.8, 232.0], [12.0, 0.3, 0.3], "#8a8e96", material="metal")
    for k in range(5):
        b.box([73.5 + k * 2.2, 3.65, 232.0], [1.8, 4.0, 1.2], [RED, PURPLE, GREEN, GOLD, BLUE][k])
    for x in (72.5, 83.5):
        b.box([x, 2.9, 232.0], [0.3, 5.8, 0.3], "#8a8e96", material="metal")
    car(b, 90.0, 252.0, "z", "#5a5a5a", y=0.0)
    b.box([28.0, 3.0, 224.0], [0.6, 6.0, 0.6], TIMBER)
    wall_sign(b, 28.0, 6.8, 224.0 - 0.65, 10.0, 1.6, sign_decal("CAST & CREW ONLY", "#1b1b1b", "#f2d23a", 6.25),
              "z-", "#1b1b1b")
    supply_med(b, 15.0, 1.0 + FLOOR, 250.7, "z-")


def _outside(b: Area, s: Surfaces) -> None:
    """Outside the palisade, the modern world: the faire's billboard, the
    queue barriers to the ticket windows, a row of portable toilets, the
    first-aid tent with the ambulance still at it."""
    # the billboard on its two legs, facing the road in
    bx, bz = -60.0, -214.0
    for dx in (-12.0, 12.0):
        b.box([bx + dx, 7.0, bz], [1.2, 14.0, 1.2], WOOD_DARK)
    b.box([bx, 17.0, bz], [30.0, 8.0, 1.0], GOLD)
    wall_sign(b, bx, 17.0, bz - 0.5 - 0.35, 28.0, 6.4,
              sign_decal("HARROWSHIRE FAIRE  WEEKENDS IN OCTOBER", RED, GOLD, 4.4), "z-", RED)
    # the queue barriers: posts and rails zig-zagging up to the gate
    for k in range(3):
        z = -206.0 - k * 5.0
        x0, x1 = (60.0, 78.0) if k % 2 == 0 else (64.0, 82.0)
        for x in (x0, x1):
            b.box([x, 1.6, z], [0.6, 3.2, 0.6], "#c8c8cc", material="metal")
        b.box([(x0 + x1) / 2.0, 2.6, z], [x1 - x0 - 0.6, 0.4, 0.3], "#c42b2a")
    # the portable toilets
    for k in range(4):
        x = -10.0 + k * 6.5
        b.box([x, 4.4, -222.0], [5.6, 8.8, 5.6], "#2a6ab8")
        b.box([x, 9.0, -222.0], [5.8, 0.4, 5.8], "#e8e8e8")
        b.box([x, 6.4, -219.15], [1.6, 0.6, 0.1], "#3ac83a", collide=False)
    # the first-aid tent and the ambulance
    t = rect(-92.0, -74.0, -234.0, -220.0)
    s.reserve(t)
    _striped(b, t, 0.0, 8.0, WHITE, RED, doors={"z+": [(-88.0, -78.0, 7.0)]}, cone=False, lights=WARM)
    supply_med(b, -83.0, 0.4, -231.5, "z+")
    car(b, -62.0, -240.0, "z", "#f2f2ee", y=0.0)
    barrel_spot(b, -96.0, 0.0, -214.0)


def _signpost(b: Area, x: float, z: float, arms: Sequence[Tuple[str, str]]) -> None:
    """A fingerpost: a post with an arm for each way, each a little sign."""
    b.box([x, 4.5, z], [0.8, 9.0, 0.8], TIMBER)
    b.box([x, 9.3, z], [1.2, 0.6, 1.2], GOLD)
    for k, (text, way) in enumerate(arms):
        y = 7.8 - k * 1.7
        decal = sign_decal(text, "#e8d8b0", "#3a2412", 5.0)
        if way in ("x-", "x+"):
            wall_sign(b, x + (-3.4 if way == "x-" else 3.4), y, z, 6.0, 1.2, decal, "z-", "#e8d8b0")
        else:
            wall_sign(b, x, y, z + (-3.4 if way == "z-" else 3.4), 6.0, 1.2, decal, "x+", "#e8d8b0")


def _props(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The things a faire leaves about: fingerposts at the crossroads, hay
    bales to sit on, handcarts, barrels and crates by the stalls, the face-
    in-the-hole board for photographs."""
    _signpost(b, -42.0, 12.0, [("TO YE MARKET", "x-"), ("TO YE CASTLE", "z+")])
    _signpost(b, 106.0, 14.0, [("TO YE JOUST", "x+"), ("TO YE GATE", "z-")])
    _signpost(b, -108.0, -46.0, [("PUDDING LANE", "z-"), ("TO YE GREEN", "x-")])
    _signpost(b, 108.0, -126.0, [("TO YE MAZE", "x+"), ("EXIT", "z-")])
    # the photo board: a painted knight and princess with holes for faces
    px, pz = 118.0, 44.0
    for dx in (-5.0, 5.0):
        b.box([px + dx, 4.0, pz + 0.5], [0.6, 8.0, 0.6], TIMBER)
    for (dx, c) in ((-2.6, "#a8acb4"), (2.6, "#e8b8d8")):
        b.box([px + dx, 3.2, pz], [5.0, 6.4, 0.4], c)
        b.box([px + dx, 6.9, pz], [3.0, 1.0, 0.4], c)
        b.box([px + dx, 5.4, pz - 0.21], [1.4, 1.4, 0.04], "#1a1a1a")
    b.box([px + 2.6, 7.9, pz], [2.0, 1.0, 0.4], GOLD)
    b.box([px - 2.6, 7.9, pz], [1.6, 1.0, 0.4], "#8a8e96")
    # hay bales to sit on round the lanes
    for (x, z, along) in ((-40.0, -14.0, "x"), (40.0, 18.0, "z"), (-140.0, 12.0, "x"), (-210.0, -12.0, "x"),
                          (110.0, -40.0, "z"), (76.0, -100.0, "x"), (-60.0, 106.0, "x"), (70.0, 106.0, "x"),
                          (128.0, 64.0, "z"), (-136.0, -132.0, "z")):
        b.box([x, 1.2, z], [5.0, 2.4, 2.6] if along == "x" else [2.6, 2.4, 5.0], HAY, studs=True)
    # handcarts
    for (x, z, c) in ((-48.0, -24.0, "#8a5a3a"), (108.0, 30.0, "#6a4a2a"), (-150.0, -64.0, "#7a5a3a"),
                      (44.0, -98.0, "#8a5a3a")):
        b.box([x, 2.2, z], [4.0, 1.6, 6.0], c)
        b.box([x, 3.4, z - 1.0], [3.6, 0.8, 2.6], [HAY, "#c8a050", "#e8762a", "#a8c84a"][int(x) % 4])
        for sx in (-1.0, 1.0):
            b.cyl([x + sx * 2.25, 1.6, z + 1.0], [3.2, 0.5, 3.2], WOOD_DARK, r=[0.0, 0.0, math.pi / 2.0])
        b.box([x, 1.6, z - 4.2], [0.4, 0.4, 2.6], WOOD_DARK)
    # barrels and crates by the stalls and the houses
    for (x, z) in ((-102.0, -50.0), (-132.0, -102.0), (-66.0, 44.0), (-140.0, -48.0), (-250.0, -12.0),
                   (112.0, -52.0)):
        b.cyl([x, 1.5, z], [2.6, 3.0, 2.6], "#7a5030")
        b.cyl([x + 2.8, 1.5, z + 0.4], [2.6, 3.0, 2.6], "#6a4426")
        crate(b, x + 1.2, 0.0, z - 3.0, 3.0, WOOD)


def _meadows(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Never a flat field: low turf hummocks wherever the meadow is bare --
    off every road, lane, floor, prop, point and spawn."""
    keep = list(s.laid) + [ROAD_N, ROAD_E, ROAD_W, ROAD_S, CHEAPSIDE, LISTS_PATH, LISTS_PATH2, PADDOCK,
                           rect(GATE_X[0], GATE_X[1], -276.0, -200.0), rect(20.0, 270.0, -276.0, -206.0),
                           rect(-108.0, -92.0, -196.0, -170.0), rect(10.0, 30.0, 4.0, 24.0),
                           rect(-138.0, -118.0, 236.0, 246.0)]
    solids = [box for box in b._solids() if box[1][1] > 0.05]
    spots = [(e["local"][0], e["local"][1]) for e in b.zspawns]
    for kind, entries in b.points.items():
        spots += [(e["p"][0] - b.ox, e["p"][2] - b.oz) for e in entries]
    spots += [(e["p"][0] - b.ox, e["p"][2] - b.oz) for e in b.safe]
    placed: List[Rect] = []
    colours = ["#76a640", "#82b048"]
    tries = 0
    while len(placed) < 60 and tries < 900:
        tries += 1
        cx, cz = rng.uniform(-262.0, 262.0), rng.uniform(-262.0, 262.0)
        rx, rz = rng.uniform(7.0, 16.0), rng.uniform(5.0, 11.0)
        box = rect(cx - rx - 2.0, cx + rx + 2.0, cz - rz - 2.0, cz + rz + 2.0)
        if any(box[0] < r[1] and box[1] > r[0] and box[2] < r[3] and box[3] > r[2] for r in keep + placed):
            continue
        if any(box[0] < hi[0] and box[1] > lo[0] and box[2] < hi[2] and box[3] > lo[2] for lo, hi in solids):
            continue
        if any(box[0] - 4.0 < x < box[1] + 4.0 and box[2] - 4.0 < z < box[3] + 4.0 for x, z in spots):
            continue
        levels = 2 if rz > 8.0 else 1
        tiers = [ellipse_rects(cx, cz, rx, rz, 3.0)]
        if levels == 2:
            tiers.append(ellipse_rects(cx, cz, rx * 0.55, rz * 0.55, 3.0))
        tiers = [t for t in tiers if t]
        if not tiers:
            continue
        tier_stack(b, tiers, 0.0, [0.8], colours[len(placed) % 2:] + colours)
        placed.append(box)


# ================================================================== rigs
def _rigs(b: Area) -> None:
    mx, mz = MAYPOLE
    b.rig("renfaire_maypole", mx, PLAZA_Y + 2.4 + 34.0, mz, 0.0, n=12, r=12.0, base=PLAZA_Y + 2.4)
    b.rig("renfaire_joust", 190.0, 0.3, 0.0, 0.0, x0=146.0, x1=234.0, lane=5.0)
    b.rig("renfaire_banners", 0.0, 0.0, 0.0, 0.0,
          points=[[-60.0, TOP + 24.0 + 14.0, 150.0], [60.0, TOP + 24.0 + 14.0, 150.0],
                  [0.0, TOP + 20.0 + 2.8, 148.6], [118.0, 9.0 + 0.6 + 12.0 + 3.0, 0.0],
                  [262.0, 9.0 + 0.6 + 12.0 + 3.0, 0.0], [190.0, ROYAL_Y + 12.6 + 5.4, 51.0],
                  [GATE_X[0] - 3.0, 18.0 + 6.0, PALISADE_Z], [GATE_X[1] + 3.0, 18.0 + 6.0, PALISADE_Z]],
          colours=[BLUE, RED, GOLD, RED, BLUE, PURPLE, RED, GOLD])
    b.rig("renfaire_portcullis", 0.0, TOP + 12.0, FACADE_Z[0] - 0.2, 0.0, w=14.0, h=12.0)
    b.rig("renfaire_dragon", (FLOAT[0] + FLOAT[1]) / 2.0, 16.0, FLOAT[2] + 6.0, math.pi)
    b.rig("renfaire_trebuchet", TREB[0], 4.0 + 17.4, TREB[1], 0.0,
          target_p=[(ISLE[0] + ISLE[1]) / 2.0 + 14.0, -0.8, (ISLE[2] + ISLE[3]) / 2.0 - 10.0])
    b.rig("renfaire_forge", -96.0, 4.6 + 0.6, -38.5, 0.0, anvil_p=[-84.0, 0.6 + 3.3, -30.0])
    b.rig("renfaire_puppets", -176.0, 9.0, -96.0 + 3.0 + 0.2, 0.0)
    b.rig("renfaire_stocks", -200.0, 1.2, -124.0, 0.0)
    b.rig("renfaire_crystal", -170.0, 3.0 + FLOOR + 2.8 + 1.3, 116.0, 0.0)
    b.rig("renfaire_sword", -224.0, 10.4, 143.0, 0.0)
    b.rig("renfaire_ghost_knight", (CHESS[0] + CHESS[1]) / 2.0, 0.8, (CHESS[2] + CHESS[3]) / 2.0, 0.0,
          area=list(CHESS))
    b.rig("renfaire_mud", (MUDPIT[0] + MUDPIT[1]) / 2.0, -0.7, (MUDPIT[2] + MUDPIT[3]) / 2.0, 0.0, area=list(MUDPIT))
    b.rig("renfaire_flames", 0.0, 0.0, 0.0, 0.0,
          points=[[-32.0, PLAZA_Y + 4.8, -36.0], [32.0, PLAZA_Y + 4.8, -36.0], [-32.0, PLAZA_Y + 4.8, 26.0],
                  [32.0, PLAZA_Y + 4.8, 26.0], [-16.0, 4.8, 96.0], [16.0, 4.8, 96.0],
                  [-60.0, 9.8, 12.0], [-60.0, 9.8, -12.0], [-130.0, 9.8, 12.0], [-190.0, 9.8, -12.0],
                  [-250.0, 9.8, 12.0], [60.0, 9.8, 12.0], [108.0, 9.8, -12.0], [80.0, 9.8, 106.0],
                  [-40.0, 9.8, 106.0], [-132.0, 9.8, 60.0], [-132.0, 9.8, -60.0], [80.0, 9.8, -60.0],
                  [80.0, 9.8, -140.0]],
          hearth_p=[38.6, PLAZA_Y + FLOOR, 47.0], forge_p=[-96.0, 0.6 + 4.6 + 0.6, -38.5])
    b.rig("renfaire_bunting", 0.0, 0.0, 0.0, 0.0,
          runs=[[-268.0, -10.0, -38.0, -10.0], [-268.0, 10.0, -38.0, 10.0], [-130.0, -100.0, -130.0, -52.0],
                [-110.0, -100.0, -110.0, -52.0], [-36.0, -40.0, 36.0, -40.0], [-36.0, 30.0, 36.0, 30.0]],
          h=12.0)
    b.rig("renfaire_horses", 234.0, 0.0, 123.0, 0.0, area=list(PADDOCK), n=4)
    b.rig("renfaire_flock", -36.0, 0.0, -156.0, 0.0, area=[ZOO[0] + 3.0, -14.0, -172.0, ZOO[3] - 3.0], n=6)
    b.rig("renfaire_goats", 20.0, 0.0, -166.0, 0.0, area=[-8.0, ZOO[1] - 3.0, ZOO[2] + 3.0, ZOO[3] - 3.0], n=4)
    b.rig("renfaire_rooks", 0.0, TOP + 30.0, 150.0, 0.0, n=8, r=50.0)
    b.rig("renfaire_jester", 20.0, PLAZA_Y, 14.0, 0.0)
    b.rig("renfaire_dunk", -238.0, 9.4, -160.0, 0.0, target_p=[-222.0, 8.6, -160.0])
    b.rig("renfaire_privy", -190.0 + 8.0, 0.0, -188.0 + 3.0, 0.0)
    b.rig("renfaire_cannon", 60.0, TOP + 24.0, 150.0 - 8.0, 0.0)
    b.rig("renfaire_heralds", 190.0, ROYAL_Y, 46.0, 0.0)
    # the rest of the faire
    b.rig("renfaire_davinci", 14.0, 17.0, -76.0, 0.0, r=12.5, n=4)
    b.rig("renfaire_carousel", 60.0, 1.0, -52.0, 0.0, r=8.0, n=8)
    b.rig("renfaire_quintain", 186.0, 10.0, 124.0, 0.0)
    b.rig("renfaire_falcon", 170.0, 9.4, 84.0, 0.0, r=34.0)
    b.rig("renfaire_postmill", -190.0, 18.3, -240.0, 0.0)
    b.rig("renfaire_cauldron", -238.0, 3.8, -69.0, 0.0, bar=6.4)
    b.rig("renfaire_pumpkins", 0.0, 0.0, 0.0, 0.0,
          points=[[215.0, 0.3, -178.5], [238.0, 0.3, -167.5], [226.0, 0.3, -145.5], [252.0, 0.3, -156.5],
                  [-240.6, 0.0, -62.0], [-11.0, 0.0, 36.0], [11.0, 0.0, 36.0], [76.0, 0.0, -194.0],
                  [108.0, 0.0, -194.0], [158.0, 0.2, -148.0]])
    b.rig("renfaire_scarecrow", 158.0, 0.8, -154.0, 0.0)
    b.rig("renfaire_gibbet", -130.5, 16.2, 108.0, 0.0)
    # the Black Knight on his bridge, his arms where they fell: one on the
    # boards, one in the grass past the bridge's end
    bx0, bx1, z1 = -170.0, -162.0, BROOK[3]
    b.rig("renfaire_black_knight", -166.0, 1.2, 143.0, math.pi, arm_p=(bx0 + 1.6, 1.2, z1 - 2.4),
          arm2_p=(bx1 + 2.2, 0.0, z1 + 3.0))
    b.rig("renfaire_rabbit", -128.0, 0.0, 243.0, 0.0, area=[-138.0, -118.0, 236.0, 246.0])
    b.rig("renfaire_spit", -52.0, 5.2, 64.0, 0.0)
    b.rig("renfaire_ponies", 62.0, 0.25, -160.0, 0.0, r=7.0, n=3)
    b.rig("renfaire_smoke", 0.0, 0.0, 0.0, 0.0,
          points=[[41.0, PLAZA_Y + HALL_H + 1.2 + 9.4, 47.0], [-96.0, 16.6, -41.8], [-248.0, 20.0, -73.4],
                  [-168.0, 17.0, 124.0]])
    b.rig("renfaire_axes", 238.0, 0.0, -96.0, 0.0,
          points=[[218.5, 4.6, -115.0], [232.1, 4.6, -115.0], [245.7, 4.6, -115.0], [259.3, 4.6, -115.0]])
    b.rig("renfaire_arrows", -188.0, 0.0, 214.0, 0.0,
          points=[[-212.0, 5.0, 265.4], [-196.0, 5.0, 265.4], [-180.0, 5.0, 265.4], [-164.0, 5.0, 265.4]])
    b.rig("chickens", -100.0, 0.0, -182.0, 0.0, area=[-108.0, -92.0, -196.0, -170.0], n=7)
    b.rig("pigs", -36.0, 0.0, -184.0, 0.0, area=[-57.0, -14.0, -193.0, -176.0], n=3)
    b.rig("weathervane", -77.0, 15.4, -180.0, 0.0)
    b.rig("renfaire_banners", 0.0, 0.0, 0.0, 0.0,
          points=[[-38.0, PLAZA_Y + HALL_H + 1.2 + 8.0 + 8.0, 60.0], [38.0, PLAZA_Y + HALL_H + 1.2 + 8.0 + 8.0, 60.0],
                  [-78.0, 20.8, 66.0], [-251.0, 30.6, 67.0], [206.0, 21.4, 84.0], [262.0, 21.4, 84.0],
                  [60.0, 28.6, -52.0]],
          colours=[RED, GOLD, GREEN, PURPLE, BLUE, RED, GOLD])
    b.rig("renfaire_bunting", 0.0, 0.0, 0.0, 0.0,
          runs=[[51.0, 29.0, 79.0, 29.0], [51.0, 71.0, 79.0, 71.0], [-240.0, 54.5, -240.0, 79.5],
                [-98.0, 50.0, -58.0, 50.0]],
          h=9.0)


# ================================================================ spawns
def _zombie_spawns(b: Area) -> None:
    # the parking field and the road in
    for (x, z) in ((40.0, -272.0), (110.0, -272.0), (180.0, -272.0), (250.0, -272.0), (-20.0, -272.0)):
        b.zombie_spawn(x, z, "")
    # the wood along the west and the south-west
    for (x, z) in ((-272.0, -214.0), (-270.0, -40.0), (-270.0, 80.0), (-200.0, -270.0)):
        b.zombie_spawn(x, z, "")
    # the greenwood and the north edge behind the castle
    for (x, z) in ((-232.0, 272.0), (-90.0, 272.0), (0.0, 228.0), (60.0, 228.0), (-270.0, 172.0)):
        b.zombie_spawn(x, z, "")
    # the east wood, the paddock's end, the mud pit
    for (x, z) in ((272.0, 240.0), (272.0, 170.0), (272.0, 30.0), (272.0, -60.0), (272.0, -150.0)):
        b.zombie_spawn(x, z, "")
    for (x, z) in ((222.0, 196.0), (244.0, 218.0)):
        b.zombie_spawn(x, z, "mud", y=-2.6)
    # the pond
    for (x, z) in ((-244.0, 160.0), (-204.0, 124.0)):
        b.zombie_spawn(x, z, "water", y=-3.0)
    # the lane ends
    for (x, z) in ((150.0, 260.0), (-260.0, -150.0), (180.0, 110.0)):
        b.zombie_spawn(x, z, "")
