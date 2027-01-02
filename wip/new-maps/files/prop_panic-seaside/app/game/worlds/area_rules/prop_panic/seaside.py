"""The gulls: Sandcastle Bay's twist.

Every minute or so the Admiral screams from the top of the Old Light and his
squadron comes in off the sea.  A hider that is *small* (something you could
carry in a beak) and has nothing but sky over it is looked at, circled for
three seconds, picked up, carried off across the town and dropped somewhere
open, in front of everybody -- one in a few of them in the Admiral's own
nest.  Getting under anything, or turning into something too big to carry,
is the end of their interest; taunting in the open is worth double and makes
them look twice.

The seekers have chips.  A bag of them from any chip counter (E), thrown
(E again), brings the nearest gull down to that very spot to see what else
there is; but gulls do not wait to be asked, and a seeker who stands about
with a bag in hand when the squadron is in is mugged for it.

One of them, Gerald, is about all the time and does nothing in particular
until there are chips.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from ...prop_twists import Twist, flat, r2, ray_at, register

SQUADRON = 5
CRUISE, HURRY, DIVE, STROLL = 27.0, 36.0, 52.0, 13.0        # how fast one flies (units a second)
OVERHEAD = 11.0                                             # how high over its dinner it circles
LOOK = 3.0                                                  # how long it thinks about it
SKY = 60.0                                                  # "nothing over it" means this far up
FLIGHT = (34.0, 78.0)                                       # how far off it lets go
MUG_AFTER = 5.0                                             # how long a seeker may hold chips in peace
BAIT, BAIT_REACH = 10.0, 13.0                               # how long thrown chips last, how near is near
AT_COUNTER = 6.5
HUNT, EYE, STOOP, LIFT, MUG, FEED, LEAVE = range(7)         # what a gull is up to (the clients know these)


@register
class Gulls(Twist):
    kind = "gulls"
    every, first, warning, length = (44.0, 58.0), (24.0, 30.0), 6.0, 27.0
    award = ("The Admiral's Friend", "found %d hiders the gulls dropped")
    welcome = ("The gulls come in off the sea now and then and carry off anything small with only sky over it. "
               "Get under something, or be something big. Seekers: a bag of chips brings one down where you throw it.")
    knows = ("When the gulls are in, they pick up any small hider with nothing overhead and drop it in the open; big "
             "things and anything under cover are safe. Seekers can throw chips to bring a gull down.")
    leads = {"gulls": ["a gull dropped one", "watch the gulls", "the gulls have got one!", "follow that gull"],
             "chips": ["chips are down", "lets see what the gulls find"]}
    lead_names = {"gulls": "gull that has dropped something", "chips": "gull after some chips"}
    tests = (
        ("the gulls carry somebody off", lambda c: c["flights"] > 0,
         lambda c: "%d flights in %d goes, %d given up on" % (c["flights"], c["goes"], c["lost"])),
        ("a seeker throws chips to them", lambda c: c["thrown"] > 0,
         lambda c: "%d bags bought, %d thrown, %d mugged, %d caught by it" % (c["chips"], c["thrown"], c["mugged"], c["baited"])),
    )

    # =============================================================== a round
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any], points: Dict[str, List[Dict[str, Any]]]) -> None:
        self.centre = list(area["centre"])
        self.half = list(area.get("half") or (170.0, 150.0))
        self.stands = [list(p) for p in extra.get("chips") or []]
        self.nest = list(extra["nest"]) if extra.get("nest") else None
        self.drops = [list(m["p"]) for m in points.get("drop", [])]
        self.tops: Dict[Any, float] = {}                 # how high the town is, by the square
        self.sky: Dict[Any, bool] = {}
        self.covers = [h for h in self.w.hides if not self.open_at(h, 5.4, SKY)]
        self.gulls: List[Dict[str, Any]] = [self.hatch(0, [self.centre[0] + 40.0, 40.0, self.centre[2] + 60.0])]
        self.taken: Dict[int, float] = {}                # pid -> when it last flew
        self.eyed: Dict[int, int] = {}                   # pid -> the gull that is looking at it
        self.loud: Dict[int, float] = {}                 # pid -> it taunted in the open, until
        self.bought: Dict[int, float] = {}               # pid -> when it got its chips
        self.baits: List[Dict[str, Any]] = []
        self.dropped: List[Dict[str, Any]] = []
        self.flights = 0
        self.scan_at = 0.0

    def hatch(self, i: int, at: List[float]) -> Dict[str, Any]:
        return {"i": i, "p": [float(v) for v in at], "yaw": 0.0, "st": HUNT, "to": None, "prey": 0, "at": 0.0, "a": i * 1.3}

    def left(self, player) -> None:
        for book in (self.taken, self.eyed, self.loud, self.bought):
            book.pop(player.pid, None)

    def found(self, prop, seeker) -> None:
        self.eyed.pop(prop.pid, None)

    # ----------------------------------------------------------- the clock
    def warn(self, props, moment) -> Dict[str, Any]:
        self.flights = 0
        return {}

    def on(self, props, moment) -> Dict[str, Any]:
        """In they come, off the sea."""
        cx, _, cz = self.centre
        for i in range(1, SQUADRON + 1):
            x = cx + (i - (SQUADRON + 1) / 2.0) * 34.0 + self.rng.uniform(-10.0, 10.0)
            self.gulls.append(self.hatch(i, [x, 52.0 + i * 3.0, cz + self.half[1] + 60.0]))
        return {"n": SQUADRON}

    def off(self, props, moment) -> None:
        for g in self.gulls[1:]:
            if g["st"] != LIFT:
                self.drop_it(g)
                g["st"], g["at"] = LEAVE, moment

    # ============================================================== flying
    def top_at(self, x: float, z: float) -> float:
        """How high the town stands at a point (the highest thing within four of it)."""
        key = (int(x // 8), int(z // 8))
        top = self.tops.get(key)
        if top is None:
            far = 150.0
            for dx, dz in ((4.0, 4.0), (1.0, 1.0), (7.0, 7.0), (1.0, 7.0), (7.0, 1.0)):
                far = min(far, self.w.ray_world([key[0] * 8 + dx, 130.0, key[1] * 8 + dz], [0.0, -1.0, 0.0], 150.0))
            top = self.tops[key] = max(-1.0, 130.0 - far)
            if top > 90.0:                               # (the invisible wall at the world's edge)
                top = self.tops[key] = 0.0
        return top

    def fly(self, g: Dict[str, Any], to, speed: float, dt: float, over: bool = True) -> float:
        """Toward a point; with ``over``, over the roofs on the way.  Returns how far off it still is."""
        p = g["p"]
        dx, dy, dz = to[0] - p[0], to[1] - p[1], to[2] - p[2]
        level = math.hypot(dx, dz)
        if over:
            step = min(level, speed * dt)
            if level > 1e-3:
                ux, uz = dx / level, dz / level
                p[0] += ux * step
                p[2] += uz * step
                want = to[1]
                if level > 9.0:
                    want = max(want, self.top_at(p[0], p[2]) + 5.0, self.top_at(p[0] + ux * 11.0, p[2] + uz * 11.0) + 5.0)
                g["yaw"] = math.atan2(ux, uz)
            else:
                want = to[1]
            p[1] += max(-26.0 * dt, min(36.0 * dt, want - p[1]))
        else:
            far = math.sqrt(level * level + dy * dy)
            step = min(far, speed * dt)
            if far > 1e-3:
                p[0] += dx / far * step
                p[1] += dy / far * step
                p[2] += dz / far * step
            if level > 0.5:
                g["yaw"] = math.atan2(dx, dz)
        return math.dist(p, to)

    def circle(self, g: Dict[str, Any], at, dt: float, r: float = 7.0, high: float = OVERHEAD) -> float:
        g["a"] += dt * 2.1
        return self.fly(g, [at[0] + math.cos(g["a"]) * r, at[1] + high, at[2] + math.sin(g["a"]) * r], HURRY, dt)

    def wander(self, g: Dict[str, Any], dt: float, moment: float) -> None:
        if g["to"] is None or self.fly(g, g["to"], STROLL if g["i"] == 0 and self.phase != "on" else CRUISE, dt) < 3.0:
            spot = self.rng.choice(self.drops) if self.drops else self.centre
            g["to"] = [spot[0] + self.rng.uniform(-9.0, 9.0), spot[1] + self.rng.uniform(13.0, 19.0), spot[2] + self.rng.uniform(-9.0, 9.0)]

    # ============================================================= dinner
    def open_sky(self, point, height: float = 5.4) -> bool:
        key = (round(point[0]), round(point[1]), round(point[2]))
        got = self.sky.get(key)
        if got is None:
            got = self.sky[key] = self.open_at(point, height, SKY)
        return got

    def carriable(self, prop, moment: float) -> bool:
        """Would a gull have it?"""
        if prop.pid in self.w.carried:
            return False
        size = self.size_class(prop)
        if size == "big" or (size != "small" and self.loud.get(prop.pid, 0.0) < moment):
            return False
        return self.in_the_open(prop, SKY)

    def tick(self, props, dt: float, moment: float) -> None:
        if moment >= self.scan_at:
            self.scan_at = moment + 0.25
            self.scan(props, moment)
        self.baits = [b for b in self.baits if b["until"] > moment]
        for g in list(self.gulls):
            getattr(self, ("_hunt", "_eye", "_stoop", "_lift", "_mug", "_feed", "_leave")[g["st"]])(g, dt, moment)

    def scan(self, props, moment: float) -> None:
        """Four times a second: who is free, and what is there to eat."""
        free = [g for g in self.gulls if g["st"] == HUNT]
        if self.phase != "on":
            free = []
        most = 1 + (len(props) + 1) // 3
        if free and self.flights + len(self.eyed) < most:
            prey = [p for p in props if p.pid not in self.eyed and p.pid not in self.taken and self.carriable(p, moment)]
            if prey:
                prop = self.rng.choice(prey)
                self.look_at(min(free, key=lambda g: flat(g["p"], prop.pos)), prop, moment)
                return
        if free:                                         # a seeker with chips, out in the open
            for seeker in self.seekers():
                if self.has(seeker) == "chips" and moment - self.bought.get(seeker.pid, moment) > MUG_AFTER and \
                        self.in_the_open(seeker, SKY) and not any(g["st"] == MUG and g["prey"] == seeker.pid for g in self.gulls):
                    g = min(free, key=lambda g: flat(g["p"], seeker.pos))
                    g["st"], g["prey"], g["at"] = MUG, seeker.pid, moment
                    return

    def look_at(self, g: Dict[str, Any], prop, moment: float) -> None:
        g["st"], g["prey"], g["at"] = EYE, prop.pid, 0.0
        self.eyed[prop.pid] = g["i"]
        self.refresh(prop)

    def drop_it(self, g: Dict[str, Any]) -> None:
        """It has lost interest."""
        if self.eyed.get(g["prey"]) == g["i"]:
            del self.eyed[g["prey"]]
            prop = self.player(g["prey"])
            if prop is not None:
                self.refresh(prop)
        g["st"], g["prey"], g["to"] = HUNT, 0, None

    # ------------------------------------------------- what each is up to
    def _hunt(self, g, dt, moment) -> None:
        bait = min((b for b in self.baits if b["g"] is None), key=lambda b: flat(b["p"], g["p"]), default=None)
        if bait is not None and g is min((o for o in self.gulls if o["st"] == HUNT), key=lambda o: flat(o["p"], bait["p"])):
            bait["g"], g["st"], g["bait"], g["at"] = g["i"], FEED, bait, moment
            return
        self.wander(g, dt, moment)

    def _eye(self, g, dt, moment) -> None:
        prop = self.player(g["prey"])
        if prop is None or not self.is_hider(prop) or not self.carriable(prop, moment):
            if prop is not None:
                self.count("lost")
                self.tell(prop, "safe")
            return self.drop_it(g)
        away = self.circle(g, prop.pos, dt)
        if not g["at"]:
            if away < 9.0:                               # overhead: now it thinks about it
                g["at"] = moment
                self.say("eyed", id=prop.pid, p=r2(prop.pos))
                self.refresh(prop)
        elif moment - g["at"] > LOOK:
            g["st"], g["at"] = STOOP, moment
            self.say("stoop", p=r2(g["p"]))

    def _stoop(self, g, dt, moment) -> None:
        prop = self.player(g["prey"])
        if prop is None or not self.carriable(prop, moment) or moment - g["at"] > 3.0:
            if prop is not None:
                self.count("lost")
                self.tell(prop, "safe")
            return self.drop_it(g)
        x, y, z = prop.pos
        if self.fly(g, [x, y + self.size(prop)[1], z], DIVE, dt, over=False) < 1.6:
            self.take(g, prop, moment)

    def take(self, g, prop, moment: float) -> None:
        """Up it goes."""
        self.eyed.pop(prop.pid, None)
        self.taken[prop.pid] = moment
        self.flights += 1
        end = self.landing(prop)
        if end is None:
            self.show_up(prop, 5.0)
            return self.drop_it(g)
        path = self.way_over(prop.pos, end)
        seconds = max(3.2, min(7.0, sum(math.dist(a, c) for a, c in zip(path, path[1:])) / 24.0))
        g["st"], g["at"] = LIFT, moment
        self.count("flights")
        self.badge(prop, "pp_airmail")
        self.event("pp_gull_lift", prop, what=self.place_name(prop.pos))
        self.say("lift", id=prop.pid, g=g["i"], p=r2(prop.pos), **{"for": round(seconds, 1)})
        baited, pid = g.pop("for", None), prop.pid

        def let_go(p) -> None:
            if g["st"] == LIFT and g["prey"] == pid:
                g["p"] = [p.pos[0], p.pos[1] + self.size(p)[1], p.pos[2]]
                self.drop_it(g)
            self.say("drop", id=p.pid, p=r2(p.pos), what=self.place_name(p.pos), nest=1 if end is self.nest else 0)
            self.show_up(p, 5.0)
            self.lead(p.pos, 3.0)
            self.dropped = (self.dropped + [{"p": r2(p.pos), "at": self.now}])[-4:]
            if baited is not None:
                self.count("baited")
                seeker = self.player(baited)
                if seeker is not None:
                    self.score(seeker, 3)
                    self.note(seeker, "Your chips brought a gull down on somebody!", "good")
        self.carry(prop, path, seconds, then=let_go)

    def landing(self, prop) -> Optional[List[float]]:
        """Where it lets go: somewhere open, a fair way off; now and then the nest."""
        if self.nest is not None and self.rng.random() < 0.22 and flat(self.nest, prop.pos) < 190.0 and \
                self.clear_spot(self.nest, self.size(prop), 3.0) is not None:
            return self.nest
        far = [d for d in self.drops if FLIGHT[0] < flat(d, prop.pos) < FLIGHT[1]
               and not any(flat(d, s.pos) < 12.0 for s in self.seekers())]
        self.rng.shuffle(far)
        for d in far[:6]:
            spot = self.clear_spot(d, self.size(prop), 4.0)
            if spot is not None:
                return spot
        return self.far_spot(prop, 24.0, 50.0, ok=lambda s: self.open_at(s, 5.4, SKY))

    def way_over(self, a, b) -> List[List[float]]:
        """An arc from one place to another that goes over whatever is between."""
        n, span = 12, max(1.0, flat(a, b))
        peak = 0.0
        for k in range(1, n):
            u = k / n
            need = self.top_at(a[0] + (b[0] - a[0]) * u, a[2] + (b[2] - a[2]) * u) + 4.0
            line = a[1] + (b[1] - a[1]) * u
            if 0.12 < u < 0.88:
                peak = max(peak, (need - line) / (4.0 * u * (1.0 - u)))
        peak = max(12.0, min(span * 0.25, 22.0), min(peak, 64.0))
        return [[a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n + peak * 4.0 * (k / n) * (1.0 - k / n),
                 a[2] + (b[2] - a[2]) * k / n] for k in range(n + 1)]

    def _lift(self, g, dt, moment) -> None:
        prop = self.player(g["prey"])
        if prop is None or not self.carried(prop):
            return self.drop_it(g)
        was, now = g["p"], [prop.pos[0], prop.pos[1] + self.size(prop)[1], prop.pos[2]]
        if flat(was, now) > 0.05:
            g["yaw"] = math.atan2(now[0] - was[0], now[2] - was[2])
        g["p"] = now

    def _mug(self, g, dt, moment) -> None:
        seeker = self.player(g["prey"])
        if seeker is None or self.has(seeker) != "chips" or not self.in_the_open(seeker, SKY) or moment - g["at"] > 7.0:
            return self.drop_it(g)
        x, y, z = seeker.pos
        if self.fly(g, [x, y + 4.4, z], HURRY, dt, over=flat(g["p"], seeker.pos) > 16.0) < 2.4:
            self.give(seeker)
            self.count("mugged")
            self.fling(seeker, (math.sin(g["yaw"]) * 15.0, 17.0, math.cos(g["yaw"]) * 15.0))
            self.say("mug", id=seeker.pid, p=r2(seeker.pos))
            self.event("pp_gull_mug", seeker, what=self.place_name(seeker.pos))
            self.drop_it(g)

    def _feed(self, g, dt, moment) -> None:
        """Down on the chips, for as long as they last; and what is that beside them?"""
        bait = g["bait"]
        if bait["until"] <= moment or bait not in self.baits:
            g["st"], g["to"] = HUNT, None
            return
        self.circle(g, bait["p"], dt, 4.0, 5.0)
        if flat(g["p"], bait["p"]) < 12.0 and not bait["done"] and moment - g["at"] > 1.0:
            for prop in self.hiders():
                if prop.pid not in self.eyed and flat(prop.pos, bait["p"]) < BAIT_REACH and \
                        abs(prop.pos[1] - bait["p"][1]) < 9.0 and self.carriable(prop, moment):
                    bait["done"] = True
                    g["for"] = bait["by"]
                    self.look_at(g, prop, moment)
                    return

    def _leave(self, g, dt, moment) -> None:
        if self.fly(g, [g["p"][0] * 0.999 + self.centre[0] * 0.001, 62.0, self.centre[2] + self.half[1] + 90.0], HURRY, dt) < 6.0 \
                or moment - g["at"] > 14.0:
            self.gulls.remove(g)

    # ============================================================== people
    def taunted(self, prop, worth: int) -> int:
        if self.phase == "on" and self.in_the_open(prop, SKY):
            self.loud[prop.pid] = self.now + 6.0
            self.taken.pop(prop.pid, None)
            return worth * 2
        return worth

    def shot(self, seeker, origin, direction, reach: float) -> Optional[float]:
        """Popping a gull: it takes offence, and goes and thinks about something else."""
        best, hit = reach, None
        for g in self.gulls:
            far = ray_at(origin, direction, [g["p"][0], g["p"][1] - 0.4, g["p"][2]], (3.0, 2.4, 3.0))
            if far is not None and far < best:
                best, hit = far, g
        if hit is None:
            return None
        self.count("popped")
        self.say("feathers", p=r2(hit["p"]))
        if hit["st"] in (EYE, STOOP, MUG, FEED):
            self.drop_it(hit)
            hit["to"] = [hit["p"][0] + self.rng.uniform(-40.0, 40.0), hit["p"][1] + 20.0, hit["p"][2] + self.rng.uniform(-40.0, 40.0)]
        return best

    def counter(self, player) -> bool:
        return any(flat(s, player.pos) < AT_COUNTER and abs(s[1] - player.pos[1]) < 5.0 for s in self.stands)

    def wants(self, player) -> str:
        if self.is_hider(player):
            return ""
        if self.has(player) == "chips":
            return "throw your chips"
        return "get a bag of chips" if self.counter(player) else ""

    def act(self, player, message: Dict[str, Any]) -> None:
        if self.is_hider(player):
            return
        if self.has(player) == "chips":
            self.throw(player, self.look_point(player, 42.0))
        elif self.counter(player):
            self.buy(player)

    def buy(self, seeker) -> None:
        self.give(seeker, "chips")
        self.bought[seeker.pid] = self.now
        self.count("chips")
        self.say("chips", id=seeker.pid, p=r2(seeker.pos))
        self.refresh(seeker)

    def throw(self, seeker, point) -> None:
        self.give(seeker)
        floor = self.w.ray_world([point[0], point[1] + 1.0, point[2]], [0.0, -1.0, 0.0], 60.0)
        at = [point[0], point[1] + 1.0 - (floor if floor < 59.0 else 1.0), point[2]]
        self.baits.append({"p": at, "until": self.now + BAIT, "by": seeker.pid, "g": None, "done": False})
        self.count("thrown")
        self.say("thrown", id=seeker.pid, a=r2(seeker.pos), b=r2(at), **{"for": BAIT})
        self.lead(at, 2.0, "chips")
        self.refresh(seeker)

    # ============================================================= clients
    def snapshot(self) -> Any:
        """[which, x, y, z, yaw, what it is up to, whom it has or wants]"""
        return {"g": [[g["i"]] + r2(g["p"]) + [round(g["yaw"], 2), g["st"], g["prey"] if g["st"] == LIFT else 0] for g in self.gulls]}

    def me(self, player) -> Dict[str, Any]:
        if self.is_hider(player):
            i = self.eyed.get(player.pid)
            if i is not None:
                g = next((g for g in self.gulls if g["i"] == i), None)
                return {"eyed": 1, "left": round(max(0.0, LOOK - (self.now - g["at"])), 1) if g and g["at"] else LOOK}
            if self.phase != "idle" and not self.carried(player) and self.in_the_open(player, SKY):
                return {"open": 1, "small": 1 if self.size_class(player) == "small" else 0}
            return {}
        return {"chips": 1} if self.has(player) == "chips" else {}

    # ================================================================ bots
    def safe(self, point) -> bool:
        return not self.open_sky(point)

    def bot_flee(self, brain):
        """Something large has just blotted out the sun."""
        p = brain.p
        if not self.is_hider(p) or p.pid not in self.eyed or not self.covers or not self.wits(brain, "run", 0.3):
            return None
        return min(self.covers, key=lambda c: math.dist(c, p.pos))

    def bot_job(self, brain, mind, moment) -> bool:
        p = brain.p
        if self.phase == "idle" or not self.in_the_open(p, SKY) or self.size_class(p) != "small" or \
                not self.wits(brain, "", 0.35) or not self.once(brain):
            return False
        if brain.rng.random() < 0.45 and self.dress(brain, lambda k: self.size_class(k) != "small", 20.0,
                                                    "becoming something too big to carry"):
            return True
        return self.relocate(brain, ok=self.safe, within=80.0, doing="getting under something before the gulls look down")

    def bot_spot(self, spot) -> float:
        return 0.0 if self.safe(spot) else (-22.0 if self.phase != "idle" else -4.0)

    def bot_dress(self, brain, key: str) -> float:
        if self.phase == "idle" or not self.in_the_open(brain.p, SKY):
            return 0.0
        return {"small": -0.5, "big": 0.3}.get(self.size_class(key), 0.1)

    def bot_seek(self, brain, mind, moment) -> bool:
        """Chips: fetch them, take them somewhere with a view, throw them."""
        p = brain.p
        if self.has(p) == "chips":
            at = mind.get("gull_throw")
            if at is None or moment > mind.get("gull_by", 0.0):
                near = [s for s, _ in self.w.searches if self.open_sky(s) and 10.0 < flat(s, p.pos) < 80.0]
                at = mind["gull_throw"] = brain.rng.choice(near) if near else list(p.pos)
                mind["gull_by"] = moment + 14.0
            if flat(p.pos, at) > 16.0 and self.go(brain, at, "off to feed the gulls", near=12.0):
                return True
            a, d = brain.rng.random() * math.tau, brain.rng.uniform(0.0, 7.0)
            self.throw(p, [at[0] + math.sin(a) * d, at[1] + 1.0, at[2] + math.cos(a) * d])
            mind.pop("gull_throw", None)
            return False
        stand = mind.get("gull_stand")
        if stand is not None:
            if moment > mind.get("gull_by", 0.0):
                mind.pop("gull_stand", None)
                return False
            if self.go(brain, stand, "getting a bag of chips", near=4.0):
                return True
            mind.pop("gull_stand", None)
            if self.counter(p):
                self.buy(p)
            return False
        if self.phase != "warn" and self.phase != "on":
            return False
        if self.stands and self.wits(brain, "chips", 0.0) and self.once(brain, "chips"):
            best = min(self.stands, key=lambda s: math.dist(s, p.pos))
            if math.dist(best, p.pos) < 90.0:
                mind["gull_stand"], mind["gull_by"] = best, moment + 12.0
                return True
        return False

    def bot_look(self, brain, point, name: str) -> float:
        return 60.0 if any(self.now - d["at"] < 14.0 and flat(d["p"], point) < 26.0 for d in self.dropped) else 0.0

    def bot_urgent(self, brain) -> bool:
        return self.has(brain.p) == "chips"

    def context(self, player=None) -> List[str]:
        if player is None:
            return ["the gulls are in, and carrying off anything small with nothing over it"] if self.phase == "on" else []
        if player.pid in self.eyed:
            return ["a gull is circling right over you"]
        if self.has(player) == "chips":
            return ["you are carrying a bag of chips, and the gulls have noticed"]
        return []
