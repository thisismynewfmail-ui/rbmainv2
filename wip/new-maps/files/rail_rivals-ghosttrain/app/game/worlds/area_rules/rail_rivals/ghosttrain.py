"""Wraithwood Halt's twist: the 3:33.

A train that went into the tarn a hundred years ago still runs.  Every
minute or so the bells toll; ten seconds later it comes out of the
bricked-up tunnel beyond one line's terminus and down the whole of that line
the wrong way, at a cart's face.

What it needs from the place is in ``extra["ghost"]``: ``path`` (the ghost
line down each lane, from beyond the start to beyond the terminus -- it is
the track itself, except that it swings out round every lych-gate), ``lead``
(how far the ghost line starts before the lane does), ``shelters`` (each
lane's lych-gates: how far down the line, how much track they cover either
way), ``bell`` (the seance bell in the abbey) and ``stops`` (where on The
Last Stop's platforms it puts people off).

There is one rule and it is geometry: whatever is on the ghost line where the
train is, it goes through.  A cart is thrown back up its line and stands
frozen white for a while; a person is taken for a ride, and put off, unhurt,
at The Last Stop.  Under a lych-gate the ghost line is somewhere else, so
nothing happens to a cart there -- the gate holds it from the first toll
until the train is by, and the draught of it going past pushes the cart on.

The two lines take turns.  Whoever strikes the seance bell (hold E) turns the
next one onto the other company's line, up to the first toll; then the bell
wants a while before anybody can strike it again.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ...rail_twists import Twist, flat, now, register

FIRST = 30.0                  # the race's first toll
EVERY = (34.0, 42.0)          # from a train having gone to the next toll
TOLL = 10.0                   # the bells, before it comes
SPEED = 66.0
LENGTH = 158.0                # an engine, its tender, six coaches, the van
CART_R = 5.6                  # a cart this near the ghost line is in the way
BODY_R = 4.0                  # (flat against a viaduct's parapet, you feel it go by)
BODY_DY = 9.0
THROW = 34.0                  # how far back it throws a cart
THROW_SPEED = 19.0
FROZEN = 7.0                  # ... and how long it stands there white, from the hit
WAKE = 8.0                    # what its draught is worth to a cart it passed, in stoked seconds
BELL_R = 8.0
BELL_HOLD = 2.0
BELL_REST = 13.0
BELL_SHUT = 1.5               # no striking it this close to the toll
STEP_OFF = 2.8                # a bot on the rails gets off them this long before it comes
CREW_PACE = 4.6               # what a crew may be counted on for, units a second
WAIT_FROM = 9.0               # bots keep a cart in a gate from this long before the toll


@register
class GhostTrain(Twist):
    kind = "ghosttrain"
    welcome = ("When the bells toll the 3:33 comes down one of the two lines, straight at the cart. Have your cart under a "
               "lych-gate and stay off the rails. Hold E at the seance bell in the abbey to turn the next one onto their line.")
    jobs = ("called", "seances", "rides")
    award = ("called", "Medium", "turned the 3:33 on the other company %d times")
    job_lines = {"seance": ["ringing the seance bell", "ghost train on them lol", "going to the abbey, bell"],
                 "wait": ["keep it under the gate", "wait here for the train", "hold it in the gate"]}

    # ------------------------------------------------------------ round
    def setup(self, area, extra, points, moment):
        from ...rail_rivals import Lane
        spec = extra.get("ghost") or {}
        self.path: Dict[str, Any] = {lane: Lane(pts) for lane, pts in (spec.get("path") or {}).items()}
        self.gates: Dict[str, List[Dict[str, Any]]] = {
            lane: sorted((dict(row) for row in rows), key=lambda g: g["d"]) for lane, rows in (spec.get("shelters") or {}).items()}
        self.bell: Optional[List[float]] = list(spec["bell"]) if spec.get("bell") else None
        self.stops = [list(p) for p in spec.get("stops") or []]
        # where each lane's distances are on its ghost line, every four units
        self.table: Dict[str, List[float]] = {}
        for lane, path in self.w.lanes.items():
            ghost = self.path.get(lane)
            if ghost is None:
                continue
            row, d = [], 0.0
            while d <= path.length + 4.0:
                x, z, _yaw = path.at(d)
                row.append(ghost.project(x, z)[0])
                d += 4.0
            self.table[lane] = row
        self.phase = "idle"           # idle, toll, run
        self.lane = "a" if self.w.rng.random() < 0.5 else "b"
        self.toll_at = moment + 1e9
        self.t0 = 0.0
        self.bell_ok = moment
        self.caller: Optional[Tuple[int, str]] = None      # who struck for the next one
        self.count = 0
        self.ridden: Dict[int, int] = {}                  # pid -> the train that last took them
        self.met: Dict[str, bool] = {}                    # carts this train has dealt with
        self.hex: Dict[str, Dict[str, float]] = {}         # team -> until, back
        self.seen = {"trains": 0, "sheltered": 0, "hexed": 0, "rides": 0, "bells": 0, "held": 0}

    def on_live(self, moment):
        self.toll_at = moment + FIRST
        self.bell_ok = moment + 6.0

    # -------------------------------------------------------- the train
    def ghost_s(self, lane: str, d: float) -> float:
        """How far along its lane's ghost line the spot ``d`` down the lane is."""
        row = self.table.get(lane) or [0.0]
        i = max(0.0, d / 4.0)
        k = min(len(row) - 1, int(i))
        k1 = min(len(row) - 1, k + 1)
        return row[k] + (row[k1] - row[k]) * min(1.0, i - k)

    def head(self, moment: float) -> float:
        """How far its smokebox has come from its own end of the ghost line."""
        return (moment - self.t0) * SPEED if self.phase == "run" else -1e9

    def due(self, moment: float) -> float:
        """Seconds until the next one sets off (0 while one is running)."""
        if self.phase == "run":
            return 0.0
        return max(0.0, (self.t0 if self.phase == "toll" else self.toll_at + TOLL) - moment)

    def arrives(self, lane: str, s: float, moment: float) -> float:
        """Seconds until the train on ``lane`` reaches ``s`` on its ghost
        line; negative once it has, 1e9 if none is coming down it."""
        if self.phase == "idle" or lane != self.lane:
            return 1e9
        return self.t0 + (self.path[lane].length - s) / SPEED - moment

    def gone_by(self, lane: str, s: float, moment: float) -> bool:
        return -self.arrives(lane, s, moment) * SPEED > LENGTH + 4.0

    def over(self, lane: str, s: float, moment: float, ahead: float = 0.0) -> bool:
        """Is the train over the spot ``s`` along its ghost line right now?"""
        came = -self.arrives(lane, s, moment) * SPEED
        return -ahead <= came <= LENGTH

    # ------------------------------------------------------------- clock
    def tick(self, playing, dt, moment):
        if self.phase == "idle":
            if moment >= self.toll_at:
                self._toll(moment)
            return
        if self.phase == "toll":
            if moment >= self.t0:
                self.phase = "run"
                self.count += 1
                self.met = {}
                self.send({"t": "rrx", "k": "ghost", "on": "run", "lane": self.lane, "team": self.lane_team(self.lane),
                           "n": self.count})
                self.w._broadcast_state()
            else:
                self._gate_seen(moment)
                return
        self._gate_seen(moment)
        self._meet_cart(playing, moment)
        for player in playing:
            self._meet(player, moment)
        if self.head(moment) > self.path[self.lane].length + LENGTH + 8.0:
            self._gone(moment)

    def _toll(self, moment: float) -> None:
        self.phase = "toll"
        self.t0 = moment + TOLL
        team = self.lane_team(self.lane)
        self.send({"t": "rrx", "k": "ghost", "on": "toll", "lane": self.lane, "team": team, "in": TOLL})
        self.event("rr_ghost_toll", None, team)
        self.w._broadcast_state()

    def _gone(self, moment: float) -> None:
        self.phase = "idle"
        self.seen["trains"] += 1
        self.toll_at = moment + self.w.rng.uniform(*EVERY)
        self.lane = "b" if self.lane == "a" else "a"
        self.caller = None
        self.bell_ok = moment + 3.0
        self.send({"t": "rrx", "k": "ghost", "on": "gone", "lane": self.lane, "team": self.lane_team(self.lane)})
        self.w._broadcast_state()

    def _gate_seen(self, moment: float) -> None:
        cart = self.cart_on(self.lane)
        if cart is not None and cart.held == "shelter":
            self.seen["held"] += 1

    # ------------------------------------------------------------- carts
    def gate_of(self, lane: str, d: float, slack: float = 1.0) -> Optional[Dict[str, Any]]:
        """The lych-gate a cart ``d`` down ``lane`` is standing under."""
        for gate in self.gates.get(lane, []):
            if abs(d - gate["d"]) <= gate["half"] + slack:
                return gate
        return None

    def gate_ahead(self, lane: str, d: float) -> Optional[Dict[str, Any]]:
        """The first gate a cart ``d`` down the lane has not come out of."""
        for gate in self.gates.get(lane, []):
            if d <= self.gate_end(gate) + 0.05:
                return gate
        return None

    @staticmethod
    def gate_end(gate: Dict[str, Any]) -> float:
        return gate["d"] + gate["half"] - 1.0

    def _meet_cart(self, playing: List[Any], moment: float) -> None:
        cart = self.cart_on(self.lane)
        if cart is None or self.met.get(cart.team):
            return
        s = self.ghost_s(cart.lane, cart.d)
        if not self.over(cart.lane, s, moment):
            return
        gx, gz, _yaw = self.path[cart.lane].at(s)
        x, _y, z = cart.pos()
        if math.hypot(gx - x, gz - z) > CART_R:
            # under a gate, or as good as: it goes by, and pulls the air along
            self.met[cart.team] = True
            self.seen["sheltered"] += 1
            cart.stoke_until = max(cart.stoke_until, moment + LENGTH / SPEED + WAKE)
            for p in playing:
                if p.pid in cart.pushers:
                    self.score(p, 6)
            self.send({"t": "rrx", "k": "ghost", "on": "past", "lane": cart.lane, "team": cart.team})
            return
        self.met[cart.team] = True
        self.seen["hexed"] += 1
        self.hex[cart.team] = {"until": moment + FROZEN, "back": max(0.0, cart.d - THROW)}
        self.send({"t": "rrx", "k": "ghost", "on": "hit", "lane": cart.lane, "team": cart.team, "for": FROZEN})
        ringer = None
        if self.caller is not None and self.caller[1] != cart.team:
            ringer = self.w.players.get(self.caller[0])
            if ringer is not None and ringer.team == self.caller[1]:
                self.score(ringer, 15, "seances", "rr_seances")
            else:
                ringer = None
        self.event("rr_ghost_hit", ringer, cart.team)
        self.w._broadcast_state()

    def hexed(self, team: str, moment: float) -> float:
        """How much longer a company's cart stands frozen."""
        row = self.hex.get(team)
        return max(0.0, row["until"] - moment) if row else 0.0

    def limit(self, cart, moment):
        if self.hexed(cart.team, moment) > 0.0:
            return (cart.d, "hexed")
        if self.phase == "idle" or cart.lane != self.lane:
            return None
        gate = self.gate_ahead(cart.lane, cart.d)
        if gate is None or self.gone_by(cart.lane, self.ghost_s(cart.lane, gate["d"]), moment):
            return None
        return (self.gate_end(gate), "shelter")

    def drive(self, cart, pushers, contested, braked, dt, moment):
        if self.hexed(cart.team, moment) <= 0.0:
            return None
        return -THROW_SPEED if cart.d > self.hex[cart.team]["back"] else 0.0

    def floor(self, cart):
        row = self.hex.get(cart.team)
        return row["back"] if row else 0.0

    # ------------------------------------------------------------ people
    def _meet(self, player, moment: float) -> None:
        """Somebody on the rails: it takes them along."""
        if not self.stops or self.ridden.get(player.pid) == self.count:
            return
        path = self.path[self.lane]
        x, y, z = player.pos
        s, off = path.project(x, z)
        if off > BODY_R or abs(y - path.height(s)) > BODY_DY or not self.over(self.lane, s, moment, 1.0):
            return
        self.ridden[player.pid] = self.count
        self.seen["rides"] += 1
        stop = self.stops[(player.pid * 5 + self.count) % len(self.stops)]
        self._put(player, [stop[0] + (player.pid % 5) - 2.0, stop[1] + 0.4, stop[2]], moment)
        self.score(player, 0, "rides", "rr_ghost_rides")
        self.send({"t": "rrx", "k": "ghost", "on": "ride", "pid": player.pid, "from": [round(x, 1), round(y, 1), round(z, 1)],
                   "by": player.username})
        self.event("rr_ghost_ride", player, player.team)

    def _put(self, player, pos: Sequence[float], moment: float) -> None:
        player.pos = [float(pos[0]), float(pos[1]), float(pos[2])]
        player.vel = [0.0, 0.0, 0.0]
        player.extra["launch_until"] = moment + 1.5
        player.extra.pop("rr_job", None)
        brain = player.brain
        if brain is not None:
            brain.waypoints = []
            brain.airborne = False
            brain.vy = 0.0
            brain.ground = list(player.pos)
        else:
            self.w.correct(player)

    # --------------------------------------------------------- holding E
    def ringable(self, team: str, moment: float) -> bool:
        """May this company turn the next one onto the other line now?"""
        return self.phase == "idle" and moment >= self.bell_ok and self.lane == self.w.lane_for(team) and \
            self.toll_at - moment > BELL_SHUT

    def what_here(self, player, moment):
        if self.bell is None or player.extra.get("coal") or not self.near(player, self.bell, BELL_R, 5.0):
            return None
        return ("seance", 0, BELL_HOLD) if self.ringable(player.team, moment) else None

    def do(self, player, kind, key, moment):
        if kind != "seance":
            return False
        if not self.ringable(player.team, moment):
            return True
        rival = self.w.rival(player.team)
        self.lane = self.w.lane_for(rival)
        self.caller = (player.pid, player.team)
        self.bell_ok = moment + BELL_REST
        self.seen["bells"] += 1
        self.score(player, 6, "called")
        self.send({"t": "rrx", "k": "ghost", "on": "bell", "lane": self.lane, "team": rival, "by": player.username})
        self.event("rr_ghost_called", player, rival)
        self.w._broadcast_state()
        return True

    # ------------------------------------------------------------- state
    def state(self, moment):
        out: Dict[str, Any] = {"phase": self.phase, "lane": self.lane, "n": self.count, "speed": SPEED, "len": LENGTH}
        if self.phase == "run":
            out["head"] = round(self.head(moment), 1)
        else:
            out["due"] = round(self.due(moment), 1)
        out["bell"] = round(max(0.0, self.bell_ok - moment), 1)
        frozen = {team: round(self.hexed(team, moment), 1) for team in self.hex if self.hexed(team, moment) > 0.0}
        if frozen:
            out["hex"] = frozen
        return {"ghost": out}

    def context(self):
        moment = now()
        company = self.w.team_name(self.lane_team(self.lane))
        if self.phase == "run":
            return ["The ghost train is running down %s's line right now: whatever is on the rails there and not under a "
                    "lych-gate goes with it." % company]
        lines = ["The next ghost train comes down %s's line in about %d seconds." % (company, int(self.due(moment)))]
        for team, cart in self.w.carts.items():
            gate = self.gate_of(cart.lane, cart.d)
            if gate is not None:
                lines.append("%s's cart is safe under %s." % (self.w.team_name(team), gate["name"]))
        return lines

    # -------------------------------------------------------------- bots
    def _danger(self, player, moment: float) -> Optional[Tuple[float, float]]:
        """(where along the ghost line, seconds until it is here) for
        somebody standing in its way."""
        if self.phase == "idle":
            return None
        path = self.path[self.lane]
        x, y, z = player.pos
        s, off = path.project(x, z)
        if off > BODY_R + 2.2 or abs(y - path.height(s)) > BODY_DY:
            return None
        eta = self.arrives(self.lane, s, moment)
        if -(LENGTH + 6.0) / SPEED < eta < STEP_OFF:
            return s, eta
        return None

    def _dreamer(self, player) -> bool:
        """One bot in five does not look up in time, a different one each
        train: somebody has to buy a ticket."""
        return (player.pid * 7919 + (self.count + (1 if self.phase == "toll" else 0)) * 5557) % 100 < 20

    def urgent(self, brain):
        return self._danger(brain.p, now()) is not None and not self._dreamer(brain.p)

    def flee(self, brain):
        p = brain.p
        danger = self._danger(p, now())
        if danger is None or self._dreamer(p):
            return None
        s, _eta = danger
        path = self.path[self.lane]
        x, z, yaw = path.at(s)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        side = 1.0 if (p.pos[0] - x) * rx + (p.pos[2] - z) * rz >= 0.0 else -1.0
        out = BODY_R + 3.0
        self.w.doing(brain, "getting off the rails -- the 3:33")
        return [x + rx * side * out, p.pos[1], z + rz * side * out]

    def _reachable(self, cart, gate, moment: float) -> bool:
        """Will a crew have the cart in this gate before the train is there?"""
        to_go = gate["d"] - gate["half"] + 2.0 - cart.d
        if to_go <= 0.0:
            return True
        time = self.due(moment) + (self.path[cart.lane].length - self.ghost_s(cart.lane, gate["d"])) / SPEED
        return to_go / CREW_PACE < time - 1.0

    def _should_wait(self, team: str, moment: float) -> Optional[Dict[str, Any]]:
        """The gate a company's crew does well to keep its cart in until the
        next train has gone by, if there is one."""
        cart = self.w.carts.get(team)
        if cart is None or self.phase != "idle" or cart.lane != self.lane or self.toll_at - moment > WAIT_FROM:
            return None
        gate = self.gate_of(cart.lane, cart.d, 0.0)
        if gate is None or cart.d < gate["d"] - 4.0:
            return None
        for other in self.gates.get(cart.lane, []):
            if other["d"] > gate["d"]:
                return None if self._reachable(cart, other, moment) else gate
        # the last of them: is there time to get to the terminus?
        left = cart.path.length - cart.d
        return None if left / CREW_PACE < self.due(moment) + 1.0 else gate

    def _worth_ringing(self, team: str, moment: float) -> bool:
        if not self.ringable(team, moment):
            return False
        return self.toll_at - moment > 5.0

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        if self.bell is not None and self._worth_ringing(p.team, moment) and flat(self.bell, p.pos) < 210.0 and \
                flat(self.bell, p.pos) / 17.0 < self.toll_at - moment - 3.0:
            keen = {"raider": 0.30, "flex": 0.55}.get(brain.role, 0.06)
            if self.w._nearest_of_team(p.team, self.bell) is p:
                keen += 0.35
            if rng.random() < keen * (0.35 + self.w.pct("twist") * 0.65):
                return {"k": "seance", "at": [self.bell[0], self.bell[1], self.bell[2]], "r": BELL_R - 2.5, "key": "seance",
                        "say": "going to strike the seance bell", "for": 26.0}
        gate = self._should_wait(p.team, moment)
        if gate is not None and brain.role in ("pusher", "flex") and flat(own.pos(), p.pos) < 60.0:
            # stand off it, out of pushing reach, on the way it came
            x, z, yaw = own.path.at(max(0.0, own.d - 13.0 - (p.pid % 3) * 1.6))
            side = 1.0 if p.pid % 2 else -1.0
            off = 5.4 + (p.pid % 4) * 0.8
            return {"k": "wait", "team": p.team, "at": [x + math.cos(yaw) * side * off, own.path.height(own.d), z - math.sin(yaw) * side * off],
                    "r": 2.4, "hold": False, "key": "gate%d" % int(gate["d"]),
                    "say": "keeping the cart under %s till the 3:33 has gone by" % gate["name"], "for": 18.0}
        return None

    def job_valid(self, job, team):
        if job["k"] == "seance":
            return self._worth_ringing(team, now())
        if job["k"] == "wait":
            return self._should_wait(team, now()) is not None
        return None

    # ------------------------------------------------------------- tests
    def observe(self):
        out = dict(self.seen)
        out["phase"] = self.phase
        return out

    def selftest(self, observations):
        best = {key: max([o.get(key, 0) for o in observations] or [0])
                for key in ("trains", "sheltered", "hexed", "rides", "bells", "held")}
        return [("the 3:33 runs, minute after minute", best["trains"] >= 2, best["trains"]),
                ("it finds a cart: under a gate, or not", best["sheltered"] + best["hexed"] > 0, best),
                ("a bot strikes the seance bell", best["bells"] > 0, best["bells"])]
