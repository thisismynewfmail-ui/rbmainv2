"""The Great Loom's own rules: the shuttle that shoots across the warp."""
from __future__ import annotations

import math

from ... import sky_machines
from ...sky_machines import Machine, phase


@sky_machines.register
class Shuttle(Machine):
    """``a`` and ``b`` the ends of its race, shot across in ``shot`` seconds
    every ``period`` and back the next time; ``r`` round it knocks you."""

    kind = "loom_shuttle"
    clock = "laser"
    events = {"shuttled": "m_loom_shuttled"}
    tallies = ("m_loom_missed",)
    tests = (("the shuttle shoots across the warp", ("m_loom_shuttled", "m_loom_missed")),)

    def cycle(self):
        return 2.0 * self.s["period"]

    def at(self, t):
        """Where it is, and which way it is going (0 at rest)."""
        s = self.s
        x = phase(t, self.cycle(), s.get("ph", 0.0)) * 2.0
        back = x >= 1.0
        f = min(1.0, (x - (1.0 if back else 0.0)) * s["period"] / s["shot"])
        u = 1.0 - f if back else f
        a, b = s["a"], s["b"]
        return [a[i] + (b[i] - a[i]) * u for i in range(3)], (0 if f >= 1.0 else (-1 if back else 1))

    def extent(self):
        a, b, r = self.s["a"], self.s["b"], self.s["r"] + 2.0
        return [min(a[0], b[0]) - r, max(a[0], b[0]) + r, a[1] - 7.0, a[1] + r, min(a[2], b[2]) - r, max(a[2], b[2]) + r]

    def touch(self, body, t, dt):
        at, going = self.at(t)
        if not going or body.pos[1] > at[1] + 0.8 or body.pos[1] + 5.4 < at[1] - 0.8:
            return None
        if math.hypot(body.pos[0] - at[0], body.pos[2] - at[2]) > self.s["r"]:
            return None
        a, b = self.s["a"], self.s["b"]
        d = math.hypot(b[0] - a[0], b[2] - a[2])
        return {"knock": ((b[0] - a[0]) / d * going, (b[2] - a[2]) / d * going, 34.0, 14.0), "e": "shuttled"}

    def happened(self, player, e, data, moment):
        self.w._event("ss_loom_shed", player, player.team)

    def tick(self, dt, moment):
        # counts whoever is on its race while it is still
        at, going = self.at(self.t(self.course.T))
        a, b = self.s["a"], self.s["b"]
        if not going:
            for p in self.w.playing():
                if min(a[0], b[0]) - 2 < p.pos[0] < max(a[0], b[0]) + 2 and min(a[2], b[2]) < p.pos[2] < max(a[2], b[2]) \
                        and abs(p.pos[1] - a[1]) < 3.0:
                    self.count("m_loom_missed")
                    break


@sky_machines.twist
class Overtime(sky_machines.Twist):
    kind = "overtime"
    tallies = ("m_loom_overtime",)
    tests = (("overtime is called", ("m_loom_overtime",)),)

    def on(self, moment):
        self.w.counts["m_loom_overtime"] += 1
