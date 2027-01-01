"""The rules Hotel Edelweiss brings: an avalanche.

The crack is heard all over the house; seven seconds later the mountain is at
the back door.  Five of the twelve great ways through the hotel fill with snow
(never so many that a room is cut off), the lamps go for a few seconds, and
whoever was out in the lanes, in the yard or on the lodge's deck is carried off
down the hill and left in the garden, white from head to foot.  For half a
minute you find out who you are shut in with.  Holding E by a wall of snow digs
it out again, from either side; towards the end the porters open what is left.

What the place always does: the sign at the echo point asks people not to
yodel.  Three yodels one on top of another, and the mountain comes early -- once
a case.  The bell on the desk and the bell in the chapel can be rung by
anybody, which everybody hears; and Barry can be patted."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .... import instance as engine
from ....instance import Player
from ...whodunit_twists import Act, Twist, flat, r2, register

SHUT = 5                                   # how many ways through it fills
DIG = 3.0                                  # seconds to dig one out
DIG_REACH = 4.4
LIGHTS = 8.0                               # seconds before the lamps are steady again
RUSH = 3.0                                 # how long the slide runs down the lanes
SWEEP = 46.0                               # how fast it carries people
PORTERS = 1.5                              # seconds the porters take over each at the end
YODELS, WITHIN = 3, 14.0                   # so many, in so many seconds, wake the mountain

WARNED = ("Avalanche! Get inside!", "the mountain's coming down", "OFF THE LANES", "that was not thunder")
SHUT_IN = ("great, we are snowed in with a murderer", "the door is just... snow", "who has a shovel",
           "nobody leaves the hotel then")


@register
class Avalanche(Twist):
    kind = "avalanche"
    title = "the avalanche"
    every, lasts, warns = (30.0, 44.0), 30.0, 7.0
    shadows = False                        # (only while the lamps are out: see ``on``)
    badge = "wd_snowbound"
    tests = (
        ("the snow shuts three ways or more, every time",
         lambda c: c.get("edel_slides", 0) >= 1 and c.get("edel_shut", 0) >= 3 * c.get("edel_slides", 0),
         lambda c: "%d in %d slides" % (c.get("edel_shut", 0), c.get("edel_slides", 0))),
        ("bots dig their way out", lambda c: c.get("edel_dug", 0) >= 1, lambda c: c.get("edel_dug", 0)),
        ("everybody the slide took was put down again",
         lambda c: c.get("edel_swept", 0) == c.get("edel_landed", 0),
         lambda c: "%d of %d" % (c.get("edel_landed", 0), c.get("edel_swept", 0))),
    )

    # =========================================================== the case
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, List[Dict[str, Any]]]) -> None:
        self.plugs = {q["key"]: q for q in extra.get("plugs") or []}
        self.order = [q["key"] for q in extra.get("plugs") or []]
        self.lanes = []
        for lane in extra.get("lanes") or []:
            way = [list(q) for q in lane["way"]]
            run = [0.0]
            for a, c in zip(way, way[1:]):
                run.append(run[-1] + math.dist(a, c))
            self.lanes.append({"box": lane["box"], "way": way, "run": run})
        self.digs = points.get("dig") or []
        self.safe = [m for m in self.marks("roam") if self._lane(m, 6.0) is None]
        self.echo = (self.marks("echo") or [None])[0]
        self.desk = (self.marks("desk") or [None])[0]
        self.rope = (self.marks("rope") or [None])[0]
        self.barry = (self.marks("barry") or [None])[0]
        self.pick: List[str] = []
        self._plan_again(0.0)
        self.riding: Dict[int, Dict[str, Any]] = {}
        self.struck_at = -1e9
        self.digging: List[List[int]] = []
        self.yodels: List[float] = []
        self.woken = False
        self.quiet: Dict[Tuple[int, str], float] = {}
        self.whims: Dict[int, Dict[str, Any]] = {}
        self.dark = self.shadows = False

    def live(self, moment: float) -> None:
        # some guests have a whim: to see whether the sign at the echo point
        # means it, to ring something, to pat the dog
        bots = [p.pid for p in self.guests() if p.brain is not None]
        self.rng.shuffle(bots)
        for pid, (kind, at, n, say) in zip(bots, (("yodel", self.echo, 3, "off to see if the sign means it"),
                                                  ("pat", self.barry, 2, "going to pat Barry"),
                                                  ("toll", self.rope, 2, "off to ring the chapel bell"),
                                                  ("ring", self.desk, 1, "ringing for the porter"))):
            if at is not None and self.rng.random() < 0.6:
                start = moment + self.rng.uniform(8.0, 70.0)
                self.whims[pid] = {"kind": kind, "at": at, "n": n, "say": say, "from": start, "to": start + 50.0}

    # ========================================================== the slide
    def tick(self, playing: List[Player], dt: float, moment: float) -> None:
        """Which ways it will fill is worked out well beforehand, a doorway at
        a time (each means walking the whole house once: see ``cut_by``)."""
        if self.on_now or len(self.plan) >= SHUT or moment < self.next_try:
            return
        self.next_try = moment + 0.3
        if self.w._detoured() is None:     # (a new server, still finding its way about)
            return
        if not self.untried:
            self.next_try = moment + 1e9
            return
        key = self.untried.pop()
        if not self.cut_by(self.plan + [key]):
            self.plan.append(key)

    def _plan_again(self, moment: float) -> None:
        self.plan: List[str] = []
        self.untried = self.solid_keys("snow")
        self.rng.shuffle(self.untried)
        self.next_try = moment + 1.0

    def on(self, moment: float) -> None:
        self.struck_at = moment
        self.dark = self.shadows = True
        self.pick = list(self.plan) or self.pick_solids("snow", SHUT)
        shut = self.solids(self.pick, True)
        self.count("edel_slides")
        self.count("edel_shut", len(shut))
        self.say("slide", keys=self.pick)

    def run(self, playing: List[Player], dt: float, moment: float) -> None:
        since = moment - self.struck_at
        if self.dark and since > LIGHTS:
            self.dark = self.shadows = False
        if since < RUSH:
            for p in playing:
                if p.pid not in self.riding:
                    lane = self._lane(p.pos, 0.0)
                    if lane is not None:
                        self._take(p, lane, moment)
        for pid in list(self.riding):
            self._ride(pid, moment)
        self._who_digs(playing)
        # at the end the porters have shovels for everybody
        rest = [k for k in self.pick if self.solid_on(k)]
        if rest and self.left_of_it < PORTERS * len(rest):
            self.solids(rest[0], False)
            self.say("dug", key=rest[0], id=0)

    def off(self, moment: float) -> None:
        for pid in list(self.riding):
            self._land(pid)
        self.solids("snow", False)
        self.pick = []
        self._plan_again(moment)
        self.digging = []
        self.dark = self.shadows = False

    def left(self, player: Player) -> None:
        if self.riding.pop(player.pid, None) is not None:
            self.count("edel_landed")
        self.whims.pop(player.pid, None)

    def killed(self, victim: Player, killer: Optional[Player], weapon: str) -> None:
        if self.riding.pop(victim.pid, None) is not None:
            self.count("edel_landed")
            self.let_go(victim)

    def _lane(self, pos: Sequence[float], pad: float) -> Optional[Dict[str, Any]]:
        """The lane ``pos`` is in, if it is in one."""
        for lane in self.lanes:
            x0, x1, z0, z1, y0, y1 = lane["box"]
            if x0 - pad <= pos[0] <= x1 + pad and z0 - pad <= pos[2] <= z1 + pad and y0 <= pos[1] <= y1:
                return lane
        return None

    def _take(self, p: Player, lane: Dict[str, Any], moment: float) -> None:
        """Off their feet, at the point of the lane's way nearest them."""
        way, run = lane["way"], lane["run"]
        best, at = 1e9, 0.0
        for i, (a, c) in enumerate(zip(way, way[1:])):
            ab = [c[k] - a[k] for k in range(3)]
            long = sum(v * v for v in ab) or 1.0
            u = max(0.0, min(1.0, sum((p.pos[k] - a[k]) * ab[k] for k in range(3)) / long))
            q = [a[k] + ab[k] * u for k in range(3)]
            d = flat(q, p.pos) + abs(q[1] - p.pos[1])
            if d < best:
                best, at = d, run[i] + math.sqrt(long) * u
        start = self._along(lane, at)
        # (no two of them come down in one heap)
        side = ((p.pid * 37) % 7 - 3) * 1.15
        self.riding[p.pid] = {"lane": lane, "at": moment, "from": at, "side": side,
                              "off": [p.pos[k] - start[k] for k in range(3)]}
        self.count("edel_swept")
        self.say("swept", id=p.pid, secs=round((run[-1] - at) / SWEEP, 2))
        self.event("wd_swept", p)
        self.score(p, 0, "swept")

    def _along(self, lane: Dict[str, Any], s: float) -> List[float]:
        way, run = lane["way"], lane["run"]
        for i in range(len(way) - 1):
            if s <= run[i + 1] or i == len(way) - 2:
                u = max(0.0, min(1.0, (s - run[i]) / max(0.001, run[i + 1] - run[i])))
                return [way[i][k] + (way[i + 1][k] - way[i][k]) * u for k in range(3)]
        return list(way[-1])

    def _ride(self, pid: int, moment: float) -> None:
        p = self.player(pid)
        ride = self.riding[pid]
        if p is None:
            self.riding.pop(pid)
            self.count("edel_landed")
            return
        t = moment - ride["at"]
        s = ride["from"] + SWEEP * t
        if s >= ride["lane"]["run"][-1]:
            self._land(pid)
            return
        q = self._along(ride["lane"], s)
        k = max(0.0, 1.0 - t / 0.6)
        self.carry(p, [q[0] + ride["off"][0] * k + ride["side"] * (1.0 - k),
                       q[1] + ride["off"][1] * k + 1.0 + 0.9 * abs(math.sin(t * 7.0 + pid)),
                       q[2] + ride["off"][2] * k])

    def _land(self, pid: int) -> None:
        ride = self.riding.pop(pid)
        self.count("edel_landed")
        p = self.player(pid)
        if p is None:
            return
        end = ride["lane"]["way"][-1]
        spot = [end[0] + ride["side"], end[1], end[2] + ((pid * 13) % 5 - 2) * 1.2]
        self.let_go(p, self.ground([spot[0], spot[1] + 1.5, spot[2]]))

    def _who_digs(self, playing: List[Player]) -> None:
        """Who is at it just now, for the screens: [[pid, which], ...]."""
        out = []
        for p in playing:
            if p.brain is None:
                act = p.extra.get("act") or {}
                if act.get("k") == "dig" and act.get("key") in self.plugs:
                    out.append([p.pid, self.order.index(act["key"])])
            else:
                mind = self.w._mind(p)
                if mind.get("act_since") is not None and mind.get("edel_key") in self.plugs and \
                        self.solid_on(mind["edel_key"]):
                    out.append([p.pid, self.order.index(mind["edel_key"])])
        self.digging = out

    # ========================================================= holding E
    def what_here(self, player: Player, moment: float) -> Optional[Act]:
        if player.pid in self.riding:
            return None
        if self.on_now:
            m = self._dig_near(player)
            if m is not None:
                return ("dig", m["key"], DIG, "dig the snow out")
        for point, kind, label in ((self.echo, "yodel", "yodel (the sign says not to)"), (self.desk, "ring", "ring for the porter"),
                                   (self.rope, "toll", "pull the bell-rope"), (self.barry, "pat", "pat Barry")):
            if point is not None and abs(player.pos[0] - point[0]) < 4.2 and abs(player.pos[2] - point[2]) < 4.2 and \
                    abs(player.pos[1] - point[1]) < 4.0 and moment >= self.quiet.get((player.pid, kind), 0.0):
                return (kind, 0, 0.0, label)
        return None

    def _dig_near(self, player: Player) -> Optional[Dict[str, Any]]:
        best, near = None, DIG_REACH
        for m in self.digs:
            if abs(m["p"][1] - player.pos[1]) < 4.0 and abs(m["p"][0] - player.pos[0]) < near + 4.0 and self.solid_on(m["key"]):
                # (a wide doorway can be dug anywhere along it)
                q = self.plugs[m["key"]]
                wide = max(0.0, q["w"] / 2.0 - 1.6)
                dx, dz = player.pos[0] - m["p"][0], player.pos[2] - m["p"][2]
                if q["axis"] == "x":
                    dx = max(0.0, abs(dx) - wide)
                else:
                    dz = max(0.0, abs(dz) - wide)
                d = math.hypot(dx, dz)
                if d < near:
                    best, near = m, d
        return best

    def do(self, player: Player, kind: str, key: Any, moment: float) -> None:
        if kind == "dig":
            if not self.solid_on(key):
                return
            self.solids(key, False)
            self.count("edel_dug")
            self.say("dug", key=key, id=player.pid)
            self.event("wd_dug", player, where=self.plugs[key]["label"])
            self.score(player, 2, "dug", badge="wd_dug")
            self.refresh()
            return
        self.quiet[(player.pid, kind)] = moment + (2.6 if kind == "yodel" else 2.0)
        whim = self.whims.get(player.pid)
        if whim is not None and whim["kind"] == kind:
            whim["n"] -= 1
            if whim["n"] <= 0:
                del self.whims[player.pid]
        if kind == "yodel":
            self._yodel(player, moment)
        else:
            self.say(kind, id=player.pid)
            self.count("edel_" + kind)

    def _yodel(self, player: Player, moment: float) -> None:
        self.yodels = [t for t in self.yodels if moment - t < WITHIN] + [moment]
        n = len(self.yodels)
        self.count("edel_yodels")
        self.say("yodel", id=player.pid, n=n)
        self.event("wd_yodel", player)
        if n >= YODELS and not self.woken and not self.on_now and not self.coming:
            self.woken = True
            self.count("edel_woken")
            # the mountain was only waiting to be asked (the warning goes out at once)
            self.w.twist["next"] = min(self.w.twist["next"], moment + self.warns + 0.4)
            self.say("woken", id=player.pid)

    # ======================================================== the screens
    def snapshot(self) -> Any:
        return {"d": self.digging} if self.digging else None

    def hud(self) -> Dict[str, Any]:
        # (how long until midnight: the clock on the gable goes by it)
        return {"l": round(max(0.0, self.w.round_ends - engine.now()), 1)}

    # =========================================================== the bots
    def _mind(self, brain) -> Dict[str, Any]:
        """A bot makes up its mind once a slide: whether it runs, whether it
        digs, how long it stands there first."""
        mind = self.w._mind(brain.p)
        n = self.w.counts["twists"] + (0 if self.on_now else 1)
        if mind.get("edel_n") != n:
            mind["edel_n"] = n
            mind["edel_slow"] = self.rng.random() < 0.14 + 0.1 * (1.0 - getattr(brain, "skill", 0.5))
            mind["edel_dig"] = self.rng.random() < (0.22 if self.is_murderer(brain.p) else 0.5)
            mind["edel_wait"] = self.rng.uniform(1.0, 7.0)
            mind["edel_key"] = None
        return mind

    def bot(self, brain, role: str) -> bool:
        return brain.p.pid in self.riding      # (nothing to be done about it)

    def flee(self, brain, role: str):
        """Out of the lanes before it comes; one or two are always slow."""
        moment = engine.now()
        if not self.coming and not (self.on_now and moment - self.struck_at < RUSH):
            return None
        mind = self._mind(brain)
        p = brain.p
        self.callout(brain, WARNED, "edel_warned", 0.1, 60.0)
        if mind["edel_slow"] or self._lane(p.pos, 5.0) is None or not self.safe:
            return None
        to = min(self.safe, key=lambda m: flat(m, p.pos) + 2.0 * abs(m[1] - p.pos[1]))
        return to, "getting out of the avalanche's way"

    def job(self, brain, role: str) -> Optional[Dict[str, Any]]:
        p = brain.p
        moment = engine.now()
        if self.on_now:
            mind = self._mind(brain)
            since = moment - self.struck_at
            if since > 2.0:
                self.callout(brain, SHUT_IN, "edel_shut_in", 0.05, 80.0)
            if not mind["edel_dig"] or since < mind["edel_wait"] or self.left_of_it < 3.0:
                mind["edel_key"] = None
                return None
            m = self._dig_for(p, mind)
            if m is None:
                mind["edel_key"] = None
                return None
            mind["edel_key"] = m["key"]
            return {"at": m["p"], "r": 2.6, "act": True, "key": "edeldig%d_%d" % (m["i"], m["side"]),
                    "say": "digging out %s" % self.plugs[m["key"]]["label"]}
        whim = self.whims.get(p.pid)
        if whim is not None and not self.coming and whim["from"] <= moment <= whim["to"]:
            return {"at": whim["at"], "r": 3.0, "act": True, "key": "edel_" + whim["kind"], "say": whim["say"]}
        return None

    def _dig_for(self, p: Player, mind: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """The snow this bot will go and dig: the nearest, and not where two
        are at it already."""
        busy: Dict[str, int] = {}
        for q in self.guests():
            if q.brain is not None and q is not p:
                k = self.w._mind(q).get("edel_key")
                if k:
                    busy[k] = busy.get(k, 0) + 1
        best, near = None, 62.0
        for m in self.digs:
            if not self.solid_on(m["key"]) or busy.get(m["key"], 0) >= 2:
                continue
            d = flat(m["p"], p.pos) + 2.5 * abs(m["p"][1] - p.pos[1]) - (8.0 if m["key"] == mind.get("edel_key") else 0.0)
            if d < near:
                best, near = m, d
        return best

    def context(self) -> List[str]:
        out = ["It is New Year's Eve, 1927, in a grand hotel in the Alps. The pass is shut, the funicular is not running, "
               "and at midnight there is cake."]
        shut = [self.plugs[k]["label"] for k in self.pick if k in self.plugs and self.solid_on(k)]
        if shut:
            out.append("An avalanche has filled these with snow: %s. Anybody can dig one out (it takes three seconds)." % ", ".join(shut))
        elif self.coming:
            out.append("There has just been a crack from the mountain: an avalanche is coming. The lanes either side of the "
                       "hotel, the yard behind it and the lodge's deck are where it comes down.")
        return out
