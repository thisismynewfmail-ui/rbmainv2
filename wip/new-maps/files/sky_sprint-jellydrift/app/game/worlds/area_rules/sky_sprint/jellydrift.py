"""Jellyfish Drift's own rules: the Trench you dive, the anemones that lean on
you, and the Bloom.

Everything else out there -- the moon jellies that fling you on, the current
round Staghorn Heights and the one up the kelp, the bells that bounce you, the
giant clams, the octopus at its xylophone -- is one of the stock machines
(app/game/worlds/sky_machines_stock.py) in a costume of its own (static/js/
worlds/sky_sprint/jellydrift.js, which also has the browser's half of the two
below).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ... import sky_machines
from ...sky_machines import MIDDLE, RUN, Clocks, Leg, Machine, Order, flat, phase

BODY = 1.1                  # how far out from its middle a body reaches
TAU = 2.0 * math.pi


@sky_machines.register
class Dive(Machine):
    """A lane to fall down as if it were water: in ``rect``, from ``y1`` down to
    ``y0``, nobody falls faster than ``v`` and everybody can steer.

    ``rings`` ``[x, y, z, r]``, from the top down: fall through one and you
    dart, ``dart`` times as fast for ``dash`` seconds.  ``stings`` ``[x, y, z,
    r, ax, az, every, ph]``: little red jellies that drift ``ax``, ``az`` to
    either side of where they hang; one of them throws you off, up and away,
    which costs a second or so and never sends you back."""

    kind = "jd_dive"
    clock = "beat"
    events = {"dive": "m_jd_dives", "ring": "m_jd_rings", "sting": "m_jd_stings"}
    tests = (("racers dive the Trench", ("m_jd_dives",)),
             ("... and fall through its rings", ("m_jd_rings",)))
    grace = 10.0

    def cycle(self) -> float:
        return max([4.0] + [float(q[6]) for q in self.s["stings"]])

    def extent(self) -> List[float]:
        x0, x1, z0, z1 = self.s["rect"]
        return [x0 - 1.0, x1 + 1.0, self.s["y0"] - 1.0, self.s["y1"], z0 - 1.0, z1 + 1.0]

    def sting(self, i: int, t: float) -> Tuple[float, float, float]:
        """Where the ``i``-th little jelly is."""
        x, y, z, _, ax, az, every, ph = self.s["stings"][i]
        a = TAU * phase(t, every, ph)
        return x + ax * math.sin(a), y + 0.8 * math.sin(2.0 * a), z + az * math.sin(a)

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        mem, pos = body.of(self), body.pos
        if not body.airborne:
            mem["was"] = None
            return None
        fx: Dict[str, Any] = {}
        mid, was = pos[1] + MIDDLE, mem.get("was")
        mem["was"] = mid
        if was is None:
            mem["dart"] = mem["cool"] = 0.0
            if pos[1] > self.s["y0"] + 12.0:
                fx["e"] = "dive"
        else:
            for i, (x, y, z, r) in enumerate(self.s["rings"]):
                if was > y >= mid and math.hypot(pos[0] - x, pos[2] - z) < r:
                    mem["dart"] = self.s["dash"]
                    fx["e"], fx["n"] = "ring", i
        mem["dart"] = max(0.0, mem["dart"] - dt)
        mem["cool"] = max(0.0, mem["cool"] - dt)
        if mem["cool"] <= 0.0:
            for i, q in enumerate(self.s["stings"]):
                x, y, z = self.sting(i, t)
                dx, dz = pos[0] - x, pos[2] - z
                d = math.hypot(dx, dz)
                if d < q[3] + BODY and abs(mid - y) < q[3] + 2.0:
                    d = d or 1.0
                    mem["cool"], mem["dart"] = 1.2, 0.0
                    return {"fling": (dx / d * 15.0, 11.0, dz / d * 15.0, 0.4), "legs": 0.3, "g": 0.6,
                            "e": "sting", "n": i}
        v = self.p("v")
        if mem["dart"] > 0.0:
            fx["vy"], fx["g"] = -v * self.s["dart"], 0.0
        elif body.vy < -v:
            fx["vy"], fx["g"] = -v, 0.0
        return fx or None

    # ---------------------------------------------------------- for the bots
    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Off the end of the plank, through one ring after another, wide of
        whatever stings, and over to the mark at the bottom."""
        if leg.home(body, T):
            return Order(done=True)
        pos, at, goal = body.pos, leg.start(T), leg.goal(T)
        if leg.stage == "wait":
            if not body.airborne:
                if flat(at, pos) > 9.0 or abs(at[1] - pos[1]) > 5.0:
                    return Order(lost=True)
                if flat(at, pos) > 0.9:
                    return Order(to=at)
            leg.set("dive")
            # (a clumsy one goes wide of a ring or two)
            leg.memo["wide"] = [(1.0 - body.skill) * 7.0 if body.chance() < (1.0 - body.skill) * 0.5 else 0.0
                                for _ in self.s["rings"]]
        if leg.age > leg.limit:
            return Order(lost=True)
        mid, to = pos[1] + MIDDLE, goal
        if pos[1] > self.s["y0"] + 7.0:
            for (x, y, z, _), wide in zip(self.s["rings"], leg.memo["wide"]):
                if y < mid - 0.5:
                    to = [x + wide, y, z]
                    break
        # something red on the way: round it
        t, rate, fall = self.t(T), T.rate(self.clock), max(8.0, -body.vy)
        for i, q in enumerate(self.s["stings"]):
            if 0.0 < mid - q[1] < 9.0:
                x, _, z = self.sting(i, t + (mid - q[1]) / fall * rate)
                dx, dz = to[0] - x, to[2] - z
                d, room = math.hypot(dx, dz), q[3] + BODY + 1.6
                if d < room:
                    ux, uz = (dx / d, dz / d) if d > 0.3 else (1.0, 0.0)
                    to = [x + ux * room, to[1], z + uz * room]
        x0, x1, z0, z1 = self.s["rect"]
        return Order(to=[min(max(to[0], x0 + 2.2), x1 - 2.2), min(to[1], pos[1] - 1.0),
                         min(max(to[2], z0 + 1.8), z1 - 1.8)], say="diving the Trench")

    # ----------------------------------------------------- the server's part
    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "dive":
            player.extra["jd_rings"] = 0
        elif e == "ring" and data is not None and int(data) == player.extra.get("jd_rings", -1):
            # one after another, and not one of them missed
            player.extra["jd_rings"] = int(data) + 1
            if int(data) + 1 == len(self.s["rings"]):
                self.say("clean", player)
                self.w.badge(player, "ss_jd_diver")
                self.w._event("ss_jd_dive", player, player.team)


@sky_machines.register
class Fronds(Machine):
    """An anemone in the middle of its terrace, ``p`` its foot, with ``n`` long
    tentacles that sweep round it: from ``r0`` to ``r`` out, ``h`` over the
    floor and ``th`` thick, turning at ``w`` (radians a second) and dawdling a
    little (``sway``, every ``every``).  They do not knock you down: they lean
    on you, and walk you along with them, off the edge if you let them."""

    kind = "jd_fronds"
    clock = "hammer"
    events = {"shove": "m_jd_shoves"}
    tallies = ("m_jd_hops",)
    tests = (("the anemones lean on racers, or get hopped", ("m_jd_shoves", "m_jd_hops")),)

    def cycle(self) -> float:
        return abs(TAU / self.s["w"])

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        r = self.s["r"] + 2.0
        return [x - r, x + r, y - 1.0, y + 10.0, z - r, z + r]

    def turn(self, t: float) -> float:
        """How far round the first of them is."""
        s = self.s
        return s.get("ph", 0.0) + s["w"] * t + s["sway"] * math.sin(TAU * t / s["every"])

    def lead(self, pos: Sequence[float], t: float) -> Tuple[float, float]:
        """How far a spot is ahead of the tentacle that is coming for it (a
        little less than nothing: it has just gone by), along the ground, and
        how far out it is."""
        s = self.s
        dx, dz = pos[0] - s["p"][0], pos[2] - s["p"][2]
        d, step = math.hypot(dx, dz), TAU / s["n"]
        gap = ((math.atan2(dz, dx) - self.turn(t)) * math.copysign(1.0, s["w"])) % step
        return (gap - step if (step - gap) * d < 1.4 else gap) * d, d

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        s, pos, mem = self.s, body.pos, body.of(self)
        lead, d = self.lead(pos, t)
        low, half = pos[1] - s["p"][1], s["th"] / 2.0 + BODY
        if not (s["r0"] < d < s["r"] + 0.6 and -0.8 < low and -half * 0.6 < lead < half):
            mem["by"] = False
            return None
        fresh, mem["by"] = not mem.get("by"), True
        if low > s["h"] + s["th"] / 2.0 - 0.2:
            return {"tally": "m_jd_hops"} if fresh else None
        way = math.copysign(1.0, s["w"])
        ux, uz = (pos[0] - s["p"][0]) / d, (pos[2] - s["p"][2]) / d
        push = (abs(s["w"]) * d + 5.0) * way
        fx: Dict[str, Any] = {"push": (ux * 2.0 - uz * push, uz * 2.0 + ux * push)}
        if fresh:
            fx["e"] = "shove"
        return fx

    # ---------------------------------------------------------- for the bots
    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Round it to the mark on the far side, against the way they turn,
        hopping each as it comes."""
        if leg.home(body, T):
            return Order(done=True)
        s, pos, at, goal = self.s, body.pos, leg.start(T), leg.goal(T)
        if leg.stage == "wait":
            if body.airborne:
                return Order(to=at)
            if flat(at, pos) > 9.0 or abs(at[1] - pos[1]) > 4.0:
                return Order(lost=True)
            if flat(at, pos) > 0.9:
                return Order(to=at)
            leg.set("round")
        if not body.airborne and leg.age > leg.limit:
            return Order(lost=True)
        cx, cz, way = s["p"][0], s["p"][2], -math.copysign(1.0, s["w"])
        here = math.atan2(pos[2] - cz, pos[0] - cx)
        left = ((math.atan2(goal[2] - cz, goal[0] - cx) - here) * way) % TAU
        to = goal
        if 0.5 < left < TAU - 0.6 and flat(goal, pos) > 5.0:
            on, ring = here + way * min(left, 0.55), (s["r0"] + s["r"]) * 0.5
            to = [cx + math.cos(on) * ring, min(goal[1], pos[1]), cz + math.sin(on) * ring]
        order = Order(to=to, say="round the anemone")
        lead, d = self.lead(pos, self.t(T))
        half = s["th"] / 2.0 + BODY
        if body.airborne or not s["r0"] < d < s["r"] + 1.0 or leg.memo.get("dozing", -1.0) > T.hazard:
            return order
        coming = lead if lead > -half * 0.6 else lead + TAU / s["n"] * d
        if coming - half < (RUN + abs(s["w"]) * T.rate(self.clock) * d) * 0.17:
            if body.chance() < (1.0 - body.skill) * 0.25:
                leg.memo["dozing"] = T.hazard + 0.6       # did not see that one coming
            else:
                order.jump = True
        return order


@sky_machines.twist
class Bloom(sky_machines.Twist):
    """THE BLOOM: every jelly in the sky opens at once.  The bells throw higher,
    the moons fling faster and the currents race (each machine's own ``twist``
    numbers see to that); what is left for here is whoever comes out on the
    crown while it lasts."""

    kind = "bloom"
    tallies = ("m_jd_blooms",)
    tests = (("the Bloom comes", ("m_jd_blooms",)),)

    def on(self, moment: float) -> None:
        self.w.counts["m_jd_blooms"] = self.w.counts.get("m_jd_blooms", 0) + 1
        self.home = {p.pid for p in self.w.playing() if p.extra.get("ss_done") is not None}

    def run(self, dt: float, moment: float) -> None:
        for p in self.w.playing():
            if p.pid not in self.home and p.extra.get("ss_done") is not None:
                self.home.add(p.pid)
                self.w.badge(p, "ss_jd_bloom")
                self.w._event("ss_jd_bloom", p, p.team)
