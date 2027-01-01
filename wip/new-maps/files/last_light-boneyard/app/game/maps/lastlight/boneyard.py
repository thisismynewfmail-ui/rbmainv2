"""The Boneyard -- Harrow Dry Lake Airpark, where airliners go to retire, and
Final Approach (pop. 212), the salvage town built out of the ones that were
cut up.  Sundown; the sun stands on the horizon at the end of the main street
and everything in the place throws a shadow four times as long as it is tall.

Layout (north is +z; the sun is over the west end, out past the fence)::

   z +280 ..............................................................................
          THE WRECKERS' YARD      |  THE TAILFIN MAZE        |       THE MESA
          the crane, the scrap    |  a hundred cut-off tails |  four storeys of red rock,
          hill, MOO AIR halfway   |  and the GREAT TAIL, a   |  the radome, the best seats
          through THE SHEAR,      |  stair up it to 34       |  in the house; ECHO CANYON
          the hoops               |                          |  and a cave underneath
   z +150 - - - - - - - -  YETI --+------ St. ELMO'S --------+- - - - - - - - - - - - - -
                         CARGO    | churchyard  water tower  | A  FIRST CLASS
   z +90  ............ (mouth     | ROW 1  Aisle   RAFT SHACK| R  TRAILER PARK
                        open)     | prop    St.    THE POOL  | R
          ==== BIG HARRIET =====> | garden  :  DUTY FREE     | O   THE AIRSHIP SHED
   z   0  == (wings: a bridge) => | DINER ==+== Window St. ==+=wing=> (the Duchess)
          the JET BLAST APRON     | BLACK BOX  AIR MAIL      | Y   ---------------------
          ==== PAN-GALACTIC ====> | MAYDAY  LAYOVER MOTEL    | O   THE RIGGERS' WORKSHOP
   z -98  ......... (baggage ramp)| TERMINAL (the board) [TWR]+=engines=> the road to the gate
   z -160 ============================ RUNWAY 13 ==========[ THE OVERRUN ]================
          FLAMINGO AIR 713 | WASH ME | THE SILO (and its lid)| dry  |    THE GEAR WOOD
   z -280 ............... seat 13F ..................................... the Thunderbird ...

Everybody deploys in the riggers' workshop, against the south side of the
airship shed, with the arroyo between it and the town.

What makes it this place:

* **The jets.**  Big Harriet, Air Harrow's last jumbo, nose to tail on the
  inside: up the airstairs, down two aisles, out over either wing, up the
  stair to the lounge, through it to the flight deck or out along her roof.
  The Pan-Galactic trijet, whose wingtip all but touches Harriet's: up the
  stair under her tail, and through the third engine at the root of the fin.
  Yeti Cargo, whose visor is up, so that you go in through the teeth; the
  Overrun, which ran off the runway into the arroyo and has been a bridge
  since; Flamingo Air 713, where somebody in 13F is still waiting.
* **The engine.**  The lure is number two's starter, on Harriet's flight
  deck.  It is the last one that turns over, it is heard for miles, and it
  brings the whole horde running on to the apron between the two jets' wings
  -- a killing ground with a wing, a roof and two sets of stairs over it.
* **Under it.**  The baggage hall beneath the terminal (glass in the floor
  over the carousel), reached by the dead escalators, the tugs' ramp, the
  dock in the arroyo's bank and the long walk under the runway to the silo:
  stairs round a square shaft, and at the bottom the island where all lost
  luggage ends up.
* **The light.**  :func:`_shadows` works the evening's shadows out from the
  finished place, and lays them; the script turns the renderer's sun gold.

The levels: the desert 0, the town's terrace 3, the arroyo's bed -10, the
baggage hall -20, the silo's bottom -36; the jets' decks at 11 and 12, the
trijet's engine at 25, the terminal's roof 21, the lookout on the Great Tail
34, the mesa 8, 16, 26 and 36, the control room 39.
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .kit import (
    FLOOR, GLASS, STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT, Area, barrel_spot, building,
    carve, crate, deploy_pad, flight, holed_wall, plate, rect, room_walls, sign_decal, slab,
    strip_light, supply_ammo, supply_med, threshold, wall, wall_sign)
from ..relay.kit import ellipse_rects, tier_stack

Rect = Tuple[float, float, float, float]

HALF = 280.0
SUN_TAN = 0.25          # how low the sun is: a shadow is four times as long as its thing is tall
SKY = {"top": "#7a4a9e", "horizon": "#ff9450", "sun": [-0.97, 0.2425, 0.0],
       "clouds": 0.5, "tint": "#ffb482"}
AMBIENT = "#e8a088"
GROUND = "#e3b487"
FOG = 700.0

# ----------------------------------------------------------------- palette
SAND = "#ffdc9e"
SAND_HI = "#ffe8b4"
SAND_LO = "#f2c380"
EARTH = "#b0603a"
STRATA = ("#c8683f", "#b2522f", "#dd8653", "#9e4529", "#eaa474", "#c05c38")
APRON = "#ddd6c2"
APRON_DARK = "#c6bca8"
TARMAC = "#5c525c"
TARMAC_DARK = "#4a424c"
PAINT = "#f4efe2"
YELLOW = "#f6b82a"
ORANGE = "#f2701f"
ALU = "#c9cdd6"
ALU_DARK = "#8d939e"
CHROME = "#dfe3ea"
GUNMETAL = "#4b505a"
RUBBER = "#26242a"
WHITE = "#f7f3ea"
SHADE = "#2c1242"       # what the long shadows are washed with
LEVEL = 0.4             # the top of the apron, the runway and the roads


# ================================================================ liveries
class Livery:
    """An airline's paint: ``top`` over the windows, ``band`` round them,
    ``low`` under them, the belly, the fin (a colour a tier, root to tip),
    the badge on it, and the ink its name is written in."""

    def __init__(self, name: str, top: str, band: str, low: str, fin: Sequence[str], logo: str,
                 ink: str, seat: str, trim: str, belly: str = ALU):
        self.name, self.top, self.band, self.low, self.fin = name, top, band, low, list(fin)
        self.logo, self.ink, self.seat, self.trim, self.belly = logo, ink, seat, trim, belly


HARROW = Livery("AIR HARROW", WHITE, "#d8262e", WHITE, ["#d8262e"], "by_harrow", "#d8262e", "#b8323a",
                "#f2b52e")
GALACTIC = Livery("PAN-GALACTIC", "#f2f0f6", "#1f2f86", "#2b41b0", ["#1f2f86", "#2436a0", "#2b41b0", "#3a55c8"],
                  "by_galactic", WHITE, "#3a55c8", "#f2c83a")
FLAMINGO = Livery("FLAMINGO AIR", "#ff8fb8", "#f2487f", "#ffb7d0", ["#f2487f", "#f7649a", "#ff8fb8", "#ffb7d0"],
                  "by_flamingo", WHITE, "#19a8a0", "#ffe06a")
YETI = Livery("YETI CARGO", "#eaf6fb", "#58b6dd", "#a9dcf0", ["#58b6dd", "#7cc8e8", "#a9dcf0", "#eaf6fb"], "by_yeti",
              "#20588a", "#58b6dd", "#20588a")
SUNNY = Livery("SUNNY SIDE AIRWAYS", "#fff4d2", "#ffc21f", "#fff4d2", ["#ffc21f", "#ffd24e", "#ffe07e", "#fff4d2"],
               "by_sunny", "#f28a1c", "#f28a1c", "#f2701f")
OWL = Livery("NIGHT OWL EXPRESS", "#4a2f86", "#2c1a5a", "#5b3ba2", ["#2c1a5a", "#3b2474", "#4a2f86", "#5b3ba2"], "by_owl",
             "#ffd76a", "#8a5ad8", "#ffd76a")
MOO = Livery("DAIRYLAND", "#fbfaf5", "#2c2a30", "#fbfaf5", ["#fbfaf5"], "by_moo", "#2c2a30", "#4aa84e", "#4aa84e")
MOTH = Livery("MOTHBALL", "#bfe3c4", "#2f8f6b", "#dff2dd", ["#2f8f6b", "#48a883", "#7cc6a2", "#bfe3c4"], "by_moth",
              "#1f5f48", "#2f8f6b", "#f2d46a")
FIESTA = Livery("AERO FIESTA", "#fff1dc", "#16a27a", "#ff7a2a", ["#16a27a", "#ffc21f", "#ff7a2a", "#e23a52"], "by_fiesta",
                "#e23a52", "#e23a52", "#ffc21f")
ZEPHYR = Livery("ZEPHYR & SONS", "#d9f4f2", "#1aa7b4", "#8fdcdc", ["#1aa7b4", "#3fbcc4", "#8fdcdc", "#d9f4f2"], "by_zephyr",
                "#0f6d7a", "#1aa7b4", "#ff6f59")
FLEET = [HARROW, GALACTIC, FLAMINGO, YETI, SUNNY, OWL, MOO, MOTH, FIESTA, ZEPHYR]


# =============================================================== the ground
class Land:
    """The desert floor and what is laid on it, on every level there is.

    A cover is laid on a ``base`` (the sand is 0, the town's terrace 3) and
    never overlaps another on the same one: each is carved round what went
    down before it.  Holes are left open through everything; hollows only
    through the desert itself (what is over them is somebody's floor).  Every
    surface that takes a shadow is written down here, with whatever hides it,
    so that the last thing built can lay the long evening shadows on them."""

    def __init__(self, b: Area):
        self.b = b
        self.covers: List[Tuple[Rect, float]] = []
        self.holes: List[Rect] = []
        self.hollows: List[Rect] = []
        self.lit: List[Tuple[Rect, float]] = []
        self.ghosts: List[Tuple[Rect, float, float]] = []     # what is drawn by a rig, and still casts

    def dig(self, *areas: Rect) -> None:
        self.holes.extend(areas)

    def hollow(self, *areas: Rect) -> None:
        self.hollows.extend(areas)

    def on(self, base: float) -> List[Rect]:
        return [r for r, y in self.covers if abs(y - base) < 1e-6]

    def stand(self, area: Rect, base: float = 0.0) -> None:
        """Something stands here: nothing is laid under it, no shadow falls."""
        self.covers.append((area, base))

    def lay(self, area: Rect, top: float, colour: str, base: float = 0.0, lit: bool = True, **kw) -> None:
        pieces = carve(area, self.on(base) + self.holes)
        self.covers.append((area, base))
        for r in pieces:
            if r[1] - r[0] < 1e-3 or r[3] - r[2] < 1e-3:
                continue
            slab(self.b, r, top, top - base, colour, **kw)
            if lit:
                self.lit.append((r, top))

    def takes_shadow(self, area: Rect, top: float) -> None:
        self.lit.append((area, top))


def _spans(pieces: Sequence[Tuple[float, float]], gap: float = 0.0) -> List[List[float]]:
    """Intervals joined where they touch (or nearly: ``gap``)."""
    out: List[List[float]] = []
    for a, c in sorted(pieces):
        if out and a <= out[-1][1] + gap:
            out[-1][1] = max(out[-1][1], c)
        else:
            out.append([a, c])
    return out


def _shadows(b: Area, land: Land) -> int:
    """The evening's long shadows, laid as thin washes of violet.

    The sun stands exactly over the west end of Window Street, so a shadow
    runs straight along +x and a box's is a rectangle: from under its near
    lower edge to where the light comes over its far upper one.  Every solid
    thing in the finished place casts; every surface in ``land.lit`` takes,
    where nothing laid on it hides it.  It is worked out in rows, the rows'
    shadows joined where they touch, and rows alike glued back together, so
    no two washes ever overlap."""
    reach = 1.0 / SUN_TAN
    row = 2.0
    casters: Dict[int, List[Tuple[float, float, float, float]]] = {}
    for p in b.parts[b.start:]:
        if p.get("a", 1.0) < 0.999 or p.get("m") == "neon":
            continue
        sx, sy, sz = p["s"]
        turn = p.get("r")
        if turn:
            if abs(turn[0]) > 1e-3 or abs(turn[2]) > 1e-3:
                continue
            q = turn[1] / (math.pi / 2.0)
            if abs(q - round(q)) > 1e-3:
                continue
            if int(round(q)) % 2:
                sx, sz = sz, sx
        k = {"cyl": 0.86, "sph": 0.8, "cone": 0.6}.get(p.get("t", "box"), 1.0)
        sx, sz = sx * k, sz * k
        if sy < 0.35 or sz < 0.85 or p["p"][1] + sy / 2.0 < 0.9:
            continue
        x, y, z = p["p"][0] - b.ox, p["p"][1], p["p"][2] - b.oz
        k0, k1 = int(math.ceil((z - sz / 2.0) / row - 0.5)), int(math.floor((z + sz / 2.0) / row - 0.5))
        if k1 < k0:                      # thinner than a row: the row it is in
            k0 = k1 = int(math.floor(z / row))
        for r in range(k0, k1 + 1):
            casters.setdefault(r, []).append((x - sx / 2.0, x + sx / 2.0, y - sy / 2.0, y + sy / 2.0))
    for (x0, x1, z0, z1), y0, y1 in land.ghosts:
        for r in range(int(math.floor(z0 / row)), int(math.ceil(z1 / row))):
            casters.setdefault(r, []).append((x0, x1, y0, y1))
    count = 0
    for level in sorted({top for _, top in land.lit}):
        areas = [r for r, top in land.lit if top == level]
        hides = land.on(level) + land.holes + (land.hollows if level < 0.1 else [])
        z0, z1 = min(r[2] for r in areas), max(r[3] for r in areas)
        cuts = {k * row for k in range(int(math.floor(z0 / row)), int(math.ceil(z1 / row)) + 1)}
        cuts |= {v for r in areas + hides for v in (r[2], r[3]) if z0 <= v <= z1}
        lines = sorted(cuts)
        open_runs: Dict[Tuple[float, float], List[float]] = {}
        done: List[Tuple[float, float, float, float]] = []
        for za, zb in zip(lines, lines[1:]):
            if zb - za < 0.05:
                continue
            mid = (za + zb) / 2.0
            ground = _spans([(r[0], r[1]) for r in areas if r[2] < mid < r[3]], 0.01)
            covered = _spans([(r[0], r[1]) for r in hides if r[2] < mid < r[3]])
            free: List[Tuple[float, float]] = []
            for a, c in ground:
                at = a
                for ha, hc in covered:
                    if hc <= at or ha >= c:
                        continue
                    if ha > at:
                        free.append((at, ha))
                    at = max(at, hc)
                if at < c:
                    free.append((at, c))
            shade = []
            for (cx0, cx1, cy0, cy1) in casters.get(int(math.floor(mid / row)), ()):
                if cy1 < level + 0.7:
                    continue
                a = cx0 + (max(cy0, level) - level) * reach
                c = cx1 + min(cy1 - level, 34.0) * reach
                if c - a > 0.4:
                    shade.append((a, c))
            row_ = []
            for a, c in _spans(shade, 0.8):
                a, c = round(a), round(c)
                for fa, fc in free:
                    lo, hi = max(a, fa), min(c, fc)
                    if hi - lo >= 1.6:
                        row_.append((round(lo, 3), round(hi, 3)))
            # a row that is nearly the one before it carries that one's wash on
            now: Dict[Tuple[float, float], List[float]] = {}
            taken: List[Tuple[float, float]] = []
            for lo, hi in row_:
                key, since = (lo, hi), za
                for old, run in open_runs.items():
                    if abs(run[1] - za) < 1e-6 and abs(old[0] - lo) < 2.6 and abs(old[1] - hi) < 2.6 and old not in now \
                            and any(fa - 1e-6 <= old[0] and old[1] <= fc + 1e-6 for fa, fc in free) \
                            and not any(old[0] < q[1] and old[1] > q[0] for q in taken) \
                            and not any(old[0] < q[1] and old[1] > q[0] for q in row_ if q != key):
                        key, since = old, run[0]
                        break
                now[key] = [since, zb]
                taken.append(key)
            for key, run in open_runs.items():
                if key not in now or now[key][0] != run[0]:
                    done.append((key[0], key[1], run[0], run[1]))
            open_runs = now
        done += [(k_[0], k_[1], run[0], run[1]) for k_, run in open_runs.items()]
        for a, c, za, zb in done:
            if (c - a) * (zb - za) < 3.0:
                continue
            b.box([(a + c) / 2.0, level + 0.05, (za + zb) / 2.0], [c - a, 0.012, zb - za], SHADE,
                  collide=False, alpha=0.42)
            count += 1
    return count


# ================================================================ lettering
_GLYPHS = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10011 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "111 010 010 010 010 010 111", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001", "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "010 110 010 010 010 010 111",
    "2": "11110 00001 00001 01110 10000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "10001 10001 10001 11111 00001 00001 00001", "5": "11111 10000 11110 00001 00001 00001 11110",
    "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 00100 00100 00100",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
    "-": "000 000 000 111 000 000 000", "'": "1 1 0 0 0 0 0", ".": "0 0 0 0 0 0 1", "!": "1 1 1 1 1 0 1",
    "&": "01100 10010 01100 01101 10010 10010 01101", "/": "001 001 010 010 010 100 100", "?": "11110 00001 00001 00110 00100 00000 00100",
}
_STROKES: Dict[str, Tuple[int, List[Tuple[int, int, int, int]]]] = {}


def _strokes(ch: str) -> Tuple[int, List[Tuple[int, int, int, int]]]:
    """A letter as the fewest bars it can be cut into: ``(width, [(column,
    row, columns, rows)])``, row 0 at the foot.  An upright may cross a bar
    (uprights stand a hair prouder), two uprights or two bars never do."""
    if ch not in _STROKES:
        rows = _GLYPHS.get(ch, _GLYPHS["-"]).split()[::-1]
        wide = len(rows[0])
        cells = {(c, r) for r in range(7) for c in range(wide) if rows[r][c] == "1"}
        runs = []
        for (c, r) in sorted(cells):
            if (c - 1, r) not in cells:
                w = 1
                while (c + w, r) in cells:
                    w += 1
                runs.append((c, r, w, 1))
            if (c, r - 1) not in cells:
                h = 1
                while (c, r + h) in cells:
                    h += 1
                if h > 1:
                    runs.append((c, r, 1, h))
        bars, left = [], set(cells)
        while left:
            best = max(runs, key=lambda q: (sum((q[0] + i, q[1] + j) in left for i in range(q[2]) for j in range(q[3])), q[3], -q[0], -q[1]))
            bars.append(best)
            left -= {(best[0] + i, best[1] + j) for i in range(best[2]) for j in range(best[3])}
        _STROKES[ch] = (wide, bars)
    return _STROKES[ch]


def _lettering(b: Area, text: str, x: float, y: float, z: float, facing: str, h: float, colour: str,
               depth: float = 0.2, material: str = "", solid: bool = False, slant: float = 0.0) -> float:
    """``text`` in letters cut from sheet, ``h`` tall, centred on the point
    and standing ``depth`` proud of the plane it is on.  Returns its width."""
    px = h / 7.0
    adv = [((3 if ch == " " else _strokes(ch)[0]) + 1) * px for ch in text]
    total = sum(adv) - px
    rx, rz = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    at = -total / 2.0
    extra = {"material": material} if material else {}
    for ch, step in zip(text, adv):
        if ch != " ":
            for c, r, w, t in _strokes(ch)[1]:
                u = at + (c + w / 2.0) * px + slant * (r + t / 2.0) * px
                cy = y - h / 2.0 + (r + t / 2.0) * px
                deep = depth + (0.03 if t > 1 else 0.0)
                snug = 0.04 if t == 1 else 0.0                   # (a bar ends inside the upright it meets)
                sx, sz = (w * px - snug, deep) if rx else (deep, w * px - snug)
                b.box([x + rx * u + ox * deep / 2.0, cy, z + rz * u + oz * deep / 2.0], [sx, t * px - snug, sz], colour,
                      collide=solid, **extra)
        at += step
    return total


# ================================================================= aircraft
class Craft:
    """An aircraft's own axes: ``u`` along the fuselage toward the nose,
    ``v`` across it, ``y`` up.  Everything is built in them and comes out
    square to the map whichever way she is parked."""

    TURN = {"x+": (1, 0, 0, 1), "x-": (-1, 0, 0, -1), "z+": (0, 1, -1, 0), "z-": (0, -1, 1, 0)}
    SIDE = {"x+": ("x+", "x-", "z+", "z-"), "x-": ("x-", "x+", "z-", "z+"),
            "z+": ("z+", "z-", "x-", "x+"), "z-": ("z-", "z+", "x+", "x-")}

    def __init__(self, b: Area, x: float, z: float, nose: str):
        self.b, self.x, self.z, self.nose = b, x, z, nose
        self.fu, self.fw, self.vu, self.vw = self.TURN[nose]
        self.ahead, self.astern, self.left, self.right = self.SIDE[nose]
        self.fans: List[Tuple[List[float], float, str]] = []

    def at(self, u: float, v: float) -> Tuple[float, float]:
        return self.x + u * self.fu + v * self.vu, self.z + u * self.fw + v * self.vw

    def rect(self, u0: float, u1: float, v0: float, v1: float) -> Rect:
        xa, za = self.at(u0, v0)
        xb, zb = self.at(u1, v1)
        return rect(xa, xb, za, zb)

    def box(self, u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, c: str, **kw) -> None:
        r = self.rect(u0, u1, v0, v1)
        self.b.box([(r[0] + r[1]) / 2.0, (y0 + y1) / 2.0, (r[2] + r[3]) / 2.0], [r[1] - r[0], y1 - y0, r[3] - r[2]],
                   c, **kw)

    def pair(self, u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, c: str, **kw) -> None:
        """The same piece on either side of the centre line."""
        self.box(u0, u1, v0, v1, y0, y1, c, **kw)
        self.box(u0, u1, -v1, -v0, y0, y1, c, **kw)

    def flight(self, u0: float, u1: float, v0: float, v1: float, y0: float, y1: float, c: str, **kw) -> None:
        """Stairs along the fuselage from u0 (at y0) to u1 (at y1)."""
        (xa, za), (xb, zb) = self.at(u0, v0), self.at(u1, v1)
        if self.fu:
            flight(self.b, "x", xa, xb, min(za, zb), max(za, zb), y0, y1, c, **kw)
        else:
            flight(self.b, "z", za, zb, min(xa, xb), max(xa, xb), y0, y1, c, **kw)

    def across(self, v0: float, v1: float, u0: float, u1: float, y0: float, y1: float, c: str, **kw) -> None:
        """Stairs across it, from v0 (at y0) to v1 (at y1)."""
        (xa, za), (xb, zb) = self.at(u0, v0), self.at(u1, v1)
        if self.fu:
            flight(self.b, "z", za, zb, min(xa, xb), max(xa, xb), y0, y1, c, **kw)
        else:
            flight(self.b, "x", xa, xb, min(za, zb), max(za, zb), y0, y1, c, **kw)

    def text(self, text: str, u: float, v: float, y: float, h: float, c: str, **kw) -> None:
        x, z = self.at(u, v)
        _lettering(self.b, text, x, y, z, self.left if v > 0 else self.right, h, c, **kw)

    def panel(self, u: float, v: float, y: float, w: float, h: float, decal: str, c: str, depth: float = 0.16,
              **kw) -> None:
        """A flat painted panel on her side (``v`` is the skin it is on)."""
        x, z = self.at(u, v + math.copysign(depth / 2.0, v))
        turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[self.left if v > 0 else self.right]
        self.b.box([x, y, z], [w, h, depth], c, r=[0.0, turn, 0.0], decal=decal, collide=False, **kw)


def _cut(u0: float, u1: float, doors: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """``u0..u1`` with the doors taken out of it."""
    out, at = [], u0
    for a, c in sorted(doors):
        a, c = max(u0, a), min(u1, c)
        if c <= a:
            continue
        if a - at > 1e-3:
            out.append((at, a))
        at = max(at, c)
    if u1 - at > 1e-3:
        out.append((at, u1))
    return out


def _side(c: Craft, u0: float, u1: float, sign: int, vin: float, vout: float, strips: Sequence[Tuple[float, float, str]],
          band: Tuple[float, float, str], doors: Sequence[Tuple[float, float]] = (), pitch: float = 6.0,
          pane: float = 2.8, glass: bool = True, first: float = 0.0, blank: Sequence[Tuple[float, float]] = (),
          stained: Sequence[str] = ()) -> None:
    """One side of a cabin: the strips of skin over and under the windows,
    and the window band itself, a pier between every two panes.  ``doors``
    are open from the floor to the top of the skin."""
    lo, hi = sorted((sign * vin, sign * vout))
    for y0, y1, colour in strips:
        for a, e in _cut(u0, u1, doors):
            c.box(a, e, lo, hi, y0, y1, colour)
    y0, y1, colour = band
    holes = []
    u = u0 + (first or pitch / 2.0)
    while u + pane / 2.0 < u1 - 0.8:
        w = (u - pane / 2.0, u + pane / 2.0)
        if w[0] > u0 + 0.8 and not any(w[1] > a - 0.8 and w[0] < e + 0.8 for a, e in list(doors) + list(blank)):
            holes.append(w)
        u += pitch
    for a, e in _cut(u0, u1, list(doors) + holes):
        c.box(a, e, lo, hi, y0, y1, colour)
    if glass:
        mid = sign * (vin + vout) / 2.0
        for k, (a, e) in enumerate(holes):
            if stained:
                q = (y0 + y1) / 2.0
                c.box(a, e, mid - 0.15, mid + 0.15, y0, q, stained[k % len(stained)], material="neon", alpha=0.7)
                c.box(a, e, mid - 0.15, mid + 0.15, q, y1, stained[(k + 2) % len(stained)], material="neon", alpha=0.7)
            else:
                c.box(a, e, mid - 0.15, mid + 0.15, y0, y1, GLASS, material="glass", alpha=0.4)


def _wing(c: Craft, sign: int, root: float, le: float, y: float, n: int, dv: float, chord: Tuple[float, float],
          sweep: float, rise: float, thick: Tuple[float, float], colour: str = ALU, tip: str = "",
          lights: str = "") -> List[Tuple[float, float, float, float, float]]:
    """A wing in steps you can walk: ``n`` planks, each ``dv`` further out,
    ``sweep`` further aft and ``rise`` higher than the one inboard of it.
    Returns the planks ``(v0, v1, trailing edge, leading edge, top)``."""
    planks = []
    for i in range(n):
        f = i / float(max(1, n - 1))
        v0, v1 = root + i * dv, root + (i + 1) * dv
        front = le - sweep * i
        back = front - (chord[0] + (chord[1] - chord[0]) * f)
        top = y + rise * i
        t = thick[0] + (thick[1] - thick[0]) * f
        a, e = sorted((sign * v0, sign * v1))
        c.box(back + 2.0, front - 0.9, a, e, top - t, top, colour if i % 2 else _shade(colour, -0.05), studs=True, material="metal")
        c.box(front - 0.9, front, a, e, top - t * 0.82, top - 0.16, CHROME, material="metal")
        c.box(back, back + 2.0, a, e, top - t * 0.7, top - 0.12, ALU_DARK, material="metal")
        planks.append((v0, v1, back, front, top))
    if tip:
        v0, v1, back, front, top = planks[-1]
        a, e = sorted((sign * (v1 - 0.9), sign * v1))
        for k in range(3):
            c.box(back + 0.6 + k * 0.9, front - 2.2 - k * 1.8, a, e, top + k * 2.0, top + (k + 1) * 2.0, tip)
    if lights:
        v0, v1, back, front, top = planks[-1]
        a, e = sorted((sign * v1, sign * (v1 + 0.5)))
        c.box(front - 3.4, front - 1.4, a, e, top - 0.9, top - 0.2, lights, material="neon")
    return planks


def _shade(colour: str, k: float) -> str:
    """``colour`` a little darker (k < 0) or lighter (k > 0)."""
    n = int(colour[1:], 16)
    out = []
    for v in ((n >> 16) & 255, (n >> 8) & 255, n & 255):
        v = v * (1 + k) if k < 0 else v + (255 - v) * k
        out.append(max(0, min(255, int(round(v)))))
    return "#%02x%02x%02x" % tuple(out)


def _fin(c: Craft, te: float, y: float, h: float, chord: Tuple[float, float], sweep: float, tiers: int, colours: Sequence[str],
         logo: str = "", thick: Tuple[float, float] = (2.0, 1.2), v: float = 0.0, size: float = 0.0, solid: bool = True,
         stripe: str = "") -> None:
    """A tail fin in tiers, each set back of the one under it, its airline's
    badge on both cheeks.  ``te`` is where its trailing edge meets the hull."""
    dh = h / tiers
    faces = []
    for k in range(tiers):
        f = k / float(max(1, tiers - 1))
        back = te - sweep * k * 0.55
        front = back + chord[0] + (chord[1] - chord[0]) * f
        t = thick[0] + (thick[1] - thick[0]) * f
        c.box(back, front, v - t / 2.0, v + t / 2.0, y + dh * k, y + dh * (k + 1), colours[min(k, len(colours) - 1) if
              len(colours) >= tiers else int(k * len(colours) / tiers)], collide=solid)
        # the rudder: the trailing edge a shade darker
        faces.append((back, front, t))
    if stripe:
        k = tiers - 2
        back, front, t = faces[k]
        c.pair(back, front, t / 2.0, t / 2.0 + 0.08, y + dh * k + dh * 0.3, y + dh * k + dh * 0.7, stripe, collide=False)
    if logo:
        # the badge, over as many tiers as it covers
        s = size or min(dh * 2.6, chord[0] * 0.62)
        cy = y + h * 0.46
        lo, hi = cy - s / 2.0, cy + s / 2.0
        inside = [faces[k] for k in range(tiers) if y + dh * (k + 1) > lo and y + dh * k < hi]
        back, front = max(i[0] for i in inside), min(i[1] for i in inside)
        t = max(i[2] for i in inside)
        mid = (back + front) / 2.0
        s = min(s, front - back)
        t = max(faces[k][2] for k in range(tiers) if y + dh * (k + 1) > cy - s / 2.0 + 0.05 and y + dh * k < cy + s / 2.0 - 0.05)
        for sgn in (-1, 1):
            if v:
                x, z = c.at(mid, v + sgn * (t / 2.0 + 0.06))
                turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[c.left if sgn > 0 else c.right]
                c.b.box([x, cy, z], [s, s, 0.12], "#ffffff", r=[0.0, turn, 0.0], decal=logo, collide=False, alpha=-1.0)
            else:
                c.panel(mid, sgn * t / 2.0, cy, s, s, logo, "#ffffff", 0.12, alpha=-1.0)


def _far_jet(b: Area, x: float, z: float, nose: str, lv: Livery, near: bool = True) -> None:
    """A retired airliner out past the fence: two dozen boxes, or half that
    many when there is another row in front of it."""
    c = Craft(b, x, z, nose)
    kw = {"collide": False}
    L, hw, f = 46.0, 6.4, 5.0
    c.box(-L, L * 0.78, -hw, hw, f + 1.6, f + 9.4, lv.top, **kw)
    c.box(-L + 0.2, L * 0.78 - 0.2, -hw - 0.14, hw + 0.14, f + 4.6, f + 6.8, lv.band, **kw)
    c.box(-L * 0.96, L * 0.74, -hw * 0.7, hw * 0.7, f + 9.4, f + 10.8, lv.top, **kw)
    c.box(L * 0.78, L * 0.92, -hw * 0.76, hw * 0.76, f + 1.2, f + 7.4, lv.top, **kw)
    c.box(-L * 1.16, -L, -hw * 0.6, hw * 0.6, f + 5.0, f + 9.6, lv.top, **kw)
    for k in range(3 if near else 2):
        for sgn in (-1, 1):
            step = 11.0 if near else 16.0
            v0, v1 = hw + k * step, hw + (k + 1) * step
            le = L * 0.24 - k * step * 0.64
            a, e = sorted((sgn * v0, sgn * v1))
            c.box(le - (17.0 - k * 4.0), le, a, e, f + (1.0 + k * 0.7), f + (2.2 + k * 0.7), ALU, **kw)
    if near:
        c.box(-L * 0.9, L * 0.74, -hw * 0.78, hw * 0.78, f, f + 1.6, lv.belly, **kw)
        c.box(L * 0.92, L, -hw * 0.46, hw * 0.46, f + 1.8, f + 5.4, lv.top, **kw)
        for sgn in (-1, 1):
            a, e = sorted((sgn * hw * 0.6, sgn * (hw + 11.0)))
            c.box(-L * 1.14, -L * 0.92, a, e, f + 8.0, f + 9.0, ALU, **kw)
            c.box(L * 0.02, L * 0.24, sgn * (hw + 8.0) - 2.2, sgn * (hw + 8.0) + 2.2, f - 3.0, f + 1.02, WHITE, **kw)
        for u, v in ((-L * 0.1, 0.45), (-L * 0.1, -0.45), (L * 0.66, 0.0)):
            c.box(u - 1.4, u + 1.4, v * hw - 0.8, v * hw + 0.8, -0.4, f + 0.02, RUBBER, **kw)
    _fin(c, -L * 1.08, f + 10.4, 17.0, (15.0, 8.0), 3.6, 4 if near else 2, lv.fin if near or len(lv.fin) < 4 else [lv.fin[0], lv.fin[2]], "", (1.6, 1.0), solid=False)


# ================================================================== build
def build(b: Area) -> None:
    rng = random.Random(0xB0E1)
    b.extra.update({"weather": "dust", "accent": "#ff9a4a"})
    land = Land(b)
    land.dig(*ARROYO, WASH, RAMP, ESCALATOR, GLASS_WELL, SHAFT, rect(POOL[0] - 0.6, POOL[1] + 0.6, POOL[2] - 0.6, POOL[3] + 0.6))
    land.hollow(DOCK_CUT)
    _arroyo(b, rng)
    _town(b, land)
    _terrace(b, land)
    _croft(b)
    _silo(b, land)
    _croft_works(b, rng)
    _corridor(b)
    _silo_island(b, rng)
    _terminal(b, land)
    _tower(b, land)
    _wing_bridge(b, land)
    _engine_bridge(b, land)
    _hangar(b, land)
    _workshop(b, land)
    land.lay(rect(98.0, 280.0, -106.0, -90.0), LEVEL, TARMAC)
    land.lay(rect(84.0, 112.0, -62.0, 62.0), LEVEL, "#e2d9c4")
    land.lay(rect(-275.0, -57.0, -152.0, 90.0), LEVEL, APRON)
    land.lay(RUNWAY, LEVEL, TARMAC)
    _maze(b, land, rng)
    _yard(b, land, rng)
    _wash_wrecks(b)
    _mesa(b, land, rng)
    _mesa_top(b, rng)
    _trailers(b, land)
    _gearwood(b, land, rng)
    _washme(b, land)
    _roadside(b, land, rng)
    _windmills(b, land)
    _litter(b, rng)
    _bizjet(b, -236.0, 62.0, "x+", WHITE, "#1aa7b4")
    _bizjet(b, -254.0, -128.0, "z+", "#ffe07e", "#e2452f")
    fans = [_yeti(b, land), _harriet(b, land), _galactic(b, land), _flamingo(b, land), _overrun(b, land)]
    _dressing(b, land, rng)
    _desert(b, land)
    _beyond(b, land, rng)
    _fence(b, land)
    _moving(b, fans)
    _infected(b)
    for x, y, z, name, use in LANDMARKS:
        b.landmark(x, z, name, use)
        b.landmarks[-1]["p"][1] = y
    _shadows(b, land)
    b.camera(103.0, 9.0, 4.0, -60.0, 15.0, 0.0)          # the way out of the shed: the wing, the street, the sun
    b.camera(186.0, 43.6, 219.0, -120.0, 4.0, 120.0)     # from behind the best seats in the house
    b.camera(-62.0, 25.0, -52.0, -190.0, 9.0, -66.0)     # between the wings
    b.camera(34.0, 25.0, -34.0, -34.0, 14.0, 60.0)       # the crossing, over the rooftops
    b.camera(33.0, -12.6, -141.0, -30.0, -16.0, -100.0)  # the baggage hall
    b.camera(-88.0, 7.4, 40.0, -88.0, 15.0, 92.0)        # Yeti Cargo, open wide


# where people go, how high it is, and what for (app/game/bots/survival.py)
LANDMARKS = (
    (170.0, 0.4, -62.0, "the riggers' workshop", "shp"), (176.0, 0.4, 22.0, "the airship shed", "shp"), (68.0, 2.0, 0.0, "the wing bridge", "s"),
    (69.0, -10.0, 60.0, "the arroyo", "r"), (0.0, 3.1, 0.0, "the crossing", "h"), (-30.0, 4.2, 18.0, "the Mile High Diner", "shp"), (30.0, 4.2, 18.0, "Duty Free", "e"),
    (30.0, 4.2, -24.0, "Air Mail", "ep"), (-29.0, 3.4, -24.0, "the Black Box", "sep"), (26.0, 3.0, 52.0, "the Ditching Pool", "h"), (-32.0, 3.0, 50.0, "the propeller garden", "h"),
    (0.0, 5.6, 112.0, "St. Elmo's", "s"), (-38.0, 3.0, 114.0, "the churchyard", "r"), (31.0, 4.2, -62.0, "the Layover Motel", "shp"), (-31.0, 4.2, -62.0, "Mayday Medical", "s"),
    (0.0, 3.4, -112.0, "the terminal", "shep"), (49.0, 3.4, -126.0, "the control tower", "ecp"), (-80.0, -10.0, -141.0, "the baggage ramp", "e"), (12.0, 0.0, -216.0, "the silo", "er"),
    (-150.0, 12.4, -7.0, "Big Harriet", "sep"), (-170.0, 11.4, -112.0, "the trijet", "sp"), (-104.0, 0.4, -58.0, "the jet blast apron", "r"), (-190.0, 3.6, -246.0, "Flamingo Air 713", "e"),
    (70.0, 4.2, -182.0, "the Overrun", "s"), (-88.0, 5.6, 140.0, "Yeti Cargo", "se"), (-180.0, 0.0, 200.0, "the wreckers' yard", "rc"), (-202.0, 0.0, 142.0, "the shear", "e"),
    (-150.0, 14.0, 247.0, "the scrap hill", "cp"), (22.0, 0.0, 176.0, "the tailfin maze", "r"), (-8.0, 0.0, 228.0, "the Great Tail", "cp"), (128.0, 16.0, 220.0, "the mesa", "cp"),
    (180.0, 36.0, 214.0, "the best seats in the house", "hep"), (195.0, 0.3, 150.0, "Echo Canyon", "re"), (190.0, 0.8, 90.0, "First Class Trailer Park", "h"),
    (150.0, 0.0, -244.0, "the gear wood", "r"), (222.0, 0.0, -224.0, "the Thunderbird", "ec"), (236.0, 0.0, -132.0, "the tank farm", "r"), (150.0, 0.3, -133.0, "the long-term car park", "h"),
    (258.0, 0.4, -98.0, "the gate", "r"), (-130.0, 0.4, -182.0, "the runway", "r"),
)


def _infected(b: Area) -> None:
    """Where they come from: out of the rows, up from the wash and the silo,
    down off the mesa, out of every hold and hole there is."""
    for x, z in ((-262.0, -32.0), (-256.0, 58.0), (-268.0, -150.0), (-262.0, -182.0), (-188.0, -216.0), (-262.0, -268.0), (-132.0, -268.0), (-36.0, -212.0),
                 (112.0, -266.0), (182.0, -256.0), (268.0, -232.0), (268.0, -176.0), (262.0, -98.0), (264.0, -44.0), (262.0, 62.0), (268.0, 98.0), (152.0, 62.0),
                 (76.0, 240.0), (44.0, 270.0), (-30.0, 270.0), (-68.0, 262.0), (-108.0, 268.0), (-206.0, 268.0), (-268.0, 212.0), (-256.0, 102.0), (-206.0, 192.0), (-100.0, -172.0)):
        b.zombie_spawn(x, z)
    for x, y, z, tag in ((-19.0, PIT, -248.0, ""), (16.0, PIT - 2.0, -236.0, "water"), (-52.0, UNDER, -141.0, ""), (0.0, UNDER, -160.0, ""), (64.0, BED, -248.0, ""), (70.0, BED, -154.0, ""),
                         (69.0, BED, 86.0, ""), (195.0, 0.3, 158.0, ""), (212.0, 0.3, 234.0, ""), (274.0, 36.0, 268.0, ""), (130.0, 16.0, 250.0, ""), (-88.0, YET_F, 188.0, ""), (-38.0, TOWN, 126.0, "graves")):
        b.zombie_spawn(x, z, tag, y=y)


def _moving(b: Area, craft: Sequence[Craft]) -> None:
    """Everything here that moves (static/js/worlds/last_light/boneyard.js),
    but for what the places bring with them."""
    b.rig("boneyard_sun", 0.0, 0.0, 0.0, 0.0, tan=SUN_TAN)
    b.rig("boneyard_sky", 0.0, 0.0, 0.0)
    # engines: every fan there is turns a little in the wind; number two does more
    turn = {"x+": math.pi / 2.0, "x-": -math.pi / 2.0, "z+": 0.0, "z-": math.pi}
    pts, radii, yaws = [], [], []
    for c in craft:
        for p, r, kind in c.fans:
            if kind == "two":
                b.rig("boneyard_harriet", p[0], p[1], p[2], turn[c.nose], r=r, ground=LEVEL, nose_p=[JET[0] - 12.0, 9.6, 0.0],
                      lamps_path=[[-113.4, 12.6, -17.0], [-113.4, 12.6, 17.0]], tips_path=[[-170.0, 17.0, -72.8], [-170.0, 17.0, 72.8]])
            elif kind != "none":
                pts.append(p)
                radii.append(round(r, 2))
                yaws.append(round(turn[c.nose], 4))
    b.rig("boneyard_fans", 0.0, 6.0, 0.0, fans_path=pts, r=radii, yaws=yaws)
    # the runway: its lights, and the 7.13, which still lands
    b.rig("boneyard_runway", 0.0, LEVEL, -182.0, x0=-276.0, x1=276.0, half=23.4, xs=[48.0, 82.0])
    b.rig("boneyard_ghost", 0.0, LEVEL, -182.0)
    # the terminal's board, and the tower's scopes and beacon
    b.rig("boneyard_board", -4.0, 15.0, -118.04, 0.0)
    b.rig("boneyard_tower", 49.0, 56.0, -133.0, scopes_path=[[33.9, CAB + 3.36, -142.0], [33.9, CAB + 3.36, -133.0], [33.9, CAB + 3.36, -124.0]])
    flags = []
    for x in (-8.0, 2.0, 12.0):
        b.box([x, DECK + 7.4, -145.5], [0.5, 11.0, 0.5], WHITE, material="metal")
        b.box([x, DECK + 13.1, -145.5], [0.9, 0.5, 0.9], YELLOW, material="metal")
        flags.append([x + 0.2, DECK + 10.6, -145.5])
    b.rig("boneyard_flags", 0.0, DECK, -145.5, flags_path=flags, colours=[["#d8262e", "#f7f3ea"], ["#2b41b0", "#f2c83a"], ["#ff8fb8", "#19a8a0"]])
    # out in the open: tumbleweed, a dust devil, bats out of the silo, coyotes on the rim, buzzards
    lanes = ((-282.0, -60.0, 60.0, 0.4), (-282.0, 48.0, -156.4, 0.0), (-280.0, 48.0, -207.0, 0.0), (112.0, 282.0, 55.0, 0.0), (98.0, 282.0, -98.0, 0.4), (-62.0, 100.0, 152.4, 0.0))
    b.rig("boneyard_tumbleweeds", 0.0, 0.0, 0.0, lanes_path=[q for x0, x1, z, y in lanes for q in ([x0, y, z], [x1, y, z])])
    b.rig("boneyard_devil", -170.0, LEVEL, -60.0)
    b.rig("boneyard_bats", 0.0, PIT + 8.0, -246.0)
    b.rig("boneyard_coyotes", 0.0, 36.0, 0.0, dogs_path=[[168.6, 36.0, 200.0], [234.0, 36.0, 196.2]])
    b.rig("boneyard_buzzards", 150.0, 70.0, 180.0, area=rect(60.0, 240.0, 120.0, 260.0))
    socks = ((40.0, -213.0), (100.0, 118.0), (-250.0, -154.0))
    for x, z in socks:
        b.box([x, 8.0, z], [0.7, 16.0, 0.7], TOMATO)
        b.box([x, 4.0, z], [0.8, 2.6, 0.8], WHITE, collide=False)
        b.box([x, 12.0, z], [0.8, 2.6, 0.8], WHITE, collide=False)
    b.rig("boneyard_socks", 0.0, 0.0, 0.0, socks_path=[[x, 15.4, z] for x, z in socks])
    # the people the town was built for: test dummies, retired, all in their places
    b.rig("boneyard_marshal", -64.0, LEVEL, -60.0, -math.pi / 2.0)
    b.box([-64.0, LEVEL + 2.7, -60.0], [1.8, 5.4, 2.4], WHITE, alpha=0.0)
    pew = HOUSE - 1.2 + 2.6          # St. Elmo's floor
    b.rig("boneyard_dummies", 0.0, 0.0, 0.0, at_path=[[-34.8, HOUSE, 22.6], [15.4, TOWN + 1.2, 45.8], [38.2, CAB, -133.0], [-46.3, HALL, -141.8], [37.0, HOUSE, -56.0], [-7.0, pew, 128.9]],
          does=["stool", "lounge", "tower", "bench", "desk", "pew"], yaws=[0.0, 0.0, -math.pi / 2.0, math.pi, math.pi, 0.0])
    b.box([38.2, CAB + 2.7, -133.0], [1.8, 5.4, 2.4], WHITE, alpha=0.0)
    # and the passenger in 13F
    b.rig("boneyard_13f", FLA[0] - 54.7, FLA_F, FLA[1] + 7.0, math.pi / 2.0)
    b.rig("boneyard_masks", 0.0, 0.0, 0.0, cabins_path=[[TRI[0] - 86.0, TRI_F + 9.3, TRI[1]], [TRI[0] - 18.0, TRI_F + 9.3, TRI[1]],
                                                        [OVR[0] - 82.0, OVR_F + 9.3, OVR[1]], [OVR[0] - 18.0, OVR_F + 9.3, OVR[1]]])
    b.rig("boneyard_panels", 0.0, 0.0, 0.0, at_path=[[-150.0, 9.0, 178.14], [-88.0 - 13.14, 11.0, 160.0], [104.26, 26.0, 60.0], [-120.0, 21.0, 15.14]], yaws=[0.0, -math.pi / 2.0, -math.pi / 2.0, 0.0])


# =================================================================== places
NEAR = HALF + 16.0            # how far the built ground runs, out under the fence
TOWN = 3.0                    # the terrace Final Approach stands on
BED = -10.0                   # the arroyo's floor
UNDER = -20.0                 # the baggage hall's
CEIL = -6.6                   # its ceiling, under six units of desert
PIT = -36.0                   # the bottom of the silo

ARROYO = (rect(54.0, 84.0, -60.0, 118.0), rect(62.0, 94.0, -140.0, -60.0), rect(50.0, 80.0, -278.0, -140.0))
WASH = rect(94.0, 116.0, -83.0, -71.0)             # the way up its far bank, by the workshop
TERRACE = (rect(-54.0, 54.0, -60.0, 148.0), rect(-54.0, 62.0, -152.0, -60.0))
POOL = rect(16.0, 48.0, 57.0, 79.0)                 # the Ditching Pool
RUNWAY = rect(-280.0, 280.0, -204.0, -160.0)
CROFT = rect(-56.0, 36.0, -150.0, -92.0)           # the baggage hall, under the terminal
ESCALATOR = rect(-44.0, -14.0, -138.0, -123.0)     # the hole in the terminal's floor it is reached by
GLASS_WELL = rect(6.0, 28.0, -138.0, -122.0)       # the glass floor over the carousel
RAMP = rect(-100.0, -58.0, -148.0, -134.0)         # the tugs' way down from the apron
DOCK = rect(38.0, 62.0, -113.0, -99.0)             # and out into the arroyo
DOCK_CUT = rect(46.0, 62.0, -113.0, -99.0)
SILO = rect(-24.0, 24.0, -270.0, -222.0)           # the shaft, wall to wall
SHAFT = rect(-27.0, 27.0, -273.0, -219.0)          # and with its lining
CORRIDOR = rect(-8.0, 8.0, -219.0, -152.0)         # the long walk between them

BED_SAND = "#f0c48c"
CONCRETE_C = "#d8d2c8"
CONCRETE_D = "#a8a2a0"


def _desert(b: Area, land: Land) -> None:
    """The dry lake: pale sand to the horizon, red earth under it."""
    far = 900.0
    pieces = carve(rect(-NEAR, NEAR, -NEAR, NEAR), land.holes + land.hollows)
    plate(b, pieces, 0.0, 0.6, SAND, studs=True)
    plate(b, pieces, -0.6, 5.4, EARTH)
    for r in carve(rect(-far, far, -far, far), [rect(-NEAR, NEAR, -NEAR, NEAR)]):
        slab(b, r, 0.0, 1.2, SAND, collide=False)
    land.takes_shadow(rect(-NEAR, NEAR, -NEAR, NEAR), 0.0)


def _beyond(b: Area, land: Land, rng: random.Random) -> None:
    """The rest of the boneyard, past the fence: rows and rows of them, tail
    to the sunset, and the mesas they are parked under."""
    k = 0
    for col, x in enumerate((-352.0, -470.0, -590.0)):
        for row in range(-5, 6):
            z = row * 92.0 + (46.0 if col % 2 else 0.0)
            _far_jet(b, x + rng.uniform(-6, 6), z, "x+" if (row + col) % 3 else "z+", FLEET[k % len(FLEET)], col == 0)
            k += 3
    for col, z in enumerate((-352.0, -470.0)):
        for row in range(-2, 7):
            x = row * 96.0 + (48.0 if col % 2 else 0.0)
            _far_jet(b, x, z + rng.uniform(-6, 6), "z+", FLEET[k % len(FLEET)], col == 0)
            k += 3
    land.takes_shadow(rect(-420.0, -NEAR, -330.0, 330.0), 0.0)
    # buttes, east and north: red stone in bands, gone violet with distance
    for (x, z, w, d, h, tiers) in ((420.0, 60.0, 90.0, 150.0, 74.0, 4), (520.0, -150.0, 130.0, 110.0, 96.0, 5), (430.0, -300.0, 70.0, 90.0, 52.0, 3),
                                   (400.0, 330.0, 130.0, 150.0, 66.0, 4), (600.0, 210.0, 150.0, 170.0, 120.0, 5), (210.0, 430.0, 150.0, 90.0, 58.0, 4),
                                   (40.0, 520.0, 90.0, 80.0, 84.0, 5), (-120.0, 440.0, 60.0, 60.0, 40.0, 3), (-300.0, 520.0, 170.0, 90.0, 62.0, 4),
                                   (700.0, 0.0, 120.0, 240.0, 80.0, 4)):
        y = 0.0
        for i in range(tiers):
            f = 1.0 - 0.13 * i - (0.1 if i else 0.0)
            t = h / tiers * (1.35 if i == 0 else 0.9)
            for j, share in enumerate((0.6, 0.4)):
                q = f - j * 0.03
                b.box([x + (i % 2) * 5.0, y + t * share / 2.0, z - (i % 3) * 4.0], [w * q, t * share, d * q],
                      STRATA[(i * 2 + j) % len(STRATA)], collide=False)
                y += t * share


def _fence(b: Area, land: Land) -> None:
    """Three strands of old control cable on posts, and the air over them,
    which is as far as anybody goes."""
    h, t = HALF, NEAR - HALF - 0.4
    for s in (-1, 1):
        b.box([s * (h + t / 2.0), 109.0, 0.0], [t, 242.0, 2 * (h + t)], SAND, alpha=0.0)
        b.box([0.0, 109.0, s * (h + t / 2.0)], [2 * h, 242.0, t], SAND, alpha=0.0)
        for axis in (0, 1):
            gaps = []
            if axis == 0 and s > 0:
                gaps = [(-108.0, -88.0)]                 # the gate, on the road out
            if axis == 1 and s < 0:
                gaps = [(49.0, 81.0)]                    # where the arroyo goes under it
            for a, c in _cut(-h, h, gaps):
                n = max(1, int(round((c - a) / 18.0)))
                for k in range(n + 1):
                    u = a + (c - a) * k / n
                    p = [s * (h - 0.8), 3.2, u] if axis == 0 else [u, 3.2, s * (h - 0.8)]
                    b.box(p, [0.8, 6.4, 0.8], "#8a6a4a" if k % 5 else ALU)
                for y in (2.2, 4.0, 5.8):
                    p = [s * (h - 0.3), y, (a + c) / 2.0] if axis == 0 else [(a + c) / 2.0, y, s * (h - 0.3)]
                    b.box(p, [0.16, 0.16, c - a] if axis == 0 else [c - a, 0.16, 0.16], GUNMETAL)


# =============================================================== the arroyo
def _bank(b: Area, axis: str, at: float, out: int, lo: float, hi: float, rng: random.Random,
          gaps: Sequence[Tuple[float, float]] = ()) -> None:
    """One wall of the arroyo, in ledges of red strata: every few paces the
    stream has bitten in differently.  ``axis`` is the way it runs, ``out``
    the side the arroyo is on."""
    def piece(u0: float, u1: float, d: float, y0: float, y1: float, colour: str) -> None:
        a, c = sorted((at, at + out * d))
        if axis == "z":
            slab(b, rect(a, c, u0, u1), y1, y1 - y0, colour)
        else:
            slab(b, rect(u0, u1, a, c), y1, y1 - y0, colour)
    for u0, u1 in _cut(lo, hi, gaps):
        u = u0
        while u < u1 - 0.01:
            e = u + rng.uniform(9.0, 17.0)
            if u1 - e < 7.0:
                e = u1
            d3 = rng.uniform(0.5, 1.6)
            d2 = d3 + rng.uniform(0.7, 2.1)
            d1 = d2 + rng.uniform(0.7, 2.4)
            k = rng.randrange(len(STRATA))
            y1, y2, y3 = (rng.uniform(-7.6, -6.8), rng.uniform(-4.5, -3.7), rng.uniform(-1.9, -1.1))
            piece(u, e, d1, BED, y1, STRATA[k])
            piece(u, e, d2, y1, y2, STRATA[(k + 1) % len(STRATA)])
            piece(u, e, d3, y2, y3, STRATA[(k + 2) % len(STRATA)])
            u = e


def _arroyo(b: Area, rng: random.Random) -> None:
    """The wash that came through one night and took the runway with it: ten
    deep, its banks in ledges, open at both ends."""
    north, mid, south = ARROYO
    for r in ARROYO:
        slab(b, r, BED, 2.0, BED_SAND, studs=True)
    # what holds the desert up behind the ledges
    lining = [("z", 54.0, 1, -60.0, 118.0, ()), ("z", 84.0, -1, -60.0, 118.0, ()), ("z", 62.0, 1, -140.0, -60.0, ((-113.0, -99.0),)),
              ("z", 94.0, -1, -140.0, -60.0, ((-83.0, -71.0),)), ("z", 50.0, 1, -278.0, -140.0, ()), ("z", 80.0, -1, -278.0, -140.0, ()),
              ("x", -60.0, 1, 54.0, 61.0, ()), ("x", -60.0, -1, 85.0, 94.0, ()), ("x", -140.0, 1, 81.0, 94.0, ()), ("x", -140.0, -1, 50.0, 61.0, ())]
    for axis, at, out, lo, hi, gaps in lining:
        for a, c in _cut(lo, hi, gaps):
            p, q = sorted((at, at - out * 1.0))
            slab(b, rect(p, q, a, c) if axis == "z" else rect(a, c, p, q), -6.0, 4.4, EARTH)
    _bank(b, "z", 54.0, 1, -60.0, 98.0, rng, gaps=[(8.0, 38.0)])
    _bank(b, "z", 84.0, -1, -60.0, 98.0, rng, gaps=[(-36.0, -9.0)])
    _bank(b, "z", 62.0, 1, -140.0, -60.0, rng, gaps=[(-114.0, -98.0)])
    _bank(b, "z", 94.0, -1, -140.0, -60.0, rng, gaps=[(-84.0, -70.0)])
    _bank(b, "z", 50.0, 1, -258.0, -140.0, rng)
    _bank(b, "z", 80.0, -1, -258.0, -140.0, rng)
    # the rapids at either end, dry now, are the easy ways out of it
    for k in range(4):
        top = BED + 2.0 * (k + 1)
        slab(b, rect(54.0, 84.0, 98.0 + 5.0 * k, 103.0 + 5.0 * k), top, top - BED, STRATA[(k * 2 + 1) % 6] if k % 2 else SAND_LO, studs=True)
        slab(b, rect(50.0, 80.0, -263.0 - 5.0 * k, -258.0 - 5.0 * k), top, top - BED, STRATA[(k * 2) % 6] if k % 2 else SAND_LO, studs=True)
    # the washed-out bank by the workshop
    flight(b, "x", 94.0, 116.0, WASH[2], WASH[3], BED, 0.0, SAND_LO, fill=BED - 0.4, rise=1.6, studs=True)
    for z in (WASH[2] - 1.0, WASH[3]):
        slab(b, rect(95.0, 107.0, z, z + 1.0), -6.0, 4.4, EARTH)
    # Arroyo Steps, down from the town by the bridge, and the hangar's own
    slab(b, rect(54.0, 61.6, 9.4, 15.0), TOWN, TOWN - BED, "#c98a4a")
    flight(b, "z", 15.0, 38.0, 54.0, 61.6, TOWN, BED, "#c98a4a", fill=BED - 0.2, rise=1.5, lights="#ffcf7a")
    slab(b, rect(76.4, 84.0, -15.0, -9.4), LEVEL, LEVEL - BED, "#c98a4a")
    flight(b, "z", -15.0, -35.0, 76.4, 84.0, LEVEL, BED, "#c98a4a", fill=BED - 0.2, rise=1.5, lights="#ffcf7a")
    # gravel bars and what the water brought
    for (x0, x1, z0, z1, h) in ((66.0, 78.0, 44.0, 62.0, 0.6), (62.0, 72.0, 72.0, 90.0, 0.5), (64.0, 74.0, -52.0, -34.0, 0.6), (74.0, 86.0, -96.0, -80.0, 0.6),
                                (68.0, 80.0, -134.0, -120.0, 0.5), (58.0, 70.0, -168.0, -150.0, 0.6), (60.0, 72.0, -230.0, -208.0, 0.6)):
        slab(b, rect(x0, x1, z0, z1), BED + h, h, SAND_HI, studs=True)
        slab(b, rect(x0 + 2.0, x1 - 3.0, z0 + 3.0, z1 - 4.0), BED + h * 2.0, h, SAND, studs=True)
    for (x, z, s) in ((72.0, 30.0, 1.2), (66.0, -20.0, 1.0), (70.0, 84.0, 0.9), (86.0, -112.0, 1.3), (72.0, -72.0, 1.0), (58.5, -196.0, 1.2), (72.0, -242.0, 1.1), (69.0, -146.0, 0.8)):
        _rock(b, x, BED, z, s, rng)


def _wash_wrecks(b: Area) -> None:
    """What the water brought down: slices of somebody's airliner, stood in
    the bed to walk through, and a nose that got as far as the last bend."""
    _hoop(b, 69.0, 66.0, ZEPHYR, 7.0, BED, "z")
    _hoop(b, 68.0, 76.0, ZEPHYR, 5.0, BED, "z")
    _hoop(b, 78.0, -124.0, HARROW, 6.0, BED, "z")
    c = Craft(b, 65.0, -222.0, "z+")
    lv = MOTH
    for (a, e, w, y0, y1) in ((-12.0, 0.0, 9.0, 0.0, 9.6), (0.0, 4.0, 8.0, 0.0, 7.6), (4.0, 7.0, 6.0, 0.4, 5.4), (7.0, 9.0, 3.6, 1.0, 3.8)):
        c.box(a, e, -w, w, BED + y0, BED + y1, lv.top)
        if y1 > 5.0:
            c.pair(a, e, w, w + 0.1, BED + 2.2, BED + 4.0, lv.band, collide=False)
    c.box(4.0, 4.1, -5.6, 5.6, BED + 5.6, BED + 7.3, "#1c2433", collide=False)
    for k in range(3):
        slab(b, rect(56.6 + k * 1.4, 61.0, -234.0 + k * 1.2, -228.0), BED + 0.8 * (k + 1), 0.8, (SAND_LO, SAND, SAND_HI)[k], studs=True)


def _rock(b: Area, x: float, y: float, z: float, s: float, rng: random.Random, colour: str = "") -> None:
    """A boulder of banded stone: three blocks, none quite over the other."""
    k = rng.randrange(len(STRATA))
    c = colour or STRATA[k]
    b.box([x, y + 0.9 * s, z], [5.4 * s, 1.8 * s, 4.4 * s], c)
    b.box([x + 0.4 * s, y + 2.5 * s, z - 0.3 * s], [3.8 * s, 1.4 * s, 3.2 * s], colour or STRATA[(k + 1) % 6])
    b.box([x - 2.4 * s, y + 0.5 * s, z + 2.4 * s], [2.4 * s, 1.0 * s, 2.0 * s], colour or STRATA[(k + 2) % 6])


def _terrace(b: Area, land: Land) -> None:
    """The town's terrace: rammed sand behind a wall of old wing skins, with
    steps wherever a street runs off it."""
    for r in TERRACE:
        land.lay(r, TOWN, "#eccb94", studs=True)
    skin = (ALU, "#b9bec8", "#d3c9b8", "#a9b2c0")

    def wall_(axis: str, at: float, out: int, lo: float, hi: float, gaps: Sequence[Tuple[float, float]] = ()) -> None:
        k = 0
        for a, c in _cut(lo, hi, gaps):
            n = max(1, int(round((c - a) / 9.0)))
            for i in range(n):
                u0, u1 = a + (c - a) * i / n, a + (c - a) * (i + 1) / n
                t = 0.5 + 0.16 * (k % 3)
                p, q = sorted((at, at + out * t))
                r = rect(p, q, u0, u1) if axis == "z" else rect(u0, u1, p, q)
                slab(b, r, TOWN + 0.35 - 0.12 * (k % 2), TOWN + 0.35 - 0.12 * (k % 2), skin[k % 4], material="metal")
                k += 1
    wall_("z", -54.0, -1, -152.0, 148.0, [(-134.0, -118.0), (-10.0, 10.0), (50.0, 62.0)])
    wall_("x", 148.0, 1, -54.0, 54.0, [(-9.0, 9.0)])
    wall_("z", 54.0, 1, 118.0, 148.0)
    wall_("x", -152.0, -1, -54.0, 50.0, [(-14.0, 14.0)])
    # the steps: two apiece
    for r in (rect(-57.0, -54.0, -134.0, -118.0), rect(-57.0, -54.0, -10.0, 10.0), rect(-57.0, -54.0, 50.0, 62.0),
              rect(-9.0, 9.0, 148.0, 151.0), rect(-14.0, 14.0, -155.0, -152.0)):
        slab(b, r, 1.6, 1.6, ALU_DARK, studs=True, material="metal")
        land.stand(r)
    # the wall over the arroyo: a lip nobody walks off by mistake
    for (x, z0, z1) in ((54.0, 38.0, 118.0), (54.0, -60.0, -9.4), (62.0, -120.0, -106.0), (62.0, -90.0, -60.0)):
        slab(b, rect(x - 0.9, x, z0, z1), TOWN + 1.0, 1.0, YELLOW)
    slab(b, rect(54.0, 61.1, -60.9, -60.0), TOWN + 1.0, 1.0, YELLOW)


# ================================================================ underneath
def _ladder_lights(b: Area, area: Rect, y: float, colour: str, h: float = 0.4, t: float = 0.12) -> None:
    """A band of light round the inside of a room's walls."""
    x0, x1, z0, z1 = area
    for z, s in ((z0, 1), (z1, -1)):
        b.box([(x0 + x1) / 2.0, y, z + s * t / 2.0], [x1 - x0, h, t], colour, material="neon", collide=False)
    for x, s in ((x0, 1), (x1, -1)):
        b.box([x + s * t / 2.0, y, (z0 + z1) / 2.0], [t, h, z1 - z0], colour, material="neon", collide=False)


def _croft(b: Area) -> None:
    """The baggage hall under the terminal: as big as it, bright as a
    kitchen, and still running."""
    x0, x1, z0, z1 = CROFT
    slab(b, rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0), UNDER, 2.0, "#cfd4d8", studs=True)
    room_walls(b, rect(x0 - 2.0, x1 + 2.0, z0 - 2.0, z1 + 2.0), 2.0, UNDER, -6.0, "#e9e4d6",
               doors={"x-": [(-147.0, -135.0, -8.6)], "x+": [(DOCK[2] + 1.0, DOCK[3] - 1.0, -8.6)], "z-": [(-8.0, 8.0, -8.6)]})
    for r in carve(rect(x0, x1, z0, z1), [ESCALATOR, GLASS_WELL]):
        slab(b, r, -6.0, 0.6, "#c9c4ba")
    # the tugs' ramp down from the apron, between its walls
    rx0, rx1, rz0, rz1 = RAMP
    flight(b, "x", rx0, rx1, rz0 + 1.0, rz1 - 1.0, LEVEL, UNDER, "#b9b4aa", rise=1.5, fill=UNDER - 1.8, studs=True, lights="#ffd24e")
    for z in (rz0, rz1 - 1.0):
        slab(b, rect(rx0, rx1, z, z + 1.0), TOWN, TOWN - UNDER + 2.0, "#e0b03a")
    slab(b, rect(rx1 - 1.0, rx1, rz0 + 1.0, rz1 - 1.0), TOWN, TOWN + 8.6, "#e0b03a")
    _sign(b, rx1 - 1.0, -2.6, (rz0 + rz1) / 2.0, 10.0, 3.0, "BAGGAGE ONLY", "x-", "#26242c", "#ffd24e")
    for k in range(6):
        slab(b, rect(rx1 - 1.1, rx1 - 1.0, rz0 + 1.0 + k * 2.0, rz0 + 2.0 + k * 2.0), -7.2, 1.2, "#26242c", collide=False)
    # the dock: up to the arroyo's bed
    dx0, dx1, dz0, dz1 = DOCK
    slab(b, rect(dx0, 44.0, dz0, dz1), UNDER, 1.9, "#cfd4d8", studs=True)
    flight(b, "x", 44.0, dx1, dz0 + 1.0, dz1 - 1.0, UNDER, BED, "#b9b4aa", rise=1.5, fill=UNDER - 2.0, studs=True, lights="#ffd24e")
    for z in (dz0, dz1 - 1.0):
        slab(b, rect(dx0, DOCK_CUT[0], z, z + 1.0), -6.0, -6.0 - UNDER, "#e9e4d6")
        slab(b, rect(DOCK_CUT[0], dx1, z, z + 1.0), 0.0, -UNDER + 2.0, "#e9e4d6")
    slab(b, rect(dx0, DOCK_CUT[0], dz0 + 1.0, dz1 - 1.0), -6.0, 0.6, "#c9c4ba")
    slab(b, rect(DOCK_CUT[0], DOCK_CUT[0] + 0.6, dz0 + 1.0, dz1 - 1.0), -0.02, 5.96, "#c9c4ba")


def _stairs(b: Area, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
            thick: float = 2.2, rise: float = 1.55, lights: str = "", floor: bool = False) -> None:
    """A flight you can also walk under: treads no thicker than ``thick``.
    With ``floor`` the last of them is left out: there is one there."""
    n = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / n, (far - near) / n
    for i in range(n - (1 if floor else 0)):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = y0 + dy * (i + 1)
        slab(b, rect(a, c, lo, hi) if axis == "x" else rect(lo, hi, a, c), top, thick, colour, studs=True)
        if lights and i % 2:
            # a strip along the nosing: the edge of the higher of the two treads
            high = max(top, top - dy)
            e = near + run * i
            f = (1.0 if run > 0 else -1.0) * (1.0 if dy < 0 else -1.0)
            p, q = sorted((e - f * 0.3, e + f * 0.06))
            slab(b, rect(p, q, lo + 0.8, hi - 0.8) if axis == "x" else rect(lo + 0.8, hi - 0.8, p, q), high + 0.05, 0.32, lights,
                 material="neon", collide=False)


def _silo(b: Area, land: Land) -> None:
    """The missile silo the airpark was built round, back when it was
    somebody else's: a square shaft, stairs all the way round it, and at the
    bottom the island where every lost suitcase in the world ends up."""
    x0, x1, z0, z1 = SILO
    floor = PIT - 2.0
    band = ("#c9c2b8", "#b9b1a8")
    # the lining, in lifts of concrete, open where the long walk comes in
    lifts = [floor, -32.0, -26.0, UNDER, -14.0, -8.6, -4.0, 0.0]
    for k, (ya, yb) in enumerate(zip(lifts, lifts[1:])):
        room_walls(b, SHAFT, 3.0, ya, yb, band[k % 2], doors={"z+": [(-8.0, 8.0, yb)]} if UNDER <= ya < -8.6 else None)
    # the head of the shaft: a kerb in black and yellow, open at the stair
    room_walls(b, rect(SHAFT[0] - 1.0, SHAFT[1] + 1.0, SHAFT[2] - 1.0, SHAFT[3] + 1.0), 4.0, 0.0, 1.6, YELLOW,
               doors={"x+": [(z0, z0 + 8.0, 2.0)]})
    land.stand(rect(SHAFT[0] - 1.0, SHAFT[1] + 1.0, SHAFT[2] - 1.0, SHAFT[3] + 1.0))
    b.box([SHAFT[1] + 4.0, 3.2, z0 + 9.6], [0.5, 6.4, 0.5], GUNMETAL, material="metal")
    _sign(b, SHAFT[1] + 4.0, 5.2, z0 + 9.3, 5.6, 2.6, "NO SWIMMING NO DIVING NO MISSILES", "z-", "#e2452f", WHITE, solid=True, depth=0.3)
    # ---- the way round and down
    tread = "#8f99a8"
    slab(b, rect(x0, x1, z1 - 8.0, z1), UNDER, 1.8, "#cfd4d8", studs=True)
    _stairs(b, "z", z1 - 8.0, z0 + 8.0, x0, x0 + 8.0, UNDER, -10.0, tread, lights="#58d8ff")
    slab(b, rect(x0, x0 + 8.0, z0, z0 + 8.0), -10.0, 2.2, tread, studs=True)
    _stairs(b, "x", x0 + 8.0, x1 - 8.0, z0, z0 + 8.0, -10.0, 0.0, tread, lights="#58d8ff")
    slab(b, rect(x1 - 8.0, x1, z0, z0 + 8.0), 0.0, 2.2, tread, studs=True)
    slab(b, rect(x1, x1 + 4.0, z0, z0 + 8.0), 0.06, 0.06, tread, studs=True)
    _stairs(b, "z", z1 - 8.0, z0 + 8.0, x1 - 8.0, x1, UNDER, -28.0, tread, lights="#ff9a4a")
    slab(b, rect(x1 - 8.0, x1, z0, z0 + 8.0), -28.0, 2.2, tread, studs=True)
    _stairs(b, "x", x1 - 8.0, x0 + 8.0, z0 + 0.02, z0 + 8.0, -28.0, PIT, tread, lights="#ff9a4a", floor=True)
    # the bottom: a walk along the west side, the rest of it under water
    slab(b, rect(x0 + 0.04, x1 - 0.04, z0 + 0.04, z1 - 0.04), floor, 2.0, "#5f8f98", studs=True)
    slab(b, rect(x0, x0 + 12.6, z0 + 0.02, z1), PIT, 2.0, "#c9c2b8", studs=True)


# ================================================================== fittings
def _seats(c: Craft, u: float, v0: float, v1: float, f: float, colour: str, trim: str = "#efe6da", facing: int = 1) -> None:
    """A bench of seats across the cabin, facing the nose: the cushions, the
    backs, a paper cloth on every headrest."""
    s = facing
    a, e = sorted((u - s * 1.0, u + s * 1.7))
    c.box(a, e, v0, v1, f, f + 1.7, colour)
    a, e = sorted((u - s * 2.0, u - s * 1.0))
    c.box(a, e, v0, v1, f, f + 4.6, _shade(colour, -0.16))
    n = max(1, int(round((v1 - v0) / 2.6)))
    w = (v1 - v0) / n
    a, e = sorted((u - s * 1.0, u - s * 0.86))
    for k in range(n):
        c.box(a, e, v0 + w * k + 0.5, v0 + w * (k + 1) - 0.5, f + 3.1, f + 4.4, trim, collide=False)


def _doorway(c: Craft, u0: float, u1: float, v: float, y0: float, y1: float, colour: str, leaf: float = 0.0,
             skin: str = WHITE) -> None:
    """The painted frame round a door in her side, and the door itself swung
    away along the hull (``leaf`` units toward the nose, or the tail)."""
    s = math.copysign(1.0, v)
    for a, e, ya, yb in ((u0 - 0.7, u0, y0, y1 + 0.7), (u1, u1 + 0.7, y0, y1 + 0.7), (u0, u1, y1, y1 + 0.7)):
        lo, hi = sorted((v, v + s * 0.14))
        c.box(a, e, lo, hi, ya, yb, colour, collide=False)
    if leaf:
        lo, hi = sorted((v, v + s * 0.6))
        c.box(u0 + leaf, u1 + leaf, lo, hi, y0 + 0.2, y1 - 0.2, skin)
        lo, hi = sorted((v + s * 0.6, v + s * 0.72))
        c.box(u0 + leaf + 2.0, u1 + leaf - 2.0, lo, hi, y0 + 4.4, y0 + 7.0, "#2a3444", collide=False)


def _airstair(c: Craft, u0: float, u1: float, v: float, top: float, out: int, run: float, colour: str = YELLOW,
              ground: float = LEVEL, deck: float = 7.0) -> None:
    """A set of airstairs on its truck: a landing at the door, the flight
    running straight out from the hull, panelled sides."""
    lo, hi = sorted((v, v + out * deck))
    c.box(u0, u1, lo, hi, top - 0.8, top, ALU, studs=True, material="metal")
    n = max(1, int(math.ceil((top - ground) / 1.6)))
    c.across(v + out * (deck + run), v + out * deck, u0, u1, ground, top, ALU, rise=1.6, fill=ground)
    for a, e in ((u0 - 0.6, u0), (u1, u1 + 0.6)):
        c.box(a, e, lo, hi, top - 0.8, top + 3.0, colour)
        step = run / n
        for k in range(0, n, 2):
            va, vb = v + out * (deck + step * k), v + out * (deck + step * min(n, k + 2))
            y = top - (top - ground) / n * (k + 1)
            q0, q1 = sorted((va, vb))
            c.box(a, e, q0, q1, max(ground, y - 3.4), y + 3.0, colour)
    # the legs under the landing
    vv = v + out * (deck - 1.0)
    q0, q1 = sorted((vv, vv - out * 1.0))
    for a in (u0 + 0.2, u1 - 1.2):
        c.box(a, a + 1.0, q0, q1, ground, top - 0.8, GUNMETAL, material="metal")


def _bogie(c: Craft, u: float, v: float, top: float, d: float = 5.0, pairs: int = 2, ground: float = LEVEL,
           wide: float = 4.4, strut: float = 2.0) -> None:
    """A landing gear leg: the strut, its scissor link, wheels in pairs."""
    c.box(u - strut / 2.0, u + strut / 2.0, v - strut / 2.0, v + strut / 2.0, ground + d * 0.5, top, CHROME, material="metal")
    c.box(u - pairs * d * 0.5, u + pairs * d * 0.5, v - 0.7, v + 0.7, ground + d * 0.36, ground + d * 0.64, GUNMETAL, material="metal")
    turn = [math.pi / 2.0, 0.0, 0.0] if c.fu else [0.0, 0.0, math.pi / 2.0]
    for k in range(pairs):
        uu = u + (k - (pairs - 1) / 2.0) * (d + 0.4)
        for sgn in (-1, 1):
            vv = v + sgn * wide / 2.0
            x, z = c.at(uu, vv)
            y = ground + d / 2.0
            c.b.cyl([x, y, z], [d, 1.7, d], RUBBER, r=turn, collide=False)
            c.b.cyl([x, y, z], [d * 0.5, 1.9, d * 0.5], ALU, r=turn, collide=False, material="metal")
            c.box(uu - d * 0.36, uu + d * 0.36, vv - 0.8, vv + 0.8, ground, ground + d * 0.86, RUBBER)


def _pod(c: Craft, front: float, v: float, y: float, r: float, length: float, colour: str, lip: str = CHROME,
         pylon: float = 0.0, fan: str = "wind") -> None:
    """An engine: a nacelle eight-sided in boxes, a polished lip, and the fan
    (which turns: a rig) dark behind it; ``pylon`` is the wing it hangs from."""
    a, e = front - length, front
    k = 0.46
    c.box(a + 3.0, e, v - r * 0.78, v + r * 0.78, y - r * 0.78, y + r * 0.78, colour)
    for (v0, v1, y0, y1) in ((r * 0.78, r, -r * k, r * k), (-r, -r * 0.78, -r * k, r * k), (-r * k, r * k, r * 0.78, r),
                             (-r * k, r * k, -r, -r * 0.78)):
        c.box(a + 4.4, e - 0.5, v + v0, v + v1, y + y0, y + y1, _shade(colour, -0.06))
    c.box(a, a + 3.0, v - r * 0.52, v + r * 0.52, y - r * 0.52, y + r * 0.52, GUNMETAL, material="metal")
    c.box(a - 1.6, a, v - r * 0.26, v + r * 0.26, y - r * 0.26, y + r * 0.26, "#6a6470", material="metal")
    x, z = c.at(e + 0.1, v)
    turn = [0.0, 0.0, math.pi / 2.0] if c.fu else [math.pi / 2.0, 0.0, 0.0]
    c.b.cyl([x, y, z], [r * 1.92, 0.8, r * 1.92], lip, r=turn, collide=False, material="metal")
    x, z = c.at(e + 0.36, v)
    c.b.cyl([x, y, z], [r * 1.62, 0.4, r * 1.62], "#17131e", r=turn, collide=False)
    if pylon:
        c.box(a + 5.0, e - 3.0, v - 0.6, v + 0.6, y + r, pylon, colour)
    c.fans.append((list(c.at(e + 0.62, v)[:1]) + [y] + list(c.at(e + 0.62, v)[1:]), r * 0.78, fan))


def _stabs(c: Craft, te: float, root: float, y: float, n: int, dv: float, chord: Tuple[float, float], sweep: float,
           colour: str = ALU, t: float = 1.2) -> None:
    for sgn in (-1, 1):
        for i in range(n):
            f = i / float(max(1, n - 1))
            back = te - sweep * i
            front = back + chord[0] + (chord[1] - chord[0]) * f
            a, e = sorted((sgn * (root + dv * i), sgn * (root + dv * (i + 1))))
            c.box(back, front, a, e, y + 0.3 * i, y + 0.3 * i + t, colour if i % 2 else _shade(colour, -0.05), material="metal")


# ================================================================ Big Harriet
JET = (-66.0, 0.0)            # the root of her nose; she looks up Window Street
MAIN = 12.4                   # her main deck
UPPER = 26.0                  # her upper deck, and the roof behind it
WING_Y = 12.2
STAIRHOLE = (-68.0, -46.0, 3.4, 10.0)       # up through the ceiling, by the forward galley
FRONT_DOOR = (-30.6, -22.6)
WING_DOOR = (-80.6, -72.6)
REAR_DOOR = (-152.4, -144.4)


def _harriet(b: Area, land: Land) -> Craft:
    """Big Harriet: Air Harrow's last jumbo, and the last thing in the
    boneyard that still turns over.  Main deck nose to tail, the lounge up
    top, the flight deck in front of it, both wings, and the roof."""
    lv = HARROW
    c = Craft(b, JET[0], JET[1], "x+")
    tail, nose = -160.0, -10.0
    doors = [FRONT_DOOR, WING_DOOR, REAR_DOOR]
    # ---- the belly, the floor
    c.box(tail, nose, -8.0, 8.0, 8.6, 9.8, ALU, material="metal")
    c.box(tail, nose, -13.2, 13.2, 9.8, 12.0, ALU, material="metal")
    c.box(tail, nose, -14.0, 14.0, 12.0, MAIN, "#6f6070")
    for sgn in (-1, 1):
        a, e = sorted((sgn * 14.0, sgn * 15.0))
        for d in doors:
            c.box(d[0], d[1], a, e, 12.0, MAIN, YELLOW)
        _side(c, tail, nose, sgn, 14.0, 15.0, [(12.0, 15.8, lv.low), (19.4, 22.8, lv.top)], (15.8, 19.4, lv.band),
              doors=doors, pitch=7.0, pane=3.0)
        a, e = sorted((sgn * 11.4, sgn * 14.2))
        c.box(tail, nose, a, e, 22.8, 24.6, lv.top)
        # the gold pinstripes either side of the red
        a, e = sorted((sgn * 15.0, sgn * 15.12))
        for u0, u1 in _cut(tail, nose, [(d[0] - 0.8, d[1] + 0.8) for d in doors]):
            c.box(u0, u1, a, e, 14.7, 15.3, lv.trim, collide=False)
            c.box(u0, u1, a, e, 19.55, 19.85, lv.trim, collide=False)
        for d, leaf in ((FRONT_DOOR, 8.4), (REAR_DOOR, 8.4), (WING_DOOR, 0.0)):
            _doorway(c, d[0], d[1], sgn * 15.0, MAIN, 22.0, "#f2b52e", leaf, lv.top)
    # ---- the ceiling of the main deck, which is the roof aft and the floor of the lounge
    hu0, hu1, hv0, hv1 = STAIRHOLE
    for r in carve((tail, nose, -12.2, 12.2), [STAIRHOLE]):
        c.box(r[0], r[1], r[2], r[3], 24.6, UPPER, lv.top, studs=True)
    # ---- the nose, in steps; her smile runs round it
    for (a, e, hw, y0, y1) in ((nose, -5.0, 13.8, 9.2, 25.4), (-5.0, -0.6, 12.0, 9.7, 23.4), (-0.6, 3.0, 9.6, 10.6, 20.8),
                               (3.0, 5.8, 6.6, 12.0, 18.4), (5.8, 7.6, 3.6, 13.4, 16.8)):
        c.box(a, e, -hw, hw, y0, y1, lv.top)
        c.pair(a, e, hw, hw + 0.12, 15.8, 16.8, lv.band, collide=False)
        c.pair(a, e, hw, hw + 0.12, 14.7, 15.3, lv.trim, collide=False)
        c.box(e, e + 0.12, -hw, hw, 15.8, 16.8, lv.band, collide=False)
    for sgn in (-1, 1):
        c.text("AIR HARROW", -52.0, sgn * 15.0, 21.36, 2.6, lv.ink, depth=0.16)
        c.text("BIG HARRIET", -45.0, sgn * 11.6, 27.6, 2.2, lv.ink, depth=0.16)
    # ---- the upper deck: the lounge, and the flight deck with its windscreen
    for sgn in (-1, 1):
        _side(c, -76.0, -14.0, sgn, 10.6, 11.6, [(UPPER, 29.2, lv.top), (32.8, 34.8, lv.top)], (29.2, 32.8, lv.top),
              pitch=7.0, pane=3.4)
        a, e = sorted((sgn * 8.2, sgn * 10.9))
        c.box(-76.0, -14.0, a, e, 34.8, 36.6, lv.top)
    c.box(-76.0, -14.0, -9.2, 9.2, 36.6, 38.0, lv.top, studs=True)
    c.box(-73.0, -17.0, -4.6, 4.6, 38.0, 38.6, lv.top)
    c.box(-14.0, -8.6, -10.8, 10.8, 25.4, 29.2, lv.top)
    c.box(-8.6, -4.0, -8.4, 8.4, 23.4, 27.0, lv.top)
    c.box(-4.0, -1.0, -5.6, 5.6, 23.4, 25.2, lv.top)
    # the windscreen: four panes between dark posts, a brow over them
    for k in range(5):
        v = -10.0 + k * 5.0
        c.box(-14.0, -13.0, v - 0.6, v + 0.6, 29.2, 34.6, "#3a3444")
    c.box(-14.0, -13.0, -10.6, 10.6, 34.6, 36.6, lv.top)
    c.box(-13.0, -11.8, -10.9, 10.9, 34.4, 36.0, lv.top)
    for k in range(4):
        c.box(-13.7, -13.4, -9.4 + k * 5.0, -5.6 + k * 5.0, 29.2, 34.6, "#ffd9a0", material="glass", alpha=0.34)
    # ---- the tail cone, the fin, the stabilisers
    for (a, e, hw, y0, y1) in ((-168.0, tail, 13.8, 10.4, 26.0), (-176.0, -168.0, 11.6, 13.0, 25.6),
                               (-184.0, -176.0, 8.8, 16.2, 25.0), (-191.0, -184.0, 5.8, 19.0, 24.0), (-195.0, -191.0, 2.6, 20.4, 23.0)):
        c.box(a, e, -hw, hw, y0, y1, lv.top if y0 > 12.0 else lv.top)
        c.pair(a, e, hw, hw + 0.12, 19.8 if y0 < 16 else 21.6, 20.6 if y0 < 16 else 22.4, lv.band, collide=False)
    _fin(c, -193.0, 26.0, 48.0, (40.0, 17.0), 9.0, 8, ["#c81f28", "#d8262e", "#d8262e", "#d8262e", "#d8262e", "#d8262e", "#f2b52e", "#d8262e"],
         "by_harrow", (3.0, 1.6), size=20.0)
    _stabs(c, -188.0, 5.0, 22.2, 5, 5.4, (20.0, 9.0), 4.4)
    # ---- the wings, her four engines, the gear
    for sgn, light in ((-1, "#ff3a2a"), (1, "#3aff7a")):
        planks = _wing(c, sgn, 13.2, -48.0, WING_Y, 9, 6.6, (44.0, 15.0), 6.6, 0.5, (3.0, 1.2), tip="#d8262e", lights=light)
        for k, (v, front) in enumerate(((27.0, -44.0), (49.0, -64.0))):
            _pod(c, front, sgn * v, 6.6, 5.0, 21.0, WHITE, pylon=10.6 + k * 1.4,
                 fan="two" if (sgn < 0 and k == 0) else "wind")
        for i in (2, 5):
            v0, v1, back, front, top = planks[i]
            x, z = c.at(back + 6.0, sgn * (v0 + v1) / 2.0)
            b.box([x, top + 0.02, z], [5.2, 0.05, 1.3], "#f6f2ea", collide=False)
        _bogie(c, -92.0, sgn * 17.0, 9.4)
        _bogie(c, -80.0, sgn * 6.0, 8.6)
    _bogie(c, -16.0, 0.0, 9.2, d=4.4, pairs=1, wide=3.6)
    # ---- a paper plane, folded out of a boarding card, on the tip of her nose
    x, z = c.at(6.8, 0.0)
    b.box([x, 16.8 + 0.12, z], [1.3, 0.1, 0.9], "#ffffff", collide=False)
    b.box([x + 0.1, 16.8 + 0.3, z], [1.1, 0.36, 0.08], "#e6eef6", collide=False)
    _harriet_cabins(b, c, lv)
    # ---- the ways up: airstairs forward on both sides, the paint crew's scaffold aft
    for out in (-1, 1):
        _airstair(c, FRONT_DOOR[0], FRONT_DOOR[1], out * 15.0, MAIN, out, 22.0, YELLOW if out < 0 else "#3f8fd8")
    _scaffold_aft(b, c)
    return c


def _harriet_cabins(b: Area, c: Craft, lv: Livery) -> None:
    f = MAIN
    # ---- bulkheads: the nose cupboard forward, the aft pressure bulkhead
    c.box(-11.0, -10.0, -14.0, 14.0, f, 24.5, "#e8dccb")
    c.box(-160.0, -159.0, -14.0, 14.0, f, 24.5, "#e8dccb")
    # ---- first class, forward: armchairs you could live in
    for (u, v) in ((-17.0, -10.6), (-17.0, 10.6), (-37.0, -10.8), (-37.0, 0.0)):
        _seats(c, u, v - 2.4, v + 2.4, f, "#d9862f", "#fff3dc")
    c.box(-14.6, -11.0, -3.2, 3.2, f, f + 3.4, "#7a4a2a")
    c.box(-11.12, -11.0, -5.0, 5.0, f + 5.0, f + 9.6, "#2b6f9a", collide=False)
    # ---- the stair to the lounge, wound against the port side
    u0, u1, v0, v1 = STAIRHOLE
    c.flight(-44.0, -68.0, v0, v1, f, UPPER, "#c8552a", rise=1.55, fill=f, lights="#ffcf7a")
    c.box(-68.0, -44.0, v0 - 0.5, v0, UPPER, UPPER + 2.8, "#b98a3c")
    c.box(u1, u1 + 0.6, v0, v1 + 0.6, UPPER, UPPER + 2.8, "#b98a3c")
    # ---- economy: three abreast, two aisles you can fight down
    for k in range(8):
        u = -91.0 - k * 7.0
        for q, (a, e) in enumerate(((-13.8, -10.6), (-3.2, 3.2), (10.6, 13.8))):
            if (k * 3 + q) % 7 == 5:
                continue
            _seats(c, u, a, e, f, lv.seat if (k + q) % 2 else "#a82a34")
    for sgn in (-1, 1):
        a, e = sorted((sgn * 11.0, sgn * 14.0))
        for r0, r1 in ((-144.0, -84.0),):
            c.box(r0, r1, a, e, f + 7.6, f + 9.4, "#f0e8dc")
            a2, e2 = sorted((sgn * 10.88, sgn * 11.0))
            c.box(r0, r1, a2, e2, f + 7.8, f + 8.1, "#ffcf7a", material="neon", collide=False)
        # the aisle carpets, the little lights that lead you out
        a, e = sorted((sgn * 3.8, sgn * 9.8))
        c.box(-146.0, -85.0, a, e, f, f + 0.06, "#8e3a48", collide=False)
    # ---- the galleys: aft, and by the wing
    c.box(-158.6, -155.6, -13.8, -7.0, f, f + 8.4, ALU, material="metal")
    c.box(-158.6, -155.6, 7.0, 13.8, f, f + 8.4, ALU, material="metal")
    for v in (-12.0, -9.0, 9.0, 12.0):
        c.box(-155.6, -155.5, v - 1.1, v + 1.1, f + 0.6, f + 3.8, "#d8262e" if v < 0 else "#3f8fd8", collide=False)
    c.box(-157.0, -154.6, -2.0, 2.0, f, f + 4.0, "#5b6470", material="metal")
    c.box(-70.0, -47.0, -13.8, -11.2, f, f + 8.4, "#e8dccb")
    for k in range(4):
        c.box(-68.4 + k * 5.6, -64.6 + k * 5.6, -11.2, -11.08, f + 0.6, f + 7.4, ["#d9862f", "#7a4a2a"][k % 2], collide=False)
    for (u, v, length) in ((-26.0, 0.0, 18.0), (-114.0, -6.8, 50.0), (-114.0, 6.8, 50.0), (-76.0, 0.0, 10.0), (-152.0, 0.0, 8.0), (-57.0, -5.0, 18.0)):
        x, z = c.at(u, v)
        strip_light(b, x, z, 24.6, length, "x", WARM)
    # green running men over every door
    for d in (FRONT_DOOR, WING_DOOR, REAR_DOOR):
        for sgn in (-1, 1):
            a, e = sorted((sgn * 13.7, sgn * 14.0))
            c.box((d[0] + d[1]) / 2.0 - 1.6, (d[0] + d[1]) / 2.0 + 1.6, a, e, 22.9, 24.1, "#2fd86a", material="neon", collide=False)
    # ---- the lounge upstairs: orange shag, the bar, the mirror ball (a rig)
    y = UPPER
    for r in carve((-75.0, -32.0, -10.6, 10.6), [(-68.0, -45.4, 2.9, 10.6)]):
        c.box(r[0], r[1], r[2], r[3], y, y + 0.12, "#e0702a", collide=False)
    c.box(-66.0, -46.0, -7.7, -6.0, y, y + 3.4, "#7a4326")
    c.box(-66.4, -45.6, -7.9, -5.6, y + 3.4, y + 3.8, "#f2b52e")
    c.box(-64.0, -48.0, -10.6, -9.4, y, y + 6.6, "#5e3019")
    for k in range(10):
        c.box(-63.0 + k * 1.5, -62.4 + k * 1.5, -9.4, -8.9, y + 4.2, y + 5.6 + (k % 3) * 0.3,
              ["#3ac8a8", "#f2487f", "#ffc21f", "#58b6dd"][k % 4], material="neon", collide=False)
    for u in (-63.0, -58.0, -53.0, -48.0):
        x, z = c.at(u, -4.3)
        b.cyl([x, y + 1.3, z], [1.7, 2.6, 1.7], "#d8262e")
    for (u, v) in ((-40.0, -8.0), (-35.4, -8.0), (-40.0, 8.0)):
        x, z = c.at(u, v)
        b.cyl([x, y + 1.2, z], [3.4, 2.4, 3.4], "#ffe6b8")
    c.box(-37.6, -32.6, 7.4, 10.4, y, y + 2.0, "#c8552a")
    # the bulkheads: aft with a door out onto the roof, forward with one to the flight deck
    for (u, d0, d1) in ((-76.0, -7.0, -0.6), (-32.0, -3.2, 3.2)):
        for v0, v1 in ((-10.6, d0), (d1, 10.6)):
            c.box(u, u + 1.0, v0, v1, y, 34.8, "#b9652f")
        c.box(u, u + 1.0, d0, d1, y + 8.4, 34.8, "#b9652f")
        c.box(u, u + 1.0, -8.2, 8.2, 34.8, 36.6, "#b9652f")
    for k in range(3):
        c.box(-32.12, -32.0, 4.2 + k * 2.0, 5.4 + k * 2.0, y + 0.6, y + 7.8, ["#ffc21f", "#f2701f", "#7a3a20"][k], collide=False)
        c.box(-32.12, -32.0, -9.4 + k * 2.0, -8.2 + k * 2.0, y + 0.6, y + 7.8, ["#7a3a20", "#f2701f", "#ffc21f"][k], collide=False)
    for u in (-64.0, -48.0, -36.0):
        x, z = c.at(u, -1.0)
        strip_light(b, x, z, 36.6, 8.0, "x", "#ffb45a")
    # ---- the flight deck: the panel, two seats, the starter for number two
    c.box(-17.0, -14.0, -10.0, 10.0, y, y + 3.2, "#3d3a48")
    c.box(-17.12, -17.0, -9.0, 9.0, y + 1.4, y + 3.0, "#1c1a26", collide=False)
    for k in range(12):
        c.box(-17.24, -17.12, -8.4 + k * 1.45, -7.5 + k * 1.45, y + 1.8, y + 2.6,
              ["#3aff7a", "#ffc21f", "#ff5a3a", "#58d8ff"][k % 4], material="neon", collide=False)
    for v in (-6.4, 6.4):
        _seats(c, -21.6, v - 1.7, v + 1.7, y, "#4b5a6a")
    c.box(-20.4, -17.0, -1.4, 1.4, y, y + 2.6, "#3d3a48")
    c.box(-19.8, -18.8, -0.9, 0.9, y + 2.6, y + 3.0, "#ff3a2a", material="neon", collide=False)
    supply_ammo(b, *_xyz(c, -27.6, -8.2, y), facing="z+")
    lx, lz = c.at(-24.0, 0.0)
    b.set_lure(lx, y, lz, "number two's starter", "Start number two", "ll_boneyard_engine", (-104.0, LEVEL, -58.0))
    # ---- supplies aboard
    supply_med(b, *_xyz(c, -60.0, -9.8, f), facing="z+")


def _xyz(c: Craft, u: float, v: float, y: float) -> Tuple[float, float, float]:
    x, z = c.at(u, v)
    return x, y, z


def _scaffold_aft(b: Area, c: Craft) -> None:
    """The paint crew's scaffold on her port quarter: up to the rear door,
    and on up to the roof."""
    y1, y2 = MAIN, UPPER
    # the first flight, ground to the rear door's landing
    c.flight(-119.0, -142.0, 22.0, 28.4, LEVEL, y1, "#d9a441", rise=1.55, fill=LEVEL)
    c.box(-152.6, -142.0, 15.0, 28.4, y1 - 0.8, y1, WOOD_LIGHT, studs=True)
    c.flight(-142.0, -118.0, 15.4, 21.8, y1, y2, "#d9a441", rise=1.55, fill=y1 - 0.8)
    c.box(-118.0, -110.0, 12.2, 21.8, y2 - 0.8, y2, WOOD_LIGHT, studs=True)
    for (u, v, top) in ((-152.0, 27.8, y1 + 3.2), (-142.6, 27.8, y1 + 3.2), (-152.0, 15.8, y1 - 0.8), (-110.6, 21.2, y2 + 3.4),
                        (-117.4, 21.2, y2 - 0.8), (-130.0, 21.2, y1 - 0.8 + 5.0), (-110.6, 15.8, y2 - 0.8)):
        c.box(u - 0.4, u + 0.4, v - 0.4, v + 0.4, LEVEL, top, ORANGE, material="metal")
    c.box(-152.6, -152.0, 15.0, 27.4, y1, y1 + 3.0, ORANGE)
    c.box(-151.6, -143.0, 27.8, 28.4, y1, y1 + 3.0, ORANGE)
    c.box(-110.6, -110.0, 12.2, 20.8, y2, y2 + 3.0, ORANGE)
    c.box(-117.0, -111.0, 21.2, 21.8, y2, y2 + 3.0, ORANGE)
    # pots of the red they were using
    for (u, v, colour) in ((-150.0, 24.0, "#d8262e"), (-148.0, 25.6, "#d8262e"), (-149.4, 21.6, "#f2b52e")):
        x, z = c.at(u, v)
        b.cyl([x, y1 + 0.9, z], [1.6, 1.8, 1.6], colour)


# =============================================================== single aisles
def _tube(c: Craft, u0: float, u1: float, f: float, lv: Livery, hw: float = 10.0, left: Sequence[Tuple[float, float]] = (),
          right: Sequence[Tuple[float, float]] = (), pitch: float = 6.0, pane: float = 2.8, glass: bool = True,
          floor: str = "#6f6070", blank: Sequence[Tuple[float, float]] = (), belly: bool = True, frames: str = YELLOW,
          leaves: bool = True, first: float = 0.0, roof: Sequence[Rect] = (), stained: Sequence[str] = (),
          floor_holes: Sequence[Rect] = ()) -> None:
    """A length of single-aisle fuselage, floor at ``f``: hollow, walked end to
    end, its ends left open (see _nose, _tail and _bulkhead).  ``roof`` are
    hatches ((u0, u1, v0, v1)) left open through the crown."""
    if belly:
        c.box(u0, u1, -hw * 0.5, hw * 0.5, f - 2.9, f - 2.0, lv.belly, material="metal")
        c.box(u0, u1, -hw * 0.88, hw * 0.88, f - 2.0, f - 0.4, lv.belly, material="metal")
    vin = hw - 0.9
    for r in carve((u0, u1, -vin, vin), list(floor_holes)):
        c.box(r[0], r[1], r[2], r[3], f - 0.4, f, floor)
    for sgn, doors in ((1, left), (-1, right)):
        a, e = sorted((sgn * vin, sgn * hw))
        for d in doors:
            c.box(max(d[0], u0), min(d[1], u1), a, e, f - 0.4, f, frames)
        _side(c, u0, u1, sgn, vin, hw, [(f - 0.4, f + 3.4, lv.low), (f + 6.8, f + 9.4, lv.top)], (f + 3.4, f + 6.8, lv.band),
              doors=doors, pitch=pitch, pane=pane, glass=glass, blank=blank, first=first, stained=stained)
        a, e = sorted((sgn * (hw - 2.8), sgn * (hw - 0.7)))
        c.box(u0, u1, a, e, f + 9.4, f + 11.4, lv.top)
        a, e = sorted((sgn * hw, sgn * (hw + 0.12)))
        for q0, q1 in _cut(u0, u1, [(d[0] - 0.8, d[1] + 0.8) for d in doors]):
            c.box(q0, q1, a, e, f + 2.4, f + 2.9, lv.trim, collide=False)
        for d in doors:
            _doorway(c, d[0], d[1], sgn * hw, f, f + 8.7, lv.trim, 8.2 if leaves and d[1] + 9.0 < u1 else (-8.2 if leaves and d[0] - 9.0 > u0 else 0.0),
                     lv.top)
    for r in carve((u0, u1, -(hw - 2.5), hw - 2.5), list(roof)):
        c.box(r[0], r[1], r[2], r[3], f + 11.4, f + 12.6, lv.top, studs=True)


def _nose(c: Craft, u: float, f: float, lv: Livery, hw: float = 10.0, eyes: str = "#1c2433") -> float:
    """The nose of a single aisle, in steps, its windscreen dark."""
    k = hw / 10.0
    for (a, e, w, y0, y1) in ((0.0, 4.6, 9.4, -2.6, 12.0), (4.6, 8.6, 8.0, -2.1, 9.8), (8.6, 12.0, 6.2, -1.5, 6.9),
                              (12.0, 14.6, 4.2, -0.6, 4.8), (14.6, 16.2, 2.0, 0.6, 3.2)):
        c.box(u + a * k, u + e * k, -w * k, w * k, f + y0, f + y1, lv.top)
        c.pair(u + a * k, u + e * k, w * k, w * k + 0.12, f + 2.4, f + 2.9, lv.trim, collide=False)
        c.pair(u + a * k, u + e * k, w * k, w * k + 0.1, f + 3.4, f + 4.6, lv.band, collide=False)
        c.box(u + e * k, u + e * k + 0.1, -w * k, w * k, f + 3.4, f + 4.6, lv.band, collide=False)
    # the windscreen: across the step over the second tier, and round its corners
    c.box(u + 4.6 * k, u + 4.6 * k + 0.16, -7.4 * k, -0.4, f + 9.8, f + 11.6, eyes, collide=False, material="glass")
    c.box(u + 4.6 * k, u + 4.6 * k + 0.16, 0.4, 7.4 * k, f + 9.8, f + 11.6, eyes, collide=False, material="glass")
    c.box(u + 8.6 * k, u + 8.6 * k + 0.16, -6.4 * k, 6.4 * k, f + 7.2, f + 9.3, eyes, collide=False, material="glass")
    c.pair(u + 5.2 * k, u + 8.2 * k, 8.0 * k, 8.0 * k + 0.16, f + 7.2, f + 9.3, eyes, collide=False, material="glass")
    return u + 16.2 * k


def _tail(c: Craft, u: float, f: float, lv: Livery, hw: float = 10.0, stabs: bool = True) -> float:
    """The tail cone, running aft from ``u``, sweeping up off the ground."""
    k = hw / 10.0
    for (a, e, w, y0, y1) in ((0.0, 6.0, 9.4, -1.6, 12.4), (6.0, 12.0, 7.8, 0.8, 12.2), (12.0, 18.0, 6.0, 3.4, 11.9),
                              (18.0, 24.0, 4.2, 5.8, 11.5), (24.0, 28.0, 2.2, 7.6, 10.9)):
        c.box(u - e * k, u - a * k, -w * k, w * k, f + y0, f + y1, lv.top)
        if y0 < 3.0:
            c.pair(u - e * k, u - a * k, w * k, w * k + 0.12, f + 3.4, f + 6.8, lv.band, collide=False)
    c.box(u - 28.0 * k - 1.0, u - 28.0 * k, -1.0, 1.0, f + 8.6, f + 10.0, GUNMETAL, material="metal")
    if stabs:
        _stabs(c, u - 25.0 * k, 3.6 * k, f + 9.0, 4, 4.4 * k, (13.0 * k, 6.0 * k), 2.6 * k)
    return u - 28.0 * k


def _bulkhead(c: Craft, u: float, f: float, hw: float, colour: str, door: Optional[Tuple[float, float]] = None,
              t: float = 0.8, head: float = 8.6) -> None:
    """A wall across the cabin, floor to crown, with a doorway in it if it
    has one."""
    vin = hw - 0.9
    if door:
        for a, e in ((-vin, door[0]), (door[1], vin)):
            c.box(u, u + t, a, e, f, f + 9.4, colour)
        c.box(u, u + t, door[0], door[1], f + head, f + 9.4, colour)
    else:
        c.box(u, u + t, -vin, vin, f, f + 9.4, colour)
    c.box(u, u + t, -(hw - 2.8), hw - 2.8, f + 9.4, f + 11.4, colour)


def _cabin(c: Craft, u0: float, u1: float, f: float, lv: Livery, hw: float = 10.0, skip: Sequence[Tuple[int, int]] = (),
           pitch: float = 6.0, carpet: str = "", bins: bool = True, first: float = 3.0, lamp: str = WARM) -> int:
    """Rows of seats either side of a wide aisle, the lockers over them, the
    little lights along the floor.  ``skip`` leaves out (row, side)."""
    row = 0
    u = u1 - first
    vin = hw - 0.9
    while u > u0 + 2.4:
        for side in (-1, 1):
            if (row, side) in skip:
                continue
            a, e = sorted((side * (vin - 5.0), side * (vin - 0.1)))
            _seats(c, u, a, e, f, lv.seat if row % 3 else _shade(lv.seat, 0.22))
        u -= pitch
        row += 1
    if carpet:
        c.box(u0, u1, -3.4, 3.4, f, f + 0.06, carpet, collide=False)
    if bins:
        for sgn in (-1, 1):
            a, e = sorted((sgn * (vin - 3.4), sgn * vin))
            c.box(u0, u1, a, e, f + 7.4, f + 9.3, "#efe8dc")
            a, e = sorted((sgn * (vin - 3.52), sgn * (vin - 3.4)))
            c.box(u0, u1, a, e, f + 7.6, f + 7.9, lamp, material="neon", collide=False)
    return row


def _roof_text(c: Craft, text: str, u: float, f: float, hw: float, h: float, ink: str) -> None:
    for sgn in (-1, 1):
        c.text(text, u, sgn * hw, f + 8.1, h, ink, depth=0.16)


def _steps_up(c: Craft, d: Tuple[float, float], v: float, f: float, ground: float, run: float, colour: str, rise: float = 1.6) -> None:
    """Steps from the ground up to a door in her side."""
    out = math.copysign(1.0, v)
    c.across(v + out * run, v, d[0], d[1], ground, f, colour, rise=rise, fill=ground - 0.2)


# ================================================================ Pan-Galactic
TRI = (-110.0, -112.0)
TRI_F = 11.4
TRI_ROOF = TRI_F + 12.6


def _galactic(b: Area, land: Land) -> Craft:
    """The Pan-Galactic trijet, her wing all but touching Big Harriet's: the
    airstair under her tail, and the third engine up through the fin -- which
    you can walk through."""
    lv, f, hw = GALACTIC, TRI_F, 10.0
    c = Craft(b, TRI[0], TRI[1], "x+")
    front, over, u0 = (-14.6, -6.6), (-53.6, -45.6), -96.0
    _tube(c, u0, 0.0, f, lv, hw, left=[front, over], right=[over], floor="#3a3a5c")
    _nose(c, 0.0, f, lv, hw)
    _bulkhead(c, -1.0, f, hw, "#d8d4e4")
    _roof_text(c, "PAN-GALACTIC", -30.0, f, hw, 2.2, "#1f2f86")
    _cabin(c, -90.0, -16.0, f, lv, hw, skip=[(5, -1), (5, 1), (6, -1), (6, 1), (2, -1), (9, 1), (10, -1)], carpet="#1f2f86", lamp="#9fb4ff")
    # stars in the ceiling: she only ever flew at night
    for k in range(26):
        u, v = -92.0 + (k * 37 % 90), -6.0 + (k * 53 % 12)
        c.box(u, u + 0.5, v, v + 0.5, f + 11.2, f + 11.44, ["#ffffff", "#ffe9a0", "#a8c4ff"][k % 3], material="neon", collide=False)
    # ---- the tail: open underneath for the ventral stair, engine three over it
    _bulkhead(c, u0, f, hw, "#d8d4e4", door=(-3.4, 3.4))
    for (a, e, w, y0, y1) in ((-104.0, u0, 9.4, 20.6, 23.8), (-111.0, -104.0, 7.8, 20.2, 23.8), (-117.0, -111.0, 6.0, 20.0, 23.8),
                              (-123.0, -117.0, 4.0, 20.0, 23.4)):
        c.box(a, e, -w, w, y0, y1, lv.top)
    for sgn in (-1, 1):
        a, e = sorted((sgn * 8.2, sgn * 9.4))
        c.box(-104.0, u0, a, e, f + 1.0, 20.6, lv.low)
    c.flight(-117.0, u0, -3.4, 3.4, LEVEL, f, ALU, rise=1.6, fill=LEVEL)
    c.pair(-109.0, u0, 3.4, 3.9, f - 4.0, f + 2.4, lv.band)
    c.pair(-117.0, -109.0, 3.4, 3.9, LEVEL, f - 3.6, lv.band)
    # engine three: a tunnel you can stand up in, its lip polished, the fin on its back
    y = TRI_ROOF
    e0, e1 = -112.0, -78.0
    c.box(e0, e1, -6.8, 6.8, y, y + 0.8, "#3f3a4c", studs=True)
    for sgn in (-1, 1):
        a, e = sorted((sgn * 5.4, sgn * 7.0))
        c.box(e0, e1, a, e, y + 0.8, y + 10.0, lv.band)
        a, e = sorted((sgn * 4.0, sgn * 5.4))
        c.box(e0, e1, a, e, y + 9.0, y + 10.0, "#2a2838")
        a, e = sorted((sgn * 7.0, sgn * 7.9))
        c.box(e0 + 3.0, e1 - 2.0, a, e, y + 2.4, y + 8.6, lv.low)
        a, e = sorted((sgn * 5.2, sgn * 7.4))
        c.box(e1, e1 + 1.2, a, e, y + 0.8, y + 10.6, CHROME, material="metal")
    c.box(e0, e1, -6.2, 6.2, y + 10.0, y + 11.8, lv.band)
    c.box(e1, e1 + 1.2, -7.4, 7.4, y + 10.6, y + 12.4, CHROME, material="metal")
    for k in range(5):                        # rings of light down the inside of it
        u = e0 + 4.0 + k * 6.6
        for sgn in (-1, 1):
            a, e = sorted((sgn * 5.26, sgn * 5.4))
            c.box(u, u + 0.6, a, e, y + 0.8, y + 9.0, "#5fd0ff" if k % 2 else "#ff9a4a", material="neon", collide=False)
    _fin(c, e0 + 1.0, y + 11.8, 27.0, (32.0, 13.0), 7.0, 6, lv.fin, "by_galactic", (2.4, 1.4), size=14.0)
    _stabs(c, e0 - 12.0, 4.0, 22.4, 4, 4.8, (15.0, 7.0), 3.0)
    # ---- the wings, the two engines under them, the gear
    for sgn, light in ((-1, "#ff3a2a"), (1, "#3aff7a")):
        _wing(c, sgn, 9.4, -33.0, f - 0.2, 6, 5.2, (28.0, 11.0), 4.6, 0.4, (2.2, 1.0), tip=lv.band, lights=light)
        _pod(c, -31.0, sgn * 22.0, 5.8, 4.2, 17.0, lv.low, pylon=f - 1.4)
        _bogie(c, -54.0, sgn * 12.0, f - 2.0, d=4.4)
    _bogie(c, -8.0, 0.0, f - 2.9, d=4.0, pairs=1, wide=3.2)
    # ---- the airstair forward, facing Big Harriet's across the apron
    _airstair(c, front[0], front[1], hw, f, 1, 20.0, "#f2c83a", deck=6.0)
    # ---- the engine shop's scaffold: up behind her to the tailpipe of number three
    top = y + 0.8
    c.box(e0 - 9.0, e0, -8.0, 8.0, top - 0.8, top, WOOD_LIGHT, studs=True)
    c.box(e0 - 9.0, e0 - 8.4, -8.0, 8.0, top, top + 3.0, "#3a55c8")
    mid = 12.8
    c.across(30.0, 8.0, e0 - 9.0, e0 - 1.6, mid, top, "#6f86d8", rise=1.55, fill=mid - 0.8)
    c.box(e0 - 17.0, e0 - 1.6, 30.0, 38.0, mid - 0.8, mid, WOOD_LIGHT, studs=True)
    c.across(8.6, 30.0, e0 - 17.0, e0 - 9.6, LEVEL, mid, "#6f86d8", rise=1.55, fill=LEVEL)
    for (u, v, t) in ((e0 - 8.6, -7.6, top - 0.8), (e0 - 0.6, -7.6, top - 0.8), (e0 - 16.6, 37.6, mid + 3.0), (e0 - 2.0, 37.6, mid + 3.0), (e0 - 2.0, 30.4, mid - 0.8)):
        c.box(u - 0.4, u + 0.4, v - 0.4, v + 0.4, LEVEL, t, "#3a55c8", material="metal")
    c.box(e0 - 16.2, e0 - 2.4, 37.4, 38.0, mid, mid + 3.0, "#3a55c8")
    c.box(e0 - 17.0, e0 - 16.4, 30.0, 37.2, mid, mid + 3.0, "#3a55c8")
    supply_ammo(b, *_xyz(c, -60.0, 0.0, y), facing="x+")
    return c


# =============================================================== Flamingo Air
FLA = (-146.0, -246.0)
FLA_F = 3.6


def _flamingo(b: Area, land: Land) -> Craft:
    """Flamingo Air 713, down on her belly in the sand south of the runway.
    Boarding was completed.  Somebody in 13F is waiting for the peanuts."""
    lv, f, hw = FLAMINGO, FLA_F, 10.0
    c = Craft(b, FLA[0], FLA[1], "x+")
    front, over, rear, u0 = (-14.6, -6.6), (-50.6, -42.6), (-88.4, -80.4), -92.0
    _tube(c, u0, 0.0, f, lv, hw, left=[front, over, rear], right=[front, over, rear], floor="#c9607f")
    _nose(c, 0.0, f, lv, hw)
    _bulkhead(c, -1.0, f, hw, "#ffd8e4")
    _bulkhead(c, u0, f, hw, "#ffd8e4")
    _tail(c, u0, f, lv, hw)
    _fin(c, u0 - 27.0, f + 12.2, 25.0, (24.0, 10.0), 5.4, 6, lv.fin, "by_flamingo", (2.0, 1.2), size=13.0)
    _roof_text(c, "FLAMINGO AIR", -28.0, f, hw, 2.2, WHITE)
    _cabin(c, -79.0, -16.0, f, lv, hw, skip=[(4, -1), (4, 1), (5, -1), (5, 1), (1, 1), (8, -1)], carpet="#19a8a0", lamp="#ff9ac0")
    for sgn, light in ((-1, "#ff3a2a"), (1, "#3aff7a")):
        _wing(c, sgn, 9.4, -31.0, f - 0.2, 4, 5.4, (26.0, 12.0), 4.6, 0.3, (1.8, 1.0), tip=lv.band, lights=light)
        for d in (front, rear):
            _steps_up(c, d, sgn * hw, f, 0.0, 6.0, "#ffb7d0")
    # the crew's trolley, still in the aisle by the galley
    c.box(-91.0, -88.6, -8.8, -3.8, f, f + 7.4, ALU, material="metal")
    c.box(-91.0, -88.6, 3.8, 8.8, f, f + 7.4, ALU, material="metal")
    # the drift the wind has built against her
    for (a, e, v0, v1, h) in ((-78.0, -52.0, -13.6, -10.0, 1.3), (-74.0, -56.0, -16.8, -13.6, 0.7), (-40.0, -18.0, 10.0, 13.0, 1.1)):
        c.box(a, e, v0, v1, 0.0, h, SAND_HI, studs=True)
    supply_med(b, *_xyz(c, -90.0, 0.0, f), facing="x+")
    return c


# ================================================================ the Overrun
OVR = (118.0, -182.0)
OVR_F = 4.2


def _overrun(b: Area, land: Land) -> Craft:
    """Sunny Side 86.  The arroyo took the runway in the night, and nobody
    had told the crew; she stopped with her nose on the far bank, and has
    been the way across ever since."""
    lv, f, hw = SUNNY, OVR_F, 10.0
    c = Craft(b, OVR[0], OVR[1], "x+")
    front, rear, u0 = (-14.6, -6.6), (-94.6, -86.6), -98.0
    _tube(c, u0, 0.0, f, lv, hw, left=[front, rear], right=[front, rear], floor="#c98a3a")
    _nose(c, 0.0, f, lv, hw)
    _bulkhead(c, -1.0, f, hw, "#fff0c4")
    _bulkhead(c, u0, f, hw, "#fff0c4")
    _tail(c, u0, f, lv, hw)
    _fin(c, u0 - 27.0, f + 12.2, 24.0, (24.0, 10.0), 5.4, 6, lv.fin, "by_sunny", (2.0, 1.2), size=13.0)
    _roof_text(c, "SUNNY SIDE AIRWAYS", -44.0, f, hw, 2.2, lv.ink)
    _cabin(c, -84.0, -16.0, f, lv, hw, skip=[(2, 1), (3, 1), (6, -1), (7, -1), (9, 1), (10, 1)], carpet="#f28a1c", lamp="#ffd76a")
    for sgn, light in ((-1, "#ff3a2a"), (1, "#3aff7a")):
        _wing(c, sgn, 9.4, -30.0, f - 0.2, 5, 5.2, (28.0, 13.0), 4.6, 0.3, (1.8, 1.0), tip=lv.band, lights=light)
        for d in (front, rear):
            # the slides blew when she stopped: yellow, ribbed, still up
            _steps_up(c, d, sgn * hw, f, LEVEL, 9.0, "#ffd21f", rise=0.8)
            a, e = sorted((sgn * hw, sgn * (hw + 9.0)))
            for u in (d[0] - 1.0, d[1]):
                c.box(u, u + 1.0, a, e, 0.0, 2.6, "#ff9a1f")
    supply_ammo(b, *_xyz(c, -34.0, 6.6, f), facing="z-")
    return c


# =============================================================== the terminal
TERM = rect(-54.0, 36.0, -146.0, -98.0)
HALL = TOWN + 0.4             # its floor
HALL_TOP = 19.6               # its ceiling
DECK = 21.0                   # its roof: the observation deck
TOWER = rect(36.0, 62.0, -146.0, -120.0)
CAB = 39.4                    # the floor of the control room
TERRAZZO = "#efe2c8"
CREAM = "#f6ead2"
TEAL = "#1f8f96"
TOMATO = "#e2452f"


def _sign(b: Area, x: float, y: float, z: float, w: float, h: float, text: str, facing: str, bg: str = WHITE, fg: str = "#22303e",
          solid: bool = False, depth: float = 0.09) -> None:
    """A painted board flat to whatever is behind it: its back is at the
    point given, its face ``depth`` in front."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[facing]
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    dec = text if text.startswith("by_") else sign_decal(text, bg, fg, w / h)
    b.box([x + ox * depth / 2.0, y, z + oz * depth / 2.0], [w, h, depth], bg, r=[0.0, turn, 0.0], decal=dec, collide=solid)


def _floor_art(b: Area, x: float, y: float, z: float, w: float, d: float, decal: str, yaw: float = 0.0, alpha: float = 1.0) -> None:
    """A picture painted on the ground: a sheet laid face up."""
    b.box([x, y + 0.03, z], [w, d, 0.04], "#ffffff", r=[-math.pi / 2.0, yaw, 0.0], decal=decal, collide=False,
          **({"alpha": -1.0} if alpha < 0 else {}))


def _rails(b: Area, area: Rect, y: float, colour: str = ALU, h: float = 2.8, gaps: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None,
           t: float = 0.5, sides: Sequence[str] = ("x-", "x+", "z-", "z+"), cap: str = "") -> None:
    """A solid railing round a deck, open where ``gaps`` say."""
    doors = {side: [(a, c, y + h + 1.0) for a, c in spans] for side, spans in (gaps or {}).items()}
    room_walls(b, area, t, y, y + h, colour, doors=doors, sides=sides)


def _bench_seats(b: Area, x: float, y: float, z: float, n: int, facing: str, colour: str) -> None:
    """A row of waiting-room chairs on one bar: ``n`` buckets, chrome legs."""
    w = 2.7
    along = facing in ("z+", "z-")
    s = 1.0 if facing in ("z+", "x+") else -1.0
    total = n * w

    def bx(u0, u1, v0, v1, y0, y1, c, **kw):
        a, e = sorted((s * v0, s * v1))
        if along:
            slab(b, rect(x + u0, x + u1, z + a, z + e), y1, y1 - y0, c, **kw)
        else:
            slab(b, rect(x + a, x + e, z + u0, z + u1), y1, y1 - y0, c, **kw)
    bx(-total / 2.0, total / 2.0, -0.4, 0.4, y, y + 1.1, GUNMETAL, material="metal")
    for k in range(n):
        u0 = -total / 2.0 + k * w + 0.15
        bx(u0, u0 + w - 0.3, -1.3, 1.3, y + 1.1, y + 1.7, colour)
        bx(u0, u0 + w - 0.3, -1.9, -1.3, y + 1.1, y + 4.3, _shade(colour, -0.12))


def _case(b: Area, x: float, y: float, z: float, w: float, h: float, d: float, c: str, solid: bool = True) -> None:
    """Somebody's suitcase: the shell, two straps, the handle."""
    b.box([x, y + h / 2.0, z], [w, h, d], c, collide=solid)
    strap = _shade(c, -0.35)
    if w >= d:
        for k in (-0.28, 0.28):
            b.box([x + w * k, y + h / 2.0 + 0.03, z], [0.34, h + 0.06, d + 0.1], strap, collide=False)
        b.box([x, y + h + 0.16, z], [w * 0.24, 0.32, 0.3], strap, collide=False)
    else:
        for k in (-0.28, 0.28):
            b.box([x, y + h / 2.0 + 0.03, z + d * k], [w + 0.1, h + 0.06, 0.34], strap, collide=False)
        b.box([x, y + h + 0.16, z], [0.3, 0.32, d * 0.24], strap, collide=False)


CASES = ("#c8412f", "#2f6fb0", "#f2b02e", "#3f9a5a", "#8a4ab8", "#e2722a", "#22a0a4", "#d85a8a", "#7a4a2a", "#e8dcc0", "#3a3a4a")


def _terminal(b: Area, land: Land) -> None:
    x0, x1, z0, z1 = TERM
    t = 2.0
    land.stand(TERM, TOWN)
    inner = rect(x0 + t, x1 - t, z0 + t, z1 - t)
    for r in carve(rect(x0 + 0.001, x1 - 0.001, z0 + 0.001, z1 - 0.001), [ESCALATOR, GLASS_WELL]):
        slab(b, r, HALL, 0.4, TERRAZZO)
    # a runner of tomato red from the doors to the gates, a border round the hall
    for r, c in ((rect(-6.0, 6.0, -121.5, -100.2), TOMATO), (rect(-52.0, -8.0, -121.0, -119.4), "#e9b64a"), (rect(8.0, 34.0, -121.0, -119.4), "#e9b64a")):
        slab(b, r, HALL + 0.03, 0.03, c, collide=False)
    # ---- the walls, white over a band of teal tile
    holes = {"z+": [(-8.0, 8.0, 0.0, 14.6)], "z-": [(-11.0, -2.0, 0.0, 12.6), (22.0, 31.0, 0.0, 12.6)],
             "x-": [(-131.0, -121.0, 0.0, 12.6)], "x+": [(-112.0, -103.0, 0.0, 12.6), (-128.5, -121.4, 0.0, 12.6)]}
    panes = {"z+": [(-50.0, -40.0), (-37.0, -27.0), (-24.0, -12.0), (12.0, 22.0), (24.0, 33.0)],
             "z-": [(-50.0, -40.0), (-37.0, -27.0), (-24.0, -14.0), (1.0, 11.0), (13.0, 20.0)], "x-": [(-117.0, -104.0)], "x+": []}
    for side, axis, at, lo, hi in (("x-", "z", x0 + 1.0, z0, z1), ("x+", "z", x1 - 1.0, z0, z1), ("z-", "x", z0 + 1.0, x0 + t, x1 - t), ("z+", "x", z1 - 1.0, x0 + t, x1 - t)):
        wins = [(a, c, 7.0, 17.4) for a, c in panes[side]]
        holed_wall(b, axis, at, t, lo, hi, TOWN, HALL_TOP, CREAM, holes[side] + wins, glass=True)
        inn = 1.0 if side.endswith("-") else -1.0
        for a, c in _cut(lo + (t if axis == "z" else 0.0), hi - (t if axis == "z" else 0.0), [(h[0], h[1]) for h in holes[side]]):
            p, q = sorted((at + inn * 1.0, at + inn * 1.09))
            slab(b, rect(p, q, a, c) if axis == "z" else rect(a, c, p, q), 6.6, 6.6 - HALL, TEAL, collide=False)
    # fins between the windows, a frieze of pennants over them
    for k, x in enumerate((-53.0, -38.5, -25.5, -10.0, 10.0, 23.0, 34.6)):
        c = (TEAL, TOMATO, YELLOW)[k % 3]
        slab(b, rect(x - 0.8, x + 0.8, z1, z1 + 1.1), 20.2, 20.2 - TOWN, c)
        slab(b, rect(x - 1.2, x + 1.2, z1, z1 + 1.5), 21.0, 0.8, WHITE)
    for i in range(18):
        x = x0 + 2.5 + i * 5.0
        if abs(x) < 9.0:
            continue
        slab(b, rect(x - 2.5, x, z1, z1 + 0.3), 20.0, 1.1, (TOMATO, YELLOW, TEAL)[i % 3])
        slab(b, rect(x, x + 2.5, z1, z1 + 0.24), 20.0, 1.1, WHITE)
    # ---- the roof, a skylight down the middle of it
    slab(b, TERM, DECK, DECK - HALL_TOP, "#cfd3da", studs=True)
    for x in (-40.0, -20.0, 0.0, 20.0):
        strip_light(b, x, -122.0, HALL_TOP, 40.0, "z", "#fff0cc")
    _rails(b, TERM, DECK, "#e8dcc4", 2.0, gaps={"x+": [(-144.6, -137.5)], "z-": [(-22.0, -15.0)]}, t=1.0)
    # ---- the way up to it from outside: a flight along the runway side
    flight(b, "x", -52.0, -22.0, -152.0, -146.0, TOWN, DECK, "#d9d2c4", rise=1.5, fill=TOWN, lights="#ffcf7a")
    slab(b, rect(-22.0, -15.0, -152.0, -146.0), DECK, 1.4, "#d9d2c4", studs=True)
    for x in (-21.4, -15.6):
        b.box([x, (TOWN + DECK - 1.4) / 2.0, -151.4], [1.0, DECK - 1.4 - TOWN, 1.0], ALU_DARK, material="metal")
    slab(b, rect(-22.0, -15.0, -152.0, -151.4), DECK + 2.0, 2.0, "#e8dcc4")
    slab(b, rect(-15.6, -15.0, -151.4, -146.0), DECK + 2.0, 2.0, "#e8dcc4")
    land.stand(rect(-52.0, -15.0, -152.0, -146.0), TOWN)
    # ---- the porch: a wing on two undercarriages, over the doors
    for k, (dz0, dz1, w) in enumerate(((-98.0, -93.0, 21.4), (-93.0, -88.0, 20.0), (-88.0, -84.0, 18.6))):
        slab(b, rect(-w, w, dz0, dz1), 17.4 + 0.35 * k, 1.8 - 0.3 * k, ALU if k % 2 else "#bcc2cc", studs=True, material="metal")
    slab(b, rect(-18.6, 18.6, -84.0, -83.4), 17.6, 0.9, TOMATO)
    for x in (-16.0, 16.0):
        b.box([x, (TOWN + 16.4) / 2.0 + 1.0, -89.0], [1.6, 11.4, 1.6], CHROME, material="metal")
        for dx in (-1.6, 1.6):
            b.cyl([x + dx, TOWN + 1.9, -89.0], [3.8, 1.4, 3.8], RUBBER, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.box([x, TOWN + 1.7, -89.0], [4.4, 3.4, 3.2], RUBBER)
    _lettering(b, "HARROW DRY LAKE AIRPARK", -9.0, DECK + 4.6, -98.8, "z+", 4.0, TOMATO, depth=0.6, solid=True)
    for x in range(-50, 33, 10):
        b.box([float(x), DECK + 2.6, -99.2], [0.5, 5.2, 0.5], GUNMETAL, material="metal")
    slab(b, rect(-52.0, 34.0, -99.4, -98.8), DECK + 2.6, 0.5, GUNMETAL, material="metal")
    _sign(b, 0.0, 16.0 - 0.9, -98.0, 15.0, 2.2, "DEPARTURES (RETIRED)", "z+", TOMATO, WHITE)
    # ---- the escalators, stopped since the power bill: two flights to the bags
    ex0, ex1, ez0, ez1 = ESCALATOR
    for z in (ez0, ez1 - 0.5):
        slab(b, rect(ex0, ex1, z, z + 0.5), HALL, HALL + 6.6, "#d8d2c8")
    slab(b, rect(ex0, ex0 + 0.4, ez0 + 0.5, ez1 - 0.5), TOWN, TOWN + 6.6, "#d8d2c8")
    slab(b, rect(ex1 - 0.5, ex1, ez0 + 0.5, ez1 - 0.5), HALL, HALL + 6.6, "#d8d2c8")
    for lo, hi, c in ((ez0 + 0.5, ez0 + 7.0, "#6b7480"), (ez1 - 7.0, ez1 - 0.5, "#6b7480")):
        _stairs(b, "x", ex0 + 0.4, -6.0, lo, hi, HALL, UNDER, c, thick=2.4, rise=1.56, lights="#ffd24e", floor=True)
    _banister(b, "x", ex0 + 0.4, -6.0, ez0 + 7.0, ez0 + 8.0, HALL, UNDER, "#2c2f38", "#ff9a4a")
    _rails(b, rect(ex0, ex1 + 0.6, ez0 - 0.6, ez1 + 0.6), HALL, "#5fb0b8", 3.0, sides=("x+", "z-", "z+"), t=0.6)
    # ---- the glass floor over the carousel
    gx0, gx1, gz0, gz1 = GLASS_WELL
    for z in (gz0, gz1 - 0.6):
        slab(b, rect(gx0, gx1, z, z + 0.6), HALL + 0.02, HALL + 6.62, "#d8d2c8")
    for x in (gx0, gx1 - 0.6):
        slab(b, rect(x, x + 0.6, gz0 + 0.6, gz1 - 0.6), HALL + 0.02, HALL + 6.62, "#d8d2c8")
    mids = [gx0 + 0.6, 13.2, 20.8, gx1 - 0.6]
    for a, c in zip(mids, mids[1:]):
        for z2, z3 in ((gz0 + 0.6, -130.3), (-129.7, gz1 - 0.6)):
            slab(b, rect(a + (0.3 if a > gx0 + 1 else 0.0), c - (0.3 if c < gx1 - 1 else 0.0), z2, z3), HALL, 0.5, "#bfeaf2", material="glass", alpha=0.3)
    for x in mids[1:3]:
        slab(b, rect(x - 0.3, x + 0.3, gz0 + 0.6, gz1 - 0.6), HALL + 0.02, 0.9, GUNMETAL, material="metal")
    for a, c in zip(mids, mids[1:]):
        slab(b, rect(a + (0.3 if a > gx0 + 1 else 0.0), c - (0.3 if c < gx1 - 1 else 0.0), -130.3, -129.7), HALL + 0.02, 0.9, GUNMETAL, material="metal")
    # ---- check-in: one desk an airline
    for k, (lv, say) in enumerate(((HARROW, "AIR HARROW"), (GALACTIC, "PAN-GALACTIC"), (FLAMINGO, "FLAMINGO AIR"), (MOO, "MOO AIR"))):
        x = -45.5 + k * 9.6
        slab(b, rect(x - 3.6, x + 3.6, -106.0, -103.6), HALL + 3.6, 3.6, lv.band)
        slab(b, rect(x - 3.8, x + 3.8, -106.2, -103.4), HALL + 3.9, 0.3, CREAM)
        b.box([x + 1.6, HALL + 4.6, -104.4], [1.8, 1.4, 0.4], "#2a2e38")
        _sign(b, x, HALL_TOP - 1.7, -100.0, 8.6, 1.9, say, "z-", lv.band if lv is not MOO else "#2c2a30", WHITE)
    slab(b, rect(-7.9, -7.3, -106.2, -100.2), HALL + 3.4, 3.4, "#5fb0b8")
    # ---- the desk nobody passes: the arch, the belt, the trays
    for x in (9.4, 14.6):
        b.box([x, HALL + 4.4, -112.0], [1.0, 8.8, 2.0], "#5a6a78", material="metal")
    b.box([12.0, HALL + 9.4, -112.0], [6.2, 1.2, 2.0], "#5a6a78", material="metal")
    b.box([12.0, HALL + 9.4, -110.94], [3.0, 0.5, 0.12], "#ff4a3a", material="neon", collide=False)
    slab(b, rect(17.0, 27.0, -113.4, -110.6), HALL + 2.6, 2.6, "#3a3e48")
    slab(b, rect(19.6, 24.4, -113.8, -110.2), HALL + 6.0, 3.4, "#aeb6c0", material="metal")
    # ---- Layover Coffee
    slab(b, rect(12.0, 24.0, -104.4, -102.4), HALL + 3.6, 3.6, "#7a4a2a")
    slab(b, rect(11.7, 24.3, -104.7, -102.1), HALL + 4.0, 0.4, "#f2b02e")
    slab(b, rect(12.0, 24.0, -101.0, -100.0), HALL + 8.0, 8.0, "#5a3420")
    for k in range(7):
        b.box([13.2 + k * 1.6, HALL + 5.6 + (k % 2) * 1.4, -101.2], [0.9, 1.1, 0.5], CASES[k], collide=False)
    _sign(b, 18.0, HALL + 1.9, -104.4, 11.0, 1.9, "LAYOVER COFFEE", "z-", "#5a3420", "#ffd76a")
    # ---- somewhere to wait, facing the window they never come to
    for x, c in ((-45.0, "#e2722a"), (-32.0, "#1f8f96"), (-19.6, "#e2722a")):
        _bench_seats(b, x, HALL, -142.0, 3 if x < -20 else 2, "z-", c)
    for z, c in ((-134.0, "#1f8f96"), (-126.0, "#e2722a")):
        _bench_seats(b, 1.0, HALL, z, 2, "x+", c)
    # ---- pillars
    for x in (-10.0, 10.0):
        for z in (-108.0,):
            b.box([x, (HALL + HALL_TOP) / 2.0, z], [2.2, HALL_TOP - HALL, 2.2], CREAM)
            b.box([x, HALL + 1.6, z], [2.7, 3.2, 2.7], TEAL)
    # the board: its frame and the rods it hangs from (the flaps are a rig)
    b.box([-4.0, 15.0, -118.6], [31.0, 7.6, 1.0], "#17181f")
    for x in (-17.0, 9.0):
        b.box([x, 19.2, -118.6], [0.4, 0.9, 0.4], GUNMETAL, material="metal")
    # ---- the deck on the roof: sunbeds, a telescope, somebody's jet garden
    for x in (-44.0, -36.0, 14.0, 22.0):
        _lounger(b, x, DECK, -136.0, "x-", ("#e2722a", "#22a0a4")[int(x) % 3 % 2])
    for x, z in ((-50.0, -112.0), (30.0, -106.0)):
        slab(b, rect(x - 3.0, x + 3.0, z - 4.0, z + 4.0), DECK + 3.4, 3.4, "#b9bec8", material="metal")
        slab(b, rect(x - 2.0, x + 2.0, z - 3.0, z + 3.0), DECK + 3.8, 0.4, GUNMETAL, material="metal")
    supply_ammo(b, 24.0, DECK, -124.0, facing="x-")


def _lounger(b: Area, x: float, y: float, z: float, facing: str, colour: str) -> None:
    """A sunbed: the slats, the raised back, two feet."""
    s = 1.0 if facing in ("x+", "z+") else -1.0
    if facing[0] == "x":
        slab(b, rect(x - 3.0, x + 3.0, z - 1.4, z + 1.4), y + 1.2, 0.4, colour)
        a, e = sorted((x - s * 3.0, x - s * 2.4))
        slab(b, rect(a, e, z - 1.4, z + 1.4), y + 3.4, 2.2, colour)
        for k in (-2.2, 2.2):
            slab(b, rect(x + k - 0.2, x + k + 0.2, z - 1.2, z + 1.2), y + 0.8, 0.8, WHITE)
    else:
        slab(b, rect(x - 1.4, x + 1.4, z - 3.0, z + 3.0), y + 1.2, 0.4, colour)
        a, e = sorted((z - s * 3.0, z - s * 2.4))
        slab(b, rect(x - 1.4, x + 1.4, a, e), y + 3.4, 2.2, colour)
        for k in (-2.2, 2.2):
            slab(b, rect(x - 1.2, x + 1.2, z + k - 0.2, z + k + 0.2), y + 0.8, 0.8, WHITE)


def _banister(b: Area, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str, cap: str = "",
              h: float = 2.8, below: float = 2.4, pitch: float = 5.2) -> None:
    """The side of a stair, in steps of its own, a handrail along the top."""
    n = max(1, int(round(abs(far - near) / pitch)))
    run, dy = (far - near) / n, (y1 - y0) / n
    for i in range(n):
        a, c = sorted((near + run * i, near + run * (i + 1)))
        top = max(y0 + dy * i, y0 + dy * (i + 1)) + h
        base = min(y0 + dy * i, y0 + dy * (i + 1)) - below
        r = rect(a, c, lo, hi) if axis == "x" else rect(lo, hi, a, c)
        slab(b, r, top, top - base, colour)
        if cap:
            r = rect(a, c, lo - 0.1, hi + 0.1) if axis == "x" else rect(lo - 0.1, hi + 0.1, a, c)
            slab(b, r, top + 0.25, 0.25, cap)


def _tower(b: Area, land: Land) -> None:
    """The control tower: once round its core and half again, to the room
    that sees everything."""
    x0, x1, z0, z1 = TOWER
    land.stand(TOWER, TOWN)
    w = 1.4
    ix0, ix1, iz0, iz1 = x0 + w, x1 - w, z0 + w, z1 - w
    cx0, cx1, cz0, cz1 = 44.5, 53.5, -137.5, -128.5
    slab(b, rect(x0, x1, z0, z1), HALL, 0.4, TERRAZZO)
    # ---- the shaft in six lifts, white and vermilion, a window here and there
    lifts = [HALL, 9.4, 15.4, 21.4, 27.4, 33.4, CAB - 1.4]
    for k, (ya, yb) in enumerate(zip(lifts, lifts[1:])):
        c = WHITE if k % 2 == 0 else TOMATO
        doors = {"z+": [], "z-": [], "x-": [], "x+": []}
        if k == 0:
            doors["x-"] = [(-128.5, -121.6, 0.0, yb)]
            doors["z+"] = [(37.6, 44.4, 0.0, yb)]
        elif k == 1:
            doors["x-"] = [(-128.5, -121.6, 0.0, 12.6)]
            doors["z+"] = [(37.6, 44.4, 0.0, 12.6), (54.6, 59.6, 12.4, 14.6)]
            doors["x+"] = [(-127.4, -122.6, 12.4, 14.6)]
        elif k == 2:
            doors["x+"] = [(-143.4, -138.6, 17.4, 20.6)]
            doors["z-"] = [(54.6, 59.6, 17.4, 20.6)]
        elif k == 3:
            doors["x-"] = [(-144.6, -137.6, 0.0, yb)]
            doors["z-"] = [(38.6, 43.4, 23.6, 26.6)]
        elif k == 4:
            doors["x-"] = [(-144.6, -137.6, 0.0, 30.6), (-127.4, -122.6, 29.6, 32.6)]
            doors["z+"] = [(38.6, 43.4, 29.6, 32.6)]
        else:
            doors["z+"] = [(54.6, 59.6, 35.6, 37.4)]
            doors["x+"] = [(-127.4, -122.6, 35.6, 37.4)]
        for side, axis, at, lo, hi in (("x-", "z", x0 + w / 2, z0, z1), ("x+", "z", x1 - w / 2, z0, z1),
                                       ("z-", "x", z0 + w / 2, ix0, ix1), ("z+", "x", z1 - w / 2, ix0, ix1)):
            holed_wall(b, axis, at, w, lo, hi, ya, yb, c, doors[side])
    # ---- the core, and the stair round it
    b.box([(cx0 + cx1) / 2.0, (HALL + CAB - 1.4) / 2.0, (cz0 + cz1) / 2.0], [cx1 - cx0, CAB - 1.4 - HALL, cz1 - cz0], "#f0e2c6")
    for y in (6.0, 12.0, 18.0, 24.0, 30.0, 36.0):
        for (x, z, sx, sz) in ((49.0, cz1 + 0.05, 7.0, 0.12), (49.0, cz0 - 0.05, 7.0, 0.12), (cx0 - 0.05, -133.0, 0.12, 7.0), (cx1 + 0.05, -133.0, 0.12, 7.0)):
            b.box([x, y + 3.6, z], [sx, 0.5, sz], "#ffcf7a", material="neon", collide=False)
    corners = {"NW": rect(ix0, cx0, cz1, iz1), "NE": rect(cx1, ix1, cz1, iz1), "SE": rect(cx1, ix1, iz0, cz0), "SW": rect(ix0, cx0, iz0, cz0)}
    y = HALL
    order = ["NW", "NE", "SE", "SW", "NW", "NE", "SE"]
    tread = "#5f7f92"
    for k in range(6):
        a = order[k]
        if k:
            slab(b, corners[a], y, 1.6, tread, studs=True)
        if a == "NW":
            _stairs(b, "x", cx0, cx1, cz1, iz1, y, y + 6.0, tread, thick=2.0, lights="#58d8ff")
        elif a == "NE":
            _stairs(b, "z", cz1, cz0, cx1, ix1, y, y + 6.0, tread, thick=2.0, lights="#58d8ff")
        elif a == "SE":
            _stairs(b, "x", cx1, cx0, iz0, cz0, y, y + 6.0, tread, thick=2.0, lights="#58d8ff")
        else:
            _stairs(b, "z", cz0, cz1, ix0, cx0, y, y + 6.0, tread, thick=2.0, lights="#58d8ff")
        y += 6.0
    slab(b, rect(x0 - 0.4, x0, -144.6, -137.6), 21.4, 0.4, tread)
    # ---- the control room, wider than the tower it stands on
    c0 = rect(x0 - 5.0, x1 + 5.0, z0 - 5.0, z1 + 5.0)
    wells = [rect(cx1, ix1, cz0, iz1), rect(43.4, cx1, cz1, iz1)]
    for r in carve(c0, wells):
        slab(b, r, CAB, 1.4, "#d9d2c4", studs=True)
    b.box([(c0[0] + c0[1]) / 2.0, CAB - 1.9, c0[3] + 0.0], [c0[1] - c0[0], 1.0, 0.5], TOMATO, collide=False)
    _rails(b, rect(42.8, ix1 + 0.6, cz0 + 0.0, iz1 + 0.6), CAB, "#5fb0b8", 3.0, gaps={"x-": [(cz0, cz1 - 0.6)], "z-": [(43.4, ix1)]}, t=0.6)
    slab(b, rect(43.4, cx1 - 0.6, cz1 - 0.6, cz1), CAB + 3.0, 3.0, "#5fb0b8")
    slab(b, rect(cx1 - 0.6, cx1, cz0 + 0.6, cz1), CAB + 3.0, 3.0, "#5fb0b8")
    room_walls(b, c0, 1.2, CAB, CAB + 3.0, WHITE)
    cw = [c0[0], (c0[0] + c0[1]) / 2.0 - 0.6, c0[1] - 1.2]
    cd = [c0[2], (c0[2] + c0[3]) / 2.0 - 0.6, c0[3] - 1.2]
    for i, x in enumerate(cw):
        for j, z in enumerate(cd):
            if i == 1 and j == 1:
                continue
            slab(b, rect(x, x + 1.2, z, z + 1.2), 49.0, 49.0 - CAB - 3.0, "#3a4048")
    slab(b, rect(c0[0] - 2.0, c0[1] + 2.0, c0[2] - 2.0, c0[3] + 2.0), 50.4, 1.4, TOMATO, studs=True)
    slab(b, rect(c0[0] + 3.0, c0[1] - 3.0, c0[2] + 3.0, c0[3] - 3.0), 52.0, 1.6, WHITE, studs=True)
    b.box([49.0, 54.0, -133.0], [6.0, 4.0, 6.0], "#b9bec8", material="metal")
    strip_light(b, 40.0, -133.0, 49.0, 20.0, "z", "#9fe8ff")
    strip_light(b, 53.0, -143.0, 49.0, 18.0, "x", "#9fe8ff")
    # the desks under the windows, their lamps, the scopes (the sweep on them is a rig)
    for (r, face) in ((rect(32.2, 35.6, -147.0, -119.0), "x"), (rect(37.0, 52.0, -148.8, -145.6), "z")):
        slab(b, r, CAB + 3.0, 3.0, "#3f5a66")
        slab(b, rect(r[0] - 0.0, r[1] + 0.2, r[2], r[3]) if face == "x" else rect(r[0], r[1], r[2], r[3] + 0.2), CAB + 3.3, 0.3, "#2a3a44")
        n = 9 if face == "x" else 5
        for k in range(n):
            u = (k + 0.5) / n
            p = [35.64, CAB + 2.0, r[2] + (r[3] - r[2]) * u] if face == "x" else [r[0] + (r[1] - r[0]) * u, CAB + 2.0, -145.56]
            b.box(p, [0.09, 0.7, 1.6] if face == "x" else [1.6, 0.7, 0.09], ("#3aff7a", "#ffc21f", "#ff5a3a", "#58d8ff")[k % 4], material="neon", collide=False)
    supply_ammo(b, 60.0, CAB, -148.0, facing="z+")


# ================================================================ underneath
def _carousel(b: Area, cx: float, cz: float, w: float, d: float, y: float, number: str) -> None:
    """A baggage carousel: rubber belt, chrome lip, the island in the middle
    (the bags going round on it are a rig)."""
    ring = [(cx - w / 2, cx + w / 2, cz - d / 2, cz - d / 2 + 4.0), (cx - w / 2, cx + w / 2, cz + d / 2 - 4.0, cz + d / 2),
            (cx - w / 2, cx - w / 2 + 4.0, cz - d / 2 + 4.0, cz + d / 2 - 4.0), (cx + w / 2 - 4.0, cx + w / 2, cz - d / 2 + 4.0, cz + d / 2 - 4.0)]
    for r in ring:
        slab(b, r, y + 1.5, 1.5, "#34343c")
    room_walls(b, rect(cx - w / 2 - 0.6, cx + w / 2 + 0.6, cz - d / 2 - 0.6, cz + d / 2 + 0.6), 0.6, y, y + 1.9, CHROME, material="metal")
    slab(b, rect(cx - w / 2 + 4.0, cx + w / 2 - 4.0, cz - d / 2 + 4.0, cz + d / 2 - 4.0), y + 3.0, 3.0, "#f2b02e")
    b.box([cx, y + 6.0, cz], [1.0, 6.0, 1.0], GUNMETAL, material="metal")
    b.box([cx, y + 10.0, cz], [6.0, 3.0, 1.2], "#17181f")
    for f in ("z+", "z-"):
        _sign(b, cx, y + 10.0, cz + (0.6 if f == "z+" else -0.6), 5.4, 2.6, number, f, "#17181f", "#ffd24e", depth=0.1)
    b.rig("boneyard_carousel", cx, y + 1.5, cz, w=w - 4.0, d=d - 4.0, n=int((w + d) / 4.2))


def _croft_works(b: Area, rng: random.Random) -> None:
    """What the hall is for: two carousels, the belt overhead, the cage where
    they keep what nobody came back for, and the way they get it to the silo."""
    x0, x1, z0, z1 = CROFT
    y, top = UNDER, CEIL
    _carousel(b, 17.0, -130.0, 26.0, 13.0, y, "1")
    _carousel(b, -30.0, -106.0, 30.0, 13.0, y, "2")
    # pillars, hazard-painted to the height a tug can reach
    for x, z in ((-50.0, -121.0), (-10.0, -119.0), (0.0, -98.0), (30.0, -118.0), (-10.0, -147.0), (31.0, -144.0)):
        b.box([x, (y + top) / 2.0, z], [2.6, top - y, 2.6], "#d9d4c8")
        for k in range(3):
            b.box([x, y + 0.7 + k * 1.8, z], [2.74, 0.9, 2.74], "#f2b02e" if k % 2 == 0 else "#2c2a30", collide=False)
    # the tubes, wall to wall
    for x in (-46.0, -28.0, -2.0, 33.0):
        for a, c in _cut(z0 + 2.0, z1 - 2.0, [(ESCALATOR[2] - 1.0, ESCALATOR[3] + 1.0)] if -45.0 < x < -13.0 else []):
            b.box([x, top - 0.15, (a + c) / 2.0], [1.6, 0.5, c - a], "#f4fbff", material="neon", collide=False)
    # lanes on the floor
    for r in (rect(-54.0, 34.0, -118.6, -118.1), rect(-54.0, -8.6, -139.4, -138.9), rect(-9.0, -8.5, -150.0, -139.4), rect(8.5, 9.0, -150.0, -139.4)):
        slab(b, r, y + 0.03, 0.03, "#f2b02e", collide=False)
    for x in (-52.0, -34.0, -16.0):
        _floor_art(b, x, y, -142.0, 6.0, 6.0, "by_arrow", yaw=-math.pi / 2.0, alpha=-1.0)
    # the belt overhead, hung from the ceiling, and its chutes (its bags are a rig)
    by = -11.0
    for a, c in ((-52.0, 32.0),):
        slab(b, rect(a, c, -116.6, -112.8), by, 0.5, "#34343c")
        for z in (-117.0, -112.8):
            slab(b, rect(a, c, z, z + 0.4), by + 0.7, 1.4, "#e2722a")
        for x in range(-50, 33, 10):
            for z in (-117.6, -112.2):
                b.box([float(x), (by + top) / 2.0, z], [0.4, top - by, 0.4], GUNMETAL, material="metal", collide=False)
            b.box([float(x), by - 0.75, -114.7], [0.5, 0.5, 5.8], GUNMETAL, material="metal", collide=False)
    b.rig("boneyard_belt", -52.0, by, -114.7, x1=32.0)
    # the cage: unclaimed since 1974
    cx0, cx1, cz0, cz1 = 18.0, 36.0, -108.0, -92.0
    for a, c in ((cz0 + 0.8, -103.4), (-96.2, cz1 - 0.8)):
        slab(b, rect(cx0, cx0 + 0.4, a, c), y + 9.0, 9.0, "#aeb8c0", material="metal", alpha=0.4)
    slab(b, rect(cx0, cx0 + 0.4, -102.6, -97.0), top, top - y - 9.0, "#aeb8c0", material="metal", alpha=0.4)
    for z in (cz0, -103.4, -97.0, cz1 - 0.8):
        b.box([cx0 + 0.2, (y + top) / 2.0, z + 0.4], [0.8, top - y, 0.8], "#e2722a")
    _sign(b, cx0, y + 10.6, -99.8, 5.4, 1.8, "UNCLAIMED", "x-", "#e2722a", WHITE)
    for k in range(16):
        x = 25.5 + (k % 4) * 2.7
        z = -106.4 + (k // 4) * 1.7 if k < 8 else -96.4 + ((k - 8) // 4) * 1.9
        _case(b, x, y, z, 2.4, 1.6 + (k * 7 % 5) * 0.25, 1.3, CASES[k * 5 % len(CASES)])
        if k % 3 == 0:
            _case(b, x, y + 1.6 + (k * 7 % 5) * 0.25, z, 2.0, 1.1, 1.2, CASES[(k * 3 + 4) % len(CASES)])
    # a train of trolleys that nobody unhooked
    _tug(b, -44.0, y, -145.0, 3, rng)
    # lockers, a time clock, the calendar with the last day ringed
    for k in range(7):
        slab(b, rect(-54.0 + k * 2.4, -51.7 + k * 2.4, -94.0, -92.0), y + 7.6, 7.6, ("#2f6fb0", "#3f8fd8")[k % 2], material="metal")
    _sign(b, -30.0, y + 9.6, -92.0, 14.0, 2.6, "DAYS SINCE LAST LOST BAG: 0", "z-", "#17181f", "#ff6a4a")
    _sign(b, -56.0, y + 10.4, -126.0, 9.0, 2.4, "TO APRON", "x+", "#1f8f96", WHITE)
    _sign(b, 36.0, y + 11.9, -116.6, 5.4, 1.8, "ARROYO", "x-", "#1f8f96", WHITE)
    _sign(b, 0.0, -7.6, -150.0, 12.0, 1.7, "LOST PROPERTY", "z+", "#e2452f", WHITE)
    supply_ammo(b, 31.0, y, -101.4, facing="x-")
    supply_med(b, -53.4, y, -112.0, facing="x+")
    for x, z in ((-20.0, -120.6), (4.0, -141.0), (26.0, -113.0)):
        barrel_spot(b, x, y, z)


def _tug(b: Area, x: float, y: float, z: float, carts: int, rng: random.Random, step: float = 9.0) -> None:
    """A baggage tug and its trolleys, end to end along x."""
    slab(b, rect(x - 3.4, x + 3.4, z - 2.1, z + 2.1), y + 2.6, 2.0, "#f2b02e")
    slab(b, rect(x + 0.6, x + 3.4, z - 1.9, z + 1.9), y + 4.0, 1.4, "#e2a01e")
    b.box([x - 1.4, y + 3.6, z], [0.8, 2.0, 3.0], "#2c2a30")
    b.box([x + 3.46, y + 3.2, z], [0.12, 0.6, 2.8], "#fff3c4", material="neon", collide=False)
    for dx in (-2.2, 2.2):
        for dz in (-2.0, 2.0):
            b.cyl([x + dx, y + 0.8, z + dz], [1.6, 0.8, 1.6], RUBBER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for k in range(carts):
        cx = x - 8.6 - k * step
        slab(b, rect(cx - 3.4, cx + 3.4, z - 2.0, z + 2.0), y + 1.6, 0.6, "#5a6270", material="metal")
        for dx in (-2.4, 2.4):
            b.box([cx + dx, y + 0.5, z], [1.0, 1.0, 3.8], RUBBER)
        slab(b, rect(cx + 3.4, cx + step - 3.4 if k else x - 3.4, z - 0.2, z + 0.2), y + 1.3, 0.3, GUNMETAL, collide=False)
        at = -3.0
        while at < 1.6:
            w = rng.uniform(1.6, 2.5)
            h = rng.uniform(1.4, 2.4)
            _case(b, cx + at + w / 2.0, y + 1.6, z + rng.uniform(-0.3, 0.3), w, h, 2.8, rng.choice(CASES))
            at += w + 0.12


def _corridor(b: Area) -> None:
    """The long walk under the runway, on a moving pavement that has not
    been told the airport shut."""
    x0, x1, z0, z1 = CORRIDOR
    y = UNDER
    slab(b, rect(x0 - 2.0, x1 + 2.0, z0, z1), y, 2.0, "#cfd4d8", studs=True)
    for x in (x0 - 2.0, x1):
        slab(b, rect(x, x + 2.0, z0, z1), -6.0, 14.0, "#ece4d2")
    slab(b, rect(x0, x1, z0, z1), -6.0, 0.6, "#c9c4ba")
    n = 9
    for k in range(n):
        z = z0 + (z1 - z0) * (k + 0.5) / n
        c = ("#58d8ff", "#ff9a4a", "#ff5a9a")[k % 3]
        for s in (-1, 1):
            b.box([s * 7.6, y + 6.6, z], [0.8, 13.2, 1.6], "#8d939e", material="metal")
            b.box([s * 7.12, y + 6.6, z], [0.16, 12.4, 0.7], c, material="neon", collide=False)
        b.box([0.0, CEIL - 0.4, z], [14.4, 0.8, 1.6], "#8d939e", material="metal")
        b.box([0.0, CEIL - 0.88, z], [14.0, 0.16, 0.7], c, material="neon", collide=False)
    # the pavement: a belt each way, a rail down the middle
    slab(b, rect(0.6, 6.4, z0 + 4.0, z1 - 4.0), y + 0.3, 0.3, "#2c2e36")
    slab(b, rect(0.0, 0.6, z0 + 4.0, z1 - 4.0), y + 2.8, 2.8, "#3a3e48")
    slab(b, rect(-0.1, 0.7, z0 + 4.0, z1 - 4.0), y + 3.1, 0.3, "#ff9a4a")
    b.rig("boneyard_walkway", 3.5, y + 0.32, z0 + 4.0, z1=z1 - 4.0, w=5.4)
    lines = (("SEE THE WORLD", "#1f8f96", WHITE), ("YOU ARE HERE (SORRY)", "#e2452f", WHITE), ("FLY PAN-GALACTIC", "#1f2f86", "#ffd76a"),
             ("MIND THE GAP YEAR", "#f2b02e", "#2c2a30"), ("NOTHING TO DECLARE", "#3f9a5a", WHITE), ("HAVE YOU SEEN THIS BAG?", "#efe2c8", "#7a2a1a"))
    for k, (text, bg, fg) in enumerate(lines):
        z = z1 - 11.0 - k * 9.0
        s = -1 if k % 2 else 1
        _sign(b, s * 8.0, y + 6.4, z, 5.6, 3.8, text, "x-" if s > 0 else "x+", bg, fg)


def _silo_island(b: Area, rng: random.Random) -> None:
    """The bottom of the silo: black water, and the island all lost luggage
    drifts to in the end."""
    x0, x1, z0, z1 = SILO
    floor = PIT - 2.0
    b.box([7.0, PIT - 0.55, -246.0], [34.0, 0.5, 48.0], "#1f8f9a", material="glass", alpha=0.6, collide=False)
    cx, cz = 5.0, -243.0
    # the island: what is underneath, in tiers, and what is on top
    for (hw, hd, h0, h1) in ((10.0, 9.0, floor, PIT + 0.6), (7.4, 6.6, PIT + 0.6, PIT + 2.4), (4.6, 4.2, PIT + 2.4, PIT + 4.2)):
        u = cx - hw
        k = rng.randrange(9)
        while u < cx + hw - 0.1:
            w = min(cx + hw - u, rng.uniform(2.6, 4.4))
            v = cz - hd
            while v < cz + hd - 0.1:
                d = min(cz + hd - v, rng.uniform(2.2, 4.0))
                slab(b, rect(u + 0.04, u + w - 0.04, v + 0.04, v + d - 0.04), h1 + rng.uniform(-0.16, 0.16), h1 - h0, CASES[k % len(CASES)])
                k += rng.choice((1, 3, 4))
                v += d
            u += w
    for (dx, dz, h, w) in ((-1.6, 0.6, 4.2, 2.6), (1.4, -1.0, 4.2, 2.2), (6.0, 1.0, 2.4, 2.4), (-6.0, -3.0, 2.4, 2.2), (8.6, -6.0, 0.6, 2.2), (-8.4, 5.6, 0.6, 2.4)):
        _case(b, cx + dx, PIT + h + 0.1, cz + dz, w, 1.6, 1.3, CASES[int(abs(dx * 7)) % len(CASES)])
    # its flag, its palm (a prop blade or two), its message in a bottle
    b.box([cx, PIT + 8.0, cz + 2.4], [0.4, 7.6, 0.4], "#8a6a4a")
    b.rig("boneyard_islandflag", cx + 0.2, PIT + 10.4, cz + 2.4)
    # stepping stones out to it
    for (x, z, s) in ((-10.6, -243.0, 3.6), (-7.0, -245.0, 2.6)):
        slab(b, rect(x - s / 2.0, x + s / 2.0, z - s / 2.0, z + s / 2.0), PIT + 0.1, PIT + 0.1 - floor, "#8d939e")
    # lamps in the water, rings of light up the shaft
    for (x, z) in ((-10.0, -260.0), (20.0, -226.0), (20.0, -254.0), (-10.0, -228.0)):
        b.box([x, floor + 0.2, z], [2.2, 0.4, 2.2], "#7affea", material="neon", collide=False)
    for y, c in ((-31.0, "#22d8d0"), (-23.0, "#ff9a4a"), (-3.4, "#ff9a4a")):
        for (x, z, sx, sz) in ((0.0, z0 + 0.08, 46.0, 0.16), (x0 + 0.08, -246.0, 0.16, 46.0), (x1 - 0.08, -246.0, 0.16, 46.0)):
            b.box([x, y, z], [sx, 0.6, sz], c, material="neon", collide=False)
    b.box([0.0, -31.0, z1 - 0.08], [46.0, 0.6, 0.16], "#22d8d0", material="neon", collide=False)
    # numbers as tall as a bus, so that whoever is down here knows where
    # ---- the lid, stood up on its hinge at the edge of the world
    slab(b, rect(-25.0, 25.0, -278.6, -274.4), 48.0, 48.0, "#cbbfb2")
    for a, c in ((-25.0, -21.0), (21.0, 25.0)):
        slab(b, rect(a, c, -274.4, -273.6), 46.0, 46.0, "#a89e96")
    for k in range(10):
        a = -20.0 + k * 4.0
        slab(b, rect(a, a + 4.0, -274.4, -274.1), 47.0, 3.0, "#f2b02e" if k % 2 else "#2c2a30", collide=False)
        slab(b, rect(a, a + 4.0, -274.4, -274.1), 6.0, 3.0, "#2c2a30" if k % 2 else "#f2b02e", collide=False)
    _lettering(b, "13", 0.0, 25.0, -274.4, "z+", 24.0, "#e2452f", depth=0.5)
    supply_med(b, -21.0, PIT, -240.0, facing="x+")
    barrel_spot(b, 31.6, 0.0, -244.0)


# ============================================================ the airship shed
HANGAR = rect(112.0, 240.0, -48.0, 48.0)
ARCH = ((0.0, 30.0, 48.0), (30.0, 36.5, 45.0), (36.5, 42.0, 39.0), (42.0, 46.4, 30.0), (46.4, 50.0, 19.0))   # y, y, half-width
GANTRY = 22.0
SHOP = rect(124.0, 216.0, -82.0, -48.0)            # the riggers' workshop: the safe room
SHOP_TOP = 16.8
SHOP_ROOF = 18.0
SHED = "#f2dfb6"
RIB = "#c9502f"


def _hangar(b: Area, land: Land) -> None:
    """The airship shed: an arch in steps, big enough to keep weather in,
    its doors slid open on the sunset, and the Duchess hanging in the
    middle of it, not quite empty."""
    x0, x1, z0, z1 = HANGAR
    t = 2.4
    f = LEVEL
    land.lay(rect(x0, x1, z0, z1), f, "#d6cbb8")
    for sgn in (-1, 1):
        for k, (ya, yb, hw) in enumerate(ARCH):
            # each lift of the wall, and the shelf the next one stands on
            if k == 0 and sgn < 0:
                lifts = [(f, 10.4, [(140.0, 150.0, 0.0, 10.4), (190.0, 200.0, 0.0, 10.4)]), (10.4, GANTRY, []), (GANTRY, yb, [(196.0, 204.0, GANTRY - 1.0, yb)])]
            elif k == 0:
                lifts = [(f, yb, [(162.0, 176.0, 0.0, 12.4)])]
            else:
                lifts = [(ya, yb, [])]
            nxt = ARCH[k + 1][2] if k + 1 < len(ARCH) else 0.0
            for (p, q, hs) in lifts:
                holed_wall(b, "x", sgn * (hw - t / 2.0), t, x0, x1, p + (0.02 if p == ya and k else 0.0), q - (1.18 if q == yb and nxt else 0.0),
                           SHED if k % 2 == 0 else "#e8cf9c", hs)
            if nxt:
                a, c = sorted((sgn * hw, sgn * (nxt - t)))
                slab(b, rect(x0 + 0.15, x1 - 0.15, a, c), yb + 0.02, 1.2, "#8fb6b4", studs=True)
    slab(b, rect(x0 + 0.15, x1 - 0.15, -19.0, 19.0), 51.4, 1.4, "#8fb6b4", studs=True)
    # the ribs, and the purlins between them
    for i in range(9):
        x = x0 + 4.0 + i * 15.0
        for sgn in (-1, 1):
            for k, (ya, yb, hw) in enumerate(ARCH):
                if k == 0 and (145.0 < x < 193.0 if sgn > 0 else 193.0 < x < 208.0):
                    continue                     # (where the stair and the door in from the roof are)
                zz = sgn * (hw - t - 0.5)
                b.box([x, (max(ya, f) + yb) / 2.0 - (0.6 if k else 0.0), zz], [1.4, yb - max(ya, f) - (1.2 if k == 0 else 0.0), 1.0], RIB, material="metal")
                nxt = ARCH[k + 1][2] if k + 1 < len(ARCH) else 0.0
                a, c = sorted((sgn * (hw - t - 1.0), sgn * max(0.0, nxt - t - 1.0)))
                b.box([x, yb - 1.9, (a + c) / 2.0], [1.4, 1.4, c - a], RIB, material="metal")
    for sgn in (-1, 1):
        p, q = sorted((sgn * 48.0, sgn * 48.9))
        for i in range(9):
            x = x0 + 4.0 + i * 15.0
            foot = SHOP_ROOF + 0.9 if sgn < 0 and x < 219.0 else 0.0       # (the workshop is in the way below its roof)
            slab(b, rect(x - 1.0, x + 1.0, p, q), 28.6, 28.6 - foot, RIB)
            if i < 8 and not (sgn < 0 and 185.0 < x < 206.0):
                p2, q2 = sorted((sgn * 48.0, sgn * 48.16))
                slab(b, rect(x + 2.4, x + 12.6, p2, q2), 27.6, 2.6, "#7fc4c8", collide=False)
    _lettering(b, "THE DUCHESS", 188.0, 19.0, 48.0, "z+", 7.0, TOMATO, depth=0.5)
    # ---- the far end, lit gold by the open one
    for k, (ya, yb, hw) in enumerate(ARCH):
        holed_wall(b, "z", x1 - t / 2.0, t, -hw + t, hw - t, max(ya, f), yb, "#f8e6bd" if k % 2 == 0 else "#f2d79c",
                   [(-8.0, 8.0, 0.0, 12.4)] if k == 0 else ([(-30.0, -12.0, 31.4, 35.4), (-9.0, 9.0, 31.4, 35.4), (12.0, 30.0, 31.4, 35.4)] if k == 1 else ()), glass=True)
    _lettering(b, "SLOWLY", x1 - t, 21.0, 0.0, "x-", 6.0, TOMATO, depth=0.3)
    _lettering(b, "BUT SURELY", x1 - t, 15.6, 0.0, "x-", 3.0, TEAL, depth=0.3)
    # ---- the open end: jambs, a lintel in steps, the track the doors run on
    for k, (ya, yb, hw) in enumerate(ARCH):
        c = TOMATO
        if yb <= 39.0:
            for sgn in (-1, 1):
                a, e = sorted((sgn * 37.0, sgn * (hw - t)))
                if hw - t > 37.1:
                    slab(b, rect(x0, x0 + t, a, e), yb, yb - max(ya, f), c if k % 2 == 0 else "#f0a03a")
        else:
            slab(b, rect(x0, x0 + t, -hw + t, hw - t), yb, yb - (ya if ya > 40.0 else 41.0), c if k % 2 == 0 else "#f0a03a")
    slab(b, rect(x0 - 1.0, x0, -37.0, 37.0), 43.6, 2.6, YELLOW)
    _lettering(b, "HARROW AIRSHIP CO.", x0, 48.2, 0.0, "x-", 2.4, WHITE, depth=0.3)
    # the doors, each as big as a house, run back along the front
    for sgn, word in ((-1, "13"), (1, "14")):
        a, c = sorted((sgn * 49.0, sgn * 84.0))
        slab(b, rect(105.0, 107.0, a, c), 42.0, 41.4, "#f2dfb6")
        for k in range(5):
            u = a + 1.0 + k * (c - a - 2.0) / 4.0
            slab(b, rect(104.4, 105.0, u - 0.6, u + 0.6), 42.0, 41.4, RIB)
            slab(b, rect(107.0, 107.6, u - 0.6, u + 0.6), 42.0, 41.4, RIB)
        for y in (3.0, 20.0, 41.0):
            slab(b, rect(104.6, 105.0, a, c), y, 1.4, RIB)
            slab(b, rect(107.0, 107.4, a, c), y, 1.4, RIB)
        _lettering(b, word, 105.0, 30.0, (a + c) / 2.0, "x-", 14.0, TOMATO, depth=0.84)
        land.stand(rect(104.4, 107.6, a, c))
    slab(b, rect(108.4, 108.9, -61.8, 61.8), LEVEL + 0.04, 0.04, GUNMETAL, collide=False, material="metal")
    # ---- the gantries, either side of her, and the way across behind
    g = GANTRY
    steel = "#e0a83a"
    for sgn in (-1, 1):
        a, c = sorted((sgn * 30.0, sgn * 38.0))
        slab(b, rect(118.0, 234.0, a, c), g, 1.0, "#9fb0b4", studs=True, material="metal")
        for x in (120.0, 146.0, 172.0, 198.0, 224.0):
            for z in (30.8, 37.2):
                b.box([x, (f + g - 1.0) / 2.0, sgn * z], [1.0, g - 1.0 - f, 1.0], steel, material="metal")
            b.box([x, g - 1.4, sgn * 34.0], [0.8, 0.8, 5.4], steel, material="metal")
    slab(b, rect(226.0, 234.0, -30.0, 30.0), g, 1.0, "#9fb0b4", studs=True, material="metal")
    # rails: open where the stair, the workshop's roof and the crossing come in
    _rails(b, rect(118.0, 234.0, 30.0, 38.0), g, steel, 2.8, gaps={"z+": [(184.0, 192.0)], "z-": [(226.0, 234.0)]}, t=0.4)
    _rails(b, rect(118.0, 234.0, -38.0, -30.0), g, steel, 2.8, gaps={"z-": [(194.0, 206.0)], "z+": [(226.0, 234.0)]}, t=0.4)
    for x in (226.0, 233.6):
        slab(b, rect(x, x + 0.4, -30.0, 30.0), g + 2.8, 2.8, steel)
    # the stair up from the floor, along the north wall
    _stairs(b, "x", 150.0, 184.0, 38.6, 45.0, f, g, "#b8864a", lights="#ffcf7a")
    slab(b, rect(184.0, 192.0, 38.0, 45.0), g, 1.4, "#9fb0b4", studs=True, material="metal")
    _banister(b, "x", 150.0, 184.0, 38.1, 38.6, f, g, steel, below=1.8, pitch=4.8)
    # the way in from the workshop's roof
    slab(b, rect(194.0, 206.0, -45.6, -38.0), g, 1.4, "#9fb0b4", studs=True, material="metal")
    slab(b, rect(196.0, 204.0, -48.0, -45.6), g, 1.4, "#9fb0b4", studs=True, material="metal")
    for x in (194.0, 205.6):
        slab(b, rect(x, x + 0.4, -45.6, -38.0), g + 2.8, 2.8, steel)
    # ---- her gondola, on trestles: wicker, brass, a wheel
    _gondola(b)
    b.rig("boneyard_blimp", 171.0, 27.0, 0.0, floor=f)
    for (u0, u1, r) in ((126.0, 134.0, 6.0), (134.0, 142.0, 9.4), (142.0, 154.0, 12.2), (154.0, 186.0, 14.0), (186.0, 200.0, 12.6), (200.0, 210.0, 9.6), (210.0, 220.0, 5.6)):
        land.ghosts.append((rect(u0, u1, -r, r), 27.0 - r * 0.9, 27.0 + r * 0.9))
    b.rig("boneyard_sunbeams", x0, f, 0.0, w=74.0, h=41.0, d=120.0)
    # ---- the shed's floor: her footprint, the winches, ballast, spares
    for (r, c) in ((rect(122.0, 224.0, -17.4, -16.8), YELLOW), (rect(122.0, 224.0, 16.8, 17.4), YELLOW), (rect(122.0, 122.6, -16.8, 16.8), YELLOW), (rect(223.4, 224.0, -16.8, 16.8), YELLOW)):
        slab(b, r, f + 0.03, 0.03, c, collide=False)
    for x in range(118, 236, 12):
        slab(b, rect(float(x), x + 5.0, -0.4, 0.4), f + 0.03, 0.03, "#f6ead2", collide=False)
    for (x, z) in ((124.0, -22.0), (124.0, 22.0), (220.0, -22.0), (220.0, 22.0)):
        slab(b, rect(x - 2.4, x + 2.4, z - 1.8, z + 1.8), f + 1.6, 1.6, "#4f6d7a", material="metal")
        b.box([x, f + 2.6, z], [1.6, 2.0, 3.0], "#e0a83a", material="metal")
    for (x, z, n) in ((134.0, -40.0, 3), (214.0, 26.0, 4), (150.0, -24.0, 3)):
        for i in range(n):
            for j in range(2 - i // 3):
                b.box([x + i * 2.7 + j * 0.8, f + 0.8 + j * 1.5, z + j * 0.6], [2.5, 1.5, 3.4], "#c9a878")
    # rolls of envelope cloth, a spare propeller taller than the door
    for k, c in enumerate((TOMATO, "#f8e6bd", TOMATO, TEAL)):
        b.cyl([204.0 + k * 3.2, f + 1.4, -41.0], [2.8, 9.0, 2.8], c, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        slab(b, rect(202.8 + k * 3.2, 205.2 + k * 3.2, -45.0, -37.0), f + 2.2, 2.2, c)
    b.box([232.0, f + 7.0, 22.0], [0.9, 13.0, 2.0], "#8a5a30")
    b.box([232.0, f + 7.0, 22.0], [1.6, 2.4, 2.8], "#e0a83a", material="metal")
    b.box([232.6, f + 7.0, 22.0], [0.8, 9.0, 1.2], "#a87040")
    for (x, z, s) in ((136.0, 40.0, 5.0), (141.6, 41.0, 4.0), (136.6, 34.4, 3.6), (228.0, -14.0, 4.6), (228.0, -8.6, 3.8), (210.0, 41.0, 4.4)):
        crate(b, x, f, z, s, WOOD_LIGHT)
    crate(b, 136.6, f + 5.0, 40.4, 3.2, WOOD)
    for (x, z) in ((128.0, 30.0), (152.0, -40.0), (222.0, -34.0)):
        barrel_spot(b, x, f, z)


def _gondola(b: Area) -> None:
    """The Duchess's gondola: a railway carriage nobody laid rails for."""
    f, y = LEVEL, 3.2
    x0, x1, hz = 154.0, 186.0, 5.6
    hull, trim, wood = "#1f8f96", "#e0a83a", "#a8743e"
    slab(b, rect(x0, x1, -hz, hz), y, 0.6, wood, studs=True)
    slab(b, rect(x0 + 2.0, x1 - 2.0, -hz + 1.2, hz - 1.2), y - 0.6, 1.0, hull)
    for x in (x0 + 5.0, x1 - 5.0):
        for z in (-3.4, 3.4):
            slab(b, rect(x - 0.7, x + 0.7, z - 0.7, z + 0.7), y - 1.6, y - 1.6 - f, WOOD_DARK)
    door = (166.4, 174.0)
    for sgn in (-1, 1):
        at = sgn * (hz - 0.3)
        holed_wall(b, "x", at, 0.6, x0, x1, y, y + 9.0, hull, [(door[0], door[1], 0.0, y + 8.6)] +
                   [(a, a + 3.6, y + 3.4, y + 7.4) for a in (155.4, 160.6, 176.4, 181.0)])
        for a, c in _cut(x0, x1, [(door[0] - 0.4, door[1] + 0.4)]):
            p, q = sorted((sgn * hz, sgn * (hz + 0.12)))
            slab(b, rect(a, c, p, q), y + 2.8, 0.5, trim, collide=False)
        # two steps up to it
        for k in range(1):
            a, c = sorted((sgn * hz, sgn * (hz + 3.0)))
            slab(b, rect(door[0], door[1], a, c), f + 1.4, 1.4, wood, studs=True)
    for x in (x0, x1 - 0.6):
        holed_wall(b, "z", x + 0.3, 0.6, -hz + 0.6, hz - 0.6, y, y + 9.0, hull, [(-3.8, -0.4, y + 3.4, y + 7.8), (0.4, 3.8, y + 3.4, y + 7.8)])
    slab(b, rect(x0 - 0.6, x1 + 0.6, -hz - 0.6, hz + 0.6), y + 9.8, 0.8, "#f2dfb6")
    # inside: benches in wicker, a brass lamp or two, the wheel, the gramophone
    for (a, c, z) in ((155.0, 164.0, 4.0), (176.6, 182.0, 4.0), (176.6, 184.0, -4.0)):
        slab(b, rect(a, c, z - 0.9, z + 0.9), y + 1.6, 1.6, "#d8b070")
        p, q = sorted((z + math.copysign(0.9, z) * 0.35, z + math.copysign(0.9, z)))
        slab(b, rect(a, c, p, q), y + 3.4, 1.8, "#c89850")
    b.box([156.0, y + 1.6, -1.0], [0.7, 3.2, 0.7], trim, material="metal")
    b.cyl([156.5, y + 3.6, -1.0], [3.0, 0.3, 3.0], trim, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    slab(b, rect(159.6, 162.0, -4.8, -2.8), y + 2.8, 2.8, WOOD_DARK)
    strip_light(b, 170.0, 0.0, y + 9.0, 24.0, "x", "#ffd9a0", 1.0)
    _sign(b, 180.0, y + 1.5, hz, 8.0, 1.4, "THE DUCHESS", "z+", hull, "#ffe6a0")
    _sign(b, 160.0, y + 1.5, -hz, 8.0, 1.4, "THE DUCHESS", "z-", hull, "#ffe6a0")
    # struts up to the envelope
    for x in (158.0, 170.0, 182.0):
        for z in (-3.6, 3.6):
            b.box([x, y + 11.4, z], [0.5, 3.4, 0.5], trim, collide=False, material="metal")


def _workshop(b: Area, land: Land) -> None:
    """The riggers' workshop, against the south side of the shed: where the
    airpark keeps its needles, its helium and its nerve.  Everybody starts
    here."""
    x0, x1, z0, z1 = SHOP
    f, top = LEVEL, SHOP_TOP
    t = 2.0
    land.lay(SHOP, f, "#cdb48c", lit=False, studs=False)
    wall_c, low = "#3f8f96", "#2f6f78"
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, f, top, wall_c, [(164.0, 180.0, 0.0, 12.4), (131.0, 141.0, 5.0, 11.0), (186.0, 196.0, 5.0, 11.0), (200.0, 210.0, 5.0, 11.0)], glass=True)
    holed_wall(b, "z", x0 + t / 2.0, t, z0, z1, f, top, wall_c, [(-72.0, -58.0, 5.0, 11.0)], glass=True)
    holed_wall(b, "z", x1 - t / 2.0, t, z0, z1, f, top, wall_c, [(-73.0, -64.0, 0.0, 11.0)])
    # inside the walls are planks, painted cream above the rail
    for a, c in _cut(x0 + t, x1 - t, [(163.4, 180.6)]):
        slab(b, rect(a, c, z0 + t, z0 + t + 0.14), 4.6, 4.2, WOOD_LIGHT, collide=False)
    slab(b, rect(x0 + t, x0 + t + 0.14, z0 + t + 0.14, z1), 4.6, 4.2, WOOD_LIGHT, collide=False)
    # ---- the roof, with the stair coming up through it
    hole = rect(140.6, 162.0, -80.0, -73.2)
    for r in carve(SHOP, [hole]):
        slab(b, r, SHOP_ROOF, SHOP_ROOF - top, "#d8c49a", studs=True)
    flight(b, "x", 133.6, 162.0, -80.0, -73.4, f, SHOP_ROOF, "#c98a4a", rise=1.5, fill=f, lights="#ffcf7a")
    _rails(b, rect(140.0, 162.0, -80.6, -72.6), SHOP_ROOF, "#e0a83a", 2.6, sides=("x-", "z+"), t=0.6)
    _rails(b, rect(x0, x1, z0, z1), SHOP_ROOF, SHED, 2.2, gaps={"z-": [(166.0, 178.0)], "z+": [(x0 + 1.2, x1 - 1.2)]}, t=1.2)
    slab(b, rect(166.0, 178.0, z0, z0 + 1.2), SHOP_ROOF + 0.9, 0.9, SHED)
    for k in range(3):
        slab(b, rect(196.0, 204.0, -54.0 + k * 2.0, -48.0), SHOP_ROOF + 4.0 / 3.0 * (k + 1), 4.0 / 3.0, "#c98a4a", studs=True)
    # the eave: a flap off something bigger, over the big door
    slab(b, rect(160.0, 184.0, z0 - 6.0, z0), 14.2, 0.9, ALU, material="metal", studs=True)
    slab(b, rect(160.0, 184.0, z0 - 6.6, z0 - 6.0), 14.0, 1.2, TOMATO)
    for x in (161.0, 183.0):
        b.box([x, 13.4 / 2.0, z0 - 5.0], [0.9, 13.4 - 0.4 + 0.3, 0.9], RIB, material="metal")
    _sign(b, 172.0, SHOP_ROOF + 4.4, z0 - 0.2, 26.0, 4.4, "RIGGERS WORKSHOP", "z-", TOMATO, "#fff2d0", solid=True, depth=0.6)
    for x in (161.0, 183.0):
        b.box([x, SHOP_ROOF + 2.4, z0 + 0.4], [0.7, 4.8, 0.7], GUNMETAL, material="metal")
    # ---- light: a lamp over every bench
    for x in (136.0, 158.0, 180.0, 202.0):
        strip_light(b, x, -58.0, top, 14.0, "x", "#ffe2a8")
        if x > 150.0:
            strip_light(b, x + 8.0, -69.0, top, 14.0, "x", "#ffe2a8")
    # ---- the pads
    for i in range(8):
        for j, z in enumerate((-56.0, -66.4)):
            x = 134.0 + i * 10.0
            deploy_pad(b, x, z, f, TOMATO if (i + j) % 2 else TEAL, 5.0)
            b.safe_spawn(x, f, z, 0.0 if j else math.pi)
    # ---- the long bench: a vice, tins, the board with an outline for every tool
    slab(b, rect(154.0, 186.0, -51.4, -48.4), f + 3.4, 0.5, WOOD)
    for x in (155.0, 163.0, 171.0, 179.0, 185.0):
        slab(b, rect(x - 0.4, x + 0.4, -51.2, -48.6), f + 2.9, 2.9, WOOD_DARK)
    slab(b, rect(154.0, 186.0, -48.16, -48.0), f + 10.0, 5.4, "#e8cf9c", collide=False)
    for k in range(12):
        c = ("#c8412f", "#5a6270", "#2f6fb0", "#e0a83a")[k % 4]
        b.box([156.0 + k * 2.6, f + 7.4 + (k % 3) * 0.5, -48.24], [0.5, 2.4 + (k * 5 % 3) * 0.6, 0.2], c, collide=False)
        if k % 2:
            b.box([156.0 + k * 2.6, f + 8.8, -48.24], [1.6, 0.6, 0.2], c, collide=False)
    for k in range(5):
        b.box([160.0 + k * 5.4, f + 4.1, -49.6], [1.4, 1.4, 1.4], CASES[(k * 3) % len(CASES)])
    # ---- the sewing tables: an acre of red and cream going under the needle
    slab(b, rect(184.0, 212.0, -79.6, -75.6), f + 3.2, 0.5, WOOD_LIGHT)
    for x in (185.0, 198.0, 211.0):
        slab(b, rect(x - 0.4, x + 0.4, -79.2, -76.0), f + 2.7, 2.7, WOOD_DARK)
    for k in range(6):
        slab(b, rect(185.0 + k * 3.8, 188.8 + k * 3.8, -79.0, -75.2), f + 3.4 + (k % 2) * 0.14, 0.2 + (k % 2) * 0.14, TOMATO if k % 2 else "#f8e6bd", collide=False)
    slab(b, rect(192.0, 206.0, -75.2, -74.6), f + 3.4, 3.0, "#f8e6bd")
    for x in (189.0, 206.0):
        b.box([x, f + 4.4, -77.4], [2.6, 1.6, 1.2], "#22242c")
        b.box([x + 1.0, f + 5.4, -77.4], [0.8, 1.2, 1.0], "#22242c")
    # ---- helium, in a rack; the stove; the noticeboard; first aid; ammunition
    for k in range(6):
        b.cyl([127.6, f + 3.4, -70.6 + k * 2.2], [1.9, 6.8, 1.9], ("#e0a83a", "#5fb0b8")[k % 2], material="metal")
        b.box([127.6, f + 7.1, -70.6 + k * 2.2], [0.8, 0.7, 0.8], GUNMETAL, material="metal")
    slab(b, rect(126.2, 129.0, -72.0, -58.4), f + 1.0, 1.0, WOOD_DARK)
    _sign(b, x0 + t, f + 13.0, -65.0, 10.0, 2.4, "LIGHTER THAN AIR", "x+", TEAL, WHITE)
    _sign(b, x1 - t, f + 13.4, -57.0, 12.0, 2.6, "TIE EVERYTHING DOWN", "x-", TOMATO, WHITE)
    slab(b, rect(209.6, 213.6, -53.4, -49.0), f + 5.0, 5.0, "#2c2e36")
    b.box([211.6, 11.2, -51.2], [1.2, 11.2, 1.2], "#2c2e36")
    b.box([209.54, f + 2.0, -51.2], [0.12, 1.2, 2.4], "#ff8a2a", material="neon", collide=False)
    supply_ammo(b, 134.0, f, -50.6, facing="z-")
    supply_med(b, 203.6, f, -49.6, facing="z-")
    supply_ammo(b, 208.0, SHOP_ROOF, -76.0, facing="z+")


# ================================================================ the crossings
def _wing_bridge(b: Area, land: Land) -> None:
    """Window Street goes over the arroyo on a jumbo's port wing, laid flat
    root to tip.  It says NO STEP on it forty times."""
    n = 6
    x0, x1 = 49.0, 87.0
    w = (x1 - x0) / n
    land.stand(rect(x0, 54.0, -10.0, 10.0), TOWN)
    land.stand(rect(84.0, x1, -9.0, 9.0))
    for i in range(n):
        a, c = x0 + i * w, x0 + (i + 1) * w
        top = TOWN + 0.4 - i * 0.5
        half = 9.6 - i * 0.42
        t = 2.2 - i * 0.14
        shift = 0.5 * i - 1.2
        base = max(top - t, TOWN if c <= 54.01 else -99.0)
        slab(b, rect(a, c, -half + shift, half + shift), top, top - base if base > -90 else t, ALU if i % 2 else "#bcc3cd", studs=True, material="metal")
        slab(b, rect(a, c, half + shift, half + shift + 1.0), top - 0.14, t * 0.8, CHROME, material="metal")
        slab(b, rect(a, c, -half + shift - 1.6, -half + shift), top - 0.1, t * 0.6, ALU_DARK, material="metal")
        slab(b, rect(a, c, shift - 0.7, shift + 0.7), top + 0.03, 0.03, "#f28a1c", collide=False)
        _floor_art(b, (a + c) / 2.0, top, shift + 5.4, 4.6, 1.5, sign_decal("NO STEP", "#c4cad4", "#c8302a", 3.0), yaw=math.pi if i % 2 else 0.0)
        _floor_art(b, (a + c) / 2.0, top, shift - 5.4, 4.6, 1.5, sign_decal("NO STEP", "#c4cad4", "#c8302a", 3.0), yaw=0.0 if i % 2 else math.pi)
        if 0 < i:
            for sgn in (-1, 1):       # the spoilers, up: something to put your back to
                q = half - 0.5
                p, r = sorted((shift + sgn * q, shift + sgn * (q - 0.5)))
                slab(b, rect(a + 0.6, c - 1.6, p, r), top + 2.0, 2.0, TOMATO if i % 2 else WHITE)
    # what holds it up: two sets of main gear, standing in the bed
    for x, top in ((63.0, 0.9), (76.0, -0.4)):
        for z in (-4.6, 4.6):
            b.box([x, (BED + top) / 2.0, z], [1.8, top - BED, 1.8], CHROME, material="metal")
            slab(b, rect(x - 2.6, x + 2.6, z - 1.7, z + 1.7), BED + 3.4, 3.4, RUBBER)
            for dz in (-1.8, 1.8):
                b.cyl([x, BED + 2.2, z + dz], [4.4, 1.2, 4.4], RUBBER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # the tip fence, for a gate, and its light still going
    for sgn in (-1, 1):
        z = 1.3 + sgn * 8.4
        slab(b, rect(x1 - 1.0, x1, z - 0.8, z + 0.8), 9.0, 8.6, "#f28a1c")
        b.box([x1 - 0.5, 9.5, z], [0.7, 1.0, 0.7], "#3aff7a" if sgn > 0 else "#ff4a3a", material="neon")


def _engine_bridge(b: Area, land: Land) -> None:
    """The road out goes over it inside two engines, end to end, with the
    works taken out."""
    z0, z1 = -103.6, -92.4
    for (a, c, top) in ((56.0, 68.0, TOWN + 0.05), (68.0, 82.0, 1.9), (82.0, 98.0, 0.8)):
        slab(b, rect(a, c, z0, z1), top, 1.6, "#6d7682", studs=True, material="metal")
    land.stand(rect(56.0, 62.0, z0 - 2.0, z1 + 2.0), TOWN)
    land.stand(rect(94.0, 98.0, z0 - 2.0, z1 + 2.0))
    for (a, c, y, skin, band) in ((60.0, 78.0, 0.3, WHITE, "#d8262e"), (80.0, 97.0, -0.8, "#2b41b0", "#f2c83a")):
        top = y + 13.6
        for sgn in (-1, 1):
            zz = -98.0 + sgn * 5.6
            p, q = sorted((zz, zz + sgn * 1.8))
            slab(b, rect(a, c, p, q), top - 2.6, top - 2.6 - y, skin)
            p, q = sorted((zz + sgn * 1.8, zz + sgn * 2.8))
            slab(b, rect(a + 1.6, c - 1.0, p, q), top - 4.6, top - 6.6 - y, _shade(skin, -0.07))
            p, q = sorted((zz + sgn * 1.8, zz + sgn * 1.92))
            p2, q2 = sorted((zz - sgn * 1.4, zz + sgn * 0.8))
            slab(b, rect(a, c, p2, q2), top - 1.0, 1.6, skin)
            for (x, col) in ((a - 0.9, CHROME), (c, "#aeb6c0")):
                p3, q3 = sorted((zz - sgn * 0.3, zz + sgn * 2.2))
                slab(b, rect(x, x + 0.9, p3, q3), top - 2.2, top - 2.2 - y, col, material="metal")
        slab(b, rect(a, c, -102.4, -93.6), top + 0.4, 1.4, skin)
        slab(b, rect(a + 1.4, c - 1.0, -100.6, -95.4), top + 1.4, 1.0, _shade(skin, -0.07))
        for x, col in ((a - 0.9, CHROME), (c, "#aeb6c0")):
            slab(b, rect(x, x + 0.9, -103.4, -92.6), top + 0.8, 3.0, col, material="metal")
        for k in range(3):                # rings of light, where the blades were
            x = a + 3.0 + k * (c - a - 6.0) / 2.0
            for sgn in (-1, 1):
                p, q = sorted((-98.0 + sgn * 5.46, -98.0 + sgn * 5.6))
                slab(b, rect(x - 0.3, x + 0.3, p, q), top - 2.7, top - 4.6 - max(y, 1.0), "#ff9a4a" if skin == WHITE else "#58d8ff", material="neon", collide=False)
            slab(b, rect(x - 0.3, x + 0.3, -102.2, -93.8), top - 1.0, 0.14, "#ff9a4a" if skin == WHITE else "#58d8ff", material="neon", collide=False)
        slab(b, rect(a + 5.0, a + 7.4, -98.0 - 7.46, -98.0 - 7.4), top - 2.8, top - 5.0 - y, band, collide=False)
        slab(b, rect(a + 5.0, a + 7.4, -98.0 + 7.4, -98.0 + 7.46), top - 2.8, top - 5.0 - y, band, collide=False)
    for x in (70.0, 86.0):
        for z in (-102.0, -94.0):
            b.box([x, (BED + 0.0) / 2.0, z], [2.0, -BED, 2.0], CONCRETE_D)
    _sign(b, 59.1, 11.6, -98.0, 9.0, 1.6, "THIS WAY TO EVERYWHERE ELSE", "x-", "#17181f", "#ffd24e", depth=0.16)


# ============================================================ Final Approach
HOUSE = TOWN + 1.2            # the floor of a fuselage somebody lives in
ROOFTOP = HOUSE + 12.6        # and its roof
BLACK_BOX = rect(-50.0, -16.0, -44.0, -12.0)
MEDIC = Livery("MAYDAY MEDICAL", "#fbf7ee", "#e8443a", "#fbf7ee", ["#e8443a"], "by_cross", "#e8443a", "#4fb8a8", "#4fb8a8")
RAFT = Livery("THE RAFT SHACK", "#ffd23e", "#f2701f", "#ffe07e", ["#f2701f"], "by_sunny", "#e2452f", "#1aa7b4", "#1aa7b4")
DINER = Livery("MILE HIGH DINER", "#dfe5ea", "#e2314a", "#dfe5ea", ["#e2314a"], "by_fiesta", "#e2314a", "#e2314a", "#35c4b8")


def _hull(b: Area, land: Land, x: float, z: float, nose: str, length: float, lv: Livery, left=(), right=(), ends=(None, None),
          f: float = HOUSE, ground: float = TOWN, **kw) -> Craft:
    """A length of somebody's airliner with the wheels off, set down on a
    street and lived in: doors where it had them and where it did not."""
    c = Craft(b, x, z, nose)
    hw = kw.pop("hw", 10.0)
    inside = kw.pop("inside", "#efe2cc")
    _tube(c, -length, 0.0, f, lv, hw, left=left, right=right, belly=False, **kw)
    c.box(-length + 0.6, -0.6, -hw + 0.9, hw - 0.9, ground, f - 0.4, ALU_DARK, material="metal")
    for u, d in ((-length, ends[0]), (-0.8, ends[1])):
        _bulkhead(c, u, f, hw, inside, door=d, head=8.7)
        # the cut end: a painted rim, so it reads as sawn through
        out = -0.12 if u < -1.0 else 0.8
        for sgn in (-1, 1):
            a, e = sorted((sgn * (hw - 1.1), sgn * (hw + 0.14)))
            c.box(u + out, u + out + 0.12, a, e, f - 0.4, f + 9.6, lv.band, collide=False)
        for a, e, q0, q1 in ((-hw + 0.7, hw - 0.7, f + 9.6, f + 10.4), (-hw + 2.6, hw - 2.6, f + 10.4, f + 12.7)):
            c.box(u + out, u + out + 0.12, a, e, q0, q1, lv.band, collide=False)
        if d:
            for a, e, q0, q1 in ((d[0] - 0.6, d[0], f, f + 9.3), (d[1], d[1] + 0.6, f, f + 9.3), (d[0], d[1], f + 8.7, f + 9.3)):
                c.box(u + (-0.14 if u < -1.0 else 0.8), u + (0.0 if u < -1.0 else 0.94), a, e, q0, q1, YELLOW, collide=False)
            a, e = sorted((u, u + (-0.5 if u < -1.0 else 1.3)))
    if ground == TOWN:
        land.stand(c.rect(-length - 0.2, 0.2, -hw, hw), TOWN)
    return c


def _awning(c: Craft, u0: float, u1: float, v: float, y: float, reach: float, colours: Sequence[str]) -> None:
    """A striped awning over a shop's windows, falling in three steps."""
    out = math.copysign(1.0, v)
    n = max(2, int(round((u1 - u0) / 3.0)))
    w = (u1 - u0) / n
    for i in range(n):
        for k in range(3):
            a, e = sorted((v + out * reach * k / 3.0, v + out * reach * (k + 1) / 3.0))
            c.box(u0 + w * i, u0 + w * (i + 1), a, e, y - 0.55 * (k + 1), y - 0.55 * k, colours[i % len(colours)], collide=False)


def _gable(b: Area, x: float, z: float, f: float, word: str, sky: str, ink: str) -> None:
    """The cut end of a house on the arroyo, painted for whoever is coming
    over the bridge: a sun going down, and half of the town's name."""
    rows = ((0.0, 2.2, "#c8452f", 18.0), (2.2, 4.0, "#e8702a", 18.0), (4.0, 5.6, "#f7a23a", 18.0), (5.6, 8.9, sky, 18.0))
    for y0, y1, c, w in rows:
        slab(b, rect(x, x + 0.16, z - w / 2.0, z + w / 2.0), f + y1, y1 - y0, c)
    for k, (w, y0, y1) in enumerate(((11.0, 1.2, 2.6), (10.0, 2.6, 4.0), (8.0, 4.0, 5.0), (5.0, 5.0, 5.8))):
        slab(b, rect(x + 0.16, x + 0.26, z - w / 2.0, z + w / 2.0), f + y1, y1 - y0, ("#ffdf7a", "#ffe89a", "#fff0b4", "#fff6cc")[k])
    _lettering(b, word, x + 0.26, f + 6.9, z, "x+", 2.0 if len(word) > 6 else 2.6, ink, depth=0.14)


def _streets(b: Area, land: Land) -> None:
    """Window Street and Aisle Street, paved in flattened wing skin."""
    tints = ("#c3cad4", "#d2c9ba", "#b4bdc8", "#cfd5dc", "#c9bfae")
    k = 0
    for i in range(8):
        for j in range(2):
            x = -54.0 + i * 12.875
            land.lay(rect(x, x + 12.875, -8.0 + j * 8.0, j * 8.0), TOWN + 0.14, tints[(i * 2 + j * 3) % 5], base=TOWN, material="metal")
    for (z0, z1) in ((8.0, 94.0), (-84.0, -8.0)):
        n = int(round((z1 - z0) / 12.0))
        for i in range(n):
            for j in range(2):
                a, c = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
                land.lay(rect(-7.0 + j * 7.0, j * 7.0, a, c), TOWN + 0.14, tints[(i * 3 + j * 2 + 1) % 5], base=TOWN, material="metal")
    y = TOWN + 0.17
    for i in range(12):
        x = -50.0 + i * 8.4
        if abs(x + 2.2) > 9.0:
            slab(b, rect(x, x + 4.4, -0.35, 0.35), y, 0.03, "#f6b82a", collide=False)
    # pavements: duckboards along the shop fronts
    for r in (rect(-52.0, -9.0, 8.0, 11.8), rect(9.0, 48.0, 8.0, 11.8), rect(9.0, 48.0, -11.8, -8.0), rect(-52.0, -9.0, -11.8, -8.0)):
        land.lay(r, TOWN + 0.5, "#c49a62", base=TOWN)
        for i in range(int((r[1] - r[0]) // 3.0)):
            slab(b, rect(r[0] + i * 3.0 + 2.8, r[0] + i * 3.0 + 3.0, r[2], r[3]), TOWN + 0.52, 0.02, "#8f6a3c", collide=False)
    # NOSE, TAIL and the time to both, at the crossing
    b.box([10.0, TOWN + 6.4, 9.6], [1.0, 12.8, 1.0], CHROME, material="metal")
    b.box([10.0, TOWN + 1.0, 9.6], [2.4, 2.0, 2.4], TOMATO)
    _sign(b, 10.0, TOWN + 11.4, 9.1, 7.0, 1.7, "WINDOW ST", "z-", "#1f8f96", WHITE, depth=0.2)
    _sign(b, 9.5, TOWN + 9.4, 9.6, 7.0, 1.7, "AISLE ST", "x-", "#e2452f", WHITE, depth=0.2)
    b.box([47.0, ROOFTOP + 5.0, 29.0], [0.8, 10.0, 0.8], CHROME, material="metal")
    b.rig("boneyard_vane", 47.0, ROOFTOP + 10.4, 29.0)
    # lights strung over the streets, corner to corner
    y = ROOFTOP - 1.6
    runs = [[(-50.0 + k * 9.0, y, 12.0 - 0.0), (-41.0 + k * 9.0, y, 12.0)] for k in range(4)] + [[(14.0 + k * 9.0, y, 12.0), (23.0 + k * 9.0, y, 12.0)] for k in range(4)]
    runs += [[(14.0 + k * 9.0, y, -12.0), (23.0 + k * 9.0, y, -12.0)] for k in range(4)] + [[(-12.0, y, 28.0), (12.0, y, 28.0)], [(-12.0, y, 78.0), (12.0, y, 83.6)], [(-12.0, y, -54.0), (12.0, y, -55.0)]]
    b.rig("boneyard_bulbs", 0.0, y, 0.0, runs_path=[p for r in runs for p in r])


def _diner(b: Area, land: Land) -> None:
    """The Mile High Diner: chrome, checks and cherry red, open all night
    whether anybody comes or not."""
    lv, f = DINER, HOUSE
    c = _hull(b, land, -12.0, 22.0, "x+", 38.0, lv, left=[(-13.0, -5.2)], right=[(-23.0, -15.2)], ends=(None, (-3.9, 3.9)), pane=4.2, pitch=6.4,
              floor="#f4efe4", leaves=False, roof=())
    # black and white, all the way down
    for i in range(12):
        for j in range(6):
            if (i + j) % 2:
                c.box(-37.0 + i * 3.0, -34.0 + i * 3.0, -9.0 + j * 3.0, -6.0 + j * 3.0, f, f + 0.03, "#26242c", collide=False)
    # the counter, its stools, the back bar
    c.box(-36.4, -15.4, 2.6, 5.0, f, f + 3.4, "#e2314a")
    c.box(-36.8, -15.0, 2.2, 5.2, f + 3.4, f + 3.9, CHROME, material="metal")
    c.box(-36.4, -15.4, 2.46, 2.6, f + 1.0, f + 1.5, CHROME, collide=False, material="metal")
    for k in range(7):
        x, z = c.at(-34.8 + k * 3.0, 0.6)
        b.cyl([x, f + 1.2, z], [0.6, 2.4, 0.6], CHROME, material="metal")
        b.cyl([x, f + 2.6, z], [2.0, 0.5, 2.0], "#35c4b8")
    c.box(-36.4, -15.4, 7.9, 9.1, f, f + 3.6, "#dfe5ea", material="metal")
    c.box(-29.0, -24.0, 7.7, 9.0, f + 3.6, f + 5.4, "#7a828c", material="metal")
    for k in range(9):
        c.box(-23.0 + k * 0.84, -22.5 + k * 0.84, 8.2, 8.7, f + 3.6, f + 4.6 + (k % 3) * 0.3, CASES[k], collide=False)
    c.box(-36.0, -30.4, 7.8, 9.0, f + 3.6, f + 6.6, "#35c4b8")
    c.box(-35.6, -30.8, 7.68, 7.8, f + 4.0, f + 6.2, "#ffe9b0", material="neon", collide=False)
    # booths in the windows
    for u, pair_ in ((-36.0, True), (-27.8, False)):
        c.box(u - 0.6, u + 1.2, -9.0, -4.2, f, f + 1.7, "#e2314a")
        c.box(u - 1.0, u - 0.6, -9.0, -4.2, f, f + 4.2, "#c4263c")
        if pair_:
            c.box(u + 5.0, u + 6.8, -9.0, -4.2, f, f + 1.7, "#e2314a")
        c.box(u + 1.9, u + 4.3, -9.0, -4.6, f + 2.6, f + 3.0, "#f7f3ea")
        c.box(u + 2.8, u + 3.4, -7.4, -6.8, f, f + 2.6, CHROME, material="metal")
        c.box(u + 2.4, u + 2.9, -6.0, -5.5, f + 3.0, f + 3.7, "#e2314a", collide=False)
        c.box(u + 3.2, u + 3.7, -6.0, -5.5, f + 3.0, f + 3.7, "#f2c83a", collide=False)
    # the jukebox (its lights are a rig), the pie, the specials
    c.box(-13.6, -10.4, -8.9, -6.9, f, f + 5.6, "#5a2a1a")
    x, z = c.at(-12.0, -6.84)
    b.rig("boneyard_jukebox", x, f + 3.2, z, 0.0)
    _sign(b, -31.0, f + 8.0, 31.1, 12.0, 2.2, "PIE 25c  SKY FREE", "z-", "#26242c", "#fff0cc")
    _sign(b, -12.8, f + 7.4, 16.6, 5.4, 2.8, "NO PEANUTS LEFT", "x-", "#f2c83a", "#26242c")
    strip_light(b, -31.0, 22.0, f + 11.4, 30.0, "x", "#fff0d0")
    # out front: the name in tubes, the arrow (a rig), the awning
    _awning(c, -37.4, -24.0, -10.0, f + 9.4, 3.4, ("#e2314a", "#f7f3ea"))
    c.box(-34.0, -4.0, -8.0, -7.4, ROOFTOP, ROOFTOP + 6.2, "#26242c")
    for u in (-33.0, -19.0, -5.0):
        c.box(u - 0.4, u + 0.4, -7.4, -4.0, ROOFTOP, ROOFTOP + 5.0, GUNMETAL, material="metal")
    x, z = c.at(-19.0, -8.0)
    b.rig("boneyard_neon", x, ROOFTOP + 3.2, z, math.pi, word="MILE HIGH DINER", w=28.0, h=4.6, c="#ff4a6a", c2="#4af0e0", big=1)
    supply_med(b, *_xyz(c, -2.6, 7.6, f), facing="z-")
    # ---- the stair to the roof, round the back, and the terrace up there
    flight(b, "x", -48.0, -24.0, 32.4, 39.0, TOWN, ROOFTOP, "#c98a4a", rise=1.55, fill=TOWN, lights="#ffcf7a")
    slab(b, rect(-24.0, -16.0, 29.4, 39.0), ROOFTOP, 0.8, "#c98a4a", studs=True)
    for x in (-23.4, -16.6):
        b.box([x, (TOWN + ROOFTOP - 0.8) / 2.0, 38.4], [0.9, ROOFTOP - 0.8 - TOWN, 0.9], WOOD_DARK)
    slab(b, rect(-24.0, -16.0, 38.6, 39.0), ROOFTOP + 2.8, 2.8, "#c98a4a")
    slab(b, rect(-16.4, -16.0, 32.0, 38.6), ROOFTOP + 2.8, 2.8, "#c98a4a")
    land.stand(rect(-48.0, -16.0, 32.0, 39.0), TOWN)
    for (u, v) in ((-32.0, 2.0), (-24.0, 3.0), (-30.0, -4.4)):
        x, z = c.at(u, v)
        b.cyl([x, ROOFTOP + 1.3, z], [0.7, 2.6, 0.7], CHROME, material="metal")
        b.cyl([x, ROOFTOP + 2.8, z], [4.0, 0.4, 4.0], "#f7f3ea")
        for s in (-1, 1):
            b.cyl([x + s * 3.2, ROOFTOP + 0.8, z], [1.8, 1.6, 1.8], "#e2314a")
    supply_ammo(b, *_xyz(c, -34.6, 5.0, ROOFTOP), facing="x+")


def _duty_free(b: Area, land: Land) -> None:
    """Duty Free: perfume, neckties and one very large bar of chocolate."""
    lv, f = ZEPHYR, HOUSE
    c = _hull(b, land, 50.0, 22.0, "x+", 38.0, lv, left=[(-13.0, -5.2)], right=[(-23.0, -15.2)], ends=((-3.9, 3.9), None), pane=4.2, pitch=6.4,
              floor="#f7e6d8", leaves=False)
    _roof_text(c, "DUTY FREE", -30.4, f, 10.0, 1.7, "#ff6f59")
    _awning(c, -14.0, -2.0, -10.0, f + 9.4, 3.4, ("#ff6f59", "#f7f3ea"))
    # islands: a pyramid of scent, the chocolate, the bears in caps
    for k, (w, h) in enumerate(((5.0, 1.4), (3.6, 2.6), (2.0, 3.8))):
        c.box(-10.5 - w / 2, -10.5 + w / 2, -w / 2, w / 2, f + (0.0 if k == 0 else (1.4, 2.6)[k - 1]), f + h, ("#1aa7b4", "#8fdcdc", "#f7f3ea")[k])
    for k in range(8):
        x, z = c.at(-12.4 + (k % 4) * 1.25, -2.1 + (k // 4) * 4.2)
        b.box([x, f + 1.9, z], [0.7, 1.0, 0.7], CASES[(k * 3) % 11], material="neon" if k % 3 == 0 else "", collide=False)
    c.box(-34.4, -28.4, 4.4, 8.9, f, f + 1.2, "#f7f3ea")
    c.box(-34.0, -28.8, 5.2, 6.6, f + 1.2, f + 8.2, "#5a2f1c")
    for i in range(3):
        for j in range(4):
            c.box(-33.6 + i * 1.6, -32.3 + i * 1.6, 5.06, 5.2, f + 1.7 + j * 1.6, f + 3.0 + j * 1.6, "#6d3a24", collide=False)
    for u0, u1 in ((-36.6, -24.6), (-13.0, -2.4)):
        for k in range(3):
            c.box(u0, u1, -9.0, -7.4, f + k * 2.2, f + 0.4 + k * 2.2, "#f7f3ea")
            for i in range(int((u1 - u0) / 1.5)):
                c.box(u0 + 0.3 + i * 1.5, u0 + 1.2 + i * 1.5, -8.8, -7.8, f + 0.4 + k * 2.2, f + 1.5 + k * 2.2 + (i % 2) * 0.3, CASES[(i * 2 + k * 3) % 11], collide=False)
    c.box(-27.0, -24.6, 5.0, 9.0, f, f + 3.4, "#1aa7b4")
    c.box(-26.6, -25.4, 6.0, 7.6, f + 3.4, f + 4.8, "#26242c")
    strip_light(b, 31.0, 22.0, f + 11.4, 30.0, "x", "#fff0d0")
    _sign(b, 45.0, f + 7.9, 31.1, 9.0, 2.2, "BUY 2 MISS 1 FLIGHT", "z-", "#ff6f59", WHITE)
    _gable(b, 50.14, 22.0, f, "FINAL", lv.band, "#fff4dc")
    # ---- across the roofs: a tailplane over Aisle Street, and the slide
    for i in range(4):
        x = -12.0 + i * 6.0
        slab(b, rect(x, x + 6.0, 17.8 + 0.4 * i, 26.4 + 0.4 * i), ROOFTOP + (0.14 if i % 2 else 0.24), 0.9, ALU if i % 2 else "#bcc3cd", studs=True, material="metal")
        slab(b, rect(x, x + 6.0, 26.4 + 0.4 * i, 27.2 + 0.4 * i), ROOFTOP + 0.1, 0.7, TOMATO)
    n = 17
    for i in range(n):
        z = 32.0 + i * 24.4 / n
        top = ROOFTOP - (ROOFTOP - TOWN - 0.3) * (i + 1) / n
        slab(b, rect(36.0, 44.0, z, z + 24.4 / n), top, min(3.2, top - TOWN + 0.02), "#ffcf1f" if i % 2 else "#ffdb4a")
        for x in (35.0, 44.0):
            slab(b, rect(x, x + 1.0, z, z + 24.4 / n), top + 1.4, min(4.4, top + 1.4 - TOWN), "#ff8f1f")
    for z in (38.0, 44.0):
        top = ROOFTOP - (ROOFTOP - TOWN) * (z - 32.0) / 24.4 - 3.0
        b.box([40.0, (TOWN + top) / 2.0, z], [6.0, top - TOWN, 1.4], "#ff8f1f")
    land.stand(rect(35.0, 45.0, 32.0, 56.4), TOWN)


def _pool(b: Area, land: Land) -> None:
    """The Ditching Pool: lined with wing skin, two rafts still inflated.
    The water is warm; do not ask why."""
    x0, x1, z0, z1 = POOL
    bed = TOWN - 4.2
    shine = ("#b9e6ee", "#cdf0f2", "#a5dbe6")
    for i in range(4):
        for j in range(3):
            r = rect(x0 + (x1 - x0) * i / 4, x0 + (x1 - x0) * (i + 1) / 4, z0 + (z1 - z0) * j / 3, z0 + (z1 - z0) * (j + 1) / 3)
            slab(b, r, bed, 2.0, shine[(i * 2 + j) % 3], material="metal")
    room_walls(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), 0.6, bed, TOWN + 0.4, "#e9f4f4", material="metal")
    for k in range(3):                       # in and out at both ends
        h = bed + 1.4 * (k + 1)
        if k < 2:
            slab(b, rect(x0 + 2.6 * (1 - k), x0 + 2.6 * (2 - k), z0, z1), h, h - bed, "#8fd0da", studs=True, material="metal")
            slab(b, rect(x1 - 2.6 * (2 - k), x1 - 2.6 * (1 - k), z0, z1), h, h - bed, "#8fd0da", studs=True, material="metal")
    b.box([(x0 + x1) / 2.0, TOWN - 1.05, (z0 + z1) / 2.0], [x1 - x0, 0.3, z1 - z0], "#3fd0e0", material="glass", alpha=0.45, collide=False)
    b.rig("boneyard_pool", (x0 + x1) / 2.0, TOWN - 0.9, (z0 + z1) / 2.0, w=x1 - x0 - 8.0, d=z1 - z0 - 5.0)
    # the coping, blue and white
    for i in range(16):
        c = "#2f8fd8" if i % 2 else WHITE
        x = x0 - 0.6 + i * (x1 - x0 + 1.2) / 16.0
        for z in (z0 - 2.0, z1 + 0.6):
            slab(b, rect(x, x + (x1 - x0 + 1.2) / 16.0, z, z + 1.4), TOWN + 0.4, 0.4, c)
    land.stand(rect(x0 - 0.6, x1 + 0.6, z0 - 2.0, z1 + 2.0), TOWN)
    # a flap for a springboard, sunbeds, the lifeguard's ejector seat
    slab(b, rect(22.0, 25.0, z1 + 0.8, z1 + 3.0), TOWN + 2.6, 2.2, "#e2452f")
    slab(b, rect(22.4, 24.6, z1 - 5.4, z1 + 3.0), TOWN + 3.0, 0.4, WHITE)
    for k, x in enumerate((14.0, 20.0, 26.0)):
        _lounger(b, x + 1.4, TOWN, 47.0, "z+", ("#ff6f59", "#1aa7b4", "#ffcf1f")[k])
    b.box([31.6, TOWN + 4.4, 51.4], [0.5, 8.8, 0.5], WHITE)
    for k in range(3):
        b.box([31.6, TOWN + 9.0 + k * 0.5, 51.4], [7.6 - k * 2.4, 0.5, 7.6 - k * 2.4], "#ff6f59" if k % 2 == 0 else WHITE)
    for y in (0.0,):
        slab(b, rect(9.4, 12.6, 62.0, 66.0), TOWN + 5.4, 0.6, "#5a6270")
        for (dx, dz) in ((9.8, 62.4), (12.2, 62.4), (9.8, 65.6), (12.2, 65.6)):
            b.box([dx, TOWN + 2.4, dz], [0.5, 4.8, 0.5], "#e2452f")
        slab(b, rect(9.6, 12.4, 62.4, 65.4), TOWN + 6.6, 1.2, "#3f5a3a")
        slab(b, rect(9.4, 10.2, 62.4, 65.4), TOWN + 10.4, 3.8, "#3f5a3a")
    barrel_spot(b, 30.0, TOWN, 53.0)


def _raft_shack(b: Area, land: Land) -> None:
    """The Raft Shack: life jackets, flippers and slightly used parachutes."""
    lv, f = RAFT, HOUSE
    c = _hull(b, land, 50.0, 93.0, "x+", 38.0, lv, left=[(-24.0, -16.2)], right=[(-24.0, -16.2)], ends=((-3.9, 3.9), None), floor="#d8b070", leaves=False)
    _roof_text(c, "THE RAFT", -31.0, f, 10.0, 1.8, "#e2452f")
    _roof_text(c, "SHACK", -8.0, f, 10.0, 1.8, "#e2452f")
    _awning(c, -36.0, -26.0, -10.0, f + 9.4, 3.0, ("#1aa7b4", "#f7f3ea"))
    # jackets on a rail, rafts in their drums, a parachute hung for a ceiling
    for k in range(8):
        c.box(-14.0 + k * 1.5, -12.8 + k * 1.5, 7.6, 8.8, f + 3.0, f + 6.0, ("#ff8f1f", "#ffcf1f")[k % 2])
    c.box(-14.4, -1.8, 8.0, 8.3, f + 6.0, f + 6.4, CHROME, material="metal")
    c.box(-14.4, -1.8, 7.4, 9.0, f, f + 1.4, "#8a5a30")
    for k in range(4):
        x, z = c.at(-13.0 + k * 3.4, -7.4)
        b.cyl([x, f + 1.5, z], [2.6, 3.0, 2.6], WHITE)
        b.cyl([x, f + 1.5, z], [2.7, 0.5, 2.7], "#e2452f", collide=False)
    c.box(-35.0, -28.0, 5.4, 9.0, f, f + 3.4, "#1aa7b4")
    c.box(-35.4, -27.6, 5.0, 9.1, f + 3.4, f + 3.8, WHITE)
    for k in range(6):
        c.box(-34.0 + k * 3.0, -31.0 + k * 3.0, -8.6, 8.6, f + 10.2 + (k % 2) * 0.5, f + 10.4 + (k % 2) * 0.5, ("#ff6f59", WHITE)[k % 2], collide=False)
    strip_light(b, 31.0, 93.0, f + 11.4, 30.0, "x", "#fff0d0")


def _air_mail(b: Area, land: Land) -> None:
    """Air Mail: every letter that was ever put in a seat pocket."""
    lv, f = MOTH, HOUSE
    c = _hull(b, land, 50.0, -22.0, "x+", 38.0, lv, left=[(-23.0, -15.2)], right=[(-35.0, -27.2)], ends=((-3.9, 3.9), None), pane=3.6, floor="#c9b48c",
              leaves=False)
    c.text("AIR MAIL", -29.6, 10.0, f + 8.1, 1.9, "#1f5f48", depth=0.16)
    _awning(c, -13.6, -1.6, 10.0, f + 9.4, 3.4, ("#2f8f6b", "#f7f3ea", "#e2452f"))
    # pigeonholes the length of the wall, a drift of envelopes, the scales
    c.box(-25.0, -2.0, -9.0, -7.6, f, f + 8.4, "#8a5a30")
    for i in range(11):
        for j in range(4):
            u, y = -24.6 + i * 2.05, f + 0.5 + j * 2.0
            c.box(u, u + 1.6, -7.66, -7.54, y, y + 1.5, "#5a3a1e", collide=False)
            if (i * 3 + j * 5) % 4:
                c.box(u + 0.2, u + 1.3, -7.7, -7.44, y, y + 0.5 + (i + j) % 3 * 0.3, "#f7f3ea" if (i + j) % 3 else "#f2c83a", collide=False)
    for (u, v, h, w) in ((-8.0, 3.0, 0.9, 6.0), (-8.6, 3.4, 1.6, 3.8), (-8.2, 3.2, 2.2, 1.8)):
        c.box(u - w / 2, u + w / 2, v - w * 0.4, v + w * 0.4, f + (0.0 if w > 5 else (0.9 if w > 3 else 1.6)), f + h, "#f7f3ea" if w != 3.8 else "#efe2c8")
    c.box(-20.0, -14.0, -2.6, 0.2, f, f + 3.6, "#2f8f6b")
    c.box(-20.4, -13.6, -3.0, 0.6, f + 3.6, f + 4.0, "#f2d46a")
    c.box(-18.0, -16.4, -1.8, -0.6, f + 4.0, f + 5.4, CHROME, material="metal")
    strip_light(b, 31.0, -22.0, f + 11.4, 30.0, "x", "#fff0d0")
    _sign(b, 24.0, f + 7.9, -12.9, 11.0, 2.0, "LAST COLLECTION 1974", "z-", "#2f8f6b", WHITE)
    _gable(b, 50.14, -22.0, f, "APPROACH", lv.band, "#fff4dc")


def _black_box(b: Area, land: Land) -> None:
    """The Black Box, which like every black box is orange.  Karaoke every
    night: famous last words."""
    x0, x1, z0, z1 = BLACK_BOX
    land.stand(BLACK_BOX, TOWN)
    f, top, t = TOWN + 0.4, 26.0, 2.0
    orange, dark = "#ff7a1a", "#d95a0c"
    slab(b, rect(x0, x1, z0, z1), f, 0.4, "#2a2440")
    lifts = ((f, 13.0, orange), (13.0, 15.4, WHITE), (15.4, 23.0, orange), (23.0, top, dark))
    for k, (ya, yb, c) in enumerate(lifts):
        d = {"z+": [(-39.0, -29.0, yb)], "x+": [(-33.0, -24.0, yb)]} if k == 0 else {}
        room_walls(b, BLACK_BOX, t, ya, yb, c, doors=d if k else {"z+": [(-39.0, -29.0, 13.0)], "x+": [(-33.0, -24.0, 13.0)]})
    slab(b, BLACK_BOX, top + 1.4, 1.4, dark, studs=True)
    for x in (x0 + 3.0, x1 - 3.0):
        for z in (z0 + 3.0, z1 - 3.0):
            b.cyl([x, top + 2.0, z], [3.2, 1.2, 3.2], CHROME, material="metal")
    _lettering(b, "FLIGHT RECORDER", -33.0, 20.8, z1, "z+", 2.7, WHITE, depth=0.2)
    _lettering(b, "DO NOT OPEN", -33.0, 17.4, z1, "z+", 2.2, "#26242c", depth=0.2)
    _lettering(b, "FLIGHT RECORDER", x1, 20.8, -28.0, "x+", 2.4, WHITE, depth=0.2)
    _lettering(b, "DO NOT OPEN", x1, 17.6, -28.0, "x+", 2.0, "#26242c", depth=0.2)
    b.rig("boneyard_neon", -34.0, 14.2, z1 + 0.1, 0.0, word="THE BLACK BOX", w=20.0, h=2.2, c="#ff4ad0", c2="#58d8ff")
    # inside: mirrors of violet, the floor that lights (a rig), the reels (another)
    for (axis, at, lo, hi) in (("x", z0 + t, x0 + t, x1 - t), ("z", x0 + t, z0 + t, z1 - t)):
        r = rect(lo, hi, at, at + 0.12) if axis == "x" else rect(at, at + 0.12, lo + 0.12, hi)
        slab(b, r, 22.6, 22.6 - f, "#4a2f86", collide=False)
    b.rig("boneyard_dancefloor", -29.0, f + 0.06, -24.0, w=20.0, d=18.0)
    slab(b, rect(-39.2, -18.8, -33.2, -14.8), f + 0.05, 0.05, "#17131e", collide=False)
    b.rig("boneyard_reels", -33.0, 17.6, z0 + t + 0.3, 0.0)
    b.rig("boneyard_mirrorball", -29.0, 21.0, -24.0, top=top)
    # the gallery, its stair, the bar underneath it
    g = 13.4
    slab(b, rect(x0 + t, x1 - t, z0 + t, z0 + 9.6), g, 1.0, "#5b3ba2", studs=True)
    _stairs(b, "z", z1 - t - 0.4, z0 + 9.6, x0 + t + 0.12, x0 + 9.4, f, g, "#5b3ba2", thick=2.2, rise=1.5, lights="#ff4ad0")
    _rails(b, rect(x0 + 9.4, x1 - t, z0 + 9.0, z0 + 9.6), g, "#ff7a1a", 2.6, sides=("z+",), t=0.6)
    for x in (-38.0, -28.0, -19.0):
        b.box([x, (f + g - 1.0) / 2.0, z0 + 9.0], [1.0, g - 1.0 - f, 1.0], CHROME, material="metal")
    slab(b, rect(-40.0, -22.0, z0 + 5.0, z0 + 7.2), f + 3.6, 3.6, "#8a5ad8")
    slab(b, rect(-40.4, -21.6, z0 + 4.6, z0 + 7.6), f + 4.0, 0.4, "#ffd76a")
    slab(b, rect(-40.0, -22.0, z0 + t + 0.12, z0 + t + 1.2), f + 7.0, 7.0, "#2c1a5a")
    for k in range(11):
        b.box([-39.2 + k * 1.6, f + 5.4 + (k % 2) * 0.2, z0 + t + 1.4], [0.6, 1.5, 0.4], CASES[(k * 4) % 11], material="neon", collide=False)
    # speakers, stacked
    for (x, z) in ((-20.4, -16.6), (-20.4, -40.0)):
        if z > -30.0:
            b.box([x, f + 3.4, z], [3.6, 6.8, 3.4], "#1c1828")
            for k in range(2):
                b.cyl([x, f + 1.8 + k * 3.3, z - 1.72], [2.6, 0.12, 2.6], "#5a5470", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    supply_ammo(b, -22.0, g, -39.0, facing="z+")


def _mayday(b: Area, land: Land) -> None:
    """Mayday Medical: the doctor is out, and has been for some time."""
    lv, f = MEDIC, HOUSE
    c = _hull(b, land, -12.0, -62.0, "x+", 38.0, lv, left=[(-23.0, -15.2)], right=[(-23.0, -15.2)], ends=(None, (-3.9, 3.9)), floor="#cfe6e0", leaves=False)
    _roof_text(c, "MAYDAY", -30.6, f, 10.0, 1.9, "#e8443a")
    _roof_text(c, "MEDICAL", -7.6, f, 10.0, 1.9, "#e8443a")
    # stretchers, screens, the eye chart that spells something
    for (u, v) in ((-35.0, 5.6), (-35.0, -5.6), (-28.0, 5.6)):
        c.box(u - 1.6, u + 1.6, v - 3.0, v + 3.0, f + 1.8, f + 2.6, WHITE)
        c.box(u - 1.4, u + 1.4, v - 2.8, v + 2.8, f, f + 0.4, GUNMETAL, material="metal")
        c.box(u - 0.4, u + 0.4, v - 0.4, v + 0.4, f + 0.4, f + 1.8, CHROME, material="metal")
        c.box(u - 1.2, u + 1.2, v + (1.4 if v > 0 else -2.8), v + (2.8 if v > 0 else -1.4), f + 2.6, f + 3.1, "#a9dcf0", collide=False)
    for v in (4.0, -4.0):
        c.box(-32.0, -31.6, v - 0.0 if v > 0 else -9.0, 9.0 if v > 0 else v, f + 0.8, f + 7.0, "#4fb8a8")
    c.box(-13.0, -8.0, 7.4, 9.0, f, f + 7.6, "#f7f3ea")
    for k in range(3):
        c.box(-12.6, -8.4, 7.28, 7.4, f + 0.8 + k * 2.3, f + 2.4 + k * 2.3, "#a9dcf0", collide=False)
    c.box(-13.6, -7.4, -8.8, -5.6, f, f + 3.4, "#4fb8a8")
    _sign(b, -49.2, f + 6.6, -62.0, 5.6, 6.4, "F LY S A F ELY", "x+", WHITE, "#26242c")
    strip_light(b, -31.0, -62.0, f + 11.4, 30.0, "x", "#eaffff")
    b.box([-31.0, ROOFTOP + 2.6, -62.0], [1.6, 5.2, 5.2], "#e8443a")
    b.box([-31.0, ROOFTOP + 2.6, -62.0], [1.7, 5.3, 1.8], WHITE, collide=False)
    b.box([-31.0, ROOFTOP + 2.6, -62.0], [1.72, 1.8, 5.3], WHITE, collide=False)
    supply_med(b, *_xyz(c, -4.0, 7.4, f), facing="z-")


def _motel(b: Area, land: Land) -> None:
    """The Layover Motel: one fuselage set down across another.  Rooms by
    the hour, or by the decade."""
    lv, f = OWL, HOUSE
    c = _hull(b, land, 50.0, -64.0, "x+", 38.0, lv, left=[(-34.0, -26.2)], right=[(-34.0, -26.2)], ends=((-3.9, 3.9), None), floor="#7a5a9e", leaves=False,
              roof=[(-24.4, -4.4, -9.6, -1.6)])
    up = ROOFTOP + 1.0
    lv2 = GALACTIC
    # the stair in the lobby, up through one skin and the next
    c.flight(-6.0, -24.0, -8.8, -2.0, f, up, "#5b3ba2", rise=1.52, fill=f, lights="#ffd76a")
    d = Craft(b, 31.0, -42.0, "z+")
    # her own hole: map (x 26..40.4, z -72.8..-66) into u, v
    _tube(d, -46.0, 0.0, up, lv2, 10.0, left=[], right=[], belly=False, floor="#3a3a6c", leaves=False,
          floor_holes=[(-31.6, -23.4, -9.6, 5.0)], frames="#f2c83a")
    d.box(-45.4, -31.8, -8.6, 8.6, up - 1.0, up - 0.4, ALU_DARK, material="metal")
    d.box(-11.8, -0.6, -8.6, 8.6, up - 1.0, up - 0.4, ALU_DARK, material="metal")
    for u, dd in ((-46.0, (-4.0, 4.0)), (-0.8, (-4.0, 4.0))):
        _bulkhead(d, u, up, 10.0, "#d8d4e4", door=dd, head=8.7)
    # (the stairwell comes out past her side: a lid over it)
    slab(b, rect(41.2, 46.6, -74.2, -65.0), 20.4, 1.0, lv.band)
    for z in (-74.2, -65.6):
        slab(b, rect(41.2, 46.6, z, z + 0.6), 19.4, 19.4 - ROOFTOP, lv.top)
    slab(b, rect(46.0, 46.6, -73.6, -65.6), 19.4, 19.4 - ROOFTOP, lv.top)
    # balconies at either end, and the legs that carry them
    for (z0, z1, side) in ((-96.0, -88.0, "z-"), (-42.0, -34.6, "z+")):
        slab(b, rect(22.0, 40.0, z0, z1), up, 1.0, WOOD_LIGHT, studs=True)
        for x in (22.6, 39.4):
            zz = z0 + 0.8 if side == "z-" else z1 - 0.8
            b.box([x, (TOWN + up - 1.0) / 2.0, zz], [1.2, up - 1.0 - TOWN, 1.2], CHROME, material="metal")
            slab(b, rect(x - 1.6, x + 1.6, zz - 1.4, zz + 1.4), TOWN + 2.2, 2.2, RUBBER)
        sides = ("x-", "x+", "z-") if side == "z-" else ("x-", "x+")
        _rails(b, rect(22.0, 40.0, z0, z1), up, "#8a5ad8", 2.8, sides=sides, t=0.5)
    # down one step to Air Mail's roof
    slab(b, rect(26.0, 36.0, -34.6, -31.4), ROOFTOP + 0.3, 1.2, WOOD_LIGHT, studs=True)
    for (a, c2) in ((22.5, 26.0), (36.0, 39.5)):
        slab(b, rect(a, c2, -35.1, -34.6), up + 2.8, 2.8, "#8a5ad8")
    # reception: the desk, the keys, a sofa made of row 31
    c.box(-18.0, -8.0, 4.0, 6.4, f, f + 3.6, "#4a2f86")
    c.box(-18.4, -7.6, 3.6, 6.6, f + 3.6, f + 4.0, "#ffd76a")
    c.box(-18.0, -8.0, 9.0, 9.09, f + 2.0, f + 7.6, "#2c1a5a", collide=False)
    for k in range(10):
        c.box(-17.4 + (k % 5) * 1.9, -16.8 + (k % 5) * 1.9, 8.92, 9.0, f + 3.0 + (k // 5) * 2.2, f + 4.2 + (k // 5) * 2.2, "#ffd76a", collide=False)
    _seats(c, -36.4, 4.2, 9.0, f, "#8a5ad8", facing=1)
    strip_light(b, 42.0, -58.0, f + 11.4, 14.0, "x", "#ffe2a8")
    strip_light(b, 16.6, -64.0, f + 11.4, 7.0, "x", "#ffe2a8")
    # upstairs: a bed or two that fold out of nothing, lamps, a rug, a door to nowhere
    for (u, v) in ((-39.0, 6.4), (-9.6, 6.4), (-9.6, -6.4)):
        d.box(u - 3.0, u + 3.0, v - 2.4, v + 2.4, up, up + 1.8, "#f7f3ea")
        d.box(u - 3.0, u + 0.6, v - 2.5, v + 2.5, up + 1.8, up + 2.2, "#3a55c8", collide=False)
        d.box(u + 1.4, u + 2.8, v - 1.8, v + 1.8, up + 1.8, up + 2.2, WHITE, collide=False)
        d.box(u + 3.0, u + 3.4, v - 2.4, v + 2.4, up, up + 4.2, "#2436a0")
    for u in (-42.0, -20.0, -3.0):
        x, z = d.at(u, 0.0)
        strip_light(b, x, z, up + 11.4, 5.0, "z", "#ffd9a0")
    d.box(-22.8, -1.2, -3.0, 3.0, up, up + 0.05, "#1f2f86", collide=False)
    b.rig("boneyard_neon", 20.6, up + 5.4, -63.0, -math.pi / 2.0, word="LAYOVER MOTEL", w=22.0, h=3.0, c="#ffd23e", c2="#ff4ad0", under="NO VACANCY")
    b.box([20.8, up + 4.8, -63.0], [0.4, 5.6, 23.0], "#17131e")
    supply_ammo(b, *_xyz(d, -42.4, -5.6, up), facing="z+")


def _row_one(b: Area, land: Land) -> None:
    """Number 1, Economy Row: the Captain's.  Slippers by the door."""
    lv, f = FIESTA, HOUSE
    c = _hull(b, land, -12.0, 87.0, "x+", 38.0, lv, left=[(-14.0, -6.2)], right=[(-24.0, -16.2)], ends=(None, None), floor="#b07a4a", leaves=False)
    c.text("NO. 1", -31.0, -10.0, f + 8.1, 1.8, "#e23a52", depth=0.16)
    c.text("ECONOMY ROW", -8.0, -10.0, f + 8.1, 1.3, "#e23a52", depth=0.16)
    c.box(-36.6, -31.0, 3.6, 9.0, f, f + 1.8, "#f7f3ea")
    c.box(-36.6, -32.8, 3.5, 9.1, f + 1.8, f + 2.2, "#e23a52", collide=False)
    c.box(-37.0, -36.6, 3.6, 9.0, f, f + 4.4, WOOD_DARK)
    _seats(c, -9.0, -8.6, -4.0, f, "#16a27a", facing=-1)
    c.box(-3.4, -1.2, -8.0, -4.0, f, f + 3.0, WOOD_DARK)
    x, z = c.at(-3.4, -6.0)
    b.rig("boneyard_telly", x - 0.1, f + 4.4, z, -math.pi / 2.0)
    c.box(-3.2, -1.4, -7.4, -4.6, f + 3.0, f + 5.8, "#26242c")
    c.box(-30.0, -26.0, -8.8, -6.4, f, f + 3.4, "#ffc21f")
    c.box(-29.6, -28.0, -8.6, -7.0, f + 3.4, f + 4.6, CHROME, material="metal")
    x, z = c.at(-27.0, 3.4)
    b.cyl([x, f + 1.4, z], [0.8, 2.8, 0.8], WOOD_DARK)
    b.cyl([x, f + 3.0, z], [4.6, 0.4, 4.6], WOOD)
    c.box(-24.0, -15.0, 9.0, 9.09, f + 3.8, f + 7.4, "#26242c", collide=False)
    strip_light(b, -31.0, 87.0, f + 11.4, 24.0, "x", "#ffd9a0")
    b.rig("boneyard_washing", -31.0, TOWN + 9.4, 74.0, x1=-12.0, n=7)
    for x in (-31.0, -12.0):
        b.box([x, TOWN + 4.9, 74.0], [0.6, 9.8, 0.6], WOOD_DARK)


def _prop_garden(b: Area, land: Land) -> None:
    """The propeller garden: thirty blades in bloom, in beds edged with
    wheel rims.  They all face the wind, and they all turn."""
    x0, x1, z0, z1 = -52.0, -9.0, 42.0, 72.0
    beds = (rect(-51.0, -36.0, 43.0, 53.0), rect(-28.0, -12.0, 43.0, 53.0), rect(-51.0, -36.0, 61.0, 71.0), rect(-28.0, -12.0, 61.0, 71.0))
    flowers = []
    for k, r in enumerate(beds):
        slab(b, r, TOWN + 1.0, 1.0, "#9a5a34")
        slab(b, rect(r[0] + 0.8, r[1] - 0.8, r[2] + 0.8, r[3] - 0.8), TOWN + 1.3, 0.3, "#5f9a4a", studs=True)
        slab(b, rect(r[0] + 3.0, r[1] - 3.0, r[2] + 2.8, r[3] - 2.8), TOWN + 2.3, 1.0, "#74b257", studs=True)
        land.stand(r, TOWN)
        for i in range(5):
            x = r[0] + 2.2 + (r[1] - r[0] - 4.4) * i / 4.0
            z = r[2] + (2.0 if i % 2 else 7.6) + (k % 2) * 0.4
            h = 7.6 + ((i * 7 + k * 5) % 5) * 1.5
            base = TOWN + 1.3
            b.box([x, base + h / 2.0, z], [0.5, h, 0.5], "#3f8f4a")
            flowers.append((x, base + h + 0.2, z))
    b.rig("boneyard_flowers", -31.0, TOWN + 8.0, 57.0, flowers_path=flowers)
    # the path, the bench, the pond that is an engine cowling
    land.lay(rect(-36.0, -28.0, 42.0, 72.0), TOWN + 0.12, "#f4e2bc", base=TOWN)
    land.lay(rect(-52.0, -9.0, 53.0, 61.0), TOWN + 0.12, "#f4e2bc", base=TOWN)
    b.cyl([-32.0, TOWN + 0.9, 57.0], [7.6, 1.8, 7.6], CHROME, material="metal")
    b.cyl([-32.0, TOWN + 1.84, 57.0], [6.4, 0.1, 6.4], "#3fd0e0", collide=False, material="glass")
    b.rig("boneyard_fountain", -32.0, TOWN + 1.9, 57.0)
    _bench_seats(b, -46.0, TOWN, 57.0, 2, "x+", "#ff8fb8")
    _bench_seats(b, -16.0, TOWN, 57.0, 2, "x-", "#ff8fb8")


def _south_yard(b: Area, land: Land) -> None:
    """Between the clinic and the terminal: the wing people eat under, and
    the simulator that has been in severe turbulence since 1981."""
    # Wing Night: a wing for a roof, tables under it
    for i in range(4):
        x = -30.0 + i * 5.6
        slab(b, rect(x, x + 5.6, -94.0 + i * 0.8, -77.6 - i * 0.6), TOWN + 10.4 + 0.3 * i, 1.4 - 0.1 * i, ALU if i % 2 else "#bcc3cd", studs=True, material="metal")
    for (x, z) in ((-28.0, -91.0), (-28.0, -80.0), (-11.0, -90.4), (-11.0, -80.6)):
        h = 9.0 if x < -20.0 else 10.2
        b.box([x, TOWN + h / 2.0, z], [1.2, h, 1.2], CHROME, material="metal")
    for (x, z, c) in ((-24.0, -87.0, "#e2452f"), (-15.6, -81.6, "#1f8f96")):
        slab(b, rect(x - 2.6, x + 2.6, z - 1.4, z + 1.4), TOWN + 2.8, 0.4, c)
        slab(b, rect(x - 0.5, x + 0.5, z - 0.5, z + 0.5), TOWN + 2.4, 2.4, GUNMETAL, material="metal")
        for s in (-1, 1):
            slab(b, rect(x - 2.6, x + 2.6, z + s * 2.8 - 0.6, z + s * 2.8 + 0.6), TOWN + 1.5, 1.5, _shade(c, 0.2))
    # the simulator, on its legs (it rocks: a rig); what it stands on
    slab(b, rect(-51.0, -37.0, -93.0, -79.0), TOWN + 0.8, 0.8, "#4b505a", studs=True, material="metal")
    land.stand(rect(-51.0, -37.0, -93.0, -79.0), TOWN)
    b.box([-44.0, TOWN + 4.4, -86.0], [8.0, 7.2, 8.0], WHITE, alpha=0.0)
    b.rig("boneyard_simulator", -44.0, TOWN + 0.8, -86.0)


def _church(b: Area, land: Land) -> None:
    """St. Elmo's: the front of a jumbo stood on end for a steeple, and a
    nave behind it with the windows done in signal flares."""
    y = TOWN
    for k, r in enumerate((rect(-24.0, 24.0, 95.0, 147.0), rect(-20.0, 20.0, 97.4, 147.0))):
        slab(b, r, y + 1.1 * (k + 1), 1.1, "#e8d2a0" if k else "#d8b884", studs=True)
    land.stand(rect(-24.0, 24.0, 95.0, 147.0), TOWN)
    f = y + 2.6
    white, red, gold = "#f7f3ea", "#d8262e", "#f2b52e"
    # ---- the steeple: walls of the barrel, then the nose in steps, sky-high
    x0, x1, z0, z1 = -11.0, 11.0, 101.0, 121.0
    slab(b, rect(x0, x1, z0, z1), f, 0.4, "#b8323a")
    t = 1.4
    lifts = [f, 17.0, 23.0, 29.0, 35.0]
    glassy = ("#ff5a3a", "#ffc21f", "#3ac8a8", "#58a8ff", "#c86aff")
    for k, (ya, yb) in enumerate(zip(lifts, lifts[1:])):
        if k == 0:
            holed_wall(b, "x", z0 + t / 2, t, x0 + t, x1 - t, ya, yb, white, [(-4.6, 4.6, 0.0, f + 10.0)])
            for x in (x0 + t / 2, x1 - t / 2):
                holed_wall(b, "z", x, t, z0, z1, ya, yb, white)
            holed_wall(b, "x", z1 - t / 2, t, x0 + t, x1 - t, ya, yb, white, [(-6.0, 6.0, 0.0, f + 10.6)])
            continue
        lights_ = [(-7.4, -4.6), (-1.4, 1.4), (4.6, 7.4)]
        for side, axis, at, lo, hi, mid in (("z-", "x", z0 + t / 2, x0 + t, x1 - t, 0.0), ("z+", "x", z1 - t / 2, x0 + t, x1 - t, 0.0),
                                            ("x-", "z", x0 + t / 2, z0, z1, 111.0), ("x+", "z", x1 - t / 2, z0, z1, 111.0)):
            hs = [(mid + a, mid + c, ya + 1.6, yb - 1.4) for a, c in lights_]
            holed_wall(b, axis, at, t, lo, hi, ya, yb, white, hs)
            for q, (a, c, ha, hb) in enumerate(hs):
                p = rect(a, c, at - 0.2, at + 0.2) if axis == "x" else rect(at - 0.2, at + 0.2, a, c)
                slab(b, p, hb, hb - ha, glassy[(q + k * 2 + ("x" == axis)) % 5], material="neon", alpha=0.75)
        for (a, c) in ((x0 - 0.12, x0), (x1, x1 + 0.12)):
            slab(b, rect(a, c, z0, z1), yb - 0.2, 0.5, gold, collide=False)
        slab(b, rect(x0, x1, z0 - 0.12, z0), yb - 0.2, 0.5, gold, collide=False)
    # her cheatline runs straight up the front
    for (a, c, colour) in ((-10.4, -8.8, red), (8.8, 10.4, red)):
        slab(b, rect(a, c, z0 - 0.14, z0), 35.0, 35.0 - f, colour, collide=False)
    cz = 111.0
    for (hw, hd, ya, yb) in ((10.4, 9.6, 35.0, 40.0), (9.0, 8.4, 40.0, 45.0), (7.2, 6.8, 45.0, 49.0), (5.0, 4.8, 49.0, 52.0), (2.6, 2.6, 52.0, 54.0)):
        slab(b, rect(-hw, hw, cz - hd, cz + hd), yb, yb - ya, white if yb < 53 else red)
        for sgn in (-1, 1):
            a, c = sorted((sgn * (hw - 1.6), sgn * hw))
            slab(b, rect(a, c, cz - hd - 0.12, cz - hd), yb, yb - ya, red, collide=False)
    for a, c in ((-6.6, -0.4), (0.4, 6.6)):          # the flight deck looks at heaven
        slab(b, rect(a, c, cz - 9.72, cz - 9.6), 39.4, 3.4, "#1c2433", collide=False)
    b.box([0.0, 57.4, cz], [0.6, 6.8, 0.6], gold, material="metal")
    b.box([0.0, 58.4, cz], [4.2, 0.6, 0.6], gold, material="metal")
    slab(b, rect(x0 + t, x1 - t, z0 + t, z1 - t), 35.0, 0.8, "#4a3a5c")
    b.rig("boneyard_bell", 0.0, 34.2, cz)
    _lettering(b, "ST. ELMO'S", 0.0, f + 12.0 - 0.6, z0 - 0.0, "z-", 1.7, red, depth=0.2)
    # ---- the nave
    lv = Livery("ST ELMO", white, "#4a3a5c", "#efe2c8", [red], "by_harrow", red, "#b8323a", gold)
    c = Craft(b, 0.0, 145.0, "z+")
    _tube(c, -24.0, 0.0, f, lv, 11.0, left=[(-9.4, -1.6)], right=[(-9.4, -1.6)], belly=False, floor="#b98a5a", leaves=False, pitch=5.0, pane=3.0, first=2.8,
          stained=glassy)
    c.box(-24.0, -0.4, -9.4, 9.4, TOWN + 2.2, f - 0.4, ALU_DARK, material="metal")
    _bulkhead(c, -0.8, f, 11.0, "#6a4a7a")
    b.rig("boneyard_rose", 0.0, f + 6.4, 144.1, math.pi)
    # the runner, the pews (rows 1 to 5, both sides), the altar: a drinks trolley
    c.box(-42.6, -3.0, -2.6, 2.6, f, f + 0.05, "#b8323a", collide=False)
    for k in range(3):
        for (a, e) in ((-9.8, -4.4), (4.4, 9.8)):
            _seats(c, -21.0 + k * 4.6, a, e, f, "#7a3a8a", "#f2d9a0")
    c.box(-4.0, -1.6, -2.4, 2.4, f, f + 3.8, ALU, material="metal")
    c.box(-4.2, -1.4, -2.7, 2.7, f + 3.8, f + 4.1, gold)
    for v in (-1.6, 1.6):
        x, z = c.at(-2.8, v)
        b.box([x, f + 4.8, z], [0.4, 1.4, 0.4], WHITE, collide=False)
        b.box([x, f + 5.7, z], [0.3, 0.4, 0.3], "#ffcf4a", material="neon", collide=False)
    # the organ: tailpipes, inside the west wall of the steeple
    for k in range(7):
        h = 8.0 + (3 - abs(k - 3)) * 1.7
        b.cyl([-8.8, f + h / 2.0, 106.0 + k * 1.7], [1.5, h, 1.5], CHROME if k % 2 else "#e0a83a", material="metal")
    b.rig("boneyard_organ", -8.8, f + 9.0, 106.0, n=7)
    supply_med(b, 8.0, f, 105.4, facing="x-")


def _churchyard(b: Area, land: Land) -> None:
    """Where the town buries what will not fly again, and the tank it all
    drinks from."""
    stones = (("GATE 13", -47.0, 108.0), ("LEFT ENGINE 1961-1974", -39.0, 107.0), ("SEAT 22B HE RECLINED", -31.0, 109.0), ("LUGGAGE GONE NOT LOST", -46.0, 119.0),
              ("FLIGHT 40 DELAYED", -38.0, 121.0), ("THE GOOD SCISSORS", -30.0, 120.0), ("HOT TOWEL", -47.0, 131.0), ("COOKIE OR PRETZELS", -39.0, 133.0),
              ("THE LAST ARMREST", -31.0, 132.0))
    for k, (text, x, z) in enumerate(stones):
        lv = FLEET[(k * 3 + 1) % len(FLEET)]
        for j in range(3):
            slab(b, rect(x - 2.4 + j * 0.7, x + 2.2 - j * 0.2, z - 0.5, z + 0.5), TOWN + 2.0 * (j + 1), 2.0, lv.fin[j % len(lv.fin)])
        _sign(b, x + 0.1, TOWN + 2.4, z - 0.5, 3.6, 2.2, text, "z-", "#f4e8d0", "#3a2a3a", depth=0.12)
        slab(b, rect(x - 2.4, x + 2.4, z - 5.4, z - 0.9), TOWN + 0.5, 0.5, "#d2a868", studs=True)
    for (x0, x1, z) in ((-53.0, -26.0, 101.0), (-53.0, -26.0, 138.0)):
        for i in range(int((x1 - x0) / 3.0) + 1):
            b.box([x0 + i * 3.0, TOWN + 1.7, z], [0.5, 3.4, 0.5], "#f7f3ea")
        slab(b, rect(x0, x1, z - 0.12, z + 0.12), TOWN + 2.6, 0.5, "#f7f3ea")
    # the water tower: a drop tank on undercarriage legs
    cx, cz, top = 38.0, 128.0, 30.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box([cx + sx * 7.0, (TOWN + top) / 2.0, cz + sz * 5.0], [1.6, top - TOWN, 1.6], CHROME, material="metal")
            slab(b, rect(cx + sx * 7.0 - 2.0, cx + sx * 7.0 + 2.0, cz + sz * 5.0 - 1.8, cz + sz * 5.0 + 1.8), TOWN + 3.4, 3.4, RUBBER)
    for y in (12.0, 21.0):
        for s in (-1, 1):
            b.box([cx, y, cz + s * 5.0], [12.4, 0.7, 0.7], GUNMETAL, material="metal")
            b.box([cx + s * 7.0, y, cz], [0.7, 0.7, 8.4], GUNMETAL, material="metal")
    slab(b, rect(cx - 10.0, cx + 10.0, cz - 7.0, cz + 7.0), top + 1.0, 1.0, ALU_DARK, material="metal")
    for (hx, r, c) in ((15.0, 5.0, "#e2452f"), (11.0, 6.4, WHITE), (17.6, 3.0, "#e2452f")):
        b.box([cx, top + 1.0 + 6.4, cz], [hx * 2.0, r * 2.0, r * 1.3], c)
        b.box([cx, top + 1.0 + 6.4, cz], [hx * 2.0 - 0.3, r * 1.3, r * 2.0], _shade(c, -0.05))
    for face, z in (("z+", cz + 6.4), ("z-", cz - 6.4)):
        _lettering(b, "FINAL APPROACH", cx, top + 9.0, z, face, 2.0, "#1f8f96", depth=0.16)
        _lettering(b, "POP. 212", cx, top + 6.0, z, face, 1.6, "#e2452f", depth=0.16)
    b.box([cx, top + 14.4, cz], [0.5, 3.4, 0.5], GUNMETAL, material="metal")
    b.box([cx, top + 16.4, cz], [1.0, 0.8, 1.0], "#ff4a3a", material="neon")


def _town(b: Area, land: Land) -> None:
    _diner(b, land)
    _duty_free(b, land)
    _air_mail(b, land)
    _black_box(b, land)
    _mayday(b, land)
    _motel(b, land)
    _row_one(b, land)
    _raft_shack(b, land)
    _prop_garden(b, land)
    _pool(b, land)
    _south_yard(b, land)
    _church(b, land)
    _churchyard(b, land)
    _streets(b, land)


# ========================================================== the tailfin maze
MAZE = rect(-68.0, 52.0, 156.0, 276.0)
GREAT_TAIL = (-8.0, 216.0)
NEST = 34.0                   # the lookout on top of it


def _maze(b: Area, land: Land, rng: random.Random) -> None:
    """A hundred cut-off tails, stood in the sand like a churchyard for
    giants: every way through leads to another way through."""
    gx, gz = GREAT_TAIL
    pitch = 15.0
    k = 0
    for i in range(8):
        for j in range(8):
            x, z = MAZE[0] + 7.5 + i * pitch, MAZE[2] + 7.5 + j * pitch
            if abs(x - gx) < 33.0 and abs(z - gz) < 19.0:
                continue
            if (i, j) in ((0, 3), (7, 5), (3, 0), (4, 7), (2, 7), (7, 1)):
                continue
            lv = FLEET[(i * 3 + j * 7 + i * j) % len(FLEET)]
            nose = (("x+", "x-") if (i + j) % 2 else ("z+", "z-"))[(i * 3 + j) % 4 // 2]
            c = Craft(b, x, z, nose)
            h = 13.0 + ((i * 11 + j * 7) % 6) * 2.1
            chord = 11.6 + ((i + j * 2) % 3) * 0.6
            _fin(c, -chord / 2.0, 0.0, h, (chord, chord * 0.52), 2.6, 4, lv.fin, lv.logo, (2.0, 1.2), size=min(7.6, chord * 0.6))
            k += 1
    # drifts the wind has made of the lanes
    for (x, z, rx, rz) in ((-53.0, 178.0, 6.0, 9.0), (-23.0, 171.0, 9.0, 5.0), (22.0, 186.0, 6.0, 9.0), (37.0, 246.0, 6.0, 9.0), (-38.0, 262.0, 9.0, 5.0), (8.0, 262.0, 9.0, 5.0)):
        for q, (f, h) in enumerate(((1.0, 0.7), (0.6, 0.7))):
            for r in ellipse_rects(x, z, rx * f, rz * f, 2.0, 0.5):
                slab(b, r, h * (q + 1), h, SAND_HI if q else "#ffe2a6", studs=True)
    # ---- the Great Tail: five storeys of it, a stair up either cheek
    lv = FIESTA
    c = Craft(b, gx, gz, "x+")
    _fin(c, -21.0, 0.0, 46.0, (42.0, 15.0), 7.6, 8, lv.fin, "by_fiesta", (3.2, 1.8), size=17.0)
    w = "#d9a441"
    # north side, up to the turn in front of its leading edge
    _stairs(b, "x", gx - 20.0, gx + 20.0, gz + 1.9, gz + 8.9, 0.0, 17.6, w, thick=2.0, rise=1.55, lights="#ffcf7a")
    slab(b, rect(gx + 20.0, gx + 27.4, gz - 8.9, gz + 8.9), 17.6, 1.0, WOOD_LIGHT, studs=True)
    # south side, back over all that to the lookout under its chin
    _stairs(b, "x", gx + 20.0, gx - 11.0, gz - 8.9, gz - 1.9, 17.6, NEST, w, thick=2.0, rise=1.55, lights="#ffcf7a")
    slab(b, rect(gx - 23.0, gx - 11.0, gz - 8.9, gz + 8.9), NEST, 1.0, WOOD_LIGHT, studs=True)
    _rails(b, rect(gx - 23.0, gx - 11.0, gz - 8.9, gz + 8.9), NEST, "#e23a52", 2.8, gaps={"x+": [(gz - 8.3, gz - 1.9)]}, t=0.6)
    _rails(b, rect(gx + 20.0, gx + 27.4, gz - 8.9, gz + 8.9), 17.6, "#16a27a", 2.8, sides=("x+", "z-", "z+"), t=0.6)
    for (x, z, top) in ((gx + 26.8, gz - 8.2, 16.6), (gx + 26.8, gz + 8.2, 16.6), (gx + 20.6, gz + 8.4, 16.6), (gx + 20.6, gz - 8.4, 16.6), (gx - 11.6, gz - 8.2, NEST - 1.0),
                        (gx - 22.4, gz - 8.2, NEST - 1.0), (gx - 22.4, gz + 8.2, NEST - 1.0), (gx - 11.6, gz + 8.2, NEST - 1.0), (gx + 5.0, gz - 8.4, 23.0)):
        b.box([x, top / 2.0, z], [1.0, top, 1.0], "#8a5a30")
    for x in (gx - 22.4, gx - 11.6):
        for z in (gz - 8.2, gz + 8.2):
            b.box([x, NEST + 5.6, z], [0.8, 11.2, 0.8], "#8a5a30")
    slab(b, rect(gx - 21.0, gx - 10.4, gz - 9.5, gz + 9.5), NEST + 12.0, 0.8, "#ffc21f")
    slab(b, rect(gx - 19.6, gx - 12.0, gz - 7.6, gz + 7.6), NEST + 13.2, 1.2, "#e23a52")
    _sign(b, gx - 11.0, NEST + 1.4, gz + 3.4, 8.0, 1.8, "TAIL OF THE TOWN", "x+", "#e23a52", WHITE, depth=0.2)
    supply_ammo(b, gx - 17.0, NEST, gz + 5.8, facing="z-")
    barrel_spot(b, gx - 14.0, 0.0, gz - 14.0)


# ================================================================ Yeti Cargo
YET = (-88.0, 84.0)
YET_F = 5.6


def _yeti(b: Area, land: Land) -> Craft:
    """Yeti Cargo's freighter with her visor up: you go in through the
    teeth, past the ice, and out of the back into the wreckers' yard."""
    lv, f, hw = YETI, YET_F, 13.0
    c = Craft(b, YET[0], YET[1], "z-")
    u0 = -112.0
    _tube(c, u0, 0.0, f, lv, hw, left=[(-46.0, -36.0)], right=[(-74.0, -62.0)], blank=[(-200.0, 200.0)], glass=False, floor="#5f7f92", leaves=False)
    _roof_text(c, "YETI CARGO", -20.0, f, hw, 3.0, lv.ink)
    for sgn in (-1, 1):
        c.text("ABOMINABLY FAST", -92.0, sgn * hw, f + 5.0, 1.9, "#20588a", depth=0.16)
    # ---- the visor, up: her face is on it
    y = f + 11.4
    for (a, e, w, y0, y1) in ((0.0, 9.0, 12.4, y, y + 6.0), (0.4, 7.4, 11.0, y + 6.0, y + 10.6), (1.0, 5.6, 8.6, y + 10.6, y + 14.0), (1.4, 4.0, 5.4, y + 14.0, y + 16.4)):
        c.box(a, e, -w, w, y0, y1, lv.top)
    for sgn in (-1, 1):                    # eyes, brows
        a, e = sorted((sgn * 2.4, sgn * 7.6))
        c.box(9.0, 9.2, a, e, y + 1.2, y + 5.2, "#ffffff", collide=False)
        a, e = sorted((sgn * 3.0, sgn * 5.2))
        c.box(9.2, 9.4, a, e, y + 1.6, y + 4.0, "#1c2433", collide=False)
        a, e = sorted((sgn * 1.6, sgn * 8.4))
        c.box(8.8, 9.7, a, e, y + 5.2, y + 6.4, "#20588a", collide=False)
    c.box(7.4, 8.2, -2.4, 2.4, y + 7.0, y + 9.0, "#20588a")
    # teeth: icicles over the way in, stumps either side of it
    c.box(-0.6, 0.6, -hw, hw, y - 0.5, y + 0.4, "#e2314a")
    for k in range(9):
        v = -8.8 + k * 2.2
        c.box(-0.4, 0.4, v - 0.8, v + 0.8, y - (2.6 if k % 2 else 1.8), y - 0.5, "#ffffff", collide=False)
    c.pair(-0.6, 0.6, 10.4, hw - 0.1, f, f + 9.4, "#e2314a")
    for k in range(3):
        c.pair(0.6, 1.2, 10.8, 12.4, f + 1.0 + k * 2.8, f + 2.8 + k * 2.8, "#ffffff", collide=False)
    # ---- her tongue: the ramp down to the apron, and the one at the back
    c.flight(12.0, 0.0, -8.0, 8.0, LEVEL, f, "#ff8fa8", rise=1.5, fill=0.0)
    c.flight(u0 - 14.0, u0, -9.6, 9.6, 0.0, f, "#8fb0c0", rise=1.5, fill=-0.3, studs=True)
    land.stand(c.rect(0.0, 12.0, -8.0, 8.0))
    for (a, e, w, y0, y1) in ((-9.0, 0.0, 12.0, f + 9.4, f + 13.0), (-17.0, -9.0, 9.0, f + 10.2, f + 13.2), (-24.0, -17.0, 5.6, f + 11.0, f + 13.2)):
        c.box(u0 + a, u0 + e, -w, w, y0, y1, lv.top)
    _fin(c, u0 - 22.0, f + 13.0, 30.0, (28.0, 14.0), 4.0, 6, lv.fin, "by_yeti", (2.4, 1.4), size=14.0)
    _stabs(c, u0 - 23.0, 1.2, f + 38.0, 4, 5.4, (13.0, 7.0), 2.0, lv.band)
    # the wheels, tucked under
    for u in (-14.0, -58.0, -70.0):
        for v in ((0.0,) if u > -20 else (-9.0, 9.0)):
            _bogie(c, u, v, f - 2.0, d=3.4, pairs=1, wide=3.0, ground=LEVEL if u > -20 else 0.0)
    # ---- the wing across her back: all of it to the west, a stump to the east
    yw = f + 12.6
    for k in range(6):
        c.box(-66.0 - k * 1.2, -46.0 - k * 2.0, -hw - (k + 1) * 8.0 + 13.0 - 4.0, -hw - k * 8.0 + 13.0 - 4.0, yw + 0.24 * k, yw + 2.4 + 0.1 * k, ALU if k % 2 else "#bcc3cd", studs=True, material="metal")
    c.box(-66.0, -46.0, -4.0, 14.0, yw, yw + 2.4, ALU, studs=True, material="metal")
    c.box(-65.6, -46.4, 14.0, 14.5, yw + 0.2, yw + 2.2, "#ff7a1a", collide=False)
    props = []
    for v in (-20.0, -36.0, 9.0 + 0.0):
        if v > 0:
            continue
        c.box(-60.0, -42.0, v - 2.6, v + 2.6, yw - 2.8, yw + 0.24, lv.band)
        c.box(-42.0, -39.6, v - 1.6, v + 1.6, yw - 2.4, yw - 0.2, CHROME, material="metal")
        x, z = c.at(-39.2, v)
        props.append((x, yw - 1.3, z))
    b.rig("boneyard_props", props[0][0], yw, props[0][2], props_path=props, r=7.0, yaw0=math.pi)
    # ---- the hold: ice in blocks, snow by the crate, and somebody in one of them
    for (u, v, w, h, d, text) in ((-20.0, -8.6, 9.0, 6.0, 6.6, "SNOW"), (-31.0, -8.8, 8.0, 7.4, 6.2, "MORE SNOW"), (-24.0, 9.0, 12.0, 5.0, 5.6, "HANDLE WARMLY"),
                                  (-56.0, 8.8, 14.0, 7.0, 6.0, "ICE (WET)"), (-84.0, -8.6, 13.0, 6.4, 6.6, "PENGUINS NO"), (-98.0, 8.8, 14.0, 7.0, 6.2, "SNOW")):
        lo, hi = sorted((math.copysign(hw - 1.1, v), v - math.copysign(d / 2.0, v)))
        c.box(u - w / 2.0, u + w / 2.0, lo, hi, f, f + h, ("#9fd4e8", "#7cc0dc", "#c9ecf6")[int(abs(u)) % 3])
        c.box(u - w / 2.0 - 0.1, u + w / 2.0 + 0.1, lo + 0.1, hi - 0.1, f + h, f + h + 0.4, "#20588a")
        x, z = c.at(u, v - math.copysign(d / 2.0, v))
        _sign(b, x, f + h * 0.55, z, min(w - 1.0, 7.0), 1.8, text, "x+" if v < 0 else "x-", "#20588a", WHITE, depth=0.12)
    x, z = c.at(-74.0, 7.6)
    b.box([x, f + 4.0, z], [6.0, 8.0, 7.0], "#bfeaf8", material="glass", alpha=0.45)
    b.rig("boneyard_iceyeti", x, f + 0.4, z, -math.pi / 2.0)
    for u in (-14.0, -36.0, -58.0, -80.0, -102.0):
        x, z = c.at(u, 0.0)
        strip_light(b, x, z, f + 11.4, 10.0, "z", "#c9f2ff")
    supply_ammo(b, *_xyz(c, -45.0, -10.4, f), facing="x+")
    supply_med(b, *_xyz(c, -90.0, 10.2, f), facing="x-")
    # the mascot, still waving people in; what stops you walking through it
    b.box([-66.0, LEVEL + 5.0, 72.0], [5.0, 10.0, 4.0], WHITE, alpha=0.0)
    b.rig("boneyard_yeti", -66.0, LEVEL, 72.0, math.pi * 0.9)
    return c


# =========================================================== the wreckers' yard
def _scrapheap(b: Area, cx: float, cz: float, rx: float, rz: float, levels: int, rng: random.Random, rise: float = 2.0, top: float = 0.3) -> float:
    """A hill of airliner: every tier a different year's.  You can climb it
    anywhere, a step at a time."""
    y = 0.0
    paints = [c for lv in FLEET for c in (lv.top, lv.band, lv.low)] + [ALU, ALU_DARK, "#b9bec8"]
    for k in range(levels):
        f = 1.0 - (1.0 - top) * k / max(1, levels - 1)
        for r in ellipse_rects(cx, cz, rx * f, rz * f, 7.0, 1.0):
            at = r[0]
            while at < r[1] - 0.01:
                e = at + rng.uniform(7.0, 15.0)
                if r[1] - e < 5.0:
                    e = r[1]
                sunk = 0.0 if rng.random() < 0.7 else 0.18
                slab(b, rect(at, e, r[2], r[3]), y + rise - sunk, rise - sunk, rng.choice(paints), studs=rng.random() < 0.6)
                at = e
        y += rise
    return y


def _hoop(b: Area, x: float, z: float, lv: Livery, deep: float = 5.0, y: float = 0.0, axis: str = "x") -> None:
    """A slice of fuselage stood on its belly, to walk through."""
    c = Craft(b, x, z, "x+" if axis == "x" else "z+")
    for sgn in (-1, 1):
        a, e = sorted((sgn * 8.0, sgn * 9.2))
        c.box(-deep / 2, deep / 2, a, e, y + 0.6, y + 4.6, lv.low)
        c.box(-deep / 2, deep / 2, a, e, y + 4.6, y + 7.8, lv.band)
        c.box(-deep / 2, deep / 2, a, e, y + 7.8, y + 10.4, lv.top)
        a, e = sorted((sgn * 5.6, sgn * 8.2))
        c.box(-deep / 2 + 0.1, deep / 2 - 0.1, a, e, y + 10.4, y + 12.4, lv.top)
    c.box(-deep / 2, deep / 2, -6.0, 6.0, y + 12.4, y + 13.6, lv.top)
    c.box(-deep / 2, deep / 2, -8.4, 8.4, y, y + 0.6, ALU_DARK, material="metal")


def _yard(b: Area, land: Land, rng: random.Random) -> None:
    """The wreckers' yard: the shear that opens airliners like tins, the
    crane that carries off the slices, and hills of what is left."""
    # ---- the Moo Air 100, halfway through being taken apart
    lv, f, hw = MOO, 4.0, 10.0
    zc = 168.0
    c = Craft(b, -150.0, zc, "x+")
    _tube(c, -46.0, 0.0, f, lv, hw, left=[(-14.0, -6.0)], right=[(-30.0, -22.0)], floor="#8fae7a", leaves=False)
    _nose(c, 0.0, f, lv, hw)
    _bulkhead(c, -1.0, f, hw, "#dff2dd")
    _cabin(c, -42.0, -15.0, f, lv, hw, skip=[(1, -1), (2, -1), (3, 1)], carpet="#4aa84e")
    _steps_up(c, (-14.0, -6.0), hw, f, 0.0, 7.0, "#4aa84e")
    _steps_up(c, (-30.0, -22.0), -hw, f, 0.0, 7.0, "#4aa84e")
    # patches, a pink muzzle, horns, a bell -- and an udder where the bogie was
    for (u, sgn, y, w, h) in ((-40.0, 1, 8.6, 6.0, 5.0), (-19.0, 1, 5.4, 5.0, 2.6), (-3.0, 1, 11.6, 4.0, 3.4), (-36.0, -1, 5.6, 7.0, 3.0), (-14.0, -1, 11.4, 6.6, 3.6), (-4.0, -1, 6.4, 5.0, 4.4)):
        lo, hi = sorted((sgn * hw, sgn * (hw + 0.13)))
        c.box(u - w / 2, u + w / 2, lo, hi, y - h / 2, y + h / 2, "#2c2a30", collide=False)
    c.box(14.6, 17.2, -4.4, 4.4, f - 0.4, f + 4.4, "#ff9fb4")
    for v in (-2.0, 2.0):
        c.box(17.2, 17.36, v - 0.7, v + 0.7, f + 1.2, f + 2.8, "#c4607a", collide=False)
    c.pair(3.0, 5.0, 8.4, 11.6, f + 11.0, f + 12.6, "#efe2c8")
    c.pair(3.2, 4.8, 10.4, 11.8, f + 12.6, f + 16.0, "#efe2c8")
    c.box(-26.0, -20.0, -3.4, 3.4, 0.6, f - 2.0, "#ff9fb4")
    c.box(8.0, 10.0, -1.2, 1.2, f - 3.6, f - 1.4, "#f2c83a", material="metal")
    c.text("MOO AIR", -28.0, hw, f + 8.1, 2.4, "#2c2a30", depth=0.16)
    c.text("MOO AIR", -38.4, -hw, f + 8.1, 2.2, "#2c2a30", depth=0.16)
    # the half that has been through: slid back, a slice already off it
    d = Craft(b, -214.0, zc, "x+")
    _tube(d, -30.0, 0.0, f - 1.4, lv, hw, floor="#8fae7a", belly=False)
    d.box(-30.0, 0.0, -8.0, 8.0, 0.0, f - 1.8, ALU_DARK, material="metal")
    _tail(d, -30.0, f - 1.4, lv, hw, stabs=False)
    _bulkhead(d, -30.0, f - 1.4, hw, "#dff2dd")
    d.flight(5.0, 0.0, -8.0, 8.0, 0.0, f - 1.4, ALU_DARK, rise=1.4, fill=0.0)
    # ---- the shear: two towers, a beam, the blade between them (a rig)
    sx = -202.6
    for sgn in (-1, 1):
        zz = zc + sgn * 17.0
        b.box([sx, 17.0, zz], [7.0, 34.0, 6.0], "#f2b02e")
        for k in range(4):
            b.box([sx, 3.0 + k * 9.0, zz], [7.2, 1.8, 6.2], "#26242c")
        b.box([sx, 1.0, zz], [11.0, 2.0, 9.0], CONCRETE_D)
        b.box([sx + 3.7, 12.0, zz], [0.4, 20.0, 2.0], CHROME, material="metal")
    b.box([sx, 36.4, zc], [8.0, 5.0, 44.0], "#f2b02e")
    b.box([sx, 40.4, zc], [6.0, 3.0, 16.0], "#5a6270", material="metal")
    _lettering(b, "ONE TO GO", sx + 4.0, 36.4, zc, "x+", 2.6, "#26242c", depth=0.2)
    _lettering(b, "MIND YOUR HEAD", sx - 4.0, 36.4, zc, "x-", 2.2, "#26242c", depth=0.2)
    slab(b, rect(sx - 1.6, sx + 1.6, zc - 14.0, zc + 14.0), 1.8, 1.8, GUNMETAL, material="metal", studs=True)
    b.rig("boneyard_shear", sx, 0.0, zc, w=27.0, top=33.6, low=3.4)
    for x, z in ((sx + 5.4, zc + 24.0), (sx - 5.4, zc - 24.0)):
        b.box([x, 3.0, z], [0.6, 6.0, 0.6], GUNMETAL, material="metal")
        b.box([x, 6.4, z], [1.4, 0.9, 1.4], "#ff4a3a", material="neon")
    # ---- the crane: a lattice mast, its arm out over the yard
    mx, mz, mh = -244.0, 218.0, 54.0
    b.box([mx, 2.0, mz], [16.0, 4.0, 16.0], CONCRETE_D, studs=True)
    for dx in (-2.6, 2.6):
        for dz in (-2.6, 2.6):
            b.box([mx + dx, 4.0 + (mh - 4.0) / 2.0, mz + dz], [0.9, mh - 4.0, 0.9], "#e2452f")
    for k in range(9):
        y = 11.0 + k * 4.8
        b.box([mx, y, mz + (2.6 if k % 2 else -2.6)], [6.0, 0.7, 0.7], "#e2452f", collide=False)
        b.box([mx + (2.6 if k % 2 else -2.6), y + 2.4, mz], [0.7, 0.7, 6.0], "#e2452f", collide=False)
    b.box([mx, mh + 1.0, mz], [7.4, 2.0, 7.4], "#5a6270", material="metal")
    b.box([mx + 4.8, mh - 3.0, mz], [4.6, 6.0, 5.0], "#f2b02e")
    b.box([mx + 7.14, mh - 2.6, mz], [0.1, 3.4, 4.0], "#1c2433", collide=False)
    for dz in (-1.8, 1.8):
        b.box([mx + 24.0, mh + 2.6, mz + dz], [84.0, 0.9, 0.9], "#e2452f", collide=False)
    b.box([mx + 24.0, mh + 6.4, mz], [82.0, 0.9, 0.9], "#e2452f", collide=False)
    for k in range(14):
        b.box([mx - 15.0 + k * 6.0, mh + 4.4, mz], [0.6, 3.6, 3.6 if k % 2 else 0.6], "#e2452f", collide=False)
    b.box([mx - 15.0, mh + 0.4, mz], [7.0, 5.0, 5.0], CONCRETE_D, collide=False)
    b.rig("boneyard_crane", mx + 44.0, mh + 2.0, mz, reach=30.0)
    # ---- hills of it
    _scrapheap(b, -248.0, 126.0, 27.0, 17.0, 5, rng)
    _scrapheap(b, -150.0, 247.0, 34.0, 24.0, 8, rng)
    supply_ammo(b, -144.0, 16.0, 250.0, facing="z-")
    th = Craft(b, -154.0, 248.0, "x-")
    _seats(th, 0.0, -2.4, 2.4, 16.0, "#d8262e", "#ffcf4a")
    th.box(-3.0, 3.4, -3.4, 3.4, 15.9, 16.24, "#f2c83a")
    b.box([-151.4, 21.4, 248.0], [0.6, 2.0, 5.4], "#f2c83a")
    for dz in (-2.0, 0.0, 2.0):
        b.box([-151.4, 23.2, 248.0 + dz], [0.6, 1.8, 0.8], "#f2c83a")
    land.stand(rect(-184.0, -116.0, 223.0, 271.0))
    # ---- the hoops: slices waiting for a buyer
    for k, lv2 in enumerate((FLAMINGO, SUNNY, ZEPHYR, OWL, HARROW, FIESTA)):
        _hoop(b, -222.0 + k * 13.0, 120.0 - (k % 2) * 1.0, lv2)
    # ---- the cubes that come out of the other end of the business
    for (x, z, y, k) in ((-268.0, 160.0, 0.0, 0), (-268.0, 167.0, 0.0, 4), (-261.4, 160.4, 0.0, 7), (-268.0, 163.4, 6.0, 2), (-262.0, 252.0, 0.0, 5), (-268.6, 252.6, 0.0, 9),
                         (-265.0, 259.4, 0.0, 1), (-265.4, 254.6, 6.0, 6)):
        lv2 = FLEET[k]
        b.box([x, y + 3.0, z], [6.0, 6.0, 6.0], lv2.band)
        b.box([x, y + 3.0, z], [6.1, 1.4, 6.1], lv2.top, collide=False)
        b.box([x + 1.2, y + 3.0, z], [1.2, 6.16, 6.16], ALU, collide=False, material="metal")
    # ---- the office: a hut, a scale, a promise
    house_ = rect(-134.0, -116.0, 126.0, 142.0)
    building(b, house_, 0.0, 11.0, "#2f8f6b", t=1.0, roof_colour="#e2452f", eave=1.0, floor_colour="#c9b48c", doors={"x-": [(130.0, 138.0, 9.6)], "x+": [(130.0, 138.0, 9.6)]},
             windows={"z-": [(-130.0, -120.0, 4.4, 8.4)], "z+": [(-130.0, -120.0, 4.4, 8.4)]}, glass=True, lights=WARM)
    for side in ("x-", "x+"):
        threshold(b, house_, side, (130.0, 138.0), t=1.0)
    land.stand(house_)
    b.box([-125.0, 15.0, 126.6], [0.8, 6.0, 0.8], GUNMETAL, material="metal")
    _sign(b, -125.0, 19.6, 126.4, 16.0, 4.0, "WE BUY JETS  CASH OR SCRAP", "z-", "#f2b02e", "#26242c", solid=True, depth=0.6)
    slab(b, rect(-129.0, -121.0, 139.6, 141.0), 3.6, 3.2, WOOD)
    for (x, z) in ((-176.0, 142.0), (-120.0, 152.0), (-214.0, 200.0)):
        barrel_spot(b, x, 0.0, z)
    # spare engines in cradles, a row of wheels
    for k, (x, z, col) in enumerate(((-176.0, 206.0, WHITE), (-160.0, 206.0, "#2b41b0"), (-144.0, 206.0, "#ff8fb8"))):
        c2 = Craft(b, x, z, "z-")
        _pod(c2, 8.0, 0.0, 5.0, 4.2, 14.0, col, fan="none")
        b.box([x, 0.6, z], [9.0, 1.2, 10.0], WOOD_DARK)
    for k in range(6):
        b.cyl([-206.0 + k * 1.9, 2.4, 236.0], [4.8, 1.7, 4.8], RUBBER, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    slab(b, rect(-207.0, -195.4, 234.2, 237.8), 3.8, 3.8, RUBBER)


# ================================================================== the mesa
MESA_TOPS = (8.0, 16.0, 26.0, 36.0)
SLOT = rect(190.0, 201.0, 118.0, 212.0)            # Echo Canyon, a way in at the foot of it
CAVE = rect(180.0, 224.0, 212.0, 246.0)            # and what it leads to


def _mesa(b: Area, land: Land, rng: random.Random) -> None:
    """The mesa at the end of the world: four storeys of red stone, cut
    stairs up the front of it, a crack you can walk into, and the two best
    seats in the house on top."""
    e = NEAR
    shapes = (
        (0.0, 8.0, [rect(100.0, e, 132.0, e), rect(112.0, 176.0, 124.0, 132.0), rect(208.0, 262.0, 122.0, 132.0)]),
        (8.0, 16.0, [rect(122.0, e, 150.0, e), rect(140.0, 184.0, 142.0, 150.0), rect(214.0, 280.0, 140.0, 150.0)]),
        (16.0, 26.0, [rect(144.0, e, 172.0, e), rect(156.0, 230.0, 164.0, 172.0)]),
        (26.0, 36.0, [rect(166.0, e, 194.0, e), rect(180.0, 250.0, 186.0, 194.0)]),
    )
    # what is cut out of it: the canyon, the cave (to the third shelf), the stair in the back of it
    shaft = rect(224.0, 252.0, 212.0, 228.0)
    # stairs up the outside, cut a flight a shelf, zigzag
    cuts = ((rect(108.0, 122.0, 150.0, 158.0)),)
    for k, (y0, y1, rects) in enumerate(shapes):
        bands = ((0.0, 0.42), (0.42, 0.74), (0.74, 1.0))
        holes = [SLOT] + ([CAVE] if y0 < 16.0 else []) + [shaft]
        for j, (fa, fb) in enumerate(bands):
            ya, yb = y0 + (y1 - y0) * fa, y0 + (y1 - y0) * fb
            inset = j * 0.7
            colour = STRATA[(k * 2 + j) % len(STRATA)] if j < 2 else ("#e8a468", "#f0b478", "#e8a468", "#f4c088")[k]
            done: List[Rect] = []
            for r in rects:
                q = rect(r[0] + inset, r[1] - (inset if r[1] < e else 0.0), r[2] + inset, r[3] - (inset if r[3] < e and r is not rects[0] else 0.0))
                if r is not rects[0]:
                    q = rect(q[0], q[1], q[2], rects[0][2] + inset)
                for p in carve(q, done + holes):
                    slab(b, p, yb, yb - ya, colour, studs=j == 2)
                done.append(q)
    for r in shapes[0][2]:
        land.stand(r)
    # ---- the cut stairs: apron to shelf to shelf to shelf to the top
    st = "#f4cf98"
    flight(b, "x", 87.4, 101.4, 160.0, 168.0, 0.0, 8.0, st, rise=1.6, fill=0.0, studs=True)
    flight(b, "z", 176.0, 189.0, 112.0, 120.0, 8.0, 16.0, st, rise=1.6, fill=8.0, studs=True)
    slab(b, rect(112.0, 123.4, 189.0, 197.0), 16.0, 8.0, st, studs=True)
    flight(b, "z", 200.0, 216.4, 134.0, 142.0, 16.0, 26.0, st, rise=1.6, fill=16.0, studs=True)
    slab(b, rect(134.0, 145.4, 216.4, 224.4), 26.0, 10.0, st, studs=True)
    flight(b, "z", 226.0, 242.4, 156.0, 164.0, 26.0, 36.0, st, rise=1.6, fill=26.0, studs=True)
    slab(b, rect(156.0, 167.4, 242.4, 250.4), 36.0, 10.0, st, studs=True)
    # ---- the best seats in the house: 1A and 1B, facing it
    y = 36.0
    for (z, lab) in ((212.0, "1A"), (217.4, "1B")):
        slab(b, rect(171.0, 175.0, z - 2.2, z + 2.2), y + 1.9, 1.9, "#d9862f")
        slab(b, rect(175.0, 176.2, z - 2.2, z + 2.2), y + 5.4, 5.4, "#c8742a")
        for s in (-2.6, 2.2):
            slab(b, rect(171.4, 175.6, z + s, z + s + 0.4), y + 2.9, 2.9, "#7a4a2a")
        _sign(b, 176.2, y + 4.4, z, 1.6, 1.2, lab, "x+", "#f7f3ea", "#d8262e", depth=0.08)
    slab(b, rect(171.6, 174.0, 214.2, 215.2), y + 2.0, 2.0, "#7a4a2a")
    b.box([172.8, y + 2.5, 214.7], [0.5, 1.0, 0.5], "#58d8ff", material="neon", collide=False)
    slab(b, rect(171.4, 174.2, 221.4, 223.8), y + 2.0, 2.0, "#2f8fd8")
    slab(b, rect(171.2, 174.4, 221.2, 224.0), y + 2.4, 0.4, WHITE)
    b.rig("boneyard_scope", 169.8, y, 205.0, -math.pi / 2.0)
    slab(b, rect(169.4, 170.2, 204.6, 205.4), y + 3.4, 3.4, GUNMETAL, material="metal")
    # the radome, on its drum, where the airpark used to look for weather
    _drum(b, 252.0, y, 250.0, 11.0, 6.0, WHITE)
    _drum(b, 252.0, y + 6.0, 250.0, 12.0, 0.6, TOMATO)
    for k, (r, h) in enumerate(((11.0, 5.0), (10.0, 4.0), (7.4, 3.0), (4.0, 1.6))):
        yy = y + 6.6 + (0.0, 5.0, 9.0, 12.0)[k]
        b.box([252.0, yy + h / 2.0, 250.0], [r * 2.0, h, r * 1.3], "#f4efe6")
        b.box([252.0, yy + h / 2.0, 250.0], [r * 1.3, h - 0.12, r * 2.0], "#e6e0d6")
    # ---- Echo Canyon and the cave: somebody's hideout, somebody's biplane
    cx0, cx1, cz0, cz1 = CAVE
    slab(b, rect(SLOT[0], SLOT[1], SLOT[2] + 6.0, SLOT[3]), 0.3, 0.3, SAND_LO, studs=True)
    slab(b, CAVE, 0.3, 0.3, "#d8a878", studs=True)
    for x, z in ((186.0, 218.0), (218.0, 241.0), (187.0, 241.0)):
        b.box([x, 3.4, z], [0.8, 6.8, 0.8], WOOD_DARK)
        b.box([x, 7.3, z], [1.6, 1.4, 1.6], "#ffb04a", material="neon")
    for z in (134.0, 152.0, 170.0, 188.0, 204.0):
        b.box([SLOT[0] + 0.3, 6.6, z], [0.6, 1.2, 1.2], "#ffb04a", material="neon", collide=False)
    _biplane(b, 202.0, 0.3, 229.0)
    # an aeroplane and a small person waving at it, scratched on the wall a very long time ago
    for (x, yy, w, h) in ((207.0, 8.6, 9.0, 0.5), (205.0, 8.6, 1.0, 5.0), (210.8, 9.2, 0.6, 2.4), (214.6, 5.0, 0.5, 3.0), (214.6, 6.9, 1.2, 1.0), (216.0, 6.4, 1.8, 0.4), (213.6, 5.6, 1.4, 0.4)):
        b.box([x, yy, cz1 - 0.06], [w, h, 0.12], "#f8e2bc", collide=False)
    for k, (dx, dz, c) in enumerate(((0.0, 0.0, "#e0a83a"), (2.4, 0.4, "#c8a23a"), (1.2, 2.0, "#e0a83a"))):
        slab(b, rect(182.0 + dx, 184.2 + dx, 224.0 + dz, 225.6 + dz), 1.7 + 0.1 * k, 1.4 + 0.1 * k, c, material="metal")
    # the stair in the back of the cave, up inside the rock to the top
    _spiral_up(b, shaft, 0.3, 36.0)
    supply_ammo(b, 215.0, 0.3, 215.0, facing="z+")
    supply_ammo(b, 186.0, y, 226.0, facing="x-")
    barrel_spot(b, 196.0, 0.3, 208.0)


def _drum(b: Area, x: float, y: float, z: float, r: float, h: float, colour: str) -> None:
    """A big round thing, in blocks: eight-sided, and solid where it looks it."""
    k = 0.44
    b.box([x, y + h / 2.0, z], [r * 2.0, h, r * k * 2.0], colour)
    for s in (-1, 1):
        b.box([x, y + h / 2.0, z + s * r * (k + 0.74) / 2.0], [r * 1.48, h, r * (0.74 - k)], colour)
        b.box([x, y + h / 2.0, z + s * r * 0.87], [r * k * 2.0, h, r * 0.26], colour)


def _spiral_up(b: Area, shaft: Rect, y0: float, y1: float) -> None:
    """Back and forth up a shaft in the rock, five flights of it, in by the
    cave and out into the light."""
    x0, x1, z0, z1 = shaft
    slab(b, shaft, y0, y0, "#d8a878", studs=True)
    n, land_, lane = 5, 7.4, (z1 - z0) / 2.0
    dy = (y1 - y0) / n
    tread = "#c98a5a"
    for k in range(n):
        ya, yb = y0 + dy * k, y0 + dy * (k + 1)
        lo, hi = (z0, z0 + lane - 0.4) if k % 2 == 0 else (z0 + lane + 0.4, z1)
        near, far = (x0 + land_, x1 - land_) if k % 2 == 0 else (x1 - land_, x0 + land_)
        _stairs(b, "x", near, far, lo, hi, ya, yb, tread, thick=1.8, rise=1.5, lights="#ffb04a")
        end = rect(x1 - land_, x1, z0, z1) if k % 2 == 0 else rect(x0, x0 + land_, z0, z1)
        if k < n - 1:
            slab(b, end, yb, 1.4, tread, studs=True)
        else:
            slab(b, rect(end[0], end[1], z0, z0 + lane), yb, 1.4, tread, studs=True)
    for k in range(4):
        b.box([x0 + 0.3 if k % 2 else x1 - 0.3, 4.6 + k * 7.14, (z0 + z1) / 2.0], [0.6, 1.4, 1.4], "#ffb04a", material="neon")
    _rails(b, rect(x0 - 0.6, x1 + 0.6, z0 - 0.6, z1 + 0.6), y1, "#8a5a30", 2.6, gaps={"z-": [(x1 - land_, x1)]}, t=0.6)


def _biplane(b: Area, x: float, y: float, z: float) -> None:
    """The first aeroplane that ever landed here, and never left."""
    c = Craft(b, x, z, "x-")
    red, cream = "#e2452f", "#f6ead2"
    c.box(-11.0, 5.0, -1.5, 1.5, y + 2.6, y + 5.6, red)
    c.box(5.0, 7.0, -1.9, 1.9, y + 2.3, y + 5.9, CHROME, material="metal")
    c.box(-14.0, -11.0, -0.9, 0.9, y + 3.2, y + 5.2, red)
    c.box(-15.0, -11.6, -4.6, 4.6, y + 4.4, y + 4.8, cream)
    c.box(-15.4, -12.4, -0.3, 0.3, y + 5.2, y + 8.4, cream)
    for yy in (2.4, 8.0):
        c.box(-1.0, 4.0, -12.0, 12.0, y + yy, y + yy + 0.5, cream)
    for v in (5.6, 10.0):
        c.pair(0.2, 0.6, v - 0.2, v + 0.2, y + 2.9, y + 8.0, WOOD_DARK)
        c.pair(3.0, 3.4, v - 0.2, v + 0.2, y + 2.9, y + 8.0, WOOD_DARK)
    c.box(-4.2, -1.6, -0.9, 0.9, y + 5.6, y + 6.4, "#26242c")
    c.box(7.0, 7.4, -0.3, 0.3, y + 0.8, y + 7.4, WOOD, collide=False)
    c.pair(2.0, 4.0, 1.7, 2.5, y, y + 2.0, RUBBER)
    c.box(-13.6, -12.8, -0.3, 0.3, y, y + 3.2, RUBBER)


# ======================================================== First Class Trailer Park
def _trailers(b: Area, land: Land) -> None:
    """First Class Trailer Park: legroom, at last."""
    y = 0.8
    land.lay(rect(114.0, 272.0, 84.0, 116.0), y, "#f0cf96", studs=True)
    land.lay(rect(92.0, 280.0, 66.0, 76.0), 0.3, "#d8b888", lit=True)
    homes = ((128.0, HARROW, "ROW 1"), (174.0, FLAMINGO, "ROW 2"), (220.0, OWL, "ROW 3"))
    for k, (x, lv, name) in enumerate(homes):
        c = _hull(b, land, x + 28.0, 104.0, "x+", 28.0, lv, right=[(-18.0, -10.2)], left=[(-11.0, -3.2)] if k == 1 else [(-26.0, -18.2)], ends=(None, None),
                  f=y + 1.2, ground=y, floor="#c9a878", leaves=False)
        land.stand(c.rect(-28.2, 0.2, -10.0, 10.0), y)
        f = y + 1.2
        c.text(name, -5.0, -10.0, f + 8.1, 1.8, lv.ink if lv is not OWL else "#ffd76a", depth=0.16)
        # a deck, an awning on oars, a mat
        slab(b, rect(x + 6.0, x + 22.0, 87.0, 94.0), f, 1.2, WOOD_LIGHT, studs=True)
        _awning(c, -22.0, -6.0, -10.0, f + 9.4, 6.4, (lv.band, WHITE))
        for xx in (x + 6.6, x + 21.4):
            b.box([xx, f + 3.9, 87.8], [0.5, 7.8, 0.5], WOOD)
        # indoors: a bunk, a table for two, a stove, last year's calendar
        c.box(-27.0, -21.6, -8.8, -4.4, f, f + 1.8, "#f7f3ea")
        c.box(-27.0, -23.6, -8.9, -4.3, f + 1.8, f + 2.2, lv.band, collide=False)
        c.box(-7.0, -2.0, -8.9, -6.6, f, f + 3.4, "#dfe5ea", material="metal")
        c.box(-6.4, -4.4, -8.6, -7.0, f + 3.4, f + 4.6, CASES[k * 3 % 11])
        c.box(-15.4 - 0.4, -13.0, 5.0, 8.9, f, f + 2.8, WOOD)
        _seats(c, -17.6 - 0.6, 5.0, 8.8, f, lv.seat)
        strip_light(b, x + 14.0, 104.0, f + 11.4, 18.0, "x", "#ffd9a0")
        # the yard: a grill made of a burner can, two birds that came with the place
        b.cyl([x + 28.6, y + 1.6, 90.0], [2.6, 2.0, 2.6], GUNMETAL, material="metal")
        b.box([x + 28.6, y + 0.4, 90.0], [1.0, 0.8, 1.0], GUNMETAL)
        b.cyl([x + 28.6, y + 2.66, 90.0], [2.2, 0.14, 2.2], "#ff7a2a", material="neon", collide=False)
        for (dx, dz) in ((-3.0, 88.0), (-5.4, 91.0)):
            _lawn_flamingo(b, x + dx, y, dz)
    b.rig("boneyard_washing", 158.0, y + 9.0, 96.0, x1=172.0, n=5)
    for xx in (158.0, 172.0):
        b.box([xx, y + 4.7, 96.0], [0.6, 9.4, 0.6], WOOD_DARK)
    b.rig("boneyard_dish", 188.0, y + 13.8, 104.0)
    # the lane: a wheel, ten extinguishers
    land.lay(rect(256.0, 266.0, 86.0, 114.0), y + 0.3, "#c98a4a", base=y)
    for r in (rect(255.0, 256.0, 86.0, 114.0), rect(266.0, 267.0, 86.0, 114.0)):
        slab(b, r, y + 0.9, 0.9, "#1f8f96")
    for i in range(4):
        for j in range(i + 1):
            x, z = 261.0 + (j - i / 2.0) * 1.9, 107.0 + i * 1.8
            b.cyl([x, y + 1.7, z], [1.1, 2.8, 1.1], "#e2452f")
            b.box([x, y + 3.4, z], [0.7, 0.6, 0.7], "#26242c", collide=False)
    b.rig("boneyard_bowling", 261.0, y + 0.3, 88.0, z1=106.0)
    # the way in: a gate made of a tailplane
    b.box([98.0, 7.0, 64.0], [1.4, 14.0, 1.4], CHROME, material="metal")
    b.box([98.0, 7.0, 78.0], [1.4, 14.0, 1.4], CHROME, material="metal")
    slab(b, rect(96.6, 99.4, 62.0, 80.0), 16.0, 2.0, ALU, material="metal")
    _sign(b, 97.3, 12.4, 71.0, 13.4, 2.6, "FIRST CLASS TRAILER PARK", "x-", "#e2452f", WHITE, depth=0.3)
    supply_ammo(b, 206.0, y, 92.0, facing="z-")
    supply_med(b, 236.0, 2.0, 111.0, facing="z-")
    barrel_spot(b, 168.0, y, 88.0)


def _lawn_flamingo(b: Area, x: float, y: float, z: float) -> None:
    """A plastic flamingo, square about the edges."""
    pink = "#ff6f9f"
    b.box([x, y + 1.2, z], [0.2, 2.4, 0.2], GUNMETAL, collide=False)
    b.box([x, y + 2.9, z], [2.0, 1.1, 0.9], pink)
    b.box([x + 1.1, y + 3.9, z], [0.4, 2.0, 0.4], pink, collide=False)
    b.box([x + 1.4, y + 4.9, z], [0.9, 0.6, 0.5], pink, collide=False)
    b.box([x + 2.0, y + 4.7, z], [0.4, 0.4, 0.4], "#26242c", collide=False)


# ============================================================== the gear wood
def _gearwood(b: Area, land: Land, rng: random.Random) -> None:
    """The gear wood: undercarriage planted wheels-up, forty legs of it.  In
    the middle something welded out of what was left over is sitting on
    three radomes, and has been known to turn its head."""
    nest = (232.0, -246.0)
    k = 0
    for i in range(12):
        for j in range(4):
            x = 100.0 + i * 15.6 + (j % 2) * 7.0
            z = -271.0 + j * 17.0 + ((i * 7 + j * 3) % 5) * 1.1
            if math.hypot(x - nest[0], (z - nest[1]) * 1.2) < 24.0 or x > 274.0 or (i * 5 + j * 3) % 7 == 3:
                continue
            h = 11.0 + ((i * 3 + j * 5) % 6) * 1.7
            b.box([x, h / 2.0, z], [1.5, h, 1.5], CHROME if k % 3 else "#e0a83a", material="metal")
            b.box([x, 1.0, z], [3.6, 2.0, 3.6], STRATA[k % 6])
            b.box([x, h * 0.55, z + 0.9], [0.8, h * 0.5, 0.6], GUNMETAL, material="metal", collide=False)
            along = k % 2 == 0
            pairs = 2 if k % 4 else 3
            b.box([x, h + 0.5, z], [pairs * 4.4 if along else 1.2, 1.0, 1.2 if along else pairs * 4.4], GUNMETAL, material="metal")
            for p in range(pairs):
                for sgn in (-1, 1):
                    o = (p - (pairs - 1) / 2.0) * 4.6
                    dx, dz = (o, sgn * 1.7) if along else (sgn * 1.7, o)
                    b.cyl([x + dx, h + 1.6, z + dz], [4.4, 1.6, 4.4], RUBBER, r=[math.pi / 2.0, 0.0, 0.0] if along else [0.0, 0.0, math.pi / 2.0], collide=False)
            k += 1
    # ---- the mound, the nest, the bird
    nx, nz = nest
    y = 0.0
    for q, (f, c) in enumerate(((1.0, STRATA[4]), (0.82, SAND_LO), (0.66, STRATA[2]), (0.52, SAND_HI))):
        for r in ellipse_rects(nx, nz, 21.0 * f, 18.0 * f, 4.0, 1.0):
            slab(b, r, y + 1.8, 1.8, c, studs=True)
        y += 1.8
    for s in range(10):
        a = math.pi * 2.0 * s / 10.0
        px, pz = nx + math.cos(a) * 7.4, nz + math.sin(a) * 6.6
        if abs(math.sin(a)) < 0.7 and math.cos(a) < 0:
            continue
        b.box([px, y + 0.8, pz], [4.4, 1.6, 3.4], ("#8a5a30", "#a87040", "#6f4a28")[s % 3])
        b.box([px + 0.6, y + 1.9, pz], [3.6, 0.7, 2.4], ("#c98a4a", "#8a5a30")[s % 2])
    for (dx, dz, sz) in ((-1.0, -3.2, 1.0), (1.8, 2.8, 1.1)):
        for (w, ya, yb) in ((2.4, 0.0, 0.8), (3.0, 0.8, 2.4), (2.2, 2.4, 3.4), (1.2, 3.4, 4.0)):
            b.box([nx + dx, y + (ya + yb) / 2.0 * sz, nz + dz], [w * sz, (yb - ya) * sz, w * sz], "#f7f3ea" if ya != 0.8 else "#eee4d4")
    red, gold, teal = "#e2452f", "#f2b02e", "#1f8f96"
    bx = nx + 6.6
    for dz in (-1.8, 1.8):
        b.box([bx, y + 2.4, nz + dz], [1.0, 4.8, 1.0], gold)
        b.box([bx - 1.2, y + 0.3, nz + dz], [3.4, 0.6, 2.0], gold)
    b.box([bx + 0.6, y + 8.0, nz], [6.4, 6.4, 6.4], red)
    b.box([bx - 2.8, y + 8.4, nz], [0.6, 5.0, 4.4], gold)
    b.box([bx + 0.4, y + 12.4, nz], [4.0, 2.6, 4.0], teal)
    for sgn in (-1, 1):
        for w in range(4):
            b.box([bx + 1.2 + w * 0.5, y + 10.6 + w * 1.8, nz + sgn * (5.2 + w * 3.4)], [4.6 - w * 0.6, 2.4, 3.8], (red, gold, teal, WHITE)[w])
            b.box([bx + 1.2 + w * 0.5, y + 8.0 + w * 1.74, nz + sgn * (5.2 + w * 3.4)], [3.0 - w * 0.4, 3.0, 2.6], (gold, teal, red, gold)[w])
    for w in range(3):
        b.box([bx + 5.0 + w * 1.6, y + 7.0 - w * 0.8, nz], [2.0, 1.2, 4.0 + w * 1.6], (gold, teal, red)[w])
    b.rig("boneyard_thunderbird", bx - 0.2, y + 13.7, nz, -math.pi / 2.0)
    supply_ammo(b, 214.0, 0.0, -222.0, facing="z-")
    barrel_spot(b, 190.0, 0.0, -240.0)


# ============================================================= along the road out
def _roadside(b: Area, land: Land, rng: random.Random) -> None:
    """Long-term parking (very), the tank farm, and the gate."""
    # ---- the lot
    land.lay(rect(104.0, 196.0, -154.0, -112.0), 0.3, "#8a7a7e")
    for k in range(9):
        x = 108.0 + k * 10.0
        slab(b, rect(x - 0.25, x + 0.25, -152.0, -138.0), 0.33, 0.03, PAINT, collide=False)
        slab(b, rect(x - 0.25, x + 0.25, -128.0, -114.0), 0.33, 0.03, PAINT, collide=False)
    from .kit import car as sedan
    for (k, z, c, w) in ((0, -145.0, "#e2452f", 0), (2, -145.0, "#1f8f96", 0), (3, -145.0, "#f2b02e", 0), (6, -145.0, "#8a7a5a", 1), (1, -121.0, "#ff8fb8", 0), (4, -121.0, "#5b3ba2", 0), (7, -121.0, "#f7f3ea", 0)):
        sedan(b, 113.0 + k * 10.0, z, along="z", colour=c, y=0.3, wrecked=bool(w))
        slab(b, rect(113.0 + k * 10.0 - 2.3, 113.0 + k * 10.0 + 2.3, z - 5.0, z + 5.0), 0.42, 0.12, "#d8b48a", collide=False)
    slab(b, rect(100.0, 104.0, -118.0, -112.0), 9.0, 9.0, "#f2b02e")
    slab(b, rect(99.0, 105.0, -119.0, -111.0), 9.8, 0.8, "#e2452f")
    b.box([99.96, 5.0, -115.0], [0.08, 3.6, 4.0], "#26343e", collide=False)
    b.box([102.0, 12.6, -115.0], [0.8, 5.6, 0.8], GUNMETAL, material="metal")
    _sign(b, 102.0, 17.4, -114.6, 14.0, 4.0, "LONG TERM PARKING (VERY)", "z+", "#1f8f96", WHITE, solid=True, depth=0.6)
    # ---- the tanks: what the crew asked for
    for (x, z, c, word) in ((216.0, -144.0, "#e2452f", "TOMATO JUICE"), (242.0, -124.0, "#8a5a30", "COFFEE"), (262.0, -146.0, "#f2b02e", "JET FUEL")):
        _drum(b, x, 0.0, z, 10.0, 4.4, c)
        _drum(b, x, 4.4, z, 10.2, 0.8, WHITE)
        _drum(b, x, 5.2, z, 10.0, 10.0, c)
        _drum(b, x, 15.2, z, 10.5, 0.7, WHITE)
        _sign(b, x, 10.0, z + 10.0, 8.6, 2.6, word, "z+", WHITE, c if c != "#f2b02e" else "#8a5a10", solid=True, depth=0.3)
    for (xa, za, xb, zb) in ((226.0, -143.0, 233.0, -128.0), (252.0, -128.0, 254.0, -138.0)):
        slab(b, rect(min(xa, xb), max(xa, xb), za - 0.4, za + 0.4), 3.2, 0.8, CHROME, material="metal")
        slab(b, rect(xb - 0.4, xb + 0.4, min(za, zb), max(za, zb)), 3.2, 0.8, CHROME, material="metal")
    van_ = rect(206.0, 230.0, -119.0, -112.0)
    slab(b, rect(206.0, 223.0, -119.0, -112.4), 9.0, 6.0, WHITE)
    slab(b, rect(206.4, 222.6, -118.4, -113.0), 9.8, 0.8, "#e2452f")
    slab(b, rect(224.0, 230.0, -118.6, -112.8), 7.6, 6.2, "#e2452f")
    b.box([230.04, 5.8, -115.7], [0.08, 2.4, 5.0], "#26343e", collide=False)
    slab(b, rect(206.2, 229.8, -117.8, -113.6), 2.99, 1.79, GUNMETAL, material="metal")
    for x in (209.0, 213.0, 220.0, 227.0):
        slab(b, rect(x - 1.5, x + 1.5, -119.0, -112.4), 1.2, 1.2, RUBBER)
        for z in (-118.6, -112.8):
            b.cyl([x, 1.7, z], [3.4, 1.0, 3.4], RUBBER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _sign(b, 214.5, 6.4, -112.4, 13.0, 2.4, "IN-FLIGHT MEALS", "z+", WHITE, "#e2452f", depth=0.12)
    for (x, z) in ((236.0, -140.0), (252.0, -134.0), (176.0, -116.0)):
        barrel_spot(b, x, 0.0 if x > 200 else 0.3, z)
    # ---- the gate out: an arch of two props, the barrier, the hut
    for z in (-108.6, -87.4):
        b.box([274.0, 8.0, z], [2.4, 16.0, 2.4], CHROME, material="metal")
        b.box([274.0, 1.0, z], [4.4, 2.0, 4.0], TOMATO)
    b.box([274.0, 17.4, -98.0], [2.0, 3.6, 25.0], TOMATO)
    _sign(b, 273.0, 17.4, -98.0, 22.0, 2.8, "LEAVING FINAL APPROACH", "x-", TOMATO, WHITE, depth=0.16)
    _sign(b, 275.0, 17.4, -98.0, 22.0, 2.8, "WELCOME BACK SEATBACKS UP", "x+", TOMATO, WHITE, depth=0.16)
    b.rig("boneyard_barrier", 271.0, 3.4, -107.0, 0.0, length=16.0)
    slab(b, rect(262.0, 270.0, -88.6, -81.0), 9.0, 9.0, "#1f8f96")
    slab(b, rect(261.0, 271.0, -89.6, -80.0), 9.8, 0.8, "#f6ead2")
    b.box([266.0, 5.6, -88.66], [5.0, 3.0, 0.12], "#ffe2a8", material="neon", collide=False)
    # ---- the road's own furniture
    for x in range(106, 268, 12):
        slab(b, rect(float(x), x + 5.0, -98.3, -97.7), LEVEL + 0.03, 0.03, "#f6b82a", collide=False)
    for x in (120.0, 196.0, 244.0):
        _gear_lamp(b, x, 0.0, -87.0, "z-")
    b.box([140.0, 5.0, -108.4], [0.7, 10.0, 0.7], GUNMETAL, material="metal")
    _sign(b, 140.0, 8.6, -108.0, 9.0, 3.2, "NEXT SERVICES: NONE", "z+", "#2f8f6b", WHITE, solid=True, depth=0.3)


def _gear_lamp(b: Area, x: float, y: float, z: float, arm: str = "", h: float = 13.0) -> None:
    """A street lamp that used to be a nose wheel."""
    b.box([x, y + h / 2.0, z], [0.9, h, 0.9], CHROME, material="metal")
    b.box([x, y + 0.8, z], [2.4, 1.6, 2.4], RUBBER)
    dx, dz = {"": (0.0, 0.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0), "z+": (0.0, 1.0), "z-": (0.0, -1.0)}[arm]
    if arm:
        b.box([x + dx * 1.8, y + h - 0.3, z + dz * 1.8], [3.6 if dx else 0.6, 0.6, 3.6 if dz else 0.6], CHROME, material="metal")
    b.box([x + dx * 3.6, y + h - 0.5, z + dz * 3.6], [2.4, 1.0, 2.4], GUNMETAL, material="metal")
    b.box([x + dx * 3.6, y + h - 1.14, z + dz * 3.6], [1.9, 0.3, 1.9], "#ffe2a8", material="neon", collide=False)


# ============================================================ out on the lake bed
def _washme(b: Area, land: Land) -> None:
    """Nobody has washed her."""
    lv = Livery("ZEPHYR", "#cfae8a", "#a98a68", "#d8bc98", ["#a98a68", "#b89a76", "#c8ac88", "#d8c09c"], "by_zephyr", "#fff4dc", "#a98a68", "#c8ac88", "#a08a70")
    c = Craft(b, -50.0, -248.0, "x+")
    y, L = 0.0, 46.0
    for (hw, y0, y1, col) in ((7.6, 0.0, 1.6, lv.belly), (9.6, 1.6, 6.0, lv.low), (9.7, 6.0, 9.0, lv.band), (9.6, 9.0, 12.0, lv.top), (7.0, 12.0, 14.4, lv.top)):
        c.box(-L, 0.0, -hw, hw, y0, y1, col)
    for k in range(6):
        for sgn in (-1, 1):
            a, e = sorted((sgn * 9.7, sgn * 9.8))
            if sgn < 0:
                c.box(-L + 5.0 + k * 6.4, -L + 8.0 + k * 6.4, a, e, 6.4, 8.6, "#5a4a44", collide=False)
    _nose(c, 0.0, 2.6, lv, 9.6)
    _tail(c, -L, 2.6, lv, 9.6)
    _fin(c, -L - 26.0, 14.6, 22.0, (22.0, 10.0), 4.6, 5, lv.fin, "", (2.0, 1.2))
    for sgn in (-1, 1):
        _wing(c, sgn, 9.4, -20.0, 3.5, 4, 5.4, (24.0, 12.0), 4.4, 0.3, (1.8, 1.0), colour="#c8b08e", tip=lv.band)
    _lettering(b, "WASH ME", -73.0, 6.9, -248.0 + 9.6, "z+", 7.4, "#fff4dc", depth=0.17)
    land.stand(rect(-124.0, -34.0, -258.0, -238.0))


def _cactus(b: Area, x: float, z: float, y: float, s: float, k: int) -> None:
    """A saguaro, arms up like everybody else round here."""
    g, g2 = ("#4f9a5a", "#5fae66") if k % 2 else ("#3f8a56", "#52a060")
    h = 9.0 * s
    b.box([x, y + h / 2.0, z], [1.7 * s, h, 1.7 * s], g)
    b.box([x, y + h + 0.3 * s, z], [1.2 * s, 0.6 * s, 1.2 * s], g2)
    for sgn, at, up in ((-1, 0.42, 3.4), (1, 0.6, 2.6)):
        b.box([x + sgn * 1.7 * s, y + h * at, z], [1.8 * s, 1.1 * s, 1.1 * s], g2)
        b.box([x + sgn * 2.6 * s, y + h * at + up * s / 2.0 + 0.4 * s, z], [1.1 * s, up * s, 1.1 * s], g)
    if k % 3 == 0:
        b.box([x, y + h + 0.8 * s, z], [0.7 * s, 0.4 * s, 0.7 * s], "#ff6f9f")


def _dressing(b: Area, land: Land, rng: random.Random) -> None:
    """Drifts, cactus, rocks and brush, wherever the sand would be bare; and
    the things people leave on an apron."""
    drifts = ((-208.0, -271.0, 15.0, 4.0), (-60.0, -216.0, 20.0, 6.0), (100.0, 124.0, 7.0, 12.0), (-40.0, -272.0, 12.0, 4.0), (100.0, -62.0, 6.0, 5.0),
              (256.0, -186.0, 14.0, 6.0), (150.0, -224.0, 16.0, 6.0), (-262.0, 98.0, 9.0, 5.0), (66.0, 132.0, 9.0, 8.0), (66.0, 170.0, 8.0, 16.0), (74.0, 216.0, 10.0, 18.0),
              (80.0, 262.0, 12.0, 9.0), (-210.0, 262.0, 20.0, 8.0))
    for (x, z, rx, rz) in drifts:
        for q, f in enumerate((1.0, 0.72, 0.42)):
            for r in ellipse_rects(x, z, rx * f, rz * f, 2.0 if rz < 9 else 3.0, 0.5):
                slab(b, r, 0.8 * (q + 1), 0.8, ("#ffe0a4", SAND_HI, "#fff0c8")[q], studs=True)
    spots = ((-268.0, -226.0, 1.0), (-226.0, -272.0, 0.8), (-120.0, -270.0, 1.1), (-24.0, -210.0, 0.9), (92.0, -210.0, 1.2), (100.0, -150.0, 0.9), (262.0, -204.0, 1.1), (90.0, 140.0, 1.2),
             (84.0, 186.0, 1.0), (62.0, 236.0, 1.3), (92.0, 236.0, 0.9), (60.0, 268.0, 1.0), (250.0, 26.0, 0.9), (272.0, -20.0, 1.1), (-272.0, 88.0, 0.8),
             (-104.0, 274.0, 1.1), (-196.0, 272.0, 0.9), (-272.0, 196.0, 1.1), (114.0, 78.0 + 2.0, 0.9), (246.0, 120.0 - 1.0, 0.8), (-62.0, 112.0, 0.8), (-64.0, 146.0, 1.0), (240.0, 176.0, 0.9), (210.0, 262.0, 1.0),
             (276.0, 230.0, 0.8), (150.0, 268.0, 1.1), (128.0, 260.0, 0.9))
    for k, (x, z, s2) in enumerate(spots):
        y = 0.0
        if x > 100.0 and z > 120.0:
            y = 36.0 if x > 168.0 and z > 196.0 else (26.0 if x > 146.0 and z > 174.0 else (16.0 if x > 124.0 and z > 152.0 else 8.0))
        _cactus(b, x, z, y, s2, k)
    for (x, z, s2) in ((-254.0, -214.0, 1.6), (-136.0, -212.0, 1.2), (98.0, -262.0, 1.5), (90.0, 154.0, 1.8), (70.0, 246.0, 1.6), (90.0, 272.0, 1.4), (-60.0, 268.0, 1.4),
                       (-274.0, 236.0, 1.6), (106.0, 88.0, 1.0), (-232.0, -218.0, 0.9)):
        _rock(b, x, 0.0, z, s2, rng)
    for k in range(46):                         # brush
        x, z = rng.uniform(-272.0, 272.0), rng.uniform(-274.0, 274.0)
        if any(r[0] - 3.0 < x < r[1] + 3.0 and r[2] - 3.0 < z < r[3] + 3.0 for r in land.on(0.0) + land.holes) or (x > 96.0 and z > 116.0):
            continue
        b.box([x, 0.55, z], [2.2, 1.1, 1.8], "#a8a05a")
        b.box([x + 0.5, 1.4, z - 0.3], [1.3, 0.6, 1.1], "#bdb46a")
    # ---- the apron: paint for parking by, cones, chocks, a light cart or two
    for (r, c) in ((rect(-262.0, -62.0, -0.3 + 0.0, 0.3), YELLOW), (rect(-236.0, -80.0, -112.3, -111.7), YELLOW), (rect(-70.3, -69.7, -133.0, 84.0), YELLOW), (rect(-262.0, -60.0, 80.0, 80.6), PAINT)):
        slab(b, r, LEVEL + 0.03, 0.03, c, collide=False)
    for (x, z) in ((-106.0, -52.0), (-103.0, -40.0), (-112.0, -78.0), (-84.0, -56.0), (-88.0, -84.0), (-146.0, -64.0), (-100.0, 46.0), (-108.0, 62.0)):
        b.box([x, LEVEL + 0.2, z], [1.8, 0.4, 1.8], "#ff6a1a")
        b.box([x, LEVEL + 1.3, z], [1.0, 1.8, 1.0], "#ff6a1a")
        b.box([x, LEVEL + 1.5, z], [1.06, 0.5, 1.06], WHITE, collide=False)
    for (x, z, f) in ((-74.0, -30.0, "x-"), (-80.0, -90.0, "x-"), (-236.0, 40.0, "x+"), (-76.0, 44.0, "x-")):
        _light_cart(b, x, z, f)
    # the blast fence, and the crates people have dragged in front of it
    for (x, z, w, d, h, c) in ((-76.0, -64.0, 7.0, 4.0, 4.6, "#c98a4a"), (-69.0, -52.0, 4.0, 8.0, 4.0, "#5f7f92"), (-118.0, -58.0, 9.0, 4.4, 4.2, "#c98a4a"), (-124.0, -34.0, 4.4, 9.0, 4.0, "#5f7f92")):
        b.box([x, LEVEL + h / 2.0, z], [w, h, d], c, studs=True)
        b.box([x, LEVEL + h * 0.5, z], [w + 0.1, 0.6, d + 0.1], _shade(c, -0.3), collide=False)
    b.box([-76.6, LEVEL + 5.8, -64.0], [3.4, 2.4, 3.4], "#e0a83a", studs=True)
    for k in range(5):
        z = -84.0 + k * 13.0
        slab(b, rect(-272.0, -270.0, z, z + 11.0), 9.0, 9.0 - LEVEL, "#f2b02e" if k % 2 else "#e8e2d4")
        slab(b, rect(-270.0, -268.0, z, z + 11.0), 5.6, 5.6 - LEVEL, "#f2b02e" if k % 2 else "#e8e2d4")
        slab(b, rect(-268.0, -266.0, z, z + 11.0), 2.4, 2.4 - LEVEL, "#f2b02e" if k % 2 else "#e8e2d4")
    for k, (x, z, h) in enumerate(((-168.0, 27.0, 0), (-160.0, 27.6, 0), (-164.0, 27.2, 1), (-204.0, -24.0, 0), (-212.0, -25.0, 0), (-58.0 - 14.0, 24.0, 0), (-206.0, -74.0, 0))):
        _freight(b, x, LEVEL + h * 5.6, z, FLEET[(k * 3 + 1) % len(FLEET)])
    _tug(b, -188.0, LEVEL, 36.0, 3, rng)
    _tug(b, -66.0 - 6.0, LEVEL, 68.0, 2, rng)
    for (x, z) in ((-96.0, -64.0), (-114.0, -46.0), (-82.0, -36.0), (-128.0, -70.0), (-140.0, 30.0)):
        barrel_spot(b, x, LEVEL, z)
    # ---- the runway: numbers, piano keys, the centre line, the skid marks of the last one in
    for k in range(6):
        for sgn in (-1, 1):
            z = -182.0 + sgn * (4.0 + k * 3.0)
            slab(b, rect(-274.0, -258.0, z - 0.9, z + 0.9), LEVEL + 0.03, 0.03, PAINT, collide=False)
            slab(b, rect(258.0, 274.0, z - 0.9, z + 0.9), LEVEL + 0.03, 0.03, PAINT, collide=False)
    _floor_art(b, -244.0, LEVEL, -182.0, 16.0, 16.0, sign_decal("13", "#5c525c", "#f4efe2", 1.0), yaw=math.pi / 2.0)
    _floor_art(b, 244.0, LEVEL, -182.0, 16.0, 16.0, sign_decal("31", "#5c525c", "#f4efe2", 1.0), yaw=-math.pi / 2.0)
    for k in range(9):
        x = -228.0 + k * 24.0
        slab(b, rect(x, x + 13.0, -182.6, -181.4), LEVEL + 0.03, 0.03, PAINT, collide=False)
    for x in (146.0, 170.0, 194.0, 218.0):
        slab(b, rect(x, x + 13.0, -182.6, -181.4), LEVEL + 0.03, 0.03, PAINT, collide=False)
    for z in (-187.0, -177.0):
        slab(b, rect(-90.0, -12.0, z - 0.6, z + 0.6), LEVEL + 0.025, 0.025, "#3a323c", collide=False)
    # the broken edge: slabs of runway that went down with the bank
    for (x, y, z, w, d) in ((55.0, BED + 1.2, -170.0, 7.0, 9.0), (57.0, BED + 1.0, -198.0, 8.0, 7.0), (75.0, BED + 1.3, -196.0, 7.0, 8.0), (74.6, BED + 1.1, -168.0, 8.0, 8.0)):
        b.box([x, y, z], [w, 2.4, d], TARMAC_DARK)
        b.box([x, y + 1.24, z], [w * 0.9, 0.08, 1.0], PAINT, collide=False)
    # ---- lamps through the town
    for (x, z, arm) in ((-46.0, 10.0, "z-"), (-20.0, -10.0, "z+"), (44.0, 10.0, "z-"), (14.0, -10.0, "z+"), (-9.4, 46.0, "x+"), (9.4, 58.0, "x-"), (-9.4, 80.0, "x+"), (9.4, -40.0, "x-"), (-9.4, -48.0, "x+"),
                        (9.4, -80.0, "x-"), (52.0, -84.0, "x-")):
        _gear_lamp(b, x, TOWN, z, arm)
    # ---- planters: a cowling, a cactus
    for k, (x, z) in enumerate(((-12.0, -76.0), (12.0, -88.0), (24.0, -84.0), (-22.0, 76.0), (12.0, 40.0 + 2.0), (-50.6, 76.0), (44.0, -88.0), (52.0 - 3.0, 38.0 + 16.0))):
        b.cyl([x, TOWN + 1.1, z], [4.6, 2.2, 4.6], CHROME, material="metal")
        b.cyl([x, TOWN + 2.24, z], [3.8, 0.12, 3.8], EARTH, collide=False)
        _cactus(b, x, z, TOWN + 2.2, 0.5 + 0.1 * (k % 3), k)


def _freight(b: Area, x: float, y: float, z: float, lv: Livery) -> None:
    """One of the tins an airliner's hold is filled with, its airline's
    colours on the door."""
    slab(b, rect(x - 3.4, x + 3.4, z - 2.6, z + 2.6), y + 5.4, 5.0, "#d6dae0", material="metal")
    slab(b, rect(x - 3.6, x + 3.6, z - 2.8, z + 2.8), y + 0.4, 0.4, GUNMETAL, material="metal")
    slab(b, rect(x - 3.1, x + 3.1, z - 2.4, z + 2.4), y + 5.6, 0.2, "#eef0f2", studs=True)
    for s in (-1, 1):
        p, q = sorted((z + s * 2.6, z + s * 2.7))
        slab(b, rect(x - 2.8, x + 2.8, p, q), y + 4.8, 3.6, lv.band, collide=False)
        p, q = sorted((z + s * 2.7, z + s * 2.78))
        slab(b, rect(x - 2.8, x + 2.8, p, q), y + 3.4, 0.7, lv.trim, collide=False)


def _light_cart(b: Area, x: float, z: float, face: str) -> None:
    """A floodlight trailer: mast, four lamps, the generator under it."""
    s = 1.0 if face == "x+" else -1.0
    slab(b, rect(x - 2.4, x + 2.4, z - 1.6, z + 1.6), LEVEL + 3.0, 2.2, "#f2b02e")
    for dx in (-1.6, 1.6):
        b.box([x + dx, LEVEL + 0.4, z], [1.0, 0.8, 3.4], RUBBER)
    b.box([x, LEVEL + 9.0, z], [0.6, 12.0, 0.6], GUNMETAL, material="metal")
    b.box([x, LEVEL + 15.0, z], [0.8, 0.6, 7.0], GUNMETAL, material="metal")
    for dz in (-2.6, -0.9, 0.9, 2.6):
        b.box([x + s * 0.5, LEVEL + 15.6, z + dz], [1.0, 1.4, 1.4], "#3a3e48")
        b.box([x + s * 1.04, LEVEL + 15.6, z + dz], [0.1, 1.1, 1.1], "#fff3c4", material="neon", collide=False)


def _bizjet(b: Area, x: float, z: float, nose: str, paint_: str, trim: str, ground: float = LEVEL) -> None:
    """A company's own little jet, its company long gone: no way in, but a
    wing to get up on and something to stand behind."""
    c = Craft(b, x, z, nose)
    y = ground
    c.box(-13.0, 9.0, -2.9, 2.9, y + 2.4, y + 7.6, paint_)
    c.box(-12.8, 8.8, -3.0, 3.0, y + 4.2, y + 5.0, trim, collide=False)
    c.box(-11.0, 7.0, -2.0, 2.0, y + 7.6, y + 8.4, paint_)
    c.box(9.0, 12.4, -2.3, 2.3, y + 2.8, y + 6.6, paint_)
    c.box(12.4, 15.0, -1.4, 1.4, y + 3.0, y + 5.2, paint_)
    c.box(8.9, 9.4, -2.2, 2.2, y + 6.7, y + 7.9, "#1c2433")
    c.box(-17.0, -13.0, -2.0, 2.0, y + 4.0, y + 7.4, paint_)
    for k in range(5):
        c.pair(-8.0 + k * 3.2, -6.4 + k * 3.2, 2.9, 3.04, y + 5.5, y + 6.8, "#2a3444", collide=False)
    for sgn in (-1, 1):
        for k in range(3):
            a, e = sorted((sgn * (2.9 + k * 4.4), sgn * (2.9 + (k + 1) * 4.4)))
            c.box(-7.0 - k * 1.6, 1.0 - k * 2.6, a, e, y + 2.6 + 0.3 * k, y + 3.4 + 0.3 * k, ALU if k % 2 else "#bcc3cd", material="metal", studs=True)
        a, e = sorted((sgn * 3.0, sgn * 5.4))
        c.box(-13.6, -7.4, a, e, y + 5.0, y + 7.4, trim)
        a, e = sorted((sgn * 0.2, sgn * 5.0))
        c.box(-19.0, -15.4, a, e, y + 12.6, y + 13.2, paint_)
        c.box(-5.0, -3.6, sgn * 2.4 - 0.5, sgn * 2.4 + 0.5, y, y + 2.4, RUBBER)
    _fin(c, -18.4, y + 7.0, 6.0, (6.4, 4.0), 1.4, 3, [trim, paint_, trim], "", (0.9, 0.6))
    c.box(9.4, 10.4, -0.5, 0.5, y, y + 2.8, RUBBER)


def _windmills(b: Area, land: Land) -> None:
    """Where the town gets its electricity: three mills, a wing to a blade."""
    mills = ((262.0, -34.0, 33.0), (266.0, 10.0, 38.0), (260.0, 52.0, 33.0))
    for (x, z, h) in mills:
        slab(b, rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0), 1.4, 1.4, CONCRETE_D, studs=True)
        for k in range(4):
            w = 2.3 - k * 0.3
            b.box([x, 1.4 + (k + 0.5) * (h - 1.4) / 4.0, z], [w * 2.0, (h - 1.4) / 4.0, w * 2.0], (TOMATO, WHITE)[k % 2])
        b.box([x, h + 1.4, z], [8.0, 2.8, 3.6], ALU, material="metal")
        b.box([x + 4.6, h + 1.4, z], [1.2, 1.8, 2.4], ALU_DARK, material="metal")
        land.stand(rect(x - 4.0, x + 4.0, z - 4.0, z + 4.0))
    b.rig("boneyard_windmills", 264.0, 36.0, 10.0, mills_path=[[x - 4.6, h + 1.4, z] for x, z, h in mills], r=19.0)
    # the substation that makes something of it: coils, a hum, a cabinet
    for k in range(3):
        x, z = 250.0 + k * 5.0, -66.0
        b.box([x, 2.4, z], [3.4, 4.8, 3.4], "#4f6d7a", material="metal")
        for j in range(3):
            b.box([x, 5.2 + j * 0.9, z], [1.8 - j * 0.3, 0.6, 1.8 - j * 0.3], "#b05a34")
    b.box([255.0, 0.3, -66.0], [18.0, 0.6, 8.0], CONCRETE_C)


def _litter(b: Area, rng: random.Random) -> None:
    """What the Overrun threw out of her hold on the way past, and never
    went back for."""
    y = LEVEL
    for k in range(17):
        x = -96.0 + k * 6.4 + rng.uniform(-2.0, 2.0)
        z = -182.0 + math.copysign(rng.uniform(3.0, 17.0), rng.random() - 0.5)
        if abs(x) < 20.0 and z > -172.0:
            z -= 14.0
        w, h, d = rng.uniform(1.8, 2.8), rng.uniform(1.2, 2.0), rng.uniform(1.2, 1.6)
        _case(b, x, y, z, *((w, h, d) if k % 2 else (d, h, w)), CASES[(k * 4) % len(CASES)])
    for (x, z, c) in ((-64.0, -174.0, "#f28a1c"), (-38.0, -192.0, "#ffc21f")):
        cr = Craft(b, x, z, "x+")
        _seats(cr, 0.0, -2.6, 2.6, y, c)
    for (x, z) in ((44.0, -196.0), (44.0, -168.0), (86.0, -196.0), (86.0, -168.0)):
        slab(b, rect(x - 0.6, x + 0.6, z - 5.0, z + 5.0), y + 3.0, 1.0, "#ff6a1a")
        slab(b, rect(x - 0.56, x + 0.56, z - 5.0, z + 5.0), y + 1.8, 0.9, WHITE)
        for dz in (-4.4, 4.4):
            slab(b, rect(x - 0.9, x + 0.9, z + dz - 0.4, z + dz + 0.4), y + 3.6, 3.6, "#ff6a1a")


def _hoodoo(b: Area, x: float, y: float, z: float, s: float, rng: random.Random) -> None:
    """A spire of harder rock, with a hat on."""
    at, k = y, rng.randrange(6)
    for w, h in ((5.0, 2.4), (3.6, 3.2), (2.8, 2.6), (4.4, 1.6)):
        b.box([x + rng.uniform(-0.3, 0.3) * s, at + h * s / 2.0, z + rng.uniform(-0.3, 0.3) * s], [w * s, h * s, w * s * 0.9], STRATA[k % 6])
        at += h * s
        k += 1


def _mesa_top(b: Area, rng: random.Random) -> None:
    """Up there: a concrete arrow the length of a bus queue, laid out in 1926
    so that the night mail could find its way, and its beacon; spires of
    rock; a fire somebody has only just left."""
    y = 36.0
    # the arrow, pointing at the sun
    shaft = "#f6d978"
    slab(b, rect(206.0, 244.0, 230.0, 236.0), y + 0.6, 0.6, shaft, studs=True)
    for k in range(5):
        slab(b, rect(206.0 - (k + 1) * 3.0, 206.0 - k * 3.0, 233.0 - (10.0 - k * 2.0), 233.0 + (10.0 - k * 2.0)), y + 0.6, 0.6, shaft, studs=True)
    for k in range(3):
        slab(b, rect(244.0 + k * 3.0, 247.0 + k * 3.0, 230.0 - (k + 1) * 1.4, 236.0 + (k + 1) * 1.4), y + 0.6, 0.6, shaft, studs=True)
    for dx in (-2.4, 2.4):
        for dz in (-2.4, 2.4):
            b.box([222.0 + dx, y + 9.6, 233.0 + dz], [0.8, 18.0, 0.8], TOMATO, material="metal")
    for k in range(3):
        b.box([222.0, y + 6.6 + k * 4.8, 233.0], [5.6, 0.6, 5.6], "#b9bec8", material="metal", collide=False)
    slab(b, rect(218.4, 225.6, 229.4, 236.6), y + 19.4, 0.8, ALU_DARK, material="metal")
    b.rig("boneyard_beacon", 222.0, y + 20.8, 233.0)
    # the fire, three seat cushions round it
    for k in range(6):
        a = k * math.pi / 3.0
        b.box([190.0 + math.cos(a) * 2.0, y + 0.5, 246.0 + math.sin(a) * 2.0], [1.3, 1.0, 1.3], STRATA[k % 6])
    b.rig("boneyard_campfire", 190.0, y + 0.3, 246.0)
    for (x, z, c) in ((184.6, 246.0, "#d8262e"), (192.0, 251.6, "#3a55c8"), (194.4, 241.4, "#19a8a0")):
        b.box([x, y + 0.9, z], [3.0, 1.8, 3.0], c)
    for (x, yy, z, s) in ((262.0, 36.0, 206.0, 1.3), (274.0, 36.0, 240.0, 1.6), (232.0, 36.0, 272.0, 1.4), (186.0, 36.0, 274.0, 1.5), (212.0, 36.0, 200.0, 1.0), (152.0, 26.0, 246.0, 1.3), (154.0, 26.0, 274.0, 1.1),
                          (240.0, 26.0, 182.0, 1.2), (274.0, 26.0, 184.0, 1.0), (130.0, 16.0, 270.0, 1.4), (150.0, 16.0, 156.0, 1.1), (232.0, 16.0, 160.0, 1.2), (262.0, 16.0, 156.0, 1.4), (110.0, 8.0, 246.0, 1.3),
                          (110.0, 8.0, 206.0, 1.0), (146.0, 8.0, 134.0, 1.2), (236.0, 8.0, 132.0, 1.1), (88.0, 0.0, 232.0, 1.2), (74.0, 0.0, 150.0, 1.0)):
        _hoodoo(b, x, yy, z, s, rng)
