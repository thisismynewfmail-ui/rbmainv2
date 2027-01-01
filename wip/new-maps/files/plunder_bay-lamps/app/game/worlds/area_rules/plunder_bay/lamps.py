"""The merchantman: Hundred Lamps Key's twist (``extra["twist"] =
"merchantman"``).

The bells ring and the Prudence is sighted to the south, low in the water,
steering by the lights.  For half a minute nine of the key's lamps -- the
Great Lamps, the ``lamp`` marks -- are in play: stand at one and hold E and
it burns in your crew's colour; stand at one of theirs and hold E and it is
yours.  Then she makes up her mind.  She comes in on the side of whichever
crew has the most of them burning, strikes the reef off that half of the
beach, and her cargo is all over the sand -- for anybody, but it is their
beach.  If the lamps are even she sails safely by, and dips her ensign.

She lies on the reef for a while as a hulk (the switchable solids
``extra["hulks"]``, west and east) and gives up a little more with every
wave, and then the sea has her off.

She is steered by the clock, so nothing of her course is sent: the clients
are told when she is sighted, where she is going, and when she is off again
(``tw_ship``), and which lamp burns in whose colour (``tw_lamp``); the
state rides the snapshots as well, for whoever joins in the middle of it.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence

from .... import instance as engine
from ...plunder_twists import Twist, flat, r2, register

LIT_IN = 1.2                  # seconds of holding E at a Great Lamp to light it
REACH = 4.6                   # ... from no further than this
RISE = 3.2
STEER = 7.0                   # from making up her mind to the reef
WRECKED = 24.0                # how long she lies there
WAVES = (5.0, 10.0, 15.0)     # when she gives up some more, after she struck
CARGO = ("chest", "bar", "gem", "bar", "pouch", "bar", "pouch", "gem")
SPILL = (("bar", "pouch"), ("bar", "gem"), ("bar", "pouch"))
HULL_HALF = 6.0               # what she runs over, coming in
HULL_DMG = 30.0
CREWS = ("red", "blue")
SIDE = {"red": -1, "blue": 1}


def _merchantman_ok(c: Dict[str, int]) -> bool:
    return c.get("hl_sighted", 0) >= 1 and c.get("hl_lit", 0) >= 3 and \
        c.get("hl_wrecks", 0) + c.get("hl_passed", 0) >= 1


@register
class Merchantman(Twist):
    kind = "merchantman"
    title = "the merchantman"
    tests = (("the Prudence is sighted, the Great Lamps are fought over and she is wrecked (or sails by)", _merchantman_ok,
              lambda c: "%d times sighted, %d lamps lit (%d of them taken over), %d wrecks, %d times safely by, %d pieces "
                        "of cargo, %d run down" % (c.get("hl_sighted", 0), c.get("hl_lit", 0), c.get("hl_stolen", 0),
                                                   c.get("hl_wrecks", 0), c.get("hl_passed", 0), c.get("hl_cargo", 0),
                                                   c.get("hl_hit", 0))),)

    def setup(self, area, extra, points) -> None:
        super().setup(area, extra, points)
        marks = sorted(points.get("lamp") or [], key=lambda m: m["i"])
        self.spots = [list(m["p"]) for m in marks]
        self.names = [str(m.get("name") or "a lamp") for m in marks]
        self.beach: Dict[int, List[List[float]]] = {-1: [], 1: []}
        for m in points.get("cargo") or []:
            self.beach[int(m["side"])].append(list(m["p"]))
        self.wreck = {int(m["side"]): list(m["p"]) for m in points.get("wreck") or []}
        self.hulks = {int(k): v for k, v in (extra.get("hulks") or {}).items()}
        self.seen_for = float(extra.get("lamps_for", 30.0))
        self.phase = ""               # "" | sighted | lamps | steer | hulk | pass
        self.t0 = 0.0                 # when this phase of it began
        self.lamps = [""] * len(self.spots)
        self.by = [0] * len(self.spots)
        self.side = 0
        self.spilt = 0
        self.sail = 0                 # which time round this is
        self.run_over: set = set()

    def over(self) -> None:
        """The haul is over: whatever she was doing, she is gone."""
        self._clear_wreck()
        if self.phase:
            self._go("", engine.now())

    # ------------------------------------------------------------- her course
    def _go(self, phase: str, moment: float, **data: Any) -> None:
        self.phase = phase
        self.t0 = moment
        self.say("ship", s=phase, side=self.side, n=list(self.tally()), **data)
        self.w._broadcast_state()

    def tally(self) -> List[int]:
        return [self.lamps.count("red"), self.lamps.count("blue")]

    def on(self, moment: float) -> None:
        if self.phase != "sighted":
            self.sail += 1
        self._clear_wreck()
        self.lamps = [""] * len(self.spots)
        self.by = [0] * len(self.spots)
        self.side = 0
        self._go("lamps", moment, t=self.seen_for)

    def tick(self, dt: float, moment: float) -> None:
        w = self.w
        if not self.phase and w.twist.get("warned") and not self.on_now:
            self.count("hl_sighted")
            self.sail += 1
            self.lamps = [""] * len(self.spots)
            self.side = 0
            self._go("sighted", moment, t=round(max(0.5, w.twist["next"] - moment), 2))
        elif self.phase == "lamps":
            for player in list(w.playing()):
                self._hold(player, dt, moment)
            if moment - self.t0 >= self.seen_for:
                self._decide(moment)
        elif self.phase == "steer":
            if self.side:
                self._run_down(moment)
            if moment - self.t0 >= STEER:
                if self.side:
                    self._strike(moment)
                else:
                    self._go("pass", moment)
        elif self.phase == "hulk":
            since = moment - self.t0
            if self.spilt < len(WAVES) and since >= WAVES[self.spilt]:
                self._wash(SPILL[self.spilt % len(SPILL)], moment)
                self.spilt += 1
            if since >= WRECKED:
                self._clear_wreck()
                self._go("", moment)
        elif self.phase == "pass" and moment - self.t0 >= 16.0:
            self._go("", moment)

    def _decide(self, moment: float) -> None:
        red, blue = self.tally()
        self.side = 0 if red == blue else (SIDE["red"] if red > blue else SIDE["blue"])
        for player in self.w.players.values():
            if player.extra.pop("pb_lamp", None) and player.brain is not None:
                player.extra.pop("using", None)
        self.run_over = set()
        if not self.side:
            self.count("hl_passed")
            self.w._event("pb_prudence", None, "", safe=True)
        self._go("steer", moment, t=STEER)

    def _run_down(self, moment: float) -> None:
        """Whoever is stood on the reef, or swimming off it, as she comes
        in over it."""
        at = self.wreck.get(self.side)
        left = STEER - (moment - self.t0)
        if at is None or left > 1.0:
            return
        w = self.w
        bow = at[2] - 17.0 + left * 15.0
        for p in list(w.playing()):
            if p.pid in self.run_over or abs(p.pos[0] - at[0]) > HULL_HALF or p.pos[1] > 9.0 or \
                    not bow - 1.5 < p.pos[2] < bow + 34.0:
                continue
            self.run_over.add(p.pid)
            out = 1.0 if p.pos[0] >= at[0] else -1.0
            if w._carried(p) is not None:
                w._drop(p, moment, "run down", fling=[out * 12.0, 13.0, -9.0])
            w.apply_damage(p, None, HULL_DMG, "the Prudence's bows")
            if p.alive:
                w._knock(p, out * 24.0, 17.0, -6.0)
            self.count("hl_hit")
            self.say("ship", s="hit", who=p.pid)

    def _strike(self, moment: float) -> None:
        w = self.w
        team = "red" if self.side < 0 else "blue"
        at = self.wreck[self.side]
        self._make_room(at)
        key = self.hulks.get(self.side)
        if key:
            w.set_dynamic(key, True)
        self.count("hl_wrecks")
        self.spilt = 0
        # one jewel is still aboard, abaft the mainmast, for whoever climbs
        # up to it over her crates
        left = w._new_item("gem", [at[0], w._ground_at(at[0], at[2] + 5.6, 8.4), at[2] + 5.6], "spew")
        left["feat"] = True
        self._go("hulk", moment, t=WRECKED)
        self._wash(CARGO, moment)
        # the credit is for those whose lamps brought her in
        for pid in {b for lamp, b in zip(self.lamps, self.by) if lamp == team and b}:
            player = w.players.get(pid)
            if player is not None and player.team == team:
                w.badge(player, "pb_wrecks")
                w._stat(player, "wrecks")
                player.score += 3
        w._event("pb_prudence", None, team, safe=False)
        w.system_message("The Prudence has run aground on the %s' beach!" % w.team_name(team))

    def _aboard(self, pos: Sequence[float], at: Optional[Sequence[float]] = None) -> bool:
        at = at or self.wreck.get(self.side)
        return bool(at) and abs(pos[0] - at[0]) < HULL_HALF + 3.6 and \
            at[2] - 19.0 < pos[2] < at[2] + 19.0 and pos[1] < 13.0

    def _make_room(self, at: Sequence[float]) -> None:
        """Nobody, and no treasure, is left inside her when she becomes
        something solid."""
        w = self.w
        for p in list(w.playing()):
            if not self._aboard(p.pos, at):
                continue
            x = at[0] + (HULL_HALF + 5.0) * (1.0 if p.pos[0] >= at[0] else -1.0)
            p.pos = [x, w._ground_at(x, p.pos[2], 8.0), p.pos[2]]
            if p.brain is None:
                w.correct(p)
        for item in w.items.values():
            if item["state"] == "ground" and self._aboard(item["p"], at):
                x = at[0] + (HULL_HALF + 4.0) * (1.0 if item["p"][0] >= at[0] else -1.0)
                item["p"] = [x, w._ground_at(x, item["p"][2], 8.0), item["p"][2]]
                w.items_dirty = True

    def _wash(self, kinds: Sequence[str], moment: float) -> None:
        """Her cargo, flung out over the bows and up the beach."""
        w = self.w
        at, spots = self.wreck.get(self.side), self.beach.get(self.side)
        if not at or not spots:
            return
        order = list(range(len(spots)))
        w.rng.shuffle(order)
        for k, kind in enumerate(kinds):
            spot = spots[order[k % len(order)]]
            origin = [at[0] + w.rng.uniform(-3.0, 3.0), 9.0, at[2] - 15.0]
            self.throw(kind, origin, [spot[0] + w.rng.uniform(-1.2, 1.2), spot[2] + w.rng.uniform(-1.2, 1.2)],
                       w.rng.uniform(1.5, 2.3), moment)
            self.count("hl_cargo")

    def _clear_wreck(self) -> None:
        """She is off the reef again; what was still aboard is washed up."""
        w = self.w
        spots = self.beach.get(self.side) or []
        if self.phase == "hulk" and spots:
            for item in w.items.values():
                if item["state"] == "ground" and item["p"][1] > 0.0 and self._aboard(item["p"]):
                    item["p"] = list(w.rng.choice(spots))
                    w.items_dirty = True
        for key in self.hulks.values():
            w.set_dynamic(key, False)

    # -------------------------------------------------------------- hold E
    def near(self, pos: Sequence[float]) -> int:
        best, best_d = -1, REACH
        for i, s in enumerate(self.spots):
            d = flat(s, pos)
            if d < best_d and abs(s[1] - pos[1]) < RISE:
                best, best_d = i, d
        return best

    def use(self, player, moment: float) -> bool:
        if self.phase != "lamps":
            return False
        i = self.near(player.pos)
        if i < 0 or self.lamps[i] == player.team:
            return False
        item = self.w._carried(player)
        if item is not None and item["kind"] in ("chest", "idol"):
            player.send({"t": "notice", "m": "It takes a free hand to light a lamp.", "bad": True})
            return True
        player.extra["pb_lamp"] = {"i": i, "t": 0.0}
        return True

    def unuse(self, player) -> None:
        player.extra.pop("pb_lamp", None)

    def _hold(self, player, dt: float, moment: float) -> None:
        act = player.extra.get("pb_lamp")
        if not act:
            return
        i = act["i"]
        if not player.extra.get("using") or not player.alive or self.lamps[i] == player.team or \
                flat(self.spots[i], player.pos) > REACH + 0.8 or abs(self.spots[i][1] - player.pos[1]) > RISE:
            player.extra.pop("pb_lamp", None)
            if player.brain is not None:
                player.extra.pop("using", None)
            return
        act["t"] += dt
        if act["t"] < LIT_IN:
            return
        player.extra.pop("pb_lamp", None)
        player.extra.pop("using", None)
        self.count("hl_lit")
        if self.lamps[i]:
            self.count("hl_stolen")
        self.lamps[i] = player.team
        self.by[i] = player.pid
        player.score += 1
        self.w._stat(player, "lamps")
        self.w.badge(player, "pb_lamps_lit")
        self.say("lamp", i=i, team=player.team, by=player.pid, n=self.tally())
        self.w._broadcast_state()

    # ------------------------------------------------------------ the bots
    def _want(self, brain, mind: Dict[str, Any], moment: float) -> Optional[int]:
        """Which Great Lamp this bot is after: one that is not its crew's,
        near it, that nobody of its crew is on the way to already -- and
        rather the other crew's than a dark one, as the time runs out."""
        w, p = self.w, brain.p
        left = self.seen_for - (moment - self.t0 if self.phase == "lamps" else 0.0)
        red, blue = self.tally()
        ahead = (red - blue) * (1 if p.team == "red" else -1)
        best, best_s = None, 0.0
        for i, s in enumerate(self.spots):
            if self.lamps[i] == p.team or w._claimed("lamp%d%s" % (i, p.team), p, moment):
                continue
            d = math.dist(s, p.pos) + 1.4 * abs(s[1] - p.pos[1])
            if d / 18.0 > left + 1.0:
                continue
            score = (1.5 if self.lamps[i] else 1.0) / (d + 25.0)
            if self.lamps[i] and ahead <= 0:
                score *= 1.3
            if i == mind.get("lamp"):
                score *= 1.5
            if score > best_s:
                best, best_s = i, score
        return best

    def bot_job(self, brain, mind: Dict[str, Any], moment: float,
                item: Optional[Dict[str, Any]]) -> bool:
        w, p = self.w, brain.p
        # home with a load: the way from the roof of the Pharos, or from under
        # it, is a long one to work out afresh every time
        if item is not None:
            hold = w.holds.get(p.team)
            if hold is not None and flat(hold["p"], p.pos) > 30.0:
                brain.go(list(hold["p"]), "pb_home", field="hl_home_%s" % p.team, precise=True)
        if self.phase in ("sighted", "lamps"):
            if mind.get("lamp_run") != self.sail:
                mind["lamp_run"] = self.sail
                role = getattr(brain, "role", "hauler")
                mind["lamp_runner"] = brain.rng.random() < {"hauler": 0.62, "raider": 0.7, "guard": 0.5}.get(role, 0.6)
                mind["lamp"] = None
            if item is not None and item["kind"] in ("chest", "idol"):
                return False
            act = p.extra.get("pb_lamp")
            if not act and (not mind.get("lamp_runner") or self.phase == "sighted" and p.extra.get("pb_act")):
                return False
            if act:
                brain.waypoints = []
                p.extra["using"] = True
                w.doing(brain, "lighting %s" % self.names[act["i"]])
                return True
            i = self._want(brain, mind, moment)
            # with a pouch in hand, only a lamp that is on the way
            if i is None or item is not None and math.dist(self.spots[i], p.pos) > 34.0:
                mind["lamp"] = None
                return self._guard(brain, mind, moment) if item is None else False
            mind["lamp"] = i
            w._claim("lamp%d%s" % (i, p.team), p, moment)
            spot = self.spots[i]
            if flat(spot, p.pos) < REACH - 1.6 and abs(spot[1] - p.pos[1]) < RISE - 0.6:
                brain.waypoints = []
                if self.phase == "sighted":
                    w.doing(brain, "standing by %s" % self.names[i])
                    return True
                p.extra["using"] = True
                w.use(p, {})
                w.doing(brain, "lighting %s" % self.names[i])
                w.callout(brain, ["light them up", "got a lamp", "this one's ours", "need more lamps"], "pb_lamp",
                          chance=0.35, every=30.0, team=True)
                return True
            brain.go(list(spot), "pb_lamp%d" % i, field="hl_lamp%d" % i, precise=True)
            w.doing(brain, "running to light %s" % self.names[i])
            return True
        if self.phase == "steer" and self.side and item is None and mind.get("lamp_runner", True):
            spots = self.beach.get(self.side)
            if spots:
                spot = spots[p.pid % len(spots)]
                if flat(spot, p.pos) > 7.0 and math.dist(spot, p.pos) < 190.0:
                    brain.go(list(spot), "pb_beach", field="hl_beach%d" % self.side)
                    w.doing(brain, "off to the beach, where the Prudence is coming in")
                    w.callout(brain, ["to the beach", "she's coming in", "here she comes", "get to the wreck"], "pb_beach",
                              chance=0.3, every=40.0, team=True)
                    return True
        return False

    def _guard(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        """Nothing left to light near enough: stand by one that is ours."""
        p = brain.p
        mine = [i for i, team in enumerate(self.lamps) if team == p.team]
        if not mine:
            return False
        i = min(mine, key=lambda k: math.dist(self.spots[k], p.pos))
        if math.dist(self.spots[i], p.pos) > 60.0:
            return False
        if flat(self.spots[i], p.pos) > 7.0:
            brain.go(list(self.spots[i]), "pb_lamp%d" % i, field="hl_lamp%d" % i)
        else:
            brain.waypoints = []
        self.w.doing(brain, "guarding %s" % self.names[i])
        return True

    def bot_urgent(self, brain) -> bool:
        if brain.p.extra.get("pb_lamp"):
            return True
        if self.phase != "lamps":
            return False
        i = self.w._mind(brain.p).get("lamp")
        return i is not None and self.seen_for - (engine.now() - self.t0) < 12.0

    def haul_weight(self, pos: Sequence[float], p) -> float:
        """Treasure a floor or two up or down is a longer walk than it
        looks; and what is still aboard the wreck is for people to climb to."""
        if self.phase == "hulk" and pos[1] > 3.0 and self._aboard(pos):
            return 0.0
        return 1.0 / (1.0 + max(0.0, abs(pos[1] - p.pos[1]) - 4.0) / 16.0)

    # -------------------------------------------------------------- the client
    def _codes(self) -> str:
        return "".join({"red": "r", "blue": "b"}.get(team, "-") for team in self.lamps)

    def snapshot(self) -> Any:
        if not self.phase:
            return None
        out: Dict[str, Any] = {"ph": self.phase, "l": self._codes(), "s": self.side,
                               "t": round(engine.now() - self.t0, 2)}
        holds = [[p.extra["pb_lamp"]["i"], CREWS.index(p.team) if p.team in CREWS else 0,
                  round(min(1.0, p.extra["pb_lamp"]["t"] / LIT_IN), 2), p.pid]
                 for p in self.w.players.values() if p.extra.get("pb_lamp")]
        if holds:
            out["h"] = holds
        return out

    def hud(self) -> Dict[str, Any]:
        return {"ph": self.phase, "l": self._codes(), "s": self.side} if self.phase else {}

    def join(self, player) -> None:
        if self.phase:
            player.send({"t": "pbx", "k": "tw_ship", "s": self.phase, "side": self.side, "n": self.tally(), "late": 1,
                         "at": r2([engine.now() - self.t0])[0]})
