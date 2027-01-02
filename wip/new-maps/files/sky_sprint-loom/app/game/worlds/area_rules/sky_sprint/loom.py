"""The Great Loom's own machines (the place: app/game/maps/events/sky_sprint/
loom.py; the browser's half of each: static/js/worlds/sky_sprint/loom.js --
keep the two in step).

  **loom_belt**     cloth that is moving underfoot, or a drum turning
  **loom_heddles**  a floor of bars that dips in a wave, one after another:
                    run with it
  **loom_beater**   a comb with doors in it that comes forward with a thump
                    and throws whoever is in front of it up the cloth
  **loom_yarn**     balls of yarn rolling across, a lane each (and, in double
                    time, golden shuttles)
  **loom_dip**      vats: fall in and they spit you out, dyed
  **loom_skein**    wet skeins swinging from a beam
  **loom_needle**   the sewing machine's needle: left, right, left
  **loom_cards**    a floor of punched cards that runs at you, holes and all
  **loom_stab**     a needle coming through the tapestry from behind
  **loom_catch**    where each stretch of the course is lost, and who has
                    earned the loom's two badges

Double time needs nothing of its own but its row in the tests: the clocks
run faster and the golden shuttles are ``tw``.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ... import sky_machines as sm
from ...sky_machines import (GRAVITY, HALF_D, HALF_W, HEIGHT, RUN, TICK, Clocks, Leg, Machine, Order, flat, keyed, phase,
                            register, smooth)
from ...sky_machines_stock import Slats, Stamp


def _in(rect: Sequence[float], x: float, z: float, pad: float = 0.0) -> bool:
    return rect[0] - pad <= x <= rect[1] + pad and rect[2] - pad <= z <= rect[3] + pad


def _through(machine: Machine, leg: Leg, body, T: Clocks, paces: Sequence[float]) -> bool:
    """Would a run along ``leg`` be clear of ``machine`` at every one of these
    paces?  (What it is run on may be moving: both ways of that.)"""
    for pace in paces:
        ghost = sm.Body()
        run = leg.way(body, T, pace)
        for tau, pos, air in run + [(run[-1][0] + TICK * j, run[-1][1], False) for j in range(1, 5)]:
            ghost.pos, ghost.airborne = pos, air
            fx = machine.touch(ghost, machine.t(T.ahead(tau)), TICK)
            if fx and (fx.get("knock") or fx.get("back") or fx.get("fling")):
                return False
    return True


# ==================================================================== the belt
@register
class LoomBelt(Machine):
    """``rect`` at ``y`` that carries whoever stands on it along at ``v``.
    (``drum``, ``cloth`` and ``seam`` are how it looks.)"""

    kind = "loom_belt"
    tallies = ("loom_carried",)
    tests = (("the drums and the cloth carry racers along", ("loom_carried",)),)
    slack = 2.6

    def extent(self) -> List[float]:
        r, y = self.s["rect"], self.s["y"]
        return [r[0] - 1.0, r[1] + 1.0, y - 2.0, y + 3.0, r[2] - 1.0, r[3] + 1.0]

    def on_it(self, body) -> bool:
        pos = body.pos
        return not body.airborne and _in(self.s["rect"], pos[0], pos[2]) and abs(pos[1] - self.s["y"]) < 0.6

    def touch(self, body, t: float, dt: float):
        mem = body.of(self)
        if not self.on_it(body):
            mem["on"] = False
            return None
        v = self.p("v")
        fx: Dict[str, Any] = {"push": (v[0], v[1])}
        if not mem.get("on"):
            mem["on"] = True
            fx["tally"] = "loom_carried"
        return fx

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True


# ================================================================= the heddles
@register
class LoomHeddles(Slats):
    """Slats (see the stock ones) whose bars go down and come up one after
    another, each ``lag`` of the ``period`` behind the last: the wave runs up
    the loom at about a racer's pace, so whoever sets off as the first bar
    comes level has a floor all the way."""

    kind = "loom_heddles"
    events = {"ride": "loom_heddled", "shove": "loom_heddled"}
    tests = (("racers cross the heddles", ("loom_heddled",)),)

    def offset(self, k: int, t: float) -> float:
        s = self.s
        x = phase(t, float(s["period"]), float(s.get("ph", 0.0))) - s["slats"][k][4] * s["lag"]
        return keyed(self.p("keys"), x % 1.0)

    def footing(self, k: int, t: float) -> bool:
        return abs(self.offset(k, t)) < 0.6

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        """Is there a level bar under every step of the way, at a run and a
        little under one?"""
        rate = T.rate(self.clock)
        half = self.s["slats"][0][2] / 2.0
        for pace in (RUN, RUN * 0.88):
            for k, (x, _, _, _, _) in enumerate(self.s["slats"]):
                for edge in (-half, half):
                    away = max(0.0, x + edge - body.pos[0])
                    if abs(self.offset(k, self.t(T) + away / pace * rate)) > 0.3:
                        return False
        return True

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Up to the edge, abreast of whoever else is waiting, and over it
        with the wave, straight ahead."""
        a, b, pos = leg.start(T), leg.goal(T), body.pos
        lane = leg.memo.get("lane")
        if lane is None:
            lane = leg.memo["lane"] = a[2] + (body.chance() - 0.5) * 11.0
        if pos[1] < a[1] - 9.0 or abs(pos[2] - lane) > 14.0:
            return Order(lost=True)
        if leg.stage == "wait":
            at = [a[0], a[1], lane]
            if body.airborne or pos[0] > a[0] + 1.6 or abs(pos[0] - a[0]) + abs(pos[2] - lane) > 1.4:
                return Order(to=at)
            if not self.clear(leg, body, T):
                return Order(say="waiting for the wave")
            leg.set("go")
        if pos[0] > b[0] - 1.0 and not body.airborne and abs(pos[1] - b[1]) < 1.0:
            return Order(done=True)
        if leg.age > 5.0:
            leg.set("wait") if pos[0] < a[0] + 2.0 else None
            if leg.age > 9.0:
                return Order(lost=True)
        return Order(to=[b[0] + 1.0, b[1], lane], say="running with the wave")


# ================================================================== the beater
@register
class LoomBeater(Machine):
    """A comb across the way at ``p`` (its foot's middle, pulled back), ``half``
    as wide, ``h`` high and ``th`` thick, that slides ``reach`` along +x and
    back every ``period``.  ``doors`` ``[z0, z1]`` from its middle are open to
    ``dh``.  Whoever is right in front of its bars as it lands is thrown
    along by ``fling`` (along, up, seconds)."""

    kind = "loom_beater"
    events = {"beat": "loom_beaten", "shove": "loom_shoved"}
    tallies = ("loom_doors",)
    tests = (("the beater throws racers up the cloth, or they slip through its doors",
              ("loom_beaten", "loom_shoved", "loom_doors")),)
    PULL, HIT, HOLD = 0.50, 0.60, 0.70

    def setup(self) -> None:
        self.bodies = 1
        s = self.s
        rows, z = [], -s["half"]
        for z0, z1 in sorted(s["doors"]):
            rows.append([0.0, (z + z0) / 2.0, s["th"], z0 - z, 0.12, s["h"]])
            rows.append([0.0, (z0 + z1) / 2.0, s["th"], z1 - z0, s["dh"], s["h"]])
            z = z1
        rows.append([0.0, (z + s["half"]) / 2.0, s["th"], s["half"] - z, 0.12, s["h"]])
        self.rows = rows

    def out(self, t: float) -> float:
        """How far forward it is, 0 to 1."""
        x = phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)))
        if x < self.PULL:
            return 0.0
        if x < self.HIT:
            f = (x - self.PULL) / (self.HIT - self.PULL)
            return f * f
        if x < self.HOLD:
            return 1.0
        return 1.0 - smooth((x - self.HOLD) / (1.0 - self.HOLD))

    def pose(self, k: int, t: float):
        x, y, z = self.s["p"]
        return x + self.s["reach"] * self.out(t), y, z, 0.0

    def shapes(self, k: int, t: float):
        return self.rows

    def extent(self) -> List[float]:
        (x, y, z), s = self.s["p"], self.s
        return [x - 4.0, x + s["reach"] + 6.0, y - 2.0, y + s["h"] + 2.0, z - s["half"] - 2.0, z + s["half"] + 2.0]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        x = self.s["p"][0] + s["reach"] * self.out(t)
        off = pos[2] - s["p"][2]
        at = phase(t, float(s["period"]), float(s.get("ph", 0.0)))
        door = any(z0 + HALF_D * 0.6 <= off <= z1 - HALF_D * 0.6 for z0, z1 in s["doors"])
        if door and abs(pos[0] - x) < 1.2 and abs(pos[1] - s["p"][1]) < 6.0:
            if not mem.get("in"):
                mem["in"] = True
                return {"tally": "loom_doors"}
            return None
        mem["in"] = False
        gap = pos[0] - x - s["th"] / 2.0 - HALF_W
        if door or abs(off) > s["half"] or not -0.8 < gap < 1.6 or not self.HIT - 0.035 <= at <= self.HIT + 0.05 or \
                not -0.5 < pos[1] - s["p"][1] < 7.0:
            return None
        vx, up, seconds = s["fling"]
        return {"fling": (vx, up, 0.0, seconds), "legs": 0.5, "e": "beat"}


# ==================================================== balls of yarn, skeins, needles
@register
class LoomYarn(Machine):
    """A ball let go at ``a`` every ``period`` that reaches ``b`` ``travel``
    later (feet heights; ``r`` round): jump it, or be bowled over."""

    kind = "loom_yarn"
    clock = "laser"
    events = {"bowled": "loom_bowled"}
    tallies = ("loom_hopped",)
    tests = (("the kitten's balls of yarn bowl racers over, or get dodged", ("loom_bowled", "loom_hopped")),)

    def ball(self, t: float) -> Optional[List[float]]:
        """Its middle, or None while there is none about."""
        s = self.s
        u = ((t + s.get("ph", 0.0)) % s["period"]) / s["travel"]
        if u > 1.0:
            return None
        a, b = s["a"], s["b"]
        return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + s["r"], a[2] + (b[2] - a[2]) * u]

    def extent(self) -> List[float]:
        a, b, r = self.s["a"], self.s["b"], self.s["r"] + 3.0
        return [min(a[0], b[0]) - r, max(a[0], b[0]) + r, min(a[1], b[1]) - 3.0, max(a[1], b[1]) + 2.0 * r + 2.0,
                min(a[2], b[2]) - r, max(a[2], b[2]) + r]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        c = self.ball(t)
        a, b, r = s["a"], s["b"], s["r"]
        if c is not None and pos[1] < c[1] + r * 0.86 and pos[1] + HEIGHT > c[1] - r and \
                math.hypot(pos[0] - c[0], pos[2] - c[2]) < r + 1.0:
            d = math.hypot(b[0] - a[0], b[2] - a[2]) or 1.0
            return {"knock": ((b[0] - a[0]) / d, (b[2] - a[2]) / d, 32.0, 15.0), "e": "bowled"}
        d2 = (b[0] - a[0]) ** 2 + (b[2] - a[2]) ** 2
        u = ((pos[0] - a[0]) * (b[0] - a[0]) + (pos[2] - a[2]) * (b[2] - a[2])) / max(1e-6, d2)
        lane = 0.0 <= u <= 1.0 and math.hypot(pos[0] - a[0] - (b[0] - a[0]) * u, pos[2] - a[2] - (b[2] - a[2]) * u) < r + 1.0
        if lane and not mem.get("lane"):
            mem["lane"] = True
            return {"tally": "loom_hopped"}
        mem["lane"] = lane
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return _through(self, leg, body, T, (15.0, 19.0, RUN, 27.0))

    def steer(self, leg: Leg, body, T: Clocks, order: Order) -> Order:
        """Over it, if it is on you after all."""
        if leg.stage == "go" and not body.airborne and order.to is not None:
            c = self.ball(self.t(T.ahead(0.24)))
            if c is not None and math.hypot(body.pos[0] - c[0], body.pos[2] - c[2]) < self.s["r"] + 1.6 and \
                    body.chance() < 0.5 + 0.5 * body.skill:
                order.jump = True
        return order


@register
class LoomSkein(Machine):
    """A wet skein on a cord ``len`` long from ``p``, swinging along x by
    ``amp`` either way every ``period``; ``head`` its size."""

    kind = "loom_skein"
    events = {"slapped": "loom_slapped"}
    tallies = ("loom_slipped",)
    tests = (("the skeins slap racers, or get slipped past", ("loom_slapped", "loom_slipped")),)

    def swing(self, t: float) -> Tuple[float, float]:
        """Its angle, and which way it is going."""
        a = 2.0 * math.pi * (t / self.s["period"]) + self.s.get("ph", 0.0)
        return self.s["amp"] * math.sin(a), math.cos(a)

    def middle(self, t: float) -> List[float]:
        th, _ = self.swing(t)
        x, y, z = self.s["p"]
        return [x + math.sin(th) * self.s["len"], y - math.cos(th) * self.s["len"], z]

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        r = self.s["len"] * math.sin(self.s["amp"]) + self.s["head"][0] + 2.0
        return [x - r, x + r, y - self.s["len"] - self.s["head"][1], y, z - 6.0, z + 6.0]

    def touch(self, body, t: float, dt: float):
        pos, mem, h = body.pos, body.of(self), self.s["head"]
        c = self.middle(t)
        near = abs(pos[2] - c[2]) < h[2] / 2.0 + HALF_D
        if near and abs(pos[0] - c[0]) < h[0] / 2.0 + HALF_W and pos[1] < c[1] + h[1] / 2.0 and pos[1] + HEIGHT > c[1] - h[1] / 2.0:
            way = 1.0 if self.swing(t)[1] > 0.0 else -1.0
            return {"knock": (way, 0.0, 34.0, 15.0), "e": "slapped"}
        if near and not mem.get("near"):
            mem["near"] = True
            return {"tally": "loom_slipped"}
        mem["near"] = near
        return None


@register
class LoomNeedle(Stamp):
    """The sewing machine's needle: a stamp (see the stock one) with two spots
    side by side."""

    kind = "loom_needle"
    events = {"stamped": "loom_pricked"}
    tests = (("the needle pricks racers, or misses them", ("loom_pricked", "m_ducked")),)

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return _through(self, leg, body, T, (17.0, RUN, 28.0))


@register
class LoomStab(Machine):
    """A needle that comes through a wall at ``p`` along ``n``, ``reach`` out,
    ``w`` by ``h``: a wiggle first, then out, then back."""

    kind = "loom_stab"
    events = {"stabbed": "loom_stabbed"}
    tallies = ("loom_dodged",)
    tests = (("the embroiderer's needle catches racers, or misses them", ("loom_stabbed", "loom_dodged")),)
    keys = [[0.0, 0.0], [0.46, 0.0], [0.50, 0.10], [0.60, 0.10], [0.65, 1.0], [0.76, 1.0], [0.92, 0.0], [1.0, 0.0]]

    def out(self, t: float) -> float:
        return keyed(self.keys, phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0))))

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        r = self.s["reach"] + 3.0
        return [x - r, x + r, y - 3.0, y + self.s["h"] + 3.0, z - r, z + r]

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        nx, nz = s["n"]
        dx, dz = pos[0] - s["p"][0], pos[2] - s["p"][2]
        ahead, side = dx * nx + dz * nz, abs(dx * nz - dz * nx)
        half = HALF_W if abs(nx) > 0.5 else HALF_D
        across = HALF_D if abs(nx) > 0.5 else HALF_W
        lane = side < s["w"] / 2.0 + across and -1.0 < ahead < s["reach"] + half and \
            pos[1] < s["p"][1] + s["h"] and pos[1] + HEIGHT > s["p"][1]
        if lane and ahead - half < self.out(t) * s["reach"] and self.out(t) > 0.16:
            return {"knock": (nx, nz, 26.0, 13.0), "e": "stabbed"}
        if lane and not mem.get("lane"):
            mem["lane"] = True
            return {"tally": "loom_dodged"}
        mem["lane"] = lane
        return None


# ==================================================================== the vats
@register
class LoomDip(Machine):
    """``pools`` of dye: ``rect``, the height ``y`` you are in it under (down to
    ``y0``), ``to`` where it spits you out, ``n`` which dye."""

    kind = "loom_dip"
    events = {"dyed": "loom_dyed"}
    AIR = 1.15

    def extent(self) -> List[float]:
        pools = self.s["pools"]
        return [min(p["rect"][0] for p in pools) - 1.0, max(p["rect"][1] for p in pools) + 1.0,
                min(p["y0"] for p in pools) - 1.0, max(p["y"] for p in pools) + 1.0,
                min(p["rect"][2] for p in pools) - 1.0, max(p["rect"][3] for p in pools) + 1.0]

    def touch(self, body, t: float, dt: float):
        pos = body.pos
        for p in self.s["pools"]:
            if not _in(p["rect"], pos[0], pos[2]) or not p["y0"] <= pos[1] < p["y"]:
                continue
            to, air = p["to"], self.AIR
            up = (to[1] - pos[1]) / air + 0.5 * GRAVITY * (air + TICK)
            return {"fling": ((to[0] - pos[0]) / air, up, (to[2] - pos[2]) / air, air + 0.3), "legs": 0.0,
                    "e": "dyed", "n": p["n"]}
        return None


# =================================================================== the cards
@register
class LoomCards(Machine):
    """A floor over ``rect`` at ``y`` made of a chain of cards, each ``pitch``
    long, running along -z at ``v``.  ``punched`` says which of a card's
    ``cols`` columns are holes, card after card; a hole is ``hole`` (across,
    along), in the middle of its card.  Go through one and you are back."""

    kind = "loom_cards"
    events = {"ride": "loom_carded", "dropped": "loom_dropped"}
    tests = (("racers run the punched cards", ("loom_carded", "loom_dropped")),)
    GAP = 0.3

    def setup(self) -> None:
        s = self.s
        self.x0, self.x1, self.z0, self.z1 = s["rect"]
        self.col = (self.x1 - self.x0) / s["cols"]
        self.bodies = int(math.ceil((self.z1 - self.z0) / s["pitch"] - 1e-9)) + 1
        self.rows = [self._row(holes) for holes in s["punched"]]

    def _row(self, holes: Sequence[int]) -> List[List[float]]:
        """What is solid either side of a card's holes, across it."""
        half, w = (self.x1 - self.x0) / 2.0, self.s["hole"][0] / 2.0
        out, x = [], -half
        for c in sorted(holes):
            mid = -half + (c + 0.5) * self.col
            if mid - w - x > 0.05:
                out.append([x, mid - w])
            x = mid + w
        if half - x > 0.05:
            out.append([x, half])
        return out

    def cycle(self) -> float:
        return len(self.s["punched"]) * self.s["pitch"] / self.s["v"]

    def run(self, t: float) -> float:
        return self.s["v"] * t

    def number(self, k: int, t: float) -> int:
        """Which card of the chain body ``k`` is."""
        last = int(math.ceil(self.run(t) / self.s["pitch"])) - 1
        return last - (last - k) % self.bodies

    def pose(self, k: int, t: float):
        j = self.number(k, t)
        z = self.z1 + (j + 0.5) * self.s["pitch"] - self.run(t)
        return (self.x0 + self.x1) / 2.0, self.s["y"], z, 0.0

    def punches(self, j: int) -> int:
        return j % len(self.rows)

    def shapes(self, k: int, t: float):
        s = self.s
        half, w = s["pitch"] / 2.0 - self.GAP / 2.0, (self.x1 - self.x0)
        long = s["hole"][1] / 2.0
        z = self.pose(k, t)[2]
        lo, hi = self.z0 - z, self.z1 - z            # what of it is on the flat
        out = []
        for u0, u1, x0, x1 in [(-half, -long, -w / 2.0, w / 2.0), (long, half, -w / 2.0, w / 2.0)] + \
                [(-long, long, a, b) for a, b in self.rows[self.punches(self.number(k, t))]]:
            u0, u1 = max(u0, lo), min(u1, hi)
            if u1 - u0 > 0.02:
                out.append(((x0 + x1) / 2.0, (u0 + u1) / 2.0, x1 - x0, u1 - u0, -s["h"], 0.0))
        return out

    def extent(self) -> List[float]:
        return [self.x0 - 2.0, self.x1 + 2.0, self.s["y"] - 14.0, self.s["y"] + 12.0, self.z0 - 3.0, self.z1 + 3.0]

    def touch(self, body, t: float, dt: float):
        pos, y = body.pos, self.s["y"]
        if self.x0 - 0.5 < pos[0] < self.x1 + 0.5 and self.z0 - 0.5 < pos[2] < self.z1 + 0.5 and y - 13.0 < pos[1] < y - 3.4:
            return {"back": True, "e": "dropped"}
        return None

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """Up the cards (they run along -z, the way is +z): in line with
        somewhere there is paper before each row of holes gets there."""
        pos, b = body.pos, leg.goal(T)
        if leg.home(body, T):
            return Order(done=True)
        if pos[1] < self.s["y"] - 2.5 or leg.age > leg.limit + 8.0:
            return Order(lost=True)
        if leg.stage == "wait":
            leg.set("go")
        s, t = self.s, self.t(T)
        rate = T.rate(self.clock)
        if pos[2] > self.z1 - 0.4:
            return Order(to=b)
        # the next row of holes whose far edge is still ahead
        long = s["hole"][1] / 2.0
        first = None
        for j in range(self.number(0, t) - self.bodies * 2, self.number(0, t) + self.bodies * 3):
            z = self.z1 + (j + 0.5) * s["pitch"] - self.run(t)
            if z + long > pos[2] - HALF_D - 0.2 and (first is None or z < first[1]):
                first = (j, z)
        j, z = first
        start = z - long
        if start > self.z1 + 2.0:
            return Order(to=[b[0], b[1], b[2]])
        holes = s["punched"][self.punches(j)]
        beyond = s["punched"][self.punches(j + 1)]
        slips = leg.memo.setdefault("slips", {})
        if j not in slips:
            slips[j] = body.chance() < (1.0 - body.skill) * 0.10
        best, cost = None, 1e9
        for c in range(s["cols"]):
            if (c in holes) != slips[j]:
                continue
            x = self.x0 + (c + 0.5) * self.col
            after = min(abs(c - q) for q in range(s["cols"]) if q not in beyond)
            here = abs(x - pos[0]) + after * 2.0
            if here < cost:
                best, cost = x, here
        off = best - pos[0]
        room = start - pos[2] - HALF_D - 0.3
        if abs(off) < 1.3:
            if slips[j] and room < 0.8:
                return Order(to=[pos[0], pos[1], pos[2] + 6.0], jump=not body.airborne and room > -0.4, say="misreading the card")
            return Order(to=[pos[0] + off, b[1], pos[2] + 6.0], say="up the cards")
        # across first; on by as much as there is time for
        need = (abs(off) - 1.0) / RUN
        ahead = room - s["v"] * rate * need
        go = max(-3.0, min(6.0, ahead * 2.0)) if ahead > 0.4 else (0.0 if room > 0.2 else -2.0)
        to_z = max(self.z0 - 1.2, pos[2] + go)
        return Order(to=[best, b[1], to_z], say="reading the card")


# ================================================================ the ledger
@register
class LoomCatch(Machine):
    """``low``: how far down each stretch of the course goes (from the start to
    the first checkpoint, and so on); under that a racer is caught and put
    back, however much of the loom there is still below.  A bot that has
    dropped into the treadle room has nothing to do there.  And it keeps the
    loom's two badges."""

    kind = "loom_catch"
    tallies = ("loom_caught", "loom_crossed", "loom_stitched")

    def start(self, moment: float) -> None:
        self.since: Dict[int, float] = {}
        self.pit: Dict[int, float] = {}
        self.side: Dict[int, int] = {}
        self.cp: Dict[int, int] = {}
        self.shuttle = next((m for m in self.course.items if m.s.get("tag") == "shuttle"), None)

    def extent(self) -> List[float]:
        return [1.0, -1.0, 1.0, -1.0, 1.0, -1.0]     # (it touches nobody)

    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        if w is None or w.phase != "active":
            return
        low = self.s["low"]
        aboard = self.shuttle.riders(0) if self.shuttle is not None else []
        lies = 0
        if self.shuttle is not None:
            z = self.shuttle.pose(0, self.shuttle.t(self.course.T))[2] - self.shuttle.s["pts"][0][2]
            far = self.shuttle.s["pts"][-1][2] - self.shuttle.s["pts"][0][2]
            lies = -1 if z < 0.5 else (1 if z > far - 0.5 else 0)
        for p in w.playing():
            cp = int(p.extra.get("ss_cp", 0))
            if cp > self.cp.get(p.pid, 0) and w.twist["on"]:
                self.count("loom_stitched")
                w.badge(p, "ss_loom_stitch")
            self.cp[p.pid] = cp
            if p in aboard:
                if lies:
                    if self.side.get(p.pid, lies) != lies:
                        self.count("loom_crossed")
                        w.badge(p, "ss_loom_shuttle")
                    self.side[p.pid] = lies
            elif p.grounded:
                self.side.pop(p.pid, None)
            if p.extra.get("ss_done") is not None or w._riding(p, moment):
                self.since.pop(p.pid, None)
                continue
            y = p.pos[1]
            if y < low[min(cp, len(low) - 1)]:
                if moment - self.since.setdefault(p.pid, moment) > 0.3:
                    self.since.pop(p.pid, None)
                    self.count("loom_caught")
                    w._fell(p, moment)
                continue
            self.since.pop(p.pid, None)
            if p.brain is not None and cp == 3 and y < 40.0:
                if moment - self.pit.setdefault(p.pid, moment) > 2.4:
                    self.pit.pop(p.pid, None)
                    self.count("loom_caught")
                    w._fell(p, moment)
            else:
                self.pit.pop(p.pid, None)


@sm.twist
class DoubleTime(sm.Twist):
    """The Weaver throws the lever.  (The clocks do the rest.)"""

    kind = "double_time"
    tallies = ("loom_doubled",)
    tests = (("the loom goes into double time", ("loom_doubled",)),)

    def on(self, moment: float) -> None:
        self.w.counts["loom_doubled"] = self.w.counts.get("loom_doubled", 0) + 1
