"""Toadstool Atoll's spore bloom (the island: app/game/maps/events/plunder_bay/
toadstool.py; the client's half of this: static/js/worlds/plunder_bay/
toadstool.js).

The toadstools breathe in -- that is the warning -- and out, and for half a
minute the air is full of golden spores and everybody weighs a third of
what they did: a jump goes over the treetops, a fall takes its time, thrown
treasure sails across the island.  A chest or the idol holds its carrier
down more than a jewel does.  As it starts, *cap gems* grow on the tops of
the great caps: on the ones that can be walked to, and on the ones that
cannot -- the tavern's, the mills', the Queen's own.  And every few seconds
a cap puffs a piece of treasure into the air, to be caught on the wing.
Both are feats; what is left on the caps when the spores have settled is
gone.

The bots leap too, but only from mark to mark: the island's ``spores`` has
the marks and, flown against its solids as the map was built, every leap
between two of them that comes down where it should (``light`` in the bloom,
``drop`` with a body's usual weight, for coming down off a cap nobody can
walk down from).  A bot with something to carry home, or after a cap gem,
goes to the nearest mark and takes the quickest chain of leaps there.

At any time a *springcap* throws whoever steps on it, and a *Funnel*
carries whoever is inside it up to its cap (a person's own browser does
both to them; here they are done to the bots).
"""
from __future__ import annotations

import heapq
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ....instance import GRAVITY, JUMP_SPEED, TICK_DT
from ...plunder_twists import Twist, flat, r2, register

LIGHT = 0.34                 # how hard gravity pulls in the bloom ...
HEAVY = {"chest": 0.55, "idol": 0.62}    # ... and on somebody with their arms full
SPRING_BLOOM = 0.8           # a springcap throws this much as hard in the bloom
LIFT_SPEED = 17.0
PUFF_EVERY = (2.2, 3.4)      # how often a cap puffs treasure into the air
PUFF_KINDS = (("pouch", 0.5), ("bar", 0.32), ("gem", 0.18))
FADE = 5.0                   # how long what is left on the caps outlasts the bloom
LOOSE_CAP_SPORES = 58        # (the world's own is 46: a bloom may go over it)
MARK_REACH = 1.8             # this close to a mark is on it
PAUSE = 0.35                 # what a stop between two leaps costs


def _spores_ok(c: Dict[str, int]) -> bool:
    return c.get("spore_blooms", 0) >= 1 and c.get("spore_gems", 0) >= 4 and c.get("spore_leaps", 0) >= 1 and \
        c.get("spore_taken", 0) + c.get("spore_air", 0) >= 1


@register
class Spores(Twist):
    kind = "spores"
    title = "the spore bloom"
    tests = (("the toadstools breathe out, gems grow on the caps and the bots leap for them", _spores_ok,
              lambda c: "%d blooms, %d cap gems, %d taken, %d puffed up, %d caught in the air, %d leaps (%d down off a cap), "
                        "%d sprung, %d carried up a Funnel" % (
                            c.get("spore_blooms", 0), c.get("spore_gems", 0), c.get("spore_taken", 0), c.get("spore_puffs", 0),
                            c.get("spore_air", 0), c.get("spore_leaps", 0), c.get("spore_drops", 0), c.get("spore_springs", 0),
                            c.get("spore_lifts", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        centre = area.get("centre") or [0.0, 0.0, 0.0]
        cx, cz = centre[0], centre[2]
        data = extra.get("spores") or {}
        self.marks: List[List[float]] = [[m[0] + cx, m[1], m[2] + cz] for m in data.get("marks") or []]
        self.sort: List[int] = [int(m[3]) for m in data.get("marks") or []]        # 0 ground, 1 a cap, 2 one nobody can climb
        self.light = self._graph(data.get("light") or [])
        self.drop = self._graph(data.get("drop") or [])
        self.back: List[List[Tuple[int, float, float]]] = [[] for _ in self.marks]
        for i, ways in enumerate(self.light):
            for j, seconds, pace in ways:
                self.back[j].append((i, seconds, pace))
        self.caps = [[c[0] + cx, c[1] + cz, c[2], c[3], c[4]] for c in data.get("caps") or []]
        # the caps nobody can climb: a body up there needs a way down
        self.islands = [c for c in self.caps if any(s == 2 and math.hypot(m[0] - c[0], m[2] - c[1]) < c[2]
                                                    for m, s in zip(self.marks, self.sort))]
        self.springs = [[s[0] + cx, s[1], s[2] + cz, s[3], s[4]] for s in extra.get("springs") or []]
        self.lifts = [[l[0] + cx, l[1] + cz, l[2], l[3], l[4]] for l in extra.get("lifts") or []]
        self.hops = [[h[0] + cx, h[1], h[2] + cz] for h in extra.get("hops") or []]
        self.fields: Dict[Tuple[int, bool], List[float]] = {}
        self.home: Dict[str, int] = {}
        for team, hold in self.w.holds.items():
            best = min((i for i, s in enumerate(self.sort) if s == 0 and self.back[i]),
                       key=lambda i: flat(self.marks[i], hold["p"]), default=-1)
            if best >= 0:
                self.home[team] = best
        self.grown: Dict[int, int] = {}              # a cap gem -> the mark it grew on
        self.air: Dict[int, float] = {}              # what a cap puffed up, until it lands
        self.flying: Dict[int, Dict[str, Any]] = {}  # a bot in mid leap
        self.sprung: Dict[int, float] = {}
        self.next_puff = 0.0
        self.fade_at = 0.0
        self.blooms = 0
        self.filling = False

    def _graph(self, edges: Sequence[Sequence[float]]) -> List[List[Tuple[int, float, float]]]:
        """Leaps by the mark they start from: (to, seconds, how fast over
        the ground)."""
        out: List[List[Tuple[int, float, float]]] = [[] for _ in self.marks]
        for i, j, seconds in edges:
            i, j = int(i), int(j)
            out[i].append((j, float(seconds), flat(self.marks[i], self.marks[j]) / max(0.1, float(seconds))))
        return out

    # -------------------------------------------------------------- the bloom
    def on(self, moment: float) -> None:
        self.blooms += 1
        self.filling = False
        self.next_puff = moment + 1.6
        self.count("spore_blooms")
        self.say("spores", s="on")
        self.grow(moment)

    def off(self, moment: float) -> None:
        self.fade_at = moment + FADE
        self.say("spores", s="off")

    def grow(self, moment: float) -> None:
        """Cap gems: a jewel each on the caps nobody can climb, and on three
        of the others, the same on both sides of the island."""
        w = self.w
        rng = w.rng
        tops = [i for i, s in enumerate(self.sort) if s == 2]
        spots: List[Tuple[int, str]] = []
        for c in self.islands:
            mine = [i for i in tops if math.hypot(self.marks[i][0] - c[0], self.marks[i][2] - c[1]) < c[2]]
            rng.shuffle(mine)
            mine.sort(key=lambda i: math.hypot(self.marks[i][0] - c[0], self.marks[i][2] - c[1]) > 3.0)
            spots += [(i, "gem") for i in mine[:2 if len(mine) > 2 else 1]]
        mid = sum(c[0] for c in self.caps) / max(1, len(self.caps))
        east = [i for i, s in enumerate(self.sort) if s == 1 and self.marks[i][0] > mid + 1.0]
        for i in rng.sample(east, min(3, len(east))):
            twin = min((j for j, s in enumerate(self.sort) if s == 1),
                       key=lambda j: math.hypot(self.marks[j][0] + self.marks[i][0] - 2.0 * mid, self.marks[j][2] - self.marks[i][2]))
            kind = "gem" if rng.random() < 0.4 else "bar"
            spots += [(i, kind), (twin, kind)]
        for i, kind in spots:
            if i in self.grown.values() or w._loose() >= LOOSE_CAP_SPORES:
                continue
            item = w._new_item(kind, self.marks[i], "spew")
            item["feat"] = True
            self.grown[item["id"]] = i
            self.count("spore_gems")

    def puff(self, moment: float) -> None:
        """A cap puffs a piece of treasure high into the air; it comes down,
        in its own time, near some mark a leap or two away."""
        w = self.w
        rng = w.rng
        if not self.caps or w._loose() >= LOOSE_CAP_SPORES:
            return
        c = rng.choice(self.caps)
        ground = [m for m, s in zip(self.marks, self.sort) if s == 0 and 24.0 < math.hypot(m[0] - c[0], m[2] - c[1]) < 74.0]
        if not ground:
            return
        m = rng.choice(ground)
        roll, kind = rng.random(), "pouch"
        for k, share in PUFF_KINDS:
            roll -= share
            if roll <= 0.0:
                kind = k
                break
        origin = [c[0], c[3] + 2.2, c[1]]
        to = [m[0] + rng.uniform(-3.0, 3.0), m[1], m[2] + rng.uniform(-3.0, 3.0)]
        g = GRAVITY * LIGHT
        seconds = rng.uniform(3.6, 4.8)
        v = [(to[0] - origin[0]) / seconds, (to[1] - origin[1] + 0.5 * g * seconds * seconds) / seconds, (to[2] - origin[2]) / seconds]
        item = w._new_item(kind, origin, "spew")
        item["feat"] = True
        w._launch(item, origin, v, moment, LIGHT)
        self.air[item["id"]] = moment
        self.count("spore_puffs")
        self.say("spores", s="puff", p=r2(origin))

    def run(self, dt: float, moment: float) -> None:
        if moment >= self.next_puff:
            self.next_puff = moment + self.w.rng.uniform(*PUFF_EVERY)
            self.puff(moment)

    def tick(self, dt: float, moment: float) -> None:
        super().tick(dt, moment)
        w = self.w
        if w.twist.get("warned") and not self.on_now and not self.filling:
            self.filling = True
            self.say("spores", s="in")
        for iid in list(self.grown):
            item = w.items.get(iid)
            if item is None or item["state"] == "fly":
                self.grown.pop(iid, None)
            elif item["state"] == "carried":
                self.grown.pop(iid, None)
                self.took(item, False)
            elif not self.on_now and moment >= self.fade_at:
                self.grown.pop(iid, None)
                w.items.pop(iid, None)
                w.items_dirty = True
        for iid in list(self.air):
            item = w.items.get(iid)
            if item is None or item["state"] == "ground":
                self.air.pop(iid, None)
            elif item["state"] == "carried":
                self.air.pop(iid, None)
                self.took(item, True)
        self.carry_up(dt, moment)

    def took(self, item: Dict[str, Any], air: bool) -> None:
        """Somebody has a cap gem, or caught what a cap puffed up."""
        p = self.w.players.get(item["by"])
        if p is None:
            return
        self.count("spore_air" if air else "spore_taken")
        self.w.badge(p, "pb_spores")
        self.say("spores", s="took", who=p.pid, p=r2(p.pos), air=1 if air else 0)
        if p.brain is not None:
            self.w.callout(p.brain, ["caught it!", "out of the air", "mine"] if air else
                           ["cap gem!", "got one off the top", "the view up here", "wheee"], "pb_spores_got", chance=0.4, every=20.0)

    # --------------------------------------------------- springs and Funnels
    def lift_at(self, pos: Sequence[float]) -> Optional[List[float]]:
        for l in self.lifts:
            if abs(pos[0] - l[0]) < l[2] and abs(pos[2] - l[1]) < l[2] and l[3] - 1.0 < pos[1] < l[4]:
                return l
        return None

    def carry_up(self, dt: float, moment: float) -> None:
        """The springcaps and the Funnels, for the bots."""
        for brain in self.bots():
            p = brain.p
            if not p.alive or p.pid in self.flying:
                continue
            l = self.lift_at(p.pos)
            if l is not None:
                if not p.extra.get("spore_lift"):
                    p.extra["spore_lift"] = True
                    self.count("spore_lifts")
                brain.airborne = True
                brain.climb = None
                want = LIFT_SPEED if p.pos[1] < l[4] - 2.0 else 3.0
                brain.vy += (want - brain.vy) * min(1.0, dt * 7.0)
                rims = [m for m, s in zip(self.marks, self.sort) if s == 1 and math.hypot(m[0] - l[0], m[2] - l[1]) < 14.0]
                if rims:
                    # up through the hollow, then off to one side of it
                    out = min(rims, key=lambda m: flat(m, brain.dest) if brain.dest else 0.0)
                    brain.waypoints = [list(out) if p.pos[1] > l[4] - 2.6 else [l[0], p.pos[1], l[1]]]
                    brain.dest_key = "pb_lift"
                    brain.repath_at = moment + 1.0
                continue
            p.extra.pop("spore_lift", None)
            if brain.airborne or moment < self.sprung.get(p.pid, 0.0):
                continue
            for s in self.springs:
                if abs(p.pos[1] - s[1]) < 0.6 and math.hypot(p.pos[0] - s[0], p.pos[2] - s[2]) < s[3] - 0.4:
                    self.sprung[p.pid] = moment + 3.0
                    brain.airborne = True
                    brain.vy = s[4] * (SPRING_BLOOM if self.on_now else 1.0)
                    self.count("spore_springs")
                    break

    # ---------------------------------------------------------- a bot's leaps
    def mark_at(self, pos: Sequence[float], reach: float = MARK_REACH) -> Optional[int]:
        best, best_d = None, reach
        for i, m in enumerate(self.marks):
            d = flat(m, pos)
            if d < best_d and abs(m[1] - pos[1]) < 1.8:
                best, best_d = i, d
        return best

    def island(self, pos: Sequence[float]) -> Optional[List[float]]:
        """The cap nobody can climb that this body is up on, if it is."""
        for c in self.islands:
            if math.hypot(pos[0] - c[0], pos[2] - c[1]) < c[2] + 0.5 and pos[1] > c[4] - 1.0:
                return c
        return None

    def field(self, goal: int, slow: bool) -> List[float]:
        """The seconds from every mark to ``goal`` by leaps (``slow``: only
        those somebody with a chest is quick enough for)."""
        key = (goal, slow)
        found = self.fields.get(key)
        if found is not None:
            return found
        fastest = 15.6 if slow else 20.6
        dist = [1e9] * len(self.marks)
        dist[goal] = 0.0
        todo = [(0.0, goal)]
        while todo:
            d, n = heapq.heappop(todo)
            if d > dist[n]:
                continue
            for i, seconds, pace in self.back[n]:
                if pace > fastest:
                    continue
                nd = d + seconds + PAUSE
                if nd < dist[i]:
                    dist[i] = nd
                    heapq.heappush(todo, (nd, i))
        self.fields[key] = dist
        return dist

    def leap(self, brain, to: int, light: bool, moment: float) -> bool:
        """Off, and over to mark ``to``: as fast over the ground as brings it
        down there."""
        p = brain.p
        w = self.w
        m = self.marks[to]
        g = GRAVITY * (LIGHT if light else 1.0)
        root = JUMP_SPEED * JUMP_SPEED - 2.0 * g * (m[1] - p.pos[1] + 0.8)
        if root <= 0.0:
            return False
        seconds = (JUMP_SPEED + math.sqrt(root)) / g
        item = w._carried(p)
        pace = brain.speed * (w_speed(item["kind"]) if item is not None else 1.0)
        need = flat(p.pos, m) / seconds
        if need > pace + 0.6:
            return False
        brain.airborne = True
        brain.climb = None
        brain.vy = JUMP_SPEED + 0.5 * g * TICK_DT
        brain.waypoints = [list(m)]
        brain.dest_key = "pb_leap"
        brain.repath_at = moment + seconds + 0.5
        self.flying[p.pid] = {"to": list(m), "until": moment + seconds + 1.5, "t0": moment, "light": light,
                              "pace": max(0.05, min(1.0, need / max(1.0, pace)))}
        self.count("spore_leaps")
        if not light:
            self.count("spore_drops")
        return True

    def gem_for(self, brain, mind: Dict[str, Any], moment: float) -> Optional[int]:
        """The cap gem worth going for: the mark it is on."""
        w = self.w
        p = brain.p
        best, best_s, best_key = None, 0.0, ""
        for iid, i in self.grown.items():
            item = w.items.get(iid)
            key = "s%d" % iid
            if item is None or item["state"] != "ground" or w._claimed(key, p, moment):
                continue
            cost = self.field(i, False)
            near = min((flat(m, p.pos) / 17.0 + cost[k] for k, m in enumerate(self.marks)
                        if self.sort[k] < 2 and abs(m[1] - p.pos[1]) < 8.0), default=1e9)
            if near > 26.0:
                continue
            s = (9.0 if item["kind"] == "gem" else 6.0) / (near + 6.0)
            if s > best_s:
                best, best_s, best_key = i, s, key
        if best is not None:
            w._claim(best_key, p, moment)
        return best

    def catch(self, brain, moment: float) -> bool:
        """Get under something a cap has puffed up, if there is time to."""
        w = self.w
        p = brain.p
        best, best_s, best_id = None, 1e9, 0
        for iid in self.air:
            item = w.items.get(iid)
            fly = (item or {}).get("fly")
            if not fly or fly.get("to") is None or self.island(fly["to"]) is not None:
                continue
            left = fly["t0"] + fly["T"] - moment
            d = flat(fly["to"], p.pos)
            if left < 0.2 or d / 19.0 > left + 0.3 or abs(fly["to"][1] - p.pos[1]) > 6.0 or w._claimed("a%d" % iid, p, moment):
                continue
            if d < best_s:
                best, best_s, best_id = fly["to"], d, iid
        if best is None:
            return False
        w._claim("a%d" % best_id, p, moment)
        if best_s < 1.2:
            brain.waypoints = []
        else:
            brain.go(list(best), "pb_catch%d" % best_id, precise=True)
        w.doing(brain, "getting under some treasure that is coming down")
        return True

    def come_down(self, brain, moment: float, cap: Sequence[float]) -> bool:
        """The spores have settled and a bot is up on a cap there is no way
        down from but one: to a mark a plain leap goes from, and off."""
        p = brain.p
        here = self.mark_at(p.pos)
        if brain.airborne:
            return True
        if here is not None and self.drop[here]:
            for j, _, _ in sorted(self.drop[here], key=lambda q: q[1]):
                if self.leap(brain, j, False, moment):
                    self.w.doing(brain, "coming down off the top")
                    return True
        ways = [i for i, m in enumerate(self.marks) if self.drop[i] and i != here and
                math.hypot(m[0] - cap[0], m[2] - cap[1]) < cap[2] and m[1] > cap[4] - 1.0]
        if ways:
            brain.go(list(self.marks[min(ways, key=lambda i: flat(self.marks[i], p.pos))]), "pb_down", precise=True)
        else:
            dx, dz = p.pos[0] - cap[0], p.pos[2] - cap[1]
            d = math.hypot(dx, dz) or 1.0
            brain.waypoints = [[cap[0] + dx / d * (cap[2] + 5.0), cap[4] - 12.0, cap[1] + dz / d * (cap[2] + 5.0)]]
            brain.dest_key = "pb_down"
            brain.repath_at = moment + 2.0
        self.w.doing(brain, "looking for a way down")
        return True

    def bot_job(self, brain, mind: Dict[str, Any], moment: float,
                item: Optional[Dict[str, Any]]) -> bool:
        w = self.w
        p = brain.p
        fly = self.flying.get(p.pid)
        if fly is not None:
            if moment < fly["until"] and (brain.airborne or moment < fly["t0"] + 0.2):
                if brain.dest_key != "pb_leap":
                    brain.waypoints = [list(fly["to"])]
                    brain.dest_key = "pb_leap"
                brain.repath_at = moment + 1.0
                w.doing(brain, "sailing over the treetops")
                return True
            self.flying.pop(p.pid, None)
        cap = self.island(p.pos)
        left = float(w.twist.get("until", 0.0)) - moment if self.on_now else 0.0
        if cap is not None and left < 5.0:
            return self.come_down(brain, moment, cap)
        if left < 3.0 or p.extra.get("pb_act") or self.lift_at(p.pos) is not None:
            return False
        if mind.get("spore_run") != self.blooms:
            mind["spore_run"] = self.blooms
            mind["spore_keen"] = brain.rng.random() < 0.72 + 0.25 * brain.t("chaos", 0.1)
        if not mind.get("spore_keen") and cap is None:
            return False
        slow = item is not None and item["kind"] in HEAVY
        if item is None and cap is None and self.catch(brain, moment):
            return True
        if item is not None:
            goal = self.home.get(p.team)
        else:
            goal = self.gem_for(brain, mind, moment)
            if goal is None and cap is not None:
                goal = self.home.get(p.team)             # nothing up here: down again, the quick way
        if goal is None:
            return False
        cost = self.field(goal, slow)
        here = self.mark_at(p.pos)
        if here == goal:
            return False
        if here is not None and not brain.airborne:
            for j, seconds, pace in sorted(self.light[here], key=lambda q: q[1] + cost[q[0]]):
                if cost[j] >= cost[here] or cost[j] > 1e8:
                    break
                if seconds + 1.0 > left or (self.sort[j] == 2 and seconds + 7.0 > left):
                    continue
                if self.leap(brain, j, True, moment):
                    w.doing(brain, "leaping for home with it" if item is not None else "leaping for a cap gem")
                    w.callout(brain, ["wheee", "I can fly", "light as a feather", "over the treetops"], "pb_spores",
                              chance=0.25, every=25.0)
                    return True
        if brain.airborne:
            return False
        # to a mark to leap from: the one that gets it there soonest
        best, best_s = None, 1e9
        for i, m in enumerate(self.marks):
            if i == here or cost[i] > 1e8 or (self.sort[i] == 2 and cap is None):
                continue
            d = flat(m, p.pos)
            if d > 46.0 or abs(m[1] - p.pos[1]) > 7.0:
                continue
            s = d / (13.0 if slow else 17.0) + cost[i]
            if s < best_s:
                best, best_s = i, s
        if best is None:
            return False
        if item is not None and best_s > flat(p.pos, self.marks[goal]) / (12.0 if slow else 15.0) + 1.5:
            return False                                 # as quick on foot
        brain.go(list(self.marks[best]), "pb_mark%d" % best, precise=True)
        w.doing(brain, "running for a place to leap from")
        return True

    def bot_urgent(self, brain) -> bool:
        return brain.p.pid in self.flying or (not self.on_now and self.island(brain.p.pos) is not None)

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Nobody walks to the top of a cap that cannot be climbed, or takes
        the long hop to a toadstool standing in a hole."""
        if self.island(pos) is not None or any(flat(h, pos) < 5.0 and abs(h[1] - pos[1]) < 3.0 for h in self.hops):
            return 0.0
        return 1.0

    def move_scale(self, player) -> float:
        fly = self.flying.get(player.pid)
        return fly["pace"] if fly is not None else 1.0

    def gravity(self, player) -> float:
        fly = self.flying.get(player.pid)
        if fly is not None:
            return LIGHT if fly["light"] else 1.0
        if self.lift_at(player.pos) is not None:
            return 0.0
        brain = player.brain
        if self.on_now and brain is not None and brain.airborne and player.pos[1] < brain.ground[1] - 3.0:
            return LIGHT                                 # (a hop up a step stays a hop; a fall is a float)
        return 1.0

    def loot_gravity(self) -> float:
        return LIGHT if self.on_now else 1.0

    # -------------------------------------------------------------- the client
    def hud(self) -> Dict[str, Any]:
        """Who is richest (the shy one goes after them)."""
        rich, most = 0, 0.0
        for pid, stats in self.w.round_stats.items():
            if stats.get("plunder", 0.0) > most and pid in self.w.players:
                rich, most = pid, stats["plunder"]
        return {"rich": rich}

    def snapshot(self) -> Any:
        return {"g": sorted(self.grown)} if self.grown else None

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_spores", "s": "on", "quiet": 1, "ago": 5.0})


def w_speed(kind: str) -> float:
    """How fast somebody goes with this in hand (the world's own numbers)."""
    from ...plunder_bay import CARRY_SPEED
    return CARRY_SPEED[kind]
