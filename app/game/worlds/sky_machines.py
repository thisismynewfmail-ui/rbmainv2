"""Sky Sprint's machines: kinds of obstacle that are one class each.

The courses' first machinery (hammers, belts, crushers, cannons, swings...)
is written into the rules themselves (sky_sprint.py, sky_obstacles.py).  A
**machine** brings everything about it in one :class:`Machine` here and one
entry of ``SkyMachines.register`` in the browser (static/js/worlds/
sky_machines.js, or the course's own script), and nothing else has to hear
of it.  The stock ones -- movers, slats, drawers, spouts, gazes, walls,
orbs, currents, magnets, climbs, gliders, memory paths, stamps -- are in
sky_machines_stock.py; a course's own go in app/game/worlds/area_rules/
sky_sprint/<course>.py.

A course lists its machines in ``extra["machines"]`` (``Course.machine`` and
the helpers round it in app/game/maps/events/sky_sprint/common.py), each a
dict of plain numbers: ``k`` its kind, ``id`` its number on the course, and
whatever its kind reads.  Everything a machine does is worked out from that
and the race's clocks, the same way in three places: here for the bots, in
the browser for a person's own body, and in tools/mapcheck.py for the
simulated one that proves the course.  So a machine is

``pose(k, t)``      where its ``k``-th solid body is at its clock's time ``t``
``shapes(k, t)``    that body's boxes about its pose
``touch(...)``      what it does to a body near it, as an *effect* (below)

and all three carry whoever stands on a body, push whoever is in the way of
one and apply the same effects.  What it is to a bot is

``footing(k, t)``   is that body fit to stand on then
``clear(...)``      is now the moment to set off along a leg that names it
``steer(...)``      a word in the bot's ear while it is on its way
``pilot(...)``      or the whole leg, flown by the machine

-- and mapcheck flies the same pilot, so what it proves is what the bots do.
Anything a clock cannot say (a tile that has dropped, a path chosen for the
round) the server's copy keeps: ``start``, ``tick``, ``told``, ``snapshot`` and
``state`` below.

**An effect** is a dict; every key is optional:

``push`` (vx, vz)       carried along at this speed, on top of its own legs
``vy`` v                this is its upward speed now (with ``g`` 0: exactly)
``g``, ``legs``         how much gravity, and how much of its own running, it
                        has until the next tick (1 = all of it)
``fling`` (vx, vy, vz, seconds)   thrown: it keeps going until it lands or
                        the time is up, with ``g`` and ``legs`` as given
                        (``legs`` 0.25 unless said)
``knock`` (dx, dz[, force[, up]])   knocked flying (a bubble protects)
``back`` True or a point   sent back to its checkpoint, or to the point
``e`` name, ``n`` data  something to hear and see: counted
                        (:attr:`Machine.events`), told to everybody
``tally`` key           counted without a word (a stamp ducked under)

The four clocks are ``hazard`` (never changes pace), ``hammer``, ``laser``
and ``beat``; a twist speeds one up and every machine on it with it.
"""
from __future__ import annotations

import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from ..bots import body as body_module

GRAVITY = 62.0
RUN = 22.0
JUMP_SPEED = 34.0
TICK = 0.05
HALF_W, HALF_D, HEIGHT = body_module.HALF_W, body_module.HALF_D, body_module.HEIGHT
STEP = body_module.STEP_HEIGHT
MIDDLE = 2.7                # a body's middle over its feet
TWIST_EASE = 1.2            # seconds a machine's twist numbers take to come in and go
BRUSH = 0.55                # an overlap this small at an edge is only a brush
LEAP = 6.0                  # a body that moves further than this in a tick was put there
FLING_LEGS = 0.25
CLOCKS = ("hazard", "hammer", "laser", "beat")
WALK, JUMP = 0, 1

KINDS: Dict[str, type] = {}
TWISTS: Dict[str, type] = {}

Box = Tuple[Sequence[float], Sequence[float]]


# ================================================================ the maths
# The same few helpers are in static/js/worlds/sky_machines.js.
def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else v)


def smooth(f: float) -> float:
    f = clamp(f, 0.0, 1.0)
    return f * f * (3.0 - 2.0 * f)


def phase(t: float, period: float, ph: float = 0.0) -> float:
    """Where in its cycle something is, 0 to 1."""
    return ((t + ph) % period) / period


def keyed(keys: Sequence[Sequence[float]], x: float) -> float:
    """A value that eases from key to key: ``keys`` are ``[phase, value]``,
    from phase 0 to phase 1."""
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            return v0 if v0 == v1 or x1 <= x0 else v0 + (v1 - v0) * smooth((x - x0) / (x1 - x0))
    return keys[-1][1]


def hashed(seed: int, k: int, n: int) -> int:
    """One of ``n`` for the ``k``-th time round, the same on every machine."""
    h = (k * 1103515245 + seed * 12345 + 1013904223) % 2147483648
    return (h // 256) % n


def turned(ox: float, oz: float, yaw: float) -> Tuple[float, float]:
    """An offset in a body's own frame (facing +z) as it lies in the world."""
    if not yaw:
        return ox, oz
    c, s = math.cos(yaw), math.sin(yaw)
    return ox * c + oz * s, -ox * s + oz * c


def wrap(a: float) -> float:
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def flat(a: Sequence[float], b: Sequence[float]) -> float:
    return math.hypot(a[0] - b[0], a[2] - b[2])


def rising(height: float) -> float:
    """The speed that carries a body ``height`` further up before it stops."""
    return math.sqrt(2.0 * GRAVITY * max(0.0, height))


class Clocks:
    """The course's four clocks at one moment, and how fast each is running."""

    __slots__ = ("hazard", "hammer", "laser", "beat", "rates")

    def __init__(self, hazard: float = 0.0, hammer: float = 0.0, laser: float = 0.0, beat: float = 0.0,
                 rates: Sequence[float] = (1.0, 1.0, 1.0)):
        self.hazard, self.hammer, self.laser, self.beat = hazard, hammer, laser, beat
        self.rates = rates                       # of the hammer, laser and beat clocks

    def ahead(self, seconds: float) -> "Clocks":
        r = self.rates
        return Clocks(self.hazard + seconds, self.hammer + seconds * r[0], self.laser + seconds * r[1],
                      self.beat + seconds * r[2], r)

    def rate(self, clock: str) -> float:
        return 1.0 if clock == "hazard" else self.rates[CLOCKS.index(clock) - 1]


# ============================================================= the registry
def register(cls: type) -> type:
    """``@register`` on a Machine makes its ``kind`` known to the rules."""
    assert cls.kind and KINDS.get(cls.kind, cls).__name__ == cls.__name__, (cls.kind, KINDS.get(cls.kind))
    KINDS[cls.kind] = cls
    return cls


def twist(cls: type) -> type:
    """``@twist`` on a :class:`Twist` gives a course's own twist its behaviour."""
    TWISTS[cls.kind] = cls
    return cls


def make(spec: Dict[str, Any], course: Optional["Machinery"] = None) -> "Machine":
    cls = KINDS.get(spec.get("k", ""))
    if cls is None:
        raise KeyError("no machine of kind %r (have: %s)" % (spec.get("k"), ", ".join(sorted(KINDS))))
    return cls(spec, course)


def count_keys() -> List[str]:
    """Every counter the machines keep (they join the world's own)."""
    keys = []
    for cls in list(KINDS.values()) + list(TWISTS.values()):
        for key in list(cls.events.values()) + list(cls.tallies):
            if key not in keys:
                keys.append(key)
    return keys


class Twist:
    """What a course's own twist does beyond running clocks faster.

    Most need none of this: ``Course.done`` takes ``twist_rates`` (which
    clocks run faster), ``twist_fx`` (everybody's gravity, speed, jump and
    belts) and ``twist_text`` (the banner), a machine or a roller marked
    ``tw`` only runs while the twist is on, and a machine's ``twist`` dict
    overrides its own numbers meanwhile."""

    kind = ""
    events: Dict[str, str] = {}
    tallies: Tuple[str, ...] = ()
    tests: Tuple[Any, ...] = ()

    def __init__(self, world):
        self.w = world

    def on(self, moment: float) -> None:
        """It starts (after the warning)."""

    def run(self, dt: float, moment: float) -> None:
        """Every tick while it is on."""

    def off(self, moment: float) -> None:
        """It ends."""


# ================================================================= machines
class Machine:
    """One obstacle of a course: see the module notes for what each part is
    asked and when.  A subclass sets ``kind`` and overrides what it needs."""

    kind = ""
    clock = "hammer"            # the clock it runs on (a spec's ``clock`` wins)
    events: Dict[str, str] = {}     # an effect's ``e`` -> the counter it adds to
    tallies: Tuple[str, ...] = ()   # the counters its ``tally`` adds to
    # what the headless tests want to have seen: (row, (counter, ...))
    tests: Tuple[Tuple[str, Tuple[str, ...]], ...] = ()
    grace = 6.0                 # how far round it a person's movement is allowed for
    stay = 0.0                  # how long a bot wants to be able to stand on it
    variants = 1                # how many ways a round may set it up (each is proved)
    slack = 1.8                 # how far off its line it may push a bot that is crossing

    def __init__(self, spec: Dict[str, Any], course: Optional["Machinery"] = None):
        self.s = spec
        self.course = course
        self.id = int(spec.get("id", 0))
        self.clock = spec.get("clock") or type(self).clock
        self.twisted = False        # the course's twist is on
        self.mix = 0.0              # how far its ``twist`` numbers have come in, 0 to 1
        self.bodies = 0             # how many solid bodies it has
        self.box: List[float] = []
        self.setup()

    def setup(self) -> None:
        """Read the spec; set ``bodies`` if it has solid ones."""

    def link(self) -> None:
        """Every machine of the course is made: find the ones it goes with."""

    def choose(self, variant: int) -> None:
        """Set it up the ``variant``-th way (the prover tries them all)."""

    # ------------------------------------------------------------- helpers
    @property
    def w(self):
        """The world, or None when it is only being proved."""
        return self.course.world if self.course is not None else None

    def p(self, key: str, default: Any = None) -> Any:
        """A number of its spec -- or, while the twist is on, of its
        ``twist`` overrides (eased from the one to the other as it starts and
        ends, so that nothing jumps)."""
        value = self.s.get(key, default)
        if self.mix > 0.0:
            own = self.s.get("twist")
            if own and key in own:
                if self.mix < 1.0 and isinstance(value, (int, float)) and isinstance(own[key], (int, float)):
                    return value + (own[key] - value) * self.mix
                return own[key] if self.mix >= 0.5 else value
        return value

    def live(self) -> bool:
        """Marked ``tw`` it only runs while the course's twist is on."""
        return self.twisted or not self.s.get("tw")

    def t(self, T: Clocks) -> float:
        return getattr(T, self.clock)

    def cycle(self) -> float:
        """How long until it has done everything it does (its clock's seconds)."""
        return float(self.s.get("period") or 1.0)

    def count(self, key: str, amount: int = 1) -> None:
        w = self.w
        if w is not None:
            w.counts[key] = w.counts.get(key, 0) + amount

    def say(self, e: str, player=None, **data: Any) -> None:
        """Tell every browser something happened to it (``heard`` there)."""
        w = self.w
        if w is not None:
            msg = {"t": "ssx", "k": "mx", "i": self.id, "e": e, "id": player.pid if player is not None else 0}
            msg.update(data)
            w.broadcast(msg)

    # ------------------------------------------------------ its solid bodies
    def pose(self, k: int, t: float) -> Optional[Tuple[float, float, float, float]]:
        """Where solid body ``k`` is at ``t``: x, y, z and the way it faces
        (None while it is not there at all).  ``y`` is what its shapes are
        measured from: the top, for something to stand on."""
        return None

    def shapes(self, k: int, t: float) -> Sequence[Sequence[float]]:
        """Body ``k``'s boxes about its pose: ``[ox, oz, w, d, y0, y1]``.  They
        turn about it with its yaw, but a box is always square to the world:
        one that turns should be made of square ones."""
        return self.s.get("body") or ()

    def solids(self, t: float, poses: Optional[Dict[Tuple[int, int], Any]] = None
               ) -> List[Tuple[Sequence[float], Sequence[float], int]]:
        """Every box of it at ``t``: (low corner, high corner, body)."""
        out = []
        if not self.live():
            return out
        for k in range(self.bodies):
            at = self.pose(k, t)
            if poses is not None:
                poses[self.id, k] = at
            if at is None:
                continue
            x, y, z, yaw = at
            for ox, oz, w, d, y0, y1 in self.shapes(k, t):
                if yaw:
                    ox, oz = turned(ox, oz, yaw)
                cx, cz = x + ox, z + oz
                out.append(((cx - w / 2.0, y + y0, cz - d / 2.0), (cx + w / 2.0, y + y1, cz + d / 2.0), k))
        return out

    def moved(self, k: int, a: Optional[Sequence[float]], b: Optional[Sequence[float]],
              pos: Sequence[float]) -> Optional[List[float]]:
        """Where a point that rides body ``k`` has got to as it went from pose
        ``a`` to pose ``b`` (None if it was put somewhere else meanwhile)."""
        if a is None or b is None or math.dist(a[:3], b[:3]) > LEAP:
            return None
        ox, oz = pos[0] - a[0], pos[2] - a[2]
        if a[3] != b[3]:
            ox, oz = turned(ox, oz, b[3] - a[3])
        return [b[0] + ox, pos[1] + b[1] - a[1], b[2] + oz]

    def footing(self, k: int, t: float) -> bool:
        """Is body ``k`` fit to stand on at ``t`` (a drawer that is out)?"""
        return True

    def extent(self) -> List[float]:
        """Everywhere it can be or reach, ``[x0, x1, y0, y1, z0, z1]``: nothing
        is asked of it for a body outside that.  By default where its solid
        bodies go, or its ``rect`` (between ``y0`` and ``y1``) or the ``r``
        round its ``p``."""
        if self.bodies:
            los, his = [], []
            now = self.twisted, self.mix
            for self.twisted, self.mix in ((False, 0.0), (True, 1.0)):
                for i in range(64):
                    for lo, hi, _ in self.solids(self.cycle() * i / 64.0):
                        los.append(lo)
                        his.append(hi)
            self.twisted, self.mix = now
            if los:
                return [min(p[0] for p in los) - 3.0, max(p[0] for p in his) + 3.0,
                        min(p[1] for p in los) - 8.0, max(p[1] for p in his) + 8.0,
                        min(p[2] for p in los) - 3.0, max(p[2] for p in his) + 3.0]
        s = self.s
        if s.get("rect"):
            x0, x1, z0, z1 = s["rect"]
            y = float(s.get("y", s.get("y0", 0.0)))
            return [x0 - 2.0, x1 + 2.0, float(s.get("y0", y)) - 3.0, float(s.get("y1", y + 12.0)) + 3.0,
                    z0 - 2.0, z1 + 2.0]
        if s.get("p"):
            r = float(s.get("r", 3.0)) + 3.0
            x, y, z = s["p"]
            return [x - r, x + r, y - r - 6.0, y + r + 6.0, z - r, z + r]
        return [-1e9, 1e9, -1e9, 1e9, -1e9, 1e9]

    # ------------------------------------------------- what it does to a body
    def touch(self, body, t: float, dt: float) -> Optional[Dict[str, Any]]:
        """What it does to ``body`` at ``t``: an effect, or None.  ``body`` has
        ``pos`` (its feet), ``vy``, ``airborne``, ``speed`` (how fast its own
        legs are taking it), ``wish`` (the way they are going: x, z),
        ``look`` and ``pitch`` (where it is looking), ``letgo`` (it just
        jumped) and ``of(self)``, a dict for this machine to remember it by."""
        return None

    # ---------------------------------------------------------- for the bots
    def clear(self, leg: "Leg", body, T: Clocks) -> bool:
        """Is now the moment to set off along ``leg``?  By default the run is
        rehearsed: it may not be knocked, sent back, walked into or pushed
        more than :attr:`slack` off its line on the way."""
        return leg.rehearse(body, T, self)

    def steer(self, leg: "Leg", body, T: Clocks, order: "Order") -> "Order":
        """The bot is about to do as ``order`` says on a leg that names this
        machine: leave it, change it or give another."""
        return order

    def pilot(self, leg: "Leg", body, T: Clocks, dt: float) -> Optional["Order"]:
        """Fly the whole leg: an order every tick from the mark before until
        ``leg.home(body, T)`` (None: the common pilot has it)."""
        return None

    # ---------------------------------------------------- the server's part
    def start(self, moment: float) -> None:
        """The course is set up for a round."""

    def tick(self, dt: float, moment: float) -> None:
        """Every tick of the round (and of the countdown)."""

    def riders(self, k: int) -> List[Any]:
        """Who is standing on its body ``k`` just now, people and bots (for one
        whose place depends on it: a balance that sinks under them)."""
        out = []
        for lo, hi, m, body in self.course.solid:
            if m is self and body == k:
                out += [p for p in self.w.playing() if p.grounded and abs(p.pos[1] - hi[1]) < 0.7 and p not in out
                        and lo[0] - 1.0 < p.pos[0] < hi[0] + 1.0 and lo[2] - 1.0 < p.pos[2] < hi[2] + 1.0]
        return out

    def happened(self, player, e: str, data: Any, moment: float) -> None:
        """Effect ``e`` came to a racer (its counter has gone up already)."""

    def told(self, player, e: str, message: Dict[str, Any], moment: float) -> bool:
        """A person's browser says ``e`` came to them (or that they pressed E
        at it: ``ctx.tell`` there); False to ignore it."""
        return True

    def fell(self, player, moment: float) -> None:
        """A racer it had hold of (or was standing on it) fell."""

    def snapshot(self) -> Any:
        """Sent with every snapshot (many times a second), if not None."""
        return None

    def state(self) -> Any:
        """Sent when it changes and to whoever joins, if not None."""
        return None


# ================================================================== bodies
class Body:
    """What the machines know of a body.  The bots' (sky_sprint.py) and the
    prover's (:class:`Runner`) both are one."""

    skill = 1.0

    def __init__(self) -> None:
        self.pos: List[float] = [0.0, 0.0, 0.0]
        self.vy = 0.0
        self.airborne = False
        self.speed = 0.0
        self.wish = (0.0, 0.0)
        self.look = 0.0
        self.pitch = 0.0
        self.letgo = False
        self.shield = False         # a bubble: nothing knocks it about or sends it back
        self.rest()

    def rest(self) -> None:
        """Nothing has hold of it."""
        self.push = (0.0, 0.0)
        self.g = 1.0
        self.legs = 1.0
        self.fling: Optional[Dict[str, Any]] = None
        self.drift: Optional[Tuple[float, float]] = None
        self.on: Optional[Tuple[int, int]] = None
        self.bounced: Optional[Tuple[int, int, float]] = None    # off which springy body, and when
        self.mem: Dict[int, Dict[str, Any]] = {}

    def of(self, machine: Machine) -> Dict[str, Any]:
        return self.mem.setdefault(machine.id, {})

    def chance(self) -> float:
        """A die roll of its own, for the mistakes the unskilled make."""
        return 1.0

    def still(self, pos: Sequence[float], reach: float = 4.0) -> List[Box]:
        """The solids about ``pos`` that stay where they are."""
        return []

    def carried(self) -> Tuple[float, float]:
        """How fast the world is moving it along, on top of its legs."""
        x, z = self.push
        if self.fling:
            x, z = x + self.fling["v"][0], z + self.fling["v"][1]
        if self.airborne and self.drift:
            x, z = x + self.drift[0], z + self.drift[1]
        return x, z


def overlaps(pos: Sequence[float], lo: Sequence[float], hi: Sequence[float], skin: float = 0.05) -> bool:
    x, y, z = pos
    return hi[0] > x - HALF_W + skin and lo[0] < x + HALF_W - skin and hi[1] > y + 0.05 and \
        lo[1] < y + HEIGHT - skin and hi[2] > z - HALF_D + skin and lo[2] < z + HALF_D - skin


class Machinery:
    """All of a course's machines: made at the start of a round (or by the
    prover), told the time, and asked about bodies."""

    def __init__(self, extra: Dict[str, Any], world=None):
        self.extra = extra
        self.world = world
        self.items: List[Machine] = [make(spec, self) for spec in extra.get("machines") or []]
        self.by_id = {m.id: m for m in self.items}
        for m in self.items:
            m.link()
        for m in self.items:
            m.box = m.s.get("box") or m.extent()
        self.solid_ones = [m for m in self.items if m.bodies]
        self.twisting = (False, -99.0)       # is the twist on, and since when
        self.place(Clocks())

    def __bool__(self) -> bool:
        return bool(self.items)

    def twist(self, on: bool, hazard: float) -> None:
        """Is the course's twist on (at this time of the hazard clock)?"""
        if on != self.twisting[0]:
            self.twisting = (on, hazard)
        f = smooth((hazard - self.twisting[1]) / TWIST_EASE)
        mix = f if on else 1.0 - f
        for m in self.items:
            m.twisted, m.mix = on, mix

    def place(self, T: Clocks) -> None:
        """Everything solid where it is at ``T``."""
        self.T = T
        self.poses: Dict[Tuple[int, int], Any] = {}
        self.solid = [(lo, hi, m, k) for m in self.solid_ones for lo, hi, k in m.solids(m.t(T), self.poses)]

    # ----------------------------------------------------------- the solids
    def near(self, lo: Sequence[float], hi: Sequence[float]) -> List[Box]:
        """The moving solids about a box, as they are now."""
        return [(a, b) for a, b, _, _ in self.solid
                if b[0] > lo[0] and a[0] < hi[0] and b[1] > lo[1] and a[1] < hi[1]
                and b[2] > lo[2] and a[2] < hi[2]]

    def under(self, body, solid) -> Optional[Tuple[Machine, int]]:
        """The moving body a body stands on: the one its middle is over, or
        that holds it up by an edge with nothing still under it."""
        x, y, z = body.pos
        edge = None
        for lo, hi, m, k in solid:
            if not -0.3 <= y - hi[1] <= 0.35 or hi[0] <= x - HALF_W or lo[0] >= x + HALF_W \
                    or hi[2] <= z - HALF_D or lo[2] >= z + HALF_D:
                continue
            if lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2]:
                return m, k
            edge = edge or (m, k)
        if edge is not None:
            for lo, hi in body.still(body.pos):
                if lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2] and abs(y - hi[1]) < 0.4:
                    return None
        return edge

    def step(self, T: Clocks, bodies: Iterable[Any], dt: float) -> None:
        """The clocks have moved on to ``T``: so has everything solid, taking
        whoever stands on it along and pushing whoever is in its way."""
        was, before = self.solid, self.poses
        self.place(T)
        if not self.solid and not was:
            return
        for body in bodies:
            self.carry(body, was, before, dt)

    def carry(self, body, was, before: Dict[Tuple[int, int], Any], dt: float) -> None:
        on = self.under(body, was) if not body.airborne else None
        pos = body.pos
        if on is not None:
            m, k = on
            to = m.moved(k, before.get((m.id, k)), self.poses.get((m.id, k)), pos)
            if to is None:
                on = None
            else:
                vx, vz = (to[0] - pos[0]) / dt, (to[2] - pos[2]) / dt
                pos[1] = to[1]
                if vx or vz:
                    body_module.move(body.still(pos), pos, [vx, 0.0, vz], dt)
                body.drift = (vx, vz)
                bounce = m.p("bounce")
                if bounce:
                    # a springy one: off again, as high as it throws
                    body.vy, body.airborne = float(bounce), True
                    body.bounced = (m.id, k, self.T.hazard)
                    body.happened(m, "bounce", k)
                elif body.on != (m.id, k):
                    self.tell(body, m, "ride", k)
        elif not body.airborne:
            body.drift = None
        body.on = (on[0].id, on[1]) if on is not None else None
        self.shove(body, before, dt)
        if on is None and not body.airborne:
            # beside something that moves: is there anything under its feet still?
            # (a bot that is not going anywhere would not notice)
            x, y, z = pos
            about = [(lo, hi) for lo, hi, _, _ in was + self.solid
                     if hi[0] > x - 3.0 and lo[0] < x + 3.0 and hi[2] > z - 3.0 and lo[2] < z + 3.0 and
                     abs(y - hi[1]) < 3.0]
            if about and not body_module.supported(
                    body.still(pos) + [(lo, hi) for lo, hi, _, _ in self.solid], x, y, z, 0.35):
                body.airborne = True

    def shove(self, body, before: Dict[Tuple[int, int], Any], dt: float) -> None:
        """Out of whatever solid has moved into it: aside from an edge it only
        brushes (toes over the flank of something on its way up are not a
        ride), up onto it if that is no more than a step, or along in front of
        it."""
        pos = body.pos
        for lo, hi, m, k in self.solid:
            if not overlaps(pos, lo, hi):
                continue
            still = body.still(pos)
            out = [hi[0] + HALF_W - pos[0], lo[0] - HALF_W - pos[0],
                   hi[2] + HALF_D - pos[2], lo[2] - HALF_D - pos[2]]
            way = min(range(4), key=lambda i: abs(out[i]))
            brush = abs(out[way]) < BRUSH
            if not brush and hi[1] - pos[1] <= STEP and \
                    not body_module.blocked(still, pos[0], hi[1] + 0.02, pos[2]):
                pos[1] = hi[1] + 0.02
                if body.vy < 0.0:
                    body.vy, body.airborne = 0.0, False
                continue
            a, b = before.get((m.id, k)), self.poses.get((m.id, k))
            dx, dz = (b[0] - a[0], b[2] - a[2]) if a is not None and b is not None and \
                math.dist(a[:3], b[:3]) <= LEAP else (0.0, 0.0)
            if not brush and (abs(dx) > 1e-6 or abs(dz) > 1e-6):
                way = (0 if dx > 0 else 1) if abs(dx) >= abs(dz) else (2 if dz > 0 else 3)
            vel = [0.0, 0.0, 0.0]
            vel[0 if way < 2 else 2] = (out[way] + math.copysign(0.02, out[way])) / dt
            body_module.move(still, pos, vel, dt)
            self.tell(body, m, "shove", k)

    def tell(self, body, m: Machine, e: str, n: Any) -> None:
        """Something solid took a body along or pushed it: said once a while."""
        mem = body.of(m)
        now = self.T.hazard
        if now - mem.get("said_" + e, -99.0) > 1.5:
            body.happened(m, e, n)
        mem["said_" + e] = now

    # ------------------------------------------------------ the effects
    def act(self, body, dt: float) -> Tuple[Any, Any]:
        """One tick of what the machines do to a body: its ``vy``, ``push``,
        ``g``, ``legs`` and ``fling`` are set for its next step.  Returns
        what is left for the rules: (a knock, where it is sent back to)."""
        T, pos = self.T, body.pos
        px = pz = 0.0
        g = legs = 1.0
        vy = knock = None
        f = body.fling
        if f is not None:
            f["left"] -= dt
            f["age"] += dt
            if f["left"] <= 0.0 or (not body.airborne and f["age"] > 0.12):
                body.fling = None
        for m in self.items:
            b = m.box
            if not (b[0] <= pos[0] <= b[1] and b[2] <= pos[1] <= b[3] and b[4] <= pos[2] <= b[5]):
                held = body.mem.get(m.id)
                if not held or held.get("held") is None:
                    continue
            if not m.live():
                continue
            fx = m.touch(body, m.t(T), dt)
            if not fx or (body.shield and (fx.get("back") or fx.get("knock"))):
                continue
            if fx.get("e"):
                body.happened(m, fx["e"], fx.get("n"))
            if fx.get("tally"):
                m.count(fx["tally"])
            if fx.get("back"):
                return None, fx["back"]
            if fx.get("fling"):
                vx, up, vz, seconds = fx["fling"]
                body.fling = {"v": (vx, vz), "left": seconds, "age": 0.0, "g": fx.get("g", 1.0),
                              "legs": fx.get("legs", FLING_LEGS)}
                vy = up
                continue
            if fx.get("push"):
                px += fx["push"][0]
                pz += fx["push"][1]
            if fx.get("vy") is not None:
                vy = fx["vy"] if vy is None else max(vy, fx["vy"])
            g *= fx.get("g", 1.0)
            legs = min(legs, fx.get("legs", 1.0))
            knock = fx.get("knock") or knock
        f = body.fling
        if f is not None:
            g *= f["g"]
            legs = min(legs, f["legs"])
        body.push, body.g, body.legs = (px, pz), g, legs
        if vy is not None:
            body.vy = vy
            body.airborne = True
        return knock, None

    def close(self, pos: Sequence[float]) -> bool:
        """Is a person near enough to a machine for their movement check to
        allow for it?"""
        for m in self.items:
            b, g = m.box, m.grace
            if b[0] - g <= pos[0] <= b[1] + g and b[2] - g <= pos[1] <= b[3] + g and b[4] - g <= pos[2] <= b[5] + g:
                return True
        return False

    # ----------------------------------------------------------- the marks
    def live(self, mark: Dict[str, Any], T: Clocks, k: Optional[int] = None) -> List[float]:
        """Where a route mark is at ``T``: one that is ``on`` a machine's body
        (``[machine, body, ox, oz]``) goes where that goes.  ``body`` -1 is
        whichever comes by: ``k`` says which that is just now."""
        on = mark.get("on")
        if on is None:
            return list(mark["p"])
        m = self.by_id[on[0]]
        at = m.pose(on[1] if on[1] >= 0 else (k or 0), m.t(T))
        if at is None:
            return list(mark["p"])
        ox, oz = turned(on[2], on[3], at[3]) if len(on) > 2 else (0.0, 0.0)
        return [at[0] + ox, at[1], at[2] + oz]

    def fit(self, mark: Dict[str, Any], T: Clocks, k: Optional[int] = None) -> bool:
        """Is what the mark stands on fit to be stood on at ``T``, and for as
        long as its machine asks?"""
        on = mark.get("on")
        if on is None:
            return True
        m = self.by_id[on[0]]
        k = on[1] if on[1] >= 0 else (k or 0)
        if not m.live() or m.pose(k, m.t(T)) is None or not m.footing(k, m.t(T)):
            return False
        return not m.stay or m.footing(k, m.t(T.ahead(m.stay)))

    def choices(self, mark: Dict[str, Any]) -> List[Optional[int]]:
        """The bodies a mark may be on: the one it names, any of them, or none."""
        on = mark.get("on")
        if on is None:
            return [None]
        return [on[1]] if on[1] >= 0 else list(range(self.by_id[on[0]].bodies))

    @staticmethod
    def names(mark: Dict[str, Any]) -> List[int]:
        ids = mark.get("m")
        return [] if ids is None else (list(ids) if isinstance(ids, (list, tuple)) else [ids])

    def runs(self, a: Dict[str, Any], b: Dict[str, Any]) -> bool:
        """Is the leg from mark ``a`` to mark ``b`` one the machines run?"""
        return a.get("m") is not None or a.get("on") is not None or b.get("on") is not None

    # ------------------------------------------------------ the common pilot
    def drive(self, leg: "Leg", body, dt: float) -> "Order":
        """What a bot does now on a leg the machines run: stand at the mark
        (riding whatever it is on) until every machine the leg names is clear
        and there will be footing where it comes down, then go."""
        T = self.T
        leg.age += dt
        leg.down = 0.0 if body.airborne else leg.down + dt
        for m in leg.machines:
            order = m.pilot(leg, body, T, dt)
            if order is not None:
                return order
        order = self._wait(leg, body, T) if leg.stage == "wait" else self._go(leg, body, T)
        for m in leg.machines:
            order = m.steer(leg, body, T, order) or order
        return order

    def _wait(self, leg: "Leg", body, T: Clocks) -> "Order":
        at = leg.start(T)
        off = flat(at, body.pos)
        if body.airborne:
            # bouncing on it: on the way up, is this the one that gets there?
            if leg.springy and body.vy > 4.0 and off < 3.5 and self.ready(leg, body, T, body.vy):
                leg.set("go")
                return Order(to=self._aim(leg, body, T))
            return Order(to=at)
        if abs(at[1] - body.pos[1]) > 4.0 or off > 9.0:
            return Order(lost=True)
        if off > 0.9:
            return Order(to=at)
        if not self.ready(leg, body, T):
            return Order(to=at if off > 0.5 else None, say="waiting for the moment")
        leg.set("go")
        return Order(to=self._aim(leg, body, T), jump=leg.how == JUMP)

    def _go(self, leg: "Leg", body, T: Clocks) -> "Order":
        if leg.home(body, T):
            return Order(done=True)
        a, b = leg.start(T), leg.goal(T)
        if not body.airborne and leg.down > 0.2 and leg.age > 0.4:
            if flat(a, body.pos) < min(4.0, flat(b, body.pos)) and abs(a[1] - body.pos[1]) < 1.5 and \
                    (leg.how == JUMP or leg.age > leg.limit):
                leg.set("wait")                  # came down where it set off from
                return Order(to=a)
            if leg.age > leg.limit or body.pos[1] < min(a[1], b[1]) - 7.0:
                return Order(lost=True)
        return Order(to=self._aim(leg, body, T))

    def _aim(self, leg: "Leg", body, T: Clocks) -> List[float]:
        """Where to steer for: where the far mark will be on getting there."""
        b = leg.goal(T)
        if leg.b.get("on") is None:
            return b
        away = flat(b, body.pos) / RUN
        if body.airborne:
            away = max(away, landing(body.pos[1], body.vy, b[1]))
        return leg.goal(T.ahead(min(away, 1.5)))

    def ready(self, leg: "Leg", body, T: Clocks, up: float = 0.0) -> bool:
        """Is this the moment?  (``up``: already on its way up at that speed,
        off a springy one.)  Where any of a machine's bodies will do, the first
        that will be there is the one it goes for."""
        for leg.kb in self.choices(leg.b):
            if not all(m.clear(leg, body, T) for m in leg.machines):
                continue
            if leg.a.get("on") is None and leg.b.get("on") is None:
                return True
            if self._lands(leg, body, T, up or JUMP_SPEED) if up or leg.how == JUMP else self._steps(leg, body, T):
                return True
        return False

    def _lands(self, leg: "Leg", body, T: Clocks, up: float) -> bool:
        """Going up at ``up`` now, does it come down on the far mark?"""
        pos = body.pos
        dx, dz = body.drift if body.drift and (body.on or body.airborne) else (0.0, 0.0)
        y, vy, tau = pos[1], up, 0.0
        while tau < 2.6:
            tau += TICK
            vy -= GRAVITY * TICK
            y += vy * TICK
            if vy > 0.0:
                continue
            ahead = T.ahead(tau)
            b = leg.goal(ahead)
            if y > b[1] + 0.05:
                continue
            away = math.hypot(b[0] - pos[0] - dx * tau, b[2] - pos[2] - dz * tau)
            return b[1] - y < 1.8 and away <= RUN * tau * 0.92 - 0.4 and self.fit(leg.b, ahead, leg.kb)
        return False

    def _steps(self, leg: "Leg", body, T: Clocks) -> bool:
        """Walking now, is there floor under it all the way?  Gone through as it
        will go: at a run, with whatever is underfoot taking it along besides --
        off a mover still under way it would be over the front of it long before
        the dock."""
        x, y, z = body.pos
        under = (self.by_id[body.on[0]], body.on[1]) if body.on else None
        for j in range(1, 80):
            here, ahead = T.ahead((j - 1) * TICK), T.ahead(j * TICK)
            if under is not None:
                m, k = under
                to = m.moved(k, m.pose(k, m.t(here)), m.pose(k, m.t(ahead)), [x, y, z])
                if to is None:
                    return False
                x, y, z = to
            b = leg.goal(ahead)
            away = math.hypot(b[0] - x, b[2] - z)
            step = min(RUN * TICK, away)
            if away > 1e-6:
                x, z = x + (b[0] - x) / away * step, z + (b[2] - z) / away * step
            y, under = self._floor(body, x, y, z, ahead)
            if y is None:
                return False
            if away < 0.9:
                return abs(y - b[1]) < 0.6 and self.fit(leg.b, ahead, leg.kb)
        return False

    def _floor(self, body, x: float, y: float, z: float, T: Clocks
               ) -> Tuple[Optional[float], Optional[Tuple[Machine, int]]]:
        """The top of whatever is a step up or down under (x, z) at ``T``, and the
        moving body it is on, if it is its middle that is over one."""
        best, under = None, None
        for lo, hi, m, k in [(lo, hi, None, 0) for lo, hi in body.still([x, y, z])] + \
                [q for one in self.solid_ones for q in ((lo, hi, one, k) for lo, hi, k in one.solids(one.t(T)))]:
            if hi[0] > x - 0.8 and lo[0] < x + 0.8 and hi[2] > z - 0.6 and lo[2] < z + 0.6 and \
                    y - 2.2 <= hi[1] <= y + 1.9:
                if best is None or hi[1] > best:
                    best = hi[1]
                if m is not None and lo[0] <= x <= hi[0] and lo[2] <= z <= hi[2]:
                    under = (m, k)
        return best, under

    # ------------------------------------------------------------ the rules
    def begin(self, moment: float) -> None:
        for m in self.items:
            m.start(moment)

    def tick(self, dt: float, moment: float) -> None:
        for m in self.items:
            m.tick(dt, moment)

    def snapshot(self) -> Optional[Dict[str, Any]]:
        out = {}
        for m in self.items:
            state = m.snapshot()
            if state is not None:
                out[str(m.id)] = state
        return out or None

    def state(self) -> Optional[Dict[str, Any]]:
        out = {}
        for m in self.items:
            state = m.state()
            if state is not None:
                out[str(m.id)] = state
        return out or None

    def tests(self) -> List[Tuple[str, Tuple[str, ...]]]:
        """The rows the headless tests want for the machines of this course
        (one that only runs while the twist is on may never meet anybody)."""
        rows = []
        for m in self.items:
            if not m.s.get("tw"):
                rows += [row for row in m.tests if row not in rows]
        return rows

    # ----------------------------------------------------------- the prover
    def prove(self, route: Sequence[Dict[str, Any]], i: int, solid, fall_y: float,
              starts: int = 16) -> Tuple[bool, str]:
        """Can the legs from mark ``i`` be crossed, whenever a racer gets to it?
        A body flown by the bots' own pilot sets out at ``starts`` moments of
        the machines' cycle, and every one of them has to arrive.  It goes on
        from a mark that rides on a machine, as a racer has to, until it stands
        on one that keeps still: so nothing is asked about such a mark by
        itself."""
        if route[i].get("on") is not None:
            return True, ""
        last = i + 1
        while last + 1 < len(route) and route[last].get("on") is not None:
            last += 1
        involved = {ident for mark in route[i:last] for ident in self.names(mark)}
        involved |= {mark["on"][0] for mark in route[i:last + 1] if mark.get("on")}
        missing = [ident for ident in involved if ident not in self.by_id]
        if missing:
            return False, "machine %s is not on the course" % missing[0]
        cycle = max(self.by_id[ident].cycle() for ident in involved)
        variants = max(self.by_id[ident].variants for ident in involved)
        for j in range(max(starts, variants * 6)):
            for ident in involved:
                self.by_id[ident].choose(j % variants)
            t0 = cycle * ((j * 0.618) % 1.0) + 100.0 * cycle
            runner = Runner(self, solid, route, i, Clocks(t0, t0, t0, t0), fall_y)
            why = runner.run(2.5 * cycle + 14.0)
            if why:
                at = runner.leg.i
                return False, "%s%s (setting out %.1f s into a %.1f s cycle)" % (
                    "on %d -> %d, " % (route[at]["i"], route[at + 1]["i"]) if at != i else "", why, t0 % cycle, cycle)
        return True, ""

    def crosses(self, a: Dict[str, Any], b: Dict[str, Any], solid) -> str:
        """A leg that names no machine should not meet one: what it meets."""
        p, q = a["p"], b["p"]
        span = max(flat(p, q), 1e-6)
        n = max(2, int(span / 1.0))
        for m in self.items:
            if m.s.get("tw") or m.id in self.names(b):
                continue                         # (up to the mark it is taken from)
            box = m.box
            if min(p[0], q[0]) > box[1] or max(p[0], q[0]) < box[0] or min(p[2], q[2]) > box[5] or \
                    max(p[2], q[2]) < box[4] or min(p[1], q[1]) > box[3] or max(p[1], q[1]) + 9.0 < box[2]:
                continue
            cycle = m.cycle()
            for j in range(16):
                t = 100.0 * cycle + cycle * j / 16.0
                solids = m.solids(t)
                for k in range(n + 1):
                    f = k / float(n)
                    ghost = Body()
                    ghost.pos = [p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f]
                    if int(a.get("how", 0)) == JUMP:
                        tau = span * f / RUN
                        ghost.pos[1] = max(ghost.pos[1], p[1] + JUMP_SPEED * tau - 31.0 * tau * tau)
                        ghost.airborne = 0.0 < f < 1.0
                    ghost.speed = RUN
                    ghost.wish = ((q[0] - p[0]) / span, (q[2] - p[2]) / span)
                    if any(overlaps(ghost.pos, lo, hi, 0.2) and hi[1] - ghost.pos[1] > STEP for lo, hi, _ in solids):
                        return "the %s (machine %d) gets in its way: name it (m=%d)" % (m.kind, m.id, m.id)
                    fx = m.touch(ghost, t, TICK)
                    if fx and any(fx.get(key) for key in ("push", "vy", "fling", "knock", "back")):
                        return "it runs through the %s (machine %d): name it (m=%d)" % (m.kind, m.id, m.id)
        return ""


def landing(y: float, vy: float, floor: float) -> float:
    """Seconds until a body at ``y`` going up at ``vy`` is down to ``floor``."""
    return (vy + math.sqrt(max(0.0, vy * vy + 2.0 * GRAVITY * (y - floor)))) / GRAVITY


class Order:
    """What a pilot tells a bot's body to do this tick: steer for ``to`` (None:
    stand), ``jump``; look along ``look`` (a yaw) at ``pitch``; let go of
    what it holds (``letgo``); it has arrived (``done``); it is nowhere near
    the leg any more (``lost``).  ``say`` is what it is doing, in words."""

    __slots__ = ("to", "jump", "look", "pitch", "letgo", "done", "lost", "say")

    def __init__(self, to: Optional[Sequence[float]] = None, jump: bool = False, look: Optional[float] = None,
                 pitch: float = 0.0, letgo: bool = False, done: bool = False, lost: bool = False, say: str = ""):
        self.to, self.jump, self.look, self.pitch = to, jump, look, pitch
        self.letgo, self.done, self.lost, self.say = letgo, done, lost, say


class Leg:
    """One leg the machines run, while a body is on it: from mark ``a`` to
    mark ``b``.  ``stage`` starts as "wait"; a pilot may use any names it
    likes, and ``memo`` for whatever else it has to remember."""

    def __init__(self, course: Machinery, route: Sequence[Dict[str, Any]], i: int, body=None):
        self.course = course
        self.i = i
        self.a, self.b = route[i], route[i + 1]
        self.how = int(self.a.get("how", 0))
        self.machines = [course.by_id[ident] for ident in course.names(self.a) if ident in course.by_id]
        # which of a machine's bodies it is on, and which it is bound for (where
        # the marks say: any)
        self.ka = self.kb = None
        on = self.a.get("on")
        if on is not None and body is not None:
            here = body.on or body.bounced
            self.ka = here[1] if on[1] < 0 and here is not None and here[0] == on[0] else max(on[1], 0)
        # does it set off from (or come down on) something that bounces it?
        self.springy = self._springs(self.a)
        self.bouncy = self._springs(self.b)
        self.memo: Dict[str, Any] = {}
        self.stage = "wait"
        self.age = 0.0              # seconds in this stage
        self.down = 0.0             # seconds since its feet last left the ground
        # how long a run may take before it is given up: there are stops on
        # the way where a machine makes them (a gaze to freeze under)
        self.limit = flat(self.a["p"], self.b["p"]) / RUN * 2.5 + 6.0 + 2.0 * sum(m.cycle() for m in self.machines)

    def _springs(self, mark: Dict[str, Any]) -> bool:
        on = mark.get("on")
        return on is not None and bool(self.course.by_id[on[0]].s.get("bounce"))

    def set(self, stage: str) -> None:
        self.stage = stage
        self.age = 0.0

    def goal(self, T: Clocks) -> List[float]:
        """Where the far mark is at ``T``."""
        return self.course.live(self.b, T, self.kb)

    def start(self, T: Clocks) -> List[float]:
        """Where the mark it sets off from is at ``T``."""
        return self.course.live(self.a, T, self.ka)

    def home(self, body, T: Clocks, reach: float = 1.4) -> bool:
        """Standing on the far mark (or just thrown off it, if it is springy)?"""
        on = self.b.get("on")
        if self.bouncy:
            hit = body.bounced
            return hit is not None and hit[0] == on[0] and (on[1] < 0 or hit[1] == on[1]) and T.hazard - hit[2] < 0.2
        if on is not None and on[1] < 0 and body.on is not None and body.on[0] == on[0]:
            self.kb = body.on[1]                 # (another of them will do)
        b = self.goal(T)
        return not body.airborne and self.down > 0.0 and flat(b, body.pos) < reach and abs(b[1] - body.pos[1]) < 1.6

    def back_to_wait(self, body, T: Clocks) -> bool:
        """It is standing about where it set off from: start again."""
        a = self.start(T)
        if self.stage != "wait" and self.down > 0.3 and self.age > 0.5 and abs(a[1] - body.pos[1]) < 1.5 and \
                flat(a, body.pos) < min(6.0, flat(self.goal(T), body.pos)):
            self.set("wait")
            return True
        return False

    def way(self, body, T: Clocks, pace: float) -> List[Tuple[float, List[float], bool]]:
        """The run to come, a tick at a time: (seconds from now, where, in the
        air)."""
        a, b = body.pos, self.goal(T)
        span = flat(a, b)
        out, tau = [], 0.0
        flight = landing(a[1], JUMP_SPEED, b[1]) if self.how == JUMP else 0.0
        total = max(flight, span / pace)
        while tau <= total + TICK:
            f = min(1.0, pace * tau / span) if span > 1e-3 else 1.0
            y = a[1] + (b[1] - a[1]) * f
            if self.how == JUMP and tau < flight:
                y = max(min(a[1], b[1]), a[1] + JUMP_SPEED * tau - 0.5 * GRAVITY * tau * tau)
            out.append((tau, [a[0] + (b[0] - a[0]) * f, y, a[2] + (b[2] - a[2]) * f], tau < flight))
            tau += TICK
        return out

    def rehearse(self, body, T: Clocks, machine: Machine, linger: float = 0.15) -> bool:
        """Would the run be clear of ``machine`` if it set off now?  Run once
        at full pace and once held up a little, with what it pushes added up
        on the way, and a moment to spare on the far mark."""
        for pace in (RUN, 17.0):
            ghost = Body()
            off_x = off_z = 0.0
            samples = self.way(body, T, pace)
            last = samples[-1]
            samples += [(last[0] + TICK * j, last[1], False) for j in range(1, int(linger / TICK) + 2)]
            before = body.pos
            for tau, pos, air in samples:
                ghost.pos = [pos[0] + off_x, pos[1], pos[2] + off_z]
                ghost.airborne = air
                step = flat(pos, before)
                ghost.speed = step / TICK
                ghost.wish = ((pos[0] - before[0]) / step, (pos[2] - before[2]) / step) if step > 1e-4 else (0.0, 0.0)
                before = pos
                t = machine.t(T.ahead(tau))
                fx = machine.touch(ghost, t, TICK)
                if fx:
                    if fx.get("knock") or fx.get("back"):
                        return False
                    push = fx.get("push")
                    if push:
                        # the legs lean against it: what is left over adds up
                        off_x += push[0] * TICK
                        off_z += push[1] * TICK
                size = math.hypot(off_x, off_z)
                if size > machine.slack:
                    return False
                if size > 0.0:
                    keep = max(0.0, size - RUN * 0.5 * TICK) / size
                    off_x, off_z = off_x * keep, off_z * keep
                if machine.bodies:
                    for lo, hi, _ in machine.solids(t):
                        if overlaps(ghost.pos, lo, hi, 0.0) and hi[1] - ghost.pos[1] > 0.8:
                            return False
        return True


class Runner(Body):
    """A bot's body without the bot: tools/mapcheck.py proves a course's legs
    with it.  It takes its steps in the order the game does -- its own, then
    the clocks', the machines', and its orders for the next."""

    def __init__(self, course: Machinery, solid, route: Sequence[Dict[str, Any]], i: int, T: Clocks,
                 fall_y: float = -60.0):
        super().__init__()
        self.course, self.solid, self.fall_y, self.route = course, solid, fall_y, route
        course.twisting = (False, -99.0)
        course.place(T)
        self.pos = course.live(route[i], T)
        self.leg = Leg(course, route, i, self)
        self.order = Order()
        self.belts = course.extra.get("belts") or []
        self.trail: List[Tuple[List[float], Order]] = []     # where it has been, and what it did there

    def still(self, pos: Sequence[float], reach: float = 4.0) -> List[Box]:
        return self.solid.near(pos[0], pos[2])

    def happened(self, machine: Machine, e: str, n: Any) -> None:
        pass

    def run(self, seconds: float) -> str:
        """Fly the leg, and on from any mark that rides on a machine: "" once it
        stands on one that does not, or what went wrong (``seconds`` for each)."""
        left = int(seconds / TICK)
        while left > 0:
            left -= 1
            why = self.tick()
            if why:
                return why
            if why is not None:
                i = self.leg.i + 1
                if self.route[i].get("on") is None:
                    return ""
                self.leg, self.order = Leg(self.course, self.route, i, self), Order()
                left = int(seconds / TICK)
        return "never got there (at %.1f,%.1f,%.1f, %s)" % (self.pos[0], self.pos[1], self.pos[2],
                                                            self.order.say or self.leg.stage)

    def tick(self) -> Optional[str]:
        self.legs_step()
        course = self.course
        course.step(course.T.ahead(TICK), [self], TICK)
        if self.pos[1] < self.fall_y:
            return "fell, at %.1f,%.1f,%.1f" % tuple(self.pos)
        knock, back = course.act(self, TICK)
        if back:
            return "sent back, at %.1f,%.1f,%.1f" % tuple(self.pos)
        if knock:
            return "knocked flying, at %.1f,%.1f,%.1f" % tuple(self.pos)
        self.letgo = False
        order = course.drive(self.leg, self, TICK)
        self.order = order
        if order.done:
            return ""
        if order.lost:
            return "lost its way, at %.1f,%.1f,%.1f" % tuple(self.pos)
        if order.look is not None:
            self.look, self.pitch = order.look, order.pitch
        self.letgo = order.letgo
        if order.jump and not self.airborne:
            self.airborne, self.vy = True, JUMP_SPEED
        self.trail.append((list(self.pos), order))
        return None

    def belted(self) -> Tuple[float, float]:
        """How fast a conveyor under its feet is taking it."""
        x = z = 0.0
        if not self.airborne:
            for belt in self.belts:
                x0, x1, z0, z1 = belt["rect"]
                if x0 <= self.pos[0] <= x1 and z0 <= self.pos[2] <= z1 and abs(self.pos[1] - belt["y"]) < 0.5:
                    x, z = x + belt["v"][0], z + belt["v"][1]
        return x, z

    def legs_step(self) -> None:
        """What app/game/bots/brain.py does with a waypoint."""
        pos, to = self.pos, self.order.to
        vx = vz = 0.0
        moving = False
        if to is not None:
            dx, dz = to[0] - pos[0], to[2] - pos[2]
            dist = math.hypot(dx, dz)
            if dist >= 0.6:
                if not self.airborne and self.leg.b.get("on") is None and 2.2 < to[1] - pos[1] and dist < 7.0:
                    self.airborne, self.vy = True, JUMP_SPEED
                speed = min(RUN * self.legs, dist / TICK)
                vx, vz = dx / dist * speed, dz / dist * speed
                moving = True
        self.speed = math.hypot(vx, vz)
        self.wish = (vx / self.speed, vz / self.speed) if self.speed > 1e-6 else (0.0, 0.0)
        px, pz = self.carried()
        bx, bz = self.belted()
        px, pz = px + bx, pz + bz
        if px or pz:
            vx, vz, moving = vx + px, vz + pz, True
        if not (moving or self.airborne or self.vy):
            return
        self.vy -= GRAVITY * self.g * TICK
        near = self.solid.near(pos[0], pos[2])
        lo, hi = [pos[0] - 8.0, pos[1] - 12.0, pos[2] - 8.0], [pos[0] + 8.0, pos[1] + 14.0, pos[2] + 8.0]
        boxes = near + self.course.near(lo, hi)
        if moving and not self.airborne and to is not None and to[1] >= pos[1] - STEP - 0.2:
            if not body_module.supported(boxes, pos[0] + vx * TICK, pos[1], pos[2] + vz * TICK):
                if vx and body_module.supported(boxes, pos[0] + vx * TICK, pos[1], pos[2]):
                    vz = 0.0
                elif vz and body_module.supported(boxes, pos[0], pos[1], pos[2] + vz * TICK):
                    vx = 0.0
                else:
                    vx = vz = 0.0
        vel = [vx, self.vy, vz]
        result = body_module.move(boxes, pos, vel, TICK)
        if result.grounded and vel[1] <= 0.0:
            self.airborne, self.vy = False, 0.0
        else:
            self.airborne, self.vy = True, vel[1]


class Person(Runner):
    """A person's body flown by the bots' pilot: it speeds up, slows down and
    turns in the air as static/js/game/client.js has it, a hundred and twenty
    steps a second.  What was pressed is kept (``keys``), for the browser to be
    asked to do the same (tools/machinecheck.js)."""

    STEPS = 6                   # to one of a bot's

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, **kwargs)
        self.vel = [0.0, 0.0]
        self.keys: List[Tuple[float, float, bool, float, float, bool]] = []

    def tick(self) -> Optional[str]:
        course, order, dt = self.course, self.order, TICK / self.STEPS
        for j in range(self.STEPS):
            want = self._want(order.to)
            jump = order.jump and j == 0
            if order.look is not None:
                self.look, self.pitch = order.look, order.pitch
            self.letgo = order.letgo and j == 0
            self.keys.append((want[0], want[1], jump, self.look, self.pitch, self.letgo))
            self._step(want, jump, dt)
            course.step(course.T.ahead(dt), [self], dt)
            if self.pos[1] < self.fall_y:
                return "fell, at %.1f,%.1f,%.1f" % tuple(self.pos)
            self.speed = math.hypot(self.vel[0], self.vel[1])
            size = math.hypot(want[0], want[1])
            self.wish = (want[0] / size, want[1] / size) if size > 1e-3 else (0.0, 0.0)
            knock, back = course.act(self, dt)
            if back or knock:
                return "%s, at %.1f,%.1f,%.1f" % (("sent back" if back else "knocked flying",) + tuple(self.pos))
            if self.legs < 1.0:
                cap = RUN * self.legs
                if self.speed > cap:
                    self.vel = [v * cap / self.speed for v in self.vel]
            px, pz = self.carried()
            bx, bz = self.belted()
            if px or pz:
                body_module.move(self._about(), self.pos, [px, 0.0, pz], dt)
            if bx or bz:
                body_module.move(self._about(), self.pos, [bx, 0.0, bz], dt)
        self.order = order = course.drive(self.leg, self, TICK)
        if order.done:
            return ""
        if order.lost:
            return "lost its way, at %.1f,%.1f,%.1f" % tuple(self.pos)
        self.trail.append((list(self.pos), order))
        return None

    def _about(self) -> List[Box]:
        x, y, z = self.pos
        return self.solid.near(x, z) + self.course.near([x - 8.0, y - 12.0, z - 8.0], [x + 8.0, y + 14.0, z + 8.0])

    def _want(self, to: Optional[Sequence[float]]) -> Tuple[float, float]:
        """Which way to lean, and how hard: full ahead, then early enough on the
        brakes to stop on the spot."""
        if to is None:
            return 0.0, 0.0
        dx, dz = to[0] - self.pos[0], to[2] - self.pos[2]
        dist = math.hypot(dx, dz)
        if dist < 0.4 and math.hypot(*self.vel) < 3.0:
            return 0.0, 0.0
        grip = 26.0 if self.airborne else 90.0
        pace = min(RUN, math.sqrt(grip * max(0.0, dist - 0.2))) / max(dist, 1e-6)
        wx, wz = dx * pace, dz * pace
        firm = 2.0 if self.airborne else 0.5
        wx, wz = (wx + (wx - self.vel[0]) * firm) / RUN, (wz + (wz - self.vel[1]) * firm) / RUN
        size = max(1.0, math.hypot(wx, wz))
        return wx / size, wz / size

    def _step(self, want: Tuple[float, float], jump: bool, dt: float) -> None:
        """Client.step, as far as it matters here."""
        speed = RUN * self.legs
        ease = min(1.0, (26.0 if self.airborne else 90.0) * dt / speed) if speed > 1e-6 else 1.0
        vx, vz = (self.vel[i] + (want[i] * speed - self.vel[i]) * ease for i in (0, 1))
        if not want[0] and not want[1] and not self.airborne:
            rub = max(0.0, 1.0 - 12.0 * dt)
            vx, vz = vx * rub, vz * rub
        if jump and not self.airborne:
            self.vy, self.airborne = JUMP_SPEED, True
        self.vy = max(-140.0, self.vy - GRAVITY * self.g * dt)
        vel = [vx, self.vy, vz]
        result = body_module.move(self._about(), self.pos, vel, dt)
        self.vel, self.vy, self.airborne = [vel[0], vel[2]], vel[1], not result.grounded


from . import sky_machines_stock  # noqa: E402,F401  (the stock machines register themselves)
