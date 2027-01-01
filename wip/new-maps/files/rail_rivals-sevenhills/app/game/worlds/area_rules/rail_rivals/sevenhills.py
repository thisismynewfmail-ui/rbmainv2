"""Seven Hills' twist: the lines are so steep that they are worked by water.

Each line climbs two **lifts** (``extra["waterlift"][lane]``: where along the
lane each starts and ends, ``s0`` and ``s1``; where its ``valve`` and its
``drain`` are worked from; its ``name``).  Beside a lift runs a counterweight
car with a tank, and the cart hangs on the other end of its cable: while there
is water in the tank the cart is hauled up, fast, pushed or not -- even with
the other company standing in the way, only slower -- and the water goes as it
climbs, so one full tank is one passage.  With the tank empty the cart climbs
at half the usual pushing speed, and left alone on the slope it soon slips
back down it.

A company fills its own tank by holding E at the valve at the top of the lift
(ten seconds for one pair of hands), early, if it is smart: a full tank holds
for the best part of a minute before it starts to seep.  The other company
pulls the plug: hold E at the drain cock, in the gallery right underneath.

The two lifts of a hill hang on one shaft: a tank that fills right up while
the other company's cart is on the sister lift tugs that cart back a little.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from ...rail_twists import Twist, flat, register

FILL_SECONDS = 10.0       # body-seconds it takes to fill a tank
DRAIN_SECONDS = 5.0       # ... and to empty a full one
WORK_R = 5.0              # how close to a valve or a cock you work it
KEEP_SECONDS = 45.0       # a full tank holds this long
SEEP = 1.0 / 25.0         # ... and then loses this much of itself a second
DRIP = 1.0 / 90.0         # a tank left part filled drips at this rate
HAUL = 8.5                # units a second up a lift on the water
HAUL_CROWDED = 3.0        # ... with the other company at the cart
HAUL_USE = 0.92           # how much of a full tank one passage takes
CRAWL = 0.5               # of the usual pushing speed, with no water
SLIP = 2.4                # an abandoned cart slips back this fast
SLIP_AFTER = 5.0
TUG = 7.0                 # how far the sister lift's cart is tugged back
TUG_SPEED = 9.0
FLUSH = 0.35              # emptying at least this much of a tank counts as draining it
TELL = 0.5                # how often a changing level is told
AHEAD = 170.0             # how far ahead of a cart its bots look for a lift to fill


@register
class WaterLift(Twist):
    kind = "waterlift"
    welcome = ("The streets are so steep that the lines are worked by water. Hold E at your valve at the top of a "
               "lift to fill its counterweight, and your cart is hauled straight up. Hold E at their drain cock, in "
               "the gallery under the lift, to empty theirs.")
    continuous = ("fill", "drain")
    jobs = ("fills", "drains")
    award = ("fills", "Lift Keeper", "filled %d counterweights")
    job_lines = {"fill": ["filling the tank", "on the valve", "water's coming", "bring the cart to the lift"],
                 "drain": ["pulling their plug", "in the galleries, draining them", "their tank's going down lol"]}

    def setup(self, area, extra, points, moment):
        self.lifts: Dict[str, List[Dict[str, Any]]] = {}
        for lane, rows in (extra.get("waterlift") or {}).items():
            if lane not in self.w.lanes:
                continue
            self.lifts[lane] = [{
                "lane": lane, "i": i, "s0": float(row["s0"]), "s1": float(row["s1"]),
                "len": max(1.0, float(row["s1"]) - float(row["s0"])), "valve": list(row["valve"]),
                "drain": list(row["drain"]), "name": str(row.get("name") or "the lift"),
                "level": 0.0, "full": False, "keep": 0.0, "hauling": False, "hauled": 0.0, "was_on": False, "tug": 0.0,
                "flow": 0, "told": 0.0, "fillers": {}, "drained": {}, "out": 0.0,
            } for i, row in enumerate(sorted(rows, key=lambda r: float(r["s0"])))]
        self.fills = 0
        self.drains = 0
        self.hauls = 0
        self.tugs = 0
        self.crawled = 0.0

    # ------------------------------------------------------------ helpers
    def lift(self, key: Tuple[str, int]) -> Optional[Dict[str, Any]]:
        rows = self.lifts.get(key[0]) or []
        return rows[key[1]] if 0 <= key[1] < len(rows) else None

    def under(self, cart) -> Optional[Dict[str, Any]]:
        """The lift this cart is on."""
        for lift in self.lifts.get(cart.lane, []):
            if lift["s0"] <= cart.d < lift["s1"] - 0.02:
                return lift
        return None

    def ahead(self, cart) -> Optional[Dict[str, Any]]:
        """The next lift this cart has still to get up."""
        if cart is None:
            return None
        for lift in self.lifts.get(cart.lane, []):
            if cart.d < lift["s1"] - 0.02:
                return lift
        return None

    def spent(self, lift: Dict[str, Any]) -> bool:
        """Its cart is up it: there is nothing more to do here."""
        cart = self.cart_on(lift["lane"])
        return cart is None or cart.d >= lift["s1"] - 0.02

    # ------------------------------------------------------------ carts
    def drive(self, cart, pushers, contested, braked, dt, moment):
        lift = self.under(cart)
        if lift is None:
            return None
        if lift["tug"] > 0.0:
            lift["tug"] = max(0.0, lift["tug"] - TUG_SPEED * dt)
            return -TUG_SPEED
        lift["hauling"] = False
        if braked:
            return None
        if lift["level"] > 0.0:
            speed = HAUL_CROWDED if contested else HAUL
            step = speed * dt
            lift["level"] = max(0.0, lift["level"] - step / lift["len"] * HAUL_USE)
            lift["hauled"] += step
            lift["hauling"] = True
            if lift["level"] <= 0.0:
                lift["full"] = False
            return speed
        if contested:
            return None
        if pushers:
            from ...rail_rivals import BASE_SPEED, CREW, STOKE_BOOST
            self.crawled += dt
            crew = CREW[min(len(pushers), len(CREW) - 1)]
            return BASE_SPEED * crew * CRAWL * (STOKE_BOOST if moment < cart.stoke_until else 1.0)
        if moment - cart.idle_since > SLIP_AFTER:
            return -SLIP
        return None

    def floor(self, cart):
        lift = self.under(cart)
        return lift["s0"] if lift is not None else 0.0

    # ------------------------------------------------------------ the water
    def tick(self, playing, dt, moment):
        hands: Dict[Tuple[str, str, int], List[Any]] = {}
        for player in playing:
            act = player.extra.get("act")
            if act and act.get("k") in self.continuous:
                lane, i = act["key"]
                hands.setdefault((act["k"], lane, i), []).append(player)
        for lane, rows in self.lifts.items():
            cart = self.cart_on(lane)
            for lift in rows:
                i = lift["i"]
                filling = hands.get(("fill", lane, i), [])
                draining = hands.get(("drain", lane, i), [])
                before = lift["level"]
                if filling:
                    self._fill(lift, filling, dt, moment)
                elif before > 0.0 and not lift["hauling"]:
                    if lift["full"]:
                        if moment >= lift["keep"]:
                            lift["level"] = max(0.0, before - SEEP * dt)
                    else:
                        lift["level"] = max(0.0, before - DRIP * dt)
                if draining:
                    self._drain(lift, draining, dt, moment)
                if lift["level"] <= 0.0:
                    lift["full"] = False
                self._passage(lift, cart, moment)
                flow = 1 if filling and not draining else (-1 if draining else (2 if lift["hauling"] else 0))
                changed = abs(lift["level"] - before) > 1e-6
                if flow != lift["flow"] or (changed and moment - lift["told"] >= TELL):
                    lift["flow"] = flow
                    lift["told"] = moment
                    self.w._broadcast_state()

    def _fill(self, lift, players, dt: float, moment: float) -> None:
        lift["level"] = min(1.0, lift["level"] + dt * len(players) / FILL_SECONDS)
        for player in players:
            lift["fillers"][player.pid] = lift["fillers"].get(player.pid, 0.0) + dt
        if lift["level"] < 1.0:
            return
        lift["keep"] = moment + KEEP_SECONDS
        if lift["full"]:
            return
        lift["full"] = True
        self.fills += 1
        for player in players:
            self.score(player, 6, "fills")
            player.extra.pop("act", None)
        self.send({"t": "rrx", "k": "lift", "state": "full", "lane": lift["lane"], "i": lift["i"], "by": players[0].username,
                   "team": players[0].team})
        self.event("rr_tank_full", players[0], self.lane_team(lift["lane"]), what=lift["name"])
        self._tug(lift, players[0])

    def _tug(self, lift, player) -> None:
        """The two lifts of a hill hang on one shaft: this tank going down
        with a jerk pulls the other company's cart back, if it is on its way
        up the sister lift."""
        for lane, rows in self.lifts.items():
            if lane == lift["lane"] or lift["i"] >= len(rows):
                continue
            sister = rows[lift["i"]]
            cart = self.cart_on(lane)
            if cart is None or self.under(cart) is not sister or cart.d - sister["s0"] < 3.0:
                continue
            sister["tug"] = min(TUG, cart.d - sister["s0"] - 1.0)
            self.tugs += 1
            self.score(player, 4)
            self.send({"t": "rrx", "k": "lift", "state": "tug", "lane": lane, "i": sister["i"], "by": player.username,
                       "team": player.team})
            self.event("rr_lift_tug", player, cart.team, what=sister["name"])

    def _drain(self, lift, players, dt: float, moment: float) -> None:
        out = min(lift["level"], dt * len(players) / DRAIN_SECONDS)
        lift["level"] -= out
        lift["out"] += out
        for player in players:
            lift["drained"][player.pid] = lift["drained"].get(player.pid, 0.0) + out / len(players)
        if lift["level"] > 1e-6:
            return
        lift["level"] = 0.0
        for player in players:
            player.extra.pop("act", None)
        if lift["out"] >= FLUSH:
            self.drains += 1
            for pid, share in lift["drained"].items():
                player = self.w.players.get(pid)
                if player is not None and share >= 0.12:
                    self.score(player, 10, "drains", "rr_tanks_drained")
            self.send({"t": "rrx", "k": "lift", "state": "drained", "lane": lift["lane"], "i": lift["i"], "by": players[0].username,
                       "team": players[0].team})
            victim = self.lane_team(lift["lane"])
            self.event("rr_tank_drained", players[0], victim, what=lift["name"])
        lift["out"] = 0.0
        lift["drained"] = {}
        lift["fillers"] = {}

    def _passage(self, lift, cart, moment: float) -> None:
        """A cart at the top of a lift: was it the water that brought it?"""
        if cart is None:
            return
        on = lift["s0"] <= cart.d < lift["s1"] - 0.02
        if lift["was_on"] and not on and cart.d >= lift["s1"] - 0.02:
            if lift["hauled"] >= lift["len"] * 0.5:
                self.hauls += 1
                for pid, seconds in lift["fillers"].items():
                    player = self.w.players.get(pid)
                    if player is not None and seconds >= 1.5:
                        self.score(player, 10, "", "rr_tanks_filled")
                self.send({"t": "rrx", "k": "lift", "state": "hauled", "lane": lift["lane"], "i": lift["i"], "team": cart.team})
                self.event("rr_hauled", None, cart.team, what=lift["name"])
            lift.update({"level": 0.0, "full": False, "hauling": False, "hauled": 0.0, "fillers": {}, "drained": {}, "out": 0.0})
            self.w._broadcast_state()
        elif on and not lift["was_on"]:
            lift["hauled"] = 0.0
        lift["was_on"] = on

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        if player.extra.get("coal") or self.carrying(player):
            return None
        own = self.w.lane_for(player.team)
        for lane, rows in self.lifts.items():
            for lift in rows:
                if lane == own:
                    if self.near(player, lift["valve"], WORK_R, 4.0) and lift["level"] < 1.0 and not self.spent(lift):
                        return ("fill", (lane, lift["i"]), 1.0)
                elif self.near(player, lift["drain"], WORK_R, 4.0) and lift["level"] > 0.0 and not self.spent(lift):
                    return ("drain", (lane, lift["i"]), 1.0)
        return None

    def act_progress(self, player, act):
        lift = self.lift(act.get("key") or ("", 0))
        if lift is None:
            return None
        return lift["level"] if act.get("k") == "fill" else 1.0 - lift["level"]

    # ------------------------------------------------------------ state
    def state(self, moment):
        return {"waterlift": {lane: [{"lv": round(r["level"], 3), "flow": r["flow"], "full": 1 if r["full"] else 0,
                                      "keep": round(max(0.0, r["keep"] - moment), 1) if r["full"] else 0}
                                     for r in rows] for lane, rows in self.lifts.items()}}

    def context(self):
        lines = []
        for lane in sorted(self.lifts):
            cart = self.cart_on(lane)
            lift = self.ahead(cart)
            if cart is None or lift is None:
                continue
            who = self.w.team_name(cart.team)
            water = int(round(lift["level"] * 100))
            if self.under(cart) is lift:
                lines.append("%s's cart is on %s, %s." % (who, lift["name"], "being hauled up by the water" if water
                                                          else "crawling up it with an empty counterweight"))
            else:
                lines.append("%s's next lift is %s; its counterweight is %d%% full." % (who, lift["name"], water))
        return lines

    # ------------------------------------------------------------- bots
    def _on_it(self, team: str, key: str) -> int:
        return sum(1 for q in self.w.players.values()
                   if q.team == team and (q.extra.get("rr_job") or {}).get("key") == key)

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        role = brain.role
        twist = self.w.pct("twist")
        # our next lift: somebody runs ahead of the cart and fills it
        lift = self.ahead(own)
        if lift is not None and lift["level"] < 0.9:
            gap = lift["s0"] - own.d
            key = "valve%s%d" % (own.lane, lift["i"])
            if gap < AHEAD and self._on_it(p.team, key) < (2 if gap < 60.0 else 1):
                nearest = self.w._nearest_of_team(p.team, lift["valve"]) is p
                handy = role in ("flex", "pusher") and flat(lift["valve"], p.pos) < 190.0
                if (nearest or handy) and rng.random() < 0.3 + twist * 0.65:
                    return {"k": "fill", "lane": own.lane, "i": lift["i"], "at": list(lift["valve"]), "r": WORK_R - 1.8,
                            "key": key, "say": "filling the counterweight of %s" % lift["name"], "for": 45.0}
        # theirs: down into the galleries to pull the plug
        lift = self.ahead(rival)
        if lift is not None and lift["level"] > 0.3:
            gap = lift["s0"] - rival.d
            key = "drain%s%d" % (rival.lane, lift["i"])
            keen = role == "raider" or (role == "flex" and rng.random() < 0.6)
            if keen and gap < AHEAD + 30.0 and self._on_it(p.team, key) < 2 and flat(lift["drain"], p.pos) < 260.0 and \
                    rng.random() < 0.25 + twist * 0.65:
                return {"k": "drain", "lane": rival.lane, "i": lift["i"], "at": list(lift["drain"]), "r": WORK_R - 1.8,
                        "key": key, "say": "going down to drain %s" % lift["name"], "for": 45.0}
        return None

    def job_valid(self, job, team):
        if job["k"] not in ("fill", "drain"):
            return None
        lift = self.lift((job["lane"], job["i"]))
        if lift is None or self.spent(lift):
            return False
        return lift["level"] < 0.995 if job["k"] == "fill" else lift["level"] > 0.02

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"fills": self.fills, "drains": self.drains, "hauls": self.hauls, "tugs": self.tugs,
                "crawled": round(self.crawled, 1)}

    def selftest(self, observations):
        def most(key):
            return max([o.get(key, 0) for o in observations] or [0])
        return [("a counterweight is filled", most("fills") >= 1, most("fills")),
                ("a cart is hauled up a lift by the water", most("hauls") >= 1, most("hauls")),
                ("somebody drains a tank, or a cart crawls up a lift without water", most("drains") > 0 or most("crawled") > 0,
                 {"drains": most("drains"), "crawled": most("crawled"), "tugs": most("tugs")})]
