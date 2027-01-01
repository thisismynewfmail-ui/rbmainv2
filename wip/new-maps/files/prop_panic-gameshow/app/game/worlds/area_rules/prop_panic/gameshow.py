"""The Wheel: Prize Studio 5's twist.

A fanfare, every screen in the building goes over to it, and the big wheel is
spun.  Which slice it stops on is settled here as it starts (the clients turn
their wheels to it), and what is written on the slice happens to every hider
for the next twenty-odd seconds:

``grow``    half as big again: too big for the spot they are in
``shrink``  tiny, quick and hard to hit, until it wears off
``swap``    two hiders at a time trade places, costumes and all, with a pop
``double``  taunts pay double, and are heard twice as well
``freeze``  three times a camera clicks: whoever is moving is in the picture --
            a hider is shown up, a seeker stands there covered in confetti
``chairs``  the music plays: hiders have to be in a lit room when it stops
``dip``     every hider is some other prize, there and then
``lights``  spotlights wander the building: do not move in one
``car``     (one very thin slice) a new car.  It is a toy.  It finds people

Each slice is a class of its own below; the twist itself only spins.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

from ...prop_twists import Twist, flat, r2, register

# the slices round the wheel, twice over (the client draws them in this order:
# ROUND in static/js/worlds/prop_panic/gameshow.js), and the sliver that is
# number 16
ROUND = ("grow", "freeze", "swap", "dip", "shrink", "lights", "chairs", "double")
SLIVER = 16
SLIVER_ODDS = 0.05


class Slice:
    """What one slice does.  ``tw`` is the Wheel."""

    name = ""
    length = 24.0
    size: Optional[float] = None            # how big hiders are while it lasts
    speed = 1.0                             # ... and how fast

    def on(self, tw: "Wheel", props: List[Any], moment: float) -> Optional[Dict[str, Any]]:
        """It starts."""

    def run(self, tw: "Wheel", props: List[Any], dt: float, moment: float) -> None:
        pass

    def off(self, tw: "Wheel", props: List[Any], moment: float) -> None:
        pass

    def hider(self, tw: "Wheel", brain, mind: Dict[str, Any], moment: float) -> bool:
        """What a hiding bot does about it."""
        return False

    def seeker(self, tw: "Wheel", brain, mind: Dict[str, Any], moment: float) -> bool:
        return False

    def look(self, tw: "Wheel", brain, point, name: str) -> float:
        return 0.0

    def suspect(self, tw: "Wheel", prop) -> float:
        return 0.0

    def credit(self, tw: "Wheel", prop, moment: float) -> bool:
        return False


class Grow(Slice):
    name, length, size = "grow", 25.0, 1.4

    def hider(self, tw, brain, mind, moment):
        """Too big for a shelf: somewhere with fewer seekers about, if it has
        its wits; or a disguise that is meant to be that big."""
        if not mind.get("hidden") or not tw.once(brain, "grow") or not tw.wits(brain, "grow", 0.35):
            return False
        near = tw.nearest(brain.p.pos, tw.seekers(), 45.0)
        if near is None:
            return False
        return tw.relocate(brain, ok=lambda h: flat(h, near.pos) > 55.0, within=110.0, doing="taking its great big self somewhere quieter")

    def suspect(self, tw, prop):
        return 0.22

    def credit(self, tw, prop, moment):
        return tw.grown(prop) > 1.05


class Shrink(Slice):
    name, length, size, speed = "shrink", 22.0, 0.65, 1.15

    def hider(self, tw, brain, mind, moment):
        """Small and quick: a good moment to be somewhere else."""
        if not mind.get("hidden") or not tw.once(brain, "shrink") or not tw.wits(brain, "shrink", 0.3):
            return False
        near = tw.nearest(brain.p.pos, tw.seekers(), 60.0)
        if near is None:
            return False
        return tw.relocate(brain, ok=lambda h: flat(h, near.pos) > 60.0, within=130.0, doing="slipping away while it is tiny")

    def suspect(self, tw, prop):
        return -0.08


class Swap(Slice):
    name, length = "swap", 22.0
    BEAT = 5.0

    def on(self, tw, props, moment):
        self.next = moment + 1.0

    def run(self, tw, props, dt, moment):
        if moment < self.next:
            return
        self.next = moment + self.BEAT
        free = [p for p in props if not tw.carried(p) and not tw.frozen(p)]
        if len(free) < 2:
            return
        a, b = tw.rng.sample(free, 2)
        pa, pb = r2(a.pos), r2(b.pos)
        if not tw.swap(a, b, costumes=True):
            return
        tw.count("swaps")
        tw.say("swapped", ids=[a.pid, b.pid], p=[pa, pb])
        # both ends go pop; the seekers hear one of them well enough to look
        tw.lead(tw.rng.choice((pa, pb)), 9.0, "pop")
        tw.popped[a.pid] = tw.popped[b.pid] = moment

    def credit(self, tw, prop, moment):
        return moment - tw.popped.get(prop.pid, -99.0) < 8.0


class Double(Slice):
    name, length = "double", 25.0

    def hider(self, tw, brain, mind, moment):
        """Twice the points: the brave ones make the most of it."""
        if mind.get("hidden") and tw.once(brain, "double") and tw.wits(brain, "double", 0.5):
            near = tw.nearest(brain.p.pos, tw.seekers(), 16.0)
            if near is None or brain.role == "taunter":
                mind["next_taunt"] = min(float(mind.get("next_taunt", moment)), moment + brain.rng.uniform(0.5, 6.0))
        return False

    def credit(self, tw, prop, moment):
        return moment - tw.loud.get(prop.pid, -99.0) < 9.0


class Freeze(Slice):
    name, length = "freeze", 23.0
    CLICKS = (4.5, 11.5, 18.5)              # when the camera goes off
    POSE = 1.6                              # the photographer says so this long before
    GRACE, OPEN = 0.25, 1.35                # who moves between these after the click is in the picture
    STILL = 2.6                             # slower than this is standing still

    def on(self, tw, props, moment):
        self.at = [moment + s for s in self.CLICKS]
        self.said, self.snapped, self.done = set(), set(), set()

    def run(self, tw, props, dt, moment):
        for k, at in enumerate(self.at):
            if k not in self.said and moment >= at - self.POSE:
                self.said.add(k)
                tw.say("pose", s=round(at - moment, 2), n=k + 1)
            if k not in self.snapped and moment >= at:
                self.snapped.add(k)
                tw.say("click", n=k + 1)
            if at + self.GRACE <= moment <= at + self.OPEN:
                for player in tw.everybody():
                    if (k, player.pid) in self.done or tw.frozen(player) or tw.speed_of(player) <= self.STILL:
                        continue
                    self.done.add((k, player.pid))
                    tw.say("snapped", id=player.pid, p=r2(player.pos))
                    if tw.is_hider(player):
                        tw.catch(player, 5.0)
                        tw.count("moved")
                    else:
                        tw.freeze(player, 2.2, "")
                        tw.count("seekers_moved")

    def close(self, moment: float) -> bool:
        """Is a click about to happen, or happening?"""
        return any(at - 0.7 <= moment <= at + self.OPEN + 0.1 for at in self.at)

    def hider(self, tw, brain, mind, moment):
        if self.close(moment) and tw.wits(brain, "freeze", 0.7):
            brain.waypoints = []
            tw.doing(brain, "holding still for the camera")
            return True
        return False

    seeker = hider


class Chairs(Slice):
    name, length = "chairs", 26.0
    ROOMS = 4

    def on(self, tw, props, moment):
        """Light four rooms: apart from each other, and none of them out of
        everybody's reach."""
        rooms = [r for r in tw.rooms if r["stop"]]
        self.rooms: List[Dict[str, Any]] = []
        best = 1e9
        for _ in range(14):
            pick = tw.rng.sample(rooms, min(self.ROOMS, len(rooms)))
            worst = max((min(math.dist(p.pos, r["stop"]) for r in pick) for p in props), default=0.0)
            crowded = min((math.dist(a["stop"], c["stop"]) for i, a in enumerate(pick) for c in pick[:i]), default=99.0)
            score = worst + max(0.0, 70.0 - crowded) * 2.0
            if score < best:
                best, self.rooms = score, pick
        return {"rooms": [r["name"] for r in self.rooms],
                "at": [[round(v, 1) for v in r["r"]] + r2(r["y"]) + r2(r["stop"]) for r in self.rooms]}

    def inside(self, tw, point) -> bool:
        room = tw.room_at(point)
        return room is not None and any(room is r for r in self.rooms)

    def off(self, tw, props, moment):
        out = [p for p in props if not self.inside(tw, p.pos)]
        for prop in out:
            tw.catch(prop, 6.0)
            tw.count("standing")
        tw.say("music", ids=[p.pid for p in out])

    def hider(self, tw, brain, mind, moment):
        p = brain.p
        if self.inside(tw, p.pos):
            if tw.once(brain, "sat"):           # in: be something in the nearest corner of it
                return tw.relocate(brain, ok=lambda h: self.inside(tw, h), within=60.0, doing="finding a chair in %s" % tw.place_name(p.pos))
            return False
        if not tw.wits(brain, "chairs", 0.75):
            return False
        spot = mind.get("spot")
        if spot is not None and spot < len(tw.w.hides) and self.inside(tw, tw.w.hides[spot]):
            return False                        # (on its way to one)
        if tw.relocate(brain, ok=lambda h: self.inside(tw, h), within=600.0, doing="running for a lit room"):
            return True
        room = min(self.rooms, key=lambda r: math.dist(r["stop"], p.pos), default=None)
        return room is not None and tw.go(brain, room["stop"], "running for %s" % room["name"])

    def look(self, tw, brain, point, name):
        return 70.0 if self.inside(tw, point) else 0.0

    def suspect(self, tw, prop):
        return 0.1 if tw.speed_of(prop) > 3.0 else 0.0


class Dip(Slice):
    name, length = "dip", 14.0

    def on(self, tw, props, moment):
        self.todo = [p.pid for p in props]
        self.quit = moment + 6.0
        self.dressed: Dict[int, float] = {}

    def run(self, tw, props, dt, moment):
        """Everybody gets something else; whoever there is no room for tries
        again with another prize."""
        if not self.todo or moment > self.quit:
            return
        prizes = sorted(tw.w.kinds)
        for pid in list(self.todo):
            prop = tw.player(pid)
            if prop is None or not tw.is_hider(prop):
                self.todo.remove(pid)
                continue
            key = tw.rng.choice(prizes)
            if key != tw.wearing(prop) and tw.become(prop, key):
                self.todo.remove(pid)
                self.dressed[pid] = moment
                tw.count("dipped")
                tw.say("dipped", id=pid, p=r2(prop.pos), what=key)

    def hider(self, tw, brain, mind, moment):
        """In the wrong place for a hair dryer: to where the hair dryers are."""
        p = brain.p
        if p.pid not in self.dressed or not tw.once(brain, "dip") or not tw.wits(brain, "dip", 0.6):
            return False
        key = tw.wearing(p)

        def belongs(h) -> bool:
            return any(e["k"] == key and abs(e["p"][1] - h[1]) < 3.0 for e in tw.props_near(h, 18.0))
        if belongs(p.pos):
            return False
        return tw.relocate(brain, ok=belongs, within=90.0, doing="looking for things like itself") or \
            tw.dress(brain, lambda k: k != key, within=14.0, doing="changing into something that belongs")

    def suspect(self, tw, prop):
        return 0.25 if prop.pid in self.dressed and tw.speed_of(prop) < 1.0 and not any(
            e["k"] == tw.wearing(prop) for e in tw.props_near(prop.pos, 18.0)) else 0.0

    def credit(self, tw, prop, moment):
        return moment - self.dressed.get(prop.pid, -99.0) < 12.0


class Lights(Slice):
    name, length = "lights", 25.0
    COUNT, SPEED, RADIUS, TALL = 5, 9.0, 8.5, 7.0
    MOVING = 2.6

    def on(self, tw, props, moment):
        self.spots = []
        for k in range(self.COUNT):
            near = tw.rng.choice(props).pos if props and k < 3 else None
            at = tw.roam(near, 60.0) if near is not None else tw.roam()
            self.spots.append(dict(tw.walker(at, self.SPEED), id=k, wait=0.0))

    def run(self, tw, props, dt, moment):
        for s in self.spots:
            if tw.step(s, dt):
                continue
            if s["wait"] <= 0.0:
                s["wait"] = moment + tw.rng.uniform(0.4, 1.6)
            elif moment > s["wait"]:
                s["wait"] = 0.0
                prey = tw.nearest(s["p"], [p for p in props if tw.rng.random() < 0.6], 120.0)
                tw.send(s, tw.roam(prey.pos, 14.0) if prey is not None else tw.roam(s["p"], 70.0))
        for prop in props:
            if tw.speed_of(prop) > self.MOVING and self.lit(prop.pos) and not tw.shown(prop):
                tw.catch(prop, 4.5)
                tw.count("spotted")
                tw.say("spotted", id=prop.pid, p=r2(prop.pos))

    def lit(self, point, more: float = 0.0) -> bool:
        return any(flat(s["p"], point) < self.RADIUS + more and abs(s["p"][1] - point[1]) < self.TALL for s in self.spots)

    def hider(self, tw, brain, mind, moment):
        if not mind.get("hidden") and self.lit(brain.p.pos, 3.0) and tw.wits(brain, "lights", 0.7):
            brain.waypoints = []
            tw.doing(brain, "standing very still in a spotlight")
            return True
        return False


class Car(Slice):
    name, length = "car", 22.0
    SPEED, HONK = 15.0, 9.0

    def on(self, tw, props, moment):
        self.car = dict(tw.walker(tw.roam(), self.SPEED), wait=0.0)
        self.met: Dict[int, float] = {}

    def run(self, tw, props, dt, moment):
        """It drives at the nearest hider it has not met, honks, and goes on."""
        car = self.car
        if not tw.step(car, dt) and moment > car["wait"]:
            prey = tw.nearest(car["p"], [p for p in props if moment - self.met.get(p.pid, -99.0) > 9.0])
            tw.send(car, prey.pos if prey is not None else tw.roam(car["p"], 80.0))
            car["wait"] = moment + 0.8
        for prop in props:
            if moment - self.met.get(prop.pid, -99.0) > 9.0 and math.dist(car["p"], prop.pos) < self.HONK:
                self.met[prop.pid] = moment
                car["path"], car["wait"] = [], moment + 1.6
                tw.popped[prop.pid] = moment
                tw.count("honks")
                tw.say("honk", p=r2(car["p"]))
                tw.lead(car["p"], 7.0, "honk")

    def credit(self, tw, prop, moment):
        return moment - tw.popped.get(prop.pid, -99.0) < 8.0


SLICES = {cls.name: cls for cls in (Grow, Shrink, Swap, Double, Freeze, Chairs, Dip, Lights, Car)}


@register
class Wheel(Twist):
    kind = "wheel"
    every, first = (28.0, 38.0), (22.0, 30.0)
    warning, length = 6.5, 24.0                 # the spin; what a slice lasts if it does not say
    award = ("Come On Down", "found %d hiders the Wheel gave away")
    welcome = ("Now and then the giant Wheel is spun, and whatever it lands on happens to every hider in the studio: "
               "they grow, shrink, trade places, or have to freeze. The screens say what.")
    knows = "A giant wheel is spun about once a minute and decides what happens to every hider: they grow, shrink, swap, or must hold still."
    leads = {"pop": ["heard a pop", "two just swapped", "something popped over there"], "honk": ["follow the toy car", "it honked at someone", "beep beep"],
             "wheel": ["the wheel got one", "the wheel gave one away"]}
    lead_names = {"pop": "pop", "honk": "honk", "wheel": "hider the Wheel gave away"}
    tests = (
        ("the Wheel lands on something every time", lambda c: c["goes"] > 0 and sum(c[k] for k in SLICES) >= c["goes"],
         lambda c: ", ".join("%s %d" % (k, c[k]) for k in SLICES if c[k])),
        ("the Wheel gives somebody away", lambda c: c["shown"] + c["credited"] > 0,
         lambda c: "%d shown up, %d finds credited, %d swaps, %d dipped" % (c["shown"], c["credited"], c["swaps"], c["dipped"])),
        ("everybody is their own size again after it", lambda c: c["stuck"] == 0, lambda c: "%d were not" % c["stuck"]),
    )

    # ---------------------------------------------------------------- round
    def setup(self, area, extra, points):
        self.bag: List[str] = []
        self.slice: Slice = Slice()
        self.stop_at = 0                        # the slot it stopped at, 0 to 15 (16: the sliver)
        self.caught: Dict[int, float] = {}
        self.here: List[int] = []
        self.loud: Dict[int, float] = {}
        self.popped: Dict[int, float] = {}
        self.sized_at = 0.0
        self.tidy = 0.0                         # by when everybody ought to be their own size

    def spin(self, props) -> str:
        """What it will land on: every slice comes up before any comes twice."""
        if self.rng.random() < SLIVER_ODDS:
            self.stop_at = SLIVER
            return "car"
        if not self.bag:
            self.bag = list(ROUND)
            self.rng.shuffle(self.bag)
        for i, name in enumerate(self.bag):
            if name != "swap" or len(props) >= 2:
                self.bag.pop(i)
                break
        else:
            self.bag, name = [], "dip"
        self.stop_at = ROUND.index(name) + 8 * self.rng.randrange(2)
        return name

    def warn(self, props, moment):
        name = self.spin(props)
        self.slice = SLICES[name]()
        self.caught = {}
        self.here = [p.pid for p in props]
        return {"slice": name, "slot": self.stop_at, "turns": self.rng.randint(4, 6)}

    def on(self, props, moment):
        self.count(self.slice.name)
        self.lasts(self.slice.length)
        self.event("pp_wheel", slice=self.slice.name)
        out = {"slice": self.slice.name, "slot": self.stop_at}
        out.update(self.slice.on(self, props, moment) or {})
        return out

    def run(self, props, dt, moment):
        self.slice.run(self, props, dt, moment)

    def off(self, props, moment):
        self.slice.off(self, props, moment)
        self.tidy = moment + 12.0
        # whoever sat it out without being given away has something to show for it
        for prop in props:
            if prop.pid in self.here and prop.pid not in self.caught:
                self.badge(prop, "pp_lucky")

    def tick(self, props, dt, moment):
        """Everybody the size the slice says, or on the way back to their own
        (there is not always room at once)."""
        if moment < self.sized_at:
            return
        self.sized_at = moment + 0.25
        want = (self.slice.size or 1.0) if self.phase == "on" else 1.0
        for prop in props:
            if abs(self.grown(prop) - want) > 0.02:
                self.resize(prop, want)
        if self.tidy and moment > self.tidy:
            self.tidy = 0.0
            if self.phase != "on":
                self.count("stuck", sum(1 for p in props if abs(self.grown(p) - 1.0) > 0.05))

    # --------------------------------------------------------------- people
    @staticmethod
    def grown(prop) -> float:
        """How many times its own size a hider is."""
        return float(prop.extra.get("pp_size") or 1.0)

    def catch(self, prop, seconds: float) -> None:
        self.caught[prop.pid] = self.now
        self.show_up(prop, seconds)

    def left(self, player):
        for book in (self.caught, self.loud, self.popped):
            book.pop(player.pid, None)

    def taunted(self, prop, worth):
        if self.phase == "on" and self.slice.name == "double":
            self.loud[prop.pid] = self.now
            self.count("loud")
            self.say("squeal", id=prop.pid, p=r2(prop.pos), n=worth * 2)
            self.lead(prop.pos, 2.5, "taunt")
            return worth * 2
        return worth

    def move_scale(self, player):
        if self.phase == "on" and self.slice.speed != 1.0 and self.is_hider(player):
            return self.slice.speed
        return None

    def credit(self, prop, moment):
        return self.phase == "on" and self.slice.credit(self, prop, moment)

    # -------------------------------------------------------------- clients
    def snapshot(self):
        if self.phase != "on":
            return None
        if isinstance(self.slice, Lights):
            return {"l": [[s["id"]] + r2(s["p"], 1) for s in self.slice.spots]}
        if isinstance(self.slice, Car):
            car = self.slice.car
            return {"c": r2(car["p"], 1) + [round(car["yaw"], 2)]}
        return None

    def me(self, player):
        if self.phase != "on" or not self.is_hider(player):
            return {}
        if isinstance(self.slice, Chairs):
            return {"sat": 1 if self.slice.inside(self, player.pos) else 0}
        if isinstance(self.slice, Lights) and self.slice.lit(player.pos):
            return {"lit": 1}
        return {}

    # ----------------------------------------------------------------- bots
    def bot_job(self, brain, mind, moment):
        return self.phase == "on" and bool(self.slice.hider(self, brain, mind, moment))

    def bot_seek(self, brain, mind, moment):
        return self.phase == "on" and bool(self.slice.seeker(self, brain, mind, moment))

    def bot_look(self, brain, point, name):
        return self.slice.look(self, brain, point, name) if self.phase == "on" else 0.0

    def bot_suspect(self, prop):
        return self.slice.suspect(self, prop) if self.phase == "on" else 0.0

    def bot_spot(self, spot):
        """While rooms are lit, a hiding place in the dark is a poor one."""
        if self.phase == "on" and isinstance(self.slice, Chairs):
            return 25.0 if self.slice.inside(self, spot) else -60.0
        return 0.0

    def context(self, player=None):
        if self.phase == "warn":
            return ["The giant Wheel is spinning."]
        if self.phase == "on":
            return ["The Wheel landed on %s." % self.slice.name.upper()]
        return []
