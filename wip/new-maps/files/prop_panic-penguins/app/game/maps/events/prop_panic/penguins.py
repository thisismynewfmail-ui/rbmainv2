"""Penguin Station Zero -- an Antarctic base in blizzard season, overrun by
its neighbours: candy-coloured modules on stilts over blue ice, strung
together by tube corridors, the snow piled to the back door, the midnight
sun low and pink over the sea -- and penguins, who come to look at anything
that keeps still.

Plan (north is -z; the modules' floors are at 10, their roofs at 22.6)::

    z -130  ####  ice cliffs  ##  the back drift (up to 9.6)  ##  turbines ####
            NUNATAK          RADIO --- THE OLD HUT ------- SICK BAY
    z  -90  observatory     (roof     (1911, inside         |      PENGUHENGE
            (23.8), a stair  walk)     a glass hall)        |      (on the ridge)
    z  -60  up the rock |     |            |     tank farm  |
            the ice     |   BUNK PODS -- MESS HALL ------ GREENHOUSE DOME
    z  -20  chute, the  |     |      (loft 19, roof 28.6)  (jungle at 1.2,
            chairlift   |     |      the curling rink      gallery at 10)
    z   10  snowmen on  |     |      under it   \\______    warm pools >
            parade      |   ICE-CORE   front deck      \\   
    z   40              |   LIBRARY    grand stair    GARAGE    the plane
            THE CRECHE  |   (the       THE SOUTH POLE  (rocket  (over the
    z   70  pool, bell  |    shaft)    flags, a window  sled)    crevasse)
            the burrow       |         in the ice   ARRIVALS (the pen)
    z  105  ~~~~~~~~~~~~  the edge of the ice: floes, a seal hole  ~~~~~~~~

Under the ice (floor -20, 14 high): the shaft comes down from the library,
the burrow from the creche, the crevasse from under the plane's nose; they
meet in the blue cathedral round the First Penguin, frozen looking up at the
window in the pole; the penguins' own board room is off it.

The twist is the huddle (app/game/worlds/area_rules/prop_panic/penguins.py):
a flock of real penguins wanders the station and gathers round any hider that
has kept still too long.
"""
from __future__ import annotations

import math
import random
from contextlib import contextmanager
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, ground, letters, rect, sign_decal, slab, strip_light, wall_sign
from . import catalogue as cat
from . import furniture as fx
from .catalogue import B, C, K, M, R, S, place, stamp
from .grounds import Spots, flat, rail, rig, room
from .rooms import covering, openings, pen_door, tiled, window

HALF = (150.0, 130.0)
SKY = {"top": "#8c98fa", "horizon": "#ffc8d4", "sun": [-0.55, 0.50, 0.68], "clouds": 0.42, "tint": "#ffdcc8"}
AMBIENT = "#e0dcf0"
GROUND = "#b4ecff"
FOG = 1000.0

# ---------------------------------------------------------------- palette
SNOW = "#fff9f6"
SNOW_TINTS = ("#e4f2fc", "#ecf4fc", "#f3f6fc", "#f9f6fa", "#fdf6f8", "#fff5f5", "#fff4f0", "#fff2ec")
ICE = "#b4ecff"
ICE_MID = "#6fc0f0"
ICE_DEEP = "#3a8ed8"
ICE_DARK = "#2464b4"
GLOW = "#6af4ff"
ROCK = "#5a5270"
ROCK_LIGHT = "#706888"
ROCK_DARK = "#443e58"
RED = "#e8322a"
ORANGE = "#ff8a1e"
YELLOW = "#ffc81e"
LIME = "#9ade2a"
GREEN = "#2aa84a"
TEAL = "#14b8b0"
BLUE = "#2a78f0"
VIOLET = "#8a4ae8"
PINK = "#ff6aa8"
WHITE = "#f8f8f4"
CREAM = "#fff0d4"
DARK = "#2c3142"
STEEL = "#a4b0c0"
STEEL_DARK = "#5c667a"
CHROME = "#dfe6ee"
WOOD = "#8a5a34"
WOOD_DARK = "#5e3c22"
WOOD_LIGHT = "#b8824e"
WARM = "#ffdf9a"
GOLD = "#f0b832"
GLASS = "#bfe8ff"
SEA = "#2f7ae0"

Rect = Tuple[float, float, float, float]
Band = Tuple[float, float, float, float]        # z0, z1, x0, x1
Hole = Tuple[float, float, float, float]        # start, end, bottom, top

# ---------------------------------------------------------------- the plan
F, HEAD, ROOF = 10.0, 21.4, 22.6                # a module's floor, its ceiling, the top of its roof
DOOR_H = 8.4
T = 1.2                                         # outer walls
TUBE_TOP = F + 9.4                              # the roof walk along a tube
LOFT, MESS_CEIL, MESS_ROOF = 19.0, 27.4, 28.6
CAVE, CAVE_TOP = -20.0, -6.0
SEA_Z = 105.0                                   # the edge of the ice

MESS = rect(-26.0, 26.0, -46.0, 0.0)
BUNKS = rect(-86.0, -46.0, -37.0, -7.0)
HERITAGE = rect(-30.0, 30.0, -114.0, -68.0)
RADIO = rect(-80.0, -52.0, -102.0, -74.0)
SICK = rect(66.0, 98.0, -106.0, -78.0)
LIBRARY = rect(-84.0, -42.0, 18.0, 56.0)
GARAGE = rect(42.0, 90.0, 24.0, 66.0)
DOME = (92.0, -20.0)                            # its middle; 30 to its straight sides
ARRIVALS = rect(26.0, 54.0, 76.0, 98.0)
NUNATAK = rect(-150.0, -92.0, -130.0, -66.0)
CRAG = 22.6                                     # the top of the rock
SEEN = (-122.0, -102.0)                         # the observatory's middle
HENGE = (124.0, -96.0)
POLE = (-4.0, 62.0)
POOL = (-110.0, 72.0)
CAMP_X = -104.0                                 # the chairlift's line
PLANE_X = 122.0
SHAFT = rect(-74.0, -52.0, 29.0, 51.0)          # the drill's shaft, library to cave
BURROW = rect(-98.0, -90.0, 56.0, 84.0)         # the penguins' own way down
CREVASSE = rect(104.0, 146.0, 86.0, 98.0)
PANE = rect(-11.0, 3.0, 56.0, 68.0)             # the window in the ice
VAULT = rect(-26.0, 18.0, 42.0, 84.0)           # over the First Penguin the ice is thinner: here ...
CROWN = rect(-19.0, 11.0, 47.0, 78.0)           # ... and thinnest here
VAULT_TOP, CROWN_TOP = -3.8, -2.2
CATHEDRAL = rect(-44.0, 34.0, 38.0, 94.0)
BOARDROOM = rect(42.0, 66.0, 48.0, 70.0)
FIRST = (-4.0, 62.0)                            # the First Penguin

# the tubes: axis, the line they run on, from, to, colour
TUBES = [
    ("x", -22.0, -46.0, -26.0, ORANGE),         # bunks - mess
    ("x", -22.0, 26.0, 62.0, LIME),             # mess - dome
    ("z", 0.0, -68.0, -46.0, RED),              # the old hut - mess
    ("x", -88.0, -52.0, -30.0, VIOLET),         # radio - the old hut
    ("x", -92.0, 30.0, 66.0, TEAL),             # the old hut - sick bay
    ("z", 87.0, -78.0, -50.0, TEAL),            # sick bay - dome
    ("z", -66.0, -74.0, -37.0, VIOLET),         # radio - bunks
    ("z", -66.0, -7.0, 18.0, BLUE),             # bunks - library
]


# ================================================================ shapes
"""Every building here is a *shape*: bands of rectangles from north to south
(z0, z1, x0, x1), each as wide as it is there.  Three bands make a box with
its corners notched, five a circle in steps -- and one set of functions lays
floors in them, runs walls round them and trims round the walls."""


def pod(area: Rect, c: float = 4.0) -> List[Band]:
    x0, x1, z0, z1 = area
    if c <= 0:
        return [(z0, z1, x0, x1)]
    return [(z0, z0 + c, x0 + c, x1 - c), (z0 + c, z1 - c, x0, x1), (z1 - c, z1, x0 + c, x1 - c)]


def disc(cx: float, cz: float, a: float, b_: float, c: float) -> List[Band]:
    """A circle in steps: ``c`` to its straight sides (each 2a wide), ``b_``
    to the corners between."""
    return [(cz - c, cz - b_, cx - a, cx + a), (cz - b_, cz - a, cx - b_, cx + b_), (cz - a, cz + a, cx - c, cx + c),
            (cz + a, cz + b_, cx - b_, cx + b_), (cz + b_, cz + c, cx - a, cx + a)]


def swell(bands: Sequence[Band], by: float) -> List[Band]:
    """The shape ``by`` bigger all round (or smaller)."""
    cuts = [bands[0][0] - by]
    for k in range(len(bands) - 1):
        joint = bands[k][1]
        narrower = (bands[k][3] - bands[k][2]) < (bands[k + 1][3] - bands[k + 1][2])
        cuts.append(joint - by if narrower else joint + by)
    cuts.append(bands[-1][1] + by)
    return [(cuts[k], cuts[k + 1], band[2] - by, band[3] + by) for k, band in enumerate(bands)]


def rects(bands: Sequence[Band]) -> List[Rect]:
    return [(x0, x1, z0, z1) for z0, z1, x0, x1 in bands]


def hull(b, bands: Sequence[Band], t: float, y0: float, y1: float, colour: str,
         holes: Optional[Dict[str, Sequence[Hole]]] = None, **kw) -> None:
    """A wall ``t`` thick round the inside of a shape's outline; ``holes`` are
    the doors and windows of its four straight sides."""
    holes = {side: [(a, c, bottom, min(top, y1)) for a, c, bottom, top in spans if bottom < y1 - 1e-6 and top > y0 + 1e-6]
             for side, spans in (holes or {}).items()}
    west, east = min(band[2] for band in bands), max(band[3] for band in bands)
    for z0, z1, x0, x1 in bands:
        openings(b, "z", x0 + t / 2.0, t, z0, z1, y0, y1, colour, holes.get("x-", ()) if x0 == west else (), **kw)
        openings(b, "z", x1 - t / 2.0, t, z0, z1, y0, y1, colour, holes.get("x+", ()) if x1 == east else (), **kw)
    z0, _, x0, x1 = bands[0]
    openings(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, y0, y1, colour, holes.get("z-", ()), **kw)
    _, z1, x0, x1 = bands[-1]
    openings(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y0, y1, colour, holes.get("z+", ()), **kw)
    for north, south in zip(bands, bands[1:]):
        joint = north[1]
        for a, c, sign in ((north[2], south[2], 1.0), (north[3], south[3], -1.0)):
            if abs(a - c) < 1e-6:
                continue
            # the step lies inside whichever band is the wider there
            wider_north = (a < c) if sign > 0 else (a > c)
            at = joint - t / 2.0 if wider_north else joint + t / 2.0
            lo, hi = min(a, c), max(a, c)
            lo, hi = (lo + t, hi + t) if sign > 0 else (lo - t, hi - t)
            openings(b, "x", at, t, lo, hi, y0, y1, colour, (), **kw)


def floor(b, bands: Sequence[Band], top: float, thick: float, colour: str, holes: Sequence[Rect] = (), **kw) -> None:
    for area in rects(bands):
        for piece in carve(area, list(holes)):
            slab(b, piece, top, thick, colour, **kw)


def rim(b, outer: Sequence[Band], inner: Sequence[Band], top: float, thick: float, colour: str, **kw) -> None:
    """The ledge between two shapes, one inside the other."""
    floor(b, outer, top, thick, colour, holes=rects(inner), **kw)


@contextmanager
def wrapped(b) -> Iterator[None]:
    """Decals on parts made in here go all the way round, not on one face."""
    n = len(b.parts)
    yield
    for part in b.parts[n:]:
        if part.get("dec"):
            part["dw"] = 1


@contextmanager
def ghostly(b) -> Iterator[None]:
    """Parts made in here are light and paint: nothing to walk into."""
    n = len(b.parts)
    yield
    for part in b.parts[n:]:
        part.pop("col", None)


def cube(b, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, **kw) -> Dict[str, Any]:
    """A box by its six faces."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def steps_up(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
             rise: float = 1.2, thick: float = 1.6, edge: str = "", rail_colour: str = "", rails: str = "both",
             rail_h: float = 3.0) -> None:
    """A stair of open steel treads (each ``thick`` deep, so there is no
    daylight between them), a bright nosing on each, a rail up either side."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    run, dy = (far - near) / n, (y1 - y0) / n
    base = min(y0, y1)
    ahead = 1.0 if far > near else -1.0
    for k in range(n):
        a, c = near + run * k, near + run * (k + 1)
        top = y0 + dy * (k + 1)
        th = min(thick, top - base) if top - base > 0.05 else 0.3
        lo_u, hi_u = min(a, c), max(a, c)
        nose = (a if dy > 0 else c) + (0.3 if dy > 0 else -0.3) * ahead
        if axis == "x":
            cube(b, lo_u, hi_u, top - th, top, lo, hi, colour)
            if edge:
                cube(b, nose - 0.2, nose + 0.2, top - 0.02, top + 0.05, lo + 0.4, hi - 0.4, edge, collide=False)
        else:
            cube(b, lo, hi, top - th, top, lo_u, hi_u, colour)
            if edge:
                cube(b, lo + 0.4, hi - 0.4, top - 0.02, top + 0.05, nose - 0.2, nose + 0.2, edge, collide=False)
        if rail_colour:
            for side, at in (("lo", lo + 0.2), ("hi", hi - 0.2)):
                if rails not in ("both", side):
                    continue
                if axis == "x":
                    cube(b, lo_u, hi_u, top, top + rail_h, at - 0.2, at + 0.2, rail_colour)
                else:
                    cube(b, at - 0.2, at + 0.2, top, top + rail_h, lo_u, hi_u, rail_colour)


def fence(b, axis: str, at: float, lo: float, hi: float, y: float, colour: str = CHROME, posts: str = "",
          h: float = 3.2, every: float = 5.0) -> None:
    """A railing: a kick board, a mid bar and a hand rail between posts (it
    all collides: one can lean on it, not walk through it)."""
    posts = posts or colour
    n = max(1, int(round((hi - lo) / every)))
    for k in range(n + 1):
        u = lo + 0.2 + (hi - lo - 0.4) * k / n
        p = [u, y + h / 2.0, at] if axis == "x" else [at, y + h / 2.0, u]
        b.box(p, [0.4, h, 0.4], posts)
    for y0, hh, t in ((0.12, 0.5, 0.2), (h * 0.55, 0.24, 0.2), (h - 0.3, 0.36, 0.3)):
        if axis == "x":
            cube(b, lo + 0.4, hi - 0.4, y + y0, y + y0 + hh, at - t / 2.0, at + t / 2.0, colour)
        else:
            cube(b, at - t / 2.0, at + t / 2.0, y + y0, y + y0 + hh, lo + 0.4, hi - 0.4, colour)


# ================================================================ the things that belong here
"""What there is to hide as that no other place has: field kit, science, the
explorers' stores and what the penguins have left lying about.  (Drawn at the
floor's height, front to +z; animals, stuffed or carved, are boxes.)"""
INK = "#262c44"                                 # a penguin's back
BEAK = "#ff9a1e"


def label(text: str, ground_: str, ink: str, aspect: float) -> str:
    return sign_decal(text, ground_, ink, aspect)


def _penguin_toy(y: float, scarf: str) -> List[cat.Part]:
    """A stuffed penguin sat on ``y``: stitched, stubby, always smiling."""
    return [B(-0.5, y, 0.3, 0.7, 0.26, 1.1, BEAK), B(0.5, y, 0.3, 0.7, 0.26, 1.1, BEAK),
            B(0.0, y + 0.2, 0.0, 1.7, 1.7, 1.3, INK), B(0.0, y + 0.3, 0.62, 1.2, 1.4, 0.14, WHITE),
            B(-0.95, y + 0.6, 0.0, 0.2, 1.1, 0.8, INK), B(0.95, y + 0.6, 0.0, 0.2, 1.1, 0.8, INK),
            B(0.0, y + 1.9, 0.0, 1.4, 0.95, 1.15, INK), B(-0.32, y + 2.05, 0.56, 0.46, 0.56, 0.1, WHITE),
            B(0.32, y + 2.05, 0.56, 0.46, 0.56, 0.1, WHITE), B(-0.3, y + 2.25, 0.6, 0.18, 0.2, 0.08, "#14161e"),
            B(0.3, y + 2.25, 0.6, 0.18, 0.2, 0.08, "#14161e"), B(0.0, y + 2.0, 0.72, 0.4, 0.22, 0.3, BEAK),
            B(0.0, y + 1.78, 0.0, 1.6, 0.26, 1.34, scarf), B(0.45, y + 1.0, 0.7, 0.34, 0.8, 0.12, scarf)]


def _husky(y: float, c: str, c2: str) -> List[cat.Part]:
    """A sled dog sitting up, carved in blocks."""
    return [B(0.0, y, -0.3, 1.2, 1.1, 1.9, c), B(0.0, y + 0.7, 0.35, 1.1, 1.3, 0.9, c), B(-0.32, y, 0.95, 0.36, 1.2, 0.4, c2),
            B(0.32, y, 0.95, 0.36, 1.2, 0.4, c2), B(0.0, y + 1.7, 0.55, 1.0, 0.9, 0.95, c), B(0.0, y + 1.72, 1.12, 0.6, 0.45, 0.45, c2),
            B(-0.32, y + 2.5, 0.4, 0.26, 0.42, 0.26, c), B(0.32, y + 2.5, 0.4, 0.26, 0.42, 0.26, c), B(0.0, y + 0.3, -1.3, 0.4, 1.0, 0.36, c2)]


cat.extend("penguins", {
    # ---- what the penguins have to do with
    "plush": cat.thing("Penguin plush", (2.2, 2.9, 1.8), 45, _penguin_toy(0.0, RED), speed=1.05, tags=["plush"]),
    "egg": cat.thing("Penguin egg", (1.8, 2.1, 1.8), 20, [
        C(0.0, 0.0, 0.0, 1.8, 0.4, 1.8, "#8a92a8"), C(0.0, 0.4, 0.0, 1.4, 0.12, 1.4, "#6a7288"),
        M("egg", 0.0, 0.2, 0.0, 1.3, 1.85, 1.3, "#f6efe0", dec="ea24_speckle", wrap=True)], speed=1.12, tags=["small"]),
    "fish_bucket": cat.thing("Bucket of fish", (1.7, 2.2, 1.7), 35, [
        C(0.0, 0.0, 0.0, 1.5, 1.3, 1.5, "#c4d2e0", m="metal"), C(0.0, 1.25, 0.0, 1.7, 0.14, 1.7, "#8a9ab0", m="metal"),
        C(0.0, 0.5, 0.0, 1.56, 0.2, 1.56, BLUE), B(-0.3, 1.1, 0.1, 0.34, 0.9, 0.6, "#7a9ac0"), B(-0.3, 1.9, 0.1, 0.5, 0.26, 0.2, "#5a7aa4"),
        B(0.32, 1.1, -0.2, 0.34, 0.75, 0.6, "#94b0d0"), B(0.32, 1.8, -0.2, 0.2, 0.26, 0.6, "#6c8cb4"),
        B(0.1, 1.1, 0.45, 0.6, 0.5, 0.3, "#8aa8cc")], tags=["small"]),
    "duck_ring": cat.thing("Penguin swim ring", (2.4, 2.2, 2.4), 35, [
        B(-0.75, 0.0, 0.9, 0.9, 0.8, 0.6, WHITE), B(0.75, 0.0, 0.9, 0.9, 0.8, 0.6, WHITE), B(0.0, 0.0, 0.9, 0.6, 0.8, 0.6, RED),
        B(0.0, 0.0, -0.9, 0.8, 0.8, 0.6, RED), B(-0.8, 0.0, -0.9, 0.8, 0.8, 0.6, WHITE), B(0.8, 0.0, -0.9, 0.8, 0.8, 0.6, WHITE),
        B(0.9, 0.0, 0.0, 0.6, 0.8, 1.2, RED), B(-0.9, 0.0, 0.0, 0.6, 0.8, 1.2, RED), B(0.0, 0.8, 0.75, 0.9, 1.2, 0.8, INK),
        B(0.0, 1.0, 1.1, 0.7, 0.7, 0.12, WHITE), B(-0.2, 1.4, 1.14, 0.14, 0.18, 0.1, "#14161e"), B(0.2, 1.4, 1.14, 0.14, 0.18, 0.1, "#14161e"),
        B(0.0, 1.15, 1.08, 0.36, 0.2, 0.2, BEAK)], speed=1.08, tags=["small"]),
    "fish_rack": cat.thing("Fish rack", (2.8, 3.8, 1.2), 50, [
        B(-1.25, 0.0, 0.0, 0.3, 3.6, 0.3, WOOD), B(1.25, 0.0, 0.0, 0.3, 3.6, 0.3, WOOD), B(-1.25, 0.0, 0.0, 0.3, 0.2, 1.2, WOOD_DARK),
        B(1.25, 0.0, 0.0, 0.3, 0.2, 1.2, WOOD_DARK), B(0.0, 3.5, 0.0, 2.8, 0.3, 0.3, WOOD), B(0.0, 1.6, 0.0, 2.3, 0.16, 0.2, WOOD),
        B(-0.8, 1.8, 0.0, 0.5, 1.4, 0.24, "#8ab0d8"), B(-0.8, 3.1, 0.0, 0.3, 0.4, 0.2, "#6a90bc"), B(-0.1, 2.0, 0.0, 0.5, 1.2, 0.24, "#a4c4e4"),
        B(-0.1, 3.1, 0.0, 0.3, 0.4, 0.2, "#7a9cc4"), B(0.62, 1.8, 0.0, 0.5, 1.4, 0.24, "#ff9a8a"), B(0.62, 3.1, 0.0, 0.3, 0.4, 0.2, "#d87a6a")],
        tags=["tall"]),
    "crossing": cat.thing("Penguin crossing sign", (2.0, 4.8, 0.8), 45, [
        R(0.0, 0.0, 0.0, 1.4, 0.4, 0.8, SNOW), C(0.0, 0.2, 0.0, 0.26, 2.8, 0.26, STEEL, m="metal"), B(0.0, 2.8, 0.0, 2.0, 2.0, 0.16, DARK),
        B(0.0, 2.88, 0.09, 1.84, 1.84, 0.06, YELLOW, dec="pgn_crossing")], tags=["tall"]),
    # ---- snow and ice
    "snowman": cat.thing("Snowman", (2.6, 5.2, 2.6), 80, [
        R(0.0, 0.0, 0.0, 2.6, 1.9, 2.5, WHITE), R(0.0, 1.75, 0.0, 2.0, 1.5, 1.9, WHITE), R(0.0, 3.05, 0.0, 1.5, 1.2, 1.4, WHITE),
        C(0.0, 4.15, 0.0, 1.7, 0.16, 1.7, DARK), C(0.0, 4.3, 0.0, 1.1, 0.9, 1.1, DARK), C(0.0, 4.35, 0.0, 1.16, 0.24, 1.16, RED),
        B(0.0, 3.5, 0.95, 0.22, 0.22, 0.7, ORANGE), B(-0.3, 3.8, 0.68, 0.2, 0.2, 0.12, "#14161e"), B(0.3, 3.8, 0.68, 0.2, 0.2, 0.12, "#14161e"),
        B(0.0, 3.0, 0.0, 1.62, 0.32, 1.52, TEAL), B(0.5, 2.2, 0.92, 0.36, 0.9, 0.14, TEAL), B(0.0, 2.5, 0.94, 0.2, 0.2, 0.1, "#14161e"),
        B(0.0, 2.05, 0.96, 0.2, 0.2, 0.1, "#14161e")], speed=0.92, tags=["tall", "snow"]),
    "ice_block": cat.thing("Block of ice", (2.4, 2.4, 2.4), 90, [
        B(0.0, 0.0, 0.0, 2.4, 2.4, 2.4, "#a8e4ff", dec="xm_glacier", wrap=True), B(0.2, 0.9, 1.17, 1.2, 0.5, 0.04, "#5a9ad0"),
        B(-0.6, 0.8, 1.17, 0.4, 0.7, 0.04, "#5a9ad0"), B(0.6, 1.16, 1.18, 0.14, 0.14, 0.03, "#14161e")], speed=0.9, tags=["snow"]),
    "husky": cat.thing("Husky statue", (1.7, 4.2, 3.0), 90, [
        B(0.0, 0.0, 0.0, 1.7, 0.9, 3.0, "#7ab8e4"), B(0.0, 0.3, 1.48, 1.2, 0.34, 0.03, GOLD, m="metal")] + _husky(0.9, "#b8e4fb", "#dff4ff"),
        speed=0.92, tags=["statue", "tall"]),
    "curling_stone": cat.thing("Curling stone", (1.96, 1.5, 1.96), 60, [
        C(0.0, 0.0, 0.0, 1.5, 0.9, 1.5, "#8a92a4"), C(0.0, 0.14, 0.0, 1.9, 0.6, 1.9, "#a4acbc"), C(0.0, 0.32, 0.0, 1.94, 0.14, 1.94, "#6a7288"),
        C(0.0, 0.9, 0.0, 1.2, 0.12, 1.2, RED), B(0.0, 1.0, -0.4, 0.26, 0.4, 0.26, RED), B(0.0, 1.24, 0.05, 0.3, 0.26, 1.15, RED)],
        speed=1.1, tags=["small"]),
    "snow_globe": cat.thing("Snow globe", (1.7, 2.1, 1.7), 20, [
        C(0.0, 0.0, 0.0, 1.6, 0.5, 1.6, WOOD_DARK), C(0.0, 0.4, 0.0, 1.7, 0.16, 1.7, GOLD, m="metal"), S(0.0, 0.42, 0.0, 1.66, 1.66, 1.66, "#c8ecff"),
        S(0.0, 0.44, 0.06, 1.56, 0.9, 1.56, SNOW), B(0.0, 1.0, 0.6, 0.6, 0.5, 0.4, RED), B(0.0, 1.5, 0.52, 0.7, 0.14, 0.4, SNOW)],
        speed=1.12, tags=["small", "table"]),
    # ---- field kit
    "sledge": cat.thing("Sledge", (2.0, 2.0, 3.6), 60, [
        B(-0.8, 0.0, 0.0, 0.2, 0.26, 3.6, WOOD_DARK), B(0.8, 0.0, 0.0, 0.2, 0.26, 3.6, WOOD_DARK), B(-0.8, 0.26, -1.0, 0.2, 0.4, 0.2, WOOD),
        B(0.8, 0.26, -1.0, 0.2, 0.4, 0.2, WOOD), B(-0.8, 0.26, 1.0, 0.2, 0.4, 0.2, WOOD), B(0.8, 0.26, 1.0, 0.2, 0.4, 0.2, WOOD),
        B(0.0, 0.62, 0.0, 1.9, 0.14, 3.4, WOOD_LIGHT, dec="planks", wrap=True), R(0.0, 0.76, -0.7, 1.6, 1.0, 1.5, "#d8c49a"),
        B(0.0, 0.74, -0.4, 1.7, 1.08, 0.12, "#6a4a2a"), B(0.0, 0.74, -1.0, 1.7, 1.08, 0.12, "#6a4a2a"), B(-0.2, 0.76, 0.8, 1.1, 0.8, 0.9, WOOD),
        R(0.0, 1.7, -0.7, 1.3, 0.3, 0.6, "#c8442e")], tags=["floor"]),
    "toboggan": cat.thing("Toboggan", (1.8, 1.3, 3.4), 40, [
        B(0.0, 0.2, 0.1, 1.6, 0.2, 3.1, RED), B(-0.8, 0.2, 0.1, 0.2, 0.6, 3.0, "#c42a24"),
        B(0.8, 0.2, 0.1, 0.2, 0.6, 3.0, "#c42a24"), B(0.0, 0.2, -1.55, 1.8, 0.5, 0.2, "#c42a24"), B(0.0, 0.2, 1.55, 1.8, 0.9, 0.24, "#c42a24"),
        B(0.0, 0.4, -0.6, 1.2, 0.3, 1.0, YELLOW), B(-0.5, 0.0, 0.0, 0.2, 0.2, 3.0, STEEL), B(0.5, 0.0, 0.0, 0.2, 0.2, 3.0, STEEL),
        B(0.0, 0.95, 1.5, 0.9, 0.16, 0.2, "#f4e4c0")], speed=1.12, tags=["floor"]),
    "skis": cat.thing("Skis stood in the snow", (1.8, 5.4, 1.0), 45, [
        R(0.0, 0.0, 0.0, 1.8, 0.5, 1.0, SNOW), B(-0.35, 0.2, 0.1, 0.34, 4.9, 0.14, "#ff5a3a"), B(0.1, 0.2, 0.1, 0.34, 4.9, 0.14, "#ff5a3a"),
        B(-0.35, 5.0, 0.18, 0.3, 0.36, 0.2, "#c43a24"), B(0.1, 5.0, 0.18, 0.3, 0.36, 0.2, "#c43a24"), B(-0.35, 2.2, 0.2, 0.3, 0.6, 0.16, DARK),
        B(0.1, 2.2, 0.2, 0.3, 0.6, 0.16, DARK), C(0.6, 0.2, -0.15, 0.12, 4.0, 0.12, CHROME, m="metal"), C(0.6, 4.0, -0.15, 0.24, 0.5, 0.24, DARK),
        C(-0.7, 0.2, -0.15, 0.12, 4.0, 0.12, CHROME, m="metal"), C(-0.7, 4.0, -0.15, 0.24, 0.5, 0.24, DARK)], tags=["tall"]),
    "jerrycan": cat.thing("Jerrycan", (1.7, 2.3, 0.9), 45, [
        B(0.0, 0.0, 0.0, 1.6, 1.8, 0.8, RED, m="metal"), B(0.0, 0.5, 0.41, 1.1, 0.8, 0.06, "#b8261e"),
        B(0.0, 1.8, 0.0, 1.0, 0.16, 0.7, "#b8261e"), B(-0.3, 1.9, 0.0, 0.16, 0.24, 0.2, DARK), B(0.3, 1.9, 0.0, 0.16, 0.24, 0.2, DARK),
        B(0.0, 2.1, 0.0, 0.9, 0.18, 0.24, DARK), B(0.62, 1.8, 0.0, 0.34, 0.4, 0.4, YELLOW)], tags=["small", "metal"]),
    "route_flag": cat.thing("Route flag", (1.0, 5.0, 1.8), 35, [
        R(0.0, 0.0, -0.4, 1.0, 0.5, 1.0, SNOW), C(0.0, 0.2, -0.4, 0.2, 4.7, 0.2, "#d8b46a"), B(0.0, 3.5, 0.3, 0.1, 1.2, 1.2, ORANGE),
        B(0.0, 3.8, 0.55, 0.12, 0.3, 0.6, WHITE)], speed=1.05, tags=["tall"]),
    "tin_crate": cat.thing("Crate of tins", (2.3, 2.1, 1.7), 50, [
        B(0.0, 0.0, 0.0, 2.3, 1.2, 1.7, WOOD_LIGHT, dec="ea24_barnboards"), B(0.0, 1.1, 0.0, 2.06, 0.12, 1.46, WOOD_DARK),
        C(-0.7, 1.1, 0.3, 0.66, 0.9, 0.66, RED), C(0.0, 1.1, 0.35, 0.66, 0.9, 0.66, "#e8d0a0"), C(0.7, 1.1, 0.3, 0.66, 0.9, 0.66, "#3a7a5a"),
        C(-0.36, 1.1, -0.36, 0.66, 0.8, 0.66, "#d8b040"), C(0.36, 1.1, -0.36, 0.66, 0.96, 0.66, "#4a6ab8"),
        C(-0.7, 1.95, 0.3, 0.6, 0.06, 0.6, CHROME, m="metal"), C(0.0, 1.95, 0.35, 0.6, 0.06, 0.6, CHROME, m="metal"),
        C(0.7, 1.95, 0.3, 0.6, 0.06, 0.6, CHROME, m="metal")], tags=["floor"]),
    "survival_barrel": cat.thing("Survival barrel", (2.0, 3.0, 2.0), 75, [
        C(0.0, 0.0, 0.0, 1.9, 2.8, 1.9, ORANGE), C(0.0, 0.7, 0.0, 2.0, 0.18, 2.0, "#d86a10"), C(0.0, 1.9, 0.0, 2.0, 0.18, 2.0, "#d86a10"),
        C(0.0, 2.8, 0.0, 1.96, 0.16, 1.96, DARK), B(0.0, 1.0, 0.93, 1.3, 0.8, 0.08, WHITE, dec=label("SURVIVAL", WHITE, RED, 1.6)),
        B(0.0, 2.9, 0.0, 0.8, 0.1, 0.2, STEEL)], speed=0.95, tags=["floor"]),
    "gas_bottle": cat.thing("Gas bottle", (1.3, 3.0, 1.3), 55, [
        C(0.0, 0.0, 0.0, 1.3, 2.1, 1.3, "#2a6ae0", m="metal"), S(0.0, 1.6, 0.0, 1.28, 0.9, 1.28, "#2a6ae0", m="metal"),
        C(0.0, 2.4, 0.0, 0.3, 0.4, 0.3, GOLD, m="metal"), B(0.0, 2.7, 0.0, 0.8, 0.2, 0.2, RED), C(0.0, 0.9, 0.0, 1.32, 0.4, 1.32, WHITE)],
        tags=["small", "metal"]),
    "snow_shovel": cat.thing("Snow shovel", (1.7, 4.8, 1.1), 40, [
        R(0.0, 0.0, 0.0, 1.7, 0.6, 1.1, SNOW), B(0.0, 0.3, 0.1, 1.5, 1.4, 0.16, "#3a8af0"), B(-0.72, 0.3, 0.2, 0.12, 1.4, 0.3, "#2a6ac8"),
        B(0.72, 0.3, 0.2, 0.12, 1.4, 0.3, "#2a6ac8"), C(0.0, 1.5, 0.0, 0.2, 2.8, 0.2, WOOD_LIGHT), B(0.0, 4.2, 0.0, 0.9, 0.18, 0.2, DARK),
        B(-0.4, 4.2, 0.0, 0.16, 0.6, 0.2, DARK), B(0.4, 4.2, 0.0, 0.16, 0.6, 0.2, DARK), B(0.0, 4.62, 0.0, 0.9, 0.18, 0.2, DARK)], tags=["tall"]),
    "ski_doo": cat.thing("Snow scooter", (2.0, 3.0, 3.6), 100, [
        B(0.0, 0.0, -0.8, 1.2, 0.9, 1.9, "#1c2030"), B(-0.7, 0.0, 1.0, 0.36, 0.2, 1.5, DARK), B(0.7, 0.0, 1.0, 0.36, 0.2, 1.5, DARK),
        B(0.0, 0.7, 0.3, 1.7, 0.8, 2.6, RED), B(0.0, 1.5, -0.7, 1.0, 0.5, 1.8, DARK), R(0.0, 1.4, 0.9, 1.6, 0.7, 1.1, RED),
        B(0.0, 2.0, 0.6, 1.3, 0.9, 0.14, "#9adcff", m="glass"), B(0.0, 2.1, 0.3, 1.9, 0.16, 0.2, DARK), B(0.0, 1.1, 1.62, 1.2, 0.4, 0.1, YELLOW, m="neon"),
        B(-0.86, 0.9, 0.3, 0.06, 0.3, 2.0, WHITE), B(0.86, 0.9, 0.3, 0.06, 0.3, 2.0, WHITE), B(0.0, 1.2, -1.6, 1.4, 0.3, 0.3, WHITE)],
        speed=1.1, tags=["floor", "metal"]),
    "cool_box": cat.thing("Cool box", (2.3, 1.8, 1.6), 45, [
        B(0.0, 0.0, 0.0, 2.2, 1.2, 1.5, "#2a8ae8"), B(0.0, 1.2, 0.0, 2.3, 0.4, 1.6, WHITE), B(0.0, 1.6, 0.0, 1.2, 0.16, 0.3, "#c8d4e0"),
        B(0.0, 0.3, 0.76, 1.6, 0.6, 0.04, WHITE, dec=label("KEEP WARM", WHITE, "#2a5ae0", 2.7))], tags=["small", "floor"]),
    "sleeping_bag": cat.thing("Sleeping bag", (2.4, 1.4, 1.4), 35, [
        R(0.0, 0.0, 0.0, 2.2, 1.3, 1.3, VIOLET), B(-0.6, -0.0, 0.0, 0.2, 1.36, 1.38, DARK), B(0.6, 0.0, 0.0, 0.2, 1.36, 1.38, DARK),
        B(1.12, 0.3, 0.0, 0.1, 0.7, 0.7, "#d8c8ff"), B(-1.12, 0.3, 0.0, 0.1, 0.7, 0.7, "#d8c8ff"), B(0.0, 1.3, 0.0, 0.5, 0.1, 0.3, YELLOW)],
        speed=1.05, tags=["small", "floor"]),
    "parka_stand": cat.thing("Parka on a stand", (2.6, 5.8, 1.7), 70, [
        C(0.0, 0.0, 0.0, 1.5, 0.24, 1.5, DARK), C(0.0, 0.2, 0.0, 0.26, 5.2, 0.26, STEEL, m="metal"), R(0.0, 1.5, 0.0, 1.9, 2.7, 1.3, ORANGE),
        R(-1.02, 2.0, 0.0, 0.52, 2.0, 0.8, ORANGE), R(1.02, 2.0, 0.0, 0.52, 2.0, 0.8, ORANGE), B(0.0, 1.5, 0.64, 0.16, 2.6, 0.08, DARK),
        B(-0.5, 2.0, 0.66, 0.6, 0.7, 0.1, "#d86a10"), B(0.5, 2.0, 0.66, 0.6, 0.7, 0.1, "#d86a10"), R(0.0, 4.0, 0.0, 1.5, 1.4, 1.3, ORANGE),
        R(0.0, 4.1, 0.62, 1.4, 1.2, 0.3, "#e8d8c0"), B(0.0, 4.3, 0.76, 0.9, 0.8, 0.06, "#1c2030"), B(0.0, 3.3, 0.66, 1.0, 0.36, 0.1, WHITE,
                                                                                                       dec=label("CREW 0", WHITE, DARK, 2.8)),
        B(-1.02, 1.8, 0.0, 0.56, 0.4, 0.84, DARK), B(1.02, 1.8, 0.0, 0.56, 0.4, 0.84, DARK)], speed=0.95, tags=["tall"]),
    "boots_rack": cat.thing("Rack of boots", (3.0, 2.8, 1.4), 50, [
        B(-1.4, 0.0, 0.0, 0.2, 2.6, 1.2, WOOD), B(1.4, 0.0, 0.0, 0.2, 2.6, 1.2, WOOD), B(0.0, 0.1, 0.0, 2.6, 0.16, 1.2, WOOD), B(0.0, 1.4, 0.0, 2.6, 0.16, 1.2, WOOD)]
        + [B(-0.9 + 0.9 * k, y, -0.1, 0.62, 0.9, 0.6, c) for y, cs in ((0.26, (RED, BLUE, "#e8d8c0")), (1.56, (YELLOW, DARK, LIME))) for k, c in enumerate(cs)]
        + [B(-0.9 + 0.9 * k, y, 0.3, 0.62, 0.4, 0.7, c) for y, cs in ((0.26, (RED, BLUE, "#e8d8c0")), (1.56, (YELLOW, DARK, LIME))) for k, c in enumerate(cs)],
        tags=["floor"]),
    # ---- science
    "core_rack": cat.thing("Rack of ice cores", (3.3, 5.6, 1.5), 90, [
        B(-1.5, 0.0, 0.0, 0.26, 5.4, 1.4, CHROME, m="metal"), B(1.5, 0.0, 0.0, 0.26, 5.4, 1.4, CHROME, m="metal"), B(0.0, 0.0, 0.0, 2.8, 0.24, 1.4, STEEL),
        B(0.0, 5.3, 0.0, 3.3, 0.26, 1.5, BLUE), B(0.0, 0.5, -0.56, 2.8, 4.7, 0.12, "#16325e")]
        + [B(0.0, 0.6 + 0.95 * k, 0.0, 2.7, 0.6, 0.6, c, m="neon") for k, c in enumerate((GLOW, "#4ac8ff", "#8af0ff", "#5ad4ff", "#b4f8ff"))]
        + [B(-1.1, 0.56 + 0.95 * k, 0.0, 0.3, 0.68, 0.68, WHITE) for k in range(5)], speed=0.9, tags=["tall", "ice"]),
    "ice_core": cat.thing("Ice core on a stand", (1.4, 4.0, 1.4), 35, [
        C(0.0, 0.0, 0.0, 1.4, 0.4, 1.4, DARK), C(0.0, 0.4, 0.0, 1.0, 0.3, 1.0, CHROME, m="metal"), C(0.0, 0.7, 0.0, 0.8, 2.9, 0.8, GLOW, m="neon"),
        C(0.0, 1.4, 0.0, 0.84, 0.14, 0.84, "#2a7ac8"), C(0.0, 2.3, 0.0, 0.84, 0.1, 0.84, "#2a7ac8"), C(0.0, 3.6, 0.0, 1.0, 0.4, 1.0, CHROME, m="metal")],
        speed=1.05, tags=["ice"]),
    "freezer": cat.thing("Sample freezer", (3.0, 2.9, 1.9), 90, [
        B(0.0, 0.2, 0.0, 3.0, 2.2, 1.8, WHITE), B(0.0, 0.0, 0.0, 2.8, 0.2, 1.6, DARK), B(-0.75, 2.4, 0.0, 1.44, 0.3, 1.86, "#d8ecf8"), B(0.75, 2.4, 0.0, 1.44, 0.3, 1.86, "#d8ecf8"),
        B(-0.75, 2.7, 0.7, 0.6, 0.14, 0.16, STEEL), B(0.75, 2.7, 0.7, 0.6, 0.14, 0.16, STEEL), B(-0.4, 1.0, 0.91, 1.7, 0.9, 0.04, WHITE, dec=label("NOT LUNCH", "#d8f4ff", BLUE, 1.9)),
        B(1.0, 1.8, 0.91, 0.5, 0.3, 0.06, LIME, m="neon")], speed=0.88, tags=["floor"]),
    "microscope": cat.thing("Microscope", (1.4, 2.5, 1.8), 30, [
        B(0.0, 0.0, 0.0, 1.4, 0.26, 1.7, DARK), B(0.0, 0.2, -0.6, 0.5, 1.5, 0.4, "#eef2f6"), B(0.0, 0.85, 0.1, 1.0, 0.16, 1.1, DARK),
        C(0.0, 1.1, 0.2, 0.36, 0.7, 0.36, CHROME, m="metal"), C(0.0, 1.5, 0.2, 0.56, 0.9, 0.56, "#eef2f6"), C(0.0, 2.2, 0.2, 0.4, 0.3, 0.4, DARK),
        B(0.0, 1.5, -0.2, 0.44, 0.44, 1.0, "#eef2f6"), B(0.0, 0.3, 0.2, 0.4, 0.3, 0.4, WARM, m="neon"), C(0.4, 0.9, -0.6, 0.3, 0.3, 0.3, DARK)],
        speed=1.08, tags=["small", "table"]),
    "theodolite": cat.thing("Theodolite", (2.0, 4.8, 2.0), 40, [
        B(sx * (0.88 - 0.22 * k), 1.05 * k, sz * (0.88 - 0.22 * k), 0.24, 1.15, 0.24, YELLOW)
        for sx, sz in ((-1.0, 1.0), (1.0, 1.0), (0.0, -1.0)) for k in range(3)] + [
        C(0.0, 3.1, 0.0, 1.4, 0.26, 1.4, DARK), B(0.0, 3.3, 0.0, 0.9, 0.9, 0.7, "#e8542a"), B(0.0, 3.7, 0.0, 0.44, 0.44, 1.5, DARK),
        B(0.0, 3.74, 0.76, 0.34, 0.34, 0.06, "#9ae8ff", m="neon"), B(0.0, 4.2, 0.0, 1.1, 0.3, 0.3, "#e8542a"), B(0.0, 4.5, 0.0, 0.3, 0.24, 0.3, DARK)],
        tags=["tall"]),
    "thermometer": cat.thing("Thermometer post", (1.7, 5.6, 0.9), 45, [
        R(0.0, 0.0, 0.0, 1.5, 0.5, 0.9, SNOW), B(0.0, 0.2, -0.1, 0.4, 1.6, 0.3, WOOD_DARK), B(0.0, 1.5, 0.0, 1.7, 4.0, 0.24, WHITE),
        B(0.0, 1.6, 0.12, 1.5, 3.8, 0.04, "#e4f4ff"), C(0.0, 1.8, 0.24, 0.5, 0.5, 0.3, RED), B(0.0, 2.1, 0.2, 0.18, 0.5, 0.1, RED), B(0.0, 2.6, 0.18, 0.18, 2.0, 0.06, "#c8d4e4"),
        B(0.0, 4.75, 0.16, 1.3, 0.6, 0.06, DARK, dec=label("-60", DARK, "#ff6a5a", 2.1))]
        + [B(0.45, 2.3 + 0.4 * k, 0.15, 0.3, 0.06, 0.05, DARK) for k in range(6)], tags=["tall"]),
    "weather_balloon": cat.thing("Weather balloon", (2.86, 6.2, 2.86), 30, [
        C(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, DARK), B(0.0, 0.3, 0.0, 1.1, 0.9, 1.1, WHITE), B(0.0, 0.5, 0.56, 0.7, 0.4, 0.04, ORANGE, dec=label("ZERO", ORANGE, WHITE, 1.8)),
        C(0.0, 1.2, 0.0, 0.08, 2.4, 0.08, STEEL), S(0.0, 3.3, 0.0, 2.8, 2.9, 2.8, "#fff4f0"), C(0.0, 3.1, 0.0, 0.5, 0.4, 0.5, ORANGE),
        S(0.0, 4.55, 0.0, 2.84, 0.5, 2.84, ORANGE)], speed=1.1, tags=["tall"]),
    "anemometer": cat.thing("Wind meter", (2.2, 5.7, 2.2), 35, [
        C(0.0, 0.0, 0.0, 1.3, 0.4, 1.3, DARK), C(0.0, 0.4, 0.0, 0.24, 4.5, 0.24, CHROME, m="metal"), B(0.0, 4.9, 0.0, 2.0, 0.12, 0.12, STEEL),
        B(0.0, 4.9, 0.0, 0.12, 0.12, 2.0, STEEL), S(0.85, 4.7, 0.0, 0.5, 0.5, 0.5, RED), S(-0.85, 4.7, 0.0, 0.5, 0.5, 0.5, RED),
        S(0.0, 4.7, 0.85, 0.5, 0.5, 0.5, WHITE), S(0.0, 4.7, -0.85, 0.5, 0.5, 0.5, WHITE), B(0.0, 5.0, 0.0, 0.3, 0.7, 0.3, YELLOW),
        B(0.0, 3.4, 0.5, 0.1, 0.7, 0.9, ORANGE), B(0.0, 1.4, 0.2, 0.8, 1.0, 0.3, "#dce6f0"), B(0.0, 1.6, 0.36, 0.5, 0.5, 0.04, GLOW, m="neon")],
        tags=["tall"]),
    "dish": cat.thing("Satellite dish", (2.8, 3.6, 2.0), 60, [
        C(0.0, 0.0, 0.0, 1.5, 0.4, 1.5, DARK), C(0.0, 0.4, 0.0, 0.4, 1.4, 0.4, STEEL, m="metal"), M("disc", 0.0, 0.8, 0.2, 2.8, 2.8, 0.4, WHITE),
        M("disc", 0.0, 1.3, 0.4, 1.8, 1.8, 0.2, "#d4e0ee"), B(0.0, 2.1, 0.7, 0.16, 0.16, 0.6, STEEL), B(0.0, 2.0, 0.92, 0.4, 0.4, 0.14, RED), B(0.0, 1.7, -0.4, 0.8, 0.8, 0.5, STEEL_DARK)],
        tags=["tall"]),
    "radio_set": cat.thing("Field radio", (2.8, 2.6, 1.6), 55, [
        B(0.0, 0.0, 0.0, 2.8, 2.0, 1.4, "#4a7a5a"), B(0.0, 0.1, 0.7, 2.6, 1.8, 0.06, "#2e4a3a"), M("disc", -0.8, 0.9, 0.76, 0.8, 0.8, 0.1, "#fff0c0", m="neon"),
        M("disc", 0.2, 0.9, 0.76, 0.6, 0.6, 0.1, "#fff0c0", m="neon"), C(0.8, 0.3, 0.72, 0.4, 0.4, 0.14, DARK), C(-0.8, 0.3, 0.72, 0.4, 0.4, 0.14, DARK),
        B(0.9, 1.0, 0.75, 0.7, 0.7, 0.06, DARK, dec="pgn_grille"), B(0.0, 0.3, 0.75, 0.8, 0.2, 0.06, RED, m="neon"), B(-1.1, 2.0, 0.0, 0.2, 0.3, 0.8, DARK),
        B(1.1, 2.0, 0.0, 0.2, 0.3, 0.8, DARK), B(0.0, 2.2, 0.0, 2.4, 0.18, 0.3, DARK)], tags=["small", "table"]),
    # ---- creature comforts
    "cocoa_machine": cat.thing("Cocoa machine", (2.4, 5.4, 1.9), 100, [
        B(0.0, 0.0, 0.0, 2.4, 5.0, 1.8, "#7a3a1e"), B(0.0, 5.0, 0.0, 2.4, 0.4, 1.9, CREAM), B(0.0, 3.9, 0.9, 2.1, 0.9, 0.06, CREAM, dec=label("COCOA", CREAM, "#7a3a1e", 2.3)),
        B(0.0, 1.3, 0.9, 2.0, 2.4, 0.05, "#4a2010"), B(-0.4, 1.4, 0.92, 1.0, 1.2, 0.08, "#1c1210"), C(-0.4, 1.45, 0.7, 0.5, 0.6, 0.4, WHITE),
        B(-0.4, 2.3, 0.86, 0.3, 0.3, 0.18, CHROME, m="metal"), B(0.6, 3.1, 0.92, 0.5, 0.26, 0.08, RED, m="neon"), B(0.6, 2.7, 0.92, 0.5, 0.26, 0.08, LIME, m="neon"),
        B(0.6, 2.3, 0.92, 0.5, 0.26, 0.08, GLOW, m="neon"), B(0.6, 1.5, 0.92, 0.4, 0.5, 0.06, STEEL), B(0.0, 0.2, 0.9, 2.0, 0.8, 0.05, "#5a2a14")],
        speed=0.86, tags=["tall"]),
    "heater": cat.thing("Heater", (2.2, 2.4, 1.1), 50, [
        B(0.0, 0.3, 0.0, 2.2, 1.9, 0.9, STEEL_DARK, m="metal"), B(-0.8, 0.0, 0.0, 0.3, 0.3, 1.1, DARK), B(0.8, 0.0, 0.0, 0.3, 0.3, 1.1, DARK),
        B(0.0, 0.55, 0.45, 1.8, 0.24, 0.08, "#ff6a2a", m="neon"), B(0.0, 0.95, 0.45, 1.8, 0.24, 0.08, "#ff8a3a", m="neon"), B(0.0, 1.35, 0.45, 1.8, 0.24, 0.08, "#ff6a2a", m="neon"),
        B(0.0, 2.2, 0.0, 1.0, 0.18, 0.3, DARK), B(0.7, 1.78, 0.46, 0.4, 0.2, 0.06, RED, m="neon")], tags=["floor", "metal"]),
    "sun_lamp": cat.thing("Sun lamp", (2.2, 5.6, 1.4), 45, [
        C(0.0, 0.0, 0.0, 1.4, 0.3, 1.4, WOOD_DARK), C(0.0, 0.3, 0.0, 0.24, 3.6, 0.24, WOOD_DARK), M("star", 0.0, 3.4, 0.0, 2.2, 2.2, 0.3, ORANGE, m="neon"),
        M("disc", 0.0, 3.75, 0.16, 1.5, 1.5, 0.3, YELLOW, m="neon"), B(-0.28, 4.55, 0.32, 0.16, 0.2, 0.06, WOOD_DARK), B(0.28, 4.55, 0.32, 0.16, 0.2, 0.06, WOOD_DARK),
        B(0.0, 4.15, 0.32, 0.6, 0.12, 0.06, WOOD_DARK)], tags=["tall"]),
    "tomato_plant": cat.thing("Tomato plant", (2.0, 4.4, 2.0), 40, [
        C(0.0, 0.0, 0.0, 1.5, 1.2, 1.5, "#d8602a"), C(0.0, 1.1, 0.0, 1.3, 0.16, 1.3, "#4a2c1a"), C(0.0, 1.2, 0.0, 0.16, 3.1, 0.16, WOOD_LIGHT),
        S(0.0, 1.6, 0.0, 1.7, 1.3, 1.7, "#4ab03a"), S(0.1, 2.6, 0.0, 1.5, 1.2, 1.5, "#5ac046"), S(0.0, 3.4, 0.0, 1.0, 0.9, 1.0, "#6ad052"),
        S(0.55, 1.9, 0.55, 0.6, 0.6, 0.6, RED), S(-0.6, 2.2, 0.45, 0.56, 0.56, 0.56, RED), S(0.2, 2.9, 0.62, 0.6, 0.6, 0.6, "#ff4a30"),
        S(-0.35, 3.3, 0.3, 0.44, 0.44, 0.44, "#ffb02a"), S(0.62, 2.7, -0.3, 0.52, 0.52, 0.52, RED)], tags=["plant"]),
    "pizza_tower": cat.thing("Tower of pizza boxes", (2.5, 3.4, 2.5), 45, [
        B((0.06, -0.08, 0.1, -0.04, 0.02, -0.1, 0.08)[k], 0.46 * k, (0.0, 0.08, -0.06, 0.1, -0.08, 0.04, 0.0)[k], 2.3, 0.44, 2.3,
          ("#e8d4b0", "#dcc49a")[k % 2]) for k in range(7)] + [
        B(0.08, 3.22, 0.0, 1.8, 0.05, 1.8, WHITE, dec=label("ONE WAY DELIVERY", WHITE, RED, 1.0)), B(0.06, 0.14, 1.16, 1.4, 0.2, 0.06, RED),
        B(0.1, 1.06, 1.1, 1.4, 0.2, 0.06, RED), B(0.02, 1.98, 1.08, 1.4, 0.2, 0.06, RED), B(0.08, 2.9, 1.16, 1.4, 0.2, 0.06, RED)], tags=["floor"]),
    "krill_tins": cat.thing("Pyramid of krill tins", (2.6, 2.9, 1.3), 30, [
        C(-0.85, 0.0, 0.0, 0.8, 0.9, 0.8, PINK), C(0.0, 0.0, 0.0, 0.8, 0.9, 0.8, TEAL), C(0.85, 0.0, 0.0, 0.8, 0.9, 0.8, PINK), C(-0.42, 0.92, 0.0, 0.8, 0.9, 0.8, TEAL),
        C(0.42, 0.92, 0.0, 0.8, 0.9, 0.8, PINK), C(0.0, 1.84, 0.0, 0.8, 0.9, 0.8, YELLOW), B(-0.85, 0.2, 0.38, 0.5, 0.5, 0.06, WHITE), B(0.0, 0.2, 0.38, 0.5, 0.5, 0.06, WHITE),
        B(0.85, 0.2, 0.38, 0.5, 0.5, 0.06, WHITE), B(-0.42, 1.12, 0.38, 0.5, 0.5, 0.06, WHITE), B(0.42, 1.12, 0.38, 0.5, 0.5, 0.06, WHITE), B(0.0, 2.04, 0.38, 0.5, 0.5, 0.06, WHITE)],
        speed=1.05, tags=["small", "table"]),
    "mirror_ball": cat.thing("Spare disco ball", (2.0, 2.9, 2.0), 40, [
        C(0.0, 0.0, 0.0, 1.5, 0.24, 1.5, DARK), C(0.0, 0.2, 0.0, 0.3, 0.9, 0.3, CHROME, m="metal"), S(0.0, 0.9, 0.0, 2.0, 2.0, 2.0, "#e8ecff", m="metal", dec="sequins", wrap=True)],
        speed=1.05, tags=["small"]),
})


# ================================================================ the land
"""The snow is a height map in plates, the way a child builds a hill: a grid
of CELL squares, each so many plates (1.2, a step) high.  Drifts are cones
that fall a plate a cell away from where the wind left them; the pads the
buildings and the paths need hold it down.  Each plate is laid as a few big
rectangles over everything at least that high."""
CELL = 5.0
PLATE = 1.2
GX, GZ = 60, 47                                 # cells, from (-150, -130) to (150, 105)

# the drifts: a rectangle, how many plates, and how fast they fall away
DRIFTS: List[Tuple[Rect, float, float]] = [
    (rect(-56.0, 58.0, -130.0, -119.0), 8.0, 1.0),          # up against the back door
    (rect(66.0, 150.0, -130.0, -124.0), 7.0, 1.0),          # the turbines' ridge
    (rect(106.0, 142.0, -116.0, -78.0), 5.0, 1.0),          # the henge
    (rect(142.0, 150.0, -130.0, 100.0), 5.0, 1.0),          # the east side
    (rect(132.0, 150.0, -62.0, -44.0), 5.0, 1.0),           # over the warm pools
    (rect(-55.0, -33.0, -74.0, -58.0), 3.0, 1.0),           # the snow castle's mound
    (rect(-120.0, -104.0, -44.0, -16.0), 1.6, 0.6),         # the snowmen's parade ground
    (rect(-150.0, -136.0, 44.0, 105.0), 5.0, 1.0),          # round the creche
    (rect(-150.0, -92.0, 99.0, 105.0), 3.4, 1.0),
    (rect(-88.0, -84.0, 62.0, 105.0), 2.6, 0.8),
    (rect(100.0, 106.0, 26.0, 74.0), 4.6, 1.0),             # the furrow the plane ploughed
    (rect(-30.0, -18.0, 20.0, 30.0), 4.0, 1.0),             # against the grand stair
    (rect(18.0, 30.0, 20.0, 28.0), 4.0, 1.0),
    (rect(-60.0, -36.0, 88.0, 98.0), 2.6, 0.7),             # humps along the edge of the ice
    (rect(-2.0, 12.0, 96.0, 105.0), 2.4, 0.8),
    (rect(86.0, 100.0, 98.0, 105.0), 2.4, 0.8),
    (rect(-34.0, -28.0, 58.0, 76.0), 2.2, 0.8),
]
# where it is kept down: a rectangle, its plates, and whether the snow round
# about runs down to it (or stands up against it)
PADS: List[Tuple[Rect, int, bool]] = [
    (rect(-25.0, 17.0, 41.0, 83.0), 0, True),                # the pole
    (rect(-13.0, 13.0, 14.0, 44.0), 0, False),               # the grand stair
    (rect(20.0, 60.0, 70.0, 103.0), 0, True),                # arrivals
    (rect(38.0, 94.0, 20.0, 104.0), 0, True),                # the garage, the sled's track
    (rect(58.0, 126.0, -54.0, 16.0), 1, True),               # the dome
    (rect(-128.0, -90.0, 42.0, 98.0), 0, True),              # the creche
    (rect(-100.0, -88.0, 42.0, 88.0), 0, False),             # the burrow
    (rect(112.0, 132.0, 20.0, 105.0), 0, True),              # the furrow
    (rect(100.0, 150.0, 84.0, 100.0), 0, False),             # the crevasse
    (rect(-88.0, -40.0, 16.0, 58.0), 0, False),              # under the library
    (rect(-90.0, 34.0, -48.0, 18.0), 0, False),              # under the bunks and the mess
    (rect(-34.0, 34.0, -116.0, -66.0), 0, False),            # under the old hut
    (rect(-84.0, -48.0, -106.0, -70.0), 0, False),           # under the radio room
    (rect(62.0, 102.0, -108.0, -74.0), 0, False),            # under the sick bay
    (rect(8.0, 60.0, -84.0, -30.0), 0, False),               # the tank farm
    (rect(-150.0, -90.0, -130.0, -60.0), 0, False),          # the nunatak's own
    (rect(-150.0, -126.0, -76.0, 44.0), 0, False),           # the chute's own
]


def _far(area: Rect, x: float, z: float) -> float:
    dx = max(area[0] - x, 0.0, x - area[1])
    dz = max(area[2] - z, 0.0, z - area[3])
    return math.hypot(dx, dz) / CELL


def _noise(i: float, j: float, seed: int) -> float:
    """Smooth noise in 0..1 (the same every time the map is built)."""
    def corner(a: int, c: int) -> float:
        n = (a * 374761393 + c * 668265263 + seed * 144665) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    a, c = math.floor(i), math.floor(j)
    u, v = i - a, j - c
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    top = corner(a, c) + (corner(a + 1, c) - corner(a, c)) * u
    low = corner(a, c + 1) + (corner(a + 1, c + 1) - corner(a, c + 1)) * u
    return top + (low - top) * v


def _heights() -> List[List[int]]:
    """How many plates of snow lie on every cell: [z][x]."""
    out = []
    for j in range(GZ):
        z = -HALF[1] + (j + 0.5) * CELL
        row = []
        for i in range(GX):
            x = -HALF[0] + (i + 0.5) * CELL
            h = max(level - _far(area, x, z) * fall for area, level, fall in DRIFTS)
            # the sastrugi: long low ridges the wind has carved
            h = max(h, (_noise(x / 34.0 + z / 60.0, z / 13.0 - x / 50.0, 5) - 0.47) * 5.0)
            h = max(0.0, h)
            fixed = None
            for area, level, soft in PADS:
                d = _far(area, x, z)
                if d <= 0.0:
                    fixed = level if fixed is None else min(fixed, level)
                elif soft:
                    h = min(h, level + d * 1.0)
            row.append(int(round(h)) if fixed is None else fixed)
        out.append(row)
    return out


def _merge(mask: List[List[bool]]) -> List[Tuple[int, int, int, int]]:
    """Cover the true cells with a few big rectangles (i0, i1, j0, j1)."""
    best: List[Tuple[int, int, int, int]] = []
    for along in (0, 1):
        left = [row[:] for row in mask]
        found = []
        for j in range(GZ):
            for i in range(GX):
                if not left[j][i]:
                    continue
                i1, j1 = i + 1, j + 1
                grow = [0, 1] if along == 0 else [1, 0]
                for way in grow:
                    if way == 0:
                        while i1 < GX and all(left[q][i1] for q in range(j, j1)):
                            i1 += 1
                    else:
                        while j1 < GZ and all(left[j1][p] for p in range(i, i1)):
                            j1 += 1
                for q in range(j, j1):
                    for p in range(i, i1):
                        left[q][p] = False
                found.append((i, i1, j, j1))
        if not best or len(found) < len(best):
            best = found
    return best


def _land(b: ArenaArea, rng: random.Random) -> None:
    """The ice (the shafts down through it, the pane at the pole), the snow
    on it, the sea past its edge."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    sea = rect(-hx - m, hx + m, SEA_Z, hz + m)
    ground(b, GROUND, soil=ICE_DEEP, material="", holes=[sea, SHAFT, BURROW, CREVASSE, VAULT])
    for piece in carve(VAULT, [CROWN]):
        slab(b, piece, 0.0, -VAULT_TOP, GROUND, studs=True)
    for piece in carve(CROWN, [PANE]):
        slab(b, piece, 0.0, -CROWN_TOP, GROUND, studs=True)
    levels = _heights()
    for k in range(1, max(max(row) for row in levels) + 1):
        tint = SNOW_TINTS[min(k, len(SNOW_TINTS)) - 1]
        for i0, i1, j0, j1 in _merge([[v >= k for v in row] for row in levels]):
            slab(b, rect(-hx + i0 * CELL, -hx + i1 * CELL, -hz + j0 * CELL, -hz + j1 * CELL), k * PLATE, PLATE, tint,
                 studs=True)
    # the sea: a shelf to climb out by, a bed, the water; and on to the horizon
    slab(b, rect(-hx, hx, SEA_Z, SEA_Z + 7.0), -1.5, 5.0, "#7cc4ee")
    slab(b, rect(-hx, hx, SEA_Z + 7.0, hz + m), -2.9, 4.0, "#3a78c8")
    with ghostly(b):
        cube(b, -hx, hx, -0.75, -0.6, SEA_Z, SEA_Z + 7.0, "#5ab4f0", material="glass", alpha=0.6)
        cube(b, -hx, hx, -0.76, -0.62, SEA_Z + 7.0, hz + m, SEA, material="glass", alpha=0.82)
        slab(b, rect(-760.0, 760.0, hz + m, 900.0), -0.62, 2.0, "#3f82dc")
    for sx in (-1.0, 1.0):                                   # nobody swims off the map
        b.box([sx * (hx + m / 2.0), 30.0, SEA_Z + 20.0], [m - 0.3, 80.0, 41.6], WHITE, alpha=0.0)
    b.box([0.0, 30.0, hz + m / 2.0], [2 * hx - 0.3, 80.0, m - 0.3], WHITE, alpha=0.0)
    # the ice's edge: a lip of broken blocks, and floes to step out on
    x = -hx + 2.0
    while x < hx - 4.0:
        w = rng.uniform(5.0, 11.0)
        if not (-92.0 < x < -86.0):
            h = rng.uniform(0.5, 1.5)
            cube(b, x, min(hx, x + w - 0.6), -1.5, h, SEA_Z - rng.uniform(0.4, 1.6), SEA_Z + rng.uniform(0.8, 3.0),
                 rng.choice((SNOW, "#dff0fd", ICE)))
        x += w
    for fx, fz, w, d, h in FLOES:
        cube(b, fx - w / 2.0, fx + w / 2.0, -2.9, h, fz - d / 2.0, fz + d / 2.0, "#cfe8fa")
        cube(b, fx - w / 2.0 + 0.6, fx + w / 2.0 - 0.6, h, h + 0.4, fz - d / 2.0 + 0.6, fz + d / 2.0 - 0.6, SNOW, studs=True)


FLOES = [(-128.0, 118.0, 16.0, 11.0, 0.3), (-104.0, 121.0, 12.0, 9.0, 0.5), (-70.0, 116.0, 18.0, 10.0, 0.3),
         (-46.0, 122.0, 12.0, 9.0, 0.6), (-16.0, 117.0, 16.0, 11.0, 0.4), (10.0, 122.0, 11.0, 8.0, 0.2),
         (40.0, 117.4, 17.0, 10.0, 0.5), (66.0, 122.0, 12.0, 9.0, 0.3), (96.0, 117.0, 15.0, 11.0, 0.6),
         (130.0, 119.0, 18.0, 12.0, 0.4)]


def _cliffs(b: ArenaArea, rng: random.Random) -> None:
    """The ice cliffs on three sides: columns standing in and out of line, a
    band of old blue ice through them, a cornice of snow on top."""
    hx, hz, m = HALF[0], HALF[1], b.margin
    for side in ("z-", "x-", "x+"):
        lo, hi = (-hx - m, hx + m) if side == "z-" else (-hz, hz + m)
        u, last = lo, 0.0
        while u < hi - 0.1:
            w = min(hi - u, rng.uniform(11.0, 21.0))
            if hi - u - w < 7.0:
                w = hi - u
            back = rng.choice([v for v in (0.0, 1.5, 3.0, 4.5) if v != last])
            last = back
            h = rng.uniform(22.0, 34.0) + 10.0 * _noise(u / 50.0, 3.0 if side == "z-" else 9.0, 8)
            if side != "z-" and u > 90.0:
                h *= 0.62                                    # lower toward the sea
            waist = h * rng.uniform(0.30, 0.44)
            belt = rng.uniform(2.4, 5.0)
            for y0, y1, proud, colour in ((0.0, waist, 0.0, "#b4dcf6"), (waist, waist + belt, 0.8, ICE_MID),
                                          (waist + belt, h, 0.3, "#cbe6f9"), (h, h + rng.uniform(1.6, 3.4), 0.0, SNOW)):
                inset = back + proud
                if side == "z-":
                    cube(b, u, u + w, y0, y1, -hz - m, -hz - inset, colour)
                elif side == "x-":
                    cube(b, -hx - m, -hx - inset, y0, y1, u, u + w, colour)
                else:
                    cube(b, hx + inset, hx + m, y0, y1, u, u + w, colour)
            u += w


def _backdrop(b: ArenaArea, rng: random.Random) -> None:
    """Past the cliffs: the polar plateau, mountains in steps with the sun
    on their snow, tabular bergs out at sea."""
    hx, hz, m = HALF[0] + b.margin, HALF[1] + b.margin, b.margin
    with ghostly(b):
        for area in carve(rect(-760.0, 760.0, -760.0, hz), [rect(-hx, hx, -hz, hz)]):
            slab(b, area, -0.05, 2.0, "#dfeafc")
        peaks = [(-470.0, -420.0, 190.0, 210.0), (-300.0, -520.0, 240.0, 280.0), (-120.0, -430.0, 170.0, 170.0),
                 (70.0, -540.0, 260.0, 310.0), (250.0, -430.0, 190.0, 200.0), (430.0, -480.0, 220.0, 260.0),
                 (-560.0, -180.0, 200.0, 190.0), (-520.0, 60.0, 160.0, 130.0), (560.0, -220.0, 210.0, 220.0),
                 (540.0, 40.0, 170.0, 140.0), (-250.0, -300.0, 100.0, 90.0), (330.0, -290.0, 110.0, 96.0)]
        for n, (x, z, w, h) in enumerate(peaks):
            tiers = 7
            for k in range(tiers):
                s = w * (1.0 - k / (tiers + 0.35))
                snowy = k >= 3 + n % 2
                y0 = h * k / tiers - (3.0 + n * 0.13 if k == 0 else 0.0)
                cube(b, x - s / 2.0 + (n * 7 + k * 5) % 9 - 4, x + s / 2.0 + (n * 5 + k * 3) % 9 - 4, y0, h * (k + 1) / tiers,
                     z - s * 0.36, z + s * 0.36, (SNOW if snowy else ("#8a86b8", "#9c94c4", "#7c7cb0")[(n + k) % 3]))
        for n, (x, z, w, d, h) in enumerate(((-420.0, 330.0, 120.0, 60.0, 34.0), (-250.0, 470.0, 90.0, 50.0, 46.0),
                                             (-70.0, 390.0, 70.0, 40.0, 24.0), (120.0, 520.0, 150.0, 60.0, 40.0),
                                             (300.0, 380.0, 90.0, 46.0, 30.0), (470.0, 300.0, 110.0, 60.0, 44.0),
                                             (-150.0, 230.0, 34.0, 20.0, 12.0), (200.0, 236.0, 40.0, 22.0, 15.0))):
            cube(b, x - w / 2.0, x + w / 2.0, -1.5 - n * 0.07, h, z - d / 2.0, z + d / 2.0, "#a8d8f6")
            cube(b, x - w / 2.0 - 1.0, x + w / 2.0 + 1.0, h * 0.14, h * 0.26, z - d / 2.0 - 1.0, z + d / 2.0 + 1.0, ICE_MID)
            cube(b, x - w / 2.0 + 1.0, x + w / 2.0 - 1.0, h, h + 3.0, z - d / 2.0 + 1.0, z + d / 2.0 - 1.0, SNOW)
            cube(b, x - w * 0.2, x + w * 0.24, h + 3.0, h + 8.0, z - d * 0.3, z + d * 0.2, SNOW)


# ================================================================ the modules
def shade(colour: str, k: float) -> str:
    """A colour a little darker (k < 0) or lighter (k > 0)."""
    n = int(colour[1:], 16)
    out = []
    for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255):
        v = v * (1.0 + k) if k < 0 else v + (255 - v) * k
        out.append(max(0, min(255, int(round(v)))))
    return "#%02x%02x%02x" % tuple(out)


def leg(b, x: float, z: float, colour: str, top: float = F - 1.0) -> None:
    """One of the jacks a module stands on: a ski on the ice, a chrome ram,
    its sleeve, a collar under the floor."""
    b.box([x, 0.35, z], [6.0, 0.7, 4.4], YELLOW)
    b.box([x, 0.95, z], [4.2, 0.5, 3.0], DARK)
    b.cyl([x, (1.2 + 4.8) / 2.0, z], [1.5, 3.6, 1.5], CHROME, material="metal")
    b.box([x, (4.8 + top - 0.5) / 2.0, z], [2.6, top - 0.5 - 4.8, 2.6], colour)
    b.box([x, top - 0.25, z], [3.8, 0.5, 3.8], DARK)
    b.box([x, 5.4, z], [2.9, 0.5, 2.9], YELLOW)


def module(b, area: Rect, colour: str, trim: str = WHITE, c: float = 4.0, doors: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None,
           windows: Optional[Dict[str, Sequence[Hole]]] = None, inner: str = CREAM, legs: Sequence[Tuple[float, float]] = (),
           holes: Sequence[Rect] = (), y1: float = HEAD, high_doors: Optional[Dict[str, Sequence[Hole]]] = None,
           roof: str = "", roof_holes: Sequence[Rect] = (), glaze: bool = True) -> None:
    """A module's shell: floor, walls with their windows, a coat of paint
    inside, the white band round its waist, the ribs of its cladding, a stripe,
    a cornice, the roof; the jacks it stands on.  A door is a way into a tube
    or out on a deck: the trims stop either side of it."""
    doors, windows, high = doors or {}, windows or {}, high_doors or {}
    bands = pod(area, c)
    cut: Dict[str, List[Hole]] = {}
    lined: Dict[str, List[Hole]] = {}
    for side in ("x-", "x+", "z-", "z+"):
        cut[side] = [(a, e, F, F + DOOR_H) for a, e in doors.get(side, ())] + list(high.get(side, ())) + \
            list(windows.get(side, ()))
        # the trims outside stop where a tube or a porch comes up to a door
        lined[side] = [((a + e) / 2.0 - 5.6, (a + e) / 2.0 + 5.6, F - 3.0, TUBE_TOP + 0.5) for a, e in doors.get(side, ())] + \
            [(a - 0.8, e + 0.8, y - 0.2, top + 0.8) for a, e, y, top in high.get(side, ())]
    floor(b, bands, F, 1.0, shade(colour, 0.62), holes=holes)          # (its underside is the rink's ceiling)
    hull(b, bands, T, F, y1, colour, cut)
    if glaze:
        for side, axis, at in (("x-", "z", area[0] + T / 2.0), ("x+", "z", area[1] - T / 2.0),
                               ("z-", "x", area[2] + T / 2.0), ("z+", "x", area[3] - T / 2.0)):
            for a, e, sill, top in windows.get(side, ()):
                window(b, axis, at, T, a, e, sill, top, trim, proud=0.3)
                if axis == "z":
                    b.box([at, (sill + top) / 2.0, (a + e) / 2.0], [0.3, top - sill, e - a], GLASS, material="glass", alpha=0.34)
                else:
                    b.box([(a + e) / 2.0, (sill + top) / 2.0, at], [e - a, top - sill, 0.3], GLASS, material="glass", alpha=0.34)
    hull(b, swell(bands, -T), 0.06, F, y1, inner, cut, collide=False)
    # outside: the skirt, the stripe, the cornice, the ribs between
    hull(b, swell(bands, 0.5), 0.5, F - 1.4, F + 0.9, trim, lined)
    hull(b, swell(bands, 0.25), 0.25, y1 - 3.1, y1 - 2.3, trim, lined)
    hull(b, swell(bands, 0.5), 0.5, y1 - 0.8, y1, trim)
    dark = shade(colour, -0.16)
    for z0, z1, x0, x1 in bands:
        for side, axis, at, lo, hi, own in (("x-", "z", x0 - 0.12, z0, z1, x0 == area[0]), ("x+", "z", x1 + 0.12, z0, z1, x1 == area[1])):
            _ribs(b, axis, at, lo, hi, y1, dark, (cut[side] + lined[side]) if own else ())
    _ribs(b, "x", area[2] - 0.12, area[0] + c, area[1] - c, y1, dark, cut["z-"] + lined["z-"])
    _ribs(b, "x", area[3] + 0.12, area[0] + c, area[1] - c, y1, dark, cut["z+"] + lined["z+"])
    floor(b, swell(bands, 0.9), y1 + 1.2, 1.2, roof or trim, holes=roof_holes)
    for x, z in legs:
        leg(b, x, z, dark)


def _ribs(b, axis: str, at: float, lo: float, hi: float, y1: float, colour: str, holes: Sequence[Hole]) -> None:
    n = int((hi - lo - 1.2) // 4.6)
    for k in range(n + 1):
        u = (lo + hi) / 2.0 + (k - n / 2.0) * 4.6
        if u - 0.4 < lo + 0.2 or u + 0.4 > hi - 0.2 or any(a - 1.0 < u + 0.4 and e + 1.0 > u - 0.4 for a, e, _, _ in holes):
            continue
        size = [0.24, y1 - 3.1 - F - 0.9, 0.7] if axis == "z" else [0.7, y1 - 3.1 - F - 0.9, 0.24]
        p = [at, (F + 0.9 + y1 - 3.1) / 2.0, u] if axis == "z" else [u, (F + 0.9 + y1 - 3.1) / 2.0, at]
        b.box(p, size, colour)


def parapet(b, bands: Sequence[Band], y: float, colour: str, gaps: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None,
            h: float = 2.6) -> None:
    """A roof you can walk about on has a rail round it, with gaps."""
    holes = {side: [(a, c, y - 1.0, y + h + 1.0) for a, c in spans] for side, spans in (gaps or {}).items()}
    hull(b, swell(bands, 0.5), 0.5, y, y + h - 0.4, WHITE, holes)
    hull(b, swell(bands, 0.65), 0.8, y + h - 0.4, y + h, colour, holes)


def tube(b, axis: str, at: float, lo: float, hi: float, colour: str, gaps: Sequence[Tuple[float, float, float]] = (),
         dark_floor: str = "#4a5470") -> None:
    """A corridor in the air: ribbed like a vacuum cleaner's hose, a window
    in every bay, a strip of light either side of the ceiling, a railed walk
    along the top (``gaps``: side, from, to, where a stair leaves it)."""
    def put(u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, c: str, **kw) -> None:
        if axis == "x":
            cube(b, u0, u1, y0, y1, at + v0, at + v1, c, **kw)
        else:
            cube(b, at + v0, at + v1, y0, y1, u0, u1, c, **kw)
    span = hi - lo
    bays = max(2, int(round(span / 6.6)))
    step = span / bays
    top = F + 8.6
    put(lo, hi, -5.0, 5.0, F - 1.0, F, shade(colour, 0.6))
    put(lo, hi, -5.0, 5.0, top, TUBE_TOP, colour)
    for sv in (-1.0, 1.0):
        v0, v1 = (4.0, 5.0) if sv > 0 else (-5.0, -4.0)
        put(lo, hi, v0, v1, F, F + 2.6, colour)
        put(lo, hi, v0, v1, F + 6.8, top, colour)
        for k in range(bays + 1):
            u = lo + k * step
            a, c = max(lo, u - 1.2), min(hi, u + 1.2)
            put(a, c, v0, v1, F + 2.6, F + 6.8, colour)
        for k in range(bays):
            a, c = lo + k * step + 1.2, lo + (k + 1) * step - 1.2
            put(a, c, 4.35 * sv - 0.12, 4.35 * sv + 0.12, F + 2.6, F + 6.8, GLASS, material="glass", alpha=0.3)
            put(a - 0.2, c + 0.2, min(5.0 * sv, 5.3 * sv), max(5.0 * sv, 5.3 * sv), F + 2.2, F + 2.65, WHITE)
        # the light along the shoulder of the ceiling, the hand rail
        put(lo + 0.3, hi - 0.3, min(3.5 * sv, 4.02 * sv), max(3.5 * sv, 4.02 * sv), top - 0.5, top + 0.02, "#fff6da", material="neon",
            collide=False)
        put(lo, hi, min(3.86 * sv, 4.0 * sv), max(3.86 * sv, 4.0 * sv), F, F + 0.9, DARK, collide=False)
    # the ribs, outside
    for k in range(bays + 1):
        u = lo + k * step
        a, c = max(lo, u - 0.6), min(hi, u + 0.6)
        for v0, v1 in ((-5.6, -5.0), (5.0, 5.6)):
            put(a, c, v0, v1, F - 1.7, TUBE_TOP + 0.4, WHITE)
        put(a, c, -5.0, 5.0, F - 1.7, F - 1.0, WHITE)
        put(a, c, -5.0, 5.0, TUBE_TOP, TUBE_TOP + 0.4, WHITE)
    # the floor: a runner in the tube's colour down the middle of the grating
    put(lo, hi, -3.86, 3.86, F, F + 0.03, dark_floor, collide=False)
    put(lo, hi, -1.5, 1.5, F + 0.03, F + 0.06, shade(colour, 0.25), collide=False)
    # the walk on top: rails between the ribs
    for sv in (-1.0, 1.0):
        start = lo + 0.7
        for _, a, c in sorted(g for g in gaps if g[0] == sv) + [(sv, hi - 0.7, hi)]:
            fence(b, axis, at + 4.7 * sv, start, a, TUBE_TOP, colour, WHITE, h=3.2, every=step)
            start = c
    if span > 26.0:
        n = max(1, int(span // 24.0))
        for k in range(n):
            u = lo + (k + 0.5) * span / n
            for sv in (-1.0, 1.0):
                x, z = (u, at + 3.4 * sv) if axis == "x" else (at + 3.4 * sv, u)
                b.box([x, 0.35, z], [3.4, 0.7, 3.4], YELLOW)
                b.box([x, (0.7 + F - 1.7) / 2.0, z], [1.3, F - 1.7 - 0.7, 1.3], STEEL_DARK)


def _modules(b: ArenaArea) -> None:
    """All eight shells and the tubes between them."""
    s, t = F + 2.6, F + 7.4                                   # a window's sill and its head
    module(b, BUNKS, ORANGE, doors={"x+": [(-25.5, -18.5)], "z-": [(-69.5, -62.5)], "z+": [(-69.5, -62.5)], "x-": [(-26.0, -18.0)]},
           windows={"z+": [(-58.0, -52.0, s, t)]}, inner="#ffe0b8", legs=[(-80.0, -31.0), (-52.0, -31.0), (-80.0, -13.0), (-52.0, -13.0)])
    module(b, RADIO, VIOLET, doors={"x+": [(-91.5, -84.5)], "z+": [(-69.5, -62.5)]},
           windows={"x-": [(-96.0, -80.0, s, t)], "z-": [(-74.0, -68.0, s, t), (-64.0, -58.0, s, t)]},
           inner="#d8c8f8", legs=[(-75.0, -97.0), (-57.0, -97.0), (-75.0, -79.0), (-57.0, -79.0)])
    module(b, SICK, "#f4f8f6", trim=TEAL, doors={"x-": [(-95.5, -88.5)], "z+": [(83.5, 90.5)]},
           windows={"z-": [(72.0, 80.0, s, t), (84.0, 92.0, s, t)], "x+": [(-99.0, -85.0, s, t)], "z+": [(71.0, 78.0, s, t)]},
           inner="#d4f4ee", legs=[(72.0, -100.0), (92.0, -100.0), (72.0, -84.0), (92.0, -84.0)])
    module(b, LIBRARY, BLUE, doors={"z-": [(-69.5, -62.5), (-54.0, -47.0)], "x+": [(23.0, 31.0)]},
           windows={"x-": [(24.0, 32.0, s, t), (42.0, 50.0, s, t)], "z+": [(-76.0, -68.0, s, t), (-58.0, -50.0, s, t)],
                    "x+": [(38.0, 50.0, s, t)]},
           inner="#1e3a78", holes=[SHAFT], legs=[(-79.0, 23.0), (-47.0, 23.0), (-79.0, 52.0), (-47.0, 52.0)],
           roof_holes=[rect(-68.0, -58.0, 35.0, 45.0)])
    # the mess is two storeys, its south face one great window
    module(b, MESS, RED, y1=MESS_CEIL,
           doors={"x-": [(-25.5, -18.5)], "x+": [(-25.5, -18.5)], "z-": [(-3.5, 3.5)], "z+": [(-20.5, -12.5), (12.5, 20.5)]},
           windows={"z+": [(-10.0, 10.0, F + 1.6, F + 12.0)], "x-": [(-40.0, -31.0, s, t), (-13.0, -7.0, s, t)],
                    "x+": [(-40.0, -31.0, s, t), (-13.0, -7.0, s, t)], "z-": [(-19.0, -10.0, s, t)]},
           high_doors={"x-": [(-25.0, -19.0, LOFT, LOFT + 7.6)], "x+": [(-25.0, -19.0, LOFT, LOFT + 7.6)], "z-": [(-3.0, 3.0, LOFT, LOFT + 7.6)]},
           inner="#ffd9c4", legs=[(-20.0, -40.0), (20.0, -40.0), (-20.0, -6.0), (20.0, -6.0), (-20.0, -23.0), (20.0, -23.0)])
    for axis, at, lo, hi, colour in TUBES:
        tube(b, axis, at, lo, hi, colour, gaps=[(-1.0, -53.2, -46.9)] if (axis, at) == ("z", 0.0) else ())
    b.box([0.0, F + 6.8, 0.15], [0.7, 10.4, 0.9], WHITE)      # the great window's mullions
    for x in (-5.0, 5.0):
        b.box([x, F + 6.8, 0.1], [0.5, 10.4, 0.8], WHITE)
    b.box([0.0, F + 5.4, 0.05], [20.0, 0.5, 0.7], WHITE)


def _heritage(b: ArenaArea) -> None:
    """The hall round the old hut: a steel frame, glass walls, a glass roof."""
    bands = pod(HERITAGE, 4.0)
    x0, x1, z0, z1 = HERITAGE
    floor(b, bands, F, 1.0, STEEL_DARK)
    doors = {"x-": [(-91.5, -84.5, F, F + DOOR_H)], "x+": [(-95.5, -88.5, F, F + DOOR_H)], "z-": [(-4.0, 4.0, F, F + DOOR_H)],
             "z+": [(-3.5, 3.5, F, F + DOOR_H)]}
    lined = {side: [((a + c) / 2.0 - 5.6, (a + c) / 2.0 + 5.6, F - 3.0, TUBE_TOP + 0.5)] for side, ((a, c, _, _),) in doors.items()}
    hull(b, bands, T, F, F + 1.4, RED, doors)
    hull(b, swell(bands, -0.35), 0.4, F + 1.4, HEAD + 1.0, GLASS, doors, material="glass", alpha=0.26)
    hull(b, swell(bands, 0.5), 0.5, F - 1.4, F + 0.9, WHITE, lined)
    hull(b, swell(bands, 0.25), 0.3, F + 9.6, F + 10.3, WHITE)
    hull(b, swell(bands, 0.4), 1.4, HEAD + 1.0, HEAD + 2.4, RED)
    # the frame: posts every bay, portals over the tubes
    for u in (-26.0, -17.5, -9.0, 9.0, 17.5, 26.0):
        for z in (z0 + 0.6, z1 - 0.6):
            b.box([u, (F + 1.4 + HEAD + 1.0) / 2.0, z], [0.9, HEAD - F - 0.4, 1.3], WHITE)
    for u in (-108.0, -99.6, -80.0, -74.0):
        for x in (x0 + 0.6, x1 - 0.6):
            if x > 0 and u == -99.6:
                u = -101.6
            b.box([x, (F + 1.4 + HEAD + 1.0) / 2.0, u], [1.3, HEAD - F - 0.4, 0.9], WHITE)
    for side, spans in doors.items():
        a, c = spans[0][0], spans[0][1]
        out = {"x-": -1, "x+": 1, "z-": -1, "z+": 1}[side]
        at = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[side] - out * T / 2.0
        for u in (a - 0.39, c + 0.39):
            size, p = ([1.5, DOOR_H + 0.9, 0.9], [at, F + (DOOR_H + 0.9) / 2.0, u])
            if side[0] == "z":
                size, p = [size[2], size[1], size[0]], [u, p[1], at]
            b.box(p, size, RED)
        size, p = [1.5, 0.9, c - a], [at, F + DOOR_H + 0.39, (a + c) / 2.0]
        if side[0] == "z":
            size, p = [size[2], size[1], size[0]], [p[2], p[1], at]
        b.box(p, size, RED)
    # the glass roof, stepping up to a ridge, snow along its north side
    top = HEAD + 2.4
    for k, inset in enumerate((1.0, 9.0, 17.0)):
        area = rect(x0 + 3.0, x1 - 3.0, z0 + inset, z1 - inset)
        cube(b, area[0], area[1], top + k * 2.4, top + k * 2.4 + 0.5, area[2], area[3], GLASS, material="glass", alpha=0.3)
        for x in (-26.0, -13.0, 0.0, 13.0, 26.0):
            cube(b, x - 0.45, x + 0.45, top + k * 2.4 - 0.6, top + k * 2.4 + 0.7, area[2] - 0.1, area[3] + 0.1, WHITE)
        if k:
            for z, dz in ((area[2], 0.25), (area[3], -0.25)):
                cube(b, area[0], area[1], top + k * 2.4 - 1.9, top + k * 2.4, z + dz - 0.2, z + dz + 0.2, GLASS, material="glass", alpha=0.3)
                cube(b, area[0] - 0.3, area[1] + 0.3, top + k * 2.4 - 0.1, top + k * 2.4 + 0.62, z - 0.35, z + 0.35, RED)
    for x, w, z, d, h in ((-14.0, 20.0, z0 + 4.4, 7.0, 1.0), (12.0, 16.0, z0 + 4.0, 6.0, 0.8)):
        cube(b, x - w / 2.0, x + w / 2.0, top + 0.5, top + 0.5 + h, z - d / 2.0, z + d / 2.0, SNOW)
    for x, z in ((-24.0, -108.0), (24.0, -108.0), (-24.0, -74.0), (24.0, -74.0), (0.0, -98.0)):
        leg(b, x, z, shade(RED, -0.16))


def _dome(b: ArenaArea) -> None:
    """The greenhouse's glass: a dome in steps, white ribs, a walk round its
    shoulder at the height of the tube roofs."""
    cx, cz = DOME
    big = disc(cx, cz, 12.0, 22.0, 30.0)
    mid = disc(cx, cz, 9.0, 16.0, 22.0)
    small = disc(cx, cz, 6.0, 10.0, 14.0)
    lantern = disc(cx, cz, 3.0, 5.0, 7.0)
    deck = TUBE_TOP - 0.8
    ways = {"x-": [(cz - 5.5, cz + 1.5, F, F + DOOR_H)], "z-": [(cx - 8.5, cx - 1.5, F, F + DOOR_H)],
            "z+": [(cx - 4.5, cx + 4.5, 0.0, 10.0)], "x+": [(cz + 2.0, cz + 11.0, 0.0, 10.0)]}
    cut = {side: [((a + c) / 2.0 - 5.6, (a + c) / 2.0 + 5.6, F - 3.0, TUBE_TOP + 0.5)] if side in ("x-", "z-") else
           [(a - 0.6, c + 0.6, 0.0, 10.6)] for side, ((a, c, _, _),) in ways.items()}
    hull(b, big, 1.0, 0.0, 3.0, LIME, ways)
    hull(b, swell(big, -0.3), 0.4, 3.0, deck, "#c8ffe0", ways, material="glass", alpha=0.22)
    hull(b, swell(big, 0.35), 0.5, 2.6, 3.3, WHITE, cut)
    hull(b, swell(big, 0.2), 0.4, 10.6, 11.3, WHITE, cut)
    # the ribs up the big drum, at its corners and between
    posts = set()
    for z0, z1, x0, x1 in big:
        for x in (x0 + 0.5, x1 - 0.5):
            posts.update(((x, z0 + 0.5), (x, z1 - 0.5)))
    for x, z in posts:
        b.box([x, (3.0 + deck) / 2.0, z], [1.2, deck - 3.0, 1.2], WHITE)
    for dx in (-12.0, 12.0):
        for z in (cz - 29.5, cz + 29.5):
            b.box([cx + dx * 0.55 + (2.0 if z < cz and dx > 0 else 0.0), (3.0 + deck) / 2.0, z], [0.8, deck - 3.0, 0.9], WHITE)
    for x, dz in ((cx - 29.5, -7.0), (cx - 29.5, 8.6), (cx + 29.5, -6.0), (cx + 29.5, 0.6)):
        b.box([x, (3.0 + deck) / 2.0, cz + dz], [0.9, deck - 3.0, 0.8], WHITE)
    # frames round the two doors in the garden wall
    for side, ((a, c, y0, y1),) in ways.items():
        if side == "z+":
            for x in (a - 0.24, c + 0.24):
                b.box([x, (y0 + y1) / 2.0, cz + 29.5], [0.6, y1 - y0, 1.6], WHITE)
            b.box([(a + c) / 2.0, y1 + 0.24, cz + 29.5], [c - a + 1.08, 0.6, 1.6], WHITE)
        elif side == "x+":
            for z in (a - 0.24, c + 0.24):
                b.box([cx + 29.5, (y0 + y1) / 2.0, z], [1.6, y1 - y0, 0.6], WHITE)
            b.box([cx + 29.5, y1 + 0.24, (a + c) / 2.0], [1.6, 0.6, c - a + 1.08], WHITE)
    # the shoulder walk, the drums above it, the lantern on top
    rim(b, swell(big, 0.6), mid, TUBE_TOP + 0.04, 0.92, WHITE)
    hull(b, swell(big, 0.8), 0.4, deck - 0.5, TUBE_TOP + 0.1, LIME)
    gap = {"x-": [(cz - 6.4, cz + 2.4)], "z-": [(cx - 9.4, cx - 0.6)]}
    parapet(b, big, TUBE_TOP, LIME, gap)
    y = TUBE_TOP
    for bands, inner, h, next_c in ((mid, small, 9.4, LIME), (small, lantern, 6.6, LIME), (lantern, None, 3.4, LIME)):
        hull(b, swell(bands, -0.2), 0.4, y + 0.1, y + h - 0.06, "#c8ffe0", material="glass", alpha=0.24)
        hull(b, swell(bands, 0.1), 0.6, y, y + 0.8, WHITE)
        hull(b, swell(bands, 0.2), 0.6, y + h - 0.6, y + h + 0.3, WHITE)
        for z0, z1, x0, x1 in bands:
            for x in (x0 + 0.3, x1 - 0.3):
                for z in (z0 + 0.3, z1 - 0.3):
                    b.box([x, y + h / 2.0, z], [0.75, h - 0.3, 0.75], WHITE)
        if inner:
            rim(b, swell(bands, -0.3), swell(inner, 0.2), y + h, 0.4, "#c8ffe0", material="glass", alpha=0.3)
        else:
            floor(b, swell(bands, 0.4), y + h + 0.9, 0.6, LIME)
            floor(b, swell(bands, -2.0), y + h + 1.9, 1.0, WHITE)
            b.cyl([cx, y + h + 4.4, cz], [0.5, 5.0, 0.5], WHITE)
            b.box([cx, y + h + 7.1, cz], [1.2, 1.2, 1.2], RED, material="neon", collide=False)
        y += h


# ================================================================ decks, stairs, roofs
def _decks(b: ArenaArea) -> None:
    """The front deck and its two arms, the porches, the grand stair with its
    red carpet, the stairs and steps from roof to roof."""
    boards = [rect(-30.0, 30.0, 0.0, 16.0), rect(-30.0, -22.0, -4.0, 0.0), rect(22.0, 30.0, -4.0, 0.0),
              rect(-42.0, -30.0, 2.0, 34.0), rect(-60.0, -42.0, 8.0, 18.0), rect(30.0, 66.0, 4.0, 16.0),
              rect(50.0, 62.0, 16.0, 24.0), rect(-98.0, -86.0, -30.0, -14.0)]
    for area in boards:
        slab(b, area, F, 0.9, "#d8a878")
        tiled(b, area, F, WOOD_LIGHT, "planks", 9.0)
    for x, z in ((-27.0, 13.5), (-14.5, 13.5), (14.5, 13.5), (27.0, 13.5), (-39.0, 5.0), (-39.0, 31.0), (-33.0, 31.0), (-57.0, 11.0),
                 (-45.0, 11.0), (45.0, 7.0), (45.0, 13.5), (63.0, 7.0), (63.0, 13.5), (-95.0, -27.0), (-89.0, -27.0)):
        b.box([x, 0.35, z], [3.2, 0.7, 3.2], YELLOW)
        b.box([x, (0.7 + F - 0.9) / 2.0, z], [1.4, F - 0.9 - 0.7, 1.4], STEEL_DARK)
    fence(b, "x", 15.7, -30.0, -12.0, F, RED, WHITE)
    fence(b, "x", 15.7, 12.0, 30.0, F, RED, WHITE)
    fence(b, "z", -41.7, 2.0, 8.0, F, RED, WHITE)
    fence(b, "x", 2.3, -42.0, -30.0, F, RED, WHITE)
    fence(b, "z", -29.7, -4.0, 2.0, F, RED, WHITE)
    fence(b, "x", 33.7, -42.0, -30.0, F, RED, WHITE)
    fence(b, "z", -30.3, 16.0, 34.0, F, RED, WHITE)
    fence(b, "z", -59.7, 8.0, 17.4, F, RED, WHITE)
    fence(b, "x", 8.3, -59.4, -42.0, F, RED, WHITE)
    fence(b, "x", 4.3, 30.0, 66.0, F, RED, WHITE)
    fence(b, "z", 65.7, 4.6, 16.0, F, RED, WHITE)
    fence(b, "x", 15.7, 30.0, 50.0, F, RED, WHITE)
    fence(b, "x", 15.7, 62.0, 65.4, F, RED, WHITE)
    fence(b, "z", 50.3, 16.0, 23.4, F, RED, WHITE)
    fence(b, "z", 61.7, 16.0, 23.4, F, RED, WHITE)
    fence(b, "z", 29.7, -4.0, 4.0, F, RED, WHITE)
    fence(b, "x", -29.7, -98.0, -86.4, F, ORANGE, WHITE)
    fence(b, "z", -97.7, -29.4, -14.0, F, ORANGE, WHITE)
    # the grand stair: white steps between cheeks of packed snow, a red carpet
    flight(b, "z", 36.0, 16.0, -12.0, 12.0, 0.0, F, "#e8eefc", fill=0.0, rise=1.2)
    n = 9
    for k in range(n):
        z1 = 36.0 - k * 20.0 / n
        top = (k + 1) * F / n
        cube(b, -4.0, 4.0, top, top + 0.05, z1 - 20.0 / n, z1 - 0.04, RED, collide=False)
        cube(b, -4.0, 4.0, top - F / n + 0.05, top, z1, z1 + 0.05, shade(RED, -0.2), collide=False)
    for sx in (-1.0, 1.0):
        for k, (z0, z1, h) in enumerate(((16.0, 22.0, 11.2), (22.0, 28.0, 8.6), (28.0, 34.0, 6.0), (34.0, 40.0, 3.4))):
            cube(b, min(sx * 12.0, sx * 15.4), max(sx * 12.0, sx * 15.4), 0.0, h, z0, z1, "#cfe6fb")
            cube(b, min(sx * 11.9, sx * 15.6), max(sx * 11.9, sx * 15.6), h, h + 0.5, z0 - 0.1, z1, SNOW)
            b.box([sx * 13.7, h + 1.0, z1 - 1.6], [1.0, 1.0, 1.0], DARK)
            b.box([sx * 13.7, h + 2.1, z1 - 1.6], [1.3, 1.2, 1.3], WARM, material="neon")
            b.box([sx * 13.7, h + 2.9, z1 - 1.6], [1.6, 0.4, 1.6], DARK)
    # the bunks' back stair, down to the parade ground
    flight(b, "z", 8.0, -14.0, -98.0, -90.0, 0.0, F, "#dfe8f8", fill=0.0, rise=1.2)
    cube(b, -90.0, -88.6, 0.0, 9.1, -14.0, 8.0, "#cfe6fb")
    # the porch on the back drift
    slab(b, rect(-8.0, 8.0, -118.0, -114.0), F, 0.4, WOOD_DARK)
    tiled(b, rect(-8.0, 8.0, -118.0, -114.0), F, WOOD_LIGHT, "planks", 8.0)


def _roofs(b: ArenaArea) -> None:
    """Up on the roofs: rails round them, the steps between a roof and the
    walk along a tube, the stair up the mess hall's back."""
    parapet(b, pod(BUNKS), ROOF, ORANGE, {"x+": [(-26.0, -18.0)], "z-": [(-70.0, -62.0)], "z+": [(-70.0, -62.0)]})
    parapet(b, pod(RADIO), ROOF, VIOLET, {"x+": [(-92.0, -84.0)], "z+": [(-70.0, -62.0)], "x-": [(-92.0, -84.0)]})
    parapet(b, pod(LIBRARY), ROOF, BLUE, {"z-": [(-70.0, -62.0)]})
    parapet(b, pod(SICK), ROOF, TEAL, {"x-": [(-96.0, -88.0)], "z+": [(83.0, 91.0)]})
    parapet(b, pod(MESS), MESS_ROOF, RED, {"z-": [(-22.0, -17.0)]})
    for axis, near, far, lo, hi, colour in (
            ("x", -38.4, -45.1, -26.0, -18.0, ORANGE), ("z", -44.6, -37.9, -70.0, -62.0, VIOLET),
            ("z", -66.4, -73.1, -70.0, -62.0, VIOLET), ("z", 0.6, -6.1, -70.0, -62.0, BLUE), ("z", 10.4, 17.1, -70.0, -62.0, BLUE),
            ("x", -44.4, -51.1, -92.0, -84.0, VIOLET), ("x", 58.4, 65.1, -96.0, -88.0, TEAL), ("z", -70.4, -77.1, 83.0, 91.0, TEAL)):
        flight(b, axis, near, far, lo, hi, TUBE_TOP, ROOF, shade(colour, 0.35), fill=TUBE_TOP, rise=1.2)
    # up the back of the mess hall from the tube to its roof
    steps_up(b, "x", -5.0, -17.0, -53.0, -47.0, TUBE_TOP, MESS_ROOF, STEEL, thick=1.5, edge=YELLOW, rail_colour=WHITE, rails="lo")
    cube(b, -22.6, -17.0, MESS_ROOF - 0.8, MESS_ROOF, -53.0, -46.9, STEEL)
    fence(b, "x", -52.7, -22.6, -17.0, MESS_ROOF, RED, WHITE)
    fence(b, "z", -22.3, -52.4, -47.2, MESS_ROOF, RED, WHITE)
    for x, y in ((-8.0, 21.0), (-14.0, 25.4), (-21.6, 27.8)):
        cube(b, x - 0.4, x + 0.4, y - 3.4, y - 2.6 if x > -20 else y, -46.9, -46.0, STEEL_DARK)
        cube(b, x - 0.4, x + 0.4, y - 3.4, y - 2.6, -52.6, -46.9, STEEL_DARK)


# ================================================================ the rock
def _nunatak(b: ArenaArea, rng: random.Random) -> None:
    """The one bit of Antarctica that shows: a crag in ledges, snow on every
    ledge, a stair up its face, the observatory on top."""
    x0, x1, z0, z1 = NUNATAK
    tiers = [(rect(x0, x1, z0, z1 - 8.0), 6.0, ROCK), (rect(x0, x1 - 5.0, z0, z1 - 10.5), 12.0, ROCK_DARK),
             (rect(x0, x1 - 3.0, z0, z1 - 9.0), 17.4, ROCK), (rect(x0, x1, z0, z1 - 10.0), CRAG, ROCK_LIGHT)]
    low = 0.0
    for k, (area, top, colour) in enumerate(tiers):
        cube(b, area[0], area[1], low, top - (0.5 if k == 3 else 0.0), area[2], area[3], colour)
        low = top
    slab(b, tiers[3][0], CRAG, 0.5, SNOW, studs=True)
    # buttresses standing out of the two faces one sees, each with its snow
    for x, z, w, d, h, c in ((-93.0, -124.0, 5.0, 8.0, 14.0, ROCK_DARK), (-92.5, -112.0, 6.0, 7.0, 18.6, ROCK), (-92.0, -101.0, 5.0, 6.0, 10.4, ROCK_LIGHT),
                             (-91.5, -78.0, 6.0, 5.0, 16.0, ROCK), (-94.0, -73.6, 5.0, 4.6, 8.0, ROCK_DARK), (-134.6, -71.0, 3.0, 9.0, 16.2, ROCK_DARK)):
        cube(b, x - w / 2.0, x + w / 2.0, 0.0, h, z - d / 2.0, z + d / 2.0, c)
        cube(b, x - w / 2.0 - 0.3, x + w / 2.0 + 0.3, h, h + 0.7, z - d / 2.0 - 0.3, z + d / 2.0 + 0.3, SNOW)
    # the stair cut along the south face, from the valley to the top
    flight(b, "x", -94.0, -130.0, -74.0, -67.0, 0.0, CRAG, "#8a82a0", fill=0.0, rise=1.2)
    cube(b, -133.1, -130.0, 0.0, CRAG, -75.9, -67.0, ROCK)
    n = 19
    for k in range(0, n, 3):
        x = -94.0 - (k + 0.5) * 36.0 / n
        y = (k + 1) * CRAG / n
        b.box([x, y + 2.2, -67.4], [0.5, 4.4, 0.5], RED if k % 2 else YELLOW)
        b.box([x, y + 4.6, -67.4], [0.9, 0.9, 0.9], WARM, material="neon")
    # the terrace: a rail along the edges, gaps for the stair, the chute, the bridge
    fence(b, "x", -76.3, -129.8, x1, CRAG, RED, WHITE)
    fence(b, "z", x1 - 0.3, -84.0, -76.6, CRAG, RED, WHITE)
    fence(b, "z", x1 - 0.3, z0, -92.0, CRAG, RED, WHITE)
    slab(b, rect(x1, RADIO[0] - 0.9, -92.0, -84.0), ROOF, 0.8, WOOD_DARK)
    tiled(b, rect(x1, RADIO[0] - 0.9, -92.0, -84.0), ROOF, WOOD_LIGHT, "planks", 8.0)
    fence(b, "x", -91.7, x1, RADIO[0] - 0.9, ROOF, VIOLET, WHITE)
    fence(b, "x", -84.3, x1, RADIO[0] - 0.9, ROOF, VIOLET, WHITE)
    # the observatory: a round white house, a door to the south and one east
    cx, cz = SEEN
    ring = disc(cx, cz, 6.5, 11.0, 15.0)
    y = CRAG + 1.2
    floor(b, swell(ring, 1.6), CRAG + 0.6, 0.6, STEEL)
    floor(b, ring, y, 0.6, STEEL_DARK)
    ways = {"z+": [(cx - 4.0, cx + 4.0, y, y + 8.6)], "x+": [(cz - 4.0, cz + 4.0, y, y + 8.6)],
            "x-": [(cz - 4.5, cz + 4.5, y + 3.0, y + 7.6)], "z-": [(cx - 4.5, cx + 4.5, y + 3.0, y + 7.6)]}
    hull(b, ring, 1.2, y, y + 11.0, WHITE, ways)
    hull(b, swell(ring, -1.2), 0.06, y, y + 11.0, "#24305e", ways, collide=False)
    hull(b, swell(ring, 0.4), 0.4, y, y + 1.4, TEAL, {k: v for k, v in ways.items() if k in ("z+", "x+")})
    hull(b, swell(ring, 0.5), 1.7, y + 11.0, y + 12.2, TEAL)
    for side, axis, at in (("x-", "z", cx - 14.4), ("z-", "x", cz - 14.4)):
        for a, c, sill, top in ways[side]:
            window(b, axis, at, 1.2, a, c, sill, top, TEAL, proud=0.3)
            size = [0.3, top - sill, c - a] if axis == "z" else [c - a, top - sill, 0.3]
            p = [at, (sill + top) / 2.0, (a + c) / 2.0] if axis == "z" else [(a + c) / 2.0, (sill + top) / 2.0, at]
            b.box(p, size, GLASS, material="glass", alpha=0.34)


CHUTE = [(-139.0, CRAG, -76.0), (-139.0, 19.0, -62.0), (-139.0, 13.6, -36.0), (-139.0, 9.4, -8.0), (-139.0, 6.6, 14.0),
         (-136.0, 5.2, 28.0), (-130.0, 4.0, 40.0), (-122.0, 2.6, 52.0), (-114.0, 1.6, 62.0), (-110.0, 0.6, 70.0)]


def _chute(b: ArenaArea) -> None:
    """The penguins' slide: a trough of polished ice in long shallow steps
    down the west ridge from the top of the crag to the creche's pool (a body
    walks up and down it; the penguins do not)."""
    x0, x1, xl, xr = -143.0, -135.0, -146.4, -131.6
    z, n = -76.0, 17
    for k in range(n):
        a, c = -76.0 + k * 6.0, -70.0 + k * 6.0
        top = CRAG - (k + 1) * (CRAG - 3.6) / n
        wall = top + 2.2 + (0.8 if k % 4 == 1 else 0.0)
        cube(b, x0, x1, 0.0, top, a, c, "#8ad4fb" if k % 2 else "#a4e0ff")
        cube(b, x0 + 1.6, x1 - 1.6, top, top + 0.05, a, c, "#e4f8ff", collide=False)
        for lo, hi, stripe in ((xl, x0, x0 - 0.9), (x1, xr, x1)):
            cube(b, lo, hi, 0.0, wall - 0.5, a, c, "#c6e2f8" if k % 2 else "#d6ebfb")
            cube(b, lo - 0.02, hi + 0.02, wall - 0.5, wall, a, c, SNOW)
            cube(b, stripe, stripe + 0.9, wall, wall + 0.06, a, c, (RED, WHITE, ORANGE)[k % 3], collide=False)
    # snow up against its west side, to the cliff
    for k in range(6):
        a, c = -76.0 + k * 17.0, -59.0 + k * 17.0
        cube(b, -149.9, xl, 0.0, 21.0 - k * 2.9, a, c, SNOW_TINTS[7 - k])
    # the run-out: a bend in three platforms, then the pool
    for area, top in ((rect(-143.0, -128.0, 26.0, 38.0), 3.0), (rect(-134.0, -120.0, 38.0, 50.0), 2.0), (rect(-126.0, -112.0, 50.0, 60.0), 1.0)):
        slab(b, area, top, top, "#8ad4fb")
        slab(b, rect(area[0] + 1.2, area[1] - 1.2, area[2] + 1.0, area[3] - 1.0), top + 0.05, 0.05, "#e4f8ff", collide=False)


# ================================================================ under the ice
CAVES = [rect(-74.0, -52.0, 29.0, 51.0), rect(-52.0, -44.0, 42.0, 51.0), CATHEDRAL, rect(-98.0, -90.0, 44.0, 84.0),
         rect(-98.0, -74.0, 33.0, 44.0), rect(34.0, 42.0, 54.0, 63.0), BOARDROOM, rect(34.0, 62.0, 78.0, 90.0),
         rect(54.0, 78.0, 82.0, 98.0), rect(78.0, 104.0, 86.0, 98.0), CREVASSE]


def _under(b: ArenaArea) -> None:
    """The caves, cut out of the ice: whatever is not a cave is solid."""
    block = rect(-104.0, 152.0, 27.0, 104.0)
    slab(b, block, CAVE, 2.0, "#8fd2f6")
    for n, (x0, x1, z0, z1) in enumerate(carve(block, CAVES)):
        cube(b, x0, x1, CAVE, CAVE_TOP, z0, z1, ("#4aa4e4", "#3f98dc", "#56aeea")[n % 3])
    # the crevasse's walls carry on up through the snow and the ground is cut
    # clean round it; its stair, the burrow's stair
    flight(b, "x", 146.0, 106.0, 86.0, 98.0, 0.0, CAVE, "#8fd2f6", fill=CAVE, rise=1.2)
    flight(b, "z", 84.0, 44.0, -98.0, -90.0, 0.0, CAVE, "#9adaf8", fill=CAVE, rise=1.2)


def _shaft(b: ArenaArea) -> None:
    """The drill's shaft: from the library's floor down through its caisson
    and thirty units of ice, a square stair winding round the drill."""
    x0, x1, z0, z1 = SHAFT
    wall = {"x-": [(z1 - 6.2, z1 - 0.4, 0.0, 8.2)]}
    hull(b, pod(rect(x0 - 1.2, x1 + 1.2, z0 - 1.2, z1 + 1.2), 0.0), 1.2, 0.0, F - 1.0, BLUE, wall)
    hull(b, pod(rect(x0 - 1.7, x1 + 1.7, z0 - 1.7, z1 + 1.7), 0.0), 0.5, 0.0, 1.0, WHITE, wall)
    hull(b, pod(rect(x0 - 1.5, x1 + 1.5, z0 - 1.5, z1 + 1.5), 0.0), 0.3, 5.0, 6.0, WHITE, wall)
    w = 6.0
    turns = [("x", x1 - w, x0 + w, z0, z0 + w, 10.0, 5.0, "hi"), ("z", z0 + w, z1 - w, x0, x0 + w, 5.0, 0.0, "hi"),
             ("x", x0 + w, x1 - w, z1 - w, z1, 0.0, -7.0, "lo"), ("z", z1 - w, z0 + w, x1 - w, x1, -7.0, -14.0, "lo"),
             ("x", x1 - w, x0 + w, z0, z0 + w, -14.0, CAVE, "hi")]
    for axis, near, far, lo, hi, ya, yb, side in turns:
        steps_up(b, axis, near, far, lo, hi, ya, yb, "#e8f0fa", thick=1.4, edge=YELLOW, rail_colour=BLUE, rails=side)
    for area, y in ((rect(x1 - w, x1, z0, z0 + w), F), (rect(x0, x0 + w, z0, z0 + w), 5.0), (rect(x0, x0 + w, z1 - w, z1), 0.0),
                    (rect(x1 - w, x1, z1 - w, z1), -7.0), (rect(x1 - w, x1, z0, z0 + w), -14.0)):
        slab(b, area, y, 1.0, "#cfdcec")
    cube(b, x1 - w, x1, CAVE, -15.0, z0, z0 + w + 4.0, "#3f98dc")


# ================================================================ furniture
def inside(area: Rect, c: float = 4.0) -> List[Band]:
    """The floor of a module, wall to wall."""
    return swell(pod(area, c), -T - 0.06)


def lay(b, bands: Sequence[Band], y: float, colour: str, decal: str, size: float = 8.0, holes: Sequence[Rect] = ()) -> None:
    """A floor covering over a shape."""
    for area in rects(bands):
        for piece in carve(area, list(holes)):
            tiled(b, piece, y, colour, decal, size)


def lamp_strip(b, x0: float, x1: float, z0: float, z1: float, ceiling: float, colour: str = "#fff6da") -> None:
    """A light panel let into a ceiling whose underside is ``ceiling``."""
    cube(b, x0 - 0.2, x1 + 0.2, ceiling - 0.3, ceiling + 0.05, z0 - 0.2, z1 + 0.2, WHITE)
    cube(b, x0, x1, ceiling - 0.36, ceiling, z0, z1, colour, material="neon")


def beams(b, bands: Sequence[Band], ceiling: float, colour: str, axis: str = "x", every: float = 6.5, deep: float = 0.7) -> None:
    """Beams across a ceiling, from wall to wall."""
    z0, z1 = bands[0][0], bands[-1][1]
    x0, x1 = min(band[2] for band in bands), max(band[3] for band in bands)
    lo, hi = (z0, z1) if axis == "x" else (x0, x1)
    n = max(1, int(round((hi - lo) / every)))
    for k in range(n):
        u = lo + (k + 0.5) * (hi - lo) / n
        if axis == "x":
            band = next(q for q in bands if q[0] <= u <= q[1])
            cube(b, band[2], band[3], ceiling - deep, ceiling, u - 0.4, u + 0.4, colour)
        else:
            spans = [(q[0], q[1]) for q in bands if q[2] <= u <= q[3]]
            cube(b, u - 0.4, u + 0.4, ceiling - deep, ceiling, spans[0][0], spans[-1][1], colour)


def canteen(w: float, top: str, seat: str) -> List[cat.Part]:
    """A canteen table along x with its benches bolted on."""
    parts = [B(0.0, 2.7, 0.0, w, 0.3, 3.4, top), B(0.0, 2.6, 0.0, w - 0.6, 0.1, 3.0, STEEL)]
    for x in (-w / 2.0 + 1.6, w / 2.0 - 1.6):
        parts += [B(x, 0.0, 0.0, 0.5, 2.6, 2.0, STEEL, m="metal"), B(x, 0.0, 0.0, 0.5, 0.3, 7.2, STEEL, m="metal"),
                  B(x, 0.3, 3.0, 0.4, 1.1, 0.5, STEEL, m="metal"), B(x, 0.3, -3.0, 0.4, 1.1, 0.5, STEEL, m="metal")]
    for z in (-3.0, 3.0):
        parts.append(R(0.0, 1.4, z, w - 0.6, 0.4, 1.5, seat))
    return parts


def speaker(h: float = 6.0) -> List[cat.Part]:
    return [B(0.0, 0.0, 0.0, 3.0, h, 2.4, DARK), M("disc", 0.0, h * 0.5, 1.22, 2.2, 2.2, 0.3, "#4a5068"), M("disc", 0.0, h * 0.5 + 0.7, 1.3, 0.8, 0.8, 0.3, PINK),
            M("disc", 0.0, h * 0.14, 1.22, 1.7, 1.7, 0.3, "#4a5068"), M("disc", 0.0, h * 0.14 + 0.5, 1.3, 0.6, 0.6, 0.3, LIME)]


def picture(b, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str, frame: str = GOLD) -> None:
    """Something framed on a wall."""
    flat(b, x, y, z, w + 0.6, h + 0.6, frame, "", facing, depth=0.24)
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    flat(b, x + out[0] * 0.24, y, z + out[1] * 0.24, w, h, WHITE, decal, facing, depth=0.06, collide=False)


def sign(b, x: float, y: float, z: float, w: float, h: float, text: str, ground_: str, ink: str, facing: str) -> None:
    """Words on a board on a wall, its back at (x, z)."""
    flat(b, x, y, z, w + 0.4, h + 0.4, ink, "", facing, depth=0.2)
    out = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    flat(b, x + out[0] * 0.2, y, z + out[1] * 0.2, w, h, ground_, sign_decal(text, ground_, ink, w / h), facing, depth=0.06, collide=False)


def put(b, things: Sequence[Tuple], y: float) -> None:
    """Things to hide as: (kind, x, z[, quarter[, height over y]])."""
    for entry in things:
        key, x, z = entry[:3]
        place(b, key, x, z, y + (entry[4] if len(entry) > 4 else 0.0), entry[3] if len(entry) > 3 else 0)


# ================================================================ the mess hall
def _mess(b: ArenaArea) -> None:
    """Under the loft the canteen (the galley west, the tables east) either
    side of the way through; the front hall, two storeys high, its dance
    floor, its great window; the loft with its games."""
    x0, x1, z0, z1 = -24.74, 24.74, -44.74, -1.26
    bands = inside(MESS)
    dance = rect(2.0, 20.0, -14.0, -4.0)
    lay(b, bands, F, "#ffe9d6", "tiles", 7.0, holes=[dance, rect(-24.74, -5.0, -44.74, -28.0)])
    for area in rects(bands):                                # the galley's own tiles
        for piece in carve(area, [rect(-100.0, 100.0, -28.0, 100.0), rect(-5.0, 100.0, -100.0, 100.0)]):
            tiled(b, piece, F, "#ff9a5a", "tiles", 5.0)
    # the way through, a stripe from door to door
    for area in (rect(x0, x1, -23.4, -20.6), rect(-1.4, 1.4, z0, -23.4)):
        cube(b, area[0], area[1], F + 0.04, F + 0.08, area[2], area[3], ORANGE if area[0] < -10 else RED, collide=False)
    # the loft: on columns, a rail along its edge, its stair up in the hall
    loft = [rect(-20.74, 20.74, -44.74, -40.74), rect(x0, x1, -40.74, -17.0), rect(x0, -17.0, -17.0, -11.0)]
    for area in loft:
        slab(b, area, LOFT, 0.6, WHITE)
        tiled(b, area, LOFT, "#1f9c98", "felt", 9.0)
    for x in (-16.0, 16.0):
        for z in (-28.6, -17.6):
            b.box([x, F + 0.4, z], [1.8, 0.8, 1.8], DARK)
            b.box([x, (F + 0.8 + 18.4) / 2.0, z], [1.1, 18.4 - F - 0.8, 1.1], WHITE)
            b.box([x, 18.0, z], [2.0, 0.8, 2.0], RED)
    steps_up(b, "x", -1.0, -17.0, -17.0, -11.0, F, LOFT, "#ffd0a0", thick=1.3, edge=YELLOW, rail_colour=RED, rails="hi")
    fence(b, "x", -16.7, -16.6, x1, LOFT, RED, WHITE)
    fence(b, "x", -11.3, x0, -17.0, LOFT, RED, WHITE)
    cube(b, -17.0, x1, LOFT - 0.9, LOFT + 0.02, -17.0, -16.8, RED)
    # lights: under the loft, over the hall, over the loft
    for x in (-19.0, 0.0, 19.0):
        lamp_strip(b, x - 4.0, x + 4.0, -22.8, -21.4, 18.4)
        lamp_strip(b, x - 4.0, x + 4.0, -36.6, -35.2, 18.4)
        lamp_strip(b, x - 4.5, x + 4.5, -30.6, -29.2, MESS_CEIL)
        lamp_strip(b, x - 4.5, x + 4.5, -38.0, -36.6, MESS_CEIL)
    lamp_strip(b, -21.0, -13.0, -9.0, -7.6, MESS_CEIL)
    lamp_strip(b, 0.0, 22.0, -15.6, -14.6, MESS_CEIL)
    # ---- the galley: a wall of steel along the north, a counter to serve over
    stamp(b, fx.fridge("#dfe8f0", 4.4, 3.4, 8.0), -18.4, z0 + 1.8, F)
    sign(b, -18.4, F + 6.6, z0 + 3.62, 3.2, 1.0, "NOT A BEDROOM", WHITE, RED, "z+")
    stamp(b, fx.stove(6.0, 3.6), -13.0, z0 + 1.9, F)
    stamp(b, [B(0.0, 5.6, -0.4, 6.4, 1.6, 2.6, CHROME, m="metal"), B(0.0, 7.2, -0.8, 2.6, 1.2, 1.6, CHROME, m="metal")], -13.0, z0 + 1.9, F)
    stamp(b, fx.sink_unit(5.0, 3.6), -7.4, z0 + 1.9, F)
    stamp(b, fx.counter(12.0, 3.4, body="#f4f8fa", top=STEEL, doors="#ffb03a"), x0 + 1.8, -34.6, F, 1)
    stamp(b, fx.counter(13.0, 3.0, body=RED, top=CHROME, doors="#ff8a6a"), -14.5, -28.6, F)
    cube(b, -21.0, -8.0, F + 5.0, F + 5.3, -30.1, -27.1, "#bfe8ff", material="glass", alpha=0.4)
    for x in (-20.6, -8.4):
        cube(b, x - 0.2, x + 0.2, F + fx.COUNTER_TOP, F + 5.0, -28.8, -28.4, CHROME)
    stamp(b, fx.table(5.0, 3.4, top="#dfe8f0", legs=STEEL), -12.6, -36.4, F)
    for x, words in ((-18.0, "TODAY: SOUP"), (-11.0, "TOMORROW: SOUP")):
        cube(b, x - 3.3, x + 3.3, F + 6.2, F + 8.42, -28.3, -28.0, DARK)
        sign(b, x, F + 7.3, -28.0, 5.8, 1.6, words, CREAM, RED, "z+")
    put(b, [("stock_pot", -14.0, z0 + 1.5, 0, 3.2), ("krill_tins", -21.0, -28.6, 0, 3.2), ("coffee_pot", -10.0, -28.8, 0, 3.2),
            ("teacups", -16.0, -28.6, 0, 3.2), ("mixing_bowl", -11.6, -36.4, 0, 3.0), ("pie", -13.6, -36.0, 0, 3.0), ("toaster", x0 + 1.8, -31.0, 1, 3.2),
            ("krill_tins", x0 + 1.8, -36.0, 1, 3.2), ("cookie_jar", x0 + 1.8, -38.6, 1, 3.2), ("fish_bucket", -6.4, -31.0, 0), ("flour_sack", -8.0, -40.0, 1),
            ("bin", -22.6, -29.0, 0), ("freezer", -6.9, -37.4, 3)], F)
    # ---- the tables, and the staff on the wall
    for k, (z, top, seat) in enumerate(((-39.6, YELLOW, RED), (-30.0, "#7ae0ff", BLUE))):
        stamp(b, canteen(14.0, top, seat), 13.6, z, F)
    put(b, [("pizza_boxes", 10.0, -39.6, 0, 3.0), ("teapot", 15.6, -39.4, 0, 3.0), ("teacups", 17.6, -39.8, 0, 3.0), ("snow_globe", 8.6, -30.0, 0, 3.0),
            ("krill_tins", 12.4, -30.0, 0, 3.0), ("teacups", 16.0, -30.2, 0, 3.0), ("board_games", 18.6, -29.8, 0, 3.0), ("cocoa_machine", 23.6, -36.0, 3),
            ("cocoa_machine", 23.6, -33.0, 3), ("bin", 23.4, -29.6, 3), ("water_cooler", 5.4, z0 + 1.1, 0), ("dining_chair", 4.6, -34.6, 1),
            ("dining_chair", 22.6, -39.8, 3), ("fire_extinguisher", -4.2, z0 + 0.8, 0)], F)
    sign(b, 12.7, F + 7.5, z0, 7.0, 1.5, "EMPLOYEE OF THE MONTH", GOLD, INK, "z+")
    for k in range(8):
        picture(b, 8.4 + (k % 4) * 2.9, F + 5.4 - (k // 4) * 2.4, z0, 1.8, 1.6, "pgn_face%d" % k, "z+")
    # ---- the front hall: the dance floor, the DJ's desk, sofas at the window
    slab(b, rect(1.4, 20.6, -14.6, -3.4), F + 0.4, 0.4, DARK)
    for i in range(6):
        for j in range(3):
            cube(b, 2.0 + i * 3.0, 4.9 + i * 3.0, F + 0.4, F + 0.45, -14.0 + j * 3.4, -10.7 + j * 3.4,
                 (PINK, YELLOW, "#4ad8ff", LIME, VIOLET, ORANGE)[(i + j * 2) % 6], material="neon", collide=False)
    b.cyl([11.0, MESS_CEIL - 0.8, -9.0], [0.2, 1.7, 0.2], CHROME, collide=False)
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 3.4, 2.4, VIOLET), B(0.0, 3.4, 0.0, 7.4, 0.3, 2.8, DARK), M("disc", -1.8, 3.3, 0.0, 0.4, 0.4, 0.4, DARK),
              C(-1.8, 3.7, 0.0, 2.0, 0.16, 2.0, DARK), C(1.8, 3.7, 0.0, 2.0, 0.16, 2.0, DARK), C(-1.8, 3.86, 0.0, 0.7, 0.05, 0.7, PINK), C(1.8, 3.86, 0.0, 0.7, 0.05, 0.7, YELLOW),
              B(0.0, 3.7, 0.0, 1.2, 0.3, 1.8, STEEL), B(0.0, 0.6, 1.22, 6.0, 2.2, 0.06, "#2a1450", dec=sign_decal("DJ BRRR", "#2a1450", "#ff8ad8", 2.7))],
          22.6, -9.0, F, 3)
    for z in (-15.4, -3.0):
        stamp(b, speaker(6.6), 23.2, z, F, 3)
    stamp(b, fx.sofa(ORANGE, 8.0, 3.4), -4.6, -4.6, F, 2)
    put(b, [("telescope", 2.4, -2.6, 0), ("jukebox", x0 + 1.2, -6.0, 1), ("mirror_ball", 20.8, -16.4, 3), ("mirror_ball", 4.0, -16.0, 0),
            ("side_table", -9.6, -4.4, 0), ("lava_lamp", -9.6, -4.4, 0, 2.6), ("plush", -4.0, -9.8, 2), ("umbrella_stand", -11.0, -2.3, 0),
            ("parka_stand", -23.0, -8.6, 1), ("parka_stand", -23.0, -12.6, 1), ("boots_rack", -12.6, -9.2, 2)], F)
    # the last fresh tomato, under glass, behind a rope
    tx, tz = -17.0, -7.4
    stamp(b, [B(0.0, 0.0, 0.0, 2.6, 0.5, 2.6, GOLD), B(0.0, 0.5, 0.0, 2.0, 3.0, 2.0, INK), B(0.0, 3.5, 0.0, 2.4, 0.3, 2.4, GOLD), C(0.0, 3.8, 0.0, 1.0, 0.2, 1.0, "#7a1a2a"),
              S(0.0, 3.9, 0.0, 0.9, 0.8, 0.9, RED), M("star", 0.0, 4.6, 0.0, 0.5, 0.5, 0.1, GREEN), C(0.0, 3.8, 0.0, 1.8, 1.4, 1.8, "#cfeeff", m="glass", a=0.3, ghost=True),
              S(0.0, 4.6, 0.0, 1.8, 1.2, 1.8, "#cfeeff", m="glass", a=0.3, ghost=True), B(0.0, 1.6, 1.02, 1.6, 0.9, 0.04, GOLD, dec=sign_decal("THE LAST TOMATO", GOLD, INK, 1.7))],
          tx, tz, F)
    for sx, sz in ((-2.6, 2.4), (2.6, 2.4), (-2.6, -2.4), (2.6, -2.4)):
        place(b, "stanchion", tx + sx, tz + sz, F)
    # ---- words: over the great window, by the west door
    sign(b, -7.0, 24.7, z1, 9.0, 2.6, "STAFF: 23", CREAM, RED, "z-")
    sign(b, 7.0, 24.7, z1, 9.0, 2.6, "PENGUINS: 1,204", INK, CREAM, "z-")
    sign(b, x0, F + 8.6, -14.6, 5.4, 2.6, "0 DAYS SINCE THE LAST PENGUIN INCIDENT", YELLOW, DARK, "x+")
    # ---- the loft: pool, ping-pong, a bar of snow blocks, somewhere to sink into
    y = LOFT
    stamp(b, [B(0.0, 1.9, 0.0, 9.0, 0.9, 5.0, WOOD_DARK), B(0.0, 2.8, 0.0, 8.0, 0.06, 4.0, "#1f8a4a"), B(0.0, 2.8, 2.25, 9.0, 0.4, 0.5, WOOD), B(0.0, 2.8, -2.25, 9.0, 0.4, 0.5, WOOD),
              B(4.25, 2.8, 0.0, 0.5, 0.4, 4.0, WOOD), B(-4.25, 2.8, 0.0, 0.5, 0.4, 4.0, WOOD)]
          + [B(sx * 3.8, 0.0, sz * 1.9, 0.8, 1.9, 0.8, WOOD_DARK) for sx in (-1.0, 1.0) for sz in (-1.0, 1.0)]
          + [S(-2.0 + 0.62 * k, 2.86, (k * 5 % 7 - 3) * 0.4, 0.36, 0.36, 0.36, c) for k, c in enumerate((RED, YELLOW, BLUE, WHITE, VIOLET, ORANGE, DARK))],
          -12.0, -34.6, y)
    stamp(b, [B(0.0, 2.5, 0.0, 10.0, 0.3, 5.4, BLUE), B(0.0, 2.81, 0.0, 10.0, 0.03, 0.2, WHITE), B(0.0, 2.8, 0.0, 0.16, 0.9, 5.8, WHITE),
              B(-4.0, 0.0, 0.0, 0.4, 2.5, 4.0, DARK), B(4.0, 0.0, 0.0, 0.4, 2.5, 4.0, DARK)], 12.6, -35.0, y)
    stamp(b, [B(0.0, 0.0, 0.0, 12.0, 3.4, 2.6, "#dff2ff", dec="xm_iceblocks"), B(0.0, 3.4, 0.0, 12.6, 0.3, 3.2, WHITE)], 12.4, -21.0, y)
    stamp(b, fx.shelf_unit(9.0, 2, d=1.6, colour=WOOD, metal=False), -8.0, z0 + 0.9, y)
    sign(b, 12.4, y + 1.8, -22.36, 7.0, 1.4, "THE SNOWBALL BAR", "#dff2ff", BLUE, "z-")
    stamp(b, fx.sofa(VIOLET, 9.0, 3.6), -3.0, -20.0, y, 2)
    stamp(b, fx.sofa(YELLOW, 7.0, 3.6), -13.4, -23.0, y, 1)
    stamp(b, fx.rug(12.0, 8.0, PINK, "", "#ffd0e4"), -5.6, -26.0, y)
    for x, c in ((8.0, RED), (12.4, LIME), (16.8, RED)):
        place(b, "bar_stool", x, -18.8, y)
    # the window: a palm, a beach, a sun -- on paper
    picture(b, 8.0, y + 4.4, z0, 8.0, 4.6, "pgn_palm", "z+", WHITE)
    for x in (4.2, 11.8):
        flat(b, x, y + 4.4, z0 + 0.3, 1.2, 5.6, "#ffb0c8", "", "z+", depth=0.3)
    sign(b, 8.0, y + 1.3, z0, 6.4, 0.8, "IF IT FLICKERS, HIT IT", WHITE, DARK, "z+")
    put(b, [("sun_lamp", 13.6, z0 + 1.6, 0), ("sun_lamp", 2.4, z0 + 1.6, 0), ("board_games", -6.0, z0 + 0.9, 0, 3.7), ("book_stack", -10.0, z0 + 0.9, 0, 3.7),
            ("plush", -8.4, z0 + 0.9, 0, 7.1), ("trophy", -10.4, z0 + 0.9, 0, 7.1), ("snow_globe", 9.0, -21.0, 2, 3.7), ("lava_lamp", 16.4, -21.0, 2, 3.7),
            ("cocktail_shaker", 11.6, -21.0, 0, 3.7), ("armchair", -5.6, -30.0, 0), ("pouffe", -8.0, -25.4, 0), ("side_table", -13.6, -28.0, 0), ("radio", -13.6, -28.0, 1, 2.6),
            ("jukebox", -21.6, -38.6, 1), ("pizza_tower", 22.6, -39.0, 3), ("basketball", 21.0, -30.4, 0), ("trophy_pin", -17.6, -43.4, 0), ("cactus_pot", 23.2, -28.0, 3),
            ("bar_stool", 20.0, -34.0, 0), ("dumbbells", -22.4, -31.0, 1), ("sleeping_bag", -20.0, -13.6, 0), ("potted_plant", -23.0, -29.0, 0)], y)
    # the disco's own banner, and the ceiling's
    sign(b, x1, y + 4.6, -34.0, 6.0, 2.4, "MIDWINTER DISCO: JUNE", PINK, INK, "x-")
    beams(b, bands, MESS_CEIL, RED, "x", 7.0, 0.9)


# ================================================================ the bunk pods
def capsule(colour: str, blanket: str, curtain: str) -> List[cat.Part]:
    """A bunk like a drawer in the wall: open at +z, a light in its roof, a
    curtain half across.  (Low: a body does not fit, a teapot does.)"""
    w, h, d = 4.6, 4.5, 7.0
    dark = shade(colour, -0.35)
    return [B(0.0, 0.0, 0.0, w, 0.5, d, colour), B(0.0, h - 0.4, 0.0, w, 0.4, d, colour), B(-w / 2.0 + 0.2, 0.5, 0.0, 0.4, h - 0.9, d, colour),
            B(w / 2.0 - 0.2, 0.5, 0.0, 0.4, h - 0.9, d, colour), B(0.0, 0.5, -d / 2.0 + 0.15, w - 0.8, h - 0.9, 0.3, dark),
            B(0.0, 0.5, 0.1, w - 0.9, 0.5, d - 0.8, WHITE), R(0.0, 1.0, -2.2, 2.6, 0.5, 1.2, "#dfe8ff"), B(0.0, 1.0, 0.9, w - 0.96, 0.24, 4.4, blanket, dec="xm_quilt"),
            B(0.0, h - 0.6, -1.4, 2.4, 0.2, 0.5, WARM, m="neon", ghost=True), B(-1.2, 0.55, d / 2.0 - 0.1, 1.4, h - 1.0, 0.16, curtain, dec="xm_ripstop"),
            B(0.0, 0.1, d / 2.0 + 0.04, 2.0, 0.3, 0.06, WHITE, ghost=True)]


def _bunks(b: ArenaArea) -> None:
    """Twelve bunks like drawers in three walls, every one its own colour;
    lockers; the drying room; one long corridor through."""
    bands = inside(BUNKS)
    lay(b, bands, F, "#b8743c", "planks", 9.0)
    cube(b, -84.6, -47.4, F + 0.04, F + 0.08, -23.6, -20.4, "#ffd23a", collide=False)
    cube(b, -67.6, -64.4, F + 0.09, F + 0.12, -35.6, -8.4, VIOLET, collide=False)
    beams(b, bands, HEAD, ORANGE, "z", 6.0)
    for x in (-77.0, -55.0):
        lamp_strip(b, x - 0.7, x + 0.7, -30.0, -14.0, HEAD)
    colours = [(RED, "#ffd23a", "#ffb0a8"), (TEAL, PINK, "#a8f0ea"), (YELLOW, BLUE, "#fff0a8"), (VIOLET, LIME, "#d8c0ff"), (LIME, RED, "#dcffa0"), (BLUE, ORANGE, "#a8d0ff"),
               (PINK, TEAL, "#ffc8e0"), (ORANGE, VIOLET, "#ffdcb0"), ("#2ac8f0", YELLOW, "#b8f0ff"), (RED, WHITE, "#ffb0a8"), (GREEN, "#ffd23a", "#b0f0c0"), (VIOLET, PINK, "#d8c0ff")]
    n = 0
    for x, z, q in ((-78.2, -32.2, 0), (-73.4, -32.2, 0), (-58.6, -32.2, 0), (-53.8, -32.2, 0), (-78.2, -11.8, 2), (-73.4, -11.8, 2)):
        for level in (0.0, 4.6):
            stamp(b, capsule(*colours[n]), x, z, F + level, q)
            n += 1
    for x, z in ((-75.8, -28.5), (-56.2, -28.5), (-75.8, -15.5)):               # the ladders
        for k in range(4):
            cube(b, x - 0.12, x + 0.12, F + 1.0 + k * 1.1, F + 1.3 + k * 1.1, z - 0.3, z + 0.3, CHROME)
    # suitcases along the top (nobody has been home since March)
    for x, z, w, c in ((-79.0, -33.0, 3.0, "#8a4a2a"), (-74.0, -33.4, 2.6, "#2a5a8a"), (-57.0, -33.0, 3.4, "#a8283a"), (-52.8, -33.2, 2.4, "#3a7a4a"), (-77.6, -11.2, 3.2, "#6a4a8a")):
        cube(b, x - w / 2.0, x + w / 2.0, F + 9.1, F + 10.5, z - 1.0, z + 1.0, c)
        cube(b, x - 0.4, x + 0.4, F + 10.5, F + 10.75, z - 0.16, z + 0.16, DARK)
    # lockers at the ends
    for x, z, q in ((-83.6, -29.6, 1), (-48.4, -29.6, 3), (-83.6, -14.4, 1)):
        stamp(b, [B(-1.55 + 1.55 * k, 0.0, 0.0, 1.5, 7.6, 1.9, c) for k, c in enumerate(("#4a9af0", "#ffd23a", "#4a9af0"))]
              + [B(-1.0 + 1.55 * k, 3.6, 0.98, 0.16, 0.7, 0.1, DARK) for k in range(3)] + [B(0.0, 7.6, 0.0, 4.7, 0.3, 2.0, DARK)], x, z, F, q)
    # the drying room: a rail of socks, two machines, the boots
    for x, c in ((-49.4, WHITE), (-52.8, WHITE)):
        stamp(b, [B(0.0, 0.0, 0.0, 3.2, 4.2, 3.0, c), M("disc", 0.0, 0.9, 1.52, 2.2, 2.2, 0.3, STEEL), M("disc", 0.0, 1.2, 1.62, 1.6, 1.6, 0.24, "#3a6ab0"),
                  B(0.0, 3.5, 1.5, 2.8, 0.5, 0.08, DARK), B(0.9, 3.6, 1.55, 0.5, 0.3, 0.08, LIME, m="neon")], x, -9.9 if x < -50 else -13.8, F, 2 if x < -50 else 3)
    cube(b, -60.6, -51.0, F + 7.4, F + 7.6, -11.1, -10.9, WHITE)
    for k, c in enumerate((RED, WHITE, YELLOW, RED, BLUE, WHITE, LIME, PINK)):
        cube(b, -60.0 + k * 1.15, -59.3 + k * 1.15, F + 5.9, F + 7.4, -11.12, -10.88, c)
        cube(b, -60.0 + k * 1.15, -58.9 + k * 1.15, F + 5.5, F + 5.95, -11.12, -10.88, c)
    for x in (-60.7, -50.9):
        cube(b, x - 0.12, x + 0.12, F, F + 7.8, -11.12, -10.88, WOOD)
    put(b, [("parka_stand", -59.6, -14.0, 1), ("parka_stand", -59.6, -16.6, 1), ("boots_rack", -56.0, -9.2, 2), ("laundry_basket", -55.4, -14.2, 1), ("sleeping_bag", -72.0, -27.2, 0),
            ("sleeping_bag", -81.0, -16.2, 1), ("plush", -54.2, -27.4, 0), ("suitcase", -61.4, -27.4, 0), ("lava_lamp", -78.2, -29.6, 0, 1.24), ("book_stack", -58.6, -30.0, 0, 1.24),
            ("snow_globe", -53.8, -29.8, 0, 5.84), ("moon_boots", -70.8, -16.0, 1), ("suitcase", -70.9, -13.0, 1), ("radio", -73.4, -29.8, 0, 5.84), ("heater", -61.6, -33.8, 1), ("heater", -70.4, -33.8, 3),
            ("teddy_bear", -78.2, -13.8, 2, 5.84), ("fire_extinguisher", -48.2, -17.2, 3), ("skis", -83.4, -16.9, 1), ("footstool", -52.0, -16.0, 0)], F)
    sign(b, -47.26, F + 8.4, -22.0, 6.4, 1.7, "HUSH: THEY ARE LISTENING", CREAM, INK, "x-")
    sign(b, -84.74, F + 9.6, -22.0, 6.4, 1.5, "WAY OUT (ARE YOU SURE?)", YELLOW, DARK, "x+")


# ================================================================ the radio room
def _radio(b: ArenaArea) -> None:
    """Every set the station ever had; clocks for every time zone (all of
    them meet here, so all of them are right); chess by radio, one move a
    year; and in the glass booth, Penguin FM."""
    bands = inside(RADIO)
    lay(b, bands, F, "#6a4ac0", "ea_cord", 7.0)
    beams(b, bands, HEAD, VIOLET, "x", 6.0)
    lamp_strip(b, -72.0, -60.0, -93.0, -91.8, HEAD)
    lamp_strip(b, -72.0, -60.0, -82.0, -80.8, HEAD)
    x0, x1, z0, z1 = -78.74, -53.26, -100.74, -75.26
    # the long desk under the west window
    stamp(b, fx.counter(17.0, 3.4, body="#3a2a78", top="#ffb03a", doors="#5a44a8"), x0 + 1.8, -88.0, F, 1)
    for k, (z, c) in enumerate(((-94.6, "#4a7a5a"), (-91.0, "#5a6a8a"), (-86.0, "#8a5a3a"), (-82.0, "#4a7a5a"))):
        stamp(b, [B(0.0, 0.0, 0.0, 3.0, 2.2, 1.6, c), B(0.0, 0.2, 0.8, 2.7, 1.8, 0.06, DARK), M("disc", -0.8, 1.0, 0.86, 0.8, 0.8, 0.1, "#fff0c0", m="neon"),
                  M("disc", 0.2, 1.0, 0.86, 0.8, 0.8, 0.1, "#fff0c0", m="neon"), C(1.0, 0.5, 0.86, 0.5, 0.5, 0.12, "#e8ecf4"), B(-0.3, 0.4, 0.86, 1.6, 0.26, 0.08, (RED, LIME, GLOW, ORANGE)[k], m="neon")],
              x0 + 1.4, z, F + 3.2, 1)
    for z in (-93.0, -84.0):
        stamp(b, [C(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, DARK), C(0.0, 0.3, 0.0, 0.4, 1.4, 0.4, CHROME, m="metal"), R(0.0, 1.7, 0.0, 2.0, 0.5, 2.0, ORANGE), R(0.0, 2.2, -0.9, 2.0, 2.4, 0.4, ORANGE)], x0 + 5.6, z, F, 3)
    # the wall of tape machines and valves along the north
    for x, w in ((-66.0, 3.6),):
        stamp(b, [B(0.0, 0.0, 0.0, w, 8.6, 1.8, "#4a5470"), M("disc", -0.75, 5.8, 0.94, 1.5, 1.5, 0.12, CHROME), M("disc", 0.85, 5.8, 0.94, 1.5, 1.5, 0.12, CHROME), B(0.0, 4.4, 0.92, 2.8, 0.9, 0.08, DARK),
                  B(0.0, 2.0, 0.92, 2.8, 1.8, 0.06, "#2a3048", dec="pgn_grille")], x, z0 + 0.95, F)
    # the clocks over the south door: seven zones, one time
    for k, name in enumerate(("LONDON", "TOKYO", "LIMA", "FIJI", "OSLO", "HERE")):
        x = (-76.6, -73.6, -70.6, -61.6, -58.6, -55.6)[k]
        flat(b, x, F + 7.6, z1, 2.4, 2.4, WHITE, "clockface", "z-", depth=0.2)
        sign(b, x, F + 5.7, z1, 2.4, 0.7, name, WHITE, VIOLET, "z-")
    # the map of here, every pin of it "you are here"
    picture(b, x1, F + 5.0, -80.6, 6.0, 6.0, "pgn_map", "x-", WOOD_DARK)
    # Penguin FM's booth
    bx0, bx1, bz0, bz1 = -61.4, x1, -83.2, z1
    for area in (rect(bx0, bx0 + 0.3, bz0, bz1 - 0.0),):
        cube(b, area[0], area[1], F, F + 7.0, area[2] + 4.2, area[3], "#cfeeff", material="glass", alpha=0.28)
        cube(b, area[0] - 0.1, area[1] + 0.1, F + 7.0, F + 7.5, area[2], area[3], PINK)
    cube(b, bx0 + 0.3, bx1 -4.4, F, F + 7.0, bz0, bz0 + 0.3, "#cfeeff", material="glass", alpha=0.28)
    cube(b, bx0 - 0.1, bx1, F + 7.0, F + 7.5, bz0 - 0.1, bz0 + 0.4, PINK)
    stamp(b, [B(0.0, 0.0, 0.0, 5.4, 3.0, 2.4, PINK), B(0.0, 3.0, 0.0, 5.8, 0.3, 2.8, WHITE), B(-1.4, 3.3, -0.2, 2.2, 0.4, 1.6, DARK), B(-1.4, 3.7, 0.0, 1.8, 0.05, 0.3, LIME, m="neon", ghost=True),
              C(1.2, 3.3, 0.4, 0.14, 1.6, 0.14, CHROME), S(1.2, 4.7, 0.4, 0.6, 0.7, 0.6, DARK)], -57.0, -78.4, F, 0)
    sign(b, -57.4, F + 6.0, bz0, 5.6, 1.5, "PENGUIN FM 99.9", PINK, WHITE, "z-")
    # chess, by radio
    stamp(b, [B(0.0, 2.6, 0.0, 3.6, 0.3, 3.6, WOOD), C(0.0, 0.0, 0.0, 0.8, 2.6, 0.8, WOOD_DARK), B(0.0, 2.9, 0.0, 3.0, 0.08, 3.0, CREAM, dec="tiles")]
          + [C(-1.1 + 0.73 * (k % 4), 2.98, (-1.0 if k < 4 else 1.0) + (0.4 if k in (2, 5) else 0.0), 0.34, 0.6 + (k % 3) * 0.2, 0.34, WHITE if k < 4 else INK) for k in range(8)], -57.4, -95.4, F)
    sign(b, x1, F + 5.6, -96.4, 4.6, 2.2, "MOVE 61: THEIR TURN SINCE 2019", CREAM, INK, "x-")
    put(b, [("dining_chair", -60.6, -95.4, 1), ("radio_set", -54.8, -95.4, 3), ("radio_set", x0 + 1.4, -88.4, 1, 3.2), ("coffee_pot", x0 + 1.6, -80.2, 1, 3.2), ("radio", -72.6, z0 + 1.0, 0), ("radio_set", -70.0, z0 + 1.2, 0),
            ("gramophone", -61.6, z0 + 1.6, 0), ("globe", -73.6, -78.0, 0), ("chess_knight", -55.0, -98.8, 0), ("bin", -76.8, -77.4, 0), ("potted_plant", -55.0, -92.2, 0), ("fire_extinguisher", -61.0, z1 - 0.8, 2),
            ("dish", -75.0, -98.6, 0), ("cookie_jar", x0 + 1.6, -96.2, 1, 3.2), ("heater", -71.6, z1 - 0.9, 2), ("umbrella_stand", -74.6, z1 - 0.9, 2), ("top_hat", -59.0, -78.2, 0, 3.3)], F)


# ================================================================ the sick bay
def cot(blanket: str) -> List[cat.Part]:
    """A hospital bed, its head to the wall behind it (-z)."""
    return [B(0.0, 1.0, 0.0, 4.6, 0.3, 8.4, STEEL), B(-2.0, 0.0, -3.6, 0.3, 1.0, 0.3, STEEL), B(2.0, 0.0, -3.6, 0.3, 1.0, 0.3, STEEL), B(-2.0, 0.0, 3.6, 0.3, 1.0, 0.3, STEEL),
            B(2.0, 0.0, 3.6, 0.3, 1.0, 0.3, STEEL), B(0.0, 1.3, 0.0, 4.4, 0.8, 8.2, WHITE), R(0.0, 2.1, -3.0, 3.4, 0.6, 1.6, "#dff4ff"), B(0.0, 2.1, 1.0, 4.5, 0.3, 5.6, blanket),
            B(0.0, 0.6, -4.2, 4.8, 4.2, 0.3, CHROME, m="metal"), B(0.0, 0.6, 4.2, 4.8, 2.4, 0.3, CHROME, m="metal"), B(0.0, 1.4, 4.38, 1.6, 1.2, 0.08, WHITE)]


def _sick(b: ArenaArea) -> None:
    """The sick bay: three beds (the penguin in the middle one is putting it
    on), an eye chart for customers who read fish, an X-ray that explains
    where the last of the herring went."""
    bands = inside(SICK)
    lay(b, bands, F, "#d8f8f2", "tiles", 6.0)
    beams(b, bands, HEAD, TEAL, "z", 7.0)
    for x in (74.0, 89.0):
        lamp_strip(b, x - 0.7, x + 0.7, -100.0, -84.0, HEAD, "#e8fffa")
    x0, x1, z0, z1 = 67.26, 96.74, -104.74, -79.26
    for x, c in ((74.4, TEAL), (82.0, "#ff8aa0"), (89.6, TEAL)):
        stamp(b, cot(c), x, z0 + 4.5, F)
    for x in (78.2, 85.8):                                   # the screens between
        cube(b, x - 0.12, x + 0.12, F + 0.8, F + 6.4, z0 + 0.1, z0 + 7.6, "#a8f0e4")
        cube(b, x - 0.2, x + 0.2, F + 6.4, F + 6.7, z0 + 0.1, z0 + 7.8, CHROME)
        cube(b, x - 0.2, x + 0.2, F, F + 0.8, z0 + 7.4, z0 + 7.8, CHROME)
    picture(b, x0, F + 6.0, -99.0, 4.0, 6.0, "pgn_eyechart", "x+", DARK)
    flat(b, x0, F + 5.4, -84.9, 5.6, 5.6, DARK, "", "x+", depth=0.4)
    flat(b, x0 + 0.4, F + 5.4, -84.9, 5.0, 5.0, "#e8f8ff", "pgn_xray", "x+", depth=0.06, collide=False)
    b.parts[-1]["m"] = "neon"
    # the counter of jars, the sink, the operating table and its lamp
    stamp(b, fx.counter(9.4, 3.2, body=WHITE, top=TEAL, doors="#c8f4ec"), x1 - 1.7, -92.7, F, 3)
    stamp(b, fx.sink_unit(4.6, 3.2), x1 - 1.7, -85.6, F, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 2.0, 2.4, 3.0, STEEL, m="metal"), R(0.0, 2.4, 0.0, 3.4, 0.6, 7.0, "#2ab0a8"), R(0.0, 3.0, -2.6, 2.4, 0.5, 1.6, WHITE)], 75.6, -84.4, F, 1)
    b.cyl([75.6, HEAD - 1.4, -84.4], [0.3, 2.8, 0.3], CHROME, collide=False)
    b.cyl([75.6, HEAD - 3.0, -84.4], [3.6, 0.5, 3.6], CHROME, material="metal")
    b.cyl([75.6, HEAD - 3.3, -84.4], [2.8, 0.12, 2.8], "#fffbe0", material="neon")
    # the skeleton in the corner (not a person's)
    stamp(b, [C(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, DARK), B(0.0, 0.3, -0.3, 0.2, 5.0, 0.2, STEEL), B(0.0, 2.0, 0.0, 0.3, 2.4, 0.3, WHITE)]
          + [B(0.0, 2.2 + 0.4 * k, 0.1, 1.5 - 0.1 * abs(k - 2), 0.18, 0.9, WHITE) for k in range(5)]
          + [B(-0.4, 0.4, 0.2, 0.26, 1.6, 0.26, WHITE), B(0.4, 0.4, 0.2, 0.26, 1.6, 0.26, WHITE), B(-0.4, 0.3, 0.5, 0.6, 0.2, 0.9, WHITE), B(0.4, 0.3, 0.5, 0.6, 0.2, 0.9, WHITE), B(0.0, 4.5, 0.1, 1.1, 0.9, 1.0, WHITE),
             B(-0.26, 4.8, 0.6, 0.3, 0.3, 0.08, DARK), B(0.26, 4.8, 0.6, 0.3, 0.3, 0.08, DARK), B(0.0, 4.5, 0.8, 0.3, 0.24, 0.7, "#ffd8a0"), B(-0.95, 2.6, 0.0, 0.16, 1.6, 0.4, WHITE), B(0.95, 2.6, 0.0, 0.16, 1.6, 0.4, WHITE)],
         92.4, -81.0, F, 2)
    sign(b, 87.0, F + 9.6, z1, 7.0, 1.4, "NO, FLYING IS NOT COVERED", WHITE, TEAL, "z-")
    sign(b, x0, F + 9.7, -92.0, 6.0, 1.4, "SICK BAY", RED, WHITE, "x+")
    put(b, [("first_aid", x1 - 1.6, -96.4, 3, 3.2), ("microscope", x1 - 1.6, -93.6, 3, 3.2), ("potion_rack", x1 - 1.6, -90.8, 3, 3.2), ("potion_bottle", x1 - 1.6, -88.9, 3, 3.2), ("gas_bottle",71.2, z0 + 1.0, 0), ("gas_bottle", 92.7, -101.2, 0),
            ("oxygen_tank", 77.2, z0 + 1.0, 0), ("ice_core", 70.4, -80.6, 0), ("bin", 81.0, z1 - 1.2, 2), ("heater",70.4, -96.8, 1), ("plush", 90.4, z0 + 6.4, 0, 2.4),
            ("egg", 80.2, -81.6, 0), ("bar_stool", 72.0, -81.8, 0), ("water_cooler", 92.2, z1 - 1.0, 2), ("freezer", 94.6, -99.1, 3), ("footstool", 85.8, -95.4, 0)], F)


# ================================================================ the ice-core library
def cores(w: float, rows: int, seed: int) -> List[cat.Part]:
    """A wall of ice cores on end, in rows, each lit from behind."""
    tints = ("#8af0ff", "#5ad0ff", "#b8f8ff", "#3ab0f8", "#6ae4ff", "#d8fbff", "#4ac0ff")
    h = rows * 2.6 + 0.4
    parts = [B(0.0, 0.0, -1.0, w, h, 0.4, "#14284e"), B(-w / 2.0 + 0.2, 0.0, 0.1, 0.4, h, 1.8, CHROME, m="metal"), B(w / 2.0 - 0.2, 0.0, 0.1, 0.4, h, 1.8, CHROME, m="metal")]
    n = int((w - 1.0) // 1.15)
    for r in range(rows + 1):
        parts.append(B(0.0, r * 2.6, 0.1, w - 0.8, 0.3, 1.8, CHROME if r in (0, rows) else "#2a4a8a"))
    for r in range(rows):
        for k in range(n):
            if (k * 7 + r * 5 + seed) % 11 == 0:
                continue                                     # one is always out on loan
            x = -w / 2.0 + 0.4 + (w - 0.8) * (k + 0.5) / n
            parts.append(B(x, r * 2.6 + 0.3, 0.1, 0.72, 1.7 + ((k * 3 + r + seed) % 4) * 0.12, 0.72, tints[(k * 5 + r * 3 + seed) % 7], m="neon"))
    return parts


def _library(b: ArenaArea) -> None:
    """Eight hundred thousand years of weather, on loan: walls of glowing
    cores round the shaft they came out of, a desk to be shushed from, a
    bench where they are sliced (by somebody who has nodded off)."""
    bands = inside(LIBRARY)
    x0, x1, z0, z1 = SHAFT
    lay(b, bands, F, "#2446a0", "felt", 9.0, holes=[SHAFT])
    beams(b, [(z, w, a, c) for z, w, a, c in bands], HEAD, BLUE, "z", 7.6)
    for z in (24.0,):
        lamp_strip(b, -76.0, -48.0, z - 0.6, z + 0.6, HEAD, "#d8f8ff")
    lamp_strip(b, -48.4, -47.2, 32.0, 50.0, HEAD, "#d8f8ff")
    lamp_strip(b, -79.0, -77.8, 28.0, 50.0, HEAD, "#d8f8ff")
    stamp(b, cores(30.0, 4, 3), -63.0, 53.4, F, 2)
    stamp(b, cores(9.0, 4, 1), -81.6, 37.0, F, 1)
    # the rail round the shaft, open at the head of the stair
    fence(b, "x", z0 - 0.3, x0 - 0.6, x1 - 6.0, F, BLUE, WHITE)
    fence(b, "z", x0 - 0.3, z0, z1 + 0.6, F, BLUE, WHITE)
    fence(b, "x", z1 + 0.3, x0, x1 + 0.6, F, BLUE, WHITE)
    fence(b, "z", x1 + 0.3, z0 + 6.0, z1, F, BLUE, WHITE)
    # the drill itself, from its derrick on the roof to the bottom of the hole
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    b.cyl([cx, (CAVE + 42.0) / 2.0, cz], [1.1, 42.0 - CAVE, 1.1], CHROME, material="metal")
    for k in range(9):
        b.cyl([cx, CAVE + 6.0 + k * 6.6, cz], [1.7, 0.9, 1.7], ORANGE)
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        for k in range(4):
            r = 4.6 - k * 0.9
            b.box([cx + sx * r, ROOF + 2.7 + k * 5.4, cz + sz * r], [0.8, 5.4, 0.8], RED if k % 2 == 0 else WHITE)
    for k in range(5):
        r = 4.6 - max(0, k - 1) * 0.9 + 0.4
        y = ROOF + 0.3 + k * 5.4
        for sz in (-1, 1):
            b.box([cx, y, cz + sz * (r - 0.4)], [2 * r + 0.1, 0.6, 0.6], RED if k % 2 else WHITE)
            b.box([cx + sz * (r - 0.4), y + 0.02, cz], [0.6, 0.6, 2 * r - 1.3], RED if k % 2 else WHITE)
    b.box([cx, ROOF + 22.4, cz], [4.6, 1.2, 4.6], DARK)
    b.box([cx, ROOF + 23.6, cz], [1.0, 1.2, 1.0], RED, material="neon")
    parapet(b, [(cz - 6.0, cz + 6.0, cx - 6.0, cx + 6.0)], ROOF, BLUE, h=2.2)
    # the desk, the card index, the reading corner
    stamp(b, [B(0.0, 0.0, 0.0, 6.4, 3.2, 2.0, WOOD_DARK), B(0.0, 3.2, 0.0, 6.8, 0.3, 2.4, WOOD), B(0.0, 0.7, 1.02, 5.4, 1.8, 0.06, WOOD, dec=sign_decal("SHHH! ICE ASLEEP", WOOD, "#ffe8b0", 3.0))], -58.4, 23.4, F)
    stamp(b, [B(0.0, 0.0, 0.0, 5.6, 5.0, 1.6, WOOD)] + [B(-2.1 + 1.4 * i, 0.4 + 0.9 * j, 0.82, 1.2, 0.7, 0.06, WOOD_LIGHT) for i in range(4) for j in range(5)], -58.4, 20.12, F)
    stamp(b, fx.rug(9.0, 6.0, VIOLET, "", GOLD), -77.4, 25.6, F)
    stamp(b, fx.bookcase(5.0, 9.0, 1.8, WOOD_DARK, 3), -76.2, 20.22, F)
    # the bench: saws, slices, a very long nap
    stamp(b, fx.counter(12.0, 3.4, body="#dfe8f4", top=STEEL, doors="#8ac8f0"), -45.0, 44.0, F, 3)
    for k in range(6):
        b.cyl([-45.2, F + 3.35, 39.2 + k * 0.9], [1.5, 0.3, 1.5], ("#8af0ff", "#5ad0ff", "#b8f8ff")[k % 3], material="neon")
    stamp(b, [B(0.0, 0.0, 0.0, 1.8, 0.3, 1.8, DARK), C(0.0, 0.3, 0.0, 0.4, 1.7, 0.4, CHROME, m="metal"), C(0.0, 2.0, 0.0, 1.9, 0.4, 1.9, RED)], -48.4, 46.4, F)
    sign(b, -43.26, F + 9.2, 44.0, 9.0, 2.0, "CORES DUE BACK: 800,000 BC", INK, "#8af0ff", "x-")
    put(b, [("armchair", -80.0, 26.6, 1), ("armchair", -75.2, 26.4, 3), ("floor_lamp", -81.2, 23.9, 0), ("side_table", -77.6, 27.4, 0), ("teapot", -77.6, 27.4, 0, 2.6),
            ("globe", -71.8, 21.0, 0), ("ice_core", -71.6, 26.8, 0), ("ice_core", -60.4, 27.2, 0), ("core_rack", -81.6, 43.6, 1), ("core_rack", -81.6, 47.4, 1), ("ice_core", -76.0, 47.0, 0),
            ("microscope", -45.0, 46.6, 3, 3.2), ("microscope", -45.0, 49.4, 3, 3.2), ("freezer", -45.0, 34.8, 3), ("step_ladder", -76.2, 41.4, 1), ("book_stack", -56.4, 23.4, 0, 3.5), ("inkwell", -60.4, 23.2, 0, 3.5),
            ("ice_core", -50.4, 49.4, 0), ("chess_rook", -73.0, 27.6, 0), ("fire_extinguisher", -45.6, 32.2, 3), ("potted_plant", -46.2, 21.0, 0)], F)


# ================================================================ the garage
def _garage(b: ArenaArea) -> None:
    """The garage, down on the ice: Margaret the snowcat, the rocket sled on
    its rails, a gantry round two walls at the height of the pods."""
    x0, x1, z0, z1 = GARAGE
    bands = pod(GARAGE, 4.0)
    gf = 0.4
    big, west, high = (62.0, 82.0, gf, 15.4), (38.0, 48.0, gf, 10.0), (52.0, 60.0, F, F + DOOR_H)
    wins = {"x-": [(28.6, 34.6, 4.0, 8.0), (52.0, 60.0, 4.0, 8.0), (30.0, 36.0, 13.0, 17.0), (50.0, 60.0, 13.0, 17.0)], "x+": [(36.0, 56.0, 13.0, 17.4)],
            "z+": [(47.0, 57.0, 5.0, 11.0)], "z-": [(66.0, 82.0, 13.0, 17.0)]}
    cut = {"z+": [big] + wins["z+"], "x-": [west] + wins["x-"], "z-": [high] + wins["z-"], "x+": wins["x+"]}
    lined = {"z+": [(61.2, 82.8, -1.0, 16.2)], "x-": [(37.2, 48.8, -1.0, 10.8)], "z-": [(50.4, 61.6, F - 3.0, F + DOOR_H + 0.8)]}
    floor(b, swell(bands, -T), gf, gf, "#7a86a0")
    lay(b, swell(bands, -T - 0.06), gf, "#8a96b0", "pgn_plate", 6.0)
    hull(b, bands, T, 0.0, HEAD, YELLOW, cut)
    hull(b, swell(bands, -T), 0.06, gf, HEAD, "#ffe9b0", cut, collide=False)
    hull(b, swell(bands, 0.5), 0.5, 0.0, 1.8, DARK, lined)
    hull(b, swell(bands, 0.25), 0.25, 18.3, 19.1, WHITE)
    hull(b, swell(bands, 0.5), 0.5, HEAD - 0.8, HEAD, WHITE)
    for side, axis, at in (("x-", "z", x0 + T / 2.0), ("x+", "z", x1 - T / 2.0), ("z-", "x", z0 + T / 2.0), ("z+", "x", z1 - T / 2.0)):
        for a, c, sill, top in wins[side]:
            window(b, axis, at, T, a, c, sill, top, WHITE, proud=0.3)
            size = [0.3, top - sill, c - a] if axis == "z" else [c - a, top - sill, 0.3]
            p = [at, (sill + top) / 2.0, (a + c) / 2.0] if axis == "z" else [(a + c) / 2.0, (sill + top) / 2.0, at]
            b.box(p, size, GLASS, material="glass", alpha=0.34)
    dark = shade(YELLOW, -0.16)
    for axis, at, lo, hi, holes in (("z", x0 - 0.12, z0 + 4, z1 - 4, cut["x-"]), ("z", x1 + 0.12, z0 + 4, z1 - 4, cut["x+"]),
                                    ("x", z0 - 0.12, x0 + 4, x1 - 4, cut["z-"]), ("x", z1 + 0.12, x0 + 4, x1 - 4, cut["z+"])):
        for k in range(int((hi - lo) // 4.6) + 1):
            u = (lo + hi) / 2.0 + (k - int((hi - lo) // 4.6) / 2.0) * 4.6
            if u - 0.4 < lo or u + 0.4 > hi or any(a - 1.0 < u + 0.4 and c + 1.0 > u - 0.4 for a, c, _, _ in holes):
                continue
            b.box([at, 10.05, u] if axis == "z" else [u, 10.05, at], [0.24, 16.5, 0.7] if axis == "z" else [0.7, 16.5, 0.24], dark)
    # the roof: a saw's teeth, a skylight in every one, snow behind each
    floor(b, swell(bands, 0.9), ROOF, 1.2, WHITE)
    for k in range(4):
        z = z0 + 3.0 + k * 9.6
        cube(b, x0 + 5.0, x1 - 5.0, ROOF, ROOF + 1.6, z, z + 8.4, YELLOW)
        cube(b, x0 + 5.0, x1 - 5.0, ROOF + 1.6, ROOF + 3.4, z + 4.6, z + 8.4, YELLOW)
        cube(b, x0 + 6.0, x1 - 6.0, ROOF + 1.9, ROOF + 3.1, z + 8.4, z + 8.6, "#7ad8ff", material="neon")
        cube(b, x0 + 4.8, x1 - 4.8, ROOF + 3.4, ROOF + 4.2, z + 4.4, z + 8.7, SNOW)
        cube(b, x0 + 4.9, x1 - 4.9, ROOF + 1.6, ROOF + 2.2, z - 0.1, z + 4.4, SNOW)
    letters(b, 52.0, 14.8, z1, "GARAGE", 3.0, DARK, YELLOW, "z+", depth=0.4)
    # the roller door, rolled up in its housing
    cube(b, 61.4, 82.6, 15.34, 18.0, z1 - T - 1.6, z1 - T, STEEL_DARK)
    for x in (61.7, 82.3):
        cube(b, x - 0.3, x + 0.3, gf, 15.4, z1 - T - 0.9, z1 - T, YELLOW)
    beams(b, swell(bands, -T - 0.06), HEAD, dark, "x", 9.0, 1.0)
    for x in (54.0, 72.0):
        lamp_strip(b, x - 0.8, x + 0.8, 38.0, 60.0, HEAD - 1.0)
    # the gantry and its stair
    grid = [rect(47.3, 84.7, z0 + T + 0.06, 29.2), rect(x0 + T + 0.06, x1 - T - 0.06, 29.2, 34.0)]
    for area in grid:
        slab(b, area, F, 0.7, STEEL)
        tiled(b, area, F, STEEL, "xm_ripstop", 6.0)
    fence(b, "x", 33.7, x0 + T + 0.06, 82.2, F, DARK, YELLOW)
    steps_up(b, "z", 54.0, 34.0, 82.6, x1 - T - 0.06, gf, F, STEEL, thick=1.2, edge=YELLOW, rail_colour=YELLOW, rails="lo")
    for x in (50.0, 66.0, 80.0):
        b.box([x, (gf + F - 0.7) / 2.0, 33.2], [0.9, F - 0.7 - gf, 0.9], YELLOW)
    # Margaret
    stamp(b, [B(-3.6, 0.0, 0.0, 2.6, 2.6, 17.0, "#1c2030"), B(3.6, 0.0, 0.0, 2.6, 2.6, 17.0, "#1c2030"), B(0.0, 1.6, 0.0, 5.0, 1.4, 16.0, DARK),
              B(0.0, 2.8, -2.0, 9.0, 1.4, 14.0, ORANGE), B(0.0, 4.2, 4.0, 7.6, 1.6, 4.4, ORANGE), B(0.0, 4.2, -2.6, 8.4, 0.5, 8.6, "#d86a10"),
              B(0.0, 9.6, -2.6, 9.0, 0.7, 9.4, WHITE), B(-4.0, 4.7, -2.6, 0.4, 2.0, 8.6, ORANGE), B(4.0, 4.7, -6.0, 0.4, 2.0, 1.8, ORANGE), B(4.0, 4.7, 0.9, 0.4, 2.0, 1.6, ORANGE), B(0.0, 4.7, -6.7, 8.4, 4.9, 0.4, ORANGE),
              B(0.0, 6.7, 1.5, 7.6, 2.9, 0.2, "#9adcff", m="glass", a=0.5), B(-4.0, 6.7, -2.6, 0.2, 2.9, 8.2, "#9adcff", m="glass", a=0.5), B(0.0, 1.0, 9.4, 12.0, 4.0, 0.8, YELLOW), B(0.0, 0.8, 9.9, 12.0, 0.6, 0.6, STEEL),
              B(-3.0, 2.0, 8.6, 0.6, 0.8, 1.6, STEEL), B(3.0, 2.0, 8.6, 0.6, 0.8, 1.6, STEEL), B(-2.4, 4.6, 6.24, 1.4, 0.9, 0.12, "#fff6c0", m="neon"), B(2.4, 4.6, 6.24, 1.4, 0.9, 0.12, "#fff6c0", m="neon"),
              B(0.0, 4.6, 6.24, 2.6, 0.9, 0.1, WHITE, dec=sign_decal("MARGARET", WHITE, RED, 2.9)), C(0.0, 10.3, -4.0, 1.2, 1.0, 1.2, ORANGE, m="neon"), B(-3.8, 9.4, 1.9, 0.5, 0.9, 0.5, WHITE), B(3.8, 9.4, 1.9, 0.5, 0.9, 0.5, WHITE)]
          + [M("disc", sx * 4.92, 0.4, -6.4 + 3.2 * k, 2.0, 2.0, 0.2, YELLOW, turn=1) for sx in (-1.0, 1.0) for k in range(5)], 55.0, 49.0, gf)
    # the sled on its rails: two boosters, a seat for one, a nose like a pencil
    for x in (69.6, 74.4):
        cube(b, x - 0.3, x + 0.3, gf, gf + 0.6, 38.0, 65.9, STEEL)
    stamp(b, [B(0.0, 0.6, 0.0, 4.4, 0.5, 14.0, STEEL_DARK), B(-2.4, 0.6, 5.0, 0.8, 1.0, 1.6, DARK), B(2.4, 0.6, 5.0, 0.8, 1.0, 1.6, DARK), B(-2.4, 0.6, -5.0, 0.8, 1.0, 1.6, DARK), B(2.4, 0.6, -5.0, 0.8, 1.0, 1.6, DARK),
              B(0.0, 1.1, 0.4, 3.0, 2.4, 9.0, RED), B(0.0, 1.3, 5.6, 2.2, 1.8, 2.0, RED), B(0.0, 1.6, 7.2, 1.2, 1.2, 1.4, WHITE), B(0.0, 3.5, 0.6, 2.0, 0.3, 2.4, DARK), B(0.0, 3.5, -0.8, 2.0, 2.4, 0.5, DARK), B(0.0, 3.4, 2.4, 2.0, 1.4, 0.2, "#9adcff", m="glass", a=0.5),
              B(-1.4, 1.6, -5.4, 1.8, 1.8, 3.4, WHITE), B(1.4, 1.6, -5.4, 1.8, 1.8, 3.4, WHITE), B(-1.4, 1.9, -7.3, 1.2, 1.2, 0.5, "#ff7a2a", m="neon"), B(1.4, 1.9, -7.3, 1.2, 1.2, 0.5, "#ff7a2a", m="neon"),
              B(0.0, 3.5, -4.4, 0.3, 2.6, 2.4, RED), B(1.54, 1.9, 0.6, 0.06, 1.2, 5.0, WHITE, dec="")], 72.0, 47.0, gf)
    for sx, facing in ((-1.0, "x-"), (1.0, "x+")):
        flat(b, 72.0 + sx * 1.5, gf + 2.5, 47.6, 5.6, 1.2, WHITE, sign_decal("STAND BACK", WHITE, RED, 4.6), facing, depth=0.07, collide=False)
    # the shop under the gantry: benches, tools on their board, drums
    stamp(b, fx.counter(14.0, 3.2, body=RED, top=STEEL, doors="#ff6a5a"), 58.0, z0 + T + 1.7, gf)
    flat(b, 58.0, gf + 6.0, z0 + T + 0.06, 14.0, 3.6, "#2a5ab0", "", "z+", depth=0.2)
    for k, (w, h, c) in enumerate(((0.4, 2.2, STEEL), (1.4, 0.5, RED), (0.5, 1.8, ORANGE), (0.9, 0.9, STEEL), (0.3, 2.4, YELLOW), (1.2, 0.4, STEEL), (0.6, 1.6, RED), (0.4, 2.0, STEEL))):
        flat(b, 52.4 + k * 1.6, gf + 6.0, z0 + T + 0.26, w, h, c, "", "z+", depth=0.12)
    for k in range(4):                                       # spare track, coiled
        cube(b, 44.6, 48.6, gf + k * 1.1, gf + 1.0 + k * 1.1, 30.2, 33.0, ("#1c2030", "#2a3048")[k % 2])
    put(b, [("toolbox", 53.4, z0 + T + 1.6, 0, 3.2), ("toolbox", 60.2, z0 + T + 1.7, 0, 3.2), ("first_aid", 63.4, z0 + T + 1.6, 0, 3.2), ("jerrycan", 66.6, 27.0, 0), ("jerrycan", 68.6, 27.2, 0), ("jerrycan", 70.6, 27.0, 1),
            ("survival_barrel", 73.6, 27.4, 0), ("survival_barrel", 76.2, 27.2, 0), ("survival_barrel", 75.0, 29.8, 0), ("gas_bottle", 79.0, 26.8, 0), ("gas_bottle", 80.6, 26.8, 0), ("ski_doo", 46.6, 54.0, 0), ("ski_doo", 46.6, 58.6, 0),
            ("spare_tyre",64.6, 40.6, 0), ("traffic_cone", 64.0, 58.4, 0), ("traffic_cone", 80.0, 57.2, 0), ("sledge", 78.4, 40.0, 0), ("toboggan", 78.6, 45.6, 0), ("skis", 45.6, 36.0, 1), ("snow_shovel", 45.4, 49.6, 1), ("oars", 80.6, 62.4, 3),
            ("heater", 85.6, 60.2, 3), ("route_flag", 64.6, 62.8, 2), ("step_ladder", 64.0, 47.0, 1), ("cool_box", 85.0, 57.4, 3)], gf)
    put(b, [("toolbox", 64.0, 27.6, 0), ("radio", 70.0, 27.4, 0), ("traffic_cone", 48.8, 27.8, 0), ("coiled_hose", 78.0, 28.0, 0), ("parka_stand", 74.6, 26.8, 0), ("fuel_can", 83.0, 27.8, 0), ("krill_tins", 66.8, 27.0, 0)], F)
    # outside: the rails run on to the edge of the ice, to a bank that has
    # stopped the sled before (more than once: look at the holes)
    for x in (69.6, 74.4):
        cube(b, x - 0.3, x + 0.3, 0.0, 0.6, 65.9, 98.0, STEEL)
    for k in range(9):
        cube(b, 68.0, 76.0, 0.0, 0.16, 68.4 + k * 3.4, 69.6 + k * 3.4, WOOD_DARK)
    cube(b, 64.0, 80.0, 0.0, 7.0, 99.0, 103.4, "#d8eaf9")
    cube(b, 63.6, 80.4, 7.0, 7.7, 98.8, 103.6, SNOW)
    for x, y, s in ((67.6, 0.9, 1.0), (72.0, 1.5, 1.2), (76.6, 0.8, 0.9)):
        flat(b, x, y + 2.0 * s, 99.0, 3.4 * s, 4.0 * s, "#d8eaf9", "pgn_hole", "z-", depth=0.05, collide=False)


# ================================================================ arrivals (the pen)
def _arrivals(b: ArenaArea) -> None:
    """Where the relief team lands, and waits with its eyes shut: a round-backed
    hut in pink with a welcome that has seen better days."""
    x0, x1, z0, z1 = ARRIVALS
    gf = 0.4
    door = (83.0, 91.0)
    slab(b, rect(x0 + T, x1 - T, z0 + T, z1 - T), gf, gf, "#7a86a0")
    tiled(b, rect(x0 + T, x1 - T, z0 + T, z1 - T), gf, "#ffc4dc", "tiles", 8.0)
    openings(b, "z", x0 + T / 2.0, T, z0, z1, 0.0, 12.0, PINK, [(door[0], door[1], gf, 9.4)])
    openings(b, "z", x1 - T / 2.0, T, z0, z1, 0.0, 12.0, PINK, [(82.0, 92.0, 4.0, 8.0)])
    for z in (z0 + T / 2.0, z1 - T / 2.0):
        openings(b, "x", z, T, x0 + T, x1 - T, 0.0, 9.0, PINK, [(33.0, 47.0, 3.6, 7.4)])
        window(b, "x", z, T, 33.0, 47.0, 3.6, 7.4, WHITE, proud=0.3)
        b.box([40.0, 5.5, z], [14.0, 3.8, 0.3], GLASS, material="glass", alpha=0.34)
    window(b, "z", x1 - T / 2.0, T, 82.0, 92.0, 4.0, 8.0, WHITE, proud=0.3)
    b.box([x1 - T / 2.0, 6.0, 87.0], [0.3, 4.0, 10.0], GLASS, material="glass", alpha=0.34)
    for a in (door[0] - 0.29, door[1] + 0.29):
        b.box([x0 + T / 2.0, (gf + 9.9) / 2.0, a], [T + 0.6, 9.9 - gf, 0.7], WHITE)
    b.box([x0 + T / 2.0, 9.69, (door[0] + door[1]) / 2.0], [T + 0.6, 0.7, door[1] - door[0]], WHITE)
    # the round back, in steps
    for z_in, y0, y1 in ((0.0, 9.0, 11.0), (2.4, 11.0, 13.0), (5.6, 13.0, 14.6)):
        cube(b, x0 - 0.4, x1 + 0.4, y0, y1, z0 - 0.6 + z_in, z1 + 0.6 - z_in, PINK) if z_in else None
        if not z_in:
            for a, c in ((z0 - 0.6, z0 + 2.4), (z1 - 2.4, z1 + 0.6)):
                cube(b, x0 + T, x1 - T, y0, y1, max(a, z0), min(c, z1), PINK)
    for x in (x0 + 3.6, x0 + 10.4, x1 - 10.4, x1 - 3.6):     # white hoops
        for z_in, y0, y1 in ((2.4, 11.06, 13.4), (5.6, 13.06, 15.0)):
            cube(b, x - 0.5, x + 0.5, y0, y1, z0 - 1.0 + z_in, z1 + 1.0 - z_in, WHITE)
        for z in (z0 - 0.2, z1 + 0.2):
            cube(b, x - 0.5, x + 0.5, 0.0, 11.0, z - 0.2, z + 0.2, WHITE) if not 33.0 < x < 47.0 else None
    cube(b, x0 + 2.0, x0 + 13.0, 14.6, 15.4, z0 + 6.4, z1 - 6.4, SNOW)
    letters(b, x0, 10.6, 87.0, "ARRIVALS", 1.9, WHITE, PINK, "x-", depth=0.3)
    # inside: benches, a banner, what the last team left
    for z in (z0 + 2.3, z1 - 2.3):
        stamp(b, [B(0.0, 0.0, 0.0, 14.0, 1.6, 1.8, WOOD_LIGHT), B(0.0, 1.6, 0.0, 14.2, 0.3, 2.0, "#ff8ac0")], 40.0, z, gf)
    flat(b, x1 - T, 9.6, 87.0, 12.0, 2.4, WHITE, sign_decal("WELCOME! SORRY.", WHITE, PINK, 5.0), "x-", depth=0.15)
    for z, c in ((80.0, "#4a9af0"), (94.0, "#ffd23a")):
        stamp(b, [B(0.0, 0.0, 0.0, 4.4, 7.4, 1.8, c), B(0.0, 7.4, 0.0, 4.6, 0.3, 2.0, DARK), B(-1.1, 3.4, 0.92, 0.16, 0.8, 0.1, DARK), B(1.1, 3.4, 0.92, 0.16, 0.8, 0.1, DARK)], x1 - T - 1.0, z, gf, 3)
    lamp_strip(b, 32.0, 48.0, 86.2, 87.8, 11.0)
    pen_door(b, "z", x0 + T / 2.0, door[0], door[1], gf, 9.4, T, "#c83a7a", decal="hazard")


# ================================================================ the greenhouse
SOIL = 1.6                                      # the garden's ground


def palm(h: float, lean: float = 0.35) -> List[cat.Part]:
    """A palm in blocks: a leaning stack for a trunk, a star of fronds."""
    n = max(3, int(h // 1.5))
    parts = [B(lean * k * k / n, k * h / n, 0.0, 1.5 - 0.6 * k / n, h / n + 0.02, 1.5 - 0.6 * k / n, ("#a8743c", "#8e5e2e")[k % 2]) for k in range(n)]
    x = lean * (n - 1) * (n - 1) / n
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        parts += [B(x + dx * 1.9, h - 0.1, dz * 1.9, 3.4 if dx else 1.3, 0.4, 3.4 if dz else 1.3, "#4ac83a"),
                  B(x + dx * 4.0, h - 0.9, dz * 4.0, 1.8 if dx else 1.1, 0.9, 1.8 if dz else 1.1, "#3aae30")]
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        parts.append(B(x + dx * 1.2, h + 0.1, dz * 1.2, 2.2, 0.5, 2.2, "#5ad848"))
    parts += [S(x + 0.7, h - 0.9, 0.5, 1.0, 1.0, 1.0, WOOD_DARK, ghost=True), S(x - 0.6, h - 0.8, 0.7, 0.9, 0.9, 0.9, WOOD_DARK, ghost=True)]
    return parts


def bed_of(w: float, d: float, plant: str, fruit: str, tall: float = 2.2) -> List[cat.Part]:
    """A raised bed with a crop on canes."""
    parts = [B(0.0, 0.0, 0.0, w, 1.4, d, WOOD), B(0.0, 1.4, 0.0, w - 0.6, 0.1, d - 0.6, "#5a3420")]
    n = max(1, int(w // 2.4))
    for k in range(n):
        x = -w / 2.0 + (k + 0.5) * w / n
        parts += [B(x, 1.4, 0.0, 0.16, tall + 1.0, 0.16, WOOD_LIGHT), R(x, 1.6, 0.0, 1.7, tall * 0.55, 1.6, plant), R(x + 0.1, 1.5 + tall * 0.5, 0.0, 1.3, tall * 0.5, 1.3, shade(plant, 0.12))]
        for q in range(3):
            parts.append(B(x + (-0.7, 0.75, 0.2)[q], 1.9 + 0.6 * q, (0.75, 0.3, -0.8)[(q + k) % 3], 0.5, 0.5, 0.5, fruit))
    return parts


def _garden(b: ArenaArea) -> None:
    """Under the glass it is thirty degrees and raining: a gallery round two
    sides at the height of the pods, a rope bridge to a tree house, a stair
    down round the trunk; tomatoes, a waterfall, a beach, a bar."""
    cx, cz = DOME
    inner = swell(disc(cx, cz, 12.0, 22.0, 30.0), -1.06)
    pond = rect(104.0, 120.4, -30.4, -20.0)
    sand = [rect(99.0, 112.9, -6.4, 0.9), rect(97.0, 102.9, 0.9, 6.0)]
    paths = [rect(88.4, 95.6, -5.0, 8.9), rect(95.6, 120.9, -17.4, -9.6), rect(74.0, 88.4, -11.4, -5.0)]
    floor(b, inner, SOIL, 0.4, "#62c840", holes=[pond] + sand + paths, studs=True)
    for area in paths:
        slab(b, area, SOIL, 0.4, "#e8c890")
    for area in sand:
        slab(b, area, SOIL, 0.4, "#ffe6a8", studs=True)
    # ---- the gallery and its edge
    y = F
    for area in (rect(63.06, 71.0, -31.0, -9.0), rect(71.0, 79.0, -31.0, -23.0), rect(71.06, 81.0, -40.9, -31.0), rect(81.0, 89.0, -40.9, -33.0),
                 rect(81.06, 102.9, -48.9, -40.9), rect(95.0, 103.0, -40.9, -33.0), rect(103.0, 112.9, -40.9, -31.0)):
        slab(b, area, y, 0.8, WOOD)
        tiled(b, area, y, WOOD_LIGHT, "planks", 8.0)
    for axis, at, lo, hi in (("z", 70.7, -23.0, -19.6), ("z", 70.7, -13.4, -9.0), ("x", -9.3, 63.06, 70.4), ("z", 78.7, -31.0, -23.0), ("x", -23.3, 71.0, 78.4),
                             ("x", -31.3, 79.0, 81.0), ("x", -33.3, 81.0, 89.0), ("z", 88.7, -40.9, -33.6), ("x", -41.2, 89.0, 95.0), ("z", 95.3, -40.9, -33.6),
                             ("x", -33.3, 95.0, 103.0), ("x", -31.3, 103.0, 112.9)):
        fence(b, axis, at, lo, hi, y, LIME, WOOD, every=4.0)
    for x, z in ((70.2, -10.0), (78.0, -24.0), (64.4, -20.0), (80.0, -32.0), (88.0, -34.0), (96.0, -34.0), (104.0, -32.0), (111.6, -32.4), (92.0, -47.6)):
        b.box([x, (SOIL + y - 0.8) / 2.0, z], [0.9, y - 0.8 - SOIL, 0.9], WOOD_DARK)
    # ---- the tree, its house, its bridge, its stair
    b.box([cx, (SOIL + 21.0) / 2.0, cz], [4.4, 21.0 - SOIL, 4.4], "#8a5a30")
    for dx, dz, w, d, h in ((2.8, 0.4, 1.6, 2.6, 3.4), (-2.8, -0.6, 1.6, 2.2, 4.2), (0.4, 2.8, 2.4, 1.6, 2.8), (-0.6, -2.8, 2.6, 1.6, 3.8)):
        b.box([cx + dx, SOIL + h / 2.0, cz + dz], [w, h, d], "#7a4e28")
    for piece in carve(rect(86.0, 98.0, -27.0, -13.0), [rect(cx - 2.2, cx + 2.2, cz - 2.2, cz + 2.2)]) + [rect(98.0, 103.0, -27.0, -22.0)]:
        slab(b, piece, y, 0.8, WOOD)
        tiled(b, piece, y, "#d8a060", "planks", 7.0)
    for x, z in ((87.0, -26.0), (97.0, -26.0), (87.0, -14.0), (97.0, -14.0)):
        b.box([x, (SOIL + 18.0) / 2.0, z], [0.8, 18.0 - SOIL, 0.8], WOOD_DARK)
    for k in range(3):                                       # its thatch
        slab(b, rect(84.6 + k * 1.8, 99.4 - k * 1.8, -28.4 + k * 1.8, -11.6 - k * 1.8), 18.7 + k * 0.7, 0.7, ("#e0b050", "#d0a040", "#e8bc5c")[k])
    slab(b, rect(71.0, 86.0, -19.6, -13.4), y, 0.5, WOOD_DARK)
    for k in range(10):
        cube(b, 71.1 + k * 1.49, 72.3 + k * 1.49, y, y + 0.06, -19.4, -13.6, ("#d8a060", "#c89050")[k % 2], collide=False)
    fence(b, "x", -19.3, 71.0, 86.0, y, "#d8b46a", WOOD, every=5.0)
    fence(b, "x", -13.7, 71.0, 86.0, y, "#d8b46a", WOOD, every=5.0)
    fence(b, "z", 86.3, -27.0, -19.6, y, "#d8b46a", WOOD, every=4.0)
    fence(b, "x", -26.7, 86.6, 103.0, y, "#d8b46a", WOOD, every=4.0)
    fence(b, "x", -13.3, 86.6, 98.0, y, "#d8b46a", WOOD, every=4.0)
    fence(b, "z", 97.7, -22.0, -13.6, y, "#d8b46a", WOOD, every=4.0)
    fence(b, "z", 102.7, -26.4, -22.0, y, "#d8b46a", WOOD, every=4.0)
    steps_up(b, "z", -22.0, -10.0, 98.0, 103.0, y, 5.8, WOOD_LIGHT, thick=1.3, edge=LIME, rail_colour=WOOD, rails="hi")
    slab(b, rect(98.0, 103.0, -10.0, -5.0), 5.8, 0.8, WOOD_LIGHT)
    fence(b, "z", 102.7, -10.0, -5.0, 5.8, "#d8b46a", WOOD, every=4.0)
    fence(b, "x", -5.3, 98.0, 102.4, 5.8, "#d8b46a", WOOD, every=4.0)
    steps_up(b, "x", 98.0, 86.0, -10.0, -5.0, 5.8, SOIL + 0.06, WOOD_LIGHT, thick=1.3, edge=LIME, rail_colour=WOOD, rails="hi")
    b.box([102.0, (SOIL + 5.0) / 2.0, -6.0], [0.8, 5.0 - SOIL, 0.8], WOOD_DARK)
    # its crown, up in the upper drums
    for dx, dz, w, h, d, up, c in ((0.0, 0.0, 17.0, 4.0, 17.0, 21.0, "#3aa838"), (-7.0, 5.0, 9.0, 4.0, 9.0, 20.2, "#4ac040"), (8.0, -4.0, 9.0, 4.4, 10.0, 20.4, "#46b83c"), (3.0, 8.4, 10.0, 3.6, 8.0, 21.4, "#56cc48"),
                                   (-4.0, -8.6, 9.0, 4.0, 8.0, 21.6, "#40b03a"), (0.0, 0.0, 12.0, 4.0, 12.0, 25.0, "#54cc46"), (0.0, 0.0, 7.0, 4.0, 7.0, 29.0, "#6ae058")):
        b.add("rbox", [cx + dx, up + h / 2.0, cz + dz], [w, h, d], c)
    for dx, dz, up in ((-9.0, 3.0, 19.6), (6.0, 9.0, 21.0), (9.6, -6.0, 19.8), (-4.0, -10.0, 21.0), (2.0, 5.0, 24.6)):
        b.box([cx + dx, up, cz + dz], [1.3, 1.3, 1.3], ORANGE, collide=False)
    # ---- the crops under the gallery and along the glass
    for x, z, w, q, plant, fruit in ((92.0, -46.4, 18.0, 0, "#4ab03a", RED), (75.6, -37.6, 8.0, 0, "#5ac046", "#ffb02a"), (108.4, -37.6, 8.0, 0, "#4ab03a", RED), (66.0, -20.0, 18.0, 1, "#4ab03a", RED)):
        stamp(b, bed_of(w, 3.2, plant, fruit), x, z, SOIL, q)
    for x, z, h, q in ((86.6, -1.6, 9.4, 0), (108.4,-1.0, 11.0, 1), (100.6, 4.8, 8.6, 3), (83.4, 5.4, 10.0, 2), (118.4, -9.0, 10.6, 2), (84.6, -30.0, 7.6, 3)):
        stamp(b, palm(h), x, z, SOIL, q)
    rng = random.Random(31)
    for area, n in ((rect(71.4, 86.0, -20.0, -13.0), 16), (rect(81.0, 88.0, 3.0, 8.4), 10), (rect(104.0, 112.0, -8.8, -7.0), 6), (rect(80.0, 99.0, -34.0, -29.0), 16)):
        for _ in range(n):
            x, z, h = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3]), rng.uniform(0.7, 1.5)
            b.box([x, SOIL + h / 2.0, z], [0.16, h, 0.16], "#3a9a30", collide=False)
            b.box([x, SOIL + h + 0.2, z], [0.7, 0.4, 0.7], rng.choice((PINK, YELLOW, WHITE, "#ff7ad8", ORANGE, VIOLET)), collide=False)
    # ---- the fall over the gallery's end, its pool, the way out to the hot pools
    for area in ((pond[0], pond[1], pond[2], pond[2] + 0.9), (pond[0], pond[1], pond[3] - 0.9, pond[3]), (pond[0], pond[0] + 0.9, pond[2] + 0.9, pond[3] - 0.9), (pond[1] - 0.9, pond[1], pond[2] + 0.9, pond[3] - 0.9)):
        slab(b, area, SOIL + 1.2, 1.6, "#9a94a8")
    slab(b, rect(pond[0] + 0.9, pond[1] - 0.9, pond[2] + 0.9, pond[3] - 0.9), 1.3, 0.1, "#2aa8c0")
    cube(b, pond[0] + 0.9, pond[1] - 0.9, SOIL + 0.7, SOIL + 0.8, pond[2] + 0.9, pond[3] - 0.9, "#3ad8e8", material="glass", alpha=0.7, collide=False)
    cube(b, 105.0, 111.0, 10.0, 11.0, -34.0, -31.8, "#9a94a8")
    cube(b, 105.6, 110.4, 11.0, 11.1, -34.0, -31.6, "#7ae8f8", collide=False)
    # ---- the beach: two chairs, two suns
    for x, z, c in ((102.4, -3.4, RED), (107.4, -3.4, BLUE)):
        stamp(b, [B(0.0, 0.8, 0.4, 2.8, 0.3, 4.4, c), B(0.0, 1.0, -2.0, 2.8, 2.4, 0.4, c)] + [B(sx * 1.2, 0.0, sz, 0.3, 0.8, 0.3, WOOD) for sx in (-1.0, 1.0) for sz in (-1.8, 2.2)]
              + [B(0.0, 1.1, 0.4, 0.8, 0.04, 4.2, WHITE, ghost=True), B(0.0, 1.5, -1.78, 0.8, 1.8, 0.06, WHITE, ghost=True)], x, z, SOIL)
    stamp(b, [C(0.0, 0.0, 0.0, 0.3, 7.4, 0.3, WOOD_LIGHT), C(0.0, 7.0, 0.0, 6.4, 0.5, 6.4, RED), C(0.0, 7.5, 0.0, 4.2, 0.5, 4.2, WHITE), C(0.0, 8.0, 0.0, 2.0, 0.4, 2.0, RED)], 104.9, -3.4, SOIL)
    # ---- the bar: bamboo, thatch, something with an umbrella in it
    stamp(b, [B(0.0, 0.0, 0.0, 8.6, 3.2, 1.6, "#d8a850", dec="ea24_barnboards"), B(0.0, 3.2, 0.0, 9.0, 0.3, 2.2, WOOD), B(-4.3, 0.0, 1.2, 0.5, 7.6, 0.5, "#c89040"),
              B(4.3, 0.0, 1.2, 0.5, 7.6, 0.5, "#c89040"), B(-4.3, 0.0, -3.0, 0.5, 7.6, 0.5, "#c89040"), B(4.3, 0.0, -3.0, 0.5, 7.6, 0.5, "#c89040"), B(0.0, 7.6, -0.9, 10.6, 0.6, 6.0, "#e0b050"),
              B(0.0, 8.2, -0.9, 8.6, 0.6, 4.4, "#d0a040"), B(0.0, 8.8, -0.9, 5.4, 0.6, 2.6, "#e8bc5c"), B(0.0, 6.2, 1.5, 6.4, 1.4, 0.2, WOOD_DARK, dec=sign_decal("TROPIC BAR", WOOD_DARK, "#ffe06a", 4.6))],
          78.4, -3.8, SOIL, 2)
    for x in (75.6, 78.4, 81.2):
        place(b, "bar_stool", x, -6.6, SOIL)
    put(b, [("cocktail_shaker", 76.0, -3.8, 0, 3.5), ("milkshake", 80.6, -3.8, 0, 3.5), ("snow_globe", 78.2, -3.8, 2, 3.5)], SOIL)
    put(b, [("tomato_plant", 82.6, -44.2, 0), ("tomato_plant", 101.4, -44.4, 0), ("tomato_plant", 73.4, -34.6, 0), ("tomato_plant", 70.0, -12.4, 0), ("tomato_plant", 70.0, -27.4, 0), ("tomato_plant", 111.0, -34.2, 0), ("herb_pot", 86.0, -43.4, 0), ("herb_pot", 98.4, -43.2, 0),
            ("watering_can", 90.0, -43.2, 1), ("watering_can", 79.4, -36.0, 0), ("beehive", 79.0, -20.6, 0), ("beehive", 75.8, -20.4, 0), ("fern", 97.0, -30.0, 0), ("fern", 81.6, -25.6, 0), ("fern", 118.6, -18.4, 0), ("flower_pot", 87.0, 0.4, 0),
            ("flower_pot", 97.0, -0.6, 0), ("lawn_flamingo", 104.4,-0.6, 0), ("lawn_flamingo", 111.0, -5.0, 1), ("sun_lamp", 110.4, -0.4, 2), ("sun_lamp", 100.0, 3.2, 2), ("duck_ring", 99.8, -1.8, 0), ("beach_ball", 106.0, -0.4, 0), ("plush", 107.4, -2.4, 0, 1.1),
            ("veg_crate", 86.6, 6.8, 1), ("veg_crate", 97.6, 7.2, 3), ("wheelbarrow", 80.2, 5.0, 1), ("garden_gnome", 82.4, 7.4, 0), ("cactus_pot", 72.2, -10.2, 0), ("venus_trap", 99.4, -36.8, 0), ("venus_trap", 84.6, -36.8, 0),
            ("cool_box", 112.0, -3.0, 3), ("basket", 77.2, -9.6, 0), ("step_ladder", 104.2, -36.0, 0)], SOIL)
    put(b, [("armchair", 95.4, -16.0, 3), ("telescope", 96.6, -24.8, 1), ("lantern", 87.6, -15.4, 0), ("lantern", 101.8, -23.2, 0), ("herb_pot", 64.4, -29.4, 0), ("herb_pot", 64.4, -10.4, 0), ("tomato_plant", 72.6, -39.4, 0),
            ("fern", 111.4, -39.4, 0), ("potted_plant", 82.6, -47.4, 0), ("potted_plant", 101.4, -47.4, 0), ("birdcage", 75.0, -24.6, 0), ("watering_can", 104.4, -39.6, 0), ("plush", 77.4, -29.6, 2), ("yarn_basket", 88.0, -25.0, 0)], F)


# ================================================================ the observatory
def _observatory(b: ArenaArea) -> None:
    """Up on the crag: the big telescope on its pier (it turns; so does the
    dome), charts of a sky with rather a lot of penguins in it."""
    cx, cz = SEEN
    y = CRAG + 1.2
    ring = swell(disc(cx, cz, 6.5, 11.0, 15.0), -1.26)
    lay(b, ring, y, "#2c3a7a", "felt", 7.0)
    for r, c in ((9.6, GOLD), (9.0, "#2c3a7a")):
        for z0, z1, x0, x1 in disc(cx, cz, r * 0.42, r * 0.72, r):
            cube(b, x0, x1, y + 0.04, y + 0.06 + (0.02 if c != GOLD else 0.0), z0, z1, c, collide=False)
    stamp(b, [C(0.0, 0.0, 0.0, 7.0, 1.2, 7.0, WHITE), C(0.0, 1.2, 0.0, 5.0, 0.3, 5.0, TEAL), C(0.0, 1.5, 0.0, 2.6, 3.4, 2.6, STEEL, m="metal"), B(0.0, 4.9, 0.0, 3.4, 0.6, 3.4, DARK)], cx, cz, y)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 3.0, 2.2, WHITE), B(0.0, 3.0, 0.0, 6.4, 0.3, 2.6, TEAL), B(-1.6, 3.3, -0.4, 2.0, 1.6, 0.3, DARK), B(-1.6, 3.5, -0.22, 1.7, 1.2, 0.04, GLOW, m="neon", ghost=True), B(1.2, 3.3, 0.1, 2.0, 0.1, 1.2, CREAM)], cx -11.8, cz + 0.0, y, 1)
    for x, dec in ((cx + 8.4, "pgn_stars"), (cx - 8.4, "starfield")):
        picture(b, x, y + 5.4, cz - 9.74, 3.6, 4.4, dec, "z+", GOLD)
    put(b, [("telescope", cx + 8.4, cz + 6.6, 2), ("telescope", cx - 8.6, cz + 7.0, 1), ("star_globe", cx + 9.2, cz - 8.4, 0), ("globe", cx - 9.4, cz - 8.2, 0), ("lava_lamp", cx - 11.8, cz + 2.0, 1, 3.3), ("coffee_pot", cx - 11.8, cz - 2.2, 1, 3.3),
            ("armchair", cx + 5.4, cz - 11.4, 0), ("book_stack", cx + 2.8, cz - 12.4, 0), ("satellite_model", cx - 5.2, cz - 12.4, 0), ("heater", cx + 12.6, cz - 5.0, 3), ("plush", cx -5.6, cz + 9.4, 2), ("chess_rook", cx + 12.8, cz + 5.0 + 0.6, 3), ("parka_stand", cx - 12.6, cz + 5.0 + 0.2, 1)], y)
    # the terrace round it
    for x, z, key, q in ((-104.0, -124.0, "anemometer", 0), (-96.0, -126.0, "dish", 0), (-142.0, -84.0, "thermometer", 0), (-146.0, -98.0, "snowman", 1), (-104.0, -80.0, "route_flag", 0), (-128.0, -80.6, "sledge", 1), (-126.0, -126.6, "weather_balloon", 0),
                         (-146.0, -112.0, "ice_block", 0), (-146.4, -116.0, "ice_block", 1), (-98.0, -108.0, "theodolite", 0), (-110.0, -84.0, "snow_shovel", 0)):
        place(b, key, x, z, CRAG, q)
    for x, z, w, d, h in ((-146.0, -126.0, 8.0, 8.0, 1.2), (-146.5, -106.0, 7.0, 9.0, 1.0), (-108.0, -127.0, 12.0, 6.0, 1.2)):
        cube(b, x - w / 2.0, x + w / 2.0, CRAG, CRAG + h, z - d / 2.0, z + d / 2.0, SNOW, studs=True)


# ================================================================ the old hut
def _hut(b: ArenaArea) -> None:
    """The explorers' hut of 1911, with a museum built round it and the snow
    let in on purpose: a stove, a table, bunks, a piano that came the whole
    way by sledge, and a picture of the one who showed them where to go."""
    x0, x1, z0, z1 = -16.0, 16.0, -107.0, -87.0
    y, top, t = F + 0.8, F + 9.8, 0.8
    lay(b, inside(HERITAGE), F, "#f4f6ff", "xm_snow", 8.0, holes=[rect(x0, x1, z0, z1)])
    for x, z, w, d, h in ((-24.6, -106.0, 7.0, 10.0, 1.0), (24.4, -108.0, 7.4, 6.0, 1.0), (-22.0, -109.6, 10.0, 4.4, 0.6), (24.8, -74.0, 6.0, 6.0, 0.9), (-24.8, -73.6, 6.0, 6.0, 0.8)):
        cube(b, x - w / 2.0, x + w / 2.0, F, F + h, z - d / 2.0, z + d / 2.0, SNOW, studs=True)
    slab(b, rect(x0, x1, z0, z1), y, 0.8, WOOD_DARK)
    tiled(b, rect(x0 + t, x1 - t, z0 + t, z1 - t), y, "#9a7048", "planks", 8.0)
    door, side = (-4.0, 4.0, y, y + 8.0), (-101.0, -94.0, y, y + 8.0)
    wins = {"z+": [(-13.0, -8.0, y + 2.6, y + 6.4), (8.0, 13.0, y + 2.6, y + 6.4)], "z-": [(-3.0, 3.0, y + 3.4, y + 6.8)], "x-": [(-103.0, -98.0, y + 2.6, y + 6.4)]}
    dark = "#6a4a34"
    with wrapped(b):
        openings(b, "x", z1 - t / 2.0, t, x0, x1, y, top, dark, [door] + wins["z+"], decal="ea24_barnboards")
        openings(b, "x", z0 + t / 2.0, t, x0, x1, y, top, dark, wins["z-"], decal="ea24_barnboards")
        openings(b, "z", x0 + t / 2.0, t, z0 + t, z1 - t, y, top, dark, wins["x-"], decal="ea24_barnboards")
        openings(b, "z", x1 - t / 2.0, t, z0 + t, z1 - t, y, top, dark, [side], decal="ea24_barnboards")
    for axis, at, spans in (("x", z1 - t / 2.0, wins["z+"]), ("x", z0 + t / 2.0, wins["z-"]), ("z", x0 + t / 2.0, wins["x-"])):
        for a, c, sill, head in spans:
            window(b, axis, at, t, a, c, sill, head, "#c8b48a", proud=0.25)
            p = [at, (sill + head) / 2.0, (a + c) / 2.0] if axis == "z" else [(a + c) / 2.0, (sill + head) / 2.0, at]
            b.box(p, [0.2, head - sill, c - a] if axis == "z" else [c - a, head - sill, 0.2], "#ffe8b0", material="glass", alpha=0.5)
    for a in (-4.29, 4.29):
        b.box([a, y + 4.2, z1 - t / 2.0], [0.7, 8.4, t + 0.5], "#c8b48a")
    b.box([0.0, y + 8.34, z1 - t / 2.0], [7.9, 0.8, t + 0.5], "#c8b48a")
    for a in (-101.29, -93.71):
        b.box([x1 - t / 2.0, y + 4.2, a], [t + 0.5, 8.4, 0.7], "#c8b48a")
    b.box([x1 - t / 2.0, y + 8.34, -97.5], [t + 0.5, 0.8, 6.9], "#c8b48a")
    # the roof in steps, felted, with their snow still on it; the stove pipe
    for k in range(3):
        slab(b, rect(x0 - 1.2, x1 + 1.2, z0 - 1.2 + k * 3.2, z1 + 1.2 - k * 3.2), top + 0.7 + k * 0.9, 0.9 if k else 0.7, ("#4a3a30", "#54443a", "#4a3a30")[k])
    slab(b, rect(x0 + 1.0, x1 - 6.0, -98.6, -94.0), top + 3.1, 0.6, SNOW)
    slab(b, rect(x0 - 0.8, x0 + 14.0, z0 - 1.0, z0 + 1.6), top + 1.2, 0.5, SNOW)
    for y0, y1, w in ((top + 0.4, HEAD + 2.4, 1.3), (HEAD + 2.9, HEAD + 6.0, 1.3), (HEAD + 6.0, HEAD + 6.4, 2.0)):      # (up to the glass, and on from it)
        b.cyl([-9.0, (y0 + y1) / 2.0, -97.0], [w, y1 - y0, w], "#3a3a44", material="metal")
    # steps up to its doors
    slab(b, rect(-5.4, 5.4, z1, z1 + 2.6), F + 0.4, 0.4, WOOD)
    slab(b, rect(x1, x1 + 2.6, -102.0, -93.0), F + 0.4, 0.4, WOOD)
    letters(b, 0.0, y + 9.8, z1 + 1.2 - 0.0, "1911", 1.7, WOOD_DARK, "#ffe8b0", "z+", depth=0.25)
    # ---- inside
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 0.4, 3.0, "#3a3a44"), C(0.0, 0.4, 0.0, 2.6, 3.4, 2.6, "#2a2a34", m="metal"), C(0.0, 3.8, 0.0, 2.9, 0.3, 2.9, "#3a3a44", m="metal"), C(0.0, 4.1, 0.0, 1.0, 5.0, 1.0, "#3a3a44", m="metal"),
              B(0.0, 1.0, 1.2, 1.4, 1.2, 0.3, "#ff8a2a", m="neon")], -9.0, -97.0, y)
    stamp(b, fx.table(13.0, 3.6, top=WOOD, legs=WOOD_DARK), 1.6, -96.4, y)
    for z in (-99.4, -93.4):
        stamp(b, [B(0.0, 1.3, 0.0, 12.0, 0.3, 1.2, WOOD), B(-5.0, 0.0, 0.0, 0.4, 1.3, 1.0, WOOD_DARK), B(5.0, 0.0, 0.0, 0.4, 1.3, 1.0, WOOD_DARK)], 1.6, z, y)
    for x in (-11.6, 9.6):                                   # the bunks: two high, fur blankets
        for level in (0.0, 4.2):
            stamp(b, [B(0.0, 0.6, 0.0, 7.0, 0.4, 3.4, WOOD), B(0.0, 1.0, 0.0, 6.6, 0.6, 3.0, "#d8c8a0"), R(0.6, 1.5, 0.0, 5.0, 0.6, 3.1, ("#7a5a40", "#a88a60")[int(level > 0)]), R(-2.6, 1.5, 0.0, 1.2, 0.5, 2.4, CREAM)], x, z0 + t + 1.8, y + level)
        for dx in (-3.4, 3.4):
            b.box([x + dx, y + 3.6, z0 + t + 3.4], [0.4, 7.2, 0.4], WOOD_DARK)
    stamp(b, [B(0.0, 0.0, 0.0, 6.0, 4.6, 2.0, "#4a2e1e"), B(0.0, 2.4, 1.3, 5.6, 0.5, 1.2, "#4a2e1e"), B(0.0, 2.9, 1.4, 5.2, 0.1, 0.9, CREAM), B(0.0, 4.6, 0.0, 6.3, 0.3, 2.3, "#5a3a26"), B(0.0, 3.4, 1.05, 4.0, 1.0, 0.1, CREAM)]
          + [B(-2.2 + 0.62 * k, 3.0, 1.2, 0.26, 0.08, 0.5, "#1c1a20") for k in range(8)], x1 - t - 1.1, -90.6, y, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 0.3, 1.6, WOOD), B(0.0, 2.6, 0.0, 9.0, 0.3, 1.6, WOOD), B(0.0, 5.2, 0.0, 9.0, 0.3, 1.6, WOOD), B(-4.4, 0.0, 0.0, 0.3, 7.4, 1.6, WOOD_DARK), B(4.4, 0.0, 0.0, 0.3, 7.4, 1.6, WOOD_DARK)]
          + [C(-3.6 + 0.9 * k, lev + 0.3, 0.1, 0.72, 1.0 + (k % 3) * 0.24, 0.72, ("#c84a3a", "#d8c08a", "#4a7a5a", "#5a6ab0", "#d8a030")[(k + int(lev)) % 5]) for lev in (0.0, 2.6, 5.2) for k in range(9)], x0 + t + 0.9, -92.4, y, 1)
    picture(b,5.6, y + 6.0, z0 + t,2.6, 3.2, "pgn_guide", "z+", GOLD)
    picture(b, x1 - t, y + 6.0, -104.0, 3.0, 2.4, "pgn_photo", "x-", WOOD_DARK)
    cube(b, x0 + t, x1 - t, top - 0.08, top, z0 + t, z1 - t, "#e0b888")
    for k in range(5):                                       # its rafters
        x = -12.0 + k * 6.0
        cube(b, x - 0.35, x + 0.35, top - 0.7, top - 0.06, z0 + t, z1 - t, "#a87848")
    b.cyl([1.6, top - 0.9, -96.4], [0.1, 1.8, 0.1], DARK, collide=False)
    b.box([1.6, top - 2.4, -96.4], [1.0, 1.3, 1.0], WARM, material="neon", collide=False)
    put(b, [("tin_crate", -13.8, -89.4, 1), ("tin_crate", 5.0, -104.6, 0), ("lantern", -2.6, -96.4, 0, 3.0), ("gramophone", 5.4, -96.4, 0, 3.0), ("teacups", 1.0, -96.0, 0, 3.0), ("log_basket", -11.8, -99.8, 0), ("fish_rack", -5.6, -89.0, 2), ("skis", 13.4, -103.4, 3),
            ("sleeping_bag",2.0, -104.8, 0), ("rocking_chair", -8.0, -92.6, 1), ("wine_crate", -5.0, -104.8, 0), ("stock_pot", -12.0, -95.0, 0), ("book_stack", 3.4, -97.0, 0, 3.0), ("carriage_clock", -1.0, -97.0, 0, 3.0)], y)
    # ---- the hall round it: a dog team in ice, ropes, labels, a snow machine
    for k, (x, z) in enumerate(((-9.0, -78.0), (-9.0, -73.6), (-3.8, -78.0), (-3.8, -73.6))):
        place(b, "husky", x, z, F, 1)
    place(b, "sledge", 5.4, -75.8, F, 1)
    for z in (-78.0, -73.6):                                 # the traces, from the dogs back to the sledge
        cube(b, -10.0, 3.7, F + 1.4, F + 1.56, z - 0.08, z + 0.08, "#8a3a2a")
    for x, z in ((-13.0, -81.0), (-6.4, -81.0), (0.2, -81.0), (6.8, -81.0), (10.0, -78.0), (10.0, -73.6)):
        place(b, "stanchion", x, z, F)
    put(b, [("tin_crate", 13.4, -84.6, 0), ("tin_crate", 16.0, -84.4, 0), ("route_flag", 20.8, -72.4, 0), ("snowman", 24.6, -84.6, 3), ("snowman", -24.8, -98.0, 1), ("skis", -19.0, -105.4, 0), ("skis", 20.0, -106.0, 0), ("fish_rack", 21.0, -100.4, 3), ("ice_block", -20.6, -82.0, 0), ("ice_block", -23.4, -81.0, 1),
            ("museum_bench", -20.0, -76.6, 1), ("museum_bench", 19.0, -78.4, 3), ("thermometer", 9.6, -109.8, 0), ("snow_shovel", -8.4, -110.4, 0), ("toboggan", 14.0, -110.4, 1), ("plush", 27.0, -80.6, 3), ("theodolite", -14.0, -84.0, 0)], F)
    for x, z, words in ((-17.4, -78.0, "PLEASE DO NOT PAT THE ICE"), (12.6, -80.6, "BUILT 1911. STILL COLD.")):
        stamp(b, [B(0.0, 0.0, 0.0, 0.3, 3.0, 0.3, DARK), B(0.0, 3.0, 0.0, 3.6, 1.6, 0.3, DARK), B(0.0, 3.1, 0.16, 3.4, 1.4, 0.06, CREAM, dec=sign_decal(words, CREAM, INK, 2.4))], x, z, F)


# ================================================================ under the ice, dressed
def _rough(b, side: str, at: float, spans: Sequence[Tuple[float, float]], seed: int, y0: float = CAVE, y1: float = CAVE_TOP,
           deep: float = 1.0) -> None:
    """Break up a cave wall: ``side`` is the way its face looks, ``at`` where
    the face is; shelves of ice stand out of it at the foot and under the
    roof, and here and there a vein of old light runs up it."""
    rng = random.Random(seed)
    tones = ("#5ab4ee", "#3f98dc", "#79c8f6", "#4aa4e4")
    s = 1.0 if side.endswith("+") else -1.0

    def out(a: float, c: float, d: float, lo: float, hi: float, colour: str, **kw) -> None:
        lo_d, hi_d = (at - 0.05, at + d) if s > 0 else (at - d, at + 0.05)
        if side[0] == "x":
            cube(b, lo_d, hi_d, lo, hi, a, c, colour, **kw)
        else:
            cube(b, a, c, lo, hi, lo_d, hi_d, colour, **kw)
    for lo, hi in spans:
        u = lo
        while u < hi - 1.5:
            w = min(hi - u, rng.uniform(4.0, 9.0))
            if hi - u - w < 2.0:
                w = hi - u
            foot = rng.uniform(1.6, 5.4)
            out(u, u + w, deep * rng.uniform(0.5, 1.6), y0, y0 + foot, rng.choice(tones))
            head = rng.uniform(1.4, 3.6)
            out(u + 0.2, u + w - 0.2, deep * rng.uniform(1.2, 2.6), y1 - head, y1, rng.choice(tones))
            if rng.random() < 0.42:
                v = u + w * rng.uniform(0.25, 0.75)
                out(v - 0.18, v + 0.18, 0.14, y0 + foot, y1 - head, GLOW, material="neon", collide=False)
            u += w


def crystal(b, x: float, z: float, y: float, s: float, colour: str = GLOW) -> None:
    """A cluster of lit ice."""
    for dx, dz, w, h in ((0.0, 0.0, 1.3, 4.6), (1.1, 0.5, 0.9, 2.9), (-0.9, 0.7, 1.0, 3.4), (0.2, -1.0, 0.8, 2.2)):
        b.box([x + dx * s, y + h * s / 2.0, z + dz * s], [w * s, h * s, w * s], colour, material="neon")


def _sky_of(x: float, z: float) -> float:
    """How high the ice hangs over a point of the caves."""
    for area, top in ((CROWN, CROWN_TOP), (VAULT, VAULT_TOP)):
        if area[0] < x < area[1] and area[2] < z < area[3]:
            return top
    return CAVE_TOP


def _ceiling(b, area: Rect, seed: int, share: float = 0.5) -> None:
    """Daylight in the roof of a cave: where the ice is thin it glows in
    broken panes, and between them it hangs down in blocks."""
    rng = random.Random(seed)
    nx, nz = max(1, int((area[1] - area[0]) // 6.0)), max(1, int((area[3] - area[2]) // 6.0))
    for i in range(nx):
        for j in range(nz):
            x0, z0 = area[0] + (area[1] - area[0]) * i / nx, area[2] + (area[3] - area[2]) * j / nz
            dx, dz = (area[1] - area[0]) / nx, (area[3] - area[2]) / nz
            tops = {_sky_of(x0 + dx * u, z0 + dz * v) for u in (0.02, 0.98) for v in (0.02, 0.98)}
            if len(tops) > 1 or (x0 + dx > PANE[0] - 1.0 and x0 < PANE[1] + 1.0 and z0 + dz > PANE[2] - 1.0 and z0 < PANE[3] + 1.0):
                continue
            top = tops.pop()
            a, c = x0 + rng.uniform(0.2, dx * 0.3), x0 + dx - rng.uniform(0.2, dx * 0.3)
            e, f = z0 + rng.uniform(0.2, dz * 0.3), z0 + dz - rng.uniform(0.2, dz * 0.3)
            if rng.random() < share:
                cube(b, a, c, top - 0.1, top + 0.02, e, f, rng.choice(("#3a9ce2", "#46a8ea", "#62c0f6", "#55b2f0")), material="neon", collide=False)
                if rng.random() < 0.6:                       # a brighter heart to it
                    cube(b, a + 0.8, c - 0.8, top - 0.16, top - 0.08, e + 0.7, f - 0.7, "#a4e4ff", material="neon", collide=False)
            else:
                cube(b, a, c, top - rng.uniform(0.7, 2.6 if top < -5.0 else 1.2), top, e, f, rng.choice(("#a8e0ff", "#8ad0fa", "#c0ecff")))


def _cave(b: ArenaArea) -> None:
    """The caves: the drill's chamber, the blue cathedral with the First
    Penguin in the middle of it, the lake, the penguins' own board room."""
    cx0, cx1, cz0, cz1 = CATHEDRAL
    _rough(b, "x+", cx0, [(38.0, 41.6), (51.4, 94.0)], 1)
    _rough(b, "x-", cx1, [(38.0, 53.6), (63.4, 77.6), (90.4, 94.0)], 2)
    _rough(b, "z+", cz0, [(-42.0, 32.0)], 3)
    _rough(b, "z-", cz1, [(-42.0, 32.0)], 4)
    _rough(b, "x+", -74.0, [(29.0, 32.6), (44.4, 51.0)], 5, deep=0.5)
    _rough(b, "z-", 51.0, [(-73.4, -53.0)], 6, deep=0.5)
    _rough(b, "z+", 42.0, [(-51.6, -44.4)], 7, deep=0.3)
    _rough(b, "z+", 33.0, [(-97.4, -76.0)], 8, deep=0.6)
    _rough(b, "z-", 44.0, [(-89.4, -76.0)], 9, deep=0.6)
    _rough(b, "z+", 78.0, [(35.0, 61.0)], 10, deep=0.6)
    _rough(b, "z-", 90.0, [(35.0, 53.4)], 11, deep=0.6)
    _rough(b, "z-", 98.0, [(54.6, 103.6)], 12, deep=0.6)
    _rough(b, "z+", 82.0, [(62.6, 77.4)], 13, deep=0.6)
    _rough(b, "z+", 86.0, [(78.6, 103.6)], 14, deep=0.6)
    # the crevasse's rims, broken; a rail of flags along them
    rng = random.Random(77)
    x0, x1, z0, z1 = CREVASSE
    for z, dz in ((z0, -1.0), (z1, 1.0)):
        u = x0
        while u < x1 - 2.0:
            w = min(x1 - u, rng.uniform(4.0, 8.0))
            if not (z == z0 and 114.0 < u + w and u < 130.0) and not (z == z1 and 114.0 < u + w and u < 130.0):
                h = rng.uniform(0.9, 2.2)
                cube(b, u, u + w - 0.4, 0.0, h, min(z, z + dz * 1.6), max(z, z + dz * 1.6), rng.choice((SNOW, "#dff0fd")))
            u += w
    for k in range(6):                                       # ledges down its walls
        for z, dz in ((z0, 1.0), (z1, -1.0)):
            u = x0 + 3.0 + k * 6.6 + (2.0 if dz < 0 else 0.0)
            top = -2.0 - ((k * 5 + (3 if dz < 0 else 0)) % 7) * 0.9
            floor_here = -(x1 - u) * 20.0 / 40.0
            if top - 2.2 > floor_here + 9.0:
                cube(b, u, u + 5.0, top - 2.2, top, min(z, z + dz * 1.6), max(z, z + dz * 1.6), "#79c8f6")
    # the ice overhead lets the day through: it glows, a deep blue everywhere ...
    lit = [(piece, CAVE_TOP) for area in (CATHEDRAL, rect(34.0, 62.0, 78.0, 90.0), rect(62.0, 78.0, 82.0, 98.0), rect(78.0, 104.0, 86.0, 98.0), rect(-90.0, -74.0, 33.0, 44.0)) for piece in carve(area, [VAULT])]
    lit += [(piece, VAULT_TOP) for piece in carve(VAULT, [CROWN])] + [(piece, CROWN_TOP) for piece in carve(CROWN, [PANE])]
    for (x0, x1, z0, z1), top in lit:
        cube(b, x0 + 0.06, x1 - 0.06, top - 0.03, top + 0.04, z0 + 0.06, z1 - 0.06, {CAVE_TOP: "#1f62a2", VAULT_TOP: "#2a78ba", CROWN_TOP: "#3a92d2"}[top], material="neon", collide=False)
    # ... and, where it is thinnest, as bright as a window
    _ceiling(b, rect(cx0 + 2.0, cx1 - 2.0, cz0 + 2.0, cz1 - 2.0), 21, 0.5)
    _ceiling(b, rect(56.0, 76.0, 84.0, 96.0), 22)
    _ceiling(b, rect(79.0, 103.0, 87.0, 97.0), 23)
    _ceiling(b, rect(36.0, 53.0, 79.0, 89.0), 24)
    _ceiling(b, rect(-88.0, -76.0, 34.0, 43.0), 25, 0.7)
    # pillars and stalactites
    for x, z, w in ((-30.0, 47.0, 3.6), (22.0, 47.0, 4.0), (24.0, 72.0, 3.4), (-14.0, 86.0, 3.6)):
        b.box([x, (CAVE + CAVE_TOP) / 2.0, z], [w, 14.0, w], "#79c8f6")
        b.box([x, CAVE + 1.0, z], [w + 2.0, 2.0, w + 2.0], "#5ab4ee")
        b.box([x, CAVE_TOP - 1.2, z], [w + 2.4, 2.4, w + 2.4], "#5ab4ee")
        for dx, dz in ((w / 2.0 + 0.04, 0.0), (-w / 2.0 - 0.04, 0.0)):
            b.box([x + dx, CAVE + 6.6, z + dz], [0.12, 7.0, 0.5], GLOW, material="neon", collide=False)
    rng = random.Random(9)
    n = 0
    while n < 34:
        area = rng.choice((CATHEDRAL, CATHEDRAL, CATHEDRAL, rect(80.0, 102.0, 88.0, 96.0), rect(36.0, 60.0, 80.0, 88.0), rect(-96.0, -78.0, 35.0, 42.0)))
        x, z = rng.uniform(area[0] + 2.0, area[1] - 2.0), rng.uniform(area[2] + 2.0, area[3] - 2.0)
        if -16.5 < x < 8.5 and 51.0 < z < 74.0 or len({_sky_of(x + dx, z + dz) for dx in (-1.0, 1.0) for dz in (-1.0, 1.0)}) > 1:
            continue
        h = rng.uniform(1.6, 4.6)
        b.add("icicle", [x, _sky_of(x, z) - h / 2.0 + 0.1, z], [h * 0.36, h, h * 0.36], rng.choice(("#dff6ff", "#a8e4ff", "#c4eeff")), collide=False)
        n += 1
    # ---- the First Penguin, in the ice, looking up
    fx_, fz = FIRST
    y = CAVE
    skin, pale, gold, foot = "#1f3f78", "#d4f0ff", "#ffd05a", "#f0a23a"
    for sx in (-1.0, 1.0):
        cube(b, fx_ + sx * 3.0 - 2.2, fx_ + sx * 3.0 + 2.2, y, y + 1.6, fz - 2.0, fz + 6.0, foot)
        for k in range(3):
            cube(b, fx_ + sx * 3.0 - 1.9 + k * 1.4, fx_ + sx * 3.0 - 0.9 + k * 1.4, y, y + 1.1, fz + 6.0, fz + 7.2, foot)
    cube(b, fx_ - 6.0, fx_ + 6.0, y + 1.6, y + 11.4, fz - 5.0, fz + 4.4, skin)
    cube(b, fx_ - 4.6, fx_ + 4.6, y + 2.0, y + 10.6, fz + 4.4, fz + 5.4, pale)
    cube(b, fx_ - 4.0, fx_ + 4.0, y + 9.0, y + 11.0, fz + 5.4, fz + 5.7, gold)
    for sx, up in ((-1.0, 0.0), (1.0, 1.8)):                 # one flipper half raised
        cube(b, fx_ + sx * 6.9 - 0.9, fx_ + sx * 6.9 + 0.9, y + 3.0 + up, y + 11.0 + up * 0.4, fz - 2.6, fz + 2.2, skin)
    cube(b, fx_ - 1.8, fx_ + 1.8, y + 1.4, y + 4.6, fz - 6.6, fz - 5.0, skin)
    cube(b, fx_ - 4.4, fx_ + 4.4, y + 11.4, y + 13.0, fz - 3.6, fz + 3.6, RED)            # a scarf, 1911, hand-knitted
    cube(b, fx_ + 1.4, fx_ + 3.8, y + 5.0, y + 11.6, fz + 5.7, fz + 6.4, RED)
    cube(b, fx_ + 1.2, fx_ + 4.0, y + 4.4, y + 5.0, fz + 5.6, fz + 6.5, CREAM)
    # its head thrown back, up in the window: a pair of eyes to look down at
    # (the lids and the pupils are a rig's), the beak, a crown under the glass
    cube(b, fx_ - 4.0, fx_ + 4.0, y + 13.0, y + 17.4, fz - 5.6, fz + 1.4, skin)
    for sx in (-1.0, 1.0):
        cube(b, fx_ + sx * 2.0 - 1.6, fx_ + sx * 2.0 + 1.6, y + 14.4, y + 17.5, fz - 1.4, fz + 1.7, pale)
    cube(b, fx_ - 1.4, fx_ + 1.4, y + 14.2, y + 16.0, fz + 1.7, fz + 5.0, gold)
    cube(b, fx_ - 1.1, fx_ + 1.1, y + 13.4, y + 14.2, fz + 1.4, fz + 4.2, "#e8a83a")
    cube(b, fx_ - 2.6, fx_ + 2.6, y + 17.4, y + 18.0, fz - 5.2, fz - 2.2, GOLD, material="metal")
    for dx, dz in ((-2.2, -2.6), (0.0, -2.6), (2.2, -2.6), (-2.2, -4.8), (0.0, -4.8), (2.2, -4.8)):
        b.box([fx_ + dx, y + 18.35, fz + dz], [0.8, 0.8, 0.8], GOLD, material="metal")
    # the block round it: glass one cannot walk into, frost up its corners
    ix0, ix1, iz0, iz1 = fx_ - 10.0, fx_ + 10.0, fz - 9.0, fz + 9.6
    for a in ((ix0, ix0 + 0.5, iz0, iz1), (ix1 - 0.5, ix1, iz0, iz1), (ix0 + 0.5, ix1 - 0.5, iz0, iz0 + 0.5), (ix0 + 0.5, ix1 - 0.5, iz1 - 0.5, iz1)):
        cube(b, a[0], a[1], CAVE, CROWN_TOP, a[2], a[3], "#9ae8ff", material="glass", alpha=0.2)
    for x in (ix0, ix1):
        for z in (iz0, iz1):
            cube(b, x - 0.9, x + 0.9, CAVE, CROWN_TOP, z - 0.9, z + 0.9, "#a8e4ff")
            b.box([x + (1.7 if x < fx_ else -1.7), CAVE + 1.8, z], [1.8, 3.6, 1.6], "#c4eeff")
            b.box([x, CAVE + 1.2, z + (1.6 if z < fz else -1.6)], [1.5, 2.4, 1.8], "#c4eeff")
    for a in ((ix0, ix1, iz0 - 1.6, iz0), (ix0, ix1, iz1, iz1 + 1.6), (ix0 - 1.6, ix0, iz0 - 1.6, iz1 + 1.6), (ix1, ix1 + 1.6, iz0 - 1.6, iz1 + 1.6)):
        slab(b, a, CAVE + 0.5, 0.5, "#c4eeff")
    # what the congregation has brought it
    for k, (x, z, key) in enumerate(((-9.6, 74.4, "fish_bucket"), (-6.8, 75.6, "egg"), (-4.0, 74.8, "krill_tins"), (-1.2, 75.6, "egg"), (1.6, 74.4, "fish_bucket"), (-12.4, 75.8, "lantern"), (4.4, 75.8, "lantern"),
                                     (-4.2, 78.0, "egg"))):
        place(b, key, x, z, CAVE, 0)
    for x in (-15.6, 7.6):                                   # candles
        for k in range(4):
            b.box([x, CAVE + 0.5 + 0.2 * (k % 2), 73.4 + k * 1.0], [0.5, 1.0 + 0.4 * (k % 2), 0.5], CREAM)
            b.box([x, CAVE + 1.15 + 0.4 * (k % 2), 73.4 + k * 1.0], [0.2, 0.44, 0.2], "#ffb03a", material="neon", collide=False)
    # ---- the lake
    lx0, lx1, lz0, lz1 = -42.6, -20.0, 69.0, 92.6
    for a in ((lx0, lx1, lz0, lz0 + 1.4), (lx1 - 1.4, lx1, lz0 + 1.4, lz1)):
        slab(b, a, CAVE + 1.1, 1.1, "#c4eeff")
    slab(b, rect(lx0, lx1 - 1.4, lz0 + 1.4, lz1), CAVE + 0.3, 0.3, "#1a5ab8")
    cube(b, lx0, lx1 - 1.4, CAVE + 0.7, CAVE + 0.8, lz0 + 1.4, lz1, "#3af0e8", material="glass", alpha=0.55, collide=False)
    for x, z, h in ((-36.0, 76.0, 1.3), (-31.0, 81.0, 1.5), (-27.0, 86.4, 1.2)):         # stepping stones
        b.box([x, CAVE + 0.3 + h / 2.0, z], [4.6, h, 4.0], "#dff6ff")
    crystal(b, -39.6, 88.6, CAVE + 0.3, 1.3, "#5affc8")
    crystal(b, -24.6, 74.6, CAVE + 0.3, 0.9, "#5affc8")
    crystal(b, 29.6, 42.4, CAVE, 1.2)
    crystal(b, -39.0, 58.0, CAVE, 1.1)
    crystal(b, 29.0, 92.0, CAVE, 0.9, "#c89aff")
    crystal(b, 98.0, 95.4, CAVE, 1.0, "#c89aff")
    crystal(b, 60.0, 95.6, CAVE, 0.9)
    crystal(b, -78.6, 42.4, CAVE, 0.7)
    # ---- the drill's chamber: a hole that goes on down, the log on its board
    cx, cz = (SHAFT[0] + SHAFT[1]) / 2.0, (SHAFT[2] + SHAFT[3]) / 2.0
    b.cyl([cx, CAVE + 0.3, cz], [7.4, 0.6, 7.4], STEEL_DARK)
    b.cyl([cx, CAVE + 0.66, cz], [5.4, 0.12, 5.4], GLOW, material="neon", collide=False)
    stamp(b, [B(-2.0, 0.0, 0.0, 0.4, 6.0, 0.4, WOOD), B(2.0, 0.0, 0.0, 0.4, 6.0, 0.4, WOOD), B(0.0, 2.4, 0.0, 5.0, 3.4, 0.3, WOOD_LIGHT), B(0.0, 2.6, 0.16, 4.6, 3.0, 0.06, CREAM, dec=sign_decal("DAY 212: HIT SOMETHING SOFT", CREAM, INK, 1.5))],
          -56.4, 48.4, CAVE, 2)
    put(b, [("ice_core", -72.0, 48.8, 0), ("ice_core", -70.0, 49.2, 0), ("core_rack", -66.0, 49.4, 2), ("toolbox", -58.6, 48.4, 0), ("survival_barrel", -61.0, 49.0, 0), ("gas_bottle", -72.2, 46.4, 0), ("lantern", -69.0, 45.6, 0)], CAVE)
    put(b, [("ice_block", 28.4, 84.0, 0), ("ice_block", 30.4, 66.4, 0), ("ice_block", -40.6, 52.8, 0), ("ice_block", 14.0, 90.2, 1), ("snowman", 18.0, 90.0, 2), ("sledge", 24.6, 40.8, 1), ("tin_crate", 20.0, 40.6, 0), ("skis", 27.6, 40.2, 0), ("theodolite", 12.0, 41.2, 0), ("lantern", 16.8, 41.4, 0),
            ("treasure_chest", -36.0, 41.4, 0), ("dino_egg", -32.0, 40.6, 0), ("ammonite", -28.0, 40.6, 0), ("meteorite", -40.4, 41.0, 0), ("husky", -18.6, 41.2, 0), ("husky", 8.0, 41.2, 0), ("snow_globe", -21.4, 41.0, 0), ("ice_core", 31.0, 46.0, 0), ("fish_rack", 30.4, 74.6, 3), ("route_flag", 36.8, 87.6, 0),
            ("lantern", 52.0, 80.0, 0), ("ice_block", 66.0, 84.4, 0), ("lantern", 80.0, 96.4, 0), ("sleeping_bag", 72.0, 95.8, 1), ("tin_crate", 75.0, 96.2, 0), ("ice_block", 88.0, 95.8, 0), ("lantern", -88.0, 42.2, 0), ("fish_bucket", -94.8, 35.6, 0), ("ice_block", -96.4, 36.0, 0), ("egg", -84.0, 35.2, 0),
            ("toboggan", -80.4, 35.4, 1)], CAVE)
    # ---- the board room: seven chairs, one agenda
    bx0, bx1, bz0, bz1 = BOARDROOM
    tiled(b, BOARDROOM, CAVE, "#e8f6ff", "tiles", 6.0)
    for a in ((bx0, bx0 + 0.6, bz0, 53.4), (bx0, bx0 + 0.6, 63.6, bz1), (bx1 - 0.6, bx1, bz0, bz1), (bx0 + 0.6, bx1 - 0.6, bz0, bz0 + 0.6), (bx0 + 0.6, bx1 - 0.6, bz1 - 0.6, bz1)):
        with wrapped(b):
            cube(b, a[0], a[1], CAVE, CAVE_TOP, a[2], a[3], "#dff2ff", decal="xm_iceblocks")
        cube(b, a[0] - 0.1, a[1] + 0.1, CAVE, CAVE + 1.0, a[2] - 0.1, a[3] + 0.1, INK)
    mx, mz = (bx0 + bx1) / 2.0 + 0.6, (bz0 + bz1) / 2.0
    stamp(b, [B(0.0, 1.6, 0.0, 15.0, 0.6, 5.4, "#bfe8ff"), B(0.0, 2.2, 0.0, 14.4, 0.08, 4.8, WHITE), B(-5.0, 0.0, 0.0, 2.0, 1.6, 3.6, "#8ad4fb"), B(5.0, 0.0, 0.0, 2.0, 1.6, 3.6, "#8ad4fb")], mx, mz, CAVE)
    for k in range(3):
        for z, q in ((mz - 4.6, 0), (mz + 4.6, 2)):
            stamp(b, [B(0.0, 0.0, 0.0, 2.4, 1.2, 2.2, INK), B(0.0, 1.2, -0.9, 2.4, 3.2, 0.4, INK), B(0.0, 1.2, 0.1, 2.0, 0.24, 1.8, RED)], mx - 4.6 + k * 4.6, z, CAVE, q)
    stamp(b, [B(0.0, 0.0, 0.0, 3.0, 1.4, 2.6, INK), B(0.0, 1.4, -1.1, 3.2, 4.6, 0.4, INK), B(0.0, 1.4, 0.1, 2.6, 0.24, 2.2, GOLD), B(0.0, 6.0, -1.1, 1.0, 0.8, 0.44, GOLD, m="metal")], mx + 9.4, mz, CAVE, 3)
    picture(b, bx1 - 0.6, CAVE + 7.6, mz, 4.0, 5.0, "pgn_first", "x-", GOLD)
    stamp(b, [B(-1.8, 0.0, 0.0, 0.3, 7.4, 0.3, WOOD), B(1.8, 0.0, 0.0, 0.3, 7.4, 0.3, WOOD), B(0.0, 2.4, 0.1, 4.4, 5.0, 0.2, WHITE), B(0.0, 2.6, 0.22, 4.0, 4.6, 0.04, WHITE, dec="pgn_agenda")], bx0 + 4.4, bz0 + 2.4, CAVE)
    picture(b, mx + 1.0, CAVE + 7.4, bz0 + 0.6, 5.0, 3.6, "pgn_plan", "z+", WOOD_DARK)
    sign(b, mx, CAVE + 7.6, bz1 - 0.6, 8.0, 2.0, "HUMANS: A SURVEY", CREAM, INK, "z-")
    lamp_strip(b, mx - 6.0, mx + 6.0, mz - 0.7, mz + 0.7, CAVE_TOP)
    put(b, [("water_cooler", bx1 - 2.0, bz1 - 2.0, 2), ("globe", bx1 - 2.4, bz0 + 2.4, 0), ("potted_plant", bx0 + 2.4, bz1 - 2.4, 0), ("coffee_pot", mx - 2.0, mz - 0.6, 0, 2.28), ("krill_tins", mx + 3.0, mz, 0, 2.28), ("fish_bucket", bx0 + 2.6, bz0 + 7.4 - 2.4, 1), ("book_stack", mx - 5.4, mz + 0.4, 0, 2.28),
            ("trophy", bx1 - 2.0, bz0 + 6.0, 3), ("plush", bx1 - 2.2, bz1 - 5.6, 3)], CAVE)
    sign(b, 34.0, CAVE + 10.2, 58.5, 6.4, 1.8, "STAFF ONLY (US)", INK, WHITE, "x-")


# ================================================================ out of doors
_LEVELS: List[List[int]] = []


def snow(x: float, z: float) -> float:
    """How high the snow lies at a point."""
    if not _LEVELS:
        _LEVELS.extend(_heights())
    i = min(GX - 1, max(0, int((x + HALF[0]) // CELL)))
    j = min(GZ - 1, max(0, int((z + HALF[1]) // CELL)))
    return _LEVELS[j][i] * PLATE


def level_spot(x: float, z: float, w: float, d: float) -> Tuple[float, float, float]:
    """The nearest place to (x, z) where all of a thing ``w`` by ``d`` stands
    on one plate of snow, and how high that is."""
    for r in range(0, 12):
        for k in range(16 if r else 1):
            a = k * math.tau / 16.0
            px, pz = x + math.cos(a) * r * 0.5, z + math.sin(a) * r * 0.5
            tops = {snow(px + sx * w / 2.0, pz + sz * d / 2.0) for sx in (-1.0, 1.0) for sz in (-1.0, 1.0)}
            if len(tops) == 1:
                return round(px, 2), round(pz, 2), tops.pop()
    return x, z, snow(x, z)


def out(b, things: Sequence[Tuple]) -> None:
    """Things to hide as, stood in the snow: (kind, x, z[, quarter])."""
    for entry in things:
        key, x, z = entry[:3]
        q = entry[3] if len(entry) > 3 else 0
        w, _, d = cat.hull(cat.named(b.id, key), q)
        x, z, y = level_spot(x, z, w + 0.2, d + 0.2)
        place(b, key, x, z, y, q)


def signpost(b, x: float, z: float, y: float, boards: Sequence[Tuple[str, str, str]], h: float = 6.0, pole: str = WHITE) -> None:
    """A post with arrow boards, turned this way and that."""
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], pole)
    for k, (text, ground_, facing) in enumerate(boards):
        flat(b, x, y + h - 0.8 - k * 1.5, z, 4.6, 1.2, ground_, sign_decal(text, ground_, WHITE, 3.8), facing, depth=0.3 + 0.02 * k)


# ---------------------------------------------------------------- the South Pole
def _pole(b: ArenaArea) -> None:
    """The South Pole: the barber's pole and its ball, twelve flags, the three
    places the pole used to be -- and a window in the ice, looking down."""
    px, pz = POLE
    x0, x1, z0, z1 = PANE
    slab(b, PANE, 0.0, 1.4, "#c8f4ff", material="glass", alpha=0.26)
    for a in ((x0 - 1.0, x1 + 1.0, z0 - 1.0, z0), (x0 - 1.0, x1 + 1.0, z1, z1 + 1.0), (x0 - 1.0, x0, z0, z1), (x1, x1 + 1.0, z0, z1)):
        slab(b, a, 0.35, 0.35, STEEL)
        cx, cz = (a[0] + a[1]) / 2.0, (a[2] + a[3]) / 2.0
        wide = a[1] - a[0] > a[3] - a[2]
        b.box([cx, 0.37, cz], [a[1] - a[0] - 2.4, 0.06, 0.3] if wide else [0.3, 0.06, a[3] - a[2] - 1.0], GLOW, material="neon", collide=False)
    # the ceremonial pole, in front of the window
    cx, cz = px, z0 - 6.0
    b.cyl([cx, 0.3, cz], [5.0, 0.6, 5.0], SNOW)
    for k in range(6):
        b.cyl([cx, 0.95 + k * 0.7, cz], [0.9, 0.7, 0.9], (RED, WHITE)[k % 2])
    b.sphere([cx, 5.7, cz], [2.0, 2.0, 2.0], "#e8f0ff", material="metal", decal="")
    # the flags' poles (the flags themselves fly: a rig)
    for x, z in flag_ring():
        b.cyl([x, 0.35, z], [1.6, 0.7, 1.6], SNOW)
        b.cyl([x, 5.2, z], [0.34, 9.8, 0.34], "#e8dcc0")
        b.sphere([x, 10.3, z], [0.7, 0.7, 0.7], GOLD, material="metal", collide=False)
    # where the pole was: it moves ten yards a year, or somebody moves it
    for k, (x, z, year) in enumerate(((10.4, 74.6, "2019"), (12.6, 78.2, "2009"), (9.0, 80.4, "1999"))):
        b.cyl([x, 1.5, z], [0.5, 3.0, 0.5], (RED, WHITE, RED)[k])
        flat(b, x, 3.4, z + 0.3, 3.4, 1.3, WHITE, sign_decal("POLE " + year, WHITE, INK, 2.6), "z+", depth=0.24)
    signpost(b, -20.4, 45.6, 0.0, (("NORTH", RED, "z+"), ("NORTH", BLUE, "x+"), ("NORTH", GREEN, "z+"), ("NORTH", ORANGE, "x+"), ("PENGUINS", INK, "z+")), 9.0)
    flat(b, 6.6, 2.6, 70.8, 5.0, 2.0, INK, sign_decal("IT CAN SEE YOU", INK, GLOW, 2.5), "z+", depth=0.3)
    for x in (4.8, 8.4):
        b.box([x, 0.8, 70.6], [0.3, 1.6, 0.3], DARK)
    # seats of snow round it, where the tours wait
    for a, h in ((rect(-24.6, -21.4, 52.0, 72.0), 1.4), (rect(-14.0, 4.0, 82.6, 85.4), 1.4), (rect(14.6, 17.4, 48.0, 62.0), 1.4)):
        slab(b, a, h, h, "#dfeefc")
        slab(b, (a[0] - 0.15, a[1] + 0.15, a[2] - 0.15, a[3] + 0.15), h + 0.4, 0.4, SNOW)
    out(b, [("snowman", -18.0, 76.0, 1), ("snowman", -20.0, 80.0, 1), ("crossing", 17.0, 43.6, 0), ("theodolite", 9.6, 50.0, 2), ("route_flag", -17.0, 41.4, 0), ("route_flag", 14.4, 41.4, 0), ("sledge", -18.0, 84.0, 1), ("cool_box", -22.8, 49.8, 0),
            ("snow_shovel", 17.6, 66.4, 0), ("ski_doo", 16.6, 69.6, 1), ("ice_block", 5.0, 84.0, 0), ("thermometer", -22.6, 45.0, 1), ("fish_bucket", 13.0, 60.6, 0)])
    put(b, [("plush", -22.8, 57.0, 1), ("snow_globe", -22.8, 66.0, 1), ("plush", 15.8, 52.0, 3), ("egg", -8.0, 84.0, 0)], 1.8)


def flag_ring() -> List[Tuple[float, float]]:
    """Where the pole's twelve flags stand (a gap to the north, for the stair)."""
    px, pz = POLE
    points = []
    for k in range(12):
        a = math.radians(208.0 + k * 304.0 / 11.0)
        points.append((round(px + math.sin(a) * 16.0, 2), round(pz + 1.0 + math.cos(a) * 16.0, 2)))
    return points


# ---------------------------------------------------------------- the creche
def _creche(b: ArenaArea) -> None:
    """The penguins' creche: a paddling pool (heated), the end of the slide,
    the foot of the chairlift, a nursery igloo, the feeding bell -- and the
    way down to where they hold their meetings, through a mouth of snow."""
    px, pz = POOL
    # the pool: a ring in blocks, red and white
    shape, hole = disc(px, pz, 4.0, 7.4, 10.4), disc(px, pz, 3.4, 6.2, 9.0)
    hull(b, shape, 1.3, 0.0, 1.5, RED)
    hull(b, swell(shape, 0.2), 1.7, 1.5, 1.9, WHITE)
    floor(b, swell(shape, -1.3), 0.3, 0.3, "#2a9ae0")
    with ghostly(b):
        floor(b, swell(shape, -1.3), 1.3, 0.1, "#6af0ff", material="glass", alpha=0.6)
    # the bell, on its gantry, with the hours of business
    bx, bz = -90.6, 94.0
    for dx in (-3.6, 3.6):
        b.box([bx + dx, 5.0, bz], [1.0, 10.0, 1.0], RED)
        b.box([bx + dx, 0.4, bz], [2.4, 0.8, 3.2], DARK)
    b.box([bx, 10.4, bz], [9.4, 1.0, 1.4], RED)
    b.box([bx, 11.1, bz], [10.2, 0.4, 2.0], SNOW)
    sign(b, bx, 12.4, bz + 0.2, 9.0, 1.9, "FEEDING TIME: YES", YELLOW, INK, "z+")
    b.box([bx, 12.4, bz], [9.4, 2.3, 0.4], INK)
    # the nursery: an igloo with a lamp in it
    ix, iz = -119.0, 91.6
    way = {"x+": [(iz - 3.0, iz + 3.0, -1.0, 9.0)]}
    with wrapped(b):
        hull(b, disc(ix, iz, 3.6, 6.0, 8.0), 1.4, 0.0, 5.0, SNOW, way, decal="xm_iceblocks")
        hull(b, disc(ix, iz, 3.1, 5.3, 7.0), 1.6, 5.0, 8.6, "#eaf4ff", way, decal="xm_iceblocks")
        for a, c, d, y0, y1, colour in ((2.6, 4.4, 5.8, 8.6, 10.2, SNOW), (1.4, 2.6, 3.6, 10.2, 11.4, "#eaf4ff")):
            for z0, z1, x0, x1 in disc(ix, iz, a, c, d):
                cube(b, x0, x1, y0, y1, z0, z1, colour, decal="xm_iceblocks")
    cube(b, ix + 7.9, ix + 11.4, 0.0, 8.4, iz - 4.2, iz - 3.0, SNOW)
    cube(b, ix + 7.9, ix + 11.4, 0.0, 8.4, iz + 3.0, iz + 4.2, SNOW)
    cube(b, ix + 7.9, ix + 11.4, 8.4, 9.6, iz - 4.2, iz + 4.2, "#eaf4ff")
    b.box([ix, 8.1, iz], [0.2, 1.1, 0.2], DARK, collide=False)
    b.box([ix, 7.2, iz], [1.6, 0.8, 1.6], "#ff7a3a", material="neon", collide=False)
    # the foot of the chairlift: a wheel on a post, a ticket office for one
    wx, wz = CAMP_X, 52.0
    b.box([wx, 0.5, wz + 1.0], [9.0, 1.0, 7.0], STEEL_DARK)
    b.box([wx, 5.4, wz + 2.6], [1.8, 10.0, 1.8], TEAL)
    b.box([wx, 10.6, wz + 1.6], [3.0, 0.9, 4.4], TEAL)
    sign(b, wx, 7.4, wz + 1.7, 5.0, 1.6, "UP: FREE", TEAL, WHITE, "z-")
    for z in (12.0, -26.0):                                  # two pylons on the way up
        y = 10.0 + (wz - z) / 136.0 * 22.0
        g = snow(wx, z)
        b.box([wx, (g + y + 1.4) / 2.0, z], [1.5, y + 1.4 - g, 1.5], TEAL)
        b.box([wx, y + 1.2, z], [7.0, 0.8, 1.0], TEAL)
        b.box([wx, g + 0.5, z], [3.4, 1.0, 3.4], YELLOW)
        for dx in (-2.6, 2.6):
            b.box([wx + dx, y + 0.5, z], [0.6, 0.8, 2.0], DARK)
    b.box([wx, CRAG + 4.9, -88.0], [1.8, 9.8, 1.8], TEAL)
    b.box([wx, CRAG + 9.6, -86.6], [3.0, 0.9, 4.4], TEAL)
    # the mouth of the burrow: a penguin of snow, mid-honk
    mx = (BURROW[0] + BURROW[1]) / 2.0
    for sx in (-1.0, 1.0):
        cube(b, mx + sx * 5.6 - 1.5, mx + sx * 5.6 + 1.5, 0.0, 9.0, 82.0, 87.0, "#33406a")
        cube(b, mx + sx * 3.4 - 1.5, mx + sx * 3.4 + 1.5, 10.6, 13.0, 86.9, 87.4, WHITE)
        cube(b, mx + sx * 3.0 - 0.6, mx + sx * 3.0 + 0.6, 11.0, 12.4, 87.4, 87.7, "#14161e")
        cube(b, mx + sx * 7.8 - 0.8, mx + sx * 7.8 + 0.8, 0.0, 6.4, 83.0, 86.0, "#33406a")
    cube(b, mx - 7.1, mx + 7.1, 9.0, 14.4, 82.0, 86.9, "#33406a")
    cube(b, mx - 6.5, mx + 6.5, 14.4, 15.4, 82.4, 86.4, SNOW)
    cube(b, mx - 3.4, mx + 3.4, 8.6, 10.2, 86.9, 90.4, BEAK)
    cube(b, mx - 3.0, mx + 3.0, 0.0, 0.2, 86.0, 90.0, BEAK, collide=False)
    # kerbs round the open part of the way down
    x0, x1, z0, z1 = BURROW
    cube(b, x0 - 1.4, x0, 0.0, 2.6, z0 - 1.4, 82.0, SNOW)
    cube(b, x1, x1 + 1.4, 0.0, 2.6, z0 - 1.4, 82.0, SNOW)
    cube(b, x0, x1, 0.0, 2.6, z0 - 1.4, z0, SNOW)
    for z in (59.0, 66.0, 73.0, 80.0):
        for x in (x0 - 0.7, x1 + 0.7):
            b.box([x, 3.0, z], [0.8, 0.8, 0.8], WARM, material="neon")
    # a fence of skis along the south, a gate in it
    for k, x in enumerate(range(-126, -98, 4)):
        c = (RED, YELLOW, BLUE, LIME, ORANGE, PINK, TEAL)[k % 7]
        y = snow(float(x), 98.4)
        for dx in (-0.5, 0.5):
            b.box([x + dx, y + 2.6, 98.4], [0.5, 5.2, 0.2], c)
    signpost(b, -92.0, 45.4, 0.0, (("CRECHE", PINK, "z+"), ("MIND FEET", INK, "x+")), 6.0)
    out(b, [("fish_bucket", -94.6, 92.6, 0), ("fish_bucket", -87.6, 91.4, 0), ("fish_bucket", -99.6, 61.4, 0), ("duck_ring", -98.0, 90.6, 0), ("duck_ring", -112.6, 85.0, 0), ("beach_ball", -106.6, 87.6, 0), ("egg", -117.4, 88.6, 0), ("egg", -121.0, 90.2, 0),
            ("egg", -120.4, 93.6, 0), ("plush", -116.6, 94.2, 1), ("plush", -122.0, 78.4, 1), ("plush", -99.6, 48.4, 0), ("toboggan", -121.4, 64.0, 0), ("toboggan", -124.4, 66.4, 0), ("toboggan", -101.0, 86.6, 1), ("rubber_duck", -125.4, 84.4, 1),
            ("snowman", -126.0, 74.4, 1), ("crossing", -89.0, 60.0, 3), ("crossing", -101.0, 95.6, 0), ("fish_rack", -88.4, 78.0, 3), ("heater", -122.6, 86.2, 0), ("toy_block", -114.8, 87.0, 0), ("toy_block_b", -113.0, 88.4, 0), ("krill_tins", -96.4, 96.0, 0)])
    # the valley between the crag and the pods: the snowmen's parade
    for i in range(4):
        for j in range(3):
            out(b, [("snowman", -120.0 + i * 5.0, -44.0 + j * 7.0, 0)])
    gx, gz, gy = level_spot(-112.4, -18.0, 5.0, 4.0)
    b.box([gx, gy + 0.9, gz], [5.0, 1.8, 4.0], "#a8e4ff")
    place(b, "snowman", gx, gz, gy + 1.8, 2)
    for dx, dz in ((-0.4, -0.99), (0.1, -0.99), (0.5, -0.99)):
        b.box([gx + dx, gy + 4.6, gz + dz], [0.3, 0.4, 0.1], GOLD, material="metal")
    out(b, [("route_flag", -125.0, -30.0, 0), ("route_flag", -99.0, -48.0, 0), ("route_flag", -99.0, -20.0, 0), ("route_flag", -100.0, 14.0, 0), ("route_flag", -94.0, 30.0, 0), ("snow_shovel", -116.0, -12.0, 0), ("sledge", -118.0, 4.0, 1), ("ice_block", -122.0, 10.0, 0), ("ice_block", -119.0, 13.0, 0),
            ("husky", -126.0, -56.0, 1), ("cool_box", -100.0, 26.0, 0), ("skis", -92.4, 14.0, 0), ("ski_doo", -118.0, 24.0, 0), ("ski_doo", -114.0, 26.0, 0), ("survival_barrel", -94.0, -40.0, 0), ("survival_barrel", -96.6, -41.0, 0)])


# ---------------------------------------------------------------- the plane
def _plane(b: ArenaArea) -> None:
    """Air Penguin 1, late: in two halves in the furrow it ploughed, its nose
    out over the crevasse; dry, warm, and somebody has moved in."""
    cx = PLANE_X
    w, deck_, lid = 6.4, 2.6, 12.0                           # half its width; its floor; its roof
    shell_, belly = "#ff9a2e", "#f4f6fa"
    halves = ((24.0, 52.0), (60.0, 100.0))
    door = (70.0, 77.0)
    for z0, z1 in halves:
        cube(b, cx - w + 1.4, cx + w - 1.4, 1.2, 1.8, z0, z1, belly)
        cube(b, cx - w + 0.6, cx + w - 0.6, 1.8, deck_, z0, z1, STEEL_DARK)
        tiled(b, rect(cx - w + 0.6, cx + w - 0.6, z0, z1), deck_, "#9aa6ba", "pgn_plate", 5.6)
        for sx in (-1.0, 1.0):
            lo, hi = (cx - w, cx - w + 0.6) if sx < 0 else (cx + w - 0.6, cx + w)
            holes = [(z0 + 3.0 + k * 5.4, z0 + 5.4 + k * 5.4, 6.0, 8.4) for k in range(int((z1 - z0 - 4.0) // 5.4))]
            holes = [h for h in holes if not (sx < 0 and h[1] > door[0] - 0.8 and h[0] < door[1] + 0.8) and h[1] < 94.0]
            openings(b, "z", (lo + hi) / 2.0, 0.6, z0, z1, 1.8, 5.2, belly, [(door[0], door[1], deck_, 11.0)] if sx < 0 and z0 > 50 else [])
            openings(b, "z", (lo + hi) / 2.0, 0.6, z0, z1, 5.2, 10.2, shell_, holes + ([(door[0], door[1], deck_, 11.0)] if sx < 0 and z0 > 50 else []))
            for a, c, ya, yb in holes:
                b.box([(lo + hi) / 2.0, (ya + yb) / 2.0, (a + c) / 2.0], [0.2, yb - ya, c - a], GLASS, material="glass", alpha=0.36)
            cube(b, min(cx + sx * (w + 0.12), cx + sx * w), max(cx + sx * (w + 0.12), cx + sx * w), 5.0, 5.5, z0 + 0.2, door[0] if sx < 0 and z0 > 50 else z1 - 0.2, INK)
            # shoulders, then the roof
            cube(b, min(cx + sx * (w - 0.6), cx + sx * (w - 1.8)), max(cx + sx * (w - 0.6), cx + sx * (w - 1.8)), 10.2, 11.4, z0, z1, shell_)
        cube(b, cx - w + 1.8, cx + w - 1.8, 11.4, lid, z0, z1, belly)
        for k in range(int((z1 - z0) // 6.0)):               # its ribs, inside
            z = z0 + 3.0 + k * 6.0
            for sx in (-1.0, 1.0):
                if sx < 0 and z0 > 50 and door[0] - 0.6 < z < door[1] + 0.6:
                    continue
                cube(b, min(cx + sx * (w - 0.6), cx + sx * (w - 0.95)), max(cx + sx * (w - 0.6), cx + sx * (w - 0.95)), deck_, 10.2, z - 0.25, z + 0.25, STEEL)
    # where it broke: torn skin, snow blown in, a step up either side
    for z, dz in ((52.0, 1.0), (60.0, -1.0)):
        for k, (dx, h) in enumerate(((-5.6, 7.2), (-3.4, 4.0), (3.8, 5.0), (5.8, 8.2))):
            cube(b, cx + dx - 0.5, cx + dx + 0.5, 1.8 if abs(dx) > 5 else 11.4, (1.8 + h) if abs(dx) > 5 else 12.4, min(z, z + dz * (0.8 + k % 2)), max(z, z + dz * (0.8 + k % 2)), shell_)
        slab(b, rect(cx - 5.6, cx + 5.6, min(z, z + dz * 2.4), max(z, z + dz * 2.4)), 1.4, 1.4, SNOW)
    # the tail: its ramp down, its fin, its planes
    flight(b, "z", 16.0, 24.0, cx - 4.6, cx + 4.6, 0.0, deck_, STEEL, fill=0.0, rise=0.9)
    for sx in (-1.0, 1.0):
        cube(b, min(cx + sx * 4.6, cx + sx * 6.4), max(cx + sx * 4.6, cx + sx * 6.4), 1.8, 10.2, 23.4, 24.0, shell_)
    cube(b, cx - 0.7, cx + 0.7, lid, lid + 13.0, 25.0, 34.0, shell_)
    cube(b, cx - 0.7, cx + 0.7, lid, lid + 6.0, 34.0, 40.0, shell_)
    cube(b, cx - 0.76, cx + 0.76, lid + 9.0, lid + 11.0, 24.9, 34.1, INK)
    for sx, facing in ((-1.0, "x-"), (1.0, "x+")):
        flat(b, cx + sx * 0.7, lid + 5.6, 29.4, 6.4, 5.6, WHITE, "pgn_airline", facing, depth=0.08, collide=False)
        cube(b, min(cx + sx * 0.7, cx + sx * 11.0), max(cx + sx * 0.7, cx + sx * 11.0), lid + 0.2, lid + 1.0, 26.0, 33.0, belly)
        cube(b, min(cx + sx * 9.4, cx + sx * 11.06), max(cx + sx * 9.4, cx + sx * 11.06), lid + 0.14, lid + 1.06, 25.9, 33.1, RED)
    for sx, facing in ((-1.0, "x-"), (1.0, "x+")):
        letters(b, cx + sx * w, 8.9, 41.0 if sx < 0 else 40.0, "PENGUIN", 1.9, shell_, WHITE, facing, depth=0.1)
        letters(b, cx + sx * w, 8.9, 89.0 if sx < 0 else 74.0, "AIR", 2.2, shell_, WHITE, facing, depth=0.1)
    # the nose, out over the drop and onto the far side
    cube(b, cx - w + 0.6, cx + w - 0.6, 1.9, 5.6, 99.4, 103.0, belly)
    cube(b, cx - w + 1.2, cx + w - 1.2, 5.6, 8.4, 99.4, 100.0, "#9adcff", material="glass", alpha=0.42)
    cube(b, cx - w + 1.2, cx + w - 1.2, 8.4, 11.4, 99.4, 100.0, shell_)
    for sx in (-1.0, 1.0):
        cube(b, min(cx + sx * (w - 0.6), cx + sx * (w - 1.2)), max(cx + sx * (w - 0.6), cx + sx * (w - 1.2)), 5.6, 10.2, 99.4, 100.0, shell_)
    cube(b, cx - w + 1.2, cx + w - 1.2, 2.2, 4.8, 103.0, 104.4, INK)
    cube(b, cx - 0.9, cx + 0.9, 2.9, 4.4, 104.4, 104.8, RED)
    stamp(b, [B(0.0, 0.0, 0.0, 9.0, 2.6, 1.4, DARK), B(0.0, 2.6, -0.1, 9.0, 0.9, 1.0, "#3a4264"), B(-2.4, 2.7, -0.62, 2.2, 0.6, 0.06, GLOW, m="neon", ghost=True), B(2.4, 2.7, -0.62, 2.2, 0.6, 0.06, LIME, m="neon", ghost=True),
              B(0.0, 2.7, -0.62, 1.4, 0.6, 0.06, RED, m="neon", ghost=True)], cx, 98.6, deck_)
    for dx in (-2.6, 2.6):
        stamp(b, [B(0.0, 0.0, 0.0, 2.2, 1.5, 2.0, DARK), B(0.0, 1.5, -0.9, 2.2, 3.0, 0.4, "#c8302a"), B(0.0, 1.5, 0.1, 1.9, 0.3, 1.7, "#c8302a")], cx + dx, 95.0, deck_)
    # the wing one walks up: its tip in the west bank, its engine still turning
    slab(b, rect(94.0, cx - w, 68.0, 79.0), 8.4, 1.2, belly)
    slab(b, rect(93.94, 97.0, 67.9, 79.1), 8.44, 1.28, RED)
    cube(b, 97.0, cx - w, 8.4, 8.5, 73.0, 73.6, INK, collide=False)
    b.box([105.0, 7.0, 71.0], [3.4, 3.4, 9.0], shell_)
    b.box([105.0, 7.0, 66.2], [2.4, 2.4, 0.8], INK)
    b.box([105.0, 5.9, 66.9], [3.44, 0.6, 1.0], DARK)
    # the other wing, where it fell
    slab(b, rect(132.0, 149.6, 40.0, 50.0), 7.4, 1.0, belly)
    slab(b, rect(145.6, 149.66, 39.9, 50.1), 7.46, 1.12, RED)
    b.box([137.0, 6.4, 40.4], [3.4, 3.2, 6.0], shell_)
    # ---- whoever lives here has taste
    stamp(b, fx.rug(8.0, 12.0, RED, "", GOLD), cx, 84.0, deck_)
    stamp(b, fx.sofa(TEAL, 8.0, 3.2), cx + w - 2.3, 84.0, deck_, 3)
    stamp(b, [B(0.0, 0.0, 0.0, 8.0, 3.2, 1.8, WOOD_LIGHT, dec="ea24_barnboards"), B(0.0, 3.2, 0.0, 8.4, 0.3, 2.2, WOOD_DARK)], cx + w - 1.7, 66.0, deck_, 3)
    for z in (30.0, 36.0, 42.0, 48.0, 64.0, 80.0, 86.0, 92.0):                         # fairy lights
        b.box([cx, 11.2, z], [8.6, 0.12, 0.12], DARK, collide=False)
        for k in range(5):
            b.box([cx - 3.6 + k * 1.8, 11.0, z], [0.34, 0.4, 0.34], (RED, YELLOW, LIME, GLOW, PINK)[(k + int(z)) % 5], material="neon", collide=False)
    put(b, [("side_table", cx - 3.8, 81.0, 0), ("lava_lamp", cx - 3.8, 81.0, 0, 2.6), ("gramophone", cx - 4.2, 88.2, 1), ("armchair", cx - 4.0, 84.6, 1), ("krill_tins", cx + w - 1.7, 64.2, 3, 3.5), ("cocktail_shaker", cx + w - 1.7, 67.6, 3, 3.5), ("bar_stool", cx + 1.6, 65.0, 0), ("bar_stool", cx + 1.6, 68.0, 0),
            ("suitcase", cx - 4.6, 62.6, 1), ("suitcase", cx + 4.4, 71.6, 3), ("parka_stand", cx + 4.4, 90.6, 3), ("plush", cx + 0.2, 90.4, 0), ("sleeping_bag", cx - 4.2, 91.6, 1), ("potted_plant", cx + 4.6, 77.6, 0), ("fish_bucket", cx + 4.4, 62.0, 0),
            ("box_pallet", cx - 3.6, 27.6, 0), ("box_pallet", cx - 3.6, 31.2, 0), ("box_pallet", cx + 3.6, 28.0, 1), ("tin_crate", cx + 4.2, 32.0, 1), ("tin_crate", cx + 4.2, 34.6, 1), ("survival_barrel", cx - 4.4, 35.4, 0), ("survival_barrel", cx - 4.4, 38.0, 0), ("sledge", cx + 4.2, 39.6, 0), ("ski_doo", cx - 3.8, 43.0, 0),
            ("pizza_tower", cx + 4.0, 44.4, 0), ("cool_box", cx + 4.2, 48.4, 3), ("jerrycan", cx - 4.8, 47.4, 1), ("jerrycan", cx - 4.8, 49.2, 1), ("fire_extinguisher", cx - 5.0, 93.4, 1)], deck_)
    out(b, [("survival_barrel", 110.6, 36.0, 0), ("survival_barrel", 133.6, 60.0, 0), ("spare_tyre", 132.0, 32.0, 0), ("suitcase", 112.4, 48.0, 0), ("suitcase", 130.4, 54.6, 1), ("ice_block", 140.0, 74.0, 0), ("snowman", 146.0, 66.0, 3), ("route_flag", 108.0, 82.6, 0), ("route_flag", 142.0, 82.0, 0), ("crossing", 96.0, 88.0, 0),
            ("snow_shovel", 111.0, 60.0, 0), ("weather_balloon", 140.0, 30.0, 0), ("theodolite", 104.0, 46.0, 0), ("sledge", 104.4, 56.4, 0), ("ice_block", 101.0, 84.0, 0), ("ice_block", 98.4, 102.0, 1)])


# ---------------------------------------------------------------- the ridge: the henge, the turbines
TURBINES = [(80.0, -125.0, 30.0, RED), (106.0, -127.0, 34.0, YELLOW), (138.0, -125.0, 31.0, TEAL)]


def _ridge(b: ArenaArea) -> None:
    """Penguhenge -- nobody has seen them build it, everybody has seen them
    stand in it at midnight -- and the three turbines on the ridge behind."""
    hx, hz = HENGE
    y = 6.0
    for k, (dx, dz, along) in enumerate(((0.0, -13.0, "x"), (0.0, 13.0, "x"), (-13.0, 0.0, "z"), (13.0, 0.0, "z"))):
        for s in (-1.0, 1.0):
            px, pz = (hx + dx + s * 3.6, hz + dz) if along == "x" else (hx + dx, hz + dz + s * 3.6)
            b.box([px, y + 4.2, pz], [2.6, 8.4, 2.6], ("#8ad0f4", "#a8e0fa")[(k + int(s > 0)) % 2])
            b.box([px, y + 0.4, pz], [3.4, 0.8, 3.4], SNOW)
        size = [11.6, 1.9, 3.0] if along == "x" else [3.0, 1.9, 11.6]
        b.box([hx + dx, y + 9.35, hz + dz], size, "#79c4f0")
        b.box([hx + dx, y + 10.5, hz + dz], [size[0] - 0.4, 0.5, size[2] - 0.4], SNOW)
    for dx, dz, h in ((-9.4, -9.4, 6.6), (9.4, -9.4, 7.4), (-9.4, 9.4, 5.6), (9.4, 9.4, 6.9)):
        b.box([hx + dx, y + h / 2.0, hz + dz], [2.6, h, 2.6], "#96d6f6")
        b.box([hx + dx, y + h + 0.3, hz + dz], [2.9, 0.6, 2.9], SNOW)
    b.box([hx, y + 0.5, hz], [7.0, 1.0, 5.0], "#79c4f0")
    b.box([hx, y + 1.5, hz], [5.0, 1.0, 3.0], "#a8e0fa")
    place(b, "fish_bucket", hx, hz, y + 2.0, 0)
    for dx in (-2.0, 2.0):
        place(b, "lantern", hx + dx, hz, y + 2.0, 0)
    flat(b, hx - 15.6, y + 2.6, hz + 13.6, 4.6, 1.8, WOOD_LIGHT, sign_decal("PENGUHENGE c. LAST YEAR", WOOD_LIGHT, INK, 2.5), "z+", depth=0.3)
    b.box([hx - 15.6, y + 0.9, hz + 13.4], [0.4, 1.8, 0.3], WOOD_DARK)
    out(b, [("ice_block", hx - 5.4, hz - 6.0, 0), ("ice_block", hx + 5.6, hz + 6.0, 0), ("ice_block", hx + 6.2, hz - 5.0, 1), ("snowman", hx - 5.8, hz + 5.2, 1), ("snowman", hx + 3.4, hz - 8.6, 0), ("egg", hx - 3.4, hz + 8.2, 0), ("egg", hx + 8.2, hz - 1.4, 0), ("lantern", hx - 8.0, hz - 1.0, 0),
            ("route_flag", 104.0, -84.0, 0), ("route_flag", 103.4, -108.0, 0), ("anemometer", 118.0, -122.0, 0), ("anemometer", 92.0, -124.0, 0), ("dish", 64.0, -124.0, 0), ("weather_balloon", 124.0, -124.0, 0), ("thermometer", 52.0, -122.4, 0), ("snow_shovel", 12.0, -122.0, 0), ("sledge", -20.0, -124.0, 1),
            ("skis", -14.0, -121.6, 0), ("skis", -10.6, -121.6, 0), ("snowman", 26.0, -123.0, 0), ("ice_block", 38.0, -124.0, 0), ("ice_block", -34.0, -123.0, 0), ("husky", -44.0, -124.0, 1), ("survival_barrel", 145.0, -112.0, 0), ("theodolite", 143.4, -84.0, 0), ("cool_box", 109.0, -76.0, 0)])
    for x, z, h, c in TURBINES:
        g = snow(x, z)
        b.box([x, g + 0.7, z], [6.0, 1.4, 6.0], STEEL_DARK)
        b.cyl([x, g + 1.4 + h / 2.0, z], [2.0, h, 2.0], WHITE)
        for k in range(2):
            b.cyl([x, g + 6.0 + k * 3.0, z], [2.1, 1.2, 2.1], c)


# ---------------------------------------------------------------- the warm pools
HOT = [(rect(131.0, 147.0, -60.0, -46.0), 6.6), (rect(127.0, 143.0, -44.0, -32.0), 5.1), (rect(126.0, 144.0, -30.0, -19.0), 3.0), (rect(126.0, 142.0, -5.0, 7.0), 2.2)]


def _pools(b: ArenaArea) -> None:
    """What the greenhouse runs off in: four warm pools down the east slope,
    turquoise, steaming, and never without somebody's feet in them."""
    for k, (area, top) in enumerate(HOT):
        x0, x1, z0, z1 = area
        c = ("#fff0dc", "#ffe6c8", "#fff0dc", "#ffe6c8")[k]
        for a in ((x0, x1, z0, z0 + 1.6), (x0, x1, z1 - 1.6, z1), (x0, x0 + 1.6, z0 + 1.6, z1 - 1.6), (x1 - 1.6, x1, z0 + 1.6, z1 - 1.6)):
            slab(b, a, top, top, c)
        slab(b, (x0 + 1.6, x1 - 1.6, z0 + 1.6, z1 - 1.6), top - 1.56, top - 1.56, "#28b8c8")
        cube(b, x0 + 1.6, x1 - 1.6, top - 0.62, top - 0.5, z0 + 1.6, z1 - 1.6, "#4af0e8", material="glass", alpha=0.72, collide=False)
        # a skirt of steps on the low side, so one can get in and out
        if k < 3:
            nxt = HOT[k + 1][1]
            cube(b, (x0 + x1) / 2.0 - 2.4, (x0 + x1) / 2.0 + 2.4, top - 0.44, top - 0.3, z1 - 1.7, z1 + 0.06, "#7af4f0", collide=False)
            cube(b, (x0 + x1) / 2.0 - 2.2, (x0 + x1) / 2.0 + 2.2, nxt - 0.4, top - 0.3, z1 + 0.0, z1 + 0.12, "#9af8f4", material="glass", alpha=0.7, collide=False)
    signpost(b, 125.0, -12.0, snow(125.0, -12.0), (("WARM", ORANGE, "x-"), ("WARMER", RED, "x-")), 5.4)
    out(b, [("duck_ring", 124.6, -38.0, 0), ("rubber_duck", 146.0, -26.0, 0), ("cool_box", 124.0, -2.0, 1), ("plush", 145.6, 3.0, 3), ("snowman", 146.0, 10.0, 3), ("heater", 124.8, -26.0, 1), ("route_flag", 128.6, 13.0, 0), ("crossing", 118.0, 14.6, 0), ("ice_block", 106.0, 14.0, 0), ("ice_block", 109.0, 15.0, 0), ("fish_bucket", 124.6, 9.6, 0)])


# ---------------------------------------------------------------- between and under the pods
def _yards(b: ArenaArea) -> None:
    """The soup tanks, the snow castle, the curling rink under the mess hall,
    and what is kept in the dry under everything else."""
    # ---- the tank farm: three winters of soup, a walk round the lids
    tanks = [(20.0, -72.0, "#ff6a4a"), (40.0, -72.0, "#5ac83a"), (30.0, -54.0, "#ffb02a")]
    for k, (x, z, c) in enumerate(tanks):
        b.cyl([x, 0.4, z], [15.0, 0.8, 15.0], DARK)
        with wrapped(b):
            b.cyl([x, 5.2, z], [13.0, 8.8, 13.0], WHITE, decal="pgn_soup%d" % k)
        b.cyl([x, 9.9, z], [13.6, 0.7, 13.6], c, material="metal")
        b.cyl([x, 10.5, z], [3.0, 0.6, 3.0], DARK, material="metal")
        b.cyl([x + 4.0, 11.0, z - 2.0], [0.9, 1.8, 0.9], STEEL, material="metal")
    for a in (rect(26.0, 34.0, -75.0, -68.0), rect(26.0, 34.0, -68.0, -60.0), rect(8.0, 14.6, -76.0, -68.0)):
        slab(b, a, 10.2, 0.6, STEEL)
        tiled(b, a, 10.2, STEEL, "pgn_plate", 4.0)
    steps_up(b, "z", -50.3, -68.0, 8.0, 14.0, 0.0, 10.2, STEEL, thick=1.4, edge=YELLOW, rail_colour=YELLOW)
    fence(b, "z", 8.3, -76.0, -68.0, 10.2, YELLOW, WHITE)
    fence(b, "x", -75.7, 8.6, 14.6, 10.2, YELLOW, WHITE)
    for a in ((26.3, -67.6, -60.4), (33.7, -67.6, -60.4)):
        fence(b, "z", a[0], a[1], a[2], 10.2, YELLOW, WHITE)
    fence(b, "x", -74.7, 26.6, 33.4, 10.2, YELLOW, WHITE)
    for x0, x1, z in ((46.0, 56.0, -72.0), (36.0, 56.0, -54.0)):                       # pipes away to the galley
        cube(b, x0, x1, 2.0, 3.0, z - 0.5, z + 0.5, ORANGE)
    cube(b, 55.0, 56.0, 2.0, 3.0, -71.5, -54.5, ORANGE)
    cube(b, 55.0, 56.0, 0.0, 2.0, -63.5, -62.5, STEEL_DARK)
    out(b, [("survival_barrel", 48.0, -60.0, 0), ("survival_barrel", 50.6, -61.0, 0), ("survival_barrel", 49.4, -58.4, 0), ("jerrycan", 46.0, -57.6, 0), ("jerrycan", 44.4, -58.6, 1), ("gas_bottle", 50.4, -77.0, 0), ("gas_bottle", 52.0, -77.6, 0), ("krill_tins", 17.6, -58.0, 0), ("tin_crate", 18.4, -60.6, 0),
            ("tin_crate", 20.8, -61.0, 0), ("box_pallet", 53.0, -46.0, 0), ("box_pallet", 53.0, -42.4, 0), ("ski_doo", 40.0, -40.0, 1), ("snow_shovel", 11.0, -44.0, 0), ("snowman", 46.0, -36.0, 3), ("fish_bucket", 16.0, -46.0, 0), ("crossing", 12.0, -34.0, 0), ("ice_block", 24.0, -38.6, 0)])
    put(b, [("cool_box", 30.0, -74.0, 0), ("fuel_can", 11.0, -74.6, 0), ("toolbox", 32.6, -62.0, 1)], 10.2)
    # ---- the snow castle
    y = 3.6
    for x in (-53.0, -35.0):
        for z in (-73.0, -59.0):
            cube(b, x - 2.6, x + 2.6, 0.0, y + 7.0, z - 2.6, z + 2.6, "#dcecfd")
            cube(b, x - 3.0, x + 3.0, y + 7.0, y + 7.8, z - 3.0, z + 3.0, SNOW)
            for dx in (-2.4, 0.0, 2.4):
                for dz in (-2.4, 2.4):
                    b.box([x + dx, y + 8.4, z + dz], [1.2, 1.2, 1.2], SNOW)
    for a in ((-50.4, -37.6, -74.4, -72.6), (-54.4, -52.6, -70.4, -61.6), (-35.4, -33.6, -70.4, -61.6), (-50.4, -47.6, -59.4, -57.6), (-40.4, -37.6, -59.4, -57.6)):
        cube(b, a[0], a[1], 0.0, y + 3.8, a[2], a[3], "#eaf3ff")
        long_x = a[1] - a[0] > a[3] - a[2]
        n = int(((a[1] - a[0]) if long_x else (a[3] - a[2])) // 2.2)
        for k in range(n):
            u = (a[0] if long_x else a[2]) + (k + 0.5) * ((a[1] - a[0]) if long_x else (a[3] - a[2])) / n
            b.box([u, y + 4.3, (a[2] + a[3]) / 2.0] if long_x else [(a[0] + a[1]) / 2.0, y + 4.3, u], [1.1, 1.0, 1.7] if long_x else [1.7, 1.0, 1.1], SNOW)
    sign(b, -44.0, y + 6.2, -57.5, 5.6, 1.7, "NO SCIENTISTS", INK, WHITE, "z+")
    cube(b, -47.8, -40.2, y + 5.0, y + 7.2, -59.0, -57.5, "#dcecfd")
    for k in range(3):                                       # ammunition
        for i in range(4 - k):
            b.sphere([-49.6 + i * 1.3 + k * 0.65, y + 0.65 + k * 1.1, -70.6], [1.3, 1.3, 1.3], SNOW)
    out(b, [("ice_block", -39.0, -70.0, 0), ("ice_block", -49.6, -62.6, 0), ("plush", -44.0, -69.6, 0), ("fish_bucket", -39.4, -62.4, 0), ("toboggan", -45.0, -64.0, 1), ("snow_shovel", -41.0, -54.6, 0), ("snowman", -51.4, -52.4, 0), ("snowman", -31.0, -52.0, 0), ("egg", -47.8, -68.0, 0), ("snowman", -23.0, -60.0, 3), ("snowman", -23.0, -65.0, 3),
            ("ice_block", -16.0, -54.0, 0), ("sledge", -17.0, -62.0, 0), ("fish_bucket", -12.0, -50.0, 0)])
    # ---- the curling rink, in the dry under the mess hall
    sheet = rect(-19.0, 19.0, -20.4, -8.6)
    slab(b, sheet, 0.12, 0.12, "#f4fbff")
    for x in (-13.0, 13.0):
        cube(b, x - 5.4, x + 5.4, 0.12, 0.16, -19.9, -9.1, WHITE, decal="pgn_house", collide=False)
        b.parts[-1]["dw"] = 1
    for x in (-6.4, 6.4):
        cube(b, x - 0.2, x + 0.2, 0.12, 0.16, -20.2, -8.8, RED, collide=False)
    for z in (-20.8, -8.2):
        cube(b, -19.4, 19.4, 0.0, 0.9, z - 0.35, z + 0.35, BLUE)
    for x, z, q in ((-14.4, -13.4, 0), (-11.8, -16.6, 0), (-13.6, -11.6, 0), (12.0, -13.0, 0), (15.4, -16.2, 0), (8.8, -17.6, 0), (22.6, -12.0, 0), (22.6, -14.6, 0)):
        place(b, "curling_stone", x, z, 0.12 if abs(x) < 19 else 0.0, q)
    for x in (-15.0, -5.0, 5.0, 15.0):                       # strings of lamps under the belly
        cube(b, x - 0.1, x + 0.1, 8.2, 9.0, -14.6, -14.4, DARK, collide=False)
        b.box([x, 7.9, -14.5], [1.4, 0.7, 1.4], WARM, material="neon", collide=False)
        lamp_strip(b, x - 2.0, x + 2.0, -36.0, -34.8, 9.0)
    stamp(b, [B(-3.4, 0.0, 0.0, 0.4, 6.4, 0.4, WOOD_DARK), B(3.4, 0.0, 0.0, 0.4, 6.4, 0.4, WOOD_DARK), B(0.0, 3.0, 0.0, 7.4, 3.4, 0.3, INK), B(0.0, 3.2, 0.16, 7.0, 3.0, 0.06, INK, dec=sign_decal("PENGUINS 8 HUMANS 0", INK, "#ffe06a", 2.3))], 0.0, -23.4, 0.0)
    for x in (-10.0, 10.0):
        stamp(b, fx.bench(7.0, wood=RED, iron=DARK), x, -24.6, 0.0)
    put(b, [("snow_shovel", -20.8, -22.6, 0), ("snow_shovel", 20.8, -22.6, 0), ("box_pallet", -14.0, -40.6, 0), ("box_pallet", -10.4, -40.6, 0), ("box_pallet", -12.0, -36.6, 1), ("tin_crate", 8.0, -40.0, 0), ("tin_crate", 10.8, -40.2, 0), ("tin_crate", 9.4, -37.4, 1), ("survival_barrel", 14.0, -39.0, 0),
            ("survival_barrel", 16.6, -40.4, 0), ("sledge", 0.0, -38.0, 0), ("sledge", 4.0, -34.4, 1), ("jerrycan", -4.6, -41.0, 0), ("jerrycan", -6.4, -41.4, 0), ("fish_bucket", 16.0, -31.0, 0), ("cool_box", -18.0, -31.6, 1), ("curling_stone", -22.4, -16.0, 0), ("wet_floor", 0.0, -5.4, 0), ("ski_doo", 14.6, -3.6, 1),
            # under the bunks: the ski store; under the radio room, the hut, the sick bay, the library
            ("skis", -76.0, -34.0, 0), ("skis", -72.0, -34.0, 0), ("skis", -68.0, -34.0, 0), ("skis", -64.0, -34.0, 0), ("boots_rack", -58.6, -33.6, 0), ("boots_rack", -70.6, -10.6, 2), ("toboggan", -60.0, -22.0, 0), ("toboggan", -63.0, -22.4, 0), ("ski_doo", -74.0, -22.0, 0), ("ski_doo", -70.6, -21.4, 0), ("lantern", -66.0, -28.0, 0),
            ("heater", -58.0, -11.0, 2), ("jerrycan", -68.0, -96.0, 0), ("jerrycan", -66.0, -96.4, 0), ("gas_bottle", -61.0, -95.0, 0), ("gas_bottle", -59.6, -95.6, 0), ("dish", -66.0, -84.0, 0), ("anemometer", -72.0, -88.0, 0), ("survival_barrel", -56.8, -86.0, 0), ("freezer", 8.0, -92.0, 0), ("freezer", 12.4, -92.0, 0),
            ("freezer", 16.8, -92.0, 0), ("ice_block", -10.0, -84.0, 0), ("ice_block", -13.0, -84.6, 0), ("ice_block", -11.4, -87.4, 0), ("ice_core", -4.0, -86.0, 0), ("tin_crate", 14.0, -80.0, 0), ("lantern", 6.0, -84.0, 0), ("oxygen_tank", 80.0, -96.4, 0), ("oxygen_tank", 82.0, -96.8, 0), ("gas_bottle", 78.0, -96.6, 0),
            ("heater", 84.0, -86.0, 0), ("sleeping_bag", 76.0, -88.0, 0), ("lantern", 73.6, -88.6, 0), ("core_rack", -81.0, 33.0, 1), ("core_rack", -81.0, 37.0, 1), ("ice_block", -62.0, 24.4, 0), ("ice_block", -58.6, 23.6, 0), ("sledge", -66.0, 23.0, 1), ("fish_bucket", -46.6, 34.0, 0), ("krill_tins", -47.0, 38.6, 1)], 0.0)
    # ---- the ice's edge: a tent, a hole, a boat that is not going anywhere
    tx, tz, g = level_spot(-66.0, 92.6, 8.0, 7.0)
    for k, (w, h) in enumerate(((8.0, 2.2), (6.4, 2.0), (4.4, 1.8), (2.2, 1.4))):
        y0 = g + (0.0, 2.2, 4.2, 6.0)[k]
        if k < 3:
            for sx in (-1.0, 1.0):
                cube(b, tx + sx * w / 2.0 - 0.4, tx + sx * w / 2.0 + 0.4, y0, y0 + h, tz - 3.4, tz + 3.4, (RED, ORANGE)[k % 2])
            cube(b, tx - w / 2.0 + 0.4, tx + w / 2.0 - 0.4, y0, y0 + h, tz - 3.4, tz - 3.0, (RED, ORANGE)[k % 2])
        else:
            cube(b, tx - w / 2.0 - 0.4, tx + w / 2.0 + 0.4, y0, y0 + h, tz - 3.4, tz + 3.4, ORANGE)
    out(b, [("fish_bucket", -60.0, 97.0, 0), ("fish_bucket", -58.0, 95.0, 0), ("cool_box", -70.8, 98.0, 0), ("sleeping_bag", -66.0, 91.4, 0), ("fish_rack", -76.0, 94.0, 0), ("fish_rack", -46.0, 99.0, 0), ("snowman", -34.0, 95.0, 0), ("ice_block", -28.0, 100.0, 0), ("ice_block", 0.0, 99.0, 1), ("ice_block", 14.0, 96.0, 0),
            ("crossing", 20.0, 100.0, 2), ("egg", 10.0, 101.6, 0), ("lifebuoy", -40.0, 102.0, 0), ("lifebuoy", 60.6, 101.6, 0), ("oars", 63.0, 100.4, 1), ("route_flag", -52.0, 101.0, 0), ("weather_balloon", -36.0, 76.0, 0), ("route_flag", -34.0, 62.0, 0), ("theodolite", -32.0, 90.0, 0), ("snow_shovel", 88.0, 94.0, 0),
            ("traffic_cone", 66.0, 74.0, 0), ("traffic_cone", 78.0, 74.0, 0), ("traffic_cone", 66.0, 84.0, 0), ("traffic_cone", 78.0, 84.0, 0), ("survival_barrel", 88.0, 72.0, 0), ("survival_barrel", 90.4, 73.4, 0), ("box_pallet", 57.6, 72.4, 0), ("suitcase", 58.0, 80.0, 0), ("suitcase", 58.6, 82.0, 1), ("sledge", 60.0, 92.0, 0)])
    # ---- signs out here
    signpost(b, 24.0, 44.6, snow(24.0, 44.6), (("GARAGE", "#c89a10", "z+"), ("ARRIVALS", PINK, "z+"), ("LOST PLANE", ORANGE, "x-")), 6.6)
    signpost(b, -36.0, 40.0, snow(-36.0, 40.0), (("LIBRARY", BLUE, "z+"), ("CRECHE", RED, "x+")), 5.6)


# ---------------------------------------------------------------- up on the roofs
def _rooftops(b: ArenaArea) -> None:
    """The big 0; the hot tub on the bunks; the dish on the radio room; a
    landing pad on the sick bay; boules, washing, sun loungers."""
    y = MESS_ROOF
    # the station's 0, fourteen high, bulbs all round it (a rig lights them)
    ox, oz = 0.0, -5.4
    for x0, x1, y0, y1 in ((-5.4, -2.2, 3.4, 11.4), (2.2, 5.4, 3.4, 11.4), (-4.0, 4.0, 11.4, 14.4), (-4.0, 4.0, 0.4, 3.4)):
        cube(b, ox + x0, ox + x1, y + y0, y + y1, oz - 0.9, oz + 0.9, YELLOW, material="neon")
    for x in (-3.4, 3.4):
        cube(b, ox + x - 0.4, ox + x + 0.4, y, y + 0.4, oz - 1.4, oz + 1.4, DARK)
    letters(b, 0.0, 25.4, 0.0, "STATION ZERO", 2.6, RED, WHITE, "z+", depth=0.35)
    for x, z, w, d, h in ((-19.0, -10.0, 9.0, 8.0, 0.9), (17.0, -36.0, 10.0, 12.0, 0.8), (-14.0, -36.0, 7.0, 6.0, 0.6)):
        cube(b, x - w / 2.0, x + w / 2.0, y, y + h, z - d / 2.0, z + d / 2.0, SNOW, studs=True)
    stamp(b, [B(0.0, 0.0, 0.0, 7.0, 2.4, 5.0, STEEL), B(0.0, 2.4, 0.0, 7.4, 0.4, 5.4, SNOW), B(0.0, 0.5, 2.52, 5.6, 1.4, 0.06, DARK, dec="pgn_grille")], 16.0, -14.0, y)
    b.cyl([20.0, y + 7.0, -40.0], [0.8, 14.0, 0.8], CHROME, material="metal")
    put(b, [("weather_balloon", -8.0, -30.0, 0), ("weather_balloon", -13.0, -27.0, 0), ("anemometer", 8.0, -40.0, 0), ("anemometer", 21.0, -24.0, 0), ("dish", 8.0, -28.0, 0), ("dish", 20.0, -6.0, 0), ("snowman", -20.0, -20.0, 1), ("sun_lamp", 8.0, -20.0, 0), ("snow_shovel", -20.6, -38.0, 0), ("toolbox", 12.4, -17.6, 0),
            ("thermometer", -8.0, -42.0, 0), ("route_flag", 12.0, -10.0, 0)], y)
    y = ROOF
    # the tub: hot, crowded
    tx, tz = -78.0, -15.0
    for a in ((tx - 5.0, tx + 5.0, tz - 5.0, tz - 4.0), (tx - 5.0, tx + 5.0, tz + 4.0, tz + 5.0), (tx - 5.0, tx - 4.0, tz - 4.0, tz + 4.0), (tx + 4.0, tx + 5.0, tz - 4.0, tz + 4.0)):
        cube(b, a[0], a[1], y, y + 2.4, a[2], a[3], WOOD_LIGHT, decal="ea24_barnboards")
    cube(b, tx - 4.0, tx + 4.0, y, y + 0.8, tz - 4.0, tz + 4.0, "#2a9ab0")
    cube(b, tx - 4.0, tx + 4.0, y + 1.8, y + 1.92, tz - 4.0, tz + 4.0, "#5af0f0", material="glass", alpha=0.7, collide=False)
    slab(b, rect(tx + 5.0, tx + 8.0, tz - 3.0, tz + 3.0), y + 1.2, 1.2, WOOD)
    for x, z in ((-58.0, -32.0), (-53.6, -32.0)):
        stamp(b, [B(0.0, 0.8, 0.4, 2.6, 0.3, 4.4, ORANGE), B(0.0, 1.0, -2.0, 2.6, 2.2, 0.4, ORANGE)] + [B(sx * 1.1, 0.0, sz, 0.3, 0.8, 0.3, WOOD) for sx in (-1.0, 1.0) for sz in (-1.8, 2.2)], x, z, y)
    sign(b, -78.0, y + 4.0, -34.4, 6.0, 1.6, "NO DIVING", BLUE, WHITE, "z+")
    for x in (-80.4, -75.6):
        b.box([x, y + 2.4, -34.6], [0.3, 4.8, 0.3], DARK)
    put(b, [("sun_lamp", -55.8, -34.0, 0), ("sun_lamp", -60.8, -33.6, 0), ("duck_ring", -70.6, -12.4, 0), ("cool_box", -55.8, -28.6, 0), ("plush", -82.0, -22.0, 1), ("snowman", -51.0, -12.0, 3), ("snowman", -81.6, -30.0, 1), ("beach_ball", -72.0, -20.0, 0), ("laundry_basket", -56.0, -14.0, 0), ("snow_shovel", -50.0, -29.0, 0)], y)
    # the radio room's dish (it turns: a rig) and its mast
    b.cyl([-66.0, y + 1.6, -88.0], [2.4, 3.2, 2.4], STEEL, material="metal")
    b.cyl([-57.0, y + 11.0, -97.0], [0.7, 22.0, 0.7], RED)
    for k in range(4):
        b.box([-57.0, y + 4.0 + k * 5.0, -97.0], [3.0 - k * 0.5, 0.24, 0.24], WHITE)
    put(b, [("dish", -76.0, -80.0, 1), ("dish", -76.0, -97.0, 1), ("anemometer", -60.0, -78.0, 0), ("radio_set", -73.0, -99.0, 0), ("snowman", -55.0, -80.0, 3), ("toolbox", -69.6, -91.4, 0), ("theodolite", -72.0, -78.0, 0)], y)
    # the pad on the sick bay
    sx_, sz_ = 82.0, -92.0
    for r, c in ((9.0, YELLOW), (8.0, "#e4ecf4")):
        for z0, z1, x0, x1 in disc(sx_, sz_, r * 0.42, r * 0.72, r):
            cube(b, x0, x1, y, y + 0.05 + (0.03 if r < 9 else 0.0), z0, z1, c, collide=False)
    for x0, x1, z0, z1 in ((-3.4, -1.8, -4.4, 4.4), (1.8, 3.4, -4.4, 4.4), (-1.8, 1.8, -0.8, 0.8)):
        cube(b, sx_ + x0, sx_ + x1, y + 0.08, y + 0.12, sz_ + z0, sz_ + z1, RED, collide=False)
    put(b, [("first_aid", 71.0, -83.0, 0), ("route_flag", 71.0, -101.0, 0), ("route_flag", 93.0, -101.0, 0), ("gas_bottle", 94.0, -84.0, 0), ("gas_bottle", 92.6, -83.0, 0), ("snowman", 95.0, -92.0, 3), ("beacon", 74.0, -100.6, 0), ("snow_shovel", 76.0, -81.0, 0)], y)
    # the library: a deckchair by the derrick, somebody's boules
    put(b, [("snowman", -80.0, 26.0, 1), ("ice_core", -52.0, 30.0, 0), ("ice_core", -74.0, 50.0, 0), ("core_rack", -78.6, 38.0, 1), ("sun_lamp", -46.6, 47.0, 3), ("cool_box", -48.0, 43.6, 3), ("toolbox", -55.4, 37.0, 0), ("snow_shovel", -48.0, 24.4, 0), ("curling_stone", -60.0, 26.0, 0), ("curling_stone", -57.6, 24.6, 0)], y)
    # round the greenhouse's shoulder
    put(b, [("tomato_plant", 66.0, -11.0, 0), ("tomato_plant", 118.4, -28.0, 0), ("watering_can", 117.6, -12.0, 0), ("snowman", 118.0, -20.0, 3), ("snow_shovel", 74.0, -2.6, 0), ("fern", 84.0, -46.6, 0), ("telescope", 98.4, 6.4, 0), ("heater", 86.0, 6.6, 2)], TUBE_TOP)


# ================================================================ what moves
def _rigs(b: ArenaArea) -> None:
    """Everything that moves (static/js/worlds/prop_panic/penguins.js draws
    it): ``o_p``, the middle of the place, lets a scene there be written in
    the same numbers as here."""
    def scene(kind: str, x: float, y: float, z: float, **more: Any) -> None:
        rig(b, "pgn_" + kind, x, y, z, o_p=(0.0, 0.0, 0.0), **more)
    # the sky, the wind, the snow on it
    rig(b, "pgn_sky", 0.0, 0.0, 0.0, sun=SKY["sun"])
    rig(b, "pgn_wind", 0.0, 6.0, 0.0)
    rig(b, "pp_weather", 0.0, 0.0, 0.0, weather="snow", wind=[0.94, 0.34])
    scene("ship", -250.0, 0.0, 400.0)
    scene("skuas", -34.0, 40.0, 34.0)
    scene("floes", 0.0, 0.0, 118.0)
    scene("orca", 12.0, 0.0, 146.0)
    scene("seal", -57.0, 0.0, 106.0, y0=round(snow(-57.0, 101.0), 2))
    # the pole
    rig(b, "pgn_flags", POLE[0], 10.0, POLE[1], poles_path=[(x, 8.9, z) for x, z in flag_ring()])
    rig(b, "pgn_tourists", POLE[0], 0.0, PANE[2] - 6.0, marker_p=(11.0, 0.0, 86.6))
    rig(b, "pgn_first", FIRST[0], CAVE, FIRST[1])
    # the creche and the slide to it
    scene("lift", -120.0, 14.0, -10.0)
    scene("creche", -110.0, 0.0, 84.0)
    scene("bell", -90.6, 6.0, 94.0)
    scene("sergeant", -112.0, 2.0, -25.0, beat_path=[(-120.4, snow(-120.4, -25.4), -25.4), (-103.6, snow(-103.6, -25.4), -25.4)])
    scene("snowfight", -39.0, 3.0, -58.0, y1=round(snow(-29.4, -49.4), 2))
    scene("curlers", 0.0, 0.0, -14.6)
    scene("henge", HENGE[0], 8.0, HENGE[1])
    scene("bathers", 135.0, 4.0, -28.0)
    scene("turbines", 108.0, 34.0, -125.0, hubs_path=[(x, snow(x, z) + 1.4 + h, z) for x, z, h, _ in TURBINES])
    # up on the roofs
    scene("zero", 0.0, MESS_ROOF + 7.0, -5.4)
    scene("radar", -66.0, ROOF + 4.0, -88.0)
    scene("tub", -78.0, ROOF + 2.0, -15.0)
    scene("balloon", 0.0, 50.0, -16.0)
    scene("pizza", 110.0, 36.0, -30.0)
    scene("dome", SEEN[0], 34.0, SEEN[1])
    rig(b, "pp_smoke", -9.0, HEAD + 6.6, -97.0, n=6, size=1.4)
    rig(b, "pp_smoke", 20.0, MESS_ROOF + 14.0, -40.0, n=6, size=1.6)
    # indoors
    scene("disco", 11.0, F + 6.0, -9.0)
    scene("galley", -6.0, F + 4.0, -40.0)
    scene("vacuum", -30.0, F, -22.0)
    scene("pong", 12.6, LOFT + 3.0, -35.0)
    scene("guard", -17.0, F + 2.0, -4.0)
    scene("sleepers", -66.0, F + 4.0, -22.0)
    scene("radio", -66.0, F + 4.0, -88.0)
    scene("ward", 82.0, F + 4.0, -92.0)
    scene("drill", -63.0, 0.0, 40.0)
    scene("scholar", -47.0, F + 3.0, 45.0)
    scene("margaret", 55.0, 6.0, 49.0)
    scene("sled", 72.0, 4.0, 78.0)
    scene("rain", 92.0, 6.0, -34.0)
    scene("beach", 92.0, 6.0, -3.0)
    scene("piano", 6.0, F + 4.0, -92.0)
    scene("cockpit", PLANE_X - 4.0, 6.0, 82.0)
    # under the ice
    scene("board", 54.6, CAVE + 4.0, 59.0)
    scene("choir", -4.0, CAVE + 4.0, 78.0)
    scene("lake", -32.0, CAVE, 81.0)
    scene("patrol", 50.0, CAVE + 3.0, 86.0)


# ================================================================ what the rules and the bots read
def _rooms(b: ArenaArea) -> None:
    """Every place that has a name, the heights feet are at in it, and
    somewhere in it to stand."""
    def inner(area: Rect, by: float = 1.3) -> Rect:
        return (area[0] + by, area[1] - by, area[2] + by, area[3] - by)
    room(b, "the mess hall", inner(MESS), F - 0.5, F + 8.0, (0.0, F, -22.0))
    room(b, "the loft", rect(-24.7, 24.7, -44.7, -11.0), LOFT - 0.5, LOFT + 8.0, (0.0, LOFT, -30.0))
    room(b, "the bunk pods", inner(BUNKS), F - 0.5, F + 8.0, (-66.0, F, -22.0))
    room(b, "the radio room", inner(RADIO), F - 0.5, F + 8.0, (-66.0, F, -88.0))
    room(b, "the sick bay", inner(SICK), F - 0.5, F + 8.0, (84.0, F, -92.0))
    room(b, "the core library", inner(LIBRARY), F - 0.5, F + 8.0, (-48.0, F, 26.0))
    room(b, "the garage", inner(GARAGE), 0.0, F + 8.0, (64.0, 0.4, 54.0))
    room(b, "the old hut", rect(-12.0, 12.0, -103.0, -86.0), F + 0.5, F + 8.0, (0.0, 10.8, -92.0))
    room(b, "the glass hall", inner(HERITAGE), F - 0.5, F + 8.0, (0.0, F, -76.0))
    room(b, "the observatory", rect(-136.0, -108.0, -116.0, -88.0), CRAG, CRAG + 10.0, (-122.0, 23.8, -92.0))
    room(b, "the greenhouse", rect(63.2, 120.8, -48.8, 8.8), 0.0, F - 1.0, (92.0, 1.6, 4.0))
    room(b, "the greenhouse gallery", rect(63.2, 120.8, -48.8, 8.8), F - 0.9, F + 12.0, (87.0, F, -45.0))
    room(b, "the lost plane", rect(115.0, 129.0, 20.0, 100.0), 1.6, 9.0, (122.0, 2.6, 60.0))
    room(b, "the penguins' board room", inner(BOARDROOM, 0.7), CAVE - 0.5, CAVE + 8.0, (46.0, CAVE, 58.5))
    room(b, "the blue cathedral", CATHEDRAL, CAVE - 0.5, CAVE + 8.0, (-4.0, CAVE, 84.0))
    room(b, "the drill shaft", rect(-74.0, -52.0, 29.0, 51.0), CAVE - 0.5, F - 1.0, (-58.0, CAVE, 40.0))


# the staff: what each is called, where its beat is, how far it roams, its size
STAFF = [
    ("Gerald", 4.0, F, -24.0, 34.0, 1.0), ("Doris", -62.0, F, -22.0, 40.0, 1.0), ("Keith", 64.0, 0.4, 56.0, 44.0, 1.0),
    ("Pudding", -8.0, F, -38.0, 40.0, 1.16), ("Professor", -48.0, F, 27.0, 40.0, 1.0), ("Bernard", -66.0, F, -88.0, 40.0, 1.0),
    ("Marge", 0.0, 0.0, -28.0, 46.0, 1.0), ("Nigel", 84.0, F, -90.0, 44.0, 1.0), ("Waffles", -104.0, 0.0, 88.0, 40.0, 0.58),
    ("the Captain", 110.0, 0.0, 62.0, 50.0, 1.0), ("Olive", 95.0, SOIL, 3.0, 40.0, 1.0), ("Biscuit", -2.0, 0.0, 46.0, 46.0, 0.67),
    ("Trevor", -4.0, CAVE, 80.0, 60.0, 1.0), ("Mabel", -112.0, CRAG, -82.0, 50.0, 1.0),
]
# where the bots hide: beside real things of every sort, on every level
HIDES: List[Tuple[float, Sequence[Tuple[float, float]]]] = [
    (F, [(-17.0, -2.5), (0.5, -42.0), (-21.0, -25.0), (-10.5, -32.5), (17.5, -13.0), (-54.0, -23.0), (-83.5, -20.5), (-67.0, -11.5), (-66.5, -34.0),
         (-68.5, -95.5), (-66.0, -76.0), (-55.0, -87.0), (-71.5, -81.0), (90.5, -93.5), (68.5, -92.0), (86.0, -80.5), (-77.5, 32.5), (-44.0, 28.5), (-64.5, 25.5),
         (-51.0, 21.0), (71.5, 31.5), (47.0, 31.5), (-10.5, -84.0), (21.5, -109.0), (23.5, -76.5), (-25.0, -101.5), (71.5, -28.0), (110.0, -36.5), (91.0, -15.5)]),
    (LOFT, [(19.0, -26.0), (-19.5, -34.0), (1.5, -40.5), (17.5, -41.5)]),
    (0.4, [(75.0, 33.0), (50.0, 62.0), (77.5, 61.0), (49.0, 36.0)]),
    (10.8, [(-1.0, -102.0), (-0.5, -89.0), (13.5, -98.5)]),
    (23.8, [(-128.5, -99.5), (-109.5, -103.0), (-123.0, -113.0)]),
    (CRAG, [(-96.0, -122.5), (-100.0, -78.5)]),
    (SOIL, [(76.0, -12.5), (120.0, -15.5), (94.5, -41.5), (95.0, 4.0), (76.5, -31.5), (107.5, -8.5)]),
    (2.6, [(122.0, 35.5), (122.0, 87.0), (120.5, 61.5), (123.0, 74.0)]),
    (CAVE, [(44.5, 57.0), (45.5, 64.5), (-7.5, 81.5), (-41.5, 44.0), (27.5, 46.0), (6.5, 45.0), (-36.0, 54.5), (-64.0, 45.5), (80.0, 93.0), (53.0, 82.5), (-88.0, 37.0)]),
    (0.0, [(-120.5, 81.5), (-97.5, 44.0), (-92.0, 98.0), (-121.5, 59.0), (17.5, 48.0), (-92.5, 10.0), (16.5, -35.5), (55.5, -81.0), (57.5, -40.5),
           (4.0, -38.5), (-22.5, -11.0), (-19.5, -35.5), (-69.5, -28.0), (-43.5, 42.0), (-64.0, -88.5), (82.5, -89.0), (9.5, -87.5), (92.5, 96.0)]),
    (1.6, [(-18.5, 50.0), (-4.5, 87.5), (-120.5, -1.0), (-20.0, -56.0), (147.5, 15.5)]),
    (2.9, [(-111.5, -33.5), (-43.5, -61.0), (-53.0, 98.5), (3.5, 102.5), (148.5, 61.5), (100.0, 60.5)]),
    (6.6, [(124.0, -101.0), (105.0, -76.0), (147.0, -116.5), (148.0, -30.5)]),
    (9.0, [(-14.0, -126.0), (69.0, -124.0), (27.5, -119.0)]),
    (MESS_ROOF, [(14.5, -22.0), (-23.0, -35.5)]),
    (ROOF, [(-57.0, -25.5), (-74.5, -84.0), (-56.0, 28.5), (94.0, -87.5)]),
]
# where they look, and what they call it
STOPS = [
    (F, -9.0, -32.6, "the galley"), (F, 5.0, -34.6, "the canteen"), (F, -4.0, -12.0, "the dance floor"), (LOFT, 3.0, -26.0, "the loft"),
    (F, -66.0, -22.0, "the bunk pods"), (F, -66.0, -88.0, "the radio room"), (F, 84.0, -91.0, "the sick bay"), (F, -48.0, 26.6, "the core library"),
    (0.4, 63.6, 54.0, "the garage"), (F, 69.0, 31.4, "the gantry"), (10.8, -1.0, -90.4, "the old hut"), (F, 20.0, -84.0, "the glass hall"),
    (23.8, -122.0, -90.6, "the observatory"), (CRAG, -100.0, -81.0, "the top of the crag"), (SOIL, 76.0, -31.5, "the tomato beds"),
    (SOIL, 95.0, 2.6, "the beach"), (F, 74.0, -27.0, "the greenhouse gallery"), (F, 91.0, -15.5, "the tree house"), (2.6, 122.0, 46.0, "the plane's tail"),
    (2.6, 121.0, 80.0, "the plane's lounge"), (CAVE, -4.0, 79.0, "the First Penguin"), (CAVE, 24.0, 56.0, "the blue cathedral"),
    (CAVE, 46.0, 58.5, "the board room"), (CAVE, -58.0, 46.6, "the foot of the shaft"), (CAVE, 90.0, 92.0, "the crevasse"),
    (0.0, -112.0, 88.0, "the creche"), (0.0, -4.0, 46.0, "the South Pole"), (2.4, -112.0, -31.0, "the snowmen"), (0.0, 31.0, -40.0, "the soup tanks"),
    (3.6, -44.0, -65.0, "the snow castle"), (0.0, 0.0, -27.0, "the curling rink"), (6.0, 112.0, -92.0, "Penguhenge"), (9.6, 20.0, -122.0, "the back drift"),
    (MESS_ROOF, 4.0, -24.0, "the big roof"), (ROOF, -64.0, -17.0, "the hot tub"), (2.4, -42.0, 96.0, "the edge of the ice"),
]
# where the hiders come in
STARTS = [
    (0.0, F, -22.0), (3.0, LOFT, -26.0), (-66.0, F, -22.0), (-66.0, F, -88.0), (84.0, F, -91.0), (-48.0, F, 26.6), (63.6, 0.4, 54.0), (20.0, F, -84.0),
    (-122.0, 23.8, -90.6), (95.0, SOIL, 2.6), (122.0, 2.6, 46.0), (-112.0, 0.0, 88.0), (31.0, 0.0, -40.0), (-4.0, CAVE, 84.0), (112.0, 6.0, -92.0), (0.0, F, 8.0),
]


def _meta(b: ArenaArea) -> None:
    _rooms(b)
    for x, y, z in STARTS:
        b.team_spawn("props", x, y + 0.6, z, yaw=math.atan2(-x, -z))
    for x in (33.0, 38.0, 43.0, 48.0):
        for z in (82.6, 87.0, 91.4):
            b.team_spawn("hunters", x, 1.0, z, yaw=-math.pi / 2.0)
    b.mark("pen", 40.0, 1.0, 87.0, r=13.0)
    spots = Spots(b)
    for level, places in HIDES:
        for x, z in places:
            spots.mark("hide", level, x, z)
    for level, x, z, name in STOPS:
        spots.mark("search", level, x, z, name=name)
        b.landmark(x, z, name)
    b.camera(34.0, 30.0, 122.0, -8.0, 8.0, 10.0)             # the postcard: the whole front, over the pole
    b.camera(-128.0, 44.0, -60.0, 30.0, 4.0, -6.0)
    b.camera(-40.0, CAVE + 8.0, 64.0, 6.0, CAVE + 6.0, 62.0)
    b.camera(-22.0, LOFT + 7.0, -40.0, 12.0, F + 2.0, -8.0)
    b.camera(112.0, F + 8.0, 4.0, 84.0, 5.0, -28.0)
    b.extra.update({
        "accent": RED, "twist": "huddle", "pen_key": "pen", "round_seconds": 250.0,
        "flock": [{"n": name, "p": b.at(x, y, z), "r": beat, "s": size} for name, x, y, z, beat, size in STAFF],
        "bell": b.at(-90.6, 8.0, 94.0),
        "buckets": [list(entry["p"]) for entry in b.extra.get("decor") or [] if entry["k"].endswith("fish_bucket")],
    })
    if spots.dropped:
        b.extra["dropped_spots"] = [list(d) for d in spots.dropped]


def _show(b: ArenaArea) -> None:
    keys = [k for k in cat.BROUGHT["penguins"]]
    for i, k in enumerate(keys):
        x, z = -30.0 + (i % 11) * 6.0, 78.0 - (i // 11) * 9.0
        place(b, k, x, z, 60.0)
    slab(b, rect(-40.0, 40.0, 40.0, 90.0), 60.0, 1.0, "#e8eefc")


def build(b: ArenaArea) -> None:
    rng = random.Random(1911)
    _land(b, rng)
    _cliffs(b, rng)
    _backdrop(b, rng)
    _modules(b)
    _heritage(b)
    _dome(b)
    _decks(b)
    _roofs(b)
    _nunatak(b, rng)
    _chute(b)
    _under(b)
    _shaft(b)
    _mess(b)
    _bunks(b)
    _radio(b)
    _sick(b)
    _library(b)
    _garage(b)
    _arrivals(b)
    _garden(b)
    _observatory(b)
    _hut(b)
    _cave(b)
    _pole(b)
    _creche(b)
    _plane(b)
    _ridge(b)
    _pools(b)
    _yards(b)
    _rooftops(b)
    _rigs(b)
    _meta(b)
    cat.finish(b, "tin_crate")
    import os
    if os.environ.get("PGN_SHOW"):
        _show(b)
