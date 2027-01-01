"""The Constellation Walk's own rules: what stands on the path between the stars.

  **cn_jaws**    the Great Bear's yawn: in while it is wide, or be spat out
  **cn_pulse**   its heartbeat, two rings along the floor of its ribs: jump them
  **cn_swan**    the swans: movers, that a bot only steps off once they have stopped
  **cn_scales**  the Scales, a real balance: the pan you are on sinks, the other
                 comes up
  **cn_phase**   moons to step on, there only as far as they are lit
  **cn_arrow**   the Archer's arrow: get on the shaft before he looses it
  **cn_meteors** the twist: falling stars on marked rings, and the stardust they
                 leave, which makes whoever runs through it fast
  **cn_keeper**  keeps count of who crossed a dark path without a wrong star

static/js/worlds/sky_sprint/constellations.js has the browser's half of each:
keep the two in step.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ... import sky_machines as sm
from ...sky_machines import (JUMP_SPEED, RUN, Clocks, Leg, Machine, Order, flat, hashed, keyed, landing, phase,
                             register, smooth)
from ...sky_machines_stock import Mover


# ================================================================ the yawn
@register
class Jaws(Machine):
    """The upper jaw of something big over the floor at ``y``: ``p`` the middle
    of its mouth, ``w`` by ``d``.  Wide open for the first 0.62 of the
    ``period`` (its underside ``up`` over the floor), then it shuts (``down``
    over it), and whoever is still on the tongue is blown out of whichever end
    is the nearer."""

    kind = "cn_jaws"
    clock = "hammer"
    events = {"spat": "m_cn_spat"}
    tallies = ("m_cn_yawned",)
    tests = (("the Bear spits racers out, or they run in while it yawns", ("m_cn_spat", "m_cn_yawned")),)
    KEYS = [[0.0, 1.0], [0.62, 1.0], [0.74, 0.0], [0.9, 0.0], [1.0, 1.0]]

    def setup(self) -> None:
        self.bodies = 1

    def gape(self, t: float) -> float:
        """How far open it is, 0 to 1."""
        return keyed(self.KEYS, phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))))

    def under(self, t: float) -> float:
        s = self.s
        return s["down"] + (s["up"] - s["down"]) * self.gape(t)

    def pose(self, k: int, t: float):
        # (solid only once it has all but shut: nobody is under it by then)
        low = self.under(t)
        if low > self.s["down"] + 0.6:
            return None
        x, y, z = self.s["p"]
        return x, y + low, z, 0.0

    def shapes(self, k: int, t: float):
        return ((0.0, 0.0, self.s["w"], self.s["d"], 0.0, self.s["th"]),)

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        w, d = self.s["w"] / 2.0 + 3.0, self.s["d"] / 2.0 + 3.0
        return [x - w, x + w, y - 4.0, y + self.s["up"] + self.s["th"], z - d, z + d]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        x, y, z = s["p"]
        inside = abs(pos[0] - x) < s["w"] / 2.0 + 0.6 and abs(pos[2] - z) < s["d"] / 2.0 + 0.6 and -1.0 < pos[1] - y < 9.0
        if not inside:
            mem["in"] = False
            return None
        u = phase(t, float(s["period"]), float(s.get("ph", 0.0)))
        if 0.62 <= u < 0.9:
            way = -1.0 if pos[0] < x + 1.5 else 1.0
            fx: Dict[str, Any] = {"fling": (way * 27.0, 9.0, 0.0, 0.42), "legs": 0.0}
            if mem.get("spat", -99.0) < t - 2.0:
                fx["e"] = "spat"
            mem["spat"] = t
            return fx
        if not mem.get("in"):
            mem["in"] = True
            return {"tally": "m_cn_yawned"}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        s = self.s
        far = leg.goal(T)
        need = (flat(far, body.pos) / RUN + 0.4) * T.rate(self.clock)
        x = phase(self.t(T), float(s["period"]), float(s.get("ph", 0.0)))
        return (0.62 - x) * s["period"] > need

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "spat":
            self.w._event("ss_cn_eaten", player, player.team)


# =========================================================== the heartbeat
@register
class Pulse(Machine):
    """A heart over ``p`` (on the floor) that beats once a ``period``: each beat
    sends two rings out along the floor, ``gap`` seconds one after the other,
    at ``v``; they bite from ``r0`` out (right under it is safe) as far as
    ``r1``.  Feet in one, and you are knocked away from it.  They stay within
    ``rect``."""

    kind = "cn_pulse"
    clock = "beat"
    events = {"beat": "m_cn_beaten"}
    tallies = ("m_cn_skipped",)
    tests = (("the heartbeat bowls racers over, or they jump it", ("m_cn_beaten", "m_cn_skipped")),)
    HIGH, THICK = 1.3, 1.0

    def extent(self) -> List[float]:
        x0, x1, z0, z1 = self.s["rect"]
        y = self.s["p"][1]
        return [x0, x1, y - 2.0, y + 12.0, z0, z1]

    def rings(self, t: float) -> List[float]:
        """How far out each ring is (-1: it is not there)."""
        s = self.s
        u = phase(t, float(s["period"]), float(s.get("ph", 0.0))) * s["period"]
        out = []
        for wait in (0.0, s["gap"]):
            r = s["v"] * (u - wait)
            out.append(r if s["r0"] <= r <= s["r1"] else -1.0)
        return out

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        dx, dz = pos[0] - s["p"][0], pos[2] - s["p"][2]
        d = math.hypot(dx, dz)
        for i, r in enumerate(self.rings(t)):
            if r < 0.0 or abs(d - r) > self.THICK:
                if mem.get("over") == i:
                    mem["over"] = None
                continue
            if pos[1] - s["p"][1] < self.HIGH:
                if d < 1e-3:
                    dx, dz, d = 1.0, 0.0, 1.0
                return {"knock": (dx / d, dz / d, 27.0, 13.0), "e": "beat"}
            if mem.get("over") != i:
                mem["over"] = i
                return {"tally": "m_cn_skipped"}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True                     # (it jumps them as they come)

    def steer(self, leg: Leg, body, T: Clocks, order: Order) -> Order:
        """Over a ring as it arrives."""
        if body.airborne or order.to is None:
            return order
        s, pos = self.s, body.pos
        away = max(1e-6, flat(order.to, pos))
        vx, vz = (order.to[0] - pos[0]) / away * RUN, (order.to[2] - pos[2]) / away * RUN
        for j in range(1, 5):
            tau = j * sm.TICK
            d = math.hypot(pos[0] + vx * tau - s["p"][0], pos[2] + vz * tau - s["p"][2])
            if any(r >= 0.0 and abs(d - r) <= self.THICK + 0.3 for r in self.rings(self.t(T.ahead(tau)))):
                if leg.memo.get("miss") is None:
                    leg.memo["miss"] = body.chance() < (1.0 - body.skill) * 0.3
                if not leg.memo["miss"]:
                    order.jump = True
                    order.say = "jumping the heartbeat"
                break
        return order


# ================================================================ the swans
@register
class Swan(Mover):
    """A mover that lands: nobody steps on or off it while it is on the wing."""

    kind = "cn_swan"
    events = {"ride": "m_cn_swans"}
    tests = (("the swans carry racers", ("m_cn_swans",)),)

    def landed(self, k: int, t: float) -> bool:
        return self.place(k, t) == self.place(k, t + 0.15)

    def footing(self, k: int, t: float) -> bool:
        return self.landed(k, t)

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        on = leg.a.get("on")
        return on is None or on[0] != self.id or self.landed(leg.ka or 0, self.t(T))


# =============================================================== the Scales
@register
class Scales(Machine):
    """A balance hung from ``p``: two pans ``r`` round, ``arm`` either side of it
    along z (the first towards +z), level with their tops at ``y``.  The
    heavier goes down as far as ``swing`` and the lighter up as much, at
    ``rate`` of that a second; with nobody on it, it comes slowly level."""

    kind = "cn_scales"
    clock = "hammer"
    events = {"ride": "m_cn_weighed"}
    tests = (("racers ride the Scales", ("m_cn_weighed",)),)
    HIGH = 7.6                  # what a bot's jump makes, with a little over

    def setup(self) -> None:
        self.bodies = 2
        self.tilt = 0.0         # 1: the first pan right down
        self.load = [0, 0]

    def start(self, moment: float) -> None:
        self.tilt, self.load = 0.0, [0, 0]

    def cycle(self) -> float:
        return 6.0

    def choose(self, variant: int) -> None:
        self.tilt, self.load = 0.0, [0, 0]

    def height(self, k: int) -> float:
        return self.s["y"] + self.s["swing"] * (-self.tilt if k == 0 else self.tilt)

    def pose(self, k: int, t: float):
        x, _, z = self.s["p"]
        return x, self.height(k), z + self.s["arm"] * (1.0 if k == 0 else -1.0), 0.0

    def shapes(self, k: int, t: float):
        r = self.s["r"]
        return ((0.0, 0.0, r * 2.0, r * 1.1, -0.9, 0.0), (0.0, 0.0, r * 1.1, r * 2.0, -0.9, 0.0),
                (0.0, 0.0, r * 1.62, r * 1.62, -0.9, 0.0))

    def extent(self) -> List[float]:
        x, _, z = self.s["p"]
        r, far = self.s["r"] + 3.0, self.s["arm"] + self.s["r"] + 3.0
        y, up = self.s["y"], self.s["swing"]
        return [x - r, x + r, y - up - 8.0, y + up + 12.0, z - far, z + far]

    def settle(self, dt: float) -> None:
        a, b = self.load
        if a or b:
            want, rate = max(-1.0, min(1.0, float(a - b))), self.s["rate"]
        else:
            want, rate = 0.0, self.s["rate"] * 0.3
        step = rate * dt
        self.tilt += max(-step, min(step, want - self.tilt))

    def tick(self, dt: float, moment: float) -> None:
        self.load = [len(self.riders(0)), len(self.riders(1))]
        self.settle(dt)

    def touch(self, body, t: float, dt: float):
        if self.w is None:
            # only being proved: the one body there is, is the weight
            on = body.on
            self.load = [int(on == (self.id, 0)), int(on == (self.id, 1))]
            self.settle(dt)
        return None

    def snapshot(self):
        return [round(self.tilt, 3), self.load[0], self.load[1]]

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Onto the near pan; across once the far one has come up; and off that
        before it goes down again -- or back to the near one, and once more."""
        here = body.on[1] if body.on and body.on[0] == self.id else None
        a, b = leg.a.get("on"), leg.b.get("on")
        if b is not None and b[1] == 0:
            return None                          # the hop on: any time will do
        near, far = self.pose(0, 0.0), self.pose(1, 0.0)
        memo, goal = leg.memo, leg.goal(T)
        if leg.home(body, T):
            return Order(done=True)
        if body.airborne:
            return Order(to=memo.get("to") or goal, say="on the Scales")
        if here is None:
            if leg.down > 0.25:
                return Order(lost=True)
            return Order(to=memo.get("to") or goal)
        towards = -1.0 if near[2] > far[2] else 1.0          # from the near pan to the far one
        if here == 0:
            edge = [near[0], near[1], near[2] + towards * (self.s["r"] - 1.5)]
            up = far[1] - near[1]
            # it lets the far one come up before it goes -- the bolder the less
            if flat(edge, body.pos) > 0.9:
                return Order(to=edge, say="letting it sink")
            if up < self.s["swing"] * (1.0 + 0.25 * body.skill) or up > self.HIGH:
                return Order(say="letting it sink")
            memo["to"] = None
            memo["to"] = [far[0], far[1], far[2] - towards * (self.s["r"] - 2.6)]
            return Order(to=memo["to"], jump=True, say="leaping for the other pan")
        # on the far pan: off it, if there is still time
        if a is not None and a[1] == 0:
            return Order(done=True)
        if goal[1] - body.pos[1] < self.HIGH - 0.2 and flat(goal, body.pos) < 0.92 * RUN * landing(body.pos[1], JUMP_SPEED, goal[1]):
            memo["to"] = goal
            return Order(to=goal, jump=True, say="off before it sinks")
        edge = [far[0], far[1], far[2] - towards * (self.s["r"] - 1.5)]
        if flat(edge, body.pos) > 0.9:
            return Order(to=edge, say="too late: back across")
        if near[1] - body.pos[1] > self.HIGH:
            return Order(say="too late: back across")
        memo["to"] = [near[0], near[1], near[2] + towards * (self.s["r"] - 2.6)]
        return Order(to=memo["to"], jump=True, say="too late: back across")


# ================================================================= the moons
@register
class Phase(Machine):
    """Moons ``r`` round to step on, their tops at the ``moons``' heights, ``h``
    thick, each a ``lag`` behind the one before.  Over a ``period`` one is new
    (not there at all), waxes from its +z side to full, and wanes the same way:
    what is lit of it is solid, in ``BANDS`` strips across."""

    kind = "cn_phase"
    clock = "hammer"
    events = {"ride": "m_cn_moons"}
    tests = (("racers cross on the moons", ("m_cn_moons",)),)
    stay = 0.35
    BANDS = 7
    WAX = [[0.0, 0.0], [0.05, 0.0], [0.3, 1.0], [1.0, 1.0]]        # how much has been lit
    WANE = [[0.0, 0.0], [0.66, 0.0], [0.92, 1.0], [1.0, 1.0]]      # how much has gone again

    def setup(self) -> None:
        self.bodies = len(self.s["moons"])

    def lit(self, k: int, t: float) -> Tuple[float, float]:
        """The lit part of moon ``k`` across it, from -1 (its -z edge) to 1."""
        x = phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)) - k * self.s["lag"])
        return 1.0 - 2.0 * keyed(self.WAX, x), 1.0 - 2.0 * keyed(self.WANE, x)

    def pose(self, k: int, t: float):
        lo, hi = self.lit(k, t)
        if hi - lo < 0.02:
            return None
        x, y, z = self.s["moons"][k]
        return x, y, z, 0.0

    def shapes(self, k: int, t: float):
        r, n = self.s["r"], self.BANDS
        lo, hi = self.lit(k, t)
        deep = 2.0 * r / n
        out = []
        for i in range(n):
            u = -1.0 + (2 * i + 1.0) / n
            if lo - 1e-9 <= u <= hi + 1e-9:
                out.append((0.0, u * r, 2.0 * r * math.sqrt(1.0 - u * u * 0.9), deep, -self.s["h"], 0.0))
        return out

    def footing(self, k: int, t: float) -> bool:
        lo, hi = self.lit(k, t)
        return lo <= -0.35 and hi >= 0.35


# ================================================================ the arrow
@register
class Arrow(Machine):
    """Arrows from the bow at ``a`` to the target at ``b`` (the middle of the
    shaft's top at each), ``n`` of them sharing the ``period``: one lies on the
    bow for ``hold`` seconds, drawn ``back`` by the end of it, flies for
    ``fly`` -- over the top of an arc ``arc`` high -- sticks for ``stick`` and is
    gone.  Whoever stands on the shaft goes with it."""

    kind = "cn_arrow"
    clock = "hammer"
    events = {"ride": "m_cn_arrows"}
    tests = (("racers ride the arrow", ("m_cn_arrows",)),)
    stay = 0.3
    grace = 14.0

    def setup(self) -> None:
        self.bodies = int(self.s["n"])

    def since(self, k: int, t: float) -> float:
        """How long ago arrow ``k`` was laid on the bow."""
        s = self.s
        return (t + float(s.get("ph", 0.0)) + k * s["period"] / self.bodies) % s["period"]

    def pose(self, k: int, t: float):
        s = self.s
        a, b, u = s["a"], s["b"], self.since(k, t)
        size = math.hypot(b[0] - a[0], b[2] - a[2])
        ux, uz = (b[0] - a[0]) / size, (b[2] - a[2]) / size
        if u < s["hold"]:
            back = s["back"] * smooth((u - s["hold"] * 0.35) / (s["hold"] * 0.4))
            return a[0] - ux * back, a[1], a[2] - uz * back, 0.0
        u -= s["hold"]
        if u < s["fly"]:
            f = u / s["fly"]
            x0, z0 = a[0] - ux * s["back"], a[2] - uz * s["back"]
            return x0 + (b[0] - x0) * f, a[1] + (b[1] - a[1]) * f + 4.0 * s["arc"] * f * (1.0 - f), z0 + (b[2] - z0) * f, 0.0
        if u < s["fly"] + s["stick"]:
            return b[0], b[1], b[2], 0.0
        return None

    def footing(self, k: int, t: float) -> bool:
        u = self.since(k, t)
        return 0.15 < u < self.s["hold"] - 0.1 or self.s["hold"] + self.s["fly"] < u < self.s["hold"] + self.s["fly"] + 1.2


# ============================================================== the meteors
@register
class Meteors(Machine):
    """Falling stars on ``spots``: one after another, each a ring on the floor
    for ``warn`` seconds, then the star -- whoever is within ``r`` is knocked
    flying -- and then a drift of stardust ``dust`` round until the next comes
    down there, a ``period`` later.  Run through it and you are ``fast`` faster
    for ``last`` seconds."""

    kind = "cn_meteors"
    clock = "hazard"
    events = {"struck": "m_cn_struck", "stardust": "m_cn_dust"}
    tallies = ("m_cn_missed",)
    HIT = 0.16

    def extent(self) -> List[float]:
        spots = self.s["spots"]
        r = self.s["r"] + 4.0
        return [min(p[0] for p in spots) - r, max(p[0] for p in spots) + r, min(p[1] for p in spots) - 3.0,
                max(p[1] for p in spots) + 12.0, min(p[2] for p in spots) - r, max(p[2] for p in spots) + r]

    def cycle(self) -> float:
        return float(self.s["period"])

    def age(self, i: int, t: float) -> float:
        """How long the ring at spot ``i`` has been there."""
        s = self.s
        return (t + float(s.get("ph", 0.0)) + hashed(int(s.get("seed", 1)), i, 97) / 97.0 * s["period"]) % s["period"]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        fast = mem.get("held")
        if fast is not None:
            fast -= dt
            mem["held"] = fast = fast if fast > 0.0 else None
        push = (body.wish[0] * s["fast"], body.wish[1] * s["fast"]) if fast is not None and body.speed > 2.0 else None
        for i, q in enumerate(s["spots"]):
            if abs(pos[1] - q[1]) > 6.0:
                continue
            dx, dz = pos[0] - q[0], pos[2] - q[2]
            d = math.hypot(dx, dz)
            if d > s["r"] + 1.0:
                if mem.get("at") == i:
                    mem["at"] = None
                continue
            u = self.age(i, t)
            if s["warn"] <= u < s["warn"] + self.HIT and pos[1] - q[1] < 5.0:
                if d < 1e-3:
                    dx, dz, d = 1.0, 0.0, 1.0
                return {"knock": (dx / d, dz / d, 33.0, 15.0), "e": "struck", "n": i}
            if u < s["warn"] and mem.get("at") != i:
                mem["at"] = i
                return {"tally": "m_cn_missed", "push": push} if push else {"tally": "m_cn_missed"}
            if u > s["warn"] + self.HIT and d < s["dust"] and pos[1] - q[1] < 2.0:
                fresh = fast is None or fast < s["last"] - 0.8
                mem["held"] = s["last"]
                push = (body.wish[0] * s["fast"], body.wish[1] * s["fast"]) if body.speed > 2.0 else None
                fx: Dict[str, Any] = {"e": "stardust", "n": i} if fresh else {}
                if push:
                    fx["push"] = push
                return fx or None
        return {"push": push} if push else None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "stardust":
            self.w.badge(player, "ss_cn_dust")

    def tick(self, dt: float, moment: float) -> None:
        """A bot that finds itself in a ring steps out of it, if it is quick."""
        if not self.live() or self.w.phase != "active":
            return
        s = self.s
        t = self.t(self.course.T)
        for p in self.w.playing():
            if p.brain is None or not p.grounded:
                continue
            for i, q in enumerate(s["spots"]):
                dx, dz = p.pos[0] - q[0], p.pos[2] - q[2]
                d = math.hypot(dx, dz)
                u = self.age(i, t)
                if d < s["r"] + 0.6 and abs(p.pos[1] - q[1]) < 3.0 and s["warn"] * 0.45 < u < s["warn"] and \
                        p.brain.skill > 0.35 and not p.brain.waypoints:
                    d = d or 1.0
                    p.brain.waypoints = [[q[0] + dx / d * (s["r"] + 2.0), p.pos[1], q[2] + dz / d * (s["r"] + 2.0)]]


@register
class Keeper(Machine):
    """Watches the ``fields`` (``[before, after]``: the checkpoint a dark path is
    run from and the one it leads to): whoever gets from the one to the other
    without a fall has it by heart."""

    kind = "cn_keeper"
    clock = "hazard"
    tallies = ("m_cn_by_heart",)
    grace = 0.0

    def setup(self) -> None:
        self.at: Dict[int, List[float]] = {}

    def extent(self) -> List[float]:
        return [0.0, 0.0, -1e6, -1e6, 0.0, 0.0]          # (nothing to do with anybody's body)

    def start(self, moment: float) -> None:
        self.at = {}

    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        for p in w.playing():
            cp = int(p.extra.get("ss_cp", 0))
            falls = float(w.round_stats.get(p.pid, {}).get("falls", 0.0))
            was = self.at.get(p.pid)
            if was is None or was[0] != cp:
                if was is not None and was[1] == falls and [was[0], cp] in self.s["fields"]:
                    self.count("m_cn_by_heart")
                    w.badge(p, "ss_cn_heart")
                self.at[p.pid] = [cp, falls]


@sm.twist
class Shower(sm.Twist):
    """METEOR SHOWER: the machines marked for it do the work; this counts it."""

    kind = "meteors"
    tallies = ("m_cn_showers",)
    tests = (("the meteor shower comes", ("m_cn_showers",)),
             ("the falling stars strike racers, or miss them, or leave them stardust",
              ("m_cn_struck", "m_cn_missed", "m_cn_dust")))

    def on(self, moment: float) -> None:
        self.w.counts["m_cn_showers"] = self.w.counts.get("m_cn_showers", 0) + 1
