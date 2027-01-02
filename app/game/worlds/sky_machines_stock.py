"""Sky Sprint's stock machines (see sky_machines.py for how a machine works).

Each class's docstring lists what its spec holds; the helpers in
app/game/maps/events/sky_sprint/common.py write the specs, and static/js/
worlds/sky_machines.js moves and draws the same ones in the browser: keep
the two in step (tools/eventtests.py compares them).

  **mover**     a platform or a beast on a path, that carries you
  **slats**     a floor whose slats rise and fall in turn (a loom's heddles)
  **drawers**   steps that slide in and out of a wall
  **spout**     a jet that throws you up now and then
  **gaze**      eyes that open and shut: whoever moves while they are open is
                blown back
  **walls**     walls that come at you with holes to be standing in line with
  **orbs**      a chain of orbs in mid-air, each flinging you on to the next
  **current**   a stream through the air that carries you along it
  **magnet**    pushes and pulls, changing over on a beat
  **climb**     a strip up a wall you can run up
  **glider**    take hold, fly where you look, let go
  **memory**    a field of tiles: the true ones light in order, then you walk
                it dark and the wrong ones drop
  **stamp**     a block that thumps down on one spot after another
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import sky_machines as sm
from .sky_machines import (GRAVITY, HALF_D, HALF_W, HEIGHT, JUMP, JUMP_SPEED, MIDDLE, RUN, Clocks, Leg, Machine, Order,
                           flat, keyed, landing, phase, register, rising, smooth, turned, wrap)


def along(pts: Sequence[Sequence[float]], cum: Sequence[float], s: float) -> List[float]:
    """The point ``s`` along a line of points (``cum``: how far along each is)."""
    if s <= 0.0:
        return list(pts[0])
    for i in range(1, len(pts)):
        if s <= cum[i]:
            f = (s - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
            p, q = pts[i - 1], pts[i]
            return [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f]
    return list(pts[-1])


def nearest(pts: Sequence[Sequence[float]], cum: Sequence[float], at: Sequence[float]
            ) -> Tuple[float, float, List[float], List[float]]:
    """The nearest point of a line to ``at``: how far off it is, how far along,
    the point and the way the line runs there."""
    best = (1e18, 0.0, [0.0, 0.0, 0.0], [0.0, 0.0, 1.0])
    for i in range(1, len(pts)):
        p, q = pts[i - 1], pts[i]
        d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]]
        size2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
        if size2 < 1e-9:
            continue
        f = ((at[0] - p[0]) * d[0] + (at[1] - p[1]) * d[1] + (at[2] - p[2]) * d[2]) / size2
        f = 0.0 if f < 0.0 else (1.0 if f > 1.0 else f)
        c = [p[0] + d[0] * f, p[1] + d[1] * f, p[2] + d[2] * f]
        off = math.dist(c, at)
        if off < best[0] - 1e-9:
            size = math.sqrt(size2)
            best = (off, cum[i - 1] + (cum[i] - cum[i - 1]) * f, c, [d[0] / size, d[1] / size, d[2] / size])
    return best


def thrown(pos: Sequence[float], to: Sequence[float], seconds: float, g: float, dt: float
           ) -> Tuple[float, float, float]:
    """The velocity that takes feet at ``pos`` to ``to`` in ``seconds`` under
    ``g`` of the usual gravity, stepped ``dt`` at a time."""
    return ((to[0] - pos[0]) / seconds,
            (to[1] - pos[1]) / seconds + 0.5 * GRAVITY * g * (seconds + dt),
            (to[2] - pos[2]) / seconds)


# ================================================================== movers
@register
class Mover(Machine):
    """``pts`` the line its top's middle follows and ``cum`` how far along each
    point is; ``plan`` ``[t0, t1, s0, s1]`` rows through the ``period`` (from
    where to where along the line, and when; the same place twice is a stop);
    ``ease`` 1 to speed up and slow down between stops; ``n`` bodies spread
    over the cycle; ``bob`` up and down by this every ``bobp``; ``turn`` 1 to
    face the way it goes (a closed line); ``body`` its boxes; ``low`` do not
    be on it when its top is under this (a whale about to dive); ``once`` 1 it
    goes one way, and starts again from the beginning; ``bounce`` throws up
    whoever lands on it at this speed."""

    kind = "mover"
    events = {"ride": "m_rides", "bounce": "m_bounces"}
    tests = (("the movers carry racers, or bounce them", ("m_rides", "m_bounces")),)
    stay = 0.35

    def setup(self) -> None:
        s = self.s
        self.bodies = int(s.get("n", 1))
        self.length = float(s["cum"][-1])

    def place(self, k: int, t: float) -> float:
        """How far along its line body ``k`` is."""
        s = self.s
        period = float(s["period"])
        u = (t + float(s.get("ph", 0.0)) + k * period / self.bodies) % period
        for t0, t1, s0, s1 in s["plan"]:
            if u <= t1:
                if s0 == s1:
                    return s0
                f = (u - t0) / (t1 - t0)
                return s0 + (s1 - s0) * (smooth(f) if s.get("ease") else f)
        return s["plan"][-1][3]

    def pose(self, k: int, t: float):
        s = self.s
        at = self.place(k, t)
        x, y, z = along(s["pts"], s["cum"], at)
        yaw = 0.0
        if s.get("turn"):
            a = along(s["pts"], s["cum"], (at - 2.5) % self.length)
            b = along(s["pts"], s["cum"], (at + 2.5) % self.length)
            yaw = math.atan2(b[0] - a[0], b[2] - a[2])
        if s.get("bob"):
            y += self.p("bob") * math.sin(2.0 * math.pi * t / float(s["bobp"]) + k * 1.7)
        return x, y, z, yaw

    def footing(self, k: int, t: float) -> bool:
        s = self.s
        if s.get("once"):
            # not on one that has all but come to its end
            period = float(s["period"])
            if period - (t + float(s.get("ph", 0.0)) + k * period / self.bodies) % period < 1.2:
                return False
        return s.get("low") is None or self.pose(k, t)[1] >= s["low"]


# =========================================================== slats, drawers
@register
class Slats(Machine):
    """``slats`` ``[x, z, w, d, group]`` each, tops at ``y``, ``h`` thick; every
    group goes up and down by ``keys`` (``[phase, offset]``) over ``period``,
    the ``groups`` of them evenly out of step."""

    kind = "slats"
    events = {"ride": "m_slats", "shove": "m_slats"}
    tests = (("racers cross the slats", ("m_slats",)),)
    stay = 0.3

    def setup(self) -> None:
        self.bodies = len(self.s["slats"])

    def offset(self, k: int, t: float) -> float:
        s = self.s
        period = float(s["period"])
        group = s["slats"][k][4]
        return keyed(self.p("keys"), phase(t, period, float(s.get("ph", 0.0)) + group * period / s["groups"]))

    def pose(self, k: int, t: float):
        x, z = self.s["slats"][k][:2]
        return x, self.s["y"] + self.offset(k, t), z, 0.0

    def shapes(self, k: int, t: float):
        _, _, w, d, _ = self.s["slats"][k]
        return ((0.0, 0.0, w, d, -self.s["h"], 0.0),)

    def footing(self, k: int, t: float) -> bool:
        return abs(self.offset(k, t)) < 1.6


@register
class Drawers(Machine):
    """``drawers`` ``[x, y, z, w, d, phase]`` each: the middle of its top when
    it is out; they slide ``reach`` back along ``-dir`` by ``keys`` (0 in, 1
    out) over ``period``, ``h`` deep."""

    kind = "drawers"
    events = {"ride": "m_drawers", "shove": "m_drawers"}
    tests = (("racers climb the drawers", ("m_drawers",)),)
    stay = 0.5

    def setup(self) -> None:
        self.bodies = len(self.s["drawers"])

    def out(self, k: int, t: float) -> float:
        s = self.s
        return keyed(self.p("keys"), phase(t, float(s["period"]), float(s.get("ph", 0.0)) + s["drawers"][k][5]))

    def pose(self, k: int, t: float):
        s = self.s
        x, y, z = s["drawers"][k][:3]
        back = (1.0 - self.out(k, t)) * s["reach"]
        return x - s["dir"][0] * back, y, z - s["dir"][1] * back, 0.0

    def shapes(self, k: int, t: float):
        w, d = self.s["drawers"][k][3:5]
        return ((0.0, 0.0, w, d, -self.s["h"], 0.0),)

    def footing(self, k: int, t: float) -> bool:
        return self.out(k, t) > 0.8


# ================================================================== spouts
@register
class Spout(Machine):
    """A jet standing on ``p`` (or, ``on`` ``[machine, body, ox, oy, oz]``, on a
    mover's back: it then runs on that one's clock), ``r`` round, blowing for
    the first ``on_for`` of every ``period``: whoever is in it is thrown up to
    ``rise`` over its foot and held there while it blows."""

    kind = "spout"
    clock = "beat"
    events = {"spout": "m_spouts"}
    tests = (("the spouts throw racers up", ("m_spouts",)),)

    def setup(self) -> None:
        self.host: Optional[Machine] = None

    def link(self) -> None:
        on = self.s.get("on")
        if on:
            self.host = self.course.by_id[on[0]]
            self.clock = self.host.clock

    def cycle(self) -> float:
        period = float(self.s["period"])
        return max(period, self.host.cycle()) if self.host is not None else period

    def foot(self, t: float) -> List[float]:
        if self.host is None:
            return self.s["p"]
        _, k, ox, oy, oz = self.s["on"]
        x, y, z, yaw = self.host.pose(k, t)
        ox, oz = turned(ox, oz, yaw)
        return [x + ox, y + oy, z + oz]

    def blowing(self, t: float) -> float:
        """How far through its blow it is (0 to 1), or -1 while it is quiet."""
        x = phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))) / self.p("on_for")
        return x if x < 1.0 else -1.0

    def extent(self) -> List[float]:
        r, up = self.s["r"] + 3.0, self.s["rise"] + 4.0
        if self.host is None:
            x, y, z = self.s["p"]
            return [x - r, x + r, y - 3.0, y + up, z - r, z + r]
        b = self.host.extent()
        return [b[0] - r, b[1] + r, b[2] - 3.0, b[3] + up, b[4] - r, b[5] + r]

    def touch(self, body, t: float, dt: float):
        x, y, z = self.foot(t)
        pos, mem = body.pos, body.of(self)
        if self.blowing(t) < 0.0:
            mem["up"] = False
            return None
        rise = self.p("rise")
        if math.hypot(pos[0] - x, pos[2] - z) > self.s["r"] or not y - 1.0 < pos[1] < y + rise + 1.0:
            return None
        fx: Dict[str, Any] = {"vy": min(rising(y + rise - pos[1]), 60.0), "g": 0.0}
        if not mem.get("up"):
            mem["up"] = True
            fx["e"] = "spout"
        return fx

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Stand in it; once it has thrown the bot up past the ledge, off onto
        that -- if that is near enough by now to come down on (a spout on a
        whale's back blows wherever the whale is)."""
        if self.host is not None and leg.ka is not None and leg.ka != self.s["on"][1]:
            return None                          # (the one on another's back)
        foot, b = self.foot(self.t(T)), leg.goal(T)
        if leg.home(body, T):
            return Order(done=True)
        if leg.stage == "wait":
            if not body.airborne and flat(leg.start(T), body.pos) > 14.0:
                return Order(lost=True)
            if body.airborne and body.pos[1] > b[1] + 0.6:
                blow = max(0.0, 1.0 - max(0.0, self.blowing(self.t(T)))) if self.blowing(self.t(T)) >= 0.0 else 0.0
                left = blow * self.p("on_for") * float(self.s["period"]) / T.rate(self.clock)
                aloft = min(left, 0.6) + landing(body.pos[1], min(body.vy, 0.0), b[1])
                if flat(b, body.pos) < RUN * aloft * 0.85 + 1.0:
                    leg.set("over")
            elif not body.airborne and flat(foot, body.pos) < 0.7:
                return Order(say="standing on the spout")
            return Order(to=foot, say="standing on the spout")
        if not body.airborne and leg.down > 0.2 and body.pos[1] < b[1] - 2.0:
            leg.set("wait")
        return Order(to=b, say="up and over")


# ==================================================================== gaze
@register
class Gaze(Machine):
    """Eyes over ``rect`` (between ``y0`` and ``y1``) that are shut for the
    first ``shut`` of every ``period``, flutter for ``wake`` of it (the
    warning) and then stare: whoever is moving there more than ``grace_for``
    seconds into the stare is blown back to ``back`` (their checkpoint if there
    is none).  ``covers`` are rects they cannot see into.

    With a ``sweep`` ``[half, yaw0, yaw1]`` the eyes never shut: the head turns
    from one yaw to the other and back once a ``period``, and sees ``half`` a
    radian either side of the way it faces."""

    kind = "gaze"
    clock = "beat"
    events = {"gazed": "m_gazed"}
    tallies = ("m_frozen",)
    tests = (("the gaze catches racers, or finds them standing still", ("m_gazed", "m_frozen")),)

    def facing(self, t: float) -> float:
        """The way a sweeping head is turned."""
        _, a, b = self.p("sweep")
        return a + (b - a) * (0.5 - 0.5 * math.cos(2.0 * math.pi * phase(t, float(self.s["period"]),
                                                                          float(self.s.get("ph", 0.0)))))

    def watches(self, pos: Sequence[float], t: float) -> bool:
        """Do its eyes, open, rest on this spot at ``t``?"""
        if not self.sees(pos):
            return False
        if not self.s.get("sweep"):
            return self.staring(t) >= 0.0
        eye = self.s["eyes"][0]
        return abs(wrap(math.atan2(pos[0] - eye[0], pos[2] - eye[2]) - self.facing(t))) < self.p("sweep")[0]

    def watched(self, pos: Sequence[float], T: Clocks, seconds: float) -> bool:
        """... or will they before ``seconds`` are out?"""
        if not self.sees(pos):
            return False
        t, rate = self.t(T), T.rate(self.clock)
        for j in range(int(seconds / 0.05) + 1):
            if self.watches(pos, t + j * 0.05 * rate):
                return True
        return False

    def lid(self, t: float) -> float:
        """How far open the eyes are, 0 to 1."""
        if self.s.get("sweep"):
            return 1.0
        x = phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)))
        shut, wake = self.p("shut"), self.p("wake")
        if x < shut:
            return 0.0 if x > 0.04 else 1.0 - x / 0.04
        if x < shut + wake:
            f = (x - shut) / wake
            return 0.35 * f + 0.15 * math.sin(f * 9.0 * math.pi) ** 2 * f
        return min(1.0, 0.35 + (x - shut - wake) / 0.02)

    def staring(self, t: float) -> float:
        """Seconds the eyes have been open for, or -1."""
        period = float(self.s["period"])
        x = phase(t, period, float(self.s.get("ph", 0.0))) - self.p("shut") - self.p("wake")
        return x * period if x >= 0.0 else -1.0

    def sees(self, pos: Sequence[float]) -> bool:
        s = self.s
        x0, x1, z0, z1 = s["rect"]
        if not (x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and s["y0"] <= pos[1] <= s["y1"]):
            return False
        return not any(c[0] <= pos[0] <= c[1] and c[2] <= pos[2] <= c[3] for c in s.get("covers") or ())

    def touch(self, body, t: float, dt: float):
        mem = body.of(self)
        if not self.watches(body.pos, t):
            mem["for"], mem["frozen"] = 0.0, False
            return None
        mem["for"] = mem.get("for", 0.0) + dt
        if mem["for"] <= self.p("grace_for", 0.45):
            return None
        if body.speed > 2.0 or (body.airborne and body.vy > 4.0):
            mem["for"] = 0.0
            return {"back": self.s.get("back") or True, "e": "gazed"}
        if not mem.get("frozen"):
            mem["frozen"] = True
            return {"tally": "m_frozen"}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        if leg.how == JUMP:
            # nobody stops in mid-air: the whole flight unseen
            return not any(self.watches(pos, self.t(T.ahead(tau))) for tau, pos, _ in leg.way(body, T, RUN))
        return not self.watched(body.pos, T, 0.35)

    def steer(self, leg: Leg, body, T: Clocks, order: Order) -> Order:
        """Stock still while they stare, and not a step into their sight -- a
        clumsy bot now and then a moment too late."""
        if leg.stage != "go" or order.to is None:
            return order
        away = max(flat(order.to, body.pos), 1e-6)
        step = min(2.4, away) / away
        ahead = [body.pos[0] + (order.to[0] - body.pos[0]) * step, body.pos[1],
                 body.pos[2] + (order.to[2] - body.pos[2]) * step]
        if not self.watched(body.pos, T, 0.15) and not self.watched(ahead, T, 0.15):
            if body.chance() < (1.0 - body.skill) * 0.03:
                leg.memo["late"] = (1.0 - body.skill) * 0.5
            return order
        late = leg.memo.get("late", 0.0)
        if late and body.of(self).get("for", 0.0) < late + self.p("grace_for", 0.45) * 0.4:
            return order
        return Order(say="frozen under its gaze")


# =================================================================== walls
@register
class Walls(Machine):
    """Walls that set off from ``a`` (the middle of a wall's foot) every
    ``period`` and reach ``b`` ``travel`` later, straight along x or z, ``th``
    thick.  Each has the next of the ``cuts``: ``holes`` ``[u0, u1, v0, v1]``
    (``u`` across, measured along the other axis from the wall's middle; ``v``
    up from its foot) and ``bricks``, the same way, what is left."""

    kind = "walls"
    clock = "laser"
    events = {"shove": "m_shoved"}
    tallies = ("m_through",)
    tests = (("the walls push racers off, or racers slip through their holes", ("m_shoved", "m_through")),)

    def setup(self) -> None:
        s = self.s
        a, b = s["a"], s["b"]
        self.ax = 0 if abs(b[0] - a[0]) >= abs(b[2] - a[2]) else 2
        self.ac = 2 - self.ax
        self.way = 1.0 if b[self.ax] > a[self.ax] else -1.0
        self.pace = abs(b[self.ax] - a[self.ax]) / s["travel"]
        self.bodies = int(math.ceil(s["travel"] / s["period"])) + 1
        self.half = s["th"] / 2.0 + (HALF_W if self.ax == 0 else HALF_D)     # to a body's middle, touching
        self.side = HALF_D if self.ax == 0 else HALF_W

    def cycle(self) -> float:
        return float(self.s["period"]) * max(len(self.s["cuts"]), self.bodies)

    def wave(self, k: int, t: float) -> Tuple[int, float]:
        """Which wall body ``k`` is now, and how long ago it set off."""
        period = float(self.s["period"])
        u = t + float(self.s.get("ph", 0.0))
        now = int(math.floor(u / period))
        j = now - (now - k) % self.bodies
        return j, u - j * period

    def pose(self, k: int, t: float):
        s = self.s
        _, age = self.wave(k, t)
        if age > s["travel"]:
            return None
        f = age / s["travel"]
        a, b = s["a"], s["b"]
        return a[0] + (b[0] - a[0]) * f, a[1], a[2] + (b[2] - a[2]) * f, 0.0

    def cut(self, k: int, t: float) -> Dict[str, Any]:
        cuts = self.s["cuts"]
        return cuts[self.wave(k, t)[0] % len(cuts)]

    def shapes(self, k: int, t: float):
        th = self.s["th"]
        if self.ax == 0:
            return [(0.0, (u0 + u1) / 2.0, th, u1 - u0, v0, v1) for u0, u1, v0, v1 in self.cut(k, t)["bricks"]]
        return [((u0 + u1) / 2.0, 0.0, u1 - u0, th, v0, v1) for u0, u1, v0, v1 in self.cut(k, t)["bricks"]]

    def touch(self, body, t: float, dt: float):
        # (its solid does the pushing: this only counts whoever slips through)
        mem = body.of(self)
        inside = None
        for k in range(self.bodies):
            at = self.pose(k, t)
            if at is not None and abs(at[self.ax] - body.pos[self.ax]) < self.half * 0.5 and \
                    -1.0 < body.pos[1] - at[1] < 12.0 and \
                    abs(at[self.ac] - body.pos[self.ac]) < self.s["w"] / 2.0:
                inside = self.wave(k, t)[0]
        if inside is not None and mem.get("in") != inside:
            mem["in"] = inside
            return {"tally": "m_through"}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        # walking in, it lines itself up as it goes; a jump into the lane has
        # to come down clear of them all
        return leg.how != JUMP or leg.rehearse(body, T, self, linger=0.5)

    def steer(self, leg: Leg, body, T: Clocks, order: Order) -> Order:
        """In line with a hole of the next wall first, forward second."""
        if leg.stage != "go" or order.to is None or body.airborne:
            return order
        ax, ac, pos, t = self.ax, self.ac, body.pos, self.t(T)
        goal = leg.goal(T)
        go = 1.0 if goal[ax] > pos[ax] else -1.0
        rate = T.rate(self.clock)
        closing = -self.way * go * self.pace * rate      # how fast a wall ahead comes on
        best, gap = None, 26.0
        for k in range(self.bodies):
            at = self.pose(k, t)
            if at is None:
                continue
            d = (at[ax] - pos[ax]) * go
            if -(self.half + 0.1) < d < gap:
                best, gap = k, d
        # about to walk over the line they set off from: not under one's nose
        line = (self.s["a"][ax] - pos[ax]) * go
        period = float(self.s["period"])
        due = (period - (t + float(self.s.get("ph", 0.0))) % period) / rate
        if -self.half < line < gap and due < (line + self.half + 0.6) / RUN + 0.05:
            if line > self.half + 0.3:
                return self._to(pos, 0.0 if line < self.half + 1.4 else go * 1.0, 0.0, goal, "letting a wall set off")
            return order
        if best is None:
            return order
        across = pos[ac] - self.pose(best, t)[ac]
        cut = self.cut(best, t)
        lane, hop = self._lane(cut["holes"], across)
        if lane is None:
            return order
        wave = self.wave(best, t)[0]
        slips = leg.memo.setdefault("slips", {})
        if wave not in slips:
            slips[wave] = body.chance() < (1.0 - body.skill) * 0.12
        if slips[wave]:
            lane += 2.4 if across < lane else -2.4
        off = lane - across
        if abs(off) > 0.12:
            room = gap - self.half - 6.0
            return self._to(pos, go * min(4.0, room) if room > 0.5 else 0.0, off, goal, "lining up with the hole")
        if hop:
            contact = (gap - self.half) / max(1.0, RUN + closing)
            rise = (JUMP_SPEED - math.sqrt(max(0.0, JUMP_SPEED ** 2 - 2.0 * GRAVITY * (hop + 0.5)))) / GRAVITY
            if 0.0 < contact <= rise + 0.08:
                order = self._to(pos, go * 8.0, 0.0, goal, "jumping through the hole")
                order.jump = True
                return order
        return self._to(pos, go * 6.0, off, goal, "through the hole")

    def _to(self, pos, ahead: float, off: float, goal, say: str) -> Order:
        to = [pos[0], goal[1], pos[2]]
        to[self.ax] += ahead
        to[self.ac] += off
        return Order(to=to if abs(ahead) + abs(off) > 0.05 else None, say=say)

    def _lane(self, holes, across: float) -> Tuple[Optional[float], float]:
        """The nearest way through a wall: where to stand across it, and how
        high its sill is (0: walk through)."""
        best, best_off, sill = None, 1e9, 0.0
        for u0, u1, v0, v1 in holes:
            lo, hi = u0 + self.side + 0.12, u1 - self.side - 0.12
            if lo > hi or v1 < v0 + HEIGHT + 0.1 or v0 > 6.5:
                continue
            u = min(hi, max(lo, across))
            off = abs(u - across) + (3.0 if v0 > 0.3 else 0.0)
            if off < best_off:
                best, best_off, sill = u, off, v0 if v0 > 0.3 else 0.0
        return best, sill


# ==================================================================== orbs
@register
class Orbs(Machine):
    """``pts`` the middles of a chain of orbs, ``r`` round; ``hops`` ``[seconds,
    gravity]`` for the flight from each to the next, the last one's to ``land``
    (a racer's feet).  Gravity 0 floats you across in a straight line;
    ``haste`` flies them all that much faster.

    With ``hold`` ``[period, on, step]`` they are magnets: each is blue for the
    first ``on`` of every ``period`` (the next one ``step`` of it later) and
    then red.  A blue one catches you and holds you to it until it turns, and
    then throws you on; a red one lets you fall."""

    kind = "orbs"
    clock = "hazard"
    events = {"orb": "m_orbs", "grab": "m_grabs"}
    tests = (("the orbs fling racers on", ("m_orbs",)),)

    def cycle(self) -> float:
        hold = self.s.get("hold")
        return float(hold[0]) if hold else 1.0

    def blue(self, i: int, t: float) -> bool:
        """Is orb ``i`` one that catches just now (any is, that does not hold)?"""
        hold = self.s.get("hold")
        return not hold or phase(t, hold[0], float(self.s.get("ph", 0.0)) - i * hold[2] * hold[0]) < hold[1]

    def flight(self, i: int) -> float:
        return self.s["hops"][i][0] / self.p("haste", 1.0)

    def extent(self) -> List[float]:
        pts = self.s["pts"] + [self.s["land"]]
        r = self.s["r"] + 4.0
        return [min(p[0] for p in pts) - r, max(p[0] for p in pts) + r, min(p[1] for p in pts) - r - 6.0,
                max(p[1] for p in pts) + r + 4.0, min(p[2] for p in pts) - r, max(p[2] for p in pts) + r]

    def touches(self, i: int, pos: Sequence[float]) -> bool:
        p, r = self.s["pts"][i], self.s["r"]
        return math.hypot(pos[0] - p[0], pos[2] - p[2]) < r + 1.0 and abs(pos[1] + MIDDLE - p[1]) < r + 2.4

    def after(self, i: int) -> List[float]:
        """Where a racer's feet are headed from orb ``i``."""
        pts = self.s["pts"]
        if i + 1 < len(pts):
            q = pts[i + 1]
            return [q[0], q[1] - MIDDLE, q[2]]
        return self.s["land"]

    def touch(self, body, t: float, dt: float):
        mem = body.of(self)
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        held = mem.get("held")
        if held is not None:
            if self.blue(held, t):
                p, pos = self.s["pts"][held], body.pos
                pull = [sm.clamp((p[0] - pos[0]) * 8.0, -26.0, 26.0),
                        sm.clamp((p[1] - MIDDLE - pos[1]) * 8.0, -26.0, 26.0),
                        sm.clamp((p[2] - pos[2]) * 8.0, -26.0, 26.0)]
                return {"push": (pull[0], pull[2]), "vy": pull[1], "g": 0.0, "legs": 0.0}
            mem["held"] = None
            return self.throw(body, held, dt)
        for i in range(len(self.s["pts"])):
            if (i == mem.get("last") and mem["cool"] > 0.0) or not self.touches(i, body.pos):
                continue
            if not self.s.get("hold"):
                return self.throw(body, i, dt)
            if self.blue(i, t):
                mem["held"] = mem["last"] = i
                return {"push": (0.0, 0.0), "vy": 0.0, "g": 0.0, "legs": 0.0, "e": "grab", "n": i}
        return None

    def throw(self, body, i: int, dt: float) -> Dict[str, Any]:
        mem, seconds, g = body.of(self), self.flight(i), self.s["hops"][i][1]
        vx, vy, vz = thrown(body.pos, self.after(i), seconds, g, dt)
        mem["last"], mem["cool"] = i, 0.9
        return {"fling": (vx, vy, vz, seconds + 0.3), "g": g, "e": "orb", "n": i}

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if leg.home(body, T):
            return Order(done=True)
        mem, pts, at = body.of(self), self.s["pts"], leg.start(T)
        if leg.stage == "wait":
            if body.airborne:
                return Order(to=at)
            off = flat(at, body.pos)
            if off > 9.0 or abs(at[1] - body.pos[1]) > 4.0:
                return Order(lost=True)
            if off > 0.9:
                return Order(to=at)
            if not all(m.clear(leg, body, T) for m in leg.machines if m is not self) or \
                    not (self.blue(0, self.t(T.ahead(0.2))) and self.blue(0, self.t(T.ahead(1.0)))):
                return Order(say="watching the orbs")
            leg.set("fly")
            mem.pop("last", None)
            mem["cool"] = 0.0
            leg.memo["aim"] = (1.0 - body.skill) * 3.0 if body.chance() < (1.0 - body.skill) * 0.2 else 0.0
            return Order(to=[pts[0][0], body.pos[1], pts[0][2]], jump=True, say="leaping for the orbs")
        if leg.back_to_wait(body, T):
            return Order(to=at)
        if not body.airborne and leg.age > leg.limit:
            return Order(lost=True)
        last = mem.get("last", -1)
        to = self.after(last) if last >= 0 else pts[0]
        if mem.get("held") is not None:
            leg.down = 0.0
            return Order(to=[to[0], body.pos[1], to[2]], say="held by the magnet")
        # (a clumsy leap: wide of the first one)
        wide = leg.memo.get("aim", 0.0) if last < 0 else 0.0
        return Order(to=[to[0] + wide, body.pos[1], to[2] + wide] if last < len(pts) - 1 or not body.airborne else to,
                     say="flying from orb to orb")


# ================================================================= current
@register
class Current(Machine):
    """A stream along ``pts`` (``cum``), ``r`` round: it carries whoever is in
    it at ``v``, drawing them to its middle, and at its end throws them to
    ``land`` in ``out`` seconds.  With a ``period`` it only runs for the first
    ``on_for`` of it."""

    kind = "current"
    clock = "beat"
    events = {"swept": "m_streams"}
    tests = (("the currents carry racers", ("m_streams",)),)

    def cycle(self) -> float:
        return float(self.s.get("period") or 4.0)

    def running(self, t: float) -> bool:
        period = self.s.get("period")
        return not period or phase(t, float(period), float(self.s.get("ph", 0.0))) < self.p("on_for", 1.0)

    def extent(self) -> List[float]:
        pts = self.s["pts"] + [self.s["land"]]
        r = self.s["r"] + 3.0
        return [min(p[0] for p in pts) - r, max(p[0] for p in pts) + r, min(p[1] for p in pts) - r - 4.0,
                max(p[1] for p in pts) + r + 1.0, min(p[2] for p in pts) - r, max(p[2] for p in pts) + r]

    def touch(self, body, t: float, dt: float):
        s, mem, pos = self.s, body.of(self), body.pos
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        if mem["cool"] > 0.0 or not self.running(t):
            mem["in"] = False
            return None
        mid = [pos[0], pos[1] + MIDDLE, pos[2]]
        off, at, c, d = nearest(s["pts"], s["cum"], mid)
        if off > s["r"] + (0.8 if mem.get("in") else 0.0):
            mem["in"] = False
            return None
        v = self.p("v")
        if at > s["cum"][-1] - max(1.0, v * dt):
            mem["in"], mem["cool"] = False, 1.0
            vx, vy, vz = thrown(pos, s["land"], s["out"], 1.0, dt)
            return {"fling": (vx, vy, vz, s["out"] + 0.3)}
        pull = [(c[i] - mid[i]) * 3.0 for i in range(3)]
        size = math.sqrt(pull[0] ** 2 + pull[1] ** 2 + pull[2] ** 2)
        if size > 10.0:
            pull = [q * 10.0 / size for q in pull]
        fx: Dict[str, Any] = {"push": (d[0] * v + pull[0], d[2] * v + pull[2]), "vy": d[1] * v + pull[1], "g": 0.0,
                              "legs": 0.35}
        if not mem.get("in"):
            mem["in"] = True
            fx["e"] = "swept"
        return fx

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if leg.home(body, T):
            return Order(done=True)
        s, at = self.s, leg.start(T)
        first = s["pts"][0]
        if leg.stage == "wait":
            if body.airborne and not body.of(self).get("in"):
                return Order(to=at)
            off = flat(at, body.pos)
            if not body.airborne and (off > 9.0 or abs(at[1] - body.pos[1]) > 4.0):
                return Order(lost=True)
            if not body.airborne and off > 0.9:
                return Order(to=at)
            if s.get("period"):
                need = (s["cum"][-1] / self.p("v") + 1.0) * T.rate(self.clock)
                x = phase(self.t(T), float(s["period"]), float(s.get("ph", 0.0)))
                if (self.p("on_for", 1.0) - x) * s["period"] < need:
                    return Order(say="waiting for the current")
            leg.set("swim")
            return Order(to=[first[0], body.pos[1], first[2]], jump=leg.how == JUMP, say="into the current")
        if leg.back_to_wait(body, T):
            return Order(to=at)
        if not body.airborne and leg.age > leg.limit:
            return Order(lost=True)
        mem = body.of(self)
        if mem.get("in"):
            leg.memo["in"] = True
            _, along_, _, _ = nearest(s["pts"], s["cum"], [body.pos[0], body.pos[1] + MIDDLE, body.pos[2]])
            to = along(s["pts"], s["cum"], along_ + 4.0)
            return Order(to=[to[0], body.pos[1], to[2]], say="riding the current")
        if leg.memo.get("in"):
            return Order(to=leg.goal(T), say="out of the current")
        return Order(to=[first[0], body.pos[1], first[2]], say="into the current")


# ================================================================= magnets
@register
class Magnet(Machine):
    """A magnet at ``p`` that reaches ``r``, or a plate over ``rect`` working
    along ``dir``: it pushes (red, 1) or pulls (blue, -1) at up to ``f``, by
    ``beats`` ``[until, pole]`` over ``period`` (0 is off).  ``y0`` and ``y1``
    bound it; ``g`` is the gravity in it while it pulls."""

    kind = "magnet"
    clock = "beat"
    events = {"pull": "m_magnets"}
    tests = (("the magnets push and pull racers", ("m_magnets",)),)

    def pole(self, t: float) -> int:
        x = phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)))
        for until, pole in self.p("beats"):
            if x < until:
                return pole
        return self.p("beats")[-1][1]

    def extent(self) -> List[float]:
        s = self.s
        if s.get("rect"):
            x0, x1, z0, z1 = s["rect"]
            return [x0, x1, s["y0"] - 1.0, s["y1"] + 1.0, z0, z1]
        x, _, z = s["p"]
        return [x - s["r"], x + s["r"], s["y0"] - 1.0, s["y1"] + 1.0, z - s["r"], z + s["r"]]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        pole = self.pole(t)
        if not pole or not s["y0"] <= pos[1] <= s["y1"]:
            return None
        f = self.p("f") * pole
        if s.get("rect"):
            x0, x1, z0, z1 = s["rect"]
            if not (x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1):
                return None
            push = (s["dir"][0] * f, s["dir"][1] * f)
        else:
            dx, dz = pos[0] - s["p"][0], pos[2] - s["p"][2]
            d = math.hypot(dx, dz)
            if d > s["r"] or (d < 0.8 and pole < 0) or d < 1e-6:
                return None
            f *= 1.0 - 0.6 * d / s["r"]
            push = (dx / d * f, dz / d * f)
        fx: Dict[str, Any] = {"push": push}
        if pole < 0 and s.get("g") is not None:
            fx["g"] = s["g"]
        if mem.get("pole") != pole:
            mem["pole"] = pole
            fx["e"], fx["n"] = "pull", pole
        return fx


# =================================================================== climb
@register
class Climb(Machine):
    """A strip up a wall: ``p`` the middle of its foot on the wall's face,
    ``n`` the way the wall faces (x, z), ``w`` wide, from ``p``'s height up to
    ``y1``.  Run into it and you run up it at ``v``; stand off and you slide
    down.  With a ``period`` it only holds for the first ``on_for`` of it."""

    kind = "climb"
    clock = "beat"
    events = {"climb": "m_climbs"}
    tests = (("racers run up the strips", ("m_climbs",)),)

    def setup(self) -> None:
        self.half = HALF_W if abs(self.s["n"][0]) > 0.5 else HALF_D

    def cycle(self) -> float:
        return float(self.s.get("period") or 4.0)

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        r = self.s["w"] / 2.0 + 3.0
        return [x - r, x + r, y - 2.0, self.s["y1"] + 2.0, z - r, z + r]

    def holds(self, t: float) -> bool:
        period = self.s.get("period")
        return not period or phase(t, float(period), float(self.s.get("ph", 0.0))) < self.p("on_for", 1.0)

    def on_it(self, pos: Sequence[float]) -> bool:
        s = self.s
        nx, nz = s["n"]
        dx, dz = pos[0] - s["p"][0], pos[2] - s["p"][2]
        gap = dx * nx + dz * nz - self.half
        return -0.4 <= gap <= 0.5 and abs(dx * nz - dz * nx) <= s["w"] / 2.0 and \
            s["p"][1] - 1.0 <= pos[1] < s["y1"] + 0.25

    def touch(self, body, t: float, dt: float):
        mem = body.of(self)
        if not self.on_it(body.pos) or not self.holds(t):
            mem["on"] = False
            return None
        pressing = -(body.wish[0] * self.s["n"][0] + body.wish[1] * self.s["n"][1])
        if pressing > 0.35:
            fx: Dict[str, Any] = {"vy": self.p("v"), "g": 0.0}
            if not mem.get("on"):
                mem["on"] = True
                fx["e"] = "climb"
            return fx
        if mem.get("on") and body.airborne and body.vy < 0.0:
            return {"vy": -5.0, "g": 0.0}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        period = self.s.get("period")
        if not period:
            return True
        up = (self.s["y1"] - self.s["p"][1]) / self.p("v")
        need = (up + flat(self.s["p"], body.pos) / RUN + 0.4) * T.rate(self.clock)
        x = phase(self.t(T), float(period), float(self.s.get("ph", 0.0)))
        return (self.p("on_for", 1.0) - x) * period > need


# ================================================================= gliders
@register
class Glider(Machine):
    """A rack of gliders at ``p``: step into its ``rect`` (at height ``y``) and
    you have hold of one.  It lifts you off, then flies where you look at
    ``v``, turning at most ``turn`` radians a second and sinking ``sink`` a
    second (faster nose down, slower nose up), until you land, hit something,
    jump off or have had ``last`` seconds of it.  ``land`` is what a bot makes
    for; ``lifts`` ``[x, z, r, up]`` are thermals."""

    kind = "glider"
    clock = "hazard"
    events = {"glide": "m_glides"}
    tests = (("racers fly the gliders", ("m_glides",)),)
    grace = 30.0

    def cycle(self) -> float:
        return 4.0

    def extent(self) -> List[float]:
        x0, x1, z0, z1 = self.s["rect"]
        y = self.s["y"]
        return [x0 - 1.0, x1 + 1.0, y - 2.0, y + 8.0, z0 - 1.0, z1 + 1.0]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        held = mem.get("held")
        if held is None:
            mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
            x0, x1, z0, z1 = s["rect"]
            if mem["cool"] > 0.0 or not (x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and -1.0 < pos[1] - s["y"] < 6.0):
                return None
            mem["held"], mem["yaw"] = 0.0, s["yaw"]
            return {"push": (0.0, 0.0), "vy": 12.0, "g": 0.0, "legs": 0.0, "e": "glide"}
        held += dt
        mem["held"] = held
        v = self.p("v")
        yaw = mem["yaw"] = wrap(mem["yaw"] + sm.clamp(wrap(body.look - mem["yaw"]), -s["turn"] * dt, s["turn"] * dt))
        # stopped dead against something: it folds up
        was = mem.get("at")
        hit = was is not None and held > 0.7 and math.hypot(pos[0] - was[0], pos[2] - was[1]) < v * dt * 0.3
        mem["at"] = (pos[0], pos[2])
        mem["hits"] = mem.get("hits", 0.0) + dt if hit else 0.0
        if (held > 0.7 and not body.airborne) or body.letgo or held > s["last"] or mem["hits"] > 0.09:
            mem["held"], mem["cool"], mem["at"] = None, 1.6, None
            if not body.airborne:
                return None
            return {"fling": (math.sin(yaw) * v * 0.5, 9.0 if body.letgo else 2.0, math.cos(yaw) * v * 0.5, 0.5),
                    "legs": 1.0}
        down, up = max(0.0, -body.pitch), max(0.0, body.pitch)
        sink = self.p("sink")
        vy = -sink - 20.0 * min(down, 1.0) + min(sink * 0.55, 9.0 * up)
        for x, z, r, lift in s.get("lifts") or ():
            if math.hypot(pos[0] - x, pos[2] - z) < r:
                vy = lift
        if held < 0.55:
            vy = 12.0 * (1.0 - held / 0.55) + 2.0
        speed = v * (1.0 + 0.25 * min(down, 1.0) - 0.2 * min(up, 1.0))
        mem["v"] = speed
        return {"push": (math.sin(yaw) * speed, math.cos(yaw) * speed), "vy": vy, "g": 0.0, "legs": 0.0}

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if leg.home(body, T, 7.0):
            return Order(done=True)
        s, mem = self.s, body.of(self)
        rect, at = s["rect"], leg.start(T)
        if mem.get("held") is not None:
            leg.memo["flown"] = True
            land = s["land"]
            away = max(1.0, flat(land, body.pos))
            look = math.atan2(land[0] - body.pos[0], land[2] - body.pos[2])
            need = (body.pos[1] - land[1] - 0.4) / (away / s["v"])     # how fast to sink to touch down there
            sink = s["sink"]
            pitch = -min(1.0, (need - sink) / 20.0) if need > sink else min(0.6, (sink - need) / 9.0)
            wobble = (1.0 - body.skill) * 0.25 * math.sin(T.hazard * 1.3 + leg.i)
            return Order(look=look + wobble, pitch=pitch, letgo=away < 1.5 and body.pos[1] - land[1] < 6.0,
                         say="gliding")
        if leg.memo.get("flown"):
            if not body.airborne and leg.down > 0.3 and flat(leg.goal(T), body.pos) > 16.0:
                return Order(lost=True)
            return Order(to=leg.goal(T), say="coming in to land")
        if not body.airborne and flat(at, body.pos) > 14.0:
            return Order(lost=True)
        return Order(to=[(rect[0] + rect[1]) / 2.0, body.pos[1], (rect[2] + rect[3]) / 2.0], say="taking a glider")

    def snapshot(self):
        w = self.w
        if w is None:
            return None
        out = [p.pid for p in w.playing() if p.extra.get("ss_glide", (0, 0.0))[0] == self.id
               and p.extra["ss_glide"][1] > self.course.T.hazard]
        return out or None

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "glide":
            player.extra["ss_glide"] = (self.id, self.course.T.hazard + self.s["last"])
            player.extra["launch_until"] = moment + self.s["last"] + 2.0

    def told(self, player, e: str, message: Dict[str, Any], moment: float) -> bool:
        if e == "down":
            player.extra.pop("ss_glide", None)
            return False
        return True

    def tick(self, dt: float, moment: float) -> None:
        for p in self.w.playing():
            flying = p.extra.get("ss_glide")
            if flying and flying[0] == self.id and p.brain is not None and \
                    self.w._body(p).of(self).get("held") is None:
                p.extra.pop("ss_glide", None)


# ================================================================== memory
@register
class Memory(Machine):
    """A field of switchable ``tiles`` ``[key, x, z, w, d]`` with tops at ``y``.
    One of the ``paths`` (lists of tile numbers) is the true one for the round.
    Every ``period`` its tiles light in turn, ``step`` apart; the rest of the
    time it is dark.  Step on a tile that is not on it and, a moment later, it
    drops for ``back`` seconds."""

    kind = "memory"
    clock = "beat"
    events = {"creak": "m_wrong"}
    tallies = ("m_true",)
    tests = (("racers walk the hidden path, or fall through the wrong tiles", ("m_true", "m_wrong")),)
    grace = 4.0

    def setup(self) -> None:
        self.path = 0
        self.gone: Dict[int, float] = {}
        self.going: Dict[int, float] = {}
        self.variants = len(self.s["paths"])

    def choose(self, variant: int) -> None:
        self.path = variant % self.variants

    def true(self) -> List[int]:
        return self.s["paths"][self.path % len(self.s["paths"])]

    def extent(self) -> List[float]:
        tiles, y = self.s["tiles"], self.s["y"]
        return [min(q[1] - q[3] / 2.0 for q in tiles) - 2.0, max(q[1] + q[3] / 2.0 for q in tiles) + 2.0, y - 3.0,
                y + 8.0, min(q[2] - q[4] / 2.0 for q in tiles) - 2.0, max(q[2] + q[4] / 2.0 for q in tiles) + 2.0]

    def shown(self, t: float) -> float:
        """How many tiles of the path have lit so far this time round (past
        the last one: how long it has been dark, as if they went on)."""
        return phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))) * self.s["period"] / self.s["step"]

    def under(self, pos: Sequence[float]) -> Optional[int]:
        if abs(pos[1] - self.s["y"]) > 0.6:
            return None
        for i, (_, x, z, w, d) in enumerate(self.s["tiles"]):
            if abs(pos[0] - x) <= w / 2.0 and abs(pos[2] - z) <= d / 2.0:
                return i
        return None

    def start(self, moment: float) -> None:
        self.path = self.w.rng.randrange(len(self.s["paths"]))
        self.gone, self.going = {}, {}

    def state(self):
        return {"path": self.path}

    def tick(self, dt: float, moment: float) -> None:
        w, true = self.w, self.true()
        keys = self.s["tiles"]
        for i, at in list(self.gone.items()):
            if moment >= at:
                boxes = ((w.area.get("dynamic") or {}).get(keys[i][0]) or {}).get("boxes") or []
                if not w._in_the_way(boxes):
                    del self.gone[i]
                    w.set_dynamic(keys[i][0], True)
        for i, at in list(self.going.items()):
            if moment >= at:
                del self.going[i]
                self.gone[i] = moment + self.s["back"]
                w.set_dynamic(keys[i][0], False)
        if w.phase != "active":
            return
        for p in w.playing():
            if not p.grounded:
                continue
            i = self.under(p.pos)
            if i is None or i in self.gone:
                continue
            if i in true:
                if p.extra.get("ss_true") != (self.id, i):
                    p.extra["ss_true"] = (self.id, i)
                    self.count("m_true")
            elif i not in self.going:
                self.going[i] = moment + 0.22
                self.count("m_wrong")
                self.say("creak", p, n=i)

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Watch it light once, then walk it -- as well as it is remembered."""
        if leg.home(body, T):
            return Order(done=True)
        s, mem, memo, at = self.s, body.of(self), leg.memo, leg.start(T)
        tiles, true = s["tiles"], self.true()
        if leg.stage == "wait":
            if body.airborne:
                return Order(to=at)
            off = flat(at, body.pos)
            if off > 9.0 or abs(at[1] - body.pos[1]) > 4.0:
                return Order(lost=True)
            if off > 0.9:
                return Order(to=at)
            if mem.get("knows") != self.path:
                shown = self.shown(self.t(T))
                if shown < 0.6:
                    memo["watched"] = True
                if not memo.get("watched") or shown < len(true) + 0.3:
                    return Order(say="learning the path")
                mem["knows"] = self.path
            if any(i in self.gone for i in true):
                return Order(say="waiting for the tiles")
            path = [i if body.chance() > (1.0 - body.skill) * 0.10 else self._beside(i, body) for i in true]
            memo["way"], memo["j"] = self._way(path, leg, body, T), 0
            leg.set("walk")
        if not body.airborne and leg.down > 0.3 and abs(body.pos[1] - s["y"]) > 5.0:
            return Order(lost=True)
        way, j = memo["way"], memo["j"]
        if j < len(way) and not body.airborne and flat(way[j], body.pos) < 0.9:
            memo["j"] = j = j + 1
        to = way[j] if j < len(way) else leg.goal(T)
        # a hop where the next tile is not a step away
        jump = not body.airborne and flat(to, body.pos) > 0.9 and self._gap(self.under(body.pos), self.under(to)) > 1.3
        return Order(to=to, jump=jump, say="walking the path by heart")

    def _way(self, path: Sequence[int], leg: Leg, body, T: Clocks) -> List[List[float]]:
        """The tiles of ``path``, and the two steps that keep a racer off the
        corners of the wrong ones: along the deck till the first tile is straight
        ahead, and straight off the last one (where there is deck to do it on)."""
        tiles, a, b = self.s["tiles"], leg.start(T), leg.goal(T)
        x0, x1, _, _, _, _ = self.extent()
        by_x = not x0 + 2.0 < a[0] < x1 - 2.0                      # (the way it is crossed)
        ends = []
        for mark, i in ((a, path[0]), (b, path[-1])):
            q = [mark[0], mark[1], tiles[i][2]] if by_x else [tiles[i][1], mark[1], mark[2]]
            ends.append([q] if sm.body_module.supported(body.still(q), q[0], q[1], q[2], 0.35) else [])
        return ends[0] + [[tiles[i][1], self.s["y"], tiles[i][2]] for i in path] + ends[1]

    def _gap(self, a: Optional[int], b: Optional[int]) -> float:
        tiles = self.s["tiles"]
        if a is None or b is None or a == b:
            return 0.0
        _, ax, az, aw, ad = tiles[a]
        _, bx, bz, bw, bd = tiles[b]
        return max(abs(ax - bx) - (aw + bw) / 2.0, abs(az - bz) - (ad + bd) / 2.0)

    def _beside(self, i: int, body) -> int:
        tiles = self.s["tiles"]
        _, x, z, w, d = tiles[i]
        near = [j for j, q in enumerate(tiles) if j != i and abs(q[1] - x) < w * 1.4 and abs(q[2] - z) < d * 1.4]
        return near[int(body.chance() * len(near)) % len(near)] if near else i


# ================================================================== stamps
@register
class Stamp(Machine):
    """``n`` blocks ``w`` by ``d`` and ``th`` tall that go round ``spots``
    (``[x, z]``, on a floor at ``y``) in the order ``seq``: up off the last one,
    over to the next, a moment's warning, and down.  ``period`` is a thump each;
    whoever is under one is sent back (``hit`` "back") or knocked flying
    ("knock").  They wait ``up`` over the floor."""

    kind = "stamp"
    events = {"stamped": "m_stamped"}
    tallies = ("m_ducked",)
    tests = (("the stamps come down on racers, or miss them", ("m_stamped", "m_ducked")),)
    LIFT, CROSS, WARN = 0.26, 0.52, 0.9     # off the floor by; over the next spot by; coming down from

    def setup(self) -> None:
        self.heads = int(self.s.get("n", 1))
        self.seq = self.s.get("seq") or list(range(len(self.s["spots"])))

    def cycle(self) -> float:
        return float(self.s["period"]) * len(self.seq)

    def head(self, j: int, t: float) -> Tuple[float, float, float, int, float]:
        """Block ``j``: x, how high its foot is over the floor, z, the spot it is
        over (or going to) and how far through the thump it is."""
        s, seq = self.s, self.seq
        u = (t + float(s.get("ph", 0.0))) / float(s["period"])
        c = math.floor(u)
        x = u - c
        step = int(c) + j * (len(seq) // self.heads if self.heads else 0)
        here, there = seq[step % len(seq)], seq[(step + 1) % len(seq)]
        a, b = s["spots"][here], s["spots"][there]
        up = s["up"]
        if x < 0.1:
            return a[0], 0.0, a[1], here, x
        if x < self.LIFT:
            return a[0], up * smooth((x - 0.1) / (self.LIFT - 0.1)), a[1], here, x
        if x < self.CROSS:
            f = smooth((x - self.LIFT) / (self.CROSS - self.LIFT))
            return a[0] + (b[0] - a[0]) * f, up, a[1] + (b[1] - a[1]) * f, there, x
        if x < self.WARN:
            return b[0], up, b[1], there, x
        f = (x - self.WARN) / (1.0 - self.WARN)
        return b[0], up * (1.0 - f * f), b[1], there, x

    def extent(self) -> List[float]:
        s = self.s
        xs, zs = [p[0] for p in s["spots"]], [p[1] for p in s["spots"]]
        r = max(s["w"], s["d"]) / 2.0 + 2.0
        return [min(xs) - r, max(xs) + r, s["y"] - 2.0, s["y"] + s["up"] + 4.0, min(zs) - r, max(zs) + r]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        beneath = False
        for j in range(self.heads):
            x, up, z, _, _ = self.head(j, t)
            if abs(pos[0] - x) > s["w"] / 2.0 + 0.6 or abs(pos[2] - z) > s["d"] / 2.0 + 0.6:
                continue
            foot = s["y"] + up
            if pos[1] + 5.0 > foot and pos[1] < foot + s["th"]:
                if s.get("hit") != "knock":
                    return {"back": True, "e": "stamped"}
                dx, dz = pos[0] - x, pos[2] - z
                d = math.hypot(dx, dz) or 1.0
                return {"knock": (dx / d, dz / d, 34.0, 16.0), "e": "stamped"}
            beneath = beneath or abs(pos[1] - s["y"]) < 1.0
        if beneath and not mem.get("beneath"):
            mem["beneath"] = True
            return {"tally": "m_ducked"}
        mem["beneath"] = beneath
        return None
