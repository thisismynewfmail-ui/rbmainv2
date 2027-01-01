"""Fridge Magnet Mountain: a kitchen the size of a mountain range at breakfast
time, and you are four centimetres tall.

The race leaves a bread board on the kitchen island and has the front of the
world's biggest fridge ahead of it: two hundred units of mint enamel in the
morning sun, a cliff with a child's magnets, a shopping list, a crayon
drawing and somebody's holiday souvenirs for its ledges.  Over the sink --
somebody has knocked a mug of coffee into it -- on whatever **biscuits** come
by; up a sliced loaf onto the **toaster**, stand on the toast, down it goes
into the glow, and *ding*: it fires you across the kitchen onto the door.
Along the **letters** (SEE FOOD) while each one is blue: the red ones kick.
Three round **magnets** catch you and throw you up the door; through the tomb
of a souvenir from abroad (mind the mummy's bandage), up a strip of
**magnetic tape** in its pylon, over the shaft and up the **rainbow** of a
child's drawing with the crayons rolling down it; down the **shopping list**.
Then wait for it: somebody enormous in a dressing gown keeps opening the fridge
to see whether anything new to eat has turned up.  The door swings, the light
comes on, a **shelf slides out** -- get on it, and it takes you in.

Inside everything is blue and cold: the **eggs** that crack under you (they
have written something in magnets; they would like help), a jelly to bounce
on, a tunnel through a cheese with **mice** in it, a **straw** that slurps you
up out of the spilt milk, frozen **peas** rolling over the ice, the salad
**spinner** -- and the fan that blows you out of the vent onto the dusty top
nobody has cleaned since they moved in, where the **dust bunnies** live, to a
castle made of a cereal box and the birthday balloon that got away.

The twist, **POLARITY FLIP**: the magnets change their minds.  Red holds, blue
kicks, and they do it quicker.

        z-                       (seen from above; x to the right)
        +--back wall: tiles, kettle, clock--------------- oven 12:00 --+
        | hob |  +=========== THE FRIDGE ============+  | larder       |
        | and |  | left side, shut | S1 S2 S3 inside |  |              |
        | jars|  +=== left door ===+== right door ===o  |   somebody   |
        |     |   tray S E E F O O D [handle] shelf  |  |  in a dressing
        | w   |                                      |  |     gown     |
        | i   |     toaster (loaf stairs)            '  |              |
        | n   |  +--------- the island -----------+     |              |
        | d   |  | sink: coffee, three lanes of   |     |              |
        | o   |  | biscuits                       |                    |
        | w   |  | the bread board: START         |                    |
        +-----+--+--------------------------------+-- the breakfast table

    start (-19,24,129) -> the sink (biscuits) -> the loaf -> the toaster (39)
    the tray CP1 (-86,44) -> SEE FOOD (46..58) -> three magnets -> CP2 (-40,94)
    the tomb -> the tape (122) -> the rainbow (136) -> CP3 (4,122) -> the list
    the handle (92) -> the shelf -> CP4 (32,92,-97) -> eggs, jelly -> the cheese
    (114) -> the straw -> peas, spinner (136) -> CP5 -> the fan -> the top (160)
    -> FINISH on the cereal castle (37,176,-99)
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ....worlds.area_rules.sky_sprint import fridge as _rules  # noqa: F401  (its machines, for Course.ride to ask)
from ..kit import ArenaArea, letters
from .common import JUMP, PAD, WALK, Course

HALF = (190.0, 150.0)
SKY = {"top": "#86c8f4", "horizon": "#ffe6b4", "sun": [-0.46, 0.52, 0.72], "clouds": 0.5, "tint": "#fff2d8"}
AMBIENT = "#fff2e0"
GROUND = "#d8c8a8"
FOG = 900.0

# ----------------------------------------------------------------- the paints
MINT, MINT_LIGHT, MINT_DARK, MINT_DEEP = "#9fe3cb", "#c4f2e2", "#6fc3a8", "#3f8f78"
CREAM, CREAM_DARK = "#fff4dc", "#e8d6b0"
CHROME, STEEL, IRON = "#dfe6ee", "#b4bcc8", "#4a5058"
RED, BLUE, YELLOW, GREEN = "#e8352b", "#1f6fe0", "#ffd21a", "#34b24a"
ORANGE, PURPLE, PINK, TEAL = "#ff8b1f", "#8f48d8", "#ff72b0", "#17b8b2"
WOOD, WOOD_DARK, WOOD_LIGHT = "#dca468", "#a86f3c", "#f0c48c"
FROST, ICE, ICE_MID, ICE_DEEP, ICE_SHADE = "#f2fbff", "#cdeaff", "#9fd4fa", "#5fa8ea", "#2f6cb8"
COFFEE, CREMA = "#4a2410", "#c08a4c"
CRUST, CRUMB = "#a9642a", "#f8e0ac"
CHEESE, CHEESE_LIGHT, CHEESE_DEEP, CHEESE_DARK = "#ffcb38", "#ffdf74", "#eaa820", "#b87a14"
SAND, SAND_LIGHT, SAND_DARK = "#e8c078", "#f6dca0", "#b98d48"
WALL_YELLOW, SKIRT = "#ffe3a4", "#fffaf0"
INK = "#22262c"
RAINBOW = ("#ff4a3d", "#ff9a2e", "#ffe03a", "#4cc85a", "#3d8bff")

THEME = {"deck": "#f4f0e6", "trim": CHROME, "trim_m": "metal", "under": STEEL, "post": MINT_DARK, "stone_a": CREAM,
         "stone_b": ICE, "rail": CHROME, "arch": RED, "finish": "#ffb81c", "glow": "#fff2b0", "pad": "#ff5a4a",
         "boost": "#3ad8ff", "belt": STEEL, "roller": CHROME, "hub": CHROME, "start": WOOD_LIGHT, "gate": "#ff8a3a",
         "look": "", "ring": CHROME, "grate": CHROME,}

# ------------------------------------------------------------------ the levels
FLOOR = -92.0                        # the kitchen floor
TABLE = 22.8                         # the island's top
FACE = -26.0                         # the front of the fridge's doors (z)
S1, S2, S3 = 92.0, 114.0, 136.0      # its shelves
TOP = 160.0                          # the top of it
CEILING = 250.0
FALL = 13.0
FX0, FX1 = -112.0, 96.0              # the fridge, side to side
FZ0, FZ1 = -130.0, -36.0             # and front to back (the doors stand in front)
SPLIT = 20.0                         # where its two doors meet
IX0, IX1, IZ0 = -45.0, 89.0, -123.0  # the inside, behind the right-hand door


# ================================================================ helpers
def _b(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
       **kw: Any) -> Dict[str, Any]:
    """A box from corner to corner."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def _printed(part: Dict[str, Any]) -> Dict[str, Any]:
    """Its picture goes all over it, not only on the side that faces +z."""
    part["dw"] = 1
    return part


def _sheet(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z: float, decal: str, colour: str = "#ffffff",
           t: float = 0.14, **kw: Any) -> Dict[str, Any]:
    """Something flat and printed on a wall that faces +z."""
    return _b(b, x0, x1, y0, y1, z, z + t, colour, decal=decal, collide=False, **kw)


def _text(text: str, background: str, colour: str, w: float, h: float) -> str:
    return "t~%s~%s~%s~%.2f" % (text, background, colour, max(0.25, w / h))


def _ring(b: ArenaArea, p: Sequence[float], d: float, t: float, colour: str, r: Optional[Sequence[float]] = None,
          **kw: Any) -> None:
    b.add("torus", p, [d, t, d], colour, r=r, collide=False, **kw)


def _line(b: ArenaArea, pts: Sequence[Sequence[float]]) -> Tuple[List[List[float]], List[float]]:
    """A runner's line, placed: its points, and how far along each of them is."""
    placed = [b.at(*p) for p in pts]
    cum = [0.0]
    for p, q in zip(placed, placed[1:]):
        cum.append(round(cum[-1] + math.dist(p, q), 4))
    return placed, cum


def _runner(c: Course, paths: Sequence[Sequence[Sequence[float]]], look: str, period: float, v: float, r: float,
            w: float, phase: float = 0.0, seq: Optional[Sequence[int]] = None,
            lanes: Optional[Sequence[float]] = None, **more: Any) -> int:
    """Something that comes along a line at you (app/game/worlds/area_rules/
    sky_sprint/fridge.py)."""
    lines = [_line(c.b, p) for p in paths]
    if lanes is not None:
        lanes = [lanes[0] + c.b.oz, lanes[1] + c.b.oz]
    return c.machine("fridge_runner", paths=[q[0] for q in lines], cums=[q[1] for q in lines], period=period, v=v,
                     r=r, w=w, ph=round(phase, 3), seq=list(seq) if seq else None, lanes=lanes, look=look, **more)


def _fronts(b: ArenaArea, face: str, at: float, u0: float, u1: float, v0: float, v1: float, n: int, colour: str,
            knob: str = CHROME, gap: float = 1.2, low: bool = False) -> None:
    """``n`` cupboard doors along a cupboard's face (as the kit's letters have
    it: "z+" looks along +z), each with its panel and its knob."""
    out = 1.0 if face[1] == "+" else -1.0
    w = (u1 - u0 - gap * (n + 1)) / n
    for k in range(n):
        a = u0 + gap + k * (w + gap)
        kv = v1 - 5.0 if not low else v0 + 5.0
        ku = a + (w - 3.0 if k % 2 == 0 else 3.0)
        for (p0, p1, q0, q1, t0, t1, col) in ((a, a + w, v0, v1, 0.0, 1.2, colour),
                                              (a + 2.4, a + w - 2.4, v0 + 2.4, v1 - 2.4, 1.2, 1.5, None),
                                              (ku - 1.1, ku + 1.1, kv - 1.1, kv + 1.1, 1.2, 3.4, knob)):
            tone = col or _shade(colour, -0.07)
            lo, hi = sorted((at + out * t0, at + out * t1))
            kw = {"material": "metal"} if col == knob else {}
            if face[0] == "z":
                _b(b, p0, p1, q0, q1, lo, hi, tone, collide=False, **kw)
            else:
                _b(b, lo, hi, q0, q1, p0, p1, tone, collide=False, **kw)


def _shade(colour: str, k: float) -> str:
    """A paint darkened (k < 0) or lightened."""
    v = [int(colour[i:i + 2], 16) for i in (1, 3, 5)]
    to = 0 if k < 0 else 255
    return "#" + "".join("%02x" % max(0, min(255, int(round(c + (to - c) * abs(k))))) for c in v)


def _jar(b: ArenaArea, x: float, y: float, z: float, r: float, h: float, fill: str, lid: str, label: str = "",
         ink: str = INK) -> None:
    """A jar: what is in it, the glass round it, a lid and a label."""
    b.cyl([x, y + h * 0.42, z], [r * 1.8, h * 0.8, r * 1.8], fill)
    b.cyl([x, y + h / 2.0, z], [r * 2.0, h, r * 2.0], "#e8f8ff", material="glass", alpha=0.3, collide=False)
    b.cyl([x, y + h + r * 0.22, z], [r * 1.9, r * 0.44, r * 1.9], lid)
    if label:
        w = r * 1.35
        b.box([x, y + h * 0.45, z + r * 0.93], [w, h * 0.42, r * 0.2], "#fffaf0", collide=False,
              decal=_text(label, "#fffaf0", ink, w, h * 0.42))


# ================================================================ the kitchen
def _room(b: ArenaArea) -> None:
    """The four walls, the chequered floor a long way down, the ceiling and
    its beams, the window over the worktop with the garden in it and the
    French windows at the far end of the room."""
    x0, x1, z0, z1 = -232.0, 280.0, -142.0, 370.0
    for i in range(8):
        for j in range(8):
            a, d = x0 + i * 64.0, z0 + j * 64.0
            _printed(_b(b, a, a + 64.0, FLOOR - 2.0, FLOOR, d, d + 64.0, "#f6ead2", decal="fridge_floor",
                        collide=False))
    # the back wall, the right-hand one, the far one round the French windows
    _b(b, x0 - 4.0, x1 + 4.0, FLOOR, CEILING, z0 - 4.0, z0, WALL_YELLOW)
    _b(b, x1, x1 + 4.0, FLOOR, CEILING, z0, z1, _shade(WALL_YELLOW, -0.05))
    for a, d, lo, hi in ((x0, -150.0, FLOOR, CEILING), (150.0, x1, FLOOR, CEILING), (-150.0, 150.0, 176.0, CEILING)):
        _b(b, a, d, lo, hi, z1, z1 + 4.0, _shade(WALL_YELLOW, -0.03))
    # the left-hand wall, round the window
    w0, w1, v0, v1 = -78.0, 92.0, 44.0, 186.0
    _b(b, x0 - 4.0, x0, FLOOR, v0, z0, z1, WALL_YELLOW)
    _b(b, x0 - 4.0, x0, v1, CEILING, z0, z1, WALL_YELLOW)
    _b(b, x0 - 4.0, x0, v0, v1, z0, w0, WALL_YELLOW)
    _b(b, x0 - 4.0, x0, v0, v1, w1, z1, WALL_YELLOW)
    # stripes on the paper over the tiles, a picture rail, the skirting
    for k in range(13):
        a = x0 + 10.0 + k * 40.0
        _b(b, a, a + 12.0, 118.0, 214.0, z0, z0 + 0.3, "#ffd98c", collide=False)
    _b(b, x0, x1, 214.0, 218.0, z0, z0 + 1.6, SKIRT, collide=False)
    _b(b, x0, x0 + 1.6, 214.0, 218.0, z0 + 1.6, z1, SKIRT, collide=False)
    _b(b, x1 - 1.6, x1, 214.0, 218.0, z0 + 1.6, z1, SKIRT, collide=False)
    _b(b, x0, x1, 218.0, CEILING, z0, z0 + 0.6, "#fff4d8", collide=False)
    _b(b, x1 - 2.0, x1, FLOOR, FLOOR + 14.0, z0, z1, SKIRT, collide=False)
    _b(b, x0, x0 + 2.0, FLOOR, FLOOR + 14.0, 260.0, z1, SKIRT, collide=False)
    # the ceiling, its beams, the lamp over the breakfast table
    _b(b, x0, x1, CEILING, CEILING + 4.0, z0, z1, "#fff8ea")
    for k in range(7):
        a = z0 + 34.0 + k * 74.0
        _b(b, x0, x1, CEILING - 9.0, CEILING, a, a + 9.0, WOOD_DARK, collide=False)
    # the window's frame, its bars and the sill (a deep one)
    _b(b, x0 - 6.0, x0 + 14.0, v0 - 4.0, v0 + 0.4, w0 - 6.0, w1 + 6.0, SKIRT)
    for a, d in ((w0 - 6.0, w0 + 0.4), (w1 - 0.4, w1 + 6.0)):
        _b(b, x0 - 5.0, x0 + 3.0, v0 + 0.4, v1 + 6.0, a, d, SKIRT)
    _b(b, x0 - 5.0, x0 + 3.0, v1 - 0.4, v1 + 6.0, w0 + 0.4, w1 - 0.4, SKIRT)
    for k in (1, 2):
        a = w0 + (w1 - w0) * k / 3.0
        _b(b, x0 - 3.0, x0 - 1.0, v0 + 0.4, v1 - 0.4, a - 1.6, a + 1.6, SKIRT)
    _b(b, x0 - 3.2, x0 - 0.8, 128.0, 131.2, w0 + 0.4, w1 - 0.4, SKIRT)
    # the garden: a lawn, a hedge, hills, an apple tree
    _b(b, -470.0, x0 - 6.0, 6.0, 10.0, -330.0, 330.0, "#7ed35a", collide=False)
    _b(b, -338.0, -324.0, 10.0, 46.0, -300.0, 300.0, "#3f9a42", collide=False)
    for k, (gx, gz, d, h, col) in enumerate(((-460.0, -150.0, 300.0, 150.0, "#8fd86a"),
                                             (-500.0, 70.0, 380.0, 190.0, "#6cc258"),
                                             (-450.0, 260.0, 280.0, 130.0, "#9be07a"))):
        b.sphere([gx, 14.0, gz], [d * 0.5, h, d], col, collide=False)
    b.box([-296.0, 34.0, -34.0], [9.0, 52.0, 9.0], WOOD_DARK, collide=False)
    for ox, oy, oz, s in ((0.0, 74.0, 0.0, 58.0), (4.0, 56.0, 26.0, 40.0), (2.0, 60.0, -28.0, 42.0),
                          (0.0, 98.0, 6.0, 38.0)):
        b.box([-296.0 + ox, oy, -34.0 + oz], [s * 0.8 + oz * 0.013, s * 0.7 + oz * 0.011, s], "#4fb84a" if s > 41.0
              else "#66c95c", collide=False, studs=True)
    for ay, az in ((62.0, -28.0), (80.0, -20.0), (66.0, -52.0), (96.0, -38.0), (88.0, -48.0)):
        b.box([-273.6, ay, az], [6.0, 6.0, 6.0], RED, collide=False)
    # the French windows: gold morning behind the panes
    _b(b, -156.0, 156.0, FLOOR, 180.0, z1 + 11.0, z1 + 12.0, "#fff0c0", collide=False)
    _b(b, -150.0, 150.0, FLOOR, 176.0, z1 + 10.0, z1 + 11.0, "#fff0c0", material="neon", collide=False)
    for k in range(6):
        a = -150.0 + k * 60.0
        _b(b, a - 4.0, a + 4.0, FLOOR + 0.1, 175.9, z1 - 1.0, z1 + 10.0, SKIRT, collide=False)
    for y in (FLOOR + 4.0, -20.0, 46.0, 112.0, 172.0):
        _b(b, -146.0, 146.0, y - 2.5, y + 2.5, z1 + 1.0, z1 + 8.0, SKIRT, collide=False)
    b.rig("fridge_curtain", -154.0, 180.0, z1 - 6.0, w=52.0, h=262.0, side=-1)
    b.rig("fridge_curtain", 154.0, 180.0, z1 - 6.0, w=52.0, h=262.0, side=1, seed=2.0)
    b.rig("fridge_curtain", x0 + 7.0, 190.0, w0 - 10.0, w=34.0, h=150.0, side=-1, yaw=-math.pi / 2.0, seed=1.0)
    b.rig("fridge_curtain", x0 + 7.0, 190.0, w1 + 10.0, w=34.0, h=150.0, side=1, yaw=-math.pi / 2.0, seed=3.0)
    b.rig("fridge_cat", x0 - 16.0, 58.0, 20.0, yaw=math.pi / 2.0, s=30.0)
    b.rig("fridge_sunbeams", x0 + 4.0, 130.0, 8.0, w=150.0, h=120.0, len=330.0)
    b.rig("fridge_motes", -40.0, 90.0, 60.0, r=150.0, n=70)


def _units(b: ArenaArea) -> None:
    """The fitted kitchen round the fridge: tiles, worktops and cupboards, the
    hob with the kettle on, the oven stack (its clock has never been set), the
    shelf of jars, the clock, the worktop under the window."""
    z0 = -142.0
    for i in range(3):
        for j in range(2):
            _sheet(b, -232.0 + i * 39.0, -193.0 + i * 39.0, 24.0 + j * 46.0, 70.0 + j * 46.0, z0, "fridge_tiles",
                   "#eaf6ff", 0.9)
    for j in range(2):
        _sheet(b, 208.0, 280.0, 24.0 + j * 46.0, 70.0 + j * 46.0, z0, "fridge_tiles", "#eaf6ff", 0.9)
    for k in range(4):                                    # and along the window wall, under the sill
        b.box([-231.55, 32.0, -120.0 + k * 58.0], [58.0, 18.0, 0.9], "#eaf6ff", r=[0.0, math.pi / 2.0, 0.0],
              collide=False, decal="fridge_tiles")
    # the corner run: the hob and the kettle; and the long one under the window
    for x0, x1, a, d, face, n in ((-232.0, -120.0, -141.0, -66.0, "z+", 3), (-232.0, -166.0, -66.0, 250.0, "x+", 8)):
        _b(b, x0, x1 - (0.0 if face == "z+" else 4.0), FLOOR + 9.0, 18.0, a, d - (4.0 if face == "z+" else 0.0),
           "#fff8ec")
        _b(b, x0, x1 - (4.0 if face == "z+" else 9.0), FLOOR, FLOOR + 9.0, a, d - (9.0 if face == "z+" else 0.0), INK)
        _b(b, x0, x1, 18.0, 22.0, a, d, WOOD, studs=True)
        if face == "z+":
            _fronts(b, face, d - 4.0, x0 + 66.0, x1, FLOOR + 10.0, 17.0, 1, "#ffb9a0")
        else:
            _fronts(b, face, x1 - 4.0, a + 2.0, d - 2.0, FLOOR + 10.0, 17.0, n, "#ffb9a0")
    # the hob, the kettle on it
    _b(b, -192.0, -132.0, 22.0, 23.0, -132.0, -76.0, INK)
    for hx, hz, r in ((-177.0, -118.0, 11.0), (-147.0, -118.0, 9.0), (-177.0, -92.0, 9.0), (-147.0, -92.0, 12.0)):
        b.cyl([hx, 23.3, hz], [r * 2.0, 0.6, r * 2.0], IRON, material="metal")
        _ring(b, [hx, 23.7, hz], r * 1.7, 1.2, "#ff6a2a" if hz > -100.0 and hx > -150.0 else "#2c3036",
              material="neon" if hz > -100.0 and hx > -150.0 else "")
    b.cyl([-147.0, 32.0, -92.0], [23.0, 16.0, 23.0], RED)
    b.sphere([-147.0, 40.0, -92.0], [23.0, 12.0, 23.0], RED, collide=False)
    b.cyl([-147.0, 46.5, -92.0], [6.0, 1.6, 6.0], INK, collide=False)
    b.sphere([-147.0, 48.6, -92.0], [4.0, 4.0, 4.0], INK, collide=False)
    b.box([-133.0, 36.0, -92.0], [13.0, 4.0, 4.0], RED, r=[0.0, 0.0, 0.7], collide=False)
    b.add("torus", [-147.0, 48.0, -92.0], [22.0, 9.0, 22.0], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.rig("fridge_kettle", -127.0, 42.0, -92.0)
    # a shelf over the hob: jars with their labels, and the cookery books
    _b(b, -230.0, -124.0, 126.0, 129.0, -141.0, -118.0, WOOD, studs=True)
    for sx in (-222.0, -132.0):
        _b(b, sx, sx + 3.0, 112.0, 126.0, -141.0, -122.0, WOOD_DARK)
    for k, (label, fill, lid) in enumerate((("FLOUR", "#fbf6ea", RED), ("SUGAR", "#ffffff", BLUE),
                                            ("TEA", "#7a4a26", GREEN), ("PASTA", "#ffdf8a", ORANGE),
                                            ("BEANS", "#c4532e", TEAL))):
        _jar(b, -217.0 + k * 19.0, 129.0, -130.0, 7.6, 22.0, fill, lid, label)
    # what hangs under it: a rail, and the ladles and the whisk that swing on it
    b.cyl([-177.0, 110.0, -136.0], [1.6, 86.0, 1.6], CHROME, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    for sx in (-216.0, -138.0):
        _b(b, sx - 0.8, sx + 0.8, 109.0, 111.0, -141.9, -135.4, CHROME, material="metal", collide=False)
    b.rig("fridge_utensils", -177.0, 110.0, -134.6, w=74.0)
    # the cupboards up there, and the clock on the other side of the oven
    _b(b, -230.0, -124.0, 150.0, 210.0, -141.0, -112.0, "#fff8ec")
    _fronts(b, "z+", -112.0, -229.0, -125.0, 152.0, 208.0, 3, "#ffb9a0", low=True)
    b.rig("fridge_clock", 236.0, 158.0, -140.6, r=20.0)
    b.cyl([236.0, 158.0, -141.0], [46.0, 3.0, 46.0], RED, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the oven stack on the other side: the oven, the microwave, 12:00
    x0, x1, zf = 104.0, 176.0, -52.0
    _b(b, x0, x1, FLOOR, 214.0, -141.0, zf, "#fff8ec")
    _fronts(b, "z+", zf, x0, x1, FLOOR + 6.0, -18.0, 2, "#ffb9a0")
    _fronts(b, "z+", zf, x0, x1, 150.0, 210.0, 2, "#ffb9a0", low=True)
    _b(b, x0 + 4.0, x1 - 4.0, -14.0, 62.0, zf, zf + 2.4, IRON, material="metal", collide=False)
    _b(b, x0 + 11.0, x1 - 11.0, 0.0, 38.0, zf + 2.4, zf + 3.0, "#ff9a3c", material="neon", collide=False)
    _b(b, x0 + 11.0, x1 - 11.0, 0.0, 38.0, zf + 3.0, zf + 3.5, "#2a1c14", material="glass", alpha=0.62, collide=False)
    b.cyl([(x0 + x1) / 2.0, 44.5, zf + 6.0], [2.4, 52.0, 2.4], CHROME, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    for hx in (x0 + 12.0, x1 - 12.0):
        _b(b, hx - 1.0, hx + 1.0, 43.5, 45.5, zf + 2.4, zf + 5.4, CHROME, material="metal", collide=False)
    for k in range(4):
        b.cyl([x0 + 14.0 + k * 7.6, 55.0, zf + 3.4], [4.6, 2.0, 4.6], CHROME, r=[math.pi / 2.0, 0.0, 0.0],
              material="metal", collide=False)
    b.rig("fridge_oven", x1 - 20.0, 55.0, zf + 2.5)
    _b(b, x0 + 4.0, x1 - 4.0, 74.0, 138.0, zf, zf + 2.4, IRON, material="metal", collide=False)
    _b(b, x0 + 9.0, x1 - 26.0, 80.0, 132.0, zf + 2.4, zf + 3.0, "#141a20", collide=False)
    b.rig("fridge_microwave", (x0 + x1) / 2.0 - 8.5, 106.0, zf + 3.1, w=36.0, h=50.0)
    for j in range(4):
        for i in range(3):
            _b(b, x1 - 21.0 + i * 5.0, x1 - 17.4 + i * 5.0, 84.0 + j * 6.0, 88.2 + j * 6.0, zf + 2.4, zf + 3.2,
               "#c8d0d8", collide=False)
    # the worktop after it, the bread bin and a fruit bowl
    _b(b, x1, 280.0, FLOOR + 9.0, 18.0, -141.0, -70.0, "#fff8ec")
    _b(b, x1, 280.0, 18.0, 22.0, -141.0, -66.0, WOOD, studs=True)
    _fronts(b, "z+", -70.0, x1, 280.0, FLOOR + 10.0, 17.0, 3, "#ffb9a0")
    _b(b, 186.0, 232.0, 22.0, 46.0, -132.0, -96.0, YELLOW)
    b.cyl([209.0, 46.0, -114.0], [35.4, 45.6, 35.4], YELLOW, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([209.0, 34.0, -95.8], [34.0, 13.0, 0.3], CREAM, collide=False,
          decal=_text("BREAD", YELLOW, "#7a3a12", 34.0, 13.0))
    # under the window: a radio, a draining rack of plates, herbs on the sill
    _b(b, -222.0, -196.0, 22.0, 50.0, 118.0, 164.0, TEAL)
    b.box([-195.8, 36.0, 132.0], [20.0, 20.0, 0.4], CREAM, r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal="fridge_speaker")
    b.box([-195.8, 41.0, 153.0], [15.0, 8.0, 0.4], CREAM, r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=_text("88 . 92 . 96 . 104", "#fff2c8", RED, 15.0, 8.0))
    b.rig("fridge_radio", -196.0, 50.0, 141.0)
    _b(b, -226.0, -186.0, 22.0, 24.0, -28.0, 34.0, CHROME, material="metal")
    for k in range(7):
        b.cyl([-206.0, 41.0, -22.0 + k * 8.4], [34.0, 1.6, 34.0], ("#ffffff", "#ffe2ec", "#dff0ff")[k % 3],
              r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k, (pz, leaf) in enumerate(((-58.0, "#4fbf55"), (-34.0, "#79d35f"), (70.0, "#3fa852"))):
        b.cyl([-224.0, 51.0, pz], [13.0, 14.0, 13.0], "#e07a4a")
        b.cyl([-224.0, 57.6, pz], [15.0, 2.4, 15.0], "#c9623a", collide=False)
        for j in range(7):
            a = j / 7.0 * math.tau
            b.box([-224.0 + math.cos(a) * 4.0, 64.0 + (j % 3) * 4.0, pz + math.sin(a) * 4.0], [5.0, 12.0, 5.0], leaf,
                  collide=False, r=[0.0, a, 0.3])
    # what hangs on the right-hand wall: a calendar, coats, the lot of them in a frame
    _b(b, 278.6, 280.0, 92.0, 150.0, -40.0, 30.0, WOOD_DARK, collide=False)
    _b(b, 278.0, 278.6, 96.0, 146.0, -36.0, 26.0, "#ffe9c8", collide=False)
    b.rig("fridge_portrait", 277.6, 97.0, -5.0, yaw=-math.pi / 2.0)
    b.box([279.8, 120.0, 84.0], [44.0, 60.0, 0.4], "#ffffff", r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal="fridge_calendar")
    _b(b, 277.0, 280.0, 128.0, 134.0, 140.0, 250.0, WOOD_DARK, collide=False)
    for k, (cz, col) in enumerate(((154.0, RED), (188.0, "#3a5a8a"), (222.0, YELLOW))):
        _b(b, 262.0, 277.0, 30.0 + k * 8.0, 130.0, cz - 11.0, cz + 11.0, col, collide=False)
        for s in (-1.0, 1.0):
            lo, hi = sorted((cz + s * 11.0, cz + s * 16.0))
            _b(b, 264.0, 277.0, 36.0 + k * 8.0, 122.0 + k, lo, hi, _shade(col, -0.14), collide=False)


def _breakfast_room(b: ArenaArea) -> None:
    """The far end of the room, in the morning haze: the table laid for
    breakfast, somebody behind a newspaper, somebody small who will not eat,
    and what is down on the floor."""
    y = FLOOR
    tx0, tx1, tz0, tz1, top = -70.0, 96.0, 232.0, 312.0, 14.0
    _b(b, tx0, tx1, top - 5.0, top, tz0, tz1, WOOD, studs=True, collide=False)
    _printed(_b(b, tx0 + 24.0, tx1 - 24.0, top, top + 0.4, tz0 - 1.0, tz1 + 1.0, "#ffffff", decal="fridge_gingham",
                collide=False))
    for x in (tx0 + 6.0, tx1 - 6.0):
        for z in (tz0 + 6.0, tz1 - 6.0):
            _b(b, x - 4.0, x + 4.0, y, top - 5.0, z - 4.0, z + 4.0, WOOD_DARK, collide=False)
    b.cyl([10.0, top + 8.8, 272.0], [17.0, 17.0, 17.0], "#5ab0f0", collide=False)
    b.rig("fridge_flowers", 10.0, top + 17.0, 272.0)
    for px, pz in ((-30.0, 246.0), (60.0, 292.0)):
        b.cyl([px, top + 1.0, pz], [30.0, 1.4, 30.0], "#ffffff", collide=False)
        b.cyl([px, top + 2.2, pz], [13.0, 1.2, 13.0], "#fff6e0", collide=False)
        b.sphere([px, top + 3.0, pz], [6.0, 3.4, 6.0], "#ffc21f", collide=False)
    # two chairs, two giants
    for cx, cz, yaw in ((118.0, 276.0, -1), (-94.0, 262.0, 1)):
        _b(b, cx - 18.0, cx + 18.0, -30.0, -25.0, cz - 18.0, cz + 18.0, RED if yaw < 0 else BLUE, collide=False)
        _b(b, cx - yaw * 18.0 - 2.5, cx - yaw * 18.0 + 2.5, -25.0, 34.0, cz - 18.0, cz + 18.0, RED if yaw < 0
           else BLUE, collide=False)
        for ox in (-15.0, 15.0):
            for oz in (-15.0, 15.0):
                _b(b, cx + ox - 2.0, cx + ox + 2.0, y, -30.0, cz + oz - 2.0, cz + oz + 2.0, WOOD_DARK, collide=False)
    b.rig("fridge_reader", 116.0, y, 276.0, yaw=-math.pi / 2.0, s=40.0, seat=67.0)
    b.rig("fridge_child", -90.0, y, 262.0, yaw=math.pi / 2.0, s=27.0, seat=67.0)
    b.rig("fridge_lamp", 14.0, CEILING - 2.0, 272.0)
    # down on the floor: the cat's bowl, a lost crayon, a marble, the robot
    b.cyl([-126.0, y + 5.0, 30.0], [40.0, 10.0, 40.0], RED)
    b.cyl([-126.0, y + 10.2, 30.0], [34.0, 0.6, 34.0], "#8a5a34", collide=False)
    b.box([-126.0, y + 5.0, 47.4], [20.0, 7.0, 0.8], RED, collide=False,
          decal=_text("CAT", RED, "#ffffff", 20.0, 7.0))
    b.cyl([-20.0, y + 3.0, 6.0], [6.0, 34.0, 6.0], GREEN, r=[0.0, 0.5, math.pi / 2.0], collide=False)
    b.sphere([16.0, y + 4.0, -8.0], [8.0, 8.0, 8.0], "#6ad0ff", material="glass", alpha=0.75, collide=False)
    b.rig("fridge_robot", 60.0, y, 196.0, r=70.0)


def _somebody(b: ArenaArea) -> None:
    """Whoever it is that keeps looking in the fridge."""
    b.rig("fridge_giant", 160.0, FLOOR, 44.0, yaw=-2.25, s=42.0)


# ================================================================ the island
def _island(b: ArenaArea) -> None:
    """The kitchen island the race starts on: a butcher's block on mint
    cupboards, the sink let into it, breakfast all over it."""
    x0, x1, z0, z1 = -78.0, 40.0, 32.0, 140.0
    sx0, sx1, sz0, sz1 = -74.0, 36.0, 84.0, 110.0          # the water, under the lips at its ends
    lx0, lx1 = -62.0, 24.0                                 # where the lips end
    y0 = TABLE - 4.0
    # the block, in the four pieces round the sink, and the drainer's lips
    _b(b, x0, x1, y0, TABLE, z0, sz0, WOOD, studs=True)
    _b(b, x0, x1, y0, TABLE, sz1, z1, WOOD, studs=True)
    for a, d, lo, hi in ((x0, sx0, y0, TABLE), (sx1, x1, y0, TABLE), (sx0, lx0, TABLE - 1.4, TABLE),
                         (lx1, sx1, TABLE - 1.4, TABLE)):
        _b(b, a, d, lo, hi, sz0, sz1, WOOD if a in (x0, sx1) else CHROME, studs=a in (x0, sx1), material=""
           if a in (x0, sx1) else "metal")
    # darker boards let into the block, end grain round its edge
    for k in range(7):
        a = x0 + 4.0 + k * 16.4
        _b(b, a, a + 0.5, TABLE, TABLE + 0.04, z0 + 0.4, sz0 - 1.4, WOOD_DARK, collide=False)
        _b(b, a, a + 0.5, TABLE, TABLE + 0.04, sz1 + 1.4, z1 - 0.4, WOOD_DARK, collide=False)
    for z, s in ((z0, -1.0), (z1, 1.0)):
        for k in range(12):
            a = x0 + k * (x1 - x0) / 12.0
            _b(b, a + 0.4, a + (x1 - x0) / 12.0 - 0.4, y0 + 0.4, TABLE - 0.4, min(z, z + s * 0.2),
               max(z, z + s * 0.2), WOOD_DARK if k % 2 else WOOD_LIGHT, collide=False)
    # the sink: a steel basin, a rim round it
    _b(b, sx0, sx1, 6.0, 8.0, sz0, sz1, STEEL, material="metal")
    for a, d, c0, c1 in ((sx0, sx1, sz0 - 1.0, sz0), (sx0, sx1, sz1, sz1 + 1.0)):
        _b(b, a, d, 6.0, y0, c0, c1, STEEL, material="metal")
    _b(b, sx0 - 1.0, sx0, 6.0, y0, sz0 - 1.0, sz1 + 1.0, STEEL, material="metal")
    _b(b, sx1, sx1 + 1.0, 6.0, y0, sz0 - 1.0, sz1 + 1.0, STEEL, material="metal")
    _b(b, lx0, lx1, TABLE, TABLE + 0.12, sz0 - 1.3, sz0 - 0.1, CHROME, material="metal", collide=False)
    _b(b, lx0, lx1, TABLE, TABLE + 0.12, sz1 + 0.1, sz1 + 1.3, CHROME, material="metal", collide=False)
    # the cupboards under it all, the towel rail, the plinth
    _b(b, x0 + 5.0, x1 - 5.0, FLOOR + 9.0, 6.0, z0 + 5.0, z1 - 5.0, MINT)
    _b(b, x0 + 5.0, x1 - 5.0, 6.0, y0, z0 + 5.0, sz0 - 1.0, MINT)
    _b(b, x0 + 5.0, x1 - 5.0, 6.0, y0, sz1 + 1.0, z1 - 5.0, MINT)
    _b(b, x0 + 9.0, x1 - 9.0, FLOOR, FLOOR + 9.0, z0 + 9.0, z1 - 9.0, INK)
    _fronts(b, "z-", z0 + 5.0, x0 + 6.0, x1 - 6.0, FLOOR + 12.0, 16.0, 4, MINT_LIGHT)
    _fronts(b, "x+", x1 - 5.0, z0 + 6.0, sz0 - 2.0, FLOOR + 12.0, 16.0, 2, MINT_LIGHT)
    _fronts(b, "x-", x0 + 5.0, z0 + 6.0, z1 - 6.0, FLOOR + 12.0, 4.0, 4, MINT_LIGHT)
    b.rig("fridge_towel", x1 - 1.0, 14.0, 122.0, yaw=math.pi / 2.0, w=22.0, h=34.0)
    b.cyl([x1 - 1.0, 14.6, 122.0], [1.0, 30.0, 1.0], CHROME, r=[math.pi / 2.0, 0.0, 0.0], material="metal",
          collide=False)
    for z in (109.0, 135.0):
        _b(b, x1 - 5.0, x1 - 0.6, 14.0, 15.2, z - 0.6, z + 0.6, CHROME, material="metal", collide=False)
    # three stools pushed up to the south side
    for k, col in enumerate((RED, YELLOW, BLUE)):
        cx = -62.0 + k * 43.0
        b.cyl([cx, -8.0, 170.0], [30.0, 5.0, 30.0], col, collide=False)
        for ox, oz in ((-9.0, -9.0), (9.0, -9.0), (-9.0, 9.0), (9.0, 9.0)):
            _b(b, cx + ox - 1.4, cx + ox + 1.4, FLOOR, -10.5, 170.0 + oz - 1.4, 170.0 + oz + 1.4, WOOD_DARK,
               collide=False)


def _sink(c: Course) -> List[int]:
    """Coffee in the sink: the mug that fell over, still pouring; the tap that
    drips; and three lanes of biscuits going round in it, one of the other way
    about.  The lips at the ends of the basin have the tap and the mug on them,
    right across: there is no way round."""
    b = c.b
    lanes = []
    for z, run, speed, ph in ((105.0, 1, 8.5, 0.0), (97.0, -1, 10.5, 2.0), (89.0, 1, 7.5, 5.0)):
        a, d = (-68.6, 30.6) if run > 0 else (30.6, -68.6)
        lanes.append(c.mover([(a, 21.0, z), (d, 21.0, z)], size=(9.8, 6.6), speed=speed, oneway=True, n=5, phase=ph,
                             thick=1.7, line=False, look="fridge_biscuit"))
        # (a kind of mover of its own: a bot steps off it anywhere along the edge)
        c.extra["machines"][-1].update(k="fridge_rafts", off=[-60.0 + b.ox, 22.0 + b.ox])
    b.rig("fridge_coffee", -19.0, 18.9, 97.0, w=110.0, d=26.0)
    _printed(_b(b, -74.0, 36.0, 17.9, 18.9, 84.0, 110.0, COFFEE, collide=False, decal="fridge_coffee"))
    # the tap: a block across the lip, the swan neck over the sink, two handles
    y = TABLE
    _b(b, -78.0, -62.4, y, y + 11.0, 92.5, 101.5, CHROME, material="metal")
    _b(b, -76.6, -63.8, y + 11.0, y + 12.0, 93.9, 100.1, STEEL, material="metal", collide=False)
    for k in range(13):
        a = math.pi - math.pi * k / 12.0
        b.cyl([-58.0 + math.cos(a) * 12.0, y + 26.0 + math.sin(a) * 12.0, 97.0], [4.2, 4.4, 4.2], CHROME,
              material="metal", r=[0.0, 0.0, a], collide=False)
    b.cyl([-70.0, y + 19.0, 97.0], [4.2, 14.4, 4.2], CHROME, material="metal", collide=False)
    b.cyl([-46.0, y + 23.0, 97.0], [4.2, 6.0, 4.2], CHROME, material="metal", collide=False)
    for z, col in ((88.6, RED), (105.4, BLUE)):
        b.cyl([-70.0, y + 3.0, z], [6.6, 6.0, 6.6], CHROME, material="metal")
        b.box([-70.0, y + 7.4, z], [13.0, 2.8, 2.6], CHROME, material="metal", collide=False)
        b.box([-70.0, y + 7.3, z], [2.6, 2.2, 13.0], CHROME, material="metal", collide=False)
        b.cyl([-70.0, y + 7.4, z], [4.4, 3.2, 4.4], col, collide=False)
    b.rig("fridge_drip", -46.0, y + 20.0, 97.0, floor=18.9)
    # the mug on its side on the other lip, a heart on it
    _b(b, 25.6, 39.2, y, y + 13.4, 90.0, 104.0, "#f4f8ff")
    b.cyl([31.0, y + 8.0, 97.0], [16.0, 17.4, 16.0], "#3a9ff0", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([22.2, y + 8.0, 97.0], [16.6, 1.2, 16.6], "#ffffff", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([21.5, y + 8.0, 97.0], [14.2, 0.4, 14.2], COFFEE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.add("torus", [32.0, y + 16.0, 97.0], [13.0, 7.0, 13.0], "#3a9ff0", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([31.0, y + 8.0, 105.1], [11.0, 11.0, 0.3], "#3a9ff0", collide=False, decal="fridge_mug")
    b.rig("fridge_pour", 20.6, y + 3.4, 97.0, floor=18.9)
    # what else is by the sink: the sponge, the washing-up liquid
    _b(b, 28.0, 38.0, y, y + 4.0, 104.6, 110.0, "#ffd83a", studs=True)
    _b(b, 28.0, 38.0, y + 4.0, y + 5.4, 104.6, 110.0, "#3fae5a", studs=True)
    b.cyl([33.0, y + 8.0, 87.0], [8.0, 16.0, 6.0], "#7be04a")
    b.cyl([33.0, y + 17.4, 87.0], [3.6, 3.0, 3.6], "#ffffff", collide=False)
    b.cyl([33.0, y + 7.0, 87.0], [8.2, 6.0, 6.2], "#fffaf0", collide=False)
    return lanes


def _breakfast(c: Course, rng: random.Random) -> None:
    """Breakfast on the island: the start on its bread board, cereal, jam,
    the newspaper, sugar, crumbs."""
    b = c.b
    y = TABLE
    # the board's handle, with its string
    _b(b, -25.0, -13.0, y, 23.8, 138.2, 146.0, WOOD_LIGHT)
    b.cyl([-19.0, 23.83, 143.0], [3.4, 0.1, 3.4], WOOD_DARK, collide=False)
    # a bowl of cereal, its spoon in it, hoops that missed
    b.add("bowl", [-60.0, y + 7.0, 127.0], [24.0, 14.0, 24.0], "#ff8a3a")
    b.cyl([-60.0, y + 12.0, 127.0], [21.0, 1.0, 21.0], "#fffdf4", collide=False)
    b.rig("fridge_cereal", -60.0, y + 12.6, 127.0, r=8.6)
    b.box([-51.0, y + 17.0, 121.0], [2.4, 0.8, 22.0], CHROME, material="metal", r=[-0.62, -0.7, 0.0], collide=False)
    for k, (hx, hz) in enumerate(((-46.0, 133.0), (-42.0, 115.0), (-72.0, 114.0), (-50.0, 114.5), (6.0, 113.6),
                                  (30.0, 114.6))):
        _ring(b, [hx, y + 0.8, hz], 3.4, 4.4, ("#e8a23a", "#ff6a8a", "#7ad05a")[k % 3])
    # jam, honey, and a knife in the butter
    _jar(b, 18.0, y, 131.0, 6.6, 15.0, "#d8203a", RED, "JAM")
    _jar(b, 32.0, y, 127.0, 6.0, 13.0, "#ffa81f", YELLOW, "HONEY")
    _b(b, 9.0, 26.0, y, y + 1.0, 115.0, 123.0, "#e8f4ff")
    _b(b, 11.0, 24.0, y + 1.0, y + 6.0, 116.4, 121.6, "#ffe88a")
    _b(b, 11.0, 15.0, y + 6.0, y + 6.3, 116.4, 121.6, "#fff4b8", collide=False)
    # north of the sink: yesterday's paper, sugar lumps, the salt and the pepper
    _b(b, -17.0, -6.0, y, y + 1.3, 56.0, 78.0, INK)
    b.rig("fridge_phone", -11.5, y + 1.3, 67.0)
    part = _b(b, 4.0, 38.0, y, y + 0.7, 56.0, 80.0, "#f4f0e4")
    _printed(part)["dec"] = "fridge_news"
    _b(b, 5.0, 37.0, y + 0.7, y + 1.3, 57.0, 64.0, "#ece6d6", collide=False)
    for k, (sx, sz, h) in enumerate(((8.0, 41.0, 5.0), (14.6, 42.6, 5.0), (11.4, 48.6, 5.0), (11.2, 42.4, 5.0))):
        lift = 5.0 if k == 3 else 0.0
        _b(b, sx - 2.5, sx + 2.5, y + lift, y + lift + h, sz - 2.5, sz + 2.5, "#ffffff", studs=True)
    for sx, col, dot in ((26.0, "#fdfdfd", "#20242a"), (34.0, "#20242a", "#fdfdfd")):
        b.cyl([sx, y + 6.0, 44.0], [6.4, 12.0, 6.4], col)
        b.cyl([sx, y + 13.0, 44.0], [6.8, 2.0, 6.8], CHROME, material="metal", collide=False)
        b.cyl([sx, y + 14.1, 44.0], [1.0, 0.3, 1.0], dot, collide=False)
    for k in range(26):
        x, z = rng.uniform(-76.0, 38.0), rng.choice((rng.uniform(33.0, 82.0), rng.uniform(112.0, 119.0)))
        if -58.0 < x < -28.0 and z < 80.0:
            continue
        s = rng.uniform(0.5, 1.1)
        b.box([x, y + s * 0.3, z], [s, s * 0.6, s * 0.8], CRUST if k % 2 else CRUMB, collide=False,
              r=[0.0, rng.uniform(0.0, 3.0), 0.0])
    b.rig("fridge_ants", -76.0, y, 80.0,
          pts=[b.at(*p) for p in ((-76.0, y, 80.0), (-72.0, y, 62.0), (-75.0, y, 44.0), (-74.0, y, 32.6),
                                  (-74.0, y - 20.0, 31.8), (-70.0, y - 44.0, 31.8))], n=9)


# ================================================================ the toaster
def _loaf(c: Course) -> None:
    """A sliced loaf pushed over against the toaster: eleven slices of stairs."""
    b = c.b
    n, x0, x1 = 11, -53.0, -33.0
    rise = (39.4 - TABLE) / n
    for k in range(n):
        top = TABLE + rise * (k + 1)
        z1 = 79.0 - 2.0 * k
        # (each one box to climb; its crumb shows on the front of it)
        _b(b, x0, x1, TABLE, top, z1 - 2.0, z1, CRUST, studs=True)
        _b(b, x0 + 0.4, x1 - 0.4, top - rise, top - 0.34, z1, z1 + 0.08, CRUMB, collide=False)
        if k in (1, 4, 7):
            for j in range(4):
                b.cyl([x0 + 2.6 + j * 5.0, top - rise * 0.6, z1 + 0.08], [0.8, 0.12, 0.8], "#e2be82", collide=False,
                      r=[math.pi / 2.0, 0.0, 0.0])
    # the heel of it, and the bread knife
    _b(b, -31.0, -29.0, TABLE, TABLE + 11.0, 66.0, 78.0, CRUST)
    b.box([-60.0, TABLE + 0.5, 70.0], [3.6, 0.6, 24.0], CHROME, material="metal", collide=False, r=[0.0, 0.12, 0.0])
    b.box([-61.8, TABLE + 1.2, 55.6], [3.0, 2.2, 8.0], INK, collide=False, r=[0.0, 0.12, 0.0])


def _toaster(c: Course) -> int:
    """The toaster: chrome and red, two long slots, two doorstep slices going
    down into the glow and popping by turns, a lever, a dial, its own face in
    the chrome."""
    b = c.b
    x0, x1, z0, z1, top = -66.0, -20.0, 35.0, 57.0, 39.4
    # the shell: a rim round each slot, solid ends; what is under it all
    _b(b, x0 + 3.0, x1 - 3.0, TABLE, TABLE + 1.2, z0 + 1.0, z1 - 1.0, INK)
    y0 = TABLE + 1.2
    for a, d, e, f in ((x0, x1, z1 - 3.0, z1), (x0, x1, z0, z0 + 3.0), (x0 + 5.0, x1 - 5.0, 44.8, 47.2),
                       (x0, x0 + 5.0, z0 + 3.0, z1 - 3.0), (x1 - 5.0, x1, z0 + 3.0, z1 - 3.0)):
        _b(b, a, d, y0, top - 1.0, e, f, RED)
        _b(b, a, d, top - 1.0, top, e, f, CHROME, material="metal", studs=True)
    _b(b, x0 + 5.0, x1 - 5.0, y0, y0 + 2.0, z0 + 3.0, 44.8, "#3a1a10")
    _b(b, x0 + 5.0, x1 - 5.0, y0, y0 + 2.0, 47.2, z1 - 3.0, "#3a1a10")
    # chrome bands, a badge, the lever and the dial on the end that shows
    for y in (y0 + 3.0, y0 + 6.0):
        _b(b, x0 - 0.15, x1 + 0.15, y, y + 1.0, z1, z1 + 0.25, CHROME, material="metal", collide=False)
        _b(b, x1, x1 + 0.25, y, y + 1.0, z0, z1, CHROME, material="metal", collide=False)
        _b(b, x0 - 0.25, x0, y, y + 1.0, z0, z1, CHROME, material="metal", collide=False)
        _b(b, x0 - 0.15, x1 + 0.15, y, y + 1.0, z0 - 0.25, z0, CHROME, material="metal", collide=False)
    letters(b, -26.6, 36.0, z1, "DING", 2.6, RED, CHROME, facing="z+", depth=0.2)
    b.rig("fridge_lever", x1 + 0.3, 27.0, 46.0, yaw=math.pi / 2.0)
    b.cyl([x1 + 0.7, 28.0, 38.5], [4.0, 1.4, 4.0], CHROME, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    for a, d in ((x0 + 1.5, z0 + 1.5), (x1 - 1.5, z0 + 1.5), (x0 + 1.5, z1 - 1.5), (x1 - 1.5, z1 - 1.5)):
        b.cyl([a, TABLE + 0.6, d], [2.6, 1.2, 2.6], INK)
    # the glowing wires down in the slots
    for z in (38.1, 44.7, 47.3, 53.9):
        for y in (28.0, 30.4, 32.8, 35.2):
            _b(b, x0 + 5.4, x1 - 5.4, y, y + 0.3, z - 0.12, z + 0.12, "#ff7a2a", material="neon", collide=False)
    toaster = c.machine("fridge_toaster", slices=[b.at(-43.0, 40.0, 50.6) + [0.0], b.at(-43.0, 40.0, 41.4) + [0.5]],
                        w=35.0, d=6.0, h=12.0, period=5.2, ph=0.0, pop=0.862,
                        keys=[[0.0, 0.0], [0.47, 0.0], [0.58, -8.6], [0.85, -8.6], [0.885, 3.0], [0.94, 0.0],
                              [1.0, 0.0]], land=b.at(-98.0, 44.2, -17.0), fan=0.4, secs=2.0)
    c.node(-43.0, TABLE, 80.6)
    c.node(-43.0, top, 55.6, WALK, m=toaster)
    b.rig("fridge_toastsmoke", -43.0, top, 46.0, w=30.0)
    return toaster


# ================================================================= the fridge
def _fridge(b: ArenaArea) -> None:
    """The fridge itself: the shut side as one block, the open side round its
    inside, the top with the fan's vent in it, the shut door's enamel with its
    chrome and its maker's name."""
    foot = FLOOR + 8.0
    _b(b, FX0, -48.0, foot, 153.4, FZ0, FZ1, MINT_DARK)                       # the shut side
    _b(b, 91.0, FX1, foot, 153.4, FZ0, FZ1, MINT_DARK)                        # the wall on the hinge side
    _b(b, -48.0, 91.0, foot, 153.4, FZ0, FZ0 + 5.0, MINT_DARK)                # its back
    _b(b, -48.0, 91.0, foot, 5.0, FZ0 + 5.0, FZ1, MINT_DARK)                  # and what is under it all
    for x in (FX0 + 9.0, FX1 - 9.0):
        for z in (FZ0 + 9.0, FZ1 - 6.0):
            b.cyl([x, FLOOR + 4.0, z], [10.0, 8.0, 10.0], INK)
    for k in range(26):
        a = FX0 + 6.0 + k * 7.6
        _b(b, a, a + 4.0, FLOOR + 1.0, FLOOR + 8.0, FZ1 - 3.0, FZ1 - 2.0, INK, collide=False)
    # the lining: ribbed blue-white plastic
    _b(b, -48.0, IX0, 5.0, 152.0, IZ0, FZ1, ICE)
    _b(b, IX1, 91.0, 5.0, 152.0, IZ0, FZ1, ICE)
    _b(b, -48.0, 91.0, 5.0, 152.0, FZ0 + 5.0, IZ0, ICE)
    for k in range(11):
        a = IX0 + 6.0 + k * 12.3
        _b(b, a, a + 1.6, 5.0, 152.0, IZ0, IZ0 + 0.7, ICE_MID, collide=False)
    for k in range(6):
        a = IZ0 + 7.0 + k * 14.0
        _b(b, IX0, IX0 + 0.7, 5.0, 152.0, a, a + 1.6, ICE_MID, collide=False)
        _b(b, IX1 - 0.7, IX1, 5.0, 152.0, a, a + 1.6, ICE_MID, collide=False)
    # the roof, round the vent; under it the lining's ceiling
    vx0, vx1, vz0, vz1 = -42.0, -32.0, -106.0, -96.0
    for x0, x1, z0, z1 in ((-48.0, vx0, FZ0 + 5.0, FZ1), (vx1, 91.0, FZ0 + 5.0, FZ1), (vx0, vx1, FZ0 + 5.0, vz0),
                           (vx0, vx1, vz1, FZ1)):
        _b(b, x0, x1, 152.0, 153.4, z0, z1, FROST)
    for x0, x1, z0, z1 in ((FX0, vx0, FZ0, FZ1), (vx1, FX1, FZ0, FZ1), (vx0, vx1, FZ0, vz0), (vx0, vx1, vz1, FZ1)):
        _b(b, x0, x1, 153.4, TOP - 0.5, z0, z1, MINT)
    # the top: enamel under years of dust, in panels
    xs = [FX0, -88.0, -65.0, vx0, vx1, -10.0, 16.0, 42.0, 69.0, FX1]
    zs = [FZ0, vz0, vz1, -66.0, FZ1]
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if x0 == vx0 and z0 == vz0:
                continue
            _printed(_b(b, x0, x1, TOP - 0.5, TOP, z0, z1, MINT_LIGHT, studs=True))["dec"] = "fridge_dust"
    for x0, x1, z0, z1 in ((FX0 - 0.6, FX1 + 0.6, FZ1, FZ1 + 0.6), (FX0 - 0.6, FX0, FZ0, FZ1),
                           (FX1, FX1 + 0.6, FZ0, FZ1)):
        _b(b, x0, x1, 155.4, 157.6, z0, z1, CHROME, material="metal", collide=False)
    # the shut door: a slab, a raised panel, chrome
    x1 = SPLIT - 0.6
    _b(b, FX0, x1, foot, 156.0, FZ1, FACE - 1.6, MINT_DARK)
    _b(b, FX0 + 2.4, x1 - 2.4, foot + 3.0, 153.6, FACE - 1.6, FACE, MINT)
    _b(b, FX0 + 2.4, x1 - 2.4, 19.2, 20.4, FACE, FACE + 0.5, CHROME, material="metal", collide=False)
    _b(b, FX0 + 2.4, x1 - 2.4, 33.6, 34.8, FACE, FACE + 0.5, CHROME, material="metal", collide=False)
    letters(b, -46.0, 27.0, FACE, "ICELORD", 9.0, MINT_DEEP, "#ffffff", facing="z+", depth=0.18, pitch=10.4)
    # its rubber seal, seen where the doors meet
    _b(b, x1 - 1.0, x1, foot + 2.0, 154.0, FACE - 1.6, FACE - 0.9, INK, collide=False)


def _stickers(b: ArenaArea) -> None:
    """What else the family have put on the door: photographs that will not
    keep still, a takeaway's menu, the dentist, stars for tidying up, fruit --
    and small letters that somebody keeps rearranging from the inside."""
    f = FACE
    for k, (x0, x1, y0, y1, scene) in enumerate(((-109.0, -92.0, 63.0, 84.0, 0), (-89.0, -68.0, 66.0, 82.0, 1),
                                                 (-65.0, -49.0, 63.5, 84.5, 2))):
        _b(b, x0, x1, y0, y1, f, f + 0.9, (YELLOW, "#ffffff", TEAL)[k], collide=False)
        _b(b, x0 + 1.3, x1 - 1.3, y0 + 1.3 + (2.0 if k == 1 else 0.0), y1 - 1.3, f + 0.9, f + 1.0, "#bfe8ff",
           collide=False)
        b.rig("fridge_photo", (x0 + x1) / 2.0, (y0 + y1) / 2.0 + (1.0 if k == 1 else 0.0), f + 1.05, w=x1 - x0 - 2.8,
              h=y1 - y0 - (4.8 if k == 1 else 2.8), scene=scene)
        b.cyl([(x0 + x1) / 2.0, y1 - 0.4, f + 1.4], [2.6, 1.0, 2.6], (RED, BLUE, ORANGE)[k],
              r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # papers: a menu, the dentist, a star chart, the parking
    for x0, x1, y0, y1, dec, mag in ((-29.0, -16.0, 59.6, 75.0, "fridge_menu", GREEN),
                                     (-46.0, -32.0, 60.4, 78.0, "fridge_stars", RED),
                                     (-31.0, -20.0, 100.0, 107.4, "fridge_dentist", BLUE)):
        _sheet(b, x0, x1, y0, y1, f, dec, "#ffffff")
        b.cyl([(x0 + x1) / 2.0, y1 - 0.8, f + 0.5], [2.2, 0.9, 2.2], mag, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.rig("fridge_note", 13.5, 78.0, f + 0.16, w=9.0, h=9.0, colour="#ffe95a", decal="fridge_note1")
    b.rig("fridge_note", 4.0, 84.6, f + 0.16, w=7.6, h=7.6, colour="#ff9ad0", decal="fridge_note2", seed=2.0)
    b.rig("fridge_note", -102.0, 38.6, f + 0.16, w=7.0, h=7.0, colour="#9af0b8", decal="fridge_note3", seed=5.0)
    # fruit, a windmill that turns, the words
    b.sphere([-14.0, 84.0, f + 1.0], [7.0, 7.0, 3.4], RED, collide=False)
    b.box([-13.4, 88.2, f + 1.0], [0.6, 2.6, 0.6], WOOD_DARK, collide=False, r=[0.0, 0.0, -0.3])
    b.box([-11.8, 88.6, f + 1.0], [3.0, 1.2, 0.5], GREEN, collide=False, r=[0.0, 0.0, 0.4])
    for k in range(5):
        a = 0.35 + k * 0.42
        b.box([-21.5 + math.cos(a) * 6.0, 80.5 + math.sin(a) * 6.0, f + 0.8], [3.0, 2.2, 1.6], YELLOW, collide=False,
              r=[0.0, 0.0, a - math.pi / 2.0])
    b.rig("fridge_windmill", 13.6, 135.0, f, s=1.0)
    b.rig("fridge_words", -86.0, 143.4, f + 0.1, w=46.0)
    b.rig("fridge_fly", -58.0, 80.0, f + 22.0, r=34.0)
    b.rig("fridge_filings", -36.0, 72.0, f + 2.0, r=70.0)


def _tray(c: Course) -> None:
    """Where the toaster sends you: the magnetic tray for pens, low down on the
    left of the door, and the first checkpoint on it."""
    b = c.b
    x0, x1, z1, y = -110.0, -76.0, -8.0, 44.0
    _b(b, x0, x1, y - 1.6, y, FACE, z1, RED, studs=True)
    _b(b, x0, x1, y - 3.2, y - 1.6, FACE, z1 - 3.0, _shade(RED, -0.25), collide=False)
    _b(b, x0, x1 - 6.0, y, y + 1.0, z1 - 0.8, z1, _shade(RED, 0.15))
    _b(b, x0, x0 + 0.8, y, y + 1.0, FACE, z1 - 0.8, _shade(RED, 0.15))
    for x in (x0 + 6.0, x1 - 6.0):
        _b(b, x - 2.0, x + 2.0, y - 8.0, y - 1.6, FACE, FACE + 3.0, _shade(RED, -0.25))
    # felt pens in a clip on the door, out of the way over it
    _b(b, -108.6, -90.0, 55.4, 57.6, FACE, FACE + 4.4, INK)
    for k, col in enumerate((BLUE, GREEN, ORANGE, PURPLE)):
        px = -106.0 + k * 4.5
        b.cyl([px, 57.0, FACE + 2.4], [3.0, 12.0, 3.0], "#fdfdfd", collide=False)
        b.cyl([px, 52.6, FACE + 2.4], [3.2, 4.6, 3.2], col, collide=False)
        b.cyl([px, 62.6, FACE + 2.4], [3.1, 1.2, 3.1], col, collide=False)
    c.node(-98.0, y, -17.0)
    c.node(-86.0, y, -17.0)
    c.checkpoint(-86.0, y, -17.0, "the toaster", yaw=math.pi / 2.0, r=6.0)
    c.power(-105.0, y, -20.4)


# The letters' strokes: boxes (u0, u1, v0, v1) in a square a letter wide and
# as tall; every one of them has a flat top to stand on.
STROKES: Dict[str, Tuple[Tuple[float, float, float, float], ...]] = {"S": ((0.0, 1.0, 0.8, 1.0),
                                                                           (0.0, 0.34, 0.6, 0.8), (0.0, 1.0, 0.4,
    0.6), (0.66, 1.0, 0.2, 0.4), (0.0, 1.0, 0.0, 0.2)), "E": ((0.0, 0.36, 0.0, 0.8), (0.0, 1.0, 0.8, 1.0),
                                                              (0.36, 0.84, 0.4, 0.6), (0.36, 1.0, 0.0, 0.2)),
                                                                     "F": ((0.0, 0.36, 0.0, 0.8),
                                                                           (0.0, 1.0, 0.8, 1.0), (0.36, 0.84, 0.4,
    0.6)), "O": ((0.0, 1.0, 0.8, 1.0), (0.0, 0.34, 0.2, 0.8), (0.66, 1.0, 0.2, 0.8), (0.0, 1.0, 0.0, 0.2)),
                                                                     "D": ((0.0, 0.92, 0.8, 1.0),
                                                                           (0.0, 0.34, 0.2, 0.8), (0.66, 1.0, 0.2,
    0.8), (0.0, 0.92, 0.0, 0.2)),}
SEE_FOOD = (("S", -68.4, 46.0, YELLOW), ("E", -57.2, 47.8, GREEN), ("E", -46.0, 49.6, ORANGE),
            ("F", -31.6, 51.4, PURPLE), ("O", -20.4, 53.0, PINK), ("O", -9.2, 54.6, TEAL),
            ("D", 2.0, 56.2, "#c8e03a"))


def _letters(c: Course) -> int:
    """SEE FOOD, in letters twice your height (the browser draws them, and
    what they are up to): along the tops of them while they hold.  The ones
    that have changed over kick."""
    b = c.b
    w, h, z0, z1 = 7.8, 11.0, FACE, FACE + 10.0
    line = (z0 + z1) / 2.0
    ident = c.machine("fridge_letters",
                      letters=[b.at(x, y, line) + [k % 2] for k, (_, x, y, _) in enumerate(SEE_FOOD)],
                      strokes=[[[round((u0 + u1 - 1.0) / 2.0 * w, 3), 0.0, round((u1 - u0) * w, 3), z1 - z0,
                                 round((v0 - 1.0) * h, 3), round((v1 - 1.0) * h, 3)] for u0, u1, v0,
                                v1 in STROKES[ch]] for ch, _, _, _ in SEE_FOOD],
                      paints=[col for _, _, _, col in SEE_FOOD], w=w, d=z1 - z0, h=h, period=2.7, kick=0.36, ph=0.0)
    # from the last of them into the pull of the first round magnet: three of
    # those, each blue while it holds you and red as it throws you on, in step
    # with the letter you leave from
    orbs = c.orbs((SEE_FOOD[-1][1], SEE_FOOD[-1][2], line),
                  [(11.0, 66.6, -18.4), (-9.6, 80.6, -18.4), (-26.0, 92.4, -18.4)], (-37.0, 94.0, -17.5), r=2.2,
                  speed=25.0, holds=2.7, catch=0.55, step=0.5, ph=round(-0.45 * 2.7, 3), look="fridge_magnet",
                  line=False)
    c.node(-78.2, 44.0, line, JUMP)
    for k in range(len(SEE_FOOD)):
        c.ride(ident, k, JUMP, m=orbs if k == len(SEE_FOOD) - 1 else None)
    return ident


def _magnets(c: Course) -> None:
    """A slice of melon under the first of the three round magnets, for whoever
    misses it, and the sandwich the last of them throws you to: the second
    checkpoint."""
    b = c.b
    # the melon: a half moon with its flat side up
    y, z0, z1 = 58.0, FACE, FACE + 12.0
    mx, R = 14.0, 5.3
    for k in range(5):
        v0, v1 = y - R * (k + 1) / 5.0, y - R * k / 5.0
        half = math.sqrt(max(0.0, R * R - (y - v1) ** 2))
        inner = math.sqrt(max(0.0, (R * 0.8) ** 2 - min(R * 0.8, y - v1) ** 2))
        if inner > 0.4:
            _b(b, mx - inner, mx + inner, v0, v1, z0, z1, "#ff5a6a", studs=k == 0)
            for s in (-1.0, 1.0):
                a, d = sorted((mx + s * inner, mx + s * half))
                _b(b, a, d, v0, v1, z0, z1, "#eafad0" if d - a < 0.7 else GREEN, studs=k == 0)
        else:
            _b(b, mx - half, mx + half, v0, v1, z0, z1, GREEN)
    for k, (sx, sy) in enumerate(((-2.6, 56.4), (0.4, 55.6), (2.8, 56.8), (-0.9, 57.0), (1.6, 54.8))):
        _b(b, mx + sx - 0.3, mx + sx + 0.3, sy - 0.5, sy + 0.5, z1, z1 + 0.1, INK, collide=False)
    # the sandwich
    x0, x1, y1 = -48.0, -33.0, 94.0
    for lo, hi, dz, col, st in ((y1 - 1.8, y1, 0.0, CRUMB, True), (y1 - 2.5, y1 - 1.8, 0.7, GREEN, False),
                                (y1 - 3.5, y1 - 2.5, 0.3, "#ff9ab0", False), (y1 - 4.2, y1 - 3.5, 0.9, YELLOW, False),
                                (y1 - 5.0, y1 - 4.2, 0.2, "#e8402f", False), (y1 - 6.8, y1 - 5.0, 0.0, CRUMB, False)):
        _b(b, x0, x1, lo, hi, FACE, -9.0 + dz, col, studs=st)
    _b(b, x1, x1 + 0.4, y1 - 1.8, y1, FACE, -9.0, CRUST, collide=False)
    _b(b, x0, x1 + 0.4, y1 - 1.8, y1, -9.0, -8.6, CRUST, collide=False)
    _b(b, x1, x1 + 0.4, y1 - 6.8, y1 - 5.0, FACE, -9.0, CRUST, collide=False)
    c.node(-37.0, y1, -17.5)
    c.node(-41.0, y1, -17.5)
    c.checkpoint(-41.0, y1, -17.5, "the magnets", yaw=-math.pi / 2.0, r=5.0)


def _tomb(c: Course) -> None:
    """GREETINGS FROM THE LOST TOMB: a souvenir in painted resin, and there is
    an inside to it -- the burial chamber with its paintings, the mummy who
    would rather you went (and lets the bandages roll), the pylon with a strip
    of magnetic tape up its shaft, the terrace on top of the pyramid."""
    b = c.b
    y, z0 = 94.0, FACE
    _b(b, -111.0, -48.0, y - 6.0, y, z0, -5.0, SAND_DARK, studs=True)
    _b(b, -109.0, -50.0, y - 5.0, y - 1.0, -5.0, -4.7, "#7a3a12", collide=False,
       decal=_text("GREETINGS FROM THE LOST TOMB", "#7a3a12", "#ffd86a", 59.0, 4.0))
    # the pylon's left half: a solid tower; the tape goes up its inside face
    _b(b, -110.0, -94.0, y, 122.0, z0, -8.0, SAND, studs=True)
    _b(b, -110.6, -93.4, 118.0, 119.6, -8.0, -7.4, SAND_DARK, collide=False)
    for k, dec in enumerate(("fridge_glyphs", "fridge_glyphs2")):
        _sheet(b, -108.0, -96.0, 95.6 + k * 11.0, 105.6 + k * 11.0, -8.0, dec, SAND_LIGHT)
    # the shaft's front, back and right-hand side (over the way in)
    _b(b, -94.0, -86.0, y, 122.0, -10.0, -8.0, SAND)
    _b(b, -94.0, -50.0, y, 105.0, z0, z0 + 1.0, SAND_LIGHT)
    _b(b, -94.0, -86.0, 105.0, 122.0, z0, z0 + 1.0, SAND_LIGHT)
    _b(b, -86.0, -84.0, 104.6, 122.0, z0 + 1.0, -8.0, SAND, studs=True)
    _b(b, -86.0, -84.0, y, 104.6, z0 + 1.0, -21.4, SAND)
    _b(b, -86.0, -84.0, y, 104.6, -13.0, -8.0, SAND)
    # the chamber: its front (two windows in it), its ceiling, the way in
    for x0, x1, lo, hi in ((-84.0, -78.0, y, 105.0), (-73.0, -62.0, y, 105.0), (-57.0, -48.0, y, 105.0),
                           (-78.0, -73.0, y, 97.0), (-78.0, -73.0, 102.0, 105.0), (-62.0, -57.0, y, 97.0),
                           (-62.0, -57.0, 102.0, 105.0)):
        _b(b, x0, x1, lo, hi, -10.0, -8.0, SAND)
    _b(b, -84.0, -48.0, 105.0, 107.0, z0, -8.0, SAND_LIGHT, studs=True)
    _b(b, -50.0, -48.0, y, 105.0, z0, -22.0, SAND)
    _b(b, -50.0, -48.0, y, 105.0, -13.4, -10.0, SAND)
    _b(b, -50.0, -48.0, 103.4, 105.0, -22.0, -13.4, SAND)
    # the steps of the pyramid over it, the terrace on top
    _b(b, -84.0, -53.0, 107.0, 114.5, z0, -10.0, SAND, studs=True)
    _b(b, -84.0, -58.0, 114.5, 122.0, z0, -11.0, SAND_LIGHT, studs=True)
    for x1, lo, hi, zf in ((-48.0, 98.0, 98.4, -8.0), (-53.0, 110.5, 110.9, -10.0), (-58.0, 118.0, 118.4, -11.0)):
        _b(b, -84.0, x1, lo, hi, zf, zf + 0.12, SAND_DARK, collide=False)
    # the paintings, the case the mummy stands in, a little gold
    _sheet(b, -83.6, -73.0, 95.4, 104.0, z0 + 1.0, "fridge_glyphs", SAND_LIGHT, 0.1)
    _sheet(b, -61.0, -50.6, 95.4, 104.0, z0 + 1.0, "fridge_glyphs2", SAND_LIGHT, 0.1)
    _b(b, -71.0, -63.0, y, 104.4, z0 + 1.0, z0 + 3.4, "#2a5aa8")
    _sheet(b, -70.2, -63.8, y + 0.6, 103.8, z0 + 3.4, "", "#1a1210", 0.08)
    b.rig("fridge_mummy", -67.0, y, z0 + 3.5)
    for k, (gx, gz, s) in enumerate(((-82.8, -11.2, 1.6), (-81.0, -11.0, 1.2), (-83.0, -12.8, 1.1),
                                     (-52.0, -11.0, 1.3))):
        _b(b, gx - s / 2.0, gx + s / 2.0, y, y + s * 0.7, gz - s / 2.0, gz + s / 2.0, "#ffc82a", material="metal")
    for tx, tz, yaw in ((-74.6, z0 + 1.4, 0.0), (-59.8, z0 + 1.4, 0.0), (-90.0, z0 + 1.4, 0.0)):
        _b(b, tx - 0.3, tx + 0.3, 100.0, 102.4, tz - 0.4, tz + 0.2, WOOD_DARK, collide=False)
        b.rig("ss_torch", tx, 102.6, tz, yaw=yaw, s=0.7)
    # outside: a palm, a camel, the photographer; flags on the pylon
    for px, h in ((-55.0, 10.0), (-103.0, 8.6)):
        b.cyl([px, y + h / 2.0, -6.4], [0.9, h, 0.9], "#a8743c", collide=False)
        for j in range(6):
            a = j / 6.0 * math.tau
            b.box([px + math.cos(a) * 2.0, y + h + 0.2, -6.4 + math.sin(a) * 2.0], [4.2, 0.4, 1.3], GREEN,
                  collide=False, r=[0.0, -a, -0.35])
    b.rig("fridge_camel", -66.0, y, -6.4, yaw=math.pi / 2.0, s=0.62)
    for px in (-108.4, -95.6):
        b.cyl([px, 126.5, -9.4], [0.5, 9.0, 0.5], WOOD_DARK, collide=False)
        b.rig("fridge_pennant", px, 130.4, -9.4, colour=RED if px < -100.0 else BLUE)
    # the bandage, and the way through
    bandage = _runner(c, [[(-67.0, y, -21.4), (-63.6, y, -18.4), (-59.0, y, -17.4), (-51.4, y, -17.4)]],
                      "fridge_bandage", period=3.6, v=9.0, r=1.5, w=2.6)
    c.node(-46.0, y, -17.6, WALK, m=bandage)
    c.node(-73.0, y, -15.4)
    c.node(-84.0, y, -17.2)
    c.climb(-94.0, -17.2, y, 122.0, face="x+", width=7.0, speed=17.0, wall=0.0, look="fridge_tape")
    c.node(-101.0, 122.0, -17.2)
    c.node(-95.6, 122.0, -17.2, JUMP)
    c.node(-80.0, 122.0, -18.0)
    c.power(-105.6, 122.0, -14.0)


def _arch(x: float) -> float:
    """The height of the rainbow's back at ``x``."""
    u = (x + 30.0) / 28.0
    return 122.0 + 14.0 * (1.0 - u * u)


def _drawing(c: Course) -> None:
    """A child's drawing held up with tape -- us, our house, the cat, the sun
    with a face on -- and its rainbow, drawn so hard that it stands out of the
    paper: run over it.  The crayons are still rolling down."""
    b = c.b
    f = FACE
    for i in range(3):
        for j in range(2):
            _sheet(b, -57.6 + i * 20.0, -37.6 + i * 20.0, 108.0 + j * 22.6, 130.6 + j * 22.6, f,
                   "fridge_draw%d" % (i + j * 3), "#fffdf6")
    for x, y, a in ((-56.0, 152.0, 0.6), (1.0, 152.0, -0.6), (1.0, 109.6, 0.6)):
        b.box([x, y, f + 0.3], [8.0, 3.0, 0.2], "#e8d9a0", r=[0.0, 0.0, a], collide=False)
    # the rainbow: five bands in thirty-five steps
    n, x0 = 35, -58.0
    dx = 56.0 / n
    for k in range(n):
        a = x0 + k * dx
        top = _arch(a + dx / 2.0)
        # (the top band goes on down behind the next one: one box to climb)
        _b(b, a, a + dx, top - 3.4, top, f, f + 12.0, RAINBOW[0], studs=True)
        _b(b, a, a + dx, top - 3.4, top - 1.7, f + 12.0, f + 12.1, RAINBOW[1], collide=False)
        for j in (2, 3, 4):
            _b(b, a, a + dx, top - 1.7 * (j + 1), top - 1.7 * j, f, f + 12.0, RAINBOW[j], collide=False)
    b.rig("fridge_sun", -8.4, 144.6, f + 0.6, r=5.0)
    b.rig("fridge_scribble", -44.0, 141.0, f + 0.3)
    # the pot the crayons come out of, on its magnet over the top of the arch
    _b(b, -36.0, -24.0, 143.6, 150.0, f, f + 12.6, BLUE)
    _b(b, -36.6, -23.4, 149.0, 150.6, f, f + 13.2, _shade(BLUE, 0.25))
    _sheet(b, -35.0, -25.0, 144.4, 148.6, f + 12.6, _text("CRAYONS", BLUE, "#ffffff", 10.0, 4.2), BLUE, 0.1)
    for k, col in enumerate((RED, YELLOW, GREEN, ORANGE, PURPLE)):
        px, pz = -34.0 + k * 2.0, f + 3.0 + (k % 3) * 3.0
        b.cyl([px, 152.4, pz], [1.8, 5.0, 1.8], col, collide=False)
        b.cone([px, 155.6, pz], [1.7, 1.6, 1.7], col, collide=False)
    paths = []
    for z, end in ((f + 3.2, ((-59.4, 122.0, f + 4.0), (-62.6, 122.0, f + 8.4), (-63.8, 122.0, f + 13.0),
                              (-64.2, 121.0, f + 17.0), (-64.6, 98.0, f + 21.0))),
                   (f + 8.8, ((-59.0, 122.0, f + 9.6), (-61.0, 122.0, f + 12.6), (-61.8, 121.2, f + 16.4),
                              (-62.2, 98.0, f + 21.0)))):
        line = [(-30.0, 143.0, z)] + [(-30.0 - 2.8 * j, _arch(-30.0 - 2.8 * j) + (0.3 if j else 0.0), z)
                                      for j in range(11)]
        paths.append(line + list(end))
    crayons = _runner(c, paths, "fridge_crayon", period=2.4, v=13.0, r=1.2, w=2.2, seq=[0, 1, 0, 0, 1, 1],
                      lanes=(f + 1.2, f + 10.8))
    c.node(-74.0, 122.0, f + 8.0, WALK, m=crayons)
    c.node(-30.0, _arch(-30.0), f + 6.0, WALK, m=crayons)
    c.node(-14.0, _arch(-14.0), f + 6.0)
    # the clip that holds the list, and the third checkpoint on it
    y = 122.0
    _b(b, -2.0, 10.0, y - 3.0, y, f, -9.0, PURPLE, studs=True)
    _b(b, -1.0, 9.0, y - 6.0, y - 3.0, f, -13.0, _shade(PURPLE, -0.2))
    c.node(0.4, y, -17.5)
    c.node(3.4, y, -17.5)
    c.checkpoint(3.4, y, -17.5, "the rainbow", yaw=math.pi / 2.0, r=5.0)


LIST = ((8.4, 122.0, -17.5), (12.0, 122.3, -16.4), (15.0, 119.4, -11.6), (16.6, 114.2, -4.6), (16.0, 108.8, 1.4),
        (12.8, 104.0, 4.6), (9.0, 99.8, 2.6), (6.8, 96.2, -2.8), (6.2, 93.8, -9.0))


def _list(c: Course) -> None:
    """The shopping list: yards of till roll curling down off the clip, and you
    down it to the door's handle."""
    b = c.b
    pts = [list(p) for p in LIST]
    slide = c.zipline(pts[0], (6.4, 92.0, -15.0), speed=25.0, look="ice", path=pts, hang=0.0, zone=2.6)
    # the paper under it, in lengths, its curling edges, what is on it
    fine: List[List[float]] = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(3):
            t = k / 3.0
            fine.append([0.5 * (2.0 * p1[a] + (p2[a] - p0[a]) * t + (2.0 * p0[a] - 5.0 * p1[a] + 4.0 * p2[a] - p3[a])
                                * t * t + (3.0 * p1[a] - p0[a] - 3.0 * p2[a] + p3[a]) * t ** 3) for a in range(3)])
    fine.append(pts[-1])
    for k, (p, q) in enumerate(zip(fine, fine[1:])):
        dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
        flat = math.hypot(dx, dz)
        yaw, pitch, size = math.atan2(dx, dz), math.atan2(-dy, flat), math.hypot(flat, dy)
        mid = [(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0 - 0.35, (p[2] + q[2]) / 2.0]
        part = b.box(mid, [8.0, 0.3, size + 0.5], "#fffef8", r=[pitch, yaw, 0.0], collide=False)
        _printed(part)["dec"] = "fridge_list%d" % (k % 4)
    b.rig("fridge_ticks", 9.0, 108.0, -4.0, pts=[v for p in fine for v in b.at(*p)])
    c.node(8.0, 122.0, -17.5, WALK, zip=slide)
    # the handle it ends on: chrome, with a rubber mat
    y, x0, x1, z1 = 92.0, 0.0, SPLIT - 0.6, -8.0
    _b(b, x0, x1, y - 2.4, y - 0.3, FACE, z1, CHROME, material="metal")
    _b(b, x0 + 0.8, x1, y - 0.3, y, FACE, z1 - 0.8, "#3a4048", studs=True)
    _b(b, x0, x0 + 0.8, y - 0.3, y, FACE, z1, CHROME, material="metal", collide=False)
    _b(b, x0 + 0.8, x1, y - 0.3, y, z1 - 0.8, z1, CHROME, material="metal", collide=False)
    for x in (x0 + 5.0, x1 - 5.0):
        _b(b, x - 1.6, x + 1.6, y - 12.0, y - 2.4, FACE, FACE + 3.4, CHROME, material="metal")
        b.box([x, y - 6.0, FACE + 7.6], [2.0, 12.0, 2.0], CHROME, material="metal", r=[0.84, 0.0, 0.0], collide=False)
    _sheet(b, -3.0, 18.0, 100.4, 106.0, FACE, _text("MIND THE DOOR", "#ffd21a", INK, 21.0, 5.6), YELLOW)
    c.node(7.0, y, -16.0)


# ================================================================= the inside
def _raid(c: Course) -> int:
    """The door and the shelf that comes out through it (both the browser's to
    draw): get on while it is out, and it takes you in."""
    b = c.b
    ident = c.machine("fridge_door", hinge=b.at(FX1, S1, (FACE + FZ1) / 2.0), len=FX1 - SPLIT - 0.6, th=FACE - FZ1,
                      y0=-78.0, y1=64.0, shelf=b.at(50.6, S1, -34.0) + [59.6, 32.0], reach=28.0, period=10.4, ph=0.0,
                      swing=[[0.0, 0.0], [0.17, 1.0], [0.70, 1.0], [0.88, 0.0], [1.0, 0.0]],
                      slide=[[0.0, 0.0], [0.09, 0.0], [0.23, 1.0], [0.63, 1.0], [0.77, 0.0], [1.0, 0.0]])
    c.node(17.2, S1, -21.6)
    c.ride(ident, 0, at=(-17.0, 8.0))
    return ident


def _inside(b: ArenaArea, rng: random.Random) -> None:
    """What is behind the door: the shelves, the light at the top that comes
    on (does it go off?), frost, everybody's food -- and at the back of the
    bottom shelf the tub nobody has opened since the summer."""
    def shelf(x0: float, x1: float, z0: float, z1: float, y: float, rims: str) -> None:
        _b(b, x0, x1, y - 1.2, y, z0, z1, ICE_MID, studs=True)
        for side in rims.split():
            if side == "z+":
                _b(b, x0, x1, y - 1.5, y - 0.2, z1, z1 + 0.7, CHROME, material="metal", collide=False)
            elif side == "z-":
                _b(b, x0, x1, y - 1.5, y - 0.2, z0 - 0.7, z0, CHROME, material="metal", collide=False)
            elif side == "x+":
                _b(b, x1, x1 + 0.7, y - 1.5, y - 0.2, z0, z1, CHROME, material="metal", collide=False)
            else:
                _b(b, x0 - 0.7, x0, y - 1.5, y - 0.2, z0, z1, CHROME, material="metal", collide=False)
    shelf(14.0, IX1, IZ0, -78.2, S1, "z+ x-")
    shelf(IX0, -15.0, IZ0, -78.2, S1, "z+ x+")
    shelf(-15.6, 62.0, -116.0, -80.0, S2, "z+ z- x+ x-")
    # what the shelves hang on
    for y in (S1, S2, S3):
        for z in (-118.0, -82.0):
            _b(b, IX0, IX0 + 1.6, y - 3.4, y - 1.2, z - 2.0, z + 2.0, FROST, collide=False)
            _b(b, IX1 - 1.6, IX1, y - 3.4, y - 1.2, z - 2.0, z + 2.0, FROST, collide=False)
    for x in (-15.0, 61.0):
        _b(b, x, x + 1.0, S2, 152.0, -117.7, -116.7, CHROME, material="metal", collide=False)
    # the light, the dial, the switch the door presses
    _b(b, 54.0, 84.0, 149.4, 152.0, -72.0, -50.0, FROST)
    _b(b, 55.6, 82.4, 148.6, 149.4, -70.4, -51.6, "#e2f6ff", material="neon", collide=False)
    b.rig("fridge_light", 69.0, 148.0, -61.0)
    b.box([88.9, 145.0, -62.0], [18.0, 3.6, 0.2], ICE, r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal=_text("IT STAYS ON. YOU ARE WELCOME", "#cdeaff", ICE_SHADE, 18.0, 3.6))
    b.cyl([88.6, 140.0, -100.0], [12.0, 1.6, 12.0], FROST, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([87.7, 140.0, -100.0], [0.4, 7.0, 1.0], RED, r=[0.7, 0.0, 0.0], collide=False)
    b.box([88.9, 131.0, -100.0], [16.0, 3.4, 0.2], ICE, r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal=_text("COLD - COLDER - TODAY", "#cdeaff", ICE_SHADE, 16.0, 3.4))
    b.rig("fridge_mist", 22.0, 88.0, -60.0, w=120.0, d=56.0, n=26)
    b.rig("ss_snowfall", -2.0, 150.0, -100.0, r=30.0, n=70, h=60.0)
    # on the entry shelf, along the back wall: cola, pickles, last night's
    for i in range(3):
        for j in range(2):
            cx, cz = 48.0 + i * 7.2, -118.6 + j * 7.2
            b.cyl([cx, S1 + 6.0, cz], [6.6, 12.0, 6.6], RED if (i + j) % 2 else "#2a8a4a", material="metal")
            b.cyl([cx, S1 + 12.1, cz], [5.6, 0.4, 5.6], CHROME, material="metal", collide=False)
            if j == 1:
                b.box([cx, S1 + 6.0, cz + 3.2], [4.0, 6.0, 0.3], "#ffffff", collide=False,
                      decal=_text("FIZZ", "#ffffff", RED, 4.0, 6.0))
    b.cyl([75.0, S1 + 8.0, -115.0], [13.0, 16.0, 13.0], "#d8f2b0", material="glass", alpha=0.55)
    b.cyl([75.0, S1 + 17.0, -115.0], [12.0, 2.0, 12.0], "#e8b92a", material="metal")
    b.rig("fridge_pickles", 75.0, S1 + 1.0, -115.0, r=4.6, h=13.0)
    _b(b, 66.0, 88.0, S1, S1 + 2.6, -100.0, -82.0, "#f0dcc0", studs=True)
    _b(b, 66.0, 88.0, S1 + 2.6, S1 + 3.0, -100.0, -82.0, "#e8402f", collide=False)
    b.box([77.0, S1 + 3.1, -91.0], [20.0, 0.2, 16.0], "#fff4d8", collide=False)
    _b(b, 56.0, 64.0, S1, S1 + 5.0, -98.0, -90.0, "#b8f0e0", material="glass", alpha=0.6)
    _b(b, 55.4, 64.6, S1 + 5.0, S1 + 6.2, -98.6, -89.4, TEAL)
    # on the other one, past the jelly: the thing at the back
    _b(b, -44.4, -38.0, S1, S1 + 7.0, -122.0, -111.0, "#a8c8a0", material="glass", alpha=0.7)
    _b(b, -44.8, -37.6, S1 + 7.0, S1 + 8.0, -122.4, -110.6, GREEN)
    b.rig("fridge_thing", -41.0, S1 + 3.0, -111.0)
    _b(b, -44.0, -39.0, S1, S1 + 9.0, -90.0, -79.4, "#ffffff")
    b.box([-38.94, S1 + 5.0, -84.7], [9.0, 5.0, 0.12], "#ffffff", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal=_text("BEST BEFORE ALWAYS", "#ffffff", BLUE, 9.0, 5.0))
    # down below, under the shelves: bottles, a cabbage, the drawers
    for k in range(6):
        cx = 24.0 + k * 11.4
        b.cyl([cx, 30.0, -108.0], [9.4, 50.0, 9.4], ("#2f8f4f", "#8a4a1c", "#d0303a", "#f0b020", "#3f7fd8",
                                                     "#2f8f4f")[k], material="glass", alpha=0.8, collide=False)
        b.cyl([cx, 62.0, -108.0], [4.2, 14.0, 4.2], ("#2f8f4f", "#8a4a1c", "#d0303a", "#f0b020", "#3f7fd8",
                                                     "#2f8f4f")[k], material="glass", alpha=0.8, collide=False)
        b.cyl([cx, 70.0, -108.0], [4.8, 3.0, 4.8], YELLOW, collide=False)
    b.sphere([-32.0, 20.0, -100.0], [24.0, 22.0, 24.0], "#8fd86a", collide=False)
    _b(b, 20.0, IX1, 5.0, 10.0, -92.0, -40.0, ICE_DEEP)
    _b(b, IX0, 10.0, 5.0, 10.0, -92.0, -40.0, ICE_DEEP)
    # icicles from the ceiling, frost in the corners
    for k in range(34):
        x, z = rng.uniform(IX0 + 2.0, 50.0), rng.uniform(IZ0 + 2.0, -44.0)
        if -46.0 < x < -28.0 and -110.0 < z < -92.0:
            continue
        h = rng.uniform(2.0, 6.5)
        b.cone([x, 152.0 - h / 2.0, z], [1.5 + h * 0.12, h, 1.5 + h * 0.12], FROST if k % 3 else ICE,
               r=[math.pi, 0.0, 0.0], collide=False, material="glass", alpha=0.85)


def _eggs(c: Course) -> None:
    """Devilled eggs in two rows on a wire rack, no longer very fresh: they
    give way under you.  Their friends in the box have seen it all, and have
    written it on the wall."""
    b = c.b
    y = S1
    c.node(33.6, y, -86.0)
    c.node(29.0, y, -98.0)
    c.checkpoint(27.0, y, -98.0, "the fridge", yaw=-math.pi / 2.0, r=5.0)
    keys = []
    for j, z in enumerate((-94.0, -103.0)):
        for s in (-1.7, 1.7):
            b.cyl([-0.5, y - 4.6, z + s], [0.5, 29.0, 0.5], CHROME, r=[0.0, 0.0, math.pi / 2.0], material="metal",
                  collide=False)
        for i in range(4):
            x = 9.4 - i * 6.9
            key = "egg%d" % (j * 4 + i)
            with b.detached() as parts:
                _b(b, x - 2.35, x + 2.35, y - 2.2, y, z - 2.15, z + 2.15, "#fffdf6")
                b.add("hemi", [x, y - 2.3, z], [6.7, 4.5, 6.2], "#fffdf6", r=[math.pi, 0.0, 0.0], collide=False)
                b.cyl([x, y - 0.02, z], [6.7, 0.1, 6.2], "#fffaf0", collide=False, r=[0.0, 0.4, 0.0])
                b.cyl([x, y + 0.05, z], [3.7, 0.2, 3.5], "#ffb41f", collide=False)
            b.dynamic(key, parts, on=True, group="crumble")
            lo, hi = b.at(x - 2.35, y, z - 2.15), b.at(x + 2.35, y, z + 2.15)
            c.extra["crumble"].append({"key": key, "rect": [lo[0], hi[0], lo[2], hi[2]], "y": round(y, 2)})
            if j == 0:
                keys.append((x, z, key))
    c.node(16.2, y, -95.0, JUMP, crumble=[k for _, _, k in keys])
    for x, z, _ in keys:
        c.node(x, y, z, JUMP)
    # the box, with the others in it; what they spelled
    _b(b, -13.0, 12.0, S1 + 10.0, S1 + 13.0, -122.9, -114.0, "#b8a890", studs=True)
    b.rig("fridge_eggs", -0.5, S1 + 13.0, -118.4, n=5, gap=4.8)
    text, x = "SEND HELP - THE EGGS", -29.0
    for k, ch in enumerate(text):
        if ch not in " -":
            b.box([x, S1 - 6.0 + 0.9 * math.sin(k * 2.1), IZ0 + 0.5], [2.6, 3.4, 1.0],
                  (RED, YELLOW, BLUE, GREEN, ORANGE)[k % 5], collide=False, r=[0.0, 0.0, 0.16 * math.sin(k * 3.3)],
                  decal=_text(ch, (RED, YELLOW, BLUE, GREEN, ORANGE)[k % 5], "#ffffff", 2.6, 3.4))
        x += 2.9 if ch != " " else 1.8


def _jelly(c: Course) -> None:
    """A jelly on a plate, and it is springy."""
    b = c.b
    y = S1
    c.node(-18.6, y, -96.0)
    b.cyl([-31.0, y + 0.2, -99.0], [17.0, 0.4, 17.0], "#ffffff", collide=False)
    c.jelly(-37.0, -25.0, -105.0, -93.0, y, "#ff4a6a", up=63.0, thick=2.0)
    b.rig("fridge_jelly", -31.0, y + 2.0, -99.0)
    c.node(-31.0, y + 2.0, -99.0, PAD)
    c.node(-11.6, S2, -98.0)


def _cheese(c: Course) -> None:
    """The cheese: a tunnel through a block of it, a cave in the middle with a
    window, and the mice that live there going about their business."""
    b = c.b
    y0, y1 = S2, 132.6
    ch, dp = CHEESE, CHEESE_DEEP
    for x0, x1 in ((-8.0, 8.0), (26.0, 40.0)):
        _b(b, x0, x1, y0, y1, -114.6, -103.4, ch)
        _b(b, x0, x1, y0, y1, -92.6, -81.4, ch)
        _b(b, x0, x1, 125.0, y1, -103.4, -92.6, dp)
        _b(b, x0, x1, y0, y0 + 0.08, -103.4, -92.6, CHEESE_LIGHT, collide=False)
    _b(b, 8.0, 26.0, y0, y1, -114.6, -111.0, ch)
    for x0, x1, lo, hi in ((8.0, 13.0, y0, y1), (21.0, 26.0, y0, y1), (13.0, 21.0, y0, 117.4),
                           (13.0, 21.0, 124.0, y1)):
        _b(b, x0, x1, lo, hi, -85.0, -81.4, ch)
    _b(b, 8.0, 26.0, 127.0, y1, -111.0, -85.0, dp)
    _b(b, 8.0, 26.0, y0, y0 + 0.08, -111.0, -85.0, CHEESE_LIGHT, collide=False)
    _b(b, -8.0, 40.0, y1, y1 + 0.5, -114.8, -81.2, CHEESE_LIGHT, collide=False)
    # holes in it, outside and in
    for k, (x, y, r) in enumerate(((-5.0, 119.0, 2.2), (-2.0, 128.0, 3.0), (3.4, 121.6, 3.4), (5.6, 129.6, 1.5),
                                   (10.0, 129.8, 1.7), (24.0, 121.0, 1.5), (29.0, 118.6, 3.0), (32.8, 127.0, 3.6),
                                   (37.0, 120.0, 2.0), (17.0, 129.4, 2.0), (36.0, 116.0, 1.2), (0.0, 116.0, 1.2))):
        b.cyl([x, y, -81.36], [r * 2.0, 0.12, r * 2.0], CHEESE_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([x + 0.3, y - 0.3, -81.28], [r * 1.5, 0.08, r * 1.5], _shade(CHEESE_DARK, -0.25),
              r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for x, sgn in ((-8.0, -1.0), (40.0, 1.0)):
        for y, z, r in ((120.0, -109.0, 2.6), (128.8, -99.0, 2.2), (119.0, -86.4, 2.4), (129.0, -88.0, 1.6)):
            b.cyl([x + sgn * 0.04, y, z], [r * 2.0, 0.12, r * 2.0], CHEESE_DARK, r=[0.0, 0.0, math.pi / 2.0],
                  collide=False)
    for y, x, r in ((121.0, 10.0, 1.2), (124.0, 17.0, 1.7), (118.6, 17.0, 1.1), (123.6, 24.4, 0.9)):
        b.cyl([x, y, -110.94], [r * 2.0, 0.12, r * 2.0], CHEESE_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the mouse holes, a lamp somebody has rigged up, a notice
    for x in (12.6, 21.4):
        for z, s in ((-110.95, 1.0), (-85.05, -1.0)):
            if s < 0 and 13.0 < x < 21.0:
                continue
            _b(b, x - 2.0, x + 2.0, y0, y0 + 3.4, min(z, z + s * 0.1), max(z, z + s * 0.1), "#3a2408", collide=False)
    b.rig("fridge_bulb", 17.0, 126.9, -98.0)
    for x in (0.0, 33.0):
        _b(b, x - 2.0, x + 2.0, 124.6, 125.0, -99.0, -97.0, "#fff4b0", material="neon", collide=False)
    b.box([-8.1, 121.6, -107.6], [6.0, 2.6, 0.12], "#fffaf0", r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal=_text("NO CATS", "#fffaf0", RED, 6.0, 2.6))
    mice = _runner(c, [[(12.6, y0, -113.0), (12.6, y0, -83.0)], [(21.4, y0, -83.0), (21.4, y0, -113.0)]],
                   "fridge_mouse", period=1.7, v=15.0, r=1.15, w=1.3, force=26.0, up=13.0)
    c.node(-4.0, y0, -98.0)
    c.node(6.4, y0, -98.0, WALK, m=mice)
    c.node(27.6, y0, -98.0)
    c.node(43.0, y0, -98.0)


def _milk(c: Course) -> None:
    """Spilt milk, and a bendy straw that will have you out of it."""
    b = c.b
    y = S2
    cx, cz = 55.4, -87.0
    _b(b, cx - 6.0, cx + 6.0, y, y + 24.0, cz - 6.0, cz + 6.0, "#ffffff")
    _b(b, cx - 6.02, cx + 6.02, y + 4.0, y + 9.0, cz - 6.02, cz + 6.02, BLUE, collide=False)
    b.box([cx, y + 15.6, cz + 6.06], [10.0, 9.0, 0.1], "#ffffff", collide=False, decal="fridge_milk")
    b.box([cx - 6.06, y + 15.6, cz], [10.0, 9.0, 0.1], "#ffffff", r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal="fridge_milk")
    b.wedge([cx, y + 27.0, cz - 3.0], [12.0, 6.0, 6.0], "#eef4ff", r=[0.0, 0.0, 0.0], collide=False)
    b.wedge([cx, y + 27.0, cz + 3.0], [12.0, 6.0, 6.0], "#ffffff", r=[0.0, math.pi, 0.0], collide=False)
    _b(b, cx - 6.0, cx + 6.0, y + 30.0, y + 32.0, cz - 0.4, cz + 0.4, BLUE, collide=False)
    b.cyl([50.0, y + 0.05, -102.0], [13.0, 0.1, 13.0], "#ffffff", collide=False)
    b.cyl([56.6, y + 0.045, -99.0], [8.0, 0.09, 8.0], "#ffffff", collide=False)
    b.rig("fridge_milkfall", 57.0, y, -80.0, h=52.0, w=8.0)
    # the straw: up past the shelf, round the bend
    path = [(50.0, y, -102.0), (50.0, y + 9.0, -102.0), (50.0, y + 19.0, -102.0), (49.8, y + 26.0, -102.0),
            (48.2, y + 29.0, -102.0), (45.4, y + 30.2, -102.0), (41.4, y + 29.0, -102.0)]
    straw = c.zipline(path[0], (38.0, S3, -101.6), speed=27.0, look="", path=path, hang=0.0, zone=3.2)
    for k, (p, q) in enumerate(zip(path[1:], path[2:])):
        d = math.dist(p, q)
        roll = math.atan2(p[0] - q[0], q[1] - p[1])
        n = max(1, int(round(d / 2.2)))
        for j in range(n):
            t = (j + 0.5) / n
            at = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + 2.4, p[2]]
            b.cyl(at, [6.8, d / n + (0.25 if k > 2 else 0.0), 6.8], ("#ff4a5a", "#ffffff")[(j + k) % 2],
                  r=[0.0, 0.0, roll], collide=False, material="glass", alpha=0.55)
    b.rig("fridge_slurp", 50.0, y + 9.0, -102.0, h=18.0)
    c.node(50.0, y, -100.0, WALK, zip=straw)


def _frozen(c: Course, rng: random.Random) -> None:
    """The frozen shelf: a burst bag of peas, the salad spinner somebody put
    away in here, frost on everything; the last checkpoint, and the fan."""
    b = c.b
    y = S3
    z0, z1 = -119.0, -83.0
    sx, sz, r = -3.0, -101.0, 10.0
    half = r + 1.6
    for x0, x1, a, d in ((sx + half, 43.0, z0, z1), (IX0, sx - half, z0, z1), (sx - half, sx + half, z0, sz - half),
                         (sx - half, sx + half, sz + half, z1)):
        _b(b, x0, x1, y - 1.2, y, a, d, FROST if x0 > 0 else ICE, studs=x0 < 0)
    _b(b, IX0, 43.0, y - 1.5, y - 0.2, z1, z1 + 0.7, CHROME, material="metal", collide=False)
    _b(b, 43.0, 43.7, y - 1.5, y - 0.2, z0, z1, CHROME, material="metal", collide=False)
    c.node(38.0, y, -101.6)
    # the peas, the bag they are out of; ice under your feet
    c.ice(9.6, 34.0, z0, z1, y)
    _b(b, 9.8, 34.0, y, y + 0.05, z0 + 4.0, z1, "#e2f6ff", collide=False, material="glass", alpha=0.7)
    _b(b, 9.0, 36.0, y, y + 9.0, IZ0, z0 + 4.0, "#36b45a")
    _b(b, 9.0, 36.0, y + 9.0, y + 10.2, IZ0 + 1.0, z0 + 3.0, "#2a9048", collide=False)
    b.box([22.5, y + 5.0, z0 + 4.08], [20.0, 6.4, 0.12], "#36b45a", collide=False, decal="fridge_peas")
    peas = []
    for k, (px, ph) in enumerate(((29.6, 0.0), (22.0, 1.1), (14.4, 2.2))):
        _b(b, px - 2.2, px + 2.2, y, y + 4.0, z0 + 4.0, z0 + 4.1, "#0f3a1c", collide=False)
        peas.append(_runner(c, [[(px, y, z0 + 2.0), (px, y, z1), (px, y - 1.0, z1 + 2.6), (px, y - 60.0, z1 + 8.0)]],
                            "fridge_pea", period=3.3, v=21.0, r=1.7, w=1.6, phase=ph))
    c.node(35.8, y, -101.6, WALK, m=peas)
    c.node(9.0, y, -101.0)
    # the spinner
    c.turntable(sx, y, sz, r, w=1.05, look="sun", colour=ICE, skip=("x0", "x1"))
    b.rig("fridge_spinner", sx, y, sz, r=r, w=1.05)
    c.node(-16.4, y, -101.0)
    c.node(-21.0, y, -101.0)
    c.checkpoint(-21.0, y, -101.0, "the freezer", yaw=-math.pi / 2.0, r=5.0)
    c.power(-19.0, y, -88.0)
    # ice cream, fish fingers, an ice tray, all of it frosted over
    b.cyl([-24.0, y + 5.0, -87.4], [7.6, 10.0, 7.6], PINK)
    b.cyl([-24.0, y + 10.6, -87.4], [8.4, 1.4, 8.4], "#fff4f8", collide=False)
    b.box([-24.0, y + 5.0, -83.7], [5.4, 4.0, 0.2], "#fff4f8", collide=False,
          decal=_text("VERY VANILLA", "#fff4f8", PINK, 5.4, 4.0))
    _b(b, -44.4, -36.0, y, y + 5.0, -92.0, -83.4, ORANGE)
    b.box([-40.2, y + 2.6, -83.3], [7.6, 3.4, 0.2], ORANGE, collide=False,
          decal=_text("FISH FINGERS", ORANGE, "#ffffff", 7.6, 3.4))
    for i in range(4):
        for j in range(2):
            _b(b, -14.0 + i * 3.2, -11.4 + i * 3.2, y, y + 2.4, -118.0 + j * 3.2, -115.4 + j * 3.2, "#d8f4ff",
               material="glass", alpha=0.7)
    for k in range(16):
        x, z = rng.uniform(IX0 + 1.5, 7.0), rng.choice((z0 + 0.9, z1 - 0.9))
        h = rng.uniform(1.0, 3.6)
        b.cone([x, y + h / 2.0, z], [1.6 + h * 0.2, h, 1.6 + h * 0.2], "#ffffff" if k % 2 else ICE, collide=False)
    # the fan: walk into it
    c.updraft(-41.8, -32.2, -105.8, -96.2, y, TOP + 5.0, lift=27.0, look="moon")
    b.rig("fridge_fan", -37.0, 151.0, -101.0, r=4.4)
    for x0, x1, a, d in ((-42.6, -42.0, -106.6, -95.4), (-32.0, -31.4, -106.6, -95.4), (-42.0, -32.0, -106.6, -106.0),
                         (-42.0, -32.0, -96.0, -95.4)):
        _b(b, x0, x1, 150.4, 152.0, a, d, CHROME, material="metal", collide=False)
    c.node(-30.4, y, -101.0)
    c.node(-37.0, y, -101.0, WALK, lift=1)


# ================================================================== the summit
def _summit(c: Course, rng: random.Random) -> None:
    """The top of the fridge, which has not been dusted since they moved in:
    what has been thrown up here and forgotten, the dust bunnies on their
    rounds, and the cereal box castle with a birthday balloon caught on it."""
    b = c.b
    y = TOP
    c.node(-26.0, y, -101.0)
    # the vent's surround
    for x0, x1, a, d in ((-43.0, -42.0, -107.0, -95.0), (-42.0, -32.0, -107.0, -106.0), (-42.0, -32.0, -96.0, -95.0)):
        _b(b, x0, x1, y, y + 0.7, a, d, CHROME, material="metal")
    # drifts of dust, and what is lying about in them
    for k in range(46):
        x, z = rng.uniform(FX0 + 3.0, FX1 - 3.0), rng.uniform(FZ0 + 3.0, FZ1 - 3.0)
        s = rng.uniform(4.0, 11.0)
        if -50.0 < x < 57.0 and -121.0 < z < -76.0 or not FX0 + 6.0 < x < FX1 - 6.0 or not FZ0 + 6.0 < z < FZ1 - 6.0:
            continue
        b.cyl([x, y + 0.02 + k * 0.001, z], [s, 0.1 + k * 0.002, s * rng.uniform(0.6, 1.0)], "#c9c8bc" if k % 2
              else "#d8d7cb", collide=False)
    # a ball, a cookery book, a cake tin, a paper aeroplane, a lost slipper
    b.sphere([-72.0, y + 9.0, -60.0], [18.0, 18.0, 18.0], RED)
    for k in range(3):
        b.add("torus", [-72.0, y + 9.0, -60.0], [18.3, 1.6, 18.3], ("#ffffff", YELLOW, "#ffffff")[k],
              r=[k * 1.05, 0.0, k * 0.8], collide=False)
    _b(b, -104.0, -80.0, y, y + 5.0, -112.0, -94.0, "#2f6fb8")
    _b(b, -103.4, -80.6, y + 0.8, y + 4.2, -94.0, -93.4, "#fff6e0", collide=False)
    _printed(_b(b, -101.0, -83.0, y + 5.0, y + 5.1, -109.0, -97.0, "#2f6fb8", collide=False))["dec"] = "fridge_book"
    b.cyl([72.0, y + 6.0, -110.0], [26.0, 12.0, 26.0], TEAL, material="metal")
    b.cyl([72.0, y + 12.6, -110.0], [27.0, 1.4, 27.0], "#ffffff", material="metal")
    b.cyl([72.0, y + 6.0, -110.0], [26.3, 5.0, 26.3], "#f6e6b8", collide=False)
    b.rig("fridge_plane", 0.0, y + 34.0, -10.0, r=70.0)
    _b(b, -66.0, -46.0, y, y + 1.4, -124.0, -115.0, PINK)
    _b(b, -56.0, -46.0, y + 1.4, y + 5.4, -124.0, -115.0, _shade(PINK, 0.2))
    # last year's decorations in their box, half out
    _b(b, 60.0, 90.0, y, y + 11.0, -62.0, -42.0, "#c89a5c")
    b.box([75.0, y + 6.0, -41.9], [22.0, 6.0, 0.2], "#c89a5c", collide=False,
          decal=_text("XMAS (TREE)", "#c89a5c", INK, 22.0, 6.0))
    for k, col in enumerate((RED, "#ffd84a", BLUE, GREEN, RED, "#ffd84a", PURPLE)):
        b.sphere([64.0 + k * 3.7, y + 12.4 + (k % 2) * 0.8, -52.0 + (k % 3) * 3.0 - 3.0], [4.4, 4.4, 4.4], col,
                 collide=False, material="metal")
    b.rig("fridge_spider", 62.0, CEILING - 9.0, -88.0)
    # the bunnies on their rounds
    rounds = []
    for x0, z0, x1, z1 in ((-15.0, -117.0, -15.0, -85.0), (-5.0, -85.0, -5.0, -117.0)):
        rounds.append([(x0, y, z0), (x1, y, z1)])
    bunnies = _runner(c, rounds, "fridge_bunny", period=2.3, v=13.0, r=1.9, w=1.7, hop=[5.4, 2.2], force=30.0,
                      up=14.0)
    c.node(-20.6, y, -101.0, WALK, m=bunnies)
    c.node(1.0, y, -100.0)
    for x, z in ((-15.0, -119.0), (-5.0, -119.0), (-15.0, -83.0), (-5.0, -83.0)):
        b.cyl([x, y + 1.0, z], [6.4, 2.0, 6.4], "#bdbcb0")
        b.cyl([x, y + 2.3, z], [4.2, 1.0, 4.2], "#cfcec2", collide=False)
    _castle(c)


def _castle(c: Course) -> None:
    """The castle: cereal boxes, toilet rolls, cocktail sticks and most of a
    roll of tape.  Its gate, the yard, the keep with a tape strip up the front
    of it, the finish on its roof."""
    b = c.b
    y = TOP
    card, inside = "#d8412f", "#d9bd8c"
    # the yard's walls, printed outside and plain card inside; the gate
    wx0, wx1, wz0, wz1, wh = 5.0, 25.0, -117.0, -83.0, 13.0
    _b(b, wx0, wx0 + 1.4, y, y + wh, wz0, -106.0, card)
    _b(b, wx0, wx0 + 1.4, y, y + wh, -94.0, wz1, card)
    _b(b, wx0, wx0 + 1.4, y + 10.4, y + wh, -106.0, -94.0, card)
    _b(b, wx0 + 1.4, wx1, y, y + wh, wz0, wz0 + 1.4, card)
    _b(b, wx0 + 1.4, wx1, y, y + wh, wz1 - 1.4, wz1, card)
    for k in range(5):
        z = wz0 + 3.4 + k * 6.8
        _b(b, wx0, wx0 + 1.4, y + wh, y + wh + 2.4, z - 1.7, z + 1.7, card if k % 2 else YELLOW, collide=False)
    for k in range(3):
        x = wx0 + 4.4 + k * 6.6
        for z0, z1 in ((wz0, wz0 + 1.4), (wz1 - 1.4, wz1)):
            _b(b, x - 1.7, x + 1.7, y + wh, y + wh + 2.4, z0, z1, YELLOW if k % 2 else card, collide=False)
    b.box([wx0 - 0.06, y + 6.4, -111.5], [9.4, 8.6, 0.1], card, r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal="fridge_cereal1")
    b.box([wx0 - 0.06, y + 6.4, -88.5], [9.4, 8.6, 0.1], card, r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal="fridge_cereal2")
    # the drawbridge: lolly sticks on their strings
    for k in range(5):
        z = -104.4 + k * 2.2
        _b(b, wx0 - 6.4, wx0, y, y + 0.3, z - 1.0, z + 1.0, WOOD_LIGHT if k % 2 else WOOD, collide=False)
    for z in (-105.6, -94.4):
        b.rig("fridge_string", wx0, y + 11.4, z, q=[wx0 - 6.0, y + 0.4, z])
    # the keep: a whole box on its end, the back of it to the yard
    kx0, kx1, kz0, kz1, ky = 25.0, 50.0, -115.0, -83.6, y + 16.0
    _b(b, kx0, kx1, y, ky - 0.6, kz0, kz1, YELLOW)
    _b(b, kx0, kx1, ky - 0.6, ky, kz0, kz1, inside, studs=True)
    _sheet(b, 27.0, 48.0, y + 1.0, ky - 1.4, kz1, "fridge_cereal3", YELLOW, 0.12)
    b.box([kx1 + 0.06, y + 7.8, (kz0 + kz1) / 2.0], [28.0, 13.6, 0.12], YELLOW, r=[0.0, math.pi / 2.0, 0.0],
          collide=False, decal="fridge_facts")
    # its battlements (open to the yard), its towers of toilet roll
    for k in range(6):
        x = kx0 + 3.0 + k * 3.9
        for z0, z1 in ((kz0, kz0 + 1.0), (kz1 - 1.0, kz1)):
            _b(b, x - 1.2, x + 1.2, ky, ky + 2.6, z0, z1, RED if k % 2 else card)
    for k in range(7):
        z = kz0 + 3.0 + k * 4.2
        _b(b, kx1 - 1.0, kx1, ky, ky + 2.6, z - 1.2, z + 1.2, RED if k % 2 else card)
    for x, z in ((wx0 + 0.7, wz0 + 0.7), (wx0 + 0.7, wz1 - 0.7), (kx1, kz0), (kx1, kz1)):
        h = 20.0 if x > 30.0 else 17.0
        b.cyl([x, y + h / 2.0, z], [6.0, h, 6.0], inside)
        for j in range(3):
            b.cyl([x, y + 2.0 + j * (h - 4.0) / 2.0, z], [6.2, 1.2, 6.2], "#c6a470", collide=False)
        b.cone([x, y + h + 3.0, z], [8.4, 6.0, 8.4], BLUE if x > 30.0 else GREEN, collide=False)
        b.cyl([x, y + h + 8.0, z], [0.3, 4.4, 0.3], WOOD_LIGHT, collide=False)
        b.rig("fridge_pennant", x, y + h + 9.6, z, colour=YELLOW if x > 30.0 else RED, s=0.7)
    # in the yard: the free toy, still in its bag; crumbs of the last battle
    _b(b, 8.4, 13.4, y, y + 1.0, -115.0, -109.6, "#bfe8ff", material="glass", alpha=0.6)
    b.rig("fridge_toy", 10.8, y + 1.0, -112.2)
    # up the tape to the finish
    c.climb(kx0, -99.4, y, ky, face="x-", width=8.0, speed=17.0, wall=0.0, look="fridge_tape")
    c.node(29.6, ky, -99.4)
    c.checkpoint(37.0, ky, -99.4, "the birthday balloon", yaw=math.pi / 2.0, r=7.0, finish=True)
    c.node(38.0, ky, -99.4)
    _b(b, 45.0, 47.4, ky, ky + 0.6, -112.0, -109.6, "#ffffff", studs=True)
    b.rig("fridge_balloon", 46.2, ky + 0.6, -110.8, h=24.0)
    b.rig("fridge_bunting", kx0 + 1.0, ky + 7.0, kz0 + 0.4, q=[kx1 - 0.4, ky + 9.4, kz0 + 0.4])
    b.rig("fridge_bunting", kx0 + 1.0, ky + 7.0, kz1 - 0.4, q=[kx1 - 0.4, ky + 9.4, kz1 - 0.4], seed=3.0)
    for z in (kz0 + 0.4, kz1 - 0.4):
        b.cyl([kx0 + 1.0, ky + 3.6, z], [0.5, 7.2, 0.5], WOOD_LIGHT, collide=False)
    c.power(44.0, ky, -90.0)


# ================================================================= the course
def build(b: ArenaArea) -> None:
    rng = random.Random(20261231)
    b.void = True
    b.kill_y = -60.0
    _room(b)
    _units(b)
    _breakfast_room(b)
    _somebody(b)
    _fridge(b)
    c = Course(b, THEME)
    # ---- the island: the start, the sink, the toaster
    _island(b)
    c.start(-19.0, 24.0, 129.0, math.pi, width=34.0, depth=18.0)
    _breakfast(c, rng)
    c.node(-19.0, 24.0, 123.0)
    lanes = _sink(c)
    c.node(-19.0, TABLE, 112.0, JUMP)
    for lane in lanes:
        c.ride(lane, how=JUMP, m=lane if lane == lanes[-1] else None)
    c.node(-24.0, TABLE, 80.8)
    _loaf(c)
    _toaster(c)
    # ---- the door: the tray, the letters, the magnets, the tomb, the drawing
    _stickers(b)
    _tray(c)
    _letters(c)
    _magnets(c)
    _tomb(c)
    _drawing(c)
    _list(c)
    # ---- in: the shelf, the eggs, the jelly, the cheese, the milk, the peas
    _raid(c)
    _inside(b, rng)
    _eggs(c)
    _jelly(c)
    _cheese(c)
    _milk(c)
    _frozen(c, rng)
    # ---- and out on top
    _summit(c, rng)
    b.camera(-19.0, 64.0, 168.0, -20.0, 64.0, -20.0)
    b.camera(-92.0, 96.0, 74.0, -30.0, 70.0, -26.0)
    b.camera(-70.0, 126.0, 40.0, -20.0, 112.0, -26.0)
    b.camera(44.0, 120.0, 44.0, 24.0, 100.0, -80.0)
    b.camera(-10.0, 128.0, -52.0, 30.0, 108.0, -100.0)
    b.camera(-62.0, 206.0, -26.0, 14.0, 164.0, -98.0)
    for name, x, z in (("the bread board", -19.0, 129.0), ("the coffee", -19.0, 97.0), ("the toaster", -43.0, 46.0),
                       ("the pen tray", -92.0, -17.0), ("SEE FOOD", -32.0, -21.0), ("the magnets", -12.0, -18.0),
                       ("the lost tomb", -68.0, -17.0), ("the rainbow", -30.0, -20.0),
                       ("the shopping list", 12.0, 0.0), ("the fridge door", 60.0, -20.0), ("the eggs", 0.0, -98.0),
                       ("the jelly", -30.0, -99.0), ("the cheese", 16.0, -98.0), ("the straw", 50.0, -102.0),
                       ("the peas", 22.0, -101.0), ("the salad spinner", -3.0, -101.0), ("the castle", 30.0, -99.0)):
        b.landmark(x, z, name)
    c.done(fall_y=FALL, twist="polarity", twist_every=[36.0, 50.0], twist_for=18.0, warn=3.0, round_seconds=240.0,
           accent="#ff8a3a", twist_rates={"beat": 1.25, "laser": 1.15},
           twist_text={"warn": "MAGNETS HUMMING", "warnSub": "Something is about to change its mind...",
                       "on": "POLARITY FLIP!", "onSub": "Red HOLDS now, and blue KICKS",
                       "off": "Back the right way round: blue holds, red kicks", "colour": "#ff5a8a",
                       "chip": "FLIPPED"})
