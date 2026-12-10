"""Music Box Symphony: a music box the size of a cathedral, open in the
twilight sky, the great mirror in its lid catching the last of the sun --
a grand piano beside it with its lid propped, its keyboard climbing a
scale, a metronome ticking in the gap between them, a ballerina turning
on her stage and a bandstand of organ pipes on top of it all.

The course leaves the overture on an open book of sheet music, leaps the
notes up the staff, runs the keyboard as the piano's **hammers** punch out
of its case across the keys (time them, or hug the keys' far edge; the
pianist's bench underneath catches a misstep), rides the **metronome**'s
weight over the top of its swing to the music box's end, keeps its feet on
the turning **cylinder** as its pins pluck the comb (fall and you are in
the works), crosses the jewel tray's velvet, dances the **note floor** --
the conductor calls a note, and every tile of another colour drops away --
gets round the ballerina's stage as her ribbon sweeps it, and is drummed up
off a snare and the timpani to the bandstand.

The twist: **CRESCENDO** -- the orchestra swells and everything quickens:
the notes are called nearly twice as fast, the hammers and the metronome
race.

    start (-152,24,96) -> the staff (notes) -> the keyboard (hammers) -> CP1 (-80,36,23.5)
    the metronome (swing) -> the cylinder (rolling) -> the jewel tray -> CP2 (-4,36,-30)
    the note floor (colours) -> the ballerina's stage -> CP3 (110,40,-31)
    the snare -> the timpani -> FINISH the bandstand (140,64,-64)
"""
from __future__ import annotations

import math
import random

from ..kit import ArenaArea, letters
from .common import DECK_T, JUMP, PAD, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#24185a", "horizon": "#ff9ac0", "sun": [-0.62, 0.14, 0.55], "clouds": 0.45, "tint": "#ffe4f0"}
AMBIENT = "#b8a4cc"
GROUND = "#3a2a5a"
FOG = 760.0

ROSE = "#7a2a1c"
ROSE_LIGHT = "#9a4228"
ROSE_DARK = "#4a160e"
GOLD = "#e8c060"
GOLD_DARK = "#b8902a"
IVORY = "#f8f0dc"
EBONY = "#1a1418"
VELVET = "#a01e44"
PEARL = "#ece4f4"
STEEL = "#c8ccd8"
PAPER = "#fffaf0"
INK = "#1a1a24"
BRASS = "#d8a838"
COPPER = "#c8703a"
SPRUCE = "#e0b070"
COVER = "#a8202a"
GLASS = "#d8f0ff"
NOTES = ("#ff3a4a", "#ffd23a", "#3aa8ff", "#b06aff")      # C, E, G, B: the note floor's colours
CLOUD_PINK = "#ffd8e8"
# the piano's hammers: (z, the keys' height there)
HAMMERS = ((85.0, 30.0), (77.0, 30.0), (64.0, 32.0), (56.0, 32.0), (43.0, 34.0), (35.0, 34.0))

THEME = {
    "deck": ROSE_LIGHT, "trim": GOLD, "trim_m": "metal", "under": ROSE_DARK, "post": ROSE_DARK,
    "stone_a": IVORY, "stone_b": PEARL, "rail": GOLD, "arch": VELVET,
    "finish": GOLD, "glow": "#ffe8b0", "pad": GOLD, "boost": "#ff7ac8",
    "belt": BRASS, "roller": STEEL, "hub": GOLD_DARK, "start": "#f0e4c8",
    "gate": "#ff7ac8", "look": "pins", "ring": GOLD, "grate": STEEL,
}


# ================================================================ helpers
def _post(b: ArenaArea, x: float, z: float, y0: float, y1: float, w: float = 1.2, colour: str = GOLD) -> None:
    b.box([x, (y0 + y1) / 2.0, z], [w, y1 - y0, w], colour, material="metal")


def _dentils(b: ArenaArea, face: str, at: float, u0: float, u1: float, v: float, pitch: float = 2.4) -> None:
    """A row of gold dentils (little blocks) along the top of a face of the
    box, under its rim -- ``face`` and ``at`` as for _inlay, ``v`` their
    middle height."""
    out = {"z+": 1.0, "z-": -1.0, "x+": 1.0, "x-": -1.0}[face]
    n = int((u1 - u0) / pitch)
    for k in range(n):
        u = u0 + (k + 0.5) * (u1 - u0) / n
        if face[0] == "z":
            b.box([u, v, at + out * 0.25], [pitch * 0.5, 0.9, 0.5], GOLD, collide=False, material="metal")
        else:
            b.box([at + out * 0.25, v, u], [0.5, 0.9, pitch * 0.5], GOLD, collide=False, material="metal")


def _inlay(b: ArenaArea, face: str, at: float, u0: float, u1: float, v0: float, v1: float, n: int,
           gap: float = 1.8) -> None:
    """``n`` inlaid panels along a face of the box: a gold frame and a
    mother-of-pearl lozenge in each.  ``face`` is the way the face looks
    ("z+", "z-", "x+", "x-"), ``at`` its plane; ``u`` runs along it (x on a
    z face, z on an x face) and ``v`` is the height."""
    out = {"z+": 1.0, "z-": -1.0, "x+": 1.0, "x-": -1.0}[face]
    on_z = face[0] == "z"
    w = (u1 - u0 - gap * (n + 1)) / n
    h = v1 - v0
    depth, t = 0.12, 0.5

    def put(u: float, v: float, su: float, sv: float, colour: str, **kw) -> None:
        if on_z:
            b.box([u, v, at + out * depth / 2.0], [su, sv, depth], colour, collide=False, **kw)
        else:
            b.box([at + out * depth / 2.0, v, u], [depth, sv, su], colour, collide=False, **kw)

    for k in range(n):
        a = u0 + gap + k * (w + gap)
        cu, cv = a + w / 2.0, (v0 + v1) / 2.0
        put(cu, v1 - t / 2.0, w, t, GOLD, material="metal")
        put(cu, v0 + t / 2.0, w, t, GOLD, material="metal")
        put(a + t / 2.0, cv, t, h - 2.0 * t, GOLD, material="metal")
        put(a + w - t / 2.0, cv, t, h - 2.0 * t, GOLD, material="metal")
        s = min(w, h) * 0.42
        put(cu, cv, s, s, PEARL, r=[0.0, 0.0, math.pi / 4.0] if on_z else [math.pi / 4.0, 0.0, 0.0])


def _note_head(c: Course, x: float, y: float, z: float, k: int) -> None:
    """A note to stand on: a black head (studded), its stem hanging off its
    left side (a note above the middle line hangs its stem), a flag at its
    foot on the quavers, a short ledger line through it."""
    b = c.b
    b.cyl([x, y - DECK_T / 2.0, z], [6.4, DECK_T, 5.2], INK, studs=True)
    b.cyl([x, y - DECK_T - 0.4, z], [5.2, 0.8, 4.2], "#2a2a38", collide=False)
    sx = x - 2.6
    b.box([sx, y - DECK_T - 4.0, z], [0.5, 8.0, 0.5], INK)
    if k % 2:
        b.box([sx + 1.2, y - DECK_T - 7.6, z], [2.4, 0.5, 0.4], INK, collide=False)
        b.box([sx + 1.8, y - DECK_T - 7.1, z], [1.2, 0.5, 0.4], INK, collide=False)
    b.box([x, y - DECK_T / 2.0, z], [9.0, 0.3, 0.3], INK, collide=False)


# ============================================================ the overture
def _book(c: Course, rng: random.Random) -> None:
    """The open book of sheet music the start deck stands on: its red
    cover, two pages with their staves printed (and the notes on them), a
    ribbon marker, the quill and the ink pot, the candlestick lighting it
    and the conductor's podium."""
    b = c.b
    y = 22.8
    b.box([-152.0, y - 1.6, 96.0], [25.0, 1.2, 53.0], COVER)
    b.box([-152.0, y - 1.6, 96.0], [25.6, 1.0, 1.4], GOLD, collide=False, material="metal")
    for z0, z1 in ((70.0, 82.0), (110.0, 122.0)):
        b.box([-152.0, y - 0.5, (z0 + z1) / 2.0], [24.0, 1.0, z1 - z0], PAPER, studs=True)
    for x0, x1 in ((-164.0, -161.0), (-143.0, -140.0)):
        b.box([(x0 + x1) / 2.0, y - 0.5, 96.0], [x1 - x0, 1.0, 28.0], PAPER)
    # the staves printed on the pages, a few notes on each
    for z0 in (71.2, 76.4, 111.0, 116.2):
        for k in range(5):
            b.box([-152.0, y + 0.02, z0 + k * 0.9], [21.0, 0.04, 0.2], INK, collide=False)
        for j in range(6):
            nx = -160.0 + j * 3.2 + rng.uniform(-0.4, 0.4)
            nz = z0 + rng.choice((0.45, 0.9, 1.35, 1.8, 2.25, 2.7))
            b.box([nx, y + 0.05, nz], [1.0, 0.1, 0.7], INK, collide=False)
            b.box([nx + 0.4, y + 0.05, nz + 1.1], [0.15, 0.1, 2.0], INK, collide=False)
    # the ribbon marker hanging out of the spine
    b.box([-164.55, y - 7.6, 96.0], [0.1, 11.0, 1.2], "#e8304a", collide=False)
    b.box([-164.55, y - 13.4, 95.6], [0.1, 0.6, 0.6], "#e8304a", collide=False)
    b.box([-164.55, y - 13.4, 96.4], [0.1, 0.6, 0.6], "#e8304a", collide=False)
    # the quill lying across the left page, the ink pot by it
    b.box([-153.0, y + 0.25, 79.0], [18.0, 0.5, 0.5], "#f4ecd8")
    vanes = ((1.2, 0.8), (1.6, 1.4), (1.6, 1.9), (1.6, 2.2), (1.6, 2.2), (1.6, 1.8), (1.4, 1.2))
    x = -160.0
    for j, (half, hw) in enumerate(vanes):
        b.box([x + half, y + 0.15, 79.0], [half * 2.0, 0.2, hw * 2.0], "#fffcf4" if j % 2 else "#e8e0f0")
        x += half * 2.0
    b.box([-143.6, y + 0.25, 79.0], [1.6, 0.4, 0.4], GOLD, material="metal")
    b.cyl([-146.0, y + 1.5, 74.0], [5.0, 3.0, 5.0], INK)
    b.cyl([-146.0, y + 3.6, 74.0], [3.0, 1.2, 3.0], INK)
    b.cyl([-146.0, y + 4.35, 74.0], [3.4, 0.3, 3.4], GOLD, collide=False, material="metal")
    b.cyl([-146.0, y + 1.5, 74.0], [5.2, 0.4, 5.2], GOLD, collide=False, material="metal")
    # the candlestick on the right page
    cx, cz = -146.0, 118.0
    b.cyl([cx, y + 0.3, cz], [3.4, 0.6, 3.4], GOLD, material="metal")
    b.cyl([cx, y + 3.6, cz], [0.8, 6.0, 0.8], GOLD, material="metal")
    b.box([cx, y + 6.85, cz], [7.0, 0.5, 0.5], GOLD, material="metal")
    for dx in (-3.0, 0.0, 3.0):
        b.cyl([cx + dx, y + 7.35, cz], [1.3, 0.5, 1.3], GOLD, material="metal")
        b.cyl([cx + dx, y + 9.1, cz], [0.8, 3.0, 0.8], IVORY)
    b.rig("musicbox_candle", cx, y + 10.6, cz, n=3, gap=3.0)
    # the conductor's podium on the right page
    b.box([-158.0, y + 0.6, 116.0], [6.0, 1.2, 6.0], ROSE_DARK)
    b.box([-158.0, y + 0.9, 112.9], [6.2, 0.4, 0.2], GOLD, collide=False, material="metal")
    b.rig("musicbox_conductor", -158.0, y + 1.2, 116.0, yaw=math.pi / 2.0, big=1)


def _staff(c: Course, x0: float, x1: float, z: float) -> None:
    """The staff the notes ride on, hung in the air behind them: five
    lines strung between bar lines, a treble clef at its start."""
    b = c.b
    lines = [22.0 + k * 2.4 for k in range(5)]
    bars = (x0, (x0 + x1) / 2.0, x1)
    for x in bars:
        b.box([x, 26.8, z], [0.6, 10.8, 0.6], INK)
    for a, e in zip(bars, bars[1:]):
        for y in lines:
            b.box([(a + e) / 2.0, y, z], [e - a - 0.6, 0.25, 0.25], INK, collide=False)
    # the clef: its stroke, the spiral round the G line, the loop at the
    # top and the curl at the foot
    cx = x0 + 3.2
    b.box([cx, 26.6, z - 0.3], [0.6, 14.0, 0.4], INK, collide=False)
    for k in range(16):
        a = k / 16.0 * math.tau
        b.box([cx + math.cos(a) * 2.2, 24.4 + math.sin(a) * 2.2, z - 0.3], [0.9, 0.9, 0.4], INK, collide=False)
    for k in range(9):
        a = math.pi * (0.0 + k / 8.0)
        b.box([cx + 0.9 + math.cos(a) * 1.0, 33.0 + math.sin(a) * 1.4, z - 0.3], [0.7, 0.7, 0.4], INK,
              collide=False)
    for k in range(7):
        a = math.pi * (1.0 + k / 6.0)
        b.box([cx - 0.9 + math.cos(a) * 0.9, 19.8 + math.sin(a) * 0.9, z - 0.3], [0.7, 0.7, 0.4], INK,
              collide=False)
    b.sphere([cx - 1.8, 19.8, z - 0.3], [1.3, 1.3, 0.6], INK, collide=False)
    # a bar of notes printed on the staff itself (on the lines, in the spaces)
    for k, (nx, step) in enumerate(((x0 + 10.0, 1), (x0 + 14.0, 3), (x0 + 18.0, 5), (x0 + 22.0, 4),
                                    ((x0 + x1) / 2.0 + 5.0, 2), ((x0 + x1) / 2.0 + 9.0, 6),
                                    ((x0 + x1) / 2.0 + 13.0, 7), ((x0 + x1) / 2.0 + 17.0, 5))):
        ny = 22.0 + step * 1.2
        b.cyl([nx, ny, z - 0.2], [2.0, 0.5, 1.5], INK, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        b.box([nx + 0.9, ny + 3.2, z - 0.2], [0.3, 6.0, 0.3], INK, collide=False)
        if k % 2:
            b.box([nx + 1.6, ny + 5.8, z - 0.2], [1.4, 0.4, 0.3], INK, collide=False)


def _notes(c: Course) -> None:
    """The staff of notes from the overture up to the keyboard."""
    notes = ((-136.0, 25.5, 96.0), (-127.0, 27.5, 92.0), (-118.0, 26.5, 98.0), (-109.0, 29.5, 94.0),
             (-100.0, 31.5, 99.0), (-92.0, 30.5, 90.0))
    for k, (x, y, z) in enumerate(notes):
        _note_head(c, x, y, z, k)
        c.node(x, y, z, JUMP)
    _staff(c, -138.0, -86.0, 106.0)
    c.power(-109.0, 29.5, 94.0)


# ============================================================ the keyboard
def _keyboard(c: Course) -> list:
    """The keyboard climbing a scale: three octaves of ivory keys, each two
    higher than the one before, the black keys along the case side, the
    case behind them with the hammers punching out of it across the keys,
    and the pianist's bench below their far edge."""
    b = c.b
    octaves = ((92.0, 30.0), (71.0, 32.0), (50.0, 34.0))
    b.box([-80.0, 25.4, 60.5], [12.0, 2.8, 63.0], "#2a1a14")
    for zo, y in octaves:
        for k in range(7):
            z0 = zo - (k + 1) * 3.0
            b.box([-80.0, y - DECK_T / 2.0, z0 + 1.5], [12.0, DECK_T, 2.9], IVORY, studs=True)
            depth = y - DECK_T - 26.8
            b.box([-80.0, 26.8 + depth / 2.0, z0 + 1.5], [11.0, depth, 2.6], "#3a2418")
            if k in (0, 1, 3, 4, 5):
                b.box([-77.0, y + 0.7, z0], [6.0, 1.4, 1.4], EBONY, studs=True)
    # the cheek block at the top end, gold-stamped
    b.box([-80.0, 29.5, 93.5], [12.6, 7.0, 3.0], EBONY)
    b.box([-80.0, 31.2, 95.06], [6.0, 2.4, 0.12], GOLD, collide=False, material="metal")
    # the case wall (the fallboard) the hammers punch out of, a dark slot
    # where each comes out, the maker's name in gold over them
    b.box([-73.0, 34.0, 61.9], [2.0, 16.0, 65.8], EBONY)
    hammers = []
    for k, (zh, yh) in enumerate(HAMMERS):
        hammers.append(c.puncher(-74.0, yh, zh, -1.0, 0.0, reach=9.5, w=3.6, h=3.2, lift=1.6, depth=2.0,
                                 period=2.6, phase=k * 0.43, look="hammer"))
        b.box([-74.03, yh + 3.2, zh], [0.06, 3.8, 4.2], "#3a2a30", collide=False)
    letters(b, -74.0, 40.0, 61.0, "SYMPHONY", 2.2, EBONY, GOLD, facing="x-")
    b.box([-73.0, 42.1, 62.0], [2.4, 0.2, 66.4], GOLD, collide=False, material="metal")
    # the pianist's bench: a velvet cushion buttoned in gold, on ebony legs
    bx0, bx1, bz0, bz1, by = -99.0, -91.0, 34.0, 86.0, 25.0
    b.box([(bx0 + bx1) / 2.0, by - 0.8, (bz0 + bz1) / 2.0], [bx1 - bx0, 1.6, bz1 - bz0], VELVET, studs=True)
    b.box([(bx0 + bx1) / 2.0, by - 2.2, (bz0 + bz1) / 2.0], [bx1 - bx0 + 0.4, 1.2, bz1 - bz0 + 0.4], EBONY)
    for i in range(3):
        for j in range(10):
            b.cyl([bx0 + 1.6 + i * 2.4, by + 0.03, bz0 + 2.6 + j * 5.2], [0.7, 0.06, 0.7], GOLD, collide=False,
                  material="metal")
    for x in (bx0 + 0.8, bx1 - 0.8):
        for z in (bz0 + 0.8, bz1 - 0.8):
            b.box([x, by - 6.8, z], [1.4, 8.0, 1.4], EBONY)
            b.sphere([x, by - 10.8, z], [2.0, 2.0, 2.0], GOLD, collide=False, material="metal")
    return hammers


def _piano(c: Course) -> None:
    """The grand piano behind the keyboard: its case, the soundboard and
    the gold plate with the strings over it, the lid propped open on its
    stick, its legs, the lyre and pedals -- and a toy on top."""
    b = c.b
    top = 37.0
    b.box([-60.0, (top + 18.0) / 2.0, 61.0], [24.0, top - 18.0, 62.0], EBONY)
    b.box([-45.0, (top + 18.0) / 2.0, 74.0], [6.0, top - 18.0, 36.0], EBONY)
    b.cyl([-48.0, (top + 18.0) / 2.0, 56.0], [16.0, top - 18.0, 16.0], EBONY)
    b.box([-41.9, top - 0.6, 74.0], [0.2, 0.6, 36.0], GOLD, collide=False, material="metal")
    b.box([-57.0, top - 0.6, 92.1], [30.0, 0.6, 0.2], GOLD, collide=False, material="metal")
    b.box([-60.0, 19.0, 30.0 - 0.1], [24.0, 0.6, 0.2], GOLD, collide=False, material="metal")
    # the soundboard, the plate over it and the holes in the plate
    b.box([-60.0, top + 0.05, 61.0], [23.0, 0.1, 61.0], SPRUCE, collide=False)
    b.box([-45.0, top + 0.05, 74.0], [5.6, 0.1, 35.6], SPRUCE, collide=False)
    b.box([-58.0, top + 0.2, 61.0], [18.0, 0.2, 54.0], GOLD, collide=False, material="metal")
    for k in range(6):
        b.cyl([-53.0 if k % 2 else -63.0, top + 0.33, 40.0 + k * 8.4], [3.2, 0.06, 3.2], SPRUCE, collide=False)
    b.rig("musicbox_strings", -58.0, top + 0.6, 61.0, w=16.0, d=52.0)
    # the lid, propped open away from the keys, gold on its edge, its stick
    lean = 1.03
    hx, hy = -71.5, top + 0.3
    ux, uy = math.sin(lean), math.cos(lean)
    b.box([hx + ux * 14.0, hy + uy * 14.0, 61.0], [1.0, 28.0, 60.0], EBONY, collide=False, r=[0.0, 0.0, -lean])
    b.box([hx + ux * 27.8, hy + uy * 27.8, 61.0], [1.1, 0.5, 60.2], GOLD, collide=False, r=[0.0, 0.0, -lean],
          material="metal")
    sx0, sy0 = -50.0, top
    sx1, sy1 = hx + ux * 20.0 + uy * 0.5, hy + uy * 20.0 - ux * 0.5
    stick = math.hypot(sx1 - sx0, sy1 - sy0)
    b.box([(sx0 + sx1) / 2.0, (sy0 + sy1) / 2.0, 74.0], [0.6, stick, 0.6], GOLD_DARK, collide=False,
          r=[0.0, 0.0, math.atan2(sx0 - sx1, sy1 - sy0)])
    # the legs and their casters
    for x, z in ((-66.0, 36.0), (-50.0, 88.0), (-46.0, 56.0)):
        b.box([x, 12.0, z], [2.6, 12.0, 2.6], EBONY)
        b.box([x, 17.0, z], [3.2, 1.4, 3.2], GOLD_DARK, material="metal")
        b.cyl([x, 5.6, z], [3.0, 0.8, 3.0], GOLD, material="metal")
        b.sphere([x, 4.6, z], [1.6, 1.6, 1.6], GOLD, collide=False, material="metal")
    # the lyre and its pedals
    for z in (59.5, 62.5):
        b.box([-64.0, 14.0, z], [0.6, 8.0, 0.6], GOLD, material="metal")
    b.box([-64.0, 9.4, 61.0], [3.0, 1.2, 6.0], EBONY)
    for z in (59.6, 61.0, 62.4):
        b.box([-66.2, 9.0, z], [2.4, 0.4, 0.8], GOLD, collide=False, material="metal")
    # the music desk behind the fallboard, its music, a candelabra
    b.box([-70.6, top + 2.2, 61.0], [0.4, 4.4, 16.0], EBONY, collide=False)
    for z in (56.0, 61.2, 66.4):
        b.box([-70.85, top + 2.4, z], [0.1, 3.6, 4.8], PAPER, collide=False)
        for k in range(4):
            b.box([-70.92, top + 1.4 + k * 0.6, z], [0.04, 0.1, 4.0], INK, collide=False)
    b.cyl([-44.0, top + 0.3, 40.0], [3.0, 0.6, 3.0], GOLD, material="metal")
    b.cyl([-44.0, top + 3.0, 40.0], [0.7, 5.0, 0.7], GOLD, material="metal")
    b.box([-44.0, top + 5.6, 40.0], [0.5, 0.5, 6.0], GOLD, material="metal")
    for dz in (-2.6, 0.0, 2.6):
        b.cyl([-44.0, top + 6.1, 40.0 + dz], [1.1, 0.5, 1.1], GOLD, material="metal")
        b.cyl([-44.0, top + 7.6, 40.0 + dz], [0.7, 2.5, 0.7], IVORY)
    b.rig("musicbox_candle", -44.0, top + 8.9, 40.0, n=3, gap=2.6, yaw=math.pi / 2.0)
    # the cymbal monkey left on the lid's end (an old toy that remembers)
    b.box([-46.0, top + 0.3, 86.0], [3.0, 0.6, 3.0], "#c83a2a")
    b.rig("musicbox_monkey", -46.0, top + 0.6, 86.0, yaw=-math.pi / 2.0)


# ================================================== the checkpoint, metronome
def _metronome(c: Course) -> int:
    """CP1's landing at the top of the keys, and the metronome: a mahogany
    pyramid with its scale, the rod standing on its pivot in front of it
    (the weight riding the rod is the swing)."""
    b = c.b
    y1 = 36.0
    c.deck(-90.0, -70.0, 18.0, 29.0, y1, colour=ROSE_LIGHT, trim=GOLD)
    b.box([-80.0, (y1 - DECK_T + 14.0) / 2.0, 23.5], [4.0, y1 - DECK_T - 14.0, 4.0], ROSE_DARK)
    b.sphere([-80.0, 14.0, 23.5], [5.0, 5.0, 5.0], GOLD, collide=False, material="metal")
    metro = c.swing((-80.0, y1, 15.2), (-80.0, y1, 0.8), length=20.0, period=4.4, inverted=True, look="metronome",
                    deck=(4.6, 4.6), reach=4.4, land=(-80.0, y1, -5.6))
    tiers = ((16.0, 0.0, 3.0, 14.0), (14.0, 3.0, 10.0, 12.0), (12.0, 10.0, 16.0, 10.0), (10.0, 16.0, 20.0, 8.0),
             (7.0, 20.0, 23.0, 6.0))
    for k, (w, ya, yb, d) in enumerate(tiers):
        b.box([-88.0, (ya + yb) / 2.0, 8.0], [w, yb - ya, d], ROSE if k else ROSE_DARK)
        b.box([-88.0, yb - 0.35, 8.0], [w + 0.2, 0.3, d + 0.2], GOLD, collide=False, material="metal")
    b.sphere([-88.0, 24.2, 8.0], [3.0, 3.0, 3.0], GOLD, material="metal")
    # the pivot's boss, and the scale on the face behind the rod
    b.box([-81.25, 17.34, 8.0], [3.5, 2.4, 2.4], GOLD, material="metal")
    b.box([-81.95, 13.0, 8.0], [0.1, 5.0, 7.0], IVORY, collide=False)
    for k in range(7):
        b.box([-81.87, 11.0 + k * 0.6, 8.0], [0.06, 0.16, 4.8 - k * 0.5], INK, collide=False)
    b.rig("musicbox_tick", -81.8, 15.0, 8.0, period=4.4)
    c.node(-83.0, 34.0, 32.0)
    c.node(-80.0, y1, 26.0)
    c.checkpoint(-80.0, y1, 23.5, "the keyboard", yaw=0.0, r=5.0)
    c.power(-86.0, y1, 20.0)
    c.node(-80.0, y1, 19.6, WALK, carry=metro)
    return metro


# ========================================================== the music box
def _box(c: Course) -> None:
    """The music box itself: its bed and gold feet, the solid west end the
    metronome sets you down on, the works pit (deep, the cylinder turning
    over it, a glass front so the works show), the jewel tray filling the
    east end, the back wall and the lid standing open with its mirror --
    and the inlay round it all."""
    b = c.b
    x0, x1, z0, z1 = -94.0, 42.0, -72.0, -2.0
    bed, top = 4.0, 36.0
    b.box([(x0 + x1) / 2.0, bed - 2.0, (z0 + z1) / 2.0], [x1 - x0, 4.0, z1 - z0], ROSE_DARK)
    b.box([(x0 + x1) / 2.0, bed - 4.6, (z0 + z1) / 2.0], [x1 - x0 + 1.0, 1.2, z1 - z0 + 1.0], GOLD,
          material="metal")
    for x in (x0 + 6.0, x1 - 6.0):
        for z in (z0 + 6.0, z1 - 6.0):
            b.sphere([x, bed - 8.0, z], [6.0, 6.0, 6.0], GOLD, material="metal", collide=False)
    # the west end: solid to its top, where the metronome sets you down
    b.box([-78.0, (bed + top - DECK_T) / 2.0, -36.0], [32.0, top - DECK_T - bed, 68.0], ROSE)
    c.deck(x0, -62.0, -70.0, z1, top, colour=ROSE_LIGHT, trim=GOLD, under=False, skip=("z0",))
    # the tray's block at the east end
    b.box([9.0, (bed + top - DECK_T) / 2.0, -36.0], [66.0, top - DECK_T - bed, 68.0], ROSE)
    c.deck(-24.0, x1, -70.0, z1, top, colour=VELVET, trim=GOLD, under=False, skip=("z0",))
    # the back wall, the lid standing on it, the mirror in the lid
    b.box([-26.0, (bed + top) / 2.0, -71.0], [136.0, top - bed, 2.0], ROSE)
    b.box([-26.0, top + 0.3, -71.0], [136.4, 0.6, 2.4], GOLD, collide=False, material="metal")
    lid_top = 104.0
    b.box([-26.0, (top + 0.6 + lid_top) / 2.0, -71.0], [136.0, lid_top - top - 0.6, 2.0], ROSE)
    b.box([-26.0, 70.0, -69.95], [120.0, 56.0, 0.1], "#dce6f2", collide=False, material="metal")
    b.box([-26.0, 98.6, -69.8], [124.0, 1.2, 0.2], GOLD, collide=False, material="metal")
    b.box([-26.0, 41.4, -69.8], [124.0, 1.2, 0.2], GOLD, collide=False, material="metal")
    for x in (-87.4, 35.4):
        b.box([x, 70.0, -69.8], [1.2, 56.0, 0.2], GOLD, collide=False, material="metal")
    b.box([-26.0, lid_top + 0.3, -71.0], [136.4, 0.6, 2.4], GOLD, collide=False, material="metal")
    b.rig("musicbox_glint", -26.0, 70.0, -69.7, w=118.0, h=54.0)
    letters(b, -26.0, 101.2, -70.0, "OPUS 14", 2.6, ROSE, GOLD, facing="z+")
    _inlay(b, "z-", z0, x0 + 2.0, -42.0, top + 6.0, lid_top - 4.0, 1, gap=2.0)
    _inlay(b, "z-", z0, -10.0, x1 - 2.0, top + 6.0, lid_top - 4.0, 1, gap=2.0)
    _clef(b, -26.0, 66.0, z0 - 0.88, 1.5, plane="xy")
    _dentils(b, "z-", z0, x0, x1, lid_top - 1.6)
    _dentils(b, "z+", z1, x0, -62.6, top - 1.4)
    _dentils(b, "z+", z1, -23.4, x1, top - 1.4)
    _dentils(b, "x-", x0, z0 + 0.8, z1, top - 1.4)
    _dentils(b, "x+", x1, z0 + 0.8, z1, top - 1.4)
    # the glass over the works' front, in a gold frame
    b.box([-43.0, 25.0, -3.0], [38.0, 42.0, 2.0], GLASS, material="glass", alpha=0.28)
    b.box([-43.0, 46.4, -3.0], [38.0, 0.8, 2.4], GOLD, material="metal")
    for x in (-62.0, -24.0):
        b.box([x, 25.3, -3.0], [1.2, 42.6, 2.4], GOLD, material="metal")
    # inlay: the west end's front and side, the tray's front and the east end
    _inlay(b, "z+", z1, x0, -63.0, bed + 2.0, top - 2.0, 2)
    _inlay(b, "z+", z1, -23.0, x1, bed + 2.0, top - 2.0, 4)
    _inlay(b, "x-", x0, z0 + 2.0, z1, bed + 2.0, top - 2.0, 4)
    _inlay(b, "x+", x1, z0 + 2.0, z1, bed + 2.0, top - 2.0, 4)
    for x, z in ((x0, z1), (x1, z1), (x0, z0), (x1, z0)):
        b.box([x, (bed + top) / 2.0, z], [1.6, top - bed + 0.4, 1.6], GOLD, material="metal")


def _works(c: Course) -> None:
    """Inside the box: the cylinder turning over the works pit from the
    west end to the tray, its pins plucking the steel comb along its south
    side, the gears and the spring barrel down in the dark below it, the
    governor's fan whirring -- fall off it and you are in the works."""
    b = c.b
    c.log(-62.0, -24.0, -30.0, -20.0, 35.0, 3.4, colour=BRASS, end=GOLD, look="pins")
    # the comb: a steel bar across the pit and its eighteen teeth
    b.box([-43.0, 26.0, -9.0], [38.0, 4.0, 4.0], STEEL, collide=False, material="metal")
    for k in range(18):
        b.box([-60.9 + k * 2.1, 28.3, -15.0], [1.4, 0.6, 9.0], STEEL, collide=False, material="metal")
    b.rig("musicbox_comb", -60.9, 28.6, -19.5, n=18, pitch=2.1)
    # the works down in the pit: the spring barrel, the gear train, the fan
    b.cyl([-43.0, 12.0, -50.0], [10.0, 36.0, 10.0], BRASS, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    for x in (-58.0, -28.0):
        b.cyl([x, 12.0, -50.0], [11.0, 0.8, 11.0], GOLD, collide=False, r=[0.0, 0.0, math.pi / 2.0],
              material="metal")
    b.box([-43.0, 5.0, -50.0], [36.0, 2.0, 4.0], STEEL, material="metal")
    b.rig("musicbox_gears", -61.4, 14.0, -64.0, n=5, r=5.0)
    b.rig("musicbox_fan", -27.0, 16.0, -62.0, r=4.0)
    for k in range(10):
        b.cyl([-58.0 + k * 3.6, 4.05, -30.0 if k % 2 else -64.0], [1.2, 0.1, 1.2], GOLD, collide=False,
              material="metal")


def _tray(c: Course, rng: random.Random) -> None:
    """The jewel tray filling the east end of the box: velvet compartments
    between gilt dividers (step over them), a ring in its box, a string of
    pearls, a brooch, a bracelet, a pocket watch and loose gems."""
    b = c.b
    y = 36.0
    for xd in (-6.0, 12.0, 28.0):
        b.box([xd, y + 0.8, -36.0], [1.0, 1.6, 64.0], GOLD, studs=True, material="metal")
    for zd in (-50.0, -16.0):
        for xa, xe in ((-23.0, -6.5), (-5.5, 11.5), (12.5, 27.5), (28.5, 41.0)):
            b.box([(xa + xe) / 2.0, y + 0.6, zd], [xe - xa, 1.2, 1.0], GOLD, material="metal")
    # the ring in its box, its lid standing open
    b.box([20.0, y + 1.2, -60.0], [4.0, 2.4, 4.0], "#2a1a4a")
    b.box([20.0, y + 3.6, -61.8], [4.0, 2.4, 0.4], "#2a1a4a", collide=False)
    b.box([20.0, y + 2.45, -60.0], [3.0, 0.1, 3.0], VELVET, collide=False)
    b.box([20.0, y + 3.3, -60.0], [1.8, 1.8, 0.4], GOLD, collide=False, material="metal")
    b.sphere([20.0, y + 4.6, -60.0], [1.2, 1.2, 1.2], "#bfe8ff", collide=False, material="neon")
    # the pearls
    for k in range(16):
        a = k / 16.0 * math.tau
        b.sphere([4.0 + math.cos(a) * 5.0, y + 0.45, -58.0 + math.sin(a) * 3.0], [0.9, 0.9, 0.9], PEARL,
                 collide=False, material="metal")
    b.sphere([4.0, y + 0.6, -53.6], [1.4, 1.2, 1.4], "#ffd8f0", collide=False, material="metal")
    # the brooch and the bracelet
    b.cyl([35.0, y + 0.4, -58.0], [4.0, 0.8, 4.0], GOLD, material="metal")
    b.sphere([35.0, y + 1.0, -58.0], [1.6, 1.0, 1.6], "#e8303a", collide=False, material="neon")
    for k in range(8):
        a = k / 8.0 * math.tau
        b.sphere([35.0 + math.cos(a) * 1.5, y + 0.9, -58.0 + math.sin(a) * 1.5], [0.5, 0.5, 0.5], PEARL,
                 collide=False, material="metal")
    for k in range(14):
        a = k / 14.0 * math.tau
        b.box([24.0 + math.cos(a) * 3.2, y + 0.3, -8.0 + math.sin(a) * 3.2], [1.2, 0.6, 1.2], GOLD, collide=False,
              material="metal")
    # the pocket watch
    b.cyl([-14.0, y + 0.3, -58.0], [5.0, 0.6, 5.0], GOLD, material="metal")
    b.cyl([-14.0, y + 0.62, -58.0], [4.2, 0.06, 4.2], IVORY, collide=False)
    b.cyl([-14.0, y + 0.5, -54.9], [1.0, 1.0, 1.0], GOLD, collide=False, material="metal")
    b.rig("musicbox_watch", -14.0, y + 0.7, -58.0, r=2.0)
    # loose gems in the compartments (none on the way across)
    colours = ("#e8303a", "#3ad87a", "#3a9ae8", "#ffd23a", "#c85ae8")
    for k in range(12):
        x = rng.uniform(-22.0, 40.0)
        z = rng.choice((rng.uniform(-68.0, -52.0), rng.uniform(-14.0, -4.0)))
        b.sphere([x, y + 0.4, z], [0.8, 0.8, 0.8], colours[k % len(colours)], collide=False, material="neon")
    # the dancing couples on their turntables, and the winding key
    for x, z, seed in ((8.0, -9.0, 0.0), (-16.0, -9.0, 2.0)):
        b.cyl([x, y + 0.3, z], [5.0, 0.6, 5.0], GOLD, material="metal")
        b.rig("musicbox_dancers", x, y + 0.6, z, r=1.6, n=2, seed=seed)
    b.box([43.0, 30.0, -37.0], [2.0, 3.0, 3.0], GOLD, material="metal")
    b.rig("musicbox_key", 44.6, 30.0, -37.0, s=1.6)


def _west_end(c: Course) -> None:
    """On the west end, where the metronome sets you down: the great spring
    barrel and the stop lever, and a couple dancing."""
    b = c.b
    y = 36.0
    b.cyl([-80.0, y + 5.0, -58.0], [10.0, 22.0, 10.0], BRASS, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    b.box([-80.0, y + 5.0, -58.0], [22.0, 7.0, 7.0], BRASS, material="metal")    # (what you bump into)
    for x in (-91.2, -68.8):
        b.cyl([x, y + 5.0, -58.0], [11.0, 0.6, 11.0], GOLD, collide=False, r=[0.0, 0.0, math.pi / 2.0],
              material="metal")
    for x in (-89.0, -71.0):
        b.box([x, y + 2.0, -58.0], [2.0, 4.0, 8.0], GOLD_DARK, material="metal")
    b.rig("musicbox_gears", -66.0, y + 0.2, -48.0, n=3, r=3.6, up=1)
    b.box([-70.0, y + 3.0, -36.0], [1.0, 6.0, 1.0], GOLD, material="metal")
    b.sphere([-70.0, y + 6.6, -36.0], [1.8, 1.8, 1.8], "#e8303a", material="metal")
    b.cyl([-88.0, y + 0.3, -38.0], [5.0, 0.6, 5.0], GOLD, material="metal")
    b.rig("musicbox_dancers", -88.0, y + 0.6, -38.0, r=1.6, n=2, seed=5.0)
    for k, (px, pz) in enumerate(((-90.0, -14.0), (-87.0, -18.0), (-72.0, -44.0), (-76.0, -66.0))):
        b.box([px, y + 0.04 + k * 0.001, pz], [3.6, 0.08, 4.8], PAPER, collide=False)
        for j in range(5):
            b.box([px, y + 0.09 + k * 0.001, pz - 1.6 + j * 0.5], [3.0, 0.02, 0.08], INK, collide=False)
    # a stack of music books
    for k, (w, d, col) in enumerate(((7.0, 9.0, "#2a4ab8"), (6.4, 8.6, COVER), (6.8, 8.8, "#2a8a5a"),
                                     (6.0, 8.0, "#e8c060"))):
        b.box([-88.0, y + 0.6 + k * 1.2, -48.0 + k * 0.2], [w, 1.2, d], col)


# ========================================================= the note floor
def _note_floor(c: Course) -> None:
    """The note floor: twenty-five tiles in four notes' colours over the
    sky; the conductor calls a note (the great note on its stand lights),
    and every tile of another colour drops away."""
    b = c.b
    y = 38.0
    x0, z0 = 46.0, -46.0
    tiles = []
    for i in range(5):
        for j in range(5):
            ci = (i * 2 + j * 3 + (i * j) % 3) % 4
            tiles.append((x0 + i * 6.0, x0 + (i + 1) * 6.0, z0 + j * 6.0, z0 + (j + 1) * 6.0, ci))
    c.colour_floor("notes", tiles, y, NOTES, period=7.4, warn=2.4, drop=2.0, phase=0.0, seed=3,
                   lamp=(61.0, y + 20.0, -51.0), under=ROSE_DARK, look="notes")
    # the lamp's stand: a gilded music stand beyond the floor's far side,
    # the conductor on his box beside it
    c.deck(52.0, 70.0, -54.0, -46.0, y, colour=ROSE_LIGHT, trim=GOLD, skip=("z1",))
    b.box([61.0, y + 7.8, -51.0], [0.8, 15.6, 0.8], GOLD, material="metal")
    b.box([61.0, y + 15.6, -51.0], [6.0, 0.6, 0.6], GOLD, material="metal")
    b.box([61.0, y + 15.6, -51.4], [6.0, 3.0, 0.2], GOLD, material="metal")
    b.box([61.0, y + 0.3, -51.0], [3.0, 0.6, 3.0], GOLD, material="metal")
    b.box([55.0, y + 0.6, -51.0], [4.0, 1.2, 4.0], ROSE_DARK)
    b.rig("musicbox_conductor", 55.0, y + 1.2, -51.0, yaw=0.0)
    b.box([61.0, (y - DECK_T + 24.0) / 2.0, -50.0], [3.0, y - DECK_T - 24.0, 3.0], ROSE_DARK)
    # the bridge from the tray, and the deck off the far side
    c.deck(42.0, 46.0, -37.0, -25.0, y, colour=ROSE_LIGHT, trim=GOLD, under=False, skip=("x1",))
    b.box([44.0, (y - DECK_T + 26.0) / 2.0, -31.0], [2.0, y - DECK_T - 26.0, 2.0], ROSE_DARK)
    c.deck(76.0, 80.6, -34.0, -28.0, y, colour=ROSE_LIGHT, trim=GOLD, under=False, skip=("x0", "x1"))
    b.box([78.3, (y - DECK_T + 26.0) / 2.0, -31.0], [2.0, y - DECK_T - 26.0, 2.0], ROSE_DARK)
    c.node(43.5, y, -31.0, WALK, colour="notes")
    c.node(54.0, y, -31.0, WALK, colour="notes")
    c.node(66.0, y, -31.0, WALK, colour="notes")
    c.node(77.6, y, -31.0)


# ===================================================== the ballerina's stage
def _stage(c: Course) -> None:
    """The ballerina's stage: a turntable of pink and gold with her on her
    pedestal in the middle -- the ribbon she twirls sweeps the stage -- the
    footlights, the velvet curtain behind on its own strip of stage under a
    gilt proscenium, and two spotlights on her."""
    b = c.b
    y = 40.0
    c.turntable(92.0, y, -31.0, 9.0, w=0.5, look="ballet", colour="#f0c8d8", frame=2.4, skip=("z0", "x1"))
    b.box([92.0, (y - DECK_T + 26.0) / 2.0, -31.0], [16.0, y - DECK_T - 26.0, 16.0], ROSE)
    b.cone([92.0, 20.0, -31.0], [14.0, 12.0, 14.0], ROSE_DARK, r=[math.pi, 0.0, 0.0], collide=False)
    ribbon = c.sweeper(92.0, y, -31.0, 7.6, w=1.0, h=1.3, arms=1, speed=1.7, look="ribbon")
    b.rig("musicbox_ballerina", 92.0, y + 4.8, -31.0, w=1.7, ph=0.0)
    for k in range(16):
        a = k / 16.0 * math.tau
        r = 11.0 / max(abs(math.cos(a)), abs(math.sin(a)))
        if r > 13.0:
            continue
        b.cyl([92.0 + math.cos(a) * r, y + 0.15, -31.0 + math.sin(a) * r], [0.8, 0.3, 0.8], GOLD_DARK,
              collide=False, material="metal")
        b.sphere([92.0 + math.cos(a) * r, y + 0.5, -31.0 + math.sin(a) * r], [0.45, 0.45, 0.45], "#fff0a0",
                 collide=False, material="neon")
    # the strip behind, the curtain, the proscenium
    c.deck(80.6, 103.4, -46.4, -42.4, y, colour="#f0c8d8", trim=GOLD, skip=("z1",))
    b.box([92.0, y + 11.0, -45.6], [22.8, 22.0, 1.2], VELVET)
    for k in range(9):
        b.box([82.0 + k * 2.5, y + 11.0, -44.95], [0.6, 22.0, 0.1], "#7a0e2e", collide=False)
    for x in (79.8, 104.2):
        b.box([x, y + 12.0, -44.4], [1.6, 24.0, 1.6], GOLD, material="metal")
        b.sphere([x, y + 24.8, -44.4], [2.0, 2.0, 2.0], GOLD, collide=False, material="metal")
    b.box([92.0, y + 23.2, -44.4], [22.8, 1.6, 1.6], GOLD, material="metal")
    b.box([92.0, y + 25.0, -44.4], [10.0, 2.0, 0.8], GOLD, material="metal")
    for side in (-1.0, 1.0):
        b.box([92.0 + side * 9.2, y + 11.0, -44.6], [4.4, 21.0, 0.6], "#c8304a", collide=False)
        b.sphere([92.0 + side * 9.2, y + 9.0, -44.0], [1.2, 1.2, 1.2], GOLD, collide=False, material="metal")
    b.rig("musicbox_spot", 92.0, y + 23.0, -43.4, q=[92.0, y + 6.0, -31.0])
    c.node(81.6, y, -31.0, WALK, haz=ribbon)
    c.node(92.0, y, -40.6, WALK, haz=ribbon)
    c.node(102.6, y, -31.0)


# ====================================================== the drums, bandstand
def _drums(c: Course) -> None:
    """CP3's deck with a bass drum and the cymbals, the snare that throws
    you up onto the timpani, and the timpani that throws you on to the
    bandstand."""
    b = c.b
    y = 40.0
    c.deck(103.4, 122.0, -42.0, -20.0, y, colour=ROSE_LIGHT, trim=GOLD, skip=("x0",))
    b.box([112.0, (y - DECK_T + 30.0) / 2.0, -31.0], [6.0, y - DECK_T - 30.0, 6.0], ROSE_DARK)
    c.checkpoint(110.0, y, -31.0, "the ballerina", yaw=math.pi / 2.0, r=6.0)
    c.power(106.0, y, -26.0)
    # the bass drum standing on its rim, its head to the course
    b.cyl([116.0, y + 4.0, -39.0], [8.0, 3.0, 8.0], "#2a4ab8", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([116.0, y + 4.0, -39.0], [5.6, 5.6, 3.0], "#2a4ab8")
    for dz in (-1.6, 1.6):
        b.cyl([116.0, y + 4.0, -39.0 + dz], [8.4, 0.4, 8.4], GOLD, collide=False, r=[math.pi / 2.0, 0.0, 0.0],
              material="metal")
    b.cyl([116.0, y + 4.0, -37.4], [6.6, 0.1, 6.6], IVORY, collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    b.rig("musicbox_cymbal", 121.0, y, -23.0)
    for sx, sz, yaw in ((106.0, -40.0, 0.4), (120.0, -40.0, -0.5)):
        b.cyl([sx, y + 0.15, sz], [2.0, 0.3, 2.0], GOLD_DARK, material="metal")
        b.box([sx, y + 2.6, sz], [0.3, 4.6, 0.3], GOLD_DARK, material="metal")
        b.box([sx, y + 5.4, sz], [3.0, 2.2, 0.2], GOLD_DARK, collide=False, material="metal", r=[-0.35, yaw, 0.0])
        b.box([sx, y + 5.5, sz + 0.1], [2.6, 1.9, 0.06], PAPER, collide=False, r=[-0.35, yaw, 0.0])
    # the snare (a pad on its skin)
    b.cyl([118.0, y + 1.5, -26.0], [6.2, 3.0, 6.2], "#d8303a")
    b.cyl([118.0, y + 0.3, -26.0], [6.6, 0.6, 6.6], GOLD, collide=False, material="metal")
    b.cyl([118.0, y + 2.7, -26.0], [6.6, 0.6, 6.6], GOLD, collide=False, material="metal")
    for k in range(8):
        a = k / 8.0 * math.tau
        b.box([118.0 + math.cos(a) * 3.25, y + 1.5, -26.0 + math.sin(a) * 3.25], [0.4, 1.8, 0.4], STEEL,
              collide=False, material="metal")
    c.pad(118.0, y + 3.0, -26.0, up=50.0, forward=6.0, yaw=math.atan2(9.0, -12.5), r=2.6)
    # the timpani: a copper kettle, its skin up, the tuning lugs round it
    tx, ty, tz = 131.0, 54.0, -42.0
    b.cone([tx, ty - 6.5, tz], [13.0, 11.0, 13.0], COPPER, r=[math.pi, 0.0, 0.0], collide=False, material="metal")
    b.cyl([tx, ty - 0.5, tz], [14.0, 1.0, 14.0], "#f4ecd8", studs=True)
    b.cyl([tx, ty - 1.2, tz], [14.6, 0.6, 14.6], GOLD, collide=False, material="metal")
    for k in range(8):
        a = k / 8.0 * math.tau
        b.box([tx + math.cos(a) * 7.2, ty - 2.3, tz + math.sin(a) * 7.2], [0.6, 1.6, 0.6], GOLD, collide=False,
              material="metal")
    for k in range(3):
        a = k / 3.0 * math.tau + 0.4
        b.box([tx + math.cos(a) * 3.0, ty - 12.0, tz + math.sin(a) * 3.0], [0.6, 10.0, 0.6], GOLD,
              material="metal")
    b.cyl([tx, ty - 17.2, tz], [7.0, 0.6, 7.0], GOLD, material="metal")
    c.pad(tx, ty, tz, up=56.0, forward=5.0, yaw=math.atan2(7.0, -15.0), r=2.4)
    c.node(112.0, y, -27.5, JUMP)
    c.node(118.0, y + 3.0, -26.0, PAD)
    c.node(127.0, ty, -38.5)
    c.node(tx, ty, tz, PAD)


def _bandstand(c: Course) -> None:
    """The bandstand on top: a round stage on its gilt cone, organ pipes in
    a fan round its far side, lamps along its rim, the gramophone playing
    the winners home and a clockwork songbird in her cage."""
    b = c.b
    fy = 64.0
    bx, bz = 140.0, -64.0
    b.cyl([bx, fy - DECK_T / 2.0, bz], [26.0, DECK_T, 26.0], "#f4e4d0", studs=True)
    b.cyl([bx, fy - DECK_T - 0.4, bz], [26.6, 0.8, 26.6], GOLD, collide=False, material="metal")
    b.cone([bx, fy - DECK_T - 11.8, bz], [22.0, 22.0, 22.0], ROSE, r=[math.pi, 0.0, 0.0], collide=False)
    # the organ pipes, tallest in the middle, their mouths to the stage
    n = 13
    for k in range(n):
        a = math.pi + 0.25 + k / (n - 1.0) * (math.pi - 0.5)
        px, pz = bx + math.cos(a) * 10.6, bz + math.sin(a) * 10.6
        h = 8.0 + 14.0 * math.sin(math.pi * k / (n - 1.0))
        b.cyl([px, fy + h / 2.0, pz], [2.6, h, 2.6], GOLD if k % 2 else "#f0d890", material="metal")
        b.cyl([px, fy + h + 0.15, pz], [2.9, 0.3, 2.9], GOLD_DARK, collide=False, material="metal")
        b.box([px - math.cos(a) * 1.25, fy + 3.0, pz - math.sin(a) * 1.25], [1.0, 1.4, 0.2], "#2a1a10",
              collide=False, r=[0.0, math.pi / 2.0 - a, 0.0])
    b.rig("musicbox_pipes", bx, fy, bz, r=10.6, n=n)
    # lamps on short gilt posts round the near rim
    for a in (0.4, 0.9, 1.4, 2.4, 2.9):
        px, pz = bx + math.cos(a) * 12.2, bz + math.sin(a) * 12.2
        _post(b, px, pz, fy, fy + 2.4, 0.6)
        b.sphere([px, fy + 2.9, pz], [1.0, 1.0, 1.0], "#fff0a0", collide=False, material="neon")
    for k, a in enumerate((3.55, 4.15, 4.75, 5.35, 5.95)):
        cx, cz = bx + math.cos(a) * 7.4, bz + math.sin(a) * 7.4
        b.box([cx, fy + 1.0, cz], [1.6, 0.3, 1.6], VELVET)
        b.box([cx, fy + 0.4, cz], [1.2, 0.8, 1.2], GOLD_DARK, material="metal")
        b.box([cx - math.cos(a) * 0.7, fy + 2.0, cz - math.sin(a) * 0.7], [1.0, 1.8, 1.0], VELVET)
        if k % 2 == 0:
            b.cyl([cx + math.cos(a) * 1.6, fy + 1.1, cz + math.sin(a) * 1.6], [1.2, 2.2, 1.2], GOLD, material="metal")
    b.rig("musicbox_gramophone", bx + 9.0, fy, bz - 2.0, yaw=-2.3)
    b.box([bx - 9.0, fy + 0.6, bz - 4.0], [3.0, 1.2, 3.0], ROSE_DARK)
    b.rig("musicbox_bird", bx - 9.0, fy + 1.2, bz - 4.0)
    c.node(bx - 2.0, fy, bz + 7.0)
    c.checkpoint(bx, fy, bz, "the bandstand", r=7.0, finish=True, yaw=2.67)
    c.node(bx + 0.5, fy, bz - 0.5)


# ================================================================ the sky
def _clef(b: ArenaArea, x: float, y: float, z: float, s: float, plane: str = "yz") -> None:
    """A great gold treble clef: in the y-z plane at x (hung in the sky), or
    in the x-y plane at z (on the music box's lid)."""
    pts = []
    for k in range(20):                                   # the spiral round the G line
        a = -math.pi / 2.0 + k / 20.0 * math.tau * 1.15
        r = 6.0 - k * 0.12
        pts.append((math.cos(a) * r, math.sin(a) * r))
    for k in range(18):                                   # the stroke up to the loop
        pts.append((4.6 - k * 0.15, 4.0 + k * 1.6))
    for k in range(10):                                   # the loop at the top
        a = k / 10.0 * math.pi
        pts.append((1.9 + math.cos(a) * -2.2, 32.0 + math.sin(a) * 3.0))
    for k in range(20):                                   # the long stroke down
        pts.append((-0.3 + k * 0.08, 31.0 - k * 2.0))
    for k in range(8):                                    # the curl at its foot
        a = k / 8.0 * math.pi
        pts.append((1.3 - math.cos(a) * 2.4, -9.0 - math.sin(a) * 2.6))
    for k, (u, v) in enumerate(pts):
        # (each a hair thicker than the last, so no two faces lie in one plane)
        thick, tall, wide = (1.2 + k * 0.006) * s, (2.0 + k * 0.0037) * s, (2.0 + k * 0.0051) * s
        if plane == "yz":
            b.box([x, y + v * s, z + u * s], [thick, tall, wide], GOLD, collide=False, material="metal")
        else:
            b.box([x + u * s, y + v * s, z], [wide, tall, thick], GOLD, collide=False, material="metal")
    if plane == "yz":
        b.sphere([x, y - 8.6 * s, z - 1.6 * s], [3.6 * s, 3.6 * s, 3.6 * s], GOLD, collide=False, material="metal")
    else:
        b.sphere([x - 1.6 * s, y - 8.6 * s, z], [3.6 * s, 3.6 * s, 3.6 * s], GOLD, collide=False, material="metal")


def _sky(b: ArenaArea, rng: random.Random) -> None:
    """Twilight: pink cloud below, the first stars, the moon, notes drifting
    up out of the music, sheets of music blowing past, instruments playing
    themselves in the air, and the great clef behind the overture."""
    b.rig("ss_cloudsea", 0.0, -22.0, 0.0, w=940.0, d=880.0, n=110, wind=[1.4, 0.6], colour=CLOUD_PINK,
          shade="#b890c8", size=1.4)
    b.rig("ss_cloudsea", 0.0, -44.0, 0.0, w=940.0, d=880.0, n=50, wind=[0.8, 0.4], colour="#c8a8e0",
          shade="#7a6a9a", size=1.7)
    b.rig("musicbox_stars", 0.0, 260.0, 0.0, n=110, r=520.0)
    b.rig("musicbox_moon", -340.0, 200.0, -320.0, r=40.0)
    b.rig("musicbox_notes", -114.0, 30.0, 96.0, r=40.0, n=12)
    b.rig("musicbox_notes", -43.0, 40.0, -36.0, r=60.0, n=16, seed=4.0)
    b.rig("musicbox_notes", 92.0, 46.0, -31.0, r=34.0, n=10, seed=9.0)
    b.rig("musicbox_notes", 140.0, 70.0, -64.0, r=30.0, n=10, seed=13.0)
    b.rig("musicbox_pages", -40.0, 84.0, 40.0, r=110.0, n=10)
    b.rig("musicbox_pages", 90.0, 90.0, -80.0, r=80.0, n=6, seed=3.0)
    b.rig("musicbox_staff", -60.0, 92.0, 20.0, len=150.0, yaw=0.5, seed=1.0)
    b.rig("musicbox_staff", 120.0, 100.0, -110.0, len=110.0, yaw=-0.3, seed=2.0)
    b.rig("musicbox_harp", -116.0, 30.0, 128.0, yaw=math.pi, s=1.6)
    b.rig("musicbox_violin", -22.0, 58.0, 30.0, yaw=-0.6, s=1.8)
    b.rig("musicbox_violin", 64.0, 62.0, 8.0, yaw=-1.2, s=1.5, seed=2.0)
    b.rig("musicbox_horn", 112.0, 84.0, -96.0, yaw=0.5, s=1.8)
    b.rig("musicbox_horn", 168.0, 76.0, -96.0, yaw=-2.4, s=1.6, seed=1.0)
    b.rig("musicbox_spot", -94.0, 104.0, -71.0, q=[-80.0, 36.0, 10.0])
    b.rig("musicbox_spot", 42.0, 104.0, -71.0, q=[61.0, 38.0, -31.0], seed=2.0)
    _clef(b, -176.0, 46.0, 30.0, 1.4)
    for k in range(10):
        a = k / 10.0 * math.tau + 0.3
        d = rng.uniform(380.0, 520.0)
        x, z = math.cos(a) * d, math.sin(a) * d
        for j in range(3):
            b.sphere([x + rng.uniform(-12, 12), -10.0 + j * 22.0, z + rng.uniform(-12, 12)],
                     [90.0 - j * 20.0, 34.0, 70.0 - j * 14.0], CLOUD_PINK if j % 2 else "#f0c8e0", collide=False)


# ============================================================== the course
def build(b: ArenaArea) -> None:
    rng = random.Random(1717)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    c = Course(b, THEME)
    # ---- the overture: the start on the open book, the staff of notes
    y0 = 24.0
    c.start(-152.0, y0, 96.0, math.pi / 2.0, width=28.0, depth=18.0)
    _book(c, rng)
    c.node(-147.0, y0, 96.0, JUMP)
    _notes(c)
    # ---- the keyboard, its hammers, the piano
    hammers = _keyboard(c)
    _piano(c)
    for k, (zh, yh) in enumerate(HAMMERS):
        c.node(-83.0, yh, zh + 3.6, WALK, haz=hammers[k])
    # ---- CP1, the metronome
    _metronome(c)
    # ---- the music box: the west end, the cylinder over the works, the tray
    _box(c)
    _works(c)
    _tray(c, rng)
    _west_end(c)
    top = 36.0
    c.node(-80.0, top, -10.0)
    c.node(-66.0, top, -25.0)
    for x in (-58.0, -48.0, -38.0, -28.0):
        c.node(x, 35.0, -25.0)
    c.node(-20.0, top, -25.0)
    c.node(-12.0, top, -29.0)
    c.node(3.0, top, -30.0)
    c.checkpoint(3.0, top, -30.0, "the cylinder", yaw=math.pi / 2.0, r=6.0)
    c.node(20.0, top, -31.0)
    c.node(35.0, top, -31.0)
    c.power(4.0, top, -42.0)
    # ---- the note floor, the stage, the drums, the bandstand
    _note_floor(c)
    _stage(c)
    _drums(c)
    _bandstand(c)
    b.camera(-178.0, 52.0, 60.0, -110.0, 28.0, 94.0)
    b.camera(-118.0, 62.0, 24.0, -80.0, 36.0, 40.0)
    b.camera(-110.0, 80.0, -110.0, -30.0, 36.0, -30.0)
    b.camera(150.0, 76.0, 10.0, 90.0, 40.0, -36.0)
    b.camera(170.0, 96.0, -20.0, 132.0, 60.0, -56.0)
    for name, x, z in (("the overture", -152.0, 96.0), ("the staff", -114.0, 96.0), ("the keyboard", -80.0, 62.0),
                       ("the piano", -58.0, 60.0), ("the bench", -96.0, 66.0), ("the metronome", -86.0, 8.0),
                       ("the cylinder", -43.0, -25.0), ("the works", -43.0, -50.0), ("the jewel tray", 9.0, -36.0),
                       ("the mirror", -26.0, -70.0), ("the note floor", 61.0, -31.0),
                       ("the ballerina's stage", 92.0, -31.0), ("the timpani", 131.0, -42.0),
                       ("the bandstand", 140.0, -64.0)):
        b.landmark(x, z, name)
    c.done(fall_y=8.0, twist="crescendo", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=200.0, accent="#ff7ac8")
