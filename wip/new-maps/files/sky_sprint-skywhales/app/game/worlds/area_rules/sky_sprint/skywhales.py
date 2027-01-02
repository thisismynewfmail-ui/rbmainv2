"""The Sky Whales' own rules (the place: app/game/maps/events/sky_sprint/skywhales.py; how
each of these looks and sounds: static/js/worlds/sky_sprint/skywhales.js).

  **skywhales_sails**   the windmill's sails, turning in front of its door
  **skywhales_sheep**   the Sleeper's dream: sheep hopping across his quilt, to
                        be let by -- or landed on, which throws you up
  **skywhales_fluke**   the Diver's tail: get on while it is down, run along it to
                        the far tip and be there when it slaps
  **skywhales_swell**   ground that rolls under your feet: the Old One's tongue, and
                        his spine as he swims
  **skywhales_ring**    the song's rings of sound, crossing the sky (the twist)

and ``song``, the twist: the whales dive and rise twice as deep, their spouts
come nearly twice as often and the rings carry whoever they pass a little further
the way they were going."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from ... import sky_machines
from ...sky_machines import (HALF_D, HALF_W, RUN, Clocks, Leg, Machine, Order, flat, keyed, phase, smooth)
from ...sky_machines_stock import thrown

TAU = 2.0 * math.pi


@sky_machines.register
class Sails(Machine):
    """``arms`` sails ``r`` long and ``w`` wide going round the hub ``p`` in a plane
    square to x, ``speed`` radians a second, their insides ``r0`` from it.  One of
    them catches you and it takes you along with it for a bit."""

    kind = "skywhales_sails"
    events = {"swatted": "m_skywhales_swatted"}
    tallies = ("m_skywhales_mill",)
    tests = (("the mill's sails swat racers, or let them by", ("m_skywhales_swatted", "m_skywhales_mill")),)
    HEIGHTS = (0.5, 2.7, 4.9)

    def cycle(self) -> float:
        return TAU / self.s["arms"] / self.s["speed"]

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        r = self.s["r"] + 3.0
        return [x - 4.0, x + 4.0, y - r - 5.0, y + r, z - r, z + r]

    def struck(self, pos, t: float) -> Optional[float]:
        """The way the sail that has a body at ``pos`` is going along z, if one has."""
        s = self.s
        px, py, pz = s["p"]
        if abs(pos[0] - px) > s["th"] / 2.0 + HALF_W:
            return None
        for j in range(s["arms"]):
            a = s["speed"] * (t + s.get("ph", 0.0)) + j * TAU / s["arms"]
            c, n = math.cos(a), math.sin(a)
            for h in self.HEIGHTS:
                dz, dy = pos[2] - pz, pos[1] + h - py
                if s["r0"] < dz * c + dy * n < s["r"] and abs(dy * c - dz * n) < s["w"] / 2.0 + 0.8:
                    return -1.0 if n > 0.0 else 1.0
        return None

    def touch(self, body, t: float, dt: float):
        way = self.struck(body.pos, t)
        if way is not None:
            return {"knock": (0.0, way, 22.0, 15.0), "e": "swatted"}
        mem, inside = body.of(self), abs(body.pos[0] - self.s["p"][0]) < 1.5
        if inside and not mem.get("in"):
            mem["in"] = True
            return {"tally": "m_skywhales_mill"}
        mem["in"] = inside
        return None


@sky_machines.register
class Sheep(Machine):
    """``lanes`` ``[x, way, phase]``: a string of sheep along each, ``gap`` apart, going
    ``v`` along z between ``z0`` and ``z1`` (``way`` 1 up it, -1 down it) in hops ``hop``
    high and ``stride`` long, on a floor at ``y``.  Walk into one and it bowls you
    over; come down on its back and it throws you up at ``bounce``."""

    kind = "skywhales_sheep"
    clock = "laser"
    events = {"baa": "m_skywhales_sheep", "boing": "m_skywhales_boings"}
    tallies = ("m_skywhales_counted",)
    tests = (("the dream's sheep bowl racers over, or get counted going by",
              ("m_skywhales_sheep", "m_skywhales_boings", "m_skywhales_counted")),)
    LONG, WIDE, TALL = 2.3, 1.5, 3.5            # half as long, half as wide, and as tall as one is

    def setup(self) -> None:
        s = self.s
        self.n = int(round((s["z1"] - s["z0"]) / s["gap"]))
        self.span = self.n * s["gap"]

    def cycle(self) -> float:
        return self.s["gap"] / self.s["v"]

    def extent(self) -> List[float]:
        s = self.s
        xs = [lane[0] for lane in s["lanes"]]
        return [min(xs) - 5.0, max(xs) + 5.0, s["y"] - 3.0, s["y"] + s["hop"] * 2.0 + 8.0, s["z0"] - 4.0, s["z1"] + 4.0]

    def sheep(self, lane, i: int, t: float):
        """Where the ``i``-th sheep of a lane is: how far along z, and how high its feet."""
        s = self.s
        u = (s["v"] * t + lane[2] + i * s["gap"]) % self.span
        y = s["y"] + self.p("hop") * abs(math.sin(math.pi * u / s["stride"]))
        return (s["z0"] + u if lane[1] > 0 else s["z0"] + self.span - u), y

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        on = None
        for j, lane in enumerate(s["lanes"]):
            if abs(pos[0] - lane[0]) > self.WIDE + HALF_W:
                continue
            on = j
            for i in range(self.n):
                z, y = self.sheep(lane, i, t)
                if abs(pos[2] - z) > self.LONG + HALF_D or pos[1] > y + self.TALL or pos[1] + 5.2 < y:
                    continue
                if body.vy < -1.0 and pos[1] > y + self.TALL - 1.7:
                    return {"vy": s["bounce"], "e": "boing", "n": j}
                return {"knock": (0.0, float(lane[1]), 21.0, 13.0), "e": "baa", "n": j}
        if on is not None and mem.get("lane") != on:
            mem["lane"] = on
            return {"tally": "m_skywhales_counted"}
        mem["lane"] = on
        return None


@sky_machines.register
class Fluke(Machine):
    """A whale's tail held level: the middle of its top is ``p``, ``body`` its boxes.  It
    waits there, lifts by ``keys`` (``[phase, height]`` over ``period``), and slaps from
    ``slap[0]`` to ``slap[1]``: whoever is on the tip ``tip`` ``[x0, x1, z0, z1]`` is thrown to
    ``land`` in ``out`` seconds, and whoever is anywhere else on it as far as ``mid``."""

    kind = "skywhales_fluke"
    events = {"ride": "m_skywhales_tail", "flicked": "m_skywhales_flicked", "tossed": "m_skywhales_tossed"}
    tests = (("the Diver's tail flicks racers up", ("m_skywhales_flicked",)),)
    stay = 0.3
    grace = 26.0

    def setup(self) -> None:
        self.bodies = 1

    def x(self, t: float) -> float:
        return phase(t, float(self.s["period"]), float(self.s.get("ph", 0.0)))

    def pose(self, k: int, t: float):
        x, y, z = self.s["p"]
        return x, y + keyed(self.s["keys"], self.x(t)), z, 0.0

    def on_tip(self, pos) -> bool:
        x0, x1, z0, z1 = self.s["tip"]
        return x0 <= pos[0] <= x1 and z0 - HALF_D <= pos[2] <= z1 + HALF_D

    def touch(self, body, t: float, dt: float):
        s, pos, mem = self.s, body.pos, body.of(self)
        x = self.x(t)
        if not s["slap"][0] <= x <= s["slap"][1]:
            mem["gone"] = False
            return None
        x0, x1, z0, z1 = s["all"]
        if mem.get("gone") or not (x0 - HALF_W <= pos[0] <= x1 + HALF_W and z0 - HALF_D <= pos[2] <= z1 + HALF_D) or \
                abs(pos[1] - self.pose(0, t)[1]) > 2.0:
            return None
        mem["gone"] = True
        tip = self.on_tip(pos)
        seconds = s["out"] if tip else 0.95
        vx, vy, vz = thrown(pos, s["land"] if tip else s["mid"], seconds, 1.0, dt)
        return {"fling": (vx, vy, vz, seconds + 0.3), "e": "flicked" if tip else "tossed"}

    def pilot(self, leg: Leg, body, T: Clocks, dt: float) -> Optional[Order]:
        """On while it is down with time enough to get to the tip, and stand there
        until it slaps."""
        s, pos = self.s, body.pos
        if leg.home(body, T, 3.0):
            return Order(done=True)
        x, period = self.x(self.t(T)), float(s["period"]) / T.rate(self.clock)
        x0, x1, z0, z1 = s["tip"]
        tip = [(x0 + x1) / 2.0 + (leg.i % 3 - 1) * 1.5, pos[1], (z0 + z1) / 2.0]
        if leg.stage == "wait":
            at = leg.start(T)
            if not body.airborne and (flat(at, pos) > 9.0 or abs(at[1] - pos[1]) > 4.0):
                return Order(lost=True)
            down = keyed(s["keys"], x) < 0.4 and keyed(s["keys"], min(1.0, x + 0.05)) < 0.6
            if down and (s["slap"][0] - x) * period > flat(tip, pos) / RUN + 0.6:
                leg.set("run")
                return Order(to=tip, say="running along the tail")
            return Order(to=at if flat(at, pos) > 0.7 else None, say="waiting for the tail")
        if leg.stage == "run":
            if body.airborne and body.fling:
                leg.set("fly")
            elif not body.airborne and leg.down > 0.4 and abs(pos[1] - self.pose(0, self.t(T))[1]) > 3.0:
                return Order(lost=True)
            elif flat(tip, pos) < 1.2:
                return Order(say="waiting for the slap")
            else:
                return Order(to=tip, say="running along the tail")
        if not body.airborne and leg.down > 0.2:
            if self.on_tip(pos) or abs(pos[1] - self.pose(0, self.t(T))[1]) < 2.0:
                leg.set("run")
            elif leg.age > 6.0:
                return Order(lost=True)
        return Order(to=leg.goal(T), say="flying into the Old One's mouth")

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "flicked":
            self.w.badge(player, "ss_swallowed")
            self.w._event("ss_skywhales_gulp", player, player.team)


@sky_machines.register
class Swell(Machine):
    """``plates`` ``[x, z, w, d, y]``, tops about ``y``, going up and down ``amp`` as a swell
    ``wave`` long runs back along them every ``period``: ground that rolls -- the Old One's
    spine, and his tongue."""

    kind = "skywhales_swell"
    events = {"ride": "m_skywhales_swell"}
    tests = (("racers run the Old One's tongue and his rolling spine", ("m_skywhales_swell",)),)

    def setup(self) -> None:
        self.bodies = len(self.s["plates"])

    def pose(self, k: int, t: float):
        s = self.s
        x, z, _, _, y = s["plates"][k]
        a = TAU * (t / float(s["period"]) + (x - s["plates"][0][0]) / s["wave"])
        return x, y + self.p("amp") * math.sin(a), z, 0.0

    def shapes(self, k: int, t: float):
        _, _, w, d, _ = self.s["plates"][k]
        return ((0.0, 0.0, w, d, -self.s["h"], 0.0),)

    def clear(self, leg: Leg, body, T: Clocks) -> bool:
        return True                              # (there is always a way over: it only rolls)


@sky_machines.register
class Ring(Machine):
    """Rings of sound going out from ``p`` at ``v``, one ``every`` seconds as far as ``far``:
    as one goes by (``band`` thick) it carries you on the way you are running."""

    kind = "skywhales_ring"
    clock = "hazard"
    events = {"note": "m_skywhales_notes"}

    def cycle(self) -> float:
        return float(self.s["every"])

    def extent(self) -> List[float]:
        x, _, z = self.s["p"]
        r = self.s["far"]
        return [x - r, x + r, -60.0, 260.0, z - r, z + r]

    def touch(self, body, t: float, dt: float):
        s, mem = self.s, body.of(self)
        d = flat(s["p"], body.pos)
        u = (t % s["every"]) * s["v"]
        gap = s["every"] * s["v"]
        off = (d - u) % gap
        if min(off, gap - off) > s["band"] / 2.0 or d > s["far"]:
            mem["in"] = False
            return None
        fx: Dict[str, Any] = {"push": (body.wish[0] * s["f"], body.wish[1] * s["f"])}
        if not mem.get("in"):
            mem["in"] = True
            fx["e"] = "note"
        return fx


@sky_machines.twist
class Song(sky_machines.Twist):
    """THE SONG: the machines above do the diving; this only keeps count."""

    kind = "song"
    tallies = ("m_skywhales_songs",)
    tests = (("the whales sing", ("m_skywhales_songs",)),)

    def on(self, moment: float) -> None:
        self.w.counts["m_skywhales_songs"] += 1
