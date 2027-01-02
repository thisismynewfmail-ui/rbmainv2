"""The bots' graph with some of its spots shut, for one round.

The graph (nav.py) is built once per host from the map's solids and every
round on that host walks the same one.  It knows nothing of the solids an
event world switches on and off while it plays (ArenaArea.dynamic): a door
snowed in halfway through a round is still a door to it, an open trapdoor
still a floor.  A :class:`Detour` stands in front of the graph for one round
-- it takes the graph's place as the runner's ``nav`` -- and answers
everything the graph does with the spots a switched solid has taken out left
out: a search goes round by the other door, no corner is cut across the
hole, and nobody is sent to stand where the snow is.

``barred``     the spots a solid takes out when it comes down across a way
``unfloored``  the ones that lose the floor they stand on when it goes
``shut`` / ``open``  take a set of them out under a key, and put it back
``reach``      every spot that can still be walked to from one of them
"""
from __future__ import annotations

import heapq
import math
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Set, Tuple

from ..instance import PLAYER_SIZE
from .nav import DROP_MAX, INF, STEP_UP, NavGrid

Box = Tuple[Sequence[float], Sequence[float]]


class Detour:
    def __init__(self, grid: NavGrid,
                 los: Optional[Callable[[Sequence[float], Sequence[float]], bool]] = None):
        self.grid = grid
        self.los = los
        self.keys: Dict[str, FrozenSet[int]] = {}
        self.closed: Set[int] = set()

    def __getattr__(self, name: str) -> Any:
        # everything this does not answer itself is the graph's own business
        return getattr(self.grid, name)

    # ------------------------------------------------------------ what is shut
    def shut(self, key: str, nodes: Iterable[int]) -> None:
        self.keys[key] = frozenset(nodes)
        self.closed = set().union(*self.keys.values())

    def open(self, key: str) -> None:
        if self.keys.pop(key, None) is not None:
            self.closed = set().union(*self.keys.values()) if self.keys else set()

    def _round(self, boxes: Iterable[Box]):
        """Every spot whose body could touch one of ``boxes`` from above or
        the side, with the box: (node, lo, hi).  Never less than half the
        grid's own spacing round each, so that no step from spot to spot can
        go over a wall thinner than the grid without landing beside it."""
        g = self.grid
        hw = max(PLAYER_SIZE[0] / 2.0, g.spacing / 2.0 + 1e-3)
        hd = max(PLAYER_SIZE[2] / 2.0, g.spacing / 2.0 + 1e-3)
        for lo, hi in boxes:
            ix0 = int(math.floor((lo[0] - hw - g.x0) / g.spacing)) + 1
            ix1 = int(math.ceil((hi[0] + hw - g.x0) / g.spacing)) - 1
            iz0 = int(math.floor((lo[2] - hd - g.z0) / g.spacing)) + 1
            iz1 = int(math.ceil((hi[2] + hd - g.z0) / g.spacing)) - 1
            for ix in range(ix0, ix1 + 1):
                for iz in range(iz0, iz1 + 1):
                    for node in g.cols.get(ix * g.nz + iz) or ():
                        yield node, lo, hi

    def barred(self, boxes: Iterable[Box]) -> Set[int]:
        """The spots ``boxes`` take out by being there: a body standing on
        one would be in the solid, and it is too high to step up onto."""
        py, height = self.grid.py, PLAYER_SIZE[1]
        return {node for node, lo, hi in self._round(boxes)
                if hi[1] > py[node] + STEP_UP and lo[1] < py[node] + height}

    def unfloored(self, boxes: Iterable[Box], held: Callable[[List[float]], bool]) -> Set[int]:
        """The spots ``boxes`` take out by going: the ones standing on top of
        one, unless ``held(point)`` says something else is under them."""
        g = self.grid
        out = set()
        for node, _lo, hi in self._round(boxes):
            if abs(g.py[node] - hi[1]) < 0.12 and node not in out and not held(g.point(node)):
                out.add(node)
        return out

    def reach(self, start: int) -> bytearray:
        """A flag for every spot: can it be walked to from ``start`` as
        things stand?  (A few milliseconds over a whole place.)"""
        g = self.grid
        seen = bytearray(g.size)
        if start < 0:
            return seen
        for node in self.closed:
            seen[node] = 2
        off, to = g.out_off, g.out_to
        todo = [start]
        seen[start] = 1
        while todo:
            node = todo.pop()
            for k in range(off[node], off[node + 1]):
                nxt = to[k]
                if not seen[nxt]:
                    seen[nxt] = 1
                    todo.append(nxt)
        for node in self.closed:
            if seen[node] == 2:
                seen[node] = 0
        return seen

    # --------------------------------------------- the graph's own questions
    def nearest(self, pos: Sequence[float], reach: int = 2, standing: bool = False) -> int:
        node = self.grid.nearest(pos, reach, standing)
        if node < 0 or node not in self.closed:
            return node
        # right up against the solid: the closest spot on this side of it
        # (the one just through the wall is no closer for being near)
        g = self.grid
        ix, iz = g.column(pos[0], pos[2])
        rise = STEP_UP + 0.6
        found = []
        for dx in range(-reach - 2, reach + 3):
            for dz in range(-reach - 2, reach + 3):
                for other in g.cols.get((ix + dx) * g.nz + (iz + dz)) or ():
                    dy = g.py[other] - pos[1]
                    if other in self.closed or dy > rise or dy < -DROP_MAX:
                        continue
                    found.append((math.hypot(g.px[other] - pos[0], g.pz[other] - pos[2]) + abs(dy),
                                  other))
        if not found:
            return -1
        found.sort()
        if self.los is not None:
            eye = [pos[0], pos[1] + 2.6, pos[2]]
            for _d, other in found[:24]:
                if self.los(eye, [g.px[other], g.py[other] + 2.6, g.pz[other]]):
                    return other
        return found[0][1]

    def walkable(self, x: float, y: float, z: float) -> bool:
        g = self.grid
        ix, iz = g.column(x, z)
        return any(abs(g.py[n] - y) <= STEP_UP and n not in self.closed
                   for n in g.cols.get(ix * g.nz + iz) or ())

    def random_node(self, rng, near: Optional[Sequence[float]] = None, radius: float = 80.0,
                    tries: int = 30) -> int:
        for _ in range(4):
            node = self.grid.random_node(rng, near, radius, tries)
            if node < 0 or node not in self.closed:
                return node
        return -1

    def clear_line(self, a: Sequence[float], b: Sequence[float]) -> bool:
        if not self.closed:
            return self.grid.clear_line(a, b)
        g = self.grid
        dx, dz = b[0] - a[0], b[2] - a[2]
        steps = max(1, int(math.hypot(dx, dz) / (g.spacing * 0.5)))
        for s in range(1, steps):
            f = s / float(steps)
            if not self.walkable(a[0] + dx * f, a[1] + (b[1] - a[1]) * f, a[2] + dz * f):
                return False
        return True

    def smooth(self, start: Sequence[float], nodes: List[int], limit: int = 10,
               los=None) -> List[List[float]]:
        # the graph's own string-pulling, asking this which lines are clear
        return NavGrid.smooth(self, start, nodes, limit, los)       # type: ignore[arg-type]

    def astar(self, start: int, goal: int, budget: int = 1500) -> Optional[List[int]]:
        """The graph's search, round whatever is shut."""
        closed = self.closed
        if not closed:
            return self.grid.astar(start, goal, budget)
        if start < 0 or goal < 0:
            return None
        if start == goal:
            return [goal]
        g = self.grid
        px, pz, off, to, step = g.px, g.pz, g.out_off, g.out_to, g.out_cost
        gx, gz = px[goal], pz[goal]
        came: Dict[int, int] = {start: -1}
        cost: Dict[int, float] = {start: 0.0}
        heap = [(math.hypot(px[start] - gx, pz[start] - gz), 0.0, start)]
        best, best_h, expanded = start, INF, 0
        while heap and expanded < budget:
            _f, sofar, node = heapq.heappop(heap)
            if sofar > cost.get(node, INF):
                continue
            expanded += 1
            if node == goal:
                best = goal
                break
            h = math.hypot(px[node] - gx, pz[node] - gz)
            if h < best_h:
                best, best_h = node, h
            for k in range(off[node], off[node + 1]):
                nxt = to[k]
                if nxt in closed:
                    continue
                total = sofar + step[k]
                if total < cost.get(nxt, INF):
                    cost[nxt] = total
                    came[nxt] = node
                    heapq.heappush(heap, (total + math.hypot(px[nxt] - gx, pz[nxt] - gz), total, nxt))
        path = []
        node = best
        while node != -1 and node != start:
            path.append(node)
            node = came.get(node, -1)
        path.reverse()
        return path or None
