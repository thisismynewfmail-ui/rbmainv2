"""Parliament of Owls' own rules: whose eyes are on what, the water of the
Moon Pool, who got by unseen, and what the full moon does.

The owls are the stock gaze (sky_machines_stock.py) looking at places of
other shapes: the bench over the birch lane with leaves to hide under, the
wedges of the Grand Chamber's floor, and the pools of light that the
librarian's spectacles throw about the Library.  While the moon is full every
clock they run on goes faster, and the leaves named in ``leaves`` are down:
more places they cannot see into.  The browser's half of each is in
static/js/worlds/sky_sprint/owls.js.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from ... import sky_machines
from ...sky_machines import Machine, phase, wrap
from ...sky_machines_stock import Gaze, along


class Watcher(Gaze):
    """What the owls share: a racer who is caught has been seen."""

    def hidden(self, pos: Sequence[float]) -> bool:
        """Under one of its leaves: the ones that are always there, and, while
        the moon is full, the ones it has brought down."""
        s = self.s
        rows = list(s.get("covers") or ())
        if self.twisted:
            rows += s.get("leaves") or ()
        return any(c[0] <= pos[0] <= c[1] and c[2] <= pos[2] <= c[3] for c in rows)

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        if e == "gazed":
            player.extra["ss_owls_seen"] = True
            self.w._event("ss_owls_caught", player, player.team)


@sky_machines.register
class Bench(Watcher):
    """The eyes of a bench of owls over ``rect`` -- a gaze with leaves."""

    kind = "owls_gaze"

    def sees(self, pos: Sequence[float]) -> bool:
        x0, x1, z0, z1 = self.s["rect"]
        return x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and self.s["y0"] <= pos[1] <= self.s["y1"] and \
            not self.hidden(pos)


@sky_machines.register
class Wedge(Watcher):
    """One of the owls round the Grand Chamber, whose eyes are on the wedge of
    its floor in front of it: from ``r0`` to ``r1`` of ``mid`` (x, z), ``half``
    a radian either side of ``way`` (0 along +x, turning toward +z)."""

    kind = "owls_wedge"

    def extent(self) -> List[float]:
        x, z = self.s["mid"]
        r = self.s["r1"] + 2.0
        return [x - r, x + r, self.s["y0"] - 2.0, self.s["y1"] + 2.0, z - r, z + r]

    def sees(self, pos: Sequence[float]) -> bool:
        s = self.s
        if not s["y0"] <= pos[1] <= s["y1"]:
            return False
        dx, dz = pos[0] - s["mid"][0], pos[2] - s["mid"][1]
        return s["r0"] <= math.hypot(dx, dz) <= s["r1"] and abs(wrap(math.atan2(dz, dx) - s["way"])) <= s["half"] \
            and not self.hidden(pos)


@sky_machines.register
class Lamp(Watcher):
    """A pool of light ``r`` round that wanders along the closed line ``pts``
    (``cum``) once a ``period``, over the floor ``rect``: it never goes out, so
    stand still while it crosses you, or be somewhere else."""

    kind = "owls_lamp"
    tests = (("the librarian's lamps catch racers, or find them standing still", ("m_gazed", "m_frozen")),)

    def spot(self, t: float) -> List[float]:
        s = self.s
        return along(s["pts"], s["cum"], phase(t, float(s["period"]), float(s.get("ph", 0.0))) * s["cum"][-1])

    def lid(self, t: float) -> float:
        return 1.0

    def staring(self, t: float) -> float:
        return 1.0

    def sees(self, pos: Sequence[float]) -> bool:
        x0, x1, z0, z1 = self.s["rect"]
        return x0 <= pos[0] <= x1 and z0 <= pos[2] <= z1 and self.s["y0"] <= pos[1] <= self.s["y1"] and \
            not self.hidden(pos)

    def watches(self, pos: Sequence[float], t: float) -> bool:
        if not self.sees(pos):
            return False
        x, _, z = self.spot(t)
        return math.hypot(pos[0] - x, pos[2] - z) < self.s["r"]


@sky_machines.register
class Pool(Machine):
    """Water to its brim at ``y``, ``r`` round ``p``: go in over your knees and
    you are fished out at your checkpoint."""

    kind = "owls_pool"
    clock = "hazard"
    events = {"splash": "m_owls_splash"}

    def extent(self) -> List[float]:
        x, y, z = self.s["p"]
        r = self.s["r"] + 2.0
        return [x - r, x + r, y - 14.0, y + 2.0, z - r, z + r]

    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        x, y, z = self.s["p"]
        pos = body.pos
        if y - 12.0 < pos[1] < y - 1.2 and math.hypot(pos[0] - x, pos[2] - z) < self.s["r"]:
            return {"back": True, "e": "splash"}
        return None


@sky_machines.register
class Record(Machine):
    """The clerk's record of the race: nothing you can meet, only a note of who
    has been seen.  Whoever comes home without one owl having caught them is
    acquitted."""

    kind = "owls_record"
    tallies = ("m_owls_acquitted",)

    def extent(self) -> List[float]:
        return [0.0, 0.0, -1e6, -1e6, 0.0, 0.0]

    def start(self, moment: float) -> None:
        for player in self.w.players.values():
            for key in ("ss_owls_seen", "ss_owls_home", "ss_owls_still"):
                player.extra.pop(key, None)

    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        if w.phase != "active":
            return
        for player in w.playing():
            if player.extra.get("ss_done") is None or player.extra.get("ss_owls_home"):
                continue
            player.extra["ss_owls_home"] = True
            if not player.extra.get("ss_owls_seen"):
                self.count("m_owls_acquitted")
                w.badge(player, "ss_owls_unseen")
                w._event("ss_owls_acquitted", player, player.team)
                self.say("acquitted", player)


@sky_machines.twist
class FullMoon(sky_machines.Twist):
    """The moon is full: the clocks do the rest, but whoever stands their
    ground, stock still in the open under an owl's stare, is noted for it."""

    kind = "full_moon"
    tallies = ("m_owls_moonlit",)

    def on(self, moment: float) -> None:
        for player in self.w.players.values():
            player.extra.pop("ss_owls_still", None)

    def run(self, dt: float, moment: float) -> None:
        w = self.w
        watchers = [m for m in w.mach.items if isinstance(m, Watcher)]
        for player in w.playing():
            pos = player.pos
            seen = any(m.watches(pos, m.t(w.mach.T)) for m in watchers)
            at, for_, told = player.extra.get("ss_owls_still") or (None, 0.0, False)
            if not seen:
                player.extra.pop("ss_owls_still", None)
                continue
            still = at is not None and math.dist(at, pos) < 0.12
            for_ = for_ + dt if still else 0.0
            if for_ > 0.5 and not told:
                told = True
                w.counts["m_owls_moonlit"] = w.counts.get("m_owls_moonlit", 0) + 1
                w.badge(player, "ss_owls_fullmoon")
            player.extra["ss_owls_still"] = (list(pos), for_, told)
