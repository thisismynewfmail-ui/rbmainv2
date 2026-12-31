"""Blackout Relay's rides: ways across a map that carry you.

A map of the rotation can declare a few rides beside its lanes -- a geyser
that throws you up onto the rim, a zipline from the crow's nest to the quay,
an updraft up the inside of a tower.  Walk onto the pad at one end and the
ride takes you along its line and puts you down at the other.  It is a short
cut and never the only way: every map is whole on foot, and is audited on
foot, so nobody ever needs one.

**The server does the carrying.**  It sees a body standing on a pad, tells
everybody (``brride``), and moves that body along the line itself until it is
down; what the rider's own browser says about where it is counts for nothing
while the ride has hold of it, and starts to count again when it says it has
landed (``act`` ``down``, or a moment later if it never does).  The browser
draws the same line from the same numbers (RelayRides in
static/js/worlds/blackout_relay_rigs.js), so nobody is ever corrected, and a
client that has never heard of rides is simply put where it ought to be.  You
can look about, shoot and be shot on the way; a flag you carry comes with you.

**The bots ride too.**  Each ride is a one-way edge of their graph, as long
as it takes, so a path that is quicker by it goes by it; a bot whose plan has
one in it walks onto the pad and is carried as anybody is.  One that merely
crosses a pad on its way somewhere else is left alone.

**A ride** is written down by the kit (``RelayArea.ride`` in
app/game/maps/relay/kit.py), in the world's coordinates, all of them the
rider's *feet*:

    a, b     the pad and the landing, each standing on a floor
    r        how near the middle of the pad counts as on it
    kind     ``arc``   thrown: ``vy`` up, under gravity ``g``, for ``time``
             ``line``  along ``path`` at ``speed``, easing in and out over
                       ``ease``
    hop      the speed it sets you down with, on the way you were going
    pose     how a rider holds himself ("jump": arms up, for hanging from a
             cable; "sit" for a slide); arcs do without
    name     what it is called

``problems`` is the audit: the line is clear of the map for a whole body, both
ends are somewhere to stand, it does not hand anybody a flag, it has its twin
on the other half, and the bots' graph has a place at each end.
tools/relaytests.py runs it on every map, and the world's own self-test does
on whichever map is on the bench.
"""
from __future__ import annotations

import math
from array import array
from typing import Any, Dict, List, Optional, Sequence, Tuple

Vec = List[float]

ARC_G = 62.0            # the game's own gravity
ON_PAD = 1.3            # a body this far above or below a pad is not on it
WAIT = 1.6              # how long a rider's browser has to say it is down
BOT_SEES = 10.0         # a bot whose plan has the ride in it steps onto the pad from here
LONGEST = 8.0           # seconds: longer than this is a sentence, not a ride
FASTEST = 95.0
FLAG_CLEAR = 24.0       # no ride starts or ends this near a flag...
SPAWN_CLEAR = 8.0       # ...or starts this near where people come in


class Ride:
    """One ride, ready to be ridden."""

    __slots__ = ("spec", "index", "name", "a", "b", "r", "kind", "time", "pts", "lens",
                 "speed", "ease", "vy", "g", "hop", "pose")

    def __init__(self, index: int, spec: Dict[str, Any]):
        self.spec, self.index = spec, index
        self.name = str(spec.get("name") or "the ride")
        self.a, self.b = [float(v) for v in spec["a"]], [float(v) for v in spec["b"]]
        self.r = float(spec.get("r", 2.6))
        self.kind = spec.get("kind", "line")
        self.hop = float(spec.get("hop", 6.0))
        self.pose = str(spec.get("pose") or "")
        self.vy, self.g = float(spec.get("vy", 0.0)), float(spec.get("g", ARC_G))
        self.pts = [[float(v) for v in p] for p in spec.get("path") or [self.a, self.b]]
        self.lens = [0.0]
        for p, q in zip(self.pts, self.pts[1:]):
            self.lens.append(self.lens[-1] + math.dist(p, q))
        self.speed = max(1.0, float(spec.get("speed", 30.0)))
        self.ease = min(float(spec.get("ease", 0.45)), self.lens[-1] / self.speed)
        self.time = float(spec["time"]) if self.kind == "arc" else self.lens[-1] / self.speed + self.ease

    def at(self, tau: float) -> Tuple[Vec, Vec, bool]:
        """Where a rider's feet are ``tau`` seconds in, how fast they are
        going, and whether they have arrived."""
        done = tau >= self.time
        tau = max(0.0, min(self.time, tau))
        a, b = self.a, self.b
        if self.kind == "arc":
            u, whole = tau / self.time, self.time
            return ([a[0] + (b[0] - a[0]) * u, a[1] + self.vy * tau - 0.5 * self.g * tau * tau,
                     a[2] + (b[2] - a[2]) * u],
                    [(b[0] - a[0]) / whole, self.vy - self.g * tau, (b[2] - a[2]) / whole], done)
        v, e, length = self.speed, max(1e-6, self.ease), self.lens[-1]
        if tau < e:
            s, now_v = v * tau * tau / (2.0 * e), v * tau / e
        elif tau < self.time - e:
            s, now_v = v * (tau - e / 2.0), v
        else:
            left = self.time - tau
            s, now_v = length - v * left * left / (2.0 * e), v * left / e
        for k in range(1, len(self.pts)):
            if s <= self.lens[k] or k == len(self.pts) - 1:
                seg = max(1e-6, self.lens[k] - self.lens[k - 1])
                f = max(0.0, min(1.0, (s - self.lens[k - 1]) / seg))
                p, q = self.pts[k - 1], self.pts[k]
                d = [(q[i] - p[i]) / seg for i in range(3)]
                return ([p[i] + (q[i] - p[i]) * f for i in range(3)],
                        [d[i] * now_v for i in range(3)], done)
        return list(b), [0.0, 0.0, 0.0], done

    def cost(self) -> float:
        """How far this is for a bot, in ground covered at a walk: getting on
        costs it a stride or two."""
        return self.time * 22.0 + 6.0

    def on(self, pos: Sequence[float], share: float = 1.0) -> bool:
        a = self.a
        return abs(pos[1] - a[1]) < ON_PAD and math.hypot(pos[0] - a[0], pos[2] - a[2]) < self.r * share


class Rides:
    """The rides of the map a round is on, and who is on them."""

    def __init__(self, instance):
        self.instance = instance
        self.list: List[Ride] = []
        self.riders: Dict[int, Tuple[Ride, float]] = {}   # pid -> (ride, when it left)
        self.landing: Dict[int, float] = {}               # pid -> how long we wait to hear it is down
        self.spent: set = set()                           # pids yet to step off the pad they are on
        self.taken: Dict[str, int] = {}                   # ride -> how many times, for the tests

    def arm(self, area: Dict[str, Any]) -> None:
        """The map has changed (or the round begun again): nobody is on anything."""
        specs = (area.get("markers") or {}).get("rides") or []
        self.list = [Ride(i, s) for i, s in enumerate(specs)]
        self.riders.clear()
        self.landing.clear()
        self.spent.clear()

    # ---------------------------------------------------------- the riders
    def holds(self, player) -> bool:
        """Is this player's position the ride's to say, not their browser's?"""
        return player.pid in self.riders or player.pid in self.landing

    def tick(self, moment: float) -> None:
        if not self.list and not self.riders and not self.landing:
            return
        inst = self.instance
        link_all(getattr(inst.host, "nav", None), inst.map)
        for pid, (ride, left) in list(self.riders.items()):
            player = inst.players.get(pid)
            if player is None or not player.alive:
                self.riders.pop(pid, None)
                continue
            pos, vel, done = ride.at(moment - left)
            player.pos, player.vel = pos, vel
            player.grounded, player.airborne_since = False, 0.0
            player.anim = ride.pose or ("jump" if vel[1] > 1.0 else "fall")
            if done:
                self._land(player, ride, moment)
        for pid, until in list(self.landing.items()):
            if moment > until or pid not in inst.players or not inst.players[pid].alive:
                self.landing.pop(pid, None)
        for player in list(inst.players.values()):
            if not player.alive or self.holds(player):
                continue
            ride = next((r for r in self.list if r.on(player.pos)), None)
            if ride is None:
                self.spent.discard(player.pid)
            if player.brain is not None:
                self._bot(player, moment)
            elif ride is not None and player.grounded and player.pid not in self.spent \
                    and inst.gear.can_move(player):
                self.board(player, ride, moment)

    def board(self, player, ride: Ride, moment: float) -> None:
        self.riders[player.pid] = (ride, moment)
        self.taken[ride.name] = self.taken.get(ride.name, 0) + 1
        self.instance.broadcast({"t": "brride", "id": player.pid, "r": ride.index})
        self.instance.on_ride(player, ride.spec)

    def _land(self, player, ride: Ride, moment: float) -> None:
        self.riders.pop(player.pid, None)
        self.spent.add(player.pid)       # (a landing on another pad waits until you step off it)
        player.pos = list(ride.b)
        player.vel = [0.0, 0.0, 0.0]
        player.last_ground_pos = list(ride.b)
        player.last_pos_time = moment
        brain = player.brain
        if brain is None:
            self.landing[player.pid] = moment + WAIT
            return
        k = self._ahead(brain, ride)
        brain.waypoints = brain.waypoints[k + 1:] if k >= 0 else []
        brain.repath_at = 0.0             # and plan again from here on the next think
        brain.ground = list(ride.b)
        brain.last_progress = (list(ride.b), moment)
        brain.airborne, brain.vy, brain.climb = True, 0.0, None

    def look(self, player, message: Dict[str, Any], moment: float) -> None:
        """A rider's browser still says where they are looking."""
        player.last_input = player.last_pos_time = moment
        try:
            player.yaw = float(message.get("y", player.yaw))
            player.pitch = max(-1.55, min(1.55, float(message.get("pi", player.pitch))))
        except (TypeError, ValueError):
            pass

    def down(self, player, moment: float) -> None:
        """A rider's browser says it has put them down.  Whatever it sent
        before this was from the ride; whatever it sends now is theirs."""
        if player.pid in self.riders:
            ride, left = self.riders[player.pid]
            if moment - left < ride.time * 0.75:
                return                    # it cannot be, yet
            self._land(player, ride, moment)
        self.landing.pop(player.pid, None)
        player.last_pos_time = moment

    # ------------------------------------------------------------- the bots
    @staticmethod
    def _ahead(brain, ride: Ride) -> int:
        """Which of the bot's next few steps is this ride's landing (-1: none
        of them, and it is only passing by)."""
        b = ride.b
        for k, step in enumerate(brain.waypoints[:4]):
            if abs(step[1] - b[1]) < 3.0 and math.hypot(step[0] - b[0], step[2] - b[2]) < 5.0:
                return k
        return -1

    def _bot(self, player, moment: float) -> None:
        brain = player.brain
        if not brain.waypoints or brain.airborne or player.pid in self.spent:
            return
        for ride in self.list:
            a = ride.a
            off = math.hypot(player.pos[0] - a[0], player.pos[2] - a[2])
            if off > BOT_SEES or abs(player.pos[1] - a[1]) > 3.0:
                continue
            k = self._ahead(brain, ride)
            if k < 0:
                continue
            if ride.on(player.pos, 0.85) and self.instance.gear.can_move(player):
                self.board(player, ride, moment)
            else:
                brain.waypoints[:k] = [list(a)]
            return

    def carries(self, brain) -> bool:
        """True while a ride has a bot's body in hand (Brain.step leaves it
        alone): all that is left to it is which way it looks."""
        held = self.riders.get(brain.p.pid)
        if held is None:
            return False
        p = brain.p
        brain.airborne, brain.vy = False, 0.0
        if brain.target is not None:
            p.yaw, p.pitch = brain.aim_yaw, brain.aim_pitch
        else:
            ride = held[0]
            p.yaw = math.atan2(ride.b[0] - ride.a[0], ride.b[2] - ride.a[2])
            brain.aim_yaw = p.yaw
        return True


# ==================================================================== graph
def all_rides(map_data: Dict[str, Any]) -> List[Ride]:
    out = []
    for area in (map_data.get("markers") or {}).get("areas") or []:
        out += [Ride(i, s) for i, s in enumerate((area.get("markers") or {}).get("rides") or [])]
    return out


def ends(grid, ride: Ride) -> Tuple[int, int]:
    """The graph's places at a ride's two ends (-1: none near enough)."""
    found = []
    for point in (ride.a, ride.b):
        node = grid.nearest(point, 1)
        if node >= 0:
            at = grid.point(node)
            if abs(at[1] - point[1]) > 1.6 or math.hypot(at[0] - point[0], at[2] - point[2]) > 4.5:
                node = -1
        found.append(node)
    return found[0], found[1]


def link_all(grid, map_data: Dict[str, Any]) -> None:
    """Put every ride on the map into the bots' graph, once, as soon as the
    graph is there: one-way edges, each as long as its ride takes.

    One graph serves all the rounds of a host, and paths are only ever read
    from the thread that is calling this; the distance fields are worked out
    on a thread of their own, so the edges wait for one that is at work."""
    if grid is None or not grid.ready or getattr(grid, "relay_rides", False):
        return
    rides = all_rides(map_data)
    if hasattr(grid, "add_links"):
        grid.relay_rides = True
        grid.add_links([(r.a, r.b, r.cost()) for r in rides])
        return
    with grid._field_lock:
        if grid._field_busy or grid._pending_fields:
            return
        grid.relay_rides = True
        away: Dict[int, List[Tuple[int, float]]] = {}
        back: Dict[int, List[Tuple[int, float]]] = {}
        for ride in rides:
            a, b = ends(grid, ride)
            if a < 0 or b < 0 or a == b:
                continue
            away.setdefault(a, []).append((b, ride.cost()))
            back.setdefault(b, []).append((a, ride.cost()))
        if not away:
            return
        grid.out_off, grid.out_to, grid.out_cost = _with_edges(
            grid.out_off, grid.out_to, grid.out_cost, away)
        grid.in_off, grid.in_to, grid.in_cost = _with_edges(
            grid.in_off, grid.in_to, grid.in_cost, back)
        # the distances worked out so far know nothing of them
        grid.fields = {}


def _with_edges(off, to, cost, extra: Dict[int, List[Tuple[int, float]]]):
    """A packed edge list (each node's edges are to[off[n]:off[n + 1]]) with a
    few more edges in it."""
    new_to, new_cost, new_off = array(to.typecode), array(cost.typecode), array(off.typecode)
    cursor = seen = shift = 0
    for node in sorted(extra):
        end = off[node + 1]
        new_to.extend(to[cursor:end])
        new_cost.extend(cost[cursor:end])
        new_off.extend(off[seen:node + 1] if not shift else
                       array(off.typecode, (v + shift for v in off[seen:node + 1])))
        for other, price in extra[node]:
            new_to.append(other)
            new_cost.append(price)
        shift += len(extra[node])
        cursor, seen = end, node + 1
    new_to.extend(to[cursor:])
    new_cost.extend(cost[cursor:])
    new_off.extend(array(off.typecode, (v + shift for v in off[seen:])))
    return new_off, new_to, new_cost


# ==================================================================== audit
def problems(instance, area: Dict[str, Any]) -> List[str]:
    """What is wrong with a map's rides (nothing, for a map without any)."""
    markers = area.get("markers") or {}
    rides = [Ride(i, s) for i, s in enumerate(markers.get("rides") or [])]
    cx, _, cz = area["centre"]
    out: List[str] = []

    def at(p) -> str:
        return "(%.1f, %.1f, %.1f)" % (p[0] - cx, p[1], p[2] - cz)

    def floored(p) -> bool:
        drop = instance.ray_world([p[0], p[1] + 1.0, p[2]], [0.0, -1.0, 0.0], 6.0) - 1.0
        return drop < 0.7
    flags = [markers["flag_%s" % t]["p"] for t in ("red", "blue") if "flag_%s" % t in markers]
    spawns = [e["p"] for key in ("muster_red", "muster_blue", "outpost_red", "outpost_blue")
              for e in markers.get(key) or []]
    grid = getattr(instance.host, "nav", None)
    for ride in rides:
        who = "%s %s" % (ride.name, at(ride.a))
        twin = any(math.dist([-o.a[0], o.a[1], o.a[2]], ride.a) < 0.05
                   and math.dist([-o.b[0], o.b[1], o.b[2]], ride.b) < 0.05
                   and abs(o.time - ride.time) < 0.01 for o in rides)
        if not twin:
            out.append("%s has no twin on the other half" % who)
        if ride.time > LONGEST:
            out.append("%s takes %.1f s (no more than %.0f)" % (who, ride.time, LONGEST))
        for label, p in (("starts", ride.a), ("lands", ride.b)):
            if not instance.body_fits(*p):
                out.append("%s %s inside something, at %s" % (who, label, at(p)))
            elif not floored(p):
                out.append("%s %s over nothing, at %s" % (who, label, at(p)))
            near = min([math.dist(p, f) for f in flags] or [1e9])
            if near < FLAG_CLEAR:
                out.append("%s %s %.0f from a flag (keep %.0f off)" % (who, label, near, FLAG_CLEAR))
        near = min([math.dist(ride.a, s) for s in spawns] or [1e9])
        if near < SPAWN_CLEAR:
            out.append("%s starts %.0f from where people come in (keep %.0f off)" % (who, near, SPAWN_CLEAR))
        # a whole body goes along it, half a unit at a time
        steps = max(4, int(ride.time * FASTEST / 0.5) // 2)
        fastest, hit = 0.0, None
        for k in range(steps + 1):
            pos, vel, _ = ride.at(ride.time * k / steps)
            fastest = max(fastest, math.hypot(*vel))
            if hit is None and not instance.body_fits(*pos):
                hit = pos
        if hit is not None:
            out.append("%s runs into something at %s" % (who, at(hit)))
        if fastest > FASTEST:
            out.append("%s goes %.0f a second (no more than %.0f)" % (who, fastest, FASTEST))
        if grid is not None and grid.ready:
            a, b = ends(grid, ride)
            if a < 0 or b < 0:
                out.append("%s: the bots' graph has nowhere to stand at its %s (give it a floor eight "
                           "across, clear of walls)" % (who, "pad" if a < 0 else "landing"))
    return out
