"""The machines of Leonardo's Skyworks (app/game/maps/events/sky_sprint/
davinci.py), page by page of the old inventor's notebooks:

  **davinci_weight**    a trebuchet's counterweight (or a crane's load) on its
                        beam, swinging across the way
  **davinci_catapult**  spoons that throw whoever steps on one up to a ledge
  **davinci_glider**    the canvas wings: the stock glider, whose bots do not all
                        make for the same landing
  **davinci_gear**      a gear wheel lying flat, turning whoever stands on it
  **davinci_helix**     a water-screw: pockets that come out from under the
                        floor, ride up the screw and slide in under the top
  **davinci_bow**       the great crossbow: sit in its sling and be shot
  **davinci_figure**    the figure in the square and the circle: legs that open
                        and shut, or limbs that turn like a mill's sails
  **davinci_ink**       steps a quill draws one after another, and that fade
  **davinci_bird**      the back of the great bird, and the wind of its wings
  **davinci_sketch**    golden steps that are only there while EUREKA! is on
  **davinci_keeper**    whoever comes down on a roof that is no way on is fetched
                        back, and the dome's tiles are too steep to stand on
  **davinci_lines**     the ways round that are not the line: which of them the
                        bots take, and when

static/js/worlds/sky_sprint/davinci.js has the same formulas for a person's
own body, and draws them all.  The twist is **EUREKA!**: a stroke of genius
sets the screws and the gears racing, lightens the gliders and draws the
golden steps.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ... import sky_machines as sm
from ...sky_machines import (HALF_D, HALF_W, HEIGHT, RUN, Clocks, Leg, Machine, Order, flat, keyed, phase, register,
                             wrap)
from ...sky_machines_stock import Glider, along, thrown


def _gap(px: float, py: float, a: Sequence[float], b: Sequence[float]) -> float:
    """How far a point is from a segment, both in one plane."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    size2 = dx * dx + dy * dy
    f = 0.0 if size2 < 1e-9 else sm.clamp(((px - a[0]) * dx + (py - a[1]) * dy) / size2, 0.0, 1.0)
    return math.hypot(px - a[0] - dx * f, py - a[1] - dy * f)


# ================================================================= the yard
@register
class Weight(Machine):
    """``pivot`` what it hangs from, ``len`` its arm, swinging along ``axis``
    ("x" or "z") by ``amp`` radians every ``period``; ``head`` the size of the
    weight on its end; ``force`` and ``up`` how hard it knocks."""

    kind = "davinci_weight"
    events = {"thwack": "dv_thwacks"}
    tallies = ("dv_ducked",)
    tests = (("the great weights swing at racers, or just miss them", ("dv_thwacks", "dv_ducked")),)

    def setup(self) -> None:
        self.ax = 0 if self.s["axis"] == "x" else 2

    def angle(self, t: float) -> Tuple[float, float]:
        s = self.s
        a = 2.0 * math.pi * (t + float(s.get("ph", 0.0))) / float(s["period"])
        return s["amp"] * math.sin(a), 1.0 if math.cos(a) >= 0.0 else -1.0

    def head(self, t: float) -> Tuple[List[float], float]:
        """The middle of the weight, and which way it is going."""
        s = self.s
        theta, going = self.angle(t)
        at = list(s["pivot"])
        at[1] -= math.cos(theta) * s["len"]
        at[self.ax] += math.sin(theta) * s["len"]
        return at, going

    def extent(self) -> List[float]:
        s = self.s
        x, y, z = s["pivot"]
        reach, side = s["len"] * math.sin(s["amp"]) + s["head"][self.ax] / 2.0 + 3.0, s["head"][2 - self.ax] / 2.0 + 3.0
        w, d = (reach, side) if self.ax == 0 else (side, reach)
        return [x - w, x + w, y - s["len"] - s["head"][1] - 6.0, y, z - d, z + d]

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        s, pos, mem = self.s, body.pos, body.of(self)
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        (x, y, z), going = self.head(t)
        w, h, d = s["head"]
        if mem["cool"] <= 0.0 and abs(pos[0] - x) < w / 2.0 + HALF_W and abs(pos[2] - z) < d / 2.0 + HALF_D and \
                pos[1] < y + h / 2.0 and pos[1] + HEIGHT > y - h / 2.0:
            mem["cool"], mem["in"] = 0.8, False
            way = (going, 0.0) if self.ax == 0 else (0.0, going)
            return {"knock": (way[0], way[1], s.get("force", 34.0), s.get("up", 15.0)), "e": "thwack"}
        # in the plane it swings in, and out of it again: it missed
        off = 2 - self.ax
        inside = abs(pos[off] - s["pivot"][off]) < s["head"][off] / 2.0 + (HALF_W if off == 0 else HALF_D)
        if inside:
            mem["in"] = mem["cool"] <= 0.0
        elif mem.get("in"):
            mem["in"] = False
            return {"tally": "dv_ducked"}
        return None


@register
class Catapult(Machine):
    """``arms`` ``[x, z]`` the spoons, ``r`` half as wide as they are, lying at
    ``y``; whoever steps on the k-th is thrown to ``lands[k]`` in ``secs``."""

    kind = "davinci_catapult"
    clock = "hazard"
    events = {"sling": "dv_slings"}
    tests = (("the catapults throw racers up to the launch tower", ("dv_slings",)),)

    def cycle(self) -> float:
        return 2.0

    def extent(self) -> List[float]:
        arms, r, y = self.s["arms"], self.s["r"] + 2.0, self.s["y"]
        return [min(a[0] for a in arms) - r, max(a[0] for a in arms) + r, y - 2.0, y + 6.0,
                min(a[1] for a in arms) - r, max(a[1] for a in arms) + r]

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        s, pos, mem = self.s, body.pos, body.of(self)
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        if body.airborne or mem["cool"] > 0.0 or abs(pos[1] - s["y"]) > 0.9:
            return None
        for k, (x, z) in enumerate(s["arms"]):
            if abs(pos[0] - x) < s["r"] and abs(pos[2] - z) < s["r"]:
                mem["cool"] = 1.2
                vx, vy, vz = thrown(pos, s["lands"][k], s["secs"], 1.0, dt)
                return {"fling": (vx, vy, vz, s["secs"] + 0.3), "legs": 0.2, "e": "sling", "n": k}
        return None


# ================================================================= the gulf
@register
class Wing(Glider):
    """A glider with more than one way to fly it: ``ways`` beside the line's
    own, each ``[odds, [x, y, z], ...]`` -- how many bots in a hundred take it,
    the points it goes by (a belfry, a fire's warm air) and where it lands."""

    kind = "davinci_glider"

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        held = body.of(self).get("held")
        if held is None:
            return super().pilot(leg, body, T, dt)
        if "way" not in leg.memo:
            leg.memo["way"], leg.memo["by"] = None, 1
            roll = body.chance() * 100.0
            for way in self.s["ways"]:
                roll -= way[0]
                if roll < 0.0:
                    leg.memo["way"] = way
                    break
        way = leg.memo["way"]
        if way is None:
            return super().pilot(leg, body, T, dt)
        leg.memo["flown"] = True
        pos, n = body.pos, leg.memo["by"]
        to = way[n]
        last = n == len(way) - 1
        if not last and flat(to, pos) < 5.0:
            leg.memo["by"] = n + 1
            return Order(look=body.look, pitch=body.pitch, say="gliding")
        away = max(1.0, flat(to, pos))
        need = (pos[1] - to[1]) / (away / self.s["v"])         # how fast to sink to be there
        sink = self.s["sink"]
        pitch = -min(1.0, (need - sink) / 20.0) if need > sink else min(0.6, (sink - need) / 9.0)
        wobble = (1.0 - body.skill) * 0.10 * math.sin(T.hazard * 1.3 + leg.i)
        return Order(look=math.atan2(to[0] - pos[0], to[2] - pos[2]) + wobble, pitch=pitch,
                     letgo=last and away < 1.5 and pos[1] - to[1] < 6.0, say="flying through the bells" if len(way) > 3 else "gliding")


# ================================================================= the mill
@register
class Gearwheel(Machine):
    """``p`` the middle of its top, ``r`` round, ``th`` thick, turning ``w``
    radians a second and everybody on it with it."""

    kind = "davinci_gear"
    events = {"ride": "dv_spins"}
    tests = (("the gears carry racers round", ("dv_spins",)),)

    def setup(self) -> None:
        self.bodies = 1
        r, th = self.s["r"], self.s["th"]
        # (a disc is as good as square to the world whichever way it is turned:
        # five boxes that fit in it)
        self.boxes = [[0.0, 0.0, round(2.0 * r * math.cos(a), 3), round(2.0 * r * math.sin(a), 3), -th, 0.0]
                      for a in (0.2, 0.46, math.pi / 4.0, math.pi / 2.0 - 0.46, math.pi / 2.0 - 0.2)]

    def cycle(self) -> float:
        return 2.0 * math.pi / abs(self.s["w"])

    def pose(self, k: int, t: float):
        x, y, z = self.s["p"]
        return x, y, z, wrap(float(self.s.get("ph", 0.0)) + self.s["w"] * t)

    def shapes(self, k: int, t: float):
        return self.boxes


@register
class Helix(Machine):
    """``pts`` the line its pockets' tops follow (``cum``: how far along each
    point is) at ``v``, ``n`` of them evenly spread, each ``size`` ``[w, th,
    d]``; from ``fit[0]`` to ``fit[1]`` along it one can be stood on."""

    kind = "davinci_helix"
    events = {"ride": "dv_lifts"}
    tests = (("the water-screw carries racers up", ("dv_lifts",)),)
    stay = 0.3

    def setup(self) -> None:
        self.bodies = int(self.s["n"])
        self.length = float(self.s["cum"][-1])

    def cycle(self) -> float:
        return self.length / self.s["v"]

    def place(self, k: int, t: float) -> float:
        return (self.s["v"] * t + k * self.length / self.bodies) % self.length

    def pose(self, k: int, t: float):
        x, y, z = along(self.s["pts"], self.s["cum"], self.place(k, t))
        return x, y, z, 0.0

    def shapes(self, k: int, t: float):
        w, th, d = self.s["size"]
        return ((0.0, 0.0, w, d, -th, 0.0),)

    def footing(self, k: int, t: float) -> bool:
        return self.s["fit"][0] <= self.place(k, t) <= self.s["fit"][1]

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """On to whichever pocket comes out, up with it -- a quick one hops on
        ahead -- and off at the top."""
        if leg.home(body, T):
            return Order(done=True)
        a, b, pos, t = leg.start(T), leg.goal(T), body.pos, self.t(T)
        if body.airborne:
            to = leg.memo.get("hop")
            if to is not None:
                x, y, z, _ = self.pose(to, t)
                return Order(to=[x, y, z], say="hopping up the water-screw")
            return Order(to=[pos[0] + (b[0] - pos[0]) * 0.2, pos[1], pos[2] + (b[2] - pos[2]) * 0.2])
        leg.memo["hop"] = None
        if body.on is not None and body.on[0] == self.id:
            k = body.on[1]
            s = self.place(k, t)
            x, y, z, _ = self.pose(k, t)
            if s > self.s["fit"][1] - 2.0:
                return Order(to=b, say="stepping off the water-screw")
            ahead = (k + 1) % self.bodies
            if s > self.s["fit"][0] + 7.0 and self.footing(ahead, t) and body.chance() < 0.10 * body.skill * body.skill:
                leg.memo["hop"] = ahead
                x, y, z, _ = self.pose(ahead, t)
                return Order(to=[x, y, z], jump=True, say="hopping up the water-screw")
            return Order(to=[x, y, z] if math.hypot(x - pos[0], z - pos[2]) > 0.5 else None, say="riding the water-screw")
        if pos[1] < a[1] - 6.0 or flat(a, pos) > 60.0 or leg.age > 40.0:
            return Order(lost=True)
        if pos[1] > (a[1] + b[1]) / 2.0:
            return Order(to=b)
        return Order(to=[self.s["pts"][1][0], pos[1], self.s["pts"][1][2]], say="stepping on to the water-screw")


# ========================================================== the great crossbow
@register
class Bow(Machine):
    """``p`` the middle of its sling and ``r`` half as wide as that is: whoever
    steps in is held there for ``fuse`` seconds and then shot to ``land`` in
    ``secs``, under ``g`` of the usual gravity."""

    kind = "davinci_bow"
    clock = "hazard"
    events = {"loose": "dv_shots", "seat": "dv_seats"}
    tests = (("the great crossbow shoots racers over the town", ("dv_shots",)),)

    def cycle(self) -> float:
        return 3.0

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        s, pos, mem = self.s, body.pos, body.of(self)
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        x, y, z = s["p"]
        if mem["cool"] > 0.0 or abs(pos[0] - x) > s["r"] or abs(pos[2] - z) > s["r"] or not -1.0 < pos[1] - y < 2.5:
            mem["t"] = 0.0
            return None
        first = not mem.get("t")
        mem["t"] = mem.get("t", 0.0) + dt
        if mem["t"] >= s["fuse"]:
            mem["t"], mem["cool"] = 0.0, 2.0
            vx, vy, vz = thrown(pos, s["land"], s["secs"], s["g"], dt)
            return {"fling": (vx, vy, vz, s["secs"] + 0.3), "g": s["g"], "legs": 0.1, "e": "loose"}
        fx: Dict[str, Any] = {"push": ((x - pos[0]) * 5.0, (z - pos[2]) * 5.0), "legs": 0.0}
        if first:
            fx["e"] = "seat"
        return fx

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if leg.home(body, T, 3.0):
            return Order(done=True)
        pos, b = body.pos, leg.goal(T)
        if body.fling is not None:
            leg.memo["shot"] = True
        if leg.memo.get("shot"):
            if not body.airborne and leg.down > 0.4 and (flat(b, pos) > 24.0 or pos[1] < b[1] - 6.0):
                return Order(lost=True)
            return Order(to=b, say="flying off the great crossbow")
        if not body.airborne and (flat(leg.start(T), pos) > 14.0 or leg.age > 20.0):
            return Order(lost=True)
        return Order(to=self.s["p"], say="climbing into the great crossbow")


# ================================================= the figure in the square
@register
class Figure(Machine):
    """The figure standing in a gate across the way (which runs along x), its
    feet at ``p``: ``mode`` "legs" -- its hips ``h`` up, its legs ``r`` long and
    ``th`` round, together and then ``foot`` apart by turns, every ``period`` --
    or "wheel" -- ``n`` limbs ``r`` long about a middle ``h`` up, turning ``w``
    radians a second.  ``d`` is half as thick as it is, through."""

    kind = "davinci_figure"
    events = {"limb": "dv_limbs"}
    tallies = ("dv_through",)
    tests = (("the figure's limbs catch racers, or let them through", ("dv_limbs", "dv_through")),)
    KEYS = ((0.0, 0.0), (0.36, 0.0), (0.47, 1.0), (0.89, 1.0), (1.0, 0.0))

    def cycle(self) -> float:
        s = self.s
        return float(s["period"]) if s["mode"] == "legs" else 2.0 * math.pi / (abs(s["w"]) * s["n"])

    def spread(self, t: float) -> float:
        return keyed(self.KEYS, phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))))

    def limbs(self, t: float) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
        """Its limbs as lines across the gate: (z, y) from its foot."""
        s = self.s
        if s["mode"] == "legs":
            out = 1.5 + self.spread(t) * s["foot"]
            drop = math.sqrt(max(1.0, s["r"] ** 2 - (out - 1.2) ** 2))
            return [((side * 1.2, s["h"]), (side * out, s["h"] - drop)) for side in (-1.0, 1.0)]
        rows = []
        for k in range(int(s["n"])):
            a = float(s.get("ph", 0.0)) + s["w"] * t + 2.0 * math.pi * k / s["n"]
            rows.append(((0.0, s["h"]), (math.sin(a) * s["r"], s["h"] - math.cos(a) * s["r"])))
        return rows

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        d, r = self.s["d"] + 3.0, self.s["r"] + 5.0
        return [x - d, x + d, y - 2.0, y + self.s["h"] + self.s["r"] + 2.0, z - r, z + r]

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        s, pos, mem = self.s, body.pos, body.of(self)
        mem["cool"] = max(0.0, mem.get("cool", 0.0) - dt)
        dx = pos[0] - s["p"][0]
        if abs(dx) > s["d"] + HALF_W:
            if mem.get("in"):
                mem["in"] = False
                return {"tally": "dv_through"}
            return None
        if mem["cool"] > 0.0:
            return None
        mem["in"] = True
        z, y = pos[2] - s["p"][2], pos[1] - s["p"][1]
        for a, b in self.limbs(t):
            for up in (0.5, 2.0, 3.5, 5.0):
                if _gap(z, y + up, a, b) < s["th"] + 0.7:
                    mem["cool"], mem["in"] = 0.8, False
                    return {"knock": (1.0 if dx >= 0.0 else -1.0, 0.0, s.get("force", 26.0), 13.0), "e": "limb"}
        return None


# ======================================================= the parchment gallery
@register
class Ink(Machine):
    """``steps`` ``[x, y, z, w, d]`` that the quill draws ``tau`` apart, in
    order, every ``period``; each holds for ``hold`` seconds and has faded."""

    kind = "davinci_ink"
    clock = "beat"
    events = {"ride": "dv_ink"}
    tests = (("racers run on the ink as it is drawn", ("dv_ink",)),)
    stay = 0.3

    def setup(self) -> None:
        self.bodies = len(self.s["steps"])

    def age(self, k: int, t: float) -> float:
        """How long ago step ``k`` was last drawn."""
        return (t + float(self.s.get("ph", 0.0)) - k * self.s["tau"]) % float(self.s["period"])

    def pose(self, k: int, t: float):
        if self.age(k, t) > self.s["hold"]:
            return None
        x, y, z = self.s["steps"][k][:3]
        return x, y, z, 0.0

    def shapes(self, k: int, t: float):
        _, _, _, w, d = self.s["steps"][k]
        return ((0.0, 0.0, w, d, -0.8, 0.0),)

    def footing(self, k: int, t: float) -> bool:
        return self.age(k, t) < self.s["hold"] - 0.4

    def under(self, pos: Sequence[float]) -> int:
        """The step a body is on or over, or the last one it has passed (-1
        before the first)."""
        steps = self.s["steps"]
        ax = 0 if abs(steps[-1][0] - steps[0][0]) > abs(steps[-1][2] - steps[0][2]) else 2
        way = 1.0 if steps[-1][ax] > steps[0][ax] else -1.0
        k = -1
        for j, q in enumerate(steps):
            if (pos[ax] - q[ax]) * way > -q[3 if ax == 0 else 4] / 2.0:
                k = j
        return k

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Away as the quill sets off, and after it at a run -- never on to a
        step that will not be there."""
        if leg.home(body, T):
            return Order(done=True)
        a, b, pos, t = leg.start(T), leg.goal(T), body.pos, self.t(T)
        rate, hold = T.rate(self.clock), self.s["hold"]
        if leg.stage == "wait":
            off = flat(a, pos)
            if not body.airborne and (off > 9.0 or abs(a[1] - pos[1]) > 4.0):
                return Order(lost=True)
            if off > 0.9 or body.airborne:
                return Order(to=a)
            since = self.age(0, t)
            if "late" not in leg.memo:
                # (a clumsy one sets off when the ink is already fading)
                leg.memo["late"] = hold * 0.55 if body.chance() < (1.0 - body.skill) * 0.22 else 0.15
            late = leg.memo["late"]
            if not late <= since <= late + 0.5:
                return Order(say="waiting for the quill")
            leg.set("run")
        if not body.airborne and leg.down > 0.3 and pos[1] < min(a[1], b[1]) - 5.0:
            return Order(lost=True)
        if leg.back_to_wait(body, T):
            leg.memo.pop("late", None)
            return Order(to=a)
        if leg.age > 25.0:
            return Order(lost=True)
        k = self.under(pos)
        if k + 1 < self.bodies:
            x, y, z, w, d = self.s["steps"][k + 1]
            reach = max(0.0, math.hypot(x - pos[0], z - pos[2]) - min(w, d) / 2.0 - 1.0) / RUN
            there = self.age(k + 1, t + reach * rate)
            if there > hold - 0.05 or (there > self.s["period"] - 0.05):
                if k < 0:
                    leg.set("wait")
                    leg.memo.pop("late", None)
                    return Order(to=a)
                x, y, z = self.s["steps"][k][:3]
                return Order(to=[x, y, z], say="waiting for the ink")
        return Order(to=b, say="running after the quill")


# ============================================================ the great bird
@register
class Bird(Machine):
    """``segs`` ``[x, y, z, l, w]`` the boards along its back (their tops'
    middles, how long and how wide), tail first; the wings beat every
    ``period``: it heaves by ``heave``, and for the first ``gust`` of the beat
    they throw a wind along its back (toward its tail, at ``push``, off your
    feet at ``lift``).  Behind one of its ``walls`` ``[seg, off, w]`` -- wicker
    screens standing on its back -- there is none."""

    kind = "davinci_bird"
    clock = "beat"
    events = {"gust": "dv_gusts", "ride": "dv_backs"}
    tallies = ("dv_lee", "dv_clean")
    tests = (("racers run along the great bird's back", ("dv_backs",)),
             ("its wings blow racers back, or find them behind a screen", ("dv_gusts", "dv_lee")))
    LEE = 5.4                   # how far behind a screen it is still

    def setup(self) -> None:
        segs = self.s["segs"]
        self.bodies = len(segs)
        self.x0 = min(q[0] - q[3] / 2.0 for q in segs)
        self.x1 = max(q[0] + q[3] / 2.0 for q in segs)

    def beat(self, t: float) -> float:
        """How far through a wingbeat they are: down from 0, up from 0.4."""
        return phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)))

    def heave(self, k: int, t: float) -> float:
        x = self.beat(t)
        return self.s["heave"] * math.sin(2.0 * math.pi * (x - 0.05)) + 0.22 * math.sin(2.0 * math.pi * (x - k * 0.09))

    def pose(self, k: int, t: float):
        x, y, z = self.s["segs"][k][:3]
        return x, y + self.heave(k, t), z, 0.0

    def shapes(self, k: int, t: float):
        _, _, _, length, width = self.s["segs"][k]
        rows = [(0.0, 0.0, length, width, -1.4, 0.0)]
        for seg, off, w in self.s["walls"]:
            if seg == k:
                rows.append((length / 2.0 - 0.5, off, 0.8, w, 0.0, 5.0))
        return rows

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "gust":
            player.extra["dv_bird"] = "blown"

    def tick(self, dt: float, moment: float) -> None:
        """Who gets from its tail to past its neck without being blown about."""
        for p in self.w.playing():
            x, y, z = p.pos
            if abs(z - self.s["segs"][0][2]) > 9.0 or y < self.s["segs"][0][1] - 4.0:
                continue
            if x < self.x0 + 6.0:
                p.extra["dv_bird"] = "on"
            elif self.x1 + 2.0 < x < self.x1 + 16.0 and p.extra.pop("dv_bird", "") == "on":
                self.count("dv_clean")
                self.w.badge(p, "ss_davinci_beats")

    def blowing(self, t: float) -> float:
        """How hard the wings are blowing, 0 to 1."""
        x = self.beat(t) / self.s["gust"]
        return math.sin(x * math.pi) ** 0.5 if 0.0 < x < 1.0 else 0.0

    def lee(self, pos: Sequence[float]) -> bool:
        for seg, off, w in self.s["walls"]:
            x, _, z, length, _ = self.s["segs"][seg]
            if -0.5 <= x + length / 2.0 - 0.5 - pos[0] <= self.LEE and abs(pos[2] - z - off) <= w / 2.0 + 0.2:
                return True
        return False

    def extent(self) -> List[float]:
        segs = self.s["segs"]
        z = segs[0][2]
        return [self.x0 - 1.0, self.x1 + 1.0, min(q[1] for q in segs) - 3.0, max(q[1] for q in segs) + 14.0, z - 9.0,
                z + 9.0]

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        blow, pos, mem = self.blowing(t), body.pos, body.of(self)
        if blow <= 0.0:
            mem["hit"] = mem["safe"] = False
            return None
        if not self.x0 <= pos[0] <= self.x1 or abs(pos[2] - self.s["segs"][0][2]) > 7.0:
            return None
        if self.lee(pos):
            if not mem.get("safe") and not body.airborne:
                mem["safe"] = True
                return {"tally": "dv_lee"}
            return None
        fx: Dict[str, Any] = {"push": (-self.p("push") * blow, 0.0)}
        if not mem.get("hit"):
            mem["hit"] = True
            fx["e"] = "gust"
            if not body.airborne:
                fx["vy"] = self.p("lift")
        return fx


# ================================================================== eureka!
@register
class Sketch(Machine):
    """``steps`` ``[x, y, z, w, d]`` in golden ink, there while the twist is on."""

    kind = "davinci_sketch"
    clock = "hazard"
    events = {"ride": "dv_golden"}

    def setup(self) -> None:
        self.bodies = len(self.s["steps"])

    def cycle(self) -> float:
        return 2.0

    def pose(self, k: int, t: float):
        x, y, z = self.s["steps"][k][:3]
        return x, y, z, 0.0

    def shapes(self, k: int, t: float):
        _, _, _, w, d = self.s["steps"][k]
        return ((0.0, 0.0, w, d, -0.7, 0.0),)


@sm.twist
class Eureka(sm.Twist):
    """What it does is in the course's numbers (the clocks, the gliders' own
    ``twist`` and the golden steps); this only counts it."""

    kind = "eureka"
    tallies = ("dv_eurekas",)
    tests = (("EUREKA! comes round", ("dv_eurekas",)),)

    def on(self, moment: float) -> None:
        self.w.counts["dv_eurekas"] = self.w.counts.get("dv_eurekas", 0) + 1


# ================================================================ the keeper
@register
class Keeper(Machine):
    """``roofs`` ``[x0, x1, z0, z1, y]`` that are no way on: whoever stands on
    one for a moment is fetched back to their checkpoint.  ``dome`` ``[x, z,
    foot, rise, r, top]``: whoever comes down on its tiles slides off them.
    ``belfry`` ``[x0, x1, y0, y1, z0, z1]``: it sees who flies through that."""

    kind = "davinci_keeper"
    clock = "hazard"
    events = {"shoo": "dv_shoos", "slide": "dv_slides"}
    tallies = ("dv_bells",)

    def cycle(self) -> float:
        return 2.0

    def extent(self) -> List[float]:
        rows = self.s["roofs"]
        x, z, foot, _, r, top = self.s["dome"]
        r += 6.0
        return [min([q[0] for q in rows] + [x - r]), max([q[1] for q in rows] + [x + r]),
                min([q[4] for q in rows] + [foot]) - 2.0, max([q[4] for q in rows] + [top]) + 2.0,
                min([q[2] for q in rows] + [z - r]), max([q[3] for q in rows] + [z + r])]

    def tick(self, dt: float, moment: float) -> None:
        """Through the belfry on a wing: in at one side and out at another."""
        w, box = self.w, self.s["belfry"]
        for p in w.playing():
            if "ss_glide" not in p.extra:
                continue
            x, y, z = p.pos
            inside = box[0] <= x <= box[1] and box[2] <= y <= box[3] and box[4] <= z <= box[5]
            if inside:
                p.extra["dv_belfry"] = moment
            elif moment - p.extra.get("dv_belfry", -99.0) < 1.0:
                p.extra.pop("dv_belfry", None)
                self.count("dv_bells")
                w.badge(p, "ss_davinci_bells")
                w._event("ss_davinci_bells", p, p.team)

    def shell(self, pos: Sequence[float]) -> Optional[Tuple[float, float]]:
        """On the dome's tiles: the way down them (x, z)."""
        x, z, foot, rise, r, top = self.s["dome"]
        y = pos[1] - foot
        if not -1.0 <= y <= top - foot:
            return None
        out = r * math.sqrt(max(0.0, 1.0 - (max(0.0, y) / rise) ** 2))
        best = (-1e9, 0.0, 0.0)
        for k in range(8):
            nx, nz = math.sin(k * math.pi / 4.0), math.cos(k * math.pi / 4.0)
            d = (pos[0] - x) * nx + (pos[2] - z) * nz
            if d > best[0]:
                best = (d, nx, nz)
        return (best[1], best[2]) if best[0] - out < 0.9 else None

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        pos, mem = body.pos, body.of(self)
        at = self.shell(pos)
        if at is not None:
            fx: Dict[str, Any] = {"push": (at[0] * 26.0, at[1] * 26.0), "vy": -20.0, "g": 0.0, "legs": 0.15}
            if mem.get("quiet", 0.0) <= 0.0:
                fx["e"] = "slide"
            mem["quiet"] = 2.0
            return fx
        mem["quiet"] = max(0.0, mem.get("quiet", 0.0) - dt)
        if not body.airborne:
            for x0, x1, z0, z1, y in self.s["roofs"]:
                if x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and abs(pos[1] - y) < 1.0:
                    mem["on"] = mem.get("on", 0.0) + dt
                    if mem["on"] > 0.55:
                        mem["on"] = 0.0
                        return {"back": True, "e": "shoo"}
                    return None
        mem["on"] = 0.0
        return None


# ===================================================== the bots' other ways
class SideLeg(Leg):
    """A bot off the line, on one of the ways round: it runs its marks one
    after another as the line's own are run."""

    def __init__(self, machine: "Lines", route: Sequence[Dict[str, Any]], i: int, line: Dict[str, Any]):
        super().__init__(machine.course, route, i)
        self.machines = [machine]
        self.line = line
        self.stage = "join"
        self.j = 0
        self.sub: Optional[Leg] = None
        self.best = 1e9
        self.stuck = 0.0


@register
class Lines(Machine):
    """``lines``: ways round that are not the line.  Each has ``marks`` as the
    line's own are, the ``rect`` and heights (``y0``, ``y1``) it is taken from,
    the checkpoint it comes ``after``, how many in a hundred take it
    (``odds``), and ``tw`` if it is only there while the twist is on."""

    kind = "davinci_lines"
    clock = "hazard"
    events = {}

    def cycle(self) -> float:
        return 2.0

    def extent(self) -> List[float]:
        return [0.0, 0.0, -1e6, -1e6, 0.0, 0.0]        # (it does nothing to a body)

    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        if w is None or w.phase != "active":
            return
        for p in w.playing():
            brain = p.brain
            if brain is None or brain.airborne or p.extra.get("ss_done") is not None or p.extra.get("ss_ride"):
                continue
            mind = w._mind(p)
            if isinstance(mind.get("leg"), SideLeg):
                continue
            x, y, z = p.pos
            for n, line in enumerate(self.s["lines"]):
                if line["after"] != int(p.extra.get("ss_cp", 0)) or not line["y0"] <= y <= line["y1"]:
                    continue
                x0, x1, z0, z1 = line["rect"]
                if not (x0 <= x <= x1 and z0 <= z <= z1):
                    continue
                if line.get("tw") and not (self.twisted and w.twist["until"] - moment > line["tw"]):
                    continue
                tried = mind.setdefault("dv_tried", {})
                if tried.get(n, 0.0) > moment:
                    continue
                tried[n] = moment + (4.0 if line["odds"] >= 100 else 25.0)
                if brain.rng.random() * 100.0 >= line["odds"]:
                    continue
                w.counts["dv_ways"] = w.counts.get("dv_ways", 0) + 1
                mind["leg"] = SideLeg(self, w.route, max(0, min(len(w.route) - 2, int(mind.get("i", 0)))), line)
                mind["i"] = mind["leg"].i
                break

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        if not isinstance(leg, SideLeg):
            return None
        marks, pos = leg.line["marks"], body.pos
        if leg.age > 60.0:
            return Order(lost=True)
        if leg.stage == "join":
            # over to where it starts (up on to it, if that is what it takes)
            a = self.course.live(marks[0], T)
            away = flat(a, pos)
            if away < 1.2 and abs(a[1] - pos[1]) < 1.6 and not body.airborne:
                leg.set("side")
            elif leg.age > 12.0 or pos[1] < a[1] - 9.0:
                return Order(lost=True)
            else:
                if away < leg.best - 0.4:
                    leg.best, leg.stuck = away, 0.0
                else:
                    leg.stuck += dt
                hop = not body.airborne and (0.5 < leg.stuck < 0.6 or (a[1] - pos[1] > 2.2 and away < 6.5))
                to = a
                if leg.stuck > 0.9:
                    # something in the way: round it, one side and then the other
                    side = 5.0 if int(leg.stuck / 0.9) % 2 else -5.0
                    to = [pos[0] + (a[0] - pos[0]) / away * 2.0 - (a[2] - pos[2]) / away * side, a[1],
                          pos[2] + (a[2] - pos[2]) / away * 2.0 + (a[0] - pos[0]) / away * side]
                    if leg.stuck > 3.7:
                        leg.stuck, leg.best = 0.0, 1e9
                return Order(to=to, jump=hop, say=leg.line.get("say", "going the other way round"))
        if leg.sub is None:
            leg.sub = Leg(self.course, marks, leg.j)
        order = self.course.drive(leg.sub, body, dt)
        if order.lost:
            return order
        if order.done:
            leg.sub = None
            leg.j += 1
            if leg.j + 1 >= len(marks):
                return Order(lost=True)          # back on the line: from the mark it is nearest
            return Order(to=self.course.live(marks[leg.j], T))
        return order
