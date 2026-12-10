"""Airship Armada: the Royal Sky Fleet at anchor over a sea of cloud at
noon -- brass and canvas, bunting from every stay, propellers ticking over
-- and you race across it, ship to ship.

The course leaves the sky-dock on its mooring mast by the gangway's hanging
planks in the crosswind, climbs onto the freighter *Gullwing*'s cargo deck
as barrels come rolling across it, rides the cargo crane's swinging pallet
over to the tender *Kittiwake*, climbs her rigging yard by yard to the
crow's nest, rides the **zipline** a long way down to the frigate
*Thunderhead*'s quarterdeck, hops her deck fans in the waist, climbs onto
her forecastle and into her bow chaser -- a **cannon** on a swivel that
sweeps its aim across the gap: get in on your moment, or come down in the
clouds -- and is fired across to the flagship *Sovereign*'s forecastle,
crosses her cargo hatches as they open on the sky and her turning capstan
to the quarterdeck, and rides her **lift** up the gantry to the finish on
top of her great gas bag, where the Admiral keeps watch.

The twist: **BROADSIDE** -- the Black Squadron runs out its guns to the
north, and cannonballs come flying across the frigate's and the flagship's
decks: jump them.

    start (-152,20,-60) -> gangway planks (wind) -> the Gullwing (barrels) -> cargo swing
    CP1 the Kittiwake (-16,26,-60) -> her rigging -> crow's nest (42) -> zipline
    the Thunderhead (deck fans) -> CP2 forecastle (122,34,-24) -> the bow chaser (cannon)
    the Sovereign (hatches, capstan) -> CP3 quarterdeck (166,50,46) -> lift -> FINISH (134,93,46)
"""
from __future__ import annotations

import math
import random
from typing import Optional, Sequence

from ..kit import ArenaArea, flight, letters
from .common import DECK_T, JUMP, WALK, Course

HALF = (180.0, 140.0)
SKY = {"top": "#2a64d8", "horizon": "#dcecff", "sun": [0.3, 0.82, 0.42], "clouds": 0.75, "tint": "#fffaf0"}
AMBIENT = "#c4ccdc"
GROUND = "#eef4ff"
FOG = 860.0

WOOD = "#b8864a"
WOOD_DARK = "#8a5a2a"
WOOD_LIGHT = "#d8a868"
BRASS = "#d8a838"
BRASS_DARK = "#a87a28"
NAVY = "#1e3a6a"
NAVY_LIGHT = "#3a6ab8"
RED = "#c8302a"
CANVAS = "#f4ecd8"
CANVAS_SHADE = "#e0d4b8"
IRON = "#3a3e46"
STEEL = "#8a929e"
CLOUD = "#ffffff"
BLACK_SQ = "#2a2830"
PURPLE = "#5a2a6a"
GREEN = "#2a8a5a"
BUNTING = ["#c8302a", "#ffffff", "#1e3a6a", "#d8a838", "#3a8ae8"]

THEME = {
    "deck": WOOD, "trim": BRASS, "trim_m": "metal", "under": WOOD_DARK, "post": IRON,
    "stone_a": WOOD_LIGHT, "stone_b": WOOD, "rail": BRASS, "arch": NAVY,
    "finish": RED, "glow": "#ffe8a0", "pad": BRASS, "boost": "#3ac8ff",
    "belt": "#3a3a42", "roller": STEEL, "hub": IRON, "start": "#c8b48a",
    "gate": "#3ac8ff", "look": "barrel", "ring": BRASS, "grate": STEEL,
}


# ================================================================ helpers
def _rail(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, y: float, h: float = 1.6) -> None:
    """A ship's rail on the deck at ``y``: a wooden bulwark, brass along its
    top.  Solid: it keeps you on board (where there is one)."""
    if x1 - x0 < 0.5 or z1 - z0 < 0.5:
        return
    b.box([(x0 + x1) / 2.0, y + (h - 0.3) / 2.0, (z0 + z1) / 2.0], [x1 - x0, h - 0.3, z1 - z0], WOOD_DARK)
    b.box([(x0 + x1) / 2.0, y + h - 0.15, (z0 + z1) / 2.0], [x1 - x0, 0.3, z1 - z0], BRASS, material="metal")


def _rails_x(b: ArenaArea, x0: float, x1: float, z: float, y: float, gaps: Sequence[Sequence[float]] = (),
             side: float = 1.0, buoys: bool = True) -> None:
    """A rail along a deck's edge at ``z`` (inside it, toward ``-side``),
    running x0..x1 except across ``gaps`` ((a, b) spans of x); lifebuoys
    hung on its outer face every so often."""
    cuts = sorted(gaps)
    spans = []
    a = x0
    for g0, g1 in cuts:
        spans.append((a, g0))
        a = g1
    spans.append((a, x1))
    for s0, s1 in spans:
        _rail(b, s0, s1, z - 0.6 if side > 0 else z, z if side > 0 else z + 0.6, y)
        if buoys and s1 - s0 > 9.0:
            bx = (s0 + s1) / 2.0
            for q in range(8):
                a2 = q * math.pi / 4.0
                b.box([bx + math.cos(a2) * 0.66, y + 0.85 + math.sin(a2) * 0.66, z + side * 0.05],
                      [0.46, 0.46, 0.1], RED if q % 2 else "#f4f4f8", collide=False)


def _hull(c: Course, x0: float, x1: float, z0: float, z1: float, y: float, hull: str, band: str,
          prow: float = 8.0, bow: str = "x1") -> None:
    """A gondola hull: a studded plank deck at ``y``, the hull under it in
    three steps down to a keel, portholes along its sides and a stepped
    prow at its bow end, a brass figurehead on its tip."""
    b = c.b
    c.deck(x0, x1, z0, z1, y, colour=WOOD, trim=BRASS, under=False, skip=(bow,) if bow and prow else ())
    cz = (z0 + z1) / 2.0
    w = z1 - z0
    top = y - DECK_T
    _tiers(b, x0, x1, z0, z1, top, hull, band)
    _portholes(b, x0, x1, z0, z1, top)
    if bow and prow:
        s = 1.0 if bow == "x1" else -1.0
        base = x1 if bow == "x1" else x0
        steps = ((0.0, prow * 0.45, 0.72), (prow * 0.45, prow * 0.8, 0.46), (prow * 0.8, prow, 0.22))
        for a0, a1, f in steps:
            xa, xb = sorted((base + s * a0, base + s * a1))
            b.box([(xa + xb) / 2.0, y - DECK_T / 2.0, cz], [xb - xa, DECK_T, w * f], WOOD, studs=True)
            b.box([(xa + xb) / 2.0, top - 2.5, cz], [xb - xa, 5.0, w * f - 1.0], hull)
        tip = base + s * prow
        b.sphere([tip + s * 0.3, y + 0.7, cz], [1.4, 1.4, 1.4], BRASS, material="metal", collide=False)
        b.cone([tip + s * 1.2, y - 2.0, cz], [1.6, 4.0, 1.6], BRASS, material="metal", collide=False,
               r=[0.0, 0.0, -s * 1.2])


def _portholes(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, top: float) -> None:
    """Brass-rimmed portholes along both sides of a hull."""
    n = int((x1 - x0 - 6.0) / 6.0)
    for k in range(n):
        px = x0 + 4.0 + k * (x1 - x0 - 8.0) / max(1, n - 1)
        for zz, out in ((z0 + 0.5, -1.0), (z1 - 0.5, 1.0)):
            b.cyl([px, top - 2.4, zz + out * 0.06], [1.4, 0.12, 1.4], BRASS, collide=False,
                  r=[math.pi / 2.0, 0.0, 0.0], material="metal")
            b.cyl([px, top - 2.4, zz + out * 0.1], [1.0, 0.1, 1.0], "#9ad0ff", collide=False,
                  r=[math.pi / 2.0, 0.0, 0.0], material="glass", alpha=0.9)


def _tiers(b: ArenaArea, x0: float, x1: float, z0: float, z1: float, top: float, hull: str, band: str,
           hole: Optional[Sequence[float]] = None) -> None:
    """A hull's body under a deck whose underside is at ``top``: three steps
    in to a brass keel, with ``hole`` (x0, x1, z0, z1) left open right
    through it (a cargo hatch over open sky)."""
    y = top
    for ix, iz, h, col, metal in ((0.5, 0.5, 5.0, hull, ""), (0.7, 0.7, 1.2, band, ""), (3.0, 3.0, 4.0, hull, ""),
                                  (8.0, 7.0, 2.4, BRASS, "metal")):
        a0, a1, c0, c1 = x0 + ix, x1 - ix, z0 + iz, z1 - iz
        if c1 - c0 < 1.0:
            c0, c1 = (z0 + z1) / 2.0 - 0.6, (z0 + z1) / 2.0 + 0.6
        pieces = [(a0, a1, c0, c1)]
        if hole is not None:
            h0, h1, k0, k1 = hole
            pieces = [p for p in ((a0, h0, c0, c1), (h1, a1, c0, c1), (h0, h1, c0, k0), (h0, h1, k1, c1))
                      if p[1] - p[0] > 0.2 and p[3] - p[2] > 0.2]
        for p0, p1, q0, q1 in pieces:
            b.box([(p0 + p1) / 2.0, y - h / 2.0, (q0 + q1) / 2.0], [p1 - p0, h, q1 - q0], col, material=metal)
        y -= h


def _raise(c: Course, x0: float, x1: float, z0: float, z1: float, y0: float, y1: float,
           skip: Sequence[str] = ()) -> None:
    """A raised deck (a forecastle, a quarterdeck, a cargo deck) standing on
    the deck at ``y0``: solid up to ``y1``, studded, a brass edge on it."""
    b = c.b
    b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [x1 - x0, y1 - y0, z1 - z0], WOOD, studs=True)
    for side in ("x0", "x1", "z0", "z1"):
        if side in skip:
            continue
        if side in ("x0", "x1"):
            x = x0 + 0.05 if side == "x0" else x1 - 0.05
            b.box([x + (-0.1 if side == "x0" else 0.1), y1 - 0.2, (z0 + z1) / 2.0], [0.1, 0.4, z1 - z0], BRASS,
                  collide=False, material="metal")
        else:
            z = z0 - 0.05 if side == "z0" else z1 + 0.05
            b.box([(x0 + x1) / 2.0, y1 - 0.2, z], [x1 - x0, 0.4, 0.1], BRASS, collide=False, material="metal")


def _bag(b: ArenaArea, cx: float, cz: float, length: float, width: float, bottom: float, height: float,
         colour: str, band: str, layers: int = 9, fins: bool = True, tail: str = "x0", name: str = "",
         stripe: str = "", face: str = "z-") -> float:
    """A gas bag: a stepped ellipsoid of slabs along x from ``bottom`` up
    (every other slab a shade lighter), a band of the ship's colours round
    its waist, a rounded nose and tail, fins at the tail and her name in
    letters on her side.  Solid -- well out of reach of the deck under it --
    and its top is flat enough to stand on.  Returns the height of its top."""
    dh = height / layers
    widest = length
    for k in range(layers):
        y0 = bottom + k * dh
        m = (y0 + dh / 2.0) - (bottom + height / 2.0)
        f = math.sqrt(max(0.0, 1.0 - (2.0 * m / height) ** 2))
        f = max(f, 0.32)
        if k == layers // 2:
            col = band
            widest = length * f
        else:
            col = stripe if (stripe and k % 2) else colour
        b.box([cx, y0 + dh / 2.0, cz], [length * f, dh, width * f], col)
    mid = bottom + (layers // 2 + 0.5) * dh
    s = -1.0 if tail == "x0" else 1.0
    end, nose = cx + s * widest / 2.0, cx - s * widest / 2.0
    # a rounded nose (a brass cap on it) and tail
    b.sphere([nose, mid, cz], [8.0, dh * 2.6, width * 0.5], colour, collide=False)
    b.sphere([nose - s * 3.6, mid, cz], [2.4, 2.4, 2.4], BRASS, material="metal", collide=False)
    b.sphere([end, mid, cz], [6.0, dh * 2.2, width * 0.4], colour, collide=False)
    if fins:
        b.box([end + s * 4.0, mid, cz], [6.0, height * 0.86, 0.8], band, collide=False)
        b.box([end + s * 4.0, mid, cz], [6.0, 1.2, width * 0.86], band, collide=False)
    if name:
        wz = width * math.sqrt(max(0.0, 1.0 - (2.0 * ((layers // 2 + 0.5) * dh - height / 2.0) / height) ** 2))
        wz = max(wz, width * 0.32)
        off = -1.0 if face == "z-" else 1.0
        ink = "#1e3a6a" if band in ("#ffffff", "#f4ecd8", "#e8e0d0") else "#ffffff"
        letters(b, cx - s * 2.0, mid, cz + off * (wz / 2.0), name, min(dh * 1.5, 4.2), band, ink, facing=face,
                depth=0.3)
    return bottom + height


def _struts(b: ArenaArea, xs: Sequence[float], zs: Sequence[float], y0: float, y1: float) -> None:
    """The gondola's struts up to its bag: iron, solid."""
    for x in xs:
        for z in zs:
            b.box([x, (y0 + y1) / 2.0, z], [0.6, y1 - y0, 0.6], IRON, material="metal")


def _crate(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, d: float,
           colour: str = WOOD_LIGHT) -> None:
    """A cargo crate: boards, a darker frame on its sides."""
    b.box([x, y + h / 2.0, z], [w, h, d], colour, studs=True)
    for e in (-1.0, 1.0):
        b.box([x + e * (w / 2.0 + 0.05), y + h / 2.0, z], [0.1, h - 0.4, d - 0.4], WOOD_DARK, collide=False)
        b.box([x, y + h / 2.0, z + e * (d / 2.0 + 0.05)], [w - 0.4, h - 0.4, 0.1], WOOD_DARK, collide=False)


def _barrel(b: ArenaArea, x: float, y: float, z: float, s: float = 1.0) -> None:
    """A barrel stood on end, iron-hooped."""
    b.cyl([x, y + 1.3 * s, z], [2.2 * s, 2.6 * s, 2.2 * s], "#8a5a2a")
    for k in (0.5, 2.1):
        b.cyl([x, y + k * s, z], [2.32 * s, 0.22, 2.32 * s], IRON, collide=False, material="metal")


def _gun(b: ArenaArea, x: float, y: float, z: float, fx: float, fz: float) -> None:
    """A deck gun on its carriage, run out through the rail toward (fx, fz)."""
    b.box([x, y + 0.6, z], [2.2 if fz else 2.6, 1.2, 2.6 if fz else 2.2], "#7a3a22")
    yaw = math.atan2(fx, fz)
    b.cyl([x + fx * 0.8, y + 1.7, z + fz * 0.8], [1.0, 3.8, 1.0], IRON, collide=False,
          r=[math.pi / 2.0 - 0.08, yaw, 0.0], material="metal")
    for e in (-1.0, 1.0):
        b.cyl([x + fz * e * 1.2, y + 0.6, z - fx * e * 1.2], [1.2, 0.3, 1.2], IRON, collide=False,
              r=[0.0, yaw, math.pi / 2.0], material="metal")
    # a stack of shot beside it
    b.sphere([x - fz * 1.9 + fx * 0.4, y + 0.4, z + fx * 1.9 + fz * 0.4], [0.8, 0.8, 0.8], "#1e1e24", collide=False)


def _boat(b: ArenaArea, x: float, y: float, z: float, out: float) -> None:
    """A lifeboat slung outboard on its davits (out of reach, over the side)."""
    b.box([x, y, z + out * 3.0], [7.0, 1.6, 2.4], "#f4f4f8", collide=False)
    b.box([x, y + 0.85, z + out * 3.0], [6.6, 0.1, 2.0], WOOD, collide=False)
    b.box([x, y - 0.9, z + out * 3.0], [5.0, 0.4, 1.2], RED, collide=False)
    for e in (-2.6, 2.6):
        b.box([x + e, y + 2.6, z + out * 1.6], [0.3, 0.3, 3.2], IRON, collide=False, material="metal")
        b.box([x + e, y + 1.7, z + out * 3.0], [0.1, 1.8, 0.1], "#d8c8a8", collide=False)
        b.box([x + e, y + 1.0, z + out * 0.3], [0.4, 3.6, 0.4], IRON, material="metal")


def _vent(b: ArenaArea, x: float, y: float, z: float, yaw: float, colour: str = RED) -> None:
    """A cowl ventilator: a pipe up out of the deck, its mouth turned to the
    wind, red inside."""
    b.cyl([x, y + 1.2, z], [1.0, 2.4, 1.0], "#f4f4f8")
    b.cyl([x + math.sin(yaw) * 0.45, y + 2.8, z + math.cos(yaw) * 0.45], [1.6, 1.4, 1.6], "#f4f4f8", collide=False,
          r=[0.9, yaw, 0.0])
    b.cyl([x + math.sin(yaw) * 0.75, y + 3.1, z + math.cos(yaw) * 0.75], [1.2, 0.2, 1.2], colour, collide=False,
          r=[0.9, yaw, 0.0])


def _skylight(b: ArenaArea, x: float, y: float, z: float, w: float, d: float) -> None:
    """A skylight over the cabins below: a glazed frame, a brass rim."""
    b.box([x, y + 0.5, z], [w, 1.0, d], WOOD_DARK)
    b.box([x, y + 1.06, z], [w - 0.6, 0.12, d - 0.6], "#9ad0ff", collide=False, material="glass", alpha=0.85)
    b.box([x, y + 1.06, z], [0.2, 0.14, d - 0.6], BRASS, collide=False, material="metal")


def _coil(b: ArenaArea, x: float, y: float, z: float) -> None:
    """A coil of rope flaked down on the deck."""
    b.cyl([x, y + 0.18, z], [2.4, 0.36, 2.4], "#d8c8a8", collide=False)
    b.cyl([x, y + 0.42, z], [1.6, 0.14, 1.6], "#c8b48a", collide=False)


def _lantern(b: ArenaArea, x: float, y: float, z: float, h: float = 3.6) -> None:
    """A ship's lantern on a brass post."""
    b.box([x, y + h / 2.0, z], [0.3, h, 0.3], BRASS, material="metal")
    b.box([x, y + h + 0.4, z], [0.8, 0.8, 0.8], "#ffe8a0", material="neon")
    b.box([x, y + h + 0.9, z], [1.0, 0.2, 1.0], BRASS, material="metal")


def _bunting(b: ArenaArea, a: Sequence[float], q: Sequence[float], sag: float = 1.6) -> None:
    b.rig("pb_bunting", a[0], a[1], a[2], q=list(q), sag=sag, colours=BUNTING, size=1.2)


def _cumulus(b: ArenaArea, rng: random.Random, x: float, z: float, w: float, h: float) -> None:
    """A tower of cumulus standing up out of the cloud sea, far off."""
    for j in range(3):
        b.sphere([x + rng.uniform(-w * 0.2, w * 0.2), -18.0 + h * (0.22 + j * 0.28), z + rng.uniform(-w * 0.2, w * 0.2)],
                 [w * (1.0 - j * 0.22), h * 0.5, w * (0.85 - j * 0.18)], CLOUD if j % 2 else "#f6f9ff",
                 collide=False)


def _decor_ship(b: ArenaArea, x: float, y: float, z: float, length: float, colour: str, band: str, name: str,
                tail: str = "x0", hull: str = "#8a5a2a") -> None:
    """One of the fleet at anchor out of the way: a gondola under its bag,
    her name on her side, a propeller ticking over at her tail."""
    w = length * 0.3
    b.box([x, y - 0.6, z], [length * 0.55, 1.2, w * 0.7], WOOD, studs=True)
    b.box([x, y - 3.0, z], [length * 0.5, 3.6, w * 0.6], hull)
    b.box([x, y - 5.2, z], [length * 0.4, 0.8, w * 0.4], band)
    for e in (-1.0, 1.0):
        b.box([x + e * length * 0.2, y + 4.0, z], [0.5, 8.0, 0.5], IRON, material="metal")
    _bag(b, x, z, length, w, y + 8.0, w * 0.95, colour, band, layers=6, tail=tail, name=name)
    s = -1.0 if tail == "x0" else 1.0
    b.rig("airships_prop", x + s * (length / 2.0 + 7.5), y + 8.0 + w * 0.5, z, yaw=math.pi / 2.0, r=w * 0.18,
          colour=BRASS)


# ================================================================ the sky
def _sky(b: ArenaArea, rng: random.Random) -> None:
    """The sea of cloud under the fleet, cumulus towers standing up out of
    it far off, the rest of the fleet at anchor round about, others
    cruising past further out, and the Black Squadron to the north."""
    b.rig("ss_cloudsea", 0.0, -24.0, 0.0, w=940.0, d=880.0, n=120, wind=[2.2, 0.8], size=1.4)
    b.rig("ss_cloudsea", 0.0, -46.0, 0.0, w=940.0, d=880.0, n=60, wind=[1.2, 0.4], colour="#e8f0ff",
          shade="#c8d8ec", size=1.7)
    for k in range(10):
        a = k / 10.0 * math.tau + rng.uniform(-0.2, 0.2)
        dist = rng.uniform(420.0, 540.0)
        _cumulus(b, rng, math.cos(a) * dist, math.sin(a) * dist, rng.uniform(70.0, 110.0), rng.uniform(110.0, 170.0))
    b.rig("airships_fleet", 0.0, 0.0, 0.0, r=380.0, n=7)
    b.rig("airships_pigeons", -40.0, 46.0, -40.0, r=60.0, n=7)
    b.rig("airships_pigeons", 120.0, 70.0, 20.0, r=40.0, n=5, seed=3.0)
    b.rig("pb_gulls", 40.0, 60.0, -60.0, r=50.0, n=4)
    # the rest of the fleet at anchor: the hospital ship, the royal yacht,
    # the mail packet (her mailbags zipping over to the Gullwing)
    _decor_ship(b, -96.0, 36.0, -128.0, 52.0, "#f4f4f8", RED, "MERCY")
    b.box([-96.0, 58.0, -137.4], [3.0, 9.0, 0.4], RED, collide=False)
    b.box([-96.0, 58.0, -137.5], [9.0, 3.0, 0.5], RED, collide=False)
    _decor_ship(b, 40.0, 78.0, 118.0 - 230.0, 60.0, "#5a2a8a", BRASS, "MAJESTY", tail="x1")
    _decor_ship(b, -40.0, 52.0, -10.0, 36.0, "#e8e0d0", NAVY, "PIGEON POST")
    b.rig("airships_mailbag", -40.0, 49.0, -10.0, q=[-60.0, 40.0, -48.6])


def _black_squadron(b: ArenaArea) -> None:
    """The Black Squadron's flagship off to the north, gun ports open,
    a purple bag and black sails: during the broadside it fires."""
    y = 56.0
    x0, x1, z0, z1 = 30.0, 150.0, 118.0, 132.0
    b.box([(x0 + x1) / 2.0, y - 0.6, (z0 + z1) / 2.0], [x1 - x0, 1.2, z1 - z0], "#3a3238", studs=True)
    b.box([(x0 + x1) / 2.0, y - 4.2, (z0 + z1) / 2.0], [x1 - x0 - 2.0, 6.0, z1 - z0 - 2.0], BLACK_SQ)
    b.box([(x0 + x1) / 2.0, y - 8.0, (z0 + z1) / 2.0], [x1 - x0 - 16.0, 2.0, z1 - z0 - 6.0], PURPLE)
    for k in range(12):
        px = x0 + 6.0 + k * 9.8
        b.box([px, y - 3.6, z0 + 0.95], [1.8, 1.4, 0.1], "#ffb84a", collide=False, material="neon")
        b.cyl([px, y - 3.6, z0 - 0.6], [0.9, 2.6, 0.9], IRON, collide=False, r=[math.pi / 2.0, 0.0, 0.0],
              material="metal")
    _bag(b, (x0 + x1) / 2.0, (z0 + z1) / 2.0, 130.0, 26.0, y + 16.0, 30.0, PURPLE, BLACK_SQ, tail="x1",
         name="NIGHTSHADE", stripe="#4a2258")
    for x in (50.0, 90.0, 130.0):
        b.cyl([x, y + 8.0, (z0 + z1) / 2.0], [1.4, 16.0, 1.4], "#1a1a1e")
        b.box([x + 0.9, y + 10.0, (z0 + z1) / 2.0], [0.4, 9.0, 11.0], "#1a1a1e", collide=False)
    b.rig("airships_rival", x0, y - 3.6, z0 - 1.6, q=[x1, y - 3.6, z0 - 1.6], n=12)
    b.rig("airships_prop", x1 + 7.0, y + 31.0, 125.0, yaw=math.pi / 2.0, r=6.0, colour="#1a1a1e")
    b.rig("airships_signal", 90.0, y + 2.0, z0 - 0.5, yaw=math.pi, colour="#ff3a3a", every=1.8)


# ============================================================= the course
def _dock(c: Course, rng: random.Random) -> None:
    """The sky-dock: a pier on top of the mooring mast, its terminal booth
    and departures board on the annex, the mooring tower with its beacon
    and windsock, the pilot boat moored alongside."""
    b = c.b
    y = 20.0
    c.start(-152.0, y, -60.0, math.pi / 2.0, width=30.0, depth=20.0)
    # the mast under the dock: a lattice of iron down into the cloud
    for x in (-160.0, -144.0):
        for z in (-73.0, -47.0):
            b.box([x, y - 1.2 - 20.0, z], [1.4, 40.0, 1.4], IRON, material="metal")
    for k in range(4):
        yy = y - 6.0 - k * 9.0
        b.box([-152.0, yy, -73.0], [16.0, 0.8, 0.8], IRON, material="metal")
        b.box([-152.0, yy, -47.0], [16.0, 0.8, 0.8], IRON, material="metal")
        b.box([-160.0, yy - 4.5, -60.0], [0.8, 0.8, 26.0], IRON, material="metal")
        b.box([-144.0, yy - 4.5, -60.0], [0.8, 0.8, 26.0], IRON, material="metal")
    # the mooring tower off the dock's back: a lattice, the beacon, the windsock
    tx, tz = -168.0, -60.0
    for e in (-1.6, 1.6):
        for f in (-1.6, 1.6):
            b.box([tx + e, y + 10.0, tz + f], [0.6, 20.0 + 1.2, 0.6], NAVY, material="metal")
    for k in range(5):
        b.box([tx, y + 1.0 + k * 4.4, tz], [3.8, 0.4, 3.8], NAVY, material="metal")
    b.box([tx, y + 20.4, tz], [6.0, 1.2, 6.0], BRASS, material="metal")
    b.cyl([tx, y + 22.0, tz], [2.6, 2.0, 2.6], "#ff5a3a", material="neon")
    b.cone([tx, y + 24.2, tz], [3.4, 2.4, 3.4], NAVY, collide=False)
    b.box([tx, y + 26.5, tz], [0.4, 2.2, 0.4], IRON, collide=False, material="metal")
    b.rig("airships_windsock", tx, y + 27.4, tz, colour="#ff7a2a")
    b.rig("airships_signal", tx, y + 23.0, tz + 2.6, yaw=0.0, colour="#ffe08a", every=2.6)
    # the annex: the terminal booth, its clock, the departures board, crates
    c.deck(-162.0, -148.0, -84.0, -75.2, y, colour=WOOD, trim=BRASS, under=False, skip=("z1",))
    b.box([-158.0, y + 3.0, -81.0], [7.0, 6.0, 5.0], CANVAS)
    b.box([-158.0, y + 6.4, -81.0], [8.0, 0.8, 6.0], NAVY)
    b.box([-158.0, y + 7.6, -81.0], [5.0, 1.6, 4.0], NAVY)
    b.cyl([-158.0, y + 7.6, -78.95], [2.0, 0.1, 2.0], "#f4ecd8", collide=False, r=[math.pi / 2.0, 0.0, 0.0])
    b.box([-158.0, y + 7.9, -78.88], [0.12, 0.8, 0.04], "#1a1a1e", collide=False)
    b.box([-157.7, y + 7.6, -78.88], [0.6, 0.1, 0.04], "#1a1a1e", collide=False)
    b.box([-158.0, y + 2.6, -78.45], [3.0, 2.4, 0.1], "#9ad0ff", collide=False, material="glass")
    b.box([-158.0, y + 1.2, -78.2], [5.0, 0.4, 0.8], WOOD_DARK)
    b.cyl([-156.8, y + 1.75, -78.2], [0.7, 0.7, 0.7], "#c8f0ff", collide=False, material="glass", alpha=0.7)
    b.box([-156.8, y + 1.75, -78.2], [0.5, 0.2, 0.16], RED, collide=False)
    b.box([-151.5, y + 3.2, -83.6], [5.0, 3.6, 0.3], "#1a2a3a",
          decal="t~DEPARTURES~#1a2a3a~#ffe8a0~1.39")
    b.box([-151.5, y + 0.7, -83.6], [0.3, 1.4, 0.3], IRON, material="metal")
    _crate(b, -150.5, y, -79.5, 2.6, 2.4, 2.6)
    _barrel(b, -153.2, y, -79.8, 0.9)
    b.box([-161.2, y + 2.2, -77.0], [0.4, 4.4, 0.4], WOOD_DARK)
    b.box([-161.2, y + 4.6, -77.0], [0.4, 0.4, 3.0], WOOD_DARK)
    b.rig("airships_bell", -161.2, y + 4.2, -77.0, s=0.8)
    b.rig("airships_crew", -153.0, y, -77.6, job="semaphore", yaw=math.pi / 2.0)
    # lanterns along the dock's edges, bunting from the gate's arch
    for z in (-45.6, -74.4):
        _lantern(b, -161.4, y, z)
    _bunting(b, (-143.5, 30.4, -74.0), (-160.0, 24.0, -45.6), sag=2.0)
    # the pilot boat moored to the south of the dock
    _bag(b, -150.0, -100.0, 40.0, 14.0, y + 2.0, 14.0, "#e8e0d0", RED, layers=6, tail="x1", name="PILOT")
    b.box([-150.0, y - 3.0, -100.0], [16.0, 2.0, 6.0], WOOD)
    b.box([-150.0, y - 4.6, -100.0], [12.0, 1.2, 4.0], NAVY)
    for x in (-155.0, -145.0):
        b.box([x, y, -100.0], [0.4, 4.0, 0.4], IRON, material="metal")
    b.rig("airships_prop", -124.0, y + 9.0, -100.0, yaw=math.pi / 2.0, r=3.0, colour=BRASS)
    b.rig("airships_anchor", -150.0, y - 5.4, -100.0, chain=8.0)
    c.node(-148.0, y, -60.0)
    c.node(-146.0, y, -60.0, JUMP)


def _gangway(c: Course, rng: random.Random) -> None:
    """The gangway: planks hung on ropes from a cable to the freighter, the
    crosswind gusting across them."""
    b = c.b
    planks = ((-136.0, 21.5, -60.0), (-126.0, 23.0, -56.0), (-116.0, 24.5, -62.0))
    for k, (x, y, z) in enumerate(planks):
        c.deck(x - 3.0, x + 3.0, z - 3.0, z + 3.0, y, colour=WOOD_LIGHT if k % 2 else WOOD, trim=WOOD_DARK,
               under=False)
        for e in (-1.0, 1.0):
            b.box([x + e * 2.4, y - DECK_T - 0.4, z], [0.6, 0.8, 5.6], WOOD_DARK, collide=False)
        c.node(x, y, z, JUMP)
    b.rig("airships_ropes", -143.5, 30.2, -66.5, q=[-106.5, 37.8, -66.5],
          drops=[[x, y + 0.2, z] for x, y, z in planks])
    c.zone("wind", -140.0, -110.0, -68.0, -50.0, 21.0, dir=[0.0, 1.0], strength=9.0, period=4.2, ph=0.0)


def _freighter(c: Course, rng: random.Random) -> None:
    """The freighter Gullwing: her raised cargo deck amidships, barrels let
    go from the racks at her rails to roll across it, crates lashed down,
    her bridge house and funnel at the stern, the crane at her bow."""
    b = c.b
    y = 26.0
    x0, x1, z0, z1 = -108.0, -46.0, -72.0, -48.0
    _hull(c, x0, x1, z0, z1, y, "#6a5a4a", RED, prow=0.0, bow="")
    cy = y + 2.0
    _raise(c, -94.0, -66.0, z0, z1, y, cy, skip=("z0", "z1"))
    lanes = [c.roller(-88.0, cy, -49.4, -88.0, cy, -76.0, r=1.4, period=3.4, travel=1.3, phase=0.0, look="barrel"),
             c.roller(-73.0, cy, -70.6, -73.0, cy, -44.0, r=1.4, period=3.8, travel=1.4, phase=1.6, look="barrel")]
    _rails_x(b, -97.0, -94.0, z1, y, side=1.0, buoys=False)
    _rails_x(b, -94.0, -66.0, z1, cy, gaps=((-90.6, -85.4), (-75.6, -70.4)), side=1.0)
    _rails_x(b, -66.0, x1 - 1.0, z1, y, side=1.0)
    _rails_x(b, -97.0, -94.0, z0, y, side=-1.0, buoys=False)
    _rails_x(b, -94.0, -66.0, z0, cy, gaps=((-90.6, -85.4), (-75.6, -70.4)), side=-1.0)
    _rails_x(b, -66.0, -55.0, z0, y, side=-1.0)
    # the barrel racks: barrels piled at each lane's start, hazard paint across
    for xl, zl in ((-88.0, -49.4), (-73.0, -70.6)):
        b.box([xl, cy + 1.6, zl], [4.6, 3.2, 2.4], WOOD_DARK)
        for e in (-1.2, 1.2):
            b.cyl([xl + e, cy + 4.4, zl], [2.0, 2.4, 2.0], "#8a5a2a", collide=False, r=[math.pi / 2.0, 0.0, 0.0])
        b.box([xl, cy + 0.03, (z0 + z1) / 2.0], [3.2, 0.06, z1 - z0 - 5.0], "#1a1a1a", collide=False, decal="hazard")
    # the bridge house at the stern, its funnel smoking, the wheel before it
    b.box([-101.5, y + 3.0, -68.0], [9.0, 6.0, 8.0], CANVAS)
    b.box([-101.5, y + 6.3, -68.0], [10.0, 0.6, 9.0], RED)
    for e in (-2.5, 0.0, 2.5):
        b.box([-101.5 + e, y + 3.8, -63.95], [1.6, 1.6, 0.1], "#9ad0ff", collide=False, material="glass")
    b.box([-106.5, y + 6.0, -66.5], [1.0, 12.0, 1.0], IRON, material="metal")
    b.cyl([-104.0, y + 9.6, -69.0], [2.4, 6.0, 2.4], RED)
    b.cyl([-104.0, y + 12.8, -69.0], [2.6, 0.6, 2.6], "#1a1a1e")
    b.rig("rr_smoke", -104.0, y + 13.2, -69.0, wind=[0.7, 0.4], h=20.0, colour="#e8e4dc", size=1.6, rate=0.3, n=7)
    b.box([-96.0, y + 1.6, -66.0], [0.8, 3.2, 0.8], WOOD_DARK)
    b.rig("airships_wheel", -96.0, y + 3.4, -65.4, s=1.0)
    _vent(b, -99.0, y + 6.6, -70.5, math.pi / 2.0)
    _lantern(b, -106.6, y, -49.0, 3.2)
    b.rig("airships_crew", -98.0, y, -51.0, job="swab", yaw=math.pi)
    # crates lashed down on the cargo deck (the way weaves between them)
    for x, z, w, h, d in ((-91.5, -53.5, 4.0, 3.2, 3.6), (-91.0, -67.5, 3.6, 4.0, 4.0), (-81.0, -67.5, 4.0, 3.0, 4.0),
                          (-80.5, -52.5, 3.4, 2.6, 3.0), (-69.0, -53.0, 3.0, 3.6, 3.4)):
        _crate(b, x, cy, z, w, h, d, WOOD_LIGHT if int(x) % 2 else "#c8a070")
    _crate(b, -81.0, cy + 3.0, -67.5, 2.6, 2.2, 2.6, "#c8a070")
    _coil(b, -84.0, cy, -55.0)
    _skylight(b, -70.0, cy, -66.5, 4.0, 4.0)
    # the fore well, crates and the stowaway's barrel, the bow crane
    _crate(b, -61.0, y, -68.0, 5.0, 4.0, 4.0, "#c8a070")
    _crate(b, -61.0, y + 4.0, -68.0, 3.0, 2.4, 3.0, WOOD_LIGHT)
    _barrel(b, -59.0, y, -53.6, 0.9)
    b.rig("airships_stowaway", -59.0, y + 2.4, -53.6)
    _coil(b, -55.0, y, -52.0)
    b.cyl([-52.0, y + 8.0, -69.0], [2.4, 16.0, 2.4], NAVY)
    b.box([-52.0, y + 1.0, -69.0], [4.0, 2.0, 4.0], IRON, material="metal")
    b.box([-54.6, y + 14.0, -69.0], [2.4, 2.4, 2.4], IRON, material="metal")
    jib = [(-52.0, y + 15.6, -69.0), (-35.0, 38.0, -60.0)]
    dx, dy, dz = jib[1][0] - jib[0][0], jib[1][1] - jib[0][1], jib[1][2] - jib[0][2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    b.box([(jib[0][0] + jib[1][0]) / 2.0, (jib[0][1] + jib[1][1]) / 2.0, (jib[0][2] + jib[1][2]) / 2.0],
          [0.9, 0.9, length], BRASS, collide=False, material="metal",
          r=[-math.atan2(dy, math.hypot(dx, dz)), math.atan2(dx, dz), 0.0])
    b.cyl([-35.0, 38.0, -60.0], [1.6, 1.2, 1.6], IRON, collide=False, r=[math.pi / 2.0, 0.0, 0.0], material="metal")
    # her bag overhead, struts, bunting, her propeller and her anchor
    _bag(b, -77.0, -60.0, 70.0, 26.0, 46.0, 22.0, "#d8c8a0", RED, layers=8, name="GULLWING", stripe="#e4d6b0")
    _struts(b, (-104.0, -77.0, -50.0), (-71.4, -48.6), y, 46.0)
    _bunting(b, (-104.0, 45.0, -48.6), (-50.0, 45.0, -48.6), sag=2.4)
    b.rig("airships_prop", -119.0, 57.0, -60.0, yaw=math.pi / 2.0, r=5.0, colour=BRASS)
    b.rig("airships_anchor", -77.0, y - 12.0, -60.0, chain=10.0)
    _boat(b, -84.0, y + 3.0, -72.0, -1.0)
    c.node(-104.0, y, -60.0)
    c.power(-100.0, y, -55.0)
    c.node(-97.5, y, -60.0)
    c.node(-92.0, cy, -60.0, WALK, haz=lanes[0])
    c.node(-78.0, cy, -60.0, WALK, haz=lanes[1])
    c.node(-67.5, cy, -59.0)
    c.node(-60.0, y, -60.0)
    c.node(-52.0, y, -60.0)


def _swing_and_tender(c: Course, rng: random.Random) -> None:
    """The cargo crane's pallet swings over to the tender Kittiwake; CP1 on
    her deck, and her rigging: a crate, then the yards up the mainmast to
    the crow's nest -- and the ship's cat, watching."""
    b = c.b
    y = 26.0
    swing = c.swing((-43.5, y, -60.0), (-26.5, y, -60.0), length=14.0, period=5.2, look="cargo",
                    deck=(4.2, 4.2))
    c.node(-47.0, y, -60.0, WALK, carry=swing)
    x0, x1, z0, z1 = -24.0, 10.0, -72.0, -48.0
    _hull(c, x0, x1, z0, z1, y, "#2a5a4a", BRASS, prow=6.0, bow="x1")
    _rails_x(b, x0 + 2.0, x1 - 1.0, z1, y, side=1.0)
    _rails_x(b, x0 + 2.0, -9.0, z0, y, side=-1.0)
    c.node(-22.0, y, -60.0)
    c.checkpoint(-16.0, y, -60.0, "the cargo swing", yaw=math.pi / 2.0)
    c.power(-20.0, y, -53.0)
    # the mainmast, the crate at its foot, the yards up it, the crow's nest
    b.cyl([0.0, 43.0, -60.0], [3.6, 34.0, 3.6], WOOD_DARK)
    _crate(b, -10.0, y, -60.0, 5.0, 4.0, 5.0, "#c8a070")
    yards = ((-2.0, 34.0, -71.5), (9.5, 38.0, -64.5))
    for x, yy, z in yards:
        c.deck(x - 2.5, x + 2.5, z - 2.5, z + 2.5, yy, colour=WOOD_LIGHT, trim=WOOD_DARK, under=False)
    b.box([-1.0, 36.5, -66.65], [0.5, 0.5, 9.7], WOOD_DARK, collide=False)
    b.box([4.75, 40.5, -62.25], [6.9, 0.5, 0.5], WOOD_DARK, collide=False)
    for x, yy, z in yards:
        for e in (-1.6, 1.6):
            b.box([x + e, yy + 1.2, z], [0.12, 2.4, 0.12], "#d8c8a8", collide=False)
    nest = 42.0
    c.deck(-6.0, 6.0, -66.0, -54.0, nest, colour=WOOD, trim=BRASS, under=False)
    b.box([-1.0, nest + 1.2, -54.2], [10.0, 2.4, 0.4], WOOD_DARK)
    b.box([-5.8, nest + 1.2, -60.0], [0.4, 2.4, 12.0], WOOD_DARK)
    b.box([-3.0, nest + 1.2, -65.8], [6.0, 2.4, 0.4], WOOD_DARK)
    b.rig("airships_cat", -4.6, nest + 2.4, -54.2)
    b.rig("airships_signal", 0.0, 58.0, -58.0, yaw=0.0, colour="#5aff8a", every=3.4)
    # her deck: a skylight, vents, coils, a lantern, the crew
    _skylight(b, -6.0, y, -51.0, 4.0, 3.0)
    _vent(b, 6.0, y, -51.0, -math.pi / 2.0, GREEN)
    _coil(b, -21.0, y, -68.0)
    _lantern(b, -23.0, y, -49.0, 3.2)
    b.rig("airships_crew", -6.0, y, -69.0, job="haul", yaw=0.0)
    for k in range(6):
        b.rig("airships_ropes", -23.0 + k * 1.4, y + 1.6, -48.6, q=[-2.0 + k * 0.4, nest, -55.0], drops=[])
    _bag(b, -7.0, -60.0, 40.0, 22.0, 62.0, 18.0, "#e8e0d0", GREEN, layers=7, name="KITTIWAKE", stripe="#f0eae0")
    _struts(b, (-20.0, 6.0), (-71.4, -48.6), y, 62.0)
    b.rig("airships_prop", -33.0, 71.0, -60.0, yaw=math.pi / 2.0, r=4.0, colour=BRASS)
    b.rig("airships_kite", -24.0, y + 2.0, -70.0, q=[-60.0, 64.0, -100.0])
    _bunting(b, (-20.0, 61.0, -48.6), (6.0, 61.0, -48.6))
    c.node(-15.6, y, -60.0, JUMP)
    c.node(-10.0, y + 4.0, -60.0, JUMP)
    c.node(-2.0, 34.0, -71.5, JUMP)
    c.node(9.5, 38.0, -64.5, JUMP)
    c.node(4.4, nest, -62.6)


def _zip_and_frigate(c: Course, rng: random.Random) -> None:
    """The zipline down from the crow's nest to the frigate Thunderhead's
    quarterdeck; her waist with its deck fans (hop them), her guns run out,
    and CP2 up on her forecastle."""
    b = c.b
    y = 32.0
    qd = y + 2.0
    zid = c.zipline((4.4, 42.0, -57.2), (66.0, qd, -24.0), sag=3.0, speed=34.0, look="rope")
    c.node(4.4, 42.0, -57.2, WALK, zip=zid)
    x0, x1, z0, z1 = 58.0, 134.0, -40.0, -8.0
    _hull(c, x0, x1, z0, z1, y, NAVY, BRASS, prow=9.0, bow="x1")
    _raise(c, x0, 72.0, z0, z1, y, qd, skip=("x0", "z0", "z1"))
    _raise(c, 118.0, x1, z0, z1, y, qd, skip=("x1", "z0", "z1"))
    _rails_x(b, 72.0, 118.0, z1, y, gaps=((74.0, 79.0), (90.0, 95.0), (110.0, 115.0)), side=1.0)
    _rails_x(b, 72.0, 118.0, z0, y, gaps=((74.0, 79.0), (90.0, 95.0), (110.0, 115.0)), side=-1.0)
    _rails_x(b, 118.0, x1 - 1.0, z1, qd, side=1.0, buoys=False)
    _rails_x(b, 118.0, x1 - 1.0, z0, qd, side=-1.0, buoys=False)
    for gx in (86.0, 102.0):
        _gun(b, gx, y, z1 - 2.4, 0.0, 1.0)
        _gun(b, gx, y, z0 + 2.4, 0.0, -1.0)
    _gun(b, 64.0, qd, z1 - 2.4, 0.0, 1.0)
    fans = [c.sweeper(82.0, y, -24.0, 8.5, w=1.2, h=1.4, arms=2, speed=1.4, look="prop"),
            c.sweeper(106.0, y, -24.0, 8.5, w=1.2, h=1.4, arms=3, speed=-1.2, phase=0.5, look="prop")]
    # the broadside's cannonballs (only while the Black Squadron fires)
    for k, xb in enumerate((76.5, 92.5, 112.5)):
        c.roller(xb, y, -7.0, xb, y, -44.0, r=1.2, period=2.2, travel=0.6, phase=k * 0.7, look="cannonball",
                 twist=True)
    # her mast, her wheel on the quarterdeck, skylights, vents, coils, lanterns
    b.cyl([100.0, y + 14.0, -36.0], [2.0, 28.0, 2.0], WOOD_DARK)
    b.box([100.0, y + 2.4, -36.0], [3.0, 4.8, 3.0], WOOD_DARK)
    b.box([100.0, y + 24.0, -34.6], [12.0, 0.6, 0.4], WOOD_DARK, collide=False)
    b.box([100.0, y + 20.0, -34.25], [10.8, 7.4, 0.3], CANVAS, collide=False)
    b.box([61.5, qd + 1.6, -16.0], [0.8, 3.2, 0.8], WOOD_DARK)
    b.rig("airships_wheel", 61.5, qd + 3.4, -15.4, s=1.1)
    b.rig("airships_crew", 61.0, qd, -36.0, job="haul", yaw=math.pi / 2.0)
    b.rig("airships_crew", 126.0, qd, -36.0, job="salute", yaw=0.0)
    _skylight(b, 94.0, y, -24.0, 3.0, 4.0)
    for vx, vz in ((76.0, -36.0), (116.0, -12.0)):
        _vent(b, vx, y, vz, math.pi, NAVY)
    _coil(b, 90.0, y, -11.5)
    _coil(b, 70.0, qd, -11.5)
    for lx in (73.0, 117.0):
        _lantern(b, lx, y, -9.4, 3.0)
    _bag(b, 96.0, -24.0, 78.0, 28.0, 52.0, 22.0, NAVY_LIGHT, "#ffffff", layers=8, name="THUNDERHEAD",
         stripe="#4a7ac8")
    _struts(b, (64.0, 96.0, 121.0), (-39.4, -8.6), y, 52.0)
    b.rig("airships_prop", 47.0, 63.0, -24.0, yaw=math.pi / 2.0, r=5.5, colour=BRASS)
    b.rig("airships_anchor", 96.0, y - 12.0, -24.0, chain=12.0)
    _boat(b, 100.0, y + 3.0, -8.0, 1.0)
    _bunting(b, (64.0, 51.0, -8.6), (128.0, 51.0, -8.6), sag=2.6)
    c.node(66.0, qd, -24.0)
    c.power(68.0, qd, -33.0)
    c.node(70.0, qd, -16.0)
    c.node(75.5, y, -16.0, WALK, haz=fans[0])
    c.node(94.0, y, -16.0)
    c.node(94.0, y, -32.0, WALK, haz=fans[1])
    c.node(114.5, y, -30.0)
    c.checkpoint(124.0, qd, -30.0, "the deck fans", yaw=math.pi / 2.0, r=6.0)


def _bow_chaser(c: Course, rng: random.Random) -> int:
    """The bow chaser: a long brass gun on a swivel at the frigate's bow,
    sweeping its aim across the gap to the flagship."""
    b = c.b
    qd = 34.0
    can = c.cannon(128.0, qd, -14.0, (124.0, 46.0, 36.0), pitch=0.8, amp=0.45, period=4.6, phase=0.0,
                   barrel=5.0, look="brass")
    b.box([128.4, qd + 0.04, -19.1], [3.2, 0.08, 3.2], "#1a1a1a", collide=False, decal="hazard")
    c.node(128.4, qd, -23.4, WALK, cannon=can)
    return can


def _flagship(c: Course, rng: random.Random) -> float:
    """The flagship Sovereign: the landing on her forecastle, her two cargo
    hatches in the waist opening on the sky and shutting again, the capstan
    turning, the stair to the quarterdeck and CP3, and the lift up her
    gantry to the catwalk on top of her bag.  Returns the top's deck."""
    b = c.b
    y = 44.0
    fc = y + 2.0
    x0, x1, z0, z1 = 112.0, 170.0, 28.0, 64.0
    cz = (z0 + z1) / 2.0
    # the deck, laid round the two hatches (switchable tiles)
    c.deck(x0, 132.0, z0, z1, y, colour=WOOD, trim=BRASS, skip=("x0", "x1"), under=False)
    c.deck(136.0, 139.0, z0, z1, y, colour=WOOD, trim=BRASS, skip=("x0", "x1"), under=False)
    c.deck(143.0, x1, z0, z1, y, colour=WOOD, trim=BRASS, skip=("x0",), under=False)
    for hx0, hx1 in ((132.0, 136.0), (139.0, 143.0)):
        c.deck(hx0, hx1, z0, 40.0, y, colour=WOOD, trim=BRASS, skip=("x0", "x1", "z1"), under=False)
        c.deck(hx0, hx1, 52.0, z1, y, colour=WOOD, trim=BRASS, skip=("x0", "x1", "z0"), under=False)
        c.tile("hatch_%d" % int(hx0), hx0, hx1, 40.0, 52.0, y, "#5a4632", group="hatches")
        for zz in (39.8, 52.2):
            b.box([(hx0 + hx1) / 2.0, y + 0.03, zz], [hx1 - hx0, 0.06, 0.4], "#1a1a1a", collide=False, decal="hazard")
    c.blinking("hatches", period=3.4, on=0.6, phase=0.0)
    _tiers(b, x0, x1, z0, z1, y - DECK_T, "#f4ecd8", RED, hole=(131.4, 143.6, 39.4, 52.6))
    _portholes(b, x0, x1, z0, z1, y - DECK_T)
    _raise(c, x0, 126.0, z0, z1, y, fc, skip=("x0", "z0", "z1"))
    # her bow: a stepped prow to the west, the Sovereign's lion on its tip
    for a0, a1, f in ((0.0, 4.0, 0.72), (4.0, 7.0, 0.46), (7.0, 9.0, 0.22)):
        b.box([x0 - (a0 + a1) / 2.0, y - DECK_T / 2.0, cz], [a1 - a0, DECK_T, (z1 - z0) * f], WOOD, studs=True)
        b.box([x0 - (a0 + a1) / 2.0, y - DECK_T - 2.5, cz], [a1 - a0, 5.0, (z1 - z0) * f - 1.0], "#f4ecd8")
    b.box([x0 - 9.6, y + 1.6, cz], [1.2, 3.2, 2.0], BRASS, material="metal")
    b.box([x0 - 10.0, y + 3.7, cz], [2.0, 1.0, 2.4], BRASS, material="metal")
    # the rails: none round the forecastle (the landing) or the hatches
    _rails_x(b, 146.0, 160.0, z1, y, side=1.0)
    _rails_x(b, 146.0, 158.0, z0, y, side=-1.0)
    for gx in (116.0, 124.0):
        _gun(b, gx, fc, z1 - 2.6, 0.0, 1.0)
    _skylight(b, 118.0, fc, 46.0, 4.0, 5.0)
    _vent(b, 154.0, y, 58.0, math.pi, RED)
    _coil(b, 147.0, y, 58.5)
    for lx in (129.0, 157.0):
        _lantern(b, lx, y, 63.0, 3.2)
    # the broadside's cannonballs (only while the Black Squadron fires)
    c.roller(128.5, y, 65.0, 128.5, y, 24.0, r=1.2, period=2.4, travel=0.62, phase=0.4, look="cannonball", twist=True)
    c.roller(146.5, y, 65.0, 146.5, y, 24.0, r=1.2, period=2.4, travel=0.62, phase=1.2, look="cannonball", twist=True)
    # the capstan at her waist, its bars sweeping round
    cap = c.sweeper(151.0, y, 47.0, 5.6, w=1.0, h=2.2, arms=4, speed=1.1, look="capstan")
    # the stair up to the quarterdeck, and the quarterdeck
    qy = 50.0
    c.deck(162.0, x1, z0 + 1.0, z1 - 1.0, qy, colour=WOOD, trim=BRASS, under=False, skip=("x0",))
    b.box([166.0, (y + qy - DECK_T) / 2.0, cz], [8.0, qy - DECK_T - y, z1 - z0 - 2.0], "#f4ecd8")
    flight(b, "x", 158.0, 162.0, 30.0, 38.0, y, qy, WOOD, fill=y)
    c.roller(166.0, qy, 64.0, 166.0, qy, 26.0, r=1.2, period=2.6, travel=0.66, phase=2.0, look="cannonball",
             twist=True)
    b.rig("airships_crew", 168.0, qy, 32.0, job="salute", yaw=-math.pi / 2.0)
    b.box([168.0, qy + 1.8, 59.0], [0.8, 3.6, 0.8], WOOD_DARK)
    b.rig("airships_wheel", 167.4, qy + 3.6, 59.0, yaw=-math.pi / 2.0, s=1.3)
    _lantern(b, 163.0, qy, 61.5, 3.0)
    # her bag overhead, the struts, her propellers, bunting, a boat, an anchor
    top = _bag(b, 136.0, cz, 62.0, 32.0, 62.0, 30.0, "#f4ecd8", RED, layers=10, tail="x1", name="SOVEREIGN",
               stripe="#fbf6ea")
    _struts(b, (116.0, 136.0, 156.0), (z0 + 0.6, z1 - 0.6), y, 62.0)
    b.rig("airships_prop", 173.0, 77.0, 34.0, yaw=math.pi / 2.0, r=6.0, colour=BRASS)
    b.rig("airships_prop", 173.0, 77.0, 58.0, yaw=math.pi / 2.0, r=6.0, colour=BRASS)
    _bunting(b, (116.0, 61.0, z1 - 0.6), (156.0, 61.0, z1 - 0.6), sag=2.4)
    _bunting(b, (116.0, 61.0, z0 + 0.6), (156.0, 61.0, z0 + 0.6), sag=2.4)
    b.rig("airships_anchor", 136.0, y - 14.0, cz, chain=14.0)
    _boat(b, 150.0, y + 3.0, z1, 1.0)
    # the lift's gantry beside her stern, and the catwalk from its head
    deck_y = top + DECK_T
    for gz in (41.5, 50.5):
        b.box([177.5, (y - 6.0 + deck_y + 6.0) / 2.0, gz], [1.0, deck_y - y + 12.0, 1.0], IRON, material="metal")
    for k in range(7):
        b.box([177.5, y - 2.0 + k * 8.0, cz], [0.6, 0.6, 8.0], IRON, collide=False, material="metal")
    b.box([177.5, y - 6.6, cz], [3.0, 1.2, 11.0], IRON, material="metal")
    b.cyl([177.5, deck_y + 6.6, cz], [2.4, 1.2, 2.4], BRASS, collide=False, r=[math.pi / 2.0, 0.0, 0.0],
          material="metal")
    b.box([177.5, deck_y + 6.0, cz], [1.2, 0.6, 10.0], IRON, collide=False, material="metal")
    c.deck(146.0, 171.0, 42.0, 50.0, deck_y, colour=WOOD, trim=BRASS, under=False, skip=("x0",))
    for zz in (41.75, 50.25):
        b.box([158.5, deck_y + 1.0, zz], [25.0, 0.3, 0.3], BRASS, collide=False, material="metal")
        for k in range(6):
            b.box([147.5 + k * 4.6, deck_y + 0.5, zz], [0.3, 1.0, 0.3], BRASS, collide=False, material="metal")
    lift = c.shuttle((173.5, qy, cz), (173.5, deck_y, cz), period=8.4, dwell=0.22, look="lift", deck=(4.6, 4.6),
                     reach=4.2, board_dir=(1.0, 0.0), land_dir=(-1.0, 0.0))
    # the route: the landing, down into the waist, the hatches, round the
    # capstan, up to CP3, the lift
    c.node(124.0, fc, 36.0)
    c.power(122.0, fc, 56.0)
    c.node(123.6, fc, 44.0)
    c.node(129.4, y, 46.0, WALK, blink="hatches")
    c.node(146.0, y, 46.0, WALK, haz=cap)
    c.node(155.0, y, 34.0)
    c.node(164.0, qy, 34.0)
    c.checkpoint(166.0, qy, cz, "the Sovereign's deck", yaw=math.pi / 2.0, r=4.0)
    c.node(169.3, qy, cz, WALK, carry=lift)
    c.node(167.0, deck_y, cz)
    c.node(150.0, deck_y, cz)
    return deck_y


def _top(c: Course, rng: random.Random, deck_y: float) -> None:
    """The top of the Sovereign's bag: the Admiral with his telescope, the
    ensign, the bell, and the finish."""
    b = c.b
    top = deck_y
    c.deck(124.0, 146.0, 36.0, 56.0, top, colour=WOOD, trim=BRASS, under=False, skip=("x1",))
    b.box([127.0, top + 3.0, 53.0], [0.6, 6.0, 0.6], WOOD_DARK)
    b.rig("rr_flag", 127.0, top + 6.2, 53.0, h=4.5, colour=RED, w=6.0)
    b.box([141.0, top + 0.5, 52.5], [3.0, 1.0, 3.0], BRASS, material="metal")
    b.rig("airships_admiral", 141.0, top + 1.0, 52.5)
    b.box([130.0, top + 1.6, 39.0], [0.4, 3.2, 0.4], WOOD_DARK)
    b.box([130.0, top + 3.4, 39.0], [0.4, 0.4, 3.0], WOOD_DARK)
    b.rig("airships_bell", 130.0, top + 3.0, 39.0, s=1.0)
    for zz in (35.75, 56.25):
        b.box([135.0, top + 1.0, zz], [22.0, 0.3, 0.3], BRASS, collide=False, material="metal")
        for k in range(6):
            b.box([124.5 + k * 4.2, top + 0.5, zz], [0.3, 1.0, 0.3], BRASS, collide=False, material="metal")
    for lx, lz in ((125.0, 37.0), (145.0, 37.0), (125.0, 55.0)):
        _lantern(b, lx, top, lz, 2.6)
    c.node(140.0, top, 46.0)
    c.checkpoint(134.0, top, 46.0, "the top of the Sovereign", r=7.0, finish=True, yaw=math.pi / 2.0)
    c.node(133.5, top, 46.5)


def build(b: ArenaArea) -> None:
    rng = random.Random(6613)
    b.void = True
    b.kill_y = -60.0
    _sky(b, rng)
    _black_squadron(b)
    c = Course(b, THEME)
    _dock(c, rng)
    _gangway(c, rng)
    _freighter(c, rng)
    _swing_and_tender(c, rng)
    _zip_and_frigate(c, rng)
    _bow_chaser(c, rng)
    deck_y = _flagship(c, rng)
    _top(c, rng, deck_y)
    b.camera(-178.0, 44.0, -96.0, -110.0, 26.0, -60.0)
    b.camera(-48.0, 64.0, -112.0, -10.0, 36.0, -60.0)
    b.camera(150.0, 60.0, -72.0, 100.0, 34.0, -24.0)
    b.camera(84.0, 110.0, 96.0, 140.0, 70.0, 40.0)
    c.done(fall_y=8.0, twist="broadside", twist_every=[36.0, 50.0], twist_for=12.0, warn=3.0,
           round_seconds=200.0, accent="#d8a838")
    for name, x, z in (("the sky-dock", -152.0, -60.0), ("the gangway", -126.0, -58.0), ("the Gullwing", -80.0, -60.0),
                       ("the cargo swing", -35.0, -60.0), ("the Kittiwake", -10.0, -60.0),
                       ("the crow's nest", 0.0, -60.0), ("the zipline", 34.0, -42.0), ("the Thunderhead", 92.0, -24.0),
                       ("the bow chaser", 126.0, -16.0), ("the Sovereign", 136.0, 46.0),
                       ("the lift", 173.0, 46.0), ("the top of the Sovereign", 136.0, 50.0)):
        b.landmark(x, z, name)
