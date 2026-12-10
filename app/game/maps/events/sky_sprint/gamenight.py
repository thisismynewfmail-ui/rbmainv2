"""Game Night: a games table spread across an evening sky -- dominoes,
a chessboard, snakes and ladders, a spinner, a dice cup and a castle of
playing cards, with the pieces of a dozen more games strewn about.

The course leaves the lid of the game box up a stair of **dominoes**,
crosses the **chessboard** between the rooks (each one **punches** across
the file on its clock -- wait for it to go home), and climbs the **snakes
and ladders**: three ladder squares at the top of the lower board are
**portals** -- step on one while it shows its ladder and you are up on the
upper board; step on it while it shows its snake and the snake takes you
back to the bottom.  Over the **spinner** (jump the arrow), into the **dice
cup**, which tips you like a die onto the castle of cards, and up the
card packs to the King of Hearts.

A giant die bowls across the lower board now and then (jump it).  The
twist: **THE DICE ROLL** -- more dice come tumbling across the boards (jump
them), the rooks charge faster and the ladders flicker.

    start (-150,24,0) -> the dominoes -> the chessboard (rooks) -> CP1 (-55,34,0)
    the lower board -> the ladder squares (portals) -> the upper board -> the spinner -> CP2 (27,52,0)
    the dice cup (cannon) -> the castle of cards -> the card packs -> FINISH the King of Hearts (88,71.5,0)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea
from .common import DECK_T, JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#2a2a6a", "horizon": "#f0a070", "sun": [-0.4, 0.35, 0.5], "clouds": 0.55, "tint": "#fff0dc"}
AMBIENT = "#d8c8d0"
GROUND = "#2a6a4a"
FOG = 820.0

IVORY = "#f4ecd8"
EBONY = "#2e2630"
WALNUT = "#6a3a1a"
WALNUT_D = "#4a2812"
FELT = "#2a7a4a"
FELT_D = "#1e5a36"
CARD = "#fbf8f0"
CARD_EDGE = "#d8d2c4"
RED = "#e8302a"
BLUE = "#2a6ae8"
YELLOW = "#ffd23a"
GREEN = "#3aa84a"
GOLD = "#e8b830"
PIP = "#1a1a1e"
LIGHT_SQ = "#f4ecd8"
DARK_SQ = "#3a2e2a"
SNL = ("#e8463a", "#ffd23a", "#4ab04a", "#3a8ae8")      # the snakes and ladders board
CHIPS = ("#e8302a", "#2a6ae8", "#f4f4f8", "#2a2a2e", "#3aa84a")

THEME = {
    "deck": CARD, "trim": WALNUT, "trim_m": "", "under": CARD_EDGE, "post": WALNUT,
    "stone_a": IVORY, "stone_b": RED, "rail": WALNUT, "arch": RED,
    "finish": GOLD, "glow": "#fff4c8", "pad": RED, "boost": YELLOW,
    "belt": WALNUT, "roller": IVORY, "hub": GOLD, "start": YELLOW,
    "gate": RED, "look": "dice", "ring": GOLD, "grate": WALNUT,
}

PIPS = {0: (), 1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)),
        4: ((-1, -1), (-1, 1), (1, -1), (1, 1)), 5: ((-1, -1), (-1, 1), (0, 0), (1, -1), (1, 1)),
        6: ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1))}


# ================================================================ helpers
def _domino(b: ArenaArea, x: float, top: float, z: float, w: float, l: float, a: int, c: int,
            collide: bool = True) -> None:
    """A domino lying flat, its long side across z: the slab, the line
    across its middle and its pips (``a`` on the -z half, ``c`` on the +z)."""
    b.box([x, top - 0.7, z], [w, 1.4, l], IVORY, collide=collide)
    b.box([x, top + 0.03, z], [w - 1.0, 0.06, 0.3], PIP, collide=False)
    s = min(w, l / 2.0) * 0.27
    for half, n in ((-1.0, a), (1.0, c)):
        hz = z + half * l / 4.0
        for u, v in PIPS[n]:
            b.cyl([x + u * s, top + 0.05, hz + v * s], [0.9, 0.1, 0.9], PIP, collide=False)


def _pile(b: ArenaArea, x: float, top: float, z: float, w: float, l: float, n: int, rng: random.Random) -> None:
    """The dominoes heaped under one: lying every which way (scenery)."""
    y = top - 1.4
    for k in range(n):
        yaw = rng.choice((-1.0, 1.0)) * rng.uniform(0.08, 0.3)
        b.box([x + rng.uniform(-0.4, 0.4), y - 0.7, z + rng.uniform(-0.4, 0.4)], [w * 0.96, 1.4, l * 0.96],
              IVORY if k % 2 else "#ece2cc", collide=False, r=[0.0, yaw, 0.0])
        y -= 1.4


def _board(b: ArenaArea, x0: float, z0: float, n: int, sq: float, y: float, colour, frame: float = 1.4,
           skip: tuple = ()) -> None:
    """A game board laid as a floor: ``n`` x ``n`` squares, a wooden frame
    round it (``skip`` the sides that butt on something) and its body
    underneath."""
    for i in range(n):
        for j in range(n):
            b.box([x0 + sq * (i + 0.5), y - DECK_T / 2.0, z0 + sq * (j + 0.5)], [sq, DECK_T, sq], colour(i, j),
                  studs=True)
    x1, z1 = x0 + n * sq, z0 + n * sq
    fx0 = x0 - (0.0 if "x0" in skip else frame)
    fx1 = x1 + (0.0 if "x1" in skip else frame)
    for zz, side in ((z0 - frame / 2.0, "z0"), (z1 + frame / 2.0, "z1")):
        if side not in skip:
            b.box([(fx0 + fx1) / 2.0, y - DECK_T / 2.0, zz], [fx1 - fx0, DECK_T, frame], WALNUT, studs=True)
    for xx, side in ((x0 - frame / 2.0, "x0"), (x1 + frame / 2.0, "x1")):
        if side not in skip:
            b.box([xx, y - DECK_T / 2.0, (z0 + z1) / 2.0], [frame, DECK_T, z1 - z0], WALNUT, studs=True)
    bz0 = z0 - (0.0 if "z0" in skip else frame)
    bz1 = z1 + (0.0 if "z1" in skip else frame)
    b.box([(fx0 + fx1) / 2.0, y - DECK_T - 1.0, (bz0 + bz1) / 2.0], [fx1 - fx0 - 0.6, 2.0, bz1 - bz0 - 0.6], WALNUT_D,
          collide=False)


def _base(b: ArenaArea, x: float, y: float, z: float, col: str, r: float = 3.4) -> None:
    b.cyl([x, y + 0.4, z], [r, 0.8, r], col)
    b.cyl([x, y + 0.95, z], [r * 0.8, 0.3, r * 0.8], col, collide=False)


def _pawn(b: ArenaArea, x: float, y: float, z: float, col: str) -> None:
    _base(b, x, y, z, col, 3.0)
    b.cyl([x, y + 2.0, z], [1.5, 2.4, 1.5], col)
    b.cyl([x, y + 3.35, z], [2.2, 0.3, 2.2], col, collide=False)
    b.sphere([x, y + 4.2, z], [2.0, 2.0, 2.0], col, collide=False)


def _rook(b: ArenaArea, x: float, y: float, z: float, col: str) -> None:
    _base(b, x, y, z, col)
    b.cyl([x, y + 2.9, z], [2.4, 4.2, 2.4], col)
    b.cyl([x, y + 5.5, z], [3.0, 1.0, 3.0], col)
    for k in range(4):
        a = k * math.pi / 2.0
        b.box([x + math.cos(a) * 1.05, y + 6.4, z + math.sin(a) * 1.05], [0.8, 0.8, 0.8], col, collide=False)


def _knight(b: ArenaArea, x: float, y: float, z: float, col: str, face: float) -> None:
    """A knight, its head turned to ``face`` (+1: +z, -1: -z)."""
    _base(b, x, y, z, col)
    b.cyl([x, y + 2.2, z], [2.4, 2.8, 2.4], col)
    b.box([x, y + 4.6, z - face * 0.2], [1.5, 2.6, 2.0], col, collide=False)
    b.box([x, y + 5.3, z + face * 1.1], [1.3, 1.2, 1.8], col, collide=False)
    b.box([x, y + 4.4, z - face * 1.3], [0.5, 2.6, 0.5], EBONY if col == IVORY else "#6a5a6a", collide=False)
    for side in (-1.0, 1.0):
        b.cone([x + side * 0.45, y + 6.25, z - face * 0.5], [0.4, 0.7, 0.4], col, collide=False)


def _bishop(b: ArenaArea, x: float, y: float, z: float, col: str) -> None:
    _base(b, x, y, z, col)
    b.cone([x, y + 3.0, z], [2.6, 4.2, 2.6], col)
    b.cyl([x, y + 4.4, z], [1.8, 0.3, 1.8], col, collide=False)
    b.sphere([x, y + 5.5, z], [1.7, 2.4, 1.7], col, collide=False)
    b.sphere([x, y + 6.9, z], [0.6, 0.6, 0.6], col, collide=False)


def _queen(b: ArenaArea, x: float, y: float, z: float, col: str) -> None:
    _base(b, x, y, z, col)
    b.cone([x, y + 3.6, z], [2.8, 5.4, 2.8], col)
    b.cyl([x, y + 5.6, z], [2.2, 0.4, 2.2], col, collide=False)
    b.cyl([x, y + 6.3, z], [2.6, 1.0, 2.6], col, collide=False)
    for k in range(6):
        a = k * math.pi / 3.0
        b.sphere([x + math.cos(a) * 1.1, y + 7.0, z + math.sin(a) * 1.1], [0.5, 0.5, 0.5], GOLD, collide=False,
                 material="metal")
    b.sphere([x, y + 7.3, z], [0.9, 0.9, 0.9], col, collide=False)


def _king(b: ArenaArea, x: float, y: float, z: float, col: str) -> None:
    _base(b, x, y, z, col)
    b.cone([x, y + 3.8, z], [2.8, 5.8, 2.8], col)
    b.cyl([x, y + 6.0, z], [2.2, 0.4, 2.2], col, collide=False)
    b.cyl([x, y + 6.7, z], [2.4, 1.0, 2.4], col, collide=False)
    b.box([x, y + 8.0, z], [0.5, 1.6, 0.5], GOLD, collide=False, material="metal")
    b.box([x, y + 8.2, z], [1.4, 0.45, 0.5], GOLD, collide=False, material="metal")


def _card(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, axis: str, back: str = RED,
          collide: bool = True, face: float = 1.0) -> None:
    """A playing card standing on its edge (its face across ``axis``): white,
    its back in ``back`` inside a white border, on the ``face`` side."""
    if axis == "x":
        b.box([x, y + h / 2.0, z], [0.4, h, w], CARD, collide=collide)
        b.box([x + face * 0.23, y + h / 2.0, z], [0.06, h - 1.2, w - 1.2], back, collide=False)
    else:
        b.box([x, y + h / 2.0, z], [w, h, 0.4], CARD, collide=collide)
        b.box([x, y + h / 2.0, z + face * 0.23], [w - 1.2, h - 1.2, 0.06], back, collide=False)


def _chips(b: ArenaArea, x: float, y: float, z: float, n: int, rng: random.Random, r: float = 3.0) -> float:
    """A stack of poker chips (scenery): returns its top."""
    for k in range(n):
        col = CHIPS[rng.randrange(len(CHIPS))] if k else CHIPS[0]
        b.cyl([x + rng.uniform(-0.15, 0.15), y + 0.2 + k * 0.4, z + rng.uniform(-0.15, 0.15)], [r, 0.4, r], col)
    return y + n * 0.4


def _islet(b: ArenaArea, x: float, y: float, z: float, r: float, rng: random.Random) -> None:
    """A round of green baize floating in the sky -- a games table's top,
    its wooden rim and its leg going down into the cloud."""
    b.cyl([x, y - 0.6, z], [r * 2.0, 1.2, r * 2.0], FELT, studs=True)
    b.cyl([x, y - 1.5, z], [r * 2.0 + 1.0, 0.6, r * 2.0 + 1.0], WALNUT, collide=False)
    b.cyl([x, y - 9.0, z], [3.0, 14.4, 3.0], WALNUT_D, collide=False)
    b.cone([x, y - 17.0, z], [8.0, 2.0, 8.0], WALNUT_D, r=[math.pi, 0.0, 0.0], collide=False)


# =============================================================== the start
def _start(c: Course, rng: random.Random) -> None:
    """The lid of the game box: the start deck is its top; its sides hang
    down over the box, printed with stars and stripes."""
    b = c.b
    y = 24.0
    # the box under the lid, and the lid's sides hanging over it
    b.box([-150.0, y - DECK_T - 7.0, 0.0], [16.6, 14.0, 26.6], "#f4e8c8", collide=False)
    for zz in (-14.4, 14.4):
        b.box([-150.0, y - DECK_T - 1.6, zz], [18.8, 3.2, 0.8], RED, collide=False)
    for xx in (-159.4, -140.6):
        b.box([xx, y - DECK_T - 1.6, 0.0], [0.8, 3.2, 28.0], RED, collide=False)
    # stars printed on the lid's long sides, and a band of blue
    for zz, face in ((-14.85, -1.0), (14.85, 1.0)):
        b.box([-150.0, y - DECK_T - 2.6, zz], [18.0, 0.6, 0.1], BLUE, collide=False)
        for k in range(4):
            sx = -157.0 + k * 4.7
            b.box([sx, y - DECK_T - 1.2, zz], [1.6, 0.5, 0.1], YELLOW, collide=False)
            b.box([sx, y - DECK_T - 1.2, zz + face * 0.02], [0.5, 1.6, 0.1], YELLOW, collide=False)
    # the box's own sides below, printed with a die and a pawn
    for zz, face in ((-13.35, -1.0), (13.35, 1.0)):
        b.box([-146.0, y - DECK_T - 9.0, zz], [4.4, 4.4, 0.1], CARD, collide=False)
        for u, v in PIPS[5]:
            b.cyl([-146.0 + u * 1.2, y - DECK_T - 9.0 + v * 1.2, zz + face * 0.08], [0.7, 0.06, 0.7], PIP,
                  collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        b.box([-154.0, y - DECK_T - 10.0, zz], [2.6, 0.8, 0.1], RED, collide=False)
        b.box([-154.0, y - DECK_T - 8.4, zz], [1.2, 2.4, 0.1], RED, collide=False)
        b.box([-154.0, y - DECK_T - 6.6, zz], [1.8, 1.4, 0.1], RED, collide=False)
    b.rig("gamenight_cards", -150.0, 40.0, -26.0, r=8.0, n=7, seed=1.0)
    b.rig("gamenight_dice", -168.0, 34.0, 20.0, s=5.0, seed=2.0, r=3.0)
    b.rig("gamenight_meeple", -156.0, y, 11.0, yaw=math.pi / 2.0, col=RED, seed=1.0)
    b.rig("gamenight_meeple", -156.0, y, -11.0, yaw=math.pi / 2.0, col=BLUE, seed=2.0)


# ============================================================ the dominoes
def _dominoes(c: Course, rng: random.Random) -> None:
    """A stair of dominoes lying flat, each on its own heap, out to the
    chessboard."""
    b = c.b
    steps = ((-135.0, 25.5, 0.0, 6, 6, 3), (-124.0, 28.0, -2.5, 5, 3, 4), (-113.0, 30.5, 1.5, 4, 2, 5),
             (-103.0, 33.0, -1.0, 1, 6, 6))
    c.node(-144.5, 24.0, 0.0, JUMP)
    for x, top, z, a, cc, n in steps:
        _domino(b, x, top, z, 7.0, 14.0, a, cc)
        _pile(b, x, top, z, 7.0, 14.0, n, rng)
        c.node(x, top, z, JUMP)
    c.power(-124.0, 28.0, 2.5)


# ========================================================== the chessboard
CB_X0, CB_Z0, CB_SQ, CB_Y = -97.0, -18.4, 4.6, 34.0


def _sq(i: int, j: int):
    return CB_X0 + CB_SQ * (i + 0.5), CB_Z0 + CB_SQ * (j + 0.5)


def _chessboard(c: Course, rng: random.Random) -> list:
    """The chessboard, the pieces in their ranks, and the rooks that come
    out across the middle file on their clock."""
    b = c.b
    y = CB_Y
    _board(b, CB_X0, CB_Z0, 8, CB_SQ, y, lambda i, j: LIGHT_SQ if (i + j) % 2 else DARK_SQ)
    # the board's feet: four turned legs and a stretcher between them
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            lx, lz = -78.6 + sx * 16.0, sz * 16.0
            b.cyl([lx, y - DECK_T - 5.0, lz], [2.4, 6.0, 2.4], WALNUT_D, collide=False)
            b.sphere([lx, y - DECK_T - 8.6, lz], [2.8, 2.0, 2.8], WALNUT_D, collide=False)
    # the files' letters and the ranks' numbers along the frame, as pips
    for i in range(8):
        x, _ = _sq(i, 0)
        for k in range(i % 4 + 1):
            b.cyl([x - 0.9 + k * 0.6, y + 0.04, CB_Z0 - 0.7], [0.36, 0.08, 0.36], GOLD, collide=False)
    # the pieces: pawns along the second ranks, the rest behind them
    back = ("rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook")
    for i in range(8):
        for col, jp, jb, face in ((IVORY, 6, 7, -1.0), (EBONY, 1, 0, 1.0)):
            px, pz = _sq(i, jp)
            _pawn(b, px, y, pz, col)
            kind = back[i]
            bx, bz = _sq(i, jb)
            if kind == "king" and col == EBONY:
                b.cyl([bx, y + 0.4, bz], [3.4, 0.8, 3.4], col)
                b.rig("gamenight_king", bx, y + 0.8, bz, yaw=0.0, col=col)
            elif kind == "knight" and ((col == IVORY and i == 1) or (col == EBONY and i == 6)):
                b.cyl([bx, y + 0.4, bz], [3.4, 0.8, 3.4], col)
                b.rig("gamenight_knight", bx, y + 0.8, bz, yaw=0.0 if face > 0 else math.pi, col=col,
                      seed=float(i))
            elif kind == "rook":
                _rook(b, bx, y, bz, col)
            elif kind == "knight":
                _knight(b, bx, y, bz, col, face)
            elif kind == "bishop":
                _bishop(b, bx, y, bz, col)
            elif kind == "queen":
                _queen(b, bx, y, bz, col)
            else:
                _king(b, bx, y, bz, col)
    # the rooks that have come forward to the middle file: each one punches
    # straight across it and goes home again
    rooks = []
    for k, (i, side) in enumerate(((1, 1.0), (3, -1.0), (5, 1.0), (7, -1.0))):
        x, _ = _sq(i, 0)
        rooks.append(c.puncher(x, y, side * 4.8, 0.0, -side, reach=6.8, w=3.4, h=5.6, lift=0.05, depth=3.6,
                               period=3.2, phase=k * 0.8, look="rook" if side > 0 else "rookd"))
        # the scuffed path each one wears across the file
        b.box([x, y + 0.03, 0.0], [3.0, 0.06, 7.6], "#8a7a6a", collide=False, alpha=0.35)
    return rooks


# ================================================================== CP1
def _cp1(c: Course, rng: random.Random) -> int:
    """The landing past the board: the chess clock ticking on its edge, a
    pile of chips, and (in the twist) the dice rolling through."""
    b = c.b
    y = CB_Y
    c.deck(-58.8, -45.0, -9.0, 9.0, y, colour=FELT, trim=WALNUT, skip=("x0",))
    b.box([-52.0, y - DECK_T - 4.2, 0.0], [8.0, 6.0, 12.0], WALNUT_D, collide=False)
    # the chess clock: its case on the deck's north edge
    b.box([-47.4, y + 1.2, 7.5], [4.0, 2.4, 1.8], WALNUT)
    b.rig("gamenight_clock", -47.4, y + 2.4, 7.5, yaw=0.0)
    top = _chips(b, -47.6, y, -7.2, 7, rng, r=2.6)
    b.rig("gamenight_chips", -47.6, top, -7.2, r=2.6, seed=3.0)
    b.rig("gamenight_meeple", -57.5, y, -7.5, yaw=math.pi / 2.0, col=GREEN, seed=3.0)
    dice = c.roller(-52.0, y, -8.6, -52.0, y, 8.6, r=1.8, period=3.6, travel=1.4, look="dice", twist=True)
    return dice


# ======================================================= snakes and ladders
SL_LO = (-42.0, -18.0, 36.0)     # lower board: x0, z0, top
SL_HI = (-4.0, -18.0, 52.0)      # upper board


def _snakes(c: Course, rng: random.Random) -> dict:
    """The two boards of snakes and ladders, the ladders from the top of
    the lower board up to the upper one, and the snakes printed on both."""
    b = c.b
    lx0, lz0, ly = SL_LO
    hx0, hz0, hy = SL_HI
    _board(b, lx0, lz0, 9, 4.0, ly, lambda i, j: CARD if (i + j) % 2 else SNL[((i * 9 + j) // 2) % 4])
    _board(b, hx0, hz0, 9, 4.0, hy, lambda i, j: CARD if (i + j) % 2 else SNL[((i * 9 + j) // 2 + 2) % 4],
           skip=("x1",))
    for x0, y, sx in ((lx0, ly, 36.0), (hx0, hy, 36.0)):
        b.cyl([x0 + sx / 2.0, y - DECK_T - 6.0, 0.0], [5.0, 8.0, 5.0], WALNUT_D, collide=False)
        b.cone([x0 + sx / 2.0, y - DECK_T - 12.0, 0.0], [9.0, 4.0, 9.0], WALNUT_D, r=[math.pi, 0.0, 0.0],
               collide=False)
    # the ladder squares and the ladders leaning from them up onto the
    # upper board's edge
    portals = []
    for k, z in enumerate((-8.0, 0.0, 8.0)):
        dest = (0.5, hy, z)
        portals.append(c.portal(-12.0, ly, z, dest, yaw=math.pi / 2.0, r=1.9, alt=(-37.0, ly, -0.5),
                                alt_yaw=math.pi / 2.0, period=8.0, phase=k * 8.0 / 3.0, on=0.55, look="square",
                                face=math.pi / 2.0))
        fx, fy, tx, ty = -11.2, ly, -5.2, hy + 2.0
        length = math.hypot(tx - fx, ty - fy)
        tilt = -math.atan2(tx - fx, ty - fy)
        mx, my = (fx + tx) / 2.0, (fy + ty) / 2.0
        for side in (-1.0, 1.0):
            b.box([mx, my, z + side * 1.6], [0.5, length, 0.5], "#c8843a", collide=False, r=[0.0, 0.0, tilt])
        for r_ in range(1, 9):
            f = r_ / 9.0
            b.box([fx + (tx - fx) * f, fy + (ty - fy) * f, z], [0.35, 0.35, 3.2], "#e8a85a", collide=False,
                  r=[0.0, 0.0, tilt])
    # the snakes printed on the boards: the three that take you back from
    # the ladder squares, two more on the upper board
    b.rig("gamenight_snake", -12.0, ly, -8.0, head_p=[-14.6, ly, -10.4], tail_p=[-38.0, ly, -14.0], wig=3.0,
          col="#3aa84a", band="#ffd23a", pid=portals[0], w=1.5)
    b.rig("gamenight_snake", -12.0, ly, 0.0, head_p=[-15.0, ly, 2.6], tail_p=[-33.5, ly, 5.0], wig=2.5,
          col="#a83ad8", band="#ffe8f8", pid=portals[1], w=1.4)
    b.rig("gamenight_snake", -12.0, ly, 8.0, head_p=[-14.6, ly, 11.0], tail_p=[-39.0, ly, 15.0], wig=3.5,
          col="#e8463a", band="#1a1a1e", pid=portals[2], w=1.6)
    b.rig("gamenight_snake", 12.0, hy, 14.0, head_p=[28.0, hy, 15.2], tail_p=[0.5, hy, 13.0], wig=3.0,
          col="#2a8ae8", band="#ffffff", pid=-1, w=1.3)
    b.rig("gamenight_snake", 12.0, hy, -14.0, head_p=[29.0, hy, -15.0], tail_p=[2.0, hy, -12.5], wig=2.5,
          col="#ff9a2a", band="#3a2a1a", pid=-1, w=1.3)
    b.rig("gamenight_meeple", -40.0, ly, 16.0, yaw=math.pi / 2.0, col=YELLOW, seed=4.0)
    b.rig("gamenight_meeple", -40.0, ly, -16.0, yaw=math.pi / 2.0, col=BLUE, seed=5.0)
    # the spinner: its card laid on the upper board, the arrow over it
    sx, sz = 14.0, 0.0
    b.cyl([sx, hy + 0.05, sz], [21.6, 0.1, 21.6], CARD, collide=False)
    b.cyl([sx, hy + 0.03, sz], [22.4, 0.06, 22.4], WALNUT, collide=False)
    for k in range(8):
        a = k * math.pi / 4.0 + math.pi / 8.0
        b.box([sx + math.cos(a) * 5.4, hy + 0.12, sz + math.sin(a) * 5.4], [10.6, 0.04, 0.4], PIP, collide=False,
              r=[0.0, -a, 0.0])
        m = a + math.pi / 8.0
        b.cyl([sx + math.cos(m) * 7.2, hy + 0.13, sz + math.sin(m) * 7.2], [3.0, 0.06, 3.0],
              (RED, YELLOW, GREEN, BLUE)[k % 4], collide=False)
    spinner = c.sweeper(sx, hy, sz, 10.0, w=1.0, h=1.3, arms=2, speed=0.95, hub=1.6, look="spinner")
    # a die bowled across the lower board now and then -- and, in the dice
    # roll, another coming the other way
    dice = c.roller(-24.0, ly, -17.0, -24.0, ly, 17.0, r=1.8, period=4.6, travel=1.6, phase=1.2, look="dice")
    c.roller(-31.0, ly, 17.0, -31.0, ly, -17.0, r=1.8, period=3.4, travel=1.5, phase=0.4, look="dice", twist=True)
    b.rig("gamenight_meeple", 30.0, hy, 16.0, yaw=-math.pi / 2.0, col=RED, seed=6.0)
    b.rig("gamenight_meeple", 30.0, hy, -16.0, yaw=-math.pi / 2.0, col=GREEN, seed=7.0)
    return {"portals": portals, "spinner": spinner, "dice": dice}


# ===================================================== the castle of cards
def _castle(c: Course, rng: random.Random) -> int:
    """The dice cup on its deck, and the castle of cards it tips you onto:
    a great ace for a roof, packs of cards for steps, and the King of
    Hearts standing over the finish."""
    b = c.b
    hy = SL_HI[2]
    c.deck(32.0, 41.0, -6.0, 6.0, hy, colour=FELT, trim=WALNUT, skip=("x0",))
    b.box([36.5, hy - DECK_T - 3.7, 0.0], [7.0, 5.0, 10.0], WALNUT_D, collide=False)
    cup = c.cannon(36.5, hy, 0.0, (66.0, 64.0, 0.0), pitch=0.9, barrel=3.0, height=2.6, look="cup")
    # tier one: the ace of spades laid on four cards stood round on edge
    y1 = 64.0
    c.deck(62.0, 80.0, -10.0, 10.0, y1, colour=CARD, trim=CARD_EDGE)
    _card(b, 62.4, 50.0, 0.0, 19.2, 12.8 - 0.0, "x", back=RED, face=-1.0)
    _card(b, 79.6, 50.0, 0.0, 19.2, 12.8, "x", back=RED, face=1.0)
    _card(b, 71.0, 50.0, 9.6, 16.4, 12.8, "z", back=BLUE, face=1.0)
    _card(b, 71.0, 50.0, -9.6, 16.4, 12.8, "z", back=BLUE, face=-1.0)
    # the spade printed on the ace, and the ace's corner letters
    b.sphere([64.6, y1 + 0.05, -1.5], [3.2, 0.1, 3.2], PIP, collide=False)
    b.sphere([64.6, y1 + 0.05, 1.5], [3.2, 0.1, 3.2], PIP, collide=False)
    b.box([63.4, y1 + 0.05, 0.0], [3.0, 0.1, 3.0], PIP, collide=False, r=[0.0, math.pi / 4.0, 0.0])
    b.box([66.8, y1 + 0.05, 0.0], [2.4, 0.1, 0.7], PIP, collide=False)
    b.box([67.6, y1 + 0.05, 0.0], [0.8, 0.1, 2.2], PIP, collide=False)
    for zz in (-8.4, 8.4):
        b.box([78.6, y1 + 0.05, zz], [1.6, 0.08, 0.3], PIP, collide=False)
        b.box([78.0, y1 + 0.05, zz - 0.4], [0.3, 0.08, 1.2], PIP, collide=False, r=[0.0, 0.3, 0.0])
        b.box([78.0, y1 + 0.05, zz + 0.4], [0.3, 0.08, 1.2], PIP, collide=False, r=[0.0, -0.3, 0.0])
    # the packs of cards for steps
    b.box([72.25, y1 + 1.25, 0.0], [4.5, 2.5, 6.5], "#c8302a", studs=True)
    b.box([72.25, y1 + 1.25, 0.0], [4.6, 0.8, 6.6], CARD, collide=False)
    b.box([77.5, y1 + 2.5, 0.0], [4.0, 5.0, 6.5], "#2a5ad8", studs=True)
    b.box([77.5, y1 + 3.0, 0.0], [4.1, 0.8, 6.6], CARD, collide=False)
    # the jack and the queen standing guard on the ace's corners
    _card(b, 65.0, y1, -9.2, 5.6, 8.0, "z", back="#c8302a", face=-1.0)
    _card(b, 65.0, y1, 9.2, 5.6, 8.0, "z", back="#c8302a", face=1.0)
    for zc, inner in ((-9.2, 1.0), (9.2, -1.0)):
        fz = zc + inner * 0.23
        b.box([65.0, y1 + 5.4, fz], [2.0, 2.0, 0.06], YELLOW, collide=False)
        b.box([65.0, y1 + 3.6, fz], [3.0, 1.2, 0.06], RED, collide=False)
        b.box([65.0, y1 + 6.7, fz], [2.4, 0.6, 0.06], GOLD, collide=False)
    # tier two: the finish, a great card on four more
    y2 = 71.5
    c.deck(82.0, 96.0, -9.0, 9.0, y2, colour=CARD, trim=CARD_EDGE)
    _card(b, 82.4, 57.5, 0.0, 17.2, 12.8, "x", back=BLUE, face=-1.0)
    _card(b, 95.6, 57.5, 0.0, 17.2, 12.8, "x", back=BLUE, face=1.0)
    _card(b, 89.0, 57.5, 8.6, 12.4, 12.8, "z", back=RED, face=1.0)
    _card(b, 89.0, 57.5, -8.6, 12.4, 12.8, "z", back=RED, face=-1.0)
    # low walls of cards along the finish's sides, so that a shove at the
    # line does not throw you off the castle
    for side in (-1.0, 1.0):
        b.box([89.0, y2 + 3.0, side * 8.75], [12.0, 6.0, 0.4], CARD)
        b.box([89.0, y2 + 3.0, side * 8.98], [11.0, 5.0, 0.06], RED if side > 0 else BLUE, collide=False)
        b.box([89.0, y2 + 3.0, side * 8.98 + side * 0.04], [3.0, 3.0, 0.06], CARD, collide=False,
              r=[0.0, 0.0, math.pi / 4.0])
    # the King of Hearts standing at the back of the finish
    b.box([95.4, y2 + 8.5, 0.0], [0.4, 17.0, 12.0], CARD)
    b.box([95.17, y2 + 8.5, 0.0], [0.06, 15.8, 10.8], "#fff4e0", collide=False)
    b.sphere([95.1, y2 + 9.6, -1.4], [0.1, 3.0, 3.0], RED, collide=False)
    b.sphere([95.1, y2 + 9.6, 1.4], [0.1, 3.0, 3.0], RED, collide=False)
    b.box([95.1, y2 + 8.4, 0.0], [0.1, 2.8, 2.8], RED, collide=False, r=[math.pi / 4.0, 0.0, 0.0])
    b.box([95.1, y2 + 13.4, 0.0], [0.1, 1.6, 4.0], GOLD, collide=False, material="metal")
    for k in range(3):
        b.box([95.1, y2 + 14.6, -1.5 + k * 1.5], [0.1, 1.0, 0.5], GOLD, collide=False, material="metal")
    for zz in (-4.6, 4.6):
        b.box([95.1, y2 + 15.0, zz], [0.1, 1.6, 0.35], RED, collide=False)
        b.box([95.1, y2 + 15.4, zz + (0.35 if zz < 0 else -0.35)], [0.1, 0.35, 0.7], RED, collide=False)
    b.rig("gamenight_trophy", 92.0, y2, 0.0, yaw=-math.pi / 2.0)
    b.rig("gamenight_letters", 93.0, y2, -6.5, yaw=-math.pi / 2.0, words="WIN|PLAY|GAME|NIGHT", seed=2.0)
    b.rig("gamenight_meeple", 84.0, y2, 7.5, yaw=math.pi / 2.0, col=YELLOW, seed=8.0)
    b.rig("gamenight_meeple", 70.0, y1, -8.2, yaw=math.pi / 2.0, col=RED, seed=9.0)
    b.rig("gamenight_cards", 74.0, 86.0, 20.0, r=10.0, n=9, seed=4.0)
    b.rig("gamenight_cards", 100.0, 80.0, -22.0, r=8.0, n=6, seed=5.0)
    return cup


# ============================================================= the tables
def _tables(b: ArenaArea, rng: random.Random) -> None:
    """The other games about the sky, each on its own round of baize."""
    # chips and dice, and a line of dominoes standing ready to fall
    _islet(b, -122.0, 16.0, 44.0, 16.0, rng)
    for k, (x, z) in enumerate(((-130.0, 36.0), (-126.0, 38.5), (-128.5, 40.5), (-112.0, 52.0), (-109.0, 49.0))):
        _chips(b, x, 16.0, z, 6 + (k * 3) % 7, rng)
    b.rig("gamenight_dominoes", -134.0, 16.0, 50.0, yaw=math.pi / 2.0, n=12, sp=2.2, h=4.8, seed=1.0)
    b.rig("gamenight_dice", -116.0, 16.0, 38.0, s=3.2, seed=6.0, r=0.0, rest=1)
    b.rig("gamenight_chips", -112.0, 16.0 + 0.4 * 6, 52.0, r=3.0, seed=7.0)
    # Chinese chequers: the star of holes, the marbles rolling about it
    _islet(b, -78.0, 18.0, -48.0, 14.0, rng)
    for k in range(6):
        a = k * math.pi / 3.0
        b.box([-78.0 + math.cos(a) * 6.4, 18.06, -48.0 + math.sin(a) * 6.4], [5.6, 0.12, 5.6],
              (RED, YELLOW, GREEN, BLUE, "#a83ad8", "#ff9a2a")[k], collide=False, r=[0.0, a + math.pi / 4.0, 0.0])
    b.cyl([-78.0, 18.05, -48.0], [12.0, 0.1, 12.0], "#f4ecd8", collide=False)
    for k in range(21):
        a, rr = k * 2.39996, 1.2 * math.sqrt(k)
        b.cyl([-78.0 + math.cos(a) * rr, 18.12, -48.0 + math.sin(a) * rr], [0.6, 0.06, 0.6], "#8a7a6a",
              collide=False)
    b.rig("gamenight_marbles", -78.0, 18.2, -48.0, r=7.5, n=10, seed=2.0)
    b.rig("gamenight_dominoes", -98.0, 18.0, -56.0, yaw=0.3, n=10, sp=2.0, h=4.2, seed=2.0)
    # the tower of wooden blocks, and the sand timer
    _islet(b, -18.0, 24.0, 46.0, 13.0, rng)
    for layer in range(14):
        ly = 24.0 + 0.45 + layer * 0.9
        for k in range(3):
            if layer == 8 and k == 1:
                continue
            off = (k - 1) * 1.55
            if layer % 2:
                b.box([-22.0 + off, ly, 46.0], [1.5, 0.9, 4.6], "#e8c890" if (layer + k) % 2 else "#d8b070")
            else:
                b.box([-22.0, ly, 46.0 + off], [4.6, 0.9, 1.5], "#e8c890" if (layer + k) % 2 else "#d8b070")
    b.rig("gamenight_jenga", -22.0, 24.0 + 0.45 + 8 * 0.9, 46.0, along=0.0, seed=1.0)
    b.box([-11.0, 24.3, 42.0], [5.0, 0.6, 5.0], WALNUT)
    b.rig("gamenight_timer", -11.0, 24.6, 42.0, s=1.3, seed=1.0)
    b.rig("gamenight_dice", -12.0, 24.0, 52.0, s=3.0, seed=8.0, r=0.0, rest=1)
    # the word game: a rack of letter tiles, a score pad and its pencil
    _islet(b, 16.0, 30.0, -46.0, 13.0, rng)
    b.box([16.0, 30.5, -44.0], [14.0, 1.0, 2.6], WALNUT)
    b.rig("gamenight_letters", 16.0, 31.0, -43.4, yaw=0.0, words="GAME|NIGHT|ROLL|DICE|PLAY", seed=1.0)
    b.box([10.0, 30.1, -52.0], [7.0, 0.2, 9.0], CARD, collide=False)
    for k in range(6):
        b.box([10.0, 30.22, -55.6 + k * 1.4], [6.0, 0.04, 0.12], "#8ab0e8", collide=False)
    b.cyl([16.0, 30.6, -53.0], [1.0, 9.0, 1.0], YELLOW, collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.cone([21.2, 30.6, -53.0], [1.0, 1.4, 1.0], "#e8c890", collide=False, r=[0.0, 0.0, -math.pi / 2.0])
    b.cyl([11.0, 30.6, -53.0], [1.0, 1.0, 1.0], "#ff8ab8", collide=False, r=[0.0, 0.0, math.pi / 2.0])
    b.rig("gamenight_meeple", 22.0, 30.0, -40.0, yaw=0.0, col="#a83ad8", seed=10.0)
    # chips and another tower by the castle, cards blowing about it
    _islet(b, 66.0, 40.0, 42.0, 14.0, rng)
    for k, (x, z) in enumerate(((60.0, 36.0), (63.0, 38.0), (72.0, 48.0), (58.0, 47.0))):
        top = _chips(b, x, 40.0, z, 5 + (k * 4) % 7, rng)
        if k == 2:
            b.rig("gamenight_chips", x, top, z, r=3.0, seed=11.0)
    for layer in range(9):
        ly = 40.0 + 0.45 + layer * 0.9
        for k in range(3):
            if layer == 5 and k == 0:
                continue
            off = (k - 1) * 1.55
            if layer % 2:
                b.box([70.0 + off, ly, 38.0], [1.5, 0.9, 4.6], "#e8c890" if (layer + k) % 2 else "#d8b070")
            else:
                b.box([70.0, ly, 38.0 + off], [4.6, 0.9, 1.5], "#e8c890" if (layer + k) % 2 else "#d8b070")
    b.rig("gamenight_jenga", 70.0, 40.0 + 0.45 + 5 * 0.9, 38.0, along=1.0, off=-1.55, seed=2.0)
    b.box([60.0, 40.3, 46.0], [4.4, 0.6, 4.4], WALNUT)
    b.rig("gamenight_timer", 60.0, 40.6, 46.0, s=1.1, seed=2.0)
    b.rig("gamenight_dominoes", 52.0, 40.0, 34.0, yaw=math.pi / 2.0, n=8, sp=2.1, h=4.4, seed=3.0)
    # dice tumbling high over it all
    b.rig("gamenight_dice", -40.0, 70.0, -30.0, s=5.0, seed=3.0, r=6.0)
    b.rig("gamenight_dice", 50.0, 90.0, -20.0, s=4.4, seed=4.0, r=5.0)
    b.rig("gamenight_cards", -24.0, 62.0, 26.0, r=9.0, n=7, seed=3.0)


def _backdrop(b: ArenaArea, rng: random.Random) -> None:
    """The game's own box standing on its end beyond the finish, its lid
    printed GAME NIGHT; cards and chips drifting through the cloud below."""
    x = 166.0
    b.box([x, 40.0, 0.0], [6.0, 64.0, 90.0], "#c8302a", collide=False)
    b.box([x - 3.05, 40.0, 0.0], [0.1, 60.0, 86.0], "#2a2a6a", collide=False)
    b.box([x - 3.1, 40.0, 0.0], [0.1, 6.0, 86.0], YELLOW, collide=False)
    # the letters: GAME over NIGHT, each one a few bars of gold
    font = {
        "G": ((0, 2, 4, 1), (0, 0, 1, 5), (0, 0, 4, 1), (3, 0, 1, 2), (2, 2, 2, 1)),
        "A": ((0, 0, 1, 5), (3, 0, 1, 5), (0, 4, 4, 1), (0, 2, 4, 1)),
        "M": ((0, 0, 1, 5), (4, 0, 1, 5), (1, 3, 1, 1), (3, 3, 1, 1), (2, 2, 1, 1)),
        "E": ((0, 0, 1, 5), (0, 4, 4, 1), (0, 2, 3, 1), (0, 0, 4, 1)),
        "N": ((0, 0, 1, 5), (4, 0, 1, 5), (1, 3, 1, 1), (2, 2, 1, 1), (3, 1, 1, 1)),
        "I": ((1, 0, 1, 5), (0, 0, 3, 1), (0, 4, 3, 1)),
        "H": ((0, 0, 1, 5), (3, 0, 1, 5), (0, 2, 4, 1)),
        "T": ((2, 0, 1, 5), (0, 4, 5, 1)),
    }
    widths = {"G": 4, "A": 4, "M": 5, "E": 4, "N": 5, "I": 3, "H": 4, "T": 5}
    for word, base in (("GAME", 52.0), ("NIGHT", 24.0)):
        cell = 2.2
        total = sum(widths[ch] + 1 for ch in word) - 1
        z = -total * cell / 2.0
        for ch in word:
            for idx, (cx, cy, w, h) in enumerate(font[ch]):
                th = 0.16 + 0.04 * idx
                b.box([x - 3.1 - th / 2.0, base + (cy + h / 2.0) * cell, z + (cx + w / 2.0) * cell],
                      [th, h * cell, w * cell], YELLOW if word == "GAME" else "#ffffff", collide=False)
            z += (widths[ch] + 1) * cell
    # big cards drifting down through the cloud
    for k in range(10):
        a = rng.uniform(0.0, math.tau)
        rr = rng.uniform(90.0, 150.0)
        x2, z2 = math.cos(a) * rr * 0.9, math.sin(a) * rr * 0.75
        if -60.0 < z2 < 60.0 and x2 > -160.0:
            z2 = 70.0 if z2 >= 0.0 else -70.0
        b.box([x2, rng.uniform(-6.0, 12.0), z2], [9.0, 0.3, 12.6], CARD, collide=False,
              r=[rng.uniform(-0.6, 0.6), rng.uniform(0.0, math.pi), rng.uniform(-0.6, 0.6)])


def _sky(b: ArenaArea, rng: random.Random) -> None:
    """An evening sky: rose and violet cloud below, the first stars."""
    for k in range(26):
        a = k / 26.0 * math.tau + rng.uniform(-0.1, 0.1)
        rr = rng.uniform(60.0, 170.0)
        x, z = math.cos(a) * rr, math.sin(a) * rr * 0.8
        b.sphere([x, rng.uniform(-24.0, -12.0), z], [rng.uniform(30.0, 60.0), rng.uniform(6.0, 12.0),
                                                     rng.uniform(24.0, 44.0)],
                 rng.choice(("#f4c8d8", "#e8b8d0", "#d8c0e8", "#f8d8c8")))
    b.rig("gamenight_stars", 0.0, 120.0, 0.0, n=60, r=170.0)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(4242)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    _backdrop(b, rng)
    _tables(b, rng)
    c = Course(b, THEME)
    c.start(-150.0, 24.0, 0.0, math.pi / 2.0, width=28.0, depth=18.0)
    _start(c, rng)
    _dominoes(c, rng)
    rooks = _chessboard(c, rng)
    dice1 = _cp1(c, rng)
    sl = _snakes(c, rng)
    cup = _castle(c, rng)
    y = CB_Y
    c.node(-94.6, y, 0.0, WALK, haz=rooks[0])
    c.node(-85.5, y, 0.0, WALK, haz=rooks[1])
    c.node(-76.3, y, 0.0, WALK, haz=rooks[2])
    c.node(-67.1, y, 0.0, WALK, haz=rooks[3])
    c.node(-57.6, y, 0.0, WALK, haz=dice1)
    c.checkpoint(-55.0, y, 0.0, "the chessboard", yaw=math.pi / 2.0, r=5.0)
    c.power(-51.0, y, 3.5)
    c.node(-46.2, y, 0.0, JUMP)
    ly, hy = SL_LO[2], SL_HI[2]
    c.node(-37.0, ly, -0.5, WALK, haz=sl["dice"])
    c.node(-16.2, ly, 0.0, WALK, portal=sl["portals"])
    c.node(0.5, hy, 0.0)
    c.node(1.5, hy, -5.5, WALK, haz=sl["spinner"])
    c.node(25.0, hy, -2.5)
    c.checkpoint(27.0, hy, 0.0, "the snakes and ladders", yaw=math.pi / 2.0, r=4.5)
    c.power(22.0, hy, 9.0)
    c.node(28.8, hy, 0.0, WALK, cannon=cup)
    c.node(66.0, 64.0, 0.0)
    c.node(67.0, 64.0, 0.0, JUMP)
    c.node(72.25, 66.5, 0.0, JUMP)
    c.node(77.5, 69.0, 0.0, JUMP)
    c.node(84.5, 71.5, 0.0)
    c.checkpoint(88.0, 71.5, 0.0, "the King of Hearts", r=5.5, finish=True, yaw=math.pi / 2.0)
    c.node(88.5, 71.5, 0.5)
    b.camera(-172.0, 40.0, 18.0, -120.0, 28.0, 0.0)
    b.camera(-106.0, 56.0, 30.0, -78.0, 34.0, 0.0)
    b.camera(-50.0, 62.0, -34.0, -20.0, 40.0, 0.0)
    b.camera(-6.0, 74.0, 30.0, 16.0, 52.0, 0.0)
    b.camera(46.0, 84.0, -30.0, 80.0, 66.0, 0.0)
    for name, x, z in (("the game box", -150.0, 0.0), ("the dominoes", -118.0, 0.0), ("the chessboard", -78.0, 0.0),
                       ("the snakes and ladders", -24.0, 0.0), ("the spinner", 14.0, 0.0),
                       ("the dice cup", 36.0, 0.0), ("the castle of cards", 71.0, 0.0),
                       ("the King of Hearts", 89.0, 0.0)):
        b.landmark(x, z, name)
    c.done(fall_y=12.0, twist="dice_roll", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=210.0, accent="#ffd23a")
