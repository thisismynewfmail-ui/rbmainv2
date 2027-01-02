"""Parade Night -- the old quarter at carnival midnight, the biggest night
parade in the state stopped dead when the infected joined in.

Layout (north is +z)::

   z +280 ........ rows of tall houses, the spires of the old quarter behind them ..................
          THE PUPPET YARD (+6)      ===== Upper Street (+6) =====        ST. ODILE'S REST (+6)
          Big Lulu on her crane     band buses, the neutral ground       tomb streets, the chapel
          the riggers' scaffold                                          (down to the arcades)
   z +118 ------+  MASKS |steps|  HOTEL SANS SOUCI  |steps| THE BLUE CRAWFISH  +-------------------
   z +102 ======|========= iron galleries, thirteen up, all the way round =====|===================
                |  K   . [ KING FOLLY the jester ] [   THE KING CAKE   ] .  A |  BABY CAKES bakery
          THE   |  R  [D]   +------- the square's rim ------------+    [W]  L |
          FLOAT |  E  [R]   |  [the BONA FIDE   ]   (the bead     |    [H]  O |  THE     confetti
          YARD  |  W  [A]===|==[BRASS BAND (lure)] ::: oak) ======|====[A]  N |  GRAND   drifts, the
          NEXT  |  E  [G]   |   the lit dance floor, sunk (-4)    |    [L]  G |  STEPS   CONFETTI WORKS
          YEAR  |     [O]   +-------------------------------------+    [E]  . |          and its silo
                | DEN [N]  .[ MONSIEUR GASTON ] [ THE QUEEN OF EVERYTHING ] . |  EMPORIUM
   z -102 ======|=============================================================|===================
          CANDLES | lane |   THE LEVEE MARKET (terrace on its roof)  | lane | FLAMBEAUX WORKS
   z -152 ============================= Levee Street =============================================
          THE CAR BARN ====[streetcar][streetcar](the King's head)======================  THE PUMP HOUSE
   z -186 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ the levee, ten up ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ (down to the
   z -244 ______________________________ the landing, the river ______________________    arcades)
                                      (fireworks beyond it)

   under it all, at -20: the storm arcades -- brick vaults full of lost lights and floating
   lanterns, from the den to the Sunken Parade under the square, and on to the club's cellar,
   the chapel and the pump house

Everybody deploys in the Krewe of Misrule's float den, whose great doors open
on the parade street with the dragon swan standing right across them.

What makes it this place:

* **The floats are the buildings.**  Seven of them stand jammed round the
  square and every one is somewhere to climb through: the dragon swan's three
  decks, King Folly's mouth (a stage) and the room behind his eyes, the king
  cake's terraces and the hollow the baby sits in, a whale to walk down and
  come out on top of, Monsieur Gaston's tail and back, the Queen's peacock.
* **The high road.**  Iron galleries run round the whole square thirteen
  units up, over the lanes on bridges, with gangways out onto the floats and
  on to the platform in the bead oak: the town can be crossed without
  touching the street, and so can it by the infected.
* **The band.**  The lure is the mechanical brass band on its wagon in the
  square: strike it up and they come from every street, dancing, onto the
  lit floor under the galleries' guns.
* **Hill and hollow.**  The sunken dance floor, stepped streets up to the
  upper quarter and its cemetery, confetti drifts deep enough to climb, the
  levee and the river, and the arcades under all of it.
"""
from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

from .kit import (
    STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces, barrel_spot, bench,
    building, bus, carve, crate, deploy_pad, flight, holed_wall, plate, rect, room_walls,
    sign_decal, slab, strip_light, supply_ammo, supply_med, threshold, wall, wall_sign)
from ..relay.kit import ellipse_rects, tier_stack

Rect = Tuple[float, float, float, float]

HALF = 280.0
SKY = {"top": "#3324a0", "horizon": "#8c38a6", "sun": [0.34, 0.5, -0.6],
       "clouds": 0.16, "tint": "#ffd6ee"}
AMBIENT = "#ffc4ea"
GROUND = "#5c5490"
FOG = 700.0

# ----------------------------------------------------------------- palette
STREET = "#665e9a"
STREET_DARK = "#4e477c"
SOIL = "#3a2f4a"
KERB = "#a49cc8"
BANQ_C = "#b0586a"
PAVE = "#9c94c8"
PAVE_DARK = "#8279b0"
IRON = "#2e2648"
IRON_HI = "#4a3e70"
WHITE = "#f6f0ff"
CREAM = "#f6e6c4"
GOLD = "#ffc02e"
PURPLE = "#7a30d8"
PURPLE_DARK = "#4a1c8c"
GREEN = "#1fb455"
GREEN_DARK = "#12713a"
PINK = "#ff3f9e"
HOT = "#ff2a6a"
RED = "#e02a3a"
ORANGE = "#ff7a2a"
CYAN = "#22c8ea"
TEAL = "#18a8a0"
BLUE = "#2a62e0"
NAVY = "#1c2a6a"
BLACK = "#1c1830"
PLANK = "#b07a4a"
PLANK_DARK = "#7a4e30"
HAINT = "#7ed4d8"          # the blue every porch ceiling is painted
BRICK_C = "#b45a4a"
BRICK_DARK = "#84382e"
STONE = "#c8c0dc"
MARBLE = "#eae6f6"
GRASS = "#3f8a4a"
GRASS_HI = "#54a052"
LEAF = "#2c7a44"
LEAF_HI = "#46a054"
BARK = "#5a4038"
# the fronts of the old quarter
FRONTS = ("#e8604e", "#f0a83a", "#2aa898", "#8a56d8", "#f06aa4", "#3f74e0", "#7cc04a", "#f0e0b8",
          "#d8485e", "#38b4d8")
SHUTTERS = ("#1f6a5a", "#4a2a8c", "#c42b3a", "#1c4a9a", "#e8e0f0", "#7a2a6a", "#e8a020")

# ------------------------------------------------------------------ levels
WALK = 0.8                # the banquettes, the ground floors
PIT_Y = -4.0              # the square's dance floor
GAL = 13.0                # the galleries, the upper floors
GAL2 = 25.0
UP = 6.0                  # the upper quarter
CREST = 10.0              # the levee
UNDER = -20.0             # the storm arcades' walkways
WATER = -1.2
BED = -4.2

# ------------------------------------------------------------------ places
SQUARE = rect(-66.0, 66.0, -46.0, 46.0)
PIT = rect(-58.0, 58.0, -38.0, 38.0)
RING = rect(-112.0, 112.0, -92.0, 92.0)
FRONT = rect(-122.0, 122.0, -102.0, 102.0)
GD = 9.4                  # how deep a gallery is
DEN = rect(-226.0, -122.0, -44.0, 44.0)
HOTEL = rect(-60.0, 40.0, 102.0, 176.0)
MASKS = rect(-122.0, -80.0, 102.0, 140.0)
CLUB = rect(60.0, 122.0, 102.0, 160.0)
BAKERY = rect(122.0, 172.0, 46.0, 102.0)
EXCHANGE = rect(122.0, 176.0, -30.0, 30.0)
EMPORIUM = rect(122.0, 172.0, -102.0, -46.0)
MARKET = rect(-54.0, 50.0, -152.0, -102.0)
WORKS = rect(70.0, 122.0, -152.0, -102.0)
CANDLES = rect(-122.0, -74.0, -152.0, -102.0)
RIVER = rect(-296.0, 296.0, -296.0, -244.0)
LEVEE_ST = rect(-280.0, 280.0, -186.0, -152.0)
# the shafts down to the arcades
DEN_SHAFT = rect(-206.0, -170.0, 28.0, 36.0)
SQ_SHAFT_A = rect(-46.0, -18.0, 19.0, 27.0)
SQ_SHAFT_B = rect(18.0, 46.0, -27.0, -19.0)
CLUB_SHAFT = rect(66.0, 74.0, 118.0, 154.0)
PUMP_SHAFT = rect(196.0, 232.0, -146.0, -116.0)
CHAPEL_SHAFT = rect(188.0, 196.0, 196.0, 240.0)


def build(b: Area) -> None:
    rng = random.Random(0xCA121)
    KEEP.__init__()
    b.extra.update({"weather": "moths", "accent": "#ffb83a"})
    s = Surfaces(b)
    _ground(b, s)
    _edges(b, rng)
    _square(b, s)
    _streets(b, s)
    _fronts(b, s)
    _den(b, s)
    # the parade
    _swan(b)
    _folly(b)
    _cake(b)
    _whale(b)
    _gaston(b)
    _queen(b)
    _band(b)
    _oak_tree(b)
    # the old quarter round it
    _masks(b, s)
    _hotel(b, s)
    _club(b, s)
    _steps(b, s)
    _bakery(b, s)
    _exchange(b, s)
    _confetti(b, s)
    _market(b, s)
    _torch_works(b, s)
    _levee(b, s)
    _car_barn(b, s)
    _pump_house(b, s)
    _upper_street(b, s)
    _puppet_yard(b, s)
    _cemetery(b, s)
    _yard(b, s)
    _arcades(b)
    _dress_streets(b, s, rng)
    _rigs(b)
    _spawns(b)
    _places(b)
# ================================================================ helpers
TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


class Kept:
    """What the map collects while it is built, for its rigs: strings of
    bulbs, lamps, flames, beads, lanterns."""

    def __init__(self) -> None:
        self.runs: List[Tuple[List[List[float]], str, float, float]] = []
        self.lamps: List[List[float]] = []
        self.flames: List[List[float]] = []
        self.beads: List[List[float]] = []
        self.lanterns: List[List[float]] = []


KEEP = Kept()


def box(b, x0, x1, y0, y1, z0, z1, c, **kw):
    """A box by its faces."""
    return b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0],
                 [abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)], c, **kw)


def inset(r: Rect, d: float = 0.08) -> Rect:
    """A rectangle drawn in a hair: a floor inside its own walls, so that no
    face of it lies on the face of a wall."""
    return (r[0] + d, r[1] - d, r[2] + d, r[3] - d)


def stairs(b, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, c: str,
           fill: Optional[float] = None, rise: float = 1.3, **kw) -> None:
    """A flight with easy risers, solid under its treads."""
    flight(b, axis, near, far, lo, hi, y0, y1, c, fill=fill, rise=rise, **kw)


def on_wall(b, side: str, at: float, u: float, y: float, w: float, h: float, colour: str,
            decal: str = "", d: float = 0.12, base: float = 0.0, **kw):
    """Something flat on a wall that looks out along ``side`` with its face
    at ``at``: centred ``u`` along it and ``y`` up, ``d`` thick, standing
    ``base`` proud of the face already."""
    ox, oz = OUT[side]
    kw.setdefault("collide", False)
    off = base + d / 2.0
    if side[0] == "z":
        p = [u, y, at + oz * off]
    else:
        p = [at + ox * off, y, u]
    return b.box(p, [w, h, d], colour, r=[0.0, TURN[side], 0.0], decal=decal, **kw)


def sticker(b, side: str, at: float, u: float, y: float, w: float, h: float, decal: str,
            d: float = 0.06, neon: bool = False):
    """A cut-out on a plane: only the painted picture shows, the rest clear."""
    return on_wall(b, side, at, u, y, w, h, "#ffffff", decal, d=d, alpha=-1.0,
                   material="neon" if neon else "")


def screen(b, axis: str, p: Sequence[float], w: float, h: float, decal: str, d: float = 0.05) -> None:
    """A cut-out standing free, seen from both sides (lace, bars): one part,
    printed on every face."""
    b.box(p, [w, h, d], "#ffffff", r=[0.0, 0.0 if axis == "x" else math.pi / 2.0, 0.0], decal=decal, collide=False,
          alpha=-1.0)["dw"] = 1


def flat(b, x: float, y: float, z: float, w: float, d: float, decal: str, neon: bool = False,
         yaw: float = 0.0):
    """A picture lying on the ground (light on wet stone, a puddle, litter)."""
    return b.box([x, y + 0.09, z], [w, d, 0.04], "#ffffff", r=[-math.pi / 2.0, yaw, 0.0],
                 decal=decal, collide=False, alpha=-1.0, material="neon" if neon else "")


def glow(b, x: float, y: float, z: float, size: float, colour: str = "gold", deep: float = 0.0):
    return flat(b, x, y, z, size, deep or size, "parade_glow_" + colour, neon=True)


def rail(b, axis: str, at: float, lo: float, hi: float, y: float, style: str = "dark",
         gaps: Sequence[Tuple[float, float]] = (), h: float = 3.2, colour: str = "",
         pitch: float = 8.4) -> None:
    """A gallery's railing: iron posts and rails (solid) with cast-iron lace
    between them (a cut-out, seen from both sides), open at ``gaps``."""
    ink = colour or {"dark": IRON_HI, "white": WHITE, "gold": GOLD}[style]
    runs = []
    cursor = lo
    for a, c in sorted(g for g in gaps if g[1] > lo and g[0] < hi):
        if a > cursor + 0.05:
            runs.append((cursor, min(a, hi)))
        cursor = max(cursor, c)
    if hi > cursor + 0.05:
        runs.append((cursor, hi))
    for a, c in runs:
        mid, span = (a + c) / 2.0, c - a
        if axis == "x":
            b.box([mid, y + h - 0.2, at], [span, 0.4, 0.5], ink)
            b.box([mid, y + 0.35, at], [span, 0.3, 0.3], ink)
        else:
            b.box([at, y + h - 0.2, mid], [0.5, 0.4, span], ink)
            b.box([at, y + 0.35, mid], [0.3, 0.3, span], ink)
        n = max(1, int(round(span / pitch)))
        step = span / n
        for k in range(n):
            u = a + step * (k + 0.5)
            hh = h - 0.9
            p = [u, y + 0.5 + hh / 2.0, at] if axis == "x" else [at, y + 0.5 + hh / 2.0, u]
            screen(b, axis, p, step - 0.1, hh, "parade_lace_" + style)


def bulbs(b, pts: Sequence[Sequence[float]], pal: str = "party", every: float = 2.4,
          size: float = 0.55) -> None:
    """A string of bulbs along a line of points (the parade_bulbs rig chases
    them)."""
    KEEP.runs.append(([list(p) for p in pts], pal, every, size))


def bulb_rect(b, area: Rect, y: float, pal: str = "party", every: float = 2.4, size: float = 0.55,
              out: float = 0.2) -> None:
    x0, x1, z0, z1 = area[0] - out, area[1] + out, area[2] - out, area[3] + out
    bulbs(b, [[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1], [x0, y, z0]], pal, every, size)


def lamp(b, x: float, z: float, y: float = 0.0, h: float = 11.0, colour: str = "gold",
         pool: float = 22.0) -> None:
    """A gas lamp: a fluted iron post, a four-sided lantern under its cap, and
    the light it throws on the stones."""
    b.box([x, y + 0.7, z], [1.8, 1.4, 1.8], IRON, collide=True)
    b.cyl([x, y + 1.4 + (h - 1.4) / 2.0, z], [0.8, h - 1.4, 0.8], IRON, material="metal")
    lit = {"gold": "#ffdf9a", "pink": "#ff9ad0", "violet": "#c8a0ff", "green": "#a0ffc0",
           "cyan": "#a0f0ff", "amber": "#ffb870"}[colour]
    b.box([x, y + h + 1.0, z], [1.7, 2.0, 1.7], lit, material="neon")
    b.box([x, y + h + 2.25, z], [2.4, 0.5, 2.4], IRON)
    if pool > 0:
        glow(b, x, y, z, pool, colour)
    KEEP.lamps.append([x, y + h + 1.0, z])


def hung_lantern(b, x: float, z: float, ceiling: float, colour: str = "#ffdf9a", drop: float = 1.4) -> None:
    """A lantern on its chain under a gallery's ceiling."""
    b.box([x, ceiling - drop / 2.0, z], [0.16, drop, 0.16], IRON, collide=False)
    b.box([x, ceiling - drop - 0.75, z], [1.0, 1.5, 1.0], colour, material="neon", collide=False)


def basket(b, x: float, z: float, ceiling: float, flower: str = PINK) -> None:
    """A hanging basket: ferns, and whatever is in flower."""
    b.box([x, ceiling - 0.7, z], [0.14, 1.4, 0.14], IRON, collide=False)
    b.sphere([x, ceiling - 2.2, z], [2.8, 2.0, 2.8], LEAF_HI, collide=False)
    b.sphere([x + 0.5, ceiling - 1.7, z - 0.4], [1.3, 1.0, 1.3], flower, collide=False)


def sign(b, side: str, at: float, u: float, y: float, w: float, h: float, text: str, bg: str, fg: str,
         neon: bool = False, base: float = 0.0, d: float = 0.5) -> None:
    """A painted board on a wall."""
    on_wall(b, side, at, u, y, w, h, bg, sign_decal(text, bg, fg, w / h), d=d, base=base, collide=True,
            material="neon" if neon else "")


def name_board(b, x: float, y: float, z: float, text: str, h: float, colour: str, facing: str = "z+",
               depth: float = 0.3) -> None:
    """A name over a door, a board to a letter: the letter is cut out of the
    dark face of it, so what shows is the colour of the board behind."""
    pitch = h * 0.86
    run = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    ox, oz = OUT[facing]
    steps = [pitch * (0.55 if ch == " " else 1.0) for ch in text]
    along = -sum(steps) / 2.0
    for ch, step in zip(text, steps):
        if ch != " ":
            u = along + step / 2.0
            b.box([x + run[0] * u + ox * depth / 2.0, y, z + run[1] * u + oz * depth / 2.0], [pitch - h * 0.08, h, depth], colour,
                  r=[0.0, TURN[facing], 0.0], decal="parade_cut_" + ch)
        along += step


def awning(b, side: str, at: float, u: float, y: float, w: float, c1: str, c2: str, reach: float = 4.0,
           pitch: float = 2.0) -> None:
    """A striped awning over a shop's door: out of reach, in two steps down."""
    n = max(2, int(round(w / pitch)))
    step = w / n
    ox, oz = OUT[side]
    for k in range(n):
        uu = u - w / 2.0 + step * (k + 0.5)
        c = c1 if k % 2 else c2
        for j in range(2):
            o0, o1 = reach * j / 2.0, reach * (j + 1) / 2.0
            yy = y - j * 0.8
            if side[0] == "z":
                box(b, uu - step / 2.0, uu + step / 2.0, yy - 0.4, yy, at + oz * o0, at + oz * o1, c, collide=False)
            else:
                box(b, at + ox * o0, at + ox * o1, yy - 0.4, yy, uu - step / 2.0, uu + step / 2.0, c, collide=False)
        # the valance
        o = reach
        if side[0] == "z":
            box(b, uu - step / 2.0, uu + step / 2.0, y - 2.3, y - 1.2, at + oz * o, at + oz * (o + 0.16), c, collide=False)
        else:
            box(b, at + ox * o, at + ox * (o + 0.16), y - 2.3, y - 1.2, uu - step / 2.0, uu + step / 2.0, c, collide=False)


class Loc:
    """A float's own coordinates: ``u`` along it (forward is +u), ``v`` across
    it (to its left), ``y`` up from the street; ``turn`` quarter turns put
    the front to +x (0), +z (1), -x (2) or -z (3)."""

    AXES = {0: ((1, 0), (0, 1)), 1: ((0, 1), (-1, 0)), 2: ((-1, 0), (0, -1)), 3: ((0, -1), (1, 0))}

    def __init__(self, b, cx: float, cz: float, turn: int, y: float = 0.0):
        self.b, self.cx, self.cz, self.y0 = b, cx, cz, y
        self.uu, self.vv = self.AXES[turn]
        self.turn = turn
        # the yaw that looks along +u, for rigs
        self.yaw = math.atan2(self.uu[0], self.uu[1])

    def xz(self, u: float, v: float) -> Tuple[float, float]:
        return (self.cx + self.uu[0] * u + self.vv[0] * v, self.cz + self.uu[1] * u + self.vv[1] * v)

    def p(self, u: float, y: float, v: float) -> List[float]:
        x, z = self.xz(u, v)
        return [x, self.y0 + y, z]

    def r(self, u0: float, u1: float, v0: float, v1: float) -> Rect:
        ax, az = self.xz(u0, v0)
        bx, bz = self.xz(u1, v1)
        return rect(ax, bx, az, bz)

    def side(self, s: str) -> str:
        """"u+", "u-", "v+", "v-" as a world side."""
        d = self.uu if s[0] == "u" else self.vv
        k = 1 if s[1] == "+" else -1
        dx, dz = d[0] * k, d[1] * k
        return ("x+" if dx > 0 else "x-") if dx else ("z+" if dz > 0 else "z-")

    def box(self, u0, u1, y0, y1, v0, v1, c, **kw):
        x0, x1, z0, z1 = self.r(u0, u1, v0, v1)
        return box(self.b, x0, x1, self.y0 + y0, self.y0 + y1, z0, z1, c, **kw)

    def slab(self, u0, u1, v0, v1, top, thick, c, **kw):
        return slab(self.b, self.r(u0, u1, v0, v1), self.y0 + top, thick, c, **kw)

    def cyl(self, u, y, v, d, h, c, **kw):
        x, z = self.xz(u, v)
        return self.b.cyl([x, self.y0 + y, z], [d, h, d], c, **kw)

    def wheel(self, u, y, v, d, w, c, **kw):
        """A disc whose axle runs across the float."""
        x, z = self.xz(u, v)
        r = [math.pi / 2.0, 0.0, 0.0] if self.vv[1] else [0.0, 0.0, math.pi / 2.0]
        kw.setdefault("collide", False)
        return self.b.cyl([x, self.y0 + y, z], [d, w, d], c, r=r, **kw)

    def ball(self, u, y, v, su, sy, sv, c, **kw):
        x, z = self.xz(u, v)
        sx, sz = (su, sv) if self.uu[0] else (sv, su)
        kw.setdefault("collide", False)
        return self.b.sphere([x, self.y0 + y, z], [sx, sy, sz], c, **kw)

    def shape(self, t, u, y, v, su, sy, sv, c, **kw):
        x, z = self.xz(u, v)
        sx, sz = (su, sv) if self.uu[0] else (sv, su)
        kw.setdefault("collide", False)
        return self.b.add(t, [x, self.y0 + y, z], [sx, sy, sz], c, **kw)

    def tilt(self, u, y, v, su, sy, sv, c, roll: float = 0.0, pitch: float = 0.0, **kw):
        """A box leaning: ``pitch`` tips it forward along +u, ``roll`` over to
        +v.  Drawn, never solid.  Its long sides are given along u, y, v."""
        x, z = self.xz(u, v)
        kw["collide"] = False
        # local +z is the float's +u, local +x its -v
        return self.b.box([x, self.y0 + y, z], [sv, sy, su], c, r=[pitch, self.yaw, roll], **kw)

    def flight(self, axis: str, near, far, lo, hi, y_near, y_far, c, fill=None, **kw):
        """Stairs along ``axis`` ("u" or "v")."""
        if axis == "u":
            a, d = self.xz(near, lo), self.xz(far, hi)
            ax = "x" if self.uu[0] else "z"
        else:
            a, d = self.xz(lo, near), self.xz(hi, far)
            ax = "x" if self.vv[0] else "z"
        i, j = (0, 1) if ax == "x" else (1, 0)
        stairs(self.b, ax, a[i], d[i], min(a[j], d[j]), max(a[j], d[j]), self.y0 + y_near, self.y0 + y_far, c,
               fill=(self.y0 + fill) if fill is not None else self.y0 + min(y_near, y_far), **kw)

    def rail(self, axis: str, at, lo, hi, y, style="gold", gaps=(), **kw):
        ax_u = axis == "u"
        a = self.xz(lo, at) if ax_u else self.xz(at, lo)
        d = self.xz(hi, at) if ax_u else self.xz(at, hi)
        along_x = abs(a[0] - d[0]) > abs(a[1] - d[1])
        i, j = (0, 1) if along_x else (1, 0)
        sgn = 1 if d[i] > a[i] else -1

        def pos(w):
            return a[i] + sgn * (w - lo)
        g = [tuple(sorted((pos(g0), pos(g1)))) for g0, g1 in gaps]
        rail(self.b, "x" if along_x else "z", a[j], min(a[i], d[i]), max(a[i], d[i]), self.y0 + y, style, g, **kw)

    def wall(self, s: str, at, u, y, w, h, c, decal="", **kw):
        """Something flat on a face of the float: ``s`` the way it looks
        ("u+"...), ``at`` where that face is along it, ``u`` the other way."""
        side = self.side(s)
        px, pz = (self.xz(at, u) if s[0] == "u" else self.xz(u, at))
        if side[0] == "z":
            return on_wall(self.b, side, pz, px, self.y0 + y, w, h, c, decal, **kw)
        return on_wall(self.b, side, px, pz, self.y0 + y, w, h, c, decal, **kw)

    def bulbs(self, pts, pal="party", every=2.4, size=0.55):
        bulbs(self.b, [self.p(*q) for q in pts], pal, every, size)

    def bulb_rect(self, u0, u1, v0, v1, y, pal="party", every=2.4, size=0.55):
        bulb_rect(self.b, self.r(u0, u1, v0, v1), self.y0 + y, pal, every, size)




# ------------------------------------------------------- what floats are made of
class Float(Loc):
    """A parade float: :class:`Loc` with the pieces they all have."""

    def hwall(self, axis: str, at, t, lo, hi, y0, y1, c, holes=(), **kw):
        """A straight wall with holes (the kit's ``holed_wall``): ``axis`` "u"
        or "v" the way it runs, ``at`` where its middle stands across that."""
        p, q = (self.xz(lo, at), self.xz(hi, at)) if axis == "u" else (self.xz(at, lo), self.xz(at, hi))
        i, ax, fixed = (0, "x", p[1]) if abs(p[0] - q[0]) > abs(p[1] - q[1]) else (1, "z", p[0])
        sgn = 1.0 if q[i] > p[i] else -1.0

        def w(u):
            return p[i] + sgn * (u - lo)
        hs = [(min(w(a), w(e)), max(w(a), w(e)), self.y0 + s, self.y0 + h) for a, e, s, h in holes]
        holed_wall(self.b, ax, fixed, t, min(p[i], q[i]), max(p[i], q[i]), self.y0 + y0, self.y0 + y1, c, hs, **kw)

    def plate(self, u0, u1, v0, v1, top, thick, c, holes=(), **kw):
        plate(self.b, carve(self.r(u0, u1, v0, v1), [self.r(*h) for h in holes]), self.y0 + top, thick, c, **kw)

    def panels(self, s: str, at, lo, hi, y0, y1, colours: Sequence[str], decal: str, size: float = 6.0,
               d: float = 0.14, skip: Sequence[Tuple[float, float]] = (), **kw) -> None:
        """A row of printed panels along a face, one colour after another."""
        n = max(1, int(round((hi - lo) / size)))
        w = (hi - lo) / n
        for k in range(n):
            u = lo + w * (k + 0.5)
            if any(a < u < e for a, e in skip):
                continue
            self.wall(s, at, u, (y0 + y1) / 2.0, w - 0.04, y1 - y0, colours[k % len(colours)], decal, d=d, **kw)

    def rim(self, u0, u1, v0, v1, y, c: str = GOLD, h: float = 0.7, out: float = 0.35,
            sides: Sequence[str] = ("u-", "u+", "v-", "v+")) -> None:
        """A moulding round the edge of a deck, proud of it."""
        if "v-" in sides:
            self.box(u0 - out, u1 + out, y - h, y, v0 - out, v0, c)
        if "v+" in sides:
            self.box(u0 - out, u1 + out, y - h, y, v1, v1 + out, c)
        if "u-" in sides:
            self.box(u0 - out, u0, y - h, y, v0, v1, c)
        if "u+" in sides:
            self.box(u1, u1 + out, y - h, y, v0, v1, c)

    def flowers(self, s: str, at, lo, hi, y, colours: Sequence[str], every: float = 3.2, size: float = 2.2) -> None:
        """Paper flowers pinned along a face."""
        n = max(1, int((hi - lo) / every))
        side = self.side(s)
        ox, oz = OUT[side]
        for k in range(n):
            u = lo + (hi - lo) * (k + 0.5) / n
            px, pz = (self.xz(at, u) if s[0] == "u" else self.xz(u, at))
            c = colours[k % len(colours)]
            zz = size * (0.86 if k % 2 else 1.0)
            self.b.add("flower", [px + ox * 0.16, self.y0 + y + (0.35 if k % 2 else -0.2), pz + oz * 0.16],
                       [zz, zz, 0.5], c, r=[0.0, TURN[side], 0.0], collide=False)

    def under(self, u0, u1, v0, v1, colour: str, reach: float = 9.0) -> None:
        """The light a float throws on the wet street all round it."""
        n = max(1, int(round((u1 - u0) / 22.0)))
        w = (u1 - u0) / n
        for k in range(n):
            u = u0 + w * (k + 0.5)
            for v, sg in ((v0, -1.0), (v1, 1.0)):
                x, z = self.xz(u, v + sg * reach * 0.42)
                along_x = bool(self.uu[0])
                glow(self.b, x, self.y0 - 0.0, z, (w * 1.35) if along_x else reach * 2.0, colour,
                     deep=reach * 2.0 if along_x else w * 1.35)

    def ammo(self, u, y, v, s: str) -> None:
        x, z = self.xz(u, v)
        supply_ammo(self.b, x, self.y0 + y, z, self.side(s))

    def med(self, u, y, v, s: str) -> None:
        x, z = self.xz(u, v)
        supply_med(self.b, x, self.y0 + y, z, self.side(s))

    def barrel(self, u, y, v) -> None:
        x, z = self.xz(u, v)
        barrel_spot(self.b, x, self.y0 + y, z)

    def rig(self, kind: str, u, y, v, turn: float = 0.0, **kw) -> None:
        x, z = self.xz(u, v)
        self.b.rig(kind, x, self.y0 + y, z, self.yaw + turn, **kw)


def gangway(b, side: str, lo: float, hi: float, far: float, y: float = GAL, style: str = "gold",
            colour: str = PLANK_DARK, up: float = 0.0) -> None:
    """A plank bridge off the galleries: ``side`` the way its gallery looks,
    ``lo``..``hi`` along it, out over the street to ``far``; ``up``: the last
    of it is steps, to a deck that much higher."""
    if up > 0.0:
        out = OUT[side][1] if side[0] == "z" else OUT[side][0]
        foot = far - out * (up / 1.2 * 1.9)
        stairs(b, "z" if side[0] == "z" else "x", foot, far, lo, hi, y, y + up, colour, fill=y - 0.6, rise=1.2, studs=True)
        far = foot
    along_x = side[0] == "z"
    face = {"z-": 102.0, "z+": -102.0, "x+": -122.0, "x-": 122.0}[side]
    out = OUT[side][1] if along_x else OUT[side][0]
    edge = face + out * GD
    a, c = min(edge, far), max(edge, far)
    if along_x:
        slab(b, rect(lo, hi, a, c), y, 0.6, colour, studs=True)
        for u in (lo + 0.5, hi - 0.5):
            box(b, u - 0.4, u + 0.4, y - 1.3, y - 0.6, a, c, IRON)
        for u in (lo + 0.25, hi - 0.25):
            rail(b, "z", u, a, c, y, style, h=3.0, pitch=6.5)
    else:
        slab(b, rect(a, c, lo, hi), y, 0.6, colour, studs=True)
        for u in (lo + 0.5, hi - 0.5):
            box(b, a, c, y - 1.3, y - 0.6, u - 0.4, u + 0.4, IRON)
        for u in (lo + 0.25, hi - 0.25):
            rail(b, "x", u, a, c, y, style, h=3.0, pitch=6.5)
# ================================================================= ground
UPPER = (rect(-296.0, 296.0, 176.0, 296.0), rect(-296.0, -122.0, 118.0, 176.0),
         rect(122.0, 296.0, 118.0, 176.0))


def _ground(b: Area, s: Surfaces) -> None:
    """One plane of dark setts over the soil, cut for the square's pit, the
    river and the shafts; the upper quarter six units up on its terrace."""
    h = b.half + b.margin
    holes = [PIT, RIVER, DEN_SHAFT, CLUB_SHAFT, PUMP_SHAFT, CHAPEL_SHAFT, BEAD_PIT]
    for r in holes:
        s.reserve(r)
    pieces = carve(rect(-h, h, -h, h), holes)
    plate(b, pieces, 0.0, 0.6, STREET, studs=True)
    plate(b, pieces, -0.6, 5.4, SOIL)
    # the upper quarter: a stone terrace, setts on top of it
    for r in UPPER:
        s.reserve(r)
        for q in carve(r, [CHAPEL_SHAFT]):
            slab(b, q, UP - 0.6, UP - 0.6, PAVE_DARK)
            slab(b, q, UP, 0.6, STREET, studs=True)


def _under_oak(x: float, z: float) -> bool:
    """Is this where the stair round the oak stands?"""
    return x > 26.0 and -4.0 < z < 22.0


def _square(b: Area, s: Surfaces) -> None:
    """The square: a rim of flags at the street's edge, steps down all round
    to the dance floor four below, its tiles lit from under."""
    x0, x1, z0, z1 = PIT
    s.reserve(SQUARE)
    for r in carve(SQUARE, [PIT]):
        slab(b, r, WALK, WALK, PAVE, studs=True)
    # the kerb round the rim
    for (a0, a1, c0, c1) in ((SQUARE[0] - 1.0, SQUARE[1] + 1.0, SQUARE[2] - 1.0, SQUARE[2]),
                             (SQUARE[0] - 1.0, SQUARE[1] + 1.0, SQUARE[3], SQUARE[3] + 1.0),
                             (SQUARE[0] - 1.0, SQUARE[0], SQUARE[2], SQUARE[3]),
                             (SQUARE[1], SQUARE[1] + 1.0, SQUARE[2], SQUARE[3])):
        r = rect(a0, a1, c0, c1)
        s.reserve(r)
        slab(b, r, WALK - 0.1, WALK - 0.1, KERB)
    # three broad steps, each a colour of the krewe, down to the floor
    shafts = [SQ_SHAFT_A, SQ_SHAFT_B]
    t = 3.6
    for k, (top, c) in enumerate(((-0.4, PURPLE), (-1.6, GREEN), (-2.8, GOLD))):
        outer = rect(x0 + t * k, x1 - t * k, z0 + t * k, z1 - t * k)
        inner = rect(x0 + t * (k + 1), x1 - t * (k + 1), z0 + t * (k + 1), z1 - t * (k + 1))
        for r in carve(outer, [inner]):
            slab(b, r, top, top + 7.0, {PURPLE: "#6a48a8", GREEN: "#3f8a68", GOLD: "#b08a48"}[c], studs=True)
        # the nosing, picked out in the krewe's colour
        for (a0, a1, c0, c1) in ((outer[0], outer[1], inner[2] - 0.5, inner[2]), (outer[0], outer[1], inner[3], inner[3] + 0.5),
                                 (inner[0] - 0.5, inner[0], inner[2], inner[3]), (inner[1], inner[1] + 0.5, inner[2], inner[3])):
            if a1 - a0 > 60.0:
                a0, a1 = inner[0] - 0.5, inner[1] + 0.5
            box(b, a0, a1, top, top + 0.1, c0, c1, c, collide=False, material="neon")
    floor = rect(x0 + t * 3, x1 - t * 3, z0 + t * 3, z1 - t * 3)
    for r in carve(floor, shafts):
        slab(b, r, PIT_Y, 3.0, "#5a4f86", studs=True)
    # the dance floor: eight by eight, glass over lights (the parade_floor rig
    # works them); each tile a hair above the flags
    for i in range(8):
        for j in range(8):
            cx, cz = -16.0 + i * 6.0, -21.0 + j * 6.0
            if any(sh[0] - 3.0 < cx < sh[1] + 3.0 and sh[2] - 3.0 < cz < sh[3] + 3.0 for sh in shafts) or _under_oak(cx, cz):
                continue
            b.box([cx, PIT_Y + 0.08, cz], [5.8, 0.16, 5.8], "#2a2058")
    # the rim's fence: low iron, open at the middle of every side and the
    # corners, with a lamp at each opening
    for zz, gaps in ((SQUARE[2] + 0.8, [(-50.0, -38.0), (-8.0, 8.0), (24.0, 62.0)]),
                     (SQUARE[3] - 0.8, [(-62.0, -36.0), (-6.0, 8.0), (36.0, 50.0)])):
        rail(b, "x", zz, -62.0, 62.0, WALK, "dark", gaps, h=2.6, pitch=8.0)
    for xx, gaps in ((SQUARE[0] + 0.8, [(-10.0, 10.0)]), ):
        rail(b, "z", xx, -42.0, 42.0, WALK, "dark", gaps, h=2.6, pitch=8.0)
    for (x, z) in ((-10.0, -43.5), (10.0, -43.5), (-52.0, -43.5), (22.0, -43.5), (-8.0, 43.5), (10.0, 43.5),
                   (52.0, 43.5), (-63.5, -12.0), (-63.5, 12.0), (63.5, 40.0)):
        lamp(b, x, z, WALK, 10.0)
    for (x, z) in ((-22.0, 43.0), (22.0, 43.0), (-28.0, -43.0)):
        bench(b, x, z, "x", GREEN, y=WALK)


def _streets(b: Area, s: Surfaces) -> None:
    """The banquettes round the parade street with their granite kerb, the
    lanes off it, the stepped streets up to the upper quarter."""
    x0, x1, z0, z1 = RING
    # the kerb first, then the bricks behind it
    for r in (rect(x0 - 1.0, x1 + 1.0, z1, z1 + 1.0), rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z0),
              rect(x0 - 1.0, x0, z0, z1), rect(x1, x1 + 1.0, z0, z1)):
        s.lay(r, WALK - 0.1, KERB)
    for r in (rect(-122.0, 122.0, 93.0, 102.0), rect(-122.0, 122.0, -102.0, -93.0),
              rect(-122.0, -113.0, -93.0, 93.0), rect(113.0, 122.0, -93.0, 93.0)):
        s.lay(r, WALK, BANQ_C, studs=True)
    for k in range(15):
        u = -113.4 + k * 16.2
        for z in (97.5, -97.5):
            flat(b, u, WALK, z, 16.1, 8.6, "parade_herring")
    for k in range(11):
        u = -84.5 + k * 16.9
        for x in (-117.5, 117.5):
            flat(b, x, WALK, u, 8.6, 16.8, "parade_herring")
    # the lanes: flagged, a step up from the street, a drain down the middle
    for r in (rect(-230.0, -122.0, 44.0, 56.0), rect(-230.0, -122.0, -56.0, -44.0),
              rect(-74.0, -54.0, -152.0, -102.0), rect(50.0, 70.0, -152.0, -102.0),
              rect(122.0, 182.0, 30.0, 46.0), rect(122.0, 182.0, -46.0, -30.0)):
        along = r[1] - r[0] > r[3] - r[2]
        mid = (r[2] + r[3]) / 2.0 if along else (r[0] + r[1]) / 2.0
        s.lay(rect(r[0], r[1], mid - 0.8, mid + 0.8) if along else rect(mid - 0.8, mid + 0.8, r[2], r[3]),
              0.2, STREET_DARK)
        s.lay(r, 0.5, PAVE_DARK, studs=True)
    # the stepped streets: five risers, broad treads, up to the upper quarter
    for (a, c, stair) in ((-80.0, -60.0, rect(-80.0, -72.0, 102.0, 126.0)),
                          (40.0, 60.0, rect(40.0, 48.0, 102.0, 126.0))):
        s.reserve(rect(a, c, 102.0, 176.0))
        zs = [102.0, 116.0, 131.0, 146.0, 161.0, 176.0]
        for k in range(5):
            top = WALK + 1.04 * k
            for r in carve(rect(a, c, zs[k], zs[k + 1]), [stair]):
                slab(b, r, top, top, PAVE if k % 2 else PAVE_DARK, studs=True)
            box(b, a if k else a + 8.0, c, top, top + 0.08, zs[k + 1] - 0.5, zs[k + 1], KERB, collide=False)
        # the stair up the side of it to the gallery's bridge
        stairs(b, "z", 126.0, 102.0, stair[0], stair[1], WALK + 1.04, GAL, PLANK_DARK, fill=0.0)
    # the stairs up the flat lanes to the galleries
    stairs(b, "z", -127.0, -102.0, -74.0, -66.0, 0.5, GAL, PLANK_DARK, fill=0.5)
    stairs(b, "z", -127.0, -102.0, 62.0, 70.0, 0.5, GAL, PLANK_DARK, fill=0.5)
    stairs(b, "x", 147.0, 122.0, 38.0, 46.0, 0.5, GAL, PLANK_DARK, fill=0.5)
    stairs(b, "x", 147.0, 122.0, -46.0, -38.0, 0.5, GAL, PLANK_DARK, fill=0.5)


# ======================================================== the edge of town
def _edges(b: Area, rng: random.Random) -> None:
    """The far sides of the outermost streets: rows of tall houses, lit, with
    the old quarter's roofs and spires behind them; and to the south the river
    going by, its far bank, the bridge."""
    h = b.half
    lim = h + b.margin
    # what stops you: a wall inside the houses, and over the river nothing you
    # can see
    e = lim - 0.3
    for x in (-1, 1):
        box(b, x * h, x * e, 0.0, 22.0, -244.0, e, "#2a1e48")
    box(b, -h, h, 0.0, 22.0, h, e, "#2a1e48")
    for x in (-1, 1):
        box(b, x * h, x * e, BED, 60.0, -e, -244.0, "#1c2a5a", alpha=0.0)
    box(b, -h, h, BED, 60.0, -e, -h - 4.0, "#1c2a5a", alpha=0.0)
    # the rows: (side, along from, along to, ground)
    k = 0
    for side, lo, hi in (("x+", -244.0, 280.0), ("x-", -244.0, 280.0), ("z-", -274.0, 274.0)):
        u = lo
        while u < hi - 8.0:
            w = min(rng.uniform(27.0, 38.0), hi - u)
            if hi - u - w < 20.0:
                w = hi - u
            _row_house(b, rng, side, u, u + w, k)
            u += w
            k += 1
    # the roofs behind: dark blocks with a few windows lit, two spires, a
    # water tower with the krewe's crown on it
    for side in ("x+", "x-", "z-"):
        for i in range(13):
            u = -230.0 + i * 41.0 + rng.uniform(-8.0, 8.0)
            d = lim + rng.uniform(18.0, 60.0)
            w, tall = rng.uniform(26.0, 44.0), rng.uniform(44.0, 78.0)
            c = rng.choice(["#221848", "#2a1c54", "#1e1a4a"])
            x, z = {"x+": (-d, u), "x-": (d, u), "z-": (u, d)}[side]
            b.box([x, tall / 2.0 - 2.0 - i * 0.07, z], [w, tall + 4.0, w * 0.8], c, collide=False)
            b.box([x, tall + 1.8 - i * 0.07, z], [w * 0.6, 4.0, w * 0.5], c, collide=False)
            face = {"x+": x + w / 2.0, "x-": x - w / 2.0, "z-": z - w * 0.4}[side]
            for j in range(4):
                if rng.random() < 0.7 and 36.0 + j * 9.0 < tall - 3.0:
                    on_wall(b, side, face, u + rng.uniform(-w * 0.28, w * 0.28), 36.0 + j * 9.0, 2.4, 3.2, rng.choice(["#ffc86a", "#ff8ac8", "#8ad8ff"]), d=0.3, material="neon")
    for (x, z, tall) in ((-70.0, 330.0, 92.0), (-42.0, 330.0, 92.0), (330.0, 150.0, 74.0)):
        b.box([x, tall / 2.0, z], [15.0, tall, 15.0], "#3a2a6e", collide=False)
        b.cone([x, tall + 15.0, z], [15.0, 30.0, 15.0], "#241a50", collide=False)
        b.box([x, tall - 8.0, z - 7.7], [5.0, 8.0, 0.5], "#ffd27a", collide=False, material="neon")
        b.box([x, tall + 33.0, z], [0.8, 7.0, 0.8], GOLD, collide=False)
        b.box([x, tall + 33.6, z], [4.0, 0.8, 0.8], GOLD, collide=False)
    tx, tz = -340.0, -40.0
    for dx in (-9.0, 9.0):
        for dz in (-9.0, 9.0):
            b.box([tx + dx, 27.0, tz + dz], [2.0, 56.0, 2.0], "#241a50", collide=False)
    b.cyl([tx, 64.0, tz], [30.0, 22.0, 30.0], "#5a3aa0", collide=False)
    b.cyl([tx, 76.0, tz], [32.0, 2.4, 32.0], GOLD, collide=False)
    for k in range(7):
        a = k / 7.0 * math.pi * 2.0
        b.cone([tx + math.cos(a) * 14.0, 81.0, tz + math.sin(a) * 14.0], [6.0, 9.0, 6.0], GOLD, collide=False)
    # the river beyond the wall you cannot see, and the far bank
    b.box([0.0, WATER - 3.0, -520.0], [1500.0, 5.6, 448.0], "#1a2358", collide=False)
    for x in (-1, 1):
        b.box([x * 520.0, WATER - 3.0, -270.0], [448.0, 5.6, 52.0], "#1a2358", collide=False)
        b.box([x * 520.0, 2.0, 60.0], [440.0, 8.0, 560.0], "#1e1846", collide=False)
    b.box([0.0, 0.0, -760.0], [1496.0, 12.0, 40.0], "#1c1a44", collide=False)
    for k in range(34):
        x = -640.0 + k * 39.0 + rng.uniform(-9.0, 9.0)
        tall = rng.uniform(10.0, 26.0)
        if k % 3:
            b.sphere([x, 8.0, -746.0], [rng.uniform(34.0, 60.0), tall * 1.6, 24.0], "#18173c", collide=False)
        else:
            b.box([x, 6.0 + tall / 2.0, -744.0], [26.0, tall, 18.0], "#241c50", collide=False)
            b.box([x, 6.0 + tall * 0.6, -734.9], [14.0, 2.4, 0.4], "#ffc86a", collide=False, material="neon")
    # the bridge: two steel towers and the long truss, strung with lights
    bx = -430.0
    for z in (-360.0, -640.0):
        for dx in (-10.0, 10.0):
            b.box([bx + dx, 44.0, z], [5.0, 100.0, 7.0], "#3a3478", collide=False)
        b.box([bx, 91.8, z], [26.0, 4.0, 6.6], "#3a3478", collide=False)
        b.box([bx, 70.0, z], [26.0, 3.0, 6.0], "#3a3478", collide=False)
    b.box([bx, 40.0, -500.0], [24.0, 4.0, 560.0], "#4a4288", collide=False)
    for k in range(20):
        z = -230.0 - k * 28.0
        d1 = min(abs(z + 360.0), abs(z + 640.0))
        y = max(46.0, 90.0 - d1 * 0.42)
        for dx in (-10.0, 10.0):
            b.box([bx + dx, (42.0 + y) / 2.0, z], [1.4, y - 42.0, 1.4], "#3a3478", collide=False)
        b.box([bx - 11.2, y, z], [1.6, 1.6, 1.6], ["#ffd27a", "#ff8ac8", "#8affc8"][k % 3], collide=False, material="neon")


def _row_house(b, rng: random.Random, side: str, u0: float, u1: float, k: int) -> None:
    """One tall house of the far rows, eleven parts of it: the front with its
    windows in rows, a gallery or two, the door, the roof."""
    h = b.half
    ground = UP if side == "z-" or u0 > 118.0 else 0.0
    if side != "z-" and u0 < 118.0 < u1:
        ground = 0.0
    storeys = rng.choice([2, 3, 3])
    tall = ground + storeys * 11.5 + 2.0
    front = h - rng.choice([3.0, 4.2, 5.4])          # how far the front stands out
    c = FRONTS[(k * 3 + 1) % len(FRONTS)]
    # darker than the houses round the square: they are further off
    out = {"x+": -front, "x-": front, "z-": front}[side]
    back = {"x+": -(h + 9.0 + (k % 3) * 0.3), "x-": h + 9.0 + (k % 3) * 0.3, "z-": h + 9.0 + (k % 3) * 0.3}[side]
    lift = (k % 4) * 0.02
    if side[0] == "x":
        box(b, min(back, out), max(back, out), 0.0, tall + lift, u0 + 0.05, u1 - 0.05, c)
    else:
        box(b, u0 + 0.05, u1 - 0.05, 0.0, tall + lift, out, back, c)
    mid, w = (u0 + u1) / 2.0, u1 - u0
    for j in range(storeys):
        y = ground + 0.8 + j * 11.5 + (0.05 if side == "z-" else 0.0)
        if j == 0:
            # the door and a window either side of it, shut for the night
            on_wall(b, side, out, mid, y + 4.8, w * 0.84, 9.6, c, "parade_ground_" + "abc"[k % 3], d=0.14)
        else:
            sticker(b, side, out, mid, y + 5.0, w * 0.86, 7.6, "parade_row_" + "abc"[(k + j) % 3], d=0.1, neon=True)
            # its gallery: a slab and its lace
            ox, oz = OUT[side]
            reach = 4.4
            if side[0] == "x":
                box(b, min(out, out + ox * reach), max(out, out + ox * reach), y - 0.8, y, u0 + 1.0, u1 - 1.0, WHITE if k % 3 else IRON_HI)
            else:
                box(b, u0 + 1.0, u1 - 1.0, y - 0.8, y, min(out, out + oz * reach), max(out, out + oz * reach), WHITE if k % 3 else IRON_HI)
            edge = out + (ox if side[0] == "x" else oz) * (reach - 0.2)
            n = 1 if w < 30.0 else 2
            for q in range(n):
                sticker(b, side, edge, u0 + 1.0 + (w - 2.0) * (q + 0.5) / n, y + 1.7, (w - 2.0) / n, 3.4,
                        "parade_lace_white" if k % 3 else "parade_lace_dark", d=0.1)
    # the cornice, the roof behind it, a chimney with its pots
    y = tall
    ox, oz = OUT[side]
    if side[0] == "x":
        box(b, out - 0.7 * abs(ox), out + 0.7 * abs(ox), y, y + 1.6, u0, u1, CREAM)
        bk = back + ox * 0.5
        box(b, min(bk, out - ox * 2.0), max(bk, out - ox * 2.0), y, y + 4.0, u0 + 1.4, u1 - 1.4, "#3a2a68")
        box(b, min(bk + ox * 0.5, out - ox * 5.0), max(bk + ox * 0.5, out - ox * 5.0), y + 4.0, y + 7.0, u0 + 5.0, u1 - 5.0, "#32245c")
        cx, cz = out - ox * 7.0, mid + w * 0.3
    else:
        box(b, u0, u1, y, y + 1.6, out - 0.7, out + 0.7, CREAM)
        box(b, u0 + 1.4, u1 - 1.4, y, y + 4.0, out + 2.0, back - 0.5, "#3a2a68")
        box(b, u0 + 5.0, u1 - 5.0, y + 4.0, y + 7.0, out + 5.0, back - 1.0, "#32245c")
        cx, cz = mid + w * 0.3, out + 7.0
    b.box([cx, y + 7.0, cz], [3.4, 9.0, 3.4], BRICK_DARK)


# ==================================================== the fronts of the square
# where the high road leaves the galleries: (side, from, to) along the rail
GANGWAYS: Dict[str, List[Tuple[float, float]]] = {
    "z-": [(-36.0, -28.0), (38.0, 46.0)],            # King Folly's brain, the king cake
    "z+": [(-60.0, -52.0), (52.0, 60.0)],            # Monsieur Gaston's back, the Queen's stage
    "x+": [(16.0, 24.0), (-24.0, -16.0)],            # the swan's promenade, fore and aft
    "x-": [(30.0, 38.0), (-38.0, -30.0)],            # the whale's tail and her brow
}
# the corners, where one gallery turns into the next
CORNERS = [(-122.0, -112.3), (112.3, 122.0)]


def _gallery(b: Area, side: str, lo: float, hi: float, y: float, style: str = "dark",
             gaps: Sequence[Tuple[float, float]] = (), posts: float = 10.0, foot: float = WALK,
             lit: str = "#ffdf9a", baskets: bool = True, ends: Tuple[bool, bool] = (False, False),
             open_to: Sequence[Tuple[float, float]] = (), roof: str = "") -> None:
    """An iron gallery over the banquette on ``side`` of the square's fronts
    (the way they look), from ``lo`` to ``hi``: the deck, its painted ceiling,
    posts with their brackets, the lace, lanterns and baskets under it."""
    along_x = side[0] == "z"
    face = {"z-": 102.0, "z+": -102.0, "x+": -122.0, "x-": 122.0}[side]
    ox, oz = OUT[side]
    out = oz if along_x else ox
    edge = face + out * GD
    a0, a1 = min(face, edge), max(face, edge)

    def bx(u0, u1, y0, y1, d0, d1, c, **kw):
        if along_x:
            return box(b, u0, u1, y0, y1, min(d0, d1), max(d0, d1), c, **kw)
        return box(b, min(d0, d1), max(d0, d1), y0, y1, u0, u1, c, **kw)
    bx(lo, hi, y - 0.8, y, a0, a1, PLANK, studs=True)
    bx(lo + 0.3, hi - 0.3, y - 0.9, y - 0.8, face + out * 0.2, edge - out * 0.7, HAINT, collide=False)
    ink = WHITE if style == "white" else IRON_HI
    # the fascia over the posts
    bx(lo, hi, y - 1.5, y - 0.8, edge - out * 0.45, edge - out * 0.05, ink, collide=False)
    n = max(1, int(round((hi - lo) / posts)))
    step = (hi - lo) / n
    row = edge - out * 0.45
    for k in range(n + 1):
        u = lo + step * k
        u = min(max(u, lo + 0.4), hi - 0.4)
        if any(g0 - 0.2 < u < g1 + 0.2 for g0, g1 in open_to):
            continue
        p = [u, (foot + y - 1.5) / 2.0, row] if along_x else [row, (foot + y - 1.5) / 2.0, u]
        b.box(p, [0.7, y - 1.5 - foot, 0.7], ink)
        if k < n:
            sticker(b, side, row + 0.36 * out, u, y - 3.1, 6.4, 3.2, "parade_bracket_" + ("white" if style == "white" else "dark"), d=0.03)
    rail(b, "x" if along_x else "z", edge - out * 0.3, lo, hi, y, style, gaps)
    for k in range(n):
        u = lo + step * (k + 0.5)
        mid = (face + edge) / 2.0
        pos = (u, mid) if along_x else (mid, u)
        if k % 2 == 0:
            hung_lantern(b, pos[0], pos[1], y - 0.9, lit)
        elif baskets:
            basket(b, pos[0], pos[1], y - 0.9, (PINK, GOLD, "#c89aff", WHITE)[k // 2 % 4])
    if roof:
        # a light tin roof over the gallery on thin posts
        top = y + 11.1
        bx(lo, hi, top, top + 0.5, face, edge + out * 0.6, roof, collide=False)
        bx(lo, hi, top - 0.5, top, edge - out * 0.45, edge - out * 0.15, ink)
        for k in range(n + 1):
            u = min(max(lo + step * k, lo + 0.4), hi - 0.4)
            if any(g0 - 0.2 < u < g1 + 0.2 for g0, g1 in gaps):
                continue
            p = [u, y + 3.2 + (top - 0.5 - y - 3.2) / 2.0, edge - out * 0.3] if along_x else \
                [edge - out * 0.3, y + 3.2 + (top - 0.5 - y - 3.2) / 2.0, u]
            b.box(p, [0.5, top - 0.5 - y - 3.2, 0.5], ink)


def _windows(b, side: str, at: float, lo: float, hi: float, y: float, shutter: str, n: int = 0,
             lit: Sequence[str] = ("gold", "pink", "cyan"), skip: Sequence[Tuple[float, float]] = (),
             w: float = 4.0, h: float = 8.2, sill: float = 0.4, seed: int = 0, trim: str = CREAM,
             lintel: bool = True) -> None:
    """A storey of French windows on a wall: lit, with the party's shadows on
    them, louvred shutters folded back, a moulding over each."""
    n = n or max(1, int(round((hi - lo) / 10.5)))
    step = (hi - lo) / n
    for k in range(n):
        u = lo + step * (k + 0.5)
        if any(a - w * 0.5 < u < c + w * 0.5 for a, c in skip):
            continue
        kind = lit[(k * 2 + seed) % len(lit)]
        yy = y + sill + h / 2.0
        on_wall(b, side, at, u, yy, w + 0.9, h + 0.7, trim, d=0.08)
        if kind == "shut":
            on_wall(b, side, at, u, yy, w, h, shutter, "parade_louvre", d=0.14)
        else:
            on_wall(b, side, at, u, yy, w, h, "#ffd08a", "parade_win_" + kind, d=0.13, material="neon")
            for sg in (-1.0, 1.0):
                on_wall(b, side, at, u + sg * (w * 0.75 + 0.45), yy, w * 0.5, h, shutter, "parade_louvre", d=0.16)
        if lintel:
            on_wall(b, side, at, u, yy + h / 2.0 + 0.75, w + 2.6, 0.7, trim, d=0.5, collide=True)


def _cornice(b, area: Rect, y: float, c: str, sides: Sequence[str], reach: float = 0.9, dentils: bool = True) -> None:
    """The moulding along the top of a front, toothed (the teeth are paint)."""
    x0, x1, z0, z1 = area
    for side in sides:
        ox, oz = OUT[side]
        at = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[side]
        lo, hi = (x0 - 0.2, x1 + 0.2) if side[0] == "z" else (z0 + 0.01, z1 - 0.01)
        if side[0] == "z":
            box(b, lo, hi, y, y + 1.4, min(at, at + oz * reach), max(at, at + oz * reach), c)
        else:
            box(b, min(at, at + ox * reach), max(at, at + ox * reach), y, y + 1.4, lo, hi, c)
        if dentils:
            n = max(1, int(round((hi - lo) / 20.0)))
            w = (hi - lo) / n
            for k in range(n):
                on_wall(b, side, at, lo + w * (k + 0.5), y - 0.6, w - 0.06, 1.2, c, "parade_dentil", d=0.17)


def _mansard(b, area: Rect, y: float, c: str, trim: str, dormers: Sequence[Tuple[str, float]] = (),
             tiers: int = 3, rise: float = 2.4, inset: float = 2.2, crest: bool = True) -> float:
    """A stepped slate roof with dormers lit from inside, iron cresting on top."""
    x0, x1, z0, z1 = area
    for k in range(tiers):
        i = inset * (k + 0.35)
        slab(b, rect(x0 + i, x1 - i, z0 + i, z1 - i), y + rise * (k + 1), rise, c if k % 2 else "#4a3a7a", studs=k == tiers - 1)
    top = y + rise * tiers
    for side, u in dormers:
        ox, oz = OUT[side]
        at = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[side]
        if side[0] == "z":
            box(b, u - 2.6, u + 2.6, y, y + 5.4, min(at - oz * 0.3, at - oz * 7.0), max(at - oz * 0.3, at - oz * 7.0), trim)
            box(b, u - 3.2, u + 3.2, y + 5.4, y + 6.2, min(at + oz * 0.2, at - oz * 7.0), max(at + oz * 0.2, at - oz * 7.0), c)
            on_wall(b, side, at - oz * 0.3, u, y + 2.7, 3.2, 4.0, "#ffd08a", "parade_win_gold", d=0.14, material="neon")
        else:
            box(b, min(at - ox * 0.3, at - ox * 7.0), max(at - ox * 0.3, at - ox * 7.0), y, y + 5.3, u - 2.6, u + 2.6, trim)
            box(b, min(at + ox * 0.2, at - ox * 7.0), max(at + ox * 0.2, at - ox * 7.0), y + 5.3, y + 6.1, u - 3.2, u + 3.2, c)
            on_wall(b, side, at - ox * 0.3, u, y + 2.7, 3.2, 4.0, "#ffd08a", "parade_win_gold", d=0.14, material="neon")
    if crest:
        i = inset * (tiers - 1 + 0.35)
        for side, at, lo, hi in (("z-", z0 + i + 0.3, x0 + i, x1 - i), ("z+", z1 - i - 0.3, x0 + i, x1 - i)):
            n = max(1, int((hi - lo) // 8.0))
            for k in range(n):
                w = (hi - lo) / n
                sticker(b, side, at, lo + w * (k + 0.5), top + 1.0, w, 2.0, "parade_lace_gold", d=0.05)
    return top


def _chimney(b, x: float, z: float, y: float, h: float = 7.0) -> None:
    b.box([x, y + h / 2.0, z], [3.0, h, 4.4], BRICK_C)
    b.box([x, y + h + 0.35, z], [3.6, 0.7, 5.0], BRICK_DARK)
    for dz in (-1.1, 1.1):
        b.cyl([x, y + h + 1.5, z + dz], [1.1, 1.6, 1.1], ORANGE)


def _shut_house(b: Area, s: Surfaces, area: Rect, colour: str, shutter: str, faces: Dict[str, float],
                storeys: int = 2, trim: str = CREAM, roof: str = "mansard", seed: int = 0,
                shop: str = "", shop_side: str = "", shop_bg: str = PURPLE, dormers: bool = True,
                lit: Sequence[str] = ("gold", "pink", "cyan", "shut")) -> float:
    """A house of the old quarter nobody is opening the door of: solid, with
    its windows lit; ``faces`` the sides with fronts on them and the ground
    each stands on.  Returns the height of its eaves."""
    x0, x1, z0, z1 = area
    s.reserve(area)
    eaves = WALK + storeys * 12.2 + (0.4 if storeys > 2 else 0.0)
    box(b, x0, x1, 0.0, eaves, z0, z1, colour)
    for side, ground in faces.items():
        at = {"z-": z0, "z+": z1, "x-": x0, "x+": x1}[side]
        lo, hi = (x0, x1) if side[0] == "z" else (z0, z1)
        mid = (lo + hi) / 2.0
        # the plinth, and the string courses between the storeys
        for k in range(storeys):
            y = WALK + 12.2 * k
            if y < ground - 4.0:
                continue
            if k == 0 or y < ground + 1.0:
                if side == shop_side and shop:
                    sign(b, side, at, mid, max(y, ground) + 10.4, min(24.0, hi - lo - 6.0), 1.8, shop, shop_bg, GOLD, d=0.3)
                    awning(b, side, at, mid, max(y, ground) + 9.2, min(26.0, hi - lo - 4.0), shop_bg, WHITE, reach=3.4)
                _windows(b, side, at, lo + 1.0, hi - 1.0, max(y, ground), shutter, seed=seed + k, trim=trim,
                         skip=[(mid - 4.8, mid + 4.8)], lit=("shut", "gold", "shut"), h=7.0, sill=1.4, lintel=False)
                on_wall(b, side, at, mid, max(y, ground) + 4.7, 5.6, 9.4, trim, d=0.1)
                on_wall(b, side, at, mid, max(y, ground) + 4.3, 4.2, 8.4, shutter, "parade_louvre", d=0.16)
            else:
                _windows(b, side, at, lo + 1.0, hi - 1.0, y, shutter, seed=seed + k, trim=trim, lit=lit)
        _corner_quoins(b, side, at, lo, hi, max(0.0, ground), eaves, trim)
    _cornice(b, area, eaves, trim, list(faces))
    if roof == "mansard":
        ds = []
        if dormers:
            for side in faces:
                lo, hi = (x0, x1) if side[0] == "z" else (z0, z1)
                n = max(1, int((hi - lo) // 16.0))
                ds += [(side, lo + (hi - lo) * (k + 0.5) / n) for k in range(n)]
        top = _mansard(b, area, eaves, "#3e3068", trim, ds)
        _chimney(b, x0 + (x1 - x0) * 0.3, z0 + (z1 - z0) * 0.62, top, 5.0)
    else:
        slab(b, area, eaves + 0.6, 0.6, "#4a3f78", studs=True)
        room_walls(b, area, 1.0, eaves + 0.6, eaves + 3.4, trim)
        _chimney(b, x1 - 6.0, z0 + (z1 - z0) * 0.35, eaves + 0.6, 7.0)
    return eaves


def _corner_quoins(b, side: str, at: float, lo: float, hi: float, y0: float, y1: float, c: str) -> None:
    """A pilaster up each corner of a front."""
    for u in (lo + 0.78, hi - 0.78):
        on_wall(b, side, at, u, (y0 + y1) / 2.0, 1.4, y1 - y0, c, d=0.18)


def _fronts(b: Area, s: Surfaces) -> None:
    """The galleries all round the square and the shut houses on it."""
    # north: masks, lane, hotel, steps, club -- one gallery, corner to corner
    _gallery(b, "z-", -122.0, -80.0, GAL, "dark", GANGWAYS["z-"] + CORNERS, roof="#5a48a0")
    _gallery(b, "z-", -80.0, -60.0, GAL, "white", GANGWAYS["z-"] + CORNERS, posts=20.0, baskets=False)
    _gallery(b, "z-", -60.0, 40.0, GAL, "white", GANGWAYS["z-"] + CORNERS, lit="#ffd0f0")
    _gallery(b, "z-", 40.0, 60.0, GAL, "white", GANGWAYS["z-"] + CORNERS, posts=20.0, baskets=False)
    _gallery(b, "z-", 60.0, 122.0, GAL, "dark", GANGWAYS["z-"] + CORNERS, lit="#a0e8ff")
    # south: candles, lane, the market's terrace, lane, the works
    _gallery(b, "z+", -122.0, -74.0, GAL, "dark", GANGWAYS["z+"] + CORNERS, roof="#8a3a5a")
    _gallery(b, "z+", -74.0, -54.0, GAL, "dark", GANGWAYS["z+"] + CORNERS, posts=20.0, baskets=False)
    _gallery(b, "z+", -54.0, 50.0, GAL, "white", GANGWAYS["z+"] + CORNERS, lit="#c8ffd0")
    _gallery(b, "z+", 50.0, 70.0, GAL, "dark", GANGWAYS["z+"] + CORNERS, posts=20.0, baskets=False)
    _gallery(b, "z+", 70.0, 122.0, GAL, "dark", GANGWAYS["z+"] + CORNERS, lit="#ffb87a")
    # west: either side of the den's doors; east: either side of the steps
    _gallery(b, "x+", -92.6, -44.0, GAL, "dark")
    _gallery(b, "x+", -44.0, -16.0, GAL, "gold", GANGWAYS["x+"], lit="#e0b8ff", baskets=False)
    _gallery(b, "x+", 16.0, 44.0, GAL, "gold", GANGWAYS["x+"], lit="#e0b8ff", baskets=False)
    _gallery(b, "x+", 44.0, 92.6, GAL, "dark")
    _gallery(b, "x-", 46.0, 92.6, GAL, "white", lit="#ffd0f0", roof="#d85a9a")
    _gallery(b, "x-", 30.0, 46.0, GAL, "white", GANGWAYS["x-"], posts=16.0, baskets=False)
    _gallery(b, "x-", -46.0, -30.0, GAL, "dark", GANGWAYS["x-"], posts=16.0, baskets=False)
    _gallery(b, "x-", -92.6, -46.0, GAL, "dark", lit="#c8ffd0")
    # the bridges out to the floats
    for side, far in (("z-", (80.0, 82.0)), ("z+", (-79.0, -80.0)), ("x+", (-100.0, -100.0)), ("x-", (97.0, 98.4))):
        for (lo, hi), at in zip(GANGWAYS[side], far):
            gangway(b, side, lo, hi, at, up=4.5 if at == 98.4 else 0.0)
    # the shut houses: two each side of the den, the candle works, and the
    # ones behind them that fill the blocks
    _shut_house(b, s, rect(-162.0, -122.0, 56.0, 79.0), FRONTS[1], SHUTTERS[0], {"x+": 0.0, "z-": 0.0}, 2, seed=1)
    _shut_house(b, s, rect(-162.0, -122.0, 79.0, 118.0), FRONTS[3], SHUTTERS[4], {"x+": 0.0}, 3, seed=2, roof="flat")
    _shut_house(b, s, rect(-222.0, -162.0, 56.0, 118.0), FRONTS[9], SHUTTERS[2], {"z-": 0.0, "x-": 0.0}, 1, seed=3,
                dormers=False)
    _shut_house(b, s, rect(-162.0, -122.0, -79.0, -56.0), FRONTS[6], SHUTTERS[5], {"x+": 0.0, "z+": 0.0}, 3, seed=2, roof="flat")
    _shut_house(b, s, rect(-162.0, -122.0, -102.0, -79.0), FRONTS[4], SHUTTERS[3], {"x+": 0.0}, 2, seed=4)
    _shut_house(b, s, rect(-222.0, -162.0, -118.0, -56.0), FRONTS[7], SHUTTERS[0], {"z+": 0.0, "x-": 0.0, "z-": 0.0}, 1,
                seed=5, dormers=False)
    _shut_house(b, s, CANDLES, FRONTS[8], SHUTTERS[6], {"z+": 0.0, "z-": 0.0, "x+": 0.0}, 2, seed=3,
                shop="CANDLES & CURES", shop_side="z+", shop_bg="#7a1c4a")
    _shut_house(b, s, rect(-162.0, -122.0, -152.0, -102.0), FRONTS[5], SHUTTERS[4], {"z-": 0.0}, 2, seed=6)
    _shut_house(b, s, rect(-122.0, -80.0, 140.0, 176.0), FRONTS[2], SHUTTERS[2], {"x+": 2.0, "z+": UP}, 2, seed=7)
    _shut_house(b, s, rect(60.0, 122.0, 160.0, 176.0), FRONTS[0], SHUTTERS[3], {"x-": 4.0, "z+": UP}, 2, seed=8, roof="flat")
    _shut_house(b, s, rect(122.0, 172.0, 102.0, 118.0), FRONTS[9], SHUTTERS[1], {"x+": 0.0}, 2, seed=9)


# =============================================================== the krewe den
def _den(b: Area, s: Surfaces) -> None:
    """The Krewe of Misrule's float den, where everybody deploys: the nave
    the floats are built in, the carpenters' shop and the paint kitchen
    under the mezzanine, the giant heads on their shelves along it, a stair
    down to the storm arcades."""
    x0, x1, z0, z1 = DEN
    y, top = WALK, 27.0
    wallc, trim = "#6a3aa8", GOLD
    s.reserve(DEN)
    for r in carve(inset(DEN), [DEN_SHAFT]):
        slab(b, r, y, y, "#a294c8", studs=True)
    t = 2.0
    holed_wall(b, "z", x1 - 1.0, t, z0, z1, 0.0, top, wallc,
               [(-14.0, 14.0, -1.0, 19.0), (18.0, 26.0, GAL, 21.6), (-26.0, -18.0, GAL, 21.6),
                (31.0, 40.0, 15.0, 21.0), (-40.0, -31.0, 15.0, 21.0)], glass=True)
    holed_wall(b, "z", x0 + 1.0, t, z0, z1, 0.0, top, wallc,
               [(-9.0, 9.0, -1.0, 13.0), (18.0, 34.0, 16.0, 22.0), (-34.0, -18.0, 16.0, 22.0)], glass=True)
    for zz in (z0 + 1.0, z1 - 1.0):
        holed_wall(b, "x", zz, t, x0 + t, x1 - t, 0.0, top, wallc,
                   [(-152.0, -142.0, -1.0, 11.0), (-212.0, -200.0, 17.0, 23.0), (-186.0, -174.0, 17.0, 23.0),
                    (-134.0, -128.0, 17.0, 23.0)], glass=True)
    slab(b, DEN, top + 1.2, 1.2, "#3e3068", studs=True)
    # three monitors along the roof, lit from inside
    for k in range(3):
        cx = -208.0 + k * 32.0
        box(b, cx - 9.0, cx + 9.0, top + 1.2, top + 6.2, -30.0, 30.0, "#4a3a7a")
        box(b, cx - 10.0, cx + 10.0, top + 6.2, top + 7.0, -31.0, 31.0, "#2e2456")
        for side, at in (("x+", cx + 9.0), ("x-", cx - 9.0)):
            for j in range(5):
                on_wall(b, side, at, -24.0 + j * 12.0, top + 3.8, 9.0, 3.4, "#ffd890", d=0.2, material="neon")
    # the front: pilasters, the parapet stepping up to the krewe's mask
    for zz in (-43.0, -29.0, -15.6, 15.6, 29.0, 43.0):
        on_wall(b, "x+", x1, zz, (top + 1.2) / 2.0, 2.0, top + 1.2, trim if abs(zz) < 20 else CREAM, d=0.5, collide=True)
    for (w, y0, y1) in ((88.0, top + 1.2, top + 3.4), (62.0, top + 3.4, top + 6.0), (40.0, top + 6.0, top + 9.0)):
        box(b, x1 - 3.0, x1 + 0.8, y0, y1, -w / 2.0, w / 2.0, "#7a44c0")
        box(b, x1 - 3.2, x1 + 1.1, y1, y1 + 0.5, -w / 2.0 - 0.3, w / 2.0 + 0.3, trim)
        bulbs(b, [[x1 + 1.3, y1 + 0.2, -w / 2.0], [x1 + 1.3, y1 + 0.2, w / 2.0]], "gold", 2.6)
    name_board(b, x1 + 0.52, 22.4, 0.0, "KREWE OF MISRULE", 3.6, GOLD, facing="x+", depth=0.4)
    sign(b, "x+", x1 + 0.0, 0.0, 19.9, 30.0, 1.2, "FLOAT DEN  RIDERS ONLY  NO GLASS NO GLITTER NO GATORS", "#2a1658", CREAM, base=0.0, d=0.4)
    # the mask over the door: purple, gold-rimmed, a fan of feathers behind it
    my = top + 14.5
    for k in range(11):
        a = (k - 5) / 5.0 * 1.15
        c = (GREEN, PINK, CYAN, GOLD, PURPLE)[k % 5]
        b.add("feather", [x1 - 1.0 - (k % 2) * 0.3, my + math.cos(a) * 9.5, -math.sin(a) * 13.0], [5.4, 15.0, 0.8], c,
              r=[0.0, math.pi / 2.0, a], collide=False)
    b.add("mask", [x1 + 0.1, my, 0.0], [27.0, 15.0, 2.2], GOLD, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.add("mask", [x1 + 0.8, my, 0.0], [24.6, 13.2, 2.2], "#8a3aff", r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.box([x1 - 1.6, my - 4.0, 0.0], [1.2, 14.0, 1.2], IRON)
    # the great doors, swung back into the den
    for sg in (-1.0, 1.0):
        zz = sg * 15.0
        box(b, x1 - 17.0, x1 - 2.0, y, y + 18.0, zz - 0.4, zz + 0.4, "#8a3ad0")
        for side in ("z-", "z+"):
            on_wall(b, side, zz + (0.4 if side == "z+" else -0.4), x1 - 9.5, y + 9.0, 13.0, 16.0, "#8a3ad0", "parade_sun", d=0.1)
    # -------------------------------------------------- the mezzanine
    deck = "#b8885a"
    slab(b, rect(-224.0, -124.0, 28.0, 42.0), GAL, 0.8, deck, studs=True)
    slab(b, rect(-224.0, -124.0, -42.0, -28.0), GAL, 0.8, deck, studs=True)
    slab(b, rect(-224.0, -208.0, -28.0, 28.0), GAL, 0.8, deck, studs=True)
    for sg in (-1.0, 1.0):
        rail(b, "x", sg * 28.3, -208.0, -124.0, GAL, "gold", gaps=[(-134.0, -124.0)], h=3.0)
        # the landings at the galleries' doors
        slab(b, rect(-134.0, -124.0, min(sg * 17.0, sg * 28.0), max(sg * 17.0, sg * 28.0)), GAL, 0.8, deck, studs=True)
        rail(b, "z", -133.7, min(sg * 17.0, sg * 28.0), max(sg * 17.0, sg * 28.0), GAL, "gold", h=3.0)
        rail(b, "x", sg * 17.3, -134.0, -124.0, GAL, "gold", h=3.0)
        b.box([-133.2, (y + GAL - 0.8) / 2.0, sg * 17.8], [1.2, GAL - 0.8 - y, 1.2], trim)
        # the heads of other years, on the long shelf against the wall
        box(b, -222.0, -126.0, GAL, GAL + 3.0, min(sg * 39.4, sg * 42.0), max(sg * 39.4, sg * 42.0), PURPLE_DARK)
        box(b, -222.4, -125.6, GAL + 3.0, GAL + 3.5, min(sg * 38.8, sg * 42.0), max(sg * 38.8, sg * 42.0), WOOD_LIGHT)
        for k in range(8):
            on_wall(b, "z-" if sg > 0 else "z+", sg * 39.4, -216.0 + k * 12.0, GAL + 1.5, 11.8, 2.8, (PURPLE, GREEN, GOLD)[k % 3], "parade_diamond", d=0.14)
        b.rig("parade_heads", -174.0, GAL + 6.0, sg * 40.2, 0.0, points=[[-217.0 + k * 9.6, GAL + 3.4, sg * 40.2] for k in range(10)], lift=0.1,
              face=math.pi if sg > 0 else 0.0)
        stairs(b, "x", -184.0, -208.0, min(sg * 20.0, sg * 28.0), max(sg * 20.0, sg * 28.0), y, GAL, PLANK_DARK, fill=y)
        for xx in (-176.0, -160.0, -140.0):
            b.box([xx, (y + GAL - 0.8) / 2.0, sg * 28.6], [1.2, GAL - 0.8 - y, 1.2], trim)
        for xx in (-198.0, -158.0, -134.0):
            strip_light(b, xx, sg * 36.0 if xx > -170 or sg < 0 else 39.0, GAL - 0.8, 16.0, "x", "#ffe6b0")
    rail(b, "z", -208.3, -20.0, 20.0, GAL, "gold", h=3.0, pitch=8.0)
    for zz in (-14.0, 14.0):
        b.box([-208.6, (y + GAL - 0.8) / 2.0, zz], [1.2, GAL - 0.8 - y, 1.2], trim)
    strip_light(b, -217.0, 0.0, GAL - 0.8, 36.0, "z", "#ffe6b0")
    for zz in (-18.0, 0.0, 18.0):
        strip_light(b, -166.0, zz, top, 76.0, "x", "#ffeccc", width=2.0)
    # the roof's trusses, and what hangs from them out of other years' parades
    for xx in (-196.0, -168.0, -140.0):
        box(b, xx - 0.6, xx + 0.6, top - 2.2, top - 1.4, -42.0, 42.0, "#3a2a68")
        for k in range(12):
            b.box([xx, top - 0.75, -38.5 + k * 7.0], [0.7, 1.5, 0.7], "#3a2a68", collide=False)

    def hang(x, yy, z, size):
        b.box([x, (yy + size + top - 1.4) / 2.0, z], [0.15, top - 1.4 - yy - size, 0.15], IRON, collide=False)
    hang(-196.0, 18.5, 0.0, 4.4)
    b.add("star", [-196.0, 18.5, 0.0], [9.5, 9.0, 1.6], GOLD, r=[0.0, math.pi / 2.0, 0.1], collide=False, material="metal")
    hang(-168.0, 18.2, -12.0, 4.6)
    b.add("crescent", [-168.0, 18.2, -12.0], [5.6, 9.6, 1.6], "#fff0a8", r=[0.0, math.pi / 2.0, -0.2], collide=False)
    hang(-168.0, 18.6, 13.0, 3.9)
    b.add("heart", [-168.0, 18.6, 13.0], [8.0, 8.0, 1.8], HOT, r=[0.0, math.pi / 2.0, 0.12], collide=False)
    hang(-140.0, 19.0, 0.0, 3.4)
    b.add("flower", [-140.0, 19.0, 0.0], [8.0, 8.0, 1.2], CYAN, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    b.sphere([-140.0, 19.0, 0.0], [2.4, 2.4, 2.4], GOLD, collide=False)
    # ------------------------------------------------------ the floor
    for z in (-6.0, 6.0):
        for k in range(8):
            x = -199.0 + k * 6.6
            deploy_pad(b, x, z, y, GOLD if z > 0 else GREEN, 5.0)
            b.safe_spawn(x, y + 0.6, z, math.pi / 2.0)
    for zz in (-11.5, 11.5):
        b.box([-172.0, y + 0.03, zz], [92.0, 0.06, 0.6], "#ffd23a", collide=False)
    for (x, z, sz, k) in ((-150.0, 4.0, 9.0, 1), (-180.0, -16.0, 11.0, 2), (-138.0, -8.0, 8.0, 2), (-140.0, -34.0, 12.0, 1),
                          (-160.0, 24.0, 9.0, 1), (-130.0, 24.0, 8.0, 2)):
        flat(b, x, y, z, sz, sz, "parade_splat%d" % k)
    supply_ammo(b, -214.0, y, 20.0, "z-")
    supply_med(b, -214.0, y, -20.0, "z+")
    sign(b, "x+", x0 + 2.0, 0.0, 17.6, 26.0, 3.0, "MAKE NOISE  MAKE FRIENDS  MAKE IT TO MIDNIGHT", "#2a1658", GOLD, d=0.4)
    _den_shops(b, y)


def _den_shops(b: Area, y: float) -> None:
    # ---- the carpenters, under the north side: bench, tools, saw, timber
    box(b, -167.0, -155.0, y, y + 3.4, 38.6, 42.0, WOOD)
    box(b, -167.4, -154.6, y + 3.4, y + 3.9, 38.2, 42.0, WOOD_LIGHT)
    on_wall(b, "z-", 42.0, -161.0, y + 7.6, 11.0, 5.2, "#c89a62", "parade_tools", d=0.14)
    box(b, -165.0, -162.6, y + 3.9, y + 5.1, 39.4, 40.8, RED)
    box(b, -160.0, -156.0, y + 3.9, y + 4.4, 39.0, 41.0, "#e0c08a")
    box(b, -139.0, -132.0, y, y + 3.0, 33.0, 38.0, "#3a6a9a", material="metal")
    box(b, -139.4, -131.6, y + 3.0, y + 3.4, 32.6, 38.4, "#c8d0dc", material="metal")
    for k in range(4):
        box(b, -131.0, -124.0, y + 0.4 + k * 2.2, y + 1.3 + k * 2.2, 39.0, 42.0, ("#e0c08a", "#c89a62", "#b07a4a", "#d8b078")[k])
    for xx in (-130.6, -124.4):
        box(b, xx - 0.3, xx + 0.3, y, y + 9.4, 38.6, 39.0, STEEL_DARK)
    # ---- the paint kitchen, under the south side: vats, drums, cans
    for k, c in enumerate((PURPLE, GREEN, GOLD, PINK, CYAN, RED, ORANGE)):
        cx, cz = -138.0 + (k % 4) * 3.7, -39.6 + (k // 4) * 3.6
        b.cyl([cx, y + 1.9, cz], [3.4, 3.8, 3.4], "#d8d4e4", material="metal")
        b.cyl([cx, y + 3.9, cz], [2.8, 0.3, 2.8], c, collide=False)
        b.box([cx, y + 2.0, cz + 1.44], [1.6, 1.4, 0.1], c, collide=False)
    b.cyl([-159.0, y + 2.2, -36.0], [7.0, 4.4, 7.0], "#8a93a8", material="metal")
    b.cyl([-159.0, y + 4.45, -36.0], [6.2, 0.2, 6.2], "#f0e8d8", collide=False)
    for k in range(3):
        box(b, -168.0, -164.8, y + 0.2 + k * 2.45, y + 0.6 + k * 2.45, -42.0, -34.1, WOOD)
        for j in range(4):
            c = (PINK, GREEN, GOLD, CYAN, PURPLE, RED)[(k * 2 + j) % 6]
            b.cyl([-166.4, y + 1.3 + k * 2.45, -41.0 + j * 2.0], [1.4, 1.4, 1.4], c)
    for zz in (-41.8, -34.2):
        box(b, -168.0, -164.8, y, y + 6.6, zz - 0.2, zz + 0.2, WOOD_DARK)
    # ---- the wardrobe: racks of last year's finery, a cutting table
    for zz in (-39.8, -34.4):
        box(b, -192.0, -174.0, y + 5.2, y + 5.5, zz - 0.15, zz + 0.15, "#c8d0dc", material="metal")
        for xx in (-191.6, -183.0, -174.4):
            box(b, xx - 0.2, xx + 0.2, y, y + 5.2, zz - 0.2, zz + 0.2, "#8a93a8", material="metal")
        for k in range(8):
            u = -190.6 + k * 2.15
            c = (PURPLE, GOLD, GREEN, PINK, CYAN, RED, WHITE, ORANGE)[(k + (3 if zz < -36 else 0)) % 8]
            box(b, u - 0.85, u + 0.85, y + 0.9, y + 5.0, zz - 0.75, zz + 0.75, c)
    # ---- the riders' corner: a sofa, the urn, the noticeboard
    box(b, -222.0, -212.0, y, y + 1.8, -41.6, -38.0, HOT, studs=True)
    box(b, -222.0, -212.0, y + 1.8, y + 4.0, -41.6, -40.4, HOT)
    box(b, -208.0, -201.0, y, y + 3.2, -41.6, -38.6, WHITE)
    b.cyl([-206.0, y + 4.2, -40.2], [1.8, 2.0, 1.8], "#c8d0dc", material="metal")
    box(b, -204.4, -202.0, y + 3.2, y + 3.9, -41.0, -39.4, "#f0b0d0")
    on_wall(b, "z+", -42.0, -205.0, y + 7.6, 9.0, 5.0, "#c89a62", "parade_notices", d=0.14)
    box(b, -218.0, -214.0, y, y + 1.2, -35.4, -32.4, PLANK_DARK)
    # ---- barrels of beads under the west end, sorted by colour, more or less
    for k, c in enumerate((PURPLE, GREEN, GOLD, PINK)):
        cz = 26.0 + (k % 2) * 4.0
        cx = -221.8 + (k // 2) * 4.0
        b.cyl([cx, y + 1.7, cz], [3.6, 3.4, 3.6], WOOD)
        b.sphere([cx, y + 3.4, cz], [3.0, 1.8, 3.0], c, collide=False)
    # ---- the float they never finished: chassis, ribs of lath, steps up to it
    x0, x1, z0, z1 = -182.0, -156.0, -26.0, -14.0
    box(b, x0, x1, y + 2.0, y + 3.2, z0, z1, PLANK, studs=True)
    for xx in (x0 + 3.0, x1 - 3.0):
        for zz in (z0 + 1.0, z1 - 1.0):
            b.cyl([xx, y + 1.0, zz], [2.0, 1.0, 2.0], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    box(b, x0 + 1.0, x1 - 1.0, y + 0.9, y + 2.0, z0 + 2.0, z1 - 2.0, STEEL_DARK)
    stairs(b, "x", x1 + 5.0, x1, z0 + 2.0, z1 - 2.0, y, y + 3.2, WOOD_LIGHT, fill=y)
    for k in range(5):
        xx = x0 + 3.0 + k * 3.6
        hh = 8.0 + 3.0 * math.sin(k / 4.0 * math.pi)
        for zz in (z0 + 1.2, z1 - 1.2):
            box(b, xx - 0.25, xx + 0.25, y + 3.2, y + 3.2 + hh, zz - 0.25, zz + 0.25, WOOD_LIGHT)
        box(b, xx - 0.25, xx + 0.25, y + 3.2 + hh, y + 3.7 + hh, z0 + 0.95, z1 - 0.95, WOOD_LIGHT)
    sign(b, "z+", z1, -169.0, y + 1.6, 16.0, 1.6, "THE KING'S CHARIOT  WET PAINT", CREAM, "#7a1c4a", d=0.2)




# ============================================================== the floats
PEARL = "#fbf4ff"
BLUSH = "#ffb4dc"
LILAC = "#b88ae4"


def _swan(b: Area) -> None:
    """HER GRACE: half swan, half dragon, half paddle steamer, stopped dead
    right across the den's doors.  Steps up into her on both sides, so the
    way from the den to the square goes through the middle of her; the bead
    vault aft, the colonnade forward with the stair in it, the promenade the
    galleries' gangways come out on, and the throne under the crown."""
    f = Float(b, -89.0, 0.0, 1)
    water = ("#2a7ae0", "#3a9af0")
    # the water she sits on, the hull, the main deck
    for (u0, u1) in ((-30.0, -5.0), (5.0, 30.0)):
        f.box(u0, u1, 0.0, 2.0, -12.0, 12.0, water[0])
        f.box(u0, u1, 2.0, 4.4, -11.0, 11.0, PEARL)
        f.slab(u0, u1, -11.0, 11.0, 5.0, 0.6, LILAC, studs=True)
        for s, at in (("v-", -12.0), ("v+", 12.0)):
            f.panels(s, at, u0, u1, 0.1, 2.0, water, "parade_wave", 6.2)
        for s, at in (("v-", -11.0), ("v+", 11.0)):
            f.panels(s, at, u0, u1, 2.05, 4.35, (PEARL, BLUSH), "parade_scallop", 5.0)
    f.box(-5.0, 5.0, 0.0, 4.4, -4.4, 4.4, "#d8b8f0")
    f.slab(-5.0, 5.0, -4.4, 4.4, 5.0, 0.6, LILAC, studs=True)
    for sg in (-1.0, 1.0):
        f.flight("v", sg * 12.0, sg * 4.4, -5.0, 5.0, 0.0, 5.0, "#e0a828", fill=0.0, studs=True)
        # the board over the steps, hung from the promenade
        f.box(-5.0, 5.0, 11.3, 13.2, sg * 10.9 - 0.25, sg * 10.9 + 0.25, PURPLE)
        f.wall("v+" if sg > 0 else "v-", sg * 11.15, 0.0, 12.25, 9.6, 1.6, PURPLE,
               sign_decal("HER GRACE", PURPLE, GOLD, 6.0), d=0.12)
    f.flight("u", -38.4, -30.0, -4.0, 4.0, 0.0, 5.0, "#e0a828", fill=0.0, studs=True)
    # ---- the bead vault: chests of beads down both sides, a way through
    wt, wb = 13.2, 5.0
    win = [(-25.0, -21.0, 7.6, 11.4), (-18.5, -14.5, 7.6, 11.4), (-12.0, -8.0, 7.6, 11.4)]
    for sg in (-1.0, 1.0):
        f.hwall("u", sg * 10.5, 1.0, -28.0, -6.0, wb, wt, PEARL, win)
        s, at = ("v+", 11.0) if sg > 0 else ("v-", -11.0)
        f.panels(s, at, -28.0, -6.0, 5.05, 7.4, (BLUSH, PEARL), "parade_scallop", 5.0)
        f.panels(s, at, -28.0, -6.0, 11.6, 13.15, (PEARL, BLUSH), "parade_scallop", 5.0)
        for a, c, y0, y1 in win:
            f.box(a - 0.3, c + 0.3, y1, y1 + 0.4, sg * 11.0, sg * 11.35, GOLD)
            f.box(a - 0.3, c + 0.3, y0 - 0.4, y0, sg * 11.0, sg * 11.35, GOLD)
        for k, (cx, c) in enumerate(((-24.0, PURPLE), (-18.0, GOLD), (-12.0, GREEN))):
            f.box(cx - 2.2, cx + 2.2, 5.0, 7.2, sg * 7.2 - 1.4, sg * 7.2 + 1.4, PLANK_DARK)
            f.box(cx - 2.4, cx + 2.4, 6.3, 6.8, sg * 7.2 - 1.6, sg * 7.2 + 1.6, GOLD)
            f.ball(cx, 7.2, sg * 7.2, 3.8, 2.0, 2.2, c)
            f.ball(cx + 0.9, 7.5, sg * 7.2 + 0.3, 1.8, 1.6, 1.4, (PINK, CYAN, HOT)[k])
    f.hwall("v", -27.5, 1.0, -10.0, 10.0, wb, wt, PEARL, [(-3.2, 3.2, 4.0, 12.8)])
    f.hwall("v", -6.5, 1.0, -10.0, 10.0, wb, wt, PEARL, [(-4.0, 4.0, 4.0, 12.8)])
    f.box(-21.0, -13.0, 12.6, 13.2, -0.5, 0.5, "#ffe8b0", material="neon", collide=False)
    # ---- the colonnade and the stair up out of it
    hole = (9.0, 22.0, -9.6, -3.6)
    f.flight("u", hole[0], hole[1], hole[2], hole[3], 5.0, 14.0, PLANK, fill=5.0)
    for u in (8.0, 16.0, 24.0):
        for v in (-10.2, 10.2):
            f.cyl(u, (wb + wt) / 2.0, v, 1.3, wt - wb, GOLD, material="metal")
    f.rail("u", 10.7, 5.2, 27.0, 5.0, "gold", gaps=[(15.4, 16.6), (23.4, 24.6)])
    f.rail("u", -10.7, 5.2, 27.0, 5.0, "gold", gaps=[(15.4, 16.6), (23.4, 24.6)])
    f.box(8.0, 25.0, 12.6, 13.2, 3.5, 4.5, "#ffd0ec", material="neon", collide=False)
    # a shell sofa and the punch bowl nobody finished
    f.box(24.0, 27.0, 5.0, 6.6, 3.8, 9.4, HOT, studs=True)
    f.box(26.0, 27.0, 6.6, 9.4, 3.8, 9.4, HOT)
    f.box(13.0, 17.0, 5.0, 8.0, 3.0, 6.0, WHITE)
    f.shape("bowl", 15.0, 8.9, 4.5, 3.2, 1.9, 3.2, CYAN)
    # ---- the promenade
    f.plate(-28.0, 28.0, -11.0, 11.0, 14.0, 0.8, LILAC, holes=[hole], studs=True)
    f.rim(-28.0, 28.0, -11.0, 11.0, 13.75, GOLD, 0.55)
    f.rail("u", 10.75, -28.0, 28.0, 14.0, "gold", gaps=[(-24.0, -16.0), (16.0, 24.0)])
    f.rail("u", -10.75, -28.0, 28.0, 14.0, "gold")
    f.rail("v", 27.75, -10.4, 10.4, 14.0, "gold")
    f.rail("v", -27.75, -10.4, 10.4, 14.0, "gold")
    f.rail("u", hole[3] + 0.3, hole[0], 20.4, 14.0, "gold", pitch=6.0)
    f.rail("v", hole[0] - 0.3, hole[2], hole[3], 14.0, "gold", pitch=6.0)
    # the tower of glasses in the middle of it, and the bar
    f.box(-10.0, 2.0, 14.0, 17.2, -1.7, 1.7, "#8a3ad0")
    f.box(-10.4, 2.4, 17.2, 17.7, -2.1, 2.1, GOLD)
    f.panels("v-", -1.7, -10.0, 2.0, 14.05, 17.15, ("#8a3ad0", HOT), "parade_diamond", 3.0)
    f.panels("v+", 1.7, -10.0, 2.0, 14.05, 17.15, ("#8a3ad0", HOT), "parade_diamond", 3.0)
    for k, (du, h) in enumerate(((-1.6, 0.0), (0.0, 0.0), (1.6, 0.0), (-0.8, 1.7), (0.8, 1.7), (0.0, 3.4))):
        f.shape("flute", -4.0 + du, 18.6 + h, 0.0, 1.1, 1.8, 1.1, "#ffe8a0", material="metal")
    f.ammo(8.0, 14.0, 7.2, "v-")
    # ---- the throne deck
    # (its columns stand at the promenade's edge, out of the way of whoever is running)
    for u in (-15.0, -4.0, 7.0):
        f.box(u - 0.6, u + 0.6, 21.2, 22.2, -10.6, 10.6, GOLD)
        for v in (-10.1, 10.1):
            f.cyl(u, 17.6, v, 1.1, 7.2, GOLD, material="metal")
    f.flight("u", -27.0, -16.0, -3.0, 3.0, 14.0, 23.0, PLANK, fill=14.0)
    f.plate(-16.0, 8.0, -8.0, 8.0, 23.0, 0.8, HOT, studs=True)
    f.rim(-16.0, 8.0, -8.0, 8.0, 22.75, GOLD, 0.55)
    f.rail("u", 7.75, -16.0, 8.0, 23.0, "gold")
    f.rail("u", -7.75, -16.0, 8.0, 23.0, "gold")
    f.rail("v", 7.75, -7.4, 7.4, 23.0, "gold")
    f.rail("v", -15.75, -7.4, 7.4, 23.0, "gold", gaps=[(-3.0, 3.0)])
    f.box(3.0, 6.6, 23.0, 25.0, -2.6, 2.6, PURPLE, studs=True)
    f.box(5.6, 6.6, 25.0, 30.0, -2.6, 2.6, PURPLE)
    f.box(3.0, 6.6, 25.0, 26.6, -3.2, -2.6, GOLD)
    f.box(3.0, 6.6, 25.0, 26.6, 2.6, 3.2, GOLD)
    x, z = f.xz(6.2, 0.0)
    b.add("fan", [x, 31.0, z], [9.0, 4.6, 0.7], GOLD, r=[0.0, f.yaw, 0.0], collide=False, material="metal")
    # the crown over all of it, on its four posts
    for u in (-13.0, 6.9):
        for v in (-7.0, 7.0):
            f.cyl(u, 28.4, v, 0.8, 10.8, GOLD, material="metal")
    f.shape("ring", -3.05, 34.4, 0.0, 24.0, 2.0, 18.0, GOLD, material="metal")
    f.shape("spikecrown", -3.05, 38.6, 0.0, 22.6, 7.4, 16.8, GOLD, material="metal")
    # ---- breast, neck and tail
    f.box(30.0, 33.0, 0.6, 9.4, -8.0, 8.0, PEARL)
    f.box(33.0, 35.4, 1.8, 7.6, -5.0, 5.0, PEARL)
    f.box(26.0, 31.0, 5.0, 15.6, -3.6, 3.6, PEARL)
    f.panels("u+", 33.0, -8.0, -5.0, 0.7, 9.3, (BLUSH,), "parade_scallop", 3.0)
    f.panels("u+", 33.0, 5.0, 8.0, 0.7, 9.3, (BLUSH,), "parade_scallop", 3.0)
    f.panels("u+", 35.4, -5.0, 5.0, 1.9, 7.5, (PEARL, BLUSH), "parade_scallop", 5.0)
    f.panels("u+", 31.0, -3.6, 3.6, 9.5, 15.5, (PEARL, BLUSH), "parade_scallop", 3.6)
    for k in range(9):
        a = (k - 4) / 4.0
        f.tilt(-30.2 - (k % 2) * 0.4, 19.5 - abs(a) * 2.4, a * 8.6, 0.5, 13.0, 3.6, (PEARL, BLUSH, "#d8a0ff")[k % 3],
               roll=a * 0.55, pitch=-0.42)
    f.bulb_rect(-30.0, 30.0, -11.0, 11.0, 4.7, "gold", 2.6)
    f.bulb_rect(-28.0, 28.0, -11.0, 11.0, 13.5, "pink", 2.4)
    f.bulb_rect(-16.0, 8.0, -8.0, 8.0, 22.5, "gold", 2.4)
    f.under(-30.0, 30.0, -12.0, 12.0, "pink")
    f.rig("parade_swan", 28.6, 15.0, 0.0, crown=1)
    f.rig("parade_wings", 0.0, 14.6, 0.0, half=11.4)


def _folly(b: Area) -> None:
    """KING FOLLY: the head of a jester, thirty-odd feet of papier-mache.
    His tongue is the stair up to the stage in his mouth, there are doors in
    both cheeks, the gallery's gangway comes in at the back of his neck, and
    over the stage is the room behind his eyes, where a hamster does the
    thinking."""
    f = Float(b, -36.0, 69.0, 0)
    face, deck = "#fff4e4", "#b8885a"
    motley = (PURPLE, GREEN, GOLD, HOT)
    # the bed of the float: a foil fringe all round it
    f.box(-30.0, 30.0, 0.0, 4.4, -9.0, 11.0, PURPLE_DARK)
    f.slab(-30.0, 30.0, -9.0, 11.0, 5.0, 0.6, deck, studs=True)
    for u0, u1 in ((-14.0, -1.0), (9.0, 22.0)):
        f.box(u0, u1, 0.0, 5.0, -11.0, -9.0, PURPLE_DARK)
        f.panels("v-", -11.0, u0, u1, 0.2, 4.3, motley, "parade_fringe", 3.25)
        f.rim(u0, u1, -11.0, -9.0, 5.0, GOLD, sides=("v-",))
    for u0, u1 in ((-30.0, -14.0), (22.0, 30.0)):
        f.panels("v-", -9.0, u0, u1, 0.2, 4.3, motley, "parade_fringe", 4.0)
        f.rim(u0, u1, -9.0, 11.0, 5.0, GOLD, sides=("v-",))
        f.rail("u", -8.7, u0 + 0.3, u1 - 0.3, 5.0, "gold", h=2.8)
        f.rail("u", 10.7, u0 + 0.3, u1 - 0.3, 5.0, "gold", h=2.8)
    f.panels("v+", 11.0, -30.0, 30.0, 0.2, 4.3, motley, "parade_fringe", 4.0)
    f.rim(-30.0, 30.0, -9.0, 11.0, 5.0, GOLD, sides=("v+",))
    for s, at in (("u-", -30.0), ("u+", 30.0)):
        f.panels(s, at, -9.0, -4.0, 0.2, 4.3, (GREEN, PURPLE), "parade_fringe", 2.5)
        f.panels(s, at, 6.0, 11.0, 0.2, 4.3, (HOT, GOLD), "parade_fringe", 2.5)
        sg = -1.0 if s == "u-" else 1.0
        f.flight("u", sg * 36.4, sg * 30.0, -4.0, 6.0, 0.0, 5.0, "#e0a828", fill=0.0, studs=True)
        for v0, v1 in ((-8.7, -4.0), (6.0, 10.7)):
            f.rail("v", sg * 29.7, v0, v1, 5.0, "gold", h=2.8, pitch=4.7)
    # his tongue
    f.flight("v", -15.6, -9.0, -1.0, 9.0, 0.0, 5.0, "#ff4a6a", fill=0.0, studs=True)
    # ---- the head
    t = 1.2
    f.hwall("u", -9.0 + t / 2, t, -14.0, 22.0, 5.0, 17.0, face, [(-6.0, 14.0, 4.0, 15.4)])
    f.hwall("u", -9.0 + t / 2, t, -14.0, 22.0, 17.0, 28.5, face, [(-7.2, -0.8, 19.6, 25.8), (8.8, 15.2, 19.6, 25.8)])
    f.hwall("u", 11.0 - t / 2, t, -14.0, 22.0, 5.0, 28.5, "#5a24b0", [(0.0, 8.0, 13.0, 21.4)])
    # (nothing under the gangway's door: the landing stands there)
    for at, sg, c in ((-14.0, -1.0, PURPLE), (22.0, 1.0, GREEN)):
        uu = at - sg * t / 2
        f.hwall("v", uu, t, -9.0 + t, 11.0 - t, 5.0, 17.0, face, [(-5.0, 3.0, 4.0, 13.6)])
        f.hwall("v", uu, t, -9.0 + t, 11.0 - t, 17.0, 28.5, face, [(-2.6, 5.4, 19.4, 25.4)])
        # the ears, with rings in them
        s = "u+" if sg > 0 else "u-"
        for (v0, v1, y0, y1) in ((-4.2, -2.6, 17.6, 27.0), (5.4, 7.0, 17.6, 27.0), (-2.6, 5.4, 25.4, 27.4), (-2.6, 5.4, 17.4, 19.4)):
            f.box(at, at + sg * 1.8, y0, y1, v0, v1, "#ffd8c0")
        f.shape("ring", at + sg * 1.0, 15.4, 1.4, 1.2, 4.6, 4.6, GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0])
        f.box(at, at + sg * 0.5, 5.0, 13.6, -5.8, -5.0, c)
        f.box(at, at + sg * 0.5, 5.0, 13.6, 3.0, 3.8, c)
        f.box(at, at + sg * 0.5, 13.6, 14.6, -5.8, 3.8, c)
    # the back of his cap, in diamonds -- and the note the krewe pinned there
    for (lo, hi, y0, y1) in ((-13.9, -0.5, 5.1, 12.9), (8.5, 21.9, 5.1, 12.9), (-13.9, -0.5, 13.1, 20.9), (8.5, 21.9, 13.1, 20.9),
                             (-13.9, 4.0, 21.6, 28.4), (4.0, 21.9, 21.6, 28.4)):
        k = int(y0 // 8) + (1 if lo > 0 else 0)
        f.panels("v+", 11.0, lo, hi, y0, y1, ((PURPLE, "#7a3ae0"), ("#7a3ae0", PURPLE))[k % 2], "parade_diamond", 6.7)
    for u in (-0.5, 8.5):
        f.box(u - 0.4, u + 0.4, 13.0, 21.8, 11.0, 11.5, GOLD)
    f.box(-0.9, 8.9, 21.4, 22.2, 11.0, 11.6, GOLD)
    x, z = f.xz(14.4, 11.24)
    b.box([x, 17.2, z], [5.4, 3.6, 0.1], "#fffdf0", r=[0.0, TURN[f.side("v+")], 0.1], collide=False,
          decal=sign_decal("KICK ME", "#fffdf0", "#c4182e", 1.5))
    # half his face is painted: motley down one side of it
    f.panels("v-", -9.0, 14.4, 21.8, 17.1, 19.4, (GOLD, GREEN), "parade_diamond", 3.7)
    f.panels("v-", -9.0, 15.4, 21.8, 19.5, 28.2, (GREEN, GOLD), "parade_diamond", 3.2)
    # the mouth: lips that go up at the corners, teeth, rosy cheeks, the nose
    lip = "#e0123a"
    f.box(-6.0, 14.0, 15.4, 16.7, -10.4, -9.0, lip)
    for sg, u in ((-1.0, -6.0), (1.0, 14.0)):
        for (o0, o1, y0, y1) in ((0.0, 1.1, 6.6, 16.9), (1.1, 2.4, 12.0, 17.6), (2.4, 3.6, 14.6, 18.6), (3.6, 4.6, 16.6, 19.0)):
            f.box(min(u + sg * o0, u + sg * o1), max(u + sg * o0, u + sg * o1), y0, y1, -10.2 + o0 * 0.08, -9.0, lip)
        x, z = f.xz(u + sg * 4.4, -9.15)
        b.add("disc", [x, 12.6, z], [6.2, 6.2, 0.7], PINK, r=[0.0, math.pi, 0.0], collide=False)
    for k in range(6):
        f.box(-5.7 + k * 3.35, -5.7 + k * 3.35 + 2.6, 13.6, 15.4, -8.9, -7.8, WHITE)
    for u in (-5.8, -3.2, 9.4, 12.0):
        f.box(u, u + 2.1, 5.0, 6.6, -8.9, -7.8, WHITE)
    f.ball(4.0, 18.3, -10.6, 5.6, 5.6, 5.2, RED)
    for sg, u in ((-1.0, -4.0), (1.0, 12.0)):     # the whites of his eyes
        f.box(u - 3.9, u + 3.9, 25.8, 26.7, -10.0, -9.0, WHITE)
        f.box(u - 3.9, u + 3.9, 18.7, 19.6, -10.0, -9.0, WHITE)
        for e in (-3.9, 3.2):
            f.box(u + e, u + e + 0.7, 19.6, 25.8, -10.0, -9.0, WHITE)
    # the ruff, in points round the chin
    for k in range(11):
        u = -14.0 + k * 3.6
        if -3.0 < u < 11.0:
            continue
        f.tilt(u, 5.5, -11.9, 3.3, 3.6, 0.5, (WHITE, PINK)[k % 2], roll=-0.86)
        f.tilt(u + 1.8, 6.1, -11.0, 2.6, 2.6, 0.4, (GOLD, WHITE)[k % 2], roll=-0.5)
    # ---- the stage in his mouth, its curtain, the way up behind it
    land = 13.0
    f.box(0.0, 7.6, 5.0, land, 3.6, 9.8, PLANK_DARK)
    f.flight("u", 0.0, -8.7, 3.6, 9.8, land, 5.0, PLANK, fill=5.0, rise=1.34)
    f.flight("u", 7.6, 13.2, 3.6, 9.8, land, 17.0, PLANK, fill=5.0, rise=1.34)
    f.box(13.2, 20.8, 5.0, 16.2, 3.6, 9.8, PLANK_DARK)
    f.panels("v-", 3.6, -2.0, 20.8, 5.1, 12.9, (RED,), "parade_curtain", 5.7)
    f.box(-2.4, 20.8, 12.9, 13.7, 3.1, 3.6, GOLD)
    for k in range(5):
        u = 0.0 + k * 4.4
        f.wall("v-", 3.1, u, 12.2, 4.3, 1.5, RED, "parade_curtain", d=0.2)
    f.box(16.6, 19.6, 5.0, 8.4, -2.0, 2.4, "#8a3ad0", studs=True)
    f.box(-12.2, -9.6, 5.0, 7.4, -7.4, -4.4, HOT, studs=True)
    f.cyl(4.0, 7.3, -3.0, 0.4, 4.6, "#c8d0dc", material="metal")
    f.cyl(4.0, 5.15, -3.0, 2.4, 0.3, "#c8d0dc", material="metal")
    f.box(3.6, 4.4, 9.4, 10.6, -3.4, -2.6, BLACK)
    for k in range(5):
        f.box(-5.0 + k * 4.2, -4.0 + k * 4.2, 15.7, 16.2, -6.6, -5.6, (PINK, GOLD, CYAN, GOLD, PINK)[k], material="neon", collide=False)
    # ---- the room behind his eyes
    hole = (-5.6, 13.2, 3.6, 9.8)
    f.plate(-12.8, 20.8, -7.8, 9.8, 17.0, 0.8, "#c86a9a", holes=[hole], studs=True)
    f.rail("u", hole[2] - 0.3, hole[0] - 0.4, 12.0, 17.0, "gold", h=3.0)
    f.rail("v", hole[0] - 0.4, hole[2], hole[3], 17.0, "gold", h=3.0, pitch=5.4)
    f.box(-14.0, 22.0, 28.5, 29.5, -9.0, 11.0, "#4a1c8c")
    for u in (-8.0, 4.0, 16.0):
        f.box(u - 3.0, u + 3.0, 28.0, 28.5, -2.5, -1.5, "#ffe8a0", material="neon", collide=False)
    # what he thinks with: the desk of levers, the wires, the wheel's stand
    f.box(0.4, 7.6, 17.0, 20.4, -7.6, -5.0, "#3a6a9a", material="metal")
    f.box(0.2, 7.8, 20.4, 20.8, -7.8, -4.8, "#c8d0dc", material="metal")
    f.wall("v+", -5.0, 4.0, 18.8, 6.4, 1.8, "#1c1830", sign_decal("THINK  OR ELSE", "#1c1830", "#6aff5a", 3.6), d=0.12, material="neon")
    f.box(-12.6, -11.8, 17.0, 26.0, 4.6, 5.4, IRON)
    f.box(-7.0, -6.2, 17.0, 21.4, 4.6, 5.4, IRON)
    f.wall("v-", 9.8, 18.0, 23.4, 5.0, 5.0, "#c89a62", "parade_notices", d=0.14)
    f.ammo(17.6, 17.0, 0.6, "u-")
    # ---- the cap: a band of gold, the crown of it in three colours
    f.box(-15.4, 23.4, 29.5, 32.0, -10.4, 12.4, GOLD)
    f.panels("v-", -10.4, -15.4, 23.4, 29.6, 31.9, (GOLD, "#ffd86a"), "parade_foil", 4.3)
    for u0, u1, c in ((-14.0, -2.0, PURPLE), (-2.0, 10.0, GREEN), (10.0, 22.0, HOT)):
        f.box(u0, u1, 32.0, 35.4, -9.0, 11.0, c)
        f.box(u0 + 1.0, u1 - 1.0, 35.4, 37.6, -6.4, 8.4, c)
    f.bulb_rect(-15.4, 23.4, -10.4, 12.4, 30.8, "krewe", 2.4, 0.7)
    f.bulbs([(-7.6, 6.0, -10.7), (-7.6, 11.6, -10.7)], "fire", 1.9)
    f.bulbs([(15.6, 6.0, -10.7), (15.6, 11.6, -10.7)], "fire", 1.9)
    f.bulbs([(-5.6, 17.3, -10.7), (14.0, 17.3, -10.7)], "fire", 1.96)
    f.bulb_rect(-30.0, 30.0, -9.2, 11.2, 4.6, "party", 2.8)
    f.under(-30.0, 30.0, -9.0, 11.0, "violet")
    f.rig("parade_folly", 4.0, 0.0, -9.0, turn=math.pi / 2.0)
    f.rig("parade_hamster", -9.4, 21.2, 7.4)
    # the two ends of the float: hands to juggle with, his jester's stick
    for v in (-4.6, 6.6):
        f.box(-23.0, -21.0, 5.0, 9.0, v - 1.0, v + 1.0, GOLD)
    f.rig("parade_juggle", -22.0, 9.0, 1.0)
    f.box(25.0, 27.0, 5.0, 6.2, 6.6, 8.6, GOLD)
    f.rig("parade_marotte", 26.0, 6.2, 7.6)


def _cake(b: Area) -> None:
    """THE KING CAKE: three layers of it with the sugar on in purple, green
    and gold, each a terrace to climb by the steps cut at either end; one
    slice is out of the front, and in the hollow behind it sits the baby
    everybody has been looking for."""
    f = Float(b, 42.0, 69.0, 0)
    crumb, crust = "#f0b868", "#d88a3a"
    icing = "#fff2f8"
    f.box(-30.0, 30.0, 0.0, 1.2, -13.0, 13.0, "#ffd86a", studs=True, material="metal")
    f.panels("v-", -13.0, -30.0, 30.0, 0.05, 1.15, ("#ffd86a", "#fff0b0"), "parade_scallop", 3.0)
    lv = ((1.2, 5.6, 28.0, -11.6, PURPLE), (5.6, 10.0, 22.0, -5.0, GREEN), (10.0, 14.4, 16.0, 1.0, GOLD))
    for k, (y0, y1, half, v0, c) in enumerate(lv):
        sugar = {PURPLE: "#a86aff", GREEN: "#4ae080", GOLD: "#ffd84a"}[c]
        for u0, u1, a, e in ((-half, -8.0, v0, 13.0), (8.0, half, v0, 13.0), (-8.0, 8.0, 6.0, 13.0)):
            f.box(u0, u1, y0, y1 - 0.7, a, e, crumb)
            f.box(u0, u1, y1 - 0.7, y1, a, e, sugar, studs=True)
        for sg in (-1.0, 1.0):
            # the sides: crust, and the icing running down it
            s = "u-" if sg < 0 else "u+"
            lo, hi = (-half, -8.0) if sg < 0 else (8.0, half)
            f.panels("v-", v0, lo, hi, y0 + 0.05, y1 - 0.75, (crust,), "parade_crumb", 5.0)
            f.panels(s, sg * half, v0, 13.0, y0 + 0.05, y1 - 0.75, (crust,), "parade_crumb", 5.0)
            f.box(lo, hi, y1 - 1.1, y1, v0 - 0.5, v0, sugar)
            n = int((hi - lo) / 2.2)
            for j in range(n):
                u = lo + (hi - lo) * (j + 0.5) / n
                drop = 0.5 + 2.1 * (((j * 7 + k * 3) % 5) / 4.0)
                f.box(u - 0.7, u + 0.7, y1 - 1.1 - drop, y1 - 1.1, v0 - 0.5, v0, (sugar, sugar, icing)[j % 3])
            f.box(min(sg * half, sg * (half + 0.5)), max(sg * half, sg * (half + 0.5)), y1 - 1.1, y1, v0 - 0.5, 13.0, sugar)
            n = int((13.0 - v0) / 2.2)
            for j in range(n):
                v = v0 + (13.0 - v0) * (j + 0.5) / n
                drop = 0.5 + 2.1 * (((j * 5 + k) % 5) / 4.0)
                f.box(min(sg * half, sg * (half + 0.5)), max(sg * half, sg * (half + 0.5)), y1 - 1.1 - drop, y1 - 1.1,
                      v - 0.7, v + 0.7, (sugar, sugar, icing)[j % 3])
            # the cut faces of the slice: a swirl of cinnamon in every layer
            f.panels("u+" if sg < 0 else "u-", sg * 8.0, v0, 6.0, y0 + 0.05, y1 - 0.75, ("#f6d8a0",), "parade_swirl", 4.2)
        f.panels("v-", 6.0, -8.0, 8.0, y0 + 0.05, y1 - 0.75, ("#f6d8a0",), "parade_swirl", 4.0)
        f.box(-half - 0.5, half + 0.5, y1 - 1.1, y1, 13.0, 13.5, sugar)
        for j in range(18):       # the back of it
            u = -half + 2.0 * half * (j + 0.5) / 18.0
            drop = 0.5 + ((j * 3 + k) % 5) * 0.5
            f.box(u - 0.7, u + 0.7, y1 - 1.1 - drop, y1 - 1.1, 13.0, 13.5, (sugar, sugar, icing)[j % 3])
    # ---- the ways up: the end steps, then along the front, then up the side
    for sg in (-1.0, 1.0):
        s = lambda u: sg * u                                                  # noqa: E731
        f.flight("u", s(34.9), s(28.5), 3.0, 11.0, 0.0, 5.6, icing, fill=0.0, studs=True)
        f.flight("u", s(18.4), s(12.0), -11.0, -5.5, 5.6, 10.0, icing, fill=5.6, studs=True)
        f.box(min(s(12.0), s(8.0)), max(s(12.0), s(8.0)), 5.6, 10.0, -11.0, -5.5, crumb)
        f.box(min(s(12.0), s(8.0)), max(s(12.0), s(8.0)), 10.0, 10.06, -11.0, -5.5, "#4ae080", collide=False)
        f.flight("v", 2.4, 8.8, min(s(22.0), s(16.5)), max(s(22.0), s(16.5)), 10.0, 14.4, icing, fill=10.0, studs=True)
        f.box(min(s(22.0), s(16.5)), max(s(22.0), s(16.5)), 10.0, 14.4, 8.8, 13.0, crumb)
        # rosettes of cream for a parapet, a cherry on each
        for (u, y, v) in ((26.6, 5.6, -9.6), (26.6, 5.6, -3.0), (22.6, 5.6, -10.2), (20.6, 10.0, -3.6), (9.4, 14.4, 2.4),
                          (14.6, 14.4, 2.4), (9.2, 10.0, -9.8)):
            f.box(s(u) - 1.1, s(u) + 1.1, y, y + 1.7, v - 1.1, v + 1.1, icing)
            f.shape("teardrop", s(u), y + 2.5, v, 2.4, 1.9, 2.4, icing)
            f.ball(s(u), y + 3.7, v, 1.2, 1.2, 1.2, RED)
        # candles
        for (u, y, v, c) in ((26.4, 5.6, 11.4, PINK), (14.4, 14.4, 11.4, CYAN), (9.6, 14.4, 11.4, PINK), (20.4, 14.4, 11.4, GOLD)):
            h = 6.0 if y < 10 else 7.0
            f.cyl(s(u), y + h / 2.0, v, 1.5, h, WHITE)
            for j in range(3):
                f.cyl(s(u), y + 1.0 + j * 2.0, v, 1.62, 0.7, c, collide=False)
            f.cyl(s(u), y + h + 0.3, v, 0.24, 0.6, BLACK, collide=False)
            KEEP.flames.append(f.p(s(u), y + h + 0.5, v) + [1.1])
    rng = random.Random(77)
    for k in range(64):
        half, v0, y = ((28.0, -11.0, 5.6), (22.0, -5.0, 10.0), (16.0, 1.0, 14.4))[k % 3]
        u, v = rng.uniform(9.0, half - 0.8) * rng.choice((-1.0, 1.0)), rng.uniform(v0 + 0.8, 12.0)
        inner = ((22.0, -5.0), (16.0, 1.0), (0.0, 99.0))[k % 3]
        if abs(u) < inner[0] + 1.0 and v > inner[1] - 1.0:
            continue
        if k % 3 == 0 and v < -4.0 and abs(u) < 19.0 or k % 3 == 1 and v > 1.6 and abs(u) > 15.4:
            continue
        along = rng.random() < 0.5
        f.box(u - (1.0 if along else 0.35), u + (1.0 if along else 0.35), y, y + 0.26, v - (0.35 if along else 1.0),
              v + (0.35 if along else 1.0), rng.choice((PINK, CYAN, WHITE, RED, GREEN)), collide=False)
    # the hollow: where the baby is
    f.med(-6.2, 1.2, -1.0, "u+")
    f.barrel(5.4, 1.2, -7.6)
    f.rig("parade_baby", 0.0, 1.2, 1.4, turn=math.pi / 2.0)
    for sg in (-1.0, 1.0):
        f.wall("v-", -11.0, sg * 18.0, 3.2, 17.0, 1.8, "#7a1c4a",
               sign_decal("THE KING CAKE" if sg < 0 else "WHO HAS THE BABY?", "#7a1c4a", "#ffe08a", 9.4), d=0.2, base=0.5, collide=False)
    f.bulb_rect(-30.0, 30.0, -13.0, 13.0, 0.9, "krewe", 2.8)
    f.bulbs([(-8.4, 14.6, 1.0), (-8.4, 14.6, 6.4), (8.4, 14.6, 6.4), (8.4, 14.6, 1.0)], "pink", 2.0)
    f.under(-30.0, 30.0, -13.0, 13.0, "gold")


def _whale(b: Area) -> None:
    """UNDER THE SEA: a whale to walk down.  In over her tongue, along the
    belly under the ribs, out by the tail or the side; up the stair in there
    to come out beside the blowhole, on her back, with the galleries at her
    tail and her brow and the bridge to the bead oak off her flank."""
    f = Float(b, 89.0, 0.0, 3)
    blue, deep, belly, bone = "#5a94ff", "#3a6ae0", "#eaf2ff", "#fff0d8"
    gum = "#ff6a8e"
    floor = 3.0
    # the sea she lies in
    for u0, u1, v0, v1 in ((-38.0, 26.0, -11.0, 11.0), (26.0, 38.0, -10.0, 10.0)):
        f.box(u0, u1, 0.0, floor - 0.6, v0, v1, "#1f8ad8")
    f.slab(-24.0, 38.0, -8.4, 8.4, floor, 0.6, gum, studs=True)
    f.slab(-38.0, -24.0, -4.0, 4.0, floor, 0.6, gum, studs=True)
    for sg in (-1.0, 1.0):
        s = "v+" if sg > 0 else "v-"
        skip = [(-4.6, 4.6)] if sg < 0 else []
        f.panels(s, sg * 11.0, -38.0, 26.0, 0.05, 2.35, ("#1f8ad8", "#2aa8e8"), "parade_wave", 6.4, skip=skip, d=0.16)
        f.panels(s, sg * 10.0, 26.0, 38.0, 0.05, 2.35, ("#2aa8e8", "#1f8ad8"), "parade_wave", 6.0, d=0.16)
        # ---- her sides
        holes = [(-22.5, -18.5, 7.0, 10.6), (-14.0, -10.0, 7.0, 10.6), (12.5, 16.5, 7.0, 10.6)]
        if sg < 0:
            holes = [(-22.5, -18.5, 7.0, 10.6), (-14.0, -10.0, 7.0, 10.6), (-4.0, 4.0, 1.0, 12.2), (12.5, 16.5, 7.0, 10.6)]
        f.hwall("u", sg * 9.7, 2.6, -24.0, 24.0, floor - 0.6, 15.6, blue, holes)
        sk = [(a - 2.0, e + 2.0) for a, e, lo, _h in holes if lo < 3.0]
        f.panels(s, sg * 11.0, -24.0, 24.0, 2.5, 6.9, (belly,), "parade_pleat", 6.0, skip=sk, d=0.16)
        for a, e, lo, hi in holes:
            if lo < 3.0:
                continue
            for (u0, u1, y0, y1) in ((a - 0.6, e + 0.6, hi, hi + 0.6), (a - 0.6, e + 0.6, lo - 0.6, lo), (a - 0.6, a, lo, hi), (e, e + 0.6, lo, hi)):
                f.box(u0, u1, y0, y1, sg * 11.0, sg * 11.5, bone)
        # her barnacles, and a row of lights along her flank
        for k, (u, y) in enumerate(((-16.5, 13.0), (-7.0, 14.0), (8.0, 13.2), (19.0, 14.2), (21.5, 5.0))):
            f.box(u - 0.9, u + 0.9, y - 0.9, y + 0.9, sg * 11.0, sg * 11.7, (bone, "#ffd8ec")[k % 2])
        f.bulbs([(-24.0, 12.2, sg * 11.2), (24.0, 12.2, sg * 11.2)], "sea", 2.4, 0.6)
    # the door in her side, and its steps
    f.flight("v", -14.2, -11.0, -4.0, 4.0, 0.0, floor, "#ffd86a", fill=0.0, studs=True)
    f.box(-4.0, 4.0, 2.0, floor, -11.0, -8.4, gum)
    f.box(-5.0, 5.0, 12.2, 13.0, -11.9, -11.0, GOLD)
    f.wall("v-", -11.0, 0.0, 14.2, 10.0, 1.9, deep, sign_decal("UNDER THE SEA", deep, "#8affe0", 5.2), d=0.3, collide=True)
    # ---- her back
    hatch = (-3.0, 10.0, 3.2, 8.4)
    for r in carve(f.r(-24.0, 24.0, -9.4, 9.4), [f.r(*hatch)]):
        slab(b, r, 17.5, 1.9, blue, studs=True)
    for sg in (-1.0, 1.0):
        gaps = [(-11.5, -4.5)] if sg < 0 else [(30.0, 38.0)]
        f.rail("u", sg * 9.1, -24.0, 38.0, 17.5, "white", gaps=gaps, h=3.0)
    f.rail("v", -23.8, -9.0, -4.0, 17.5, "white", pitch=5.0)
    f.rail("v", -23.8, 4.0, 9.0, 17.5, "white", pitch=5.0)
    f.rail("v", 37.8, -9.0, 9.0, 17.5, "white")
    f.rail("u", hatch[2] - 0.3, hatch[0], 8.4, 17.5, "white", pitch=5.0)
    f.rail("v", hatch[0] - 0.3, hatch[2], hatch[3], 17.5, "white", pitch=5.4)
    # the blowhole
    f.box(15.0, 19.0, 17.5, 18.5, -4.0, 0.0, deep)
    f.box(15.8, 18.2, 18.5, 18.6, -3.2, -0.8, BLACK, collide=False)
    # ---- tail and brow: the two lower decks, with a flight up from each
    for sg in (-1.0, 1.0):
        f.box(-38.0, -24.0, floor - 0.6, 14.0, min(sg * 4.0, sg * 8.0), max(sg * 4.0, sg * 8.0), blue)
        f.panels("v+" if sg > 0 else "v-", sg * 8.0, -38.0, -24.0, 2.5, 6.9, (belly,), "parade_pleat", 6.0, d=0.16)
        f.rail("u", sg * 7.7, -38.0, -24.0, 14.0, "white", gaps=[(-38.0, -30.0)] if sg > 0 else [], h=3.0)
    f.box(-38.0, -24.0, 12.0, 14.0, -4.0, 4.0, blue)
    f.box(-38.0, -24.0, 14.0, 14.02, -8.0, 8.0, blue, studs=True, collide=False)
    f.flight("u", -30.0, -24.0, -4.0, 4.0, 14.0, 17.5, deep, fill=14.0, studs=True)
    f.flight("u", -42.0, -38.0, -4.0, 4.0, 0.0, floor, "#ffd86a", fill=0.0, studs=True)
    f.rail("v", -37.7, -7.4, 7.4, 14.0, "white", h=3.0)
    f.box(24.0, 38.0, 15.6, 17.5, -9.4, 9.4, blue, studs=True)
    f.box(24.0, 39.4, 12.6, 15.6, -11.0, 11.0, blue)
    f.box(38.0, 40.6, 15.6, 16.8, -7.0, 7.0, blue)
    f.box(39.4, 41.4, 12.9, 15.2, -8.4, 8.4, blue)
    f.box(41.4, 42.4, 13.3, 14.6, -5.6, 5.6, deep)
    # the hinge of the jaw, the lip, her comb of baleen
    for sg in (-1.0, 1.0):
        f.box(24.0, 27.0, floor - 0.6, 12.6, min(sg * 8.4, sg * 11.0), max(sg * 8.4, sg * 11.0), blue)
        f.box(27.0, 38.0, floor - 0.6, 4.8, min(sg * 8.4, sg * 10.0), max(sg * 8.4, sg * 10.0), belly)
        for k in range(4):
            f.box(28.0 + k * 2.6, 29.4 + k * 2.6, 11.2, 12.6, min(sg * 9.2, sg * 10.6), max(sg * 9.2, sg * 10.6), bone)
        # what somebody has propped her mouth open with
        f.box(34.4, 35.6, 4.8, 12.6, min(sg * 8.6, sg * 9.8), max(sg * 8.6, sg * 9.8), (RED, WHITE)[0])
        for k in range(3):
            f.box(34.3, 35.7, 5.8 + k * 2.4, 6.9 + k * 2.4, min(sg * 8.5, sg * 9.9), max(sg * 8.5, sg * 9.9), WHITE)
    for k in range(7):
        f.box(38.4, 39.8, 11.2, 12.6, -8.6 + k * 2.6, -7.0 + k * 2.6, bone)
    f.flight("u", 42.0, 38.0, -7.0, 7.0, 0.0, floor, gum, fill=0.0, studs=True)
    for sg in (-1.0, 1.0):
        f.box(38.0, 40.0, 0.0, 4.0, min(sg * 7.0, sg * 10.0), max(sg * 7.0, sg * 10.0), belly)
    # ---- the belly: ribs, the stair, the bar in the boat she swallowed
    f.flight("u", -8.0, 10.0, 3.2, 8.2, floor, 17.5, "#ff9ab4", fill=floor, studs=True)
    for k, u in enumerate((-21.0, -15.5, -10.0, 0.0, 6.0, 11.4, 18.0, 23.0)):
        f.box(u - 0.6, u + 0.6, 14.4, 15.6, -8.4, 8.4 if not -3.6 < u < 10.6 else 3.0, bone)
        for sg in (-1.0, 1.0):
            if sg > 0 and -9.0 < u < 12.6 or sg < 0 and abs(u) < 5.0:
                continue
            f.box(u - 0.6, u + 0.6, floor, 14.4, min(sg * 7.6, sg * 8.4), max(sg * 7.6, sg * 8.4), bone)
    f.box(-19.0, -10.4, floor, floor + 2.6, 2.6, 6.4, PLANK_DARK)
    f.box(-20.6, -9.0, floor + 2.6, floor + 3.6, 2.0, 7.0, WOOD)
    f.box(-20.0, -9.6, floor + 3.6, floor + 3.7, 2.6, 6.4, WOOD_LIGHT, collide=False)
    f.wall("v-", 2.0, -14.8, floor + 3.1, 8.0, 0.8, WOOD, sign_decal("JONAH'S  NO TAB", WOOD, WHITE, 10.0), d=0.1)
    for u in (-18.0, -14.6, -11.2):
        f.cyl(u, floor + 1.0, 0.2, 1.6, 2.0, RED)
    f.box(15.0, 20.0, floor, floor + 2.6, 3.6, 7.4, PLANK_DARK, studs=True)
    f.box(16.2, 19.0, floor + 2.6, floor + 4.6, 4.4, 6.8, PLANK, studs=True)
    f.barrel(32.0, floor, -6.6)
    f.under(-38.0, 38.0, -11.0, 11.0, "cyan")
    f.bulb_rect(-24.0, 38.0, -9.4, 9.4, 16.6, "sea", 2.6, 0.6)
    f.bulbs([(24.0, 13.4, -11.2), (39.6, 13.4, -11.2)], "sea", 2.4, 0.6)
    f.bulbs([(24.0, 13.4, 11.2), (39.6, 13.4, 11.2)], "sea", 2.4, 0.6)
    f.rig("parade_whale", 0.0, 0.0, 0.0, half=11.0)
    f.rig("parade_jellies", 0.0, 14.4, 0.0, spots=[[-18.0, -3.0], [-9.0, -5.0], [13.0, -1.0], [20.0, 2.0], [2.0, -4.4]])


def _gaston(b: Area) -> None:
    """MONSIEUR GASTON: sixty feet of alligator in evening dress.  His tail is
    the stair up his back; there is a supper club in his stomach, with doors
    in the waistcoat; and you can walk on down his throat and out between his
    teeth, which is more than his guests did."""
    f = Float(b, -38.0, -69.0, 2)
    skin, skin2, coat, satin = "#4ed866", "#2fae4a", "#4a3f9a", "#7a68d8"
    floor, top = 1.2, 14.2
    # ---- the tail
    f.flight("u", -36.0, -14.0, -4.0, 4.0, 0.0, top, skin, fill=0.0, studs=True)
    for sg in (-1.0, 1.0):
        for k in range(11):
            y = top / 11.0 * (k + 1)
            u = -36.0 + 2.0 * k
            if k % 2 == 0:
                f.box(u, u + 2.0, 0.0, y + 1.5, min(sg * 4.0, sg * 5.0), max(sg * 4.0, sg * 5.0), skin2)
            else:
                f.box(u, u + 2.0, 0.0, y, min(sg * 4.0, sg * 4.8), max(sg * 4.0, sg * 4.8), skin)
    f.box(-40.0, -36.0, 0.0, 1.0, -2.6, 2.6, skin2)
    f.box(-43.0, -40.0, 0.0, 0.8, -1.6, 1.0, skin2)
    # ---- the body: the coat, its satin, the doors in the waistcoat
    for sg in (-1.0, 1.0):
        s = "v+" if sg > 0 else "v-"
        holes = [(-10.4, -7.4, 5.6, 9.2), (0.0, 8.0, -1.0, 10.6), (13.6, 16.6, 5.6, 9.2)]
        f.hwall("u", sg * 9.0, 2.0, -14.0, 22.0, 0.0, 12.6, coat, holes)
        f.panels(s, sg * 10.0, -2.6, -0.2, 0.1, 12.4, (satin,), "parade_curtain", 2.4)
        f.panels(s, sg * 10.0, 8.2, 10.6, 0.1, 12.4, (satin,), "parade_curtain", 2.4)
        f.box(-0.6, 8.6, 10.6, 11.6, min(sg * 10.0, sg * 10.6), max(sg * 10.0, sg * 10.6), GOLD)
        for (u, y) in ((-4.6, 3.0), (-4.6, 6.4), (-4.6, 9.8), (12.4, 3.0), (12.4, 6.4), (12.4, 9.8)):
            x, z = f.xz(u, sg * 10.15)
            b.add("doubloon", [x, y, z], [1.9, 1.9, 0.5], GOLD, r=[0.0, TURN[f.side(s)], 0.0], collide=False, material="metal")
        f.flight("v", sg * 11.6, sg * 10.0, 0.0, 8.0, 0.0, floor, "#ffd86a", fill=0.0)
        f.box(0.0, 8.0, 0.0, floor, min(sg * 10.0, sg * 8.0), max(sg * 10.0, sg * 8.0), "#5a4a9a")
        for a, e, y0, y1 in ((-10.4, -7.4, 5.6, 9.2), (13.6, 16.6, 5.6, 9.2)):
            for (u0, u1, ya, yb) in ((a - 0.5, e + 0.5, y1, y1 + 0.5), (a - 0.5, e + 0.5, y0 - 0.5, y0), (a - 0.5, a, y0, y1), (e, e + 0.5, y0, y1)):
                f.box(u0, u1, ya, yb, min(sg * 10.0, sg * 10.4), max(sg * 10.0, sg * 10.4), GOLD)
        # the arms: sleeve, cuff, and a hand flat on the street
        f.box(12.0, 19.0, 0.0, 6.4, min(sg * 10.0, sg * 13.6), max(sg * 10.0, sg * 13.6), coat)
        f.box(19.0, 20.6, 0.0, 5.0, min(sg * 10.2, sg * 13.4), max(sg * 10.2, sg * 13.4), WHITE)
        f.box(20.6, 24.6, 0.0, 2.6, min(sg * 9.6, sg * 14.0), max(sg * 9.6, sg * 14.0), skin)
        for k in range(3):
            f.box(24.6, 26.0, 0.0, 1.0, sg * 10.3 + sg * k * 1.4 - 0.45, sg * 10.3 + sg * k * 1.4 + 0.45, WHITE)
        # the tails of the coat, over his own
        f.box(-19.0, -14.0, 5.2, 12.0, min(sg * 5.2, sg * 9.0), max(sg * 5.2, sg * 9.0), coat)
        f.box(-22.0, -19.0, 5.2, 9.4, min(sg * 5.2, sg * 8.2), max(sg * 5.2, sg * 8.2), coat)
        f.box(-22.0, -14.0, 0.0, 5.2, min(sg * 5.2, sg * 8.0), max(sg * 5.2, sg * 8.0), skin2)
        # his back ridges: a parapet with gaps in it
        for k in range(6):
            u = -13.6 + k * 5.6
            if sg > 0 and u + 3.6 > 13.8:
                continue
            f.box(u, u + 3.6, top, top + 1.5, min(sg * 8.4, sg * 9.8), max(sg * 8.4, sg * 9.8), skin2)
            f.box(u + 0.8, u + 2.8, top + 1.5, top + 2.7, min(sg * 8.7, sg * 9.5), max(sg * 8.7, sg * 9.5), skin)
    f.hwall("v", -13.0, 2.0, -8.0, 8.0, 0.0, 12.6, coat)
    f.hwall("v", 21.0, 2.0, -8.0, 8.0, 0.0, 12.6, coat, [(-4.0, 4.0, -1.0, 10.8)])
    f.box(-14.0, 22.0, 12.6, top, -10.0, 10.0, coat, studs=True)
    f.box(-6.0, 22.0, top, top + 0.06, -2.6, 2.6, satin, collide=False)
    # ---- the supper club
    f.box(-12.0, 20.0, 0.0, floor, -8.0, 8.0, "#5a4a9a")
    for i in range(4):
        for j in range(2):
            x, z = f.xz(-8.0 + i * 8.0, -4.0 + j * 8.0)
            flat(b, x, floor, z, 7.9, 7.9, "parade_marble")
    for (u, v) in ((-7.0, 3.6), (-7.0, -4.0), (14.4, 4.4)):
        f.cyl(u, floor + 1.4, v, 1.0, 2.8, GOLD, material="metal")
        f.cyl(u, floor + 3.0, v, 5.0, 0.4, WHITE)
        f.box(u - 0.4, u + 0.4, floor + 3.2, floor + 4.2, v - 0.4, v + 0.4, "#ff9a4a", material="neon")
        for a in (-1.0, 1.0):
            f.box(u + a * 3.5 - 0.9, u + a * 3.5 + 0.9, floor, floor + 2.0, v - 0.9, v + 0.9, HOT, studs=True)
    f.box(12.0, 18.6, floor, floor + 3.6, -7.6, -5.4, "#5a1a2a")
    f.box(11.8, 18.8, floor + 3.6, floor + 4.0, -7.8, -5.0, GOLD)
    f.wall("u+", -12.0, 0.0, 9.4, 12.0, 4.2, "#1c1830", sign_decal("TONIGHT'S SPECIAL: YOU", "#1c1830", "#ff5a8a", 3.0), d=0.16, material="neon")
    for u in (-6.0, 4.0, 14.0):
        f.box(u - 2.4, u + 2.4, 12.1, 12.6, -0.5, 0.5, "#ffd0a0", material="neon", collide=False)
    f.box(20.0, 22.0, floor, floor + 1.2, -4.0, 4.0, "#e83a5a")
    # ---- collar, throat and jaws
    jaw = 3.6
    f.box(22.0, 24.4, 0.0, top + 0.6, -10.4, -4.0, WHITE)
    f.box(22.0, 24.4, 0.0, top + 0.6, 4.0, 10.4, WHITE)
    f.box(22.0, 24.4, 11.8, top + 0.6, -4.0, 4.0, WHITE)
    f.box(22.0, 24.4, 0.0, jaw, -4.0, 4.0, "#e83a5a")
    for sg in (-1.0, 1.0):
        x, z = f.xz(23.2, sg * 10.8)
        b.add("bowtie", [x, 8.0, z], [9.0, 6.6, 1.4], RED, r=[0.0, TURN[f.side("v+" if sg > 0 else "v-")], 0.0], collide=False)
    f.box(24.4, 29.0, 0.4, top, -8.0, -4.0, skin)
    f.box(24.4, 29.0, 0.4, top, 4.0, 8.0, skin)
    f.box(24.4, 29.0, 11.8, top, -4.0, 4.0, skin, studs=True)
    f.box(24.4, 47.0, 0.6, jaw - 0.6, -7.0, 7.0, skin2)
    f.slab(24.4, 47.0, -5.6, 5.6, jaw, 0.6, "#ff5a78", studs=True)
    f.box(29.0, 46.0, 11.8, top, -6.6, 6.6, skin, studs=True)
    f.box(46.0, 48.6, 11.2, top + 1.0, -5.6, 5.6, skin2)
    for sg in (-1.0, 1.0):
        f.box(47.0, 48.4, top + 1.0, top + 2.2, sg * 3.0 - 1.1, sg * 3.0 + 1.1, skin)
        f.box(24.4, 47.0, jaw - 0.6, jaw + 0.6, min(sg * 5.6, sg * 7.0), max(sg * 5.6, sg * 7.0), skin2)
        for k in range(6):
            u = 30.4 + k * 2.8
            f.box(u, u + 1.4, jaw + 0.6, jaw + 2.4, min(sg * 5.7, sg * 6.8), max(sg * 5.7, sg * 6.8), WHITE)
            f.box(u + 1.4, u + 2.8, 10.4, 11.8, min(sg * 5.4, sg * 6.5), max(sg * 5.4, sg * 6.5), WHITE)
        # what his eyes sit in
        f.box(24.6, 28.8, top, top + 3.4, sg * 5.6 - 2.0, sg * 5.6 + 2.0, skin2)
    f.flight("u", 51.4, 47.0, -4.4, 4.4, 0.0, jaw, "#ff5a78", fill=0.0, studs=True)
    for sg in (-1.0, 1.0):
        f.box(47.0, 48.6, 0.0, jaw + 2.0, min(sg * 4.4, sg * 7.0), max(sg * 4.4, sg * 7.0), skin2)
        f.box(47.2, 48.4, jaw + 2.0, jaw + 3.8, sg * 5.7 - 0.6, sg * 5.7 + 0.6, WHITE)
    f.ammo(-9.0, top, 0.0, "u+")
    f.barrel(6.0, top, -6.4)
    f.bulbs([(-14.0, 13.4, -10.2), (22.0, 13.4, -10.2)], "swamp", 2.4, 0.6)
    f.bulbs([(-14.0, 13.4, 10.2), (22.0, 13.4, 10.2)], "swamp", 2.4, 0.6)
    f.bulbs([(29.0, 13.0, -6.8), (46.0, 13.0, -6.8)], "swamp", 2.2, 0.55)
    f.bulbs([(29.0, 13.0, 6.8), (46.0, 13.0, 6.8)], "swamp", 2.2, 0.55)
    f.under(-36.0, 48.0, -10.0, 10.0, "green")
    f.rig("parade_gaston", 0.0, 0.0, 0.0, top=top)


def _queen(b: Area) -> None:
    """THE QUEEN OF EVERYTHING: a peacock with the whole of her tail up, a
    throne in front of it and a stair down either side of her neck; her
    dressing room is under the throne."""
    f = Float(b, 44.0, -69.0, 2)
    teal, blue, deck = "#18c8ba", "#3a7aff", "#c89af0"
    dais = 13.5
    f.box(-28.0, 30.0, 0.0, 4.4, -11.0, 11.0, "#2a6ab0")
    f.slab(-28.0, 30.0, -11.0, 11.0, 5.0, 0.6, deck, studs=True)
    f.rim(-28.0, 30.0, -11.0, 11.0, 5.0, GOLD, sides=("v-", "v+"))
    for s, at in (("v-", -11.0), ("v+", 11.0)):
        f.panels(s, at, -28.0, 30.0, 0.2, 4.2, (teal, blue, GREEN), "parade_fringe", 4.2)
        f.rail("u", -10.7 if s == "v-" else 10.7, 12.4, 30.0, 5.0, "gold", h=2.8)
        f.rail("u", -10.7 if s == "v-" else 10.7, -28.0, -24.4, 5.0, "gold", h=2.8, pitch=4.0)
    f.panels("u+", 30.0, -11.0, -5.0, 0.2, 4.2, (teal, blue), "parade_fringe", 3.0)
    f.panels("u+", 30.0, 5.0, 11.0, 0.2, 4.2, (teal, blue), "parade_fringe", 3.0)
    f.flight("u", 36.4, 30.0, -5.0, 5.0, 0.0, 5.0, "#e0a828", fill=0.0, studs=True)
    f.flight("u", -34.4, -28.0, -4.0, 4.0, 0.0, 5.0, "#e0a828", fill=0.0, studs=True)
    for sg in (-1.0, 1.0):
        f.rail("v", 29.7, min(sg * 5.0, sg * 10.4), max(sg * 5.0, sg * 10.4), 5.0, "gold", h=2.8, pitch=5.4)
        f.rail("v", -27.7, min(sg * 4.0, sg * 10.4), max(sg * 4.0, sg * 10.4), 5.0, "gold", h=2.8, pitch=6.0)
    # ---- the dressing room, and the throne's deck over it
    for sg in (-1.0, 1.0):
        s = "v+" if sg > 0 else "v-"
        holes = [(-21.0, -17.0, 7.6, 11.4), (-11.0, -7.0, 7.6, 11.4)]
        f.hwall("u", sg * 10.4, 1.2, -24.0, -4.0, 5.0, dais - 0.8, teal, holes)
        f.panels(s, sg * 11.0, -24.0, -4.0, 5.1, 7.4, (teal, blue), "parade_scallop", 5.0)
        for a, e, y0, y1 in holes:
            f.box(a - 0.5, e + 0.5, y1, y1 + 0.5, min(sg * 11.0, sg * 11.4), max(sg * 11.0, sg * 11.4), GOLD)
            f.box(a - 0.5, e + 0.5, y0 - 0.5, y0, min(sg * 11.0, sg * 11.4), max(sg * 11.0, sg * 11.4), GOLD)
    f.hwall("v", -23.4, 1.2, -9.8, 9.8, 5.0, dais - 0.8, teal, [(-4.0, 4.0, 4.0, 12.7)])
    f.hwall("v", -4.6, 1.2, -9.8, 9.8, 5.0, dais - 0.8, teal, [(-3.6, 3.6, 4.0, 12.7)])
    f.slab(-24.0, -4.0, -11.0, 11.0, dais, 0.8, HOT, studs=True)
    f.rim(-24.0, -4.0, -11.0, 11.0, dais - 0.1, GOLD, 0.6, sides=("u-", "v-", "v+"))
    f.rail("u", -10.7, -24.0, -4.0, dais, "gold", h=3.0)
    f.rail("u", 10.7, -24.0, -4.0, dais, "gold", gaps=[(-16.0, -8.0)], h=3.0)
    f.rail("v", -23.7, -10.4, 10.4, dais, "gold", h=3.0)
    f.rail("v", -4.3, -3.6, 3.6, dais, "gold", h=3.0, pitch=7.2)
    for sg in (-1.0, 1.0):
        lo, hi = min(sg * 3.6, sg * 9.8), max(sg * 3.6, sg * 9.8)
        f.flight("u", 12.0, -4.0, lo, hi, 5.0, dais, "#ffd86a", fill=5.0, studs=True)
        f.panels("v+" if sg > 0 else "v-", sg * 9.8, -4.0, 4.0, 5.1, 9.2, (HOT, PURPLE), "parade_diamond", 4.0)
    # dressing tables, mirrors ringed with bulbs, a rail of trains
    f.box(-22.0, -8.0, 5.0, 8.0, 7.4, 9.6, WHITE)
    f.box(-22.2, -7.8, 8.0, 8.4, 7.2, 9.8, GOLD)
    for u in (-14.0,):
        f.wall("v-", 9.8, u, 10.4, 4.6, 3.4, "#c8f4ff", "parade_glass", d=0.14)
        f.bulbs([(u - 2.5, 8.6, 9.5), (u - 2.5, 12.3, 9.5), (u + 2.5, 12.3, 9.5), (u + 2.5, 8.6, 9.5)], "warm", 1.3, 0.4)
    for k in range(6):
        f.box(-21.0 + k * 2.2, -19.4 + k * 2.2, 5.8, 10.6, -9.6, -8.6, (PINK, GOLD, teal, PURPLE, WHITE, RED)[k])
    f.box(-21.6, -7.9, 10.6, 10.9, -9.3, -9.0, "#c8d0dc", material="metal")
    f.box(-21.6, -21.2, 5.0, 10.6, -9.35, -8.95, "#c8d0dc", material="metal")
    f.box(-8.3, -7.9, 5.0, 10.6, -9.35, -8.95, "#c8d0dc", material="metal")
    f.box(-18.0, -10.0, 12.2, 12.7, -0.5, 0.5, "#ffe8f4", material="neon", collide=False)
    # ---- the throne
    f.box(-22.4, -18.0, dais, dais + 1.0, -4.4, 4.4, GOLD, studs=True)
    f.box(-22.0, -18.8, dais + 1.0, dais + 3.0, -2.4, 2.4, PURPLE, studs=True)
    f.box(-22.4, -21.4, dais + 1.0, dais + 9.0, -2.4, 2.4, PURPLE)
    for sg in (-1.0, 1.0):
        f.box(-22.0, -18.8, dais + 1.0, dais + 4.2, min(sg * 2.4, sg * 3.2), max(sg * 2.4, sg * 3.2), GOLD)
    f.shape("star", -21.9, dais + 10.6, 0.0, 0.9, 3.8, 3.8, GOLD, material="metal", r=[0.0, 0.0, 0.0])
    # ---- the peacock herself: breast and shoulders, the neck is the rig's
    f.box(-3.2, 13.0, 5.0, 9.4, -3.4, 3.4, blue)
    f.box(2.0, 15.0, 9.4, 12.4, -3.0, 3.0, blue)
    f.box(13.0, 17.0, 5.0, 11.0, -3.1, 3.1, blue)
    f.panels("v-", -3.4, 4.6, 13.0, 5.1, 9.3, (blue, teal), "parade_scallop", 4.2)
    f.panels("v+", 3.4, 4.6, 13.0, 5.1, 9.3, (blue, teal), "parade_scallop", 4.2)
    f.panels("u+", 17.0, -3.0, 3.0, 5.1, 10.9, (teal,), "parade_scallop", 6.0)
    f.panels("v-", -3.0, 2.0, 13.0, 9.5, 12.3, (teal, blue), "parade_scallop", 4.4)
    f.panels("v+", 3.0, 2.0, 13.0, 9.5, 12.3, (teal, blue), "parade_scallop", 4.4)
    f.barrel(24.0, 5.0, 7.0)
    f.bulb_rect(-28.0, 30.0, -11.0, 11.0, 4.6, "jazz", 2.6)
    f.bulb_rect(-24.0, -4.0, -11.0, 11.0, 13.1, "krewe", 2.2)
    f.under(-28.0, 30.0, -11.0, 11.0, "cyan")
    f.rig("parade_peacock", 10.0, 11.6, 0.0)
    f.rig("parade_tail", -24.6, dais + 0.6, 0.0, turn=0.5)


# ============================================================ in the square
BAND = (-34.0, -4.0)
LURE_P = (-20.6, PIT_Y, 9.6)


def _band(b: Area) -> None:
    """THE BONA FIDE BRASS BAND: eight mechanical bandsmen, bone all through,
    on a circus wagon with a sunburst behind them.  Feed the box a coin and
    they come up on their jacks and play, and nothing dead can keep its feet
    still."""
    f = Float(b, BAND[0], BAND[1], 0, PIT_Y)
    red, deck = "#c4182e", "#b8885a"
    f.box(-11.0, 11.0, 0.0, 3.0, -18.0, 18.0, red)
    f.slab(-11.0, 11.0, -18.0, 18.0, 3.6, 0.6, deck, studs=True)
    f.rim(-11.0, 11.0, -18.0, 18.0, 3.5, GOLD, 0.6)
    for s, at, lo, hi in (("u+", 11.0, -18.0, -5.0), ("u+", 11.0, 5.0, 18.0), ("v+", 18.0, -11.0, 11.0)):
        f.panels(s, at, lo, hi, 0.1, 2.85, (red, PURPLE), "parade_scroll", 4.4)
    f.flight("u", 16.0, 11.0, -5.0, 5.0, 0.0, 3.6, "#ffd86a", fill=0.0, studs=True)
    f.flight("v", -23.0, -18.0, -5.0, 5.0, 0.0, 3.6, "#ffd86a", fill=0.0, studs=True)
    # the wheels: too big for it, spokes in gold
    for v in (-12.0, 12.0):
        x, z = f.xz(11.35, v)
        b.add("ring", [x, PIT_Y + 2.6, z], [7.0, 0.8, 7.0], GOLD, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        for k in range(4):
            b.box([x, PIT_Y + 2.6, z], [0.3, 6.4, 0.5], GOLD, r=[k * math.pi / 4.0, 0.0, 0.0], collide=False)
        b.add("doubloon", [x + 0.3, PIT_Y + 2.6, z], [1.8, 1.8, 0.5], RED, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    # the sunburst: a wall behind it, and rays of every colour off a gold sun
    f.box(-11.0, -9.6, 3.6, 13.0, -15.0, 15.0, PURPLE_DARK)
    f.box(-10.8, -9.8, 13.0, 18.0, -10.0, 10.0, PURPLE_DARK)
    for k in range(17):
        a = (k - 8) / 8.0 * 1.42
        L = 15.4 if k % 2 == 0 else 12.6
        c = (GOLD, PURPLE, GREEN, HOT)[k % 4]
        x, z = f.xz(-9.35 + (k % 2) * 0.16, math.sin(a) * L * 0.5)
        b.box([x, PIT_Y + 5.0 + math.cos(a) * L * 0.5, z], [0.3, L, 2.5], c, r=[a, 0.0, 0.0], collide=False)
        if k % 2 == 0:
            KEEP.lamps.append(f.p(-9.0, 5.0 + math.cos(a) * L, math.sin(a) * L))
    x, z = f.xz(-9.1, 0.0)
    b.add("disc", [x, PIT_Y + 5.0, z], [9.0, 9.0, 0.9], GOLD, r=[0.0, math.pi / 2.0, 0.0], collide=False)
    f.wall("u+", -9.0, 0.0, 6.0, 5.6, 4.6, "#ffd86a", "parade_skull", d=0.3, material="neon")
    name_board(b, f.xz(-9.4, 0.0)[0], PIT_Y + 20.6, f.xz(0.0, 0.0)[1], "BONA FIDE", 3.6, "#fff0c0", facing="x+", depth=0.6)
    f.box(-10.6, -9.4, 17.9, 18.8, -14.6, 14.6, GOLD)
    for v in (-13.6, 13.6):
        f.box(-10.5, -9.9, 13.0, 17.9, v - 0.4, v + 0.4, GOLD)
    # what the bandsmen stand on: jacks under round plates
    for (u, v) in BANDSMEN:
        f.cyl(u, 3.9, v, 4.0, 0.6, "#c8d0dc", material="metal")
        f.box(u - 1.2, u + 1.2, 4.2, 9.4, v - 1.0, v + 1.0, "#ffffff", alpha=0.0)
    f.bulb_rect(-11.0, 11.0, -18.0, 18.0, 3.2, "fire", 2.4, 0.6)
    f.under(-11.0, 11.0, -18.0, 18.0, "amber", 8.0)
    f.rig("parade_band", 0.0, 3.6, 0.0, men=[list(m) for m in BANDSMEN])
    # the coin box, brass, with a crank on it
    x, y, z = LURE_P
    b.box([x - 0.4, y + 0.5, z + 1.4], [5.0, 1.0, 3.4], PURPLE, studs=True)
    b.box([x - 0.4, y + 3.2, z + 1.6], [3.4, 4.4, 2.2], GOLD, material="metal")
    b.add("hemi", [x - 0.4, y + 6.0, z + 1.6], [3.4, 1.4, 2.2], GOLD, collide=False, material="metal")
    on_wall(b, "z-", z + 0.5, x - 0.4, y + 3.8, 2.6, 1.9, "#5a1a2a", sign_decal("5c A TUNE", "#5a1a2a", "#ffe08a", 1.4), d=0.12)
    b.box([x - 0.4, y + 2.0, z + 0.44], [1.4, 0.2, 0.1], BLACK, collide=False)
    b.rig("parade_crank", x + 1.4, y + 4.0, z + 1.6, 0.0)
    b.set_lure(x, y + 0.6, z - 1.4, "the Bona Fide Brass Band", "strike up the band", "ll_parade_band", (6.0, PIT_Y, 0.0))
    barrel_spot(b, 1.0, PIT_Y, 24.0)
    barrel_spot(b, 1.0, PIT_Y, -24.4)
    barrel_spot(b, -52.0, WALK, 43.0)


# where the eight of them stand: (forward, across)
BANDSMEN = ((-5.6, -12.0), (-5.6, -6.0), (-5.6, 0.0), (-5.6, 6.0), (-5.6, 12.0), (2.4, -9.6), (2.4, 9.6), (7.4, 14.4))


def _oak_tree(b: Area) -> None:
    """The bead oak: three hundred years old and thrown at every one of them.
    A stair winds up round the trunk from the dance floor to a platform in
    the first fork, and a bridge goes over the street from there to the
    whale's back."""
    cx, cz, g = 39.0, 9.0, PIT_Y
    bark, bark2 = "#7a5848", "#64463a"
    # the trunk: a bundle of stems, and roots over the flags
    b.box([cx, g + 13.0, cz], [6.0, 26.0, 6.0], bark)
    for (dx, dz, w, h) in ((2.6, 2.4, 2.6, 24.0), (-2.6, 2.2, 2.4, 21.0), (2.4, -2.5, 2.4, 22.0), (-2.5, -2.6, 2.6, 25.0)):
        b.box([cx + dx, g + h / 2.0, cz + dz], [w, h, w], bark2)
    deck = GAL
    lo, hi, n = 3.9, 9.6, 4
    flights = (("x", cx - lo, cx + lo, cz - hi, cz - lo, 0.0, 1.0), ("z", cz - lo, cz + lo, cx + lo, cx + hi, 1.0, 2.0),
               ("x", cx + lo, cx - lo, cz + lo, cz + hi, 2.0, 3.0), ("z", cz + lo, cz - lo, cx - hi, cx - lo, 3.0, 4.0))
    rise = (deck - g) / n
    for k, (ax, near, far, a, c, y0, y1) in enumerate(flights):
        stairs(b, ax, near, far, a, c, g + y0 * rise, g + y1 * rise, PLANK, fill=g if k < 2 else g + y0 * rise - 0.8, studs=True)
    # the landings at the corners
    for (x, z, k) in ((cx + lo, cz - hi, 1), (cx + lo, cz + lo, 2), (cx - hi, cz + lo, 3)):
        top = g + k * rise
        slab(b, rect(x, x + hi - lo, z, z + hi - lo), top, 0.8 if k > 1 else top - g, PLANK, studs=True)
    for (x, z, y) in ((cx + hi - 0.5, cz + hi - 0.5, g + 2 * rise), (cx - hi + 0.5, cz + hi - 0.5, g + 3 * rise),
                      (cx + hi - 0.5, cz + lo + 0.5, g + 2 * rise), (cx - lo - 0.5, cz + hi - 0.5, g + 3 * rise)):
        b.box([x, (g + y - 0.8) / 2.0, z], [1.0, y - 0.8 - g, 1.0], bark2)
    # rails up the outside of it
    y1, y2, y3 = g + rise, g + 2 * rise, g + 3 * rise
    rail(b, "z", cx + hi - 0.3, cz + lo, cz + hi, y2, "dark", h=3.0, pitch=6.0)
    rail(b, "x", cz + hi - 0.3, cx + lo, cx + hi, y2, "dark", h=3.0, pitch=6.0)
    rail(b, "x", cz + hi - 0.3, cx - hi, cx - lo, y3, "dark", h=3.0, pitch=6.0)
    rail(b, "z", cx - hi + 0.3, cz + lo, cz + hi, y3, "dark", h=3.0, pitch=6.0)
    # ---- the platform: over the first two flights
    slab(b, rect(cx - hi, cx + hi, cz - hi, cz - lo), deck, 0.8, PLANK, studs=True)
    slab(b, rect(cx + lo, cx + hi, cz - lo, cz + lo), deck, 0.8, PLANK, studs=True)
    rail(b, "x", cz - hi + 0.3, cx - hi, cx + hi, deck, "white", h=3.0)
    rail(b, "z", cx - hi + 0.3, cz - hi, cz - lo, deck, "white", h=3.0, pitch=6.0)
    rail(b, "z", cx + hi - 0.3, cz - hi, cz - 4.6, deck, "white", h=3.0, pitch=5.0)
    rail(b, "x", cz + lo - 0.3, cx + lo, cx + hi, deck, "white", h=3.0, pitch=6.0)
    for (x, z) in ((cx - hi + 0.6, cz - hi + 0.6), (cx + hi - 0.6, cz - hi + 0.6), (cx + hi - 0.6, cz + lo - 1.0)):
        b.box([x, (g + deck - 0.8) / 2.0, z], [1.1, deck - 0.8 - g, 1.1], bark2)
    supply_ammo(b, cx - 5.6, deck, cz - 6.6, "x+")
    # the bridge to the whale: planks, and four steps at her flank
    z0, z1 = cz - 4.3, cz + 2.7
    slab(b, rect(cx + hi, 72.6, z0, z1), deck, 0.6, PLANK_DARK, studs=True)
    stairs(b, "x", 72.6, 79.6, z0, z1, deck, 17.5, PLANK_DARK, fill=deck - 0.6, studs=True)
    for z in (z0 + 0.25, z1 - 0.25):
        rail(b, "x", z, cx + hi, 72.6, deck, "white", h=3.0)
        box(b, cx + hi, 72.6, deck - 1.3, deck - 0.6, z - 0.4, z + 0.4, bark2, collide=False)
    for z in (z0 + 0.6, z1 - 0.6):
        b.box([63.2, (WALK + deck - 1.3) / 2.0, z], [1.2, deck - 1.3 - WALK, 1.2], bark2)
        b.box([63.2, WALK + 0.6, z], [2.0, 1.2, 2.0], IRON)
    # ---- the crown
    leaf = ("#2f8a4a", "#3aa058", "#26743e", "#46b060")
    for k, (dx, y, dz, sx, sy, sz) in enumerate((
            (0.0, 33.0, 0.0, 34.0, 14.0, 30.0), (-15.0, 29.0, -6.0, 24.0, 11.0, 22.0), (15.0, 30.0, -8.0, 24.0, 11.0, 22.0),
            (-10.0, 30.0, 13.0, 24.0, 11.0, 20.0), (12.0, 29.0, 13.0, 24.0, 10.0, 20.0), (0.0, 40.0, 2.0, 22.0, 10.0, 20.0),
            (-24.0, 27.0, 5.0, 16.0, 8.0, 16.0), (25.0, 28.0, 3.0, 16.0, 8.0, 16.0), (1.0, 27.5, -18.0, 20.0, 8.0, 14.0))):
        b.sphere([cx + dx, y, cz + dz], [sx, sy, sz], leaf[k % 4], collide=False)
    for k, (dx, dz, y0, y1, ry) in enumerate(((-9.0, -4.0, 19.0, 27.0, 0.4), (9.0, -5.0, 19.0, 28.0, 2.6), (-6.0, 8.0, 18.0, 28.0, -0.9),
                                              (8.0, 8.0, 18.0, 27.0, 0.8))):
        b.box([cx + dx * 0.62, (y0 + y1) / 2.0, cz + dz * 0.62], [2.2, math.hypot(dx * 1.24, y1 - y0) + 2.0, 2.2], bark,
              r=[dz * 0.055, 0.0, -dx * 0.075], collide=False)
    # the beads: strings of them off every bough, and lanterns between
    rng = random.Random(31)
    for k in range(46):
        a, r = k * 2.4, 7.0 + 21.0 * math.sqrt((k + 0.5) / 46.0)
        x, z = cx + math.cos(a) * r * 1.05, cz + math.sin(a) * r * 0.86
        y = 27.4 - (r / 28.0) ** 2 * 3.0 + rng.uniform(-0.8, 0.8)
        KEEP.beads.append([x, y, z, rng.uniform(3.6, 8.5), k % 5])
    for (dx, dz, y) in ((-12.0, -10.0, 21.0), (12.0, -13.0, 21.5), (-14.0, 9.0, 21.0), (14.0, 12.0, 21.0), (0.0, 17.0, 20.6), (-1.0, -16.0, 20.4)):
        KEEP.lanterns.append([cx + dx, y, cz + dz, 1.0])


# ===================================================== houses you can go into
Hole = Tuple[float, float, float, float]


def _walls(b, area: Rect, y0: float, y1: float, c: str, holes: Optional[Dict[str, Sequence[Hole]]] = None,
           t: float = 1.6, glass: bool = True) -> None:
    """Four walls that meet at the corners, with their doors and windows as
    (from, to, sill, head)."""
    x0, x1, z0, z1 = area
    holes = holes or {}
    holed_wall(b, "z", x0 + t / 2.0, t, z0, z1, y0, y1, c, holes.get("x-", ()), glass=glass)
    holed_wall(b, "z", x1 - t / 2.0, t, z0, z1, y0, y1, c, holes.get("x+", ()), glass=glass)
    holed_wall(b, "x", z0 + t / 2.0, t, x0 + t, x1 - t, y0, y1, c, holes.get("z-", ()), glass=glass)
    holed_wall(b, "x", z1 - t / 2.0, t, x0 + t, x1 - t, y0, y1, c, holes.get("z+", ()), glass=glass)


def _dress(b, side: str, at: float, holes: Sequence[Hole], trim: str, shutter: str = "", lintel: bool = True,
           foot: float = WALK) -> None:
    """The joinery round openings on a front: a frame, a moulding over it,
    shutters folded back."""
    for a, c, y0, y1 in holes:
        mid, w = (a + c) / 2.0, c - a
        # (folded back, but never across the next window's)
        room = {-1.0: min([(a - h[1] - 1.5) / 2.0 for h in holes if h[1] <= a] + [w * 0.44]),
                1.0: min([(h[0] - c - 1.5) / 2.0 for h in holes if h[0] >= c] + [w * 0.44])}
        lo = max(y0, foot)
        h = y1 - lo
        for u in (a - 0.35, c + 0.35):
            on_wall(b, side, at, u, lo + h / 2.0, 0.7, h, trim, d=0.16)
        on_wall(b, side, at, mid, y1 + 0.35, w + 1.4, 0.7, trim, d=0.16)
        if lintel:
            on_wall(b, side, at, mid, y1 + 1.0, w + 2.4, 0.6, trim, d=0.5, collide=True)
        if y0 > foot + 0.5:
            on_wall(b, side, at, mid, y0 - 0.25, w + 1.6, 0.5, trim, d=0.5, collide=True)
        if shutter:
            for sg in (-1.0, 1.0):
                if room[sg] > 0.6:
                    on_wall(b, side, at, mid + sg * (w / 2.0 + 0.72 + room[sg] / 2.0), lo + h / 2.0, room[sg], h, shutter, "parade_louvre", d=0.17)


def _picture(b, side: str, at: float, u: float, y: float, w: float, h: float, decal: str, frame_c: str = GOLD) -> None:
    on_wall(b, side, at, u, y, w + 0.8, h + 0.8, frame_c, d=0.12)
    on_wall(b, side, at, u, y, w, h, "#ffffff", decal, d=0.17)


def _table(b, x: float, z: float, y: float, cloth: str = WHITE, r: float = 4.6, stools: str = HOT, n: int = 2,
           light: str = "#ffb45a") -> None:
    """A round cafe table, a candle on it, stools drawn up."""
    b.cyl([x, y + 1.35, z], [0.9, 2.7, 0.9], IRON, material="metal")
    b.cyl([x, y + 2.9, z], [r, 0.4, r], cloth)
    b.box([x, y + 3.55, z], [0.6, 0.9, 0.6], light, material="neon")
    for k in range(n):
        a = k / float(n) * math.pi * 2.0 + 0.4 * x
        sx, sz = x + round(math.cos(a)) * (r * 0.5 + 1.5), z + round(math.sin(a)) * (r * 0.5 + 1.5)
        b.cyl([sx, y + 1.0, sz], [2.0, 2.0, 2.0], stools)


def _potted(b, x: float, z: float, y: float, pot: str = ORANGE, s: float = 1.0) -> None:
    """A banana palm in a pot."""
    b.box([x, y + 1.0 * s, z], [2.4 * s, 2.0 * s, 2.4 * s], pot)
    b.cyl([x, y + 3.6 * s, z], [0.7 * s, 3.4 * s, 0.7 * s], BARK)
    for k in range(6):
        a = k / 6.0 * math.pi * 2.0
        b.box([x + math.sin(a) * 1.9 * s, y + 6.0 * s - (k % 2) * 0.5, z + math.cos(a) * 1.9 * s], [1.3 * s, 0.2, 4.4 * s],
              (LEAF_HI, "#5cc06a")[k % 2], r=[-0.35 + (k % 2) * 0.5, a, 0.0], collide=False)


def _chandelier(b, x: float, z: float, ceiling: float, y: float, r: float = 3.4, c: str = "#ffe0a0") -> None:
    b.box([x, (ceiling + y) / 2.0, z], [0.2, ceiling - y, 0.2], GOLD, collide=False)
    b.cyl([x, y, z], [r * 2.0, 0.4, r * 2.0], GOLD, material="metal")
    b.cyl([x, y + 1.1, z], [r, 0.3, r], GOLD, material="metal")
    for k in range(8):
        a = k / 8.0 * math.pi * 2.0
        b.box([x + math.cos(a) * r * 0.92, y + 0.75, z + math.sin(a) * r * 0.92], [0.5, 1.2, 0.5], c, collide=False, material="neon")


def _skylight(b, x: float, z: float, ceiling: float, w: float, d: float, c: str = "#ffe8c0") -> None:
    b.box([x, ceiling - 0.12, z], [w, 0.4, d], c, collide=False, material="neon")


def _paper(b, area: Rect, y0: float, y1: float, c: str, decal: str = "parade_damask", t: float = 1.6,
           sides: Sequence[str] = ("x-", "x+", "z-", "z+"), skip: Sequence[Tuple[str, float, float]] = (), size: float = 9.0,
           rail_c: str = "") -> None:
    """Wallpaper on the inside of a room's walls: printed panels, with
    ``skip`` ((wall, from, to)...) for its doors and windows."""
    x0, x1, z0, z1 = area
    look = {"x-": ("x+", x0 + t), "x+": ("x-", x1 - t), "z-": ("z+", z0 + t), "z+": ("z-", z1 - t)}
    for w in sides:
        side, at = look[w]
        lo, hi = (z0 + t, z1 - t) if w[0] == "x" else (x0 + t, x1 - t)
        cuts = [(lo, lo)] + sorted((a - 0.2, e + 0.2) for s2, a, e in skip if s2 == w) + [(hi, hi)]
        for (_a, a), (e, _e) in zip(cuts, cuts[1:]):
            if e - a < 1.2:
                continue
            n = max(1, int(round((e - a) / size)))
            step = (e - a) / n
            for k in range(n):
                on_wall(b, side, at, a + step * (k + 0.5), (y0 + y1) / 2.0, step - 0.03, y1 - y0, c, decal, d=0.1)
            if rail_c:
                on_wall(b, side, at, (a + e) / 2.0, y0 + 3.2, e - a, 0.4, rail_c, d=0.17)


# ============================================================ the north row
def _masks(b: Area, s: Surfaces) -> None:
    """MADAME ZIZI'S: masks to the ceiling, on two floors, and every one of
    them watches you go round the shop."""
    x0, x1, z0, z1 = MASKS
    s.reserve(MASKS)
    c, trim, sh = "#c43a7a", "#ffe6a8", "#2a7a6a"
    top = 25.6
    slab(b, inset(MASKS), WALK, WALK, "#8a6ab0", studs=True)
    south = [(-119.0, -109.6, 2.4, 9.8), (-106.0, -96.0, -1.0, 10.6), (-92.4, -83.0, 2.4, 9.8)]
    up = [(-119.0, -113.6, GAL, 21.6), (-106.0, -98.0, GAL, 21.6), (-90.6, -85.2, GAL, 21.6)]
    _walls(b, MASKS, 0.0, GAL - 0.8, c, {"z-": south, "x+": [(118.0, 126.0, -1.0, 10.6), (106.0, 113.0, 3.0, 9.6)]})
    _walls(b, MASKS, GAL - 0.8, top, c, {"z-": [(a, e, GAL + 1.0 if k != 1 else GAL - 1.0, y1) for k, (a, e, _y, y1) in enumerate(up)],
                                        "x+": [(107.0, 112.0, GAL + 1.4, 21.4), (121.0, 126.0, GAL + 1.4, 21.4)]})
    _dress(b, "z-", z0, south, trim)
    _dress(b, "z-", z0, up, trim, sh, foot=GAL)
    _dress(b, "x+", x1, [(118.0, 126.0, 1.84, 10.6)], trim, foot=1.84)
    _dress(b, "x+", x1, [(107.0, 112.0, GAL + 1.4, 21.4), (121.0, 126.0, GAL + 1.4, 21.4)], trim, sh, foot=GAL)
    slab(b, MASKS, top + 1.0, 1.0, "#4a3f78", studs=True)
    room_walls(b, MASKS, 1.0, top + 1.0, top + 3.6, trim)
    _cornice(b, MASKS, top, trim, ["z-", "x+"])
    # the stair up the back wall
    hole = rect(-102.0, -86.4, 133.0, z1 - 1.6)
    stairs(b, "x", -83.0, -102.0, 133.0, z1 - 1.6, WALK, GAL, PLANK, fill=WALK)
    inner = rect(x0 + 1.6, x1 - 1.6, z0 + 1.6, z1 - 1.6)
    plate(b, carve(inner, [hole]), GAL, 0.8, "#a07a50", studs=True)
    rail(b, "x", 132.8, -102.0, -86.4, GAL, "gold", h=3.0, pitch=5.4)
    rail(b, "z", -86.2, 133.0, z1 - 1.6, GAL, "gold", h=3.0, pitch=5.4)
    for (x, z) in ((-112.0, 118.0), (-92.0, 118.0)):
        strip_light(b, x, z, GAL - 0.8, 20.0, "z", "#ffd8a0")
        strip_light(b, x, z, top, 20.0, "z", "#ffc0e0")
    _paper(b, MASKS, GAL, top, c, skip=[("z-", a, e) for a, e, _y, _h in up] + [("x+", 107.0, 112.0), ("x+", 121.0, 126.0)], sides=("x-", "z+"), rail_c=trim)
    # ---- the shop: a counter, stands of feathers, a looking-glass
    box(b, -119.0, -115.0, WALK, WALK + 3.2, 112.0, 128.0, PURPLE_DARK)
    box(b, -119.4, -114.6, WALK + 3.2, WALK + 3.7, 111.6, 128.4, GOLD)
    box(b, -118.2, -116.0, WALK + 3.7, WALK + 5.5, 118.0, 121.0, "#c8a040", material="metal")
    for (x, z, col) in ((-104.0, 116.0, PINK), (-94.0, 112.0, CYAN), (-98.0, 126.0, GREEN)):
        b.box([x, WALK + 1.5, z], [3.0, 3.0, 3.0], "#3a2a68", studs=True)
        b.cyl([x, WALK + 4.4, z], [1.6, 2.8, 1.6], GOLD, material="metal")
        for k in range(7):
            a = k / 7.0 * math.pi * 2.0
            b.add("feather", [x + math.sin(a) * 0.9, WALK + 7.4, z + math.cos(a) * 0.9], [1.5, 4.4, 0.3], (col, WHITE)[k % 2],
                  r=[0.32, a, 0.0], collide=False)
    box(b, -85.6, -82.0, WALK, WALK + 2.4, 107.0, 113.0, HOT, studs=True)
    # ---- upstairs: hat boxes, a cheval glass, the dressmaker's dummies
    for k, (x, z, w, col) in enumerate(((-117.4, 108.0, 3.6, PINK), (-117.4, 112.4, 3.2, PURPLE), (-117.6, 116.2, 3.0, GREEN),
                                        (-84.0, 116.0, 3.4, GOLD))):
        for j in range(3 - k % 2):
            b.cyl([x, GAL + 0.9 + j * 1.8, z], [w - j * 0.4, 1.8, w - j * 0.4], (col, WHITE, CYAN)[(j + k) % 3])
    for (x, z) in ((-108.0, 122.0), (-96.0, 122.0)):
        b.cyl([x, GAL + 0.2, z], [2.6, 0.4, 2.6], IRON)
        b.cyl([x, GAL + 1.6, z], [0.5, 2.6, 0.5], GOLD, material="metal")
        b.box([x, GAL + 4.0, z], [2.0, 2.6, 1.2], (PURPLE, RED)[x > -100.0])
        b.add("skullface" if x < -100.0 else "mask", [x, GAL + 6.1, z + 0.3], [2.4, 1.8, 0.4], WHITE, collide=False)
    rng = random.Random(5)
    spots = []
    for (side, at, lo, hi, ys) in (("x+", x0 + 1.6, 105.0, 131.0, (11.0,)), ("x+", x0 + 1.6, 105.0, 131.0, (18.0, 21.4)),
                                   ("z-", z1 - 1.6, -119.0, -104.0, (5.0, 8.6, 18.0, 21.4)), ("x-", x1 - 1.6, 128.0, 137.0, (18.6, 21.8))):
        for y in ys:
            n = max(2, int((hi - lo) / 4.4))
            for k in range(n):
                u = lo + (hi - lo) * (k + 0.5) / n
                ox, oz = OUT[side]
                spots.append([at + ox * 0.1, y + rng.uniform(-0.3, 0.3), u] if side[0] == "x" else [u, y + rng.uniform(-0.3, 0.3), at + oz * 0.1])
    sides = {"x+": 0, "x-": 1, "z-": 2, "z+": 3}
    b.rig("parade_masks", -101.0, 12.0, 121.0, 0.0, points=spots,
          sides=[sides["x+"] if p[0] < x0 + 3 else (sides["x-"] if p[0] > x1 - 3 else sides["z-"]) for p in spots])
    name_board(b, -101.0, 23.8, z0 - 0.1, "MADAME ZIZI", 2.2, "#ffd86a", facing="z-", depth=0.3)
    bulbs(b, [[x0 + 0.6, 12.0, z0 - 0.3], [x1 - 0.6, 12.0, z0 - 0.3]], "pink", 2.2, 0.5)


def _hotel(b: Area, s: Surfaces) -> None:
    """THE HOTEL SANS SOUCI: a courtyard with a fountain, two galleries of
    rooms round it, a grand salon on the parade side and a garden on the
    roof with the sign.  In by the front, by the side street or by the
    kitchen passage from the upper town; along the galleries from anywhere."""
    x0, x1, z0, z1 = HOTEL
    s.reserve(HOTEL)
    c, trim, sh = "#f6c86a", WHITE, "#2a8a6a"
    top = 25.6
    cx0, cx1, cz0, cz1 = court = rect(-32.0, 12.0, 125.0, 157.0)
    t = 1.6
    # ---- floors
    plate(b, carve(inset(HOTEL), [court]), WALK, WALK, "#c89aa8", studs=True)
    slab(b, court, WALK, WALK, "#d8a070", studs=True)
    for i in range(6):
        for j in range(4):
            flat(b, cx0 + 3.7 + i * 7.33, WALK, cz0 + 4.0 + j * 8.0, 7.3, 7.9, "parade_flag")
    # ---- outside walls, two storeys of openings
    low = [(-55.0, -49.0, 3.0, 9.8), (-45.0, -39.0, 3.0, 9.8), (-31.0, -25.0, 3.0, 9.8), (-16.0, -4.0, -1.0, 11.0),
           (5.0, 11.0, 3.0, 9.8), (19.0, 25.0, 3.0, 9.8), (29.0, 35.0, 3.0, 9.8)]
    high = [(-55.0, -49.0, GAL + 1.0, 21.4), (-46.0, -40.6, GAL + 1.0, 21.4), (-36.0, -28.0, GAL - 1.0, 21.8), (-22.0, -16.6, GAL + 1.0, 21.4),
            (-12.0, -6.6, GAL + 1.0, 21.4), (2.0, 10.0, GAL - 1.0, 21.8), (18.0, 23.4, GAL + 1.0, 21.4), (30.0, 35.4, GAL + 1.0, 21.4)]
    west_low = [(108.0, 114.0, 3.4, 9.8), (118.6, 127.0, -1.0, 10.8), (150.0, 156.0, 5.6, 10.6)]
    west_up = [(108.0, 113.4, GAL + 1.0, 21.4), (122.0, 127.4, GAL + 1.0, 21.4), (146.0, 151.4, GAL + 1.0, 21.4), (160.0, 165.4, GAL + 1.0, 21.4)]
    _walls(b, HOTEL, 0.0, GAL - 0.8, c, {"z-": low, "x-": west_low, "z+": [(-15.0, -5.0, -1.0, 12.2)],
                                        "x+": [(150.0, 156.0, 5.6, 10.6), (164.0, 170.0, 6.6, 10.6)]}, t)
    _walls(b, HOTEL, GAL - 0.8, top, c, {"z-": high, "x-": west_up, "x+": west_up,
                                        "z+": [(-52.0, -46.6, GAL + 1.0, 21.4), (-24.0, -18.6, GAL + 1.0, 21.4), (4.0, 9.4, GAL + 1.0, 21.4), (28.0, 33.4, GAL + 1.0, 21.4)]}, t)
    # (what shows of the upper town's side is a storey less: it stands higher)
    _dress(b, "z-", z0, low, trim, sh)
    _dress(b, "z-", z0, high, trim, sh, foot=GAL)
    _dress(b, "x-", x0, west_up, trim, sh, foot=GAL)
    _dress(b, "x-", x0, [(118.6, 127.0, 1.84, 10.8)], trim, foot=1.84)
    _dress(b, "x+", x1, west_up, trim, sh, foot=GAL)
    _dress(b, "z+", z1, [(-15.0, -5.0, UP, 12.2)], trim, foot=UP)
    _cornice(b, HOTEL, top, trim, ["z-", "z+", "x-", "x+"])
    # ---- the arcade round the court, and the galleries over it
    for side, at, lo, hi in (("z", cx0, cz0, cz1), ("z", cx1, cz0, cz1), ("x", cz0, cx0, cx1), ("x", cz1, cx0, cx1)):
        n = 4 if side == "x" else 3
        step = (hi - lo) / n
        holes = [(lo + step * k + 1.3, lo + step * (k + 1) - 1.3, -1.0, 9.6) for k in range(n)]
        holed_wall(b, side, at, 1.2, lo + (0.6 if side == "x" else -0.6), hi + (-0.6 if side == "x" else 0.6), WALK, GAL - 0.8, "#fff0d0", holes)
        for k in range(n):
            m = lo + step * (k + 0.5)
            p = [m, 10.4, at] if side == "x" else [at, 10.4, m]
            b.box(p, [3.0, 1.5, 1.5] if side == "x" else [1.5, 1.5, 3.0], GOLD, collide=False)
    # upper floor: everything but the court, and the stairs' wells
    inner = rect(x0 + t, x1 - t, z0 + t, z1 - t)
    plate(b, carve(inner, [court]), GAL, 0.8, "#b8885a", studs=True)
    # the two stairs up from the court
    west, east = (cx0 + 0.6, cx0 + 7.4), (cx1 - 7.4, cx1 - 0.6)
    stairs(b, "z", cz1 - 1.2, 137.6, west[0], west[1], WALK, GAL, "#d8a070", fill=WALK)
    slab(b, rect(west[0], west[1], 130.4, 137.6), GAL, 0.8, "#b8885a", studs=True)
    b.box([west[1] - 0.6, (WALK + GAL - 0.8) / 2.0, 131.0], [1.0, GAL - 0.8 - WALK, 1.0], trim)
    stairs(b, "z", cz0 + 1.2, 144.4, east[0], east[1], WALK, GAL, "#d8a070", fill=WALK)
    slab(b, rect(east[0], east[1], 144.4, 151.6), GAL, 0.8, "#b8885a", studs=True)
    b.box([east[0] + 0.6, (WALK + GAL - 0.8) / 2.0, 151.0], [1.0, GAL - 0.8 - WALK, 1.0], trim)
    rail(b, "z", west[1] - 0.2, 130.4, 137.6, GAL, "white", h=3.0, pitch=8.0)
    rail(b, "x", 130.6, west[0], west[1], GAL, "white", h=3.0, pitch=8.0)
    rail(b, "z", east[0] + 0.2, 144.4, 151.6, GAL, "white", h=3.0, pitch=8.0)
    rail(b, "x", 151.4, east[0], east[1], GAL, "white", h=3.0, pitch=8.0)
    rail(b, "z", cx0 + 0.1, cz0, cz1, GAL, "white", gaps=[(130.8, 137.6)])
    rail(b, "z", cx1 - 0.1, cz0, cz1, GAL, "white", gaps=[(144.4, 151.2)])
    rail(b, "x", cz0 - 0.25, cx0, cx1, GAL, "white")
    rail(b, "x", cz1 + 0.25, cx0, cx1, GAL, "white")
    # posts from the galleries to the eaves over them
    for z in (cz0, cz0 + 32.0 / 3.0, cz1 - 32.0 / 3.0, cz1):
        for x in (cx0, cx1):
            b.box([x, (GAL + top) / 2.0, z], [0.8, top - GAL, 0.8], trim)
    for x in (-21.0, -10.0, 1.0):
        for z in (cz0, cz1):
            b.box([x, (GAL + top) / 2.0, z], [0.8, top - GAL, 0.8], trim)
    # ---- rooms: walls round the ring upstairs
    room = "#8ad0c0"
    holed_wall(b, "x", 118.0, 1.0, -40.0, 20.0, GAL, top, "#e87a9a", [(-31.0, -23.0, GAL - 1.0, 21.6), (3.0, 11.0, GAL - 1.0, 21.6)])
    holed_wall(b, "z", -40.0, 1.0, z0 + t, z1 - t, GAL, top, room, [(108.0, 114.0, GAL - 1.0, 21.6), (126.0, 132.0, GAL - 1.0, 21.6),
                                                                    (150.0, 156.0, GAL - 1.0, 21.6)])
    holed_wall(b, "z", 20.0, 1.0, z0 + t, z1 - t, GAL, top, room, [(108.0, 114.0, GAL - 1.0, 21.6), (126.0, 132.0, GAL - 1.0, 21.6),
                                                                   (150.0, 156.0, GAL - 1.0, 21.6)])
    holed_wall(b, "x", 164.0, 1.0, -39.5, 19.5, GAL, top, "#e87a9a", [(8.6, 15.6, GAL - 1.0, 21.6), (-34.0, -28.0, GAL - 1.0, 21.6)])
    for x0r, x1r in ((x0 + t, -40.5), (20.5, x1 - t)):
        for zz in (119.0, 141.0):
            wall(b, "x", zz, 1.0, x0r, x1r, GAL, top, room)
        mid = (x0r + x1r) / 2.0
        far = -1.0 if mid < 0 else 1.0
        for k, (za, zb) in enumerate(((z0 + t, 118.5), (119.5, 140.5), (141.5, z1 - t))):
            zc = (za + zb) / 2.0
            bx = mid + far * 3.6
            quilt = (HOT, CYAN, GOLD, GREEN, PURPLE, ORANGE)[k + (3 if far > 0 else 0)]
            box(b, bx - 4.4, bx + 4.4, GAL, GAL + 1.6, zc - 3.4, zc + 3.4, WOOD_DARK)
            box(b, bx - 4.2, bx + 4.2, GAL + 1.6, GAL + 2.6, zc - 3.2, zc + 3.2, quilt, studs=True)
            box(b, bx + far * 2.6 - 1.2, bx + far * 2.6 + 1.2, GAL + 2.6, GAL + 3.2, zc - 2.8, zc + 2.8, WHITE)
            box(b, bx + far * 4.4 - 0.3, bx + far * 4.4 + 0.3, GAL + 1.6, GAL + 6.4, zc - 3.6, zc + 3.6, WOOD_DARK)
            strip_light(b, mid, zc, top, 9.0, "x", ("#ffd0a0", "#ffc0e0", "#c0e8ff")[k])
            wd = "x+" if far < 0 else "x-"
            _picture(b, wd, x0r if far < 0 else x1r, zb - 3.4, GAL + 6.6, 3.6, 3.6, "parade_portrait%d" % (k % 3 + 1))
    # the grand salon, between the parade and the court
    for a, e in ((-40.0, -31.4), (-22.6, 2.6), (11.4, 19.6)):
        m = max(1, int(round((e - a) / 9.0)))
        for k in range(m):
            on_wall(b, "z-", 117.5, a + (e - a) * (k + 0.5) / m, (GAL + top) / 2.0, (e - a) / m - 0.03, top - GAL, "#e87a9a", "parade_damask", d=0.1)
    for u in (-30.0, -10.0, 10.0):
        _chandelier(b, u, 111.0, top, 21.4)
    box(b, -20.0, -4.0, GAL, GAL + 1.8, 115.0, 117.4, HOT, studs=True)
    box(b, -20.0, -4.0, GAL + 1.8, GAL + 4.6, 116.6, 117.5, HOT)
    box(b, 11.2, 16.8, GAL, GAL + 3.4, 103.7, 108.0, BLACK)
    box(b, 11.0, 17.0, GAL + 3.4, GAL + 3.8, 103.62, 108.2, "#3a2c6a")
    for (u, k) in ((-36.6, 2), (15.4, 1)):
        _picture(b, "z-", 117.5, u, GAL + 6.6, 4.4, 4.4, "parade_portrait%d" % k)
    # ---- downstairs: the desk and its keys, the Pelican Bar, the dining room
    wall(b, "z", -40.0, 1.0, z0 + t, 118.0, WALK, GAL - 0.8, "#7a4ab0", gaps=[(107.0, 115.0, 10.0)])
    wall(b, "z", 20.0, 1.0, z0 + t, 118.0, WALK, GAL - 0.8, "#7a4ab0", gaps=[(107.0, 115.0, 10.0)])
    box(b, 2.0, 17.0, WALK, WALK + 3.4, 112.0, 115.0, WOOD_DARK)
    box(b, 1.6, 17.4, WALK + 3.4, WALK + 3.9, 111.6, 115.4, GOLD)
    b.add("handbell", [8.0, WALK + 4.5, 112.8], [1.2, 1.2, 1.2], GOLD, collide=False, material="metal")
    box(b, 3.0, 16.0, WALK + 0.4, WALK + 9.4, 120.6, 121.4, WOOD)
    on_wall(b, "z-", 120.6, 9.5, WALK + 6.0, 12.0, 6.0, "#7a4e30", "parade_keys", d=0.14)
    for x in (-24.0, 4.0):
        strip_light(b, x, 112.0, GAL - 0.8, 16.0, "x", "#ffe0b0")
    box(b, -58.0, -54.6, WALK, WALK + 3.8, 132.0, 154.0, "#1f6a8a")
    box(b, -58.4, -54.0, WALK + 3.8, WALK + 4.3, 131.6, 154.4, GOLD)
    for k in range(9):
        b.cyl([-57.6, WALK + 5.2, 133.4 + k * 2.4], [0.9, 1.8, 0.9], (GREEN, RED, GOLD, CYAN, PINK)[k % 5])
    for k in range(4):
        b.cyl([-51.6, WALK + 1.2, 135.0 + k * 5.2], [2.0, 2.4, 2.0], HOT)
    on_wall(b, "x+", x0 + t, 143.0, WALK + 8.4, 16.0, 3.4, "#12305a", sign_decal("THE PELICAN BAR", "#12305a", "#8af0ff", 4.7), d=0.16, material="neon")
    for z in (112.0, 140.0, 164.0):
        strip_light(b, -47.0, z, GAL - 0.8, 14.0, "z", "#c0e8ff")
        strip_light(b, 27.0, z, GAL - 0.8, 14.0, "z", "#ffd8b0")
    for (x, z, k) in ((-46.0, 164.0, 2), (26.0, 112.0, 3), (34.0, 126.0, 2), (26.0, 138.0, 3), (34.0, 150.0, 2)):
        _table(b, x, z, WALK, WHITE, 5.0, (PURPLE, GREEN, HOT)[k % 3], k)
    # the kitchen passage up to the back door
    wall(b, "z", -16.6, 1.0, 164.0, z1 - t, WALK, GAL - 0.8, "#fff0d0")
    wall(b, "z", -3.4, 1.0, 164.0, z1 - t, WALK, GAL - 0.8, "#fff0d0")
    stairs(b, "z", 165.0, 174.4, -16.1, -3.9, WALK, UP, "#d8a070", fill=0.0)
    slab(b, rect(-16.1, -3.9, 174.4, 176.0), UP, UP, "#d8a070")
    box(b, 2.0, 12.0, WALK, WALK + 3.4, 170.0, 174.0, "#c8d0dc", material="metal")
    box(b, 14.0, 20.0, WALK, WALK + 7.0, 170.6, 174.0, WHITE)
    supply_med(b, -10.0, GAL, 116.0 - 8.6, "z+")
    # ---- the court: the fountain, palms, and somewhere to sit
    fx, fz = -10.0, 141.0
    for k, (w, h, col) in enumerate(((15.0, 1.4, "#fff0d0"), (6.0, 1.2, "#ffd8b0"))):
        b.cyl([fx, WALK + (0.7 if k == 0 else 2.0), fz], [w, h, w], col)
    b.cyl([fx, WALK + 1.45, fz], [13.4, 0.1, 13.4], "#4ad8ff", collide=False, material="neon")
    b.cyl([fx, WALK + 4.8, fz], [1.6, 4.4, 1.6], "#fff0d0")
    b.add("bowl", [fx, WALK + 7.4, fz], [7.0, 2.0, 7.0], "#ffd8b0", collide=False)
    b.rig("parade_fountain", fx, WALK + 8.2, fz, 0.0, r=5.6, base=WALK + 1.5)
    for (x, z) in ((-20.0, 128.4), (1.0, 128.4), (-20.0, 153.6), (1.0, 153.6)):
        _potted(b, x, z, WALK, (HOT, CYAN, GOLD, GREEN)[int(x + z) % 4], 1.2)
    for (x, z) in ((-20.6, 135.4), (0.6, 146.6)):
        _table(b, x, z, WALK, "#ffd0e8", 4.4, GREEN, 2)
    lines = [[[cx0, 24.0, cz0], [cx1, 24.0, cz1]], [[cx1, 24.0, cz0], [cx0, 24.0, cz1]]]
    for ln in lines:
        KEEP.runs.append((_sag(ln[0], ln[1], 3.4), "party", 2.2, 0.55))
    # ---- the roof: over the rooms only; the garden on the parade side
    well = rect(-12.0, 7.4, 165.6, 171.6)
    plate(b, carve(HOTEL, [court, well]), top + 1.0, 1.0, "#5a8a6a", studs=True)
    stairs(b, "x", 7.4, -12.0, 165.6, 171.6, GAL, top + 1.0, PLANK, fill=GAL)
    y = top + 1.0
    rail(b, "x", 171.8, -12.0, 7.4, y, "white", h=3.0)
    rail(b, "x", 165.4, -10.0, 7.4, y, "white", h=3.0)
    rail(b, "z", 7.6, 165.6, 171.6, y, "white", h=3.0, pitch=6.0)
    room_walls(b, HOTEL, 1.2, y, y + 2.6, trim)
    for at in (cz0 - 0.6, cz1 + 0.6):
        rail(b, "x", at, cx0 - 0.6, cx1 + 0.6, y, "white", h=3.0)
    for at in (cx0 - 0.6, cx1 + 0.6):
        rail(b, "z", at, cz0 - 0.3, cz1 + 0.3, y, "white", h=3.0)
    for (x, z) in ((-54.0, 108.0), (-44.0, 118.0), (34.0, 108.0), (30.0, 120.0), (-52.0, 150.0), (32.0, 168.0)):
        _potted(b, x, z, y, (ORANGE, PURPLE, HOT)[int(abs(x)) % 3], 1.1)
    for (x, z, col) in ((-24.0, 112.0, HOT), (-18.0, 112.0, GOLD), (22.0, 112.0, CYAN)):
        box(b, x - 1.4, x + 1.4, y, y + 1.0, z - 3.6, z + 3.6, col, studs=True)
        box(b, x - 1.4, x + 1.4, y + 1.0, y + 3.0, z + 2.8, z + 3.6, col)
    supply_ammo(b, 30.0, y, 150.0, "x-")
    for x in (-38.0, -24.0, -10.0, 4.0, 18.0):
        b.box([x, y + 5.0, 104.4], [0.6, 10.0, 0.6], IRON)
        b.box([x, y + 2.0, 106.4], [0.4, 0.4, 4.0], IRON)
    b.box([-10.0, y + 4.4, 104.4], [57.0, 0.5, 0.4], IRON)
    b.box([-10.0, y + 9.4, 104.4], [57.0, 0.5, 0.4], IRON)
    b.rig("parade_sign", -10.0, y + 7.0, 103.9, math.pi, text="HOTEL SANS SOUCI", w=52.0, h=4.4, colour="#ff5ab0", edge="#ffe08a")


def _sag(a: Sequence[float], c: Sequence[float], drop: float, n: int = 10) -> List[List[float]]:
    """The points of a string hung between two others."""
    out = []
    for k in range(n + 1):
        u = k / float(n)
        out.append([a[0] + (c[0] - a[0]) * u, a[1] + (c[1] - a[1]) * u - math.sin(u * math.pi) * drop, a[2] + (c[2] - a[2]) * u])
    return out


def _club(b: Area, s: Surfaces) -> None:
    """THE BLUE CRAWFISH: a jazz club two floors high, blue as a flame: the
    stage at the back, the long bar, a balcony over the tables, and behind
    the coats a stair down to the cellar and the arcades."""
    x0, x1, z0, z1 = CLUB
    s.reserve(CLUB)
    c, trim, sh = "#2a4ad0", "#8af0ff", "#ff8a3a"
    top = 25.6
    plate(b, carve(inset(CLUB), [CLUB_SHAFT]), WALK, WALK, "#4a3a8a", studs=True)
    low = [(64.0, 73.0, 3.0, 9.8), (76.0, 83.0, 3.0, 9.8), (87.0, 99.0, -1.0, 11.0), (103.0, 110.0, 3.0, 9.8), (113.0, 119.0, 3.0, 9.8)]
    high = [(65.0, 70.4, GAL + 1.0, 21.4), (76.0, 84.0, GAL - 1.0, 21.8), (90.0, 95.4, GAL + 1.0, 21.4), (100.0, 108.0, GAL - 1.0, 21.8), (113.0, 118.4, GAL + 1.0, 21.4)]
    _walls(b, CLUB, 0.0, GAL - 0.8, c, {"z-": low, "x-": [(105.0, 113.0, -1.0, 10.8)]})
    _walls(b, CLUB, GAL - 0.8, top, c, {"z-": high, "x-": [(110.0, 115.4, GAL + 1.0, 21.4), (126.0, 131.4, GAL + 1.0, 21.4), (142.0, 147.4, GAL + 1.0, 21.4)]})
    _dress(b, "z-", z0, low, trim)
    _dress(b, "z-", z0, high, trim, sh, foot=GAL)
    _dress(b, "x-", x0, [(105.0, 113.0, WALK, 10.8)], trim)
    _dress(b, "x-", x0, [(110.0, 115.4, GAL + 1.0, 21.4), (126.0, 131.4, GAL + 1.0, 21.4), (142.0, 147.4, GAL + 1.0, 21.4)], trim, sh, foot=GAL)
    slab(b, CLUB, top + 1.0, 1.0, "#2a2a68", studs=True)
    room_walls(b, CLUB, 1.0, top + 1.0, top + 3.4, trim)
    _cornice(b, CLUB, top, trim, ["z-", "x-"])
    # ---- the balcony, and the stair to it
    bal = rect(x0 + 1.6, x1 - 1.6, z0 + 1.6, 118.0)
    slab(b, bal, GAL, 0.8, "#6a4ab8", studs=True)
    slab(b, rect(108.0, x1 - 1.6, 118.0, 140.0), GAL, 0.8, "#6a4ab8", studs=True)
    stairs(b, "x", 78.0, 97.0, 118.2, 123.8, WALK, GAL, "#8a5ad0", fill=WALK)
    slab(b, rect(97.0, 103.0, 118.0, 123.8), GAL, 0.8, "#6a4ab8", studs=True)
    rail(b, "x", 117.8, x0 + 1.6, 97.0, GAL, "gold", h=3.0)
    rail(b, "x", 117.8, 103.0, 108.0, GAL, "gold", h=3.0, pitch=5.0)
    rail(b, "x", 123.6, 97.0, 103.0, GAL, "gold", h=3.0, pitch=6.0)
    rail(b, "z", 102.8, 118.0, 123.8, GAL, "gold", h=3.0, pitch=6.0)
    rail(b, "z", 108.2, 118.0, 140.0, GAL, "gold", h=3.0)
    rail(b, "x", 139.8, 108.2, x1 - 1.6, GAL, "gold", h=3.0, pitch=6.0)
    for (x, z) in ((68.0, 117.2), (108.6, 117.2), (108.6, 139.2), (102.4, 123.0)):
        b.box([x, (WALK + GAL - 0.8) / 2.0, z], [1.1, GAL - 0.8 - WALK, 1.1], GOLD)
    _paper(b, CLUB, WALK, GAL - 0.8, c, skip=[("x-", 105.0, 113.0), ("x-", 118.0, 154.0), ("x+", 120.6, 140.6)], sides=("x-", "x+"), rail_c=GOLD)
    _paper(b, CLUB, GAL, top, c, skip=[("x-", 110.0, 115.4), ("x-", 126.0, 131.4), ("x-", 142.0, 147.4)], sides=("x-", "x+"), size=14.0)
    for k, (u, text, col) in enumerate(((84.0, "TONIGHT", HOT), (91.0, "ALL NIGHT", GOLD))):
        on_wall(b, "z-", 118.2, u + 3.0, 4.4 + k * 1.6, 5.4, 3.4, "#12124a", sign_decal(text, "#12124a", col, 1.6), d=0.14)
    # ---- the stage
    st = rect(80.0, 108.0, 144.0, z1 - 1.6)
    slab(b, st, WALK + 2.6, 2.6, "#c8783a", studs=True)
    stairs(b, "x", 76.0, 80.0, 146.0, 152.0, WALK, WALK + 2.6, "#c8783a", fill=WALK)
    stairs(b, "z", 140.4, 144.0, 90.0, 98.0, WALK, WALK + 2.6, "#c8783a", fill=WALK)
    on_wall(b, "z-", z1 - 1.6, 94.0, 11.4, 27.0, 15.4, "#5a1fd0", "parade_curtain", d=0.16)
    for k in range(5):
        on_wall(b, "z-", z1 - 1.76, 83.4 + k * 5.3, 18.2, 5.2, 3.0, HOT, "parade_curtain", d=0.16)
    for k in range(7):
        box(b, 81.4 + k * 4.0, 82.6 + k * 4.0, WALK + 2.6, WALK + 3.0, 144.3, 145.0, (PINK, CYAN, GOLD)[k % 3], material="neon", collide=False)
    box(b, 83.0, 89.0, WALK + 2.6, WALK + 6.2, 151.0, 156.6, BLACK)
    box(b, 82.8, 89.2, WALK + 6.2, WALK + 6.6, 150.8, 156.8, "#3a2c6a")
    box(b, 84.0, 88.0, WALK + 4.6, WALK + 5.2, 149.8, 151.0, WHITE)
    b.cyl([101.0, WALK + 4.4, 154.0], [4.4, 3.6, 4.4], RED)
    for (x, z, d_, y) in ((98.0, 152.0, 2.6, 5.2), (104.4, 152.4, 2.8, 5.0), (103.6, 156.4, 3.0, 6.8), (98.4, 156.2, 3.0, 6.6)):
        b.add("hemi" if y > 6 else "cyl", [x, WALK + y, z], [d_, 0.3 if y > 6 else 1.6, d_], GOLD if y > 6 else WHITE, collide=y < 6, material="metal" if y > 6 else "")
        b.cyl([x, WALK + (2.6 + y) / 2.0, z], [0.3, y - 2.6, 0.3], "#8a93a8", collide=False)
    b.cyl([94.0, WALK + 5.0, 147.0], [0.3, 4.8, 0.3], "#c8d0dc", material="metal")
    b.box([94.0, WALK + 7.6, 146.9], [0.6, 0.9, 0.6], BLACK, collide=False)
    # ---- the bar, down the long wall
    box(b, 112.4, 115.4, WALK, WALK + 3.8, 121.0, 140.0, "#1f2a7a")
    box(b, 112.0, 115.8, WALK + 3.8, WALK + 4.3, 120.6, 140.4, "#4ae0ff", material="neon")
    for k in range(3):
        box(b, 119.0, 120.4, WALK + 2.0 + k * 2.6, WALK + 2.4 + k * 2.6, 121.0, 140.0, "#6a4ab8")
        for j in range(8):
            b.cyl([119.6, WALK + 3.2 + k * 2.6, 122.2 + j * 2.3], [0.8, 1.6, 0.8], (GREEN, GOLD, HOT, CYAN, ORANGE)[(j + k * 2) % 5], collide=False)
    for k in range(5):
        b.cyl([109.6, WALK + 1.2, 122.6 + k * 3.8], [2.0, 2.4, 2.0], HOT)
    for (x, z) in ((82.0, 130.0), (92.0, 134.0), (101.0, 129.0), (84.0, 108.0), (104.0, 109.0)):
        _table(b, x, z, WALK, "#8ad8ff", 4.6, "#ff8a3a", 2, "#ff7ad0")
    for (x, z) in ((70.0, 110.0), (92.0, 109.0)):
        _table(b, x, z, GAL, "#8ad8ff", 4.6, "#ff8a3a", 2, "#ff7ad0")
    for (x, z) in ((74.0, 110.0), (98.0, 110.0)):
        strip_light(b, x, z, GAL - 0.8, 18.0, "x", "#8ac8ff")
    for (x, z) in ((88.0, 132.0), (100.0, 144.0)):
        _chandelier(b, x, z, top, 19.0, 4.0, "#8ae0ff")
    # the stair to the cellar: a rail round it, a sign over it
    sx0, sx1, sz0, sz1 = CLUB_SHAFT
    rail(b, "z", sx1 + 0.2, sz0, sz1, WALK, "gold", h=3.0)
    rail(b, "z", sx0 - 0.2, sz0, sz1, WALK, "gold", h=3.0)
    rail(b, "x", sz1 + 0.2, sx0, sx1, WALK, "gold", h=3.0, pitch=8.0)
    sign(b, "x+", x0 + 1.6, 124.0, 9.0, 9.0, 1.8, "TO THE ARCADES", "#12124a", "#ffe08a", d=0.2)
    supply_med(b, 63.4, WALK, 132.0, "x+")
    supply_ammo(b, 117.0, GAL, 126.0, "x-")
    name_board(b, 91.0, 23.8, z0 - 0.1, "THE BLUE CRAWFISH", 2.2, "#8af0ff", facing="z-", depth=0.3)
    b.rig("parade_crawfish", 91.0, top + 3.4, z0 + 4.0, math.pi)
    b.rig("parade_spots", 94.0, 23.0, 138.0, 0.0, aims_path=[[90.0, 3.4, 151.0], [98.0, 3.4, 151.0], [94.0, 3.4, 148.0]])
    bulbs(b, [[x0 + 0.6, 12.0, z0 - 0.3], [x1 - 0.6, 12.0, z0 - 0.3]], "jazz", 2.2, 0.5)


# ============================================================= the east side
HALL_Y = 14.0


def _steps(b: Area, s: Surfaces) -> None:
    """THE GRAND STEPS: up from the parade to the Hall of Kings, where every
    king and queen of the krewe hangs in oils.  The galleries run on over the
    flanks of it, so the high road never comes down; under it all is the
    lost property office."""
    s.reserve(rect(122.0, 208.0, -30.0, 30.0))
    stone, light = "#c8b8e8", "#efe6ff"
    # the galleries go on to the flanks
    for sg, (lo, hi) in ((-1.0, (-30.0, -20.0)), (1.0, (20.0, 30.0))):
        _gallery(b, "x-", lo, hi, GAL, "white", posts=10.0, baskets=False)
        rail(b, "x", sg * 20.3, 113.2, 122.0, GAL, "white", h=3.0)
        box(b, 122.0, 150.0, 0.0, GAL, min(sg * 20.0, sg * 30.0), max(sg * 20.0, sg * 30.0), stone, studs=True)
        rail(b, "x", sg * 20.3, 122.0, 150.0, GAL, "white", h=3.0)
        rail(b, "x", sg * 29.7, 122.0, 150.0, GAL, "white", h=3.0)
        for k in range(3):
            u = 127.0 + k * 9.0
            on_wall(b, "z-" if sg < 0 else "z+", sg * 30.0, u, 6.4, 6.6, 9.6, light, d=0.4, collide=True)
            on_wall(b, "z-" if sg < 0 else "z+", sg * 30.0, u, 6.4, 5.2, 8.2, "#6a5a9a", "parade_diamond", d=0.5, collide=True)
        # the lions, dressed for it
        lx, lz = 126.6, sg * 26.6
        gold = "#ffe0a0"
        box(b, lx - 3.4, lx + 3.4, GAL, GAL + 1.4, lz - 2.2, lz + 2.2, light)
        box(b, lx - 1.6, lx + 3.0, GAL + 1.4, GAL + 4.0, lz - 1.5, lz + 1.5, gold)
        box(b, lx - 2.6, lx - 0.4, GAL + 1.4, GAL + 6.0, lz - 1.6, lz + 1.6, gold)
        box(b, lx - 3.4, lx + 0.2, GAL + 5.2, GAL + 8.8, lz - 2.1, lz + 2.1, "#ffb84a")
        box(b, lx - 4.0, lx - 1.0, GAL + 5.6, GAL + 8.2, lz - 1.4, lz + 1.4, gold)
        box(b, lx - 4.5, lx - 4.0, GAL + 5.8, GAL + 7.0, lz - 0.9, lz + 0.9, "#fff4e0")
        box(b, lx - 4.12, lx - 4.0, GAL + 7.2, GAL + 7.9, lz - 1.3, lz + 1.3, PURPLE, collide=False)
        b.cone([lx - 1.6, GAL + 10.8, lz], [2.8, 4.0, 2.8], (HOT, CYAN)[sg > 0], collide=False)
        b.sphere([lx - 1.6, GAL + 12.9, lz], [1.0, 1.0, 1.0], GOLD, collide=False)
        KEEP.beads.append([lx - 3.9, GAL + 5.4, lz, 3.4, 0 if sg < 0 else 2])
    flight(b, "x", 122.0, 150.0, -20.0, 20.0, WALK, HALL_Y, light, fill=0.0, rise=1.21, studs=True)
    for k in (2, 5, 8):          # a runner of the krewe's colours up the middle
        pass
    for k in range(11):
        x = 122.0 + 28.0 / 11.0 * k
        y = WALK + 1.2 * (k + 1)
        box(b, x + 0.02, x + 28.0 / 11.0, y, y + 0.06, -4.0, 4.0, (PURPLE, GREEN, GOLD)[k % 3], collide=False)
    # ---- the terrace, over the undercroft
    ux0, ux1, uz = 152.0, 184.0, 28.0
    slab(b, rect(150.0, 186.0, -30.0, 30.0), HALL_Y, 1.4, stone, studs=True)
    for i in range(4):
        for j in range(6):
            if (i + j) % 2:
                flat(b, 154.5 + i * 9.0, HALL_Y, -25.0 + j * 10.0, 8.9, 9.9, "parade_marble")
    fl = 0.5
    slab(b, rect(ux0, ux1, -uz, uz), fl, fl, "#8a6ab0", studs=True)
    holed_wall(b, "z", 151.0, 2.0, -30.0, 30.0, 0.0, HALL_Y - 1.4, stone)
    holed_wall(b, "z", 185.0, 2.0, -30.0, 30.0, 0.0, HALL_Y - 1.4, stone, [(-6.0, 6.0, -1.0, 10.0)])
    for sg in (-1.0, 1.0):
        holed_wall(b, "x", sg * 29.0, 2.0, ux0, ux1, 0.0, HALL_Y - 1.4, stone, [(161.0, 171.0, -1.0, 10.0)])
        side = "z-" if sg < 0 else "z+"
        _dress(b, side, sg * 30.0, [(161.0, 171.0, fl, 10.0)], light, foot=fl)
        sign(b, side, sg * 30.0, 166.0, 11.9, 15.0, 1.3, "LOST PROPERTY  ASK NICELY", "#3a2a78", "#ffe08a", d=0.3)
        slab(b, rect(161.0, 171.0, min(sg * 28.0, sg * 30.0), max(sg * 28.0, sg * 30.0)), fl, fl, "#8a6ab0")
    slab(b, rect(184.0, 186.0, -6.0, 6.0), fl, fl, "#8a6ab0")
    _lost_property(b, rect(ux0, ux1, -uz, uz), fl)
    # ---- the Hall: two rows of columns, the pediment, the wall of portraits
    col = "#fff4ff"
    for z in (-25.0, -15.0, -5.4, 5.4, 15.0, 25.0):
        for x in (156.0, 170.0):
            if x > 160.0 and abs(z) < 6.0:
                continue
            b.box([x, HALL_Y + 0.7, z], [4.4, 1.4, 4.4], light)
            b.cyl([x, HALL_Y + 7.4, z], [3.2, 12.0, 3.2], col)
            b.box([x, HALL_Y + 14.0, z], [4.6, 1.2, 4.6], GOLD)
    y = HALL_Y + 14.6
    box(b, 153.0, 186.0, y, y + 3.0, -30.0, 30.0, light)
    for sd, at, lo, hi in (("x-", 153.0, -30.0, 30.0),):
        for k in range(6):
            on_wall(b, sd, at, lo + (k + 0.5) * 10.0, y + 1.5, 9.9, 2.6, (PURPLE, GREEN, GOLD)[k % 3], "parade_scroll", d=0.14)
    name_board(b, 152.8, y + 1.5, 0.0, "HALL OF KINGS", 2.6, "#ffe08a", facing="x-", depth=0.4)
    for k in range(5):
        i = 2.2 + k * 5.4
        box(b, 153.6 + k * 0.3, 185.6 - k * 0.3, y + 3.0 + k * 1.9, y + 4.9 + k * 1.9, -30.0 + i, 30.0 - i, (light, "#e0d2ff")[k % 2], studs=k == 4)
    x, yy = 153.0, y + 7.6
    b.add("mask", [x, yy, 0.0], [15.0, 7.4, 1.4], GOLD, r=[0.0, -math.pi / 2.0, 0.0], collide=False)
    b.add("mask", [x - 0.4, yy, 0.0], [13.2, 6.2, 1.4], PURPLE, r=[0.0, -math.pi / 2.0, 0.0], collide=False)
    # the back wall, with the way through to the yard
    holed_wall(b, "z", 185.0, 2.0, -30.0, 30.0, HALL_Y, y, "#7a4ab0", [(-8.0, 8.0, HALL_Y - 1.0, HALL_Y + 10.4)])
    for k, (z, w) in enumerate(((-23.5, 7.0), (-14.0, 6.0), (14.0, 6.0), (23.5, 7.0))):
        _picture(b, "x-", 184.0, z, HALL_Y + 6.2, w, w * 1.1, "parade_portrait%d" % (k % 3 + 1))
        box(b, 183.2, 184.0, HALL_Y + 1.2, HALL_Y + 1.8, z - 1.6, z + 1.6, GOLD)
    for z in (-19.0, 19.0):
        _chandelier(b, 163.0, z, y, HALL_Y + 10.8, 3.0)
    box(b, 158.0, 167.0, HALL_Y, HALL_Y + 1.2, -3.4, 3.4, HOT, studs=True)
    box(b, 159.0, 166.0, HALL_Y + 1.2, HALL_Y + 4.6, -2.2, 2.2, "#c8f4ff", alpha=0.4, material="glass")
    box(b, 159.0, 166.0, HALL_Y + 4.6, HALL_Y + 5.0, -2.2, 2.2, GOLD)
    b.add("spikecrown", [162.5, HALL_Y + 2.7, 0.0], [3.0, 2.0, 3.0], GOLD, collide=False, material="metal")
    rail(b, "x", -29.7, 150.0, 186.0, HALL_Y, "white", h=3.0)
    rail(b, "x", 29.7, 150.0, 186.0, HALL_Y, "white", h=3.0)
    supply_ammo(b, 178.0, HALL_Y, -25.0, "x-")
    # down the far side to the confetti
    flight(b, "x", 208.0, 186.0, -8.0, 8.0, 0.0, HALL_Y, light, fill=0.0, rise=1.3, studs=True)
    for sg in (-1.0, 1.0):
        for k in range(5):
            x0 = 186.0 + k * 4.4
            top = HALL_Y - k * 2.54
            box(b, x0, x0 + 4.4, 0.0, top + 1.2, min(sg * 8.0, sg * 9.4), max(sg * 8.0, sg * 9.4), stone)


def _lost_property(b: Area, r: Rect, y: float) -> None:
    """What people leave at parades: umbrellas, a tuba, single shoes, one
    entire marching bass drum, somebody's grandmother's chair, and a balloon
    that has been waiting since last year."""
    x0, x1, z0, z1 = r
    top = HALL_Y - 1.4
    for z in (-18.0, 0.0, 18.0):
        strip_light(b, 168.0, z, top, 22.0, "x", "#ffe0b0")
    for z in (-13.0, 13.0):
        for x in (160.0, 176.0):
            b.box([x, (y + top) / 2.0, z], [2.0, top - y, 2.0], "#c8b8e8")
    # shelves of single shoes along the west wall
    cols = (RED, CYAN, GOLD, PINK, GREEN, WHITE, PURPLE, ORANGE)
    for k in range(3):
        box(b, x0, x0 + 2.4, y + 1.6 + k * 2.6, y + 2.0 + k * 2.6, -24.0, 24.0, WOOD)
        for j in range(11):
            z = -21.8 + j * 4.36
            c = cols[(j * 3 + k) % 8]
            box(b, x0 + 0.4, x0 + 2.0, y + 2.0 + k * 2.6, y + 2.5 + k * 2.6, z - 0.6, z + 0.6, c, collide=False)
            box(b, x0 + 0.4, x0 + 1.2, y + 2.5 + k * 2.6, y + 3.2 + k * 2.6, z - 0.6, z + 0.6, c, collide=False)
    for z in (-24.2, 0.0, 24.2):
        box(b, x0, x0 + 2.5, y, y + 8.0, z - 0.2, z + 0.2, WOOD_DARK)
    # the counter and its bell
    box(b, 172.0, 175.0, y, y + 3.4, -8.0, 8.0, WOOD_DARK)
    box(b, 171.6, 175.4, y + 3.4, y + 3.9, -8.4, 8.4, WOOD_LIGHT)
    on_wall(b, "x-", 172.0, 0.0, y + 1.8, 12.0, 1.6, "#fff4d0", sign_decal("BACK IN 5 MINUTES (1987)", "#fff4d0", "#7a1c4a", 7.5), d=0.12)
    # a stand of umbrellas, the drum, the tuba, the chair
    b.cyl([156.4, y + 1.6, -25.0], [3.0, 3.2, 3.0], "#8a93a8", material="metal")
    for k in range(5):
        b.box([156.4 + math.cos(k * 1.26) * 0.8, y + 4.2, -25.0 + math.sin(k * 1.26) * 0.8], [0.4, 3.6, 0.4], cols[k], collide=False)
    b.cyl([179.6, y + 3.0, 23.0], [6.0, 2.6, 6.0], HOT, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([179.6, y + 3.0, 23.0], [2.6, 6.0, 5.0], HOT, alpha=0.0)
    for dx in (-1.35, 1.35):
        b.cyl([179.6 + dx, y + 3.0, 23.0], [5.7, 0.14, 5.7], "#fff4dc", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([157.0, y + 1.0, 24.0], [4.0, 2.0, 4.0], "#5a8a4a", studs=True)
    b.box([155.4, y + 3.8, 24.0], [0.8, 3.6, 4.0], "#5a8a4a")
    crate(b, 180.0, y, -23.0, 5.0, PLANK)
    crate(b, 179.0, y + 5.0, -23.4, 3.4, PLANK_DARK)
    crate(b, 174.4, y, -24.4, 3.6, PLANK_DARK)
    supply_med(b, 180.6, y, -14.0, "x-")
    b.rig("parade_lost_balloon", 166.0, y, 20.0, 0.0, top=top)


def _bakery(b: Area, s: Surfaces) -> None:
    """BABY CAKES: the ovens are still lit, the belt is still running, and
    the babies go in by hand.  Four hundred king cakes behind, one night to
    do it in."""
    x0, x1, z0, z1 = BAKERY
    s.reserve(BAKERY)
    c, trim, sh = "#ff9ac8", "#fff6e8", "#7a3ad0"
    top = 25.6
    slab(b, inset(BAKERY), WALK, WALK, "#e8c0d0", studs=True)
    west = [(50.0, 58.0, 2.6, 9.8), (60.4, 67.4, 2.6, 9.8), (70.0, 82.0, -1.0, 11.0), (86.0, 96.0, 2.6, 9.8)]
    up = [(54.0, 62.0, GAL - 1.0, 21.8), (67.4, 72.8, GAL + 1.0, 21.4), (77.4, 82.8, GAL + 1.0, 21.4), (87.0, 95.0, GAL - 1.0, 21.8)]
    south = [(128.0, 134.0, 3.4, 9.8), (150.0, 160.0, -1.0, 10.8)]
    _walls(b, BAKERY, 0.0, GAL - 0.8, c, {"x-": west, "z-": south, "x+": [(66.0, 76.0, -1.0, 10.8), (86.0, 94.0, 3.4, 9.8)]})
    _walls(b, BAKERY, GAL - 0.8, top, c, {"x-": up, "z-": [(128.0, 133.4, GAL + 1.0, 21.4), (146.0, 151.4, GAL + 1.0, 21.4), (161.0, 166.4, GAL + 1.0, 21.4)],
                                          "x+": [(56.0, 61.4, GAL + 1.0, 21.4), (86.0, 91.4, GAL + 1.0, 21.4)]})
    _dress(b, "x-", x0, west, trim)
    _dress(b, "x-", x0, up, trim, sh, foot=GAL)
    _dress(b, "z-", z0, south, trim, foot=0.5)
    _dress(b, "z-", z0, [(128.0, 133.4, GAL + 1.0, 21.4), (146.0, 151.4, GAL + 1.0, 21.4), (161.0, 166.4, GAL + 1.0, 21.4)], trim, sh, foot=GAL)
    _dress(b, "x+", x1, [(66.0, 76.0, WALK, 10.8), (86.0, 94.0, 3.4, 9.8)], trim, foot=0.0)
    slab(b, BAKERY, top + 1.0, 1.0, "#8a5ab8", studs=True)
    room_walls(b, BAKERY, 1.0, top + 1.0, top + 3.4, trim)
    _cornice(b, BAKERY, top, trim, ["x-", "x+", "z-"])
    _paper(b, BAKERY, WALK, WALK + 5.0, "#fff6f0", "parade_tiles", skip=[("x-", a, e) for a, e, _y, _h in west] + [("z-", a, e) for a, e, _y, _h in south] +
           [("x+", 66.0, 76.0), ("x+", 86.0, 94.0), ("z+", 141.6, 169.8)], size=10.0, rail_c="")
    # the flour loft, over the shop
    loft = rect(x0 + 1.6, 142.0, z0 + 1.6, z1 - 1.6)
    slab(b, loft, GAL, 0.8, "#c89a6a", studs=True)
    stairs(b, "x", 162.0, 142.0, z0 + 1.6, z0 + 7.4, WALK, GAL, "#c89a6a", fill=WALK)
    rail(b, "z", 141.7, z0 + 7.4, z1 - 1.6, GAL, "white", h=3.0)
    for z in (62.0, 78.0, 94.0):
        b.box([141.2, (WALK + GAL - 0.8) / 2.0, z], [1.1, GAL - 0.8 - WALK, 1.1], trim)
    for z in (60.0, 88.0):
        strip_light(b, 133.0 if z < 70.0 else 132.0, z - (4.6 if z < 70.0 else 0.0), GAL - 0.8, 12.0, "x", "#ffe0f0")
        strip_light(b, 158.0, z, top, 16.0, "x", "#fff0d0", width=2.4)
    for k, (x, z, n) in enumerate(((127.0, 98.0, 3), (131.4, 98.4, 2), (127.4, 66.0, 2), (136.0, 98.6, 1))):
        for j in range(n):
            box(b, x - 2.0, x + 2.0, GAL + j * 1.7, GAL + 1.6 + j * 1.7, z - 1.5, z + 1.5, "#fff8ec", studs=True)
    # ---- the shop: the case of cakes, the till
    box(b, 130.0, 133.0, WALK, WALK + 3.2, 58.0, 72.0, "#7a3ad0")
    box(b, 130.0, 133.0, WALK + 3.2, WALK + 5.6, 58.0, 72.0, "#d8f4ff", alpha=0.35, material="glass")
    box(b, 129.8, 133.2, WALK + 5.6, WALK + 6.0, 57.8, 72.2, WHITE)
    for k in range(4):
        z = 60.0 + k * 3.3
        b.cyl([131.5, WALK + 3.7, z], [2.2, 0.9, 2.2], "#e0a458", collide=False)
        b.cyl([131.5, WALK + 4.2, z], [2.0, 0.3, 2.0], (PURPLE, GREEN, GOLD, PINK)[k], collide=False)
    # ---- the ovens: three brick mouths along the north wall
    for k in range(3):
        cx = 146.4 + k * 9.4
        box(b, cx - 4.4, cx + 4.4, WALK, WALK + 9.6, z1 - 7.4, z1 - 1.6, BRICK_C)
        for (dx, w, h, yy) in ((0.0, 5.6, 4.0, 4.2),):
            on_wall(b, "z-", z1 - 7.4, cx, WALK + yy, w + 1.4, h + 1.4, BRICK_DARK, d=0.3, collide=True)
            on_wall(b, "z-", z1 - 7.4, cx, WALK + yy, w, h, "#ff8a2a", "parade_embers", d=0.36, material="neon", collide=True)
        box(b, cx - 1.6, cx + 1.6, WALK + 9.6, top, z1 - 5.6, z1 - 2.6, BRICK_C)
        KEEP.flames.append([cx - 1.2, WALK + 2.6, z1 - 8.0, 0.8])
        KEEP.flames.append([cx + 1.4, WALK + 2.6, z1 - 8.0, 0.7])
        flat(b, cx, WALK, z1 - 11.4, 9.0, 8.0, "parade_glow_amber", neon=True)
    # ---- the belt, with the babies' chute over it
    box(b, 145.0, 167.0, WALK, WALK + 2.8, 79.0, 84.0, "#8a93a8", material="metal")
    box(b, 145.0, 167.0, WALK + 2.8, WALK + 3.1, 79.3, 83.7, "#3a3458")
    b.rig("parade_belt", 156.0, WALK + 3.1, 81.5, 0.0, x0=145.6, x1=166.4)
    box(b, 153.4, 158.6, WALK + 9.6, WALK + 14.6, 79.2, 83.8, "#ffd86a", material="metal")
    box(b, 154.6, 157.4, WALK + 7.8, WALK + 9.6, 80.2, 82.8, "#ffb03a", material="metal")
    on_wall(b, "z-", 79.2, 156.0, WALK + 12.2, 5.0, 3.0, "#ffd86a", sign_decal("BABIES", "#ffd86a", "#7a1c4a", 1.7), d=0.12)
    b.box([156.0, (WALK + 14.6 + top) / 2.0, 81.5], [0.8, top - WALK - 14.6, 0.8], IRON)
    # ---- bowls as big as baths, a whisk in one; sacks; the drying rack
    for (x, z, c2) in ((150.0, 62.0, "#ffe8a0"), (158.4, 60.6, "#e0b0ff")):
        b.cyl([x, WALK + 1.4, z], [4.6, 2.8, 4.6], IRON, material="metal")
        b.add("bowl", [x, WALK + 4.0, z], [7.0, 3.6, 7.0], "#c8d0dc", collide=False, material="metal")
        b.cyl([x, WALK + 4.9, z], [6.0, 0.3, 6.0], c2)
    b.rig("parade_whisk", 150.0, WALK + 5.0, 62.0, 0.0, top=top)
    b.box([150.0, top - 1.0, 62.0], [3.0, 2.0, 3.0], IRON)
    for k in range(4):
        box(b, 167.4, 170.2, WALK + 1.0 + k * 2.2, WALK + 1.3 + k * 2.2, 50.0, 60.0, "#c8d0dc", material="metal")
        for j in range(3):
            b.cyl([168.8, WALK + 1.7 + k * 2.2, 51.8 + j * 3.2], [2.2, 0.8, 2.2], "#e0a458")
    for z in (50.0, 60.0):
        box(b, 167.4, 170.2, WALK, WALK + 8.6, z - 0.2, z + 0.2, "#8a93a8", material="metal")
    flat(b, 152.0, WALK, 72.0, 13.0, 11.0, "parade_flour")
    flat(b, 140.0, WALK, 88.0, 11.0, 11.0, "parade_flour")
    name_board(b, x0 - 0.1, 23.8, 76.0, "BABY CAKES", 2.8, "#ffe6f6", facing="x-", depth=0.3)
    # the cake on the roof, for the people at the back
    b.cyl([146.0, top + 4.2, 74.0], [17.0, 6.4, 17.0], "#e0a458")
    b.cyl([146.0, top + 8.0, 74.0], [18.0, 1.6, 18.0], "#c87aff")
    b.cyl([146.0, top + 10.2, 74.0], [12.0, 3.0, 12.0], "#e0a458")
    b.cyl([146.0, top + 12.2, 74.0], [12.8, 1.4, 12.8], "#ffd23a")
    b.sphere([146.0, top + 14.6, 74.0], [4.4, 4.4, 4.4], RED, collide=False)
    bulbs(b, [[x0 - 0.3, 12.0, z0 + 0.6], [x0 - 0.3, 12.0, z1 - 0.6]], "pink", 2.2, 0.5)


BEAD_PIT = rect(136.0, 160.0, -88.0, -60.0)


def _exchange(b: Area, s: Surfaces) -> None:
    """THE BEAD EXCHANGE: where the city trades its beads.  A pit in the
    floor with three hoppers pouring into it, the prices on the big board,
    and a gallery round it to shout from."""
    x0, x1, z0, z1 = EMPORIUM
    s.reserve(EMPORIUM)
    c, trim, sh = "#2aa88a", "#ffe6a8", "#7a2a8a"
    top = 27.0
    plate(b, carve(inset(EMPORIUM), [BEAD_PIT]), WALK, WALK, "#6a5aa8", studs=True)
    west = [(-99.0, -91.0, 2.6, 9.8), (-88.0, -84.0, 2.6, 9.8), (-80.0, -68.0, -1.0, 11.0), (-64.0, -52.0, 2.6, 9.8)]
    up = [(-94.0, -86.0, GAL - 1.0, 21.8), (-80.7, -75.3, GAL + 1.0, 21.4), (-72.7, -67.3, GAL + 1.0, 21.4), (-62.0, -54.0, GAL - 1.0, 21.8)]
    north = [(130.0, 136.0, 3.4, 9.8), (150.0, 160.0, -1.0, 10.8)]
    _walls(b, EMPORIUM, 0.0, GAL - 0.8, c, {"x-": west, "z+": north, "x+": [(-80.0, -70.0, -1.0, 10.8)]})
    _walls(b, EMPORIUM, GAL - 0.8, top, c, {"x-": up, "z+": [(130.0, 135.4, GAL + 1.0, 21.4), (150.0, 155.4, GAL + 1.0, 21.4)],
                                            "z-": [(130.0, 135.4, GAL + 1.0, 21.4), (150.0, 155.4, GAL + 1.0, 21.4)]})
    _dress(b, "x-", x0, west, trim)
    _dress(b, "x-", x0, up, trim, sh, foot=GAL)
    _dress(b, "z+", z1, north, trim, foot=0.5)
    _dress(b, "z+", z1, [(130.0, 135.4, GAL + 1.0, 21.4), (150.0, 155.4, GAL + 1.0, 21.4)], trim, sh, foot=GAL)
    _dress(b, "x+", x1, [(-80.0, -70.0, WALK, 10.8)], trim, foot=0.0)
    slab(b, EMPORIUM, top + 1.0, 1.0, "#2a5a6a", studs=True)
    room_walls(b, EMPORIUM, 1.0, top + 1.0, top + 3.4, trim)
    _cornice(b, EMPORIUM, top, trim, ["x-", "x+", "z+", "z-"])
    # the lantern in the roof
    box(b, 138.0, 158.0, top + 1.0, top + 6.0, -86.0, -62.0, "#8af0ff", material="neon")
    box(b, 137.0, 159.0, top + 6.0, top + 7.0, -87.0, -61.0, trim)
    for k in range(5):
        for zz in (-86.1, -61.9):
            b.box([139.4 + k * 4.3, top + 3.5, zz], [0.7, 5.0, 0.4], trim, collide=False)
    _paper(b, EMPORIUM, GAL, top, c, skip=[("x-", a, e) for a, e, _y, _h in up] + [("x+", -69.0, -48.0), ("z+", 130.0, 135.4), ("z+", 150.0, 155.4), ("z-", 130.0, 135.4), ("z-", 150.0, 155.4)],
           size=12.0)
    # ---- the pit: two steps down all round, and the heaps
    px0, px1, pz0, pz1 = BEAD_PIT
    slab(b, BEAD_PIT, -3.0, 3.0, "#4a3a7a", studs=True)
    inner = rect(px0 + 2.4, px1 - 2.4, pz0 + 2.4, pz1 - 2.4)
    for r in carve(BEAD_PIT, [inner]):
        slab(b, r, -1.1, 1.9, "#8a7ad0", studs=True)
    heaps = ((143.0, -68.0, PURPLE, "#a060ff"), (152.6, -74.0, GOLD, "#ffd86a"), (143.4, -80.6, GREEN, "#3ae07a"))
    for (x, z, c1, c2) in heaps:
        for k, (r_, h) in enumerate(((3.9, 1.3), (2.7, 1.2), (1.5, 1.1))):
            box(b, x - r_, x + r_, -3.0 + (0.0, 1.3, 2.5)[k], -3.0 + (0.0, 1.3, 2.5)[k] + h, z - r_, z + r_, (c1, c2, c1)[k], studs=True)
        flat(b, x, -1.7, z, 7.6, 7.6, "parade_beadpile")
        # its hopper, off the roof
        box(b, x - 2.6, x + 2.6, 18.0, 23.0, z - 2.6, z + 2.6, c1)
        box(b, x - 1.5, x + 1.5, 16.4, 18.0, z - 1.5, z + 1.5, GOLD)
        box(b, x - 2.8, x + 2.8, 23.0, 23.6, z - 2.8, z + 2.8, GOLD)
        b.box([x, (23.6 + top) / 2.0, z], [0.8, top - 23.6, 0.8], IRON)
    b.rig("parade_beadfall", 147.0, 0.0, -74.0, 0.0, heads=[[x, 16.4, z] for (x, z, _a, _b2) in heaps], low=0.6, cols=[0, 2, 1])
    rail(b, "z", px0 - 0.3, pz0, pz1, WALK, "gold", gaps=[(-78.0, -70.0)], h=3.0)
    rail(b, "z", px1 + 0.3, pz0, pz1, WALK, "gold", gaps=[(-78.0, -70.0)], h=3.0)
    rail(b, "x", pz0 - 0.3, px0, px1, WALK, "gold", gaps=[(144.0, 152.0)], h=3.0)
    rail(b, "x", pz1 + 0.3, px0, px1, WALK, "gold", gaps=[(144.0, 152.0)], h=3.0)
    # ---- the gallery to shout from
    slab(b, rect(x0 + 1.6, 134.0, z0 + 1.6, z1 - 1.6), GAL, 0.8, "#9a7ad8", studs=True)
    slab(b, rect(134.0, x1 - 1.6, z0 + 1.6, -90.0), GAL, 0.8, "#9a7ad8", studs=True)
    rail(b, "z", 133.7, -90.0, z1 - 1.6, GAL, "gold", h=3.0)
    rail(b, "x", -90.3, 134.0, 163.8, GAL, "gold", h=3.0)
    stairs(b, "z", -70.0, -90.0, 163.8, x1 - 1.6, WALK, GAL, "#9a7ad8", fill=WALK)
    for (x, z) in ((133.4, -89.4), (133.4, -72.0), (133.4, -55.0), (148.0, -90.6)):
        b.box([x, (WALK + GAL - 0.8) / 2.0, z], [1.1, GAL - 0.8 - WALK, 1.1], GOLD)
    # the board: what a bead is worth tonight
    on_wall(b, "x-", x1 - 1.6, -58.6, 14.6, 20.0, 12.0, "#1c1840", "parade_board", d=0.5, material="neon", collide=True)
    on_wall(b, "x-", x1 - 1.6, -58.6, 21.4, 20.6, 1.4, GOLD, d=0.7, collide=True)
    # desks round the floor, telephones on them
    for (x, z, tw) in ((128.6, -96.0, "x"), (146.0, -96.6, "x"), (166.0, -52.0, "x"), (128.6, -51.6, "x")):
        box(b, x - 3.4, x + 3.4, WALK, WALK + 3.0, z - 1.5, z + 1.5, WOOD_DARK)
        box(b, x - 3.7, x + 3.7, WALK + 3.0, WALK + 3.4, z - 1.8, z + 1.8, WOOD_LIGHT)
        for k, c2 in enumerate((RED, BLACK, CYAN)):
            box(b, x - 2.8 + k * 2.2, x - 1.4 + k * 2.2, WALK + 3.4, WALK + 4.3, z - 0.7, z + 0.7, c2)
    for z in (-96.0, -74.0, -52.0):
        strip_light(b, 128.0, z, GAL - 0.8, 12.0, "z", "#ffe6b0")
        strip_light(b, 128.0, z, top, 12.0, "z", "#c0fff0")
    barrel_spot(b, 126.6, WALK, -60.0)
    name_board(b, x0 - 0.1, 24.4, -74.0, "THE BEAD EXCHANGE", 2.4, "#ffe08a", facing="x-", depth=0.3)
    bulbs(b, [[x0 - 0.3, 12.0, z0 + 0.6], [x0 - 0.3, 12.0, z1 - 0.6]], "krewe", 2.2, 0.5)


# ========================================================= the confetti yard
CWORKS = rect(206.0, 270.0, -92.0, -22.0)
SILO = (242.0, 44.0)
CONF = ("#ff5ab0", "#ffc83a", "#3ae08a", "#8a5aff", "#4ad8ff", "#ff7a3a", "#fff0fa")


def _drift(b: Area, cx: float, cz: float, rx: float, rz: float, levels: int, rise: float = 1.2, k0: int = 0,
           band: float = 4.0) -> float:
    """A drift of confetti: a stepped heap, every layer the colour that was
    being cut that hour."""
    shrink = max(0.22, 5.0 / rz)
    feet = []
    for k in range(levels):
        f = 1.0 - (1.0 - shrink) * k / max(1, levels - 1)
        rs = ellipse_rects(cx, cz, rx * f, rz * f, band)
        if not rs:
            break
        feet.append(rs)
    return tier_stack(b, feet, 0.0, [rise], [CONF[(k0 + k * 2) % 7] for k in range(len(feet))])


def _confetti(b: Area, s: Surfaces) -> None:
    """THE CONFETTI WORKS: it cuts eleven tons a season, and tonight nobody
    switched it off.  The cutting hall with the great drum still turning, the
    silo that has split its side, and the drifts of the stuff up to the
    window sills."""
    x0, x1, z0, z1 = CWORKS
    s.reserve(CWORKS)
    c, trim = "#ff8a3a", "#ffe6a8"
    top = 24.0
    slab(b, inset(CWORKS), WALK, WALK, "#a090c8", studs=True)
    win = [(-84.0, -76.0, 13.6, 20.0), (-70.0, -62.0, 13.6, 20.0), (-56.0, -48.0, 13.6, 20.0), (-40.0, -32.0, 13.6, 20.0)]
    _walls(b, CWORKS, 0.0, 12.0, c, {"x-": [(-66.0, -50.0, -1.0, 11.0)], "z+": [(212.0, 224.0, -1.0, 11.0), (250.0, 260.0, -1.0, 11.0)],
                                     "z-": [(230.0, 242.0, -1.0, 11.0)]}, t=2.0)
    _walls(b, CWORKS, 12.0, top, c, {"x-": win, "x+": win, "z+": [(212.0, 222.0, 13.6, 20.0), (252.0, 262.0, 13.6, 20.0)],
                                     "z-": [(212.0, 222.0, 13.6, 20.0), (252.0, 262.0, 13.6, 20.0)]}, t=2.0)
    for side, at, hs in (("x-", x0, [(-66.0, -50.0, WALK, 11.0)]), ("z+", z1, [(212.0, 224.0, WALK, 11.0), (250.0, 260.0, WALK, 11.0)]),
                         ("z-", z0, [(230.0, 242.0, WALK, 11.0)])):
        _dress(b, side, at, hs, trim, foot=0.0)
    # a saw-tooth roof, its glass lit
    slab(b, CWORKS, top + 1.0, 1.0, "#6a4a9a", studs=True)
    for k in range(4):
        za = z0 + 3.0 + k * 16.6
        for j in range(4):
            box(b, x0 + 1.0, x1 - 1.0, top + 1.0 + j * 1.8, top + 2.8 + j * 1.8, za + j * 3.0, za + 13.0, ("#7a5ab0", "#6a4a9a")[j % 2])
        on_wall(b, "z+", za + 13.0, (x0 + x1) / 2.0, top + 4.6, x1 - x0 - 8.0, 5.0, "#ffe6a0", d=0.16, material="neon")
    # the stripes of the trade round the walls
    for k in range(7):
        on_wall(b, "x-", x0, z0 + 5.0 + k * 10.0, 12.7, 9.9, 1.2, CONF[k % 7], "parade_foil", d=0.18)
    name_board(b, x0 - 0.1, 22.0, -57.0, "CONFETTI WORKS", 3.0, "#ffe08a", facing="x-", depth=0.4)
    # ---- inside: rolls of paper, the drum on its cradle, chutes and heaps
    for k, (x, z, col) in enumerate(((212.0, -84.0, 0), (217.4, -84.0, 1), (214.7, -84.0, 2), (222.8, -84.0, 3))):
        yy = WALK + (2.6 if k != 2 else 7.0)
        b.cyl([x, yy, z], [5.2, 9.0, 5.2], CONF[col], r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([x, yy, z], [4.6, 5.2 if k != 2 else 4.4, 9.0], CONF[col], alpha=0.0)
        b.cyl([x, yy, z + 4.55], [1.4, 0.1, 1.4], WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    dx, dz, dy = 238.0, -56.0, 11.0
    for sg in (-1.0, 1.0):
        box(b, dx - 11.0, dx + 11.0, WALK, WALK + 2.0, dz + sg * 9.0 - 1.4, dz + sg * 9.0 + 1.4, IRON, material="metal")
        for ex in (-1.0, 1.0):
            box(b, dx + ex * 6.4 - 1.2, dx + ex * 6.4 + 1.2, WALK + 2.0, dy - 5.0, dz + sg * 9.0 - 1.2, dz + sg * 9.0 + 1.2, IRON, material="metal")
        box(b, dx - 1.4, dx + 1.4, WALK + 2.0, dy + 1.4, dz + sg * 11.6 - 1.0, dz + sg * 11.6 + 1.0, IRON, material="metal")
    b.box([dx, dy, dz], [12.4, 12.4, 15.0], IRON, alpha=0.0)
    b.rig("parade_drum", dx, dy, dz, 0.0, r=8.4, w=15.0)
    for (x, z, rx, rz, n, k) in ((254.0, -58.0, 9.0, 12.0, 4, 1), (221.0, -36.0, 9.0, 8.0, 3, 4), (258.0, -34.0, 7.0, 6.0, 2, 0)):
        shr = max(0.3, 4.4 / rz)
        feet = [r for r in (ellipse_rects(x, z, rx * (1.0 - (1.0 - shr) * j / max(1, n - 1)), rz * (1.0 - (1.0 - shr) * j / max(1, n - 1)), 4.0) for j in range(n)) if r]
        tier_stack(b, feet, WALK, [1.2], [CONF[(k + j * 2) % 7] for j in range(len(feet))])
    # the catwalk
    cat = GAL
    for r in (rect(x0 + 2.0, x0 + 10.0, z0 + 2.0, z1 - 2.0), rect(x0 + 10.0, x1 - 2.0, z1 - 9.0, z1 - 2.0)):
        slab(b, r, cat, 0.8, "#8a93a8", studs=True)
    rail(b, "z", x0 + 9.7, z0 + 2.0, z1 - 9.0, cat, "dark", gaps=[(z0 + 2.0, z0 + 8.4)], h=3.0)
    rail(b, "x", z1 - 8.7, x0 + 10.0, x1 - 2.0, cat, "dark", h=3.0)
    stairs(b, "x", x0 + 30.0, x0 + 10.0, z0 + 2.0, z0 + 8.4, WALK, cat, "#8a93a8", fill=WALK)
    for (x, z) in ((x0 + 9.4, -62.0), (x0 + 9.4, -38.0), (232.0, z1 - 8.4), (252.0, z1 - 8.4)):
        b.box([x, (WALK + cat - 0.8) / 2.0, z], [1.0, cat - 0.8 - WALK, 1.0], IRON)
    for z in (-76.0, -56.0, -36.0):
        strip_light(b, 236.0, z, top, 46.0, "x", "#fff0d8", width=2.2)
    supply_ammo(b, 236.0, cat, z1 - 4.4, "z-")
    supply_med(b, 266.4, WALK, -78.0, "x-")
    barrel_spot(b, 246.0, WALK, -84.0)
    # the pipe that blows it over to the silo
    b.cyl([242.0, 21.0, 0.0], [5.0, 48.0, 5.0], "#c8d0dc", r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for z in (-16.0, 0.0, 16.0):
        b.cyl([242.0, 21.0, z], [5.6, 1.2, 5.6], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
        b.box([242.0, 9.2, z], [1.6, 18.4, 1.6], IRON)
    # ---- the silo, split down one side
    sx, sz = SILO
    for k in range(6):
        b.cyl([sx, 3.4 + k * 6.6, sz], [26.0, 6.4, 26.0], ("#fff4e8", HOT)[k % 2])
        b.cyl([sx, 6.75 + k * 6.6, sz], [26.6, 0.5, 26.6], GOLD)
    b.cone([sx, 45.0, sz], [28.0, 9.0, 28.0], PURPLE, collide=False)
    b.sphere([sx, 50.4, sz], [3.0, 3.0, 3.0], GOLD, collide=False)
    b.box([sx - 11.12, 20.0, sz], [4.0, 26.0, 5.0], "#ffd86a", collide=False)
    b.rig("parade_split", sx - 13.4, 30.0, sz, -math.pi / 2.0, fall=22.0)
    # a deck half way up it, by a stair off the drifts, with a view of the lot
    for (r, holes) in ((rect(sx - 19.0, sx + 19.0, sz - 19.0, sz + 19.0), [rect(sx - 11.4, sx + 11.4, sz - 11.4, sz + 11.4), rect(sx - 19.0, sx - 11.4, sz - 6.0, sz + 6.0)]),):
        plate(b, carve(r, holes), 18.0, 0.8, "#8a93a8", studs=True)
    for sg in (-1.0, 1.0):
        rail(b, "x", sz + sg * 18.7, sx - 19.0, sx + 19.0, 18.0, "gold", gaps=[(sx + 11.4, sx + 18.6)] if sg < 0 else [], h=3.0)
        rail(b, "z", sx - 18.7, min(sz + sg * 6.0, sz + sg * 19.0), max(sz + sg * 6.0, sz + sg * 19.0), 18.0, "gold", h=3.0)
        for ex in (-1.0, 1.0):
            b.box([sx + ex * 17.6, 8.6, sz + sg * 17.6], [1.4, 17.2, 1.4], IRON)
    rail(b, "z", sx + 18.7, sz - 19.0, sz + 19.0, 18.0, "gold", h=3.0)
    stairs(b, "z", sz - 47.0, sz - 19.0, sx + 11.4, sx + 19.0, 0.0, 18.0, "#8a93a8", fill=0.0)
    # ---- the drifts: under the split, against the Hall's back stair, all about
    s.reserve(rect(178.0, 230.0, 14.0, 76.0))
    _drift(b, 208.0, 45.0, 26.0, 22.0, 7, 1.2, 0)
    for (cx, cz, rx, rz, n, k) in ((196.0, -30.0, 9.0, 12.0, 4, 3), (194.0, 92.0, 14.0, 10.0, 4, 2), (226.0, 90.0, 12.0, 8.0, 3, 5),
                                   (266.0, 88.0, 9.0, 14.0, 4, 1), (190.0, -76.0, 8.0, 14.0, 3, 6), (264.0, -6.0, 9.0, 7.0, 3, 2)):
        s.reserve(rect(cx - rx, cx + rx, cz - rz, cz + rz))
        _drift(b, cx, cz, rx, rz, n, 1.2, k)
    barrel_spot(b, 214.0, 8.4, 46.0)
    rng = random.Random(9)
    for k in range(30):
        x, z = rng.uniform(180.0, 272.0), rng.uniform(-100.0, 106.0)
        if x0 - 8.0 < x < x1 + 8.0 and z0 - 8.0 < z < z1 + 8.0:
            continue
        flat(b, x, 0.0, z, rng.uniform(10.0, 17.0), rng.uniform(9.0, 15.0), "parade_litter%d" % (k % 2 + 1), yaw=rng.uniform(0.0, 3.0))


# ============================================================ the south side
def _market(b: Area, s: Surfaces) -> None:
    """THE LEVEE MARKET: open arches on two sides, eight stalls still set
    out, and a terrace of cafe tables on its roof that the galleries run
    straight out onto."""
    x0, x1, z0, z1 = MARKET
    s.reserve(MARKET)
    c, trim = "#ffb050", "#fff4d8"
    slab(b, inset(MARKET), WALK, WALK, "#c8a0a0", studs=True)
    n = 8
    step = (x1 - x0) / n
    for zz in (z0 + 0.9, z1 - 0.9):
        holes = [(x0 + step * k + 1.5, x0 + step * (k + 1) - 1.5, -1.0, 10.4) for k in range(n)]
        holed_wall(b, "x", zz, 1.8, x0, x1, 0.0, GAL - 0.8, c, holes)
        side, at = ("z-", z0) if zz < (z0 + z1) / 2.0 else ("z+", z1)
        for k in range(n + 1):
            u = min(max(x0 + step * k, x0 + 0.8), x1 - 0.8)
            on_wall(b, side, at, u, 5.6, 1.6, 9.6, trim, d=0.3, collide=True)
        for k in range(n):
            on_wall(b, side, at, x0 + step * (k + 0.5), 11.3, 3.0, 1.6, (GREEN, HOT, PURPLE, GOLD)[k % 4], d=0.34, collide=True)
            hung_lantern(b, x0 + step * (k + 0.5), zz, 10.4, ("#ffdf9a", "#ffb0e0", "#a0f0ff")[k % 3], drop=0.5)
    for xx in (x0 + 0.9, x1 - 0.9):
        holed_wall(b, "z", xx, 1.8, z0 + 1.8, z1 - 1.8, 0.0, GAL - 0.8, c, [(-146.0, -136.0, -1.0, 10.4), (-132.0, -122.0, -1.0, 10.4), (-118.0, -108.0, -1.0, 10.4)])
    slab(b, MARKET, GAL, 0.8, "#c87a5a", studs=True)
    for k in range(3):
        x = x0 + (x1 - x0) * (k + 1) / 4.0
        b.cyl([x, (WALK + GAL - 0.8) / 2.0, -127.0], [2.2, GAL - 0.8 - WALK, 2.2], trim)
        b.box([x, WALK + 0.8, -127.0], [3.4, 1.6, 3.4], GREEN)
    for k in range(4):
        x = x0 + (x1 - x0) * (k + 0.5) / 4.0
        strip_light(b, x, -127.0, GAL - 0.8, 18.0, "x", "#ffe8b8")
    # ---- the stalls: (x, z, facing, the sign, the goods, the awning)
    stalls = ((-43.0, -139.0, "z+", "CRAWFISH", RED, (RED, "#ff6a4a")), (-19.0, -139.0, "z+", "HOT SAUCE", ORANGE, (RED, ORANGE, GREEN)),
              (6.0, -139.0, "z+", "PRALINES", "#a85a2a", ("#a85a2a", "#e0b070")), (33.0, -139.0, "z+", "COFFEE", "#2a7a8a", ("#fff4e0", "#7a4e30")),
              (-43.0, -115.0, "z-", "MASKS 2 FOR 1", PURPLE, (PURPLE, GOLD, GREEN)), (-19.0, -115.0, "z-", "GATOR ON A STICK", GREEN, ("#4ed866", "#c89a62")),
              (6.0, -115.0, "z-", "SNOW BALLS", CYAN, (PINK, CYAN, "#ffe86a")), (33.0, -115.0, "z-", "MELONS", "#3a9a4a", ("#2f8a3a", "#58c060")))
    for k, (x, z, fc, name, bg, goods) in enumerate(stalls):
        sg = 1.0 if fc == "z+" else -1.0
        front = z + sg * 3.4
        box(b, x - 7.0, x + 7.0, WALK, WALK + 3.0, min(front, front - sg * 2.4), max(front, front - sg * 2.4), WOOD)
        box(b, x - 7.3, x + 7.3, WALK + 3.0, WALK + 3.4, min(front + sg * 0.3, front - sg * 2.7), max(front + sg * 0.3, front - sg * 2.7), WOOD_LIGHT)
        for ex in (-6.6, 6.6):
            b.box([x + ex, WALK + 4.6, z - sg * 3.0], [0.7, 9.2, 0.7], WOOD_DARK)
            b.box([x + ex, WALK + 6.2, front - sg * 0.4], [0.6, 5.6, 0.6], WOOD_DARK)
        for j in range(6):
            xx = x - 7.4 + (j + 0.5) * 14.8 / 6.0
            col = bg if j % 2 else WHITE
            box(b, xx - 1.23, xx + 1.23, WALK + 9.0, WALK + 9.4, min(z - sg * 3.4, z + sg * 1.0), max(z - sg * 3.4, z + sg * 1.0), col)
            box(b, xx - 1.23, xx + 1.23, WALK + 8.2, WALK + 9.0, min(z + sg * 1.0, z + sg * 4.4), max(z + sg * 1.0, z + sg * 4.4), col)
        side = "z+" if sg > 0 else "z-"
        on_wall(b, side, front, x, WALK + 1.7, 11.0, 1.8, bg, sign_decal(name, bg, WHITE, 6.1), d=0.14)
        for j in range(7):
            gx = x - 5.7 + j * 1.9
            g = goods[(j + k) % len(goods)]
            if name in ("MELONS", "SNOW BALLS"):
                b.sphere([gx, WALK + 4.1, front - sg * 1.2], [1.7, 1.5, 1.7], g, collide=False)
            elif name in ("HOT SAUCE", "COFFEE"):
                b.cyl([gx, WALK + 4.2, front - sg * 1.2], [0.8, 1.6, 0.8], g, collide=False)
            else:
                b.box([gx, WALK + 3.8, front - sg * 1.2], [1.5, 0.8, 1.7], g, collide=False)
        box(b, x - 5.0, x + 5.0, WALK, WALK + 5.0, min(z - sg * 6.4, z - sg * 4.0), max(z - sg * 6.4, z - sg * 4.0), (WOOD_DARK, PLANK)[k % 2], studs=True)
    b.rig("parade_steam", 33.0, WALK + 5.0, -136.8, 0.0)
    supply_ammo(b, -31.0, WALK, -127.0, "z-")
    supply_med(b, 45.6, WALK, -127.0, "x-")
    barrel_spot(b, 20.0, WALK, -127.6)
    # ---- the terrace on top
    rail(b, "x", z0 + 0.3, x0, x1, GAL, "white", gaps=[(6.0, 14.0)])
    rail(b, "z", x0 + 0.3, z0, z1, GAL, "white")
    rail(b, "z", x1 - 0.3, z0, z1, GAL, "white")
    for i in range(6):
        for j in range(3):
            if (i + j) % 2:
                flat(b, x0 + 8.8 + i * 17.3, GAL, z0 + 9.0 + j * 16.0, 16.0, 15.0, "parade_flag")
    for k, (x, z) in enumerate(((-44.0, -142.0), (-26.0, -132.0), (-42.0, -118.0), (-8.0, -142.0), (28.0, -140.0), (40.0, -122.0), (14.0, -120.0))):
        _table(b, x, z, GAL, WHITE, 5.0, (HOT, GREEN, PURPLE)[k % 3], 2 + k % 2)
        b.cyl([x, GAL + 6.6, z], [0.4, 7.0, 0.4], IRON)
        col = (HOT, GOLD, GREEN, PURPLE, CYAN)[k % 5]
        b.cone([x, GAL + 11.0, z], [11.0, 2.4, 11.0], col, collide=False)
        b.cone([x, GAL + 11.4, z], [7.0, 2.2, 7.0], WHITE, collide=False)
    # the little stage where the piano was
    box(b, -14.0, 2.0, GAL, GAL + 1.4, -114.0, -104.0, "#8a3ad0", studs=True)
    box(b, -11.0, -4.0, GAL + 1.4, GAL + 5.4, -112.6, -109.0, BLACK)
    box(b, -10.6, -4.4, GAL + 3.4, GAL + 4.0, -114.0 + 0.2, -112.6, WHITE)
    # strings of lights over it, from post to post
    posts = [(x, z) for x in (x0 + 2.0, -2.0, x1 - 2.0) for z in (z0 + 2.0, z1 - 4.0)]
    for (x, z) in posts:
        b.cyl([x, GAL + 6.5, z], [0.8, 13.0, 0.8], IRON)
        b.sphere([x, GAL + 13.3, z], [1.4, 1.4, 1.4], GOLD, collide=False)
    y = GAL + 12.6
    for (a, e) in ((0, 1), (2, 3), (4, 5), (0, 3), (1, 2), (2, 5), (3, 4)):
        KEEP.runs.append((_sag([posts[a][0], y, posts[a][1]], [posts[e][0], y, posts[e][1]], 2.6), "party", 2.6, 0.6))
    # the way down to the levee street
    slab(b, rect(6.0, 14.0, z0 - 6.6, z0), GAL, 0.8, PLANK, studs=True)
    b.box([6.6, (GAL - 0.8) / 2.0, z0 - 6.0], [1.0, GAL - 0.8, 1.0], IRON)
    stairs(b, "x", 34.0, 14.0, z0 - 6.6, z0, 0.0, GAL, PLANK, fill=0.0)
    rail(b, "x", z0 - 6.4, 6.0, 14.0, GAL, "white", h=3.0, pitch=8.0)
    rail(b, "z", 6.2, z0 - 6.6, z0, GAL, "white", h=3.0, pitch=8.0)
    bulbs(b, [[x0, 12.6, z0 - 0.3], [x1, 12.6, z0 - 0.3]], "gold", 2.4, 0.5)
    name_board(b, -2.0, GAL + 5.2, z1 - 0.8, "LEVEE MARKET", 2.8, "#ffe08a", facing="z+", depth=0.4)
    for x in (-15.6, 11.6):
        b.box([x, GAL + 3.4, z1 - 1.1], [0.7, 6.8, 0.7], IRON)
    b.box([-2.0, GAL + 3.4, z1 - 1.1], [28.0, 0.6, 0.6], IRON)


def _torch_works(b: Area, s: Surfaces) -> None:
    """THE FLAMBEAUX WORKS: where the parade's torches are made, filled and
    tried.  It is a room full of fire and fuel; hold it if you dare."""
    x0, x1, z0, z1 = WORKS
    s.reserve(WORKS)
    c, trim, sh = "#c4502a", "#ffd890", "#2a3a8a"
    top = 25.6
    slab(b, inset(WORKS), WALK, WALK, "#8a7a9a", studs=True)
    north = [(74.0, 84.0, 3.0, 9.8), (89.0, 103.0, -1.0, 11.2), (108.0, 118.0, 3.0, 9.8)]
    up = [(76.0, 84.0, GAL - 1.0, 21.8), (93.3, 98.7, GAL + 1.0, 21.4), (108.0, 113.4, GAL + 1.0, 21.4)]
    south = [(90.0, 102.0, -1.0, 11.2), (76.0, 84.0, 3.4, 9.8)]
    _walls(b, WORKS, 0.0, GAL - 0.8, c, {"z+": north, "z-": south, "x-": [(-143.0, -133.0, -1.0, 10.8)]})
    _walls(b, WORKS, GAL - 0.8, top, c, {"z+": up, "z-": [(80.0, 85.4, GAL + 1.0, 21.4), (106.0, 111.4, GAL + 1.0, 21.4)],
                                         "x+": [(-140.0, -134.0, GAL + 1.0, 21.4), (-122.0, -116.0, GAL + 1.0, 21.4)]})
    _dress(b, "z+", z1, north, trim)
    _dress(b, "z+", z1, up, trim, sh, foot=GAL)
    _dress(b, "z-", z0, south, trim, foot=0.0)
    _dress(b, "z-", z0, [(80.0, 85.4, GAL + 1.0, 21.4), (106.0, 111.4, GAL + 1.0, 21.4)], trim, sh, foot=GAL)
    _dress(b, "x-", x0, [(-143.0, -133.0, 0.5, 10.8)], trim, foot=0.5)
    slab(b, WORKS, top + 1.0, 1.0, "#4a3a5a", studs=True)
    room_walls(b, WORKS, 1.0, top + 1.0, top + 3.4, trim)
    _cornice(b, WORKS, top, trim, ["z+", "z-", "x-", "x+"])
    # the loft, along the parade side
    loft = rect(x0 + 1.6, x1 - 1.6, -116.0, z1 - 1.6)
    slab(b, loft, GAL, 0.8, "#a07050", studs=True)
    stairs(b, "x", 113.0, 94.0, -122.0, -116.2, WALK, GAL, "#a07050", fill=WALK)
    slab(b, rect(88.0, 94.0, -122.0, -116.0), GAL, 0.8, "#a07050", studs=True)
    b.box([88.6, (WALK + GAL - 0.8) / 2.0, -121.4], [1.0, GAL - 0.8 - WALK, 1.0], IRON)
    rail(b, "x", -115.7, x0 + 1.6, 88.0, GAL, "dark", h=3.0)
    rail(b, "x", -115.7, 94.0, x1 - 1.6, GAL, "dark", h=3.0)
    rail(b, "z", 88.2, -122.0, -116.0, GAL, "dark", h=3.0, pitch=6.0)
    rail(b, "x", -121.8, 88.0, 94.0, GAL, "dark", h=3.0, pitch=6.0)
    for x in (80.0, 108.0):
        strip_light(b, x, -109.0, GAL - 0.8, 14.0, "x", "#ffd0a0")
        strip_light(b, x, -134.0, top, 14.0, "x", "#ffd0a0", width=2.2)
    # ---- the fuel: a tank with a gauge, drums; the filling bench
    b.cyl([113.0, WALK + 5.4, -143.0], [12.0, 9.8, 12.0], "#e0a020", material="metal")
    b.cyl([113.0, WALK + 10.5, -143.0], [12.6, 0.6, 12.6], IRON)
    b.cyl([113.0, WALK + 0.3, -143.0], [12.8, 0.6, 12.8], IRON)
    on_wall(b, "x-", 107.6, -143.0, WALK + 5.6, 5.4, 3.0, RED, sign_decal("NO SMOKING  (WE MEAN IT)", RED, WHITE, 1.8), d=0.4, collide=True)
    box(b, 104.0, 108.0, WALK, WALK + 3.2, -132.0, -122.6, WOOD_DARK)
    box(b, 103.6, 108.4, WALK + 3.2, WALK + 3.6, -132.4, -122.6, "#c8d0dc", material="metal")
    # torches in racks, finished, all lit to be sure of them
    for k, (x, z) in enumerate(((75.0, -128.0), (75.0, -123.0), (84.0, -146.6), (74.6, -147.0))):
        box(b, x - 2.6, x + 2.6, WALK, WALK + 1.4, z - 0.9, z + 0.9, WOOD_DARK)
        for j in range(3):
            xx = x - 1.7 + j * 1.7
            b.cyl([xx, WALK + 4.0, z], [0.4, 5.2, 0.4], WOOD_LIGHT)
            b.cyl([xx, WALK + 6.9, z], [1.1, 0.7, 1.1], GOLD, material="metal")
            KEEP.flames.append([xx, WALK + 7.2, z, 0.7])
    # the try-out wall: five nozzles, and scorch above them
    box(b, 119.0, 120.4, WALK, WALK + 9.0, -136.0, -122.0, BRICK_DARK)
    for k in range(4):
        z = -134.4 + k * 3.5
        b.cyl([118.4, WALK + 2.4, z], [0.8, 1.4, 0.8], GOLD, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    b.rig("parade_jets", 117.6, WALK + 2.4, -129.1, -math.pi / 2.0, n=4, step=3.5)
    for (x, z) in ((98.0, -128.0), (82.0, -134.0), (106.0, -148.0)):
        barrel_spot(b, x, WALK, z)
    for (x, z) in ((74.6, -106.0), (78.4, -106.4), (117.6, -106.0)):
        b.cyl([x, GAL + 2.0, z], [3.0, 4.0, 3.0], (GREEN, PURPLE, GOLD)[int(x) % 3], material="metal")
    # the torch on the roof: the whole quarter steers by it
    b.cyl([96.0, top + 9.0, -127.0], [5.0, 16.0, 5.0], "#7a4e30")
    b.cyl([96.0, top + 2.0, -127.0], [9.0, 2.0, 9.0], IRON)
    b.cyl([96.0, top + 18.0, -127.0], [11.0, 3.0, 11.0], GOLD, material="metal")
    b.cyl([96.0, top + 20.0, -127.0], [13.0, 1.4, 13.0], GOLD, material="metal")
    KEEP.flames.append([96.0, top + 20.4, -127.0, 6.4])
    name_board(b, 96.0, 23.8, z1 + 0.1, "FLAMBEAUX WORKS", 2.4, "#ffb84a", facing="z+", depth=0.3)
    bulbs(b, [[x0 + 0.6, 12.0, z1 + 0.3], [x1 - 0.6, 12.0, z1 + 0.3]], "fire", 2.2, 0.5)


# ================================================== the levee street, the river
def _streetcar(b: Area, cx: float, cz: float, colour: str, cream: str, number: str, y: float = 0.0, name: str = "") -> None:
    """One of the old streetcars, along x: walk in at the middle or at either
    end, benches down both sides, straps swinging."""
    L, W, fl, top = 23.0, 5.6, y + 2.4, y + 12.2
    for sg in (-1.0, 1.0):
        box(b, cx + sg * 13.0 - 5.0, cx + sg * 13.0 + 5.0, y + 0.3, y + 1.8, cz - 3.4, cz + 3.4, IRON, material="metal")
        for ex in (-3.4, 3.4):
            for zz in (-1.0, 1.0):
                b.cyl([cx + sg * 13.0 + ex, y + 1.4, cz + zz * 3.7], [2.8, 0.6, 2.8], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    slab(b, rect(cx - L, cx + L, cz - W, cz + W), fl, 0.6, "#a8784a", studs=True)
    doors = [(cx - 19.8, cx - 13.0), (cx - 3.7, cx + 3.7), (cx + 13.0, cx + 19.8)]
    for sg in (-1.0, 1.0):
        zz = cz + sg * (W - 0.4)
        side = "z+" if sg > 0 else "z-"
        # the panels below the windows, broken for the doors
        cur = cx - L
        for a, e in doors + [(cx + L, cx + L)]:
            if a - cur > 0.1:
                box(b, cur, a, fl, fl + 3.4, zz - 0.4, zz + 0.4, colour)
                on_wall(b, side, cz + sg * W, (cur + a) / 2.0, fl + 1.7, a - cur - 0.3, 2.6, colour, "parade_scroll", d=0.12)
                m = int(round((a - cur) / 5.0))
                for k in range(m + 1):
                    u = cur + (a - cur) * k / m
                    box(b, max(cur, u - 0.35), min(a, u + 0.35), fl + 3.4, top - 1.8, zz - 0.35, zz + 0.35, cream)
            cur = e
        box(b, cx - L, cx + L, top - 1.8, top, zz - 0.4, zz + 0.4, cream)
        for a, e in doors:
            box(b, a, e, y, y + 1.2, cz + sg * W, cz + sg * (W + 1.6), IRON, material="metal")
        on_wall(b, side, cz + sg * W, cx - 8.2, top - 0.95, 9.4, 1.3, cream, sign_decal(name or "PARADE ST", cream, "#7a1c3a", 7.2), d=0.12)
        on_wall(b, side, cz + sg * W, cx + 8.2, top - 0.95, 3.0, 1.3, cream, sign_decal(number, cream, "#7a1c3a", 2.3), d=0.12)
        for (a, e) in ((cx - 12.6, cx - 4.2), (cx + 4.2, cx + 12.6)):
            box(b, a, e, fl, fl + 1.7, cz + sg * 2.7, cz + sg * 4.7, "#8a4a2a", studs=True)
            box(b, a, e, fl + 1.7, fl + 3.3, cz + sg * 4.3, cz + sg * 4.7, "#8a4a2a")
    for sg in (-1.0, 1.0):
        ex = cx + sg * (L - 0.4)
        for z0, z1 in ((-W + 0.8, -2.8), (2.8, W - 0.8)):
            box(b, ex - 0.4, ex + 0.4, fl, fl + 3.4, cz + z0, cz + z1, colour)
        box(b, ex - 0.4, ex + 0.4, top - 1.8, top, cz - W + 0.8, cz + W - 0.8, cream)
        for zz in (-W + 1.1, -2.6, 2.6, W - 1.1):
            box(b, ex - 0.35, ex + 0.35, fl + 3.4 if abs(zz) > 3.0 else fl, top - 1.8, cz + zz - 0.35, cz + zz + 0.35, cream)
        # the platform, the fender, the lamp
        box(b, ex + sg * 0.4, ex + sg * 4.4, fl - 1.2, fl - 0.6, cz - 4.4, cz + 4.4, colour, studs=True)
        box(b, ex + sg * 4.0, ex + sg * 4.4, fl - 0.6, fl + 2.6, cz - 4.4, cz - 2.2, colour)
        box(b, ex + sg * 4.0, ex + sg * 4.4, fl - 0.6, fl + 2.6, cz + 2.2, cz + 4.4, colour)
        b.cyl([ex + sg * 4.5, fl + 1.2, cz + 3.3], [1.8, 0.3, 1.8], "#fff0b0", r=[0.0, 0.0, math.pi / 2.0], collide=False, material="neon")
    box(b, cx - L - 3.6, cx + L + 3.6, top, top + 0.8, cz - W - 0.5, cz + W + 0.5, colour, studs=True)
    box(b, cx - L + 2.0, cx + L - 2.0, top + 0.8, top + 2.2, cz - 2.8, cz + 2.8, cream)
    box(b, cx - L + 1.6, cx + L - 1.6, top + 2.2, top + 2.7, cz - 3.2, cz + 3.2, colour, studs=True)
    for k in range(4):
        b.box([cx - 16.5 + k * 11.0, top - 0.15, cz], [5.0, 0.4, 0.9], "#ffe8b0", collide=False, material="neon")
    bulbs(b, [[cx - L - 3.6, top + 0.4, cz + W + 0.7], [cx + L + 3.6, top + 0.4, cz + W + 0.7]], "krewe", 2.4, 0.5)


def _levee(b: Area, s: Surfaces) -> None:
    """The levee street with the streetcars stopped on it, the levee itself
    in five broad steps of grass, the landing, the river."""
    # the track, set in the stones, and the wire over it
    for zz in (-172.4, -167.6):
        box(b, -280.0, 280.0, 0.0, 0.14, zz - 0.3, zz + 0.3, "#b8c0d0", collide=False, material="metal")
    for k in range(16):
        flat(b, -262.5 + k * 35.0, 0.0, -170.0, 34.0, 7.4, "parade_track")
    for x in range(-240, 241, 80):
        b.cyl([float(x), 9.0, -160.6], [0.9, 18.0, 0.9], IRON, material="metal")
        b.box([float(x), 17.4, -165.0], [0.5, 0.5, 9.4], IRON)
        lamp_c = ("gold", "pink", "cyan")[abs(x // 80) % 3]
        glow(b, float(x), 0.0, -162.0, 20.0, lamp_c)
        b.box([float(x), 14.6, -160.6], [2.0, 2.2, 2.0], {"gold": "#ffdf9a", "pink": "#ff9ad0", "cyan": "#a0f0ff"}[lamp_c], material="neon")
        KEEP.lamps.append([float(x), 14.6, -160.6])
    for (a, e) in ((-280.0, -200.0), (-200.0, -120.0), (-120.0, -40.0), (-40.0, 40.0), (40.0, 120.0), (120.0, 200.0), (200.0, 280.0)):
        b.box([(a + e) / 2.0, 17.2, -170.0], [e - a, 0.16, 0.16], IRON)
    _streetcar(b, -78.0, -170.0, "#d8283a", "#ffe8b8", "922", name="DESIRE A SEAT")
    _streetcar(b, -14.0, -170.0, "#1f9a5a", "#ffe8b8", "7", name="NOT IN SERVICE")
    b.rig("parade_trolley", -46.0, 15.0, -170.0, 0.0, cars_path=[[-78.0, 14.9, -170.0], [-14.0, 14.9, -170.0]], wire=17.2)
    # ---- the King's head, where it rolled to
    _kings_head(b, 34.0, -170.0)
    # ---- the levee
    grass = ("#4a9a52", "#54a85a", "#4a9a52", "#5ab060", "#4a9a52")
    tiers = [rect(-280.0, 280.0, -232.0 + 2.8 * k, -186.0 - 2.8 * k) for k in range(5)]
    for k, r in enumerate(tiers):
        slab(b, r, 2.0 * (k + 1), 2.0, grass[k], studs=True)
        s.reserve(r)
    crest = tiers[-1]
    for k in range(14):
        flat(b, -260.0 + k * 40.0, CREST, (crest[2] + crest[3]) / 2.0, 39.6, 9.0, "parade_path")
    # stairs of stone up it, where the lanes come out
    for x in (-64.0, 60.0, -200.0, 180.0):
        flight(b, "z", -184.0, -197.2, x - 7.0, x + 7.0, 0.0, CREST, PAVE, fill=0.0, rise=1.25, studs=True)
        flight(b, "z", -234.0, -220.8, x - 7.0, x + 7.0, 0.0, CREST, PAVE, fill=0.0, rise=1.25, studs=True)
        for sg in (-1.0, 1.0):
            for (z, yy) in ((-198.4, CREST), (-219.6, CREST)):
                b.box([x + sg * 7.8, yy + 1.2, z], [1.6, 2.4, 1.6], KERB)
                b.box([x + sg * 7.8, yy + 3.2, z], [1.0, 1.6, 1.0], "#ffd890", material="neon")
    for k, x in enumerate((-250.0, -150.0, -104.0, -24.0, 24.0, 104.0, 138.0, 236.0)):
        bench(b, x, -204.0, "x", (GREEN, HOT, PURPLE, GOLD)[k % 4], y=CREST)
    # the fireworks' desk, up where he can see the river
    dx, dz = 0.0, -212.0
    box(b, dx - 6.0, dx + 6.0, CREST, CREST + 3.2, dz - 1.6, dz + 1.6, RED)
    box(b, dx - 6.4, dx + 6.4, CREST + 3.2, CREST + 3.6, dz - 2.0, dz + 2.0, "#c8d0dc", material="metal")
    for k in range(6):
        box(b, dx - 5.2 + k * 1.9, dx - 4.2 + k * 1.9, CREST + 3.6, CREST + 4.0, dz - 0.5, dz + 0.5, (GOLD, HOT, GREEN, CYAN, ORANGE, PURPLE)[k], material="neon", collide=False)
    on_wall(b, "z+", dz + 1.6, dx, CREST + 1.7, 10.0, 1.8, "#fff0c0", sign_decal("DO NOT PRESS ALL AT ONCE", "#fff0c0", RED, 5.6), d=0.14)
    supply_ammo(b, 12.0, CREST, -208.0, "z+")
    supply_med(b, -14.0, CREST, -214.0, "z+")
    barrel_spot(b, -110.0, CREST, -212.0)
    barrel_spot(b, 110.0, CREST, -210.0)
    # ---- the landing and the river
    s.lay(rect(-280.0, 280.0, -244.0, -232.0), 0.14, PAVE_DARK, studs=True)
    x0, x1, z0, z1 = RIVER
    slab(b, RIVER, BED, 1.8, "#3a4a7a", studs=True)
    slab(b, rect(x0, x1, z1 - 5.5, z1), BED + 1.6, 1.6, "#4a5a8a", studs=True)
    b.box([0.0, WATER - 0.2, (z0 + z1) / 2.0], [x1 - x0 - 1.0, 0.4, z1 - z0 - 1.0], "#2a4ac8", collide=False, material="glass", alpha=0.62)
    for x in (-230.0, -120.0, 120.0, 230.0):
        flight(b, "z", -252.0, -244.0, x - 8.0, x + 8.0, BED, 0.14, PAVE, fill=BED, rise=1.3, studs=True)
    for k in range(12):
        x = -264.0 + k * 48.0
        if abs(x) < 26.0:
            continue
        b.cyl([x, 1.4, -242.4], [1.8, 2.6, 1.8], IRON, material="metal")
        b.cyl([x, 2.8, -242.4], [2.6, 0.4, 2.6], IRON, material="metal")
    # the pier, and the royal barge tied up at it
    slab(b, rect(-9.0, 9.0, -280.0, -244.0), 0.7, 0.8, PLANK, studs=True)
    for zz in (-277.0, -265.0, -253.0):
        for x in (-8.2, 8.2):
            b.cyl([x, -2.2, zz], [1.2, 4.2, 1.2], PLANK_DARK)
            b.cyl([x, 1.9, zz], [1.2, 2.4, 1.2], PLANK_DARK)
    for (x, z) in ((-8.2, -277.0), (8.2, -277.0), (-8.2, -253.0), (8.2, -253.0)):
        KEEP.lanterns.append([x, 9.4, z, 1.0])
        b.box([x, 6.2, z], [0.5, 6.4, 0.5], PLANK_DARK)
    b.rig("parade_river", 0.0, WATER, -264.0, 0.0, area=[-280.0, 280.0, -284.0, -244.0])
    b.rig("parade_fireworks", 0.0, -1.0, -420.0, 0.0)
    b.rig("parade_barge", 60.0, WATER, -276.0, 0.0)
    b.rig("parade_moon", 150.0, 190.0, -310.0, -0.45)
    b.rig("parade_pelican", -8.2, 2.9, -271.0, 0.0)
    b.cyl([-8.2, 1.4, -271.0], [1.4, 3.0, 1.4], PLANK_DARK)


def _kings_head(b: Area, cx: float, cz: float) -> None:
    """The King's own head, off the first float: it rolled down here, came up
    against the streetcar and has been looking at the driver ever since.
    (The rest of him got away.)"""
    skin, beard, gold = "#ffcfa0", "#a8562a", GOLD
    box(b, cx - 6.4, cx + 6.4, 0.0, 14.0, cz - 7.0, cz + 7.0, skin)
    # the beard, in curls, and the moustache over it
    for k, (w, y0, y1, out) in enumerate(((13.6, 0.0, 2.2, 1.0), (15.0, 2.2, 4.6, 1.6), (15.4, 4.6, 6.0, 1.2))):
        box(b, cx - 6.4 - out, cx - 6.4, y0, y1, cz - w / 2.0, cz + w / 2.0, (beard, "#b8683a", beard)[k])
    for sg in (-1.0, 1.0):
        box(b, cx - 6.0, cx + 3.0, 0.0, 9.0, min(cz + sg * 7.0, cz + sg * 7.8), max(cz + sg * 7.0, cz + sg * 7.8), beard)
        box(b, cx - 8.4, cx - 6.4, 6.0, 7.4, min(cz + sg * 0.5, cz + sg * 5.4), max(cz + sg * 0.5, cz + sg * 5.4), "#c8784a")
        box(b, cx - 8.0, cx - 6.4, 7.0, 8.4, min(cz + sg * 5.0, cz + sg * 6.8), max(cz + sg * 5.0, cz + sg * 6.8), "#c8784a")
        on_wall(b, "x-", cx - 6.4, cz + sg * 5.2, 9.4, 2.2, 1.8, "#ff8a7a", d=0.3, collide=True)
        box(b, cx - 1.4, cx + 1.4, 7.6, 11.0, min(cz + sg * 7.0, cz + sg * 8.6), max(cz + sg * 7.0, cz + sg * 8.6), "#ffb888")
    box(b, cx - 9.0, cx - 6.4, 7.6, 10.4, cz - 1.3, cz + 1.3, "#ffb080")
    # the crown, still on, over one eye
    box(b, cx - 7.2, cx + 7.2, 14.0, 17.0, cz - 7.8, cz + 7.8, gold, material="metal")
    for k in range(7):
        zz = cz - 6.6 + k * 2.2
        b.box([cx - 7.35, 15.4, zz], [0.4, 1.3, 1.3], (RED, CYAN, GREEN)[k % 3], collide=False, material="neon")
    for (dx, dz) in ((-6.0, -6.6), (-6.0, 0.0), (-6.0, 6.6), (0.0, -6.6), (0.0, 6.6), (6.0, -6.6), (6.0, 0.0), (6.0, 6.6)):
        b.cone([cx + dx, 19.0, cz + dz], [2.8, 4.0, 2.8], gold, collide=False, material="metal")
        b.sphere([cx + dx, 21.2, cz + dz], [1.1, 1.1, 1.1], RED, collide=False)
    # what it knocked down on the way: a hydrant, a barrier, a hat
    crate(b, cx + 10.0, 0.0, cz - 5.0, 4.4, PLANK)
    crate(b, cx + 10.4, 4.4, cz - 5.0, 3.0, PLANK_DARK)
    crate(b, cx + 10.0, 0.0, cz + 1.0, 5.6, PLANK_DARK)
    b.rig("parade_king", cx - 6.4, 11.6, cz, -math.pi / 2.0)


def _car_barn(b: Area, s: Surfaces) -> None:
    """THE CAR BARN: three bays, one streetcar halfway to being a float."""
    r = rect(-270.0, -178.0, -150.0, -120.0)
    x0, x1, z0, z1 = r
    s.reserve(rect(x0, x1, z0, z1))
    c, trim = "#3a7ac0", "#ffe6a8"
    top = 17.0
    slab(b, inset(r), 0.5, 0.5, "#8a84a8", studs=True)
    bays = [(-265.0, -243.0, -1.0, 13.6), (-235.0, -213.0, -1.0, 13.6), (-205.0, -183.0, -1.0, 13.6)]
    _walls(b, r, 0.0, top, c, {"z-": bays, "z+": [(-262.0, -254.0, 7.0, 13.0), (-229.0, -219.0, -1.0, 11.0), (-198.0, -190.0, 7.0, 13.0)],
                               "x+": [(-140.0, -130.0, -1.0, 11.0)], "x-": [(-140.0, -130.0, 7.0, 13.0)]})
    _dress(b, "z-", z0, bays, trim, foot=0.0)
    _dress(b, "x+", x1, [(-140.0, -130.0, 0.0, 11.0)], trim, foot=0.0)
    _dress(b, "z+", z1, [(-229.0, -219.0, 0.0, 11.0)], trim, foot=0.0)
    slab(b, r, top + 1.0, 1.0, "#3a4a8a", studs=True)
    for k in range(3):
        slab(b, rect(x0 + 2.0, x1 - 2.0, z0 + 3.0 + k * 3.6, z1 - 3.0 - k * 3.6), top + 2.6 + k * 1.6, 1.6, ("#4a5aa0", "#3a4a8a")[k % 2], studs=k == 2)
    for k in range(3):
        a = -265.0 + k * 30.0
        sign(b, "z-", z0, a + 11.0, 15.4, 14.0, 1.8, ("BAY 1", "BAY 2", "BAY 3  MIND THE GLITTER")[k], "#1a2a5a", "#ffe08a", d=0.4)
        strip_light(b, a + 11.0, -135.0, top, 18.0, "x", "#ffe8c0", width=2.0)
    # the one they were turning into a float: a streetcar with a lobster on
    cx, cz = -224.0, -134.0
    box(b, cx - 9.4, cx + 9.4, 0.5, 2.0, cz - 3.4, cz + 3.4, IRON, material="metal")
    box(b, cx - 11.0, cx + 11.0, 2.0, 6.2, cz - 4.6, cz + 4.6, "#ff7a2a", studs=True)
    for k in range(5):
        box(b, cx - 10.4 + k * 4.8, cx - 8.8 + k * 4.8, 6.2, 10.0, cz - 4.4, cz + 4.4, "#ffe8b8")
    box(b, cx - 11.4, cx + 11.4, 10.0, 10.8, cz - 5.0, cz + 5.0, "#ff7a2a", studs=True)
    for sg in (-1.0, 1.0):
        on_wall(b, "z+" if sg > 0 else "z-", cz + sg * 4.6, cx, 4.0, 14.0, 2.6, "#ff7a2a", sign_decal("CLAW & ORDER", "#ff7a2a", WHITE, 5.4), d=0.14)
        box(b, cx - 14.0, cx - 11.0, 4.4, 8.0, cz + sg * 3.4 - 1.4, cz + sg * 3.4 + 1.4, RED)
        box(b, cx - 18.0, cx - 14.0, 5.0, 7.6, cz + sg * 3.8 - 1.1, cz + sg * 3.8 + 1.1, RED)
    for (x, z, c2) in ((-258.0, -124.4, PURPLE), (-250.0, -124.4, GREEN), (-196.0, -124.6, PINK)):
        crate(b, x, 0.5, z, 5.0, c2)
    crate(b, -254.0, 0.5, -124.4, 3.0, PLANK)
    supply_ammo(b, -186.0, 0.5, -124.4, "z-")
    barrel_spot(b, -240.0, 0.5, -144.0)


def _pump_house(b: Area, s: Surfaces) -> None:
    """THE PUMP HOUSE: it keeps the arcades dry, more or less: three great
    screws turning in a well, and the stair down beside them."""
    r = rect(184.0, 244.0, -154.0, -108.0)
    x0, x1, z0, z1 = r
    s.reserve(r)
    c, trim = "#b84a3a", "#ffe0b0"
    top = 20.0
    plate(b, carve(inset(r), [PUMP_SHAFT]), WALK, WALK, "#9a90b8", studs=True)
    arch = [(192.0, 200.0, 5.0, 15.0), (206.0, 222.0, -1.0, 12.0), (228.0, 236.0, 5.0, 15.0)]
    _walls(b, r, 0.0, top, c, {"z-": arch, "z+": [(190.0, 198.0, 5.0, 15.0), (208.0, 220.0, -1.0, 11.4), (230.0, 238.0, 5.0, 15.0)],
                               "x-": [(-138.0, -126.0, -1.0, 11.4)], "x+": [(-148.0, -140.0, 5.0, 15.0), (-122.0, -114.0, 5.0, 15.0)]}, t=2.0)
    _dress(b, "z-", z0, arch, trim, foot=0.0)
    _dress(b, "z+", z1, [(208.0, 220.0, 0.0, 11.4)], trim, foot=0.0)
    _dress(b, "x-", x0, [(-138.0, -126.0, 0.0, 11.4)], trim, foot=0.0)
    slab(b, r, top + 1.0, 1.0, "#5a3a5a", studs=True)
    _cornice(b, r, top - 1.4, trim, ["z-", "z+", "x-", "x+"])
    box(b, 200.0, 228.0, top + 1.0, top + 7.0, -140.0, -122.0, c)
    box(b, 199.0, 229.0, top + 7.0, top + 8.0, -141.0, -121.0, trim)
    for side, at in (("z-", -140.0), ("z+", -122.0)):
        on_wall(b, side, at, 214.0, top + 4.0, 24.0, 4.2, "#ffd890", d=0.16, material="neon")
    sign(b, "z-", z0, 214.0, 16.2, 26.0, 2.6, "PUMP HOUSE No. 3", "#2a1a3a", "#ffe08a", d=0.4)
    sx0, sx1, sz0, sz1 = PUMP_SHAFT
    rail(b, "x", sz0 - 0.3, sx0, sx1, WALK, "gold", h=3.0)
    rail(b, "z", sx1 + 0.3, sz0, sz1, WALK, "gold", h=3.0)
    rail(b, "x", sz1 + 0.3, sx0, sx1, WALK, "gold", h=3.0)
    rail(b, "z", sx0 - 0.3, sz0 + 6.6, sz1, WALK, "gold", h=3.0)
    for x in (200.0, 214.0, 228.0):
        strip_light(b, x, -131.0, top, 26.0, "z", "#ffe0b0", width=2.2)
    for (x, z, col) in ((190.0, -114.0, GREEN), (190.0, -148.0, RED), (238.4, -131.0, "#3a7ac0")):
        box(b, x - 2.4, x + 2.4, WALK, WALK + 7.0, z - 1.8, z + 1.8, col, material="metal")
        for j in range(3):
            b.box([x, WALK + 2.0 + j * 1.8, z - 1.86], [3.4, 1.0, 0.12], ("#6aff8a", "#ffd23a", "#ff5a5a")[j], collide=False, material="neon")
    barrel_spot(b, 190.0, WALK, -122.0)


# =========================================================== the upper quarter
def _bandbus(b: Area, x: float, z: float, y: float, colour: str, label: str, stripe: str = GOLD) -> None:
    """A marching band's coach, parked: the driver went to see the parade."""
    L, W = 17.0, 4.0
    box(b, x - L + 1.0, x + L - 1.0, y + 0.6, y + 2.0, z - W + 0.4, z + W - 0.4, BLACK)
    box(b, x - L, x + L, y + 2.0, y + 9.4, z - W, z + W, colour, studs=True)
    for sg in (-1.0, 1.0):
        side = "z+" if sg > 0 else "z-"
        on_wall(b, side, z + sg * W, x + 0.6, y + 7.0, 2.0 * L - 6.0, 2.6, "#bfe8ff", "parade_buswin", d=0.12, material="neon")
        on_wall(b, side, z + sg * W, x, y + 4.2, 2.0 * L - 4.0, 1.8, colour, sign_decal(label, colour, stripe, 16.0), d=0.12)
        for ex in (-11.0, 10.0):
            b.cyl([x + ex, y + 1.5, z + sg * (W - 0.3)], [3.0, 0.9, 3.0], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for ex, lamp_c in ((1.0, "#fff0b0"), (-1.0, "#ff5a4a")):
        for dz in (-2.8, 2.8):
            b.box([x + ex * (L + 0.05), y + 3.0, z + dz], [0.12, 0.9, 1.2], lamp_c, collide=False, material="neon")
    box(b, x + L - 0.02, x + L + 0.14, y + 5.0, y + 8.4, z - 3.2, z + 3.2, "#8ac8f0", collide=False)


def _oakling(b: Area, x: float, z: float, y: float, s: float = 1.0, k: int = 0, beads: int = 5) -> None:
    """A smaller oak, bead-hung."""
    h = 9.0 * s
    b.box([x, y + h / 2.0, z], [2.0 * s, h, 2.0 * s], "#7a5848")
    leaf = ("#2f8a4a", "#3aa058", "#46b060")
    for (dx, dy, dz, w) in ((0.0, 4.0, 0.0, 13.0), (4.0, 1.4, 2.4, 9.0), (-4.2, 1.6, -2.0, 9.0), (0.6, 1.2, -4.4, 8.0)):
        b.sphere([x + dx * s, y + h + dy * s, z + dz * s], [w * s, w * 0.6 * s, w * s], leaf[(k + int(w)) % 3], collide=False)
    for j in range(beads):
        a = j * 2.4 + k
        r = (2.4 + (j % 3) * 1.4) * s
        KEEP.beads.append([x + math.cos(a) * r, y + h - 0.2 * s, z + math.sin(a) * r, 2.6 + (j % 3) * 0.8, (j + k) % 5])


def _upper_street(b: Area, s: Surfaces) -> None:
    """UPPER STREET: where the bands form up.  Three coaches, the neutral
    ground with its oaks, the judges' stand (the scores are still up), two
    trucks selling supper, and a balloon that was to have led the parade."""
    y = UP
    # the neutral ground: a kerbed strip of grass down the middle
    for (a, e) in ((-112.0, -46.0), (-32.0, 32.0), (46.0, 112.0)):
        slab(b, rect(a, e, 204.0, 216.0), y + 0.9, 0.9, KERB)
        slab(b, rect(a + 1.0, e - 1.0, 205.0, 215.0), y + 1.3, 0.4, GRASS_HI, studs=True)
    for k, x in enumerate((-100.0, -78.0, -57.0, -20.0, 20.0, 58.0, 80.0, 101.0)):
        _oakling(b, x, 210.0, y + 1.3, 1.15 + (k % 3) * 0.12, k, 5)
    for (x, c, text, st) in ((-92.0, "#e8a020", "OAKHURST HIGH  MARCHING GATORS", "#7a1c4a"), (-10.0, "#7a3ad0", "THE ODD SOCK STOMPERS", GOLD),
                             (84.0, "#1f9a6a", "ST. LUCILLE'S  LOUD & PROUD", "#fff0c0")):
        _bandbus(b, x, 190.0, y, c, text, st)
        crate(b, x + 22.0, y, 188.0, 4.6, PLANK_DARK)
    # what the bands put down when they ran
    for k, (x, z) in enumerate(((-60.0, 198.0), (-48.0, 188.0), (24.0, 199.0), (36.0, 186.0), (50.0, 200.0), (112.0, 200.0))):
        if k % 3 == 0:
            b.cyl([x, y + 1.6, z], [4.4, 3.2, 4.4], (RED, PURPLE)[k % 2])
            b.cyl([x, y + 3.3, z], [4.6, 0.3, 4.6], "#fff4dc")
        elif k % 3 == 1:
            b.add("trumpet", [x, y + 0.7, z], [2.2, 3.4, 2.2], GOLD, r=[1.4, 0.6 * k, 0.0], collide=False, material="metal")
        else:
            b.cyl([x, y + 0.7, z], [2.8, 1.4, 2.8], CYAN)
            b.cyl([x, y + 1.5, z], [3.0, 0.2, 3.0], WHITE, collide=False)
    # ---- the judges' stand: six rows and an awning
    x0, x1, z0 = -46.0, 46.0, 240.0
    for k in range(6):
        slab(b, rect(x0, x1, z0 + 4.0 * k, z0 + 4.0 * k + 4.0), y + 2.0 * (k + 1), 2.0 * (k + 1), (PURPLE, GREEN, GOLD)[k % 3], studs=True)
    for sg in (-1.0, 1.0):
        for k in range(6):       # an aisle of half steps up each side
            box(b, sg * 22.0 - 3.0, sg * 22.0 + 3.0, y + 2.0 * k, y + 2.0 * k + 1.0, z0 + 4.0 * k - 1.6, z0 + 4.0 * k, WHITE)
    box(b, x0, x1, y, y + 15.6, z0 + 24.0, z0 + 25.4, "#3a2a78")
    for k in range(9):
        on_wall(b, "z-", z0 + 24.0, x0 + 5.2 + k * 10.2, y + 13.9, 10.0, 3.2, (PURPLE, GREEN, GOLD)[k % 3], "parade_curtain", d=0.16)
    for x in (x0 + 0.6, -15.0, 15.0, x1 - 0.6):
        b.box([x, y + 12.0, z0 + 0.8], [1.0, 24.0, 1.0], GOLD)
        b.box([x, y + 20.0, z0 + 24.6], [1.0, 9.0, 1.0], GOLD)
    for k in range(9):
        box(b, x0 - 1.0 + k * 10.44, x0 - 1.0 + (k + 1) * 10.44, y + 24.0, y + 24.6, z0 - 1.6, z0 + 26.0, (HOT, WHITE)[k % 2])
        box(b, x0 - 1.0 + k * 10.44 + 0.2, x0 - 1.0 + (k + 1) * 10.44 - 0.2, y + 22.2, y + 24.0, z0 - 1.8, z0 - 1.6, (WHITE, HOT)[k % 2], collide=False)
    KEEP.runs.append(([[x0, y + 23.8, z0 - 2.1], [x1, y + 23.8, z0 - 2.1]], "krewe", 2.2, 0.6))
    # the judges' table and what they gave
    box(b, -14.0, 14.0, y, y + 3.0, 232.4, 234.6, "#fff4e0")
    for k in range(4):
        on_wall(b, "z-", 232.4, -10.4 + k * 7.0, y + 1.5, 6.6, 2.6, PURPLE, "parade_curtain", d=0.14)
        x = -10.4 + k * 7.0
        b.box([x, y + 3.9, 233.6], [0.4, 1.8, 0.4], WOOD_DARK)
        b.box([x, y + 6.0, 233.6], [3.6, 3.0, 0.4], WHITE)
        on_wall(b, "z-", 233.4, x, y + 6.0, 3.3, 2.7, WHITE, sign_decal(("9.5", "10", "10", "RUN")[k], WHITE, (PURPLE, GREEN, GREEN, RED)[k], 1.2), d=0.12)
        b.cyl([x, y + 1.1, 237.0], [2.2, 2.2, 2.2], GOLD)
    # the cup nobody will win tonight
    tx, tz = 62.0, 238.0
    box(b, tx - 4.0, tx + 4.0, y, y + 2.0, tz - 4.0, tz + 4.0, PURPLE_DARK, studs=True)
    b.cyl([tx, y + 3.4, tz], [5.0, 2.8, 5.0], GOLD, material="metal")
    b.cyl([tx, y + 6.4, tz], [1.8, 3.4, 1.8], GOLD, material="metal")
    b.add("bowl", [tx, y + 10.4, tz], [9.0, 5.4, 9.0], GOLD, collide=False, material="metal")
    for sg in (-1.0, 1.0):
        b.add("ring", [tx + sg * 5.0, y + 10.8, tz], [4.0, 0.9, 4.0], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    on_wall(b, "z-", tz - 4.0, tx, y + 1.0, 7.4, 1.6, PURPLE_DARK, sign_decal("BEST FLOAT  (VACANT)", PURPLE_DARK, GOLD, 4.6), d=0.12)
    # ---- supper
    for (x, name, c, c2) in ((-92.0, "BEIGNET DONE THAT", PINK, WHITE), (92.0, "HOLY GUMBO", ORANGE, "#ffe86a")):
        z = 232.0
        box(b, x - 11.0, x + 11.0, y + 0.8, y + 2.0, z - 3.6, z + 3.6, BLACK)
        box(b, x - 12.0, x + 8.0, y + 2.0, y + 11.0, z - 4.4, z + 4.4, c, studs=True)
        box(b, x + 8.0, x + 13.0, y + 2.0, y + 7.6, z - 4.0, z + 4.0, c)
        box(b, x + 12.9, x + 13.1, y + 4.6, y + 7.2, z - 3.4, z + 3.4, "#8ac8f0", collide=False)
        on_wall(b, "z-", z - 4.4, x - 2.0, y + 6.4, 12.0, 4.0, "#fff0b8", "parade_kitchen", d=0.14, material="neon")
        box(b, x - 8.6, x + 4.6, y + 4.0, y + 4.4, z - 6.0, z - 4.4, "#c8d0dc", material="metal")
        awning(b, "z-", z - 4.4, x - 2.0, y + 10.4, 13.0, c2, c, reach=3.6)
        on_wall(b, "z-", z - 4.4, x - 2.0, y + 12.0, 18.0, 2.0, c, sign_decal(name, c, "#4a1a3a", 9.0), d=0.4, collide=True)
        for ex in (-8.0, 9.0):
            b.cyl([x + ex, y + 1.3, z - 3.6], [2.6, 0.8, 2.6], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for k in range(2):
            _table(b, x - 6.0 + k * 9.0, z - 13.0, y, c2, 4.4, c, 2)
    b.rig("parade_steam", 88.0, y + 11.6, 233.0, 0.0)
    # ---- the row of little houses nobody wants to queue for
    for k in range(5):
        x = 95.0 + k * 5.6
        box(b, x - 2.5, x + 2.5, y, y + 8.6, 262.0, 267.0, (CYAN, HOT, GOLD, GREEN, PURPLE)[k])
        box(b, x - 2.7, x + 2.7, y + 8.6, y + 9.2, 261.8, 267.2, WHITE)
        on_wall(b, "z-", 262.0, x, y + 4.0, 3.8, 7.2, (CYAN, HOT, GOLD, GREEN, PURPLE)[k], "parade_louvre", d=0.14)
    b.rig("parade_knock", 106.2, y, 261.6, math.pi)
    # the ladders with seats on that children are put up on to see
    for k, (x, z) in enumerate(((-36.0, 202.0), (-26.0, 202.4), (38.0, 218.6), (44.0, 201.0), (-116.0, 222.0), (116.0, 218.0))):
        _ladder(b, x, z, y, (HOT, CYAN, GREEN, GOLD, PURPLE, ORANGE)[k])
    supply_ammo(b, -30.0, y + 12.0, 262.4, "z-")
    barrel_spot(b, -70.0, y, 222.0)
    barrel_spot(b, 70.0, y, 222.0)
    b.rig("parade_claws", 20.0, y + 46.0, 226.0, math.pi, ties_path=[[2.0, y + 1.0, 224.0], [38.0, y + 1.0, 224.0], [6.0, y + 1.0, 236.0], [34.0, y + 1.0, 236.0]])
    for (x, z) in ((2.0, 224.0), (38.0, 224.0), (6.0, 236.0), (34.0, 236.0)):
        box(b, x - 1.4, x + 1.4, y, y + 1.0, z - 1.4, z + 1.4, IRON)


def _ladder(b: Area, x: float, z: float, y: float, c: str) -> None:
    """A parade ladder: a step-ladder with a box seat bolted on the top."""
    for sg in (-1.0, 1.0):
        b.box([x + sg * 1.3, y + 3.0, z - 0.9], [0.3, 6.0, 0.4], c)
        b.box([x + sg * 1.3, y + 3.0, z + 0.9], [0.3, 6.0, 0.4], c)
    for k in range(3):
        b.box([x, y + 1.4 + k * 1.6, z - 0.9], [2.6, 0.3, 0.5], WOOD_LIGHT)
    b.box([x, y + 6.2, z], [3.4, 0.4, 2.6], WOOD_LIGHT)
    b.box([x, y + 7.2, z + 1.1], [3.4, 1.8, 0.3], c)
    for sg in (-1.0, 1.0):
        b.box([x + sg * 1.6, y + 6.9, z], [0.3, 1.0, 2.4], c)


# ------------------------------------------------------------ the puppet yard
LULU = (-206.0, 200.0)


def _puppet_yard(b: Area, s: Surfaces) -> None:
    """THE PUPPET YARD: Big Lulu, thirty-eight feet of her, still up on her
    crane and still waving; the riggers' scaffold beside her, the highest
    place in the quarter that has a stair."""
    y = UP
    steel, red = "#ffb020", "#e03a3a"
    # stairs up from the float yard
    s.reserve(rect(-270.0, -252.0, 98.0, 118.0))
    flight(b, "z", 100.4, 118.0, -268.0, -254.0, 0.0, y, PAVE, fill=0.0, rise=1.2, studs=True)
    for x in (-269.0, -253.0):
        box(b, x - 1.0, x + 1.0, 0.0, y + 2.6, 104.0, 118.0, PAVE_DARK)
        b.box([x, y + 3.4, 116.6], [1.2, 1.6, 1.2], "#ffd890", material="neon")
    # a parapet along the drop, open at the stairs
    for (a, e) in ((-280.0, -270.0), (-252.0, -162.0)):
        box(b, a, e, y, y + 2.4, 118.0, 119.2, PAVE_DARK)
    # ---- the crane
    cx, cz = -206.0, 246.0
    box(b, cx - 9.0, cx + 9.0, y, y + 2.4, cz - 9.0, cz + 9.0, "#8a84a8", studs=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            box(b, cx + sx * 3.2 - 0.6, cx + sx * 3.2 + 0.6, y + 2.4, 66.0, cz + sz * 3.2 - 0.6, cz + sz * 3.2 + 0.6, steel, material="metal")
            box(b, cx + sx * 6.6 - 2.0, cx + sx * 6.6 + 2.0, y + 2.4, y + 6.4, cz + sz * 6.6 - 2.0, cz + sz * 6.6 + 2.0, "#9a94b8")
    for k in range(9):
        yy = y + 6.0 + k * 6.6
        for (px, pz, w, d) in ((cx, cz - 3.2, 5.2, 0.5), (cx, cz + 3.2, 5.2, 0.5), (cx - 3.2, cz, 0.5, 5.2), (cx + 3.2, cz, 0.5, 5.2)):
            b.box([px, yy, pz], [w, 0.5, d], steel)
        sg = 1.0 if k % 2 else -1.0
        b.box([cx, yy + 3.2, cz - 3.2], [0.4, 8.2, 0.4], steel, r=[0.0, 0.0, sg * 0.72], collide=False)
        b.box([cx + 3.2, yy + 3.2, cz], [0.4, 8.2, 0.4], steel, r=[sg * 0.72, 0.0, 0.0], collide=False)
    # the jib, out over the yard; the cab and the weights behind
    box(b, cx - 3.0, cx + 3.0, 60.0, 65.4, cz - 8.4, cz - 3.8, red)
    box(b, cx - 2.6, cx + 2.6, 61.6, 64.4, cz - 8.6, cz - 8.4, "#bfe8ff", collide=False, material="neon")
    box(b, cx - 2.0, cx + 2.0, 66.0, 67.0, 192.0, cz + 24.0, steel, material="metal")
    box(b, cx - 0.5, cx + 0.5, 70.6, 71.4, 206.0, cz + 6.0, steel, material="metal")
    for k in range(9):
        z = 208.0 + k * 5.0
        b.box([cx, 69.0, z], [0.4, 4.6, 0.4], steel, r=[0.6 if k % 2 else -0.6, 0.0, 0.0], collide=False)
    box(b, cx - 2.6, cx + 2.6, 61.0, 66.0, cz + 17.0, cz + 23.0, "#8a84a8")
    # what she stands over: a round of boards, taped off with bunting
    lx, lz = LULU
    for r in ellipse_rects(lx, lz, 16.0, 14.0, 4.0):
        slab(b, r, y + 1.2, 1.2, "#c8783a", studs=True)
    b.rig("parade_lulu", lx, 66.0, lz, math.pi * 0.86, foot=y + 1.2)
    # ---- the scaffold: three decks and a stair in every bay
    x0, x1, z0, z1 = -176.0, -150.0, 188.0, 212.0
    pole, board = "#c8d0dc", "#c8924a"
    decks = (y, y + 10.0, y + 20.0, y + 30.0)
    for x in (x0 + 0.4, (x0 + x1) / 2.0, x1 - 0.4):
        for z in (z0 + 0.4, z1 - 0.4):
            b.box([x, (y + decks[3] + 3.4) / 2.0, z], [0.8, decks[3] + 3.4 - y, 0.8], pole, material="metal")
    for k in range(3):
        lo, hi = decks[k], decks[k + 1]
        east = k % 2 == 0
        sx0, sx1 = (x1 - 8.2, x1 - 0.8) if east else (x0 + 0.8, x0 + 8.2)
        za, zb = (z0 + 1.0, z0 + 16.0) if east else (z1 - 1.0, z1 - 16.0)
        stairs(b, "z", za, zb, sx0, sx1, lo, hi, board, fill=lo, studs=True)
        hole = rect(sx0, sx1, min(za, zb), max(za, zb))
        plate(b, carve(rect(x0, x1, z0, z1), [hole]), hi, 0.8, board, studs=True)
        rail(b, "x", z0 + 0.3, x0, x1, hi, "gold", h=3.0)
        rail(b, "x", z1 - 0.3, x0, x1, hi, "gold", h=3.0)
        rail(b, "z", x0 + 0.3, z0, z1, hi, "gold", h=3.0)
        rail(b, "z", x1 - 0.3, z0, z1, hi, "gold", h=3.0)
        rail(b, "z", (sx0 - 0.3) if east else (sx1 + 0.3), hole[2], hole[3], hi, "gold", h=3.0)
        rail(b, "x", (za - 0.3) if za < zb else (za + 0.3), sx0, sx1, hi, "gold", h=3.0, pitch=6.0)
        for zz, side in ((z0, "z-"), (z1, "z+")):
            for j in range(2):
                b.box([x0 + 6.5 + j * 13.0, (lo + hi) / 2.0, zz + (0.4 if side == "z-" else -0.4)], [0.3, 16.0, 0.3], pole,
                      r=[0.0, 0.0, 0.94 if (j + k) % 2 else -0.94], collide=False)
    for k in range(2):
        on_wall(b, "x+", x1, (z0 + z1) / 2.0, decks[k + 1] + 6.0, 16.0, 5.0, (HOT, GOLD)[k], sign_decal(("BIG LULU", "WAVE BACK")[k], (HOT, GOLD)[k], WHITE if k == 0 else PURPLE_DARK, 3.2), d=0.3, base=-0.2, collide=True)
    supply_ammo(b, x0 + 4.4, decks[3], z0 + 3.0, "x+")
    # ---- spare parts: a hand, a shoe you could sleep in, a wig on a drum
    hx, hz, sk = -242.0, 226.0, "#ffd8b8"
    box(b, hx - 5.0, hx + 5.0, y, y + 3.4, hz - 5.0, hz + 5.0, sk, studs=True)
    for k in range(4):
        box(b, hx - 4.9 + k * 2.5, hx - 2.7 + k * 2.5, y, y + 2.4, hz + 5.0, hz + 11.0 - abs(k - 1.4) * 1.3, sk)
        box(b, hx - 4.6 + k * 2.5, hx - 3.0 + k * 2.5, y + 2.4, y + 2.56, hz + 8.6 - abs(k - 1.4) * 1.3, hz + 10.7 - abs(k - 1.4) * 1.3, HOT)
    box(b, hx + 5.0, hx + 8.4, y, y + 2.6, hz - 3.0, hz + 2.6, sk)
    sx, sz = -244.0, 178.0
    box(b, sx - 7.0, sx + 7.0, y, y + 2.0, sz - 4.0, sz + 4.0, RED)
    box(b, sx + 1.0, sx + 7.0, y + 2.0, y + 7.0, sz - 3.6, sz + 3.6, RED)
    box(b, sx - 6.6, sx + 1.0, y + 2.0, y + 4.4, sz - 3.6, sz + 3.6, RED, studs=True)
    box(b, sx + 4.0, sx + 7.2, y, y + 2.4, sz - 4.2, sz + 4.2, BLACK)
    b.add("bowloop", [sx - 4.0, y + 5.6, sz], [2.0, 2.4, 5.4], WHITE, collide=False)
    # ---- the wardrobe trailer: you can go in
    t = rect(-262.0, -232.0, 134.0, 146.0)
    box(b, t[0] + 1.0, t[1] - 1.0, y, y + 1.2, t[2] + 1.0, t[3] - 1.0, BLACK)
    slab(b, t, y + 1.8, 0.6, "#c89ae0", studs=True)
    _walls(b, t, y + 1.8, y + 11.4, PURPLE, {"z+": [(-256.0, -249.0, y, y + 10.2), (-245.0, -235.0, y + 5.0, y + 9.0)], "x+": [(136.6, 143.4, y, y + 10.2)]}, t=0.8)
    slab(b, rect(t[0] - 0.6, t[1] + 0.6, t[2] - 0.6, t[3] + 0.6), y + 12.2, 0.8, GOLD, studs=True)
    box(b, -256.0, -249.0, y, y + 0.9, 146.0, 148.4, PLANK)
    box(b, -232.0, -229.6, y, y + 0.9, 136.6, 143.4, PLANK)
    box(b, -255.4, -233.0, y + 8.0, y + 8.3, 135.6, 135.9, "#c8d0dc", material="metal")
    for k in range(8):
        box(b, -255.0 + k * 2.7, -253.2 + k * 2.7, y + 3.2, y + 8.0, 135.0, 136.6, (HOT, GOLD, CYAN, GREEN, WHITE, RED, PURPLE, ORANGE)[k])
    strip_light(b, -247.0, 140.0, y + 11.4, 22.0, "x", "#ffe8c0")
    supply_med(b, -258.6, y + 1.8, 136.2, "z+")
    # drums of rope, crates, floodlights on her
    for (x, z) in ((-226.0, 180.0), (-184.0, 176.0), (-138.0, 186.0)):
        b.cyl([x, y + 2.4, z], [6.0, 3.6, 6.0], "#d8b078", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for dz in (-2.0, 2.0):
            b.cyl([x, y + 2.8, z + dz], [7.6, 0.6, 7.6], WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([x, y + 2.8, z], [6.0, 5.6, 4.6], WOOD_DARK, alpha=0.0)
    for (x, z, c) in ((-190.0, 154.0, GREEN), (-184.4, 155.0, HOT), (-134.0, 220.0, PURPLE), (-134.0, 226.0, GOLD), (-268.0, 262.0, CYAN)):
        crate(b, x, y, z, 5.0, c)
    crate(b, -134.0, y + 5.0, 222.6, 4.0, PLANK)
    for (x, z) in ((-184.0, 224.0), (-228.0, 206.0), (-190.0, 184.0)):
        b.box([x, y + 1.0, z], [2.6, 2.0, 2.6], IRON)
        b.box([x, y + 2.7, z], [3.0, 1.4, 2.0], "#fff0c0", material="neon")
        glow(b, x, y, z, 16.0, "amber")
    barrel_spot(b, -222.0, y, 160.0)


# --------------------------------------------------------- St. Odile's Rest
CHAPEL = rect(178.0, 206.0, 187.4, 250.0)


def _tomb(b: Area, x: float, z: float, y: float, kind: int, face: str, c: str, text: str = "") -> None:
    """One of the little white houses: a plinth, a door of marble, a gable or
    a flat roof to stand on; candles and beads on the step."""
    w, d = 5.5, 5.0
    h = (9.0, 8.0, 11.0, 9.0)[kind % 4]
    box(b, x - w, x + w, y, y + 1.2, z - d, z + d, "#cfc6e8")
    box(b, x - w + 0.7, x + w - 0.7, y + 1.2, y + h, z - d + 0.7, z + d - 0.7, c)
    box(b, x - w + 0.1, x + w - 0.1, y + h, y + h + 0.8, z - d + 0.1, z + d - 0.1, "#ffffff", studs=kind % 4 in (1, 3))
    along = face[0] == "z"
    at = {"z-": z - d + 0.7, "z+": z + d - 0.7, "x-": x - w + 0.7, "x+": x + w - 0.7}[face]
    u = x if along else z
    on_wall(b, face, at, u, y + 4.4, 4.4, 5.6, "#ffffff", sign_decal(text, "#f4f0ff", "#5a4a8a", 0.8) if text else "parade_tomb", d=0.16)
    if kind % 4 == 0:
        for k in range(2):
            i = 1.5 + k * 1.7
            if along:
                box(b, x - w + i, x + w - i, y + h + 0.8 + k * 1.2, y + h + 2.0 + k * 1.2, z - d + 0.3, z + d - 0.3, c)
            else:
                box(b, x - w + 0.3, x + w - 0.3, y + h + 0.8 + k * 1.2, y + h + 2.0 + k * 1.2, z - d + i, z + d - i, c)
    elif kind % 4 == 2:
        b.box([x, y + h + 2.2, z], [1.0, 2.8, 1.0], "#ffffff")
        b.box([x, y + h + 2.6, z], [2.6, 0.8, 0.8] if along else [0.8, 0.8, 2.6], "#ffffff")


def _cemetery(b: Area, s: Surfaces) -> None:
    """ST. ODILE'S REST: narrow streets of tombs like a town of very small
    houses, with the chapel in the middle of it and a stair in the chapel
    down to the arcades.  Its own have joined the second line."""
    y = UP
    wall_c = "#e8def8"
    # the wall, the gate from Upper Street, the stair down to the confetti
    for (a, e) in ((176.0, 197.0), (213.0, 280.0)):
        box(b, 122.0, 123.6, y, y + 6.0, a, e, wall_c)
        box(b, 121.7, 123.9, y + 6.0, y + 6.7, a, e, "#ffffff")
    for z in (195.8, 214.2):
        box(b, 121.0, 124.6, y, y + 13.0, z - 1.8, z + 1.8, wall_c)
        b.box([122.8, y + 13.8, z], [2.4, 1.6, 2.4], "#ffd890", material="neon")
    box(b, 121.8, 123.8, y + 11.0, y + 13.4, 197.6, 212.4, IRON_HI)
    on_wall(b, "x-", 121.8, 205.0, y + 12.2, 14.4, 2.0, IRON, sign_decal("ST. ODILE'S REST", IRON, "#ffe8b0", 7.2), d=0.14)
    s.reserve(rect(238.0, 258.0, 98.0, 118.0))
    for (a, e) in ((172.0, 240.0), (256.0, 280.0)):
        box(b, a, e, y, y + 3.0, 118.0, 119.4, wall_c)
    box(b, 122.0, 172.0, y, y + 3.0, 118.0, 119.4, wall_c)
    flight(b, "z", 100.4, 118.0, 241.0, 255.0, 0.0, y, PAVE, fill=0.0, rise=1.2, studs=True)
    for x in (240.0, 256.0):
        box(b, x - 1.0, x + 1.0, 0.0, y + 2.6, 104.0, 118.0, PAVE_DARK)
        b.box([x, y + 3.4, 116.6], [1.2, 1.6, 1.2], "#ffd890", material="neon")
    # the streets: shell paths between the plots
    for (r) in (rect(124.0, 180.0, 199.0, 211.0), rect(141.6, 149.6, 121.0, 278.0), rect(230.6, 238.4, 121.0, 278.0),
                rect(149.6, 230.6, 138.0, 146.0), rect(149.6, 230.6, 174.0, 182.0), rect(206.0, 230.6, 212.0, 220.0), rect(149.6, 230.6, 252.0, 260.0)):
        cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
        w, d = r[1] - r[0], r[3] - r[2]
        n = max(1, int(round(max(w, d) / 26.0)))
        for k in range(n):
            if w > d:
                flat(b, r[0] + w * (k + 0.5) / n, y, cz, w / n - 0.1, d, "parade_shell")
            else:
                flat(b, cx, y, r[2] + d * (k + 0.5) / n, w, d / n - 0.1, "parade_shell")
    # ---- the plots
    tones = ("#fff8ff", "#ffe8f4", "#e8f4ff", "#fff4dc", "#efe6ff")
    said = {0: "BRB", 3: "SHH", 6: "TOLD YOU I WAS ILL", 10: "GONE TO THE PARADE", 16: "OCCUPIED"}
    n = 0
    for x in (132.0, 155.4, 174.0, 206.0, 224.6, 245.0, 264.0):
        for z in (130.0, 154.0, 166.0, 190.0, 222.0, 240.0, 266.0):
            if 170.0 < x < 210.0 and 180.0 < z < 256.0:
                continue
            if x > 210.0 and x < 230.0 and 205.0 < z < 230.0 or x < 160.0 and 196.0 < z < 214.0:
                continue
            kind = (n * 5 + int(z)) % 4
            face = ("z-", "x-", "z+", "x+")[(n + int(x)) % 4]
            _tomb(b, x, z, y, kind, face, tones[n % 5], said.get(n, ""))
            if n % 2 == 0:
                fx, fz = {"z-": (0.0, -5.6), "z+": (0.0, 5.6), "x-": (-6.1, 0.0), "x+": (6.1, 0.0)}[face]
                for k in range(2):
                    dx, dz = (1.6 * (k * 2 - 1), 0.0) if face[0] == "z" else (0.0, 1.6 * (k * 2 - 1))
                    b.box([x + fx + dx, y + 0.5, z + fz + dz], [0.5, 1.0, 0.5], WHITE, collide=False)
                    KEEP.flames.append([x + fx + dx, y + 1.0, z + fz + dz, 0.34])
            n += 1
    # the long wall of vaults along the back
    for k in range(5):
        x = 130.0 + k * 30.0
        box(b, x, x + 28.0, y, y + 9.0, 274.6, 279.6, wall_c, studs=True)
        for j in range(3):
            on_wall(b, "z-", 274.6, x + 4.8 + j * 9.2, y + 4.6, 8.8, 8.0, "#ffffff", "parade_vaults", d=0.14)
    # the saint, in a party hat, with half the beads in the city on her
    ax, az = 218.0, 206.0
    box(b, ax - 4.0, ax + 4.0, y, y + 2.0, az - 4.0, az + 4.0, "#cfc6e8", studs=True)
    box(b, ax - 2.6, ax + 2.6, y + 2.0, y + 6.0, az - 2.6, az + 2.6, wall_c)
    b.rig("parade_saint", ax, y + 6.0, az, -math.pi / 2.0)
    # ---- the chapel
    x0, x1, z0, z1 = CHAPEL
    c, trim = "#8a6ae0", "#fff4ff"
    s.reserve(CHAPEL)
    top = y + 20.0
    plate(b, carve(inset(CHAPEL), [CHAPEL_SHAFT]), y + 0.4, 0.4, "#d8c8f0", studs=True)
    glassy = [(196.0, 202.0, y + 5.0, y + 15.0), (208.0, 214.0, y + 5.0, y + 15.0), (220.0, 226.0, y + 5.0, y + 15.0), (232.0, 238.0, y + 5.0, y + 15.0)]
    _walls(b, CHAPEL, y, top, c, {"z-": [(187.0, 197.0, y - 1.0, y + 11.0)], "z+": [(187.0, 197.0, y - 1.0, y + 11.0)],
                                  "x-": [(241.4, 248.0, y - 1.0, y + 10.0)], "x+": [(241.4, 248.0, y - 1.0, y + 10.0)]})
    for sg, side, at in ((-1.0, "x-", x0), (1.0, "x+", x1)):
        for k, (a, e, lo, hi) in enumerate(glassy):
            on_wall(b, side, at, (a + e) / 2.0, (lo + hi) / 2.0, 7.0, 11.0, trim, d=0.1)
            on_wall(b, side, at, (a + e) / 2.0, (lo + hi) / 2.0, 6.0, 10.0, "#ffffff", "parade_stained%d" % (k % 3 + 1), d=0.17, material="neon")
            inner = "x+" if sg < 0 else "x-"
            on_wall(b, inner, at - sg * 1.6, (a + e) / 2.0, (lo + hi) / 2.0, 6.0, 10.0, "#ffffff", "parade_stained%d" % (k % 3 + 1), d=0.14, material="neon")
        _dress(b, side, at, [(241.4, 248.0, y, y + 10.0)], trim, foot=y)
    _dress(b, "z-", z0, [(187.0, 197.0, y, y + 11.0)], trim, foot=y)
    _dress(b, "z+", z1, [(187.0, 197.0, y, y + 11.0)], trim, foot=y)
    for k in range(6):
        i = 0.0 + k * 1.9
        box(b, x0 - 1.0 + i, x1 + 1.0 - i, top + k * 1.7, top + (k + 1) * 1.7, z0 - 0.4, z1 + 0.4, ("#4a3a9a", "#5a4ab0")[k % 2], studs=True)
    # the tower, and the bell in it
    tx0, tx1, tz0, tz1 = 185.0, 199.0, z0 - 5.0, z0
    for (a, e) in ((185.0, 187.0), (197.0, 199.0)):
        box(b, a, e, y, y + 34.0, tz0, tz1, c)
    box(b, 187.0, 197.0, y + 12.4, y + 34.0, tz0, tz1, c)
    on_wall(b, "z-", tz0, 192.0, y + 18.0, 6.4, 6.4, "#fff0c0", "parade_rose", d=0.2, material="neon")
    for (dx, dz) in ((-6.0, -1.5), (6.0, -1.5), (-6.0, 9.0), (6.0, 9.0)):
        b.box([192.0 + dx, y + 38.8, tz0 + 2.0 + dz], [1.6, 8.8, 1.6], trim)
    box(b, tx0, tx1, y + 34.0, y + 34.4, tz0, tz1 + 7.0, trim)
    box(b, tx0 - 0.6, tx1 + 0.6, y + 43.2, y + 44.4, tz0 - 0.6, tz1 + 7.6, trim)
    b.cone([192.0, y + 52.0, z0 + 1.0], [14.0, 15.6, 14.0], "#4a3a9a", collide=False)
    b.box([192.0, y + 61.6, z0 + 1.0], [0.7, 4.4, 0.7], GOLD, collide=False)
    b.box([192.0, y + 62.0, z0 + 1.0], [2.8, 0.7, 0.7], GOLD, collide=False)
    box(b, 188.0, 196.0, y + 20.2 + 10.0, y + 34.0, z0, z0 + 7.0, c)
    b.rig("parade_bell", 192.0, y + 42.6, z0 + 1.0, 0.0)
    sx0, sx1, sz0, sz1 = CHAPEL_SHAFT
    rail(b, "z", sx0 - 0.3, sz0, sz1, y + 0.4, "gold", h=3.0)
    rail(b, "z", sx1 + 0.3, sz0, sz1, y + 0.4, "gold", h=3.0)
    rail(b, "x", sz0 - 0.3, sx0, sx1, y + 0.4, "gold", h=3.0, pitch=8.0)
    for z in (200.0, 214.0, 228.0, 242.0):
        # (candles on brackets: the aisles are only just wide enough to run in)
        for x, sg in ((x0 + 1.6, 1.0), (x1 - 1.6, -1.0)):
            b.box([x + sg * 0.35, y + 6.0, z + 3.6], [0.7, 0.5, 0.7], GOLD)
            b.box([x + sg * 0.16, y + 5.4, z + 3.6], [0.3, 1.8, 1.2], GOLD)
            KEEP.flames.append([x + sg * 0.35, y + 6.3, z + 3.6, 0.8])
    for z in (202.0, 218.0, 234.0):
        _chandelier(b, 192.0, z, top, y + 14.6, 2.6)
    supply_ammo(b, 203.0, y, z0 - 2.7, "z-")
    supply_med(b, 181.0, y, z0 - 1.9, "z-")
    barrel_spot(b, 146.0, y, 232.0)
    # the ones who got up for it: a second line, going round and round
    b.rig("parade_ghosts", 190.0, y, 160.0, 0.0, route_path=[[145.6, y, 142.0], [234.5, y, 142.0], [234.5, y, 178.0], [145.6, y, 178.0]])


# =============================================================== the float yard
def _yard(b: Area, s: Surfaces) -> None:
    """THE FLOAT YARD: behind the den, where floats come from and go back to:
    the drying racks of heads, the gantry, the tractors, the wreck of 1987,
    and one under a sheet that nobody is to look at."""
    # the yard's floor: painted outlines where each float is parked
    for z in (-100.0, -84.0, 24.0, 42.0):
        for dz in (-6.4, 6.4):
            box(b, -272.0, -234.0, 0.0, 0.08, z + dz - 0.3, z + dz + 0.3, "#ffd23a", collide=False)
    # ---- NEXT YEAR: whatever it is, it is under a sheet, and it is breathing
    cx, cz = -254.0, -44.0
    sheet, fold = "#e8e4ff", "#cfc8f0"
    box(b, cx - 11.0, cx + 11.0, 0.0, 3.4, cz - 26.0, cz + 26.0, "#5a4a9a", studs=True)
    tiers = ((10.6, -25.4, 17.0, 3.4, 9.0), (9.4, -24.0, 12.0, 9.0, 13.4), (7.6, -21.0, 4.0, 13.4, 17.6), (5.0, -17.0, -5.0, 17.6, 21.6))
    for k, (w, za, zb, y0, y1) in enumerate(tiers):
        box(b, cx - w, cx + w, y0, y1, cz + za, cz + zb, (sheet, fold)[k % 2], studs=k > 1)
        for sg in (-1.0, 1.0):
            on_wall(b, "x+" if sg > 0 else "x-", cx + sg * w, cz + (za + zb) / 2.0, (y0 + y1) / 2.0, zb - za - 0.2, y1 - y0 - 0.1, (sheet, fold)[k % 2], "parade_drape", d=0.15)
    box(b, cx - 11.3, cx + 11.3, 8.0, 8.6, cz - 25.8, cz + 17.4, "#c89a62")
    # the corner somebody has lifted: a green snout, a gold horn, one eye
    for sg in (-1.0, 1.0):
        b.box([cx + sg * 5.4, 6.4, cz + 17.6], [4.4, 7.2, 0.4], sheet, r=[-0.34, 0.0, sg * 0.24], collide=False)
    sign(b, "x+", cx + 11.0, cz - 4.0, 5.6, 26.0, 4.4, "NEXT YEAR", "#ffd23a", "#4a1c8c", d=0.3)
    sign(b, "x+", cx + 11.0, cz + 14.0, 2.6, 7.6, 1.5, "NO PEEKING", RED, WHITE, d=0.4)
    b.rig("parade_nextyear", cx, 3.4, cz + 17.2, 0.0)
    # ---- heads on poles, drying: they turn to see who it is
    heads = []
    for i in range(3):
        for j in range(4):
            heads.append([-268.0 + i * 11.0, 0.0, 62.0 + j * 12.0])
    for (x, _y, z) in heads:
        b.box([x, 0.5, z], [3.0, 1.0, 3.0], IRON)
        b.cyl([x, 4.6, z], [0.8, 7.2, 0.8], WOOD_LIGHT)
        b.box([x, 10.4, z], [4.0, 4.6, 4.0], WHITE, alpha=0.0)
    b.rig("parade_heads", -257.0, 8.0, 80.0, 0.0, points=heads)
    # ---- the gantry, with the winch and a fish's head on the hook
    steel = "#ffb020"
    for x in (-276.0, -236.0):
        for z in (4.0, 16.0):
            box(b, x - 1.0, x + 1.0, 0.0, 15.0, z - 1.0, z + 1.0, steel, material="metal")
        box(b, x - 1.0, x + 1.0, 12.0, 13.0, 5.0, 15.0, steel, material="metal")
    slab(b, rect(-277.4, -234.6, 2.6, 17.4), 16.0, 1.0, "#8a93a8", studs=True)
    rail(b, "x", 2.9, -277.4, -234.6, 16.0, "gold", h=3.0)
    rail(b, "x", 17.1, -277.4, -234.6, 16.0, "gold", gaps=[(-243.0, -235.2)], h=3.0)
    rail(b, "z", -277.1, 2.6, 17.4, 16.0, "gold", h=3.0)
    rail(b, "z", -234.9, 2.6, 17.4, 16.0, "gold", h=3.0)
    stairs(b, "z", 41.4, 17.4, -243.0, -235.4, 0.0, 16.0, "#8a93a8", fill=0.0)
    b.rig("parade_hook", -258.0, 15.0, 10.0, 0.0)
    # ---- the tractors, and the wreck of 1987 with grass growing through it
    for k, (x, z, c) in enumerate(((-236.0, -100.0, GREEN), (-248.0, -84.0, RED), (-240.0, 50.0, "#3a7ac0"))):
        box(b, x - 5.0, x + 3.0, 1.8, 4.6, z - 2.0, z + 2.0, c)
        box(b, x + 0.6, x + 4.4, 1.6, 5.2, z - 2.6, z + 2.6, c)
        box(b, x + 1.0, x + 4.0, 5.2, 5.9, z - 2.2, z + 2.2, BLACK)
        b.cyl([x - 4.0, 5.8, z], [0.5, 2.6, 0.5], IRON)
        for sg in (-1.0, 1.0):
            b.cyl([x + 2.4, 2.4, z + sg * 3.0], [4.8, 1.2, 4.8], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x + 2.4, 2.4, z + sg * 3.62], [2.2, 0.1, 2.2], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x - 3.8, 1.3, z + sg * 2.4], [2.6, 0.9, 2.6], BLACK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    wx, wz = -262.0, -98.0
    box(b, wx - 8.0, wx + 8.0, 0.0, 3.0, wz - 8.0, wz + 8.0, "#8a7a6a", studs=True)
    box(b, wx - 6.0, wx + 2.0, 3.0, 5.0, wz - 6.0, wz + 4.0, "#a08a78", studs=True)
    box(b, wx - 5.0, wx - 1.0, 5.0, 11.0, wz - 3.0, wz + 1.0, "#b89a88")
    b.box([wx - 3.0, 12.4, wz - 1.0], [5.0, 4.0, 5.0], "#c8b0a0", r=[0.2, 0.4, 0.24], collide=False)
    on_wall(b, "x+", wx + 8.0, wz, 1.6, 13.0, 2.0, "#8a7a6a", sign_decal("1987  WE DO NOT TALK ABOUT IT", "#8a7a6a", "#fff0d8", 6.5), d=0.14)
    for k in range(5):
        b.box([wx + 4.0 + (k % 2) * 2.0, 3.9, wz - 5.0 + k * 2.4], [0.3, 1.8, 1.4], LEAF_HI, r=[0.0, 0.7 * k, 0.1], collide=False)
    # ---- sacks of beads on pallets, scrap, a pallet of glitter that burst
    for k, (x, z, c) in enumerate(((-232.0, -66.0, PURPLE), (-232.0, -58.0, GREEN), (-232.4, -30.0, GOLD), (-274.0, 40.0, HOT), (-274.0, 48.0, CYAN))):
        box(b, x - 2.8, x + 2.8, 0.0, 0.8, z - 2.8, z + 2.8, WOOD_LIGHT)
        for j in range(3):
            box(b, x - 2.6, x + 2.6, 0.8 + j * 1.3, 2.0 + j * 1.3, z - 2.4 + (j % 2) * 0.3, z + 2.4, (c, WHITE)[j % 2], studs=j == 2)
    flat(b, -262.0, 0.0, 30.0, 18.0, 16.0, "parade_litter1")
    flat(b, -240.0, 0.0, -110.0, 16.0, 14.0, "parade_litter2")
    barrel_spot(b, -270.0, 0.0, 26.0)
    for (x, z) in ((-228.6, -14.0), (-228.6, 14.0), (-276.0, -76.0), (-230.0, 108.0), (-230.0, -112.0)):
        lamp(b, x, z, 0.0, 12.0, "amber")


# ================================================================ the arcades
# the vaults: (area, the way it runs); the canal down the middle of each
CEIL = -8.0
VAULTS = {
    "a": rect(-170.0, -56.0, 19.0, 45.0), "r": rect(-56.0, 56.0, -45.0, 45.0), "n": rect(18.0, 44.0, 45.0, 154.0),
    "c": rect(18.0, 206.0, 154.0, 180.0), "h": rect(179.0, 205.0, 180.0, 196.0), "e": rect(56.0, 227.0, -34.0, -8.0),
    "s": rect(201.0, 227.0, -116.0, -34.0), "p": rect(196.0, 232.0, -146.0, -116.0)}
CANALS = [rect(-154.0, -112.0, 26.5, 37.5), rect(-104.0, -62.0, 26.5, 37.5), rect(25.5, 36.5, 51.0, 92.0), rect(25.5, 36.5, 100.0, 148.0),
          rect(50.0, 64.0, 161.5, 172.5), rect(76.0, 120.0, 161.5, 172.5), rect(128.0, 176.0, 161.5, 172.5),
          rect(62.0, 124.0, -26.5, -15.5), rect(132.0, 195.0, -26.5, -15.5), rect(208.5, 219.5, -72.0, -40.0), rect(208.5, 219.5, -110.0, -80.0)]
POOL = rect(-34.0, 34.0, -14.0, 14.0)
BRICK_L = "#d8806a"


def _arcades(b: Area) -> None:
    """THE STORM ARCADES: built to carry the floods off the old quarter, and
    everything the floods have carried off since is still down here -- a
    century of lost parade, lit up, going gently round."""
    floor = UNDER
    pave, vault, rib = "#a890c0", "#8a4a5a", "#e8b088"
    # ---- floors, canals, water
    for key, r in VAULTS.items():
        cut = [c for c in CANALS + [POOL] if c[0] >= r[0] - 0.1 and c[1] <= r[1] + 0.1 and c[2] >= r[2] - 0.1 and c[3] <= r[3] + 0.1]
        plate(b, carve(r, cut), floor, 2.6, pave, studs=True)
        if key != "p":
            plate(b, carve(r, [SQ_SHAFT_A, SQ_SHAFT_B]), CEIL + 0.9, 0.9, vault)
    for r in CANALS + [POOL]:
        slab(b, r, floor - 1.7, 0.9, "#3a5a9a", studs=True)
        b.box([(r[0] + r[1]) / 2.0, floor - 0.75, (r[2] + r[3]) / 2.0], [r[1] - r[0], 0.3, r[3] - r[2]], "#2ab0e0", collide=False, material="glass", alpha=0.55)
        for (x0, x1, z0, z1) in ((r[0] - 0.6, r[1] + 0.6, r[2] - 0.6, r[2]), (r[0] - 0.6, r[1] + 0.6, r[3], r[3] + 0.6),
                                 (r[0] - 0.6, r[0], r[2], r[3]), (r[1], r[1] + 0.6, r[2], r[3])):
            box(b, x0, x1, floor, floor + 0.14, z0, z1, "#4ae0ff", collide=False, material="neon")
    # ---- the walls: brick, printed with its courses, with the openings
    t = 1.6

    def w(axis: str, at: float, out: float, lo: float, hi: float, holes=()):
        """A wall standing outside a vault's edge ``at``."""
        holed_wall(b, axis, at + out * t / 2.0, t, lo, hi, floor - 2.6, CEIL, BRICK_L, [(a, e, floor - 3.0, h) for a, e, h in holes])
        side = {("x", 1.0): "z-", ("x", -1.0): "z+", ("z", 1.0): "x-", ("z", -1.0): "x+"}[(axis, out)]
        cuts = [(lo, lo)] + sorted((a, e) for a, e, _h in holes) + [(hi, hi)]
        for (_a, a), (e, _e) in zip(cuts, cuts[1:]):
            if e - a < 1.0:
                continue
            n = max(1, int(round((e - a) / 18.0)))
            step = (e - a) / n
            for k in range(n):
                on_wall(b, side, at, a + step * (k + 0.5), (floor + CEIL) / 2.0, step - 0.02, CEIL - floor, BRICK_L, "parade_brick", d=0.12)
    w("x", 45.0, 1.0, -170.0, -56.0)
    w("x", 19.0, -1.0, -170.0, -57.6)
    w("z", -170.0, -1.0, 17.4, 46.6, [(28.0, 36.0, CEIL)])
    w("z", -56.0, -1.0, -45.0, 19.0)
    w("x", 45.0, 1.0, -56.0, 18.0)
    w("x", 45.0, 1.0, 44.0, 57.6)
    w("x", -45.0, -1.0, -57.6, 57.6)
    w("z", 56.0, 1.0, -8.0, 45.0)
    w("z", 56.0, 1.0, -45.0, -34.0)
    w("z", 18.0, -1.0, 46.6, 181.6)
    w("z", 44.0, 1.0, 46.6, 152.4)
    w("x", 154.0, -1.0, 44.0, 207.6, [(66.0, 74.0, CEIL)])
    w("x", 180.0, 1.0, 18.0, 179.0)
    w("z", 206.0, 1.0, 154.0, 181.6)
    w("z", 179.0, -1.0, 181.6, 197.6)
    w("z", 205.0, 1.0, 181.6, 197.6)
    w("x", 196.0, 1.0, 179.0, 205.0, [(188.0, 196.0, CEIL)])
    w("x", -8.0, 1.0, 57.6, 228.6)
    w("x", -34.0, -1.0, 57.6, 201.0)
    w("z", 227.0, 1.0, -114.4, -8.0)
    w("z", 201.0, -1.0, -114.4, -35.6)
    # ---- the ribs: a pier each side, a haunch, and the arch over
    def ribs(axis: str, a: float, z: float, places: Sequence[float]) -> None:
        for k, u in enumerate(places):
            for sg in (-1.0, 1.0):
                p = (lambda o0, o1: (min(z + sg * o0, z + sg * o1), max(z + sg * o0, z + sg * o1)))
                for (o0, o1, y0, y1) in ((11.8, 13.0, floor, CEIL), (9.6, 11.8, CEIL - 3.0, CEIL), (6.6, 9.6, CEIL - 1.6, CEIL)):
                    lo, hi = p(o0, o1)
                    if axis == "x":
                        box(b, u - 1.2, u + 1.2, y0, y1, lo, hi, rib)
                    else:
                        box(b, lo, hi, y0, y1, u - 1.2, u + 1.2, rib)
                q = z + sg * 11.0
                x, zz = (u, q) if axis == "x" else (q, u)
                b.box([x, CEIL - 3.9, zz], [1.4, 1.8, 1.4], ("#ffd890", "#ff9ad0", "#9af0ff", "#b8ffb0")[(k + (sg > 0)) % 4], material="neon", collide=False)
            if axis == "x":
                box(b, u - 1.2, u + 1.2, CEIL - 0.8, CEIL, z - 6.6, z + 6.6, rib)
            else:
                box(b, z - 6.6, z + 6.6, CEIL - 0.8, CEIL, u - 1.2, u + 1.2, rib)
    ribs("x", 0.0, 32.0, [-160.0, -141.0, -122.0, -94.0, -75.0])
    ribs("z", 0.0, 31.0, [56.0, 74.0, 90.0, 108.0, 126.0, 144.0])
    ribs("x", 0.0, 167.0, [50.0, 82.0, 101.0, 118.0, 138.0, 157.0])
    ribs("x", 0.0, -21.0, [66.0, 85.0, 104.0, 122.0, 140.0, 160.0, 180.0])
    ribs("z", 0.0, 214.0, [-48.0, -66.0, -86.0, -104.0])
    # ---- lost lights: strings of them, caught along the walls
    y = CEIL - 2.0
    for (p, q, pal) in (([-168.0, y, 20.0], [-58.0, y, 20.0], "party"), ([-168.0, y, 44.0], [-58.0, y, 44.0], "krewe"),
                        ([19.0, y, 47.0], [19.0, y, 152.0], "jazz"), ([43.0, y, 47.0], [43.0, y, 152.0], "party"),
                        ([46.0, y, 155.0], [186.0, y, 155.0], "gold"), ([20.0, y, 179.0], [178.0, y, 179.0], "sea"),
                        ([58.0, y, -33.0], [200.0, y, -33.0], "party"), ([58.0, y, -9.0], [226.0, y, -9.0], "swamp"),
                        ([202.0, y, -36.0], [202.0, y, -114.0], "fire"), ([226.0, y, -36.0], [226.0, y, -114.0], "krewe")):
        n = max(1, int(round(math.dist(p, q) / 19.0)))
        pts = []
        for k in range(n):
            a = [p[i] + (q[i] - p[i]) * k / n for i in range(3)]
            e = [p[i] + (q[i] - p[i]) * (k + 1) / n for i in range(3)]
            pts += _sag(a, e, 1.3, 4)[: 4 if k < n - 1 else 5]
        half = len(pts) // 2
        KEEP.runs.append((pts[:half + 1], pal, 2.2, 0.55))
        KEEP.runs.append((pts[half:], pal, 2.2, 0.55))
    # ---- the shafts: lined, with the stairs in them
    def shaft(r: Rect, sides: Sequence[str], mouth: str) -> None:
        """Brick down the sides of a stairwell, as far as the vault's own wall
        on the side (``mouth``) it comes out through."""
        x0, x1, z0, z1 = r
        cut = {k: (1.6 if k == mouth else -1.2) for k in ("x-", "x+", "z-", "z+")}
        for sd in sides:
            bx = {"x-": (x0 - 1.2, x0, z0 + cut["z-"], z1 - cut["z+"]), "x+": (x1, x1 + 1.2, z0 + cut["z-"], z1 - cut["z+"]),
                  "z-": (x0 + max(0.0, cut["x-"]), x1 - max(0.0, cut["x+"]), z0 - 1.2, z0), "z+": (x0 + max(0.0, cut["x-"]), x1 - max(0.0, cut["x+"]), z1, z1 + 1.2)}[sd]
            box(b, bx[0], bx[1], floor - 2.7, -6.0, bx[2], bx[3], BRICK_L)
    shaft(DEN_SHAFT, ("x-", "z-", "z+"), "x+")
    stairs(b, "x", -206.0, -170.0, 28.0, 36.0, WALK, floor, "#c8a0b0", fill=floor - 2.5, studs=True)
    shaft(CLUB_SHAFT, ("x-", "x+", "z-"), "z+")
    stairs(b, "z", 118.0, 154.0, 66.0, 74.0, WALK, floor, "#c8a0b0", fill=floor - 2.5, studs=True)
    shaft(CHAPEL_SHAFT, ("x-", "x+", "z+"), "z-")
    stairs(b, "z", 240.0, 196.0, 188.0, 196.0, UP + 0.4, floor, "#c8a0b0", fill=floor - 2.5, studs=True)
    shaft(PUMP_SHAFT, ("x-", "x+", "z-"), "")
    holed_wall(b, "x", -115.5, 1.2, 196.0, 232.0, floor - 2.6, -6.0, BRICK_L, [(201.0, 227.0, floor - 3.0, CEIL + 0.06)])
    stairs(b, "x", 196.0, 232.0, -146.0, -140.0, WALK, floor, "#c8a0b0", fill=floor - 2.5, studs=True)
    stairs(b, "x", -46.0, -18.0, 19.0, 27.0, PIT_Y, floor, "#c8a0b0", fill=floor - 0.2, studs=True)
    stairs(b, "x", 46.0, 18.0, -27.0, -19.0, PIT_Y, floor, "#c8a0b0", fill=floor - 0.2, studs=True)
    for (r, sides) in ((SQ_SHAFT_A, ("x-", "z-", "z+")), (SQ_SHAFT_B, ("x+", "z-", "z+"))):
        # (what shows of the slab the dance floor is on)
        x0, x1, z0, z1 = r
        for sd in sides:
            bx = {"x-": (x0 - 0.8, x0 + 0.06, z0 - 0.8, z1 + 0.8), "x+": (x1 - 0.06, x1 + 0.8, z0 - 0.8, z1 + 0.8),
                  "z-": (x0, x1, z0 - 0.8, z0 + 0.06), "z+": (x0, x1, z1 - 0.06, z1 + 0.8)}[sd]
            box(b, bx[0], bx[1], CEIL - 0.1, -7.0, bx[2], bx[3], BRICK_L)
    # rails round the two holes in the dance floor
    rail(b, "x", 18.7, -46.0, -18.0, PIT_Y, "gold", h=3.0)
    rail(b, "x", -18.7, 18.0, 46.0, PIT_Y, "gold", h=3.0)
    rail(b, "z", -17.7, 19.0, 27.0, PIT_Y, "gold", h=3.0, pitch=8.0)
    rail(b, "z", 17.7, -27.0, -19.0, PIT_Y, "gold", h=3.0, pitch=8.0)
    # the pump well: screws in their troughs
    for k in range(3):
        x = 204.0 + k * 9.0
        box(b, x - 3.4, x + 3.4, floor, floor + 1.4, -139.0, -128.0, "#8a93a8", material="metal")
        b.box([x, -9.0, -136.0], [5.4, 22.0, 5.4], IRON, alpha=0.0)
    b.rig("parade_screws", 213.0, floor + 1.4, -136.0, 0.0, top=6.0, step=9.0)
    for x in (204.0, 213.0, 222.0):
        box(b, x - 2.4, x + 2.4, 6.0, 8.4, -138.4, -133.6, "#3a7ac0", material="metal")
        b.box([x, (8.4 + 20.0) / 2.0, -136.0], [1.0, 11.6, 1.0], IRON)
    # ---- the rotunda: eight columns and the Sunken Parade in its pool
    for k in range(8):
        a = (k + 0.5) / 8.0 * math.pi * 2.0
        x, z = math.cos(a) * 45.0, math.sin(a) * 30.0
        b.box([x, floor + 0.8, z], [6.0, 1.6, 6.0], "#cfa8d8")
        b.cyl([x, (floor + CEIL) / 2.0 + 0.8, z], [4.4, CEIL - floor - 1.6, 4.4], rib)
        for (h, c) in ((floor + 3.4, GOLD), (CEIL - 1.8, GOLD)):
            b.cyl([x, h, z], [5.2, 0.8, 5.2], c)
        KEEP.lanterns.append([x + 3.6 * math.copysign(1.0, -x), CEIL - 0.4, z, 1.0])
    _sunken(b, floor)
    supply_ammo(b, -50.0, floor, -30.0, "x+")
    supply_med(b, 50.4, floor, 30.0, "x-")
    for (x, z) in ((-120.0, 21.6), (0.0, 40.0), (40.4, 120.0), (90.0, -31.0)):
        barrel_spot(b, x, floor, z)
    # ---- what else came down with the water
    _flotsam(b, floor)
    for key, places in (("gold", ((-140.0, 23.0), (22.0, 80.0), (110.0, 158.0), (150.0, -30.0))), ("pink", ((-90.0, 41.0), (40.0, 126.0), (60.0, 176.0), (100.0, -12.0))),
                        ("cyan", ((-20.0, -34.0), (24.0, 34.0), (170.0, 176.0), (222.0, -60.0))), ("green", ((-46.0, 8.0), (46.0, -6.0), (192.0, 188.0), (206.0, -100.0)))):
        for (x, z) in places:
            glow(b, x, floor, z, 20.0, key)
    for (side, at, u, text) in (("x+", -56.0, 6.0, "THE SQUARE"), ("z-", 45.0, 6.0, "THE CLUB  ST. ODILE'S"), ("x-", 56.0, 6.0, "THE PUMPS  THE RIVER"),
                                ("z+", 154.0, 86.0, "THE BLUE CRAWFISH"), ("z+", 19.0, -100.0, "THE DEN"), ("x-", 206.0, 167.0, "THIS IS NOT THE WAY OUT")):
        sign(b, side, at, u, -11.6, 15.0, 2.0, text, "#1c1840", "#ffe08a", d=0.3, neon=True)
    b.rig("parade_floaters", 0.0, floor - 0.6, 0.0, 0.0, runs=[[c[0], c[2], c[1], c[3]] for c in CANALS + [POOL]])
    b.rig("parade_sewergator", -110.0, floor - 0.9, 32.0, 0.0, beat_path=[[-150.0, floor - 0.9, 32.0], [-116.0, floor - 0.9, 32.0]])


def _sunken(b: Area, floor: float) -> None:
    """The float they lost in the flood of 1927, sat in the pool with its
    lights on: a shell, two sea-horses, and Neptune's chair with nobody in it."""
    y = floor - 1.7
    box(b, -20.0, 18.0, y, y + 3.4, -7.0, 7.0, "#2a8a9a", studs=True)
    box(b, -16.0, 12.0, y + 3.4, y + 4.8, -5.4, 5.4, "#3ab0b0", studs=True)
    for sg in (-1.0, 1.0):
        for k in range(5):
            x = -16.0 + k * 7.4
            on_wall(b, "z+" if sg > 0 else "z-", sg * 7.0, x, y + 2.2, 7.2, 2.2, ("#3ab0b0", "#ff8ac0")[k % 2], "parade_scallop", d=0.14)
        # steps onto it out of the water
        box(b, -6.0, 2.0, y, y + 1.7, min(sg * 7.0, sg * 9.6), max(sg * 7.0, sg * 9.6), "#ffd8b0", studs=True)
        # the sea-horses, boxes, rearing
        hx, hz = 20.4, sg * 4.4
        for (dx, dy, w, h, d, c) in ((0.0, 1.6, 3.0, 3.2, 2.4, "#ffb84a"), (1.0, 4.4, 2.8, 3.4, 2.2, "#ffc86a"), (1.6, 7.4, 2.4, 3.2, 2.0, "#ffb84a"),
                                     (2.8, 9.6, 3.2, 2.2, 2.0, "#ffc86a"), (4.8, 9.2, 1.8, 1.0, 1.2, "#ffb84a")):
            b.box([hx + dx, y + dy, hz], [w, h, d], c)
        b.box([hx - 0.6, y + 6.0, hz], [0.6, 6.0, 0.4], HOT, collide=False)
        b.box([hx + 3.4, y + 9.9, hz + sg * 1.05], [0.6, 0.6, 0.12], BLACK, collide=False)
    # the shell behind the chair
    for k in range(9):
        a = (k - 4) / 4.0 * 1.2
        b.box([-14.6, y + 4.8 + math.cos(a) * 4.6, math.sin(a) * 4.8], [0.7, 9.2, 2.5], ("#ffd8ec", "#ff9ac8")[k % 2], r=[a, 0.0, 0.0], collide=False)
    b.box([-14.6, y + 7.4, 0.0], [0.6, 5.2, 7.0], "#ff9ac8")
    box(b, -13.4, -9.6, y + 4.8, y + 6.8, -1.9, 1.9, GOLD, studs=True)
    box(b, -14.2, -13.2, y + 4.8, y + 10.0, -1.9, 1.9, GOLD)
    b.cyl([-6.0, y + 8.6, 3.6], [0.4, 7.6, 0.4], GOLD)
    for dz in (-0.9, 0.0, 0.9):
        b.box([-6.0, y + 13.0, 3.6 + dz], [0.3, 2.2, 0.3], GOLD, collide=False)
    b.box([-6.0, y + 12.0, 3.6], [0.3, 0.3, 2.2], GOLD, collide=False)
    bulbs(b, [[-20.2, y + 3.1, -7.2], [18.2, y + 3.1, -7.2], [18.2, y + 3.1, 7.2], [-20.2, y + 3.1, 7.2], [-20.2, y + 3.1, -7.2]], "sea", 2.2, 0.6)
    b.rig("parade_carousel_lights", 0.0, CEIL, 0.0, 0.0, r=20.0)


def _flotsam(b: Area, floor: float) -> None:
    """Lost property, as sorted by the drains."""
    # great heads, half under
    for k, (x, z, c) in enumerate(((-88.0, 32.0, "#ff8a6a"), (31.0, 120.0, "#ffd86a"), (98.0, 167.0, "#8ad8ff"), (166.0, -21.0, "#c88aff"), (214.0, -56.0, "#8af0a0"))):
        b.box([x, floor + 0.3, z], [6.4, 4.0, 6.4], c)
        b.box([x, floor + 2.6, z], [5.0, 0.8, 5.0], c)
        for sg in (-1.0, 1.0):
            b.box([x + sg * 1.5, floor + 1.2, z - 3.24], [1.3, 1.5, 0.14], WHITE, collide=False)
            b.box([x + sg * 1.5, floor + 1.0, z - 3.34], [0.6, 0.7, 0.14], BLACK, collide=False)
        b.box([x, floor + 0.2, z - 3.7], [1.2, 1.4, 1.0], c)
        b.cone([x + 0.6, floor + 4.6, z], [3.4, 3.4, 3.4], (HOT, PURPLE, GOLD, GREEN, RED)[k], collide=False)
    # crates, a sofa, a boat, a bath: on the walkways, out of the way
    for (x, z, sz, c) in ((-150.0, 42.4, 4.4, PLANK), (-145.4, 43.0, 3.0, PLANK_DARK), (-70.0, 21.4, 4.0, PURPLE), (21.0, 66.0, 4.4, PLANK),
                          (41.6, 90.0, 4.0, GREEN), (60.0, 177.4, 4.6, PLANK_DARK), (130.0, 156.6, 4.4, PLANK), (118.0, -31.4, 4.6, HOT),
                          (76.0, -10.6, 4.0, PLANK), (203.6, -72.0, 4.4, PLANK_DARK), (-30.0, -42.0, 5.0, PLANK), (26.0, -42.0, 4.4, GOLD)):
        crate(b, x, floor, z, sz, c)
    box(b, -4.0, 4.0, floor, floor + 1.8, -43.4, -40.0, "#d83a7a", studs=True)
    box(b, -4.0, 4.0, floor + 1.8, floor + 4.2, -44.4, -43.0, "#d83a7a")
    box(b, 8.0, 12.0, floor, floor + 1.2, -42.8, -39.0, PLANK_DARK)
    b.cyl([10.0, floor + 2.4, -41.0], [0.5, 2.4, 0.5], GOLD)
    b.cone([10.0, floor + 4.2, -41.0], [3.0, 2.0, 3.0], "#ffe08a", collide=False, material="neon")
    # a rowing boat pulled up, oars in it
    bx, bz = 176.0, 159.0
    box(b, bx - 5.0, bx + 5.0, floor, floor + 1.6, bz - 2.0, bz + 2.0, RED)
    box(b, bx - 4.4, bx + 4.4, floor + 1.6, floor + 1.7, bz - 1.4, bz + 1.4, WOOD_DARK, collide=False)
    box(b, bx + 5.0, bx + 6.6, floor + 0.4, floor + 1.9, bz - 1.2, bz + 1.2, RED)
    for sg in (-1.0, 1.0):
        box(b, bx - 5.0, bx + 5.0, floor + 1.6, floor + 2.2, bz + sg * 1.8 - 0.2, bz + sg * 1.8 + 0.2, WHITE)
    # umbrellas, open, hung from the vault by whoever lives down here
    for k, (x, z) in enumerate(((-132.0, 32.0), (-84.0, 32.0), (31.0, 64.0), (31.0, 134.0), (108.0, 167.0), (148.0, 167.0), (94.0, -21.0), (150.0, -21.0), (214.0, -94.0))):
        c = (HOT, CYAN, GOLD, GREEN, PURPLE)[k % 5]
        b.box([x, CEIL - 0.9, z], [0.16, 1.8, 0.16], IRON, collide=False)
        b.cone([x, CEIL - 2.6, z], [7.0, 1.8, 7.0], c, r=[math.pi, 0.0, 0.0], collide=False)


# ============================================================ what a parade leaves
FLOATS = (rect(-101.5, -76.5, -40.0, 38.0), rect(-73.0, -1.0, 52.0, 81.0), rect(7.0, 77.0, 55.0, 83.0), rect(77.0, 101.0, -43.0, 43.0),
          rect(-91.0, 6.0, -83.0, -55.0), rect(7.0, 79.0, -80.5, -57.5))


def _barricade(b: Area, x: float, z: float, axis: str, y: float = 0.0) -> None:
    """A length of crowd barrier: steel rails, bars you can shoot through."""
    L = 8.0
    along = axis == "x"
    for yy, h in ((3.5, 0.4), (0.7, 0.3)):
        b.box([x, y + yy, z], [L, h, 0.4] if along else [0.4, h, L], "#c8d0dc", material="metal")
    for sg in (-1.0, 1.0):
        b.box([x + sg * 3.8, y + 1.85, z] if along else [x, y + 1.85, z + sg * 3.8], [0.4, 3.7, 0.4], "#c8d0dc", material="metal")
        b.box([x + sg * 3.0, y + 0.15, z] if along else [x, y + 0.15, z + sg * 3.0], [0.5, 0.3, 2.6] if along else [2.6, 0.3, 0.5], "#8a93a8")
    screen(b, axis, [x, y + 2.1, z], 7.4, 2.5, "parade_bars")


def _left_behind(b: Area, x: float, z: float, y: float, k: int) -> None:
    """Folding chairs, an ice chest, a cup the size of a vase."""
    c = (HOT, CYAN, GREEN, GOLD, PURPLE, ORANGE)[k % 6]
    b.box([x, y + 1.5, z], [2.2, 0.24, 2.0], c)
    b.box([x, y + 2.9, z + (0.95 if k % 2 else -0.95)], [2.2, 2.0, 0.2], c)
    for sg in (-1.0, 1.0):
        b.box([x + sg * 0.95, y + 0.7, z], [0.2, 1.4, 1.8], "#c8d0dc", material="metal")
    b.box([x + 3.2, y + 0.9, z], [2.8, 1.8, 1.8], (RED, "#2a62e0", GREEN)[k % 3])
    b.box([x + 3.2, y + 1.95, z], [2.9, 0.3, 1.9], WHITE)
    b.cyl([x + 3.6, y + 2.6, z], [0.7, 1.0, 0.7], (PINK, GREEN, ORANGE)[k % 3], collide=False)


def _dress_streets(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Puddles with the floats' colours in them, litter, barriers, beads on
    everything, chairs nobody came back for; washing and banners over the
    lanes; the people up on the porch roofs who will not go home."""
    def clear(x: float, z: float, r: float) -> bool:
        return not any(f[0] - r < x < f[1] + r and f[2] - r < z < f[3] + r for f in FLOATS)
    n = 0
    while n < 26:
        x, z = rng.uniform(-110.0, 110.0), rng.uniform(-90.0, 90.0)
        if abs(x) < 69.0 and abs(z) < 49.0 or not clear(x, z, 3.0):
            continue
        flat(b, x, 0.0, z, rng.uniform(8.0, 15.0), rng.uniform(6.0, 11.0), "parade_puddle%d" % (n % 3 + 1), yaw=rng.choice((0.0, math.pi / 2.0)))
        n += 1
    n = 0
    while n < 34:
        x, z = rng.uniform(-110.0, 110.0), rng.uniform(-90.0, 90.0)
        if abs(x) < 69.0 and abs(z) < 49.0 or not clear(x, z, 2.0):
            continue
        flat(b, x, 0.02, z, rng.uniform(9.0, 14.0), rng.uniform(9.0, 14.0), "parade_litter%d" % (n % 2 + 1), yaw=(n % 4) * math.pi / 2.0)
        n += 1
    for k, (x, z) in enumerate(((-200.0, -160.0), (-130.0, -178.0), (70.0, -160.0), (110.0, -178.0), (190.0, -164.0), (-210.0, 50.0), (-170.0, -50.0),
                                (-64.0, -130.0), (60.0, -140.0), (140.0, 34.0), (150.0, -40.0), (-250.0, 88.0))):
        flat(b, x, 0.5 if 44.0 < abs(z) < 56.0 and x < -120.0 or x in (-64.0, 60.0) or 30.0 < abs(z) < 46.0 else 0.0, z, 13.0, 10.0,
             "parade_litter%d" % (k % 2 + 1), yaw=(k % 4) * math.pi / 2.0)
    for k, (x, z) in enumerate(((-90.0, 200.0), (-20.0, 226.0), (60.0, 228.0), (100.0, 184.0), (-160.0, 170.0), (-220.0, 190.0))):
        flat(b, x, UP, z, 15.0, 13.0, "parade_litter%d" % (k % 2 + 1), yaw=(k % 4) * math.pi / 2.0)
    # ---- crowd barriers, where there are no floats to walk round
    for x, z, ax in ((-102.0, 90.4, "x"), (-90.0, 90.4, "x"), (86.0, 90.4, "x"), (98.0, 90.4, "x"), (-104.0, -90.4, "x"), (90.0, -90.4, "x"), (100.0, -90.4, "x"),
                     (-110.4, -80.0, "z"), (-110.4, -68.0, "z"), (-110.4, 58.0, "z"), (-110.4, 72.0, "z"), (110.4, 58.0, "z"), (110.4, 72.0, "z"),
                     (110.4, -62.0, "z"), (110.4, -78.0, "z")):
        _barricade(b, x, z, ax)
    for k, (x, z) in enumerate(((-116.0, -62.0), (-116.0, 66.0), (-74.0, 97.0), (52.0, 97.4), (100.0, 97.4), (117.0, 60.0), (117.0, -58.0),
                                (76.0, -97.6), (-92.0, -97.6), (4.0, -98.0))):
        _left_behind(b, x, z, WALK, k)
    # ---- beads thrown at the galleries, and caught there
    for k in range(17):
        u = -104.0 + k * 13.0
        KEEP.beads.append([u + rng.uniform(-2.0, 2.0), GAL - 1.4, 92.5, rng.uniform(2.0, 3.4), k % 5])
        KEEP.beads.append([u + rng.uniform(-2.0, 2.0), GAL - 1.4, -92.5, rng.uniform(2.0, 3.4), (k + 2) % 5])
    for k in range(10):
        u = 22.0 + k * 7.4
        for sg in (-1.0, 1.0):
            KEEP.beads.append([-112.5, GAL - 1.4, sg * u, rng.uniform(2.0, 3.4), (k + (sg > 0)) % 5])
            if u > 32.0:
                KEEP.beads.append([112.5, GAL - 1.4, sg * u, rng.uniform(2.0, 3.4), (k + 2) % 5])
    for (x, z) in ((-10.0, -43.5), (22.0, -43.5), (-8.0, 43.5), (-63.5, 12.0), (-63.5, -12.0)):
        KEEP.beads.append([x + 1.4, WALK + 9.0, z, 3.0, int(abs(x)) % 5])
    # ---- more lamps: the lanes, the yards, the crest of the levee
    for (x, z, y, c) in ((-150.0, 47.0, 0.5, "gold"), (-200.0, 53.0, 0.5, "pink"), (-150.0, -53.0, 0.5, "green"), (-200.0, -47.0, 0.5, "gold"),
                         (-62.0, 112.0, WALK, "violet"), (-62.0, 150.0, WALK + 3.12, "gold"), (58.0, 122.0, WALK + 1.04, "cyan"), (42.0, 152.0, WALK + 3.12, "gold"),
                         (-56.4, -134.0, 0.5, "gold"), (52.4, -110.0, 0.5, "amber"), (178.0, 38.0, 0.5, "pink"), (178.0, -38.0, 0.5, "green"),
                         (182.0, 74.0, 0.0, "gold"), (268.0, 62.0, 0.0, "pink"), (188.0, -100.0, 0.0, "cyan"), (270.0, -104.0, 0.0, "gold"),
                         (-176.0, -108.0, 0.0, "gold"), (160.0, -160.0, 0.0, "gold"), (-150.0, 128.0, UP, "gold"), (-128.0, 190.0, UP, "violet"),
                         (-40.0, 184.0, UP, "gold"), (40.0, 184.0, UP, "pink"), (114.0, 190.0, UP, "gold"), (-118.0, 248.0, UP, "cyan"), (118.0, 246.0, UP, "gold"),
                         (-270.0, 160.0, UP, "gold"), (-230.0, 262.0, UP, "pink")):
        lamp(b, x, z, y, 10.5, c)
    for x in (-230.0, -170.0, -40.0, 40.0, 84.0, 150.0, 214.0):
        lamp(b, x, -214.4, CREST, 9.0, ("gold", "violet")[int(abs(x)) % 2])
    # small oaks at the corners of the square
    for k, (x, z) in enumerate(((-61.6, 41.6), (-61.6, -41.6), (61.8, -41.6))):
        b.box([x, WALK + 0.8, z], [5.4, 1.6, 5.4], KERB)
        _oakling(b, x, z, WALK + 1.6, 0.86, k, 6)
    # ---- over the lanes
    runs, hs = [], []
    for (x0, z0, x1, z1, h) in ((-80.0, 109.0, -60.0, 109.0, 23.0), (-80.0, 121.0, -60.0, 121.0, 21.6), (-80.0, 134.0, -60.0, 134.0, 23.4), (-80.0, 158.0, -60.0, 158.0, 22.6),
                                (40.0, 109.0, 60.0, 109.0, 22.6), (40.0, 121.0, 60.0, 121.0, 23.6), (40.0, 136.0, 60.0, 136.0, 21.8), (40.0, 156.0, 60.0, 156.0, 23.2),
                                (-136.0, 44.0, -136.0, 56.0, 20.0), (-156.0, 44.0, -156.0, 56.0, 21.4), (-186.0, 44.0, -186.0, 56.0, 12.6), (-212.0, 44.0, -212.0, 56.0, 12.8),
                                (-134.0, -56.0, -134.0, -44.0, 20.4), (-154.0, -56.0, -154.0, -44.0, 21.6), (-190.0, -56.0, -190.0, -44.0, 12.6),
                                (153.0, 30.0, 153.0, 46.0, 12.9), (166.0, 30.0, 166.0, 46.0, 12.7), (153.0, -46.0, 153.0, -30.0, 12.9), (167.0, -46.0, 167.0, -30.0, 12.7)):
        runs.append([x0, z0, x1, z1])
        hs.append(h)
    b.rig("parade_lines", 0.0, 14.0, 0.0, 0.0, runs=runs, hs=hs, r=240.0)
    # ---- the people on the porch roofs, and out on the top balconies
    for (r, y) in ((rect(-122.0, -117.4, 84.0, 113.0), 25.2), (rect(-122.0, -117.4, -78.0, -58.0), 25.2)):
        slab(b, r, y, 0.8, WHITE)
        rail(b, "z", r[1] - 0.25, r[2], r[3], y, "white", h=3.0)
        for z in (r[2] + 0.25, r[3] - 0.25):
            rail(b, "x", z, r[0], r[1], y, "white", h=3.0, pitch=4.4)
        for z in (r[2] + 1.0, (r[2] + r[3]) / 2.0, r[3] - 1.0):
            b.box([r[0] + 1.6, y - 2.0, z], [2.6, 0.6, 0.6], IRON_HI, r=[0.0, 0.0, 0.7], collide=False)
    folk = [(-119.6, 25.2, z, math.pi / 2.0) for z in (88.0, 94.0, 101.0, 109.0, -62.0, -68.0, -74.0)]
    folk += [(x, 24.55, 95.0, math.pi) for x in (-116.0, -108.0, -99.0, -87.0)] + [(x, 24.55, -95.0, 0.0) for x in (-114.0, -103.0, -94.0, -82.0)]
    folk += [(115.6, 24.55, z, -math.pi / 2.0) for z in (52.0, 61.0, 70.0, 84.0)]
    for lo in range(0, len(folk), 4):
        part = folk[lo:lo + 4]
        mid, r = _middle([p[:3] for p in part])
        b.rig("parade_revellers", mid[0], mid[1], mid[2], 0.0, points=[list(p[:3]) for p in part], yaws=[round(p[3], 3) for p in part], r=round(r, 1))
    # ---- in the air, and down at the end of the levee street
    b.rig("parade_confetti", 0.0, 10.0, 0.0, 0.0, area=[-112.0, 112.0, -92.0, 92.0],
          runs=[[-101.0, -30.0, -77.0, 30.0], [-51.0, 59.0, -13.0, 81.0], [78.0, -40.0, 100.0, 38.0], [-86.0, -80.0, -23.0, -58.0], [47.0, -80.5, 69.0, -57.5], [80.0, 90.0, 100.0, 92.0]],
          tops=[24.0, 38.0, 17.4, 14.2, 13.4, 0.0])
    b.rig("parade_loner", -160.0, 0.0, -160.6, 0.0, r=5.2)
    # ---- and who else is out tonight
    b.rig("parade_pigeons", 0.0, WALK, 0.0, 0.0, n=8, points=[[-40.0, WALK, -42.0], [-36.0, WALK, -42.6], [30.0, WALK, 42.0], [34.0, WALK, 42.6], [-64.0, WALK, 30.0],
                                                            [64.0, WALK, -30.0], [0.0, WALK, 42.4], [4.0, WALK, 42.0]])
    b.rig("parade_pigeons", -2.0, GAL + 14.3, -110.0, 0.0, n=5, points=[[-9.0, GAL + 5.4, -109.6], [-7.0, GAL + 5.4, -110.4], [8.4, WALK, -98.0], [-20.0, WALK, -98.0], [26.0, WALK, -97.0]])
    b.rig("parade_gulls", 0.0, 46.0, -240.0, 0.0, n=6, r=60.0)
    b.rig("parade_dog", 0.0, WALK, 0.0, 0.0, route_path=[[-62.0, WALK, -42.0], [60.0, WALK, -42.0], [62.0, WALK, 34.0], [-62.0, WALK, 36.0]])
    b.rig("parade_beams", -150.0, 34.0, 0.0, 0.0, points=[[-214.0, 37.6, -34.0], [-214.0, 37.6, 34.0], [-136.0, 37.6, 36.0]], face=math.pi / 2.0)
    b.rig("parade_doormask", -119.2, 41.4, 0.0, math.pi / 2.0)
    b.rig("parade_grates", 0.0, 0.0, 0.0, 0.0, points=[[-104.0, 0.2, -52.0], [106.0, 0.2, 52.0], [-4.0, 0.2, 86.0], [84.0, 0.2, -88.0], [-64.0, 0.6, -140.0], [60.0, 0.6, -136.0],
                                                       [-150.0, 0.2, -172.0], [110.0, 0.2, -164.0], [-130.0, 0.6, 50.0], [136.0, 0.6, 34.0]], r=190.0)


# ==================================================================== rigs
def _near(points: Sequence[Sequence[float]], cell: float = 90.0) -> List[List[List[float]]]:
    """``points`` in heaps of neighbours, so that a rig is only ever as wide
    as the street it lights."""
    heaps: Dict[Tuple[int, int, int], List[List[float]]] = {}
    for p in points:
        heaps.setdefault((int(p[0] // cell), int(p[2] // cell), 0 if p[1] > -5.0 else 1), []).append(list(p))
    return list(heaps.values())


def _middle(points: Sequence[Sequence[float]]) -> Tuple[List[float], float]:
    mid = [sum(p[i] for p in points) / len(points) for i in range(3)]
    return mid, max(math.hypot(p[0] - mid[0], p[2] - mid[2]) for p in points) + 6.0


def _rigs(b: Area) -> None:
    """What the map collected as it was built, handed to the client: every
    string of bulbs in the place, every lamp, flame, lantern and string of
    beads, in heaps near each other."""
    for pts, pal, every, size in KEEP.runs:
        mid = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
        b.rig("parade_bulbs", mid[0], mid[1], mid[2], 0.0, points=pts, pal=pal, every=every, size=size)
    for heap in _near(KEEP.lamps):
        mid, r = _middle(heap)
        b.rig("parade_lamps", *mid, points=heap, r=round(r, 1))
    for heap in _near(KEEP.flames):
        mid, r = _middle(heap)
        b.rig("parade_flames", *mid, points=[p[:3] for p in heap], sizes=[p[3] for p in heap], r=round(r, 1))
    for heap in _near(KEEP.lanterns):
        mid, r = _middle(heap)
        b.rig("parade_paper", *mid, points=[p[:3] for p in heap], r=round(r, 1))
    for heap in _near(KEEP.beads):
        mid, r = _middle(heap)
        b.rig("parade_beads", *mid, strings_path=[p[:3] for p in heap], lens=[round(p[3], 1) for p in heap],
              cols=[p[4] for p in heap], r=round(r, 1))
    # the dance floor: every tile there is, from the middle of it
    tiles = [[-16.0 + i * 6.0 - 5.0, -21.0 + j * 6.0, i, j] for i in range(8) for j in range(8)
             if not any(sh[0] - 3.0 < -16.0 + i * 6.0 < sh[1] + 3.0 and sh[2] - 3.0 < -21.0 + j * 6.0 < sh[3] + 3.0
                        for sh in (SQ_SHAFT_A, SQ_SHAFT_B)) and not _under_oak(-16.0 + i * 6.0, -21.0 + j * 6.0)]
    b.rig("parade_floor", 5.0, PIT_Y + 0.24, 0.0, 0.0, tiles=tiles)


# ================================================================== spawns
def _spawns(b: Area) -> None:
    """Where they come from: the far ends of every street, out of the river,
    out of the ground at St. Odile's, up through the arcades."""
    # the float yard and the car barn end of the levee street
    for (x, z) in ((-273.0, 110.0), (-274.0, -14.0), (-250.0, -112.0), (-274.0, -166.0), (-226.0, -178.0)):
        b.zombie_spawn(x, z, "")
    # out of the river, up the four ramps
    for x in (-206.0, -96.0, 96.0, 206.0):
        b.zombie_spawn(x, -266.0, "water", y=BED)
    # the east end, the confetti yard
    for (x, z) in ((274.0, -168.0), (252.0, -104.0), (274.0, 26.0), (274.0, 108.0), (190.0, 106.0), (180.0, -92.0)):
        b.zombie_spawn(x, z, "")
    # the upper town
    for (x, z) in ((-272.0, 270.0), (-226.0, 272.0), (-146.0, 270.0), (-88.0, 272.0), (74.0, 272.0), (-130.0, 206.0)):
        b.zombie_spawn(x, z, "")
    # St. Odile's own
    for (x, z) in ((143.0, 160.0), (145.6, 262.0), (234.6, 142.0), (234.6, 250.0), (274.0, 210.0), (214.6, 178.0)):
        b.zombie_spawn(x, z, "grave", y=UP)
    # up out of the arcades
    for (x, z) in ((-74.0, 22.0), (22.0, 140.0), (196.0, 176.0), (120.0, -12.0), (223.0, -70.0), (0.0, -30.0)):
        b.zombie_spawn(x, z, "sewer", y=UNDER)


def _places(b: Area) -> None:
    """The names of things, and what the bots do with them."""
    for x, z, name, use in (
            (-178.0, 0.0, "the float den", "shp"), (-89.0, 0.0, "the dragon swan", "sp"), (-32.0, 64.0, "King Folly", "ec"),
            (42.0, 60.0, "the king cake", "ecp"), (89.0, -14.0, "the whale", "sep"), (-36.0, -69.0, "Monsieur Gaston", "ecp"),
            (62.0, -69.0, "the Queen of Everything", "spc"), (-34.0, -4.0, "the bandwagon", "e"), (8.0, 0.0, "the dance floor", "hr"),
            (31.0, 2.0, "the bead oak", "pc"), (-101.0, 118.0, "Madame Zizi's", "e"), (-10.0, 130.0, "the Hotel Sans Souci", "shp"),
            (92.0, 132.0, "the Blue Crawfish", "she"), (148.0, 72.0, "Baby Cakes", "e"), (168.0, 0.0, "the Hall of Kings", "sp"),
            (150.0, -52.0, "the Bead Exchange", "ec"), (236.0, -78.0, "the confetti works", "ec"), (216.0, 60.0, "the silo", "cpr"),
            (-2.0, -127.0, "the Levee Market", "shp"), (92.0, -130.0, "the Flambeaux Works", "er"), (-46.0, -170.0, "the streetcars", "ec"),
            (24.0, -163.0, "the King's head", "e"), (0.0, -206.0, "the levee", "hp"), (0.0, -262.0, "the pier", "er"),
            (-250.0, -132.0, "the car barn", "e"), (190.0, -131.0, "the pump house", "er"), (-236.0, -40.0, "NEXT YEAR", "e"),
            (-206.0, 180.0, "Big Lulu", "epc"), (0.0, 226.0, "the judges' stand", "sph"), (-60.0, 200.0, "Upper Street", "he"),
            (184.6, 205.0, "St. Odile's chapel", "es"), (234.6, 160.0, "St. Odile's Rest", "er")):
        b.landmark(x, z, name, use)
    b.camera(-58.0, 34.0, -112.0, 10.0, 8.0, 10.0)
    b.camera(-24.0, 9.0, 34.0, -96.0, 19.0, 2.0)
    b.camera(-160.0, 15.0, 158.0, -208.0, 34.0, 204.0)
    b.camera(-52.0, -12.0, -40.0, 10.0, -17.0, 4.0)
    b.camera(100.0, 26.0, -108.0, -40.0, 10.0, 30.0)
