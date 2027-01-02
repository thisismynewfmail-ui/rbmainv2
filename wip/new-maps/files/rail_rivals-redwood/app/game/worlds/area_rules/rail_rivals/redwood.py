"""The twist Redwood Giants brings: ``timber``.

Three marked trees stand beside each line (``extra["timber"]["marks"]``, laid
out by app/game/maps/events/rail_rivals/redwood.py: the ``lane`` a tree stands
by, how far along it ``d``, its foot ``p``, which way along z it can ``fall``
across the rails, the two places to ``stand`` at the saw and the place to get
at its ``wedge``).

The company that does *not* own the line holds E at one to saw it through:
:data:`SAW_NEED` body-seconds, so two on the saw go twice as fast.  Then it
creaks, its shadow lies across the ground, and down it comes over the rails:
the owners' cart stops short of it (or is pinned under it) and anybody
underneath is flat.  The owners buck it up -- hold E at the log, the more the
faster -- or wait for the donkey engine to drag it off.  Better, they get to
the tree while it is being sawed and hold E to knock the wedge out, and it
goes down the other way, into its bed of ferns.  After a rest a new tree
stands on the stump: they grow fast here.

What is solid is the map's: a mark is three switchable solids, ``tree_i``
standing, ``log_i`` across the line and ``bed_i`` in the ferns.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from ...rail_twists import Twist, flat, now, register

SAW_NEED = 8.0            # body-seconds at the crosscut to cut one through
SAW_CREW = (0.0, 1.0, 2.0, 2.5)
SAW_R = 8.2               # how close to the tree's middle you work at it
SAW_FADE = 9.0            # a cut nobody has touched for this long closes up again
WEDGE_HOLD = 2.0
CREAK = 3.2               # from the last stroke to the ground: time to look up
BUCK_NEED = 8.0           # body-seconds to saw a log up off the rails
BUCK_CREW = (0.0, 1.0, 2.0, 2.8, 3.4)
BUCK_R = 6.6              # how close to the log
HAUL = 25.0               # left alone, the donkey engine has it after this long
BED_LIES = 9.0            # one that went into the ferns is cleared after this
REST = 22.0               # and this long after either a new one stands there
GROW = 2.6                # which takes it this long to do
HOLD = 8.0                # how far short of a log a cart stops
BODY = 1.25               # half a body: what is under the trunk is under it to here
TELL = 0.4                # how often progress is sent while somebody works


@register
class Timber(Twist):
    """See the module."""

    kind = "timber"
    welcome = ("Marked trees stand beside both lines. Hold E at one by THEIR line to saw it down across their track -- "
               "two on a saw go twice as fast. If one lands on yours, hold E at the log to buck it up; if they are "
               "still sawing, hold E at the tree to knock the wedge out.")
    jobs = ("timbers", "bucked", "wedged")
    award = ("timbers", "Faller", "dropped %d trees on the other line")
    continuous = ("saw", "buck")
    job_lines = {"saw": ["on the saw", "sawing one onto their line", "need a partner on this saw", "timber soon"],
                 "wedge": ["going for the wedge", "theyre sawing by our line, on it", "wedge!!"],
                 "buck": ["bucking the log", "tree on our track, sawing it up", "saws out, log on the line"]}

    # ------------------------------------------------------------ round
    def setup(self, area, extra, points, moment):
        self.marks: List[Dict[str, Any]] = []
        for row in (extra.get("timber") or {}).get("marks") or []:
            self.marks.append({"i": int(row["i"]), "lane": str(row["lane"]), "d": float(row["d"]), "p": list(row["p"]),
                               "line": float(row["line"]), "fall": float(row["fall"]), "len": float(row["len"]),
                               "half": float(row["half"]), "name": str(row.get("name") or ""),
                               "stand": [list(s) for s in row["stand"]], "wedge": list(row["wedge"]),
                               "phase": "up", "cut": 0.0, "touched": 0.0, "until": 0.0, "way": 1, "buck": 0.0,
                               "by": {}, "bucked": {}, "saws": 0, "said": False})
        self.told = 0.0
        self.felled = self.bucked = self.wedged = self.hauled = self.squashed = self.held_seen = 0
        self.sawing = 0.0
        for m in self.marks:
            self._solids(m)

    def _solids(self, m: Dict[str, Any]) -> None:
        """Switch a mark's solids to what its phase says is there."""
        i, phase = m["i"], m["phase"]
        self.w.set_dynamic("tree_%d" % i, phase == "up")
        self.w.set_dynamic("log_%d" % i, phase == "down")
        self.w.set_dynamic("bed_%d" % i, phase == "bed")

    # ------------------------------------------------------------- where
    def owner(self, m: Dict[str, Any]) -> str:
        return self.lane_team(m["lane"])

    def way_z(self, m: Dict[str, Any]) -> float:
        """Which way along z it lies (or is falling): over the line, or back."""
        return m["fall"] * m["way"]

    def under(self, m: Dict[str, Any], pos: Sequence[float], pad: float = 0.0) -> bool:
        """Is this spot where the trunk comes down (or lies)?"""
        x, y, z = m["p"]
        along = (pos[2] - z) * self.way_z(m)
        return abs(pos[0] - x) < m["half"] + BODY + pad and 1.6 - pad < along < m["len"] + 1.2 + pad and \
            -4.0 < pos[1] - y < 7.0

    def by_log(self, m: Dict[str, Any], pos: Sequence[float]) -> bool:
        x, y, z = m["p"]
        along = max(3.0, min(m["len"], (pos[2] - z) * m["fall"]))
        return math.hypot(pos[0] - x, pos[2] - (z + along * m["fall"])) <= BUCK_R + m["half"] and abs(pos[1] - y) < 7.0

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        stops = []
        for m in self.marks:
            if m["lane"] != cart.lane or m["phase"] != "down":
                continue
            stop = m["d"] - HOLD
            if cart.d <= stop + 0.05:
                stops.append((stop, "timber"))
            elif cart.d < m["d"] + HOLD - 1.0:
                stops.append((cart.d, "timber"))         # it came down on the cart: pinned where it stands
        return min(stops) if stops else None

    # -------------------------------------------------------- holding E
    def useful(self, m: Dict[str, Any]) -> bool:
        """Has their cart still to come past this tree?"""
        cart = self.cart_on(m["lane"])
        return cart is not None and cart.d < m["d"] + 2.0

    def what_here(self, player, moment):
        if player.extra.get("coal") or self.carrying(player):
            return None
        for m in self.marks:
            ours = self.owner(m) == player.team
            if m["phase"] == "up" and self.near(player, m["p"], SAW_R, 5.0):
                if not ours and self.useful(m):
                    return ("saw", m["i"], 1.0)
                if ours and m["cut"] > 0.05:
                    return ("wedge", m["i"], WEDGE_HOLD)
            elif m["phase"] == "down" and ours and self.by_log(m, player.pos):
                return ("buck", m["i"], 1.0)
        return None

    def do(self, player, kind, key, moment):
        if kind != "wedge":
            return False
        m = self._mark(key)
        if m is None or m["phase"] != "up" or m["cut"] <= 0.0 or self.owner(m) != player.team:
            return True
        self.wedged += 1
        self.score(player, 12, "wedged", "rr_bucked")
        self._start_fall(m, moment, -1)
        self.send({"t": "rrx", "k": "timber", "i": m["i"], "state": "wedge", "lane": m["lane"], "by": player.username,
                   "team": player.team})
        self.event("rr_timber_wedged", player, player.team, what=self.place(m))
        return True

    def act_progress(self, player, act):
        m = self._mark(act.get("key"))
        if m is None:
            return None
        return m["cut"] / SAW_NEED if act.get("k") == "saw" else 1.0 - m["buck"] / BUCK_NEED

    def _mark(self, i: Any) -> Optional[Dict[str, Any]]:
        for m in self.marks:
            if m["i"] == i:
                return m
        return None

    def place(self, m: Dict[str, Any]) -> str:
        return m["name"] or self.w._place(m["p"])

    # ------------------------------------------------------------- trees
    def _start_fall(self, m: Dict[str, Any], moment: float, way: int) -> None:
        m["phase"], m["way"], m["until"], m["cut"] = "creak", way, moment + CREAK, 0.0
        self._solids(m)
        self.send({"t": "rrx", "k": "timber", "i": m["i"], "state": "creak", "way": way, "lane": m["lane"], "in": CREAK})
        self.w._broadcast_state()

    def _land(self, m: Dict[str, Any], playing: List[Any], moment: float) -> None:
        """It is down.  Whoever is under it is flat."""
        credit = sorted(m["by"].items(), key=lambda kv: -kv[1])
        fallers = [self.w.players.get(pid) for pid, secs in credit if secs >= 1.0]
        fallers = [p for p in fallers if p is not None]
        for player in playing:
            if player.alive and self.under(m, player.pos):
                self.squashed += 1
                by = fallers[0] if fallers and fallers[0].team != player.team and m["way"] > 0 else None
                self.w.kill(player, by, "a falling redwood")
        across = m["way"] > 0
        m["phase"] = "down" if across else "bed"
        m["until"] = moment + (HAUL if across else BED_LIES)
        m["buck"], m["bucked"] = BUCK_NEED, {}
        self._solids(m)
        self.send({"t": "rrx", "k": "timber", "i": m["i"], "state": "down" if across else "bed", "lane": m["lane"],
                   "by": fallers[0].username if fallers else "", "team": fallers[0].team if fallers else ""})
        if across:
            self.felled += 1
            for player in fallers[:3]:
                self.score(player, 14, "timbers", "rr_timbers" if self.useful(m) else "")
            self.event("rr_timber_down", fallers[0] if fallers else None, self.owner(m), what=self.place(m))
        m["by"] = {}
        self.w._broadcast_state()

    def _clear(self, m: Dict[str, Any], moment: float, how: str, by: str = "") -> None:
        m["phase"], m["until"] = "rest", moment + REST
        self._solids(m)
        self.send({"t": "rrx", "k": "timber", "i": m["i"], "state": how, "lane": m["lane"], "by": by, "team": self.owner(m)})
        self.w._broadcast_state()

    def _stand(self, m: Dict[str, Any], playing: List[Any]) -> None:
        """The new tree has grown: anybody still on the stump is set down
        beside it."""
        x, y, z = m["p"]
        for player in playing:
            if player.alive and abs(player.pos[0] - x) < 5.0 and abs(player.pos[2] - z) < 4.7 and player.pos[1] > y - 1.0:
                spot = min(m["stand"], key=lambda s: flat(s, player.pos))
                player.pos = [spot[0] + (1.4 if spot[0] > x else -1.4), spot[1] + 0.2, spot[2]]
                if player.brain is None:
                    self.w.correct(player)
        m.update(phase="up", cut=0.0, by={}, said=False, saws=0)
        self._solids(m)
        self.w._broadcast_state()

    def tick(self, playing, dt, moment):
        at_saw: Dict[int, List[Any]] = {}
        at_log: Dict[int, List[Any]] = {}
        for player in playing:
            act = player.extra.get("act") or {}
            if act.get("k") == "saw":
                at_saw.setdefault(act.get("key"), []).append(player)
            elif act.get("k") == "buck":
                at_log.setdefault(act.get("key"), []).append(player)
        busy = False
        for m in self.marks:
            i, phase = m["i"], m["phase"]
            if phase == "up":
                crew = at_saw.get(i, [])
                m["saws"] = len(crew)
                if crew:
                    busy = True
                    m["touched"] = moment
                    m["cut"] += SAW_CREW[min(len(crew), len(SAW_CREW) - 1)] * dt
                    self.sawing += dt * len(crew)
                    for player in crew:
                        m["by"][player.pid] = m["by"].get(player.pid, 0.0) + dt
                    if not m["said"] and m["cut"] > 0.8:
                        m["said"] = True
                        self.send({"t": "rrx", "k": "timber", "i": i, "state": "saw", "lane": m["lane"], "by": crew[0].username,
                                   "team": crew[0].team})
                        self.event("rr_timber_saw", crew[0], self.owner(m), what=self.place(m))
                        self.w._broadcast_state()
                    if m["cut"] >= SAW_NEED:
                        self._start_fall(m, moment, 1)
                elif m["cut"] > 0.0 and moment - m["touched"] > SAW_FADE:
                    m["cut"] = max(0.0, m["cut"] - 1.2 * dt)
                    busy = True
                    if m["cut"] <= 0.0:
                        m["said"], m["by"] = False, {}
            elif phase == "creak":
                if moment >= m["until"]:
                    self._land(m, playing, moment)
            elif phase == "down":
                cart = self.cart_on(m["lane"])
                if cart is not None and cart.held == "timber":
                    self.held_seen += 1
                crew = at_log.get(i, [])
                m["saws"] = len(crew)
                if crew:
                    busy = True
                    m["buck"] -= BUCK_CREW[min(len(crew), len(BUCK_CREW) - 1)] * dt
                    for player in crew:
                        m["bucked"][player.pid] = m["bucked"].get(player.pid, 0.0) + dt
                    if m["buck"] <= 0.0:
                        self.bucked += 1
                        done = sorted(m["bucked"].items(), key=lambda kv: -kv[1])
                        hands = [p for p in (self.w.players.get(pid) for pid, secs in done if secs >= 0.8) if p is not None]
                        for player in hands:
                            player.extra.pop("act", None)
                            self.score(player, 10, "bucked", "rr_bucked")
                        self.event("rr_timber_bucked", hands[0] if hands else None, self.owner(m), what=self.place(m))
                        self._clear(m, moment, "bucked", hands[0].username if hands else "")
                        continue
                if moment >= m["until"]:
                    self.hauled += 1
                    self._clear(m, moment, "hauled")
            elif phase == "bed":
                if moment >= m["until"]:
                    self._clear(m, moment, "cleared")
            elif phase == "rest" and moment >= m["until"]:
                m["phase"], m["until"] = "grow", moment + GROW
                self.send({"t": "rrx", "k": "timber", "i": i, "state": "grow", "lane": m["lane"], "in": GROW})
                self.w._broadcast_state()
            elif phase == "grow" and moment >= m["until"]:
                self._stand(m, playing)
        if busy and moment - self.told >= TELL:
            self.told = moment
            self.w._broadcast_state()

    # ------------------------------------------------------------ state
    def state(self, moment):
        rows = []
        for m in self.marks:
            left = max(0.0, m["until"] - moment) if m["phase"] not in ("up",) else 0.0
            rows.append({"i": m["i"], "ph": m["phase"], "cut": round(m["cut"] / SAW_NEED, 3), "left": round(left, 2), "way": m["way"],
                         "buck": round(m["buck"] / BUCK_NEED, 3), "n": m["saws"]})
        return {"timber": rows}

    def context(self):
        lines = []
        for m in self.marks:
            who = self.w.team_name(self.owner(m))
            if m["phase"] == "down":
                lines.append("A felled redwood lies across %s's track near %s: hold E at it to buck it up." % (who, self.place(m)))
            elif m["phase"] == "up" and m["cut"] > 0.1:
                lines.append("Somebody is sawing the marked tree by %s's track near %s; %s can hold E there to knock the wedge "
                             "out." % (who, self.place(m), who))
        return lines

    # ------------------------------------------------------------- bots
    def _danger(self, pos: Sequence[float]) -> Optional[Dict[str, Any]]:
        for m in self.marks:
            if m["phase"] == "creak" and self.under(m, pos, 1.6):
                return m
        return None

    def urgent(self, brain):
        return self._danger(brain.p.pos) is not None

    def flee(self, brain):
        p = brain.p
        m = self._danger(p.pos)
        if m is None:
            return None
        self.w.doing(brain, "getting out from under a falling tree")
        side = 1.0 if p.pos[0] >= m["p"][0] else -1.0
        return [m["p"][0] + side * (m["half"] + 6.5), p.pos[1], p.pos[2]]

    def _on(self, team: str, key: str) -> int:
        """How many of a team are already on their way to a job."""
        return sum(1 for q in self.w.players.values()
                   if q.team == team and (q.extra.get("rr_job") or {}).get("key") == key)

    def _saw_job(self, m: Dict[str, Any], spot: int) -> Dict[str, Any]:
        return {"k": "saw", "i": m["i"], "at": list(m["stand"][spot]), "r": 2.4, "key": "saw%d" % m["i"],
                "say": "sawing a marked tree onto their line", "for": 40.0}

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        team, rng = p.team, brain.rng
        twist = self.w.pct("twist")
        # a log on our own line, with the cart coming up to it (or stuck at it)
        for m in self.marks:
            if m["lane"] != own.lane or m["phase"] != "down" or own.d > m["d"] + HOLD:
                continue
            key = "buck%d" % m["i"]
            close = m["d"] - own.d < 46.0
            if self._on(team, key) >= (4 if close else 1):
                continue
            if (close and rng.random() < 0.5 + twist * 0.5) or self.w._nearest_of_team(team, m["p"]) is p:
                side = 1.0 if (p.pos[0] >= m["p"][0]) else -1.0
                off = ((p.pid * 7919) % 100) / 100.0 * 9.0 - 4.5
                x = m["p"][0] + side * (m["half"] + 2.6)
                return {"k": "buck", "i": m["i"], "at": [x, m["p"][1], m["line"] + (8.0 + abs(off)) * (1.0 if off > 0 else -1.0)],
                        "r": 3.6, "key": key, "say": "sawing up the tree on our track", "for": 24.0}
        # somebody at a tree by our line: the wedge
        for m in self.marks:
            if m["lane"] != own.lane or m["phase"] != "up" or m["cut"] < 0.6 or not self.useful(m):
                continue
            key = "wedge%d" % m["i"]
            if self._on(team, key) >= 2 or flat(m["p"], p.pos) > 150.0:
                continue
            if self.w._nearest_of_team(team, m["p"]) is p or rng.random() < 0.08 + twist * 0.3:
                return {"k": "wedge", "i": m["i"], "at": list(m["wedge"]), "r": 2.2, "key": key,
                        "say": "going to knock the wedge out of their tree", "for": 18.0}
        # and a tree of our own to drop on them
        raiding = brain.role in ("raider", "flex")
        if not raiding and rng.random() > 0.06 + twist * 0.06:
            return None
        ahead = [m for m in self.marks if m["lane"] == rival.lane and m["phase"] == "up" and 16.0 < m["d"] - rival.d < 300.0]
        if not ahead or rng.random() > 0.3 + twist * 0.6:
            return None
        m = min(ahead, key=lambda q: q["d"])
        busy = self._on(team, "saw%d" % m["i"])
        if busy >= 2 or flat(m["p"], p.pos) > 260.0:
            return None
        spot = 0 if flat(m["stand"][0], p.pos) < flat(m["stand"][1], p.pos) else 1
        if busy:                                          # the other end of the saw from whoever is there
            for q in self.w.players.values():
                job = q.extra.get("rr_job") or {}
                if q.team == team and job.get("key") == "saw%d" % m["i"]:
                    spot = 1 if flat(m["stand"][0], job["at"]) < 1.0 else 0
        return self._saw_job(m, spot)

    def job_valid(self, job, team):
        if job["k"] not in ("saw", "wedge", "buck"):
            return None
        m = self._mark(job["i"])
        if m is None:
            return False
        if job["k"] == "saw":
            return m["phase"] == "up" and self.owner(m) != team and self.useful(m)
        if job["k"] == "wedge":
            return m["phase"] == "up" and m["cut"] > 0.0 and self.owner(m) == team
        return m["phase"] == "down" and self.owner(m) == team

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"felled": self.felled, "bucked": self.bucked, "wedged": self.wedged, "hauled": self.hauled,
                "squashed": self.squashed, "held": self.held_seen, "sawing": round(self.sawing, 1)}

    def selftest(self, observations):
        def most(key: str) -> float:
            return max([o.get(key, 0) for o in observations] or [0])
        return [("somebody saws a marked tree down across a line", most("felled") >= 1, most("felled")),
                ("a log is bucked up, hauled off, or a wedge knocked out",
                 most("bucked") + most("wedged") + most("hauled") >= 1,
                 {"bucked": most("bucked"), "wedged": most("wedged"), "hauled": most("hauled")}),
                ("the saws are worked", most("sawing") > 8.0, most("sawing"))]
