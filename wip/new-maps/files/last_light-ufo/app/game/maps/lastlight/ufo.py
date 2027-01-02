"""Little Green Days -- the UFO festival in Dry Harrow, out where the county
runs dry, the night half the little green men turned out not to be acting.

Layout (north is +z)::

   z +280 ~~~~~~~~~~~ the pasture (the cows go up, the cows come down) ~~~~~~~~~~~~~~~~~~~~~~~~~
          THE CROP GLYPH      PRUITT'S FARM   THE OBSERVATORY (y 36) on its   THE ARRAY: four dishes
          (corn twelve high   (the barn with  hill of six terraces            and a hut on the mesa
          on a hillside, a    the cow-shaped  THE CONTACT STAGE (y 12),       (y 18), a ramp and a
          lookout in the      hole, the silo) the keys, the wall of lights    saddle up to it
          middle of it)
   z +120 ------------------------- the crater's rim, y 9 --------------------- WEATHER BUREAU  THE
          THE MIDWAY          THE WATER       THE CRASH SITE: the bowl,        (a balloon)   TOTALLY
          THE COW-ROUSEL,     TOWER, which    y -5, the '53 saucer on its                     NORMAL
          THE ABDUCTOR, THE   has a face      plinth, the storm drain          THE MUSEUM OF    SHED
          SAUCER SWING on     (y 26)                                           DEFINITELY REAL
          their terrace                       Pruitt, in bronze                EVIDENCE     THE
   z  -47 =================== First Contact Avenue ==============================         PERIMETER
          the pies, the bumper saucers in     ABDUCTEES  FOIL HATS |S| GAZETTE  MENSWEAR    (a fence,
          their pit, MARTIAN MARCH            ANONYMOUS  LAUNDRY   |T| BANK                  a tower)
   z -112 ~~~~~~~~~~~~~~~~~~~~~~~ the wash, y -4 ~~~~~~~ [gangway] ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
          THE TRAILER PARK    FRIDGEHENGE     THE FLYING SAUCER DINER   the car    THE BLAST-OFF
          on its mesa (y 6)   LAST GAS        (the safe room, y 11)     park       MOTOR COURT
   z -254 ============================= Highway 51 1/2 =========================================

   underneath, y -20: AREA WHATEVER, from the storm drain in the crater's side
   and the stair in the museum's broom cupboard to the truck ramp in the shed:
   reception, the long white corridor, the tanks, the archive (and the socks),
   the tea room, and the hangar, whose floor is eight deeper still.

Everybody deploys in the Flying Saucer Diner: a round chrome saucer on eight
legs with a deck all round it, a glass dome over the counter, a gangway off
the front of it over the wash, and the whole length of Main Street beyond.

What makes it this place:

* **A piece of the sky is missing.**  Somewhere over the crater there is a
  hole in the stars, and it drifts.  The lure is the contact signal, five
  notes on the keyboard up on the stage: the horde walks down into the bowl
  and stares up, and the hole lights up from the rim in, plays them back,
  and puts its beam down on the lot of them.
* **Main Street is a landing strip.**  The town painted it that way for the
  first festival, lights and all, with a gate at one end, a stair on a truck
  for anybody who needs one, and an arrivals board nobody has checked.
* **The museum wears its evidence on the outside.**  Cork, photographs, pins
  the size of beach balls and red string from everything to everything.
  Follow the string indoors and it goes to a broom cupboard.
* **Three ways underground.**  Area Whatever is a loop with a way out at each
  end of town, and what is under the dust sheet in the hangar hears the
  signal too.
* **High places everywhere.**  The diner's roof, the shop roofs either side of
  the strip with planks across the alleys, the walk round the water tower's
  neck, the gallery between the motel's rockets, the lookout in the middle of
  the corn, the guard tower, the stage, the observatory thirty-six up.
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from .kit import (
    FLOOR, STEEL, STEEL_DARK, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces, barrel_spot, building,
    carve, flight, holed_wall, plate, rect, room_walls, sign_decal, slab, strip_light,
    supply_ammo, supply_med, threshold, wall, wall_sign)

Rect = Tuple[float, float, float, float]

HALF = 280.0
GROUND = "#6d6690"
FOG = 720.0
SKY = {"top": "#070a26", "horizon": "#17465c", "sun": [-0.52, 0.44, -0.62],
       "clouds": 0.16, "tint": "#a9b4ff"}
AMBIENT = "#5a4a86"

# ----------------------------------------------------------------- palette
# the desert by moonlight: lavender sand over rock that goes from plum at the
# bottom to peach at the top
SAND = "#9289be"
SAND_HI = "#a298cd"
SAND_LO = "#8279ac"
SAND_WARM = "#b08fa8"
CHAR = "#3a3350"
DUST = "#a89a9a"
ROCKS = ["#3f2748", "#4d2e52", "#5d375b", "#6e4162", "#804c66", "#925867", "#a36668", "#b2756a",
         "#c08670", "#cb9779", "#d5a886", "#dcb794", "#e2c5a4", "#e6d0b4"]
CACTUS = "#2f8a5e"
CACTUS_HI = "#46a872"
CORN_SOIL = "#5a4a52"
STRAW_LO = "#a8955a"
# the town
CHROME = "#c3d0e4"
CHROME_DARK = "#8391ac"
HULL = "#39435e"
WHITE = "#eef2fa"
CREAM = "#f2e4c6"
INK = "#14182c"
TARMAC = "#2b2f45"
PAVER = "#8d89a8"
PAVER_DARK = "#6d6a8a"
TEAL = "#1fa89a"
TURQ = "#34c8c0"
PINK = "#f0609e"
CORAL = "#f27a5e"
RED = "#d8323f"
LEMON = "#f6d84a"
ORANGE = "#f28a2e"
PURPLE = "#7a48c8"
VIOLET = "#5a3a9a"
ALIEN = "#58c24a"
ALIEN_DARK = "#3a9338"
EYE = "#0b0d16"
# what glows
N_GREEN = "#5cff72"
N_LIME = "#b8ff4a"
N_PINK = "#ff44c4"
N_CYAN = "#46f0ff"
N_AMBER = "#ffc64a"
N_RED = "#ff4a4a"
N_WHITE = "#f4f8ff"
N_VIOLET = "#a06aff"

# ------------------------------------------------------------------ places
CRATER = (20.0, 60.0)
CRATER_FLOOR = -5.0
BOWL = 29.0                    # the floor's radius; the steps climb out from it
RIM_IN, RIM_OUT = 59.0, 69.0
RIM_Y = 9.0
FOOT = 89.0
DINER = (20.0, -203.0)
DECK_Y = 11.0
DINER_ROOF = 23.6
STRIP = rect(6.0, 34.0, -110.0, -36.0)
WASH_Y = -4.0
GANG_Y = 5.2                   # the gangway from the diner over the wash
FIELD = rect(-280.0, -125.0, 60.0, 275.0)
GLYPH = (-202.5, 167.5)
MID_Y, COW_Y = 2.4, 4.8        # the midway's terrace, and the cow-rousel's on top of it
ARENA = rect(-215.0, -165.0, -95.0, -60.0)
HENGE = (-92.5, -167.5)
POOL = (207.5, -192.5)
MUSEUM = rect(140.0, 226.0, -70.0, 22.0)
MUSEUM_Y = 1.6
HILL = (40.0, 228.0)
STAGE = rect(-50.0, 80.0, 150.0, 180.0)
STAGE_Y = 12.0
OBS_Y = 36.0
UNDER_Y = -20.0                # Area Whatever's floor
UNDER_ROOF = -6.4
PIT_Y = -28.0                  # the hangar's floor, eight below that
TUNNEL = (52.5, 67.5)          # the tunnel out to the crater, along z
SHAFT = rect(152.0, 190.0, 8.0, 18.0)          # the janitor's stair, down going west
RAMP = rect(235.0, 255.0, 55.0, 90.0)          # the truck ramp in the shed, down going south


# ================================================================== build
def build(b: Area) -> None:
    rng = random.Random(0x1953)
    b.extra.update({"weather": "spores", "accent": "#5cff72"})
    s = Surfaces(b)
    b.halos, b.pools = [], []
    t = _land(rng)
    _under_land(t)
    t.build(b)
    b.land = t                                  # (the props ask it how high the ground is)
    _horizon(b, t, rng)
    _diner(b, s)
    _strip(b, s)
    _downtown(b, s)
    _streets(b, s)
    _crash(b, s)
    _museum(b, s)
    _bunker(b)
    _shed(b, s)
    _tracks(b)
    _midway(b, s)
    _corn(b)
    _farm(b, s)
    _tower(b, s)
    _stage(b)
    _observatory(b)
    _array(b)
    _balloons(b, s)
    _perimeter(b, s)
    _gas(b, s)
    _henge(b, s)
    _carpark(b, s)
    _motel(b, s)
    _highway(b, s)
    _contactees(b, s)
    for r in (rect(-76.0, 126.0, 126.0, 206.0), rect(-54.0, 124.0, 184.0, 262.0), rect(120.0, 188.0, 216.0, 238.0),
              rect(186.0, 234.0, 98.0, 172.0),
              rect(214.0, 268.0, 207.0, 239.0), rect(196.0, 268.0, 184.0, 208.0), rect(196.0, 268.0, 240.0, 270.0),
              rect(-122.0, -72.0, 128.0, 272.0),
              rect(-4.0, 44.0, -150.0, -96.0), rect(-280.0, -126.0, -250.0, -126.0), rect(-30.0, 72.0, -34.0, 60.0),
              rect(252.0, 278.0, -92.0, 48.0),
              rect(128.0, 176.0, 60.0, 114.0), rect(222.0, 268.0, 98.0, 122.0), rect(-114.0, -74.0, -72.0, -22.0),
              rect(180.0, 192.0, -106.0, -92.0),
              rect(-80.0, -30.0, -112.0, -84.0), rect(70.0, 106.0, -112.0, -84.0)):
        s.reserve(r)
    _planting(b, s, rng)
    _rigs(b)
    _zombie_spawns(b)
    _names(b)


def _names(b: Area) -> None:
    for x, z, name, use in ((20.0, -203.0, "the Flying Saucer Diner", "shp"),
                            (20.0, -124.0, "the gangway", "s"),
                            (22.0, -70.0, "the landing strip", "hr"),
                            (-16.0, -99.0, "the laundromat", "ep"),
                            (57.0, -98.0, "the First Bank of Earth", "sep"),
                            (-58.0, -71.0, "Abductees Anonymous", "eh"),
                            (112.0, -28.0, "the statue of Pruitt", "he"),
                            (91.0, -71.0, "Little Green Menswear", "e"),
                            (20.0, 34.0, "the crash site", "hre"),
                            (20.0, 160.0, "the contact stage", "shp"),
                            (40.0, 214.0, "the observatory", "spe"),
                            (232.0, 206.0, "the Array", "sep"),
                            (-88.0, 104.0, "the water tower", "ecp"),
                            (-202.0, 160.0, "the crop glyph", "erp"),
                            (-101.0, 188.0, "Pruitt's barn", "se"),
                            (-185.0, -2.0, "the Abductor", "he"),
                            (-242.0, -8.0, "the cow-rousel", "hcp"),
                            (-190.0, -56.0, "the bumper saucers", "er"),
                            (-134.0, -60.0, "the pie tent", "eh"),
                            (196.0, -44.0, "the museum", "sep"),
                            (197.0, -12.0, "the autopsy theatre", "e"),
                            (245.0, 106.0, "the totally normal shed", "se"),
                            (188.0, 92.0, "the weather bureau", "she"),
                            (244.0, -30.0, "the perimeter", "rp"),
                            (-92.0, -167.0, "Fridgehenge", "she"),
                            (-96.0, -208.0, "the last gas station", "she"),
                            (120.0, -196.0, "the car park", "hc"),
                            (207.0, -176.0, "the Blast-Off Motor Court", "shp"),
                            (-214.0, -182.0, "the Hum House", "she"),
                            (-240.0, -212.0, "the trailer park", "er"),
                            (-130.0, -262.0, "the highway", "e")):
        b.landmark(x, z, name, use)
    b.camera(20.0, 17.0, -163.0, 20.0, 21.0, -40.0)          # off the deck, through the gate, up Main Street
    b.camera(-70.0, 8.0, -47.0, -170.0, 24.0, -20.0)         # into the midway
    b.camera(96.0, 9.0, -49.0, 150.0, 19.0, -22.0)           # the museum's front
    b.camera(44.0, 42.0, 190.0, 10.0, 8.0, 10.0)             # the whole town, from the observatory
    b.camera(-40.0, 12.0, 20.0, 34.0, 26.0, 90.0)            # the crater
    b.camera(200.0, -13.0, 44.0, 236.0, -22.0, 0.0)          # what is under the sheet
    b.camera(190.0, 18.0, -161.0, 226.0, 8.0, -214.0)        # the motel's court, from the walk


# =================================================================== land
class Land:
    """The lie of the land: the whole square on a five-unit grid, each cell a
    height and a colour, then built as few blocks as will cover it.

    A cell is a slab as thick as it needs to be to hide what is under it: two
    units where its neighbours are a step away, and a cap of sand over bands of
    rock (:func:`rock`) where they are a cliff below it.  Because everything is
    on one grid nothing overlaps, however many hills run into each other."""

    CELL = 5.0

    def __init__(self, half: float = HALF):
        self.half = half
        self.n = int(round(2 * half / self.CELL))
        size = self.n * self.n
        self.h = [0.0] * size
        self.c = [SAND] * size
        self.base: List[Optional[float]] = [None] * size    # a roof over a tunnel: its underside
        self.hole = [False] * size
        self.kept = [False] * size                          # somebody's floor: leave it alone

    def _i(self, i: int, k: int) -> int:
        return i * self.n + k

    def cells(self, r: Rect) -> Iterator[Tuple[int, float, float]]:
        """(index, centre x, centre z) of every cell whose centre is in ``r``."""
        c, h = self.CELL, self.half
        i0, i1 = max(0, int((r[0] + h) // c)), min(self.n - 1, int((r[1] + h) // c))
        k0, k1 = max(0, int((r[2] + h) // c)), min(self.n - 1, int((r[3] + h) // c))
        for i in range(i0, i1 + 1):
            x = -h + (i + 0.5) * c
            if not r[0] < x < r[1]:
                continue
            for k in range(k0, k1 + 1):
                z = -h + (k + 0.5) * c
                if r[2] < z < r[3]:
                    yield self._i(i, k), x, z

    def at(self, x: float, z: float) -> float:
        i = min(self.n - 1, max(0, int((x + self.half) // self.CELL)))
        k = min(self.n - 1, max(0, int((z + self.half) // self.CELL)))
        return self.h[self._i(i, k)]

    def paint(self, r: Rect, height: Callable[[float, float], Optional[float]],
              colour: Any = None, mode: str = "set", keep: bool = False) -> None:
        """Set (or raise to, or dig to) ``height(x, z)`` over ``r``; None leaves
        the cell as it is.  ``colour`` is a colour or a function of (x, z, y)."""
        for q, x, z in self.cells(r):
            y = height(x, z)
            if y is None:
                continue
            if mode == "max" and y <= self.h[q]:
                continue
            if mode == "min" and y >= self.h[q]:
                continue
            self.h[q] = y
            if colour is not None:
                self.c[q] = colour(x, z, y) if callable(colour) else colour
            if keep:
                self.kept[q] = True

    def flat(self, r: Rect, y: float, colour: Any = None, mode: str = "set", keep: bool = True) -> None:
        self.paint(r, lambda x, z: y, colour, mode, keep)

    def ellipse(self, cx: float, cz: float, rx: float, rz: float, y: float, colour: Any = None,
                mode: str = "max", keep: bool = False) -> None:
        def height(x: float, z: float) -> Optional[float]:
            return y if ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2 <= 1.0 else None
        self.paint(rect(cx - rx, cx + rx, cz - rz, cz + rz), height, colour, mode, keep)

    def slope(self, r: Rect, axis: str, y0: float, y1: float, colour: Any = None,
              mode: str = "set", keep: bool = True) -> None:
        """A ramp of steps along ``axis`` from ``y0`` at the low end of ``r``
        (lowest x or z) to ``y1`` at the other."""
        lo, hi = (r[0], r[1]) if axis == "x" else (r[2], r[3])
        n = max(1, int(round((hi - lo) / self.CELL)))

        def height(x: float, z: float) -> float:
            u = x if axis == "x" else z
            k = min(n - 1, max(0, int((u - lo) / self.CELL)))
            return round(y0 + (y1 - y0) * (k + 1.0) / (n + 1.0), 3)
        self.paint(r, height, colour, mode, keep)

    def dig(self, r: Rect) -> None:
        """No ground here: a stair or a ramp goes down through it."""
        for q, _x, _z in self.cells(r):
            self.hole[q] = True
            self.kept[q] = True

    def over(self, r: Rect, underside: float) -> None:
        """Ground with a tunnel under it: nothing of it hangs below ``underside``."""
        for q, _x, _z in self.cells(r):
            self.base[q] = underside
            self.kept[q] = True

    def keep(self, r: Rect) -> None:
        for q, _x, _z in self.cells(rect(r[0] - 2.4, r[1] + 2.4, r[2] - 2.4, r[3] + 2.4)):
            self.kept[q] = True

    # ------------------------------------------------------------ building
    def build(self, b: Area) -> None:
        n = self.n
        pieces: Dict[Tuple[float, float, str, bool], set] = {}
        for i in range(n):
            for k in range(n):
                q = self._i(i, k)
                if self.hole[q]:
                    continue
                y = self.h[q]
                low = y
                for di in (-1, 0, 1):
                    for dk in (-1, 0, 1):
                        ii, kk = i + di, k + dk
                        if 0 <= ii < n and 0 <= kk < n:
                            p = self._i(ii, kk)
                            low = min(low, -6.0 if self.hole[p] else self.h[p])
                drop = y - low
                floor = self.base[q] if self.base[q] is not None else -6.0
                colour = self.c[q]
                if drop <= 2.6:
                    foot = max(floor, y - max(2.0, drop + 0.2))
                    pieces.setdefault((foot, y, colour, True), set()).add((i, k))
                    continue
                cap = 0.8
                pieces.setdefault((round(y - cap, 3), y, colour, True), set()).add((i, k))
                foot = max(floor, low - 0.4)
                top = y - cap
                edge = math.floor(foot / 3.0) * 3.0 + 3.0
                y0 = foot
                while y0 < top - 1e-6:
                    y1 = min(edge, top)
                    if y1 - y0 > 1e-6:
                        pieces.setdefault((round(y0, 3), round(y1, 3), rock(y0), False), set()).add((i, k))
                    y0 = y1
                    edge += 3.0
        for (y0, y1, colour, cap), cells in sorted(pieces.items(), key=lambda e: e[0]):
            for r in self._cover(cells):
                if cap:
                    slab(b, r, y1, y1 - y0, colour, studs=True, material="grass")
                else:
                    slab(b, r, y1, y1 - y0, colour)

    def _cover(self, cells: set) -> List[Rect]:
        """Rectangles over a set of cells, the longest blocks first: from each
        corner still open, the wider of a run along x grown up z and a run
        along z grown up x."""
        left = set(cells)
        out: List[Rect] = []
        c, h = self.CELL, self.half

        def grow(i: int, k: int, along_x: bool) -> Tuple[int, int]:
            w = 1
            while ((i + w, k) if along_x else (i, k + w)) in left:
                w += 1
            d = 1
            while all(((i + u, k + d) if along_x else (i + d, k + u)) in left for u in range(w)):
                d += 1
            return (w, d) if along_x else (d, w)
        for cell in sorted(cells, key=lambda e: (e[1], e[0])):
            if cell not in left:
                continue
            i, k = cell
            w, d = max((grow(i, k, True), grow(i, k, False)), key=lambda e: e[0] * e[1])
            for u in range(w):
                for v in range(d):
                    left.discard((i + u, k + v))
            out.append((-h + i * c, -h + (i + w) * c, -h + k * c, -h + (k + d) * c))
        return out


def rock(y: float) -> str:
    """The colour of the rock at a height: a band every three units, plum in
    the wash and peach on the hilltops."""
    return ROCKS[max(0, min(len(ROCKS) - 1, int((y + 6.0) // 3.0)))]


# ================================================================= circles
class Round:
    """Circles laid in courses along z, so the walls, floors, glass and roofs
    of a round building all fit one another and leave no gap between them."""

    def __init__(self, cx: float, cz: float, band: float = 4.0, quant: float = 0.5):
        self.cx, self.cz, self.band, self.quant = cx, cz, band, quant

    def _half(self, r: float, mid: float) -> float:
        if mid >= r:
            return 0.0
        half = math.floor(math.sqrt(r * r - mid * mid) / self.quant) * self.quant
        return half if half >= self.quant * 2 else 0.0

    def _rows(self, r: float) -> Iterator[Tuple[float, float, float]]:
        n = int(math.ceil(r / self.band - 1e-6))
        for k in range(-n, n):
            mid = abs((k + 0.5) * self.band)
            if self._half(r, mid) > 0.0:
                yield self.cz + k * self.band, self.cz + (k + 1) * self.band, mid

    def _inner(self, r_out: float, r_in: float, mid: float) -> float:
        # never further in than leaves the next course something to lap onto
        beyond = self._half(r_out, mid + self.band)
        return max(0.0, min(self._half(r_in, mid), beyond - 1.0))

    def disc(self, r: float) -> List[Rect]:
        return [(self.cx - self._half(r, mid), self.cx + self._half(r, mid), z0, z1)
                for z0, z1, mid in self._rows(r)]

    def ring(self, r_out: float, r_in: float) -> List[Rect]:
        """The wall between two radii, tight all the way round."""
        out = []
        for z0, z1, mid in self._rows(r_out):
            a, c = self._half(r_out, mid), self._inner(r_out, r_in, mid)
            if c <= 0.0:
                out.append((self.cx - a, self.cx + a, z0, z1))
            else:
                out.append((self.cx - a, self.cx - c, z0, z1))
                out.append((self.cx + c, self.cx + a, z0, z1))
        return out

    def inside(self, r_out: float, r_in: float) -> List[Rect]:
        """Exactly what :meth:`ring` of the same two radii leaves in the middle."""
        out = []
        for z0, z1, mid in self._rows(r_out):
            c = self._inner(r_out, r_in, mid)
            if c > 0.0:
                out.append((self.cx - c, self.cx + c, z0, z1))
        return out


def _join(rects: Sequence[Rect]) -> List[Rect]:
    """Neighbouring courses of the same width glued into one."""
    out: List[Rect] = []
    for r in sorted(rects, key=lambda q: (q[0], q[1], q[2])):
        if out and abs(out[-1][0] - r[0]) < 1e-6 and abs(out[-1][1] - r[1]) < 1e-6 and \
                abs(out[-1][3] - r[2]) < 1e-6:
            out[-1] = (r[0], r[1], out[-1][2], r[3])
        else:
            out.append(r)
    return out


def _fill(b: Area, rects: Sequence[Rect], y0: float, y1: float, colour: str,
          holes: Sequence[Rect] = (), join: bool = True, **kw) -> None:
    """``rects`` from ``y0`` up to ``y1``, less ``holes``."""
    pieces: List[Rect] = []
    for r in rects:
        pieces += carve(r, list(holes)) if holes else [r]
    for r in (_join(pieces) if join else pieces):
        if r[1] - r[0] > 0.05 and r[3] - r[2] > 0.05:
            slab(b, r, y1, y1 - y0, colour, **kw)


def _fan(b: Area, cx: float, cz: float, r: float, y: float, n: int, size: Sequence[float],
         colours: Sequence[str], tilt: float = 0.0, skip: Sequence[Tuple[float, float]] = (), **kw) -> None:
    """``n`` blocks (a multiple of four) round a circle, each turned to face
    out, so they are only drawn: a rim, a skirt of roof panels, a ring of
    neon.  ``size`` is (along the rim, up, outwards), ``tilt`` drops the outer
    edge, ``skip`` leaves gaps ((angle, half width))."""
    for k in range(n):
        a = (k + 0.5) * math.tau / n
        if any(abs((a - s + math.pi) % math.tau - math.pi) < w for s, w in skip):
            continue
        b.box([cx + math.sin(a) * r, y, cz + math.cos(a) * r], list(size), colours[k % len(colours)],
              r=[tilt, a, 0.0], collide=False, **kw)


# ================================================================= fittings
GLOW = {N_GREEN: "ufo_glow_green", N_LIME: "ufo_glow_lime", N_PINK: "ufo_glow_pink", N_CYAN: "ufo_glow_cyan",
        N_AMBER: "ufo_glow_amber", N_RED: "ufo_glow_red", N_WHITE: "ufo_glow_white", N_VIOLET: "ufo_glow_violet"}
HALO = list(GLOW)
FACING = {"z+": (0.0, 1.0, 0.0), "z-": (0.0, -1.0, math.pi), "x+": (1.0, 0.0, math.pi / 2.0),
          "x-": (-1.0, 0.0, -math.pi / 2.0)}


def _light(b: Area, x: float, y: float, z: float, r: float, colour: str = N_GREEN, d: float = 0.0) -> None:
    """Light lying on the ground (``y`` the ground's height), ``r`` across
    each way (``d`` along z if that is different): a print with soft edges
    and nothing else, so it fades out like light does."""
    # (as good as no thickness: the print would run round its side as well)
    part = b.cyl([x, y + 0.062, z], [r * 2.0, 0.004, (d or r) * 2.0], colour, material="neon", alpha=-1.0,
                 decal=GLOW[colour], collide=False)
    part["dw"] = 1


def _spill(b: Area, x: float, y: float, z: float, w: float, h: float, facing: str, colour: str = N_PINK) -> None:
    """Light spilt round a sign: a soft print standing behind it, bigger than
    it is, so its edges glow and it does not."""
    part = b.cyl([x, y, z], [w, 0.01, h] if facing[0] == "z" else [h, 0.01, w], colour, material="neon", alpha=-1.0,
                 decal=GLOW[colour], collide=False,
                 r=[math.pi / 2.0, 0.0, 0.0] if facing[0] == "z" else [0.0, 0.0, math.pi / 2.0])
    part["dw"] = 1


def _glow(b: Area, area: Rect, y: float, colour: str) -> None:
    """The same over a rectangle: what falls out of a door or a window."""
    _light(b, (area[0] + area[1]) / 2.0, y, (area[2] + area[3]) / 2.0, (area[1] - area[0]) / 2.0, colour,
           (area[3] - area[2]) / 2.0)


def _halo(b: Area, x: float, y: float, z: float, r: float, colour: str = N_GREEN) -> None:
    """The bloom round a lamp: every one of them is drawn by one rig, turned
    to whoever is looking."""
    b.halos.append((x, y, z, r, HALO.index(colour)))


def _pool(b: Area, x: float, y: float, z: float, r: float, colour: str) -> None:
    """A pool of light that lies across a kerb or a step: the lamps' rig draws
    those, since there is not floor under all of them."""
    b.pools.append((x, y, z, r, HALO.index(colour)))


def _print(b: Area, area: Rect, y: float, painter: str, colour: str = WHITE, lit: bool = False) -> None:
    """A pattern laid over a floor (a carpet, a mosaic, a painted sign)."""
    slab(b, area, y + 0.06, 0.06, colour, collide=False, decal=painter,
         **({"material": "neon"} if lit else {}))["dw"] = 1


def _neon(b: Area, x: float, y: float, z: float, w: float, h: float, text: str, facing: str,
          ink: str = N_GREEN, rim: str = N_PINK, bg: str = INK, painter: str = "") -> None:
    """A lit sign on a wall whose face is at (x, z): a dark box, a face that
    glows in the dark, a tube of neon round it.  ``text`` is painted (a bar
    in it starts a new print: one is only so sharp), or, with a star in front,
    set in the sign-writer's letters, a stroke for each new line; ``painter``
    puts a picture there instead."""
    dx, dz, turn = FACING[facing]
    b.box([x + dx * 0.3, y, z + dz * 0.3], [w, h, 0.6], bg, r=[0.0, turn, 0.0])
    if text.startswith("*") and not painter:
        rows = text[1:].split("/")
        size = min((h - 0.7) / len(rows) * 0.92,
                   (w - 1.0) / max(sum(0.86 * (0.5 if ch == " " else 1.0) for ch in r) for r in rows))
        for k, row in enumerate(rows):
            _letters(b, x + dx * 0.6, y + ((len(rows) - 1) / 2.0 - k) * (h - 0.7) / len(rows), z + dz * 0.6, row, size,
                     facing, ink)
    bits = [""] if painter else ([] if text.startswith("*") else text.split("|"))
    part = (w - 0.7) / max(1, len(bits))
    run = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    for k, bit in enumerate(bits):
        off = (k - (len(bits) - 1) / 2.0) * part
        b.box([x + dx * 0.66 + run[0] * off, y, z + dz * 0.66 + run[1] * off], [part, h - 0.7, 0.12], bg,
              r=[0.0, turn, 0.0],
              material="neon", collide=False, decal=painter or sign_decal(bit, bg, ink, part / (h - 0.7)))
    for sy in (-1.0, 1.0):
        b.box([x + dx * 0.64, y + sy * (h / 2.0 - 0.1), z + dz * 0.64], [w + 0.1, 0.32, 0.3], rim, r=[0.0, turn, 0.0],
              material="neon", collide=False)
    for sx in (-1.0, 1.0):
        off = sx * (w / 2.0 - 0.1)
        b.box([x + dx * 0.64 + (off if dz else 0.0), y, z + dz * 0.64 + (off if dx else 0.0)], [0.32, h - 0.52, 0.3],
              rim,
              r=[0.0, turn, 0.0], material="neon", collide=False)


def _letters(b: Area, x: float, y: float, z: float, text: str, h: float, facing: str, ink: str = N_GREEN,
             backs: bool = False) -> float:
    """A name in lit letters, a plate to each, against whatever is at (x, z).
    Every sign in town is cut from the one alphabet: the plate is dark, the
    letter is a hole in it, and what shines through is the part's own colour.
    ``backs`` for a sign that stands in the open.  Returns its length."""
    run = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    dx, dz, turn = FACING[facing]
    pitch = h * 0.86
    width = pitch - h * 0.08
    steps = [pitch * (0.5 if ch == " " else 1.0) for ch in text]
    at = -sum(steps) / 2.0
    for ch, step in zip(text, steps):
        if ch != " ":
            u = at + step / 2.0
            b.box([x + run[0] * u + dx * 0.16, y, z + run[1] * u + dz * 0.16], [width, h, 0.32], ink,
                  r=[0.0, turn, 0.0], material="neon", decal="ufo_l_" + ch)
            if backs:
                b.box([x + run[0] * u - dx * 0.08, y, z + run[1] * u - dz * 0.08], [width + 0.1, h + 0.1, 0.16], INK,
                      r=[0.0, turn, 0.0])
        at += step
    return sum(steps)


def _lamp(b: Area, x: float, z: float, y: float = 0.0, h: float = 10.0, face: str = "z-",
          colour: str = N_GREEN, pool: float = 12.0) -> None:
    """The town's street lamps: a little green man's head on every post."""
    b.cyl([x, y + 0.5, z], [2.4, 1.0, 2.4], INK)
    b.cyl([x, y + h / 2.0, z], [0.9, h, 0.9], INK, material="metal")
    b.box([x, y + h + 0.3, z], [1.4, 0.6, 1.4], CHROME_DARK, material="metal")
    b.add("egg", [x, y + h + 2.4, z], [3.4, 4.2, 3.0], colour, r=[math.pi, 0.0, 0.0], material="neon", collide=False)
    dx, dz = {"z-": (0, -1), "z+": (0, 1), "x-": (-1, 0), "x+": (1, 0)}[face]
    for s in (-1, 1):
        ex, ez = (x + s * 0.72, z + dz * 1.18) if dz else (x + dx * 1.38, z + s * 0.66)
        b.sphere([ex, y + h + 2.55, ez], [0.95 if dz else 0.5, 1.5, 0.5 if dz else 0.95], EYE, collide=False,
                 r=[0.0, 0.0, s * 0.42] if dz else [s * -0.42 * dx, 0.0, 0.0])
    if pool < 0.0:
        _pool(b, x, y, z, -pool, colour)
    else:
        _light(b, x, y, z, pool, colour)
    _halo(b, x, y + h + 2.4, z, 6.5, colour)


def _bulb(b: Area, x: float, y: float, z: float, colour: str = N_AMBER, r: float = 0.9, halo: float = 3.0) -> None:
    """A bare bulb (it wants something to hang off)."""
    b.sphere([x, y, z], [r, r, r], colour, material="neon", collide=False)
    if halo:
        _halo(b, x, y, z, halo, colour)


def _cactus(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0, k: int = 0, bloom: str = "") -> None:
    """A saguaro in blocks: the trunk, one to three arms, a flower on top."""
    h = (9.0 + (k * 7 % 5) * 1.4) * s
    w = 2.0 * s
    b.box([x, y + h / 2.0, z], [w, h, w], CACTUS)
    b.box([x, y + h + 0.35 * s, z], [w * 0.7, 0.7 * s, w * 0.7], CACTUS_HI)
    arms = [(1, 0.45), (-1, 0.6), (1, 0.7)][:1 + k % 3]
    for j, (side, f) in enumerate(arms):
        ay = y + h * f
        up = h * (0.26 + 0.05 * j)
        off = w / 2.0 + 0.8 * s
        if (k + j) % 2:
            b.box([x + side * off, ay, z], [1.6 * s, 1.4 * s, 1.4 * s], CACTUS)
            b.box([x + side * (off + 1.5 * s), ay + up / 2.0 - 0.7 * s, z], [1.4 * s, up, 1.4 * s], CACTUS_HI)
        else:
            b.box([x, ay, z + side * off], [1.4 * s, 1.4 * s, 1.6 * s], CACTUS)
            b.box([x, ay + up / 2.0 - 0.7 * s, z + side * (off + 1.5 * s)], [1.4 * s, up, 1.4 * s], CACTUS_HI)
    if bloom:
        b.box([x, y + h + 1.0 * s, z], [0.9 * s, 0.6 * s, 0.9 * s], bloom, material="neon")


def _agave(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0, colour: str = "#5a9a94") -> None:
    """An agave: a rosette of spikes (the small solid heart is what stops you)."""
    b.box([x, y + 0.7 * s, z], [1.8 * s, 1.4 * s, 1.8 * s], colour)
    for j in range(6):
        a = j * math.pi / 3.0 + 0.2
        b.cone([x + math.sin(a) * 1.3 * s, y + 1.3 * s, z + math.cos(a) * 1.3 * s], [0.95 * s, 3.4 * s, 0.95 * s],
               colour, r=[0.75, a, 0.0], collide=False)


def _boulder(b: Area, x: float, z: float, y: float = 0.0, s: float = 1.0, k: int = 0) -> None:
    """Rock in two or three blocks, bands and all."""
    w, d = (4.0 + k % 3) * s, (3.4 + (k * 5) % 3) * s
    b.box([x, y + 1.1 * s, z], [w, 2.2 * s, d], ROCKS[3 + k % 3])
    b.box([x + 0.4 * s, y + 2.9 * s, z - 0.3 * s], [w * 0.7, 1.4 * s, d * 0.7], ROCKS[5 + k % 3])


def _hoodoo(b: Area, x: float, z: float, y: float, h: float, k: int = 0) -> None:
    """A hoodoo: a stack of worn rock with a cap too big for it."""
    n = max(3, int(h // 4))
    dy = h / n
    for j in range(n):
        u = j / float(n)
        w = [6.4, 4.8, 4.2, 5.2, 3.8, 4.6][(j + k) % 6] * (1.05 - 0.25 * u)
        off = ((j * 3 + k) % 3 - 1) * 0.35
        b.box([x + off, y + dy * (j + 0.5), z - off], [w, dy, w * 0.92], ROCKS[min(12, 3 + j + k % 2)])
    b.box([x + 0.3, y + h + 1.1, z], [8.2, 2.2, 7.4], ROCKS[min(13, 5 + n)])
    b.box([x - 0.4, y + h + 2.8, z + 0.3], [5.0, 1.2, 4.6], ROCKS[min(13, 6 + n)])


def _sign(b: Area, x: float, y: float, z: float, w: float, h: float, text: str, facing: str,
          bg: str = INK, ink: str = N_GREEN, colour: str = "") -> None:
    wall_sign(b, x, y, z, w, h, sign_decal(text, bg, ink, w / h), facing, colour or bg)


def _poster(b: Area, x: float, y: float, z: float, w: float, h: float, painter: str, facing: str,
            colour: str = WHITE, lit: bool = False) -> None:
    """A picture on a wall: its middle a hair proud of the wall at (x, z)."""
    turn = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}[facing]
    out = {"z+": (0.0, 0.05), "z-": (0.0, -0.05), "x+": (0.05, 0.0), "x-": (-0.05, 0.0)}[facing]
    b.box([x + out[0], y, z + out[1]], [w, h, 0.1], colour, r=[0.0, turn, 0.0], decal=painter, collide=False,
          **({"material": "neon"} if lit else {}))


# ================================================================ the land
def _drift(x: float, z: float) -> float:
    """Long soft waves across the whole desert, about -1.9..1.9."""
    x, z = 10.0 * math.floor(x / 10.0) + 5.0, 10.0 * math.floor(z / 10.0) + 5.0
    return math.sin(x * 0.041 + 1.3) * math.cos(z * 0.037 - 0.6) + 0.55 * math.sin((x + z) * 0.023 + 2.0) + \
        0.35 * math.sin(x * 0.11 - z * 0.09)


# the ground's colours, light and dark, by neighbourhood (the first that holds a cell)
ZONES: List[Tuple[Rect, Tuple[str, str, str]]] = [
    (rect(-122.0, -60.0, 118.0, 280.0), ("#5f8f74", "#6b9c7e", "#53816a")),        # the farm's grass
    (rect(-280.0, -92.0, -95.0, 57.0), ("#b096a4", "#bda4b0", "#a28a9a")),         # the midway's sawdust
    (rect(112.0, 280.0, -95.0, 112.0), ("#8c94b8", "#98a0c4", "#8088ac")),         # the government's gravel
    (rect(150.0, 280.0, -250.0, -138.0), ("#c08a86", "#cc9890", "#b27e80")),       # the motel's pink
    (rect(-60.0, 104.0, -112.0, -26.0), ("#9a96b8", "#a6a2c4", "#8e8aac")),        # downtown
]


def _tones(x: float, z: float, y: float) -> str:
    """The sand is never one colour: long soft drifts of three."""
    v = _drift(x, z)
    k = 1 if v > 0.62 else (2 if v < -0.62 else 0)
    for r, colours in ZONES:
        if r[0] < x < r[1] and r[2] < z < r[3]:
            return colours[k]
    return (SAND, SAND_HI, SAND_LO)[k]


def pressed(x: float, z: float) -> bool:
    """The crop glyph: is the corn lying down at (x, z)?  A disc, two rings
    round it, spokes that never line up, and circles strung off it north and
    south like moons -- a maze with no dead end from inside, and from the
    hill across the way a drawing two hundred units long."""
    gx, gz = GLYPH
    dx, dz = x - gx, z - gz
    r = math.hypot(dx, dz)
    if r < 17.0 or 27.0 < r < 38.0 or 49.0 < r < 60.0:
        return True
    a = math.degrees(math.atan2(dx, dz)) % 360.0
    if r < 38.0 and any(abs(dx * math.cos(math.radians(k)) - dz * math.sin(math.radians(k))) < 5.1 and
                        abs((a - k + 180.0) % 360.0 - 180.0) < 90.0 for k in (0.0, 120.0, 240.0)):
        return True
    if 30.0 < r < 56.0 and any(abs(dx * math.cos(math.radians(k)) - dz * math.sin(math.radians(k))) < 5.1 and
                               abs((a - k + 180.0) % 360.0 - 180.0) < 90.0 for k in (90.0, 180.0, 270.0, 315.0)):
        return True
    # the moons: (centre, outer radius, core of standing corn)
    for mx, mz, out, core in ((0.0, 80.0, 18.0, 7.0), (0.0, -82.0, 18.0, 7.0), (52.0, 72.0, 13.0, 4.0),
                              (-55.0, 72.0, 13.0, 4.0), (52.0, -72.0, 13.0, 4.0), (-55.0, -72.0, 13.0, 4.0)):
        d = math.hypot(dx - mx, dz - mz)
        if d < out:
            return d > core
    # what strings them together, and the ways out: east to the farm, south to the midway
    for x0, x1, z0, z1 in ((-5.1, 5.1, 54.0, 64.0), (-5.1, 5.1, -66.0, -54.0), (12.0, 44.0, 70.0, 80.1),
                           (-46.0, -12.0, 70.0, 80.1), (12.0, 44.0, -80.1, -70.0), (-46.0, -12.0, -80.1, -70.0),
                           (54.0, 90.0, -5.1, 5.1), (60.0, 90.0, 67.0, 77.1), (60.0, 90.0, -77.1, -67.0),
                           (-5.1, 5.1, -120.0, -96.0), (-60.1, -50.0, -120.0, -80.0), (-60.1, -50.0, -64.0, -30.0),
                           (-60.1, -50.0, 30.0, 64.0)):
        if x0 < dx < x1 and z0 < dz < z1:
            return True
    return False


def _crater_y(x: float, z: float) -> Optional[float]:
    """The crater's shape: the floor, seven steps of two up to the rim, the
    rim's walk, and the long slope of what it threw out."""
    r = math.hypot(x - CRATER[0], z - CRATER[1])
    if r < BOWL:
        return CRATER_FLOOR
    if r < RIM_IN:
        return CRATER_FLOOR + 2.0 * (int((r - BOWL) / 5.0) + 1)
    if r < RIM_OUT:
        return RIM_Y
    if r < FOOT:
        return RIM_Y - 1.8 * (int((r - RIM_OUT) / 5.0) + 1)
    return None


def _land(rng: random.Random) -> Land:
    """Every hill, hole, terrace and ramp of the place, painted in order."""
    t = Land()
    whole = rect(-HALF, HALF, -HALF, HALF)
    t.paint(whole, lambda x, z: 0.0, _tones)

    # ---- the hillside of corn: a step and a half every ten units west, its
    # south flank coming down in steps to the midway
    def corn(x: float, z: float) -> Optional[float]:
        west = 1.5 * int(max(0.0, -120.0 - x) // 10.0 + 1) if x < -120.0 else 0.0
        south = 2.0 * int(max(0.0, z - 55.0) // 5.0)
        return min(west, south) if west > 0 and south > 0 else None
    def soil(x: float, z: float, y: float) -> str:
        if FIELD[0] < x < FIELD[1] and FIELD[2] < z < FIELD[3]:
            return STRAW_LO if pressed(x, z) else CORN_SOIL
        return _tones(x, z, y)
    t.paint(rect(-HALF, -120.0, 55.0, HALF), corn, soil, "max")
    t.paint(rect(FIELD[1], -120.0, 60.0, FIELD[3]), lambda x, z: 0.0, _tones)

    # ---- the observatory's hill, six terraces of six
    hx, hz = HILL
    for k, (rx, rz, dz) in enumerate(((112.0, 80.0, -4.0), (97.0, 70.0, -2.0), (84.0, 57.0, 0.0),
                                      (70.0, 45.0, 0.0), (58.0, 37.0, 0.0), (47.0, 29.0, 0.0))):
        t.ellipse(hx, hz + dz, rx, rz, 6.0 * (k + 1), SAND_HI if k % 2 else SAND)
    # ---- the array's mesa
    t.ellipse(232.0, 214.0, 74.0, 88.0, 6.0, SAND)
    t.ellipse(236.0, 216.0, 68.0, 80.0, 12.0, SAND_HI)
    t.ellipse(240.0, 224.0, 60.0, 64.0, 18.0, SAND)
    # ---- the trailer park's mesa
    t.ellipse(-225.0, -190.0, 88.0, 50.0, 6.0, SAND_WARM)
    t.flat(rect(-280.0, -150.0, -240.0, -145.0), 6.0, SAND_WARM, "max", keep=False)

    # ---- the wash: a dry river wandering across the whole town
    def wash(x: float) -> float:
        if x < -60.0:
            return -112.0 + 5.0 * math.sin((x + 60.0) * 0.03)
        if x < 100.0:
            return -124.5
        return -124.5 + min(1.0, (x - 100.0) / 50.0) * 12.0 + 4.0 * math.sin((x - 150.0) * 0.045)

    def bed(x: float, z: float) -> Optional[float]:
        d = abs(z - wash(x))
        return WASH_Y if d < 8.0 else (WASH_Y / 2.0 if d < 13.0 else None)
    t.paint(rect(-HALF, HALF, -145.0, -90.0), bed, lambda x, z, y: DUST if y < -3 else SAND_LO, "set")

    # ---- the crater, over whatever was there
    def rings(x: float, z: float, y: float) -> str:
        r = math.hypot(x - CRATER[0], z - CRATER[1])
        if r < BOWL:
            return CHAR
        if r < RIM_IN:
            return SAND_LO if int((r - BOWL) / 5.0) % 2 else SAND
        return SAND_HI if r < RIM_OUT else _tones(x, z, y)
    bowl = rect(CRATER[0] - FOOT, CRATER[0] + FOOT, CRATER[1] - FOOT, CRATER[1] + FOOT)

    def scoop(x: float, z: float) -> Optional[float]:
        return _crater_y(x, z) if math.hypot(x - CRATER[0], z - CRATER[1]) < RIM_OUT else None
    t.paint(bowl, _crater_y, rings, "max")
    t.paint(bowl, scoop, rings, "set", keep=True)

    # ---- the ways up.  The stage's terrace and the stairs' feet are cut flat;
    # the ramps are the land itself, a step at a time
    t.flat(STAGE, STAGE_Y, SAND_HI)
    t.flat(rect(5.0, 35.0, 130.0, 145.0), RIM_Y, PAVER)                                   # the aisle from the rim
    t.flat(rect(5.0, 35.0, 145.0, 150.0), 10.5, PAVER)
    t.slope(rect(-50.0, -35.0, 180.0, 220.0), "z", STAGE_Y, 24.0, PAVER)                  # the west road to y 24
    t.flat(rect(-50.0, -5.0, 220.0, 235.0), 24.0, PAVER)
    t.flat(rect(80.0, 105.0, 155.0, 170.0), 6.0, SAND)
    t.flat(rect(105.0, 125.0, 155.0, 170.0), 0.0, SAND)
    t.flat(rect(85.0, 120.0, 220.0, 235.0), 24.0, PAVER)                                  # the saddle's head
    t.slope(rect(120.0, 175.0, 220.0, 235.0), "x", 24.0, 18.0, PAVER)                     # the saddle to the mesa
    t.flat(rect(175.0, 185.0, 220.0, 235.0), 18.0, PAVER)
    t.slope(rect(190.0, 210.0, 100.0, 150.0), "z", 0.0, 12.0, PAVER)                      # the array's ramp
    t.slope(rect(215.0, 230.0, 145.0, 170.0), "z", 12.0, 18.0, PAVER)
    t.slope(rect(-150.0, -130.0, -200.0, -180.0), "x", 6.0, 0.0, PAVER_DARK)              # the trailers' drive
    t.slope(rect(-240.0, -220.0, -250.0, -240.0), "z", 0.8, 6.0, PAVER_DARK)              # and their two back steps
    t.slope(rect(-205.0, -185.0, -145.0, -130.0), "z", 6.0, 0.0, PAVER_DARK)
    # ---- the midway: a street with broad steps up to a terrace, the
    # cow-rousel's knoll on top of that, and a pit for the bumper saucers
    step = "#8f7a94"
    t.flat(rect(-270.0, -105.0, -25.0, 50.0), MID_Y, _tones)
    t.flat(rect(-270.0, -105.0, -30.0, -25.0), 1.6, step)
    t.flat(rect(-270.0, -105.0, -35.0, -30.0), 0.8, step)
    t.flat(rect(-110.0, -105.0, -30.0, 50.0), 0.8, step)
    t.flat(rect(-115.0, -110.0, -30.0, 50.0), 1.6, step)
    t.flat(rect(-270.0, -215.0, -20.0, 45.0), 3.2, step)
    t.flat(rect(-265.0, -220.0, -15.0, 40.0), 4.0, step)
    t.flat(rect(-260.0, -225.0, -10.0, 35.0), COW_Y, _tones)
    t.flat(ARENA, -1.6, "#5a4a80")
    t.flat(rect(ARENA[0] + 5.0, ARENA[1] - 5.0, ARENA[2] + 5.0, ARENA[3] - 5.0), -3.2, "#3a3466")
    # ---- a low mound for the ring of fridges, and the motel's pool: a
    # planet with a ring round it, sunk in a raised terrace
    for r, y in ((33.0, 0.8), (28.0, 1.6), (23.0, 2.4)):
        t.ellipse(HENGE[0], HENGE[1], r, r, y, "#8a9a80" if y != 1.6 else "#96a68a", keep=True)
    t.ellipse(POOL[0], POOL[1], 36.0, 26.0, 0.8, "#e0c8b8", keep=True)
    t.ellipse(POOL[0], POOL[1], 16.0, 16.0, -1.2, "#2a8a9a", mode="min", keep=True)
    # ---- the highway on its bank
    t.flat(rect(-HALF, HALF, -280.0, -275.0), 1.2, SAND_LO)
    t.flat(rect(-HALF, HALF, -275.0, -255.0), 1.6, SAND_LO)
    t.flat(rect(-HALF, HALF, -255.0, -250.0), 0.8, SAND_LO)
    # ---- floors kept level for what stands on them
    for r in (rect(-60.0, 110.0, -250.0, -138.0), rect(-105.0, 130.0, -110.0, -30.0),
              rect(110.0, 265.0, -245.0, -138.0),
              rect(120.0, 270.0, -92.0, 100.0), rect(-275.0, -92.0, -94.0, 52.0), rect(-122.0, -72.0, 128.0, 270.0),
              rect(-122.0, -50.0, -250.0, -205.0), rect(-110.0, -66.0, 62.0, 106.0), rect(124.0, 240.0, 100.0, 122.0)):
        for q, _x, _z in t.cells(r):
            t.kept[q] = True
    # ---- and everywhere nobody has claimed, low dunes
    def dune(x: float, z: float) -> Optional[float]:
        v = math.sin(x * 0.075 + 0.8) * math.sin(z * 0.083 + 1.9) + 0.4 * math.sin((x - z) * 0.05)
        return 1.6 if v > 0.75 else (0.8 if v > 0.42 else None)
    for q, x, z in t.cells(whole):
        if t.kept[q] or t.h[q] != 0.0:
            continue
        y = dune(x, z)
        if y is not None:
            t.h[q] = y
    return t


def _under_land(t: Land) -> None:
    """What Area Whatever takes out of the ground over it: the stair from the
    janitor's closet, the truck ramp in the shed, and the roof of the tunnel
    that comes out in the crater's side."""
    t.dig(rect(150.0, 190.0, 5.0, 20.0))
    t.dig(RAMP)
    z0, z1 = TUNNEL[0] - 2.5, TUNNEL[1] + 2.5
    # an open cutting through the bowl's steps, then a roof from the rim on
    t.flat(rect(45.0, 80.0, z0, z1), CRATER_FLOOR, CHAR)
    t.over(rect(80.0, 95.0, z0, z1), 6.0)
    t.over(rect(95.0, 105.0, z0, z1), 1.0)
    t.over(rect(105.0, 125.0, z0, z1), -3.0)


# ============================================================ the far country
def _horizon(b: Area, t: Land, rng: random.Random) -> None:
    """The edge of the world: a bank of banded rock all round, too high to
    jump, and past it no wall at all -- the desert going on, dunes and
    buttes and mesas out to where the sky starts.  What keeps you in above the
    bank cannot be seen."""
    h, m = HALF, 16.0
    # the bank, a block at a time, each a foot of rock with a cap of sand
    for side in ("z-", "z+", "x-", "x+"):
        along_x = side[0] == "z"
        sign = -1.0 if side[1] == "-" else 1.0
        u = -h - (m if along_x else 0.0)
        end = h + (m if along_x else 0.0)
        k = 0
        while u < end - 0.01:
            w = min(rng.choice((20.0, 25.0, 30.0)), end - u)
            if end - u - w < 12.0:
                w = end - u
            mid = u + w / 2.0
            x, z = (mid, sign * (h - 2.5)) if along_x else (sign * (h - 2.5), mid)
            ground = max(t.at(max(-h, min(h, x + d)), z) if along_x else t.at(x, max(-h, min(h, z + d)))
                         for d in (-w / 2.0 + 1.0, 0.0, w / 2.0 - 1.0))
            top = ground + rng.uniform(11.5, 17.0)
            if side == "z+" and -125.0 < mid < -40.0:
                top = ground + 10.5                   # low at the pasture, so the cows can be seen
            deep = m + rng.uniform(0.0, 5.0)
            y = -2.0
            j = 0
            while y < top - 0.01:
                y1 = min(top, y + rng.uniform(3.6, 5.6)) if top - y > 6.0 else top
                inset = 0.35 * (j % 2) + 0.12 * (k % 3)
                size = [w, y1 - y, deep - inset] if along_x else [deep - inset, y1 - y, w]
                off = h + inset + (deep - inset) / 2.0
                b.box([mid, (y + y1) / 2.0, sign * off] if along_x else [sign * off, (y + y1) / 2.0, mid], size,
                      _tones(x, z, 0) if y1 >= top - 0.01 and top - y < 6.0 else rock(max(0.0, y)))
                y = y1
                j += 1
            u += w
            k += 1
    for side in ("z-", "z+", "x-", "x+"):
        sign = -1.0 if side[1] == "-" else 1.0
        if side[0] == "z":
            b.box([0.0, 60.0, sign * (h + 7.0)], [2 * h + 28.0, 100.0, 12.0], SAND, alpha=0.0)
        else:
            b.box([sign * (h + 7.0), 60.0, 0.0], [12.0, 100.0, 2 * h + 1.7], SAND, alpha=0.0)
    # the plain beyond, stepping up and away
    for k, (r0, r1, y) in enumerate(((h + m, 380.0, 4.0), (380.0, 520.0, 9.0), (520.0, 760.0, 15.0))):
        for r in carve(rect(-r1, r1, -r1, r1), [rect(-r0, r0, -r0, r0)]):
            if k == 0 and r[2] > h:                    # the pasture has this side
                continue
            slab(b, r, y, 5.0 + y, [SAND, SAND_LO, "#5b558a"][k], collide=False)
    # buttes and mesas on it, tall ones far off
    for k in range(34):
        a = (k + rng.uniform(-0.3, 0.3)) / 34.0 * math.tau
        d = rng.uniform(430.0, 640.0) / max(abs(math.sin(a)), abs(math.cos(a))) ** 0.6
        x, z = math.sin(a) * d, math.cos(a) * d
        if z > 280.0 and -190.0 < x < 30.0:
            d = 700.0
            x, z = math.sin(a) * d, math.cos(a) * d
        wide, tall = rng.uniform(46.0, 120.0), rng.uniform(34.0, 92.0)
        if k % 5 == 0:
            wide, tall = rng.uniform(18.0, 30.0), rng.uniform(80.0, 128.0)
        n = 4
        for j in range(n):
            f = 1.0 - 0.13 * j - (0.12 if j else 0.0)
            c = ["#33284f", "#40305a", "#4d3a64", "#5c466f"][j]
            b.box([x + j * 0.7, 9.0 + tall * (j + 0.5) / n, z - j * 0.6],
                  [wide * f, tall / n, wide * f * 0.8], c, collide=False)
    # Pruitt's pasture, rising away behind the farm
    for k in range(5):
        slab(b, rect(-250.0 + k * 9.0, 60.0 - k * 12.0, h + m + k * 26.0, h + m + (k + 1) * 26.0 if k < 4 else 520.0),
             8.0 + k * 5.0, 12.0 + k * 5.0, ["#4a7a4c", "#548752"][k % 2], collide=False, studs=True, material="grass")
    for r in carve(rect(-380.0, 380.0, h + m, 380.0), [rect(-250.0, 60.0, h + m, 380.0)]):
        slab(b, r, 4.0, 9.0, SAND, collide=False)


# ============================================================== the diner
def _diner(b: Area, s: Surfaces) -> None:
    """The Flying Saucer Diner, the safe room: a round chrome saucer on eight
    legs.  Inside, the counter goes round the pie tower under the glass dome;
    outside, a deck goes round the lot, and three ramps come down off it."""
    cx, cz = DINER
    F, roof = DECK_Y, DINER_ROOF
    ring4, ring2 = Round(cx, cz, 4.0), Round(cx, cz, 2.0)
    s.reserve(rect(cx - 49.0, cx + 49.0, cz - 48.0, cz + 48.0))
    # ---- underneath: the belly, the legs, the light it stands in
    b.add("hemi", [cx, 9.6 - 4.0, cz], [74.0, 8.0, 74.0], HULL, r=[math.pi, 0.0, 0.0], material="metal", collide=False)
    _fill(b, ring4.disc(34.0), 5.0, 9.6, HULL, alpha=0.0)
    _fill(b, ring4.disc(20.0), 2.4, 5.0, HULL, alpha=0.0)
    for k in range(8):
        a = (k + 0.5) * math.tau / 8.0
        x, z = cx + math.sin(a) * 42.0, cz + math.cos(a) * 42.0
        b.cyl([x, 0.4, z], [6.0, 0.8, 6.0], CHROME_DARK, material="metal")
        b.cyl([x, 0.8 + 4.4, z], [2.6, 8.8, 2.6], CHROME, material="metal")
        for y in (3.4, 6.8):
            b.cyl([x, y, z], [3.0, 0.5, 3.0], N_PINK, material="neon", collide=False)
    _light(b, cx, 0.0, cz, 62.0, N_GREEN)
    _light(b, cx, 0.02, cz, 34.0, N_LIME)
    _fan(b, cx, cz, 39.0, 9.45, 32, (7.0, 0.3, 0.8), (N_CYAN,), material="neon")
    # ---- the deck, its chrome edge, its rail, the three ramps
    ways = [rect(cx - 9.0, cx + 9.0, cz + 40.0, cz + 50.0), rect(cx + 40.0, cx + 50.0, cz - 5.0, cz + 5.0),
            rect(cx - 50.0, cx - 40.0, cz - 5.0, cz + 5.0)]
    _fill(b, ring4.disc(48.0), F - 1.4, F, "#aeb7d8", studs=True)
    gaps = ((0.0, 0.24), (math.pi / 2.0, 0.16), (-math.pi / 2.0, 0.16))
    _fan(b, cx, cz, 48.4, F - 0.9, 48, (6.5, 2.2, 1.8), (CHROME,), skip=gaps, material="metal")
    _fan(b, cx, cz, 49.2, F - 0.9, 48, (6.5, 0.5, 0.5), (N_PINK,), skip=gaps, material="neon")
    _fill(b, ring2.ring(46.0, 45.2), F, F + 2.4, WHITE, holes=ways)
    _gangway(b, s)
    flight(b, "x", cx + 66.0, cx + 48.0, cz - 5.0, cz + 5.0, 0.0, F, PAVER, fill=0.0, lights=N_GREEN)
    flight(b, "x", cx - 66.0, cx - 48.0, cz - 5.0, cz + 5.0, 0.0, F, PAVER, fill=0.0, lights=N_GREEN)
    # ---- the walls: a band of teal, a band of glass all the way round, a band
    # of cream; doors north, east and west
    doors = [rect(cx - 5.0, cx + 5.0, cz + 26.0, cz + 40.0), rect(cx + 26.0, cx + 40.0, cz - 4.0, cz + 4.0),
             rect(cx - 40.0, cx - 26.0, cz - 4.0, cz + 4.0)]
    shell = ring4.ring(37.0, 34.5)
    _fill(b, shell, F, F + 3.2, TEAL, holes=doors)
    _fill(b, shell, F + 3.2, F + 9.2, "#a8ecf4", holes=doors, material="glass", alpha=0.24)
    _fill(b, shell, F + 9.2, F + 11.4, CREAM)
    for k in range(16):
        a = (k + 0.5) * math.tau / 16.0
        b.box([cx + math.sin(a) * 35.7, F + 6.2, cz + math.cos(a) * 35.7], [1.1, 6.0, 1.1], CHROME, material="metal")
    _fan(b, cx, cz, 37.6, F + 3.1, 48, (5.1, 0.5, 0.5), (N_CYAN,), skip=((0.0, 0.16), (math.pi / 2.0, 0.13),
                                                                       (-math.pi / 2.0, 0.13)), material="neon")
    # ---- the floor: a checkerboard
    for x0, x1, z0, z1 in ring4.inside(37.0, 34.5):
        row = int(math.floor((z0 - cz) / 8.0 + 1e-6))
        x = cx - 40.0
        while x < cx + 40.0:
            a, c = max(x0, x), min(x1, x + 8.0)
            if c - a > 0.2:
                odd = (int((x - cx) // 8.0) + row) % 2
                slab(b, rect(a, c, z0, z1), F + FLOOR, FLOOR, "#d5455a" if odd else "#e9edf6")
            x += 8.0
    # ---- the roof: a deck you can stand on round the dome, the stair up
    # through its hatch, and the brim (panels to look at, courses to land on)
    hatch = rect(cx - 6.0, cx + 12.0, cz - 26.0, cz - 20.0)
    well = ring4.disc(12.0)
    _fill(b, ring4.disc(37.0), F + 11.4, roof, CHROME, holes=[hatch] + well, studs=True, material="metal")
    _fill(b, ring4.ring(43.0, 37.0), 20.9, 21.9, WHITE)
    _fill(b, ring4.ring(48.0, 43.0), 19.9, 20.9, WHITE)
    _fan(b, cx, cz, 43.2, 22.3, 48, (6.5, 0.5, 13.0), (CHROME, "#dfe6f6", CHROME, TURQ), tilt=0.235, material="metal")
    _fan(b, cx, cz, 49.7, 20.9, 48, (6.6, 0.6, 0.6), (N_GREEN,), material="neon")
    _fan(b, cx, cz, 45.6, 19.86, 40, (1.3, 0.3, 1.3), (N_AMBER, N_WHITE), material="neon")
    _fan(b, cx, cz, 40.2, 20.84, 28, (0.6, 0.3, 5.4), (TURQ, PINK, LEMON, WHITE))
    _fill(b, ring2.ring(36.6, 35.8), roof, roof + 2.2, WHITE)
    for z in (cz - 26.3, cz - 19.7):
        b.box([cx + 3.0, roof + 1.1, z], [18.0, 2.2, 0.6], TEAL)
    b.box([cx - 6.3, roof + 1.1, cz - 23.0], [0.6, 2.2, 7.2], TEAL)
    flight(b, "x", cx - 12.0, cx + 12.0, cz - 26.0, cz - 20.0, F + FLOOR, roof, CHROME_DARK, fill=F + FLOOR,
           lights=N_CYAN)
    # the dome over the counter: glass to see the sky by, and solid
    b.add("hemi", [cx, roof + 7.0, cz], [28.0, 14.0, 28.0], "#8affc4", material="glass", alpha=0.26, collide=False)
    _fan(b, cx, cz, 13.6, roof + 0.5, 24, (3.7, 1.0, 1.4), (CHROME_DARK,), material="metal")
    _fan(b, cx, cz, 14.5, roof + 0.6, 24, (3.9, 0.4, 0.4), (N_GREEN,), material="neon")
    _fill(b, ring4.disc(13.5), roof, roof + 8.0, CHROME, alpha=0.0)
    _fill(b, ring4.disc(9.0), roof + 8.0, roof + 13.5, CHROME, alpha=0.0)
    b.cyl([cx, roof + 14.0 + 3.0, cz], [0.6, 6.0, 0.6], CHROME, material="metal")
    # ---- the counter round the pie tower, its stools
    gap = [rect(cx - 3.0, cx + 3.0, cz - 14.0, cz - 5.0)]
    y = F + FLOOR
    _fill(b, ring2.ring(12.0, 9.4), y, y + 3.4, TURQ, holes=gap)
    _fill(b, ring2.ring(12.6, 8.8), y + 3.4, y + 3.9, WHITE, holes=gap)
    _fan(b, cx, cz, 12.5, y + 1.7, 24, (3.2, 0.4, 0.4), (N_PINK,), skip=((math.pi, 0.4),), material="neon")
    for k in range(14):
        a = 0.36 + k * (math.tau - 0.72) / 13.0 + math.pi
        x, z = cx + math.sin(a) * 15.2, cz + math.cos(a) * 15.2
        b.cyl([x, y + 1.1, z], [0.8, 2.2, 0.8], CHROME, material="metal")
        b.cyl([x, y + 2.45, z], [2.4, 0.5, 2.4], RED)
    _fill(b, ring2.disc(4.6), y, y + 3.0, CHROME, material="metal")
    _fill(b, ring2.disc(3.4), y + 3.0, y + 3.5, WHITE)
    b.rig("ufo_diner", cx, y, cz, 0.0, top=19.0)
    # ---- booths in the windows, the jukebox, the board of pies
    for sx in (-1.0, 1.0):
        for z in (cz - 13.0, cz + 13.0):
            x = cx + sx * 28.6
            b.box([x, y + 2.5, z], [4.6, 0.4, 3.4], WHITE)
            b.box([x, y + 1.15, z], [0.8, 2.3, 0.8], CHROME, material="metal")
            for dz in (-3.4, 3.4):
                b.box([x, y + 0.9, z + dz], [4.6, 1.8, 2.0], CORAL)
                b.box([x, y + 2.9, z + dz * 1.4], [4.6, 2.2, 0.8], CORAL)
    jx, jz = cx - 17.0, cz + 23.4
    b.box([jx, y + 2.6, jz], [5.0, 5.2, 2.6], PURPLE)
    b.box([jx, y + 5.7, jz], [4.0, 1.0, 2.6], N_AMBER, material="neon")
    for dx in (-2.2, 2.2):
        b.box([jx + dx, y + 2.6, jz - 1.36], [0.4, 4.6, 0.12], N_PINK, material="neon", collide=False)
    b.box([jx, y + 3.4, jz - 1.36], [3.2, 1.6, 0.12], N_CYAN, material="neon", collide=False)
    supply_ammo(b, cx + 18.0, y, cz + 22.4, "z-")
    supply_med(b, cx + 23.0, y, cz - 18.0, "x-")
    supply_ammo(b, cx - 20.0, roof, cz + 14.0, "z+")
    # the pads, in a ring round the counter, everybody facing up Main Street
    for k in range(16):
        a = math.radians(-129.0 + 258.0 * k / 15.0)
        x, z = cx + math.sin(a) * 22.6, cz + math.cos(a) * 22.6
        _print(b, rect(x - 2.7, x + 2.7, z - 2.7, z + 2.7), y, "ufo_pad")
        b.safe_spawn(x, y + 0.6, z, 0.0)
    _fan(b, cx, cz, 13.0, F + 11.2, 24, (3.5, 0.5, 0.8), (N_PINK,), material="neon")
    _fan(b, cx, cz, 20.8, F + 11.3, 24, (0.7, 0.3, 12.6), (TURQ, LEMON, PINK))
    _fan(b, cx, cz, 31.6, F + 11.3, 48, (0.5, 0.3, 5.6), (CREAM, CREAM, TEAL))
    _fan(b, cx, cz, 28.0, F + 11.2, 32, (4.6, 0.5, 1.2), (N_AMBER, N_WHITE), material="neon")
    # ---- the name, standing on the brim in lit letters, to Main Street and to
    # the highway, with the sky between them
    for sz, face in ((1.0, "z+"), (-1.0, "z-")):
        zz = cz + sz * 45.6
        length = _letters(b, cx, roof + 1.9, zz, "FLYING SAUCER DINER", 3.4, face, backs=True)
        b.box([cx, roof + 0.05, zz], [length + 1.0, 0.3, 0.8], CHROME_DARK, material="metal")
        b.box([cx, roof + 3.75, zz], [length + 1.0, 0.3, 0.8], N_PINK, material="neon")
        for k in range(7):
            b.box([cx + (k - 3) * length / 6.2, roof + 1.0, zz - sz * 0.3], [0.5, 5.4, 0.5], CHROME_DARK,
                  material="metal")
        _spill(b, cx, roof + 2.0, zz - sz * 0.7, length * 1.35, 24.0, face, N_GREEN)


def _gangway(b: Area, s: Surfaces) -> None:
    """The way off the saucer: half the stair down, then a bridge over the
    wash to Main Street -- wide, lit, and the only dry way north.  The wash
    goes on under it, eight high."""
    cx, cz = DINER
    y = GANG_Y
    z_top, z_land, z_wash, z_far, z_foot = cz + 48.0, cz + 60.0, cz + 66.0, -108.0, -98.0
    flight(b, "z", z_land, z_top, cx - 9.0, cx + 9.0, y, DECK_Y, PAVER, fill=0.0, lights=N_GREEN)
    slab(b, rect(cx - 9.0, cx + 9.0, z_land, z_wash), y, y, PAVER, studs=True)
    for sx in (-1.0, 1.0):                                 # and down either side of the landing
        flight(b, "x", cx + sx * 20.0, cx + sx * 9.0, z_land, z_wash, 0.0, y, PAVER, fill=0.0, lights=N_CYAN)
    slab(b, rect(cx - 9.0, cx + 9.0, z_wash, z_far), y, 1.2, "#aeb7d8", studs=True)
    for z in (z_wash + 1.0, (z_wash + z_far) / 2.0, z_far - 1.0):      # its ribs, over the river bed
        b.box([cx, y - 1.5, z], [19.4, 0.6, 1.6], CHROME_DARK, material="metal")
    flight(b, "z", z_foot, z_far, cx - 9.0, cx + 9.0, 0.3, y, PAVER, fill=-1.6, lights=N_GREEN)
    # the rails, a light to every bay
    for sx in (-1.0, 1.0):
        x = cx + sx * 8.7
        slab(b, rect(x - 0.3, x + 0.3, z_wash, z_far), y + 2.4, 2.4, WHITE)
        slab(b, rect(x - 0.45, x + 0.45, z_wash, z_far), y + 2.75, 0.35, N_PINK, material="neon")
        for k in range(5):
            z = z_wash + 3.0 + k * (z_far - z_wash - 6.0) / 4.0
            b.box([x + sx * 0.36, y + 1.2, z], [0.14, 1.4, 2.4], N_CYAN, material="neon", collide=False)
    _light(b, cx, WASH_Y, (z_wash + z_far) / 2.0, 20.0, N_CYAN)
    # gate one: high enough to look under all the way to the crater
    z = -124.0
    for sx in (-1.0, 1.0):
        b.box([cx + sx * 10.6, (24.0 + WASH_Y) / 2.0, z], [1.6, 24.0 - WASH_Y, 1.6], CHROME_DARK, material="metal")
        b.box([cx + sx * 11.5, 13.0, z], [0.2, 16.0, 0.6], N_GREEN, material="neon", collide=False)
    b.box([cx, 22.0, z], [19.6, 4.0, 1.0], INK)
    for face, dz, text in (("z-", -0.5, "GATE 1 EARTH"), ("z+", 0.5, "THIS WAY PIE")):
        _letters(b, cx, 22.0, z + dz, text, 2.0, face)
        for dy in (-1.8, 1.8):
            b.box([cx, 22.0 + dy, z + dz * 1.3], [19.6, 0.4, 0.4], N_PINK, material="neon", collide=False)
    _spill(b, cx, 22.0, z, 44.0, 22.0, "z-", N_PINK)


# ========================================================= the landing strip
def _strip(b: Area, s: Surfaces) -> None:
    """Main Street, painted as a runway: threshold bars, dashes, the year, and
    WELCOME in letters you can read from orbit.  The lights are a rig."""
    x0, x1, z0, z1 = STRIP
    mid = (x0 + x1) / 2.0
    y = 0.3
    # First Contact Avenue crosses it below the crater
    s.lay(STRIP, y, TARMAC)
    s.lay(rect(-100.0, 124.0, -54.0, -40.0), y, TARMAC)

    def paint(r: Rect, colour: str = WHITE) -> None:
        slab(b, r, y + 0.05, 0.05, colour, collide=False)
    for end in (z0 + 13.0, z1 - 12.0):
        for k in range(8):
            x = x0 + 2.4 + k * 3.0 + (0.8 if k > 3 else 0.0)
            paint(rect(x, x + 1.8, end, end + 9.0))
    for z in (-83.0, -73.0):
        paint(rect(mid - 0.6, mid + 0.6, z, z + 6.0), LEMON)
    for x in (x0 + 0.6, x1 - 1.2):
        paint(rect(x, x + 0.6, z0 + 0.5, -54.5))
    # the avenue's own dashes
    for x in range(-92, 122, 12):
        if not x0 - 7.0 < x < x1 + 1.0:
            paint(rect(float(x), x + 6.0, -47.3, -46.7), LEMON)
    # the bullseye they were meant to put it down on
    for r, c in ((9.6, N_GREEN), (7.0, TARMAC), (4.6, N_GREEN), (2.2, TARMAC)):
        b.cyl([mid, y + 0.1 - r * 0.004, -61.5], [r * 2.0, 0.12, r * 2.0], c, collide=False,
              **({"material": "neon"} if c == N_GREEN else {}))
    # the sidewalks, a step up, with a kerb of the runway's own colour
    for a, c in ((-2.0, 6.0), (34.0, 42.0)):
        s.lay(rect(a, c, -110.0, -54.0), 0.8, PAVER, studs=True)
    for a, c in ((-100.0, 5.9), (34.1, 124.0)):
        s.lay(rect(a, c, -40.0, -33.0), 0.8, PAVER, studs=True)
        s.lay(rect(a, c, -58.0 if a > 0 else -58.0, -54.0), 0.8, PAVER, studs=True)


# ================================================================ downtown
def _band(b: Area, area: Rect, y0: float, y1: float, colour: str, out: float = 0.25,
          skip: Sequence[Tuple[str, float, float]] = (), sides: Sequence[str] = ("x-", "x+", "z-", "z+"), **kw) -> None:
    """A course round a building, standing ``out`` from its face, broken at
    its doors ((side, from, to))."""
    x0, x1, z0, z1 = area
    for side in sides:
        lo, hi = (z0, z1) if side[0] == "x" else (x0, x1)
        cuts = sorted((a, c) for sd, a, c in skip if sd == side)
        at = lo
        for a, c in cuts + [(hi, hi)]:
            if a - at > 0.05:
                r = {"x-": rect(x0 - out, x0, at, a), "x+": rect(x1, x1 + out, at, a),
                     "z-": rect(at, a, z0 - out, z0), "z+": rect(at, a, z1, z1 + out)}[side]
                slab(b, r, y1, y1 - y0, colour, **kw)
            at = max(at, c)


def _shop(b: Area, s: Surfaces, area: Rect, front: str, top: float, wall_c: str, trim: str, roof_c: str, floor_c: str,
          doors: Dict[str, Sequence[Tuple[float, float]]], windows: Dict[str, Sequence[Tuple[float, float]]],
          name: str, ink: str = N_GREEN, tube: str = N_PINK, size: float = 2.6,
          gaps: Optional[Dict[str, Sequence[Tuple[float, float]]]] = None, light: str = N_WHITE) -> None:
    """A shop on Main Street: a tiled foot, plate glass, a canopy over the
    sidewalk with neon round its lip, the name in lights on a board above it,
    and a roof with a parapet to stand behind.  ``top`` is the roof's height."""
    x0, x1, z0, z1 = area
    s.reserve(area)
    slab(b, area, 0.4, 0.4, HULL)
    building(b, area, 0.4, top - 1.4, wall_c, t=1.6, roof_colour=roof_c, roof_t=1.0, floor_colour=floor_c, glass=True,
             doors={k: [(a, c, 9.4) for a, c in v] for k, v in doors.items()},
             windows={k: [(a, c, 3.8, 9.4) for a, c in v] for k, v in windows.items()},
             parapet=2.2, parapet_gaps=gaps, lights="")
    skip = []
    for side, spans in doors.items():
        for span in spans:
            threshold(b, area, side, span, t=1.6, y0=0.4)
            skip.append((side, span[0], span[1]))
            _glow(b, {"x+": rect(x1, x1 + 9.0, span[0] - 3.0, span[1] + 3.0),
                      "x-": rect(x0 - 9.0, x0, span[0] - 3.0, span[1] + 3.0),
                      "z+": rect(span[0] - 3.0, span[1] + 3.0, z1, z1 + 9.0),
                      "z-": rect(span[0] - 3.0, span[1] + 3.0, z0 - 9.0, z0)}[side],
                  0.8 if side == front else 0.0, light if light in GLOW else N_AMBER)
    _band(b, area, 0.4, 2.6, trim, 0.25, skip)
    _band(b, area, 2.6, 2.9, tube, 0.35, skip, (front,), material="neon", collide=False)
    _band(b, area, top + 0.7, top + 1.2, tube, 0.3, material="neon")
    # the canopy, and the board standing on its lip
    along_x = front[0] == "z"
    dx, dz, _turn = FACING[front]
    lo, hi = (x0, x1) if along_x else (z0, z1)
    face = {"x-": x0, "x+": x1, "z-": z0, "z+": z1}[front]
    out = 6.0
    u0, u1 = sorted((face, face + (dx or dz) * out))
    can = rect(lo + 0.6, hi - 0.6, u0, u1) if along_x else rect(u0, u1, lo + 0.6, hi - 0.6)
    slab(b, can, 11.2, 0.8, trim, studs=True)
    lip = face + (dx or dz) * (out + 0.12)
    mid = (lo + hi) / 2.0
    b.box([mid, 10.8, lip] if along_x else [lip, 10.8, mid], [hi - lo - 1.2, 0.5, 0.24] if along_x else [0.24, 0.5,
            hi - lo - 1.2],
          tube, material="neon", collide=False)
    lines = name.split("|")
    tall = len(lines) * (size + 0.7) + 0.9
    wide = max(sum(0.86 * size * (0.5 if ch == " " else 1.0) for ch in ln) for ln in lines) + 1.6
    bx, bz = (mid, face + dz * (out - 1.4)) if along_x else (face + dx * (out - 1.4), mid)
    b.box([bx, 11.2 + tall / 2.0, bz], [wide, tall, 0.8] if along_x else [0.8, tall, wide], INK)
    b.box([bx, 11.2 + tall + 0.2, bz], [wide + 0.6, 0.4, 1.2] if along_x else [1.2, 0.4, wide + 0.6], tube,
          material="neon")
    for k, ln in enumerate(lines):
        yy = 11.2 + tall - 0.45 - (k + 0.5) * (size + 0.7)
        _letters(b, bx + dx * 0.4, yy, bz + dz * 0.4, ln, size, front, ink)
    _spill(b, bx - dx * 0.5, 11.2 + tall / 2.0, bz - dz * 0.5, wide * 1.9, tall * 3.0, front, tube)


def _ceiling(b: Area, area: Rect, y: float, colour: str = N_WHITE, step: float = 9.0) -> None:
    """Light fittings in rows under a ceiling: round ones, each with its own
    pool on the floor (a room lit from above and not all over)."""
    x0, x1, z0, z1 = area
    nx, nz = max(1, int(round((x1 - x0) / step))), max(1, int(round((z1 - z0) / step)))
    for i in range(nx):
        for k in range(nz):
            x, z = x0 + (i + 0.5) * (x1 - x0) / nx, z0 + (k + 0.5) * (z1 - z0) / nz
            b.cyl([x, y - 0.18, z], [3.0, 0.4, 3.0], colour, material="neon", collide=False)
            b.cyl([x, y - 0.1, z], [3.8, 0.24, 3.8], CHROME_DARK, material="metal", collide=False)


def _table(b: Area, x: float, y: float, z: float, w: float, d: float, top: str, leg: str = CHROME, h: float = 3.0,
           print_: str = "") -> None:
    b.box([x, y + h - 0.2, z], [w, 0.4, d], top)
    b.box([x, y + (h - 0.4) / 2.0, z], [min(w, 1.0) * 0.8, h - 0.4, min(d, 1.0) * 0.8], leg, material="metal")
    if print_:
        _print(b, rect(x - w / 2.0 + 0.1, x + w / 2.0 - 0.1, z - d / 2.0 + 0.1, z + d / 2.0 - 0.1), y + h, print_)


def _chair(b: Area, x: float, y: float, z: float, face: str, colour: str = CORAL) -> None:
    """A little moulded chair; ``face`` is the way whoever sits in it looks."""
    dx, dz, _t = FACING[face]
    b.box([x, y + 1.5, z], [2.2, 0.4, 2.2], colour)
    b.box([x, y + 0.65, z], [1.6, 1.3, 1.6], INK)
    b.box([x - dx * 0.95, y + 2.8, z - dz * 0.95], [2.2 if dz else 0.3, 2.2, 0.3 if dz else 2.2], colour)


def _plank(b: Area, area: Rect, y: float, along: str) -> None:
    """Boards laid from one roof to the next, a rope rail either side."""
    slab(b, area, y, 0.5, WOOD_LIGHT, studs=True)
    x0, x1, z0, z1 = area
    n = 4
    for k in range(1, n):
        if along == "z":
            b.box([(x0 + x1) / 2.0, y - 0.6, z0 + (z1 - z0) * k / n], [x1 - x0 + 0.4, 0.4, 0.6], WOOD_DARK,
                  collide=False)
        else:
            b.box([x0 + (x1 - x0) * k / n, y - 0.6, (z0 + z1) / 2.0], [0.6, 0.4, z1 - z0 + 0.4], WOOD_DARK,
                  collide=False)


def _downtown(b: Area, s: Surfaces) -> None:
    """Three shops either side of the strip and a yard behind each three."""
    y = 0.8
    # ---------------------------------------------------- SPIN CYCLE, the laundromat
    a = rect(-30.0, -2.0, -110.0, -88.0)
    _shop(b, s, a, "x+", 14.4, "#4fb6ba", WHITE, "#7a86a8", "#dfe6f2", {"x+": [(-101.0, -94.0)],
            "x-": [(-97.0, -91.0)]},
          {"x+": [(-108.4, -102.4), (-93.0, -89.6)]}, "SPIN CYCLE", N_CYAN, N_CYAN, 2.4,
          {"x+": [(-104.0, -98.0)], "z+": [(-20.0, -14.0)], "x-": [(-96.0, -90.0)]})
    _print(b, rect(-28.4, -3.6, -108.4, -89.6), y, "ufo_tiles", "#dfe6f2")
    _ceiling(b, rect(-28.0, -4.0, -108.0, -90.0), 13.4, N_WHITE, 11.0)
    for k in range(5):                                     # the washers, one of them on holiday
        x = -6.2 - k * 4.4
        b.box([x, y + 2.3, -106.5], [4.0, 4.6, 3.8], WHITE)
        b.box([x, y + 2.4, -104.55], [3.8, 4.0, 0.1], WHITE, decal="ufo_washer", collide=False)
        b.box([x, y + 5.0, -107.4], [4.0, 0.9, 1.6], TURQ)
    b.rig("ufo_dryers", -28.2, y, -99.0, math.pi / 2.0, n=4, gap=4.6)
    b.box([-27.0, y + 5.0, -99.1], [2.8, 10.0, 16.2], "#cfd8ea")
    _table(b, -14.0, y, -96.0, 10.0, 3.6, WHITE, print_="ufo_socks")
    for x in (-19.0, -12.0):
        b.box([x, y + 0.9, -90.9], [6.0, 0.4, 2.0], ORANGE)
        b.box([x, y + 0.35, -90.9], [5.0, 0.7, 1.4], INK)
    _poster(b, -22.0, y + 6.6, -89.65, 7.0, 4.6, "ufo_note_socks", "z-", lit=True)
    b.box([-4.8, y + 3.4, -91.2], [2.4, 6.8, 3.0], RED)                                   # the vending machine
    b.box([-6.08, y + 3.8, -91.2], [0.16, 5.4, 2.6], WHITE, r=[0.0, -math.pi / 2.0, 0.0], collide=False)
    _poster(b, -6.0, y + 3.8, -91.2, 2.6, 5.4, "ufo_vending", "x-", lit=True)

    # ------------------------------------------------------ STELLA'S FOIL HATS
    a = rect(-30.0, -2.0, -82.0, -58.0)
    _shop(b, s, a, "x+", 14.4, "#c986c0", LEMON, "#8a7aa8", "#e8d8ec", {"x+": [(-74.0, -67.0)], "z+": [(-22.0, -15.0)]},
          {"x+": [(-80.4, -75.4), (-65.6, -60.0)], "z+": [(-13.0, -4.0)]}, "STELLAS|FOIL HATS", N_LIME, N_VIOLET, 2.3,
          {"z-": [(-20.0, -14.0)]})
    _print(b, rect(-28.4, -3.6, -80.4, -59.6), y, "ufo_boomerang", "#e8d8ec")
    _ceiling(b, rect(-28.0, -4.0, -80.0, -60.0), 13.4, N_VIOLET, 11.0)
    for k, (x, z) in enumerate(((-9.0, -77.0), (-15.0, -77.0), (-21.0, -77.0), (-10.0, -63.0), (-26.0, -63.5),
                                (-16.0, -70.5))):
        b.cyl([x, y + 1.6, z], [2.6, 3.2, 2.6], [WHITE, PINK, TURQ][k % 3])
        b.sphere([x, y + 4.2, z], [1.9, 2.4, 1.9], "#e8d9b8")
        _foil_hat(b, x, y + 5.0, z, 1.0 + 0.1 * (k % 3), k)
    b.box([-26.6, y + 1.8, -72.0], [2.4, 3.6, 9.0], PURPLE)
    b.box([-26.6, y + 3.8, -72.0], [3.0, 0.4, 9.6], WHITE)
    for k in range(4):                                     # the rolls, by the yard
        b.cyl([-29.0 + 0.9, y + 6.0, -76.0 + k * 2.6], [1.5, 2.2, 1.5], CHROME, r=[math.pi / 2.0, 0.0, 0.0],
              material="metal", collide=False)
        b.box([-28.3, y + 4.9, -76.0 + k * 2.6], [0.6, 0.2, 2.4], WOOD_DARK, collide=False)
    _poster(b, -28.38, y + 8.4, -66.0, 6.0, 4.4, "ufo_ad_hats", "x+", lit=True)
    # the one on the roof: nobody has ever read its mind
    b.cyl([-17.0, 14.4 + 0.5, -68.0], [15.0, 1.0, 15.0], CHROME, material="metal")
    b.cone([-17.0, 14.4 + 6.6, -68.0], [12.0, 11.2, 12.0], CHROME, material="metal")["dw"] = 1
    b.parts[-1]["dec"] = "ufo_foil"
    _fill(b, Round(-17.0, -68.0, 2.0).disc(3.6), 15.4, 23.0, CHROME, alpha=0.0)
    b.cyl([-17.0, 27.4, -68.0], [0.3, 1.6, 0.3], CHROME, material="metal", collide=False)
    _bulb(b, -17.0, 28.4, -68.0, N_RED, 1.0, 4.0)

    # ------------------------------------------------------ ABDUCTEES ANONYMOUS
    a = rect(-78.0, -38.0, -84.0, -58.0)
    _shop(b, s, a, "z+", 14.4, "#c8a06a", TEAL, "#8a7a6a", "#b98a5a", {"z+": [(-62.0, -54.0)], "x+": [(-74.0, -67.0)]},
          {"z+": [(-75.0, -65.0), (-51.0, -41.0)], "x-": [(-76.0, -66.0)]}, "ABDUCTEES|ANONYMOUS", N_AMBER, N_AMBER,
          2.4)
    _print(b, rect(-69.0, -47.0, -82.0, -60.0), y, "ufo_rug", "#b98a5a")
    _ceiling(b, rect(-76.0, -40.0, -82.0, -60.0), 13.4, N_AMBER, 13.0)
    for k in range(9):                                     # tuesdays at seven, everybody home by nine
        t = (k + 0.5) * math.tau / 10.0 + 0.2
        x, z = -58.0 + math.sin(t) * 8.4, -71.6 + math.cos(t) * 8.4
        face = ("z-" if math.cos(t) > 0 else "z+") if abs(math.cos(t)) > 0.7 else ("x-" if math.sin(t) > 0 else "x+")
        _chair(b, x, y, z, face, [CORAL, TURQ, LEMON][k % 3])
    b.box([-73.6, y + 1.6, -80.4], [6.0, 3.2, 3.0], WOOD)
    b.cyl([-75.0, y + 4.2, -80.4], [1.6, 2.0, 1.6], CHROME, material="metal")
    b.box([-72.6, y + 3.5, -80.4], [2.4, 0.6, 1.8], PINK)
    _poster(b, -58.0, y + 8.0, -82.35, 16.0, 5.6, "ufo_banner_aa", "z+", lit=True)
    _poster(b, -39.65, y + 6.4, -78.6, 6.0, 5.0, "ufo_lost_time", "x-", lit=True)

    # ------------------------------------------------------ FIRST BANK OF EARTH
    a = rect(42.0, 72.0, -110.0, -86.0)
    _shop(b, s, a, "x-", 16.4, "#d8d2c0", "#8a93b0", "#8a8aa0", "#5a6488",
          {"x-": [(-102.0, -94.0)], "x+": [(-94.0, -88.0)]},
          {"x-": [(-108.4, -104.0), (-92.0, -87.6)]}, "FIRST BANK|OF EARTH", N_LIME, N_LIME, 2.6,
          {"z+": [(54.0, 60.0)], "x+": [(-109.0, -103.0)]})
    _print(b, rect(43.6, 70.4, -108.4, -87.6), y, "ufo_marble", "#5a6488")
    _ceiling(b, rect(44.0, 70.0, -108.0, -88.0), 15.4, N_AMBER, 12.0)
    for z in (-108.6, -103.2, -92.8, -87.4):               # columns, because it is a bank
        b.cyl([37.2, 5.8, z], [2.2, 9.2, 2.2], WHITE)
        b.box([37.2, 1.0, z], [2.8, 0.4, 2.8], WHITE)
    b.box([58.0, y + 1.7, -99.0], [1.8, 3.4, 13.0], WOOD_DARK)
    b.box([58.0, y + 3.6, -99.0], [2.6, 0.4, 13.6], WHITE)
    for k in range(3):
        b.box([58.0, y + 6.4, -103.2 + k * 4.2], [0.3, 5.2, 3.6], "#a8ecf4", material="glass", alpha=0.3)
        b.box([58.0, y + 6.4, -105.1 + k * 4.2], [0.6, 5.2, 0.3], LEMON)
    b.box([58.0, y + 6.4, -105.1 + 12.6], [0.6, 5.2, 0.3], LEMON)
    # the vault: a door nobody shut, and what earth money looks like by its own light
    b.box([70.0, y + 5.0, -104.6], [0.8, 10.0, 7.4], CHROME_DARK, material="metal")
    b.cyl([69.4, y + 4.4, -104.6], [7.2, 0.5, 7.2], CHROME, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    b.cyl([69.05, y + 4.4, -104.6], [2.4, 0.4, 2.4], LEMON, r=[0.0, 0.0, math.pi / 2.0], material="metal",
          collide=False)
    for k in range(9):
        b.box([67.0 - (k // 3) * 0.7, y + 0.4 + (k // 3) * 0.7, -107.6 + (k % 3) * 1.5 + (k // 3) * 0.4],
              [2.2, 0.7, 1.2], "#f2c23a",
              material="metal")
    _light(b, 66.0, y, -106.6, 6.0, N_AMBER)
    _poster(b, 60.0, y + 8.2, -87.65, 9.0, 4.4, "ufo_rates", "z-", lit=True)
    supply_ammo(b, 66.0, y, -98.0, "x-")

    # ------------------------------------------------------ THE GAZETTE
    a = rect(42.0, 70.0, -80.0, -58.0)
    _shop(b, s, a, "x-", 14.4, "#7f8fc8", RED, "#767a9a", "#8a7a6a", {"x-": [(-72.0, -65.0)], "z+": [(58.0, 65.0)]},
          {"x-": [(-78.4, -73.4), (-63.6, -59.6)], "z+": [(44.0, 55.0)]}, "THE GAZETTE", N_AMBER, N_RED, 2.2,
          {"z-": [(54.0, 60.0)]})
    _ceiling(b, rect(44.0, 68.0, -78.0, -60.0), 13.4, N_WHITE, 11.0)
    b.rig("ufo_press", 62.0, y, -73.4, 0.0)
    b.box([62.0, y + 1.5, -75.4], [12.0, 3.0, 4.4], HULL, material="metal")
    b.box([57.0, y + 4.6, -75.4], [1.6, 3.2, 4.4], RED, material="metal")
    b.box([67.0, y + 4.6, -75.4], [1.6, 3.2, 4.4], RED, material="metal")
    for k, (x, z) in enumerate(((47.0, -61.8), (52.0, -61.8), (46.0, -76.6))):
        for j in range(2 + k % 2):
            b.box([x, y + 0.6 + j * 1.1, z], [3.4, 1.1, 2.6], "#e8e4d4")
        _print(b, rect(x - 1.6, x + 1.6, z - 1.2, z + 1.2), y + 1.15 + (1 + k % 2) * 1.1, "ufo_paper", "#e8e4d4")
    _table(b, 50.0, y, -69.4, 6.0, 3.4, WOOD, print_="ufo_paper")
    _chair(b, 50.0, y, -66.4, "z-", RED)
    _poster(b, 68.35, y + 7.2, -66.0, 9.0, 6.0, "ufo_frontpage", "x-", lit=True)

    # ------------------------------------------------------ LITTLE GREEN MENSWEAR
    a = rect(78.0, 104.0, -84.0, -58.0)
    _shop(b, s, a, "z+", 14.4, "#5aa86a", "#f2e4c6", "#6a8a78", "#c8b8a0",
          {"z+": [(88.0, 95.0)], "x-": [(-80.0, -73.0)]},
          {"z+": [(79.6, 86.6), (96.4, 102.4)], "x+": [(-76.0, -66.0)]}, "LITTLE GREEN|MENSWEAR", N_GREEN, N_GREEN, 2.0)
    _print(b, rect(79.6, 102.4, -82.4, -59.6), y, "ufo_boomerang", "#c8b8a0")
    _ceiling(b, rect(80.0, 102.0, -82.0, -60.0), 13.4, N_GREEN, 11.0)
    b.rig("ufo_dummies", 91.0, y, -72.0, 0.0,
          at=[[-8.6, 10.4, 0.0], [-5.4, 10.4, 0.3], [7.4, 10.4, -0.2], [10.2, -2.0, -1.5], [10.2, 2.6, -1.6],
              [2.0, 0.6, 0.1]])
    for z in (-80.6, -76.2):
        b.box([95.0, y + 6.0, z], [11.0, 0.3, 0.3], CHROME, material="metal", collide=False)
        for x in (89.6, 100.4):
            b.box([x, y + 3.0, z], [0.4, 6.0, 0.4], CHROME, material="metal")
        for k in range(8):
            b.box([90.6 + k * 1.24, y + 4.2, z], [0.5, 3.4, 2.0], [ALIEN, "#6ad25a", "#8a93b0", ALIEN_DARK][k % 4])
    b.box([83.0, y + 1.7, -70.0], [2.6, 3.4, 7.0], TEAL)
    b.box([83.0, y + 3.6, -70.0], [3.2, 0.4, 7.6], WHITE)
    _poster(b, 79.65, y + 7.6, -66.0, 7.0, 5.0, "ufo_ad_suits", "x+", lit=True)
    supply_med(b, 100.4, y, -62.6, "x-")

    # -------------------------------------------------- up and across the roofs
    _plank(b, rect(-20.0, -14.0, -88.0, -82.0), 14.4, "z")
    _plank(b, rect(54.0, 60.0, -86.0, -80.0), 14.4, "z")
    flight(b, "x", -53.0, -30.0, -96.0, -90.0, 0.0, 14.4, PAVER_DARK, fill=0.0, lights=N_CYAN)
    flight(b, "x", 97.0, 72.0, -109.0, -103.0, 0.0, 16.4, PAVER_DARK, fill=0.0, lights=N_LIME)
    supply_ammo(b, -9.0, 14.4, -106.4, "z+")
    barrel_spot(b, -26.0, 14.4, -105.0)
    for (x, z, top, c) in ((-24.0, -60.6, 14.4, CHROME_DARK), (48.0, -105.0, 16.4, CHROME_DARK),
                           (64.0, -62.0, 14.4, CHROME_DARK),
                           (-72.0, -80.0, 14.4, CHROME_DARK), (98.0, -80.0, 14.4, CHROME_DARK)):
        b.box([x, top + 1.4, z], [5.0, 2.8, 4.0], c, material="metal")
        b.cyl([x, top + 2.86, z], [3.0, 0.16, 3.0], INK, collide=False)
    # the yards: what a town puts behind itself
    for (x, z, along, c) in ((-46.0, -106.4, "x", TEAL), (-70.0, -106.0, "x", "#7a5a9a"), (76.8, -98.0, "z", TEAL)):
        w, d = (9.0, 5.0) if along == "x" else (5.0, 9.0)
        b.box([x, 2.4, z], [w, 4.8, d], c, material="metal")
        b.box([x, 5.0, z], [w + 0.4, 0.4, d + 0.4], INK, material="metal")
    for k, (x, z) in enumerate(((-62.0, -92.0), (-58.6, -92.4), (-60.4, -89.6), (82.0, -90.0), (100.0, -90.4))):
        b.box([x, 1.5, z], [3.0, 3.0, 3.0], ["#c8a26a", "#b8925a"][k % 2], decal="ufo_crate")
    barrel_spot(b, -66.0, 0.0, -98.0)
    barrel_spot(b, 88.0, 0.0, -94.0)
    _lamp(b, -56.0, -100.0, 0.0, 9.0, "z+", N_CYAN)
    _lamp(b, 82.0, -106.0, 0.0, 9.0, "z+", N_PINK)

    # ------------------------------------------------ the steps for the visitors:
    # an airstair truck, its red carpet out, parked at the laundromat's roof
    _open_stair(b, "z", -72.0, -98.0, 6.9, 13.5, 0.3, 14.4, "#c8d0e0", (WHITE, RED), CHROME_DARK, N_AMBER, (0.45, 0.78),
                0.3)
    slab(b, rect(-2.0, 13.4, -104.0, -98.0), 14.4, 0.8, RED, studs=True)
    for x in (7.4, 13.0):
        b.box([x, 6.95, -103.4], [0.8, 13.3, 0.8], CHROME_DARK, material="metal")
        b.box([x, 6.95, -98.8], [0.8, 13.3, 0.8], CHROME_DARK, material="metal")
    wall(b, "z", 13.1, 0.6, -104.0, -98.0, 14.4, 17.0, WHITE)
    wall(b, "x", -103.7, 0.6, -2.0, 12.8, 14.4, 17.0, WHITE)
    # the truck that brought it, its lights still on
    b.box([10.2, 1.6, -101.2], [5.6, 1.6, 13.0], INK, material="metal")
    b.box([10.2, 4.7, -106.8], [6.0, 4.6, 3.8], LEMON, material="metal")
    b.box([10.2, 7.2, -106.6], [5.4, 0.4, 3.0], WHITE, material="metal")
    b.box([10.2, 5.4, -108.76], [5.0, 1.8, 0.12], "#24323c", collide=False)
    for dx in (-2.0, 2.0):
        b.box([10.2 + dx, 3.4, -108.76], [1.0, 0.7, 0.14], N_AMBER, material="neon", collide=False)
        _halo(b, 10.2 + dx, 3.4, -109.0, 3.4, N_AMBER)
    for x in (7.2, 13.2):
        for z in (-107.0, -98.0):
            b.cyl([x, 1.5, z], [2.6, 0.9, 2.6], INK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    _neon(b, 13.4, 11.4, -101.0, 6.4, 2.6, "WELCOME|WIPE YOUR FEET", "x+", N_AMBER, N_AMBER)

    # ------------------------------------------------------ the arrivals board
    slab(b, rect(47.0, 97.0, -36.0, -33.6), 24.0, 14.4, INK)
    for x in (52.0, 92.0):
        b.box([x, 5.2, -34.8], [2.0, 8.8, 2.0], CHROME_DARK, material="metal")
    _letters(b, 72.0, 26.0, -35.9, "ARRIVALS", 3.0, "z-", N_AMBER)
    b.box([72.0, 26.0, -34.8], [24.0, 4.0, 2.2], INK)
    b.box([72.0, 28.2, -34.8], [25.0, 0.4, 2.8], N_AMBER, material="neon")
    b.rig("ufo_arrivals", 72.0, 16.8, -36.1, math.pi, w=48.0, h=13.0)
    _spill(b, 72.0, 20.0, -33.4, 90.0, 50.0, "z-", N_AMBER)
    _glow(b, rect(50.0, 94.0, -52.0, -34.0), 0.8, N_AMBER)


def _open_stair(b: Area, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
                rails: Sequence[str] = (), beam: str = CHROME_DARK, lights: str = "", legs: Sequence[float] = (),
                foot: float = 0.0) -> None:
    """A stair you can see under: treads on two raked beams, ``rails`` a panel
    to a tread either side (what stops you is square; the hand rail over it is
    raked and only drawn), ``legs`` where along it posts come down to
    ``foot``."""
    n = max(1, int(math.ceil((y1 - y0) / 1.05)))
    dy, du = (y1 - y0) / n, (far - near) / n
    sign = 1.0 if du > 0 else -1.0
    mid, wide = (lo + hi) / 2.0, hi - lo

    def box(u: float, y: float, v: float, lu: float, ly: float, lv: float, c: str, **kw) -> None:
        b.box([u, y, v] if axis == "x" else [v, y, u], [lu, ly, lv] if axis == "x" else [lv, ly, lu], c, **kw)
    for i in range(n):
        u, top = near + du * (i + 0.5), y0 + dy * (i + 1)
        box(u, top - 0.55, mid, abs(du), 1.1, wide, colour, studs=True)
        if lights and i % 2 == 0:
            box(u - sign * (abs(du) / 2.0 + 0.04), top - 0.16, mid, 0.1, 0.3, wide - 1.0, lights, material="neon",
                collide=False)
        for side in ((-1.0, 1.0) if rails else ()):
            box(u, top + 0.8, mid + side * (wide / 2.0 - 0.14), abs(du), 3.8, 0.4, rails[(i // 3) % len(rails)])
    run, rise = far - near, y1 - y0
    length = math.hypot(run, rise)
    rake = math.atan2(rise, abs(run))
    turn = [rake * (1.0 if run < 0 else -1.0), 0.0, 0.0] if axis == "z" else [0.0, 0.0,
            rake * (1.0 if run > 0 else -1.0)]
    for side in (-1.0, 1.0):
        if rails:
            box((near + far) / 2.0, (y0 + y1) / 2.0 + 2.9, mid + side * (wide / 2.0 - 0.14), length, 0.5, 0.5, CHROME,
                material="metal",
                r=turn, collide=False)
        box((near + far) / 2.0, (y0 + y1) / 2.0 - 1.1, mid + side * (wide / 2.0 - 0.7), length, 0.9, 0.7, beam, r=turn,
            collide=False)
        for f in legs:
            top = y0 + rise * f - 1.4
            if top - foot > 1.0:
                box(near + run * f, (foot + top) / 2.0, mid + side * (wide / 2.0 - 0.7), 0.7, top - foot, 0.7, beam)


def _streets(b: Area, s: Surfaces) -> None:
    """What stands about on the pavements: lamps, benches, paper boxes, a
    telephone for calls a long way off, strings of lights from roof to roof --
    and, where the avenue meets the museum, Pruitt himself, in bronze, telling
    everybody, with the only witness beside him."""
    y = 0.8
    for x, z, f, c in ((5.0, -84.6, "x+", N_LIME), (35.0, -83.0, "x-", N_LIME), (4.8, -55.6, "z+", N_PINK),
                       (35.2, -55.6, "z+", N_PINK),
                       (-34.0, -56.4, "z+", N_CYAN), (-86.0, -56.4, "z+", N_LIME), (74.0, -56.4, "z+", N_CYAN),
                       (108.0, -56.4, "z+", N_AMBER),
                       (-46.0, -36.0, "z-", N_GREEN), (-76.0, -36.0, "z-", N_PINK), (40.0, -36.0, "z-", N_GREEN),
                       (0.0, -36.0, "z-", N_GREEN)):
        _lamp(b, x, z, y, 9.0, f, c, -9.0)
    for x, z, along, c in ((-20.0, -35.6, "x", PINK), (-60.0, -35.6, "x", LEMON), (38.6, -94.0, "z", TURQ),
                           (-90.0, -35.6, "x", TURQ), (110.0, -35.6, "x", CORAL)):
        w, d = (7.0, 2.2) if along == "x" else (2.2, 7.0)
        b.box([x, y + 1.3, z], [w, 0.5, d], c)
        for j in (-1, 1):
            b.box([x + (j * 2.6 if along == "x" else 0.0), y + 0.52, z + (0.0 if along == "x" else j * 2.6)],
                  [0.7, 1.04, 0.7], INK)
    for k, (x, z) in enumerate(((39.4, -77.6), (39.4, -75.2), (-32.0, -35.4),
                                (-29.6, -35.4))):       # papers, one honest
        b.box([x, y + 1.9, z], [1.9, 3.8, 1.9], [RED, TURQ, LEMON, RED][k])
        dx, dz = (-1.0, 0.0) if x > 0 else (0.0, -1.0)
        _poster(b, x + dx * 0.95, y + 2.5, z + dz * 0.95, 1.6, 1.9, "ufo_paper", "x-" if x > 0 else "z-", lit=True)
    # planters, with whatever grows in them
    for k, (x, z) in enumerate(((-8.0, -35.4), (22.0, -32.0), (-68.0, -35.4), (102.0, -35.6), (38.4, -62.0),
                                (1.2, -66.0))):
        b.box([x, y + 0.9, z], [5.0 if z > -50 else 3.0, 1.8, 3.0 if z > -50 else 5.0], [TEAL, PURPLE, CORAL][k % 3])
        _agave(b, x, z, y + 1.8, 0.9, ["#8ad8c8", "#a8e0a0"][k % 2])
    # the telephone, off the hook; they are still on hold
    x, z = -38.0, -34.9
    for dx in (-1.9, 1.9):
        b.box([x + dx, y + 4.4, z], [0.4, 8.8, 4.0], CHROME, material="metal")
    b.box([x, y + 4.4, z + 1.8], [3.4, 8.8, 0.4], "#a8ecf4", material="glass", alpha=0.35)
    b.box([x, y + 9.2, z], [4.6, 0.8, 4.4], RED)
    b.box([x, y + 9.2, z - 2.26], [4.0, 0.6, 0.12], N_AMBER, material="neon", collide=False)
    b.box([x, y + 4.6, z + 1.3], [1.6, 2.4, 0.8], INK)
    _halo(b, x, y + 8.4, z, 4.0, N_AMBER)
    # notices wherever there is a blank wall; and on the two that face the
    # diner, which is the first anybody sees of the town, murals
    for x, yy, z, w, h, pr, f in ((-30.0, 6.6, -76.0, 4.6, 5.6, "ufo_lostcow", "x-"),
                                  (-78.0, 6.4, -61.0, 4.6, 5.6, "ufo_lostcow", "x-"),
                                  (72.0, 7.0, -101.0, 4.6, 5.6, "ufo_fest", "x+"),
                                  (104.0, 6.8, -79.0, 4.6, 5.6, "ufo_fest", "x+"),
                                  (63.25, 9.4, -110.0, 12.5, 11.0, "ufo_mural0", "z-"),
                                  (50.75, 9.4, -110.0, 12.5, 11.0, "ufo_mural1", "z-"),
                                  (-9.5, 8.4, -110.0, 13.0, 9.6, "ufo_mural2", "z-"),
                                  (-22.5, 8.4, -110.0, 13.0, 9.6, "ufo_mural3", "z-")):
        _poster(b, x, yy, z, w, h, pr, f, lit=True)
    # from roof to roof
    b.rig("ufo_strings", 20.0, 16.0, -70.0, 0.0, lines_path=[
        [-2.0, 16.6, -62.0], [42.0, 16.6, -62.0], [-2.0, 16.6, -79.0], [42.0, 16.6, -79.0], [-38.0, 16.6, -58.0],
                                                             [-30.0, 16.6, -58.0],
        [70.0, 16.6, -58.0], [78.0, 16.6, -58.0], [42.0, 16.8, -58.4], [46.0, 24.0, -36.2], [-30.0, 16.6, -58.0],
                                                             [-46.0, 13.2, -36.0], [-46.0, 13.2, -36.0],
                                                             [-76.0, 13.2, -36.0]])
    # ---- he told them
    x, z, brass = 112.0, -18.0, "#b8803a"
    s.reserve(rect(x - 10.0, x + 10.0, z - 10.0, z + 10.0))
    for k, (q, c) in enumerate(((8.0, "#a6a2c4"), (6.4, "#b4b0d0"), (4.8, "#8a86a8"))):
        slab(b, rect(x - q, x + q, z - q, z + q), [0.8, 1.6, 4.6][k], 0.8 if k < 2 else 3.0, c, studs=k < 2)
    _neon(b, x, 3.1, z - 4.8, 8.8, 2.2, "HE TOLD US", "z-", N_AMBER, N_AMBER)
    M = {"material": "metal"}
    px, pz, py = x - 2.2, z, 4.6
    for dx in (-0.6, 0.6):
        b.box([px + dx, py + 1.2, pz], [1.0, 2.4, 1.1], brass, **M)
    b.box([px, py + 3.4, pz], [2.2, 2.2, 1.3], brass, **M)
    b.box([px, py + 5.3, pz], [1.4, 1.5, 1.4], brass, **M)
    b.box([px, py + 6.1, pz], [3.0, 0.24, 2.8], brass, **M)
    b.box([px, py + 6.6, pz], [1.5, 0.9, 1.4], brass, **M)
    b.box([px + 1.5, py + 3.4, pz], [0.8, 2.2, 0.9], brass, **M)
    b.box([px - 1.5, py + 5.6, pz], [0.8, 3.4, 0.9], brass, **M)                                        # pointing at it
    b.box([px - 1.5, py + 7.6, pz], [0.4, 0.9, 0.4], brass, **M)
    cx = x + 1.9
    for dx in (-0.55, 0.55):
        for dz in (-1.5, 1.5):
            b.box([cx + dx, py + 0.9, pz + dz], [0.5, 1.8, 0.6], brass, **M)
    b.box([cx, py + 2.6, pz], [1.8, 1.8, 4.2], brass, **M)
    b.box([cx, py + 4.2, pz - 2.1], [1.1, 1.6, 1.2], brass, **M)
    b.box([cx, py + 5.2, pz - 2.6], [1.0, 1.0, 1.7], brass, **M)
    b.box([cx, py + 5.9, pz - 2.3], [2.2, 0.3, 0.4], brass, **M)
    b.box([cx, py + 2.4, pz + 2.3], [0.2, 1.6, 0.2], brass, **M)
    _light(b, x, 0.0, z, 15.0, N_AMBER)
    for dx, dz in ((-7.2, -7.2), (7.2, -7.2), (-7.2, 7.2), (7.2, 7.2)):
        b.box([x + dx, 1.3, z + dz], [1.0, 1.0, 1.0], INK)
        b.box([x + dx, 1.84, z + dz], [0.8, 0.1, 0.8], N_AMBER, material="neon", collide=False)
        _halo(b, x + dx, 2.0, z + dz, 3.0, N_AMBER)


def _tracks(b: Area) -> None:
    """Three toes to a foot, and they glow a little: out of the tank that is
    ON HOLIDAY, along the corridor, up the storm drain, once round the monument
    for a look, over the rim and down the avenue to a T-shirt stall."""
    t = b.land

    def floor(x: float, z: float, leg: int) -> float:
        if leg == 0:
            return UNDER_Y
        if leg == 1:                                       # the drain: its own eight steps
            return CRATER_FLOOR - 1.875 * (int((x - 80.0) / 5.5) + 1) if x > 80.0 else CRATER_FLOOR
        if -100.0 < x < 124.0 and -54.0 < z < -40.0:
            return 0.3
        if -100.0 < x < 6.0 and (-40.0 <= z < -33.0 or -58.0 < z <= -54.0):
            return 0.8
        return t.at(x, z)
    way = [(178.4, 0.6, 0), (173.0, -8.0, 0), (164.0, -18.6, 0), (153.0, -19.0, 0), (146.0, -11.0, 0), (145.0, 30.0, 0),
           (144.6, 44.0, 0), (135.0, 57.0, 0), (124.6, 60.0, 0),
           (123.4, 60.0, 1), (46.0, 60.0, 1), (41.0, 47.0, 2), (30.0, 38.6, 2), (12.0, 38.0, 2), (-1.0, 45.0, 2),
           (-30.0, 8.0, 2), (-50.0, -28.0, 2), (-64.0, -45.0, 2),
           (-97.0, -48.6, 2), (-107.0, -55.0, 2), (-108.6, -63.6, 2)]
    left, k = 0.0, 0
    for (x0, z0, _leg), (x1, z1, leg) in zip(way, way[1:]):
        length = math.hypot(x1 - x0, z1 - z0)
        yaw = math.atan2(x1 - x0, z1 - z0)
        while left < length:
            f = left / length
            side = 0.62 if k % 2 else -0.62
            x, z = x0 + (x1 - x0) * f + math.cos(yaw) * side, z0 + (z1 - z0) * f - math.sin(yaw) * side
            part = b.cyl([x, floor(x, z, leg) + 0.07, z], [1.9, 0.004, 1.9], N_GREEN,
                         r=[0.0, yaw + (0.12 if k % 2 else -0.12), 0.0],
                         material="neon", alpha=-1.0, decal="ufo_track", collide=False)
            part["dw"] = 1
            left += 2.9
            k += 1
        left -= length


def _foil_hat(b: Area, x: float, y: float, z: float, s: float = 1.0, k: int = 0) -> None:
    """A hat of kitchen foil, no two folded alike (``y`` the brow)."""
    part = b.cone([x, y + 0.7 * s, z], [1.9 * s, 1.7 * s, 1.9 * s], CHROME, material="metal", collide=False,
                  r=[0.06 * (k % 3 - 1), k * 0.7, 0.08 * (k % 2)], decal="ufo_foil")
    part["dw"] = 1
    b.cyl([x, y - 0.1 * s, z], [2.4 * s, 0.16 * s, 2.4 * s], CHROME, material="metal")
    if k % 2:
        b.box([x, y + 1.0 * s, z], [0.1, 2.4 * s, 0.1], CHROME, material="metal", collide=False)


# ============================================================= the crash site
def _tilted(centre: Sequence[float], rx: float, local: Sequence[float]) -> List[float]:
    """A point of something leaning back by ``rx`` about the x axis."""
    c, si = math.cos(rx), math.sin(rx)
    return [centre[0] + local[0], centre[1] + local[1] * c - local[2] * si, centre[2] + local[1] * si + local[2] * c]


def _crash(b: Area, s: Surfaces) -> None:
    """The crater and what stands in it: the saucer that came down in 1953,
    stood on edge on its plinth like a plate on a shelf, facing Main Street."""
    cx, cz = CRATER
    f = CRATER_FLOOR
    top = f + 10.6
    course = Round(cx, cz, 3.0)
    _fill(b, course.disc(16.4), f, f + 1.0, "#7f7a9e", studs=True)
    _fill(b, course.disc(14.0), f + 1.0, top - 1.0, "#a7a3c4")
    _fill(b, course.disc(15.2), top - 1.0, top, "#c4c0dc", studs=True)
    _fan(b, cx, cz, 14.7, f + 1.3, 24, (3.9, 0.5, 0.5), (N_GREEN,), material="neon")
    for facing, x, z, text in (("z-", cx, cz - 13.5, "JULY 2 1953  HERE IT CAME DOWN"),
                               ("x-", cx - 14.0, cz, "PLEASE DO NOT LICK THE SPACESHIP"),
                               ("x+", cx + 14.0, cz, "PLEASE DO NOT LICK THE SPACESHIP"),
                               ("z+", cx, cz + 13.5, "THEY MEANT WELL (WE THINK)")):
        dx, dz, turn = FACING[facing]
        b.box([x + dx * 0.6, f + 5.2, z + dz * 0.6], [14.4, 5.6, 1.6], "#6a4a2a", r=[0.0, turn, 0.0])
        _sign(b, x + dx * 1.6, f + 5.2, z + dz * 1.6, 13.0, 4.6, text, facing, "#6a4a2a", "#ffd98a")
    # the saucer: a lens of chrome leaning back at sixty-odd degrees
    lean = -1.08
    c = (cx, top + 11.6, cz + 3.0)
    R = 21.0
    for k, (shape, size, y, colour, flip) in enumerate((
            ("hemi", [2 * R, 7.0, 2 * R], 3.5, CHROME, 0.0), ("hemi", [2 * R, 8.0, 2 * R], -4.0, CHROME_DARK, math.pi),
            ("flare", [2 * R + 2.6, 1.5, 2 * R + 2.6], 0.0, "#6e7a98", 0.0),
            ("hemi", [23.0, 9.0, 23.0], 7.2, "#dfe6f6", 0.0))):
        b.add(shape, _tilted(c, lean, [0.0, y, 0.0]), size, colour, r=[lean + flip, 0.0, 0.0], material="metal",
              collide=False)
    b.add("hemi", _tilted(c, lean, [0.0, 12.6, 0.0]), [14.0, 8.0, 14.0], N_GREEN, r=[lean, 0.0, 0.0],
          material="neon", alpha=0.6, collide=False)
    for k in range(12):                                   # portholes round the crown
        a = (k + 0.5) * math.tau / 12.0
        b.add("sph", _tilted(c, lean, [math.sin(a) * 15.6, 5.0, math.cos(a) * 15.6]), [2.4, 1.4, 2.4], N_AMBER,
              r=[lean, 0.0, 0.0], material="neon", collide=False)
    # what of it stops a bullet (and a boot): courses up the lens, unseen
    for k in range(9):
        y0 = top + k * 3.3
        up = (y0 + 1.65 - c[1]) / math.sin(-lean)
        if abs(up) >= R - 0.5:
            continue
        half = math.sqrt(R * R - up * up)
        zz = c[2] + up * math.cos(lean)
        b.box([cx, y0 + 1.65, zz], [2 * half, 3.3, 7.4], CHROME, alpha=0.0)
    for dx in (-7.0, 7.0):                                # the props that hold it up
        b.box([cx + dx, top + 8.0, cz + 11.4], [1.6, 16.0, 1.6], CHROME_DARK, material="metal")
    # the scorch: cracks still glowing, out from under the plinth
    for k in range(20):
        a = (k + 0.37) * math.tau / 20.0
        r = 16.8 + (k * 7 % 5) * 0.8
        length = 6.0 + (k * 3 % 4) * 1.6
        b.box([cx + math.sin(a) * (r + length / 2.0), f + 0.08, cz + math.cos(a) * (r + length / 2.0)],
              [0.5 + (k % 3) * 0.2, 0.1, length], N_GREEN if k % 4 else N_LIME, r=[0.0, a + 0.12 * ((k % 3) - 1), 0.0],
              material="neon", collide=False)
    _light(b, cx, f, cz, 36.0, N_GREEN)
    for k in range(38):                                    # glass, where the sand melted and ran
        a = k * 2.399 + 1.1
        r = 20.0 + (k * 17 % 37) * 1.0
        x, z = cx + math.sin(a) * r, cz + math.cos(a) * r
        if 42.0 < x < 82.0 and 48.0 < z < 72.0:
            continue
        y = _crater_y(x, z) or 0.0
        for j in range(3):
            h = 1.2 + ((k + j * 2) % 4) * 0.7
            b.add("hexprism", [x + (j - 1) * 0.8, y + h * 0.36, z + (j % 2) * 0.7], [0.7, h, 0.7],
                  [N_GREEN, N_LIME, "#2fbf6a"][(k + j) % 3],
                  r=[0.3 * (j - 1) + 0.12, a, 0.34 * ((k + j) % 3 - 1)], material="neon", alpha=0.72, collide=False)
    # bits of it that nobody has claimed, where they fell
    for k in range(14):
        a = k * 2.399 + 0.4
        r = 24.0 + (k * 11 % 34)
        x, z = cx + math.sin(a) * r, cz + math.cos(a) * r
        if 44.0 < x < 82.0 and 48.0 < z < 72.0:
            continue
        y = _crater_y(x, z) or 0.0
        q = 1.4 + (k % 3) * 0.7
        b.box([x, y + q * 0.35, z], [q * 1.6, q * 0.7, q], [CHROME, CHROME_DARK][k % 2], material="metal",
              r=[0.0, a, 0.3], collide=False)
    barrel_spot(b, cx - 20.0, f, cz - 14.0)
    barrel_spot(b, cx + 19.0, f, cz + 17.0)
    barrel_spot(b, cx - 4.0, f, cz + 25.0)
    # the rim: lamps, benches to watch from, coin telescopes, the warnings
    for k in range(12):
        a = (k + 0.5) * math.tau / 12.0
        x, z = cx + math.sin(a) * 64.5, cz + math.cos(a) * 64.5
        face = ("z-" if math.cos(a) > 0 else "z+") if abs(math.cos(a)) > 0.7 else ("x-" if math.sin(a) > 0 else "x+")
        _lamp(b, x, z, RIM_Y, 9.0, face, N_GREEN if k % 2 else N_LIME, 8.0)
    for k, a in enumerate((0.8, 1.25, 2.35, 3.93, 5.03, 5.5)):
        x, z = cx + math.sin(a) * 66.0, cz + math.cos(a) * 66.0
        along = "x" if abs(math.cos(a)) > 0.7 else "z"
        w, d = (7.0, 2.2) if along == "x" else (2.2, 7.0)
        b.box([x, RIM_Y + 1.3, z], [w, 0.5, d], [PINK, TURQ, LEMON][k % 3])
        for j in (-1, 1):
            b.box([x + (j * 2.6 if along == "x" else 0.0), RIM_Y + 0.52, z + (0.0 if along == "x" else j * 2.6)],
                  [0.7, 1.04, 0.7] if along == "x" else [0.7, 1.04, 0.7], INK)
    for k, a in enumerate((2.0, 4.2, 5.9)):
        x, z = cx + math.sin(a) * 61.4, cz + math.cos(a) * 61.4
        b.cyl([x, RIM_Y + 1.7, z], [0.8, 3.4, 0.8], INK, material="metal")
        b.box([x, RIM_Y + 4.0, z], [1.4, 1.4, 2.6], TURQ, material="metal")
    for (a, text) in ((2.75, "KEEP BACK  STILL WARM"), (0.45, "NO CLIMBING  NO PICNICS  NO PROBING")):
        x, z = cx + math.sin(a) * 67.0, cz + math.cos(a) * 67.0
        b.box([x, RIM_Y + 2.0, z], [0.6, 4.0, 0.6], INK)
        _sign(b, x, RIM_Y + 5.4, z, 8.0, 3.0, text, "z-" if math.cos(a) < 0 else "z+", N_AMBER, INK)
    barrel_spot(b, cx - 63.5, RIM_Y, cz + 6.0)
    supply_ammo(b, cx - 45.0, RIM_Y, cz - 46.0, "x-")


# =============================================================== the museum
LAB = "#f4f8ff"
LAB_DARK = "#a9b4cc"
CORK = "#c89a5e"


def _run(b: Area, axis: str, c0: float, c1: float, lo: float, hi: float, y0: float, y1: float, colour: str,
         doors: Sequence[Tuple[float, float, float]] = (), bands: Sequence[Tuple[float, float, str]] = (),
         faces: Sequence[int] = (-1, 1), windows: Sequence[Tuple[float, float, float, float]] = ()) -> None:
    """A wall from ``c0`` to ``c1`` thick with doorways (from, to, head) and
    windows (from, to, sill, lintel), and courses of colour along its faces
    that stop at the openings."""
    holed_wall(b, axis, (c0 + c1) / 2.0, c1 - c0, lo, hi, y0, y1, colour,
               [(a, c, y0 - 1.0, h) for a, c, h in doors] + list(windows), glass=True)
    for ya, yb, col in bands:
        cuts = sorted((a, c) for a, c in [(d[0], d[1]) for d in doors] + [(w[0],
                w[1]) for w in windows if w[2] < yb and w[3] > ya])
        for side in faces:
            at = lo
            u = c0 - 0.06 if side < 0 else c1 + 0.06
            for a, c in cuts + [(hi, hi)]:
                if a - at > 0.3:
                    mid, length = (at + a) / 2.0, a - at
                    neon = {"material": "neon"} if col in GLOW else {}
                    b.box([u, (ya + yb) / 2.0, mid] if axis == "z" else [mid, (ya + yb) / 2.0, u],
                          [0.12, yb - ya, length] if axis == "z" else [length, yb - ya, 0.12], col, collide=False,
                          **neon)
                at = max(at, c)


def _placard(b: Area, x: float, y: float, z: float, text: str, facing: str) -> None:
    """What the museum says a thing is, on a little lectern."""
    dx, dz, turn = FACING[facing]
    b.box([x, y + 1.4, z], [0.6, 2.8, 0.6], INK)
    b.box([x, y + 3.3, z], [3.6, 1.8, 0.5], INK, r=[0.0, turn, 0.0], decal=sign_decal(text, "#f2e4c6", "#1b2a35", 2.0))


def _museum(b: Area, s: Surfaces) -> None:
    """The Museum of Definitely Real Evidence.  Its whole front is the board:
    cork, photographs, pins the size of beach balls, and red string from
    everything to everything.  Follow the string indoors and it goes to a
    broom cupboard."""
    x0, x1, z0, z1 = MUSEUM
    y = MUSEUM_Y
    s.reserve(rect(x0 - 16.0, x1, z0, z1))
    well = rect(172.0, 190.0, SHAFT[2], SHAFT[3])
    _fill(b, [MUSEUM], 0.0, y, "#8d94ae", holes=[well])
    # ---- the forecourt: three broad steps up from the end of the avenue
    for k in range(3):
        slab(b, rect(x0 - 14.0 + k * 3.0, x0 - 11.0 + k * 3.0 + (5.0 if k == 2 else 0.0), -64.0, -30.0),
             0.4 * (k + 1) + 0.4,
             0.4 * (k + 1) + 0.4, ["#9aa2c0", "#a6aecc", "#b2bad8"][k], studs=True)
    top, hall = 13.6, 27.0
    W, B1, B2 = "#f6dcb4", (y, y + 1.0, TEAL), (y + 4.2, y + 4.7, CORAL)
    bands = (B1, B2)
    # ---- the walls, room by room: outside first
    _run(b, "z", x0, x0 + 2.0, z0, z1, y, top, W, [(-52.0, -42.0, 11.0)], bands, (1,),
         [(-66.0, -56.0, 4.0, 11.0), (-38.0, -26.0, 4.0, 11.0)])
    _run(b, "x", z1 - 2.0, z1, x0 + 2.0, x1, y, top, W, [(150.0, 158.0, 10.6)], bands, (-1,))
    _run(b, "z", x1 - 2.0, x1, -20.0, z1 - 2.0, y, top, W, [(8.0, 16.0, 10.6)], bands, (-1,))
    _run(b, "z", x1 - 2.0, x1, z0, -20.0, y, hall, W, [], bands, (-1,),
         [(-62.0, -46.0, 16.0, 24.0), (-40.0, -26.0, 16.0, 24.0)])
    _run(b, "x", z0, z0 + 2.0, x0 + 2.0, 166.0, y, top, W, [], bands, (1,))
    _run(b, "x", z0, z0 + 2.0, 166.0, x1 - 2.0, y, hall, W, [(176.0, 184.0, 10.6)], bands, (1,),
         [(190.0, 218.0, 16.0, 24.0)])
    # and in: lobby | hall, the vortex's box, the theatre, the cupboard, the store
    _run(b, "z", 166.0, 167.6, z0 + 2.0, -20.0, y, hall, W, [(-52.0, -42.0, 11.0)], bands)
    _run(b, "x", -20.0, -18.4, x0 + 2.0, 166.0, y, top, W, [(149.0, 159.0, 10.6)], bands)
    _run(b, "x", -20.0, -18.4, 166.0, x1 - 2.0, y, hall, W, [(194.0, 204.0, 10.6), (178.0, 186.0, 24.0)], bands)
    # (the second of those is the way out on to the roof: shut below)
    slab(b, rect(178.0, 186.0, -20.0, -18.4), 14.6, 14.6 - y, W)
    _run(b, "z", 146.6, 148.0, -18.4, 3.0, y, top, INK)
    _run(b, "z", 160.0, 161.4, -18.4, 3.0, y, top, INK)
    _run(b, "z", 169.4, 171.0, -18.4, z1 - 2.0, y, top, W, [(-7.0, 1.0, 10.6)], bands)
    _run(b, "x", 4.6, 6.0, 171.0, x1 - 2.0, y, top, W, [(192.4, 199.6, 10.0), (208.0, 216.0, 10.6)], bands)
    _run(b, "z", 201.0, 202.4, 6.0, z1 - 2.0, y, top, W, [], bands)
    # ---- roofs: the wings' you can stand on, the hall's over it all
    wing = carve(rect(x0 - 0.6, x1, z0, z1), [rect(166.0, x1, z0, -18.4)])
    plate(b, wing, top + 1.0, 1.0, "#c2cbe6", studs=True)
    plate(b, [rect(166.0, x1 + 0.6, z0 - 0.6, -18.4)], hall + 1.2, 1.2, "#b4bede", studs=True)
    wall(b, "x", z1 - 0.5, 1.0, x0, 196.0, top + 1.0, top + 3.4, W)
    wall(b, "x", z1 - 0.5, 1.0, 204.0, x1, top + 1.0, top + 3.4, W)
    wall(b, "z", x1 - 0.5, 1.0, -18.4, z1 - 1.0, top + 1.0, top + 3.4, W)
    flight(b, "x", 174.0, 204.0, z1, z1 + 7.0, 0.0, top + 1.0, PAVER, fill=0.0, lights=N_CYAN)
    b.box([200.5, top + 1.5, z1 + 7.4], [7.0, 6.0, 0.8], W)
    # ---- lights
    for r, yy, c, st in ((rect(142.0, 166.0, -68.0, -20.0), top, N_WHITE, 12.0),
                         (rect(168.0, 224.0, -68.0, -20.0), hall, N_WHITE, 14.0),
                         (rect(171.0, 224.0, -18.0, 4.0), top, N_CYAN, 13.0),
                         (rect(142.0, 169.0, 3.0, 20.0), top, N_AMBER, 11.0),
                         (rect(202.0, 224.0, 6.0, 20.0), top, N_WHITE, 11.0)):
        _ceiling(b, r, yy, c, st)
    # ---- the lobby: tickets, a shop you have to go through, where the string starts
    _print(b, rect(142.0, 166.0, -68.0, -20.0), y, "ufo_boomerang", "#d9c4e6")
    b.box([161.5, y + 1.8, -36.0], [3.0, 3.6, 10.0], TEAL)
    b.box([161.2, y + 3.8, -36.0], [4.2, 0.4, 11.0], WHITE)
    _poster(b, 166.0, y + 8.2, -36.0, 10.0, 4.6, "ufo_tickets", "x-", lit=True)
    for k in range(3):
        x = 146.0 + k * 7.0
        b.box([x, y + 2.6, -64.4], [4.4, 5.2, 3.0], [CORAL, TURQ, LEMON][k])
        for j in range(3):
            b.box([x + (j - 1) * 1.4, y + 5.9, -64.4], [1.1, 1.4, 1.1], [ALIEN, N_LIME, PINK][(j + k) % 3])
    _poster(b, 153.0, y + 9.4, -68.0, 14.0, 3.6, "ufo_giftshop", "z+", lit=True)
    b.box([145.0, y + 1.5, -24.0], [4.0, 3.0, 4.0], "#d8b24a", material="metal")
    _poster(b, 145.0, y + 1.6, -26.05, 3.4, 2.2, "ufo_donate", "z-")
    # ---- the hall of evidence, two storeys of it
    _print(b, rect(167.6, 224.0, -68.0, -20.0), y, "ufo_marble", "#5a6488")
    slab(b, rect(167.6, 224.0, -32.0, -20.0), 13.0, 1.0, "#a8b6e6",
         studs=True)                       # the gallery round it
    slab(b, rect(212.0, 224.0, -68.0, -32.0), 13.0, 1.0, "#a8b6e6", studs=True)
    flight(b, "x", 190.0, 212.0, -68.0, -60.0, y, 13.0, PAVER, fill=y, lights=N_AMBER)
    wall(b, "x", -31.7, 0.6, 167.6, 211.4, 13.0, 15.6, WHITE)
    wall(b, "z", 211.7, 0.6, -59.4, -32.0, 13.0, 15.6, WHITE)
    for (x, z) in ((176.0, -31.4), (196.0, -31.4), (211.4, -45.0)):
        b.cyl([x, (y + 12.0) / 2.0, z], [1.6, 12.0 - y, 1.6], CHROME, material="metal")
    b.box([194.0, y + 0.6, -48.0], [16.0, 1.2, 12.0], WHITE)
    b.box([194.0, y + 1.5, -48.0], [14.4, 0.6, 10.4], "#7a5a42")
    _print(b, rect(187.0, 201.0, -53.0, -43.0), y + 1.8, "ufo_footprint", "#7a5a42")
    _placard(b, 183.4, y, -44.0, "A FOOTPRINT  SIZE 84", "x-")
    for (x, z, kind, text) in ((174.0, -62.0, 0, "A ROCK  FROM THE GROUND"), (174.0, -38.0, 1, "THE TOASTER  IT KNEW"),
                               (206.4, -38.4, 2, "A REAL ALIEN  (ASLEEP)")):
        b.box([x, y + 1.5, z], [5.6, 3.0, 5.6], WHITE)
        b.box([x, y + 3.2, z], [6.0, 0.4, 6.0], "#d8b24a", material="metal")
        b.box([x, y + 5.9, z], [5.0, 5.0, 5.0], "#bff4ff", material="glass", alpha=0.22)
        b.box([x, y + 8.6, z], [5.4, 0.4, 5.4], INK)
        if kind == 0:
            b.box([x, y + 4.4, z], [2.2, 1.8, 2.0], "#8a7a92", collide=False)
        elif kind == 1:
            b.box([x, y + 4.6, z], [2.4, 1.8, 1.4], CHROME, material="metal", collide=False)
            b.box([x, y + 5.6, z], [1.7, 0.7, 0.4], "#e8b86a", collide=False)
            b.box([x, y + 5.4, z - 0.3], [1.9, 0.2, 0.2], N_RED, material="neon", collide=False)
        else:
            b.box([x, y + 3.9, z], [3.0, 1.0, 4.4], "#f27a9e", collide=False)
            b.box([x, y + 4.2, z + 1.5], [2.4, 0.9, 1.2], WHITE, collide=False)
            b.add("egg", [x, y + 5.1, z + 1.3], [1.7, 1.3, 2.0], ALIEN, collide=False)
        _placard(b, x, y, z - 4.4, text, "z-")
    b.rig("ufo_mobile", 192.0, 20.6, -46.0, 0.0, r=11.0, top=hall)
    supply_ammo(b, 218.0, 13.0, -38.0, "x-")
    supply_med(b, 171.0, 13.0, -24.0, "z-")
    # ---- the vortex: the floor stays where it is and the rest does not
    slab(b, rect(148.0, 160.0, -18.4, 3.0), y + 0.05, 0.05, "#0c0a1e", collide=False)
    slab(b, rect(150.4, 157.6, -18.4, 3.0), y + 0.3, 0.3, "#c8d0e0", studs=True)
    for x in (150.1, 157.9):
        slab(b, rect(x - 0.3, x + 0.3, -18.4, 3.0), y + 2.6, 2.6, N_VIOLET, material="neon")
    b.rig("ufo_vortex", 154.0, y + 5.6, -7.7, 0.0, r=6.3, length=21.0)
    _neon(b, 154.0, y + 10.7, -20.0, 11.0, 2.2, "THE ABDUCTION|EXPERIENCE", "z-", N_VIOLET, N_VIOLET)
    # ---- the gallery of blurry photographs
    _print(b, rect(142.0, 169.4, 3.0, 20.0), y, "ufo_boomerang", "#d9c4e6")
    _frame(b, 142.0, y + 6.4, 11.5, 7.0, 5.4, "ufo_photo0", "x+")
    _frame(b, 163.8, y + 6.4, 20.0, 6.4, 5.0, "ufo_photo1", "z-")
    _frame(b, 145.6, y + 6.4, 20.0, 6.0, 5.0, "ufo_photo2", "z-")
    _frame(b, 169.4, y + 6.4, 12.4, 6.4, 5.0, "ufo_photo3", "x-")
    b.box([156.0, y + 0.9, 11.0], [8.0, 0.5, 2.4], PURPLE)
    b.box([156.0, y + 0.33, 11.0], [7.0, 0.66, 1.6], INK)
    # ---- the autopsy theatre (he is fine)
    _print(b, rect(171.0, 224.0, -18.4, 4.6), y, "ufo_tiles", "#cfd9ea")
    b.box([197.6, y + 1.5, -7.0], [9.0, 3.0, 4.0], CHROME, material="metal")
    b.box([197.6, y + 3.2, -7.0], [9.6, 0.4, 4.6], WHITE)
    b.rig("ufo_patient", 197.6, y + 3.4, -7.0, 0.0)
    b.cyl([197.6, y + 11.0, -7.0], [7.0, 0.8, 7.0], CHROME_DARK, material="metal")
    b.cyl([197.6, y + 10.54, -7.0], [5.6, 0.2, 5.6], N_CYAN, material="neon", collide=False)
    _light(b, 197.6, y + 0.06, -7.0, 12.0, N_CYAN)
    for sx in (-1.0, 1.0):
        for k in range(2):
            x = 197.6 + sx * (15.0 + k * 4.4)
            slab(b, rect(x - 2.2, x + 2.2, -15.0, 1.0), y + 1.2 * (k + 1), 1.2 * (k + 1), "#7a4a6a", studs=True)
            b.box([x + sx * 1.2, y + 1.2 * (k + 1) + 0.7, -7.0], [1.6, 1.4, 15.0], RED)
    _poster(b, 197.6, y + 8.4, -18.4, 14.0, 4.4, "ufo_showtimes", "z+", lit=True)
    # ---- the cupboard.  The string stops here
    b.box([176.0, y + 3.2, 19.2], [8.0, 0.4, 1.6], WOOD)
    b.box([176.0, y + 6.2, 19.2], [8.0, 0.4, 1.6], WOOD)
    for k in range(5):
        b.box([173.0 + k * 1.5, y + 4.1, 19.2], [1.0, 1.4, 1.0], [TURQ, PINK, LEMON, WHITE, ORANGE][k])
    b.cyl([199.4, y + 1.0, 17.4], [2.0, 2.0, 2.0], LEMON)
    b.box([199.4, y + 3.8, 18.6], [0.3, 7.4, 0.3], WOOD_LIGHT)
    _neon(b, 196.0, y + 10.7, 4.6, 8.4, 2.0, "JANITOR|REALLY", "z-", N_AMBER, N_AMBER)
    _run(b, "x", SHAFT[2] - 0.8, SHAFT[2], 172.0, 189.4, y, y + 2.8, LEMON)                      # rails round the hole
    _run(b, "x", SHAFT[3], SHAFT[3] + 0.8, 172.0, 189.4, y, y + 2.8, LEMON)
    _run(b, "z", 171.2, 172.0, SHAFT[2] - 0.8, SHAFT[3] + 0.8, y, y + 2.8, LEMON)
    # ---- the store
    for k, (x, z, n) in enumerate(((205.0, 17.6, 2), (209.4, 17.6, 1), (221.4, 17.6, 2), (221.4, 7.8, 0))):
        for j in range(n):
            b.box([x, y + 2.0 + j * 4.0, z], [4.0, 4.0, 4.0], "#b8925a", decal="ufo_crate")
    barrel_spot(b, 206.0, y, 9.4)
    # ---- the red string: over the doors, pin to pin, all the way to the broom cupboard
    pins = [(140.9, 12.2, -47.0), (152.0, 12.2, -44.0), (166.8, 12.4, -47.0), (182.0, 12.0, -38.0),
            (199.0, 12.4, -20.6), (199.0, 12.4, -17.8),
            (196.0, 13.0, 4.2)]
    for p, q in zip(pins, pins[1:]):
        _string(b, p, q, 0.22)
    # ---- the front: the board itself
    fx = x0 - 1.2
    b.box([fx + 0.5, 23.6, -24.0], [1.4, 22.0, 96.0], CORK)
    for yy in (12.1, 35.1):
        b.box([fx + 0.4, yy, -24.0], [2.4, 1.2, 98.4], WOOD_DARK)
    for zz in (-72.6, 24.6):
        b.box([fx + 0.4, 23.6, zz], [2.4, 21.8, 1.2], WOOD_DARK)
    for zz in (-60.0, -24.0, 12.0):                         # held up from behind, and from below
        b.box([x0 + 1.4, 24.6, zz], [1.4, 20.0, 1.6], WOOD)
    for k in range(8):                                     # the cork has a grain
        b.box([fx - 0.24, 14.6 + k * 2.6, -24.0 + (k % 3 - 1) * 9.0], [0.08, 0.5, 60.0], "#b8894e", collide=False)
    shots = ((-62.0, 27.6, 13.0, 10.0, "ufo_photo0", 0.07), (-42.0, 21.4, 12.0, 9.4, "ufo_photo1", -0.09),
             (-23.0, 28.2, 14.0, 10.6, "ufo_photo2", 0.03),
             (-4.0, 20.6, 11.0, 9.0, "ufo_photo3", 0.11), (14.0, 27.4, 12.0, 9.6, "ufo_photo4", -0.06),
             (-61.0, 17.0, 9.0, 7.0, "ufo_note0", -0.12),
             (-23.0, 17.0, 9.0, 7.0, "ufo_note1", 0.1), (13.0, 16.6, 9.0, 7.0, "ufo_note2", 0.14))
    heads = []
    for zz, yy, w, h, painter, lean in shots:
        b.box([fx - 0.36, yy, zz], [w, h, 0.24], WHITE, r=[0.0, -math.pi / 2.0, lean], decal=painter, collide=False,
              material="neon")
        hy, hz = yy + h / 2.0 - 0.9, zz
        b.sphere([fx - 1.5, hy, hz], [2.0, 2.0, 2.0], [RED, LEMON, TURQ][len(heads) % 3])
        b.cyl([fx - 0.7, hy, hz], [0.4, 1.4, 0.4], CHROME, r=[0.0, 0.0, math.pi / 2.0], material="metal", collide=False)
        heads.append((fx - 1.2, hy, hz))
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (1, 5), (2, 6), (3, 6), (4, 7), (1, 6), (3, 7), (0, 2),
                 (2, 4)):
        _string(b, heads[i], heads[j], 0.34)
    _string(b, heads[6], (x0 - 0.6, 12.2, -47.0), 0.34)
    b.box([x0 - 0.7, 38.0, -24.0], [2.0, 4.6, 94.0], INK)
    _letters(b, x0 - 1.7, 38.0, -24.0, "MUSEUM OF DEFINITELY REAL EVIDENCE", 3.2, "x-", N_LIME)
    for yy in (35.9, 40.2):
        b.box([x0 - 1.7, yy, -24.0], [0.5, 0.4, 94.6], N_PINK, material="neon")
    _spill(b, x0 + 0.8, 38.0, -24.0, 130.0, 26.0, "x-", N_PINK)
    for zz in (-69.0, -25.0):
        _lamp(b, x0 - 13.0, zz, 0.0, 10.0, "x-", N_LIME)


def _frame(b: Area, x: float, y: float, z: float, w: float, h: float, painter: str, facing: str) -> None:
    """A picture in a gilt frame on a wall (its face at (x, z))."""
    dx, dz, turn = FACING[facing]
    b.box([x + dx * 0.05, y, z + dz * 0.05], [w + 1.0, h + 1.0, 0.1], "#d8b24a", r=[0.0, turn, 0.0], collide=False)
    b.box([x + dx * 0.09, y, z + dz * 0.09], [w, h, 0.1], WHITE, r=[0.0, turn, 0.0], decal=painter, collide=False,
          material="neon")


def _string(b: Area, p: Sequence[float], q: Sequence[float], w: float = 0.3, colour: str = "#e0202c") -> None:
    """A length of red string between two pins."""
    dx, dy, dz = q[0] - p[0], q[1] - p[1], q[2] - p[2]
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    b.box([(p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0, (p[2] + q[2]) / 2.0], [w, w, length], colour,
          r=[-math.asin(dy / length), math.atan2(dx, dz), 0.0], collide=False)


# ============================================================ area whatever
def _bunker(b: Area) -> None:
    """Area Whatever, twenty down: in from the crater by the storm drain, out
    by the truck ramp in the shed, or by a cupboard in the museum.  A loop of
    white rooms, and a hangar eight deeper still with something in it."""
    y, c = UNDER_Y, UNDER_ROOF
    F, P = "#9aa6c4", PIT_Y
    # ---- floors, and one roof over the lot (the shaft and the ramp cut through it)
    rooms = {"desk": rect(124.0, 192.0, 35.0, 82.0), "spine": rect(136.0, 154.0, -46.0, 35.0),
             "tea": rect(154.0, 192.0, 18.0, 35.0),
             "tanks": rect(154.0, 192.0, -46.0, 8.0), "files": rect(136.0, 192.0, -90.0, -46.0),
             "wash": rect(192.0, 210.0, -62.0, -42.0)}
    tone = {"desk": "#b9c4dc", "spine": F, "tea": "#c8b8a8", "tanks": "#7f96a8", "files": "#9a94a8", "wash": "#8fb4c0"}
    for name, r in rooms.items():
        slab(b, r, y, 1.0, tone[name], studs=True)
    pit = rect(203.0, 253.0, -28.0, 40.0)
    hangar = rect(192.0, 266.0, -42.0, 57.0)
    _fill(b, [hangar], P - 1.0, y, "#8a93b4", holes=[pit], studs=True)
    slab(b, pit, P, 1.0, "#6c7596", studs=True)
    roof = rect(124.0, 266.0, -90.0, 82.0)
    out = [rect(210.0, 266.0, -90.0, -42.0), rect(192.0, 210.0, -90.0, -62.0), rect(124.0, 136.0, -90.0, 35.0),
           rect(192.0, 266.0, 57.0, 82.0),
           rect(SHAFT[0], SHAFT[1], SHAFT[2], SHAFT[3]), rect(RAMP[0], RAMP[1], 55.0, 57.0)]
    for r in carve(roof, out):
        slab(b, r, -6.03, -6.03 - c, "#c4cde0")
    # ---- walls: white, a black foot, a stripe to follow
    foot, stripe = (y, y + 0.8, INK), lambda col: (y + 3.6, y + 4.3, col)
    G, O, K = stripe(N_GREEN), stripe(ORANGE), stripe(PINK)
    hi = y + 10.4
    _run(b, "z", 124.0, 126.0, 35.0, 82.0, y, c, LAB, [(TUNNEL[0], TUNNEL[1], c)], (foot, G), (1,))
    _run(b, "x", 80.0, 82.0, 126.0, 190.0, y, c, LAB, [], (foot, G), (-1,))
    _run(b, "x", 35.0, 37.0, 126.0, 190.0, y, c, LAB, [(139.0, 151.0, hi)], (foot, G))
    _run(b, "z", 136.0, 138.0, -90.0, 35.0, y, c, LAB, [], (foot, O), (1,))
    _run(b, "z", 152.0, 154.0, -44.0, 35.0, y, c, LAB, [(-24.0, -14.0, hi), (SHAFT[2], SHAFT[3], hi), (23.0, 31.0, hi)],
         (foot, O),
         windows=[(-40.0, -28.0, y + 3.4, y + 9.4), (-10.0, 2.0, y + 3.4, y + 9.4)])
    _run(b, "x", 18.0, 20.0, 154.0, 190.0, y, c, LAB, [], (foot, K), (1,))
    _run(b, "x", 6.0, 8.0, 154.0, 190.0, y, c, LAB, [], (foot, G), (-1,))
    _run(b, "x", -46.0, -44.0, 138.0, 190.0, y, c, LAB, [(139.0, 151.0, hi), (166.0, 176.0, hi)], (foot, O))
    _run(b, "x", -90.0, -88.0, 138.0, 190.0, y, c, LAB, [], (foot, O), (1,))
    _run(b, "z", 190.0, 192.0, -90.0, 82.0, y, c, LAB, [(-58.0, -49.0, hi), (-24.0, -14.0, hi), (23.0, 31.0, hi),
                                                        (40.0, 50.0, hi)], (foot, G))
    _run(b, "x", -42.0, -40.0, 192.0, 266.0, y, c, LAB_DARK, [(194.0, 204.0, hi)], (foot, G))
    _run(b, "z", 208.0, 210.0, -62.0, -42.0, y, c, LAB, [], (foot, K), (-1,))
    _run(b, "x", -62.0, -60.0, 192.0, 208.0, y, c, LAB, [], (foot, K), (1,))
    _run(b, "z", 264.0, 266.0, -40.0, 57.0, y, c, LAB_DARK, [], (foot, G), (-1,))
    _run(b, "x", 55.0, 57.0, 192.0, 264.0, y, c, LAB_DARK, [(RAMP[0], RAMP[1], c)], (foot, G), (-1,))
    # ---- light: a tube down every room, pools of it on the floors
    for x, z, length, axis, col in ((158.0, 58.5, 56.0, "x", N_WHITE), (158.0, 70.0, 56.0, "x", N_CYAN),
                                    (158.0, 46.0, 56.0, "x", N_CYAN),
                                    (145.0, -5.0, 74.0, "z", N_WHITE), (141.0, -5.0, 74.0, "z", N_GREEN),
                                    (149.0, -5.0, 74.0, "z", N_GREEN),
                                    (172.0, 27.5, 30.0, "x", N_AMBER), (172.0, -19.0, 32.0, "x", N_GREEN),
                                    (164.0, -67.0, 46.0, "x", N_AMBER),
                                    (164.0, -50.5, 46.0, "x", N_WHITE), (200.0, -51.0, 12.0, "x", N_CYAN)):
        strip_light(b, x, z, c, length, axis, col, 1.4)
    for x, z, r, col in ((140.0, 58.0, 15.0, N_CYAN), (172.0, 58.0, 17.0, N_WHITE), (145.0, 22.0, 9.0, N_WHITE),
                         (145.0, -4.0, 9.0, N_GREEN),
                         (145.0, -32.0, 9.0, N_WHITE), (172.0, 27.0, 10.0, N_AMBER), (172.0, -19.0, 16.0, N_GREEN),
                         (160.0, -52.0, 12.0, N_AMBER),
                         (182.0, -84.0, 9.0, N_AMBER), (200.0, -51.0, 8.0, N_CYAN)):
        _light(b, x, y, z, r, col)
    _reception(b)
    _specimens(b)
    _archive(b)
    _tearoom(b)
    _hangar(b, pit)
    # ---- the wash: everybody goes through it, nobody knows what it washes off
    b.rig("ufo_mister", 201.0, c, -51.0, 0.0, floor=y)
    for x in (195.0, 207.0):
        b.box([x, y + 5.0, -51.0], [0.8, 10.0, 12.0], TURQ)
        b.box([x + (0.46 if x < 200 else -0.46), y + 5.0, -51.0], [0.12, 9.0, 0.6], N_CYAN, material="neon",
              collide=False)
    # ---- the janitor's stair
    flight(b, "x", 190.0, 154.0, SHAFT[2], SHAFT[3], MUSEUM_Y, y, "#b0bcd6", fill=y - 0.6, lights=N_AMBER)
    for z0, z1 in ((SHAFT[2] - 1.0, SHAFT[2]), (SHAFT[3], SHAFT[3] + 1.0)):
        slab(b, rect(154.0, 190.0, z0, z1), 0.0, 6.03, LAB_DARK)
    slab(b, rect(152.0, 154.0, SHAFT[2], SHAFT[3]), -0.02, 9.58,
         LAB_DARK)                          # over the door at its foot
    for x in (173.0, 165.5, 158.0):
        b.box([x, MUSEUM_Y - 21.6 * (190.0 - x) / 36.0 + 6.8, SHAFT[2] + 0.06], [3.0, 0.6, 0.12], N_AMBER,
              material="neon", collide=False)
    _storm_drain(b)


def _reception(b: Area) -> None:
    y = UNDER_Y
    b.box([172.0, y + 1.9, 58.0], [3.4, 3.8, 18.0], TEAL)
    b.box([170.6, y + 4.0, 58.0], [5.0, 0.4, 19.0], WHITE)
    b.box([170.24, y + 2.2, 58.0], [0.12, 0.4, 16.0], N_CYAN, material="neon", collide=False)
    _poster(b, 190.0, y + 8.0, 65.0, 13.0, 9.0, "ufo_seal", "x-", lit=True)
    _poster(b, 150.0, y + 7.8, 80.0, 20.0, 8.0, "ufo_map", "z-", lit=True)
    _neon(b, 145.0, y + 11.9, 37.0, 11.0, 2.2, "EVERYTHING|ELSE", "z+", N_LIME, N_LIME)
    _neon(b, 190.0, y + 11.9, 45.0, 9.0, 2.2, "NOTHING|TO SEE", "x-", N_AMBER, N_RED)
    for k in range(5):
        _chair(b, 132.0 + k * 3.4, y, 77.4, "z-", [TURQ, CORAL][k % 2])
    for z in (54.0, 60.0, 66.0):                            # the turnstiles, which count down
        b.box([156.0, y + 1.7, z], [5.0, 3.4, 1.0], CHROME, material="metal")
        b.box([156.0, y + 3.5, z], [5.0, 0.3, 1.2], N_GREEN, material="neon")
    _cactus(b, 129.4, 40.6, y, 0.8, 1, N_PINK)
    b.box([129.4, y + 0.02, 40.6], [4.0, 0.1, 4.0], ORANGE)
    supply_ammo(b, 183.0, y, 76.0, "z-")
    barrel_spot(b, 130.0, y, 45.0)


def _specimens(b: Area) -> None:
    """Eight tanks of green and what is in them (it is all rubber)."""
    y = UNDER_Y
    spots = [(x, z) for x in (161.0, 183.0) for z in (-38.0, -28.5, -9.0, 0.6)]
    for k, (x, z) in enumerate(spots):
        b.cyl([x, y + 0.8, z], [8.4, 1.6, 8.4], INK, material="metal")
        b.cyl([x, y + 1.75, z], [7.6, 0.3, 7.6], N_GREEN, material="neon", collide=False)
        b.cyl([x, y + 6.0, z], [6.8, 8.6, 6.8], "#7dffa0", material="glass", alpha=0.3)
        b.cyl([x, y + 11.4, z], [8.0, 2.2, 8.0], INK, material="metal")
        b.cyl([x, y + 13.0, z], [2.0, 1.3, 2.0], CHROME_DARK, material="metal")
        _light(b, x, y, z, 9.0, N_GREEN)
        _placard(b, x + (5.6 if x < 170 else -5.6), y, z, ["IT IS RUBBER", "IT IS RUBBER", "IT IS ALSO RUBBER",
                                                           "DO NOT TAP", "IT IS RUBBER", "ONE SOCK (LEFT)",
                                                           "IT IS ALSO RUBBER", "ON HOLIDAY"][k],
                 "x+" if x < 170 else "x-")
    b.rig("ufo_specimens", 172.0, y + 6.0, -19.0, 0.0, at=[[round(x - 172.0, 2), round(z + 19.0, 2)] for x, z in spots])
    b.box([172.0, y + 1.5, -36.0], [5.0, 3.0, 9.0], HULL)
    b.box([172.0, y + 3.2, -36.0], [5.6, 0.4, 9.6], WHITE)
    for z in (-39.0, -36.0, -33.0):
        b.box([172.0, y + 4.6, z], [0.8, 2.2, 2.4], INK)
        b.box([171.54, y + 4.6, z], [0.1, 1.7, 1.9], N_GREEN, material="neon", collide=False, decal="")
    supply_med(b, 172.0, y, 4.0, "z-")


def _archive(b: Area) -> None:
    """Shelf fifty-one, and the socks."""
    y = UNDER_Y
    for i, x in enumerate((146.0, 156.0, 166.0, 176.0)):
        for z0, z1 in ((-82.0, -57.0),):
            for yy in (0.4, 4.0, 7.6):
                slab(b, rect(x - 1.7, x + 1.7, z0, z1), y + yy, 0.4, STEEL, material="metal")
            for z in (z0 + 0.4, (z0 + z1) / 2.0, z1 - 0.4):
                b.box([x, y + 5.4, z], [3.5, 10.8, 0.6], STEEL_DARK, material="metal")
            for lvl, yy in enumerate((0.4, 4.0, 7.6)):
                for k in range(6):
                    z = z0 + 2.3 + k * 4.1
                    if (i * 5 + lvl * 3 + k) % 7 == 0:
                        continue
                    h = 2.2 + ((i + k * 3 + lvl) % 3) * 0.35
                    b.box([x, y + yy + h / 2.0, z], [2.9, h, 3.0], ["#b8925a", "#a88450", "#c8a26a"][(i + k + lvl) % 3],
                          r=[0.0, math.pi / 2.0 if (i + k) % 2 else -math.pi / 2.0, 0.0], decal="ufo_crate")
    _neon(b, 161.0, y + 12.0, -88.0, 10.0, 2.2, "*SHELF 51", "z+", N_AMBER, N_AMBER)
    # the socks: everything dryer three ever took
    rng = random.Random(51)
    heap = Round(184.6, -82.6, 2.0)
    for k, r in enumerate((5.0, 3.6, 2.2)):
        _fill(b, [(max(p[0], 178.6), min(p[1], 190.0), max(p[2], -88.0), p[3]) for p in heap.disc(r)], y + k * 1.5,
              y + (k + 1) * 1.5, ["#d8507a", "#3aa8b0", "#e8c84a"][k])
    for k in range(46):
        a, d = rng.uniform(0, math.tau), math.sqrt(rng.random()) * 4.8
        lvl = 1.5 * (3 if d < 2.0 else (2 if d < 3.4 else 1))
        x, z = min(188.8, 184.6 + math.sin(a) * d), max(-87.0, -82.6 + math.cos(a) * d)
        b.box([x, y + lvl + 0.1, z], [0.6, 0.36, 1.5], rng.choice([PINK, TURQ, LEMON, PURPLE, CORAL, ALIEN, WHITE,
                "#1a2a5a"]),
              r=[rng.uniform(-0.3, 0.3), a * 3.0, rng.uniform(-0.3, 0.3)], collide=False)
    _poster(b, 190.0, y + 8.6, -79.0, 9.0, 4.4, "ufo_socks_found", "x-", lit=True)
    supply_ammo(b, 141.6, y, -86.0, "z+")
    barrel_spot(b, 171.0, y, -85.4)


def _tearoom(b: Area) -> None:
    """Where they have their lunch.  The wall is for the human of the month."""
    y = UNDER_Y
    _print(b, rect(154.0, 190.0, 20.0, 35.0), y, "ufo_boomerang", "#c8b8a8")
    for k in range(5):
        _frame(b, 159.6 + k * 6.0, y + 7.0, 20.0, 3.6, 4.6, "ufo_human%d" % k, "z+")
    _neon(b, 171.6, y + 11.6, 20.0, 18.0, 2.2, "*HUMAN OF THE MONTH", "z+", N_LIME, N_LIME)
    _table(b, 170.0, y, 29.0, 9.0, 3.6, WHITE, print_="ufo_boomerang")
    for x in (167.0, 173.0):
        _chair(b, x, y, 32.4, "z-", CORAL)
    b.box([187.8, y + 3.6, 33.0], [3.4, 7.2, 3.0], RED)
    _poster(b, 187.8, y + 4.0, 31.5, 2.8, 5.6, "ufo_vending", "z-", lit=True)
    b.box([157.0, y + 1.6, 33.2], [5.0, 3.2, 3.0], TURQ)
    b.box([157.0, y + 4.1, 33.4], [3.4, 1.8, 2.0], INK)
    b.box([156.6, y + 4.1, 32.34], [2.2, 1.3, 0.1], N_AMBER, material="neon", collide=False)


def _hangar(b: Area, pit: Rect) -> None:
    """The hangar: a gallery all round at the level of the corridors, a floor
    eight below it, and on trestles in the middle, under a sheet nobody is
    allowed to lift, the one from 1953.  (The one in the crater is plaster.)"""
    y, P, c = UNDER_Y, PIT_Y, UNDER_ROOF
    x0, x1, z0, z1 = pit
    # the ways down: two stairs in the pit's corners
    flight(b, "x", x0, x0 + 14.0, z1 - 9.0, z1, y, P, "#a4aecb", fill=P, lights=N_AMBER)
    flight(b, "x", x1, x1 - 14.0, z0, z0 + 9.0, y, P, "#a4aecb", fill=P, lights=N_AMBER)
    rail = LEMON
    wall(b, "x", z1 + 0.4, 0.8, x0, x1, y, y + 2.6, rail)
    wall(b, "x", z0 - 0.4, 0.8, x0, x1, y, y + 2.6, rail)
    wall(b, "z", x0 - 0.4, 0.8, z0 - 0.8, z1 - 9.0, y, y + 2.6, rail)
    wall(b, "z", x1 + 0.4, 0.8, z0 + 9.0, z1 + 0.8, y, y + 2.6, rail)
    for z in range(-24, 28, 8):                              # hazard stripes round the drop
        b.box([x0 - 0.86, y + 1.3, z], [0.12, 1.8, 3.6], INK, collide=False)
        b.box([x1 + 0.86, y + 1.3, z + 12.0], [0.12, 1.8, 3.6], INK, collide=False)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    # it: trestles, a belly you can see the glow of, the sheet over the rest (a rig)
    for k in range(6):
        a = (k + 0.5) * math.tau / 6.0
        x, z = cx + math.sin(a) * 11.0, cz + math.cos(a) * 11.0
        b.box([x, P + 1.5, z], [2.4, 3.0, 2.4], ORANGE)
        b.box([x, P + 3.2, z], [3.2, 0.4, 3.2], INK)
    b.add("hemi", [cx, P + 4.9, cz], [34.0, 3.4, 34.0], CHROME, r=[math.pi, 0.0, 0.0], material="metal", collide=False)
    b.cyl([cx, P + 3.3, cz], [9.0, 0.3, 9.0], N_GREEN, material="neon", collide=False)
    body = Round(cx, cz, 4.0)
    _fill(b, body.disc(17.6), P + 3.4, P + 8.4, "#cfc8b8", alpha=0.0)
    _fill(b, body.disc(9.0), P + 8.4, P + 13.0, "#cfc8b8", alpha=0.0)
    b.rig("ufo_sheet", cx, P + 6.6, cz, 0.0, r=18.6, floor=P)
    _light(b, cx, P, cz, 26.0, N_GREEN)
    for text, x, z, f in (("DO NOT LIFT THE SHEET", cx, cz - 22.0, "z-"),
                          ("IT IS A BOAT", cx - 24.0 + 1.0, cz + 3.0, "x-"),
                          ("PROPERTY OF NOBODY", cx + 23.0, cz - 3.0, "x+")):
        _placard(b, x, P, z, text, f)
    # what a hangar has: the lamps, a gantry, crates, a generator, a cart
    for x in (208.0, 228.0, 248.0):
        for z in (-16.0, 6.0, 28.0):
            b.cyl([x, c - 0.9, z], [6.0, 1.4, 6.0], INK, material="metal")
            b.cyl([x, c - 1.68, z], [4.8, 0.2, 4.8], N_WHITE, material="neon", collide=False)
            b.cyl([x, c - 0.1, z], [1.0, 0.4, 1.0], INK, collide=False)
            _light(b, x, P, z, 13.0, N_WHITE)
    for z in (-5.0, 17.0):
        b.box([228.0, c - 0.7, z], [70.0, 1.4, 1.6], ORANGE, material="metal", collide=False)
    for x, z, n in ((207.4, -23.0, 2), (212.4, -23.6, 1), (207.6, -17.4, 1), (248.4, 35.0, 2), (243.2, 36.0, 1),
                    (248.6, 29.6, 1)):
        for j in range(n):
            b.box([x, P + 2.1 + j * 4.2, z], [4.2, 4.2, 4.2], "#b8925a", decal="ufo_crate")
    b.box([259.0, y + 2.4, 10.0], [6.0, 4.8, 10.0], TEAL, material="metal")
    b.box([255.94, y + 3.4, 10.0], [0.12, 1.6, 8.0], N_CYAN, material="neon", collide=False)
    supply_ammo(b, 258.0, y, -34.0, "z+")
    supply_med(b, 197.0, y, 52.6, "z-")
    supply_ammo(b, 207.0, P, 10.0, "x+")
    barrel_spot(b, 242.0, P, -8.0)
    barrel_spot(b, 214.0, P, 24.0)
    barrel_spot(b, 258.6, y, 34.0)


def _storm_drain(b: Area) -> None:
    """The way in from the crater: a cutting through the steps of the bowl,
    a mouth in the rim with a sign that protests too much, and forty-five
    units of ramp under the town."""
    z0, z1 = TUNNEL
    f, y = CRATER_FLOOR, UNDER_Y
    flight(b, "x", 80.0, 124.0, z0, z1, f, y, "#8a93b4", fill=y - 1.0, lights=N_GREEN)
    # walls and ceilings, stepping down with it (the hill's own cut is behind them)
    for xa, xb, roof in ((80.0, 95.0, 6.0), (95.0, 105.0, 1.0), (105.0, 124.0, -3.0)):
        fa = f + (y - f) * (xa - 80.0) / 45.0
        for a, c in ((z0 - 1.0, z0), (z1, z1 + 1.0)):
            slab(b, rect(xa, xb, a, c), roof, roof - (y - 1.0 if xa > 90 else y - 1.0), LAB_DARK)
            zz = c + 0.06 if a < z0 else a - 0.06
            b.box([(xa + xb) / 2.0, fa + 6.4 - (0.0 if xa < 90 else 0.6), zz], [xb - xa, 0.5, 0.12], N_GREEN,
                  material="neon", collide=False)
        slab(b, rect(xa, xb, z0, z1), roof, 0.5, "#c4cde0")
        strip_light(b, (xa + xb) / 2.0, (z0 + z1) / 2.0, roof - 0.5, 9.0, "z", N_WHITE, 1.6)
    for x, lo_, hi_ in ((95.0, 0.5, 6.0), (105.0, -3.5, 1.0), (124.0, UNDER_ROOF, -3.0)):       # the drops between them
        slab(b, rect(x - 0.1, x + 0.7, z0, z1), hi_ - 0.04, hi_ - lo_ - 0.1, LAB)
    # the mouth: a concrete arch, and what it says it is
    for a, c in ((z0 - 2.0, z0), (z1, z1 + 2.0)):
        slab(b, rect(78.0, 80.0, a, c), 9.0, 9.0 - f, "#b8c0d8")
    slab(b, rect(78.0, 80.0, z0, z1), 9.0, 3.5, "#b8c0d8")
    _neon(b, 78.0, 7.25, (z0 + z1) / 2.0, 14.0, 2.9, "*STORM DRAIN/NOTHING ELSE", "x-", N_GREEN, N_GREEN)
    _light(b, 72.0, f, (z0 + z1) / 2.0, 11.0, N_GREEN)
    for z in (z0 + 1.6, z1 - 1.6):
        _halo(b, 77.4, 4.4, z, 4.0, N_GREEN)
        b.box([77.7, 4.4, z], [0.5, 1.6, 1.0], N_GREEN, material="neon")


def _shed(b: Area, s: Surfaces) -> None:
    """The Totally Normal Shed, which has a road going into the ground in it."""
    r = rect(226.0, 264.0, 46.0, 100.0)
    s.reserve(r)
    x0, x1, z0, z1 = r
    tin, tin2, h = "#a86a5a", "#8f5648", 17.0
    _fill(b, [rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4)], 0.0, 0.4, "#8a8ca4", holes=[RAMP])
    _run(b, "x", z1 - 1.4, z1, x0, x1, 0.0, h, tin, [(236.0, 254.0, 12.6)])
    _run(b, "x", z0, z0 + 1.4, x0, x1, 0.0, h, tin)
    _run(b, "z", x0, x0 + 1.4, z0 + 1.4, z1 - 1.4, 0.0, h, tin, [(74.0, 84.0, 10.0)], windows=[(54.0, 64.0, 6.0, 10.0)])
    _run(b, "z", x1 - 1.4, x1, z0 + 1.4, z1 - 1.4, 0.0, h, tin, [(58.0, 68.0, 10.0)], windows=[(80.0, 90.0, 6.0, 10.0)])
    slab(b, rect(236.0, 254.0, z1 - 1.4, z1), 0.4, 0.4, "#8a8ca4")
    slab(b, rect(x0, x0 + 1.4, 74.0, 84.0), 0.4, 0.4, "#8a8ca4")
    slab(b, rect(x1 - 1.4, x1, 58.0, 68.0), 0.4, 0.4, "#8a8ca4")
    for k in range(9):                                     # the ribs of the tin
        for x in (x0 - 0.1, x1 + 0.1):
            z = z0 + 3.0 + k * 6.0
            if (x < x0 and 72.6 < z < 85.4) or (x > x1 and 56.6 < z < 69.4):
                continue
            b.box([x, h / 2.0, z], [0.2, h, 0.8], tin2)
    for k in range(5):                                     # a roof in steps, a cupola with a light in it
        i = k * 3.6
        slab(b, rect(x0 - 1.0 + i, x1 + 1.0 - i, z0 - 1.0, z1 + 1.0), h + 1.4 * (k + 1), 1.4,
             tin2 if k % 2 else "#7a4a40", material="metal")
    b.box([245.0, h + 9.2, 73.0], [6.0, 4.4, 8.0], WHITE)
    b.box([245.0, h + 11.8, 73.0], [7.4, 0.8, 9.4], tin2)
    b.box([245.0, h + 9.4, 73.0], [6.2, 2.0, 5.0], N_RED, material="neon", collide=False)
    # what is in it: a road, the rails either side, a rake
    flight(b, "z", RAMP[3], 57.0, RAMP[0], RAMP[1], 0.4, UNDER_Y, "#7f88a8", fill=UNDER_Y - 1.0, lights=N_AMBER)
    for a, c in ((RAMP[0] - 1.0, RAMP[0]), (RAMP[1], RAMP[1] + 1.0)):
        slab(b, rect(a, c, RAMP[2], RAMP[3] - 2.0), 3.0, 2.6, LEMON)
        slab(b, rect(a, c, 57.0, RAMP[3]), -6.0, 15.0, LAB_DARK)
    slab(b, rect(RAMP[0] - 1.0, RAMP[1] + 1.0, RAMP[2] - 1.0, RAMP[2]), 3.0, 2.6, LEMON)
    for k in range(3):
        for x in (RAMP[0] + 0.06, RAMP[1] - 0.06):
            b.box([x, -4.0 - k * 5.2, 82.0 - k * 9.0], [0.12, 0.6, 6.0], N_AMBER, material="neon", collide=False)
    _ceiling(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), h, N_AMBER, 16.0)
    b.box([231.0, 2.2, 49.6], [6.0, 3.6, 3.0], WOOD)
    b.box([259.0, 3.6, 49.4], [5.0, 6.4, 2.6], HULL, material="metal")
    _neon(b, 245.0, 14.6, z1, 24.0, 3.0, "*A TOTALLY NORMAL SHED", "z+", N_AMBER, N_AMBER)
    _neon(b, x0, 12.4, 79.0, 12.0, 2.4, "*JUST RAKES", "x-", N_AMBER, N_AMBER)
    _glow(b, rect(234.0, 256.0, z1, z1 + 18.0), 0.0, N_AMBER)
    _glow(b, rect(x0 - 12.0, x0, 72.0, 86.0), 0.0, N_AMBER)
    barrel_spot(b, 230.6, 0.4, 92.0)


# ============================================================== the midway
def _awning(b: Area, area: Rect, y: float, c1: str, c2: str, along: str = "x", w: float = 3.0, h: float = 0.6) -> None:
    """A striped roof, flat (stripes across ``along``)."""
    x0, x1, z0, z1 = area
    lo, hi = (x0, x1) if along == "x" else (z0, z1)
    n = max(2, int(round((hi - lo) / w)))
    for k in range(n):
        a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
        slab(b, rect(a, c, z0, z1) if along == "x" else rect(x0, x1, a, c), y + h, h, (c1, c2)[k % 2])


def _tent(b: Area, area: Rect, y: float, h: float, c1: str, c2: str, doors: Dict[str, Sequence[Tuple[float, float]]],
          tiers: int = 4, rise: float = 2.2) -> None:
    """A big top: striped canvas walls with ways in, and a roof going up in
    steps to a pennant."""
    x0, x1, z0, z1 = area
    for side in ("x-", "x+", "z-", "z+"):
        along_x = side[0] == "z"
        lo, hi = (x0 + 0.8, x1 - 0.8) if along_x else (z0, z1)
        n = int(round((hi - lo) / 3.0))
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            bottom = y
            if any(d0 - 0.1 < (a + c) / 2.0 < d1 + 0.1 for d0, d1 in doors.get(side, ())):
                bottom = y + 9.4
            r = {"x-": rect(x0, x0 + 0.8, a, c), "x+": rect(x1 - 0.8, x1, a, c), "z-": rect(a, c, z0, z0 + 0.8),
                 "z+": rect(a, c, z1 - 0.8, z1)}[side]
            slab(b, r, y + h, y + h - bottom, (c1, c2)[k % 2])
    w, d = (x1 - x0) / 2.0, (z1 - z0) / 2.0
    for k in range(tiers):
        f = k / float(tiers)
        slab(b, rect(x0 - 1.0 + w * f, x1 + 1.0 - w * f, z0 - 1.0 + d * f, z1 + 1.0 - d * f), y + h + rise * (k + 1),
             rise, (c1, c2)[k % 2])
    top = y + h + rise * tiers
    b.cyl([(x0 + x1) / 2.0, top + 3.0, (z0 + z1) / 2.0], [0.6, 6.0, 0.6], CHROME, material="metal")


def _truck(b: Area, x: float, z: float, y: float, face: str, colour: str, text: str, tube: str) -> None:
    """A food truck, hatch up, somebody's chips still going."""
    dx, dz, turn = FACING[face]
    along_x = bool(dz)

    def box(u: float, yy: float, v: float, lu: float, ly: float, lv: float, c: str, **kw) -> None:
        # u along the truck, v out of its hatch
        b.box([x + (u if along_x else v * dx), y + yy, z + (v * dz if along_x else u)],
              [lu, ly, lv] if along_x else [lv, ly, lu], c, **kw)
    box(0.0, 1.0, 0.0, 15.0, 1.0, 6.4, INK)
    box(-1.0, 5.5, 0.0, 14.0, 8.0, 7.0, colour)
    box(8.0, 4.0, 0.0, 4.0, 5.0, 6.8, colour)
    box(8.6, 7.4, 0.0, 2.8, 1.8, 6.4, "#24323c")
    box(-1.0, 9.8, 0.0, 14.6, 0.6, 7.6, WHITE)
    box(-1.4, 6.6, 3.56, 9.6, 3.6, 0.12, N_AMBER, material="neon", collide=False)
    box(-1.4, 4.3, 4.3, 10.4, 0.4, 1.6, WHITE)
    box(-1.4, 9.0, 5.0, 10.4, 0.4, 3.2, tube)
    for k in range(3):
        box(-4.4 + k * 3.0, 5.0, 4.2, 1.2, 1.0, 1.0, [ORANGE, RED, LEMON][k])
    for u in (-5.6, 5.4):
        for v in (-3.2, 3.2):
            b.cyl([x + (u if along_x else v), y + 1.3, z + (v if along_x else u)], [2.6, 1.0, 2.6], INK,
                  r=[math.pi / 2.0, 0.0, 0.0] if along_x else [0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([x + (-1.0 if along_x else 0.0), y + 12.0, z + (0.0 if along_x else -1.0)],
          [13.0, 3.8, 0.8] if along_x else [0.8, 3.8, 13.0], INK)
    _neon(b, x + (-1.0 if along_x else dx * 0.4), y + 12.0, z + (dz * 0.4 if along_x else -1.0), 13.0, 3.8, text, face,
          N_LIME, tube)
    _light(b, x + dx * 9.0, y, z + dz * 9.0, 9.0, N_AMBER)
    for v in (-3.4, 3.4):
        _halo(b, x + (v if along_x else dx * 5.0), y + 8.6, z + (dz * 5.0 if along_x else v), 3.4, N_AMBER)


def _midway(b: Area, s: Surfaces) -> None:
    """The festival's midway: a street off the end of the avenue, a terrace
    above it with the big rides, a pit below it with the bumper saucers in."""
    y, cy = MID_Y, COW_Y
    s.reserve(rect(-275.0, -105.0, -96.0, 50.0))
    # ---- the way in: two rockets and an arch between them
    for z in (-62.0, -32.0):
        b.cyl([-101.0, 8.0, z], [5.0, 16.0, 5.0], WHITE)
        b.cyl([-101.0, 6.0, z], [5.4, 2.0, 5.4], RED)
        b.cyl([-101.0, 12.0, z], [5.4, 1.0, 5.4], TURQ)
        b.cone([-101.0, 19.6, z], [5.0, 7.2, 5.0], RED)
        for ax, az in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
            b.box([-101.0 + ax * 3.4, 2.2, z + az * 3.4], [2.8 if ax else 0.6, 4.4, 0.6 if ax else 2.8], RED)
    b.box([-101.0, 19.0, -47.0], [1.6, 5.4, 25.2], INK)
    for face, dx in (("x+", 0.8), ("x-", -0.8)):
        _letters(b, -101.0 + dx, 19.0, -47.0, "MIDWAY", 4.0, face)
    for yy in (16.1, 21.9):
        b.box([-101.0, yy, -47.0], [2.0, 0.4, 25.4], N_PINK, material="neon")
    b.box([-101.0, 24.0, -47.0], [0.8, 4.0, 0.8], CHROME_DARK, material="metal")
    b.add("hemi", [-101.0, 27.2, -47.0], [13.0, 2.6, 13.0], CHROME, material="metal", collide=False)
    b.add("hemi", [-101.0, 25.4, -47.0], [13.0, 1.2, 13.0], CHROME_DARK, r=[math.pi, 0.0, 0.0], material="metal",
          collide=False)
    b.add("hemi", [-101.0, 29.0, -47.0], [6.0, 3.0, 6.0], N_GREEN, material="neon", collide=False)
    _halo(b, -101.0, 28.6, -47.0, 9.0, N_GREEN)
    _spill(b, -101.0, 19.0, -47.0, 44.0, 26.0, "x+", N_PINK)
    b.rig("ufo_tubemen", -96.0, 0.0, -47.0, 0.0, at=[[0.0, 0.0, -20.0], [0.0, 0.0, 20.0], [-170.0, 0.0, -14.0]])
    # ---- the street: boards down the middle of it, light on them
    for k in range(9):
        a = -258.0 + k * 17.4
        slab(b, rect(a, a + 16.4, -53.0, -41.0), 0.3, 0.3, ["#c49a7a", "#b48a6e"][k % 2], studs=True)
        _light(b, a + 8.2, 0.3, -47.0, 11.0, [N_PINK, N_AMBER, N_CYAN][k % 3])
    # ---- THE ABDUCTOR
    ax, az = -185.0, 14.0
    base = Round(ax, az, 4.0)
    _fill(b, base.disc(14.0), y, y + 1.0, "#5a4a9a", studs=True)
    _fan(b, ax, az, 14.2, y + 0.6, 24, (3.8, 0.5, 0.5), (N_GREEN,), material="neon")
    for dx in (-1.9, 1.9):
        for dz in (-1.9, 1.9):
            b.box([ax + dx, y + 1.0 + 37.0, az + dz], [0.9, 74.0, 0.9], CHROME, material="metal")
    for k in range(12):
        b.box([ax, y + 4.0 + k * 6.2, az], [4.7, 0.6, 4.7], [N_GREEN, N_LIME][k % 2], material="neon")
    b.box([ax, y + 3.0, az], [3.0, 4.0, 3.0], INK)
    b.add("hemi", [ax, y + 79.0, az], [30.0, 5.0, 30.0], CHROME, material="metal", collide=False)
    b.add("hemi", [ax, y + 75.0, az], [30.0, 3.0, 30.0], CHROME_DARK, r=[math.pi, 0.0, 0.0], material="metal",
          collide=False)
    b.add("hemi", [ax, y + 83.4, az], [12.0, 6.0, 12.0], N_GREEN, material="neon", alpha=0.75, collide=False)
    _halo(b, ax, y + 82.0, az, 20.0, N_GREEN)
    b.rig("ufo_abductor", ax, y + 1.0, az, 0.0, h=70.0, r=8.6)
    _light(b, ax, y + 1.0, az, 14.0, N_GREEN)
    b.box([ax, y + 2.4, az - 17.0], [15.0, 4.4, 0.8], INK)
    _neon(b, ax, y + 2.7, az - 17.4, 15.0, 3.6, "*THE ABDUCTOR", "z-", N_GREEN, N_PINK)
    # ---- THE SAUCER SWING
    sx, sz = -141.0, 14.0
    _fill(b, Round(sx, sz, 4.0).disc(9.0), y, y + 1.0, "#a83a7a", studs=True)
    b.cyl([sx, y + 12.0, sz], [4.0, 23.0, 4.0], WHITE)
    for k in range(5):
        b.cyl([sx, y + 3.4 + k * 4.4, sz], [4.4, 1.2, 4.4], [N_PINK, N_CYAN][k % 2], material="neon")
    b.rig("ufo_swing", sx, y + 23.0, sz, 0.0, n=10, r=8.0, drop=9.0)
    _light(b, sx, y, sz, 28.0, N_PINK)
    # ---- THE COW-ROUSEL, on its knoll
    cx, cz = -242.5, 12.5
    _fill(b, Round(cx, cz, 3.0).disc(15.0), cy, cy + 0.9, "#f0b8d0", studs=True)
    _fan(b, cx, cz, 15.2, cy + 0.5, 28, (3.5, 0.5, 0.5), (N_PINK, N_WHITE), material="neon")
    b.cyl([cx, cy + 0.9 + 7.0, cz], [7.0, 14.0, 7.0], WHITE)
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([cx + math.sin(a) * 3.3, cy + 7.9, cz + math.cos(a) * 3.3], [2.0, 9.0, 0.5], [N_PINK, N_AMBER][k % 2],
              r=[0.0, a, 0.0], material="neon")
    for k in range(4):                                     # the canopy: a cake of stripes
        _fill(b, Round(cx, cz, 3.0).disc(16.4 - k * 3.6), cy + 15.0 + k * 1.5, cy + 16.5 + k * 1.5,
              [PINK, WHITE][k % 2])
    _fan(b, cx, cz, 16.9, cy + 14.6, 28, (3.8, 2.0, 0.5), (PINK, WHITE))
    b.cyl([cx, cy + 23.0, cz], [2.0, 4.0, 2.0], "#d8b24a", material="metal")
    b.rig("ufo_cowrousel", cx, cy + 0.9, cz, 0.0, r=10.6, h=13.4, n=7)
    _light(b, cx, cy + 0.9, cz, 14.0, N_AMBER)
    b.box([cx, cy + 25.0, cz], [24.0, 3.4, 1.0], INK)
    for face, dz in (("z-", -0.5), ("z+", 0.5)):
        _letters(b, cx, cy + 25.0, cz + dz, "COW ROUSEL", 2.6, face, N_AMBER)
    # ---- BUMPER SAUCERS, in the pit, under a roof of lights
    x0, x1, z0, z1 = ARENA
    _print(b, rect(x0 + 5.0, x1 - 5.0, z0 + 5.0, z1 - 5.0), -3.2, "ufo_rink", "#3a3466")
    for px in (x0 + 1.0, x1 - 1.0):
        for pz in (z0 + 1.0, z1 - 1.0):
            b.box([px, 5.2, pz], [1.6, 13.6, 1.6], CHROME, material="metal")
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 12.8, 0.8, "#4a3a8a", studs=True)
    for k in range(4):
        z = z0 + 4.4 + k * 8.7
        strip_light(b, (x0 + x1) / 2.0, z, 12.0, 46.0, "x", [N_PINK, N_CYAN, N_LIME, N_VIOLET][k], 1.0)
    for r in (rect(x0 - 1.0, x1 + 1.0, z1 + 1.0, z1 + 1.3), rect(x0 - 1.0, x1 + 1.0, z0 - 1.3, z0 - 1.0)):
        slab(b, r, 12.6, 0.5, N_PINK, material="neon", collide=False)
    b.box([(x0 + x1) / 2.0, 14.9, z1 + 0.2], [40.0, 4.2, 0.8], INK)
    _letters(b, (x0 + x1) / 2.0, 14.9, z1 + 0.6, "BUMPER SAUCERS", 3.0, "z+", N_CYAN)
    _spill(b, (x0 + x1) / 2.0, 14.9, z1 - 0.4, 60.0, 20.0, "z+", N_CYAN)
    b.rig("ufo_bumpers", (x0 + x1) / 2.0, -3.2, (z0 + z1) / 2.0, 0.0, w=36.0, d=21.0, n=6)
    # ---- FLYING PIES, the tent
    tent = rect(-152.0, -116.0, -94.0, -64.0)
    slab(b, rect(-151.2, -116.8, -93.2, -64.8), 0.3, 0.3, "#d8b890", studs=True)
    _tent(b, tent, 0.0, 12.0, RED, WHITE, {"z+": [(-139.0, -129.0)], "x+": [(-84.0, -75.0)], "x-": [(-84.0, -75.0)]})
    for k in range(3):
        for zz in (-88.6, -72.4):
            _table(b, -144.0 + k * 10.0, 0.3, zz, 7.0, 3.6, WHITE, WOOD)
            for j in range(2):
                b.cyl([-145.6 + k * 10.0 + j * 3.2, 3.5, zz], [2.0, 0.5, 2.0], "#d89a4a")
                b.cyl([-145.6 + k * 10.0 + j * 3.2, 3.84, zz], [1.6, 0.24, 1.6], [PINK, PURPLE, LEMON][(k + j) % 3])
    _ceiling(b, rect(-150.0, -118.0, -92.0, -66.0), 12.0, N_AMBER, 13.0)
    b.box([-134.0, 14.6, -63.6], [22.0, 3.6, 0.8], INK)
    _letters(b, -134.0, 14.6, -63.2, "FLYING PIES", 2.6, "z+", N_AMBER)
    b.rig("ufo_pies", -134.0, 9.0, -79.0, 0.0, r=9.0)
    _glow(b, rect(-142.0, -126.0, -66.0, -54.0), 0.0, N_AMBER)
    supply_med(b, -119.0, 0.3, -90.6, "x-")
    # ---- MARTIAN MARCH, the gallery: tin ones, going left, for ever
    slab(b, rect(-268.0, -228.0, -94.0, -74.0), 0.8, 0.8, "#7a5a9a", studs=True)
    _run(b, "x", -94.0, -92.8, -268.0, -228.0, 0.8, 14.0, "#2a1a4a")
    for x in (-268.0, -229.2):
        _run(b, "z", x, x + 1.2, -92.8, -78.0, 0.8, 14.0, PURPLE)
    b.box([-248.0, 0.8 + 1.6, -78.0], [30.0, 3.2, 2.4], WHITE)
    b.box([-248.0, 0.8 + 3.4, -78.0], [31.0, 0.4, 3.2], PINK)
    _awning(b, rect(-269.0, -227.0, -94.6, -73.0), 14.0, PURPLE, LEMON, "x", 3.5, 0.8)
    b.rig("ufo_gallery", -248.0, 0.8, -91.0, 0.0, w=34.0)
    b.box([-248.0, 16.8, -73.4], [30.0, 4.0, 0.8], INK)
    _letters(b, -248.0, 16.8, -73.0, "MARTIAN MARCH", 2.6, "z+", N_PINK)
    _light(b, -248.0, 0.8, -84.0, 14.0, N_VIOLET)
    supply_ammo(b, -233.0, 0.8, -75.6, "z+")
    # ---- the trucks, the claw, the stage with nobody watching
    _truck(b, -226.0, -64.0, 0.0, "z+", TURQ, "UNIDENTIFIED|FRYING OBJECTS", N_CYAN)
    _truck(b, -214.0, 44.0, y, "z-", ORANGE, "SAUCER|AND CHIPS", N_AMBER)
    x, z = -124.0, 40.0
    b.box([x, y + 1.5, z], [17.0, 3.0, 17.0], RED)
    for dx in (-8.0, 8.0):
        for dz in (-8.0, 8.0):
            b.box([x + dx, y + 11.0, z + dz], [1.0, 16.0, 1.0], LEMON)
    for (ddx, ddz, w, d) in ((0.0, 8.0, 15.0, 0.3), (0.0, -8.0, 15.0, 0.3), (8.0, 0.0, 0.3, 15.0),
                             (-8.0, 0.0, 0.3, 15.0)):
        b.box([x + ddx, y + 11.0, z + ddz], [w, 16.0, d], "#bff4ff", material="glass", alpha=0.16)
    b.box([x, y + 20.4, z], [18.0, 2.8, 18.0], RED)
    rng = random.Random(8)
    for k in range(26):                                    # the prizes: everybody you know, in plush
        px, pz = x + rng.uniform(-6.4, 6.4), z + rng.uniform(-6.4, 6.4)
        q = rng.uniform(1.8, 2.8)
        b.box([px, y + 3.0 + q * 0.42 + (k // 13) * 1.4, pz], [q, q, q],
              rng.choice([ALIEN, N_LIME, PINK, TURQ, LEMON, PURPLE]),
              r=[rng.uniform(-0.6, 0.6), rng.uniform(0.0, 3.0), rng.uniform(-0.6, 0.6)], decal="ufo_plush",
              collide=False)
    b.box([x, y + 4.2, z], [14.6, 2.4, 14.6], PINK, alpha=0.0)
    b.rig("ufo_claw", x, y + 19.0, z, 0.0, r=5.2, drop=11.0)
    _neon(b, x, y + 20.4, z - 9.0, 16.0, 2.8, "*THE BIG CLAW", "z-", N_LIME, N_LIME)
    _neon(b, x - 9.0, y + 20.4, z, 16.0, 2.8, "*NOBODY WINS", "x-", N_AMBER, N_LIME)
    slab(b, rect(-184.0, -150.0, 35.0, 49.0), y + 2.4, 2.4, VIOLET, studs=True)
    for k in range(2):
        slab(b, rect(-172.0, -162.0, 33.0 - k * 2.0, 35.0 - k * 2.0), y + 1.6 - 0.8 * k, 1.6 - 0.8 * k, PAVER)
    for a, c in ((-184.0, -172.0), (-162.0, -150.0)):
        slab(b, rect(a, c, 34.7, 35.0), y + 2.2, 0.5, N_AMBER, material="neon")
    b.box([-167.0, y + 10.4, 48.4], [34.0, 16.0, 1.2], INK)
    _poster(b, -167.0, y + 11.6, 47.8, 26.0, 11.0, "ufo_contest", "z-", lit=True)
    b.rig("ufo_theremin", -159.0, y + 2.4, 41.0, math.pi)
    b.rig("ufo_backing", -174.0, y + 2.4, 42.0, math.pi)
    supply_ammo(b, -180.0, y + 2.4, 45.6, "x+")
    # ---- small things: a striker that rings space, tickets, the T-shirt stall and who runs it
    b.box([-212.0, y + 0.6, -20.0], [6.0, 1.2, 6.0], RED)
    b.box([-212.0, y + 16.0, -17.4], [3.0, 30.0, 0.8], WHITE)
    b.rig("ufo_striker", -212.0, y + 1.6, -17.9, math.pi, h=28.0)
    _neon(b, -212.0, y + 33.0, -17.4, 8.0, 3.0, "*RING SPACE", "z-", N_AMBER, N_RED)
    slab(b, rect(-114.0, -104.0, -74.0, -66.0), 0.4, 0.4, "#7a6a9a", studs=True)
    for px in (-113.4, -104.6):
        for pz in (-73.4, -66.6):
            b.box([px, 5.4, pz], [0.6, 10.0, 0.6], WHITE)
    _awning(b, rect(-115.0, -103.0, -75.0, -64.0), 10.4, TURQ, WHITE, "x", 2.0, 0.6)
    b.box([-109.0, 2.0, -66.8], [8.4, 3.2, 1.6], WHITE)
    b.rig("ufo_vendor", -109.0, 0.4, -70.6, 0.0)
    _neon(b, -109.0, 12.6, -64.4, 11.0, 2.8, "T SHIRTS  ALL ARMS", "z+", N_GREEN, N_CYAN)
    # ---- the terrace between the rides: tables under umbrellas, boards to put your face
    # through, a kiosk, bins that thank you
    for px, pz, c in ((-162.0, -12.0, PINK), (-171.0, -4.0, TURQ), (-160.0, 2.0, LEMON), (-206.0, 6.0, CORAL),
                      (-214.0, 14.0, PURPLE)):
        b.cyl([px, y + 2.6, pz], [5.0, 0.4, 5.0], WHITE)
        b.cyl([px, y + 5.0, pz], [0.5, 10.0, 0.5], CHROME, material="metal")
        b.cone([px, y + 10.4, pz], [9.6, 2.4, 9.6], c, collide=False)
        b.cyl([px, y + 0.3, pz], [2.4, 0.6, 2.4], INK)
        for dx, dz in ((3.9, 0.0), (-3.9, 0.0), (0.0, 3.9), (0.0, -3.9)):
            b.box([px + dx, y + 0.85, pz + dz], [1.7, 1.7, 1.7], c)
    for px, pz, painter in ((-124.0, -13.0, "ufo_faces0"), (-150.0, -21.0, "ufo_faces1")):
        b.box([px, y + 4.6, pz], [9.0, 8.4, 0.6], WOOD_LIGHT)
        _poster(b, px, y + 4.6, pz - 0.3, 8.8, 8.2, painter, "z-", lit=True)
        for dx in (-3.6, 3.6):
            b.box([px + dx, y + 1.0, pz + 1.3], [0.6, 2.0, 2.2], WOOD)
    b.cyl([-172.0, y + 4.6, -19.0], [7.0, 9.2, 7.0], ALIEN)
    b.add("hemi", [-172.0, y + 11.4, -19.0], [9.4, 4.4, 9.4], CHROME, material="metal", collide=False)
    b.cyl([-172.0, y + 9.2, -19.0], [8.4, 0.5, 8.4], N_LIME, material="neon")
    _neon(b, -172.0, y + 6.4, -22.01, 6.6, 2.6, "TICKETS  3 A LEG", "z-", N_AMBER, N_LIME)
    for px, pz in ((-146.0, -8.0), (-200.0, -16.0), (-130.0, 26.0), (-198.0, 30.0)):
        b.cyl([px, y + 1.7, pz], [2.6, 3.4, 2.6], ALIEN_DARK)
        b.add("egg", [px, y + 4.6, pz], [3.0, 3.2, 2.8], ALIEN, r=[math.pi, 0.0, 0.0], collide=False)
    # ---- lamps and barrels
    for px, pz, yy, c in ((-118.0, -28.0, 0.8, N_CYAN), (-160.0, -36.4, 0.0, N_PINK), (-205.0, -36.4, 0.0, N_LIME),
                          (-258.0, -36.4, 0.0, N_AMBER),
                          (-158.0, 30.0, y, N_AMBER), (-208.0, 30.0, y, N_GREEN), (-122.0, 0.0, y, N_LIME)):
        _lamp(b, px, pz, yy, 10.0, "z-", c, 6.0 if pz == 0.0 else 12.0)
    barrel_spot(b, -158.0, 0.0, -88.0)
    barrel_spot(b, -200.0, y, -6.0)
    barrel_spot(b, -226.0, 0.0, -90.0)
    b.rig("ufo_strings", -180.0, 14.0, -47.0, 0.0, lines_path=[
        [-160.0, 13.4, -36.4], [-134.0, 17.0, -64.0], [-160.0, 13.4, -36.4], [-190.0, 13.6, -59.0],
                [-205.0, 13.4, -36.4], [-190.0, 13.6, -59.0],
        [-205.0, 13.4, -36.4], [-226.0, 13.8, -64.0], [-258.0, 13.4, -36.4], [-248.0, 18.6, -73.0],
                [-258.0, 13.4, -36.4], [-205.0, 13.4, -36.4]])


# =============================================================== the corn
def _corn(b: Area) -> None:
    """The crop glyph, from inside: corn twelve high in blocks five square,
    standing wherever nobody pressed it.  In the middle, up a stair, a lookout
    from which it makes sense."""
    t, c = b.land, 5.0
    rng = random.Random(0xC0)
    tints = ("#6cc04e", "#82d25c", "#5caa46")
    x = FIELD[0] + c / 2.0
    while x < FIELD[1]:
        z = FIELD[2] + c / 2.0
        while z < FIELD[3]:
            if not pressed(x, z):
                y = t.at(x, z)
                # (from the step above it is still too tall to jump on to)
                h = 11.6 + rng.uniform(0.0, 1.5)
                part = b.box([x, y + h / 2.0, z], [c, h, c], tints[rng.randrange(3)], decal="ufo_corn")
                part["dw"] = 1
                if rng.random() < 0.55:
                    b.box([x + rng.uniform(-0.6, 0.6), y + h + 0.4, z + rng.uniform(-0.6, 0.6)],
                          [rng.uniform(2.2, 3.4), 0.8, rng.uniform(2.2, 3.4)], "#e6d27e")
            z += c
        x += c
    gx, gz = GLYPH
    # the lie of the pressed corn, combed round, and what glows in it
    cells = [(cx, cz) for cx in [FIELD[0] + c * (i + 0.5) for i in range(int((FIELD[1] - FIELD[0]) / c))]
             for cz in [FIELD[2] + c * (k + 0.5) for k in range(int((FIELD[3] - FIELD[2]) / c))] if pressed(cx, cz)]
    edges = []
    for cx, cz in cells:
        y = t.at(cx, cz)
        for k, (dx, dz) in enumerate(((c, 0.0), (-c, 0.0), (0.0, c), (0.0, -c))):
            if FIELD[0] < cx + dx < FIELD[1] and FIELD[2] < cz + dz < FIELD[3] and not pressed(cx + dx, cz + dz):
                edges.append([round(cx - gx + dx * 0.46, 1), round(y, 1), round(cz - gz + dz * 0.46, 1), k // 2])
    b.rig("ufo_glyph", gx, 14.0, gz, edges=edges)
    y = t.at(gx, gz)
    # the lookout: a stair that turns once, a deck at eighteen, a roof like a saucer
    top = y + 18.0
    deck = rect(-216.0, -195.5, 168.0, 182.0)
    for px in (deck[0] + 0.8, deck[1] - 0.8):
        for pz in (deck[2] + 0.8, deck[3] - 0.8):
            foot = t.at(px, pz)
            b.box([px, (foot + top - 1.0) / 2.0, pz], [1.4, top - 1.0 - foot, 1.4], WOOD)
            b.box([px, top + 4.4, pz], [0.8, 8.8, 0.8], WOOD)
    slab(b, deck, top, 1.0, WOOD_LIGHT, studs=True)
    room_walls(b, deck, 0.6, top, top + 2.6, WOOD, doors={"z-": [(-216.0, -210.0, top + 2.6)]})
    mx, mz = (deck[0] + deck[1]) / 2.0, (deck[2] + deck[3]) / 2.0
    b.add("hemi", [mx, top + 10.5, mz], [30.0, 3.4, 22.0], CHROME, material="metal", collide=False)
    b.add("hemi", [mx, top + 8.3, mz], [30.0, 1.0, 22.0], CHROME_DARK, r=[math.pi, 0.0, 0.0], material="metal",
          collide=False)
    b.add("hemi", [mx, top + 13.0, mz], [9.0, 2.6, 7.0], N_GREEN, material="neon", collide=False)
    b.box([mx, top + 8.9, mz], [18.0, 0.4, 12.0], HULL)
    _halo(b, mx, top + 13.0, mz, 9.0, N_GREEN)
    for px in (mx - 6.0, mx + 6.0):
        b.box([px, top + 8.5, mz], [0.2, 0.5, 0.2], INK, collide=False)
        _bulb(b, px, top + 7.9, mz, N_AMBER, 1.1, 5.0)
    slab(b, rect(-198.0, -191.0, 156.0, 168.0), y + 9.0, 1.0, WOOD_LIGHT, studs=True)              # the turn
    for px, pz in ((-191.6, 156.6), (-191.6, 167.4), (-197.4, 156.6)):
        b.box([px, (t.at(px, pz) + y + 8.0) / 2.0, pz], [1.0, y + 8.0 - t.at(px, pz), 1.0], WOOD)
    wall(b, "z", -191.3, 0.6, 156.0, 168.0, y + 9.0, y + 11.6, WOOD)
    wall(b, "x", 156.3, 0.6, -198.0, -191.6, y + 9.0, y + 11.6, WOOD)
    _open_stair(b, "x", -212.0, -198.0, 156.0, 162.0, y, y + 9.0, WOOD_LIGHT, (WOOD,), WOOD_DARK, N_LIME)
    _open_stair(b, "x", -198.0, -210.0, 162.0, 168.0, y + 9.0, top, WOOD_LIGHT, (), WOOD_DARK, N_LIME)
    slab(b, rect(-216.0, -210.0, 162.0, 168.0), top, 1.0, WOOD_LIGHT, studs=True)
    wall(b, "z", -215.7, 0.6, 162.0, 168.0, top, top + 2.6, WOOD)
    wall(b, "x", 162.3, 0.6, -215.4, -210.0, top, top + 2.6, WOOD)
    for px, pz in ((-215.4, 162.6),):
        b.box([px, (t.at(px, pz) + top - 1.0) / 2.0, pz], [1.0, top - 1.0 - t.at(px, pz), 1.0], WOOD)
    supply_ammo(b, -200.0, top, 178.6, "z-")
    for px in (-206.0,):
        b.cyl([px, top + 1.7, 180.4], [0.8, 3.4, 0.8], INK, material="metal")
        b.box([px, top + 4.0, 180.4], [1.4, 1.4, 2.6], TURQ, material="metal")


# =============================================================== the farm
def _farm(b: Area, s: Surfaces) -> None:
    """Pruitt's: the barn with a hole in its roof the shape of a cow, the silo
    that is a silo, a tractor, and a yard of cows in tin-foil hats."""
    x0, x1, z0, z1 = -119.0, -85.0, 194.0, 240.0
    red, white = "#c8443c", "#f2ede2"
    h = 13.0
    s.reserve(rect(x0, x1, z0, z1))
    slab(b, rect(x0 + 1.4, x1 - 1.4, z0 + 1.4, z1 - 1.4), 0.4, 0.4, "#b08a5a", studs=True)
    _run(b, "x", z0, z0 + 1.4, x0, x1, 0.0, h, red, [(-108.0, -96.0, 11.0)])
    _run(b, "x", z1 - 1.4, z1, x0, x1, 0.0, h, red, [(-108.0, -96.0, 11.0)])
    _run(b, "z", x0, x0 + 1.4, z0 + 1.4, z1 - 1.4, 0.0, h, red, [], windows=[(202.0, 208.0, 4.0, 9.0),
            (226.0, 232.0, 4.0, 9.0)])
    _run(b, "z", x1 - 1.4, x1, z0 + 1.4, z1 - 1.4, 0.0, h, red, [(229.0, 237.0, 10.0)],
         windows=[(200.0, 206.0, 4.0, 8.4)])
    for a, c, r in ((-108.0, -96.0, z0), (-108.0, -96.0, z1 - 1.4)):
        slab(b, rect(a, c, r, r + 1.4), 0.4, 0.4, "#b08a5a")
    slab(b, rect(x1 - 1.4, x1, 229.0, 237.0), 0.4, 0.4, "#b08a5a")
    # white trim: corners, the doors' frames, the cross on the gable
    for x in (x0 - 0.12, x1 + 0.12):
        for z in (z0 + 0.7, z1 - 0.7):
            b.box([x, h / 2.0, z], [0.24, h, 1.6], white)
    for z in (z0 - 0.15, z1 + 0.15):
        for x in (-109.0, -95.0):
            b.box([x, 5.9, z], [2.0, 11.8, 0.3], white)
        b.box([-102.0, 11.9, z], [16.0, 1.4, 0.32], white)
    # the roof, a barn's: steep then shallow, in steps, and through the west
    # side of it, sky in the shape of a cow
    n = 9
    for k in range(n):
        inset = [0.0, 1.5, 3.0, 4.5, 6.0, 8.4, 10.8, 13.2, 15.6][k]
        nxt = [1.5, 3.0, 4.5, 6.0, 8.4, 10.8, 13.2, 15.6, 17.0][k]
        y0 = h + 1.6 * k if k < 5 else h + 8.0 + 0.9 * (k - 5)
        dy = 1.6 if k < 5 else 0.9
        col = ["#8a4a3e", "#9a5648"][k % 2]
        for side in (-1, 1):
            a, c = (x0 - 0.8 + inset, x0 - 0.8 + nxt + 0.4) if side < 0 else (x1 + 0.8 - nxt - 0.4, x1 + 0.8 - inset)
            if k == n - 1:
                if side > 0:
                    continue
                a, c = x0 - 0.8 + inset, x1 + 0.8 - inset
            zones = [rect(a, c, z0 - 1.0, z1 + 1.0)]
            if side < 0 and 1 <= k <= 3:                   # the cow: legs, body, body and head
                gap = {1: [(210.0, 212.4), (214.0, 216.4), (221.0, 223.4), (225.0, 227.4)], 2: [(209.6, 228.0)],
                       3: [(209.6, 228.0), (204.6, 209.6)]}[k]
                zones = carve(zones[0], [rect(a, c, g0, g1) for g0, g1 in gap])
            for r in zones:
                slab(b, r, y0 + dy, dy, col)
        # the gable ends behind the steps
        if k < n - 1:
            for z in (z0 + 0.3, z1 - 1.1):
                slab(b, rect(x0 - 0.8 + nxt + 0.4, x1 + 0.8 - nxt - 0.4, z, z + 0.8), y0 + dy, dy, red)
    _light(b, -108.6, 0.4, 217.0, 10.0, N_GREEN)
    b.cyl([-111.0, 8.0, 217.0], [9.0, 15.2, 9.0], N_GREEN, material="neon", alpha=0.07, collide=False)
    # inside: the loft along the east wall, its stair, hay, a stall with nobody in it
    slab(b, rect(-95.0, x1 - 1.4, z0 + 1.4, 212.0), 9.0 + 0.6, 0.8, WOOD_LIGHT, studs=True)
    for z in (197.0, 211.2):
        b.box([-94.4, 4.6, z], [1.0, 8.4, 1.0], WOOD_DARK)
    wall(b, "z", -94.7, 0.6, z0 + 1.4, 212.0, 9.6, 12.2, WOOD)
    flight(b, "z", 226.0, 212.0, -92.6, -86.4, 0.4, 9.6, WOOD, fill=0.4)
    for k, (x, z, y) in enumerate(((-114.6, 198.6, 0.4), (-114.6, 203.0, 0.4), (-114.6, 200.8, 3.8),
                                   (-114.6, 236.0, 0.4), (-91.4, 197.6, 9.6))):
        b.box([x, y + 1.7, z], [6.0, 3.4, 4.0], "#d8b85a", studs=True)
        b.box([x, y + 1.7, z], [6.1, 0.4, 4.1], "#b8923a")
    for z in (225.0, 231.0):
        b.box([-114.0, 2.2, z], [7.0, 3.6, 0.6], WOOD)
    _lamp(b, -82.0, 190.0, 0.0, 9.0, "z-", N_AMBER)
    for z in (z0 - 0.3, z1 + 0.3):
        b.box([-102.0, 14.6, z], [1.6, 1.2, 0.8], INK)
        _bulb(b, -102.0, 13.7, z + (-0.4 if z < 200 else 0.4), N_AMBER, 1.0, 6.0)
        _glow(b, rect(-110.0, -94.0, z - (14.0 if z < 200 else 0.0), z + (0.0 if z < 200 else 14.0)), 0.0, N_AMBER)
    _letters(b, -102.0, 20.6, z0 + 0.3, "PRUITT", 2.4, "z-", N_AMBER)
    # the silo (it is a silo)
    sx, sz = -105.0, 252.0
    b.cyl([sx, 13.0, sz], [15.0, 26.0, 15.0], white)
    for yy in (4.0, 11.0, 18.0, 25.0):
        b.cyl([sx, yy, sz], [15.5, 0.8, 15.5], red)
    b.add("hemi", [sx, 29.4, sz], [15.0, 6.8, 15.0], CHROME, material="metal", collide=False)
    b.cone([sx, 36.4, sz], [3.4, 8.0, 3.4], red, collide=False)
    for ax, az in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
        b.box([sx + ax * 8.4, 4.0, sz + az * 8.4], [5.0 if ax else 0.9, 8.0, 0.9 if ax else 5.0], red)
        b.box([sx + ax * 9.9, 9.4, sz + az * 9.9], [2.2 if ax else 0.9, 2.8, 0.9 if ax else 2.2], red)
    _placard(b, sx + 12.0, 0.0, sz - 8.0, "THIS IS A SILO", "x+")
    # the yard
    fence = [(-120.0, 141.0, -120.0, 189.0), (-84.0, 176.0, -84.0, 189.0), (-120.0, 141.0, -96.0, 141.0)]
    for ax, az, cx, cz in fence:
        along_x = az == cz
        n = max(1, int(round((abs(cx - ax) + abs(cz - az)) / 8.0)))
        for k in range(n + 1):
            f = k / float(n)
            b.box([ax + (cx - ax) * f, 1.8, az + (cz - az) * f], [0.9, 3.6, 0.9], white)
        for yy in (1.3, 2.9):
            w, d = (abs(cx - ax) - 0.4, 0.4) if along_x else (0.4, abs(cz - az) - 0.4)
            b.box([(ax + cx) / 2.0, yy, (az + cz) / 2.0], [w, 0.6, d], white)
    b.rig("ufo_cows", -102.0, 0.0, 166.0, 0.0, area=[-117.0, -90.0, 146.0, 186.0], n=5)
    # the tractor
    x, z = -78.0, 208.0
    b.box([x, 3.4, z], [3.4, 3.0, 8.0], ALIEN_DARK, material="metal")
    b.box([x, 5.6, z - 2.4], [3.2, 1.6, 3.0], INK)
    b.box([x, 8.2, z - 2.4], [4.4, 0.4, 4.4], ALIEN_DARK, material="metal")
    for dx in (-1.8, 1.8):
        b.box([x + dx, 7.0, z - 4.2], [0.3, 2.2, 0.3], INK)
        b.box([x + dx, 7.0, z - 0.6], [0.3, 2.2, 0.3], INK)
        b.cyl([x + dx * 1.35, 2.6, z - 2.6], [5.2, 1.4, 5.2], INK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([x + dx * 1.2, 1.5, z + 2.8], [3.0, 1.0, 3.0], INK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([x, 1.5, z], [5.0, 2.4, 7.6], INK, alpha=0.0)
    b.box([x, 3.8, z + 4.06], [2.4, 1.0, 0.12], N_AMBER, material="neon", collide=False)
    _halo(b, x, 3.8, z + 4.4, 4.0, N_AMBER)
    barrel_spot(b, -90.0, 0.0, 246.0)
    supply_med(b, -92.0, 0.4, 199.0, "x-")
    # past the fence, the pasture, and what goes on in it
    b.rig("ufo_lifts", -90.0, 10.0, 318.0, 0.0, spots=[[-70.0, 8.0, -10.0], [-6.0, 13.0, 14.0], [44.0, 8.0, -6.0],
                                                       [88.0, 13.0, 20.0]])


# ========================================================== the water tower
def _tower(b: Area, s: Surfaces) -> None:
    """The town's water, and the town's face: forty tons of it, green, on legs,
    with a walk round its neck at twenty-six and the best view short of the
    hill.  Its eyes are a rig, and they follow you about."""
    x, z, y = -88.0, 84.0, 26.0
    s.reserve(rect(x - 34.0, x + 18.0, z - 20.0, z + 20.0))
    _fill(b, [rect(x - 15.0, x + 15.0, z - 15.0, z + 15.0)], 0.0, 0.6, "#8f8ab0", studs=True)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([x + sx * 10.0, (y - 0.4) / 2.0, z + sz * 10.0], [2.0, y - 1.6, 2.0], WHITE)
            b.box([x + sx * 10.0, 1.2, z + sz * 10.0], [4.0, 1.2, 4.0], HULL)
    for yy in (9.4, 17.6):
        for sg in (-1.0, 1.0):
            b.box([x, yy, z + sg * 10.0], [18.0, 1.0, 1.0], CORAL)
            b.box([x + sg * 10.0, yy, z], [1.0, 1.0, 18.0], CORAL)
    b.cyl([x, 13.0, z], [3.0, 24.0, 3.0], TURQ, material="metal")                                     # the pipe
    # the walk round it, and the stair up its west side, turning once
    deck = rect(x - 18.0, x + 18.0, z - 18.0, z + 18.0)
    slab(b, deck, y, 1.0, "#aeb7d8", studs=True)
    room_walls(b, deck, 0.6, y, y + 2.6, WHITE, doors={"x-": [(z + 11.0, z + 18.0, y + 2.6)]})
    w = x - 18.0
    _open_stair(b, "z", z + 14.0, z - 10.0, w - 13.0, w - 6.6, 0.0, 13.0, PAVER, (WHITE, CORAL), HULL, N_CYAN,
                (0.5, 0.92))
    slab(b, rect(w - 13.0, w, z - 18.0, z - 10.0), 13.0, 1.0, PAVER, studs=True)
    for px, pz in ((w - 12.2, z - 17.2), (w - 0.8, z - 17.2), (w - 0.8, z - 10.8)):
        b.box([px, 6.0, pz], [1.2, 12.0, 1.2], HULL)
    wall(b, "x", z - 17.7, 0.6, w - 13.0, w, 13.0, 15.6, WHITE)
    wall(b, "z", w - 12.7, 0.6, z - 17.4, z - 10.0, 13.0, 15.6, WHITE)
    wall(b, "z", w - 0.3, 0.6, z - 17.4, z - 10.0, 13.0, 15.6, WHITE)
    _open_stair(b, "z", z - 10.0, z + 11.0, w - 6.4, w - 0.1, 13.0, y, PAVER, (WHITE, CORAL), HULL, N_CYAN, (0.55,))
    slab(b, rect(w - 6.4, w, z + 11.0, z + 18.0), y, 1.0, PAVER, studs=True)
    wall(b, "z", w - 6.1, 0.6, z + 11.0, z + 18.0, y, y + 2.6, WHITE)
    wall(b, "x", z + 17.7, 0.6, w - 5.8, w, y, y + 2.6, WHITE)
    b.box([w - 5.8, (y - 1.0) / 2.0, z + 17.2], [1.2, y - 1.0, 1.2], HULL)
    # the neck, the head
    b.cyl([x, y + 5.0, z], [16.0, 10.0, 16.0], ALIEN_DARK)
    b.cyl([x, y + 9.4, z], [19.0, 1.2, 19.0], CHROME, material="metal")
    b.add("egg", [x, y + 28.0, z], [36.0, 39.0, 32.0], "#8cf272", r=[math.pi, 0.0, 0.0], collide=False)
    head = Round(x, z, 4.0)
    for r, ya, yb in ((9.0, 10.0, 16.0), (13.0, 16.0, 24.0), (15.5, 24.0, 40.0), (10.0, 40.0, 46.4)):
        _fill(b, head.disc(r), y + ya, y + yb, ALIEN, alpha=0.0)
    b.rig("ufo_head", x, y + 28.0, z, 0.0, w=36.0, h=39.0, d=32.0)
    for ang in (0.8, 2.4, 3.9, 5.5):                       # floodlit from the walk
        lx, lz = x + math.sin(ang) * 15.6, z + math.cos(ang) * 15.6
        b.box([lx, y + 0.7, lz], [1.8, 1.4, 1.8], INK)
        b.box([lx, y + 1.46, lz], [1.4, 0.12, 1.4], N_LIME, material="neon", collide=False)
        _halo(b, lx, y + 1.8, lz, 5.0, N_LIME)
    _letters(b, x, y + 1.3, z - 18.0, "DRY HARROW", 2.2, "z-", N_LIME)
    _letters(b, x + 18.0, y + 1.3, z, "POP 1953", 2.2, "x+", N_LIME)
    _light(b, x, 0.6, z, 24.0, N_LIME)
    supply_ammo(b, x + 13.6, y, z - 13.0, "x-")
    barrel_spot(b, x + 6.0, 0.6, z - 12.4)


# ================================================================== the hill
def _stage(b: Area) -> None:
    """The Contact Stage, half way up the observatory's hill over the crater:
    the keyboard of lights, the wall of lights behind it, a saucer for a roof."""
    y = STAGE_Y
    deck = rect(-10.0, 50.0, 155.0, 175.0)
    slab(b, deck, y + 1.6, 1.6, VIOLET, studs=True)
    for (r, h) in ((rect(-10.6, 50.6, 154.4, 155.0), 1.2), (rect(-10.6, -10.0, 155.0, 175.0), 1.2),
                   (rect(50.0, 50.6, 155.0, 175.0), 1.2)):
        slab(b, r, y + h, 0.6, N_PINK, material="neon")
    d = y + 1.6
    # the wall of lights: a frame, twelve by five dark panes (the lights are a rig)
    b.box([20.0, d + 9.0, 177.4], [66.0, 18.0, 2.4], INK)
    for j in range(5):
        for i in range(12):
            b.box([20.0 + (i - 5.5) * 5.2, d + 1.9 + j * 3.4, 176.12], [4.6, 2.9, 0.16], "#262c4e", collide=False)
    for x in (-14.4, 54.4):
        b.box([x, d + 10.0, 177.4], [2.8, 20.0, 3.2], CHROME, material="metal")
        b.box([x, d + 10.0, 175.7], [0.8, 19.0, 0.2], N_GREEN, material="neon", collide=False)
    # over it a shell of arches, each wider than the one behind: lines of light
    # round the whole show, and from the observatory nothing you cannot see past
    for k, (half, high, z, ink) in enumerate(((36.0, 23.0, 175.0, N_GREEN), (38.6, 25.0, 169.5, N_CYAN),
                                              (41.2, 27.0, 164.0, N_VIOLET),
                                              (43.8, 29.0, 158.5, N_PINK))):
        n = 26
        for i in range(n):
            a0, a1 = math.pi * i / n, math.pi * (i + 1) / n
            x0, y0_, x1, y1_ = half * math.cos(a0), high * math.sin(a0), half * math.cos(a1), high * math.sin(a1)
            mx, my, length = (x0 + x1) / 2.0, (y0_ + y1_) / 2.0, math.hypot(x1 - x0, y1_ - y0_) + 0.3
            turn = math.atan2(y1_ - y0_, x1 - x0)
            b.box([20.0 + mx, y + my, z], [length, 1.3, 1.5], CHROME, material="metal", r=[0.0, 0.0, turn],
                  collide=False)
            b.box([20.0 + mx, y + my, z - 0.9], [length, 0.6, 0.3], ink, material="neon", r=[0.0, 0.0, turn],
                  collide=False)
        for sx in (-1.0, 1.0):                             # (its feet are what you walk into)
            b.box([20.0 + sx * half, y + 1.6, z], [2.2, 3.2, 2.2], HULL, material="metal")
            b.box([20.0 + sx * half, y + 3.3, z], [1.8, 0.3, 1.8], ink, material="neon")
    # the console and its keys (they light under your hands: a rig)
    b.box([20.0, d + 1.5, 158.2], [24.0, 3.0, 2.6], INK)
    b.box([20.0, d + 3.2, 158.6], [24.6, 0.4, 3.6], CHROME, material="metal")
    _letters(b, 20.0, d + 1.5, 156.9, "PLAY NICELY", 1.7, "z-", N_GREEN)
    b.set_lure(20.0, d, 162.4, "the contact signal", "Play the five notes", "ll_ufo_contact",
               (CRATER[0], CRATER_FLOOR, CRATER[1] - 23.0))
    # speaker stacks either side, taller than anybody needs
    for x in (-6.0, 46.0):
        for k in range(3):
            b.box([x, d + 2.0 + k * 4.0, 170.0], [6.0, 4.0, 5.0], INK)
            b.cyl([x, d + 2.0 + k * 4.0, 167.42], [3.2, 0.16, 3.2], "#3a4468", r=[math.pi / 2.0, 0.0, 0.0],
                  collide=False)
            b.cyl([x, d + 2.0 + k * 4.0, 167.3], [1.4, 0.16, 1.4], N_VIOLET, r=[math.pi / 2.0, 0.0, 0.0],
                  collide=False, material="neon")
    supply_ammo(b, 38.0, d, 164.0, "z-")
    # the aisle up from the rim, roped; the lamps on the terrace
    for x in (3.4, 36.6):
        for (z, y0) in ((133.0, RIM_Y), (140.0, RIM_Y), (147.5, 10.5)):
            b.cyl([x + (1.8 if x < 20.0 else -1.8), y0 + 1.6, z], [0.6, 3.2, 0.6], "#d8b24a", material="metal")
    for x in (-34.0, 74.0):
        _lamp(b, x, 156.0, y, 10.0, "z-", N_GREEN)
    # the stair at the terrace's west end, down to the farm lane; the two at
    # its east, down the hill's foot
    flight(b, "x", -72.0, -50.0, 156.0, 168.0, 0.0, y, PAVER, fill=0.0)
    flight(b, "x", 92.0, 80.0, 157.0, 168.0, 6.0, y, PAVER, fill=6.0)
    flight(b, "x", 117.0, 105.0, 157.0, 168.0, 0.0, 6.0, PAVER, fill=0.0)
    # the service stair up beside the wall to the ledge under the balcony
    flight(b, "z", 163.0, 185.0, 64.0, 74.0, y, 24.0, PAVER, fill=y)


def _observatory(b: Area) -> None:
    """The observatory on top: a round white house under a dome that turns, a
    balcony out over the cliff with the whole town below it."""
    cx, cz = HILL
    y = OBS_Y
    course = Round(cx, cz, 4.0)
    doors = [rect(cx - 5.0, cx + 5.0, cz - 26.0, cz - 14.0), rect(cx + 14.0, cx + 26.0, cz - 4.0, cz + 4.0),
             rect(cx - 26.0, cx - 14.0, cz - 4.0, cz + 4.0)]
    shell = course.ring(23.0, 20.6)
    _fill(b, shell, y, y + 9.0, WHITE, holes=doors)
    _fill(b, shell, y + 9.0, y + 13.0, "#cfd6ea")
    _fan(b, cx, cz, 23.8, y + 9.1, 32, (4.8, 0.5, 0.5), (N_CYAN,), material="neon")
    for x0, x1, z0, z1 in course.inside(23.0, 20.6):
        slab(b, rect(x0, x1, z0, z1), y + FLOOR, FLOOR, "#3a4478", studs=True)
    b.add("hemi", [cx, y + 13.0 + 11.0, cz], [48.0, 22.0, 48.0], "#e6ebf8", collide=False)
    _fan(b, cx, cz, 23.6, y + 13.4, 32, (4.9, 1.6, 1.4), (CHROME,), material="metal")
    # the pier the telescope turns on; desks and the star chart round the wall
    b.cyl([cx, y + FLOOR + 1.0, cz], [9.0, 2.0, 9.0], CHROME_DARK, material="metal")
    b.cyl([cx, y + FLOOR + 4.5, cz], [4.6, 5.0, 4.6], CHROME, material="metal")
    for (x, z, w, d) in ((cx - 12.0, cz + 11.0, 8.0, 3.0), (cx + 12.0, cz + 11.0, 8.0, 3.0),
                         (cx + 12.0, cz - 12.0, 8.0, 3.0)):
        b.box([x, y + FLOOR + 1.4, z], [w, 2.8, d], "#4a5488")
        b.box([x, y + FLOOR + 3.6, z + 0.5], [w - 1.0, 1.6, 1.2], INK)
        b.box([x, y + FLOOR + 3.6, z - 0.14], [w - 1.6, 1.2, 0.08], N_GREEN, material="neon", collide=False)
    supply_med(b, cx - 12.0, y + FLOOR, cz - 14.0, "z+")
    supply_ammo(b, cx, y + FLOOR, cz + 16.0, "z-")
    # the balcony over the cliff, on posts from the terrace below, railed
    bal = rect(cx - 20.0, cx + 20.0, 186.0, 200.0)
    slab(b, bal, y, 1.0, WOOD_LIGHT, studs=True)
    wall(b, "x", bal[2] + 0.4, 0.8, bal[0], bal[1], y, y + 2.6, WHITE)
    for x in (bal[0] + 0.4, bal[1] - 0.4):
        wall(b, "z", x, 0.8, bal[2] + 0.8, bal[3], y, y + 2.6, WHITE)
    for x in (bal[0] + 1.0, cx, bal[1] - 1.0):
        b.box([x, (18.0 + y - 1.0) / 2.0, bal[2] + 1.0], [1.4, y - 1.0 - 18.0, 1.4], WOOD_DARK)
    for x in (cx - 12.0, cx + 12.0):
        b.cyl([x, y + 1.8, bal[2] + 3.0], [0.8, 3.6, 0.8], INK, material="metal")
        b.box([x, y + 4.2, bal[2] + 3.0], [1.4, 1.4, 3.0], CORAL, material="metal")
    # up from the twenty-four: a stair at either end of the top
    flight(b, "x", -29.0, -5.0, cz - 5.0, cz + 5.0, 24.0, y, PAVER, fill=24.0, lights=N_CYAN)
    flight(b, "x", 109.0, 85.0, cz - 5.0, cz + 5.0, 24.0, y, PAVER, fill=24.0, lights=N_CYAN)
    for (x, z) in ((cx - 32.0, cz - 14.0), (cx + 32.0, cz - 14.0), (cx - 32.0, cz + 15.0), (cx + 32.0, cz + 15.0)):
        _lamp(b, x, z, y, 9.0, "z-", N_CYAN)
    b.box([cx, y + 11.0, cz - 23.0], [22.0, 2.8, 2.4], INK)
    _letters(b, cx, y + 11.0, cz - 24.2, "OBSERVATORY", 2.0, "z-", N_CYAN)
    barrel_spot(b, cx - 28.0, y, cz + 8.0)


# ============================================================ the south side
def _car(b: Area, x: float, z: float, along: str, colour: str, y: float = 0.0, front: float = 1.0,
         top: str = WHITE) -> None:
    """A car of the year it happened: long, low, chrome at both ends, fins."""
    def box(u: float, yy: float, v: float, lu: float, ly: float, lv: float, c: str, **kw) -> None:
        b.box([x + u * front, y + yy, z + v] if along == "x" else [x + v, y + yy, z + u * front],
              [lu, ly, lv] if along == "x" else [lv, ly, lu], c, **kw)
    box(0.0, 1.9, 0.0, 16.0, 1.9, 6.0, colour, material="metal")
    box(0.0, 2.3, 0.0, 16.2, 0.3, 6.2, CHROME, material="metal")
    box(-0.8, 3.7, 0.0, 6.6, 1.7, 5.4, "#24323c")
    box(-0.8, 4.7, 0.0, 6.0, 0.4, 5.2, top)
    for v in (-2.7, 2.7):                                  # the fins, and a light in the end of each
        box(-6.0, 3.4, v, 4.4, 1.2, 0.4, colour, material="metal")
        box(-8.06, 3.0, v, 0.12, 0.9, 0.7, N_RED, material="neon", collide=False)
        box(8.06, 2.0, v * 0.8, 0.12, 0.8, 1.0, "#fff3c4", material="neon", collide=False)
    for u in (-5.0, 5.2):
        for v in (-2.9, 2.9):
            b.cyl([x + u * front, y + 1.1, z + v] if along == "x" else [x + v, y + 1.1, z + u * front], [2.2, 0.8, 2.2],
                  INK,
                  r=[math.pi / 2.0, 0.0, 0.0] if along == "x" else [0.0, 0.0, math.pi / 2.0], collide=False)


def _gas(b: Area, s: Surfaces) -> None:
    """LAST GAS: a saucer on one leg over four pumps, a shop that sells air,
    a bay with a car up on the lift."""
    s.lay(rect(-122.0, -52.0, -250.0, -206.0), 0.3, "#8a88a4", studs=True)
    s.reserve(rect(-122.0, -52.0, -250.0, -206.0))
    y, cx, cz = 0.3, -96.0, -218.0
    b.cyl([cx, y + 7.0, cz], [5.0, 14.0, 5.0], WHITE)
    b.cyl([cx, y + 0.5, cz], [9.0, 1.0, 9.0], RED)
    course = Round(cx, cz, 4.0)
    _fill(b, course.disc(17.0), 14.3, 15.5, CHROME, material="metal", studs=True)
    b.add("hemi", [cx, 17.0, cz], [31.0, 3.0, 31.0], CHROME, material="metal", collide=False)
    b.add("hemi", [cx, 19.6, cz], [11.0, 4.6, 11.0], N_RED, material="neon", alpha=0.8, collide=False)
    _fan(b, cx, cz, 17.2, 14.9, 28, (4.0, 1.4, 0.6), (RED, WHITE))
    _fan(b, cx, cz, 14.0, 14.1, 20, (3.4, 0.4, 0.8), (N_WHITE,), material="neon")
    _halo(b, cx, 19.6, cz, 14.0, N_RED)
    _light(b, cx, y, cz, 21.0, N_WHITE)
    for dx in (-9.0, 9.0):
        slab(b, rect(cx + dx - 1.6, cx + dx + 1.6, cz - 6.6, cz + 6.6), y + 0.5, 0.5, PAVER)
        for dz in (-3.8, 3.8):
            b.box([cx + dx, y + 3.3, cz + dz], [2.2, 5.6, 3.0], [RED, TURQ][dz > 0])
            b.box([cx + dx, y + 6.7, cz + dz], [1.6, 1.2, 2.2], N_WHITE, material="neon")
            for sx in (-1.0, 1.0):
                b.box([cx + dx + sx * 1.14, y + 4.4, cz + dz], [0.08, 1.8, 2.2], INK, r=[0.0, sx * math.pi / 2.0, 0.0],
                      collide=False)
    # the shop
    a = rect(-80.0, -54.0, -248.0, -224.0)
    slab(b, a, 0.7, 0.4, HULL)
    building(b, a, 0.7, 11.6, "#f2c46a", t=1.4, roof_colour="#c8b0a0", roof_t=1.0, floor_colour="#d8dcea", glass=True,
             lights="",
             doors={"x-": [(-241.0, -233.0, 9.6)], "z+": [(-68.0, -60.0, 9.6)]},
             windows={"z+": [(-78.0, -70.0, 4.0, 9.6)]}, parapet=2.0)
    threshold(b, a, "x-", (-241.0, -233.0), t=1.4, y0=0.7)
    threshold(b, a, "z+", (-68.0, -60.0), t=1.4, y0=0.7)
    _band(b, a, 0.7, 3.0, RED, 0.25, (("x-", -241.0, -233.0), ("z+", -68.0, -60.0)))
    _band(b, a, 13.6, 14.1, N_RED, 0.3, material="neon")
    yy = 1.1
    _print(b, rect(-78.6, -55.4, -246.6, -225.4), yy, "ufo_tiles", "#d8dcea")
    _ceiling(b, rect(-78.0, -56.0, -246.0, -226.0), 12.3, N_WHITE, 11.0)
    for z in (-242.4, -236.4):
        b.box([-66.0, yy + 2.4, z], [10.0, 4.8, 2.4], WHITE)
        for k in range(6):
            b.box([-70.0 + k * 1.6, yy + 5.4, z], [1.1, 1.2, 1.4], [RED, LEMON, TURQ, PINK, ALIEN, ORANGE][k])
    b.box([-57.4, yy + 4.0, -238.0], [3.2, 8.0, 10.0], "#24323c")
    for k in range(3):
        b.box([-59.06, yy + 4.0, -241.2 + k * 3.2], [0.12, 6.8, 2.8], N_CYAN, material="neon", collide=False)
    b.box([-74.6, yy + 1.8, -229.6], [2.6, 3.6, 6.0], TEAL)
    b.box([-74.6, yy + 3.8, -229.6], [3.2, 0.4, 6.6], WHITE)
    _poster(b, -66.0, yy + 8.2, -246.6, 12.0, 4.4, "ufo_ad_air", "z+", lit=True)
    supply_ammo(b, -60.6, yy, -228.4, "z-")
    # the bay, the lift, the car on it (and another under it once)
    r = rect(-121.0, -99.0, -248.0, -230.0)
    slab(b, r, 0.7, 0.4, "#7a7a94")
    _run(b, "x", r[2], r[2] + 1.2, r[0], r[1], 0.7, 15.0, "#f2c46a")
    for x in (r[0], r[1] - 1.2):
        _run(b, "z", x, x + 1.2, r[2] + 1.2, r[3], 0.7, 15.0, "#f2c46a")
    slab(b, rect(r[0] - 0.6, r[1] + 0.6, r[2] - 0.6, r[3] + 1.0), 16.0, 1.0, "#c8b0a0", studs=True)
    _band(b, rect(r[0], r[1], r[2], r[3] + 0.4), 15.1, 15.6, N_RED, 0.5, sides=("z+",), material="neon", collide=False)
    b.cyl([-110.0, 5.0, -239.4], [2.0, 8.6, 2.0], CHROME, material="metal")
    b.box([-110.0, 9.1, -239.4], [10.0, 0.6, 3.0], ORANGE, material="metal")
    _car(b, -110.0, -239.4, "x", "#34c8c0", 9.4)
    b.box([-103.0, 3.2, -246.0], [5.0, 5.0, 1.6], RED, material="metal")
    _ceiling(b, rect(-119.0, -101.0, -246.0, -231.0), 15.0, N_AMBER, 14.0)
    barrel_spot(b, -116.4, 0.7, -244.0)
    barrel_spot(b, -84.0, 0.3, -210.0)
    # the sign, tall enough to be seen from orbit, which is the idea
    b.box([-58.0, 13.0, -211.0], [1.6, 26.0, 1.6], CHROME_DARK, material="metal")
    b.box([-50.8, 13.0, -211.0], [1.6, 26.0, 1.6], CHROME_DARK, material="metal")
    b.box([-54.4, 28.4, -211.0], [22.0, 9.0, 1.2], INK)
    for face, dz in (("z+", 0.6), ("z-", -0.6)):
        _letters(b, -54.4, 30.4, -211.0 + dz, "LAST GAS", 3.4, face, N_AMBER)
        _letters(b, -54.4, 26.4, -211.0 + dz, "TILL VENUS", 2.2, face, N_AMBER)
    _spill(b, -54.4, 28.4, -211.0, 46.0, 28.0, "z+", N_RED)
    b.rig("ufo_spinner", -54.4, 35.6, -211.0, 0.0)


def _henge(b: Area, s: Surfaces) -> None:
    """Fridgehenge.  Nobody remembers putting it up.  On the longest night the
    light in the one at the end comes on by itself.  Round it, the star party:
    telescopes, flasks, and somebody very tall who has got the wrong weekend."""
    cx, cz = HENGE
    s.reserve(rect(cx - 34.0, cx + 34.0, cz - 34.0, cz + 34.0))
    y = 2.4
    tints = ["#a6f2cc", "#ffb0d0", "#fff4d4", "#8af0ea", "#ffe98a", "#d0b8ff"]

    def fridge(x: float, z: float, face: str, k: int, ajar: bool = False) -> None:
        dx, dz, turn = FACING[face]
        c = tints[k % len(tints)]
        w, d = (4.6, 4.0) if dz else (4.0, 4.6)
        b.box([x, y + 4.8, z], [w, 9.6, d], c)
        # its back: the coils, and where it plugged in
        _poster(b, x - dx * 2.0, y + 4.8, z - dz * 2.0, 4.0, 8.6, "ufo_coils",
                {"z+": "z-", "z-": "z+", "x+": "x-", "x-": "x+"}[face])
        b.box([x + dx * 2.06, y + 7.8, z + dz * 2.06], [4.2 if dz else 0.12, 2.9, 0.12 if dz else 4.2], WHITE,
              collide=False)
        for q in range(3):                                 # magnets
            off = -1.3 + 0.7 * q
            b.box([x + dx * 2.14 + (off if dz else 0.0), y + 7.0 + (q * 5 % 3) * 0.6,
                   z + dz * 2.14 + (0.0 if dz else off)], [0.5, 0.5, 0.06] if dz else [0.06, 0.5, 0.5],
                  [RED, ALIEN, "#3a6ad8"][(q + k) % 3], collide=False)
        b.box([x + dx * 2.06, y + 3.2, z + dz * 2.06], [4.2 if dz else 0.12, 5.6, 0.12 if dz else 4.2], WHITE,
              collide=False,
              **({"material": "neon"} if ajar else {}))
        for yy in (7.4, 4.6):
            off = 1.6
            b.box([x + dx * 2.2 + (off if dz else 0.0), y + yy, z + dz * 2.2 + (0.0 if dz else off)], [0.4, 1.4, 0.4],
                  CHROME, material="metal")
        if ajar:
            _halo(b, x + dx * 2.4, y + 3.4, z + dz * 2.4, 6.0, N_AMBER)
            _light(b, x + dx * 6.0, y, z + dz * 6.0, 7.0, N_AMBER)
    k = 0
    for dx, dz, face in ((-5.4, 17.0, "z+"), (5.4, 17.0, "z+"), (-5.4, -17.0, "z-"), (5.4, -17.0, "z-"),
                         (17.0, -5.4, "x+"), (17.0, 5.4, "x+"),
                         (-17.0, -5.4, "x-"), (-17.0, 5.4, "x-"), (12.6, 12.6, "z-"), (-12.6, 12.6, "z-"),
                         (12.6, -12.6, "z+"), (-12.6, -12.6, "z+")):
        fridge(cx + dx, cz + dz, face, k, k == 2)
        k += 1
    for dx, dz, along in ((0.0, 17.0, "x"), (0.0, -17.0, "x"), (17.0, 0.0, "z"), (-17.0, 0.0, "z")):
        w, d = (15.6, 4.4) if along == "x" else (4.4, 15.6)
        b.box([cx + dx, y + 11.4, cz + dz], [w, 3.6, d], tints[k % 6])
        b.box([cx + dx, y + 13.3, cz + dz], [w + 0.3, 0.4, d + 0.3], WHITE)
        k += 1
    b.box([cx, y + 0.9, cz], [6.0, 1.8, 4.0], "#8a86a0")
    b.box([cx, y + 3.0, cz], [4.0, 2.4, 2.8], WHITE)
    b.box([cx - 0.5, y + 3.0, cz - 1.46], [2.5, 1.7, 0.12], N_AMBER, material="neon", collide=False)
    _light(b, cx, y, cz, 16.0, N_AMBER)
    _halo(b, cx, y + 3.0, cz - 1.8, 5.0, N_AMBER)
    b.rig("ufo_microwave", cx, y + 3.0, cz, 0.0)
    # the star party
    for x, z, a in ((-122.0, -146.0, 0.6), (-66.0, -190.0, 2.4), (-118.0, -190.0, -0.7), (-63.0, -143.0, 3.0)):
        yy = b.land.at(x, z)
        b.box([x, yy + 1.6, z], [1.0, 3.2, 1.0], INK)
        for t_ in range(3):
            q = a + t_ * math.tau / 3.0
            b.box([x + math.sin(q) * 1.1, yy + 1.4, z + math.cos(q) * 1.1], [0.3, 3.2, 0.3], WOOD_LIGHT,
                  r=[-math.cos(q) * 0.5, 0.0, math.sin(q) * 0.5], collide=False)
        b.cyl([x + math.sin(a) * 0.9, yy + 4.4, z + math.cos(a) * 0.9], [1.5, 6.0, 1.5], WHITE, r=[0.75, a, 0.0],
              collide=False)
        _light(b, x, yy, z, 6.0, N_RED)
        _chair(b, x + 3.4, yy, z + 2.0, "x-", [CORAL, TURQ][int(abs(x)) % 2])
    b.rig("ufo_bigfoot", -61.0, b.land.at(-61.0, -152.0), -152.0, -0.9)
    _placard(b, -57.0, b.land.at(-57.0, -154.0), -154.0, "BIGFOOT DAYS  NEXT WEEKEND", "x-")
    barrel_spot(b, cx + 9.0, y, cz + 9.0)
    supply_med(b, cx - 8.0, y, cz - 9.0, "z+")


def _carpark(b: Area, s: Surfaces) -> None:
    """The diner's car park: tailfins, trays, and a space for visitors."""
    s.lay(rect(92.0, 148.0, -250.0, -144.0), 0.3, "#5a5a78", studs=False)
    y = 0.3
    for k in range(7):
        z = -240.0 + k * 9.0
        for a, c in ((94.0, 112.0), (128.0, 146.0)):
            slab(b, rect(a, c, z - 0.25, z + 0.25), y + 0.05, 0.05, WHITE, collide=False)
    for x, z, along, c, f in ((103.0, -235.5, "x", PINK, 1.0), (103.0, -217.5, "x", TURQ, 1.0),
                              (137.0, -235.5, "x", RED, -1.0), (137.0, -226.5, "x", LEMON, -1.0),
                              (103.0, -199.5, "x", "#7a48c8", 1.0)):
        _car(b, x, z, along, c, y, f)
    # the visitors' space: somebody took them at their word, and somebody else gave them a ticket
    b.rig("ufo_parked", 137.0, y, -208.5, 0.0)
    b.box([137.0, y + 1.3, -208.5], [6.4, 2.6, 6.4], CHROME, alpha=0.0)
    _print(b, rect(130.0, 144.0, -212.4, -204.6), y, "ufo_visitor", "#5a5a78")
    b.box([147.2, y + 3.0, -208.5], [0.4, 6.0, 0.4], INK)
    _neon(b, 147.0, y + 7.0, -208.5, 9.0, 3.0, "VISITORS ONLY", "x-", N_GREEN, N_GREEN)
    # the carhop's canopy down the middle: bays, menus, trays
    slab(b, rect(116.0, 124.0, -240.0, -190.0), y + 0.6, 0.6, "#f0b8d0", studs=True)
    for z in (-236.0, -215.0, -194.0):
        b.box([120.0, y + 6.4, z], [1.2, 11.6, 1.2], CHROME, material="metal")
        for sx in (-1.0, 1.0):
            _neon(b, 120.0 + sx * 0.6, y + 6.0, z, 5.0, 3.6, "PIE 9  SHAKE 6  LIFT 90", "x+" if sx > 0 else "x-",
                  N_LIME, N_PINK)
    _awning(b, rect(112.0, 128.0, -242.0, -188.0), y + 12.2, PINK, WHITE, "z", 4.5, 0.8)
    for sx in (112.0, 128.0):
        b.box([sx, y + 12.6, -215.0], [0.4, 0.5, 54.2], N_PINK, material="neon", collide=False)
    _light(b, 120.0, y, -226.0, 17.0, N_PINK)
    _light(b, 120.0, y, -202.0, 17.0, N_PINK)
    b.rig("ufo_carhop", 120.0, y, -215.0, 0.0, rx=9.0, rz=29.0)
    barrel_spot(b, 142.0, y, -178.0)
    supply_ammo(b, 120.0, y + 0.6, -205.0, "z+")
    for x, z in ((99.0, -170.0), (141.0, -160.0)):
        _lamp(b, x, z, y, 11.0, "z-", N_PINK, 6.4)
    # the north half: hopscotch by numbers nobody has, a meter for cosmic parking
    _print(b, rect(104.0, 136.0, -184.0, -152.0), y, "ufo_rink", "#5a5a78")


def _rocket(b: Area, x: float, z: float, colour: str, doors: Sequence[str], upper: Sequence[str], y0: float = 0.0,
            k: int = 0) -> None:
    """A room in a rocket: one on the pad, one a flight up, a nose on top."""
    course = Round(x, z, 4.0)
    shell = course.ring(13.0, 11.0)
    side = {"x-": rect(x - 16.0, x - 7.0, z - 4.0, z + 4.0), "x+": rect(x + 7.0, x + 16.0, z - 4.0, z + 4.0),
            "z-": rect(x - 4.0, x + 4.0, z - 16.0, z - 7.0), "z+": rect(x - 4.0, x + 4.0, z + 7.0, z + 16.0)}
    up = y0 + 13.0
    _fill(b, shell, y0, y0 + 9.4, colour, holes=[side[d] for d in doors])
    _fill(b, shell, y0 + 9.4, up, WHITE)
    _fill(b, shell, up, up + 9.4, colour, holes=[side[d] for d in upper])
    _fill(b, shell, up + 9.4, up + 13.0, WHITE)
    inner = course.inside(13.0, 11.0)
    for r in inner:
        slab(b, r, y0 + 0.4, 0.4, "#c8a0b8")
    _fill(b, inner, up - 0.6, up, "#d0b4c4", studs=True)
    _fill(b, course.disc(13.0), up + 13.0, up + 14.2, colour, studs=True)
    b.cone([x, up + 14.2 + 9.0, z], [25.0, 18.0, 25.0], RED)
    b.cyl([x, up + 33.6, z], [0.8, 5.0, 0.8], CHROME, material="metal")
    _bulb(b, x, up + 36.4, z, N_RED, 1.4, 6.0)
    for a in range(4):                                     # fins between the doors, portholes lit
        q = a * math.pi / 2.0 + math.pi / 4.0
        fx, fz = x + math.sin(q) * 13.6, z + math.cos(q) * 13.6
        b.box([fx, y0 + 6.0, fz], [2.4, 12.0, 2.4], RED)
        b.box([x + math.sin(q) * 15.6, y0 + 3.0, z + math.cos(q) * 15.6], [2.4, 6.0, 2.4], RED)
        b.cyl([x + math.sin(q) * 12.2, up + 6.0, z + math.cos(q) * 12.2], [4.2, 2.2, 4.2], N_AMBER,
              r=[math.pi / 2.0, q, 0.0], material="neon", collide=False)
    _fan(b, x, z, 13.2, up - 0.2, 20, (4.2, 0.6, 0.6), ((N_CYAN, N_PINK, N_LIME, N_AMBER)[k % 4],), material="neon")
    for d in upper:                                        # the floor upstairs runs out through its doors
        r = {"x-": rect(x - 12.5, x - 10.5, z - 4.0, z + 4.0), "x+": rect(x + 10.5, x + 12.5, z - 4.0, z + 4.0),
             "z-": rect(x - 4.0, x + 4.0, z - 12.0, z - 8.0), "z+": rect(x - 4.0, x + 4.0, z + 8.0, z + 12.0)}[d]
        slab(b, r, up, 0.6, "#d0b4c4", studs=True)
    # inside: a bed for one, a set that only gets one channel, and upstairs the same again
    ix, iz = (-1.0 if "x+" in doors else 1.0), (1.0 if "z-" in doors else -1.0)
    for yy in (y0 + 0.4, up):
        _ceiling(b, rect(x - 5.0, x + 5.0, z - 5.0, z + 5.0), up - 0.6 if yy < up else up + 13.0, N_AMBER, 12.0)
        _print(b, rect(x - 3.6, x + 3.6, z - 3.6, z + 3.6), yy, "ufo_rug", "#c8a0b8")
        b.box([x + ix * 3.6, yy + 1.0, z + iz * 5.8], [5.6, 2.0, 3.8], [TURQ, PINK, LEMON, PURPLE][k % 4])
        _frame(b, x - ix * 2.0, yy + 6.2, z + iz * 8.0, 4.4, 3.2,
               "ufo_photo%d" % ((k + (2 if yy > up - 1.0 else 0)) % 4), "z-" if iz > 0 else "z+")
        b.box([x + ix * 5.6, yy + 2.2, z + iz * 5.8], [1.2, 0.5, 2.8], WHITE)
        b.box([x + ix * 8.6, yy + 1.5, z - iz * 1.6], [2.8, 3.0, 3.4], WOOD)
        b.box([x + ix * 8.8, yy + 3.9, z - iz * 1.6], [1.8, 1.8, 2.4], INK)
        _poster(b, x + ix * 7.9, yy + 3.9, z - iz * 1.6, 1.9, 1.3, "ufo_tv", "x+" if ix < 0 else "x-", lit=True)


def _motel(b: Area, s: Surfaces) -> None:
    """The Blast-Off Motor Court: four rockets on their pads round a pool the
    shape of a planet with a ring, a walk between them a flight up."""
    s.reserve(rect(150.0, 268.0, -250.0, -138.0))
    px, pz = POOL
    pads = ((171.0, -161.0, TURQ, ("z-", "x+"), ("x+", "z-")), (245.0, -161.0, PINK, ("z-", "x-"), ("x-", "z-")),
            (171.0, -225.0, LEMON, ("z+", "x+"), ("x+", "z+")), (245.0, -225.0, "#9a7ae0", ("z+", "x-"), ("x-", "z+")))
    for k, (x, z, c, d, u) in enumerate(pads):
        _rocket(b, x, z, c, d, u, 0.0, k)
        _light(b, x + (15.0 if x < px else -15.0), 0.0, z, 9.0, N_AMBER)
    # the walk upstairs: rocket to rocket to rocket to rocket, with rails
    up, w = 13.0, 3.6
    rail, deck = WHITE, "#e8b8c8"
    for z, sg in ((-161.0, -1.0), (-225.0, 1.0)):
        slab(b, rect(183.5, 232.5, z - w, z + w), up, 1.0, deck, studs=True)
        for v in (-1.0, 1.0):
            gap = (206.0, 212.4) if sg < 0 else (202.6, 209.0)
            for a, c in (((183.5, gap[0]), (gap[1], 232.5)) if v == sg else ((183.5, 232.5),)):
                slab(b, rect(a, c, z + v * (w - 0.3) - 0.3, z + v * (w - 0.3) + 0.3), up + 2.6, 2.6, rail)
        slab(b, rect(183.0, 233.0, z - w - 0.2, z - w), up - 0.2, 0.6, N_PINK, material="neon", collide=False)
        slab(b, rect(183.0, 233.0, z + w, z + w + 0.2), up - 0.2, 0.6, N_PINK, material="neon", collide=False)
        for x in (190.0, 226.0):
            b.box([x, 6.0, z], [1.4, 12.0, 1.4], WHITE)
    for x in (171.0, 245.0):
        slab(b, rect(x - w, x + w, -213.0, -173.0), up, 1.0, deck, studs=True)
        for v in (-1.0, 1.0):
            slab(b, rect(x + v * (w - 0.3) - 0.3, x + v * (w - 0.3) + 0.3, -213.0, -173.0), up + 2.6, 2.6, rail)
        for z in (-205.0, -181.0):
            b.box([x, 6.0, z], [1.4, 12.0, 1.4], WHITE)
        for v in (-1.0, 1.0):
            slab(b, rect(min(x + v * w, x + v * (w + 0.2)), max(x + v * w, x + v * (w + 0.2)), -213.0, -173.0),
                 up - 0.2, 0.6, N_CYAN, material="neon", collide=False)
    # down to the court along the inside of each long side
    for near, far, a, c, z0, z1, col in ((188.0, 206.0, 206.0, 212.4, -171.2, -164.6, TURQ),
                                         (227.0, 209.0, 202.6, 209.0, -221.4, -214.8, PINK)):
        _open_stair(b, "x", near, far, z0, z1, 0.0, up, PAVER, (WHITE, col), HULL, N_PINK, (0.5, 0.95))
        slab(b, rect(a, c, z0, z1), up, 1.0, PAVER, studs=True)
        out = z0 + 0.3 if z0 > -200.0 else z1 - 0.3
        wall(b, "x", out, 0.6, a, c, up, up + 2.6, WHITE)
        end = c - 0.3 if far < 207.0 else a + 0.3
        wall(b, "z", end, 0.6, min(z0, z1) + 0.6, max(z0, z1) - 0.6, up, up + 2.6, WHITE)
    # the pool: water, its light, the ring over it, somewhere to lie
    b.rig("ufo_pool", px, 0.1, pz, 0.0, r=16.0)
    slab(b, rect(px - 30.0, px + 30.0, pz - 3.4, pz + 3.4), 1.4, 0.6, LEMON, studs=True)
    for k, (x, z) in enumerate(((183.0, -200.0), (183.0, -186.0), (232.0, -200.0), (232.0, -186.0))):
        c = [PINK, TURQ, LEMON, CORAL][k]
        b.box([x, 1.7, z], [6.0, 0.4, 2.4], c)
        b.box([x, 1.15, z], [5.0, 0.7, 1.6], WHITE)
        b.box([x + (-2.6 if x < px else 2.6), 2.6, z], [0.5, 1.6, 2.4], c)
        b.cyl([x, 4.4, z + 3.0], [0.3, 7.2, 0.3], WHITE)
        b.cone([x, 8.6, z + 3.0], [7.6, 1.8, 7.6], c, collide=False)
    # the office, and the sign
    r = rect(196.0, 220.0, -154.0, -140.0)
    slab(b, r, 0.4, 0.4, HULL)
    building(b, r, 0.4, 11.0, "#f0a88a", t=1.4, roof_colour="#d8c0b0", roof_t=1.0, floor_colour="#d8c0a8", glass=True,
             lights="",
             doors={"z-": [(204.0, 212.0, 9.4)], "z+": [(204.0, 212.0, 9.4)]},
             windows={"z-": [(198.0, 202.4, 3.6, 9.0), (213.6, 218.0, 3.6, 9.0)]}, parapet=2.0)
    for side in ("z-", "z+"):
        threshold(b, r, side, (204.0, 212.0), t=1.4, y0=0.4)
    _band(b, r, 11.4, 12.0, N_PINK, 0.3, material="neon")
    _ceiling(b, rect(198.0, 218.0, -152.0, -142.0), 11.4, N_AMBER, 11.0)
    b.box([215.6, 2.6, -147.0], [2.4, 3.6, 7.0], WOOD)
    b.box([215.6, 4.6, -147.0], [3.0, 0.4, 7.6], WHITE)
    _poster(b, 218.6, 8.0, -147.0, 8.0, 4.6, "ufo_keys", "x-", lit=True)
    supply_med(b, 199.4, 0.8, -149.0, "x+")
    b.box([200.0, 15.0, -243.0], [2.0, 30.0, 2.0], CHROME_DARK, material="metal")
    b.box([215.0, 15.0, -243.0], [2.0, 30.0, 2.0], CHROME_DARK, material="metal")
    b.box([207.5, 27.0, -243.0], [34.0, 13.0, 1.4], INK)
    for face, dz in (("z+", 0.7), ("z-", -0.7)):
        _letters(b, 207.5, 30.6, -243.0 + dz, "BLAST OFF", 3.6, face, N_PINK)
        _letters(b, 207.5, 26.2, -243.0 + dz, "MOTOR COURT", 2.8, face, N_CYAN)
        _letters(b, 207.5, 22.6, -243.0 + dz, "VACANCY ON EARTH", 1.7, face, N_LIME)
    _spill(b, 207.5, 27.0, -243.0, 70.0, 40.0, "z+", N_PINK)
    b.rig("ufo_neon_rocket", 228.0, 22.0, -243.0, 0.0, h=30.0)
    barrel_spot(b, 158.0, 0.0, -192.0)
    barrel_spot(b, 260.0, 0.0, -193.0)
    supply_ammo(b, 245.0, up, -231.0, "z+")


def _highway(b: Area, s: Surfaces) -> None:
    """Highway 51 1/2, on its bank along the bottom of the map, with what was
    leaving when it all began and what was arriving."""
    y = 1.6
    s.reserve(rect(-280.0, 280.0, -280.0, -250.0))
    slab(b, rect(-280.0, 280.0, -274.0, -257.0), y + 0.2, 0.2, TARMAC)
    y += 0.2
    for k in range(28):
        slab(b, rect(-276.0 + k * 20.0, -266.0 + k * 20.0, -265.9, -265.1), y + 0.05, 0.05, LEMON, collide=False)
    for z in (-273.4, -258.2):
        slab(b, rect(-280.0, 280.0, z, z + 0.6), y + 0.05, 0.05, WHITE, collide=False)
    for x, z, c, f in ((-216.0, -261.4, "#c8a878", 1.0), (-176.0, -269.6, PINK, -1.0), (-20.0, -261.4, TURQ, 1.0),
                       (62.0, -269.6, "#8a93b0", -1.0), (166.0, -261.4, LEMON, 1.0)):
        _car(b, x, z, "x", c, y, f)
    # the sign everybody has their picture taken with
    for x in (-24.0, 24.0):
        b.box([x - 130.0, 8.0, -252.6], [1.6, 13.0, 1.6], WOOD_DARK)
    b.box([-130.0, 14.0, -252.6], [54.0, 13.0, 1.0], WHITE)
    _poster(b, -117.4, 14.0, -253.1, 25.2, 12.0, "ufo_welcome0", "z-", lit=True)
    _poster(b, -142.6, 14.0, -253.1, 25.2, 12.0, "ufo_welcome1", "z-", lit=True)
    b.rig("ufo_mib", 110.0, y, -268.0, 0.0)
    for x in (-250.0, 250.0):                               # the road blocks at the ends
        for k in range(3):
            b.box([x, y + 1.6, -271.0 + k * 5.6], [2.6, 3.2, 4.6], [ORANGE, WHITE][k % 2])
            b.box([x, y + 3.5, -271.0 + k * 5.6], [1.6, 0.6, 1.6], N_AMBER, material="neon")
            _halo(b, x, y + 3.7, -271.0 + k * 5.6, 3.0, N_AMBER)


# ============================================================ the north-east
def _array(b: Area) -> None:
    """The Array, on its mesa: four big dishes that all look the same way, and
    a hut full of people who had been listening to the wrong thing."""
    t = b.land
    dishes = [(207.0, 196.0), (257.0, 190.0), (207.0, 258.0), (257.0, 252.0)]
    for k, (x, z) in enumerate(dishes):
        y = t.at(x, z)
        b.cyl([x, y + 0.6, z], [16.0, 1.2, 16.0], "#aab0cc")
        b.cyl([x, y + 6.6, z], [6.4, 10.8, 6.4], WHITE)
        b.cyl([x, y + 11.2, z], [8.4, 1.6, 8.4], CORAL)
        b.cyl([x, y + 1.5, z], [7.6, 0.6, 7.6], N_CYAN, material="neon")
        for q in range(4):
            a = q * math.pi / 2.0 + math.pi / 4.0
            b.box([x + math.sin(a) * 5.2, y + 2.6, z + math.cos(a) * 5.2], [1.4, 2.8, 1.4], WHITE)
        _light(b, x, y, z, 15.0, N_CYAN)
    b.rig("ufo_dishes", 232.0, 34.0, 224.0, 0.0, points=[[x, t.at(x, z) + 15.0, z] for x, z in dishes], r=14.0,
          aim_p=[CRATER[0], 210.0, CRATER[1]])
    # the hut
    r, y = rect(220.0, 246.0, 213.0, 233.0), 18.0
    slab(b, r, y + 0.4, 0.4, HULL)
    building(b, r, y + 0.4, 12.0, "#e8dcc4", t=1.4, roof_colour="#c4bcd0", roof_t=1.0, floor_colour="#b8c4d8",
             glass=True, lights="",
             doors={"x-": [(219.0, 227.0, y + 9.8)], "z-": [(229.0, 237.0, y + 9.8)]},
             windows={"x+": [(216.0, 230.0, y + 4.0, y + 9.6)], "z+": [(224.0, 242.0, y + 4.0, y + 9.6)]}, parapet=2.2,
             parapet_gaps={"x+": [(222.0, 229.0)]})
    threshold(b, r, "x-", (219.0, 227.0), t=1.4, y0=y + 0.4)
    threshold(b, r, "z-", (229.0, 237.0), t=1.4, y0=y + 0.4)
    _band(b, r, y + 0.4, y + 2.8, TEAL, 0.25, (("x-", 219.0, 227.0), ("z-", 229.0, 237.0)))
    _band(b, r, y + 14.2, y + 14.7, N_CYAN, 0.3, material="neon")
    yy = y + 0.8
    _print(b, rect(221.4, 244.6, 214.4, 231.6), yy, "ufo_marble", "#b8c4d8")
    _ceiling(b, rect(222.0, 244.0, 215.0, 231.0), y + 12.4, N_CYAN, 11.0)
    for x in (227.0, 233.0, 239.0):
        b.box([x, yy + 1.5, 229.6], [5.0, 3.0, 3.4], HULL)
        b.box([x, yy + 4.2, 230.4], [4.4, 2.4, 1.4], INK)
        _poster(b, x, yy + 4.2, 229.7, 3.8, 1.9, "ufo_scope", "z-", lit=True)
        _chair(b, x, yy, 226.0, "z+", CORAL)
    b.box([223.4, yy + 3.4, 230.0], [2.8, 6.8, 2.6], TEAL, material="metal")
    _poster(b, 232.0, yy + 8.4, 231.6, 12.0, 3.4, "ufo_heard", "z-", lit=True)
    supply_ammo(b, 241.0, yy, 217.6, "z+")
    supply_med(b, 223.6, yy, 216.0, "z+")
    flight(b, "x", 264.0, 246.0, 222.0, 229.0, y, y + 13.4, PAVER, fill=y, lights=N_CYAN)
    _neon(b, 226.0, y + 11.6, 213.0, 11.0, 2.4, "*LISTENING", "z-", N_CYAN, N_CYAN)
    b.box([233.0, y + 13.4 + 8.0, 223.0], [1.2, 16.0, 1.2], CORAL)
    for k in range(3):
        b.box([233.0, y + 18.0 + k * 4.0, 223.0], [7.0 - k * 1.8, 0.4, 0.4], WHITE)
    _bulb(b, 233.0, y + 30.0, 223.0, N_RED, 1.4, 7.0)
    for x, z in ((190.0, 214.0), (232.0, 176.0), (268.0, 222.0), (232.0, 268.0)):
        _lamp(b, x, z, t.at(x, z), 9.0, "z-", N_CYAN)
    barrel_spot(b, 214.0, y, 238.0)
    barrel_spot(b, 262.0, y, 214.0)


def _balloons(b: Area, s: Surfaces) -> None:
    """The Bureau of Ordinary Weather.  They let one go every few minutes,
    and each has NOT A UFO painted on it, which has not helped."""
    deck = rect(176.0, 218.0, 74.0, 114.0)
    s.reserve(deck)
    s.reserve(rect(140.0, 170.0, 84.0, 108.0))
    slab(b, deck, 3.2, 3.2, "#b08a6a", studs=True)
    for k in range(3):                                     # steps all round two sides of it
        slab(b, rect(deck[0] - 3.0 * (k + 1), deck[0] - 3.0 * k, deck[2], deck[3]), 2.4 - 0.8 * k, 2.4 - 0.8 * k,
             "#c49a78", studs=True)
        slab(b, rect(deck[0], deck[1], deck[2] - 3.0 * (k + 1), deck[2] - 3.0 * k), 2.4 - 0.8 * k, 2.4 - 0.8 * k,
             "#c49a78", studs=True)
    for x in (deck[1] - 0.4,):
        wall(b, "z", x, 0.8, deck[2], deck[3], 3.2, 5.8, WHITE)
    wall(b, "x", deck[3] - 0.4, 0.8, deck[0], deck[1] - 0.8, 3.2, 5.8, WHITE)
    x, z = 198.0, 95.0
    _print(b, rect(x - 9.0, x + 9.0, z - 9.0, z + 9.0), 3.2, "ufo_landing", "#b08a6a")
    b.box([x, 3.8, z], [3.0, 1.2, 3.0], ORANGE, material="metal")
    b.rig("ufo_balloon", x, 4.4, z, 0.0, h=46.0)
    _light(b, x, 3.2, z, 14.0, N_WHITE)
    for px, pz, n in ((212.0, 80.0, 2), (207.4, 79.4, 1), (212.6, 108.0, 1), (181.0, 109.0, 2)):
        for j in range(n):
            b.box([px, 3.2 + 2.0 + j * 4.0, pz], [4.0, 4.0, 4.0], "#b8925a", decal="ufo_crate")
    for px in (186.4, 190.0):
        b.cyl([px, 3.2 + 3.4, 111.0], [2.6, 6.8, 2.6], [TURQ, CORAL][px > 188], material="metal")
    # the hut, its instruments
    r = rect(141.0, 169.0, 85.0, 107.0)
    slab(b, r, 0.4, 0.4, HULL)
    building(b, r, 0.4, 12.0, "#eef2fa", t=1.4, roof_colour="#c8cee0", roof_t=1.0, floor_colour="#c8b8a8", glass=True,
             lights="",
             doors={"x+": [(92.0, 100.0, 9.6)], "z-": [(151.0, 159.0, 9.6)]},
             windows={"z-": [(143.4, 149.4, 3.8, 9.4), (160.6, 166.6, 3.8, 9.4)], "x-": [(90.0, 102.0, 3.8, 9.4)]},
             parapet=2.0)
    threshold(b, r, "x+", (92.0, 100.0), t=1.4, y0=0.4)
    threshold(b, r, "z-", (151.0, 159.0), t=1.4, y0=0.4)
    _band(b, r, 0.4, 2.8, "#3a6ad8", 0.25, (("x+", 92.0, 100.0), ("z-", 151.0, 159.0)))
    _band(b, r, 12.6, 13.2, N_WHITE, 0.3, material="neon")
    _print(b, rect(142.4, 167.6, 86.4, 105.6), 0.8, "ufo_boomerang", "#c8b8a8")
    _ceiling(b, rect(143.0, 167.0, 87.0, 105.0), 12.4, N_WHITE, 11.0)
    b.box([155.0, 2.4, 104.0], [16.0, 3.2, 2.8], WOOD)
    b.box([155.0, 4.2, 104.0], [16.6, 0.4, 3.4], WHITE)
    _poster(b, 155.0, 8.2, 105.6, 18.0, 5.0, "ufo_forecast", "z-", lit=True)
    for px in (146.0, 163.0):
        _table(b, px, 0.8, 95.0, 5.0, 3.6, WHITE)
        _chair(b, px, 0.8, 92.0, "z+", TURQ)
    _neon(b, 155.0, 14.6, 85.0, 26.0, 2.6, "*ORDINARY WEATHER", "z-", N_CYAN, N_CYAN)
    b.rig("ufo_anemometer", 146.0, 13.8, 101.0, 0.0)
    for px, pz in ((134.0, 92.0),
                   (134.0, 102.0)):          # a screen on legs, louvred, for keeping thermometers from finding out
        b.box([px, 4.6, pz], [3.6, 3.8, 3.6], WHITE)
        b.box([px, 6.8, pz], [4.6, 0.6, 4.6], WHITE)
        for dx in (-1.2, 1.2):
            for dz in (-1.2, 1.2):
                b.box([px + dx, 1.35, pz + dz], [0.5, 2.7, 0.5], WHITE)
    barrel_spot(b, 183.0, 3.2, 79.0)
    supply_ammo(b, 213.4, 3.2, 96.0, "x-")
    _lamp(b, 172.0, 66.0, 0.0, 10.0, "z-", N_CYAN)
    _lamp(b, 132.0, 112.0, 0.0, 10.0, "z-", N_LIME)


def _perimeter(b: Area, s: Surfaces) -> None:
    """Round the back of the museum: the government's own side of the fence,
    which has a guard tower on it, and a picnic table."""
    s.lay(rect(230.0, 246.0, -92.0, 40.0), 0.3, "#5a5a78")
    for k in range(8):
        slab(b, rect(237.6, 238.4, -86.0 + k * 16.0, -78.0 + k * 16.0), 0.35, 0.05, LEMON, collide=False)
    # the fence: posts, mesh you can see through and not get through, two gates left open
    for a, c in ((-90.0, -62.0), (-52.0, -4.0), (6.0, 38.0)):
        n = max(1, int(round((c - a) / 8.0)))
        for k in range(n + 1):
            z = a + (c - a) * k / n
            b.box([250.0, 5.0, z], [0.8, 10.0, 0.8], CHROME_DARK, material="metal")
        b.box([250.0, 4.8, (a + c) / 2.0], [0.3, 9.4, c - a - 0.8], "#aeb8cc", material="metal", alpha=0.3)
        b.box([250.0, 10.3, (a + c) / 2.0], [0.6, 0.6, c - a + 0.8], N_RED, material="neon")
    for z in (-57.0, 1.0):
        _placard(b, 247.6, 0.3, z + 6.4, "NO SAUCERS PAST THIS POINT", "x-")
    # the tower, on four legs, a stair that turns once
    x, z, top = 264.0, -24.0, 18.0
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([x + sx * 6.2, (top - 1.0) / 2.0, z + sz * 6.2], [1.4, top - 1.0, 1.4], HULL, material="metal")
            b.box([x + sx * 6.4, top + 4.6, z + sz * 6.4], [0.8, 9.2, 0.8], HULL, material="metal")
    slab(b, rect(x - 7.0, x + 7.0, z - 7.0, z + 7.0), top, 1.0, "#a8b0cc", studs=True)
    room_walls(b, rect(x - 7.0, x + 7.0, z - 7.0, z + 7.0), 0.6, top, top + 2.8, "#8a93b0",
               doors={"z+": [(x - 7.0, x - 0.4, top + 2.8)]})
    slab(b, rect(x - 8.4, x + 8.4, z - 8.4, z + 8.4), top + 10.2, 1.0, HULL, studs=True)
    b.box([x, top + 9.7, z - 8.6], [16.0, 0.5, 0.4], N_RED, material="neon", collide=False)
    _open_stair(b, "z", z + 7.8, z + 21.0, x + 0.4, x + 7.0, 0.0, 9.0, "#a8b0cc", (HULL,), INK, N_AMBER, (0.9,))
    slab(b, rect(x - 7.0, x + 7.0, z + 21.0, z + 28.0), 9.0, 1.0, "#a8b0cc", studs=True)
    for px, pz in ((x - 6.4, z + 27.4), (x + 6.4, z + 27.4)):
        b.box([px, 4.0, pz], [1.0, 8.0, 1.0], HULL, material="metal")
    wall(b, "x", z + 27.7, 0.6, x - 7.0, x + 7.0, 9.0, 11.8, "#8a93b0")
    for px in (x - 6.7, x + 6.7):
        wall(b, "z", px, 0.6, z + 21.0, z + 27.4, 9.0, 11.8, "#8a93b0")
    _open_stair(b, "z", z + 21.0, z + 7.0, x - 7.0, x - 0.4, 9.0, top, "#a8b0cc", (HULL,), INK, N_AMBER, (0.5,))
    b.rig("ufo_searchlight", x + 3.6, top + 1.0, z - 3.6, 0.0)
    supply_ammo(b, x + 3.4, top, z + 4.6, "z-")
    # and what they do out here all day
    b.box([262.0, 2.9, 24.0], [9.0, 0.5, 4.0], WOOD_LIGHT)
    b.box([262.0, 1.35, 24.0], [2.0, 2.7, 2.4], WOOD)
    for dz in (-3.4, 3.4):
        b.box([262.0, 1.5, 24.0 + dz], [9.0, 0.4, 1.6], WOOD_LIGHT)
        b.box([262.0, 0.65, 24.0 + dz], [7.0, 1.3, 0.8], WOOD)
    for k in range(3):
        b.cyl([259.6 + k * 2.2, 3.3, 24.0 + (k % 2) * 0.8], [1.2, 0.4, 1.2], [PINK, ORANGE, "#5a3a2a"][k])
    _car(b, 262.0, 40.0, "x", INK, 0.0, 1.0, INK)
    _car(b, 262.0, -70.0, "x", INK, 0.0, -1.0, INK)
    slab(b, rect(182.0, 192.0, -97.4, -95.0), 2.6, 4.6, "#a4acc4")
    b.cyl([187.0, 0.2, -97.5], [3.6, 0.5, 3.6], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for dx in (-1.0, 0.0, 1.0):
        b.box([187.0 + dx, 0.2, -97.5], [0.24, 3.4, 0.24], CHROME_DARK, material="metal", collide=False)
    _placard(b, 194.6, 0.0, -96.0, "THIS IS WATER  DO NOT DRINK", "z-")
    barrel_spot(b, 254.0, 0.0, -84.0)
    barrel_spot(b, 243.0, 0.3, 30.0)
    _lamp(b, 226.0 + 2.0, -78.0, 0.0, 10.0, "x+", N_RED)
    _lamp(b, 254.0, 8.0, 0.0, 10.0, "x-", N_AMBER)


# ============================================================ the contactees
def _trailer(b: Area, x: float, z: float, along: str, y: float, colour: str, trim: str, door: str, k: int = 0) -> None:
    """A trailer you can walk into: chrome (or foil), round shouldered, an
    awning over the door, an aerial for every channel there is not."""
    w, d = (26.0, 12.0) if along == "x" else (12.0, 26.0)
    r = rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0)
    fy = y + 1.2
    slab(b, r, fy, 1.2, INK)
    dx, dz, _t = FACING[door]
    mid = x if dz else z
    span = (mid - 3.2, mid + 3.2)
    back = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}[door]
    lo, hi = (r[0], r[1]) if dz else (r[2], r[3])
    foil = k % 3 == 0
    building(b, r, fy, 10.0, colour, t=1.0, roof_colour="#b8c0d4", roof_t=0.8, floor_colour="#c8a888", glass=True,
             lights="",
             doors={door: [(span[0], span[1], fy + 8.8)]}, windows={door: [(lo + 2.4, span[0] - 2.0, fy + 3.4,
                     fy + 7.4), (span[1] + 2.0, hi - 2.4, fy + 3.4, fy + 7.4)],
                                                                 back: [(mid - 4.0, mid + 4.0, fy + 3.4, fy + 7.4)]})
    threshold(b, r, door, span, t=1.0, y0=fy)
    _band(b, r, fy + 1.0, fy + 2.2, trim, 0.2, ((door, span[0], span[1]),))
    _band(b, r, fy + 9.2, fy + 9.6, [N_PINK, N_CYAN, N_LIME, N_AMBER][k % 4], 0.25, material="neon", collide=False)
    inset = rect(r[0] + 1.6, r[1] - 1.6, r[2] + 1.6, r[3] - 1.6)
    slab(b, inset, fy + 12.2, 1.4, "#aab4cc", studs=True)
    # the curve of its back (and, on some, a layer of foil, to be on the safe side)
    hull = b.cyl([x, fy + 10.6, z], [5.0, 25.6, 11.8], CHROME if foil else colour,
                 r=[0.0, 0.0, math.pi / 2.0] if along == "x" else [math.pi / 2.0, 0.0, 0.0],
                 material="metal", collide=False, **({"decal": "ufo_foil"} if foil else {}))
    if along != "x":
        hull["s"] = [11.8, 25.6, 5.0]
    if foil:
        hull["dw"] = 1
    # lamps on behind the blinds
    for side, a, c in ((door, lo + 2.4, span[0] - 2.0), (door, span[1] + 2.0, hi - 2.4), (back, mid - 4.0, mid + 4.0)):
        qx, qz, _q = FACING[side]
        face = {"x-": r[0], "x+": r[1], "z-": r[2], "z+": r[3]}[side]
        at = face - (qx or qz) * 0.72
        u, size = (a + c) / 2.0, c - a
        b.box([u, fy + 5.9, at] if qz else [at, fy + 5.9, u], [size, 2.6, 0.06] if qz else [0.06, 2.6, size], "#ffd48a",
              material="neon", alpha=0.62, collide=False)
    # the step, the awning, the light
    px, pz = x + dx * (w / 2.0), z + dz * (d / 2.0)
    slab(b, rect(px - 3.4, px + 3.4, min(pz, pz + dz * 2.4), max(pz, pz + dz * 2.4)) if dz else
         rect(min(px, px + dx * 2.4), max(px, px + dx * 2.4), pz - 3.4, pz + 3.4), y + 0.6, 0.6, WOOD_LIGHT)
    aw = rect(px - 7.0, px + 7.0, min(pz, pz + dz * 7.0), max(pz, pz + dz * 7.0)) if dz else rect(min(px,
            px + dx * 7.0), max(px, px + dx * 7.0), pz - 7.0, pz + 7.0)
    _awning(b, aw, fy + 9.8, trim, WHITE, "x" if dz else "z", 2.8, 0.5)
    for s_ in (-1.0, 1.0):
        qx, qz = (px + s_ * 6.4, pz + dz * 6.4) if dz else (px + dx * 6.4, pz + s_ * 6.4)
        b.box([qx, (y + fy + 9.8) / 2.0, qz], [0.5, fy + 9.8 - y, 0.5], WHITE)
    _light(b, px + dx * 6.0, y, pz + dz * 6.0, 8.0, [N_PINK, N_CYAN, N_LIME, N_AMBER][k % 4])
    # indoors: a bench, a table, the wall of reasons
    _ceiling(b, inset, fy + 10.0, [N_AMBER, N_WHITE][k % 2], 11.0)
    e = 9.0 if along == "x" else 0.0
    f = 9.0 if along == "z" else 0.0
    sgn = 1.0 if k % 2 else -1.0
    b.box([x + sgn * e, fy + FLOOR + 1.0, z + sgn * f], [4.0, 2.0, 7.0] if along == "x" else [7.0, 2.0, 4.0],
          [CORAL, TURQ, PURPLE][k % 3])
    b.box([x - sgn * e, fy + FLOOR + 1.7, z - sgn * f], [3.6, 3.4, 6.0] if along == "x" else [6.0, 3.4, 3.6], WOOD)
    b.box([x - sgn * e, fy + FLOOR + 4.3, z - sgn * f], [2.0, 1.8, 2.4] if along == "x" else [2.4, 1.8, 2.0], INK)
    # the aerials
    for j in range(2 + k % 2):
        ax, az = x + (j - 1) * 5.0 * (1.0 if along == "x" else 0.3), z + (j - 1) * 5.0 * (1.0 if along == "z" else 0.3)
        h = 5.0 + (k * 3 + j * 5) % 4
        b.box([ax, fy + 12.0 + h / 2.0, az], [0.4, h + 1.2, 0.4], CHROME, material="metal")
        for q in range(3):
            b.box([ax, fy + 12.0 + h - 0.6 - q * 1.2, az], [3.4 - q * 0.8, 0.2, 0.2] if (j + k) % 2 else [0.2, 0.2,
                    3.4 - q * 0.8], CHROME, material="metal")


def _contactees(b: Area, s: Surfaces) -> None:
    """The Contactee Trailer Park, up on its mesa: six homes, a dome to hum in,
    and a place to land, swept every morning, with snacks."""
    y = 6.0
    homes = ((-262.0, -226.0, "x", CHROME, PINK, "z+"), (-224.0, -226.0, "x", "#a6d8d4", CORAL, "z+"),
             (-184.0, -226.0, "x", "#f2e4c6", TEAL, "z+"),
             (-256.0, -196.0, "z", "#e8a8c0", TURQ, "x+"), (-166.0, -193.0, "z", CHROME, LEMON, "x-"),
             (-184.0, -154.0, "x", "#b8c8f0", RED, "z-"))
    for k, (x, z, along, c, trim, door) in enumerate(homes):
        _trailer(b, x, z, along, y, c, trim, door, k)
    # lawns, such as they are
    for x, z, w, d in ((-262.0, -210.0, 18.0, 8.0), (-224.0, -210.0, 18.0, 8.0), (-184.0, -210.0, 18.0, 8.0),
                       (-184.0, -170.0, 18.0, 8.0)):
        slab(b, rect(x - w / 2.0, x + w / 2.0, z - d / 2.0, z + d / 2.0), y + 0.12, 0.12, "#4ab85a", studs=True,
             material="grass", collide=False)
    b.rig("ufo_flamingos", -224.0, y, -209.0, 0.0, at=[[-5.0, 0.0], [-1.6, 1.6], [3.0, -1.0], [36.0, 0.6], [40.0, -1.4],
                                                       [-34.0, 0.4], [-41.0, -1.0], [38.0, 38.6], [43.0, 40.0]])
    # the Hum House
    cx, cz = -214.0, -182.0
    course = Round(cx, cz, 4.0)
    doors = [rect(cx - 5.0, cx + 5.0, cz - 22.0, cz - 10.0), rect(cx - 5.0, cx + 5.0, cz + 10.0, cz + 22.0),
             rect(cx + 10.0, cx + 22.0, cz - 4.0, cz + 4.0)]
    _fill(b, course.disc(19.0), y, y + 0.6, "#c8a0d8", studs=True)
    _fill(b, course.ring(17.0, 14.8), y + 0.6, y + 9.6, WHITE, holes=doors)
    _fill(b, course.ring(17.0, 14.8), y + 9.6, y + 12.6, "#e8d8f0")
    _fan(b, cx, cz, 17.4, y + 9.8, 28, (4.0, 0.5, 0.5), (N_VIOLET,), material="neon")
    b.add("hemi", [cx, y + 12.4 + 6.5, cz], [35.0, 13.0, 35.0], WHITE, collide=False)
    _fill(b, course.disc(17.0), y + 12.6, y + 13.4, "#e8d8f0", alpha=0.0)
    _fill(b, course.disc(12.0), y + 13.4, y + 20.0, "#e8d8f0", alpha=0.0)
    for k in range(8):
        a = k * math.pi / 4.0
        b.box([cx + math.sin(a) * 14.2, y + 18.6, cz + math.cos(a) * 14.2], [0.9, 0.9, 15.0], CORAL, r=[0.74, a, 0.0],
              collide=False)
    b.cyl([cx, y + 26.0, cz], [2.4, 3.0, 2.4], "#d8b24a", material="metal")
    _bulb(b, cx, y + 28.4, cz, N_VIOLET, 2.2, 10.0)
    _print(b, rect(cx - 9.0, cx + 9.0, cz - 9.0, cz + 9.0), y + 0.6, "ufo_rug", "#c8a0d8")
    b.rig("ufo_bowls", cx, y + 0.6, cz, 0.0, r=9.6, n=7)
    _light(b, cx, y + 0.6, cz, 17.0, N_VIOLET)
    b.box([cx - 11.6, y + 1.5, cz], [2.4, 1.8, 6.0], PURPLE)
    # the landing pad: lights, a windsock, a table laid for however many of you there are
    px, pz = -252.0, -160.0
    pad = Round(px, pz, 4.0)
    _fill(b, pad.disc(13.0), y, y + 0.8, "#5a5a78", studs=True)
    _print(b, rect(px - 8.0, px + 8.0, pz - 8.0, pz + 8.0), y + 0.8, "ufo_landing", "#5a5a78")
    b.rig("ufo_padlights", px, y + 0.8, pz, 0.0, r=12.4, n=20)
    _table(b, px - 1.0, y, pz + 17.0, 12.0, 3.4, WHITE, WOOD)
    for k in range(5):
        b.box([px - 5.4 + k * 2.2, y + 3.5, pz + 17.0], [1.3, 1.0, 1.3], [ORANGE, PINK, LEMON, ALIEN, RED][k])
    _neon(b, px - 1.0, y + 7.6, pz + 19.4, 16.0, 3.0, "*PLEASE LAND/WE HAVE SNACKS", "z-", N_LIME, N_LIME)
    for dx in (-7.4, 5.4):
        b.box([px + dx, y + 4.0, pz + 19.7], [0.6, 8.0, 0.6], WOOD)
    # the biggest ball of foil in the county
    q = (-240.0, -186.0)
    part = b.sphere([q[0], y + 5.6, q[1]], [12.0, 11.6, 12.0], CHROME, material="metal", decal="ufo_foil")
    part["dw"] = 1
    b.box([q[0], y + 0.5, q[1]], [9.0, 1.0, 9.0], WOOD)
    _placard(b, q[0] + 5.0, y, q[1] - 7.4, "FOIL  (DO NOT UNROLL)", "z-")
    supply_ammo(b, -238.0, y, -212.0, "z+")
    supply_med(b, cx + 6.0, y + 0.6, cz + 11.4, "z-")
    barrel_spot(b, -200.0, y, -212.0)
    barrel_spot(b, -272.0, y, -180.0)
    for x, z, c in ((-204.0, -204.0, N_AMBER), (-240.0, -170.0, N_VIOLET), (-158.0, -174.0, N_LIME)):
        _lamp(b, x, z, y, 9.0, "z-", c)


# =============================================================== the planting
def _planting(b: Area, s: Surfaces, rng: random.Random) -> None:
    """Cactus, agave, boulder and hoodoo wherever nobody has built: thick at
    the edges, thin where people run."""
    t = b.land
    blooms = (N_PINK, N_AMBER, "", N_VIOLET, "")

    def free(x: float, z: float, r: float) -> bool:
        if max(abs(x), abs(z)) > HALF - 5.0:
            return False
        for q in s.laid:
            if q[0] - r < x < q[1] + r and q[2] - r < z < q[3] + r:
                return False
        ys = [t.at(x + dx, z + dz) for dx in (-r, r) for dz in (-r, r)]
        if max(ys) - min(ys) > 0.01 or any(t.hole[q_] for q_, _x, _z in t.cells(rect(x - 3.0, x + 3.0, z - 3.0,
                z + 3.0))):
            return False
        d = math.hypot(x - CRATER[0], z - CRATER[1])
        return d > 72.0 and not (FIELD[0] - 4.0 < x < FIELD[1] + 6.0 and z > 56.0)
    got: List[Tuple[float, float, float]] = []

    def scatter(n: int, area: Rect, r: float, put: Callable[[float, float, float, int], None]) -> None:
        k = tries = 0
        while k < n and tries < n * 30:
            tries += 1
            x, z = rng.uniform(area[0], area[1]), rng.uniform(area[2], area[3])
            if not free(x, z, r) or any(math.hypot(x - gx, z - gz) < r + gr + 4.0 for gx, gz, gr in got):
                continue
            put(x, z, t.at(x, z), k)
            got.append((x, z, r))
            k += 1
    # the hill's shoulders, the mesa's edge, the washes' banks, the far corners
    for area, n in ((rect(-70.0, 160.0, 124.0, 276.0), 16), (rect(164.0, 276.0, 118.0, 276.0), 7),
                    (rect(-130.0, 120.0, -150.0, -138.0), 7),
                    (rect(-60.0, 0.0, -30.0, 60.0), 5), (rect(100.0, 138.0, -30.0, 60.0), 5),
                    (rect(100.0, 140.0, -112.0, -60.0), 4),
                    (rect(-276.0, -140.0, -140.0, -96.0), 5), (rect(150.0, 276.0, -136.0, -92.0), 5),
                    (rect(-60.0, -20.0, -250.0, -140.0), 4),
                    (rect(-278.0, -140.0, -250.0, -240.0), 3), (rect(-110.0, -92.0, -30.0, 56.0), 4)):
        scatter(n, area, 2.4, lambda x, z, y, k: _cactus(b, x, z, y, rng.uniform(0.8, 1.25), k, blooms[k % 5]))
    for area, n in ((rect(-70.0, 160.0, 124.0, 276.0), 11), (rect(164.0, 276.0, 118.0, 276.0), 6),
                    (rect(-60.0, 130.0, -30.0, 122.0), 10),
                    (rect(-140.0, 276.0, -150.0, -92.0), 9), (rect(-60.0, -20.0, -250.0, -140.0), 3)):
        scatter(n, area, 1.8, lambda x, z, y, k: _agave(b, x, z, y, rng.uniform(0.9, 1.5),
                                                        ["#6ab8ac", "#8ac8a0", "#7aa8c8"][k % 3]))
    for area, n in ((rect(-70.0, 160.0, 124.0, 276.0), 9), (rect(164.0, 276.0, 118.0, 276.0), 5),
                    (rect(-276.0, 276.0, -138.0, -94.0), 12),
                    (rect(100.0, 280.0, -92.0, 124.0), 5)):
        scatter(n, area, 3.4, lambda x, z, y, k: _boulder(b, x, z, y, rng.uniform(0.8, 1.4), k))
    for x, z, h in ((-52.0, 262.0, 26.0), (150.0, 262.0, 30.0), (168.0, 142.0, 22.0), (272.0, 130.0, 28.0),
                    (-68.0, 134.0, 18.0), (118.0, 100.0, 20.0),
                    (272.0, -118.0, 24.0), (-270.0, -120.0, 22.0)):
        if free(x, z, 3.6):
            _hoodoo(b, x, z, t.at(x, z), h, int(h))


# ==================================================================== rigs
def _rigs(b: Area) -> None:
    """What moves everywhere at once; everything else was hung where it is."""
    t = b.land
    cx, cz = CRATER
    b.rig("ufo_sky", 0.0, 60.0, 0.0, 0.0)
    b.rig("ufo_far", 0.0, 60.0, 0.0, 0.0, masts=[[-430.0, 128.0, 330.0, 112.0], [400.0, 140.0, 430.0, 124.0],
                                                 [520.0, 118.0, -250.0, 102.0],
                                                 [-520.0, 112.0, -210.0, 96.0]])
    b.rig("ufo_mothership", cx, 232.0, cz, 0.0, r=118.0, floor=CRATER_FLOOR)
    b.rig("ufo_beams", cx, 60.0, cz, 0.0, at=[[-66.0, STAGE_Y + 1.2, 108.0], [54.0, STAGE_Y + 1.2, 110.0],
                                              [-86.0, 2.0, -97.0], [96.0, 2.0, -97.0]])
    b.rig("ufo_wall", 20.0, STAGE_Y + 10.3, 175.94, 0.0)
    b.rig("ufo_dome", HILL[0], OBS_Y + 13.0, HILL[1], 0.0, aim=math.pi + 0.12)
    b.rig("ufo_runway", 20.0, 0.3, -67.0, 0.0, length=60.0, w=13.4, n=13, gap=[-45.0, -3.0])
    b.rig("ufo_flypast", cx, 60.0, cz, 0.0)
    b.rig("ufo_tumbleweed", 0.0, 0.0, 0.0, 0.0, lanes=[[-262.0, 268.0, -124.0, -4.0], [-92.0, 118.0, -44.0, 0.3],
                                                       [268.0, -268.0, -266.0, 1.8]])
    run = [(187.0, -98.5), (186.0, -104.0), (178.0, -109.0), (166.0, -110.0), (154.0, -112.0), (142.0, -115.0),
           (130.0, -118.0)]
    b.rig("ufo_ooze", 160.0, -4.0, -110.0, 0.0, run_path=[[x, t.at(x, z), z] for x, z in run])
    b.rig("ufo_halos", 0.0, 10.0, 0.0, points=[[round(v, 2) for v in h[:3]] for h in b.halos],
          size=[[h[3], h[4]] for h in b.halos], floor_path=[[h[0], h[1] + 0.07, h[2]] for h in b.pools],
          floors=[[h[3], h[4]] for h in b.pools])


def _zombie_spawns(b: Area) -> None:
    """All round, and out of the places a festival would rather you did not
    look: the corn, the tents, the storm drain, the socks."""
    for x, z, tag in (
            # the highway, both ends of it and the middle
            (-262.0, -266.0, ""), (-120.0, -268.0, ""), (100.0, -262.0, ""), (262.0, -266.0, ""),
            # the trailer park, the wash, the henge
            (-268.0, -148.0, ""), (-150.0, -236.0, ""), (-268.0, -120.0, "wash"), (-150.0, -112.0, "wash"),
            (120.0, -126.0, "wash"), (262.0, -112.0, "wash"), (-118.0, -176.0, ""),
            # the midway
            (-262.0, -58.0, ""), (-190.0, -78.0, "pit"), (-132.0, -80.0, "tent"), (-268.0, 46.0, ""),
            (-236.0, -20.0, ""),
            # the corn: where its lanes are widest
            (-202.5, 72.5, "corn"), (-202.5, 102.5, "corn"), (-252.5, 167.5, "corn"), (-157.5, 167.5, "corn"),
            (-202.5, 227.5, "corn"), (-237.5, 202.5, "corn"),
            # the farm, the hill, the mesa
            (-100.0, 268.0, ""), (-100.0, 216.0, "barn"), (-54.0, 268.0, ""), (110.0, 268.0, ""),
            (150.0, 176.0, ""), (264.0, 266.0, ""), (182.0, 262.0, ""), (270.0, 150.0, ""),
            # the government's side
            (256.0, -86.0, ""), (270.0, 6.0, ""), (238.0, -40.0, ""), (150.0, 114.0, ""), (222.0, 112.0, ""),
            # the motel, the car park
            (262.0, -146.0, ""), (258.0, -240.0, ""), (156.0, -146.0, "")):
        y = b.land.at(x, z)
        roofed = {"pit": -3.2, "tent": 0.3, "barn": 0.4}
        b.zombie_spawn(x, z, tag, roofed[tag] if tag in roofed else (y if y < 0.0 else b.surface(x, z, 60.0)))
    # and from underneath: the archive, the far side of the hangar, reception
    for x, y, z, tag in ((160.0, UNDER_Y, -52.0, "under"), (258.0, UNDER_Y, -20.0, "under"),
                         (226.0, PIT_Y, 34.0, "under"), (134.0, UNDER_Y, 70.0, "under")):
        b.zombie_spawn(x, z, tag, y)
