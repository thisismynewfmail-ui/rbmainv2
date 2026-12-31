"""House rules: what a newer place of Whodunit's does to its guests.

The first twelve places' twists are methods of the world
(app/game/worlds/whodunit.py, ``_tw_<kind>_<stage>``).  A place built since
keeps its twist, and whatever else is particular to it -- a lift, a bell rope,
a lantern to be carried, a door that locks -- in a module of its own here::

    app/game/worlds/areas/whodunit/<place>.py

        from . import HouseRules


        class Rules(HouseRules):
            DARK = True

            def start(self, moment): ...
            def tick(self, playing, moment, dt): ...

The world finds it by the place's name when a case is set up there, and makes
a fresh ``Rules`` for every case: what it keeps on itself is that case's and no
other's, and a place that has no module plays by the world's rules as they are.

**What it is asked.**  Every method of :class:`HouseRules` down to "to work
with" is a question the world puts to the place, and each has an answer
already (nothing happens; or, where the place's ``extra["twist"]`` names one of
the world's own twists, what that twist does), so a place writes only the ones
it means.  One that throws is noted the way a tick stage that throws is, which
fails the tests, and the case goes on without it.

**What it has to work with** is the second half of the class: who is about and
where they are, shoving, holding and moving them, the place's switchable
solids, telling the players' screens (the place's own script hears it), and the
bots' legs.  The floors of the map's that move (``common.ride``: a hoist, a
gondola) are in ``self.rides`` and look after themselves (_rides.py).

Positions are the world's.  The place's map module lays itself out round
nought, so its constants come through :meth:`HouseRules.at` and
:meth:`HouseRules.box`.  Time is ``self.now()``, never the clock on the wall:
the tests wind it.
"""
from __future__ import annotations

import importlib
import math
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .... import instance as engine
from . import _rides

FAR = 1e9


class HouseRules:
    """One case at a place that has rules of its own."""

    #: nobody sees far while the twist is on (24 units, not 70): the lights are
    #: out, there is fog, sand, smoke.  :meth:`sight` can say otherwise of
    #: anybody in particular.
    DARK = False

    def __init__(self, world: Any) -> None:
        self.w = world
        self.rng = world.rng
        self.extra: Dict[str, Any] = world.area.get("extra") or {}
        #: the map's moving floors by name (``common.ride``)
        self.rides: Dict[str, _rides.Ride] = _rides.of(self)

    def kind(self, stage: str, *args: Any) -> Any:
        """What the world's own twist of this name does at ``stage``, for a
        place that uses one of the first twelve's ("storm", "masks", "raid",
        "turbulence"...) and adds to it."""
        return self.w._kind_hook(stage, *args)

    # =============================================================== the case
    def reset(self) -> None:
        """A case is being set up: before the roles are dealt."""
        self.kind("reset")

    def live(self, moment: float) -> None:
        """The countdown is over."""

    def every(self, playing: List[Any], moment: float, dt: float) -> None:
        """Twenty times a second all through the case, twist or no twist:
        where a lift, a tide or a wandering lantern lives."""

    def over(self, winner: str) -> None:
        """The case is closed ("murderer" or "innocents"); a twist that was
        still on has just been ended."""

    # ============================================================== the twist
    # when it comes is the map's to say: extra["twist_every"] = [least, most]
    # seconds between, "twist_for" how long, "twist_warn" how much warning
    def warn(self, moment: float) -> None:
        """The warning has gone out (``twist_warn`` seconds to go)."""
        self.kind("warn", moment)

    def start(self, moment: float) -> None:
        """It begins."""
        self.kind("start", moment)

    def tick(self, playing: List[Any], moment: float, dt: float) -> None:
        """Twenty times a second while it is on."""
        self.kind("tick", playing, moment, dt)

    def end(self, moment: float) -> None:
        """It is over, or the case is: put everything back."""
        self.kind("end", moment)

    def murder(self, murderer: Any, victim: Any) -> None:
        """Somebody was murdered while it was on."""
        self.kind("murder", murderer, victim)

    def caught(self, shooter: Any, murderer: Any) -> None:
        """The murderer was shot while it was on.  (That counts towards the
        Plot Twist badge by itself; :meth:`feat` is for anything else worth
        one.)"""
        self.kind("caught", shooter, murderer)

    # ============================================================ the guests
    # asked all through the case; None (or False) leaves things as they are,
    # and ``self.on`` says whether the twist is
    def sight(self, a: Sequence[float], b: Sequence[float]) -> Optional[float]:
        """How far somebody at ``a`` can make out somebody at ``b``: 70 by
        rights, 24 in the dark, 120 for somebody lit up.  Witnesses, bots and
        a murderer looking over a shoulder all go by it."""
        return self.kind("sight", a, b) if self.on else None

    def move(self, player: Any) -> Optional[float]:
        """How fast they go (1 is as usual).  A person's own browser moves
        them, so the place's script says the same (``moveScale``)."""
        return self.kind("move", player) if self.on else None

    def held(self, player: Any) -> bool:
        """Held where they stand (:meth:`hold` does it for a time)."""
        return False

    def jump(self, player: Any) -> bool:
        """False: they may not jump (the script's ``canJump`` says it too)."""
        return True

    def gravity(self, player: Any) -> Optional[float]:
        """How hard the ground pulls on a bot (the script's ``gravityScale``
        for a person), on top of the map's own ``gravity``."""
        return None

    def masked(self) -> bool:
        """Nobody can tell who anybody is: every face the same."""
        return False

    def guard(self, murderer: Any, victim: Any) -> bool:
        """The knife cannot touch ``victim`` just now.  Only a question --
        the bots ask it before they pick somebody -- so change nothing here."""
        return False

    def spared(self, murderer: Any, victim: Any) -> None:
        """A blow :meth:`guard` turned aside."""
        self.say("spared", id=victim.pid, by=murderer.pid)

    def down(self, victim: Any, weapon: str) -> None:
        """Somebody is dead, whoever or whatever did it."""

    def clue(self, player: Any, burned: bool) -> None:
        """Somebody picked a clue up (a murderer burns it)."""

    def use(self, player: Any) -> None:
        """They pressed E."""

    def act(self, player: Any, kind: str, message: Dict[str, Any]) -> None:
        """Something the place's own script sent (``api.send(kind, data)``).
        It comes from a browser: believe none of it."""

    # ========================================================= what is shown
    def snap(self, out: Dict[str, Any]) -> None:
        """Whatever moves, twenty times a second: put short keys of your own
        in ``out`` (the script's ``snapshot``, and ``ctx.snap()`` for rigs)."""
        self.kind("snap", out)

    def state(self) -> Any:
        """Whatever changes seldom, once a second and to whoever joins: a
        small dict (the script's ``state``, ``ctx.place()`` for rigs)."""
        return None

    def me(self, player: Any, out: Dict[str, Any]) -> None:
        """This player's own, four times a second when it changes (the
        script's ``me``)."""

    def ready(self, player: Any) -> None:
        """Somebody's screen is up, perhaps in the middle of a case: tell
        them what ``state`` does not."""

    # =============================================================== the bots
    def bot(self, brain: Any, role: str) -> bool:
        """A bot's whole turn, a few times a second.  True takes it; False
        leaves the bot to its role ("murderer", "detective", "hero",
        "innocent")."""
        return bool(self.kind("bot", brain, role))

    def closed(self, pos: Sequence[float]) -> bool:
        """No bot should set out for ``pos`` just now, and no clue turn up
        there: the water is over it, the door to it is locked."""
        return False

    def context(self) -> List[str]:
        """Lines the bots' chat knows the place by."""
        return []

    # ============================================================== the tests
    @classmethod
    def selftest(cls, world: Any, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        """More for a test run to check: (what, whether, detail).  Count
        things with :meth:`count` as they happen and look them up here with
        ``world.counts.get("<place>.<what>", 0)``."""
        return []

    # ######################################################### to work with
    def now(self) -> float:
        return engine.now()

    @property
    def on(self) -> bool:
        """The twist is on."""
        return bool(self.w.twist.get("on"))

    @property
    def warned(self) -> bool:
        """The twist is on its way: the warning is out."""
        return self.w.twist_warning()

    @property
    def left(self) -> float:
        """Seconds of the twist to go."""
        return max(0.0, self.w.twist.get("until", 0.0) - self.now()) if self.on else 0.0

    # ----------------------------------------------------------------- where
    def at(self, x: float, y: float, z: float) -> List[float]:
        """A point of the map module's, in the world."""
        c = self.w.area["centre"]
        return [x + c[0], y, z + c[2]]

    def local(self, pos: Sequence[float]) -> List[float]:
        """And back."""
        c = self.w.area["centre"]
        return [pos[0] - c[0], pos[1], pos[2] - c[2]]

    def box(self, x0: float, x1: float, z0: float, z1: float, y0: float = -FAR, y1: float = FAR
            ) -> Tuple[float, ...]:
        """A box of the map module's, in the world, for :meth:`within`."""
        c = self.w.area["centre"]
        return (x0 + c[0], x1 + c[0], z0 + c[2], z1 + c[2], y0, y1)

    @staticmethod
    def within(pos: Sequence[float], box: Sequence[float]) -> bool:
        """Is ``pos`` (somebody's feet) in the box?"""
        return box[0] <= pos[0] <= box[1] and box[2] <= pos[2] <= box[3] and box[4] <= pos[1] <= box[5]

    def sheltered(self, pos: Sequence[float]) -> bool:
        """Indoors, or wherever ``extra["shelter"]`` says it is safe: a list
        of world boxes [x0, x1, z0, z1, y0, y1]."""
        return self.w._sheltered(pos)

    def marks(self, kind: str) -> List[Dict[str, Any]]:
        """The map's marks of a kind (``b.mark(kind, x, y, z, **more)``)."""
        return self.w.marks.get(kind) or []

    # ------------------------------------------------------------------- who
    def guests(self) -> List[Any]:
        """Everybody still in the case."""
        return self.w.playing()

    def near(self, pos: Sequence[float], reach: float, besides: Any = None) -> List[Any]:
        """Whoever is within ``reach``, nearest first."""
        found = [(math.dist(p.pos, pos), p.pid, p) for p in self.guests() if p is not besides]
        return [p for d, _pid, p in sorted(found, key=lambda f: f[:2]) if d < reach]

    def is_bot(self, player: Any) -> bool:
        return player.brain is not None

    # ------------------------------------------------------ doing things to them
    def shove(self, player: Any, vx: float, vz: float, vy: float = 0.0, hold: float = 0.35) -> None:
        """A knock: units a second.  30 throws somebody a few strides, 12 is a
        nudge; ``vy`` takes a person off their feet.  A bot's body drifts for
        ``hold`` seconds instead (and never over an edge)."""
        self.w.push(player, vx, vz, vy=vy, hold=hold)

    def hold(self, player: Any, seconds: float) -> None:
        """Stop them where they are for a while."""
        player.extra["wd_held"] = self.now() + seconds

    def free(self, player: Any) -> None:
        player.extra.pop("wd_held", None)

    def carry(self, player: Any, pos: Sequence[float], yaw: Optional[float] = None) -> None:
        """Put them somewhere else at once: through the trapdoor, down the
        laundry chute.  Somewhere with floor under it and room to stand."""
        for ride in self.rides.values():
            ride.drop(player)
        self.w.teleport(player, pos, yaw)

    def strike(self, player: Any, what: str) -> None:
        """The place kills them ("a fall down the well" is what the feed
        says)."""
        self.w.apply_damage(player, None, engine.MAX_HEALTH * 3, what)

    def switch(self, key: str, on: bool) -> None:
        """One of the map's switchable solids (``b.dynamic(key, parts, on)``)
        there or gone.  They go back as the map has them for every case."""
        self.w.set_dynamic(key, on)

    # --------------------------------------------------------------- telling
    def say(self, what: str, besides: Any = None, **data: Any) -> None:
        """Tell everybody's screen: the script's ``message({what: ...})``, and
        a rig's ``event('tw', msg)``."""
        self.w.broadcast(dict(data, t="wdx", k="tw", what=what),
                         exclude=besides.pid if besides is not None else None)

    def tell(self, player: Any, what: str, **data: Any) -> None:
        """Tell one player's screen."""
        player.send(dict(data, t="wdx", k="tw", what=what))

    def announce(self) -> None:
        """Send :meth:`state` out now rather than on the second."""
        self.w._broadcast_state()

    def event(self, kind: str, by: Any = None, **more: Any) -> None:
        """Something for the bots to talk about: one of the card's SPEECH
        kinds (at most one of a kind every five seconds)."""
        self.w._event(kind, by, "", **more)

    def place_of(self, pos: Sequence[float]) -> str:
        """The name of the room ``pos`` is in."""
        return self.w._place(pos)

    def feat(self, player: Any, times: int = 1) -> None:
        """Something the Plot Twist badge should count."""
        self.w.badge(player, "wd_twists", times)

    def count(self, what: str, times: int = 1) -> int:
        """Keep count of something, for :meth:`selftest`."""
        key = "%s.%s" % (self.w.area_id, what)
        self.w.counts[key] = self.w.counts.get(key, 0) + times
        return self.w.counts[key]

    # --------------------------------------------------------- the bots' legs
    def mind(self, brain: Any) -> Dict[str, Any]:
        """What this bot is keeping in mind; it is wiped for every case."""
        return self.w._mind(brain.p)

    def once(self, brain: Any, about: str, make: Callable[[], Any]) -> Any:
        """What this bot has decided ``about`` something, decided the first
        time it is asked and kept till the next twist: a bot that made up its
        mind afresh every think would dither."""
        mind = self.mind(brain)
        key = "house_%s" % about
        held = mind.get(key)
        if held is None or held[0] != self.w.counts["twists"]:
            held = mind[key] = (self.w.counts["twists"], make())
        return held[1]

    def can_reach(self, pos: Sequence[float]) -> bool:
        """The bots' graph has floor there (and the place is not shut)."""
        return self.w._reachable(pos)

    def nearest(self, brain: Any, kind: str = "roam",
                test: Optional[Callable[[Sequence[float]], bool]] = None) -> Optional[List[float]]:
        """The nearest mark of a kind this bot can reach that passes
        ``test``; another floor is a long way."""
        here = brain.p.pos
        found = [m["p"] for m in self.marks(kind) if (test is None or test(m["p"])) and self.can_reach(m["p"])]
        if not found:
            return None
        return list(min(found, key=lambda q: math.dist(q, here) + abs(q[1] - here[1]) * 2.0))

    def there(self, brain: Any, pos: Sequence[float], reach: float = 3.0) -> bool:
        here = brain.p.pos
        return math.hypot(here[0] - pos[0], here[2] - pos[2]) < reach and abs(here[1] - pos[1]) < 3.0

    def go(self, brain: Any, pos: Sequence[float], doing: str = "") -> bool:
        """Walk this bot to ``pos``, by the stairs if it is on another floor;
        True once it is there.  ``doing`` is what the Bots Zone and its chat
        say it is up to."""
        if self.there(brain, pos):
            return True
        self.w._go(brain, pos, "house%d_%d" % (int(pos[0] * 3), int(pos[2] * 3)))
        if doing:
            self.w.doing(brain, doing)
        return False

    def wait(self, brain: Any, doing: str = "", at: Any = None, still: bool = False) -> None:
        """Stop where it is, looking round the room (or at ``at``: a point,
        or somebody), shifting its feet unless it is to keep ``still``."""
        p, moment, mind = brain.p, self.now(), self.mind(brain)
        if still or (brain.waypoints and math.dist(brain.waypoints[-1], p.pos) > 5.0):
            brain.waypoints = []            # (a step or two about the room it may finish)
        point = getattr(at, "pos", at)
        if point is None:
            self.w._look_round(brain, mind, moment)
        else:
            brain.look_yaw = math.atan2(point[0] - p.pos[0], point[2] - p.pos[2])
        if not still:
            self.w._fidget(brain, mind, moment)
        if doing:
            self.w.doing(brain, doing)

    def go_in(self, brain: Any, role: str, doing: str, lines: Sequence[str] = (), nerves: float = 0.45
              ) -> bool:
        """The turn of a bot caught outside :meth:`sheltered` when the weather
        turns: in to the nearest room that is, saying so; the nervous then
        stay put till it is over.  (A murderer out there alone with somebody
        may stay.)  True when it took the turn."""
        p, mind = brain.p, self.mind(brain)
        if not self.sheltered(p.pos):
            if role == "murderer" and mind.get("victim") and brain.rng.random() < 0.6:
                return False
            inside = self.once(brain, "inside", lambda: self.nearest(brain, "roam", self.sheltered))
            if inside is None:
                return False
            self.go(brain, inside, doing)
            if lines:
                self.shout(brain, lines, "inside")
            return True
        if self.on and role != "murderer" and \
                (brain.t("jumpy", 0.2) > nerves or mind.get("style") == "wallflower"):
            self.wait(brain, "sitting it out")
            return True
        return False

    def shout(self, brain: Any, lines: Sequence[str], about: str, chance: float = 0.3, every: float = 60.0
              ) -> bool:
        """A line in quick chat, now and then."""
        return self.w.callout(brain, lines, about, chance=chance, every=every)


    # ------------------------------------------------- the floors that move
    # (the world's to call: a place with its own ``every``, ``state`` or
    # ``bot`` need not remember them)
    def drive(self, playing: List[Any], moment: float) -> None:
        if [ride for ride in self.rides.values() if ride.step(playing, moment)]:
            self.announce()

    def riding(self) -> Dict[str, Any]:
        moment = self.now()
        return {key: ride.state(moment) for key, ride in self.rides.items()}

    def carries(self, brain: Any) -> bool:
        moment = self.now()
        return any([ride.carries(brain, moment) for ride in self.rides.values()])

    def aboard(self, player: Any) -> bool:
        return any(player.pid in ride.riders for ride in self.rides.values())

    def fancies(self, brain: Any, role: str) -> bool:
        """A bot with nothing better to do takes a ride now and then (the
        map says how often: ``whim``), and sees the trip through."""
        p, moment, mind = brain.p, self.now(), self.mind(brain)
        for ride in self.rides.values():
            if p.pid in ride.trips:
                if self.w.prime_suspect(p)[1] >= 0.7:
                    ride.drop(p)                     # somebody to run from
                    return False
                return ride.take(brain)
        if role != "innocent" or moment < mind.setdefault("ride_at", moment + brain.rng.uniform(4.0, 30.0)):
            return False
        mind["ride_at"] = moment + brain.rng.uniform(18.0, 34.0)
        for ride in self.rides.values():
            if brain.rng.random() < ride.whim and self.w.prime_suspect(p)[1] < 0.5 and \
                    any(math.dist(land, p.pos) < 50.0 and abs(land[1] - p.pos[1]) < 3.0 for land in ride.lands):
                return ride.take(brain)
        return False


# =================================================================== finding
def load(world: Any) -> Optional[HouseRules]:
    """The rules of the place ``world`` is playing in, made for the case about
    to start there; None for a place that brings none.  (One whose map has a
    floor that moves and nothing else of its own gets the plain ones.)"""
    name = "%s.%s" % (__name__, world.area_id)
    rules = HouseRules
    try:
        rules = importlib.import_module(name).Rules
    except ModuleNotFoundError as exc:
        if exc.name != name:
            raise
        if not (world.area.get("extra") or {}).get("rides"):
            return None
    world.__dict__.setdefault("houses", {})[world.area_id] = rules
    return rules(world)


def selftests(world: Any, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
    """What the newer places a test run came to ask of it."""
    rows: List[Tuple[str, bool, Any]] = []
    for area_id, rules in sorted((getattr(world, "houses", None) or {}).items()):
        area = world.areas[area_id]
        times = world.counts.get("%s.twists" % area_id, 0)
        if (area.get("extra") or {}).get("twist"):
            rows.append(("%s: its twist comes round" % area_id, times >= 1, times))
        if (area.get("extra") or {}).get("rides"):
            rode = world.counts.get("%s.rode" % area_id, 0)
            rows.append(("%s: the bots ride what there is to ride" % area_id, rode >= 1, rode))
        rows += [("%s: %s" % (area_id, what), bool(ok), detail)
                 for what, ok, detail in rules.selftest(world, result) or []]
    return rows
