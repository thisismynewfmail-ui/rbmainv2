"""The Attic Layout's twist: Biscuit (app/game/maps/events/rail_rivals/attic.py).

She is an ordinary cat and everybody else is the size of a matchstick.  She
strolls the aisles either side of the layout and the beam over it, and every
so often she remembers that the rails are warm: she picks one of the warm
patches on ahead of one of the carts, comes and curls up on it, and that cart
stops at her nose until she has finished.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ...rail_twists import Act, Stop, Twist, flat, now, register

STROLL = 17.0                   # units a second: about the house; on her way to bed; after a red dot
TROT = 34.0
DASH = 66.0
LEAP_CROUCH = 0.45              # what a leap takes: the crouch, then so long and a bit for the distance
LEAP_BASE = 0.35
LEAP_SPEED = 115.0
FIRST = (15.0, 22.0)            # the first nap, into the race; then between one and the next
EVERY = (20.0, 30.0)
NAP_SECONDS = 22.0
NAP_STOP = 26.0                 # how far short of the middle of her a cart stops
NAP_AHEAD = (22.0, 240.0)       # how far ahead of a cart a patch is worth lying on
NAP_COLD = 75.0                 # a patch she has slept on is no use to her for this long
UP_SECONDS = 1.3                # getting up: the rail is hers until she has
TIN_R = 4.8
TIN_HOLD = 2.6
TIN_STROKED = 4.4               # ... and while somebody has just been stroking her
STROKE_R = 27.0
STROKE_HOLD = 2.2
STROKE_MORE = 5.0               # what a stroke is worth, and the most they add up to
STROKE_MOST = 15.0
PEN_R = 5.4
PEN_HOLD = 1.8
PEN_REST = 21.0                 # a pen's battery (they share it, being Gran's)
TAIL_EVERY = (6.0, 9.5)         # asleep, how often her tail goes
TAIL_WARN = 0.9
TAIL_R = (14.0, 28.0)
TAIL_ARC = 1.0                  # radians either side of where it points
BODY = (24.0, 8.0)              # half her length and half her width, on her feet
YARN_SPEED = 46.0
YARN_SECONDS = 4.2
YARN_R = 6.5
SHOVE = 30.0


def _leg_seconds(a: Sequence[float], b: Sequence[float], leap: int, speed: float) -> float:
    d = math.dist(a[:3], b[:3])
    return LEAP_CROUCH + LEAP_BASE + d / LEAP_SPEED if leap else max(0.05, d / speed)


@register
class Cat(Twist):
    """The Attic Layout: Biscuit the cat (``extra["cat"]``: per lane her
    ``naps`` -- each ``d`` along the line, its place ``p``, the ``way`` she
    takes to it from her aisle and the treats ``tin`` beside it -- the
    ``aisles`` and the ``beam`` she walks, the laser ``pens``).

    While she is asleep on a line its cart is stopped short of her.  Its own
    company calls her off: hold E at the treats tin beside her.  The other
    lot can stroke her (hold E anywhere near) and she stays a bit longer.
    And anybody can hold E at a laser pen: a red dot goes dancing off down
    the other company's line, the cat after it at a run, and wherever it
    stops she thinks she may as well lie down.  A patch she has slept on is
    cold for a while, so no cart is stopped twice in the same place.

    She does nobody any harm, but she does not look where she is putting her
    feet: anybody in front of her is bowled over, her tail sweeps people off
    the line while she dreams, and she bats a ball of wool down the aisles."""

    kind = "cat"
    welcome = ("Biscuit the cat likes to sleep on the warm rails, and no cart will run her over. When she is on YOUR "
               "line, hold E at the treats tin beside her to call her off -- or hold E at a laser pen and lead her "
               "onto THEIRS.")
    jobs = ("treats", "dots", "strokes")
    award = ("treats", "Cat Whisperer", "called Biscuit off the line %d times")
    job_lines = {"treat": ["on the treats tin", "psst psst psst", "calling the cat", "shaking the tin"],
                 "pen": ["red dot time", "on the laser pen", "cat incoming lol", "sending biscuit"],
                 "stroke": ["keeping the cat there", "stroking biscuit", "who's a good cat"]}

    # ------------------------------------------------------------ round
    def setup(self, area, extra, points, moment):
        spec = extra.get("cat") or {}
        self.naps: Dict[str, List[Dict[str, Any]]] = {}
        for lane, rows in (spec.get("naps") or {}).items():
            self.naps[lane] = [{"d": float(r["d"]), "p": list(r["p"]), "yaw": float(r.get("yaw", 0.0)), "tin": list(r["tin"]),
                                "side": int(r["side"]), "way": [list(p) for p in r["way"]], "cold": 0.0, "i": i, "lane": lane}
                               for i, r in enumerate(rows)]
        self.aisles = [[list(p) for p in row] for row in spec.get("aisles") or []]
        self.beam = [list(p) for p in spec.get("beam") or []]
        self.pens = [list(p) for p in spec.get("pens") or []]
        self.yarn = [list(p) for p in spec.get("yarn") or []]
        self.ready = bool(self.naps and len(self.aisles) == 2 and len(self.beam) == 2)
        self.w.set_dynamic_group("nap", False)
        # where she is: on the beam to begin with, over everybody's heads
        self.phase = "sit"
        self.spot: Optional[Dict[str, Any]] = None        # the patch she is on, or on her way to
        self.why = ""
        self.legs: List[List[float]] = [self._beam_point(0.35) + [0]] if self.ready else [[0.0, 0.0, 0.0, 0]]
        self.times: List[float] = []
        self.speed = STROLL
        self.t0 = moment
        self.until = moment + 1e9
        self.next_nap = moment + 1e9
        self.where: Tuple[str, float] = ("beam", 0.35)
        self.side = -1                                    # the aisle she is on, or was last
        self.dot_by: Optional[Tuple[int, str]] = None
        self.pen_ok = moment
        self.stroked = 0.0
        self.stroke_until = 0.0
        self.strokers: Dict[int, float] = {}
        self.tail_at = 0.0
        self.tail_dir = 0.0
        self.tail_done = True
        self.ball: Optional[Dict[str, float]] = None
        self.ball_ok = 0.0
        self.shoved: Dict[int, float] = {}
        self.pushes: Dict[int, List[float]] = {}          # bots being bowled along: vx, vz, until
        self.naps_had = self.called = self.dots = self.strokes = 0
        self.held_seen = self.shoves = self.beaten = 0

    def on_live(self, moment):
        self.next_nap = moment + self.w.rng.uniform(*FIRST)
        self.pen_ok = moment + 10.0
        self._stroll(moment)

    # ------------------------------------------------------------ her ways
    def _beam_point(self, f: float) -> List[float]:
        a, b = self.beam
        return [a[i] + (b[i] - a[i]) * f for i in range(3)]

    def _aisle_point(self, side: int, x: float) -> List[float]:
        a, b = self.aisles[0 if side < 0 else 1]
        return [max(a[0], min(b[0], x)), a[1], a[2]]

    def pos(self, moment: float) -> Tuple[float, float, float, float]:
        """Where she is, and which way she faces."""
        if len(self.legs) < 2:
            p = self.legs[0]
            return p[0], p[1], p[2], 0.0
        t = moment - self.t0
        for a, b, took in zip(self.legs, self.legs[1:], self.times):
            if t <= took:
                f = max(0.0, t) / took
                if b[3]:
                    f = max(0.0, t - LEAP_CROUCH) / (took - LEAP_CROUCH)
                y = a[1] + (b[1] - a[1]) * f
                if b[3]:
                    y += 4.0 * (6.0 + 0.12 * math.dist(a[:3], b[:3])) * f * (1.0 - f)
                return (a[0] + (b[0] - a[0]) * f, y, a[2] + (b[2] - a[2]) * f, math.atan2(b[0] - a[0], b[2] - a[2]))
            t -= took
        a, b = self.legs[-2], self.legs[-1]
        return b[0], b[1], b[2], math.atan2(b[0] - a[0], b[2] - a[2])

    def _walk(self, legs: List[List[float]], speed: float, phase: str, moment: float) -> None:
        self.legs = legs
        self.speed = speed
        self.times = [_leg_seconds(a, b, int(b[3]), speed) for a, b in zip(legs, legs[1:])]
        self.t0 = moment
        self.phase = phase
        self.until = moment + sum(self.times)

    def _start(self, moment: float) -> List[List[float]]:
        """The legs that take her from where she is to the floor of an aisle
        (``self.side`` is the one she comes down in)."""
        x, y, z, _yaw = self.pos(moment)
        here = [x, y, z, 0]
        if self.where[0] == "patch" and self.spot is not None:
            # back the way she came: a leap up is a leap down again
            way = self.spot["way"]
            back = [[p[0], p[1], p[2], way[i + 1][3]] for i, p in enumerate(way[:-1])][::-1]
            self.side = self.spot["side"]
            return [here] + back
        up = y - self.aisles[0][0][1]
        if up > 60.0:                                     # on the beam (or as good as)
            end = self.beam[0 if self.side < 0 else 1]
            down = self._aisle_point(self.side, end[0])
            return [here, end + [0], [down[0], down[1], down[2], 1]]
        if self.where[0] == "road" or up > 5.0:           # on her way somewhere: down off whatever it is
            down = self._aisle_point(self.side, x)
            return [here, [down[0], down[1], down[2], 1 if up > 5.0 else 0]]
        return [here]

    def _across(self, legs: List[List[float]], side: int) -> List[List[float]]:
        """... and on over the beam if it is the other aisle she wants."""
        if side == self.side:
            return legs
        up, over = (0, 1) if self.side < 0 else (1, 0)
        foot = self._aisle_point(self.side, self.beam[up][0])
        land = self._aisle_point(side, self.beam[over][0])
        self.side = side
        return legs + [foot + [0], self.beam[up] + [1], self.beam[over] + [0], land + [1]]

    def _stroll(self, moment: float) -> None:
        """Somewhere else, for no reason."""
        rng = self.w.rng
        legs = self._start(moment)
        self.spot, self.why = None, ""
        if rng.random() < 0.3 and self.where[0] != "beam":
            # up onto the beam, to look down on everybody
            up = 0 if self.side < 0 else 1
            foot = self._aisle_point(self.side, self.beam[up][0])
            f = rng.uniform(0.25, 0.75)
            legs += [foot + [0], self.beam[up] + [1], self._beam_point(f) + [0]]
            self.where = ("beam", f)
        else:
            if rng.random() < 0.35:
                legs = self._across(legs, -self.side)
            a, b = self.aisles[0 if self.side < 0 else 1]
            legs.append(self._aisle_point(self.side, rng.uniform(a[0], b[0])) + [0])
            self.where = ("aisle", legs[-1][0])
        self._walk(legs, STROLL, "stroll", moment)
        self._say()

    def _go(self, spot: Dict[str, Any], why: str, moment: float) -> None:
        """To a warm patch: to bed, or after the dot."""
        if self.where[0] == "beam" and self.pos(moment)[1] > self.aisles[0][0][1] + 60.0:
            self.side = spot["side"]                      # (straight down on the right side)
        legs = self._start(moment)
        legs = self._across(legs, spot["side"])
        # (straight on along the aisle rather than back to its end first)
        legs += [list(p) for p in spot["way"]]
        self.spot, self.why, self.where = spot, why, ("road", 0.0)
        self._walk(legs, DASH if why == "dot" else TROT, "go", moment)
        self._say()

    def _say(self) -> None:
        self.w._broadcast_state()

    # ------------------------------------------------------------ naps
    def _patches(self, lane: str, moment: float, close: float = NAP_AHEAD[0]) -> List[Dict[str, Any]]:
        """The warm patches on ahead of a lane's cart she could lie on."""
        cart = self.cart_on(lane)
        if cart is None:
            return []
        return [s for s in self.naps.get(lane, []) if moment >= s["cold"] and
                close <= s["d"] - NAP_STOP - cart.d <= NAP_AHEAD[1]]

    def _choose(self, moment: float) -> Optional[Dict[str, Any]]:
        rng = self.w.rng
        choice: List[Tuple[float, Dict[str, Any]]] = []
        lead = {lane: (self.cart_on(lane).fraction if self.cart_on(lane) is not None else 0.0) for lane in self.naps}
        best = max(lead.values()) if lead else 0.0
        for lane in self.naps:
            rows = self._patches(lane, moment)
            if rows:
                weight = 1.7 if lead[lane] >= best - 0.01 else 1.0
                if self.spot_last == lane:
                    weight *= 0.55
                choice.append((weight, rows[0]))
        roll = rng.random() * sum(w for w, _ in choice)
        for w, spot in choice:
            roll -= w
            if roll <= 0:
                return spot
        return choice[-1][1] if choice else None

    spot_last = ""

    def _lie_down(self, moment: float) -> None:
        spot = self.spot
        cart = self.cart_on(spot["lane"])
        team = self.lane_team(spot["lane"])
        if cart is None or cart.d > spot["d"] - NAP_STOP + 0.2:
            # it got there first: she watches it by, and thinks of somewhere else
            self.beaten += 1
            if cart is not None and cart.d < spot["d"] + 60.0:
                for p in self.w.playing():
                    if p.pid in cart.pushers:
                        self.score(p, 6)
                self.event("rr_cat_beaten", None, team, what=self.w._place(spot["p"]))
                self.send({"t": "rrx", "k": "cat", "s": "beaten", "lane": spot["lane"], "team": team})
            self.where = ("patch", 0.0)
            self.phase = "sit"
            self.until = moment + 3.0
            self.next_nap = moment + self.w.rng.uniform(*EVERY) * 0.6
            self._say()
            return
        self.naps_had += 1
        self.spot_last = spot["lane"]
        self.phase = "nap"
        self.where = ("patch", 0.0)
        self.until = moment + NAP_SECONDS
        self.stroked = 0.0
        self.stroke_until = 0.0
        self.strokers = {}
        self.tail_at = moment + self.w.rng.uniform(*TAIL_EVERY)
        self.tail_done = True
        spot["cold"] = moment + 1e9
        key = "nap_%s%d" % (spot["lane"], spot["i"])
        self._lift(key)
        self.w.set_dynamic(key, True)
        by = self.w.players.get(self.dot_by[0]) if self.dot_by is not None else None
        if by is not None and self.dot_by[1] != team:
            self.dots += 1
            self.score(by, 12, "dots", "rr_attic_dots")
        self.dot_by = None
        self.send({"t": "rrx", "k": "cat", "s": "nap", "lane": spot["lane"], "i": spot["i"], "team": team,
                   "by": by.username if by is not None else ""})
        self.event("rr_cat_nap", None, team, what=self.w._place(spot["p"]) or "the line")
        self._say()

    def _lift(self, key: str) -> None:
        """Whoever she lies down under goes up with her: they are on her back."""
        boxes = ((self.w.area.get("dynamic") or {}).get(key) or {}).get("boxes") or []
        for p in self.w.playing():
            x, y, z = p.pos
            top = max([hi[1] for lo, hi in boxes if lo[0] < x + 1.5 and hi[0] > x - 1.5 and lo[2] < z + 1.0 and hi[2] > z - 1.0
                       and lo[1] < y + 5.0] or [-1e9])
            if y < top < y + 14.0:
                p.pos[1] = top + 0.02
                if p.brain is None:
                    self.w.correct(p)

    def _get_up(self, moment: float, why: str) -> None:
        """Up, a stretch, and off."""
        if self.spot is not None:
            self.spot["cold"] = moment + NAP_COLD
            self.w.set_dynamic("nap_%s%d" % (self.spot["lane"], self.spot["i"]), False)
        self.phase = "up"
        self.why = why
        self.until = moment + UP_SECONDS
        self.next_nap = moment + self.w.rng.uniform(*EVERY)
        self._say()

    # ------------------------------------------------------------ the tick
    def tick(self, playing, dt, moment):
        if not self.ready:
            return
        if self.phase == "nap":
            cart = self.cart_on(self.spot["lane"])
            if cart is not None and cart.held == "cat":
                self.held_seen += 1
            self._tail(playing, moment)
            if moment >= self.until:
                self._get_up(moment, "woke")
        elif self.phase == "up":
            if moment >= self.until:
                self._stroll(moment)
        elif self.phase == "go":
            if moment >= self.until:
                self._lie_down(moment)
        elif self.phase == "sit":
            if moment >= self.until:
                self._stroll(moment)
        elif self.phase == "stroll" and moment >= self.until:
            if self.where[0] == "aisle" and moment >= self.ball_ok:
                self._bat(moment)
            self.phase = "sit"
            self.until = moment + self.w.rng.uniform(2.5, 5.0)
            self._say()
        if self.phase in ("stroll", "sit") and moment >= self.next_nap:
            spot = self._choose(moment)
            if spot is not None:
                self._go(spot, "nap", moment)
            else:
                self.next_nap = moment + 6.0
        if self.phase in ("stroll", "go"):
            self._bowl(playing, moment)
        self._roll(playing, moment)
        self._shove_bots(dt, moment)

    # ------------------------------------------------- people in her way
    def _knock(self, player, dx: float, dz: float, up: float, speed: float, moment: float) -> None:
        """Bowl somebody over: a person's browser does the flying, a bot is
        moved along here, against the same walls."""
        if moment < self.shoved.get(player.pid, 0.0):
            return
        self.shoved[player.pid] = moment + 1.2
        self.shoves += 1
        n = math.hypot(dx, dz) or 1.0
        vx, vz = dx / n * speed, dz / n * speed
        if player.brain is None:
            player.send({"t": "knock", "v": [round(vx, 2), round(up, 2), round(vz, 2)]})
            return
        self.pushes[player.pid] = [vx, vz, moment + 0.4]
        player.brain.airborne = True
        player.brain.vy = max(player.brain.vy, up)

    def _shove_bots(self, dt: float, moment: float) -> None:
        if not self.pushes:
            return
        from ....bots import body
        for pid, (vx, vz, until) in list(self.pushes.items()):
            p = self.w.players.get(pid)
            if p is None or not p.alive or moment > until:
                del self.pushes[pid]
                continue
            vel = [vx, 0.0, vz]
            body.move(body.nearby(self.w, p.pos, vel, dt), p.pos, vel, dt)

    def _bowl(self, playing, moment: float) -> None:
        x, y, z, yaw = self.pos(moment)
        fx, fz = math.sin(yaw), math.cos(yaw)
        for p in playing:
            dx, dz = p.pos[0] - x, p.pos[2] - z
            along, off = dx * fx + dz * fz, dx * fz - dz * fx
            if abs(along) > BODY[0] or abs(off) > BODY[1] or not -4.0 < p.pos[1] - y < 16.0:
                continue
            s = 1.0 if off >= 0 else -1.0
            self._knock(p, fz * s + fx * 0.5, -fx * s + fz * 0.5, 15.0, SHOVE, moment)

    def _tail(self, playing, moment: float) -> None:
        """Dreaming: her tail lifts, and then it goes."""
        if moment < self.tail_at:
            return
        p0 = self.spot["p"]
        if self.tail_done:
            # out past the far side of her from the cart, one way or the other
            self.tail_done = False
            self.tail_dir = self.spot["yaw"] + self.w.rng.uniform(-1.3, 1.3)
            self.send({"t": "rrx", "k": "cat", "s": "tail", "dir": round(self.tail_dir, 3), "in": TAIL_WARN})
            self.tail_at = moment + TAIL_WARN
            return
        self.tail_done = True
        self.tail_at = moment + self.w.rng.uniform(*TAIL_EVERY)
        for p in playing:
            dx, dz = p.pos[0] - p0[0], p.pos[2] - p0[2]
            r = math.hypot(dx, dz)
            if not TAIL_R[0] <= r <= TAIL_R[1] or not -4.0 < p.pos[1] - p0[1] < 9.0:
                continue
            turn = (math.atan2(dx, dz) - self.tail_dir + math.pi) % (2.0 * math.pi) - math.pi
            if abs(turn) <= TAIL_ARC:
                self._knock(p, dx, dz, 17.0, SHOVE, moment)

    def _bat(self, moment: float) -> None:
        """The ball of wool, down the aisle: whoever is in its way goes too."""
        x = self.where[1]
        a, b = self.aisles[0 if self.side < 0 else 1]
        go = 1.0 if x < (a[0] + b[0]) / 2.0 else -1.0
        self.ball = {"x": x, "z": self.yarn[0 if self.side < 0 else 1][2], "y": a[1], "go": go, "t0": moment + 0.6, "side": self.side}
        self.ball_ok = moment + 24.0
        self.send({"t": "rrx", "k": "cat", "s": "yarn", "x": round(x, 1), "z": round(self.ball["z"], 1), "go": go, "in": 0.6,
                   "v": YARN_SPEED, "for": YARN_SECONDS})

    def _roll(self, playing, moment: float) -> None:
        ball = self.ball
        if ball is None or moment < ball["t0"]:
            return
        t = moment - ball["t0"]
        if t > YARN_SECONDS:
            self.ball = None
            return
        # it slows as it unwinds
        x = ball["x"] + ball["go"] * YARN_SPEED * (t - t * t / (2.6 * YARN_SECONDS))
        for p in playing:
            if abs(p.pos[0] - x) < YARN_R and abs(p.pos[2] - ball["z"]) < YARN_R and p.pos[1] < ball["y"] + 8.0:
                self._knock(p, ball["go"], (p.pos[2] - ball["z"]) * 0.06, 18.0, SHOVE + 6.0, moment)

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment) -> Optional[Stop]:
        if self.phase not in ("nap", "up") or self.spot is None or self.spot["lane"] != cart.lane:
            return None
        stop = self.spot["d"] - NAP_STOP
        return (stop, "cat") if cart.d <= stop + 0.05 else None

    # -------------------------------------------------------- holding E
    def target_for(self, team: str, moment: float) -> Optional[Dict[str, Any]]:
        """The patch a red dot of ``team``'s would stop on: the next one on
        ahead of the other cart, if there is one."""
        rows = self._patches(self.w.lane_for(self.w.rival(team)), moment, 8.0)
        return rows[0] if rows else None

    def can_dot(self, team: str, moment: float) -> bool:
        if moment < self.pen_ok or self.phase == "up" or (self.phase == "go" and self.why == "dot"):
            return False
        rival = self.w.lane_for(self.w.rival(team))
        if self.phase == "nap" and self.spot["lane"] == rival:
            return False                                 # she is on theirs already
        on_ours = self.phase in ("nap", "go") and self.spot is not None and self.spot["lane"] != rival
        return on_ours or self.target_for(team, moment) is not None

    def what_here(self, player, moment) -> Optional[Act]:
        if player.extra.get("coal") or self.carrying(player) or not self.ready:
            return None
        team = player.team
        if self.phase == "nap":
            spot = self.spot
            if self.lane_team(spot["lane"]) == team:
                if self.near(player, spot["tin"], TIN_R, 4.0):
                    return ("treat", "%s%d" % (spot["lane"], spot["i"]), TIN_STROKED if moment < self.stroke_until else TIN_HOLD)
            elif flat(player.pos, spot["p"]) <= STROKE_R and -6.0 < player.pos[1] - spot["p"][1] < 16.0 and self.stroked < STROKE_MOST:
                return ("stroke", "%s%d" % (spot["lane"], spot["i"]), STROKE_HOLD)
        for i, pen in enumerate(self.pens):
            if self.near(player, pen, PEN_R, 4.0):
                return ("pen", i, PEN_HOLD) if self.can_dot(team, moment) else None
        return None

    def do(self, player, kind, key, moment):
        if kind == "treat":
            if self.phase != "nap":
                return True
            self.called += 1
            self.score(player, 8, "treats", "rr_attic_treats")
            self.send({"t": "rrx", "k": "cat", "s": "treat", "lane": self.spot["lane"], "team": player.team, "by": player.username})
            self.event("rr_cat_treat", player, player.team)
            self._get_up(moment, "treat")
            return True
        if kind == "stroke":
            if self.phase != "nap" or self.stroked >= STROKE_MOST:
                return True
            self.strokes += 1
            self.stroked += STROKE_MORE
            self.until += STROKE_MORE
            self.stroke_until = moment + 6.0
            self.score(player, 4, "strokes")
            self.send({"t": "rrx", "k": "cat", "s": "stroke", "lane": self.spot["lane"], "by": player.username, "team": player.team})
            if player.pid not in self.strokers:
                self.strokers[player.pid] = moment
                self.event("rr_cat_stroke", player, self.lane_team(self.spot["lane"]))
            self._say()
            return True
        if kind == "pen":
            if not self.can_dot(player.team, moment):
                return True
            self.pen_ok = moment + PEN_REST
            victim = self.w.rival(player.team)
            spot = self.target_for(player.team, moment)
            if self.phase == "nap":
                self.spot["cold"] = moment + NAP_COLD
                self.w.set_dynamic("nap_%s%d" % (self.spot["lane"], self.spot["i"]), False)
            self.stat(player, "dots", 0)
            player.score += 4
            self.dot_by = (player.pid, player.team) if spot is not None else None
            self.next_nap = moment + self.w.rng.uniform(*EVERY) + 10.0
            if spot is not None:
                self._go(spot, "dot", moment)
                self.event("rr_cat_dot", player, victim, what=self.w._place(spot["p"]))
            else:
                self._stroll(moment)                     # nowhere of theirs left to lie: off she trots after it anyway
            self.send({"t": "rrx", "k": "cat", "s": "dot", "pen": key, "by": player.username, "team": player.team,
                       "lane": spot["lane"] if spot is not None else "", "p": spot["p"] if spot is not None else self.legs[-1][:3]})
            self._say()
            return True
        return False

    # ------------------------------------------------------------ state
    def state(self, moment):
        out: Dict[str, Any] = {"ph": self.phase, "t": round(moment - self.t0, 2), "v": self.speed,
                               "legs": [[round(p[0], 1), round(p[1], 1), round(p[2], 1), int(p[3])] for p in self.legs],
                               "pen": round(max(0.0, self.pen_ok - moment), 1), "why": self.why,
                               "warm": {lane: [1 if moment >= s["cold"] else 0 for s in rows] for lane, rows in self.naps.items()}}
        if self.spot is not None:
            out["lane"], out["i"] = self.spot["lane"], self.spot["i"]
        if self.phase in ("nap", "up"):
            out["left"] = round(max(0.0, self.until - moment), 1)
        if self.phase == "nap" and moment < self.stroke_until:
            out["purr"] = 1
        return {"cat": out}

    def context(self):
        if self.phase in ("nap", "up") and self.spot is not None:
            return ["Biscuit the enormous cat is asleep on %s's rails: their cart cannot pass her. Her company calls her off "
                    "with the treats tin beside her (hold E)." % self.w.team_name(self.lane_team(self.spot["lane"]))]
        if self.phase == "go" and self.spot is not None:
            return ["Biscuit the cat is on her way to lie down on %s's line%s." % (
                self.w.team_name(self.lane_team(self.spot["lane"])), ", after a red dot" if self.why == "dot" else "")]
        return ["Biscuit the cat is strolling about; a laser pen would send her onto the other company's line."]

    # ------------------------------------------------------------- bots
    def urgent(self, brain):
        if self.phase != "nap" or self.spot is None:
            return False
        team = brain.p.team
        return self.lane_team(self.spot["lane"]) == team and self.w._nearest_of_team(team, self.spot["tin"]) is brain.p

    def _on_it(self, team: str, key: str) -> int:
        return sum(1 for q in self.w.players.values()
                   if q.team == team and (q.extra.get("rr_job") or {}).get("key") == key)

    def bot_job(self, brain, own, rival, moment):
        if not self.ready:
            return None
        p = brain.p
        rng = brain.rng
        team = p.team
        twist = self.w.pct("twist")
        ours = self.phase == "nap" and self.spot["lane"] == own.lane
        theirs = self.phase == "nap" and self.spot["lane"] == rival.lane
        if ours:
            # she is on our line: the nearest shakes the tin, before the cart gets there if they can
            tin, key = self.spot["tin"], "tin%s%d" % (self.spot["lane"], self.spot["i"])
            gap = self.spot["d"] - NAP_STOP - own.d
            nearest = self.w._nearest_of_team(team, tin) is p
            if gap < 90.0 and self._on_it(team, key) < 2 and (nearest or rng.random() < 0.15 + twist * 0.35):
                return {"k": "treat", "at": [tin[0], tin[1], tin[2]], "r": TIN_R - 1.4, "key": key,
                        "say": "shaking the treats tin to call the cat off", "for": 25.0}
        raider = brain.role in ("raider", "flex")
        if theirs and raider and flat(self.spot["p"], p.pos) < 110.0 and self.stroked < STROKE_MOST and \
                self._on_it(team, "stroke") < 2 and rng.random() < 0.25 + twist * 0.45:
            # keep her there: from the side away from their cart
            path = self.w.lanes[rival.lane]
            x, z, yaw = path.at(self.spot["d"] + 24.5)
            side = 1.0 if (p.pos[0] - x) * math.cos(yaw) - (p.pos[2] - z) * math.sin(yaw) >= 0 else -1.0
            at = [x + math.cos(yaw) * side * 4.0, path.height(self.spot["d"] + 24.5), z - math.sin(yaw) * side * 4.0]
            return {"k": "stroke", "at": at, "r": 3.4, "key": "stroke", "say": "stroking the cat to keep her on their line", "for": 22.0}
        if self.can_dot(team, moment) and (raider or ours or rng.random() < 0.12):
            spot = self.target_for(team, moment)
            worth = ours or (spot is not None and spot["d"] - NAP_STOP - rival.d < 130.0)
            if worth and self._on_it(team, "pen") < 1 and rng.random() < 0.2 + twist * 0.5:
                pens = sorted(self.pens, key=lambda q: flat(q, p.pos))
                if pens and flat(pens[0], p.pos) < 150.0:
                    at = pens[0]
                    return {"k": "pen", "at": [at[0], at[1], at[2]], "r": PEN_R - 1.6, "key": "pen",
                            "say": "pointing the laser pen at their line for the cat", "for": 30.0}
        return None

    def job_valid(self, job, team):
        if job["k"] == "treat":
            return self.phase == "nap" and self.lane_team(self.spot["lane"]) == team and \
                job["key"] == "tin%s%d" % (self.spot["lane"], self.spot["i"])
        if job["k"] == "stroke":
            return self.phase == "nap" and self.lane_team(self.spot["lane"]) != team and self.stroked < STROKE_MOST
        if job["k"] == "pen":
            return self.can_dot(team, now())
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"naps": self.naps_had, "called": self.called, "dots": self.dots, "strokes": self.strokes, "held": self.held_seen,
                "shoves": self.shoves, "beaten": self.beaten, "phase": self.phase}

    def selftest(self, observations):
        def most(key: str) -> int:
            return max([o.get(key, 0) for o in observations] or [0])
        return [("the cat goes to sleep on somebody's line", most("naps") >= 1, most("naps")),
                ("a cart is stopped by the cat, or beats her to it", most("held") > 0 or most("beaten") > 0,
                 {"held": most("held"), "beaten": most("beaten")}),
                ("somebody calls her off with the tin or sends her off with a pen", most("called") + most("dots") > 0,
                 {"called": most("called"), "dots": most("dots"), "strokes": most("strokes"), "shoves": most("shoves")})]
