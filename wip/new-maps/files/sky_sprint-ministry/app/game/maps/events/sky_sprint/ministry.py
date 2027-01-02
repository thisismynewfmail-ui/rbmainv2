"""The Ministry of Paperwork: the largest bureaucracy in the sky, and it
closes at five.  You are a form.  Get yourself from Reception on Floor 0 to
the Minister's desk before the clock gets there.

One building this time, not a string of islands: a cream and mint office
tower standing on a pile of ledgers in the clouds, hollow down the middle,
with a wing hung off every side of it and a desk the size of a town square
for a roof.  The course goes once round the outside, down into the cellar and
up through the heart of it.

Out of **Reception** (nobody in the queue has moved since the spring) over
the tops of the paper stacks to the **Filing Cliffs**, whose drawers slide
out as steps and in again; over a ruler to the **Typing Pool**, a typewriter
as big as a house: run its keyboard while it types a letter, mind the keys as
they go down, and at the bell hop the carriage return that sweeps you back to
the start of the line.  The **Corridor of Regulations** sends forms the size
of walls at you, with boxes cut out of them to be standing in.  A bridge of
red tape leads out on the **window ledge**, where the casements bang open;
then the **Stamp Hall**: up a belt that would rather feed you to the shredder,
under stamps that would rather you were DENIED.  The **pneumatic post** swallows
you, flings you round the whole west front, under the ruler and into the
**Archives** in the cellar, where the shelves roll shut; the **paternoster**
(it never stops: step on, step off) lifts you past two hundred clerks to the
**third floor**, its tea trolleys and the **air mail** desk, and a paper plane
winds you up through the light-well to the roof.  Then it is only a matter of
the Minister's desk: up the books, over the pencils, past the executive toy,
up the in-tray, and sign on the line.

The twist: **FIVE TO FIVE** -- everybody has seen the clock.  The stamps, the
keys, the casements and the forms all go half as fast again, the clerks run
about, and the papers go up like a flock of birds.

            north (z-)                                 y
    +-------------------------------------------+    115  the Minister's desk, FINISH (39,116,0)
    |  CP4 ====== window ledge ====tape= CP3    |    100  the roof ring: CP7 (-33,100,36)
    |   |  +----------------------+      |      |     85  Appeals
    |  S|  |  N gallery           |     C|      |     70  Permits: CP6 (40,70,38); the ledge, the Stamp
    |  t|  |  +----------------+  |     o|      |         Hall: CP4 (-94,70,-48); the post's tube
    |  a|  |W |   light-well   | L|     r|      |     66  the Corridor of Regulations: CP3 (96,66,-38)
    |  m|  |  |  (the desk     | i|     r|      |     64  the Typing Pool: CP2 (92,64,100)
    |  p|  |  |   over it)     | f|     i|      |     62  on top of the cliffs: CP1 (-13,62,86)
    |   |  |  +----------------+ t|     d|      |     55  Claims
    |  post|  S gallery           |     CP2     |     40  Accounts
    |   \\  +---------------------+      |      |     32  the foot of the cliffs
    |    \\__tube______          typewriter      |     24  Reception; the mail room
    |  START..stacks..[filing cliffs]=ruler=    |      2  the Archives: CP5 (-31,2,15)
    +-------------------------------------------+    -24  cloud
            south (z+)
"""
from __future__ import annotations

import math
import random
from typing import Any, Optional, Sequence, Tuple

from ...lastlight.kit import sign_decal
from ..kit import ArenaArea, letters
from .common import DECK_T, JUMP, WALK, Course

HALF = (196.0, 152.0)
SKY = {"top": "#4aa8f6", "horizon": "#dcf2fe", "sun": [-0.42, 0.58, 0.60], "clouds": 0.72, "tint": "#fff6e2"}
AMBIENT = "#fff0cc"
GROUND = "#e8f4fc"
FOG = 940.0

CREAM = "#fff2d0"
CREAM_2 = "#f6e4b4"
CREAM_3 = "#e2cb92"
MARBLE = "#fffaec"
MINT = "#a4e8cc"
MINT_2 = "#74d2ae"
TEAL = "#2f9c80"
TEAL_2 = "#1f7a64"
RED = "#dc3228"
RED_2 = "#a81e1c"
PINKISH = "#ffb8c8"
YELLOW = "#ffe07a"
SKYBLUE = "#9cd0ff"
BRASS = "#ecb63e"
BRASS_2 = "#c08a26"
INK = "#24305e"
INK_2 = "#161c3a"
PAPER = "#fffdf4"
WOOD = "#9a5428"
WOOD_2 = "#6e3718"
MAHOGANY = "#8a3420"
MAHOGANY_2 = "#6a2414"
LEATHER = "#1f8a5e"
STEEL = "#c4ccd4"
STEEL_2 = "#8a94a0"
GLASS = "#d8f4ff"
LAMP = "#fff0b0"
FERN = "#3aa852"
FERN_2 = "#257a3a"
TERRACOTTA = "#c8643a"
FOLDERS = ("#ffd86a", "#ff9ab0", "#8ed0ff", "#a4e8a0", "#ffb35a", "#c9a4f4", "#f8eed4")
LEDGERS = ("#a8242a", "#1f6a58", "#2c3f86", "#8a5a1e", "#6a2a6a", "#c8641e")

THEME = {
    "deck": CREAM, "trim": BRASS, "trim_m": "metal", "under": TEAL_2, "post": TEAL,
    "stone_a": PAPER, "stone_b": YELLOW, "rail": BRASS, "arch": RED,
    "finish": RED, "glow": LAMP, "pad": RED, "boost": MINT,
    "belt": "#4a5568", "roller": STEEL_2, "hub": BRASS_2, "start": MARBLE,
    "gate": RED, "look": "ministry", "ring": BRASS, "grate": STEEL,
}

# ------------------------------------------------------------- the big places
TX, TZ = 56.0, 48.0                 # the tower's outside, either way from its middle
VX, VZ = 36.0, 28.0                 # the light-well's
FLOORS = ((40.0, MINT_2, "ACCOUNTS"), (55.0, YELLOW, "CLAIMS"), (70.0, RED, "PERMITS"), (85.0, SKYBLUE, "APPEALS"))
SLAB = 1.4
ROOF = 100.0
DESK = 115.0                        # the top of the Minister's desk
LIFT_X, LIFT_Z = 48.0, 6.0          # the paternoster: up at +LIFT_Z, down at -LIFT_Z
HALL_X = (-184.0, -122.0)           # Reception
HALL_Z = (74.0, 134.0)
CLIFF_X = (-78.0, -4.0)
CLIFF_Z = (74.0, 98.0)
CLIFF_Y = 62.0
CELL_W, CELL_H = 74.0 / 9.0, 30.0 / 7.0     # one drawer of the cliffs
KEY_X0, KEY_PITCH = 18.4, 6.6       # the typewriter's keyboard
KEY_ROWS = ((92.0, 64.0), (98.8, 63.0), (105.6, 62.0), (112.4, 61.0), (119.2, 60.0))     # z, top
KEYBOARD = ("1234567890", "QWERTYUIOP", "ASDFGHJKL;", "ZXCVBNM,.?")
LETTER = ("DEAR SIR OR MADAM", "YOUR FORM 7 IS LATE", "PLEASE SEE FORM 8", "TO REQUEST FORM 7",
          "PLEASE QUEUE AGAIN", "YOURS THE MINISTRY")
POOL_X = (86.0, 106.0)
POOL_Z = (58.0, 124.0)
POOL_Y = 64.0
HALLWAY_Z = (-22.0, 58.0)           # the Corridor of Regulations carries on north from it
HALLWAY_Y = 66.0
HALLWAY_TOP = 84.0
WEST_X = (-106.0, -82.0)            # the Stamp Hall
BELT_X = (-102.0, -86.0)
WEST_Y = 70.0
POST_DOOR = (-31.0, -19.0, 2.0, 14.0)      # where the pneumatic post comes into the cellar
ROLLING = (-11.0, 7.0, 25.0)        # the Archives' shelves that roll, along the aisle

TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


# ================================================================ helpers
def _bx(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
        **kw: Any) -> Any:
    """A box from its two corners."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def _all_over(part: Any) -> Any:
    """Print a part's decal on every face of it, not just the front."""
    part["dw"] = 1
    return part


def _board(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, facing: str, colour: str,
           decal: str = "", depth: float = 0.3, **kw: Any) -> Any:
    """A board flat on a wall: ``w`` by ``h``, its back on the plane through
    (x, y, z), looking ``facing``."""
    ox, oz = OUT[facing]
    kw.setdefault("collide", False)
    return b.box([x + ox * depth / 2.0, y, z + oz * depth / 2.0], [w, h, depth], colour,
                 r=[0.0, TURN[facing], 0.0], decal=decal, **kw)


def _sign(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, facing: str, text: str,
          bg: str = PAPER, fg: str = INK, frame: str = BRASS, depth: float = 0.3, **kw: Any) -> None:
    """A painted sign in a frame, on a wall."""
    ox, oz = OUT[facing]
    if frame:
        _board(b, x, y, z, w + 0.7, h + 0.7, facing, frame, depth=depth * 0.6, **kw)
    off = 0.08 if frame else 0.0
    _board(b, x + ox * off, y, z + oz * off, w, h, facing, bg, sign_decal(text, bg, fg, w / h), depth=depth, **kw)


def _hung(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, axis: str, text: str, top: float,
          bg: str = RED, fg: str = PAPER) -> None:
    """A sign hung from a ceiling at ``top`` on two rods, painted both sides:
    ``axis`` is the way it runs."""
    along_x = axis == "x"
    decal = sign_decal(text, bg, fg, w / h)
    for side in ((0.0, "z+"), (0.0, "z-")) if along_x else ((0.0, "x+"), (0.0, "x-")):
        _board(b, x, y, z, w, h, side[1], bg, decal, depth=0.25)
    size = [w + 0.5, h + 0.5, 0.3] if along_x else [0.3, h + 0.5, w + 0.5]
    b.box([x, y, z], size, BRASS, collide=False, material="metal")
    for e in (-1.0, 1.0):
        off = e * w * 0.36
        b.box([x + (off if along_x else 0.0), (top + y + h / 2.0) / 2.0, z + (0.0 if along_x else off)],
              [0.2, top - y - h / 2.0, 0.2], BRASS_2, collide=False, material="metal")


def _sheet(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, decal: str = "", yaw: float = 0.0,
           colour: str = PAPER) -> None:
    """A sheet of paper lying on something, printed side up (its top edge to
    the north, turned by ``yaw``)."""
    b.box([x, y + 0.05, z], [w, d, 0.06], colour, r=[-math.pi / 2.0, yaw, 0.0], decal=decal, collide=False)


def _books(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y0: float, y1: float, colour: str,
           spine: str = "z+") -> None:
    """A shut book lying flat: its boards and spine in ``colour``, the pages
    showing round the other three sides, a gilt band or two on the spine."""
    t = min(0.9, (y1 - y0) * 0.16)
    ox, oz = OUT[spine]
    inset = 0.7
    _bx(b, x0, x1, y1 - t, y1, z0, z1, colour, studs=True)
    _bx(b, x0, x1, y0, y0 + t, z0, z1, colour)
    px0, px1 = x0 + (0.0 if ox < 0 else inset), x1 - (0.0 if ox > 0 else inset)
    pz0, pz1 = z0 + (0.0 if oz < 0 else inset), z1 - (0.0 if oz > 0 else inset)
    if oz:
        px0, px1 = x0 + inset, x1 - inset
        pz0, pz1 = (z0 + inset, z1 - 0.9) if oz > 0 else (z0 + 0.9, z1 - inset)
        _bx(b, x0, x1, y0 + t, y1 - t, z1 - 0.9 if oz > 0 else z0, z1 if oz > 0 else z0 + 0.9, colour)
    else:
        pz0, pz1 = z0 + inset, z1 - inset
        px0, px1 = (x0 + inset, x1 - 0.9) if ox > 0 else (x0 + 0.9, x1 - inset)
        _bx(b, x1 - 0.9 if ox > 0 else x0, x1 if ox > 0 else x0 + 0.9, y0 + t, y1 - t, z0, z1, colour)
    _all_over(_bx(b, px0, px1, y0 + t, y1 - t, pz0, pz1, "#fff4d8", decal="ministry_ream"))
    # the gilt bands
    for f in (0.2, 0.8):
        if oz:
            u = x0 + (x1 - x0) * f
            _bx(b, u - 0.6, u + 0.6, y0 + 0.1, y1 - 0.1, z1 if oz > 0 else z0 - 0.12, z1 + 0.12 if oz > 0 else z0, BRASS,
                collide=False, material="metal")
        else:
            u = z0 + (z1 - z0) * f
            _bx(b, x1 if ox > 0 else x0 - 0.12, x1 + 0.12 if ox > 0 else x0, y0 + 0.1, y1 - 0.1, u - 0.6, u + 0.6, BRASS,
                collide=False, material="metal")


def _stack(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, bottom: float, rng: random.Random,
           cap: str = "", solid: bool = True, loose: float = 0.5) -> None:
    """A tower of files: reams and folders and the odd ledger, each a little
    out of line with the one below, from ``bottom`` (in the cloud) up to a flat
    top at ``top`` that is exactly ``w`` by ``d``."""
    y, first = top, True
    while y > bottom:
        kind = rng.random()
        h = rng.uniform(2.6, 5.0) if kind < 0.62 else (rng.uniform(1.0, 1.5) if kind < 0.86 else rng.uniform(2.2, 3.0))
        if first:
            h = 1.3
        ox, oz = (0.0, 0.0) if first else (rng.uniform(-loose, loose), rng.uniform(-loose, loose))
        ww, dd = (w, d) if first else (w - rng.uniform(0.0, 0.8), d - rng.uniform(0.0, 0.8))
        at = [x + ox, y - h / 2.0, z + oz]
        if first:
            b.box(at, [ww, h, dd], cap or rng.choice(FOLDERS), studs=True, collide=solid)
        elif kind < 0.62:
            _all_over(b.box(at, [ww, h, dd], PAPER if rng.random() < 0.7 else CREAM, collide=solid,
                            decal="ministry_ream"))
        elif kind < 0.86:
            b.box(at, [ww + 0.4, h, dd + 0.4], rng.choice(FOLDERS), collide=solid)
        else:
            b.box(at, [ww + 0.2, h, dd + 0.2], rng.choice(LEDGERS), collide=solid)
        y -= h
        first = False


def _cabinets(b: ArenaArea, x: float, z: float, w: float, d: float, top: float, bottom: float, colour: str = MINT,
              tall: float = 12.0, solid: bool = True, decal: str = "ministry_drawers") -> None:
    """A pillar of filing cabinets stood one on another, drawers on all four
    sides, a brass line between each and the next."""
    n = max(1, int(round((top - bottom) / tall)))
    h = (top - bottom) / n
    for k in range(n):
        y0 = bottom + k * h
        _all_over(_bx(b, x - w / 2.0, x + w / 2.0, y0, y0 + h - 0.4, z - d / 2.0, z + d / 2.0, colour, collide=solid,
                      decal=decal))
        _bx(b, x - w / 2.0 - 0.25, x + w / 2.0 + 0.25, y0 + h - 0.4, y0 + h, z - d / 2.0 - 0.25, z + d / 2.0 + 0.25,
            BRASS, collide=solid, material="metal")


def _pot(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, solid: bool = True) -> None:
    """A pot plant: its pot here, its leaves by the rig, which grow and droop."""
    b.box([x, y + 1.0 * s, z], [2.2 * s, 2.0 * s, 2.2 * s], TERRACOTTA, collide=solid)
    b.box([x, y + 2.15 * s, z], [2.6 * s, 0.3 * s, 2.6 * s], "#a84c28", collide=solid)
    b.box([x, y + 2.32 * s, z], [2.0 * s, 0.1, 2.0 * s], "#4a2c1a", collide=False)
    b.rig("ministry_plant", x, y + 2.35 * s, z, s=s, seed=round((x * 0.37 + z * 0.71) % 7.0, 2))


def _rail(b: ArenaArea, x0: float, z0: float, x1: float, z1: float, y: float, h: float = 3.0,
          glass: str = MINT) -> None:
    """A balustrade along an edge, from corner to corner: a pane of tinted
    glass under a brass rail.  It holds you in."""
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    t = 0.3
    if along_x:
        _bx(b, x0, x1, y, y + h, z0 - t / 2.0, z0 + t / 2.0, glass, material="glass", alpha=0.36)
        _bx(b, x0, x1, y + h, y + h + 0.4, z0 - 0.3, z0 + 0.3, BRASS, material="metal")
    else:
        _bx(b, x0 - t / 2.0, x0 + t / 2.0, y, y + h, z0, z1, glass, material="glass", alpha=0.36)
        _bx(b, x0 - 0.3, x0 + 0.3, y + h, y + h + 0.4, z0, z1, BRASS, material="metal")


def _lamp(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, colour: str = "#38c078") -> None:
    """A clerk's lamp: a brass foot and stem, a green shade, lit under."""
    b.box([x, y + 0.12 * s, z], [0.9 * s, 0.24 * s, 0.7 * s], BRASS_2, collide=False, material="metal")
    b.box([x, y + 0.85 * s, z], [0.16 * s, 1.3 * s, 0.16 * s], BRASS, collide=False, material="metal")
    b.box([x, y + 1.65 * s, z], [1.4 * s, 0.5 * s, 0.7 * s], colour, collide=False, material="neon")


def _wall_lamp(b: ArenaArea, x: float, y: float, z: float, facing: str) -> None:
    ox, oz = OUT[facing]
    _board(b, x, y, z, 0.8, 1.6, facing, BRASS_2, depth=0.25, material="metal")
    b.box([x + ox * 0.75, y + 0.9, z + oz * 0.75], [1.1, 1.4, 1.1], LAMP, collide=False, material="neon")
    b.box([x + ox * 0.6, y + 0.1, z + oz * 0.6], [0.4, 0.3, 0.4] if ox else [0.4, 0.3, 0.4], BRASS, collide=False,
          material="metal")


# ================================================================ the tower
def _bays(lo: float, hi: float, n: int) -> Tuple[float, ...]:
    step = (hi - lo) / n
    return tuple(lo + (k + 0.5) * step for k in range(n))


NORTH_BAYS = _bays(-TX, TX, 13)
CASEMENTS = tuple(NORTH_BAYS[k] for k in (11, 9, 6, 3, 1))          # the ones that bang open, as you run
SIDE_BAYS = _bays(-TZ, TZ, 11)
SOUTH_BAYS = _bays(-TX, -22.0, 4) + _bays(22.0, TX, 4)


def _window(b: ArenaArea, facing: str, u: float, floor: float, rng: random.Random, plain: bool = False) -> None:
    """A window of the office front: the sash painted with whoever is behind
    it, a sill, a lintel, and now and then an awning or a box of geraniums."""
    ox, oz = OUT[facing]
    at = (TX if ox else TZ)
    x, z = (ox * at, u) if ox else (u, oz * at)
    y = floor + 8.2
    _board(b, x, y, z, 5.6, 8.8, facing, SKYBLUE, "ministry_win%d" % rng.choice((1, 1, 2, 2, 3, 4, 5)), depth=0.25)

    def bar(y0: float, y1: float, w: float, d: float, colour: str, **kw: Any) -> None:
        b.box([x + ox * d / 2.0, (y0 + y1) / 2.0, z + oz * d / 2.0], [d if ox else w, y1 - y0, w if ox else d], colour,
              collide=False, **kw)
    bar(y - 5.1, y - 4.4, 6.8, 1.0, MARBLE)
    bar(y + 4.4, y + 5.3, 6.6, 0.7, MINT_2)
    if plain:
        return
    extra = rng.random()
    if extra < 0.24:
        colour = rng.choice((RED, TEAL, RED))
        yaw = TURN[facing]
        b.box([x + ox * 1.5, y + 3.6, z + oz * 1.5], [6.4, 0.25, 3.4], colour, r=[0.42, yaw, 0.0], collide=False,
              decal="")
        bar(y + 2.6, y + 3.0, 6.4, 2.95, PAPER)
    elif extra < 0.5:
        bar(y - 4.4, y - 3.3, 5.4, 1.1, TERRACOTTA)
        bar(y - 3.3, y - 2.5, 5.0, 0.95, FERN)
        for k in (-1.7, 0.1, 1.6):
            b.box([x + ox * 0.62 + (0.0 if ox else k), y - 2.3, z + oz * 0.62 + (k if ox else 0.0)], [0.8, 0.7, 0.8],
                  rng.choice((RED, "#ff7ab0", YELLOW)), collide=False)


def _tower(c: Course, rng: random.Random) -> None:
    """The office tower's shell: the pile of ledgers it stands on, the outer
    walls with their windows, the great south window and its clock, the
    cornice, the roof ring and the name across the front."""
    b = c.b
    top = ROOF - SLAB
    dx0, dx1, dy0, dy1 = POST_DOOR
    # ---- the pile of ledgers (the top two leave the paternoster's pit open)
    y = 0.0
    for k, (h, dx, dz, w, d) in enumerate(((6.0, -7.0, 0.0, 95.0, 94.0), (5.0, -8.0, 2.0, 94.0, 92.0),
                                           (7.0, 1.0, -1.0, 118.0, 102.0), (5.5, -2.0, 2.0, 108.0, 94.0),
                                           (7.5, 3.0, 0.0, 116.0, 104.0), (6.0, -1.0, -2.0, 104.0, 92.0))):
        _books(b, dx - w / 2.0, dx + w / 2.0, dz - d / 2.0, dz + d / 2.0, y - h, y - 0.02, LEDGERS[k % len(LEDGERS)],
               spine="z+" if k % 2 == 0 else "x-")
        y -= h
    # ---- the walls
    _bx(b, -TX, TX, 0.0, top, -TZ, -TZ + 2.0, CREAM)
    for s in (-1.0, 1.0):
        _bx(b, min(s * TX, s * (TX - 2.0)), max(s * TX, s * (TX - 2.0)), 0.0, top, -TZ + 2.0, TZ - 2.0, CREAM)
    for x0, x1, ya, yb in ((-TX, dx0, 0.0, top), (dx0, -22.0, dy1, top), (-22.0, dx1, dy1, 38.0), (dx0, dx1, 0.0, dy0),
                           (dx1, 22.0, 0.0, 38.0), (22.0, TX, 0.0, top), (-22.0, 22.0, 96.0, top)):
        _bx(b, x0, x1, ya, yb, TZ - 2.0, TZ, CREAM)
    # the frame round the post's way in, and what it says over it
    for x0, x1, ya, yb in ((dx0 - 1.2, dx0, 0.4, dy1 + 1.2), (dx1, dx1 + 1.2, 0.4, dy1 + 1.2), (dx0, dx1, dy1, dy1 + 1.2)):
        _bx(b, x0, x1, ya, yb, TZ, TZ + 0.8, BRASS, collide=False, material="metal")
    _sign(b, (dx0 + dx1) / 2.0, dy1 + 3.4, TZ, 13.0, 3.0, "z+", "POST ONLY", RED, PAPER)
    # ---- the base: rusticated courses, barred windows glowing green
    for ya in (5.4, 11.4, 17.4):
        _bx(b, -TX - 0.35, TX + 0.35, ya, ya + 0.7, -TZ - 0.35, -TZ, CREAM_3, collide=False)
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * TX, s * (TX + 0.35)))
            _bx(b, x0, x1, ya, ya + 0.7, -TZ, TZ, CREAM_3, collide=False)
            x0, x1 = sorted((s * (TX + 0.35), dx1 + 1.3 if s > 0 else dx0 - 1.3))
            _bx(b, x0, x1, ya, ya + 0.7, TZ, TZ + 0.35, CREAM_3, collide=False)
    for facing, us in (("z-", (-44.0, -24.0, 0.0, 24.0, 44.0)), ("x-", (-32.0, -10.0, 14.0, 34.0)),
                       ("x+", (-32.0, -14.0, 14.0, 32.0)), ("z+", (-44.0, -4.0, 14.0, 32.0, 48.0))):
        ox, oz = OUT[facing]
        for u in us:
            x, z = (ox * TX, u) if ox else (u, oz * TZ)
            _board(b, x, 14.7, z, 7.0, 4.4, facing, "#1c5a48", depth=0.3)
            _board(b, x, 14.7, z, 6.0, 3.4, facing, "#7ef0b8", depth=0.42, material="neon")
            for j in range(4):
                off = -2.25 + j * 1.5
                b.box([x + ox * 0.5 + (0.0 if ox else off), 14.7, z + oz * 0.5 + (off if ox else 0.0)], [0.24, 4.2, 0.24],
                      BRASS_2, collide=False, material="metal")
    # ---- a string course at every floor, pilasters between the bays
    for k, ya in enumerate((23.4,) + tuple(f[0] for f in FLOORS)):
        colour = BRASS if k == 0 else MINT_2
        kw = {"material": "metal"} if k == 0 else {}
        if ya != WEST_Y:                               # (the window ledge is this floor's, on the north)
            _bx(b, -TX - 0.6, TX + 0.6, ya - 1.2, ya - 0.1, -TZ - 0.6, -TZ, colour, collide=False, **kw)
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * TX, s * (TX + 0.6)))
            _bx(b, x0, x1, ya - 1.2, ya - 0.1, -TZ, TZ, colour, collide=False, **kw)
            x0, x1 = sorted((s * (TX + 0.6), s * 23.0))
            _bx(b, x0, x1, ya - 1.2, ya - 0.1, TZ, TZ + 0.6, colour, collide=False, **kw)
    _bx(b, -23.0, 23.0, 22.2, 23.3, TZ, TZ + 0.6, BRASS, collide=False, material="metal")
    for k in range(14):
        x = -TX + k * 2.0 * TX / 13.0
        x0, x1 = max(-TX - 0.4, x - 0.8), min(TX + 0.4, x + 0.8)
        _bx(b, x0, x1, 24.0, WEST_Y - SLAB, -TZ - 0.95, -TZ, CREAM_2, collide=False)
        _bx(b, x0, x1, WEST_Y + 12.6, top - 1.6, -TZ - 0.95, -TZ, CREAM_2, collide=False)
    for s in (-1.0, 1.0):
        for k in range(12):
            z = -TZ + k * 2.0 * TZ / 11.0
            x0, x1 = sorted((s * TX, s * (TX + 0.95)))
            _bx(b, x0, x1, 24.0, top - 1.6, max(-TZ + 0.05, z - 0.8), min(TZ - 0.05, z + 0.8), CREAM_2, collide=False)
        for k in range(1, 5):
            x = s * (22.0 + k * (TX - 22.0) / 4.0)
            _bx(b, max(x - 0.8, -TX - 0.4), min(x + 0.8, TX + 0.4), 24.0, top - 1.6, TZ, TZ + 0.95, CREAM_2,
                collide=False)
    # ---- the windows
    for f in (24.0,) + tuple(f[0] for f in FLOORS):
        for u in NORTH_BAYS:
            if f != WEST_Y or u not in CASEMENTS:
                _window(b, "z-", u, f, rng, plain=f == WEST_Y)
        for u in SIDE_BAYS:
            _window(b, "x-", u, f, rng)
            _window(b, "x+", u, f, rng)
        for u in SOUTH_BAYS:
            _window(b, "z+", u, f, rng)
    # ---- the great south window: glass between brass bars, stepped in at
    # its top corners, and the clock hung in the middle of it
    _bx(b, -22.0, 22.0, 38.0, 96.0, TZ - 1.2, TZ - 0.9, GLASS, material="glass", alpha=0.2)
    for x in (-21.6, -11.0, 0.0, 11.0, 21.6):
        _bx(b, x - 0.4, x + 0.4, 38.0, 96.0, TZ - 1.6, TZ - 0.5, BRASS, material="metal")
    for ya in (38.0, 54.0, 69.0, 84.0, 95.2):
        _bx(b, -22.0, 22.0, ya, ya + 0.8, TZ - 1.5, TZ - 0.6, BRASS, material="metal")
    for s in (-1.0, 1.0):
        for x0, x1, ya in ((16.0, 22.0, 84.8), (10.0, 16.0, 90.4)):
            a0, a1 = sorted((s * x0, s * x1))
            _bx(b, a0, a1, ya, 96.0, TZ - 1.8, TZ - 0.2, CREAM_2)
            _bx(b, a0, a1, ya - 0.5, ya, TZ - 1.8, TZ - 0.1, BRASS, collide=False, material="metal")
        a0, a1 = sorted((s * 22.0, s * 23.6))
        _bx(b, a0, a1, 36.4, 97.0, TZ, TZ + 1.3, MARBLE, collide=False)
    _bx(b, -23.6, 23.6, 35.0, 36.4, TZ, TZ + 1.6, MARBLE, collide=False)
    _bx(b, -22.0, 22.0, 36.4, 38.0, TZ, TZ + 1.0, MINT_2, collide=False)
    cy, cz = 79.0, TZ + 0.5
    b.cyl([0.0, cy, cz - 0.2], [23.0, 0.3, 23.0], "#fffbe8", r=[math.pi / 2.0, 0.0, 0.0], collide=False,
          material="glass", alpha=0.62)
    b.add("torus", [0.0, cy, cz], [26.0, 2.2, 26.0], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for x0, x1, ya, yb in ((-0.25, 0.25, cy - 12.0, cy + 12.0), (-12.0, 12.0, cy - 0.25, cy + 0.25)):
        _bx(b, x0, x1, ya, yb, cz - 0.55, cz + 0.15, BRASS_2, collide=False, material="metal")
    for k in range(12):
        a = k / 12.0 * math.tau
        big = k % 3 == 0
        for zz in (cz + 0.2, cz - 0.6):                  # the numerals, to read from outside and in
            b.box([math.sin(a) * 9.2, cy + math.cos(a) * 9.2, zz], [1.5 if big else 0.8, 3.0 if big else 2.2, 0.3], INK,
                  r=[0.0, 0.0, -a], collide=False)
    b.rig("ministry_bigclock", 0.0, cy, cz + 0.6, r=9.0)
    # ---- the cornice, the roof ring, the parapet and the name on the front
    _bx(b, -TX - 1.2, TX + 1.2, top - 1.5, top, -TZ - 1.2, -TZ, MINT_2, collide=False)
    _bx(b, -TX - 1.2, TX + 1.2, top - 1.5, top, TZ, TZ + 1.4, MINT_2, collide=False)
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * TX, s * (TX + 1.2)))
        _bx(b, x0, x1, top - 1.5, top, -TZ, TZ, MINT_2, collide=False)
    ex, ez = TX + 2.0, TZ + 2.0
    for x0, x1, z0, z1 in ((-ex, ex, VZ, ez), (-ex, ex, -ez, -VZ), (-ex, -VX, -VZ, VZ), (VX, ex, -VZ, VZ)):
        _bx(b, x0, x1, top, ROOF, z0, z1, MARBLE, studs=True)
    _bx(b, -ex, ex, ROOF, ROOF + 3.2, -ez, -ez + 1.4, CREAM)
    _bx(b, -ex - 0.2, ex + 0.2, ROOF + 3.2, ROOF + 3.7, -ez - 0.2, -ez + 1.6, BRASS, material="metal")
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * ex, s * (ex - 1.4)))
        _bx(b, x0, x1, ROOF, ROOF + 3.2, -ez + 1.4, ez - 1.6, CREAM)
        x0, x1 = sorted((s * (ex + 0.2), s * (ex - 1.6)))
        _bx(b, x0, x1, ROOF + 3.2, ROOF + 3.7, -ez + 1.6, ez - 1.8, BRASS, material="metal")
    _bx(b, -ex, ex, ROOF, ROOF + 8.6, ez - 1.6, ez, CREAM)
    _bx(b, -ex - 0.2, ex + 0.2, ROOF + 8.6, ROOF + 9.2, ez - 1.8, ez + 0.2, BRASS, material="metal")
    letters(b, 0.0, ROOF + 4.4, ez, "MINISTRY OF PAPERWORK", 5.8, RED, PAPER, facing="z+", depth=0.5, pitch=5.3)
    # the same, small, for whoever arrives by the west
    _sign(b, -ex, ROOF + 1.6, 0.0, 42.0, 2.6, "x-", "MINISTRY OF PAPERWORK (REAR)", RED, PAPER)


# ============================================================ inside the tower
def _slab(b: ArenaArea, y: float, t: float, colour: str, ring: bool = True, **kw: Any) -> None:
    """A floor of the tower, wall to wall, with the light-well left open (or
    not) and the hole the paternoster comes up through."""
    ix, iz = TX - 2.0, TZ - 2.0
    hx, hz = LIFT_X - 4.6, LIFT_Z + 5.6
    if ring:
        _bx(b, -ix, ix, y - t, y, VZ, iz, colour, studs=True, **kw)
        _bx(b, -ix, ix, y - t, y, -iz, -VZ, colour, studs=True, **kw)
        _bx(b, -ix, -VX, y - t, y, -VZ, VZ, colour, studs=True, **kw)
        _bx(b, VX, hx, y - t, y, -VZ, VZ, colour, studs=True, **kw)
        _bx(b, hx, ix, y - t, y, hz, VZ, colour, studs=True, **kw)
        _bx(b, hx, ix, y - t, y, -VZ, -hz, colour, studs=True, **kw)
    else:
        _bx(b, -ix, hx, y - t, y, -iz, iz, colour, studs=True, **kw)
        _bx(b, hx, ix, y - t, y, hz, iz, colour, studs=True, **kw)
        _bx(b, hx, ix, y - t, y, -iz, -hz, colour, studs=True, **kw)


def _desk_row(c: Course, y: float, facing: str, u0: float, v: float, n: int, rng: random.Random,
              pitch: float = 8.4, people: bool = True) -> None:
    """A row of ``n`` clerks' places at one long desk: the first at ``u0``
    along the row, the desk's middle at ``v`` across it, everybody looking
    ``facing``.  A lamp, two trays and a stool each; the clerks are a rig."""
    b = c.b
    ox, oz = OUT[facing]
    length = (n - 1) * pitch + 6.6
    mid = u0 + (n - 1) * pitch / 2.0

    def put(u: float, dv: float, yy: float, su: float, sy: float, sv: float, colour: str, **kw: Any) -> None:
        """A box ``su`` along the row, ``sv`` across it, ``dv`` ahead of the
        desk's middle."""
        if oz:
            b.box([u, yy, v + oz * dv], [su, sy, sv], colour, **kw)
        else:
            b.box([v + ox * dv, yy, u], [sv, sy, su], colour, **kw)
    put(mid, 0.0, y + 2.9, length, 0.36, 2.9, WOOD, collide=True)
    put(mid, 1.2, y + 1.36, length - 0.6, 2.72, 0.3, WOOD_2, collide=True)
    put(mid, 1.38, y + 2.3, length - 1.6, 0.3, 0.1, BRASS, collide=False, material="metal")
    for k in range(n + 1):
        e = mid - length / 2.0 + 0.3 + k * (length - 0.6) / n
        put(e, -0.12, y + 1.36, 0.36, 2.72, 2.2, WOOD_2, collide=True)
    for k in range(n):
        u = u0 + k * pitch
        side = 1.0 if (k + int(v)) % 2 else -1.0
        put(u + side * 2.2, 0.55, y + 3.2, 1.5, 0.24, 1.2, BRASS_2, collide=False, material="metal")
        put(u + side * 2.2, 0.55, y + 3.32 + 0.25, 1.24, 0.5 + rng.random() * 0.9, 1.0, PAPER, collide=False)
        put(u - side * 2.3, 0.62, y + 3.08 + 0.7, 0.18, 1.4, 0.18, BRASS, collide=False, material="metal")
        put(u - side * 2.3, 0.5, y + 4.6, 1.6, 0.44, 0.9, "#38c078", collide=False, material="neon")
        put(u, -2.7, y + 1.0, 1.5, 0.3, 1.4, RED_2, collide=True)
        put(u, -2.7, y + 0.43, 0.5, 0.86, 0.5, STEEL_2, collide=True, material="metal")
    if people:
        at = (u0, v - oz * 2.7) if oz else (v - ox * 2.7, u0)
        # (they sit on the stools, the row running to the rig's +u)
        b.rig("ministry_clerks", at[0], y, at[1], yaw=TURN[facing], n=n, pitch=pitch, dir=[1, 0] if oz else [0, 1],
              seed=round(rng.random() * 50.0, 2), floor=round(y))


def _light_well(c: Course, rng: random.Random) -> None:
    """The floors round the light-well: Accounts, Claims, Permits and
    Appeals, their balustrades and pillars, the rows of clerks who all stamp
    on the same beat, and the drift of returned mail at the bottom."""
    b = c.b
    ix, iz = TX - 2.0, TZ - 2.0
    _slab(b, 24.0, 2.0, CREAM_2, ring=False)
    for y, accent, _ in FLOORS:
        _slab(b, y, SLAB, CREAM_2)
        # the edge of the floor in its own colour
        for x0, x1, z0, z1 in ((-VX, VX, VZ - 0.35, VZ), (-VX, VX, -VZ, -VZ + 0.35), (-VX, -VX + 0.35, -VZ + 0.35, VZ - 0.35),
                               (VX - 0.35, VX, -VZ + 0.35, VZ - 0.35)):
            _bx(b, x0, x1, y - 2.4, y - 0.08, z0, z1, accent, collide=False)
        # the runner down the middle of each side
        _bx(b, -ix + 2.0, ix - 2.0, y, y + 0.06, -iz + 1.2, -iz + 2.6, accent, collide=False)
        _bx(b, -ix + 1.2, -ix + 2.6, y, y + 0.06, -VZ, VZ, accent, collide=False)
    # ---- pillars, from the mail room to the roof
    for x in (-VX, VX):
        for z in (-VZ, VZ):
            sx, sz = (1.0 if x > 0 else -1.0), (1.0 if z > 0 else -1.0)
            x0, x1 = sorted((x + sx * 0.12, x + sx * 2.5))
            z0, z1 = sorted((z + sz * 0.12, z + sz * 2.5))
            _bx(b, x0, x1, 24.0, ROOF - SLAB, z0, z1, MARBLE)
            for y in (24.0,) + tuple(f[0] for f in FLOORS):
                _bx(b, x0 - 0.3, x1 + 0.3, y, y + 0.9, z0 - 0.3, z1 + 0.3, BRASS, material="metal")
                _bx(b, x0 - 0.3, x1 + 0.3, y + 11.6, y + 12.4, z0 - 0.3, z1 + 0.3, BRASS, material="metal")
    for x in (-18.0, 18.0):
        for sz in (-1.0, 1.0):
            z0, z1 = sorted((sz * (VZ + 0.12), sz * (VZ + 1.7)))
            _bx(b, x - 0.8, x + 0.8, 24.0, ROOF - SLAB, z0, z1, MARBLE)
            for y in (24.0,) + tuple(f[0] for f in FLOORS):
                _bx(b, x - 1.05, x + 1.05, y + 11.8, y + 12.5, z0 - 0.25, z1 + 0.25, BRASS, material="metal")
    for x, c1 in ((-18.0, RED), (18.0, TEAL)):
        b.rig("ministry_banner", x, 97.0, -VZ + 0.3, w=3.4, h=24.0, c=c1, seed=x)
        b.rig("ministry_banner", x, 66.6, -VZ + 0.3, w=3.4, h=11.0, c=YELLOW if x < 0 else RED, seed=x + 1.0)
    # ---- the small post: glass tubes up its corners, capsules going by
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x, z = sx * (VX - 1.3), sz * (VZ - 1.3)
            b.cyl([x, 62.4, z], [1.7, 72.4, 1.7], GLASS, collide=False, material="glass", alpha=0.26)
            for k in range(14):
                b.cyl([x, 28.4 + k * 5.2, z], [2.2, 0.5, 2.2], BRASS if k % 3 else RED, collide=False, material="metal")
            for y in (40.0, 55.0, 70.0, 85.0):
                x0, x1 = sorted((x, sx * VX))
                _bx(b, x0, x1, y - 1.2, y - 0.8, z - 0.25, z + 0.25, BRASS_2, collide=False, material="metal")
    b.rig("ministry_smallpost", 0.0, 27.0, 0.0, dx=VX - 1.3, dz=VZ - 1.3, h=70.0)
    # ---- the balustrades (Permits' is open at the air mail desk)
    for y, _, _ in FLOORS:
        dock = y == 70.0
        for sz in (-1.0, 1.0):
            z = sz * (VZ + 0.45)
            spans = [(-VX + 0.15, -18.85), (-17.15, 17.15), (18.85, VX - 0.15)]
            if dock and sz > 0:
                spans = [(-VX + 0.15, -18.85), (-17.15, -3.0), (15.0, 17.15), (18.85, VX - 0.15)]
            for x0, x1 in spans:
                _rail(b, x0, z, x1, z, y)
        for sx in (-1.0, 1.0):
            x = sx * (VX + 0.45)
            _rail(b, x, -VZ - 0.15, x, VZ + 0.15, y)
    # ---- the walls inside: a teal dado, a brass line, windows on the sky
    for y in (24.0,) + tuple(f[0] for f in FLOORS):
        for facing, u0, u1, at in (("z+", -ix, ix, -iz), ("x+", -iz, iz, -ix)):
            ox, oz = OUT[facing]
            x, z = ((at, (u0 + u1) / 2.0) if ox else ((u0 + u1) / 2.0, at))
            _board(b, x, y + 1.8, z, u1 - u0 - 0.6, 3.6, facing, TEAL, depth=0.22)
            _board(b, x, y + 3.75, z, u1 - u0 - 0.6, 0.3, facing, BRASS, depth=0.36, material="metal")
        for s in (-1.0, 1.0):
            _board(b, s * 38.0, y + 1.8, iz, 31.0, 3.6, "z-", TEAL, depth=0.22)
            _board(b, s * 38.0, y + 3.75, iz, 31.0, 0.3, "z-", BRASS, depth=0.36, material="metal")
        # (either side of the paternoster, too: cabinets along the wall there,
        # and somebody's poster)
        cage = LIFT_Z + 6.2
        for k, (za, zb) in enumerate(((cage, iz), (-iz, -cage))):
            _board(b, ix, y + 1.8, (za + zb) / 2.0, zb - za - 0.6, 3.6, "x-", TEAL, depth=0.22)
            _board(b, ix, y + 3.75, (za + zb) / 2.0, zb - za - 0.6, 0.3, "x-", BRASS, depth=0.36, material="metal")
            for j, u in enumerate((za + 6.0, za + 16.8, za + 27.6)):
                _all_over(_bx(b, ix - 2.3, ix - 0.25, y, y + 6.6, u - 3.2, u + 3.2, (MINT_2, TEAL, RED)[(k + j + int(y)) % 3],
                              decal="ministry_drawers"))
                _bx(b, ix - 2.5, ix - 0.25, y + 6.6, y + 7.0, u - 3.4, u + 3.4, BRASS, material="metal")
            _board(b, ix, y + 9.8, za + 11.4, 4.2, 5.6, "x-", BRASS, depth=0.2, material="metal")
            _board(b, ix, y + 9.8, za + 11.4, 3.6, 5.0, "x-", CREAM, "ministry_poster%d" % (1 + (k + int(y)) % 3), depth=0.3)
            _board(b, ix, y + 9.8, za + 22.2, 5.4, 5.6, "x-", SKYBLUE, "ministry_sky", depth=0.25)
        for u in NORTH_BAYS[::2]:
            _board(b, u, y + 8.4, -iz, 5.6, 7.4, "z+", SKYBLUE, "ministry_sky", depth=0.25)
        for u in SIDE_BAYS[1::2]:
            _board(b, -ix, y + 8.4, u, 5.6, 7.4, "x+", SKYBLUE, "ministry_sky", depth=0.25)
        for u in (-46.0, 46.0):
            _board(b, u, y + 8.4, iz, 5.6, 7.4, "z-", SKYBLUE, "ministry_sky", depth=0.25)
    # ---- the clerks: two rows a side, the back one on a step, all of them
    # looking into the light-well (Permits keeps its south side for the tea)
    n, u0 = 12, -46.2
    for y, accent, name in FLOORS:
        for sz, facing in ((-1.0, "z+"), (1.0, "z-")):
            if y == 70.0 and sz > 0:
                continue
            _desk_row(c, y, facing, u0, sz * 33.2, n, rng)
            z0, z1 = sorted((sz * 37.6, sz * 43.2))
            _bx(b, -51.4, 51.4, y, y + 1.0, z0, z1, MINT, studs=True)
            _desk_row(c, y + 1.0, facing, u0, sz * 39.4, n, rng)
        _desk_row(c, y, "x+", -21.0, -41.2, 6, rng)
        _bx(b, -51.2, -45.6, y, y + 1.0, -25.0, 25.0, MINT, studs=True)
        _desk_row(c, y + 1.0, "x+", -21.0, -47.4, 6, rng)
        _hung(b, 0.0, y + 10.8, -VZ + 0.0, 15.0, 2.2, "x", name, y + 13.6, bg=INK if accent == YELLOW else RED)
        b.rig("ministry_fans", 0.0, y + 13.6, -37.0, n=4, pitch=24.0, dir=[1, 0])
        b.rig("ministry_fans", -45.0, y + 13.6, 0.0, n=2, pitch=26.0, dir=[0, 1])
    # ---- the drift of returned mail at the bottom, in its basket
    for x0, x1, z0, z1 in ((-VX, VX, VZ - 1.0, VZ), (-VX, VX, -VZ, -VZ + 1.0), (-VX, -VX + 1.0, -VZ + 1.0, VZ - 1.0),
                           (VX - 1.0, VX, -VZ + 1.0, VZ - 1.0)):
        _bx(b, x0, x1, 24.0, 27.4, z0, z1, RED)
        _bx(b, x0 - 0.15, x1 + 0.15, 27.4, 27.9, z0 - 0.15, z1 + 0.15, BRASS, material="metal")
    for ring, (rx, rz, h) in enumerate(((33.0, 25.0, 0.9), (27.0, 20.0, 2.0), (20.0, 14.0, 3.0), (12.0, 8.0, 3.9))):
        _all_over(_bx(b, -rx, rx, 24.0, 24.0 + h, -rz, rz, PAPER, decal="ministry_ream"))
    for k in range(84):
        a, f = rng.uniform(0.0, math.tau), math.sqrt(rng.random())
        x, z = math.cos(a) * f * 32.0, math.sin(a) * f * 24.0
        h = 24.9 + (1.1 if abs(x) < 27 and abs(z) < 20 else 0.0) + (1.0 if abs(x) < 20 and abs(z) < 14 else 0.0) + \
            (0.9 if abs(x) < 12 and abs(z) < 8 else 0.0)
        b.box([x, h + 0.14 + (k % 5) * 0.05, z], [4.4, 3.0, 0.16], rng.choice((PAPER, PAPER, CREAM, PINKISH, YELLOW, SKYBLUE)),
              r=[-math.pi / 2.0 + rng.uniform(-0.16, 0.16), rng.uniform(0.0, math.tau), 0.0], decal="ministry_envelope",
              collide=False)
    for facing, x, z in (("z+", 0.0, -VZ + 1.0), ("z-", 0.0, VZ - 1.0)):
        _sign(b, x, 26.0, z, 20.0, 2.2, facing, "RETURN TO SENDER", RED, PAPER)
    c.machine("ministry_return", zones=[_placed(b, -VX + 1.0, VX - 1.0, 23.0, 30.0, -VZ + 1.0, VZ - 1.0)], e="returned")
    # the mail room round it: pigeonholes along the north wall and the west
    for x in range(-48, 49, 12):
        _all_over(_bx(b, x - 5.0, x + 5.0, 24.0, 35.0, -45.8, -43.4, WOOD, decal="ministry_pigeonholes"))
    for z in range(-30, 31, 12):
        _all_over(_bx(b, -53.8, -51.4, 24.0, 35.0, z - 5.0, z + 5.0, WOOD, decal="ministry_pigeonholes"))
    b.rig("ministry_sorters", 0.0, 24.0, -40.6, n=7, pitch=13.5, seed=2.0)


def _xz(b: ArenaArea, pts: Sequence[Sequence[float]]) -> list:
    """(x, z) places as a rig reads them: where they are on the map."""
    out = []
    for x, z in pts:
        q = b.at(x, 0.0, z)
        out.append([q[0], q[2]])
    return out


def _placed(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> list:
    """A box as the rules read it: its corners placed on the map."""
    lo, hi = b.at(x0, y0, z0), b.at(x1, y1, z1)
    return [lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]]


def _paternoster_shaft(c: Course) -> None:
    """What the paternoster runs in: the partition between the way up and the
    way down, the cage over the way down (closed since 1974), a wall with a
    doorway in it for the way up at every floor, and the machine room."""
    b = c.b
    x0, x1 = LIFT_X - 4.6, TX - 2.0
    zz = LIFT_Z + 5.6
    _bx(b, x0, x1, 0.0, 82.0, -0.9, 0.9, TEAL_2)
    levels = (2.0, 24.0) + tuple(f[0] for f in FLOORS)
    for k, y in enumerate(levels):
        ceiling = (22.0,) + tuple(f[0] - SLAB for f in FLOORS) + (ROOF - SLAB,)
        head = ceiling[k]
        machine = y == 85.0
        # the side walls, and the wall over the doorway
        for s in (-1.0, 1.0):
            z0, z1 = sorted((s * zz, s * (zz + 0.6)))
            _bx(b, x0, x1, y, head, z0, z1, CREAM)
        if machine:
            _bx(b, x0, x0 + 0.5, y, head, -zz, zz, TEAL_2)
            _sign(b, x0, y + 8.6, 0.0, 14.0, 2.6, "x-", "MACHINE ROOM: MIND YOUR HEAD", INK, YELLOW)
            b.rig("ministry_wheel", x0 - 0.3, y + 4.4, 0.0, yaw=-math.pi / 2.0, r=3.2)
            continue
        _bx(b, x0, x0 + 0.5, y + 12.2 if head - y > 13.0 else y + 11.4, head, 0.9, zz, TEAL_2)
        for z in (0.9, zz - 0.5):
            _bx(b, x0 - 0.3, x0 + 0.2, y, y + 12.2 if head - y > 13.0 else y + 11.4, z, z + 0.5, BRASS, material="metal")
        # the way down: a brass cage, and a notice
        _bx(b, x0, x0 + 0.3, y, head, -zz, -0.9, GLASS, material="glass", alpha=0.16)
        for j in range(6):
            z = -zz + 0.9 + j * (zz - 2.4) / 5.0
            _bx(b, x0 - 0.16, x0 + 0.4, y, head, z - 0.12, z + 0.12, BRASS_2, collide=False, material="metal")
        for ya in (y + 4.0, y + 9.6):
            _bx(b, x0 - 0.2, x0 + 0.44, ya, ya + 0.4, -zz, -0.9, BRASS, collide=False, material="metal")
        _sign(b, x0 - 0.2, y + 7.4, -zz / 2.0 - 0.4, 6.6, 2.4, "x-", "DOWN: OUT OF ORDER SINCE 1974", PAPER, RED)
        _sign(b, x0, y + 13.0 if head - y > 13.8 else head - 0.9, zz / 2.0 + 0.4, 7.0, 1.0 if head - y < 14.4 else 1.6, "x-",
              "DO NOT RIDE OVER THE TOP", YELLOW, INK)
    # a board across the landing at every floor, for whoever is coming up in it
    for y, words in ((24.0, "FLOOR 0: MAIL ROOM"), (40.0, "1: ACCOUNTS. KEEP GOING"), (55.0, "2: CLAIMS. NEARLY"), (70.0, "3: PERMITS. GET OFF")):
        here = y == 70.0
        _hung(b, 38.6, y + 9.4, LIFT_Z, 10.0, 2.2, "z", words, y + 13.6 if y > 24.0 else 38.6, bg=RED if here else CREAM, fg=PAPER if here else INK)
    _hung(b, 38.6, 13.0, LIFT_Z, 9.0, 2.2, "z", "GOING UP", 21.4, bg=RED)
    # the guide rails the cabins run on
    for z in (-LIFT_Z - 3.0, -LIFT_Z + 3.0, LIFT_Z - 3.0, LIFT_Z + 3.0):
        _bx(b, x1 - 0.9, x1 - 0.3, 0.0, 97.0, z - 0.3, z + 0.3, BRASS_2, material="metal")


def _archives(c: Course, rng: random.Random) -> None:
    """The Archives, in the cellar: shelving to the ceiling on both sides of
    a long aisle, three rows of it on rails that roll shut and open again,
    green lamps on long flexes, mist round your knees and a snail with the
    post."""
    b = c.b
    ix, iz = TX - 2.0, TZ - 2.0
    _slab(b, 2.0, 2.0, "#5a6a80", ring=False)
    _bx(b, -34.0, 41.0, 2.0, 2.07, 1.0, 13.0, RED_2, collide=False)
    for z in (0.7, 13.0):
        _bx(b, -34.0, 41.0, 2.0, 2.1, z, z + 0.3, BRASS, collide=False, material="metal")
    # ---- the standing shelves, end on to the aisle
    for k in range(10):
        x = -50.0 + k * 9.6
        if x < 42.0 and all(abs(x - q) > 4.0 for q in ROLLING):
            for j, (z0, z1) in enumerate(((-45.6, -37.6), (-37.6, -29.6), (-29.6, -21.6))):
                _all_over(_bx(b, x - 1.8, x + 1.8, 2.0, 18.0, z0, z1, "#7a5a3a",
                              decal="ministry_shelf%d" % (1 + (k + j) % 3)))
            _bx(b, x - 2.1, x + 2.1, 2.0, 18.6, -21.6, -21.0, TEAL_2)
            _sign(b, x, 12.4, -21.0, 3.2, 1.8, "z+", ("1804-11", "1812-19", "1820-27", "1828", "1828 (CONT.)",
                                                      "1829-36", "LOST", "LOST (FOUND)", "MISC.", "MISC. 2")[k], PAPER, INK)
            b.rig("ministry_crank", x, 7.0, -20.9, r=1.5, seed=k * 1.0)
    for k, x in enumerate((-50.0, -40.4, -2.0, 15.6, 34.0, 43.0)):
        _all_over(_bx(b, x - 1.8, x + 1.8, 2.0, 18.0, 36.0, 45.6, "#7a5a3a", decal="ministry_shelf%d" % (1 + k % 3)))
        _bx(b, x - 2.1, x + 2.1, 2.0, 18.6, 35.4, 36.0, TEAL_2)
    # ---- the three rolling rows: their rails, and the cases they roll into
    for x in ROLLING:
        for dx in (-1.6, 1.6):
            _bx(b, x + dx - 0.18, x + dx + 0.18, 2.0, 2.16, -21.0, 35.4, STEEL, collide=False, material="metal")
        _bx(b, x - 3.0, x + 3.0, 2.0, 19.0, -35.0, -20.0, TEAL_2)
        _bx(b, x - 3.0, x + 3.0, 2.0, 19.0, 34.0, iz, TEAL_2)
        _sign(b, x, 14.0, -20.0, 5.0, 2.2, "z+", "SHUT THE SHELF", YELLOW, INK)
    # ---- the lamps
    for x in (-44.0, -26.0, -1.0, 17.0, 36.0):
        for z in (-14.0, 7.0, 28.0):
            b.box([x, 19.2, z], [0.16, 5.6, 0.16], INK_2, collide=False)
            b.cone([x, 16.0, z], [4.6, 1.8, 4.6], TEAL, collide=False)
            b.box([x, 15.0, z], [1.5, 0.5, 1.5], LAMP, collide=False, material="neon")
    for x0, x1 in ((-52.0, -24.0), (-18.0, 10.0), (16.0, 42.0)):
        _bx(b, x0, x1, 21.4, 22.0, -iz, iz, "#9fb4cc", collide=False)
        for zz in (-15.5, -1.0, 13.0, 29.0):
            _bx(b, x0 + 1.5, x1 - 1.5, 21.1, 21.4, zz - 0.35, zz + 0.35, "#dffcff", collide=False, material="neon")
    # ---- the archivist's corner, west: a desk under a mountain, a cobweb
    _bx(b, -52.0, -45.0, 2.0, 5.0, 18.0, 24.0, WOOD)
    _bx(b, -52.3, -44.7, 5.0, 5.4, 17.7, 24.3, WOOD_2)
    for k, (dx, dz, h) in enumerate(((-1.8, -1.6, 4.0), (1.6, 1.4, 6.0), (-1.4, 1.8, 2.6))):
        _stack(b, -48.5 + dx, 21.0 + dz, 2.6, 2.2, 5.4 + h, 5.4, rng, loose=0.12)
    b.rig("ministry_archivist", -42.6, 2.0, 21.0, yaw=math.pi / 2.0)
    b.rig("ministry_mist", 0.0, 2.6, 6.0, w=88.0, d=46.0, n=14)
    b.rig("ministry_snail", -36.0, 2.1, 24.0, w=60.0)
    _sign(b, -ix, 14.0, 6.0, 16.0, 4.0, "x+", "ARCHIVES. SHHH.", TEAL_2, LAMP)
    _sign(b, 24.0, 19.0, -iz, 26.0, 2.0, "z+", "NOTHING HAS EVER BEEN THROWN AWAY", TEAL_2, LAMP)



# ================================================================ Reception
def _rope(b: ArenaArea, pts: Sequence[Tuple[float, float]], y: float, pitch: float = 5.6) -> None:
    """Brass posts and red rope along a line of (x, z) corners, the posts
    ``pitch`` or so apart."""
    posts = []
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        n = max(1, int(round(math.hypot(xb - xa, zb - za) / pitch)))
        posts += [(xa + (xb - xa) * k / n, za + (zb - za) * k / n) for k in range(n)]
    posts.append(tuple(pts[-1]))
    for x, z in posts:
        b.box([x, y + 0.15, z], [1.3, 0.3, 1.3], BRASS_2, material="metal")
        b.box([x, y + 1.7, z], [0.4, 2.8, 0.4], BRASS, material="metal")
        b.box([x, y + 3.25, z], [0.8, 0.5, 0.8], BRASS, material="metal")
    for (xa, za), (xb, zb) in zip(posts, posts[1:]):
        dx, dz = abs(xb - xa), abs(zb - za)
        b.box([(xa + xb) / 2.0, y + 2.5, (za + zb) / 2.0], [max(0.3, dx - 0.4), 0.36, max(0.3, dz - 0.4)], RED)


def _reception(c: Course, rng: random.Random) -> None:
    """Reception, Floor 0: a marble hall that ends in blue sky.  Columns down
    both sides, the revolving door nobody has got out of, two counters
    (both shut), a queue of seventy who have not moved since the spring, the
    board that says NOW SERVING 3, and the door marked COMPLAINTS."""
    b = c.b
    (x0, x1), (z0, z1) = HALL_X, HALL_Z
    y = 24.0
    sx0, sx1, sz0, sz1 = -169.0, -147.0, 87.0, 121.0          # the start deck
    c.start(-158.0, y, 104.0, math.pi / 2.0, width=34.0, depth=22.0)
    f = y - 0.1
    for a0, a1, d0, d1 in ((x0, sx0 - 0.2, z0, z1), (sx0 - 0.2, sx1, z0, sz0 - 0.2), (sx0 - 0.2, sx1, sz1 + 0.2, z1),
                           (sx1, x1, z0, z1)):
        _bx(b, a0, a1, f - 1.4, f, d0, d1, MARBLE, studs=True)
    # mint squares let into the marble
    step = 6.2
    for i in range(10):
        for j in range(10):
            tx, tz = x0 + (i + 0.5) * step, z0 - 1.0 + (j + 0.5) * step
            if (i + j) % 2 or tz - 3.0 < z0 or tz + 3.0 > z1:
                continue
            if sx0 - 3.6 < tx < sx1 + 3.2 and sz0 - 3.6 < tz < sz1 + 3.6:
                continue
            _bx(b, tx - 2.8, tx + 2.8, f, f + 0.06, tz - 2.8, tz + 2.8, MINT, collide=False)
    # where it ends: broken squares, one of them already on its way down
    for k, (dz, w, d) in enumerate(((3.0, 3.6, 5.0), (12.0, 2.0, 6.2), (22.0, 4.4, 5.6), (31.0, 1.6, 7.0), (39.0, 3.2, 5.0),
                                    (48.0, 2.4, 6.4), (56.0, 4.0, 5.2))):
        _bx(b, x1, x1 + w, f - 1.4, f - 0.02, z0 + dz - d / 2.0, z0 + dz + d / 2.0, MARBLE if k % 2 else MINT, studs=True)
    # ---- what it stands on: ledgers, going down into the cloud
    ya = f - 1.4
    for k, (h, dx, dz, w, d) in enumerate(((5.0, 1.0, -1.0, 60.0, 58.0), (6.5, -2.0, 1.0, 64.0, 62.0), (5.0, 2.0, 0.0, 58.0, 57.0),
                                           (7.0, -1.0, -2.0, 63.0, 61.0), (6.0, 1.5, 1.5, 59.0, 60.0), (8.0, -1.0, 0.0, 64.0, 63.0),
                                           (8.0, 1.0, 1.0, 60.0, 59.0), (7.0, 0.0, 0.0, 66.0, 64.0))):
        mx, mz = (x0 + x1) / 2.0 + dx, (z0 + z1) / 2.0 + dz
        _books(b, mx - w / 2.0, mx + w / 2.0, mz - d / 2.0, mz + d / 2.0, ya - h, ya - 0.02, LEDGERS[(k * 2 + 1) % len(LEDGERS)],
               spine=("z+", "x+", "z+", "x-")[k % 4])
        ya -= h
    # ---- the colonnades and what they carry
    for z in (z0 + 6.0, z1 - 6.0):
        side = "z+" if z < 104.0 else "z-"
        for k in range(5):
            x = -178.0 + k * 12.5
            b.box([x, f + 0.6, z], [4.2, 1.2, 4.2], CREAM_2)
            b.cyl([x, f + 10.4, z], [3.2, 18.4, 3.2], MARBLE)
            for g in range(3):
                b.cyl([x, f + 1.6 + g * 8.4, z], [3.7, 0.7, 3.7], BRASS, collide=False, material="metal")
            b.box([x, f + 20.2, z], [4.6, 1.2, 4.6], CREAM_2)
        _bx(b, x0, -125.0, f + 20.8, f + 24.0, z - 1.7, z + 1.7, CREAM)
        _bx(b, x0, -124.4, f + 24.0, f + 24.8, z - 2.3, z + 2.3, MINT_2)
        for k in range(11):
            x = -181.0 + k * 5.4
            _bx(b, x - 0.8, x + 0.8, f + 23.2, f + 23.98, (z + 1.7) if side == "z+" else (z - 2.4),
                (z + 2.4) if side == "z+" else (z - 1.7), BRASS, collide=False, material="metal")
        for k, x in enumerate((-171.7, -146.8, -134.4)):
            b.rig("ministry_banner", x, f + 20.6, z, w=5.0, h=9.0, c=RED if k % 2 == 0 else TEAL, seed=k + z * 0.1)
    # beams over the nave: the clocks hang from one, the board from the other
    for x in (-171.0, -140.0):
        _bx(b, x - 1.0, x + 1.0, f + 21.2, f + 23.4, z0 + 7.7, z1 - 7.7, CREAM)
        for z in (88.0, 104.0, 120.0):
            _bx(b, x - 1.2, x + 1.2, f + 21.0, f + 23.6, z - 1.0, z + 1.0, BRASS, collide=False, material="metal")
    # clocks of the world, none of them agreeing
    for k, name in enumerate(("HERE", "THERE", "ELSEWHERE", "NOWHERE")):
        z = 86.0 + k * 12.0
        b.box([-171.0, f + 19.8, z], [0.4, 2.8, 0.4], BRASS_2, collide=False, material="metal")
        b.box([-171.0, f + 15.6, z], [1.0, 6.2, 6.2], INK, collide=False)
        b.rig("ministry_clock", -170.45, f + 15.6, z, yaw=math.pi / 2.0, r=2.7, off=k * 5137.0 + 400.0, rate=(1.0, -1.0, 60.0, 0.0)[k])
        _sign(b, -170.6, f + 12.1, z, 5.8, 1.3, "x+", name, PAPER, INK, frame="")
    # NOW SERVING 3
    b.box([-140.0, f + 16.2, 104.0], [1.4, 6.4, 27.0], INK_2, collide=False)
    b.box([-140.0, f + 16.2, 104.0], [1.0, 7.2, 27.8], BRASS, collide=False, material="metal")
    for z in (94.0, 114.0):
        b.box([-140.0, f + 20.4, z], [0.5, 1.8, 0.5], BRASS_2, collide=False, material="metal")
    b.rig("ministry_ticker", -140.75, f + 16.2, 104.0, yaw=-math.pi / 2.0, w=26.0, h=5.6)
    # ---- the west end: the wall, the seal, the revolving door
    _bx(b, x0 - 2.0, x0, f - 1.4, f + 28.0, z0, z1, CREAM)
    _bx(b, x0 - 2.4, x0 + 0.5, f + 28.0, f + 29.2, z0 - 0.4, z1 + 0.4, BRASS, material="metal")
    _bx(b, x0, x0 + 0.3, f, f + 5.0, z0 + 1.4, z1, TEAL, collide=False)
    _bx(b, x0, x0 + 0.5, f + 5.0, f + 5.5, z0 + 1.4, z1, BRASS, collide=False, material="metal")
    letters(b, x0, f + 24.4, 104.0, "RECEPTION", 4.2, RED, PAPER, facing="x+", depth=0.5)
    _board(b, x0, f + 17.0, 104.0, 9.6, 9.6, "x+", CREAM, "ministry_seal", depth=0.4)
    for z, n in ((82.0, 1), (126.0, 2)):
        _board(b, x0, f + 14.0, z, 7.4, 9.4, "x+", BRASS, depth=0.3, material="metal")
        _board(b, x0, f + 14.0, z, 6.6, 8.6, "x+", CREAM, "ministry_portrait%d" % n, depth=0.45)
    _sign(b, x0, f + 21.0, 82.0, 13.0, 2.2, "x+", "TAKE A TICKET", YELLOW, INK)
    _sign(b, x0, f + 21.0, 126.0, 13.0, 2.2, "x+", "PLEASE WAIT", YELLOW, INK)
    for z in (99.4, 108.6):                                    # the drum of the revolving door
        _bx(b, x0, x0 + 9.0, f, f + 11.0, z - 0.4, z + 0.4, BRASS, material="metal")
    _bx(b, x0, x0 + 9.4, f + 11.0, f + 12.4, 98.6, 109.4, BRASS_2, material="metal")
    _bx(b, x0, x0 + 9.0, f, f + 11.0, 99.8, 108.2, GLASS, material="glass", alpha=0.12)
    b.rig("ministry_revolving", x0 + 4.6, f, 104.0, r=4.0, h=10.6)
    _sign(b, x0 + 9.4, f + 11.7, 104.0, 9.0, 1.1, "x+", "WAY IN (AND IN, AND IN)", RED, PAPER, frame="")
    # ---- the two counters either side of the way out, both shut
    for s, words, notice in ((-1.0, "FORMS TO REQUEST FORMS", "BACK IN 5 YEARS"), (1.0, "INFORMATION: NONE", "WRONG QUEUE")):
        za, zb = sorted((104.0 + s * 10.4, 104.0 + s * 19.0))
        mz = (za + zb) / 2.0
        _bx(b, -133.0, -127.0, f, f + 4.0, za, zb, TEAL)
        _bx(b, -133.6, -126.6, f + 4.0, f + 4.6, za - 0.4, zb + 0.4, MAHOGANY, studs=True)
        _bx(b, -130.4, -130.0, f + 4.6, f + 10.4, za, zb, GLASS, material="glass", alpha=0.3)
        for z in (za + 0.2, mz, zb - 0.2):
            _bx(b, -130.7, -129.7, f + 4.6, f + 10.4, z - 0.3, z + 0.3, BRASS, material="metal")
        _bx(b, -131.6, -128.6, f + 10.4, f + 13.2, za - 0.4, zb + 0.4, CREAM_2)
        _sign(b, -131.6, f + 11.8, mz, 7.8, 1.9, "x-", words, RED, PAPER)
        _sign(b, -130.4, f + 7.4, mz - 2.0, 3.0, 1.8, "x-", notice, PAPER, RED, frame="", depth=0.12)
        _all_over(_bx(b, -126.9, -123.6, f, f + 12.0, za, zb, WOOD, decal="ministry_pigeonholes"))
        # RING FOR SERVICE (go on)
        box = _placed(b, -138.6, -133.4, 0.0, 1.0, mz - 2.4, mz + 4.6)
        c.machine("ministry_bell", rect=box[:2] + box[4:], y=f, p=b.at(-132.5, f + 4.6, mz + 1.6))
        _sign(b, -133.6, f + 4.3, mz + 1.6, 3.4, 0.6, "x-", "RING FOR SERVICE", PAPER, INK, frame="", depth=0.1)
        b.rig("ministry_nodder", -128.6, f + 3.0, mz + 2.0, yaw=-math.pi / 2.0, seed=s + 3.0, bell=1)
    # the clerk asleep under a pyramid of forms at the first of them
    for k in range(5):
        w = 5.2 - k * 1.05
        _all_over(_bx(b, -129.7 - 0.0, -129.7 + min(2.9, w * 0.55), f + 4.6 + k * 0.7, f + 5.3 + k * 0.7, 89.3 - w / 2.0, 89.3 + w / 2.0, PAPER,
                      decal="ministry_ream", collide=False))
    # ---- the queue, and the ropes it stands between
    for s in (-1.0, 1.0):
        za, zb = 104.0 + s * 18.2, 104.0 + s * 21.6
        _rope(b, [(-170.0, zb), (-136.4, zb)], f)
        _rope(b, [(-145.6, za - s * 0.4), (-136.4, za - s * 0.4)], f)
    _rope(b, [(-171.6, 85.6), (-171.6, 99.0)], f)
    _rope(b, [(-171.6, 109.0), (-171.6, 122.4)], f)
    q = [(-135.0, 84.2), (-174.0, 84.2), (-174.0, 97.0), (-177.4, 97.0), (-177.4, 80.0), (-181.0, 80.0), (-181.0, 96.0)]
    b.rig("ministry_queue", -160.0, f, 84.2, line=_xz(b, q), n=31, seed=1.0)
    q2 = [(x, 208.0 - z) for x, z in q]
    b.rig("ministry_queue", -160.0, f, 123.8, line=_xz(b, q2), n=31, seed=2.0)
    for z in (84.2, 123.8):
        _bx(b, -174.8, -135.2, f, f + 5.2, z - 0.7, z + 0.7, CREAM, alpha=0.0)
    for za, zb in ((78.6, 98.0), (110.0, 129.4)):
        _bx(b, -182.0, -174.8, f, f + 5.2, za + 1.0, zb - 0.6, CREAM, alpha=0.0)
    # ---- the north side: a wall with windows, and the door marked COMPLAINTS
    _bx(b, x0, -147.0, f, f + 20.8, z0, z0 + 1.4, CREAM)
    _bx(b, -147.0, -139.0, f + 11.0, f + 20.8, z0, z0 + 1.4, CREAM)
    _bx(b, -139.0, -125.0, f, f + 20.8, z0, z0 + 1.4, CREAM)
    _bx(b, x0 + 0.5, -147.0, f, f + 5.0, z0 + 1.4, z0 + 1.7, TEAL, collide=False)
    _bx(b, -139.0, -125.0, f, f + 5.0, z0 + 1.4, z0 + 1.7, TEAL, collide=False)
    for x in (-176.0, -165.0, -154.0, -132.0):
        _board(b, x, f + 12.0, z0 + 1.4, 6.6, 10.4, "z+", SKYBLUE, "ministry_sky", depth=0.3)
        _board(b, x, f + 12.0, z0, 6.6, 10.4, "z-", SKYBLUE, "ministry_win3", depth=0.3)
    for x in (-147.4, -139.4):
        _bx(b, x, x + 0.8, f, f + 11.4, z0 - 0.3, z0 + 1.8, BRASS, material="metal")
    _bx(b, -146.6, -139.4, f + 10.8, f + 11.8, z0 - 0.3, z0 + 1.8, BRASS, material="metal")
    _sign(b, -143.0, f + 14.0, z0 + 1.4, 9.0, 2.4, "z+", "COMPLAINTS", RED, PAPER)
    _bx(b, -145.0, -141.0, f - 0.8, f - 0.06, z0 - 9.0, z0, WOOD, studs=True)      # (a plank, and then the sky)
    _bx(b, -145.0, -144.0, f - 0.06, f + 3.2, z0 - 9.0, z0 - 8.0, RED)
    _sign(b, -144.5, f + 2.0, z0 - 8.0, 0.9, 1.2, "z+", "POST HERE", PAPER, INK, frame="")
    _sign(b, -129.0, f + 18.4, z0 + 1.4, 6.0, 1.8, "z+", "EXIT (PENDING)", PAPER, RED)
    # ---- the south side: open to the sky, a balustrade, plants, a bench
    _rail(b, x0 + 0.5, z1 - 0.6, -126.0, z1 - 0.6, f, glass=MINT)
    for x in (-171.0, -159.0, -147.0, -134.0):
        _pot(b, x, f, z1 - 3.4, 1.3)
    for x in (-165.0, -140.5):
        _bx(b, x - 3.0, x + 3.0, f + 1.5, f + 2.0, z1 - 4.4, z1 - 2.4, WOOD)
        for dx in (-2.4, 2.4):
            _bx(b, x + dx - 0.25, x + dx + 0.25, f, f + 1.5, z1 - 4.2, z1 - 2.6, INK_2, material="metal")
    # the seal in the floor, on the way out
    _sheet(b, -137.4, f + 0.02, 104.0, 13.0, 13.0, "ministry_seal", yaw=-math.pi / 2.0, colour=CREAM)
    b.rig("ministry_papers", -150.0, f + 26.0, 104.0, r=34.0, n=16, seed=3.0)
    c.node(-150.0, y, 104.0)
    c.node(-123.4, y - 0.1, 104.0, JUMP)
    b.landmark(-158.0, 104.0, "Reception")
    b.landmark(-130.0, 90.0, "the forms counter")
    b.landmark(-143.0, 72.0, "Complaints")


# ================================================================ the stacks
STACKS = ((-111.0, 104.0, 25.6), (-100.4, 97.0, 28.0), (-90.0, 105.0, 30.4))
SIDE_STACKS = ((-101.5, 111.0, 27.6), (-91.0, 92.6, 31.6))


def _stacks(c: Course, rng: random.Random) -> None:
    """The tops of the paper stacks, out of Reception and over to the cliffs:
    three on the line, two for anybody who thinks they know better."""
    b = c.b
    for x, z, top in STACKS:
        _stack(b, x, z, 8.4, 8.4, top, -30.0, rng, cap=PAPER)
        _sheet(b, x, top, z, 6.6, 7.6, "ministry_form%d" % rng.choice((1, 2, 3)), yaw=-math.pi / 2.0 + rng.uniform(-0.12, 0.12))
        c.node(x, top, z, JUMP)
    for x, z, top in SIDE_STACKS:
        _stack(b, x, z, 6.6, 6.6, top, -30.0, rng, cap=YELLOW)
    c.power(-101.5, 27.6, 111.0)
    b.landmark(-101.0, 104.0, "the paper stacks")
    # a pencil stuck through the top of one, a mug left on another
    b.box([-109.0, 27.6, 101.0], [0.7, 6.0, 0.7], YELLOW, r=[0.2, 0.3, 0.25], collide=False)


# ================================================================ the cliffs
def _cliffs(c: Course, rng: random.Random) -> None:
    """The Filing Cliffs: cabinets sixty high, their drawers sliding out as
    steps and in again, a ledge of lost property along their foot and, on top,
    the terrace where the clerks take their lunch (nine to five)."""
    b = c.b
    (x0, x1), (z0, z1) = CLIFF_X, CLIFF_Z
    face = z1 - 1.4
    body = CLIFF_Y - DECK_T
    foot = 32.0
    # ---- the block itself, drawers printed on every side of it
    for i in range(6):
        for j in range(7):
            w, h = (x1 - x0) / 6.0, (body + 26.0) / 7.0
            _all_over(_bx(b, x0 + i * w, x0 + (i + 1) * w, -26.0 + j * h, -26.0 + (j + 1) * h, z0, face,
                          MINT_2 if (i + j) % 2 else TEAL, decal="ministry_drawers"))
    # ---- the front above the ledge: a drawer to every cell, but the ones
    # that move
    moving = {(k + 1, k) for k in range(6)}
    names = {(0, 5): "A TO A", (2, 5): "MORE A", (8, 1): "MISC.", (7, 3): "PENDING", (4, 1): "LOST", (5, 1): "LOST AGAIN",
             (0, 2): "DO NOT OPEN", (0, 3): "OPEN", (2, 3): "VERY SECRET", (8, 5): "SNACKS", (6, 2): "Q TO Q",
             (1, 4): "UMBRELLAS", (3, 5): "TUESDAYS", (7, 1): "DENIED", (8, 3): "DENIED (OLD)"}
    for col in range(9):
        for row in range(7):
            if (col, row) in moving:
                continue
            cx = x0 + (col + 0.5) * CELL_W
            ya, yb = foot + row * CELL_H + 0.24, foot + (row + 1) * CELL_H - 0.24
            if row == 6:
                yb -= DECK_T - 0.1
            colour = (MINT, MINT_2, MINT, CREAM_2)[(col * 3 + row * 5) % 4] if (col + row * 2) % 7 else RED
            _bx(b, cx - CELL_W / 2.0 + 0.24, cx + CELL_W / 2.0 - 0.24, ya, yb, face, z1, colour)
            mid = (ya + yb) / 2.0
            b.box([cx, mid - 0.75, z1 + 0.3], [2.6, 0.5, 0.6], BRASS, collide=False, material="metal")
            name = names.get((col, row))
            if name:
                _sign(b, cx, mid + 0.75, z1, 4.6, 1.3, "z+", name, PAPER, INK, depth=0.2)
            else:
                _board(b, cx, mid + 0.75, z1, 2.8, 1.0, "z+", PAPER, depth=0.16)
    c.deck(x0 - 0.4, x1 + 0.6, z0 - 0.4, z1 + 0.2, CLIFF_Y, colour=CREAM, trim=BRASS, under=False)
    # the moving ones, a wave of them climbing to the right
    b.landmark(-45.0, 100.0, "the Filing Cliffs")
    # ---- the ledge along the foot: lost property
    c.deck(x0 - 4.0, x1, z1, z1 + 14.0, foot, colour=MINT, trim=RED, skip=("z0",))
    for k in range(5):
        x = x0 + 2.0 + k * 17.4
        _bx(b, x - 0.9, x + 0.9, foot - 9.0, foot - DECK_T, z1, z1 + 1.6, BRASS_2, material="metal")
        b.box([x, foot - 4.4, z1 + 5.0], [1.4, 11.0, 1.2], BRASS, r=[0.86, 0.0, 0.0], collide=False, material="metal")
    lx = x0 - 1.0
    for k, (w, h, d, colour) in enumerate(((5.0, 3.6, 4.0, WOOD), (4.0, 2.6, 3.4, TEAL), (6.0, 4.4, 4.4, MAHOGANY), (3.4, 2.2, 3.0, RED),
                                           (5.4, 3.2, 3.8, WOOD_2), (4.4, 5.0, 3.6, INK), (5.0, 2.8, 4.0, TEAL_2), (4.2, 3.6, 3.4, WOOD))):
        # trunks and suitcases nobody has come back for, along the outer edge
        cx = lx + 7.0 + k * 9.2
        _bx(b, cx - w / 2.0, cx + w / 2.0, foot, foot + h, z1 + 13.6 - d, z1 + 13.6, colour)
        _bx(b, cx - w / 2.0 - 0.12, cx + w / 2.0 + 0.12, foot + h * 0.55, foot + h * 0.55 + 0.4, z1 + 13.6 - d - 0.12, z1 + 13.72, BRASS,
            collide=False, material="metal")
        _bx(b, cx - 0.8, cx + 0.8, foot + h, foot + h + 0.5, z1 + 13.6 - d / 2.0 - 0.2, z1 + 13.6 - d / 2.0 + 0.2, INK_2, collide=False)
    _sign(b, x0 - 4.2, foot - 2.4, z1 + 7.0, 12.0, 2.4, "x-", "LOST PROPERTY", RED, PAPER)
    b.box([-30.0, foot + 6.2, z1 + 11.8], [0.4, 6.0, 0.4], INK_2, collide=False)                 # an umbrella in a trunk
    b.cone([-30.0, foot + 9.4, z1 + 11.8], [6.0, 2.0, 6.0], RED, collide=False)
    # ---- the west side, for whoever is looking from the start
    letters(b, x0, 55.0, (z0 + z1) / 2.0, "FILES", 4.6, RED, PAPER, facing="x-", depth=0.5)
    _bx(b, x0 - 1.1, x0 - 0.5, 49.4, 50.0, z0 + 0.6, z1 - 0.6, BRASS, collide=False, material="metal")
    for z in (z0 + 1.4, (z0 + z1) / 2.0, z1 - 2.4):
        _bx(b, x0 - 0.9, x0, 49.5, 49.9, z - 0.3, z + 0.3, BRASS_2, collide=False, material="metal")
    b.rig("ministry_ladder", x0 - 1.0, 49.7, 85.6, yaw=-math.pi / 2.0, w=8.6, h=36.0)
    # ---- the terrace on top: tables, umbrellas, people having lunch
    y = CLIFF_Y
    _rail(b, x0 + 0.4, z0 + 0.5, x1 - 0.2, z0 + 0.5, y)
    _rail(b, x0 + 0.4, z0 + 0.65, x0 + 0.4, z1 - 0.4, y)
    _rail(b, x0 + 0.55, z1 - 0.7, -34.0, z1 - 0.7, y)
    for k, (tx, tz) in enumerate(((-70.0, 91.0), (-58.0, 81.0), (-47.0, 91.0), (-35.0, 80.0))):
        b.box([tx, y + 2.7, tz], [6.0, 0.4, 4.0], PAPER)
        b.box([tx, y + 1.25, tz], [0.8, 2.5, 0.8], BRASS_2, material="metal")
        b.box([tx, y + 6.6, tz], [0.4, 7.4, 0.4], BRASS, collide=False, material="metal")
        b.cone([tx, y + 11.2, tz], [11.0, 2.6, 11.0], (RED, TEAL, YELLOW, RED)[k], collide=False)
        for s in (-1.0, 1.0):
            _bx(b, tx - 2.6, tx + 2.6, y + 1.2, y + 1.6, tz + s * 3.6 - 0.6, tz + s * 3.6 + 0.6, WOOD)
            for dx in (-2.0, 2.0):
                _bx(b, tx + dx - 0.2, tx + dx + 0.2, y, y + 1.2, tz + s * 3.6 - 0.5, tz + s * 3.6 + 0.5, WOOD_2)
        b.rig("ministry_lunch", tx, y, tz, seed=k * 3.0 + 1.0)
    for px, pz in ((-76.0, 77.0), (-64.0, 96.0), (-52.0, 76.5), (-41.0, 95.6), (-28.6, 76.5)):
        _pot(b, px, y, pz, 1.4)
    _bx(b, -30.6, -30.0, y, y + 4.0, z0 + 1.0, z1 - 8.0, FERN)                    # a hedge, and the way through
    _bx(b, -31.0, -29.6, y, y + 0.7, z0 + 0.8, z1 - 7.8, CREAM_2)
    for k in range(4):
        # the card index, by the way over the ruler
        _bx(b, -25.0 + k * 5.0, -21.0 + k * 5.0, y, y + 4.6 - (k % 2) * 1.2, z0 + 1.2, z0 + 4.6, (MINT_2, RED, TEAL, YELLOW)[k])
        _board(b, -23.0 + k * 5.0, y + 2.6 - (k % 2) * 0.6, z0 + 4.6, 2.6, 1.2, "z+", PAPER, depth=0.16)
    _sign(b, -58.0, y + 5.4, z0 + 1.4, 14.0, 2.6, "z+", "LUNCH: 9 TO 5", YELLOW, INK)
    for x in (-64.0, -52.0):
        _bx(b, x - 0.25, x + 0.25, y, y + 7.0, z0 + 0.9, z0 + 1.4, BRASS_2, material="metal")


def _climb_the_cliffs(c: Course) -> None:
    """The line up the drawers and the first checkpoint."""
    foot, z1 = 32.0, CLIFF_Z[1]
    c.node(-77.4, foot, 105.0)
    first = CLIFF_X[0] + 1.5 * CELL_W
    c.node(first - 1.2, foot, 109.2, JUMP)
    steps = [(CLIFF_X[0] + (k + 1.5) * CELL_W, foot + (k + 1) * CELL_H - 0.4, z1 + 3.0) for k in range(6)]
    c.drawers(steps, out=(0.0, 1.0), size=(CELL_W - 0.9, 6.0), reach=6.0, period=5.6, open_for=0.6, lag=1.25,
              deep=CELL_H - 1.0, look="ministry_drawer", c=[MINT, BRASS, PAPER, TEAL])
    c.node(-18.4, CLIFF_Y, 93.0)
    c.node(-13.0, CLIFF_Y, 86.0)
    c.checkpoint(-13.0, CLIFF_Y, 86.0, "the Filing Cliffs", yaw=math.pi / 2.0, r=6.0)
    c.power(-24.0, CLIFF_Y, 82.0)


# ============================================================ the Typing Pool
def _keys() -> list:
    """Every key of the typewriter: (what it types, x, top, z, width)."""
    out = []
    for r, row in enumerate(KEYBOARD):
        z, top = KEY_ROWS[r]
        for k, ch in enumerate(row):
            out.append((ch, KEY_X0 + (k + (0.0, -0.0, 0.0, 0.0)[r]) * KEY_PITCH, top, z, 5.5))
    z, top = KEY_ROWS[4]
    out += [("<", KEY_X0 + 0.5 * KEY_PITCH, top, z, 2 * KEY_PITCH - 1.1), (" ", KEY_X0 + 4.5 * KEY_PITCH, top, z, 6 * KEY_PITCH - 1.1),
            (">", KEY_X0 + 8.5 * KEY_PITCH, top, z, 2 * KEY_PITCH - 1.1)]
    return out


def _typewriter(c: Course, rng: random.Random) -> None:
    """The Typing Pool's machine: a red typewriter the size of a house on a
    table of cabinets.  Its keys (a machine of the course's own) go down as it
    types its letter, and at the bell the carriage return sweeps them."""
    b = c.b
    x0, x1 = 10.2, POOL_X[0]
    # ---- the ruler over from the cliffs
    _bx(b, CLIFF_X[1] + 0.8, x0, 60.9, 62.0, 82.6, 89.4, YELLOW)
    for k in range(27):
        x = CLIFF_X[1] + 1.1 + k * 0.5
        deep = 2.0 if k % 10 == 0 else (1.4 if k % 5 == 0 else 0.8)
        _bx(b, x - 0.06, x + 0.06, 62.0, 62.03, 82.7, 82.7 + deep, INK, collide=False)
        _bx(b, x - 0.06, x + 0.06, 62.0, 62.03, 89.3 - deep, 89.3, INK, collide=False)
    _sheet(b, 3.4, 61.99, 86.0, 11.0, 2.4, sign_decal("MIND THE GAP", YELLOW, INK, 4.6), colour=YELLOW)
    for z in (82.4, 89.6):
        _bx(b, CLIFF_X[1] + 0.8, x0, 60.8, 62.1, z - 0.2, z + 0.2, BRASS, material="metal")
    # ---- what it stands on
    _bx(b, x0 - 1.6, x1 + 1.0, 47.0, 50.0, 64.0, 128.0, MAHOGANY)
    _bx(b, x0 - 2.0, x1 + 1.4, 46.2, 47.0, 63.6, 128.4, BRASS, material="metal")
    for px in (19.0, 78.0):
        for pz in (74.0, 118.0):
            _cabinets(b, px, pz, 13.0, 13.0, 46.2, -26.0, MINT_2 if px + pz < 150 else TEAL)
    # ---- the case: two cheeks to stand on, the tray the levers work in, the
    # apron with the maker's name, the back with the spools and the platen
    _bx(b, x0, 15.0, 50.0, 62.0, 82.0, 125.0, RED, studs=True)
    _bx(b, 81.0, x1, 50.0, 62.0, 84.0, 125.0, RED, studs=True)
    _bx(b, 15.0, 81.0, 50.0, 53.0, 88.4, 123.0, INK_2)
    _bx(b, 15.0, 81.0, 50.0, 59.0, 123.0, 125.0, RED)
    _bx(b, x0 + 1.4, x1 - 1.4, 50.0, 57.4, 125.0, 126.6, RED_2)
    letters(b, 48.0, 54.4, 126.6, "BUREAUCRAT 9", 3.0, RED_2, BRASS, facing="z+", depth=0.25)
    # its near side, which is the first anybody sees of it: a black panel in a
    # brass line, louvres, rubber feet, a plate saying who to blame
    _bx(b, x0 - 0.2, x0, 51.6, 60.2, 91.4, 123.2, BRASS, collide=False, material="metal")
    _bx(b, x0 - 0.3, x0, 52.2, 59.6, 92.0, 122.6, INK_2, collide=False)
    letters(b, x0 - 0.3, 56.0, 107.3, "BUREAUCRAT 9", 2.5, INK_2, BRASS, facing="x-", depth=0.2)
    _bx(b, x0 - 0.25, x0, 61.4, 61.98, 89.8, 125.0, BRASS, collide=False, material="metal")
    for k in range(6):
        _bx(b, x0 - 0.3, x0, 53.0 + k * 1.5, 53.8 + k * 1.5, 67.6, 80.4, INK_2, collide=False)
    _bx(b, x0 - 0.25, x0, 63.0, 69.0, 67.2, 80.8, BRASS, collide=False, material="metal")
    _bx(b, x0 - 0.35, x0, 63.5, 68.5, 67.7, 80.3, CREAM, collide=False)
    _sign(b, x0 - 0.35, 66.0, 74.0, 11.6, 4.0, "x-", "PROPERTY OF THE MINISTRY: DO NOT TYPE", CREAM, RED, frame="", depth=0.12)
    for z in (67.5, 122.8):
        for x in (x0 - 1.0, x1 - 1.6):
            _bx(b, x, x + 2.6, 50.0, 51.2, z - 1.2, z + 1.2, INK)
    for k in range(7):                                       # and its back, for the birds
        _bx(b, 20.0 + k * 8.6, 26.0 + k * 8.6, 54.0, 66.0, 65.7, 66.0, INK_2 if k % 2 else RED_2, collide=False)
        for j in range(4):
            _bx(b, 20.5 + k * 8.6, 25.5 + k * 8.6, 55.6 + j * 2.6, 56.6 + j * 2.6, 65.5, 65.7, BRASS_2, collide=False, material="metal")
    _bx(b, x0, x1 - 1.4, 50.0, 70.0, 66.0, 82.0, RED)
    _bx(b, 15.0, 81.0, 50.0, 70.0, 82.0, 88.4, RED)
    _bx(b, 15.0, 81.0, 70.0, 70.8, 84.0, 88.4, BRASS, material="metal")
    _bx(b, 16.0, 80.0, 70.0, 74.0, 66.0, 71.0, RED_2)
    for sx, name in ((22.0, "SHHH"), (74.0, "DING")):
        b.cyl([sx, 71.6, 78.4], [9.6, 3.2, 9.6], INK_2)
        b.cyl([sx, 73.4, 78.4], [7.6, 0.5, 7.6], RED_2, collide=False)
        b.cyl([sx, 73.8, 78.4], [2.0, 0.6, 2.0], BRASS, collide=False, material="metal")
    for x in (14.0, 82.0):                                   # the ends the platen turns in
        _bx(b, x - 1.0, x + 1.0, 70.0, 80.6, 72.0, 78.0, BRASS_2, material="metal")
    _bx(b, 28.0, 68.0, 74.0, 124.0, 73.0, 73.6, PAPER, alpha=0.0)       # (the sheet: the rig draws it, this stops you)
    keys = _keys()
    b.rig("ministry_typing", 48.0, 70.0, 76.0, w=44.0, h=46.0)
    # ---- the machine: the keys, the letter it types, the carriage return
    where = {ch: k for k, (ch, *_r) in enumerate(keys)}
    strokes = []
    for n, line in enumerate(LETTER):
        for k, ch in enumerate(line):
            strokes.append([round(n * TYPE_LINE + 0.5 + k * TYPE_STROKE, 3), where[ch]])
    ident = c.machine("ministry_keys", keys=[b.at(x, top, z) + [w, 5.4] for _, x, top, z, w in keys],
                      chars="".join(k[0] for k in keys), strokes=strokes, lines=list(LETTER), period=TYPE_LINE * len(LETTER),
                      line=TYPE_LINE, h=2.2, dip=5.4, cols=10,
                      bar=[round(b.at(79.6, 0.0, 0.0)[0], 2), round(b.at(16.4, 0.0, 0.0)[0], 2)],
                      sweep=[TYPE_LINE - 2.7, TYPE_LINE - 0.45], look="ministry_keys")
    c.node(-5.0, CLIFF_Y, 86.0)
    c.node(12.6, 62.0, 90.6, WALK, m=ident)
    c.node(83.4, 62.0, 104.0)
    b.landmark(48.0, 104.0, "the typewriter")


TYPE_LINE, TYPE_STROKE = 10.4, 0.36        # seconds to a line of the letter, and to a key


def _pool(c: Course, rng: random.Random) -> None:
    """The room the typewriter opens into: typists at their little machines
    under a glass roof, a supervisor on a very high stool, fans, a water
    cooler with a queue of one."""
    b = c.b
    (x0, x1), (z0, z1), y = POOL_X, POOL_Z, POOL_Y
    top = HALLWAY_TOP
    _bx(b, x0, x1, y - 1.4, y, z0, z1, CREAM_2, studs=True)
    for i in range(3):
        for j in range(10):
            if (i + j) % 2 == 0:
                _bx(b, x0 + 0.6 + i * 6.4, x0 + 6.4 + i * 6.4, y, y + 0.06, z0 + 0.6 + j * 6.5, z0 + 6.5 + j * 6.5, MINT_2, collide=False)
    for pz in (68.0, 114.0):
        _cabinets(b, 97.0, pz, 13.0, 13.0, y - 1.4, -26.0, TEAL)
    # the walls: windows down to the dado on two sides, open to the keyboard
    _bx(b, x1, x1 + 1.4, y - 1.4, y + 3.4, z0, z1 + 1.4, TEAL)
    _bx(b, x1, x1 + 1.4, y + 13.0, top, z0, z1 + 1.4, CREAM)
    _bx(b, x1 + 0.5, x1 + 0.8, y + 3.4, y + 13.0, z0 + 0.1, z1 - 0.1, GLASS, material="glass", alpha=0.2)
    for k in range(7):
        z = z0 + k * (z1 - z0) / 6.0
        _bx(b, x1 - 0.2, x1 + 1.6, y + 3.4, y + 13.0, max(z0, z - 0.8), min(z1, z + 0.8), CREAM)
    _bx(b, x1 - 0.3, x1 + 1.7, y + 3.4, y + 3.9, z0, z1, BRASS, collide=False, material="metal")
    _bx(b, x0, x1, y - 1.4, y + 3.4, z1, z1 + 1.4, TEAL)
    _bx(b, x0, x1, y + 13.0, top, z1, z1 + 1.4, CREAM)
    _bx(b, x0, x1, y + 3.4, y + 13.0, z1 + 0.5, z1 + 0.8, GLASS, material="glass", alpha=0.2)
    for x in (x0 + 0.8, 96.0, x1 - 1.0):
        _bx(b, x - 0.8, x + 0.8, y + 3.4, y + 13.0, z1, z1 + 1.4, CREAM)
    _bx(b, x0 - 1.4, x0, y - 1.4, top, z0, 82.0, CREAM)
    _bx(b, x0, x0 + 0.3, y, y + 3.6, z0, 82.0, TEAL, collide=False)
    _bx(b, x0 - 1.4, x0, top - 5.0, top, 82.0, z1 + 1.4, CREAM)
    for z in (82.8, 124.5):
        _bx(b, x0 - 1.2, x0 + 0.4, y - 2.0, top - 5.0, z - 0.8, z + 0.8, BRASS, material="metal")
    _sign(b, x0 - 1.4, top - 2.4, 103.0, 22.0, 3.4, "x-", "TYPING POOL: NO DIVING", RED, PAPER)
    # the roof: beams and glass
    _bx(b, x0 - 1.4, x1 + 1.4, top, top + 0.4, z0, z1 + 1.4, GLASS, material="glass", alpha=0.24)
    for k in range(9):
        z = z0 + 0.4 + k * (z1 + 0.4 - z0) / 8.0
        _bx(b, x0 - 1.4, x1 + 1.4, top + 0.4, top + 1.4, z - 0.4, z + 0.4, MINT_2)
    _bx(b, 95.4, 96.6, top + 1.4, top + 2.2, z0, z1 + 1.4, BRASS, material="metal")
    # the typists
    for k in range(7):
        z = 66.0 + k * 7.6
        _bx(b, 99.4, 102.6, y + 2.6, y + 3.0, z - 2.6, z + 2.6, WOOD)
        for dz in (-2.2, 2.2):
            _bx(b, 99.6, 102.4, y, y + 2.6, z + dz - 0.2, z + dz + 0.2, WOOD_2)
        _bx(b, 100.2, 102.0, y + 3.0, y + 3.7, z - 1.0, z + 1.0, (RED, TEAL, INK)[k % 3], collide=False)
        b.box([100.6, y + 4.6, z], [0.1, 1.9, 1.7], PAPER, collide=False)
        _bx(b, 103.6, 105.0, y + 1.0, y + 1.3, z - 0.7, z + 0.7, RED_2)
        _bx(b, 104.1, 104.5, y, y + 1.0, z - 0.2, z + 0.2, STEEL_2, material="metal")
    b.rig("ministry_typists", 104.3, y, 66.0, n=7, pitch=7.6)
    _bx(b, 88.4, 90.0, y + 7.0, y + 7.4, 120.0, 121.6, RED_2)                  # the supervisor's stool
    _bx(b, 88.9, 89.5, y, y + 7.0, 120.5, 121.1, BRASS, material="metal")
    _bx(b, 88.2, 90.2, y, y + 0.4, 119.8, 121.8, BRASS_2, material="metal")
    b.rig("ministry_supervisor", 89.2, y + 5.8, 120.8, yaw=math.pi * 0.86)
    b.rig("ministry_fans", 96.0, top, 72.0, n=3, pitch=20.0, dir=[0, 1], drop=2.4)
    for px, pz in ((104.4, 60.4), (104.4, 121.6), (87.8, 116.0)):
        _pot(b, px, y, pz, 1.2)
    # the water cooler
    _bx(b, 86.6, 88.6, y, y + 3.4, 60.0, 62.0, PAPER)
    b.cyl([87.6, y + 4.7, 61.0], [1.9, 2.6, 1.9], SKYBLUE, material="glass", alpha=0.6, collide=False)
    b.rig("ministry_nodder", 88.0, y, 64.0, yaw=math.pi, seed=6.0, mug=1)
    c.node(88.8, y, 104.0)
    c.node(92.0, y, 100.0)
    c.checkpoint(92.0, y, 100.0, "the Typing Pool", yaw=math.pi, r=4.6)
    c.power(97.0, y, 112.0)
    b.landmark(96.0, 92.0, "the Typing Pool")


# ================================================== the Corridor of Regulations
FORMS = (
    # (what it is headed, the boxes cut out of it: across from its middle, up
    # from the floor)
    ("FORM 1: REQUEST FOR A FORM", ((-8.6, -3.0, 0.0, 8.4),)),
    ("FORM 2: SEE FORM 3", ((2.4, 8.4, 0.0, 8.4),)),
    ("FORM 3: SEE FORM 2", ((-9.0, -4.6, 0.0, 7.6), (4.6, 9.0, 0.0, 7.6))),
    ("TICK ONE BOX ONLY", ((-3.0, 3.0, 0.0, 8.4),)),
    ("REGULATION 9: DUCK", ((-6.8, -1.2, 0.0, 6.6), (5.0, 8.6, 0.0, 9.0))),
    ("DO NOT WRITE BELOW", ((-10.0, 10.0, 3.0, 13.0),)),
    ("SIGN HERE, AND HERE", ((3.4, 8.8, 0.0, 8.4), (-8.8, -5.2, 0.0, 6.4))),
)


def _corridor(c: Course, rng: random.Random) -> None:
    """The Corridor of Regulations: forms the size of walls, straight off the
    press, coming down it with boxes cut out of them.  Be in a box."""
    b = c.b
    (x0, x1), (z0, z1), y, top = POOL_X, HALLWAY_Z, HALLWAY_Y, HALLWAY_TOP
    # ---- the floor, the step up into it, the red carpet
    _bx(b, x0, x1, POOL_Y - 1.4, y, z0 - 5.0, z1 - 1.4, CREAM, studs=True)
    _bx(b, x0, x1, POOL_Y - 1.4, y - 1.0, z1 - 1.4, z1, BRASS, material="metal")
    _bx(b, 91.4, 100.6, y, y + 0.06, z0, z1 - 1.6, RED, collide=False)
    for x in (90.9, 100.6):
        _bx(b, x, x + 0.5, y, y + 0.08, z0, z1 - 1.6, BRASS, collide=False, material="metal")
    for pz in (-12.0, 18.0, 46.0):
        _cabinets(b, 96.0, pz, 13.0, 13.0, POOL_Y - 1.4, -26.0, (MINT_2, TEAL, MINT_2)[int(pz) % 3])
    # ---- the walls: a dado, portraits of every Minister there has been (the
    # moustache is a tradition), windows to the east
    bay = (z1 - z0) / 8.0
    _bx(b, x0 - 1.4, x0, POOL_Y - 1.4, top, z0, z1, CREAM)
    _bx(b, x1, x1 + 1.4, POOL_Y - 1.4, y + 4.0, z0, z1, TEAL)
    _bx(b, x1, x1 + 1.4, top - 4.0, top, z0, z1, CREAM)
    for k in range(8):
        za, zb = z0 + k * bay, z0 + (k + 1) * bay
        if k % 2:
            _bx(b, x1, x1 + 1.4, y + 4.0, top - 4.0, za, zb, CREAM)
        else:
            _bx(b, x1 + 0.5, x1 + 0.8, y + 4.0, top - 4.0, za, zb, GLASS, material="glass", alpha=0.2)
            _bx(b, x1 + 0.3, x1 + 1.0, y + 9.4, y + 9.8, za, zb, BRASS, collide=False, material="metal")
            _bx(b, x1 + 0.3, x1 + 1.0, y + 4.0, top - 4.0, (za + zb) / 2.0 - 0.2, (za + zb) / 2.0 + 0.2, BRASS, collide=False,
                material="metal")
    for side, xx, facing in ((-1.0, x0, "x+"), (1.0, x1, "x-")):
        a0, a1 = sorted((xx, xx - side * 0.3))
        _bx(b, a0, a1, y, y + 4.0, z0, z1, TEAL, collide=False)
        a0, a1 = sorted((xx, xx - side * 0.5))
        _bx(b, a0, a1, y + 4.0, y + 4.5, z0, z1, BRASS, collide=False, material="metal")
        for k in range(8):
            zc = z0 + (k + 0.5) * bay
            if side > 0 and k % 2 == 0:
                continue
            _board(b, xx, y + 9.6, zc, 5.4, 7.0, facing, BRASS, depth=0.3, material="metal")
            _board(b, xx, y + 9.6, zc, 4.6, 6.2, facing, CREAM, "ministry_portrait%d" % (1 + (k + (side > 0)) % 3), depth=0.42)
            if side < 0:
                _wall_lamp(b, xx, y + 7.0, zc + bay / 2.0, facing)
    # the outside of it, for everybody who is not in it
    for k in range(8):
        zc = z0 + (k + 0.5) * bay
        _board(b, x0 - 1.4, y + 9.2, zc, 5.6, 8.0, "x-", SKYBLUE, "ministry_win%d" % (1 + k % 5), depth=0.3)
        _board(b, x0 - 1.4, y + 4.6, zc, 6.6, 0.8, "x-", MARBLE, depth=0.9)
    for ya, colour in ((y - 0.6, MINT_2), (top - 1.6, RED)):
        _bx(b, x0 - 2.0, x0 - 1.4, ya, ya + 1.0, z0, z1, colour, collide=False)
        _bx(b, x1 + 1.4, x1 + 2.0, ya, ya + 1.0, z0, z1, colour, collide=False)
    # ---- the glass roof, and what hangs from it
    _bx(b, x0 - 1.4, x1 + 1.4, top, top + 0.4, z0, z1, GLASS, material="glass", alpha=0.24)
    for k in range(10):
        z = z0 + 0.6 + k * (z1 - z0 - 1.6) / 9.0
        _bx(b, x0 - 1.4, x1 + 1.4, top + 0.4, top + 1.4, z - 0.4, z + 0.4, MINT_2)
    _bx(b, 95.4, 96.6, top + 1.4, top + 2.2, z0, z1, BRASS, material="metal")
    for z, words in ((50.0, "RULE 1: NO RUNNING"), (26.0, "RULE 2: HURRY UP"), (2.0, "RULE 3: SEE RULE 1")):
        _hung(b, 96.0, y + 15.6, z, 15.0, 2.0, "x", words, top)
    # ---- the press at the far end: a great roll of paper, two rollers and
    # the slot the forms come out of
    _bx(b, x0 - 2.6, x0, POOL_Y, y + 24.0, z0 - 6.0, z0, RED)
    _bx(b, x1, x1 + 2.6, POOL_Y, y + 24.0, z0 - 6.0, z0, RED)
    _bx(b, x0, x1, y + 13.6, y + 24.0, z0 - 6.0, z0, RED)
    _bx(b, x0 - 2.8, x1 + 2.8, y + 24.0, y + 25.0, z0 - 6.4, z0 + 0.4, BRASS, material="metal")
    for z in (z0, z0 - 6.0):
        facing = "z+" if z == z0 else "z-"
        _sign(b, 96.0, y + 16.4, z, 15.0, 2.4, facing, "FORM PRESS" if facing == "z+" else "WELL DONE. SEE OVER.", INK, YELLOW)
    b.cyl([96.0, y + 30.6, z0 - 3.0], [11.0, 18.0, 11.0], PAPER, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([96.0, y + 30.6, z0 - 3.0], [2.0, 23.0, 2.0], BRASS, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    for s in (-1.0, 1.0):
        _bx(b, 96.0 + s * 10.6 - 0.8, 96.0 + s * 10.6 + 0.8, y + 25.0, y + 32.0, z0 - 4.6, z0 - 1.4, BRASS_2, material="metal")
        b.cyl([96.0 + s * 9.05, y + 30.6, z0 - 3.0], [9.0, 0.12, 9.0], CREAM_3, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.rig("ministry_press", 96.0, y + 13.4, z0 + 0.6, w=19.0)
    # ---- the forms
    c.node(92.0, POOL_Y, 66.0)
    walls = c.walls(x0, x1, z0 + 0.6, z1 - 12.0, y, [f[1] for f in FORMS], axis="z", run=-1, speed=9.0, every=2.7,
                    height=13.0, thick=1.2, look="ministry_forms", heads=[f[0] for f in FORMS], c=[PAPER, RED, INK, PINKISH])
    c.node(96.0, y, z0 - 3.0)
    b.landmark(96.0, 16.0, "the Corridor of Regulations")
    return walls


# =============================================================== the red tape
def _tape(b: ArenaArea, xa: float, xb: float, ya: float, yb: float, z: float, n: int, sag: float) -> None:
    """A bridge of red tape from (xa, ya) to (xb, yb), six wide: ``n`` lengths
    of it, sagging ``sag`` in the middle, a bow at either end."""
    step = (xb - xa) / n
    for k in range(n):
        f = (k + 0.5) / n
        y = ya + (yb - ya) * f - sag * 4.0 * f * (1.0 - f)
        x0, x1 = sorted((xa + k * step, xa + (k + 1) * step))
        _bx(b, x0, x1, y - 0.7, y, z - 3.0, z + 3.0, RED, studs=True)
        for zz in (z - 3.0, z + 2.5):
            _bx(b, x0, x1, y, y + 0.05, zz, zz + 0.5, "#ff8a7a", collide=False)
        _bx(b, x0, x1, y - 0.72, y + 0.02, z - 3.1, z - 3.0, RED_2, collide=False)
        _bx(b, x0, x1, y - 0.72, y + 0.02, z + 3.0, z + 3.1, RED_2, collide=False)


def _terrace(c: Course, rng: random.Random) -> int:
    """The terrace the corridor comes out on, the red tape over to the tower
    and the ledge along its north front, where the casements bang open."""
    b = c.b
    y = HALLWAY_Y
    x0, x1, z0, z1 = 83.0, 109.0, -60.0, -28.0
    c.deck(x0, x1, z0, z1, y, colour=MINT, trim=BRASS)
    _cabinets(b, 96.0, -44.0, 14.0, 14.0, y - 2.6, -26.0, TEAL)
    _rail(b, x1 - 0.5, z0 + 0.5, x1 - 0.5, z1 - 0.2, y)
    _rail(b, x0 + 0.5, z0 + 0.5, x1 - 0.65, z0 + 0.5, y)
    _rail(b, x0 + 0.5, -46.4, x0 + 0.5, z1 - 0.2, y)
    for i in range(4):
        for j in range(5):
            if (i + j) % 2 == 0:
                _bx(b, x0 + 0.5 + i * 6.3, x0 + 6.5 + i * 6.3, y, y + 0.06, z0 + 0.7 + j * 6.3, z0 + 6.7 + j * 6.3, MARBLE, collide=False)
    for px, pz in ((86.0, -31.0), (106.0, -31.0), (106.4, -57.0)):
        _pot(b, px, y, pz, 1.5)
    for bx0, bx1, bz0, bz1 in ((84.4, 88.0, -45.0, -35.0), (106.0, 108.2, -54.0, -35.0)):       # flower beds
        _bx(b, bx0, bx1, y, y + 1.5, bz0, bz1, CREAM_2)
        _bx(b, bx0 + 0.3, bx1 - 0.3, y + 1.5, y + 1.9, bz0 + 0.3, bz1 - 0.3, FERN_2, collide=False)
        for k in range(int((bz1 - bz0) / 1.5)):
            b.box([bx0 + 0.9 + (k % 2) * (bx1 - bx0 - 1.8), y + 2.1, bz0 + 1.0 + k * 1.5], [0.9, 0.8, 0.9],
                  (RED, YELLOW, "#ff8ac0", PAPER)[k % 4], collide=False)
    b.box([101.0, y + 5.6, -45.0], [0.4, 11.2, 0.4], BRASS, material="metal")                  # a parasol over the bench
    b.cone([101.0, y + 11.6, -45.0], [13.0, 2.8, 13.0], RED, collide=False)
    _bx(b, 103.0, 105.0, y + 1.6, y + 2.1, -50.0, -40.0, WOOD)
    for pz in (-48.6, -41.4):
        _bx(b, 103.2, 104.8, y, y + 1.6, pz - 0.3, pz + 0.3, INK_2, material="metal")
    b.rig("ministry_nodder", 104.0, y, -43.0, yaw=-math.pi / 2.0, seed=8.0, sit=1, mug=1)
    b.rig("ministry_nodder", 104.0, y, -47.4, yaw=-math.pi / 2.0, seed=2.0, sit=1)
    # the way out: a door in a frame, and nothing at all behind it
    _bx(b, 99.0, 99.8, y, y + 10.0, -59.4, -58.6, WOOD_2)
    _bx(b, 104.2, 105.0, y, y + 10.0, -59.4, -58.6, WOOD_2)
    _bx(b, 99.0, 105.0, y + 10.0, y + 10.8, -59.4, -58.6, WOOD_2)
    _bx(b, 99.8, 104.2, y, y + 10.0, -59.2, -58.8, TEAL)
    _sign(b, 102.0, y + 7.4, -58.8, 3.6, 1.4, "z+", "EXIT", PAPER, INK, frame="", depth=0.12)
    b.box([102.0, y + 5.0, -58.66], [4.6, 1.5, 0.12], RED, r=[0.0, 0.0, 0.3], collide=False,
          decal=sign_decal("PENDING", PAPER, RED, 3.1))
    c.node(96.0, y, -36.0)
    c.checkpoint(96.0, y, -38.0, "the Corridor of Regulations", yaw=math.pi, r=7.0)
    c.power(100.0, y, -52.0)
    # ---- the tape, tied off with a bow at each end
    z = -51.4
    ledge = WEST_Y
    _tape(b, x0, TX + 2.6, y, ledge, z, 8, 0.5)
    c.node(90.0, y, z + 0.4)
    c.node(x0 - 3.0, y + 0.4, z)
    c.node(TX + 0.6, ledge, z)
    b.landmark(70.0, z, "the red tape")
    # ---- the ledge, in three lengths
    zl0 = -TZ - 6.4
    for xa, xb in ((16.8, TX + 2.6), (-9.4, 9.4), (-TX - 2.6, -16.8)):
        _bx(b, xa, xb, ledge - SLAB, ledge, zl0, -TZ, MARBLE, studs=True)
        _bx(b, xa, xb, ledge - 1.0, ledge - 0.1, zl0 - 0.3, zl0, BRASS, collide=False, material="metal")
        n = max(2, int((xb - xa) / 9.0))
        for k in range(n):
            x = xa + (k + 0.5) * (xb - xa) / n
            _bx(b, x - 0.8, x + 0.8, ledge - 4.4, ledge - SLAB, -TZ - 3.4, -TZ, CREAM_3)
            _bx(b, x - 0.8, x + 0.8, ledge - 2.9, ledge - SLAB, zl0 + 0.8, -TZ - 3.4, CREAM_3)
    # what is on it: window boxes, a sill of pigeons, a cat, a kettle
    for x in (34.5, -34.5):
        _bx(b, x - 2.6, x + 2.6, ledge, ledge + 1.4, -TZ - 1.8, -TZ, TERRACOTTA)
        _bx(b, x - 2.4, x + 2.4, ledge + 1.4, ledge + 1.9, -TZ - 1.6, -TZ - 0.1, FERN_2, collide=False)
        b.rig("ministry_plant", x - 1.2, ledge + 1.8, -TZ - 0.9, s=0.8, seed=x * 0.1 + 4.0)
        b.rig("ministry_plant", x + 1.2, ledge + 1.8, -TZ - 0.9, s=0.8, seed=x * 0.1 + 6.0)
    perches = (53.0, 39.0, 36.4, 31.0, 20.4, 6.0, 7.6, -5.0, -8.0, -20.4, -31.0, -37.0, -48.4, -53.4)
    b.rig("ministry_pigeons", 0.0, ledge, -TZ - 4.6, line=_xz(b, [(x, -TZ - 5.4 + (k % 3) * 0.9) for k, x in enumerate(perches)]), seed=1.0)
    # ---- the casements
    leaves = []
    for k, x in enumerate(CASEMENTS):
        leaves.append(b.at(x + 2.9, ledge + 0.9, -TZ) + [5.6, 8.4, round((0.0, -0.84, -2.1, -3.36, -4.2)[k] % 3.6, 3)])
        _board(b, x, ledge + 5.1, -TZ, 5.8, 8.6, "z-", INK, "ministry_win%d" % (4 if k % 2 else 5), depth=0.1)
        for xx in (x - 3.2, x + 2.9):
            _bx(b, xx, xx + 0.3, ledge + 0.6, ledge + 9.7, -TZ - 0.35, -TZ, MARBLE, collide=False)
        _bx(b, x - 3.4, x + 3.4, ledge + 9.7, ledge + 10.5, -TZ - 0.7, -TZ, RED, collide=False)
    win = c.machine("ministry_casement", leaves=leaves, period=3.6, open=[0.07, 0.36, 0.5], rattle=0.86, look="ministry_casement")
    _sign(b, 50.0, ledge + 11.4, -TZ, 9.0, 1.8, "z-", "MIND THE WINDOWS", YELLOW, INK)
    b.landmark(0.0, -51.0, "the window ledge")
    # the line along it: past each window in turn, over the two gaps
    zr = -TZ - 4.0
    c.node(50.4, ledge, zr, WALK, m=win)
    c.node(34.6, ledge, zr - 0.6, WALK, m=win)
    c.node(18.6, ledge, zr, JUMP)
    c.node(7.2, ledge, zr, WALK, m=win)
    c.node(-7.6, ledge, zr, JUMP)
    c.node(-18.8, ledge, zr, WALK, m=win)
    c.node(-34.6, ledge, zr - 0.6, WALK, m=win)
    c.node(-49.6, ledge, zr)
    # ---- and the tape at the other end
    _tape(b, -TX - 2.6, WEST_X[1], ledge, WEST_Y, z, 6, 0.8)
    b.rig("ministry_cleaner", -TX - 4.2, 34.0, 8.0, yaw=math.pi / 2.0, top=92.0)
    return win


# ================================================================ the Stamp Hall
STAMP_X = (-98.4, -89.6)
STAMP_Z = (-20.0, -8.0, 4.0, 16.0, 28.0)


def _stamp_hall(c: Course, rng: random.Random) -> None:
    """The Stamp Hall: a belt of forms running the wrong way, down into the
    shredder; three great stamps going from form to form over it on their
    gantry; clerks at either side with the ink."""
    b = c.b
    (x0, x1), y = WEST_X, WEST_Y
    top = y + 20.0
    # ---- the landing at the north end
    c.deck(x0, x1, -62.0, -40.0, y, colour=MINT, trim=BRASS, under=False, skip=("x1",))
    _bx(b, x0 + 1.0, x1 - 1.0, y - 3.0, y - DECK_T, -61.0, -41.0, TEAL_2)
    _cabinets(b, -94.0, -51.0, 14.0, 14.0, y - 3.0, -26.0, MINT_2)
    _cabinets(b, -94.0, 1.0, 16.0, 14.0, y - 5.0, -26.0, TEAL)
    _cabinets(b, -94.0, 54.0, 16.0, 14.0, y - 3.0, -26.0, MINT_2)
    _rail(b, x0 + 0.5, -61.5, x1 - 0.65, -61.5, y)
    _rail(b, x0 + 0.5, -61.35, x0 + 0.5, -40.4, y)
    _rail(b, x1 - 0.5, -61.35, x1 - 0.5, -54.8, y)
    for px, pz in ((-104.0, -59.6), (-84.6, -59.6)):
        _pot(b, px, y, pz, 1.4)
    c.node(-86.0, y, -52.6)
    c.node(-94.0, y, -51.6)
    c.checkpoint(-94.0, y, -48.0, "the window ledge", yaw=0.0, r=5.4)
    # ---- the shredder: a hopper under the end of the belt, two drums of
    # teeth, the shreds going down into the cloud
    bx0, bx1 = BELT_X
    sz0, sz1 = -40.0, -33.0
    for xa, xb in ((x0, bx0), (bx1, x1)):
        _bx(b, xa, xb, y - 9.0, y + 2.4, sz0, sz1, RED)
        _bx(b, xa, xb, y + 2.4, y + 2.9, sz0, sz1, BRASS, material="metal")
    _bx(b, bx0, bx1, y - 9.0, y - DECK_T, sz0 - 0.9, sz0, RED_2)
    _bx(b, bx0, bx1, y - 9.0, y - 4.0, sz1, sz1 + 0.9, RED_2)
    b.rig("ministry_shredder", -94.0, y - 3.4, (sz0 + sz1) / 2.0, w=bx1 - bx0 - 0.6, r=2.3, gap=3.4)
    for s, xx in ((1.0, bx0), (-1.0, bx1)):
        _sign(b, xx, y + 1.0, (sz0 + sz1) / 2.0, 6.2, 1.6, "x+" if s > 0 else "x-", "SUGGESTIONS", YELLOW, INK, frame="", depth=0.15)
    shred = c.machine("ministry_return", zones=[_placed(b, bx0, bx1, y - 12.0, y - 1.0, sz0 + 0.2, sz1 - 0.2)], e="shredded")
    # ---- the belt, and glass down both sides of it
    belt0, belt1 = sz1, 36.0
    c.belt(bx0, bx1, belt0, belt1, y, 0.0, -6.0, skip=("x0", "x1", "z1"))
    for s, xx in ((-1.0, bx0), (1.0, bx1)):
        a0, a1 = sorted((xx, xx + s * 0.7))
        _bx(b, a0, a1, y - DECK_T, y + 2.6, belt0, belt1, BRASS, material="metal")
        _bx(b, a0 + 0.2, a1 - 0.2, y + 2.6, y + 13.0, belt0, belt1, GLASS, material="glass", alpha=0.16)
        # the aisle the clerks stand in, its columns
        out = x0 if s < 0 else x1
        a0, a1 = sorted((xx + s * 0.7, out))
        _bx(b, a0, a1, y - DECK_T, y, belt0, belt1, CREAM_2, studs=True)
        for k in range(6):
            z = belt0 + 1.2 + k * (belt1 - belt0 - 2.4) / 5.0
            _bx(b, out - 0.9 if s > 0 else out - 0.5, out + 0.5 if s > 0 else out + 0.9, y - 3.0, top, z - 0.7, z + 0.7, MARBLE)
            _bx(b, out - 1.2 if s > 0 else out - 0.8, out + 0.8 if s > 0 else out + 1.2, y + 15.0, y + 16.2, z - 1.0, z + 1.0, BRASS,
                collide=False, material="metal")
            if k < 5:
                zz = z + (belt1 - belt0 - 2.4) / 10.0
                _bx(b, (a0 + a1) / 2.0 - 0.2, (a0 + a1) / 2.0 + 1.2, y, y + 2.6, zz + 1.6, zz + 4.0, (RED, INK, TEAL)[k % 3])
                _bx(b, (a0 + a1) / 2.0 - 0.1, (a0 + a1) / 2.0 + 1.1, y + 2.6, y + 2.8, zz + 1.7, zz + 3.9, INK_2, collide=False)
        zr0, zr1 = belt0, belt1
        ro = out - s * 0.2
        _bx(b, ro - 0.2, ro + 0.2, y + 3.0, y + 3.4, zr0, zr1, BRASS, material="metal")
        _bx(b, ro - 0.12, ro + 0.12, y, y + 3.0, zr0, zr1, MINT, material="glass", alpha=0.34)
        # (a screen across either end of it: the belt is the way in)
        for z, facing in ((belt0, "z-"), (belt1 - 0.5, "z+")):
            _bx(b, a0, a1, y, y + 13.0, z, z + 0.5, GLASS, material="glass", alpha=0.3)
            _bx(b, a0, a1, y + 13.0, y + 13.5, z - 0.05, z + 0.55, BRASS, collide=False, material="metal")
            _sign(b, (a0 + a1) / 2.0, y + 7.2, z if facing == "z-" else z + 0.5, 2.7, 1.3, facing, "STAFF ONLY", PAPER, RED, frame="",
                  depth=0.14)
        b.rig("ministry_inkers", out - s * 1.7, y, belt0 + 7.0, yaw=math.pi / 2.0 if s < 0 else -math.pi / 2.0, n=5, pitch=13.3, seed=5.0 + s)
    # ---- the gantry the stamps run on, the roof
    for z in (belt0 + 1.2, belt0 + 14.5, belt0 + 27.8, belt0 + 41.2, belt0 + 54.5, belt1 - 1.2):
        _bx(b, x0 - 0.5, x1 + 0.5, top, top + 1.4, z - 0.6, z + 0.6, TEAL)
    for x in STAMP_X:
        _bx(b, x - 0.5, x + 0.5, top - 0.9, top, belt0, belt1, BRASS, material="metal")
    _bx(b, x0 - 0.2, x1 + 0.2, top + 1.4, top + 1.8, belt0, belt1, GLASS, material="glass", alpha=0.24)
    for x in (x0 - 1.0, x1 + 0.2):
        _bx(b, x, x + 0.8, top + 1.4, top + 2.6, belt0, belt1, RED, collide=False)
    _sign(b, -94.0, top + 5.0, belt0 + 1.2, 20.0, 4.2, "z-", "STAMP HALL", RED, PAPER)
    for x in (-102.0, -86.0):
        _bx(b, x - 0.4, x + 0.4, top + 1.4, top + 7.0, belt0 + 0.7, belt0 + 1.1, BRASS_2, material="metal")
    # ---- the stamps
    spots = [(x, z) for z in STAMP_Z for x in STAMP_X]
    order = [0, 3, 4, 7, 8, 9, 6, 5, 2, 1]
    stamps = c.stamps(spots, y, size=(7.4, 7.4), up=12.0, tall=4.6, every=1.9, n=2, order=order, look="ministry_stamp",
                      words=["APPROVED", "DENIED", "PENDING", "DENIED"])
    b.rig("ministry_forms", -94.0, y, belt0, length=belt1 - belt0, across=[x + 94.0 for x in STAMP_X], v=6.0, seed=1.0)
    c.node(-94.0, y, -42.6, JUMP, m=[shred, stamps])
    zs = [-28.0, -14.0, -2.0, 10.0, 22.0, 33.4]
    for k, z in enumerate(zs):
        c.node(-94.0, y, z, WALK, m=stamps)
    b.landmark(-94.0, 0.0, "the Stamp Hall")
    b.landmark(-94.0, -37.0, "the shredder")


# ========================================================== the pneumatic post
TUBE = ((-94.0, 76.6, 57.4), (-94.6, 79.6, 68.0), (-99.0, 90.0, 84.0), (-80.0, 101.0, 104.0), (-42.0, 95.0, 119.0),
        (-10.0, 68.0, 113.0), (3.0, 38.0, 97.0), (2.6, 20.0, 79.0), (-9.0, 12.0, 61.0), (-23.6, 9.0, 54.0), (-27.6, 8.8, 45.6),
        (-32.0, 8.6, 37.0))
TUBE_R = 4.2


def _brass_ring(b: ArenaArea, p: Sequence[float], d: Sequence[float], r: float, t: float = 1.0, colour: str = BRASS) -> None:
    yaw, pitch = math.atan2(d[0], d[2]), math.atan2(math.hypot(d[0], d[2]), d[1])
    b.add("torus", list(p), [r * 2.0, t, r * 2.0], colour, r=[pitch, yaw, 0.0], collide=False, material="metal")


def _post(c: Course, rng: random.Random) -> None:
    """The Dispatch Room at the south end of the Stamp Hall and the pneumatic
    tube out of it: round the west front, along the cliffs, down under the
    ruler and in at the cellar door."""
    b = c.b
    (x0, x1), y = WEST_X, WEST_Y
    z0, z1 = 36.0, 66.0
    c.deck(x0, x1, z0, z1, y, colour=CREAM, trim=BRASS, skip=("z0",), under=False)
    _bx(b, x0 + 1.0, x1 - 1.0, y - 3.0, y - DECK_T, z0 + 1.0, z1 - 1.0, TEAL_2)
    for i in range(4):
        for j in range(5):
            if (i + j) % 2 == 0:
                _bx(b, x0 + 0.4 + i * 5.9, x0 + 5.9 + i * 5.9, y, y + 0.06, z0 + 0.4 + j * 5.9, z0 + 5.9 + j * 5.9, MINT_2, collide=False)
    _rail(b, x0 + 0.5, z0 + 0.2, x0 + 0.5, z1 - 0.5, y)
    _rail(b, x1 - 0.5, z0 + 0.2, x1 - 0.5, z1 - 0.5, y)
    _rail(b, x0 + 0.65, z1 - 0.5, x1 - 0.65, z1 - 0.5, y)
    # pigeonholes and capsules, a dispatcher at a desk
    _all_over(_bx(b, x0 + 1.0, x0 + 3.2, y, y + 10.0, 40.0, 60.0, WOOD, decal="ministry_pigeonholes"))
    _bx(b, x0 + 0.8, x0 + 3.4, y + 10.0, y + 10.6, 39.8, 60.2, BRASS, material="metal")
    _bx(b, x1 - 6.4, x1 - 3.0, y, y + 3.4, 42.0, 50.0, MAHOGANY)
    _bx(b, x1 - 6.8, x1 - 2.6, y + 3.4, y + 3.8, 41.6, 50.4, WOOD_2)
    for k in range(4):
        b.cyl([x1 - 4.7, y + 4.5, 43.4 + k * 1.9], [1.3, 3.0, 1.3], (BRASS, RED, BRASS, TEAL)[k], r=[0.0, 0.0, math.pi / 2.0],
              collide=False, material="metal")
    _lamp(b, x1 - 3.8, y + 3.8, 49.5)
    b.rig("ministry_nodder", x1 - 2.0, y, 46.0, yaw=-math.pi / 2.0, seed=4.0)
    for px, pz in ((x0 + 2.4, 63.6), (x1 - 2.4, 63.6)):
        _pot(b, px, y, pz, 1.3)
    # the arch the tube starts at
    for s in (-1.0, 1.0):
        _bx(b, -94.0 + s * 7.4 - 1.0, -94.0 + s * 7.4 + 1.0, y, y + 15.0, 57.6, 59.6, RED)
        _bx(b, -94.0 + s * 7.4 - 1.3, -94.0 + s * 7.4 + 1.3, y, y + 1.2, 57.3, 59.9, BRASS, material="metal")
    _bx(b, -104.0, -84.0, y + 15.0, y + 17.4, 57.2, 60.0, RED)
    _bx(b, -104.4, -83.6, y + 17.4, y + 18.0, 56.8, 60.4, BRASS, material="metal")
    _sign(b, -94.0, y + 16.2, 57.2, 17.0, 1.9, "z-", "PNEUMATIC POST", PAPER, INK)
    c.node(-94.0, y, 44.0)
    ident = c.current((-94.0, y, 49.0), TUBE, (-34.0, 2.0, 22.0), r=TUBE_R, speed=50.0, how=JUMP, look="ministry_tube",
                      c=[GLASS, BRASS, RED, PAPER])
    # ---- the tube itself: glass between brass rings, all the way round
    pts, cum, _ = c._curve(TUBE, False, True)
    pts = [[p[0] - b.ox, p[1], p[2] - b.oz] for p in pts]
    _brass_ring(b, pts[0], (0.0, 0.25, 1.0), TUBE_R + 1.5, 2.0, RED)
    _brass_ring(b, pts[0], (0.0, 0.25, 1.0), TUBE_R + 0.7, 1.4)
    gap, last = 0.0, 0
    for i in range(1, len(pts)):
        p, q = pts[i - 1], pts[i]
        d = [q[k] - p[k] for k in range(3)]
        size = math.sqrt(sum(v * v for v in d)) or 1.0
        yaw, pitch = math.atan2(d[0], d[2]), math.atan2(math.hypot(d[0], d[2]), d[1])
        b.cyl([(p[k] + q[k]) / 2.0 for k in range(3)], [TUBE_R * 2.0, size + 0.5, TUBE_R * 2.0], GLASS, r=[pitch, yaw, 0.0],
              collide=False, material="glass", alpha=0.17)
        if cum[i] - gap >= 8.0 or i == len(pts) - 1:
            gap = cum[i]
            _brass_ring(b, q, d, TUBE_R + 0.35, 0.9, BRASS if last % 4 else RED)
            last += 1
    # the masts that hold it up, striped like a barrier, down into the cloud
    for want in (-99.0, -56.0, -24.0):
        x, ya, z = min((p for p in pts if p[1] > 70.0 and (want > -90.0) == (p[2] > 100.0)), key=lambda p: abs(p[0] - want))
        y1, n = ya - TUBE_R - 0.8, 0
        while y1 > -28.0:
            y0 = max(-28.0, y1 - 7.0)
            _bx(b, x - 0.55, x + 0.55, y0, y1, z - 0.55, z + 0.55, RED if n % 2 else PAPER)
            y1, n = y0, n + 1
        _bx(b, x - 1.5, x + 1.5, ya - TUBE_R - 1.6, ya - TUBE_R - 0.4, z - 1.5, z + 1.5, BRASS, material="metal")
    b.rig("ministry_capsules", pts[0][0], pts[0][1], pts[0][2], way=[[round(v, 2) for v in b.at(*p)] for p in pts[::2] + [pts[-1]]], n=5, v=50.0,
          seed=0.4)
    b.landmark(-94.0, 52.0, "the pneumatic post")
    # ---- out of it, in the Archives
    c.node(-31.0, 2.0, 16.0)
    c.checkpoint(-31.0, 2.0, 15.0, "the pneumatic post", yaw=math.pi * 0.75, r=5.0)
    return ident


def _through_the_archives(c: Course) -> None:
    """The line down the aisle: three rows of shelving on rails, each with
    one gap in it that slides from side to side, then the paternoster."""
    b = c.b
    y = 2.0
    reach, length, half = 7.0, 29.4, 4.6
    ids = []
    for k, x in enumerate(ROLLING):
        # one body, two blocks of shelving with the gap between them
        ident = c.mover([(x, y, 7.0 - reach), (x, y, 7.0 + reach)], speed=8.6, dwell=0.55, line=False, phase=(0.0, 1.5, 3.0)[k],
                        look="ministry_shelving", clock="hammer", c=["#7a5a3a", TEAL_2, BRASS, PAPER], n=1)
        entry = c.extra["machines"][ident]
        entry["body"] = [[0.0, half + length / 2.0, 5.0, length, 0.0, 15.0], [0.0, -half - length / 2.0, 5.0, length, 0.0, 15.0]]
        entry["gap"] = half
        ids.append(ident)
    c.node(-24.0, y, 7.0)
    c.node(-19.0, y, 7.0, WALK, m=ids[0])
    c.node(-2.4, y, 7.0, WALK, m=ids[1])
    c.node(15.6, y, 7.0, WALK, m=ids[2])
    c.node(33.6, y, 7.0)
    c.power(-2.0, y, 10.0)
    b.landmark(0.0, 6.0, "the Archives")


def _paternoster(c: Course) -> None:
    """The paternoster: sixteen open cabins on an endless chain, up one side
    and down the other, that never stop.  Step on, and step off at Permits."""
    b = c.b
    x, foot, head = LIFT_X, -8.0, 83.8
    ident = c.mover([(x, foot, LIFT_Z), (x, head, LIFT_Z), (x, head, -LIFT_Z), (x, foot, -LIFT_Z)], size=(8.0, 9.4), speed=8.6,
                    loop=True, curve=False, n=16, line=False, thick=0.8, look="ministry_paternoster", c=[WOOD, BRASS, RED, LAMP])
    # (a kind of the course's own: a mover that nudges you clear of the
    # doorways it is going past)
    at = b.at(43.4, 0.0, 0.0)
    c.extra["machines"][ident].update(k="ministry_lift", sill=at[0], shaft=at[2],
                                      floors=[2.0, 24.0] + [f[0] for f in FLOORS if f[0] <= 70.0])
    c.node(40.4, 2.0, LIFT_Z + 0.3)
    c.ride(ident, m=ident)
    c.node(39.4, 70.0, LIFT_Z + 0.3)
    b.landmark(LIFT_X, 0.0, "the paternoster")


def _permits(c: Course, rng: random.Random) -> None:
    """The third floor, Permits: round from the paternoster to the south
    side, past the tea trolleys, to the air mail desk on the light-well."""
    b = c.b
    y = 70.0
    # ---- the tea trolleys, round and round: up one side, back the other
    lane, back = 34.0, 42.4
    trolley = c.mover([(-47.0, y + 4.2, lane), (31.0, y + 4.2, lane), (31.0, y + 4.2, back), (-47.0, y + 4.2, back)], loop=True, curve=False,
                      speed=10.5, n=4, turn=True, beads=[(0.0, 2.3, 4.4), (0.0, -2.3, 4.4)], thick=4.1, line=False,
                      look="ministry_trolley", clock="laser", c=[BRASS, PAPER, RED, WOOD])
    for z in (lane, back):
        for dz in (-1.5, 1.5):
            _bx(b, -49.0, 33.0, y, y + 0.07, z + dz - 0.12, z + dz + 0.12, BRASS, collide=False, material="metal")
    # the south wall of it: doors to every sort of permit
    for x, words in ((-44.0, "PERMITS TO BREATHE IN"), (-32.0, "PERMITS TO BREATHE OUT"), (30.0, "PERMIT PERMITS"), (43.0, "PERMITS (EXPIRED)")):
        _bx(b, x - 2.6, x + 2.6, y, y + 9.0, 45.6, 46.0, MAHOGANY, collide=False)
        _bx(b, x - 3.0, x + 3.0, y + 9.0, y + 9.6, 45.4, 46.0, BRASS, collide=False, material="metal")
        _sign(b, x, y + 7.2, 45.6, 4.4, 1.6, "z-", words, PAPER, INK, depth=0.14)
        b.box([x + 1.9, y + 4.2, 45.5], [0.4, 0.4, 0.3], BRASS, collide=False, material="metal")
    _hung(b, 27.0, y + 10.4, 38.2, 16.0, 2.4, "z", "TEA TROLLEYS HAVE RIGHT OF WAY", y + 13.6, bg=YELLOW, fg=INK)
    for k in range(13):
        _bx(b, -47.0 + k * 6.2, -44.0 + k * 6.2, y, y + 0.05, 37.0, 39.4, RED if k % 2 else MINT_2, collide=False)
    for x in (-14.0, 0.0, 14.0):
        _bx(b, x - 3.2, x + 3.2, y + 1.5, y + 2.0, 45.0, 46.3, WOOD)
        for dx in (-2.6, 2.6):
            _bx(b, x + dx - 0.2, x + dx + 0.2, y, y + 1.5, 45.1, 46.2, INK_2, material="metal")
    _bx(b, 47.0, 53.8, y, y + 3.4, 32.0, 43.0, TEAL)                                             # the tea bar, in the corner
    _bx(b, 46.6, 54.0, y + 3.4, y + 3.9, 31.6, 43.4, MAHOGANY)
    b.cyl([50.0, y + 5.7, 34.6], [3.0, 3.6, 3.0], STEEL, material="metal")
    b.cyl([50.0, y + 7.7, 34.6], [2.0, 0.5, 2.0], BRASS, collide=False, material="metal")
    for k in range(7):
        b.box([48.0 + (k % 2) * 1.4, y + 4.25, 37.4 + k * 0.8], [0.8, 0.7, 0.8], (PAPER, MINT, PINKISH)[k % 3], collide=False)
    _sign(b, 54.0, y + 9.0, 37.4, 9.0, 2.6, "x-", "TEA. NO COFFEE.", RED, PAPER)
    b.rig("ministry_steam", 50.0, y + 8.0, 34.6, s=0.9)
    # ---- the air mail desk: the opening in the balustrade, the jetty
    dx0, dx1 = -3.0, 15.0
    _bx(b, dx0, dx1, y - 1.0, y - 0.02, VZ - 1.2, VZ, WOOD, studs=True)
    for x in (dx0, dx1):
        _bx(b, x - 0.4, x + 0.4, y, y + 11.0, VZ + 0.05, VZ + 0.85, RED, material="metal")
    _bx(b, dx0 - 0.4, dx1 + 0.4, y + 11.0, y + 12.8, VZ + 0.05, VZ + 0.85, RED)
    _sign(b, (dx0 + dx1) / 2.0, y + 11.9, VZ + 0.85, 15.0, 1.4, "z+", "AIR MAIL", RED, PAPER, frame="")
    _sign(b, (dx0 + dx1) / 2.0, y + 11.9, VZ + 0.05, 15.0, 1.4, "z-", "AIR MAIL", RED, PAPER, frame="")
    # ---- the line
    c.node(39.8, y, 20.0)
    c.node(40.2, y, 31.0)
    c.checkpoint(39.8, y, 37.6, "Permits", yaw=-math.pi / 2.0, r=3.6)
    c.node(37.0, y, 38.2, WALK, m=trolley)
    c.node(20.0, y, 38.2, WALK, m=trolley)
    c.node(2.8, y, 38.2, WALK, m=trolley)
    b.landmark(6.0, 38.0, "Permits")
    # ---- the paper planes: up round the light-well, down through the middle
    outer = [(6.0, 70.0, 20.6), (20.0, 72.6, 17.0), (27.4, 77.4, 4.0), (24.0, 82.0, -11.0), (10.0, 86.4, -19.6), (-8.0, 90.6, -20.4),
             (-23.0, 94.6, -13.0), (-27.6, 98.0, 2.0), (-24.0, 99.8, 14.6), (-12.0, 100.0, 20.6)]
    inner = [(3.0, 97.4, 17.4), (13.0, 92.0, 6.0), (8.0, 86.0, -7.0), (-7.0, 80.0, -7.6), (-15.0, 74.4, 3.0), (-9.0, 70.6, 16.6)]
    plane = c.mover(outer + inner, loop=True, stops=(0, len(outer) - 1), dwell=2.1, speed=17.0, n=4, turn=True, thick=0.7, line=False,
                    beads=[(0.0, 4.6, 3.4), (0.0, 0.6, 4.8), (0.0, -3.8, 4.8), (-3.9, -3.2, 4.2), (3.9, -3.2, 4.2)],
                    look="ministry_plane", clock="beat", c=[PAPER, SKYBLUE, RED, INK])
    c.extra["machines"][plane]["k"] = "ministry_plane"
    c.node(2.8, y, 29.9)
    c.ride(plane, at=(0.0, -3.2), m=plane)
    c.node(-15.2, ROOF, 31.4)
    c.power(-40.0, y, 38.2)
    b.landmark(6.0, 24.0, "air mail")


# ============================================================ the Minister's desk
def _roof(c: Course, rng: random.Random) -> None:
    """The roof ring: marble and mint, clipped hedges, flags at the corners,
    the balustrade round the light-well, a guard asleep on their feet."""
    b = c.b
    y = ROOF
    ex, ez = TX + 2.0, TZ + 2.0
    n = 0
    for i in range(16):
        for j in range(14):
            x, z = -52.5 + i * 7.0, -45.5 + j * 7.0
            if (i + j) % 2 or (abs(x) < VX + 3.6 and abs(z) < VZ + 3.6):
                continue
            _bx(b, x - 3.2, x + 3.2, y, y + 0.05, z - 3.2, z + 3.2, MINT, collide=False)
            n += 1
    for sz in (-1.0, 1.0):
        z = sz * (VZ + 0.45)
        spans = [(-VX - 0.6, VX + 0.6)] if sz < 0 else [(-VX - 0.6, -22.0), (-5.0, VX + 0.6)]
        for x0, x1 in spans:
            _rail(b, x0, z, x1, z, y)
    for sx in (-1.0, 1.0):
        x = sx * (VX + 0.45)
        _rail(b, x, -VZ - 0.15, x, VZ + 0.15, y)
    for x0, x1 in ((-22.0, -21.2), (-5.8, -5.0)):
        _bx(b, x0, x1, y, y + 9.0, VZ + 0.05, VZ + 0.85, RED, material="metal")
    _bx(b, -22.0, -5.0, y + 9.0, y + 10.6, VZ + 0.05, VZ + 0.85, RED)
    _bx(b, -22.0, -5.0, y - 1.0, y - 0.02, VZ - 1.2, VZ, WOOD, studs=True)
    _sign(b, -13.5, y + 9.8, VZ + 0.05, 12.0, 1.2, "z-", "ARRIVALS", RED, PAPER, frame="")
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x, z = sx * (ex - 3.4), sz * (ez - 4.4)
            _bx(b, x - 1.6, x + 1.6, y, y + 2.0, z - 1.6, z + 1.6, CREAM_2)
            b.box([x, y + 15.0, z], [0.6, 26.0, 0.6], BRASS, material="metal")
            b.box([x, y + 28.4, z], [1.4, 1.2, 1.4], BRASS, collide=False, material="metal")
            b.rig("ministry_flag", x, y + 24.0, z, w=9.0, h=6.0, c=RED if sx * sz > 0 else TEAL, seed=sx + sz * 2.0)
    for x0, x1, z0, z1 in ((-51.0, -28.0, 43.4, 46.4), (0.0, 48.0, 43.4, 46.4), (-48.0, 48.0, -47.0, -44.6)):
        _bx(b, x0, x1, y, y + 1.4, z0, z1, CREAM_2)
        _bx(b, x0 + 0.4, x1 - 0.4, y + 1.4, y + 4.2, z0 + 0.4, z1 - 0.4, FERN)
    _sign(b, -ex + 1.4, y + 1.7, 30.0, 14.0, 2.0, "x+", "THE MINISTER IS IN (A MEETING)", INK, YELLOW)
    # which way to go about it: a fingerpost on the way round from the planes
    b.box([-27.4, y + 4.4, 41.6], [0.5, 8.8, 0.5], BRASS, material="metal")
    b.box([-27.4, y + 9.0, 41.6], [1.0, 0.5, 1.0], BRASS_2, collide=False, material="metal")
    for yy, words, bg in ((7.6, "MINISTER", RED), (5.9, "NO ADMITTANCE", INK)):
        b.box([-30.6, y + yy, 41.6], [6.4, 1.4, 0.3], bg, collide=False)
        for facing, zz in (("z+", 41.75), ("z-", 41.45)):
            _sign(b, -30.5, y + yy, zz, 6.0, 1.2, facing, words, bg, PAPER, frame="", depth=0.07)
        b.wedge([-34.3, y + yy, 41.6], [1.4, 1.0, 0.3], bg, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    c.node(-20.0, y, 36.0)
    c.checkpoint(-33.0, y, 36.4, "the roof", yaw=-math.pi / 2.0, r=5.0)
    c.node(-35.0, y, 36.6)
    b.landmark(-33.0, 38.0, "the roof")


def _desk(c: Course, rng: random.Random) -> None:
    """The Minister's desk: mahogany and green leather, spanning the whole
    light-well.  Up the books at its corner; over the pencils; through the
    executive toy, whose end balls take it in turns; up the in-tray and down
    onto the form, where a pen the size of a tree signs you in."""
    b = c.b
    y0, top = ROOF, DESK
    # ---- the pedestals, their drawers, the slab, the leather
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 38.4, s * 55.4))
        _bx(b, x0, x1, y0, y0 + 1.2, -15.4, 15.4, MAHOGANY_2)
        _bx(b, x0 + 0.5, x1 - 0.5, y0 + 1.2, top - 2.4, -14.9, 14.9, MAHOGANY)
        for facing, z in (("z+", 14.9), ("z-", -14.9)):
            for k in range(3):
                ya = y0 + 3.7 + k * 4.0
                _board(b, (x0 + x1) / 2.0, ya, z, 14.4, 3.3, facing, MAHOGANY_2, depth=0.4)
                _board(b, (x0 + x1) / 2.0, ya, z, 3.6, 0.7, facing, BRASS, depth=0.9, material="metal")
    _bx(b, -58.0, 58.0, top - 2.4, top - 0.6, -17.0, 17.0, MAHOGANY)
    _bx(b, -58.5, 58.5, top - 2.0, top - 1.2, -17.5, 17.5, BRASS, material="metal")
    _bx(b, -58.0, 58.0, top - 0.6, top, -17.0, -14.6, MAHOGANY, studs=True)
    _bx(b, -58.0, 58.0, top - 0.6, top, 14.6, 17.0, MAHOGANY, studs=True)
    _bx(b, -58.0, -55.6, top - 0.6, top, -14.6, 14.6, MAHOGANY, studs=True)
    _bx(b, 55.6, 58.0, top - 0.6, top, -14.6, 14.6, MAHOGANY, studs=True)
    _bx(b, -55.6, 55.6, top - 0.6, top, -14.6, 14.6, LEATHER, studs=True)
    for z0, z1 in ((-14.2, -13.8), (13.8, 14.2)):
        _bx(b, -55.2, 55.2, top, top + 0.05, z0, z1, BRASS, collide=False, material="metal")
    for x0, x1 in ((-55.2, -54.8), (54.8, 55.2)):
        _bx(b, x0, x1, top, top + 0.05, -13.8, 13.8, BRASS, collide=False, material="metal")
    for x in range(-34, 35, 17):                              # what carries it over the light-well
        _bx(b, x - 0.7, x + 0.7, top - 4.0, top - 2.4, -16.0, 16.0, MAHOGANY_2)
    # ---- the books at the corner, a step each
    c.node(-46.8, y0, 40.6, JUMP)
    for k, (z0, z1, colour) in enumerate(((31.4, 38.6, LEDGERS[2]), (24.5, 31.3, LEDGERS[0]), (17.7, 24.4, LEDGERS[1]))):
        ya = y0
        for j in range(k + 1):
            yb = ya + 3.9
            _books(b, -53.0 + ((j + k) % 3) * 0.5, -40.6 + ((j + k) % 3) * 0.4, z0, z1, ya + 0.02, yb,
                   colour if j == k else LEDGERS[(k + j + 3) % 6], spine="x+" if (j + k) % 2 else "x-")
            ya = yb
        c.node(-46.8, ya, (z0 + z1) / 2.0, JUMP)
    # ---- on the desk: three pencils to hop, a rubber, an ink pot
    c.node(-46.8, top, 8.0)
    c.node(-42.0, top, 0.0, JUMP)
    for k, (x, colour, z0, z1) in enumerate(((-37.6, YELLOW, -13.0, 13.4), (-30.6, RED, -11.0, 14.0), (-23.6, SKYBLUE, -14.0, 11.0))):
        _bx(b, x - 1.1, x + 1.1, top, top + 2.2, z0, z1, colour)
        _bx(b, x - 1.25, x + 1.25, top, top + 2.35, z1 - 3.4, z1 - 2.0, STEEL, material="metal")
        _bx(b, x - 0.6, x + 0.6, top + 0.5, top + 1.7, z0 - 1.6, z0, "#f0d0a0")
        _bx(b, x - 0.25, x + 0.25, top + 0.85, top + 1.35, z0 - 2.4, z0 - 1.6, INK_2, collide=False)
    c.node(-34.1, top, 0.0, JUMP)
    c.node(-27.1, top, 0.0, JUMP)
    c.node(-19.6, top, 2.0)
    _bx(b, -50.0, -44.0, top, top + 5.4, -12.6, -7.4, INK)                                  # the ink pot
    _bx(b, -49.0, -45.0, top + 5.4, top + 6.6, -11.6, -8.4, INK_2)
    _bx(b, -49.6, -44.4, top + 6.6, top + 7.6, -12.2, -7.8, BRASS, material="metal")
    _sign(b, -44.0, top + 2.7, -10.0, 3.6, 2.4, "x+", "INK. NOT TEA.", PAPER, INK, frame="", depth=0.12)
    _bx(b, -50.0, -46.0, top, top + 2.0, -3.6, 1.6, "#ff9ab8", studs=True)                   # a rubber
    _bx(b, -50.2, -45.8, top, top + 2.1, -3.7, -1.4, "#5a8ae0")
    # ---- the executive toy
    cx = -9.0
    for x in (cx - 5.4, cx + 5.4):
        for z in (-16.2, 16.2):
            _bx(b, x - 0.5, x + 0.5, top, top + 21.0, z - 0.5, z + 0.5, STEEL, material="metal")
        _bx(b, x - 0.5, x + 0.5, top + 21.0, top + 22.0, -16.7, 16.7, STEEL, material="metal")
    for z in (-16.2, 16.2):
        _bx(b, cx - 4.9, cx + 4.9, top, top + 0.8, z - 0.5, z + 0.5, STEEL, material="metal")
    for k in (-1, 0, 1):                                     # the three in the middle never move
        b.sphere([cx, top + 3.3, k * 4.4], [4.4, 4.4, 4.4], STEEL, collide=False, material="metal")
        _bx(b, cx - 1.8, cx + 1.8, top + 1.4, top + 5.2, k * 4.4 - 2.2, k * 4.4 + 2.2, STEEL, alpha=0.0)
    cradle = c.machine("ministry_cradle", p=b.at(cx, top + 21.0, 0.0), len=17.7, r=2.2, off=8.8, amp=0.5, period=3.6, wide=5.4,
                       look="ministry_cradle", c=[STEEL, BRASS, RED, INK])
    c.node(-17.6, top, 13.3, WALK, m=cradle)
    c.node(-1.4, top, 13.3)
    b.landmark(cx, 0.0, "the executive toy")
    # ---- the telephone, ringing, along the back
    _bx(b, 0.0, 12.0, top, top + 5.0, -14.0, -5.0, INK_2)
    _bx(b, 1.6, 10.4, top + 5.0, top + 7.0, -12.6, -6.4, INK_2)
    b.cyl([6.0, top + 4.2, -4.7], [6.4, 0.7, 6.4], CREAM, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.cyl([6.0, top + 4.2, -4.3], [2.6, 0.5, 2.6], RED, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.rig("ministry_telephone", 6.0, top + 7.0, -9.5)
    # ---- the in-tray, the out-tray: files to climb
    trays = ((6.0, 14.0, 3.6, 14.4, (2.0, 3.9)), (15.0, 24.0, 0.0, 12.0, (2.0, 4.0, 3.9)))
    for x0, x1, z0, z1, layers in trays:
        ya = top
        for j, h in enumerate(layers):
            if j == 0:
                _bx(b, x0 - 0.4, x1 + 0.4, ya, ya + h, z0 - 0.4, z1 + 0.4, BRASS, material="metal")
            elif j == len(layers) - 1:
                _all_over(_bx(b, x0, x1, ya, ya + h - 0.8, z0, z1, PAPER, decal="ministry_ream"))
                _bx(b, x0 - 0.2, x1 + 0.2, ya + h - 0.8, ya + h, z0 - 0.2, z1 + 0.2, YELLOW if x0 < 10 else PINKISH, studs=True)
            else:
                _all_over(_bx(b, x0 + 0.2, x1 - 0.2, ya, ya + h, z0 + 0.2, z1 - 0.2, PAPER, decal="ministry_ream"))
            ya += h
    _sign(b, 10.0, top + 1.0, 14.8, 6.0, 1.4, "z+", "IN", RED, PAPER, frame="", depth=0.12)
    _sign(b, 19.5, top + 1.0, 12.4, 7.0, 1.4, "z+", "STILL IN", RED, PAPER, frame="", depth=0.12)
    c.node(1.6, top, 9.4, JUMP)
    c.node(9.6, top + 5.9, 8.6, JUMP)
    c.node(19.0, top + 9.9, 6.0, JUMP)
    # ---- the form: the one all this was for
    fx, fz = 39.0, 0.0
    _bx(b, 28.0, 54.0, top, top + 0.8, -13.2, 13.2, INK, studs=True)
    _bx(b, 29.2, 52.8, top + 0.8, top + 1.0, -12.4, 12.4, PAPER)
    for x0, x1 in ((28.0, 31.4), (50.6, 54.0)):
        for z0, z1 in ((-13.2, -9.8), (9.8, 13.2)):
            _bx(b, x0 - 0.1, x1 + 0.1, top + 0.8, top + 1.16, z0 - 0.1, z1 + 0.1, BRASS, collide=False, material="metal")
    _sheet(b, 41.0, top + 1.0, 0.0, 22.0, 20.0, "ministry_form0", yaw=-math.pi / 2.0)
    b.rig("ministry_pen", 47.0, top + 1.1, 3.0, rest_p=[50.0, top, -11.0])
    # (and for whoever is home, the Minister's own stamp to play with)
    box = _placed(b, 29.2, 52.8, 0.0, 1.0, -12.4, 12.4)
    c.machine("ministry_seal", rect=box[:2] + box[4:], y=top + 1.0, keep=22,
              words=["APPROVED", "DENIED", "LATE", "PENDING", "LOST", "MAYBE"])
    c.node(30.4, top + 1.0, 2.0)
    c.checkpoint(fx, top + 1.0, fz, "the signature line", yaw=math.pi / 2.0, r=6.4, finish=True)
    c.node(fx, top + 1.0, fz)
    c.power(-32.0, top, 8.0)
    b.landmark(fx, fz, "the signature line")
    b.landmark(-46.0, 2.0, "the Minister's desk")
    # ---- the lamp, the mug, the photograph, the nameplate, the cat
    lx = 25.0
    _bx(b, lx - 5.0, lx + 5.0, top, top + 1.4, -15.6, -8.6, BRASS_2, material="metal")
    _bx(b, lx - 0.8, lx + 0.8, top + 1.4, top + 24.0, -13.0, -11.4, BRASS, material="metal")
    _bx(b, lx - 13.0, lx + 13.0, top + 24.0, top + 25.0, -15.6, -4.6, BRASS, material="metal")
    _bx(b, lx - 12.4, lx + 12.4, top + 25.0, top + 29.0, -15.0, -5.2, "#2fc07c")
    _bx(b, lx - 9.0, lx + 9.0, top + 29.0, top + 31.0, -13.4, -6.8, "#2fc07c")
    _bx(b, lx - 11.6, lx + 11.6, top + 23.5, top + 24.0, -14.4, -5.8, LAMP, collide=False, material="neon")
    b.rig("ministry_lampglow", lx, top + 23.4, -10.0, w=22.0, h=22.0, d=8.0)
    b.cyl([53.0, top + 2.4, 13.6], [5.0, 4.8, 5.0], RED)
    b.cyl([53.0, top + 4.86, 13.6], [4.2, 0.1, 4.2], "#8a5a2a", collide=False)
    _bx(b, 55.4, 57.4, top + 1.4, top + 3.6, 13.0, 14.2, RED)
    b.rig("ministry_steam", 53.0, top + 5.0, 13.6, s=1.6)
    _bx(b, -6.0, 6.0, top, top + 3.2, 15.2, 16.6, WOOD)
    _sign(b, 0.0, top + 1.7, 16.6, 11.0, 2.0, "z+", "THE MINISTER", BRASS, INK, frame="")
    _bx(b, 53.4, 54.2, top, top + 8.0, -8.0, -1.0, BRASS, material="metal")
    _board(b, 53.4, top + 4.0, -4.5, 6.2, 7.2, "x-", CREAM, "ministry_portrait3", depth=0.12)
    b.rig("ministry_cat", 19.5, top + 9.9, 1.8, yaw=0.6)
    # ---- the chair: red leather, buttoned, and in the middle of the seat
    # the Minister, who is shorter than you were told
    _bx(b, -5.0, 5.0, y0, y0 + 2.0, -41.0, -31.0, BRASS_2, material="metal")
    _bx(b, -2.0, 2.0, y0 + 2.0, y0 + 15.0, -38.0, -34.0, BRASS, material="metal")
    _bx(b, -17.0, 17.0, y0 + 15.0, y0 + 20.0, -44.0, -25.0, RED, studs=True)
    _bx(b, -17.6, 17.6, y0 + 14.0, y0 + 15.0, -44.6, -24.4, MAHOGANY)
    _bx(b, -16.0, 16.0, y0 + 20.0, y0 + 56.0, -48.0, -44.0, RED)
    _bx(b, -13.0, 13.0, y0 + 56.0, y0 + 59.0, -47.8, -44.2, RED)
    _bx(b, -16.4, 16.4, y0 + 19.0, y0 + 57.0, -49.0, -48.0, MAHOGANY)
    for s in (-1.0, 1.0):
        a0, a1 = sorted((s * 17.0, s * 21.0))
        _bx(b, a0, a1, y0 + 20.0, y0 + 30.0, -46.0, -26.0, RED)
        _bx(b, a0 - 0.3, a1 + 0.3, y0 + 30.0, y0 + 31.2, -46.0, -25.6, MAHOGANY)
        a0, a1 = sorted((s * 16.0, s * 19.6))
        _bx(b, a0, a1, y0 + 31.2, y0 + 53.0, -47.4, -40.0, RED)
    for i in range(5):
        for j in range(5):
            u = -11.0 + i * 5.5 + (j % 2) * 2.75
            if u < 13.0:
                b.box([u, y0 + 27.0 + j * 6.4, -43.9], [1.1, 1.1, 0.5], BRASS, collide=False, material="metal")
    _bx(b, -3.4, 3.4, y0 + 20.0, y0 + 24.4, -32.0, -27.6, LEDGERS[2])
    b.rig("ministry_minister", 0.0, y0 + 24.4, -29.6)


# ================================================================ the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """A summer afternoon over the clouds: more paper stacks standing up out of
    them, other ministries a long way off, forms on the wind, some of which
    have learnt to fly."""
    b.rig("ss_cloudsea", 0.0, -24.0, 0.0, w=1000.0, d=940.0, n=120, wind=[1.8, 0.5], colour="#ffffff", shade="#cfe2f4", size=1.35)
    b.rig("ss_cloudsea", 0.0, -46.0, 0.0, w=1000.0, d=940.0, n=54, wind=[1.0, 0.3], colour="#e6f2fc", shade="#a8c4e4", size=1.8)
    # the files that never fitted: stacks and cabinets all round, near ones first
    near = ((-120.0, 58.0, 12.0, 9.0), (-134.0, 40.0, 30.0, 10.0), (-150.0, 20.0, 4.0, 12.0), (-126.0, 6.0, 44.0, 9.0), (-168.0, 44.0, 18.0, 8.0),
            (-60.0, 136.0, 14.0, 10.0), (-30.0, 142.0, 26.0, 9.0), (-14.0, 134.0, 6.0, 12.0), (-96.0, 134.0, 18.0, 9.0),
            (118.0, 118.0, 34.0, 10.0), (128.0, 92.0, 52.0, 9.0), (126.0, 60.0, 20.0, 12.0), (134.0, 30.0, 58.0, 9.0), (130.0, -6.0, 36.0, 11.0),
            (74.0, 142.0, 20.0, 10.0), (40.0, 144.0, 34.0, 9.0), (72.0, -76.0, 38.0, 10.0), (40.0, -84.0, 50.0, 9.0), (12.0, -92.0, 24.0, 12.0),
            (-24.0, -88.0, 44.0, 9.0), (-58.0, -84.0, 30.0, 10.0), (-128.0, -40.0, 52.0, 10.0), (-134.0, -76.0, 26.0, 12.0), (110.0, -84.0, 30.0, 11.0))
    for x, z, top, w in near:
        _stack(b, x, z, w, w * rng.uniform(0.85, 1.1), top, -32.0, rng, solid=False, loose=0.9)
    for k in range(30):
        a = k / 30.0 * math.tau + rng.uniform(-0.08, 0.08)
        d = rng.uniform(230.0, 420.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        w = rng.uniform(16.0, 34.0)
        top = rng.uniform(20.0, 120.0)
        if k % 3 == 0:
            n = 3 + k % 4
            y = -40.0
            for j in range(n):
                h = (top + 40.0) / n
                _all_over(b.box([x, y + h / 2.0, z], [w - j * 1.6, h, w - j * 1.2], (MINT, MINT_2, TEAL)[(k + j) % 3], collide=False,
                                decal="ministry_drawers"))
                y += h
        elif k % 3 == 1:
            y = -40.0
            while y < top:
                h = rng.uniform(7.0, 18.0)
                _all_over(b.box([x + rng.uniform(-1.5, 1.5), y + h / 2.0, z + rng.uniform(-1.5, 1.5)], [w, h, w * 0.8],
                                rng.choice((PAPER, PAPER, CREAM, YELLOW, PINKISH)), collide=False, decal="ministry_ream"))
                y += h
        else:
            # another ministry
            b.box([x, (top - 40.0) / 2.0, z], [w, top + 40.0, w], CREAM_2, collide=False)
            b.box([x, top + 4.0, z], [w * 0.7, 8.0, w * 0.7], CREAM, collide=False)
            b.box([x, top + 9.0, z], [w * 0.74, 2.0, w * 0.74], (RED, TEAL, INK)[k % 3], collide=False)
            facing = ("x-" if x > 0 else "x+") if abs(x) > abs(z) else ("z-" if z > 0 else "z+")
            ox, oz = OUT[facing]
            for j in range(4):
                for i in (-1.0, 0.0, 1.0):
                    u = i * w * 0.3
                    _board(b, x + ox * w / 2.0 + (0.0 if ox else u), top - 10.0 - j * 16.0, z + oz * w / 2.0 + (u if ox else 0.0),
                           w * 0.2, 9.0, facing, SKYBLUE, "ministry_win1", depth=0.6)
    for k in range(12):
        a = k / 12.0 * math.tau + 0.2
        d = rng.uniform(430.0, 560.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        for j in range(3):
            b.sphere([x + rng.uniform(-24.0, 24.0), 6.0 + j * 26.0, z + rng.uniform(-24.0, 24.0)], [120.0 - j * 26.0, 46.0, 84.0 - j * 16.0],
                     "#ffffff" if j else "#e2eefa", collide=False)
    b.rig("ministry_storm", 0.0, 70.0, 0.0, r=120.0, n=60)
    b.rig("ministry_birds", -30.0, 96.0, 60.0, r=90.0, n=9, seed=1.0)
    b.rig("ministry_birds", 60.0, 120.0, -60.0, r=70.0, n=7, seed=4.0)
    b.rig("ministry_folding", -112.0, 48.0, 70.0, seed=0.0)
    b.rig("ministry_folding", 20.0, 100.0, 96.0, seed=3.0)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(1655)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    c = Course(b, THEME)
    # ---- the building first (it has no part in the line)
    _tower(c, rng)
    _light_well(c, rng)
    _paternoster_shaft(c)
    _archives(c, rng)
    _cliffs(c, rng)
    # ---- and the way through it, in order
    _reception(c, rng)
    _stacks(c, rng)
    _climb_the_cliffs(c)
    _typewriter(c, rng)
    _pool(c, rng)
    _corridor(c, rng)
    _terrace(c, rng)
    _stamp_hall(c, rng)
    _post(c, rng)
    _through_the_archives(c)
    _paternoster(c)
    _permits(c, rng)
    _roof(c, rng)
    _desk(c, rng)
    # whatever somebody might land on under the course, and only be able to
    # jump off again: returned to sender as well
    c.machine("ministry_return", e="returned", zones=[_placed(b, *z) for z in (
        (-194.0, -119.0, -30.0, 17.0, 60.0, 148.0), (-119.0, -82.6, -30.0, 19.0, 84.0, 120.0), (-82.6, -12.0, -30.0, 26.0, 98.6, 118.0),
        (7.4, 10.1, 45.0, 54.0, 62.0, 131.0), (7.4, 90.0, 45.0, 54.0, 126.7, 131.0), (7.4, 84.0, 45.0, 54.0, 60.0, 65.9))])
    b.rig("ministry_alarms", 0.0, 0.0, 0.0, lamps=[b.at(*q) for q in (
        (-140.0, 38.6, 89.0), (-140.0, 38.6, 119.0), (28.0, 75.0, 86.0), (68.0, 75.0, 86.0), (96.0, 83.4, 104.0), (96.0, 83.4, 40.0),
        (96.0, 83.4, 12.0), (-94.0, 88.8, -20.0), (-94.0, 88.8, 8.0), (-94.0, 88.8, 34.0), (-18.0, 97.6, 27.0), (18.0, 97.6, 27.0),
        (-18.0, 97.6, -27.0), (18.0, 97.6, -27.0), (40.0, 81.6, 20.0), (-31.0, 20.6, 16.0), (16.0, 20.6, 7.0))])
    b.camera(-186.0, 92.0, 176.0, -40.0, 48.0, 40.0)
    b.camera(-116.0, 74.0, 150.0, -10.0, 60.0, 60.0)
    b.camera(-20.0, 116.0, 150.0, 48.0, 62.0, 70.0)
    b.camera(150.0, 112.0, 96.0, 60.0, 66.0, 0.0)
    b.camera(-160.0, 112.0, -40.0, -80.0, 72.0, 20.0)
    b.camera(-30.0, 92.0, 24.0, 20.0, 66.0, -20.0)
    b.camera(-74.0, 142.0, 50.0, 4.0, 116.0, 0.0)
    c.done(fall_y=-4.0, twist="deadline", twist_every=[40.0, 56.0], twist_for=20.0, warn=3.0, round_seconds=290.0, accent=RED,
           twist_rates={"hammer": 1.5, "laser": 1.45, "beat": 1.25},
           twist_text={"warn": "IT IS FIVE TO FIVE", "warnSub": "Somebody has looked at the clock...", "on": "FIVE TO FIVE!",
                       "onSub": "Everybody panics: the stamps, the keys and the forms speed up", "off": "The clock has been put back",
                       "colour": RED, "chip": "FIVE TO FIVE"})
