"""Windwagon Flats: the wind, and the sails on both carts.

The wind blows across the flat towards one of eight quarters.  Every half a
minute or so it swings to another (:data:`WIND_EVERY`): the harps in the grove
sing :data:`WIND_WARN` seconds before it does, the vane on Mirror Station and
every sock and flag on the flat follow it round -- and in the water, where the
client draws the vane upside down, it points the way the *next* wind will blow
from the moment the last one settled.

Each cart carries one square sail, set or furled.  What the wind makes of it
goes by the angle between the wind and the way the cart is heading, and the
lines wind about, so the same wind can be fair for one cart and foul for the
other, or change its mind round a bend:

* **set, the wind behind**: the crew push a cart that is half flying, and with
  nobody by it at all it creeps along on its own;
* **set, the wind ahead** (taken aback): the crew push against the canvas, and
  with nobody by it the cart is driven slowly back, though never past the
  last depot it passed;
* **furled**, or the wind across: a cart like any other.

Gusts come now and then and double all of it for a few seconds.

Hold E by a cart to work its sail: your own crew set or furl it in a moment;
the other company can take in a sail that is drawing or, worse, set one into a
headwind, if they can stand there long enough.  And at the Great Whistle in
the harp grove or the bell rope in the village's chapel anybody can whistle up
a wind: the next one comes at once, and comes round behind their own cart.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

from ...rail_twists import Twist, flat, now, register

WIND_EVERY = (30.0, 38.0)       # how long a wind blows from one quarter
WIND_WARN = 6.0                 # the harps sing this long before it swings
WIND_FIRST = 26.0               # the first swing of a race comes this soon
GUST_EVERY = (8.0, 13.0)
GUST_SECONDS = 3.0
GUST_FORCE = 1.8
BITE = 0.34                     # nearer across than this and a sail only flaps
FAIR_PUSH = 0.42                # a fair wind on top of the crew's push (at its best angle)
FOUL_PUSH = 0.45                # ... and what a foul one takes off it
CREEP = 1.7                     # units a second a fair wind moves a cart nobody pushes
DRAG = 1.3                      # ... and a foul one moves it back
SAIL_R = 8.0                    # how close to a cart its lines can be reached
SAIL_DY = 6.0
TRIM_HOLD = 0.9
SPOIL_HOLD = 1.8
FAST_OWN = 3.0                  # lines just made fast by a cart's own crew: nobody else's for this long
FAST_RIVAL = 7.0                # ... and after the other company has been at them, for this long
WHISTLE_R = 4.8
WHISTLE_HOLD = 2.4
WHISTLE_REST = 48.0
QUARTERS = 8

# the quarter a wind comes FROM, by the way it blows (yaw = k * 45 degrees:
# 0 towards +z, 2 towards +x)
NAMES = ("north", "north-west", "west", "south-west", "south", "south-east", "east", "north-east")


def yaw_of(k: int) -> float:
    return (k % QUARTERS) * math.pi / 4.0


@register
class Sails(Twist):
    kind = "sails"
    welcome = ("The carts carry sails and the wind keeps swinging round. Hold E by your cart to SET its sail when the "
               "wind is behind it and FURL it when the wind is ahead -- or trim theirs all wrong. The harps sing just "
               "before the wind turns, and the water always knows first.")
    jobs = ("trims", "abacks", "whistles")
    award = ("trims", "Sailing Master", "trimmed the sail %d times")
    job_lines = {"sail": ["getting the sail", "sail!!", "on the ropes", "trimming it"],
                 "unsail": ["messing with their sail", "going for their ropes", "their sail lol"],
                 "whistle": ["whistling up a wind", "going to the whistle", "calling the wind"]}

    def setup(self, area, extra, points, moment):
        self.k = 2                              # a west wind to start on: fair for both, and time to learn
        self.next_k = 2
        self.shift_at = moment + 1e9
        self.warned = False
        self.gust_at = moment + 1e9
        self.gust_until = 0.0
        self.tilt = 0.0                         # whose way the winds have been, so far
        self.sails: Dict[str, Dict[str, Any]] = {
            team: {"set": False, "fast": 0.0, "by": ""} for team in self.w.carts}
        self.whistles = [list(m["p"]) for m in points.get("whistle", [])]
        self.whistle_ok = moment + 1e9
        self.told = 0.0
        self.shifts = 0
        self.trims = 0
        self.abacks = 0
        self.called = 0
        self.crept = 0.0
        self.dragged = 0.0

    def on_live(self, moment):
        self.k = 2
        self.next_k = self._pick(None)
        self.shift_at = moment + WIND_FIRST
        self.gust_at = moment + self.w.rng.uniform(*GUST_EVERY)
        self.whistle_ok = moment + 20.0
        self.w._broadcast_state()

    # ------------------------------------------------------------ the wind
    def heading(self, cart) -> float:
        return cart.path.at(cart.d)[2]

    def along(self, cart, k: Optional[int] = None) -> float:
        """How far a wind is behind this cart: 1 dead astern, -1 dead ahead,
        0 when it only flaps the canvas."""
        c = math.cos(yaw_of(self.k if k is None else k) - self.heading(cart))
        return c if abs(c) >= BITE else 0.0

    def _pick(self, caller) -> int:
        """The next quarter.  Left alone it is anybody's guess, leaning
        whichever way evens things up; whistled for, it is the one that
        suits the whistler best."""
        carts = self.w.carts
        red, blue = carts.get("red"), carts.get("blue")
        options = [k for k in range(QUARTERS) if k != self.k]
        if red is None or blue is None:
            return self.w.rng.choice(options)
        if caller is not None:
            own = carts.get(caller.team)
            other = carts.get(self.w.rival(caller.team))
            return max(options, key=lambda k: self.along(own, k) - 0.4 * self.along(other, k) + self.w.rng.random() * 0.02)
        weights = []
        for k in options:
            r, b = self.along(red, k), self.along(blue, k)
            lean = self.tilt + (r - b)
            weights.append((0.05 + math.exp(-lean * lean)) * (0.35 if r == 0.0 and b == 0.0 else 1.0))
        roll = self.w.rng.random() * sum(weights)
        for k, weight in zip(options, weights):
            roll -= weight
            if roll <= 0.0:
                return k
        return options[-1]

    def _warn(self, moment: float, caller=None) -> None:
        self.warned = True
        self.shift_at = moment + WIND_WARN
        self.send({"t": "rrx", "k": "wind", "state": "warn", "next": round(yaw_of(self.next_k), 4), "in": WIND_WARN,
                   "from": NAMES[self.next_k], "by": caller.username if caller is not None else "",
                   "team": caller.team if caller is not None else ""})
        self.w._broadcast_state()

    def _shift(self, moment: float) -> None:
        self.k = self.next_k
        self.warned = False
        self.shifts += 1
        red, blue = self.w.carts.get("red"), self.w.carts.get("blue")
        fair = {}
        for cart in (red, blue):
            if cart is not None:
                c = self.along(cart)
                fair[cart.team] = 1 if c > 0 else (-1 if c < 0 else 0)
        if red is not None and blue is not None:
            self.tilt = max(-2.5, min(2.5, self.tilt + self.along(red) - self.along(blue)))
        self.next_k = self._pick(None)
        self.shift_at = moment + self.w.rng.uniform(*WIND_EVERY)
        self.gust_at = moment + self.w.rng.uniform(*GUST_EVERY)
        self.send({"t": "rrx", "k": "wind", "state": "shift", "yaw": round(yaw_of(self.k), 4), "from": NAMES[self.k],
                   "fair": fair})
        self.event("rr_wind_shift", None, "", what=NAMES[self.k], fair=fair)
        self.w._broadcast_state()

    def tick(self, playing, dt, moment):
        if not self.warned and moment >= self.shift_at - WIND_WARN:
            self._warn(moment)
        elif self.warned and moment >= self.shift_at:
            self._shift(moment)
        if moment >= self.gust_at:
            self.gust_until = moment + GUST_SECONDS
            self.gust_at = moment + GUST_SECONDS + self.w.rng.uniform(*GUST_EVERY)
            self.send({"t": "rrx", "k": "wind", "state": "gust", "for": GUST_SECONDS})

    # ------------------------------------------------------------ carts
    def bite(self, cart, moment: float) -> float:
        """What the wind does to this cart as its sail stands: above 0 it
        drives it, below it holds it back."""
        sail = self.sails.get(cart.team)
        if sail is None or not sail["set"]:
            return 0.0
        return self.along(cart) * (GUST_FORCE if moment < self.gust_until else 1.0)

    def drive(self, cart, pushers, contested, braked, dt, moment):
        if contested or braked:
            return None
        c = self.bite(cart, moment)
        if c == 0.0:
            return None
        if not pushers:
            if c > 0.0:
                self.crept += CREEP * c * dt
                return CREEP * c
            self.dragged += DRAG * -c * dt
            return DRAG * c
        from .. import rail_rivals as race
        crew = race.CREW[min(len(pushers), len(race.CREW) - 1)]
        speed = race.BASE_SPEED * crew * (race.STOKE_BOOST if moment < cart.stoke_until else 1.0)
        if c > 0.0:
            return speed * (1.0 + FAIR_PUSH * c)
        return speed * max(0.3, 1.0 + FOUL_PUSH * c)

    def wrong(self, team: str) -> bool:
        """Is this company's sail set into the wind, or furled with a fair
        one blowing?"""
        cart, sail = self.w.carts.get(team), self.sails.get(team)
        if cart is None or sail is None:
            return False
        c = self.along(cart)
        return (c > 0.0 and not sail["set"]) or (c < 0.0 and sail["set"])

    # -------------------------------------------------------- holding E
    def _reach(self, player, cart) -> bool:
        if cart is None:
            return False
        x, y, z = cart.pos()
        return math.hypot(player.pos[0] - x, player.pos[2] - z) <= SAIL_R and abs(player.pos[1] - y) <= SAIL_DY

    def what_here(self, player, moment):
        if player.extra.get("coal"):
            return None
        for i, spot in enumerate(self.whistles):
            if self.near(player, spot, WHISTLE_R, 4.0):
                return ("whistle", i, WHISTLE_HOLD) if moment >= self.whistle_ok and not self.warned else None
        team = player.team
        if self._reach(player, self.w.carts.get(team)):
            return ("sail", (team, not self.sails[team]["set"]), TRIM_HOLD)
        rival = self.w.rival(team)
        if self._reach(player, self.w.carts.get(rival)) and moment >= self.sails[rival]["fast"]:
            return ("unsail", (rival, not self.sails[rival]["set"]), SPOIL_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind == "whistle":
            if moment < self.whistle_ok or self.warned:
                return True
            self.called += 1
            self.whistle_ok = moment + WHISTLE_REST
            self.next_k = self._pick(player)
            self.score(player, 6, "whistles")
            self.send({"t": "rrx", "k": "whistle", "i": key, "by": player.username, "team": player.team})
            self.event("rr_wind_whistle", player, self.w.rival(player.team))
            self._warn(moment, player)
            return True
        if kind not in ("sail", "unsail"):
            return False
        team, want = key
        sail, cart = self.sails.get(team), self.w.carts.get(team)
        if sail is None or cart is None or sail["set"] == want:
            return True                              # (somebody else's hands got there first)
        own = kind == "sail"
        sail["set"] = want
        sail["fast"] = moment + (FAST_OWN if own else FAST_RIVAL)
        sail["by"] = player.username
        c = self.along(cart)
        good = (c > 0.0) == want if c != 0.0 else None
        if own and good:
            self.trims += 1
            self.score(player, 6, "trims", "rr_trims")
            self.event("rr_sail_trim", player, team, set=bool(want))
        elif not own and good is False:
            self.abacks += 1
            self.score(player, 8, "abacks", "rr_abacks")
            self.event("rr_sail_aback", player, team, set=bool(want))
        self.send({"t": "rrx", "k": "sail", "team": team, "set": 1 if want else 0, "by": player.username,
                   "by_team": player.team, "good": 0 if good is None else (1 if good else -1)})
        self.w._broadcast_state()
        return True

    # ------------------------------------------------------------ state
    def state(self, moment):
        return {"wind": {
            "yaw": round(yaw_of(self.k), 4), "next": round(yaw_of(self.next_k), 4),
            "from": NAMES[self.k], "then": NAMES[self.next_k],
            "left": round(max(0.0, min(99.0, self.shift_at - moment)), 1), "warn": 1 if self.warned else 0,
            "gust": round(max(0.0, self.gust_until - moment), 1),
            "whistle": round(max(0.0, min(99.0, self.whistle_ok - moment)), 1),
            "sails": {team: {"set": 1 if s["set"] else 0, "fast": round(max(0.0, s["fast"] - moment), 1)}
                      for team, s in self.sails.items()}}}

    def context(self):
        lines = ["The wind is blowing from the %s." % NAMES[self.k]]
        for team, cart in self.w.carts.items():
            c, up = self.along(cart), self.sails[team]["set"]
            how = "behind" if c > 0 else ("ahead of" if c < 0 else "across")
            lines.append("It is %s %s's cart, whose sail is %s%s." % (
                how, self.w.team_name(team), "set" if up else "furled", " -- all wrong" if self.wrong(team) else ""))
        if self.warned:
            lines.append("The harps are singing: it is about to swing round to the %s." % NAMES[self.next_k])
        return lines

    # ------------------------------------------------------------- bots
    def _by(self, cart, side: float) -> List[float]:
        """A spot by the cart's lines, on one side of it."""
        x, z, yaw = cart.path.at(cart.d)
        return [x + math.cos(yaw) * side * 4.0, cart.path.height(cart.d), z - math.sin(yaw) * side * 4.0]

    def _sail_job(self, kind: str, brain, cart, say: str) -> Dict[str, Any]:
        side = 1.0 if (brain.p.pid * 2654435761) % 1000 < 500 else -1.0
        return {"k": kind, "team": cart.team, "side": side, "at": self._by(cart, side), "r": SAIL_R - 3.0,
                "key": "sail%s%d" % (cart.team, int(cart.d / 6.0)), "say": say, "for": 16.0}

    def urgent(self, brain):
        return brain.role == "pusher" and self.wrong(brain.p.team) and self.sails[brain.p.team]["set"]

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        twist = self.w.pct("twist")
        # our own sail is all wrong: whoever is nearest, or anybody at the cart
        if self.wrong(p.team):
            away = flat(p.pos, own.pos())
            if self.w._nearest_of_team(p.team, own.pos()) is p or (away < 14.0 and rng.random() < 0.25 + twist * 0.5):
                up = self.sails[p.team]["set"]
                return self._sail_job("sail", brain, own, "furling our sail, the wind is ahead" if up
                                      else "setting our sail, the wind is behind us")
        raiding = brain.role == "raider" or (brain.role == "flex" and rival.fraction > own.fraction + 0.04)
        # theirs is all right: put that right
        if raiding and self.along(rival) != 0.0 and not self.wrong(rival.team) and moment >= self.sails[rival.team]["fast"] and \
                flat(p.pos, rival.pos()) < 170.0 and rng.random() < 0.18 + twist * 0.4:
            up = self.sails[rival.team]["set"]
            return self._sail_job("unsail", brain, rival, "taking in their sail" if up else "setting their sail into the wind")
        # nobody's wind: whistle up another
        if self.whistles and moment >= self.whistle_ok and not self.warned and self.shift_at - moment > 12.0 and \
                self.along(own) <= 0.0 and brain.role in ("flex", "raider") and rng.random() < 0.10 + twist * 0.3:
            spot = min(self.whistles, key=lambda s: flat(s, p.pos))
            if flat(spot, p.pos) < 190.0:
                return {"k": "whistle", "at": list(spot), "r": WHISTLE_R - 1.6, "key": "whistle%d" % int(spot[2]),
                        "say": "going to whistle up a wind", "for": 30.0}
        return None

    def job_valid(self, job, team):
        moment = now()
        if job["k"] == "whistle":
            return moment >= self.whistle_ok and not self.warned and self.along(self.w.carts[team]) <= 0.0
        if job["k"] not in ("sail", "unsail"):
            return None
        cart = self.w.carts.get(job["team"])
        if cart is None:
            return False
        # (the cart rolls on under them: so does the spot beside it)
        job["at"] = self._by(cart, job["side"])
        job["key"] = "sail%s%d" % (cart.team, int(cart.d / 6.0))
        if job["k"] == "sail":
            return self.wrong(cart.team)
        return self.along(cart) != 0.0 and not self.wrong(cart.team) and moment >= self.sails[cart.team]["fast"]

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"shifts": self.shifts, "trims": self.trims, "abacks": self.abacks, "whistles": self.called,
                "crept": round(self.crept, 1), "dragged": round(self.dragged, 1), "from": NAMES[self.k],
                "set": [t for t, s in self.sails.items() if s["set"]]}

    def selftest(self, observations):
        def most(key: str) -> float:
            return max([o.get(key, 0) for o in observations] or [0])
        winds = {o.get("from") for o in observations if o.get("from")}
        return [("the wind swings round", most("shifts") >= 2 and len(winds) >= 2, sorted(winds)),
                ("the bots trim their own sails", most("trims") >= 2, most("trims")),
                ("somebody spoils a sail or whistles up a wind", most("abacks") + most("whistles") > 0,
                 {"abacks": most("abacks"), "whistles": most("whistles")})]
