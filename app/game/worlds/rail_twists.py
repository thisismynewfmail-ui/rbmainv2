"""The twists of Rail Rivals' newer railroads (app/game/worlds/rail_rivals.py).

Dustbowl Gulch, Silverpine Pass, Redrock Mesa and Lantern Deep keep their
twists in the world itself.  Every line built since names one of these by
its area's ``extra["twist"]``; the world makes the matching :class:`Twist`
at the start of each race and hands it the race at every point where a
twist can matter:

``setup``       read the area (its ``extra`` and ``points``), reset state
``on_live``     the race has started: start the clocks
``tick``        once a tick, with everybody playing
``limit``       how far a cart may roll right now, and why (a stop)
``drive``       a cart's speed this tick, when the twist moves it itself
``crew``        extra pushers the twist lends a cart (the circus elephant)
``what_here``   what holding E does where a player stands
``do``          the hold is done: do it
``state``       what the client draws and the HUD says
``carrying``    what a player has on their back (a rail, a bucket)
``drop``        a player died or the round ended: put it down
``flee``        a place a bot should get to, now (out of harm's way)
``bot_job``     an errand worth running for this bot right now
``job_valid``   is a bot's errand still worth running
``observe`` / ``selftest``  what the headless tests watch for

and, for a line that does something to more than the carts:

``pace``        how fast the line runs here (ice, a headwind)
``spawned`` / ``killed``  somebody came into the race, or went down in it
``push`` / ``gravity`` / ``can_jump``  what the place does to a bot's body
                (the client half does the same to a person's; ``shove``
                throws either)
``woken``       a sleeping race woke with its carts part-way down the line
``hold``        nobody real is here: put the twist's own clocks back

A twist's numbers are its own; what it shares with the old ones is the
vocabulary -- carts stop with a ``held`` reason, a hold of E is an ``act``
with a ``kind`` and a ``key``, and things that happen go out as ``rrx``
messages (``k`` = the twist's own kinds) and speech events (``rr_*``).

The lines built since the seventeenth keep theirs out of this file: each has
a module of its own (app/game/worlds/areas/rail_rivals/<line>.py), read by
name the first time a race is set up on it, which registers its twist here
under the line's own id -- or adds a dress of its own to ``SWEEP_STYLES`` or
``DRIFT_DRESS``.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import instance as engine
from .areas import rail_rivals as newer_lines

Act = Tuple[str, Any, float]
Stop = Tuple[float, str]

# the stat every newer line's twist counts its feats under: one badge for all
# of them (End of Track), where each of the older twists has two of its own
FEAT = "rr_feats"

# what comes down on the track on a ``drifts`` line, by the line's
# ``drift_style``: a newer line that lays something of its own on the rails
# (its rules module puts it in here) says how it is told -- "welcome", the
# line a joining player reads; "say", what a bot clearing it is doing;
# "job_lines", what one shouts; "event", the speech event when a cart stops
# for it; "award", (title, "cleared %d ...") -- and clearing it is a feat
DRIFT_DRESS: Dict[str, Dict[str, Any]] = {}


def flat(a: Sequence[float], b: Sequence[float]) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


class Twist:
    """The do-nothing twist every real one starts from."""

    kind = ""
    welcome = ""
    # one sentence a bot always has in mind here, on top of ``context`` (for a
    # line the language model has never been told about: what its twist is)
    brief = ""
    # speech the twist pushes, the stats its jobs count under, and the
    # end-of-round award for the best at it: (stat, title, "did %d things")
    jobs: Tuple[str, ...] = ()
    award: Optional[Tuple[str, str, str]] = None
    # acts that count their own progress (a dig shared by several diggers)
    continuous: Tuple[str, ...] = ()
    job_lines: Dict[str, List[str]] = {}

    def __init__(self, world):
        self.w = world

    # ------------------------------------------------------------ round
    def setup(self, area: Dict[str, Any], extra: Dict[str, Any],
              points: Dict[str, List[Dict[str, Any]]], moment: float) -> None:
        pass

    def on_live(self, moment: float) -> None:
        pass

    def tick(self, playing: List[Any], dt: float, moment: float) -> None:
        pass

    def woken(self, moment: float) -> None:
        """A sleeping race just woke, its carts part-way down the line
        (``cart.d``): catch up with them."""

    def hold(self, dt: float) -> None:
        """Nobody real is here, so the race is holding its breath: put every
        clock of the twist's own back by ``dt``."""

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment: float) -> Optional[Stop]:
        return None

    def pace(self, cart, moment: float) -> float:
        """How fast the line runs where the cart is: what the usual push is
        multiplied by (1 as ever, less into a headwind, more on ice)."""
        return 1.0

    def drive(self, cart, pushers: List[Any], contested: bool, braked: bool,
              dt: float, moment: float) -> Optional[float]:
        """A speed for the cart this tick (negative rolls it back), or None
        for the usual push-and-roll."""
        return None

    def crew(self, cart, moment: float) -> int:
        return 0

    def floor(self, cart) -> float:
        """How far back a cart this twist rolls back may go."""
        return 0.0

    # ------------------------------------------------------- holding E
    def what_here(self, player, moment: float) -> Optional[Act]:
        return None

    def do(self, player, kind: str, key: Any, moment: float) -> bool:
        return False

    def act_progress(self, player, act: Dict[str, Any]) -> Optional[float]:
        return None

    # ----------------------------------------------------------- people
    def carrying(self, player) -> str:
        return str(player.extra.get("carry") or "")

    def drop(self, player) -> None:
        player.extra.pop("carry", None)

    def move_scale(self, player) -> Optional[float]:
        return 0.86 if self.carrying(player) else None

    def can_jump(self, player) -> bool:
        return True

    def push(self, player) -> Optional[Tuple[float, float]]:
        """A drift (vx, vz) the place puts on a bot's body this tick -- a
        gale, a current, a belt underfoot -- or None.  A person's body is
        their browser's: the client half's ``afterStep`` moves it alike."""
        return None

    def gravity(self, player) -> float:
        """How hard gravity pulls on a bot's body here, 1 as ever (a
        person's is the client half's ``gravityScale``)."""
        return 1.0

    def spawned(self, player) -> None:
        """Somebody came into the race, or came back into it."""

    def killed(self, killer, victim, weapon: str) -> None:
        """Somebody went down (``killer`` None: the place did it)."""

    def me(self, player) -> Dict[str, Any]:
        kind = self.carrying(player)
        return {"carry": kind} if kind else {}

    def drown_what(self, player) -> Optional[str]:
        return None

    # ------------------------------------------------------------ state
    def state(self, moment: float) -> Dict[str, Any]:
        return {}

    def context(self) -> List[str]:
        return []

    # ------------------------------------------------------------- bots
    def urgent(self, brain) -> bool:
        return False

    def flee(self, brain) -> Optional[List[float]]:
        return None

    def carry_job(self, brain) -> Optional[Dict[str, Any]]:
        """Where a bot carrying something takes it."""
        return None

    def bot_job(self, brain, own, rival, moment: float) -> Optional[Dict[str, Any]]:
        return None

    def job_valid(self, job: Dict[str, Any], team: str) -> Optional[bool]:
        return None

    # ------------------------------------------------------------ tests
    def observe(self) -> Dict[str, Any]:
        return {}

    def selftest(self, observations: List[Dict[str, Any]]) -> List[Tuple[str, bool, Any]]:
        return []

    # -------------------------------------------------------- helpers
    def lane_team(self, lane: str) -> str:
        return self.w._lane_team(lane)

    def cart_on(self, lane: str):
        return self.w.carts.get(self.lane_team(lane))

    def near(self, player, point: Sequence[float], r: float, dy: float = 4.0) -> bool:
        return flat(player.pos, point) <= r and abs(player.pos[1] - point[1]) <= dy

    def band(self, points: Sequence[Sequence[float]]):
        """A path of [x, y, z] points in world coordinates (an ``extra`` has
        them through ``b.at``) as a line like the carts' own: ``at``,
        ``height``, ``point``, ``project``, ``length``."""
        from .rail_rivals import Lane
        return Lane(points)

    def crossing(self, lane: str, band, reach: float = 1.0) -> Optional[Tuple[float, float]]:
        """Where a band crosses a company's line -- the distance along each --
        or None if it does not come within ``reach`` of it."""
        from .rail_rivals import _crossing
        path = self.w.lanes.get(lane)
        if path is None:
            return None
        d, s = _crossing(path, band)
        x, z, _ = path.at(d)
        return (d, s) if band.project(x, z)[1] <= reach else None

    def event(self, kind: str, player, team: str, **extra: Any) -> None:
        self.w._event(kind, player, team, **extra)

    def send(self, msg: Dict[str, Any]) -> None:
        self.w.broadcast(msg)

    def stat(self, player, key: str, amount: float = 1.0) -> None:
        self.w._stat(player, key, amount)

    def score(self, player, points: int, stat: str = "", badge: str = "") -> None:
        player.score += points
        if stat:
            self.stat(player, stat)
        if badge:
            self.w.badge(player, badge)

    def shove(self, player, vx: float, vy: float, vz: float) -> None:
        """Throw somebody off their feet, this fast this way: a person's
        browser is told, a bot's body goes (rail_rivals.py ``bot_push``)."""
        if not player.alive:
            return
        moment = now()
        player.extra["launch_until"] = moment + 1.2
        if player.brain is None:
            player.send({"t": "knock", "v": [round(vx, 2), round(vy, 2), round(vz, 2)]})
            return
        player.extra["rr_shove"] = (vx, vz, moment + 0.35)
        if vy > 4.0:
            player.brain.airborne = True
            player.brain.vy = max(player.brain.vy, vy)

    def feat(self, player, points: int = 10, stat: str = "") -> None:
        """What a newer line's twist asks of a company, done: the score, the
        round's stat, and one towards End of Track."""
        self.score(player, points, stat, FEAT)


TWISTS: Dict[str, type] = {}


def register(cls: type) -> type:
    held = TWISTS.get(cls.kind)
    if held is not None and held.__module__ != cls.__module__:
        # two lines with one name for two twists would play by each other's
        # rules: a newer line's twist is named for the line
        raise ValueError("rail twist %r is %s's already" % (cls.kind, held.__module__))
    TWISTS[cls.kind] = cls
    return cls


def make(world, kind: str, area_id: str = "") -> Optional[Twist]:
    """The twist called ``kind``, for a race in ``world`` on ``area_id``
    (whose own rules are read first, if it is a line that brings any)."""
    if area_id:
        newer_lines.load(area_id)
    cls = TWISTS.get(kind)
    return cls(world) if cls is not None else None


def now() -> float:
    return engine.now()


# ======================================================== the railhead
RAIL_LEN = 6.0            # track one rail lays
LAY_R = 6.5               # how close to the railhead you lay one
LAY_HOLD = 1.1
PULL_HOLD = 2.0
STACK_R = 6.0
STACK_HOLD = 0.7


@register
class Railhead(Twist):
    """Golden Spike Summit: the line is not finished.

    Each lane has gaps (``extra["gaps"][lane]``: start and end distances) --
    graded and ballasted, no rails.  A cart stops at the end of what is
    laid.  Anybody can take a rail from a stack (``points["rails"]``) and
    carry it (slowly); a team lays its rails on its *own* line's first
    unfinished gap, a rail at a time, from the railhead -- before its cart
    gets there, if it is smart.  The other team can pull the last-laid rail
    back up while the cart is not on it, and walks off with it."""

    kind = "railhead"
    welcome = ("The line is not finished: carry rails from the stacks and hold E at "
               "your railhead to lay them. Pull up theirs before their cart gets there.")
    jobs = ("rails", "pulled")
    award = ("rails", "Spike Driver", "laid %d rails")
    job_lines = {"fetch_rail": ["getting rails", "rails for the railhead", "on rails"],
                 "pull_rail": ["pulling up their rails", "stealing a rail lol"]}

    def setup(self, area, extra, points, moment):
        self.gaps: Dict[str, List[Dict[str, Any]]] = {}
        for lane, spans in (extra.get("gaps") or {}).items():
            path = self.w.lanes.get(lane)
            if path is None:
                continue
            rows = []
            for span in spans:
                d0, d1 = float(span[0]), float(span[1])
                need = max(1, int(math.ceil((d1 - d0) / RAIL_LEN - 1e-6)))
                rows.append({"d0": d0, "d1": d1, "need": need, "laid": 0, "said": False})
            self.gaps[lane] = sorted(rows, key=lambda g: g["d0"])
        self.stacks = [list(m["p"]) for m in points.get("rails", [])]
        self.laid_total = 0
        self.pulled_total = 0
        self.carried = 0

    # ------------------------------------------------------------ lanes
    def open_gap(self, lane: str) -> Optional[Dict[str, Any]]:
        for gap in self.gaps.get(lane, []):
            if gap["laid"] < gap["need"]:
                return gap
        return None

    def head_d(self, gap: Dict[str, Any]) -> float:
        """How far along its line the laid track of a gap reaches."""
        return min(gap["d1"], gap["d0"] + gap["laid"] * RAIL_LEN)

    def head_point(self, lane: str, gap: Dict[str, Any]) -> List[float]:
        return self.w.lanes[lane].point(self.head_d(gap) + 1.5)

    def limit(self, cart, moment):
        gap = self.open_gap(cart.lane)
        if gap is None or cart.d > gap["d1"]:
            return None
        return (max(0.0, self.head_d(gap) - 3.5), "railhead")

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        team = player.team
        own = self.w.lane_for(team)
        carrying = self.carrying(player) == "rail"
        if carrying:
            gap = self.open_gap(own)
            if gap is not None and self.near(player, self.head_point(own, gap), LAY_R, 5.0):
                return ("lay", own, LAY_HOLD)
            return None
        if player.extra.get("coal"):
            return None
        # their railhead: pull up the last rail they laid
        for lane in self.gaps:
            if lane == own:
                continue
            gap = self.open_gap(lane)
            if gap is None or gap["laid"] <= 0:
                continue
            cart = self.cart_on(lane)
            if cart is not None and cart.d >= self.head_d(gap) - RAIL_LEN - 8.0:
                continue                      # the cart is on it: it stays down
            last = self.w.lanes[lane].point(self.head_d(gap) - RAIL_LEN / 2.0)
            if self.near(player, last, LAY_R, 5.0):
                return ("pull", lane, PULL_HOLD)
        for stack in self.stacks:
            if self.near(player, stack, STACK_R, 4.0):
                return ("rail", tuple(stack), STACK_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind == "rail":
            player.extra["carry"] = "rail"
            self.carried += 1
            player.send({"t": "rrx", "k": "rail", "on": 1})
            return True
        if kind == "lay":
            gap = self.open_gap(key)
            if gap is None or self.carrying(player) != "rail":
                return True
            player.extra.pop("carry", None)
            gap["laid"] += 1
            self.laid_total += 1
            self.score(player, 6, "rails", "rr_rails")
            done = gap["laid"] >= gap["need"]
            self.send({"t": "rrx", "k": "lay", "lane": key, "laid": gap["laid"],
                       "need": gap["need"], "by": player.username, "done": 1 if done else 0})
            if done:
                self.score(player, 10)
                self.event("rr_railhead", player, self.lane_team(key),
                           what=self.w._place(self.w.lanes[key].point(gap["d1"])))
            self.w._broadcast_state()
            return True
        if kind == "pull":
            gap = self.open_gap(key)
            if gap is None or gap["laid"] <= 0 or self.carrying(player):
                return True
            gap["laid"] -= 1
            self.pulled_total += 1
            player.extra["carry"] = "rail"
            self.score(player, 6, "pulled", "rr_rails_pulled")
            victim = self.lane_team(key)
            self.send({"t": "rrx", "k": "pull", "lane": key, "laid": gap["laid"],
                       "need": gap["need"], "by": player.username})
            self.event("rr_rail_pulled", player, victim)
            self.w._broadcast_state()
            return True
        return False

    # ------------------------------------------------------------ state
    def state(self, moment):
        out = {}
        for lane, gaps in self.gaps.items():
            out[lane] = [{"d0": round(g["d0"], 1), "d1": round(g["d1"], 1), "need": g["need"],
                          "laid": g["laid"]} for g in gaps]
        return {"gaps": out}

    def context(self):
        lines = []
        for lane in sorted(self.gaps):
            gap = self.open_gap(lane)
            if gap is not None:
                lines.append("%s's line has %d of %d rails laid at its next gap." % (
                    self.w.team_name(self.lane_team(lane)), gap["laid"], gap["need"]))
        return lines

    # ------------------------------------------------------------- bots
    def _carriers(self, team: str) -> int:
        return sum(1 for p in self.w.playing() if p.team == team and self.carrying(p) == "rail")

    def carry_job(self, brain):
        p = brain.p
        own = self.w.lane_for(p.team)
        gap = self.open_gap(own)
        if gap is None:
            # nowhere to lay it: put it down and get back to the race
            p.extra.pop("carry", None)
            return None
        return {"k": "lay", "at": self.head_point(own, gap), "r": LAY_R - 2.0,
                "key": "lay%s%d" % (own, int(gap["d0"])), "say": "laying a rail at the railhead"}

    def urgent(self, brain):
        return self.carrying(brain.p) == "rail"

    def _stack_near(self, pos) -> Optional[List[float]]:
        best, best_d = None, 1e9
        for stack in self.stacks:
            d = flat(stack, pos)
            if d < best_d:
                best, best_d = stack, d
        return best

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        role = brain.role
        twist = self.w.pct("twist")
        gap = self.open_gap(own.lane)
        if gap is not None and gap["d0"] - own.d < 320.0 and role in ("pusher", "flex") and \
                self._carriers(p.team) < 3 and rng.random() < 0.35 + twist * 0.6:
            head = self.head_point(own.lane, gap)
            stack = self._stack_near(head) if flat(head, p.pos) < 220 else self._stack_near(p.pos)
            if stack is not None:
                return {"k": "fetch_rail", "at": [stack[0], max(0.0, stack[1] - 1.4), stack[2]],
                        "r": STACK_R - 2.0, "key": "stack%d%d" % (int(stack[0]), int(stack[2])),
                        "say": "fetching a rail for the railhead", "for": 40.0}
        raiding = role == "raider" or (role == "flex" and rival.fraction > own.fraction + 0.08)
        theirs = self.open_gap(rival.lane)
        if raiding and theirs is not None and theirs["laid"] > 0 and \
                0.0 < theirs["d0"] - rival.d < 200.0 and rng.random() < 0.3 + twist * 0.5:
            last = self.w.lanes[rival.lane].point(self.head_d(theirs) - RAIL_LEN / 2.0)
            return {"k": "pull_rail", "lane": rival.lane, "at": last, "r": LAY_R - 2.0,
                    "key": "pull%s%d" % (rival.lane, int(theirs["d0"])),
                    "say": "pulling up their rails", "for": 35.0}
        return None

    def job_valid(self, job, team):
        kind = job["k"]
        if kind == "fetch_rail":
            own = self.w.lane_for(team)
            return self.open_gap(own) is not None
        if kind == "pull_rail":
            gap = self.open_gap(job["lane"])
            cart = self.cart_on(job["lane"])
            return gap is not None and gap["laid"] > 0 and \
                (cart is None or cart.d < self.head_d(gap) - RAIL_LEN - 8.0)
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"laid": self.laid_total, "pulled": self.pulled_total, "carried": self.carried,
                "open": sum(1 for gaps in self.gaps.values() for g in gaps if g["laid"] < g["need"])}

    def selftest(self, observations):
        laid = max([o.get("laid", 0) for o in observations] or [0])
        carried = max([o.get("carried", 0) for o in observations] or [0])
        return [("somebody carries rails from a stack", carried > 0, carried),
                ("somebody lays rails at a railhead", laid > 0, laid)]


# =========================================================== the sweep
SWEEP_EVERY = (50.0, 70.0)    # seconds between one and the next, uncalled
SWEEP_HOLD = 13.0             # how far short of the crossing a cart is held
SWEEP_CLEAR = 7.0             # how far past it a cart is clear of it
SWEEP_ROLL = 4.0              # how fast an abandoned cart is rolled back off it
SWEEP_DY = 7.0
SWEEP_WARN = 150.0            # how far off a coming head sends bots off the line
CALL_R = 4.6
CALL_HOLD = 2.5
CALL_REST = 14.0              # after one has gone by, how long before the next can be called
CALL_SOON = 14.0              # no calling one that is due sooner than this anyway

# (a newer line that sends something of its own down adds it here from its
# rules module, under the line's id, with every key these have: "called_event"
# and "beat_event" are its card's, "call_badge" and "beat_badge" are FEAT)
SWEEP_STYLES = {
    "freight": {"what": "the through freight", "held": "freight",
                "welcome": ("A through freight comes down the main line every minute or so. "
                            "When the crossing bells ring your cart is held short of the "
                            "crossing -- and anybody on the main line is in its way. Hold E "
                            "at a call box to call the next one down on their cart."),
                "context": "the through freight",
                "called_event": "rr_freight_called", "beat_event": "rr_beat_freight",
                "call_badge": "rr_freight_calls", "beat_badge": "rr_beat_freight",
                "award": ("called", "Train Dispatcher", "called the freight down %d times"),
                "job_lines": {"call": ["calling the freight down", "freight on them lol", "calling it in"]},
                "line": "the main line", "box": "a call box"},
    "stampede": {"what": "the stampede", "held": "stampede",
                 "welcome": ("Every minute or so the herd breaks and stampedes down the cattle "
                             "trail across both lines. Your cart is held short of the trail "
                             "while it runs -- and anybody on the trail is trampled. Hold E at "
                             "a corral gate to turn the herd loose on their cart."),
                 "context": "the stampede",
                 "called_event": "rr_stampede_called", "beat_event": "rr_beat_stampede",
                 "call_badge": "rr_stampede_calls", "beat_badge": "rr_beat_stampede",
                 "award": ("called", "Trail Boss", "turned the herd loose %d times"),
                 "job_lines": {"call": ["turning the herd loose", "stampede on them lol",
                                        "opening the corral gate"]},
                 "line": "the cattle trail", "box": "a corral gate"},
    "dragon": {"what": "the dragon dance", "held": "dragon",
               "welcome": ("Every minute or so the dragon dance comes down Dragon Avenue across both lines -- "
                           "drums, gongs, firecrackers and forty feet of dragon. Your cart is held short of the "
                           "avenue while it passes, and anybody in its way is knocked flat. Hold E at a "
                           "festival gong to start the next dance down on their cart."),
               "context": "the dragon dance",
               "called_event": "rr_dragon_called", "beat_event": "rr_beat_dragon",
               "call_badge": "rr_dragon_calls", "beat_badge": "rr_beat_dragon",
               "award": ("called", "Gong Master", "struck the gong %d times"),
               "job_lines": {"call": ["striking the gong", "dragon on them lol", "here comes the dragon"]},
               "line": "Dragon Avenue", "box": "a festival gong"},
}


@register
class Sweep(Twist):
    """Thunder Junction: something big comes through across both lines on
    a timetable -- a through freight on the main line (``extra["sweep"]``:
    its ``path`` in world coordinates, ``speed``, ``length``, ``half`` its
    half-width, ``style``).

    From the moment it sets off -- out of sight, beyond the area -- until
    its tail has cleared, each line's crossing is shut: a cart short of it
    is held at the stop line, and a cart already on it goes over if its own
    company pushes it, or is rolled back off it if they do not (or the
    other lot are on it).  Anybody on the line where it passes is killed.
    Anyone can hold E at a call box (``points["call"]``) to send the next
    one down now -- on the other cart, if they time it."""

    kind = "sweep"
    jobs = ("called", "beat")
    award = ("called", "Train Dispatcher", "called the freight down %d times")
    job_lines = {"call": ["calling the freight down", "freight on them lol", "calling it in"]}

    def setup(self, area, extra, points, moment):
        from .rail_rivals import Lane, _crossing
        spec = extra.get("sweep") or {}
        self.style = str(spec.get("style") or "freight")
        look = SWEEP_STYLES.get(self.style, SWEEP_STYLES["freight"])
        self.look = look
        self.what = look["what"]
        self.reason = look["held"]
        self.welcome = look["welcome"]
        self.award = look["award"]
        self.job_lines = look["job_lines"]
        self.track = Lane(spec.get("path") or [[0.0, 0.0, -1.0], [0.0, 0.0, 1.0]])
        self.speed = float(spec.get("speed", 40.0))
        self.length = float(spec.get("length", 230.0))
        self.half = float(spec.get("half", 4.0))
        every = spec.get("every") or SWEEP_EVERY
        self.every = (float(every[0]), float(every[1]))
        self.cross: Dict[str, Tuple[float, float]] = {}
        for lane, path in self.w.lanes.items():
            self.cross[lane] = _crossing(path, self.track)
        self.calls = [list(m["p"]) for m in points.get("call", [])]
        self.phase = "idle"
        self.next_at = moment + 1e9
        self.t0 = 0.0
        self.dir = 1
        self.count = 0
        self.called_by: Optional[Tuple[int, str]] = None
        self.call_ok = moment
        self.credited = False
        self.beaten: Dict[str, bool] = {}
        self.last_d: Dict[str, float] = {}
        self.passes = 0
        self.calls_made = 0
        self.hits = 0
        self.held_seen = 0
        self.beats = 0

    def on_live(self, moment):
        self.next_at = moment + self.w.rng.uniform(*self.every) * 0.5
        self.call_ok = moment + CALL_REST

    # ------------------------------------------------------------ train
    def head(self, moment: float) -> float:
        """How far the head has come from its own end of the line."""
        return (moment - self.t0) * self.speed if self.phase == "run" else -1e9

    def travel(self, s: float) -> float:
        """A distance along the line, counted the way this one is going."""
        return s if self.dir > 0 else self.track.length - s

    def closed(self, lane: str, moment: float) -> bool:
        if self.phase != "run" or lane not in self.cross:
            return False
        tail = self.head(moment) - self.length
        return tail < self.travel(self.cross[lane][1]) + 6.0

    def start(self, moment: float, caller=None) -> None:
        self.phase = "run"
        self.t0 = moment
        self.dir = 1 if self.count % 2 == 0 else -1
        self.count += 1
        self.credited = False
        self.beaten = {}
        self.called_by = (caller.pid, caller.team) if caller is not None else None
        self.send({"t": "rrx", "k": "sweep", "on": 1, "dir": self.dir, "n": self.count,
                   "speed": self.speed, "len": self.length,
                   "by": caller.username if caller is not None else "",
                   "team": caller.team if caller is not None else ""})
        if caller is not None:
            self.event(self.look["called_event"], caller, self.w.rival(caller.team))
        self.w._broadcast_state()

    def finish(self, moment: float) -> None:
        self.phase = "idle"
        self.passes += 1
        self.next_at = moment + self.w.rng.uniform(*self.every)
        self.call_ok = moment + CALL_REST
        self.called_by = None
        self.send({"t": "rrx", "k": "sweep", "on": 0})
        self.w._broadcast_state()

    def in_way(self, pos: Sequence[float], moment: float, ahead: float = 3.0) -> bool:
        """Is this spot under the train right now?"""
        s, off = self.track.project(pos[0], pos[2])
        if off > self.half or abs(pos[1] - self.track.height(s)) > SWEEP_DY:
            return False
        u = self.travel(s)
        head = self.head(moment)
        return head - self.length - 2.0 <= u <= head + ahead

    def tick(self, playing, dt, moment):
        if self.phase == "idle":
            if moment >= self.next_at:
                self.start(moment)
            return
        for player in playing:
            if self.in_way(player.pos, moment):
                self.hits += 1
                self.w.kill(player, None, self.what)
        head = self.head(moment)
        for lane, (d_x, s_x) in self.cross.items():
            cart = self.cart_on(lane)
            if cart is None:
                continue
            last = self.last_d.get(lane, cart.d)
            self.last_d[lane] = cart.d
            if not self.closed(lane, moment):
                continue
            if cart.held == self.reason:
                self.held_seen += 1
                self._credit(cart, moment)
            # over the crossing with the bells going and the train not there yet
            if last < d_x <= cart.d and head < self.travel(s_x) and not self.beaten.get(lane):
                self.beaten[lane] = True
                self.beats += 1
                pushers = [p for p in playing if p.pid in cart.pushers]
                for p in pushers:
                    self.score(p, 10, "beat", self.look["beat_badge"])
                self.send({"t": "rrx", "k": "beat", "lane": lane, "team": cart.team})
                self.event(self.look["beat_event"], pushers[0] if pushers else None, cart.team)
        if head >= self.track.length + self.length + 10.0:
            self.finish(moment)

    def _credit(self, cart, moment: float) -> None:
        """The one who called this train down, when it holds the other cart."""
        if self.credited or self.called_by is None:
            return
        pid, team = self.called_by
        if cart.team == team:
            return
        self.credited = True
        caller = self.w.players.get(pid)
        if caller is not None:
            self.score(caller, 10, "", self.look["call_badge"])

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        if not self.closed(cart.lane, moment):
            return None
        stop = self.cross[cart.lane][0] - SWEEP_HOLD
        if cart.d <= stop + 0.05:
            return (stop, self.reason)
        return None

    def drive(self, cart, pushers, contested, braked, dt, moment):
        if not self.closed(cart.lane, moment):
            return None
        d_x = self.cross[cart.lane][0]
        if d_x - SWEEP_HOLD + 0.05 < cart.d < d_x + SWEEP_CLEAR:
            if pushers and not contested and not braked:
                return None
            return -SWEEP_ROLL
        return None

    def floor(self, cart):
        return self.cross[cart.lane][0] - SWEEP_HOLD if cart.lane in self.cross else 0.0

    # -------------------------------------------------------- holding E
    def callable(self, moment: float) -> bool:
        return self.phase == "idle" and moment >= self.call_ok and self.next_at - moment > CALL_SOON

    def what_here(self, player, moment):
        if player.extra.get("coal") or not self.callable(moment):
            return None
        for i, box in enumerate(self.calls):
            if self.near(player, box, CALL_R, 4.0):
                return ("call", i, CALL_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind != "call":
            return False
        if not self.callable(moment):
            return True
        self.calls_made += 1
        self.score(player, 4, "called")
        self.start(moment, player)
        return True

    # ------------------------------------------------------------ state
    def state(self, moment):
        out: Dict[str, Any] = {"phase": self.phase, "style": self.style}
        if self.phase == "run":
            out.update({"dir": self.dir, "head": round(self.head(moment), 1),
                        "speed": self.speed, "len": self.length, "n": self.count})
        else:
            out["next"] = round(max(0.0, self.next_at - moment), 1)
            out["call"] = 1 if self.callable(moment) else 0
        return {"sweep": out}

    def context(self):
        moment = now()
        if self.phase == "run":
            return ["%s is coming through: both crossings of %s are shut until it has gone by, "
                    "and anybody on %s is in its way." % (self.what.capitalize(), self.look["line"],
                                                         self.look["line"])]
        return ["%s is due in about %d seconds%s." % (
            self.what.capitalize(), max(0, int(self.next_at - moment)),
            "; %s can bring it now" % self.look["box"] if self.callable(moment) else "")]

    # ------------------------------------------------------------- bots
    def _danger(self, pos: Sequence[float], moment: float) -> Optional[Tuple[float, float]]:
        """(distance along the line, which side) if this spot is in the way
        of a train that is coming or going by."""
        if self.phase != "run":
            return None
        s, off = self.track.project(pos[0], pos[2])
        if off > self.half + 6.0 or abs(pos[1] - self.track.height(s)) > SWEEP_DY:
            return None
        u = self.travel(s)
        head = self.head(moment)
        if head - self.length - 4.0 <= u <= head + SWEEP_WARN:
            return s, off
        return None

    def urgent(self, brain):
        return self._danger(brain.p.pos, now()) is not None

    def flee(self, brain):
        p = brain.p
        danger = self._danger(p.pos, now())
        if danger is None:
            return None
        s, _off = danger
        x, z, yaw = self.track.at(s)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        side = 1.0 if (p.pos[0] - x) * rx + (p.pos[2] - z) * rz >= 0 else -1.0
        out = self.half + 10.0
        self.w.doing(brain, "getting off the line -- %s" % self.what)
        return [x + rx * side * out, p.pos[1], z + rz * side * out]

    def _box_near(self, pos) -> Tuple[int, Optional[List[float]]]:
        best, best_i, best_d = None, -1, 1e9
        for i, box in enumerate(self.calls):
            d = flat(box, pos)
            if d < best_d:
                best, best_i, best_d = box, i, d
        return best_i, best

    def _worth_calling(self, team: str) -> bool:
        own = self.w.carts.get(team)
        rival = self.w.carts.get(self.w.rival(team))
        if own is None or rival is None or rival.lane not in self.cross:
            return False
        to_go = self.cross[rival.lane][0] - rival.d
        mine = self.cross[own.lane][0] - own.d
        return SWEEP_HOLD + 1.0 < to_go < 80.0 and not (-SWEEP_CLEAR < mine < 100.0)

    def bot_job(self, brain, own, rival, moment):
        if not self.calls or not self.callable(moment) or not self._worth_calling(brain.p.team):
            return None
        rng = brain.rng
        if brain.role not in ("raider", "flex") and rng.random() > 0.2:
            return None
        if rng.random() > 0.25 + self.w.pct("twist") * 0.6:
            return None
        i, box = self._box_near(brain.p.pos)
        if box is None or flat(box, brain.p.pos) > 170.0:
            return None
        return {"k": "call", "at": [box[0], box[1], box[2]], "r": CALL_R - 1.6,
                "key": "call%d" % i, "say": "calling %s down on their cart" % self.what,
                "for": 25.0}

    def job_valid(self, job, team):
        if job["k"] != "call":
            return None
        return self.callable(now()) and self._worth_calling(team)

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"passes": self.passes, "calls": self.calls_made, "hits": self.hits,
                "held": self.held_seen, "beats": self.beats, "phase": self.phase}

    def selftest(self, observations):
        passes = max([o.get("passes", 0) for o in observations] or [0])
        held = max([o.get("held", 0) for o in observations] or [0])
        calls = max([o.get("calls", 0) for o in observations] or [0])
        beats = max([o.get("beats", 0) for o in observations] or [0])
        return [("trains come through on the timetable", passes >= 2, passes),
                ("a cart is held at a crossing, races it over, or a train is called down",
                 held > 0 or calls > 0 or beats > 0, {"held": held, "calls": calls, "beats": beats})]


# ========================================================== the gushers
GUSH_EVERY = (40.0, 58.0)     # between one well blowing and the next, left alone
GUSH_WARN = 6.0               # the hiss before it blows
GUSH_R = 10.0                 # deadly this close to the wellhead
GUSH_EDGE = 16.0              # a bad burn out to here
FIRE_SECONDS = 13.0           # how long the spilled oil burns on the track
FIRE_HALF = 9.0               # the burning stretch either side of its middle
FIRE_HOLD = 4.0               # how far short of the flames a cart stops
FIRE_BURN = 22.0              # damage a second standing in it
WELL_REST = 26.0              # a well that has blown is spent this long
VALVE_R = 4.4
VALVE_OPEN = 2.0
VALVE_SHUT = 1.4


@register
class Gushers(Twist):
    """Gusher Flats: the wells beside the lines (``points["well"]``: each
    a wellhead ``p``, the ``lane`` it stands by and how far along it
    ``d``).  Every so often one blows out of its own accord -- a hiss for
    six seconds, then a column of oil and fire: deadly at the wellhead, a
    burn round it -- and the oil it throws burns across its line for a
    while, holding any cart short of the flames.

    Anyone can open a quiet well's valve (hold E at it) to set it blowing
    now -- by the other company's line, just ahead of their cart, if they
    are any good -- and anyone can shut it again while it hisses."""

    kind = "gushers"
    welcome = ("The wells blow out by themselves, and the burning oil holds a cart short of the "
               "flames. Hold E at a wellhead's valve to set it blowing beside their line -- or to "
               "shut one that is hissing beside yours.")
    jobs = ("gushers", "capped")
    award = ("gushers", "Wildcatter", "set %d wells blowing")
    job_lines = {"open_valve": ["opening a valve on them", "gusher time lol", "blowing a well"],
                 "shut_valve": ["capping that well", "shutting the valve", "well about to blow on us"]}

    def setup(self, area, extra, points, moment):
        self.wells: List[Dict[str, Any]] = []
        for i, m in enumerate(points.get("well", [])):
            lane = str(m.get("lane") or "a")
            path = self.w.lanes.get(lane)
            d = float(m.get("d", 0.0))
            if path is None:
                continue
            self.wells.append({"i": i, "p": list(m["p"]), "head": list(m.get("head") or m["p"]),
                               "lane": lane, "d": d, "state": "idle",
                               "until": 0.0, "rest": 0.0, "by": None, "fire": 0.0,
                               "name": str(m.get("name") or "a well")})
        self.next_at = moment + 1e9
        self.blowouts = 0
        self.opened = 0
        self.capped = 0
        self.held_seen = 0
        self.burned = 0

    def on_live(self, moment):
        self.next_at = moment + self.w.rng.uniform(*GUSH_EVERY) * 0.6

    # ------------------------------------------------------------ wells
    def _hissing(self) -> Optional[Dict[str, Any]]:
        for well in self.wells:
            if well["state"] == "warn":
                return well
        return None

    def _start(self, well, moment: float, by=None) -> None:
        well["state"] = "warn"
        well["until"] = moment + GUSH_WARN
        well["by"] = (by.pid, by.team) if by is not None else None
        self.send({"t": "rrx", "k": "gush", "i": well["i"], "state": "warn", "in": GUSH_WARN,
                   "by": by.username if by is not None else "", "team": by.team if by is not None else ""})
        if by is not None:
            self.event("rr_gusher_opened", by, self.lane_team(well["lane"]),
                       what=self.w._place(well["p"]))
        self.w._broadcast_state()

    def _blow(self, well, playing, moment: float) -> None:
        well["state"] = "fire"
        well["fire"] = moment + FIRE_SECONDS
        well["rest"] = moment + WELL_REST
        self.blowouts += 1
        self.next_at = moment + self.w.rng.uniform(*GUSH_EVERY)
        wx, wy, wz = well["head"]
        for player in playing:
            dist = math.hypot(player.pos[0] - wx, player.pos[2] - wz)
            if abs(player.pos[1] - wy) > 12.0:
                continue
            if dist < GUSH_R:
                self.w.apply_damage(player, None, 95.0, "the gusher")
            elif dist < GUSH_EDGE:
                self.w.apply_damage(player, None, 35.0, "the gusher")
        self.send({"t": "rrx", "k": "gush", "i": well["i"], "state": "blow"})
        self.w._broadcast_state()

    def _fire_span(self, well) -> Tuple[float, float]:
        return well["d"] - FIRE_HALF, well["d"] + FIRE_HALF

    def tick(self, playing, dt, moment):
        if not self.wells:
            return
        hissing = self._hissing()
        if hissing is None and moment >= self.next_at:
            quiet = [w for w in self.wells if w["state"] == "idle" and moment >= w["rest"]]
            if quiet:
                self._start(self.w.rng.choice(quiet), moment)
        for well in self.wells:
            if well["state"] == "warn" and moment >= well["until"]:
                self._blow(well, playing, moment)
            elif well["state"] == "fire":
                if moment >= well["fire"]:
                    well["state"] = "idle"
                    well["by"] = None
                    self.send({"t": "rrx", "k": "gush", "i": well["i"], "state": "out"})
                    self.w._broadcast_state()
                    continue
                # the burning stretch: anybody standing in it burns
                path = self.w.lanes[well["lane"]]
                d0, d1 = self._fire_span(well)
                for player in playing:
                    d, off = path.project(player.pos[0], player.pos[2])
                    if d0 <= d <= d1 and off < 4.5 and abs(player.pos[1] - path.height(d)) < 5.0:
                        self.burned += 1
                        self.w.apply_damage(player, None, FIRE_BURN * dt, "the burning oil")
                # the cart it holds: credit whoever set it blowing
                cart = self.cart_on(well["lane"])
                if cart is not None and cart.held == "fire":
                    self.held_seen += 1
                    if well["by"] is not None:
                        pid, team = well["by"]
                        well["by"] = None
                        caller = self.w.players.get(pid)
                        if caller is not None and team != cart.team:
                            self.score(caller, 10, "", "rr_gushers")

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        stops = []
        for well in self.wells:
            if well["state"] != "fire" or well["lane"] != cart.lane:
                continue
            d0, _d1 = self._fire_span(well)
            if cart.d <= d0 - FIRE_HOLD + 0.05:
                stops.append((d0 - FIRE_HOLD, "fire"))
        return min(stops) if stops else None

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        if player.extra.get("coal"):
            return None
        for well in self.wells:
            if not self.near(player, well["p"], VALVE_R, 5.0):
                continue
            if well["state"] == "warn":
                return ("shut", well["i"], VALVE_SHUT)
            if well["state"] == "idle" and moment >= well["rest"] and self._hissing() is None:
                return ("open", well["i"], VALVE_OPEN)
        return None

    def do(self, player, kind, key, moment):
        if kind not in ("open", "shut"):
            return False
        well = next((w for w in self.wells if w["i"] == key), None)
        if well is None:
            return True
        if kind == "open":
            if well["state"] != "idle" or moment < well["rest"] or self._hissing() is not None:
                return True
            self.opened += 1
            self.score(player, 4, "gushers")
            self._start(well, moment, player)
            return True
        if well["state"] != "warn":
            return True
        well["state"] = "idle"
        well["rest"] = moment + 10.0
        well["by"] = None
        self.capped += 1
        self.score(player, 8, "capped", "rr_capped")
        self.next_at = max(self.next_at, moment + 14.0)
        self.send({"t": "rrx", "k": "gush", "i": well["i"], "state": "shut", "by": player.username,
                   "team": player.team})
        self.event("rr_gusher_capped", player, player.team, what=self.w._place(well["p"]))
        self.w._broadcast_state()
        return True

    # ------------------------------------------------------------ state
    def state(self, moment):
        out = []
        for well in self.wells:
            row = {"s": well["state"]}
            if well["state"] == "warn":
                row["left"] = round(max(0.0, well["until"] - moment), 1)
            elif well["state"] == "fire":
                row["left"] = round(max(0.0, well["fire"] - moment), 1)
            elif moment < well["rest"]:
                row["rest"] = round(well["rest"] - moment, 1)
            out.append(row)
        return {"wells": out}

    def context(self):
        lines = []
        for well in self.wells:
            team = self.w.team_name(self.lane_team(well["lane"]))
            if well["state"] == "warn":
                lines.append("A well beside %s's line is hissing and about to blow." % team)
            elif well["state"] == "fire":
                lines.append("Oil is burning across %s's line." % team)
        return lines

    # ------------------------------------------------------------- bots
    def _danger_well(self, pos) -> Optional[Dict[str, Any]]:
        for well in self.wells:
            if well["state"] == "warn" and flat(pos, well["head"]) < GUSH_EDGE + 3.0:
                return well
        return None

    def urgent(self, brain):
        return self._danger_well(brain.p.pos) is not None or self._in_fire(brain.p.pos)

    def _in_fire(self, pos) -> bool:
        for well in self.wells:
            if well["state"] != "fire":
                continue
            path = self.w.lanes[well["lane"]]
            d, off = path.project(pos[0], pos[2])
            d0, d1 = self._fire_span(well)
            if d0 - 2 <= d <= d1 + 2 and off < 7.0:
                return True
        return False

    def flee(self, brain):
        p = brain.p
        well = self._danger_well(p.pos)
        if well is not None:
            # somebody of ours shutting it stays put; everybody else runs
            job = p.extra.get("rr_job") or {}
            if job.get("k") == "shut_valve" and flat(p.pos, well["p"]) < VALVE_R:
                return None
            hx, hz = well["head"][0], well["head"][2]
            dx, dz = p.pos[0] - hx, p.pos[2] - hz
            dist = max(0.1, math.hypot(dx, dz))
            k = (GUSH_EDGE + 8.0) / dist
            self.w.doing(brain, "getting clear of the well")
            return [hx + dx * k, p.pos[1], hz + dz * k]
        if self._in_fire(p.pos):
            for well in self.wells:
                if well["state"] != "fire":
                    continue
                path = self.w.lanes[well["lane"]]
                d, _off = path.project(p.pos[0], p.pos[2])
                x, z, yaw = path.at(d)
                rx, rz = math.cos(yaw), -math.sin(yaw)
                side = 1.0 if (p.pos[0] - x) * rx + (p.pos[2] - z) * rz >= 0 else -1.0
                self.w.doing(brain, "out of the fire")
                return [x + rx * side * 10.0, p.pos[1], z + rz * side * 10.0]
        return None

    def bot_job(self, brain, own, rival, moment):
        rng = brain.rng
        twist = self.w.pct("twist")
        team = brain.p.team
        # a well hissing beside our own line: somebody near shuts it
        for well in self.wells:
            if well["state"] == "warn" and well["lane"] == own.lane and \
                    flat(well["p"], brain.p.pos) < 70.0 and well["until"] - moment > 2.2 and \
                    rng.random() < 0.3 + twist * 0.6:
                return {"k": "shut_valve", "i": well["i"], "at": list(well["p"]), "r": VALVE_R - 1.6,
                        "key": "shut%d" % well["i"], "say": "shutting the valve on a hissing well",
                        "for": 8.0}
        if self._hissing() is not None:
            return None
        if brain.role not in ("raider", "flex") and rng.random() > 0.2:
            return None
        # a quiet well a little ahead of their cart: open it
        best = None
        for well in self.wells:
            if well["lane"] != rival.lane or well["state"] != "idle" or moment < well["rest"]:
                continue
            ahead = well["d"] - FIRE_HALF - rival.d
            if 20.0 < ahead < 70.0 and flat(well["p"], brain.p.pos) < 150.0:
                best = well
                break
        if best is None or rng.random() > 0.25 + twist * 0.6:
            return None
        return {"k": "open_valve", "i": best["i"], "at": list(best["p"]), "r": VALVE_R - 1.6,
                "key": "open%d" % best["i"], "say": "opening a well's valve by their line", "for": 25.0}

    def job_valid(self, job, team):
        well = next((w for w in self.wells if w["i"] == job.get("i")), None)
        if job["k"] == "shut_valve":
            return well is not None and well["state"] == "warn"
        if job["k"] == "open_valve":
            if well is None or well["state"] != "idle" or now() < well["rest"] or self._hissing() is not None:
                return False
            rival = self.w.carts.get(self.w.rival(team))
            return rival is not None and -5.0 < well["d"] - FIRE_HALF - rival.d < 80.0
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"blowouts": self.blowouts, "opened": self.opened, "capped": self.capped,
                "held": self.held_seen, "burned": self.burned}

    def selftest(self, observations):
        blowouts = max([o.get("blowouts", 0) for o in observations] or [0])
        return [("the wells blow out", blowouts >= 2, blowouts)]


# ========================================================== the zig-zags
POINTS_R = 4.8            # how close to a points lever you work it
POINTS_HOLD = 1.6         # throwing your own line's points for your cart
POINTS_BACK = 2.6         # throwing the other company's points back
POINTS_LOCK = 3.0         # a cart this near the buffer has its points locked under it
POINTS_PAST = 8.0         # how far past the points a cart leaving them is clear


@register
class ZigZag(Twist):
    """Cloud Tea Zigzag: the lines climb the hill by zig-zags.

    At every reversal (``extra["zigzag"][lane]``: ``s``, how far along the
    line the headshunt's buffer is; ``out``, where the line leaves the
    points again once the cart has backed out over them; ``lever``, where
    the points lever stands; ``name``) the cart runs on into the headshunt
    and stops at its buffer until the points are thrown for it -- then it
    backs out over them onto the next leg, up the hill.

    A company throws its own line's points (hold E at the lever) -- early,
    if it is smart, so its cart never stops at all -- and the other company
    can throw them back the other way while the cart has not yet reached
    the buffer.  Once a cart is backing out over them, they are locked."""

    kind = "zigzag"
    welcome = ("The lines climb the hill by zig-zags. At every reversal your cart runs into the "
               "headshunt and waits at the buffer until somebody throws the points for it -- hold E "
               "at the points lever. The other company can throw them back before your cart gets there.")
    jobs = ("points", "points_back")
    award = ("points", "Pointsman", "threw the points %d times")
    job_lines = {"throw_points": ["throwing our points", "points!!", "on the points lever"],
                 "points_back": ["throwing their points back lol", "wrong road for them", "their points, on it"]}

    def setup(self, area, extra, points, moment):
        self.revs: Dict[str, List[Dict[str, Any]]] = {}
        for lane, rows in (extra.get("zigzag") or {}).items():
            if lane not in self.w.lanes:
                continue
            ordered = sorted(rows, key=lambda row: float(row["s"]))
            self.revs[lane] = [{"i": i, "s": float(row["s"]), "out": float(row["out"]),
                                "lever": list(row["lever"]), "name": str(row.get("name") or "the reversal"),
                                "set": False, "done": False, "back_by": None}
                               for i, row in enumerate(ordered)]
        self.thrown = 0
        self.backs = 0
        self.reversed = 0
        self.held_seen = 0

    # ------------------------------------------------------------ helpers
    def rev(self, lane: str, i: int) -> Optional[Dict[str, Any]]:
        for row in self.revs.get(lane, []):
            if row["i"] == i:
                return row
        return None

    def ahead(self, cart) -> Optional[Dict[str, Any]]:
        """The next reversal the cart has still to back out of."""
        if cart is None:
            return None
        for row in self.revs.get(cart.lane, []):
            if not row["done"] and cart.d <= row["s"] + 0.05:
                return row
        return None

    def locked(self, row: Dict[str, Any], cart) -> bool:
        """Points a cart is arriving on or backing over cannot be thrown back."""
        return cart is not None and not row["done"] and cart.d >= row["s"] - POINTS_LOCK

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        for row in self.revs.get(cart.lane, []):
            if row["done"] or row["set"]:
                continue
            if cart.d <= row["s"] + 0.05:
                return (row["s"] - 0.4, "points")
        return None

    def tick(self, playing, dt, moment):
        for lane, rows in self.revs.items():
            cart = self.cart_on(lane)
            if cart is None:
                continue
            for row in rows:
                was = row["done"]
                row["done"] = cart.d > row["out"] + POINTS_PAST
                if row["done"] and not was:
                    self.reversed += 1
                    self.send({"t": "rrx", "k": "reversed", "lane": lane, "i": row["i"], "team": cart.team})
                    self.w._broadcast_state()
            if cart.held != "points":
                continue
            self.held_seen += 1
            # whoever threw these points back is the reason the cart waits
            row = self.ahead(cart)
            if row is not None and row["back_by"] is not None and cart.d >= row["s"] - 1.5:
                pid, team = row["back_by"]
                row["back_by"] = None
                thrower = self.w.players.get(pid)
                if thrower is not None and team != cart.team:
                    self.score(thrower, 8, "", "rr_points_back")

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        if player.extra.get("coal") or self.carrying(player):
            return None
        own = self.w.lane_for(player.team)
        for lane, rows in self.revs.items():
            cart = self.cart_on(lane)
            for row in rows:
                if row["done"] or not self.near(player, row["lever"], POINTS_R, 4.0):
                    continue
                if lane == own and not row["set"]:
                    return ("points", (lane, row["i"]), POINTS_HOLD)
                if lane != own and row["set"] and not self.locked(row, cart):
                    return ("points_back", (lane, row["i"]), POINTS_BACK)
        return None

    def do(self, player, kind, key, moment):
        if kind not in ("points", "points_back"):
            return False
        lane, i = key
        row = self.rev(lane, i)
        if row is None or row["done"]:
            return True
        cart = self.cart_on(lane)
        if kind == "points":
            if row["set"] or lane != self.w.lane_for(player.team):
                return True
            row["set"] = True
            row["back_by"] = None
            self.thrown += 1
            waiting = cart is not None and cart.held == "points"
            self.score(player, 10 if waiting else 6, "points", "rr_points")
            self.send({"t": "rrx", "k": "points", "lane": lane, "i": i, "set": 1, "by": player.username,
                       "team": player.team})
            self.event("rr_points_set", player, self.lane_team(lane), what=row["name"])
        else:
            if not row["set"] or self.locked(row, cart) or lane == self.w.lane_for(player.team):
                return True
            row["set"] = False
            row["back_by"] = (player.pid, player.team)
            self.backs += 1
            self.score(player, 6, "points_back")
            self.send({"t": "rrx", "k": "points", "lane": lane, "i": i, "set": 0, "by": player.username,
                       "team": player.team})
            self.event("rr_points_back", player, self.lane_team(lane), what=row["name"])
        self.w._broadcast_state()
        return True

    # ------------------------------------------------------------ state
    def state(self, moment):
        return {"zigzag": {lane: [{"set": 1 if r["set"] else 0, "done": 1 if r["done"] else 0} for r in rows]
                           for lane, rows in self.revs.items()}}

    def context(self):
        lines = []
        for lane in sorted(self.revs):
            cart = self.cart_on(lane)
            row = self.ahead(cart)
            if cart is None or row is None:
                continue
            team = self.w.team_name(cart.team)
            if cart.held == "points":
                lines.append("%s's cart is waiting in the headshunt at %s for its points to be thrown."
                             % (team, row["name"]))
            elif row["set"]:
                lines.append("The points at %s are thrown for %s's cart." % (row["name"], team))
            else:
                lines.append("%s's cart has the reversal at %s ahead of it, its points not yet thrown."
                             % (team, row["name"]))
        return lines

    # ------------------------------------------------------------- bots
    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        role = brain.role
        twist = self.w.pct("twist")
        row = self.ahead(own)
        if row is not None and not row["set"]:
            ahead = row["s"] - own.d
            waiting = own.held == "points"
            nearest = self.w._nearest_of_team(p.team, row["lever"]) is p
            keen = (waiting and (nearest or role in ("pusher", "flex")) and rng.random() < 0.45 + twist * 0.55) or \
                (ahead < 140.0 and role in ("pusher", "flex") and nearest and rng.random() < 0.2 + twist * 0.6)
            if keen and flat(row["lever"], p.pos) < 220.0:
                return {"k": "throw_points", "lane": own.lane, "i": row["i"], "at": list(row["lever"]),
                        "r": POINTS_R - 1.6, "key": "points%s%d" % (own.lane, row["i"]),
                        "say": "throwing the points for our cart", "for": 30.0}
        raiding = role == "raider" or (role == "flex" and rival.fraction > own.fraction + 0.05)
        theirs = self.ahead(rival)
        if raiding and theirs is not None and theirs["set"] and not self.locked(theirs, rival) and \
                8.0 < theirs["s"] - rival.d < 170.0 and flat(theirs["lever"], p.pos) < 170.0 and \
                rng.random() < 0.3 + twist * 0.6:
            return {"k": "points_back", "lane": rival.lane, "i": theirs["i"], "at": list(theirs["lever"]),
                    "r": POINTS_R - 1.6, "key": "pointsback%s%d" % (rival.lane, theirs["i"]),
                    "say": "throwing their points back", "for": 30.0}
        return None

    def job_valid(self, job, team):
        if job["k"] == "throw_points":
            row = self.rev(job["lane"], job["i"])
            return row is not None and not row["set"] and not row["done"]
        if job["k"] == "points_back":
            row = self.rev(job["lane"], job["i"])
            return row is not None and row["set"] and not self.locked(row, self.cart_on(job["lane"]))
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"thrown": self.thrown, "backs": self.backs, "reversed": self.reversed, "held": self.held_seen}

    def selftest(self, observations):
        thrown = max([o.get("thrown", 0) for o in observations] or [0])
        rev = max([o.get("reversed", 0) for o in observations] or [0])
        return [("the points are thrown at the zig-zags", thrown > 0, thrown),
                ("a cart backs up a zig-zag", rev > 0, rev)]


# ============================================================ the bushfire
FIRE_EVERY = (40.0, 58.0)     # between one zone burning out and the next catching, left alone
FIRE_WARN = 5.0               # the smoke before the front sets off
FRONT_SPEED = 10.0            # how fast a front runs along its zone
FRONT_BURN = 13.0             # how long a spot burns once the front has passed it
FRONT_HOLD = 6.0              # how far short of a burning crossing a cart stops (past the band's edge)
FRONT_HEAT = 60.0             # damage a second in the front itself
FIRE_HEAT = 18.0              # and in the flames behind it
WET_SECONDS = 30.0            # a drenched firebreak stays wet this long
TANK_R = 4.6
DRENCH_HOLD = 1.8
TORCH_R = 4.6
TORCH_HOLD = 2.4
ZONE_REST = 20.0              # a zone that has burned will not take a torch for this long


@register
class Bushfire(Twist):
    """Red Centre: the spinifex is tinder-dry and a dry storm is walking the
    horizon.  The area names its fire zones (``extra["bushfire"]["zones"]``:
    each a band of scrub across both lines -- its middle line ``path`` from
    one end to the other in world coordinates, its ``half`` width, a
    ``name``).  Every minute or so one of them catches at one end and the
    fire front runs the length of the band, the scrub burning behind it a
    while; where it crosses a line, a cart short of the flames waits, and a
    cart caught in them sits there until they pass.  Anybody in the front
    is badly burned, and the flames behind it burn too.

    Each company has a firebreak tank by its own line at every zone
    (``points["tank"]``, with ``zone`` and ``lane``): hold E and its hose
    drenches the firebreak, and the line's crossing will not burn for half
    a minute (or stops burning).  And each zone has drip torches standing in
    it (``points["torch"]``, with its ``zone``): hold E to light a backburn
    -- the scrub goes up now, where the torch stands, and the front runs on
    from there to the zone's far end: ahead of their cart if you time it."""

    kind = "bushfire"
    welcome = ("The scrub is tinder-dry: every so often a fire front runs across the lines through one of the "
               "fire zones, and a cart short of the flames waits. Hold E at your line's firebreak tank to drench "
               "your crossing before it gets there -- or light a backburn with a drip torch ahead of theirs.")
    jobs = ("drench", "backburn")
    award = ("drench", "Fire Warden", "drenched %d firebreaks")
    job_lines = {"drench": ["drenching our firebreak", "water on the firebreak", "hosing the crossing"],
                 "backburn": ["lighting a backburn on them lol", "fire in the hole", "backburn time"]}

    def setup(self, area, extra, points, moment):
        from .rail_rivals import Lane, _crossing
        spec = extra.get("bushfire") or {}
        self.zones: List[Dict[str, Any]] = []
        for i, z in enumerate(spec.get("zones") or []):
            band = Lane(z["path"])
            half = float(z.get("half", 9.0))
            cross = {}
            for lane, path in self.w.lanes.items():
                d, s = _crossing(path, band)
                x, zz, _ = path.at(d)
                if band.project(x, zz)[1] <= half + 1.0:        # (it really does cross this line)
                    cross[lane] = (d, s)
            self.zones.append({"i": i, "band": band, "half": half, "cross": cross,
                               "name": str(z.get("name") or "the scrub"), "phase": "idle", "t0": 0.0,
                               "dir": 1, "s0": 0.0, "warn": 0.0, "rest": 0.0, "wet": {}, "by": None,
                               "credited": set()})
        self.tanks = [{"p": list(m["p"]), "zone": int(m.get("zone", 0)), "lane": str(m.get("lane") or "a")}
                      for m in points.get("tank", [])]
        # a drip torch lights the scrub where it stands, and the fire runs on
        # from there towards the zone's far end
        self.torches = []
        for m in points.get("torch", []):
            zi = int(m.get("zone", 0))
            if zi >= len(self.zones):
                continue
            band = self.zones[zi]["band"]
            s = band.project(m["p"][0], m["p"][2])[0]
            self.torches.append({"p": list(m["p"]), "zone": zi, "s": s,
                                 "dir": 1 if s < band.length / 2.0 else -1})
        self.next_at = moment + 1e9
        self.last = -1
        self.fronts = 0
        self.drenches = 0
        self.backburns = 0
        self.held_seen = 0
        self.burned = 0

    def on_live(self, moment):
        self.next_at = moment + self.w.rng.uniform(*FIRE_EVERY) * 0.45

    # ------------------------------------------------------------ fronts
    def front(self, z: Dict[str, Any], moment: float) -> float:
        """How far the front has run along its band, from its own end."""
        return (moment - z["t0"]) * FRONT_SPEED if z["phase"] == "burn" else -1e9

    def along(self, z: Dict[str, Any], s: float) -> float:
        """A distance along the band counted from where the fire started
        (negative behind it: that scrub never catches)."""
        return s - z["s0"] if z["dir"] > 0 else z["s0"] - s

    def run(self, z: Dict[str, Any]) -> float:
        """How far the front has to run, from where it started to the end."""
        return z["band"].length - z["s0"] if z["dir"] > 0 else z["s0"]

    def wet(self, z: Dict[str, Any], lane: str, moment: float) -> bool:
        return moment < z["wet"].get(lane, 0.0)

    def burning_at(self, z: Dict[str, Any], s: float, moment: float) -> bool:
        if z["phase"] != "burn":
            return False
        u, f = self.along(z, s), self.front(z, moment)
        return u >= -1.0 and f - FRONT_SPEED * FRONT_BURN <= u <= f

    def crossing_burns(self, z: Dict[str, Any], lane: str, moment: float, soon: float = 0.0) -> bool:
        """Is (or within ``soon`` seconds will be) the line's crossing alight?"""
        if lane not in z["cross"] or self.wet(z, lane, moment):
            return False
        s = z["cross"][lane][1]
        if self.burning_at(z, s, moment):
            return True
        if soon and z["phase"] in ("burn", "warn"):
            u = self.along(z, s)
            f = self.front(z, moment) if z["phase"] == "burn" else -FRONT_SPEED * max(0.0, z["warn"] - moment)
            return u >= 0.0 and 0.0 <= u - f <= FRONT_SPEED * soon + z["half"]
        return False

    def ignite(self, z: Dict[str, Any], moment: float, by=None, torch=None) -> None:
        z["phase"] = "warn"
        z["warn"] = moment + (FIRE_WARN if by is None else 2.0)
        if torch is not None:
            z["dir"], z["s0"] = torch["dir"], torch["s"]
        else:                                   # (a wild fire comes in from one end or the other)
            z["dir"] = 1 if self.w.rng.random() < 0.5 else -1
            z["s0"] = 0.0 if z["dir"] > 0 else z["band"].length
        z["by"] = (by.pid, by.team) if by is not None else None
        z["credited"] = set()
        self.last = z["i"]
        self.send({"t": "rrx", "k": "fire", "zone": z["i"], "state": "warn", "dir": z["dir"],
                   "s0": round(z["s0"], 1), "in": round(z["warn"] - moment, 1),
                   "by": by.username if by is not None else "", "team": by.team if by is not None else ""})
        if by is not None:
            self.event("rr_backburn", by, self.w.rival(by.team), what=z["name"])
        else:
            self.event("rr_bushfire", None, "", what=z["name"])
        self.w._broadcast_state()

    def tick(self, playing, dt, moment):
        if not self.zones:
            return
        if moment >= self.next_at and not any(z["phase"] != "idle" for z in self.zones):
            quiet = [z for z in self.zones if z["i"] != self.last] or self.zones
            self.ignite(self.w.rng.choice(quiet), moment)
        for z in self.zones:
            if z["phase"] == "warn" and moment >= z["warn"]:
                z["phase"] = "burn"
                z["t0"] = moment
                self.fronts += 1
                self.send({"t": "rrx", "k": "fire", "zone": z["i"], "state": "burn", "dir": z["dir"],
                           "s0": round(z["s0"], 1)})
                self.w._broadcast_state()
            if z["phase"] != "burn":
                continue
            f = self.front(z, moment)
            if f - FRONT_SPEED * FRONT_BURN > self.run(z) + 2.0:
                z["phase"] = "idle"
                z["rest"] = moment + ZONE_REST
                self.next_at = moment + self.w.rng.uniform(*FIRE_EVERY)
                self.send({"t": "rrx", "k": "fire", "zone": z["i"], "state": "out"})
                self.w._broadcast_state()
                continue
            # the people in it
            for player in playing:
                s, off = z["band"].project(player.pos[0], player.pos[2])
                if off > z["half"] or abs(player.pos[1] - z["band"].height(s)) > 6.0:
                    continue
                if any(abs(s - c[1]) < z["half"] and self.wet(z, lane, moment) for lane, c in z["cross"].items()):
                    continue                                   # (standing in a drenched firebreak)
                u = self.along(z, s)
                if u < -4.0:
                    continue                                   # (behind where it was lit)
                if f - 4.0 <= u <= f + 2.0:
                    self.burned += 1
                    self.w.apply_damage(player, None, FRONT_HEAT * dt, "the bushfire")
                elif max(-1.0, f - FRONT_SPEED * FRONT_BURN) <= u < f - 4.0:
                    self.w.apply_damage(player, None, FIRE_HEAT * dt, "the bushfire")
            # the carts it holds: credit whoever lit it, once per cart
            for lane in z["cross"]:
                cart = self.cart_on(lane)
                if cart is None or cart.held != "fire" or not self.crossing_burns(z, lane, moment):
                    continue
                self.held_seen += 1
                if z["by"] is not None and lane not in z["credited"]:
                    pid, team = z["by"]
                    lighter = self.w.players.get(pid)
                    if lighter is not None and team != cart.team:
                        z["credited"].add(lane)
                        self.score(lighter, 10, "", "rr_backburns")
            # a wet firebreak the front has just reached holds it off: credit
            for lane, (d, s) in z["cross"].items():
                key = "held" + lane
                if self.wet(z, lane, moment) and key not in z["credited"] and \
                        abs(self.along(z, s) - f) < FRONT_SPEED * dt + 1.0:
                    z["credited"].add(key)
                    who = z["wet"].get("by" + lane)
                    drencher = self.w.players.get(who) if who is not None else None
                    if drencher is not None:
                        self.score(drencher, 8, "", "rr_firebreaks")
                        self.send({"t": "rrx", "k": "firebreak", "zone": z["i"], "lane": lane})

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        stops = []
        for z in self.zones:
            if cart.lane not in z["cross"] or not self.crossing_burns(z, cart.lane, moment, soon=1.5):
                continue
            d = z["cross"][cart.lane][0]
            stop = d - z["half"] - FRONT_HOLD
            if cart.d <= stop + 0.05:
                stops.append((stop, "fire"))
        return min(stops) if stops else None

    def drive(self, cart, pushers, contested, braked, dt, moment):
        # a cart caught on the crossing when the fire comes sits in the flames
        for z in self.zones:
            if cart.lane not in z["cross"] or not self.crossing_burns(z, cart.lane, moment):
                continue
            d = z["cross"][cart.lane][0]
            if d - z["half"] - FRONT_HOLD + 0.05 < cart.d < d + z["half"] + 2.0:
                return 0.0
        return None

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        if player.extra.get("coal") or self.carrying(player):
            return None
        own = self.w.lane_for(player.team)
        for i, tank in enumerate(self.tanks):
            if tank["lane"] != own or not self.near(player, tank["p"], TANK_R, 4.0):
                continue
            z = self.zones[tank["zone"]] if tank["zone"] < len(self.zones) else None
            if z is not None and not self.wet(z, own, moment):
                return ("drench", i, DRENCH_HOLD)
        for i, torch in enumerate(self.torches):
            if not self.near(player, torch["p"], TORCH_R, 4.0):
                continue
            z = self.zones[torch["zone"]] if torch["zone"] < len(self.zones) else None
            if z is not None and z["phase"] == "idle" and moment >= z["rest"] and \
                    not any(o["phase"] != "idle" for o in self.zones):
                return ("backburn", i, TORCH_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind == "drench":
            tank = self.tanks[key]
            z = self.zones[tank["zone"]]
            lane = tank["lane"]
            if lane != self.w.lane_for(player.team) or self.wet(z, lane, moment):
                return True
            out = self.crossing_burns(z, lane, moment)
            z["wet"][lane] = moment + WET_SECONDS
            z["wet"]["by" + lane] = player.pid
            self.drenches += 1
            self.score(player, 10 if out else 6, "drench")
            self.send({"t": "rrx", "k": "drench", "zone": z["i"], "lane": lane, "by": player.username,
                       "team": player.team, "out": 1 if out else 0})
            self.event("rr_firebreak", player, player.team, what=z["name"])
            self.w._broadcast_state()
            return True
        if kind == "backburn":
            torch = self.torches[key]
            z = self.zones[torch["zone"]]
            if z["phase"] != "idle" or moment < z["rest"] or any(o["phase"] != "idle" for o in self.zones):
                return True
            self.backburns += 1
            self.score(player, 4, "backburn")
            self.ignite(z, moment, player, torch=torch)
            return True
        return False

    # ------------------------------------------------------------ state
    def state(self, moment):
        out = []
        for z in self.zones:
            row: Dict[str, Any] = {"s": z["phase"], "dir": z["dir"], "s0": round(z["s0"], 1),
                                   "wet": {lane: round(max(0.0, z["wet"].get(lane, 0.0) - moment), 1)
                                           for lane in z["cross"]}}
            if z["phase"] == "warn":
                row["left"] = round(max(0.0, z["warn"] - moment), 1)
            elif z["phase"] == "burn":
                row["front"] = round(self.front(z, moment), 1)
            elif moment < z["rest"]:
                row["rest"] = round(z["rest"] - moment, 1)
            out.append(row)
        return {"fire": out, "next": round(max(0.0, self.next_at - moment), 1)}

    def context(self):
        moment = now()
        lines = []
        for z in self.zones:
            if z["phase"] == "idle":
                continue
            lines.append("A bushfire front is %s %s; a cart short of a burning crossing waits."
                         % ("about to run through" if z["phase"] == "warn" else "running through", z["name"]))
            for lane in z["cross"]:
                if self.wet(z, lane, moment):
                    lines.append("%s's firebreak there is drenched." % self.w.team_name(self.lane_team(lane)))
        return lines

    # ------------------------------------------------------------- bots
    def _danger(self, pos, moment: float) -> Optional[Tuple[Dict[str, Any], float]]:
        """(zone, distance along its band) if this spot is in the fire or in
        the front's way in the next few seconds."""
        for z in self.zones:
            if z["phase"] == "idle":
                continue
            s, off = z["band"].project(pos[0], pos[2])
            if off > z["half"] + 4.0:
                continue
            u = self.along(z, s)
            f = self.front(z, moment) if z["phase"] == "burn" else -FRONT_SPEED * max(0.0, z["warn"] - moment)
            if max(-4.0, f - FRONT_SPEED * FRONT_BURN - 2.0) <= u <= f + FRONT_SPEED * 4.0:
                return z, s
        return None

    def urgent(self, brain):
        return self._danger(brain.p.pos, now()) is not None

    def flee(self, brain):
        p = brain.p
        danger = self._danger(p.pos, now())
        if danger is None:
            return None
        job = p.extra.get("rr_job") or {}
        if job.get("k") == "drench" and flat(p.pos, job["at"]) < TANK_R:
            return None                     # (holding the hose: the firebreak's wet round them)
        z, s = danger
        x, zz, yaw = z["band"].at(s)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        side = 1.0 if (p.pos[0] - x) * rx + (p.pos[2] - zz) * rz >= 0 else -1.0
        self.w.doing(brain, "getting clear of the bushfire")
        out = z["half"] + 9.0
        return [x + rx * side * out, p.pos[1], zz + rz * side * out]

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        rng = brain.rng
        twist = self.w.pct("twist")
        # a front coming at our crossing ahead of our cart: drench our firebreak
        for z in self.zones:
            if z["phase"] == "idle" or own.lane not in z["cross"] or self.wet(z, own.lane, moment):
                continue
            d = z["cross"][own.lane][0]
            if not (-z["half"] < d - own.d < 170.0):
                continue
            tank = next((t for t in self.tanks if t["zone"] == z["i"] and t["lane"] == own.lane), None)
            if tank is None or flat(tank["p"], p.pos) > 120.0:
                continue
            nearest = self.w._nearest_of_team(p.team, tank["p"]) is p
            if (nearest or brain.role in ("flex", "pusher")) and rng.random() < 0.35 + twist * 0.6:
                return {"k": "drench", "zone": z["i"], "lane": own.lane, "at": list(tank["p"]), "r": TANK_R - 1.6,
                        "key": "tank%d%s" % (z["i"], own.lane), "say": "drenching our firebreak", "for": 20.0}
        # a quiet zone just ahead of their cart: light a backburn
        if brain.role not in ("raider", "flex") or any(z["phase"] != "idle" for z in self.zones):
            return None
        if rng.random() > 0.2 + twist * 0.5:
            return None
        for i, torch in enumerate(self.torches):
            z = self.zones[torch["zone"]]
            if z["phase"] != "idle" or moment < z["rest"] or rival.lane not in z["cross"]:
                continue
            ahead = z["cross"][rival.lane][0] - z["half"] - rival.d
            mine = z["cross"][own.lane][0] - own.d if own.lane in z["cross"] else -1.0
            if 25.0 < ahead < 110.0 and not (0.0 < mine < 60.0) and flat(torch["p"], p.pos) < 150.0:
                return {"k": "backburn", "torch": i, "at": list(torch["p"]), "r": TORCH_R - 1.6,
                        "key": "torch%d" % i, "say": "lighting a backburn ahead of their cart", "for": 30.0}
        return None

    def job_valid(self, job, team):
        moment = now()
        if job["k"] == "drench":
            z = self.zones[job["zone"]]
            return z["phase"] != "idle" and not self.wet(z, job["lane"], moment)
        if job["k"] == "backburn":
            torch = self.torches[job["torch"]]
            z = self.zones[torch["zone"]]
            return z["phase"] == "idle" and moment >= z["rest"] and not any(o["phase"] != "idle" for o in self.zones)
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"fronts": self.fronts, "drenches": self.drenches, "backburns": self.backburns,
                "held": self.held_seen, "burned": self.burned}

    def selftest(self, observations):
        fronts = max([o.get("fronts", 0) for o in observations] or [0])
        drenches = max([o.get("drenches", 0) for o in observations] or [0])
        held = max([o.get("held", 0) for o in observations] or [0])
        backburns = max([o.get("backburns", 0) for o in observations] or [0])
        return [("fire fronts run through the zones", fronts >= 1, fronts),
                ("a firebreak is drenched, a backburn lit or a cart held by the fire",
                 drenches > 0 or held > 0 or backburns > 0,
                 {"drenches": drenches, "backburns": backburns, "held": held})]


# ================================================================ the ferry
FERRY_PULL = 3.4               # how fast one winder hauls a ferry along its chain
FERRY_CREW = (0.0, 1.0, 1.45, 1.75, 2.0, 2.2)
FERRY_DRIFT = 0.8              # a loaded ferry nobody winds drifts on across with the current
FERRY_R = 4.6                  # how close to a winch you have to be to wind it
FERRY_SLIP = 7.0               # half the deck: the slip is this far from the deck's middle
FERRY_WAIT = 3.0               # how far short of the slip a cart waits for a ferry that is away
FERRY_DOCK = 0.5               # within this of a bank the ferry is docked there
FERRY_ROLL = 4.0               # how fast a cart rolls on and off a docked ferry by itself
FERRY_BACK = 12.0              # winding their loaded ferry back this far counts
FERRY_TELL = 0.5               # how often a moving ferry's position goes out


@register
class Ferry(Twist):
    """Bayou Fifolet: each line crosses the bayou on a chain ferry
    (``extra["ferry"][lane]``: where the cart sits on the deck when the
    ferry is docked at the near bank, ``on``, and at the far bank,
    ``off`` -- distances along the lane -- the two winch houses' handles,
    ``near`` and ``far``, a spot on the far landing, ``landing``, and the
    ferry's ``name``).  A cart rolls onto its ferry when it is docked at
    the near slip, waits short of the slip when it is not, rides it across
    and rolls off at the far slip.

    The ferry goes where it is wound: hold E at a winch and you haul it
    toward that bank, faster with more of you on it, and the two winches
    of one ferry pull against each other -- a tug of war across the
    water.  Anybody can wind either.  Send their empty ferry off to the
    far bank before their cart gets to the slip, or wind their loaded one
    back; keep your own coming.  Left alone, a loaded ferry drifts slowly
    on across with the current."""

    kind = "ferry"
    welcome = ("Each line crosses the bayou on a chain ferry. Your cart rolls on when the ferry is at the "
               "near slip -- then hold E at the winch on the far bank to haul it across. They can wind it "
               "back from the near winch, or send it off before your cart gets there.")
    continuous = ("crank",)
    jobs = ("crank",)
    award = ("crank", "Ferryman", "wound the ferry for %d seconds")
    job_lines = {"crank": ["winding the ferry", "on the winch", "hauling it over"],
                 "wait": ["waiting at the landing", "see you on the other side"]}

    def setup(self, area, extra, points, moment):
        self.ferries: Dict[str, Dict[str, Any]] = {}
        for lane, row in (extra.get("ferry") or {}).items():
            on, off = float(row["on"]), float(row["off"])
            self.ferries[lane] = {"lane": lane, "on": on, "off": off, "len": max(1.0, off - on), "pos": 0.0,
                                  "near": list(row["near"]), "far": list(row["far"]),
                                  "landing": list(row.get("landing") or row["far"]),
                                  "name": str(row.get("name") or "the ferry"), "sig": 0, "told": 0.0,
                                  "credit": {}, "sent": {}, "back_by": {}, "landed": False}
        self.crossings = 0
        self.held_seen = 0
        self.cranked = 0.0
        self.sent = 0

    # ------------------------------------------------------------ helpers
    def on_water(self, f: Dict[str, Any], cart) -> bool:
        """The cart is on the ferry's deck (out over the water, or docked)."""
        return cart is not None and f["on"] - 0.05 <= cart.d < f["off"] - 0.05

    def docked_near(self, f: Dict[str, Any]) -> bool:
        return f["pos"] <= FERRY_DOCK

    def docked_far(self, f: Dict[str, Any]) -> bool:
        return f["pos"] >= f["len"] - FERRY_DOCK

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        f = self.ferries.get(cart.lane)
        if f is None:
            return None
        if cart.d < f["on"] - 0.05:
            if not self.docked_near(f):
                stop = f["on"] - FERRY_SLIP - FERRY_WAIT
                # (a cart already past the waiting spot stays where it is)
                stop = max(stop, min(cart.d, f["on"] - FERRY_SLIP))
                if cart.d <= stop + 0.05:
                    return (stop, "ferry_away")
            return None
        if cart.d < f["off"] - 0.05 and not self.docked_far(f):
            return (f["on"] + f["pos"], "ferry")
        return None

    def drive(self, cart, pushers, contested, braked, dt, moment):
        f = self.ferries.get(cart.lane)
        if f is None:
            return None
        d = cart.d
        if f["on"] - FERRY_SLIP - FERRY_WAIT - 0.6 <= d < f["on"] - 0.02 and self.docked_near(f):
            return None if braked else FERRY_ROLL        # rolls itself onto the deck
        if f["on"] - 0.02 <= d < f["off"] + FERRY_SLIP + 3.0:
            if self.docked_far(f) and d >= f["on"] + f["pos"] - 0.5:
                return None if braked else FERRY_ROLL    # and off it at the far slip
            if d >= f["off"] - 0.05:
                return None
            return (f["on"] + f["pos"] - d) / max(dt, 1e-3)
        return None

    def floor(self, cart):
        f = self.ferries.get(cart.lane)
        return f["on"] if f is not None and cart.d >= f["on"] - 0.05 else 0.0

    # ------------------------------------------------------------ ferries
    def tick(self, playing, dt, moment):
        winders: Dict[Tuple[str, str], List[Any]] = {}
        for player in playing:
            act = player.extra.get("act")
            if not act or act.get("k") != "crank":
                continue
            lane, side = act["key"]
            f = self.ferries.get(lane)
            if f is None or not self.near(player, f[side], FERRY_R + 0.6, 4.0):
                continue
            winders.setdefault((lane, side), []).append(player)
        for lane, f in self.ferries.items():
            near = winders.get((lane, "near"), [])
            far = winders.get((lane, "far"), [])
            team = self.lane_team(lane)
            cart = self.cart_on(lane)
            d = cart.d if cart is not None else -1e9
            loaded = self.on_water(f, cart)
            boarding = f["on"] - FERRY_SLIP - FERRY_WAIT - 0.6 <= d < f["on"] - 0.05 and self.docked_near(f)
            landing = f["off"] - 0.6 <= d < f["off"] + FERRY_SLIP + 3.0 and self.docked_far(f)
            pull = FERRY_PULL * (FERRY_CREW[min(len(far), 5)] - FERRY_CREW[min(len(near), 5)])
            if not near and not far and loaded:
                pull = FERRY_DRIFT
            if boarding:
                pull = min(pull, 0.0)                   # (it cannot leave with a cart half on)
            if landing:
                pull = max(pull, 0.0)
            old = f["pos"]
            f["pos"] = max(0.0, min(f["len"], f["pos"] + pull * dt))
            moved = f["pos"] - old
            for player in near + far:
                self.stat(player, "crank", dt)
                self.cranked += dt
            for player in far:
                if loaded and player.team == team:
                    f["credit"][player.pid] = f["credit"].get(player.pid, 0.0) + dt
                if not loaded and player.team != team and moved > 0:
                    f["sent"][player.pid] = moment          # sending their empty ferry away
            for player in near:
                if loaded and player.team != team and moved < 0 and f["back_by"].get(player.pid, 0.0) >= 0:
                    f["back_by"][player.pid] = f["back_by"].get(player.pid, 0.0) - moved
            # a loaded ferry docks at the far bank: the crossing is made
            if loaded and self.docked_far(f) and not f["landed"]:
                f["landed"] = True
                self.crossings += 1
                for pid, secs in f["credit"].items():
                    pl = self.w.players.get(pid)
                    if pl is not None and secs >= 2.0:
                        self.score(pl, 10, "", "rr_ferries")
                self.send({"t": "rrx", "k": "ferry", "lane": lane, "state": "landed", "team": team})
                self.event("rr_ferry_landed", None, team, what=f["name"])
            # their cart waits at the slip for a ferry somebody sent away
            if cart is not None and cart.held == "ferry_away":
                self.held_seen += 1
                for pid, when in list(f["sent"].items()):
                    pl = self.w.players.get(pid)
                    if pl is not None and moment - when < 90.0:
                        self.score(pl, 8, "", "rr_cast_offs")
                    del f["sent"][pid]
            # their loaded ferry wound well back toward the slip it left
            for pid, back in list(f["back_by"].items()):
                if back >= FERRY_BACK:
                    pl = self.w.players.get(pid)
                    if pl is not None:
                        self.score(pl, 6, "", "rr_cast_offs")
                    f["back_by"][pid] = -1e9               # (once a crossing)
            # telling: the way it is being wound, and where it is while it moves
            sig = 1 if pull > 0.05 else (-1 if pull < -0.05 else 0)
            if sig != f["sig"]:
                if sig > 0 and not loaded and old <= FERRY_DOCK + 0.2 and far \
                        and all(p.team != team for p in far):
                    self.sent += 1
                    self.send({"t": "rrx", "k": "ferry", "lane": lane, "state": "sent", "by": far[0].username,
                               "team": far[0].team})
                    self.event("rr_ferry_away", far[0], team, what=f["name"])
                f["sig"] = sig
                f["told"] = moment
                self.w._broadcast_state()
            elif sig and moment - f["told"] >= FERRY_TELL:
                f["told"] = moment
                self.w._broadcast_state()

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        if player.extra.get("coal") or self.carrying(player):
            return None
        for lane, f in self.ferries.items():
            for side in ("near", "far"):
                if not self.near(player, f[side], FERRY_R, 4.0):
                    continue
                if (side == "far" and f["pos"] >= f["len"] - 0.01) or (side == "near" and f["pos"] <= 0.01):
                    return None
                return ("crank", (lane, side), 1.0)
        return None

    def act_progress(self, player, act):
        lane, side = act.get("key") or ("", "")
        f = self.ferries.get(lane)
        if f is None:
            return None
        k = f["pos"] / f["len"]
        return k if side == "far" else 1.0 - k

    def drown_what(self, player):
        return "the gators"

    # ------------------------------------------------------------ state
    def state(self, moment):
        return {"ferry": {lane: {"pos": round(f["pos"], 2), "len": round(f["len"], 2), "pull": f["sig"]}
                          for lane, f in self.ferries.items()}}

    def context(self):
        lines = []
        for lane, f in self.ferries.items():
            cart = self.cart_on(lane)
            who = self.w.team_name(self.lane_team(lane))
            if self.on_water(f, cart):
                lines.append("%s's cart is out on %s: hold E at the far winch to haul it over." % (who, f["name"]))
            elif not self.docked_near(f) and cart is not None and cart.d < f["on"]:
                lines.append("%s's ferry is away from its slip: wind it back at the near winch." % who)
        return lines

    # ------------------------------------------------------------- bots
    def _crank_job(self, lane: str, side: str, say: str) -> Dict[str, Any]:
        f = self.ferries[lane]
        return {"k": "crank", "lane": lane, "side": side, "at": list(f[side]), "r": FERRY_R - 1.6,
                "key": "ferry%s%s" % (lane, side), "say": say, "for": 45.0}

    def _wait_job(self, lane: str, say: str) -> Dict[str, Any]:
        f = self.ferries[lane]
        return {"k": "wait", "lane": lane, "at": list(f["landing"]), "r": 4.0, "hold": False,
                "key": "landing%s" % lane, "say": say, "for": 30.0}

    def _winding(self, team: str, key: str) -> int:
        return sum(1 for q in self.w.players.values()
                   if q.team == team and (q.extra.get("rr_job") or {}).get("key") == key)

    def zone(self, f: Dict[str, Any], cart) -> bool:
        """The cart is at the slip, on the deck or rolling off it: anybody
        walking up beside it there walks into the bayou."""
        return cart is not None and f["on"] - FERRY_SLIP - FERRY_WAIT - 3.0 <= cart.d < f["off"] + FERRY_SLIP + 3.0

    def bot_job(self, brain, own, rival, moment):
        p = brain.p
        team = p.team
        rng = brain.rng
        twist = self.w.pct("twist")
        fo = self.ferries.get(own.lane)
        if fo is not None:
            near_key, far_key = "ferry%snear" % own.lane, "ferry%sfar" % own.lane
            coming = fo["on"] - 160.0 < own.d < fo["on"] - 0.05
            if coming and not self.docked_near(fo):
                # our ferry is away from the slip: wind it back
                if self.w._nearest_of_team(team, fo["near"]) is p or self._winding(team, near_key) < 2 or \
                        rng.random() < 0.25 + twist * 0.4:
                    return self._crank_job(own.lane, "near", "winding our ferry back to the slip")
            elif self.zone(fo, own):
                # our cart is going over: wind it, or go and wait for it on the far bank
                if not self.docked_far(fo) and (self._winding(team, far_key) < 2 or rng.random() < 0.25):
                    return self._crank_job(own.lane, "far", "winding our ferry across")
                return self._wait_job(own.lane, "waiting at the far landing")
        fr = self.ferries.get(rival.lane)
        if fr is not None:
            raider = brain.role in ("raider", "flex")
            if self.zone(fr, rival) and (raider or rng.random() < 0.2):
                if self.on_water(fr, rival) and not self.docked_far(fr) and rng.random() < 0.4 + twist * 0.5:
                    return self._crank_job(rival.lane, "near", "winding their ferry back")
                return self._wait_job(rival.lane, "waiting for their cart at the landing")
            coming = fr["on"] - 130.0 < rival.d < fr["on"] - FERRY_SLIP - FERRY_WAIT - 4.0
            if coming and self.docked_near(fr) and raider and rng.random() < 0.2 + twist * 0.5 and \
                    flat(fr["far"], p.pos) < 220.0:
                return self._crank_job(rival.lane, "far", "sending their ferry off")
        return None

    def flee(self, brain):
        """A bot with a sack of coal for a cart that is out on the ferry
        takes it round to the far landing instead of into the bayou."""
        p = brain.p
        if not p.extra.get("coal"):
            return None
        cart = self.w.carts.get(p.team)
        f = self.ferries.get(cart.lane) if cart is not None else None
        if f is None or not self.zone(f, cart) or cart.d < f["on"] - 0.05:
            return None
        if flat(f["landing"], p.pos) < 4.0:
            return None if cart.d >= f["off"] + FERRY_SLIP + 3.0 else list(p.pos)
        self.w.doing(brain, "taking the coal round to the far landing")
        return list(f["landing"])

    def job_valid(self, job, team):
        f = self.ferries.get(job.get("lane", ""))
        if job["k"] == "crank":
            if f is None:
                return False
            return f["pos"] < f["len"] - 0.05 if job["side"] == "far" else f["pos"] > 0.05
        if job["k"] == "wait":
            return f is not None and self.zone(f, self.cart_on(job["lane"]))
        return None

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"crossings": self.crossings, "cranked": round(self.cranked, 1), "held": self.held_seen,
                "sent": self.sent}

    def selftest(self, observations):
        crossings = max([o.get("crossings", 0) for o in observations] or [0])
        cranked = max([o.get("cranked", 0) for o in observations] or [0])
        return [("a ferry carries a cart across the bayou", crossings >= 1, crossings),
                ("somebody winds a ferry", cranked > 0, cranked)]


# ================================================================ the lava
LAVA_EVERY = (45.0, 62.0)      # between one eruption dying down and the next
LAVA_WARN = 6.0                # the rumble and the smoke before the vent pours
LAVA_SPEED = 13.0              # how fast lava runs down its channel
LAVA_FLOW = 26.0               # how long the vent pours
LAVA_HOT = 9.0                 # a stretch stays molten this long after the last lava past it
LAVA_HOLD = 6.0                # how far short of a channel's edge a cart stops
LAVA_SOON = 1.5                # a cart stops this many seconds before the lava gets to the line
LAVA_HEAT = 140.0              # damage a second in molten lava
GATE_R = 4.6
GATE_HOLD = 2.0
GATE_REST = 4.0                # a gate just swung cannot be swung back for this long
LAVA_FIRST = 0.4               # the first eruption comes this fraction of the usual wait into the race


@register
class Lava(Twist):
    """Fire Mountain: the volcano erupts every minute or so and its lava
    runs down a stone channel to the diverter (``extra["lava"]``: the
    ``main`` channel from the vent to the fork, the ``branches`` from the
    fork -- each with the ``lane`` it crosses on its way down -- the
    channels' ``half`` width, the diverter's ``gate`` and its ``name``).
    The diverter's gate sends the lava down one branch or the other, and
    whichever line that branch crosses is cut while the lava runs over it:
    a cart short of it waits, and anybody in the lava burns.

    Hold E at the diverter to swing its gate -- anybody can, any time, so
    while the vent pours both companies fight to keep the lava pointed at
    the other line."""

    kind = "lava"
    welcome = ("The volcano erupts every minute or so and its lava runs down to the diverter. Whichever "
               "line the diverter's gate points at is cut while the lava runs over it. Hold E at the "
               "diverter to swing the gate -- keep it pointed at their line.")
    jobs = ("swing",)
    award = ("swing", "Lava Wrangler", "swung the diverter %d times")
    job_lines = {"swing": ["swinging the diverter", "lava's coming our way, on it", "gate!!", "sending it at them"]}

    def setup(self, area, extra, points, moment):
        from .rail_rivals import Lane, _crossing
        spec = extra.get("lava") or {}
        self.half = float(spec.get("half", 5.0))
        self.main = Lane(spec.get("main") or [[0, 0, 0], [0, 0, 1]])
        self.branches: List[Dict[str, Any]] = []
        for i, row in enumerate(spec.get("branches") or []):
            band = Lane(row["path"])
            lane = str(row.get("lane") or "a")
            path = self.w.lanes.get(lane)
            d, s = _crossing(path, band) if path is not None else (0.0, 0.0)
            self.branches.append({"i": i, "band": band, "lane": lane, "d": d, "s": s,
                                  "name": str(row.get("name") or "the channel"), "feeds": [], "hit": False})
        gate = spec.get("gate") or [0, 0, 0]
        self.gate_p = list(gate)
        self.gate = int(spec.get("start", 0))
        self.gate_rest = 0.0
        self.swung_by: Optional[Tuple[int, str, float]] = None
        self.name = str(spec.get("name") or "the diverter")
        self.phase = "idle"
        self.t0 = 0.0
        self.warn_until = 0.0
        self.next_at = moment + 1e9
        self.end_at = 0.0
        self.eruptions = 0
        self.swings = 0
        self.held_seen = 0
        self.hits = 0

    def on_live(self, moment):
        self.next_at = moment + self.w.rng.uniform(*LAVA_EVERY) * LAVA_FIRST

    # ------------------------------------------------------------ lava
    def fork_at(self) -> float:
        return self.t0 + self.main.length / LAVA_SPEED

    def pouring(self, moment: float) -> bool:
        return self.phase == "flow" and moment < self.t0 + LAVA_FLOW

    def molten_main(self, s: float, moment: float, soon: float = 0.0) -> bool:
        if self.phase != "flow":
            return False
        reach = self.t0 + s / LAVA_SPEED
        return reach - soon <= moment <= reach + LAVA_FLOW + LAVA_HOT

    def molten(self, br: Dict[str, Any], s: float, moment: float, soon: float = 0.0) -> bool:
        """Has lava come past ``s`` on this branch within LAVA_HOT seconds (or
        will it within ``soon``)?"""
        for ta, tb in br["feeds"]:
            tb = moment if tb is None else tb
            if ta + s / LAVA_SPEED - soon <= moment <= tb + s / LAVA_SPEED + LAVA_HOT:
                return True
        return False

    def front(self, br: Dict[str, Any], moment: float) -> float:
        """How far down the branch the lava has got (-1 if it has none)."""
        out = -1.0
        for ta, tb in br["feeds"]:
            if moment >= ta:
                out = max(out, (moment - ta) * LAVA_SPEED)
        return min(out, br["band"].length) if out >= 0 else -1.0

    def crossing_cut(self, br: Dict[str, Any], moment: float, soon: float = 0.0) -> bool:
        return self.molten(br, br["s"], moment, soon)

    def _feed(self, moment: float) -> None:
        """Lava reaching the fork goes down the branch the gate points at."""
        feeding = self.phase == "flow" and self.fork_at() <= moment < self.fork_at() + LAVA_FLOW
        for br in self.branches:
            open_feed = br["feeds"] and br["feeds"][-1][1] is None
            if feeding and br["i"] == self.gate:
                if not open_feed:
                    br["feeds"].append([moment, None])
            elif open_feed:
                br["feeds"][-1][1] = moment

    def tick(self, playing, dt, moment):
        if not self.branches:
            return
        if self.phase == "idle" and moment >= self.next_at:
            self.phase = "warn"
            self.warn_until = moment + LAVA_WARN
            self.eruptions += 1
            for br in self.branches:
                br["feeds"] = []
                br["hit"] = False
            self.send({"t": "rrx", "k": "lava", "state": "warn", "in": LAVA_WARN, "gate": self.gate})
            self.event("rr_eruption", None, "", what=self.branches[self.gate]["name"])
            self.w._broadcast_state()
        if self.phase == "warn" and moment >= self.warn_until:
            self.phase = "flow"
            self.t0 = moment
            longest = max(br["band"].length for br in self.branches)
            self.end_at = self.fork_at() + LAVA_FLOW + longest / LAVA_SPEED + LAVA_HOT
            self.send({"t": "rrx", "k": "lava", "state": "flow", "gate": self.gate})
            self.w._broadcast_state()
        if self.phase != "flow":
            return
        self._feed(moment)
        if moment >= self.end_at:
            self.phase = "idle"
            self.next_at = moment + self.w.rng.uniform(*LAVA_EVERY)
            self.send({"t": "rrx", "k": "lava", "state": "out"})
            self.w._broadcast_state()
            return
        # anybody in molten lava burns
        for player in playing:
            hot = False
            s, off = self.main.project(player.pos[0], player.pos[2])
            if off <= self.half and abs(player.pos[1] - self.main.height(s)) < 4.0 and self.molten_main(s, moment):
                hot = True
            for br in self.branches:
                if hot:
                    break
                s, off = br["band"].project(player.pos[0], player.pos[2])
                if off <= self.half and abs(player.pos[1] - br["band"].height(s)) < 4.0 and self.molten(br, s, moment):
                    hot = True
            if hot:
                self.w.apply_damage(player, None, LAVA_HEAT * dt, "the lava")
        # the lava gets to a line: credit whoever pointed it there
        for br in self.branches:
            cart = self.cart_on(br["lane"])
            if cart is not None and cart.held == "lava" and self.crossing_cut(br, moment):
                self.held_seen += 1
            if br["hit"] or not self.crossing_cut(br, moment):
                continue
            br["hit"] = True
            self.hits += 1
            team = self.lane_team(br["lane"])
            self.send({"t": "rrx", "k": "lava", "state": "cut", "branch": br["i"], "lane": br["lane"]})
            if self.swung_by is not None:
                pid, by_team, when = self.swung_by
                pl = self.w.players.get(pid)
                if pl is not None and by_team != team and cart is not None and \
                        -10.0 < br["d"] - cart.d < 220.0:
                    self.score(pl, 10, "", "rr_lava_hits")
                    self.event("rr_lava_hit", pl, team, what=br["name"])

    # ------------------------------------------------------------ carts
    def limit(self, cart, moment):
        stops = []
        for br in self.branches:
            if br["lane"] != cart.lane or not self.crossing_cut(br, moment, LAVA_SOON):
                continue
            stop = br["d"] - self.half - LAVA_HOLD
            if cart.d <= stop + 0.05:
                stops.append((stop, "lava"))
        return min(stops) if stops else None

    def drive(self, cart, pushers, contested, braked, dt, moment):
        for br in self.branches:
            if br["lane"] != cart.lane or not self.crossing_cut(br, moment):
                continue
            if br["d"] - self.half - LAVA_HOLD + 0.05 < cart.d < br["d"] + self.half + 2.0:
                return 0.0                      # caught in it: it sits there till it crusts over
        return None

    # -------------------------------------------------------- holding E
    def what_here(self, player, moment):
        if player.extra.get("coal") or self.carrying(player):
            return None
        if self.near(player, self.gate_p, GATE_R, 4.0) and moment >= self.gate_rest:
            return ("swing", self.gate, GATE_HOLD)
        return None

    def do(self, player, kind, key, moment):
        if kind != "swing":
            return False
        if moment < self.gate_rest or key != self.gate:
            return True
        old = self.branches[self.gate] if self.gate < len(self.branches) else None
        self.gate = (self.gate + 1) % max(1, len(self.branches))
        self.gate_rest = moment + GATE_REST
        self.swung_by = (player.pid, player.team, moment)
        self.swings += 1
        self.score(player, 3, "swing")
        if self.phase == "flow":
            self._feed(moment)                  # (so the state sent now shows the lava going the new way)
        new = self.branches[self.gate]
        # pulled the lava off your own line while it ran: a save
        if old is not None and self.pouring(moment) and old["lane"] == self.w.lane_for(player.team) and old["feeds"]:
            self.score(player, 6, "", "rr_lava_saves")
        self.send({"t": "rrx", "k": "gate", "gate": self.gate, "by": player.username, "team": player.team,
                   "lane": new["lane"]})
        if self.phase in ("warn", "flow"):
            self.event("rr_lava_swing", player, self.lane_team(new["lane"]), what=new["name"])
        self.w._broadcast_state()
        return True

    def drown_what(self, player):
        return "the lava"

    # ------------------------------------------------------------ state
    def state(self, moment):
        out: Dict[str, Any] = {"phase": self.phase, "gate": self.gate,
                               "rest": round(max(0.0, self.gate_rest - moment), 1),
                               "next": round(max(0.0, self.next_at - moment), 1)}
        if self.phase == "warn":
            out["left"] = round(max(0.0, self.warn_until - moment), 1)
        if self.phase == "flow":
            out["t"] = round(moment - self.t0, 2)
            out["feeds"] = [[[round(ta - self.t0, 2), (round(tb - self.t0, 2) if tb is not None else -1)]
                             for ta, tb in br["feeds"]] for br in self.branches]
        return {"lava": out}

    def context(self):
        lines = []
        if self.phase in ("warn", "flow") and self.branches:
            br = self.branches[self.gate]
            lines.append("The volcano is erupting; the diverter sends the lava at %s's line. Hold E at the "
                         "diverter to swing it." % self.w.team_name(self.lane_team(br["lane"])))
        return lines

    # ------------------------------------------------------------- bots
    def _danger(self, pos, moment: float) -> Optional[Tuple[Any, float]]:
        if self.phase != "flow":
            return None
        s, off = self.main.project(pos[0], pos[2])
        if off <= self.half + 3.0 and self.molten_main(s, moment, 3.0):
            return self.main, s
        for br in self.branches:
            s, off = br["band"].project(pos[0], pos[2])
            if off <= self.half + 3.0 and self.molten(br, s, moment, 3.0):
                return br["band"], s
        return None

    def urgent(self, brain):
        return self._danger(brain.p.pos, now()) is not None

    def flee(self, brain):
        p = brain.p
        danger = self._danger(p.pos, now())
        if danger is None:
            return None
        band, s = danger
        x, z, yaw = band.at(s)
        rx, rz = math.cos(yaw), -math.sin(yaw)
        side = 1.0 if (p.pos[0] - x) * rx + (p.pos[2] - z) * rz >= 0 else -1.0
        self.w.doing(brain, "getting out of the lava")
        out = self.half + 8.0
        return [x + rx * side * out, p.pos[1], z + rz * side * out]

    def bot_job(self, brain, own, rival, moment):
        if not self.branches or self.phase == "idle":
            return None
        p = brain.p
        rng = brain.rng
        twist = self.w.pct("twist")
        br = self.branches[self.gate]
        if br["lane"] != own.lane:
            return None                          # (it is pointed at them already)
        if flat(self.gate_p, p.pos) > 260.0:
            return None
        nearest = self.w._nearest_of_team(p.team, self.gate_p) is p
        if nearest or brain.role in ("flex", "raider") or rng.random() < 0.15 + twist * 0.4:
            return {"k": "swing", "at": list(self.gate_p), "r": GATE_R - 1.6, "key": "gate",
                    "say": "swinging the diverter off our line", "for": 25.0}
        return None

    def job_valid(self, job, team):
        if job["k"] != "swing":
            return None
        if self.phase == "idle" or not self.branches:
            return False
        return self.branches[self.gate]["lane"] == self.w.lane_for(team)

    # ------------------------------------------------------------ tests
    def observe(self):
        return {"eruptions": self.eruptions, "swings": self.swings, "held": self.held_seen, "hits": self.hits}

    def selftest(self, observations):
        eruptions = max([o.get("eruptions", 0) for o in observations] or [0])
        swings = max([o.get("swings", 0) for o in observations] or [0])
        hits = max([o.get("hits", 0) for o in observations] or [0])
        return [("the volcano erupts", eruptions >= 1, eruptions),
                ("lava cuts a line or the diverter is swung", hits > 0 or swings > 0,
                 {"hits": hits, "swings": swings})]
