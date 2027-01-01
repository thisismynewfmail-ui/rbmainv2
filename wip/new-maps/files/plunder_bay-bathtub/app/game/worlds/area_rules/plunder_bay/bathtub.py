"""The bubbles of Rub-a-Dub Bay (the place: app/game/maps/events/plunder_bay/
bathtub.py; the client's half: static/js/worlds/plunder_bay/bathtub.js).

The tap runs, the bath foams up, and for half a minute great bubbles come up
off the bottom at the ``bubble`` marks, each the world's own creature
(:class:`~app.game.worlds.plunder_bay.Npc`), so that a shot from anybody's
weapon finds it:

* **Step or jump into an empty one** and it closes round you: up it goes --
  over cliffs, over rivals, over the duck -- while you steer it, gently, in no
  hurry at all.  Whatever you were carrying comes too: a chest goes home over
  everybody's heads at very nearly the speed it would have been walked.  It
  lets you go when you jump (or press E), or when it is worn out.
* **Bursting one**: a shot, a blast, a blade, a sharp elbow from somebody of
  the other crew, or their bubble bumping yours -- and firing out of your own
  does it just as well.  A rival's bubble bursts and whatever they had in
  their arms comes down on its own; that is a feat, and so is what you catch.
* **Some have something in them**: treasure the drain has given back.  Touch
  one and it is yours, or shoot it down out of the sky.

Bots with a chest or a long walk home look for a bubble and ride it to their
own hatch; the others shoot down what has treasure in it, jump for what they
can reach, and shoot at rivals going over because they shoot at rivals.

A person's own browser does the floating (the client half's ``afterStep``);
the server keeps the bubble round them, lets nobody hover without one, and
floats its bots itself.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from ...plunder_twists import Twist, creature, flat, r2, register

creature("bubble", 20, half=3.3, height=7.8, head=99.0, name="a bubble", aim=(3.6, 4.4))

R = 4.2                     # a full-grown bubble
SWELL = 1.4                 # it is this long growing on the water before it lets go
EVERY = (0.5, 0.9)          # how often another comes up
MOST = 20                   # as many at once as will do
DRIFT = 2.4                 # how fast an empty one goes up ...
WANDER = 1.6                # ... and sideways
LAST = (13.0, 17.0)         # how long an empty one lasts
TOP = 56.0                  # and how high it gets
LOADED = 0.36               # how many of them have something in them
KINDS = (("pouch", 0.46), ("bar", 0.32), ("gem", 0.19), ("chest", 0.03))
LIFT = 7.0                  # with somebody in it: how fast it climbs ...
CEILING = 50.0              # ... to where (their feet)
STEER = 0.62                # and how much of a run they can steer it at
RIDE = 15.0                 # it is worn out after this long
AGAIN = 2.5                 # out of one, this long before the next will have you
PIN = 5.6                   # an elbow this close bursts a rival's
LOOSE_MOST = 54             # no more treasure than this lying about
HOME = 8.0                  # let go over your own ship and banked this soon: floated home
CRUISE = 40.0               # how high a bot takes one
FOAMY = 0.88                # wading through foam


def _ok(c: Dict[str, int]) -> bool:
    return c.get("bubble_up", 0) >= 6 and c.get("bubble_rides", 0) >= 1 and c.get("bubble_pops", 0) >= 1


@register
class Bubbles(Twist):
    kind = "bubbles"
    title = "the bubbles"
    npc_kinds = ("bubble",)
    tests = (("the bubbles come up, carry pirates and burst", _ok,
              lambda c: "%d came up, %d rides (%d with a load, %d floated home), %d burst (%d of them rivals'), %d gave up "
                        "treasure, %d shot at by bots" % (
                            c.get("bubble_up", 0), c.get("bubble_rides", 0), c.get("bubble_loads", 0), c.get("bubble_home", 0),
                            c.get("bubble_pops", 0), c.get("bubble_rival", 0), c.get("bubble_loot", 0),
                            c.get("bubble_shots", 0))),)

    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, List[Dict[str, Any]]]) -> None:
        super().setup(area, extra, points)
        self.vents = self.marks("bubble")
        self.quiet: List[float] = [0.0] * len(self.vents)      # when each may give another
        self.next = 0.0
        self.riders: Dict[int, int] = {}                       # who is in which bubble
        self.again: Dict[int, float] = {}
        self.floated: Dict[int, Dict[str, Any]] = {}           # who was let go over their own ship with what

    # ------------------------------------------------------------- the bubbles
    def on(self, moment: float) -> None:
        self.next = moment + 0.3
        self.quiet = [0.0] * len(self.vents)
        self.say("bubbles", s="on")

    def off(self, moment: float) -> None:
        for npc in self.bubbles():
            if npc.data.get("rider"):
                npc.data["until"] = min(npc.data["until"], moment + 6.0)
            else:
                npc.data["end"] = min(npc.data["end"], moment + self.w.rng.uniform(0.2, 3.0))
        self.say("bubbles", s="off")

    def bubbles(self) -> List[Any]:
        return [n for n in self.w.npcs.values() if n.alive and n.kind == "bubble"]

    def run(self, dt: float, moment: float) -> None:
        if moment < self.next or not self.vents:
            return
        self.next = moment + self.w.rng.uniform(*EVERY)
        live = self.bubbles()
        if len(live) >= MOST:
            return
        ready = [k for k, at in enumerate(self.vents) if moment >= self.quiet[k] and
                 all(flat(n.pos, at) > 9.0 or n.pos[1] > 14.0 for n in live)]
        if ready:
            # sooner where there is somebody about to see it
            near = [k for k in ready if any(flat(p.pos, self.vents[k]) < 46.0 for p in self.w.playing())]
            self.blow(self.w.rng.choice(near if near and self.w.rng.random() < 0.7 else ready), moment)

    def blow(self, k: int, moment: float) -> None:
        w = self.w
        at = self.vents[k]
        self.quiet[k] = moment + w.rng.uniform(4.0, 7.0)
        npc = w._new_npc("bubble", [at[0], w.water_y - R * 0.7, at[2]], 1.0)
        npc.state = "rise"
        a = w.rng.uniform(0.0, math.tau)
        kind = ""
        if w.rng.random() < LOADED and w._loose() < LOOSE_MOST:
            roll = w.rng.random()
            for name, share in KINDS:
                roll -= share
                if roll <= 0.0:
                    kind = name
                    break
        npc.data.update({"ready": moment + SWELL, "end": moment + SWELL + w.rng.uniform(*LAST), "loot": kind, "rider": 0,
                         "drift": [math.sin(a) * WANDER, math.cos(a) * WANDER], "look": moment + 1.0})
        self.count("bubble_up")

    @staticmethod
    def middle(npc: Any) -> List[float]:
        return [npc.pos[0], npc.pos[1] + R, npc.pos[2]]

    def npc_tick(self, npc: Any, dt: float, moment: float) -> None:
        d = npc.data
        if npc.state == "rise":
            if moment >= d["ready"]:
                npc.state = "float"
            return
        if npc.state == "ride":
            self.ride(npc, dt, moment)
            return
        # empty (or with treasure in it), on its way up
        npc.pos[0] += (d["drift"][0] + math.sin(moment * 1.1 + npc.pid) * 0.8) * dt
        npc.pos[2] += (d["drift"][1] + math.cos(moment * 0.9 + npc.pid) * 0.8) * dt
        npc.pos[1] += DRIFT * dt
        c = self.middle(npc)
        if moment >= d["end"] or npc.pos[1] > TOP:
            self.burst(npc, moment, "worn")
            return
        if moment >= d["look"]:
            # it goes round what it can and bursts on what it cannot
            d["look"] = moment + 0.25
            if self.w.ray_world(c, [0.0, 1.0, 0.0], R) < R - 0.4:
                self.burst(npc, moment, "worn")
                return
            for ux, uz in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)):
                if self.w.ray_world(c, [ux, 0.0, uz], R) < R - 0.3:
                    if ux:
                        d["drift"][0] = -ux * WANDER * 1.5
                    else:
                        d["drift"][1] = -uz * WANDER * 1.5
        for p in self.w.playing():
            if p.pid in self.riders or moment < self.again.get(p.pid, 0.0):
                continue
            if math.dist([p.pos[0], p.pos[1] + 2.7, p.pos[2]], c) < R + 1.0:
                if d["loot"]:
                    self.burst(npc, moment, "touch", by=p)
                else:
                    self.board(npc, p, moment)
                return

    def board(self, npc: Any, p: Any, moment: float) -> None:
        w = self.w
        npc.state = "ride"
        npc.data.update({"rider": p.pid, "until": moment + RIDE, "hp": p.health, "from": list(p.pos), "stuck": moment})
        self.riders[p.pid] = npc.pid
        p.extra["pb_bubble"] = npc.pid
        p.extra["launch_until"] = moment + 1.5
        self.count("bubble_rides")
        if w._carried(p) is not None:
            self.count("bubble_loads")
        if p.brain is not None:
            p.brain.waypoints = []
            p.brain.airborne = True
            p.brain.vy = 2.0
            p.brain.climb = None
            npc.data["goal"] = self.where_to(p)
        self.say("bubbles", s="in", id=npc.pid, who=p.pid, t=RIDE)

    def ride(self, npc: Any, dt: float, moment: float) -> None:
        """Somebody is in it: it goes where they go, and bursts when it must."""
        w = self.w
        d = npc.data
        p = w.players.get(d["rider"])
        if p is None or not w.in_play(p):
            self.burst(npc, moment, "worn")
            return
        npc.pos = [p.pos[0], p.pos[1] + 2.7 - R, p.pos[2]]
        npc.vel = list(p.vel)
        p.extra["launch_until"] = moment + 1.5
        if p.health < d["hp"] - 0.5:
            by = w.players.get(getattr(p.brain, "last_attacker", None) or 0) if p.brain is not None else None
            self.burst(npc, moment, "shot", by=by)
            return
        d["hp"] = p.health
        if moment >= d["until"]:
            self.burst(npc, moment, "worn")
            return
        c = self.middle(npc)
        for q in w.playing():
            if q.team == p.team or q is p:
                continue
            theirs = self.riders.get(q.pid)
            gap = math.dist([q.pos[0], q.pos[1] + 2.7, q.pos[2]], c)
            if theirs and gap < 2.0 * R - 0.8:
                other = w.npcs.get(theirs)
                self.burst(npc, moment, "bump", by=q)
                if other is not None and other.alive:
                    self.burst(other, moment, "bump", by=p)
                return
            if not theirs and gap < PIN:
                self.burst(npc, moment, "pin", by=q)
                return
        if p.brain is not None:
            self.float_bot(npc, p, moment)

    def burst(self, npc: Any, moment: float, how: str, by: Any = None) -> None:
        """It is gone: whoever was in it falls, whatever was in it too."""
        w = self.w
        if not npc.alive:
            return
        d = npc.data
        npc.alive = False
        npc.state = "gone"
        d["gone_at"] = moment + 0.05
        c = self.middle(npc)
        rider = w.players.get(d.get("rider") or 0)
        self.count("bubble_pops")
        lost = ""
        if d.get("rider"):
            self.riders.pop(d["rider"], None)
            self.again[d["rider"]] = moment + AGAIN
        if rider is not None:
            rider.extra.pop("pb_bubble", None)
            rider.extra["launch_until"] = moment + 1.2
            item = w._carried(rider)
            rival = by is not None and by.team != rider.team
            if rival:
                self.count("bubble_rival")
                w._feat(by)
                w.badge(by, "pb_pops")
                by.score += 2
                if item is not None:
                    lost = item["kind"]
                    item["feat"] = item["kind"] != "idol"
                    w._drop(rider, moment, "burst", fling=[rider.vel[0] * 0.4, 5.0, rider.vel[2] * 0.4])
            elif item is not None:
                hold = w.holds.get(rider.team)
                if hold is not None and flat(rider.pos, hold["p"]) < 34.0:
                    self.floated[rider.pid] = {"until": moment + HOME, "had": self.banked(rider), "n": npc.pid}
            if rider.brain is not None:
                rider.brain.waypoints = []
                rider.brain.dest_key = ""
                rider.brain.repath_at = 0.0
                rider.brain.vy = 0.0
                # (a long way down, but it is meant to be falling)
                rider.brain.ground = [rider.pos[0], w._ground_at(rider.pos[0], rider.pos[2], rider.pos[1] + 1.0), rider.pos[2]]
        if d.get("loot"):
            self.count("bubble_loot")
            item = w._new_item(d["loot"], c, "sunken")
            item["feat"] = True
            if how == "touch" and by is not None and w._carried(by) is None:
                w._pick(by, item, moment)
            else:
                w._launch(item, c, [w.rng.uniform(-3.0, 3.0), 3.0, w.rng.uniform(-3.0, 3.0)], moment)
            if by is not None:
                w.badge(by, "pb_pops")
        self.say("bubbles", s="pop", id=npc.pid, p=r2(c), how=how, by=by.pid if by is not None else 0,
                 who=d.get("rider") or 0, loot=d.get("loot") or "", lost=lost)

    def banked(self, p: Any) -> float:
        return self.w.round_stats.get(p.pid, {}).get("plunder", 0.0)

    def tick(self, dt: float, moment: float) -> None:
        super().tick(dt, moment)
        for pid in list(self.floated):
            f, p = self.floated[pid], self.w.players.get(pid)
            if p is not None and self.banked(p) > f["had"]:
                self.count("bubble_home")
                self.w._feat(p)
                self.w.badge(p, "pb_bubbles")
                self.say("bubbles", s="home", who=pid)
            elif p is not None and moment < f["until"]:
                continue
            del self.floated[pid]

    # ------------------------------------------------------------- being shot at
    def npc_hurt(self, npc: Any, attacker: Any, amount: float, weapon: str) -> float:
        """Any hit at all will do -- but a crewmate's shot goes through theirs."""
        if npc.kind != "bubble" or npc.state not in ("float", "ride"):
            return 0.0
        moment = self.now()
        rider = npc.data.get("rider") or 0
        if rider and attacker is not None:
            who = self.w.players.get(rider)
            if who is not None and attacker is not who and attacker.team == who.team:
                return 0.0
            self.burst(npc, moment, "own" if attacker is who else "shot", by=None if attacker is who else attacker)
            return 0.0
        self.burst(npc, moment, "shot", by=attacker)
        return 0.0

    @staticmethod
    def now() -> float:
        from .... import instance as engine
        return engine.now()

    # ------------------------------------------------------------- letting go
    def use(self, player: Any, moment: float) -> bool:
        npc = self.w.npcs.get(self.riders.get(player.pid, 0))
        if npc is None or not npc.alive:
            return False
        player.extra.pop("using", None)
        self.burst(npc, moment, "own")
        return True

    # ---------------------------------------------------------------- the bots
    def gravity(self, player: Any) -> float:
        return 0.0 if player.pid in self.riders else 1.0

    def move_scale(self, player: Any) -> float:
        if player.pid in self.riders:
            return STEER
        return FOAMY if self.on_now and self.w.depth(player.pos) > 0.4 else 1.0

    def where_to(self, p: Any) -> List[float]:
        """Where a bot with nothing in its arms would like to be set down: at
        the idol, once it is up; else at something worth having that is a long
        way off or a long way up."""
        w = self.w
        if w.idol_state in ("altar", "ground"):
            item = w.items.get(w.idol_id)
            if item is not None:
                return list(item["p"])
        best, best_s = None, 0.0
        for item in w.items.values():
            if item["state"] != "ground":
                continue
            far = flat(item["p"], p.pos)
            if not 36.0 < far < 150.0 or item["p"][1] < w.water_y - 4.0:
                continue
            s = (4.0 + max(0.0, item["p"][1]) * 0.4) * p.brain.rng.uniform(0.5, 1.0)
            if s > best_s:
                best, best_s = list(item["p"]), s
        if best is None:
            hold = w.holds.get(p.team)
            best = [-hold["p"][0] * 0.2, 0.0, hold["p"][2]] if hold else list(p.pos)
        return best

    def float_bot(self, npc: Any, p: Any, moment: float) -> None:
        """Up, over, and let go in the right place."""
        w = self.w
        d = npc.data
        brain = p.brain
        item = w._carried(p)
        hold = w.holds.get(p.team)
        goal = hold["p"] if item is not None and hold is not None else d.get("goal") or p.pos
        gap = flat(goal, p.pos)
        brain.target = None                      # (a shot from in here bursts it)
        brain.airborne = True
        brain.ground = list(p.pos)
        # up to where it clears everything, unless it is as good as there
        top = CRUISE if gap > 14.0 else max(p.pos[1], goal[1] + 8.0)
        brain.vy = max(-1.0, min(LIFT, (top - p.pos[1]) * 2.0))
        brain.waypoints = [[goal[0], p.pos[1], goal[2]]]
        brain.dest_key = "pb_bubble"
        brain.repath_at = moment + 1.0
        if gap < 2.0 and p.pos[1] > goal[1] + 1.0:
            self.burst(npc, moment, "own")
            return
        # up against something and not getting anywhere: out of it
        if math.dist(p.pos, d["from"]) > 2.5:
            d["from"], d["stuck"] = list(p.pos), moment
        elif moment - d["stuck"] > 2.2:
            self.burst(npc, moment, "own")

    def bot_urgent(self, brain: Any) -> bool:
        return brain.p.pid in self.riders

    def bot_job(self, brain: Any, mind: Dict[str, Any], moment: float, item: Optional[Dict[str, Any]]) -> bool:
        w = self.w
        p = brain.p
        if p.pid in self.riders:
            w.doing(brain, "floating home in a bubble" if item is not None else "floating over in a bubble")
            w.callout(brain, ["wheeee", "look at me", "bubble taxi", "cant catch me"], "pb_bubble", chance=0.3, every=30.0)
            return True
        if not self.on_now or moment < mind.get("bubble_at", 0.0):
            return False
        hold = w.holds.get(p.team)
        home = flat(p.pos, hold["p"]) if hold is not None else 0.0
        if item is not None and home < (44.0 if item["kind"] in ("chest", "idol") else 80.0):
            return False
        best, best_s = None, 1e9
        for npc in self.bubbles():
            if npc.state == "ride" or (item is not None and npc.data["loot"]):
                continue
            c = self.middle(npc)
            gap = flat(c, p.pos)
            up = c[1] - (p.pos[1] + 2.7)
            if gap > 32.0 or up < -6.0 or up + DRIFT * gap / 20.0 > 11.0:
                continue
            if item is None and not npc.data["loot"] and gap > 9.0:
                continue                         # an empty one is worth a step aside, not a journey
            s = gap - (12.0 if npc.data["loot"] else 0.0)
            if s < best_s:
                best, best_s = npc, s
        if best is None:
            self.shoot_down(brain, mind, moment, item)
            return False
        if mind.get("bubble_id") != best.pid:
            mind["bubble_id"], mind["bubble_try"] = best.pid, moment
        elif moment - mind["bubble_try"] > 4.5:
            mind["bubble_at"] = moment + 9.0      # it is not to be caught: back to work
            return False
        c = self.middle(best)
        spot = [c[0], w._ground_at(c[0], c[2], max(c[1], p.pos[1] + 2.0)), c[2]]
        brain.go(spot, "pb_bub%d" % best.pid, precise=True)
        if flat(c, p.pos) < 4.0 and c[1] - p.pos[1] > 6.0 and not brain.airborne:
            brain.airborne = True                 # jump for it
            brain.vy = 34.0
        w.doing(brain, "jumping for the treasure in a bubble" if best.data["loot"] else "getting into a bubble")
        return True

    def shoot_down(self, brain: Any, mind: Dict[str, Any], moment: float, item: Optional[Dict[str, Any]]) -> None:
        """Treasure going over in a bubble: a bot with a gun brings it down."""
        if item is not None or brain.target is not None or moment < mind.get("bubble_gun", 0.0):
            return
        mind["bubble_gun"] = moment + brain.rng.uniform(2.0, 4.0)
        stats = ((brain.p.weapon() or {}).get("data") or {}).get("stats") or {}
        if not stats or stats.get("kind") == "melee" or stats.get("melee"):
            return
        for npc in self.bubbles():
            if npc.state == "float" and npc.data["loot"] and 10.0 < flat(npc.pos, brain.p.pos) < 60.0 and brain._sees(npc):
                brain.target = npc.pid
                brain.target_since = moment
                self.count("bubble_shots")
                return

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        """What is in each: who, or what (the bubbles themselves are creatures
        of the snapshots)."""
        kinds = ("", "pouch", "bar", "gem", "chest")
        out = [[n.pid, n.data.get("rider") or 0, kinds.index(n.data.get("loot") or "")]
               for n in self.bubbles() if n.data.get("rider") or n.data.get("loot")]
        return {"b": out} if out else None

    def join(self, player: Any) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_bubbles", "s": "on", "quiet": 1})
