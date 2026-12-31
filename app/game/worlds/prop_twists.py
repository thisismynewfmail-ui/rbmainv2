"""The twists of Prop Panic's places that bring files of their own.

The first twelve places keep their twists in the world itself
(app/game/worlds/prop_panic.py).  A place built since names one of these in
``extra["twist"]``; the world makes the matching :class:`Twist` at the start
of each round there and hands it the round wherever a twist can matter.
Its class lives in the place's rules module
(app/game/worlds/area_rules/prop_panic/<place>.py) and its client half in
the place's script (``PPTwists.register(kind, {...})``).

**The clock.**  A twist that comes and goes says how with ``every``,
``warning`` and ``length``: quiet for a while, a warning everybody sees
coming, then the thing itself.  One that is always about (a flock wandering
the place) sets ``every = None`` and does everything in ``tick``.

``setup``       read the place (its ``extra`` and ``points``), reset
``on_live``     the seekers are out of the pen
``warn``        the warning starts (what it returns, every client is told)
``warned``      every tick of the warning
``on``          it starts (what it returns, every client is told)
``run``         every tick while it is on
``off``         it is over
``tick``        every tick of the round, whatever the clock says

**The people.**  ``spawned``, ``left``, ``found`` (a hider is popped),
``changed`` (a hider becomes something else), ``moved`` and ``stayed`` (every
half second, for every hider), ``taunted``, ``shot`` (a seeker's popper goes
off: is something of the twist's own in the way?); ``wants`` and ``act`` (E is
the twist's, for whoever it says so); ``move_scale`` and ``gravity``;
``credit`` (a find the twist gave away without showing the hider up).

**The clients.**  ``snapshot`` (moving things, twenty times a second),
``hud`` (what the panel says, once a second and at every turn of the
clock), ``me`` (what only one player is told), ``join``, ``action``.

**The bots.**  ``bot_flee`` (get there, now), ``bot_job`` (a hider's errand)
and ``bot_seek`` (a seeker's), ``bot_spot``, ``bot_dress``, ``bot_look`` and
``bot_suspect`` (how much a hiding place, a disguise, a room and a prop are
worth to them), ``bot_urgent``, ``context``.

What a twist does to people and things it does through the helpers below --
``show_up``, ``put``, ``fling``, ``carry``, ``freeze``, ``resize``, ``swap``,
``give``, ``lift`` and ``put_down`` -- which keep the server, the player's own
browser and a bot's brain agreed about where everybody is.

Everything a twist needs to know about its place it reads from the map
(``extra``, ``points``, ``w.kinds``): a game host may have read the built map
back from disk, and then the place's own module never ran.
"""
from __future__ import annotations

import math
from collections import defaultdict
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from .. import instance as engine
from ..instance import EYE_HEIGHT, GRAVITY, Player, ray_aabb

Point = Sequence[float]
# a row of the headless tests: (what it says, ok(counts), detail(counts))
Row = Tuple[str, Callable[[Dict[str, int]], bool], Callable[[Dict[str, int]], Any]]

SCALE = (0.4, 2.5)          # how small and how big a hider can be made
HOP = 1.0                   # how long what a browser sent before it was moved may still arrive
BODY_BOX = (2.6, 5.5, 2.6)  # room enough for a person's body, whichever way it faces

TWISTS: Dict[str, type] = {}


def flat(a: Point, b: Point) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


def r2(values: Iterable[float], places: int = 2) -> List[float]:
    return [round(v, places) for v in values]


def arc(a: Point, b: Point, height: float, n: int = 10) -> List[List[float]]:
    """A path from ``a`` to ``b`` that rises ``height`` over the higher of
    them on the way (for :meth:`Twist.carry`)."""
    out = []
    for i in range(n + 1):
        u = i / float(n)
        lift = 4.0 * u * (1.0 - u) * (height + abs(a[1] - b[1]) / 2.0)
        out.append([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + lift,
                    a[2] + (b[2] - a[2]) * u])
    return out


def ray_at(origin: Point, direction: Point, at: Point, size: Point) -> Optional[float]:
    """How far along a ray something ``size`` (w, h, d) standing at ``at`` is,
    or None if the ray misses it (for :meth:`Twist.shot`)."""
    w, h, d = size
    return ray_aabb(origin, direction, (at[0] - w / 2.0, at[1], at[2] - d / 2.0),
                    (at[0] + w / 2.0, at[1] + h, at[2] + d / 2.0))


def register(cls: type) -> type:
    """Make a twist known to the world by its ``kind``."""
    assert cls.kind and TWISTS.get(cls.kind, cls) is cls, "two twists are called %r" % cls.kind
    TWISTS[cls.kind] = cls
    return cls


def make(world, kind: str) -> Optional["Twist"]:
    cls = TWISTS.get(kind)
    return cls(world) if cls is not None else None


class Twist:
    """The do-nothing twist every real one starts from."""

    kind = ""                        # = the place's extra["twist"]
    # ---- the clock (seconds)
    every: Optional[Tuple[float, float]] = (50.0, 64.0)   # quiet between two goes; None: always about
    first: Optional[Tuple[float, float]] = None   # quiet before the first (about half of every)
    warning = 6.0                    # 0: it just happens
    length = 12.0
    announce = True                  # the bots hear of it as it starts (TWIST["line"])
    # ---- what it says of itself
    welcome = ""                     # told to a newcomer: two sentences, what to do about it
    knows = ""                       # what a bot knows of it: one sentence
    leads: Dict[str, List[str]] = {}        # why -> what a seeking bot calls out going after it
    lead_names: Dict[str, str] = {}         # why -> "following a <glowing trail> near ..."
    # ---- what a find it gave away counts for
    stat = ""                        # the badge's stat (pp_<kind> if it does not say)
    award: Optional[Tuple[str, str]] = None   # ("Penguin Whisperer", "found %d by their huddle")
    tests: Tuple[Row, ...] = ()

    def __init__(self, world):
        self.w = world
        self.area: Dict[str, Any] = {}
        self.extra: Dict[str, Any] = {}
        self.points: Dict[str, List[Dict[str, Any]]] = {}
        self.rooms: List[Dict[str, Any]] = []

    # =============================================================== hooks
    # ---------------------------------------------------------------- round
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any],
              points: Dict[str, List[Dict[str, Any]]]) -> None:
        """A round is about to start here (nobody has spawned yet)."""

    def on_live(self, moment: float) -> None:
        """The countdown is over: the seekers are out."""

    def tick(self, props: List[Player], dt: float, moment: float) -> None:
        """Every tick of the round (20 a second); ``props`` are the hiders
        still standing."""

    def warn(self, props: List[Player], moment: float) -> Optional[Dict[str, Any]]:
        """The warning starts.  What it returns goes to every client with
        the news, and stays in the HUD's state until the next warning."""

    def warned(self, props: List[Player], dt: float, moment: float) -> None:
        pass

    def on(self, props: List[Player], moment: float) -> Optional[Dict[str, Any]]:
        """It starts.  (Returns more for the clients, like ``warn``.)"""

    def run(self, props: List[Player], dt: float, moment: float) -> None:
        pass

    def off(self, props: List[Player], moment: float) -> None:
        pass

    # --------------------------------------------------------------- people
    def spawned(self, player: Player) -> None:
        pass

    def left(self, player: Player) -> None:
        """Somebody left the server: forget them.  (Sides are only evened out
        between two rounds, before ``setup``.)"""

    def found(self, prop: Player, seeker: Optional[Player]) -> None:
        """A hider was popped (it is out of the round already)."""

    def changed(self, prop: Player, key: str, was: str) -> None:
        """A hider became a ``key``."""

    def moved(self, prop: Player, distance: float, moment: float) -> None:
        """Half a second at a time: this hider went ``distance``."""

    def stayed(self, prop: Player, seconds: float, moment: float) -> None:
        """Half a second at a time: this hider has kept still ``seconds`` now."""

    def taunted(self, prop: Player, worth: int) -> int:
        """A hider taunts: what it is worth to it (return it, or more)."""
        return worth

    def shot(self, seeker: Player, origin: Point, direction: Point, reach: float
             ) -> Optional[float]:
        """A seeker's popper goes off, and hits something ``reach`` away.  If
        something of the twist's own (a creature) is nearer in its way
        (``ray_at``), do what that does to it and to the seeker (``hurt``) and
        return how far off it was: the shot stops there and is no guess at a
        prop."""
        return None

    def wants(self, player: Player) -> str:
        """What E would do for ``player`` right now ("open your eye"), or ""
        when E is not the twist's.  Asked often: keep it cheap."""
        return ""

    def act(self, player: Player, message: Dict[str, Any]) -> None:
        """``player`` pressed E while ``wants`` had something for them."""

    def action(self, player: Player, kind: str, message: Dict[str, Any]) -> None:
        """Anything else the place's own script sent (``this.send(kind, {...})``)."""

    def move_scale(self, player: Player) -> Optional[float]:
        """How fast ``player`` may go (1 is normal, 0 not at all), or None."""
        return None

    def gravity(self, player: Player) -> float:
        """How hard gravity pulls on ``player`` (1 is normal)."""
        return 1.0

    def credit(self, prop: Player, moment: float) -> bool:
        """Was this find the twist's doing, though it never showed the hider
        up?  (A find after ``show_up`` counts by itself.)"""
        return False

    # -------------------------------------------------------------- clients
    def snapshot(self) -> Any:
        """Moving things, every tick: small numbers only, as few as will do."""
        return None

    def hud(self) -> Dict[str, Any]:
        """More for the HUD's state (``st`` in the client's ``hud``)."""
        return {}

    def me(self, player: Player) -> Dict[str, Any]:
        """What only ``player`` is told (``this.me()`` in their client)."""
        return {}

    def join(self, player: Player) -> None:
        """Somebody joined in the middle of the round and has the place on
        their screen: ``tell`` them what the HUD's state and the snapshots do
        not say."""

    # ----------------------------------------------------------------- bots
    def bot_flee(self, brain) -> Optional[Point]:
        """Somewhere this bot (hiding or seeking) should run to, now, or None."""
        return None

    def bot_job(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        """A hiding bot (``mind.get("hidden")``: in its place, or still on its
        way there) thinks, several times a second: do something about the
        twist and return True, or False to go on hiding."""
        return False

    def bot_seek(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        """The same for a seeking bot; False to go on searching."""
        return False

    def bot_spot(self, spot: Point) -> float:
        """How much better (or, below 0, worse) a hiding place is for the
        twist: -40 puts a bot off it, -80 rules it out."""
        return 0.0

    def bot_dress(self, brain, key: str) -> float:
        """How much better a disguise is for the twist (about -1 to 1)."""
        return 0.0

    def bot_look(self, brain, point: Point, name: str) -> float:
        """How much sooner a seeking bot should search this room (30 is a
        nudge, 120 is next)."""
        return 0.0

    def bot_suspect(self, prop: Player) -> float:
        """How odd this hider looks because of the twist: a chance a glance
        notices it (0.1 a little, 0.4 a lot)."""
        return 0.0

    def bot_urgent(self, brain) -> bool:
        """A seeking bot is busy with the twist and should not wander off.
        (Hiding ones always see to their hiding first.)"""
        return False

    def context(self, player: Optional[Player] = None) -> List[str]:
        """What a bot would say is going on: about the round (no ``player``),
        or about itself."""
        return []

    # ============================================================= helpers
    @property
    def rng(self):
        return self.w.rng

    @property
    def now(self) -> float:
        return engine.now()

    @property
    def phase(self) -> str:
        """``idle``, ``warn`` or ``on``."""
        return self.w.tw.get("phase", "idle")

    @property
    def left_of_it(self) -> float:
        """Seconds left of the warning, or of the thing itself."""
        return max(0.0, self.w.tw.get("until", 0.0) - engine.now()) if self.phase != "idle" else 0.0

    def lasts(self, seconds: float) -> None:
        """This go lasts ``seconds`` (said in ``warn`` or ``on``: of the thing
        itself; while it is on: from now)."""
        if self.phase == "on" and not self.w.tw.get("starting"):
            self.w.tw["until"] = engine.now() + seconds
        else:
            self.w.tw["length"] = float(seconds)

    def stop(self) -> None:
        """This go is over (``off`` comes on the next tick)."""
        self.w.tw["until"] = engine.now()

    def again(self, seconds: float) -> None:
        """The next warning comes in ``seconds``, whatever ``every`` says
        (from ``off``, or while it is quiet)."""
        self.w.tw["again"] = engine.now() + seconds

    # ---- counting
    def count(self, key: str, amount: int = 1) -> None:
        """Count something for ``tests`` (and the Bots Zone's logs)."""
        name = "%s.%s" % (self.kind, key)
        self.w.counts[name] = self.w.counts.get(name, 0) + amount

    @classmethod
    def tally(cls, counts: Dict[str, int]) -> Dict[str, int]:
        """This twist's own counts, by their short names; ``goes`` is how many
        times it came round."""
        out: Dict[str, int] = defaultdict(int)
        out["goes"] = counts.get(cls.kind, 0)
        lead = cls.kind + "."
        for key, value in counts.items():
            if key.startswith(lead):
                out[key[len(lead):]] = value
        return out

    # ---- who and where
    def hiders(self) -> List[Player]:
        return self.w.props_alive()

    def seekers(self) -> List[Player]:
        return [p for p in self.w.players.values()
                if p.team == self.w.seekers and self.w.in_play(p)]

    def everybody(self) -> List[Player]:
        return self.w.playing()

    def player(self, pid: int) -> Optional[Player]:
        """Somebody by number, if they are still in the round."""
        player = self.w.players.get(pid)
        return player if player is not None and self.w.in_play(player) else None

    def is_hider(self, player: Player) -> bool:
        return self.w.is_prop(player)

    def nearest(self, point: Point, people: Iterable[Player], within: float = 1e9
                ) -> Optional[Player]:
        """Whoever of ``people`` is nearest a point (and within reach of it)."""
        best, best_d = None, within
        for player in people:
            d = math.dist(player.pos, point)
            if d < best_d:
                best, best_d = player, d
        return best

    def speed_of(self, player: Player) -> float:
        """How fast anybody (hiding or seeking) is going along the ground just
        now: a run is 22, stock still is 0."""
        return math.hypot(player.vel[0], player.vel[2])

    def aim(self, player: Player) -> Tuple[List[float], List[float]]:
        """Where somebody is looking: (their eye, the way they look)."""
        cp = math.cos(player.pitch)
        return ([player.pos[0], player.pos[1] + EYE_HEIGHT, player.pos[2]],
                [math.sin(player.yaw) * cp, math.sin(player.pitch), math.cos(player.yaw) * cp])

    def look_point(self, player: Player, reach: float = 40.0) -> List[float]:
        """The point somebody is looking at (on a wall, on the floor), no
        further off than ``reach``: where a thing they throw comes down."""
        eye, way = self.aim(player)
        d = max(0.0, self.w.ray_world(eye, way, reach) - 0.6)
        return [eye[i] + way[i] * d for i in range(3)]

    def looking_at(self, player: Player) -> Optional[Dict[str, Any]]:
        """The real prop somebody is looking at, within an arm's length or two
        (an entry like ``live()``'s), or None."""
        return self.w._look_decor(player)

    def wearing(self, prop: Player) -> str:
        """The kind a hider is disguised as (a key of ``w.kinds``)."""
        return prop.extra.get("dis") or self.w.starter

    def key(self, name: str) -> str:
        """The full key of one of the kinds that stand in the place, by the
        name the place calls it ("parcel" is "postoffice_parcel")."""
        own = "%s_%s" % (self.w.area_id, name)
        if name not in self.w.kinds and own not in self.w.kinds:
            raise KeyError("no %r stands in %s" % (name, self.w.area_id))
        return name if name in self.w.kinds else own

    def tags(self, prop_or_key: Any) -> List[str]:
        """The tags of a kind, or of what a hider is disguised as."""
        key = prop_or_key if isinstance(prop_or_key, str) else self.wearing(prop_or_key)
        return list((self.w.kinds.get(key) or {}).get("tags") or ())

    def is_metal(self, prop_or_key: Any) -> bool:
        """Is a kind, or what a hider is disguised as, made of metal?"""
        key = prop_or_key if isinstance(prop_or_key, str) else self.wearing(prop_or_key)
        return bool((self.w.kinds.get(key) or {}).get("metal"))

    def size(self, prop: Player) -> Tuple[float, float, float]:
        """A hider's hull, (w, h, d) as it stands."""
        return self.w.hull_of(prop)

    def size_class(self, prop_or_key: Any) -> str:
        """``small``, ``middling`` or ``big``: a hider as it stands, or a kind."""
        from ..maps.events.prop_panic import catalogue
        return catalogue.size_class(self.w.kinds[prop_or_key]["size"] if isinstance(prop_or_key, str)
                                    else self.size(prop_or_key))

    def still_for(self, prop: Player) -> float:
        """How long a hider has kept still."""
        since = prop.extra.get("still_at")
        return max(0.0, engine.now() - since) if since else 0.0

    def in_the_open(self, player: Player, reach: float = 40.0) -> bool:
        """Is there nothing solid within ``reach`` over them (a roof, a table,
        a tree)?"""
        return self.open_at(player.pos, self.size(player)[1] if self.is_hider(player) else 5.4, reach)

    def open_at(self, point: Point, height: float = 3.0, reach: float = 40.0) -> bool:
        return not self.w.covered(point, height, reach)

    def sees(self, eye: Point, player: Player, reach: float = 1e9) -> bool:
        """Is any of a player (its top, its middle, its feet) in plain sight
        of ``eye``?"""
        x, y, z = player.pos
        h = self.size(player)[1] if self.is_hider(player) else 5.2
        if math.dist(eye, [x, y + h / 2.0, z]) > reach:
            return False
        return any(self.w.line_of_sight(eye, [x, y + h * k, z]) for k in (0.55, 0.95, 0.15))

    def room_at(self, point: Point) -> Optional[Dict[str, Any]]:
        """The room (one of ``self.rooms``: ``name``, ``r``, ``y``, ``stop``,
        ``kinds``) a point is in, if any."""
        return self.w._room_at(point, self.rooms)

    def place_name(self, point: Point) -> str:
        """What the place nearest a point is called."""
        room = self.room_at(point)
        return room["name"] if room is not None else self.w._place(point)

    def spot_in(self, room: Dict[str, Any], size: Point = (2.0, 2.0, 2.0)) -> List[float]:
        """Somewhere in a room with floor under it and room for a hull of
        ``size`` (and for a body): never the same place twice running."""
        x0, x1, z0, z1 = room["r"]
        for _ in range(30):
            near = [self.rng.uniform(x0 + 1.5, x1 - 1.5), room["stop"][1],
                    self.rng.uniform(z0 + 1.5, z1 - 1.5)]
            spot = self.clear_spot(near, size, reach=0.1)
            if spot is not None and self.room_at(spot) is room:
                return spot
        return self.clear_spot(room["stop"], size, reach=8.0) or list(room["stop"])

    def far_spot(self, player: Player, lo: float, hi: float,
                 ok: Optional[Callable[[Point], bool]] = None) -> Optional[List[float]]:
        """Somewhere between ``lo`` and ``hi`` away that somebody could be set
        down (and walk off from), or None."""
        size = self.size(player) if self.is_hider(player) else BODY_BOX
        for _ in range(40):
            a, d = self.rng.random() * math.tau, self.rng.uniform(lo, hi)
            near = [player.pos[0] + math.sin(a) * d, player.pos[1], player.pos[2] + math.cos(a) * d]
            spot = self.clear_spot(near, size, reach=1.6)
            if spot is not None and flat(spot, player.pos) >= lo and (ok is None or ok(spot)):
                return spot
        return None

    def clear_spot(self, near: Point, size: Point = (2.0, 2.0, 2.0), reach: float = 8.0
                   ) -> Optional[List[float]]:
        """The nearest place to ``near`` with floor under it, room for a hull of
        ``size`` and for a person's body, and a way off it; None if there is
        none within ``reach``."""
        return self.w.clear_spot(near, size, reach)

    # ---- walking a creature about (the inspector's way)
    def walker(self, at: Point, speed: float) -> Dict[str, Any]:
        """A creature that walks the bots' paths: ``p``, ``yaw``, ``speed``
        and ``path`` (empty: it has got there)."""
        return {"p": [float(v) for v in at], "yaw": 0.0, "speed": float(speed), "path": []}

    def send(self, walker: Dict[str, Any], to: Point) -> None:
        walker["path"] = self.w._walk_to(walker["p"], to)

    def step(self, walker: Dict[str, Any], dt: float, speed: Optional[float] = None) -> bool:
        """One tick of its walk.  True while it is on its way."""
        self.w._step_along(walker, (walker["speed"] if speed is None else speed) * dt)
        return bool(walker["path"])

    def roam(self, near: Optional[Point] = None, radius: float = 60.0) -> List[float]:
        """Somewhere walkable to send a creature next."""
        return self.w.random_spot(self.rng, near, radius) or list(near or self.w.area["centre"])

    # ---- telling people
    def say(self, k: str, **data: Any) -> None:
        """News for every client: ``messages: {k: fn(msg)}`` in the client's
        half gets it (and every rig, as the event ``pp_<k>``)."""
        assert k not in self.w.OWN_NEWS, "%r is one of the world's own messages" % k
        msg = {"t": "ppx", "k": k}
        msg.update(data)
        self.w.broadcast(msg)

    def tell(self, player: Player, k: str, **data: Any) -> None:
        """The same, for one player."""
        assert k not in self.w.OWN_NEWS, "%r is one of the world's own messages" % k
        msg = {"t": "ppx", "k": k}
        msg.update(data)
        player.send(msg)

    def note(self, player: Optional[Player], text: str, kind: str = "") -> None:
        """A line on one player's screen (or everybody's): ``kind`` is
        ``good``, ``bad`` or nothing."""
        msg = {"t": "ppx", "k": "note", "m": text, "kind": kind}
        if player is None:
            self.w.broadcast(msg)
        else:
            player.send(msg)

    def banner(self, title: str, sub: str = "", kind: str = "area", seconds: float = 2.6) -> None:
        """Big letters across every screen."""
        self.w.broadcast({"t": "ppx", "k": "banner", "m": title, "sub": sub, "kind": kind,
                          "ms": int(seconds * 1000)})

    def refresh(self, player: Optional[Player] = None) -> None:
        """Send ``me`` (and ``wants``, ``move_scale``...) to a player, or the
        HUD's state to everybody, now rather than at the next beat."""
        if player is None:
            self.w._broadcast_state()
        else:
            self.w._send_me(player, force=True)

    def event(self, kind: str = "pp_twist", player: Optional[Player] = None,
              team: str = "", **extra: Any) -> None:
        """Something the bots talk about: one of the data module's SPEECH
        events, or (as it stands) that the twist has started."""
        if kind == "pp_twist":
            extra.setdefault("twist", self.kind)
        self.w._event(kind, player, team or (player.team if player else self.w.seekers), **extra)

    # ---- points and badges
    def score(self, player: Player, points: int, badge: str = "") -> None:
        player.score += points
        if badge:
            self.w.badge(player, badge)

    def badge(self, player: Player, stat: str, amount: int = 1) -> None:
        self.w.badge(player, stat, amount)

    def hurt(self, player: Player, amount: float, what: str) -> None:
        """Take some of somebody's health (a seeker who pops a penguin: 6 or
        so; a wrong guess is 4), ``what`` being what did it."""
        self.w.apply_damage(player, None, amount, what)

    # ---- giving a hider away
    def show_up(self, prop: Player, seconds: float = 6.0, why: str = "") -> None:
        """Show a hider up to everybody: the twist's mark over it, its name
        tag to the seekers, a lead for their bots -- and a find while it
        lasts (or just after) counts for the badge.  Called again while it
        is still showing, it only shows for longer."""
        why = why or self.kind
        now = engine.now()
        shown = self.w.reveals.get(prop.pid)
        if shown is not None and shown["why"] == why and shown["until"] > now:
            shown["until"] = max(shown["until"], now + seconds)
            shown["for"] = shown["until"] - shown["at"]
            self.w.broadcast({"t": "ppx", "k": "reveal", "id": prop.pid, "why": why,
                              "for": round(shown["until"] - now, 1), "more": 1})
            return
        self.w._reveal(prop, why, seconds)
        self.w.reveals[prop.pid]["tw"] = True
        self.count("shown")

    def shown(self, prop: Player) -> bool:
        rev = self.w.reveals.get(prop.pid)
        return rev is not None and rev["until"] > engine.now()

    def lead(self, point: Point, noise: float = 4.0, why: str = "") -> None:
        """Something the seekers' bots could have heard or seen there."""
        self.w._lead(point, noise, self.w.seekers, why or self.kind)

    # ---- moving people about
    def put(self, player: Player, point: Point, yaw: Optional[float] = None,
            settle: bool = True) -> None:
        """Stand somebody somewhere else, there and then."""
        self.w.put_player(player, point, yaw, settle)

    def fling(self, player: Player, velocity: Point) -> None:
        """Throw somebody (units a second: a jump is 34 up)."""
        self.w.fling(player, velocity)

    def carry(self, player: Player, path: Sequence[Point], seconds: float,
              then: Optional[Callable[[Player], None]] = None) -> None:
        """Take somebody along ``path`` over ``seconds`` -- in a beak, in a
        hand -- and set them down at the end of it (``then`` is called with
        them).  They can do nothing about it but look."""
        self.w.carry_player(player, path, seconds, then)

    def carried(self, player: Player) -> bool:
        return player.pid in self.w.carried

    def freeze(self, player: Player, seconds: float, look: str = "stone") -> None:
        """Hold somebody stock still: no step, no jump, no shot, no change.
        ``look``: ``stone``, ``ice`` or "" for how everybody sees them."""
        self.w.freeze(player, seconds, look)

    def thaw(self, player: Player) -> None:
        self.w.thaw(player)

    def frozen(self, player: Player) -> bool:
        return self.w.frozen(player)

    def resize(self, prop: Player, k: float) -> float:
        """Make a hider ``k`` times its size (1 is its own), hull and all, or
        as near to it as there is room for.  Returns what it is now."""
        return self.w.resize(prop, k)

    def swap(self, a: Player, b: Player, costumes: bool = False) -> bool:
        """Two hiders change places (and costumes too, if asked, or if one
        would not fit where the other was).  False if one of them is being
        carried off."""
        return self.w.swap_players(a, b, costumes)

    # ---- something in the hand
    def give(self, player: Player, what: str = "") -> None:
        """Put a thing in somebody's hand (a shield, a fish, a bag of chips;
        "" takes it off them): everybody sees them hold it, drawn by ``held``
        in the client's half.  Being found or a new round takes it away."""
        self.w.hand(player, what)

    def has(self, player: Player) -> str:
        return self.w.handed.get(player.pid, "")

    def become(self, prop: Player, key: str, quarter: Optional[int] = None) -> bool:
        """Turn a hider into something else where it stands, if it fits."""
        w = self.w
        spot = None if self.carried(prop) else \
            w._room_for(prop, key, prop.extra.get("pp_size") or 1.0)
        if spot is None:
            return False
        x, z, q = spot
        if flat((x, 0.0, z), prop.pos) > 1e-3:
            w.put_player(prop, [x, prop.pos[1], z], settle=False)
        return w._become(prop, key, q if quarter is None else quarter, quiet=True)

    # ---- the real things (the ones the place put down with live=True)
    def live(self) -> List[Dict[str, Any]]:
        """The place's live props: ``i`` (its number, the client's too), ``k``,
        ``p``, ``q``, ``held`` while it is lifted."""
        return self.w.live

    def props_near(self, point: Point, radius: float) -> List[Dict[str, Any]]:
        """The real props (live or not) near a point."""
        return list(self.w._decor_near(point[0], point[2], radius))

    def lift(self, entry: Dict[str, Any]) -> None:
        """Pick a live prop up: it stands nowhere until it is put down."""
        self.w.lift_prop(entry)

    def put_down(self, entry: Dict[str, Any], point: Point, quarter: Optional[int] = None) -> bool:
        """Stand a live prop at ``point`` (False: somebody is in the way)."""
        return self.w.put_prop(entry, point, quarter)

    # ---- helping the bots
    def mind(self, brain) -> Dict[str, Any]:
        return self.w._mind(brain.p)

    def once(self, brain, what: str = "") -> bool:
        """True the first time it is asked of a bot in each go of the twist."""
        mind, at = self.mind(brain), self.w.tw.get("at", 0.0)
        if mind.get("once:" + what) == at:
            return False
        mind["once:" + what] = at
        return True

    def wits(self, brain, what: str = "", weight: float = 0.55) -> bool:
        """Does this bot keep its wits about it this time?  Rolled once in
        each go, by its skill and the Bots Zone's "Play the place's twist"."""
        mind, at = self.mind(brain), self.w.tw.get("at", 0.0)
        got = mind.get("wits:" + what)
        if got is None or got[0] != at:
            got = (at, brain.rng.random() < self.w.pct("twist") * (weight + brain.skill * 0.5))
            mind["wits:" + what] = got
        return got[1]

    def go(self, brain, point: Point, doing: str, near: float = 3.0, fast: bool = True) -> bool:
        """Send a bot to a point.  True while it is still on its way."""
        p, w, mind = brain.p, self.w, self.mind(brain)
        if flat(p.pos, point) <= near and abs(p.pos[1] - point[1]) < 3.0:
            return False
        mind["hidden"] = False
        brain.go(list(point), "tw%d_%d_%d" % (point[0], point[1], point[2]))
        w.doing(brain, doing)
        if fast and w.is_prop(p) and w.phase == "active" and \
                engine.now() >= float(p.extra.get("scurry_at", 0.0)):
            w._scurry(p)
        return True

    def relocate(self, brain, ok: Optional[Callable[[Point], bool]] = None, within: float = 70.0,
                 doing: str = "moving somewhere better") -> bool:
        """Send a hiding bot to the nearest free hiding place (``ok`` picks
        among them).  False if there is none."""
        w, p = self.w, brain.p
        taken = {i for i, pid in w.claims.items() if pid != p.pid and pid in w.players
                 and w.in_play(w.players[pid])}
        best, best_d = None, within
        for i, h in enumerate(w.hides):
            d = math.dist(h, p.pos)
            if i in taken or d >= best_d or (ok is not None and not ok(h)):
                continue
            best, best_d = i, d
        if best is None:
            return False
        w._drop_claims(p.pid)
        w.claims[best] = p.pid
        self.mind(brain).update({"spot": best, "hidden": False, "fleeing": True})
        w.doing(brain, doing)
        return True

    def dress(self, brain, ok: Callable[[str], bool], within: float = 24.0,
              doing: str = "changing into something better") -> bool:
        """A hiding bot becomes the nearest thing ``ok(key)`` likes that fits
        where it stands."""
        w, p = self.w, brain.p
        if w.locked(p):
            return False
        near = [e for e in w._decor_near(p.pos[0], p.pos[2], within)
                if abs(e["p"][1] - p.pos[1]) < 3.0 and ok(e["k"])]
        for entry in sorted(near, key=lambda e: math.dist(e["p"], p.pos)):
            if self.become(p, entry["k"], entry["q"]):
                w.doing(brain, doing)
                return True
        return False

    def doing(self, brain, text: str) -> None:
        """What a bot is up to (the Bots Zone shows it; its chat knows it)."""
        self.w.doing(brain, text)

    def callout(self, brain, lines: Sequence[str], key: str = "tw", chance: float = 0.6,
                every: float = 30.0) -> bool:
        """A bot shouts one of these to its team in quick chat."""
        return self.w.callout(brain, list(lines), key, chance=chance, every=every, team=True)

    # =========================================== run by the world, not by you
    def _setup(self, area: Dict[str, Any]) -> None:
        self.area = area
        self.extra = area.get("extra") or {}
        self.points = area.get("points") or {}
        self.rooms = []
        for room in self.extra.get("rooms") or []:
            self.rooms.append({"name": room["name"], "r": list(room["r"]), "y": list(room["y"]),
                               "stop": list(room.get("stop") or []), "kinds": set()})
        for entry in self.w.decor if self.rooms else ():
            room = self.room_at(entry["p"])
            if room is not None:
                room["kinds"].add(entry["k"])
        self.setup(area, self.extra, self.points)

    def _live(self, moment: float) -> None:
        self.w.tw["at"] = moment
        if self.every is not None:
            lo, hi = self.first or (self.every[0] * 0.55, self.every[1] * 0.55)
            self.w.tw["next"] = moment + self.rng.uniform(lo, hi)
        self.on_live(moment)

    def _tick(self, props: List[Player], dt: float, moment: float) -> None:
        if self.every is not None:
            self._clock(props, dt, moment)
        self.tick(props, dt, moment)

    def _clock(self, props: List[Player], dt: float, moment: float) -> None:
        w, tw = self.w, self.w.tw
        phase = tw["phase"]
        if phase == "idle":
            if "again" in tw:
                tw["next"] = tw.pop("again")
            if moment < tw["next"]:
                return
            tw.update(phase="warn", at=moment, until=moment + self.warning, length=0.0, data={})
            tw["data"].update(self.warn(props, moment) or {})
            if self.announce:
                self.event("pp_twist")
            if self.warning > 0.0:
                w._tw_send("warn", self.warning)
                return
        elif phase == "warn":
            self.warned(props, dt, moment)
            if moment < tw["until"]:
                return
        else:
            self.run(props, dt, moment)
            if moment >= tw["until"]:
                tw.update(phase="idle", next=moment + self.rng.uniform(*self.every), length=0.0)
                self.off(props, moment)
                w._tw_send("off", 0.0)
            return
        # it starts
        tw.update(phase="on", at=moment, until=moment + self.length, starting=True)
        w.counts[self.kind] = w.counts.get(self.kind, 0) + 1
        tw["data"].update(self.on(props, moment) or {})
        tw["starting"] = False
        length = tw["length"] or self.length
        if tw["until"] > moment:             # (unless ``on`` has stopped it already)
            tw["until"] = moment + length
        w._tw_send("on", max(0.0, tw["until"] - moment))

    def _act(self, player: Player, message: Dict[str, Any]) -> bool:
        if not self.w.in_play(player) or not self.wants(player):
            return False
        self.act(player, message)
        self.w._send_me(player, force=True)
        return True

    def _me(self, player: Player) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        if not self.w.in_play(player):
            return out
        mine = self.me(player)
        if mine:
            out["tw"] = mine
        if self.w.phase == "active":
            label = self.wants(player)
            if label:
                out["e"] = label
        scale = self.move_scale(player)
        if scale is not None and abs(scale - 1.0) > 1e-3:
            out["mv"] = round(max(0.0, scale), 3)
        pull = self.gravity(player)
        if abs(pull - 1.0) > 1e-3:
            out["gv"] = round(pull, 3)
        return out

    def _hider(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        return self._run(brain) or bool(self.bot_job(brain, mind, moment))

    def _seeker(self, brain, mind: Dict[str, Any], moment: float) -> bool:
        return self._run(brain) or bool(self.bot_seek(brain, mind, moment))

    def _run(self, brain) -> bool:
        to = self.bot_flee(brain)
        if to is None:
            return False
        mind = self.mind(brain)
        if self.w.is_prop(brain.p) and mind.get("spot") is not None:
            self.w._drop_claims(brain.p.pid)
            mind["spot"] = None
        self.go(brain, to, "getting out of the way", near=1.0)
        return True

    def _rows(self) -> List[Tuple[str, bool, Any]]:
        counts = self.tally(self.w.counts)
        rows = []
        if self.every is not None:
            rows.append(("the twist (%s) comes round" % self.kind, counts["goes"] > 0,
                         "%d times" % counts["goes"]))
        for name, ok, detail in self.tests:
            rows.append((name, bool(ok(counts)), detail(counts)))
        return rows


class Handling:
    """What a place's twist may do to people and things, mixed into the
    world: moved, thrown, carried, frozen, grown and swapped so that the
    server, the player's own browser and a bot's brain never disagree about
    where anybody is; and the live props, picked up and put down."""

    # what the world itself sends as ``ppx`` messages: a twist's own news
    # goes by other names
    OWN_NEWS = frozenset((
        "tw", "shot", "hit", "wrong", "became", "fooled", "decoy", "decoy_pop", "sniff", "glitter",
        "taunt", "scurry", "found", "last", "release", "creak", "reveal", "cat", "hiss", "flicker",
        "lights", "sale_warn", "sale_on", "alarm", "locked", "note", "banner", "freeze", "carry",
        "prop", "hand"))

    def handling_reset(self) -> None:
        """A new round: nobody held, everything back where it belongs."""
        self.stone: Dict[int, Dict[str, Any]] = {}
        self.carried: Dict[int, Dict[str, Any]] = {}
        self.handed: Dict[int, str] = {}
        had = bool(getattr(self, "live", None))
        self.live: List[Dict[str, Any]] = [e for e in self.decor if e.get("live")]
        if self.live or had:
            self._rebuild_dynamic()

    def _forget_handled(self, pid: int) -> None:
        self.stone.pop(pid, None)
        self.carried.pop(pid, None)
        if self.handed.pop(pid, None):
            self.broadcast({"t": "ppx", "k": "hand", "id": pid, "what": ""})

    def hand(self, player: Player, what: str) -> None:
        if self.handed.get(player.pid, "") == what or (what and not self.in_play(player)):
            return
        if what:
            self.handed[player.pid] = what
        else:
            self.handed.pop(player.pid, None)
        self.broadcast({"t": "ppx", "k": "hand", "id": player.pid, "what": what})

    # ----------------------------------------------------------- the input
    def handle_input(self, player: Player, message: Dict[str, Any]) -> None:
        with self.lock:
            if player.pid in self.carried or self._old_news(player, message):
                # carried off, or sent before the browser heard it was moved
                try:
                    player.yaw = float(message.get("y", player.yaw))
                    player.pitch = max(-1.55, min(1.55, float(message.get("pi", player.pitch))))
                except (TypeError, ValueError):
                    pass
                player.last_input = player.last_pos_time = engine.now()
                return
        super().handle_input(player, message)

    def _old_news(self, player: Player, message: Dict[str, Any]) -> bool:
        hop = player.extra.get("pp_hop")
        if hop is None:
            return False
        was, to, until = hop
        pos = message.get("p")
        try:
            pos = [float(pos[0]), float(pos[1]), float(pos[2])]
        except (TypeError, ValueError, IndexError, KeyError):
            return False
        if engine.now() > until or math.dist(pos, to) <= math.dist(pos, was):
            player.extra.pop("pp_hop", None)
            return False
        return True

    # ------------------------------------------------------------- moving
    def _drop_claims(self, pid: int) -> None:
        for i, claimed in list(self.claims.items()):
            if claimed == pid:
                self.claims.pop(i)

    def put_player(self, player: Player, point: Point, yaw: Optional[float] = None,
                   settle: bool = True) -> None:
        """Stand ``player`` at ``point`` at once.  What their browser sent
        before it heard is not taken for them walking back; a bot plans
        afresh from there (a hider's, with ``settle``, finds itself a new
        hiding place)."""
        moment = engine.now()
        was = list(player.pos)
        spot = [float(point[0]), float(point[1]), float(point[2])]
        self.carried.pop(player.pid, None)
        player.pos = list(spot)
        player.vel = [0.0, 0.0, 0.0]
        player.airborne_since = 0.0
        floor = self._floor_at(spot[0], spot[1], spot[2], 1.0, 80.0)
        ground = [spot[0], spot[1] if floor is None else floor, spot[2]]
        player.last_ground_pos = list(ground)
        player.extra["last_pos"] = list(spot)
        player.extra["last_at"] = player.extra["moved_at"] = moment
        player.extra["still_at"] = moment
        if yaw is not None:
            player.yaw = float(yaw)
        brain = player.brain
        if brain is None:
            player.corrections = 0
            player.extra["tp_grace"] = moment + HOP
            player.extra["pp_hop"] = (was, list(spot), moment + HOP)
            self.correct(player)
            return
        brain.ground = ground
        brain.airborne = True                  # (it settles onto whatever is under it)
        brain.vy = 0.0
        brain.climb = None
        brain.waypoints = []
        brain.dest_key = ""
        brain.repath_at = 0.0
        brain.last_progress = (list(spot), moment)
        player.extra.pop("pp_push", None)
        if settle:
            mind = self._mind(player)
            if self.is_prop(player):
                self._drop_claims(player.pid)
                mind.update({"spot": None, "hidden": False, "fleeing": False})
            else:
                mind.update({"lead": None, "sweep": None})

    def fling(self, player: Player, velocity: Point) -> None:
        """Throw somebody: a person's browser flies them, a bot's body flies
        itself, and the server lets both go as fast as it takes."""
        if self.helpless(player):
            return
        vx, vy, vz = (float(v) for v in velocity)
        moment = engine.now()
        air = 2.0 * max(0.0, vy) / GRAVITY
        player.extra["launch_until"] = max(float(player.extra.get("launch_until", 0.0)),
                                           moment + air + 0.8)
        if player.brain is None:
            player.send({"t": "knock", "v": r2((vx, vy, vz))})
            return
        player.extra["pp_push"] = (vx, vz, moment + max(0.3, air * 0.8))
        player.brain.waypoints = []
        if vy > 0.0:
            player.brain.airborne = True
            player.brain.vy = max(player.brain.vy, vy)

    def bot_push(self, player: Player) -> Optional[Tuple[float, float]]:
        push = player.extra.get("pp_push")
        if not push:
            return None
        if push[2] < engine.now():
            player.extra.pop("pp_push", None)
            return None
        return push[0], push[1]

    def carry_player(self, player: Player, path: Sequence[Point], seconds: float,
                     then: Optional[Callable[[Player], None]] = None) -> None:
        points = [r2(pt) for pt in path]
        if len(points) < 2 or not self.in_play(player):
            return
        lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
        moment = engine.now()
        self.carried[player.pid] = {"path": points, "legs": lengths, "all": sum(lengths) or 1.0,
                                    "at": moment, "for": max(0.1, float(seconds)), "then": then}
        self.broadcast({"t": "ppx", "k": "carry", "id": player.pid, "path": points,
                        "for": round(max(0.1, float(seconds)), 2)})

    def _carry_tick(self, moment: float) -> None:
        for pid, ride in list(self.carried.items()):
            player = self.players.get(pid)
            if player is None or not self.in_play(player):
                self.carried.pop(pid, None)
                continue
            u = (moment - ride["at"]) / ride["for"]
            if u >= 1.0:
                end = ride["path"][-1]
                if not self.hull_fits(end[0], end[1], end[2], BODY_BOX):
                    # (set down in a wall or a ceiling: beside it, then)
                    end = self.clear_spot(end, BODY_BOX, 12.0) or end
                self.put_player(player, end)
                if ride["then"] is not None:
                    ride["then"](player)
                continue
            along = u * ride["all"]
            for (a, b), leg in zip(zip(ride["path"], ride["path"][1:]), ride["legs"]):
                if along <= leg:
                    f = along / leg if leg > 1e-6 else 1.0
                    player.pos = [a[i] + (b[i] - a[i]) * f for i in range(3)]
                    break
                along -= leg
            player.vel = [0.0, 0.0, 0.0]
            if player.brain is not None:
                player.brain.ground = list(player.pos)
                player.brain.airborne = False
                player.brain.vy = 0.0
                player.brain.waypoints = []

    def clear_spot(self, near: Point, size: Point, reach: float = 8.0) -> Optional[List[float]]:
        nav = getattr(self.host, "nav", None)
        nav = nav if nav is not None and nav.ready else None
        cx, _, cz = self.area["centre"]
        hx, hz = self.area.get("half") or (1e9, 1e9)
        r, start = 0.0, self.rng.random() * math.tau
        while r <= reach + 1e-6:
            for k in range(12 if r else 1):
                a = start + k * math.tau / 12.0
                x, z = near[0] + math.sin(a) * r, near[2] + math.cos(a) * r
                if abs(x - cx) > hx - 1.5 or abs(z - cz) > hz - 1.5:
                    continue
                y = self._floor_at(x, near[1], z)
                if y is None or not self.hull_fits(x, y, z, size) or \
                        not self.hull_fits(x, y, z, BODY_BOX):
                    continue
                if nav is not None and not nav.walkable(x, y, z):
                    continue
                return [round(x, 2), round(y, 2), round(z, 2)]
            r += 1.5
        return None

    # ----------------------------------------------------------- stock still
    def freeze(self, player: Player, seconds: float, look: str = "stone") -> None:
        if not self.in_play(player) or seconds <= 0.0 or player.pid in self.carried:
            return
        moment = engine.now()
        if player.brain is None and not player.grounded:
            # caught in mid-jump: down on the floor first, or their browser
            # and the server would argue about how far they had fallen
            floor = self._floor_at(player.pos[0], player.pos[1], player.pos[2], 0.5, 80.0)
            if floor is not None:
                self.put_player(player, [player.pos[0], floor, player.pos[2]], settle=False)
        until = max(moment + seconds, (self.stone.get(player.pid) or {}).get("until", 0.0))
        self.stone[player.pid] = {"until": until, "look": look}
        if player.brain is not None:
            player.brain.waypoints = []
        self.broadcast({"t": "ppx", "k": "freeze", "id": player.pid,
                        "for": round(until - moment, 2), "look": look})
        self._send_me(player, force=True)

    def thaw(self, player: Player) -> None:
        if self.stone.pop(player.pid, None) is not None:
            self.broadcast({"t": "ppx", "k": "freeze", "id": player.pid, "for": 0, "look": ""})
            self._send_me(player, force=True)

    def frozen(self, player: Player) -> bool:
        held = self.stone.get(player.pid)
        return held is not None and held["until"] > engine.now()

    def helpless(self, player: Player) -> bool:
        """Frozen or carried off: nothing they press does anything."""
        return player.pid in self.carried or self.frozen(player)

    # ----------------------------------------------------------- the hull
    def resize(self, prop: Player, k: float) -> float:
        now = float(prop.extra.get("pp_size") or 1.0)
        k = max(SCALE[0], min(SCALE[1], float(k)))
        if not self.is_prop(prop) or not self.in_play(prop) or abs(k - now) < 1e-3 or \
                prop.pid in self.carried:
            return now
        key = prop.extra.get("dis") or self.starter
        tries = [k] if k <= now else [now + (k - now) * f for f in (1.0, 0.75, 0.5, 0.25)]
        for size in tries:
            spot = self._room_for(prop, key, size)
            if spot is None:
                continue
            x, z, q = spot
            if abs(x - prop.pos[0]) > 1e-3 or abs(z - prop.pos[2]) > 1e-3:
                self.put_player(prop, [x, prop.pos[1], z], settle=False)
            prop.extra["q"] = q
            if abs(size - 1.0) < 1e-3:
                prop.extra.pop("pp_size", None)
            else:
                prop.extra["pp_size"] = round(size, 3)
            self.broadcast(self._dressed(prop, key))
            self._send_me(prop, force=True)
            return size
        return now

    def swap_players(self, a: Player, b: Player, costumes: bool = False) -> bool:
        """``a`` and ``b`` change places; each keeps its costume if it fits
        where the other was, and they change those too if not."""
        if not (self.in_play(a) and self.in_play(b)) or a is b or \
                a.pid in self.carried or b.pid in self.carried:
            return False
        pa, pb = list(a.pos), list(b.pos)
        if costumes or not (self.hull_fits(pb[0], pb[1], pb[2], self.hull_of(a)) and
                            self.hull_fits(pa[0], pa[1], pa[2], self.hull_of(b))):
            wore = [(p.extra.get("dis") or self.starter, int(p.extra.get("q", 0)),
                     p.extra.get("pp_size")) for p in (a, b)]
            for p, (key, q, size) in ((a, wore[1]), (b, wore[0])):
                if size:
                    p.extra["pp_size"] = size
                else:
                    p.extra.pop("pp_size", None)
                self._become(p, key, q, quiet=True)
        minds = self._mind(a), self._mind(b)
        spots = minds[0].get("spot"), minds[1].get("spot")
        self.put_player(a, pb, settle=False)
        self.put_player(b, pa, settle=False)
        self._drop_claims(a.pid)
        self._drop_claims(b.pid)
        for p, mind, spot in ((a, minds[0], spots[1]), (b, minds[1], spots[0])):
            mind["spot"] = spot
            if spot is not None:
                self.claims[spot] = p.pid
        return True

    # ------------------------------------------------------ the live props
    def _rebuild_dynamic(self) -> None:
        super()._rebuild_dynamic()
        cell = engine.COLLIDER_CELL
        for entry in getattr(self, "live", None) or ():
            if entry.get("held"):
                continue
            lo, hi = entry["lo"], entry["hi"]
            self._dyn_boxes.append((lo, hi))
            index = len(self._dyn_boxes) - 1
            for cx in range(int(math.floor(lo[0] / cell)), int(math.floor(hi[0] / cell)) + 1):
                for cz in range(int(math.floor(lo[2] / cell)), int(math.floor(hi[2] / cell)) + 1):
                    self._dyn_grid.setdefault((cx, cz), []).append(index)

    def _live_news(self, entry: Dict[str, Any]) -> Dict[str, Any]:
        return {"t": "ppx", "k": "prop", "i": entry["i"], "q": entry["q"],
                "p": None if entry.get("held") else r2(entry["p"])}

    def live_moved(self) -> List[List[Any]]:
        """The live props that are not where the map has them (for somebody
        joining): [number, point or null, quarter]."""
        return [[e["i"], None if e.get("held") else r2(e["p"]), e["q"]]
                for e in self.live if e.get("held") or e.get("off")]

    def lift_prop(self, entry: Dict[str, Any]) -> None:
        if not entry.get("live") or entry.get("held"):
            return
        entry["held"] = True
        cell = (int(entry["p"][0] // 24), int(entry["p"][2] // 24))
        if entry["i"] in self.decor_grid.get(cell, ()):
            self.decor_grid[cell].remove(entry["i"])
        self._rebuild_dynamic()
        self.broadcast(self._live_news(entry))

    def put_prop(self, entry: Dict[str, Any], point: Point, quarter: Optional[int] = None) -> bool:
        if not entry.get("live"):
            return False
        q = int(entry["q"] if quarter is None else quarter) % 4
        lo, hi = self.hull_at(point, entry["k"], q)
        for player in self.players.values():
            if not self.in_play(player):
                continue
            w, h, d = self.hull_of(player) if self.is_prop(player) else (2.4, 5.4, 1.8)
            if player.brain is not None:           # (whatever it is dressed as, a bot is body-sized)
                w, h, d = max(w, 2.4), max(h, 5.4), max(d, 1.8)
            x, y, z = player.pos
            if lo[0] < x + w / 2.0 and hi[0] > x - w / 2.0 and lo[2] < z + d / 2.0 and \
                    hi[2] > z - d / 2.0 and lo[1] < y + h and hi[1] > y + 0.05:
                return False
        if not entry.get("held"):
            self.lift_prop(entry)
        entry.pop("held", None)
        entry.update({"p": [float(v) for v in point], "q": q, "lo": lo, "hi": hi, "off": True})
        self.decor_grid.setdefault((int(point[0] // 24), int(point[2] // 24)), []).append(entry["i"])
        self._rebuild_dynamic()
        self.broadcast(self._live_news(entry))
        return True
