"""Rub-a-Dub Bay: the seven seas in somebody's bathtub.

A pirate here is as tall as a thumbnail.  The sea is bathwater over white
enamel, the cliffs round it are the sides of the tub, and over them stands
the bathroom: mint tiles with painted fish on them, the window with the moon
in it and the cat on its sill, the mirror somebody has drawn a face on, each
crew's towel on the rail behind their ship.  Two toy galleons lie at the ends
of the bath, and between them an archipelago of whatever was in it -- and
whoever is in it: two knees stand up out of the water with a storybook
propped open across them, ten toes stick out in front, and the rest of
somebody enormous is under the foam, holding their breath.

Layout (north is -z, the tap side; the Scarlet Corsairs' ship off the west
end, the Azure Buccaneers' off the east)::

    z -142  the tiled wall, the window ======( the tap )====== the mirror, the clock
    z -126  towel | shampoo lighthouse | High Street | spout | High Street | ...  the RIM
    z  -82        Mt. SOAPMORE = razor  ( the plughole )  razor = Mt. SOAPMORE
    z  -44  the flannel    a ship in a bottle  \\loofah|loofah/
   SCARLET  beach ======= the back brush === [ THE KING OF THE BATH ] === ...   BLUE
    QUEEN   beach   the submarine, the cups   [   its bill, open    ]           MARLIN
    z   30            toes                  ( a whale, a ribbon )      toes
    z   62  SPONGE JUNGLE    KNEE === THE OPEN BOOK === KNEE    SPONGE JUNGLE
    z  104  (the ring)                the Foam Alps               (the ring)
    z  126  candles, cocoa, towels rolled up, along the south RIM; the steamed-up screen

The halves are mirror images but for their colours (pink soap and an orange
sponge in the west, mint soap and a blue one in the east).

Heights: the pipes at -17 (and the sump at -19), the bottom of the tub at -3,
the beach to 4, the floors indoors at 1, the duck's back 17, the soap 21, the
book 25.6, the sponge 27, the rim 31, the duck's crown 46, the spout 52 -- and
the window sill, for whoever works out how, 71.

Ways across: **through the duck** -- the back brush comes in at one side of
its engine room and goes out at the other; **the shallows** between it and the
book, past the shipyard and the toes, the smugglers' raft out of sight under
the book; **over the pages**, up a shin or off the sponge by toothbrush, and by
the ribbon to the duck's bill; **the soap**, in at one end of Mount Soapmore and
out along the razor to the plughole; **the high road** along the rim -- up the
towel behind each ship, the stair in the shampoo bottle, or off the back of a
sponge -- and down a loofah to the duck's back; and **underneath**, the U-bend:
copper pipes from under each soap and each sponge to the plughole's chamber,
the duck's bilge and the joint below the book, with a stair at every end.  The
idol stands at the very top, in the duck's gold crown.

The pipes are under the water's level and bone dry (``extra["dry"]``).  The
twist is the bubbles (``extra["twist"]``, app/game/worlds/area_rules/
plunder_bay/bathtub.py): the tap runs, the bath foams, and bubbles come up at
the ``bubble`` marks -- lifts, rafts and targets.

Most of what is round here -- the duck, the soap, the sponge, the knees, the
foam -- is a :class:`Mass`: blocks on a grid, so that what you see is exactly
what you can stand on.
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from ..kit import ArenaArea, carve, flight, holed_wall, sign_decal, slab
from .common import IRON, ROPE, SEA_TOP, SEABED, SHIP_X, TIMBER, Isle, galleon
from .wilds import mirror

Rect = Tuple[float, float, float, float]

HALF = (170.0, 126.0)
SKY = {"top": "#fff1e0", "horizon": "#f8dcc2", "sun": [0.3, 0.66, 0.69], "clouds": 0.6, "tint": "#fff6e6"}
AMBIENT = "#fbf6f4"
GROUND = "#5cc4cc"
FOG = 1300.0

# ----------------------------------------------------------------- colours
ENAMEL = ("#f7fbfc", "#edf5f7", "#e3eef1")
BOTTOM = ("#c4eef2", "#b6e6ec")               # the tub's bottom, seen through the water
AQUA = "#3fc6c8"
WATER = "#0a94c8"
CHROME = "#d6e2ea"
CHROME_DARK = "#93a6b4"
CHROME_LIGHT = "#eef5f9"
COPPER = ("#d87c42", "#c26a34", "#e8925a")
VERDIGRIS = "#4fb09a"
BRASS = "#eab443"
GOLD = ("#ffc928", "#f0b010", "#ffdc5a")
DUCK = ("#ffb60e", "#ffc61a", "#ffd22c", "#ffe04a")
DUCK_DUSK = ("#ffa20c", "#ffb016", "#ffbc24", "#ffcc3c")  # ... on the sides of it the light does not reach
BEAK = ("#ff7a14", "#ff8f26", "#e86408")
FOAM = ("#ffffff", "#f2f9ff", "#fdf3fb", "#eefcf9")
SKIN = ("#f2b092", "#f7bea2", "#e8a184")
NAIL = {1.0: ("#3f9cf0", "#6cc0ff"), -1.0: ("#f0483c", "#ff7a62")}
PAPER = ("#fdf7e6", "#f4ead0")
BOOK = ("#b32a3c", "#8f1f30")
PLANKS = ("#c68a48", "#b67a3c", "#d69c5a")
STICK = ("#f0d29a", "#e6c484", "#f6dcaa")       # lolly sticks
RUBBER = "#3a3f47"
MINT = "#8fdcc6"
WHITE = "#fbfbf6"
NIGHT = ("#101b4a", "#1b2c68", "#2f4a92")
TOYS = ("#f0483c", "#ff9a24", "#ffd52e", "#3fbf5a", "#2f9cf0", "#a05ae0", "#ff6fb0")

# what differs between the halves: 1 is the east (the Azure crew's), -1 the west
SOAP = {1.0: ("#6fe0b2", "#8aecc4", "#58cfa0", "#c8f8e4"), -1.0: ("#ff86bc", "#ffa2cc", "#f06ea8", "#ffd4e8")}
SPONGE = {1.0: ("#45a8f2", "#62baf8", "#3492de", "#1f5f9c"), -1.0: ("#ffa62e", "#ffb84c", "#f29220", "#b0621a")}
PUFF = {1.0: ("#c86af0", "#8f6af6", "#57d8e8"), -1.0: ("#ff5aa0", "#ff7a5a", "#b8e03a")}
CLOTH = {1.0: ("#2f86e8", "#f8f6ee", "#58b4f8"), -1.0: ("#f0463c", "#f8f6ee", "#ff8a5a")}
BOTTLE = {1.0: ("#5a78ff", "#3f58e0"), -1.0: ("#ff5f9e", "#e0407e")}
CREW = {1.0: ("#1f6fd8", "THE BLUE MARLIN"), -1.0: ("#d8322c", "THE SCARLET QUEEN")}

# ------------------------------------------------------------------ layout
RIM = 31.0                                    # the top of the tub's sides
BASE = -6.0                                   # the underside of its bottom
EDGE = 124.6                                  # where the rolled rim starts, north and south
EDGE_X = 168.6                                # ... and at the ends
WALL_Z = -142.0                               # the tiled wall's face
WALL_X = 186.0                                # the end walls' faces
FLOOR = 1.0                                   # the floors indoors: the duck's, the soap's, the sponge's
LANE_Z = -16.0                                # the back brush, the duck's side doors
# the U-bend: its floor, its ceiling, its rooms (east half)
PIPE = -17.0
PIPE_TOP = -6.4
DRAIN = (-18.0, 18.0, -102.0, -66.0)          # the chamber under the plughole
DRAIN_FLOOR = -19.0
BILGE = (-16.0, 16.0, -44.0, 14.0)             # under the duck
JOINT = (-14.0, 14.0, 60.0, 84.0)             # under the book
NORTH_ARM = (18.0, 50.0, -94.0, -82.0)
SOUTH_ARM = (14.0, 64.0, 66.0, 78.0)
MAIN_N = (-6.0, 6.0, -66.0, -44.0)
MAIN_S = (-6.0, 6.0, 14.0, 60.0)
SOAP_STAIR = (50.0, 68.0, -92.0, -84.0)
SPONGE_STAIR = (64.0, 84.0, 68.0, 76.0)
DUCK_STAIR = (-4.0, 4.0, -8.0, 12.0)
# the openings those stairs come up through, and the plughole
WELLS: List[Rect] = [(52.0, 68.0, -92.0, -84.0), (66.0, 84.0, 68.0, 76.0), (-4.0, 4.0, -6.0, 12.0)]
PLUGHOLE = (-8.0, 8.0, -92.0, -76.0)
# the soap (east)
SOAP_R = (42.0, 80.0, -100.0, -62.0)
SOAP_TOP = 21.0
# the open book
BOOK_R = (-48.0, 48.0, 62.0, 104.0)
PAGE = 25.6
KNEE_X = 34.0
SPONGE_R = (60.0, 112.0, 60.0, 128.0)
SPOUT_TOP = 52.0


# =============================================================== the tools
def box(b: ArenaArea, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str,
        **kw: Any) -> Dict[str, Any]:
    xa, xb = sorted((x0, x1))
    za, zb = sorted((z0, z1))
    return b.box([(xa + xb) / 2.0, (y0 + y1) / 2.0, (za + zb) / 2.0], [xb - xa, y1 - y0, zb - za], colour, **kw)


def floor(b: ArenaArea, x: float, z: float, below: float = 60.0) -> float:
    """The highest solid top under (x, z) at or below ``below`` -- the pipes
    under the tub included (the kit's surface stops at 0)."""
    wx, wz = x + b.ox, z + b.oz
    best = -60.0
    for part in b.parts[b.start:]:
        if not part.get("col") or "r" in part:
            continue
        px, py, pz = part["p"]
        sx, sy, sz = part["s"]
        if part.get("t") == "cyl":
            sx, sz = sx * 0.86, sz * 0.86
        if abs(wx - px) > sx / 2.0 or abs(wz - pz) > sz / 2.0:
            continue
        top = py + sy / 2.0
        if best < top <= below:
            best = top
    return best


def wall(b: ArenaArea, x: float, y: float, z: float, way: str, most: float = 60.0) -> float:
    """Where the first solid face is, going ``way`` ("x+", "x-", "z+", "z-")
    from (x, y, z): what to hang a thing on."""
    wx, wz = x + b.ox, z + b.oz
    along, sgn = way[0] == "x", 1.0 if way[1] == "+" else -1.0
    best = most
    for part in b.parts[b.start:]:
        if not part.get("col") or "r" in part or part.get("t", "box") != "box":
            continue
        (px, py, pz), (sx, sy, sz) = part["p"], part["s"]
        if abs(y - py) >= sy / 2.0:
            continue
        side, half, at, near = (abs(wz - pz), sz / 2.0, px - wx, sx / 2.0) if along else (abs(wx - px), sx / 2.0, pz - wz, sz / 2.0)
        if side >= half:
            continue
        gap = at * sgn - near
        if -0.01 <= gap < best:
            best = gap
    return (x if along else z) + sgn * best


def printed(part: Dict[str, Any], decal: str) -> Dict[str, Any]:
    """``part`` with ``decal`` over the whole of it, its top included."""
    part["dec"] = decal
    part["dw"] = 1
    return part


def lying(b: ArenaArea, x: float, y: float, z: float, w: float, d: float, colour: str, decal: str,
          turn: int = 0, t: float = 0.08, **kw: Any) -> Dict[str, Any]:
    """A thin sheet lying on a floor with a picture on it, its top to the
    north, or turned by ``turn`` quarters."""
    if turn % 2:
        w, d = d, w
    opts: Dict[str, Any] = {"collide": False}
    if turn:
        opts["r"] = [0.0, turn * math.pi / 2.0, 0.0]
    opts.update(kw)
    return printed(b.box([x, y + t / 2.0, z], [w, t, d], colour, **opts), decal)


TURN = {"z+": 0.0, "z-": math.pi, "x+": math.pi / 2.0, "x-": -math.pi / 2.0}


def picture(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, decal: str, face: str,
            colour: str, t: float = 0.2, **kw: Any) -> Dict[str, Any]:
    """A picture flat against whatever is behind it, facing ``face``; (x, y, z)
    is the middle of its back."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[face]
    kw.setdefault("collide", False)
    return b.box([x + ox * t / 2.0, y, z + oz * t / 2.0], [w, h, t], colour, r=[0.0, TURN[face], 0.0], decal=decal, **kw)


def words(b: ArenaArea, x: float, y: float, z: float, w: float, h: float, text: str, face: str,
          board: str, ink: str, t: float = 0.2, **kw: Any) -> Dict[str, Any]:
    """A painted board flat against whatever is behind it."""
    return picture(b, x, y, z, w, h, sign_decal(text, board, ink, w / h), face, board, t, **kw)


def rod(b: ArenaArea, a: Sequence[float], c: Sequence[float], w: float, colour: str, kind: str = "box",
        **kw: Any) -> Dict[str, Any]:
    """A rope, a wire or a spar from ``a`` to ``c`` (looks only)."""
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    n = math.sqrt(vx * vx + vy * vy + vz * vz) or 1e-6
    kw.setdefault("collide", False)
    return b.add(kind, [(a[0] + c[0]) / 2.0, (a[1] + c[1]) / 2.0, (a[2] + c[2]) / 2.0], [w, n, w], colour,
                 r=[math.acos(max(-1.0, min(1.0, vy / n))), math.atan2(vx, vz), 0.0], **kw)


def lying_cyl(b: ArenaArea, axis: str, x: float, y: float, z: float, d: float, length: float, colour: str,
              solid: bool = True, **kw: Any) -> None:
    """A round bar lying along ``axis``: the look, and (rotated parts do not
    collide) an unseen box inside it that does."""
    r = [math.pi / 2.0, 0.0, 0.0] if axis == "z" else [0.0, 0.0, math.pi / 2.0]
    b.cyl([x, y, z], [d, length, d], colour, r=r, collide=False, **kw)
    if solid:
        s = d * 0.86
        b.box([x, y, z], [s, s, length] if axis == "z" else [length, s, s], colour, alpha=0.0)


def noise(x: float, z: float) -> float:
    """A slow, even lumpiness in -1.5..1.5, the same every time."""
    return (math.sin(x * 0.31 + z * 0.17) * math.cos(z * 0.23 - x * 0.11)
            + 0.5 * math.sin(x * 0.07 + z * 0.29 + 1.3))


class Mass:
    """A solid thing shaped cell by cell -- a duck, a sponge, a knee, a bank of
    foam: blocks of ``cell`` size on a grid from ``at``, each with its colour.
    :meth:`lay` puts it on the map as as few boxes as will do: cells of one
    colour go together, and one that nobody can see takes any colour.  What
    stands on the map is exactly what is seen, so all of it collides true."""

    def __init__(self, cell: Tuple[float, float, float], at: Tuple[float, float, float]):
        self.cx, self.cy, self.cz = cell
        self.ox, self.oy, self.oz = at
        self.cells: Dict[Tuple[int, int, int], str] = {}

    def span(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
        """The cells whose middles are in a block of space."""
        def run(a: float, c: float, o: float, s: float) -> range:
            return range(int(math.ceil((min(a, c) - o) / s - 0.5 - 1e-6)),
                         int(math.floor((max(a, c) - o) / s - 0.5 + 1e-6)) + 1)
        return run(x0, x1, self.ox, self.cx), run(y0, y1, self.oy, self.cy), run(z0, z1, self.oz, self.cz)

    def middle(self, i: int, j: int, k: int) -> Tuple[float, float, float]:
        return self.ox + (i + 0.5) * self.cx, self.oy + (j + 0.5) * self.cy, self.oz + (k + 0.5) * self.cz

    def fill(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
             colour: Any, over: bool = True) -> None:
        """Every cell in the block that ``colour(x, y, z)`` gives a colour (or
        all of them, for a plain one); not ``over`` ones already there."""
        ii, jj, kk = self.span(x0, x1, y0, y1, z0, z1)
        for i in ii:
            for j in jj:
                for k in kk:
                    if not over and (i, j, k) in self.cells:
                        continue
                    c = colour if isinstance(colour, str) else colour(*self.middle(i, j, k))
                    if c:
                        self.cells[(i, j, k)] = c

    def cut(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
            where: Optional[Callable[[float, float, float], bool]] = None) -> None:
        ii, jj, kk = self.span(x0, x1, y0, y1, z0, z1)
        for i in ii:
            for j in jj:
                for k in kk:
                    if (i, j, k) in self.cells and (where is None or where(*self.middle(i, j, k))):
                        del self.cells[(i, j, k)]

    def paint(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, colour: str) -> None:
        """The cells that are there already in a block, another colour."""
        ii, jj, kk = self.span(x0, x1, y0, y1, z0, z1)
        for i in ii:
            for j in jj:
                for k in kk:
                    if (i, j, k) in self.cells:
                        self.cells[(i, j, k)] = colour

    def _merge(self, order: Tuple[int, int, int], cap: Tuple[int, int, int]
               ) -> List[Tuple[Tuple[int, int, int], Tuple[int, int, int], str]]:
        cells = self.cells
        around = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
        seen: Dict[Tuple[int, int, int], Optional[str]] = {}
        for c, colour in cells.items():
            hidden = all((c[0] + d[0], c[1] + d[1], c[2] + d[2]) in cells for d in around)
            seen[c] = None if hidden else colour
        used = set()
        out = []
        for seed in sorted(cells, key=lambda c: (c[order[2]], c[order[1]], c[order[0]])):
            if seed in used:
                continue
            lo, hi = list(seed), list(seed)
            colour = seen[seed]
            for axis in order:
                while hi[axis] - lo[axis] + 1 < cap[axis]:
                    ranges = [range(lo[a], hi[a] + 1) for a in range(3)]
                    ranges[axis] = range(hi[axis] + 1, hi[axis] + 2)
                    want = colour
                    ok = True
                    for i in ranges[0]:
                        for j in ranges[1]:
                            for k in ranges[2]:
                                c = (i, j, k)
                                if c not in cells or c in used:
                                    ok = False
                                    break
                                s = seen[c]
                                if s is not None:
                                    if want is None:
                                        want = s
                                    elif want != s:
                                        ok = False
                                        break
                            if not ok:
                                break
                        if not ok:
                            break
                    if not ok:
                        break
                    colour = want
                    hi[axis] += 1
            for i in range(lo[0], hi[0] + 1):
                for j in range(lo[1], hi[1] + 1):
                    for k in range(lo[2], hi[2] + 1):
                        used.add((i, j, k))
            out.append((tuple(lo), tuple(hi), colour or cells[seed]))
        return out

    def lay(self, b: ArenaArea, sides: Sequence[float] = (1.0,), swap: Optional[Dict[str, str]] = None,
            decal: str = "", material: str = "", studs: bool = True, alpha: float = 1.0,
            cap: Tuple[int, int, int] = (99, 99, 99)) -> int:
        """Onto the map -- on both sides of x = 0 for ``sides`` (1, -1), with
        ``swap`` naming other colours for a mirrored one, no box of more than
        ``cap`` cells (so that a pattern printed on them keeps its size).
        Returns how many boxes it took."""
        best = None
        for order in ((0, 2, 1), (2, 0, 1), (1, 0, 2), (1, 2, 0)):
            made = self._merge(order, cap)
            if best is None or len(made) < len(best):
                best = made
        for sgn in sides:
            for lo, hi, colour in best or []:
                x0, x1 = self.ox + lo[0] * self.cx, self.ox + (hi[0] + 1) * self.cx
                y0, y1 = self.oy + lo[1] * self.cy, self.oy + (hi[1] + 1) * self.cy
                z0, z1 = self.oz + lo[2] * self.cz, self.oz + (hi[2] + 1) * self.cz
                if swap and sgn < 0:
                    colour = swap.get(colour, colour)
                part = box(b, sgn * x0, sgn * x1, y0, y1, z0, z1, colour, studs=studs, material=material, alpha=alpha)
                if decal:
                    printed(part, decal)
        return len(best or [])


# a plain blocky alphabet, five by seven, for the foam letters on the tub's side
FONT = {
    "A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110",
    "D": "11110100011000110001100011000111110", "G": "01111100001000010011100011000101110",
    "H": "10001100011000111111100011000110001", "L": "10000100001000010000100001000011111",
    "O": "01110100011000110001100011000101110", "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110", "U": "10001100011000110001100011000101110",
    "Y": "10001100010101000100001000010000100", "!": "00100001000010000100001000000000100",
    "I": "11111001000010000100001000010011111", "P": "11110100011000111110100001000010000",
}


def letter(b: ArenaArea, ch: str, x: float, y: float, z: float, s: float, colour: str, t: float = 1.2,
           face: float = 1.0) -> None:
    """A foam letter stuck flat on a wall in the plane z, its bottom left
    corner at (x, y), five cells of ``s`` wide; ``face`` 1 looks south."""
    rows = FONT[ch]
    m = Mass((s, s, t), (0.0, 0.0, 0.0))
    for k, bit in enumerate(rows):
        if bit == "1":
            m.cells[(k % 5, 6 - k // 5, 0)] = colour
    m.ox, m.oy, m.oz = x, y, z if face > 0 else z - t
    m.lay(b, studs=False)


# ============================================================ the bathroom
def _tub(isle: Isle) -> None:
    """The bath itself: its bottom (open where the stairs come up from the
    pipes, and at the plughole) with the no-slip daisies on it, its four
    sides rising out of a coved foot, the rolled rim on top of them, and the
    water."""
    b = isle.b
    hx, hz = HALF
    m = b.margin
    wells = WELLS + [mirror(r) for r in WELLS[:2]]
    holes = wells + [PLUGHOLE]
    nx, nz = 9, 7
    for i in range(nx):
        for j in range(nz):
            tile = (-hx + i * 2 * hx / nx, -hx + (i + 1) * 2 * hx / nx, -hz + j * 2 * hz / nz, -hz + (j + 1) * 2 * hz / nz)
            mine = [h for h in holes if h[0] < tile[1] and h[1] > tile[0] and h[2] < tile[3] and h[3] > tile[2]]
            for piece in carve(tile, mine):
                part = slab(b, piece, SEABED, SEABED - BASE, BOTTOM[(i + j) % 2], studs=True)
                if not mine:
                    printed(part, "bathtub_ripple")
    # the no-slip daisies stuck to the bottom, bright through the water
    for x, z, s, c in ((104.0, -76.0, 13.0, 6), (122.0, -40.0, 11.0, 1), (124.0, 34.0, 12.0, 2), (30.0, 46.0, 11.0, 6),
                       (52.0, -38.0, 12.0, 1), (38.0, 8.0, 10.0, 5), (160.0, -72.0, 12.0, 6), (162.0, 60.0, 13.0, 1),
                       (26.0, -112.0, 11.0, 2), (68.0, -44.0, 9.0, 4)):
        for sgn in (1.0, -1.0):
            lying(b, sgn * x, SEABED, z, s, s, BOTTOM[0], "bathtub_daisy%d" % ((c + (3 if sgn < 0 else 0)) % 3), t=0.1)
    for piece in carve((-hx, hx, -hz, hz), [(r[0] - 0.6, r[1] + 0.6, r[2] - 0.6, r[3] + 0.6) for r in wells]):
        isle.water(piece, SEABED, colour=WATER, alpha=0.6)
    # the sides, and the rolled rim along the top of them, a little proud
    for sgn in (1.0, -1.0):
        box(b, -hx - m, hx + m, BASE, RIM - 1.6, sgn * hz, sgn * (hz + m), ENAMEL[1])
        box(b, -hx - m, hx + m, RIM - 1.6, RIM, sgn * EDGE, sgn * (hz + m), ENAMEL[0], studs=True)
        box(b, sgn * hx, sgn * (hx + m), BASE, RIM - 1.6, -hz, hz, ENAMEL[1])
        box(b, sgn * EDGE_X, sgn * (hx + m), RIM - 1.6, RIM, -EDGE, EDGE, ENAMEL[0], studs=True)
        # a painted line round the inside, and the tide mark somebody will
        # have to scrub off
        for y0, y1, colour, t in ((24.4, 26.4, AQUA, 0.14), (27.0, 27.6, AQUA, 0.14), (1.4, 2.0, "#cfd4bc", 0.1)):
            box(b, -hx, hx, y0, y1, sgn * hz, sgn * (hz - t), colour)
            box(b, sgn * hx, sgn * (hx - t), y0, y1, -hz + t, hz - t, colour)
        # the cove where the sides come down into the bottom
        for d, y in ((5.0, -1.9), (2.6, -0.7)):
            box(b, -hx, hx, SEABED, y, sgn * hz, sgn * (hz - d), ENAMEL[1], studs=True)
            box(b, sgn * hx, sgn * (hx - d), SEABED, y + 0.04, -hz + d, hz - d, ENAMEL[1], studs=True)


COLUMNS = [-186.0 + k * 372.0 / 9.0 for k in range(10)]


def _walls(isle: Isle) -> None:
    """The three tiled walls the tub stands between: mint tiles with one here
    and there painted with a fish, a border of waves, paper with ships on it
    above."""
    b = isle.b
    W = 372.0 / 9.0
    # ---- the tap's wall, open for the window
    for k in range(9):
        x = COLUMNS[k] + W / 2.0
        window = 3 <= k <= 5
        for y in ((51.0,) if window else (51.0, 91.0)):
            b.box([x, y, WALL_Z - 2.0], [W, 40.0, 4.0], MINT, decal="bathtub_tile")
        if not window:
            b.box([x, 114.0, WALL_Z - 1.7], [W, 6.0, 4.6], "#f4faf6", decal="bathtub_waves", collide=False)
            for y in (134.8, 170.4):
                b.box([x, y, WALL_Z - 2.0], [W, 35.6, 4.0], "#fbe9c8", decal="bathtub_paper", collide=False)
        else:
            b.box([x, 172.6, WALL_Z - 2.0], [W, 31.2, 4.0], "#fbe9c8", decal="bathtub_paper", collide=False)
    # ---- the end walls
    D = 284.0 / 7.0
    for sgn in (1.0, -1.0):
        face = "x-" if sgn > 0 else "x+"
        for k in range(7):
            z = -142.0 + (k + 0.5) * D
            for y in (51.0, 91.0):
                picture(b, sgn * (WALL_X + 4.0), y, z, D, 40.0, "bathtub_tile", face, MINT, t=4.0, collide=True)
            picture(b, sgn * (WALL_X + 4.0), 114.0, z, D, 6.0, "bathtub_waves", face, "#f4faf6", t=4.6)
            for y in (134.8, 170.4):
                picture(b, sgn * (WALL_X + 4.0), y, z, D, 35.6, "bathtub_paper", face, "#fbe9c8", t=4.0)
    # ---- the odd tile with a fish, a ship or a whale on it
    tw, th = W / 2.0, 20.0
    for n, (col, row) in enumerate(((0, 1), (2, 3), (5, 0), (5, 2), (12, 0), (12, 3), (14, 1), (15, 3), (17, 2), (3, 1),
                                    (7, 1), (10, 1), (17, 0), (1, 3))):
        b.box([-186.0 + (col + 0.5) * tw, 41.0 + row * th, WALL_Z + 0.15], [tw - 1.0, th - 1.0, 0.3], WHITE,
              decal="bathtub_fish%d" % (n % 3 + 1))
    td = D / 2.0
    for sgn in (1.0, -1.0):
        for n, (col, row) in enumerate(((0, 1), (1, 3), (3, 0), (2, 2), (12, 1), (13, 3), (11, 0), (10, 2))):
            picture(b, sgn * WALL_X, 41.0 + row * th, -142.0 + (col + 0.5) * td, td - 1.0, th - 1.0,
                    "bathtub_fish%d" % ((n + (1 if sgn > 0 else 2)) % 3 + 1), "x-" if sgn > 0 else "x+", WHITE, t=0.3, collide=True)
    # the mouldings over the border and along the top
    for x0, x1 in ((-186.0, -66.0), (66.0, 186.0)):
        box(b, x0, x1, 117.0, 118.8, WALL_Z - 2.0, WALL_Z + 1.2, WHITE, collide=False)
    box(b, -186.0, 186.0, 188.2, 194.0, WALL_Z - 4.0, WALL_Z + 3.0, WHITE, collide=False)
    for sgn in (1.0, -1.0):
        box(b, sgn * (WALL_X + 2.0), sgn * (WALL_X - 1.2), 117.0, 118.8, -138.0, 142.0, WHITE, collide=False)
        box(b, sgn * (WALL_X + 4.0), sgn * (WALL_X - 3.0), 188.2, 194.0, -139.0, 142.0, WHITE, collide=False)


def _window(isle: Isle) -> None:
    """The window over the tap: the night outside, the moon, the town asleep
    under it, coral curtains drawn back; the cat on the sill is a rig."""
    b = isle.b
    x1, y0, y1 = 62.0, 71.0, 154.6
    box(b, -66.0, 66.0, y0 - 3.4, y0 + 0.3, -160.0, -137.6, WHITE)                 # the sill
    for sgn in (1.0, -1.0):
        box(b, sgn * (x1 - 0.6), sgn * (x1 + 4.0), y0 + 0.3, y1, -160.0, -141.1, WHITE)
    box(b, -66.0, 66.0, y1, y1 + 3.6, -160.0, -141.2, WHITE, collide=False)
    # the night, darker the higher you look
    for a, c, colour in ((y0 + 0.3, 92.0, NIGHT[2]), (92.0, 120.0, NIGHT[1]), (120.0, y1, NIGHT[0])):
        box(b, -61.4, 61.4, a, c, -160.0, -158.0, colour)
    rng = random.Random(7)
    for _ in range(34):
        s = rng.choice((0.5, 0.7, 1.0))
        x, y = rng.uniform(-58.0, 58.0), rng.uniform(98.0, 152.0)
        if math.hypot(x + 22.0, y - 128.0) < 18.0:
            continue
        b.box([x, y, -157.9], [s, s, 0.4], "#fffbe0", material="neon", collide=False)
    # the moon, a face to its seas
    for d, colour, a, z in ((44.0, "#8fa8f0", 0.16, -157.6), (34.0, "#b8c8ff", 0.22, -157.4)):
        b.cyl([-22.0, 128.0, z], [d, 0.2, d], colour, r=[math.pi / 2.0, 0.0, 0.0], collide=False, alpha=a, material="neon")
    b.cyl([-22.0, 128.0, -157.2], [26.0, 1.6, 26.0], "#fff3c4", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for dx, dy, d in ((-5.0, 4.0, 6.0), (4.0, -3.0, 7.6), (5.5, 6.0, 3.6), (-4.5, -6.0, 4.0)):
        b.cyl([-22.0 + dx, 128.0 + dy, -156.3], [d, 0.3, d], "#f0dc9c", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    # roofs, a church, lit windows here and there
    x = -61.4
    k = 0
    while x < 58.0:
        w = min(rng.uniform(8.0, 14.0), 61.4 - x)
        h = rng.uniform(8.0, 17.0)
        colour = ("#141d3e", "#1a2550", "#10183a")[k % 3]
        box(b, x, x + w, y0 + 0.3, y0 + h, -158.0, -156.6 + (k % 3) * 0.12, colour)
        b.box([x + w / 2.0, y0 + h, -156.8 + (k % 3) * 0.12], [w * 0.66, w * 0.66, 0.5], colour,
              r=[0.0, 0.0, math.pi / 4.0], collide=False)
        for j in range(2):
            if rng.random() < 0.7:
                b.box([x + w * (0.3 + 0.4 * j), y0 + h * 0.55, -156.5 + (k % 3) * 0.12], [1.4, 2.0, 0.3], "#ffd97a",
                      material="neon", collide=False)
        x += w
        k += 1
    box(b, 30.0, 36.0, y0 + 0.3, y0 + 26.0, -157.6, -156.0, "#0e1634")
    b.box([33.0, y0 + 26.0, -156.8], [4.2, 4.2, 1.2], "#0e1634", r=[0.0, 0.0, math.pi / 4.0], collide=False)
    box(b, 32.6, 33.4, y0 + 25.6, y0 + 35.0, -157.0, -156.4, "#0e1634", collide=False)
    # the glazing bars
    box(b, -1.5, 1.5, y0 + 0.3, y1, -154.0, -151.6, WHITE)
    box(b, -61.4, 61.4, 111.0, 114.0, -153.8, -151.8, WHITE, collide=False)
    # curtains on a chrome rail, in folds
    lying_cyl(b, "x", 0.0, 163.0, -136.2, 2.4, 190.0, CHROME, solid=False, material="metal")
    for sgn in (1.0, -1.0):
        b.sphere([sgn * 94.0, 163.0, -136.2], [5.0, 5.0, 5.0], CHROME, material="metal", collide=False)
        box(b, sgn * 91.0, sgn * 92.6, 162.0, 164.0, -142.0, -136.2, CHROME, material="metal", collide=False)
        for k in range(8):
            x0 = 58.0 + k * 3.8
            pull = 0.0 if k > 5 else (5 - k) * 0.35
            box(b, sgn * x0, sgn * (x0 + 3.9), 60.0 + (k % 2) * 0.8 - pull, 163.2, -139.0 + (k % 2) * 1.1,
                -136.4 + (k % 2) * 1.1, ("#ff8a7c", "#ff7468")[k % 2])
        for k in range(8):
            x0 = 58.0 + k * 3.8
            box(b, sgn * x0, sgn * (x0 + 3.9), 62.0 + (k % 2) * 0.8, 64.6 + (k % 2) * 0.8, -136.4 + (k % 2) * 1.1,
                -136.1 + (k % 2) * 1.1, "#fff2dc")
    # a cactus in a mug on the sill
    b.cyl([-46.0, y0 + 5.3, -146.0], [9.0, 10.0, 9.0], "#ff9a24")
    b.cyl([-46.0, y0 + 10.2, -146.0], [8.0, 0.6, 8.0], "#6a4a2e", collide=False)
    b.cyl([-46.0, y0 + 17.0, -146.0], [5.0, 14.0, 5.0], "#3fa85a", collide=False)
    for dx, dy, h in ((-4.6, 16.0, 7.0), (4.6, 19.0, 6.0)):
        b.box([-46.0 + dx * 0.5, y0 + dy - h * 0.4, -146.0], [4.6, 2.2, 2.2], "#3fa85a", collide=False)
        b.box([-46.0 + dx, y0 + dy, -146.0], [2.4, h, 2.4], "#4cb868", collide=False)
    b.sphere([-46.0, y0 + 24.8, -146.0], [3.0, 2.4, 3.0], "#ff6fb0", collide=False)


def _mirror_and_shelf(isle: Isle) -> None:
    """Left of the window the mirror, steamed up, somebody's face drawn on
    it; right of it the shelf with the toys that did not get in, and the
    clock (its hands are a rig)."""
    b = isle.b
    x0, x1, y0, y1 = -160.0, -94.0, 74.0, 120.0
    box(b, x0, x1, y0, y1, WALL_Z, WALL_Z + 1.4, "#e8b65a", collide=False)
    b.box([(x0 + x1) / 2.0, (y0 + y1) / 2.0, WALL_Z + 1.6], [x1 - x0 - 5.0, y1 - y0 - 5.0, 0.5], "#cfe6ea",
          decal="bathtub_smiley", collide=False)
    box(b, x0 + 6.0, x1 - 6.0, y0 - 2.4, y0, WALL_Z, WALL_Z + 5.0, WHITE, collide=False)
    # the shelf, on brackets
    x0, x1 = 90.0, 166.0
    box(b, x0, x1, 73.0, 75.0, WALL_Z, WALL_Z + 12.0, "#d69c5a", collide=False)
    for x in (98.0, 158.0):
        box(b, x - 1.0, x + 1.0, 66.0, 73.0, WALL_Z, WALL_Z + 2.0, CHROME, material="metal", collide=False)
        rod(b, (x, 66.6, WALL_Z + 1.0), (x, 72.8, WALL_Z + 9.0), 1.2, CHROME, material="metal")
    y, z = 75.0, WALL_Z + 6.0
    # a robot
    box(b, 94.0, 102.0, y + 3.0, y + 12.0, z - 2.6, z + 2.6, "#e8553c", collide=False)
    box(b, 95.4, 100.6, y + 12.6, y + 17.6, z - 2.0, z + 2.0, "#c8d4dc", collide=False)
    box(b, 97.4, 98.6, y + 12.0, y + 12.6, z - 0.6, z + 0.6, CHROME_DARK, collide=False)
    for dx in (-1.4, 1.4):
        b.cyl([98.0 + dx, y + 15.4, z + 2.1], [1.5, 0.4, 1.5], "#7af0ff", r=[math.pi / 2.0, 0.0, 0.0], collide=False,
              material="neon")
    for dx in (-2.4, 2.4):
        box(b, 98.0 + dx - 1.2, 98.0 + dx + 1.2, y, y + 3.0, z - 1.6, z + 1.8, CHROME_DARK, collide=False)
    for dx in (-4.8, 4.8):
        box(b, 98.0 + dx - 0.9, 98.0 + dx + 0.9, y + 5.0, y + 11.0, z - 1.0, z + 1.0, "#c8d4dc", collide=False)
    # a stack of rings, a ball, a jar of cotton balls
    for k in range(5):
        d = 11.0 - k * 1.7
        b.cyl([112.0, y + 1.4 + k * 2.8, z], [d, 2.8, d], TOYS[k], collide=False)
    b.sphere([112.0, y + 15.6, z], [4.0, 4.0, 4.0], TOYS[0], collide=False)
    b.cyl([150.0, y + 6.0, z], [11.0, 12.0, 11.0], "#d8f4f8", material="glass", alpha=0.35, collide=False)
    for k in range(9):
        a = k * 2.4
        b.sphere([150.0 + math.cos(a) * 2.6, y + 1.8 + k * 1.05, z + math.sin(a) * 2.4], [4.2, 3.8, 4.2],
                 ("#ffffff", "#ffd6e8", "#d6f0ff")[k % 3], collide=False)
    b.cyl([150.0, y + 12.6, z], [11.6, 1.4, 11.6], "#d69c5a", collide=False)
    # the clock: its rim, its face
    b.cyl([128.0, 97.0, WALL_Z + 1.2], [36.0, 2.4, 36.0], "#f0483c", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    b.box([128.0, 97.0, WALL_Z + 1.3], [23.0, 23.0, 2.6], WHITE, decal="bathtub_clock", collide=False)
    b.cyl([128.0, 97.0, WALL_Z + 2.2], [31.0, 0.6, 31.0], WHITE, r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for sgn in (1.0, -1.0):
        b.cyl([128.0 + sgn * 11.0, 113.6, WALL_Z + 1.6], [8.0, 3.0, 8.0], BRASS, r=[0.0, 0.0, -sgn * 0.6], collide=False,
              material="metal")


def _towels(isle: Isle) -> None:
    """A great towel in each crew's colours on the rail behind their ship,
    their crest on it."""
    b = isle.b
    for sgn in (1.0, -1.0):
        red = sgn < 0
        main, name = CREW[sgn]
        face = "x-" if sgn > 0 else "x+"
        x = WALL_X - 5.0
        lying_cyl(b, "z", sgn * x, 111.0, 0.0, 2.4, 116.0, CHROME, solid=False, material="metal")
        for z in (-56.0, 56.0):
            box(b, sgn * (WALL_X + 0.0), sgn * (x - 1.4), 109.4, 112.6, z - 1.2, z + 1.2, CHROME, material="metal",
                collide=False)
        for k in range(12):
            z0 = -48.0 + k * 8.0
            out = 0.7 if k % 2 else 0.0
            low = 45.0 + (k % 3) * 0.5
            box(b, sgn * (x - 1.5 - out), sgn * (x + 1.5), low, 112.3, z0, z0 + 8.0, main if k % 2 else
                ("#ea4038" if red else "#3a86ea"))
            for y0, y1, c in ((low + 3.0, low + 6.0, "#fff6e2"), (low + 7.4, low + 8.6, "#ffd24a"),
                              (102.0, 104.0, "#fff6e2")):
                box(b, sgn * (x - 1.7 - out), sgn * (x - 1.5 - out), y0, y1, z0, z0 + 8.0, c, collide=False)
        picture(b, sgn * (x - 2.2), 80.0, 0.0, 34.0, 34.0, "bathtub_skull" if red else "bathtub_marlin", face,
                main, t=0.3)
        words(b, sgn * (x - 2.2), 59.0, 0.0, 44.0, 5.0, name, face, main, "#fff6e2", t=0.3)


def _south(isle: Isle) -> None:
    """The south side: a glass screen on the rim, steamed right up, with the
    things a finger draws on steamed-up glass; and beyond it the rest of the
    bathroom, a warm blur."""
    b = isle.b
    hx, hz = HALF[0] + b.margin, HALF[1] + b.margin
    top = 132.0
    n = 7
    w = 2 * hx / n
    drawn = {0: "bathtub_noughts", 1: "bathtub_steamship", 3: "bathtub_smile2", 5: "bathtub_steamfish", 6: "bathtub_hearts"}
    for k in range(n):
        x = -hx + (k + 0.5) * w
        # (neon this pale is one even white, however the light falls: lit steam)
        b.box([x, (RIM + top) / 2.0, hz - 0.5], [w, top - RIM, 0.6], "#fffaf4", alpha=0.56, material="neon")
        if k in drawn:
            b.box([x, 74.0, hz - 0.9], [46.0, 46.0, 0.1], "#fffaf4", decal=drawn[k], r=[0.0, math.pi, 0.0], alpha=-1.0,
                  collide=False)
    for k in range(n + 1):
        x = max(-hx + 1.0, min(hx - 1.0, -hx + k * w))
        box(b, x - 1.0, x + 1.0, RIM, top, hz - 2.0, hz - 0.9, CHROME, material="metal")
    box(b, -hx, hx, top, top + 2.4, hz - 2.2, hz, CHROME, material="metal", collide=False)
    # the rest of the room, far off and out of focus
    for sgn in (1.0, -1.0):
        box(b, sgn * WALL_X, sgn * (WALL_X + 4.0), -100.0, 188.0, 142.0, 430.0, "#ffe9d2", collide=False)
    box(b, -190.0, 190.0, -100.0, 188.0, 430.0, 434.0, "#ffe2c6", collide=False)
    box(b, -190.0, 190.0, -104.0, -100.0, 142.0, 430.0, "#bff0e2", collide=False)
    box(b, -150.0, -50.0, -100.0, 130.0, 426.0, 430.0, "#c98f5c", collide=False)       # the door
    box(b, -156.0, -44.0, 130.0, 137.0, 425.0, 430.0, "#fbf3e4", collide=False)
    for y0, y1 in ((-80.0, 0.0), (14.0, 116.0)):
        box(b, -136.0, -64.0, y0, y1, 425.0, 426.0, "#b57c4a", collide=False)
    b.sphere([-62.0, 4.0, 423.0], [8.0, 8.0, 8.0], BRASS, collide=False, material="metal")
    box(b, -118.0, -84.0, -30.0, 100.0, 420.0, 425.0, "#7cc0f0", collide=False)        # a dressing gown on its hook
    box(b, -122.0, -80.0, 30.0, 40.0, 418.0, 420.0, "#fff6e2", collide=False)
    box(b, 20.0, 120.0, -14.0, 4.0, 380.0, 430.0, WHITE, collide=False)                # the basin
    box(b, 58.0, 82.0, -100.0, -14.0, 396.0, 424.0, WHITE, collide=False)
    box(b, 24.0, 116.0, 40.0, 150.0, 427.0, 430.0, "#bfe6f0", collide=False)
    b.sphere([70.0, 176.0, 400.0], [40.0, 40.0, 40.0], "#fffbe8", collide=False)
    b.cyl([70.0, 214.0, 400.0], [3.0, 40.0, 3.0], BRASS, collide=False)


def _doodles(isle: Isle) -> None:
    """On the tub's own sides: foam letters where they were stuck, and what
    somebody has been drawing with bath crayons."""
    b = isle.b
    x = -38.0
    for k, ch in enumerate("RUB A DUB"):
        if ch == " ":
            x += 5.2
            continue
        letter(b, ch, x, 6.6 + (1.7 if k % 2 else 0.0), -126.0, 1.5, TOYS[k % len(TOYS)])
        x += 9.4
    for sgn in (1.0, -1.0):
        face = "x-" if sgn > 0 else "x+"
        for k, (z, name) in enumerate(((-88.0, "bathtub_cray1"), (-52.0, "bathtub_cray2"), (60.0, "bathtub_cray3"),
                                       (96.0, "bathtub_cray4"))):
            name = name if sgn > 0 else "bathtub_cray%d" % (4 - k)
            picture(b, sgn * HALF[0], 13.4, z, 30.0, 22.0, name, face, ENAMEL[1], t=0.12)


# ============================================================ the rubber duck
# its body, a layer at a time from the bottom of the tub: (half width, half
# length, middle z)
BODY = [(20.0, 33.0, -19.0), (24.0, 38.0, -20.0), (27.0, 41.0, -20.0), (28.6, 43.0, -20.0), (29.4, 44.0, -21.0),
        (29.4, 45.0, -21.0), (29.4, 45.0, -22.0), (28.4, 45.0, -22.0), (26.4, 43.0, -23.0), (23.4, 39.0, -24.0)]
TAIL = [(11.0, 10.0, -55.0), (10.0, 9.0, -58.0), (8.0, 7.4, -61.0), (6.0, 6.0, -63.0), (4.0, 4.4, -65.0), (2.4, 2.6, -66.0)]
HEAD = (0.0, 32.5, 4.0, 21.0, 15.5)           # x, y, z, how far it reaches across, and up
BACK = 17.0                                   # the deck of its back
BRIDGE = 19.0                                 # the floor of its head
GALLERY = 31.0                                # the gallery behind its eyes
CROWN = 46.0                                  # the deck inside its crown
DOORWAY = (-20.0, -12.0)                      # its side doors, along z


def _ring_at(y: float) -> Optional[Tuple[float, float, float]]:
    j = int((y - SEABED) // 2.0)
    return BODY[j] if 0 <= j < len(BODY) else None


def _in_ring(x: float, z: float, ring: Tuple[float, float, float], less: float = 0.0) -> bool:
    a, c, mid = ring
    return ((abs(x) / max(0.5, a - less)) ** 2.3 + (abs(z - mid) / max(0.5, c - less)) ** 2.3) <= 1.0


def _head_r(y: float) -> float:
    """How far the head reaches at height y: rounder than a ball, so it has
    room in it, and a neck that does not pinch it."""
    t = abs(y - HEAD[1]) / HEAD[4]
    if t >= 1.0:
        return 0.0
    r = HEAD[3] * (1.0 - t ** 2.6) ** (1.0 / 2.6)
    return max(r, 17.0) if y < 25.0 else r


def _tone(level: int, x: float, z: float) -> str:
    """The duck's yellow: deeper, and warmer, on the sides that are turned from
    the light ((x, z) is the way a side faces)."""
    return (DUCK_DUSK if 0.4 * x + 0.92 * z < 0.1 * math.hypot(x, z) else DUCK)[level]


def _duck(isle: Isle) -> None:
    """The rubber duck, run aground in the middle of the bath, and what the
    pirates have made of it: an engine room in its belly with a door in each
    side and a stair down to the pipes, a stair up into its head (the bridge),
    the mouth open onto its bill, a gallery to look out of its eyes from, and
    on the very top, inside its paper-party crown of gold, the altar."""
    b = isle.b
    m = Mass((2.0, 2.0, 2.0), (-40.0, SEABED, -72.0))

    def body(x: float, y: float, z: float) -> Optional[str]:
        ring = _ring_at(y)
        if ring is None or not _in_ring(x, z, ring):
            return None
        if y > 15.0:
            return DUCK[3 if int((z + 90.0 + abs(x) * 0.5) // 6.0) % 2 else 2]    # feathers, more or less
        return _tone(0 if y < 1.0 else (1 if y < 9.0 else 2), x / ring[0], (z - ring[2]) / ring[1])

    def wing(x: float, y: float, z: float) -> Optional[str]:
        # folded along its side, over the door like an awning, the tips up
        j = (y - 10.0) / 2.0
        z0, z1 = (-50.0, -10.0) if j < 1 else ((-54.0, -6.0) if j < 2 else (-58.0, -8.0))
        ring = _ring_at(y)
        if ring is None or not z0 <= z <= z1:
            return None
        lift = 3.2 if z > -46.0 else 2.2
        return DUCK[3 if y > 13.0 else 2] if _in_ring(x, z, ring, -lift) and not _in_ring(x, z, ring, 0.4) else None

    def tail(x: float, y: float, z: float) -> Optional[str]:
        j = int((y - BACK) // 2.0)
        if not 0 <= j < len(TAIL):
            return None
        a, c, mid = TAIL[j]
        return _tone(3 if j > 2 else 2, x / a, (z - mid) / c) if (x / a) ** 2 + ((z - mid) / c) ** 2 <= 1.0 else None

    def head(x: float, y: float, z: float) -> Optional[str]:
        if math.hypot(x, z - HEAD[2]) > _head_r(y):
            return None
        if 25.0 < y < 31.0 and 15.0 < abs(x) and 8.0 < z:
            return "#ffa04a"                                              # its cheeks
        return _tone(1 if y < 23.0 else (2 if y < 39.0 else 3), x, z - HEAD[2])

    m.fill(-32.0, 32.0, SEABED, BACK, -70.0, 26.0, body)
    m.fill(-34.0, 34.0, 9.0, 15.0, -60.0, -4.0, wing, over=False)
    m.fill(-14.0, 14.0, BACK, 29.0, -72.0, -44.0, tail)
    m.fill(-22.0, 22.0, BACK, 48.0, -18.0, 26.0, head)

    # ---- its belly: the engine room
    m.cut(-30.0, 30.0, FLOOR, 13.0, -60.0, 12.0, lambda x, y, z: _in_ring(x, z, _ring_at(y), 4.2))
    m.cut(-34.0, 34.0, FLOOR, 11.0, DOORWAY[0], DOORWAY[1])
    # portholes either side of the doors
    for z0 in (-36.0, -2.0):
        m.cut(-34.0, 34.0, 5.0, 9.0, z0, z0 + 4.0)
    # the well of the stair down to the pipes
    m.cut(DUCK_STAIR[0], DUCK_STAIR[1], SEABED, FLOOR, WELLS[2][2], WELLS[2][3])
    # the hatch in its back the stair to the bridge goes up through
    m.cut(-4.0, 4.0, 13.0, BACK, -30.0, -8.0)

    # ---- its head: the bridge below, the gallery above it, open to each other
    m.cut(-20.0, 20.0, BRIDGE, 43.0, -16.0, 24.0, lambda x, y, z: math.hypot(x, z - HEAD[2]) <= _head_r(y) - 3.4)
    m.cut(-4.0, 4.0, BACK, BRIDGE, -18.0, -6.0)
    m.cut(-8.0, 8.0, BRIDGE, 29.0, -18.0, -8.0)                     # under the nape
    m.cut(-6.0, 6.0, BRIDGE, 29.0, 16.0, 28.0)                      # the mouth
    for sgn in (1.0, -1.0):
        # the stairs up either side, the eyes, a little window behind each eye
        for k in range(8):
            z0 = -4.0 + 2.0 * k
            m.cut(sgn * 6.0, sgn * 14.0, BRIDGE + 1.5 * (k + 1) - 1.0, BRIDGE + 1.5 * (k + 1) + 9.0, z0, z0 + 2.0)
        m.cut(sgn * 8.0, sgn * 16.0, 33.0, 41.0, 12.0, 28.0)
        m.cut(sgn * 14.0, sgn * 26.0, 33.0, 39.0, 0.0, 4.0)
    m.fill(-18.0, 18.0, GALLERY - 2.0, GALLERY, 12.0, 24.0,
           lambda x, y, z: PLANKS[0] if math.hypot(x, z - HEAD[2]) <= _head_r(y) - 3.4 else None)
    # the way out at the top, through the crown's deck
    m.cut(-4.0, 4.0, 39.0, 48.0, -8.0, 10.0)
    m.cut(-22.0, 22.0, 43.0, 49.0, -18.0, 26.0)                     # flat under the crown's deck
    m.lay(b, decal="bathtub_feather", cap=(6, 5, 6))

    _duck_face(isle)
    _duck_stairs(isle)
    _duck_dressed(isle)
    _crown(isle)


def _duck_dressed(isle: Isle) -> None:
    """What the crews have hung on the outside of it: brass round its
    portholes, its name along each side, feathers' tips below its wings,
    buttons for fenders -- and the medal it won, whatever for."""
    b = isle.b
    for sgn in (1.0, -1.0):
        out, back = ("x+", "x-") if sgn > 0 else ("x-", "x+")
        for zc in (-34.0, 0.0):
            x = wall(b, sgn * 50.0, 4.0, zc, back)
            b.add("torus", [x + sgn * 0.1, 7.0, zc], [6.8, 6.0, 6.8], BRASS, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
            for k in range(6):
                a = k * math.tau / 6.0
                b.sphere([x + sgn * 0.6, 7.0 + math.sin(a) * 2.7, zc + math.cos(a) * 2.7], [0.5, 0.5, 0.5], GOLD[2], material="metal", collide=False)
        # the name, on a plank
        x = wall(b, sgn * 50.0, 5.4, -25.6, back)
        words(b, x, 4.6, -25.8, 10.4, 2.4, "KING OF THE BATH", out, "#fff6e2", "#a8432a", t=0.34, collide=True)
        # the tips of its wings' feathers, hanging clear of the door
        for k in range(10):
            z0 = -49.0 + k * 4.0
            if -21.0 < z0 + 2.0 < -11.0:
                continue
            x = wall(b, sgn * 50.0, 10.0, z0 + 2.0, back)
            long = 2.2 + 0.7 * (k % 2)
            box(b, x, x - sgn * 1.2, 9.0 - long, 9.0, z0 + 0.2, z0 + 3.8, DUCK[3 if k % 2 else 2])
            box(b, x, x - sgn * 1.2, 9.0 - long - 0.8, 9.0 - long, z0 + 1.0, z0 + 3.0, DUCK[3 if k % 2 else 2])
        # buttons on strings along the waterline
        for k, zc in enumerate((-46.0, -40.0, -6.6, 7.4)):
            x = wall(b, sgn * 50.0, 1.4, zc, back)
            b.cyl([x + sgn * 0.3, 1.4, zc], [3.4, 0.6, 3.4], TOYS[(k * 2 + (0 if sgn > 0 else 3)) % 7], r=[0.0, 0.0, math.pi / 2.0], collide=False)
            b.cyl([x + sgn * 0.5, 1.4, zc], [2.2, 0.5, 2.2], WHITE, r=[0.0, 0.0, math.pi / 2.0], collide=False)
            box(b, x, x + sgn * 0.14, 3.0, 8.9, zc - 0.1, zc + 0.1, ROPE, collide=False)
    # the medal on its chest, on a ribbon
    z = wall(b, 0.0, 6.0, 60.0, "z-")
    for sgn in (1.0, -1.0):
        b.box([sgn * 2.0, 11.0, z + 0.2], [2.0, 6.0, 0.3], "#e8322c" if sgn > 0 else "#2f6fd8", r=[0.0, 0.0, -sgn * 0.42], collide=False)
    b.cyl([0.0, 5.4, z + 0.4], [8.0, 0.8, 8.0], GOLD[0], r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    b.cyl([0.0, 5.4, z + 0.8], [6.6, 0.4, 6.6], GOLD[2], r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    picture(b, 0.0, 5.4, z + 0.96, 4.6, 4.6, "em_pb_bubble", "z+", GOLD[2], t=0.1, alpha=-1.0)


def _duck_face(isle: Isle) -> None:
    """Its bill, open wide enough to walk out along, and its eyes."""
    b = isle.b
    m = Mass((2.0, 2.0, 2.0), (-40.0, SEABED, -72.0))
    for y0, w, z0, z1, c in ((13.0, 4.0, 18.0, 34.0, 2), (15.0, 8.0, 18.0, 40.0, 0), (17.0, 10.0, 20.0, 44.0, 0)):
        for z in range(int(z0), int(z1), 2):
            tip = 1.0 - max(0.0, (z + 2.0 - (z1 - 8.0)) / 8.0) ** 2 * 0.55
            half = 2.0 * round(w * tip / 2.0)
            m.fill(-half, half, y0, y0 + 2.0, z, z + 2.0, BEAK[c])
    for y0, w, z0, z1, c in ((29.0, 10.0, 20.0, 42.0, 1), (31.0, 10.0, 20.0, 40.0, 1), (33.0, 6.0, 22.0, 32.0, 1)):
        for z in range(int(z0), int(z1), 2):
            tip = 1.0 - max(0.0, (z + 2.0 - (z1 - 8.0)) / 8.0) ** 2 * 0.55
            half = 2.0 * round(w * tip / 2.0)
            m.fill(-half, half, y0, y0 + 2.0, z, z + 2.0, lambda x, y, zz: None if math.hypot(x, zz - HEAD[2]) < _head_r(y) else BEAK[c])
    m.lay(b)


def _duck_stairs(isle: Isle) -> None:
    b = isle.b
    # from the engine room to the bridge: open treads on two stringers
    n = 15
    for k in range(n):
        z0 = -36.0 + 2.0 * k
        top = FLOOR + (k + 1) * 18.0 / n
        if k < 6:
            box(b, -4.0, 4.0, FLOOR, top, z0, z0 + 2.0, PLANKS[k % 3])
        else:
            box(b, -4.0, 4.0, top - 0.8, top, z0, z0 + 2.0, PLANKS[k % 3])
    # ... and from the bridge to the gallery, one either side
    for sgn in (1.0, -1.0):
        for k in range(10):
            z0 = -4.0 + 1.6 * k
            top = BRIDGE + (k + 1) * 1.2
            box(b, sgn * 6.0, sgn * 14.0, BRIDGE if k < 5 else top - 0.8, top, z0, z0 + 1.6, PLANKS[k % 3])
    # ... and from the gallery, back under the crown's deck and up through it
    n = 12
    for k in range(n):
        z1 = 12.0 - 1.6 * k
        top = GALLERY + (k + 1) * 15.0 / n
        box(b, -4.0, 4.0, top - 0.8, top, z1 - 1.6, z1, PLANKS[k % 3])
    # down to the pipes: solid where it stands in the bilge, open treads over
    # the way through to the south
    n = 15
    for k in range(n):
        top = FLOOR - (k + 1) * 18.0 / n
        z1 = 12.0 - k * 20.0 / n
        box(b, -4.0, 4.0, top - 0.8 if top > -8.4 else PIPE, top, z1 - 20.0 / n, z1, COPPER[k % 2], studs=True)


def _crown(isle: Isle) -> None:
    """The gold crown it wears, big enough to stand a crew in, and the altar
    in it: a golden duckling with room for an idol on its back."""
    b = isle.b

    def oct_(x: float, z: float) -> float:
        z -= HEAD[2]
        return max(abs(x), abs(z), (abs(x) + abs(z)) * 0.74)
    m = Mass((2.0, 2.0, 2.0), (-24.0, 41.0, -20.0))

    def fur(x: float, y: float, z: float) -> Optional[str]:
        if math.hypot(x, z - HEAD[2]) <= _head_r(y) or oct_(x, z) > 21.4:
            return None
        return "#2a2a34" if (int(x + 40.0) * 7 + int(z + 40.0) * 5) % 22 == 0 else "#ffffff"
    m.fill(-24.0, 24.0, 41.0, 43.0, -20.0, 28.0, fur)
    m.lay(b)
    m = Mass((2.0, 3.0, 2.0), (-24.0, 43.0, -20.0))
    m.fill(-24.0, 24.0, 43.0, CROWN, -20.0, 28.0,
           lambda x, y, z: (GOLD[1] if oct_(x, z) > 15.4 else "#d8283c") if oct_(x, z) < 19.6 else None)
    m.cut(-4.0, 4.0, 43.0, CROWN, -8.0, 10.0)
    m.lay(b)
    m = Mass((2.0, 2.0, 2.0), (-24.0, CROWN, -20.0))

    def points(x: float, y: float, z: float) -> Optional[str]:
        r = oct_(x, z)
        if not 17.4 < r < 19.6:
            return None
        a = math.atan2(x, z - HEAD[2])
        w = abs(((a / math.tau * 8.0) % 1.0) - 0.5) * 2.0           # 1 at a point's middle, 0 between two
        return GOLD[0 if y < 50.0 else 2] if y < 48.5 + 8.0 * max(0.0, w - 0.32) else None
    m.fill(-24.0, 24.0, CROWN, 56.0, -20.0, 28.0, points)
    m.lay(b, material="metal")
    # jewels round it, one to a point and one between
    for k in range(16):
        a = k * math.tau / 16.0
        dx, dz = math.sin(a), math.cos(a)
        r = 19.7 / max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * 0.74)
        big = k % 2 == 0
        size = 2.6 if big else 1.6
        b.box([dx * (r - 0.3), 48.0 if big else 47.0, HEAD[2] + dz * (r - 0.3)], [size, size, size],
              ("#e8283c", "#2f9cf0", "#3fd07a", "#ff6fd0")[(k // 2) % 4] if big else "#ffffff")
    # ---- the altar: two steps, and a gold duckling to stand the idol on
    y, z = CROWN, 15.0
    box(b, -4.6, 4.6, y, y + 0.8, z - 4.6, z + 4.4, GOLD[1], studs=True)
    box(b, -3.2, 3.2, y + 0.8, y + 1.6, z - 3.6, z + 3.4, GOLD[2], studs=True)
    box(b, -1.7, 1.7, y + 1.6, y + 3.2, z - 2.6, z + 1.8, GOLD[0], material="metal")
    box(b, -1.2, 1.2, y + 3.2, y + 4.0, z - 2.7, z - 2.0, GOLD[0], material="metal")
    box(b, -1.3, 1.3, y + 2.8, y + 5.6, z + 1.8, z + 4.0, GOLD[0], material="metal")
    box(b, -0.8, 0.8, y + 3.7, y + 4.4, z + 4.0, z + 5.2, BEAK[0])
    for sgn in (1.0, -1.0):
        b.box([sgn * 1.34, y + 4.8, z + 3.2], [0.2, 0.7, 0.7], "#1a1a24", collide=False)
        # a brazier either side of it, burning bath salts
        b.cyl([sgn * 8.0, y + 1.5, z], [1.6, 3.0, 1.6], GOLD[1], material="metal")
        b.cyl([sgn * 8.0, y + 3.3, z], [2.6, 0.7, 2.6], GOLD[0], material="metal")
        b.cone([sgn * 8.0, y + 4.7, z], [1.8, 2.2, 1.8], "#ff7ac0" if sgn < 0 else "#7ad8ff", material="neon", collide=False)
    b.mark("idol", 0.0, y + 3.3, z - 0.4)
    # the mast behind it, for the King's own flag
    b.cyl([0.0, y + 10.6, -15.0], [0.8, 21.2, 0.8], STICK[0])
    b.sphere([0.0, y + 21.6, -15.0], [1.6, 1.6, 1.6], GOLD[0], material="metal")


def _duck_eyes(isle: Isle) -> None:
    """Its eyes, to be looked out of: a white rim, and the pupil a pane so dark
    nobody can see in.  (They blink: a rig.)"""
    b = isle.b
    for sgn in (1.0, -1.0):
        x0, x1, y0, y1, z0, z1 = 8.06, 15.94, 33.06, 40.94, 22.0, 23.46
        for a, c, d, e in ((x0 - 1.4, x1 + 1.4, y0 - 1.4, y0), (x0 - 1.4, x1 + 1.4, y1, y1 + 1.4), (x0 - 1.4, x0, y0, y1), (x1, x1 + 1.4, y0, y1)):
            box(b, sgn * a, sgn * c, d, e, z0, z1, WHITE)
        # the socket behind the rim, out to where the head curves away from it
        box(b, sgn * x1, sgn * (x1 + 1.24), y0 - 1.3, y1 + 1.3, 13.1, z0, DUCK[2])
        box(b, sgn * x0, sgn * x1, y0 - 1.3, y0 - 0.1, 14.1, z0, DUCK[2])
        box(b, sgn * x0, sgn * x1, y1 + 0.1, y1 + 1.3, 16.1, z0, DUCK[2])
        b.box([sgn * 12.0, 37.0, 22.7], [8.0, 8.0, 0.3], "#0c0c1a", alpha=0.72, collide=False)
        box(b, sgn * 9.2 if sgn > 0 else -11.6, sgn * 11.6 if sgn > 0 else -9.2, 38.2, 40.4, 22.86, 23.06, "#ffffff", collide=False)
        box(b, sgn * 13.6, sgn * 14.6, 34.4, 35.4, 22.86, 23.06, "#cfe8ff", collide=False)


def _duck_works(isle: Isle) -> None:
    """What makes it go: a boiler that burns bath salts, two flywheels (a rig),
    a shaft to the screw under its tail; and what the hands have about them."""
    b = isle.b
    F = FLOOR
    # the boiler, across the stern, its firebox and its chimney up into the tail
    lying_cyl(b, "x", 0.0, F + 5.6, -47.0, 9.4, 18.0, COPPER[0], material="metal")
    for x in (-8.0, -3.0, 3.0, 8.0):
        b.cyl([x, F + 5.6, -47.0], [9.9, 0.9, 9.9], BRASS, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    for x in (-6.4, 6.4):
        box(b, x - 1.4, x + 1.4, F, F + 1.9, -50.6, -43.4, "#8a4a36")
    box(b, -2.6, 2.6, F, F + 4.8, -43.4, -41.6, IRON, material="metal")
    box(b, -1.7, 1.7, F + 1.0, F + 3.6, -41.62, -41.4, "#ff9a2e", material="neon", collide=False)
    for k in range(4):
        box(b, -1.5 + k * 0.9, -1.2 + k * 0.9, F + 0.9, F + 3.7, -41.42, -41.2, "#2a2a30", collide=False)
    b.cyl([0.0, (F + 9.8 + 13.0) / 2.0, -47.0], [2.6, 13.0 - F - 9.8, 2.6], COPPER[1], material="metal")
    picture(b, 0.0, F + 6.6, -42.3, 4.2, 4.2, "bathtub_gauges", "z+", CHROME, t=0.3, collide=True)
    # the shaft out through the stern
    b.cyl([0.0, 3.0, -61.0], [2.2, 9.0, 2.2], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for sgn in (1.0, -1.0):
        # the flywheels' beds
        box(b, sgn * 12.0, sgn * 16.4, F, F + 1.2, -38.0, -28.0, IRON, material="metal")
        for z in (-36.6, -29.4):
            box(b, sgn * 12.2, sgn * 13.0, F + 1.2, F + 6.0, z - 0.5, z + 0.5, CHROME_DARK, material="metal")
        # the bunker, full of salts
        box(b, sgn * 7.4, sgn * 8.0, F, F + 2.2, -40.0, -36.0, PLANKS[1])
        box(b, sgn * 8.0, sgn * 11.4, F, F + 1.4, -40.0, -36.4, "#ff9ad0", studs=True)
        box(b, sgn * 8.6, sgn * 11.4, F + 1.4, F + 2.4, -40.0, -37.4, "#ffc4e4", studs=True)
        # forward: a bench, lockers, a hammock's posts, the rail round the well
        for z in (-5.6, 1.0, 7.4):
            b.cyl([sgn * 4.6, F + 1.9, z], [0.5, 3.8, 0.5], BRASS, material="metal")
        box(b, sgn * 4.45, sgn * 4.75, F + 3.3, F + 3.7, -5.6, 7.6, BRASS, material="metal")
        box(b, sgn * 14.6, sgn * 18.4, F, F + 2.6, -6.0, -1.0, PLANKS[1])
        box(b, sgn * 14.2, sgn * 18.6, F + 2.6, F + 3.0, -6.4, -0.6, STICK[0])
        for k in range(3):
            box(b, sgn * (9.0 + k * 2.2), sgn * (11.0 + k * 2.2), F, F + 5.6, 5.0 - k * 0.6, 6.8 - k * 0.6, CREW[sgn][0])
            box(b, sgn * (10.4 + k * 2.2), sgn * (10.7 + k * 2.2), F + 2.4, F + 3.2, 4.8 - k * 0.6, 5.0 - k * 0.6, BRASS, collide=False)
        isle.barrel(sgn * 16.4, -25.4, F, colour="#c8763c")
        # lamps
        for x, z in ((12.0, -16.0), (10.0, 0.0), (9.0, -34.0)):
            box(b, sgn * x - 0.08, sgn * x + 0.08, F + 9.6, 13.0, z - 0.08, z + 0.08, "#3a3a40", collide=False)
            box(b, sgn * x - 1.0, sgn * x + 1.0, F + 8.4, F + 9.7, z - 1.0, z + 1.0, "#ffe08a", material="neon", collide=False)
            box(b, sgn * x - 1.2, sgn * x + 1.2, F + 9.6, F + 10.0, z - 1.2, z + 1.2, BRASS, material="metal", collide=False)
    b.cyl([0.0, F + 1.9, -6.0], [0.5, 3.8, 0.5], BRASS, material="metal")
    box(b, -4.6, 4.6, F + 3.3, F + 3.7, -6.15, -5.85, BRASS, material="metal")


def _duck_bridge(isle: Isle) -> None:
    """Up in its head: the wheel between its eyes, the chart, the glass; a
    lantern of soap down the middle."""
    b = isle.b
    G = GALLERY
    # the wheel (its spokes turn: a rig), the binnacle
    box(b, -0.7, 0.7, G, G + 2.6, 19.4, 20.6, PLANKS[1])
    b.cyl([0.0, G + 3.5, 19.1], [1.0, 0.8, 1.0], BRASS, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    for sgn in (1.0, -1.0):
        # the gallery's rail over the bridge, open where the stairs come up
        box(b, sgn * 4.2, sgn * 5.8, G, G + 3.0, 12.0, 12.5, PLANKS[1])
        # sea chests and barrels under the stairs, a chart on its table
        box(b, sgn * 7.0, sgn * 12.6, BRIDGE, BRIDGE + 2.4, 5.4, 9.4, "#7a4a28")
        box(b, sgn * 6.9, sgn * 12.7, BRIDGE + 2.4, BRIDGE + 2.9, 5.3, 9.5, BRASS, material="metal")
        # a hammock's hooks, a lamp on each side wall of the mouth
        _fishlamp(b, sgn * 6.0, 26.0, 18.4, "x-" if sgn > 0 else "x+", "#ffe08a", 1.1)
    # the periscope, from between its eyes up through the crown
    b.cyl([0.0, 44.0, 21.0], [1.2, 17.0, 1.2], BRASS, material="metal")
    box(b, -0.7, 0.7, 51.2, 52.8, 20.0, 23.0, BRASS, material="metal")
    box(b, -0.5, 0.5, 51.5, 52.5, 23.0, 23.1, "#8ae4ff", collide=False)
    box(b, -1.5, 1.5, 35.4, 36.6, 20.0, 21.4, BRASS, material="metal")
    # the lantern
    box(b, -0.1, 0.1, 33.4, 43.0, 8.7, 8.9, ROPE, collide=False)
    b.sphere([0.0, 32.0, 8.8], [3.2, 3.2, 3.2], "#fff0b0", material="neon", collide=False)


def _duck_back(isle: Isle) -> None:
    """On its back: the hatch with its rail, the key it is wound up with (a
    rig, over a shaft that is solid), an awning each side, the ropes the
    washing hangs on."""
    b = isle.b
    Y = BACK
    b.cyl([0.0, Y + 0.6, -39.0], [5.0, 1.2, 5.0], CHROME, material="metal")
    b.cyl([0.0, Y + 3.6, -39.0], [1.7, 6.4, 1.7], CHROME_DARK, material="metal")
    for sgn in (1.0, -1.0):
        for z in (-30.6, -24.6, -18.6):
            b.cyl([sgn * 4.6, Y + 1.9, z], [0.5, 3.8, 0.5], TIMBER)
        box(b, sgn * 4.45, sgn * 4.75, Y + 3.2, Y + 3.5, -30.6, -18.4, ROPE)
        # steps up beside the hatch, under the nape
        box(b, sgn * 4.0, sgn * 8.0, Y, Y + 1.0, -17.8, -16.0, PLANKS[0], studs=True)
        # the awnings: a folded paper napkin on four matches
        c = CREW[sgn][0]
        x0, x1, z0, z1 = 9.4, 18.6, -34.0, -24.0
        for x in (x0 + 0.4, x1 - 0.4):
            for z in (z0 + 0.4, z1 - 0.4):
                b.cyl([sgn * x, Y + 4.4, z], [0.5, 8.8, 0.5], STICK[0])
        for k in range(5):
            za, zb = z0 - 0.4 + k * 2.16, z0 - 0.4 + (k + 1) * 2.16
            lift = (0.0, 0.5, 0.8, 0.5, 0.0)[k]
            box(b, sgn * (x0 - 0.5), sgn * (x1 + 0.5), Y + 8.8 + lift, Y + 9.2 + lift, za, zb, WHITE if k % 2 else c)
        for k in range(5):
            xa = x0 - 0.5 + k * 2.04
            for z in (z0 - 0.5, z1 + 0.42):
                box(b, sgn * xa, sgn * (xa + 2.04), Y + 7.6, Y + 9.0, z, z + 0.1, c if k % 2 else WHITE, collide=False)
        isle.crates(sgn * 14.6 - 1.7, -31.6, Y, 3)
        isle.barrel(sgn * 11.6, -26.4, Y, colour="#c8763c")
        # toy guns run out over its sides
        for z, x in ((-20.0, 19.0),):
            box(b, sgn * (x - 1.6), sgn * (x + 1.4), Y, Y + 1.4, z - 1.2, z + 1.2, TOYS[0 if sgn < 0 else 4])
            b.cyl([sgn * (x + 1.4), Y + 2.2, z], [1.5, 4.4, 1.5], IRON, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
            box(b, sgn * (x - 0.8), sgn * (x + 3.6), Y + 1.5, Y + 2.9, z - 0.6, z + 0.6, IRON, alpha=0.0)


def _sill_steps(isle: Isle) -> None:
    """The way up to the window sill, for anybody who has looked at the tap and
    thought about it: two bottle caps and a jump."""
    b = isle.b
    for sgn in (1.0, -1.0):
        b.cyl([sgn * 9.8, SPOUT_TOP + 1.4, -127.8], [4.4, 2.8, 4.4], TOYS[2])
        b.cyl([sgn * 9.8, SPOUT_TOP + 4.4, -129.2], [4.0, 3.2, 4.0], TOYS[6])
    words(b, 40.0, 74.2, -138.4, 7.0, 3.0, "CAT. DO NOT.", "z+", "#fff6e2", "#d8322c", t=0.3, collide=True)


# ================================================================ the U-bend
def _fishlamp(b: ArenaArea, x: float, y: float, z: float, face: str, colour: str, s: float = 1.0) -> None:
    """A glow-fish toy on a bracket, its back to the wall behind it: what
    everybody down here hangs up to see by."""
    ox, oz = {"z+": (0.0, 1.0), "z-": (0.0, -1.0), "x+": (1.0, 0.0), "x-": (-1.0, 0.0)}[face]
    long_x = face in ("z+", "z-")

    def at(along: float, out: float, up: float, w: float, h: float, t: float, c: str, **kw: Any) -> None:
        px, pz = (x + along * s, z + oz * out * s) if long_x else (x + ox * out * s, z + along * s)
        size = [w * s, h * s, t * s] if long_x else [t * s, h * s, w * s]
        b.box([px, y + up * s, pz], size, c, collide=False, **kw)
    at(0.0, 0.25, 0.0, 0.5, 0.5, 0.5, CHROME_DARK, material="metal")
    at(0.0, 0.9, 0.0, 2.6, 1.7, 0.8, colour, material="neon")
    at(-1.7, 0.9, 0.0, 0.8, 2.2, 0.5, colour)
    at(0.1, 0.9, 1.1, 1.3, 0.5, 0.4, colour)
    at(0.75, 1.34, 0.3, 0.42, 0.42, 0.12, "#1a2030")


def _pipes(isle: Isle) -> None:
    """Under the tub, the way the water goes: copper pipes wide enough for a
    crew, from the soap and the sponges at each side to the chamber under the
    plughole, the bilge under the duck and the joint under the book.  Bone
    dry but for the trickle down the middle, lit with glow-fish, and full of
    everything that ever went down a plughole."""
    b = isle.b
    rooms: List[Tuple[Rect, float]] = [(DRAIN, DRAIN_FLOOR), (BILGE, PIPE), (JOINT, PIPE), (MAIN_N, PIPE), (MAIN_S, PIPE)]
    for r in (NORTH_ARM, SOUTH_ARM):
        rooms += [(r, PIPE), (mirror(r), PIPE)]
    stairs = [SOAP_STAIR, mirror(SOAP_STAIR), SPONGE_STAIR, mirror(SPONGE_STAIR)]
    # ---- the pipes' walls: whatever is within two of a room and in none
    m = Mass((2.0, 14.5, 2.0), (-100.0, -20.5, -110.0))
    inside = [r for r, _ in rooms] + stairs
    for r in inside:
        m.fill(r[0] - 2.0, r[1] + 2.0, -20.5, BASE, r[2] - 2.0, r[3] + 2.0, lambda x, y, z: COPPER[int(abs(x) // 10 + abs(z) // 10) % 2])
    for r in inside:
        m.cut(r[0], r[1], -20.5, BASE, r[2], r[3])
    m.lay(b, studs=False)
    # ---- floors, and a skin of copper overhead
    for k, (r, y) in enumerate(rooms):
        slab(b, r, y, 1.5, "#a8643a" if k % 2 else "#b06c40", studs=True)
    holes = [WELLS[0], mirror(WELLS[0]), WELLS[1], mirror(WELLS[1]), WELLS[2], PLUGHOLE]
    for r in inside:
        mine = [h for h in holes if h[0] < r[1] and h[1] > r[0] and h[2] < r[3] and h[3] > r[2]]
        for piece in carve(r, mine):
            slab(b, piece, BASE, 0.4, COPPER[2])
    # ---- the stairs up out of them
    for sgn in (1.0, -1.0):
        flight(b, "x", sgn * SOAP_STAIR[0], sgn * SOAP_STAIR[1], SOAP_STAIR[2], SOAP_STAIR[3], PIPE, FLOOR, COPPER[1],
               fill=PIPE - 1.5, rise=1.2, studs=True)
        flight(b, "x", sgn * SPONGE_STAIR[0], sgn * SPONGE_STAIR[1], SPONGE_STAIR[2], SPONGE_STAIR[3], PIPE, FLOOR, COPPER[1],
               fill=PIPE - 1.5, rise=1.2, studs=True)

    # ---- the rings the lengths of pipe are joined with, the trickle, the lamps
    def ring(x: float, z: float, axis: str, half: float) -> None:
        for s in (1.0, -1.0):
            if axis == "x":
                box(b, x - 0.7, x + 0.7, PIPE, BASE - 0.4, z + s * half, z + s * (half - 0.9), BRASS, material="metal")
            else:
                box(b, x + s * half, x + s * (half - 0.9), PIPE, BASE - 0.4, z - 0.7, z + 0.7, BRASS, material="metal")
        if axis == "x":
            box(b, x - 0.7, x + 0.7, BASE - 1.2, BASE - 0.4, z - half + 0.9, z + half - 0.9, BRASS, material="metal")
        else:
            box(b, x - half + 0.9, x + half - 0.9, BASE - 1.2, BASE - 0.4, z - 0.7, z + 0.7, BRASS, material="metal")
    glow = ("#4af0e0", "#ffb02e", "#ff7ac0", "#8aff6a")
    for sgn in (1.0, -1.0):
        zn, zs = (NORTH_ARM[2] + NORTH_ARM[3]) / 2.0, (SOUTH_ARM[2] + SOUTH_ARM[3]) / 2.0
        for x in (24.0, 36.0, 48.0):
            ring(sgn * x, zn, "x", 6.0)
        for x in (20.0, 34.0, 48.0, 62.0):
            ring(sgn * x, zs, "x", 6.0)
        for k, x in enumerate((21.0, 30.0, 39.0)):
            _fishlamp(b, sgn * x, -10.2, NORTH_ARM[2 + k % 2], "z+" if k % 2 == 0 else "z-", glow[k % 4], 1.2)
        for k, x in enumerate((27.0, 41.0, 53.0)):
            _fishlamp(b, sgn * x, -10.2, SOUTH_ARM[2 + k % 2], "z+" if k % 2 == 0 else "z-", glow[(k + 1) % 4], 1.2)
        box(b, sgn * NORTH_ARM[0], sgn * NORTH_ARM[1], PIPE, PIPE + 0.07, zn - 1.6, zn + 1.6, "#5ed8e8", material="glass",
            alpha=0.55, collide=False)
        box(b, sgn * SOUTH_ARM[0], sgn * SOUTH_ARM[1], PIPE, PIPE + 0.07, zs - 1.6, zs + 1.6, "#5ed8e8", material="glass",
            alpha=0.55, collide=False)
        # verdigris where it has been dripping
        for x, z, w in ((29.0, NORTH_ARM[3], 5.0), (44.0, NORTH_ARM[2], 4.0), (52.0, SOUTH_ARM[3], 5.0), (24.0, SOUTH_ARM[2], 4.0)):
            s = 1.0 if z in (NORTH_ARM[2], SOUTH_ARM[2]) else -1.0
            box(b, sgn * (x - w / 2), sgn * (x + w / 2), PIPE + 1.0, BASE - 0.4, z, z + s * 0.12, VERDIGRIS, collide=False)
    for z, half in ((-62.0, 6.0), (-49.0, 6.0), (18.0, 6.0), (30.0, 6.0), (42.0, 6.0), (55.0, 6.0)):
        ring(0.0, z, "z", half)
    for k, z in enumerate((-56.0, 24.0, 36.0, 49.0)):
        _fishlamp(b, 6.0 if k % 2 else -6.0, -10.2, z, "x-" if k % 2 else "x+", glow[k % 4], 1.2)
    box(b, -1.6, 1.6, PIPE, PIPE + 0.07, MAIN_S[2] - 1.0, MAIN_S[3], "#5ed8e8", material="glass", alpha=0.55, collide=False)
    box(b, -1.6, 1.6, PIPE, PIPE + 0.07, MAIN_N[2], MAIN_N[3], "#5ed8e8", material="glass", alpha=0.55, collide=False)

    _lost(isle)
    _drain(isle)
    _bilge(isle)


def _lost(isle: Isle) -> None:
    """Along the arms, what went down the plughole."""
    b = isle.b
    zn, zs = (NORTH_ARM[2] + NORTH_ARM[3]) / 2.0, (SOUTH_ARM[2] + SOUTH_ARM[3]) / 2.0
    for sgn in (1.0, -1.0):
        # the ring somebody still has not stopped looking for: an arch over the
        # pipe, its stone at the top
        x = sgn * 33.0
        b.add("torus", [x, PIPE + 4.6, zn], [10.6, 5.6, 10.6], GOLD[0], r=[0.0, 0.0, math.pi / 2.0], collide=False,
              material="metal")
        box(b, x - 0.6, x + 0.6, -7.6, BASE - 0.4, zn - 0.6, zn + 0.6, GOLD[1], material="metal", collide=False)
        b.add("gem", [x, PIPE + 8.6, zn], [3.0, 2.0, 3.0], "#8af0ff" if sgn > 0 else "#ff9ad8", collide=False, material="glass",
              alpha=0.92)
        # hairgrips against the wall, a lolly stick shelf with marbles on it
        for k in range(3):
            z = NORTH_ARM[3] - 0.7 - k * 0.5
            box(b, sgn * (41.0 + k * 0.9), sgn * (41.5 + k * 0.9), PIPE, PIPE + 7.0 - k * 0.7, z - 0.25, z + 0.25,
                ("#2a2e36", "#ff6fb0", "#3f9cf0")[k], material="metal")
        for k, c in enumerate(("#ff5a5a", "#4ac0f0", "#8aff6a")):
            b.sphere([sgn * (24.6 + k * 2.6), PIPE + 1.3, NORTH_ARM[2] + 1.5], [2.6, 2.6, 2.6], c, material="glass", alpha=0.85)
        # pennies: one lying, a stack to stand on, one leaning
        b.cyl([sgn * 28.0, PIPE + 0.3, SOUTH_ARM[3] - 2.6], [4.6, 0.6, 4.6], "#c87a44", material="metal")
        for k in range(4):
            b.cyl([sgn * (58.4 + (k % 2) * 0.4), PIPE + 0.4 + k * 0.8, SOUTH_ARM[2] + 2.6], [4.4, 0.8, 4.4],
                  ("#c87a44", "#d8dfe4", "#e8b84a", "#c87a44")[k], material="metal")
        b.cyl([sgn * 37.0, PIPE + 2.6, SOUTH_ARM[2] + 0.9], [5.2, 0.6, 5.2], "#d8dfe4", material="metal", collide=False,
              r=[math.pi / 2.0 - 0.18, 0.0, 0.0])
        # building bricks, the kind you only ever find with a bare foot
        for x0, y0, z0, c in ((43.0, 0.0, 0.0, 0), (46.4, 0.0, 0.4, 4), (44.6, 1.4, 0.2, 2)):
            box(b, sgn * x0, sgn * (x0 + 3.2), PIPE + y0, PIPE + y0 + 1.4, SOUTH_ARM[3] - 3.4 + z0, SOUTH_ARM[3] - 1.2 + z0 * 0.5,
                TOYS[c], studs=True)
        # a toothpaste cap, a comb with teeth missing
        b.cyl([sgn * 22.6, PIPE + 1.2, SOUTH_ARM[3] - 1.9], [2.8, 2.4, 2.8], "#ffffff")
        b.cyl([sgn * 47.5, PIPE + 1.4, NORTH_ARM[3] - 2.0], [3.0, 2.8, 3.0], "#ff9a24")


def _drain(isle: Isle) -> None:
    """The chamber under the plughole: the bathwater coming down through the
    middle of it (the falls are a rig) into its sump, the ledge round it, a
    hoard of lost things in one corner -- and in the other, behind its bars,
    the Clog."""
    b = isle.b
    x0, x1, z0, z1 = DRAIN
    # the ledge at the pipes' level, a step, the sump
    for r, y in (((x0, x1, z0, z0 + 4.0), PIPE), ((x0, x1, z1 - 4.0, z1), PIPE), ((x0, x0 + 4.0, z0 + 4.0, z1 - 4.0), PIPE),
                 ((x1 - 4.0, x1, z0 + 4.0, z1 - 4.0), PIPE), ((x0 + 4.0, x1 - 4.0, z0 + 4.0, z0 + 6.4), PIPE - 1.0),
                 ((x0 + 4.0, x1 - 4.0, z1 - 6.4, z1 - 4.0), PIPE - 1.0), ((x0 + 4.0, x0 + 6.4, z0 + 6.4, z1 - 6.4), PIPE - 1.0),
                 ((x1 - 6.4, x1 - 4.0, z0 + 6.4, z1 - 6.4), PIPE - 1.0)):
        box(b, r[0], r[1], DRAIN_FLOOR, y, r[2], r[3], COPPER[1] if y == PIPE else COPPER[0], studs=True)
    isle.water((x0 + 6.4, x1 - 6.4, z0 + 6.4, z1 - 6.4), DRAIN_FLOOR, top=DRAIN_FLOOR + 1.1, colour="#2ac0dc", alpha=0.5)
    # the plughole's chrome throat
    px0, px1, pz0, pz1 = PLUGHOLE
    for r in ((px0 - 1.2, px0, pz0 - 1.2, pz1 + 1.2), (px1, px1 + 1.2, pz0 - 1.2, pz1 + 1.2), (px0, px1, pz0 - 1.2, pz0),
              (px0, px1, pz1, pz1 + 1.2)):
        box(b, r[0], r[1], BASE - 1.8, BASE - 0.4, r[2], r[3], CHROME, material="metal")
        box(b, r[0], r[1], SEABED, SEABED + 0.5, r[2], r[3], CHROME, material="metal")
    # the hoard: coins heaped in tiers, a crown, a watch, a pearl earring
    for w, d, h0, h, c in ((9.0, 4.0, 0.0, 0.8, 1), (6.4, 3.4, 0.8, 1.6, 0), (3.6, 2.6, 1.6, 2.4, 2)):
        box(b, x1 - w, x1, PIPE + h0, PIPE + h, z0, z0 + d, GOLD[c], material="metal", studs=True)
    b.sphere([x1 - 10.6, PIPE + 1.2, z0 + 2.2], [2.4, 2.4, 2.4], "#fff6ee")
    b.cyl([x1 - 10.6, PIPE + 2.5, z0 + 2.2], [0.7, 0.5, 0.7], GOLD[0], material="metal", collide=False)
    # the watch, stopped at bath time
    b.cyl([x1 - 0.7, PIPE + 5.4, z1 - 10.0], [6.4, 1.0, 6.4], CHROME, material="metal", r=[0.0, 0.0, math.pi / 2.0], collide=False)
    b.box([x1 - 0.8, PIPE + 5.4, z1 - 10.0], [4.4, 4.4, 1.6], WHITE, decal="bathtub_clock", r=[0.0, -math.pi / 2.0, 0.0])
    for y0, y1 in ((0.0, 2.6), (8.2, 10.6)):
        box(b, x1 - 1.0, x1, PIPE + y0, PIPE + y1, z1 - 11.2, z1 - 8.8, "#8a4a2a")
    # the Clog's corner: a barred arch
    for k in range(5):
        x = x0 + 1.4 + k * 2.2
        b.cyl([x, (PIPE + BASE - 0.4) / 2.0, z0 + 4.6], [0.6, BASE - 0.4 - PIPE, 0.6], CHROME_DARK, material="metal")
    box(b, x0 + 0.4, x0 + 11.4, PIPE + 7.6, PIPE + 8.4, z0 + 4.2, z0 + 5.0, CHROME_DARK, material="metal")
    words(b, x0 + 6.0, PIPE + 5.8, z0 + 4.84, 6.4, 1.8, "DO NOT FEED THE CLOG", "z+", "#ffd52e", "#3a1a1a", t=0.2)
    for k, (x, z, f) in enumerate(((x0, -76.0, "x+"), (x1, -78.0, "x-"), (0.0, z0, "z+"), (12.0, z1, "z-"), (-12.0, z1, "z-"))):
        _fishlamp(b, x, -9.6, z, f, ("#4af0e0", "#ff7ac0", "#ffb02e", "#8aff6a", "#4af0e0")[k], 1.6)


def _bilge(isle: Isle) -> None:
    """The bilge under the duck: the round squeaker in its belly overhead,
    bath-salt barrels, and the way up; and the joint under the book."""
    b = isle.b
    x0, x1, z0, z1 = BILGE
    # the squeaker, overhead
    b.cyl([0.0, BASE - 0.7, -26.0], [11.0, 0.7, 11.0], DUCK[2], collide=False)
    b.cyl([0.0, BASE - 1.1, -26.0], [7.0, 0.5, 7.0], DUCK[0], collide=False)
    b.cyl([0.0, BASE - 1.4, -26.0], [2.0, 0.4, 2.0], "#4a3a1a", collide=False)
    box(b, -6.0, 6.0, BASE - 2.4, BASE - 0.4, z0 - 0.8, z0, BRASS, material="metal")
    words(b, 0.0, BASE - 1.4, z0, 10.0, 1.7, "SQUEAKER - KEEP CLEAR", "z+", "#ffd52e", "#5a2a10")
    for sgn in (1.0, -1.0):
        for k, (x, z) in enumerate(((13.4, -40.0), (13.4, -36.4), (10.4, -41.4), (13.4, -8.0))):
            isle.barrel(sgn * x, z, PIPE, colour=("#c8763c", "#8a5a34")[k % 2])
        # salts in a crate, pink as anything
        box(b, sgn * 9.0, sgn * 14.6, PIPE, PIPE + 2.0, -31.0, -26.0, PLANKS[1])
        for k in range(5):
            b.box([sgn * (10.2 + (k % 3) * 1.6), PIPE + 2.3 + (k % 2) * 0.4, -30.0 + k * 0.9], [1.5, 1.5, 1.5],
                  ("#ff9ad0", "#ffc4e4", "#c8a0ff")[k % 3], r=[0.3 * k, 0.5 * k, 0.2], collide=False)
        for k, z in enumerate((-34.0, -14.0)):
            _fishlamp(b, sgn * x1, -9.8, z, "x-" if sgn > 0 else "x+", ("#ffb02e", "#4af0e0")[k], 1.5)
        # the rail beside the stair up
        for z in (-6.0, 0.0):
            b.cyl([sgn * 4.8, PIPE + 2.0, z], [0.5, 4.0, 0.5], BRASS, material="metal")
        box(b, sgn * 4.65, sgn * 4.95, PIPE + 3.4, PIPE + 3.8, -6.0, 0.0, BRASS, material="metal")
        # at the end, past the stair: bunks for whoever has the watch below
        for y in (0.0, 4.2):
            box(b, sgn * 10.4, sgn * 15.6, PIPE + y + 0.9, PIPE + y + 1.4, 10.6, 13.6, PLANKS[0])
            box(b, sgn * 10.5, sgn * 15.5, PIPE + y + 1.4, PIPE + y + 1.9, 10.7, 13.5, CLOTH[sgn][0 if y else 2])
            box(b, sgn * 14.2, sgn * 15.4, PIPE + y + 1.9, PIPE + y + 2.5, 11.0, 13.2, WHITE)
        for x in (10.6, 15.4):
            box(b, sgn * (x - 0.2), sgn * (x + 0.2), PIPE, PIPE + 7.4, 10.4, 10.8, TIMBER)
        _fishlamp(b, sgn * x1, -9.8, 4.0, "x-" if sgn > 0 else "x+", "#ff7ac0", 1.5)
    # the joint
    jx0, jx1, jz0, jz1 = JOINT
    for k, x in enumerate((-9.0, 9.0)):
        _fishlamp(b, x, -9.8, jz1, "z-", ("#ff7ac0", "#8aff6a")[k], 1.5)
    words(b, 0.0, -9.4, jz1, 9.0, 3.0, "YOU ARE HERE. SORRY.", "z-", "#f6e6c0", "#7a3a1a")
    b.cyl([0.0, PIPE + 1.0, 78.0], [5.0, 2.0, 5.0], "#d8dfe4", material="metal")
    b.cyl([0.0, PIPE + 2.15, 78.0], [4.2, 0.3, 4.2], "#c87a44", material="metal", collide=False)
    for sgn in (1.0, -1.0):
        b.cyl([sgn * 11.0, PIPE + 1.6, 81.0], [3.0, 3.2, 3.0], TOYS[0 if sgn < 0 else 4])
        b.cyl([sgn * 11.0, PIPE + 3.35, 81.0], [2.0, 0.3, 2.0], "#e8e2d0", collide=False)


# ========================================================== the soap hills
# Mount Soapmore: three heads carved in the side of each soap, a row of
# digits each -- how far each spot stands out
HEADS = (
    # a captain, his hat, his patch, his beard
    ("0011111100", "0111221110", "1122222211", "1222222221", "0112222110", "0122222210", "0100230210", "0122332210", "0122332210",
     "0133223310", "0333333330", "0333333330", "0033333300", "0003333000"),
    # a mate in a knotted kerchief with an earring
    ("0001111000", "0012222100", "0122222211", "0112222133", "0111111121", "0122222210", "0100230010", "0122332210", "0122332212",
     "0122222212", "0121111210", "0012222100", "0001221000", "0000110000"),
    # and the King of the Bath
    ("0100110010", "0110110110", "0122222210", "0122222210", "0012222100", "0122222210", "1201221021", "1222332221", "1223333221",
     "0333333330", "0033333300", "0122222210", "0012222100", "0001221000"),
)


def _soap(isle: Isle) -> None:
    """The soap hills: a bar the size of a cliff each side, worn round at the
    edges and hollow on top, three famous heads carved in the south face of
    it; inside, the soap works, a hall right through from side to side with
    the stair to the pipes in its floor."""
    b = isle.b
    x0, x1, z0, z1 = SOAP_R
    m = Mass((2.0, 2.0, 2.0), (x0, SEABED, z0))

    def bar(x: float, y: float, z: float) -> Optional[str]:
        inset = 8.0 if y > 19.0 else (4.0 if y > 17.0 else (2.0 if y > 15.0 else 0.0))
        dx, dz = min(x - x0, x1 - x) - inset, min(z - z0, z1 - z) - inset
        if dx < 0.0 or dz < 0.0 or dx + dz < 3.0:
            return None
        if y > 19.0 and abs(x - 61.0) < 9.0 and abs(z + 81.0) < 8.0:
            return None                                                   # worn hollow
        return SOAP[1.0][1 if y > 15.0 else (2 if 3.0 < y < 7.0 or y < -1.0 else 0)]
    m.fill(x0, x1, SEABED, 21.0, z0, z1, bar)
    # the hall, the doors either end of it, a skylight
    m.cut(46.0, 76.0, FLOOR, 13.0, -92.0, -68.0)
    m.cut(40.0, 82.0, FLOOR, 11.0, -84.0, -74.0)
    m.cut(58.0, 66.0, 13.0, 21.0, -82.0, -74.0)
    m.cut(WELLS[0][0], WELLS[0][1], SEABED, FLOOR, WELLS[0][2], WELLS[0][3])
    swap = {SOAP[1.0][k]: SOAP[-1.0][k] for k in range(4)}
    m.lay(b, sides=(1.0, -1.0), swap=swap)
    for sgn in (1.0, -1.0):
        c = SOAP[sgn]
        # the skylight: the soap worn so thin the light comes through
        box(b, sgn * 58.0, sgn * 66.0, 18.0, 18.6, -82.0, -74.0, c[3], material="glass", alpha=0.6)
        # the carved stair up the north side of it, and its landing
        flight(b, "x", sgn * 82.0, sgn * 52.0, -108.0, -100.0, SEABED, 15.0, c[2], fill=SEABED, rise=1.2, studs=True)
        box(b, sgn * 44.0, sgn * 52.0, SEABED, 15.0, -108.0, -100.0, c[0], studs=True)
        box(b, sgn * 43.0, sgn * 46.0, 15.0, 15.8, -100.0, -97.0, c[1])
        # the name pressed into the worn top
        lying(b, sgn * 61.0, 19.0, -86.0, 15.0, 5.0, c[1], "bathtub_soap", t=0.1)
        # the lather in the hollow
        for k in range(7):
            a = k * 0.9
            d = 2.4 + hash_(k * 3.0) * 2.2
            b.sphere([sgn * (61.0 + math.cos(a) * 6.4), 19.2 + d * 0.1, -77.6 + math.sin(a) * 3.6], [d, d * 0.7, d], FOAM[k % 4],
                     collide=False)
        _heads(b, sgn)
        _soapworks(isle, sgn)


def hash_(n: float) -> float:
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


def _heads(b: ArenaArea, sgn: float) -> None:
    """Mount Soapmore: the heads stand out of the soap's south face."""
    c = SOAP[sgn]
    for n, rows in enumerate(HEADS):
        m = Mass((1.0, 1.0, 1.0), (45.6 + n * 11.0, 2.0, SOAP_R[3]))
        for j, row in enumerate(rows):
            for i, d in enumerate(row):
                i = i if sgn > 0 else 9 - i
                for k in range(int(d)):
                    m.cells[(i, 13 - j, k)] = c[3] if int(d) >= 3 and k == 2 else c[1 if k else 0]
        # (laid on its own side only: the west's are cut the other way round)
        if sgn < 0:
            m.ox = -(45.6 + n * 11.0) - 10.0
        m.lay(b, studs=False)
    words(b, sgn * 61.0, 18.0 - 1.1, SOAP_R[3] - 2.0, 15.0, 1.7, "MOUNT SOAPMORE", "z+", "#fff6e2", "#5a3a6a", collide=True)
    # the ledge they work from, on its ropes
    box(b, sgn * 68.0, sgn * 79.0, 5.4, 5.9, -58.8, -56.4, PLANKS[2])
    for x in (68.6, 78.4):
        rod(b, (sgn * x, 5.9, -57.6), (sgn * x, 17.2, -64.4), 0.2, ROPE)


def _soapworks(isle: Isle, sgn: float) -> None:
    """The hall in the soap: two coppers on the boil, moulds of new soap, the
    rail round the stair down."""
    b = isle.b
    c = SOAP[sgn]
    other = SOAP[-sgn]
    F = FLOOR
    slab(b, (46.0, 76.0, -84.0, -68.0) if sgn > 0 else (-76.0, -46.0, -84.0, -68.0), F + 0.12, 0.12, c[3], studs=True)
    # the coppers, on brick hearths, by the south wall
    for k, x in enumerate((51.0, 71.0)):
        b.cyl([sgn * x, F + 1.0, -70.6], [5.0, 2.0, 5.0], "#c85a3c")
        b.cyl([sgn * x, F + 3.4, -70.6], [6.0, 3.0, 6.0], COPPER[k], material="metal")
        b.cyl([sgn * x, F + 4.9, -70.6], [6.5, 0.4, 6.5], BRASS, material="metal")
        b.cyl([sgn * x, F + 5.06, -70.6], [5.6, 0.2, 5.6], other[1], collide=False)
        b.box([sgn * x, F + 0.9, -68.7 - 4.4], [1.8, 1.2, 0.3], "#ffb02e", material="neon", collide=False)
    # moulds on a bench, a pyramid of finished bars
    box(b, sgn * 57.0, sgn * 65.0, F, F + 2.4, -70.4, -68.0, PLANKS[0])
    for k in range(4):
        box(b, sgn * (57.6 + k * 1.9), sgn * (59.0 + k * 1.9), F + 2.4, F + 3.2, -70.0, -68.4, TOYS[(k * 2) % 7])
    for row, n in enumerate((3, 2, 1)):
        for k in range(n):
            x = 47.4 + row * 0.9 + k * 1.9
            box(b, sgn * x, sgn * (x + 1.7), F + row * 1.1, F + (row + 1) * 1.1, -91.6, -88.6, TOYS[(row * 2 + k) % 7])
    # the rail round the stair to the pipes, open where it starts (the east)
    wx0, wx1, wz0, wz1 = WELLS[0]
    for x in (wx0 - 0.5, 60.0, wx1 - 0.5):
        b.cyl([sgn * x, F + 2.0, wz1 + 0.5], [0.6, 4.0, 0.6], BRASS, material="metal")
    box(b, sgn * (wx0 - 0.8), sgn * (wx1 - 0.2), F + 3.2, F + 3.7, wz1 + 0.3, wz1 + 0.7, BRASS, material="metal")
    box(b, sgn * (wx0 - 0.7), sgn * (wx0 - 0.3), F + 3.2, F + 3.7, wz0, wz1 + 0.3, BRASS, material="metal")
    words(b, sgn * 61.0, F + 10.0, -92.0, 12.0, 2.4, "TO THE PIPES", "z+", "#fff6e2", "#a8432a")
    words(b, sgn * 61.0, F + 9.4, -68.0, 14.0, 2.6, "SCURVY SOAP WORKS", "z-", "#fff6e2", "#5a3a6a")
    for x, z, f in ((46.0, -88.0, "x+"), (76.0, -71.0, "x-"), (76.0, -89.0, "x-"), (46.0, -71.0, "x+")):
        face = f if sgn > 0 else ("x-" if f == "x+" else "x+")
        _fishlamp(b, sgn * x, F + 8.4, z, face, "#fff0a0", 1.3)


# ===================================================== the tap's end of the bath
def _razors(isle: Isle) -> None:
    """A razor each side, its handle a pier from the soap's door to the edge of
    the plughole, floating on corks; its head a landing to fish from."""
    b = isle.b
    for sgn in (1.0, -1.0):
        c, light = CREW[sgn][0], WHITE
        z0, z1 = -83.0, -75.0
        for k in range(4):
            x = 38.6 - k * 6.4
            b.cyl([sgn * x, (SEABED + 0.4) / 2.0, -79.0], [5.0, 0.4 - SEABED, 5.0], ("#d8a868", "#cc9a58")[k % 2])
        box(b, sgn * 17.0, sgn * 44.0, 0.4, 1.6, z0, z1, c, studs=True)
        for k in range(6):
            x = 21.0 + k * 4.0
            box(b, sgn * x, sgn * (x + 1.6), 1.6, 1.72, z0 + 0.5, z1 - 0.5, light, collide=False)
        # the neck, the head, its blades and the strip that is meant to help
        box(b, sgn * 14.6, sgn * 17.0, 0.2, 1.5, z0 + 1.2, z1 - 1.2, light)
        box(b, sgn * 9.2, sgn * 14.6, SEABED, 1.4, -88.0, -70.0, c, studs=True)
        for k in range(3):
            box(b, sgn * (10.4 + k * 1.2), sgn * (10.8 + k * 1.2), 1.4, 1.62, -87.0, -71.0, CHROME_LIGHT, material="metal", collide=False)
        box(b, sgn * 13.8, sgn * 14.5, 1.4, 1.6, -87.4, -70.6, "#7af0c8", collide=False)
        for z in (-87.4, -70.6):
            b.cyl([sgn * 9.9, 3.4, z], [0.6, 4.0, 0.6], light)
            b.sphere([sgn * 9.9, 5.7, z], [1.2, 1.2, 1.2], c)
        # a bucket of what has been caught
        b.cyl([sgn * 12.4, 2.4, -73.0], [2.4, 2.0, 2.4], CHROME, material="metal")


def _lagoon(isle: Isle) -> None:
    """Under the tap: the plug on its chain, let go as an island, and a bath
    bomb fizzing itself away on each side."""
    b = isle.b
    # the plug, its chrome collar, its chain up to the overflow
    b.cyl([0.0, -1.2, -110.0], [22.0, 3.6, 22.0], RUBBER, studs=False)
    b.cyl([0.0, 0.8, -110.0], [18.0, 0.4, 18.0], "#4c525c")
    b.cyl([0.0, 1.1, -110.0], [7.0, 1.4, 7.0], CHROME, material="metal")
    b.add("torus", [0.0, 3.4, -110.0], [4.4, 3.0, 4.4], CHROME, r=[0.0, 0.0, math.pi / 2.0], collide=False, material="metal")
    b.cyl([0.0, 21.4, -125.6], [12.0, 0.8, 12.0], CHROME, r=[math.pi / 2.0, 0.0, 0.0], collide=False, material="metal")
    box(b, -4.0, 4.0, 18.6, 24.2, -126.0, -125.16, CHROME_LIGHT, material="metal")
    for k in range(3):
        box(b, -3.4 + k * 0.5, 3.4 - k * 0.5, 22.6 - k * 1.5, 23.3 - k * 1.5, -125.2, -125.0, "#3a4650")
    n = 15
    for k in range(n + 1):
        u = k / n
        y = 5.6 + (17.6 - 5.6) * u - 9.0 * u * (1.0 - u) * 0.9
        z = -110.0 - 14.6 * u
        b.sphere([0.0, y, z], [1.5, 1.5, 1.5], CHROME, material="metal", collide=False)
        if k < n:
            u2 = (k + 1.0) / n
            y2 = 5.6 + (17.6 - 5.6) * u2 - 9.0 * u2 * (1.0 - u2) * 0.9
            rod(b, (0.0, y, z), (0.0, y2, -110.0 - 14.6 * u2), 0.4, CHROME_DARK, material="metal")
    # the bath bombs: three colours marbled together, half gone
    for sgn in (1.0, -1.0):
        m = Mass((2.0, 2.0, 2.0), (18.0, SEABED, -122.0))
        cols = ("#ff9ad0", "#ffe27a", "#8ad8ff") if sgn < 0 else ("#c8a0ff", "#9af0c0", "#ffb0a0")

        def bomb(x: float, y: float, z: float) -> Optional[str]:
            if (x - 28.0) ** 2 + (z + 112.0) ** 2 + ((y + 1.0) * 1.12) ** 2 > 81.0:
                return None
            v = math.sin(x * 0.45 + y * 0.7) + math.cos(z * 0.4 - y * 0.5)
            return cols[0] if v > 0.5 else (cols[1] if v > -0.5 else cols[2])
        m.fill(18.0, 38.0, SEABED, 11.0, -122.0, -102.0, bomb)
        m.cut(18.0, 38.0, 5.0, 11.0, -122.0, -102.0, lambda x, y, z: x - 28.0 + (z + 112.0) * 0.5 > 3.0)    # a bite dissolved
        m.lay(b, sides=(sgn,))


def _tap(isle: Isle) -> None:
    """The mixer tap, as big as a lighthouse on its side: the chrome bar on the
    wall, the spout out over the plughole -- a walk to its very end, up the
    lolly-stick stairs along the rim -- and a wheel at each end of the bar,
    red for hot and blue for cold (the wheels are a rig: they turn when the
    tap runs)."""
    b = isle.b
    # the bar and its brackets
    lying_cyl(b, "x", 0.0, 60.0, -135.6, 10.0, 60.0, CHROME, material="metal")
    for sgn in (1.0, -1.0):
        lying_cyl(b, "z", sgn * 18.0, 60.0, -140.0, 6.0, 6.0, CHROME_DARK, solid=False, material="metal")
        b.cyl([sgn * 29.0, 60.0, -135.6], [11.4, 3.0, 11.4], CHROME_LIGHT, r=[0.0, 0.0, math.pi / 2.0], collide=False,
              material="metal")
    # the spout: a square-shouldered chrome arm, flat on top, turned down at its end
    S = SPOUT_TOP
    box(b, -6.0, 6.0, S - 5.0, S - 0.4, -131.0, -84.0, CHROME, material="metal")
    box(b, -5.4, 5.4, S - 0.4, S, -131.0, -84.4, CHROME_LIGHT, material="metal", studs=True)
    box(b, -7.6, 7.6, S - 6.4, S + 3.0, -142.0, -131.0, CHROME, material="metal")
    box(b, -5.0, 5.0, S - 6.0, S - 5.0, -128.0, -88.0, CHROME_DARK, material="metal")
    b.cyl([0.0, S - 7.6, -88.0], [9.0, 6.0, 9.0], CHROME, material="metal")
    b.cyl([0.0, S - 10.9, -88.0], [10.0, 0.8, 10.0], CHROME_LIGHT, material="metal")
    b.cyl([0.0, S - 11.4, -88.0], [7.6, 0.4, 7.6], "#5a6a76", collide=False)
    # its rail, and the notice at the end of it
    for sgn in (1.0, -1.0):
        for z in (-128.0, -114.0, -100.0, -86.0):
            b.cyl([sgn * 5.0, S + 1.7, z], [0.5, 3.4, 0.5], TOYS[0 if sgn < 0 else 4])
        rod(b, (sgn * 5.0, S + 3.2, -128.0), (sgn * 5.0, S + 3.2, -86.0), 0.24, ROPE)
    b.cyl([4.2, S + 2.6, -85.4], [0.4, 5.2, 0.4], WHITE)
    words(b, 4.2 - 1.6, S + 4.2, -85.2, 4.2, 2.6, "NO DIVING. NO BOMBING.", "z-", "#ffffff", "#d8322c", t=0.24, collide=True)
    # the stairs up to it, along the rim's edge from both sides, on their
    # match-stick legs; and the landing between them
    for sgn in (1.0, -1.0):
        n = 18
        for k in range(n):
            x0 = 50.0 - k * 38.0 / n
            y = RIM + (k + 1) * (S - RIM) / n
            box(b, sgn * x0, sgn * (x0 - 38.0 / n), y - 0.7, y, -133.0, -125.4, STICK[k % 3])
        for x, y in ((42.0, 34.6), (32.0, 40.0), (22.0, 45.6), (13.0, 50.2)):
            for z in (-132.4, -126.0):
                b.cyl([sgn * x, (RIM + y) / 2.0, z], [0.9, y - RIM, 0.9], "#f0d29a")
                b.cyl([sgn * x, RIM + 0.6, z], [1.1, 1.2, 1.1], "#e84a3c", collide=False)
        box(b, sgn * 6.0, sgn * 12.0, S - 0.7, S, -133.0, -125.4, STICK[0], studs=True)
        words(b, sgn * 50.6, RIM + 2.6, -129.2, 5.0, 1.8, "TO THE SPOUT", "x+" if sgn > 0 else "x-", "#fff6e2", "#1f6f8c", t=0.3,
              collide=True)
        b.cyl([sgn * 50.3, RIM + 1.4, -127.4], [0.4, 2.8, 0.4], TIMBER)
        b.cyl([sgn * 50.3, RIM + 1.4, -131.0], [0.4, 2.8, 0.4], TIMBER)


def _loofahs(isle: Isle) -> None:
    """A loofah each side, slung from the rim to the duck's back; and a comb
    from the soap's top across to it, teeth down."""
    b = isle.b
    n = 30
    z0, z1 = -EDGE, -42.0
    for sgn in (1.0, -1.0):
        x0, x1 = 11.0, 19.0
        tops = []
        for k in range(n):
            u = (k + 0.5) / n
            y = RIM + (BACK - RIM) * u - 17.0 * u * (1.0 - u)
            zc = z0 + (z1 - z0) * u
            tops.append(BACK + 0.1 if zc > -62.0 else max(BACK + 0.1, round(y / 0.2) * 0.2))
            za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
            printed(box(b, sgn * x0, sgn * x1, tops[-1] - 2.2, tops[-1], za, zb, ("#ecd28a", "#e2c678")[k % 2], studs=True),
                    "bathtub_loofah")
        # the rope it hangs in, on both sides
        for x in (x0 - 0.3, x1 + 0.3):
            pts = [(z0 + (z1 - z0) * (k + 0.5) / n, tops[k]) for k in range(0, n, 5)] + [(z1 - 0.8, tops[-1])]
            for (za, ya), (zb, yb) in zip(pts, pts[1:]):
                rod(b, (sgn * x, ya + 3.4, za), (sgn * x, yb + 3.4, zb), 0.22, ROPE)
            for za, ya in pts:
                b.cyl([sgn * x, ya + 0.9, za], [0.4, 5.4, 0.4], TIMBER)
        # the comb
        y = tops[int((-80.0 - z0) / (z1 - z0) * n)]
        cz = -80.0
        steps = 8
        for k in range(steps):
            xa, xb = 19.0 + 27.0 * k / steps, 19.0 + 27.0 * (k + 1) / steps
            top = round((y + (19.0 - y) * (k + 0.5) / steps) / 0.2) * 0.2
            box(b, sgn * xa, sgn * xb, top - 1.4, top, cz - 4.0, cz + 4.0, ("#a05ae0", "#ff9a24")[int(sgn < 0)], studs=True)
        for k in range(18):
            x = 20.4 + k * 1.4
            box(b, sgn * x, sgn * (x + 0.7), 9.6 + (k % 2) * 0.2, 18.0, cz + 3.0, cz + 3.8, ("#8a48c8", "#f0861a")[int(sgn < 0)],
                collide=False)
            box(b, sgn * x, sgn * (x + 0.7), 9.6 + (k % 2) * 0.2, 18.0, cz - 3.8, cz - 3.0, ("#8a48c8", "#f0861a")[int(sgn < 0)],
                collide=False)


# ========================================================= the sponge jungle
CAVE = (72.0, 100.0, 80.0, 108.0)             # the cavern in the middle of each sponge


def _sponge(isle: Isle) -> None:
    """The sponges: a cliff of holes at each corner of the south side, soft
    tunnels through it on three sides to a cavern with the sky in its roof,
    glow-fish hung up in it, and on top a jungle of bath puffs."""
    b = isle.b
    x0, x1, z0, z1 = SPONGE_R
    m = Mass((4.0, 2.0, 4.0), (x0, SEABED, z0))

    def height(x: float, z: float) -> float:
        # terraced down to the water on the island side, up to the rim behind
        d = min(x - x0, x1 - x, z - z0)
        h = 25.0 + 1.3 * noise(x * 0.6, z * 0.6)
        if d < 8.0:
            h = min(h, 12.0 + d * 1.5 + 3.4 * noise(x * 1.7 + 9.0, z * 1.4))
        return min(29.0, max(h, 27.0 if z > 116.0 else 0.0))

    def cell(x: float, y: float, z: float) -> Optional[str]:
        dx, dz = min(x - x0, x1 - x), z - z0
        if dx + dz < 5.0 or y > height(x, z):
            return None
        # hollows in its sides: a hole wherever two slow waves agree
        if min(dx, dz) < 4.0 and y > 3.0 and math.sin(x * 0.42 + z * 0.29) * math.sin(y * 0.7 + (x - z) * 0.23) > 0.5:
            return None
        return SPONGE[1.0][1 if y > height(x, z) - 2.0 else 0]
    m.fill(x0, x1, SEABED, RIM, z0, z1, cell)
    F = FLOOR
    # the cavern, its corners rounded, drawing in towards its chimney
    cx0, cx1, cz0, cz1 = CAVE

    def cave(x: float, y: float, z: float) -> bool:
        u, v = abs(x - (cx0 + cx1) / 2.0) / 14.0, abs(z - (cz0 + cz1) / 2.0) / 14.0
        return u + v < 1.62 and max(u, v) < 1.0 - max(0.0, y - 11.0) * 0.07
    m.cut(cx0, cx1, F, 19.0, cz0, cz1, cave)
    m.cut(80.0, 92.0, 15.0, RIM, 88.0, 100.0)
    # the tunnels: west to the knee, east to the ring, north to the beach
    m.cut(x0, cx0 + 4.0, F, 11.0, 88.0, 100.0)
    m.cut(cx1 - 4.0, x1, F, 11.0, 84.0, 96.0)
    m.cut(84.0, 96.0, F, 11.0, z0, cz0 + 4.0)
    # over the stair to the pipes, and its well
    m.cut(WELLS[1][0], WELLS[1][1], SEABED, 11.0, WELLS[1][2], WELLS[1][3])
    # the stair up to the top: a cleft out of the cavern's south-east corner
    m.cut(64.0, 100.0, F, RIM, 108.0, 116.0)
    m.cut(92.0, 100.0, F, 11.0, 100.0, 108.0)
    swap = {SPONGE[1.0][k]: SPONGE[-1.0][k] for k in range(4)}
    m.lay(b, sides=(1.0, -1.0), swap=swap, decal="bathtub_pores", cap=(5, 9, 5))
    for sgn in (1.0, -1.0):
        box(b, sgn * 64.0, sgn * WELLS[1][0], SEABED, F, WELLS[1][2], WELLS[1][3], SPONGE[sgn][0], studs=True)
        steps = 17
        for k in range(steps):
            top = F + (k + 1) * 24.0 / steps
            xa = 96.0 - 32.0 * k / steps
            box(b, sgn * (xa - 32.0 / steps), sgn * xa, F, top, 108.0, 116.0, STICK[k % 3], studs=True)
        # up onto the rim behind
        xa, xb = sorted((sgn * 78.0, sgn * 90.0))
        flight(b, "z", 120.0, EDGE, xa, xb, 27.0, RIM, STICK[1], fill=25.0, rise=1.0)
        # the rail round the well, open at its top (the inner end)
        wx0, wx1, wz0, wz1 = WELLS[1]
        words(b, sgn * 76.0, F + 8.2, wz0, 12.0, 2.4, "TO THE PIPES", "z+", "#fff6e2", "#a8432a")
        # glow-fish hung in the cavern, on threads from its roof
        for k, (x, y, z) in enumerate(((78.0, 9.6, 86.0), (94.0, 10.4, 98.0), (77.0, 10.0, 102.0), (95.0, 9.4, 87.0))):
            glow = ("#4af0e0", "#ff7ac0", "#ffe04a", "#8aff6a")[(k + (0 if sgn > 0 else 2)) % 4]
            b.box([sgn * x, y, z], [3.4, 2.2, 1.2], glow, material="neon", collide=False)
            b.box([sgn * (x + 2.2), y, z], [1.2, 2.8, 0.7], glow, material="neon", collide=False)
            b.box([sgn * (x - 1.0), y + 0.4, z + 0.64], [0.5, 0.5, 0.12], "#1a2030", collide=False)
            box(b, sgn * x - 0.06, sgn * x + 0.06, y + 1.1, 18.0, z - 0.06, z + 0.06, "#e8f8ff", collide=False)
        for x, z, f in ((66.0, 88.0, "z+"), (106.0, 84.0, "z+"), (84.0, 65.0, "x+"), (84.0, 78.6, "x+")):
            face = f if sgn > 0 or f.startswith("z") else "x-"
            _fishlamp(b, sgn * x, F + 7.4, z, face, "#ffe04a" if sgn > 0 else "#4af0e0", 1.2)
        _puffs(isle, sgn)


def _puff(b: ArenaArea, x: float, y: float, z: float, h: float, d: float, colour: str, rope: str = "#fff6e2") -> None:
    """A bath puff on its cord-wrapped stick: this jungle's kind of tree."""
    b.cyl([x, y + h / 2.0, z], [1.3, h, 1.3], rope)
    b.sphere([x, y + h + d * 0.36, z], [d, d * 0.82, d], colour, collide=False)
    for k in range(6):
        a = k * math.tau / 6.0 + x
        b.sphere([x + math.cos(a) * d * 0.34, y + h + d * (0.28 + 0.2 * (k % 2)), z + math.sin(a) * d * 0.34],
                 [d * 0.56, d * 0.5, d * 0.56], colour, collide=False)


def _puffs(isle: Isle, sgn: float) -> None:
    b = isle.b
    for k, (x, z, h, d) in enumerate(((66.0, 84.0, 8.0, 9.0), (73.0, 77.0, 10.0, 10.0), (100.0, 80.0, 9.0, 10.0),
                                      (105.0, 95.0, 8.0, 8.5), (104.0, 118.0, 7.0, 8.0), (65.0, 104.0, 9.0, 9.5),
                                      (97.0, 70.0, 7.0, 8.0))):
        y = floor(b, sgn * x, z, 32.0)
        if y < 14.0:
            continue
        _puff(b, sgn * x, y, z, h, d, PUFF[sgn][k % 3])
    # flannel mosses and cotton-bud reeds between them
    for k, (x, z) in enumerate(((62.0, 92.0), (70.0, 92.0), (78.0, 82.0), (100.0, 88.0), (96.0, 104.0), (71.0, 112.0), (106.0, 86.0),
                                (106.0, 108.0), (80.0, 74.0), (92.0, 76.0))):
        y = floor(b, sgn * x, z, 32.0)
        if y < 14.0:
            continue
        for j in range(3):
            a = j * 2.2 + k
            px, pz, hh = sgn * x + math.cos(a) * 0.9, z + math.sin(a) * 0.9, 3.4 + (j * 1.1 + k * 0.3) % 1.8
            b.cyl([px, y + hh / 2.0, pz], [0.34, hh, 0.34], "#8ae0ff" if (j + k) % 2 else "#ffb0d8", collide=False)
            b.sphere([px, y + hh + 0.5, pz], [1.0, 1.5, 1.0], "#ffffff", collide=False)


# =============================================== somebody enormous, and their book
def _bather(isle: Isle) -> None:
    """All there is to see of them: ten toes, two shins to climb, two knees with
    a book propped on them.  The rest is under the foam (they are holding their
    breath -- the snorkel is _foam's)."""
    b = isle.b
    for sgn in (1.0, -1.0):
        m = Mass((2.0, 2.0, 2.0), (18.0, SEABED, 30.0))

        def leg(x: float, y: float, z: float) -> Optional[str]:
            # a rounded shin coming up out of the water to the knee
            if z < 62.0:
                top = -3.0 + (z - 32.0) * 28.0 / 28.0
                half = 7.4 + (z - 32.0) * 0.06
            elif z < 92.0:
                top = 23.6 if z < 86.0 else 22.0 - (z - 86.0) * 1.0
                half = 11.0 + 3.0 * math.sin((z - 62.0) / 30.0 * math.pi)
            else:
                top = 18.0 - (z - 92.0) * 0.9
                half = 12.0
            dx = abs(x - KNEE_X)
            if y > min(top, 24.0) or dx > half:
                return None
            if y > top - 3.0 and dx > half - 2.0 and z > 60.0:
                return None
            return SKIN[1] if y > top - 2.0 else SKIN[0]
        m.fill(18.0, 50.0, SEABED, 25.0, 30.0, 116.0, leg)
        m.lay(b, sides=(sgn,), studs=True)
        # the shin's steps, half the height of the blocks under them
        for k in range(14):
            z = 32.0 + 2.0 * k
            y = -3.0 + 2.0 * k
            box(b, sgn * (KNEE_X - 5.0), sgn * (KNEE_X + 5.0), y, y + 1.0, z + 1.0, z + 2.0, SKIN[2])
        box(b, sgn * (KNEE_X - 5.0), sgn * (KNEE_X + 5.0), 23.0, PAGE - 1.0, 60.0, 62.0, SKIN[2])
        # the plaster on one knee, the scrape showing round it on the other
        if sgn > 0:
            box(b, sgn * 27.0, sgn * 41.0, 10.0, 16.0, 49.0, 50.0, "#ffd8b0", collide=False)
        # toes, big one inwards: a nail each in the crew's colour; now and then
        # they wiggle (a rig draws the tips)
        for k in range(5):
            w = 5.0 if k == 0 else 4.0 - k * 0.25
            x = 23.6 + (0.0 if k == 0 else 4.9 + (k - 1) * 4.1)
            h = 5.6 if k == 0 else 4.4 - k * 0.45
            z1 = 26.0 - (0.0 if k == 0 else k * 0.8)
            box(b, sgn * (x - w / 2.0), sgn * (x + w / 2.0), SEABED, h - 1.2, z1 - 4.4, z1 + 6.0, SKIN[k % 2])
            box(b, sgn * (x - w / 2.0 + 0.5), sgn * (x + w / 2.0 - 0.5), h - 1.2, h, z1 - 4.0, z1 + 5.0, SKIN[k % 2], studs=True)
        box(b, sgn * 21.0, sgn * 43.0, SEABED, 0.6, 28.6, 33.0, SKIN[0], studs=True)


def _page_top(x: float) -> float:
    """The book's pages: the gutter, the hump beside it, flat to the edge."""
    ax = abs(x)
    return PAGE + (-0.8 if ax < 2.0 else (-0.2 if ax < 4.0 else (0.6 if ax < 6.0 else 0.0)))


def _book(isle: Isle) -> None:
    """The storybook, propped open across the knees: a picture map on one page
    -- with an X on it, and where there is an X on a map there is something
    under it -- and the story so far on the other; a ribbon to keep the place,
    whose end the duck has got hold of."""
    b = isle.b
    x0, x1, z0, z1 = BOOK_R
    # the boards, cloth on the outside, a little bigger than the pages
    for sgn in (1.0, -1.0):
        box(b, sgn * 2.0, sgn * (x1 + 2.0), 22.9, 24.2, z0 - 1.6, z1 + 1.6, BOOK[0], studs=False)
        for z in (z0 - 1.6, z1 + 0.4):
            box(b, sgn * 40.0, sgn * (x1 + 2.0), 24.2, 24.5, z, z + 1.2, GOLD[1], material="metal", collide=False)
        # the pages: the curl of the paper by the gutter, then the picture (or
        # the story so far) printed across the rest in four squares
        for xa, xb in ((0.0, 2.0), (2.0, 4.0), (4.0, 6.0), (6.0, x1)):
            box(b, sgn * xa, sgn * xb, 24.2, _page_top((xa + xb) / 2.0), z0, z1, PAPER[0])
        name = "map" if sgn > 0 else "tale"
        for i in range(2):
            for j in range(2):
                x = 16.6 + i * 20.0
                lying(b, sgn * x, PAGE, z0 + 11.0 + j * 20.0, 20.0, 20.0, PAPER[0],
                      "bathtub_%s%d%d" % (name, j, i if sgn > 0 else 1 - i), t=0.07)
        # the edges of the pages below, the turned-down corner
        for k in range(3):
            box(b, sgn * x1, sgn * (x1 + 0.4 + k * 0.4), 24.2 + 0.4 * (2 - k), 24.6 + 0.4 * (2 - k), z0 + 0.4, z1 - 0.4, PAPER[k % 2])
    box(b, -2.0, 2.0, 22.3, 23.6, z0 - 1.6, z1 + 1.6, BOOK[1])
    # the corner of a page curling up, somewhere to stand and be seen from
    for k in range(4):
        w = 9.0 - k * 2.0
        box(b, x1 - w, x1, _page_top(47.0) + 0.02 + k * 0.9, _page_top(47.0) + 0.9 + k * 0.9, z1 - w, z1, PAPER[k % 2])
    # a pencil left in the gutter end, and a biscuit
    for k, (r, c) in enumerate(((1.3, "#ffd52e"),)):
        lying_cyl(b, "z", -36.0, PAGE + 1.3, 97.0, 2.6, 12.0, c, material="")
        b.cone([-36.0, PAGE + 1.3, 89.6], [2.6, 2.8, 2.6], "#f0d29a", r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
        b.cone([-36.0, PAGE + 1.3, 88.6], [1.0, 1.0, 1.0], "#2a2a3a", r=[-math.pi / 2.0, 0.0, 0.0], collide=False)
        lying_cyl(b, "z", -36.0, PAGE + 1.3, 104.4, 2.7, 2.6, "#ff8ab0", solid=False)
    # ---- the ribbon, from the gutter to the duck's bill
    n = 11
    za, zb = 44.0, z0
    for k in range(n):
        u = (k + 0.5) / n
        y = 19.0 + (PAGE - 0.8 - 19.0) * u - 9.0 * u * (1.0 - u)
        y = round(y / 0.1) * 0.1
        z_a, z_b = za + (zb - za) * k / n, za + (zb - za) * (k + 1) / n
        box(b, -4.0, 4.0, y - 0.6, y, z_a, z_b, ("#e8322c", "#d42824")[k % 2], studs=True)
        for sgn in (1.0, -1.0):
            box(b, sgn * 3.3, sgn * 3.7, y, y + 0.06, z_a, z_b, GOLD[0], collide=False)
    # ---- the toothbrushes, from the page to the sponge at each side
    for sgn in (1.0, -1.0):
        c = CREW[sgn][0]
        n = 10
        for k in range(n):
            u = (k + 0.5) / n
            xa, xb = 46.0 + 22.0 * k / n, 46.0 + 22.0 * (k + 1) / n
            y = round((PAGE + 0.5 + 1.0 * math.sin(u * math.pi)) / 0.1) * 0.1
            box(b, sgn * xa, sgn * xb, y - 1.2, y, 78.0, 86.0, c if k % 5 else "#ffffff", studs=True)


def _raft(isle: Isle) -> None:
    """Under the book, out of everybody's sight: the lolly-stick raft the
    smugglers live on, moored between the knees."""
    b = isle.b
    x0, x1, z0, z1 = -18.0, 18.0, 64.0, 92.0
    for k, x in enumerate((-14.0, -5.0, 5.0, 14.0)):
        lying_cyl(b, "z", x, -1.2, (z0 + z1) / 2.0, 3.4, z1 - z0 - 1.0, ("#d8a868", "#cc9a58")[k % 2])
    n = 14
    for k in range(n):
        za, zb = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        box(b, x0, x1, 0.3, 0.8, za + 0.06, zb - 0.06, STICK[k % 3], studs=True)
        if k % 4 == 1:
            box(b, x0 - 0.7, x0, 0.3, 0.8, za + 0.3, zb - 0.3, STICK[k % 3])
            box(b, x1, x1 + 0.7, 0.3, 0.8, za + 0.3, zb - 0.3, STICK[k % 3])
    # steps up onto it out of the water, front and back
    for z, s in ((z0, -1.0), (z1, 1.0)):
        box(b, -5.0, 5.0, SEABED, -0.9, z + s * 0.1, z + s * 2.6, "#d8a868", studs=True)
    # lanterns under the boards of the book, a card table, bunks, the takings
    for k, (x, z) in enumerate(((-10.0, 70.0), (10.0, 70.0), (-10.0, 86.0), (10.0, 86.0))):
        box(b, x - 0.06, x + 0.06, 15.4, 22.9, z - 0.06, z + 0.06, ROPE, collide=False)
        box(b, x - 0.9, x + 0.9, 13.2, 15.4, z - 0.9, z + 0.9, ("#ffb02e", "#ff7ac0", "#8aff6a", "#4af0e0")[k], material="neon",
            collide=False)
        box(b, x - 1.1, x + 1.1, 15.2, 15.6, z - 1.1, z + 1.1, BRASS, material="metal", collide=False)
    b.cyl([0.0, 2.2, 78.0], [5.6, 0.5, 5.6], "#d8322c")
    b.cyl([0.0, 1.4, 78.0], [1.4, 1.4, 1.4], TIMBER)
    for k in range(5):
        b.box([math.cos(k * 1.3) * 1.6, 2.5, 78.0 + math.sin(k * 1.3) * 1.5], [0.8, 0.08, 1.1], WHITE, r=[0.0, k * 0.7, 0.0], collide=False)
    for sgn in (1.0, -1.0):
        for k, z in enumerate((67.0, 88.0)):
            box(b, sgn * 12.0, sgn * 17.6, 0.8, 1.9, z - 1.7, z + 1.7, STICK[1])
            box(b, sgn * 12.1, sgn * 17.5, 1.9, 2.4, z - 1.6, z + 1.6, CLOTH[sgn][0 if k else 2])
            box(b, sgn * 15.9, sgn * 17.4, 2.4, 3.0, z - 1.2, z + 1.2, WHITE)
        isle.crates(sgn * 13.6 - 1.7, 74.0, 0.8, 2)
        isle.barrel(sgn * 15.6, 81.8, 0.8, colour="#c8763c")
    # the title, on the underside of the cover, for whoever looks up
    for sgn, half in ((-1.0, "THE PIRATE WHO"), (1.0, "WOULD NOT WASH")):
        b.box([sgn * 11.0, 22.8, 78.0], [17.0, 7.0, 0.16], BOOK[1], collide=False, r=[math.pi / 2.0, 0.0, 0.0],
              decal=sign_decal(half, BOOK[1], "#ffd24a", 17.0 / 7.0))


# =================================================== the flannel beach and the brush
def _parasol(b: ArenaArea, x: float, y: float, z: float, h: float, d: float, a: str, c: str) -> None:
    """A cocktail parasol, open, stuck in whatever it is standing on."""
    b.cyl([x, y + h / 2.0, z], [0.5, h, 0.5], STICK[0])
    b.cone([x, y + h - 0.2, z], [d, d * 0.26, d], a, collide=False)
    b.cone([x, y + h + d * 0.05, z], [d * 0.62, d * 0.2, d * 0.62], c, collide=False)
    b.sphere([x, y + h + d * 0.16, z], [0.8, 0.8, 0.8], TOYS[0], collide=False)
    for k in range(8):
        an = k * math.tau / 8.0 + 0.2
        rod(b, (x, y + h - d * 0.1, z), (x + math.cos(an) * d * 0.44, y + h - d * 0.13 - 0.1, z + math.sin(an) * d * 0.44), 0.14, STICK[1])


def _beach(isle: Isle) -> None:
    """The flannel beach: a striped flannel each side, dropped in the water and
    rucked up into dunes, where the crews come ashore."""
    b = isle.b
    N = 20
    for sgn in (1.0, -1.0):
        for k in range(N):
            z0 = -60.0 + k * 6.0
            zc = z0 + 3.0
            lane = min(abs(zc + 15.0), abs(zc - 15.0)) < 5.0
            wave = 0.7 * math.sin(zc * 0.21 + 1.0) + 0.5 * math.sin(zc * 0.47)
            crest = 1.5 if lane else 3.6 + wave
            end = min(1.0, (min(zc + 60.0, 60.0 - zc) + 2.0) / 12.0)
            prof = ((116.0, 120.0, -1.8), (110.0, 116.0, 0.5), (105.0, 110.0, 0.5 + (crest - 0.5) * 0.55), (98.0, 105.0, crest),
                    (92.0, 98.0, 0.6 + (crest - 0.6) * 0.62), (87.0, 92.0, 0.3), (82.0, 87.0, -0.7), (79.0, 82.0, -1.9))
            c = CLOTH[sgn][(0, 1, 0, 2, 1)[k % 5]]
            if lane:
                prof = ((116.0, 120.0, -1.8), (110.0, 116.0, 0.5), (92.0, 110.0, 1.5), (87.0, 92.0, 0.3), (82.0, 87.0, -0.7), (79.0, 82.0, -1.9))
            for xa, xb, y in prof:
                y = -3.0 + (y + 3.0) * (0.55 + 0.45 * end) if end < 1.0 else y
                printed(box(b, sgn * xa, sgn * xb, SEABED, round(y / 0.1) * 0.1 + (0.03 if k % 2 else 0.0), z0, z0 + 6.0, c, studs=True),
                        "bathtub_terry")
        # the fringe at each end of it
        for k in range(14):
            x = 82.6 + k * 2.6
            for z, s in ((-60.0, -1.0), (60.0, 1.0)):
                if s > 0 and 84.0 < x < 97.0:
                    continue                                     # the way into the sponge
                box(b, sgn * x, sgn * (x + 0.9), SEABED, -1.4 + (k % 3) * 0.2, z, z + s * 3.4, CLOTH[sgn][1])
        # parasols, with whoever is under them (a rig)
        for x, z, h, d, c in ((102.0, -40.0, 10.0, 13.0, 0), (95.0, 30.0, 9.6, 12.0, 2), (106.0, 46.0, 9.0, 11.0, 5), (94.0, -2.0, 9.0, 11.0, 6)):
            _parasol(b, sgn * x, floor(b, sgn * x, z, 12.0), z, h, d, TOYS[c], WHITE)
        # a castle of bath salts, with a flag on it
        y = floor(b, sgn * 104.0, 3.0, 12.0)
        for dx, dz, w, h in ((0.0, 0.0, 5.0, 2.6), (-3.2, -3.2, 2.4, 3.8), (3.2, -3.2, 2.4, 3.8), (-3.2, 3.2, 2.4, 3.8), (3.2, 3.2, 2.4, 3.8),
                             (0.0, 0.0, 2.8, 5.4)):
            b.box([sgn * 104.0 + dx, y + h / 2.0, 3.0 + dz], [w, h, w], ("#ffc0e0", "#ffd6ec")[int(w > 3.0)], studs=True)
        b.cyl([sgn * 104.0, y + 7.0, 3.0], [0.24, 3.2, 0.24], STICK[0], collide=False)
        # a windbreak of lolly sticks, crates come ashore
        for k in range(7):
            wx = sgn * (99.0 + k * 1.3)
            wy = floor(b, wx, -29.6, 12.0)
            box(b, wx - 0.55, wx + 0.55, wy, wy + 4.4 + (k % 3) * 0.5, -29.9, -29.3, STICK[k % 3])
        isle.crates(sgn * 101.0 - 1.7, 51.0, floor(b, sgn * 101.0, 52.0, 12.0), 3)
        isle.barrel(sgn * 90.0, -24.6, floor(b, sgn * 90.0, -24.6, 12.0), colour="#c8763c")
        isle.barrel(sgn * 109.0, 22.8, floor(b, sgn * 109.0, 22.8, 12.0), colour="#8a5a34")
        # the notice every bathing place has
        sx, sz = sgn * 97.0, -8.6
        sy = floor(b, sx, sz, 12.0)
        for dx in (-3.0, 3.0):
            b.cyl([sx + dx, sy + 2.6, sz], [0.4, 5.2, 0.4], STICK[1])
        b.box([sx, sy + 4.6, sz + 0.3], [8.6, 4.2, 0.3], WHITE,
              decal=sign_decal("NO BOMBING. NO RUNNING. NO PETTING THE CLOG.", "#ffffff", "#d8322c", 8.6 / 4.2))


def _brush(isle: Isle) -> None:
    """The back brush: its handle runs out from the beach, its head lies at the
    duck's door, bristles down in the water like the piles of a jetty."""
    b = isle.b
    for sgn in (1.0, -1.0):
        c = CREW[sgn][0]
        box(b, sgn * 57.0, sgn * 87.0, 0.3, 1.6, LANE_Z - 3.8, LANE_Z + 3.8, PLANKS[2], studs=True)
        box(b, sgn * 28.6, sgn * 57.0, 0.2, 1.6, LANE_Z - 5.6, LANE_Z + 5.6, PLANKS[0], studs=True)
        for x0 in (57.0, 80.0):
            box(b, sgn * x0, sgn * (x0 + 1.4), 1.6, 1.68, LANE_Z - 3.7, LANE_Z + 3.7, c, collide=False)
        for z in (LANE_Z - 5.6, LANE_Z + 5.2):
            box(b, sgn * 29.0, sgn * 56.6, 1.6, 1.7, z, z + 0.4, c, collide=False)
        # corks under the handle, tufts under the head
        for x in (64.0, 74.0):
            b.cyl([sgn * x, (SEABED + 0.3) / 2.0, LANE_Z], [5.4, 0.3 - SEABED, 5.4], "#d8a868")
        box(b, sgn * 30.6, sgn * 55.0, SEABED, 0.2, LANE_Z - 3.4, LANE_Z + 3.4, "#e8dcc0")
        for k in range(12):
            x = 30.4 + k * 2.2
            for z in (LANE_Z - 5.0, LANE_Z + 3.6):
                box(b, sgn * x, sgn * (x + 1.3), SEABED, 0.2, z, z + 1.4, ("#fff8e6", "#f0e4c4")[k % 2])
        # lamps on matches, and the way to everywhere
        for x, z in ((60.0, LANE_Z - 3.2), (76.0, LANE_Z + 3.2), (44.0, LANE_Z - 4.9), (33.0, LANE_Z + 4.9)):
            _matchlamp(b, sgn * x, 1.6, z)


def _matchlamp(b: ArenaArea, x: float, y: float, z: float, h: float = 5.6, glow: str = "#ffd97a") -> None:
    """A lit match for a lamp post."""
    b.cyl([x, y + h / 2.0, z], [0.6, h, 0.6], STICK[2])
    b.cyl([x, y + h + 0.5, z], [1.1, 1.3, 1.1], "#e8432e")
    b.box([x, y + h + 1.8, z], [1.0, 1.4, 1.0], glow, material="neon")
    b.box([x, y + h + 2.6, z], [0.5, 0.9, 0.5], "#fff2b0", material="neon", collide=False)


# ============================================================= the shipyard
SUB = (52.0, 82.0, 18.0)                      # the submarine: its ends (x) and its middle line (z)


def _shipyard(isle: Isle) -> None:
    """The bath-toy shipyard: a clockwork submarine run half ashore, open at the
    bow (its key and its screw are a rig), and stacking cups to hop up, each on
    its own, to the lookout on the last."""
    b = isle.b
    x0, x1, zc = SUB
    for sgn in (1.0, -1.0):
        hull, band, belly = ("#12a8a0", "#ffd52e", "#0e8a90") if sgn > 0 else ("#ff7a2e", "#fff0c0", "#d85a1c")
        m = Mass((2.0, 2.0, 2.0), (x0, SEABED, zc - 8.0))

        def skin(x: float, y: float, z: float) -> Optional[str]:
            u = 0.0
            if x > x1 - 8.0:
                u = (x - (x1 - 8.0)) / 8.0
            elif x < x0 + 4.0:
                u = (x0 + 4.0 - x) / 7.0
            r = 7.6 * math.sqrt(max(0.0, 1.0 - u * u * 0.8))
            d = math.hypot(z - zc, (y - 4.0) * 1.04)
            if d > r:
                return None
            return band if 3.0 < y < 5.0 else (belly if y < 1.0 else hull)
        m.fill(x0, x1, SEABED, 13.0, zc - 8.0, zc + 8.0, skin)
        # inside: a gangway the length of it, a hatch in each side, the bow open
        m.cut(x0 - 1.0, x1 - 6.0, FLOOR, 9.0, zc - 4.0, zc + 4.0)
        m.cut(x0 + 14.0, x0 + 22.0, FLOOR, 9.0, zc - 9.0, zc + 9.0)
        # portholes
        for x in (x0 + 6.0, x0 + 10.0, x0 + 24.0):
            m.cut(x, x + 2.0, 5.0, 7.0, zc - 9.0, zc + 9.0)
        # the conning tower
        m.fill(x0 + 12.0, x0 + 20.0, 11.0, 17.0, zc - 3.0, zc + 3.0, hull)
        m.lay(b, sides=(sgn,), studs=False)
        ty = 17.0
        box(b, sgn * (x0 + 11.4), sgn * (x0 + 20.6), ty, ty + 0.6, zc - 3.6, zc + 3.6, band)
        b.cyl([sgn * (x0 + 15.0), ty + 3.4, zc], [0.8, 5.6, 0.8], BRASS, material="metal")
        box(b, sgn * (x0 + 15.4), sgn * (x0 + 13.4), ty + 5.2, ty + 6.2, zc - 0.5, zc + 0.5, BRASS, material="metal")
        # steps up to the gangway from the water, at the bow and the hatches
        box(b, sgn * (x0 - 3.0), sgn * x0, SEABED, -0.9, zc - 4.0, zc + 4.0, belly, studs=True)
        for z, s in ((zc - 7.6, -1.0), (zc + 7.6, 1.0)):
            box(b, sgn * (x0 + 14.0), sgn * (x0 + 22.0), SEABED, -0.9, z, z + s * 3.0, belly, studs=True)
        # the cabin: a bench, dials, a rack of crayons for torpedoes
        for k in range(3):
            lying_cyl(b, "x", sgn * (x0 + 6.6), FLOOR + 1.0 + k * 1.3, zc - 3.3, 1.2, 9.0, TOYS[(k * 2 + (0 if sgn > 0 else 1)) % 7], solid=k == 0)
        picture(b, sgn * (x0 + 27.0 - 3.0), FLOOR + 4.6, zc + 4.0 - 0.06, 4.0, 4.0, "bathtub_gauges", "z-", CHROME, t=0.3)
        box(b, sgn * (x0 + 22.6), sgn * (x0 + 23.6), FLOOR, FLOOR + 2.4, zc - 1.6, zc + 1.6, BRASS, material="metal")
        b.cyl([sgn * (x0 + 22.3), FLOOR + 3.4, zc], [2.6, 0.3, 2.6], TOYS[0], r=[0.0, 0.0, math.pi / 2.0], collide=False)
        words(b, sgn * (x0 + 5.0), 4.0, zc + 7.7, 8.4, 1.7, "HMS SOGGY BOTTOM", "z+", "#fff0c0", "#1a3a5a", t=0.2)
        # ---- the cups, each upside down with a number on it
        for k, (x, z, top, d) in enumerate(((52.0, 36.0, 1.6, 11.0), (61.0, 41.0, 5.6, 11.0), (71.0, 37.0, 9.8, 11.0),
                                            (79.0, 45.0, 14.0, 11.5))):
            c = TOYS[(k + (0 if sgn > 0 else 3)) % 7]
            b.cyl([sgn * x, (SEABED + top) / 2.0, z], [d, top - SEABED, d], c)
            b.cyl([sgn * x, top - 0.8, z], [d + 0.7, 1.0, d + 0.7], c)
            b.cyl([sgn * x, top + 0.06, z], [d * 0.7, 0.14, d * 0.7], WHITE, collide=False)
            for j in range(k + 1):
                a = j * math.tau / (k + 1.0)
                r = 0.0 if k == 0 else 2.0
                b.cyl([sgn * x + math.cos(a) * r, top + 0.16, z + math.sin(a) * r], [1.4, 0.12, 1.4], c, collide=False)
        b.cyl([sgn * 83.4, 18.0, 45.0], [0.5, 8.2, 0.5], STICK[0])
        # the lookout's rail, on the last
        for a in range(5):
            an = a * 0.9 + (0.0 if sgn > 0 else 1.0)
            b.cyl([sgn * 79.0 + math.cos(an) * 4.4, 15.6, 45.0 + math.sin(an) * 4.4], [0.4, 3.2, 0.4], STICK[0])


def _ring(isle: Isle) -> None:
    """The swimming ring: a doughnut with icing on it, adrift in the corner."""
    b = isle.b
    cx, cz = 143.0, 84.0
    for sgn in (1.0, -1.0):
        icing = "#ff8ac4" if sgn < 0 else "#6a4030"
        m = Mass((2.0, 2.0, 2.0), (cx - 22.0, SEABED, cz - 22.0))

        def dough(x: float, y: float, z: float) -> Optional[str]:
            r = math.hypot(x - cx, z - cz)
            if abs(r - 14.5) > (6.8 if y < 2.0 else 5.0):
                return None
            return icing if y > 1.0 else "#f2b45e"
        m.fill(cx - 22.0, cx + 22.0, SEABED, 3.0, cz - 22.0, cz + 22.0, dough)
        m.cut(cx + 8.0, cx + 22.0, SEABED, 3.0, cz - 10.0, cz + 2.0, lambda x, y, z: math.hypot(x - cx - 20.0, z - cz + 5.0) < 7.0)   # a bite
        m.lay(b, sides=(sgn,), studs=False)
        for k in range(34):
            a, r = k * 2.4, 11.0 + (k * 7 % 8)
            x, z = cx + math.cos(a) * r, cz + math.sin(a) * r
            if math.hypot(x - cx - 20.0, z - cz + 5.0) < 9.5 or abs(r - 14.5) > 4.0:
                continue
            b.box([sgn * x, 3.09, z], [1.5, 0.18, 0.5], TOYS[k % 7], r=[0.0, k * 1.1, 0.0], collide=False)


# =========================================================== up to the rim
def _towelfall(isle: Isle) -> None:
    """The bath towel hung over the rim behind each ship, its folds as good as
    a stair: the crews' own way up to the high road."""
    b = isle.b
    n = 20
    for sgn in (1.0, -1.0):
        cols = (CLOTH[sgn][0], CLOTH[sgn][1], CLOTH[sgn][2], CLOTH[sgn][1])
        for j in range(4):
            xa, xb = 122.0 + j * 7.0, 129.0 + j * 7.0
            for k in range(n):
                y = -2.0 + (RIM + 0.5 + 2.0) * (k + 1) / n + (0.16 if j % 2 else 0.0)
                za, zb = -86.0 - 40.0 * k / n, -86.0 - 40.0 * (k + 1) / n
                printed(box(b, sgn * xa, sgn * xb, SEABED, y, za, zb, cols[j], studs=True), "bathtub_terry")
            # over the rim and down behind it
            box(b, sgn * xa, sgn * xb, RIM, RIM + 0.5 + (0.16 if j % 2 else 0.0), -141.0, -126.0, cols[j], studs=True)
            # the end of it trailing off through the water towards the beach
            for k in range(4):
                za, zb = -86.0 + k * 7.0, -79.0 + k * 7.0
                box(b, sgn * (xa - k * 2.6), sgn * (xb - k * 2.6), SEABED, -0.7 + (0.12 if j % 2 else 0.0), za, zb, cols[j], studs=True)
            for q in range(3):
                x = xa + 1.0 + q * 2.2
                box(b, sgn * x, sgn * (x + 0.8), RIM, RIM + 0.4, -142.0, -141.0, CLOTH[sgn][1], collide=False)


def _lighthouse(isle: Isle) -> None:
    """The shampoo lighthouse: a bottle with a stair inside it, up three
    flights from a door in the label to a door onto the rim; the pump on its
    top is the lamp (it turns: a rig)."""
    b = isle.b
    x0, x1, z0, z1 = 90.0, 112.0, -EDGE, -103.6
    t = 1.2
    F, H = 0.6, 41.0
    ya, yb = F + 10.2, F + 20.4
    for sgn in (1.0, -1.0):
        c, dark = BOTTLE[sgn]
        glass = {"material": "glass", "alpha": 0.42}

        def X(x: float) -> float:
            return sgn * x
        # its base, its floor
        box(b, X(x0), X(x1), SEABED, F, z0, z1, dark, studs=True)
        # corner ribs, the walls of it between them you can see through
        for xa in (x0, x1 - t):
            for za in (z0, z1 - t):
                box(b, X(xa), X(xa + t), F, H, za, za + t, dark)
        box(b, X(x0), X(x0 + t), F, H, z0 + t, z1 - t, c, **glass)
        box(b, X(x1 - t), X(x1), F, H, z0 + t, z1 - t, c, **glass)
        lo, hi = sorted((X(x0 + t), X(x1 - t)))
        da, db = sorted((X(97.0), X(105.0)))
        holed_wall(b, "x", z1 - t / 2.0, t, lo, hi, F, H, c, holes=[(da, db, F, F + 9.0)], **glass)
        ea, eb = sorted((X(103.0), X(110.4)))
        holed_wall(b, "x", z0 + t / 2.0, t, lo, hi, F, H, c, holes=[(ea, eb, RIM, H)], **glass)
        # the door's frame, the label
        for x in (96.4, 105.0):
            box(b, X(x), X(x + 0.6), F, F + 9.6, z1, z1 + 0.5, WHITE)
        box(b, X(96.4), X(105.6), F + 9.0, F + 9.6, z1, z1 + 0.5, WHITE)
        picture(b, X(101.0), 22.0, z1, 17.0, 17.0, "bathtub_shampoo", "z+", WHITE, t=0.3, collide=True)
        for face, xw in (("x+", x1), ("x-", x0)):
            f = face if sgn > 0 else ("x-" if face == "x+" else "x+")
            picture(b, X(xw), 22.0, (z0 + z1) / 2.0, 16.0, 16.0, "bathtub_shampoo", f, WHITE, t=0.3)
        # the three flights
        zn, zs, mid = z0 + t, z1 - t, (z0 + z1) / 2.0
        flight(b, "x", X(95.8), X(106.2), zn, mid - 0.4, F, ya, STICK[0], fill=F, rise=1.2, studs=True)
        slab(b, tuple(sorted((X(106.2), X(x1 - t)))) + (zn, zs), ya, 0.8, STICK[1], studs=True)
        for k in range(9):
            xa = 106.2 - 10.4 * k / 9.0
            y = ya + (k + 1) * (yb - ya) / 9.0
            box(b, X(xa), X(xa - 10.4 / 9.0), y - 0.8, y, mid + 0.4, zs, STICK[k % 2], studs=True)
        slab(b, tuple(sorted((X(x0 + t), X(95.8)))) + (zn, zs), yb, 0.8, STICK[1], studs=True)
        for k in range(9):
            xa = 95.8 + 10.4 * k / 9.0
            y = yb + (k + 1) * (RIM - yb) / 9.0
            box(b, X(xa), X(xa + 10.4 / 9.0), y - 0.8, y, zn, mid - 0.4, STICK[k % 2], studs=True)
        slab(b, tuple(sorted((X(106.2), X(x1 - t)))) + (zn, mid - 0.4), RIM, 0.8, STICK[1], studs=True)
        # the string it all hangs on, down the middle, and its lamps
        b.cyl([X(101.0), (F + H) / 2.0, mid], [0.8, H - F, 0.8], WHITE)
        for k, y in enumerate((8.0, 18.4, 28.6, 37.0)):
            b.sphere([X(101.0), y, mid], [2.4, 2.4, 2.4], "#fff2b0", material="neon", collide=False)
        # shoulders, neck, the pump's collar
        box(b, X(x0 - 0.4), X(x1 + 0.4), H, H + 1.0, z0 - 0.4, z1 + 0.4, c, studs=True)
        box(b, X(x0 + 3.0), X(x1 - 3.0), H + 1.0, H + 3.4, z0 + 3.0, z1 - 3.0, c, studs=True)
        b.cyl([X(101.0), H + 5.6, mid], [10.0, 4.4, 10.0], WHITE)
        for k in range(10):
            a = k * math.tau / 10.0
            b.box([X(101.0) + math.cos(a) * 5.0, H + 5.6, mid + math.sin(a) * 5.0], [0.5, 4.0, 0.9], CHROME, r=[0.0, -a, 0.0], collide=False)
        b.cyl([X(101.0), H + 10.6, mid], [2.6, 6.0, 2.6], WHITE)


# ============================================================ what lives on the rim
def _house(b: ArenaArea, x0: float, x1: float, z1: float, h: float, colour: str, trim: str, name: str, glass: bool = False,
           lit: str = "#ffe08a") -> None:
    """A bottle somebody lives in: a door, a window either side and one
    upstairs, its label for a shop sign.  Its back is to the tiles."""
    z0 = WALL_Z + 0.3
    y = RIM
    kw: Dict[str, Any] = {"material": "glass", "alpha": 0.82} if glass else {}
    box(b, x0, x1, y, y + h, z0, z1, colour, **kw)
    box(b, x0 + 0.8, x1 - 0.8, y + h, y + h + 1.2, z0, z1 - 0.8, colour, **kw)
    cx, w = (x0 + x1) / 2.0, x1 - x0
    # the door, its step, its lamp
    box(b, cx - 1.7, cx + 1.7, y, y + 5.8, z1, z1 + 0.3, trim)
    box(b, cx - 1.3, cx + 1.3, y, y + 5.4, z1 + 0.3, z1 + 0.42, PLANKS[1])
    b.sphere([cx + 0.8, y + 2.6, z1 + 0.5], [0.4, 0.4, 0.4], BRASS, material="metal", collide=False)
    for dx in ((-w * 0.32, w * 0.32) if w > 7.0 else ()):
        box(b, cx + dx - 1.1, cx + dx + 1.1, y + 2.4, y + 5.2, z1, z1 + 0.24, trim, collide=False)
        box(b, cx + dx - 0.8, cx + dx + 0.8, y + 2.7, y + 4.9, z1 + 0.24, z1 + 0.34, lit, material="neon", collide=False)
    for k in range(int((h - 13.0) // 6.0) + 1 if h > 14.0 else 0):
        for dx in (-w * 0.24, w * 0.24):
            yy = y + 13.4 + k * 6.0
            if yy + 3.0 > y + h:
                continue
            box(b, cx + dx - 1.1, cx + dx + 1.1, yy - 1.4, yy + 1.6, z1, z1 + 0.24, trim, collide=False)
            box(b, cx + dx - 0.8, cx + dx + 0.8, yy - 1.1, yy + 1.3, z1 + 0.24, z1 + 0.34, lit, material="neon", collide=False)
    words(b, cx, y + 8.8, z1, w - 0.8, 3.8, name, "z+", trim, "#2a2a4a", t=0.4, collide=True)


def _town(isle: Isle) -> None:
    """The High Street: the bottles along the back of the rim, and who lives in
    them; the Old Soak, which is open; the mug the toothbrushes stand in; and
    round the corner Captain Quackbeard, who has seen everything and thinks
    very little of it."""
    b = isle.b
    for sgn in (1.0, -1.0):
        def X(x: float) -> float:
            return sgn * x

        def pair(a: float, c: float) -> Tuple[float, float]:
            return tuple(sorted((X(a), X(c))))
        # ---- the Old Soak: a bubble-bath bottle on its side, its front cut out
        x0, x1 = pair(56.0, 76.0)
        z0, z1 = WALL_Z + 0.3, -133.0
        c = "#8a5af0" if sgn < 0 else "#18b8a8"
        slab(b, (x0, x1, z0, z1), RIM + 0.4, 0.4, PLANKS[1], studs=True)
        box(b, x0, x1, RIM + 0.4, RIM + 11.0, z0, z0 + 1.0, c)
        for xa, xb in ((x0, x0 + 1.0), (x1 - 1.0, x1)):
            box(b, xa, xb, RIM + 0.4, RIM + 11.0, z0 + 1.0, z1, c)
        cx = (x0 + x1) / 2.0
        holed_wall(b, "x", z1 - 0.5, 1.0, x0 + 1.0, x1 - 1.0, RIM + 0.4, RIM + 11.0, c,
                   holes=[(cx - 3.6, cx + 3.6, RIM, RIM + 9.0), (x0 + 1.6, cx - 4.4, RIM + 3.4, RIM + 7.6), (cx + 4.4, x1 - 1.6, RIM + 3.4, RIM + 7.6)])
        slab(b, (x0 - 0.6, x1 + 0.6, z0, z1 + 0.8), RIM + 11.8, 0.8, c, studs=True)
        box(b, x0 + 1.2, x1 - 1.2, RIM + 11.8, RIM + 13.0, z0, z1 - 1.2, c, studs=True)
        lying_cyl(b, "x", X(77.6), RIM + 5.4, (z0 + z1) / 2.0, 5.0, 3.2, WHITE)
        words(b, cx, RIM + 10.2, z1 + 0.8, 14.0, 2.6, "THE OLD SOAK" if sgn > 0 else "THE DIRTY DUCK", "z+", "#ffd52e", "#3a1a5a", t=0.4)
        # the bar, the shelf behind it, stools, a barrel, the lamp
        box(b, X(58.4), X(66.0), RIM + 0.4, RIM + 3.4, z0 + 3.4, z0 + 4.8, PLANKS[0])
        box(b, X(58.2), X(66.2), RIM + 3.4, RIM + 3.8, z0 + 3.2, z0 + 5.0, STICK[0])
        box(b, X(58.0), X(66.0), RIM + 6.2, RIM + 6.6, z0 + 1.0, z0 + 2.0, STICK[1], collide=False)
        for k in range(6):
            b.cyl([X(58.8 + k * 1.3), RIM + 7.3, z0 + 1.5], [0.8, 1.4, 0.8], TOYS[(k + 2) % 7], collide=False)
        for k in range(3):
            b.cyl([X(59.8 + k * 2.4), RIM + 1.4, z0 + 6.4], [1.4, 2.0, 1.4], TOYS[(k * 3) % 7])
        b.cyl([X(71.6), RIM + 1.5, z0 + 4.6], [3.8, 2.2, 3.8], "#c8763c")
        b.cyl([X(71.6), RIM + 2.8, z0 + 4.6], [4.6, 0.4, 4.6], STICK[2])
        box(b, cx - 0.1, cx + 0.1, RIM + 8.8, RIM + 11.0, -137.6, -137.4, ROPE, collide=False)
        b.sphere([cx, RIM + 8.2, -137.5], [1.8, 1.8, 1.8], "#ffe08a", material="neon", collide=False)
        # ---- the neighbours
        xa, xb = pair(79.4, 88.4)
        _house(b, xa, xb, -134.4, 27.0, "#ff6f9e" if sgn < 0 else "#3aa0f0", "#fff6e2", "KRAKEN CONDITIONER")
        cx = (xa + xb) / 2.0
        b.cyl([cx, RIM + 30.4, -138.4], [4.6, 4.4, 4.6], WHITE)
        xa, xb = pair(91.0, 99.0)
        _house(b, xa, xb, -135.0, 17.0, "#ffc24a", "#fff6e2", "EAU DE BILGE", glass=True)
        cx = (xa + xb) / 2.0
        b.cyl([cx, RIM + 19.4, -138.6], [3.0, 2.6, 3.0], GOLD[0], material="metal")
        b.sphere([cx + sgn * 3.2, RIM + 20.0, -138.6], [4.2, 3.6, 3.6], "#e8432e", collide=False)
        # ---- the tooth mug
        mx, mz = X(113.0), -137.4
        b.cyl([mx, RIM + 7.0, mz], [9.0, 14.0, 9.0], "#f8f6ee")
        for y, c2 in ((RIM + 3.0, CREW[sgn][0]), (RIM + 11.0, CREW[sgn][0])):
            b.cyl([mx, y, mz], [9.2, 1.0, 9.2], c2)
        words(b, mx, RIM + 7.0, mz + 4.44, 5.0, 3.0, "TEETH", "z+", "#f8f6ee", "#d8322c", t=0.2, collide=True)
        for k, (dx, dz, lean, c2) in enumerate(((-2.0, 0.6, 0.16, 0), (1.6, 0.9, -0.12, 4), (0.4, -1.8, 0.05, 6))):
            hx = mx + dx - lean * 26.0
            rod(b, (mx + dx, RIM + 12.0, mz + dz), (hx, RIM + 38.0, mz + dz), 1.3, TOYS[c2], kind="cyl")
            b.box([hx - lean * 2.0, RIM + 41.0, mz + dz], [1.7, 7.0, 1.2], TOYS[c2], r=[0.0, 0.0, lean], collide=False)
            b.box([hx - lean * 2.0, RIM + 41.2, mz + dz + 1.4], [1.4, 6.0, 1.8], WHITE, r=[0.0, 0.0, lean], collide=False)
        # ---- street furniture: lamps, a bench out of a hairgrip, bottle-cap tubs
        for x in (54.0, 77.8, 101.0, 118.6):
            _matchlamp(b, X(x), RIM, -126.4, 6.4)
        for k, x in enumerate((90.0, 116.0, 154.0, 165.0)):
            cy = RIM + 0.9
            z = -130.6 if x > 100.0 else -133.0
            b.cyl([X(x), cy, z], [3.4, 1.8, 3.4], TOYS[(k * 2 + 1) % 7])
            for j in range(3):
                a = j * 2.1
                b.box([X(x) + math.cos(a) * 0.7, cy + 2.0, z + math.sin(a) * 0.7], [0.24, 2.4, 0.24], "#3fa85a", collide=False)
                b.sphere([X(x) + math.cos(a) * 0.7, cy + 3.3, z + math.sin(a) * 0.7], [1.2, 1.0, 1.2], TOYS[(j * 2 + k) % 7], collide=False)
        # ---- the toothpaste, stood on its cap in the corner
        tx = X(160.0)
        b.cyl([tx, RIM + 2.0, -136.6], [5.0, 4.0, 5.0], WHITE)
        for k in range(6):
            w, d = 9.0 + k * 0.5, 6.4 - k * 1.0
            box(b, tx - w / 2.0, tx + w / 2.0, RIM + 4.0 + k * 4.0, RIM + 8.0 + k * 4.0, -136.6 - d / 2.0, -136.6 + d / 2.0,
                (CREW[sgn][0], WHITE)[k % 2])
        words(b, tx, RIM + 14.0, -136.6 + 2.0, 8.0, 3.8, "PLANK MINT PASTE", "z+", WHITE, "#1f7a5a", t=0.6, collide=True)
        _quackbeard(b, X(176.6), -132.0, sgn)


def _quackbeard(b: ArenaArea, x: float, z: float, sgn: float) -> None:
    """A rubber duck with an eyepatch, all in boxes like every animal here."""
    m = Mass((1.0, 1.0, 1.0), (-6.0, RIM, -8.0))

    def shape(px: float, y: float, pz: float) -> Optional[str]:
        yy = y - RIM
        if yy < 7.0:
            a, c = (5.0, 6.6) if 1.0 < yy < 5.0 else (4.2, 5.6)
            if (px / a) ** 2 + (pz / c) ** 2 <= 1.0:
                return DUCK[1 if yy < 4.0 else 2]
            return DUCK[3] if pz < -4.0 and abs(px) < 2.0 and yy > 4.0 and pz > -8.0 else None
        r = 3.9 if 8.0 < yy < 13.0 else 3.1
        return DUCK[2] if yy < 14.0 and px * px + (pz - 2.4) ** 2 <= r * r else None
    m.fill(-6.0, 6.0, RIM, RIM + 14.0, -8.0, 8.0, shape)
    m.ox, m.oz = x - 6.0, z - 8.0
    m.lay(b, studs=False)
    # the bill, the good eye, the patch and its strap, the hat
    y = RIM
    box(b, x - 1.8, x + 1.8, y + 8.6, y + 9.8, z + 6.2, z + 9.0, BEAK[0])
    e = -sgn
    b.box([x + e * 1.7, y + 11.0, z + 6.4], [1.0, 1.4, 0.4], "#1a1a24", collide=False)
    b.box([x + e * 1.9, y + 11.4, z + 6.62], [0.3, 0.4, 0.1], WHITE, collide=False)
    b.box([x - e * 1.7, y + 11.0, z + 6.4], [2.0, 2.0, 0.5], "#22242c", collide=False)
    box(b, x - 3.7, x + 3.7, y + 12.0, y + 12.4, z - 1.6, z + 6.35, "#22242c")
    box(b, x - 4.6, x + 4.6, y + 14.0, y + 14.8, z - 1.6, z + 6.4, "#22242c")
    box(b, x - 3.0, x + 3.0, y + 14.8, y + 17.0, z - 0.4, z + 5.0, "#22242c")
    b.box([x, y + 15.8, z + 5.1], [1.6, 1.4, 0.2], WHITE, collide=False)


def _southrim(isle: Isle) -> None:
    """Along the south rim, what a good long bath needs: a mug of cocoa, three
    candles (their flames are a rig), a jar of salts, towels rolled up for
    somebody's head."""
    b = isle.b
    z = 134.0
    for sgn in (1.0, -1.0):
        for x, h, d, c in ((100.0, 12.0, 9.0, "#ffd8ec"), (112.0, 8.0, 8.0, "#d8f0ff"), (122.0, 16.0, 9.0, "#fff2c8")):
            b.cyl([sgn * x, RIM + h / 2.0, z + 1.0], [d, h, d], c)
            b.cyl([sgn * x, RIM + h - 0.1, z + 1.0], [d * 0.72, 0.4, d * 0.72], "#fffbe8", material="neon", collide=False)
            b.cyl([sgn * x, RIM + h + 0.7, z + 1.0], [0.3, 1.4, 0.3], "#2a2a2a", collide=False)
            for k in range(4):
                a = k * 1.7 + x
                l = 2.4 + (k * 1.7) % 3.0
                b.box([sgn * x + math.cos(a) * d * 0.47, RIM + h - l / 2.0, z + 1.0 + math.sin(a) * d * 0.47], [1.1, l, 1.1], c, collide=False)
        # the salts, in layers
        jx = sgn * 66.0
        for k in range(5):
            b.cyl([jx, RIM + 1.5 + k * 2.6, z + 1.0], [11.0, 2.6, 11.0], ("#ff9ad0", "#fff2f8", "#9ad8ff", "#fff2f8", "#c8a0ff")[k])
        b.cyl([jx, RIM + 9.0, z + 1.0], [12.0, 18.0, 12.0], "#e0f8ff", material="glass", alpha=0.3)
        b.cyl([jx, RIM + 19.0, z + 1.0], [9.0, 2.0, 9.0], "#d8a868")
        words(b, jx, RIM + 7.0, z - 4.8, 7.0, 4.0, "OLD SALTS", "z-", "#fff6e2", "#a8432a", t=0.3, collide=True)
        # cotton reels and a nailbrush for a bench
        for k, (x, c) in enumerate(((148.0, 0), (154.0, 4), (160.0, 2))):
            b.cyl([sgn * x, RIM + 2.6, z + 1.0], [3.6, 4.2, 3.6], TOYS[c])
            for y in (0.3, 4.9):
                b.cyl([sgn * x, RIM + y, z + 1.0], [5.4, 0.6, 5.4], STICK[0])
    # ---- the cocoa, to the west of the middle; two of the crew in it (a rig)
    mx = -30.0
    b.cyl([mx, RIM + 7.0, z + 1.0], [18.0, 14.0, 18.0], "#e8432e")
    b.cyl([mx, RIM + 14.06, z + 1.0], [15.6, 0.3, 15.6], "#8a5230", collide=False)
    b.add("torus", [mx, RIM + 14.0, z + 1.0], [18.6, 5.0, 18.6], "#ff5c44", collide=False)
    b.add("torus", [mx - 10.6, RIM + 7.4, z + 1.0], [9.0, 6.0, 9.0], "#e8432e", r=[math.pi / 2.0, 0.0, 0.0], collide=False)
    for dx, dz, c in ((-3.0, -2.4, 0), (2.6, 3.0, 1), (4.4, -3.4, 0)):
        b.cyl([mx + dx, RIM + 14.6, z + 1.0 + dz], [3.4, 1.8, 3.4], ("#fff8f4", "#ffd0e0")[c])
    words(b, mx, RIM + 7.0, z - 7.9, 10.0, 5.0, "WORLD'S BEST BATHER", "z-", "#fff6e2", "#d8322c", t=0.3, collide=True)
    # ... and to the east a stack of dry biscuits
    for k in range(5):
        b.cyl([30.0 + (k % 2) * 0.6, RIM + 1.0 + k * 2.0, z + 1.0 - (k % 3) * 0.4], [15.0, 1.9, 15.0], ("#e2a858", "#d89a48")[k % 2])
        for j in range(5):
            a = j * 1.3 + k
            if k == 4:
                b.cyl([30.0 + math.cos(a) * 4.4, RIM + 10.02, z + 0.6 + math.sin(a) * 4.0], [1.6, 0.3, 1.6], "#6a4028", collide=False)
    # ---- towels rolled up behind somebody's head
    for k, (y, zz, c) in enumerate(((RIM + 3.0, z - 3.0, "#ff9ac8"), (RIM + 3.0, z + 3.6, "#fff6e2"), (RIM + 8.0, z + 0.4, "#8ae0d0"))):
        lying_cyl(b, "x", 0.0, y, zz, 6.6, 30.0 - k * 2.0, c)


def _foam(isle: Isle) -> None:
    """The Foam Alps, over whatever else of the bather there is: a white range
    from the back of the book up to the rim, a matchbox chalet on it, the
    snorkel -- they are holding their breath, and have been since tea."""
    b = isle.b
    m = Mass((4.0, 2.0, 4.0), (-60.0, SEABED - 0.6, 96.0))

    def height(x: float, z: float) -> float:
        if z < 105.6:
            return -4.0 if abs(abs(x) - KNEE_X) < 12.0 or z < 100.0 else 3.0 + 3.0 * noise(x * 0.9, z)
        u = (z - 105.6) / 20.0
        peaks = 7.0 * math.exp(-((x + 40.0) / 13.0) ** 2) + 5.6 * math.exp(-((x - 42.0) / 12.0) ** 2) + 3.4 * math.exp(-((x - 16.0) / 7.0) ** 2)
        return min(29.0, 17.0 + 9.0 * u + peaks * (0.55 + 0.45 * u) + 2.0 * noise(x * 0.9 + 3.0, z * 0.9))
    m.fill(-60.0, 60.0, SEABED - 0.6, 30.0, 96.0, 124.0,
           lambda x, y, z: FOAM[0 if y > height(x, z) - 2.0 else (1 if noise(x, z + y) > -0.3 else 2)] if y < height(x, z) else None)
    m.lay(b, decal="bathtub_foam", cap=(4, 8, 4))
    rng = random.Random(41)
    for _ in range(70):
        x, z = rng.uniform(-57.0, 57.0), rng.uniform(99.0, 124.0)
        d = rng.uniform(2.4, 6.0)
        y = floor(b, x, z, 32.0)
        if y < 1.0 or (abs(x) < 7.0 and z > 108.0):
            continue
        b.sphere([x, y, z], [d, d * 0.8, d], FOAM[rng.randrange(4)], collide=False)
    # up onto the rim
    for sgn in (1.0, -1.0):
        xa, xb = sorted((sgn * 20.0, sgn * 30.0))
        flight(b, "z", 118.0, EDGE, xa, xb, 26.0, RIM, FOAM[1], fill=20.0, rise=1.0, studs=True)
        # ... and across from the back of the book
        xa, xb = sorted((sgn * 36.0, sgn * 47.0))
        flight(b, "z", BOOK_R[3] + 1.6, 109.6, xa, xb, 24.4, 26.4, FOAM[0], fill=18.0, rise=1.0, studs=True)
    # the snorkel
    y = floor(b, 0.0, 114.0, 32.0)
    b.cyl([0.0, (y + 52.0) / 2.0, 114.0], [5.0, 52.0 - y, 5.0], "#2f9cf0")
    for yy in (y + 6.0, y + 14.0):
        b.cyl([0.0, yy, 114.0], [5.5, 1.0, 5.5], WHITE)
    b.cyl([0.0, 55.0, 114.0], [5.6, 6.0, 5.6], "#ff7a14")
    b.cyl([0.0, 58.1, 114.0], [4.2, 0.3, 4.2], "#5a2a10", collide=False)
    words(b, 0.0, y + 10.0, 111.4, 9.0, 4.4, "HOLDING MY BREATH. DO NOT DISTURB.", "z-", "#ffffff", "#d8322c", t=0.3, collide=True)
    # the chalet
    hx, hz = -40.0, 119.0
    hy = floor(b, hx, hz, 32.0)
    box(b, hx - 5.0, hx + 5.0, hy, hy + 6.0, hz - 3.4, hz + 3.4, "#ffd52e")
    words(b, hx, hy + 3.4, hz - 3.4, 9.0, 4.4, "SAFETY MATCHES", "z-", "#ffd52e", "#d8322c", t=0.16)
    for s in (-1.0, 1.0):
        b.box([hx, hy + 7.3, hz + s * 2.1], [11.4, 0.5, 5.4], "#d8322c", r=[s * 0.56, 0.0, 0.0], collide=False)
    box(b, hx - 5.0, hx + 5.0, hy + 6.0, hy + 8.0, hz - 1.6, hz + 1.6, "#ffd52e")


def _block(b: ArenaArea, x: float, y: float, z: float, ch: str, k: int, s: float = 6.0) -> None:
    """A wooden alphabet block, its letter on every side."""
    c = TOYS[k % 7]
    printed(b.box([x, y + s / 2.0, z], [s, s, s], "#fff2d6"), sign_decal(ch, "#fff2d6", c, 1.0))
    for dy in (0.3, s - 0.3):
        b.box([x, y + dy, z], [s + 0.16, 0.5, s + 0.16], c)


def _rimwalk(isle: Isle) -> None:
    """The ends of the rim, behind the ships: a row of bathing huts under each
    crew's towel, alphabet blocks, benches bent out of hairgrips."""
    b = isle.b
    for sgn in (1.0, -1.0):
        def X(x: float) -> float:
            return sgn * x
        main = CREW[sgn][0]
        # ---- five huts, each in its own stripes, a number over the door
        for k in range(5):
            zc = -28.0 + k * 14.0
            c = (main, TOYS[2], TOYS[3 if sgn > 0 else 1], TOYS[6], TOYS[5])[k]
            x0, x1, z0, z1 = 179.4, 185.9, zc - 4.0, zc + 4.0
            box(b, X(x0), X(x1), RIM, RIM + 0.5, z0 - 0.3, z1 + 0.3, STICK[1], studs=True)
            for j in range(4):
                za = z0 + j * 2.0
                box(b, X(x0), X(x1), RIM + 0.5, RIM + 8.5, za, za + 2.0, c if j % 2 else WHITE)
            for j, (w, dy) in enumerate(((4.6, 0.0), (3.2, 1.1), (1.8, 2.2))):
                box(b, X(x0 - 0.7), X(x1), RIM + 8.5 + dy, RIM + 9.6 + dy, zc - w, zc + w, c if j % 2 == 0 else WHITE)
            box(b, X(x0), X(x0 - 0.22), RIM + 0.5, RIM + 6.6, zc - 1.7, zc + 1.7, WHITE)
            box(b, X(x0 - 0.22), X(x0 - 0.34), RIM + 0.5, RIM + 6.2, zc - 1.3, zc + 1.3, c)
            b.sphere([X(x0 - 0.5), RIM + 3.2, zc + 0.8], [0.4, 0.4, 0.4], BRASS, material="metal", collide=False)
            words(b, X(x0), RIM + 7.5, zc, 1.9, 1.5, str(k + 1), "x-" if sgn > 0 else "x+", WHITE, "#2a2a4a", t=0.26, collide=True)
        # ---- blocks: a stack at each end of the row
        for z, letters in ((-62.0, "ABC"), (62.0, "YOB"), (-98.0, "YOC"), (94.0, "BAY")):
            for j, ch in enumerate(letters):
                _block(b, X(182.0 - (0.4 if j == 2 else 0.0)), RIM + (6.0 if j == 2 else 0.0), z + (0.0 if j == 2 else (j * 2 - 1) * 3.3), ch, "ABCYO".index(ch) * 2)
        # ---- hairgrip benches, match lamps, a signpost
        for z in (-46.0, 46.0, -80.0, 78.0):
            for dy, c in ((1.9, "#3a3f47"), (3.6, "#4c525c")):
                box(b, X(181.4 + (dy - 1.9) * 0.9), X(183.2 + (dy - 1.9) * 0.9), RIM + dy - 0.3, RIM + dy, z - 3.6, z + 3.6, c)
            for dz in (-2.8, 2.8):
                box(b, X(181.6), X(183.0), RIM, RIM + 1.6, z + dz - 0.3, z + dz + 0.3, "#3a3f47")
        for z in (-108.0, -54.0, 0.0, 54.0, 108.0):
            _matchlamp(b, X(169.8), RIM, z, 6.4)
        for z, text, to in ((-36.0 - 4.0, "HIGH STREET", -1.0), (38.0, "THE ALPS", 1.0)):
            b.cyl([X(179.0), RIM + 2.6, z], [0.5, 5.2, 0.5], STICK[1])
            words(b, X(178.8), RIM + 4.4, z, 5.4, 1.7, text, "x-" if sgn > 0 else "x+", "#fff6e2", "#1f6f8c", t=0.3, collide=True)


def _flotsam(isle: Isle) -> None:
    """Between the islands: cotton pads for lily pads, corks, bottle caps, a ship
    in a bottle gone aground, a whale that squirts."""
    b = isle.b
    pads = ((100.0, -67.0), (97.0, -76.0), (102.0, -86.0), (100.0, -96.5), (87.0, -78.0), (46.0, 4.0), (40.0, -30.0), (46.0, -44.0),
            (56.0, -54.0), (120.0, 72.0), (118.0, 58.0), (54.0, 58.0), (152.0, 58.0), (128.0, -60.0))
    for sgn in (1.0, -1.0):
        for k, (x, z) in enumerate(pads):
            d = 9.0 + (k * 3 % 4)
            c = ("#ffffff", "#ffe2f0", "#e2f4ff")[k % 3]
            b.cyl([sgn * x, (SEABED - 0.3) / 2.0 - 0.0, z], [d, -0.3 - SEABED, d], c)
            b.cyl([sgn * x, -0.24, z], [d * 0.6, 0.12, d * 0.6], ("#ffd0e6", "#ffffff", "#c8e8ff")[k % 3], collide=False)
            if k % 2:
                for j in range(3):
                    a = j * 2.1 + k
                    px, pz, h = sgn * x + math.cos(a) * (d * 0.5 + 0.7), z + math.sin(a) * (d * 0.5 + 0.7), 4.0 + j
                    b.cyl([px, SEABED + (h + 3.0) / 2.0, pz], [0.4, h + 3.0, 0.4], ("#8ae0ff", "#ffb0d8")[j % 2], collide=False)
                    b.sphere([px, h + 0.6, pz], [1.1, 1.8, 1.1], "#ffffff", collide=False)
        # ---- the ship in the bottle, on its side in the shallows
        bx, bz = 56.0, -41.0
        for x, d, l, kind in ((bx, 13.0, 20.0, 0), (bx - 12.6, 6.4, 6.0, 1)):
            b.cyl([sgn * x, 2.6, bz], [d, l, d], "#a8f0dc", r=[0.0, 0.0, math.pi / 2.0], material="glass", alpha=0.34, collide=False)
            s = d * 0.84
            b.box([sgn * x, 2.6, bz], [l, s, s], "#a8f0dc", alpha=0.0)
        b.cyl([sgn * (bx + 10.4), 2.6, bz], [13.2, 1.0, 13.2], "#8ae0c8", r=[0.0, 0.0, math.pi / 2.0], material="glass", alpha=0.5, collide=False)
        b.cyl([sgn * (bx - 17.4), 2.6, bz], [5.4, 4.0, 5.4], "#d8a868", r=[0.0, 0.0, math.pi / 2.0], collide=False)
        box(b, sgn * (bx - 5.4), sgn * (bx + 6.0), -1.4, 0.8, bz - 1.9, bz + 1.9, "#8a4a26", collide=False)
        box(b, sgn * (bx + 3.0), sgn * (bx + 6.4), 0.8, 2.2, bz - 1.8, bz + 1.8, "#8a4a26", collide=False)
        for k, dx in enumerate((-3.0, 1.0, 4.6)):
            box(b, sgn * (bx + dx - 0.15), sgn * (bx + dx + 0.15), 0.8, 7.4 - abs(dx - 1.0) * 0.4, bz - 0.15, bz + 0.15, TIMBER, collide=False)
            box(b, sgn * (bx + dx + 0.2), sgn * (bx + dx + 0.5), 3.0, 6.2 - abs(dx - 1.0) * 0.4, bz - 1.8, bz + 1.8, CREW[sgn][0], collide=False)
        # corks and caps
        for k, (x, z) in enumerate(((36.0, -52.0), (70.0, -32.0), (44.0, 60.0 - 4.0), (126.0, 4.0), (124.0, -28.0), (160.0, 20.0))):
            b.cyl([sgn * x, -1.1, z], [3.2, 3.6, 3.2], ("#d8a868", "#e8b87a")[k % 2])
        for k, (x, z) in enumerate(((66.0, -24.0), (42.0, 14.0), (126.0, 44.0))):
            b.cyl([sgn * x, -1.4, z], [6.4, 3.0, 6.4], TOYS[(k * 2 + (0 if sgn > 0 else 1)) % 7])
            b.cyl([sgn * x, 0.16, z], [4.6, 0.12, 4.6], WHITE, collide=False)
    _whale(isle)


def _whale(isle: Isle) -> None:
    """The squirting whale, aground between the duck and the book, all square
    as every beast here is (its spout is a rig)."""
    b = isle.b
    m = Mass((2.0, 2.0, 2.0), (-10.0, SEABED, 32.0))

    def shape(x: float, y: float, z: float) -> Optional[str]:
        half = 7.0 if y < 3.0 else 5.0
        if 34.0 < z < 52.0 and abs(x) < half - (1.6 if z < 36.0 or z > 48.0 else 0.0) and y < 5.0:
            return "#f4fbff" if y < -1.0 else "#2f8fe8"
        if z >= 52.0 and z < 56.0 and abs(x) < 3.0 and 0.0 < y < 5.0:
            return "#2f8fe8"
        if z >= 56.0 and z < 60.0 and abs(x) < 7.0 and 3.0 < y < 7.0 and abs(x) > (y - 3.0):
            return "#2378cc"
        return None
    m.fill(-10.0, 10.0, SEABED, 7.0, 32.0, 60.0, shape)
    m.lay(b, studs=True)
    for sgn in (1.0, -1.0):
        b.box([sgn * 6.0, 1.6, 36.4], [0.3, 1.8, 1.4], "#ffffff", collide=False)
        b.box([sgn * 6.12, 1.5, 36.2], [0.3, 1.1, 0.8], "#1a2030", collide=False)
        box(b, sgn * 7.0, sgn * 10.4, 0.2, 1.0, 42.0, 46.0, "#2378cc")
    box(b, -3.4, 3.4, 0.0, 0.3, 33.7, 34.02, "#1a4a8a")
    b.cyl([0.0, 5.2, 40.0], [2.0, 0.6, 2.0], "#1a4a8a", collide=False)


# ============================================================== treasure
def _treasure(isle: Isle) -> None:
    """Where X marks the spot, what lies about, and where the bubbles come up."""
    b = isle.b

    def dig(x: float, z: float, name: str, below: float = 60.0) -> None:
        isle.dig(x, floor(b, x, z, below), z, name)

    def loot(x: float, z: float, kind: str, name: str, below: float = 60.0) -> None:
        isle.loot(x, floor(b, x, z, below), z, kind, name)
    for sgn in (1.0, -1.0):
        dig(sgn * 101.5, -48.0, "the flannel dunes")
        dig(sgn * 71.0, -90.0, "the top of the soap")
        dig(sgn * 64.0, -80.0, "the soap works", 6.0)
        dig(sgn * 86.0, 102.0, "the sponge's cavern", 6.0)
        dig(sgn * 72.0, 86.0, "the puff jungle")
        dig(sgn * 32.0, 90.0, "the X on the page")
        dig(sgn * 96.0, -130.2, "the High Street")
        dig(sgn * 42.0, -88.0, "the pipes", -10.0)
        loot(sgn * 104.0, 36.0, "any", "the flannel beach")
        loot(sgn * 49.0, -79.0, "any", "the soap works", 6.0)
        loot(sgn * 63.0, 18.0, "bar", "the submarine", 6.0)
        loot(sgn * 79.0, 45.0, "any", "the last cup")
        loot(sgn * 34.0, 50.0, "any", "the shin")
        loot(sgn * 104.0, 90.0, "any", "the sponge's tunnel", 6.0)
        loot(sgn * 143.0, 84.0, "gem", "the middle of the ring", 0.0)
        loot(sgn * 69.0, -137.0, "bar", "the Old Soak", 36.0)
        loot(sgn * 24.0, 72.0, "any", "the pipes", -10.0)
        loot(sgn * 14.6, -28.6, "any", "the duck's back", 20.0)
        loot(sgn * 10.0, 16.0, "bar", "behind the duck's eyes", 32.0)
        # where the bubbles rise
        for x, z in ((30.0, -58.0), (62.0, -56.0), (92.0, -84.0), (48.0, -4.0), (40.0, 12.0), (56.0, 54.0), (122.0, 40.0), (124.0, -34.0)):
            b.mark("bubble", sgn * x, SEA_TOP, z)
    dig(0.0, -26.0, "the bilge", -10.0)
    dig(0.0, 85.0, "the smugglers' raft", 6.0)
    loot(0.0, -92.0, "gem", "the end of the spout")
    loot(20.0, -139.6, "gem", "the window sill", 73.0)
    loot(-14.0, -98.6, "bar", "the hoard down the drain", -10.0)
    loot(10.0, 130.0, "any", "the south rim")
    for x, z in ((30.0, -94.0), (-30.0, -94.0), (20.0, 50.0), (-20.0, 50.0)):
        b.mark("bubble", x, SEA_TOP, z)
    # everywhere there is air under the water's level
    dry = [DRAIN, BILGE, JOINT, MAIN_N, MAIN_S, NORTH_ARM, mirror(NORTH_ARM), SOUTH_ARM, mirror(SOUTH_ARM), SOAP_STAIR,
           mirror(SOAP_STAIR), SPONGE_STAIR, mirror(SPONGE_STAIR), DUCK_STAIR]
    b.extra["dry"] = [[r[0], r[1], r[2], r[3], SEABED - 0.6] for r in dry] + \
        [[r[0], r[1], r[2], r[3], 1.0] for r in WELLS + [mirror(r) for r in WELLS[:2]]]


def _meta(isle: Isle) -> None:
    b = isle.b
    for x, z, name in ((-SHIP_X, 0.0, "the Scarlet Queen"), (SHIP_X, 0.0, "the Blue Marlin"), (0.0, -20.0, "the King of the Bath"),
                       (0.0, 83.0, "the storybook"), (0.0, -84.0, "the plughole"), (61.0, -81.0, "Mount Soapmore"),
                       (-61.0, -81.0, "Mount Soapmore"), (86.0, 94.0, "the sponge jungle"), (-86.0, 94.0, "the sponge jungle"),
                       (101.0, 0.0, "the flannel beach"), (-101.0, 0.0, "the flannel beach"), (68.0, 24.0, "the shipyard"),
                       (-68.0, 24.0, "the shipyard"), (101.0, -114.0, "the shampoo lighthouse"), (-101.0, -114.0, "the shampoo lighthouse")):
        b.landmark(x, z, name)
    b.camera(0.0, 62.0, 120.0, 0.0, 22.0, -40.0)
    b.camera(-128.0, 34.0, 40.0, 20.0, 18.0, -40.0)
    b.camera(56.0, 38.0, -110.0, -20.0, 14.0, 20.0)
    b.camera(0.0, 58.0, -84.0, 0.0, 20.0, 60.0)
    b.camera(104.0, 9.0, 30.0, 10.0, 24.0, 10.0)
    b.camera(0.0, -10.5, -68.0, 0.0, -13.0, -100.0)
    b.extra.update({"twist": "bubbles", "bubbles_every": [38.0, 52.0], "bubbles_for": 28.0, "warn": 6.0, "accent": "#7ad8f0",
                    "twist_line": "the tap is running, and here come the bubbles"})


# ================================================================== life
def _life(isle: Isle) -> None:
    """Everything that moves (static/js/worlds/plunder_bay/bathtub.js)."""
    b = isle.b
    rng = random.Random(77)
    # ---- the water works
    b.rig("bathtub_tap", 0.0, SPOUT_TOP - 11.6, -88.0)
    b.rig("bathtub_drain", 0.0, SEA_TOP, -84.0, low=DRAIN_FLOOR + 1.1)
    spots: List[List[float]] = []
    for _ in range(900):
        x, z = rng.uniform(-166.0, 166.0), rng.uniform(-120.0, 120.0)
        if len(spots) >= 72:
            break
        if floor(b, x, z, 4.0) > SEABED + 0.1 or (abs(x) < 14.0 and -100.0 < z < -68.0) or \
                any(math.hypot(x + b.ox - s[0], z + b.oz - s[2]) < 13.0 for s in spots):
            continue
        spots.append(b.at(x, SEA_TOP, z))
    b.rig("bathtub_foam", 0.0, 0.0, 0.0, spots=spots)
    b.rig("bathtub_motes", 0.0, 0.0, 0.0, n=80)
    for sgn in (1.0, -1.0):
        b.rig("bathtub_fizz", sgn * 28.0, SEA_TOP + 0.1, -112.0, r=9.0,
              colours=["#c8a0ff", "#9af0c0", "#ffb0a0"] if sgn > 0 else ["#ff9ad0", "#ffe27a", "#8ad8ff"])
    for k, (x, y, z, w, h, s) in enumerate(((0.0, 0.0, -112.0, 34.0, 60.0, 1.2), (-70.0, 0.0, -34.0, 40.0, 46.0, 1.0),
                                            (70.0, 0.0, -34.0, 40.0, 46.0, 1.0), (-146.0, 0.0, 70.0, 30.0, 40.0, 0.9),
                                            (146.0, 0.0, 70.0, 30.0, 40.0, 0.9), (-30.0, RIM + 14.0, 135.0, 5.0, 22.0, 0.45))):
        b.rig("bathtub_steam", x, y, z, w=w, h=h, s=s, seed=k)
    # ---- somebody enormous
    for sgn in (1.0, -1.0):
        toes = []
        for k in range(5):
            x = 23.6 + (0.0 if k == 0 else 4.9 + (k - 1) * 4.1)
            toes.append(b.at(sgn * x, 5.6 if k == 0 else 4.4 - k * 0.45, 26.0 - k * 0.8) + [5.0 if k == 0 else 4.0 - k * 0.25])
        b.rig("bathtub_toes", sgn * 32.0, 4.0, 24.0, toes=toes, nail=NAIL[sgn][0], seed=int(sgn + 1))
    b.rig("bathtub_snorkel", 0.0, 58.4, 114.0)
    b.rig("bathtub_hand", -20.0, 10.0, 114.0)
    # ---- beasts and toys
    b.rig("bathtub_cat", 30.0, 71.3, -146.5, s=1.15, yaw=-0.1)
    b.rig("bathtub_convoy", 0.0, SEA_TOP, -110.0, rx=16.4, rz=14.6, n=6, seed=1)
    b.rig("bathtub_convoy", 0.0, SEA_TOP, 46.0, rx=15.4, rz=15.0, n=5, way=-1, seed=2)
    for sgn in (1.0, -1.0):
        b.rig("bathtub_convoy", sgn * 162.0, SEA_TOP, 4.0, rx=4.4, rz=56.0, n=4, way=int(sgn), seed=3 + int(sgn))
        b.rig("bathtub_walnut", sgn * 127.0, SEA_TOP, 26.0, r=4.6, seed=int(sgn + 2))
        b.rig("bathtub_thermo", sgn * 130.0, SEA_TOP + 1.0, -40.0, yaw=-sgn * math.pi / 2.0)
        b.rig("bathtub_glowfish", sgn * 86.0, 8.4, 94.0, r=9.0, n=7)
        b.rig("bathtub_key", sgn * 76.0, 11.0, SUB[2], s=0.85, colour="#eab443")
        b.rig("bathtub_beacon", sgn * 101.0, 54.6, -114.1, way=sgn, colour=BOTTLE[sgn][0])
        b.rig("bathtub_flag", sgn * 104.0, floor(b, sgn * 104.0, 3.0, 14.0) + 3.4, 3.0, colour=CREW[sgn][0], colour2=WHITE, w=2.6, h=1.6)
        b.rig("bathtub_flag", sgn * 83.4, 22.0, 45.0, colour=CREW[sgn][0], colour2="#ffd52e", w=6.0, h=3.6, seed=2)
        b.rig("bathtub_washing", sgn * 83.8, 51.0, -133.8, q=(sgn * 98.0, 41.6, -103.4), seed=int(sgn + 1))
    b.rig("bathtub_glowfish", 0.0, -10.4, -84.0, r=13.0, n=8)
    b.rig("bathtub_glowfish", 0.0, -9.6, -26.0, r=10.0, n=6)
    b.rig("bathtub_squirt", 0.0, 5.5, 40.0)
    b.rig("bathtub_clog", -12.2, PIPE, -99.9)
    b.rig("bathtub_spider", 3.6, SPOUT_TOP - 11.7, -86.4, low=0.8)
    # ---- the duck
    b.rig("bathtub_works", 0.0, FLOOR, -20.0)
    b.rig("bathtub_key", 0.0, BACK + 6.8, -39.0, s=1.3, colour="#eab443")
    b.rig("bathtub_lids", 0.0, 37.0, 23.3)
    b.rig("bathtub_flag", 0.0, 67.0, -15.0, colour="#ff6fb0", colour2="#ffd52e", w=12.0, h=7.0, yaw=0.4)
    # ---- light, time and wet glass
    lamps = [b.at(sgn * x, RIM + h + 1.0, 135.0) for sgn in (1.0, -1.0) for x, h in ((100.0, 12.0), (112.0, 8.0), (122.0, 16.0))]
    b.rig("bathtub_flames", 0.0, 44.0, 135.0, lamps=lamps, radius=200)
    b.rig("bathtub_hands", 128.0, 97.0, WALL_Z + 2.7)
    b.rig("bathtub_runs", -127.0, 96.0, WALL_Z + 1.9, w=54.0, h=38.0, n=12)
    b.rig("bathtub_runs", 0.0, 82.0, 140.9, w=330.0, h=84.0, n=46, face=-1)
    b.rig("bathtub_washing", -18.6, 15.6, 95.0, q=(18.6, 15.6, 95.0), seed=2)

    # ---- who lives here
    def who(x: float, y: Optional[float], z: float, yaw: float, job: str, *more: Any) -> List[Any]:
        y = floor(b, x, z, 70.0) if y is None else y
        out = b.at(x, y, z) + [round(yaw, 3), job]
        for m in more:
            out += b.at(*m) if isinstance(m, tuple) else [m]
        return out
    N, S, half = math.pi, 0.0, math.pi / 2.0
    folk = [who(0.0, GALLERY, 17.0, S, "helm", (0.0, GALLERY + 3.5, 18.7)),
            who(0.0, 0.8, 74.2, S, "cards"), who(3.6, 0.8, 79.8, -2.2, "cards"), who(-3.6, 0.8, 79.8, 2.2, "cards"),
            who(-33.8, RIM + 14.2, 135.2, N, "cocoa"), who(-26.4, RIM + 14.2, 134.6, N, "cocoa"),
            who(9.6, CROWN, -8.0, 0.4, "lookout")]
    for sgn in (1.0, -1.0):
        folk += [who(sgn * 5.4, FLOOR, -38.4, N, "stoker"),
                 who(sgn * 12.0, BACK, -14.6, N, "swabber"),
                 who(sgn * 79.0, 14.2, 45.0, -sgn * half, "lookout"),
                 who(sgn * 9.6, 1.4, -76.0, -sgn * half, "fisher"), who(sgn * 9.6, 1.4, -84.4, -sgn * half, "fisher"),
                 who(sgn * 51.0, FLOOR + 0.12, -75.0, S, "soaper", (sgn * 51.0, FLOOR + 5.1, -70.6)),
                 who(sgn * 71.0, FLOOR + 0.12, -75.0, S, "soaper", (sgn * 71.0, FLOOR + 5.1, -70.6)),
                 who(sgn * 73.0, 5.9, -57.5, N, "sculptor", SOAP[sgn][3]),
                 who(sgn * 62.0, RIM + 0.4, -139.7, S, "barkeep"),
                 who(sgn * 59.8, RIM + 0.4, -134.9, N, "drinker"), who(sgn * 64.6, RIM + 0.4, -134.9, N, "drinker"),
                 who(sgn * 88.0, RIM, -127.4, S, "blower")]
        for x, z in ((102.0, -37.0), (95.0, 33.0), (106.0, 49.0)):
            folk.append(who(sgn * x, floor(b, sgn * x, z, 12.0), z, 0.2 * sgn, "sunbather"))
    b.rig("bathtub_folk", 0.0, 10.0, 0.0, spots=folk, r=240)
    runs = []
    for line in (((-50.0, 121.0), (-42.0, 117.4), (-52.0, 114.0), (-42.0, 111.0), (-50.0, 108.0), (-56.0, 105.0)),
                 ((44.0, 121.0), (52.0, 117.4), (42.0, 114.0), (52.0, 111.0), (46.0, 108.0), (55.0, 105.0)),
                 ((14.0, 121.0), (8.0, 118.0), (16.0, 115.0), (8.0, 112.0), (15.0, 109.0), (9.0, 107.0))):
        runs.append([b.at(x, floor(b, x, z, 32.0), z) for x, z in line])
    b.rig("bathtub_skiers", 0.0, 24.0, 114.0, runs=runs)
    # ---- shared: the lap of the water at the flannels' edges
    for sgn in (1.0, -1.0):
        b.rig("rr_surf", sgn * 79.4, SEA_TOP + 0.2, 0.0, w=112.0, yaw=-sgn * half)
        b.rig("rr_surf", sgn * 119.4, SEA_TOP + 0.2, 0.0, w=112.0, yaw=sgn * half)


def build(b: ArenaArea) -> None:
    rng = random.Random(0xBA7B)
    isle = Isle(b, rng)
    _tub(isle)
    _walls(isle)
    _window(isle)
    _mirror_and_shelf(isle)
    _towels(isle)
    _south(isle)
    _doodles(isle)
    _pipes(isle)
    _duck(isle)
    _duck_eyes(isle)
    _duck_works(isle)
    _duck_bridge(isle)
    _duck_back(isle)
    _soap(isle)
    _razors(isle)
    _lagoon(isle)
    _tap(isle)
    _sill_steps(isle)
    _loofahs(isle)
    _sponge(isle)
    _bather(isle)
    _book(isle)
    _raft(isle)
    _beach(isle)
    _brush(isle)
    _shipyard(isle)
    _ring(isle)
    _towelfall(isle)
    _lighthouse(isle)
    _town(isle)
    _rimwalk(isle)
    _southrim(isle)
    _foam(isle)
    _flotsam(isle)
    galleon(isle, "red", 0.0)
    galleon(isle, "blue", 0.0)
    _treasure(isle)
    _life(isle)
    _meta(isle)
