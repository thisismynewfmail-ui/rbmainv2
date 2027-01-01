"""Colonel Kernel Popcorn Works -- the company town of Butterfield, the golden
afternoon the works blew: the streets up to the first-floor windows in popcorn,
more of it coming down like snow, and the great popping cannon still loaded.

Layout (north is +z)::

   z +280 . popcorn alps ........................................... caramel cliffs ........
          THE SILOS         .  the back alley  .  [ steam, chimneys ]        THE CARAMEL MILL
          red, orange,     THE BIG   POPPING HALL (kettles as  | THE          on its hill, the
          yellow, green,   BLOW:     big as houses, catwalks)  | BUTTER ===== toffee bridge
          blue; the        popcorn   --------------------------| ROOM         across to it; the
          violet one       mountain  the packing line, the lobby              river set hard in
   z +126 burst (the       up to the   [ THE TIN COLONEL on the roof ]        its terraces
          rainbow spill)   roof      THE POPCORN BOX (the Colonel's office)
          THE DEPOT        stand  |  THE PARADE GROUND, the CANNON  | stand   TOFFEE LAKE
   z  +21 ==== the railway ======= the hoppers, off the rails ======= the railway ==========
          KERNELS PARK     THE BIJOU     |  M  |  THE CORNUCOPIA HOTEL        THE ORCHARD
          (the ball        DR. MOLARD    |  A  |  THE FIRE STATION (safe room) (toffee apples)
          park, sunk       THE KERNEL    |  I  |  SALT & BUTTER (the diner)
          in the grass)    MUSEUM        |  N  |                              THE FARMYARD
   z -160 THE SALT WORKS   ------------- BUTTERCUP CRESCENT -------------     THE CORN MAZE and
          and the salt     the houses, popcorn to the eaves; the south        the GIANT COBS
          shaker light     gate: WELCOME TO BUTTERFIELD, POP. 2,316
   z -280 . salt cliffs .................................................. corn, corn, corn .

Everybody deploys in the fire station half way down Main Street.

What makes it this place:

* **Two Main Streets, one on top of the other.**  The crew dug a trench down
  the middle of the road, with cuts to the shop doors; everywhere else the
  popcorn lies ten units deep, level with the first-floor windows, and people
  walk on it: in at the hotel's window, over the trench on a plank, out on the
  dentist's roof.  Over that are the roofs, planked together; under it all the
  kernel galleries, where rivers of coloured corn still run from the silos to
  the works beside a walkway wide enough for a horde.
* **The works.**  A gilded front with a tin Colonel sixty-five units tall on
  the roof (his moustache goes round).  Its west tower -- it was the twin of
  the one like a box of popcorn, where the Colonel has his office -- is the
  one that burst: the mountain that came out of it climbs to the roof, and in
  at the hole it made in the popping hall.
* **The parade ground.**  The lure is the popping cannon, big as a bus, on its
  dais under the works.  Light it and the whole horde runs for the ground in
  front of it -- between two stands, the terrace, the roof and the hoppers.
* **The rest of the company's town.**  The butter room with a waterfall you can
  walk behind, the caramel river set in steps down its hillside, toffee
  apples on every tree, the ball park, the salt works and its lighthouse in
  the shape of a shaker, the corn maze under cobs like towers.

The popcorn (and every hill here) is a field of levels on a six-unit grid
(:class:`Drifts`): a level is a step, neighbours differ by a step, so all of
it can be walked, except where somebody has dug a clean side to it.
"""
from __future__ import annotations

import math
import random
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, Tuple

from .kit import (
    CONCRETE, CONCRETE_DARK, GLASS, STEEL, STEEL_DARK, WARM, WOOD, WOOD_DARK, WOOD_LIGHT, Area, Surfaces,
    barrel_spot, carve, deploy_pad, flight, holed_wall, plate, rect, room_walls, sign_decal, slab,
    strip_light, supply_ammo, supply_med, wall, wall_sign)
from ..relay.kit import board_letters, ellipse_rects, tier_stack

Rect = Tuple[float, float, float, float]
Cell = Tuple[int, int]

HALF = 280.0
SKY = {"top": "#a6befa", "horizon": "#ffd892", "sun": [-0.5, 0.6, -0.62],
       "clouds": 0.5, "tint": "#fff6e4"}
AMBIENT = "#ffe8c0"
GROUND = "#7cb648"
FOG = 720.0

# ----------------------------------------------------------------- palette
POP = "#ffe4a4"           # the popcorn, and its lights and darks
PUFFS = ("#fff0c8", "#ffe9b4", "#ffdf98", "#fff6dc")
HULL = "#c8862e"
CARACORN = "#d8923e"
GRASS = "#7cb648"
GRASS_HI = "#8ac454"
GRASS_TOP = "#98d060"
SOIL = "#b88c50"
CHERRY = "#d8322a"
CHERRY_DARK = "#a82420"
CREAM = "#fff0cc"
CREAM_DARK = "#ecd4a0"
BUTTER = "#ffd84a"
GOLD = "#f0b02c"
GOLD_DARK = "#c4861c"
SKYBLUE = "#5abcec"
TEAL = "#1e9a94"
PLUM = "#7a4a9a"
WHITE = "#fdfbf4"
INK = "#2a2230"
COPPER = "#d07a3a"
COPPER_HI = "#eb9a54"
COPPER_DARK = "#8a4a20"
CARAMEL = "#d0822c"
CARAMEL_HI = "#eaa548"
CARAMEL_DARK = "#9a5618"
SALT = "#f6f8fc"
SALT_PINK = "#ffd6e0"
CORN = "#4f9a36"
CORN_DARK = "#3a7a2a"
CORN_YELLOW = "#ffcf3e"
STRAW = "#e2bc58"
ASPHALT = "#5c5866"
PAVING = "#e6cf9c"
PAVING_HI = "#f4e2b8"
GRAVEL = "#e0b864"
TILE = "#f6ecd8"
BOARD = "#c89a5c"
BOARD_DARK = "#a87840"
RAINBOW = ("#e8322e", "#f58a1f", "#ffd21f", "#2fae4a", "#2a7ad8", "#8a4ac8")

# ----------------------------------------------------------------- heights
CELL = 6.0                # the grid the town is laid out on
LV = 1.6                  # one level of it: a step
F0 = 0.4                  # a ground floor
F1 = 10.4                 # a first floor (the drift outside is at 9.6)
ROOF = 21.6               # a two-storey roof
TERRACE = 6.4             # the ground the works stands on
WF = 6.8                  # the floor of the works
CAT = 16.4                # its upper floor and its catwalks, the toffee bridge, the mill
WR = 27.2                 # the front roof, where the Colonel stands
OFFICE = 38.4             # his office
HR = 40.0                 # the roof of the popping hall
UY = -19.0                # the floor of the kernel galleries
UC = -6.6                 # their ceilings
SILO_TOP = 44.8

# ------------------------------------------------------------------ places
TRENCH = rect(-6.0, 6.0, -162.0, 12.0)
BIJOU = rect(-96.0, -24.0, -54.0, 6.0)
DENTIST = rect(-66.0, -24.0, -96.0, -66.0)
MUSEUM = rect(-84.0, -24.0, -156.0, -108.0)
HOTEL = rect(24.0, 84.0, -36.0, 6.0)
STATION = rect(24.0, 102.0, -108.0, -48.0)
DINER = rect(24.0, 78.0, -156.0, -120.0)
RAILWAY = rect(-276.0, 276.0, 12.0, 30.0)
PARADE = rect(-84.0, 84.0, 36.0, 108.0)
DAIS = rect(-21.0, 21.0, 78.0, 108.0)
FORECOURT = rect(-54.0, 114.0, 108.0, 180.0)      # the terrace, before the works
YARD = rect(-90.0, 114.0, 180.0, 264.0)           # and under it and behind it
FRONT = rect(-54.0, 54.0, 126.0, 180.0)
WBOX = rect(-96.0, -54.0, 126.0, 168.0)
EBOX = rect(54.0, 96.0, 126.0, 168.0)
HALL = rect(-90.0, 24.0, 180.0, 252.0)
BUTTERY = rect(24.0, 90.0, 180.0, 252.0)
LAKE = rect(36.0, 78.0, 198.0, 240.0)
KETTLES = (0.0, -30.0, -60.0)                     # their middles, along x
KETTLE_Z = 234.0
BLOWN = (-80.0, 234.0)                            # what is left of the fourth
CATWALK = (208.0, 216.0)                          # one straight line, mountain to mill
COLONEL = (0.0, 152.0, 27.2)
MILL = rect(174.0, 246.0, 192.0, 252.0)
DEPOT = rect(-240.0, -168.0, 42.0, 66.0)
PARK = rect(-252.0, -126.0, -78.0, -6.0)
SILOS = ((-248.0, 234.0, 1), (-218.0, 234.0, 2), (-188.0, 234.0, 3), (-158.0, 234.0, 4))
RED_SILO = (-192.0, 174.0)
BURST = (-246.0, 180.0)
SHAKER = (-222.0, -222.0)
BARN = rect(198.0, 258.0, -132.0, -90.0)
MAZE = rect(126.0, 246.0, -258.0, -150.0)
CIDER = rect(210.0, 258.0, -60.0, -24.0)
UNPOPPED = (-77.0, -147.0)

# the kernel galleries, and the stairs down to them (the holes in the ground)
G_MAIN = rect(-12.0, 12.0, -132.0, 156.0)
G_HUB = rect(-30.0, 30.0, 54.0, 96.0)
G_SILO = rect(-210.0, -12.0, 132.0, 150.0)
G_FIRE = rect(12.0, 62.0, -108.0, -96.0)
G_CORN = rect(12.0, 150.0, -132.0, -114.0)
G_WEST = rect(-138.0, -12.0, -132.0, -114.0)
G_VAULT = rect(-90.0, -66.0, -156.0, -132.0)
G_SALT = rect(-174.0, -138.0, -150.0, -102.0)
S_WORKS = rect(18.0, 52.0, 128.0, 138.0)
S_SILO = rect(-240.0, -217.0, 135.0, 145.0)
S_FIRE = rect(72.0, 92.0, -106.0, -98.0)
S_CORN = rect(157.0, 180.0, -128.0, -118.0)
S_VAULT = rect(-56.0, -36.0, -152.0, -144.0)
S_SALT = rect(-172.0, -162.0, -180.0, -157.0)
HOLES = (S_WORKS, S_SILO, S_FIRE, S_CORN, S_VAULT, S_SALT)


# ================================================================== helpers
def _wrap(part: dict) -> dict:
    """A pattern printed all the way round a part, not on one face of it."""
    part["dw"] = 1
    return part


def _spans(lo: float, hi: float, gaps: Iterable[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """What is left of lo..hi once the gaps are taken out of it."""
    out, at = [], lo
    for a, c in sorted(gaps):
        a, c = max(lo, a), min(hi, c)
        if c <= a:
            continue
        if a - at > 0.05:
            out.append((at, a))
        at = max(at, c)
    if hi - at > 0.05:
        out.append((at, hi))
    return out


SIDE_TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}
SIDE_OUT = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}


def _on(b: Area, side: str, at: float, u: float, y: float, w: float, h: float, d: float, colour: str,
        proud: float = 0.0, **kw) -> dict:
    """A box on the face of a wall that looks out along ``side``: ``at`` is
    the plane of the face, ``u`` the middle along the wall; ``d`` is how far
    it stands out, starting ``proud`` off the face."""
    out = SIDE_OUT[side]
    c = at + (out[0] or out[1]) * (proud + d / 2.0)
    if out[1]:
        return b.box([u, y, c], [w, h, d], colour, **kw)
    return b.box([c, y, u], [d, h, w], colour, **kw)


def _tall_wall(b: Area, axis: str, at: float, t: float, lo: float, hi: float, cuts: Sequence[float], colour: str,
               holes: Sequence[Tuple[float, float, float, float]], glass: bool = True, **kw) -> None:
    """A wall several storeys high with openings one above another: built in
    courses from one of ``cuts`` to the next, each hole in its own."""
    for y0, y1 in zip(cuts, cuts[1:]):
        mine = [(a, c, y2 if y2 > y0 else y0 - 1.0, min(y3, y1)) for a, c, y2, y3 in holes if y2 < y1 - 0.01 and y3 > y0 + 0.01]
        holed_wall(b, axis, at, t, lo, hi, y0, y1, colour, mine, glass=glass, **kw)


def _tube(b: Area, x: float, z: float, ceiling: float, length: float, axis: str = "x", colour: str = WARM,
          width: float = 1.6) -> None:
    """A strip light let further into a low ceiling than the kit's, so the
    top of a head on a crate does not touch it."""
    b.box([x, ceiling - 0.05, z], [length, 0.3, width] if axis == "x" else [width, 0.3, length], colour, material="neon",
          collide=False)


def _face(area: Rect, side: str) -> Tuple[float, float, float]:
    """(the plane of a side of a building, and that side's two ends)."""
    x0, x1, z0, z1 = area
    return {"x-": (x0, z0, z1), "x+": (x1, z0, z1), "z-": (z0, x0, x1), "z+": (z1, x0, x1)}[side]


def _band(b: Area, area: Rect, y0: float, y1: float, out: float, colour: str,
          skip: Sequence[Tuple[str, float, float]] = (), sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
          **kw) -> None:
    """A course round the outside of a building -- a plinth, a cornice, a
    string course -- standing ``out`` proud of its walls; ``skip`` leaves it
    off an opening: (side, from, to)."""
    x0, x1, z0, z1 = area
    for side in sides:
        at, lo, hi = _face(area, side)
        if side[0] == "x":
            lo, hi = (lo - out if "z-" in sides else lo), (hi + out if "z+" in sides else hi)
        for a, c in _spans(lo, hi, [(g0, g1) for sd, g0, g1 in skip if sd == side]):
            _on(b, side, at, (a + c) / 2.0, (y0 + y1) / 2.0, c - a, y1 - y0, out, colour, **kw)


def _window(b: Area, area: Rect, side: str, c: float, w: float, y0: float, y1: float, frame: str,
            bars: int = 1, arch: bool = False, box: str = "") -> None:
    """What goes round a window on the outside of its wall: jambs, a sill, a
    head, glazing bars; ``arch`` steps the head up like an old works' window,
    ``box`` hangs a window box of that colour's flowers under the sill."""
    at, _lo, _hi = _face(area, side)
    h = y1 - y0
    if arch:
        for s in (-1.0, 1.0):
            _on(b, side, at, c + s * (w / 2.0 + 0.3), (y0 + y1) / 2.0, 0.6, h, 0.35, frame)
    _on(b, side, at, c, y0 - 0.25, w + 1.8, 0.5, 0.7, frame)
    _on(b, side, at, c, y1 + 0.35, w + 1.2, 0.7, 0.45, frame)
    if arch:
        _on(b, side, at, c, y1 + 0.95, w * 0.66, 0.5, 0.42, frame)
        _on(b, side, at, c, y1 + 1.5, w * 0.3, 0.6, 0.5, frame)
    for k in range(bars):
        u = c - w / 2.0 + w * (k + 1) / (bars + 1)
        _on(b, side, at, u, (y0 + y1) / 2.0, 0.3, h, 0.3, frame, proud=-0.6)
    if box:
        _on(b, side, at, c, y0 - 1.0, w, 1.0, 1.2, WOOD_LIGHT)
        n = max(2, int(w // 2.0))
        for k in range(n):
            _on(b, side, at, c - w / 2.0 + w * (k + 0.5) / n, y0 - 0.15, 1.2, 0.8, 0.8,
                box if k % 2 else GRASS_HI, proud=0.2)


def _awning(b: Area, side: str, at: float, c: float, w: float, y: float, reach: float, c1: str, c2: str) -> None:
    """A striped awning over a door: strips of canvas stepping down and out,
    a scalloped hem.  Over head height, all of it."""
    n = max(4, int(round(w / 2.0)))
    for k in range(n):
        u = c - w / 2.0 + w * (k + 0.5) / n
        col = c1 if k % 2 else c2
        for s in range(3):
            _on(b, side, at, u, y - s * 0.55, w / n, 0.4, reach / 3.0, col, proud=s * reach / 3.0)
        _on(b, side, at, u, y - 1.95, w / n, 0.9, 0.25, col, proud=reach - 0.25)


def _stripes(b: Area, side: str, at: float, lo: float, hi: float, y0: float, y1: float, width: float, d: float,
             c1: str = CHERRY, c2: str = CREAM, gaps: Sequence[Tuple[float, float, float, float]] = (),
             first: int = 0) -> None:
    """Popcorn-box stripes up a face; gaps (from, to, bottom, top) are holes
    through it, and a stripe is cut round one."""
    n = max(2, int(round((hi - lo) / width)))
    step = (hi - lo) / n
    for k in range(n):
        a, c = lo + step * k, lo + step * (k + 1)
        col = c1 if (k + first) % 2 == 0 else c2
        cuts = sorted((g[2], g[3]) for g in gaps if g[0] < c - 0.05 and g[1] > a + 0.05)
        for ya, yb in _spans(y0, y1, cuts):
            _on(b, side, at, (a + c) / 2.0, (ya + yb) / 2.0, step, yb - ya, d, col)


def _puff(b: Area, x: float, y: float, z: float, s: float, rng: random.Random) -> None:
    """One piece of popped corn, two or three blocks tumbled together.  They
    lie every way up, so nobody stops on one."""
    a = rng.uniform(0.0, 3.1)
    t = rng.uniform(-0.5, 0.5)
    b.box([x, y + s * 0.36, z], [s, s * 0.8, s * 0.86], rng.choice(PUFFS), r=[t, a, 0.3 - t], collide=False)
    b.box([x + math.cos(a) * s * 0.36, y + s * 0.62, z + math.sin(a) * s * 0.36], [s * 0.72, s * 0.62, s * 0.7],
          rng.choice(PUFFS), r=[0.5 - t, a + 0.8, t], collide=False)
    if s > 1.5 or rng.random() < 0.2:
        b.box([x - math.cos(a) * s * 0.34, y + s * 0.4, z - math.sin(a) * s * 0.3], [s * 0.5, s * 0.44, s * 0.5],
              HULL if rng.random() < 0.4 else rng.choice(PUFFS), r=[t, a + 1.7, 0.4], collide=False)


def _boulder(b: Area, x: float, z: float, y: float, s: float, rng: random.Random) -> None:
    """A piece popped as big as a cart, cover on the ground: a heart, lobes
    all round it and the split hull underneath, square on so it stops
    things exactly where it is."""
    b.box([x, y + s * 0.2, z], [s * 0.74, s * 0.4, s * 0.74], HULL)
    b.box([x, y + s * 0.6, z], [s * 0.92, s * 0.52, s * 0.92], PUFFS[1])
    for k, (dx, dz) in enumerate(((0.42, 0.18), (-0.4, 0.3), (0.12, -0.44), (-0.34, -0.3), (0.05, 0.42))):
        q = s * rng.uniform(0.42, 0.56)
        b.box([x + dx * s, y + s * (0.46 + 0.09 * (k % 3)), z + dz * s], [q, q * 0.9, q], PUFFS[k % 4])
    b.box([x + 0.06 * s, y + s * 0.98, z - 0.04 * s], [s * 0.6, s * 0.36, s * 0.6], PUFFS[3])
    b.box([x - 0.18 * s, y + s * 1.2, z + 0.1 * s], [s * 0.34, s * 0.26, s * 0.34], PUFFS[0])


def _mark(b: Area, x: float, z: float, name: str, use: str, y: float = 0.0) -> None:
    """A landmark; ``y`` says which floor of the place it means."""
    b.landmark(x, z, name, use)
    b.landmarks[-1]["p"][1] = round(y, 2)


# =================================================================== drifts
SIDES: Tuple[Tuple[int, int], ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))
# what a cell can be made of: its colour, and the patterns printed on it
STUFF: Dict[str, Tuple[str, Tuple[str, ...]]] = {
    "pop": (POP, ("popcorn_drift0", "popcorn_drift1", "popcorn_drift2", "popcorn_drift3")),
    "caracorn": (CARACORN, ("popcorn_caracorn0", "popcorn_caracorn1")),
    "kernels": (GOLD, ("popcorn_kernels0", "popcorn_kernels1")),
    "rainbow": (GOLD, ("popcorn_rainbow0", "popcorn_rainbow1")),
}
# and what needs no pattern: a tone for each level, in as few slabs as will do
PLAIN: Dict[str, Tuple[Tuple[str, ...], Dict[str, object]]] = {
    "grass": ((GRASS_HI, GRASS_TOP, GRASS_HI, GRASS), {"studs": True, "material": "grass"}),
    "caramel": ((CARAMEL_HI, "#dc9036", "#e59c40", CARAMEL), {"studs": True, "material": "metal"}),
    "salt": ((SALT, "#ffe4ec", "#eef3fb", WHITE), {"studs": True}),
    "alp": ((PUFFS[1], PUFFS[0], PUFFS[2], PUFFS[0]), {"studs": True}),
}


class Drifts:
    """Ground that is not flat: a level (steps of :data:`LV`) for each cell
    of the six-unit grid, over ``y0``.  Heaps are piled up, streets dug
    through them, buildings shut their footprints out; :meth:`settle` then
    lowers whatever nobody could step up on to, and :meth:`lay` builds it."""

    def __init__(self, y0: float = 0.0) -> None:
        self.y0 = y0
        self.level: Dict[Cell, int] = {}
        self.stuff: Dict[Cell, str] = {}
        self.slack: Dict[Cell, int] = {}
        self.shut: Dict[Cell, Optional[int]] = {}      # a building: its ledge's level, if it has one
        self.dug: Set[Cell] = set()

    @staticmethod
    def cells(area: Rect) -> List[Cell]:
        x0, x1, z0, z1 = area
        return [(i, j) for i in range(int(round(x0 / CELL)), int(round(x1 / CELL)))
                for j in range(int(round(z0 / CELL)), int(round(z1 / CELL)))]

    def bar(self, area: Rect, ledge: Optional[int] = None) -> None:
        """Something else stands here (``ledge``: how many levels high it is,
        if popcorn can be seen over it)."""
        for c in self.cells(area):
            self.shut[c] = ledge

    def heap(self, area: Rect, level, stuff: str = "pop", slack: int = 1, add: bool = False) -> None:
        """Pile a rectangle up to ``level`` -- a number, or a function of a
        cell's middle -- unless it is higher there already."""
        for i, j in self.cells(area):
            lv = level((i + 0.5) * CELL, (j + 0.5) * CELL) if callable(level) else level
            lv = int(math.floor(lv + 1e-6))
            if add:
                lv += self.level.get((i, j), 0)
            if lv > self.level.get((i, j), 0):
                self.level[(i, j)] = lv
                self.stuff[(i, j)] = stuff
                self.slack[(i, j)] = slack

    def flat(self, area: Rect, level: int, stuff: str = "pop") -> None:
        """Exactly this level, whatever was piled there."""
        for c in self.cells(area):
            self.level[c] = level
            self.stuff[c] = stuff
            self.slack[c] = 1

    def clear(self, area: Rect) -> None:
        """Swept: bare ground, with slopes up from it on every side."""
        for c in self.cells(area):
            self.level.pop(c, None)

    def dig(self, area: Rect) -> None:
        """Clear a way through, down to the ground, with clean sides."""
        for c in self.cells(area):
            self.level.pop(c, None)
            self.dug.add(c)

    def settle(self) -> None:
        """Nothing stands more than its slack over the cell next to it (but
        for the sides of what was dug, and buildings)."""
        queue = [c for c, lv in self.level.items() if lv > 0]
        while queue:
            c = queue.pop()
            lv = self.level.get(c, 0)
            if lv <= 0 or c in self.shut:
                continue
            best = lv
            for di, dj in SIDES:
                n = (c[0] + di, c[1] + dj)
                if n in self.shut or n in self.dug:
                    continue
                best = min(best, self.level.get(n, 0) + max(self.slack.get(c, 1), self.slack.get(n, 1)))
            if best < lv:
                self.level[c] = best
                queue += [(c[0] + di, c[1] + dj) for di, dj in SIDES]

    def top(self, x: float, z: float) -> float:
        c = (int(math.floor(x / CELL)), int(math.floor(z / CELL)))
        return self.y0 + LV * (0 if c in self.shut else self.level.get(c, 0))

    def lay(self, b: Area, rng: random.Random, crumbs: float = 0.1) -> None:
        cores: Dict[int, Set[Cell]] = {}
        plain: Dict[Tuple[str, int], Set[Cell]] = {}
        for c in sorted(self.level):
            lv = self.level[c]
            if lv <= 0 or c in self.shut:
                continue
            stuff = self.stuff[c]
            if stuff in PLAIN:
                plain.setdefault((stuff, lv), set()).add(c)
                continue
            low, sides = lv, []
            for di, dj in SIDES:
                n = (c[0] + di, c[1] + dj)
                there = self.shut[n] if n in self.shut else self.level.get(n, 0)
                if there is not None and there < lv:
                    sides.append((di, dj, there))
                    low = min(low, there)
            deep = min(lv, max(2, lv - low + 1))
            x, z = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
            top = self.y0 + lv * LV
            colour, prints = STUFF[stuff]
            _wrap(b.box([x, top - deep * LV / 2.0, z], [CELL, deep * LV, CELL], colour, decal=rng.choice(prints)))
            if lv > deep:
                cores.setdefault(lv - deep, set()).add(c)
            if stuff != "pop":
                continue
            for di, dj, there in sides:
                if rng.random() < crumbs:
                    u = rng.uniform(-2.4, 2.4)
                    _puff(b, x + di * 2.9 + dj * u, top - 0.2, z + dj * 2.9 + di * u, rng.uniform(1.0, 2.1), rng)
                if rng.random() < crumbs * 0.6:
                    u = rng.uniform(-2.4, 2.4)
                    _puff(b, x + di * 3.9 + dj * u, self.y0 + there * LV - 0.1, z + dj * 3.9 + di * u,
                          rng.uniform(0.8, 1.7), rng)
        for lv, cells in sorted(cores.items()):
            for r in _merge(cells):
                slab(b, r, self.y0 + lv * LV, lv * LV, POP)
        for (stuff, lv), cells in sorted(plain.items()):
            tones, how = PLAIN[stuff]
            for r in _merge(cells):
                slab(b, r, self.y0 + lv * LV, lv * LV, tones[lv % 4], **how)


def _merge(cells: Set[Cell]) -> List[Rect]:
    """A set of cells as few rectangles."""
    left = set(cells)
    out: List[Rect] = []
    while left:
        i, j = min(left)
        w = 1
        while (i + w, j) in left:
            w += 1
        d = 1
        while all((i + k, j + d) in left for k in range(w)):
            d += 1
        for k in range(w):
            for m in range(d):
                left.discard((i + k, j + m))
        out.append((i * CELL, (i + w) * CELL, j * CELL, (j + d) * CELL))
    return out


def _roll(x: float, z: float, seed: float = 0.0) -> float:
    """Slow waves, -1..1: how the wind left it."""
    return (math.sin(x * 0.061 + seed) * 0.45 + math.sin(z * 0.053 + seed * 1.7 + 1.0) * 0.35 +
            math.sin((x + z) * 0.037 + seed * 2.3) * 0.3 + math.sin((x - z) * 0.083 + seed) * 0.2)


# =================================================================== the lot
def build(b: Area) -> None:
    rng = random.Random(0xC0B5)
    b.extra.update({"weather": "motes", "accent": "#ffc93a"})      # (the popcorn that falls is a rig)
    s = Surfaces(b)
    d = Drifts()
    _ground(b, s)
    _galleries(b, rng)
    # the company town
    _station(b, s, d, rng)
    _bijou(b, s, d, rng)
    _dentist(b, s, d)
    _museum(b, s, d)
    _hotel(b, s, d, rng)
    _diner(b, s, d)
    _street(b, s, d, rng)
    _crescent(b, s, d, rng)
    # the works, and what came out of it
    _rim(d)
    _mountain(b, d, rng)
    _works(b, s, d, rng)
    _parade(b, s, rng)
    _railway(b, s, d, rng)
    # what the company owns round about
    _silos(b, s, d, rng)
    _depot(b, s, d, rng)
    _ball_park(b, s, d, rng)
    _salt_works(b, s, d, rng)
    _orchard(b, s, d, rng)
    _farm(b, s, d, rng)
    _mill(b, s, d, rng)
    d.settle()
    d.lay(b, rng, 0.08)
    _litter(b, d, rng)
    _orchard_trees(b, d, rng)
    _dressing(b, s, d, rng)
    _edge(b, rng)
    _spawns(b, d)
    _rigs(b, d)
    _cameras(b)


# =================================================================== ground
def _ground(b: Area, s: Surfaces) -> None:
    """Turf over soil out to under the edge of the world, with the stairs down
    to the galleries and the sunken ball park cut out of it."""
    h = b.half + b.margin
    holes = list(HOLES) + [PARK]
    pieces = carve(rect(-h, h, -h, h), holes)
    plate(b, pieces, 0.0, 0.6, GRASS, studs=True, material="grass")
    plate(b, pieces, -0.6, 5.4, SOIL)
    for r in holes:
        s.reserve(r)


# ================================================================ galleries
def _galleries(b: Area, rng: random.Random) -> None:
    """The kernel galleries, nineteen down and twelve high: a tiled hall under
    the length of Main Street with a river of corn beside the walkway, the
    sorting room under the parade ground, and branches to the silos, the fire
    station, the farm, the museum's vault and the salt mine."""
    floors: List[Rect] = []
    runs = ((G_HUB, "x"), (G_MAIN, "z"), (G_SILO, "x"), (G_FIRE, "x"), (G_CORN, "x"), (G_WEST, "x"),
            (G_VAULT, "z"), (G_SALT, "z"))
    for r, axis in runs:
        for x0, x1, z0, z1 in carve(r, floors):
            # laid in bays of two tiles, twelve long
            lo, hi = (x0, x1) if axis == "x" else (z0, z1)
            k0, k1 = int(math.floor(lo / 12.0)), int(math.ceil(hi / 12.0))
            for k in range(k0, k1):
                a, c = max(lo, k * 12.0), min(hi, (k + 1) * 12.0)
                piece = rect(a, c, z0, z1) if axis == "x" else rect(x0, x1, a, c)
                slab(b, piece, UY, 2.0, SALT if r is G_SALT else (PAVING if k % 2 else PAVING_HI), studs=True)
            slab(b, rect(x0, x1, z0, z1), -6.0, 0.6, SALT_PINK if r is G_SALT else CREAM)
        floors.append(r)
    yb, yt = UY - 2.0, -6.0

    def run(axis: str, at: float, lo: float, hi: float, gaps=(), colour: str = TILE, dado: str = CHERRY,
            inward: float = 1.0) -> None:
        """A gallery wall two thick, its inner face at ``at``; ``inward`` is
        the way into the gallery.  Tiles, a painted dado, a gold rail."""
        for a, c in _spans(lo, hi, gaps):
            for y0, y1, col, t in ((yb, UY + 3.4, dado, 2.0), (UY + 3.4, UY + 3.9, GOLD, 2.0), (UY + 3.9, yt, colour, 2.0)):
                ctr = at - inward * t / 2.0
                if axis == "z":
                    b.box([ctr, (y0 + y1) / 2.0, (a + c) / 2.0], [t, y1 - y0, c - a], col)
                else:
                    b.box([(a + c) / 2.0, (y0 + y1) / 2.0, ctr], [c - a, y1 - y0, t], col)

    # the main gallery, end to end under the street
    run("z", -12.0, -132.0, 156.0, [(-132.0, -114.0), (52.0, 98.0), (132.0, 150.0)], inward=1.0)
    run("z", 12.0, -132.0, 156.0, [(-132.0, -114.0), (-108.0, -96.0), (52.0, 98.0), (128.0, 138.0)], inward=-1.0)
    run("x", 156.0, -14.0, 14.0, inward=-1.0)
    run("x", -132.0, -12.0, 12.0, inward=1.0)
    # the sorting room
    run("z", -30.0, 52.0, 98.0, inward=1.0, dado=GOLD_DARK)
    run("z", 30.0, 52.0, 98.0, inward=-1.0, dado=GOLD_DARK)
    for zz, way in ((54.0, 1.0), (96.0, -1.0)):
        run("x", zz, -30.0, -12.0, inward=way, dado=GOLD_DARK)
        run("x", zz, 12.0, 30.0, inward=way, dado=GOLD_DARK)
    # the branch to the silos
    run("x", 150.0, -210.0, -14.0, inward=-1.0, dado=PLUM)
    run("x", 132.0, -210.0, -14.0, inward=1.0, dado=PLUM)
    run("z", -210.0, 130.0, 152.0, [(135.0, 145.0)], inward=1.0, dado=PLUM)
    # to the fire station
    run("x", -96.0, 14.0, 62.0, inward=-1.0)
    run("x", -108.0, 14.0, 62.0, inward=1.0)
    run("z", 62.0, -110.0, -94.0, [(-106.0, -98.0)], inward=-1.0)
    # to the farm
    run("x", -114.0, 14.0, 150.0, inward=-1.0, dado=CORN)
    run("x", -132.0, 12.0, 150.0, inward=1.0, dado=CORN)
    run("z", 150.0, -134.0, -112.0, [(-128.0, -118.0)], inward=-1.0, dado=CORN)
    # to the salt mine, and the museum's vault off it
    run("x", -114.0, -136.0, -14.0, inward=-1.0, dado=SKYBLUE)
    run("x", -132.0, -136.0, -12.0, [(-90.0, -66.0)], inward=1.0, dado=SKYBLUE)
    run("z", -90.0, -158.0, -134.0, inward=1.0, colour=GOLD, dado=INK)
    run("z", -66.0, -158.0, -134.0, [(-152.0, -144.0)], inward=-1.0, colour=GOLD, dado=INK)
    run("x", -156.0, -90.0, -66.0, inward=1.0, colour=GOLD, dado=INK)
    run("z", -174.0, -152.0, -100.0, inward=1.0, colour=SALT, dado=SALT_PINK)
    run("z", -138.0, -152.0, -100.0, [(-132.0, -114.0)], inward=-1.0, colour=SALT, dado=SALT_PINK)
    run("x", -102.0, -174.0, -138.0, inward=-1.0, colour=SALT, dado=SALT_PINK)
    run("x", -150.0, -174.0, -138.0, [(-172.0, -162.0)], inward=1.0, colour=SALT, dado=SALT_PINK)

    # the stairs, each down a shaft of its own
    flight(b, "x", 52.0, 12.0, 128.0, 138.0, WF, UY, CREAM_DARK, fill=yb, rise=LV, lights=WARM)
    flight(b, "x", -240.0, -210.0, 135.0, 145.0, 0.0, UY, CREAM_DARK, fill=yb, rise=LV, lights=WARM)
    flight(b, "x", 92.0, 62.0, -106.0, -98.0, F0, UY, CREAM_DARK, fill=yb, rise=LV, lights=WARM)
    flight(b, "x", 180.0, 150.0, -128.0, -118.0, 0.0, UY, CREAM_DARK, fill=yb, rise=LV, lights=WARM)
    flight(b, "x", -36.0, -66.0, -152.0, -144.0, F0, UY, CREAM_DARK, fill=yb, rise=LV, lights=WARM)
    flight(b, "z", -180.0, -150.0, -172.0, -162.0, 0.0, UY, CREAM_DARK, fill=yb, rise=LV, lights=WARM)

    def shaft(axis: str, near: float, far: float, lo: float, hi: float) -> None:
        a, c = min(near, far), max(near, far)
        for edge in (lo - 1.0, hi + 1.0):
            if axis == "x":
                b.box([(a + c) / 2.0, (yb + yt) / 2.0, edge], [c - a, yt - yb, 2.0], TILE)
            else:
                b.box([edge, (yb + yt) / 2.0, (a + c) / 2.0], [2.0, yt - yb, c - a], TILE)
    shaft("x", 14.0, 52.0, 128.0, 138.0)
    shaft("x", -240.0, -212.0, 135.0, 145.0)
    shaft("x", 64.0, 92.0, -106.0, -98.0)
    shaft("x", 152.0, 180.0, -128.0, -118.0)
    shaft("x", -64.0, -36.0, -152.0, -144.0)
    shaft("z", -180.0, -152.0, -172.0, -162.0)

    # the ribs: a pair of piers and a beam every so often, a tube along the
    # ceiling between them
    def rib(axis: str, at: float, lo: float, hi: float, c1: str, c2: str) -> None:
        def put(u: float, y: float, w: float, h: float, col: str, deep: float = 1.6, **kw) -> None:
            if axis == "z":
                b.box([u, y, at], [w, h, deep], col, **kw)
            else:
                b.box([at, y, u], [deep, h, w], col, **kw)
        for e, way in ((lo, 1.0), (hi, -1.0)):
            put(e + way * 0.5, (UY + UC - 1.2) / 2.0, 1.0, UC - 1.2 - UY, c1)
            put(e + way * 0.65, UY + 0.5, 1.3, 1.0, c2, deep=1.9)
        put((lo + hi) / 2.0, UC - 0.6, hi - lo, 1.2, c1)
        put((lo + hi) / 2.0, UC - 1.3, hi - lo - 3.0, 0.24, WARM, material="neon", collide=False)
    for z in (-90.0, -66.0, -42.0, -18.0, 6.0, 30.0, 114.0):
        rib("z", z, -12.0, 12.0, CHERRY, GOLD)
    for x in (-186.0, -156.0, -126.0, -96.0, -66.0, -36.0):
        rib("x", x, 132.0, 150.0, RAINBOW[int((x + 186.0) // 30.0) % 6], CREAM)
    for x in (36.0, 60.0, 84.0, 108.0, 132.0):
        rib("x", x, -132.0, -114.0, CORN_DARK, GOLD)
    for x in (-120.0, -102.0, -54.0, -30.0):
        rib("x", x, -132.0, -114.0, SKYBLUE, WHITE)
    rib("x", 36.0, -108.0, -96.0, CHERRY, GOLD)
    for x, z, length, axis in ((3.0, -42.0, 150.0, "z"), (3.0, 124.0, 36.0, "z"), (-110.0, 137.0, 180.0, "x"),
                               (80.0, -119.0, 120.0, "x"), (-75.0, -127.0, 108.0, "x"), (40.0, -102.0, 40.0, "x"),
                               (-78.0, -146.0, 14.0, "z")):
        strip_light(b, x, z, UC, length, axis, WARM, 1.4)

    # the rivers: a trough with a kerb, heaped with corn; what flows is a rig
    def river(axis: str, lo: float, hi: float, near: float, far: float, kerb_c: str, stuff: str) -> None:
        """Between ``near`` (the wall) and ``far`` (the kerb's outer edge)."""
        way = 1.0 if far > near else -1.0
        inner = far - way * 0.8
        n = max(1, int(round((hi - lo) / 6.0)))
        prints = STUFF[stuff][1]
        for k in range(n):
            a, c = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            mid, w = (near + inner) / 2.0, abs(inner - near)
            if axis == "z":
                _wrap(b.box([mid, UY + 0.6, (a + c) / 2.0], [w, 1.2, c - a], GOLD, decal=prints[k % len(prints)]))
            else:
                _wrap(b.box([(a + c) / 2.0, UY + 0.6, mid], [c - a, 1.2, w], GOLD, decal=prints[k % len(prints)]))
        kc = far - way * 0.4
        if axis == "z":
            b.box([kc, UY + 0.9, (lo + hi) / 2.0], [0.8, 1.8, hi - lo], kerb_c)
        else:
            b.box([(lo + hi) / 2.0, UY + 0.9, kc], [hi - lo, 1.8, 0.8], kerb_c)
    river("z", -108.0, 52.0, -12.0, -4.6, GOLD_DARK, "kernels")
    river("z", 98.0, 128.0, -12.0, -4.6, GOLD_DARK, "kernels")
    river("x", -204.0, -16.0, 150.0, 143.0, GOLD_DARK, "rainbow")
    river("x", 16.0, 138.0, -132.0, -125.0, GOLD_DARK, "kernels")
    # where they end: a hopper with its pipe going up, and the screw that lifts it
    for (x, z, w, dd) in ((-8.3, -111.0, 7.4, 6.0), (-8.3, 131.0 - 1.5, 7.4, 3.0), (-14.0 - 0.0, 146.5, 4.0, 7.0),
                          (141.0, -128.5, 6.0, 7.0), (13.9, -128.5, 3.8, 7.0), (-207.0, 146.5, 6.0, 7.0)):
        b.box([x, UY + 1.4, z], [w, 2.8, dd], COPPER, material="metal")
        b.box([x, UY + 3.0, z], [w + 0.5, 0.4, dd + 0.5], COPPER_DARK, material="metal")
        b.cyl([x, (UY + 3.2 + UC) / 2.0, z], [2.2, UC - UY - 3.2, 2.2], COPPER, material="metal")

    # the sorting room: the great drum's bed in the middle (the drum is a rig)
    # and a bin of each colour round the walls
    b.box([0.0, UY + 0.5, 75.0], [16.0, 1.0, 16.0], GOLD_DARK, studs=True)
    b.box([0.0, UY + 1.3, 75.0], [12.0, 0.6, 12.0], CHERRY, studs=True)
    for k, (x, z) in enumerate(((-26.5, 60.0), (-26.5, 75.0), (-26.5, 90.0), (26.5, 60.0), (26.5, 75.0), (26.5, 90.0))):
        b.box([x, UY + 1.6, z], [6.6, 3.2, 9.0], RAINBOW[k])
        _wrap(b.box([x, UY + 3.4, z], [5.6, 0.5, 8.0], RAINBOW[k], decal="popcorn_grain"))
        out = 1.0 if x < 0 else -1.0
        wall_sign(b, x + out * 3.65, UY + 1.7, z, 5.0, 1.6,
                  sign_decal(("RED", "ORANGE", "YELLOW", "GREEN", "BLUE", "VIOLET")[k], WHITE, INK, 3.1),
                  "x+" if x < 0 else "x-", WHITE)
        b.cyl([x, (UY + 3.6 + UC) / 2.0, z], [2.6, UC - UY - 3.6, 2.6], COPPER, material="metal")
    strip_light(b, 0.0, 60.0, UC, 52.0, "x", WARM, 1.6)
    strip_light(b, 0.0, 90.0, UC, 52.0, "x", WARM, 1.6)
    supply_ammo(b, 18.0, UY, 91.5, "z-")

    # the vault under the museum: the Colonel's reserve
    for (x, z, h) in ((-86.0, -152.0, 3.0), (-83.0, -152.6, 4.2), (-86.6, -148.6, 2.4), (-86.4, -139.0, 3.4),
                      (-86.4, -142.4, 2.2)):
        _wrap(b.box([x, UY + h / 2.0, z], [3.4, h, 3.4], BUTTER, decal="popcorn_grain"))
    b.box([-78.0, UY + 1.0, -152.4], [8.0, 2.0, 5.0], INK)
    b.box([-78.0, UY + 2.4, -152.4], [5.0, 0.8, 3.0], CHERRY)
    _wrap(b.box([-78.0, UY + 3.8, -152.4], [2.6, 2.0, 2.0], GOLD, material="metal", decal="popcorn_grain"))
    wall_sign(b, -78.0, UY + 8.0, -155.6, 14.0, 2.4, sign_decal("THE COLONEL'S RESERVE", INK, BUTTER, 5.8), "z+", INK)
    supply_med(b, -70.0, UY, -154.4, "z+")
    # the great round door, swung open against the wall
    b.cyl([-67.0, UY + 5.0, -139.0], [9.0, 1.4, 9.0], STEEL, material="metal", r=[0.0, 0.0, math.pi / 2.0])
    b.cyl([-67.9, UY + 5.0, -139.0], [4.6, 0.8, 4.6], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0])
    b.box([-67.2, UY + 5.0, -139.0], [1.6, 7.0, 7.0], STEEL, alpha=0.0)

    # the salt mine: crystals growing out of the floor and the roof, lit from
    # inside, and the miners' cart
    for k, (x, z, h, w) in enumerate(((-169.0, -106.0, 7.0, 3.4), (-164.0, -104.6, 4.4, 2.6), (-143.0, -106.0, 6.0, 3.2),
                                      (-170.6, -112.0, 4.0, 2.4), (-142.0, -146.0, 7.4, 3.6), (-147.0, -147.0, 4.0, 2.6),
                                      (-141.6, -140.0, 3.4, 2.2), (-171.0, -140.0, 5.6, 3.0), (-156.0, -126.0, 5.0, 3.0),
                                      (-153.6, -128.4, 3.0, 2.2))):
        c = ("#ffb8d0", "#bfe8ff", "#ffffff")[k % 3]
        b.box([x, UY + h / 2.0, z], [w, h, w], c, material="glass", alpha=0.8)
        b.box([x + 0.4, UY + h + 0.5, z - 0.3], [w * 0.6, 1.0, w * 0.6], c, material="glass", alpha=0.8)
        b.box([x, UY + 0.4 + 0.04 * k, z], [w + 1.2, 0.8 + 0.08 * k, w + 1.2], SALT)
        b.cone([x + 3.0, UC - h * 0.3, z + 2.0], [w * 0.8, h * 0.6, w * 0.8], c, r=[math.pi, 0.0, 0.0], collide=False)
    for (x, z) in ((-166.0, -126.0), (-146.0, -120.0)):
        strip_light(b, x, z, UC, 20.0, "z", "#ffd0e0", 2.0)
    b.box([-160.0, UY + 1.9, -138.0], [4.0, 2.2, 6.0], COPPER_DARK, material="metal")
    b.box([-160.0, UY + 3.3, -138.0], [3.2, 0.6, 5.2], SALT)
    for sx in (-1.0, 1.0):
        b.box([-160.0 + sx * 1.5, UY + 0.4, -136.0], [0.4, 0.3, 24.0], STEEL_DARK, material="metal")
        for sz in (-1.8, 1.8):
            b.cyl([-160.0 + sx * 1.5, UY + 0.9, -138.0 + sz], [1.6, 0.5, 1.6], STEEL_DARK, r=[0.0, 0.0, math.pi / 2.0],
                  collide=False)
    supply_ammo(b, -145.0, UY, -110.5, "z-")

    # the way: signs hung under the beams, murals on the tiles
    for (x, z, text, facing) in ((3.0, -91.0, "MAIN STREET", "z-"), (3.0, 29.0, "SORTING ROOM", "z-"),
                                 (3.0, 113.0, "THE WORKS", "z-"), (3.0, 115.0, "PARADE GROUND", "z+"),
                                 (3.0, 7.0, "FIRE STATION", "z+"), (3.0, -89.0, "SALT MINE & FARM", "z+")):
        wall_sign(b, x, UC - 2.0, z + (0.45 if facing == "z+" else -0.45), 12.0, 1.6,
                  sign_decal(text, CHERRY, CREAM, 7.5), facing, CHERRY)
    for (x, z, facing, k) in ((11.65, -54.0, "x-", 0), (11.65, -30.0, "x-", 1), (11.65, 18.0, "x-", 2),
                              (11.65, -6.0, "x-", 3)):
        b.box([x, UY + 7.6, z], [0.7, 6.4, 12.0], GOLD)
        b.box([x - 0.5, UY + 7.6, z], [11.0, 5.6, 0.3], WHITE, r=[0.0, SIDE_TURN[facing], 0.0], decal="popcorn_mural%d" % k)
    for (z, k) in ((-54.0, 2), (18.0, 0)):
        b.box([-11.65, UY + 8.0, z], [0.7, 5.6, 10.6], GOLD)
        b.box([-11.15, UY + 8.0, z], [9.6, 4.8, 0.3], WHITE, r=[0.0, SIDE_TURN["x+"], 0.0], decal="popcorn_mural%d" % k)
    for (x, k) in ((60.0 + 12.0, 1), (120.0, 3)):
        b.box([x, UY + 8.0, -114.35], [10.6, 5.6, 0.7], GOLD)
        b.box([x, UY + 8.0, -114.85], [9.6, 4.8, 0.3], WHITE, r=[0.0, math.pi, 0.0], decal="popcorn_mural%d" % k)
    for (x, k) in ((-141.0, 0), (-81.0, 2)):
        b.box([x, UY + 8.0, 132.35], [10.6, 5.6, 0.7], GOLD)
        b.box([x, UY + 8.0, 132.85], [9.6, 4.8, 0.3], WHITE, decal="popcorn_mural%d" % k)


# ================================================== the buildings: the kit
def _storey(b: Area, area: Rect, y0: float, y1: float, colour: str, doors=None, windows=None,
            frame: str = CREAM, arch: bool = False, box: str = "", bars: int = 1, t: float = 2.0,
            bare: Sequence[str] = ()) -> None:
    """One storey's four walls.  ``doors``: side -> [(from, to, head)], open
    from the floor up; ``windows``: side -> [(from, to, sill, lintel)],
    glazed, with a frame round each outside."""
    doors, windows = doors or {}, windows or {}
    x0, x1, z0, z1 = area
    for side in ("x-", "x+", "z-", "z+"):
        holes = [(a, c, y0 - 1.0, h) for a, c, h in doors.get(side, ())]
        holes += [(a, c, y2, y3) for a, c, y2, y3 in windows.get(side, ())]
        at = {"x-": x0 + t / 2.0, "x+": x1 - t / 2.0, "z-": z0 + t / 2.0, "z+": z1 - t / 2.0}[side]
        lo, hi = (z0, z1) if side[0] == "x" else (x0 + t, x1 - t)
        holed_wall(b, "z" if side[0] == "x" else "x", at, t, lo, hi, y0, y1, colour, holes, glass=True)
        if side in bare:                                  # another building stands against it
            continue
        for a, c, y2, y3 in windows.get(side, ()):
            _window(b, area, side, (a + c) / 2.0, c - a, y2, y3, frame, bars, arch, box)
        for a, c, h in doors.get(side, ()):
            face, _l, _h = _face(area, side)
            if h >= y1 - 0.2:
                continue
            for u in (a - 0.5, c + 0.5):
                _on(b, side, face, u, (y0 + h) / 2.0, 1.0, h - y0, 0.4, frame)
            _on(b, side, face, (a + c) / 2.0, h + 0.5, c - a + 2.4, 1.0, 0.62, frame)


def _floor(b: Area, area: Rect, top: float, thick: float, colour: str, holes: Sequence[Rect] = (),
           studs: bool = True, **kw) -> None:
    plate(b, carve(area, list(holes)), top, thick, colour, studs=studs, **kw)


def _inside(area: Rect, t: float = 2.0) -> Rect:
    return rect(area[0] + t, area[1] - t, area[2] + t, area[3] - t)


def _sills(b: Area, area: Rect, doors, y: float, colour: str, t: float = 2.0) -> None:
    """The floor carried out through each doorway of a ground storey."""
    x0, x1, z0, z1 = area
    for side, spans in doors.items():
        for a, c, _h in spans:
            r = {"x-": rect(x0, x0 + t, a, c), "x+": rect(x1 - t, x1, a, c),
                 "z-": rect(a, c, z0, z0 + t), "z+": rect(a, c, z1 - t, z1)}[side]
            slab(b, r, y, 0.4, colour)


def _parapet(b: Area, area: Rect, y: float, h: float, colour: str, gaps=None, cap: str = "", t: float = 1.2) -> None:
    gaps = gaps or {}
    room_walls(b, area, t, y, y + h, colour, doors={k: [(a, c, y + h) for a, c in v] for k, v in gaps.items()})
    if cap:
        x0, x1, z0, z1 = area
        room_walls(b, rect(x0 - 0.3, x1 + 0.3, z0 - 0.3, z1 + 0.3), t + 0.6, y + h, y + h + 0.4, cap,
                   doors={k: [(a, c, y + h + 0.4) for a, c in v] for k, v in gaps.items()})


def _table(b: Area, x: float, z: float, y: float, w: float, d: float, h: float, top: str, leg: str = WOOD_DARK,
           cloth: str = "") -> None:
    b.box([x, y + h - 0.2, z], [w, 0.4, d], top)
    for dx in (-1.0, 1.0):
        for dz in (-1.0, 1.0):
            b.box([x + dx * (w / 2.0 - 0.4), y + (h - 0.4) / 2.0, z + dz * (d / 2.0 - 0.4)], [0.5, h - 0.4, 0.5], leg)
    if cloth:
        b.box([x, y + h + 0.04, z], [w * 0.5, 0.08, d + 0.2], cloth, collide=False)


def _chair(b: Area, x: float, z: float, y: float, facing: str, colour: str, h: float = 1.5) -> None:
    dx, dz = SIDE_OUT[facing]
    b.box([x, y + h / 2.0, z], [1.7, h, 1.7], colour)
    b.box([x - dx * 0.75, y + h + 0.9, z - dz * 0.75],
          [0.3 if dx else 1.7, 1.8, 0.3 if dz else 1.7], colour)


def _stool(b: Area, x: float, z: float, y: float, colour: str) -> None:
    b.cyl([x, y + 1.0, z], [0.6, 2.0, 0.6], STEEL, material="metal")
    b.cyl([x, y + 2.2, z], [2.2, 0.5, 2.2], colour)


def _bed(b: Area, x: float, z: float, y: float, head: str, quilt: str) -> None:
    """A made bed, its head toward ``head``."""
    dx, dz = SIDE_OUT[head]
    w, d = (7.0, 4.0) if dx else (4.0, 7.0)
    b.box([x, y + 0.8, z], [w, 1.6, d], WOOD)
    b.box([x - dx * 0.8, y + 1.85, z - dz * 0.8], [w - (1.8 if dx else 0.2), 0.5, d - (1.8 if dz else 0.2)], quilt)
    b.box([x + dx * 2.7, y + 1.8, z + dz * 2.7], [1.6 if dx else 3.2, 0.5, 1.6 if dz else 3.2], WHITE)
    b.box([x + dx * 3.7, y + 1.9, z + dz * 3.7], [0.4 if dx else 4.4, 3.8, 0.4 if dz else 4.4], WOOD_DARK)


def _sofa(b: Area, x: float, z: float, y: float, facing: str, colour: str, w: float = 8.0) -> None:
    dx, dz = SIDE_OUT[facing]
    b.box([x, y + 0.8, z], [2.8 if dx else w, 1.6, 2.8 if dz else w], colour)
    b.box([x - dx * 1.2, y + 2.5, z - dz * 1.2], [0.8 if dx else w, 1.9, 0.8 if dz else w], colour)
    for s in (-1.0, 1.0):
        b.box([x + (0.0 if dx else s * (w / 2.0 + 0.4)), y + 1.2, z + (0.0 if dz else s * (w / 2.0 + 0.4))],
              [2.8 if dx else 0.8, 2.4, 2.8 if dz else 0.8], colour)


def _shelf(b: Area, x: float, z: float, y: float, facing: str, w: float, h: float, colours: Sequence[str],
           rng: random.Random, case: str = WOOD_DARK) -> None:
    """A case of shelves against a wall, its things out along ``facing``."""
    dx, dz = SIDE_OUT[facing]
    b.box([x, y + h / 2.0, z], [1.8 if dx else w, h, 1.8 if dz else w], case)
    rows = max(2, int(h // 2.4))
    for r in range(rows):
        yy = y + 0.5 + r * (h - 0.6) / rows
        u = -w / 2.0 + 0.5
        while u < w / 2.0 - 0.9:
            bw = rng.uniform(0.7, 1.5)
            bh = rng.uniform(0.9, min(1.9, (h - 0.6) / rows - 0.3))
            if u + bw > w / 2.0 - 0.3:
                break
            c = u + bw / 2.0
            b.box([x + dx * 1.05 + (0.0 if dx else c), yy + bh / 2.0, z + dz * 1.05 + (0.0 if dz else c)],
                  [0.5 if dx else bw, bh, 0.5 if dz else bw], rng.choice(colours))
            u += bw + rng.uniform(0.05, 0.4)


def _carton(b: Area, x: float, z: float, y: float, s: float, turn: float = 0.0) -> None:
    """A case of Colonel Kernel, his face on the side."""
    _wrap(b.box([x, y + s / 2.0, z], [s, s, s], "#d8a868", decal="popcorn_carton", r=[0.0, turn, 0.0]))


def _bucket(b: Area, x: float, z: float, y: float, s: float, rng: random.Random) -> None:
    """A striped bucket of the stuff, solid, as big as you like."""
    _wrap(b.box([x, y + s * 0.5, z], [s * 0.86, s, s * 0.86], CREAM, decal="popcorn_stripes"))
    b.box([x, y + s * 0.96, z], [s * 0.96, s * 0.1, s * 0.96], CHERRY)
    for dx, dz, h in ((-0.2, -0.16, 0.2), (0.2, 0.12, 0.28), (0.02, 0.2, 0.18), (0.14, -0.22, 0.16)):
        b.box([x + dx * s, y + s + s * h / 2.0, z + dz * s], [s * 0.42, s * h, s * 0.42], rng.choice(PUFFS))


def _lamp(b: Area, x: float, z: float, y: float = 0.0, h: float = 13.0) -> None:
    """The company's street lamps: a gilt post with a little lit box of
    popcorn on top."""
    b.cyl([x, y + h / 2.0, z], [0.9, h, 0.9], GOLD_DARK, material="metal")
    b.box([x, y + 0.5, z], [2.2, 1.0, 2.2], CHERRY_DARK)
    b.box([x, y + h + 0.2, z], [1.6, 0.4, 1.6], GOLD, material="metal")
    _wrap(b.box([x, y + h + 1.6, z], [2.4, 2.4, 2.4], CREAM, decal="popcorn_stripes", material="neon"))
    b.box([x, y + h + 3.1, z], [2.2, 0.6, 2.2], PUFFS[0])
    b.box([x + 0.3, y + h + 3.7, z - 0.2], [1.2, 0.6, 1.2], PUFFS[1])


def _plank(b: Area, area: Rect, top: float, along: str, colour: str = BOARD) -> None:
    """Scaffold boards laid from one side to the other: three to a bridge,
    battens across, tied down at the ends."""
    x0, x1, z0, z1 = area
    for k in range(3):
        f0, f1 = k / 3.0, (k + 1) / 3.0
        if along == "x":
            r = rect(x0, x1, z0 + (z1 - z0) * f0, z0 + (z1 - z0) * f1)
        else:
            r = rect(x0 + (x1 - x0) * f0, x0 + (x1 - x0) * f1, z0, z1)
        slab(b, r, top, 0.4, BOARD_DARK if k == 1 else colour)
    n = max(2, int(((x1 - x0) if along == "x" else (z1 - z0)) // 5.0))
    for k in range(n):
        u = (k + 0.5) / n
        if along == "x":
            b.box([x0 + (x1 - x0) * u, top - 0.55, (z0 + z1) / 2.0], [0.8, 0.3, z1 - z0 - 0.4], WOOD_DARK)
        else:
            b.box([(x0 + x1) / 2.0, top - 0.55, z0 + (z1 - z0) * u], [x1 - x0 - 0.4, 0.3, 0.8], WOOD_DARK)


def _rail(b: Area, axis: str, at: float, lo: float, hi: float, y: float, colour: str, h: float = 3.2,
          every: float = 9.0, t: float = 0.5, bar: str = "") -> None:
    """A railing: posts, a top bar and a middle one, all of it solid."""
    n = max(1, int(round((hi - lo) / every)))
    for k in range(n + 1):
        u = lo + (hi - lo) * k / n
        u = min(max(u, lo + t / 2.0), hi - t / 2.0)
        b.box([at, y + h / 2.0, u] if axis == "z" else [u, y + h / 2.0, at], [t, h, t], colour)
    for yy in (y + h - 0.2, y + h * 0.5):
        size = [t * 0.7, 0.4, hi - lo - 0.1] if axis == "z" else [hi - lo - 0.1, 0.4, t * 0.7]
        b.box([at, yy, (lo + hi) / 2.0] if axis == "z" else [(lo + hi) / 2.0, yy, at], size, bar or colour)


def _stairhead(b: Area, hole: Rect, way: str, sign: str, rng: random.Random, y: float = 0.0,
               colour: str = CHERRY, ink: str = CREAM) -> None:
    """The way down to the galleries: a kiosk like a popcorn cart over the
    stair, open at the end you go in by (``way`` is that side of it)."""
    x0, x1, z0, z1 = hole
    box = rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0)
    sides = [sd for sd in ("x-", "x+", "z-", "z+") if sd != way]
    room_walls(b, box, 1.0, y, y + 3.2, colour, sides=sides)
    bx0, bx1, bz0, bz1 = box
    along_x = way[0] == "x"
    for (px, pz) in ((bx0 + 0.5, bz0 + 0.5), (bx1 - 0.5, bz0 + 0.5), (bx0 + 0.5, bz1 - 0.5), (bx1 - 0.5, bz1 - 0.5)):
        near = (way == "x-" and px < x0) or (way == "x+" and px > x1) or (way == "z-" and pz < z0) or \
            (way == "z+" and pz > z1)
        lift = 0.0 if near else 3.2
        b.box([px, y + lift + (10.0 - lift) / 2.0, pz], [1.3, 10.0 - lift, 1.3], CREAM)
    n = 6
    for k in range(n):
        if along_x:
            r = rect(bx0 - 0.8 + (bx1 - bx0 + 1.6) * k / n, bx0 - 0.8 + (bx1 - bx0 + 1.6) * (k + 1) / n, bz0 - 0.8, bz1 + 0.8)
        else:
            r = rect(bx0 - 0.8, bx1 + 0.8, bz0 - 0.8 + (bz1 - bz0 + 1.6) * k / n, bz0 - 0.8 + (bz1 - bz0 + 1.6) * (k + 1) / n)
        slab(b, r, y + 10.8, 0.8, CHERRY if k % 2 else CREAM)
    for k in range(7):
        _puff(b, rng.uniform(bx0 + 1.0, bx1 - 1.0), y + 10.7, rng.uniform(bz0 + 1.0, bz1 - 1.0), rng.uniform(1.8, 3.2), rng)
    at = {"x-": bx0 - 0.8, "x+": bx1 + 0.8, "z-": bz0 - 0.8, "z+": bz1 + 0.8}[way]
    mid = (bz0 + bz1) / 2.0 if along_x else (bx0 + bx1) / 2.0
    span = (bz1 - bz0) if along_x else (bx1 - bx0)
    out = SIDE_OUT[way]
    if along_x:
        wall_sign(b, at + out[0] * 0.35, y + 11.2, mid, span, 2.2, sign_decal(sign, colour, ink, span / 2.2), way, colour)
    else:
        wall_sign(b, mid, y + 11.2, at + out[1] * 0.35, span, 2.2, sign_decal(sign, colour, ink, span / 2.2), way, colour)


# ============================================================ fire station
def _station(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The safe room.  The engine bay with the pumper in it, the watch room
    behind, the dormitory over it (two poles down, a stair up, and its
    windows level with the drift outside), the roof, and the hose tower's
    lookout with the bell."""
    x0, x1, z0, z1 = STATION
    s.reserve(STATION)
    d.bar(STATION)
    brick, dark = "#d0402e", "#a83022"
    doors = {"x-": [(-94.0, -80.0, 9.0), (-76.0, -62.0, 9.0)], "z+": [(50.0, 58.0, 8.8)], "z-": [(50.0, 58.0, 8.8)],
             "x+": [(-84.0, -76.0, 8.8)]}
    _storey(b, STATION, 0.0, 10.0, brick, doors,
            {"z+": [(32.0, 42.0, 3.6, 8.0)], "z-": [(32.0, 42.0, 3.6, 8.0)], "x+": [(-70.0, -60.0, 3.6, 8.0)]}, CREAM)
    up = {"x-": [(-58.0, -50.0, 18.6), (-106.0, -98.0, 18.6)]}
    _storey(b, STATION, 10.0, 20.4, brick, up,
            {"x-": [(-92.0, -82.0, 13.6, 18.4), (-74.0, -64.0, 13.6, 18.4)],
             "z+": [(34.0, 44.0, 13.6, 18.4), (58.0, 68.0, 13.6, 18.4), (82.0, 92.0, 13.6, 18.4)],
             "z-": [(34.0, 44.0, 13.6, 18.4), (58.0, 68.0, 13.6, 18.4)],
             "x+": [(-100.0, -90.0, 13.6, 18.4), (-84.0, -74.0, 13.6, 18.4)]}, CREAM, arch=True)
    skip = [("x-", -95.0, -61.0), ("z+", 49.0, 59.0), ("z-", 49.0, 59.0), ("x+", -85.0, -75.0)]
    _band(b, STATION, 0.0, 1.6, 0.4, dark, skip)
    _band(b, STATION, 9.72, 10.35, 0.5, CREAM, [("x-", -59.0, -49.0), ("x-", -107.0, -97.0)])
    _band(b, STATION, 19.8, 21.0, 0.8, CREAM)
    for u in (-78.0, -96.2, -59.8):                   # the piers between the bay doors
        _on(b, "x-", x0, u, 4.8, 2.2, 9.6, 0.7, CREAM)
    inner = _inside(STATION)
    _floor(b, inner, F0, F0, "#a8b4c4", [S_FIRE])
    _sills(b, STATION, doors, F0, "#a8b4c4")
    stair_up = rect(76.0, 94.0, -58.0, -50.0)
    poles = [rect(62.0, 70.0, -80.0, -72.0), rect(62.0, 70.0, -66.0, -58.0)]
    _floor(b, inner, F1, 0.8, BOARD, [stair_up] + poles)
    roof_hole = rect(92.0, 100.0, -84.0, -64.0)
    _floor(b, STATION, ROOF, 1.2, "#8a90a0", [roof_hole])
    _parapet(b, STATION, ROOF, 2.6, brick, {"z+": [(36.0, 46.0)], "x-": [(-85.0, -77.0)]}, CREAM)
    # over the bay doors: the name, and the company's compliments
    board_letters(b, x0 - 0.05, 12.0 - 0.1, -78.0, "FIRE STATION", 1.7, CREAM, CHERRY, facing="x-")
    # the bay: yellow lines, the pumper nose to the street, the kit
    for z in (-96.0, -80.0, -60.0):
        b.box([45.0, F0 + 0.03, z], [34.0, 0.06, 0.6], BUTTER, collide=False)
    _pumper(b, 50.0, -88.0, F0)
    for z in (-76.0, -69.0, -62.0, -55.0):
        for x in (31.5, 39.5, 47.5, 55.5):
            deploy_pad(b, x, z, F0, BUTTER, 5.0)
            b.safe_spawn(x, F0 + 0.6, z, -math.pi / 2.0)
    # the partition: the watch room and the stairs behind it
    for a, c, y0_, y1_ in ((-106.0, -92.0, F0, 9.6), (-92.0, -81.0, 9.0, 9.6), (-81.0, -50.0, F0, 9.6)):
        b.box([70.6, (y0_ + y1_) / 2.0, (a + c) / 2.0], [1.2, y1_ - y0_, c - a], CREAM_DARK)
    for k in range(5):                                  # turnout coats on their pegs, boots under
        z = -78.6 + k * 2.4 + (6.0 if k > 1 else 0.0)
        b.box([69.7, F0 + 5.2, z], [0.6, 3.4, 1.7], "#e8b83a")
        b.box([69.4, F0 + 4.4, z], [0.2, 0.5, 1.72], WHITE)
        b.box([69.5, F0 + 7.3, z], [1.0, 0.8, 1.3], CHERRY)
        b.box([69.4, F0 + 0.5, z], [1.0, 1.0, 1.4], INK)
    supply_ammo(b, 44.0, F0, -103.6, "z+")
    supply_med(b, 62.0, F0, -104.4, "z+")
    # hoses racked on the north wall, axes on the south
    for k in range(4):
        b.cyl([28.4, F0 + 1.4 + k * 1.9, -50.9], [1.7, 1.4, 1.7], [CREAM, "#c8a050"][k % 2], r=[math.pi / 2.0, 0.0, 0.0])
    b.box([32.0, F0 + 7.9, -105.7], [9.0, 0.4, 0.6], WOOD_DARK)
    for k in range(3):
        b.box([29.4 + k * 2.6, F0 + 6.2, -105.6], [0.3, 3.4, 0.3], WOOD)
        b.box([29.8 + k * 2.6, F0 + 7.2, -105.6], [1.1, 1.0, 0.25], CHERRY)
    # the watch room: the town plan, the desk with the radio, the chilli
    b.box([99.7, F0 + 5.6, -92.0], [0.6, 6.4, 9.6], WOOD_DARK)
    b.box([99.3, F0 + 5.6, -92.0], [8.8, 5.6, 0.3], WHITE, r=[0.0, SIDE_TURN["x-"], 0.0], decal="popcorn_plan")
    _table(b, 97.4, -70.0, F0, 3.6, 9.0, 3.0, BOARD, WOOD_DARK)
    b.box([97.8, F0 + 3.8, -71.4], [2.0, 1.6, 3.0], INK)
    b.box([96.75, F0 + 4.0, -71.4], [0.12, 0.7, 1.8], "#7af0a0", material="neon", collide=False)
    b.box([97.6, F0 + 3.4, -67.4], [1.6, 0.8, 1.2], CHERRY)
    _chair(b, 94.0, -70.0, F0, "x+", TEAL)
    b.box([75.0, F0 + 1.6, -64.4], [6.0, 3.2, 3.0], STEEL, material="metal")
    b.cyl([74.0, F0 + 4.0, -64.4], [2.0, 1.6, 2.0], CHERRY_DARK, material="metal")
    _table(b, 80.0, -72.0, F0, 7.0, 4.4, 2.9, WOOD_LIGHT, WOOD, CHERRY)
    for dx, face in ((-2.0, "z+"), (2.0, "z+")):
        _chair(b, 80.0 + dx, -75.4, F0, face, WOOD)
        _chair(b, 80.0 + dx, -68.6, F0, "z-", WOOD)
    # the stairs: up along the north wall, down to the galleries on the south,
    # up to the roof on the east
    flight(b, "x", 74.0, 94.0, -58.0, -50.0, F0, F1, BOARD, fill=F0, rise=LV)
    _rail(b, "x", -58.2, 80.0, 94.0, F1, CREAM)
    _rail(b, "z", 75.7, -58.0, -50.2, F1, CREAM)
    _rail(b, "x", -97.7, 72.4, 91.6, F0, GOLD_DARK)
    _rail(b, "z", 71.7, -105.8, -98.0, F0, GOLD_DARK)
    wall_sign(b, 82.0, F0 + 7.0, -105.6, 14.0, 2.0, sign_decal("KERNEL GALLERIES - MIND YOUR HEAD", BUTTER, INK, 7.0),
              "z+", BUTTER)
    flight(b, "z", -62.0, -84.0, 92.0, 100.0, F1, ROOF, BOARD, fill=F1, rise=LV)
    _rail(b, "z", 91.7, -84.0, -64.0, ROOF, CREAM)
    _rail(b, "x", -63.7, 92.0, 100.0, ROOF, CREAM)
    # the dormitory: six beds, the poles in their wells, the card table
    for k, z in enumerate((-101.0, -93.0)):
        for m, x in enumerate((38.0, 52.0, 66.0)):
            _bed(b, x, z - 1.0 if z < -98 else z + 5.0, F1, "z-" if z < -98 else "z+",
                 (SKYBLUE, CHERRY, GOLD, TEAL, PLUM, "#f58a1f")[k * 3 + m])
    for r in poles:
        cx, cz = (r[0] + r[1]) / 2.0, (r[2] + r[3]) / 2.0
        b.cyl([cx, (F0 + 20.4) / 2.0, cz], [0.8, 20.4 - F0, 0.8], GOLD, material="metal")
        b.cyl([cx, F0 + 0.2, cz], [5.0, 0.4, 5.0], CHERRY_DARK, collide=False)
        _rail(b, "x", r[2] - 0.3, r[0], r[1], F1, GOLD, every=8.0)
        _rail(b, "z", r[0] - 0.3, r[2], r[3], F1, GOLD, every=8.0)
        _rail(b, "x", r[3] + 0.3, r[0], r[1], F1, GOLD, every=8.0)
    _table(b, 44.0, -62.0, F1, 5.0, 5.0, 2.9, "#2f8a4a", WOOD_DARK)
    for (dx, dz, f) in ((-3.8, 0.0, "x+"), (3.8, 0.0, "x-"), (0.0, 3.8, "z-"), (0.0, -3.8, "z+")):
        _chair(b, 44.0 + dx, -62.0 + dz, F1, f, WOOD)
    _shelf(b, 82.0, -104.9, F1, "z+", 12.0, 7.2, (CHERRY, SKYBLUE, GOLD, WHITE, TEAL), rng)
    b.box([84.0, F1 + 1.3, -90.0], [6.0, 2.6, 5.0], CHERRY)          # the lockers' trunk
    b.box([84.0, F1 + 2.8, -90.0], [6.2, 0.4, 5.2], CREAM)
    strip_light(b, 47.0, -66.0, 9.6, 34.0, "x", WARM)
    strip_light(b, 45.0, -98.0, 9.6, 30.0, "x", WARM)
    strip_light(b, 86.0, -80.0, 9.6, 20.0, "z", WARM)
    strip_light(b, 48.0, -78.0, 20.4, 36.0, "x", WARM)
    strip_light(b, 82.0, -86.0, 20.4, 26.0, "z", WARM)
    # the hose tower on the roof, and the stair up to its lookout
    t = rect(78.0, 96.0, -108.0, -90.0)
    tx0, tx1, tz0, tz1 = t
    b.box([87.0, (ROOF + 32.8) / 2.0, -99.2], [18.0, 32.8 - ROOF, 18.4], brick)
    slab(b, rect(tx0 - 0.8, tx1 + 0.8, tz0 - 0.8, tz1 + 0.8), 33.6, 0.8, CREAM, studs=True)
    for side in ("x-", "x+", "z+", "z-"):
        at, lo, hi = _face(t, side)
        for f in ((0.75,) if side == "x-" else (0.28, 0.72)):
            u = lo + (hi - lo) * f
            _on(b, side, at, u, 28.4, 3.4, 6.0, 0.3, INK)
            _on(b, side, at, u, 31.7, 4.4, 0.6, 0.6, CREAM)
            _on(b, side, at, u, 25.2, 4.4, 0.5, 0.7, CREAM)
    flight(b, "x", 52.0, 77.2, -106.0, -98.0, ROOF, 33.6, BOARD_DARK, fill=ROOF, rise=1.5)
    _parapet(b, rect(tx0 - 0.8, tx1 + 0.8, tz0 - 0.8, tz1 + 0.8), 33.6, 2.6, brick, {"x-": [(-106.0, -98.0)]}, CREAM)
    for (px, pz) in ((tx0, tz0), (tx1, tz0), (tx0, tz1), (tx1, tz1)):
        ox, oz = (0.9 if px == tx0 else -0.9), (0.9 if pz == tz0 else -0.9)
        b.box([px + ox, 33.6 + 5.6, pz + oz], [1.4, 11.2, 1.4], CREAM)
    for k in range(5):
        i = 1.2 - k * 2.4
        slab(b, rect(tx0 - i, tx1 + i, tz0 - i, tz1 + i), 45.8 + k * 1.4, 1.4 if k else 1.0, "#3a6a8a" if k % 2 else "#4a80a4")
    b.cyl([87.0, 52.4 + 3.0, -99.0], [0.5, 7.0, 0.5], GOLD, material="metal")
    b.box([87.0, 44.4, -99.0], [16.0, 0.8, 1.0], WOOD_DARK)          # the beam the bell hangs from
    barrel_spot(b, 30.0, ROOF, -54.0)
    _mark(b, 48.0, -66.0, "the fire station", "shp")
    _mark(b, 87.0, -99.0, "the hose tower", "pce", 33.6)


def _pumper(b: Area, x: float, z: float, y: float) -> None:
    """Engine No. 1, cherry and gold, nose to the west: the pump, the ladder
    on its rack, the brass."""
    def box(cx, cy, cz, sx, sy, sz, c, **kw):
        return b.box([x + cx, y + cy, z + cz], [sx, sy, sz], c, **kw)
    box(2.0, 1.5, 0, 27.0, 1.0, 7.0, INK)
    box(6.0, 4.2, 0, 19.0, 4.4, 8.0, CHERRY, material="metal")
    box(6.0, 6.6, 0, 19.4, 0.4, 8.4, GOLD, material="metal")
    box(-7.0, 3.8, 0, 7.0, 3.6, 8.0, CHERRY, material="metal")
    box(-6.6, 7.0, 0, 5.4, 2.8, 7.2, "#bfe6f4", material="glass", alpha=0.6)
    box(-6.6, 8.7, 0, 6.4, 0.6, 8.0, CHERRY, material="metal")
    box(-12.6, 3.3, 0, 4.2, 2.6, 6.4, CHERRY, material="metal")
    box(-14.85, 3.3, 0, 0.3, 2.2, 4.4, GOLD, material="metal")
    for sz in (-1.0, 1.0):
        box(-14.8, 4.0, sz * 2.7, 0.4, 1.0, 1.0, "#fff6d0", material="neon", collide=False)
        for wx in (-10.6, 3.6, 10.6):
            b.cyl([x + wx, y + 1.7, z + sz * 3.7], [3.4, 1.0, 3.4], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
            b.cyl([x + wx, y + 1.7, z + sz * 4.25], [1.5, 0.12, 1.5], GOLD, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        for k in range(3):
            box(2.0 + k * 4.0, 4.0, sz * 4.15, 3.0, 2.4, 0.3, CREAM)
            box(2.0 + k * 4.0, 4.0, sz * 4.35, 1.8, 0.4, 0.1, GOLD, material="metal", collide=False)
        box(5.0, 7.5, sz * 1.6, 20.0, 0.5, 0.5, STEEL, material="metal")
    for k in range(9):
        box(-3.6 + k * 2.2, 7.5, 0, 0.4, 0.4, 2.7, STEEL, material="metal")
    box(-6.6, 9.4, 0, 1.6, 0.8, 5.0, "#ff5a3a", material="neon", collide=False)
    b.cyl([x + 13.0, y + 8.0, z], [2.6, 2.4, 2.6], GOLD, material="metal", r=[math.pi / 2.0, 0.0, 0.0])


# ================================================================== Bijou
def _bijou(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The picture house, still showing.  Off the street at the bottom of the
    drift: the foyer, under the marquee; off the top of it, over the marquee:
    the upstairs lobby.  Between the two the seats step down to the screen, and
    by the screen a door lets out on to the railway."""
    x0, x1, z0, z1 = BIJOU
    s.reserve(BIJOU)
    d.bar(BIJOU)
    body, trim = "#e8475a", CREAM
    doors = {"x+": [(-40.0, -32.0, 8.4), (-28.0, -20.0, 8.4)], "z+": [(-93.0, -84.0, 9.2)]}
    _storey(b, BIJOU, 0.0, 10.0, body, doors, {"x+": [(-50.0, -44.0, 2.4, 8.0), (-14.0, 0.0, 2.4, 8.0)]}, trim)
    _storey(b, BIJOU, 10.0, 20.4, body, {"x+": [(-40.0, -32.0, 18.6), (-28.0, -20.0, 18.6)]},
            {"x+": [(-12.0, -2.0, 13.2, 18.4)], "z+": [(-40.0, -30.0, 13.2, 18.4)]}, trim, arch=True)
    _band(b, BIJOU, 0.0, 1.4, 0.4, "#a82a3e", [("x+", -41.2, -18.8), ("z+", -94.2, -82.8)])
    _band(b, BIJOU, 19.6, 21.0, 0.9, trim)
    inner = _inside(BIJOU)
    _tiles(b, rect(-46.0, inner[1], inner[2], inner[3]), F0, "popcorn_checker", 10.0)
    _floor(b, rect(inner[0], -82.0, inner[2], inner[3]), F0, F0, "#5a2a4a")
    _sills(b, BIJOU, doors, F0, PLUM)
    stair = rect(-44.0, -36.0, -18.0, -2.6)
    _floor(b, rect(-46.0, inner[1], inner[2], inner[3]), F1, 0.8, "#8a3a5a", [stair])
    _floor(b, BIJOU, ROOF, 1.2, "#7a5a78")
    _parapet(b, BIJOU, ROOF, 2.4, body, {"z-": [(-76.0, -67.6), (-54.0, -44.0)]}, trim)

    # the wall between the foyer and the seats, a door to each side aisle at
    # the top of them and the projector's window between
    holed_wall(b, "z", -45.0, 2.0, inner[2], inner[3], F1, 20.4, "#6a2a4e",
               [(-52.0, -46.0, F1 - 1.0, 18.8), (-2.0, 4.0, F1 - 1.0, 18.8), (-27.0, -21.0, 16.0, 18.0)])
    b.box([-45.0, (F0 + F1 - 0.8) / 2.0, (inner[2] + inner[3]) / 2.0], [2.0, F1 - 0.8 - F0, inner[3] - inner[2]], "#c43a52")
    # the seats: ten steps down to the screen
    flight(b, "x", -82.0, -46.0, inner[2], inner[3], F0, F1, "#7a3a62", fill=0.0, rise=1.0)
    for k in range(9):
        a = -82.0 + 3.6 * k
        y = F0 + 1.0 * (k + 1)
        for lo, hi in ((-46.0, -27.0), (-21.0, -2.0)):
            mid = (lo + hi) / 2.0
            b.box([a + 2.2, y + 0.7, mid], [1.7, 1.4, hi - lo], CHERRY_DARK)
            b.box([a + 3.2, y + 1.9, mid], [0.5, 3.0, hi - lo], CHERRY)
            for m in range(6):
                u = lo + (hi - lo) * m / 5.0
                b.box([a + 2.3, y + 1.75, min(max(u, lo + 0.25), hi - 0.25)], [1.9, 0.7, 0.5], GOLD)
    # aisle lights along the steps
    for k in range(0, 10, 2):
        for zz in (-45.6, -2.4):
            b.box([-81.75 + 3.6 * k, F0 + 0.35 + 1.0 * k, zz + (0.2 if zz < -20 else -0.2)], [0.3, 0.4, 0.8], WARM,
                  material="neon", collide=False)
    # the screen, its stage and its curtains
    slab(b, rect(inner[0], -89.0, -46.0, -2.0), F0 + 1.6, 1.6, "#3a1a34", studs=True)
    b.box([-93.6, 11.6, -24.0], [0.8, 13.6, 42.0], GOLD)
    b.box([-93.1, 11.6, -24.0], [0.4, 12.4, 40.0], "#eef2f6")
    for zz, way in ((-47.6, 1.0), (-0.4, -1.0)):
        for k in range(5):
            b.box([-92.9 + (k % 2) * 0.5, 10.4, zz + way * k * 1.3], [1.6, 19.2, 1.3], CHERRY if k % 2 else CHERRY_DARK)
    for k in range(9):
        b.box([-92.6, 19.0 - (0.9 if k % 2 else 0.0), -43.2 + k * 4.8], [1.4, 2.8, 4.8], CHERRY if k % 2 else GOLD_DARK)
    for k in range(8):
        b.box([-89.6, F0 + 1.75, -40.0 + k * 4.6], [0.6, 0.3, 1.2], WARM, material="neon", collide=False)
    # the ceiling is a night sky, as it was in all the best ones
    for k in range(26):
        sx, sz = rng.uniform(-90.0, -50.0), rng.uniform(-49.0, 1.0)
        w = rng.choice((0.4, 0.5, 0.8))
        b.box([sx, 20.3, sz], [w, 0.3, w], rng.choice(("#fff6d0", "#ffe27a", "#cfe8ff")), material="neon", collide=False)

    # the foyer: the counter with the machine on it, the stair, the posters
    b.box([-41.0, F0 + 1.7, -36.0], [4.0, 3.4, 16.0], CHERRY)
    b.box([-41.0, F0 + 3.6, -36.0], [4.6, 0.4, 16.6], GOLD)
    _wrap(b.box([-38.85, F0 + 1.7, -36.0], [0.3, 2.8, 15.0], CREAM, decal="popcorn_stripes", collide=False))
    b.box([-41.4, F0 + 4.6, -40.0], [3.2, 1.6, 4.4], CHERRY, material="metal")
    b.box([-41.4, F0 + 7.0, -40.0], [2.9, 3.2, 4.0], "#fff2c8", material="glass", alpha=0.45)
    _wrap(b.box([-41.4, F0 + 6.2, -40.0], [2.5, 1.6, 3.6], POP, decal="popcorn_drift0", collide=False))
    b.box([-41.4, F0 + 8.8, -40.0], [3.4, 0.5, 4.6], CHERRY, material="metal")
    for k in range(4):
        _bucket(b, -41.0, -36.2 + k * 1.9, F0 + 3.8, 1.3, rng)
    flight(b, "z", -18.0, -2.6, -44.0, -36.0, F0, F1, PLUM, fill=F0, rise=LV, lights=WARM)
    _rail(b, "z", -35.7, -18.0, -2.8, F1, GOLD)
    _rail(b, "x", -18.3, -44.0, -36.0, F1, GOLD)
    for k, z in enumerate((-47.0, -8.0, 0.0)):
        b.box([-25.65, F0 + 5.0, z] if k == 0 else [-25.65, 14.8, -46.0 if k == 1 else 1.4], [0.6, 6.6, 4.8], GOLD)
        b.box([-26.05, F0 + 5.0, z] if k == 0 else [-26.05, 14.8, -46.0 if k == 1 else 1.4], [4.2, 6.0, 0.3], WHITE,
              r=[0.0, SIDE_TURN["x-"], 0.0], collide=False, decal="popcorn_poster%d" % k)
    b.box([-30.0, F0 + 0.03, -30.0], [10.0, 0.06, 26.0], CHERRY, collide=False)
    # upstairs: the projection box, a bar of its own, somewhere to sit
    room_walls(b, rect(-44.0, -36.0, -31.0, -19.0), 1.0, F1, 20.4, "#4a2a4a", {"x+": [(-29.0, -23.0, 18.8)]}, sides=("x+", "z-", "z+"))
    b.box([-41.4, F1 + 2.2, -24.0], [1.6, 4.4, 1.6], STEEL_DARK, material="metal")
    b.box([-41.4, F1 + 5.4, -24.0], [4.0, 2.4, 2.0], STEEL, material="metal")
    b.cyl([-43.6, F1 + 5.6, -24.0], [1.2, 0.8, 1.2], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for sx in (-1.3, 1.3):
        b.cyl([-41.4 + sx, F1 + 7.7, -24.0], [2.6, 0.5, 2.6], INK, material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _sofa(b, -40.0, -42.0, F1, "x+", CHERRY, 7.0)
    _bucket(b, -40.6, -35.4, F1, 3.4, rng)
    _table(b, -28.6, -47.4, F1, 3.4, 5.0, 2.9, GOLD, WOOD_DARK)
    supply_med(b, -40.6, F1, 2.0, "z-")
    for (lx, lz, y, ln, ax) in ((-30.0, -24.0, 9.6, 46.0, "z"), (-30.0, -24.0, 20.4, 46.0, "z")):
        strip_light(b, lx, lz, y, ln, ax, WARM)

    # the marquee: a roof over the cut, a landing for the lobby upstairs, the
    # letter board along its front to hide behind
    m = rect(-24.0, -8.0, -42.0, -18.0)
    slab(b, m, F1, 1.4, trim, studs=True)
    slab(b, rect(-23.6, -8.4, -41.6, -18.4), F1 - 1.4, 0.4, GOLD)
    for k in range(6):
        for j in range(3):
            b.box([-20.8 + j * 4.9, F1 - 1.85, -39.0 + k * 3.6], [1.0, 0.2, 1.0], "#fff0b0", material="neon", collide=False)
    b.box([-7.4, F1 + 0.7, -30.0], [1.2, 5.0, 24.8], CHERRY)
    b.box([-7.4, F1 + 3.4, -30.0], [1.5, 0.5, 25.4], GOLD)
    b.box([-6.65, F1 + 0.7, -30.0], [23.4, 4.2, 0.3], WHITE, r=[0.0, SIDE_TURN["x+"], 0.0], collide=False, decal="popcorn_marquee")
    # the blade: the name down the corner of the building, lit
    b.box([-22.6, 24.4, -48.6], [2.8, 26.4, 4.4], CHERRY)
    b.box([-22.6, 38.0, -48.6], [3.4, 0.8, 5.0], GOLD)
    b.box([-22.6, 39.4, -48.6], [2.2, 2.0, 3.4], BUTTER, material="neon")
    for k, ch in enumerate("BIJOU"):
        for side, sx, sz in (("z-", -22.6, -50.95), ("z+", -22.6, -46.25)):
            wall_sign(b, sx, 34.6 - k * 4.7, sz, 2.7, 4.0, sign_decal(ch, CREAM, CHERRY, 0.78), side, CREAM)
    b.box([-24.3, 13.8, -48.6], [0.8, 1.0, 3.0], STEEL_DARK)

    # the fire escape up the alley to the roof
    flight(b, "x", -48.0, -67.6, -60.4, -54.0, 9.6, ROOF, TILE, fill=0.0, rise=LV)
    slab(b, rect(-76.0, -67.6, -60.4, -54.0), ROOF, 0.8, TILE)
    for (px, pz) in ((-75.4, -59.8), (-75.4, -54.6)):
        b.box([px, ROOF / 2.0 - 0.4, pz], [1.0, ROOF - 0.8, 1.0], CREAM_DARK)
    _rail(b, "x", -60.1, -76.0, -67.6, ROOF, CHERRY)
    _rail(b, "z", -75.7, -59.8, -54.2, ROOF, CHERRY)
    # the roof: the plant, the popcorn on it, a tank of syrup
    b.box([-84.0, ROOF + 2.4, -12.0], [9.0, 4.8, 9.0], STEEL, material="metal")
    b.box([-84.0, ROOF + 5.1, -12.0], [7.0, 0.6, 7.0], STEEL_DARK)
    b.cyl([-40.0, ROOF + 4.0, -8.0], [9.0, 8.0, 9.0], "#8a3a2a", material="metal")
    b.cone([-40.0, ROOF + 9.4, -8.0], [10.0, 2.8, 10.0], CHERRY_DARK)
    wall_sign(b, -40.0, ROOF + 4.4, -12.85, 7.0, 2.4, sign_decal("SYRUP", CHERRY, CREAM, 2.9), "z-", CHERRY)
    barrel_spot(b, -58.0, ROOF, -40.0)
    _mark(b, -30.0, -30.0, "the Bijou", "shep")
    _mark(b, -86.0, -24.0, "the silver screen", "e", F0)


def _tiles(b: Area, area: Rect, top: float, decal: str, size: float, colour: str = WHITE, thick: float = 0.0,
           holes: Sequence[Rect] = ()) -> None:
    """A floor of printed tiles, in squares of about ``size``."""
    for x0, x1, z0, z1 in carve(area, list(holes)):
        nx, nz = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
        for i in range(nx):
            for j in range(nz):
                r = rect(x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx,
                         z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz)
                _wrap(slab(b, r, top, thick or top, colour, decal=decal))


# ================================================================ dentist
def _dentist(b: Area, s: Surfaces, d: Drifts) -> None:
    """Dr. Molard, who has been saying so for years.  The waiting room at the
    bottom, the surgery on the drift, and a tooth on the roof as big as a
    van."""
    x0, x1, z0, z1 = DENTIST
    s.reserve(DENTIST)
    d.bar(DENTIST)
    body, trim = "#7fd4c8", WHITE
    doors = {"x+": [(-83.0, -75.0, 8.6)]}
    _storey(b, DENTIST, 0.0, 10.0, body, doors, {"x+": [(-94.0, -87.0, 2.4, 7.6)]}, trim)
    _storey(b, DENTIST, 10.0, 20.4, body, {"x+": [(-94.0, -86.0, 18.6)]},
            {"x+": [(-82.0, -72.0, 13.4, 18.4)], "z+": [(-58.0, -48.0, 13.4, 18.4), (-42.0, -32.0, 13.4, 18.4)],
             "x-": [(-86.0, -76.0, 13.4, 18.4)], "z-": [(-62.0, -54.0, 13.4, 18.4)]}, trim, box="#ff8ab0")
    _band(b, DENTIST, 9.7, 10.35, 0.5, trim, [("x+", -95.0, -85.0)])
    _band(b, DENTIST, 19.8, 21.0, 0.8, trim)
    inner = _inside(DENTIST)
    _tiles(b, inner, F0, "popcorn_tile", 9.5)
    _sills(b, DENTIST, doors, F0, WHITE)
    up, top = rect(-62.0, -44.0, -76.0, -68.0), rect(-52.0, -34.0, -94.0, -86.0)
    _floor(b, inner, F1, 0.8, "#cfeee8", [up])
    _floor(b, DENTIST, ROOF, 1.2, "#5aa8a0", [top])
    _parapet(b, DENTIST, ROOF, 2.4, body, {"z+": [(-54.0, -44.0)], "z-": [(-54.0, -44.0)], "x+": [(-86.0, -76.0)]}, trim)
    _awning(b, "x+", x1, -79.0, 11.0, 9.6, 3.6, "#3a9ad8", WHITE)
    # the waiting room: chairs all round, magazines, a fish tank, the desk
    for k in range(4):
        _chair(b, -61.0, -92.0 + k * 3.2, F0, "x+", ("#ff8ab0", SKYBLUE)[k % 2])
    for k in range(4):
        _chair(b, -56.0 + k * 3.2, -92.4, F0, "z+", (SKYBLUE, "#ff8ab0")[k % 2])
    _table(b, -53.0, -86.0, F0, 5.0, 3.4, 1.9, WHITE, STEEL)
    b.box([-52.4, F0 + 2.05, -86.0], [1.6, 0.3, 1.2], CHERRY, collide=False)
    b.box([-34.0, F0 + 1.8, -90.0], [3.0, 3.6, 7.0], WHITE)
    b.box([-34.0, F0 + 3.8, -90.0], [3.6, 0.4, 7.6], SKYBLUE)
    b.box([-30.0, F0 + 2.0, -70.4], [6.0, 4.0, 2.6], WHITE)
    b.box([-30.0, F0 + 5.4, -70.4], [5.6, 2.8, 2.2], "#7ad8f2", material="glass", alpha=0.55)
    _board(b, -63.6, F0 + 6.4, -80.0, 8.0, 4.6, "popcorn_brush", "x+", SKYBLUE)
    flight(b, "x", -62.0, -44.0, -76.0, -68.0, F0, F1, "#bfe6de", fill=F0, rise=LV)
    _rail(b, "x", -76.3, -62.0, -44.4, F1, WHITE)
    _rail(b, "z", -62.3, -75.8, -68.0, F1, WHITE)
    # the surgery: the chair, tipped back under its lamp; the great brush; the
    # shelf of other people's teeth
    cx, cz = -52.0, -82.0
    b.box([cx, F1 + 0.3, cz], [4.4, 0.6, 5.6], STEEL_DARK)
    b.box([cx, F1 + 1.2, cz], [1.6, 1.2, 1.6], STEEL, material="metal")
    b.box([cx, F1 + 2.2, cz], [3.0, 0.9, 4.6], "#3a9ad8")
    b.box([cx, F1 + 3.8, cz - 2.6], [3.0, 3.0, 0.9], "#3a9ad8")
    b.box([cx, F1 + 1.6, cz + 3.0], [2.4, 0.6, 1.8], "#3a9ad8")
    b.cyl([cx + 4.0, F1 + 4.0, cz], [0.5, 8.0, 0.5], STEEL, material="metal")
    b.box([cx + 2.2, F1 + 7.7, cz], [4.0, 0.4, 0.4], STEEL, material="metal")
    b.box([cx + 0.4, F1 + 7.2, cz], [2.4, 0.7, 2.4], "#fffbe0", material="neon")
    _table(b, -58.6, -89.0, F1, 3.0, 4.0, 3.0, WHITE, STEEL)
    for k in range(3):
        b.box([-58.6, F1 + 3.5, -90.2 + k * 1.1], [0.8, 0.9, 0.7], WHITE)
    b.box([-29.0, F1 + 4.6, -69.0], [1.0, 9.2, 1.0], CHERRY)
    b.box([-29.0, F1 + 7.4, -70.1], [1.1, 3.4, 1.3], WHITE)
    _shelf(b, -36.0, -68.9, F1, "z-", 8.0, 6.0, (WHITE, "#fff6e0", GOLD), random.Random(4), "#3a9ad8")
    flight(b, "x", -34.0, -52.0, -94.0, -86.0, F1, ROOF, "#bfe6de", fill=F1, rise=LV)
    _rail(b, "x", -85.7, -52.0, -34.0, ROOF, WHITE)
    _rail(b, "z", -33.7, -94.0, -86.0, ROOF, WHITE)
    strip_light(b, -45.0, -82.0, 9.6, 30.0, "x", "#eafcff")
    strip_light(b, -45.0, -80.0, 20.4, 30.0, "x", "#eafcff")
    # the tooth, and his last word on the subject
    tx, tz = -58.0, -80.0
    for (dx, dy, dz, w, h, q, c) in ((0.0, 5.4, 0.0, 11.0, 6.0, 9.0, WHITE), (0.0, 9.0, 0.0, 9.0, 1.6, 7.4, WHITE),
                                     (-3.4, 10.4, 0.0, 3.6, 1.6, 6.0, "#ffffff"), (3.4, 10.4, 0.0, 3.6, 1.6, 6.0, "#ffffff"),
                                     (-3.4, 1.4, 0.0, 3.4, 2.8, 6.0, "#f2ecdc"), (3.4, 1.4, 0.0, 3.4, 2.8, 6.0, "#f2ecdc")):
        b.box([tx + dx, ROOF + dy, tz + dz], [w, h, q], c)
    b.box([tx + 4.6, ROOF + 7.0, tz + 4.62], [2.0, 2.0, 0.3], INK)            # (and it has a hole in it)
    _billboard(b, -33.0, ROOF, -78.0, 18.0, 9.0, 5.0, "popcorn_dentist", "x+", "#3a9ad8")
    _mark(b, -46.0, -80.0, "Dr. Molard's", "se", F1)
    _mark(b, -46.0, -76.0, "the big tooth", "cpe", ROOF)


def _board(b: Area, x: float, y: float, z: float, w: float, h: float, decal: str, facing: str, frame: str,
           t: float = 0.7) -> None:
    """A painted board in a frame on a wall: (x, y, z) is on the wall's face."""
    dx, dz = SIDE_OUT[facing]
    b.box([x + dx * t / 2.0, y, z + dz * t / 2.0], [t if dx else w + 0.8, h + 0.8, t if dz else w + 0.8], frame)
    b.box([x + dx * (t + 0.12), y, z + dz * (t + 0.12)], [w, h, 0.24], WHITE, r=[0.0, SIDE_TURN[facing], 0.0], decal=decal)


def _billboard(b: Area, x: float, y: float, z: float, w: float, h: float, lift: float, decal: str, facing: str,
               frame: str, back: str = WOOD_DARK) -> None:
    """A hoarding on legs, lit along the foot."""
    dx, dz = SIDE_OUT[facing]
    n = max(2, int(w // 8.0) + 1)
    for k in range(n):
        u = -w / 2.0 + 1.0 + (w - 2.0) * k / (n - 1)
        b.box([x - dx * 0.6 + (0.0 if dx else u), y + (lift + h) / 2.0, z - dz * 0.6 + (0.0 if dz else u)],
              [0.8, lift + h, 0.8], back)
    b.box([x + dx * 0.3, y + lift + h / 2.0, z + dz * 0.3], [1.0 if dx else w + 1.0, h + 1.0, 1.0 if dz else w + 1.0], frame)
    b.box([x + dx * 0.92, y + lift + h / 2.0, z + dz * 0.92], [w, h, 0.24], WHITE, r=[0.0, SIDE_TURN[facing], 0.0], decal=decal)
    b.box([x + dx * 1.6, y + lift - 0.3, z + dz * 1.6], [1.6 if dx else w, 0.4, 1.6 if dz else w], frame)
    b.box([x + dx * 2.0, y + lift + 0.05, z + dz * 2.0], [0.5 if dx else w - 2.0, 0.3, 0.5 if dz else w - 2.0], WARM,
          material="neon", collide=False)


# ================================================================= museum
def _museum(b: Area, s: Surfaces, d: Drifts) -> None:
    """The Kernel Museum.  Under its skylight a dinosaur put together from
    corn cobs, two floors high; round it a gallery with a door on to the
    drift; at the end of the gallery, on a cushion, under glass, the one that
    never popped.  Stairs go down to the vault."""
    x0, x1, z0, z1 = MUSEUM
    s.reserve(MUSEUM)
    d.bar(MUSEUM)
    body, trim, gilt = "#b98ad6", "#fff6e2", GOLD
    doors = {"x+": [(-137.0, -127.0, 8.8)]}
    _storey(b, MUSEUM, 0.0, 10.0, body, doors, {"x+": [(-154.0, -146.0, 2.4, 8.0), (-118.0, -110.0, 2.4, 8.0)]}, trim)
    _storey(b, MUSEUM, 10.0, 20.4, body, {"x+": [(-137.0, -127.0, 18.8)], "x-": [(-130.0, -122.0, 18.8)]},
            {"x+": [(-153.0, -145.0, 13.2, 18.6), (-119.0, -111.0, 13.2, 18.6)],
             "z+": [(-78.0, -68.0, 13.2, 18.6), (-60.0, -50.0, 13.2, 18.6), (-42.0, -32.0, 13.2, 18.6)],
             "z-": [(-42.0, -32.0, 13.2, 18.6)], "x-": [(-148.0, -138.0, 13.2, 18.6)]}, trim, arch=True)
    _band(b, MUSEUM, 0.0, 1.4, 0.4, "#8a5aa8", [("x+", -138.2, -125.8)])
    _band(b, MUSEUM, 9.7, 10.35, 0.5, trim, [("x+", -138.0, -126.0), ("x-", -131.0, -121.0)])
    _band(b, MUSEUM, 19.4, 21.0, 1.0, trim)
    inner = _inside(MUSEUM)
    void, up, top = rect(-72.0, -42.0, -142.0, -120.0), rect(-80.0, -62.0, -118.0, -110.0), rect(-68.0, -50.0, -154.0, -146.0)
    _tiles(b, inner, F0, "popcorn_marble", 11.0, holes=[S_VAULT])
    _sills(b, MUSEUM, doors, F0, "#fff6e2")
    _floor(b, inner, F1, 0.8, "#c89a5c", [void, up])
    light = rect(-68.0, -46.0, -138.0, -124.0)
    _floor(b, MUSEUM, ROOF, 1.2, "#9a6abc", [top, light])
    _parapet(b, MUSEUM, ROOF, 2.4, body, {"z+": [(-54.0, -44.0)]}, trim)
    # the skylight: a lantern of glass over the hole, too steep to stand on
    b.box([-57.0, ROOF + 1.4, -131.0], [22.0, 0.4, 14.0], "#bfe8f4", material="glass", alpha=0.45)
    room_walls(b, rect(-69.0, -45.0, -139.0, -123.0), 1.0, ROOF, ROOF + 1.8, trim)
    for k in range(3):
        b.box([-63.0 + k * 6.0, ROOF + 1.8, -131.0], [0.5, 0.5, 14.0], gilt)

    # the front: four columns under a terrace, and the pediment
    p = rect(-24.0, -10.0, -144.0, -120.0)
    slab(b, p, F1, 1.2, trim, studs=True)
    for z in (-142.4, -138.6, -125.4, -121.6):
        b.cyl([-11.8, (0.4 + 9.2) / 2.0, z], [2.0, 8.8, 2.0], WHITE)
        b.box([-11.8, 0.8, z], [2.6, 0.8, 2.6], gilt)
        b.box([-11.8, 8.8, z], [2.6, 0.8, 2.6], gilt)
    room_walls(b, rect(-24.0, -10.0, -144.0, -120.0), 0.8, F1, F1 + 2.6, trim, doors={"z-": [(-23.0, -13.0, 99.0)], "z+": [(-23.0, -13.0, 99.0)]},
               sides=("x+", "z-", "z+"))
    for k, (w, h) in enumerate(((40.0, 1.6), (32.0, 1.6), (24.0, 1.6), (16.0, 1.6), (8.0, 1.4))):
        b.box([-24.2, ROOF + 2.8 + 0.8 + k * 1.6, -132.0], [1.6, h, w], trim if k % 2 == 0 else gilt)
    board_letters(b, x1 + 1.02, 20.2 - 0.05, -132.0, "KERNEL MUSEUM", 1.5, CREAM, CHERRY, facing="x+")

    # Kernelsaurus: cobs, wired together
    px, pz = -57.0, -131.0
    slab(b, rect(-71.0, -43.0, -138.0, -124.0), F0 + 0.8, 0.8, "#6a4a8a", studs=True)
    y = F0 + 0.8

    def cob(x: float, yy: float, z: float, w: float, h: float, q: float, **kw) -> None:
        _wrap(b.box([x, yy, z], [w, h, q], CORN_YELLOW, decal="popcorn_cob", **kw))
    for sx, sz in ((-5.0, -2.4), (-5.0, 2.4), (5.0, -2.4), (5.0, 2.4)):
        cob(px + sx, y + 2.6, pz + sz, 1.9, 5.2, 1.9)
        b.box([px + sx + 0.7, y + 0.35, pz + sz], [3.0, 0.7, 2.2], HULL)
    cob(px, y + 7.0, pz, 13.0, 3.8, 5.4)
    cob(px + 1.0, y + 9.4, pz, 8.0, 1.2, 3.4)
    for k in range(5):
        b.box([px - 5.4 + k * 2.7, y + 9.6 + (0.6 if k in (1, 2, 3) else 0.0), pz], [1.2, 1.8, 0.8], CORN)
    for k, (dx, dy, w) in enumerate(((7.4, 8.8, 3.4), (8.8, 11.0, 3.0), (9.8, 13.0, 2.7))):
        cob(px + dx, y + dy, pz, w, 2.6, w)
    cob(px + 11.6, y + 14.6, pz, 5.6, 2.6, 3.6)
    b.box([px + 12.0, y + 12.4, pz], [4.6, 0.8, 3.0], "#e8b43a")
    for k in range(4):
        for zz in (-1.3, 1.3):
            b.box([px + 10.6 + k * 1.1, y + 13.05, pz + zz], [0.6, 0.6, 0.5], WHITE, collide=False)
    for zz in (-1.9, 1.9):
        b.box([px + 11.2, y + 15.2, pz + zz], [1.0, 1.0, 0.3], INK)
    for k in range(4):
        cob(px - 7.6 - k * 1.7, y + 6.6 - k * 1.1, pz, 1.9, 2.8 - k * 0.5, 2.8 - k * 0.5)
    post_x = -44.4
    b.box([post_x, y + 1.4, -125.0], [0.6, 2.8, 0.6], gilt)
    wall_sign(b, post_x, y + 3.4, -124.6, 7.0, 2.2, sign_decal("KERNELSAURUS  CORN BEFORE TIME", INK, BUTTER, 3.2), "z+", INK)

    flight(b, "x", -80.0, -62.0, -118.0, -110.0, F0, F1, "#e8d8f2", fill=F0, rise=LV)
    flight(b, "x", -68.0, -50.0, -154.0, -146.0, F1, ROOF, "#e8d8f2", fill=F1, rise=LV)
    for rail_args in (("x", -142.3, -72.0, -42.0), ("x", -119.7, -72.0, -42.0), ("z", -72.3, -142.0, -120.0),
                      ("z", -41.7, -142.0, -120.0)):
        _rail(b, *rail_args, F1, gilt)
    _rail(b, "x", -118.3, -80.0, -62.4, F1, gilt)
    _rail(b, "z", -80.3, -118.0, -110.2, F1, gilt)
    _rail(b, "x", -145.7, -68.0, -50.0, ROOF, trim)
    _rail(b, "z", -68.3, -154.0, -146.0, ROOF, trim)
    # round the stair to the vault
    _rail(b, "x", -143.7, -56.0, -36.6, F0, gilt)
    _rail(b, "z", -56.3, -152.0, -144.0, F0, gilt)
    wall_sign(b, -46.0, F0 + 6.6, -153.6, 12.0, 1.8, sign_decal("TO THE VAULT", INK, BUTTER, 6.6), "z+", INK)

    # the one that never popped (the kernel on it is a rig: it trembles)
    ux, uz = UNPOPPED
    b.box([ux, F1 + 1.6, uz], [2.8, 3.2, 2.8], INK)
    b.box([ux, F1 + 3.4, uz], [3.2, 0.4, 3.2], gilt)
    b.box([ux, F1 + 3.9, uz], [2.2, 0.6, 2.2], CHERRY)
    b.box([ux, F1 + 5.2, uz], [2.8, 3.2, 2.8], "#dff4ff", material="glass", alpha=0.22)
    b.box([ux, 20.25, uz], [2.0, 0.3, 2.0], "#fffbe0", material="neon", collide=False)
    for dx, dz in ((-3.6, -3.6), (3.6, -3.6), (3.6, 3.6), (-3.6, 3.6)):
        b.cyl([ux + dx, F1 + 1.5, uz + dz], [0.5, 3.0, 0.5], gilt, material="metal")
    for a in (-3.6, 3.6):
        b.box([ux, F1 + 2.5, uz + a], [6.8, 0.3, 0.3], CHERRY)
        b.box([ux + a, F1 + 2.5, uz], [0.3, 0.3, 6.8], CHERRY)
    _board(b, inner[0], F1 + 4.6, -147.0, 6.0, 2.6, sign_decal("THE ONE THAT NEVER POPPED", INK, BUTTER, 2.3), "x+", gilt)
    # the rest of the collection
    for k, (x, z, c, name) in enumerate(((-34.0, -148.0, POP, "PUFFED, 1911"), (-34.0, -114.0, "#3a2a20", "BURNT, 1926"),
                                         (-77.6, -136.0, GOLD, "RAW, 1893"))):
        b.box([x, F0 + 1.4, z], [4.4, 2.8, 4.4], "#6a4a8a")
        b.box([x, F0 + 3.0, z], [4.8, 0.4, 4.8], gilt)
        b.box([x, F0 + 5.0, z], [4.2, 3.6, 4.2], "#dff4ff", material="glass", alpha=0.25)
        _wrap(b.box([x, F0 + 4.2, z], [2.2, 2.0, 2.2], c, decal="popcorn_drift1" if k == 0 else "popcorn_grain", collide=False))
        out = 1.0 if x < -60 else -1.0
        wall_sign(b, x + out * 2.45, F0 + 1.5, z, 3.8, 1.2, sign_decal(name, gilt, INK, 3.2), "x+" if out > 0 else "x-", gilt)
    _board(b, inner[0], F0 + 5.6, -126.0, 8.4, 6.0, "popcorn_colonel", "x+", gilt)
    for k, (x, deco) in enumerate(((-73.0, "popcorn_mural0"), (-55.0, "popcorn_mural3"), (-37.0, "popcorn_mural1"))):
        if k:
            _board(b, x, F1 + 5.0, inner[2], 9.6, 4.8, deco, "z+", gilt)
    _bench(b, -57.0, -144.4, F1, "x", "#6a4a8a", 8.0)
    _bench(b, -37.6, -131.0, F0, "z", "#6a4a8a", 8.0)
    strip_light(b, -36.6, -132.0, 9.6, 34.0, "z", WARM)
    strip_light(b, -77.0, -136.0, 9.6, 24.0, "z", WARM)
    strip_light(b, -33.0, -132.0, 20.4, 34.0, "z", WARM)
    strip_light(b, -76.4, -134.0, 20.4, 26.0, "z", WARM)
    supply_ammo(b, -30.0, F0, -142.0, "x-")
    _mark(b, -57.0, -120.6, "the Kernel Museum", "shep", F1)
    _mark(b, ux + 5.0, uz, "the one that never popped", "e", F1)


def _bench(b: Area, x: float, z: float, y: float, along: str, colour: str, w: float = 7.0) -> None:
    long = [w, 0.5, 2.2] if along == "x" else [2.2, 0.5, w]
    b.box([x, y + 1.35, z], long, colour)
    for k in (-1.0, 1.0):
        u = k * (w / 2.0 - 0.8)
        b.box([x + (u if along == "x" else 0.0), y + 0.55, z + (0.0 if along == "x" else u)],
              [0.7 if along == "x" else 1.8, 1.1, 1.8 if along == "x" else 0.7], WOOD_DARK)


# ================================================================== hotel
def _hotel(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The Cornucopia Hotel.  The lobby is at the bottom of its own cut; the
    corridor upstairs runs straight through from the balcony over the street
    to the iron stair at the back, three rooms along it; on the roof a garden
    and the name in letters taller than you are."""
    x0, x1, z0, z1 = HOTEL
    s.reserve(HOTEL)
    d.bar(HOTEL)
    body, trim = "#3aa8d8", CREAM
    doors = {"x-": [(-19.0, -11.0, 8.6)]}
    _storey(b, HOTEL, 0.0, 10.0, body, doors,
            {"x-": [(-33.0, -26.0, 2.4, 8.0), (-3.0, 4.0, 2.4, 8.0)], "z+": [(28.0, 40.0, 2.4, 8.0), (68.0, 80.0, 2.4, 8.0)]}, trim)
    _storey(b, HOTEL, 10.0, 20.4, body, {"x-": [(-14.0, -6.0, 18.6)], "x+": [(-14.0, -6.0, 18.6)]},
            {"x-": [(-32.0, -24.0, 13.2, 18.4), (-3.0, 4.0, 13.2, 18.4)],
             "z+": [(28.0, 36.0, 13.2, 18.4), (68.0, 78.0, 13.2, 18.4)],
             "z-": [(30.0, 40.0, 13.2, 18.4), (49.0, 59.0, 13.2, 18.4), (68.0, 78.0, 13.2, 18.4)],
             "x+": [(-31.0, -23.0, 13.2, 18.4)]}, trim, box="#ff8ab0")
    _band(b, HOTEL, 0.0, 1.4, 0.4, "#2a7aa8", [("x-", -20.2, -9.8)])
    _band(b, HOTEL, 9.7, 10.35, 0.5, trim, [("x-", -25.0, -5.0), ("x+", -15.0, -3.0)])
    _band(b, HOTEL, 19.6, 21.0, 1.0, trim)
    inner = _inside(HOTEL)
    up = rect(46.0, 64.0, -4.0, 4.0)
    _tiles(b, inner, F0, "popcorn_checker", 9.4)
    _sills(b, HOTEL, doors, F0, "#fff0cc")
    _floor(b, inner, F1, 0.8, "#b84a6a", [up])
    _floor(b, HOTEL, ROOF, 1.2, "#5a9ab8")
    _parapet(b, HOTEL, ROOF, 2.4, body, {"z-": [(36.0, 46.0)], "x+": [(-35.0, -28.4)]}, trim)

    # the lobby: the desk and its pigeonholes, the horn of plenty, a piano
    b.box([33.0, F0 + 1.8, -27.6], [12.0, 3.6, 3.0], WOOD_DARK)
    b.box([33.0, F0 + 3.8, -27.6], [12.6, 0.4, 3.8], GOLD)
    b.box([33.0, F0 + 5.2, -33.4], [12.0, 6.4, 1.2], WOOD_DARK)
    for k in range(6):
        for j in range(3):
            b.box([28.2 + k * 1.92, F0 + 3.6 + j * 1.8, -32.75], [1.4, 1.2, 0.12], (GOLD, CREAM, CHERRY)[(k + j) % 3], collide=False)
    b.box([36.6, F0 + 4.4, -27.6], [1.0, 0.8, 1.0], GOLD, material="metal")
    hx, hz = 54.0, -22.0
    b.box([hx, F0 + 0.6, hz], [12.0, 1.2, 12.0], CREAM, studs=True)
    b.box([hx, F0 + 1.5, hz], [9.0, 0.6, 9.0], TEAL, studs=True)
    for k, (dx, dy, w) in enumerate(((2.6, 3.2, 3.4), (1.0, 4.0, 2.9), (-0.8, 4.9, 2.4), (-2.2, 5.9, 1.8), (-3.0, 6.9, 1.3))):
        b.box([hx + dx, F0 + dy, hz], [2.6, w, w], GOLD if k % 2 == 0 else GOLD_DARK, material="metal")
    for k in range(9):
        a = k * 0.7
        _wrap(b.box([hx + 4.2 + math.cos(a) * 0.9, F0 + 2.3 + (k % 3) * 0.6, hz + math.sin(a) * 1.5], [1.3, 1.1, 1.3],
                    RAINBOW[k % 6], decal="popcorn_grain"))
    b.box([75.0, F0 + 2.0, -29.0], [8.0, 1.4, 5.0], INK)
    b.box([75.0, F0 + 3.0, -26.2], [6.4, 0.5, 1.2], WHITE)
    for dx, dz in ((-3.4, -2.0), (3.4, -2.0), (0.0, 1.8)):
        b.box([75.0 + dx, F0 + 0.7, -29.0 + dz], [0.6, 1.4, 0.6], INK)
    b.box([75.0, F0 + 4.6, -30.6], [8.0, 0.3, 4.2], INK, r=[-0.6, 0.0, 0.0], collide=False)
    _stool(b, 75.0, -23.6, F0, CHERRY)
    for x in (41.0, 67.0):
        for z in (-14.6,):
            b.cyl([x, (F0 + 9.6) / 2.0, z], [1.8, 9.2, 1.8], CREAM)
            b.box([x, F0 + 0.6, z], [2.6, 1.2, 2.6], GOLD)
            b.box([x, 9.0, z], [2.6, 1.2, 2.6], GOLD)
    _sofa(b, 31.0, 1.8, F0, "z-", CHERRY, 7.0)
    _sofa(b, 76.0, -8.0, F0, "x-", TEAL, 7.0)
    _table(b, 71.6, -8.0, F0, 2.6, 4.0, 1.9, GOLD, WOOD_DARK)
    for k, x in enumerate((70.0, 77.0)):
        _table(b, x, 0.4, F0, 3.6, 3.6, 2.9, CREAM, WOOD_DARK, CHERRY)
    b.box([42.4, F0 + 0.7, -4.0], [4.6, 0.5, 2.6], GOLD, material="metal")     # the porter's trolley
    b.box([42.4, F0 + 2.2, -4.0], [3.0, 2.4, 2.0], "#8a5a3a")
    b.box([42.4, F0 + 4.0, -4.0], [2.2, 1.2, 1.6], CHERRY)
    flight(b, "x", 46.0, 64.0, -4.0, 4.0, F0, F1, "#d86a8a", fill=F0, rise=LV, lights=WARM)
    _rail(b, "x", -4.3, 46.0, 63.6, F1, GOLD)
    _rail(b, "z", 45.7, -4.0, 4.0, F1, GOLD)
    # three rooms: made up, being slept in, and in the bath
    wall(b, "x", -14.5, 1.0, inner[0], inner[1], F1, 20.4, "#f6e2c4", [(32.0, 38.0, 18.6), (51.0, 57.0, 18.6), (70.0, 76.0, 18.6)])
    for x in (44.5, 63.5):
        b.box([x, (F1 + 20.4) / 2.0, -24.5], [1.0, 20.4 - F1, 19.0], "#f6e2c4")
    for k, x in enumerate((35.0, 54.0, 73.0)):
        b.box([x - 4.4, F1 + 6.0, -13.85], [1.8, 1.4, 0.3], GOLD)
    _bed(b, 31.0, -29.4, F1, "z-", CHERRY)
    _table(b, 41.4, -31.6, F1, 3.4, 3.0, 2.9, WOOD_LIGHT, WOOD)
    b.box([41.4, F1 + 3.9, -31.8], [1.0, 2.0, 1.0], CREAM, material="neon")
    _bed(b, 54.0, -29.4, F1, "z-", TEAL)
    _shelf(b, 61.9, -20.0, F1, "x-", 5.0, 7.0, (CHERRY, GOLD, SKYBLUE, WHITE), rng)
    b.box([73.0, F1 + 1.4, -29.8], [10.0, 2.8, 5.0], WHITE)
    _wrap(b.box([73.0, F1 + 2.9, -29.8], [8.8, 0.5, 4.0], POP, decal="popcorn_drift2"))
    for k in range(5):
        _puff(b, 69.6 + k * 1.7, F1 + 3.0, -29.8 + (k % 2) * 1.2 - 0.6, 1.4, rng)
    b.cyl([78.6, F1 + 3.6, -31.6], [0.6, 3.0, 0.6], GOLD, material="metal")
    _board(b, inner[0], F1 + 5.0, -24.0, 7.0, 4.6, "popcorn_colonel", "x+", GOLD)
    strip_light(b, 54.0, -10.0, 20.4, 50.0, "x", WARM)
    for x in (35.0, 54.0, 73.0):
        strip_light(b, x, -23.0, 20.4, 9.0, "x", WARM)
    strip_light(b, 54.0, -18.0, 9.6, 46.0, "x", WARM)
    strip_light(b, 34.0, -1.0, 9.6, 12.0, "x", WARM)

    # the balcony over the way in, its canopy, and the iron stair at the back
    slab(b, rect(9.0, 24.0, -24.0, -6.0), F1, 1.4, trim, studs=True)
    _band(b, rect(9.0, 24.0, -24.0, -6.0), 8.8, 9.4, 0.3, GOLD, sides=("x-", ))
    room_walls(b, rect(9.0, 24.0, -24.0, -6.0), 0.8, F1, F1 + 2.8, "#2a7aa8", doors={"z-": [(12.0, 23.0, 99.0)]}, sides=("x-", "z-"))
    for z in (-23.0, -7.0):
        b.box([10.0, (0.4 + 9.0) / 2.0, z], [1.2, 8.6, 1.2], GOLD)
    for k in range(4):
        b.box([12.0 + k * 3.4, 8.85, -15.0], [1.0, 0.3, 1.0], "#fff0b0", material="neon", collide=False)
    _awning(b, "x-", x0, -10.0, 11.0, 19.6, 3.6, PLUM, CREAM)
    iron = STEEL_DARK
    slab(b, rect(84.0, 92.0, -14.0, -4.0), F1, 0.8, iron)
    flight(b, "z", -14.0, -28.0, 84.0, 91.0, F1, ROOF, iron, fill=9.6, rise=LV)
    slab(b, rect(84.0, 92.0, -36.0, -28.0), ROOF, 0.8, iron)
    b.box([91.4, (ROOF - 0.8) / 2.0, -35.4], [1.0, ROOF - 0.8, 1.0], iron)
    b.box([91.4, (ROOF - 0.8) / 2.0, -28.8], [1.0, ROOF - 0.8, 1.0], iron)
    _rail(b, "z", 91.7, -36.0, -28.0, ROOF, GOLD)
    _rail(b, "x", -35.7, 84.6, 91.4, ROOF, GOLD)
    # the roof: planters, deck chairs, a bar under a striped cloth, the name
    for k, (x, z, w, q) in enumerate(((30.0, -32.4, 9.0, 3.0), (60.0, -32.4, 18.0, 3.0), (46.0, 3.0, 22.0, 3.0), (72.0, 3.0, 16.0, 3.0))):
        _planter(b, x, z, ROOF, w, q, rng, ("#ff8ab0", BUTTER, CHERRY, "#ffffff"))
    for k in range(3):
        x = 50.0 + k * 6.0
        b.box([x, ROOF + 0.8, -10.0], [2.8, 0.4, 5.4], (CHERRY, BUTTER, SKYBLUE)[k])
        b.box([x, ROOF + 1.9, -12.9], [2.8, 2.6, 0.5], (CHERRY, BUTTER, SKYBLUE)[k])
        b.box([x, ROOF + 0.3, -10.0], [2.2, 0.6, 4.4], WOOD_LIGHT)
    b.box([74.0, ROOF + 1.7, -22.0], [3.0, 3.4, 12.0], WOOD_LIGHT)
    b.box([74.0, ROOF + 3.6, -22.0], [3.8, 0.4, 12.8], WOOD_DARK)
    for zz in (-27.6, -16.4):
        b.box([74.0, ROOF + 6.6, zz], [0.6, 5.6, 0.6], WOOD_DARK)
    for k in range(6):
        slab(b, rect(69.0, 79.0, -29.0 + k * 2.333, -29.0 + (k + 1) * 2.333), ROOF + 9.8, 0.5, CHERRY if k % 2 else CREAM)
    _sign_frame(b, 28.0, ROOF, -13.0, "HOTEL", 6.4, "x-")
    _mark(b, 40.0, -10.0, "the Cornucopia Hotel", "shp", F1)
    _mark(b, 56.0, -16.0, "the hotel roof", "hpc", ROOF)


def _planter(b: Area, x: float, z: float, y: float, w: float, q: float, rng: random.Random, colours: Sequence[str]) -> None:
    """A box of flowers."""
    b.box([x, y + 0.8, z], [w, 1.6, q], WOOD_LIGHT)
    b.box([x, y + 1.7, z], [w - 0.6, 0.3, q - 0.6], "#5a3a22")
    n = max(2, int(max(w, q) // 1.9))
    for k in range(n):
        u = (k + 0.5) / n - 0.5
        px, pz = (x + u * (w - 1.0), z + rng.uniform(-0.6, 0.6)) if w >= q else (x + rng.uniform(-0.6, 0.6), z + u * (q - 1.0))
        h = rng.uniform(0.8, 1.7)
        b.box([px, y + 1.8 + h / 2.0, pz], [0.5, h, 0.5], (CORN, GRASS_HI)[k % 2], collide=False)
        b.box([px, y + 1.8 + h + 0.35, pz], [0.76, 0.7, 0.76], colours[k % len(colours)], collide=False)


def _sign_frame(b: Area, x: float, y: float, z: float, text: str, h: float, facing: str) -> None:
    """A name in big letters on a scaffold on a roof: each letter a board,
    lit from under."""
    dx, dz = SIDE_OUT[facing]
    pitch = h * 0.86
    w = pitch * len(text)
    board_letters(b, x, y + 3.6 + h / 2.0, z, text, h, CREAM, CHERRY, facing=facing, depth=0.8)
    for k in range(len(text) + 1):
        u = -w / 2.0 + w * k / len(text)
        u = min(max(u, -w / 2.0 + 0.4), w / 2.0 - 0.4)
        b.box([x - dx * 0.5 + (0.0 if dx else u), y + (3.4 + h) / 2.0, z - dz * 0.5 + (0.0 if dz else u)],
              [0.7, 3.4 + h, 0.7], STEEL_DARK, material="metal")
    for yy in (y + 3.2, y + 3.8 + h):
        b.box([x - dx * 0.2, yy, z - dz * 0.2], [0.8 if dx else w, 0.6, 0.8 if dz else w], GOLD_DARK)
    b.box([x + dx * 0.95, y + 3.1, z + dz * 0.95], [1.5 if dx else w - 0.4, 0.4, 1.5 if dz else w - 0.4], GOLD_DARK)
    b.box([x + dx * 1.2, y + 3.4, z + dz * 1.2], [0.5 if dx else w - 1.0, 0.3, 0.5 if dz else w - 1.0], WARM, material="neon",
          collide=False)


# ================================================================== diner
def _diner(b: Area, s: Surfaces, d: Drifts) -> None:
    """Salt & Butter.  One storey, so its roof comes out level with the drift:
    people walk off the street on to it, between a salt shaker and a butter
    dish the size of garages, and down a stair into the kitchen's smell."""
    x0, x1, z0, z1 = DINER
    s.reserve(DINER)
    d.bar(DINER)
    body, trim = "#ff7a6a", STEEL
    doors = {"x-": [(-146.0, -136.0, 8.6)], "z-": [(44.0, 52.0, 8.6)]}
    _storey(b, DINER, 0.0, 9.6, body, doors,
            {"x-": [(-133.0, -124.0, 3.0, 8.0)], "z-": [(28.0, 40.0, 3.0, 8.0), (56.0, 66.0, 3.0, 8.0)],
             "z+": [(30.0, 42.0, 3.0, 8.0), (48.0, 60.0, 3.0, 8.0)]}, CREAM, bars=2)
    for y in (1.2, 2.2):
        _band(b, DINER, y, y + 0.4, 0.3, trim, [("x-", -147.2, -134.8), ("z-", 42.8, 53.2)], material="metal")
    inner = _inside(DINER)
    up = rect(68.0, 76.0, -141.4, -126.0)
    _tiles(b, inner, F0, "popcorn_checker", 10.0)
    _sills(b, DINER, doors, F0, CREAM)
    _floor(b, DINER, F1, 0.8, "#f2e2c0", [up])
    # the counter, its stools, the hot plate behind it, the pie
    b.box([46.0, F0 + 1.7, -130.0], [30.0, 3.4, 3.0], CHERRY)
    b.box([46.0, F0 + 3.6, -130.0], [30.8, 0.4, 3.8], STEEL, material="metal")
    b.box([46.0, F0 + 1.7, -131.62], [29.0, 0.6, 0.24], CREAM, collide=False)
    for k in range(8):
        _stool(b, 33.0 + k * 3.7, -133.6, F0, (CHERRY, TEAL)[k % 2])
    b.box([44.0, F0 + 1.6, -123.6], [26.0, 3.2, 3.0], STEEL, material="metal")
    b.box([38.0, F0 + 3.35, -123.6], [10.0, 0.3, 2.6], INK)
    b.box([54.0, F0 + 4.2, -123.4], [4.0, 2.0, 2.0], CHERRY, material="metal")
    b.box([29.6, F0 + 3.6, -124.0], [4.4, 7.2, 3.6], WHITE)
    b.box([58.0, F0 + 4.6, -130.0], [2.6, 1.6, 2.2], "#dff4ff", material="glass", alpha=0.35)
    b.box([58.0, F0 + 4.1, -130.0], [1.8, 0.6, 1.6], "#d8923e", collide=False)
    for k in range(3):
        b.box([34.0 + k * 9.0, F0 + 4.1, -130.0], [0.7, 0.7, 0.7], (CHERRY, BUTTER, WHITE)[k], collide=False)
    _board(b, 44.0, F0 + 6.6, inner[3], 13.0, 4.4, "popcorn_menu", "z-", STEEL)
    # booths under the south windows, the jukebox by the door
    for k, x in enumerate((33.0, 61.0)):
        for m, sx in enumerate((-4.4, 4.4)):
            b.box([x + sx, F0 + 0.9, -150.6], [2.6, 1.8, 6.4], TEAL)
            b.box([x + sx * 1.32, F0 + 3.0, -150.6], [0.8, 2.6, 6.4], TEAL)
        _table(b, x, -150.6, F0, 4.6, 6.0, 2.9, CREAM, STEEL)
        b.box([x, F0 + 3.4, -152.4], [0.8, 1.2, 0.8], SALT)
        b.box([x + 1.0, F0 + 3.3, -152.4], [0.8, 1.0, 0.8], CHERRY)
    b.box([28.0, F0 + 3.0, -151.4], [3.0, 6.0, 4.4], PLUM)
    b.box([29.6, F0 + 4.2, -151.4], [0.3, 2.8, 3.4], "#ffd84a", material="neon", collide=False)
    b.box([28.0, F0 + 6.4, -151.4], [3.4, 0.8, 4.8], GOLD, material="metal")
    flight(b, "z", -126.0, -141.4, 68.0, 76.0, F0, F1, "#f2c89a", fill=F0, rise=LV, lights=WARM)
    strip_light(b, 44.0, -127.0, 9.6, 30.0, "x", WARM)
    strip_light(b, 46.0, -142.0, 9.6, 34.0, "x", WARM)
    supply_ammo(b, 73.0, F0, -149.0, "x-")
    # the roof
    _parapet(b, DINER, F1, 1.6, body, {"x-": [(-131.4, -121.6)], "z+": [(28.0, 62.0)]}, trim)
    _rail(b, "z", 67.7, -141.4, -126.0, F1, STEEL)
    _rail(b, "x", -125.7, 68.0, 75.4, F1, STEEL)
    sx, sz = 34.0, -148.0
    b.box([sx, F1 + 4.0, sz], [6.0, 8.0, 6.0], WHITE)
    b.box([sx, F1 + 3.4, sz], [6.3, 2.6, 6.3], SKYBLUE)
    b.box([sx, F1 + 9.0, sz], [6.6, 2.0, 6.6], STEEL, material="metal")
    b.box([sx, F1 + 10.5, sz], [4.6, 1.0, 4.6], STEEL, material="metal")
    for dx, dz in ((-1.2, -1.2), (1.2, -1.2), (-1.2, 1.2), (1.2, 1.2), (0.0, 0.0)):
        b.box([sx + dx, F1 + 11.05, sz + dz], [0.6, 0.12, 0.6], INK, collide=False)
    bx, bz = 54.0, -148.0
    b.box([bx, F1 + 0.5, bz], [15.0, 1.0, 8.0], "#bfe0f2")
    b.box([bx, F1 + 3.0, bz], [11.0, 4.0, 4.6], BUTTER)
    b.box([bx + 4.4, F1 + 3.1, bz], [2.3, 4.3, 4.9], "#ffe88a")
    b.box([bx - 6.6, F1 + 1.6, bz], [1.0, 1.4, 4.4], "#bfe0f2")
    board_letters(b, x0 - 0.45, 11.6, -141.0, "SALT & BUTTER", 1.6, CREAM, CHERRY, facing="x-")
    for x, z, c in ((44.0, -128.0, CHERRY), (56.0, -132.0, TEAL)):
        _table(b, x, z, F1, 4.0, 4.0, 2.7, CREAM, STEEL)
        b.cyl([x, F1 + 5.0, z], [0.4, 10.0, 0.4], WOOD_LIGHT)
        for k in range(3):
            w = 9.0 - k * 2.8
            slab(b, rect(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0), F1 + 9.4 + k * 0.7, 0.7, c if k % 2 == 0 else CREAM)
    _mark(b, 48.0, -138.0, "the Salt & Butter", "she", F0)
    _mark(b, 48.0, -138.0, "the diner roof", "hc", F1)


# ============================================================ Main Street
def _street(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Main Street twice over: the trench the crew dug down the middle of it,
    a cut from it to every shop door, and the street people use now, ten units
    up on the popcorn."""
    d.heap(rect(-132.0, 138.0, -276.0, 12.0), _depth)
    # level where people walk along the shop fronts and through the alleys
    for r in (rect(-24.0, -12.0, -162.0, -24.0), rect(12.0, 24.0, -162.0, -24.0), rect(-96.0, -24.0, -66.0, -54.0),
              rect(-96.0, -24.0, -108.0, -96.0), rect(24.0, 108.0, -48.0, -36.0), rect(24.0, 108.0, -120.0, -108.0),
              rect(-102.0, -84.0, -138.0, -114.0), rect(84.0, 102.0, -48.0, 0.0), rect(-102.0, -66.0, -96.0, -66.0)):
        d.flat(r, 6)
    for r in CUTS:
        d.dig(r)
    d.dig(TRENCH)
    # the road at the bottom, its middle line, the pavings in the cuts
    s.lay(rect(-6.0, 6.0, -168.0, 12.0), 0.2, ASPHALT)
    for k in range(17):
        b.box([0.0, 0.23, -156.0 + k * 10.0], [0.7, 0.06, 5.0], BUTTER, collide=False)
    for r in CUTS:
        s.lay(r, F0, PAVING, studs=True)
        x0, x1, z0, z1 = r
        edge = x1 - 0.6 if x1 <= 0 else x0 + 0.6
        b.box([edge, F0 + 0.04, (z0 + z1) / 2.0], [1.0, 0.08, z1 - z0], PAVING_HI, collide=False)

    # planks over the trench, and over the cuts
    for z in (-57.0, -102.0, -114.0, -156.0):
        _plank(b, rect(-8.0, 8.0, z - 3.2, z + 3.2), 10.0, "x")
    _plank(b, rect(-17.6, -11.2, -86.0, -70.0), 10.0, "z")
    # and between the roofs: hotel to station, Bijou to dentist to museum
    _plank(b, rect(38.0, 44.4, -49.0, -35.0), ROOF + 0.4, "z")
    _plank(b, rect(-52.4, -46.0, -67.0, -53.0), ROOF + 0.4, "z")
    _plank(b, rect(-52.4, -46.0, -109.0, -95.0), ROOF + 0.4, "z")
    _gantry(b)

    # what the crew left down there: sacks of salt to shoot over, barrows
    for (x, z, along) in ((-3.0, -8.0, "x"), (2.6, -50.0, "x"), (-2.6, -108.0, "x"), (3.0, -146.0, "x")):
        _sacks(b, x, z, 6.4, along, 0.2)
    for (x, z, c) in ((3.6, -31.0, CHERRY), (-3.4, -92.0, TEAL), (3.8, -124.0, GOLD)):
        _barrow(b, x, z, 0.2, c)
    for (x, z) in ((-5.1, -14.0), (5.1, -42.0), (-5.1, -64.0), (-5.1, -110.0), (5.1, -128.0), (-5.1, -152.0)):
        b.box([x, 3.8, z], [0.6, 7.4, 0.6], WOOD_DARK)
        b.box([x + (0.7 if x < 0 else -0.7), 7.2, z], [1.6, 0.4, 0.4], WOOD_DARK, collide=False)
        b.box([x + (1.1 if x < 0 else -1.1), 6.45, z], [0.9, 1.1, 0.9], WARM, material="neon", collide=False)
    barrel_spot(b, 14.0, F0, -92.0)
    barrel_spot(b, -14.0, F0, -122.6)
    _mark(b, 0.0, -40.0, "the trench", "r")
    _mark(b, 14.0, -78.0, "the forecourt", "sh", F0)


def _depth(x: float, z: float) -> float:
    """How many levels of popcorn lie on the town here: six on the streets,
    less behind the shops, and up into the hills past the last houses."""
    out = max(-99.0 - x, x - 105.0, 0.0)
    lv = 6.2 - out / 6.0 + _roll(x, z, 2.0) * 1.1
    if z < -250.0:
        lv = max(lv, 6.0 + (-250.0 - z) / 5.0)
    return max(0.0, lv)


CUTS = (rect(-24.0, -6.0, -42.0, -18.0), rect(6.0, 24.0, -24.0, -6.0), rect(6.0, 24.0, -96.0, -60.0),
        rect(-24.0, -6.0, -84.0, -72.0), rect(-24.0, -6.0, -144.0, -120.0), rect(6.0, 24.0, -150.0, -132.0),
        rect(6.0, 78.0, -168.0, -156.0))


def _sacks(b: Area, x: float, z: float, w: float, along: str, y: float) -> None:
    """Sacks of salt, stacked breast high."""
    n = max(2, int(w // 2.1))
    for row in range(3):
        m = n - (row % 2)
        for k in range(m):
            u = (k - (m - 1) / 2.0) * (w / n)
            size = [w / n - 0.1, 1.3, 2.6 - row * 0.3]
            b.box([x + (u if along == "x" else 0.0), y + 0.65 + row * 1.3, z + (0.0 if along == "x" else u)],
                  size if along == "x" else [size[2], size[1], size[0]], (SALT, "#e6ecf4", "#dfe6f2")[(k + row) % 3])


def _barrow(b: Area, x: float, z: float, y: float, colour: str) -> None:
    b.box([x, y + 2.0, z], [3.0, 1.4, 4.4], colour)
    _wrap(b.box([x, y + 2.9, z], [2.6, 0.6, 3.9], POP, decal="popcorn_drift3"))
    b.box([x, y + 0.7, z + 1.4], [2.4, 1.3, 0.4], WOOD_DARK)
    b.cyl([x, y + 0.9, z - 2.4], [1.8, 0.5, 1.8], INK, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    for sx in (-1.1, 1.1):
        b.box([x + sx, y + 2.3, z + 2.9], [0.3, 0.3, 1.8], WOOD, collide=False)


def _gantry(b: Area) -> None:
    """The footbridge over the street from the dentist's roof to the fire
    station's, with the town's name along it both ways."""
    r = rect(-24.0, 24.0, -84.6, -77.4)
    slab(b, r, ROOF, 0.6, WOOD_LIGHT, studs=True)
    for z in (-84.2, -77.8):
        b.box([0.0, ROOF - 1.1, z], [47.6, 1.0, 0.6], CHERRY, material="metal")
        _rail(b, "x", z, -23.4, 23.4, ROOF, CHERRY, h=3.4, every=6.0, bar=GOLD)
    for k in range(8):
        b.box([-21.0 + k * 6.0, ROOF - 0.9, -81.0], [0.6, 0.6, 6.0], CHERRY_DARK, material="metal")
    for z, facing in ((-85.0, "z-"), (-77.0, "z+")):
        for k, h in enumerate((5.0, 6.4, 5.0)):
            b.box([(k - 1) * 17.0, ROOF + 1.8 - (0.0 if k == 1 else 0.6), z], [17.0 if k == 1 else 12.0, h, 0.5], CHERRY)
        for u in (-8.8, 8.8):
            b.box([u, ROOF + 1.8, z], [0.6, 7.2, 0.9], GOLD)
        out = -1.0 if facing == "z-" else 1.0
        board_letters(b, 0.0, ROOF + 1.7, z + out * 0.26, "BUTTERFIELD", 3.0, CREAM, CHERRY, facing=facing)


# =================================================== on top of the popcorn
def _litter(b: Area, d: Drifts, rng: random.Random) -> None:
    """What sticks out of the street, and what has been put down on it since:
    the tops of the street lamps, the roof of the 9:15 bus, a snowman of the
    local kind, sledges."""
    for (x, z) in ((-21.0, -48.0), (21.0, -48.0), (-21.0, -93.0), (21.0, -111.0), (-21.0, -153.0), (21.0, -126.0),
                   (21.0, -30.0), (-27.0, -60.0), (90.0, -42.0), (90.0, -114.0), (-93.0, -102.0)):
        _lamp(b, x, z)
    # the 9:15, on its way to the works
    y = 6 * LV
    bx, bz = -15.0, -103.0
    b.box([bx, y + 0.2, bz + 0.6], [7.4, 2.4, 9.0], CHERRY, material="metal")
    b.box([bx, y + 1.7, bz + 0.6], [6.6, 0.6, 8.2], CREAM)
    b.box([bx + 3.75, y + 0.6, bz + 0.6], [0.12, 1.0, 7.6], "#bfe6f4", collide=False)
    b.box([bx, y + 2.6, bz + 3.4], [5.4, 1.2, 0.6], INK)
    wall_sign(b, bx, y + 2.6, bz + 4.1, 5.0, 1.0, sign_decal("9:15 WORKS", INK, BUTTER, 5.0), "z+", INK)
    # stop: a road sign, up to its neck
    b.cyl([16.0, y + 0.6, -52.6], [0.4, 3.2, 0.4], STEEL, material="metal")
    wall_sign(b, 16.0, y + 3.2, -52.9, 2.8, 2.8, sign_decal("STOP", CHERRY, WHITE, 1.0), "z-", CHERRY)
    # letterbox, telephone box
    b.box([-20.4, y + 0.6, -66.0], [2.6, 3.4, 2.6], "#2a5ab8")
    b.box([-20.4, y + 2.6, -66.0], [2.8, 0.6, 2.8], "#1e4690")
    b.box([20.2, y + 1.4, -105.6], [3.4, 5.0, 3.4], CHERRY)
    b.box([20.2, y + 4.2, -105.6], [3.8, 0.6, 3.8], CHERRY_DARK)
    for a, c in ((0.0, 1.0), (1.0, 0.0)):
        for e in (-1.0, 1.0):
            b.box([20.2 + a * e * 1.74, y + 1.8, -105.6 + c * e * 1.74], [0.1 if a else 2.2, 3.0, 0.1 if c else 2.2], "#bfe6f4",
                  collide=False)
    # sledges: works trays with a rope on
    for (x, z, c, t) in ((-14.0, -118.0, "#2f8a4a", 0.0), (15.0, -121.0, SKYBLUE, 0.0), (-100.0, -84.0, CHERRY, 0.0)):
        yy = d.top(x, z)
        b.box([x, yy + 0.3, z], [2.6, 0.5, 4.6], c)
        b.box([x, yy + 0.9, z - 2.2], [2.6, 0.9, 0.4], c)
    # boulders of it: cover on the open drift
    for (x, z, q) in ((-78.0, -81.0, 4.4), (96.0, -20.0, 4.0), (92.0, -138.0, 4.6), (-93.0, -147.0, 4.2), (60.0, -114.0, 3.6),
                      (-39.0, -60.0, 3.6), (17.0, -33.6, 3.2), (-17.0, -108.6, 0.0)):
        if q:
            _boulder(b, x, z, d.top(x, z), q, rng)
    _popman(b, -81.0, -90.0, d.top(-81.0, -90.0))


def _popman(b: Area, x: float, z: float, y: float) -> None:
    """The snowman, round here."""
    b.box([x, y + 1.8, z], [4.4, 3.6, 4.0], PUFFS[1])
    b.box([x, y + 4.6, z], [3.4, 2.4, 3.0], PUFFS[0])
    b.box([x, y + 6.8, z], [2.4, 2.2, 2.4], PUFFS[3])
    b.box([x, y + 5.8, z], [3.0, 0.5, 2.8], CHERRY)
    b.box([x + 1.0, y + 4.6, z + 1.6], [0.7, 2.2, 0.3], CHERRY, collide=False)
    for dx in (-0.55, 0.55):
        b.box([x + dx, y + 7.2, z + 1.24], [0.35, 0.35, 0.1], INK, collide=False)
    b.box([x, y + 6.7, z + 1.7], [0.4, 0.4, 1.0], "#f58a1f", collide=False)
    b.box([x, y + 8.0, z], [3.2, 0.3, 3.2], INK)
    _wrap(b.box([x, y + 9.1, z], [2.2, 2.0, 2.2], CREAM, decal="popcorn_stripes"))
    for sx in (-1.0, 1.0):
        b.box([x + sx * 2.9, y + 5.2, z], [2.6, 0.3, 0.3], WOOD_DARK, r=[0.0, 0.0, sx * 0.5], collide=False)


# ==================================================== Buttercup Crescent
class Plot:
    """A building in its own directions: ``u`` along its front (left to right
    as you look at it), ``v`` from the front inwards; sides by name."""

    def __init__(self, area: Rect, front: str) -> None:
        self.area, self.front = area, front
        x0, x1, z0, z1 = area
        self.deep_x = front[0] == "x"
        self.w = (z1 - z0) if self.deep_x else (x1 - x0)
        self.d = (x1 - x0) if self.deep_x else (z1 - z0)
        opposite = {"x-": "x+", "x+": "x-", "z-": "z+", "z+": "z-"}
        left = {"x+": "z+", "x-": "z-", "z+": "x-", "z-": "x+"}[front]
        self.side = {"front": front, "back": opposite[front], "left": left, "right": opposite[left]}

    def at(self, u: float, v: float) -> Tuple[float, float]:
        x0, x1, z0, z1 = self.area
        return {"x+": (x1 - v, z1 - u), "x-": (x0 + v, z0 + u), "z+": (x0 + u, z1 - v), "z-": (x1 - u, z0 + v)}[self.front]

    def rect(self, u0: float, u1: float, v0: float, v1: float) -> Rect:
        (xa, za), (xb, zb) = self.at(u0, v0), self.at(u1, v1)
        return rect(xa, xb, za, zb)

    def size(self, wu: float, h: float, wv: float) -> List[float]:
        return [wv, h, wu] if self.deep_x else [wu, h, wv]

    def box(self, b: Area, u: float, y: float, v: float, wu: float, h: float, wv: float, c: str, **kw) -> dict:
        x, z = self.at(u, v)
        return b.box([x, y, z], self.size(wu, h, wv), c, **kw)

    def span(self, side: str, a: float, c: float) -> Tuple[str, float, float]:
        """An opening from ``a`` to ``c`` (in u on the front and the back, in v
        on the sides) as that wall of the world has it."""
        if side in ("front", "back"):
            pa, pc = self.at(a, 0.0), self.at(c, 0.0)
        else:
            pa, pc = self.at(0.0, a), self.at(0.0, c)
        real = self.side[side]
        k = 1 if real[0] == "x" else 0
        return real, min(pa[k], pc[k]), max(pa[k], pc[k])

    def openings(self, spec: Dict[str, Sequence[Tuple[float, ...]]]) -> Dict[str, List[Tuple[float, ...]]]:
        out: Dict[str, List[Tuple[float, ...]]] = {}
        for side, spans in spec.items():
            for sp in spans:
                real, a, c = self.span(side, sp[0], sp[1])
                out.setdefault(real, []).append((a, c) + tuple(sp[2:]))
        return out

    def flight(self, b: Area, along: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
               **kw) -> None:
        """A stair along ``u`` or ``v``."""
        if along == "u":
            p, q = self.at(near, lo), self.at(far, hi)
            k = 1 if self.deep_x else 0
        else:
            p, q = self.at(lo, near), self.at(hi, far)
            k = 0 if self.deep_x else 1
        axis = "x" if k == 0 else "z"
        flight(b, axis, p[k], q[k], min(p[1 - k], q[1 - k]), max(p[1 - k], q[1 - k]), y0, y1, colour, **kw)

    def rail(self, b: Area, along: str, at: float, lo: float, hi: float, y: float, colour: str, **kw) -> None:
        if along == "u":
            p, q = self.at(lo, at), self.at(hi, at)
            k = 1 if self.deep_x else 0
        else:
            p, q = self.at(at, lo), self.at(at, hi)
            k = 0 if self.deep_x else 1
        _rail(b, "x" if k == 0 else "z", p[1 - k], min(p[k], q[k]), max(p[k], q[k]), y, colour, **kw)

    def face(self, local: str) -> str:
        """``out`` (to the street), ``in``, ``left``, ``right`` as a facing."""
        return {"out": self.side["front"], "in": self.side["back"], "left": self.side["left"], "right": self.side["right"]}[local]


HOMES = (
    # where, which way it looks, walls, roof, whose it is
    (rect(-102.0, -66.0, -204.0, -174.0), "x+", "#ffd35a", "#c8423a", "mother"),
    (rect(-102.0, -66.0, -246.0, -216.0), "x+", "#8ad0f0", "#5a6ab8", "party"),
    (rect(66.0, 102.0, -204.0, -174.0), "x-", "#ff9ab8", "#7a4a9a", "tidy"),
    (rect(66.0, 102.0, -246.0, -216.0), "x-", "#a8dc8a", "#2f8a6a", "band"),
)


def _crescent(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Buttercup Crescent: four of the company's houses round a green, the
    popcorn blown up to their back bedrooms; and the south gate."""
    for r in (rect(-6.0, 6.0, -174.0, -162.0), rect(-60.0, 60.0, -186.0, -174.0), rect(-60.0, -42.0, -240.0, -174.0),
              rect(42.0, 60.0, -240.0, -174.0), rect(-60.0, 60.0, -240.0, -228.0), rect(-12.0, 12.0, -280.0, -228.0)):
        d.clear(r)
    road = ASPHALT
    s.lay(rect(-6.0, 6.0, -174.0, -168.0), 0.2, road)
    for r in (rect(-58.0, 58.0, -184.0, -174.0), rect(-58.0, -46.0, -238.0, -184.0), rect(46.0, 58.0, -238.0, -184.0),
              rect(-46.0, 46.0, -238.0, -228.0), rect(-8.0, 8.0, -281.0, -238.0)):
        s.lay(r, 0.2, road)
    for area, front, wallc, roofc, who in HOMES:
        _home(b, s, d, area, front, wallc, roofc, who, rng)
    # the green in the middle, a hill of popcorn with the bandstand on it
    gx, gz = 0.0, -207.0
    d.dig(rect(-18.0, 18.0, -216.0, -198.0))
    s.reserve(rect(-18.0, 18.0, -216.0, -198.0))
    top = 4.8
    slab(b, rect(-18.0, 18.0, -216.0, -198.0), top, top, CREAM, studs=True)
    for sx in (-1.0, 1.0):
        flight(b, "x", sx * 28.8, sx * 18.0, gz - 3.0, gz + 3.0, 0.0, top, CREAM_DARK, fill=0.0, rise=LV)
    d.dig(rect(-30.0, 30.0, -210.0, -204.0))
    for k in range(6):
        px = -15.0 + (k % 3) * 15.0
        pz = gz - 7.4 if k < 3 else gz + 7.4
        b.cyl([px, top + 5.0, pz], [1.0, 10.0, 1.0], WHITE)
        b.box([px, top + 0.4, pz], [1.8, 0.8, 1.8], CHERRY)
    for k in range(5):
        i = -1.0 + k * 1.9
        slab(b, rect(-18.0 + i * 1.6, 18.0 - i * 1.6, -216.0 + i, -198.0 - i), top + 11.2 + k * 1.2, 1.2, CHERRY if k % 2 == 0 else CREAM)
    b.box([gx, top + 17.4, gz], [2.0, 2.4, 2.0], GOLD, material="metal")
    for u in (-14.4, 14.4):
        _rail(b, "x", gz - 8.6 if u < 0 else gz + 8.6, -14.0, 14.0, top, WHITE, h=2.6)
    b.box([4.0, top + 0.6, gz], [8.0, 1.2, 6.0], PLUM, studs=True)
    b.box([-9.0, top + 1.2, gz - 4.6], [4.0, 2.4, 2.4], GOLD, material="metal")          # the tuba's case
    _wrap(b.cyl([9.6, top + 2.2, gz + 4.0], [4.4, 3.2, 4.4], CREAM, decal="popcorn_stripes", r=[math.pi / 2.0, 0.0, 0.0]))
    supply_ammo(b, -9.6, top, gz + 4.6, "z-")
    _mark(b, 0.0, -207.0, "the bandstand", "she", top)
    _gate(b, s, d)


def _gate(b: Area, s: Surfaces, d: Drifts) -> None:
    """The town's south gate: two popcorn boxes with a sign across them."""
    for sx in (-1.0, 1.0):
        cx = sx * 15.0
        r = rect(cx - 5.0, cx + 5.0, -258.0, -248.0)
        s.reserve(r)
        d.bar(rect(min(cx - 6.0, cx + 6.0) + sx * 3.0, max(cx - 6.0, cx + 6.0) + sx * 3.0, -258.0, -246.0))
        b.box([cx, 9.0, -253.0], [9.0, 18.0, 9.0], CREAM)
        for side in ("x-", "x+", "z-", "z+"):
            at, lo, hi = _face(rect(cx - 4.5, cx + 4.5, -257.5, -248.5), side)
            _stripes(b, side, at, lo, hi, 0.0, 17.0, 1.5, 0.3)
        slab(b, rect(cx - 5.2, cx + 5.2, -258.2, -247.8), 18.6, 1.6, GOLD)
        rng = random.Random(int(cx) + 40)
        for k in range(9):
            b.box([cx + rng.uniform(-3.6, 3.6), 19.2 + rng.uniform(0.0, 1.6), -253.0 + rng.uniform(-3.6, 3.6)],
                  [rng.uniform(2.0, 3.4)] * 3, PUFFS[k % 4])
    b.box([0.0, 20.6, -253.0], [20.0, 6.0, 1.6], CHERRY)
    b.box([0.0, 24.0, -253.0], [21.0, 0.8, 2.2], GOLD)
    b.box([0.0, 17.2, -253.0], [21.0, 0.8, 2.2], GOLD)
    b.box([0.0, 20.6, -254.0], [18.6, 5.2, 0.4], CREAM, r=[0.0, math.pi, 0.0], decal="popcorn_welcome", collide=False)
    b.box([0.0, 20.6, -252.0], [18.6, 5.2, 0.4], CREAM, decal="popcorn_leaving", collide=False)
    _mark(b, 0.0, -262.0, "the south gate", "er")


def _home(b: Area, s: Surfaces, d: Drifts, area: Rect, front: str, colour: str, roof: str, who: str,
          rng: random.Random) -> None:
    """One of the company's houses: a room and a kitchen down, a stair, two
    bedrooms up; the front door on its path, a bedroom window at the back
    that opens straight on to the drift."""
    p = Plot(area, front)
    s.reserve(area)
    d.bar(area)
    path = p.rect(12.0, 24.0, -6.0, 0.0)
    d.clear(path)
    s.lay(path, F0, PAVING, studs=True)
    d.flat(p.rect(-6.0, p.w + 6.0, p.d, p.d + 6.0), 6)
    door = {"front": [(13.0, 20.0, 8.6)]}
    doors = p.openings(door)
    trim = WHITE
    _storey(b, area, 0.0, 9.8, colour, doors,
            p.openings({"front": [(3.0, 9.0, 3.4, 7.8), (23.0, 28.0, 3.4, 7.8)], "left": [(8.0, 16.0, 3.4, 7.8)],
                        "right": [(8.0, 16.0, 3.4, 7.8)]}), trim, box="#ff8ab0")
    up_doors = p.openings({"back": [(17.0, 25.0, 18.4)]})
    _storey(b, area, 9.8, 19.0, colour, up_doors,
            p.openings({"front": [(4.0, 11.0, 13.0, 17.4), (19.0, 26.0, 13.0, 17.4)], "left": [(14.0, 22.0, 13.0, 17.4)],
                        "right": [(14.0, 22.0, 13.0, 17.4)]}), trim)
    inner = _inside(area)
    stair = p.rect(2.0, 9.0, 14.0, 29.4)
    _floor(b, inner, F0, F0, BOARD)
    _sills(b, area, doors, F0, BOARD)
    _floor(b, inner, F1, 0.8, "#d8b078", [stair])
    _floor(b, area, 20.2, 1.2, roof)
    # the roof, in steps, and the popcorn lying on it
    x0, x1, z0, z1 = area
    n = 5
    for k in range(n):
        i = 1.0 + k * (p.w / 2.0 - 1.6) / n
        r = p.rect(i - 2.0, p.w - i + 2.0, -1.6, p.d + 1.6)
        slab(b, r, 20.2 + 1.5 * (k + 1), 1.5, roof if k % 2 == 0 else _shade(roof, -0.12))
    for k in range(7):
        v = 1.0 + k * (p.d - 2.0) / 6.0
        u = p.w / 2.0 + rng.uniform(-6.0, 6.0)
        lift = 27.6 - abs(u - p.w / 2.0) * 0.42
        x, z = p.at(u, v)
        b.box([x, lift, z], [rng.uniform(3.0, 5.6), rng.uniform(1.0, 2.0), rng.uniform(3.0, 5.6)], PUFFS[k % 4])
    p.box(b, 26.0, 27.0, 28.0, 3.4, 7.0, 3.4, "#b85a3a")
    p.box(b, 26.0, 30.7, 28.0, 4.0, 0.6, 4.0, "#8a3a24")
    # the porch
    fx = p.rect(11.5, 21.5, -5.0, 0.0)
    slab(b, fx, 9.8, 0.7, trim)
    for u in (12.1, 20.9):
        p.box(b, u, (F0 + 9.1) / 2.0, -4.4, 0.7, 9.1 - F0, 0.7, trim)
    for (a, c, side) in p.openings({"back": [(17.0, 25.0, 0.0)]}).get(p.side["back"], []):
        _on(b, p.side["back"], _face(area, p.side["back"])[0], (a + c) / 2.0, 9.95, c - a, 0.9, 0.5, trim)

    # inside, the same in every house: the wall to the kitchen, the stair
    p.box(b, 21.0, (F0 + 9.0) / 2.0, 18.0, 14.0, 9.0 - F0, 0.8, CREAM)
    p.flight(b, "v", 14.0, 29.4, 2.0, 9.0, F0, F1, WOOD_LIGHT, fill=F0, rise=LV)
    p.rail(b, "v", 9.3, 14.0, 29.0, F1, trim)
    p.rail(b, "u", 13.7, 2.2, 9.0, F1, trim)
    p.box(b, 14.0, (F1 + 19.0) / 2.0, 15.0, 7.0, 19.0 - F1, 0.8, CREAM)
    p.box(b, 26.0, (F1 + 19.0) / 2.0, 15.0, 4.0, 19.0 - F1, 0.8, CREAM)
    for v in (9.0, 26.0):
        x, z = p.at(17.0, v)
        strip_light(b, x, z, 9.6, 12.0, "z" if p.deep_x else "x", WARM)
    x, z = p.at(17.0, 8.0)
    strip_light(b, x, z, 19.0, 12.0, "z" if p.deep_x else "x", WARM)
    x, z = p.at(17.0, 26.0)
    strip_light(b, x, z, 19.0, 12.0, "z" if p.deep_x else "x", WARM)
    # the kitchen: a stove with a pan on it, a sink, a table for two
    p.box(b, 26.4, F0 + 1.6, 26.0, 2.8, 3.2, 12.0, WHITE)
    p.box(b, 26.2, F0 + 3.35, 26.0, 3.2, 0.3, 12.2, TEAL)
    p.box(b, 26.4, F0 + 3.7, 22.6, 1.8, 0.5, 1.8, INK)
    x, z = p.at(17.0, 30.0)
    _table(b, x, z, F0, 5.0, 5.0, 2.9, WOOD_LIGHT, WOOD, CHERRY)
    # upstairs: a bed at the front, a bed at the back
    x, z = p.at(22.0, 6.0)
    _bed(b, x, z, F1, p.face("right"), {"mother": PLUM, "party": CHERRY, "tidy": WHITE, "band": TEAL}[who])
    x, z = p.at(7.0, 5.0)
    _shelf(b, x, z, F1, p.face("in"), 6.0, 6.4, (CHERRY, GOLD, SKYBLUE, CREAM), rng)
    x, z = p.at(13.4, 31.0)
    _table(b, x, z, F1, 3.0, 3.0, 2.7, WOOD_LIGHT, WOOD)
    # and whose it is
    if who == "mother":
        # the Colonel's mother: his portrait, a rocker by the fire, wool
        p.box(b, 21.0, F0 + 3.4, 16.8, 9.0, 6.8, 1.6, "#b85a3a")
        p.box(b, 21.0, F0 + 1.9, 15.9, 5.0, 3.4, 0.3, INK)
        p.box(b, 21.0, F0 + 1.2, 15.7, 3.6, 1.8, 0.2, "#ff8a2a", material="neon", collide=False)
        x, z = p.at(21.0, 16.0)
        _board(b, x, F0 + 7.0 + 0.4, z, 3.4, 3.4, "popcorn_colonel", p.face("out"), GOLD, 0.5)
        x, z = p.at(14.6, 10.0)
        _chair(b, x, z, F0, p.face("right"), WOOD_DARK)
        x, z = p.at(24.0, 5.0)
        _sofa(b, x, z, F0, p.face("left"), PLUM, 6.6)
    elif who == "party":
        # a birthday, and nobody left at it: the cake, the hats, the presents
        x, z = p.at(20.0, 9.0)
        _table(b, x, z, F0, 8.0, 5.0, 2.8, WHITE, WOOD, SKYBLUE)
        b.box([x, F0 + 3.5, z], [3.0, 1.4, 3.0], "#ff9ab8")
        b.box([x, F0 + 4.7, z], [2.2, 1.0, 2.2], WHITE)
        for k in range(3):
            b.box([x - 0.6 + k * 0.6, F0 + 5.6, z], [0.2, 0.8, 0.2], RAINBOW[k], collide=False)
        for k in range(4):
            px, pz = p.at(25.6 - (k % 2) * 2.4, 3.6 + k * 2.4)
            q = 1.8 + (k % 3) * 0.5
            b.box([px, F0 + q / 2.0, pz], [q, q, q], RAINBOW[k])
            b.box([px, F0 + q / 2.0, pz], [0.4, q + 0.1, q + 0.1], WHITE)
    elif who == "tidy":
        # nobody has ever eaten anything in here
        x, z = p.at(24.4, 9.0)
        _sofa(b, x, z, F0, p.face("left"), WHITE, 8.0)
        x, z = p.at(18.4, 9.0)
        _table(b, x, z, F0, 3.0, 5.0, 1.8, WHITE, STEEL)
        x, z = p.at(21.0, 17.6)
        _board(b, x, F0 + 5.6, z, 8.0, 4.0, "popcorn_brush", p.face("out"), SKYBLUE)
    else:
        # the bandmaster's: a drum, a stand, a shelf of cups
        x, z = p.at(22.0, 7.0)
        _wrap(b.cyl([x, F0 + 2.4, z], [4.6, 3.0, 4.6], CREAM, decal="popcorn_stripes", r=[math.pi / 2.0, 0.0, 0.0]))
        b.box([x, F0 + 0.5, z], [3.0, 1.0, 1.4], WOOD_DARK)
        x, z = p.at(24.0, 14.4)
        _shelf(b, x, z, F0, p.face("out"), 6.0, 6.4, (GOLD, GOLD_DARK, BUTTER), rng)
        x, z = p.at(14.4, 12.6)
        _sofa(b, x, z, F0, p.face("out"), TEAL, 6.0)


def _shade(colour: str, k: float) -> str:
    """``colour`` a little lighter (k > 0) or darker."""
    n = int(colour[1:], 16)
    to = 255 if k > 0 else 0
    out = 0
    for sh in (16, 8, 0):
        v = (n >> sh) & 255
        out |= int(round(v + (to - v) * abs(k))) << sh
    return "#%06x" % out


# ============================================================== big letters
FONT5 = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "R": "11110 10001 10001 11110 10100 10010 10001", "S": "01111 10000 10000 01110 00001 00001 11110",
    "W": "10001 10001 10001 10101 10101 11011 10001", "U": "10001 10001 10001 10001 10001 10001 01110",
    "T": "11111 00100 00100 00100 00100 00100 00100", "M": "10001 11011 10101 10101 10001 10001 10001",
    "I": "111 010 010 010 010 010 111", "H": "10001 10001 10001 11111 10001 10001 10001",
}


def _letters(b: Area, text: str, x: float, y: float, z: float, h: float, facing: str, colour: str, depth: float = 1.0,
             back: str = "", solid: bool = True, **kw) -> float:
    """A name in letters built out of blocks, ``h`` high, standing on ``y``;
    (x, z) is the middle of their backs.  ``back`` puts a second skin behind
    them, a little bigger, so they read against anything.  Returns the
    width."""
    q = h / 7.0
    widths = [3 if ch == " " else len(FONT5[ch].split()[0]) for ch in text]
    total = sum(w + 1 for w in widths) - 1
    run = {"z+": (1.0, 0.0), "z-": (-1.0, 0.0), "x+": (0.0, -1.0), "x-": (0.0, 1.0)}[facing]
    out = SIDE_OUT[facing]
    at = -total / 2.0
    for ch, w in zip(text, widths):
        if ch != " ":
            rows = FONT5[ch].split()
            left = {(c, r) for r, row in enumerate(rows) for c, on in enumerate(row) if on == "1"}
            while left:                             # as few blocks as it takes
                c0, r0 = min(left, key=lambda cr: (cr[1], cr[0]))
                c1 = c0
                while (c1 + 1, r0) in left:
                    c1 += 1
                r1 = r0
                if c1 == c0:
                    while (c0, r1 + 1) in left:
                        r1 += 1
                for c in range(c0, c1 + 1):
                    for r in range(r0, r1 + 1):
                        left.discard((c, r))
                u = (at + (c0 + c1 + 1) / 2.0) * q
                yy = y + (7 - (r0 + r1 + 1) / 2.0) * q
                wu, hh = (c1 - c0 + 1) * q, (r1 - r0 + 1) * q
                b.box([x + run[0] * u + out[0] * depth / 2.0, yy, z + run[1] * u + out[1] * depth / 2.0],
                      [depth if out[0] else wu, hh, depth if out[1] else wu], colour, collide=solid, **kw)
        at += w + 1
    if back:
        b.box([x - out[0] * 0.3, y + h / 2.0, z - out[1] * 0.3],
              [0.6 if out[0] else total * q + 2.0 * q, h + 1.6 * q, 0.6 if out[1] else total * q + 2.0 * q], back)
    return total * q


# ============================================================== the works
def _works(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Colonel Kernel Popcorn Works: the terrace it stands on, the gilded
    front with the Colonel on its roof, his office in the tower like a box of
    popcorn, the popping hall, the butter room."""
    for r in (FORECOURT, YARD):
        s.reserve(r)
        d.bar(r)
    lake = rect(LAKE[0], LAKE[1], LAKE[2], LAKE[3])
    plate(b, carve(FORECOURT, [S_WORKS]), TERRACE, TERRACE, PAVING, studs=True)
    plate(b, carve(YARD, [lake]), TERRACE, TERRACE, PAVING_HI, studs=True)
    _forecourt(b, rng)
    _front(b, rng)
    _colonel_statue(b)
    _office_tower(b, rng)
    _blown_tower(b, d, rng)
    _popping_hall(b, rng)
    _butter_room(b, rng)


def _forecourt(b: Area, rng: random.Random) -> None:
    """The terrace before the doors: its balustrade, its stairs down to the
    parade ground and to the lake, gold urns full of the product."""
    z = 108.0
    stairs = ((-48.0, -26.0), (26.0, 48.0))
    for lo, hi in stairs:
        flight(b, "z", 98.4, z, lo, hi, 0.0, TERRACE, CREAM, fill=0.0, rise=LV)
        for e in (lo - 0.8, hi + 0.8):
            b.box([e, 3.9, 103.0], [1.6, 7.8, 10.0], CHERRY)
            b.box([e, 8.1, 103.0], [2.2, 0.6, 10.6], GOLD)
    for lo, hi in _spans(-54.0, 114.0, [(-49.6, -24.4), (-21.0, 21.0), (24.4, 49.6)]):
        _balustrade(b, "x", z + 0.8, lo, hi, TERRACE)
    _balustrade(b, "z", 113.2, 109.6, 180.0, TERRACE, gaps=[(146.0, 158.0)])
    _balustrade(b, "z", 113.2, 180.0, 264.0, TERRACE)
    # the skirting of the terrace, all the way round: a plinth and a string course
    for lo, hi in _spans(-54.0, 114.0, [(-49.6, -24.4), (-21.0, 21.0), (24.4, 49.6)]):
        b.box([(lo + hi) / 2.0, 0.9, z - 0.3], [hi - lo, 1.8, 0.6], CHERRY_DARK)
        b.box([(lo + hi) / 2.0, 5.9, z - 0.25], [hi - lo, 0.7, 0.5], GOLD)
    for lo, hi in _spans(108.0, 264.0, [(146.0, 158.0)]):
        b.box([114.3, 0.9, (lo + hi) / 2.0], [0.6, 1.8, hi - lo], CHERRY_DARK)
        b.box([114.25, 5.9, (lo + hi) / 2.0], [0.5, 0.7, hi - lo], GOLD)
    # down to the toffee lake on the east
    flight(b, "x", 123.6, 114.0, 146.0, 158.0, 0.0, TERRACE, CREAM, fill=0.0, rise=LV)
    # urns, benches, and beds of corn before the front
    for x in (-51.0, 51.0, 24.4, -24.4):
        _urn(b, x, 111.4 if abs(x) > 30 else 122.6, TERRACE, rng)
    for x in (-40.0, 40.0):
        b.box([x, TERRACE + 0.7, 123.4], [18.0, 1.4, 4.0], CHERRY)
        b.box([x, TERRACE + 1.5, 123.4], [17.2, 0.3, 3.2], "#5a3a22")
        for k in range(8):
            _cornstalk(b, x - 7.6 + k * 2.2, 123.4 + (k % 2) * 0.8 - 0.4, TERRACE + 1.6, 5.0 + (k % 3) * 0.8, k)
    for x in (-15.0, 15.0):
        _lamp(b, x, 113.0, TERRACE, 11.0)
    _lamp(b, 104.0, 122.0, TERRACE, 11.0)
    _lamp(b, 104.0, 172.0, TERRACE, 11.0)


def _balustrade(b: Area, axis: str, at: float, lo: float, hi: float, y: float,
                gaps: Sequence[Tuple[float, float]] = ()) -> None:
    for a, c in _spans(lo, hi, gaps):
        mid, w = (a + c) / 2.0, c - a
        for yy, h, t in ((y + 0.3, 0.6, 1.6), (y + 3.0, 0.6, 1.6)):
            b.box([mid, yy, at] if axis == "x" else [at, yy, mid], [w, h, t] if axis == "x" else [t, h, w], CREAM)
        n = max(2, int(round(w / 3.0)))
        for k in range(n):
            u = a + w * (k + 0.5) / n
            b.box([u, y + 1.65, at] if axis == "x" else [at, y + 1.65, u], [0.8, 2.1, 0.8], GOLD if k % 4 == 0 else CREAM)


def _urn(b: Area, x: float, z: float, y: float, rng: random.Random) -> None:
    b.box([x, y + 0.8, z], [3.4, 1.6, 3.4], CREAM)
    b.box([x, y + 2.0, z], [1.6, 0.8, 1.6], GOLD, material="metal")
    b.box([x, y + 3.2, z], [3.4, 1.8, 3.4], GOLD, material="metal")
    b.box([x, y + 4.3, z], [4.0, 0.5, 4.0], GOLD_DARK, material="metal")
    for k in range(4):
        b.box([x + (k % 2 - 0.5) * 1.6, y + 4.9 + (k // 2) * 0.3, z + (k // 2 - 0.5) * 1.6], [1.7, 1.1, 1.7], PUFFS[k])


def _cornstalk(b: Area, x: float, z: float, y: float, h: float, k: int) -> None:
    b.box([x, y + h / 2.0, z], [0.35, h, 0.35], CORN, collide=False)
    b.box([x + 0.7, y + h * 0.55, z], [1.7, 0.16, 0.5], CORN_DARK if k % 2 else CORN, r=[0.0, k * 1.1, 0.5], collide=False)
    b.box([x - 0.6, y + h * 0.75, z + 0.2], [1.5, 0.16, 0.5], CORN, r=[0.0, k * 1.1, -0.5], collide=False)
    b.box([x + 0.3, y + h * 0.62, z + 0.35], [0.5, 1.2, 0.5], CORN_YELLOW, collide=False)
    b.box([x, y + h + 0.3, z], [0.5, 0.7, 0.5], STRAW, collide=False)


def _front(b: Area, rng: random.Random) -> None:
    """The front building.  A lobby two storeys high with the grand stair in
    it; to the west the packing line, half under popcorn; to the east the
    clocks, the way down to the galleries and the door to the butter; upstairs
    a floor open to the lobby, which runs through on to the catwalks; and the
    roof."""
    x0, x1, z0, z1 = FRONT
    red = "#d8322a"
    low, high = TERRACE, 16.0
    wins = [(-48.0, -41.0), (-36.0, -29.0), (-24.0, -17.0), (17.0, 24.0), (29.0, 36.0), (41.0, 48.0)]
    doors = {"z-": [(-8.0, 8.0, 15.0)], "z+": [(-6.0, 6.0, 15.0), (-46.0, -34.0, 15.0), (36.0, 46.0, 15.0)],
             "x-": [(140.0, 152.0, 15.2)], "x+": [(146.0, 156.0, 15.2)]}
    bare = ("x-", "x+", "z+")
    _storey(b, FRONT, low, high, red, doors, {"z-": [(a, c, 9.4, 14.0) for a, c in wins]}, CREAM, arch=True, bars=2, bare=bare)
    _storey(b, FRONT, high, 26.0, red, {"z+": [(-6.0, 6.0, 25.2)]}, {"z-": [(a, c, 18.6, 23.0) for a, c in wins] +
                                                                     [(-7.0, 7.0, 18.2, 23.6)]}, CREAM, arch=True, bars=2, bare=bare)
    # gilt: pilasters between the windows, a frieze, a cornice you could sleep on
    for u in (-51.4, -38.5, -26.5, -13.6, 13.6, 26.5, 38.5, 51.4):
        _on(b, "z-", z0, u, 16.2, 2.0, 19.6, 0.9, GOLD)
        _on(b, "z-", z0, u, 7.4, 2.8, 2.0, 1.2, GOLD_DARK)
        _on(b, "z-", z0, u, 24.6, 2.8, 1.4, 1.3, GOLD_DARK)
    for a, c in _spans(x0, x1, [(-9.4, 9.4)]):
        _on(b, "z-", z0, (a + c) / 2.0, 7.0, c - a, 1.2, 0.5, CHERRY_DARK)
        _on(b, "z-", z0, (a + c) / 2.0, 16.2, c - a, 0.9, 0.6, GOLD)
    _on(b, "z-", z0, 0.0, 26.1, x1 - x0, 1.6, 1.6, CREAM)
    _on(b, "z-", z0, 0.0, 27.3, x1 - x0, 0.8, 2.4, GOLD)
    # the way in: a surround like an open box of popcorn
    for sx in (-1.0, 1.0):
        for k in range(4):
            _on(b, "z-", z0, sx * (8.6 + k * 1.1), 11.4, 1.1, 10.0, 1.4 + 0.02 * k, CHERRY if k % 2 else CREAM)
    _on(b, "z-", z0, 0.0, 16.9, 26.0, 1.4, 2.2, GOLD)
    _on(b, "z-", z0, 0.0, 18.0, 14.0, 0.7, 1.8, CREAM)
    for k in range(9):
        _on(b, "z-", z0, -10.0 + k * 2.5, 17.9 + (k % 3) * 0.5, 2.4, 1.6 + (k % 2) * 0.7, 2.0 - (k % 3) * 0.3, PUFFS[k % 4])

    inner = _inside(FRONT)
    void = rect(-16.0, 16.0, 128.0, 164.4)
    up = rect(20.0, 36.0, 168.0, 176.0)
    _tiles(b, rect(-18.0, 18.0, 128.0, 178.0), WF, "popcorn_marble", 12.0, thick=0.4)
    _floor(b, rect(inner[0], -18.0, 128.0, 178.0), WF, 0.4, "#8a94a8")
    _floor(b, rect(18.0, inner[1], 128.0, 178.0), WF, 0.4, "#e8c890", [S_WORKS])
    _sills(b, FRONT, {k: v for k, v in doors.items() if k != "x-"}, WF, CREAM)
    for side, (a, c) in (("x-", (140.0, 152.0)),):
        slab(b, rect(x0, x0 + 2.0, a, c), WF, 0.4, "#8a94a8")
    _floor(b, inner, CAT, 0.8, "#d8b078", [void, up])
    _floor(b, FRONT, WR, 1.2, "#8a5a62", [up])
    for sx in (-1.0, 1.0):
        # the lobby's side walls, under the upper floor
        wall(b, "z", sx * 17.0, 2.0, 128.0, 178.0, WF, CAT - 0.8, CREAM, [(150.0, 160.0, 14.8)])
        _on(b, "x+" if sx < 0 else "x-", sx * 16.0, 139.0, WF + 1.6, 22.0, 3.2, 0.3, CHERRY)
        _on(b, "x+" if sx < 0 else "x-", sx * 16.0, 139.0, WF + 3.4, 22.0, 0.4, 0.5, GOLD)
        _rail(b, "z", sx * 16.4, 128.4, 164.0, CAT, GOLD)
    # the grand stair
    flight(b, "z", 150.0, 164.4, -8.0, 8.0, WF, CAT, CHERRY, fill=WF, rise=LV, lights=WARM)
    for sx in (-1.0, 1.0):
        for k in range(6):
            yy = WF + 1.6 * (k + 1)
            b.box([sx * 8.4, yy + 0.2, 151.2 + k * 2.4], [0.8, 3.6, 2.4], GOLD if k % 2 else CREAM)
        _rail(b, "x", 164.1, sx * 8.8 if sx > 0 else -16.0, 16.0 if sx > 0 else sx * 8.8, CAT, GOLD)
        # the Colonel as a boy, in bronze popcorn
        _urn(b, sx * 12.4, 149.0, WF, rng)
    # employee of the month, every month
    for k in range(6):
        for sx in (-1.0, 1.0):
            _board(b, sx * 16.0, WF + 6.0, 130.6 + k * 3.2, 2.3, 3.0, "popcorn_eotm", "x+" if sx < 0 else "x-", GOLD, 0.35)
    for sx in (-1.0, 1.0):
        wall_sign(b, sx * 15.55, WF + 8.2, 138.6, 17.0, 1.0, sign_decal("EMPLOYEE OF THE MONTH", CHERRY, CREAM, 10.0),
                  "x+" if sx < 0 else "x-", CHERRY)
    b.box([0.0, WF + 0.03, 139.0], [9.0, 0.06, 20.0], CHERRY, collide=False)
    b.box([-10.6, WF + 1.8, 135.0], [3.4, 3.6, 8.0], CHERRY)                   # the front desk
    b.box([-10.6, WF + 3.8, 135.0], [4.2, 0.4, 8.8], GOLD)
    b.box([-10.4, WF + 4.7, 133.0], [1.4, 1.4, 1.4], INK)
    supply_med(b, 13.0, WF, 131.0, "x-")

    # west: the packing line, boxes going round, sacks, and the drift that
    # came in through the end wall
    line = WF + 3.0
    for (cx, cz, w, q) in ((-40.0, 168.0, 6.0, 20.0), (-36.5, 155.0, 13.0, 6.0)):
        b.box([cx, WF + 1.3, cz], [w - 0.8, 2.6, q - 0.8], STEEL_DARK, material="metal")
        b.box([cx, line - 0.2, cz], [w, 0.4, q], INK)
        if w < q:
            for e in (-1.0, 1.0):
                b.box([cx + e * (w / 2.0 - 0.2), line + 0.25, cz], [0.4, 0.5, q], GOLD, material="metal")
        else:
            for e in (-1.0, 1.0):
                b.box([cx, line + 0.25, cz + e * (q / 2.0 - 0.2)], [w, 0.5, 0.4], GOLD, material="metal")
    b.box([-28.4, WF + 3.6, 155.0], [3.0, 7.2, 8.0], CHERRY, material="metal")     # the box-folding engine
    b.box([-28.4, WF + 7.5, 155.0], [3.6, 0.6, 8.6], GOLD, material="metal")
    for (x, z, y0, q) in ((-22.6, 131.0, 0.0, 3.6), (-26.6, 130.8, 0.0, 3.4), (-24.4, 131.0, 3.6, 3.2), (-21.6, 135.0, 0.0, 3.0),
                          (-22.0, 175.4, 0.0, 3.4), (-26.0, 175.6, 0.0, 3.6), (-24.0, 175.4, 3.5, 3.0)):
        _carton(b, x, z, WF + y0, q)
    for k, (x, z) in enumerate(((-32.0, 131.0), (-36.0, 131.2), (-34.0, 134.2))):
        _bucket(b, x, z, WF, 3.6, rng)
    inside = Drifts(WF)
    inside.heap(rect(-54.0, -36.0, 132.0, 162.0), lambda x, z: 4.2 - (x + 54.0) / 6.0 - abs(z - 146.0) / 9.0)
    inside.shut = {c: None for c in Drifts.cells(rect(-60.0, -54.0, 120.0, 180.0))}
    inside.settle()
    inside.lay(b, rng, 0.12)
    barrel_spot(b, -30.0, WF, 146.0)

    # east: the time clocks, the lockers, the stair down
    _rail(b, "x", 138.3, 18.0, 50.0, WF, GOLD_DARK)
    for k in range(7):
        b.box([50.9, WF + 3.6, 158.6 + k * 2.6], [2.0, 7.2, 2.4], ("#3aa8d8", "#5abcec")[k % 2], material="metal")
        b.box([49.84, WF + 4.4, 159.3 + k * 2.6], [0.12, 0.7, 0.3], GOLD, collide=False)
    _bench(b, 45.0, 166.0, WF, "z", WOOD_LIGHT, 10.0)
    _board(b, 19.0 - 1.0 + 0.0, WF + 5.0, 170.0, 7.0, 4.6, "popcorn_clocks", "x+", INK)
    b.box([23.0, WF + 1.6, 142.4], [6.0, 3.2, 3.0], WOOD_DARK)
    _carton(b, 23.0, 142.4, WF + 3.2, 2.2)
    wall_sign(b, 30.0, WF + 5.6, 139.0 - 0.0, 14.0, 1.6, sign_decal("KERNEL GALLERIES", BUTTER, INK, 8.0), "z+", BUTTER)
    for dx in (-6.2, 6.2):
        b.box([30.0 + dx, WF + 3.2, 138.3], [0.6, 6.4, 0.5], GOLD_DARK)

    # upstairs: the drawing office, the bags being blown up, the stair on up
    flight(b, "x", 20.0, 36.0, 168.0, 176.0, CAT, WR, CREAM_DARK, fill=CAT, rise=LV)
    _rail(b, "x", 167.7, 20.0, 35.6, WR, GOLD)
    _rail(b, "z", 19.7, 168.0, 176.0, WR, GOLD)
    _rail(b, "x", 176.3, 20.0, 35.6, WR, GOLD)
    for k in range(3):
        x = 26.0 + k * 9.0
        _table(b, x, 134.0, CAT, 6.4, 4.4, 3.0, "#cfe0f2", WOOD, "")
        b.box([x, CAT + 3.05, 134.0], [5.0, 0.1, 3.2], ("#3a6ac8", "#fff6e2", "#3a6ac8")[k], collide=False)
        _stool(b, x, 138.0, CAT, CHERRY)
    _shelf(b, 50.9, 148.0, CAT, "x-", 14.0, 7.0, (CREAM, "#cfe0f2", CHERRY, GOLD), rng)
    _sofa(b, 40.0, 160.0, CAT, "z-", TEAL, 8.0)
    b.box([-34.0, CAT + 1.8, 140.0], [22.0, 3.6, 5.0], "#4a5a78", material="metal")    # the bench the bags stand on
    b.box([-34.0, CAT + 3.8, 140.0], [22.6, 0.4, 5.6], STEEL, material="metal")
    for k in range(4):
        b.cyl([-42.0 + k * 5.4, CAT + 6.8, 137.8], [0.8, 5.6, 0.8], GOLD, material="metal")
        b.box([-42.0 + k * 5.4, CAT + 9.4, 139.0], [0.8, 0.6, 2.4], GOLD, material="metal")
    b.box([-34.0, CAT + 9.55 - 0.05, 137.4], [22.0, 0.7, 0.7], GOLD_DARK, material="metal")
    for (x, z, q) in ((-48.6, 172.0, 3.8), (-44.4, 173.0, 3.4), (-48.0, 167.8, 3.2)):
        _carton(b, x, z, CAT, q)
    for x, z, ln in ((-34.0, 146.0, 30.0), (-34.0, 166.0, 30.0), (34.0, 146.0, 28.0), (0.0, 172.0, 28.0)):
        strip_light(b, x, z, 26.0, ln, "x", WARM)
        _tube(b, x, z, CAT - 0.8, ln, "x", WARM)
    _mark(b, 0.0, 140.0, "the lobby", "sh", WF)
    _mark(b, -34.0, 146.0, "the packing line", "er", WF)
    _mark(b, 34.0, 152.0, "the drawing office", "sp", CAT)

    # the roof
    _parapet(b, FRONT, WR, 2.6, red, {"x-": [(130.0, 164.0)], "x+": [(139.8, 150.2)], "z+": [(-54.0, -20.0)]}, CREAM)
    w = _letters(b, "COLONEL KERNEL", 0.0, WR + 3.9, z0 - 0.2, 7.0, "z-", BUTTER, 1.0, CHERRY_DARK)
    for u in (-w / 2.0, -w / 4.0, 0.0, w / 4.0, w / 2.0):
        b.box([u, WR + 6.0, z0 + 1.6], [0.8, 11.0, 0.8], STEEL_DARK, material="metal")
        b.box([u, WR + 8.0, z0 + 0.9], [0.6, 0.6, 1.4], STEEL_DARK, material="metal")
    # the whistles, and the skylights over the packing floor
    for k in range(3):
        b.cyl([42.0 + k * 3.0, WR + 3.0, 160.0], [1.4, 6.0 + k * 1.2, 1.4], GOLD, material="metal")
        b.cyl([42.0 + k * 3.0, WR + 6.6 + k * 0.6, 160.0], [2.2, 0.7, 2.2], GOLD_DARK, material="metal")
    for x in (-40.0, -28.0):
        room_walls(b, rect(x - 4.0, x + 4.0, 142.0, 156.0), 0.8, WR, WR + 1.6, CREAM)
        b.box([x, WR + 1.4, 149.0], [6.4, 0.3, 12.4], "#bfe8f4", material="glass", alpha=0.5)
        b.box([x, WR + 0.9, 149.0], [5.0, 0.1, 10.0], WARM, material="neon", collide=False)
        b.box([x, WR + 0.42, 149.0], [6.4, 0.84, 12.4], CREAM_DARK)
    supply_ammo(b, -14.0, WR, 172.0, "z-")
    barrel_spot(b, 30.0, WR, 134.0)
    _mark(b, 0.0, 136.0, "the Colonel's boots", "spec", WR)


def _colonel_statue(b: Area) -> None:
    """Colonel Kernel in tin, sixty-odd units of him: boots, breeches, the
    red coat, a box of the product on his arm.  (His moustache, the key in his
    back and the arm he salutes with turn, so they are a rig.)"""
    x, z, y = COLONEL
    tin = "#ffc93a"
    def bx(dx: float, dy: float, dz: float, w: float, h: float, q: float, c: str, **kw) -> None:
        b.box([x + dx, y + dy, z + dz], [w, h, q], c, **kw)
    # a drum of a plinth, painted round
    bx(0, 1.0, 0, 26.0, 2.0, 18.0, GOLD_DARK, studs=True)
    bx(0, 2.6, 0, 23.0, 1.2, 15.0, CREAM, studs=True)
    for sx in (-1.0, 1.0):
        bx(sx * 4.6, 4.4, -0.8, 6.0, 2.4, 9.4, INK, material="metal")          # boots
        bx(sx * 4.6, 9.4, 0.6, 5.2, 7.6, 5.6, INK, material="metal")
        bx(sx * 4.6, 13.4, 0.6, 5.8, 0.9, 6.2, GOLD, material="metal")
        bx(sx * 4.4, 18.0, 0.6, 5.0, 8.4, 5.2, WHITE)                           # breeches
        bx(sx * 7.05, 18.0, 0.6, 0.3, 8.4, 1.6, CHERRY)
        bx(sx * 6.4, 18.4, 5.0, 5.4, 11.0, 1.4, CHERRY, material="metal")       # coat tails
        bx(sx * 6.4, 13.2, 5.0, 5.4, 0.7, 1.5, GOLD, material="metal")
    bx(0, 23.4, 0.4, 16.0, 3.0, 9.0, CHERRY, material="metal")
    bx(0, 25.2, 0.35, 16.6, 1.4, 10.3, WHITE)                                   # the belt
    bx(0, 25.2, -4.7, 3.0, 2.2, 0.5, GOLD, material="metal")
    bx(0, 33.0, 0.4, 18.0, 14.4, 9.8, CHERRY, material="metal")                 # the coat
    bx(0, 33.6, -4.7, 7.0, 13.0, 0.5, "#b82420", material="metal")
    for k in range(5):
        for sx in (-1.0, 1.0):
            bx(sx * 2.6, 28.6 + k * 2.6, -5.1, 1.1, 1.1, 0.5, GOLD, material="metal")
        bx(0, 28.6 + k * 2.6, -5.02, 5.0, 0.4, 0.3, GOLD, material="metal")
    bx(0, 40.8, 0.4, 13.0, 1.4, 9.0, GOLD, material="metal")                    # the collar
    for sx in (-1.0, 1.0):
        bx(sx * 10.2, 39.6, 0.4, 5.4, 1.6, 7.0, GOLD, material="metal")         # epaulettes
        for k in range(4):
            bx(sx * 12.6, 37.6, -2.2 + k * 1.7, 0.7, 2.2, 0.9, BUTTER, material="metal")
    # the left arm, a bucket on it
    bx(-11.0, 34.0, 0.0, 4.4, 9.0, 5.4, CHERRY, material="metal")
    bx(-11.4, 29.0, -3.2, 4.2, 4.2, 9.4, CHERRY, material="metal")
    bx(-11.4, 29.0, -8.4, 4.6, 4.8, 1.6, GOLD, material="metal")
    bx(-11.4, 28.8, -10.6, 3.8, 3.8, 3.2, WHITE)
    _wrap(b.box([x - 11.4, y + 34.0, z - 10.8], [7.0, 7.4, 7.0], CREAM, decal="popcorn_stripes"))
    for k, (dx, dz) in enumerate(((-1.8, -1.6), (1.8, -1.4), (-1.6, 1.8), (1.7, 1.7), (0.0, 0.0))):
        bx(-11.4 + dx, 38.8 + (1.4 if k == 4 else 0.0), -10.8 + dz, 3.4, 2.6, 3.4, PUFFS[k % 4])
    # the head: a kernel, stood on its pale tip
    for dy, w, q, c in ((42.6, 7.0, 6.4, "#fff0c0"), (44.8, 10.6, 9.0, "#ffe08a"), (47.6, 13.4, 11.0, tin),
                        (51.2, 14.6, 12.0, tin), (54.4, 13.6, 11.2, tin)):
        bx(0, dy, 0.0, w, {42.6: 1.8, 44.8: 2.6, 47.6: 3.0, 51.2: 4.2, 54.4: 2.2}[dy], q, c, material="metal")
    for sx in (-1.0, 1.0):
        bx(sx * 3.4, 53.0, -6.3, 4.4, 1.2, 0.9, WHITE)                          # brows
        bx(sx * 3.4, 50.8, -6.1, 1.8, 2.2, 0.4, INK)
        bx(sx * 7.5, 50.4, 0.6, 0.8, 3.0, 2.6, GOLD_DARK, material="metal")
    for dx, dy, w, h in ((3.4, 52.4, 4.4, 0.5), (3.4, 49.2, 4.4, 0.5), (1.4, 50.8, 0.5, 3.0), (5.4, 50.8, 0.5, 3.0)):
        bx(dx, dy, -6.5, w, h, 0.6, GOLD_DARK, material="metal")                # the glass in his eye
    # the shako and its plume
    bx(0, 56.2, -0.6, 16.4, 1.4, 14.6, INK, material="metal")
    bx(0, 60.6, 0.0, 13.0, 7.6, 11.0, "#2a3a8a", material="metal")
    bx(0, 57.7, -0.05, 13.5, 1.2, 11.6, GOLD, material="metal")
    bx(0, 64.6, 0.0, 14.0, 1.0, 12.0, GOLD, material="metal")
    bx(0, 61.4, -5.8, 4.6, 4.6, 0.7, GOLD, material="metal")
    bx(0, 61.4, -6.2, 2.4, 2.4, 0.5, BUTTER, material="neon", collide=False)
    for k, (dy, w) in enumerate(((66.4, 3.6), (68.8, 4.4), (71.2, 3.8), (73.2, 2.6))):
        bx(0, dy, -2.6 + k * 0.7, w, 2.6, w, PUFFS[k % 4])
    _mark(b, 14.0, 160.0, "Colonel Kernel", "e", WR)


def _office_tower(b: Area, rng: random.Random) -> None:
    """The east tower, got up as a box of popcorn: the flavour laboratory at
    the bottom; off the front roof, his wardrobe; over that the Colonel's
    office with a balcony over the cannon."""
    x0, x1, z0, z1 = EBOX
    core = "#e8473a"
    top = 50.0
    doors0 = {"x-": [(146.0, 156.0, 15.2)], "z-": [(70.0, 80.0, 15.0)], "x+": [(142.0, 152.0, 15.0)]}
    holes = {"z-": [(70.0, 80.0, TERRACE, 15.0), (59.0, 65.0, 9.0, 15.0), (85.0, 91.0, 9.0, 15.0),
                    (70.0, 80.0, OFFICE - 0.8, 47.2), (59.0, 66.0, 41.6, 47.2), (84.0, 91.0, 41.6, 47.2),
                    (70.0, 80.0, 30.0, 35.0)],
             "x+": [(142.0, 152.0, TERRACE, 15.0), (131.0, 138.0, 41.6, 47.2), (143.0, 151.0, 41.6, 47.2), (156.0, 163.0, 41.6, 47.2)],
             "x-": [(146.0, 156.0, TERRACE, 15.2), (140.0, 150.0, WR - 0.8, 35.4), (143.0, 151.0, 41.6, 47.2)],
             "z+": [(70.0, 80.0, 41.6, 47.2)]}
    for side in ("x-", "x+", "z-", "z+"):
        at = {"x-": x0 + 1.0, "x+": x1 - 1.0, "z-": z0 + 1.0, "z+": z1 - 1.0}[side]
        lo, hi = (z0, z1) if side[0] == "x" else (x0 + 2.0, x1 - 2.0)
        _tall_wall(b, "z" if side[0] == "x" else "x", at, 2.0, lo, hi, (TERRACE, 26.4, OFFICE - 0.8, top), core, holes[side])
        face, a, c = _face(EBOX, side)
        y_from = TERRACE if side != "x-" else WR
        _stripes(b, side, face, a, c, y_from, top, 6.0, 0.5, CHERRY, CREAM,
                 [(h[0], h[1], max(h[2], y_from), h[3]) for h in holes[side] if h[3] > y_from])
        for h in holes[side]:
            if h[3] < y_from:
                continue
            _on(b, side, face, (h[0] + h[1]) / 2.0, h[3] + 0.35, h[1] - h[0] + 1.6, 0.9, 0.9, GOLD)
            if h[2] not in (TERRACE, WR - 0.8, OFFICE - 0.8):
                _on(b, side, face, (h[0] + h[1]) / 2.0, h[2] - 0.25, h[1] - h[0] + 1.6, 0.7, 1.0, GOLD)
    _band(b, EBOX, 36.2, 38.0, 1.0, GOLD, [("z-", 68.0, 82.0)])
    # the label, round on every side that can be seen
    for side, u in (("z-", 75.0), ("x+", 147.0)):
        face, _a, _c = _face(EBOX, side)
        dx, dz = SIDE_OUT[side]
        for w, h, t, c in ((21.0, 13.0, 0.9, GOLD), (19.0, 14.6, 0.94, GOLD), (18.4, 12.2, 1.2, CREAM)):
            _on(b, side, face, u, 22.6, w, h, t, c)
        b.box([(face + dx * 1.32) if dx else u, 22.6, (face + dz * 1.32) if dz else u], [12.0, 11.6, 0.3], WHITE,
              r=[0.0, SIDE_TURN[side], 0.0], decal="popcorn_colonel", collide=False)
    inner = _inside(EBOX)
    up = rect(84.0, 92.0, 132.0, 149.0)
    _floor(b, inner, WF, 0.4, "#cfe0d8")
    _sills(b, EBOX, doors0, WF, CREAM)
    _floor(b, inner, WR, 0.8, "#b87a4a")
    slab(b, rect(x0, x0 + 2.0, 140.0, 150.0), WR, 0.8, "#b87a4a")
    _floor(b, inner, OFFICE, 0.8, "#c84a5a", [up])
    slab(b, rect(70.0, 80.0, z0, z0 + 2.0), OFFICE, 0.8, "#c84a5a")
    _floor(b, EBOX, top + 1.2, 1.2, CREAM)
    # over the rim: the flaps, and a heap of it
    for k in range(5):
        i = -2.4 + k * 0.9
        room_walls(b, rect(x0 + i, x1 - i, z0 + i, z1 - i), 1.0, top + 1.2 + k * 1.3 - 1.3, top + 1.2 + k * 1.3, CHERRY if k % 2 else CREAM)
    rows = [(18.0, 3.6, 10), (13.0, 7.0, 7), (8.0, 10.0, 5), (3.0, 12.6, 2)]
    b.box([75.0, top + 4.0, 147.0], [36.0, 5.6, 36.0], PUFFS[1])
    b.box([75.0, top + 8.4, 147.0], [26.0, 3.4, 26.0], PUFFS[2])
    b.box([75.0, top + 11.6, 147.0], [15.0, 3.2, 15.0], PUFFS[1])
    for r, h, n in rows:
        for k in range(n):
            a = TAU * k / n + r
            q = rng.uniform(5.0, 7.4)
            b.box([75.0 + math.cos(a) * r * 0.9, top + 2.0 + h, 147.0 + math.sin(a) * r * 0.9], [q, q * 0.8, q],
                  PUFFS[k % 4], r=[0.0, rng.uniform(0.0, 1.5), 0.0], collide=False)

    # the laboratory: bottles of every flavour the size of people, a still
    for k in range(6):
        x = 61.0 + k * 5.6
        z = 164.2
        b.box([x, WF + 0.7, z], [4.6, 1.4, 3.8], STEEL, material="metal")
        b.box([x, WF + 5.0, z], [3.4, 7.2, 3.0], RAINBOW[k], material="glass", alpha=0.72)
        b.box([x, WF + 4.0, z], [2.8, 5.0, 2.4], RAINBOW[k])
        b.box([x, WF + 9.2, z], [1.6, 1.2, 1.6], CREAM)
        wall_sign(b, x, WF + 0.7, z - 2.15, 3.8, 1.0,
                  sign_decal(("CHERRY", "CHEESE", "BUTTER", "PICKLE", "SURPRISE", "GRAPE")[k], CREAM, INK, 3.8), "z-", CREAM)
    b.box([88.4, WF + 1.6, 132.6], [6.0, 3.2, 8.0], STEEL, material="metal")
    b.box([88.4, WF + 3.4, 132.6], [6.6, 0.4, 8.6], WHITE)
    for k, c in enumerate(("#ff8ab0", "#7af0a0", "#ffd84a")):
        b.box([87.4 + k * 1.2, WF + 4.4, 130.6 + k * 2.0], [0.9, 1.6, 0.9], c, material="glass", alpha=0.7)
    b.cyl([61.6, WF + 4.0, 137.0], [5.4, 8.0, 5.4], COPPER, material="metal")
    b.cone([61.6, WF + 9.6, 137.0], [6.0, 3.2, 6.0], COPPER_HI, material="metal")
    b.box([61.6, WF + 13.0, 137.0], [0.9, 4.4, 0.9], COPPER, material="metal")
    b.box([64.6, WF + 15.0, 137.0], [6.4, 0.9, 0.9], COPPER, material="metal")
    b.box([67.4, (WF + 14.6 + 26.4) / 2.0 + 2.0, 137.0], [0.9, 26.4 - WF - 10.6, 0.9], COPPER, material="metal")
    b.box([61.6, WF + 4.4, 134.3], [2.2, 2.2, 0.4], WHITE, r=[0.0, math.pi, 0.0], decal="popcorn_gauge")
    strip_light(b, 75.0, 139.0, 26.4, 26.0, "x", "#eafff2")
    strip_light(b, 75.0, 155.0, 26.4, 26.0, "x", "#eafff2")
    # his wardrobe: six coats, all the same
    b.box([68.0, WR + 3.6, 165.0], [17.0, 7.2, 2.0], WOOD_DARK)
    for k in range(6):
        b.box([61.4 + k * 2.6, WR + 4.0, 163.7], [1.8, 4.6, 0.8], CHERRY)
        b.box([61.4 + k * 2.6, WR + 5.6, 163.2], [1.9, 0.5, 0.2], GOLD, collide=False)
    b.box([68.0, WR + 1.2, 130.0], [14.0, 2.4, 3.0], CREAM)
    for k in range(4):
        b.box([63.4 + k * 3.0, WR + 3.2, 130.0], [1.9, 1.7, 1.7], "#2a3a8a")
        b.box([63.4 + k * 3.0, WR + 4.4, 130.0], [0.7, 0.9, 0.7], PUFFS[0], collide=False)
    flight(b, "z", 132.0, 149.0, 84.0, 92.0, WR, OFFICE, CREAM_DARK, fill=WR, rise=LV)
    _rail(b, "z", 83.7, 132.0, 148.6, OFFICE, GOLD)
    _rail(b, "x", 131.7, 84.0, 92.0, OFFICE, GOLD)
    strip_light(b, 70.0, 148.0, 37.6, 20.0, "x", WARM)
    # the office
    slab(b, rect(61.0, 79.0, 146.0, 162.0), OFFICE + 0.8, 0.8, "#5a2a4a", studs=True)
    b.box([70.0, OFFICE + 2.4, 153.0], [12.0, 3.2, 5.0], WOOD_DARK)
    b.box([70.0, OFFICE + 4.2, 153.0], [13.0, 0.4, 6.0], GOLD)
    b.box([67.0, OFFICE + 5.0, 153.4], [1.6, 1.2, 1.2], CHERRY)
    b.box([73.4, OFFICE + 5.2, 152.6], [1.4, 1.6, 1.4], CREAM)
    b.box([70.0, OFFICE + 2.0, 157.6], [4.0, 2.4, 3.2], CHERRY)
    b.box([70.0, OFFICE + 5.2, 159.0], [4.6, 5.6, 0.8], CHERRY)
    b.box([70.0, OFFICE + 8.4, 159.0], [2.6, 1.0, 1.0], GOLD)
    _board(b, 64.0, OFFICE + 6.4, 166.0, 9.0, 7.4, "popcorn_colonel", "z-", GOLD)
    _shelf(b, 85.0, 164.9, OFFICE, "z-", 9.0, 8.0, (CHERRY, GOLD, TEAL, PLUM, CREAM), rng)
    b.cyl([62.0, OFFICE + 2.6, 134.0], [0.7, 5.2, 0.7], GOLD, material="metal")
    b.box([62.0, OFFICE + 5.6, 132.8], [1.1, 1.1, 5.0], GOLD, material="metal")
    _sofa(b, 58.0, 140.0, OFFICE, "x+", PLUM, 8.0)
    supply_med(b, 89.0, OFFICE, 160.0, "x-")
    strip_light(b, 75.0, 140.0, top, 28.0, "x", WARM)
    strip_light(b, 75.0, 156.0, top, 28.0, "x", WARM)
    # the balcony over the cannon
    slab(b, rect(66.0, 84.0, 117.0, 125.4), OFFICE, 1.2, CREAM, studs=True)
    for x in (68.0, 82.0):
        for k in range(3):
            b.box([x, OFFICE - 1.9 - k * 1.4, 124.4 - k * 0.1 + k * 0.6], [1.4, 1.4, 3.0 - k * 0.9], GOLD)
    for lo, hi, axis, at in ((66.0, 84.0, "x", 117.5), (117.0, 125.4, "z", 66.5), (117.0, 125.4, "z", 83.5)):
        _rail(b, axis, at, lo, hi, OFFICE, GOLD)
    _mark(b, 75.0, 140.0, "the Colonel's office", "shpe", OFFICE)
    _mark(b, 75.0, 144.0, "the flavour laboratory", "e", WF)


TAU = math.pi * 2.0


def _blown_tower(b: Area, d: Drifts, rng: random.Random) -> None:
    """The west tower.  It was the twin of the other until a quarter to
    three this afternoon: what is left of its walls, peeled open round the
    mountain that came out of it."""
    x0, x1, z0, z1 = WBOX
    o = 0.4
    core = "#e8473a"
    for side in ("x-", "z-", "z+"):
        at, lo, hi = _face(rect(x0 - o, x1, z0 - o, z1 + o), side)
        n = 7
        w = (hi - lo) / n
        for k in range(n):
            a = lo + w * k
            h = {"x-": (17.0, 11.0, 6.0, 5.0, 7.0, 13.0, 19.0), "z-": (20.0, 14.0, 12.0, 16.0, 21.0, 24.0, 27.0),
                 "z+": (18.0, 12.0, 14.0, 17.0, 22.0, 25.0, 27.0)}[side][k] + rng.uniform(0.0, 1.6)
            inset = 1.0 if side in ("x-", "z-") else -1.0
            mid = a + w / 2.0
            if side[0] == "x":
                b.box([at + inset, h / 2.0, mid], [2.0, h, w], core)
            else:
                b.box([mid, h / 2.0, at + inset], [w, h, 2.0], core)
            _on(b, side, at, mid, h / 2.0 - 0.2, w, h - 0.4, 0.4, CHERRY if k % 2 else CREAM)
            # and the card bent back over it
            if k % 2 == 0:
                lean = rng.uniform(0.7, 1.2)
                if side[0] == "x":
                    b.box([at - 1.8, h + 1.4, mid], [0.6, 5.0, w - 0.8], CREAM, r=[0.0, 0.0, lean], collide=False)
                else:
                    b.box([mid, h + 1.4, at + (-1.8 if side == "z-" else 1.8)], [w - 0.8, 5.0, 0.6], CREAM,
                          r=[-lean if side == "z-" else lean, 0.0, 0.0], collide=False)


def _popping_hall(b: Area, rng: random.Random) -> None:
    """The popping hall.  Four copper kettles as big as houses in a row over
    their fires -- three of them, since a quarter to three -- a catwalk past
    their rims from the hole in the west wall to the butter room, belts under
    it carrying the popcorn off to be boxed."""
    x0, x1, z0, z1 = HALL
    y0, y1 = TERRACE, HR - 1.2
    c0, c1 = CATWALK
    wallc = "#f2d9a0"
    hole = [(186.0, 192.0, 20.0), (192.0, 198.0, 25.0), (198.0, 204.0, 29.5), (204.0, 210.0, 31.0), (210.0, 216.0, 27.0),
            (216.0, 222.0, 21.5)]
    south = [(-6.0, 6.0, y0, 15.0), (-46.0, -34.0, y0, 15.0), (-6.0, 6.0, CAT - 0.8, 25.2)]
    south += [(a, a + 9.0, 29.4, 36.4) for a in (-48.0, -34.0, -20.0, 8.0)]
    cuts = (y0, CAT - 0.8, 27.4, y1)
    _tall_wall(b, "x", z0 + 1.0, 2.0, x0 + 2.0, x1 - 2.0, cuts, wallc, south)
    north = [(-46.0, -36.0, y0, 15.0)] + [(a, a + 9.0, 18.6, 34.0) for a in (-84.0, -64.0, -24.0, -4.0, 12.0)]
    _tall_wall(b, "x", z1 - 1.0, 2.0, x0 + 2.0, x1 - 2.0, (y0, CAT - 0.8, y1), wallc, north)
    holed_wall(b, "z", x0 + 1.0, 2.0, z0, z1, y0, y1, wallc, [(a, c, y0 - 1.0, h) for a, c, h in hole] +
               [(228.0, 244.0, 28.0, 36.0)], glass=True)
    _tall_wall(b, "z", x1 - 1.0, 2.0, z0, z1, (y0, CAT - 0.8, y1), wallc, [(190.0, 200.0, y0, 15.0), (c0, c1, CAT - 0.8, 25.2)])
    for a, c, lo, hi in north[1:]:
        _window(b, HALL, "z+", (a + c) / 2.0, c - a, lo, hi, CHERRY, 2, True)
    for a, c, lo, hi in south[3:]:
        _window(b, HALL, "z-", (a + c) / 2.0, c - a, lo, hi, CHERRY, 2, False)
    for u in (-87.4, -52.0, -30.0, -9.0, 21.0):
        _on(b, "z+", z1, u, 23.0, 2.2, 33.0, 0.9, CHERRY)
    _band(b, HALL, 37.4, 38.8, 1.0, CREAM, sides=("x-", "z+"))
    _band(b, HALL, 38.86, 39.8, 1.6, GOLD, sides=("x-", "z+"), skip=[("x-", 226.0, 242.0)])
    b.box([-15.0, 38.4, z0 - 0.5], [78.0, 1.6, 1.0], GOLD)
    for k, (a, c, h) in enumerate(hole):                   # the torn edge
        if k % 2:
            b.box([x0 - 0.9, h - 0.6, (a + c) / 2.0], [2.0, 1.4, 5.0], _shade(wallc, -0.2), r=[0.3, 0.0, 0.4], collide=False)

    _floor(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), WF, 0.4, "#aab2c0")
    _sills(b, HALL, {"z-": [(-6.0, 6.0, 0.0), (-46.0, -34.0, 0.0)], "z+": [(-46.0, -36.0, 0.0)], "x+": [(190.0, 200.0, 0.0)],
                     "x-": [(186.0, 222.0, 0.0)]}, WF, "#aab2c0")
    slab(b, rect(-6.0, 6.0, z0, z0 + 2.0), CAT, 0.8, STEEL)
    slab(b, rect(-6.0, 6.0, z0 - 2.0, z0), CAT, 0.8, "#d8b078")
    slab(b, rect(x1 - 2.0, x1, c0, c1), CAT, 0.8, STEEL)
    # the roof, a glazed lantern along it, the stacks
    lantern_ = rect(-66.0, 6.0, 198.0, 210.0)
    plate(b, carve(HALL, [lantern_]), HR, 1.2, "#8a6a72", studs=True)
    room_walls(b, rect(-67.0, 7.0, 197.0, 211.0), 1.0, HR, HR + 3.4, CREAM)
    slab(b, rect(-68.0, 8.0, 196.0, 212.0), HR + 4.4, 1.0, CHERRY)
    slab(b, rect(-64.0, 4.0, 200.0, 208.0), HR + 5.6, 1.2, CHERRY_DARK)
    for k in range(9):
        for zz in (196.92, 211.08):
            b.box([-62.0 + k * 8.0, HR + 1.8, zz], [5.6, 2.2, 0.3], WARM, material="neon", collide=False)
    _parapet(b, rect(x0, x1 + 1.2, z0, z1), HR, 2.4, wallc, {"x-": [(228.0, 240.0)], "z-": [(-29.0, -19.0)], "x+": [(196.0, 206.0)]}, CREAM)
    for k, cx in enumerate(KETTLES):
        sx, sz = cx, 247.4
        b.cyl([sx, (WF + 62.0) / 2.0, sz], [5.0, 62.0 - WF, 5.0], "#c8452e")
        for yy, w in ((HR + 0.8, 6.4), (HR + 10.0, 5.6), (HR + 18.0, 5.6), (61.6, 6.6)):
            b.cyl([sx, yy, sz], [w, 1.4, w], GOLD if yy > 45 else CREAM, material="metal")

    # the fires, and the frames the kettles swing in
    for k, cx in enumerate(KETTLES):
        h = rect(cx - 12.0, cx + 12.0, 222.0, 246.0)
        top = WF + 6.0
        for lo, hi in ((cx - 12.0, cx - 7.6), (cx - 3.2, cx + 3.2), (cx + 7.6, cx + 12.0)):
            b.box([(lo + hi) / 2.0, (WF + top) / 2.0, 223.0], [hi - lo, top - WF, 2.0], "#b8452e")
        for u in (-5.4, 5.4):
            b.box([cx + u, top - 0.9, 223.0], [4.4, 1.8, 2.0], "#9a3422")
            b.box([cx + u, WF + 2.1, 223.8], [4.4, 4.2, 0.3], "#ff9a2e", material="neon")
            b.box([cx + u, WF + 0.3, 221.56], [4.8, 0.6, 1.0], INK)
        b.box([cx, (WF + top) / 2.0, 235.0], [24.0, top - WF, 22.0], "#a83e2a")
        slab(b, rect(h[0] - 0.4, h[1] + 0.4, h[2] - 0.4, h[3] + 0.4), top + 0.8, 0.8, "#5a4a52", studs=True)
        b.cyl([cx, top + 1.2, KETTLE_Z], [15.0, 0.8, 15.0], INK, material="metal")
        b.cyl([cx, top + 1.7, KETTLE_Z], [12.0, 0.4, 12.0], "#ff8a2a", material="neon", collide=False)
        for sx in (-1.0, 1.0):
            px = cx + sx * 13.6
            b.box([px, (WF + 24.6) / 2.0, KETTLE_Z], [1.6, 24.6 - WF, 3.0], TEAL, material="metal")
            b.box([px, 25.2, KETTLE_Z], [2.2, 1.2, 4.0], GOLD, material="metal")
            for dz in (-4.0, 4.0):
                b.box([px, WF + 3.0, KETTLE_Z + dz * 0.7], [1.4, 6.0, 1.6], TEAL, material="metal")
        b.box([cx - 9.6, WF + 4.4, 221.85], [2.4, 2.4, 0.4], WHITE, r=[0.0, math.pi, 0.0], decal="popcorn_gauge")
        # the chute that takes what it tips out down to the belt
        b.box([cx, top + 1.5, 221.8], [9.0, 0.6, 8.4], COPPER, material="metal")
        for sx in (-4.8, 4.8):
            b.box([cx + sx, top + 2.4, 221.8], [0.6, 2.2, 8.4], COPPER_DARK, material="metal")
            b.box([cx + sx, (WF + top + 1.2) / 2.0, 218.6], [0.8, top + 1.2 - WF, 0.8], COPPER_DARK, material="metal")
    # the fourth: its hearth split, its copper opened like a flower
    bx, bz = BLOWN
    b.box([bx + 1.0, WF + 2.2, 238.0], [14.0, 4.4, 14.0], "#a83e2a")
    b.box([bx + 4.0, WF + 4.9, 241.0], [8.0, 1.0, 8.0], "#5a4a52")
    for k in range(8):
        a = TAU * k / 8.0
        b.box([bx + math.sin(a) * 6.0, WF + 7.4 + (k % 3) * 0.6, bz + 3.0 + math.cos(a) * 6.0], [5.0, 7.0, 0.6],
              COPPER if k % 2 else COPPER_HI, r=[0.75, a, 0.0], material="metal", collide=False)
    b.box([bx, WF + 6.6, bz + 3.0], [6.0, 4.4, 6.0], PUFFS[2])

    # the belts: one along under the chutes, one away to be packed
    def belt(r: Rect, y: float) -> None:
        along_x = r[1] - r[0] > r[3] - r[2]
        slab(b, r, y, 0.4, INK)
        inner = rect(r[0] + 0.5, r[1] - 0.5, r[2] + 0.5, r[3] - 0.5)
        b.box([(r[0] + r[1]) / 2.0, (WF + y - 0.4) / 2.0, (r[2] + r[3]) / 2.0],
              [inner[1] - inner[0], y - 0.4 - WF, inner[3] - inner[2]], "#5a6a8a", material="metal")
        for e in (0, 1):
            if along_x:
                b.box([(r[0] + r[1]) / 2.0, y + 0.25, (r[2] + 0.2) if e == 0 else (r[3] - 0.2)], [r[1] - r[0], 0.5, 0.4], GOLD, material="metal")
            else:
                b.box([(r[0] + 0.2) if e == 0 else (r[1] - 0.2), y + 0.25, (r[2] + r[3]) / 2.0], [0.4, 0.5, r[3] - r[2]], GOLD, material="metal")
    belt(rect(-66.0, 6.0, 217.0, 221.0), WF + 2.6)
    belt(rect(-43.0, -37.0, 178.0, 217.0), WF + 2.6)
    # a stile over the belt
    for sx in (-1.0, 1.0):
        for k in range(2):
            u = -40.0 + sx * (6.4 - k * 2.4)
            h = 1.6 * (k + 1)
            b.box([u, WF + h / 2.0, 197.0], [2.4, h, 7.0], "#e8b83a")
    slab(b, rect(-43.2, -36.8, 193.5, 200.5), WF + 4.6, 0.8, "#e8b83a")

    # the catwalks
    deck = "#7a88a0"
    slab(b, rect(-84.0, x1 - 2.0, c0, c1), CAT, 0.8, deck, studs=True)
    slab(b, rect(-6.0, 6.0, z0 + 2.0, c0), CAT, 0.8, deck, studs=True)
    flight(b, "z", c0, 193.6, 12.0, 20.0, CAT, WF, deck, fill=WF, rise=LV, lights=WARM)
    flight(b, "z", c0, 193.6, -30.0, -22.0, CAT, WF, deck, fill=WF, rise=LV, lights=WARM)
    _rail(b, "x", c1 - 0.3, -84.0, 22.0, CAT, CHERRY, every=8.0)
    for lo, hi in ((-84.0, -30.4), (-21.6, -6.0), (6.0, 11.6), (20.4, 22.0)):
        _rail(b, "x", c0 + 0.3, lo, hi, CAT, CHERRY, every=8.0)
    for sx in (-1.0, 1.0):
        _rail(b, "z", sx * 5.7, z0 + 2.0, c0, CAT, CHERRY, every=8.0)
    for x in (-72.0, -46.0, -14.0, 9.4):
        for z in (c0 + 0.8, c1 - 0.8):
            if x == -46.0 and z < 212.0:
                continue
            b.box([x, (WF + CAT - 0.8) / 2.0, z], [1.0, CAT - 0.8 - WF, 1.0], STEEL_DARK, material="metal")
    for u in (-5.2, 5.2):
        b.box([u, (WF + CAT - 0.8) / 2.0, 195.0], [1.0, CAT - 0.8 - WF, 1.0], STEEL_DARK, material="metal")
    # hangers up into the roof, lamps on them
    for x in (-78.0, -54.0, -30.0, -6.0, 18.0):
        for z in (c0 + 0.3, c1 - 0.3):
            b.box([x, (CAT + 3.2 + y1) / 2.0, z], [0.3, y1 - CAT - 3.2, 0.3], STEEL_DARK, material="metal", collide=False)
        b.box([x, 30.0, 212.0], [1.0, 0.5, 7.6], STEEL_DARK, material="metal")
        b.box([x, 29.5, 212.0], [2.4, 0.6, 2.4], "#fff0c0", material="neon", collide=False)
    for x, z in ((-78.0, 190.0), (-54.0, 190.0), (-14.0, 190.0), (16.0, 240.0)):
        b.cyl([x, (WF + y1) / 2.0, z], [2.4, y1 - WF, 2.4], CREAM, material="metal")
        for yy in (WF + 0.8, 22.0, y1 - 0.8):
            b.cyl([x, yy, z], [3.4, 1.2, 3.4], CHERRY, material="metal")
    for z in (190.0, 230.0):
        strip_light(b, -33.0, z, y1, 100.0, "x", WARM, 2.0)
    _tube(b, -30.0, 212.0, CAT - 0.8, 96.0, "x", WARM)
    # the popcorn that came in through the wall
    pile = Drifts(WF)
    pile.shut = {c: None for c in Drifts.cells(rect(-96.0, -90.0, 168.0, 264.0))}
    pile.heap(rect(-90.0, -48.0, 186.0, 222.0), lambda x, z: 6.0 - max(0.0, (x + 88.0) / 6.0) - (0.0 if z < 206.0 else 1.0) * (x > -85.0))
    pile.heap(rect(-84.0, -72.0, 222.0, 246.0), lambda x, z: 4.0 - (z - 222.0) / 7.0)
    for c in Drifts.cells(rect(-84.0, -48.0, 204.0, 216.0)):
        if pile.level.get(c, 0) > 4:
            pile.level[c] = 4
    pile.shut.update({c: None for c in Drifts.cells(rect(-72.0, -48.0, 222.0, 246.0))})
    pile.settle()
    pile.lay(b, rng, 0.12)
    # things on the floor: spare lids, a barrow, sacks, the shift's board
    for (x, z, r) in ((-22.0, 186.0, 6.4), (-14.0, 185.4, 5.6)):
        b.cyl([x, WF + 0.4, z], [r, 0.8, r], COPPER, material="metal")
        b.cyl([x, WF + 1.2, z], [1.6, 0.8, 1.6], GOLD, material="metal")
    _sacks(b, 10.0, 226.0 - 38.6, 7.0, "x", WF)
    _board(b, 14.0, WF + 5.2, z0 + 2.0, 10.0, 5.0, "popcorn_shift", "z+", TEAL)
    supply_ammo(b, 18.4, CAT, 210.6 + 2.6, "x-")
    barrel_spot(b, -12.0, WF, 204.0)
    _mark(b, -15.0, 212.0, "the kettles", "shpe", CAT)
    _mark(b, -20.0, 200.0, "the popping hall", "er", WF)
    _mark(b, -70.0, 200.0, "the big hole", "r", WF + 4.8)

    # the stair up the outside, front roof to hall roof
    flight(b, "x", -49.0, -28.6, 173.0, 180.0, WR, HR, CREAM, fill=WR, rise=LV)
    slab(b, rect(-28.6, -19.0, 173.0, 180.0), HR, 1.2, CREAM)
    b.box([-20.0, (WR + HR - 1.2) / 2.0, 174.0], [1.2, HR - 1.2 - WR, 1.2], GOLD)
    _rail(b, "x", 173.3, -28.6, -19.0, HR, CHERRY)
    _rail(b, "z", -19.3, 173.6, 180.0, HR, CHERRY)
    _mark(b, -50.0, 232.0, "the works roof", "spc", HR)


def _butter_room(b: Area, rng: random.Random) -> None:
    """The butter room: a lake of it, ankle deep and golden, and the fall that
    feeds it coming down the whole height of the north wall.  A plank bridge
    goes straight across the lake and through the fall; the catwalk goes over
    the top; and behind the butter somebody has been carving."""
    x0, x1, z0, z1 = BUTTERY
    y0, y1 = TERRACE, HR - 1.2
    c0, c1 = CATWALK
    wallc = "#ffe08a"
    south = [(36.0, 46.0, y0, 15.0)] + [(a, a + 8.0, 29.6, 36.4) for a in (32.0, 58.0, 74.0)]
    cuts = (y0, CAT - 0.8, 27.4, y1)
    _tall_wall(b, "x", z0 + 1.0, 2.0, x0 + 2.0, x1 - 2.0, cuts, wallc, south)
    holed_wall(b, "x", z1 - 1.0, 2.0, x0 + 2.0, x1 - 2.0, y0, y1, wallc, [(28.0, 36.0, 20.0, 34.0), (78.0, 86.0, 20.0, 34.0)], glass=True)
    _tall_wall(b, "z", x0 + 1.0, 2.0, z0, z1, (y0, CAT - 0.8, y1), wallc, [(190.0, 200.0, y0, 15.0), (c0, c1, CAT - 0.8, 25.2)])
    east = [(190.0, 200.0, y0, 15.0), (c0, c1, CAT - 0.8, 25.2), (222.0, 230.0, 19.0, 34.0), (236.0, 244.0, 19.0, 34.0)]
    _tall_wall(b, "z", x1 - 1.0, 2.0, z0, z1, (y0, CAT - 0.8, y1), wallc, east)
    for a, c, lo, hi in east[2:4]:
        _window(b, BUTTERY, "x+", (a + c) / 2.0, c - a, lo, hi, CHERRY, 2, True)
    for a, c, lo, hi in ((28.0, 36.0, 20.0, 34.0), (78.0, 86.0, 20.0, 34.0)):
        _window(b, BUTTERY, "z+", (a + c) / 2.0, c - a, lo, hi, CHERRY, 2, True)
    for u in (182.0, 204.4, 219.6, 233.0, 249.0):
        _on(b, "x+", x1, u, 22.6, 2.0, 32.4, 0.9, CHERRY)
    for (a, c, h) in ((190.0, 200.0, 15.0), (c0, c1, 25.2)):
        _on(b, "x+", x1, (a + c) / 2.0, h + 0.7, c - a + 3.0, 1.4, 1.2, GOLD)
    _band(b, BUTTERY, 37.4, 38.8, 1.0, CREAM, sides=("x+", "z+"))
    _band(b, BUTTERY, 38.8, 39.8, 1.6, GOLD, sides=("x+", "z+"))
    b.box([57.0, 38.4, z0 - 0.5], [66.0, 1.6, 1.0], GOLD)
    _letters(b, "BUTTER", x1 + 0.6, 28.6, 196.0, 5.0, "x+", CHERRY, 0.7, CREAM)
    light = rect(46.0, 70.0, 214.0, 238.0)
    plate(b, carve(rect(x0 + 1.2, x1, z0, z1), [light]), HR, 1.2, "#8a6a72", studs=True)
    room_walls(b, rect(45.0, 71.0, 213.0, 239.0), 1.0, HR, HR + 2.0, CREAM)
    b.box([58.0, HR + 1.6, 226.0], [24.0, 0.4, 24.0], "#fff0b0", material="glass", alpha=0.4)
    for k in range(3):
        b.box([52.0 + k * 6.0, HR + 2.0, 226.0], [0.5, 0.5, 24.0], GOLD)
    _parapet(b, rect(x0 + 1.2, x1, z0, z1), HR, 2.4, wallc, {"x-": [(z0, z1)]}, CREAM)

    lake = LAKE
    _floor(b, rect(x0 + 2.0, x1 - 2.0, z0 + 2.0, z1 - 2.0), WF, 0.4, "#fff2d8", [lake])
    _sills(b, BUTTERY, {"z-": [(36.0, 46.0, 0.0)], "x-": [(190.0, 200.0, 0.0)], "x+": [(190.0, 200.0, 0.0)]}, WF, "#fff2d8")
    slab(b, rect(x0, x0 + 2.0, c0, c1), CAT, 0.8, "#7a88a0")
    slab(b, rect(x1 - 2.0, x1, c0, c1), CAT, 0.8, "#7a88a0")
    # the lake: a bed, a skin of butter, a kerb of tiles to sit on
    slab(b, lake, TERRACE - 1.0, TERRACE - 1.0, "#f0b830", studs=True)
    b.box([57.0, TERRACE - 0.3, 219.0], [42.0, 0.6, 42.0], "#ffd22e", material="glass", alpha=0.82, collide=False)
    # the bridge, straight at the fall
    slab(b, rect(53.6, 60.6, 196.4, 240.0), WF + 0.8, 0.8, WOOD_LIGHT, studs=True)
    for z in (202.0, 214.0, 226.0, 236.0):
        for x in (54.2, 60.0):
            b.box([x, (TERRACE - 1.0 + WF) / 2.0, z], [0.9, WF - TERRACE + 1.0, 0.9], WOOD_DARK)
    for x in (54.0, 60.2):
        _rail(b, "z", x, 198.2, 238.4, WF + 0.8, GOLD, h=2.8)
    for (lo, hi, axis, at) in ((36.0, 53.4, "x", 197.6), (60.8, 78.0, "x", 197.6), (198.0, 240.0, "z", 35.6), (198.0, 240.0, "z", 78.4)):
        b.box([(lo + hi) / 2.0, WF + 0.4, at] if axis == "x" else [at, WF + 0.4, (lo + hi) / 2.0],
              [hi - lo, 0.8, 0.8] if axis == "x" else [0.8, 0.8, hi - lo], TEAL)
    # where it comes from: the great spout, on brackets off the wall
    b.box([57.0, 33.0, 244.4], [36.0, 2.6, 7.0], COPPER, material="metal")
    b.box([57.0, 34.5, 244.4], [37.2, 0.6, 8.0], COPPER_HI, material="metal")
    for x in (42.0, 57.0, 72.0):
        b.box([x, 30.8, 246.8], [1.6, 2.0, 6.4], COPPER_DARK, material="metal")
        b.box([x, 29.0, 248.8], [1.6, 2.0, 2.4], COPPER_DARK, material="metal")
        b.cyl([x, (34.8 + y1) / 2.0, 245.4], [2.4, y1 - 34.8, 2.4], COPPER, material="metal")
    # behind it: the Butter Colonel
    b.box([57.0, WF + 1.0, 247.8], [6.0, 2.0, 4.0], INK)
    for dy, w, h in ((2.0, 4.4, 2.2), (4.2, 3.0, 2.6), (6.8, 3.6, 0.6), (7.4, 2.8, 1.8)):
        b.box([57.0, WF + dy + h / 2.0, 247.8], [w, h, min(w, 3.0)], "#ffe88a")
    b.box([57.0, WF + 4.9, 246.1], [3.6, 0.7, 0.6], "#fff6c8")
    for dx in (-2.0, 2.0):
        b.box([57.0 + dx, WF + 5.3, 246.1], [0.6, 0.9, 0.6], "#fff6c8")
    wall_sign(b, 57.0, WF + 1.0, 245.6 - 0.0, 5.0, 1.2, sign_decal("BEST IN SHOW", GOLD, INK, 4.2), "z-", GOLD)
    b.box([57.0, 27.8, 249.6], [10.0, 0.6, 0.9], WARM, material="neon", collide=False)
    supply_med(b, 66.0, WF, 247.6, "z-")
    # the catwalk over the lake, its stairs down in the corners
    deck = "#7a88a0"
    slab(b, rect(x0 + 2.0, x1 - 2.0, c0, c1), CAT, 0.8, deck, studs=True)
    flight(b, "z", c1, 230.4, 26.0, 34.0, CAT, WF, deck, fill=WF, rise=LV, lights=WARM)
    flight(b, "z", c1, 230.4, 80.0, 88.0, CAT, WF, deck, fill=WF, rise=LV, lights=WARM)
    _rail(b, "x", c0 + 0.3, x0 + 2.0, x1 - 2.0, CAT, CHERRY, every=8.0)
    _rail(b, "x", c1 - 0.3, 34.4, 79.6, CAT, CHERRY, every=8.0)
    for x in (44.0, 70.0):
        for z in (c0 + 0.8, c1 - 0.8):
            b.box([x, (TERRACE - 1.0 + CAT - 0.8) / 2.0, z], [1.0, CAT - 0.8 - TERRACE + 1.0, 1.0], STEEL_DARK, material="metal")
    # the churns (their dashers are a rig), a stack of pats
    for x in CHURNS:
        b.cyl([x, WF + 3.4, 187.4], [6.4, 6.8, 6.4], WOOD_LIGHT)
        for yy in (WF + 1.0, WF + 3.6, WF + 6.2):
            b.cyl([x, yy, 187.4], [6.9, 0.6, 6.9], COPPER, material="metal")
        b.cyl([x, WF + 7.0, 187.4], [5.0, 0.4, 5.0], WOOD_DARK)
    for (dx, dy, dz) in ((0.0, 0.0, 0.0), (0.0, 0.0, 3.0), (0.0, 0.0, 6.0), (0.0, 1.7, 1.5), (0.0, 1.7, 4.5), (0.0, 3.4, 3.0)):
        b.box([30.0 + dx, WF + 0.85 + dy, 240.0 + dz], [4.4, 1.7, 2.8], BUTTER if (dy + dz) % 2 < 1 else "#ffe88a")
    for z in (186.0, 246.0):
        strip_light(b, 57.0, z, y1, 50.0, "x", "#ffe8a0", 2.0)
    _tube(b, 57.0, 212.0, CAT - 0.8, 44.0, "x", "#ffe8a0")
    _mark(b, 57.0, 200.0, "the butter room", "hre", WF)
    _mark(b, 48.0, 246.0, "behind the butterfall", "se", WF)


CHURNS = (54.0, 63.0, 72.0)


# ============================================================ the mountain
def _mountain(b: Area, d: Drifts, rng: random.Random) -> None:
    """What came out of the west tower and the hall behind it: up from the
    silo yard, a step at a time, to the edge of the front roof, and in at the
    hole in the wall."""
    def height(x: float, z: float) -> float:
        # the ridge along the middle is the way up; the flanks fall steeply
        if x > -54.0:
            return 0.0
        spur = 17.4 - max(0.0, -58.0 - x) / 6.0
        across = max(0.0, abs(z - 147.0) - 16.0)
        return spur - across / 3.2 + _roll(x, z, 5.0) * 0.4
    d.heap(rect(-168.0, -54.0, 108.0, 180.0), height, slack=1)
    d.heap(rect(-168.0, -90.0, 180.0, 276.0),
           lambda x, z: 11.2 - max(0.0, -96.0 - x) / 6.0 - max(0.0, abs(z - 204.0) - 24.0) / 3.4 + _roll(x, z, 5.0) * 0.4)
    d.flat(rect(-96.0, -90.0, 186.0, 222.0), 10)
    for c in list(d.level):                          # steep sides, but for the ridge
        x, z = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
        if -168.0 < x < -54.0 and 108.0 < z < 276.0 and not 129.0 < z < 165.0 and not 180.0 < z < 228.0:
            d.slack[c] = 2
    _mark(b, -100.0, 147.0, "the big blow", "cpe", 0.0)


# ================================================== railway, parade ground
def _railway(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The company's railway across the town on its bank, and this morning's
    kernel train, which was on the crossing when the works went up."""
    d.bar(RAILWAY, 1)
    s.reserve(RAILWAY)
    x0, x1, z0, z1 = RAILWAY
    top = LV
    slab(b, rect(x0, -24.0, z0, z1), top, top, GRAVEL)
    slab(b, rect(24.0, x1, z0, z1), top, top, GRAVEL)
    slab(b, rect(-24.0, 24.0, z0, z1), top, top, PAVING, studs=True)
    for k in range(92):
        x = x0 + 3.0 + k * 6.0
        if abs(x) < 26.0:
            continue
        b.box([x, top + 0.12, 21.0], [2.2, 0.24, 10.0], WOOD if k % 3 else WOOD_DARK, collide=False)
    for z in (18.2, 23.8):
        for a, c in ((x0, -140.0), (-140.0, 0.0), (0.0, 140.0), (140.0, x1)):
            b.box([(a + c) / 2.0, top + 0.27, z], [c - a, 0.34, 0.5], STEEL, material="metal", collide=False)
    # the crossing: its gates up, its lamps still going (the lamps are a rig)
    for x, z in ((-26.0, 32.0), (26.0, 10.0)):
        b.cyl([x, 6.0, z], [0.9, 12.0, 0.9], WHITE)
        for sgn in (-1.0, 1.0):
            b.box([x, 10.4, z + (0.6 if z > 20 else -0.6)], [6.4, 1.0, 0.3], WHITE, r=[0.0, 0.0, sgn * 0.7], collide=False)
        b.box([x, 7.6, z], [4.2, 1.4, 0.8], INK)
        b.box([x, 0.5, z], [2.0, 1.0, 2.0], CHERRY)
    # the engine and what is still on the rails behind it
    _engine(b, 128.0, 21.0, top)
    _hopper(b, -60.0, 21.0, top, "x", RAINBOW[2], "popcorn_kernels0")
    _hopper(b, -86.0, 21.0, top, "x", RAINBOW[4], "popcorn_kernels1")
    _hopper(b, 62.0, 21.0, top, "x", RAINBOW[3], "popcorn_rainbow0")
    _hopper(b, 88.0, 21.0, top, "x", RAINBOW[1], "popcorn_kernels0")
    # and what is not: one across the way out of the street, one on its side
    _hopper(b, 32.0, 39.0, 0.4, "z", RAINBOW[0], "popcorn_kernels1", wheels=False)
    _wreck(b, -34.0, 41.0, 0.4, RAINBOW[5])
    d.dig(PARADE)
    d.dug -= set(Drifts.cells(PARADE))
    d.heap(rect(-24.0, 24.0, 30.0, 54.0), lambda x, z: 3.3 - math.hypot(x + 6.0, (z - 41.0) * 1.2) / 7.0, stuff="kernels")
    for r in (rect(-48.0, -20.0, 36.0, 46.0), rect(27.0, 37.0, 36.0, 50.0)):
        for c in Drifts.cells(rect(math.floor(r[0] / 6.0) * 6.0, math.ceil(r[1] / 6.0) * 6.0,
                                   math.floor(r[2] / 6.0) * 6.0, math.ceil(r[3] / 6.0) * 6.0)):
            d.level.pop(c, None)
    barrel_spot(b, 44.0, LV, 27.0)
    _mark(b, 0.0, 21.0, "the level crossing", "r", LV)
    _mark(b, 128.0, 30.0, "the kernel train", "ec", 0.0)


def _wheels(b: Area, x: float, z: float, y: float, along: str, spots: Sequence[float], gauge: float = 5.6, dia: float = 3.0) -> None:
    for u in spots:
        for g in (-1.0, 1.0):
            if along == "x":
                b.cyl([x + u, y + dia / 2.0 + 0.4, z + g * gauge / 2.0], [dia, 0.7, dia], INK, r=[math.pi / 2.0, 0.0, 0.0],
                      material="metal", collide=False)
            else:
                b.cyl([x + g * gauge / 2.0, y + dia / 2.0 + 0.4, z + u], [dia, 0.7, dia], INK, r=[0.0, 0.0, math.pi / 2.0],
                      material="metal", collide=False)


def _hopper(b: Area, x: float, z: float, y: float, along: str, colour: str, load: str, wheels: bool = True) -> None:
    """A kernel hopper: a frame, a body that narrows underneath, ribs, the
    load heaped on top and the Colonel on its side."""
    def box(u: float, cy: float, v: float, lu: float, h: float, lv: float, c: str, **kw) -> dict:
        if along == "x":
            return b.box([x + u, y + cy, z + v], [lu, h, lv], c, **kw)
        return b.box([x + v, y + cy, z + u], [lv, h, lu], c, **kw)
    lift = 0.0 if wheels else -1.4
    box(0, 2.6 + lift, 0, 22.0, 0.9, 6.4, STEEL_DARK, material="metal")
    box(0, 1.3 + lift, 0, 14.0, 1.8, 3.0, STEEL_DARK, material="metal")
    box(-5.0, 3.9 + lift, 0, 7.0, 1.8, 6.0, _shade(colour, -0.2), material="metal")
    box(5.0, 3.9 + lift, 0, 7.0, 1.8, 6.0, _shade(colour, -0.2), material="metal")
    box(0, 8.0 + lift, 0, 21.0, 6.4, 8.0, colour, material="metal")
    box(0, 11.4 + lift, 0, 21.8, 0.6, 8.8, CREAM, material="metal")
    for k in range(6):
        for sv in (-1.0, 1.0):
            if k in (2, 3):
                continue
            box(-10.0 + k * 4.0, 8.0 + lift, sv * 4.15, 0.6, 6.2, 0.3, _shade(colour, -0.2), material="metal")
    _wrap(box(0, 11.9 + lift, 0, 19.6, 0.8, 7.0, GOLD, decal=load))
    _wrap(box(-1.0, 12.7 + lift, 0, 12.0, 0.8, 4.6, GOLD, decal=load))
    for sv in (-1.0, 1.0):
        turn = {("x", 1.0): 0.0, ("x", -1.0): math.pi, ("z", 1.0): math.pi / 2.0, ("z", -1.0): -math.pi / 2.0}[(along, sv)]
        cx, cz = (x, z + sv * 4.2) if along == "x" else (x + sv * 4.2, z)
        b.box([cx, y + 8.0 + lift, cz], [5.0, 5.0, 0.42], WHITE, r=[0.0, turn, 0.0], decal="popcorn_colonel")
    if wheels:
        _wheels(b, x, z, y, along, (-8.4, -5.0, 5.0, 8.4))


def _wreck(b: Area, x: float, z: float, y: float, colour: str) -> None:
    """A hopper on its side, its wheels to the south and its load all over
    the parade ground."""
    b.box([x, y + 4.2, z + 0.6], [21.0, 8.4, 6.6], colour, material="metal")
    b.box([x, y + 4.2, z + 4.2], [21.8, 9.0, 0.7], CREAM, material="metal")
    b.box([x, y + 4.0, z - 3.4], [22.0, 6.6, 1.2], STEEL_DARK, material="metal")
    b.box([x, y + 4.0, z - 4.6], [14.0, 3.0, 1.4], STEEL_DARK, material="metal")
    for k in range(6):
        b.box([x - 10.0 + k * 4.0, y + 8.55, z + 0.6], [0.6, 0.3, 6.4], _shade(colour, -0.2), material="metal")
    for u in (-8.4, -5.0, 5.0, 8.4):
        for yy in (1.4, 6.8):
            b.cyl([x + u, y + yy, z - 4.9], [3.0, 0.7, 3.0], INK, material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _wrap(b.box([x, y + 2.4, z + 5.4], [17.0, 4.8, 2.0], GOLD, decal="popcorn_rainbow1"))
    _wrap(b.box([x + 1.0, y + 1.4, z + 7.6], [19.0, 2.8, 2.6], GOLD, decal="popcorn_rainbow0"))
    _wrap(b.box([x, y + 0.7, z + 10.2], [22.0, 1.4, 2.8], GOLD, decal="popcorn_rainbow1"))


def _engine(b: Area, x: float, z: float, y: float) -> None:
    """The Butterfield Flyer, nose to the west: a boiler banded in brass, a
    stack like a carton of popcorn, a cowcatcher, a tender of cobs."""
    def bx(u: float, cy: float, v: float, lu: float, h: float, lv: float, c: str, **kw) -> dict:
        return b.box([x + u, y + cy, z + v], [lu, h, lv], c, **kw)
    bx(0, 2.6, 0, 30.0, 1.2, 6.4, CHERRY_DARK, material="metal")
    b.cyl([x - 4.0, y + 7.0, z], [7.0, 19.0, 7.0], TEAL, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    bx(-4.0, 7.0, 0, 18.4, 6.2, 6.2, TEAL, material="metal")
    for u in (-12.0, -7.0, -2.0, 3.0):
        b.cyl([x + u, y + 7.0, z], [7.3, 0.7, 7.3], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.cyl([x - 13.8, y + 7.0, z], [5.8, 0.8, 5.8], INK, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([x - 14.3, y + 7.0, z], [3.6, 3.6, 0.5], WHITE, r=[0.0, -math.pi / 2.0, 0.0], decal="popcorn_colonel")
    _wrap(bx(-10.0, 12.6, 0, 4.0, 5.0, 4.0, CREAM, decal="popcorn_stripes"))
    bx(-10.0, 15.4, 0, 5.0, 0.8, 5.0, GOLD, material="metal")
    for k in range(4):
        bx(-10.0 + (k % 2 - 0.5) * 2.0, 16.3, (k // 2 - 0.5) * 2.0, 2.1, 1.4, 2.1, PUFFS[k])
    bx(-3.6, 11.0, 0, 2.6, 2.0, 2.6, GOLD, material="metal")
    bx(1.4, 11.0, 0, 1.8, 1.8, 1.8, GOLD_DARK, material="metal")
    bx(-14.8, 11.0, 0, 1.4, 1.8, 1.8, GOLD, material="metal")
    bx(-15.6, 11.0, 0, 0.3, 1.3, 1.3, "#fff6d0", material="neon", collide=False)
    for k in range(4):
        bx(-16.2 - k * 0.9, 2.0 - k * 0.25, 0, 1.0, 2.6 - k * 0.5, 7.0 - k * 1.2, CHERRY, material="metal")
    # the cab
    bx(10.0, 3.4, 0, 9.0, 0.6, 8.0, WOOD_DARK)
    for v in (-3.7, 3.7):
        bx(10.0, 5.5, v, 9.0, 3.6, 0.6, CHERRY, material="metal")
        bx(6.0, 9.6, v, 1.0, 4.6, 0.6, CHERRY, material="metal")
        bx(14.0, 9.6, v, 1.0, 4.6, 0.6, CHERRY, material="metal")
    bx(5.8, 7.8, 0, 0.6, 8.2, 6.8, CHERRY, material="metal")
    bx(10.0, 12.3, 0, 10.8, 0.8, 9.0, INK, material="metal")
    bx(6.3, 6.4, 0, 0.5, 2.2, 2.6, "#ff9a2e", material="neon")
    b.cyl([x - 7.0, y + 2.9, z - 3.5], [5.4, 0.8, 5.4], CHERRY, material="metal", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    _wheels(b, x, z, y, "x", (-7.0, -0.6), 6.8, 5.2)
    _wheels(b, x, z, y, "x", (-13.0, 6.4, 11.0), 6.2, 3.0)
    # the tender
    bx(24.0, 2.6, 0, 15.0, 1.2, 6.6, CHERRY_DARK, material="metal")
    bx(24.0, 6.2, 0, 15.0, 6.0, 7.6, TEAL, material="metal")
    bx(24.0, 9.4, 0, 15.6, 0.6, 8.2, GOLD, material="metal")
    for k in range(6):
        _wrap(bx(19.0 + k * 2.0, 10.3 + (k % 2) * 0.5, (k % 3 - 1) * 1.6, 1.6, 1.4, 5.0, CORN_YELLOW, decal="popcorn_cob"))
    _wheels(b, x, z, y, "x", (19.4, 23.0, 28.0), 6.2, 3.0)


def _parade(b: Area, s: Surfaces, rng: random.Random) -> None:
    """The parade ground, laid out for the company's birthday: a sunburst in
    the paving, a stand down either side, flags; and the dais with the popping
    cannon on it, still loaded."""
    # the paving: a border, the burst in the middle, lanes to march in
    s.reserve(DAIS)
    for sx in (-1.0, 1.0):
        s.reserve(rect(min(sx * 60.0, sx * 84.0), max(sx * 60.0, sx * 84.0), 42.0, 102.0))
    s.lay(rect(-20.0, 20.0, 42.0, 72.0), 0.45, GOLD_DARK)
    for k in range(7):
        s.lay(rect(-57.0, -20.0, 40.0 + k * 9.0, 44.5 + k * 9.0), 0.4, CREAM, studs=True)
        s.lay(rect(20.0, 57.0, 40.0 + k * 9.0, 44.5 + k * 9.0), 0.4, CREAM, studs=True)
    s.lay(rect(-60.0, 60.0, 36.1, 108.0), 0.4, "#ef9a86", studs=True)
    s.lay(rect(PARADE[0], PARADE[1], 36.1, PARADE[3]), 0.4, PAVING, studs=True)
    _wrap(b.box([0.0, 0.5, 57.0], [38.0, 0.14, 28.0], WHITE, decal="popcorn_burst", collide=False))
    for sx in (-1.0, 1.0):
        _stand(b, s, sx, rng)
    # the dais
    x0, x1, z0, z1 = DAIS
    slab(b, DAIS, TERRACE, TERRACE, CREAM, studs=True)
    flight(b, "z", 68.4, z0, -9.0, 9.0, 0.4, TERRACE, CHERRY, fill=0.0, rise=LV)
    for sx in (-1.0, 1.0):
        b.box([sx * 10.0, 3.6, 73.4], [2.0, 7.2, 9.2], GOLD)
        b.box([sx * 10.0, 7.6, 73.4], [2.6, 0.8, 9.8], CREAM)
        _balustrade(b, "x", z0 + 0.8, 11.2 if sx > 0 else x0 + 0.2, x1 - 0.2 if sx > 0 else -11.2, TERRACE)
        _balustrade(b, "z", sx * 20.2, z0 + 1.8, 106.0, TERRACE)
        for k in range(3):
            u = sx * (13.0 + k * 3.4)
            b.box([u, 3.2, z0 - 0.15], [2.0, 5.0, 0.3], CHERRY if k % 2 else GOLD)
        b.box([sx * 21.15, 3.2, 93.0], [0.3, 5.0, 26.0], CHERRY)
    _cannon(b, rng)
    # flagstaffs, lamps, the cover people have dragged out
    for x in (-54.0, 54.0):
        for z in (44.0, 92.0):
            b.cyl([x, 13.0, z], [0.9, 26.0, 0.9], WHITE)
            b.box([x, 0.9, z], [2.6, 1.8, 2.6], CHERRY)
            b.box([x, 26.4, z], [1.4, 1.4, 1.4], GOLD, material="metal")
    for (x, z) in ((-30.0, 66.0), (30.0, 66.0)):
        _boulder(b, x, z, 0.4, 5.0, rng)
    for (x, z, along) in ((-40.0, 84.0, "x"), (40.0, 84.0, "x"), (-46.0, 58.0, "z"), (46.0, 58.0, "z")):
        _sacks(b, x, z, 8.4, along, 0.4)
    # the harvest float, which was to have led it off
    fx, fz = -36.0, 98.0 - 26.0
    b.box([fx, 2.2, fz], [15.0, 1.6, 7.0], CHERRY, studs=True)
    b.box([fx, 1.0, fz], [13.0, 1.2, 5.0], INK)
    for k in range(5):
        b.box([fx - 6.0 + k * 3.0, 1.9, fz - 3.65], [2.0, 1.8, 0.3], CREAM if k % 2 else GOLD, collide=False)
        b.box([fx - 6.0 + k * 3.0, 1.9, fz + 3.65], [2.0, 1.8, 0.3], CREAM if k % 2 else GOLD, collide=False)
    for k, (w, h) in enumerate(((4.4, 3.0), (4.8, 3.2), (4.2, 3.0), (2.8, 2.6))):
        _wrap(b.box([fx + 2.4, 4.5 + k * 3.0, fz], [w, h, w], CORN_YELLOW, decal="popcorn_cob"))
    for a in range(4):
        dx, dz = ((1, 0), (-1, 0), (0, 1), (0, -1))[a]
        b.box([fx + 2.4 + dx * 3.0, 5.4, fz + dz * 3.0], [0.7 if dx else 3.6, 5.4, 0.7 if dz else 3.6], CORN,
              r=[dz * 0.28, 0.0, -dx * 0.28], collide=False)
    b.box([fx - 4.4, 4.2, fz], [3.0, 2.4, 3.4], GOLD, material="metal")
    b.box([fx - 5.6, 6.6, fz], [0.7, 3.0, 3.4], GOLD, material="metal")
    # the band's drums, where they were put down
    for k, (x, z) in enumerate(((52.0, 72.0), (56.0, 74.6), (50.6, 76.4))):
        _wrap(b.cyl([x, 0.4 + 1.2, z], [3.2, 2.4, 3.2], CREAM, decal="popcorn_stripes"))
    supply_ammo(b, 17.6, TERRACE, 82.6, "x-")
    barrel_spot(b, -20.0, 0.4, 62.0)
    barrel_spot(b, 24.0, 0.4, 52.0)
    _mark(b, 0.0, 56.0, "the parade ground", "h", 0.4)
    _mark(b, 14.0, 98.0, "the popping cannon", "sp", TERRACE)


def _stand(b: Area, s: Surfaces, sx: float, rng: random.Random) -> None:
    """A grandstand: five rows, an aisle up through them, a walk along the
    top under a striped roof."""
    lo, hi = 42.0, 102.0
    for k in range(5):
        a, c = sorted((sx * (60.0 + k * 3.6), sx * (63.6 + k * 3.6)))
        y = 0.4 + LV * (k + 1)
        slab(b, rect(a, c, lo, hi), y, y, CREAM if k % 2 else "#f2c8b0")
        for z0, z1 in ((lo + 0.6, 68.0), (76.0, hi - 0.6)):
            if k == 4:
                continue
            mid = sx * (60.0 + k * 3.6 + 2.5)
            b.box([mid, y + 0.5, (z0 + z1) / 2.0], [1.4, 1.0, z1 - z0], (CHERRY, BUTTER, SKYBLUE, TEAL)[k])
    a, c = sorted((sx * 78.0, sx * 84.0))
    top = 0.4 + LV * 5
    slab(b, rect(a, c, lo, hi), top, top, WOOD_LIGHT, studs=True)
    _rail(b, "z", sx * 83.7, lo, hi, top, GOLD, every=10.0)
    for z in (lo + 1.0, 62.0, 82.0, hi - 1.0):
        b.box([sx * 82.6, (top + 20.0) / 2.0, z], [0.9, 20.0 - top, 0.9], WHITE)
    n = 10
    for k in range(n):
        z0 = lo - 1.0 + (hi - lo + 2.0) * k / n
        z1 = lo - 1.0 + (hi - lo + 2.0) * (k + 1) / n
        a, c = sorted((sx * 69.0, sx * 85.0))
        slab(b, rect(a, c, z0, z1), 20.6, 0.6, CHERRY if k % 2 else CREAM)
        b.box([sx * 68.8, 19.6, (z0 + z1) / 2.0], [0.4, 1.8, z1 - z0], CREAM if k % 2 else CHERRY)
    for z in (lo + 0.3, hi - 0.3):                        # the ends, boarded in
        for k in range(1, 5):
            y = 0.4 + LV * (k + 1)
            b.box([sx * (61.8 + k * 3.6), y + 0.9, z + (0.0)], [3.6, 1.8, 0.5], CHERRY)
    for k in range(5):
        z = lo + 6.0 + k * 11.5
        if 66.0 < z < 78.0:
            continue
        _bucket(b, sx * 80.2, z, top, 1.5, rng) if k % 2 == 0 else None
    _mark(b, sx * 74.0, 72.0, "the west stand" if sx < 0 else "the east stand", "sph", top)


def _cannon(b: Area, rng: random.Random) -> None:
    """The popping cannon: the carriage, its wheels and its limber are here,
    and the blocks you bump into; the barrel that jumps is a rig."""
    y, cz = TERRACE, 96.0
    for sx in (-1.0, 1.0):
        b.box([sx * 4.6, y + 7.6, cz], [1.4, 3.6, 9.0], CHERRY, material="metal")          # the cheeks
        b.box([sx * 4.6, y + 5.0, cz + 4.4], [1.6, 3.0, 12.0], CHERRY, material="metal")
        b.box([sx * 4.6, y + 2.4, cz + 9.4], [1.5, 3.0, 5.0], CHERRY, material="metal")
        b.box([sx * 4.6, y + 9.7, cz], [1.8, 0.6, 9.4], GOLD, material="metal")
        b.box([sx * 7.4, y + 6.4, cz], [1.8, 11.4, 11.4], CHERRY, alpha=0.0)
        b.cyl([sx * 7.4, y + 6.4, cz], [12.8, 1.4, 12.8], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        b.cyl([sx * 7.6, y + 6.4, cz], [10.6, 1.5, 10.6], CHERRY_DARK, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        for k in range(6):
            a = math.pi * k / 6.0
            b.box([sx * 8.0, y + 6.4, cz], [0.9, 11.4, 1.0], GOLD, material="metal", r=[a, 0.0, 0.0], collide=False)
        b.cyl([sx * 8.4, y + 6.4, cz], [3.0, 1.6, 3.0], GOLD, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([0.0, y + 6.4, cz], [16.0, 1.2, 1.2], STEEL_DARK, material="metal")
    b.box([0.0, y + 1.6, cz + 10.8], [10.6, 1.8, 1.6], GOLD, material="metal")
    # the barrel, as far as anybody walking into it is concerned
    for (z0, z1, y0, y1) in ((98.0, 104.0, 8.6, 15.6), (92.0, 98.0, 11.4, 19.4), (86.0, 92.0, 15.8, 24.0), (80.0, 86.0, 20.4, 28.6)):
        b.box([0.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0], [6.6, y1 - y0, z1 - z0], GOLD, alpha=0.0)
    # charges: sacks of kernels, a tub of matches, the rammer
    for (x, z, k) in ((17.2, 104.4, 0), (17.4, 101.4, 1), (17.0, 98.2, 2), (-14.0, 100.8, 3), (-16.6, 98.8, 0)):
        b.box([x, y + 1.3, z], [2.6, 2.6, 2.4], STRAW)
        _wrap(b.box([x, y + 2.7, z], [2.0, 0.5, 1.8], GOLD, decal="popcorn_kernels%d" % (k % 2)))
    b.box([7.4, y + 1.4, 106.2], [2.6, 2.8, 2.6], CHERRY)
    for k in range(3):
        b.box([6.8 + k * 0.6, y + 3.4, 106.2], [0.3, 1.6, 0.3], STRAW, collide=False)
        b.box([6.8 + k * 0.6, y + 4.3, 106.2], [0.45, 0.45, 0.45], CHERRY, collide=False)
    b.set_lure(11.0, TERRACE, 102.6, "the popping cannon", "light", "ll_popcorn_cannon", (0.0, 0.4, 56.0))


# =========================================================== the silos, west
def _silos(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Six silos, a colour each.  A stair winds up the red one; from its top a
    footbridge crosses to the row of four, a walk joins their tops, and the
    old conveyor bridge runs on from the last to the roof of the works.  The
    violet one burst, and there is a rainbow lying round it."""
    r = 13.0
    for x, z, k in SILOS:
        _silo(b, x, z, r, SILO_TOP, RAINBOW[k])
        d.bar(rect(x - 12.0, x + 12.0, z - 12.0, z + 12.0))
    rx, rz = RED_SILO
    _silo(b, rx, rz, r, SILO_TOP, RAINBOW[0])
    d.bar(rect(rx - 24.0, rx + 24.0, rz - 24.0, rz + 24.0))
    s.reserve(rect(rx - 24.0, rx + 24.0, rz - 24.0, rz + 24.0))
    slab(b, rect(rx - 22.0, rx + 22.0, rz - 22.0, rz + 22.0), 0.8, 0.8, PAVING, studs=True)
    # the stair round it: a square turn of four flights and their landings
    o, w = 14.0, 7.0                                  # its inner edge and its width
    y, rise = 0.8, (SILO_TOP - 0.8) / 4.0
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for leg in range(4):
        cx, cz = corners[leg]
        nx, nz = corners[(leg + 1) % 4]
        y1 = y + rise
        if leg:
            slab(b, rect(rx + cx * o, rx + cx * (o + w), rz + cz * o, rz + cz * (o + w)), y, 0.8, WOOD_LIGHT, studs=True)
            for e in (o + 0.6, o + w - 0.6):
                _post(b, rx + cx * e, rz + cz * (o + w - 0.6), 0.8, y - 0.8, CHERRY)
            _rail(b, "x", rz + cz * (o + w - 0.3), rx + min(cx * o, cx * (o + w)), rx + max(cx * o, cx * (o + w)), y, CHERRY)
            _rail(b, "z", rx + cx * (o + w - 0.3), rz + min(cz * o, cz * (o + w)), rz + max(cz * o, cz * (o + w)), y, CHERRY)
        if cz == nz:
            flight_open(b, "x", rx + cx * o, rx + nx * o, rz + min(cz * o, cz * (o + w)), rz + max(cz * o, cz * (o + w)), y, y1, WOOD_LIGHT)
            _slope_rail(b, "x", rz + cz * (o + w - 0.3), rx + cx * o, rx + nx * o, y, y1, CHERRY)
        else:
            flight_open(b, "z", rz + cz * o, rz + nz * o, rx + min(cx * o, cx * (o + w)), rx + max(cx * o, cx * (o + w)), y, y1, WOOD_LIGHT)
            _slope_rail(b, "z", rx + cx * (o + w - 0.3), rz + cz * o, rz + nz * o, y, y1, CHERRY)
        y = y1
    # the top landing, on to its cap
    top = SILO_TOP
    slab(b, rect(rx - o - w + 0.1, rx - o, rz - o - w, rz - o), top, 0.8, WOOD_LIGHT, studs=True)
    slab(b, rect(rx - o - w + 0.1, rx - o, rz - o, rz - o + 7.0), top, 0.7, WOOD_LIGHT, studs=True)
    slab(b, rect(rx - o, rx - 12.4, rz - o, rz - o + 7.0), top, 0.8, WOOD_LIGHT, studs=True)
    # the footbridge north, to the green silo
    gx = -188.0
    _bridge(b, rect(gx - 3.6, gx + 3.6, rz + 9.0, 234.0 - 9.0), top + 0.8, "z", CHERRY)
    # the walk along the four of them
    for a, c in ((-248.0, -218.0), (-218.0, -188.0), (-188.0, -158.0)):
        _bridge(b, rect(a + 8.0, c - 8.0, 230.4, 237.6), top + 0.8, "x", CHERRY)
    # the conveyor bridge: boarded in, windows down it, its belt still running
    x0, x1 = -146.0, HALL[0]
    z0, z1 = 227.0, 241.0
    steps = 3
    for k in range(steps):
        a, c = x0 + (x1 - x0) * k / steps, x0 + (x1 - x0) * (k + 1) / steps
        yy = (43.2, 41.6, HR)[k]
        slab(b, rect(a, c, z0, z1), yy, 1.2, STEEL, studs=True)
        for z in (z0 + 0.5, z1 - 0.5):
            b.box([(a + c) / 2.0, yy + 1.4, z], [c - a, 2.8, 1.0], CHERRY, material="metal")
            b.box([(a + c) / 2.0, yy + 8.4, z], [c - a, 1.6, 1.0], CHERRY, material="metal")
            for m in range(4):
                b.box([a + (c - a) * (m + 0.5) / 4.0, yy + 5.2, z], [1.2, 4.8, 1.0], CREAM, material="metal")
        slab(b, rect(a - (0.6 if k == 0 else 0.0), c, z0 - 0.6, z1 + 0.6), yy + 10.4, 1.2, CREAM if k % 2 else CHERRY_DARK)
        b.box([(a + c) / 2.0, yy + 1.1, z1 - 3.2], [c - a, 2.2, 4.2], "#5a6a8a", material="metal")
        b.box([(a + c) / 2.0, yy + 2.4, z1 - 3.2], [c - a, 0.4, 4.8], INK)
        strip_light(b, (a + c) / 2.0, z0 + 5.0, yy + 9.2, c - a - 4.0, "x", WARM)
    for x in (-130.0, -110.0):
        for z in (z0 + 1.2, z1 - 1.2):
            _post(b, x, z, 0.0, 39.4, STEEL_DARK, 1.6)
        b.box([x, 26.0, (z0 + z1) / 2.0], [0.8, 0.8, z1 - z0 - 3.0], STEEL_DARK, material="metal")
    # the violet one, down one side
    bx, bz = BURST
    d.bar(rect(bx - 12.0, bx + 12.0, bz - 6.0, bz + 12.0))
    for k in range(10):
        a = TAU * k / 10.0 + 0.3
        front = math.cos(a) < -0.25                  # (its south side is the one that went)
        h = 5.0 + 3.0 * abs(math.sin(a)) if front else 22.0 + 7.0 * math.cos(a) + rng.uniform(-2.0, 2.0)
        px, pz = bx + math.sin(a) * 10.6, bz + 3.0 + math.cos(a) * 10.0
        b.box([px, h / 2.0, pz], [6.4, h, 5.4], RAINBOW[5] if k % 2 else _shade(RAINBOW[5], 0.14), material="metal")
        if not front:
            b.box([px, h + 0.4, pz], [6.6, 0.8, 5.6], CREAM, material="metal")
        else:
            b.box([bx + math.sin(a) * 16.0, 1.2, bz + math.cos(a) * 15.0], [5.8, 0.5, 6.4], RAINBOW[5], material="metal",
                  r=[0.25, a, 0.0], collide=False)
    d.heap(rect(-276.0, -216.0, 144.0, 204.0),
           lambda x, z: 6.4 - math.hypot(x - bx, (z - bz + 6.0) * 1.1) / 6.4 + _roll(x, z, 1.0) * 0.5, stuff="rainbow")
    d.clear(rect(-246.0, -210.0, 126.0, 150.0))
    _stairhead(b, S_SILO, "x-", "KERNEL GALLERIES", rng)
    _mark(b, rx - 17.0, rz, "the red silo", "cp", 12.0)
    _mark(b, -188.0, 234.0, "the silo tops", "spc", SILO_TOP + 0.8)
    _mark(b, bx, bz - 18.0, "the rainbow spill", "er", 4.0)
    supply_ammo(b, -209.6, SILO_TOP, 243.0, "z-")
    barrel_spot(b, -205.0, 0.8, 154.6)


def _post(b: Area, x: float, z: float, y0: float, y1: float, colour: str, w: float = 1.0) -> None:
    b.box([x, (y0 + y1) / 2.0, z], [w, y1 - y0, w], colour, material="metal")


def flight_open(b: Area, axis: str, near: float, far: float, lo: float, hi: float, y0: float, y1: float, colour: str,
                rise: float = LV, thick: float = 0.9) -> None:
    """A stair of planks with air under it (over head height, please)."""
    steps = max(1, int(math.ceil(abs(y1 - y0) / rise - 1e-6)))
    dy, run = (y1 - y0) / steps, (far - near) / steps
    for i in range(steps):
        a, c = near + run * i, near + run * (i + 1)
        top = y0 + dy * (i + 1)
        r = rect(a, c, lo, hi) if axis == "x" else rect(lo, hi, a, c)
        slab(b, r, top, abs(dy) + thick, colour if i % 2 else _shade(colour, -0.08))


def _slope_rail(b: Area, axis: str, at: float, near: float, far: float, y0: float, y1: float, colour: str, h: float = 3.2) -> None:
    """A rail that climbs with a stair, in short lengths."""
    n = max(2, int(abs(far - near) // 4.0))
    for k in range(n):
        a, c = near + (far - near) * k / n, near + (far - near) * (k + 1) / n
        y = y0 + (y1 - y0) * (k + 1) / n
        mid, w = (a + c) / 2.0, abs(c - a)
        size = [w, 0.5, 0.5]
        for yy in (y + h - 0.4, y + h * 0.5):
            b.box([mid, yy, at] if axis == "x" else [at, yy, mid], size if axis == "x" else [0.5, 0.5, w], GOLD if yy > y + 2 else colour)
        b.box([c, y + h / 2.0 - 0.6, at] if axis == "x" else [at, y + h / 2.0 - 0.6, c], [0.6, h + 0.8, 0.6], colour)


def _bridge(b: Area, r: Rect, top: float, along: str, colour: str) -> None:
    """A footbridge: boards, two girders under them, rails."""
    x0, x1, z0, z1 = r
    slab(b, r, top, 0.8, WOOD_LIGHT, studs=True)
    if along == "x":
        for z in (z0 + 0.4, z1 - 0.4):
            b.box([(x0 + x1) / 2.0, top - 1.4, z], [x1 - x0, 1.2, 0.8], colour, material="metal")
            _rail(b, "x", z, x0, x1, top, colour, bar=GOLD)
    else:
        for x in (x0 + 0.4, x1 - 0.4):
            b.box([x, top - 1.4, (z0 + z1) / 2.0], [0.8, 1.2, z1 - z0], colour, material="metal")
            _rail(b, "z", x, z0, z1, top, colour, bar=GOLD)


def _silo(b: Area, x: float, z: float, r: float, top: float, colour: str) -> None:
    """A silo: a drum in two shades, hoops, a deck round its cap."""
    dark = _shade(colour, -0.16)
    n = 5
    for k in range(n):
        y0, y1 = top * k / n, top * (k + 1) / n
        b.cyl([x, (y0 + y1) / 2.0, z], [r * 2.0 - (0.5 if k % 2 else 0.0), y1 - y0, r * 2.0 - (0.5 if k % 2 else 0.0)],
              colour if k % 2 == 0 else dark, material="metal")
    # the engine makes a drum's collider a box a little smaller than it: fill it out
    b.box([x, top / 2.0, z], [r * 1.84, top - 1.0, r * 1.3], dark, alpha=0.0)
    b.box([x, top / 2.0, z], [r * 1.3, top - 1.4, r * 1.84], dark, alpha=0.0)
    for k in range(1, n):
        b.cyl([x, top * k / n, z], [r * 2.0 + 0.7, 0.8, r * 2.0 + 0.7], CREAM, material="metal")
    slab(b, rect(x - r + 0.6, x + r - 0.6, z - r + 0.6, z + r - 0.6), top + 0.0, 0.8, STEEL, studs=True)
    b.cone([x, top + 3.0, z], [12.0, 6.0, 12.0], CREAM, material="metal")
    b.box([x, top + 1.6, z], [7.0, 3.2, 7.0], CREAM, alpha=0.0)
    b.box([x, top + 6.4, z], [2.0, 1.6, 2.0], colour, material="metal")


# ================================================================== depot
def _depot(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The railway depot: a platform along the line, the waiting room, the
    parcels office, a clock that stopped at a quarter to three."""
    x0, x1, z0, z1 = DEPOT
    plat = rect(-258.0, -150.0, 30.0, 72.0)
    d.bar(plat, 2)
    s.reserve(plat)
    y = 3.2
    slab(b, plat, y, y, PAVING, studs=True)
    b.box([-204.0, y + 0.06, 31.2], [107.0, 0.12, 1.6], BUTTER, collide=False)
    for r, ax in ((rect(-258.0, -150.0, 72.0, 76.8), "z"),):
        for k, (a, c) in enumerate(((-250.0, -238.0), (-176.0, -160.0))):
            flight(b, "z", 76.8, 72.0, a, c, 0.0, y, CREAM_DARK, fill=0.0, rise=LV)
    flight(b, "x", -145.2, -150.0, 34.0, 62.0, 0.0, y, CREAM_DARK, fill=0.0, rise=LV)
    flight(b, "x", -262.8, -258.0, 34.0, 62.0, 0.0, y, CREAM_DARK, fill=0.0, rise=LV)
    body, trim = "#2f9a6a", CREAM
    f = y + 0.4
    doors = {"z-": [(-226.0, -218.0, f + 8.4), (-190.0, -182.0, f + 8.4)], "z+": [(-208.0, -200.0, f + 8.4)], "x-": [(50.0, 58.0, f + 8.4)]}
    _storey(b, DEPOT, y, y + 11.0, body, doors,
            {"z-": [(-236.0, -230.0, 7.0, 11.6), (-214.0, -206.0, 7.0, 11.6), (-202.0, -194.0, 7.0, 11.6), (-178.0, -172.0, 7.0, 11.6)],
             "z+": [(-234.0, -224.0, 7.0, 11.6), (-190.0, -180.0, 7.0, 11.6)], "x+": [(50.0, 58.0, 7.0, 11.6)]}, trim, box="#ff8ab0")
    _band(b, DEPOT, y, y + 1.2, 0.4, "#1f7a50", [("z-", -227.0, -217.0), ("z-", -191.0, -181.0), ("z+", -209.0, -199.0), ("x-", 49.0, 59.0)])
    inner = _inside(DEPOT)
    _tiles(b, inner, f, "popcorn_checker", 10.0, thick=0.4)
    for side, spans in doors.items():
        for a, c, _h in spans:
            r = {"z-": rect(a, c, z0, z0 + 2.0), "z+": rect(a, c, z1 - 2.0, z1), "x-": rect(x0, x0 + 2.0, a, c)}[side]
            slab(b, r, f, 0.4, CREAM)
    eave = rect(x0 - 3.0, x1 + 3.0, 34.0, z1 + 3.0)
    slab(b, eave, y + 12.0, 1.0, CHERRY_DARK)
    for k in range(4):
        i = 2.0 + k * 3.0
        slab(b, rect(x0 - 3.0 + i, x1 + 3.0 - i, 34.0 + i, z1 + 3.0 - i), y + 13.4 + k * 1.4, 1.4, CHERRY if k % 2 == 0 else CHERRY_DARK)
    for k in range(7):
        px = x0 + k * (x1 - x0) / 6.0
        b.box([px, (y + y + 11.0) / 2.0, 35.0], [0.9, 11.0, 0.9], trim)
        b.box([px, y + 10.2, 36.4], [0.6, 0.6, 3.0], trim)
        b.box([px, y + 0.6, 35.0], [1.6, 1.2, 1.6], CHERRY)
    n = 24
    for k in range(n):                                   # the valance
        a = eave[0] + (eave[1] - eave[0]) * k / n
        b.box([a + (eave[1] - eave[0]) / n / 2.0, y + 10.7 - (0.4 if k % 2 else 0.0), 33.7], [(eave[1] - eave[0]) / n, 1.8, 0.4],
              CREAM if k % 2 else CHERRY)
    # inside: two rooms, benches, the ticket window, parcels
    wall(b, "z", -199.0, 1.0, inner[2], inner[3], f, y + 11.0, trim, [(50.0, 58.0, f + 8.4)])
    _bench(b, -224.0, 61.6, f, "x", WOOD_LIGHT, 12.0)
    _bench(b, -212.0, 53.0, f, "x", WOOD_LIGHT, 10.0)
    b.box([-236.0, f + 2.0, 61.0], [3.4, 4.0, 3.4], INK, material="metal")
    b.cyl([-236.0, (f + 4.0 + y + 11.0) / 2.0, 61.0], [1.2, y + 7.0 - f, 1.2], INK, material="metal")
    b.box([-236.0, f + 1.8, 59.2], [1.6, 1.2, 0.3], "#ff9a2e", material="neon")
    b.box([-176.0, f + 1.8, 52.0], [3.0, 3.6, 10.0], WOOD_DARK)
    b.box([-176.0, f + 3.8, 52.0], [3.8, 0.4, 10.6], GOLD)
    for (x, z, yy, q) in ((-192.0, 61.6, 0.0, 3.4), (-188.0, 61.8, 0.0, 3.0), (-190.0, 61.6, 3.4, 2.8), (-172.6, 61.4, 0.0, 3.6), (-196.0, 45.8, 0.0, 3.2)):
        _carton(b, x, z, f + yy, q)
    supply_med(b, -196.4, f, 62.0, "x+")
    strip_light(b, -219.0, 54.0, y + 11.0, 30.0, "x", WARM)
    strip_light(b, -184.0, 54.0, y + 11.0, 24.0, "x", WARM)
    board_letters(b, -204.0, y + 14.0, 34.0 + 1.9, "BUTTERFIELD", 2.2, CREAM, CHERRY, facing="z-")
    # the clock tower, over the ticket office
    t = rect(-188.0, -178.0, 47.9, 58.1)
    b.box([-183.0, y + 20.0, 53.0], [10.0, 11.0, 10.2], body)
    _band(b, t, y + 25.0, y + 26.0, 0.8, trim)
    _band(b, t, y + 17.0, y + 18.0, 0.6, trim)
    for k in range(4):
        slab(b, rect(-189.0 + k * 1.3, -177.0 - k * 1.3, 47.0 + k * 1.3, 59.0 - k * 1.3), y + 27.0 + k * 1.3, 1.3, CHERRY if k % 2 == 0 else CHERRY_DARK)
    for side, (cx, cz) in (("z-", (-183.0, 48.0)), ("z+", (-183.0, 58.0)), ("x+", (-178.0, 53.0)), ("x-", (-188.0, 53.0))):
        dx, dz = SIDE_OUT[side]
        b.box([cx + dx * 0.3, y + 21.4, cz + dz * 0.3], [6.0, 6.0, 0.6], WHITE, r=[0.0, SIDE_TURN[side], 0.0], decal="popcorn_clock")
    # on the platform: trolleys, a water crane, the name
    for x, c in ((-242.0, CHERRY), (-160.0, TEAL)):
        b.box([x, y + 1.2, 40.0], [7.0, 0.8, 3.6], c)
        b.box([x - 3.0, y + 2.6, 40.0], [0.5, 2.4, 3.4], c)
        _carton(b, x + 1.6, 40.0, y + 1.6, 2.4)
    b.cyl([-254.0, y + 7.0, 38.0], [1.8, 14.0, 1.8], CHERRY_DARK, material="metal")
    b.box([-254.0, y + 13.4, 35.4], [1.2, 1.2, 6.4], CHERRY_DARK, material="metal")
    b.box([-254.0, y + 11.8, 32.8], [1.0, 2.6, 1.0], INK, collide=False)
    # a box car on the line, both its doors open
    _boxcar(b, -118.0, 21.0, LV, "#c84a2a")
    _mark(b, -204.0, 54.0, "the depot", "shp", f)
    _mark(b, -118.0, 26.0, "the box car", "ec", LV)


def _boxcar(b: Area, x: float, z: float, y: float, colour: str) -> None:
    """A box car with its doors slid back: a way through, and a place to
    stand a moment."""
    f = y + 2.4
    b.box([x, y + 1.9, z], [28.0, 1.0, 8.4], STEEL_DARK, material="metal")
    for sz in (-1.0, 1.0):
        for a, c in ((-14.0, -5.0), (5.0, 14.0)):
            b.box([x + (a + c) / 2.0, f + 4.4, z + sz * 3.9], [c - a, 8.8, 0.6], colour)
            for k in range(3):
                b.box([x + a + 1.4 + k * 3.0, f + 4.4, z + sz * 4.3], [0.4, 8.6, 0.2], _shade(colour, -0.2))
        b.box([x + 9.6, f + 4.2, z + sz * 4.6], [9.0, 8.0, 0.4], _shade(colour, 0.12))
        flight(b, "z", z + sz * 8.8, z + sz * 4.2, x - 5.0, x + 5.0, y, f, WOOD, fill=0.0, rise=LV)
    for sx in (-1.0, 1.0):
        b.box([x + sx * 13.7, f + 4.4, z], [0.6, 8.8, 7.2], colour)
    b.box([x, f + 9.2, z], [28.8, 0.8, 9.0], INK)
    b.box([x, f + 9.9, z], [28.0, 0.6, 4.0], STEEL_DARK)
    for (u, q) in ((-10.4, 3.6), (-10.8, 3.0), (10.6, 3.6)):
        _carton(b, x + u, z + (1.4 if q > 3.2 else -1.8), f, q)
    _wheels(b, x, z, y, "x", (-11.0, -7.6, 7.6, 11.0))


# ============================================================== ball park
def _ball_park(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Kernels Park, home of the Butterfield Kernels: a bowl let into the
    grass, two rows of seats all the way round it, the diamond at the bottom,
    and in centre field a homer nobody is ever going to find."""
    x0, x1, z0, z1 = PARK
    ring = (LV, LV * 2.0, LV * 3.0)
    seats = ("#e8c878", "#f0d89a")
    outer = PARK
    for k in range(2):
        inner = rect(outer[0] + 6.0, outer[1] - 6.0, outer[2] + 6.0, outer[3] - 6.0)
        plate(b, carve(outer, [inner]), -ring[k], 6.0 - ring[k] + 2.0, seats[k], studs=True)
        # benches along it, with gaps to walk down through
        col = (CHERRY, TEAL)[k]
        for z, zz in ((outer[2] + 4.6, 1), (outer[3] - 4.6, -1)):
            for a, c in _spans(inner[0] + 2.0, inner[1] - 2.0, [(-242.0, -232.0), (-212.0, -202.0), (-180.0, -170.0), (-148.0, -138.0)]):
                b.box([(a + c) / 2.0, -ring[k] + 0.6, z], [c - a, 1.2, 1.6], col)
        outer = inner
    f = outer
    y = -ring[2]
    grass, dirt = [], []
    infield = [rect(-216.0, -186.0, -57.0, -27.0), rect(-222.0, -180.0, -51.0, -33.0), rect(-210.0, -192.0, -63.0, -21.0)]
    diamond: List[Rect] = []
    for r in infield:
        diamond += carve(r, diamond)
    core = rect(-210.0, -192.0, -51.0, -33.0)
    for r in diamond:
        for q in carve(r, [core]):
            slab(b, q, y, 3.2, "#d8945a")
    slab(b, core, y, 3.2, GRASS_TOP, studs=True, material="grass")
    home = rect(-234.0, -222.0, -48.0, -36.0)
    slab(b, home, y, 3.2, "#d8945a")
    n = 9
    for k in range(n):
        a, c = f[0] + (f[1] - f[0]) * k / n, f[0] + (f[1] - f[0]) * (k + 1) / n
        for q in carve(rect(a, c, f[2], f[3]), infield + [home]):
            slab(b, q, y, 3.2, GRASS_HI if k % 2 else GRASS, studs=True, material="grass")
    # chalk, bags, the mound, the plate
    cz = -42.0
    hx = -228.0
    for sgn in (-1.0, 1.0):
        b.box([hx + 24.0, y + 0.04, cz + sgn * 14.0], [58.0, 0.08, 0.5], WHITE, r=[0.0, -sgn * math.atan2(14.0, 24.0), 0.0], collide=False)
    for (x, z) in ((-201.0, -24.0), (-201.0, -60.0), (-183.0, -42.0)):
        b.box([x, y + 0.25, z], [2.2, 0.5, 2.2], WHITE)
    b.box([hx, y + 0.06, cz], [1.6, 0.12, 1.6], WHITE, collide=False)
    b.box([-201.0, y + 0.4, cz], [7.0, 0.8, 7.0], "#c8844a")
    b.box([-201.0, y + 0.86, cz], [1.6, 0.12, 0.5], WHITE, collide=False)
    # the backstop and the dugouts
    for k in range(5):
        zz = cz - 12.0 + k * 6.0
        b.cyl([-238.6, y + 6.0, zz], [0.7, 12.0, 0.7], TEAL, material="metal")
        if k < 4:
            b.box([-238.6, y + 5.6, zz + 3.0], [0.3, 11.2, 5.4], "#cfd8e0", material="metal", alpha=0.35)
    for sz, colour, name in ((-1.0, CHERRY, "HOME"), (1.0, SKYBLUE, "AWAY")):
        zc = cz + sz * 21.0
        r = rect(-222.0, -206.0, min(zc - 3.0, zc + 3.0), max(zc - 3.0, zc + 3.0))
        b.box([-214.0, y + 0.9, zc + sz * 1.6], [14.0, 1.8, 1.6], WOOD_LIGHT)
        b.box([-214.0, y + 3.8, zc + sz * 2.7], [16.0, 7.6, 0.6], colour)
        for x in (-221.6, -206.4):
            b.box([x, y + 4.4, zc], [0.8, 8.8, 5.0], colour)
        slab(b, rect(-223.0, -205.0, r[2] - 0.6, r[3] + 0.6), y + 9.6, 0.8, CREAM)
        wall_sign(b, -214.0, y + 8.9 + 1.6, zc - sz * 3.2, 7.0, 1.8, sign_decal(name, colour, WHITE, 3.9), "z+" if sz < 0 else "z-", colour)
    # out past centre field: the scoreboard, and the wall with the adverts on
    _billboard(b, -122.0, 0.0, -42.0, 30.0, 13.0, 9.0, "popcorn_score", "x-", CHERRY)
    for k, (z, deco) in enumerate(((-66.0, "popcorn_colonel"), (-18.0, "popcorn_brush"))):
        _billboard(b, -122.0, 0.0, z, 11.0, 7.0, 5.0, deco, "x-", (GOLD, SKYBLUE)[k])
    # the lights
    for x in (-248.0, -132.0):
        for z in (-82.0, -2.0):
            b.box([x, 14.0, z], [1.4, 28.0, 1.4], CREAM, material="metal")
            b.box([x, 28.6, z], [9.0, 5.2, 1.2], STEEL_DARK, material="metal")
            out = 1.0 if z < -40 else -1.0
            for i in range(3):
                for j in range(2):
                    b.box([x - 2.8 + i * 2.8, 27.4 + j * 2.4, z + out * 0.75], [2.0, 1.7, 0.3], "#fff6d0", material="neon", collide=False)
    # a vendor's cart left on the walk
    _cart(b, -258.0, -42.0, 0.0, rng)
    # what blew in: drifts in the outfield
    drift = Drifts(y)
    drift.heap(rect(-168.0, -138.0, -66.0, -18.0), lambda x, z: 3.4 - math.hypot(x + 141.0, (z + 40.0) * 0.8) / 7.0 + _roll(x, z, 3.0) * 0.5)
    drift.shut = {c: None for c in Drifts.cells(rect(-138.0, -132.0, -72.0, -12.0))}
    for c in Drifts.cells(rect(-150.0, -138.0, -72.0, -12.0)):
        if c[1] * CELL < -66.0 or c[1] * CELL >= -18.0:
            drift.shut[c] = None
    drift.settle()
    drift.lay(b, rng, 0.08)
    _boulder(b, -160.0, -28.0, y, 5.0, rng)
    d.clear(rect(-264.0, -120.0, -90.0, 6.0))
    supply_ammo(b, -210.0, y, cz + 19.6, "z-")
    barrel_spot(b, -190.0, y, -58.0)
    _mark(b, -201.0, -42.0, "Kernels Park", "he", y)
    _mark(b, -140.0, -42.0, "the scoreboard", "e", -LV * 2)


def _cart(b: Area, x: float, z: float, y: float, rng: random.Random) -> None:
    """A popcorn barrow: glass box, striped roof, two big wheels."""
    b.box([x, y + 2.6, z], [4.0, 2.4, 6.0], CHERRY)
    b.box([x, y + 4.0, z], [4.4, 0.4, 6.4], GOLD)
    b.box([x, y + 5.8, z], [3.8, 3.2, 5.6], "#fff2c8", material="glass", alpha=0.4)
    _wrap(b.box([x, y + 4.9, z], [3.3, 1.4, 5.0], POP, decal="popcorn_drift1", collide=False))
    for dx in (-1.9, 1.9):
        for dz in (-2.8, 2.8):
            b.box([x + dx, y + 6.2, z + dz], [0.3, 4.0, 0.3], GOLD)
    for k in range(4):
        slab(b, rect(x - 2.8, x + 2.8, z - 4.0 + k * 2.0, z - 2.0 + k * 2.0), y + 8.8, 0.6, CHERRY if k % 2 else CREAM)
    for dx in (-2.2, 2.2):
        b.cyl([x + dx, y + 1.9, z + 1.0], [3.8, 0.4, 3.8], GOLD, r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([x, y + 0.7, z - 2.4], [0.5, 1.4, 0.5], WOOD_DARK)


# ============================================================= salt works
def _salt_works(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Where the salt comes from: pans of brine drying in three colours, hills
    of it, the shed, and on its rock the lighthouse, which is a shaker."""
    # the pans, stepped down from the pump
    cols = ("#ff9ab8", "#aee6f2", "#ffd0dc", "#8ad8e0", "#ffb8c8", "#c8f0f4")
    s.reserve(rect(-270.0, -192.0, -186.0, -102.0))
    d.bar(rect(-270.0, -192.0, -186.0, -102.0))
    for i in range(4):
        for j in range(4):
            r = rect(-270.0 + i * 19.5, -270.0 + (i + 1) * 19.5, -186.0 + j * 21.0, -186.0 + (j + 1) * 21.0)
            h = 0.6 + 0.8 * ((3 - i + j) // 2)
            slab(b, r, h, h, SALT, studs=True)
            q = rect(r[0] + 2.4, r[1] - 2.4, r[2] + 2.4, r[3] - 2.4)
            b.box([(q[0] + q[1]) / 2.0, h + 0.05, (q[2] + q[3]) / 2.0], [q[1] - q[0], 0.1, q[3] - q[2]], cols[(i * 2 + j) % 6],
                  material="glass", alpha=0.9, collide=False)
            if (i + j) % 3 == 0:
                for k in range(3):
                    w = 3.4 - k * 1.0
                    b.box([q[0] + 4.0, h + 0.5 + k * 0.9, q[2] + 4.0], [w, 1.0, w], SALT)
    # a rake or two, left standing
    for (x, z) in ((-236.0, -150.0), (-205.0, -128.0)):
        b.box([x, 4.4, z], [0.4, 6.4, 0.4], WOOD)
        b.box([x, 1.9, z], [2.6, 0.4, 0.6], WOOD_DARK)
    # hills of the stuff, and the way down to the mine between them
    for (cx, cz, r, h) in ((-146.0, -206.0, 26.0, 5.6), (-150.0, -248.0, 24.0, 5.0), (-134.0, -172.0, 14.0, 2.6), (-262.0, -262.0, 26.0, 5.0)):
        d.heap(rect(math.floor((cx - r) / 6.0) * 6.0, math.ceil((cx + r) / 6.0) * 6.0, math.floor((cz - r) / 6.0) * 6.0, math.ceil((cz + r) / 6.0) * 6.0),
               lambda x, z, cx=cx, cz=cz, r=r, h=h: h * (1.0 - math.hypot(x - cx, z - cz) / r) + _roll(x, z, 6.0) * 0.4, stuff="salt")
    d.clear(rect(-180.0, -156.0, -204.0, -150.0))
    d.bar(rect(-180.0, -156.0, -186.0, -156.0))
    _stairhead(b, S_SALT, "z-", "SALT MINE", rng, colour="#ff7a9a", ink=WHITE)
    # the shed: open down one side, a belt up into its loft
    shed = rect(-150.0, -114.0, -138.0, -108.0)
    d.bar(rect(-150.0, -114.0, -138.0, -108.0))
    s.reserve(shed)
    body = "#ff9ab8"
    doors = {"x-": [(-128.0, -118.0, 9.6)], "z-": [(-138.0, -126.0, 9.6)], "x+": [(-128.0, -118.0, 9.6)]}
    _storey(b, shed, 0.0, 12.0, body, doors, {"z+": [(-144.0, -136.0, 4.0, 9.0), (-128.0, -120.0, 4.0, 9.0)]}, WHITE)
    _floor(b, _inside(shed), F0, F0, "#eef2f8")
    _sills(b, shed, doors, F0, "#eef2f8")
    _floor(b, shed, 13.2, 1.2, "#d86a8a")
    for k in range(4):
        i = 1.0 + k * 3.4
        slab(b, rect(shed[0] - 1.0, shed[1] + 1.0, shed[2] - 2.0 + i, shed[3] + 2.0 - i), 14.6 + k * 1.4, 1.4, WHITE if k % 2 else "#ff7a9a")
    for (x, z, h) in ((-144.0, -113.0, 5.0), (-139.0, -112.4, 3.6), (-119.4, -113.4, 4.4)):
        _wrap(b.box([x, F0 + h / 2.0, z], [5.0, h, 4.6], SALT, decal="popcorn_salt"))
        _wrap(b.box([x + 0.4, F0 + h + 0.7, z - 0.2], [3.0, 1.4, 2.8], SALT, decal="popcorn_salt"))
    _sacks(b, -121.0, -134.0, 6.4, "x", F0)
    strip_light(b, -132.0, -122.0, 12.0, 24.0, "x", WARM)
    wall_sign(b, -132.0, 11.0, -138.6, 16.0, 2.0, sign_decal("BUTTERFIELD SALT", WHITE, "#d83a6a", 8.0), "z-", WHITE)
    supply_med(b, -145.4, F0, -134.0, "z+")
    _shaker(b, s, d, rng)
    _mark(b, -231.0, -144.0, "the salt pans", "he", 0.6)
    _mark(b, -132.0, -122.0, "the salt shed", "se", F0)


def _shaker(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The lighthouse: a salt shaker forty units high, its stair up the
    inside, and a lamp under the holes in its cap."""
    cx, cz = SHAKER
    base = rect(cx - 24.0, cx + 24.0, cz - 24.0, cz + 24.0)
    d.bar(base)
    s.reserve(base)
    for k, (i, c) in enumerate(((0.0, "#ffd6e0"), (3.0, SALT))):
        slab(b, rect(base[0] + i, base[1] - i, base[2] + i, base[3] - i), LV * (k + 1), LV, c, studs=True)
    y0 = LV * 2.0
    r = 17.0
    h = 40.0
    # its walls: a square with the corners taken off, striped blue and white
    blue, white = "#3aa8e0", WHITE
    bands = [(y0, 10.0, white), (10.0, 17.0, blue), (17.0, 24.0, white), (24.0, 31.0, blue), (31.0, y0 + h, white)]
    door = (-4.5, 4.5, y0 + 8.8)
    for a, c, col in bands:
        for side in ("x-", "x+", "z-", "z+"):
            out = SIDE_OUT[side]
            gaps = [(door[0], door[1], a - 1.0, door[2])] if side == "x+" else []
            gaps += [(-2.0, 2.0, 18.4, 23.0)] if side in ("z-", "x-") else []
            gaps += [(-2.0, 2.0, 32.4, 37.0)] if side in ("z+", "x+") else []
            use = [(u0 + (cz if out[0] else cx), u1 + (cz if out[0] else cx), max(lo, a - 1.0), min(hi, c)) for u0, u1, lo, hi in gaps
                   if lo < c and hi > a]
            at = (cx + out[0] * (r - 1.0)) if out[0] else (cz + out[1] * (r - 1.0))
            mid = cz if out[0] else cx
            holed_wall(b, "z" if out[0] else "x", at, 2.0, mid - 12.0, mid + 12.0, a, c, col, use, glass=True)
        for sx in (-1.0, 1.0):
            for sz in (-1.0, 1.0):
                # (the corners are cut off outside and square inside, for the stair's landings)
                b.box([cx + sx * 14.6, (a + c) / 2.0, cz + sz * 14.6], [3.1, c - a, 3.1], col)
                b.box([cx + sx * 15.8, (a + c) / 2.0 - 0.03, cz + sz * 13.0], [1.9, c - a - 0.06, 2.1], col)
                b.box([cx + sx * 13.0, (a + c) / 2.0 - 0.05, cz + sz * 15.8], [2.1, c - a - 0.1, 1.9], col)
    b.box([cx + r + 0.4, y0 + 9.6, cz], [0.8, 1.4, 12.0], GOLD)
    flight(b, "x", cx + 28.8, cx + 24.0, cz - 5.0, cz + 5.0, 0.0, LV, "#ffe6ee", fill=0.0, rise=LV / 2.0)
    slab(b, rect(cx - 15.0, cx + r, cz - 4.5, cz + 4.5), y0 + 0.2, 0.2, "#ffe6ee")
    # the stair: round the inside, six wide, landings in the corners
    y, inner = y0, 13.0
    legs = 5
    rise = h / legs
    corners = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    w = 6.0
    for leg in range(legs):
        ax, az = corners[leg % 4]
        nx, nz = corners[(leg + 1) % 4]
        y1 = y + rise
        a0, a1 = inner - w, inner
        if leg:
            slab(b, rect(cx + ax * a0, cx + ax * a1, cz + az * a0, cz + az * a1), y, 0.8, WOOD_LIGHT)
        if az == nz:
            lo, hi = sorted((cz + az * a0, cz + az * a1))
            flight_open(b, "x", cx + ax * a0, cx + nx * a0, lo, hi, y, y1, WOOD_LIGHT)
        else:
            lo, hi = sorted((cx + ax * a0, cx + ax * a1))
            flight_open(b, "z", cz + az * a0, cz + nz * a0, lo, hi, y, y1, WOOD_LIGHT)
        y = y1
    top = y0 + h
    # the lamp room: glass all round, the cap over it
    full = rect(cx - 19.0, cx + 19.0, cz - 19.0, cz + 19.0)
    well = rect(cx - 7.0, cx + 13.0, cz + 7.0, cz + 13.0)
    plate(b, carve(full, [well]), top + 0.8, 0.8, STEEL, studs=True)
    _rail(b, "x", cz + 6.7, cx - 7.0, cx + 13.0, top + 0.8, GOLD)
    _rail(b, "z", cx + 13.3, cz + 7.0, cz + 13.0, top + 0.8, GOLD)
    _rail(b, "x", cz + 13.3, cx - 7.0, cx + 13.0, top + 0.8, GOLD)
    room_walls(b, rect(full[0] + 0.1, full[1] - 0.1, full[2] + 0.1, full[3] - 0.1), 0.8, top + 0.8, top + 3.6, blue)
    for sx in (-1.0, 1.0):
        for sz in (-1.0, 1.0):
            b.box([cx + sx * 18.2, top + 6.6, cz + sz * 18.2], [1.6, 11.6, 1.6], STEEL, material="metal")
    for k, (w_, h_) in enumerate(((41.0, 2.4), (37.0, 2.6), (29.0, 2.2), (19.0, 1.6))):
        b.box([cx, top + 13.0 + (0.0, 2.5, 4.9, 6.8)[k], cz], [w_, h_, w_], STEEL if k % 2 == 0 else "#a8b0bc", material="metal")
    for (dx, dz) in ((-6.0, -6.0), (6.0, -6.0), (-6.0, 6.0), (6.0, 6.0), (0.0, 0.0)):
        b.box([cx + dx, top + 20.7 - (0.0 if abs(dx) < 9 else 1.0), cz + dz], [2.6, 0.3, 2.6], INK, collide=False)
    b.cyl([cx, top + 2.6, cz], [4.0, 3.6, 4.0], GOLD, material="metal")
    b.cyl([cx, top + 6.4, cz], [5.0, 4.0, 5.0], "#fff6d0", material="neon")
    b.cyl([cx, top + 9.6, cz], [5.6, 2.4, 5.6], GOLD, material="metal")
    b.cyl([cx, top + 11.4, cz], [1.6, 1.6, 1.6], GOLD, material="metal")
    # a big blue S on it, so nobody takes it for the pepper
    for side in ("x+", "z+", "z-"):
        dx, dz = SIDE_OUT[side]
        _letters(b, "S", cx + dx * (r + 0.01), 26.0 - 1.0, cz + dz * (r + 0.01), 9.0, side, CHERRY, 0.8)
    supply_ammo(b, cx - 11.0, top + 0.8, cz - 11.0, "x+")
    barrel_spot(b, cx + 20.0, LV, cz - 18.0)
    _mark(b, cx - 8.0, cz - 2.0, "the shaker light", "pce", top + 0.8)


# =================================================================== farm
def _cob(b: Area, x: float, z: float, y: float, h: float, w: float, rng: random.Random, husk: float = 0.45, solid: bool = True) -> None:
    """A giant cob, stood on its end: rows of fat grains, narrower at the
    top, its husk peeled down round it."""
    n = max(3, int(round(h / (w * 0.9))))
    step = h / n
    for k in range(n):
        f = 1.0 - 0.42 * max(0.0, (k - n * 0.45) / (n * 0.55)) ** 1.6 - (0.08 if k == 0 else 0.0)
        ww = w * f
        _wrap(b.box([x, y + step * (k + 0.5), z], [ww, step, ww], CORN_YELLOW, decal="popcorn_cob", collide=solid))
        _wrap(b.box([x, y + step * (k + 0.5), z], [ww * 0.72, step - 0.1, ww + w * 0.16], CORN_YELLOW, decal="popcorn_cob", collide=solid))
        _wrap(b.box([x, y + step * (k + 0.5), z], [ww + w * 0.16, step - 0.14, ww * 0.72], CORN_YELLOW, decal="popcorn_cob", collide=solid))
    b.box([x, y + h + w * 0.1, z], [w * 0.4, w * 0.24, w * 0.4], "#ffe88a", collide=solid)
    hh = h * husk
    for k in range(4):
        a = k * math.pi / 2.0
        dx, dz = math.sin(a), math.cos(a)
        b.box([x + dx * w * 0.62, y + hh * 0.5, z + dz * w * 0.62], [w * 0.92 if abs(dz) > 0.5 else w * 0.1, hh, w * 0.92 if abs(dx) > 0.5 else w * 0.1],
              CORN if k % 2 else "#5aa83e", collide=solid)
        b.box([x + dx * w * 0.9, y + hh + w * 0.16, z + dz * w * 0.9], [w * 0.62, w * 0.08, w * 0.8], "#7cc04e" if k % 2 else CORN,
              r=[0.5, a, 0.0], collide=False)
        b.box([x + dx * w * 0.71 + dz * w * 0.53, y + hh * 0.34 - 0.06, z + dz * w * 0.71 - dx * w * 0.53], [w * 0.33, hh * 0.68, w * 0.33], CORN_DARK,
              collide=solid)


MAZE_PLAN = (
    # . a way through, # corn, o a clearing; north at the top, twelve units a square
    "##..######",
    "#..#..o..#",
    "..##.###..",
    "#....#..##",
    "##.#...#.#",
    "#..##.##..",
    "#.#...#..#",
    "...##...##",
    "##...#..##",
)


def _farm(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The company farm: a corn maze with cobs like towers standing in it,
    the barn, the yard with the stair down to the kernel galleries, and a cob
    that fell, which is the quick way over the corn."""
    x0, _x1, _z0, z1 = MAZE
    walls: Set[Cell] = set()
    d.bar(rect(x0, x0 + 120.0, z1 - 108.0, z1))
    s.reserve(rect(x0, x0 + 120.0, z1 - 108.0, z1))
    for j, row in enumerate(MAZE_PLAN):
        for i, ch in enumerate(row):
            if ch == "#":
                walls.add((i, j))
            cell = rect(x0 + i * 12.0, x0 + (i + 1) * 12.0, z1 - (j + 1) * 12.0, z1 - j * 12.0)
            if ch != "#":
                slab(b, cell, 0.3, 0.3, "#c89a58" if (i + j) % 2 else "#d4a864")
    # the corn: solid to shoulder height and well over, plumes on top
    for i, j in sorted(walls):
        cx, cz = x0 + (i + 0.5) * 12.0, z1 - (j + 0.5) * 12.0
        h = 9.4 + ((i * 7 + j * 5) % 4) * 0.7
        _wrap(b.box([cx, h / 2.0, cz], [12.0, h, 12.0], CORN, decal="popcorn_corn"))
        for k in range(3):
            b.box([cx - 3.6 + k * 3.6 + rng.uniform(-0.6, 0.6), h + 0.8, cz + rng.uniform(-4.0, 4.0)], [0.7, 1.9, 0.7], STRAW, collide=False)
    # cobs like towers, at the crossings
    for (i, j, h, w) in ((5, 0, 46.0, 9.4), (2, 4, 38.0, 8.6), (8, 3, 52.0, 10.0), (4, 7, 42.0, 9.0), (0, 8, 34.0, 8.0)):
        cx, cz = x0 + (i + 0.5) * 12.0, z1 - (j + 0.5) * 12.0
        _cob(b, cx, cz, 9.0 if (i, j) in walls else 0.3, h, w, rng, 0.36)
    # the one that came down: over the corn from the yard to the clearing
    fx, fz = x0 + 30.0, z1 - 12.0
    y = 11.4
    for k in range(6):
        ww = (6.4, 7.4, 7.8, 7.6, 6.8, 5.6)[k]
        cz = z1 + 3.0 - k * 7.2 - 3.6
        _wrap(b.box([fx, y - ww / 2.0 + 3.9, cz], [ww, ww, 7.2], CORN_YELLOW, decal="popcorn_cob"))
    b.box([fx, y - 0.4, z1 + 4.6], [5.0, 5.0, 3.4], CORN)
    for sx in (-1.0, 1.0):
        b.box([fx + sx * 4.4, y - 0.4, z1 - 2.0], [0.8, 5.4, 9.0], "#5aa83e")
        b.box([fx + sx * 6.0, y + 1.8, z1 + 2.4], [4.6, 0.7, 5.0], CORN, r=[0.3, 0.0, sx * 0.4], collide=False)
    flight(b, "z", z1 + 22.4, z1 + 6.4, fx - 4.0, fx + 4.0, 0.0, y + 1.0, WOOD_LIGHT, fill=0.0, rise=LV)
    s.reserve(rect(fx - 5.0, fx + 5.0, z1, z1 + 24.0))
    d.bar(rect(math.floor((fx - 5.0) / 6.0) * 6.0, math.ceil((fx + 5.0) / 6.0) * 6.0, z1, z1 + 24.0))
    flight(b, "z", z1 - 60.0, z1 - 43.8, fx - 4.0, fx + 4.0, 0.3, y + 1.0, WOOD_LIGHT, fill=0.0, rise=LV)
    wall_sign(b, x0 + 12.6, 6.4, z1 + 1.0, 9.0, 3.0, sign_decal("MAZE  FREE IF LOST", CHERRY, CREAM, 3.0), "z+", CHERRY)
    for dx in (-3.6, 3.6):
        b.box([x0 + 12.6 + dx, 2.4, z1 + 0.9], [0.6, 4.8, 0.6], WOOD_DARK)
    _barn(b, s, d, rng)
    # the yard: the stair down, a tractor, a crib of cobs, bales
    d.bar(rect(150.0, 186.0, -132.0, -114.0))
    _stairhead(b, S_CORN, "x+", "KERNEL GALLERIES", rng, colour=CORN, ink=CREAM)
    _tractor(b, 176.0, -100.0, 0.0)
    crib = rect(138.0, 156.0, -104.0, -92.0)
    d.bar(rect(138.0, 156.0, -108.0, -90.0))
    slab(b, crib, 1.0, 1.0, WOOD_DARK)
    for k in range(4):
        for z in (crib[2] + 0.4, crib[3] - 0.4):
            b.box([crib[0] + 9.0, 2.2 + k * 1.7, z], [18.0, 0.8, 0.6], WOOD_LIGHT)
        for x in (crib[0] + 0.4, crib[1] - 0.4):
            b.box([x, 2.2 + k * 1.7, -98.0], [0.6, 0.8, 10.8], WOOD_LIGHT)
    _wrap(b.box([147.0, 4.4, -98.0], [16.4, 6.8, 10.4], CORN_YELLOW, decal="popcorn_cob"))
    slab(b, rect(crib[0] - 1.0, crib[1] + 1.0, crib[2] - 1.0, crib[3] + 1.0), 9.8, 0.8, CHERRY)
    slab(b, rect(crib[0] + 1.0, crib[1] - 1.0, crib[2] + 2.0, crib[3] - 2.0), 11.0, 1.2, CHERRY_DARK)
    for (x, z, along, n) in ((190.0, -142.0, "x", 3), (266.0, -112.0, "z", 3), (134.0, -138.0, "x", 2)):
        for k in range(n):
            u = (k - (n - 1) / 2.0) * 5.4
            b.box([x + (u if along == "x" else 0.0), 1.4, z + (0.0 if along == "x" else u)], [5.2, 2.8, 3.6] if along == "x" else [3.6, 2.8, 5.2],
                  STRAW, studs=True)
        b.box([x, 4.2, z], [5.2, 2.8, 3.6] if along == "x" else [3.6, 2.8, 5.2], "#ecc868", studs=True)
    d.clear(rect(126.0, 276.0, -150.0, -84.0))
    barrel_spot(b, 190.0, 0.0, -94.0)
    barrel_spot(b, x0 + 78.0, 0.3, z1 - 18.0)
    _mark(b, x0 + 62.0, z1 - 54.0, "the corn maze", "er", 0.3)
    _mark(b, fx, z1 - 14.0, "the fallen cob", "cp", y + 3.9)
    _mark(b, x0 + 78.0, z1 - 42.0, "the giant cobs", "e", 0.3)


def _barn(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The barn: big doors at both ends, stalls, a loft you go up to by a
    stair and fight from through the hay door."""
    x0, x1, z0, z1 = BARN
    s.reserve(BARN)
    d.bar(BARN)
    body = "#c8352a"
    doors = {"x-": [(-117.0, -105.0, 11.4)], "x+": [(-117.0, -105.0, 11.4)], "z+": [(222.0, 232.0, 9.4)]}
    _storey(b, BARN, 0.0, 13.6, body, doors, {"z-": [(206.0, 214.0, 4.0, 8.6), (240.0, 248.0, 4.0, 8.6)]}, CREAM)
    _storey(b, BARN, 13.6, 24.0, body, {"x-": [(-116.0, -106.0, 22.6)]}, {"x+": [(-115.0, -107.0, 16.6, 21.6)]}, CREAM)
    inner = _inside(BARN)
    _floor(b, inner, F0, F0, "#d8b070")
    _sills(b, BARN, doors, F0, "#d8b070")
    loft = 13.6
    void = rect(218.0, 240.0, -128.0, -98.0)
    stair = rect(238.0, 254.0, -98.0, -92.0)
    _floor(b, inner, loft, 0.8, WOOD_LIGHT, [rect(218.0, 238.0, -128.0, -98.0), rect(236.0, 256.0, -98.8, -92.0)])
    flight(b, "x", 256.0, 236.0, -98.8, -92.0, F0, loft, WOOD, fill=F0, rise=LV)
    _rail(b, "x", -99.1, 236.0, 256.0, loft, CREAM)
    for (axis, at, lo, hi) in (("z", 217.7, -128.0, -98.0), ("z", 238.3, -128.0, -99.4), ("x", -97.7, 218.0, 235.6)):
        _rail(b, axis, at, lo, hi, loft, CREAM)
    # the gambrel, in steps, a cap of popcorn on the west end of it
    y = 24.0
    slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), y + 1.0, 1.0, "#5a4a52")
    for k, i in enumerate((1.0, 3.0, 5.2, 9.0, 13.0, 17.0)):
        rise = 2.4 if k < 3 else 1.5
        base = y + 1.0 + (2.4 * k if k < 3 else 7.2 + 1.5 * (k - 3))
        slab(b, rect(x0 - 1.0, x1 + 1.0, z0 + i, z1 - i), base + rise, rise, "#6a5862" if k % 2 else "#5a4a52")
    for side in ("x-", "x+"):                             # white boards across the doors
        at = x0 if side == "x-" else x1
        for yy in (12.9, 23.4):
            _on(b, side, at, -111.0, yy, 40.0, 0.8, 0.4, WHITE)
        for u in (-131.4, -118.8, -103.2, -90.6):
            _on(b, side, at, u, 6.8, 1.0, 11.0, 0.34, WHITE)
    _on(b, "x-", x0, -111.0, 27.4, 6.0, 0.6, 5.0, WOOD_DARK)
    b.box([x0 - 4.4, 26.6, -111.0], [0.6, 1.4, 0.6], STEEL_DARK, material="metal", collide=False)
    b.cyl([230.0, 40.0, -111.0], [0.5, 6.0, 0.5], STEEL_DARK, material="metal")
    # stalls, hay, a cart
    for k in range(3):
        xx = 202.0 + k * 0.0
        b.box([206.0, F0 + 2.2, -127.0 + k * 7.0], [9.0, 4.4, 0.6], WOOD)
    for (x, z, yy) in ((204.0, -96.0, F0), (209.4, -95.6, F0), (206.6, -95.8, F0 + 2.8), (246.0, -126.0, F0), (251.4, -125.6, F0),
                       (204.0, -124.0, loft), (209.0, -125.0, loft), (206.4, -124.4, loft + 2.8), (250.0, -122.0, loft), (250.4, -116.4, loft)):
        b.box([x, yy + 1.4, z], [5.0, 2.8, 3.6], STRAW, studs=True)
    b.box([228.0, F0 + 2.0, -122.0], [9.0, 1.0, 5.0], TEAL)
    _wrap(b.box([228.0, F0 + 3.4, -122.0], [8.0, 1.8, 4.2], GOLD, decal="popcorn_kernels1"))
    for dx in (-2.6, 2.6):
        for dz in (-2.8, 2.8):
            b.cyl([228.0 + dx, F0 + 1.4, -122.0 + dz], [2.8, 0.5, 2.8], WOOD_DARK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    strip_light(b, 208.0, -111.0, loft - 0.8, 30.0, "z", WARM)
    strip_light(b, 228.0, -112.0, 24.0, 28.0, "z", WARM)
    strip_light(b, 248.0, -112.0, loft - 0.8, 22.0, "z", WARM)
    supply_med(b, 252.0, loft, -104.0, "x-")
    _mark(b, 228.0, -106.0, "the barn", "she", F0)
    _mark(b, 208.0, -111.0, "the hayloft", "sp", loft)


def _tractor(b: Area, x: float, z: float, y: float) -> None:
    b.box([x - 2.4, y + 3.4, z], [7.0, 2.6, 3.2], CORN, material="metal")
    b.box([x + 2.6, y + 3.0, z], [4.0, 2.2, 4.6], CORN_DARK, material="metal")
    b.box([x + 3.0, y + 4.9, z], [2.0, 1.6, 2.4], BUTTER)
    b.box([x + 4.2, y + 6.2, z], [0.5, 2.0, 2.4], BUTTER)
    b.box([x - 5.2, y + 5.6, z], [0.7, 2.6, 0.7], STEEL_DARK, material="metal")
    b.box([x + 0.4, y + 5.4, z], [0.4, 1.6, 0.4], INK, collide=False)
    b.box([x + 3.0, y + 2.4, z], [4.6, 4.8, 8.0], CORN, alpha=0.0)
    for sz in (-1.0, 1.0):
        b.cyl([x + 3.0, y + 2.6, z + sz * 3.4], [5.2, 1.5, 5.2], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([x + 3.0, y + 2.6, z + sz * 4.2], [2.6, 0.2, 2.6], BUTTER, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cyl([x - 4.4, y + 1.4, z + sz * 2.2], [2.8, 0.9, 2.8], INK, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
        b.box([x - 4.4, y + 1.4, z + sz * 2.2], [2.2, 2.4, 0.9], INK)


# ================================================================ orchard
def _orchard(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The toffee-apple orchard on its terraces, and the dipping house, where
    the apples get their sticks."""
    d.heap(rect(126.0, 276.0, -84.0, 6.0), lambda x, z: 1.2 + _roll(x, z, 7.0) * 2.0 + max(0.0, (x - 216.0) / 22.0), stuff="grass")
    path = (rect(138.0, 150.0, -84.0, 12.0), rect(150.0, 210.0, -48.0, -36.0), rect(204.0, 264.0, -66.0, -60.0))
    for r in path:
        d.clear(r)
    for r in (rect(141.0, 148.0, -84.0, 11.0), rect(148.0, 210.0, -45.0, -39.0)):
        s.lay(r, 0.3, "#d8b070", studs=True)
    d.bar(CIDER)
    s.reserve(CIDER)
    y = 0.0
    x0, x1, z0, z1 = CIDER
    body = "#f2a03a"
    doors = {"x-": [(-47.0, -37.0, 9.4)], "z-": [(228.0, 238.0, 9.4)], "x+": [(-47.0, -39.0, 9.4)]}
    d.clear(rect(258.0, 270.0, -54.0, -30.0))
    _storey(b, CIDER, y, 12.4, body, doors, {"x-": [(-57.0, -51.0, 3.6, 8.6), (-33.0, -27.0, 3.6, 8.6)], "z+": [(218.0, 228.0, 5.0, 9.4), (240.0, 250.0, 5.0, 9.4)],
                                         "z-": [(214.0, 222.0, 3.6, 8.6), (244.0, 252.0, 3.6, 8.6)]}, CREAM, box="#ff5a4a")
    inner = _inside(CIDER)
    _tiles(b, inner, F0, "popcorn_tile", 11.0)
    _sills(b, CIDER, doors, F0, CREAM)
    _floor(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0, z1 + 1.0), 13.6, 1.2, "#7a3a2a")
    for k in range(5):
        i = k * 3.4
        slab(b, rect(x0 - 1.0, x1 + 1.0, z0 - 1.0 + i, z1 + 1.0 - i), 15.0 + k * 1.4, 1.4, "#8a4a30" if k % 2 else "#a85a38")
    # the vat of toffee in the middle, the rail the apples ride on (a rig)
    b.cyl([236.0, F0 + 2.2, -42.0], [11.0, 4.4, 11.0], COPPER, material="metal")
    b.cyl([236.0, F0 + 4.6, -42.0], [11.8, 0.6, 11.8], COPPER_DARK, material="metal")
    b.cyl([236.0, F0 + 4.95, -42.0], [10.0, 0.2, 10.0], "#a8281e", material="glass", alpha=0.95, collide=False)
    for (x, z) in ((222.0, -42.0), (250.0, -42.0)):
        b.box([x, 6.0, z], [0.9, 11.2, 0.9], STEEL_DARK, material="metal")
    b.box([218.0, F0 + 1.5, -28.6], [12.0, 3.0, 3.6], WOOD_LIGHT)
    b.box([252.6, F0 + 1.5, -29.0], [6.0, 3.0, 4.0], WOOD_LIGHT)
    for k in range(5):
        _toffee_apple(b, 213.6 + k * 2.2, F0 + 3.0, -28.6, 0.9)
    for (x, z) in ((214.6, -56.0), (252.0, -56.0), (254.0, -52.6)):
        b.cyl([x, F0 + 2.0, z], [3.4, 4.0, 3.4], WOOD_LIGHT)
        b.box([x, F0 + 4.2, z], [2.6, 0.5, 2.6], CHERRY)
    strip_light(b, 234.0, -50.0, 12.4, 36.0, "x", WARM)
    strip_light(b, 234.0, -34.0, 12.4, 36.0, "x", WARM)
    supply_ammo(b, 246.0, F0, -57.0, "z+")
    _toffee_apple(b, x0 - 6.0, 0.0, -30.0, 4.4)
    wall_sign(b, x0 - 0.4, 11.0, -42.0, 16.0, 1.8, sign_decal("TOFFEE APPLES", CHERRY, CREAM, 8.8), "x-", CHERRY)
    _mark(b, 234.0, -52.0, "the dipping house", "sep", F0)
    _mark(b, 178.0, -42.0, "the orchard", "he", 0.0)


def _toffee_apple(b: Area, x: float, y: float, z: float, s: float) -> None:
    """On its stick, head down, as they are set to cool."""
    red = "#d8201c"
    b.box([x, y + s * 0.9, z], [s * 1.7, s * 1.8, s * 1.7], red, material="glass", alpha=0.96)
    b.box([x, y + s * 0.9, z], [s * 1.98, s * 1.3, s * 1.2], red, material="metal")
    b.box([x, y + s * 0.9, z], [s * 1.2, s * 1.16, s * 1.98], red, material="metal")
    b.box([x, y + s * 2.6, z], [s * 0.24, s * 1.8, s * 0.24], WOOD_LIGHT)
    b.box([x, y + s * 0.05, z], [s * 2.2, s * 0.12, s * 2.2], "#e8a03a")


def _orchard_trees(b: Area, d: Drifts, rng: random.Random) -> None:
    """After the ground has settled: a tree at every other step, a dozen
    apples the size of footballs on each, some already down."""
    n = 0
    for i in range(6):
        for j in range(5):
            x, z = 159.0 + i * 20.0 + (6.0 if j % 2 else 0.0), -75.0 + j * 18.0
            if x > 268.0 or CIDER[0] - 10.0 < x < CIDER[1] + 12.0 and CIDER[2] - 8.0 < z < CIDER[3] + 8.0:
                continue
            if -51.0 < z < -33.0:
                continue
            y = d.top(x, z)
            h = 8.6 + (n % 3) * 0.6
            b.box([x, y + h / 2.0, z], [1.7, h, 1.7], WOOD)
            leaf = ("#4f9a36", "#5fae40", "#3f8a3a")[n % 3]
            b.box([x, y + h + 1.6, z], [9.4, 3.6, 8.6], leaf)
            b.box([x + 0.6, y + h + 4.4, z - 0.4], [6.8, 2.6, 6.4], _shade(leaf, 0.1))
            b.box([x - 0.4, y + h + 6.2, z + 0.4], [3.4, 1.6, 3.6], _shade(leaf, 0.18))
            for k in range(5):
                a = TAU * k / 5.0 + n
                ax, az = x + math.cos(a) * 4.0, z + math.sin(a) * 3.7
                b.box([ax, y + h - 0.6 - (k % 2) * 0.4, az], [1.5, 1.5, 1.5], "#d8201c", material="metal", collide=False)
            n += 1


# ========================================================= mill and lake
def _mill(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The caramel mill.  It boiled over the year it opened and nobody has
    ever moved what set: a whole hillside of it in steps, down to a lake of
    toffee with things stuck in it.  The mill stands at the top, joined to the
    works by a footbridge."""
    top = 10                                          # levels: 16.0
    d.heap(rect(120.0, 276.0, 108.0, 276.0),
           lambda x, z: min(10.0, 10.0 - max(0.0, 168.0 - x) / 5.6 - max(0.0, 186.0 - z) / 6.4 + _roll(x, z, 9.0) * 0.6), stuff="caramel")
    d.flat(rect(162.0, 258.0, 186.0, 258.0), top, "caramel")
    d.bar(MILL, top)
    s.reserve(MILL)
    x0, x1, z0, z1 = MILL
    y = top * LV                                      # the ground it stands on
    f = CAT
    slab(b, MILL, y, y, CARAMEL_DARK)
    body, trim = "#b8602a", CREAM
    doors = {"x-": [(207.0, 217.0, f + 9.0)], "z-": [(204.0, 216.0, f + 9.0)], "x+": [(214.0, 224.0, f + 9.0)]}
    _storey(b, MILL, y, y + 14.0, body, doors,
            {"z-": [(184.0, 194.0, f + 3.0, f + 9.0), (226.0, 236.0, f + 3.0, f + 9.0)], "x-": [(196.0, 203.0, f + 3.0, f + 9.0), (226.0, 236.0, f + 3.0, f + 9.0)],
             "z+": [(184.0, 194.0, f + 3.0, f + 9.0), (204.0, 216.0, f + 3.0, f + 9.0), (226.0, 236.0, f + 3.0, f + 9.0)]}, trim, arch=True)
    _band(b, MILL, y, y + 1.4, 0.4, CARAMEL_DARK, [("x-", 205.8, 218.2), ("z-", 202.8, 217.2), ("x+", 212.8, 225.2)])
    _band(b, MILL, y + 13.0, y + 14.2, 0.9, GOLD)
    inner = _inside(MILL)
    _tiles(b, inner, f, "popcorn_tile", 12.0, thick=0.4)
    for side, spans in doors.items():
        for a, c, _h in spans:
            r = {"z-": rect(a, c, z0, z0 + 2.0), "x+": rect(x1 - 2.0, x1, a, c), "x-": rect(x0, x0 + 2.0, a, c)}[side]
            slab(b, r, f, 0.4, CREAM)
    _floor(b, MILL, y + 15.2, 1.2, "#7a4a2a")
    _parapet(b, MILL, y + 15.2, 2.4, body, None, trim)
    # a great whisk over the roof (it turns, so it is a rig); its housing
    b.box([210.0, y + 19.0, 222.0], [18.0, 7.6, 18.0], CHERRY)
    _band(b, rect(201.0, 219.0, 213.0, 231.0), y + 22.0, y + 23.2, 0.9, GOLD)
    for k in range(4):
        slab(b, rect(200.0 + k * 2.2, 220.0 - k * 2.2, 212.0 + k * 2.2, 232.0 - k * 2.2), y + 24.2 + k * 1.2, 1.2, CREAM if k % 2 else CHERRY)
    b.cyl([210.0, y + 30.4, 222.0], [2.4, 4.4, 2.4], STEEL, material="metal")
    # inside: two pans on their fires, the marble, the taffy hooks (a rig)
    for x in (188.0, 232.0):
        b.box([x, f + 1.6, 238.0], [14.0, 3.2, 14.0], "#a83e2a")
        b.box([x, f + 1.4, 230.8], [5.0, 2.2, 0.44], "#ff9a2e", material="neon")
        b.cyl([x, f + 5.0, 238.0], [13.0, 3.8, 13.0], COPPER, material="metal")
        b.cyl([x, f + 7.1, 238.0], [13.8, 0.6, 13.8], COPPER_HI, material="metal")
        b.cyl([x, f + 7.3, 238.0], [11.8, 0.4, 11.8], CARAMEL_HI, material="glass", alpha=0.96)
        b.cyl([x, (f + 9.0 + y + 14.0) / 2.0 + 1.0, 238.0], [7.0, y + 14.0 - f - 10.0, 7.0], COPPER_DARK, material="metal")
    b.box([188.0, f + 1.5, 204.0], [16.0, 3.0, 8.0], WHITE)
    b.box([188.0, f + 3.2, 204.0], [17.0, 0.4, 9.0], "#e8ecf2")
    for k in range(4):
        b.box([182.4 + k * 3.8, f + 3.75, 204.0], [3.0, 0.7, 6.0], (CARAMEL, CARAMEL_HI, "#ff9ab8", CARAMEL)[k])
    b.box([232.0, f + 3.0, 203.0], [3.0, 6.0, 6.0], TEAL, material="metal")
    b.box([232.0, f + 6.4, 203.0], [3.6, 0.8, 6.6], GOLD, material="metal")
    for (x, z, q) in ((179.4, 246.6, 3.6), (241.6, 197.4, 3.6), (241.0, 201.4, 3.0)):
        _carton(b, x, z, f, q)
    for z in (204.0, 222.0, 244.0):
        strip_light(b, 210.0, z, y + 14.0, 50.0, "x", WARM, 2.0)
    supply_ammo(b, 178.6, f, 222.0, "x+")
    barrel_spot(b, 262.0, y - LV, 214.0)
    barrel_spot(b, 168.0, y, 240.0)
    _toffee_bridge(b, d)
    _toffee_lake(b, s, d, rng)
    _mark(b, 210.0, 214.0, "the caramel mill", "she", f)
    _mark(b, 210.0, 180.0, "the caramel steps", "er", y - LV)


def _toffee_bridge(b: Area, d: Drifts) -> None:
    """The footbridge from the butter room to the mill: slabs of toffee on
    piers of the same, up in the middle, a liquorice rail."""
    x0, x1 = BUTTERY[1], MILL[0]
    c0, c1 = CATWALK
    n = 12
    for k in range(n):
        a, c = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        lift = (0.0, 0.8, 1.6, 2.4, 2.8, 3.0, 3.0, 2.8, 2.4, 1.6, 0.8, 0.0)[k]
        slab(b, rect(a, c, c0, c1), CAT + lift, 1.6, CARAMEL_HI if k % 2 else CARAMEL, studs=True)
        for z in (c0 + 0.4, c1 - 0.4):
            b.box([(a + c) / 2.0, CAT + lift + 1.7, z], [0.8, 3.4, 0.8], "#2a1a2a")
            b.box([(a + c) / 2.0, CAT + lift + 3.3, z], [c - a, 0.6, 0.9], "#3a2030")
    for x in (111.0, 132.0, 153.0):
        for z in (c0 + 1.2, c1 - 1.2):
            b.box([x, (CAT + 0.9) / 2.0, z], [2.4, CAT + 0.9, 1.8], CARAMEL_DARK)
        b.box([x, 9.0, (c0 + c1) / 2.0], [1.4, 1.4, c1 - c0 - 2.0], CARAMEL_DARK)
    _mark(b, 132.0, 212.0, "the toffee bridge", "p", CAT + 3.0)


def _toffee_lake(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """Set hard enough to run on.  A rowing boat, a signpost, the end of a
    piano; a pair of boots with nobody in them."""
    lake = rect(96.0, 270.0, 36.0, 132.0)
    pools = [rect(114.0, 246.0, 54.0, 114.0), rect(126.0, 258.0, 42.0, 54.0), rect(102.0, 114.0, 66.0, 108.0), rect(150.0, 234.0, 114.0, 126.0)]
    d.heap(lake, lambda x, z: 0.0)
    for r in pools:
        d.clear(r)
    laid: List[Rect] = []
    for k, r in enumerate(pools):
        for q in carve(r, laid):
            slab(b, q, 0.5, 0.5, CARAMEL_HI, material="metal")
        laid.append(r)
        s.reserve(r)
    # skins on it, a tone up, where it set in folds
    for (x, z, w, q) in ((140.0, 74.0, 26.0, 8.0), (176.0, 92.0, 34.0, 9.0), (210.0, 70.0, 26.0, 7.0), (160.0, 60.0, 18.0, 6.0), (222.0, 100.0, 22.0, 8.0),
                         (190.0, 120.0, 40.0, 5.0)):
        b.box([x, 0.56, z], [w, 0.14, q], "#f2b860", material="metal", collide=False)
        b.box([x + 1.4, 0.68, z + 0.4], [w * 0.62, 0.12, q * 0.5], "#f8cc80", material="metal", collide=False)
    # the boat, down at the stern
    bx, bz = 168.0, 78.0
    b.box([bx, 1.3, bz], [12.0, 1.4, 5.0], SKYBLUE)
    for sz in (-2.4, 2.4):
        b.box([bx, 2.5, bz + sz], [12.6, 1.2, 0.5], CREAM)
    b.box([bx - 6.4, 2.4, bz], [1.2, 2.0, 3.6], SKYBLUE)
    b.box([bx + 1.6, 2.3, bz], [1.4, 0.4, 4.6], WOOD_LIGHT)
    b.box([bx + 3.0, 3.2, bz + 3.6], [0.4, 0.4, 7.0], WOOD_LIGHT, r=[0.24, 0.0, 0.0], collide=False)
    # the piano
    b.box([206.0, 2.4, 88.0], [8.0, 3.8, 3.4], INK, material="metal")
    b.box([206.0, 1.9, 85.8], [7.4, 0.5, 1.4], WHITE)
    b.box([206.0, 4.6, 88.4], [8.4, 0.5, 2.8], INK, material="metal")
    # the boots, side by side, and the notice they walked past
    for dx in (-0.9, 0.9):
        b.box([150.0 + dx, 1.3, 98.0], [1.1, 1.6, 1.2], "#6a3a1a")
        b.box([150.0 + dx, 0.85, 97.4], [1.1, 0.7, 2.0], "#6a3a1a")
        b.box([150.0 + dx, 2.15, 98.0], [1.3, 0.3, 1.4], "#8a5a2a")
    b.box([145.0, 2.6, 104.0], [0.5, 4.2, 0.5], WOOD_DARK)
    wall_sign(b, 145.0, 5.6, 103.6, 7.0, 2.4, sign_decal("KEEP MOVING", CREAM, CHERRY, 2.9), "z-", CREAM)
    # sugar rocks round the shore and lolly trees
    for (x, z, q, c) in ((104.0, 58.0, 4.0, "#ffd0e0"), (120.0, 46.0, 3.4, WHITE), (252.0, 60.0, 4.6, "#ffd0e0"), (238.0, 120.0, 4.0, WHITE),
                         (108.0, 118.0, 3.6, "#d8f0ff")):
        b.box([x, q * 0.4, z], [q, q * 0.8, q * 0.9], c, material="glass", alpha=0.92)
        b.box([x + q * 0.5, q * 0.24, z + q * 0.4], [q * 0.6, q * 0.48, q * 0.6], c, material="glass", alpha=0.92)
    barrel_spot(b, 196.0, 0.5, 104.0)
    _mark(b, 180.0, 82.0, "Toffee Lake", "her", 0.5)


# =========================================================== edge of the world
def _country(x: float, z: float) -> str:
    """What the land is made of out this way."""
    if x > 108.0 and z > 24.0:
        return "caramel"
    if x > 108.0 and z > -300.0:
        return "corn"
    if x < -108.0 and z < -84.0:
        return "salt"
    return "pop"


def _rim(d: Drifts) -> None:
    """The ground climbs a little to the foot of the hills all the way round,
    so nobody walks up to a flat wall."""
    def up(x: float, z: float) -> float:
        edge = 280.0 - max(abs(x), abs(z))
        return 4.4 - edge / 6.5 + _roll(x, z, 4.0) * 1.2
    for r, stuff in ((rect(-276.0, -108.0, -276.0, -84.0), "salt"), (rect(-276.0, -240.0, -84.0, 12.0), "grass"),
                     (rect(-276.0, -240.0, 78.0, 276.0), "alp"), (rect(-240.0, 120.0, 246.0, 276.0), "alp"),
                     (rect(240.0, 276.0, -276.0, 6.0), "grass"), (rect(108.0, 276.0, -276.0, -246.0), "grass"),
                     (rect(246.0, 276.0, 30.0, 276.0), "caramel")):
        d.heap(r, up, stuff=stuff)
    # lawn between the places: never quite flat
    for r in (rect(-126.0, -96.0, 36.0, 108.0), rect(-168.0, -126.0, -102.0, 12.0), rect(-276.0, -96.0, 78.0, 126.0),
              rect(84.0, 126.0, 30.0, 108.0), rect(108.0, 138.0, -276.0, 6.0)):
        d.heap(r, lambda x, z: 0.7 + _roll(x, z, 8.0) * 1.7, stuff="grass")


def _edge(b: Area, rng: random.Random) -> None:
    """The hills the town sits among: popcorn alps to the north and west,
    caramel cliffs over the mill, corn for ever to the south-east and the
    salt range in the south-west.  All of it out of reach."""
    h, t = b.half, b.margin
    look = {
        "pop": ((PUFFS[0], PUFFS[1], PUFFS[2], POP), "popcorn_drift0"),
        "caramel": ((CARAMEL, CARAMEL_HI, CARAMEL_DARK, "#dc9440"), ""),
        "corn": ((CORN, "#5aa83e", CORN_DARK, "#6ab84a"), "popcorn_corn"),
        "salt": ((SALT, "#e8eef8", SALT_PINK, "#ffffff"), "popcorn_salt"),
    }
    # the cliff at the end of the playground: solid, in stretches that stand
    # forward and back, none of them the same height as the next
    for side in range(4):
        n = 24
        w = 2.0 * (h + (t if side < 2 else 0.0)) / n
        for k in range(n):
            u = -w * n / 2.0 + w * (k + 0.5)
            out = 1.0 if side in (0, 2) else -1.0
            fore = 1.2 + 4.6 * (0.5 + 0.5 * math.sin(k * 2.4 + side)) * (1.0 if 0 < k < n - 1 else 0.0)
            top = 23.0 + 7.0 * (0.5 + 0.5 * math.sin(k * 1.7 + side * 2.0)) + 0.13 * side
            x, z = {0: (u, out * h), 1: (u, out * h), 2: (out * h, u), 3: (out * h, u)}[side]
            colours, deco = look[_country(x, z)]
            q = t + fore
            mid = out * (h - fore + q / 2.0)
            q += 0.6                                      # (past the end of the ground, so no two faces meet)
            mid += out * 0.3
            sink = 7.0 + side * 0.4
            part = b.box([x, (top - sink) / 2.0, mid] if side < 2 else [mid, (top - sink) / 2.0, z],
                         [w, top + sink, q] if side < 2 else [q, top + sink, w], colours[(k + side) % 4])
            if deco:
                part["dec"], part["dw"] = deco, 1

    def lump(x: float, z: float, w: float, top: float, q: float, kind: str, k: int) -> None:
        colours, deco = look[kind]
        sink = rng.uniform(9.0, 15.0)
        part = b.box([x, (top - sink) / 2.0, z], [w, top + sink, q], colours[k % 4], collide=False)
        if deco:
            part["dec"] = deco
            part["dw"] = 1
    for side in range(4):
        for ring, (dist, lo, hi, step) in ((1, (h + 22.0, 34.0, 52.0, 38.0)), (2, (h + 62.0, 56.0, 92.0, 56.0))):
            n = int((2 * h + dist - h + 60.0) // step) + 1
            for k in range(n):
                u = -(n - 1) * step / 2.0 + k * step + rng.uniform(-3.0, 3.0)
                far = dist + rng.uniform(0.0, 3.0)
                x, z = {0: (u, far), 1: (u, -far), 2: (far, u), 3: (-far, u)}[side]
                if max(abs(x), abs(z)) > far + 30.0:
                    continue
                kind = _country(x, z)
                top = rng.uniform(lo, hi) * {"pop": 1.0, "caramel": 1.05, "corn": 0.62, "salt": 0.9}[kind]
                deep = (0.0, 36.0, 46.0)[ring] + rng.uniform(0.0, 4.0)
                wide = step + rng.uniform(1.0, 6.0)
                out = 1.0 if side in (0, 2) else -1.0
                if side < 2:
                    lump(x, z + out * deep / 2.0, wide, top, deep, kind, k + ring)
                else:
                    lump(x + out * deep / 2.0, z, deep, top + 0.37, wide, kind, k + ring)
                # a second lobe on it
                f = rng.uniform(0.5, 0.72)
                dx, dz = (rng.uniform(-6.0, 6.0), out * deep * 0.6) if side < 2 else (out * deep * 0.6, rng.uniform(-6.0, 6.0))
                lump(x + dx, z + dz, (wide if side < 2 else deep) * f, top * 1.24 + 0.2, (deep if side < 2 else wide) * f, kind, k + ring + 1)
    # cobs on the southern skyline, a second works chimney in the haze
    for (x, z, hh, w) in ((180.0, -330.0, 86.0, 17.0), (252.0, -340.0, 104.0, 20.0), (334.0, -250.0, 92.0, 18.0), (330.0, -140.0, 74.0, 15.0),
                          (338.0, -40.0, 88.0, 18.0), (112.0, -336.0, 70.0, 14.0)):
        _cob(b, x, z, 8.0, hh, w, rng, 0.4, solid=False)


# ================================================================ spawns
def _spawns(b: Area, d: Drifts) -> None:
    """Where they come from: out of the hills on every side, up out of the
    popcorn, from the corn, the salt, the burst silo and the galleries."""
    for (x, z) in (
            # the south gate and the gardens behind the crescent
            (-4.0, -272.0), (4.0, -260.0), (-114.0, -225.0), (114.0, -225.0), (-84.0, -264.0), (84.0, -264.0),
            # the fields
            (268.0, -266.0), (190.0, -268.0), (130.0, -266.0), (268.0, -200.0), (132.0, -150.0), (270.0, -140.0),
            # the orchard
            (270.0, -72.0), (270.0, 0.0), (200.0, -6.0),
            # toffee and caramel
            (266.0, 50.0), (266.0, 100.0), (240.0, 40.0), (268.0, 170.0), (268.0, 266.0), (190.0, 268.0), (128.0, 262.0),
            # behind the works, the mountain's far side
            (80.0, 271.0), (20.0, 271.0), (-60.0, 271.0), (-118.0, 268.0), (-140.0, 150.0),
            # the silos, the west
            (-268.0, 262.0), (-206.0, 266.0), (-268.0, 150.0), (-228.0, 184.0), (-268.0, 92.0), (-132.0, 96.0),
            (-268.0, -2.0), (-268.0, -84.0),
            # the salt
            (-268.0, -200.0), (-262.0, -262.0), (-200.0, -266.0), (-134.0, -266.0), (-114.0, -190.0)):
        b.zombie_spawn(x, z, "", y=b.surface(x, z, d.top(x, z) + 1.0))
    for (x, z) in ((-156.0, -144.0), (-200.0, 137.0), (132.0, -120.0)):
        b.zombie_spawn(x, z, "", y=UY)
    for (x, z) in ((MAZE[0] + 66.0, MAZE[3] - 54.0), (MAZE[0] + 102.0, MAZE[3] - 90.0)):
        b.zombie_spawn(x, z, "", y=0.3)
    b.zombie_spawn(-186.0, -24.0, "", y=-LV * 3.0)


def _cameras(b: Area) -> None:
    b.camera(-96.0, 40.0, -16.0, 6.0, 34.0, 150.0)
    b.camera(0.0, 15.4, 10.0, 0.0, 11.0, -100.0)
    b.camera(-4.0, 21.8, 209.0, -40.0, 17.0, 236.0)
    b.camera(150.0, 30.0, 60.0, 40.0, 26.0, 190.0)
    b.camera(-150.0, 54.0, 200.0, 20.0, 30.0, 140.0)


# ================================================================== rigs
def _rigs(b: Area, d: Drifts) -> None:
    """Everything that moves (static/js/worlds/last_light/popcorn.js)."""
    cx, cz, cy = COLONEL
    b.rig("popcorn_colonel", cx, cy, cz)
    # the works
    chute = WF + 6.0 + 1.9
    b.rig("popcorn_kettles", KETTLES[1], 24.4, KETTLE_Z, points=[[x, 24.4, KETTLE_Z] for x in KETTLES], chute=chute, fire=WF + 0.6,
          z0=217.6, z1=221.5)
    b.rig("popcorn_belts", -30.0, WF + 2.6, 210.0, runs=[[6.0, 219.0, -40.0, 219.0], [-66.0, 219.0, -40.0, 219.0], [-40.0, 217.0, -40.0, 158.0]],
          speed=4.0, gap=1.9)
    b.rig("popcorn_belts", -34.0, WF + 3.0, 155.0, runs=[[-43.0, 155.0, -30.0, 155.0]], load="box", speed=2.0, gap=3.4)
    for k, y in enumerate((45.8, 44.2, 42.6)):
        b.rig("popcorn_belts", -137.0 + k * 18.667, y, 237.8, load="corn", speed=6.0, gap=1.3,
              runs=[[-146.0 + k * 18.667, 237.8, -127.333 + k * 18.667, 237.8]])
    b.rig("popcorn_geyser", -74.0, 26.4, 148.0, every=31.0, up=44.0, r=26.0)
    b.rig("popcorn_geyser", BLOWN[0], WF + 9.4, BLOWN[1] + 3.0, every=17.0, up=15.0, r=9.0)
    b.rig("popcorn_bags", -34.0, CAT + 4.0, 141.0, points=[[-42.0 + k * 5.4, CAT + 4.0, 140.8] for k in range(4)])
    b.rig("popcorn_whistles", 45.0, WR + 7.0, 160.0, points=[[42.0 + k * 3.0, WR + 7.0 + k * 0.6, 160.0] for k in range(3)])
    b.rig("popcorn_stacks", KETTLES[1], 62.4, 247.4, points=[[x, 62.4, 247.4] for x in KETTLES])
    b.rig("popcorn_butterfall", 57.0, 33.8, 240.6, w=31.0, foot=TERRACE - 0.1)
    b.rig("popcorn_churns", CHURNS[1], WF + 7.2, 187.4, points=[[x, WF + 7.2, 187.4] for x in CHURNS])
    b.rig("popcorn_balloon", 82.0, HR + 2.4, 192.0, h=62.0)
    # the cannon and its ground
    b.rig("popcorn_cannon", 0.0, 14.8, 96.0, muzzle_p=(0.0, 26.6, 79.4), burst_p=(0.0, 112.0, 6.0))
    b.rig("popcorn_flags", 0.0, 26.0, 68.0, points=[[x, 26.0, z] for x in (-54.0, 54.0) for z in (44.0, 92.0)])
    b.rig("popcorn_flags", 0.0, 59.0, -99.0, w=7.0, h=4.0, points=[[87.0, 58.8, -99.0]])
    b.rig("popcorn_bulbs", 0.0, 25.2, 44.0, runs=[[-54.0, 44.0, 54.0, 44.0], [-54.0, 44.0, -54.0, 92.0], [54.0, 44.0, 54.0, 92.0]], sag=4.0)
    b.rig("popcorn_gulls", 0.0, 78.0, 70.0, mode="soar", r=84.0, n=8)
    b.rig("popcorn_gulls", 0.0, 0.5, 52.0, area=[-50.0, 50.0, 46.0, 64.0], n=9, seed=3)
    b.rig("popcorn_gulls", -190.0, -LV * 3.0, -42.0, area=[-180.0, -150.0, -62.0, -24.0], n=6, seed=8)
    b.rig("popcorn_gulls", -60.0, ROOF, -26.0, area=[-90.0, -30.0, -48.0, -2.0], n=5, seed=5)
    b.rig("popcorn_engine", 118.0, LV + 17.4, 21.0, cyl_p=(115.0, LV + 2.6, 21.0))
    b.rig("popcorn_crossing", 0.0, 7.6, 21.0, points=[[-26.0, 7.6, 32.0], [26.0, 7.6, 10.0]])
    # Main Street
    b.rig("popcorn_bulbs", 0.0, 20.0, -104.0, sag=3.2, runs=[[-24.0, -104.0, 24.0, -98.0], [-24.0, -118.0, 24.0, -124.0], [-24.0, -62.0, 24.0, -54.0],
                                                             [-24.0, -44.0, 24.0, -33.0]])
    b.rig("popcorn_chase", -6.35, F1 + 0.7, -30.0, math.pi / 2.0, w=24.0, h=4.6)
    b.rig("popcorn_movie", -92.84, 11.6, -24.0, math.pi / 2.0, w=40.0, h=12.4, from_p=(-43.2, 16.6, -24.0))
    b.rig("popcorn_unpopped", UNPOPPED[0], F1 + 4.2, UNPOPPED[1])
    for x, y, z, yaw, w, drop in ((-24.4, 24.2, -11.0, math.pi / 2.0, 14.0, 17.0), (-24.4, 24.2, -113.4, math.pi / 2.0, 9.0, 14.6),
                                  (-64.4, 21.8, -189.0, math.pi / 2.0, 22.0, 20.0), (64.4, 21.8, -231.0, -math.pi / 2.0, 22.0, 20.0),
                                  (24.4, 24.4, -101.0, -math.pi / 2.0, 11.0, 14.8), (-204.0, 16.4, 33.6, math.pi, 40.0, 13.2)):
        b.rig("popcorn_avalanche", x, y, z, yaw, w=w, drop=drop)
    b.rig("popcorn_jumpers", 38.0, F0 + 3.5, -123.6, points=[[38.0, F0 + 3.5, -123.6]], w=9.0, d=1.8, n=12)
    b.rig("popcorn_jumpers", -41.4, F0 + 7.0, -40.0, points=[[-41.4, F0 + 7.0, -40.0]], w=1.6, d=3.0, n=8)
    # underground
    b.rig("popcorn_river", -8.3, UY + 1.2, -28.0, runs=[[-8.3, -108.0, -8.3, 52.0], [-8.3, 98.0, -8.3, 128.0]], w=6.6)
    b.rig("popcorn_river", -110.0, UY + 1.2, 146.6, runs=[[-204.0, 146.6, -16.0, 146.6]], w=6.2, mixed=True)
    b.rig("popcorn_river", 77.0, UY + 1.2, -128.5, runs=[[138.0, -128.5, 16.0, -128.5]], w=6.2)
    b.rig("popcorn_drum", 0.0, UY + 6.6, 75.0)
    # round about
    b.rig("popcorn_whisk", 210.0, 10 * LV + 32.6, 222.0)
    b.rig("popcorn_taffy", 232.0, CAT + 4.4, 207.0)
    b.rig("popcorn_apples", 236.0, 10.8, -42.0, rx=13.6, rz=7.0, dip=2.3)
    sx, sz = SHAKER
    b.rig("popcorn_shaker", sx, LV * 2.0 + 46.4, sz, cap_p=(sx, LV * 2.0 + 62.0, sz))
    mx, mz = MAZE[0], MAZE[3]
    b.rig("popcorn_scarecrow", mx + 90.0, 0.3, mz - 18.0, 0.4)
    b.rig("popcorn_crows", mx + 60.0, 30.0, mz - 50.0, n=6,
          points=[[mx + 66.0, 56.4, mz - 6.0], [mx + 30.0, 48.3, mz - 54.0], [mx + 102.0, 62.5, mz - 42.0], [mx + 54.0, 52.2, mz - 90.0],
                  [mx + 90.0, 6.9, mz - 18.0], [229.0, 37.0, -111.0]])
    b.rig("steam_vents", 0.0, 0.0, 0.0, points=[[67.4, HR + 16.0, 137.0], [188.0, 10 * LV + 16.0, 238.0], [232.0, 10 * LV + 16.0, 238.0],
                                                [-84.0, ROOF + 5.6, -12.0]])
    # the folk
    top = 4.8
    for role, x, z, yaw in (("tuba", 1.4, -207.6, 0.0), ("cornet", 4.0, -208.6, 0.0), ("drum", 6.6, -207.6, 0.0)):
        b.rig("popcorn_folk", x, top + 1.2, z, yaw, role=role)
    b.rig("popcorn_folk", 4.0, top, -201.6, math.pi, role="leader")
    for k, z, seed in ((4, -33.4, 1), (4, -30.4, 2), (6, -12.0, 3)):
        b.rig("popcorn_folk", -82.0 + 3.6 * k + 2.0, F0 + k + 1.0, z, -math.pi / 2.0, role="viewer", seed=seed)
    b.rig("popcorn_folk", 54.0, F1 + 2.5, -27.0, role="sleeper", head=-1.0)
    b.rig("popcorn_folk", 76.4, F1 + 1.7, -29.8, -math.pi / 2.0, role="bather")
    b.rig("popcorn_folk", 138.0, LV + 3.7, 21.0, -math.pi / 2.0, role="driver")
    b.rig("popcorn_folk", UNPOPPED[0] + 1.0, F1, UNPOPPED[1] + 7.0, math.pi / 2.0, role="guard")
    b.rig("popcorn_folk", -80.6, 8.4, 86.0, math.pi / 2.0, role="fan", seed=4)
    b.rig("popcorn_folk", -253.0, d.top(-253.0, -42.0), -42.0, math.pi / 2.0, role="vendor")
    _snowfall(b)


def _snowfall(b: Area) -> None:
    """The popcorn coming down, and how high the roofs are under it: a letter
    for each square of eight, two units to a letter."""
    key = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    cell, n = 8.0, 70
    tops = [0.0] * (n * n)
    for part in b.parts[b.start:]:
        if part["t"] not in ("box", "cyl") or part.get("a", 1.0) <= 0.0 or "r" in part and abs(part["r"][0]) + abs(part["r"][2]) > 0.01:
            continue
        w, h, q = part["s"]
        if min(w, q) < 2.0 or w * q < 20.0:
            continue
        x, y, z = part["p"][0] - b.ox + 280.0, part["p"][1] + h / 2.0, part["p"][2] - b.oz + 280.0
        for i in range(max(0, int(math.ceil((x - w / 2.0) / cell - 0.6))), min(n, int(math.floor((x + w / 2.0) / cell - 0.4)) + 1)):
            for j in range(max(0, int(math.ceil((z - q / 2.0) / cell - 0.6))), min(n, int(math.floor((z + q / 2.0) / cell - 0.4)) + 1)):
                if y > tops[j * n + i]:
                    tops[j * n + i] = y
    grid = "".join(key[max(0, min(61, int(math.ceil(v / 2.0))))] for v in tops)
    b.rig("popcorn_snow", 0.0, 0.0, 0.0, grid=grid, cell=cell, n=n, x0=-280.0, z0=-280.0)


# =============================================================== dressing
def _pop_tree(b: Area, x: float, z: float, y: float, s: float, rng: random.Random) -> None:
    """The street trees of Butterfield, which are not strictly trees."""
    h = 7.4 * s
    b.box([x, y + h / 2.0, z], [1.5 * s, h, 1.5 * s], WOOD)
    b.box([x + 1.5 * s, y + h * 0.74, z], [2.4 * s, 0.8 * s, 0.8 * s], WOOD)
    for k, (dx, dy, dz, w) in enumerate(((0.0, 2.0, 0.0, 6.4), (-2.9, 1.2, 1.5, 4.4), (2.8, 1.5, -1.3, 4.6), (0.5, 4.7, 0.5, 4.6), (1.6, 1.0, 2.6, 3.6))):
        q = w * s * rng.uniform(0.92, 1.08)
        b.box([x + dx * s, y + h + dy * s, z + dz * s], [q, q * 0.84, q * 0.94], PUFFS[k % 4])


def _roof_drift(b: Area, y: float, heaps: Sequence[Tuple[float, float, float, float]], rng: random.Random) -> None:
    """What has come down on a roof since: a low heap in each of a few
    corners (x, z and how far it reaches), to trip over or lie behind."""
    for k, (x, z, w, q) in enumerate(heaps):
        _wrap(b.box([x, y + 0.7, z], [w, 1.4, q], POP, decal="popcorn_drift%d" % (k % 4)))
        _wrap(b.box([x + w * 0.1, y + 2.0, z - q * 0.08], [w * 0.62, 1.2, q * 0.6], POP, decal="popcorn_drift%d" % ((k + 1) % 4)))
        _puff(b, x - w * 0.34, y + 1.3, z + q * 0.3, rng.uniform(1.4, 2.2), rng)


def _dressing(b: Area, s: Surfaces, d: Drifts, rng: random.Random) -> None:
    """The last of it: trees, signposts, the picnic ground, telegraph poles,
    and something on every roof."""
    for (x, z, q) in (
            # round the crescent and behind the shops
            (-112.0, -168.0, 1.1), (-60.0, -168.0, 0.9), (60.0, -171.0, 1.0), (112.0, -172.0, 1.15), (-108.0, -210.0, 1.0), (108.0, -210.0, 0.95),
            (-36.0, -252.0, 1.2), (36.0, -254.0, 1.1), (-111.0, -60.0, 1.2), (-108.0, -28.0, 1.0), (111.0, -78.0, 1.1), (114.0, -30.0, 1.2), (96.0, -147.0, 1.0),
            # the depot's yard, the ball park, the west
            (-264.0, 84.0, 1.3), (-226.0, 88.0, 1.0), (-196.0, 92.0, 1.2), (-150.0, 86.0, 1.1), (-262.0, -18.0, 1.2), (-262.0, -70.0, 1.1), (-150.0, 0.0, 1.0),
            (-196.0, -90.0, 1.1), (-118.0, -92.0, 1.2),
            # the lake's near shore, the terrace
            (94.0, 48.0, 1.2), (98.0, 72.0, 1.0), (92.0, 94.0, 1.1), (118.0, 134.0, 1.0), (104.0, 136.0, 0.9), (104.0, 232.0, 0.9)):
        y = d.top(x, z) if not (TERR_X[0] < x < TERR_X[1] and z > 108.0) else TERRACE
        _pop_tree(b, x, z, y, q, rng)
    _signpost(b, -30.0, d.top(-30.0, 9.0), 9.0, (("THE BIJOU", "z-"), ("THE DEPOT", "x-")))
    _signpost(b, 92.0, d.top(92.0, 33.0), 33.0, (("TOFFEE LAKE", "x+"), ("THE WORKS", "z+")))
    _signpost(b, 120.0, d.top(120.0, -96.0), -96.0, (("CORN MAZE", "z-"), ("ORCHARD", "z+")))
    _signpost(b, -156.0, d.top(-156.0, -96.0), -96.0, (("BALL PARK", "z+"), ("SALT WORKS", "x-")))
    # the picnic ground by the silos road
    for (x, z, c) in ((-132.0, 50.0, CHERRY), (-112.0, 64.0, TEAL), (-134.0, 80.0, BUTTER), (-108.0, 88.0, CHERRY)):
        y = d.top(x, z)
        b.box([x, y + 0.2, z], [9.0, 0.4, 9.0], PAVING_HI)
        b.box([x, y + 2.9, z], [6.0, 0.4, 3.4], WOOD_LIGHT)
        b.box([x, y + 1.5, z], [1.0, 2.4, 1.0], WOOD_DARK)
        _wrap(b.box([x, y + 3.15, z], [3.0, 0.1, 3.5], WHITE, decal="popcorn_checker"))
        for sz in (-2.9, 2.9):
            b.box([x, y + 1.5, z + sz], [6.0, 0.4, 1.3], WOOD_LIGHT)
            b.box([x, y + 0.8, z + sz], [0.8, 1.0, 0.9], WOOD_DARK)
        b.cyl([x, y + 7.0, z], [0.4, 7.8, 0.4], WHITE)
        for k in range(3):
            w = 10.0 - k * 3.1
            slab(b, rect(x - w / 2.0, x + w / 2.0, z - w / 2.0, z + w / 2.0), y + 10.8 + k * 0.7, 0.7, c if k % 2 == 0 else CREAM)
    _bucket(b, -130.6, 50.2, d.top(-132.0, 50.0) + 3.2, 1.4, rng)
    _cart(b, -122.0, 74.0, d.top(-122.0, 74.0), rng)
    # telegraph poles down the line
    spots = (-262.0, -218.0, -174.0, -130.0), (112.0, 156.0, 200.0, 244.0)
    for row in spots:
        for x in row:
            b.cyl([x, LV + 10.0, 27.6], [1.0, 20.0, 1.0], WOOD_DARK)
            for yy in (LV + 18.6, LV + 16.4):
                b.box([x, yy, 27.6], [0.6, 0.6, 6.4], WOOD)
        for a, c in zip(row, row[1:]):
            for zz in (24.9, 30.3):
                b.box([(a + c) / 2.0, LV + 18.95, zz], [c - a, 0.14, 0.14], INK, collide=False)
    # the roofs: what has come down on them, and what was there before
    _roof_drift(b, ROOF, ((-90.0, -48.0, 8.0, 7.0), (-32.0, -3.0, 9.0, 8.0), (-70.0, -2.0, 12.0, 6.0), (-66.0, -30.0, 9.0, 9.0)), rng)
    _roof_drift(b, ROOF, ((-62.0, -94.0 + 1.6, 5.0, 4.0), (-27.4, -70.4, 4.4, 5.0)), rng)
    _roof_drift(b, ROOF, ((-79.0, -113.0, 7.0, 7.0), (-79.0, -140.0, 6.0, 12.0), (-31.0, -150.0, 9.0, 8.0)), rng)
    _roof_drift(b, ROOF, ((30.0, -101.0, 8.0, 9.0), (96.4, -54.0, 8.0, 8.0), (62.0, -52.0, 12.0, 5.0), (30.0, -66.0, 6.0, 8.0)), rng)
    _roof_drift(b, ROOF, ((79.0, -2.4, 6.0, 4.0), (47.0, -24.0, 8.0, 6.0)), rng)
    _roof_drift(b, WR, ((-46.0, 176.0 - 8.0, 10.0, 6.0), (48.0, 176.0, 9.0, 6.0), (-20.0, 131.0, 9.0, 5.0)), rng)
    _roof_drift(b, HR, ((-84.0, 200.0, 8.0, 10.0), (-82.0, 247.0, 10.0, 7.0), (10.0, 186.0, 12.0, 7.0), (82.0, 246.0, 10.0, 8.0), (36.0, 190.0, 9.0, 9.0)), rng)
    # the watch's own: the siren, the jumping sheet, a net strung for a game
    b.cyl([66.0, ROOF + 3.0, -84.0], [1.0, 6.0, 1.0], STEEL_DARK, material="metal")
    b.box([66.0, ROOF + 7.0, -84.0], [5.0, 2.6, 2.6], CHERRY, material="metal")
    for sx in (-1.0, 1.0):
        b.box([66.0 + sx * 3.0, ROOF + 7.0, -84.0], [1.2, 3.8, 3.8], CHERRY_DARK, material="metal")
    b.cyl([44.0, ROOF + 1.5, -92.0], [12.0, 0.5, 12.0], CHERRY)
    b.cyl([44.0, ROOF + 1.7, -92.0], [9.6, 0.4, 9.6], WHITE)
    b.cyl([44.0, ROOF + 1.9, -92.0], [3.0, 0.3, 3.0], CHERRY)
    for dx, dz in ((-4.2, -3.0), (4.2, -3.0), (-4.2, 3.0), (4.2, 3.0)):
        b.box([44.0 + dx, ROOF + 0.7, -92.0 + dz], [0.6, 1.4, 0.6], STEEL_DARK)
    for zz in (-74.0, -60.0):
        b.box([46.0, ROOF + 3.4, zz], [0.6, 6.8, 0.6], WHITE)
    b.box([46.0, ROOF + 5.4, -67.0], [0.16, 2.6, 13.4], "#f4f6f8", alpha=0.45)
    b.sphere([50.0, ROOF + 1.0, -64.0], [2.0, 2.0, 2.0], BUTTER)
    _sacks(b, 30.0, -84.0, 8.0, "z", ROOF)


TERR_X = (-54.0, 114.0)


def _signpost(b: Area, x: float, y: float, z: float, arms: Sequence[Tuple[str, str]]) -> None:
    b.box([x, y + 4.6, z], [0.8, 9.2, 0.8], WHITE)
    b.box([x, y + 9.5, z], [1.4, 1.0, 1.4], CHERRY)
    for k, (text, way) in enumerate(arms):
        yy = y + 7.9 - k * 1.8
        deco = sign_decal(text, CREAM, CHERRY, 4.6)
        dx, dz = SIDE_OUT[way]
        if dx:
            wall_sign(b, x + dx * 3.6, yy, z, 6.4, 1.4, deco, "z-", CREAM)
        else:
            wall_sign(b, x, yy, z + dz * 3.6, 6.4, 1.4, deco, "x-" if x > 0 else "x+", CREAM)
