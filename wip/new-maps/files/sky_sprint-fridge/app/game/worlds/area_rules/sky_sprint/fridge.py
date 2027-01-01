"""Fridge Magnet Mountain's own rules (the course: app/game/maps/events/
sky_sprint/fridge.py; the browser's half of each machine, by the same sums:
static/js/worlds/sky_sprint/fridge.js -- keep the two in step).

  **fridge_toaster**  slices of toast to stand on: they sink into the glow,
                      and POP -- whoever is on one is fired across the kitchen
  **fridge_letters**  letter magnets that change poles in turn: one of them
                      kicks whoever stands on it off the door while the next
                      holds, and then the other way round
  **fridge_door**     the right-hand door swinging open and shut on its hinge
                      (somebody enormous is looking for a snack) and the shelf
                      that slides out through it and in again, with whoever is
                      standing on it
  **fridge_runner**   anything that comes along a line at you: wax crayons
                      rolling down the rainbow, a mummy's bandage, mice, peas,
                      dust bunnies on their rounds

The twist, POLARITY FLIP: every magnet means the opposite of its colour (red
holds and blue kicks) and changes over quicker.  When each one holds does not
change with it -- only the colours do, on every screen -- so nobody standing
on a letter is thrown off by the flip itself.
"""
from __future__ import annotations

import math
from typing import Any, List, Optional, Sequence, Tuple

from ... import sky_machines
from ...sky_machines import (HALF_D, HALF_W, HEIGHT, RUN, Clocks, Leg, Machine, Order, clamp, flat, keyed, phase,
                             register)
from ...sky_machines_stock import Mover, along, thrown


# ================================================================== biscuits
@register
class Rafts(Mover):
    """A lane of biscuits (a mover in every other way).  A bot gets off one
    straight over the edge, anywhere along it (``off`` ``[lo, hi]`` in x),
    rather than making for the one spot the mark is at."""

    kind = "fridge_rafts"

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if leg.stage == "wait" and leg.b.get("on") is None and leg.a.get("on") is not None and self.s.get("off"):
            lo, hi = self.s["off"]
            goal = leg.b["p"]
            leg.b = dict(leg.b, p=[clamp(body.pos[0], lo, hi), goal[1], goal[2]])
        return None


# ================================================================== toaster
@register
class Toaster(Machine):
    """``slices`` ``[x, y, z, phase]``: the middle of each slice's top while it
    waits, ``w`` by ``d``, ``h`` tall.  ``keys`` ``[phase, offset]`` take it
    down into the slot and up again; from ``pop`` (a phase) whoever stands on
    it is thrown to ``land`` -- their feet, further off its middle by ``fan`` of
    how far off the slice's middle they stood -- in ``secs`` seconds."""

    kind = "fridge_toaster"
    clock = "hammer"
    events = {"toast": "m_fridge_toast", "ride": "m_fridge_slices"}
    tests = (("the toaster fires racers across the kitchen", ("m_fridge_toast",)),)
    grace = 40.0
    POP_FOR = 0.05              # of the period, from ``pop`` on

    def setup(self) -> None:
        self.bodies = len(self.s["slices"])

    def at(self, k: int, t: float) -> float:
        """Where in its cycle slice ``k`` is, 0 to 1."""
        s = self.s
        return phase(t, float(s["period"]), float(s.get("ph", 0.0)) + s["slices"][k][3] * float(s["period"]))

    def pose(self, k: int, t: float):
        x, y, z, _ = self.s["slices"][k]
        return x, y + keyed(self.s["keys"], self.at(k, t)), z, 0.0

    def shapes(self, k: int, t: float):
        s = self.s
        return ((0.0, 0.0, s["w"], s["d"], -s["h"], 0.0),)

    def footing(self, k: int, t: float) -> bool:
        return self.rests(k, t) > 0.0

    def rests(self, k: int, t: float) -> float:
        """Seconds (of its clock) it still waits before it goes down, or 0."""
        x, keys, period = self.at(k, t), self.s["keys"], float(self.s["period"])
        down = keys[1][0]
        if x < down:
            return (down - x) * period
        return (1.0 - x + down) * period if x > keys[-2][0] else 0.0

    def extent(self) -> List[float]:
        s = self.s
        xs, ys, zs = [q[0] for q in s["slices"]], [q[1] for q in s["slices"]], [q[2] for q in s["slices"]]
        return [min(xs) - s["w"] / 2.0 - 3.0, max(xs) + s["w"] / 2.0 + 3.0, min(ys) - 14.0, max(ys) + 10.0,
                min(zs) - s["d"] / 2.0 - 3.0, max(zs) + s["d"] / 2.0 + 3.0]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        if mem["cool"] > 0.0:
            return None
        for k in range(self.bodies):
            if not s["pop"] <= self.at(k, t) < s["pop"] + self.POP_FOR:
                continue
            x, y, z, _ = self.pose(k, t)
            if abs(pos[0] - x) > s["w"] / 2.0 + HALF_W or abs(pos[2] - z) > s["d"] / 2.0 + HALF_D or \
                    not -1.5 < pos[1] - y < 2.5:
                continue
            land = s["land"]
            to = [land[0] + (pos[0] - x) * s["fan"], land[1], land[2]]
            vx, vy, vz = thrown(pos, to, s["secs"], 1.0, dt)
            mem["cool"] = 2.0
            return {"fling": (vx, vy, vz, s["secs"] + 0.4), "legs": 0.2, "e": "toast", "n": k}
        return None

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "toast":
            player.extra["launch_until"] = max(player.extra.get("launch_until", 0.0), moment + self.s["secs"] + 1.5)
            self.w.badge(player, "ss_fridge_toast")

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Onto a slice that is waiting, stand there, and fly where it throws."""
        if leg.stage == "fly":
            goal = leg.goal(T)
            if leg.home(body, T, 10.0):
                return Order(done=True)
            if not body.airborne and leg.down > 0.3 and body.fling is None:
                return Order(lost=True)
            return Order(to=goal, say="flying across the kitchen")
        if body.fling is not None or body.of(self).get("cool", 0.0) > 1.0:
            leg.set("fly")
            return Order(to=leg.goal(T))
        s, memo, t, at = self.s, leg.memo, self.t(T), leg.start(T)
        if "off" not in memo:
            memo["off"] = (body.chance() - 0.5) * s["w"] * 0.6
        on = body.on[1] if body.on is not None and body.on[0] == self.id else None
        if on is not None:
            x, _, z, _ = self.pose(on, t)
            spot = [x + memo["off"], body.pos[1], z]
            return Order(to=spot if flat(spot, body.pos) > 0.9 else None, say="standing on the toast")
        if body.airborne:
            to = memo.get("to")
            return Order(to=to or at)
        if flat(at, body.pos) > 14.0 or abs(at[1] - body.pos[1]) > 5.0:
            return Order(lost=True)
        rate = T.rate(self.clock)
        near = min(range(self.bodies), key=lambda k: abs(s["slices"][k][2] - at[2]))
        best = None
        for k in range(self.bodies):
            left = self.rests(k, t) / rate
            if left > (0.8 if k == near else 1.7) and (best is None or k == near):
                best = k
        if best is None or flat(at, body.pos) > 2.5 and best != near:
            return Order(to=at if flat(at, body.pos) > 0.9 else None, say="waiting for the toaster")
        x, y, z, _ = self.pose(best, t)
        memo["to"] = [x + memo["off"], body.pos[1], z]
        # over the other slice's slot, while that one is down in it
        hop = best != near and not self.footing(near, t)
        if best != near:
            memo["to"][0] = clamp(body.pos[0], x - s["w"] / 2.0 + 2.0, x + s["w"] / 2.0 - 2.0)
        return Order(to=memo["to"], jump=hop, say="onto the toast")


# ================================================================== letters
@register
class Letters(Machine):
    """``letters`` ``[x, y, z, odd]``: the middle of each one's flat top, solid as
    its ``strokes`` (boxes about that).  Through the ``period`` a letter kicks
    for the first ``kick`` of it and holds for the rest, the odd ones half a
    period behind the even: whoever stands on one that kicks is thrown off the
    door, along +z."""

    kind = "fridge_letters"
    clock = "beat"
    events = {"kick": "m_fridge_kicks"}
    tallies = ("m_fridge_holds",)
    tests = (("the letters hold racers, and kick them off", ("m_fridge_holds", "m_fridge_kicks")),)
    stay = 0.6                          # (long enough to be off it again)

    def setup(self) -> None:
        self.bodies = len(self.s["letters"])

    def at(self, k: int, t: float) -> float:
        period = float(self.s["period"])
        return phase(t, period, float(self.s.get("ph", 0.0)) + (0.5 * period if self.s["letters"][k][3] else 0.0))

    def kicks(self, k: int, t: float) -> bool:
        return self.at(k, t) < self.s["kick"]

    def pose(self, k: int, t: float):
        x, y, z, _ = self.s["letters"][k]
        return x, y, z, 0.0

    def shapes(self, k: int, t: float):
        return self.s["strokes"][k]

    def footing(self, k: int, t: float) -> bool:
        return self.at(k, t) > self.s["kick"] + 0.04

    def under(self, pos: Sequence[float]) -> Optional[int]:
        """The letter a body at ``pos`` has its feet on."""
        s = self.s
        for k, (x, y, z, _) in enumerate(s["letters"]):
            if abs(pos[0] - x) < s["w"] / 2.0 + HALF_W * 0.7 and abs(pos[2] - z) < s["d"] / 2.0 + HALF_D * 0.7 and \
                    -0.6 < pos[1] - y < 0.9:
                return k
        return None

    def touch(self, body, t: float, dt: float):
        k, mem = self.under(body.pos), body.of(self)
        if k is None:
            return None
        if self.kicks(k, t):
            return {"knock": (0.0, 1.0, 32.0, 13.0), "e": "kick", "n": k}
        if mem.get("letter") != k:
            mem["letter"] = k
            return {"tally": "m_fridge_holds"}
        return None


# ===================================================== the door and the shelf
@register
class Door(Machine):
    """The right-hand door on its ``hinge`` (x, y, z), ``len`` long and ``th``
    thick, from ``y0`` to ``y1`` of the hinge's height: shut it lies along -x,
    open along +z.  ``swing`` ``[phase, 0 shut .. 1 open]`` through the
    ``period``.  The ``shelf`` ``[x, y, z, w, d]`` (the middle of its top when it
    is out) slides ``reach`` back along -z by ``slide`` ``[phase, 0 in .. 1
    out]``.  Body 0 is the shelf, body 1 the door: solid, both of them."""

    kind = "fridge_door"
    clock = "hammer"
    events = {"ride": "m_fridge_shelf", "shove": "m_fridge_shoves"}
    tests = (("the shelf carries racers into the fridge", ("m_fridge_shelf",)),)
    stay = 0.45
    BEAD = 3.4

    def setup(self) -> None:
        s = self.s
        self.bodies = 2
        self.beads: List[Tuple[float, ...]] = []
        n = int(math.ceil((s["len"] - 1.0) / self.BEAD))
        step = (s["len"] - s["th"] / 2.0) / n
        for j in range(n):
            side = max(step + 0.2, s["th"] * 0.72)
            self.beads.append((-(j + 0.5) * step - 0.8, 0.0, side, side, s["y0"], s["y1"]))
        self.was = None

    def open(self, t: float) -> float:
        return keyed(self.s["swing"], phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))))

    def out(self, t: float) -> float:
        return keyed(self.s["slide"], phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))))

    def pose(self, k: int, t: float):
        s = self.s
        if k == 0:
            x, y, z = s["shelf"][:3]
            return x, y, z - (1.0 - self.out(t)) * s["reach"], 0.0
        x, y, z = s["hinge"]
        return x, y, z, self.open(t) * math.pi / 2.0

    def shapes(self, k: int, t: float):
        s = self.s
        if k == 0:
            return ((0.0, 0.0, s["shelf"][3], s["shelf"][4], -1.2, 0.0),)
        return self.beads

    def footing(self, k: int, t: float) -> bool:
        return k == 0 and self.out(t) > 0.985

    def extent(self) -> List[float]:
        s = self.s
        x, y, z = s["hinge"]
        r = s["len"] + 4.0
        return [x - r, x + 10.0, y + s["y0"], y + s["y1"] + 6.0, s["shelf"][2] - s["reach"] - s["shelf"][4], z + r]

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "shove" and data == 1:
            self.w._event("ss_fridge_swat", player, player.team)

    def tick(self, dt: float, moment: float) -> None:
        """Whoever is on the shelf as it comes in has raided the fridge."""
        out = self.out(self.t(self.course.T))
        if self.was is not None and self.was > 0.3 >= out and self.w.phase == "active":
            for player in self.riders(0):
                self.w.badge(player, "ss_fridge_raid")
        self.was = out


# ================================================================== runners
@register
class Runner(Machine):
    """Things that come along a line, one every ``period`` seconds at ``v``:
    ``paths`` are the lines (``pts`` of a thing's foot and ``cums`` how far along
    each is) and ``seq`` which one each takes in turn.  Each is ``r`` round (or
    half as tall) and ``w`` to either side of its line; ``hop`` ``[length,
    height]`` bounds along.  Whoever is in the way of one is knocked along with
    it (``force``, ``up``); jump it, or be in another lane (``lanes`` ``[lo,
    hi]`` across the line's way, for the bots, when there is one)."""

    kind = "fridge_runner"
    clock = "laser"
    events = {"bowled": "m_fridge_bowled"}
    tallies = ("m_fridge_dodged",)
    tests = (("crayons, mice and the rest run racers down, or are dodged", ("m_fridge_bowled", "m_fridge_dodged")),)

    def setup(self) -> None:
        s = self.s
        self.far = max(c[-1] for c in s["cums"])
        self.seq = s.get("seq") or list(range(len(s["paths"])))

    def cycle(self) -> float:
        return float(self.s["period"]) * len(self.seq)

    def going(self, t: float) -> List[Tuple[int, int, float]]:
        """The ones on their way at ``t``: (its number, its path, how far it is)."""
        s = self.s
        u = t + float(s.get("ph", 0.0))
        now = int(math.floor(u / s["period"]))
        out, back = [], int(self.far / (s["v"] * s["period"])) + 1
        for j in range(now - back, now + 1):
            path = self.seq[j % len(self.seq)]
            gone = (u - j * s["period"]) * s["v"]
            if 0.0 <= gone < s["cums"][path][-1]:
                out.append((j, path, gone))
        return out

    def place(self, path: int, gone: float) -> Tuple[List[float], float, float]:
        """Its foot, and the way it is going over the ground."""
        s = self.s
        pts, cum = s["paths"][path], s["cums"][path]
        p = along(pts, cum, gone)
        a, b = along(pts, cum, gone - 0.6), along(pts, cum, gone + 0.6)
        dx, dz = b[0] - a[0], b[2] - a[2]
        d = math.hypot(dx, dz)
        if s.get("hop"):
            length, height = s["hop"]
            p[1] += abs(math.sin(math.pi * gone / length)) * height
        return p, (dx / d if d > 1e-6 else 0.0), (dz / d if d > 1e-6 else 0.0)

    def extent(self) -> List[float]:
        pts = [p for path in self.s["paths"] for p in path]
        r = self.s["r"] + self.s["w"] + 4.0
        return [min(p[0] for p in pts) - r, max(p[0] for p in pts) + r, min(p[1] for p in pts) - 6.0,
                max(p[1] for p in pts) + 14.0, min(p[2] for p in pts) - r, max(p[2] for p in pts) + r]

    def hits(self, pos: Sequence[float], t: float, room: float = 0.0) -> Optional[Tuple[float, float, List[float], int]]:
        """Is one of them running into a body at ``pos``?  The way it is going."""
        s = self.s
        for j, path, gone in self.going(t):
            p, dx, dz = self.place(path, gone)
            if not p[1] - HEIGHT + 0.3 < pos[1] < p[1] + 2.0 * s["r"] - 0.2 + room:
                continue
            ox, oz = pos[0] - p[0], pos[2] - p[2]
            if not dx and not dz:
                # coming straight down: off to whichever side they are
                d = math.hypot(ox, oz)
                if d < s["r"] + 1.2 + room:
                    return (ox / d, oz / d, p, j) if d > 1e-6 else (1.0, 0.0, p, j)
            elif abs(ox * dx + oz * dz) < s["r"] + 1.0 + room and abs(ox * dz - oz * dx) < s["w"] + 0.9 + room:
                return dx, dz, p, j
        return None

    def touch(self, body, t: float, dt: float):
        s, mem = self.s, body.of(self)
        hit = self.hits(body.pos, t)
        if hit is not None:
            return {"knock": (hit[0], hit[1], s.get("force", 34.0), s.get("up", 15.0)), "e": "bowled", "n": hit[3] % 64}
        for j, path, gone in self.going(t):
            p, dx, dz = self.place(path, gone)
            if math.hypot(body.pos[0] - p[0], body.pos[2] - p[2]) < s["r"] + s["w"] + 3.0 and \
                    abs(body.pos[1] - p[1]) < 9.0 and mem.get("past") != j:
                mem["past"] = j
                return {"tally": "m_fridge_dodged"}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        """Not into the path of one that is right there: the rest it dodges on
        the way."""
        for tau, pos, _ in leg.way(body, T, RUN):
            if tau > 0.45:
                break
            if self.hits(pos, self.t(T.ahead(tau)), 0.4):
                return False
        return True

    def steer(self, leg: Leg, body, T: Clocks, order: Order) -> Order:
        """Over the next one, or round it."""
        if order.to is None or body.airborne or leg.stage == "wait" and not order.jump:
            return self._step_aside(leg, body, T, order)
        s, pos = self.s, body.pos
        away = flat(order.to, pos)
        if away < 0.5:
            return order
        ux, uz = (order.to[0] - pos[0]) / away, (order.to[2] - pos[2]) / away
        rise = (order.to[1] - pos[1]) / away
        lanes = s.get("lanes")
        for j in range(1, 19 if lanes else 9):
            tau = 0.05 * j
            go = min(RUN * tau, away)
            at = [pos[0] + ux * go, pos[1] + rise * go, pos[2] + uz * go]
            hit = self.hits(at, self.t(T.ahead(tau)), 0.35)
            if hit is None:
                continue
            if lanes:
                # the side of its line there is room on
                dx, dz, p, _ = hit
                need = s["w"] + 0.9 + 0.9
                axis = 2 if abs(ux) >= abs(uz) else 0
                spots = [q for q in (p[axis] - need, p[axis] + need) if lanes[0] <= q <= lanes[1]]
                if spots:
                    spot = min(spots, key=lambda q: abs(q - pos[axis]))
                    to = [pos[0] + ux * 5.0, pos[1], pos[2] + uz * 5.0]    # (at its own height: no ledge to hop)
                    to[axis] = spot
                    return Order(to=to, say="round it")
                return order
            if 0.06 < tau <= 0.31:
                return Order(to=order.to, jump=True, say="over it")
            return order
        return order

    def _step_aside(self, leg: Leg, body, T: Clocks, order: Order) -> Order:
        """Waiting where one is coming by: a hop, at the last moment."""
        if leg.stage != "wait" or body.airborne:
            return order
        for j in (3, 4, 5):
            if self.hits(body.pos, self.t(T.ahead(0.05 * j)), 0.2):
                return Order(to=None, jump=True, say="over it")
        return order


# ==================================================================== twist
@sky_machines.twist
class Polarity(sky_machines.Twist):
    """POLARITY FLIP: the colours change their meaning (on every screen) and
    the magnets change over quicker (``twist_rates``)."""

    kind = "polarity"
    tallies = ("m_fridge_flips",)
    tests = (("the poles flip", ("m_fridge_flips",)),)

    def on(self, moment: float) -> None:
        self.w.counts["m_fridge_flips"] = self.w.counts.get("m_fridge_flips", 0) + 1

