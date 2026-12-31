"""Plunder Bay's rides: ways across an island that carry you.

A newer island can have a few beside its paths -- a line from a masthead down
to the beach, a rope to swing over a chasm on, a chute, a mortar that fires
pirates instead of shot, a raft on a rope.  Stand on the pad and press E (or,
for one that is ``auto``, just step onto it) and it takes you along its line
and puts you down at the other end, with whatever you are carrying: a chest
rides too, but both its carrier's hands are full, and everybody can see where
they will come down.  A ride is a short cut and never the only way: every
island is whole on foot, and is audited on foot.

**The server does the carrying.**  It tells everybody who has gone (``pbx``
``ride``) and moves that body along the line itself until it is down; what the
rider's own browser says about where it is counts for nothing while the ride
has hold of it, and starts to count again when it says it has landed (``down``,
or a moment later if it never does) or has let go (``letgo``: jump, on a ride
that can be let go of).  The browser draws the same line from the same numbers
(PBRides in static/js/worlds/plunder_bay_rides.js), so nobody is ever
corrected.  You can look about, shoot and be shot on the way; anything that
would knock you about on the ground knocks you off.

**The bots ride too.**  Each ride is a one-way edge of their graph, as long as
it takes, so a path that is quicker by it goes by it.

**A ride** is a line somebody's *feet* go along, in the world's coordinates.
An island's are in its ``extra["rides"]``, written there by the helpers in
app/game/maps/events/plunder_bay/coast.py; a twist can also send one person on
one of its own (:meth:`Rides.take`: a giant bird has them):

    a, b     the pad and the landing, each a floor to stand on
    r        how near the middle of the pad is on it
    kind     ``line``  along ``path`` at ``speed``, easing in and out over
                       ``ease`` seconds
             ``arc``   thrown: up at ``vy``, under gravity ``g``, for ``time``
    name     what it is called ("the masthead line")
    verb     what the prompt says E does ("Slide down to the beach")
    auto     it takes whoever steps on the pad, without a press of E
    gap      seconds before it will take the next one
    drop     you can let go of it on the way
    hop      how fast it sets you down, the way you were going
    pose     how a rider holds himself ("jump": arms up, off a rope; "sit";
             "idle"); left out, he flies as anybody in the air does

:func:`problems` is the audit (the world's own self-test runs it).
"""
from __future__ import annotations

import math
from array import array
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from .. import instance as engine

ARC_G = 62.0            # the game's own gravity
ON_PAD = 1.4            # a body this far above or below a pad is not on it
WAIT = 1.6              # how long a rider's browser has to say it is down
BOT_SEES = 10.0         # a bot whose plan has the ride in it steps onto the pad from here
LONGEST = 9.0           # seconds: longer than this is a sentence, not a ride
FASTEST = 95.0
HOLD_CLEAR = 26.0       # none of them ends this near a hold: the last stretch is on foot
SPAWN_CLEAR = 8.0


class Ride:
    """One ride, ready to be ridden."""

    __slots__ = ("spec", "index", "name", "a", "b", "r", "kind", "time", "pts", "lens", "speed", "ease",
                 "vy", "g", "auto", "gap", "drop", "pose", "free")

    def __init__(self, index: int, spec: Dict[str, Any]):
        self.spec, self.index = spec, index
        self.name = str(spec.get("name") or "the ride")
        self.a, self.b = [float(v) for v in spec["a"]], [float(v) for v in spec["b"]]
        self.r = float(spec.get("r", 2.4))
        self.kind = spec.get("kind", "line")
        self.auto, self.drop = bool(spec.get("auto")), bool(spec.get("drop"))
        self.gap = float(spec.get("gap", 1.0))
        self.pose = str(spec.get("pose") or "")
        self.vy, self.g = float(spec.get("vy", 0.0)), float(spec.get("g", ARC_G))
        self.pts = [[float(v) for v in p] for p in spec.get("path") or [self.a, self.b]]
        self.lens = [0.0]
        for p, q in zip(self.pts, self.pts[1:]):
            self.lens.append(self.lens[-1] + math.dist(p, q))
        self.speed = max(1.0, float(spec.get("speed", 30.0)))
        self.ease = min(float(spec.get("ease", 0.45)), self.lens[-1] / self.speed)
        self.time = float(spec["time"]) if self.kind == "arc" else self.lens[-1] / self.speed + self.ease
        self.free = 0.0                    # when it will take the next one

    def at(self, tau: float) -> Tuple[List[float], List[float], bool]:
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
            s, going = v * tau * tau / (2.0 * e), v * tau / e
        elif tau < self.time - e:
            s, going = v * (tau - e / 2.0), v
        else:
            left = self.time - tau
            s, going = length - v * left * left / (2.0 * e), v * left / e
        for k in range(1, len(self.pts)):
            if s <= self.lens[k] or k == len(self.pts) - 1:
                seg = max(1e-6, self.lens[k] - self.lens[k - 1])
                f = max(0.0, min(1.0, (s - self.lens[k - 1]) / seg))
                p, q = self.pts[k - 1], self.pts[k]
                d = [(q[i] - p[i]) / seg for i in range(3)]
                return [p[i] + (q[i] - p[i]) * f for i in range(3)], [d[i] * going for i in range(3)], done
        return list(b), [0.0, 0.0, 0.0], done

    def cost(self) -> float:
        """How far this is for a bot, in ground covered at a walk: getting on
        costs it a stride or two."""
        return self.time * 22.0 + 6.0

    def on(self, pos: Sequence[float], share: float = 1.0) -> bool:
        a = self.a
        return abs(pos[1] - a[1]) < ON_PAD and math.hypot(pos[0] - a[0], pos[2] - a[2]) < self.r * share


class Rides:
    """The rides of the island a haul is on, and who is on them."""

    def __init__(self, world, specs: Iterable[Dict[str, Any]]):
        self.w = world
        self.list = [Ride(i, s) for i, s in enumerate(specs)]
        self.riders: Dict[int, Tuple[Ride, float]] = {}   # pid -> (ride, when it left)
        self.landing: Dict[int, float] = {}               # pid -> how long we wait to hear it is down
        self.spent: set = set()                           # pids yet to step off the pad they came down on

    # ---------------------------------------------------------- the riders
    def holds(self, player) -> bool:
        """Is this player's position the ride's to say, not their browser's?"""
        return self.w.phase == "active" and (player.pid in self.riders or player.pid in self.landing)

    def riding(self, player) -> Optional[Ride]:
        held = self.riders.get(player.pid)
        return held[0] if held is not None else None

    def pad(self, player) -> Optional[Ride]:
        """The ride whose pad they are standing on."""
        return next((r for r in self.list if r.on(player.pos)), None)

    def tick(self, moment: float) -> None:
        if not self.list and not self.riders and not self.landing:
            return
        w = self.w
        if self.list:
            link_all(getattr(w.host, "nav", None), w.areas.values())
        for pid, (ride, left) in list(self.riders.items()):
            player = w.players.get(pid)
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
            if moment > until or pid not in w.players or not w.players[pid].alive:
                self.landing.pop(pid, None)
        for player in list(w.playing()):
            if player.pid in self.riders or player.pid in self.landing:
                continue
            ride = self.pad(player)
            if ride is None:
                self.spent.discard(player.pid)
            if player.brain is not None:
                self._bot(player, moment)
            elif ride is not None and ride.auto and player.grounded and player.pid not in self.spent:
                self.board(player, ride, moment)

    def use(self, player, moment: float) -> bool:
        """E: on a pad, off they go (True if it was for a ride)."""
        if player.pid in self.riders:
            return True
        ride = self.pad(player)
        if ride is None:
            return False
        self.board(player, ride, moment)
        return True

    def board(self, player, ride: Ride, moment: float) -> bool:
        w = self.w
        if moment < ride.free or not w.gear.can_move(player):
            return False
        ride.free = moment + ride.gap
        self.riders[player.pid] = (ride, moment)
        self.landing.pop(player.pid, None)
        player.extra.pop("pb_act", None)
        player.extra.pop("using", None)
        message: Dict[str, Any] = {"t": "pbx", "k": "ride", "id": player.pid, "i": ride.index}
        if ride.index < 0:
            message["r"] = ride.spec
        w.broadcast(message)
        w.counts["rides"] += 1
        if w.tw is not None:
            w.tw.rode(player, ride.spec, moment)
        return True

    def take(self, player, path: Sequence[Sequence[float]], speed: float, moment: float, **spec: Any) -> bool:
        """Send somebody along a line of a twist's own, wherever they are:
        ``path`` are the places their feet go, in the world's coordinates,
        the last of them a floor (or the air over one: they fall from
        there).  ``spec`` is anything else a ride has (pose, ease, drop)."""
        points = [[round(float(v), 2) for v in p] for p in path]
        body = {"a": points[0], "b": points[-1], "path": points, "speed": speed}
        body.update(spec)
        self.leave(player.pid)
        return self.board(player, Ride(-1, body), moment)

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

    def let_go(self, player, moment: float) -> bool:
        """They have let go of it on the way: they fall from where they are,
        as fast as they were going."""
        held = self.riders.get(player.pid)
        if held is None or not held[0].drop:
            return False
        self._loose(player, moment)
        return True

    def knocked_off(self, player, moment: float) -> None:
        """Something hit them: their browser has to be told."""
        if player.pid not in self.riders:
            self.landing.pop(player.pid, None)
            return
        self._loose(player, moment)
        self.w.broadcast({"t": "pbx", "k": "unride", "id": player.pid})

    def _loose(self, player, moment: float) -> None:
        ride, left = self.riders.pop(player.pid)
        self.spent.add(player.pid)
        player.last_pos_time = moment
        # their browser is a moment behind us, and in the air
        player.extra["launch_until"] = moment + 2.5
        brain = player.brain
        if brain is not None:
            brain.waypoints, brain.repath_at = [], 0.0
            brain.airborne, brain.vy, brain.climb = True, ride.at(moment - left)[1][1], None

    def leave(self, pid: int) -> None:
        """Nothing to do with a ride any more (they went down, came back in)."""
        self.riders.pop(pid, None)
        self.landing.pop(pid, None)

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
            if math.hypot(player.pos[0] - a[0], player.pos[2] - a[2]) > BOT_SEES or abs(player.pos[1] - a[1]) > 3.0:
                continue
            k = self._ahead(brain, ride)
            if k < 0:
                continue
            if not ride.on(player.pos, 0.85) or not self.board(player, ride, moment):
                brain.waypoints[:k] = [list(a)]        # onto it, or wait on it for the next one
            return

    def carries(self, brain) -> bool:
        """True while a ride has a bot's body in hand (Brain.step leaves it
        alone): all that is left to it is which way it looks."""
        held = self.riders.get(brain.p.pid)
        if held is None or self.w.phase != "active":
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
def _ends(grid, ride: Ride) -> Tuple[int, int]:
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


def link_all(grid, areas: Iterable[Dict[str, Any]]) -> None:
    """Put every island's rides into the bots' graph, once, as soon as the
    graph is there: one-way edges, each as long as its ride takes.

    One graph serves all the rounds of a host, and paths are only ever read
    from the thread that is calling this; the distance fields are worked out
    on a thread of their own, so the edges wait for one that is at work."""
    if grid is None or not grid.ready or getattr(grid, "plunder_rides", False):
        return
    rides = [Ride(i, s) for area in areas for i, s in enumerate((area.get("extra") or {}).get("rides") or [])]
    with grid._field_lock:
        if grid._field_busy or grid._pending_fields:
            return
        grid.plunder_rides = True
        away: Dict[int, List[Tuple[int, float]]] = {}
        back: Dict[int, List[Tuple[int, float]]] = {}
        for ride in rides:
            a, b = _ends(grid, ride)
            if a < 0 or b < 0 or a == b:
                continue
            away.setdefault(a, []).append((b, ride.cost()))
            back.setdefault(b, []).append((a, ride.cost()))
        if not away:
            return
        grid.out_off, grid.out_to, grid.out_cost = _with_edges(grid.out_off, grid.out_to, grid.out_cost, away)
        grid.in_off, grid.in_to, grid.in_cost = _with_edges(grid.in_off, grid.in_to, grid.in_cost, back)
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
        new_off.extend(array(off.typecode, (v + shift for v in off[seen:node + 1])))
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
def problems(world, area: Dict[str, Any]) -> List[str]:
    """What is wrong with an island's rides (nothing, for one without any)."""
    rides = [Ride(i, s) for i, s in enumerate((area.get("extra") or {}).get("rides") or [])]
    cx, _, cz = area["centre"]
    out: List[str] = []

    def at(p: Sequence[float]) -> str:
        return "(%.1f, %.1f, %.1f)" % (p[0] - cx, p[1], p[2] - cz)

    def same(p: Sequence[float], q: Sequence[float], sz: float) -> bool:
        return math.dist([cx - (p[0] - cx), p[1], cz + sz * (p[2] - cz)], q) < 0.1

    holds = [m["p"] for m in (area.get("points") or {}).get("hold") or []]
    digs = (area.get("points") or {}).get("dig") or []
    spawns = [s["p"] for team in (area.get("spawns") or {}).values() for s in team]
    grid = getattr(world.host, "nav", None)
    for ride in rides:
        who = "%s %s" % (ride.name, at(ride.a))
        # (an island is a mirror image of itself, or itself turned half round)
        if not any(same(ride.a, o.a, sz) and same(ride.b, o.b, sz) and abs(o.time - ride.time) < 0.02
                   for o in rides for sz in (1.0, -1.0)):
            out.append("%s has no twin on the other crew's side" % who)
        if ride.time > LONGEST:
            out.append("%s takes %.1f s (no more than %.0f)" % (who, ride.time, LONGEST))
        for label, p in (("starts", ride.a), ("lands", ride.b)):
            if not world.body_fits(*p):
                out.append("%s %s inside something, at %s" % (who, label, at(p)))
            elif world.ray_world([p[0], p[1] + 1.0, p[2]], [0.0, -1.0, 0.0], 6.0) > 1.7:
                out.append("%s %s over nothing, at %s" % (who, label, at(p)))
        near = min([math.dist(ride.b, h) for h in holds] or [1e9])
        if near < HOLD_CLEAR:
            out.append("%s lands %.0f from a hold (keep %.0f off: the last stretch is on foot)" % (who, near, HOLD_CLEAR))
        # E on a pad is for the ride: an X in reach of it could not be dug
        for dig in digs:
            if not ride.auto and math.hypot(dig["p"][0] - ride.a[0], dig["p"][2] - ride.a[2]) < ride.r + 3.6 and \
                    abs(dig["p"][1] - ride.a[1]) < 3.0:
                out.append("%s: its pad is in the way of digging at %s" % (who, dig.get("name", "an X")))
        near = min([math.dist(ride.a, s) for s in spawns] or [1e9])
        if near < SPAWN_CLEAR:
            out.append("%s starts %.0f from where people come in (keep %.0f off)" % (who, near, SPAWN_CLEAR))
        # a whole body goes along it, half a unit at a time
        fastest, hit = 0.0, None
        n = max(8, int(ride.time * 60))
        for k in range(n + 1):
            pos, vel, _ = ride.at(ride.time * k / n)
            fastest = max(fastest, math.hypot(*vel))
            if hit is None and not world.body_fits(*pos):
                hit = pos
        if hit is not None:
            out.append("%s runs into something at %s" % (who, at(hit)))
        if fastest > FASTEST:
            out.append("%s goes %.0f a second (no more than %.0f)" % (who, fastest, FASTEST))
        if grid is not None and grid.ready:
            a, b = _ends(grid, ride)
            if a < 0 or b < 0:
                out.append("%s: the bots' graph has nowhere to stand at its %s (give it a floor eight across, "
                           "clear of walls)" % (who, "pad" if a < 0 else "landing"))
    return out
