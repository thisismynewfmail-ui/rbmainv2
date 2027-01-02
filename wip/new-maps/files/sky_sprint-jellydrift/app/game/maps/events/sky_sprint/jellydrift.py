"""Jellyfish Drift: a sea in the sky, at night.  The moon has tentacles.  So do
the smaller moons that come up out of the water by the hundred and swim away
overhead, to a second sea that hangs the other way up, with the keels of the
boats in it.  Between the two drifts a reef, all in pieces, round one jellyfish
the size of a cathedral: the course goes once round her, down under
everything, and up her ribbons to stand on her crown.

It leaves the **Reef Raft** by the end of a jetty: a leap for a moon jelly that
flings you to the next and the next, and down on **Polyp Point**, the stop for
the **Carousel Current** -- a stream that carries you once and a quarter round
Staghorn Heights, past everybody's windows, to the roof.  From there it is
bell to bell, five jellies you bounce off, to the wreck of the *Unsinkable
II*, held up by four tired jellies: through the torpedo room, the control room
and the engine room, and out of the hatch on a burst pipe.  Off the plank at her
stern goes the **Trench**, a hundred feet of slow falling through rings with
small red jellies in the way, into the **Midnight Grotto**, where three giant
clams do the pearl works' pressing.  The **Kelp Lift** is a current too, up from
the bottom of the course to nearly the top of it.  Then two anemones that lean on
you, an octopus at its xylophone, five more moons, and the great jelly herself:
in at her mouth, up her ribbon, across the glass of her heart's chamber, and a
heartbeat throws you out on the crown.

The twist: **THE BLOOM** -- every jelly in the sky opens at once.  The bells
throw higher, the moons fling faster, the currents race.

               z +115   the Garden: B (-92,97) <- A (-60,98) <- kelp lift
                        |                                          \\
     xylophone (-118,70)|                                           \\   the Grotto (y -10)
        podium (-118,45)                                             \\ x 40 <-clams- x 106
             \\ moons                 ( the great jelly )                  ^
              \\_________________\\     ( hem y 106  r 46 )                 |  the Trench
     the Raft (-160,0) y 58     \\-->  ( crown y 140      )           (112,15) y 93 to -10
              /                                                        ^
             / moons                                                   | the wreck, y 78
     Polyp Point (-75,-68)                                             | (112,-112) to (112,-14)
          the Heights (-64,-102) -> bell -> bell -> bell -> bell -> bell -/
               z -130
"""
from __future__ import annotations

import math
import random
from typing import Any, Optional, Sequence, Tuple

from ....worlds.area_rules.sky_sprint import jellydrift as rules  # noqa: F401  (the Trench, the anemones)
from ..kit import ArenaArea, carve, letters, sign_decal
from .common import DECK_T, JUMP, WALK, Course

HALF = (190.0, 135.0)
SKY = {"top": "#25145e", "horizon": "#22a4b4", "sun": [-0.22, 0.5, 0.84], "clouds": 0.10, "tint": "#6a58c8"}
AMBIENT = "#9a90f0"
GROUND = "#0e3a5a"
FOG = 900.0

# what grows here
HOT, ROSE, ORANGE, SUN = "#ff4f94", "#ff8ab8", "#ff8a48", "#ffd24a"
MINT, SEA, CYAN, LILAC = "#5cf0c0", "#2fd0c8", "#6af0ff", "#c4a4ff"
VIOLET, PEARL, SAND = "#9a62ff", "#f6f0ff", "#ffe2a4"
GOLDEN = "#ffe08a"
CORALS = (HOT, ORANGE, SUN, MINT, CYAN, LILAC, ROSE)
# the rock it grows on, from the light down into the dark
ROCKS = ("#9478ea", "#7e62d8", "#684ec2", "#543ea8", "#44328e", "#372876")
MOSS = "#46c8b0"
DRIFT, DRIFT_DARK = "#d8b088", "#a87a5a"
CREAM, INK = "#fff4e4", "#241a44"
# the wreck
HULL, HULL_DARK, RUST = "#e0503e", "#b83a30", "#c87a3a"
BRASS, STEEL, PLATE = "#e8b84a", "#aab4c8", "#7a88a4"
CABIN = "#dff2ea"
KELP, KELP_LIGHT = "#1f9a68", "#3cc87c"

THEME = {
    "deck": SAND, "trim": CYAN, "trim_m": "neon", "under": ROCKS[1], "post": ROCKS[0],
    "stone_a": ROSE, "stone_b": MINT, "rail": ROSE, "arch": HOT,
    "finish": SUN, "glow": "#9af8ff", "pad": HOT, "boost": MINT,
    "belt": ROCKS[2], "roller": LILAC, "hub": ORANGE, "start": "#ffe6f0",
    "gate": "#9af8ff", "look": "jelly", "ring": ROSE, "grate": LILAC,
}

# a circle as a box of bricks makes one: rows across it, (from, to, half as wide)
ROUND = ((-1.0, -0.86, 0.44), (-0.86, -0.62, 0.74), (-0.62, -0.34, 0.92), (-0.34, 0.34, 1.0),
         (0.34, 0.62, 0.92), (0.62, 0.86, 0.74), (0.86, 1.0, 0.44))
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}
RUN = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}

HEIGHTS = (-64.0, -102.0)            # Staghorn Heights
WRECK = 112.0                        # the wreck lies along z at this x
GREAT = (0.0, 0.0)                   # the great jelly


# ================================================================ the kit
def _disc(b: ArenaArea, x: float, y: float, z: float, r: float, t: float, colour: str,
          holes: Sequence[Sequence[float]] = (), **kw: Any) -> None:
    """A round slab in rows, its top at ``y``, with ``holes`` (rects) left out."""
    for a, e, half in ROUND:
        whole = (x - half * r, x + half * r, z + a * r, z + e * r)
        for x0, x1, z0, z1 in (carve(whole, list(holes)) if holes else [whole]):
            b.box([(x0 + x1) / 2.0, y - t / 2.0, (z0 + z1) / 2.0], [x1 - x0, t, z1 - z0], colour, **kw)


def _round_deck(b: ArenaArea, x: float, y: float, z: float, r: float, colour: str = SAND, rim: str = CYAN,
                inlay: Optional[str] = None) -> None:
    """A round deck, lit along its rim, with a ring of another colour let into it."""
    _disc(b, x, y, z, r, DECK_T, colour, studs=True)
    _disc(b, x, y - 0.35, z, r + 0.32, 0.6, rim, collide=False, material="neon")
    if inlay:
        for a, e, half in ROUND:
            for side in (-1.0, 1.0):
                w = 0.13 * r
                b.box([x + side * (half * r * 0.86 - w / 2.0), y + 0.03, z + (a + e) / 2.0 * r * 0.86],
                      [w, 0.06, (e - a) * r * 0.86], inlay, collide=False, studs=True)


def _under(b: ArenaArea, x: float, y: float, z: float, r: float, depth: float, rng: random.Random,
           glow: str = CYAN, first: int = 0, hang: int = 7) -> None:
    """What an island has under it: rock in rings, smaller and darker the
    lower they are, veins of light in them, and things that hang there and
    glow."""
    top = y
    for k, (rr, tt) in enumerate(((0.93, 0.13), (0.8, 0.18), (0.62, 0.22), (0.42, 0.25), (0.22, 0.22))):
        q, t = rr * r, tt * depth
        cx, cz = x + rng.uniform(-0.05, 0.05) * r, z + rng.uniform(-0.05, 0.05) * r
        _disc(b, cx, top, cz, q, t, ROCKS[min(5, first + k)])
        for side in (-1.0, 1.0):
            v = rng.uniform(-0.2, 0.2) * q
            b.box([cx + side * (q + 0.05), top - t * 0.5, cz + v], [0.12, t * rng.uniform(0.35, 0.6), 0.7], glow,
                  collide=False, material="neon")
            b.box([cx + v, top - t * 0.5, cz + side * (q + 0.05)], [0.7, t * rng.uniform(0.35, 0.6), 0.12], glow,
                  collide=False, material="neon")
        for _ in range(hang if k < 3 else 0):
            a, long = rng.uniform(0.0, math.tau), rng.uniform(1.4, 4.6)
            hx, hz = cx + math.cos(a) * q * 0.74, cz + math.sin(a) * q * 0.74
            w = rng.uniform(0.6, 1.1)
            b.box([hx, top - t - long / 2.0, hz], [w, long, w * 0.97], ROCKS[min(5, first + k)], collide=False)
            b.box([hx, top - t - long - 0.3, hz], [w * 0.62, 0.6, w * 0.62], rng.choice((glow, HOT, SUN)),
                  collide=False, material="neon")
        top -= t


def _step(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, bottom: float, cap: str = MOSS,
          rock: str = ROCKS[1], lip: float = 0.3, skip: Sequence[str] = ()) -> None:
    """A terrace: rock up to ``y`` under a studded cap that overhangs it a
    little (not on the sides in ``skip``, where it meets one as high)."""
    b.box([(x0 + x1) / 2.0, (y - 0.7 + bottom) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y - 0.7 - bottom, z1 - z0], rock)
    a0, a1 = x0 - (0.0 if "x0" in skip else lip), x1 + (0.0 if "x1" in skip else lip)
    c0, c1 = z0 - (0.0 if "z0" in skip else lip), z1 + (0.0 if "z1" in skip else lip)
    b.box([(a0 + a1) / 2.0, y - 0.35, (c0 + c1) / 2.0], [a1 - a0, 0.7, c1 - c0], cap, studs=True)


def _on(b: ArenaArea, face: str, cx: float, cz: float, half: float, u: float, v: float, w: float, h: float,
        depth: float, colour: str, off: float = 0.0, **kw: Any) -> None:
    """Something fixed to a wall: ``face`` the way the wall looks, ``half`` how
    far out from (cx, cz) it stands, ``u`` along it (to the right, as you look
    at it) and ``v`` up."""
    (ox, oz), (rx, rz) = OUT[face], RUN[face]
    d = half + off + depth / 2.0
    b.box([cx + rx * u + ox * d, v, cz + rz * u + oz * d], [w, h, depth], colour, r=[0.0, TURN[face], 0.0], **kw)


def _hex(b: ArenaArea, x: float, y0: float, y1: float, z: float, r: float, colour: str, **kw: Any) -> None:
    """One length of a six-sided column, its corners along x."""
    b.add("hexprism", [x, (y0 + y1) / 2.0, z], [2.0 * r, y1 - y0, 1.732 * r], colour, **kw)


def _trail(b: ArenaArea, pts: Sequence[Tuple[float, float]], y: float, rng: random.Random, colours: Sequence[str],
           r: float = 1.35, lanes: int = 3, gaps: float = 0.2) -> None:
    """Paving in six-sided stones along a line, a few of them missing."""
    n = 0
    for (ax, az), (bx, bz) in zip(pts, pts[1:]):
        long = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / long, (bz - az) / long
        for k in range(int(long / (1.85 * r))):
            d = (k + 0.5) * 1.85 * r
            for lane in range(lanes):
                n += 1
                if rng.random() < gaps:
                    continue
                off = (lane - (lanes - 1) / 2.0) * 1.85 * r + (0.45 * r if k % 2 else -0.45 * r)
                _hex(b, ax + ux * d - uz * off, y - 0.1, y + 0.05 + 0.011 * (n % 5), az + uz * d + ux * off, r * rng.uniform(0.86, 0.97),
                     colours[rng.randrange(len(colours))], collide=False)


def _stones(b: ArenaArea, x: float, y: float, z: float, ring: float, n: int, colours: Sequence[str], r: float = 1.25) -> None:
    """The same stones in a ring."""
    for k in range(n):
        a = k * math.tau / n
        _hex(b, x + math.cos(a) * ring, y - 0.1, y + 0.05 + 0.011 * (k % 3), z + math.sin(a) * ring, r * (1.0 if k % 2 else 0.86),
             colours[k % len(colours)], collide=False)


def _sign(b: ArenaArea, x: float, y: float, z: float, text: str, w: float, h: float, face: str, back: str = INK,
          ink: str = CREAM, solid: bool = False) -> None:
    b.box([x, y, z], [w, h, 0.3], back, r=[0.0, TURN[face], 0.0], collide=solid,
          decal=sign_decal(text, back, ink, w / h))


def _sticker(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, face: str) -> None:
    """Only a picture, clear round it: fan corals, portholes' rings."""
    b.box([x, y, z], [w, h, 0.06], "#ffffff", r=[0.0, TURN[face], 0.0], collide=False, alpha=-1.0, decal=decal)


def _arch(c: Course, x: float, y: float, z: float, name: str, face: str, r: float = 5.0, finish: bool = False,
          on: Optional[Tuple[float, float]] = None) -> None:
    """A checkpoint, the way they are built here: two posts of coral in courses,
    a bow of it over the top, its name to whoever comes (``face``: the way
    they come from) and a ring of light on the floor.  ``on``: its middle, if
    the arch is not to stand over that."""
    b = c.b
    c.cps += 1
    mx, mz = on or (x, z)
    across_x = face[0] == "z"
    tints = (SUN, ORANGE, HOT, VIOLET) if finish else (HOT, ORANGE, SUN, MINT, CYAN, LILAC)

    def put(u: float, v: float, w: float, h: float, d: float, colour: str, **kw: Any) -> None:
        b.box([x + (u if across_x else 0.0), y + v, z + (0.0 if across_x else u)],
              [w if across_x else d, h, d if across_x else w], colour, **kw)

    span = r + 1.0
    for s in (-1.0, 1.0):
        put(s * span, 0.45, 2.1, 0.9, 2.1, ROCKS[0])
        for k in range(6):
            w = 1.46 - (k % 2) * 0.22
            put(s * span, 0.9 + (k + 0.5) * 1.5, w, 1.5, w, tints[(k + c.cps) % len(tints)])
        put(s * (span + 1.0), 6.2, 0.7, 0.7, 0.7, PEARL)
        put(s * (span + 1.4), 7.3, 0.62, 1.6, 0.62, tints[c.cps % len(tints)])
        put(s * (span + 1.4), 8.35, 0.5, 0.5, 0.5, "#e8fbff", material="neon", collide=False)
    n = 9
    for k in range(n):
        u = (k - (n - 1) / 2.0) / ((n - 1) / 2.0)
        put(u * span, 10.3 + 1.5 * math.cos(u * 1.35), 2.0 * span / (n - 1) + 0.02, 1.3 - (k % 2) * 0.16, 1.3 - (k % 2) * 0.16,
            tints[(k + 2) % len(tints)])
    for k in range(3):
        put((k - 1) * span * 0.5, 11.9 + (1 if k == 1 else 0) * 0.62, 0.7, 0.9, 0.7, "#e8fbff", material="neon", collide=False)
    text = "FINISH" if finish else "CHECKPOINT %d" % c.cps
    wide = min(7.4, span * 1.3)
    put(0.0, 9.3, wide + 0.5, 1.9, 0.24, INK, collide=False)
    for way in (face, {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[face]):
        ox, oz = OUT[way]
        _sign(b, x + ox * 0.24, y + 9.3, z + oz * 0.24, text, wide, 1.5, way, tints[0], CREAM if not finish else INK)
    for s in (-0.36, 0.36):
        put(s * wide, 10.6, 0.16, 1.2, 0.16, INK, collide=False)
    for k in range(16):
        a = k * math.tau / 16.0
        b.box([mx + math.cos(a) * r * 0.9, y + 0.05 + 0.002 * (k % 2), mz + math.sin(a) * r * 0.9], [1.0, 0.1, 1.0],
              tints[k % len(tints)], collide=False, material="neon", alpha=0.75)
    b.mark("cp", mx, y, mz, i=c.cps, r=r, name=name, finish=finish)


# ---------------------------------------------------------------- what grows
def _staghorn(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, rng: random.Random,
              tip: str = PEARL) -> None:
    """Staghorn coral: a trunk, arms out of it square and turning up, every
    end of it lit."""
    tall = 3.4 * s
    b.box([x, y + tall / 2.0, z], [1.1 * s, tall, 1.1 * s], colour)
    b.box([x, y + tall + 0.3 * s, z], [0.7 * s, 0.6 * s, 0.7 * s], tip, material="neon")
    ways = [(1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)]
    rng.shuffle(ways)
    for k, (dx, dz) in enumerate(ways[:3 if s < 1.0 else 4]):
        out, up, at = rng.uniform(1.2, 2.0) * s, rng.uniform(1.2, 2.6) * s, y + tall * (0.32 + 0.17 * k)
        w = 0.8 * s
        b.box([x + dx * (0.55 * s + out / 2.0), at, z + dz * (0.55 * s + out / 2.0)],
              [w + abs(dx) * (out - w), w, w + abs(dz) * (out - w)], colour)
        ex, ez = x + dx * (0.55 * s + out - w / 2.0), z + dz * (0.55 * s + out - w / 2.0)
        b.box([ex, at + w / 2.0 + up / 2.0, ez], [w * 0.92, up, w * 0.92], colour)
        b.box([ex, at + w / 2.0 + up + 0.25 * s, ez], [w * 0.62, 0.5 * s, w * 0.62], tip, material="neon")


def _brain(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str) -> None:
    """Brain coral: a stepped dome with its maze all over it."""
    for w, h0, h1 in ((4.4, 0.0, 1.4), (3.8, 1.4, 2.4), (2.6, 2.4, 3.1)):
        part = b.box([x, y + (h0 + h1) / 2.0 * s, z], [w * s, (h1 - h0) * s, w * s * 0.92], colour, decal="jd_maze")
        part["dw"] = 1


def _tubes(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, rng: random.Random, n: int = 5) -> None:
    """Tube sponges, dark inside, a light down in each."""
    for k in range(n):
        a = k * 2.4
        d = 0.0 if k == 0 else (0.95 + 0.12 * k) * s
        h, w = (4.6 - 0.55 * k + rng.uniform(-0.4, 0.4)) * s, (1.5 - 0.09 * k) * s
        tx, tz = x + math.cos(a) * d * 1.15, z + math.sin(a) * d * 1.15
        b.box([tx, y + h / 2.0, tz], [w, h, w], colour)
        b.box([tx, y + h + 0.04, tz], [w * 0.62, 0.08, w * 0.62], "#fff0a0" if k % 2 else HOT, collide=False,
              material="neon")


def _plates(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, rng: random.Random) -> None:
    """Table coral: plates one over another on one leg."""
    b.box([x, y + 2.2 * s, z], [0.9 * s, 4.4 * s, 0.9 * s], ROCKS[0])
    for k, (h, w) in enumerate(((1.7, 4.4), (3.2, 3.6), (4.6, 2.4))):
        ox, oz = rng.uniform(-0.5, 0.5) * s, rng.uniform(-0.5, 0.5) * s
        b.box([x + ox, y + h * s, z + oz], [w * s, 0.42 * s, w * s * 0.9], colour, studs=True)
        b.box([x + ox, y + (h - 0.27) * s, z + oz], [w * s * 0.8, 0.12 * s, w * s * 0.7], PEARL, collide=False)


def _bush(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, tip: str, rng: random.Random) -> None:
    """Soft coral: a fat pale stem and a head of it in lumps."""
    b.box([x, y + 1.1 * s, z], [1.3 * s, 2.2 * s, 1.3 * s], PEARL)
    for k in range(6):
        a = k * TAU_G
        d = 0.0 if k == 0 else 1.1 * s
        w = (2.3 if k == 0 else 1.5 + 0.13 * k) * s
        b.box([x + math.cos(a) * d, y + (3.0 + (0.7 if k == 0 else rng.uniform(-0.5, 0.5))) * s, z + math.sin(a) * d],
              [w, w * 0.86, w * 0.94], colour if k % 2 else tip)


TAU_G = math.tau * 0.382


def _hung(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, drop: float, colour: str = "#fff4c8") -> None:
    """A strip light on two rods, ``drop`` under the ceiling its rods go up to."""
    long = w >= d
    for s in (-0.36, 0.36):
        b.box([x + (s * w if long else 0.0), y + drop / 2.0, z + (0.0 if long else s * d)], [0.16, drop + 0.02, 0.16], INK,
              collide=False)
    b.box([x, y - 0.1, z], [w + 0.4, 0.24, d + 0.4], INK, collide=False)
    b.box([x, y - 0.32, z], [w, 0.24, d], colour, collide=False, material="neon")


def _fan(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, face: str, decal: str = "jd_fan") -> None:
    """A sea fan: a stem, and the lace of it, the same from both sides."""
    b.box([x, y + 0.8, z], [0.7, 1.6, 0.7], ROCKS[0])
    back = {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[face]
    ox, oz = OUT[face]
    _sticker(b, x + ox * 0.08, y + 0.9 + h / 2.0, z + oz * 0.08, w, h, decal, face)
    _sticker(b, x - ox * 0.08, y + 0.9 + h / 2.0, z - oz * 0.08, w, h, decal, back)


def _star(b: ArenaArea, x: float, y: float, z: float, s: float, colour: str, yaw: float = 0.0) -> None:
    """A starfish lying on something, five arms (flat enough to walk over)."""
    for k in range(5):
        a = yaw + k * math.tau / 5.0
        b.box([x + math.sin(a) * 0.72 * s, y + 0.1 + 0.004 * k, z + math.cos(a) * 0.72 * s],
              [0.62 * s, 0.2, 1.5 * s], colour, r=[0.0, a, 0.0], collide=False)
    b.box([x, y + 0.17, z], [0.8 * s, 0.2, 0.8 * s], PEARL, r=[0.0, yaw, 0.0], collide=False)


def _scallop(b: ArenaArea, x: float, y: float, z: float, s: float, face: str, a: str = ROSE, c: str = PEARL,
             n: int = 9, spread: float = 1.05) -> None:
    """A scallop shell standing up on its hinge, ribs fanned out: scenery, and
    out of anybody's way."""
    ox, oz = OUT[face]
    rx, rz = RUN[face]
    b.box([x, y + 0.7 * s, z], [2.4 * s * abs(rx) + 1.2 * s * abs(ox), 1.4 * s, 2.4 * s * abs(rz) + 1.2 * s * abs(oz)], c)
    for k in range(n):
        lean = (k / (n - 1.0) * 2.0 - 1.0) * spread
        long = (6.0 + 1.6 * math.cos(lean)) * s
        w = 1.55 * s
        cu, cv = math.sin(lean) * long / 2.0, math.cos(lean) * long / 2.0
        # (every other rib a little prouder, so no two lie in one plane)
        d = 0.10 * s if k % 2 else 0.0
        roll = -lean if face in ("z+", "x+") else lean
        turn = [0.0, 0.0, roll] if abs(oz) > 0.5 else [roll, 0.0, 0.0]
        if abs(oz) > 0.5:
            size = [w, long, 0.5 * s]
        else:
            size = [0.5 * s, long, w]
        b.box([x + rx * cu + ox * d, y + 1.0 * s + cv, z + rz * cu + oz * d], size, a if k % 2 else c,
              r=turn, collide=False)


def _garden(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, rng: random.Random, n: int,
            size: float = 1.0) -> None:
    """A bed of corals all over a terrace (nobody runs across it)."""
    placed = []
    tries = 0
    while len(placed) < n and tries < n * 12:
        tries += 1
        s = rng.uniform(0.55, 1.05) * size
        m = 1.6 * s
        if x1 - x0 < 2.0 * m or z1 - z0 < 2.0 * m:
            continue
        x, z = rng.uniform(x0 + m, x1 - m), rng.uniform(z0 + m, z1 - m)
        if any(math.hypot(x - px, z - pz) < 2.4 * (s + ps) for px, pz, ps in placed):
            continue
        placed.append((x, z, s))
        colour = rng.choice(CORALS)
        kind = rng.randrange(6)
        if kind == 0:
            _staghorn(b, x, y, z, s, colour, rng)
        elif kind == 1:
            _brain(b, x, y, z, s * 0.8, colour)
        elif kind == 2:
            _tubes(b, x, y, z, s * 0.85, colour, rng)
        elif kind == 3:
            _plates(b, x, y, z, s * 0.8, colour, rng)
        elif kind == 4:
            _bush(b, x, y, z, s * 0.9, colour, rng.choice(CORALS), rng)
        else:
            b.rig("jd_anemone", x, y, z, s=round(s * 1.1, 2), c=colour, seed=round(rng.uniform(0, 9), 2))
            b.box([x, y + 0.5 * s, z], [1.7 * s, 1.0 * s, 1.7 * s], colour)


# ================================================================= the raft
def _start(c: Course, y: float) -> None:
    """The start: the kit's deck, lanes and spawns, but the gate a pane of sea
    glass between two corals with nothing over it, so that the first thing
    anybody sees is the great jelly."""
    b = c.b
    x0, x1, half = -169.0, -151.0, 14.0
    c.deck(x0, x1, -half, half, y, colour=THEME["start"], skip=("x1",))
    for team, side, colour in (("red", -1.0, "#ff4a5a"), ("blue", 1.0, "#3a8aff")):
        # (red is on the left, going out: yaw pi/2 puts right at -z)
        z = -side * half / 2.0
        b.box([(x0 + x1) / 2.0, y + 0.03, z], [16.0, 0.06, 11.6], colour, collide=False, alpha=0.62, studs=True)
        for k in range(3):
            b.box([-164.0 + k * 5.0, y + 0.08, z], [1.0, 0.05, 6.4 - k * 1.6], CREAM, collide=False, alpha=0.7)
        for k in range(8):
            b.team_spawn(team, x0 + 4.0 + (k // 4) * 5.0, y, -side * (3.0 + (k % 4) * 3.0), yaw=math.pi / 2.0)
    with b.detached() as parts:
        for z in (-6.4, 6.4):
            b.box([x1, y + 2.9, z], [0.8, 5.0, 12.4], THEME["gate"], material="glass", alpha=0.30)
        for z in (-12.7, 0.0, 12.7):
            b.box([x1, y + 2.9, z], [1.0, 5.8, 0.4], CYAN, material="neon")
        for v in (0.2, 5.6):
            b.box([x1, y + v, 0.0], [0.9, 0.4, 25.0], CYAN, material="neon")
    b.dynamic("gate", parts, on=True, group="gate")
    rng = random.Random(3)
    for z, tint in ((-13.6, HOT), (13.6, SUN)):
        b.box([-152.3, y + 1.0, z], [2.6, 2.0, 2.6], ROCKS[0])
        _staghorn(b, -152.3, y + 2.0, z, 1.35, tint, rng)


def _raft(c: Course, rng: random.Random) -> None:
    """The Reef Raft: the start deck between two tide pools, terraces of coral
    climbing away behind it to a scallop the size of a stage, a jetty of
    driftwood out to where you leap -- moored by its chain to a boat overhead."""
    b, y = c.b, 58.0
    _start(c, y)
    # ---- the reef it stands on
    b.box([-158.0, 54.0, 0.0], [36.0, 3.2, 60.0], ROCKS[0])
    b.box([-159.0, 50.4, 0.0], [44.0, 4.0, 50.0], ROCKS[1])
    _under(b, -159.0, 48.4, 0.0, 23.0, 32.0, rng, first=1, hang=11)
    # behind the start: four steps up, a bed of coral on each
    for k, (x0, x1, half, top) in enumerate(((-174.0, -169.3, 20.0, 59.2), (-178.6, -174.0, 24.0, 61.0),
                                             (-183.0, -178.6, 21.0, 63.6), (-187.4, -183.0, 16.0, 66.8))):
        _step(b, x0, x1, -half, half, top, 52.0, cap=(MOSS, SEA, LILAC, ROSE)[k], rock=ROCKS[k % 2],
              skip=("x0", "x1"))
        for side in (-1.0, 1.0):
            _garden(b, x0 + 0.3, x1 - 0.3, min(side * 3.0, side * half), max(side * 3.0, side * half), top, rng,
                    5 if k else 3, size=0.72 if k < 2 else 0.95)
    _scallop(b, -188.6, 66.0, 0.0, 2.5, "x+", n=11, spread=1.25)
    b.sphere([-185.2, 69.4, 0.0], [5.0, 5.0, 5.0], PEARL, material="metal")
    b.rig("jd_glint", -185.2, 69.4, 0.0, s=5.0)
    # the tide pools either side, a rim round each, stepping stones over
    for side in (-1.0, 1.0):
        z0, z1 = (14.3, 26.0) if side > 0 else (-26.0, -14.3)
        b.box([-160.0, 55.8, (z0 + z1) / 2.0], [27.0, 0.4, z1 - z0], "#3a8ac8", studs=True)
        b.box([-160.0, 56.9, (z0 + z1) / 2.0], [26.0, 0.2, z1 - z0 - 1.0], SEA, collide=False, material="glass",
              alpha=0.55)
        far = side * 26.6
        b.box([-160.0, 56.7, far], [29.6, 2.6, 1.8], ROCKS[0])
        b.box([-160.0, 58.2, far], [30.2, 0.5, 2.4], SAND, studs=True)
        for x in (-173.4, -146.6):
            b.box([x, 56.7, (z0 + z1) / 2.0], [1.8, 2.6, z1 - z0], ROCKS[0])
            b.box([x, 58.2, (z0 + z1) / 2.0], [2.4, 0.5, z1 - z0 - 0.4], SAND, studs=True)
        for k in range(3):
            b.cyl([-167.0 + k * 7.0, 57.0, side * (18.0 + (k % 2) * 3.4)], [3.6, 2.0, 3.6], (ROSE, SUN, MINT)[k],
                  studs=True)
        b.rig("jd_koi", -160.0, 57.1, side * 20.2, w=22.0, d=8.0, n=5, seed=side * 3.0)
        b.rig("jd_anemone", -170.0, 56.0, side * 22.0, s=1.5, c=HOT if side > 0 else ORANGE, seed=side)
        b.rig("jd_anemone", -151.0, 56.0, side * 23.0, s=1.3, c=VIOLET, seed=side * 2.0)
    # a lamp at each corner of the deck, a little moon in every one
    for x, z in ((-168.0, -15.4), (-168.0, 15.4), (-150.0, -8.6), (-150.0, 8.6)):
        _lamp(b, x, y - (1.4 if abs(z) > 14.0 else 0.0), z, 7.5)
    # ---- the jetty
    c.deck(-151.0, -130.0, -6.0, 6.0, y, colour=DRIFT, trim=DRIFT_DARK, skip=("x0",))
    for k in range(11):
        b.box([-150.0 + k * 1.92, y + 0.03, 0.0], [0.9, 0.06, 11.6], DRIFT_DARK if k % 2 else "#e8c8a4", collide=False,
              studs=True)
    for x in (-146.0, -138.5, -131.4):
        for z in (-6.6, 6.6):
            b.cyl([x, y - 3.0, z], [1.5, 12.0, 1.5], DRIFT_DARK)
            b.cyl([x, y + 3.2, z], [1.9, 0.5, 1.9], PEARL, collide=False)
        b.box([x, y - 3.2, 0.0], [1.0, 1.0, 13.0], DRIFT_DARK)
    for z in (-6.6, 6.6):
        b.box([-142.25, y + 2.2, z], [7.0, 0.35, 0.35], CREAM, collide=False)
        b.box([-134.95, y + 2.2, z], [6.6, 0.35, 0.35], CREAM, collide=False)
    # its end: a coral either side to leap between, and what to do about it
    for z, tint in ((-5.4, HOT), (5.4, ORANGE)):
        b.box([-131.2, y + 0.5, z], [1.6, 1.0, 1.2], ROCKS[0])
        _staghorn(b, -131.2, y + 1.0, z, 0.8, tint, rng)
    b.box([-133.6, y + 2.3, 5.5], [0.5, 4.6, 0.5], DRIFT_DARK)
    _sign(b, -133.9, y + 5.4, 5.0, "LEAP FOR THE MOON", 5.6, 1.9, "x-", INK, "#9af8ff")
    b.box([-131.3, y + 0.05, 0.0], [2.0, 0.1, 8.0], CYAN, collide=False, material="neon", alpha=0.7)
    # the signpost where the jetty starts, the buoy, and who looks after it all
    b.box([-149.4, y + 3.6, -12.4], [0.7, 7.2, 0.7], DRIFT_DARK)
    for k, (text, face, ink) in enumerate((("THE CROWN  UP", "x-", SUN), ("THE SEA  DOWN", "x-", CYAN),
                                           ("THE OTHER SEA  UP UP", "x-", LILAC))):
        _sign(b, -149.9, y + 6.4 - k * 1.45, -12.4 + (k % 2) * 0.7 - 0.35, text, 6.2, 1.25, face, INK, ink)
    b.rig("jd_diver", -149.0, y, 11.2, yaw=-2.2, job="wave")
    b.rig("jd_crab", -160.0, 58.5, 26.6, a_p=[-172.0, 58.5, 26.6], b_p=[-148.0, 58.5, 26.6], shell="teapot")
    b.rig("jd_crab", -160.0, 58.5, -26.6, a_p=[-148.0, 58.5, -26.6], b_p=[-172.0, 58.5, -26.6], shell="house")
    b.rig("jd_buoy", -142.0, 55.0, 17.0)
    b.rig("jd_chain", -183.0, 63.0, -18.0, q=[-150.0, 206.0, -60.0], n=40)
    c.node(-154.5, y, 0.0)
    c.node(-141.0, y, 0.0)


def _lamp(b: ArenaArea, x: float, y: float, z: float, h: float = 7.0, post: str = LILAC) -> None:
    """A lamp: a post with a crook, and a small moon jelly in no hurry under it."""
    b.box([x, y + h / 2.0, z], [0.6, h, 0.6], post)
    b.box([x, y + 0.3, z], [1.4, 0.6, 1.4], ROCKS[0])
    b.box([x, y + h + 0.2, z], [2.0, 0.4, 2.0], post)
    b.box([x, y + h - 0.25, z], [1.2, 0.5, 1.2], "#e8fbff", collide=False, material="neon")
    b.rig("jd_lamp", x, y + h + 1.7, z, r=1.0, seed=round((x * 0.37 + z * 0.61) % 7.0, 2))


# =============================================================== polyp point
def _point(c: Course, rng: random.Random) -> None:
    """Polyp Point: where the moons set you down, and the stop for the Carousel
    Current -- a shelter, a timetable, somebody waiting -- hung from a jelly by
    four ribbons."""
    b, y = c.b, 66.0
    x0, x1, z0, z1 = -87.0, -63.0, -78.0, -57.0
    c.deck(x0, x1, z0, z1, y, colour=SAND, trim=HOT, under=False)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    _under(b, cx, y - DECK_T, cz, 11.0, 22.0, rng, glow=HOT)
    # the paving: a rose of tiles where you land, a lit kerb to queue behind
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) in (1, 3):
                b.box([-78.0 + i * 2.6, y + 0.03, -65.5 + j * 2.6], [2.4, 0.06, 2.4], ROSE if abs(i) + abs(j) == 1 else LILAC,
                      collide=False, studs=True)
    b.box([cx, y + 0.04, z0 + 1.0], [x1 - x0 - 2.0, 0.08, 0.7], SUN, collide=False, material="neon")
    _trail(b, ((-73.2, -70.2), (-67.6, -75.6)), y, rng, (ROSE, MINT, LILAC, CYAN), lanes=3, gaps=0.1)
    # the shelter: a bench under two plates of table coral
    for z in (-75.0, -70.0):
        b.box([-85.6, y + 4.2, z], [0.7, 8.4, 0.7], VIOLET)
    b.box([-84.6, y + 8.6, -72.5], [5.0, 0.5, 8.4], HOT, studs=True)
    b.box([-84.9, y + 9.3, -72.5], [3.4, 0.4, 6.0], ROSE, studs=True)
    b.box([-85.9, y + 4.4, -72.5], [0.3, 5.6, 4.4], CYAN, material="glass", alpha=0.4)
    b.box([-84.6, y + 0.9, -72.5], [1.8, 1.8, 5.6], ORANGE, studs=True)
    _sign(b, -82.2, y + 7.8, -72.5, "CAROUSEL CURRENT", 6.4, 1.3, "x+", INK, SUN)
    b.box([-85.69, y + 5.0, -72.5], [2.8, 2.8, 0.1], CREAM, collide=False, r=[0.0, math.pi / 2.0, 0.0], decal="jd_times")
    b.rig("jd_shrimp", -84.4, y + 1.8, -73.6, yaw=math.pi / 2.0, seed=1.0)
    b.rig("jd_shrimp", -84.4, y + 1.8, -71.4, yaw=math.pi / 2.0, seed=4.0)
    # polyps along the open sides that shut as you come by, coral in the corners
    for k in range(5):
        b.rig("jd_polyps", -84.0 + k * 4.4, y, z1 - 1.5, seed=k, c=CORALS[k])
        b.box([-84.0 + k * 4.4, y + 0.35, z1 - 1.5], [3.0, 0.7, 1.8], ROCKS[0])
    for k in range(3):
        b.rig("jd_polyps", x1 - 1.6, y, -74.0 + k * 5.2, seed=k + 9.0, c=CORALS[k + 3], yaw=math.pi / 2.0)
        b.box([x1 - 1.6, y + 0.35, -74.0 + k * 5.2], [1.8, 0.7, 3.0], ROCKS[0])
    _staghorn(b, -85.0, y, -59.6, 1.05, MINT, rng)
    _brain(b, -65.6, y, -60.0, 0.7, ORANGE)
    b.rig("jd_porter", cx, y + 27.0, cz, r=9.0, pal=1, ties=[b.at(x, y - 0.3, z) for x in (x0 + 0.6, x1 - 0.6)
                                                             for z in (z0 + 0.6, z1 - 0.6)])
    c.power(-68.0, y, -62.5)


# ========================================================= staghorn heights
PASTELS = ("#ff9ab8", "#ffc08a", "#ffe08a", "#a8f0c8", "#9adcff", "#c8b0ff")


def _heights(c: Course, rng: random.Random) -> None:
    """Staghorn Heights: six storeys of flats grown out of a coral, every polyp
    at home and nobody's curtains drawn, balconies, washing, somebody's snail on
    the sill -- and the roof garden on top.  You go past all of it on the
    current."""
    b = c.b
    x, z = HEIGHTS
    base, storey, half = 46.8, 40.0 / 6.0, 7.2
    _under(b, x, base - 1.2, z, 11.6, 34.0, rng, glow=ORANGE, hang=9)
    _disc(b, x, base, z, 11.6, 1.2, MOSS, studs=True)
    for k in range(7):
        a = 0.5 + k * 0.9
        gx, gz = x + math.cos(a) * 9.8, z + math.sin(a) * 9.8
        if k % 2:
            _tubes(b, gx, base, gz, 0.55, CORALS[k % 7], rng, n=4)
        else:
            _brain(b, gx, base, gz, 0.5, CORALS[(k + 2) % 7])
    looks = ("jd_flat1", "jd_flat2", "jd_flat3", "jd_flat4", "jd_flat5", "jd_flat6")
    count = 0
    for k in range(6):
        y0 = base + k * storey
        b.box([x, y0 + (storey - 0.7) / 2.0, z], [half * 2.0, storey - 0.7, half * 2.0], PASTELS[k])
        b.box([x, y0 + storey - 0.35, z], [half * 2.0 + 1.0, 0.7, half * 2.0 + 1.0], CREAM)
        for f, face in enumerate(("z+", "x+", "z-", "x-")):
            balcony = k > 0 and (k + f) % 2 == 0
            for side in (-1.0, 1.0):
                u, v = side * 3.5, y0 + 3.2
                _on(b, face, x, z, half, u, v, 4.0, 4.0, 0.24, CREAM, collide=False)
                _on(b, face, x, z, half, u, v, 3.2, 3.2, 0.34, "#ffe8b0", collide=False, decal=looks[count % 6])
                count += 1
                if not balcony:
                    _on(b, face, x, z, half, u, y0 + 1.0, 4.2, 0.5, 1.0, ROCKS[0], collide=False)
                    _on(b, face, x, z, half, u, y0 + 1.5, 3.4, 0.7, 0.6, rng.choice(CORALS), off=0.2, collide=False)
            if balcony:
                _on(b, face, x, z, half, 0.0, y0 + 0.75, 11.6, 0.5, 2.7, CREAM, collide=False)
                rail = rng.choice(CORALS)
                for u, w in ((-4.3, 2.6), (-1.45, 2.5), (1.45, 2.5), (4.3, 2.6)):
                    _on(b, face, x, z, half, u, y0 + 1.75, w, 0.4, 0.3, rail, off=2.35, collide=False)
                for u in (-5.6, -2.85, 0.0, 2.85, 5.6):
                    _on(b, face, x, z, half, u, y0 + 1.45, 0.42, 1.0, 0.36, CREAM, off=2.32, collide=False)
                # somebody's plant, somebody's washing
                _on(b, face, x, z, half, -4.8, y0 + 1.6, 1.1, 1.2, 1.1, ORANGE, off=0.6, collide=False)
                _on(b, face, x, z, half, -4.8, y0 + 2.9, 0.7, 1.4, 0.7, MINT, off=0.8, collide=False)
        # the coral it all grew out of, breaking out at the corners
        for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if (k + (sx > 0) + (sz > 0) * 2) % 3 == 0:
                continue
            along = rng.random() < 0.5
            h, out = y0 + rng.uniform(1.6, 3.4), rng.uniform(2.0, 2.8)
            dx, dz = (sx, 0) if along else (0, sz)
            bx, bz = x + sx * (half - 0.5) + dx * (0.5 + out / 2.0), z + sz * (half - 0.5) + dz * (0.5 + out / 2.0)
            b.box([bx, h, bz], [1.0 + abs(dx) * (out - 1.0), 1.0, 1.0 + abs(dz) * (out - 1.0)], HOT)
            ex, ez = bx + dx * (out / 2.0 - 0.5), bz + dz * (out / 2.0 - 0.5)
            up = rng.uniform(1.6, 2.8)
            b.box([ex, h + 0.5 + up / 2.0, ez], [0.92, up, 0.92], HOT)
            b.box([ex, h + 0.8 + up, ez], [0.62, 0.6, 0.62], PEARL, collide=False, material="neon")
    # the front door, facing the Point, and the name over it
    _on(b, "z+", x, z, half, 0.0, base + 2.4, 2.6, 4.8, 0.5, "#2a6a8a", collide=False, decal="jd_door")
    letters(b, x, base + 1.0 * storey + 2.9, z + half + 0.3, "STAGHORN", 1.9, INK, SUN, facing="z+", depth=0.4)
    letters(b, x, base + 2.0 * storey + 1.5, z + half + 2.75, "HEIGHTS", 1.6, INK, SUN, facing="z+", depth=0.4)
    b.rig("jd_washing", x + 7.6, base + 3 * storey + 4.6, z + 3.0, q=[x + 7.6, base + 3 * storey + 4.6, z - 5.0], legs=8)
    b.rig("jd_washing", x - 4.0, base + 1 * storey + 4.4, z - 7.9, q=[x + 4.6, base + 1 * storey + 4.4, z - 7.9], legs=4)
    b.rig("jd_landlord", x - 7.2, base + 4 * storey + 1.2, z + 2.0, yaw=-math.pi / 2.0)
    # ---- the roof
    y = 88.0
    _round_deck(b, x, y, z, 13.0, SAND, MINT, inlay=LILAC)
    for dx, dz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        b.box([x + dx * 8.4, y - 2.4, z + dz * 8.4], [1.6, 2.4, 1.6], HOT)
    # a kerb round it, open where the bells are
    for a, e, h in ROUND:
        for side in (-1.0, 1.0):
            if side > 0 and abs((a + e) / 2.0) < 0.4:
                continue
            b.box([x + side * (h * 13.0 - 0.5), y + 0.5, z + (a + e) / 2.0 * 13.0], [0.8, 1.0, (e - a) * 13.0 - 0.06], ROSE,
                  studs=True)
    for side in (-1.0, 1.0):
        b.box([x, y + 0.5, z + side * 12.6], [2.0 * 0.44 * 13.0 - 1.9, 1.0, 0.7], ROSE, studs=True)
    _trail(b, ((x + 4.6, z - 0.2), (x + 11.6, z - 1.0)), y, rng, (ROSE, MINT, LILAC, SUN), lanes=3, gaps=0.1)
    # the hot tub, its regulars, the parasol and whoever is under it, the aerials
    b.box([x - 3.5, y + 1.0, z - 9.0], [6.4, 2.0, 4.6], ORANGE)
    b.box([x - 3.5, y + 2.06, z - 9.0], [5.4, 0.12, 3.6], CYAN, collide=False, material="neon", alpha=0.85)
    b.rig("jd_tub", x - 3.5, y + 2.1, z - 9.0)
    b.box([x - 5.0, y + 3.4, z + 8.6], [0.4, 6.8, 0.4], CREAM)
    for k in range(4):
        b.box([x - 5.0, y + 6.9 + k * 0.45, z + 8.6], [6.0 - k * 1.5, 0.45, 6.0 - k * 1.5], HOT if k % 2 else CREAM)
    b.box([x - 2.4, y + 0.6, z + 8.8], [1.8, 0.5, 4.6], CYAN, studs=True)
    b.box([x - 2.4, y + 1.4, z + 10.6], [1.8, 1.4, 0.5], CYAN)
    b.rig("jd_diver", x - 2.4, y + 0.85, z + 8.4, yaw=math.pi, job="doze")
    b.box([x + 3.6, y + 2.4, z - 10.0], [0.5, 4.8, 0.5], STEEL, material="metal")
    _fan(b, x + 3.6, y + 3.4, z - 10.0, 4.4, 4.4, "z+")
    b.box([x - 9.6, y + 1.7, z + 1.6], [2.6, 3.4, 2.6], PASTELS[0])
    b.box([x - 9.6, y + 3.55, z + 1.6], [3.0, 0.3, 3.0], CREAM)
    b.rig("jd_bubbles", x - 9.6, y + 3.8, z + 1.6, h=26.0, n=9, w=1.0)
    _sign(b, x + 1.2, y + 3.2, z + 11.6, "NO DIVING (go on then)", 6.4, 1.5, "z-", CREAM, HOT)
    b.box([x - 0.6, y + 1.3, z + 11.6], [0.35, 2.6, 0.35], DRIFT_DARK)
    b.box([x + 3.0, y + 1.3, z + 11.6], [0.35, 2.6, 0.35], DRIFT_DARK)
    b.rig("jd_lights", x - 9.4, y + 6.0, z - 8.0, q=[x + 8.6, y + 6.0, z - 8.6], n=13)
    for lx, lz in ((x - 9.4, z - 8.0), (x + 8.6, z - 8.6)):
        b.box([lx, y + 3.0, lz], [0.4, 6.0, 0.4], LILAC)
    b.rig("jd_bag", x - 24.0, y + 11.0, z - 14.0)


# =============================================================== the bells
BELLS = ((-35.0, 84.0, -106.5), (-10.0, 82.0, -112.5), (15.0, 82.0, -115.5), (40.0, 82.5, -117.0), (65.0, 82.0, -118.0))


def _bells(c: Course) -> None:
    """Five jellies to cross on, each with a drift of its own: one that only
    breathes, one that wanders, one that goes up and down, one that wanders the
    other way, and an old one by the wreck.  Over the third hangs the **golden
    moon**: out of anybody's way, unless you catch the bounce at its very top and
    steer for it."""
    b = c.b
    (ax, ay, az), (bx, by, bz), (cx, cy, cz), (dx, dy, dz), (ex, ey, ez) = BELLS
    kw = dict(size=(10.0, 10.0), thick=2.4, line=False, look="jd_bell", bounce=46.0, twist={"bounce": 54.0})
    bells = [c.mover([(ax - 1.5, ay, az), (ax + 1.5, ay, az)], speed=1.6, dwell=0.5, bob=1.0, bob_every=4.0, note=0, **kw),
             c.mover([(bx, by, bz - 4.0), (bx, by, bz + 4.0)], speed=4.0, dwell=0.7, bob=0.8, bob_every=3.6, note=1, **kw),
             c.mover([(cx, cy - 3.0, cz), (cx, cy + 4.0, cz)], speed=3.6, dwell=0.8, note=2, **kw),
             c.mover([(dx, dy, dz + 4.0), (dx, dy, dz - 4.0)], speed=4.0, dwell=0.7, bob=0.8, bob_every=3.6, note=3, **kw),
             c.mover([(ex - 2.0, ey, ez), (ex + 2.0, ey, ez)], speed=1.6, dwell=0.5, bob=1.2, bob_every=4.4, note=4, **kw)]
    c.node(-52.6, 88.0, -103.0, JUMP)
    for m in bells:
        c.ride(m, how=JUMP)
    c.orbs((cx, 96.0, -106.0), [(cx + 1.0, 105.5, -103.0), (cx + 28.0, 106.0, -104.0), (cx + 54.0, 102.0, -110.0)],
           (92.0, 78.0, -119.0), r=2.4, speed=30.0, line=False, look="jd_golden", twist={"haste": 1.25})
    for k in range(3):
        b.rig("jd_notes", BELLS[k * 2][0], 88.0, BELLS[k * 2][2], seed=k * 2.0)


# =============================================================== the wreck
Z0, Z1 = -112.0, -14.0               # her torn bow, her stern
DECK = 93.4                          # her upper deck
FLOOR = 78.0
PORTS = (-104.5, -94.0, -76.0, -65.5, -55.0, -42.5, -34.0, -25.5)
FRAMES = (-111.0, -99.2, -88.5, -80.2, -50.9, -46.8, -38.2, -29.8, -21.6)


def _wreck(c: Course, rng: random.Random) -> None:
    """The *Unsinkable II*, held up by four jellies who are getting tired: her
    bow torn open like a tin, so you run straight in -- the torpedo room, the
    control room with her captain still at the periscope, the engine room ankle
    deep -- and out of the hatch on a burst pipe, to her upper deck."""
    b, x = c.b, WRECK
    long, mid = Z1 - Z0, (Z0 + Z1) / 2.0
    # ---- the shelf at her bow, where the bells set you down
    y = FLOOR
    _step(b, 86.0, 101.0, -127.0, -112.4, y, 74.6, cap=SAND, rock=ROCKS[1], skip=("x1",))
    _step(b, 101.0, 127.0, -129.0, -112.4, y, 74.6, cap=SAND, rock=ROCKS[1], skip=("x0",))
    _under(b, 107.0, 74.6, -120.0, 11.0, 26.0, rng, first=1)
    _garden(b, 113.0, 126.6, -128.6, -122.6, y, rng, 5, size=0.8)
    _staghorn(b, 88.4, y, -125.0, 0.8, ORANGE, rng)
    _lamp(b, 99.0, y, -113.8, 7.0)
    _trail(b, ((88.0, -119.0), (106.0, -119.4), (112.0, -112.6)), y, rng, (ROSE, PEARL, MOSS, LILAC, "#ffb4d4"), lanes=4, gaps=0.16)
    # her anchor, where it was dropped, and the luggage of people who are not coming back for it
    b.box([94.4, y + 0.6, -114.6], [9.0, 1.2, 1.3], RUST, material="metal")
    b.box([89.9, y + 0.7, -114.6], [1.4, 1.4, 7.4], RUST, material="metal")
    for side in (-1.0, 1.0):
        b.box([91.3, y + 0.9, -114.6 + side * 3.5], [3.0, 1.3, 1.2], RUST, material="metal")
        b.box([93.0, y + 1.2, -114.6 + side * 3.5], [1.0, 1.9, 2.0], HULL_DARK)
    b.box([97.6, y + 0.9, -114.6], [0.9, 1.7, 4.4], "#8a5a3a", material="metal")
    b.add("torus", [99.0, y + 1.1, -114.6], [2.2, 2.2, 2.2], STEEL, material="metal", collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    for k in range(5):
        b.box([90.6 + k * 1.7, y + 1.36, -114.7 + 0.3 * (k % 2)], [0.5, 0.34, 0.5], CORALS[k % 7], collide=False)
    for px, pz, h, w, d, colour in ((120.6, -117.0, 0.0, 3.4, 1.6, HULL_DARK), (120.9, -117.1, 2.2, 2.8, 1.4, "#3a8ac8"),
                                    (123.6, -116.6, 0.0, 2.4, 1.5, SUN), (118.2, -116.2, 0.0, 1.6, 2.6, MINT), (123.5, -116.7, 1.9, 1.6, 1.1, ROSE)):
        t = 2.2 if w > 2.0 else 1.9
        b.box([px, y + h + t / 2.0, pz], [w, t, d], colour)
        b.box([px, y + h + t / 2.0, pz], [0.34, t + 0.06, d + 0.1], DRIFT_DARK, collide=False)
        b.box([px, y + h + t + 0.16, pz], [w * 0.34, 0.3, 0.3], INK, collide=False)
    b.box([120.6, y + 1.1, -117.86], [2.6, 1.3, 0.12], SUN, r=[0.0, math.pi, 0.0], collide=False, decal="jd_label")
    _sign(b, 119.4, y + 4.9, -113.2, "VISITS DAILY  BRING A TOWEL", 6.6, 1.5, "z-", CREAM, HULL_DARK, solid=True)
    for px in (116.9, 121.9):
        b.box([px, y + 2.9, -112.9], [0.4, 5.8, 0.3], DRIFT_DARK)
    _sign(b, 92.0, y + 3.4, -126.2, "MIND THE STEP (DOWN: 138 FT)", 8.0, 1.6, "z+", CREAM, HULL_DARK, solid=True)
    for px in (89.2, 94.8):
        b.box([px, y + 1.6, -126.5], [0.4, 3.2, 0.4], DRIFT_DARK)
    # ---- her hull, from the keel up
    b.box([x, y - 0.6, mid], [22.0, 1.2, long], PLATE, material="metal")
    b.box([x, y - 2.0, mid + 1.0], [19.0, 1.6, long - 4.0], HULL_DARK)
    b.box([x, y - 3.8, mid + 1.5], [14.0, 2.0, long - 9.0], HULL)
    b.box([x, y - 5.6, mid + 2.0], [6.0, 1.6, long - 16.0], HULL_DARK)
    for side in (-1.0, 1.0):
        wx = x + side * 10.25
        b.box([wx, y + 2.1, mid], [1.5, 4.2, long], HULL)
        b.box([wx, y + 10.7, mid], [1.5, 5.0, long], HULL)
        b.box([x + side * 11.7, y + 2.3, mid + 0.5], [1.4, 3.0, long - 5.0], HULL_DARK)
        b.box([x + side * 11.7, y + 10.2, mid + 0.5], [1.4, 3.0, long - 5.0], HULL_DARK)
        # the band with the portholes in it, cream
        edges = [Z0] + [v for p in PORTS for v in (p - 2.0, p + 2.0)] + [Z1]
        for a, e in zip(edges[::2], edges[1::2]):
            b.box([wx, y + 6.2, (a + e) / 2.0], [1.5, 4.0, e - a], CREAM)
        for p in PORTS:
            b.box([wx, y + 6.2, p], [0.4, 4.0, 4.0], "#bff4ff", material="glass", alpha=0.3)
            _sticker(b, x + side * 11.04, y + 6.2, p, 5.0, 5.0, "jd_port", "x+" if side > 0 else "x-")
            _sticker(b, x + side * 9.46, y + 6.2, p, 5.0, 5.0, "jd_port", "x-" if side > 0 else "x+")
        # rivets, a run of them along each seam
        for k in range(24):
            for v in (1.4, 3.2, 9.3, 11.1):
                b.box([x + side * 12.46, y + v, Z0 + 5.0 + k * 3.9], [0.14, 0.4, 0.4], RUST, collide=False)
    # the lid of her, the casing on it, the hatch through both
    hz0, hz1 = -40.0, -28.0
    for cy, half, t, colour in ((y + 14.0 - 0.4, 11.0, 0.8, HULL), (DECK - 0.7, 8.6, 1.4, DRIFT)):
        b.box([x, cy, (Z0 + 4.0 + hz0) / 2.0 if half < 10 else (Z0 + hz0) / 2.0],
              [half * 2.0, t, hz0 - Z0 - (4.0 if half < 10 else 0.0)], colour, studs=half < 10)
        b.box([x, cy, (hz1 + Z1) / 2.0], [half * 2.0, t, Z1 - hz1], colour, studs=half < 10)
        for side in (-1.0, 1.0):
            b.box([x + side * (half + 5.0) / 2.0, cy, (hz0 + hz1) / 2.0], [half - 5.0, t, hz1 - hz0], colour,
                  studs=half < 10)
    for k in range(26):
        pz = Z0 + 5.6 + k * 3.7
        if hz0 - 1.4 < pz < hz1 + 1.4 or pz > Z1 - 1.0:
            continue
        b.box([x, DECK + 0.02, pz], [16.8, 0.04, 0.3], DRIFT_DARK, collide=False)
    # round the hatch: a coaming to see it by, the lid thrown back
    for side in (-1.0, 1.0):
        b.box([x + side * 5.4, DECK + 0.4, (hz0 + hz1) / 2.0], [0.8, 0.8, hz1 - hz0 + 1.6], BRASS, material="metal")
    b.box([x, DECK + 0.4, hz0 - 0.4], [10.0, 0.8, 0.8], BRASS, material="metal")
    b.box([x - 6.6, DECK + 5.4, (hz0 + hz1) / 2.0], [0.7, 9.0, 10.0], HULL_DARK)
    b.box([x - 6.2, DECK + 5.4, (hz0 + hz1) / 2.0], [0.12, 7.0, 8.0], BRASS, collide=False, material="metal")
    # her torn bow: plates bent back, frames bared, cables
    for k in range(9):
        u = -9.0 + k * 2.25
        up = 1.6 + (k * 37 % 5) * 0.7
        b.box([x + u, y + 14.0 + up * 0.36, Z0 - 0.4], [1.9, up + 1.4, 0.7], HULL if k % 2 else HULL_DARK, collide=False,
              r=[-0.5 - 0.1 * (k % 3), 0.0, 0.07 * (k % 3 - 1)])
    for side in (-1.0, 1.0):
        for k in range(4):
            v = 2.0 + k * 3.2
            b.box([x + side * (11.4 + 0.2 * k), y + v, Z0 - 0.9], [0.7, 2.6, 2.6 + (k % 2) * 1.2],
                  HULL if k % 2 else HULL_DARK, collide=False, r=[0.0, side * (0.5 + 0.12 * k), 0.0])
        b.rig("jd_cable", x + side * 7.4, y + 12.8, Z0 + 1.0, l=5.0, seed=side)
    for z in FRAMES:
        for side in (-1.0, 1.0):
            b.box([x + side * 9.15, y + 6.4, z], [0.7, 12.8, 0.9], BRASS if z > -82.0 else RUST, material="metal")
        b.box([x, y + 12.9, z], [17.6, 0.6, 0.9], BRASS if z > -82.0 else RUST, material="metal")
    # the bulkheads, a door in each to run through
    for z in (-82.0, -49.0):
        for side in (-1.0, 1.0):
            b.box([x + side * 6.5, y + 6.6, z], [6.0, 13.2, 1.2], CABIN)
            b.box([x + side * 3.35, y + 4.9, z], [0.5, 9.8, 1.6], BRASS, material="metal")
        b.box([x, y + 11.6, z], [7.0, 3.2, 1.2], CABIN)
        b.box([x, y + 10.0, z], [7.2, 0.4, 1.6], BRASS, material="metal")
        b.box([x - 4.4, y + 4.9, z + 3.9], [0.5, 9.0, 6.4], PLATE, material="metal")
        b.box([x - 4.4, y + 6.9, z + 3.9], [0.62, 2.5, 2.5], "#bff4ff", collide=False, material="neon", alpha=0.5)
        for side, face in ((-1.0, "x-"), (1.0, "x+")):
            _sticker(b, x - 4.4 + side * 0.36, y + 6.9, z + 3.9, 3.6, 3.6, "jd_port", face)
            b.add("torus", [x - 4.4 + side * 0.55, y + 2.9, z + 3.9], [2.3, 2.3, 2.3], HOT, collide=False, r=[0.0, 0.0, math.pi / 2.0])
            b.box([x - 4.4 + side * 0.4, y + 2.9, z + 3.9], [0.5, 0.5, 0.5], BRASS, collide=False, material="metal")
            b.box([x - 4.4 + side * 0.5, y + 2.9, z + 3.9], [0.16, 0.24, 2.0], HOT, collide=False)
            b.box([x - 4.4 + side * 0.5, y + 2.9, z + 3.9], [0.17, 2.0, 0.24], HOT, collide=False)
            for v in (0.9, 4.8, 9.0):
                for u in (1.1, 6.7):
                    b.box([x - 4.4 + side * 0.28, y + v, z + u], [0.14, 0.4, 0.4], RUST, collide=False)
        for v in (1.8, 8.2):
            b.box([x - 4.1, y + v, z + 0.85], [1.5, 0.9, 0.7], BRASS, material="metal")
    # what hangs on them, either side of the door
    for z, face, decals in ((-82.0, "z-", ("jd_chart", "jd_poster")), (-82.0, "z+", ("jd_order", "jd_roger")),
                            (-49.0, "z-", ("jd_dials", "jd_clocks")), (-49.0, "z+", ("jd_poster", "jd_times"))):
        for side, decal in zip((-1.0, 1.0), decals):
            oz = OUT[face][1]
            b.box([x + side * 6.5, y + 6.9, z + oz * 0.66], [3.9, 3.9, 0.12], BRASS, r=[0.0, TURN[face], 0.0], material="metal")
            b.box([x + side * 6.5, y + 6.9, z + oz * 0.76], [3.4, 3.4, 0.14], CREAM, r=[0.0, TURN[face], 0.0], decal=decal)
            b.box([x + side * 6.5, y + 1.0, z + oz * 0.64], [5.9, 2.0, 0.16], PLATE, material="metal")
            b.box([x + side * 6.5, y + 2.15, z + oz * 0.64], [5.9, 0.3, 0.2], BRASS, material="metal")
    _sign(b, x, y + 11.6, -82.8, "CONTROL ROOM", 5.6, 1.3, "z-", INK, SUN)
    _sign(b, x, y + 11.6, -49.8, "ENGINE ROOM (WET)", 6.2, 1.3, "z-", INK, CYAN)
    _torpedoes(c, rng)
    _control(c, rng)
    _engine(c, rng)
    _topside(c, rng)


def _panel(b: ArenaArea, face: str, z: float, v: float, w: float, h: float, decal: str, side: float) -> None:
    b.box([WRECK + side * 9.38, FLOOR + v, z], [w, h, 0.16], CREAM, r=[0.0, TURN[face], 0.0], decal=decal)


def _torpedoes(c: Course, rng: random.Random) -> None:
    """The torpedo room, z -112 to -82: a rack down either side, each fish with
    a face on it, and the reef coming in at the front."""
    b, x, y = c.b, WRECK, FLOOR
    for side in (-1.0, 1.0):
        for k, v in enumerate((2.0, 5.0)):
            tx = x + side * (7.6 - 0.2 * k)
            colour = (SUN, HOT, CYAN, MINT)[(k + (side > 0) * 2) % 4]
            b.cyl([tx, y + v, -94.0], [2.2, 15.0, 2.2], colour, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.box([tx, y + v, -94.0], [1.5, 1.5, 15.0], colour)
            b.cone([tx, y + v, -102.4], [2.2, 1.9, 2.2], CREAM, r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
            for a in (0.0, math.pi / 2.0):
                b.box([tx, y + v, -87.2], [3.0 if a else 0.2, 0.2 if a else 3.0, 1.8], INK)
        for z in (-99.0, -89.0):
            b.box([x + side * 7.4, y + 3.4, z], [3.6, 0.5, 0.8], STEEL, material="metal")
            b.box([x + side * 7.4, y + 0.4, z], [3.6, 0.8, 0.8], STEEL, material="metal")
            b.box([x + side * 5.6, y + 3.4, z], [0.4, 6.8, 0.6], STEEL, material="metal")
        b.box([x + side * 6.55, y + 5.0, -94.0], [0.6, 0.6, 3.6], INK)
        _sign(b, x + side * 6.2, y + 5.0, -94.0, "NOT TODAY" if side < 0 else "OR TOMORROW", 4.6, 0.9,
              "x+" if side < 0 else "x-", CREAM, HULL_DARK, solid=True)
        _bush(b, x + side * 7.6, y, -108.6, 0.62, HOT if side < 0 else SUN, ORANGE, rng)
        b.rig("jd_anemone", x + side * 7.4, y, -105.2, s=1.0, c=MINT if side < 0 else VIOLET, seed=side)
        _panel(b, "x+" if side < 0 else "x-", -99.2 if side < 0 else -85.4, 10.6, 5.0, 3.0, "jd_poster", side)
    for z in (-105.0, -93.6):
        _hung(b, x, y + 11.6, z, 7.0, 0.8, 1.6)
    b.rig("jd_minnows", x, y + 9.4, -96.0, r=5.0, n=16)
    b.rig("jd_crab", x, y, -84.4, a_p=[x - 6.6, y, -84.4], b_p=[x - 3.4, y, -84.4], shell="tin")


def _control(c: Course, rng: random.Random) -> None:
    """The control room, z -81 to -50: CP2 under the lamps, the captain at the
    periscope (she comes round, they come round), the chart, the helm, a wall of
    clocks that are all right somewhere, and on its shelf a goldfish in an
    astronaut's helmet, full of water, looking out."""
    b, x, y = c.b, WRECK, FLOOR
    # the periscope, and who is on it
    px, pz = x + 5.8, -63.0
    b.box([px, y + 10.4, pz], [1.4, 5.0, 1.4], BRASS, material="metal")
    b.cyl([px, y + 0.15, pz], [5.6, 0.3, 5.6], PLATE, collide=False, material="metal")
    b.box([px, y + 3.4, pz], [0.9, 6.2, 0.9], STEEL, material="metal")
    b.rig("jd_captain", px, y + 0.3, pz)
    # the chart table, the lamp over it
    b.box([x - 7.2, y + 1.5, -70.0], [3.6, 3.0, 7.0], DRIFT_DARK)
    b.box([x - 7.2, y + 3.15, -70.0], [4.2, 0.3, 7.6], DRIFT)
    b.box([x - 7.2, y + 3.33, -70.0], [3.4, 0.06, 6.6], CREAM, collide=False)
    b.box([x - 7.2, y + 3.42, -70.0], [3.0, 3.0, 0.06], CREAM, r=[-math.pi / 2.0, 0.0, 0.0], collide=False, decal="jd_chart")
    b.box([x - 7.2, y + 11.2, -70.0], [0.2, 3.2, 0.2], INK, collide=False)
    b.box([x - 7.2, y + 9.4, -70.0], [2.4, 0.6, 2.4], HOT, collide=False)
    b.box([x - 7.2, y + 9.0, -70.0], [1.6, 0.3, 1.6], "#fff4c8", collide=False, material="neon")
    # the helm and the planes, at the end by the engine room
    for k, dz in enumerate((-56.0, -52.6)):
        b.box([x - 8.4, y + 1.6, dz], [1.6, 3.2, 1.6], PLATE, material="metal")
        b.rig("jd_wheel", x - 7.3, y + 4.4, dz, yaw=math.pi / 2.0, r=1.5, seed=k * 2.0)
        b.box([x - 8.2, y + 4.4, dz], [1.6, 0.5, 0.5], BRASS, material="metal")
    # dials, clocks, pipes, valves
    for z, v, w, h, d, side in ((-70.7, 6.4, 5.8, 4.4, "jd_dials", -1.0), (-60.2, 6.6, 5.8, 4.4, "jd_clocks", -1.0),
                                (-70.7, 6.4, 5.8, 4.4, "jd_radio", 1.0), (-60.2, 6.6, 5.4, 4.0, "jd_order", 1.0)):
        _panel(b, "x+" if side < 0 else "x-", z, v, w, h, d, side)
    for side in (-1.0, 1.0):
        b.cyl([x + side * 8.7, y + 12.0, -65.5], [0.7, 30.0, 0.7], HOT, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([x + side * 7.8, y + 12.3, -65.5], [0.5, 30.0, 0.5], CYAN, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for z in (-78.0, -66.5, -57.6):
            b.add("torus", [x + side * 8.0, y + 11.3, z], [1.7, 1.7, 1.7], RUST, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.box([x + 8.0, y + 1.2, -75.8], [2.8, 2.4, 5.6], PLATE, material="metal")
    b.box([x + 8.0, y + 2.5, -75.8], [2.5, 0.2, 5.2], INK, collide=False)
    for k in range(10):
        b.box([x + 7.4 + (k % 2) * 1.2, y + 2.68, -78.0 + (k // 2) * 1.1], [0.6, 0.18, 0.6], CORALS[k % 7], collide=False,
              material="neon")
    # the bunk, and the shelf with the goldfish
    b.box([x + 7.7, y + 1.0, -53.2], [3.2, 2.0, 6.6], DRIFT)
    b.box([x + 7.7, y + 2.2, -53.0], [3.0, 0.5, 5.6], HOT, studs=True)
    b.box([x + 7.7, y + 2.65, -55.6], [2.6, 0.5, 1.2], CREAM)
    b.box([x + 8.6, y + 6.0, -53.2], [1.6, 0.3, 4.0], DRIFT_DARK)
    b.rig("jd_goldfish", x + 8.0, y + 7.9, -53.2, yaw=-math.pi / 2.0)
    for z in (-70.6, -65.6, -55.4):
        _hung(b, x, y + 11.6, z, 6.0, 0.8, 1.6, "#ffd0e4")
    c.power(x + 0.0, y, -58.0)


def _engine(c: Course, rng: random.Random) -> None:
    """The engine room, z -48 to -20: six pistons still going (on what, nobody
    has asked), the sea round your ankles, and a pipe that bursts every few
    seconds under the open hatch."""
    b, x, y = c.b, WRECK, FLOOR
    b.box([x, y + 6.6, -19.4], [19.0, 13.2, 1.2], CABIN)
    b.box([x, y + 0.35, -34.2], [18.2, 0.1, 28.0], CYAN, collide=False, material="glass", alpha=0.4)
    for side in (-1.0, 1.0):
        b.box([x + side * 7.0, y + 1.7, -34.0], [3.6, 3.4, 25.0], PLATE, material="metal")
        b.box([x + side * 7.0, y + 3.6, -34.0], [4.0, 0.4, 25.4], BRASS, material="metal")
        for k in range(3):
            z = -42.0 + k * 8.0
            b.box([x + side * 7.0, y + 4.3, z], [3.0, 1.0, 4.4], HULL_DARK)
            b.rig("jd_piston", x + side * 7.0, y + 4.8, z, seed=k * 0.33 + (side > 0) * 0.5)
            b.box([x + side * 5.14, y + 1.9, z], [0.1, 1.8, 2.6], ORANGE, collide=False, material="neon")
            for q in (-0.8, 0.0, 0.8):
                b.box([x + side * 5.06, y + 1.9, z + q], [0.12, 2.0, 0.22], INK, collide=False)
        b.cyl([x + side * 8.6, y + 11.6, -34.0], [0.9, 28.0, 0.9], RUST, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _sign(b, x, y + 8.6, -20.2, "IF WET, SWIM", 7.0, 1.6, "z-", CREAM, HULL_DARK, solid=True)
    b.box([x, y + 4.4, -20.3], [2.4, 2.4, 0.5], CREAM)
    b.box([x, y + 4.4, -20.65], [1.5, 1.5, 0.4], HOT, collide=False, material="neon")
    _sign(b, x, y + 6.2, -20.2, "DO NOT PRESS", 4.0, 0.9, "z-", SUN, INK)
    b.rig("jd_crab", x, y, -21.8, a_p=[x - 3.0, y + 0.0, -21.8], b_p=[x + 3.0, y + 0.0, -21.8], shell="can")
    for z in (-44.4, -24.0):
        _hung(b, x, y + 11.6, z, 6.0, 0.8, 1.6, "#9af8ff")


def _topside(c: Course, rng: random.Random) -> None:
    """Her upper deck, the conning tower with her name on it, her washing, her
    stern and the plank."""
    b, x, y = c.b, WRECK, DECK
    # the tower
    b.box([x, y + 5.0, -72.0], [8.0, 10.0, 18.0], HULL)
    b.box([x, y + 10.5, -72.0], [9.0, 1.0, 19.0], HULL_DARK, studs=True)
    b.box([x, y + 12.6, -64.6], [8.0, 3.2, 0.8], HULL)
    b.box([x, y + 2.2, -82.2], [6.0, 4.4, 2.4], HULL_DARK)
    for side, face in ((-1.0, "x-"), (1.0, "x+")):
        b.box([x + side * 4.06, y + 5.6, -72.0], [0.12, 5.6, 17.0], CREAM, collide=False)
        letters(b, x + side * 4.12, y + 6.7, -72.0, "UNSINKABLE", 1.75, CREAM, HULL_DARK, facing=face, depth=0.12,
                pitch=1.62)
        letters(b, x + side * 4.12, y + 4.3, -72.0, "II (SO FAR)", 1.3, CREAM, INK, facing=face, depth=0.12, pitch=1.16)
        b.box([x + side * 3.9, y + 12.6, -72.0], [0.4, 3.2, 14.0], HULL)
        for k in range(4):
            b.box([x + side * 4.06, y + 9.2, -78.6 + k * 4.4], [0.16, 1.0, 2.0], "#fff0b0", collide=False, material="neon")
    for dx, h in ((-1.6, 9.0), (1.8, 6.4)):
        b.cyl([x + dx, y + 11.0 + h / 2.0, -72.0], [0.9, h, 0.9], STEEL, material="metal")
    b.rig("jd_scope", x - 1.6, y + 20.0, -72.0)
    b.rig("jd_flag", x + 1.8, y + 17.0, -72.0, w=5.0, h=3.0)
    b.box([x, y + 4.6, -99.0], [0.5, 9.2, 0.5], STEEL, material="metal")
    b.rig("jd_washing", x, y + 9.0, -99.0, q=[x, y + 9.6, -81.4], legs=6, johns=1)
    # rails either side, but where you go over the stern
    for side in (-1.0, 1.0):
        for k in range(15):
            pz = Z0 + 6.0 + k * 6.0
            b.box([x + side * 8.3, y + 1.4, pz], [0.4, 2.8, 0.4], CREAM)
        b.box([x + side * 8.3, y + 2.95, Z0 + 48.0], [0.5, 0.3, 84.6], CREAM)
    # what has grown on her
    for z, side in ((-104.0, 1), (-96.0, -1), (-88.0, 1), (-54.0, -1), (-47.0, 1)):
        _garden(b, x + side * 5.8 - 1.9, x + side * 5.8 + 1.9, z - 2.4, z + 2.4, y, rng, 2, size=0.62)
    for k in range(18):
        side = rng.choice((-1.0, 1.0))
        z, v = rng.uniform(Z0 + 4.0, Z1 - 6.0), rng.choice((FLOOR + 2.3, FLOOR + 10.2))
        s = rng.uniform(0.7, 1.5)
        b.box([x + side * (12.4 + s * 0.3), v + rng.uniform(-0.8, 0.8), z], [s * 0.6, s, s], rng.choice(CORALS), collide=False)
    # ---- her stern
    b.box([x, FLOOR + 5.6, -11.0], [17.0, 14.0, 6.0], HULL)
    b.box([x, FLOOR + 5.4, -6.4], [11.0, 9.6, 3.2], HULL_DARK)
    b.box([x, FLOOR + 5.2, -4.2], [5.0, 5.0, 1.2], BRASS, material="metal")
    b.rig("jd_prop", x, FLOOR + 5.2, -3.0, r=6.4)
    for side in (-1.0, 1.0):
        b.box([x + side * 13.0, FLOOR + 5.4, -11.0], [9.0, 0.9, 5.0], CREAM)
    b.box([x, FLOOR - 5.4, -10.4], [0.9, 8.0, 5.0], CREAM)
    # the plank, sprung on two struts, striped so that you see its end
    b.box([x, y - 0.35, -7.0], [6.0, 0.7, 14.0], CREAM, studs=True)
    for k in range(5):
        b.box([x, y + 0.03, -1.1 - k * 2.6], [5.6, 0.06, 1.1], HOT, collide=False)
    for side in (-1.0, 1.0):
        b.box([x + side * 2.2, y - 0.95, -8.5], [0.7, 0.5, 10.6], BRASS, material="metal")
    _sign(b, x + 7.0, y + 4.6, -15.0, "THE TRENCH", 5.6, 1.3, "z-", INK, CYAN, solid=True)
    _sign(b, x + 7.0, y + 3.1, -15.0, "do not feed the red ones", 5.6, 1.2, "z-", INK, HOT, solid=True)
    b.box([x + 7.0, y + 2.6, -14.7], [0.4, 5.2, 0.3], STEEL, material="metal")
    # two deckchairs, for the view; they have been reserved since she sank
    for k, pz in enumerate((-25.0, -21.4)):
        tint = (HOT, CYAN)[k]
        b.box([x - 5.4, y + 1.0, pz], [3.4, 0.36, 2.2], tint, studs=True)
        b.box([x - 3.8, y + 2.2, pz], [0.4, 2.8, 2.2], tint)
        b.box([x - 3.56, y + 2.9, pz], [0.1, 0.5, 2.2], CREAM, collide=False)
        for dx in (-1.5, 1.5):
            b.box([x - 5.4 + dx, y + 0.41, pz], [0.3, 0.82, 2.0], DRIFT_DARK)
    b.box([x - 5.2, y + 0.7, -23.2], [1.0, 1.4, 1.0], CREAM)
    b.box([x - 5.2, y + 1.7, -23.2], [0.4, 0.6, 0.4], SUN)
    b.box([x - 5.2, y + 3.6, -23.2], [0.24, 4.4, 0.24], CREAM)
    for k in range(3):
        b.box([x - 5.2, y + 5.9 + k * 0.4, -23.2], [5.6 - k * 1.6, 0.4, 5.6 - k * 1.6], CREAM if k % 2 else HOT)
    _sign(b, x - 7.9, y + 1.9, -23.2, "RESERVED", 3.0, 0.8, "x+", CREAM, HULL_DARK, solid=True)
    for side in (-1.0, 1.0):                             # lifebelts, for what they are worth
        for pz in (-50.0, -18.0):
            b.box([x + side * 8.16, y + 1.7, pz], [0.2, 2.5, 2.5], HULL_DARK)
            b.add("torus", [x + side * 8.0, y + 1.7, pz], [2.5, 2.5, 2.5], CREAM, collide=False, r=[0.0, 0.0, math.pi / 2.0])
            for dy, dz in ((0.96, 0.0), (-0.96, 0.0), (0.0, 0.96), (0.0, -0.96)):
                b.box([x + side * 8.0, y + 1.7 + dy, pz + dz], [0.62, 0.62, 0.62], HOT, collide=False)
    # four jellies with a strap round her each, who have been doing this a while
    for k, z in enumerate((-101.0, -86.0, -45.6, -19.0)):
        b.box([x, y + 0.08, z], [17.0, 0.16, 1.4], VIOLET, collide=False)
        b.box([x, FLOOR - 6.5, min(max(z, -101.0), -21.0)], [6.6, 0.3, 1.4], VIOLET, collide=False)
        for side in (-1.0, 1.0):
            b.box([x + side * 12.55, FLOOR + 6.2, z], [0.3, 11.6, 1.4], VIOLET, collide=False)
        b.rig("jd_porter", x, y + 24.0 + (k % 2) * 5.0, z, r=8.5, pal=(0, 2, 1, 4)[k], strain=1,
              ties=[b.at(x + s * 12.4, FLOOR + 12.0, z) for s in (-1.0, 1.0)])


def _line_wreck(c: Course) -> None:
    """The line from the shelf to the end of the plank."""
    x, y = WRECK, FLOOR
    c.node(92.0, y, -119.0)
    c.node(107.0, y, -119.5)
    c.node(x, y, -110.0)
    c.node(x, y, -84.5)
    c.node(x, y, -76.5)
    _arch(c, x, y, -76.5, "the wreck", "z-", r=4.4)
    c.node(x, y, -50.5)
    c.node(x, y, -43.5)
    c.spout(x, y, -34.0, rise=21.0, r=3.2, every=3.6, blows=1.7, look="jd_burst", twist={"rise": 26.0})
    c.node(x, DECK, -23.0)


# ============================================== the trench and what is under it
PIT = (100.0, 124.0, 2.0, 28.0)      # x0, x1, z0, z1 of the shaft
DEEP = -10.0                         # the floor of it, and of the Grotto
RINGS = tuple((112.0 + 5.4 * math.cos(-1.35 + k * 0.96), 81.0 - k * 11.6, 15.0 + 5.4 * math.sin(-1.35 + k * 0.96), 3.7)
              for k in range(8))
STINGS = ((112.0, 63.6, 15.0, 1.3, 7.0, 0.0, 4.6, 0.0), (112.0, 40.4, 15.0, 1.3, 0.0, 8.0, 5.2, 1.3),
          (112.0, 28.8, 15.0, 1.3, 6.0, 5.0, 4.8, 2.2), (112.0, 5.6, 15.0, 1.3, 7.0, -5.0, 5.0, 0.7))


WINDOWS = ((58.0, 68.0), (30.0, 40.0), (6.0, 16.0))      # of sea glass, in its west wall, z 8.5 to 20.5
# the basalt of the Grotto, lit from under by the water it stands in
LIT = ("#6af4ea", "#62ccff", "#84a0ff", "#a88cff", "#c884ff")


def _pipe(b: ArenaArea, x: float, z: float, r: float, y0: float, y1: float, rng: random.Random, cap: str = "", lit: str = "",
          gaps: Sequence[Tuple[float, float]] = (), **kw: Any) -> None:
    """A column of basalt from ``y0`` up to ``y1``, in lengths, the paler the
    nearer the moon; ``gaps``: where it lets a window through."""
    spans = [(y0, y1)]
    for g0, g1 in gaps:
        spans = [q for s0, s1 in spans for q in (((s0, min(s1, g0)), (max(s0, g1), s1)) if g0 < s1 and g1 > s0 else ((s0, s1),))]
    for s0, s1 in spans:
        if s1 - s0 < 1.2:
            continue
        y, k = s0, rng.randrange(2)
        while y < s1 - 0.01:
            t = rng.uniform(12.0, 21.0)
            if s1 - y - t < 6.0:
                t = s1 - y
            shade = 5 - int(min(5.0, max(0.0, (y + t + 34.0) / 21.0)))
            _hex(b, x, y, y + t, z, r * (1.0 if k % 2 else 0.955), ROCKS[shade], **kw)
            y += t
            k += 1
    if cap:
        _hex(b, x, y1, y1 + 0.35, z, r * 0.9, cap, **kw)
    if lit:
        top = y1 + (0.35 if cap else 0.0)
        _hex(b, x, top, top + 0.2, z, r * 0.56, lit, collide=False, material="neon")


def _sprig(b: ArenaArea, x: float, y: float, z: float, s: float, rng: random.Random) -> None:
    """One coral, whichever."""
    kind, colour = rng.randrange(5), rng.choice(CORALS)
    if kind == 0:
        _tubes(b, x, y, z, s * 0.85, colour, rng, n=4)
    elif kind == 1:
        _brain(b, x, y, z, s * 0.8, colour)
    elif kind == 2:
        _bush(b, x, y, z, s * 0.9, colour, rng.choice(CORALS), rng)
    elif kind == 3:
        _plates(b, x, y, z, s * 0.75, colour, rng)
    else:
        _staghorn(b, x, y, z, s, colour, rng)


def _mountain(b: ArenaArea, rng: random.Random) -> None:
    """The drowned mountain: basalt, in hundreds of six-sided columns, the way
    lava does it when it cools without being hurried.  High round the Trench,
    a terraced garden over the Grotto, and underneath all lengths, like an
    organ hung up by its pipes."""
    x0, x1, z0, z1 = PIT
    r = 4.0
    for i in range(17):
        for j in range(14):
            x = 41.6 + i * 1.5 * r
            z = -13.2 + (j + 0.5 * (i % 2)) * 1.732 * r
            near = max(x0 - x, x - x1, z0 - z, z - z1)
            over = 45.0 < x < 136.0 and 27.0 < z < 73.0
            tower = near < 17.5 and z < 40.0
            if near < 5.0 or not (over or tower):
                continue
            mouth = x < 52.5 and 37.0 < z < 60.0
            if mouth and x < 47.0:
                continue
            stern = z < 1.0 and abs(x - 112.0) < 17.0
            if tower:
                k = min(1.0, max(0.0, (near - 5.0) / 11.0))
                top = 84.0 - 60.0 * k * k * (3.0 - 2.0 * k) + rng.uniform(-7.0, 5.0)
                if x > 124.0 or z > 30.0:
                    top += 13.0 * (1.0 - k)              # a crest to it, behind the way in
                if stern:
                    top = min(top, 69.0 - rng.uniform(0.0, 5.0))
                top = max(top, 15.0 + rng.uniform(0.0, 6.0)) if over else top
            else:
                top = 14.0 + rng.uniform(0.0, 5.0) + 5.0 * math.exp(-((x - 84.0) / 15.0) ** 2 - ((z - 58.0) / 9.0) ** 2)
            inner = 49.0 < x < 131.0 and 31.0 < z < 69.0
            gaps = [(h0 - 1.4, h1 + 1.4) for h0, h1 in WINDOWS] if x < 100.0 and abs(z - 14.5) < 9.6 else []
            cap = rng.choice((MOSS, MOSS, SEA, LILAC, ROSE, ""))
            lit = rng.choice((CYAN, MINT, ROSE, SUN)) if rng.random() < (0.5 if not cap else 0.08) else ""
            if inner or mouth:
                _pipe(b, x, z, r, 7.0 if mouth else 10.6, top, rng, cap=cap, lit=lit)
            if not inner:
                d = math.hypot((x - 104.0) / 46.0, (z - 34.0) / 42.0)
                low = -46.0 + 26.0 * d + rng.uniform(-7.0, 5.0)
                _pipe(b, x, z, r, low, -12.2 if mouth else top, rng, cap="" if mouth else cap, lit="" if mouth else lit, gaps=gaps)
                _hex(b, x, low - 1.0, low, z, r * 0.5, rng.choice((CYAN, HOT, SUN, MINT, VIOLET)), collide=False, material="neon")
            if cap and not lit and not mouth and rng.random() < 0.6:
                _sprig(b, x, top + 0.35, z, rng.uniform(0.8, 1.3), rng)
    # what holds them all together, out of sight
    for k, (a0, a1, c0, c1, y1, y0) in enumerate(((50.0, 134.0, 30.0, 70.0, -17.0, -24.0), (92.0, 132.0, -3.0, 30.0, -22.0, -28.0),
                                                  (62.0, 128.0, 8.0, 62.0, -24.01, -34.0), (78.0, 120.0, 16.0, 54.0, -34.0, -42.0))):
        b.box([(a0 + a1) / 2.0, (y0 + y1) / 2.0, (c0 + c1) / 2.0], [a1 - a0, y1 - y0, c1 - c0], ROCKS[min(5, 3 + k)])


def _trench(c: Course, rng: random.Random) -> None:
    """The shaft down through the mountain: windows of sea glass to be seen
    falling past, and walls that somebody has put lamps, house numbers and
    small windows in, all the way to the bottom."""
    b = c.b
    x0, x1, z0, z1 = PIT
    # ---- the four walls of it, darker the further down
    edges = (88.0, 74.0, 58.0, 44.0, 30.0, 14.0, 1.0, -10.0, -22.0)
    for k, (y1, y0) in enumerate(zip(edges, edges[1:])):
        colour, mid, t = ROCKS[min(5, k)], (y0 + y1) / 2.0, y1 - y0
        b.box([x1 + 4.5, mid, 14.4], [9.0, t, 38.8], colour)
        if k:
            b.box([112.0, mid, z0 - 4.0], [24.0, t, 8.0], colour)
        if y0 >= 0.0:
            b.box([112.0, mid, z1 + 3.5], [24.0, t, 7.0], colour)
        # the west one, round its three windows
        y1 = min(y1, 86.0)
        spans = [(y0, y1, True)]
        for h0, h1 in WINDOWS:
            nxt = []
            for s0, s1, solid in spans:
                if not solid or h1 <= s0 or h0 >= s1:
                    nxt.append((s0, s1, solid))
                    continue
                nxt += [(s0, h0, True)] if h0 > s0 else []
                nxt += [(max(s0, h0), min(s1, h1), False)]
                nxt += [(h1, s1, True)] if h1 < s1 else []
            spans = nxt
        for s0, s1, solid in spans:
            for a, e in (((-5.0, 33.8),) if solid else ((-5.0, 8.5), (20.5, 33.8))):
                b.box([x0 - 4.5, (s0 + s1) / 2.0, (a + e) / 2.0], [9.0, s1 - s0, e - a], colour)
    for k, (h0, h1) in enumerate(WINDOWS):
        for j in range(3):
            b.box([x0 - 0.6, (h0 + h1) / 2.0, 10.5 + j * 4.0], [0.8, h1 - h0, 4.0], (CYAN, LILAC, ROSE, SUN)[(k + j) % 4],
                  material="glass", alpha=0.42)
        for j in range(4):
            b.box([x0 - 0.5, (h0 + h1) / 2.0, 8.5 + j * 4.0], [1.1, h1 - h0, 0.4], BRASS, material="metal")
    for x in (103.0, 121.0):                             # the way out at the bottom
        b.box([x, -4.5, z1 + 3.0], [6.0, 11.0, 6.0], LIT[2])
    # its shoulders: caps of moss, corals, a waterfall of light
    for x, y in ((95.5, 86.0), (128.5, 88.0)):
        b.box([x, y + 0.35, 14.4], [9.4, 0.7, 39.4], MOSS, studs=True)
        _garden(b, x - 4.5, x + 4.5, -4.6, 33.4, y + 0.7, rng, 9, size=0.95)
    b.box([112.0, 88.35, 31.5], [23.6, 0.7, 7.0], MOSS, studs=True)
    b.box([112.0, 74.25, -2.0], [23.6, 0.5, 8.0], MOSS, studs=True)
    _garden(b, 101.0, 123.0, 29.0, 34.6, 88.7, rng, 5, size=0.8)
    # ---- inside: a lip of light round the top, and a ladder of names
    for x in (x0 + 0.1, x1 - 0.1):
        b.box([x, 84.0, 15.0], [0.2, 0.8, 26.0], CYAN, collide=False, material="neon")
    for k in range(6):
        y = 76.0 - k * 12.4
        b.box([x1 - 0.12, y, 15.0], [0.24, 0.5, 25.8], (CYAN, MINT, SUN, ORANGE, HOT, VIOLET, LILAC)[k], collide=False,
              material="neon")
        _sign(b, x1 - 0.17, y + 2.0, 15.0, ("6 FATHOMS", "8 FATHOMS", "10 FATHOMS", "12 OR SO", "MIND YOUR EARS",
                                            "TOO FAR")[k], 7.0, 1.7, "x-", ROCKS[min(5, k)], CREAM)
    _sign(b, 112.0, 3.6, z1 - 0.17, "OH WELL", 5.0, 1.5, "z-", INK, SUN)
    looks = ("jd_flat2", "jd_flat5", "jd_flat1", "jd_flat6", "jd_flat3", "jd_flat4")
    for k in range(16):
        y = 80.0 - k * 5.4
        face, u = (("z-", rng.uniform(-9.0, 9.0)), ("z+", rng.uniform(-9.0, 9.0)))[k % 2]
        wz = z1 if face == "z-" else z0
        if y > 70.0 and face == "z+" or y < 6.0:
            continue
        oz = OUT[face][1]
        b.box([112.0 + u, y, wz + oz * 0.12], [2.9, 2.9, 0.24], CREAM, r=[0.0, TURN[face], 0.0], collide=False)
        b.box([112.0 + u, y, wz + oz * 0.16], [2.3, 2.3, 0.32], "#ffe8b0", r=[0.0, TURN[face], 0.0], collide=False,
              decal=looks[k % 6])
        b.box([112.0 + u, y - 1.7, wz + oz * 0.4], [3.2, 0.3, 0.8], CORALS[k % 7], collide=False)
    # courses in the rock, and what grows on them: fans, lit cracks
    for k in range(34):
        y, u = 82.0 - k * 2.55, rng.uniform(-8.0, 8.0)
        face = ("z-", "x+", "z+", "x+")[k % 4]
        long = rng.uniform(5.0, 11.0)
        if face == "z+" and y > 70.0 or face == "z-" and y < 4.0 or face == "x+" and any(h0 - 1.0 < y < h1 + 1.0 for h0, h1 in WINDOWS) \
                or y < 13.0:
            continue
        cx, cz = (112.0, z1 if face == "z-" else z0) if face[0] == "z" else (x0, 15.0)
        u = max(-11.6 + long / 2.0, min(11.6 - long / 2.0, u))
        _on(b, face, cx, cz, 0.0, u, y, long, 0.45, 0.28, ROCKS[max(0, min(4, int((84.0 - y) / 16.0)) - 1)], collide=False)
        if k % 3 == 0:
            _on(b, face, cx, cz, 0.0, u + rng.uniform(-2.0, 2.0), y + 0.34, 1.4, 0.24, 0.5, rng.choice((CYAN, MINT, ROSE, SUN)),
                collide=False, material="neon")
    for k in range(12):
        y = 76.0 - k * 6.2
        face, u = (("z+", -7.0), ("z-", 7.6), ("x+", 9.4), ("z-", -8.0), ("z+", 7.4), ("x+", -10.0))[k % 6]
        if face == "z+" and y > 66.0 or y < 16.0:
            continue
        cx, cz = (112.0, z1 if face == "z-" else z0) if face[0] == "z" else (x0, 15.0)
        (ox, oz), (rx, rz) = OUT[face], RUN[face]
        w = rng.uniform(4.2, 6.0)
        _on(b, face, cx, cz, 0.0, u, y - w * 0.44, 1.0, 0.8, 0.7, ROCKS[0], collide=False)
        _sticker(b, cx + rx * u + ox * 0.5, y, cz + rz * u + oz * 0.5, w, w, ("jd_fan", "jd_fan2")[k % 2], face)
    # sponges and small ledges up the corners, eels at home in the walls
    for k in range(18):
        y = 78.0 - k * 4.7
        cx = x0 + 1.0 if k % 2 else x1 - 1.0
        cz = z0 + 1.0 if (k // 2) % 2 else z1 - 1.0
        if cz < 10.0 and y > 70.0:
            continue
        b.box([cx, y, cz], [2.0, 0.9, 2.0], ROCKS[min(5, k // 3)])
        b.box([cx, y + 1.2, cz], [1.0, 1.5, 1.0], CORALS[(k * 3) % 7])
        b.box([cx, y + 2.0, cz], [0.7, 0.1, 0.7], PEARL, collide=False, material="neon")
    for k, (y, z, side) in enumerate(((69.0, 23.0, 1), (46.0, 6.5, -1), (21.0, 24.0, 1), (50.0, 22.0, -1), (12.0, 25.0, -1))):
        ex = x1 if side > 0 else x0
        b.box([ex - side * 0.1, y, z], [0.24, 2.6, 2.6], INK, collide=False)
        b.rig("jd_eel", ex - side * 0.2, y, z, yaw=-side * math.pi / 2.0, seed=k * 1.7, c=(SUN, MINT, ORANGE, LILAC, HOT)[k])
    b.rig("jd_lanternfish", 112.0, 40.0, 15.0, r=9.6, y0=2.0, y1=80.0, n=14)
    b.rig("jd_bubbles", 103.5, -9.5, 25.0, h=94.0, n=22, w=1.6)
    b.rig("jd_bubbles", 121.0, -9.5, 5.0, h=80.0, n=18, w=1.6)
    # the foot of it: the same basalt as the Grotto next door, showing through
    for side, wx in ((1.0, x0), (-1.0, x1)):
        for k in range(7):
            z = 4.0 + k * 3.7
            top = (4.0, -2.5, 7.0, 1.5, -4.0, 3.0, 4.4)[k] if side > 0 else (7.8, 2.0, 6.0, -4.0, 1.5, 5.0, -2.5)[k]
            if side > 0 and 7.0 < z < 22.0:
                top = min(top, 3.6)                      # (the lowest window is over these)
            _stand(b, wx - side * 1.0, z, 2.12, DEEP, top, rng, lit=(CYAN, MINT, ROSE, SUN)[k % 4])
    for k in range(7):
        x = 101.6 + k * 3.45
        _stand(b, x, z0 - 0.9, 2.3, DEEP, (3.4, 1.0, -3.0, -6.0, -2.0, 2.0, 4.0)[k], rng, lit=(SUN, CYAN, ROSE, MINT)[k % 4])
    for x in (102.2, 121.8):
        _stand(b, x, z1 + 0.9, 2.3, DEEP, 7.0 if x < 110.0 else 4.0, rng, lit=CYAN)
    for k in range(5):                                   # over the way out, a fringe of it
        x, long = 105.2 + k * 3.4, (3.4, 1.8, 0.8, 1.6, 3.0)[k]
        _hex(b, x, 1.02 - long + 1.0, 8.0 - long, z1 + 0.5, 1.9, LIT[3], collide=False)
        _hex(b, x, 0.62 - long + 1.0, 1.02 - long + 1.0, z1 + 0.5, 1.0, (ROSE, SUN, CYAN, MINT, ROSE)[k], collide=False, material="neon")
    for side in (-1.0, 1.0):                             # and the sides of it
        for k, z in enumerate((30.1, 32.9)):
            _stand(b, 112.0 + side * 6.9, z, 1.6, DEEP, (0.2, -3.4)[k] if side > 0 else (-2.6, 0.4)[k], rng, lit=(SUN, CYAN)[k])
    _trail(b, ((112.0, 20.0), (112.0, 40.0), (107.0, 47.0)), DEEP + 0.03, rng, (ROSE, PEARL, LILAC, "#ffb4d4"), lanes=3, gaps=0.14)
    # the bottom: a bed of soft things to come down in
    for k in range(9):
        a = k * TAU_G
        b.rig("jd_anemone", 112.0 + math.cos(a) * 9.4, DEEP, 13.0 + math.sin(a) * 8.6, s=1.2, c=CORALS[k % 7], seed=k)
    b.box([112.0, DEEP + 0.04, 14.0], [17.0, 0.08, 17.0], ROSE, collide=False, studs=True)
    _star(b, 107.0, DEEP + 0.08, 8.0, 1.6, SUN, 0.4)
    _star(b, 117.5, DEEP + 0.08, 19.0, 1.2, HOT, 1.2)


def _stand(b: ArenaArea, x: float, z: float, r: float, base: float, top: float, rng: random.Random, lit: str = "") -> None:
    """A column inside the Grotto: five tints up it, as the water lights it."""
    y, k = base, 0
    while y < top - 0.01:
        t = min(top - y, 5.2 + rng.uniform(-0.8, 0.8))
        if top - y - t < 1.6:
            t = top - y
        shade = min(4, max(0, int((y + t / 2.0 + 16.0) / 4.8)))
        _hex(b, x, y, y + t, z, r * (1.0 if k % 2 else 0.95), LIT[shade])
        y += t
        k += 1
    if lit:
        _hex(b, x, top, top + 0.24, z, r * 0.84, lit, collide=False, material="neon")


def _grotto(c: Course, rng: random.Random) -> None:
    """The Midnight Grotto: a hall of basalt under everything, its columns
    standing like organ pipes in two lakes that light it from below, threads of
    glow-worm for stars.  Along the causeway between the lakes are the pearl
    works' presses, three giant clams that open and shut on whatever is in them;
    in the south lake smaller ones are being taught how.  An anglerfish holds
    the door; the accountant is an urchin."""
    b, y = c.b, DEEP
    # ---- the floor, the causeway (its stones are six-sided too), the lakes, the ways out of them
    b.box([113.0, y - 1.5, 31.0], [46.0, 3.0, 70.0], ROCKS[3])
    b.box([113.0, y + 0.03, 50.0], [28.0, 0.06, 29.0], ROCKS[1], collide=False, studs=True)
    b.box([69.0, y - 7.0, 50.0], [42.0, 2.0, 32.0], ROCKS[4], studs=True)
    b.box([71.0, y - 3.0, 48.5], [38.0, 6.0, 11.0], LIT[1])
    for i in range(16):
        for j in range(3 if i % 2 else 4):
            _hex(b, 53.0 + i * 2.4, y - 0.1, y + 0.05 + 0.012 * ((i * 3 + j) % 4), 48.5 + (j - (1.0 if i % 2 else 1.5)) * 2.771, 1.54,
                 (ROSE, "#ffb4d4", PEARL, LILAC, "#ffb4d4")[(i * 2 + j * 3) % 5], collide=False)
    for z in (43.25, 53.75):
        b.box([71.0, y + 0.05, z], [38.0, 0.1, 0.5], CYAN, collide=False, material="neon")
    for z0, z1 in ((34.0, 43.0), (54.0, 66.0)):
        b.box([67.0, y - 5.9, (z0 + z1) / 2.0], [34.0, 0.2, z1 - z0], "#14a0b4", collide=False, material="neon")
        b.box([68.0, y - 2.2, (z0 + z1) / 2.0], [40.0, 0.3, z1 - z0], "#5af4ec", collide=False, material="glass", alpha=0.34)
        for k in range(3):
            b.box([89.0 - k * 2.0, y - 6.0 + (4.4 - k * 1.5) / 2.0, (z0 + z1) / 2.0], [2.0, 4.4 - k * 1.5, z1 - z0], LIT[1 if k else 2],
                  studs=True)
    for k in range(20):
        px = rng.uniform(50.0, 81.0)
        pz = rng.choice((rng.uniform(38.6, 42.0), rng.uniform(55.5, 61.0)))
        s = rng.uniform(0.6, 1.5)
        b.box([px, y - 5.8 + s * 0.4, pz], [s, s * 0.8, s], rng.choice((SUN, PEARL, MINT, HOT)),
              material="neon" if k % 3 == 0 else "")
    b.rig("jd_ripples", 68.0, y - 2.0, 50.0, rects=[_rect(b, 52.0, 88.0, 34.0, 43.0), _rect(b, 52.0, 88.0, 54.0, 66.0)], top=7.9)
    # ---- the walls, and the organ standing along them
    for x0, x1, z0, z1, a0, a1 in ((46.1, 99.9, 27.0, 34.0, -17.0, 8.05), (124.1, 135.9, 27.0, 34.0, -12.9, 8.05),
                                   (46.0, 136.0, 66.0, 73.0, -17.0, 8.05), (128.0, 135.9, 34.0, 66.0, -12.9, 8.05)):
        b.box([(x0 + x1) / 2.0, (a0 + a1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, a1 - a0, z1 - z0], "#6a58d0")
    glows = (CYAN, MINT, ROSE, SUN, CYAN, LILAC)
    r = 2.8
    for side, wall in ((-1.0, 34.0), (1.0, 66.0)):
        for i in range(18):
            x = 54.2 + i * 1.5 * r
            if side < 0 and 99.0 < x < 125.0 or x > 126.0 or side > 0 and 74.0 < x < 99.0 or side < 0 and x < 63.0:
                continue                                 # the way in from the Trench; the works; the school
            z = wall - side * (0.4 if i % 2 else 2.2)
            base = y if x > 89.0 else y - 6.0
            high = 8.05 if i % 3 == 0 else rng.uniform(-3.0, 6.4)
            _stand(b, x, z, r, base, high, rng, lit="" if high > 8.0 else glows[i % 6])
            if i % 3 == 1:                               # a seam of light down the front of it
                b.box([x, (base + high) / 2.0, z - side * (0.866 * r + 0.06)], [0.3, (high - base) * 0.8, 0.14], glows[(i + 2) % 6],
                      collide=False, material="neon")
            # a shorter one in front, standing in the water
            if x < 84.0 and i % 2 == (0 if side < 0 else 1) and not (side < 0 and x < 66.0):
                top = rng.uniform(-10.6, -6.0)
                _stand(b, x, z - side * (4.2 if side < 0 else 4.85), 2.2 if side < 0 else r, y - 6.0, top, rng, lit=glows[(i + 1) % 6])
    for k in range(8):
        high = 8.05 if k % 3 == 0 else rng.uniform(-4.0, 6.0)
        if 1 < k < 6:
            high = max(high, 2.0)
        _stand(b, 127.6 - (k % 2) * 1.6, 36.0 + k * 4.0, 2.31, y, high, rng, lit="" if high > 8.0 else glows[(k + 3) % 6])
    for x, z, high in ((102.9, 36.0, 3.0), (121.1, 36.0, 3.0), (100.2, 38.2, -4.0), (123.8, 38.2, -5.0)):
        _stand(b, x, z, 2.3, y, high, rng, lit=SUN if high < 0 else CYAN)
    # ---- the roof: pipes that never reached the floor, a light in the end of each
    b.box([76.0, 10.0, 47.05], [48.0, 3.9, 37.9], "#7a56dc")
    b.box([115.0, 10.0, 50.0], [30.0, 4.0, 32.0], "#7a56dc")
    for k in range(40):
        x, z = rng.uniform(56.0, 125.0), rng.uniform(37.0, 63.0)
        long, w = rng.uniform(1.0, 4.6), rng.uniform(0.9, 2.0)
        if 41.0 < z < 56.0:
            long = min(long, 2.2)
        _hex(b, x, 8.05 - long, 8.05, z, w, LIT[3 + k % 2], collide=False)
        _hex(b, x, 7.65 - long, 8.05 - long, z, w * 0.55, glows[k % 6], collide=False, material="neon")
    b.rig("jd_glowworms", 88.0, 8.0, 50.0, w=72.0, d=28.0, n=84)
    b.rig("jd_fireflies", 88.0, y + 5.0, 50.0, w=70.0, h=11.0, d=28.0, n=34)
    for x, z, h in ((125.0, 61.6, 7.0), (125.2, 38.0, 5.0)):
        for q in range(4):
            b.box([x + (q % 2) * 1.3 - 0.6, y + h * (1.0 - q * 0.18) / 2.0, z + (q // 2) * 1.3 - 0.6],
                  [1.15, h * (1.0 - q * 0.18), 1.15], (CYAN, LILAC, "#8af0ff", VIOLET)[q], material="glass", alpha=0.8)
    # ---- straight ahead as you come out of the Trench: whose works these are
    _scallop(b, 112.0, y, 63.2, 1.72, "z-", n=11, spread=1.16)
    for k, (w, h) in enumerate(((3.9, 0.7), (3.0, 1.5), (2.2, 2.2))):
        _hex(b, 112.0, y, y + h, 59.4, w, (LIT[2], LIT[3], ROSE)[k])
    b.sphere([112.0, y + 5.0, 59.4], [6.0, 6.0, 6.0], PEARL, material="metal")
    b.rig("jd_glint", 112.0, y + 5.0, 59.4, s=6.0)
    _sign(b, 112.0, y + 1.0, 55.9, "CLAM OF THE MONTH (AGAIN)", 6.4, 1.2, "z-", INK, SUN, solid=True)
    b.box([112.0, y + 0.5, 56.5], [1.0, 1.0, 1.3], ROCKS[0])
    for s in (-1.0, 1.0):
        b.box([112.0 + s * 5.0, y + 1.1, 59.0], [0.9, 2.2, 0.9], CREAM)
        b.box([112.0 + s * 5.0, y + 2.5, 59.0], [0.36, 0.6, 0.36], "#ffd87a", collide=False, material="neon")
    # ---- the pearl works: a wall of boards, a chute of pearls down it to the desk
    for k in range(11):
        h = (14.2, 13.6, 14.8)[k % 3]
        b.box([76.4 + k * 2.0, y - 6.0 + h / 2.0, 65.72], [1.94, h, 0.5], (DRIFT, DRIFT_DARK, "#c09a78")[k % 3], collide=False)
    for v in (-3.0, 5.0):
        b.box([86.4, y + v, 65.4], [21.6, 0.7, 0.3], DRIFT_DARK)
    b.box([78.0, y - 4.4, 61.4], [13.0, 3.2, 8.0], LIT[2])
    b.box([78.0, y - 2.6, 61.4], [13.6, 0.4, 8.6], DRIFT, studs=True)
    b.box([77.0, y - 1.5, 59.6], [5.0, 1.8, 2.4], HULL_DARK)
    b.box([77.0, y - 0.45, 59.6], [5.6, 0.3, 2.8], DRIFT)
    b.rig("jd_accountant", 77.0, y - 2.4, 62.4, yaw=math.pi)
    b.box([81.6, y + 0.6, 64.0], [4.4, 6.0, 2.0], DRIFT_DARK)
    b.box([81.6, y + 0.6, 62.96], [4.2, 5.8, 0.1], CREAM, r=[0.0, math.pi, 0.0], collide=False, decal="jd_drawers")
    for k in range(9):
        b.box([92.0 - k * 1.55, y + 7.6 - k * 0.72, 64.6], [1.7, 0.9, 1.7], BRASS, material="metal")
    b.box([94.0, y + 8.8, 64.4], [2.6, 3.0, 2.0], HULL, collide=False)
    b.rig("jd_pearls", 92.6, y + 8.6, 64.6, q=[79.0, y + 2.0, 64.6], n=9)
    letters(b, 87.0, y + 13.4, 65.9, "PEARL WORKS", 1.9, INK, SUN, facing="z-", depth=0.5)
    _sign(b, 91.6, y + 2.6, 65.3, "DAYS SINCE LAST SNAP: 0", 7.4, 1.9, "z-", CREAM, HULL_DARK, solid=True)
    for k in range(7):                                   # today's, in a heap
        a = k * TAU_G
        b.sphere([73.4 + math.cos(a) * (0.0 if k == 0 else 1.1), y - 2.0 + (0.9 if k == 0 else 0.0), 63.4 + math.sin(a) * (0.0 if k == 0 else 1.1)],
                 [1.5, 1.5, 1.5], (PEARL, ROSE, "#d8e8ff")[k % 3], collide=False, material="metal")
    # ---- the school: a platform in the south lake, a board, and a class of six
    sx, sz = 58.4, 38.0
    b.box([sx - 0.6, y - 3.9, sz - 0.4], [11.2, 4.2, 5.2], LIT[2])
    b.box([sx - 0.6, y - 1.6, sz - 0.4], [11.8, 0.4, 5.6], DRIFT, studs=True)
    for px in (-2.9, 3.5):
        b.box([sx + px, y + 1.2, sz - 2.9], [0.4, 5.2, 0.3], DRIFT_DARK)
    b.box([sx + 0.3, y + 2.0, sz - 2.6], [5.8, 4.4, 0.24], "#1f5a50", decal="jd_lesson")
    for v in (-0.3, 4.3):
        b.box([sx + 0.3, y + v, sz - 2.6], [6.4, 0.4, 0.5], DRIFT_DARK)
    b.rig("jd_school", sx, y - 1.4, sz + 0.4)
    for k in range(7):                                   # a wainscot of stones round it, and a shelf of prizes
        _hex(b, 52.6 + k * 1.95, y - 1.4, y + (0.6, 1.2, 0.4, 0.9, 0.5, 1.3, 0.8)[k], 34.5, 1.1, LIT[1 + k % 3], collide=False)
    b.box([sx + 0.3, y + 5.4, 34.5], [7.4, 0.3, 1.4], DRIFT)
    for k, tint in enumerate((SUN, PEARL, SUN, ROSE, SUN)):
        b.box([sx - 2.5 + k * 1.4, y + 5.9, 34.6], [0.5, 0.7, 0.5], tint, material="metal")
        b.box([sx - 2.5 + k * 1.4, y + 6.45, 34.6], [0.8, 0.4, 0.6], tint, material="metal")
    b.rig("jd_angler", 99.4, y + 6.6, 60.6, yaw=-2.6)
    b.rig("jd_minnows", 62.0, y + 4.0, 60.0, r=7.0, n=14, seed=5.0)
    # ---- the mouth of it: pipes stepping up either side, hung over the top with more
    b.box([49.0, -11.0, 48.5], [6.0, 2.0, 17.0], LIT[2])
    for z in (36.5, 61.5):
        b.box([49.0, -2.0, z], [6.0, 20.0, 7.0 if z < 48.0 else 9.0], "#6a58d0")
    b.box([49.0, 9.0, 48.5], [6.0, 6.0, 17.0], "#6a58d0")
    for x, z, high in ((50.6, 41.2, 1.0), (47.2, 39.6, 4.0), (46.0, 42.6, -5.4), (50.6, 56.2, 2.0), (47.2, 57.8, 5.0), (46.0, 54.8, -6.2)):
        _stand(b, x, z, 2.1 if high > 0.0 else 1.5, -16.0 if x < 51.0 else y, high, rng, lit=SUN if high < 0.0 else CYAN)
    for k in range(7):
        z, long = 41.4 + k * 2.4, (4.4, 2.8, 1.6, 0.9, 1.8, 3.0, 4.8)[k]
        for q, x in enumerate((46.6, 50.2)):
            _hex(b, x, 6.05 - long + q * 0.5, 6.05, z, 1.3, LIT[3 + (k + q) % 2], collide=False)
            _hex(b, x, 5.65 - long + q * 0.5, 6.05 - long + q * 0.5, z, 0.74, glows[(k + q) % 6], collide=False, material="neon")
    b.box([49.0, y + 0.03, 48.5], [6.0, 0.06, 9.0], ROSE, collide=False, studs=True)
    _fan(b, 45.4, -16.9 + 7.0, 58.9, 6.0, 6.0, "x-")
    # ---- the ledge outside, the holdfasts of the kelp
    _step(b, 34.0, 46.0, 40.0, 58.0, y, -17.0, cap=SAND, rock=ROCKS[2], lip=0.0)
    _under(b, 40.0, -17.0, 49.0, 7.0, 20.0, rng, glow=MINT, first=2)
    b.box([40.0, y + 0.03, 49.5], [8.0, 0.06, 9.0], MINT, collide=False, studs=True)
    _tubes(b, 43.6, y, 41.6, 0.7, ORANGE, rng)
    _staghorn(b, 36.0, y, 42.0, 0.8, HOT, rng)
    _sign(b, 38.4, y + 3.4, 57.4, "KELP LIFT  stand clear of the fronds", 7.6, 1.6, "z-", INK, KELP_LIGHT, solid=True)
    for px in (35.6, 41.2):
        b.box([px, y + 1.7, 57.5], [0.4, 3.4, 0.4], KELP)


def _line_deep(c: Course) -> None:
    """Off the plank, down the Trench, along the clams and up the kelp."""
    b, x, y = c.b, WRECK, DEEP
    dive = c.machine("jd_dive", rect=_rect(b, *PIT), y0=y, y1=DECK - 1.0, v=30.0, dart=1.5, dash=0.5,
                     rings=[b.at(q[0], q[1], q[2]) + [q[3]] for q in RINGS],
                     stings=[b.at(q[0], q[1], q[2]) + list(q[3:]) for q in STINGS], twist={"v": 38.0}, look="jd_dive")
    c.node(x, DECK, -2.0, WALK, m=dive)
    c.node(x, y, 20.0)
    c.node(x, y, 32.0)
    c.node(109.0, y, 48.5)
    _arch(c, 106.0, y, 48.5, "the Trench", "x+")
    clams = [c.stamps([(cx, 48.5)], y, size=(7.0, 9.0), up=9.4, tall=2.6, every=every, phase=ph, look="jd_clam", side=side,
                      twist={"up": 9.4})
             for cx, every, ph, side in ((92.2, 3.0, 0.0, 1), (79.2, 2.7, 1.1, -1), (66.2, 2.4, 0.5, 1))]
    c.node(99.0, y, 48.5, m=clams[0])
    c.node(85.7, y, 48.5, m=clams[1])
    c.node(72.7, y, 48.5, m=clams[2])
    c.node(59.4, y, 48.5)
    c.node(47.0, y, 48.5)
    c.current((38.0, y, 50.0), [(30.0, -3.6, 54.5), (20.0, 8.0, 63.0), (10.0, 24.0, 73.0), (1.0, 42.0, 81.0), (-8.0, 60.0, 88.0),
                                (-17.0, 77.0, 94.0), (-26.0, 87.0, 97.0)], (-35.0, 76.0, 98.5), r=4.6, speed=32.0,
              look="jd_stream", twist={"v": 42.0}, seed=2)


def _rect(b: ArenaArea, x0: float, x1: float, z0: float, z1: float) -> list:
    lo, hi = b.at(x0, 0.0, z0), b.at(x1, 0.0, z1)
    return [lo[0], hi[0], lo[2], hi[2]]


# ==================================================================== the kelp
def _kelp(c: Course, rng: random.Random) -> None:
    """The kelp the lift goes up through: strands as tall as the course, from
    the dark under it to the light over it, seahorses going up beside you."""
    b = c.b
    strands = []
    for x, z, y0, y1 in ((26.0, 48.0, -46.0, 74.0), (36.0, 66.0, -20.0, 96.0), (12.0, 58.0, -52.0, 88.0), (24.0, 76.0, -50.0, 104.0),
                         (-3.0, 70.0, -50.0, 96.0), (8.0, 90.0, -48.0, 110.0), (-14.0, 76.0, -48.0, 104.0),
                         (-6.0, 100.0, -44.0, 112.0), (-20.0, 106.0, -40.0, 108.0), (18.0, 100.0, -48.0, 92.0),
                         (-24.0, 84.0, -46.0, 98.0), (44.0, 82.0, -40.0, 72.0)):
        strands.append(b.at(x, y0, z) + [y1, round(rng.uniform(0, 9), 2)])
    b.rig("jd_kelp", 6.0, 26.0, 80.0, strands=strands)
    b.rig("jd_seahorses", 6.0, 20.0, 76.0, line=[b.at(*q) for q in ((34.0, -14.0, 62.0), (22.0, 2.0, 72.0), (12.0, 20.0, 82.0),
                                                                      (2.0, 40.0, 90.0), (-8.0, 60.0, 97.0), (-20.0, 84.0, 102.0),
                                                                      (-34.0, 104.0, 104.0))], n=6)


# =================================================================== the garden
GARDEN_A, GARDEN_B = (-60.0, 76.0, 98.0), (-92.0, 78.0, 97.0)


def _anemones(c: Course, rng: random.Random) -> None:
    """The Garden: the terrace the lift lets go of you over, and two round ones
    with an anemone in the middle of each, old, enormous and affectionate."""
    b = c.b
    y = 76.0
    _step(b, -45.0, -26.0, 90.0, 107.0, y, 72.4, cap=SAND, rock=ROCKS[0], lip=0.0)
    _under(b, -35.5, 72.4, 98.5, 8.4, 20.0, rng, glow=MINT)
    for side in (-1.0, 1.0):
        b.box([-35.5, y - 0.35, 98.5 + side * 8.55], [18.8, 0.6, 0.3], MINT, collide=False, material="neon")
    b.box([-25.95, y - 0.35, 98.5], [0.3, 0.6, 17.4], MINT, collide=False, material="neon")
    for k in range(3):
        b.box([-35.0, y + 0.03 + k * 0.012, 98.5], [11.0 - k * 3.0, 0.06, 11.0 - k * 3.0], (MINT, SAND, SUN)[k], collide=False,
              studs=True)
    _garden(b, -44.0, -27.0, 102.8, 106.8, y, rng, 4, size=0.85)
    _garden(b, -31.0, -26.4, 90.4, 94.2, y, rng, 2, size=0.8)
    _lamp(b, -43.6, y, 91.6, 7.0, post=ROSE)
    _sign(b, -39.4, y + 3.6, 102.4, "PLEASE HUG THE ANEMONES BACK", 7.6, 1.6, "z-", CREAM, HOT)
    for px in (-42.4, -36.4):
        b.box([px, y + 1.8, 102.6], [0.4, 3.6, 0.2], DRIFT_DARK)
    for (x, top, z), rim, inlay, look in ((GARDEN_A, HOT, ORANGE, 0), (GARDEN_B, SUN, VIOLET, 1)):
        _round_deck(b, x, top, z, 15.0, SAND, rim, inlay=inlay)
        _under(b, x, top - DECK_T, z, 14.0, 30.0, rng, glow=rim, hang=9)
        _stones(b, x, top, z, 6.9, 20, (MINT, ROSE, SUN) if look == 0 else (CYAN, SUN, LILAC), r=1.02)
        # the anemone's foot and its column (what you bump into), stripes on it
        b.box([x, top + 0.8, z], [6.4, 1.6, 6.4], (HOT, VIOLET)[look])
        b.box([x, top + 2.9, z], [4.8, 2.6, 4.8], (ORANGE, LILAC)[look])
        for k in range(4):
            b.box([x + (k - 1.5) * 1.3, top + 2.9, z], [0.5, 2.3, 4.96], (SUN, ROSE)[look], collide=False)
            b.box([x, top + 2.9, z + (k - 1.5) * 1.3], [4.96, 2.3, 0.5], (SUN, ROSE)[look], collide=False)
        b.box([x, top + 4.5, z], [5.6, 0.6, 5.6], (HOT, VIOLET)[look])
        b.rig("jd_crown", x, top + 4.8, z, s=1.0, look=look)
        for k in range(8):
            a = k * math.tau / 8.0 + 0.39
            b.box([x + math.cos(a) * 13.0, top + 0.09, z + math.sin(a) * 13.0], [1.0, 0.18, 1.0], rim, collide=False,
                  material="neon")
    # from the one up to the other
    b.box([-76.0, 76.4, 97.5], [2.0, 1.2, 8.0], MINT, studs=True)
    b.box([-76.0, 75.4, 97.5], [1.4, 0.8, 6.0], ROCKS[0])
    b.rig("jd_nudi", -60.0, y, 98.0, r=13.4, seed=1.0)
    b.rig("jd_puffer", -79.0, 88.0, 109.0, seed=2.0)
    b.rig("jd_turtle", -60.0, 104.0, 104.0, r=26.0)


# ================================================================== the octopus
BARS = tuple(85.5 - k * 4.3 for k in range(8))      # the middles of the xylophone's bars, along z
BAR_X = -118.0
RAINBOW = ("#ff4a6a", "#ff8a3a", "#ffd23a", "#8ae84a", "#3ae0a8", "#3ac0ff", "#7a7aff", "#d06aff")


def _band(c: Course, rng: random.Random) -> None:
    """The stalls, where the audience is; the xylophone, eight bars over
    nothing; the octopus who plays it, on a rock of its own, conducting itself
    with what is left over; and the podium at the far end."""
    b = c.b
    y = 78.0
    # ---- the stalls
    _step(b, -125.0, -107.0, 88.0, 106.0, y, 74.4, cap=SAND, rock=ROCKS[0], lip=0.0)
    _under(b, -116.0, 74.4, 97.0, 8.6, 18.0, rng, glow=LILAC)
    b.box([-116.0, y + 0.03, 97.0], [15.0, 0.06, 6.0], LILAC, collide=False, studs=True)
    for k in range(4):
        x = -122.6 + k * 3.4
        b.box([x, y + 0.7, 104.4], [2.8, 1.4, 1.8], HOT, studs=True)
        b.box([x, y + 2.2, 105.5], [2.8, 1.8, 0.4], HOT)
    b.rig("jd_audience", -117.5, y + 1.4, 104.2, n=4, gap=3.4)
    b.box([-108.2, y + 2.8, 104.0], [0.4, 5.6, 0.4], DRIFT_DARK)
    _sign(b, -108.2, y + 5.2, 103.7, "TONIGHT: ONE OCTOPUS", 5.2, 1.2, "z-", INK, SUN)
    _sign(b, -108.2, y + 3.9, 103.7, "in eight parts", 5.2, 1.1, "z-", INK, ROSE)
    # ---- the xylophone: bars on two rails, resonators under them
    z0, z1 = BARS[-1] - 2.15, BARS[0] + 2.15
    for k, z in enumerate(BARS):
        b.box([BAR_X, y - 0.45, z], [9.0 - k * 0.22, 0.9, 4.0], RAINBOW[k], studs=True)
        b.box([BAR_X, y - 1.0, z], [8.0 - k * 0.22, 0.2, 3.6], PEARL, collide=False)
        for side in (-1.0, 1.0):
            b.cyl([BAR_X + side * 2.6, y + 0.03, z], [0.9, 0.14, 0.9], BRASS, collide=False, material="metal")
            h = 7.4 - k * 0.6
            b.cyl([BAR_X + side * 1.4, y - 1.6 - h / 2.0, z], [1.9, h, 1.9], BRASS, collide=False, material="metal")
    for side in (-1.0, 1.0):
        b.box([BAR_X + side * 2.6, y - 1.35, (z0 + z1) / 2.0], [0.9, 0.5, z1 - z0], DRIFT_DARK)
    c.deck(-126.0, -108.0, 36.0, z0 - 0.06, y, colour=SAND, trim=ORANGE, skip=("z1",))
    zp = (36.0 + z0) / 2.0
    _under(b, -117.0, y - DECK_T, zp, 7.6, 16.0, rng, glow=ORANGE)
    b.box([-117.0, y + 0.03, zp], [9.0, 0.06, 9.0], ORANGE, collide=False, studs=True)
    b.box([-117.0, y + 0.045, zp], [6.0, 0.06, 6.0], SUN, collide=False, studs=True)
    _staghorn(b, -124.0, y, 38.4, 0.75, HOT, rng)
    _lamp(b, -109.6, y, z0 - 2.0, 7.0, post=ORANGE)
    b.box([-124.2, y + 1.6, z0 - 2.2], [0.5, 3.2, 0.5], BRASS, material="metal")
    b.box([-124.2, y + 3.7, z0 - 2.2], [2.6, 1.9, 0.3], CREAM, r=[0.0, math.pi / 2.0, 0.0], collide=False, decal="jd_score")
    b.rig("jd_porter", BAR_X, y + 26.0, (z0 + z1) / 2.0, r=8.0, pal=4,
          ties=[b.at(BAR_X + s * 2.6, y - 1.2, z) for s in (-1.0, 1.0) for z in (z0 + 0.5, z1 - 0.5)])
    # ---- the octopus' rock
    ox, oz = -146.0, 70.0
    _disc(b, ox, 74.0, oz, 11.0, 2.2, MOSS, studs=True)
    _under(b, ox, 71.8, oz, 10.4, 26.0, rng, glow=HOT)
    b.box([ox, 74.9, oz], [12.0, 1.8, 12.0], ORANGE, studs=True)
    _garden(b, ox - 9.6, ox - 6.4, oz - 5.0, oz + 5.0, 74.0, rng, 3, size=0.8)
    b.rig("jd_octopus", ox, 75.8, oz, yaw=math.pi / 2.0, x_p=[BAR_X, y, 0.0], bars=[b.at(BAR_X, y, z) for z in BARS])


def _line_garden(c: Course) -> None:
    b = c.b
    (ax, ay, az), (bx, by, bz) = GARDEN_A, GARDEN_B
    fronds = [c.machine("jd_fronds", p=b.at(px, py, pz), r0=3.2, r=12.2, n=n, h=1.3, th=1.3, w=w, sway=0.25, every=5.0,
                        look="jd_fronds", hue=k)
              for k, (px, py, pz, n, w) in enumerate(((ax, ay, az, 3, 0.85), (bx, by, bz, 4, -0.7)))]
    c.node(-35.0, 76.0, 98.5)
    c.node(-43.0, 76.0, 98.5, m=fronds[0])
    c.node(-73.6, 76.0, 97.8)
    c.node(-78.6, 78.0, 97.4, m=fronds[1])
    c.node(-105.4, 78.0, 97.0)
    c.node(-113.0, 78.0, 97.0)
    _arch(c, -113.5, 78.0, 97.0, "the Garden", "x+")
    slaps = c.stamps([(BAR_X, z) for z in BARS], 78.0, size=(6.4, 4.0), up=15.0, tall=3.0, every=0.95, n=2,
                     order=(0, 3, 6, 1, 4, 7, 2, 5), hit="knock", clock="beat", look="jd_slap")
    c.node(-118.0, 78.0, 90.4, m=slaps)
    c.node(-118.0, 78.0, 50.0)


# ====================================================================== the arc
def _line_arc(c: Course) -> None:
    """Five moons in a zigzag from the podium in under the great jelly's hem."""
    c.node(-115.0, 78.0, 45.0)
    c.orbs((-109.6, 78.0, 42.0), [(-100.0, 86.5, 38.0), (-81.0, 92.0, 24.0), (-61.0, 95.0, 33.0), (-47.0, 98.0, 12.0),
                                  (-34.0, 98.0, -8.0)], (-22.0, 88.0, 0.0), look="jd_moon", twist={"haste": 1.25}, pal=2)


# ============================================================ the great jelly
def _great(c: Course, rng: random.Random) -> int:
    """The great jelly: the frill of her mouth to land on, her ribbon to run up,
    the chamber over it -- the reef and the stars and both seas through violet
    glass, four horseshoes of light, her heart in the middle of the floor --
    and the crown."""
    b = c.b
    # ---- the frill
    x, y, z = -14.0, 88.0, 0.0
    _round_deck(b, x, y, z, 15.0, "#ffd0ea", HOT, inlay=ROSE)
    _disc(b, x, y - DECK_T, z, 13.0, 1.6, HOT)
    _disc(b, x, y - DECK_T - 1.6, z, 9.6, 2.2, VIOLET)
    for k in range(20):
        a = k * math.tau / 20.0
        fx, fz = math.cos(a), math.sin(a)
        b.box([x + fx * 14.4, y - 1.9, z + fz * 14.4], [2.4, 2.6, 2.4], (ROSE, HOT)[k % 2], collide=False)
        b.box([x + fx * 14.6, y - 3.5, z + fz * 14.6], [1.4, 1.2, 1.4], CYAN, collide=False, material="neon")
    # ---- her ribbon, and the post of it up into the chamber
    ribbon = c.climb(x, 0.0, y, 110.0, "x-", width=6.0, speed=17.0, wall=8.0, colour="#c83a9a", line=False,
                     look="jd_ribbon", twist={"v": 23.0})
    for side in (-1.0, 1.0):
        b.box([x + 4.0, y + 10.0, side * 4.15], [7.6, 20.0, 0.3], ROSE, collide=False)
        b.box([x - 0.12, y + 11.0, side * 3.6], [0.3, 21.8, 0.7], CYAN, collide=False, material="neon")
    b.box([x + 8.15, y + 10.0, 0.0], [0.3, 20.0, 7.6], ROSE, collide=False)
    # ---- the floor of the chamber, open where the ribbon comes up
    fy, r = 110.0, 30.0
    hole = (-22.0, -14.0, -5.4, 5.4)
    _disc(b, 0.0, fy, 0.0, r, DECK_T, "#e07ad0", holes=(hole, (-14.0, -6.0, -4.0, 4.0)), studs=True)
    # her canals, eight of them out from the heart, and a ring where they meet the glass
    for k in range(8):
        a = k * math.tau / 8.0 + math.pi / 8.0
        for d in (9.0, 14.0, 19.0, 24.0):
            px, pz = math.cos(a) * d, math.sin(a) * d
            if hole[0] - 1.5 < px < -5.0 and abs(pz) < 6.6:
                continue
            b.box([px, fy + 0.04 + k * 0.002, pz], [1.0, 0.08, 1.0], CYAN if k % 2 else ROSE, collide=False, material="neon")
    # the four horseshoes: arches of light to walk under
    for k in range(4):
        a = k * math.pi / 2.0 + math.pi / 4.0
        gx, gz = math.cos(a) * 17.5, math.sin(a) * 17.5
        for q in (-1.0, 1.0):
            b.box([gx + q * 4.9, fy + 0.45, gz], [3.0, 0.9, 3.0], VIOLET)
            b.box([gx + q * 4.9, fy + 2.3, gz], [2.1, 2.8, 2.1], "#c84aff")
            b.box([gx + q * 4.9, fy + 4.8, gz], [1.9, 2.2, 1.9], "#e04ae0")
            b.box([gx + q * 3.92, fy + 3.4, gz], [0.16, 5.0, 1.0], "#ffd0f0", material="neon", collide=False)
        for j in range(7):
            phi = j * math.pi / 6.0
            u, v = math.cos(phi), math.sin(phi)
            tint = ("#f04ac8", HOT, ROSE, SUN)[3 - abs(j - 3)]
            b.box([gx + u * 4.9, fy + 6.2 + v * 4.9, gz], [2.0 - 0.1 * (j % 2), 2.62, 2.0 - 0.1 * (j % 2)], tint, r=[0.0, 0.0, phi], collide=False)
            b.box([gx + u * 3.9, fy + 6.2 + v * 3.9, gz], [0.16, 2.0, 1.1], "#ffe4f6", r=[0.0, 0.0, phi], collide=False, material="neon")
            b.box([gx + u * 5.9, fy + 6.2 + v * 5.9, gz], [0.5, 1.2, 1.2], GOLDEN, r=[0.0, 0.0, phi], collide=False, material="neon")
    # two rings let into the floor, and petals between them
    for q, n, tint in ((11.6, 26, "#ffb0e4"), (22.6, 48, "#ffc8ec"), (26.6, 56, VIOLET)):
        for k in range(n):
            a = k * math.tau / n
            px, pz = math.cos(a) * q, math.sin(a) * q
            if hole[0] - 1.4 < px < hole[1] + 9.4 and abs(pz) < 7.0:
                continue
            b.box([px, fy + 0.03 + 0.004 * (k % 2), pz], [1.1, 0.06, math.tau * q / n * 0.86], tint if k % 3 else LILAC, r=[0.0, -a, 0.0], collide=False)
    for k in range(16):
        a = (k + 0.5) * math.tau / 16.0
        for d, w in ((14.0, 1.5), (16.4, 2.2), (19.0, 1.6)):
            px, pz = math.cos(a) * d, math.sin(a) * d
            if hole[0] - 2.0 < px < -5.0 and abs(pz) < 7.4:
                continue
            b.box([px, fy + 0.03 + 0.003 * (k % 2), pz], [2.0, 0.06, w], "#b85ae8" if k % 2 else "#f088d8", r=[0.0, -a, 0.0], collide=False)
    # her heart
    b.cyl([0.0, fy + 0.1, 0.0], [9.0, 0.2, 9.0], HOT, collide=False)
    # ---- the glass round the chamber that keeps you in
    for a, e, half in ROUND:
        z0, z1, h = a * r, e * r, half * r
        for side in (-1.0, 1.0):
            b.box([side * (h + 0.3), fy + 7.0, (z0 + z1) / 2.0], [0.6, 14.0, z1 - z0], LILAC, material="glass", alpha=0.12)
    steps = [0.44, 0.74, 0.92, 1.0]
    lines = [1.0, 0.86, 0.62, 0.34]
    for k in range(4):
        lo = 0.0 if k == 0 else steps[k - 1]
        for side in (-1.0, 1.0):
            pz = side * (lines[k] * r + 0.3)
            spans = [(-steps[0] * r, steps[0] * r)] if k == 0 else [(lo * r + 0.6, steps[k] * r + 0.6),
                                                                    (-steps[k] * r - 0.6, -lo * r - 0.6)]
            for x0, x1 in spans:
                b.box([(x0 + x1) / 2.0, fy + 7.0, pz], [x1 - x0, 14.0, 0.6], LILAC, material="glass", alpha=0.12)
    # ---- the dome: sixteen sides, seven tiers, a rib up every corner
    profile = ((106.0, 46.0), (112.5, 45.4), (118.5, 42.6), (124.5, 37.6), (130.0, 30.4), (134.4, 22.6), (137.6, 15.6))
    n = 16
    for k, ((y0, r0), (y1, r1)) in enumerate(zip(profile, profile[1:])):
        rm, ym = (r0 + r1) / 2.0, (y0 + y1) / 2.0
        tall, lean = math.hypot(y1 - y0, r0 - r1), math.atan2(r0 - r1, y1 - y0)
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            wide = 2.0 * rm * math.tan(math.pi / n) * 0.985
            b.box([math.sin(a) * rm, ym, math.cos(a) * rm], [wide, tall * 0.97, 0.5],
                  (VIOLET, "#c05aff", "#ff6ac8")[(k + i) % 3], r=[-lean, a, 0.0], collide=False, material="glass",
                  alpha=0.20 + 0.02 * k)
            a = i * math.tau / n
            rc = rm / math.cos(math.pi / n)
            b.box([math.sin(a) * rc, ym, math.cos(a) * rc], [0.9 if i % 2 else 1.5, tall, 0.8],
                  (CYAN, PEARL)[i % 2], r=[-lean, a, 0.0], collide=False, material="neon", alpha=0.85)
    b.rig("jd_great", 0.0, 106.0, 0.0, r=46.0)
    # ---- the crown: a ring to stand on round the way out, its points, the pearl
    y, r, way_out = 140.0, 15.0, (-5.6, 5.6, -5.6, 5.6)
    _disc(b, 0.0, y, 0.0, r, DECK_T, PEARL, holes=(way_out,), studs=True)
    _disc(b, 0.0, y - DECK_T, 0.0, r + 0.5, 1.3, VIOLET, holes=((-6.0, 6.0, -6.0, 6.0),))
    _disc(b, 0.0, y - 0.35, 0.0, r + 0.35, 0.6, SUN, holes=((-8.0, 8.0, -8.0, 8.0),), collide=False, material="neon")
    for k in range(16):
        a = k * math.tau / 16.0
        q = 14.4
        h = 5.4 if k % 2 == 0 else 3.4
        px, pz = math.cos(a) * q * (0.98 if k % 4 else 1.0), math.sin(a) * q * (0.98 if k % 4 else 1.0)
        b.box([px, y - 1.0 + h / 2.0, pz], [1.7, h, 1.7], SUN if k % 2 == 0 else ROSE)
        b.box([px, y - 0.6 + h, pz], [1.1, 0.8, 1.1], PEARL, collide=False, material="neon")
    for side in (-1.0, 1.0):
        b.box([side * 5.95, y + 0.1, 0.0], [0.5, 0.2, 12.4], HOT, collide=False, material="neon")
        b.box([0.0, y + 0.1, side * 5.95], [11.4, 0.2, 0.5], HOT, collide=False, material="neon")
    b.box([10.4, y + 0.6, 0.0], [5.6, 1.2, 5.6], ROSE, studs=True)
    b.box([10.4, y + 1.6, 0.0], [4.0, 0.8, 4.0], SUN, studs=True)
    b.sphere([10.4, y + 5.0, 0.0], [6.6, 6.6, 6.6], PEARL, material="metal")
    b.rig("jd_glint", 10.4, y + 5.0, 0.0, s=6.6)
    b.rig("jd_fireworks", 0.0, y + 4.0, 0.0)
    b.rig("jd_court", 0.0, y + 6.0, 0.0, r=25.0, n=9)
    return ribbon


def _line_great(c: Course, ribbon: int) -> None:
    c.node(-22.0, 88.0, 0.0)
    c.node(-18.6, 88.0, 0.0, m=ribbon)
    c.node(-10.0, 110.0, 0.0)
    c.spout(0.0, 110.0, 0.0, rise=34.0, r=3.4, every=3.2, blows=1.8, look="jd_heart", twist={"rise": 38.0})
    c.node(-9.4, 140.0, 0.0)
    _arch(c, 6.9, 140.0, 0.0, "the crown", "x-", r=11.6, finish=True, on=(0.0, 0.0))
    c.node(-9.0, 140.0, 0.5)


# ===================================================================== the sky
SEA_Y, SURFACE_Y = -62.0, 212.0


def _sky(b: ArenaArea, rng: random.Random) -> None:
    """The night: the sea below with the moon on it, the moon (it has
    tentacles), small ones coming up out of the water all round and away
    overhead, starfish for stars -- and over it all the other sea, seen from
    underneath, the boats' keels in it and somebody's line hanging down."""
    # the sea, dark underneath and paler all the way out to where it is the sky
    shades = ("#0b2f58", "#0c3560", "#0e3d69", "#104672", "#13507c", "#165b86", "#196790", "#1c7399", "#1e80a2", "#208caa",
              "#2197b0", "#22a4b4")
    inner = 0.0
    for k, colour in enumerate(shades):
        r = 200.0 + k * 74.0 if k < len(shades) - 1 else 1500.0
        for x0, x1, z0, z1 in (carve((-r, r, -r, r), [(-inner, inner, -inner, inner)]) if k else [(-r, r, -r, r)]):
            b.box([(x0 + x1) / 2.0, SEA_Y - 1.0, (z0 + z1) / 2.0], [x1 - x0, 2.0, z1 - z0], colour, collide=False)
        inner = r
    b.rig("jd_sea", 0.0, SEA_Y, 0.0, r=430.0, n=150)
    b.rig("jd_glade", 0.0, SEA_Y, 0.0)
    b.rig("jd_moon", -130.0, 300.0, 500.0, r=82.0)
    b.rig("jd_stars", 0.0, 0.0, 0.0, n=46, r=540.0)
    b.rig("jd_lanterns", 0.0, SEA_Y, 0.0, n=64, r0=205.0, r1=360.0, top=226.0)
    b.rig("jd_surface", 0.0, SURFACE_Y, 0.0, r=330.0)
    for k, (x, z, yaw, s) in enumerate(((-150.0, -60.0, 0.7, 1.6), (90.0, 120.0, -0.5, 1.3), (150.0, -90.0, 2.2, 1.9),
                                        (-40.0, 170.0, 1.4, 1.2))):
        b.rig("jd_keel", x, SURFACE_Y, z, yaw=yaw, s=s, seed=k * 2.1, line=1 if k == 1 else 0)
    b.rig("jd_shafts", 0.0, SURFACE_Y, 0.0, spots=[b.at(x, 0.0, z)[::2] + [r] for x, z, r in
                                                   ((-150.0, 10.0, 26.0), (-60.0, -90.0, 20.0), (96.0, -60.0, 24.0),
                                                    (-80.0, 100.0, 24.0), (20.0, 96.0, 16.0), (0.0, 0.0, 34.0))])
    # those that live here
    b.rig("jd_whaleshark", 0.0, 44.0, 0.0, r=67.0)
    b.rig("jd_mantas", 0.0, 168.0, 0.0, r=150.0, n=5)
    b.rig("jd_shoal", 0.0, 60.0, 0.0, n=64, line=[b.at(*q) for q in ((-130.0, 74.0, -60.0), (-70.0, 100.0, -20.0), (-20.0, 70.0, -76.0),
                                                                      (40.0, 60.0, -84.0), (84.0, 76.0, -30.0), (66.0, 50.0, 40.0),
                                                                      (10.0, 66.0, 60.0), (-60.0, 60.0, 62.0), (-110.0, 96.0, 20.0),
                                                                      (-170.0, 84.0, 30.0), (-178.0, 60.0, -50.0))])
    b.rig("jd_drifters", 0.0, 60.0, 0.0, spots=[b.at(*q[:3]) + list(q[3:]) for q in
                                                ((-112.0, 92.0, -54.0, 5.0, 1), (-24.0, 52.0, -50.0, 6.5, 0), (52.0, 104.0, -74.0, 5.5, 2),
                                                 (66.0, 40.0, -20.0, 7.0, 3), (74.0, 96.0, 76.0, 6.0, 4), (-26.0, 40.0, 40.0, 5.0, 1),
                                                 (-150.0, 104.0, 10.0, 6.0, 0), (-92.0, 40.0, 40.0, 7.5, 2), (150.0, 60.0, 60.0, 8.0, 1),
                                                 (30.0, 70.0, 130.0, 6.5, 3), (-6.0, 30.0, -96.0, 5.5, 4), (-190.0, 90.0, -70.0, 8.0, 3))])
    b.rig("jd_nautilus", 36.0, 92.0, -58.0, seed=0.0)
    b.rig("jd_nautilus", -96.0, 104.0, 62.0, seed=2.0)
    b.rig("jd_nautilus", 58.0, 84.0, 40.0, seed=4.0)
    b.rig("jd_plankton", 0.0, 60.0, 0.0, n=90)
    b.rig("jd_wash", 0.0, 60.0, 0.0)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(8080)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    c = Course(b, THEME)
    # ---- the raft, the first moons, Polyp Point
    _raft(c, rng)
    c.orbs((-131.9, 58.0, 0.0), [(-122.5, 66.5, -5.0), (-106.0, 73.0, -24.0), (-90.0, 77.0, -45.0)], (-78.0, 66.0, -65.5),
           look="jd_moon", twist={"haste": 1.25}, pal=0)
    _point(c, rng)
    c.node(-78.0, 66.0, -65.5)
    # ---- the current round Staghorn Heights to its roof
    hx, hz = HEIGHTS
    helix = []
    for k in range(17):
        a = math.radians(102.0 - k * 28.125)
        helix.append((hx + 18.0 * math.cos(a), 72.0 + 23.5 * k / 16.0, hz + 18.0 * math.sin(a)))
    c.current((-68.0, 66.0, -76.4), helix, (-60.5, 88.0, -102.0), r=3.9, speed=30.0, look="jd_stream",
              twist={"v": 40.0}, seed=1)
    _heights(c, rng)
    c.node(-60.5, 88.0, -102.0)
    _arch(c, -60.0, 88.0, -102.5, "Staghorn Heights", "x-")
    # ---- the bells, the wreck
    _sign(b, -54.6, 91.2, -109.4, "PSST. THIRD BELL. TOP OF THE BOUNCE. LEFT.", 5.4, 2.1, "x-", INK, SUN)
    b.box([-54.4, 89.6, -109.4], [0.2, 3.2, 0.5], DRIFT_DARK)
    _bells(c)
    _wreck(c, rng)
    _line_wreck(c)
    c.power(105.4, DECK, -92.0)
    # ---- the Trench, the Grotto, the kelp
    _mountain(b, rng)
    _trench(c, rng)
    _grotto(c, rng)
    _line_deep(c)
    c.power(121.5, DEEP, 58.0)
    _kelp(c, rng)
    # ---- the Garden, the octopus, the last moons
    _anemones(c, rng)
    _band(c, rng)
    _line_garden(c)
    c.power(-109.4, 78.0, 100.6)
    _line_arc(c)
    # ---- the great jelly
    _line_great(c, _great(c, rng))
    c.power(0.0, 110.0, 22.0)
    b.camera(-196.0, 84.0, 34.0, -120.0, 70.0, -20.0)
    b.camera(-116.0, 104.0, -52.0, -64.0, 78.0, -102.0)
    b.camera(60.0, 112.0, -60.0, 112.0, 84.0, -60.0)
    b.camera(20.0, 18.0, 20.0, 70.0, 6.0, 52.0)
    b.camera(-30.0, 108.0, 60.0, -104.0, 78.0, 84.0)
    b.camera(-74.0, 160.0, -62.0, 0.0, 120.0, 0.0)
    for name, x, z in (("the Reef Raft", -160.0, 0.0), ("the first moons", -106.0, -24.0), ("Polyp Point", -75.0, -67.5),
                       ("Staghorn Heights", -64.0, -102.0), ("the bells", 15.0, -114.0), ("the torpedo room", 112.0, -97.0),
                       ("the control room", 112.0, -66.0), ("the engine room", 112.0, -34.0), ("the plank", 112.0, -7.0),
                       ("the Trench", 112.0, 15.0), ("the Midnight Grotto", 106.0, 49.0), ("the clams", 79.0, 48.5),
                       ("the kelp lift", 6.0, 78.0), ("the Garden", -60.0, 98.0), ("the xylophone", -118.0, 70.0),
                       ("the octopus", -146.0, 70.0), ("the last moons", -66.0, 28.0), ("the crown", 0.0, 0.0)):
        b.landmark(x, z, name)
    c.done(fall_y=-27.0, twist="bloom", twist_every=[36.0, 50.0], twist_for=20.0, warn=3.0, round_seconds=230.0,
           accent="#9af8ff", twist_rates={"beat": 1.0, "hammer": 1.0},
           twist_text={"warn": "THE BLOOM IS COMING", "warnSub": "Every jelly in the sky is holding its breath...",
                       "on": "THE BLOOM!", "onSub": "Bells throw higher, moons fling faster, the currents race",
                       "off": "The jellies close up, a petal at a time", "colour": "#ff8ae0", "chip": "THE BLOOM"})
