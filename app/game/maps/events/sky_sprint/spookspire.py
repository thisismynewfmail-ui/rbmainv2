"""Spook Spire: a haunted tower in the clouds at midnight -- a graveyard on
a floating island, a pumpkin patch, a crypt with coffins in its walls and a
vault that floods with ectoplasm, and a black spire with a ghost-haunted
balcony, a gallery of mirrors that are not all honest, and a belfry where
a witch's cauldron fires you up to the bell.

The course leaves the graveyard over the pumpkins, runs the crypt's
corridor as the **coffin lids** punch out of its walls, crosses the vault
between the rises of the **ectoplasm**, climbs to the spire's first balcony
where ghosts sweep round the tower (wait in the corners), steps into one
of the **mirrors** -- a true one takes you up to the next balcony, a lying
one (it flickers red) back to the bridge -- dodges the ghosts again, and
climbs into the **cauldron**, which fires you up the tower's side to the
belfry.

The twist: **THE WITCHING HOUR** -- the bell tolls twelve: ghosts swoop
across the bridge and the terrace, the coffins punch faster, the ectoplasm
rises sooner and the mirrors lie more often.

    start (-150,20,0) -> the pumpkin patch -> the crypt (coffins) -> the vault (ectoplasm)
    CP1 (-29,28,0) -> the bridge -> the first balcony (ghosts) -> CP2 the mirrors (41,36,0)
    the second balcony (ghosts) -> CP3 (-2,52,-3.5) -> the cauldron -> FINISH the belfry (20,72,0)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, flight, letters
from .common import DECK_T, JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#0a0a24", "horizon": "#4a2a6a", "sun": [0.45, 0.35, -0.6], "clouds": 0.35, "tint": "#c8c0ff"}
AMBIENT = "#6a6098"
GROUND = "#1a1428"
FOG = 680.0

STONE = "#6a6478"
STONE_D = "#48445a"
STONE_L = "#8c86a0"
SLATE = "#3a3448"
MOSS = "#3a5a32"
GRASS = "#2e4a2a"
SOIL = "#3a2e2a"
PUMPKIN = "#ff8a1a"
PUMPKIN_D = "#f06a10"
STEM = "#4a6a2a"
BONE = "#e8e0c8"
IRON = "#2a2a32"
WOOD = "#4a3428"
PURPLE = "#7a3aa8"
GLOW = "#ffc84a"
ECTO = "#6aff8a"
GOLD = "#d8b050"
VELVET = "#6a1a2a"

THEME = {
    "deck": STONE_L, "trim": STONE_D, "trim_m": "", "under": STONE_D, "post": STONE_D,
    "stone_a": STONE, "stone_b": STONE_L, "rail": IRON, "arch": PURPLE,
    "finish": GOLD, "glow": "#c8ff8a", "pad": ECTO, "boost": ECTO,
    "belt": STONE_D, "roller": BONE, "hub": SLATE, "start": "#5a5468",
    "gate": "#8a5ad8", "look": "ghost", "ring": IRON, "grate": IRON,
}


# ================================================================ helpers
def _tomb(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, yaw_x: bool = True) -> None:
    """A headstone (rounded or a cross, or an obelisk), leaning a little, a
    mound before it."""
    kind = rng.randrange(4)
    w = rng.uniform(1.6, 2.6)
    col = rng.choice((STONE, STONE_L, "#7a7488"))
    if kind == 0:
        h = rng.uniform(2.2, 3.4)
        b.box([x, y + h / 2.0, z], [w, h, 0.6] if yaw_x else [0.6, h, w], col)
        b.cyl([x, y + h, z], [w, 0.6, w] if yaw_x else [w, 0.6, w], col, collide=False,
              r=[math.pi / 2.0, 0.0, 0.0] if yaw_x else [0.0, 0.0, math.pi / 2.0])
    elif kind == 1:
        b.box([x, y + 2.0, z], [0.6, 4.0, 0.6], col)
        b.box([x, y + 2.9, z], [2.4, 0.6, 0.6] if yaw_x else [0.6, 0.6, 2.4], col)
    elif kind == 2:
        b.box([x, y + 0.4, z], [2.0, 0.8, 2.0], col)
        b.box([x, y + 2.9, z], [1.0, 4.2, 1.0], col)
        b.cone([x, y + 5.6, z], [1.0, 1.2, 1.0], col, collide=False)
    else:
        h = rng.uniform(1.6, 2.4)
        b.box([x, y + h / 2.0, z], [w, h, 0.7] if yaw_x else [0.7, h, w], col)
        b.box([x, y + h + 0.2, z], [w * 0.6, 0.4, 0.7] if yaw_x else [0.7, 0.4, w * 0.6], col)
    if rng.random() < 0.6:
        b.box([x + (0.0 if yaw_x else 1.6), y + 0.2, z + (1.6 if yaw_x else 0.0)],
              [1.8 if yaw_x else 2.4, 0.4, 2.4 if yaw_x else 1.8], SOIL, collide=False)


def _dead_tree(b: ArenaArea, rng: random.Random, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A dead tree: a black trunk and crooked bare branches."""
    h = 9.0 * s
    b.cyl([x, y + h / 2.0, z], [1.4 * s, h, 1.4 * s], "#2a2228")
    for k in range(5):
        a = rng.uniform(0.0, math.tau)
        ly = y + h * rng.uniform(0.45, 0.95)
        ln = rng.uniform(2.4, 4.2) * s
        b.box([x + math.cos(a) * ln / 2.0, ly + ln * 0.25, z + math.sin(a) * ln / 2.0], [0.4 * s, 0.4 * s, ln],
              "#2a2228", collide=False, r=[-0.5, math.pi / 2.0 - a, 0.0])


def _merlons(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, gap: float = 4.0,
             skip: tuple = ()) -> None:
    """Battlements round the edge of a balcony (none on the sides in
    ``skip``, or in the way of the bridge)."""
    for side in ("x0", "x1", "z0", "z1"):
        if side in skip:
            continue
        along_x = side[0] == "z"
        a0, a1 = (x0, x1) if along_x else (z0, z1)
        n = int((a1 - a0) / gap)
        for k in range(n + 1):
            u = a0 + 0.7 + k * (a1 - a0 - 1.4) / max(1, n)
            if along_x:
                zz = z0 + 0.7 if side == "z0" else z1 - 0.7
                b.box([u, y + 0.8, zz], [1.4, 1.6, 1.4], STONE_D)
            else:
                xx = x0 + 0.7 if side == "x0" else x1 - 0.7
                b.box([xx, y + 0.8, u], [1.4, 1.6, 1.4], STONE_D)


def _window(b: ArenaArea, face: str, at: float, u: float, y: float, h: float = 4.0, w: float = 1.6) -> None:
    """A pointed gothic window lit from inside, on a face of the tower."""
    out = 1.0 if face[1] == "+" else -1.0
    if face[0] == "x":
        b.box([at + out * 0.05, y, u], [0.1, h, w], GLOW, collide=False, material="neon")
        b.box([at + out * 0.05, y + h / 2.0 + w * 0.2, u], [0.1, w * 0.72, w * 0.72], GLOW, collide=False,
              material="neon", r=[math.pi / 4.0, 0.0, 0.0])
        b.box([at + out * 0.1, y, u], [0.1, h, 0.16], IRON, collide=False)
    else:
        b.box([u, y, at + out * 0.05], [w, h, 0.1], GLOW, collide=False, material="neon")
        b.box([u, y + h / 2.0 + w * 0.2, at + out * 0.05], [w * 0.72, w * 0.72, 0.1], GLOW, collide=False,
              material="neon", r=[0.0, 0.0, math.pi / 4.0])
        b.box([u, y, at + out * 0.1], [0.16, h, 0.1], IRON, collide=False)


def _rock(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, depth: float) -> None:
    """The rock a floating island hangs off: tiers narrowing down to a
    point."""
    for k in range(3):
        f = 1.0 - k * 0.28
        b.box([x, y - depth * (k + 0.5) / 3.0, z], [w * f, depth / 3.0, d * f], SOIL if k else "#4a3a32",
              collide=False)
    b.cone([x, y - depth - 3.0, z], [w * 0.3, 6.0, d * 0.3], SOIL, r=[math.pi, 0.0, 0.0], collide=False)


# =========================================================== the graveyard
def _graveyard(c: Course, rng: random.Random) -> None:
    """The start: a path through a graveyard on a floating island, the
    lych gate, headstones and dead trees, the iron railings round it."""
    b = c.b
    y = 14.0
    c.deck(-176.0, -140.0, -32.0, 32.0, y, colour=GRASS, trim=SOIL, under=False)
    b.box([-150.0, 16.3, 0.0], [20.0, 4.6, 30.0], STONE_D)
    _rock(b, -158.0, y - DECK_T, 0.0, 36.0, 64.0, 18.0)
    for z0, z1 in ((-30.0, -18.0), (18.0, 30.0)):
        for i in range(4):
            for j in range(2):
                x = -172.0 + i * 8.0 + rng.uniform(-0.8, 0.8)
                z = z0 + 3.0 + j * 6.0 + rng.uniform(-0.6, 0.6)
                _tomb(b, rng, x, y, z, yaw_x=True)
    for x, z in ((-174.0, -16.0), (-174.0, 16.0)):
        _dead_tree(b, rng, x, y, z, s=1.1)
    # the railings: iron bars with spear-heads round the island's edge
    for z in (-31.6, 31.6):
        for k in range(18):
            x = -175.0 + k * 2.0
            b.box([x, y + 1.6, z], [0.3, 3.2, 0.3], IRON)
            b.cone([x, y + 3.5, z], [0.5, 0.6, 0.5], IRON, collide=False)
        b.box([-158.0, y + 2.6, z], [36.0, 0.3, 0.3], IRON)
    # a crypt-keeper's lantern on a post, the gravedigger's spade
    b.box([-146.0, y + 3.0, -17.0], [0.5, 6.0, 0.5], IRON)
    b.box([-146.0, y + 6.2, -16.5], [0.4, 0.4, 1.2], IRON, collide=False)
    b.rig("spookspire_lantern", -146.0, y + 5.2, -15.8, style="hang")
    b.box([-172.0, y + 1.6, 7.0], [0.3, 3.2, 0.3], WOOD, collide=False, r=[0.3, 0.0, 0.0])
    b.box([-172.0, y + 0.3, 7.6], [1.0, 0.6, 0.2], IRON, collide=False)
    b.box([-172.0, y + 0.2, 6.0], [2.4, 0.4, 2.4], SOIL, collide=False)
    b.rig("spookspire_hands", -166.0, y, 0.0, n=7, w=8.0, d=56.0)
    b.rig("spookspire_fog", -158.0, y, 0.0, w=40.0, d=64.0)
    b.rig("spookspire_raven", -170.0, y + 4.2, -22.0, yaw=math.pi / 2.0)
    b.rig("spookspire_owl", -174.0, y + 8.2, 16.0, yaw=math.pi / 2.0)


def _pumpkin(c: Course, x: float, y: float, z: float, k: int) -> None:
    """A great pumpkin to stand on: a squat orange drum (its top is the
    step), ribs round it, a curly stem and its vine hanging down; a face
    carved on the side the racers come from."""
    b = c.b
    b.cyl([x, y - 2.5, z], [7.0, 5.0, 7.0], PUMPKIN, studs=True)
    for j in range(8):
        a = j / 8.0 * math.tau + 0.2
        b.sphere([x + math.cos(a) * 2.5, y - 3.0, z + math.sin(a) * 2.5], [2.4, 4.6, 2.4],
                 PUMPKIN_D if j % 2 else PUMPKIN, collide=False)
    b.cyl([x + 2.0, y + 0.2, z - 1.8], [0.9, 0.4, 0.9], STEM, collide=False)
    b.box([x + 2.0, y - 8.5, z - 1.8], [0.6, 7.0, 0.6], STEM, collide=False)
    b.box([x + 2.6, y - 7.0, z - 1.8], [1.6, 0.2, 1.2], "#3a8a2a", collide=False)
    b.rig("spookspire_lantern", x - 3.5, y - 2.5, z, yaw=-math.pi / 2.0, style="face", seed=k)


# ================================================================ the crypt
def _crypt(c: Course, rng: random.Random) -> list:
    """The crypt: a porch of columns under a pediment, the corridor with
    coffins in its walls that punch their lids out across it, the vault at
    its end that floods with ectoplasm, and the stair back up out of it."""
    b = c.b
    y = 28.0
    # the porch and its columns, the pediment over the way in
    c.deck(-92.0, -86.0, -8.0, 8.0, y, colour=STONE_L, trim=STONE_D, skip=("x1",))
    for z in (-6.8, 6.8):
        b.cyl([-90.0, y + 5.0, z], [1.6, 10.0, 1.6], STONE_L)
        b.box([-90.0, y + 10.3, z], [2.2, 0.6, 2.2], STONE_D)
    for k in range(4):
        b.box([-90.5 + k * 0.1, y + 11.0 + k * 1.1, 0.0], [2.4, 1.1, 15.0 - k * 4.2], STONE_D if k % 2 else STONE)
    letters(b, -91.7, y + 12.0, 0.0, "R I P", 1.4, STONE, BONE, facing="x-")
    b.rig("spookspire_candles", -90.0, y, 0.0, n=4, spread=5.0)
    # the corridor: its floor, its walls, the arches over it
    c.deck(-86.0, -62.0, -4.0, 4.0, y, colour=STONE, trim=STONE_D, under=False, skip=("x0", "x1", "z0", "z1"))
    b.box([-74.0, (y - DECK_T + 20.0) / 2.0, 0.0], [24.0, y - DECK_T - 20.0, 8.0], STONE_D)
    for side in (-1.0, 1.0):
        b.box([-75.0, y + 6.0, side * 5.0], [26.0, 12.0, 2.0], STONE)
        b.box([-75.0, y + 12.3, side * 5.0], [26.4, 0.6, 2.4], STONE_D)
        for x in (-86.0, -79.0, -71.5, -64.5):
            b.box([x, y + 12.9, side * 5.0], [1.2, 0.6, 1.2], STONE_D)
            b.cone([x, y + 13.6, side * 5.0], [1.0, 0.8, 1.0], STONE_L, collide=False)
    for x in (-86.0, -78.5, -71.5, -64.5):
        b.box([x, y + 10.4, 0.0], [1.4, 1.6, 8.0], STONE_D)
    for side in (-1.0, 1.0):
        for x in (-87.0, -78.5, -71.5, -63.0):
            b.box([x, y + 4.0, side * 6.6], [1.6, 8.0, 1.2], STONE_D)
            b.box([x, y + 8.6, side * 6.4], [1.4, 1.2, 0.8], STONE_D)
        for yb in (y + 0.4, y + 9.4):
            b.box([-75.0, yb, side * 6.05], [26.0, 0.8, 0.1], STONE_D, collide=False)
        for k, x in enumerate((-82.5, -75.0, -67.5)):
            b.box([x, y + 5.0, side * 6.02], [1.8, 2.0, 0.04], "#1a1420", collide=False)
            b.sphere([x, y + 4.7, side * 6.25], [0.9, 0.9, 0.9], BONE, collide=False)
            b.box([x - 0.2, y + 4.75, side * 6.68], [0.2, 0.22, 0.06], "#1a1420", collide=False)
            b.box([x + 0.2, y + 4.75, side * 6.68], [0.2, 0.22, 0.06], "#1a1420", collide=False)
        for x, h in ((-84.0, 5.0), (-69.0, 7.0)):
            b.box([x, y + h / 2.0 + 1.0, side * 6.05], [2.4, h, 0.1], MOSS, collide=False)
            b.box([x + 1.4, y + h + 0.6, side * 6.05], [1.4, 1.6, 0.1], MOSS, collide=False)
        for x in (-79.0, -71.5, -64.6):
            b.box([x, y + 6.2, side * 3.85], [0.4, 0.4, 0.3], IRON, collide=False)
            b.rig("spookspire_lantern", x, y + 5.4, side * 3.45, style="hang", seed=x)
    # the coffins in the walls: their dark niches, and the lids that punch out
    coffins = []
    for k, (x, side) in enumerate(((-82.0, -1.0), (-75.0, 1.0), (-68.0, -1.0))):
        b.box([x, y + 2.4, side * 3.97], [4.0, 4.8, 0.06], "#1a1420", collide=False)
        b.box([x, y + 5.1, side * 3.95], [4.4, 0.4, 0.1], STONE_D, collide=False)
        coffins.append(c.puncher(x, y, side * 4.0, 0.0, -side, reach=6.6, w=3.4, h=4.4, lift=0.3, depth=6.6,
                                 period=2.8, phase=k * 0.9, look="coffin"))
    # the vault: its walls, its floor, the stairs down into it and up out
    for side in (-1.0, 1.0):
        b.box([-50.0, 25.0, side * 9.0], [24.0, 22.0, 2.0], STONE)
        b.box([-50.0, 36.3, side * 9.0], [24.4, 0.6, 2.4], STONE_D)
    b.box([-50.0, 15.4, 0.0], [12.0, 2.8, 16.0], STONE_D)
    c.deck(-56.0, -44.0, -8.0, 8.0, 18.0, colour="#5a5468", trim=STONE_D, under=False,
           skip=("x0", "x1", "z0", "z1"))
    flight(b, "x", -62.0, -56.0, -8.0, 8.0, y, 18.0, STONE_L, fill=14.0)
    flight(b, "x", -44.0, -38.0, -8.0, 8.0, 18.0, y, STONE_L, fill=14.0)
    # sarcophagi along the vault's sides, a skeleton in one, cobwebs
    for k, x in enumerate((-53.0, -50.0, -47.0)):
        for side in (-1.0, 1.0):
            b.box([x, 18.9, side * 6.6], [2.4, 1.8, 2.4], STONE_L)
            b.box([x, 19.9, side * 6.6], [2.6, 0.2, 2.6], STONE_D, collide=False)
    b.rig("spookspire_skeleton", -50.0, 20.0, -6.6, yaw=0.0)
    b.rig("spookspire_skeleton", -47.0, 20.0, 6.6, yaw=math.pi, seed=1)
    b.rig("spookspire_candles", -50.0, 18.0, 0.0, n=5, spread=6.0, low=1)
    for x, z in ((-61.0, -7.6), (-39.0, 7.6)):
        b.rig("spookspire_cobweb", x, 34.0, z, s=1.2)
    tide = c.tide(-62.0, -38.0, -8.0, 8.0, 15.5, 23.5, period=9.0, look="ecto")
    for k in range(5):
        b.box([-50.0, 37.2 + k * 1.2, 0.0], [25.0, 1.2, 21.0 - k * 4.4], SLATE if k % 2 else STONE_D)
    b.box([-50.0, 42.9, 0.0], [25.4, 0.6, 1.2], STONE_D)
    for x in (-62.6, -37.4):
        for k in range(5):
            b.box([x, 37.25 + k * 1.2, 0.0], [0.4, 1.1, 21.0 - k * 4.4], STONE_L)
    for sx in (-52.0, -48.0):
        for sz in (-1.6, 1.6):
            b.box([sx, 46.5, sz], [0.6, 4.0, 0.6], STONE_D)
    b.box([-50.0, 48.8, 0.0], [5.2, 0.6, 4.4], SLATE)
    b.cone([-50.0, 51.0, 0.0], [4.0, 3.8, 4.0], SLATE, collide=False)
    b.rig("spookspire_bell", -50.0, 48.4, 0.0, s=0.6)
    # the crypt's roof-line: a black cat on the wall top, gargoyles
    b.rig("spookspire_cat", -70.0, y + 12.6, -5.0, yaw=math.pi / 2.0)
    for x in (-87.0, -63.0):
        for side in (-1.0, 1.0):
            b.box([x, y + 12.2, side * 6.4], [1.6, 1.4, 1.2], SLATE)
            b.box([x, y + 12.6, side * 7.2], [1.0, 0.8, 0.8], SLATE)
    _rock(b, -66.0, 14.0, 0.0, 34.0, 20.0, 16.0)
    return coffins + [tide]


# ============================================================ the terrace
def _terrace(c: Course) -> int:
    """CP1's terrace outside the crypt: a statue of a mourning angel, a
    witch's cauldron bubbling, lamp posts -- and the stairs up to the
    bridge (the witching hour's ghosts swoop over both)."""
    b = c.b
    y = 28.0
    c.deck(-38.0, -20.0, -10.0, 10.0, y, colour=STONE_L, trim=STONE_D, skip=("x0",))
    b.box([-29.0, (y - DECK_T + 16.0) / 2.0, 0.0], [12.0, y - DECK_T - 16.0, 12.0], STONE_D)
    _rock(b, -29.0, 16.0, 0.0, 16.0, 16.0, 10.0)
    # the angel on her plinth
    b.box([-34.0, y + 1.0, -7.0], [3.0, 2.0, 3.0], STONE)
    b.box([-34.0, y + 3.5, -7.0], [1.4, 3.0, 1.0], STONE_L)
    b.sphere([-34.0, y + 5.6, -7.0], [1.2, 1.2, 1.2], STONE_L)
    for side in (-1.0, 1.0):
        b.box([-34.0 + side * 1.4, y + 4.6, -7.4], [2.0, 2.8, 0.3], STONE_L, collide=False,
              r=[0.0, 0.0, side * 0.5])
    b.rig("spookspire_cauldron", -34.0, y, 7.0, r=1.8)
    for z in (-9.5, 9.5):
        for k in range(7):
            x = -36.0 + k * 2.6
            b.cyl([x, y + 1.0, z], [0.6, 2.0, 0.6], STONE_L)
        b.box([-28.2, y + 2.25, z], [16.6, 0.5, 1.0], STONE_D)
    for x, z in ((-37.0, -9.5), (-37.0, 9.5)):
        b.box([x, y + 1.6, z], [1.4, 3.2, 1.4], STONE_D)
        b.sphere([x, y + 3.8, z], [1.4, 1.4, 1.4], STONE_L, collide=False)
    for z in (-9.0, 9.0):
        b.box([-22.0, y + 3.5, z], [0.5, 7.0, 0.5], IRON)
        b.rig("spookspire_lantern", -22.0, y + 7.4, z, style="lamp")
    ghost = c.roller(-27.0, y, -22.0, -27.0, y, 22.0, r=1.8, period=3.4, travel=1.5, look="ghost", twist=True)
    c.node(-34.0, y, 0.0, WALK, haz=ghost)
    c.checkpoint(-29.0, y, 0.0, "the crypt", yaw=math.pi / 2.0, r=6.0)
    c.power(-24.0, y, 6.0)
    flight(b, "x", -20.0, -12.0, -4.0, 4.0, y, 36.0, STONE_L, fill=22.0)
    return ghost


# ================================================================ the spire
def _spire(c: Course, rng: random.Random) -> dict:
    """The black spire: a square tower of dark stone with gothic windows
    and buttresses, its two balconies (ghosts sweep round both), the bridge
    to the first, the gallery of mirrors off it, the west balcony off the
    second with the witch's cauldron, and the belfry on top."""
    b = c.b
    tx0, tx1, tz0, tz1 = 11.0, 29.0, -9.0, 9.0
    top = 72.0
    b.box([20.0, top / 2.0, 0.0], [18.0, top, 18.0], SLATE)
    _rock(b, 20.0, 0.0, 0.0, 26.0, 26.0, 14.0)
    for sx in (tx0, tx1):
        for sz in (tz0, tz1):
            b.box([sx, top / 2.0 - 2.0, sz], [3.0, top - 4.0, 3.0], STONE_D)
            b.cone([sx, top + 1.0, sz], [2.4, 6.0, 2.4], STONE_D, collide=False)
    for y in (8.0, 20.0, 44.0, 60.0):
        for u in (16.0, 24.0):
            _window(b, "z+", tz1, u, y)
            _window(b, "z-", tz0, u, y)
        for u in (-4.0, 4.0):
            _window(b, "x+", tx1, u, y)
    for y in (8.0, 20.0, 44.0):
        for u in (-4.0, 4.0):
            _window(b, "x-", tx0, u, y)
    b.rig("spookspire_clock", tx0 - 0.1, 64.0, 0.0, yaw=-math.pi / 2.0, r=4.0)
    b.box([tx0 - 0.15, 64.0, 0.0], [0.3, 9.6, 9.6], STONE_D, collide=False)
    b.box([20.0, top - 1.2, 0.0], [20.0, 0.8, 20.0], STONE_D)
    for yb in (14.0, 28.0, 44.5, 58.0):
        b.box([20.0, yb, tz0 - 0.15], [18.0, 0.8, 0.3], STONE_D, collide=False)
        b.box([20.0, yb, tz1 + 0.15], [18.0, 0.8, 0.3], STONE_D, collide=False)
        b.box([tx0 - 0.15, yb, 0.0], [0.3, 0.8, 15.0], STONE_D, collide=False)
        b.box([tx1 + 0.15, yb, 0.0], [0.3, 0.8, 18.0], STONE_D, collide=False)
    # the first balcony, its battlements, the bridge to it
    y1 = 36.0
    c.deck(3.0, 37.0, -17.0, 17.0, y1, colour=STONE_L, trim=STONE_D, skip=("x0", "x1"))
    _merlons(b, 3.0, 37.0, -17.0, 17.0, y1, skip=("x0", "x1"))
    for z in (-17.0, 17.0):
        for x in (6.0, 34.0):
            b.box([x, y1 - DECK_T - 2.0, z * 0.85], [2.0, 4.0, 2.0], STONE_D)
    for za, zb in ((-17.0, -5.0), (5.0, 17.0)):
        _merlons(b, 3.0, 37.0, za, zb, y1, skip=("x1", "z0", "z1"))
    for za, zb in ((-17.0, -9.6), (9.6, 17.0)):
        _merlons(b, 3.0, 37.0, za, zb, y1, skip=("x0", "z0", "z1"))
    c.deck(-12.0, 3.0, -4.0, 4.0, y1, colour=STONE_L, trim=STONE_D, skip=("x0", "x1"))
    for x in (-10.0, -4.0, 1.0):
        b.box([x, y1 - DECK_T - 6.0, 0.0], [1.6, 12.0, 1.6], STONE_D)
    for side in (-1.0, 1.0):
        for k in range(6):
            x = -11.0 + k * 2.6
            b.box([x, y1 + 1.2, side * 3.7], [0.3, 2.4, 0.3], IRON)
        b.box([-4.5, y1 + 2.5, side * 3.7], [15.0, 0.3, 0.3], IRON)
    ghost1 = c.sweeper(20.0, y1, 0.0, 16.5, w=1.2, h=1.5, arms=2, speed=0.6, look="ghost", hub=2.0)
    for yy in (y1, 52.0):
        for gx, gz in ((3.0, -17.0), (37.0, -17.0), (3.0, 17.0), (37.0, 17.0)):
            sx, sz = (1.0 if gx > 20.0 else -1.0), (1.0 if gz > 0.0 else -1.0)
            b.box([gx + sx * 0.9, yy - DECK_T - 0.6, gz + sz * 0.9], [1.8, 1.2, 1.8], SLATE)
            b.box([gx + sx * 1.9, yy - DECK_T - 0.4, gz + sz * 1.9], [1.2, 1.0, 1.2], SLATE, collide=False)
            b.box([gx + sx * 2.5, yy - DECK_T - 0.2, gz + sz * 2.5], [0.4, 0.4, 0.4], "#ffd23a", collide=False,
                  material="neon")
            b.rig("spookspire_lantern", gx - sx * 0.7, yy + 2.3, gz - sz * 0.7, style="lamp", seed=gx + gz + yy)
    bridge_ghost = c.roller(-6.0, y1, -22.0, -6.0, y1, 22.0, r=1.8, period=3.2, travel=1.4, phase=1.1,
                            look="ghost", twist=True)
    # the gallery of mirrors: a balcony off the first's east side, its back
    # wall hung with portraits, three tall mirrors -- not all of them honest
    c.deck(37.0, 50.0, -9.0, 9.0, y1, colour="#5a5468", trim=STONE_D, skip=("x0",))
    b.box([50.0, y1 + 7.0, 0.0], [1.4, 14.0, 18.0], STONE)
    b.box([50.0, y1 + 14.3, 0.0], [1.8, 0.6, 18.4], STONE_D)
    for z in (-6.0, 6.0):
        b.box([49.25, y1 + 9.5, z], [0.1, 4.0, 3.0], GOLD, collide=False, material="metal")
        b.rig("spookspire_portrait", 49.1, y1 + 9.5, z, yaw=-math.pi / 2.0, seed=0 if z < 0 else 1)
    b.box([49.25, y1 + 10.5, 0.0], [0.1, 3.0, 2.4], GOLD, collide=False, material="metal")
    b.rig("spookspire_portrait", 49.1, y1 + 10.5, 0.0, yaw=-math.pi / 2.0, seed=2, cat=1)
    for z in (-8.0, 8.0):
        b.cyl([48.0, y1 + 0.3, z], [1.6, 0.6, 1.6], GOLD, material="metal")
        b.cyl([48.0, y1 + 2.4, z], [0.4, 4.2, 0.4], GOLD, material="metal")
        b.box([48.0, y1 + 4.6, z], [0.4, 0.4, 2.4], GOLD, material="metal")
        b.rig("spookspire_candles", 48.0, y1 + 4.8, z, n=3, spread=1.2)
    for k in range(5):
        b.box([49.5, y1 + 13.2 - abs(k - 2) * 0.5, -6.0 + k * 3.0], [0.6, 1.4, 3.2], VELVET, collide=False)
    up = [(32.5, 52.0, -13.5), (31.5, 52.0, -14.4), (33.5, 52.0, -14.4)]
    mirrors = []
    for z in (-8.25, -2.75, 2.75, 8.25):
        b.box([46.0, y1 + 3.2, z], [0.6, 6.4, 0.6], GOLD, material="metal")
    for k, z in enumerate((-5.5, 0.0, 5.5)):
        x = 46.0
        b.box([x, y1 + 6.7, z], [0.6, 0.6, 5.8], GOLD, collide=False, material="metal")
        b.sphere([x, y1 + 7.4, z], [1.0, 1.0, 1.0], GOLD, collide=False, material="metal")
        mirrors.append(c.portal(x, y1, z, up[k], yaw=-math.pi / 2.0, r=2.0, alt=(-8.0, y1, 0.0),
                                alt_yaw=math.pi / 2.0, period=7.0, phase=k * 7.0 / 3.0, on=0.58,
                                look="mirror", face=math.pi / 2.0))
    # the second balcony, its battlements, the west balcony off it with CP3
    # and the cauldron
    y2 = 52.0
    c.deck(3.0, 37.0, -17.0, 17.0, y2, colour=STONE_L, trim=STONE_D, skip=("x0",))
    _merlons(b, 3.0, 37.0, -17.0, 17.0, y2, skip=("x0",))
    for za, zb in ((-17.0, -9.6), (9.6, 17.0)):
        _merlons(b, 3.0, 37.0, za, zb, y2, skip=("x1", "z0", "z1"))
    for z in (-17.0, 17.0):
        for x in (6.0, 34.0):
            b.box([x, y2 - DECK_T - 2.0, z * 0.85], [2.0, 4.0, 2.0], STONE_D)
    ghost2 = c.sweeper(20.0, y2, 0.0, 16.5, w=1.2, h=1.5, arms=2, speed=-0.7, phase=1.0, look="ghost", hub=2.0)
    c.deck(-8.0, 3.0, -9.0, 9.0, y2, colour="#5a5468", trim=STONE_D, skip=("x1",))
    b.box([-2.5, y2 - DECK_T - 4.0, 0.0], [6.0, 8.0, 6.0], STONE_D)
    b.cone([-2.5, y2 - DECK_T - 12.0, 0.0], [6.0, 8.0, 6.0], STONE_D, r=[math.pi, 0.0, 0.0], collide=False)
    cauldron = c.cannon(-2.0, y2, 4.5, (16.0, 72.0, 0.5), pitch=1.35, barrel=1.2, height=2.4, look="cauldron",
                        zone=(-3.6, -0.4, 2.9, 6.1))
    # the belfry: pillars at the tower's corners, the roof and the spire
    # over them, the bell, the weathervane
    for sx in (12.5, 27.5):
        for sz in (-7.5, 7.5):
            b.box([sx, top + 10.0, sz], [2.0, 20.0, 2.0], STONE_D)
    for k in range(5):
        w = 22.0 - k * 4.0
        b.box([20.0, top + 20.6 + k * 1.2, 0.0], [w, 1.2, w], SLATE if k % 2 else STONE_D)
    b.cone([20.0, top + 36.0, 0.0], [6.0, 24.0, 6.0], SLATE)
    b.rig("spookspire_vane", 20.0, top + 48.0, 0.0)
    b.rig("spookspire_bell", 20.0, top + 19.4, 0.0, s=1.6)
    b.rig("spookspire_candles", 20.0, top, 0.0, n=6, spread=12.0, ring=1)
    return {"ghost1": ghost1, "ghost2": ghost2, "bridge": bridge_ghost, "mirrors": mirrors,
            "cauldron": cauldron}


# ================================================================ the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """Midnight: purple cloud below, the stars, a great moon with bats
    across it, a witch going round the spire on her broom, ghosts drifting,
    will-o'-the-wisps."""
    b.rig("ss_cloudsea", 0.0, -22.0, 0.0, w=940.0, d=880.0, n=110, wind=[1.0, 0.4], colour="#4a3a6a",
          shade="#241c3a", size=1.4)
    b.rig("ss_cloudsea", 0.0, -48.0, 0.0, w=940.0, d=880.0, n=50, wind=[0.6, 0.3], colour="#3a2a5a",
          shade="#1a1430", size=1.7)
    b.rig("spookspire_stars", 0.0, 260.0, 0.0, n=120, r=520.0)
    b.rig("spookspire_moon", -240.0, 170.0, -380.0, r=60.0)
    b.rig("spookspire_bats", -90.0, 50.0, 0.0, n=12, r=40.0)
    b.rig("spookspire_bats", 20.0, 90.0, 0.0, n=16, r=34.0, seed=3.0)
    b.rig("spookspire_bats", -160.0, 40.0, 0.0, n=8, r=26.0, seed=7.0)
    b.rig("spookspire_witch", 20.0, 96.0, 0.0, r=58.0)
    b.rig("spookspire_ghost", -120.0, 32.0, 22.0, r=8.0)
    b.rig("spookspire_ghost", -50.0, 24.0, 0.0, r=4.0, seed=2.0, boo=1)
    b.rig("spookspire_ghost", 20.0, 62.0, 22.0, r=10.0, seed=4.0)
    b.rig("spookspire_ghost", 60.0, 44.0, -20.0, r=12.0, seed=5.0)
    b.rig("spookspire_ghost", -20.0, 46.0, -24.0, r=9.0, seed=6.0)
    b.rig("spookspire_wisps", -112.0, 26.0, 0.0, r=20.0, n=8)
    b.rig("spookspire_wisps", 20.0, 40.0, 0.0, r=30.0, n=10, seed=2.0)
    for k in range(9):
        a = k / 9.0 * math.tau + 0.4
        d = rng.uniform(380.0, 520.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        for j in range(3):
            b.sphere([x + rng.uniform(-12, 12), -8.0 + j * 20.0, z + rng.uniform(-12, 12)],
                     [90.0 - j * 20.0, 30.0, 70.0 - j * 14.0], "#3a2e5a" if j % 2 else "#2e2448", collide=False)
    # distant broken spires on their own rocks
    for k, (x, z, h) in enumerate(((-120.0, -110.0, 50.0), (120.0, 110.0, 64.0), (150.0, -100.0, 40.0),
                                   (-150.0, 110.0, 46.0))):
        b.box([x, h / 2.0, z], [8.0, h, 8.0], SLATE, collide=False)
        b.cone([x, h + 8.0, z], [9.0, 16.0, 9.0], STONE_D, collide=False)
        for y in (h * 0.4, h * 0.75):
            b.box([x - 4.05, y, z], [0.1, 3.0, 1.4], GLOW, collide=False, material="neon")
        _rock(b, x, 0.0, z, 12.0, 12.0, 10.0)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(1313)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    c = Course(b, THEME)
    # ---- the graveyard, the pumpkin patch
    y0 = 20.0
    c.start(-150.0, y0, 0.0, math.pi / 2.0, width=30.0, depth=20.0)
    _graveyard(c, rng)
    c.node(-144.0, y0, 0.0, JUMP)
    pumpkins = ((-133.0, 21.5, -2.5), (-122.0, 23.0, 4.0), (-113.0, 22.5, -3.0), (-104.0, 24.5, 3.0),
                (-96.0, 26.5, -2.0))
    for k, (x, y, z) in enumerate(pumpkins):
        _pumpkin(c, x, y, z, k)
        c.node(x, y, z, JUMP)
    for (xa, ya, za), (xb, yb, zb) in zip(pumpkins, pumpkins[1:]):
        b.box([(xa + xb) / 2.0, min(ya, yb) - 5.4, (za + zb) / 2.0], [0.6, 0.6, math.hypot(xb - xa, zb - za)],
              STEM, collide=False, r=[0.0, math.atan2(xb - xa, zb - za), 0.0])
    c.power(-113.0, 22.5, -3.0)
    b.box([-117.0, 16.0, 12.0], [0.6, 18.0, 0.6], WOOD)
    b.box([-117.0, 22.0, 12.0], [6.0, 0.5, 0.5], WOOD)
    b.rig("spookspire_scarecrow", -117.0, 21.0, 12.0, yaw=-math.pi / 2.0)
    for k, (x, y, z) in enumerate(((-126.0, 14.0, 12.0), (-108.0, 16.0, -12.0), (-98.0, 18.0, 12.0),
                                   (-134.0, 15.0, -12.0))):
        b.sphere([x, y, z], [3.4, 2.6, 3.4], PUMPKIN, collide=False)
        b.cyl([x, y + 1.5, z], [0.5, 0.6, 0.5], STEM, collide=False)
        b.box([x, y - 3.0, z], [0.4, 4.0, 0.4], STEM, collide=False)
    # ---- the crypt and its vault
    haz = _crypt(c, rng)
    c.node(-89.0, 28.0, 0.0)
    c.node(-85.5, 28.0, 0.0, WALK, haz=haz[0])
    c.node(-78.5, 28.0, 0.0, WALK, haz=haz[1])
    c.node(-71.5, 28.0, 0.0, WALK, haz=haz[2])
    c.node(-64.6, 28.0, 0.0, WALK, haz=haz[3], wade=2.8)
    c.node(-50.0, 18.0, 0.0)
    # ---- CP1's terrace, the bridge, the spire
    _terrace(c)
    sp = _spire(c, rng)
    c.node(-13.0, 36.0, 0.0, WALK, haz=sp["bridge"])
    c.node(0.0, 36.0, 0.0, WALK, haz=sp["ghost1"])
    c.node(7.6, 36.0, 13.0, WALK, haz=sp["ghost1"])
    c.node(32.4, 36.0, 13.0, WALK, haz=sp["ghost1"])
    c.node(40.0, 36.0, 2.0)
    c.checkpoint(41.0, 36.0, 0.0, "the first balcony", yaw=math.pi / 2.0, r=4.5)
    c.node(42.0, 36.0, 0.0, WALK, portal=sp["mirrors"])
    c.node(32.4, 52.0, -13.0, WALK, haz=sp["ghost2"])
    c.node(7.6, 52.0, -13.0, WALK, haz=sp["ghost2"])
    c.node(-1.0, 52.0, -3.0)
    c.checkpoint(-2.0, 52.0, -3.5, "the second balcony", yaw=0.0, r=4.5)
    c.power(-0.5, 52.0, 7.0)
    c.node(-5.8, 52.0, 4.5, WALK, cannon=sp["cauldron"])
    c.node(16.0, 72.0, 0.5)
    c.checkpoint(20.0, 72.0, 0.0, "the belfry", r=6.5, finish=True, yaw=math.pi / 2.0)
    c.node(20.5, 72.0, 0.5)
    b.camera(-178.0, 40.0, -36.0, -120.0, 24.0, 0.0)
    b.camera(-60.0, 58.0, -44.0, -62.0, 26.0, 0.0)
    b.camera(-44.0, 62.0, 52.0, 20.0, 46.0, 0.0)
    b.camera(64.0, 92.0, -46.0, 20.0, 66.0, 0.0)
    for name, x, z in (("the graveyard", -158.0, 0.0), ("the pumpkin patch", -113.0, 0.0),
                       ("the crypt", -75.0, 0.0), ("the vault", -50.0, 0.0), ("the terrace", -29.0, 0.0),
                       ("the bridge", -5.0, 0.0), ("the spire", 20.0, 0.0), ("the mirrors", 44.0, 0.0),
                       ("the belfry", 20.0, 0.0)):
        b.landmark(x, z, name)
    c.done(fall_y=6.0, twist="witching_hour", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=200.0, accent="#8a5ad8")
