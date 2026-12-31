"""Floors that go somewhere with whoever is standing on them: an open hoist
between two landings, a funicular, a gondola across a lake.

A map asks for one in a line, and that is all it takes::

    from .common import ride

    ride(b, "hoist", [(8, GF, -10, 8, -5), (8, F1, -10, 8, -5)], (4.4, 4.4))

This drives it; the browser's half (the rides in static/js/worlds/whodunit.js)
holds a person's feet to it; and a bot that fancies the trip waits at the
landing, steps on, and steps off at the other end.  What it looks like is the
place's own: a rig that asks ``ctx.ride('hoist')`` where it is.

It is a floor and nothing else.  It holds up whoever steps or drops onto it
and passes through everybody else, so nobody is crushed under it or stopped by
its side.  When it is off it stands a moment longer (``LATCH``) while its
riders are drawn in from its edge, and nobody walks off it on the way.

The place's rules find it as ``self.rides["hoist"]``: ``call(stop)`` sends it
somewhere, ``stop`` (None on the way) is where it is, ``aboard()`` who is on
it, ``halt(seconds)`` keeps it where it stands, and ``take(brain, stop)`` sees
a bot through a trip.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

LATCH = 0.35               # seconds between being off and moving (the browser's is the same)
STEP_ON = 0.55             # seconds a bot is stepping on, or off
ROOM = 3.4                 # the room a rider takes up
PATIENCE = 30.0            # how long a bot waits at a landing


class Ride:
    """One of them, for one case."""

    def __init__(self, house: Any, key: str, spec: Dict[str, Any]) -> None:
        self.house, self.key = house, key
        self.stops: List[List[float]] = [list(s["p"]) for s in spec["stops"]]
        self.lands: List[List[float]] = [list(s["off"]) for s in spec["stops"]]
        self.size: List[float] = list(spec["size"])
        self.speed = float(spec["speed"])
        self.wait = spec.get("wait")                 # None: it goes when it is called
        self.whim = float(spec.get("whim") or 0.0)
        self.what = str(spec.get("what") or "the lift")
        self.a = self.b = 0                          # from this stop to that one
        self.t0 = 0.0                                # when it left
        self.until: Optional[float] = None           # when it goes on
        self.way = 1
        self.wanted: Optional[int] = None
        self.runs = 0
        self.riders: Dict[int, Dict[str, Any]] = {}  # the bots on it, and what each is at
        self.trips: Dict[int, Dict[str, Any]] = {}   # the bots on their way to it

    # ------------------------------------------------------------ the floor
    @property
    def stop(self) -> Optional[int]:
        """Which stop it is standing at; None while it is on its way."""
        return self.b if self.a == self.b else None

    def secs(self) -> float:
        """How long the run it is on takes."""
        return LATCH + max(0.4, math.dist(self.stops[self.a], self.stops[self.b]) / self.speed)

    def where(self, moment: float) -> List[float]:
        """The middle of its top (the browser works it out the same way)."""
        if self.a == self.b:
            return list(self.stops[self.b])
        u = max(0.0, min(1.0, (moment - self.t0 - LATCH) / (self.secs() - LATCH)))
        u = u * u * (3.0 - 2.0 * u)
        return [p + (q - p) * u for p, q in zip(self.stops[self.a], self.stops[self.b])]

    def call(self, stop: int) -> bool:
        """Send for it.  False when it is there already."""
        if self.stop == stop:
            return False
        self.wanted = stop
        return True

    def halt(self, seconds: float) -> None:
        """Keep it at its stop a while (a power cut); one on its way gets
        there first."""
        self.until = max(self.until or 0.0, self.house.now() + seconds)

    def state(self, moment: float) -> List[Any]:
        """What the browser needs to know: from, to, how long ago, how long
        it takes, and which run this is."""
        going = self.a != self.b
        return [self.a, self.b, round(moment - self.t0, 2) if going else 0, round(self.secs(), 3) if going else 0,
                self.runs]

    def step(self, playing: List[Any], moment: float) -> bool:
        """Twenty times a second; True when it has just set off or arrived."""
        if self.riders or self.trips:
            here = {p.pid for p in playing}
            for gone in (self.riders, self.trips):
                for pid in [pid for pid in gone if pid not in here]:
                    del gone[pid]
        if self.a != self.b:
            if moment < self.t0 + self.secs():
                return False
            self.a = self.b
            self.runs += 1
            self.until = moment + float(self.wait) if self.wait else moment + 1.0
            if self.wanted == self.b:
                self.wanted = None
            return True
        if self.until is None:
            self.until = moment + float(self.wait or 1.0)
        # (it waits for a foot on its step)
        if moment < self.until or any(r["stage"] != "ride" for r in self.riders.values()):
            return False
        to = self.wanted
        if to is None or to == self.b:
            if not self.wait:
                self.wanted = None
                return False
            if not 0 <= self.b + self.way < len(self.stops):
                self.way = -self.way
            to = self.b + self.way
        self.b, self.t0 = to, moment
        self.runs += 1
        self.house.count("runs")
        return True

    # ------------------------------------------------------------- who is on
    def over(self, pos: List[float], moment: float) -> bool:
        """Is ``pos`` standing on it?"""
        p = self.where(moment)
        return abs(pos[0] - p[0]) < self.size[0] / 2.0 + 0.8 and abs(pos[2] - p[2]) < self.size[1] / 2.0 + 0.8 \
            and -0.8 < pos[1] - p[1] < 1.6

    def aboard(self) -> List[Any]:
        moment = self.house.now()
        return [p for p in self.house.guests() if p.pid in self.riders or self.over(p.pos, moment)]

    # -------------------------------------------------------------- the bots
    def take(self, brain: Any, to: Optional[int] = None) -> bool:
        """See a bot through a trip: to the landing, on, and off again at the
        stop ``to`` (the far end, if it is not said).  True for as long as it
        has the bot in hand."""
        p, moment = brain.p, self.house.now()
        if p.pid in self.riders:
            return True
        trip = self.trips.get(p.pid)
        if trip is None:
            here = min(range(len(self.lands)),
                       key=lambda k: math.dist(self.lands[k], p.pos) + abs(self.lands[k][1] - p.pos[1]) * 3.0)
            there = to if to is not None else (0 if here >= len(self.stops) / 2.0 else len(self.stops) - 1)
            if here == there or not self.house.can_reach(self.lands[here]):
                return False
            trip = self.trips[p.pid] = {"at": here, "to": there, "since": None}
        land = self.lands[trip["at"]]
        if not self.house.there(brain, land, 2.6):
            self.house.go(brain, land, "going to take %s" % self.what)
            return True
        if trip["since"] is None:
            trip["since"] = moment
        elif moment - trip["since"] > PATIENCE:
            del self.trips[p.pid]
            return False
        spot = self._spot()
        if self.stop == trip["at"] and spot is not None and \
                (not self.wait or (self.until or 0.0) - moment > STEP_ON + 0.1):
            self.riders[p.pid] = {"stage": "on", "t": moment, "from": list(p.pos), "spot": spot, "to": trip["to"]}
            self.house.count("rode")
            self.house.w.doing(brain, "riding %s" % self.what)
            if not self.wait:
                self.wanted = trip["to"]
            return True
        if not self.wait:
            self.call(trip["at"])
        self.house.wait(brain, "waiting for %s" % self.what, at=self.where(moment))
        return True

    def _spot(self) -> Optional[List[float]]:
        """Somewhere on it that nobody is standing."""
        across, deep = (max(1, int(v // ROOM)) for v in self.size)
        taken = [r["spot"] for r in self.riders.values()]
        spots = [[(i - (across - 1) / 2.0) * ROOM, (j - (deep - 1) / 2.0) * ROOM]
                 for i in range(across) for j in range(deep)]
        return next((s for s in spots if s not in taken), None)

    def drop(self, player: Any) -> None:
        """Somebody else has this body now."""
        self.riders.pop(player.pid, None)
        self.trips.pop(player.pid, None)

    def carries(self, brain: Any, moment: float) -> bool:
        """The body of a bot that is on it: True while its legs are not its
        own."""
        p = brain.p
        r = self.riders.get(p.pid)
        if r is None:
            return False
        top = self.where(moment)
        spot = [top[0] + r["spot"][0], top[1], top[2] + r["spot"][1]]
        done = False
        if r["stage"] == "ride" and self.stop == r["to"]:
            r.update(stage="off", t=moment)
        if r["stage"] == "ride":
            pos, walking = spot, False
        else:
            a, b = (r["from"], spot) if r["stage"] == "on" else (spot, self.lands[r["to"]])
            k = min(1.0, (moment - r["t"]) / STEP_ON)
            pos, walking = [m + (n - m) * k for m, n in zip(a, b)], True
            if math.hypot(b[0] - a[0], b[2] - a[2]) > 0.5:
                p.yaw = math.atan2(b[0] - a[0], b[2] - a[2])
            if k >= 1.0:
                if r["stage"] == "on":
                    r["stage"] = "ride"
                else:
                    done = True
        p.pos = [round(v, 3) for v in pos]
        p.vel = [0.0, 0.0, 0.0]
        p.grounded = True
        p.anim = "walk" if walking else "idle"
        brain.waypoints = []
        brain.airborne, brain.vy = False, 0.0
        brain.ground = list(p.pos)
        if done:
            self.drop(p)
        return True


def of(house: Any) -> Dict[str, Ride]:
    """The place's, as its map has them."""
    return {key: Ride(house, key, spec) for key, spec in sorted((house.extra.get("rides") or {}).items())}
