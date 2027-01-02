"""Magnet Yard's twist (``magnet``): the great crane.

The crane stands on the cathedral at the middle of the yard, where the lines
cross, and its jib reaches both of them.  Every so often it powers up: a
klaxon, a hum, and a violet ring that follows a cart and closes on it.  When
it is shut the magnet fires -- the cart goes up off its rails, back along
its line through the air and down again, never behind the last depot it
passed and never from the last stretch before the terminus.

There are three answers, and a crew can use them all:

* **the cabs** (``points["cab"]``, one each side of the cathedral): hold E in
  either and the crane goes for the *other* company's cart.  The last hand
  on the levers is the one that counts, whoever's it is, right up to the
  moment it fires (a swing always leaves the other lot time to answer it);
* **the degauss chain** on the cart itself: hold E beside your own cart while
  the ring is on it and for a few seconds it is no more magnetic than a
  sandwich.  Fire then, and what the magnet picks up is a crushed car, which
  it drops beside you, hard.  Pull it too early and it has worn off again;
* **a roof**: it can only take what it can see.  The submarine, the canyon,
  the cathedral, the shredder hall and the tyre tunnel (and wherever a belt
  runs over the line) are cover -- ``extra["magnet"]["covers"]``, stretches
  of each lane -- and it cannot reach right under its own feet or past the
  end of its jib (``near``, ``far``).

Left to itself it goes for whichever cart is ahead.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .... import instance as engine
from ...rail_twists import Twist, flat, now, register

MAG_EVERY = (30.0, 42.0)      # between one lift (or miss) and the next power-up
MAG_FIRST = 0.6               # the first comes this fraction of that into the race
MAG_WAIT = 1.5                # nothing it can see: it looks again this often
MAG_PATIENCE = 12.0           # pointed at a cart under a roof, it waits this long for it to come out
MAG_POWER = 9.0               # the ring closing
MAG_LEAST = 4.6               # a cab's swing leaves at least this long
CAB_R = 5.4
CAB_HOLD = 1.6
CAB_REST = 1.6                # the levers settle after a swing
CHAIN_R = 9.0                 # how close to your own cart its chain is
CHAIN_HOLD = 1.2
CHAIN_ON = 6.0                # how long a cart stays degaussed
CHAIN_COOL = 24.0
MAG_BACK = 35.0               # how far back along its line a cart is put down
MAG_END = 25.0                # nothing is taken this close to a terminus
LIFT_UP, LIFT_CARRY, LIFT_DOWN = 1.5, 2.4, 1.5
LIFT_T = LIFT_UP + LIFT_CARRY + LIFT_DOWN
DROP_R = 9.0                  # how far the falling car's thump throws you
DROP_DAMAGE = 18.0
CREDIT = 60.0                 # a swing of the crane counts for this long


def _ease(k: float) -> float:
    k = max(0.0, min(1.0, k))
    return k * k * (3.0 - 2.0 * k)


@register
class Magnet(Twist):
    kind = "magnet"
    welcome = ("The great crane over the cathedral sees iron, and your cart is iron. When its ring closes on a cart "
               "the magnet picks it up and puts it down back along the line. Hold E in a control cab to aim it at "
               "theirs; hold E at your own cart as the ring closes to pull the degauss chain; or get under a roof.")
    jobs = ("crane", "chain")
    award = ("crane", "Crane Driver", "swung the great crane %d times")
    job_lines = {"crane": ["taking the crane", "aiming it at them", "on the cab", "magnets going on them lol"],
                 "chain": ["pulling the chain", "chain!!", "degaussing"],
                 "watchcab": ["holding the cab", "ive got the crane"]}

    # ------------------------------------------------------------ round
    def setup(self, area, extra, points, moment):
        spec = extra.get("magnet") or {}
        self.crane = [float(v) for v in (spec.get("crane") or [0.0, 100.0, 0.0])]
        self.near_r = float(spec.get("near", 60.0))
        self.far_r = float(spec.get("far", 260.0))
        self.covers = {lane: [(float(a), float(c)) for a, c in rows] for lane, rows in (spec.get("covers") or {}).items()}
        self.cabs = [{"p": list(m["p"]), "side": str(m.get("side") or "n"), "name": str(m.get("name") or "the cab")}
                     for m in points.get("cab", [])]
        self.phase = "idle"
        self.aim = ""                       # the lane it is pointed at
        self.by: Optional[Tuple[int, str, str, float]] = None     # who last swung it: pid, team, name, when
        self.next_at = moment + 1e9
        self.until = 0.0
        self.rest = 0.0
        self.patience = 0.0
        self.chain: Dict[str, Dict[str, Any]] = {t: {"until": 0.0, "cool": 0.0, "by": None} for t in self.w.TEAMS}
        self.flight: Optional[Dict[str, Any]] = None
        self.last: Dict[str, Any] = {}
        self.powers = self.swings = self.chains = self.grabs = self.fooled = self.covered = 0

    def on_live(self, moment):
        self.next_at = moment + self.w.rng.uniform(*MAG_EVERY) * MAG_FIRST

    # ------------------------------------------------------- what it sees
    def open(self, lane: str, d: float) -> bool:
        """Can the magnet get at a cart ``d`` along this line?"""
        path = self.w.lanes.get(lane)
        if path is None or d > path.length - MAG_END:
            return False
        if any(a <= d <= c for a, c in self.covers.get(lane, ())):
            return False
        x, z, _yaw = path.at(d)
        return self.near_r < math.hypot(x - self.crane[0], z - self.crane[2]) < self.far_r

    def exposed(self, lane: str) -> bool:
        cart = self.cart_on(lane)
        return cart is not None and self.open(lane, cart.d)

    def coming_out(self, lane: str, reach: float = 70.0) -> bool:
        """Is a cart it cannot see about to roll out from under its roof?"""
        cart = self.cart_on(lane)
        return cart is not None and any(self.open(lane, cart.d + 4.0 * k) for k in range(1, int(reach / 4.0) + 1))

    def will_see(self, lane: str, secs: float) -> bool:
        """... will it be in the open ``secs`` from now, rolling as it is?"""
        cart = self.cart_on(lane)
        return cart is not None and (self.open(lane, cart.d + max(cart.speed, 1.0) * secs) or self.open(lane, cart.d))

    def set_down(self, cart) -> float:
        """Where a cart taken now comes down: back along its line, never
        behind the last depot it passed, and never on top of a roof."""
        depots = self.w.depots.get(cart.lane) or []
        floor = depots[cart.passed - 1][0] + 1.0 if cart.passed else 8.0
        d = max(min(floor, cart.d), cart.d - MAG_BACK)
        while d < cart.d and not self.open(cart.lane, d):
            d += 1.0
        return min(d, cart.d)

    # ------------------------------------------------------------- crane
    def tick(self, playing, dt, moment):
        if self.phase == "idle":
            if moment >= self.next_at:
                self._power(moment)
        elif self.phase == "power":
            if moment >= self.until:
                self._fire(playing, moment)
        elif self.phase == "lift":
            self._carry(playing, moment)

    def _power(self, moment: float) -> None:
        seen = [lane for lane in self.w.lanes if self.exposed(lane)]
        if self.by is not None and self.aim not in seen and self.coming_out(self.aim):
            # somebody has given it a cart, and the cart is under a roof:
            # it hangs about outside for a while
            self.patience = self.patience or moment + MAG_PATIENCE
            if moment < self.patience:
                self.next_at = moment + MAG_WAIT
                return
        if not seen:
            self.next_at = moment + MAG_WAIT
            return
        self.patience = 0.0
        if self.aim not in seen:
            # nobody has pointed it at a cart it can see: it goes for the
            # one that is ahead, and nobody gets the credit
            self.aim = max(seen, key=lambda lane: self.cart_on(lane).fraction)
            self.by = None
        self.phase = "power"
        self.until = moment + MAG_POWER
        self.powers += 1
        team = self.lane_team(self.aim)
        self.send({"t": "rrx", "k": "magnet", "state": "power", "lane": self.aim, "in": MAG_POWER,
                   "by": self.by[2] if self.by else "", "team": self.by[1] if self.by else ""})
        self.event("rr_magnet_power", None, team, what=self.w._place(self.cart_on(self.aim).pos()))
        self.w._broadcast_state()

    def _fire(self, playing: List[Any], moment: float) -> None:
        lane = self.aim
        cart = self.cart_on(lane)
        self.phase = "idle"
        self.next_at = moment + self.w.rng.uniform(*MAG_EVERY)
        if cart is None:
            return
        chain = self.chain[cart.team]
        x, y, z = cart.pos()
        yaw = cart.path.at(cart.d)[2]
        if moment < chain["until"]:
            # nothing on the rails it can hold: it comes away with a car,
            # and lets go of that as well
            self.fooled += 1
            side = 1.0 if self.w.rng.random() < 0.5 else -1.0
            spot = [x + math.cos(yaw) * 7.0 * side, y, z - math.sin(yaw) * 7.0 * side]
            puller = self.w.players.get(chain["by"][0]) if chain["by"] else None
            if puller is not None:
                self.score(puller, 12, "", "rr_degauss")
            self.send({"t": "rrx", "k": "magnet", "state": "fooled", "lane": lane, "team": cart.team,
                       "by": chain["by"][1] if chain["by"] else "", "p": [round(v, 2) for v in spot]})
            self.event("rr_magnet_fooled", puller, cart.team)
            self._thump(playing, spot)
        elif not self.open(lane, cart.d):
            self.covered += 1
            self.send({"t": "rrx", "k": "magnet", "state": "covered", "lane": lane, "team": cart.team})
        else:
            self.grabs += 1
            self.phase = "lift"
            self.flight = {"lane": lane, "team": cart.team, "d0": cart.d, "d1": self.set_down(cart), "t0": moment}
            who = None
            if self.by is not None and moment - self.by[3] < CREDIT and self.by[1] != cart.team:
                who = self.w.players.get(self.by[0])
            if who is not None:
                self.score(who, 12, "", "rr_magnet_grabs")
            self.send({"t": "rrx", "k": "magnet", "state": "grab", "lane": lane, "team": cart.team,
                       "by": who.username if who is not None else ""})
            self.event("rr_magnet_grab", who, cart.team, what=self.w._place([x, y, z]))
            for player in playing:
                # (boots are iron too, a little)
                if flat(player.pos, [x, y, z]) < 7.0 and abs(player.pos[1] - y) < 6.0:
                    self._shove(player, 0.0, 22.0, 0.0)
        self.by = None
        self.w._broadcast_state()

    def _carry(self, playing: List[Any], moment: float) -> None:
        f = self.flight
        cart = self.cart_on(f["lane"]) if f else None
        if cart is None:
            self.phase, self.flight = "idle", None
            return
        t = moment - f["t0"]
        cart.d = f["d0"] + (f["d1"] - f["d0"]) * _ease((t - LIFT_UP) / LIFT_CARRY)
        cart.speed = 0.0
        cart.idle_since = moment
        if t < LIFT_T:
            return
        cart.d = f["d1"]
        x, y, z = cart.pos()
        self.phase, self.flight = "idle", None
        self.send({"t": "rrx", "k": "magnet", "state": "down", "lane": cart.lane, "team": cart.team})
        for player in playing:
            dx, dz = player.pos[0] - x, player.pos[2] - z
            r = math.hypot(dx, dz)
            if r < 5.0 and abs(player.pos[1] - y) < 6.0:
                k = 20.0 / max(0.6, r)
                self._shove(player, dx * k, 12.0, dz * k)
        self.w._broadcast_state()

    def _thump(self, playing: List[Any], spot: Sequence[float]) -> None:
        """The car comes down: anybody close is thrown clear of it."""
        for player in playing:
            dx, dz = player.pos[0] - spot[0], player.pos[2] - spot[2]
            r = math.hypot(dx, dz)
            if r > DROP_R or abs(player.pos[1] - spot[1]) > 8.0:
                continue
            k = (1.0 - 0.5 * r / DROP_R) * 34.0 / max(0.6, r)
            self._shove(player, dx * k, 18.0, dz * k)
            if r < 3.4:
                self.w.apply_damage(player, None, DROP_DAMAGE, "a falling hatchback")

    def _shove(self, player, vx: float, vy: float, vz: float) -> None:
        if not player.alive:
            return
        player.extra["launch_until"] = engine.now() + 1.2
        if player.brain is not None:
            if vy > 4.0:
                player.brain.airborne = True
                player.brain.vy = max(player.brain.vy, vy)
            return
        player.send({"t": "knock", "v": [round(vx, 2), round(vy, 2), round(vz, 2)]})

    # ------------------------------------------------------------ carts
    def _flying(self, cart) -> bool:
        return self.phase == "lift" and self.flight is not None and self.flight["lane"] == cart.lane

    def limit(self, cart, moment):
        return (cart.d, "magnet") if self._flying(cart) else None

    def drive(self, cart, pushers, contested, braked, dt, moment):
        return 0.0 if self._flying(cart) else None

    # -------------------------------------------------------- holding E
    def _cab_at(self, player) -> Optional[Dict[str, Any]]:
        for cab in self.cabs:
            if self.near(player, cab["p"], CAB_R, 4.0):
                return cab
        return None

    def _swingable(self, team: str, moment: float) -> bool:
        """Is there anything for this company to do at the levers?"""
        return self.phase != "lift" and moment >= self.rest and self.aim != self.w.lane_for(self.w.rival(team))

    def _chainable(self, team: str, moment: float) -> bool:
        chain = self.chain[team]
        return self.phase == "power" and self.aim == self.w.lane_for(team) and moment >= chain["cool"]

    def what_here(self, player, moment):
        if self.carrying(player):
            return None
        cab = self._cab_at(player)
        if cab is not None:
            return ("crane", cab["side"], CAB_HOLD) if self._swingable(player.team, moment) else None
        cart = self.w.carts.get(player.team)
        if cart is not None and self._chainable(player.team, moment) and self.near(player, cart.pos(), CHAIN_R, 6.0):
            return ("chain", player.team, CHAIN_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind == "crane":
            if not self._swingable(player.team, moment):
                return True
            self.aim = self.w.lane_for(self.w.rival(player.team))
            self.by = (player.pid, player.team, player.username, moment)
            self.patience = 0.0
            self.rest = moment + CAB_REST
            self.swings += 1
            if self.phase == "power":
                self.until = max(self.until, moment + MAG_LEAST)
            self.score(player, 4, "crane")
            self.send({"t": "rrx", "k": "magnet", "state": "aim", "lane": self.aim, "by": player.username,
                       "team": player.team, "on": 1 if self.phase == "power" else 0,
                       "in": round(max(0.0, self.until - moment), 1)})
            if self.phase == "power":
                self.event("rr_magnet_aimed", player, self.lane_team(self.aim))
            self.w._broadcast_state()
            return True
        if kind == "chain":
            if not self._chainable(player.team, moment):
                return True
            self.chain[player.team] = {"until": moment + CHAIN_ON, "cool": moment + CHAIN_COOL,
                                       "by": (player.pid, player.username)}
            self.chains += 1
            self.score(player, 3, "chain")
            self.send({"t": "rrx", "k": "magnet", "state": "chain", "team": player.team, "by": player.username,
                       "on": CHAIN_ON, "early": 1 if self.until - moment > CHAIN_ON else 0})
            self.w._broadcast_state()
            return True
        return False

    # ------------------------------------------------------------ state
    def state(self, moment):
        out: Dict[str, Any] = {"phase": self.phase, "aim": self.aim, "team": self.by[1] if self.by else "",
                               "rest": round(max(0.0, self.rest - moment), 1)}
        out["chain"] = {t: [round(max(0.0, c["until"] - moment), 1), round(max(0.0, c["cool"] - moment), 1)]
                        for t, c in self.chain.items()}
        if self.phase == "power":
            out["left"] = round(max(0.0, self.until - moment), 2)
        elif self.phase == "lift" and self.flight:
            out["flight"] = {"lane": self.flight["lane"], "d0": round(self.flight["d0"], 1),
                             "d1": round(self.flight["d1"], 1), "t": round(moment - self.flight["t0"], 2)}
        else:
            out["next"] = round(max(0.0, self.next_at - moment), 1)
            out["wait"] = 1 if self.patience else 0
        return {"magnet": out}

    def context(self):
        moment = now()
        if self.phase == "power":
            who = self.w.team_name(self.lane_team(self.aim))
            lines = ["The great crane has powered up and its ring is closing on %s's cart: about %d seconds." %
                     (who, max(0, int(self.until - moment)))]
            if not self.exposed(self.aim):
                lines.append("Their cart is under a roof just now, where the magnet cannot get at it.")
            return lines
        if self.phase == "lift":
            return ["The magnet has %s's cart in the air." % self.w.team_name(self.flight["team"])]
        if self.aim:
            return ["The great crane is aimed at %s's cart; it powers up again in about %d seconds." %
                    (self.w.team_name(self.lane_team(self.aim)), max(0, int(self.next_at - moment)))]
        return ["The great crane is idle; whoever takes a control cab decides whose cart it picks up next."]

    # ------------------------------------------------------------- bots
    def _cab_near(self, pos: Sequence[float]) -> Optional[Dict[str, Any]]:
        return min(self.cabs, key=lambda c: flat(c["p"], pos)) if self.cabs else None

    def _on(self, team: str, kinds: Tuple[str, ...]) -> int:
        """How many of a company's bots are already at it."""
        return sum(1 for q in self.w.players.values()
                   if q.team == team and (q.extra.get("rr_job") or {}).get("k") in kinds)

    def _crane_job(self, cab: Dict[str, Any], say: str, kind: str = "crane", hold: bool = True, secs: float = 26.0
                   ) -> Dict[str, Any]:
        x, y, z = cab["p"]
        return {"k": kind, "side": cab["side"], "at": [x, y - 0.5, z], "r": CAB_R - 2.0, "hold": hold,
                "key": "cab%s" % cab["side"], "say": say, "for": secs}

    def _at_cart(self, cart) -> List[float]:
        """Where to stand to have a hand on a cart's chain for long enough:
        a little way ahead of it, while it rolls by."""
        return cart.path.point(min(cart.path.length, cart.d + 1.0 + cart.speed * 0.6))

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        team = p.team
        rng = brain.rng
        twist = self.w.pct("twist")
        if self.phase == "power" and self.aim == own.lane:
            left = self.until - moment
            # the ring is on our cart: the chain, when there is just time
            # for it to matter
            if self._chainable(team, moment) and self.exposed(own.lane) and 0.9 < left < CHAIN_ON - 0.6 and \
                    flat(own.pos(), p.pos) < 34.0 and not self._on(team, ("chain",)) and \
                    rng.random() < 0.35 + twist * 0.65:
                return {"k": "chain", "at": self._at_cart(own), "r": 5.6, "key": "chain%d" % int(own.d / 8),
                        "say": "pulling the cart's degauss chain", "for": 9.0}
        if self.phase == "lift" or not self.cabs or self.aim == rival.lane:
            # it is on them already: somebody stays by the levers
            if self.phase != "lift" and self.aim == rival.lane and brain.role in ("flex", "raider") and \
                    not self._on(team, ("watchcab",)):
                cab = self._cab_near(p.pos)
                if cab is not None and flat(cab["p"], p.pos) < 26.0 and rng.random() < 0.2 + twist * 0.4:
                    return self._crane_job(cab, "guarding the crane", "watchcab", False, 16.0)
            return None
        soon = self.next_at - moment < 24.0
        if self.phase == "power":
            # worth it only if there is something to hit when it fires
            soon = self.will_see(rival.lane, max(MAG_LEAST, self.until - moment)) or self.exposed(own.lane)
        if not soon or self._on(team, ("crane",)) >= (2 if self.phase == "power" else 1):
            return None
        cab = self._cab_near(p.pos)
        reach = 170.0 if self.phase == "power" else 230.0
        if cab is None or flat(cab["p"], p.pos) > reach:
            return None
        nearest = self.w._nearest_of_team(team, cab["p"]) is p
        if nearest or brain.role in ("flex", "raider"):
            if rng.random() < 0.3 + twist * (0.7 if self.phase == "power" else 0.4):
                return self._crane_job(cab, "taking the crane")
        return None

    def job_valid(self, job, team):
        moment = now()
        if job["k"] == "crane":
            return self.phase != "lift" and self.aim != self.w.lane_for(self.w.rival(team))
        if job["k"] == "watchcab":
            return self.phase != "lift" and self.aim == self.w.lane_for(self.w.rival(team))
        if job["k"] == "chain":
            cart = self.w.carts.get(team)
            if cart is None or not self._chainable(team, moment):
                return False
            job["at"] = self._at_cart(cart)          # (it rolls on while you run after it)
            return True
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"powers": self.powers, "swings": self.swings, "chains": self.chains, "grabs": self.grabs,
                "fooled": self.fooled, "covered": self.covered, "phase": self.phase,
                "took": self.flight["lane"] if self.flight else ""}

    def selftest(self, observations):
        def most(key: str) -> int:
            return max([o.get(key, 0) for o in observations] or [0])

        took = sorted({o.get("took") for o in observations if o.get("took")})
        return [("the great crane powers up", most("powers") >= 2, most("powers")),
                ("it picks a cart up and puts it down, or a crew fools it", most("grabs") + most("fooled") >= 1,
                 {"grabs": most("grabs"), "fooled": most("fooled"), "covered": most("covered"), "took": took}),
                ("somebody works a control cab", most("swings") >= 1, most("swings")),
                ("somebody pulls a degauss chain", most("chains") >= 1, most("chains"))]
