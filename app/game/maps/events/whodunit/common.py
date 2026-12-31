"""What Whodunit's places share: named rooms (the case file's "seen
near the library" comes from these), the marks the rules and the bots use,
and a few fittings every grand old building has.

Marks:

``clue``    where a clue can turn up (on a floor, at floor height)
``roam``    the middle of a room: where a bot wanders to, and flees to
``stair``   each end of a staircase, with where the other end is (``to``)
``landing`` where one waits for a floor that moves (``ride``)
start       the guests' spawns (``team_spawn("start", ...)``)

Room names are landmarks *with a height*, so the room over the library is
not mistaken for the library.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from ..kit import ArenaArea
from ..prop_panic.catalogue import BLACK, BRASS, C, CREAM, K, S, Part, stamp
from ..prop_panic.rooms import GLASS, openings, trim, window

# a door or a window in a wall: (start, end, bottom, top, kind), the kind
# "door" (trimmed round), "win" (glazed and framed) or "open" (a bare hole)
Hole = Tuple[float, float, float, float, str]


def room(b: ArenaArea, name: str, x: float, y: float, z: float,
         clues: Sequence[Tuple[float, float]] = (), roam: bool = True, snap: bool = False) -> None:
    """A named room: its landmark at (x, y, z), a ``roam`` mark there, and a
    ``clue`` mark at each (x, z) given, on the same floor.  ``snap`` moves
    each mark to the nearest spot a guest fits with room to spare (the
    furniture is wherever the room wants it; the marks find their way
    round it)."""
    b.landmarks.append({"p": b.at(x, y, z), "name": name})
    if roam:
        if snap:
            x, z = clear_spot(b, x, y, z)
        b.mark("roam", x, y, z)
    for cx, cz in clues:
        if snap:
            cx, cz = clear_spot(b, cx, y, cz)
        b.mark("clue", cx, y, cz)


class _Solids:
    """The place's solid boxes in its own coordinates, bucketed, for the
    marks' clearance (what tools/mapcheck.py tests every mark against)."""

    CELL = 16.0

    def __init__(self, b: ArenaArea) -> None:
        import math
        self.boxes: List[Tuple[List[float], List[float]]] = []
        for part in b.parts[b.start:]:
            if not part.get("col"):
                continue
            r = part.get("r")
            size = list(part["s"])
            if r:
                if abs(r[0]) > 1e-3 or abs(r[2]) > 1e-3:
                    continue
                turns = r[1] / (math.pi / 2.0)
                if abs(turns - round(turns)) > 1e-3:
                    continue
                if int(round(turns)) % 2:
                    size = [size[2], size[1], size[0]]
            if part.get("t") == "cyl":
                size = [size[0] * 0.86, size[1], size[2] * 0.86]
            elif part.get("t") == "sph":
                size = [v * 0.78 for v in size]
            px, py, pz = part["p"][0] - b.ox, part["p"][1], part["p"][2] - b.oz
            self.boxes.append(([px - size[0] / 2.0, py - size[1] / 2.0, pz - size[2] / 2.0],
                               [px + size[0] / 2.0, py + size[1] / 2.0, pz + size[2] / 2.0]))
        self.grid: Dict[Tuple[int, int], List[int]] = {}
        for i, (lo, hi) in enumerate(self.boxes):
            for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                    self.grid.setdefault((cx, cz), []).append(i)

    def near(self, x0: float, x1: float, z0: float, z1: float):
        seen = set()
        for cx in range(int(x0 // self.CELL), int(x1 // self.CELL) + 1):
            for cz in range(int(z0 // self.CELL), int(z1 // self.CELL) + 1):
                for i in self.grid.get((cx, cz), ()):
                    if i not in seen:
                        seen.add(i)
                        yield self.boxes[i]

    def fits(self, x: float, y: float, z: float, margin: float = 1.35) -> bool:
        hw, hd = 1.6 + margin, 1.0 + margin
        ground = None
        for lo, hi in self.near(x - hw, x + hw, z - hd, z + hd):
            if hi[0] > x - hw and lo[0] < x + hw and hi[2] > z - hd and lo[2] < z + hd and \
                    hi[1] > y + 0.05 and lo[1] < y + 5.4:
                return False
            if hi[0] > x - 1.6 and lo[0] < x + 1.6 and hi[2] > z - 1.0 and lo[2] < z + 1.0 and \
                    hi[1] <= y + 0.25 and (ground is None or hi[1] > ground):
                ground = hi[1]
        return ground is not None and y - ground <= 2.5


def clear_spot(b: ArenaArea, x: float, y: float, z: float, reach: float = 9.0) -> Tuple[float, float]:
    """(x, z) if a guest stands there at ``y`` with clearance all round and
    a floor under them, else the nearest spot that does."""
    import math
    solids = getattr(b, "_wd_solids", None)
    if solids is None or solids[0] != len(b.parts):
        solids = (len(b.parts), _Solids(b))
        b._wd_solids = solids
    grid = solids[1]
    if grid.fits(x, y, z):
        return x, z
    r = 0.5
    while r <= reach:
        n = max(8, int(2 * math.pi * r / 0.8))
        for k in range(n):
            a = 2 * math.pi * k / n
            nx, nz = round(x + math.cos(a) * r, 2), round(z + math.sin(a) * r, 2)
            if grid.fits(nx, y, nz):
                return nx, nz
        r += 0.5
    return x, z


def stair(b: ArenaArea, low: Tuple[float, float, float], high: Tuple[float, float, float]) -> None:
    """Both ends of a staircase, for the bots: a ``stair`` mark on the floor
    just off each end, carrying where the other end comes out (``to``).  A
    bot bound for another floor walks to the nearest one that takes it the
    right way rather than to the spot over (or under) where it is going."""
    b.mark("stair", *low, to=b.at(*high))
    b.mark("stair", *high, to=b.at(*low))


def ride(b: ArenaArea, key: str, stops: Sequence[Tuple[float, float, float, float, float]],
         size: Tuple[float, float], speed: float = 7.0, wait: Any = 5.0, whim: float = 0.15,
         what: str = "the lift") -> None:
    """A floor that goes somewhere with whoever is standing on it: an open
    hoist, a funicular, a gondola (app/game/worlds/areas/whodunit/_rides.py
    drives it, and the bots take it now and then).

    ``stops`` are where it rests, in order: (x, y, z) the middle of it on a
    landing whose floor is at ``y``, and (x, z) on that landing where one
    waits for it and steps off -- somewhere the bots can walk to, clear of
    the platform.  ``size`` is how far across x and z it is (a guest is 3.2
    by 2); ``wait`` the seconds it stands at each stop, None for one that
    only goes when the place's rules call it; ``whim`` how often a bot with
    nothing to do fancies it.

    It is only the floor, and puts nothing in the map: leave a hole its size
    wherever it comes up through a floor (with a rail on the open sides),
    room for a guest all along its way, and draw it with a rig of the
    place's own that asks ``ctx.ride(key)`` where it is."""
    if size[0] < 3.6 or size[1] < 2.6:
        raise ValueError("%s: a floor that moves is at least 3.6 by 2.6" % key)
    b.extra.setdefault("rides", {})[key] = {
        "stops": [{"p": b.at(x, y + 0.12, z), "off": b.at(ox, y, oz)} for x, y, z, ox, oz in stops],
        "size": [float(v) for v in size], "speed": float(speed), "wait": wait, "whim": float(whim),
        "what": what}
    for _x, y, _z, ox, oz in stops:
        b.mark("landing", ox, y, oz)


def rig(b: ArenaArea, kind: str, x: float, y: float, z: float, yaw: float = 0.0,
        **params: Any) -> None:
    """Something in the place that moves (static/js/worlds/whodunit_rigs.js
    and the place's own script): like ``b.rig``, but a list of points under
    a key ending in ``_path`` or named ``pts`` (a candle's wicks, a waiter's
    beat) and a list of rectangles under ``inside`` ([x0, x1, z0, z1, y0,
    y1]: where the rain never falls) move with the place too."""
    out: Dict[str, Any] = {}
    for key, value in params.items():
        if (key.endswith("_path") or key == "pts" or key == "path") and isinstance(value, (list, tuple)):
            out[key] = [b.at(*pt) for pt in value]
        elif key == "inside" and isinstance(value, (list, tuple)):
            out[key] = [[round(r[0] + b.ox, 2), round(r[1] + b.ox, 2), round(r[2] + b.oz, 2),
                         round(r[3] + b.oz, 2)] + list(r[4:]) for r in value]
        else:
            out[key] = value
    b.rig(kind, x, y, z, yaw=yaw, **out)


def chandelier(drop: float = 3.4, arms: int = 6, metal: str = BRASS,
               lamp: str = "#ffe2a8") -> List[Part]:
    """A chandelier hanging ``drop`` under a ceiling at y = 0 (stamp it at
    the ceiling's underside), candles round a ring."""
    import math
    parts: List[Part] = [
        C(0.0, -drop + 1.0, 0.0, 0.16, drop - 1.0, 0.16, BLACK, ghost=True),
        S(0.0, -drop + 0.4, 0.0, 3.6, 0.3, 3.6, metal, m="metal", ghost=True),
        S(0.0, -drop - 0.2, 0.0, 0.9, 0.9, 0.9, metal, m="metal", ghost=True),
    ]
    for k in range(arms):
        a = k * 2.0 * math.pi / arms
        x, z = math.cos(a) * 1.6, math.sin(a) * 1.6
        parts.append(C(x, -drop + 0.7, z, 0.24, 0.6, 0.24, CREAM, ghost=True))
        parts.append(K(x, -drop + 1.3, z, 0.24, 0.42, 0.24, lamp, m="neon", ghost=True))
    return parts


def candelabra(metal: str = BRASS) -> List[Part]:
    """Three candles on a stand, for a table or a mantel (y 0 is what it
    stands on)."""
    return [
        C(0.0, 0.0, 0.0, 0.7, 0.2, 0.7, metal, m="metal"),
        C(0.0, 0.2, 0.0, 0.16, 1.4, 0.16, metal, m="metal"),
        C(-0.5, 1.4, 0.0, 0.2, 0.7, 0.2, CREAM),
        C(0.0, 1.6, 0.0, 0.2, 0.7, 0.2, CREAM),
        C(0.5, 1.4, 0.0, 0.2, 0.7, 0.2, CREAM),
        K(-0.5, 2.1, 0.0, 0.16, 0.34, 0.16, "#ffd23a", m="neon", ghost=True),
        K(0.0, 2.3, 0.0, 0.16, 0.34, 0.16, "#ffd23a", m="neon", ghost=True),
        K(0.5, 2.1, 0.0, 0.16, 0.34, 0.16, "#ffd23a", m="neon", ghost=True),
    ]


def hang(b: ArenaArea, parts: Sequence[Part], x: float, ceiling: float, z: float) -> None:
    """Hang a light (drawn with its ceiling at y = 0) from a ceiling whose
    underside is at ``ceiling``."""
    stamp(b, parts, x, z, ceiling)


def rails(b: ArenaArea, area: Tuple[float, float, float, float], y: float, open_side: str,
          colour: str, height: float = 3.2, t: float = 0.4) -> None:
    """A banister round a hole in a floor at ``y``, outside its edge, on
    every side but ``open_side`` (where the stairs arrive).  The sides along
    z run the full length; the ones along x fit between them."""
    x0, x1, z0, z1 = area
    h = height / 2.0
    if open_side != "x-":
        b.box([x0 - t / 2.0, y + h, (z0 + z1) / 2.0], [t, height, z1 - z0 + 2 * t], colour)
    if open_side != "x+":
        b.box([x1 + t / 2.0, y + h, (z0 + z1) / 2.0], [t, height, z1 - z0 + 2 * t], colour)
    if open_side != "z-":
        b.box([(x0 + x1) / 2.0, y + h, z0 - t / 2.0], [x1 - x0, height, t], colour)
    if open_side != "z+":
        b.box([(x0 + x1) / 2.0, y + h, z1 + t / 2.0], [x1 - x0, height, t], colour)


class Walls:
    """Every wall of a building, kept so a room's paint can find the doors
    and windows in its own walls (on both storeys, for a hall two storeys
    high).  ``add`` records a wall; ``build`` puts them all up with their
    door trims, window frames and glass; ``holes_for`` gives a room's paint
    its holes, side by side."""

    def __init__(self, trim: str, frame: str) -> None:
        self.trim = trim
        self.frame = frame
        # how far a door's architrave stands off the wall (a place whose
        # doors are only a little wider than a body keeps it slim, so the
        # bots' graph still finds its way through them)
        self.proud = 0.15
        # a door's trim from the door's own sill (a wall several storeys
        # high with doors on each), not from the wall's floor
        self.trim_from_door = False
        self.walls: List[Dict[str, Any]] = []

    def add(self, axis: str, at: float, lo: float, hi: float, y0: float, y1: float, colour: str,
            holes: Sequence[Hole] = (), t: float = 0.6, floor: float = -1e9, out: int = 1) -> None:
        """A wall along ``axis`` standing at ``at``, from ``lo`` to ``hi``
        and ``y0`` to ``y1``.  ``floor`` is where a door's trim starts when
        the wall goes down past the floor (an outside wall from the ground);
        ``out`` is the side its windows' outside is on."""
        self.walls.append({"axis": axis, "at": at, "lo": lo, "hi": hi, "y0": y0, "y1": y1,
                           "colour": colour, "holes": list(holes), "t": t,
                           "floor": max(y0, floor), "out": out})

    def build(self, b: ArenaArea) -> None:
        for w in self.walls:
            axis, at, t = w["axis"], w["at"], w["t"]
            openings(b, axis, at, t, w["lo"], w["hi"], w["y0"], w["y1"], w["colour"],
                     [h[:4] for h in w["holes"]])
            for a, c, bottom, top, kind in w["holes"]:
                if kind == "door":
                    sill = max(w["floor"], bottom) if self.trim_from_door else w["floor"]
                    trim(b, axis, at, t, a, c, sill, top, self.trim, proud=self.proud)
                elif kind == "win" and bottom > w["y0"] + 1e-6:
                    if axis == "z":
                        b.box([at, (bottom + top) / 2.0, (a + c) / 2.0], [t * 0.3, top - bottom, c - a],
                              GLASS, material="glass", alpha=0.42)
                    else:
                        b.box([(a + c) / 2.0, (bottom + top) / 2.0, at], [c - a, top - bottom, t * 0.3],
                              GLASS, material="glass", alpha=0.42)
                    window(b, axis, at, t, a, c, bottom, top, self.frame, out=w["out"])

    def holes_for(self, inner: Tuple[float, float, float, float], y0: float, y1: float
                  ) -> Dict[str, List[Tuple[float, float, float, float]]]:
        """The paint holes on each side of a room whose walls' faces enclose
        ``inner``, from ``y0`` to ``y1``: a door's hole takes in its trim, a
        doorway reaches under the floor, and a door in a wall that starts
        above this room's floor (a gallery's) starts where that wall does."""
        x0, x1, z0, z1 = inner
        out: Dict[str, List[Tuple[float, float, float, float]]] = {"x-": [], "x+": [], "z-": [],
                                                                   "z+": []}
        for w in self.walls:
            if w["y1"] <= y0 + 1e-6 or w["y0"] >= y1 - 1e-6:
                continue
            half = w["t"] / 2.0
            if w["axis"] == "z":
                span = (z0, z1)
                sides = [s for s, face, wall in (("x-", x0, w["at"] + half), ("x+", x1, w["at"] - half))
                         if abs(face - wall) < 0.05]
            else:
                span = (x0, x1)
                sides = [s for s, face, wall in (("z-", z0, w["at"] + half), ("z+", z1, w["at"] - half))
                         if abs(face - wall) < 0.05]
            if not sides or w["hi"] <= span[0] + 1e-6 or w["lo"] >= span[1] - 1e-6:
                continue
            for a, c, bottom, top, kind in w["holes"]:
                if c <= span[0] or a >= span[1] or top <= y0 or bottom >= y1:
                    continue
                doorway = bottom <= w["y0"] + 1e-6
                if kind == "door":
                    a, c, top = a - 0.5, c + 0.5, top + 0.5
                if doorway:
                    bottom = y0 - 1.0 if w["y0"] <= y0 + 1e-6 else w["y0"]
                for side in sides:
                    out[side].append((a, c, bottom, top))
        return out


# ======================================================= the newer places'
# A rail, a banister up a flight, a ceiling's coat, a picture on a wall, a
# flat ceiling light, a room's paint and floor: the pieces every place built
# since the airship is furnished with.
def rail(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str,
         height: float = 3.2, t: float = 0.6, cap: str = BRASS, screen: float = 0.0,
         screen_colour: str = GLASS) -> None:
    """A rail along ``axis`` at ``at`` from ``lo`` to ``hi`` standing on
    ``y``: solid, a cap no wider than it (an overhanging cap is a ledge the
    bots' graph stands on), and, where a ceiling is close over it, a glass
    ``screen`` on top so nobody climbs it to drop down a stairwell."""
    if hi - lo < 0.05:
        return
    if axis == "x":
        b.box([(lo + hi) / 2.0, y + height / 2.0, at], [hi - lo, height, t], colour)
        b.box([(lo + hi) / 2.0, y + height + 0.1, at], [hi - lo, 0.2, t], cap, material="metal")
        if screen:
            b.box([(lo + hi) / 2.0, y + height + 0.2 + screen / 2.0, at], [hi - lo, screen, t],
                  screen_colour, material="glass", alpha=0.3)
    else:
        b.box([at, y + height / 2.0, (lo + hi) / 2.0], [t, height, hi - lo], colour)
        b.box([at, y + height + 0.1, (lo + hi) / 2.0], [t, 0.2, hi - lo], cap, material="metal")
        if screen:
            b.box([at, y + height + 0.2 + screen / 2.0, (lo + hi) / 2.0], [t, screen, hi - lo],
                  screen_colour, material="glass", alpha=0.3)


def rail_gaps(b: ArenaArea, axis: str, at: float, lo: float, hi: float, y: float, colour: str,
              gaps: Sequence[Tuple[float, float]] = (), **kw: Any) -> None:
    cursor = lo
    for g0, g1 in sorted(gaps):
        rail(b, axis, at, cursor, g0, y, colour, **kw)
        cursor = g1
    rail(b, axis, at, cursor, hi, y, colour, **kw)


def flight_rail(b: ArenaArea, axis: str, at: float, near: float, far: float, y_near: float,
                y_far: float, colour: str, cap: str = BRASS, rise: float = 2.0, first: int = 1) -> None:
    """A banister up the side of a flight (kit.flight's arithmetic), a post
    on every step from step ``first`` (the foot left clear for the turn)."""
    import math
    steps = max(1, int(math.ceil(abs(y_far - y_near) / rise - 1e-6)))
    dy = (y_far - y_near) / steps
    run = (far - near) / steps
    for i in range(first, steps):
        top = y_near + dy * (i + 1)
        m = near + run * (i + 0.5)
        if axis == "x":
            b.box([m, top + 1.5, at], [abs(run), 3.0, 0.4], colour)
            b.box([m, top + 3.1, at], [abs(run), 0.2, 0.4], cap, material="metal")
        else:
            b.box([at, top + 1.5, m], [0.4, 3.0, abs(run)], colour)
            b.box([at, top + 3.1, m], [0.4, 0.2, abs(run)], cap, material="metal")


def ceiling(b: ArenaArea, area: Tuple[float, float, float, float], y: float, colour: str,
            decal: str = "") -> None:
    """A coat on the underside of the slab whose underside is ``y``."""
    x0, x1, z0, z1 = area
    part = b.box([(x0 + x1) / 2.0, y - 0.02, (z0 + z1) / 2.0], [x1 - x0, 0.04, z1 - z0], colour,
                 collide=False, decal=decal)
    if decal:
        part["dw"] = 1


def wall_pic(b: ArenaArea, face: str, at: float, u: float, y: float, w: float, h: float, decal: str,
             colour: str = "#f2f0ea", frame: str = "#5a3a24") -> None:
    """A picture on the wall face ``face`` ("x-" is the face at x = ``at``
    that looks +x, and so on), centred ``u`` along it and ``y`` up: a frame
    a hair proud of the paint, the picture on the frame."""
    import math
    out = {"x-": (1.0, 0.0), "x+": (-1.0, 0.0), "z-": (0.0, 1.0), "z+": (0.0, -1.0)}[face]
    turn = {"z-": 0.0, "z+": math.pi, "x-": math.pi / 2.0, "x+": -math.pi / 2.0}[face]
    for d, size, c, dec in ((0.065, (w + 0.5, h + 0.5), frame, ""), (0.075, (w, h), colour, decal)):
        p = [at + out[0] * d, y, u] if face[0] == "x" else [u, y, at + out[1] * d]
        b.box(p, [size[0], size[1], 0.05 if dec == "" else 0.06], c, collide=False, decal=dec,
              r=[0.0, turn, 0.0])


def flat_lamp(b: ArenaArea, x: float, ceil_y: float, z: float, w: float = 2.4, d: float = 1.0,
              rim: str = "#d8dce4", glow: str = "#ffe2a8") -> None:
    """A flat light fixed to a ceiling whose underside is ``ceil_y``."""
    b.box([x, ceil_y - 0.24, z], [w + 0.4, 0.12, d + 0.4], rim, collide=False, material="metal")
    b.box([x, ceil_y - 0.45, z], [w, 0.3, d], glow, collide=False, material="neon")


def paint_room(b: ArenaArea, walls: "Walls", inner: Tuple[float, float, float, float], y0: float,
               y1: float, colour: str, sides: Sequence[str] = ("x-", "x+", "z-", "z+"),
               extra: Dict[str, List] = None, floor: str = "", decal: str = "",
               ceil: str = "", ceil_decal: str = "", floor_skip: Sequence = (),
               ceil_skip: Sequence = ()) -> None:
    """A room's walls painted (its doors and windows left open, ``extra``
    holes too), its floor laid (round ``floor_skip`` rectangles) and its
    ceiling coated (round ``ceil_skip``: the wells of stairs going up)."""
    from ..kit import carve
    from ..prop_panic.rooms import DECAL_TILE, covering, interior, tiled
    holes = walls.holes_for(inner, y0, y1)
    for k, v in (extra or {}).items():
        holes.setdefault(k, []).extend(v)
    interior(b, inner, y0, y1, colour, holes=holes, sides=list(sides))
    pieces = carve(inner, list(floor_skip)) if floor_skip else [inner]
    for piece in pieces:
        if floor and decal:
            tiled(b, piece, y0, floor, decal, DECAL_TILE.get(decal, 8.0))
        elif floor:
            covering(b, piece, y0, floor)
    if ceil:
        for piece in (carve(inner, list(ceil_skip)) if ceil_skip else [inner]):
            ceiling(b, piece, y1, ceil, ceil_decal)
