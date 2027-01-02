#!/usr/bin/env python3
"""Geometry QA for the game maps.

Run it after touching any map::

    python3 tools/mapcheck.py                # every map
    python3 tools/mapcheck.py ironvale       # just one
    python3 tools/mapcheck.py relay --area stepwells   # one place of a world's map
                                             # (built and audited on its own: seconds)

It answers the three questions that decide whether a map feels finished:

``z-fighting``
    Two surfaces on the same plane, facing the same way, overlapping.  The
    depth buffer cannot separate them, so they shimmer as the camera moves.
    The fix is always the same: butt the parts together instead of letting
    them overlap, or move one of them.

``stuck and floating spawns``
    Every spawn point and every objective marker is tested with the real
    player box: the body must be in clear air and there must be solid ground
    a short drop underneath it.  A spawn inside a wall is an instant death
    loop; a spawn over a hole is a fall into the void.

``sealed playfield``
    A grid of probes across the walkable area is dropped onto whatever is
    under it and checked for headroom, so a slab with a hole in it (or a hole
    with no slab around it) shows up here rather than in a match.

``decor over a void``
    Paint, paths and plates laid on the ground have to have ground under all
    of them.  One that runs off the edge of a platform is a grey rectangle
    hanging in the air; one laid across a stairwell is a lid over the stairs.

``lights in the air``
    Neon has to be fixed to something: under a ceiling, on a wall, in a
    step.  A tube a couple of units below the ceiling it belongs to reads as
    a light floating in the room.

``walk-through clutter``
    Anything without collision that stands in the space a player walks
    through -- a panel, a railing, a lamp over a staircase.  It looks solid
    and it is not, which is worse than it not being there at all.

``loose decor``
    A decorative part that touches nothing: a banner beside its mast rather
    than on it, a beacon an inch above the pole it belongs to.

``strung through``
    A string of lights (a rig strung from one point to another) that runs
    through a wall, a roof, a balcony or a lamp between its ends -- followed
    the way the rig draws it, sag, sway and the bulbs hanging off it -- and
    a lamp post or a mast run up through a balcony or a porch roof.

``mirror symmetry``
    For a map that says it is mirrored (``MIRROR_AXIS`` in its module),
    every solid has a twin across the middle.  Cover only one team gets is a
    thumb on the scale, however it got there.

``routes`` (an obstacle course's)
    An area laid out as a course -- ``route`` marks, in order, each saying
    how to get to the next: walk, jump or ride a pad -- cannot be walked
    back from its finish, so it is not checked by walking.  It is *run*: a
    body with a bot's legs (app/game/bots/body.py) goes from every mark to
    the next the way the mark says, and has to land on it.  A gap with no
    jump marked, a jump too far, a ledge too high or a pad that throws you
    into a ceiling all fail here rather than in a race.

Nothing in here is specific to one map, so a new world gets the same audit
for free.
"""
from __future__ import annotations

import math
import os
import sys
from collections import defaultdict
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.game.instance import PLAYER_SIZE  # noqa: E402
from app.game.maps import (  # noqa: E402
    crossroads, ironvale, lastlight, payload, relay, tycoon)

MAPS = {
    "crossroads": crossroads,
    "ironvale": ironvale,
    "lastlight": lastlight,
    "payload": payload,
    # Blackout Relay's whole rotation (Ironvale is its first area)
    "relay": relay,
    "tycoon": tycoon,
}

# every event world's map, by world id (app/models/event_worlds/)
from app.models import event_worlds  # noqa: E402

for _world_id in event_worlds.ids():
    import importlib as _importlib
    MAPS[_world_id] = _importlib.import_module("app.game.maps.events.%s" % _world_id)

MIN_FACE_OVERLAP = 1.0      # square units before a coplanar pair is worth a word
PLANE_EPS = 1e-4
AXES = ("x", "y", "z")


# --------------------------------------------------------------- geometry
def box_bounds(part: Dict[str, Any]) -> Optional[Tuple[List[float], List[float]]]:
    """The axis aligned bounds of a part, or None if it is not axis aligned.

    Rotated and round primitives are decoration as far as this tool goes --
    the engine approximates them for collision too, and a shimmering leaf is
    not what anybody means by z-fighting.
    """
    size = list(part["s"])
    if "r" in part:
        rx, ry, rz = part["r"]
        if abs(rx) > 1e-3 or abs(rz) > 1e-3:
            return None
        quarter = ry % (math.pi / 2.0)
        if min(quarter, math.pi / 2.0 - quarter) > 1e-3:
            return None
        if int(round(ry / (math.pi / 2.0))) % 2:
            size = [size[2], size[1], size[0]]
    px, py, pz = part["p"]
    return ([px - size[0] / 2.0, py - size[1] / 2.0, pz - size[2] / 2.0],
            [px + size[0] / 2.0, py + size[1] / 2.0, pz + size[2] / 2.0])


def collider_bounds(part: Dict[str, Any]) -> Optional[Tuple[List[float], List[float]]]:
    """The same bounds the server and the client build for collision."""
    if not part.get("col"):
        return None
    size = list(part["s"])
    if "r" in part:
        rx, ry, rz = part["r"]
        if abs(rx) > 1e-3 or abs(rz) > 1e-3:
            return None
        turns = ry / (math.pi / 2.0)
        if abs(turns - round(turns)) > 1e-3:
            return None
        if int(round(turns)) % 2:
            size = [size[2], size[1], size[0]]
    kind = part.get("t", "box")
    if kind == "sph":
        size = [s * 0.78 for s in size]
    elif kind == "cyl":
        size = [size[0] * 0.86, size[1], size[2] * 0.86]
    elif kind == "cone":
        size = [size[0] * 0.62, size[1], size[2] * 0.62]
    elif kind == "torus":
        return None
    px, py, pz = part["p"]
    return ([px - size[0] / 2.0, py - size[1] / 2.0, pz - size[2] / 2.0],
            [px + size[0] / 2.0, py + size[1] / 2.0, pz + size[2] / 2.0])


def overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return min(a1, b1) - max(a0, b0)


# ------------------------------------------------------------- z-fighting
def find_zfighting(parts: Sequence[Dict[str, Any]],
                   occluders: Optional["Opaque"] = None) -> List[str]:
    """Coplanar, co-facing, overlapping surfaces.

    Faces are filed by the plane they sit on and the way they point, so two
    faces only ever meet here if they really are fighting for the same
    pixels.  Back to back faces -- the usual result of butting two solids
    together -- point opposite ways and are both culled, so they never land
    in the same bucket.
    """
    buckets: Dict[Tuple[int, float, int], List[Tuple[int, Tuple[float, ...]]]]
    buckets = defaultdict(list)
    for index, part in enumerate(parts):
        bounds = box_bounds(part)
        if bounds is None or part.get("t") != "box":
            continue
        lo, hi = bounds
        for axis in range(3):
            u, v = (axis + 1) % 3, (axis + 2) % 3
            face = (lo[u], hi[u], lo[v], hi[v])
            if face[1] - face[0] < 1e-6 or face[3] - face[2] < 1e-6:
                continue
            buckets[(axis, round(lo[axis], 4), -1)].append((index, face))
            buckets[(axis, round(hi[axis], 4), 1)].append((index, face))

    reports: List[str] = []
    for (axis, plane, direction), faces in buckets.items():
        if len(faces) < 2:
            continue
        faces.sort(key=lambda f: f[1][0])
        for i, (ai, a) in enumerate(faces):
            for bj, bface in faces[i + 1:]:
                if bface[0] >= a[1] - 1e-6:
                    break
                du = overlap(a[0], a[1], bface[0], bface[1])
                dv = overlap(a[2], a[3], bface[2], bface[3])
                if du <= 1e-6 or dv <= 1e-6:
                    continue
                area = du * dv
                if area < MIN_FACE_OVERLAP:
                    continue
                if _enclosed(parts[ai], parts[bj]):
                    continue
                if occluders is not None and occluders.buried(
                        axis, plane, direction, a, bface):
                    continue
                reports.append(
                    "%s=%g %s face, %.0f sq units shared by parts #%d %s and "
                    "#%d %s" % (AXES[axis], plane,
                                "+" if direction > 0 else "-", area,
                                ai, _describe(parts[ai]), bj,
                                _describe(parts[bj])))
    return reports


def _enclosed(a: Dict[str, Any], c: Dict[str, Any]) -> bool:
    """True when one part is completely inside the other, so neither shows."""
    ab, cb = box_bounds(a), box_bounds(c)
    if ab is None or cb is None:
        return False
    inside = all(ab[0][i] >= cb[0][i] - 1e-6 and ab[1][i] <= cb[1][i] + 1e-6
                 for i in range(3))
    outside = all(cb[0][i] >= ab[0][i] - 1e-6 and cb[1][i] <= ab[1][i] + 1e-6
                  for i in range(3))
    return inside or outside


def _describe(part: Dict[str, Any]) -> str:
    return "%s at (%g, %g, %g) %gx%gx%g" % (
        part.get("t", "box"), part["p"][0], part["p"][1], part["p"][2],
        part["s"][0], part["s"][1], part["s"][2])


class Opaque:
    """Every solid-looking box, so a face can be asked whether it is buried."""

    CELL = 48.0

    def __init__(self, parts: Sequence[Dict[str, Any]]):
        self.boxes: List[Tuple[List[float], List[float]]] = []
        for part in parts:
            if part.get("t") != "box" or float(part.get("a", 1.0)) < 0.999:
                continue
            bounds = box_bounds(part)
            if bounds is not None:
                self.boxes.append(bounds)
        self.grid: Dict[Tuple[int, int], List[int]] = defaultdict(list)
        for index, (lo, hi) in enumerate(self.boxes):
            for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                    self.grid[(cx, cz)].append(index)

    def inside(self, point: Sequence[float],
               ignore: Sequence[Tuple[float, ...]] = ()) -> bool:
        cx, cz = int(point[0] // self.CELL), int(point[2] // self.CELL)
        for index in self.grid.get((cx, cz), ()):
            lo, hi = self.boxes[index]
            if all(lo[i] - 1e-6 <= point[i] <= hi[i] + 1e-6 for i in range(3)):
                return True
        return False

    def buried(self, axis: int, plane: float, direction: int,
               a: Tuple[float, ...], c: Tuple[float, ...]) -> bool:
        """True when solid material sits right outside the shared face --
        all of it, or all but a sliver too small to notice.

        The overlap is sampled on a grid across its whole extent (a deck
        that is mostly under a cabin still shimmers fore and aft of it,
        which its middle and quarter points alone never see); if what the
        open samples stand for adds up to less than MIN_FACE_OVERLAP,
        nothing can get a good look at the pair.
        """
        u, v = (axis + 1) % 3, (axis + 2) % 3
        u0, u1 = max(a[0], c[0]), min(a[1], c[1])
        v0, v1 = max(a[2], c[2]), min(a[3], c[3])
        offset = plane + (0.05 if direction > 0 else -0.05)
        nu = max(2, min(12, int(math.ceil((u1 - u0) / 1.0))))
        nv = max(2, min(12, int(math.ceil((v1 - v0) / 1.0))))
        cell = (u1 - u0) / nu * (v1 - v0) / nv
        open_area = 0.0
        for iu in range(nu):
            for iv in range(nv):
                point = [0.0, 0.0, 0.0]
                point[axis] = offset
                point[u] = u0 + (u1 - u0) * (iu + 0.5) / nu
                point[v] = v0 + (v1 - v0) * (iv + 0.5) / nv
                if not self.inside(point):
                    open_area += cell
                    if open_area >= MIN_FACE_OVERLAP:
                        return False
        return True


# ------------------------------------------------------------- occupancy
class Solid:
    """The map's collision boxes, in a bucket grid, with the two queries the
    checks below need: is this body clear, and what is underneath it."""

    CELL = 48.0
    FINE = 8.0             # the cells a body's own few units are looked up in

    def __init__(self, parts: Sequence[Dict[str, Any]]):
        self.boxes: List[Tuple[List[float], List[float]]] = []
        for part in parts:
            bounds = collider_bounds(part)
            if bounds is not None:
                self.boxes.append(bounds)
        self.grid: Dict[Tuple[int, int], List[int]] = defaultdict(list)
        for index, (lo, hi) in enumerate(self.boxes):
            for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                    self.grid[(cx, cz)].append(index)
        self._near: Dict[Tuple[int, int], List[Tuple[List[float], List[float]]]] = {}
        self._fine: Dict[Tuple[int, int], List[Tuple[List[float], List[float]]]] = {}

    def near(self, x: float, z: float) -> List[Tuple[List[float], List[float]]]:
        """Every box round about (the same list for the same cell: read it,
        do not change it)."""
        key = (int(x // self.CELL), int(z // self.CELL))
        out = self._near.get(key)
        if out is None:
            out = self._near[key] = [self.boxes[index] for dx in (-1, 0, 1) for dz in (-1, 0, 1)
                                     for index in self.grid.get((key[0] + dx, key[1] + dz), ())]
        return out

    def over(self, x0: float, x1: float, z0: float, z1: float
             ) -> Iterator[Tuple[List[float], List[float]]]:
        """The boxes with any of themselves over or under a body's few units
        of ground (one may come more than once)."""
        fine = self.FINE
        for cx in range(int(x0 // fine), int(x1 // fine) + 1):
            for cz in range(int(z0 // fine), int(z1 // fine) + 1):
                boxes = self._fine.get((cx, cz))
                if boxes is None:
                    ax, az = cx * fine, cz * fine
                    boxes = self._fine[(cx, cz)] = [
                        b for b in self.near(ax + fine / 2.0, az + fine / 2.0)
                        if b[1][0] >= ax and b[0][0] <= ax + fine and
                        b[1][2] >= az and b[0][2] <= az + fine]
                for box in boxes:
                    if box[1][0] > x0 and box[0][0] < x1 and box[1][2] > z0 and box[0][2] < z1:
                        yield box

    def blocked(self, x: float, y: float, z: float, margin: float = 0.0) -> bool:
        hw = PLAYER_SIZE[0] / 2.0 + margin
        hd = PLAYER_SIZE[2] / 2.0 + margin
        height = PLAYER_SIZE[1]
        for lo, hi in self.over(x - hw, x + hw, z - hd, z + hd):
            if hi[1] > y + 0.05 and lo[1] < y + height:
                return True
        return False

    def ground_under(self, x: float, y: float, z: float) -> Optional[float]:
        hw, hd = PLAYER_SIZE[0] / 2.0, PLAYER_SIZE[2] / 2.0
        best = None
        for _lo, hi in self.over(x - hw, x + hw, z - hd, z + hd):
            if hi[1] > y + 0.05:
                continue
            if best is None or hi[1] > best:
                best = hi[1]
        return best


def check_points(solid: Solid, points: Sequence[Tuple[str, List[float]]],
                 drop: float = 3.0, clearance: float = 1.2) -> List[str]:
    """Every spawn and marker, tested with the real player box.

    ``clearance`` is tested as well as the body itself.  A spawn that only
    just fits is a spawn that puts somebody inside the wall as soon as
    anything nudges them -- a knockback, a correction, or simply the client
    resolving the first frame of movement -- so "it fits" is not the bar.
    """
    problems = []
    for label, pos in points:
        x, y, z = pos
        if solid.blocked(x, y, z):
            problems.append("%s at (%.1f, %.1f, %.1f) is inside a solid"
                            % (label, x, y, z))
            continue
        if clearance > 0 and solid.blocked(x, y, z, clearance):
            problems.append("%s at (%.1f, %.1f, %.1f) has under %.1f units of "
                            "clearance around it" % (label, x, y, z, clearance))
            continue
        ground = solid.ground_under(x, y + 0.2, z)
        if ground is None:
            problems.append("%s at (%.1f, %.1f, %.1f) has nothing under it"
                            % (label, x, y, z))
        elif y - ground > drop:
            problems.append("%s at (%.1f, %.1f, %.1f) floats %.1f above the "
                            "floor" % (label, x, y, z, y - ground))
    return problems


def check_playfield(solid: Solid, data: Dict[str, Any], step: float = 12.0
                    ) -> List[str]:
    """Probe the walkable area for holes in the ground and low ceilings.

    A map made of separate places (``markers.nav_regions``) is probed inside
    each of them; the empty country between them is not playfield."""
    parts = data["parts"]
    regions = (data.get("markers") or {}).get("nav_regions")
    areas = (data.get("markers") or {}).get("areas") or []
    if areas and any("void" in a for a in areas):
        # an event world: an area floating over open sky (an arena in the
        # air, an obstacle course) is meant to have no floor round it
        regions = [a["rect"] for a in areas if not a.get("void")]
        if not regions:
            return []
    if regions:
        # inside the boundary: the regions run out under the walls
        boxes = [(r[0] + 16.0 + step, r[1] - 16.0 - step, r[2] + 16.0 + step,
                  r[3] - 16.0 - step) for r in regions]
    else:
        xs = [p["p"][0] for p in parts]
        zs = [p["p"][2] for p in parts]
        boxes = [(min(xs) + step, max(xs) - step, min(zs) + step, max(zs) - step)]
    kill_y = data.get("kill_y", -60.0)
    holes = 0
    samples = 0
    for x0, x1, z0, z1 in boxes:
        x = x0
        while x <= x1:
            z = z0
            while z <= z1:
                samples += 1
                ground = solid.ground_under(x, 60.0, z)
                if ground is None or ground < kill_y + 4.0:
                    holes += 1
                z += step
            x += step
    out = []
    if holes:
        out.append("%d of %d ground probes found no floor (open sky over the "
                   "void)" % (holes, samples))
    return out


# ------------------------------------------------------------ decoration
JUMP_UP_DECOR = 9.0     # the same jump the route check allows


class PartIndex:
    """Every part's bounds in a bucket grid, collision or not.

    The occupancy index above only knows about solids; the decoration checks
    also want to know what a strip of paint is lying on, and paint can lie on
    other paint.
    """

    CELL = 24.0

    def __init__(self, parts: Sequence[Dict[str, Any]]):
        self.bounds: List[Optional[Tuple[List[float], List[float]]]] = []
        self.grid: Dict[Tuple[int, int], List[int]] = defaultdict(list)
        for index, part in enumerate(parts):
            bounds = box_bounds(part)
            self.bounds.append(bounds)
            if bounds is None:
                continue
            lo, hi = bounds
            for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
                for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                    self.grid[(cx, cz)].append(index)

    def around(self, lo: Sequence[float], hi: Sequence[float]) -> List[int]:
        found = set()
        for cx in range(int(lo[0] // self.CELL), int(hi[0] // self.CELL) + 1):
            for cz in range(int(lo[2] // self.CELL), int(hi[2] // self.CELL) + 1):
                found.update(self.grid.get((cx, cz), ()))
        return sorted(found)


def _samples(lo: Sequence[float], hi: Sequence[float], spacing: float = 1.0,
             cap: int = 24) -> List[Tuple[float, float, float]]:
    """Cell centres over a footprint, with the area each one stands for."""
    wide, deep = hi[0] - lo[0], hi[2] - lo[2]
    nx = max(1, min(cap, int(math.ceil(wide / spacing))))
    nz = max(1, min(cap, int(math.ceil(deep / spacing))))
    cell = (wide / nx) * (deep / nz)
    return [(lo[0] + wide * (i + 0.5) / nx, lo[2] + deep * (j + 0.5) / nz, cell)
            for i in range(nx) for j in range(nz)]


def _rigs(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Every rig the map names, its own and its areas' (world coordinates)."""
    markers = data.get("markers") or {}
    found = list(((markers.get("extra") or {}).get("rigs")) or [])
    for area in markers.get("areas") or []:
        found += list(((area.get("extra") or {}).get("rigs")) or [])
    return found


# rigs strung between two points: what hangs from the line, how far below it
STRUNG = {"rr_lights": 0.8}


def find_strung_through(data: Dict[str, Any], parts: Sequence[Dict[str, Any]],
                        index: PartIndex) -> List[str]:
    """A string of lights (anything a rig strings from ``p`` to ``q``) that
    runs through a wall, a roof, a balcony or a lamp on its way.

    The line is followed as the rig draws it -- straight between its ends,
    sagging ``sag`` in the middle, swaying half a unit either way -- and
    tested, with what hangs off it, against every part.  The ends are tied
    to something, so the last unit at either end is the knot, not a clash.
    """
    reports: List[str] = []
    for rig in _rigs(data):
        drop = STRUNG.get(rig.get("kind"))
        if drop is None or not rig.get("q"):
            continue
        a, b = rig["p"], rig["q"]
        sag = float(rig.get("sag", 2.4))
        span = math.hypot(b[0] - a[0], b[2] - a[2])
        steps = max(8, int(span / 0.5))
        lo = [min(a[0], b[0]) - 1.0, min(a[1], b[1]) - sag - 2.0, min(a[2], b[2]) - 1.0]
        hi = [max(a[0], b[0]) + 1.0, max(a[1], b[1]) + 1.0, max(a[2], b[2]) + 1.0]
        # what the ends are tied to -- a lamp's head, a post, a pole -- is
        # whatever stands on the very spot of either end
        tied = set()
        for i in index.around(lo, hi):
            bounds = index.bounds[i]
            if bounds is None:
                continue
            blo, bhi = bounds
            for end in (a, b):
                if blo[0] - 0.3 <= end[0] <= bhi[0] + 0.3 and blo[2] - 0.3 <= end[2] <= bhi[2] + 0.3 \
                        and blo[1] - 3.0 <= end[1] <= bhi[1] + 1.5:
                    tied.add(i)
        nearby = [i for i in index.around(lo, hi) if index.bounds[i] is not None and i not in tied
                  and float(parts[i].get("a", 1.0)) >= 0.5]
        hit = None
        for s in range(1, steps):
            u = s / float(steps)
            px = a[0] + (b[0] - a[0]) * u
            pz = a[2] + (b[2] - a[2]) * u
            if min(math.hypot(px - a[0], pz - a[2]), math.hypot(px - b[0], pz - b[2])) < 1.0:
                continue
            py = a[1] + (b[1] - a[1]) * u - math.sin(u * math.pi) * sag
            bow = math.sin(u * math.pi)
            for sway in (-0.5, 0.0, 0.5):
                for dy in (0.0, -drop):
                    x, y, z = px + sway * bow * 0.4, py + dy, pz + sway * bow
                    for i in nearby:
                        blo, bhi = index.bounds[i]
                        if not (blo[0] <= x <= bhi[0] and blo[1] <= y <= bhi[1] and blo[2] <= z <= bhi[2]):
                            continue
                        part = parts[i]
                        if part.get("t") in ("cyl", "sph", "cone"):
                            cx, cz = part["p"][0], part["p"][2]
                            if math.hypot((x - cx) / (part["s"][0] / 2.0),
                                          (z - cz) / (part["s"][2] / 2.0)) > 1.0:
                                continue
                        hit = (i, (x, y, z))
                        break
                    if hit:
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            i, (x, y, z) = hit
            reports.append("%s from (%.1f, %.1f, %.1f) to (%.1f, %.1f, %.1f) runs through part #%d %s at "
                           "(%.1f, %.1f, %.1f)" % (rig["kind"], a[0], a[1], a[2], b[0], b[1], b[2], i,
                                                   _describe(parts[i]), x, y, z))
    return reports


def find_poles_through(parts: Sequence[Dict[str, Any]], index: PartIndex,
                       occluders: "Opaque") -> List[str]:
    """A pole -- a lamp post, a mast, a flagpole -- run up through a balcony,
    a porch roof or a canopy rather than standing on it or beside it.

    A pole is an upright cylinder at least four units tall and at most two
    across; a slab is a box no more than a unit and a half thick.  The pole
    has to come out above the slab and on below it into open air -- a post
    sunk through paving into the ground under it shows nowhere, and a post
    holding a roof up, or a stack standing on one, stops at its face.  A
    slab centred on the pole is built round it on purpose (a crow's nest, a
    collar), so it does not count, and nor does a post at a platform's
    corner that carries on up past it (the platform is built on it).
    """
    reports: List[str] = []
    for i, pole in enumerate(parts):
        if pole.get("t") != "cyl" or "r" in pole and any(abs(v) > 1e-3 for v in pole["r"]):
            continue
        w, h, d = pole["s"]
        if h < 4.0 or max(w, d) > 2.0:
            continue
        px, py, pz = pole["p"]
        bottom, top = py - h / 2.0, py + h / 2.0
        for j in index.around([px - 0.1, bottom, pz - 0.1], [px + 0.1, top, pz + 0.1]):
            if j == i:
                continue
            slab = parts[j]
            bounds = index.bounds[j]
            if bounds is None or slab.get("t", "box") != "box" or not slab.get("col"):
                continue
            lo, hi = bounds
            if hi[1] - lo[1] > 1.5 or min(hi[0] - lo[0], hi[2] - lo[2]) < 1.5:
                continue
            if not (lo[0] + 0.05 < px < hi[0] - 0.05 and lo[2] + 0.05 < pz < hi[2] - 0.05):
                continue
            if math.hypot((lo[0] + hi[0]) / 2.0 - px, (lo[2] + hi[2]) / 2.0 - pz) < 0.5:
                continue
            if not (top > hi[1] + 0.2 and bottom < lo[1] - 0.5):
                continue
            # a post at a platform's corner that carries on up past it holds
            # the platform up (a climbing frame, a hide on stilts)
            corner = min(math.hypot(cx - px, cz - pz) for cx in (lo[0], hi[0]) for cz in (lo[2], hi[2]))
            if corner < 3.0 and top > hi[1] + 1.5:
                continue
            under = lo[1] - 0.3
            if all(occluders.inside([px + dx, under, pz + dz])
                   for dx, dz in ((w / 2.0 + 0.2, 0.0), (-w / 2.0 - 0.2, 0.0),
                                  (0.0, d / 2.0 + 0.2), (0.0, -d / 2.0 - 0.2))):
                continue
            reports.append("pole #%d %s runs up through #%d %s" % (i, _describe(pole), j, _describe(slab)))
            break
    return reports


def _decor(part: Dict[str, Any]) -> bool:
    """Non-solid, opaque, and a shape these checks can reason about."""
    return (not part.get("col") and part.get("t", "box") in ("box", "cyl")
            and float(part.get("a", 1.0)) >= 0.999)


def find_floating_decor(parts: Sequence[Dict[str, Any]], index: PartIndex
                        ) -> List[str]:
    """Floor overlays that run off whatever they were laid on.

    A part counts as an overlay when it is thin and, at its middle, lies on
    or in some other surface.  Then every other point of it has to lie on
    something too -- the gap it may bridge is a crack, not a stairwell.
    """
    reports = []
    for i, part in enumerate(parts):
        bounds = index.bounds[i]
        if bounds is None or not _decor(part):
            continue
        lo, hi = bounds
        if hi[1] - lo[1] > 1.0:
            continue
        near = [j for j in index.around(lo, hi) if j != i]

        def lying(x: float, z: float) -> bool:
            # on something: another part's top lies in this one's thickness
            for j in near:
                qlo, qhi = index.bounds[j]
                if qlo[0] <= x <= qhi[0] and qlo[2] <= z <= qhi[2] and \
                        lo[1] - 0.05 <= qhi[1] <= hi[1] + 1e-6:
                    return True
            return False

        def held(x: float, z: float) -> bool:
            # on, in or under something within a crack's width
            for j in near:
                qlo, qhi = index.bounds[j]
                if qlo[0] <= x <= qhi[0] and qlo[2] <= z <= qhi[2] and \
                        qhi[1] >= lo[1] - 0.3 and qlo[1] <= hi[1] + 0.3:
                    return True
            return False

        if not lying(part["p"][0], part["p"][2]):
            continue                          # not an overlay: hung, or mounted
        loose = 0.0
        where = None
        for x, z, cell in _samples(lo, hi):
            if not held(x, z):
                loose += cell
                where = where or (x, z)
        if loose >= 1.0:
            reports.append("#%d %s hangs %.0f sq units of itself over nothing "
                           "(first at %.1f, %.1f)" % (i, _describe(part), loose,
                                                      where[0], where[1]))
    return reports


def find_hanging_lights(parts: Sequence[Dict[str, Any]], index: PartIndex
                        ) -> List[str]:
    """Neon that touches nothing along a stretch of its length."""
    reports = []
    for i, part in enumerate(parts):
        bounds = index.bounds[i]
        if bounds is None or part.get("m") != "neon" or part.get("col"):
            continue
        lo, hi = bounds
        axis = 0 if hi[0] - lo[0] >= hi[2] - lo[2] else 2
        length = hi[axis] - lo[axis]
        steps = max(1, int(math.ceil(length)))
        near = [j for j in index.around([lo[0] - 1, lo[1], lo[2] - 1],
                                        [hi[0] + 1, hi[1], hi[2] + 1])
                if j != i and parts[j].get("m") != "neon"]
        run = best = 0.0
        for k in range(steps):
            a = lo[axis] + length * k / steps
            c = lo[axis] + length * (k + 1) / steps
            slo, shi = list(lo), list(hi)
            slo[axis], shi[axis] = a, c
            slo = [v - 0.25 for v in slo]
            shi = [v + 0.25 for v in shi]
            held = False
            for j in near:
                qlo, qhi = index.bounds[j]
                if all(qhi[d] > slo[d] and qlo[d] < shi[d] for d in range(3)):
                    held = True
                    break
            run = 0.0 if held else run + (c - a)
            best = max(best, run)
        if best > 1.5:
            reports.append("#%d %s hangs free for %.1f units"
                           % (i, _describe(part), best))
    return reports


def climbable_surfaces(solid: Solid, reach_x: float = 6.0) -> Dict[int, bool]:
    """Which solid tops a player can actually get onto.

    Flooded out from the lowest ground: a top is reachable when a reachable
    one lies within ``reach_x`` of it sideways and it is no more than a jump
    above that one (any drop is fine -- you can always fall).  The top of a
    floodlight pole and the top of the perimeter wall are floors to the
    physics and to nobody else, and what stands on them is nobody's problem.
    Keyed by ``id()`` of the box's upper corner, which is how the callers
    below meet the boxes.
    """
    boxes = solid.boxes
    lowest = min((b[1][1] for b in boxes), default=0.0)
    seen = [False] * len(boxes)
    queue = [k for k, b in enumerate(boxes) if b[1][1] <= lowest + 0.5]
    for k in queue:
        seen[k] = True
    cell = Solid.CELL
    while queue:
        k = queue.pop()
        alo, ahi = boxes[k]
        for cx in range(int((alo[0] - reach_x) // cell), int((ahi[0] + reach_x) // cell) + 1):
            for cz in range(int((alo[2] - reach_x) // cell), int((ahi[2] + reach_x) // cell) + 1):
                for m in solid.grid.get((cx, cz), ()):
                    if seen[m]:
                        continue
                    blo, bhi = boxes[m]
                    if bhi[0] < alo[0] - reach_x or blo[0] > ahi[0] + reach_x:
                        continue
                    if bhi[2] < alo[2] - reach_x or blo[2] > ahi[2] + reach_x:
                        continue
                    if bhi[1] > ahi[1] + JUMP_UP_DECOR:
                        continue
                    seen[m] = True
                    queue.append(m)
    return {id(boxes[k][1]): ok for k, ok in enumerate(seen)}


def find_loose_decor(parts: Sequence[Dict[str, Any]], index: PartIndex
                     ) -> List[str]:
    """Decorative parts that are not touching any other part at all."""
    reports = []
    for i, part in enumerate(parts):
        bounds = index.bounds[i]
        if bounds is None or part.get("col"):
            continue
        lo = [v - 0.06 for v in bounds[0]]
        hi = [v + 0.06 for v in bounds[1]]
        touching = False
        for j in index.around(lo, hi):
            if j == i:
                continue
            qlo, qhi = index.bounds[j]
            if all(qhi[d] > lo[d] and qlo[d] < hi[d] for d in range(3)):
                touching = True
                break
        if not touching:
            reports.append("#%d %s touches nothing" % (i, _describe(part)))
    return reports


def find_asymmetry(parts: Sequence[Dict[str, Any]], axis: str) -> List[str]:
    """Solids with no mirror twin across the plane ``axis`` = 0."""
    k = AXES.index(axis)

    def key(lo: Sequence[float], hi: Sequence[float]) -> Tuple[float, ...]:
        return tuple(round(v, 2) for d in range(3) for v in (lo[d], hi[d]))

    have: Dict[Tuple[float, ...], int] = defaultdict(int)
    boxes = []
    for i, part in enumerate(parts):
        bounds = collider_bounds(part)
        if bounds is None:
            continue
        boxes.append((i, bounds))
        have[key(*bounds)] += 1
    reports = []
    for i, (lo, hi) in boxes:
        mlo, mhi = list(lo), list(hi)
        mlo[k], mhi[k] = -hi[k], -lo[k]
        if not have.get(key(mlo, mhi)):
            reports.append("#%d %s has no twin at %s = %.1f"
                           % (i, _describe(parts[i]), axis,
                              -(lo[k] + hi[k]) / 2.0))
    return reports


def find_walkthrough(parts: Sequence[Dict[str, Any]], solid: Solid,
                     index: PartIndex) -> List[str]:
    """Non-solid parts standing in the space a player walks through.

    For every point under the part, find the floor beneath it and ask
    whether a player could be standing there with the part inside their
    body -- trying the body at a few offsets, so something a hand's width
    off a wall is caught while a sign flat on the wall is not.
    """
    height = PLAYER_SIZE[1]
    hw, hd = PLAYER_SIZE[0] / 2.0, PLAYER_SIZE[2] / 2.0
    floor_skin = 0.45                 # paint and pads may be this thick
    reach = climbable_surfaces(solid)
    reports = []

    for i, part in enumerate(parts):
        bounds = index.bounds[i]
        if bounds is None or not _decor(part):
            continue
        lo, hi = bounds
        near = solid.near((lo[0] + hi[0]) / 2.0, (lo[2] + hi[2]) / 2.0)
        near = [b for b in near
                if b[1][0] > lo[0] - hw and b[0][0] < hi[0] + hw and
                b[1][2] > lo[2] - hd and b[0][2] < hi[2] + hd]
        tops = [b[1][1] for b in near if b[1][1] <= lo[1] + 0.5]
        if tops and lo[1] >= max(tops) + height:
            continue                           # clear over every floor below
        caught = 0.0
        deepest = 0.0
        where = None
        for x, z, cell in _samples(lo, hi):
            floor = None
            for blo, bhi in near:
                if blo[0] <= x <= bhi[0] and blo[2] <= z <= bhi[2] and \
                        bhi[1] <= lo[1] + 0.5 and (floor is None or bhi[1] > floor[1]):
                    floor = (id(bhi), bhi[1])
            if floor is None or not reach.get(floor[0]):
                continue
            floor = floor[1]
            into = min(hi[1], floor + height) - max(lo[1], floor + floor_skin)
            if into <= 0.05:
                continue
            stands = False
            for dx in (0.0, -hw + 0.1, hw - 0.1):
                for dz in (0.0, -hd + 0.1, hd - 0.1):
                    cx, cz = x + dx, z + dz
                    if solid.blocked(cx, floor, cz):
                        continue
                    ground = solid.ground_under(cx, floor + 0.1, cz)
                    if ground is not None and abs(ground - floor) < 0.15:
                        stands = True
                        break
                if stands:
                    break
            if stands:
                caught += cell
                deepest = max(deepest, into)
                where = where or (x, floor, z)
        if caught >= 0.6:
            reports.append("#%d %s can be walked through: %.1f units of it "
                           "inside a player standing at (%.1f, %.1f, %.1f)"
                           % (i, _describe(part), deepest, where[0], where[1],
                              where[2]))
    return reports


# ----------------------------------------------------------- reachability
STEP_UP = 2.1          # matches Physics.STEP_HEIGHT in the client
JUMP_UP = 9.0          # jump speed 34 against gravity 62
FALL_MAX = 200.0


def walkable_graph(solid: Solid, area: Tuple[float, float, float, float],
                   kill_y: float, spacing: float = 5.0):
    """Every place a player can stand, and which of them join up.

    A column of the map can hold several floors -- the tunnel, the ground,
    a bunker roof -- so a node is (column, surface height) rather than just a
    position.  Two nodes on neighbouring columns join if the step between
    them is one a player could take: up to a step height walking, up to a
    jump climbing, and any drop at all falling (which is why the edges are
    one way).
    """
    x0, x1, z0, z1 = area
    hw = PLAYER_SIZE[0] / 2.0
    hd = PLAYER_SIZE[2] / 2.0
    height = PLAYER_SIZE[1]
    nodes: Dict[Tuple[int, int], List[float]] = {}
    ix = 0
    x = x0
    while x <= x1:
        iz = 0
        z = z0
        while z <= z1:
            boxes = list(solid.over(x - hw, x + hw, z - hd, z + hd))
            tops = {round(hi[1], 3) for _lo, hi in boxes if kill_y < hi[1] < 200.0}
            standing = [top for top in sorted(tops)
                        if not any(hi[1] > top + 0.1 and lo[1] < top + height for lo, hi in boxes)]
            if standing:
                nodes[(ix, iz)] = standing
            iz += 1
            z += spacing
        ix += 1
        x += spacing
    return nodes


def reachable_from(nodes, start: Tuple[int, int, int], back: bool = False) -> set:
    """Everywhere that can be got to from ``start`` -- or, ``back``,
    everywhere ``start`` can be got to from."""
    seen = {start}
    stack = [start]
    up, down = (FALL_MAX, JUMP_UP) if back else (JUMP_UP, FALL_MAX)
    while stack:
        ix, iz, level = stack.pop()
        here = nodes[(ix, iz)][level]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            column = nodes.get((ix + dx, iz + dz))
            if not column:
                continue
            for other, top in enumerate(column):
                rise = top - here
                if rise > up or -rise > down:
                    continue
                key = (ix + dx, iz + dz, other)
                if key not in seen:
                    seen.add(key)
                    stack.append(key)
    return seen


def nearest_node(nodes, area, spacing, point) -> Optional[Tuple[int, int, int]]:
    x0, _, z0, _ = area
    ix = int(round((point[0] - x0) / spacing))
    iz = int(round((point[2] - z0) / spacing))
    best = None
    best_gap = 1e9
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            column = nodes.get((ix + dx, iz + dz))
            if not column:
                continue
            for level, top in enumerate(column):
                gap = abs(top - point[1]) + (abs(dx) + abs(dz)) * 0.5
                if gap < best_gap:
                    best_gap = gap
                    best = (ix + dx, iz + dz, level)
    return best


def check_course(data: Dict[str, Any], area: Dict[str, Any]) -> List[str]:
    """Run an obstacle course's line, mark to mark (see the module notes)."""
    from app.game.bots import body as body_module
    points = area.get("points") or {}
    route = sorted(points.get("route") or [], key=lambda m: m["i"])
    if len(route) < 2:
        return []
    extra = area.get("extra") or {}
    pads = points.get("pad") or []
    belts = extra.get("belts") or []
    fall_y = float(extra.get("fall_y", -60.0))
    # the course as the race finds it: the gates down, everything else
    # (blinking tiles, crumbling grates) there
    lo, hi = area["parts"]
    parts = list(data["parts"][lo:hi])
    for d in (area.get("dynamic") or {}).values():
        if d.get("on", True) and d.get("group") != "gate":
            parts += d["parts"]
    solid = Solid(parts)
    problems = []
    machinery = None
    if extra.get("machines"):
        # Sky Sprint's machines (app/game/worlds/sky_machines.py): the legs that
        # name one are flown by the bots' own pilot, setting out all through its
        # cycle, from each mark that keeps still to the next that does
        from app.game.worlds import area_rules, sky_machines, sky_sprint  # noqa: F401  (they register theirs)
        machinery = sky_machines.Machinery(extra)
    for mark in route:
        if int(mark.get("how", 0)) == 2:
            continue
        for pad in pads:
            if math.hypot(mark["p"][0] - pad["p"][0], mark["p"][2] - pad["p"][2]) < pad["r"] + 0.6 \
                    and abs(mark["p"][1] - pad["p"][1]) < 2.5:
                problems.append("%s: route %d stands on a pad that is not its own: a body "
                                "there is thrown off it" % (area["id"], mark["i"]))
    for k, (a, b) in enumerate(zip(route, route[1:])):
        # a pad is stepped onto from the mark before it, and fires at its rim
        # -- run that approach too, not a launch from the pad's middle
        before = route[k - 1] if int(a.get("how", 0)) == 2 and k > 0 else None
        if machinery is not None and machinery.runs(a, b):
            ok, why = machinery.prove(route, k, solid, fall_y)
        elif any(key in a for key in ("zip", "cannon", "carry", "portal")):
            # Sky Sprint's rides and portals (app/game/worlds/sky_obstacles.py):
            # into the zone, along the ride -- which has to be clear -- and set
            # down on something, then on to the next mark the usual way
            from app.game.worlds import sky_obstacles
            ok, why = sky_obstacles.prove_leg(
                solid, a, b, extra, body_module,
                lambda x, y: _run_leg(solid, x, y, pads, belts, fall_y, body_module, None, extra))
        else:
            ok, why = _run_leg(solid, a, b, pads, belts, fall_y, body_module, before, extra)
            if ok and machinery is not None:
                why = machinery.crosses(a, b, solid)
                ok = not why
        if not ok:
            how = ("walk", "jump", "pad")[int(a.get("how", 0)) % 3]
            problems.append("%s: route %d -> %d (%s from %s): %s"
                            % (area["id"], a["i"], b["i"], how,
                               ",".join("%.1f" % v for v in a["p"]), why))
    return problems


def _run_leg(solid: Solid, a, b, pads, belts, fall_y: float, body_module, before=None,
             extra=None) -> Tuple[bool, str]:
    """One leg of a course, run the way a bot runs it: straight at the next
    mark at a run (slowing so as not to overshoot it, steering in the air),
    jumping off a jump mark, hopping up a ledge it walks into, riding a belt
    or a turntable underfoot and a pad it steps on, floating in a bubble of
    low gravity, and riding an updraft up -- held over the column's middle
    until it is high enough to step off onto the mark at its top."""
    extra = extra or {}
    updrafts = extra.get("updrafts") or []
    lowg = extra.get("lowg") or []
    turntables = extra.get("turntables") or []
    # Sky Sprint's ice: underfoot, the legs only ease the body round
    # (app/game/worlds/sky_obstacles.py ice_velocity)
    ice = extra.get("ice") or []
    slide = None

    def in_rect(rect, p, pad=0.0):
        return rect[0] - pad <= p[0] <= rect[1] + pad and rect[2] - pad <= p[2] <= rect[3] + pad

    def draft(p):
        for ud in updrafts:
            if in_rect(ud["rect"], p) and ud["y"] - 1.0 < p[1] < ud["top"]:
                return ud
        return None

    def gravity(p):
        for z in lowg:
            if in_rect(z["rect"], p) and z["y0"] <= p[1] <= z["y1"]:
                return float(z["g"])
        return 1.0
    dt = 0.05
    pos = [float(v) for v in (before or a)["p"]]
    goal = a["p"] if before is not None else b["p"]
    airborne = int((before or a).get("how", 0)) == 1
    vy = 34.0 if airborne else 0.0
    push = [0.0, 0.0]
    used_pad = False
    span = math.hypot(goal[0] - pos[0], goal[2] - pos[2])
    limit = span / 22.0 * 2.5 + 3.0 + max(0.0, (b["p"][1] - pos[1]) / 12.0)
    t = 0.0
    while t < limit:
        if not airborne:
            push = [0.0, 0.0]
            for pad in pads:
                # a pad fires the moment a body is over its rim, and the
                # body steers for the next mark from then on
                if not used_pad and math.hypot(pos[0] - pad["p"][0], pos[2] - pad["p"][2]) < pad["r"] \
                        and abs(pos[1] - pad["p"][1]) < 0.6:
                    used_pad = True
                    airborne = True
                    vy = float(pad["v"])
                    push = [math.sin(pad["yaw"]) * pad["f"], math.cos(pad["yaw"]) * pad["f"]]
                    goal = b["p"]
        ud = draft(pos)
        if ud is not None:
            if b.get("lift") and goal is b["p"]:
                return True, ""                   # walked into the column at its foot
            airborne = True
            vy = max(vy, float(ud["lift"]))
        target = goal
        if a.get("lift") and goal is b["p"] and pos[1] < goal[1] + 1.0 and \
                any(in_rect(u["rect"], pos, 0.5) and pos[1] < u["top"] for u in updrafts):
            target = a["p"]                       # riding up: held over the column's middle
        dx, dz = target[0] - pos[0], target[2] - pos[2]
        dist = math.hypot(dx, dz)
        gdist = math.hypot(goal[0] - pos[0], goal[2] - pos[2])
        if gdist < 1.0 and abs(pos[1] - goal[1]) < 1.2 and not airborne and goal is b["p"]:
            return True, ""
        speed = min(22.0, dist / dt)
        vx = dx / dist * speed if dist > 1e-6 else 0.0
        vz = dz / dist * speed if dist > 1e-6 else 0.0
        if ice:
            from app.game.worlds import sky_obstacles
            zone = None if airborne else sky_obstacles.ice_under(ice, pos)
            if zone is not None:
                grip = float(zone.get("grip", sky_obstacles.ICE_GRIP))
                want = sky_obstacles.ice_want(dx, dz, grip)
                slide = sky_obstacles.ice_velocity(slide or want, want, grip, dt)
                vx, vz = slide
            elif not airborne:
                slide = None
        if not airborne:
            for belt in belts:
                x0, x1, z0, z1 = belt["rect"]
                if x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and abs(pos[1] - belt["y"]) < 0.4:
                    vx += belt["v"][0]
                    vz += belt["v"][1]
            for tt in turntables:
                tdx, tdz = pos[0] - tt["c"][0], pos[2] - tt["c"][2]
                if math.hypot(tdx, tdz) <= tt["r"] and abs(pos[1] - tt["c"][1]) < 0.5:
                    vx += -tt["w"] * tdz
                    vz += tt["w"] * tdx
                    break
            if not airborne and goal[1] - pos[1] > 2.2 and dist < 7.0:
                airborne, vy = True, 34.0          # a ledge: jump for it
        if not airborne and goal[1] >= pos[1] - 2.3:
            # a bot will not walk off an edge its line does not drop from
            # (brain._edge_guard): along the edge if it can, else it stops
            near = solid.near(pos[0], pos[2])
            if not body_module.supported(near, pos[0] + vx * dt, pos[1], pos[2] + vz * dt):
                if vx and body_module.supported(near, pos[0] + vx * dt, pos[1], pos[2]):
                    vz = 0.0
                elif vz and body_module.supported(near, pos[0], pos[1], pos[2] + vz * dt):
                    vx = 0.0
                else:
                    return False, "a bot stops at the edge (at %.1f,%.1f,%.1f): mark a jump, " \
                                  "or close the gap" % tuple(pos)
        vy -= 62.0 * gravity(pos) * dt
        vel = [vx + push[0], vy, vz + push[1]]
        boxes = solid.near(pos[0], pos[2])
        result = body_module.move(boxes, pos, vel, dt)
        if result.grounded and vel[1] <= 0.0:
            airborne, vy = False, 0.0
        else:
            airborne, vy = True, vel[1]
        if pos[1] < fall_y:
            return False, "fell, at %.1f,%.1f,%.1f" % tuple(pos)
        t += dt
    return False, "never got there (at %.1f,%.1f,%.1f)" % tuple(pos)


def check_reachability(solid: Solid, data: Dict[str, Any],
                       targets: Sequence[Tuple[str, List[float]]],
                       spacing: float = 5.0,
                       area: Optional[Tuple[float, float, float, float]] = None
                       ) -> List[str]:
    """Walk out from the first spawn and confirm the map joins up.

    Falling is one way, so this is run from each spawn *and* back from every
    objective: a route in that is not a route out would be a flag room you
    can never carry anything out of.  ``area`` limits the walk to one place
    of a map made of several.
    """
    if area is None:
        parts = data["parts"]
        xs = [p["p"][0] for p in parts]
        zs = [p["p"][2] for p in parts]
        area = (min(xs), max(xs), min(zs), max(zs))
    nodes = walkable_graph(solid, area, data.get("kill_y", -60.0), spacing)
    problems = []
    anchors = [t for t in targets if "spawn" in t[0] or "muster" in t[0]][:2]
    if not anchors:
        anchors = targets[:1]
    for label, point in anchors:
        start = nearest_node(nodes, area, spacing, point)
        if start is None:
            problems.append("no standing room anywhere near %s" % label)
            continue
        seen = reachable_from(nodes, start)
        for other_label, other in targets:
            node = nearest_node(nodes, area, spacing, other)
            if node is None or node in seen:
                continue
            problems.append("%s cannot be walked to from %s"
                            % (other_label, label))
        # and the way back, which falling alone does not give you
        returns = reachable_from(nodes, start, back=True)
        for other_label, other in targets:
            node = nearest_node(nodes, area, spacing, other)
            if node is None:
                continue
            if node not in returns:
                problems.append("%s is a one-way trip -- no route back to %s"
                                % (other_label, label))
    return problems


# ------------------------------------------------------------------ main
def audit(name: str, module) -> int:
    data = module.build()
    parts = data["parts"]
    # an event world's switchable solids that start switched on (a lift
    # bridge down, a gate shut) are part of the map as it is first played
    switched = [part for area in (data.get("markers") or {}).get("areas") or []
                for d in (area.get("dynamic") or {}).values() if d.get("on")
                for part in d.get("parts") or []]
    # and so are Prop Panic's live props (the ones a twist can pick up), where
    # they start out
    for area in (data.get("markers") or {}).get("areas") or []:
        if any(d.get("live") for d in (area.get("extra") or {}).get("decor") or []):
            from app.game.maps.events.prop_panic.catalogue import live_parts
            switched += live_parts(area["extra"])
    if switched:
        parts = parts + switched
        data = dict(data, parts=parts)
    colliders = [p for p in parts if p.get("col")]
    solid = Solid(parts)

    points: List[Tuple[str, List[float]]] = []
    for team, spawns in (data.get("spawns") or {}).items():
        for i, spawn in enumerate(spawns):
            points.append(("%s spawn %d" % (team, i), list(spawn["p"])))
    for key, value in (data.get("markers") or {}).items():
        if isinstance(value, dict) and isinstance(value.get("p"), list):
            points.append((key, list(value["p"])))
        elif isinstance(value, list) and value and isinstance(value[0], dict) \
                and isinstance(value[0].get("p"), list):
            for i, entry in enumerate(value):
                points.append(("%s %d" % (key, i), list(entry["p"])))

    # a map of separate places (Last Light) lists each one's own spawns,
    # supplies and infected spawns inside its area record
    areas = (data.get("markers") or {}).get("areas") or []
    for area in areas:
        for i, spawn in enumerate(area.get("safe") or []):
            points.append(("%s safe spawn %d" % (area["id"], i), list(spawn["p"])))
        for i, spawn in enumerate(area.get("zspawn") or []):
            points.append(("%s zspawn %d" % (area["id"], i), list(spawn["p"])))
        # an event world's areas carry spawns per team (and stage)
        for team, spawns in (area.get("spawns") or {}).items():
            for i, spawn in enumerate(spawns):
                points.append(("%s %s spawn %d" % (area["id"], team, i), list(spawn["p"])))
        # and anything else a body has to fit at (Blackout Relay's flags,
        # muster pads and outposts)
        for i, probe in enumerate(area.get("probes") or []):
            points.append(("%s %s %d" % (area["id"], probe.get("label", "probe"), i),
                           list(probe["p"])))
    lobby = (data.get("markers") or {}).get("lobby")
    if lobby:
        for i, spawn in enumerate(lobby.get("safe") or []):
            points.append(("lobby spawn %d" % i, list(spawn["p"])))

    fights = find_zfighting(parts, Opaque(parts))
    index = PartIndex(parts)
    floating = find_floating_decor(parts, index)
    hanging = find_hanging_lights(parts, index)
    walkable = find_walkthrough(parts, solid, index)
    loose = find_loose_decor(parts, index)
    strung = find_strung_through(data, parts, index) + find_poles_through(parts, index, Opaque(parts))
    mirror = getattr(module, "MIRROR_AXIS", None)
    lopsided = find_asymmetry(parts, mirror) if mirror else []
    spawn_problems = check_points(solid, points)
    field_problems = check_playfield(solid, data)
    key_points = [pt for pt in points
                  if "spawn" in pt[0] or "flag_" in pt[0] or "outpost" in pt[0]]
    course_problems: List[str] = []
    if "--fast" in sys.argv:
        route_problems = []
    elif areas:
        # each area on its own, from its safe room to everything in it
        route_problems = []
        for area in areas:
            if (area.get("points") or {}).get("route"):
                # an obstacle course: run, not walked (see check_course);
                # a run is exact, so what it finds counts
                course_problems += check_course(data, area)
                continue
            if area.get("safe"):
                targets = [("%s safe spawn" % area["id"], area["safe"][0]["p"])]
            else:
                targets = [("%s %s spawn" % (area["id"], team), spawns[0]["p"])
                           for team, spawns in sorted((area.get("spawns") or {}).items())
                           if spawns]
                for team, spawns in sorted((area.get("spawns") or {}).items()):
                    targets += [("%s %s spawn %d" % (area["id"], team, i), sp["p"])
                                for i, sp in enumerate(spawns[1:], 1)]
            targets += [("%s zspawn %d" % (area["id"], i), z["p"])
                        for i, z in enumerate(area.get("zspawn") or [])]
            for kind, entries in (area.get("points") or {}).items():
                targets += [("%s %s %d" % (area["id"], kind, i), e["p"])
                            for i, e in enumerate(entries)]
            if area.get("lure"):
                targets.append(("%s lure" % area["id"], area["lure"]["p"]))
            # an event world's areas are walked on a finer grid: their
            # stairs and walkways are a player's width or two across, and a
            # five-unit grid steps straight over them
            spacing = 5.0 if area.get("safe") else 2.5
            route_problems += check_reachability(solid, data, targets, spacing=spacing,
                                                 area=tuple(area["rect"]))
    else:
        route_problems = check_reachability(solid, data, key_points)

    print("=" * 74)
    print("%s -- %s" % (name, data.get("name", "?")))
    print("  parts %d   colliders %d   spawn/marker probes %d"
          % (len(parts), len(colliders), len(points)))
    for title, items in (("z-fighting", fights),
                         ("decor over a void", floating),
                         ("lights in the air", hanging),
                         ("walk-through clutter", walkable),
                         ("loose decor", loose),
                         ("strung through", strung),   # strings of lights, poles
                         ("mirror symmetry", lopsided),
                         ("spawns and markers", spawn_problems),
                         ("playfield", field_problems),
                         ("routes", route_problems + course_problems)):
        if not items:
            print("  %-20s clean" % title)
            continue
        print("  %-20s %d problem(s)" % (title, len(items)))
        for line in items[:int(os.environ.get("MAPCHECK_SHOW", "14"))]:
            print("      - %s" % line)
        if len(items) > int(os.environ.get("MAPCHECK_SHOW", "14")):
            print("      ... and %d more" % (len(items) - int(os.environ.get("MAPCHECK_SHOW", "14"))))
    return (len(fights) + len(floating) + len(hanging) + len(walkable) +
            len(loose) + len(strung) + len(lopsided) + len(spawn_problems) +
            len(field_problems) + len(course_problems))


def main(argv: Sequence[str]) -> int:
    argv = list(argv)
    if "--area" in argv:
        from app.game.maps import solo
        at = argv.index("--area")
        os.environ[solo.ENV] = argv[at + 1]
        del argv[at:at + 2]
    wanted = [a for a in argv[1:] if not a.startswith("-")] or sorted(MAPS)
    total = 0
    for name in wanted:
        if name not in MAPS:
            print("unknown map %r (have: %s)" % (name, ", ".join(sorted(MAPS))))
            return 2
        total += audit(name, MAPS[name])
    print("=" * 74)
    print("%d problem(s) in total" % total)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
