"""The rules Prop Panic's newer places bring with them: a module per place,
named after it.

A place's own rules are one class called ``RULES``, a :class:`Place`.  The
world (app/game/worlds/prop_panic.py) finds the module by the place's id the
first time a round is set up there -- never when the game starts, and never
for any other place -- and makes a fresh ``RULES`` for every round.  A place
with no module here plays by the world's rules as they are (and may still
name one of the first twelve places' twists in its ``extra["twist"]``).

**The twist goes by the place's id.**  It is what the client's half is
registered under (``PropPanic.twist('<id>', {...})`` in the place's own
script), what a reveal says it was for, and what its speech event is called
(``pp_<id>``), so no two places ever want the same name.

**Most twists are a cycle**: quiet for a while, a warning everybody sees and
hears coming, then the thing itself.  Say so in ``CYCLE`` and the world runs
the clock, tells the clients, shows it on the HUD and to whoever joins in the
middle of it, and calls ``warn``, ``warning``, ``start``, ``during`` and
``end``.  A twist that is always about its business (a cat, a searchlight)
leaves ``CYCLE`` alone and does it in ``tick``.

Every hook is asked with ``props``, the hiders still standing, and
``moment``, the time (``engine.now()``: the tests wind it), and then whatever
it is about.  A hook that throws is logged and skipped; the round goes on.

The least a twist needs is to give hiders away for a reason they could have
done something about (``reveal``), and the bots of both sides knowing it:
``bot`` (a hider in its place hears the warning), ``spot`` (is this a good
place to hide *here*?), ``hold`` (a hider still on its way), ``sus`` (does
this one look odd now?) and ``seek`` (a seeker with nothing better to do).
"""
from __future__ import annotations

import importlib
import math
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from .... import instance as engine

Pos = Sequence[float]


def rules_for(world, area_id: str) -> Optional["Place"]:
    """The place's own rules for a round, or None for a place that has none.
    What its class says about itself is filed where the world keeps the first
    twelve places' (the cycle's clock, what a newcomer is told, what a seeking
    bot says)."""
    name = "%s.%s" % (__name__, area_id)
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as exc:
        # (only the module itself may be missing: something it imports that
        # is not there is a mistake, and says so)
        if exc.name != name:
            raise
        return None
    from ... import prop_panic as rules
    cls = module.RULES
    if area_id == "blackout" or area_id in rules.BADGED or \
            area_id in rules.LEAD_LINES and area_id not in rules.LEAD_DOING:
        raise ValueError("%r already means something here: one of the first places' twists, or a "
                         "noise the bots go after" % area_id)
    if cls.CYCLE:
        rules.CYCLES[area_id] = cls.CYCLE
    rules.TWIST_TEXT[area_id] = tuple(cls.TEXT)
    rules.LEAD_LINES.setdefault(area_id, ["over there", "something gave it away", "that one"])
    rules.LEAD_DOING.setdefault(area_id, "commotion")
    for why, (lines, doing) in cls.LEADS.items():
        why = area_id + ("_" + why if why else "")
        rules.LEAD_LINES[why], rules.LEAD_DOING[why] = list(lines), doing
    return cls(world)


class Route:
    """A way through the place that something goes along -- a cart, a
    procession, a flood -- given as points in world coordinates (what
    ``b.at`` made of them on the map's ``extra``)."""

    def __init__(self, points: Sequence[Pos]):
        pts = [[float(v) for v in p] for p in points]
        self.points = pts
        self.legs: List[Tuple[List[float], List[float], float]] = []
        for a, b in zip(pts, pts[1:]):
            d = math.hypot(b[0] - a[0], b[2] - a[2])
            if d > 1e-6:
                self.legs.append((a, b, d))
        self.length = sum(leg[2] for leg in self.legs)

    def pose(self, s: float) -> Optional[Tuple[List[float], float]]:
        """Where something is ``s`` along it, and the way it faces; None past
        the end."""
        for a, b, d in self.legs:
            if s <= d:
                u = max(0.0, s) / d
                return ([a[i] + (b[i] - a[i]) * u for i in range(3)],
                        math.atan2(b[0] - a[0], b[2] - a[2]))
            s -= d
        return None

    def near(self, pos: Pos, reach: float, dy: float = 6.0) -> bool:
        """Is ``pos`` within ``reach`` of any of it (and on its level)?"""
        for a, b, d in self.legs:
            ux, uz = (b[0] - a[0]) / d, (b[2] - a[2]) / d
            t = max(0.0, min(d, (pos[0] - a[0]) * ux + (pos[2] - a[2]) * uz))
            y = a[1] + (b[1] - a[1]) * t / d
            if abs(pos[1] - y) <= dy and \
                    math.hypot(pos[0] - (a[0] + ux * t), pos[2] - (a[2] + uz * t)) <= reach:
                return True
        return False


class Place:
    #: ((quiet from, to), warning, length) in seconds; None for no cycle
    CYCLE: Optional[Tuple[Tuple[float, float], float, float]] = None
    #: (what somebody arriving is told about it, what a bot knows of it)
    TEXT: Tuple[str, str] = ("", "")
    #: the seekers' bots go after whoever is revealed.  By the reason ("" for
    #: the plain ``reveal(prop)``): (what they say, what they are "following")
    LEADS: Dict[str, Tuple[List[str], str]] = {}
    #: the names of its own attributes that hold a moment in time (the next
    #: bell, say): they wait, as the round does, while nobody real is in it
    HELD: Tuple[str, ...] = ()

    def __init__(self, world):
        self.w = world
        self.kind: str = world.area_id
        self.area: Dict[str, Any] = world.area
        #: what the map module put in ``b.extra`` (world coordinates)
        self.extra: Dict[str, Any] = world.area.get("extra") or {}
        self.rng = world.rng
        centre = world.area.get("centre") or [0.0, 0.0, 0.0]
        self.ox, self.oz = float(centre[0]), float(centre[2])
        self._known: Dict[Any, Any] = {}

    # ================================================== the cycle's moments
    def setup(self, props: List[Any], moment: float) -> None:
        """A round is being set up here (nobody is in it yet)."""

    def warn(self, props: List[Any], moment: float) -> None:
        """The warning begins.  Decide what is coming, ``show`` the clients
        what they need to draw it, and tell the bots' chat (``event``)."""
        self.event()

    def warning(self, props: List[Any], moment: float, dt: float) -> None:
        """Every tick of the warning."""

    def start(self, props: List[Any], moment: float) -> None:
        """The thing itself begins."""

    def during(self, props: List[Any], moment: float, dt: float) -> None:
        """Every tick of it."""

    def end(self, props: List[Any], moment: float) -> None:
        """It is over -- its time is up, or the round is: put back whatever
        was changed."""

    # ================================================= the rest of the round
    def live(self, props: List[Any], moment: float) -> None:
        """The countdown is over and the seekers are out."""

    def tick(self, props: List[Any], moment: float, dt: float) -> None:
        """Every tick of the round, whatever the cycle is doing."""

    def over(self, props: List[Any], moment: float, winner: str) -> None:
        """The round is decided (``props``: who is still standing)."""

    # ============================================================ the players
    def use(self, player, message: Dict[str, Any]) -> bool:
        """E, pressed by anybody: True if it was for something of the place's
        own (a lever, a gong).  A hider's E is otherwise a new disguise."""
        return False

    def act(self, player, what: str, message: Dict[str, Any]) -> None:
        """Anything else the place's half on the client asks for: what it
        gave ``api.send(what, {...})``.  Believe none of it: a client can say
        anything."""

    def spawned(self, player) -> None:
        """Somebody has come in for the round (``self.w.is_prop(player)``)."""

    def tools(self, role: str) -> List[Dict[str, Any]]:
        """Up to two things more in the hands of a "prop" (a hider) or a
        "hunter", after their usual three: a list of ``tool(...)``s."""
        return []

    def fired(self, player, tool: str, origin: Pos, direction: Pos) -> None:
        """One of ``tools`` used: by its key, from where and which way."""

    def found(self, killer, victim) -> None:
        """A hider was found (``killer`` may be None)."""

    def taunted(self, prop) -> None:
        pass

    def popped(self, hunter, what: str, thing: Any, end: Pos) -> None:
        """A shot landed at ``end`` on a "prop" (a hider), a "decoy", some
        "decor" or "" (the wall); ``thing`` is it."""

    def speed(self, player) -> float:
        """How fast this player may go, times the usual.  The client's half
        (``moveScale``) must say the same, or people are pulled back."""
        return 1.0

    def gravity(self, player) -> Optional[float]:
        """How hard the ground pulls at this player's body, times the usual;
        None leaves it alone.  (The client's half: ``gravity``.)"""
        return None

    def push(self, player) -> Optional[Tuple[float, float]]:
        """A drift (vx, vz) on a *bot's* body this tick: a wind, a belt.  A
        person's own client does it to them (``afterStep``)."""
        return None

    # =================================================== what clients are told
    def snap(self, props: List[Any], moment: float) -> Optional[Dict[str, Any]]:
        """Something that moves, for every snapshot (twenty a second), under
        a key of its own: it reaches the client's ``snapshot(ax)``."""
        return None

    def state(self, props: List[Any], moment: float) -> Optional[Dict[str, Any]]:
        """What the HUD, and whoever has just joined, should know (sent every
        second): it reaches the client's ``hud(state)`` and ``join(state)``.
        What was given to ``show`` is in there already."""
        return None

    def me(self, player) -> Optional[Dict[str, Any]]:
        """What this one player should know: ``api.me().place`` there."""
        return None

    # =============================================================== the bots
    def spot(self, props: List[Any], moment: float, spot: Pos) -> float:
        """How good a hiding place this is *here*: added to its score when a
        bot picks one (they run from 0 to about 60, a teammate of a seeker
        close by costs 50).  Asked of every place each time: work it out once
        with ``known``."""
        return 0.0

    def bot(self, props: List[Any], moment: float, brain, mind: Dict[str, Any]) -> bool:
        """A hider sitting in its place, several times a second.  True if it
        did something about the twist (``run_to``, ``change``) and should
        leave everything else alone for now."""
        return False

    def hold(self, props: List[Any], moment: float, brain, mind: Dict[str, Any]) -> bool:
        """A hider still on its way: True stops it where it is."""
        return False

    def sus(self, props: List[Any], moment: float, prop) -> float:
        """How much odder this hider looks to a seeker just now: added to the
        chance (0.35 for one that is moving, 0.7 for one revealed)."""
        return 0.0

    def seek(self, props: List[Any], moment: float, brain, mind: Dict[str, Any]) -> bool:
        """A seeker with nobody suspicious in front of it, before it follows a
        noise or searches a room: True if it has something of the place's own
        to do (``send`` it to the lever)."""
        return False

    def credit(self, props: List[Any], moment: float, victim) -> bool:
        """Did the twist give this one away, though nothing ``reveal``-ed it
        (a trail followed, a thing out of place)?  Then the find counts
        towards the badge as well."""
        return False

    def awards(self) -> List[str]:
        """Lines of its own for the results card ("Pie Eyed: Fox ...")."""
        return []

    def selftest(self, observations: List[Dict[str, Any]]) -> List[Tuple[str, bool, Any]]:
        """Anything more the headless tests should check: (name, ok, what was
        seen)."""
        return []

    # ================================================================ helpers
    # ---- the clock
    def now(self) -> float:
        return engine.now()

    def on(self) -> bool:
        return self.w.tw_on()

    def warned(self) -> bool:
        return self.w.tw_warning()

    def left(self) -> float:
        """Seconds until this phase of the cycle is over."""
        return max(0.0, float(self.w.tw.get("until", 0.0)) - engine.now())

    def lasts(self, seconds: float) -> None:
        """How long the thing itself will last this time (say so in ``warn``)."""
        self.w.tw["length"] = float(seconds)

    def finish(self) -> None:
        """Over early: the cart is home, the last bell has gone."""
        self.w.tw["until"] = engine.now()

    def trigger(self) -> bool:
        """Set the warning off now (somebody pulled the lever); False when it
        is already on its way."""
        if self.w.tw.get("phase") != "idle" or self.w.phase != "active":
            return False
        self.w.tw["next"] = engine.now()
        return True

    # ---- where things are
    def at(self, x: float, y: float, z: float) -> List[float]:
        """A point the map module would write as (x, y, z), in the world."""
        return [x + self.ox, y, z + self.oz]

    def rect(self, area: Sequence[float]) -> List[float]:
        """An (x0, x1, z0, z1) of the map module's, in the world."""
        return [area[0] + self.ox, area[1] + self.ox, area[2] + self.oz, area[3] + self.oz]

    @staticmethod
    def inside(pos: Pos, area: Sequence[float], y0: float = -1e9, y1: float = 1e9) -> bool:
        """Is ``pos`` in a rectangle (world coordinates), between two heights?"""
        return area[0] <= pos[0] <= area[1] and area[2] <= pos[2] <= area[3] and y0 <= pos[1] <= y1

    @staticmethod
    def flat(a: Pos, b: Pos) -> float:
        """How far apart on the ground."""
        return math.hypot(a[0] - b[0], a[2] - b[2])

    def seekers(self) -> List[Any]:
        return [p for p in self.w.players.values() if p.team == self.w.seekers and self.w.in_play(p)]

    # ---- a hider, and what it is dressed as
    def worn(self, prop) -> str:
        return prop.extra.get("dis") or self.w.starter

    def fact(self, prop, name: str, default: Any = None) -> Any:
        """A fact about what it wears (``kinds_of`` ... ``warm=True``)."""
        return (self.w.kinds.get(self.worn(prop), {}).get("is") or {}).get(name, default)

    def size(self, prop) -> Tuple[float, float, float]:
        """(w, h, d) of what it wears, the way round it stands."""
        from ... import prop_panic as rules
        return rules.hull_size(self.w.kinds, self.worn(prop), int(prop.extra.get("q", 0)))

    def covered(self, prop, reach: float = 6.5) -> bool:
        """Is there something solid over it, within ``reach`` of its top?"""
        return self.w.covered(prop.pos, self.size(prop)[1], reach)

    def still_for(self, prop) -> float:
        """How long it has not moved, in seconds."""
        return engine.now() - float(prop.extra.get("moved_at", self.w.live_since))

    def fits_in(self, prop, reach: float = 20.0) -> bool:
        """Is there a real one of what it is pretending to be nearby?"""
        key = self.worn(prop)
        return any(e["k"] == key for e in self.w._decor_near(prop.pos[0], prop.pos[2], reach)
                   if abs(e["p"][1] - prop.pos[1]) < 4.0)

    def revealed(self, prop) -> bool:
        return prop.pid in self.w.reveals

    # ---- doing something to it
    def reveal(self, prop, seconds: float = 6.0, why: str = "") -> None:
        """Show it up: the client marks it, the seekers' bots come, and a
        find within a few seconds counts towards the badge.  ``why`` tells
        reasons apart where the place has several (it reaches the client as
        "<id>_<why>")."""
        if self.CYCLE is None and prop.pid not in self.w.reveals:
            self.happened()
        self.w._reveal(prop, self.kind + ("_" + why if why else ""), seconds)

    def happened(self) -> None:
        """Count the twist as having happened once (a cycle counts itself)."""
        self.w.counts[self.kind] = self.w.counts.get(self.kind, 0) + 1

    def squeak(self, prop) -> None:
        """It squeaks, for everybody to hear, and the bots to come and see."""
        self.w._squeak(prop, self.kind)
        self.lead(prop.pos, noise=6.0)

    def lead(self, pos: Pos, why: str = "", noise: float = 3.0) -> None:
        """Something the seekers' bots could have seen or heard at ``pos``,
        give or take ``noise``."""
        self.w._lead(pos, noise, self.w.seekers, self.kind + ("_" + why if why else ""))

    def become(self, prop, key: str, hold: float = 0.0) -> bool:
        """Turn it into ``key`` (the place's own short name will do), moving
        it a step aside or round if that is what it takes to fit; False if it
        will not.  ``hold``: seconds it cannot change back."""
        full = "%s_%s" % (self.kind, key)
        key = full if full in self.w.kinds else key
        room = self.w._room_for(prop, key) if key in self.w.kinds else None
        if room is None:
            return False
        x, z, quarter = room
        if abs(x - prop.pos[0]) > 1e-3 or abs(z - prop.pos[2]) > 1e-3:
            self.put(prop, [x, prop.pos[1], z])
        self.w._become(prop, key, quarter, quiet=True)
        if hold:
            prop.extra["held_in"] = engine.now() + hold
        return True

    def let_go(self, prop) -> None:
        """Let it change again before the ``hold`` of ``become`` is up."""
        prop.extra.pop("held_in", None)

    def put(self, prop, pos: Pos) -> None:
        """Move a player (a person's client is told).  Nothing is checked:
        ask ``room_at`` first."""
        prop.pos[0], prop.pos[1], prop.pos[2] = float(pos[0]), float(pos[1]), float(pos[2])
        if prop.brain is None:
            prop.extra["tp_grace"] = engine.now() + 0.6
            self.w.correct(prop)
        else:
            prop.brain.waypoints = []
            prop.brain.ground = list(prop.pos)

    def room_at(self, prop, x: float, y: float, z: float, up: float = 2.5, down: float = 10.0
                ) -> Optional[List[float]]:
        """Clear ground at (x, z) near height ``y``, with room for what it
        wears and for a body: where it would stand, or None."""
        from ... import prop_panic as rules
        floor = self.w._floor_at(x, y, z, up=up, down=down)
        if floor is None or not self.w.hull_fits(x, floor, z, self.size(prop)) or \
                not self.w.hull_fits(x, floor, z, rules.BODY_BOX):
            return None
        return [x, floor, z]

    def toss(self, prop, near: float = 12.0, far: float = 22.0,
             ok: Optional[Callable[[List[float]], bool]] = None) -> bool:
        """Pick it up and drop it somewhere between ``near`` and ``far`` away,
        on clear ground (that ``ok`` likes); False if there is none."""
        start = self.rng.random() * math.tau
        for dist in (far, (near + far) / 2.0, near):
            for k in range(8):
                a = start + k * math.tau / 8.0
                spot = self.room_at(prop, prop.pos[0] + math.sin(a) * dist, prop.pos[1],
                                    prop.pos[2] + math.cos(a) * dist)
                if spot is not None and (ok is None or ok(spot)):
                    self.put(prop, spot)
                    return True
        return False

    def tool(self, key: str, name: str, parts: List[Dict[str, Any]], rpm: float = 60.0,
             reach: float = 60.0) -> Dict[str, Any]:
        """Something for ``tools``: ``parts`` as an avatar's gear is drawn
        (+z the way it points, the grip at the origin), at most ``rpm`` uses a
        minute."""
        from ... import prop_panic as rules
        kind = "pp_%s_%s" % (self.kind, key)
        return rules._item(kind, name, kind, parts, held_item=True, rpm=rpm, range=reach)

    def plant(self, prop, key: str, pos: Pos, quarter: int = 0) -> None:
        """Leave a decoy of ``key`` at ``pos`` in a hider's name (it costs the
        hider none of its own): a seeker who pops it is fooled as usual."""
        from ... import prop_panic as rules
        w = self.w
        lo, hi = rules.hull_box(pos, rules.hull_size(w.kinds, key, quarter))
        w.decoy_seq += 1
        decoy = {"id": w.decoy_seq, "k": key, "q": int(quarter) % 4, "p": [round(v, 2) for v in pos],
                 "lo": lo, "hi": hi, "owner": prop.pid if prop is not None else 0}
        w.decoys.append(decoy)
        w.broadcast({"t": "ppx", "k": "decoy", "d": w._decoy_entry(decoy)})

    def loose(self, name: str, there: bool) -> None:
        """Take away (or bring back) what the map placed ``loose``: every one
        of a kind, by its key, or the ones given that name."""
        full = "loose_%s_%s" % (self.kind, name)
        self.solid(full if full in self.w.dyn_on else "loose_" + name, there)

    def solid(self, key: str, there: bool) -> None:
        """Switch one of the map's switchable solids (``b.dynamic(key, parts,
        on)``: a door, a bridge, a floor).  Off, it is neither drawn nor in
        anybody's way; on again, whoever is standing where it comes is moved
        to the nearest clear ground first."""
        if there and not self.w.dyn_on.get(key, True):
            self._make_way(((self.area.get("dynamic") or {}).get(key) or {}).get("boxes") or [])
        self.w.set_dynamic(key, there)

    def _make_way(self, boxes: List[List[List[float]]]) -> None:
        from ... import prop_panic as rules

        def in_it(x: float, y: float, z: float, size: Sequence[float]) -> bool:
            hw, hd = size[0] / 2.0 + 0.05, size[2] / 2.0 + 0.05
            # (one no higher than a step is stood on: ArenaWorld._settle_on)
            return any(lo[0] < x + hw and hi[0] > x - hw and lo[2] < z + hd and hi[2] > z - hd and
                       lo[1] < y + size[1] and hi[1] > y + 2.1 for lo, hi in boxes)

        for player in list(self.w.players.values()):
            if not self.w.in_play(player):
                continue
            size = rules.BODY_BOX
            if self.w.is_prop(player):
                size = tuple(max(a, b) for a, b in zip(size, self.size(player)))
            x, y, z = player.pos
            if not in_it(x, y, z, size):
                continue
            for reach in (2.0, 3.5, 5.0, 7.0, 9.0, 12.0, 16.0):
                spots = [self.room_at(player, x + math.sin(k * math.tau / 12.0) * reach, y,
                                      z + math.cos(k * math.tau / 12.0) * reach) for k in range(12)]
                spot = next((s for s in spots if s is not None and not in_it(*s, size)), None)
                if spot is not None:
                    self.put(player, spot)
                    break

    def shove(self, player, vx: float, vy: float, vz: float) -> None:
        """Knock a body off its feet: a person's own client throws it (more
        than 20 up counts as a launch), a bot's only goes up."""
        self.w.gear.push(player, [vx, vy, vz])

    # ---- telling people
    def tell(self, what: str, **data: Any) -> None:
        """Something happened, to every client: ``messages: {what: fn(msg)}``
        in the place's half there, and its rigs hear ``pp_<what>``."""
        message: Dict[str, Any] = {"t": "ppx", "k": what}
        message.update({k: _short(v) for k, v in data.items()})
        self.w.broadcast(message)

    def show(self, **data: Any) -> None:
        """What the clients need to draw this turn of the cycle: sent with the
        warning and the start, and kept for whoever joins in the middle.  Not
        ``kind``, ``phase``, ``warn`` or ``left``, which are the cycle's."""
        self.w.tw.setdefault("data", {}).update({k: _short(v) for k, v in data.items()})

    def say(self, player, text: str, good: bool = False) -> None:
        """A line on one person's screen."""
        player.send({"t": "ppx", "k": "say", "text": text, "good": int(good)})

    def event(self, what: str = "", prop=None, name: str = "") -> None:
        """Something for the bots to talk about: the card's ``pp_<id>`` (or
        ``pp_<id>_<name>``).  ``prop``: the hider it is about."""
        self.w._event("pp_" + self.kind + ("_" + name if name else ""), prop, self.w.seekers,
                      what=what, where=self.w._place(prop.pos) if prop is not None else "")

    # ---- the bots' legs and wits
    def once(self, mind: Dict[str, Any], name: str = "") -> bool:
        """True the first time it is asked in this turn of the cycle: a bot
        makes its mind up about a warning once, not ten times a second."""
        key = "place_%s" % name
        if mind.get(key) == self.w.tw.get("at"):
            return False
        mind[key] = self.w.tw.get("at")
        return True

    def wits(self, brain, base: float = 0.55) -> bool:
        """Does this bot think of it?  By its skill and by the Bots Zone's
        "Play the place's twist"."""
        return brain.rng.random() < self.w.pct("twist") * (base + brain.skill * 0.5)

    def hides(self, brain, reach: float = 70.0) -> Iterator[Tuple[int, List[float], float]]:
        """The hiding places nobody else has within ``reach``: (index,
        position, how far)."""
        p = brain.p
        taken = {i for i, pid in self.w.claims.items() if pid != p.pid}
        for i, h in enumerate(self.w.hides):
            d = math.dist(h, p.pos)
            if i not in taken and d < reach:
                yield i, h, d

    def run_to(self, brain, mind: Dict[str, Any], good: Callable[[List[float]], bool], doing: str,
               reach: float = 70.0) -> bool:
        """Send a hider to the nearest free hiding place that is ``good``
        (it settles in and dresses for it there); False if there is none."""
        best = min(((d, i) for i, h, d in self.hides(brain, reach) if good(h)), default=None)
        if best is None:
            return False
        w, p = self.w, brain.p
        for i, pid in list(w.claims.items()):
            if pid == p.pid:
                w.claims.pop(i)
        w.claims[best[1]] = p.pid
        mind.update({"spot": best[1], "hidden": False, "fleeing": True})
        w.doing(brain, doing)
        return True

    def change(self, brain, good: Callable[[str], bool], doing: str, reach: float = 24.0) -> bool:
        """Dress a hider as the nearest real thing whose kind is ``good`` and
        which fits where it stands; False if nothing does."""
        from ... import prop_panic as rules
        w, p = self.w, brain.p
        if w.locked(p):
            return False
        worn = self.worn(p)
        near = [e for e in w._decor_near(p.pos[0], p.pos[2], reach)
                if e["k"] != worn and good(e["k"]) and abs(e["p"][1] - p.pos[1]) < 3.0]
        for entry in sorted(near, key=lambda e: math.dist(e["p"], p.pos)):
            if w.hull_fits(p.pos[0], p.pos[1], p.pos[2], rules.hull_size(w.kinds, entry["k"], entry["q"])):
                w._become(p, entry["k"], entry["q"], quiet=True)
                w.doing(brain, doing)
                return True
        return False

    def send(self, brain, pos: Pos, doing: str, near: float = 3.5) -> bool:
        """Walk a bot to ``pos``: True while it is on its way, False once it
        is there."""
        if self.flat(brain.p.pos, pos) <= near and abs(brain.p.pos[1] - pos[1]) < 4.0:
            brain.waypoints = []
            return False
        brain.go(list(pos), "place%d_%d" % (int(pos[0]), int(pos[2])))
        self.w.doing(brain, doing)
        return True

    def known(self, name: str, spot: Pos, work: Callable[[], Any]) -> Any:
        """``work()`` for a hiding place, done once a round."""
        key = (name, round(spot[0], 1), round(spot[1], 1), round(spot[2], 1))
        if key not in self._known:
            self._known[key] = work()
        return self._known[key]

    # ---- somebody walking about (an inspector, a waiter, a goose)
    def walker(self, pos: Pos) -> Dict[str, Any]:
        """Somebody who is not a player: {p, yaw, path}."""
        return {"p": list(pos), "yaw": 0.0, "path": []}

    def walk_to(self, walker: Dict[str, Any], goal: Pos) -> None:
        """Give it the way there, on the bots' own paths."""
        walker["path"] = self.w._walk_to(walker["p"], goal)

    def walk(self, walker: Dict[str, Any], speed: float, dt: float) -> bool:
        """A tick of walking; False once it has arrived."""
        self.w._step_along(walker, speed * dt)
        return bool(walker["path"])

    def seen(self, walker: Dict[str, Any]) -> List[float]:
        """Where it is and which way it faces, for ``snap``: what the
        client's ``follow()`` is ``set`` to."""
        return [round(v, 2) for v in walker["p"]] + [round(walker["yaw"], 2)]


def _short(value: Any) -> Any:
    """Coordinates to two places, however deep: what goes to every client."""
    if isinstance(value, float):
        return round(value, 2)
    if isinstance(value, (list, tuple)):
        return [_short(v) for v in value]
    return value
