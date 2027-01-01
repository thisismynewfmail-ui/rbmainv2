"""Hulltown's twist: the Black Spot.

The harbour bell tolls, and the Harbourmaster's gull comes over the roofs
with a scrap of black paper in its beak for somebody -- the richest crew's
best-laden pirate, more often than not.  Whoever holds the Spot has twenty
seconds to be rid of it:

* it is **passed on** by touching another pirate: a rival within arm's
  length, a crewmate only right up close; it cannot go straight back to
  whoever it came from for two seconds;
* cut down its bearer and it is **yours** -- the Spot goes to whoever did
  it (or, if nobody did, to whoever is nearest);
* it is also **worth having**: a marked pirate runs fifteen parts in a
  hundred faster, and their crew sees all the gold on the island through
  the walls (the client's half);
* when the time is up, whoever has it is **taken**: skeleton hands come up
  through the floor, hold them fast and drag them under, and a cursed purse
  bursts where they stood -- gold for whoever is near (feats, for Old
  Salt), and twice whatever they were carrying.

It goes round three times each time the bell tolls.  Everybody can see who
has it (static/js/worlds/plunder_bay/hulltown.js).  The bots know how to
play it: one with the Spot goes on with its errand while there is time and
then runs down a rival; the rest keep away from it, and come running for
the purse.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from .... import instance as engine
from ...plunder_twists import Twist, ballistic, flat, r2, register

ROUNDS = 3                  # how often the Spot goes round each time
HOLD = 20.0                 # how long its bearer has
GULL = 1.9                  # the gull's warning before it lets go of it
GAP = 1.6                   # between one being taken and the gull coming again
TOUCH = 4.6                 # a rival this close is touched ...
TOUCH_MATE = 2.9            # ... a crewmate has to be this close
RISE = 4.2                  # nobody a floor above or below
GRACE = 0.7                 # it sticks to a new hand this long
NO_BACK = 2.0               # and cannot go straight back for this long
DRAG = 1.5                  # how long the hands take
SPEED = 1.15                # a marked pirate is in a hurry
PURSE = ("bar", "pouch", "gem", "pouch", "bar", "pouch")
LOOSE_CAP_SPOT = 54
BOT_WAIT = (7.0, 13.0)      # a bot starts after somebody with this long left
BOT_SCARE = 17.0            # and the rest get out of the way of one this close


def _spot_ok(c: Dict[str, int]) -> bool:
    return c.get("spot_given", 0) >= 1 and c.get("spot_passed", 0) + c.get("spot_taken", 0) >= 1


@register
class BlackSpot(Twist):
    kind = "blackspot"
    title = "the Black Spot"
    tests = (("the Black Spot goes round, is passed on and takes somebody", _spot_ok,
              lambda c: "%d given, %d passed on (%d to a crewmate), %d changed hands by the sword, %d taken, %d pieces of "
                        "cursed gold, %d bots ran for it" % (
                            c.get("spot_given", 0), c.get("spot_passed", 0), c.get("spot_mates", 0), c.get("spot_cut", 0),
                            c.get("spot_taken", 0), c.get("spot_gold", 0), c.get("spot_fled", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        self.holder = 0                 # whose hand it is in
        self.since = 0.0                # since when
        self.until = 0.0                # when it takes them
        self.last = 0                   # whose hand it came from ...
        self.back_at = 0.0              # ... and when it may go back to it
        self.target = 0                 # who the gull is making for
        self.gull_at = 0.0
        self.next_at = 0.0
        self.round = 0
        self.dragging = 0               # who is being taken
        self.drag_until = 0.0
        self.at: List[float] = [0.0, 0.0, 0.0]
        self.kills: Dict[int, int] = {}

    # --------------------------------------------------------------- the round
    def on(self, moment: float) -> None:
        self.holder = self.target = self.dragging = 0
        self.last = 0
        self.round = 0
        self.next_at = moment + 0.4
        self.say("spot", s="bell")

    def off(self, moment: float) -> None:
        if self.dragging:
            self.take(moment)
        if self.holder:
            self.say("spot", s="gone", who=self.holder)
        self.holder = self.target = self.dragging = 0

    def body(self, pid: int):
        p = self.w.players.get(pid) if pid else None
        return p if p is not None and p.alive and self.w.in_play(p) else None

    def choose(self) -> Optional[Any]:
        """Whose turn it is: somebody of the richer crew, carriers first."""
        w = self.w
        players = [p for p in w.playing() if p.alive and p.pid != self.last]
        if not players:
            players = [p for p in w.playing() if p.alive]
        if not players:
            return None
        lead = w.leader()
        weights = []
        for p in players:
            item = w._carried(p)
            weight = 1.0
            if lead and p.team == lead:
                weight *= 2.2
            if item is not None:
                weight *= 2.0 + {"pouch": 0.5, "bar": 1.0, "gem": 1.5, "chest": 4.0, "idol": 5.0}.get(item["kind"], 0.0)
            hold = w.holds.get(p.team)
            if hold is not None and flat(hold["p"], p.pos) < 18.0:
                weight *= 0.25                     # not as they come up out of the hold
            weights.append(weight)
        return w.rng.choices(players, weights=weights)[0]

    def run(self, dt: float, moment: float) -> None:
        if self.dragging:
            if moment >= self.drag_until:
                self.take(moment)
            return
        if self.holder:
            self.carry(moment)
        elif self.target:
            self.gull(moment)
        elif moment >= self.next_at and self.round < ROUNDS and self.w.twist["until"] - moment > 9.0:
            who = self.choose()
            if who is None:
                self.next_at = moment + 1.0
                return
            self.target = who.pid
            self.gull_at = moment + GULL
            self.say("spot", s="gull", who=who.pid, **{"in": GULL})
        self.kills = {p.pid: p.kills for p in self.w.players.values()}

    def gull(self, moment: float) -> None:
        """The gull is on its way to somebody: it lets go over their head."""
        p = self.body(self.target)
        if p is None:
            self.target = 0
            self.next_at = moment + 0.3
            return
        if moment >= self.gull_at:
            self.target = 0
            self.round += 1
            self.count("spot_given")
            self.give(p, moment, fresh=True)

    def give(self, p, moment: float, fresh: bool = False, how: str = "gull") -> None:
        self.last = self.holder if not fresh else 0
        self.back_at = moment + NO_BACK
        self.holder = p.pid
        self.since = moment
        if fresh:
            self.until = min(moment + HOLD, self.w.twist["until"] - DRAG - 0.3)
        else:
            # a hand's breadth at the very least, or it would be no game
            self.until = max(self.until, moment + 1.6)
        self.say("spot", s="give", who=p.pid, by=self.last, how=how, left=round(self.until - moment, 2), of=HOLD,
                 n=self.round)
        if p.brain is not None:
            mind = self.w._mind(p)
            mind["spot_wait"] = p.brain.rng.uniform(*BOT_WAIT)
            self.w.callout(p.brain, ["who gave me this", "I've got the spot", "tag, you're next", "come here, friend", "uh oh"],
                           "pb_spot", chance=0.5, every=20.0)

    def carry(self, moment: float) -> None:
        """Somebody has it: is there anybody within reach?"""
        w = self.w
        p = self.body(self.holder)
        if p is None:
            self.fell(moment)
            return
        self.at = list(p.pos)
        if moment >= self.until:
            self.seize(p, moment)
            return
        if moment - self.since < GRACE:
            return
        best, best_d = None, 1e9
        for o in w.playing():
            if o is p or not o.alive or o.pid == self.last and moment < self.back_at:
                continue
            mate = o.team == p.team
            if mate and p.brain is not None:
                continue                           # a bot keeps it out of its own crew
            d = flat(o.pos, p.pos)
            if d > (TOUCH_MATE if mate else TOUCH) or abs(o.pos[1] - p.pos[1]) > RISE:
                continue
            if not mate:
                d -= 3.0
            if d < best_d:
                best, best_d = o, d
        if best is None:
            return
        self.count("spot_passed")
        if best.team == p.team:
            self.count("spot_mates")
        else:
            w._stat(p, "spots")
            w.badge(p, "pb_spots")
            p.score += 2
        self.give(best, moment, how="touch")

    def fell(self, moment: float) -> None:
        """Its bearer was cut down with it (or left): it goes to whoever did
        that, or to whoever is nearest."""
        w = self.w
        gone = self.holder
        by = None
        for q in w.playing():
            if q.pid != gone and q.alive and q.kills > self.kills.get(q.pid, q.kills):
                by = q
                break
        if by is None:
            near = [q for q in w.playing() if q.alive and q.pid != gone and math.dist(q.pos, self.at) < 60.0]
            by = min(near, key=lambda q: math.dist(q.pos, self.at)) if near else None
        if by is None or moment >= self.until - 0.5:
            self.holder = 0
            self.next_at = moment + GAP
            self.say("spot", s="gone", who=gone)
            return
        self.count("spot_cut")
        self.give(by, moment, how="cut")

    # ------------------------------------------------------------ being taken
    def seize(self, p, moment: float) -> None:
        """Time.  The hands come up and hold on."""
        self.dragging = p.pid
        self.drag_until = moment + DRAG
        self.holder = 0
        self.at = list(p.pos)
        floor = self.w._floor_under(p.pos[0], p.pos[1] + 1.0, p.pos[2])
        if floor is not None:
            self.at[1] = floor
        self.say("spot", s="drag", who=p.pid, p=r2(self.at), t=DRAG)
        if p.brain is not None:
            p.brain.waypoints = []

    def take(self, moment: float) -> None:
        w = self.w
        pid = self.dragging
        self.dragging = 0
        self.next_at = moment + GAP
        p = self.body(pid)
        carried = w._carried(p) if p is not None else None
        kinds = list(PURSE)
        if carried is not None and carried["kind"] != "idol":
            kinds.append(carried["kind"])          # and as much again as they had
        origin = [self.at[0], self.at[1] + 1.2, self.at[2]]
        n = len(kinds)
        turn = w.rng.uniform(0.0, math.tau)
        for k, kind in enumerate(kinds):
            if w._loose() >= LOOSE_CAP_SPOT:
                break
            to = self.landing(turn + k * math.tau / n + w.rng.uniform(-0.25, 0.25))
            item = w._new_item(kind, origin, "spew")
            item["feat"] = True
            seconds = w.rng.uniform(0.9, 1.25)
            w._launch(item, origin, ballistic(origin, to, seconds), moment)
            self.count("spot_gold")
        self.count("spot_taken")
        self.say("spot", s="burst", who=pid, p=r2(self.at))
        if p is not None:
            w._event("pb_spot_dragged", p, p.team)
            w.system_message("The Black Spot has taken %s." % p.username)
            w.kill(p, None, "the Black Spot")

    def landing(self, a: float) -> List[float]:
        """Where a piece of the purse comes down: on the same floor, short of
        whatever wall is that way."""
        w = self.w
        ux, uz = math.sin(a), math.cos(a)
        eye = [self.at[0], self.at[1] + 2.0, self.at[2]]
        reach = min(w.rng.uniform(5.0, 11.0), max(0.0, w.ray_world(eye, [ux, 0.0, uz], 14.0) - 1.6))
        while reach > 1.0:
            x, z = self.at[0] + ux * reach, self.at[2] + uz * reach
            y = w._floor_under(x, self.at[1] + 1.5, z)
            if y is not None and abs(y - self.at[1]) < 2.6:
                return [x, y, z]
            reach -= 1.6
        return [self.at[0] + ux * 0.6, self.at[1], self.at[2] + uz * 0.6]

    # ---------------------------------------------------------------- the bots
    def move_scale(self, player) -> float:
        if player.pid == self.dragging:
            return 0.0
        return SPEED if player.pid == self.holder else 1.0

    def hunts(self, p, moment: float) -> bool:
        """Is this the bot with the Spot, and is it time it was rid of it?"""
        if p.pid != self.holder:
            return False
        return self.until - moment < self.w._mind(p).get("spot_wait", 10.0)

    def bot_urgent(self, brain) -> bool:
        return brain.p.pid == self.dragging or self.hunts(brain.p, engine.now())

    def quarry(self, brain) -> Optional[Any]:
        """The rival easiest to run down: near, on this floor, in sight, and
        not whoever it just came from."""
        w = self.w
        p = brain.p
        best, best_s = None, 1e9
        for o in w.playing():
            if o is p or not o.alive or o.team == p.team:
                continue
            d = math.dist(o.pos, p.pos)
            if d > 130.0:
                continue
            score = d + abs(o.pos[1] - p.pos[1]) * 2.2 + (14.0 if o.pid == self.last else 0.0)
            item = w._carried(o)
            if item is not None and item["kind"] in ("chest", "idol"):
                score -= 12.0                      # slow, and worth it
            if score < best_s:
                best, best_s = o, score
        return best

    def bot_job(self, brain, mind: Dict[str, Any], moment: float, item: Optional[Dict[str, Any]]) -> bool:
        p = brain.p
        if p.pid == self.dragging:
            brain.waypoints = []
            return True
        if not self.hunts(p, moment):
            return False
        prey = self.quarry(brain)
        if prey is None:
            return False
        if mind.get("spot_prey") != prey.pid:
            mind["spot_prey"] = prey.pid
            self.count("spot_chases")
        # where they are about to be, thought about again twice a second
        lead = min(0.8, math.dist(prey.pos, p.pos) / 40.0)
        goal = [prey.pos[0] + prey.vel[0] * lead, prey.pos[1], prey.pos[2] + prey.vel[2] * lead]
        brain.go(goal, "pb_spot%d_%d" % (prey.pid, int(moment * 2.0)), precise=True)
        self.w.doing(brain, "running after %s to be rid of the Black Spot" % prey.username)
        self.w.callout(brain, ["got something for you", "come here", "hold still", "take it take it", "present for you"], "pb_spot_run",
                       chance=0.35, every=22.0)
        return True

    def bot_tick(self, moment: float) -> None:
        """Keep your distance from it."""
        w = self.w
        holder = self.body(self.holder)
        if holder is None or self.dragging:
            return
        closing = self.until - moment < 14.0
        for brain in self.bots():
            p = brain.p
            if p.pid == holder.pid:
                continue
            mate = p.team == holder.team
            if mate and holder.brain is not None:
                continue                           # it will not hand it to its own
            d = math.dist(p.pos, holder.pos)
            if d > (6.0 if mate else BOT_SCARE) or abs(p.pos[1] - holder.pos[1]) > 7.0:
                continue
            mind = w._mind(p)
            if moment < mind.get("spot_until", 0.0):
                continue
            mind["spot_until"] = moment + 1.1
            if brain.rng.random() > 0.25 + brain.skill * 0.45 + (0.2 if closing else 0.0):
                continue
            spot = self.flee_point(brain, holder.pos, reach=26.0)
            if spot is None:
                continue
            item = w._carried(p)
            if item is not None and brain.rng.random() < 0.3 and self.toss_to_mate(brain, item, moment, away=holder.pos):
                continue
            brain.waypoints = [spot] if math.dist(spot, p.pos) < 10.0 else []
            if not brain.waypoints:
                brain.go(spot, "pb_spotrun%d" % int(moment))
            brain.dest_key = "pb_spotrun"
            brain.repath_at = moment + 1.2
            mind["dodge_until"] = moment + 1.0
            self.count("spot_fled")
            w.doing(brain, "keeping well away from %s and the Black Spot" % holder.username)
            w.callout(brain, ["keep it away from me", "he's got the spot", "nope nope nope", "don't touch me"], "pb_spot_flee",
                      chance=0.3, every=22.0)

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Nobody fetches treasure from under the nose of whoever has it."""
        holder = self.body(self.holder)
        if holder is None or holder.pid == p.pid or holder.team == p.team:
            return 1.0
        return 0.5 if flat(holder.pos, pos) < 14.0 else 1.0

    # -------------------------------------------------------------- the client
    def snapshot(self) -> Any:
        if not (self.holder or self.target or self.dragging):
            return None
        moment = engine.now()
        out: Dict[str, Any] = {"n": self.round}
        if self.holder:
            out["who"] = self.holder
            out["left"] = round(max(0.0, self.until - moment), 1)
        if self.target:
            out["to"] = self.target
        if self.dragging:
            out["drag"] = self.dragging
        return out

    def hud(self) -> Dict[str, Any]:
        return {"who": self.holder, "speed": SPEED}

    def join(self, player) -> None:
        if self.on_now:
            player.send({"t": "pbx", "k": "tw_spot", "s": "bell", "quiet": 1})
