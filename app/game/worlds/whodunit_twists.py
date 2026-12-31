"""The twists of Whodunit's newer places (app/game/worlds/whodunit.py).

The first twelve places keep their twists in the world itself (its
``_tw_<kind>_<stage>`` methods).  Every place built since that brings a twist
of its own names it in ``extra["twist"]``, and the world makes the matching
:class:`Twist` at the start of each case and hands it the case wherever a
twist can matter.  The class says *when* it comes round (``every``, ``lasts``,
``warns``; the place's ``extra`` may say otherwise) and what it is like
(``dark``, ``shadows``, ``faceless``, ``mute``); its hooks say what it does:

the case      ``setup`` read the place, ``live`` the case starts, ``warn``,
              ``on``, ``run`` (every tick of it), ``off``, ``tick`` (every tick
              of the case, on or not: what the place always does)
guests        ``chat`` what is said, ``move_scale`` how fast they go,
              ``can_jump``, ``what_here`` / ``do`` what holding E does where they
              stand, ``left`` somebody is gone
blood         ``noise`` a knife swung or thrown, a shot, ``spare`` a guest about
              to be hit, ``targets`` / ``struck`` things of its own a blade or a
              bullet can find, ``murder``, ``caught``, ``misfire``, ``killed``,
              ``body``, ``found``
the case file ``clue``, ``hint`` words (and more) of its own
the clients   ``snapshot`` (every tick, ``ax.tw``), ``hud`` (the state, ``wd.tw``),
              ``me`` (one player's own, ``arena.me.tw``), ``join``
the bots      ``bot`` a whole turn, ``flee`` somewhere to be instead, ``job`` an
              errand, ``sight`` how far they see, ``witness`` whom they saw,
              ``believe`` what they make of it, ``context``
the tests     ``tests`` / ``selftest`` / ``observe`` (tools/eventtests.py)

Every hook does nothing until it is written.  What a twist does *to* the
case it does through the helpers below them (``teleport``, ``swap``,
``faces``, ``solids``, ``push``, ``drop``, ``hold``, ``carry``, ``suspect``,
``announce``...), which see to the clients and the bots.  What happens goes
out with ``say(what, **data)``: the place's own script hears it as
``message(msg)`` with ``msg.what`` (static/js/worlds/whodunit_twists.js has
the client's half of all this).
"""
from __future__ import annotations

import heapq
import math
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple, Union

from .. import instance as engine
from ..instance import EYE_HEIGHT, PLAYER_SIZE, WALK_SPEED, Player

# what holding E does where somebody stands: (kind, key, seconds, label)
Act = Tuple[str, Any, float, str]
Box = Tuple[Sequence[float], Sequence[float]]

# faster than this (units a second) is running: a guest runs at 22 and, with
# Shift held, walks at 10
RUNNING = 13.0

KINDS: Dict[str, type] = {}


def register(cls: type) -> type:
    KINDS[cls.kind] = cls
    return cls


def make(world, kind: str) -> Optional["Twist"]:
    cls = KINDS.get(kind)
    return cls(world) if cls is not None else None


def flat(a: Sequence[float], b: Sequence[float]) -> float:
    """How far apart two places are on the floor plan."""
    return math.hypot(a[0] - b[0], a[2] - b[2])


def r2(values: Sequence[float], places: int = 2) -> List[float]:
    return [round(v, places) for v in values]


def box_at(pos: Sequence[float], width: float = PLAYER_SIZE[0], height: float = PLAYER_SIZE[1],
           depth: float = PLAYER_SIZE[2]) -> Box:
    """A body's box standing at ``pos`` (a guest's, unless told otherwise)."""
    return ([pos[0] - width / 2.0, pos[1], pos[2] - depth / 2.0],
            [pos[0] + width / 2.0, pos[1] + height, pos[2] + depth / 2.0])


class Twist:
    """The do-nothing twist every real one starts from."""

    kind = ""
    # "the golem": what a bot calls it, and the tests
    title = ""
    # when it comes round, unless the place's extra says (twist_every,
    # twist_for, twist_warn): how long between two, how long one lasts and
    # how long before it the warning goes out (0: no warning).  The first of
    # a case comes a little sooner.
    every: Tuple[float, float] = (35.0, 50.0)
    lasts = 12.0
    warns = 5.0
    # the banner's words, if they are not in the place's script: warn,
    # warnSub, on, onSub, off, colour, chip, warnSound, onSound, offSound
    text: Dict[str, str] = {}
    # while it is on: nobody sees far (the lights, a fog)...
    dark = False
    # ...a murder counts for In the Shadows...
    shadows = True
    # ...nobody can tell who anybody is (the witnesses only know that it
    # happened: hide the names in the script's nameTag too)...
    faceless = False
    # ...and nobody can say a word: the notice they get for trying
    mute = ""
    # a badge stat of its own for catching the murderer while it is on
    badge = ""
    # what the headless tests check once it has come round:
    # (name, ok(counts), detail(counts))
    tests: Tuple[Tuple[str, Callable[[Dict[str, int]], bool],
                       Callable[[Dict[str, int]], Any]], ...] = ()

    def __init__(self, world):
        self.w = world
        self.area: Dict[str, Any] = {}
        self.extra: Dict[str, Any] = {}
        self.points: Dict[str, List[Dict[str, Any]]] = {}

    # =========================================================== the case
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any],
              points: Dict[str, List[Dict[str, Any]]]) -> None:
        """A new case (a new Twist is made for each): read the place's marks.
        Its solids are as the map has them and the roles are not dealt yet."""

    def live(self, moment: float) -> None:
        """The countdown is over."""

    def warn(self, moment: float) -> None:
        """It is on its way: the warning has just gone out."""

    def on(self, moment: float) -> None:
        """It begins."""

    def run(self, playing: List[Player], dt: float, moment: float) -> None:
        """Every tick while it is on, with everybody still in the case."""

    def off(self, moment: float) -> None:
        """It is over (or the case is): put right whatever it did."""

    def tick(self, playing: List[Player], dt: float, moment: float) -> None:
        """Every tick of the case, whether it is on or not."""

    # ============================================================= guests
    def chat(self, player: Player, text: str) -> Optional[str]:
        """Somebody the living can hear says something (a bot's line too, or
        a latecomer's, watching): what is heard, or None for nothing at all
        (say why with ``note``).  The dead talk among themselves, unasked."""
        return text

    def move_scale(self, player: Player) -> Optional[float]:
        """How fast ``player`` goes just now, 1.0 the usual (None: no
        opinion).  The player's own browser is told, so nobody is pulled
        back; a bot's legs obey it too."""
        return None

    def can_jump(self, player: Player) -> bool:
        return True

    def what_here(self, player: Player, moment: float) -> Optional[Act]:
        """What holding E does where ``player`` stands: (kind, key, seconds,
        label), or None.  0 seconds is at a press.  The label is the prompt."""
        return None

    def do(self, player: Player, kind: str, key: Any, moment: float) -> None:
        """The hold is done: do it."""

    def left(self, player: Player) -> None:
        """``player`` has gone from the server."""

    # ============================================================== blood
    def noise(self, player: Player, how: str) -> None:
        """A knife is swung ("stab") or thrown ("throw"), the revolver goes
        off ("shot"), whatever comes of it, at any time."""

    def spare(self, attacker: Player, victim: Player, how: str) -> bool:
        """``victim`` is about to be hit (``how``: "stab", "throw" or
        "shot"): True and nothing comes of it."""
        return False

    def targets(self, player: Player) -> Iterable[Tuple[Any, Sequence[float], Sequence[float]]]:
        """Things of its own that ``player``'s knife or shot could find:
        (key, low corner, high corner) each (see ``box_at``)."""
        return ()

    def struck(self, player: Player, key: Any, how: str, at: Sequence[float]) -> bool:
        """One of them was hit, at ``at``.  True gives the blow back: no
        reload, no waiting for the knife."""
        return False

    def murder(self, murderer: Player, victim: Player) -> None:
        """A guest has been murdered (while it is on)."""

    def caught(self, shooter: Player, murderer: Player) -> None:
        """The murderer has been shot (while it is on)."""

    def misfire(self, shooter: Player, victim: Player) -> None:
        """The detective has shot an innocent (while it is on)."""

    def killed(self, victim: Player, killer: Optional[Player], weapon: str) -> None:
        """Somebody is dead, of anything, at any time."""

    def body(self, body: Dict[str, Any], victim: Player, murderer: Optional[Player]
             ) -> Optional[Dict[str, Any]]:
        """A body lies where ``victim`` fell: anything more the clients should
        draw of it, for good (their ``body`` hook gets it).  ``murderer`` is
        whoever knifed them, None for any other death.  Never send who."""
        return None

    def found(self, player: Player, body: Dict[str, Any], moment: float) -> None:
        """The first guest (never the one who did it) to come upon a body:
        within ten steps, with a clear view.  ``body``: id, p, yaw, name, at,
        by (the murderer's pid, 0 for none), tw (what ``body`` returned)."""

    # ====================================================== the case file
    def clue(self, player: Player, clue: Dict[str, Any]) -> Optional[str]:
        """An innocent has picked up a clue: a line about it for everybody,
        or None."""
        return None

    def hint(self, kind: str, msg: Dict[str, Any], killers: List[Player]) -> None:
        """The case file gives up a hint ("seen", "trail", "suspects",
        "glimpse"): change what everybody but a murderer is told --
        ``msg["sub"]`` is the banner's second line in your own words."""

    # ======================================================== the clients
    def snapshot(self) -> Any:
        """What moves, every tick and through the countdown too (``data(tw)``
        in the script): keep it small, or None for nothing."""
        return None

    def hud(self) -> Dict[str, Any]:
        """What the HUD says of it, a time or two a second."""
        return {}

    def me(self, player: Player) -> Dict[str, Any]:
        """One player's own share of it, sent when it changes."""
        return {}

    def join(self, player: Player) -> None:
        """Somebody has just come in: tell them what they missed."""

    # =========================================================== the bots
    def bot(self, brain, role: str) -> bool:
        """A bot's whole turn (a few times a second, on or not): True if you
        took it.  ``role``: "murderer", "detective", "hero", "innocent"."""
        return False

    def flee(self, brain, role: str) -> Union[None, Sequence[float], Tuple[Sequence[float], str]]:
        """Somewhere this bot had better be, before anything else: a point,
        or (point, "keeping clear of the golem"), or None."""
        return None

    def job(self, brain, role: str) -> Optional[Dict[str, Any]]:
        """An errand worth running for this bot right now, unless it has a
        murderer behind it (or a victim in front): {"at": point, "say": "going
        to the cabinet"} and, if you like, "r" how near is there (2.5), "act":
        True to hold E there, "into": True to walk right onto the point, "key"
        a name for the way there, "urgent": True to drop everything for it."""
        return None

    def sight(self, a: Sequence[float], b: Sequence[float]) -> Optional[float]:
        """How far somebody at ``a`` could make out somebody at ``b`` while it
        is on (None: the usual, or the dark's if it is ``dark``)."""
        return None

    def witness(self, bot: Player, murderer: Player) -> Optional[Player]:
        """A bot has just seen a murder done while it is on: whom it takes
        for the murderer, or None if it could not say."""
        return None if self.faceless else murderer

    def believe(self, bot: Player, who: Player, amount: float, how: str) -> float:
        """A bot is about to think worse of ``who`` by ``amount`` (1.0 is
        certain): what it really makes of it.  ``how``: "saw" the murder,
        "knife" (saw it drawn), "heard" (somebody said so), "hint" (the case
        file), "twist" (your own ``suspect``)."""
        return amount

    def context(self) -> List[str]:
        """Lines for the language model's picture of the case."""
        return []

    # ========================================================== the tests
    def observe(self) -> Dict[str, Any]:
        return {}

    def selftest(self, result: Dict[str, Any]) -> List[Tuple[str, bool, Any]]:
        """Rows for tools/eventtests.py: (name, passed, detail).  Go by the
        world's ``counts`` (this may be a twist fresh made, never set up)."""
        c = self.w.counts
        return [(name, bool(ok(c)), detail(c)) for name, ok, detail in self.tests]

    # ===================================================== what it can do
    # ---- asking
    @property
    def on_now(self) -> bool:
        return bool(self.w.twist.get("on"))

    @property
    def coming(self) -> bool:
        """The warning has gone out."""
        return self.w.twist_warning()

    @property
    def left_of_it(self) -> float:
        return max(0.0, self.w.twist["until"] - engine.now()) if self.on_now else 0.0

    @property
    def rng(self):
        return self.w.rng

    def guests(self) -> List[Player]:
        """Everybody still in the case, people and bots."""
        return self.w.playing()

    def killers(self) -> List[Player]:
        return [p for p in self.w.playing() if self.w.is_murderer(p)]

    def is_murderer(self, player: Player) -> bool:
        return self.w.is_murderer(player)

    def player(self, pid: int) -> Optional[Player]:
        """Whoever has this pid, if they are still in the case."""
        p = self.w.players.get(pid)
        return p if p is not None and self.w.in_play(p) else None

    def marks(self, kind: str) -> List[List[float]]:
        """Where the place's marks of a kind are (their other fields are in
        ``self.points[kind]``)."""
        return [list(m["p"]) for m in self.points.get(kind) or []]

    def place(self, pos: Sequence[float]) -> str:
        """The name of the room at ``pos`` ("the library")."""
        return self.w._place(pos)

    def name(self, player: Player) -> str:
        """What everybody reads over ``player``'s head just now."""
        return self.w.name_of(player)

    def speed(self, player: Player) -> float:
        return math.hypot(player.vel[0], player.vel[2])

    def running(self, player: Player) -> bool:
        """Faster than a walk (a person walks with Shift held)."""
        return self.speed(player) > RUNNING

    def near(self, player: Player, point: Sequence[float], r: float, dy: float = 4.0) -> bool:
        return flat(player.pos, point) <= r and abs(player.pos[1] - point[1]) <= dy

    def nearest(self, pos: Sequence[float], players: Optional[Iterable[Player]] = None,
                reach: float = 1e9) -> Optional[Player]:
        best, best_d = None, reach
        for p in self.guests() if players is None else players:
            d = math.dist(p.pos, pos)
            if d < best_d:
                best, best_d = p, d
        return best

    def sees(self, a: Sequence[float], b: Sequence[float]) -> bool:
        """A clear line from head height at ``a`` to chest height at ``b``."""
        return self.w.line_of_sight([a[0], a[1] + EYE_HEIGHT, a[2]], [b[0], b[1] + 3.0, b[2]])

    def onlookers(self, pos: Sequence[float], but: Sequence[Player] = ()) -> List[Player]:
        """Everybody (``but`` them) who could make out somebody at ``pos`` as
        things are: the walls, the dark, what ``sight`` says."""
        w = self.w
        return [p for p in w.playing() if p not in but and
                math.dist(p.pos, pos) <= w.sight_between(p.pos, pos) and self.sees(p.pos, pos)]

    def ground(self, pos: Sequence[float]) -> List[float]:
        """The floor under ``pos``."""
        return self.w._ground(pos)

    def spot_near(self, pos: Sequence[float], radius: float = 12.0, tries: int = 12
                  ) -> Optional[List[float]]:
        """Somewhere a guest can stand near ``pos``, on its floor, that can
        be walked to."""
        nav = self.w._nav()
        if nav is None or not nav.ready:
            return None
        for _ in range(tries):
            node = nav.random_node(self.rng, pos, radius)
            if node >= 0:
                q = nav.point(node)
                if abs(q[1] - pos[1]) < 4.0 and self.w._reachable(q):
                    return q
        return None

    def route(self, a: Sequence[float], b: Sequence[float], budget: int = 3000) -> List[List[float]]:
        """The way a guest would walk from a to b, as points (as near as it
        could get, if there is none; at most one or two of these a tick)."""
        w = self.w
        nav = w._nav()
        if nav is None or not nav.ready:
            return []
        start, goal = nav.nearest(a, 2, standing=True), nav.nearest(b, 3)
        nodes = nav.astar(start, goal, budget) if start >= 0 and goal >= 0 else None
        if not nodes:
            return []
        return nav.smooth(a, nodes, 12, los=lambda p, q: w.line_of_sight(
            [p[0], p[1] + 1.2, p[2]], [q[0], q[1] + 1.2, q[2]]))

    # ---- telling
    def say(self, what: str, **data: Any) -> None:
        """Something happened: every client's ``message(msg)`` gets it."""
        msg = {"t": "wdx", "k": "tw", "what": what}
        msg.update(data)
        self.w.broadcast(msg)

    def tell(self, player: Player, what: str, **data: Any) -> None:
        """The same, to one player."""
        msg = {"t": "wdx", "k": "tw", "what": what}
        msg.update(data)
        player.send(msg)

    def announce(self, title: str, sub: str = "", kind: str = "area", ms: int = 3000,
                 sound: str = "", to: Optional[Player] = None) -> None:
        """A banner across the screen, with no script needed.  ``kind`` is its
        colour: "area", "go" (good), "red" (bad)."""
        msg = {"t": "wdx", "k": "banner", "title": title, "sub": sub, "kind": kind, "ms": ms,
               "sound": sound}
        if to is None:
            self.w.broadcast(msg)
        else:
            to.send(msg)

    def note(self, text: str, to: Optional[Player] = None, kind: str = "") -> None:
        """A line in the corner of the screen ("good", "bad" or plain)."""
        msg = {"t": "wdx", "k": "note", "m": text, "kind": kind}
        if to is None:
            self.w.broadcast(msg)
        else:
            to.send(msg)

    def sound(self, name: str, at: Optional[Sequence[float]] = None, vol: float = 1.0) -> None:
        """Play a registered sound for everybody (quieter further from ``at``)."""
        self.w.broadcast({"t": "wdx", "k": "sound", "n": name, "v": vol,
                          "p": r2(at) if at is not None else None})

    def event(self, kind: str, player: Optional[Player] = None, **data: Any) -> None:
        """A speech event of the place's own (its data module's SPEECH): the
        bots hear of it (each kind every five seconds at most)."""
        self.w._event(kind, player, "", **data)

    def refresh(self) -> None:
        """Send ``hud()`` now rather than within the second."""
        self.w._broadcast_state()

    # ---- keeping score
    def count(self, key: str, amount: int = 1) -> None:
        """What happened, for ``tests`` (kept from case to case)."""
        self.w.counts[key] = self.w.counts.get(key, 0) + amount

    def score(self, player: Player, points: int = 0, stat: str = "", badge: str = "") -> None:
        """Points on the board (never to a murderer in the middle of a case:
        a score that jumped would give them away), a round stat, a badge."""
        if points and not self.is_murderer(player):
            player.score += points
        if stat:
            self.w._stat(player, stat)
        if badge:
            self.w.badge(player, badge)

    # ---- moving people
    def teleport(self, player: Player, pos: Sequence[float], yaw: Optional[float] = None,
                 fx: str = "") -> None:
        """Put ``player`` somewhere else at once, facing ``yaw`` if given.
        ``fx`` "smoke" leaves a puff at both ends (the script's ``moved(msg)``
        may draw something better)."""
        self.w.teleport(player, pos, yaw, fx)

    def swap(self, a: Player, b: Player, fx: str = "smoke") -> None:
        """Two guests change places: each stands where the other stood."""
        pa, pb = self.w.standing(a), self.w.standing(b)
        self.w.teleport(a, pb, None, fx)
        self.w.teleport(b, pa, None, fx)

    def push(self, player: Player, vx: float, vz: float, vy: float = 0.0, hold: float = 0.35) -> None:
        """Shove somebody: a person is knocked (30 is a hard one), a bot's
        body drifts for ``hold`` seconds."""
        self.w.push(player, vx, vz, vy, hold)

    def drop(self, player: Player) -> None:
        """The floor is gone from under ``player``: let them fall.  (Opening
        a solid with ``solids`` does this for whoever stood on it.)"""
        self.w.drop(player)

    def hold(self, player: Player, seconds: float) -> None:
        """Nobody goes anywhere: held where they stand (0 lets go)."""
        self.w.hold_fast(player, seconds)

    def carry(self, player: Player, pos: Sequence[float]) -> None:
        """Carried bodily: they are at ``pos``, held, and stay so for as long
        as this is called every tick; ``let_go`` puts them down."""
        self.w.carry(player, pos)

    def let_go(self, player: Player, pos: Optional[Sequence[float]] = None) -> None:
        """Put down whoever was carried: where they are, or at ``pos``."""
        self.w.let_go(player, pos)

    def show_knife(self, player: Player) -> bool:
        """If ``player`` is a murderer, their knife is in their hand for all
        to see (call it every tick to keep it there)."""
        if not self.is_murderer(player):
            return False
        self.w._draw(player)
        return True

    # ---- who is who
    def faces(self, seen_as: Dict[int, int], what: str = "both") -> None:
        """Have guests taken for one another: {pid: the pid they are seen
        as}.  Their names, their looks or ``both`` change on every screen, in
        the chat and in the feed; {} gives everybody their own back."""
        self.w.set_faces(seen_as, what)

    # ---- the place
    def solids(self, keys: Union[str, Iterable[str]], on: bool) -> List[str]:
        """Switch some of the place's solids (``b.dynamic(key, parts, on,
        group)``) by key or by group.  Whoever is in the way of one coming
        down is put beside it, whoever stood on one that goes falls, and the
        bots go round.  Returns the keys that changed."""
        return self.w.switch_solids(self._names(keys), on)

    @staticmethod
    def _names(keys: Union[str, Iterable[str]]) -> List[str]:
        return [keys] if isinstance(keys, str) else list(keys)

    def pick_solids(self, keys: Union[str, Iterable[str]], n: int, on: bool = True) -> List[str]:
        """Up to ``n`` of these solids, at random, that can all be switched
        ``on`` (or off) and leave every room a way in: switch what it returns.
        It walks the place for each one it tries, some milliseconds a time:
        once, when the warning goes out, not every tick."""
        return self.w.pick_solids(self._names(keys), n, on)

    def cut_by(self, keys: Union[str, Iterable[str]], on: bool = True) -> List[str]:
        """The rooms switching these would cut off (nothing is switched)."""
        return self.w.cut_by(self._names(keys), on)

    def keep_off(self, keys: Union[str, Iterable[str]], on: bool = True) -> None:
        """Have the bots' ways go round the tops of these solids while they
        are still there -- a hatch that is blinking.  (Opening one, or
        ``on`` False, ends it.  Who stands on one already: ``step_off``.)"""
        self.w.keep_off(self._names(keys), on)

    def standing_on(self, player: Player, keys: Union[str, Iterable[str]]) -> bool:
        """Is ``player`` standing on one of these solids?"""
        dynamics = self.area.get("dynamic") or {}
        return self.w._on_top(player.pos, [box for k in self.w.solid_names(self._names(keys))
                                           for box in dynamics[k].get("boxes") or []])

    def solid_on(self, key: str) -> bool:
        return bool(self.w.dyn_on.get(key))

    def solid_keys(self, group: str = "") -> List[str]:
        """The keys of the place's solids (of one group)."""
        return [k for k, d in sorted((self.area.get("dynamic") or {}).items())
                if not group or d.get("group") == group]

    # ---- the bots
    def bots(self) -> List[Any]:
        """The brains of the bots still in the case (``brain.p`` the player)."""
        return [p.brain for p in self.w.playing() if p.brain is not None]

    def go(self, brain, point: Sequence[float], key: str = "tw") -> None:
        """Send a bot somewhere, stairs and all (it stops two steps short)."""
        self.w._go(brain, point, key)

    def stand(self, brain) -> None:
        """Have a bot stay where it is."""
        brain.waypoints = []

    def step_off(self, brain) -> bool:
        """Have a bot get off a spot that is shut (a blinking hatch): straight
        to the nearest that is not.  False if it stands on none."""
        nav = self.w._nav()
        closed = getattr(nav, "closed", None)
        if not closed or not nav.ready:
            return False
        node = nav.grid.nearest(brain.p.pos, 1, standing=True)
        if node < 0 or node not in closed:
            return False
        node = nav.nearest(brain.p.pos, 4)
        if node < 0:
            return False
        brain.waypoints = [nav.point(node)]
        return True

    def attack(self, brain, at: Sequence[float]) -> bool:
        """A bot goes for whoever it thinks is standing at ``at`` (a phantom it
        has fallen for): a shot, if it has the revolver, loaded; a stab, if it
        is a murderer and near enough.  True if it struck."""
        w, p = self.w, brain.p
        if w.armed(p):
            if engine.now() < p.reload_until:
                return False
            direction = w._face(brain, [at[0], at[1] + 2.8, at[2]])
            if p.stowed or p.slot != 0:
                w.handle_slot(p, {"i": 0})
            w.shoot(p, direction, [p.pos[0], p.pos[1] + EYE_HEIGHT, p.pos[2]])
            return True
        if w.is_murderer(p) and math.dist(p.pos, at) < 5.5 and \
                engine.now() >= p.extra.get("wd_stab_at", 0.0):
            w._draw(p)
            w.stab(p, w._face(brain, [at[0], at[1] + 2.6, at[2]]))
            w._stow_later(p)
            return True
        return False

    def doing(self, brain, text: str) -> None:
        self.w.doing(brain, text)

    def callout(self, brain, lines: Sequence[str], key: str, chance: float = 0.3,
                every: float = 40.0) -> bool:
        """A bot says one of ``lines`` in the chat, now and then."""
        return self.w.callout(brain, lines, key, chance=chance, every=every)

    def suspect(self, bot: Player, who: Player, amount: float) -> None:
        """A bot thinks worse of ``who`` (0.45 keeps an eye on them, 0.7 runs
        from them, a detective shoots somewhere past that)."""
        self.w._suspect(bot, who, amount, engine.now(), how="twist")

    def lead(self, pos: Sequence[float], bots: Optional[Iterable[Player]] = None) -> None:
        """Word gets round of where the murderer is: the detectives go and
        look (what the SEEN hint does for them)."""
        moment = engine.now()
        for p in self.guests() if bots is None else bots:
            if p.brain is not None and not self.is_murderer(p):
                self.w._mind(p)["lead"] = (list(pos), moment)


# ============================================================ things that walk
class Walker:
    """Something of a twist's own that goes about the place: send it along a
    list of points and step it every tick.  It is nothing to anybody's
    physics; what it does to people is the twist's business."""

    def __init__(self, key: int, pos: Sequence[float], yaw: float = 0.0, speed: float = 10.0,
                 width: float = PLAYER_SIZE[0], height: float = PLAYER_SIZE[1],
                 depth: float = PLAYER_SIZE[2], turn: float = 9.0):
        self.id = key
        self.pos = [float(v) for v in pos]
        self.yaw = float(yaw)
        self.speed = speed
        self.turn = turn
        self.size = (width, height, depth)
        self.path: List[List[float]] = []
        self.moving = False
        self.data: Dict[str, Any] = {}

    def send(self, points: Iterable[Sequence[float]]) -> None:
        self.path = [[float(v) for v in p] for p in points]

    def face(self, point: Sequence[float]) -> None:
        self.yaw = math.atan2(point[0] - self.pos[0], point[2] - self.pos[2])

    def step(self, dt: float) -> bool:
        """Along its way; True when it is at the end of it."""
        left = self.speed * dt
        want = None
        moved = False
        while self.path and left > 1e-9:
            q = self.path[0]
            dx, dz = q[0] - self.pos[0], q[2] - self.pos[2]
            d = math.hypot(dx, dz)
            if d > 1e-3:
                want = math.atan2(dx, dz)
            if d <= left:
                self.pos = list(q)
                self.path.pop(0)
                left -= d
                moved = moved or d > 1e-3
            else:
                k = left / d
                self.pos = [self.pos[i] + (q[i] - self.pos[i]) * k for i in range(3)]
                left = 0.0
                moved = True
        self.moving = moved
        if want is not None:
            off = math.atan2(math.sin(want - self.yaw), math.cos(want - self.yaw))
            self.yaw += max(-self.turn * dt, min(self.turn * dt, off))
        return not self.path

    def box(self) -> Box:
        return box_at(self.pos, *self.size)

    def row(self, *more: Any) -> List[Any]:
        """Its line of a snapshot, as ``api.movers`` reads them: [id, x, y, z,
        yaw, moving, ...more]."""
        return [self.id] + r2(self.pos) + [round(self.yaw, 2), 1 if self.moving else 0] + list(more)


class Doubles:
    """Phantom guests: each looks exactly like somebody who is really here --
    their avatar, their name over it -- and goes from room to room the way a
    guest does.

    A twist keeps one of these (made in ``setup``), adds to it when it
    begins, steps it in ``run``, and passes ``targets()`` and ``rows()`` on from
    its hooks: a double's id is the key ``struck`` gets, and the script draws
    the rows with ``api.doubles``."""

    def __init__(self, twist: Twist, speed: float = WALK_SPEED):
        self.tw = twist
        self.speed = speed
        self.all: Dict[int, Walker] = {}

    def add(self, who: int, pos: Sequence[float], yaw: float = 0.0) -> Walker:
        """A double of the guest with pid ``who``, standing at ``pos``."""
        w = self.tw.w
        double = Walker(w.next_id, pos, yaw, self.speed)
        w.next_id += 1
        double.data.update({"who": int(who), "wait": engine.now() + self.tw.rng.uniform(0.2, 1.0)})
        self.all[double.id] = double
        return double

    def step(self, dt: float, moment: float) -> None:
        planned = False
        for double in self.all.values():
            if not double.step(dt):
                continue
            wait = double.data.get("wait")
            if wait is None:
                double.data["wait"] = moment + self.tw.rng.uniform(0.6, 3.0)
            elif moment >= wait and not planned:
                # one way worked out a tick, somewhere not too far
                planned = True
                double.data["wait"] = None
                rooms = [q for q in self.tw.marks("roam") if 8.0 < math.dist(q, double.pos) < 70.0]
                if rooms:
                    double.send(self.tw.route(double.pos, self.tw.rng.choice(rooms), 1500))

    def targets(self) -> List[Tuple[Any, Sequence[float], Sequence[float]]]:
        return [(key, *double.box()) for key, double in self.all.items()]

    def rows(self) -> List[List[Any]]:
        """[id, whose double, x, y, z, yaw, moving] each."""
        return [[d.id, d.data["who"]] + d.row()[1:] for d in self.all.values()]

    def pop(self, key: Any) -> Optional[Walker]:
        return self.all.pop(key, None)

    def clear(self) -> None:
        self.all = {}


class Trail:
    """A way marked out for something the bots' graph is no use to (a golem
    three times a guest's height fits through none of their doors): marks of
    one kind, each with its number ``i`` and the numbers of the ones it joins
    in ``to`` -- both ways; with no ``to`` at all each joins the next."""

    def __init__(self, marks: Iterable[Dict[str, Any]]):
        rows = sorted(marks, key=lambda m: m.get("i", 0))
        self.nodes: List[List[float]] = [list(m["p"]) for m in rows]
        at = {m.get("i", k): k for k, m in enumerate(rows)}
        links: List[set] = [set() for _ in rows]
        bare = not any(m.get("to") for m in rows)
        for k, m in enumerate(rows):
            joins = [at[i] for i in m.get("to") or () if i in at]
            if bare and k + 1 < len(rows):
                joins = [k + 1]
            for j in joins:
                if j != k:
                    links[k].add(j)
                    links[j].add(k)
        self.links: List[List[int]] = [sorted(s) for s in links]

    def nearest(self, pos: Sequence[float]) -> int:
        """The number of the node closest to ``pos`` (-1 with none)."""
        return min(range(len(self.nodes)), key=lambda k: math.dist(self.nodes[k], pos), default=-1)

    def route(self, a: int, b: int) -> List[int]:
        """The shortest way from node a to node b, a left out."""
        if a == b or a < 0 or b < 0:
            return []
        dist, prev = {a: 0.0}, {}
        todo = [(0.0, a)]
        while todo:
            d, n = heapq.heappop(todo)
            if n == b:
                break
            if d > dist.get(n, 1e18):
                continue
            for m in self.links[n]:
                nd = d + math.dist(self.nodes[n], self.nodes[m])
                if nd < dist.get(m, 1e18):
                    dist[m], prev[m] = nd, n
                    heapq.heappush(todo, (nd, m))
        if b not in prev:
            return []
        out = [b]
        while prev[out[-1]] != a:
            out.append(prev[out[-1]])
        return out[::-1]

    def way(self, pos: Sequence[float], to: Sequence[float]) -> List[List[float]]:
        """The points to walk from ``pos`` to as near ``to`` as the trail
        goes."""
        a, b = self.nearest(pos), self.nearest(to)
        if a < 0:
            return []
        steps = self.route(a, b)
        # already past the first node on the way to the second: do not go back
        if steps and math.dist(pos, self.nodes[steps[0]]) <= math.dist(self.nodes[a], self.nodes[steps[0]]):
            return [self.nodes[k] for k in steps]
        return [self.nodes[a]] + [self.nodes[k] for k in steps]
