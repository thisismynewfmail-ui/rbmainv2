"""The Ministry of Paperwork's own machines (app/game/maps/events/sky_sprint/
ministry.py): the typewriter whose keys go down as it types, the casements
along the window ledge, the paternoster, the Minister's executive toy, and
the two places that send you back where you came from.

  **ministry_keys**      a keyboard that types a letter under your feet, and
                         at the end of every line the bar that returns the
                         carriage: hop it, or go back to the start of the line
  **ministry_casement**  windows that bang open over a ledge
  **ministry_lift**      an endless chain of cabins (a mover that keeps you
                         clear of the doorways it is passing)
  **ministry_plane**     the paper planes round the light-well (movers too)
  **ministry_cradle**    five steel balls on strings, the end ones taking
                         turns to swing out over the way past
  **ministry_return**    returned to sender: whatever falls in (the light-well's
                         drift of mail, the shredder)
  **ministry_bell**      the bell on a counter in Reception, and what it does to
                         a queue that has not moved since the spring
  **ministry_seal**      the Minister's rubber stamp, for anybody who is home

The browser's halves are in static/js/worlds/sky_sprint/ministry.js: the same
sums, line for line.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ... import sky_machines
from ...sky_machines import RUN, Clocks, Leg, Machine, Order, flat, phase, smooth, turned
from ...sky_machines_stock import Mover

DOWN, HELD, UP = 0.12, 0.95, 1.25       # a key: down by, held till, up again by (seconds after the stroke)
BAR_H, BAR_LIFT, BAR_T = 2.5, 0.25, 1.2     # the carriage return: how tall, how far off the keys, how thick


@sky_machines.register
class Keys(Machine):
    """``keys`` ``[x, y, z, w, d]`` (the middle of each one's top at rest),
    ``h`` deep, that go down ``dip`` as they are struck: ``strokes`` ``[seconds,
    key]`` through the ``period``.  Every ``line`` seconds, between the two times
    of ``sweep``, a bar runs from ``bar[0]`` to ``bar[1]`` (x) over the lot of
    them, a step for every row."""

    kind = "ministry_keys"
    clock = "hammer"
    events = {"ride": "m_ministry_keys", "shove": "m_ministry_swept"}
    tallies = ("m_ministry_hopped",)
    tests = (("the typewriter types under the racers", ("m_ministry_keys",)),)

    def setup(self) -> None:
        s = self.s
        self.n = len(s["keys"])
        self.bodies = self.n + 1
        self.hits: List[List[float]] = [[] for _ in range(self.n)]
        for at, k in s["strokes"]:
            self.hits[k].append(at)
        rows: Dict[float, Tuple[float, float]] = {}
        for x, y, z, w, d in s["keys"]:
            rows[z] = (y, d)
        self.low = min(y for y, _ in rows.values())
        self.mid = (min(rows) + max(rows)) / 2.0
        self.bar = [[0.0, z - self.mid, BAR_T, d + 1.4, y - self.low + BAR_LIFT, y - self.low + BAR_LIFT + BAR_H]
                    for z, (y, d) in sorted(rows.items())]

    def start(self, moment: float) -> None:
        self.was: Optional[float] = None

    def tick(self, dt: float, moment: float) -> None:
        """Who has just had the bar go by under their feet?"""
        f = self.returning(self.t(self.course.T))
        a, b = self.s["bar"]
        x, was = a + (b - a) * f if f >= 0.0 else None, self.was
        self.was = x
        if x is None or was is None or self.w.phase != "active":
            return
        for p in self.w.playing():
            if p.grounded or not min(x, was) <= p.pos[0] < max(x, was):
                continue
            under = [q[1] for q in self.s["keys"] if abs(q[2] - p.pos[2]) < q[4] / 2.0 + 0.8]
            if under and BAR_LIFT + BAR_H - 0.3 < p.pos[1] - max(under) < 14.0:
                self.count("m_ministry_hopped")
                self.w.badge(p, "ss_ministry_bell")

    def extent(self) -> List[float]:
        keys = self.s["keys"]
        return [min(self.s["bar"]) - 5.0, max(self.s["bar"]) + 5.0, self.low - self.s["dip"] - 4.0,
                max(q[1] for q in keys) + 12.0, min(q[2] for q in keys) - 6.0, max(q[2] for q in keys) + 6.0]

    def offset(self, k: int, t: float) -> float:
        """How far down key ``k`` is."""
        period = float(self.s["period"])
        u = (t + float(self.s.get("ph", 0.0))) % period
        deep = 0.0
        for at in self.hits[k]:
            x = (u - at) % period
            if x < UP:
                f = smooth(x / DOWN) if x < DOWN else (1.0 if x < HELD else 1.0 - smooth((x - HELD) / (UP - HELD)))
                deep = max(deep, f)
        return -deep * self.s["dip"]

    def returning(self, t: float) -> float:
        """How far across the bar is, 0 to 1, or -1 while it is up."""
        v = (t + float(self.s.get("ph", 0.0))) % float(self.s["line"])
        a, b = self.s["sweep"]
        return (v - a) / (b - a) if a <= v <= b else -1.0

    def pose(self, k: int, t: float):
        if k < self.n:
            x, y, z, _, _ = self.s["keys"][k]
            return x, y + self.offset(k, t), z, 0.0
        f = self.returning(t)
        if f < 0.0:
            return None
        a, b = self.s["bar"]
        return a + (b - a) * f, self.low, self.mid, 0.0

    def shapes(self, k: int, t: float):
        if k < self.n:
            _, _, _, w, d = self.s["keys"][k]
            return ((0.0, 0.0, w, d, -self.s["h"], 0.0),)
        return self.bar

    def footing(self, k: int, t: float) -> bool:
        return k < self.n and self.offset(k, t) > -0.8

    # ---------------------------------------------------------- for the bots
    def due(self, t: float, x: float, pace: float) -> Optional[float]:
        """Seconds (of its clock) until the bar gets to somebody at ``x`` who is
        coming to meet it at ``pace``; None once it has gone by."""
        line = float(self.s["line"])
        v = (t + float(self.s.get("ph", 0.0))) % line
        s0, s1 = self.s["sweep"]
        a, b = self.s["bar"]
        speed = abs(b - a) / (s1 - s0)
        if v > s1:
            v -= line
        wait = max(0.0, s0 - v)
        at = a if v < s0 else a + (b - a) * (v - s0) / (s1 - s0)
        gap = (at - x) * (1.0 if a > b else -1.0) - pace * wait
        if gap < -1.0:
            return None
        return wait + max(0.0, gap) / (speed + pace)

    def up_for(self, k: int, t0: float, t1: float) -> bool:
        """Will key ``k`` stay up from ``t0`` to ``t1``?"""
        return all(self.offset(k, t0 + (t1 - t0) * f) > -0.6 for f in (0.0, 0.34, 0.67, 1.0))

    def step_on(self, body, goal: Sequence[float], t: float, rate: float) -> Tuple[Optional[List[float]], bool]:
        """Where to put the next foot: the best key a pace further on that will
        still be up, or (False) nowhere, for the moment."""
        pos, keys = body.pos, self.s["keys"]
        go = 1.0 if goal[0] > pos[0] else -1.0
        if (goal[0] - pos[0]) * go < 9.0:
            return [goal[0], pos[1], goal[2]], True
        best, best_off = None, 1e9
        for k, (x, y, z, w, d) in enumerate(keys):
            ahead = (x - pos[0]) * go
            if w > 8.0 or not 2.4 < ahead < 9.4 or abs(z - pos[2]) > 9.0:
                continue
            tau = math.hypot(x - pos[0], z - pos[2]) / RUN * rate
            if not self.up_for(k, t + max(0.0, tau - 0.12 * rate), t + tau + 0.34 * rate):
                continue
            off = abs(z - pos[2]) * 0.5 + ahead * 0.2 + abs(z - goal[2]) * 0.08
            if off < best_off:
                best, best_off = [x, y, z], off
        return best, best is not None

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Along the keyboard a key at a time, by the ones that will still be up,
        and over the bar when it comes."""
        if leg.home(body, T):
            return Order(done=True)
        at, goal, t, rate, pos = leg.start(T), leg.goal(T), self.t(T), T.rate(self.clock), body.pos
        away = at[0] - goal[0]
        go = 1.0 if away < 0.0 else -1.0
        if leg.stage == "wait":
            if body.airborne:
                return Order(to=at)
            off = flat(at, pos)
            if off > 9.0 or abs(at[1] - pos[1]) > 4.0:
                return Order(lost=True)
            if off > 0.9:
                return Order(to=at)
            due = self.due(t, pos[0], 0.0)
            if due is not None and due / rate < 1.6:
                return Order(say="waiting for the carriage to come back")
            leg.set("type")
        if not body.airborne and (leg.age > leg.limit or pos[1] < self.low - self.s["dip"] - 2.0):
            return Order(lost=True)
        top = min((q[1] for q in self.s["keys"] if abs(q[0] - pos[0]) < q[3] / 2.0 and abs(q[2] - pos[2]) < q[4] / 2.0),
                  default=pos[1])
        if not body.airborne and pos[1] < top - 2.0:
            return Order(say="down a key")
        to, sure = self.step_on(body, goal, t, rate)
        due = self.due(t, pos[0], RUN if to is not None else 0.0)
        hop = not body.airborne and due is not None and 0.1 < due / rate < 0.32 + 0.1 * (1.0 - body.skill) * body.chance()
        if to is None:
            return Order(jump=hop, say="waiting for a key")
        return Order(to=to, jump=hop, say="typing" if sure else "hopping the carriage return")


@sky_machines.register
class Casement(Machine):
    """``leaves`` ``[x, y, z, w, h, phase]``: the foot of each one's hinge on a
    wall that looks to -z, the leaf lying along the wall to -x of it until it
    is flung open, square to the wall, over ``open`` ``[open by, open till,
    shut by]`` of the ``period``.  It rattles from ``rattle`` on."""

    kind = "ministry_casement"
    clock = "hammer"
    events = {"opened": "m_ministry_opened", "shove": "m_ministry_opened"}
    tallies = ("m_ministry_under",)
    tests = (("the windows bang open at racers, or get timed", ("m_ministry_opened", "m_ministry_under")),)
    BEADS = (0.9, 2.3, 3.7, 5.0)

    def setup(self) -> None:
        self.bodies = len(self.s["leaves"])

    def at(self, k: int, t: float) -> float:
        return phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)) + self.s["leaves"][k][5])

    def angle(self, k: int, t: float) -> float:
        """How far open leaf ``k`` is (0 shut, pi/2 square to the wall)."""
        x = self.at(k, t)
        a, b, c = self.s["open"]
        if x < a:
            f = 1.0 - (1.0 - x / a) ** 2
        elif x < b:
            f = 1.0
        elif x < c:
            f = 1.0 - smooth((x - b) / (c - b))
        else:
            f = 0.0
        return f * math.pi / 2.0

    def pose(self, k: int, t: float):
        x, y, z = self.s["leaves"][k][:3]
        return x, y, z, -self.angle(k, t)

    def shapes(self, k: int, t: float):
        h = self.s["leaves"][k][4]
        return tuple((-r, 0.0, 1.3, 1.3, 0.0, h) for r in self.BEADS)

    def touch(self, body, t: float, dt: float):
        pos, mem = body.pos, body.of(self)
        for k, (x, y, z, w, h, _) in enumerate(self.s["leaves"]):
            out, along = z - pos[2], x - pos[0]
            if not (-1.6 < along < w + 1.0 and -0.5 < out < w + 1.2 and y - 3.0 < pos[1] < y + h):
                continue
            u = self.at(k, t)
            if u < self.s["open"][0] + 0.02:
                a = self.angle(k, t)
                far = math.hypot(along, out)
                if far < w + 0.8 and abs(math.atan2(out, along) - a) * far < 2.2:
                    return {"knock": (math.sin(a) * 0.5, -1.0, 27.0, 12.0), "e": "opened", "n": k}
            elif mem.get("under") != k and u > self.s["open"][2]:
                mem["under"] = k
                return {"tally": "m_ministry_under"}
            return None
        return None


class Ferry(Mover):
    """A mover whose bots know which of its many bodies they are standing on
    (the mark they ride to says only: whichever comes by) and get off it as
    soon as there is floor all the way to the mark after."""

    def under(self, pos: Sequence[float], t: float) -> Optional[int]:
        """The body at somebody's feet."""
        for k in range(self.bodies):
            x, y, z, yaw = self.pose(k, t)
            if abs(y - pos[1]) > 1.6 or math.hypot(x - pos[0], z - pos[2]) > 12.0:
                continue
            for ox, oz, w, d, _, _ in self.shapes(k, t):
                ox, oz = turned(ox, oz, yaw)
                if abs(x + ox - pos[0]) < w / 2.0 + 1.0 and abs(z + oz - pos[2]) < d / 2.0 + 1.0:
                    return k
        return None

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if leg.a.get("on") is None:
            return None                          # (getting on is the common pilot's)
        if leg.home(body, T):
            return Order(done=True)
        if leg.stage != "wait":
            if leg.age > 2.5 and not body.airborne:
                leg.set("wait")
            return Order(to=leg.goal(T))
        on = body.on
        k = on[1] if on is not None and on[0] == self.id else self.under(body.pos, self.t(T))
        if k is None:
            return Order(lost=True) if leg.down > 0.5 and leg.age > 0.5 else Order()
        leg.ka = k
        at = leg.start(T)
        if body.airborne:
            return Order(to=at)
        if self.course._steps(leg, body, T):
            leg.set("go")
            return Order(to=leg.goal(T))
        return Order(to=at if flat(at, body.pos) > 0.7 else None, say="riding up")


@sky_machines.register
class Lift(Ferry):
    """A paternoster: a mover on a closed upright loop.  ``floors`` are the
    landings its cabins pass on the way up, ``sill`` the x of the doorways'
    edge: whoever is still standing half out of one when the floor has gone by
    is nudged in."""

    kind = "ministry_lift"
    events = {"ride": "m_ministry_lifts", "shove": "m_ministry_lifts"}
    tests = (("the paternoster carries racers up", ("m_ministry_lifts",)),)
    stay = 0.3

    def footing(self, k: int, t: float) -> bool:
        x, y, z, _ = self.pose(k, t)
        return z > self.s["shaft"] and self.s["floors"][0] - 2.4 < y < self.s["floors"][-1] + 2.4

    def touch(self, body, t: float, dt: float):
        on = body.on
        if not on or on[0] != self.id or body.airborne:
            return None
        x, y, z, _ = self.pose(on[1], t)
        below = max((f for f in self.s["floors"] if f <= y + 0.4), default=None)
        if below is None or y - below < 1.9 or body.pos[0] > self.s["sill"] + 2.1:
            return None
        return {"push": (16.0, 0.0)}


@sky_machines.register
class Plane(Ferry):
    """A paper plane on its way round the light-well: get on at one desk, off
    at the other."""

    kind = "ministry_plane"
    events = {"ride": "m_ministry_planes", "shove": "m_ministry_planes"}
    tests = (("the paper planes carry racers up", ("m_ministry_planes",)),)


@sky_machines.register
class Cradle(Machine):
    """Five balls ``r`` round, hung ``len`` under ``p`` in a row along z; the end
    ones rest ``off`` from the middle and swing out by ``amp``, one in the first
    half of the ``period`` and the other in the second."""

    kind = "ministry_cradle"
    clock = "hammer"
    events = {"clacked": "m_ministry_clacked", "shove": "m_ministry_clacked"}
    tallies = ("m_ministry_past",)
    tests = (("the executive toy swings at racers, or past them", ("m_ministry_clacked", "m_ministry_past")),)

    def setup(self) -> None:
        self.bodies = 2

    def swing(self, k: int, t: float) -> Tuple[float, float]:
        """End ball ``k``'s angle (out is positive), and which way it is going."""
        x = phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))) - 0.5 * k
        if not 0.0 <= x < 0.5:
            return 0.0, 0.0
        return self.s["amp"] * math.sin(2.0 * math.pi * x), 1.0 if x < 0.25 else -1.0

    def pose(self, k: int, t: float):
        x, y, z = self.s["p"]
        side = -1.0 if k == 0 else 1.0
        a, _ = self.swing(k, t)
        return x, y - self.s["len"] * math.cos(a), z + side * (self.s["off"] + self.s["len"] * math.sin(a)), 0.0

    def shapes(self, k: int, t: float):
        r = self.s["r"]
        return ((0.0, 0.0, r * 1.7, r * 1.7, -r * 0.85, r * 0.85),)

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        far = self.s["off"] + self.s["len"] * math.sin(self.s["amp"]) + 6.0
        return [x - 8.0, x + 8.0, y - self.s["len"] - 8.0, y, z - far, z + far]

    def touch(self, body, t: float, dt: float):
        pos, mem, r = body.pos, body.of(self), self.s["r"]
        for k in (0, 1):
            a, way = self.swing(k, t)
            if a < 0.03:
                continue
            x, y, z, _ = self.pose(k, t)
            if abs(pos[0] - x) < r + 0.9 and abs(pos[2] - z) < r + 0.7 and pos[1] < y + r and pos[1] + 5.4 > y - r:
                side = -1.0 if k == 0 else 1.0
                return {"knock": (-0.5, side * way, 28.0, 14.0), "e": "clacked", "n": k}
        near = abs(pos[0] - self.s["p"][0]) < 1.5
        if near and not mem.get("past"):
            mem["past"] = True
            return {"tally": "m_ministry_past"}
        if not near:
            mem["past"] = False
        return None


@sky_machines.register
class Returned(Machine):
    """``zones`` ``[x0, x1, y0, y1, z0, z1]``: whoever comes down in one is back
    at their checkpoint, with ``e`` said over them."""

    kind = "ministry_return"
    clock = "hazard"
    events = {"returned": "m_ministry_returned", "shredded": "m_ministry_shredded"}
    grace = 2.0

    def cycle(self) -> float:
        return 1.0

    def extent(self) -> List[float]:
        z = self.s["zones"]
        return [min(q[0] for q in z) - 1.0, max(q[1] for q in z) + 1.0, min(q[2] for q in z) - 1.0,
                max(q[3] for q in z) + 1.0, min(q[4] for q in z) - 1.0, max(q[5] for q in z) + 1.0]

    def touch(self, body, t: float, dt: float):
        x, y, z = body.pos
        for x0, x1, y0, y1, z0, z1 in self.s["zones"]:
            if x0 <= x <= x1 and y0 <= y <= y1 and z0 <= z <= z1:
                return {"back": True, "e": self.s["e"]}
        return None

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "shredded":
            self.w._event("ss_ministry_shredded", player, player.team)


class Desk(Machine):
    """Something to press E at, for whoever stands on its ``rect`` at its ``y``:
    no oftener than every ``wait`` seconds each."""

    clock = "hazard"
    word = ""
    wait = 0.7

    def cycle(self) -> float:
        return 1.0

    def start(self, moment: float) -> None:
        self.last: Dict[Any, float] = {}

    def at_it(self, pos: Sequence[float], slack: float = 0.0) -> bool:
        x0, x1, z0, z1 = self.s["rect"]
        return x0 - slack <= pos[0] <= x1 + slack and z0 - slack <= pos[2] <= z1 + slack and \
            abs(pos[1] - self.s["y"]) < 4.0 + slack

    def told(self, player, e: str, message: Dict[str, Any], moment: float) -> bool:
        if e != self.word or moment - self.last.get(player.pid, -9.0) < self.wait or not self.at_it(player.pos, 2.5):
            return False
        self.last[player.pid] = moment
        self.pressed(player)
        return True

    def pressed(self, player) -> None:
        """Somebody has."""


@sky_machines.register
class Bell(Desk):
    """RING FOR SERVICE.  The board that has said NOW SERVING 3 since the spring
    says something else, and the queue moves up one."""

    kind = "ministry_bell"
    word = "rang"
    events = {"rang": "m_ministry_rang"}

    def start(self, moment: float) -> None:
        super().start(moment)
        self.rung = 0

    def pressed(self, player) -> None:
        self.rung += 1

    def state(self) -> int:
        return self.rung


@sky_machines.register
class Seal(Desk):
    """The Minister's own stamp, for whoever is standing on the form: it comes
    down where they are and leaves one of its ``words`` behind, each in turn.
    The browsers draw the last ``keep`` of them.  (A bot that is home has a go
    now and then, like anybody.)"""

    kind = "ministry_seal"
    word = "stamped"
    events = {"stamped": "m_ministry_sealed"}
    tests = (("whoever is home stamps the form", ("m_ministry_sealed",)),)

    def start(self, moment: float) -> None:
        super().start(moment)
        self.marks: List[List[float]] = []
        self.used = 0
        self.turn: Dict[Any, float] = {}

    def pressed(self, player) -> None:
        x0, x1, z0, z1 = self.s["rect"]
        x, z = min(x1 - 2.6, max(x0 + 2.6, player.pos[0])), min(z1 - 2.6, max(z0 + 2.6, player.pos[2]))
        self.marks = (self.marks + [[round(x, 1), round(z, 1), round(float(player.yaw), 1), self.used % len(self.s["words"])]]
                      )[-int(self.s["keep"]):]
        self.used += 1

    def state(self) -> List[List[float]]:
        return self.marks

    def tick(self, dt: float, moment: float) -> None:
        for p in self.w.playing():
            if p.brain is None or p.extra.get("ss_done") is None or not self.at_it(p.pos):
                continue
            due = self.turn.setdefault(p.pid, moment + self.w.rng.uniform(1.0, 7.0))
            if moment >= due:
                self.turn[p.pid] = moment + self.w.rng.uniform(8.0, 17.0)
                self.pressed(p)
                self.w._machine_event(p, self, self.word)


@sky_machines.twist
class FiveToFive(sky_machines.Twist):
    """Everybody has seen the clock: the course's clocks run faster (its
    ``twist_rates``), the browsers show the panic, and whoever signs on the
    line before it is put back has been very quick indeed."""

    kind = "deadline"
    tallies = ("m_ministry_deadline",)
    tests = (("it gets to five to five", ("m_ministry_deadline",)),)

    def __init__(self, world):
        super().__init__(world)
        self.signed: set = set()

    def on(self, moment: float) -> None:
        self.w.counts["m_ministry_deadline"] += 1
        self.signed = {p.pid for p in self.w.playing() if p.extra.get("ss_done") is not None}

    def run(self, dt: float, moment: float) -> None:
        for p in self.w.playing():
            if p.extra.get("ss_done") is not None and p.pid not in self.signed:
                self.signed.add(p.pid)
                self.w.badge(p, "ss_ministry_five")
