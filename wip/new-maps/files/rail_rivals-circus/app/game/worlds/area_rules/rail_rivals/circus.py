"""What Big Top Junction adds to Rail Rivals: Marguerite, and the toys.

**Marguerite** is the circus's elephant, and the strongest shunting engine
on either line.  With nobody to work for she ambles round the ring, where
the two lines cross.  Anybody can take a sack of peanuts from a barrel
(``points["peanuts"]``) and hold E by her with it: she goes off down their
company's line to their cart -- coming up behind it she puts her head to it
and pushes, meeting it from the front she takes the rope and pulls -- and for
as long as the sack lasts she is worth two people on the cart (``crew``),
with nobody else near it if need be.  Whoever is stood in its way is moved
aside every few seconds with a trumpet.  The other company has two answers:
a sack of their own (she changes sides on the spot), or one of the two
clockwork mice outside the stage doors (``points["mouse"]``) -- wind it up
while she is working for the others and she bolts for the ring, over
whoever is on the line, and will not look at a peanut until she has calmed
down.

**The toys** are the same for both sides.  The *springs* (``extra
["springs"]``) throw whoever stands on them: the star traps under the ring
(a lid in the sawdust opens over them, switchable solids ``trap0`` and
``trap1``), the teeterboards by the wheel and the helter-skelter, the sheet
the clown firemen hold out, the big drum, the trampoline; and the safety net
in the tent gives whoever drops into it a bounce.  The two *cannons*
(``extra["cannons"]``) shoot whoever climbs in over the front of the Big Top,
through the open crown of its roof and into the net over the ring -- a good
way to be first there with a sack of peanuts.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .... import instance as engine
from ....bots import body
from ...rail_twists import Twist, flat, register

# ---- Marguerite
RING_R = 13.5             # the circle she ambles round, in the ring
AMBLE = 3.6               # how fast: with nobody to work for ...
STROLL = 11.0             # ... walking home from a cart ...
EAGER = (17.0, 36.0)      # ... off to one (the further it is the faster) ...
HURRY = 13.0              # ... so that it takes her about this long ...
BOLT = 34.0               # ... and with a mouse about
TRICK_EVERY = (11.0, 17.0)
TRICK = 4.5               # she stops and does one of her tricks
WORK = 26.0               # seconds of work in a sack of peanuts
SECOND = 14.0             # what another one adds while she is at it
WORK_MAX = 42.0
CREW = 2                  # she is worth this many people on a cart
PUSH_AT = 8.8             # how far behind the cart she walks, pushing
PULL_AT = 12.5            # ... and how far in front of it, on the rope
SPOOK = 7.0               # how long a mouse stays on her mind
TRUMPET_EVERY = 5.5
TRUMPET_R = 11.5          # she moves the other company off the line this close to the cart
FEED_R = 9.5
FEED_HOLD = 0.8
BARREL_R = 5.0
BARREL_HOLD = 0.7
MOUSE_R = 5.0
MOUSE_HOLD = 1.5
MOUSE_REST = 35.0

# ---- the toys
G = 62.0
AIR_DRAG = 26.0           # how hard a body in the air takes to the way it is steered
ARM = {"trap": 0.4, "board": 0.35, "sheet": 0.05, "drum": 0.05, "tramp": 0.05}
LID_OPEN = 0.95
GUN_HOLD = 0.5
GUN_FUSE = 0.9
GUN_REST = 5.0
GUN_APEX = 128.0          # how high over the ground a cannon throws somebody


def _wrap(a: float) -> float:
    return (a + math.pi) % math.tau - math.pi


@register
class Elephant(Twist):
    """Big Top Junction (see the head of this file)."""

    kind = "elephant"
    welcome = ("Marguerite the elephant will push your cart for a sack of peanuts: fetch one from a barrel and "
               "hold E by her. If she is working for them, feed her yourself or wind up a clockwork mouse.")
    jobs = ("fed", "mice")
    award = ("fed", "Mahout", "fed Marguerite %d times")
    job_lines = {"fetch_peanuts": ["getting peanuts", "peanuts for marguerite", "elephant time"],
                 "mouse": ["winding up the mouse", "mouse time lol", "squeak squeak"],
                 "cannon": ["taking the cannon", "fire me", "cannon express"]}

    def setup(self, area, extra, points, moment):
        cross = self.w.lanes["a"].at(self.w.cross["a"])
        self.centre = (cross[0], cross[1])
        self.floor_y = self.w.lanes["a"].height(self.w.cross["a"])
        self.on = "ring"                 # or the line she is walking on
        self.a = math.pi / 2.0           # ... where on the ring's circle
        self.d = 0.0                     # ... how far along the line
        self.v = AMBLE                   # + the way the angle or the line runs
        self.pos = [cross[0] + RING_R, self.floor_y, cross[1]]
        self.yaw = 0.0
        self.mood = "ring"               # ring, going, work, home, bolt, spook
        self.how = "push"
        self.team = ""
        self.by = 0
        self.by_name = ""
        self.left = 0.0
        self.pace = EAGER[0]
        self.calm_at = 0.0
        self.trick_until = 0.0
        self.trick_at = moment + 8.0
        self.trumpet_at = 0.0
        self.bumped: Dict[int, float] = {}
        self.barrels = [list(m["p"]) for m in points.get("peanuts", [])]
        self.mice = [{"p": list(m["p"]), "ready": 0.0} for m in points.get("mouse", [])]
        self.springs = list(extra.get("springs") or [])
        self.guns = [{"p": list(g["p"]), "muzzle": list(g["muzzle"]), "to": list(g["to"]),
                      "name": str(g.get("name") or "the cannon"), "ready": 0.0, "fuse": None}
                     for g in extra.get("cannons") or []]
        self.lids: Dict[str, float] = {}
        self.air: Dict[int, Dict[str, Any]] = {}
        self.flown_said = 0.0
        self.count = {"fetched": 0, "fed": 0, "lured": 0, "mice": 0, "worked": 0.0, "shots": 0, "springs": 0,
                      "netted": 0}
        for spring in self.springs:
            if spring.get("lid"):
                self.w.set_dynamic(spring["lid"], True)

    def on_live(self, moment):
        self.trick_at = moment + 6.0

    # ========================================================= the elephant
    def busy(self) -> bool:
        return self.mood in ("going", "work")

    def _edge(self, lane: str, side: int) -> Tuple[float, float]:
        """Where her circle crosses a line (before the diamond, -1, or after
        it): how far along the line, and the angle."""
        d = self.w.cross[lane] + side * RING_R
        x, z, _ = self.w.lanes[lane].at(d)
        return d, math.atan2(x - self.centre[0], z - self.centre[1])

    def _stand(self) -> None:
        """Her feet, from where she is on the circle or the line."""
        if self.on == "ring":
            self.pos = [self.centre[0] + math.sin(self.a) * RING_R, self.floor_y,
                        self.centre[1] + math.cos(self.a) * RING_R]
            self.yaw = self.a + (math.pi / 2.0 if self.v >= 0 else -math.pi / 2.0)
        else:
            lane = self.w.lanes[self.on]
            x, z, yaw = lane.at(self.d)
            self.pos = [x, lane.height(self.d), z]
            self.yaw = yaw + (math.pi if self.v < 0 and self.mood != "work" else 0.0)

    def _round(self, angle: float, budget: float) -> bool:
        """A way round the circle to ``angle``, the shorter one."""
        off = _wrap(angle - self.a)
        step = min(abs(off), budget / RING_R)
        self.a += math.copysign(step, off)
        self.v = math.copysign(self.pace, off)
        return abs(_wrap(angle - self.a)) < 0.02

    def _along(self, want: float, budget: float) -> bool:
        off = want - self.d
        step = min(abs(off), budget)
        self.d += math.copysign(step, off)
        if step > 1e-4:
            self.v = math.copysign(self.pace, off)
        return abs(want - self.d) < 0.3

    def _to_ring(self, budget: float) -> bool:
        side = -1 if self.d < self.w.cross[self.on] else 1
        d, angle = self._edge(self.on, side)
        if self._along(d, budget):
            self.on, self.a = "ring", angle
            return True
        return False

    def _to_cart(self, cart, budget: float) -> bool:
        """A stretch of the way to a cart; True once she is at it."""
        if self.on == "ring":
            before, after = self._edge(cart.lane, -1), self._edge(cart.lane, 1)
            if cart.d < before[0] + PUSH_AT:
                # it has not come this far: she meets it, and pulls
                door = before if cart.d + PULL_AT <= before[0] else after
            else:
                door = after if cart.d - PUSH_AT >= after[0] else before
            if self._round(door[1], budget):
                self.on, self.d = cart.lane, door[0]
            return False
        if self.on != cart.lane:
            self._to_ring(budget)               # the other company's line: back through the ring
            return False
        self.how = "push" if self.d < cart.d else "pull"
        return self._along(self._station(cart), budget)

    def _station(self, cart) -> float:
        return max(0.0, cart.d - PUSH_AT) if self.how == "push" else min(cart.path.length, cart.d + PULL_AT)

    def _way(self, cart) -> float:
        """Roughly how far it is from where she is to a cart."""
        cross = self.w.cross
        if self.on == cart.lane:
            return abs(self.d - cart.d)
        home = 0.0 if self.on == "ring" else abs(self.d - cross[self.on])
        return home + abs(cart.d - cross[cart.lane]) + RING_R

    def _say(self, what: str, **more: Any) -> None:
        msg = {"t": "rrx", "k": "el", "s": what}
        msg.update(more)
        self.send(msg)
        self.w._broadcast_state()

    def hire(self, player, moment: float) -> None:
        """A sack of peanuts: hers, and she is theirs."""
        team = player.team
        was = self.team if self.busy() else ""
        cart = self.w.cart_of(team)
        if cart is None:
            return
        self.count["fed"] += 1
        self.stat(player, "fed")
        if was == team:
            self.left = min(WORK_MAX, self.left + SECOND)
            player.score += 6
            self.w.badge(player, "rr_peanuts")
            self._say("more", team=team, by=player.username)
            return
        self.team, self.by, self.by_name = team, player.pid, player.username
        self.mood, self.left = "going", WORK
        self.trick_until = 0.0
        self.pace = max(EAGER[0], min(EAGER[1], self._way(cart) / HURRY))
        player.score += 12
        if was:
            self.count["lured"] += 1
            player.score += 4
            self._say("lured", team=team, by=player.username)
            self.event("rr_elephant_lured", player, team)
        else:
            self._say("fed", team=team, by=player.username)
            self.event("rr_elephant_fed", player, team)

    def scare(self, player, index: int, moment: float) -> None:
        """A clockwork mouse, let go while she is working for the others."""
        victim = self.team
        self.mice[index]["ready"] = moment + MOUSE_REST
        self.count["mice"] += 1
        self.mood, self.team, self.left = "bolt", "", 0.0
        self.pace = BOLT
        self.score(player, 12, "mice", "rr_mice")
        self._say("mouse", i=index, team=victim, by=player.username)
        self.event("rr_elephant_mouse", player, victim)

    def _walk(self, playing: List[Any], dt: float, moment: float) -> None:
        if self.mood == "ring":
            self._amble(dt, moment)
        elif self.busy():
            cart = self.w.cart_of(self.team)
            if cart is None:
                self.mood, self.team, self.pace = "home", "", STROLL
            elif self.mood == "going":
                if self._to_cart(cart, self.pace * dt):
                    self.mood = "work"
                    self.trumpet_at = moment + 1.5
                    feeder = self.w.players.get(self.by)
                    if feeder is not None:
                        feeder.score += 6
                        self.w.badge(feeder, "rr_peanuts")
                    self._say("work", team=self.team, how=self.how)
            else:
                self._work(cart, playing, dt, moment)
        elif self.mood in ("home", "bolt"):
            if self.on == "ring" or self._to_ring(self.pace * dt):
                if self.mood == "bolt":
                    self.mood, self.calm_at = "spook", moment + SPOOK
                else:
                    self.mood = "ring"
                self.trick_at = moment + self.w.rng.uniform(*TRICK_EVERY)
                self.w._broadcast_state()
            elif self.mood == "bolt":
                self._trample(playing, moment)
        elif self.mood == "spook":
            self.v = 0.0
            if moment >= self.calm_at:
                self.mood = "ring"
                self.w._broadcast_state()
        self._stand()

    def _amble(self, dt: float, moment: float) -> None:
        """Round and round, out of the way of a cart coming through, and now
        and then a trick for the crowd."""
        carts = [c.pos() for c in self.w.carts.values()]
        close = min(carts, key=lambda p: flat(p, self.pos)) if carts else None
        if close is not None and flat(close, self.pos) < 15.0:
            self.trick_until = 0.0
            off = _wrap(math.atan2(close[0] - self.centre[0], close[2] - self.centre[1]) - self.a)
            self.v = -math.copysign(9.0, off or 1.0)
            self.a += self.v / RING_R * dt
            return
        if moment < self.trick_until:
            self.v = 0.0
            return
        if moment >= self.trick_at:
            self.trick_until = moment + TRICK
            self.trick_at = moment + TRICK + self.w.rng.uniform(*TRICK_EVERY)
            self.v = 0.0
            self.w._broadcast_state()
            return
        self.v = AMBLE
        self.a += AMBLE / RING_R * dt

    def _work(self, cart, playing: List[Any], dt: float, moment: float) -> None:
        self.left -= dt
        self.d = self._station(cart)
        self.v = cart.speed
        if cart.speed > 0:
            self.count["worked"] += dt
        if self.left <= 0 or (self.how == "pull" and cart.d + PULL_AT >= cart.path.length - 2.0):
            self.mood, self.pace = "home", STROLL
            team, self.team = self.team, ""
            self._say("done", team=team)
            return
        if moment < self.trumpet_at:
            return
        # whoever of the other company is stood at the cart is moved off it
        cx, cy, cz = cart.pos()
        _, _, yaw = cart.path.at(cart.d)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        moved = 0
        for p in playing:
            if p.team == self.team or not p.alive or abs(p.pos[1] - cy) > 9.0:
                continue
            dx, dz = p.pos[0] - cx, p.pos[2] - cz
            if math.hypot(dx, dz) > TRUMPET_R:
                continue
            side = 1.0 if dx * rx + dz * rz >= 0 else -1.0
            self.throw(p, rx * side * 30.0, 17.0, rz * side * 30.0, moment)
            moved += 1
        if moved:
            self.trumpet_at = moment + TRUMPET_EVERY
            self._say("trumpet", p=[round(v, 1) for v in self.pos], n=moved)

    def _trample(self, playing: List[Any], moment: float) -> None:
        """An elephant with a mouse behind her stops for nobody."""
        fx, fz = math.sin(self.yaw), math.cos(self.yaw)
        for p in playing:
            if not p.alive or flat(p.pos, self.pos) > 5.0 or abs(p.pos[1] - self.pos[1]) > 7.0 or \
                    moment < self.bumped.get(p.pid, 0.0):
                continue
            self.bumped[p.pid] = moment + 2.5
            side = 1.0 if (p.pos[0] - self.pos[0]) * fz - (p.pos[2] - self.pos[2]) * fx >= 0 else -1.0
            self.throw(p, fz * side * 24.0 + fx * 9.0, 20.0, -fx * side * 24.0 + fz * 9.0, moment)

    def crew(self, cart, moment):
        return CREW if self.mood == "work" and self.team == cart.team else 0

    # ============================================================= the toys
    def throw(self, player, vx: float, vy: float, vz: float, moment: float, after: float = 0.0,
              to: Optional[Sequence[float]] = None, flight: float = 0.9) -> None:
        """Somebody into the air: a person's own browser flies them, a bot is
        flown by the tick (``after``: when its sideways push sets in)."""
        player.extra["launch_until"] = max(player.extra.get("launch_until", 0.0), moment + flight + 0.6)
        brain = player.brain
        if brain is None:
            player.send({"t": "knock", "v": [round(vx, 2), round(vy, 2), round(vz, 2)]})
            if to is not None:
                self.air[player.pid] = {"to": list(to), "end": moment + flight, "next": moment + 0.35,
                                        "until": moment + flight + 0.4}
            return
        brain.airborne = True
        brain.vy = max(vy, 0.0)
        brain.climb = None
        brain.waypoints = []
        self.air[player.pid] = {"v": [vx, vz], "from": moment + after, "to": list(to) if to is not None else None,
                                "end": moment + flight, "since": moment, "until": moment + flight + 1.0}

    def _drag(self, player) -> float:
        """How fast a push wears off somebody in the air, per second."""
        if player.brain is not None:
            return AIR_DRAG / 22.0
        scale = self.w.move_scale(player) * self.w.gear.move_scale(player)
        return AIR_DRAG / (22.0 * max(0.3, scale))

    def _fly(self, dt: float, moment: float) -> None:
        for pid, fl in list(self.air.items()):
            player = self.w.players.get(pid)
            if player is None or not player.alive or moment > fl["until"]:
                self.air.pop(pid, None)
                continue
            brain = player.brain
            left = fl["end"] - moment
            drag = self._drag(player)
            if brain is None:
                # the cannon's people are kept on their way to the net,
                # whatever they are leaning on
                if moment < fl["next"] or left < 0.25:
                    continue
                fl["next"] = moment + 0.25
                reach = drag / (1.0 - math.exp(-drag * left))
                dx = (fl["to"][0] - player.pos[0]) * reach - player.vel[0]
                dz = (fl["to"][2] - player.pos[2]) * reach - player.vel[2]
                size = math.hypot(dx, dz)
                if size > 4.0:
                    k = min(1.0, 40.0 / size)
                    player.send({"t": "knock", "v": [round(dx * k, 2), 0.0, round(dz * k, 2)]})
                continue
            if not brain.airborne and moment > fl["since"] + 0.3:
                self.air.pop(pid, None)          # down again
                continue
            brain.waypoints = []
            if moment < fl["from"]:
                continue
            if fl["to"] is not None and left > 0.05:
                reach = drag / (1.0 - math.exp(-drag * left))
                fl["v"] = [(fl["to"][0] - player.pos[0]) * reach, (fl["to"][2] - player.pos[2]) * reach]
            vel = [fl["v"][0], 0.0, fl["v"][1]]
            body.move(body.nearby(self.w, player.pos, vel, dt), player.pos, vel, dt)
            fade = math.exp(-drag * dt)
            fl["v"] = [vel[0] * fade, vel[2] * fade]

    def _under(self, pos: Sequence[float]) -> int:
        """Which spring somebody is standing on (-1: none)."""
        x, y, z = pos
        for i, s in enumerate(self.springs):
            px, py, pz = s["p"]
            if abs(y - py) > 1.5:
                continue
            half = s.get("half")
            if half:
                if abs(x - px) <= half[0] and abs(z - pz) <= half[1]:
                    return i
            elif math.hypot(x - px, z - pz) <= s["r"]:
                return i
        return -1

    def _bounce(self, playing: List[Any], moment: float) -> None:
        for p in playing:
            if not p.alive:
                continue
            mind = p.extra.setdefault("ct", {})
            vy = p.vel[1] if p.vel else 0.0
            fell = min(vy, mind.get("fell", 0.0) * 0.72)   # how fast they were coming down just now
            mind["fell"] = fell
            if moment < mind.get("rest", 0.0):
                continue
            i = self._under(p.pos)
            if i < 0:
                mind.pop("on", None)
                continue
            spring = self.springs[i]
            kind = spring["kind"]
            if kind == "net":
                if fell < -26.0 and vy > -8.0:
                    mind["rest"] = moment + 0.35
                    mind["fell"] = 0.0
                    self.count["netted"] += 1
                    self.throw(p, 0.0, min(spring["v"] * 1.25, -fell * 0.34), 0.0, moment)
                    self.send({"t": "rrx", "k": "spring", "i": i, "kind": "net", "p": [round(v, 1) for v in p.pos]})
                continue
            if abs(vy) > 9.0:
                continue
            if mind.get("on") != i:
                mind["on"], mind["since"] = i, moment
            if moment - mind["since"] >= ARM.get(kind, 0.1):
                mind.pop("on", None)
                self._spring(i, spring, p, mind, moment)

    def _spring(self, i: int, spring: Dict[str, Any], p, mind: Dict[str, Any], moment: float) -> None:
        kind, v = spring["kind"], float(spring["v"])
        self.count["springs"] += 1
        lid = spring.get("lid")
        if lid:
            self.w.set_dynamic(lid, False)
            self.lids[lid] = moment + LID_OPEN
        mind["rest"] = moment + (1.1 if p.brain is None else 5.0)
        flight = 2.0 * v / G
        if p.brain is None:
            self.throw(p, 0.0, v, 0.0, moment, flight=flight)
        else:
            # a bot comes down a few steps off it, not back onto it
            ahead = 15.0 if kind in ("board", "trap") else 11.0
            self.throw(p, math.sin(p.yaw) * ahead, v, math.cos(p.yaw) * ahead, moment, flight=flight,
                       after=0.42 if lid else 0.15)
        msg = {"t": "rrx", "k": "spring", "i": i, "kind": kind, "id": p.pid, "p": [round(c, 1) for c in spring["p"]]}
        if lid:
            msg["lid"] = lid
        self.send(msg)

    def _shut_lids(self, playing: List[Any], moment: float) -> None:
        for lid, at in list(self.lids.items()):
            if moment < at:
                continue
            spring = next((s for s in self.springs if s.get("lid") == lid), None)
            if spring is not None and moment < at + 2.0:
                top = float(spring.get("floor", 0.0))
                if any(p.alive and abs(p.pos[0] - spring["p"][0]) < 4.4 and abs(p.pos[2] - spring["p"][2]) < 4.2 and
                       top - 6.6 < p.pos[1] < top - 0.3 for p in playing):
                    continue                     # somebody is in the way of it
            self.w.set_dynamic(lid, True)
            self.lids.pop(lid, None)

    def _guns(self, moment: float) -> None:
        for i, gun in enumerate(self.guns):
            fuse = gun["fuse"]
            if fuse is None:
                continue
            player = self.w.players.get(fuse["pid"])
            if player is not None and player.alive and player.brain is not None:
                player.brain.waypoints = []      # sat in the barrel
            if moment < fuse["at"]:
                continue
            gun["fuse"] = None
            gun["ready"] = moment + GUN_REST
            aboard = player is not None and player.alive and flat(player.pos, gun["p"]) < 13.0
            self.send({"t": "rrx", "k": "cannon", "s": "fire", "i": i, "id": player.pid if aboard else 0,
                       "by": player.username if aboard else ""})
            if aboard:
                self.shoot(gun, player, moment)
            self.w._broadcast_state()

    def shoot(self, gun: Dict[str, Any], player, moment: float) -> None:
        """Out of the barrel, over the front of the tent, in by the crown."""
        mx, my, mz = gun["muzzle"]
        tx, ty, tz = gun["to"]
        up = math.sqrt(2.0 * G * (GUN_APEX - my))
        flight = up / G + math.sqrt(2.0 * (GUN_APEX - ty) / G)
        drag = self._drag(player)
        k = drag / (1.0 - math.exp(-drag * flight))
        player.pos = [mx, my, mz]
        player.vel = [0.0, 0.0, 0.0]
        player.yaw = math.atan2(tx - mx, tz - mz)
        player.airborne_since = 0.0
        player.extra["tp_grace"] = moment + 1.3
        if player.brain is None:
            self.w.correct(player)
        else:
            player.brain.ground = [mx, my, mz]
            player.extra.pop("rr_job", None)
        self.count["shots"] += 1
        self.throw(player, (tx - mx) * k, up, (tz - mz) * k, moment, to=gun["to"], flight=flight)
        self.score(player, 2, "flown")
        if moment - self.flown_said > 20.0:
            self.flown_said = moment
            self.event("rr_cannonball", player, player.team)

    def tick(self, playing, dt, moment):
        self._walk(playing, dt, moment)
        self._bounce(playing, moment)
        self._guns(moment)
        self._fly(dt, moment)
        self._shut_lids(playing, moment)

    # ========================================================== holding E
    def _feedable(self, player) -> bool:
        if self.mood in ("bolt", "spook") or not self.near(player, self.pos, FEED_R, 7.0):
            return False
        return not (self.busy() and self.team == player.team and self.left > WORK_MAX - SECOND)

    def what_here(self, player, moment):
        carrying = self.carrying(player)
        if carrying == "peanuts":
            if self._feedable(player):
                return ("feed", "el", FEED_HOLD)
        elif not player.extra.get("coal"):
            for i, p in enumerate(self.barrels):
                if self.near(player, p, BARREL_R):
                    return ("peanuts", i, BARREL_HOLD)
        if self.busy() and self.team != player.team:
            for i, mouse in enumerate(self.mice):
                if moment >= mouse["ready"] and self.near(player, mouse["p"], MOUSE_R):
                    return ("mouse", i, MOUSE_HOLD)
        for i, gun in enumerate(self.guns):
            if gun["fuse"] is None and moment >= gun["ready"] and self.near(player, gun["p"], 4.6, 3.5):
                return ("cannon", i, GUN_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind == "peanuts":
            player.extra["carry"] = "peanuts"
            self.count["fetched"] += 1
            player.send({"t": "rrx", "k": "peanuts", "on": 1})
            return True
        if kind == "feed":
            if self.carrying(player) == "peanuts" and self._feedable(player):
                player.extra.pop("carry", None)
                self.hire(player, moment)
            return True
        if kind == "mouse":
            if self.busy() and self.team != player.team and moment >= self.mice[key]["ready"]:
                self.scare(player, key, moment)
            return True
        if kind == "cannon":
            gun = self.guns[key]
            if gun["fuse"] is None and moment >= gun["ready"]:
                gun["fuse"] = {"at": moment + GUN_FUSE, "pid": player.pid}
                self.send({"t": "rrx", "k": "cannon", "s": "lit", "i": key, "id": player.pid, "by": player.username})
            return True
        return False

    def drop(self, player):
        player.extra.pop("carry", None)
        player.extra.pop("ct", None)
        if hasattr(self, "air"):
            self.air.pop(player.pid, None)

    def move_scale(self, player):
        return 0.94 if self.carrying(player) else None

    # ============================================================== state
    def state(self, moment):
        el = {"m": self.mood, "team": self.team, "on": self.on, "a": round(_wrap(self.a), 3), "d": round(self.d, 1),
              "v": round(self.v, 2), "how": self.how, "left": round(max(0.0, self.left), 1) if self.busy() else 0,
              "by": self.by_name if self.busy() else "", "p": [round(v, 1) for v in self.pos],
              "yaw": round(_wrap(self.yaw), 2)}
        if self.mood == "spook":
            el["spook"] = round(max(0.0, self.calm_at - moment), 1)
        if moment < self.trick_until:
            el["trick"] = round(self.trick_until - moment, 1)
        return {"el": el, "mice": [round(max(0.0, m["ready"] - moment), 1) for m in self.mice],
                "guns": [round(max(0.0, g["ready"] - moment), 1) for g in self.guns]}

    def context(self):
        if self.busy():
            what = "on her way to" if self.mood == "going" else ("pushing" if self.how == "push" else "pulling")
            return ["Marguerite the elephant is %s %s's cart (%s fed her peanuts; %d seconds left)." % (
                what, self.w.team_name(self.team), self.by_name, int(self.left))]
        if self.mood in ("bolt", "spook"):
            return ["Marguerite the elephant has been scared off by a clockwork mouse and is calming down."]
        return ["Marguerite the elephant is loose in the ring and will push for whoever brings her peanuts."]

    # =============================================================== bots
    def _errands(self, team: str, kinds: Sequence[str], but=None) -> int:
        """How many of a company's bots are on such an errand already."""
        return sum(1 for p in self.w.playing() if p.team == team and p is not but and
                   ((p.extra.get("rr_job") or {}).get("k") in kinds or
                    ("fetch_peanuts" in kinds and self.carrying(p) == "peanuts")))

    def _meet(self) -> List[float]:
        """Where somebody with a sack of peanuts should make for: her, or the
        cart she is on her way to."""
        if self.mood == "going":
            cart = self.w.cart_of(self.team)
            if cart is not None:
                return cart.path.point(max(0.0, cart.d - 4.0))
        return list(self.pos)

    def carry_job(self, brain):
        p = brain.p
        if self.carrying(p) != "peanuts":
            return None
        if self.busy() and self.team == p.team and self.left > 12.0:
            p.extra.pop("carry", None)           # somebody got to her first: eaten on the way back
            return None
        if self.mood in ("bolt", "spook"):
            return {"k": "feed", "at": [self.centre[0] - 9.0, self.floor_y, self.centre[1]], "r": 5.0,
                    "key": "el_wait", "hold": False, "say": "waiting for Marguerite to calm down"}
        gun = self._gun_for(brain)
        if gun is not None:
            return {"k": "cannon", "at": self._foot(self.guns[gun]["p"]), "r": 3.2, "key": "gun%d" % gun,
                    "say": "taking peanuts to Marguerite by cannon"}
        at = self._meet()
        return {"k": "feed", "at": at, "r": FEED_R - 3.0, "key": "el%d%d" % (int(at[0] / 9.0), int(at[2] / 9.0)),
                "say": "taking a sack of peanuts to Marguerite"}

    def _foot(self, p: Sequence[float]) -> List[float]:
        return [p[0], p[1], p[2]]

    def _gun_for(self, brain) -> Optional[int]:
        """A cannon that would get this bot to the ring sooner than its legs
        (some of them fancy it, some never do)."""
        p = brain.p
        moment = engine.now()
        if self.on != "ring" or brain.t("chaos", 0.1) + (p.pid * 7919 % 100) / 100.0 < 0.55:
            return None
        for i, gun in enumerate(self.guns):
            if gun["fuse"] is not None and gun["fuse"]["pid"] != p.pid:
                continue
            if moment < gun["ready"]:
                continue
            if flat(p.pos, gun["p"]) < 70.0 and abs(p.pos[1] - gun["p"][1]) < 12.0:
                return i
        return None

    def _barrel_for(self, pos: Sequence[float]) -> Optional[List[float]]:
        """The barrel it is the shortest way round by, from here to her."""
        meet = self._meet()
        best, best_d = None, 1e9
        for p in self.barrels:
            d = math.dist(p, pos) + math.dist(p, meet)
            if d < best_d:
                best, best_d = p, d
        return best

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        role = brain.role
        twist = self.w.pct("twist")
        theirs = self.busy() and self.team != p.team
        if self.busy() and not theirs:
            return None
        # she is pushing for the others: a mouse is quicker than an argument
        if theirs and role != "sniper" and self._errands(p.team, ("mouse",)) < 1:
            best, best_d = -1, 210.0
            for i, mouse in enumerate(self.mice):
                d = math.dist(mouse["p"], p.pos)
                if moment >= mouse["ready"] - 4.0 and d < best_d:
                    best, best_d = i, d
            if best >= 0 and (role != "pusher" or len(own.pushers) >= 2) and rng.random() < 0.15 + twist * 0.5:
                at = self.mice[best]["p"]
                return {"k": "mouse", "i": best, "at": [at[0], at[1] - 2.0, at[2]], "r": MOUSE_R - 1.6,
                        "key": "mouse%d" % best, "say": "going to wind up a clockwork mouse", "for": 30.0}
        # a sack of peanuts: one of each company's bots at a time, two to
        # win her back
        if self.mood in ("bolt",) or (self.mood == "spook" and self.calm_at - moment > 5.0):
            return None
        if role == "sniper" or (role == "pusher" and len(own.pushers) < 2 and rng.random() > 0.15):
            return None
        if self._errands(p.team, ("fetch_peanuts",)) >= (2 if theirs else 1):
            return None
        barrel = self._barrel_for(p.pos)
        if barrel is None or math.dist(barrel, p.pos) > 260.0:
            return None
        if rng.random() < 0.2 + twist * 0.7:
            return {"k": "fetch_peanuts", "at": [barrel[0], barrel[1] - 2.0, barrel[2]], "r": BARREL_R - 1.6,
                    "key": "nuts%d%d" % (int(barrel[0]), int(barrel[2])),
                    "say": "fetching a sack of peanuts for Marguerite", "for": 40.0}
        return None

    def job_valid(self, job, team):
        kind = job["k"]
        if kind == "fetch_peanuts":
            return not (self.busy() and self.team == team) and self.mood != "bolt"
        if kind == "mouse":
            return self.busy() and self.team != team and engine.now() >= self.mice[job["i"]]["ready"] - 4.0
        return None

    # ============================================================== tests
    def observe(self):
        out = {k: (round(v, 1) if isinstance(v, float) else v) for k, v in self.count.items()}
        out["mood"] = self.mood
        return out

    def selftest(self, observations):
        def most(key):
            return max([o.get(key, 0) for o in observations] or [0])
        worked = most("worked")
        return [("somebody fetches a sack of peanuts", most("fetched") > 0, most("fetched")),
                ("somebody feeds Marguerite", most("fed") > 0, most("fed")),
                ("she puts her back into a cart", worked > 5.0, "%.0f seconds" % worked)]
