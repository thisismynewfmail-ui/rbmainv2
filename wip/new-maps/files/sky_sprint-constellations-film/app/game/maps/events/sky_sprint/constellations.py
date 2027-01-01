"""The Constellation Walk: at night the constellations come down as animals of
light, and there is a path between the stars -- for whoever can remember it.

The course is itself the arm of a galaxy: it starts far out, at the Observatory
on its island, and winds inwards and upwards round a **needle of light** that
stands out of the black hole at the middle of everything, to the Pole Star on
the needle's point.  Under it all, instead of a floor, a galaxy turns.

             x -200                      0                      +150
      z +150  ,--------------.
              | OBSERVATORY  |
      z +110  | gate > hall  |>::::[CP1]> ( the GREAT BEAR ) * * *.   z +110
              `--------------'  first     in at the mouth,  the    `[D1]
                                light     out along the back tail    |  swans
      z   +2   [terrace]>=arrow=>[ ::::::: ]  (needle, orbs)         |  fly
               /  MOON \\         the dark     POLE STAR 150          v  south
      z  -40  | bakery  |        path 118                          [CP3]
               \\       /                                            (o) the
      z  -80    [porch]  o o o   A3   A2   A1  [CP5]<-- SATURN's    (o) scales
                 moon phases    the asteroid garden     ring      <-[CP4]

    y 20 the gate -> 30 the balcony, the first dark path, the bear's mouth -> 50
    its back -> 62 the swans -> 68 the scales -> 75 the ring -> 93 the asteroids
    -> 112 the moon -> 118 the long dark path -> the orbs -> 150 the Pole Star

What stands in the way, in order: the Observatory's turning floor; **First
Light**, a field of dark star tiles whose true path lights once, star by star;
the Great Bear, who **yawns** (in you go) and whose **heart beats** (jump the
rings it sends along the floor); its tail, the handle of the Dipper; a **swan**
to ride; the **Scales**, a real balance -- the pan you stand on sinks and the
other comes up, so let it, and leap; **Saturn's ring**, riding the ice round and
up; the asteroids, where a jump floats; the **phases of the moon**, steps that
wax and wane; the moon itself, which is a bakery (fresh crescents nightly: mind
the cutter); the **Archer's arrow**, which you ride; the long dark path; and the
last constellation, which you draw yourself, leaping from star to star.

The twist: a **METEOR SHOWER** -- falling stars come down on the marked rings and
knock whoever is there flying, and every one leaves a drift of stardust that
makes whoever runs through it fast.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, holed_wall, letters, rect
from .common import DECK_T, JUMP, PAD, WALK, Course

HALF = (210.0, 170.0)
SKY = {"top": "#0e1762", "horizon": "#2c1a7a", "sun": [-0.42, 0.62, 0.38], "clouds": 0.0, "tint": "#dfe6ff"}
AMBIENT = "#f4f0ff"
GROUND = "#2c1a7a"
FOG = 2400.0

# ---------------------------------------------------------------- the colours
INK = "#0b0d30"
NIGHT = "#1c2270"
NIGHT_L = "#2c369c"
ROYAL = "#3a4ec8"
ROYAL_L = "#5a74f0"
VIOLET = "#6a4ad8"
VIOLET_D = "#43309c"
LILAC = "#a88cf4"
GOLD = "#ffd86a"            # light
BRASS = "#c8963a"           # metal
BRASS_D = "#8a6424"
MARBLE = "#fff4e0"
MARBLE_D = "#ecd8bc"
STONE = "#b4a4dc"
STONE_D = "#7a6cb0"
AQUA = "#4ccdf0"
CORAL = "#ff8f9e"
MINT = "#8cf0c0"
WHITE = "#fffdf2"
TEAL = "#38f0dc"
PINK = "#ff5ac8"
ROSE = "#ff8ab0"
COPPER = "#3aa894"          # the dome, gone green
COPPER_D = "#2a8272"
GRASS = "#2f8a72"           # grass by starlight
GRASS_L = "#46b48c"
GRASS_D = "#20685a"
ROCK = "#8274d4"
ROCK_D = "#5c4fae"
ROCK_L = "#b0a2f4"
WOOD = "#8a5a34"
WOOD_D = "#5e3a20"
AMBER = "#ffb84a"

THEME = {
    "deck": ROYAL, "trim": GOLD, "trim_m": "neon", "under": NIGHT_L, "post": "#3a46b8",
    "stone_a": "#2a3696", "stone_b": "#3c2f9e", "rail": BRASS, "arch": "#7a54f0",
    "finish": "#e8b83a", "glow": "#bfe8ff", "pad": GOLD, "boost": TEAL,
    "belt": "#c8a070", "roller": BRASS, "hub": BRASS, "start": MARBLE,
    "gate": "#8ad8ff", "look": "stars", "ring": GOLD, "grate": BRASS,
}

# ---------------------------------------------------------------- the places
C_ORRERY = (-133.0, 110.0)      # the middle of the Observatory's hall
UP = 30.0                       # its balcony, the first dark path, the bear's mouth
HEART = (4.0, 40.0, 110.0)
BACK = 50.0                     # the bear's back
SATURN = (52.0, 84.0, -78.0)
MOON = (-158.0, 112.0, -40.0)
MOON_R = 34.0
POLE = 150.0

Point = Tuple[float, float, float]


# ================================================================ helpers
def _block(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
           **kw: Any) -> Dict[str, Any]:
    """A block between two corners."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], colour, **kw)


def _skin(part: Dict[str, Any], decal: str) -> Dict[str, Any]:
    """A picture printed on every side of a part, not only on its front."""
    part["dec"] = decal
    part["dw"] = 1
    return part


def _glow(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str = GOLD,
          t: float = 0.36, sides: str = "tbp", skip: str = "") -> None:
    """Lines of light along the edges of a block: ``sides`` t the top's, b the
    bottom's, p the four upright ones; ``skip`` leaves out those along one of
    its sides (x- x+ z- z+, any of them in one string)."""
    n = t / 2.0
    low, high = "x-" in skip, "x+" in skip
    near, far = "z-" in skip, "z+" in skip

    def bar(ax0, ax1, ay0, ay1, az0, az1):
        _block(b, ax0, ax1, ay0, ay1, az0, az1, colour, material="neon", collide=False)
    for key, y in (("t", y1), ("b", y0)):
        if key not in sides:
            continue
        if not near:
            bar(x0 - n, x1 + n, y - n, y + n, z0 - n, z0 + n)
        if not far:
            bar(x0 - n, x1 + n, y - n, y + n, z1 - n, z1 + n)
        if not low:
            bar(x0 - n, x0 + n, y - n, y + n, z0 + n, z1 - n)
        if not high:
            bar(x1 - n, x1 + n, y - n, y + n, z0 + n, z1 - n)
    if "p" in sides:
        for x, off in ((x0, low), (x1, high)):
            for z, off2 in ((z0, near), (z1, far)):
                if off or off2:
                    continue
                bar(x - n, x + n, y0 + n, y1 - n, z - n, z + n)


def _shine(c: Course, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str, k: float = 0.6,
           solid: bool = True, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0, kind: str = "box") -> None:
    """A block that shines by itself, ``k`` of the way: the script draws it
    (cn_lit), and what is built here is only its solid, not to be seen."""
    b = c.b
    if solid:
        _block(b, x0, x1, y0, y1, z0, z1, colour, alpha=0.0)
    c.lit.append([round(v, 2) for v in ((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0, x1 - x0, y1 - y0, z1 - z0)] +
                 [colour, k, round(pitch, 3), round(yaw, 3), round(roll, 3), kind, 0])


def _shining(c: Course, since: int, k: float = 0.5) -> None:
    """Everything plain that was built since part number ``since`` shines by
    itself, ``k`` of the way: the script draws it, and only what of it is solid
    stays here, not to be seen."""
    b = c.b
    kept = []
    for part in b.parts[since:]:
        if part.get("m") or part.get("dec") or part.get("a", 1.0) < 1.0:
            kept.append(part)
            continue
        x, y, z = part["p"]
        c.lit.append([round(x - b.ox, 2), y, round(z - b.oz, 2)] + list(part["s"]) + [part["c"], k] +
                     list(part.get("r", (0.0, 0.0, 0.0))) + [part["t"], part.get("st", 0)])
        if part.get("col"):
            part["a"] = 0.0
            part.pop("st", None)
            kept.append(part)
    b.parts[since:] = kept


def _deck(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, colour: str, k: float = 0.5, **kw: Any) -> None:
    """A landing that shines."""
    since = len(c.b.parts)
    c.deck(x0, x1, z0, z1, y, colour=colour, **kw)
    _shining(c, since, k)


def _arch(c: Course, x: float, y: float, z: float, name: str, yaw: float, r: float = 5.6, finish: bool = False) -> None:
    """A checkpoint: the kit's arch, its name turned to whoever is coming, a
    line of light along its beam and a star over it."""
    b, span, since = c.b, r + 1.0, len(c.b.parts)
    c.gates.append(b.at(x, y, z))
    c.checkpoint(x, y, z, name, yaw=yaw + math.pi, r=r, finish=finish)
    for part in b.parts[since:]:
        if "dec" in part:
            part["m"] = "neon"                  # (its name is a light box)
    _shining(c, since, 0.4)
    across = abs(math.cos(yaw)) > 0.5
    for dy in (8.7, 10.1):
        b.box([x, y + dy, z], [span * 2.0, 0.24, 1.1] if across else [1.1, 0.24, span * 2.0], GOLD, material="neon",
              collide=False)
    b.add("star", [x, y + 14.0, z], [3.8, 3.8, 1.0], GOLD if not finish else WHITE, r=[0.0, yaw, 0.0], material="neon",
          collide=False)


def _places(b: ArenaArea, points: Sequence[Sequence[float]]) -> List[List[float]]:
    """A list of places for a rig, where they are on the big map (the area
    moves a rig's one point for it, and no list)."""
    return [b.at(*q) for q in points]


def _star(b: ArenaArea, x: float, y: float, z: float, size: float, colour: str = GOLD, turn: float = 0.0,
          kind: str = "star") -> None:
    """A star let into a floor whose top is at ``y``."""
    b.add(kind, [x, y + 0.05, z], [size, size, 0.12], colour, r=[-math.pi / 2.0, turn, 0.0], material="neon",
          collide=False)


def _inlay(b: ArenaArea, points: Sequence[Tuple[float, float]], y: float, w: float = 0.3, colour: str = GOLD) -> None:
    """A gold line let into a floor from point to point."""
    for (ax, az), (bx, bz) in zip(points, points[1:]):
        size = math.hypot(bx - ax, bz - az)
        b.box([(ax + bx) / 2.0, y + 0.02, (az + bz) / 2.0], [w, 0.09, size - 0.6], colour,
              r=[0.0, math.atan2(bx - ax, bz - az) + 1e-4, 0.0], material="neon", collide=False)


def _tilted(b: ArenaArea, x: float, y: float, z: float, size: Sequence[float], colour: str, yaw: float,
            pitch: float = 0.0, roll: float = 0.0, **kw: Any) -> Dict[str, Any]:
    """A turned block: drawn, never solid."""
    kw.setdefault("collide", False)
    return b.box([x, y, z], list(size), colour, r=[pitch, yaw + 2e-3, roll], **kw)


def _underside(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, depth: float, rng: random.Random,
               colours: Sequence[str] = (ROCK, ROCK_D, ROCK), layers: int = 4, taper: float = 0.2) -> None:
    """The rock an island hangs over the sky by, getting smaller as it goes
    down, crystals growing out of it."""
    w, d = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    top = y
    for k in range(layers):
        h = depth * (0.34 - 0.05 * k)
        f = 1.0 - taper * (k + 0.55)
        cx += rng.uniform(-1.0, 1.0)
        cz += rng.uniform(-1.0, 1.0)
        b.box([cx, top - h / 2.0, cz], [w * f, h, d * f], colours[k % len(colours)], collide=k == 0)
        for _ in range(2):
            a = rng.uniform(0.0, math.tau)
            px, pz = cx + math.cos(a) * w * f * 0.5, cz + math.sin(a) * d * f * 0.5
            px = max(cx - w * f / 2.0, min(cx + w * f / 2.0, px))
            pz = max(cz - d * f / 2.0, min(cz + d * f / 2.0, pz))
            s = rng.uniform(1.4, 3.0)
            b.add("gem", [px, top - h * rng.uniform(0.3, 0.8), pz], [s, s * 2.4, s], rng.choice((TEAL, PINK, LILAC)),
                  r=[rng.uniform(2.4, 3.6), rng.uniform(0.0, 6.0), 0.4], material="glass", alpha=0.96, collide=False)
        top -= h


def _lantern(b: ArenaArea, x: float, y: float, z: float, h: float = 6.0, colour: str = AMBER) -> None:
    """A lamp post with a star in its glass."""
    b.box([x, y + 0.4, z], [1.6, 0.8, 1.6], BRASS_D)
    b.box([x, y + h / 2.0 + 0.4, z], [0.5, h - 0.8, 0.5], BRASS)
    b.box([x, y + h + 0.15, z], [1.9, 0.3, 1.9], BRASS_D)
    b.box([x, y + h + 1.2, z], [1.4, 1.8, 1.4], colour, material="neon")
    b.box([x, y + h + 2.25, z], [2.1, 0.3, 2.1], BRASS_D)
    b.box([x, y + h + 2.65, z], [1.1, 0.5, 1.1], BRASS)


def _tree(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0, leaf: str = GRASS_L, fruit: str = GOLD) -> None:
    """A tree of the night garden: stepped like everything here, stars for fruit."""
    b.box([x, y + 2.6 * s, z], [1.3 * s, 5.2 * s, 1.3 * s], WOOD_D)
    for k, (w, h) in enumerate(((7.0, 2.4), (5.2, 2.2), (3.2, 2.0))):
        b.box([x, y + (5.2 + k * 2.1 + h / 2.0) * s, z], [w * s, h * s, w * s], leaf if k % 2 == 0 else GRASS,
              studs=True)
    for k in range(4):
        a = k * math.pi / 2.0
        b.add("star", [x + math.sin(a) * 3.62 * s, y + 6.4 * s, z + math.cos(a) * 3.62 * s], [1.1 * s, 1.1 * s, 0.4 * s],
              fruit, r=[0.0, a, 0.0], material="neon", collide=False)


def _star_deck(c: Course, x: float, y: float, z: float, size: float, colour: str = ROYAL_L, star: str = GOLD,
               turn: float = 0.0) -> None:
    """One star of a constellation, to stand on: a square step with a star let
    into it and a point of rock under it."""
    c.deck(x - size / 2.0, x + size / 2.0, z - size / 2.0, z + size / 2.0, y, colour=colour, under=False)
    _star(c.b, x, y, z, size * 0.82, star, turn)
    c.b.box([x, y - DECK_T - 0.7, z], [size * 0.66, 1.4, size * 0.66], NIGHT_L, collide=False)
    c.b.add("gem", [x, y - DECK_T - 3.4, z], [size * 0.44, size * 0.9, size * 0.44], LILAC, r=[math.pi, 0.4, 0.0],
            material="glass", alpha=0.96, collide=False)


# ========================================================== the Observatory
def _observatory(c: Course, rng: random.Random) -> None:
    """The island it all starts from: a night garden in terraces, the
    stargazers with their telescopes, and the Observatory over it -- a stone
    hall under a copper dome, its floor an orrery that turns, a stair up to
    the great telescope's slit and out through it into the sky."""
    _garden(c, rng)
    _hall(c, rng)
    _dome(c.b)
    _balcony(c)


def _garden(c: Course, rng: random.Random) -> None:
    b = c.b
    court = 19.2
    # the court round the start deck, the terraces up behind and down in front
    for area in carve(rect(-180.0, -108.0, 84.0, 136.0), [rect(-146.0, -110.0, 92.0, 128.0)]):
        _block(b, area[0], area[1], 9.0, court, area[2], area[3], GRASS, studs=True)
    _block(b, -198.0, -110.0, 9.0, 24.0, 136.0, 148.0, GRASS_L, studs=True)
    _block(b, -186.0, -128.0, 9.0, 29.0, 148.0, 158.0, GRASS, studs=True)
    _block(b, -204.0, -180.0, 9.0, 21.0, 84.0, 136.0, GRASS_L, studs=True)
    _block(b, -196.0, -118.0, 9.0, 15.0, 70.0, 84.0, GRASS_D, studs=True)
    # the edges of them, dressed
    for x0, x1, z, y in ((-198.0, -110.0, 136.0, 24.0), (-186.0, -128.0, 148.0, 29.0)):
        _block(b, x0, x1, y - 1.0, y + 0.25, z - 0.5, z + 0.5, STONE)
    _block(b, -180.5, -179.5, 20.0, 21.25, 84.0, 104.0, STONE)
    _block(b, -180.5, -179.5, 20.0, 21.25, 116.0, 136.0, STONE)
    # the steps from one to the next
    flight(b, "z", 130.0, 136.0, -176.0, -168.0, court, 24.0, STONE, fill=9.6)
    flight(b, "z", 142.0, 148.0, -160.0, -152.0, 24.0, 29.0, STONE, fill=9.6)
    flight(b, "x", -174.0, -180.0, 106.0, 114.0, court, 21.0, STONE, fill=9.6)
    flight(b, "z", 90.0, 84.0, -176.0, -168.0, court, 15.0, STONE, fill=9.6)
    # the way in: a carpet of marble from the gate to the door
    c.deck(-153.0, -146.0, 101.0, 119.0, 20.0, colour=MARBLE, trim=BRASS, under=False, skip=("x0", "x1"))
    _star(b, -149.6, 20.0, 110.0, 5.0, GOLD)
    _underside(b, -200.0, -112.0, 74.0, 152.0, 9.0, 44.0, rng, layers=5, taper=0.19)
    # the pond on the low terrace: a piece of the sky, lilies on it
    b.box([-150.0, 15.12, 77.0], [26.0, 0.24, 9.0], STONE, collide=False)
    _skin(b.box([-150.0, 15.2, 77.0], [24.0, 0.2, 7.0], INK, collide=False, material="glass"), "cn_skin")
    for k in range(6):
        x, z = -160.0 + k * 4.0, 77.0 + (1.6 if k % 2 else -1.5)
        b.cyl([x, 15.36, z], [2.0, 0.12, 2.0], GRASS_L, collide=False)
        b.add("star", [x, 15.5, z], [1.2, 1.2, 0.2], (PINK, WHITE, GOLD)[k % 3], r=[-math.pi / 2.0, k, 0.0],
              material="neon", collide=False)
    # the garden's trees, lamps and seats
    for x, y, z, s, leaf, fruit in ((-192.0, 24.0, 142.0, 1.2, GRASS_L, GOLD), (-140.0, 24.0, 143.0, 1.0, "#5a8ae0", WHITE),
                                    (-118.0, 24.0, 142.0, 1.25, GRASS_L, GOLD), (-180.0, 29.0, 153.0, 1.0, LILAC, PINK),
                                    (-134.0, 29.0, 153.0, 1.1, GRASS_L, WHITE), (-199.0, 21.0, 90.0, 1.3, LILAC, GOLD),
                                    (-199.0, 21.0, 130.0, 1.1, GRASS_L, PINK), (-190.0, 15.0, 77.0, 1.1, "#5a8ae0", GOLD),
                                    (-124.0, 15.0, 76.0, 1.0, LILAC, WHITE)):
        _tree(b, x, y, z, s, leaf, fruit)
    for x, y, z in ((-177.5, court, 101.0), (-177.5, court, 119.0), (-156.0, court, 88.0), (-156.0, court, 132.0),
                    (-164.0, 24.0, 138.5), (-126.0, 24.0, 138.5), (-164.0, 15.0, 81.5), (-134.0, 15.0, 81.5)):
        _lantern(b, x, y, z)
    for k in range(26):
        # night flowers, in drifts along the terraces
        x, z, y = rng.choice(((rng.uniform(-196.0, -112.0), rng.uniform(143.5, 147.0), 24.0),
                              (rng.uniform(-184.0, -130.0), rng.uniform(155.0, 157.5), 29.0),
                              (rng.uniform(-203.0, -194.0), rng.uniform(94.0, 126.0), 21.0),
                              (rng.uniform(-186.0, -166.0), rng.uniform(71.0, 74.0), 15.0)))
        b.box([x, y + 0.5, z], [0.24, 1.0, 0.24], GRASS_D, collide=False)
        b.box([x, y + 1.15, z], [0.9, 0.36, 0.9], rng.choice((PINK, LILAC, WHITE, TEAL)), collide=False)
    # an armillary sphere taller than a house, on its own dais
    b.cyl([-191.0, 21.5, 110.0], [15.0, 1.0, 15.0], MARBLE)
    b.cyl([-191.0, 22.4, 110.0], [10.0, 0.8, 10.0], MARBLE_D)
    b.box([-191.0, 24.2, 110.0], [2.2, 2.8, 2.2], BRASS_D)
    b.rig("cn_armillary", -191.0, 33.5, 110.0, r=7.6)
    # the stargazers
    b.rig("cn_gazers", -170.0, 24.0, 142.0,
          at_path=_places(b, [[-172.0, 24.0, 143.0], [-148.0, 24.0, 144.0], [-166.0, 29.0, 153.0], [-146.0, 29.0, 152.0],
                   [-186.0, 21.0, 96.0], [-140.0, 15.0, 81.0]]),
          yaws=[2.4, 2.0, 2.7, 1.8, 1.9, 0.9])
    b.box([-152.0, 25.0, 140.6], [7.0, 0.5, 2.0], WOOD)
    for x in (-154.6, -149.4):
        b.box([x, 24.4, 140.6], [0.6, 0.8, 1.6], WOOD_D)
    # what a sign says at the head of the garden steps
    b.box([-165.0, 25.6, 137.4], [0.4, 3.2, 0.4], WOOD_D)
    b.box([-161.0, 25.6, 137.4], [0.4, 3.2, 0.4], WOOD_D)
    b.box([-163.0, 27.9, 137.4], [6.4, 2.2, 0.4], INK, decal="t~PLEASE KEEP OFF THE STARS~%s~%s~2.90" % (INK, GOLD),
          r=[0.0, math.pi, 0.0])


def _hall(c: Course, rng: random.Random) -> None:
    b = c.b
    x0, x1, z0, z1 = -146.0, -110.0, 92.0, 128.0
    lo, hi = 20.0, 41.0
    ox, oz = C_ORRERY
    # the plinth and the floor round the orrery's turning deck
    _block(b, x0 - 1.0, x1 + 1.0, 9.4, 18.9, z0 - 1.0, z1 + 1.0, STONE_D)
    for area in carve(rect(x0, x1, z0, z1), [rect(ox - 9.6, ox + 9.6, oz - 9.6, oz + 9.6)]):
        _block(b, area[0], area[1], 18.8, lo, area[2], area[3], MARBLE_D, studs=False)
    # a border of dark stone and gold round the turning floor
    for sx in (-1.0, 1.0):
        b.box([ox + sx * 10.2, lo + 0.03, oz], [0.8, 0.08, 21.2], INK, collide=False)
        b.box([ox, lo + 0.03, oz + sx * 10.2], [19.6, 0.08, 0.8], INK, collide=False)
    c.turntable(ox, lo, oz, 8.0, w=0.55, look="stars", colour=MARBLE, skip=("x0", "x1", "z0", "z1"))
    b.cyl([ox, lo + 1.6, oz], [4.2, 3.2, 4.2], BRASS, material="metal")
    b.cyl([ox, lo + 3.5, oz], [3.0, 0.6, 3.0], BRASS_D, material="metal", collide=False)
    b.rig("cn_orrery", ox, lo, oz, r=11.0, h=14.0)
    # ------------------------------------------------------------ the walls
    doors = (104.0, 116.0)
    tall = [(z, z + 3.4, 32.4, 38.6) for z in (95.4, 121.2)]
    low = [(z, z + 3.4, 23.0, 27.6) for z in (95.4, 121.2)]
    _wall(b, "z", x0 + 1.0, 2.0, z0, z1, lo, hi, MARBLE, [(doors[0], doors[1], lo - 1.0, lo + 11.0)] + tall + low)
    _wall(b, "z", x1 - 1.0, 2.0, z0, z1, lo, hi, MARBLE, [(doors[0], doors[1], UP - 1.2, hi)] + tall)
    side = [(x, x + 3.4, 32.4, 38.6) for x in (-141.0, -134.6, -128.2, -121.8)] + \
           [(x, x + 3.4, 23.0, 27.6) for x in (-141.0, -128.2)]
    for z in (z0 + 1.0, z1 - 1.0):
        _wall(b, "x", z, 2.0, x0 + 2.0, x1 - 2.0, lo, hi, MARBLE, side)
    _windows(b, "z", x0 + 1.0, tall + low, -1.0)
    _windows(b, "z", x1 - 1.0, tall, 1.0)
    _windows(b, "x", z0 + 1.0, side, -1.0)
    _windows(b, "x", z1 - 1.0, side, 1.0)
    # pilasters at the corners and between the windows, a plinth course and a cornice
    for x in (x0, x1):
        for z in (z0, z1):
            sx, sz = (-1.0 if x == x0 else 1.0), (-1.0 if z == z0 else 1.0)
            _block(b, min(x, x + sx * 1.0) - (0.0 if sx > 0 else 0.0), max(x, x + sx * 1.0), lo, hi,
                   min(z - sz * 2.4, z + sz * 1.0), max(z - sz * 2.4, z + sz * 1.0), STONE)
    for x in (-136.1, -129.7, -123.3):
        for z, s in ((z0, -1.0), (z1, 1.0)):
            _block(b, x - 0.8, x + 0.8, lo, hi, min(z, z + s * 0.7), max(z, z + s * 0.7), MARBLE_D)
    for z in (z0, z1):
        s = -1.0 if z == z0 else 1.0
        _block(b, x0, x1, lo - 1.0, lo + 1.4, min(z, z + s * 0.45), max(z, z + s * 0.45), STONE_D)
        _block(b, x0 + 0.0, x1, 29.0, 29.8, min(z, z + s * 0.5), max(z, z + s * 0.5), BRASS)
    roof = rect(x0 - 1.4, x1 + 1.4, z0 - 1.4, z1 + 1.4)
    eye = rect(ox + 5.0 - 11.5, ox + 5.0 + 11.5, oz - 11.5, oz + 11.5)
    for area in carve(roof, [eye]):
        _block(b, area[0], area[1], hi, hi + 1.4, area[2], area[3], STONE)
    _glow(b, x0 - 1.4, x1 + 1.4, hi, hi + 1.4, z0 - 1.4, z1 + 1.4, GOLD, t=0.3, sides="b")
    # --------------------------------------------- the portico, and its name
    for z in (101.6, 118.4):
        b.cyl([-149.0, lo + 5.6, z], [2.4, 11.2, 2.4], MARBLE)
        b.box([-149.0, lo + 0.5, z], [3.2, 1.0, 3.2], STONE)
        b.box([-149.0, lo + 11.5, z], [3.2, 0.8, 3.2], STONE)
    _block(b, -151.0, x0, lo + 11.9, lo + 14.4, 99.2, 120.8, MARBLE_D)
    _block(b, -150.4, x0, lo + 14.4, lo + 16.0, 102.0, 118.0, MARBLE)
    _block(b, -149.8, x0, lo + 16.0, lo + 17.4, 105.0, 115.0, MARBLE_D)
    b.box([-151.1, lo + 13.15, 110.0], [0.3, 2.2, 20.4], INK, collide=False)
    letters(b, -151.3, lo + 13.15, 110.0, "OBSERVATORY", 1.9, INK, GOLD, facing="x-", depth=0.2, pitch=1.76)
    b.add("star", [-150.0, lo + 18.9, 110.0], [3.2, 3.2, 0.7], GOLD, r=[0.0, math.pi / 2.0, 0.0], material="neon",
          collide=False)
    # ------------------------------------- the stair, the landing, the galleries
    flight(b, "x", -125.0, -115.0, 104.0, 116.0, lo, UP, MARBLE, fill=lo, lights=GOLD)
    for z in (103.4, 116.6):
        for k in range(6):
            x = -124.2 + k * 1.8
            b.box([x, lo + 1.1 + k * 1.8 + 1.2, z], [0.5, 3.0 + 0.0, 0.5], BRASS)
        _tilted(b, -119.8, UP - 2.3, z, [0.5, 0.5, 12.6], BRASS, math.pi / 2.0, -math.atan2(9.0, 9.0))
    slab_t = 1.0
    for area in (rect(-115.0, -112.0, 94.0, 126.0), rect(-144.0, -115.0, 94.0, 98.0), rect(-144.0, -115.0, 122.0, 126.0)):
        _block(b, area[0], area[1], UP - slab_t, UP, area[2], area[3], WOOD, studs=False)
    # what carries them, and their rails
    for x in (-142.6, -134.0, -125.6, -117.0):
        for z in (97.4, 122.6):
            b.box([x, (lo + UP - slab_t) / 2.0, z], [0.9, UP - slab_t - lo, 0.9], WOOD_D)
    for z in (98.2, 121.8):
        for k in range(9):
            b.box([-143.4 + k * 3.45, UP + 1.3, z], [0.4, 2.6, 0.4], BRASS)
        b.box([-129.6, UP + 2.8, z], [28.4, 0.4, 0.5], BRASS)
        b.box([-129.6, UP - 0.5, z + (0.12 if z < 110 else -0.12)], [28.8, 1.1, 0.2], WOOD_D, collide=False)
    for z0_, z1_ in ((98.4, 103.6), (116.4, 121.6)):
        b.box([-115.2, UP + 1.3, (z0_ + z1_) / 2.0], [0.4, 2.6, z1_ - z0_], BRASS, material="glass", alpha=0.45)
        b.box([-115.2, UP + 2.8, (z0_ + z1_) / 2.0], [0.5, 0.4, z1_ - z0_], BRASS)
    _library(b, rng)
    # -------------------------------------------------------------- the line
    c.node(-157.0, 20.0, 110.0)
    c.node(-143.0, lo, 110.0)
    c.node(ox, lo, 103.8)
    c.node(-126.2, lo, 110.0)
    c.node(-113.5, UP, 110.0)
    c.node(-106.0, UP, 110.0)
    c.power(-141.0, UP, 124.0)


def _wall(b: ArenaArea, axis: str, at: float, t: float, lo: float, hi: float, y0: float, y1: float, colour: str,
          holes: Sequence[Sequence[float]]) -> None:
    """A wall along ``axis`` with openings ``(from, to, sill, head)``, some of
    them over others."""
    for a, e, ya, yb in carve(rect(lo, hi, y0, y1), [rect(h[0], h[1], max(y0, h[2]), min(y1, h[3])) for h in holes]):
        if axis == "z":
            _block(b, at - t / 2.0, at + t / 2.0, ya, yb, a, e, colour)
        else:
            _block(b, a, e, ya, yb, at - t / 2.0, at + t / 2.0, colour)


def _windows(b: ArenaArea, axis: str, at: float, holes: Sequence[Sequence[float]], out: float) -> None:
    """Lamplit glass in a wall's openings, a frame and a sill outside."""
    for a, e, y0, y1 in holes:
        mid, w, h = (a + e) / 2.0, e - a, y1 - y0

        def put(off, along, y, sx, sy, sz, colour, **kw):
            if axis == "z":
                b.box([at + off, y, mid + along], [sx, sy, sz], colour, **kw)
            else:
                b.box([mid + along, y, at + off], [sz, sy, sx], colour, **kw)
        put(0.0, 0.0, (y0 + y1) / 2.0, 0.5, h, w, AMBER, material="glass", alpha=0.72)
        put(0.0, 0.0, (y0 + y1) / 2.0, 0.7, h, 0.3, BRASS_D)
        put(0.0, 0.0, y0 + h * 0.62, 0.7, 0.3, w, BRASS_D, collide=False)
        put(out * 1.3, 0.0, y0 - 0.35, 1.2, 0.7, w + 1.4, STONE)
        put(out * 1.2, 0.0, y1 + 0.35, 0.9, 0.7, w + 1.4, STONE)
        put(out * 1.15, 0.0, y1 + 1.0, 0.7, 0.6, w * 0.5, STONE)


def _library(b: ArenaArea, rng: random.Random) -> None:
    """What the astronomers keep: books, charts, jars of light, a slate."""
    lo = 20.0
    # the bookcases along both galleries, between the windows
    for z, s in ((95.0, 1.0), (125.0, -1.0)):
        for x0, x1 in ((-137.4, -134.8), (-131.0, -128.4), (-124.6, -122.0)):
            b.box([(x0 + x1) / 2.0, UP + 4.0, z], [x1 - x0, 8.0, 1.8], WOOD_D)
            b.box([(x0 + x1) / 2.0, UP + 4.0, z + s * 0.94], [x1 - x0 - 0.4, 7.4, 0.1], WOOD, collide=False,
                  decal="cn_books", r=[0.0, 0.0 if s > 0 else math.pi, 0.0])
        # and under them, on the hall's floor, either side of a window
        for x0, x1 in ((-137.2, -129.0), (-124.4, -117.0)):
            b.box([(x0 + x1) / 2.0, lo + 4.0, z], [x1 - x0, 8.0, 1.8], WOOD_D)
            b.box([(x0 + x1) / 2.0, lo + 4.0, z + s * 0.94], [x1 - x0 - 0.5, 7.4, 0.1], WOOD, collide=False,
                  decal="cn_books" if s > 0 else "cn_jars", r=[0.0, 0.0 if s > 0 else math.pi, 0.0])
    # the slate with tonight's sums on it, and a star chart, in the corners
    b.box([-118.0, UP + 4.4, 125.6], [7.4, 5.4, 0.3], WOOD_D, collide=False)
    b.box([-118.0, UP + 4.4, 125.4], [6.8, 4.8, 0.2], INK, collide=False, decal="cn_slate", r=[0.0, math.pi, 0.0])
    b.box([-118.0, UP + 4.4, 94.4], [7.4, 5.4, 0.3], BRASS_D, collide=False)
    b.box([-118.0, UP + 4.4, 94.6], [6.8, 4.8, 0.2], NIGHT, collide=False, decal="cn_chart")
    # desks: one on the floor either side of the door, lamps on them
    for z in (100.4, 119.6):
        b.box([-140.8, lo + 1.5, z], [4.6, 0.4, 2.6], WOOD)
        for dx in (-1.9, 1.9):
            b.box([-140.8 + dx, lo + 0.65, z], [0.5, 1.3, 2.2], WOOD_D)
        b.box([-142.2, lo + 2.2, z], [0.3, 1.0, 0.3], BRASS, collide=False)
        b.box([-142.2, lo + 2.85, z], [0.9, 0.5, 0.9], AMBER, material="neon", collide=False)
        b.box([-140.4, lo + 1.75, z], [1.8, 0.1, 1.3], WHITE, collide=False)
    b.rig("cn_scholars", -140.0, lo, 110.0, at_path=_places(b, [[-138.0, lo, 119.6], [-131.0, UP, 96.8], [-141.6, UP, 123.0]]),
          yaws=[-1.57, 3.14, 0.4])


def _dome(b: ArenaArea) -> None:
    """The copper dome, its slit open to the east, and the great telescope
    looking out of it over everybody's heads."""
    cx, cz = C_ORRERY[0] + 5.0, C_ORRERY[1]
    y0, y1, r = 42.4, 46.0, 17.2
    n = 16

    def segment(k: int) -> Tuple[float, bool]:
        a = (k + 0.5) / n * math.tau
        off = abs((a + math.pi) % math.tau - math.pi)
        return a, off < 0.42
    for k in range(n):
        a, _ = segment(k)
        w = 2.0 * r * math.tan(math.pi / n) + 0.35
        x, z = cx + math.cos(a) * r, cz + math.sin(a) * r
        yaw = math.atan2(math.cos(a), math.sin(a))
        _tilted(b, x, (y0 + y1) / 2.0, z, [w, y1 - y0, 1.2], MARBLE_D, yaw)
        _tilted(b, x, y1 - 0.3, z, [w + 0.3, 0.7, 1.7], BRASS, yaw, material="metal")
    rings = 5
    for j in range(rings):
        e0, e1 = j * 0.29, (j + 1) * 0.29
        e = (e0 + e1) / 2.0
        for k in range(n):
            a, open_ = segment(k)
            if open_:
                continue
            w = 2.0 * r * math.cos(e0) * math.tan(math.pi / n) + 0.3
            h = r * 0.29 * 1.03
            x, z = cx + math.cos(a) * r * math.cos(e), cz + math.sin(a) * r * math.cos(e)
            y = y1 + r * math.sin(e)
            yaw = math.atan2(math.cos(a), math.sin(a))
            _tilted(b, x, y, z, [w, h, 0.7], COPPER if (j + k) % 2 else COPPER_D, yaw, -e)
            # the inside of it: the sky as it was painted, gold stars on blue
            f = (r - 0.9) / r
            x, z = cx + math.cos(a) * r * f * math.cos(e), cz + math.sin(a) * r * f * math.cos(e)
            part = _tilted(b, x, y1 + r * f * math.sin(e), z, [w * f, h * f, 0.3], NIGHT, yaw + math.pi, e)
            part["dec"] = "cn_painted"
    # the ribs over it, from the drum to the crown
    for k in range(n):
        a = k / n * math.tau
        off = abs((a + math.pi) % math.tau - math.pi)
        if off < 0.3:
            continue
        for j in range(rings):
            e = (j + 0.5) * 0.29
            rr = r + 0.55
            yaw = math.atan2(math.cos(a), math.sin(a))
            _tilted(b, cx + math.cos(a) * rr * math.cos(e), y1 + rr * math.sin(e), cz + math.sin(a) * rr * math.cos(e),
                    [0.6, r * 0.3, 0.5], GOLD if off < 0.5 else BRASS, yaw, -e, material="neon" if off < 0.5 else "metal")
    b.cyl([cx - 1.0, y1 + r + 0.2, cz], [5.6, 1.0, 5.6], BRASS, collide=False)
    b.cyl([cx - 1.0, y1 + r + 1.2, cz], [3.2, 1.2, 3.2], COPPER, collide=False)
    b.rig("cn_telescope", cx - 6.0, y1 + 1.0, cz, yaw=math.pi / 2.0, up=0.62)
    # the beams its cradle stands on
    b.box([cx - 5.0, y1 - 1.4, cz], [2.0, 1.6, 31.0], BRASS_D, material="metal")


def _balcony(c: Course) -> None:
    b = c.b
    c.deck(-110.0, -98.2, 99.0, 121.0, UP, colour=MARBLE, trim=GOLD, skip=("x0",))
    # what holds it out from the wall
    for z in (101.5, 110.0, 118.5):
        _block(b, -110.0, -101.0, UP - 5.2, UP - 2.4, z - 1.0, z + 1.0, STONE)
        _block(b, -110.0, -105.0, UP - 8.4, UP - 5.2, z - 1.0, z + 1.0, STONE_D)
    for z in (99.5, 120.5):
        for k in range(5):
            b.box([-109.0 + k * 2.5, UP + 1.2, z], [0.6, 2.4, 0.6], MARBLE)
        b.box([-104.0, UP + 2.7, z], [11.4, 0.6, 0.9], MARBLE_D)
    _star(b, -104.0, UP, 110.0, 7.0, GOLD, 0.0, "sparkle")
    b.box([-99.4, UP + 1.3, 118.4], [0.3, 2.6, 0.3], WOOD_D)
    b.box([-99.4, UP + 3.4, 118.4], [3.6, 1.8, 0.3], INK, r=[0.0, -math.pi / 2.0, 0.0],
          decal="t~MIND THE GAP. IT IS INFINITE.~%s~%s~2.00" % (INK, WHITE))


# ============================================================= First Light
def _first_light(c: Course) -> None:
    """The first field of dark stars: three across and five along.  Its true
    path lights once, star by star, and then you are on your own."""
    b = c.b
    c.memory(-97.4, 101.7, UP, along=5, across=3, size=5.0, gap=0.8, step=0.42, dark=3.6, seed=3, ways=6,
             look="cn_dark", colours=(THEME["stone_a"], THEME["stone_b"]), back=2.4)
    c.deck(-68.4, -54.0, 99.0, 121.0, UP, colour=ROYAL, skip=("x1",))
    _star(b, -61.0, UP, 110.0, 9.0, GOLD)
    _inlay(b, [(-67.0, 101.0), (-64.0, 105.6), (-61.0, 110.0), (-57.0, 114.0), (-55.4, 119.4)], UP)
    for x, z in ((-67.0, 101.0), (-55.4, 119.4)):
        _star(b, x, UP, z, 1.9, WHITE, 0.0, "sparkle")
    b.box([-61.0, UP - DECK_T - 2.2, 110.0], [9.0, 2.2, 13.0], NIGHT_L)
    b.add("gem", [-61.0, UP - DECK_T - 7.0, 110.0], [6.0, 9.0, 6.0], LILAC, r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96,
          collide=False)
    b.rig("cn_chimes", -83.0, UP, 110.0, w=30.0, d=22.0)
    b.rig("cn_lighter", -65.6, UP, 118.4, yaw=2.4)
    c.node(-65.4, UP, 110.0)
    _arch(c, -61.0, UP, 110.0, "First Light", math.pi / 2.0, 6.0)
    c.power(-57.0, UP, 101.6)


# ============================================================ the Great Bear
BEAR = "#4256dc"
BEAR_L = "#6a80ff"
BEAR_D = "#2a369e"
IVORY = "#fff2cc"


def _bear(c: Course, rng: random.Random) -> None:
    """The Great Bear, cut out of the night sky and edged with light, longer
    than a train and standing on four stars.  You go in at its mouth while it
    yawns, down the hall of its ribs past its heart -- a red star that beats,
    and sends a ring along the floor each time -- up a stair and out on top of
    it, and off along its tail, which is the handle of the Dipper."""
    b = c.b
    y, z0, z1 = UP, 97.0, 123.0

    def hide(x0, x1, y0, y1, za, zb, colour=BEAR, **kw):
        return _skin(_block(b, x0, x1, y0, y1, za, zb, colour, **kw), "cn_skin")
    # ------------------------------------------------------------- the head
    hide(-54.0, -36.0, 23.0, y, 102.0, 118.0, BEAR_D)
    _glow(b, -54.0, -36.0, 23.0, y - 0.05, 102.0, 118.0, sides="bp", skip="x+")
    _block(b, -53.4, -37.0, y, y + 0.12, 105.6, 114.4, ROSE, collide=False)
    _block(b, -52.0, -37.0, y + 0.1, y + 0.17, 109.7, 110.3, "#d8507a", collide=False)
    for k in range(4):
        for z in (103.0, 117.0):
            _shine(c, -52.9 + k * 4.2, -51.0 + k * 4.2, y, y + (3.6 if k == 0 else 2.2), z - 0.6, z + 0.6, IVORY, 0.72)
    for k in range(5):
        _shine(c, -53.8, -53.0, y, y + 0.7, 105.0 + k * 2.2, 106.2 + k * 2.2, IVORY, 0.72)
    hide(-36.0, -12.0, 23.0, y, 99.6, 120.4, BEAR_D)
    hide(-36.0, -12.0, y, 47.0, 99.6, 104.0)
    hide(-36.0, -12.0, y, 47.0, 116.0, 120.4)
    hide(-36.0, -12.0, 42.5, 47.0, 104.0, 116.0)
    hide(-34.6, -12.0, 47.0, 55.0, 101.0, 119.0, BEAR_L)
    _glow(b, -36.0, -12.0, 23.0, 47.0, 99.6, 120.4, sides="tbp", skip="x+")
    _glow(b, -34.6, -12.0, 47.0, 55.0, 101.0, 119.0, sides="tp", skip="x+")
    # cheeks, fuller than the rest of its face
    for za, zb in ((97.6, 99.6), (120.4, 122.4)):
        hide(-31.0, -15.0, 27.0, 42.0, za, zb)
    # the throat: a lit ring, and the way on
    for z in (104.35, 115.65):
        _block(b, -35.0, -34.2, y, 42.5, z - 0.35, z + 0.35, ROSE, material="neon")
    _block(b, -35.0, -34.2, 41.7, 42.5, 104.7, 115.3, ROSE, material="neon", collide=False)
    _block(b, -36.0, -12.0, y, y + 0.06, 105.6, 114.4, "#5a2a86", collide=False)
    # ------------------------------------------------------------- the body
    hide(-12.0, 60.0, 23.0, y, z0, z1, BEAR_D)
    ribs = [-12.0, -4.0, 4.0, 12.0, 20.0]
    for za, zb in ((z0, 102.0), (118.0, z1)):
        hide(-12.0, 24.0, y, 33.0, za, zb)
        hide(-12.0, 24.0, 41.0, BACK, za, zb)
        for k, x in enumerate(ribs):
            hide(x - (0.0 if k == 0 else 1.8), min(24.0, x + (1.8 if k < 4 else 4.0)), 33.0, 41.0, za, zb)
        for x in (-6.1, 1.9, 9.9, 17.9):
            # a window between the ribs: glass, and the night behind it
            mid = x - (0.0 if x > -6.0 else 0.0)
            _block(b, mid - 2.1, mid + 2.1, 33.0, 41.0, (za + zb) / 2.0 - 0.15, (za + zb) / 2.0 + 0.15, "#8ab0ff",
                   material="glass", alpha=0.22)
        hide(24.0, 60.0, y, BACK, za, zb)
    for za, zb in ((102.0, 104.0), (116.0, 118.0)):
        hide(24.0, 60.0, y, BACK, za, zb)
    hide(-12.0, 30.0, 44.0, BACK, 102.0, 118.0)
    hide(46.0, 60.0, y, BACK, 104.0, 116.0)
    hide(60.0, 63.6, 26.0, 46.0, 101.0, 119.0)
    _glow(b, -12.0, 60.0, 23.0, BACK, z0, z1, sides="tb", skip="x-")
    _glow(b, -12.0, 60.0, 23.0, BACK, z0, z1, sides="p", skip="x-")
    # its back has studs to run on
    for x0, x1, za, zb in ((-12.0, 60.0, z0, 104.0), (-12.0, 60.0, 116.0, z1), (-12.0, 30.0, 104.0, 116.0),
                           (46.0, 60.0, 104.0, 116.0)):
        _block(b, x0, x1, BACK, BACK + 0.3, za, zb, BEAR_L, studs=True)
    top = BACK + 0.3
    # the hump of its shoulders, up to its head, and the belly it is so proud of
    _skin(_block(b, -11.6, 15.0, top, top + 1.7, 100.0, 120.0, BEAR_L, studs=True), "cn_skin")
    _skin(_block(b, -11.6, 8.0, top + 1.7, top + 3.3, 103.0, 117.0, BEAR, studs=True), "cn_skin")
    _glow(b, -11.6, 15.0, top, top + 1.7, 100.0, 120.0, sides="t", skip="x-")
    _glow(b, -11.6, 8.0, top + 1.7, top + 3.3, 103.0, 117.0, sides="t", skip="x-")
    for za, zb in ((95.0, z0), (z1, 125.0)):
        hide(-8.0, 34.0, 21.6, 29.4, za, zb, BEAR)
    hide(-8.0, 40.0, 19.6, 23.0, 99.0, 121.0, BEAR)
    hide(-2.0, 32.0, 17.6, 19.6, 103.0, 117.0, BEAR_D)
    _glow(b, -8.0, 40.0, 19.6, 23.0, 99.0, 121.0, sides="b")
    # ------------------------------------------------- the hall of the ribs
    for i in range(9):
        for j in range(4):
            _block(b, -12.0 + i * 4.0, -8.0 + i * 4.0, y, y + 0.06, 102.0 + j * 4.0, 106.0 + j * 4.0,
                   "#6a2a9a" if (i + j) % 2 else "#4c2290", studs=True, collide=False)
    for x in ribs[1:]:
        for z, s in ((102.0, 1.0), (118.0, -1.0)):
            _shine(c, x - 0.7, x + 0.7, y, 40.0, min(z, z + s * 0.9), max(z, z + s * 0.9), IVORY, 0.55)
            _shine(c, x - 0.65, x + 0.65, 39.0, 44.2, z + s * 1.9 - 0.5, z + s * 1.9 + 0.5, IVORY, 0.55, solid=False,
                   pitch=s * 0.72)
        _shine(c, x - 0.7, x + 0.7, 43.2, 44.0, 104.4, 115.6, IVORY, 0.55, solid=False)
    _shine(c, -14.0, 22.0, 43.1, 44.0, 109.2, 110.8, IVORY, 0.55, solid=False)
    b.rig("cn_dreams", 4.0, 38.0, 110.0, w=30.0, d=13.0)
    pulse = c.machine("cn_pulse", p=b.at(HEART[0], y, HEART[2]), r0=3.4, r1=15.5, v=15.0, gap=0.42, period=2.6,
                      rect=_rect(b, -12.0, 24.0, 102.0, 118.0), look="cn_pulse")
    # ------------------------------------------- the stair up through it
    flight(b, "x", 24.0, 46.0, 104.0, 116.0, y, top, BEAR_L, fill=y, lights=GOLD)
    for z in (104.0, 116.0):
        s = 1.0 if z < 110.0 else -1.0
        for k in range(5):
            x = 32.0 + k * 3.4
            b.box([x, top + 1.1, z - s * 0.5], [0.5, 2.2, 0.5], GOLD, material="neon")
        _shine(c, 30.1, 46.7, top + 2.1, top + 2.5, z - s * 0.5 - 0.3, z - s * 0.5 + 0.3, IVORY, 0.55)
    _shine(c, 29.1, 29.7, top + 2.1, top + 2.5, 103.5, 116.5, IVORY, 0.55)
    for z in (104.0, 108.0, 112.0, 116.0):
        b.box([29.4, top + 1.1, z], [0.5, 2.2, 0.5], GOLD, material="neon")
    # ------------------------------------------------ the legs, on four stars
    legs = ((-15.0, 91.0, 100.0), (-6.0, 120.0, 129.0), (44.0, 91.0, 100.0), (36.0, 120.0, 129.0))
    for k, (x, za, zb) in enumerate(legs):
        near = za < 110.0
        hide(x, x + 13.0, 27.0, 46.0, za + (2.0 if near else 0.0), zb - (0.0 if near else 2.0), BEAR_L)
        hide(x + 1.0, x + 11.0, 8.0, 27.0, za + 0.6, zb - 0.6, BEAR)
        hide(x - 4.0, x + 11.6, 3.0, 8.0, za - 0.4, zb + 0.4, BEAR_L)
        _glow(b, x - 4.0, x + 11.6, 3.0, 8.0, za - 0.4, zb + 0.4)
        for j in range(3):
            _block(b, x - 5.4, x - 4.0, 3.2, 4.8, za + 1.0 + j * 2.9, za + 2.2 + j * 2.9, IVORY)
        b.add("star", [x + 3.0, 2.4, (za + zb) / 2.0], [25.0, 25.0, 1.0], GOLD if k % 2 else WHITE,
              r=[-math.pi / 2.0, 0.3 * k, 0.0], material="neon", collide=False)
    # ------------------------- the stars it is drawn by, along both its sides
    figure = [((-30.0, 51.0), (-20.0, 44.0)), ((-20.0, 44.0), (-8.0, 47.0)), ((-8.0, 47.0), (30.0, 47.4)),
              ((30.0, 47.4), (56.0, 46.4)), ((30.0, 47.4), (33.0, 30.6)), ((56.0, 46.4), (54.0, 29.0)),
              ((33.0, 30.6), (54.0, 29.0)), ((-8.0, 47.0), (-4.0, 31.5)), ((-4.0, 31.5), (33.0, 30.6))]
    for z, s in ((z0, -1.0), (z1, 1.0)):
        seen = set()
        for (ax, ay), (bx, by) in figure[2:]:
            size = math.hypot(bx - ax, by - ay)
            b.box([(ax + bx) / 2.0, (ay + by) / 2.0, z + s * 0.2], [size, 0.34, 0.3], GOLD,
                  r=[0.0, 0.0, math.atan2(by - ay, bx - ax) + 1e-3], material="neon", collide=False)
            for q in ((ax, ay), (bx, by)):
                if q not in seen:
                    seen.add(q)
                    b.add("star", [q[0], q[1], z + s * 0.45], [3.4, 3.4, 0.8], WHITE, r=[0.0, 0.0, 0.2], material="neon",
                          collide=False)
    # the Dipper's bowl, let into its back
    bowl = [(33.0, 100.0), (34.0, 121.0), (56.0, 119.0), (54.0, 101.0)]
    for q in bowl:
        _star(b, q[0], top, q[1], 2.6, GOLD)
    # ----------------------------------- somebody has pitched a tent on its head
    _block(b, -32.6, -14.0, 55.0, 55.3, 102.6, 117.4, BEAR_L, studs=True)
    _tilted(b, -19.4, 57.7, 105.9, [6.0, 0.3, 5.6], "#ff7a4a", 0.0, -0.95)
    _tilted(b, -19.4, 57.7, 108.7, [6.0, 0.3, 5.6], "#ffa04a", 0.0, 0.95)
    _tilted(b, -19.4, 59.9, 107.3, [6.4, 0.3, 0.3], WOOD, 0.0)
    b.rig("cn_camper", -25.0, 55.3, 111.0, yaw=-1.2)
    c.power(-27.0, 55.3, 114.6)
    # ------------------------------------------------------------ the yawn
    jaws = c.machine("cn_jaws", p=b.at(-45.0, y, 110.0), w=18.0, d=15.6, up=12.4, down=2.0, th=8.0, period=5.4,
                     look="cn_jaws", rect=_rect(b, -54.0, -36.0, 102.2, 117.8), y=y)
    # -------------------------------------------------------------- the line
    c.node(-55.6, y, 110.0, m=jaws)
    c.node(-32.0, y, 110.0)
    c.node(-14.0, y, 110.0, m=pulse)
    c.node(22.4, y, 110.0)
    c.node(47.6, top, 110.0)
    _arch(c, 53.0, top, 110.0, "the Great Bear", math.pi / 2.0, 5.0)
    c.node(58.2, top, 110.0, JUMP)
    # -------------------------------------------------- the tail: the handle
    for k, (x, ty, z) in enumerate(((68.0, 52.5, 109.0), (78.0, 55.0, 104.6), (87.5, 58.0, 97.6))):
        _star_deck(c, x, ty, z, 7.2, BEAR_L, GOLD, 0.3 * k)
        c.node(x, ty, z, JUMP)
    b.rig("cn_tail", 63.0, 45.0, 110.0, stars_path=_places(b, [[63.0, 46.0, 110.0], [68.0, 49.4, 109.0], [78.0, 51.8, 104.6],
                                                    [87.5, 54.8, 97.6], [97.0, 58.6, 88.0]]))
    b.rig("cn_bearlife", -20.0, 40.0, 110.0)


def _rect(b: ArenaArea, x0: float, x1: float, z0: float, z1: float) -> List[float]:
    """A rect of mine as the machines want it: the big map's."""
    lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
    return [lo[0], hi[0], lo[2], hi[2]]


# ================================================================ the swans
def _swans(c: Course) -> None:
    """Two landings and the swans that fly between them, round and round, one
    always coming in: step across onto a back and be flown up the sky."""
    b = c.b
    _deck(c, 94.0, 113.0, 72.0, 92.0, 62.0, AQUA, 0.4, trim=GOLD)
    b.box([103.5, 62.0 - DECK_T - 2.4, 82.0], [13.0, 2.6, 14.0], STONE)
    b.add("gem", [103.5, 50.6, 82.0], [9.0, 12.0, 9.0], TEAL, r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96, collide=False)
    _star(b, 104.0, 62.0, 82.0, 8.0, WHITE, 0.0, "sparkle")
    c.node(97.4, 62.0, 88.6)
    # a stop like any other: a shelter, a bench, a timetable, somebody waiting
    for x in (96.2, 102.4):
        b.box([x, 66.2, 73.0], [0.5, 8.4, 0.5], BRASS)
    b.box([99.3, 66.0, 72.7], [6.4, 6.4, 0.3], "#8ad8ff", material="glass", alpha=0.35)
    b.box([99.3, 70.7, 74.2], [8.2, 0.6, 4.4], COPPER)
    _glow(b, 95.2, 103.4, 70.4, 71.0, 72.0, 76.4, GOLD, t=0.22, sides="t")
    b.box([99.3, 63.4, 74.0], [5.0, 0.4, 1.6], WOOD)
    for x in (97.4, 101.2):
        b.box([x, 62.6, 74.0], [0.5, 1.2, 1.4], WOOD_D)
    b.box([105.0, 64.8, 73.2], [0.4, 5.6, 0.4], BRASS)
    b.box([105.0, 68.0, 73.2], [3.8, 2.6, 0.4], INK, decal="t~SWANS EVERY FEW SECONDS~%s~%s~1.46" % (INK, WHITE))
    b.rig("cn_waiting", 99.0, 62.0, 75.6, yaw=0.3)
    for x, z in ((95.2, 90.8), (111.8, 73.2)):
        _lantern(b, x, 62.0, z, 5.0)
    for k in range(7):
        # bulrushes, as there should be where there are swans
        x, z = 106.4 + (k % 4) * 1.5, 90.9 - (k % 2) * 0.9
        h = 4.4 + (k * 5 % 4) * 0.8
        b.box([x, 62.0 + h / 2.0, z], [0.26, h, 0.26], GRASS_L)
        b.box([x, 62.0 + h + 0.7, z], [0.7, 1.8, 0.7], (PINK, GOLD, WHITE)[k % 3], material="neon")
    swan = [(117.0, 62.0, 80.0), (117.0, 63.4, 60.0), (117.0, 66.4, 28.0), (117.0, 68.0, 4.0), (117.0, 69.0, -4.0),
            (122.0, 70.0, -11.0), (133.0, 71.0, -14.0), (144.0, 70.0, -8.0), (150.0, 67.0, 8.0), (151.0, 61.0, 46.0),
            (149.0, 57.0, 80.0), (142.0, 56.0, 98.0), (129.0, 58.0, 104.0), (117.0, 60.5, 98.0)]
    swans = c.mover(swan, speed=15.0, dwell=2.1, loop=True, stops=(0, 3), n=4, turn=True, thick=1.4, line=False,
                    beads=[(0.0, -5.4, 5.6), (0.0, 0.0, 7.0), (0.0, 5.0, 5.6)], look="cn_swan")
    c.extra["machines"][swans]["k"] = "cn_swan"      # (a mover nobody steps off in mid-air)
    c.node(110.6, 62.0, 80.0, m=swans)
    c.ride(swans, m=swans)
    # where they set you down
    y = 68.0
    _deck(c, 94.0, 113.0, -6.0, 14.0, y, CORAL, 0.45, trim=GOLD)
    b.box([103.5, y - DECK_T - 2.4, 4.0], [13.0, 2.6, 14.0], STONE)
    b.add("gem", [103.5, 56.6, 4.0], [9.0, 12.0, 9.0], PINK, r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96, collide=False)
    _star(b, 103.5, y, 4.0, 8.0, GOLD, 0.0, "sparkle")
    for x, z in ((95.2, 12.8), (111.8, 12.8)):
        _lantern(b, x, y, z, 5.0)
    c.node(110.4, y, 4.0)
    c.node(103.5, y, 4.0)
    _arch(c, 103.5, y, -1.0, "the swans", math.pi, 5.6)
    c.power(96.4, y, 1.0)


# =============================================================== the Scales
def _scales(c: Course) -> None:
    """The Scales, held out over nothing by the Maiden: two gold pans on one
    beam.  Whichever you stand on goes down and the other comes up."""
    b = c.b
    y = 68.0
    pans = c.machine("cn_scales", p=b.at(103.5, 101.0, -25.0), arm=9.0, y=y - 1.6, swing=3.7, rate=0.72, r=5.0,
                     look="cn_scales")
    b.rig("cn_maiden", 141.0, 14.0, -36.0, yaw=-math.pi / 2.0 - 0.28, hand_p=[103.5, 104.0, -25.0])
    c.node(103.5, y, -4.2, JUMP)
    c.ride(pans, 0, JUMP, at=(0.0, -1.0), m=pans)
    c.ride(pans, 1, JUMP, at=(0.0, 1.0), m=pans)
    y = 75.0
    _deck(c, 89.0, 113.0, -70.0, -44.0, y, MINT, 0.4, trim=GOLD)
    b.box([101.0, y - DECK_T - 2.4, -57.0], [17.0, 2.6, 19.0], STONE)
    b.add("gem", [101.0, 62.6, -57.0], [10.0, 14.0, 10.0], GOLD, r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96, collide=False)
    _star(b, 101.0, y, -57.0, 9.0, GOLD, 0.0, "sparkle")
    # a little temple to it: four columns and a gold lintel over the checkpoint
    for x, z in ((91.0, -46.0), (111.0, -46.0), (111.0, -68.0)):
        b.box([x, y + 0.5, z], [3.0, 1.0, 3.0], STONE)
        b.cyl([x, y + 5.6, z], [2.0, 9.2, 2.0], MARBLE)
        b.box([x, y + 10.6, z], [3.0, 0.8, 3.0], STONE)
        b.box([x, y + 12.0, z], [1.6, 2.0, 1.6], GOLD, material="neon")
    c.node(103.5, y, -47.4)
    _arch(c, 102.0, y, -53.4, "the Scales", math.pi, 5.6)
    c.power(108.6, y, -62.0)


# =================================================================== Saturn
def _saturn(c: Course) -> None:
    """Saturn, close enough to touch, and its ring: great cakes of ice going
    round on a slant.  Get on where it is lowest, off where it is highest."""
    b = c.b
    cx, cy, cz = SATURN
    b.rig("cn_saturn", cx, cy, cz, r=18.0, ring=34.0, tilt=9.0, low=0.4115)
    low = 0.4115                                      # the way to the lowest point, from the middle
    points = []
    for k in range(24):
        a = low + k / 24.0 * math.tau
        points.append((cx + math.cos(a) * 34.0, cy - 9.0 * math.cos(a - low), cz + math.sin(a) * 34.0))
    ring = c.mover(points, size=(8.6, 8.6), speed=12.5, loop=True, n=11, thick=1.8, line=False, look="cn_ice")
    c.node(91.2, 75.0, -64.4, JUMP)
    c.ride(ring, how=JUMP)
    y = 93.0
    _deck(c, -5.0, 14.8, -101.0, -83.0, y, ROYAL_L, 0.3, trim=GOLD)
    b.box([5.0, y - DECK_T - 2.4, -92.0], [14.0, 2.6, 12.0], NIGHT_L)
    b.add("gem", [5.0, 80.6, -92.0], [9.0, 14.0, 9.0], AMBER, r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96, collide=False)
    _star(b, 5.0, y, -92.0, 8.0, AMBER)
    _inlay(b, [(13.0, -84.6), (9.0, -88.0), (5.0, -92.0), (0.4, -97.0), (-3.6, -99.4)], y, colour=AMBER)
    c.node(9.0, y, -92.0)
    _arch(c, 4.4, y, -92.0, "Saturn's ring", -math.pi / 2.0, 5.6)
    c.power(11.6, y, -98.8)


# ================================================================ asteroids
def _asteroid(c: Course, x: float, y: float, z: float, w: float, d: float, rng: random.Random,
              colour: str, side: str) -> None:
    """A rock to land on: a studded top in a raised rim, lumps round it in
    steps, a crater or two, crystals growing out of the underside."""
    b, since = c.b, len(c.b.parts)
    b.box([x, y - 1.0, z], [w, 2.0, d], colour, studs=True)
    b.box([x, y - 2.6, z], [w + 1.6, 1.2, d + 1.6], side)
    _shining(c, since, 0.35)
    b.box([x + 0.5, y - 4.8, z - 0.4], [w + 3.4, 3.2, d + 2.8], ROCK_L)
    b.box([x - 0.7, y - 8.0, z + 0.5], [w - 0.6, 3.2, d - 0.4], ROCK)
    b.box([x + 0.4, y - 10.9, z], [w * 0.62, 2.6, d * 0.56], ROCK_D)
    b.add("gem", [x + 0.4, y - 15.4, z], [w * 0.36, 7.0, d * 0.34], rng.choice((TEAL, PINK, AMBER)), r=[math.pi, 0.4, 0.0],
          material="glass", alpha=0.96, collide=False)
    for k in range(7):
        a = k * 0.9 + rng.uniform(0.0, 0.4)
        r = rng.uniform(2.4, 4.6)
        b.box([x + math.cos(a) * (w / 2.0 + 1.4), y - 4.4 - rng.uniform(0.0, 3.0), z + math.sin(a) * (d / 2.0 + 1.2)],
              [r, r * 0.9, r], rng.choice((ROCK, ROCK_L, side)))
    for k in range(4):
        # craters in the side of it, each a dark ring round a darker floor
        s, off = (1.0 if k % 2 else -1.0), rng.uniform(-w * 0.3, w * 0.3)
        b.box([x + 0.5 + off, y - 4.8, z - 0.4 + s * (d / 2.0 + 1.44)], [2.6, 1.9, 0.12], ROCK_D, collide=False)
        b.box([x + 0.5 + off, y - 4.8, z - 0.4 + s * (d / 2.0 + 1.5)], [1.7, 1.1, 0.16], VIOLET_D, collide=False)


def _garden_rocks(c: Course, rng: random.Random) -> None:
    """The asteroids, where a jump is a flight: a garden, a car park for
    comets and a beach, each on a rock of its own."""
    b = c.b
    c.lowg(-120.0, 1.0, -122.0, -66.0, 86.0, 170.0, g=0.5)
    c.node(-3.0, 93.0, -92.0, JUMP)
    # ------------------------------------------------- the garden, under glass
    x, y, z = -31.0, 97.0, -98.0
    _asteroid(c, x, y, z, 14.0, 13.0, rng, "#5ad08a", GRASS)
    _tree(b, x - 5.4, y, z + 4.4, 0.62, "#ff9ac8", WHITE)
    b.box([x + 5.6, y + 1.1, z - 1.6], [0.3, 2.2, 0.3], WHITE)
    b.box([x + 5.6, y + 2.2, z - 1.6], [2.4, 1.1, 0.2], WHITE, decal="t~MIND THE BULBS~#fffdf2~#20685a~2.18")
    for k in range(5):
        b.box([x - 6.2 + k * 3.1, y + 0.6, z + 6.1], [0.34, 1.2, 0.34], WHITE)
    b.box([x, y + 0.9, z + 6.1], [13.0, 0.3, 0.2], WHITE)
    for k in range(3):
        b.box([x - 4.6 + k * 4.6, y + 0.35, z - 5.0], [3.6, 0.7, 2.0], WOOD_D)
        b.box([x - 4.6 + k * 4.6, y + 0.8, z - 5.0], [3.2, 0.3, 1.6], "#4a2e1c", collide=False)
        for j in range(3):
            fx = x - 5.6 + k * 4.6 + j * 1.0
            b.box([fx, y + 1.6, z - 5.0], [0.2, 1.4, 0.2], GRASS_L, collide=False)
            b.box([fx, y + 2.4, z - 5.0], [0.8, 0.5, 0.8], (PINK, GOLD, TEAL)[(k + j) % 3], collide=False)
    b.rig("cn_gnome", x + 4.8, y, z + 4.6, yaw=-2.2)
    c.node(x, y, z, JUMP)
    # --------------------------------------------- the car park: comets only
    x, y, z = -66.0, 101.5, -86.0
    _asteroid(c, x, y, z, 14.0, 13.0, rng, "#7a8cf0", ROYAL)
    for k in range(3):
        b.box([x - 5.0 + k * 5.0, y + 0.03, z + 3.6], [0.3, 0.08, 5.4], WHITE, collide=False)
    for k in range(2):
        b.box([x - 2.5 + k * 5.0, y + 0.35, z + 6.0], [3.4, 0.7, 0.8], "#ffd21a")
    b.box([x + 5.4, y + 2.0, z + 5.4], [0.3, 4.0, 0.3], "#8a8e9a")
    b.box([x + 5.4, y + 4.6, z + 5.4], [1.1, 1.6, 0.9], "#c8303a")
    b.box([x + 5.4, y + 5.6, z + 5.4], [1.3, 0.4, 1.1], "#8a8e9a")
    b.box([x - 5.8, y + 2.4, z - 5.4], [0.3, 4.8, 0.3], "#8a8e9a")
    b.box([x - 5.8, y + 6.4, z - 5.4], [0.3, 3.4, 5.4], "#1a4ac8")
    b.box([x - 5.6, y + 6.4, z - 5.4], [5.2, 3.2, 0.1], "#1a4ac8", r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal="t~COMETS ONLY. NO RETURN WITHIN 76 YEARS~#1a4ac8~#ffffff~1.62")
    b.rig("cn_parked", x + 0.6, y, z + 11.2, yaw=0.0)
    c.node(x, y, z, JUMP)
    # ------------------------------------------------------------- the beach
    x, y, z = -101.0, 105.5, -97.0
    _asteroid(c, x, y, z, 15.0, 14.0, rng, "#ffe08a", "#f0b85a")
    for k in range(6):
        b.box([x - 6.6 + k * 2.6, y + 0.3, z - 6.4 + (k % 2) * 0.5], [1.5, 0.6, 1.1], (ROCK_L, "#ffc88a")[k % 2])
    b.rig("cn_beach", x + 3.6, y, z + 4.4, yaw=0.5)
    b.box([x - 6.0, y + 2.2, z + 5.8], [0.3, 4.4, 0.3], WOOD_D)
    b.box([x - 6.0, y + 5.4, z + 5.8], [0.3, 2.6, 4.8], WHITE)
    b.box([x - 5.8, y + 5.4, z + 5.8], [4.6, 2.4, 0.1], WHITE, r=[0.0, math.pi / 2.0, 0.0], collide=False,
          decal="t~NO LIFEGUARD ON DUTY~#fffdf2~#c8302a~1.92")
    c.node(x - 3.6, y, z + 0.6, JUMP)
    c.power(x + 5.4, y, z - 4.8)


# ======================================================== the moon, a bakery
CREAM = "#fff0c8"
CREAM_D = "#ead2a0"
MOONROCK = "#fff0c0"
MOONROCK_D = "#ffdc98"
BRICK = "#c85a3a"
BRICK_D = "#9a3e28"
FLOUR = "#fffaf0"
DOUGH = "#f4d8a0"
CRUST = "#e09a4a"


def _phases(c: Course) -> None:
    """The way up to the moon: three moons to step on that wax and wane.  Only
    the lit part of one is there."""
    b = c.b
    steps = [(-115.0, 107.0, -95.4), (-126.4, 108.7, -90.6), (-137.6, 110.4, -85.6)]
    moons = c.machine("cn_phase", moons=[b.at(*q) for q in steps], r=4.6, period=6.4, lag=1.0, look="cn_phase", h=1.4)
    for k in range(3):
        c.ride(moons, k, JUMP)


def _moon(c: Course, rng: random.Random) -> None:
    """The moon itself, near enough to walk into: a porch in a crater on this
    side, a tunnel, the Moon Bakery that fills the middle of it -- ovens,
    dough, and the machine that cuts tonight's crescents out of it -- and a
    terrace on the far side."""
    b = c.b
    mx, my, mz = MOON
    y = my
    # (the ball itself is drawn, not built: nobody can get at the outside of it)
    b.rig("cn_moon", mx, my, mz, r=MOON_R)
    b.rig("cn_moonlife", mx, my, mz, r=MOON_R)
    # ------------------------------------------------------------- the porch
    _deck(c, -167.0, -147.0, -87.0, -73.0, y, MOONROCK, 0.45, trim=GOLD, skip=("z1",))
    _block(b, -163.0, -151.0, y - 6.0, y - DECK_T, -84.0, -73.0, MOONROCK_D)
    for x in (-165.6, -148.4):
        _lantern(b, x, y, -85.4, 5.4)
    for x in (-165.0, -162.6):
        # a table outside, for whoever is early
        b.box([x - 0.6, y + 0.9, -80.0 if x < -164.0 else -82.6], [1.7, 1.8, 1.7], WOOD)
    b.cyl([-163.4, y + 1.3, -80.4], [0.6, 2.6, 0.6], BRASS)
    b.cyl([-163.4, y + 2.75, -80.4], [3.4, 0.3, 3.4], WHITE)
    c.node(-151.0, y, -80.6)
    c.node(-158.0, y, -76.0)
    # ------------------------------------------------------------ the tunnel
    for x0, x1 in ((-166.0, -163.2), (-152.8, -150.0)):
        _block(b, x0, x1, y, y + 11.0, -73.4, -63.5, MOONROCK_D)
    _block(b, -166.0, -150.0, y + 11.0, y + 13.6, -73.4, -63.5, MOONROCK_D)
    _block(b, -163.2, -152.8, y - 3.0, y, -73.0, -62.0, CREAM_D, studs=True)
    # the front of the shop: its name, a striped blind, a window either side with
    # what is fresh in it, and a crescent hung out over the door
    _block(b, -169.0, -147.0, y + 11.0, y + 15.4, -74.2, -73.4, BRICK)
    _glow(b, -169.0, -147.0, y + 11.0, y + 15.4, -74.2, -73.4, GOLD, t=0.3, skip="z+")
    letters(b, -158.0, y + 13.3, -74.2, "MOON BAKERY", 2.1, INK, GOLD, facing="z-", depth=0.2, pitch=1.86)
    for k in range(9):
        x = -166.0 + k * 2.0
        b.box([x, y + 10.1, -75.6], [2.0, 0.3, 3.4], "#ff5a6a" if k % 2 == 0 else WHITE, r=[-0.36, 0.002, 0.0], collide=False)
        b.box([x, y + 9.1, -77.2], [1.9, 0.9, 0.2], "#ff5a6a" if k % 2 == 0 else WHITE, r=[0.0, 0.002, 0.0], collide=False)
    for x0, x1 in ((-169.0, -163.8), (-152.2, -147.0)):
        _block(b, x0, x1, y, y + 11.0, -73.4, -72.4, BRICK)
        _block(b, x0 + 0.6, x1 - 0.6, y + 2.6, y + 7.6, -73.56, -73.4, AMBER, material="neon", collide=False)
        _block(b, x0 + 0.3, x1 - 0.3, y + 1.6, y + 2.6, -74.6, -73.4, WOOD)
        _block(b, x0 + 0.3, x1 - 0.3, y + 7.6, y + 8.3, -73.9, -73.4, WOOD)
        for k in range(3):
            cx = x0 + 1.3 + k * 1.3
            _shine(c, cx - 0.5, cx + 0.5, y + 2.6, y + 4.1, -74.3, -73.7, ("#d8863a", "#fff0c8", "#d8863a")[k], 0.5, solid=False,
                   roll=0.3, kind="crescent")
    b.rig("cn_shopsign", -147.4, y + 10.6, -75.0)
    for k in range(3):
        z = -71.4 + k * 3.6
        for x, s in ((-163.2, 1.0), (-152.8, -1.0)):
            b.box([x + s * 0.2, y + 8.0, z], [0.4, 1.4, 0.9], AMBER, material="neon", collide=False)
    _bakery(c, rng)
    # ------------------------------------------------------- the far terrace
    for x0, x1 in ((-166.0, -163.2), (-152.8, -150.0)):
        _block(b, x0, x1, y, y + 11.0, -12.5, -6.6, MOONROCK_D)
    _block(b, -166.0, -150.0, y + 11.0, y + 13.6, -12.5, -6.6, MOONROCK_D)
    _block(b, -163.2, -152.8, y - 3.0, y, -14.0, -6.6, CREAM_D, studs=True)
    _deck(c, -168.0, -147.0, -6.6, 12.0, y, MOONROCK, 0.45, trim=GOLD, skip=("z0",))
    _block(b, -164.0, -151.0, y - 6.0, y - DECK_T, -6.6, 8.0, MOONROCK_D)
    b.box([-158.0, y + 12.6, -6.3], [11.0, 2.2, 0.5], INK, collide=False,
          decal="t~THANK YOU. COME AGAIN TOMORROW NIGHT~%s~%s~5.00" % (INK, GOLD))
    _star(b, -157.6, y, 3.0, 8.0, GOLD)
    for x, z in ((-166.6, 10.6), (-166.6, -5.0)):
        _lantern(b, x, y, z, 5.4)
    for k in range(4):
        # the morning's flour, delivered
        b.box([-166.0 + (k % 2) * 2.3, y + 0.9 + (k // 2) * 1.8, 4.6 + (k // 2) * 0.3], [2.1, 1.8, 2.6], FLOUR if k % 2 else CREAM_D)
    c.node(-158.0, y, 2.0)
    _arch(c, -153.4, y, 2.0, "the Moon Bakery", math.pi / 2.0, 5.6)
    c.power(-164.0, y, 7.4)


def _bakery(c: Course, rng: random.Random) -> None:
    b = c.b
    y, x0, x1, z0, z1 = MOON[1], -172.0, -144.0, -62.0, -14.0
    hi = y + 13.0
    # ------------------------------------------ the shell: walls, floor, ceiling
    lane = rect(-162.0, -154.0, -52.0, -28.0)
    for area in carve(rect(x0, x1, z0, z1), [lane]):
        _block(b, area[0], area[1], y - 3.0, y, area[2], area[3], CREAM)
    for i in range(7):
        for j in range(12):
            if (i + j) % 2:
                continue
            tx, tz = x0 + 2.0 + i * 4.0, z0 + 2.0 + j * 4.0
            for area in carve(rect(tx - 2.0, tx + 2.0, tz - 2.0, tz + 2.0), [lane]):
                _block(b, area[0], area[1], y, y + 0.05, area[2], area[3], "#7a9ad0", collide=False)
    holed_wall(b, "x", z0 - 0.75, 1.5, x0 - 1.5, x1 + 1.5, y - 3.0, hi, CREAM, [(-163.2, -152.8, y - 4.0, y + 11.0)])
    holed_wall(b, "x", z1 + 0.75, 1.5, x0 - 1.5, x1 + 1.5, y - 3.0, hi, CREAM, [(-163.2, -152.8, y - 4.0, y + 11.0)])
    _block(b, x0 - 1.5, x0, y - 3.0, hi, z0, z1, CREAM)
    _block(b, x1, x1 + 1.5, y - 3.0, hi, z0, z1, CREAM)
    _block(b, x0 - 1.5, x1 + 1.5, hi, hi + 1.0, z0 - 1.5, z1 + 1.5, CREAM_D)
    for z in (-56.0, -46.0, -36.0, -26.0, -18.0):
        _block(b, x0, x1, hi - 1.0, hi, z - 0.6, z + 0.6, WOOD)
    # a dado of brick, and a shelf-rail over it
    for x, s in ((x0, 1.0), (x1, -1.0)):
        _block(b, min(x, x + s * 0.4), max(x, x + s * 0.4), y, y + 4.0, z0, z1, BRICK)
        _block(b, min(x, x + s * 0.7), max(x, x + s * 0.7), y + 4.0, y + 4.5, z0, z1, WOOD)
    # --------------------------------- the belt, and the counters either side
    c.belt(-162.0, -154.0, -52.0, -28.0, y, 0.0, -6.0, skip=("x0", "x1", "z0", "z1"))
    for x in (-163.1, -152.9):
        _block(b, x - 1.1, x + 1.1, y, y + 3.0, -52.0, -28.0, WOOD)
        _block(b, x - 1.3, x + 1.3, y + 3.0, y + 3.4, -52.2, -27.8, MARBLE)
    spots = [(-158.0, -47.0), (-158.0, -40.0), (-158.0, -33.0)]
    cutter = c.stamps(spots, y, size=(7.4, 4.6), up=8.6, tall=2.4, every=1.45, n=1, order=[0, 2, 1], look="cn_cutter")
    for k in range(5):
        # what is standing on the counters: trays of tonight's, a jar, a pin
        for x in (-163.1, -152.9):
            z = -49.6 + k * 4.8
            b.box([x, y + 3.55, z], [1.9, 0.3, 3.2], "#9aa0ac")
            for j in range(3):
                b.add("crescent", [x, y + 3.95, z - 1.0 + j], [0.8, 1.3, 0.5], CRUST if (k + j) % 3 else CREAM,
                      r=[-math.pi / 2.0, 0.4, 0.0], collide=False)
    # ------------------------------------------------- the ovens, down one side
    for k, z in enumerate((-54.0, -40.0, -26.0)):
        _block(b, -149.0, x1, y, y + 8.0, z - 4.4, z + 4.4, BRICK)
        _block(b, -149.6, x1, y + 8.0, y + 9.0, z - 4.8, z + 4.8, BRICK_D)
        _block(b, -147.6, x1 - 0.6, y + 9.0, hi - 1.0, z - 1.6, z + 1.6, BRICK_D)
        _block(b, -149.3, -149.0, y + 1.4, y + 5.6, z - 2.6, z + 2.6, INK, collide=False)
        _block(b, -149.7, -149.0, y + 5.6, y + 6.4, z - 3.2, z + 3.2, STONE)
        _block(b, -150.4, -149.0, y + 0.8, y + 1.4, z - 3.2, z + 3.2, STONE)
        b.rig("cn_oven", -149.4, y + 1.4, z, yaw=-math.pi / 2.0, w=5.2, h=4.2, seed=k)
    # -------------------------------------- the tables, the sacks, the shelves
    for z in (-54.0, -40.0, -26.0):
        b.box([-168.4, y + 2.9, z], [4.6, 0.6, 9.0], WOOD)
        for dz in (-3.8, 3.8):
            b.box([-168.4, y + 1.3, z + dz], [3.8, 2.6, 0.7], WOOD_D)
        b.box([-168.4, y + 3.3, z], [3.4, 0.2, 6.6], FLOUR, collide=False)
    for k, z in enumerate((-60.0, -47.0, -33.0, -19.0)):
        for j in range(3):
            b.box([-170.2 + (j % 2) * 2.4, y + 1.1 + (2.1 if j == 2 else 0.0), z + (0.4 if j == 1 else 0.0)], [2.2, 2.2, 1.7],
                  FLOUR if j != 1 else CREAM_D)
        b.box([-168.6 + 0.2, y + 0.06, z], [5.0, 0.1, 3.6], FLOUR, collide=False)
    for z in (-54.0, -40.0, -26.0):
        b.box([x0 + 0.9, y + 8.2, z], [1.8, 0.4, 9.0], WOOD)
        for k in range(5):
            b.box([x0 + 1.0, y + 9.1, z - 3.4 + k * 1.7], [1.1, 1.4, 1.1], (CRUST, CREAM, "#c8c0d8", "#8a86b0", GOLD)[k])
    # ------------------------------------------- what is on tonight, and the rest
    b.box([-168.0, y + 8.0, z1 - 0.2], [6.8, 6.6, 0.3], WOOD_D, collide=False)
    b.box([-168.0, y + 8.0, z1 - 0.42], [6.2, 6.0, 0.2], INK, r=[0.0, math.pi, 0.0], collide=False, decal="cn_menu")
    b.box([-148.0, y + 8.6, z1 - 0.2], [6.8, 5.4, 0.3], WOOD_D, collide=False)
    b.box([-148.0, y + 8.6, z1 - 0.42], [6.2, 4.8, 0.2], CREAM, r=[0.0, math.pi, 0.0], collide=False,
          decal="t~IT IS NOT CHEESE. PLEASE STOP ASKING~#fff0c8~#7a2a1a~1.30")
    b.box([-168.0, y + 8.6, z0 + 0.2], [6.8, 5.4, 0.3], WOOD_D, collide=False)
    b.box([-168.0, y + 8.6, z0 + 0.42], [6.2, 4.8, 0.2], CREAM, collide=False, decal="cn_phasechart")
    b.box([-148.0, y + 8.6, z0 + 0.2], [6.8, 5.4, 0.3], WOOD_D, collide=False)
    b.box([-148.0, y + 8.6, z0 + 0.42], [6.2, 4.8, 0.2], CREAM, collide=False,
          decal="t~FRESH CRESCENTS NIGHTLY~#fff0c8~#3a4ec8~1.30")
    for z in (-58.0, -48.0, -40.0, -32.0, -20.0):
        for x in (-165.6, -150.6):
            b.box([x, hi - 1.8, z], [0.2, 1.8, 0.2], BRASS_D, collide=False)
            b.box([x, hi - 3.2, z], [1.6, 1.2, 1.6], AMBER, material="neon", collide=False)
            b.box([x, hi - 2.5, z], [2.2, 0.3, 2.2], BRASS, collide=False)
    b.rig("cn_bakers", -158.0, y, -40.0,
          at_path=_places(b, [[-165.6, y, -54.0], [-165.6, y, -40.0], [-151.8, y, -57.2], [-151.6, y, -24.0], [-165.0, y, -18.0]]),
          yaws=[-1.57, -1.57, 1.0, 1.57, 2.6])
    b.rig("cn_mobile", -158.0, hi - 1.0, -40.0, w=24.0, d=40.0)
    # -------------------------------------------------------------- the line
    c.node(-158.0, y, -58.0)
    c.node(-158.0, y, -53.6, m=cutter)
    c.node(-158.0, y, -25.4)


# =============================================================== the Archer
def _archer(c: Course) -> None:
    """The Archer, half horse, with a bow taller than a house, and his arrow:
    step onto the shaft before he looses it and ride it to the target."""
    b = c.b
    y = MOON[1]
    arrow = c.machine("cn_arrow", a=b.at(-136.0, y, 2.0), b=b.at(-90.4, 118.0, 2.0), arc=9.0, size=[14.0, 1.0, 3.8],
                      hold=2.7, fly=1.25, stick=2.0, back=2.6, period=8.2, n=2, look="cn_arrow",
                      body=[[0.0, 0.0, 14.0, 3.8, -1.0, 0.0]])
    b.rig("cn_archer", -141.0, y - 18.0, 21.0, yaw=math.pi / 2.0, bow_p=[-129.0, y - 0.5, 2.0])
    c.node(-149.4, y, 2.0, JUMP)
    c.ride(arrow, how=WALK, at=(4.6, 0.0))
    # ----------------------------------------------- the target, with a way in
    y = 118.0
    c.deck(-82.0, -68.4, -9.2, 13.2, y, colour=ROYAL, trim=GOLD)
    b.box([-75.2, y - DECK_T - 2.2, 2.0], [9.0, 2.4, 15.0], NIGHT_L)
    lo, half = y, 4.8
    for k, colour in enumerate(("#ffd23a", "#e83a3a", "#3a8af0", "#1a1a2a", "#f8f6ff")):
        w = 1.7
        in_, top = half + k * w, lo + 9.4 + k * w
        for s in (-1.0, 1.0):
            _block(b, -82.9, -81.7, lo - 1.0 + (0.0 if k < 3 else 1.8 * (k - 2)), top, 2.0 + min(s * in_, s * (in_ + w)),
                   2.0 + max(s * in_, s * (in_ + w)), colour)
        _block(b, -82.9, -81.7, top, top + w, 2.0 - in_ - (w if k < 4 else 0.0), 2.0 + in_ + (w if k < 4 else 0.0), colour)
    _star(b, -75.0, y, 2.0, 7.0, "#ffd23a")
    c.node(-78.4, y, 2.0)


# ============================================================ the dark path
def _dark_path(c: Course) -> None:
    """The long field: four across and seven along, the needle straight ahead."""
    b = c.b
    y = 118.0
    c.memory(-67.8, -9.2, y, along=7, across=4, size=5.0, gap=0.8, step=0.4, dark=4.2, seed=11, ways=7,
             look="cn_dark", colours=("#3a1f7a", "#2a2a8e"), back=2.4)
    c.deck(-27.2, -13.6, -9.2, 13.2, y, colour=ROYAL, trim=GOLD)
    b.box([-20.4, y - DECK_T - 2.2, 2.0], [9.0, 2.4, 15.0], NIGHT_L)
    b.add("gem", [-20.4, y - 11.0, 2.0], [8.0, 12.0, 8.0], PINK, r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96, collide=False)
    _star(b, -20.4, y, 2.0, 9.0, GOLD)
    _inlay(b, [(-26.0, -8.0), (-23.0, -3.0), (-20.4, 2.0), (-17.0, 8.0), (-15.0, 12.0)], y)
    b.rig("cn_chimes", -47.0, y, 2.0, w=42.0, d=27.0)
    b.rig("cn_sweeper", -16.0, y, -6.0)
    c.node(-24.8, y, 2.0)
    _arch(c, -20.4, y, 2.0, "the dark path", math.pi / 2.0, 6.0)
    c.power(-24.6, y, -7.2)


# ============================================================ the Pole Star
METEORS = (
    # where the stars fall while the twist is on, a machine to each stretch
    ((-61.0, UP, 104.4), (-57.0, UP, 114.6)),
    ((52.0, BACK + 0.3, 102.6), (4.0, BACK + 0.3, 101.0)),
    ((100.0, 62.0, 84.0), (108.0, 62.0, 76.0)),
    ((99.0, 68.0, 2.0), (106.6, 68.0, 9.0)),
    ((97.0, 75.0, -52.0), (104.6, 75.0, -63.0)),
    ((6.0, 93.0, -88.0), (-0.6, 93.0, -96.6)),
    ((-154.0, 112.0, 6.0), (-162.0, 112.0, 1.0)),
    ((-75.0, 118.0, -4.4), (-72.0, 118.0, 8.0)),
    ((-22.0, 118.0, -3.6), (-18.0, 118.0, 7.0)),
)


def _shower(c: Course) -> None:
    b = c.b
    for k, spots in enumerate(METEORS):
        c.machine("cn_meteors", spots=[b.at(*q) for q in spots], r=4.0, dust=2.8, period=6.4, warn=1.5, fast=10.0,
                  last=2.4, seed=k + 3, tw=1, look="cn_meteors")
    c.machine("cn_keeper", fields=[[0, 1], [6, 7]])


def _pole(c: Course) -> None:
    """The last constellation, which draws itself behind you as you leap from
    star to star of it round the needle; and the Pole Star, the needle's point,
    where the whole sky turns round you."""
    b = c.b
    y = POLE
    stars = [(-12.0, 126.0, 18.6), (10.0, 130.0, 23.4), (25.4, 134.0, 7.0), (22.0, 138.4, -16.0), (1.0, 142.4, -27.0),
             (-20.6, 146.6, -16.0)]
    c.orbs((-17.4, 118.0, 8.4), stars, (-10.4, y, -3.4), speed=25.0, look="cn_orbs", r=2.4)
    # the point of the needle: a star of decks round a dais, steps of gold under it
    for x0, x1, z0, z1, skip in ((-8.0, 8.0, -14.0, 14.0, ("x0", "x1")), (-14.0, -8.0, -8.0, 8.0, ("x1",)),
                                 (8.0, 14.0, -8.0, 8.0, ("x0",))):
        _deck(c, x0, x1, z0, z1, y, "#cfe6ff", 0.6, trim=GOLD, skip=skip, under=False)
    for x in (-8.1, 8.1):
        for z in (-13.0, 13.0):
            b.box([x, y - 0.3, z], [0.2, 0.6, 2.0], GOLD, material="neon", collide=False)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            x0, x1 = sorted((sx * 8.0, sx * 12.0))
            z0, z1 = sorted((sz * 8.0, sz * 12.0))
            _deck(c, x0, x1, z0, z1, y, "#9ac0ff", 0.55, trim=GOLD, under=False,
                  skip=(("x0" if sx > 0 else "x1"), ("z0" if sz > 0 else "z1")))
    dais, since = y + 0.8, len(b.parts)
    _block(b, -6.5, 6.5, y, dais, -6.5, 6.5, WHITE, studs=True)
    _shining(c, since, 0.7)
    _glow(b, -6.5, 6.5, y, dais, -6.5, 6.5, GOLD, t=0.24, sides="t")
    for k, (w, h, colour) in enumerate(((21.0, 2.2, STONE), (15.0, 2.2, "#ffd27a"), (9.6, 2.2, STONE))):
        b.box([0.0, y - DECK_T - 1.1 - k * 2.2, 0.0], [w, h, w], colour)
        _glow(b, -w / 2.0, w / 2.0, y - DECK_T - 2.2 - k * 2.2, y - DECK_T - k * 2.2, -w / 2.0, w / 2.0, GOLD, t=0.24, sides="b")
    b.add("gem", [0.0, y - 16.4, 0.0], [10.0, 18.0, 10.0], "#bfe8ff", r=[math.pi, 0.4, 0.0], material="glass", alpha=0.96,
          collide=False)
    _star(b, 0.0, dais, 0.0, 11.0, GOLD)
    # a star on a post at every point of it but the one you come in by
    for x, z in ((-7.0, 13.2), (7.0, 13.2), (-7.0, -13.2), (7.0, -13.2), (13.2, 7.0), (13.2, -7.0), (-13.2, 7.0)):
        b.box([x, y + 0.5, z], [1.4, 1.0, 1.4], BRASS_D)
        b.box([x, y + 3.2, z], [0.5, 4.6, 0.5], BRASS)
        b.box([x, y + 5.7, z], [1.2, 0.4, 1.2], BRASS_D)
        b.add("star", [x, y + 7.3, z], [2.9, 2.9, 0.8], WHITE, r=[0.0, math.atan2(x, z) + 0.002, 0.0], material="neon",
              collide=False)
    # a visitors' book, for whoever gets this far
    b.box([10.4, y + 1.5, 3.4], [1.4, 3.0, 1.4], STONE_D)
    b.box([10.4, y + 3.2, 3.4], [2.8, 0.4, 2.2], WOOD)
    b.box([10.4, y + 3.5, 3.4], [2.4, 0.2, 1.8], WHITE)
    b.box([11.9, y + 2.0, -3.4], [0.4, 4.0, 0.4], BRASS)
    b.box([11.9, y + 4.6, -3.4], [0.4, 2.6, 5.2], INK)
    b.box([11.66, y + 4.6, -3.4], [5.0, 2.4, 0.1], INK, r=[0.0, -math.pi / 2.0, 0.0], collide=False,
          decal="t~YOU WALKED THE SKY. PLEASE SIGN THE BOOK~%s~%s~2.08" % (INK, GOLD))
    b.rig("cn_polestar", 0.0, y + 37.0, 0.0, r=7.0)
    b.rig("cn_trails", 0.0, y + 24.0, 0.0, r=58.0)
    b.rig("cn_keepers", 0.0, y, 0.0, at_path=_places(b, [[4.0, y, 11.4], [10.6, y, 6.6]]), yaws=[2.9, -1.8])
    c.node(-10.4, y, -3.2)
    _arch(c, 0.0, dais, 0.0, "the Pole Star", math.pi / 2.0, 5.0, finish=True)
    c.node(0.6, dais, 0.0)


# ================================================================== the sky
def _sky(b: ArenaArea) -> None:
    b.rig("cn_sky", 0.0, 60.0, 0.0)
    b.rig("cn_galaxy", 0.0, -150.0, 0.0, r=460.0)
    b.rig("cn_needle", 0.0, -140.0, 0.0, top=POLE - 6.0)
    b.rig("cn_zodiac", 0.0, 60.0, 0.0, r=330.0)
    b.rig("cn_wanderers", 0.0, 60.0, 0.0)
    b.rig("cn_fisher", -62.0, 158.0, -52.0, yaw=0.6, s=34.0, drop=30.0)
    b.rig("cn_laundry", 30.0, 104.0, -122.0, to_p=[52.0, 107.0, -128.0])
    b.rig("cn_carrier", 142.0, 122.0, -140.0, s=10.0)
    b.rig("cn_aurora", 0.0, 60.0, 0.0,
          way_path=_places(b, [[-240.0, 18.0, 262.0], [-90.0, 20.0, 236.0], [60.0, 26.0, 228.0], [170.0, 34.0, 196.0],
                               [262.0, 44.0, 130.0], [318.0, 52.0, 20.0]]))


# =============================================================== the course
def build(b: ArenaArea) -> None:
    # (the line rides on machines of the course's own: they have to be known)
    from ....worlds.area_rules.sky_sprint import constellations as _rules  # noqa: F401
    rng = random.Random(88)
    b.void = True
    b.kill_y = -60.0
    _sky(b)
    c = Course(b, THEME)
    c.lit: List[List[Any]] = []                 # the blocks that shine by themselves (_shine)
    c.gates: List[List[float]] = []             # the checkpoints, for the runner in the sky (_arch)
    c.start(-163.0, 20.0, 110.0, math.pi / 2.0, width=30.0, depth=20.0)
    _observatory(c, rng)
    _first_light(c)
    _bear(c, rng)
    _swans(c)
    _scales(c)
    _saturn(c)
    _garden_rocks(c, rng)
    _phases(c)
    _moon(c, rng)
    _archer(c)
    _dark_path(c)
    _pole(c)
    _shower(c)
    b.rig("cn_lit", 0.0, 0.0, 0.0, bits=c.lit)
    b.rig("cn_runner", 0.0, 60.0, 0.0, marks=c.gates)
    b.camera(-206.0, 60.0, 60.0, -130.0, 30.0, 112.0)
    b.camera(-96.0, 48.0, 78.0, -20.0, 36.0, 112.0)
    b.camera(84.0, 92.0, 60.0, 122.0, 66.0, -10.0)
    b.camera(112.0, 104.0, -30.0, 50.0, 80.0, -80.0)
    b.camera(-60.0, 124.0, -60.0, -150.0, 108.0, -50.0)
    b.camera(-60.0, 150.0, 46.0, -10.0, 124.0, 0.0)
    for name, x, z in (("the Observatory", -128.0, 110.0), ("First Light", -83.0, 110.0),
                       ("the Great Bear", 0.0, 110.0), ("the swans", 112.0, 50.0), ("the Scales", 103.0, -25.0),
                       ("Saturn's ring", 52.0, -78.0), ("the asteroid garden", -66.0, -92.0),
                       ("the Moon Bakery", -158.0, -40.0), ("the Archer", -132.0, 10.0),
                       ("the dark path", -48.0, 2.0), ("the Pole Star", 0.0, 0.0)):
        b.landmark(x, z, name)
    c.done(fall_y=9.0, twist="meteors", twist_every=[36.0, 50.0], twist_for=16.0, warn=3.0, round_seconds=240.0,
           accent=GOLD,
           twist_text={"warn": "A STAR HAS SLIPPED", "warnSub": "Look up...",
                       "on": "METEOR SHOWER!", "onSub": "Off the rings! Then run through the stardust",
                       "off": "The sky holds still again", "colour": "#ffd86a", "chip": "METEOR SHOWER"})
